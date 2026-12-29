"""The head-driven surface flow (package 1 step A; registration docs/plans/2026-12-29-package1-step-a-registration.md §2).

Each column has one surface unknown p_s. Between a column and the next one down slope (d the distance of their centres):
G = S - (m_next - m) / d with m = max(p_s, 0), q = h_up^(5/3) / n * phi(G), phi(G) = G / (G^2 + g0^2)^(1/4), and h_up the
depth of the column that the water leaves. q is positive down slope. The upslope face of column 0 carries the given inflow.
The downslope face of the last column is "normal" (G = S), "closed" (no flow) or ("depth", h): G from the depth h half a
column away, and h is the upwind depth if the water comes in.

solve() finds every p_s for given cell pressures, all columns together: Newton on the tridiagonal system with a line search
on the sum of |residual|, in the variable v = h(p_s) + c p_s. c is the column's exchange stiffness dt T kr / dx, so that v
is near the depth where the column is wet and a scaled suction where it is dry, and dF/dv does not vanish on a dry column.
If the line search finds no lower point, one sweep down slope and one up slope solve the columns one at a time (a column's
residual increases with its own v and does not increase with a neighbor's).

A deep pool at rest is very stiff (dq/dp grows with h^(5/3) / g0^(1/2)), so the round-off of p_s leaves a residual far above
TOL. Each column's residual is therefore also accepted within the change that ROUND rounding errors of the p_s make in it
(from the Jacobian), and never above MOST, the solver's own tolerance. Where round-off alone exceeds MOST, no p_s passes: the
solve gives up after STALL iterations without halving its residual, and the step is shortened. stats() counts how every solve
of a run ended.
"""
import numpy as np
from scipy.linalg import solve_banded
from scipy.optimize import brentq

import curves as cv

A = 1.0 / cv.N_MANNING            # q = A h_up^(5/3) phi(G) [m^2/d]
C_MIN = 1e-12                     # the least c of v = h + c p_s
TOL = 1e-12                       # the solve's aim: the largest |residual| / column width [m]
FLOOR = 1e-10                     # accepted only where the line search finds no lower point
ROUND = 4.0                       # rounding errors of p_s allowed in a column's residual
MOST = 1e-8                       # no residual / column width above this is accepted (the solver's tolerance) [m]
STALL = 10                        # iterations without halving the residual after which a solve below NEAR gives up
NEAR = 1e-6                       # [m]
MAX_ITER = 200


class NotConverged(FloatingPointError):
    """The surface solve found no solution within FLOOR."""


def stats():
    """A run's counts of its surface solves: accepted within TOL (at_aim), by the round-off rule, within FLOOR where no
    trial point was lower, and given up, with the largest |residual| / column width that was accepted [m]."""
    return dict(at_aim=0, by_round_off=0, at_floor=0, gave_up=0, largest_accepted_m=0.0)


def phi(G, g0):
    return G / np.sqrt(np.sqrt(G * G + g0 * g0))


def dphi(G, g0):
    s = G * G + g0 * g0
    return (0.5 * G * G + g0 * g0) / (s * np.sqrt(np.sqrt(s)))


def surface_pressure(h, delta):
    """The p_s of a stored depth h: the inverse of curves.pond (0 for a dry column)."""
    h = np.maximum(np.asarray(h, float), 0.0)
    return np.where(h < 0.5 * delta, np.sqrt(2.0 * delta * h), h + 0.5 * delta)


def check_end(end):
    if end in ("normal", "closed"):
        return end
    if isinstance(end, (tuple, list)) and len(end) == 2 and end[0] == "depth" and end[1] >= 0.0:
        return ("depth", float(end[1]))
    raise ValueError(f"downslope surface end {end!r}")


