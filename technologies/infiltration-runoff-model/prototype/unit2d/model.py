"""The unit's discrete equations (registration 5df0baf §2.1, §2.2): cell-centred finite volumes, backward Euler, one
residual for every unknown, and its exact Jacobian.

Unknowns: the pressure head p of every cell (m), then, in the in-house mode, the surface pressure head p_s of every column,
which acts at the top face of the column's top cell. In the ParFlow-like mode (§2.2 item 10) there is no surface unknown:
the top cell's own pressure carries the pond, as in ParFlow's OverlandFlow boundary.

Residuals are volumes per metre along the channel over the step [m^2]: a cell's is its storage change plus dt times its net
outflow; a surface column's is its pond change plus dt times (sheet out - sheet in - rain + exchange into the ground).

Face rules (both modes): the flux from a to b is T (Phi_a - Phi_b) kr_up, with Phi = p + z, T the series (harmonic)
conductance of the two half cells, Ks (dz or dx) / (half distances / Ks), and kr from the upstream side of Phi. The exchange
e into the ground at the top face is T_top (Phi_s - Phi_c) kr_up with Phi_s = p_s + 3 m and T_top = dx Ks_c / (dz_c / 2): the
half-cell's gravity term is the dz_c / 2 in Phi_s - Phi_c = p_s - p_c + dz_c / 2. kr_up is kr(p_s) with the top cell's
material when water enters the ground, else the cell's own kr.

The slope (registration 68de303 §2.1): in a tilted frame the mesh lies along the slope, x downslope and z normal to it, and
the gravity term z becomes elev = z sqrt(1 - S^2) - x S (S = sin theta, the soil slope), for the cells, for the surface at
z = 3 m and for V5's held head at z = 0. The sheet's coefficient is sqrt(sheet slope) / n, this model's own. At S = 0
elev is z and the surface's is 3 m exactly, and the sheet slope 0.02 gives curves.A_SHEET exactly: the level model.

The head-driven surface law (package 1 step A; surface="head", off by default): the surface flow between columns follows
the water surface, down slope or up it (headflow.py, which also gives the downslope end of the surface and solves the
surface unknowns, all columns together). The default "kinematic" is the sheet above. The soil equations and the exchange
between surface and soil are the same for both. ground_Ks (a check option, without fills) gives every cell one conductivity.

The open downslope end (registration d4df945 §2.3; off unless open_end_H is given): for each cell i of the last column,
a fixed outside pressure at the face p_b = H - z_i sqrt(1 - S^2) + x_N S (H the outside potential, x_N the face's x), and
the outward flow Q_i = (K_i dz_i / h) (kr(p_i) + kr(p_b)) / 2 (p_i - p_b + S h), h = dx / 2, K_i and kr of the cell's own
material: the arithmetic-mean rule of the interior faces over half a cell. The cell's residual gains +dt Q_i and the
Jacobian's diagonal dt (K_i dz_i / h) ((kr(p_i) + kr(p_b)) / 2 + kr'(p_i) (p_i - p_b + S h) / 2). The flows are in
last_fluxes()["B"] (outward positive), only when the end is open. The open end exists only in the mode "inhouse".
"""
import numpy as np
import scipy.sparse as sp

import curves as cv
import headflow as hf

H_TOP = 3.0


class NonFiniteError(FloatingPointError):
    """A non-finite state, residual or Jacobian entry; the message names the first unknown affected."""


