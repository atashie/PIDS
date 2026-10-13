"""A stack of 1-D planar Richards columns advanced together (W4b-1g K1, prereg 2026-10-03 §2.4).

Each column is `RadialRichards(geometry="planar")` -- cell-centred finite volume on the same log-graded grid from the wall
r_w to r_out, mixed-form storage, the Kirchhoff-mean flux, backward Euler, Newton with the exact tridiagonal Jacobian, the
same line search, tolerance and seepage-face rule -- written over a (columns x N) array so that one Newton iteration of
the whole stack is one banded LAPACK solve: the columns are decoupled blocks of one tridiagonal system (the coupling
entries are zero), so each block's elimination is its own column's. Per column the iteration logic is the standalone
model's (a converged column is frozen, the line search's step length is per column), so a column advanced over a given
step sequence reproduces the standalone column's march.

The stack holds no clock: `advance(idx, h_total, ...)` marches the columns `idx` from their own states over h_total with
one common adaptive step (the standalone controller on the worst column's Newton count; a carried step per column, the
subset starting from the smallest), so a subset can be re-advanced (the coupler's availability correction).

Wall kinds per column: NOFLOW, HEAD (psi_w), SEEPAGE (h_ae; soil -> wall only: a column whose solve would push water
into the soil is re-solved closed), FLUX (a prescribed face rate [m/d] in +r per unit wall area).

W4b-2 M5: `geometry="cylindrical"` makes every column `RadialRichards(geometry="cylindrical")` -- volumes per unit axial
length pi (r_{i+1}^2 - r_i^2), face areas 2 pi r -- for the drywell's stack of radial slices; I_wall / I_far / I_src stay
per unit WALL area (RadialRichards' convention) and FLUX stays per unit wall area. "planar" (the default) is K1's stack,
bit-identical (its areas are exactly 1). Far: Dirichlet psi_far,
NaN = closed. An optional volumetric source S [1/d] per column (K2) enters the residual as -dt S V and the ledger as
I_src. Ledger per column per step: dS = dt (Q_wall - Q_far) + dt S sum(V) to Newton tolerance; I_wall / I_far / I_src are
cumulative volumes per unit wall area (+ = into the soil / out at the far face / added)."""
import numpy as np
from scipy.linalg import solve_banded

NOFLOW, HEAD, SEEPAGE, FLUX = 0, 1, 2, 3


