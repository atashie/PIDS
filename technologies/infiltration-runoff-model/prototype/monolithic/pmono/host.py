"""The host residual and its analytic Jacobian: ParFlow's cell-centred Richards discretization with the original
`OverlandFlow` boundary condition on the top cells, terrain-following grid off. Backward Euler; units m, d, m^3.

Each term follows ParFlow 3.15 `nl_function_eval.c` (the residual is in volume units, as ParFlow's `fval`):
- storage (lines 404, 471): phi V (S - S_old) + Ss V (p S - p_old S_old);
- interior faces (lines 760-853, `tfgupwind` 0 with zero subsurface slopes when `TerrainFollowingGrid` is off,
  solver_richards.c:562): x / y faces Ks_harm (p_a - p_b) / dx * kr_up * dy dz_k, kr from the cell with
  (p_a - p_b) >= 0, else from the other; z faces Ks_harmDZ ((p_a - p_b) / sep - 1) kr_up * dx dy with sep the mean of
  the two thicknesses and kr from the lower cell when the bracket is >= 0; each face multiplied by its FB factor;
- closed side and bottom faces (`FluxConst` 0, parflow_host.build_host_run);
- the top face (lines 1659-1685): the rain flux -dt * area * rain, the pond area (max(p, 0) - max(p_old, 0)) and the
  overland divergence dt [dy (ke - kw) + dx (kn - ks)], with ke ... from `overlandflow_eval.c` (OverlandFlowEval,
  CALCFCN): each top cell's velocity q = -sign(S) sqrt|S| / n max(p, 0)^(5/3) per axis, the face value
  max(q_left, 0) - max(-q_right, 0), and q = 0 outside the domain. The pond is the top cell's pressure (no separate
  surface unknown), as in ParFlow;
- the outflow meter (`overlandsum.c`, called after the step with the new pressure, solver_richards.c:3691): the edge
  cells' outward q times the edge length, so the meter is the boundary part of the residual.
"""
import numpy as np
import scipy.sparse as sp


def _hmean(a, b):
    """HarmonicMean (solver.h:44)."""
    s = a + b
    return np.where(s != 0, 2.0 * a * b / np.where(s != 0, s, 1.0), 0.0)


def _hmean_dz(a, b, c, d):
    """HarmonicMeanDZ (solver.h:46): (c + d) a b / (b c + a d)."""
    den = b * c + a * d
    return np.where(den != 0, (c + d) * a * b / np.where(den != 0, den, 1.0), 0.0)


class OldState:
    """The state at the start of the step: pressure, saturation and pond."""
    __slots__ = ("p", "S", "pond")

    @classmethod
    def of(cls, host, p):
        o = cls()
        o.p = np.array(p, float).reshape(host.shape)
        o.S = host.box.soil.sat(o.p)[0]
        o.pond = np.maximum(o.p[-1], 0.0)
        return o