def face_flows(ps, dx, S, delta, g0, end):
    """The flow out of every column's downslope face q [m^2/d] (positive down slope), its derivative with respect to the
    column's own p_s (dqL) and, for every face between two columns, with respect to the p_s down slope (dqR)."""
    h, dh = cv.pond(ps, delta)
    m, dm = np.maximum(ps, 0.0), (ps > 0.0).astype(float)
    nx = len(ps)
    q, dqL = np.zeros(nx), np.zeros(nx)
    d = 0.5 * (dx[:-1] + dx[1:])
    G = S - (m[1:] - m[:-1]) / d
    down = G >= 0.0
    hu, dhu = np.where(down, h[:-1], h[1:]), np.where(down, dh[:-1], dh[1:])
    f, df = phi(G, g0), dphi(G, g0)
    K = A * hu ** (5.0 / 3.0)
    dK = (5.0 / 3.0) * A * hu ** (2.0 / 3.0) * dhu
    q[:-1] = K * f
    dqL[:-1] = np.where(down, dK * f, 0.0) + K * df * dm[:-1] / d
    dqR = np.where(down, 0.0, dK * f) - K * df * dm[1:] / d
    if end == "normal":
        q[-1] = A * h[-1] ** (5.0 / 3.0) * phi(S, g0)
        dqL[-1] = (5.0 / 3.0) * A * h[-1] ** (2.0 / 3.0) * dh[-1] * phi(S, g0)
    elif end != "closed":
        he = end[1]
        de = 0.5 * dx[-1]
        Ge = S - (float(surface_pressure(he, delta)) - m[-1]) / de
        out = Ge >= 0.0
        hue = h[-1] if out else he
        K = A * hue ** (5.0 / 3.0)
        q[-1] = K * phi(Ge, g0)
        dK = (5.0 / 3.0) * A * hue ** (2.0 / 3.0) * dh[-1] if out else 0.0
        dqL[-1] = dK * phi(Ge, g0) + K * dphi(Ge, g0) * dm[-1] / de
    return q, dqL, dqR


def _pair(psL, psR, d, S, delta, g0):
    """face_flows' flow between two columns, for two floats."""
    G = S - (max(psR, 0.0) - max(psL, 0.0)) / d
    hu = cv.pond_scalar(psL if G >= 0.0 else psR, delta)[0]
    return A * hu ** (5.0 / 3.0) * G / (G * G + g0 * g0) ** 0.25


def solve(model, u, u_old, dt, rain, Qin):
    """The p_s of every column for the cell pressures of u and the step's old state u_old. It starts from u_old's surface,
    so the result does not depend on u's surface values. It counts its own end in model.head_stats."""
    count = model.head_stats
    try:
        ps, how, r = _solve(model, u, u_old, dt, rain, Qin)
    except NotConverged:
        count["gave_up"] += 1
        raise
    count[how] += 1
    count["largest_accepted_m"] = max(count["largest_accepted_m"], float(r))
    return ps


def _solve(model, u, u_old, dt, rain, Qin):
    """solve()'s p_s, the name of the rule that accepted it and its largest |residual| / column width."""
    nc, nx = model.nc, model.m.nx
    p_top, ps_old = u[:nc][model.top], u_old[nc:]
    if not (np.all(np.isfinite(p_top)) and np.all(np.isfinite(ps_old))):
        raise NotConverged("non-finite start")
    S, delta, g0, end, dx = model.slope, model.delta, model.g0, model.end, model.dxc
    kr_top = model.top_kr(p_top)
    h0 = cv.pond(ps_old, delta)[0]
    c = np.maximum(dt * model.T_top * kr_top / dx, C_MIN)
    vd = 0.5 * delta + c * delta                                      # v at p_s = delta

    def ps_of(v):
        low = 2.0 * v / (c + np.sqrt(c * c + 2.0 * np.maximum(v, 0.0) / delta))
        return np.where(v < vd, low, (v + 0.5 * delta) / (1.0 + c))

    def system(v):
        ps = ps_of(v)
        h, dh = cv.pond(ps, delta)
        q, dqL, dqR = face_flows(ps, dx, S, delta, g0, end)
        q_in = np.concatenate([[Qin], q[:-1]])
        e, de = model.exchange(ps, p_top, kr_top)[3:]
        F = dx * (h - h0) + dt * (q - q_in) - dt * rain * dx + dt * e
        return F, (ps, dh, de, dqL, dqR)

    def rounded(F, parts):
        """True where every column's residual is within the aim or within round-off."""
        ps, dh, de, dqL, dqR = parts
        own = dx * dh + dt * dqL + dt * de
        own[1:] -= dt * dqR
        size = np.abs(own * ps)
        size[:-1] += np.abs(dt * dqR * ps[1:])
        size[1:] += np.abs(dt * dqL[:-1] * ps[:-1])
        noise = ROUND * np.finfo(float).eps * size / dx
        return bool(np.all(np.abs(F / dx) <= np.clip(noise, TOL, MOST)))

    v = h0 + c * ps_old
    with np.errstate(all="ignore"):                                   # a wild trial point is rejected by its sum
        F, parts = system(v)
        best, since = np.inf, 0
        for it in range(MAX_ITER):
            r = np.abs(F / dx).max()
            if not np.isfinite(r):
                raise NotConverged(f"column {int(np.argmax(~np.isfinite(F)))}: non-finite residual")
            ps, dh, de, dqL, dqR = parts
            if rounded(F, parts):
                return ps, "at_aim" if r <= TOL else "by_round_off", r
            best, since = (r, 0) if r < 0.5 * best else (best, since + 1)
            if since >= STALL and r <= NEAR:
                break
            w = 1.0 / (dh + c)                                        # dp_s / dv
            diag = dx * dh + dt * dqL + dt * de
            diag[1:] -= dt * dqR
            diag *= w
            if not np.all(np.isfinite(diag)):                        # not to be hidden by the fallback value below
                raise NotConverged(f"column {int(np.argmax(~np.isfinite(diag)))}: non-finite derivative")
            ab = np.zeros((3, nx))
            ab[0, 1:] = dt * dqR * w[1:]
            ab[1] = np.where(diag > 0.0, diag, dx)
            ab[2, :-1] = -dt * dqL[:-1] * w[:-1]
            try:
                d = solve_banded((1, 1), ab, -F)
            except (np.linalg.LinAlgError, ValueError) as e:
                raise NotConverged(f"linear solve: {e}") from None
            total, lam = np.abs(F).sum(), 1.0
            while lam >= 2.0 ** -10:
                F2, parts2 = system(v + lam * d)
                if np.abs(F2).sum() <= (1.0 - 1e-4 * lam) * total:
                    v, F, parts = v + lam * d, F2, parts2
                    break
                lam *= 0.5
            else:
                if r <= FLOOR:
                    return ps, "at_floor", r
                v = _sweep(model, v, ps_of, c, vd, h0, p_top, kr_top, dt, rain, Qin)
                F, parts = system(v)
        else:
            it = MAX_ITER
        r = np.abs(F / dx).max()
        if rounded(F, parts):
            return parts[0], "at_aim" if r <= TOL else "by_round_off", r
    raise NotConverged(f"column {int(np.argmax(np.abs(F / dx)))}: residual {r:.3e} m after {it} iterations")