class PlanarStack:
    def __init__(self, soil, r_w, r_out, m, n=96, dt0=1e-8, rtol=1e-10, max_newton=30, geometry="planar"):
        if geometry not in ("planar", "cylindrical"):
            raise ValueError("geometry must be planar|cylindrical")
        self.soil, self.r_w, self.r_out, self.m, self.n = soil, float(r_w), float(r_out), int(m), int(n)
        self.rtol, self.max_newton, self.dt0 = rtol, max_newton, dt0
        self.geometry = geometry
        rf = r_w * (r_out / r_w) ** np.linspace(0.0, 1.0, n + 1)        # RadialRichards' faces
        self.r_f = rf
        self.r_c = 0.5 * (rf[:-1] + rf[1:])
        if geometry == "cylindrical":
            self.V = np.pi * (rf[1:] ** 2 - rf[:-1] ** 2)                 # per unit axial length
            self.A_f = 2.0 * np.pi * rf
        else:
            self.V = np.diff(rf)                                          # planar: per unit wall area
            self.A_f = np.ones(n + 1)
        self.A_wall = float(self.A_f[0])
        self.d_c = np.diff(self.r_c)
        self.d_w = self.r_c[0] - r_w
        self.d_far = r_out - self.r_c[-1]
        self.psi = None
        self.I_wall, self.I_far, self.I_src = np.zeros(m), np.zeros(m), np.zeros(m)
        self.carry = np.full(m, float(dt0))                               # the controller's carried step per column
        self.max_ledger_error = np.zeros(m)
        self.n_steps = 0
        self.n_fail = 0
        self.history = []
        self.monitor = None                                               # W4b-2w M33: a radial.WallMonitor over the m columns, or None
        self.recorder = None                                              # W4b-2c M34: a list of the accepted steps' (h, Q[:, 0]), or None

    # ---- state ----
    def set_initial(self, psi_i):
        psi_i = np.broadcast_to(np.asarray(psi_i, float), (self.m,))
        self.psi = np.repeat(psi_i[:, None], self.n, axis=1).copy()
        self.I_wall[:] = 0.0; self.I_far[:] = 0.0; self.I_src[:] = 0.0
        self.carry[:] = self.dt0
        self.max_ledger_error[:] = 0.0
        self.S0 = self.storage_cols()

    def state(self, idx=None):
        idx = np.arange(self.m) if idx is None else np.asarray(idx, int)
        return dict(idx=idx.copy(), psi=self.psi[idx].copy(), I_wall=self.I_wall[idx].copy(), I_far=self.I_far[idx].copy(),
                    I_src=self.I_src[idx].copy(), carry=self.carry[idx].copy(), max_ledger_error=self.max_ledger_error[idx].copy())

    def restore(self, st):
        idx = st["idx"]
        self.psi[idx] = st["psi"]
        self.I_wall[idx], self.I_far[idx], self.I_src[idx] = st["I_wall"], st["I_far"], st["I_src"]
        self.carry[idx], self.max_ledger_error[idx] = st["carry"], st["max_ledger_error"]

    def storage_cols(self, idx=None):
        p = self.psi if idx is None else self.psi[np.asarray(idx, int)]
        return np.sum(self.soil.theta(p) * self.V, axis=1)

    def ledger_closure(self, idx=None):
        """Per column |dS - (I_wall - I_far + I_src)| / max(|dS|, |I_wall|) (RadialRichards.ledger_closure + the source)."""
        idx = np.arange(self.m) if idx is None else np.asarray(idx, int)
        dS = (self.storage_cols(idx) - self.S0[idx]) / self.A_wall            # per unit wall area (RadialRichards.dS_per_wall)
        return np.abs(dS - (self.I_wall[idx] - self.I_far[idx] + self.I_src[idx])) / np.maximum(np.maximum(np.abs(dS), np.abs(self.I_wall[idx])), 1e-30)

    # ---- the discrete operator over k columns ----
    def _soil(self, psi):
        """theta, K, capacity at psi, each by `vg.VanGenuchten`'s own expressions (the effective saturation computed once,
        the arithmetic unchanged, so the values are the standalone model's)."""
        s = self.soil
        m, nn, sc = s.m, s.n, s.Sc
        u = s.alpha * np.maximum(-psi, 0.0)
        un = u ** nn
        se = np.minimum((1.0 + un) ** (-m) / sc, 1.0)
        theta = s.theta_r + se * (s.theta_s - s.theta_r)
        num = 1.0 - (1.0 - (se * sc) ** (1.0 / m)) ** m
        den = 1.0 - (1.0 - sc ** (1.0 / m)) ** m
        K = s.Ks * se ** s.L * (num / den) ** 2
        c_vg = ((s.theta_s - s.theta_r) * s.alpha * m * nn * u ** (nn - 1.0) * (1.0 + un) ** (-m - 1.0))
        C = np.where(psi < s.h_s, c_vg / sc, 0.0)
        return theta, K, C

    def _fluxes(self, psi, kind, val, far):
        s = self.soil
        phi = s.phi(psi)
        k = psi.shape[0]
        Q = np.zeros((k, self.n + 1))
        A = self.A_f
        Q[:, 1:-1] = -A[1:-1] * (phi[:, 1:] - phi[:, :-1]) / self.d_c
        hs = (kind == HEAD) | (kind == SEEPAGE)
        if hs.any():
            Q[hs, 0] = -A[0] * (phi[hs, 0] - s.phi(val[hs])) / self.d_w
        fx = kind == FLUX
        if fx.any():
            Q[fx, 0] = A[0] * val[fx]
        fd = np.isfinite(far)
        if fd.any():
            Q[fd, -1] = -A[-1] * (s.phi(far[fd]) - phi[fd, -1]) / self.d_far
        return Q

    def _residual_jac(self, psi, theta_n, dt, kind, val, far, src):
        """(F, (upper, diag, lower), Q, theta) on k columns."""
        Q = self._fluxes(psi, kind, val, far)
        theta, K, C = self._soil(psi)
        F = (theta - theta_n) * self.V - dt * (Q[:, :-1] - Q[:, 1:])
        if src is not None:
            F = F - dt * src[:, None] * self.V
        diag = C * self.V
        upper = np.zeros_like(psi)
        lower = np.zeros_like(psi)
        a_over_d = self.A_f[1:-1] / self.d_c
        diag[:, :-1] += dt * K[:, :-1] * a_over_d
        diag[:, 1:] += dt * K[:, 1:] * a_over_d
        upper[:, 1:] = -dt * K[:, 1:] * a_over_d
        lower[:, :-1] = -dt * K[:, :-1] * a_over_d
        hs = (kind == HEAD) | (kind == SEEPAGE)
        diag[hs, 0] += dt * K[hs, 0] * self.A_f[0] / self.d_w
        fd = np.isfinite(far)
        diag[fd, -1] += dt * K[fd, -1] * self.A_f[-1] / self.d_far
        return F, (upper, diag, lower), Q, theta

    def _tol(self, theta, theta_n, dt, Q):
        dS = np.abs(np.sum((theta - theta_n) * self.V, axis=1))
        turnover = np.maximum(np.maximum(dS, np.abs(dt * Q[:, 0])), np.abs(dt * Q[:, -1]))
        floor = 1e-13 * float(np.max(self.V) * self.soil.theta_s)
        return np.maximum(self.rtol * turnover / self.n, floor)

    @staticmethod
    def _solve(ab3, rhs):
        upper, diag, lower = ab3
        k, n = rhs.shape
        ab = np.vstack([upper.reshape(-1), diag.reshape(-1), lower.reshape(-1)])
        return solve_banded((1, 1), ab, rhs.reshape(-1)).reshape(k, n)

    def _newton(self, psi0, theta_n, dt, kind, val, far, src):
        """Per column the standalone `_newton`, evaluated on the columns still iterating only. Returns (psi, Q, its,
        converged) per column; a column whose line search fails ends the solve (the step fails as a whole)."""
        k = psi0.shape[0]
        sub = (lambda a, i: None if a is None else a[i])
        psi = psi0.copy()
        F, ab, Q, TH = self._residual_jac(psi, theta_n, dt, kind, val, far, src)
        r0 = np.abs(F).max(axis=1)
        its = np.full(k, self.max_newton)
        conv = np.zeros(k, bool)
        act = np.arange(k)
        for it in range(0, self.max_newton + 1):
            done = r0[act] <= self._tol(TH[act], theta_n[act], dt, Q[act])
            conv[act[done]] = True
            its[act[done]] = it
            act = act[~done]
            if act.size == 0 or it == self.max_newton:
                break
            try:
                dpsi = self._solve(tuple(a[act] for a in ab), -F[act])
            except Exception:
                its[act] = it
                return psi, Q, its, np.zeros(k, bool)
            lam = np.ones(act.size)
            pend = np.arange(act.size)
            for _ in range(12):
                ia = act[pend]
                psi_t = psi[ia] + lam[pend][:, None] * dpsi[pend]
                F_t, ab_t, Q_t, TH_t = self._residual_jac(psi_t, theta_n[ia], dt, kind[ia], val[ia], far[ia], sub(src, ia))
                r_t = np.abs(F_t).max(axis=1)
                acc = np.isfinite(r_t) & (r_t < r0[ia])
                if acc.any():
                    ii = ia[acc]
                    psi[ii], F[ii], Q[ii], TH[ii], r0[ii] = psi_t[acc], F_t[acc], Q_t[acc], TH_t[acc], r_t[acc]
                    for a_, b_ in zip(ab, ab_t):
                        a_[ii] = b_[acc]
                pend = pend[~acc]
                if pend.size == 0:
                    break
                lam[pend] *= 0.5
            if pend.size:                                    # the line search failed: the standalone returns unconverged
                its[act[pend]] = it
                return psi, Q, its, np.zeros(k, bool)
        return psi, Q, its, conv

    def _step(self, idx, h, kind, val, far, src):
        """One backward-Euler step of the columns idx; all-or-nothing. Returns (ok, max Newton iterations)."""
        psi0 = self.psi[idx]
        theta_n = self._soil(psi0)[0]
        S_n = np.sum(theta_n * self.V, axis=1)
        psi, Q, its, ok = self._newton(psi0, theta_n, h, kind, val, far, src)
        if ok.all():
            sp = (kind == SEEPAGE) & (Q[:, 0] > 0.0)       # the seepage face would push water INTO the soil: closed
            if sp.any():
                kind2 = kind[sp].copy(); kind2[:] = NOFLOW
                p2, Q2, its2, ok2 = self._newton(psi0[sp], theta_n[sp], h, kind2, val[sp], far[sp], None if src is None else src[sp])
                psi[sp], Q[sp], its[sp], ok[sp] = p2, Q2, its2, ok2
        if not ok.all():
            return False, int(its.max())
        self.psi[idx] = psi
        S_new = np.sum(self._soil(psi)[0] * self.V, axis=1)
        dS = S_new - S_n
        add = 0.0 if src is None else h * src * float(np.sum(self.V))
        flux = h * (Q[:, 0] - Q[:, -1]) + add
        mass_floor = 1e-12 * float(np.max(self.V) * self.soil.theta_s) * self.n
        err = np.abs(dS - flux) / np.maximum(np.maximum(np.abs(dS), np.abs(h * Q[:, 0])), mass_floor)
        self.max_ledger_error[idx] = np.maximum(self.max_ledger_error[idx], err)
        self.I_wall[idx] += h * Q[:, 0] / self.A_wall
        self.I_far[idx] += h * Q[:, -1] / self.A_wall
        if src is not None:
            self.I_src[idx] += add / self.A_wall
        self.n_steps += 1
        if self.monitor is not None:                                      # W4b-2w M33: a diagnostic; the march is unchanged
            self.monitor.see(h, self.soil.phi(psi)[:, 0], Q[:, 0], cols=idx)
        if self.recorder is not None:                                     # W4b-2c M34: a diagnostic; the march is unchanged
            self.recorder.append((h, Q[:, 0].copy()))
        return True, int(its.max())

    def advance(self, idx, h_total, kind, val, far, src=None, dt_max_frac=1.0 / 64):
        """March the columns idx over h_total with one common adaptive step (`RadialRichards.advance_to`'s controller on
        the worst column; the subset starts from its smallest carried step)."""
        idx = np.asarray(idx, int)
        kind = np.asarray(kind, int); val = np.asarray(val, float); far = np.asarray(far, float)
        src = None if src is None else np.asarray(src, float)
        if idx.size == 0 or h_total <= 0.0:
            return self
        dt_cap = h_total * dt_max_frac
        eps = 1e-12 * max(1.0, abs(h_total))
        t, dt = 0.0, float(self.carry[idx].min())
        while t < h_total - eps:
            h_nat = min(dt, dt_cap)
            h = min(h_nat, h_total - t)
            truncated = h < h_nat
            ok, it = self._step(idx, h, kind, val, far, src)
            self.history.append((t, h, ok, it))
            if len(self.history) > 400:
                del self.history[:-400]
            if ok:
                t += h
                if truncated:
                    pass
                elif it <= 3:
                    dt = h * 2.0
                elif it <= 5:
                    dt = h * 1.5
                else:
                    dt = h
            else:
                self.n_fail += 1
                dt = h * 0.5
                if dt < 1e-14:
                    err = RuntimeError(f"PlanarStack: dt collapse at t={t:.3e} of {h_total:.3e}")
                    err.state = dict(idx=idx.copy(), psi=self.psi[idx].copy(), kind=kind.copy(), val=val.copy(), far=far.copy(),
                                     history=list(self.history))
                    raise err
        self.carry[idx] = dt
        return self

    def replay(self, idx, h, kinds, vals, far, carry):
        """W4b-2c M34 (prereg 2026-10-13 §2.2, §7 deviation 1 (f)): march the columns `idx` over exactly the steps `h`, column j
        at step i under kinds[j, i] / vals[j, i] (its contact's own wall up to its first capped step -- the march itself, column by
        column -- then FLUX at its capped rate [per unit wall area]); a step that fails is halved, under the same walls, until it
        succeeds; then set the carried step to `carry`. Returns the number of subdivisions."""
        idx = np.asarray(idx, int)
        far = np.asarray(far, float)
        kinds = np.asarray(kinds, int)
        vals = np.asarray(vals, float)
        n_sub = 0
        for i, hh in enumerate(h):
            kd, v = kinds[:, i].copy(), vals[:, i].copy()
            todo = [float(hh)]
            while todo:
                x = todo.pop()
                ok, it = self._step(idx, x, kd, v, far, None)
                self.history.append((None, x, ok, it))
                if len(self.history) > 400:
                    del self.history[:-400]
                if ok:
                    continue
                self.n_fail += 1
                n_sub += 1
                if x < 2e-14:
                    raise RuntimeError(f"PlanarStack.replay: step collapse ({x:.3e})")
                todo += [0.5 * x, 0.5 * x]
        self.carry[idx] = np.asarray(carry, float)
        return n_sub