class Model:
    def __init__(self, mesh, soil, channels=True, mode="inhouse", eps=5e-4, krmean=None, bottom_head=None, materials=None,
                 delta=None, slope=0.0, sheet_slope=cv.SLOPE, open_end_H=None, surface="kinematic", surface_end="normal",
                 g0=1e-4, ground_Ks=None, fill=None):
        """fill: the fill's material (a dict as curves.FILL; None, the default, is curves.FILL).
        bottom_head and materials are verification options (V5: a water table held at the base; V6: a given map of
        soil 0 and fill 1). Both are off in every read run. slope: the soil slope S = sin theta; sheet_slope: the slope in
        the sheet's coefficient (registration 68de303 §2.1); the defaults are the level soil under the sheet at 0.02.
        open_end_H: the outside potential of the open downslope end (registration d4df945 §2.3); None (the default) closes
        it. surface: "kinematic" (the sheet, the default) or "head" (headflow.py), with surface_end its downslope end and
        g0 its smoothing of the square root; sheet_slope has no part in "head". ground_Ks: a check option, one conductivity
        [m/d] for every cell (channels off)."""
        if surface not in ("kinematic", "head"):
            raise ValueError(f"surface law {surface}")
        self.surface, self.end, self.g0 = surface, hf.check_end(surface_end), float(g0)
        if surface == "kinematic" and (self.end != "normal" or g0 != 1e-4):
            raise ValueError("surface_end and g0 belong to the surface law 'head'")
        self.head_stats = hf.stats() if surface == "head" else None       # this run's surface solves
        if mode not in ("inhouse", "parflow"):
            raise ValueError(mode)
        if krmean is None:                                           # the in-house rule, or ParFlow's
            krmean = "arithmetic" if mode == "inhouse" else "upstream"
        if krmean not in ("upstream", "arithmetic") or (mode == "parflow" and krmean != "upstream"):
            raise ValueError(f"kr mean {krmean} in mode {mode}")
        self.krmean = krmean
        if delta is None:                                            # the C1 pond, in-house only (ParFlow-like: the kink)
            delta = eps / 50.0 if mode == "inhouse" else 0.0
        if mode == "parflow" and delta != 0.0:
            raise ValueError("the ParFlow-like mode keeps ParFlow's pond, max(p, 0)")
        self.delta = float(delta)
        if surface == "head" and not (mode == "inhouse" and self.delta > 0.0 and self.g0 > 0.0):
            raise ValueError("the surface law 'head' needs the mode 'inhouse', delta > 0 and g0 > 0")
        self.m, self.mode, self.channels, self.soil, self.eps = mesh, mode, channels, soil, eps
        fill_mat = cv.FILL if fill is None else fill
        self.cur = [cv.Curves(cv.SOILS[soil], eps), cv.Curves(fill_mat, eps)]
        nx, nz = mesh.nx, mesh.nz
        self.nc = mesh.ncell
        self.ns = nx if mode == "inhouse" else 0
        self.n = self.nc + self.ns
        mat = np.zeros((nz, nx), int)
        if channels:
            mat[mesh.fill_mask()] = 1
        self.mat = mat.ravel() if materials is None else np.asarray(materials, int).copy()                                   # 0 soil, 1 fill, per cell (row-major, row 0 at the base)
        self.fill = self.mat == 1
        Ks = np.where(self.mat == 1, fill_mat["Ks"], cv.SOILS[soil]["Ks"])
        if ground_Ks is not None:
            if channels or materials is not None:
                raise ValueError("ground_Ks is for a run without fills")
            Ks = np.full(mesh.ncell, float(ground_Ks))
        self.phi = np.where(self.mat == 1, fill_mat["theta_s"], cv.SOILS[soil]["theta_s"])
        self.V = (mesh.dz[:, None] * mesh.dx[None, :]).ravel()
        self.z = np.repeat(mesh.zc, nx)
        self.x = np.tile(mesh.xc, nz)
        self.slope, self.sheet_slope = float(slope), float(sheet_slope)
        self.cos = np.sqrt(1.0 - self.slope * self.slope)            # 1.0 exactly at S = 0
        self.A_sheet = np.sqrt(self.sheet_slope) / cv.N_MANNING          # curves.py line 20's operations
        self.elev = self.z * self.cos - self.x * self.slope              # the gravity term of Phi: z at S = 0
        self.elev_s = H_TOP * self.cos - mesh.xc * self.slope            # the surface's (3 m at S = 0)
        self.elev_b = 0.0 * self.cos - mesh.xc * self.slope              # V5's held head at z = 0 (0 at S = 0)
        I, J = np.meshgrid(np.arange(nx), np.arange(nz))
        I, J = I.ravel(), J.ravel()
        # interior faces: x then z; a -> b is +x or +z
        ax = (J * nx + I)[I < nx - 1]
        bx = ax + 1
        ix, jx = I[I < nx - 1], J[I < nx - 1]
        Tx = mesh.dz[jx] / (0.5 * mesh.dx[ix] / Ks[ax] + 0.5 * mesh.dx[ix + 1] / Ks[bx])
        az = (J * nx + I)[J < nz - 1]
        bz = az + nx
        iz, jz = I[J < nz - 1], J[J < nz - 1]
        Tz = mesh.dx[iz] / (0.5 * mesh.dz[jz] / Ks[az] + 0.5 * mesh.dz[jz + 1] / Ks[bz])
        self.fa = np.concatenate([ax, az])
        self.fb = np.concatenate([bx, bz])
        self.fT = np.concatenate([Tx, Tz])
        self.f_is_x = np.concatenate([np.ones(len(ax), bool), np.zeros(len(az), bool)])
        self.fA = np.concatenate([mesh.dz[jx], mesh.dx[iz]])         # face areas per metre along the channel [m]
        self.top = (nz - 1) * nx + np.arange(nx)                 # the top cell of each column
        self.dxc = mesh.dx.copy()
        self.T_top = mesh.dx * Ks[self.top] / (0.5 * mesh.dz[-1])
        self.top_mat = self.mat[self.top]
        self.bottom_head = bottom_head
        self.bot = np.arange(nx)                                     # the bottom cell of each column
        self.T_bot = mesh.dx * Ks[self.bot] / (0.5 * mesh.dz[0])
        # the fill's faces with the soil (walls and base), outward = fill -> soil
        fa_fill, fb_fill = self.fill[self.fa], self.fill[self.fb]
        self.fx_faces = np.where(fa_fill != fb_fill)[0]
        self.fx_sign = np.where(fa_fill[self.fx_faces], 1.0, -1.0)
        self.fx_wall = self.f_is_x[self.fx_faces]
        self.open_H = None if open_end_H is None else float(open_end_H)
        if self.open_H is not None and mode != "inhouse":             # §2.3's rule is the in-house arithmetic mean
            raise ValueError("the open downslope end exists only in the mode 'inhouse'")
        if self.open_H is not None:                                   # the open downslope end (registration d4df945 §2.3)
            self.ob = (np.arange(nz) * nx + nx - 1).astype(int)       # the last column, base to top
            if self.fill[self.ob].any():
                raise ValueError("a fill touches the open downslope end")
            self.ob_h = 0.5 * float(mesh.dx[-1])
            self.ob_T = Ks[self.ob] * mesh.dz / self.ob_h
            self.ob_pb = self.open_H - self.z[self.ob] * self.cos + float(mesh.xe[-1]) * self.slope
            krb = np.empty(nz)
            for k, c in enumerate(self.cur):
                sel = self.mat[self.ob] == k
                if sel.any():
                    krb[sel] = c.kr(self.ob_pb[sel])[0]
            self.ob_krb = krb

    # ---- the curves of every cell, by material ---------------------------------------------------------------------
    def _curves(self, p, mats):
        S, dS, kr, dkr = (np.empty_like(p) for _ in range(4))
        for k, c in enumerate(self.cur):
            s = mats == k
            if s.any():
                S[s], dS[s] = c.S(p[s])
                kr[s], dkr[s] = c.kr(p[s])
        return S, dS, kr, dkr

    def storage(self, p):
        """Per cell: pore water phi S V and the specific-storage part Ss S p V [m^2]."""
        S = self._curves(p, self.mat)[0]
        return self.phi * S * self.V, cv.SS * S * p * self.V

    def scale(self):
        """The residual's weights: cell volume for a cell [m^2], column width for a surface unknown [m]."""
        return np.concatenate([self.V, self.dxc]) if self.ns else self.V.copy()

    # ---- the exchange between surface and soil -----------------------------------------------------------------------
    def top_kr(self, p_top):
        """kr of every column's top cell at the pressure p_top, by the cell's material."""
        kr = np.empty(self.m.nx)
        for k, c in enumerate(self.cur):
            sel = self.top_mat == k
            if sel.any():
                kr[sel] = c.kr(p_top[sel])[0]
        return kr

    def exchange(self, ps, p_top, kr_top):
        """Per column, for the surface pressures ps: the potential difference into the ground dPs, its upwind side (True:
        water enters the ground), kr of that side, the flow into the ground e [m^2/d] and de/dps."""
        krs = np.empty(self.m.nx)
        dkrs = np.empty(self.m.nx)
        for k, c in enumerate(self.cur):
            sel = self.top_mat == k
            if sel.any():
                krs[sel], dkrs[sel] = c.kr(ps[sel])
        dPs = (ps + self.elev_s) - (p_top + self.elev[self.top])         # = ps - p_top + sqrt(1 - S^2) dz_top / 2
        ups = dPs >= 0.0
        kre = np.where(ups, krs, kr_top)
        e = self.T_top * kre * dPs                                       # into the ground
        return dPs, ups, kre, e, self.T_top * (kre + dPs * np.where(ups, dkrs, 0.0))

    # ---- the residual and its Jacobian -----------------------------------------------------------------------------
    def residual(self, u, u_old, dt, rain, Qin, jac=True):
        if not np.all(np.isfinite(u)):
            raise NonFiniteError(f"state: unknown {int(np.argmax(~np.isfinite(u)))}")
        nc, nx = self.nc, self.m.nx
        p, p_old = u[:nc], u_old[:nc]
        S, dS, kr, dkr = self._curves(p, self.mat)
        S0 = self._curves(p_old, self.mat)[0]
        R = np.zeros(self.n)
        R[:nc] = self.V * (self.phi * (S - S0) + cv.SS * (S * p - S0 * p_old))
        rows, cols, vals = [np.arange(nc)], [np.arange(nc)], [self.V * (self.phi * dS + cv.SS * (dS * p + S))]
        # interior faces
        a, b, T = self.fa, self.fb, self.fT
        dPhi = (p[a] + self.elev[a]) - (p[b] + self.elev[b])
        if self.krmean == "upstream":
            up = dPhi >= 0.0
            kru = np.where(up, kr[a], kr[b])
            dka, dkb = np.where(up, dkr[a], 0.0), np.where(up, 0.0, dkr[b])
        else:                                                        # arithmetic mean: no direction switch
            kru = 0.5 * (kr[a] + kr[b])
            dka, dkb = 0.5 * dkr[a], 0.5 * dkr[b]
        F = T * kru * dPhi
        dFa = T * (kru + dPhi * dka)
        dFb = T * (-kru + dPhi * dkb)
        np.add.at(R, a, dt * F)
        np.add.at(R, b, -dt * F)
        rows += [a, a, b, b]
        cols += [a, b, a, b]
        vals += [dt * dFa, dt * dFb, -dt * dFa, -dt * dFb]
        top = self.top
        if self.bottom_head is not None:                             # V5 only: a held head at z = 0 below each column
            bt = self.bot
            dPb = (p[bt] + self.elev[bt]) - (self.bottom_head + self.elev_b)
            krb = self.cur[0].kr(np.full(nx, float(self.bottom_head)))[0]
            if self.krmean == "upstream":
                upb = dPb >= 0.0
                kb, dkb = np.where(upb, kr[bt], krb), np.where(upb, dkr[bt], 0.0)
            else:
                kb, dkb = 0.5 * (kr[bt] + krb), 0.5 * dkr[bt]
            Fb = self.T_bot * kb * dPb                                   # out of the column, downward
            R[bt] += dt * Fb
            rows += [bt]
            cols += [bt]
            vals += [dt * self.T_bot * (kb + dPb * dkb)]
        if self.mode == "inhouse":
            s_idx = nc + np.arange(nx)
            ps, ps_old = u[nc:], u_old[nc:]
            dPs, ups, kre, e, de_s = self.exchange(ps, p[top], kr[top])
            de_c = self.T_top * (-kre + dPs * np.where(ups, 0.0, dkr[top]))
            R[top] -= dt * e
            rows += [top, top]
            cols += [s_idx, top]
            vals += [-dt * de_s, -dt * de_c]
            hs, dhs = cv.pond(ps, self.delta)
            hs0 = cv.pond(ps_old, self.delta)[0]
            if self.surface == "kinematic":
                q, dq = self.sheet(hs)
            else:
                q, dqL, dqR = hf.face_flows(ps, self.dxc, self.slope, self.delta, self.g0, self.end)
            q_in = np.concatenate([[Qin], q[:-1]])
            R[nc:] = self.dxc * (hs - hs0) + dt * (q - q_in) - dt * rain * self.dxc + dt * e
            if self.surface == "kinematic":
                rows += [s_idx, s_idx, s_idx, s_idx[1:]]
                cols += [s_idx, s_idx, top, s_idx[:-1]]
                vals += [self.dxc * dhs + dt * dq * dhs, dt * de_s, dt * de_c, -dt * (dq * dhs)[:-1]]
            else:                                                        # tridiagonal: each face has two columns
                own = dqL.copy()
                own[1:] -= dqR
                rows += [s_idx, s_idx, s_idx, s_idx[1:], s_idx[:-1]]
                cols += [s_idx, s_idx, top, s_idx[:-1], s_idx[1:]]
                vals += [self.dxc * dhs + dt * own, dt * de_s, dt * de_c, -dt * dqL[:-1], dt * dqR]
            self._last = dict(F=F, e=e, q=q, h=hs)
        else:
            hs, dhs = cv.pond(p[top])
            hs0 = cv.pond(p_old[top])[0]
            q, dq = self.sheet(hs)
            q_in = np.concatenate([[Qin], q[:-1]])
            R[top] += self.dxc * (hs - hs0) + dt * (q - q_in) - dt * rain * self.dxc
            rows += [top, top[1:]]
            cols += [top, top[:-1]]
            vals += [self.dxc * dhs + dt * dq * dhs, -dt * (dq * dhs)[:-1]]
            # the exchange through the soil surface of each top cell, from the surface balance (the record's reader)
            e = (rain * self.dxc + (q_in - q)) - self.dxc * (hs - hs0) / dt
            self._last = dict(F=F, e=e, q=q, h=hs)
        if self.open_H is not None:                                    # the open downslope end, outward positive
            ob = self.ob
            dH = p[ob] - self.ob_pb + self.slope * self.ob_h
            km = 0.5 * (kr[ob] + self.ob_krb)
            Qb = self.ob_T * km * dH
            R[ob] += dt * Qb
            rows += [ob]
            cols += [ob]
            vals += [dt * self.ob_T * (km + 0.5 * dkr[ob] * dH)]
            self._last["B"] = Qb
        if not np.all(np.isfinite(R)):
            raise NonFiniteError(f"residual: unknown {int(np.argmax(~np.isfinite(R)))}")
        if not jac:
            return R, None
        Jv = np.concatenate(vals)
        if not np.all(np.isfinite(Jv)):
            bad = np.concatenate(rows)[~np.isfinite(Jv)][0]
            raise NonFiniteError(f"Jacobian: row {int(bad)}")
        Jm = sp.csc_matrix((Jv, (np.concatenate(rows), np.concatenate(cols))), shape=(self.n, self.n))
        return R, Jm

    def project_surface(self, u, u_old, dt, rain, Qin):
        """In-house mode: the surface unknowns solved exactly, column by column downslope, for the given cell pressures.

        Column i's surface residual dx (h - h_old) + dt (q - q_in) - dt r dx + dt e is increasing in p_s (h, q and e all
        are), and depends on the columns upslope only through q_in. So each column has one root, found by Newton steps
        kept inside a bracket (bisection when a step leaves it), in order from x = 0. Returns a copy of u with the surface
        part replaced; the cells are unchanged.

        With the surface law "head" a column depends on both neighbors, and headflow.solve finds all columns together."""
        nc, nx = self.nc, self.m.nx
        if self.surface == "head":
            v = u.copy()
            try:
                v[nc:] = hf.solve(self, u, u_old, dt, rain, Qin)
            except hf.NotConverged as e:
                raise NonFiniteError(f"surface solve: {e}") from None
            return v
        v = u.copy()
        p = u[:nc]
        hs0 = cv.pond(u_old[nc:], self.delta)[0]
        A = self.A_sheet
        delta = self.delta
        q_in = Qin
        for i in range(nx):
            try:
                v[nc + i], q_in = self._project_column(i, p, u, hs0, dt, rain, q_in, A, delta)
            except (OverflowError, ZeroDivisionError, ValueError) as e:   # Python's scalar powers raise; name the column
                raise NonFiniteError(f"surface projection: column {i}: {type(e).__name__} {e}") from None
        return v

    def _project_column(self, i, p, u, hs0, dt, rain, q_in, A, delta):
        """Column i's surface unknown for the given cell pressures and inflow q_in: returns (p_s, the sheet out of it)."""
        nc = self.nc
        if not (np.isfinite(u[nc + i]) and np.isfinite(p[self.top[i]])):
            raise NonFiniteError(f"surface projection: column {i}: non-finite start")
        t = self.top[i]
        ct = self.cur[self.top_mat[i]]
        krc = ct.kr_scalar(float(p[t]))[0]
        g0 = float(self.elev_s[i]) - (float(p[t]) + float(self.elev[t]))   # g = p_s + g0 = p_s - p_c + sqrt(1 - S^2) dz/2
        T, dx = float(self.T_top[i]), float(self.dxc[i])

        def f(ps):
            h, dh = cv.pond_scalar(ps, delta)
            q = A * h ** (5.0 / 3.0)
            dq = (5.0 / 3.0) * A * h ** (2.0 / 3.0)
            g = ps + g0
            if g >= 0.0:
                k, dk = ct.kr_scalar(ps)
                e, de = T * k * g, T * (k + g * dk)
            else:
                e, de = T * krc * g, T * krc
            return dx * (h - hs0[i]) + dt * (q - q_in) - dt * rain * dx + dt * e, dx * dh + dt * dq * dh + dt * de, q

        x = float(u[nc + i])
        lo, hi = x - 1.0, x + 1.0
        while f(lo)[0] > 0.0:
            lo -= 2.0 * (x - lo)
        while f(hi)[0] < 0.0:
            hi += 2.0 * (hi - x)
        x = min(max(x, lo), hi)
        for _ in range(200):
            fx, dfx, qx = f(x)
            if fx > 0.0:
                hi = x
            else:
                lo = x
            tol = 1e-15 * dx + 1e-15 * abs(dt * (q_in + rain * dx))
            if abs(fx) <= tol or hi - lo <= 1e-15 * max(1.0, abs(x)):
                break
            xn = x - fx / dfx if dfx > 0.0 else 0.5 * (lo + hi)
            x = xn if lo < xn < hi else 0.5 * (lo + hi)
        return x, f(x)[2]

    def sheet(self, h):
        """curves.sheet with this model's coefficient: q = A h^(5/3) [m^2/d] and dq/dh (identical to it at 0.02)."""
        h = np.maximum(np.asarray(h, float), 0.0)
        return self.A_sheet * h ** (5.0 / 3.0), (5.0 / 3.0) * self.A_sheet * h ** (2.0 / 3.0)

    def pond_depth(self, u):
        """The pond depth of every column for state u (the residual's own pond function)."""
        if self.ns:
            return cv.pond(u[self.nc:], self.delta)[0]
        return cv.pond(u[self.top], 0.0)[0]

    def last_fluxes(self):
        """The face flows of the last residual evaluation [m^2/d]: F (interior faces, a -> b), e (into the ground per
        column), q (sheet out of each column), h (pond depth per column)."""
        return self._last