class Host:
    def __init__(self, box):
        b = self.box = box
        nz, ny, nx = self.shape = (b.nz, b.ny, b.nx)
        N = self.N = b.n
        self.V = b.cell_volume()
        dz = b.dz
        self.Cx = (b.dy * dz)[:, None, None] * _hmean(b.Ks[:, :, :-1], b.Ks[:, :, 1:]) / b.dx * b.fbx
        self.Cy = (b.dx * dz)[:, None, None] * _hmean(b.Ks[:, :-1, :], b.Ks[:, 1:, :]) / b.dy * b.fby
        za, zb = dz[:-1, None, None], dz[1:, None, None]
        self.sep = 0.5 * (za + zb)
        self.Cz = b.area * _hmean_dz(b.Ks[:-1], b.Ks[1:], za, zb) * b.fbz
        self.ax = np.sqrt(np.abs(b.sx)) / b.n_man * -np.sign(b.sx)            # q_x = ax max(p, 0)^(5/3)
        self.ay = np.sqrt(np.abs(b.sy)) / b.n_man * -np.sign(b.sy)
        idx = np.arange(N).reshape(self.shape)
        top = idx[-1]
        pairs = [(idx[:, :, :-1], idx[:, :, 1:]), (idx[:, :-1, :], idx[:, 1:, :]), (idx[:-1], idx[1:]),
                 (top[:, :-1], top[:, 1:]), (top[:-1, :], top[1:, :])]
        rows, cols = [idx.ravel()], [idx.ravel()]
        for a, c in pairs:
            a, c = a.ravel(), c.ravel()
            rows += [a, a, c, c]
            cols += [a, c, a, c]
        rows, cols = np.concatenate(rows), np.concatenate(cols)
        uniq, self._inv = np.unique(cols.astype(np.int64) * N + rows, return_inverse=True)
        self._indices = (uniq % N).astype(np.int32)
        self._indptr = np.concatenate([[0], np.cumsum(np.bincount(uniq // N, minlength=N))]).astype(np.int32)
        self._nnz = uniq.size

    # ---- meters -------------------------------------------------------------------------------------------------
    def soil_water(self, p):
        """Sum of phi S V [m^3] (parflow_host.storage_of)."""
        p = np.asarray(p, float).reshape(self.shape)
        return float((self.box.porosity * self.box.soil.sat(p)[0] * self.V).sum())

    def ss_water(self, p):
        """Sum of Ss V p S [m^3]: the specific-storage store, whose change ParFlow's ledger reports as dS_ss."""
        p = np.asarray(p, float).reshape(self.shape)
        return float((self.box.Ss * self.V * p * self.box.soil.sat(p)[0]).sum())

    def pond_volume(self, p):
        return float(self.box.area * np.maximum(np.asarray(p, float).reshape(self.shape)[-1], 0.0).sum())

    def edge_out(self, p):
        """Overland outflow rate [m^3/d] through each domain edge, per edge cell: north (y = W, by column), south,
        east (x = L, by row), west."""
        h = np.maximum(np.asarray(p, float).reshape(self.shape)[-1], 0.0) ** (5.0 / 3.0)
        qx, qy = self.ax * h, self.ay * h
        b = self.box
        return dict(north=b.dx * np.maximum(qy[-1], 0.0), south=b.dx * np.maximum(-qy[0], 0.0),
                    east=b.dy * np.maximum(qx[:, -1], 0.0), west=b.dy * np.maximum(-qx[:, 0], 0.0))

    # ---- residual and Jacobian --------------------------------------------------------------------------------------
    def residual(self, p, old, dt, rain, src=None, jacobian=False):
        """F(p) [m^3] for one backward-Euler step of length dt from `old`; rain [m/d] scalar or (ny, nx); src [m^3/d] per
        cell (into the soil) or None. With jacobian=True also dF/dp (CSC)."""
        b = self.box
        p = np.asarray(p, float).reshape(self.shape)
        S, dS = b.soil.sat(p)
        kr, dkr = b.soil.kr(p)
        F = b.porosity * self.V * (S - old.S) + b.Ss * self.V * (p * S - old.p * old.S)
        vals = []
        if jacobian:
            diag = b.porosity * self.V * dS + b.Ss * self.V * (S + p * dS)
        # subsurface faces
        for C, sl_a, sl_b, axis in ((self.Cx, np.s_[:, :, :-1], np.s_[:, :, 1:], "x"), (self.Cy, np.s_[:, :-1, :], np.s_[:, 1:, :], "y"),
                                    (self.Cz, np.s_[:-1], np.s_[1:], "z")):
            pa, pb = p[sl_a], p[sl_b]
            if axis == "z":
                diff = (pa - pb) / self.sep - 1.0
                g = 1.0 / self.sep
            else:
                diff = pa - pb
                g = 1.0
            up = diff >= 0
            krf = np.where(up, kr[sl_a], kr[sl_b])
            u = C * diff * krf
            F[sl_a] += dt * u
            F[sl_b] -= dt * u
            if jacobian:
                dua = C * (krf * g + diff * np.where(up, dkr[sl_a], 0.0))
                dub = C * (-krf * g + diff * np.where(up, 0.0, dkr[sl_b]))
                vals += [dt * dua, dt * dub, -dt * dua, -dt * dub]
        # the top face: rain, pond, overland
        top = p[-1]
        h = np.maximum(top, 0.0)
        h53, dh53 = h ** (5.0 / 3.0), (5.0 / 3.0) * h ** (2.0 / 3.0)
        qx, qy, dqx, dqy = self.ax * h53, self.ay * h53, self.ax * dh53, self.ay * dh53
        G = np.zeros_like(top)
        dG = np.zeros_like(top)
        ovl = []
        for q, dq, w, sl_c, sl_e in ((qx, dqx, b.dy, np.s_[:, :-1], np.s_[:, 1:]), (qy, dqy, b.dx, np.s_[:-1, :], np.s_[1:, :])):
            f = np.maximum(q[sl_c], 0.0) - np.maximum(-q[sl_e], 0.0)
            G[sl_c] += w * f
            G[sl_e] -= w * f
            if jacobian:
                dfc = np.where(q[sl_c] > 0, dq[sl_c], 0.0)
                dfe = np.where(q[sl_e] < 0, dq[sl_e], 0.0)
                ovl += [dt * w * dfc, dt * w * dfe, -dt * w * dfc, -dt * w * dfe]
        for q, dq, w, sl, sign in ((qx, dqx, b.dy, np.s_[:, 0], -1.0), (qx, dqx, b.dy, np.s_[:, -1], 1.0),
                                   (qy, dqy, b.dx, np.s_[0, :], -1.0), (qy, dqy, b.dx, np.s_[-1, :], 1.0)):
            G[sl] += w * np.maximum(sign * q[sl], 0.0)                    # the outward boundary faces
            if jacobian:
                dG[sl] += w * np.where(sign * q[sl] > 0, sign * dq[sl], 0.0)
        F[-1] += b.area * (h - old.pond) - dt * b.area * np.asarray(rain, float) + dt * G
        if src is not None:
            F -= dt * np.asarray(src, float).reshape(self.shape)
        if not jacobian:
            return F.ravel()
        diag[-1] += b.area * (top > 0) + dt * dG
        data = np.concatenate([diag.ravel()] + [v.ravel() for v in vals] + [v.ravel() for v in ovl])
        J = sp.csc_matrix((np.bincount(self._inv, weights=data, minlength=self._nnz), self._indices, self._indptr), shape=(self.N, self.N))
        return F.ravel(), J