def _sweep(model, v, ps_of, c, vd, h0, p_top, kr_top, dt, rain, Qin):
    """One column-by-column sweep down slope and one up slope, each column solved exactly with its neighbors held."""
    nx = model.m.nx
    S, delta, g0, end, dx = model.slope, model.delta, model.g0, model.end, model.dxc
    v = v.copy()
    ps = np.array(ps_of(v))
    for i in list(range(nx)) + list(range(nx - 1, -1, -1)):
        ct = model.cur[model.top_mat[i]]
        ci, vdi, dxi = float(c[i]), float(vd[i]), float(dx[i])
        g = float(model.elev_s[i]) - (float(p_top[i]) + float(model.elev[model.top[i]]))
        T, krc = float(model.T_top[i]), float(kr_top[i])

        def ps_one(x):
            if x < vdi:
                return 2.0 * x / (ci + np.sqrt(ci * ci + 2.0 * max(x, 0.0) / delta))
            return (x + 0.5 * delta) / (1.0 + ci)

        def f(x):
            pi = float(ps_one(x))
            q_in = Qin if i == 0 else _pair(ps[i - 1], pi, 0.5 * (dx[i - 1] + dxi), S, delta, g0)
            if i < nx - 1:
                q = _pair(pi, ps[i + 1], 0.5 * (dxi + dx[i + 1]), S, delta, g0)
            else:
                q = face_flows(np.array([pi]), dx[-1:], S, delta, g0, end)[0][0]
            e = T * (ct.kr_scalar(pi)[0] if pi + g >= 0.0 else krc) * (pi + g)
            return dxi * (cv.pond_scalar(pi, delta)[0] - h0[i]) + dt * (q - q_in) - dt * rain * dxi + dt * e

        step = max(abs(v[i]), ci, 1e-6)
        lo, hi = v[i] - step, v[i] + step
        for _ in range(200):
            if f(lo) <= 0.0:
                break
            lo, step = lo - step, 2.0 * step
        for _ in range(200):
            if f(hi) >= 0.0:
                break
            hi, step = hi + step, 2.0 * step
        try:
            v[i] = brentq(f, lo, hi, xtol=1e-18, maxiter=200)
        except (ValueError, RuntimeError, OverflowError) as e:
            raise NotConverged(f"column {i}: {e}") from None
        ps[i] = ps_one(v[i])
    return v
