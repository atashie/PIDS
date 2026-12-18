"""Newton's method and the step rule (registration 5df0baf §2.2 items 4, 7, 8).

Newton: the exact Jacobian, a direct sparse LU (scipy splu), and a backtracking line search on the SAME norm as the stop:
the largest scaled residual, |R_k| / w_k, with w the cell volume (cells) or the column width (surface unknowns). A trial
point is accepted when that norm falls by at least 1e-4 lambda (Armijo on the max norm); lambda halves down to 2^-10.
In the in-house mode the surface unknowns are eliminated: at the step's start and at every trial point they are solved
exactly for the cells' pressures (Model.project_surface), so the surface residuals are zero there and the full-Jacobian
step for the cells is the Newton step of the reduced system.

Fallback (pseudo-transient continuation; Kelley and Keyes 1998): when the line search fails, the same step is solved on from
the current iterate by iterations (J + diag(V / tau)) d = -R on the cells (the surface still eliminated), with tau grown
by the ratio of successive max norms (switched evolution relaxation) from 1; once tau reaches 1e6 the pseudo-capacity is
negligible and ordinary Newton with the line search finishes. The residual and the stop are unchanged, so it converges to
the same solution; runs whose line search never fails are bit-identical with or without it (a test). It exists for the
fill's top at the moment its surface ponds: the full fill has almost no storage between its last unsaturated state and the
pond's start, Newton's linear model predicts a jump of centimetres, and no line search along that direction descends (§9).
The step's log records its use.

Steps: backward Euler. A step that fails (line search, iteration limit, singular matrix or a non-finite value) is retried at
half its length from the same start. After an accepted step the next one grows by 1.5 if Newton took at most 4 iterations,
stays if it took 5 to 8, and shrinks by 0.7 otherwise, up to dt_max. Each phase (a forcing interval) starts at dt_start.
A step shortened to end on a phase end (a reading time) is a landing step. A failed attempt that would need a step under
dt_min stops the run as stalled.
"""
import time
from dataclasses import dataclass, asdict

import numpy as np
import scipy.sparse.linalg as spla

from model import NonFiniteError


@dataclass
class Settings:
    tol: float = 1e-8
    max_newton: int = 20
    ls_min: float = 2.0 ** -10
    armijo: float = 1e-4
    dt_max: float = 0.0025
    dt_start: float = 1e-4
    dt_min: float = 1e-7
    grow: float = 1.5
    shrink: float = 0.7
    ptc: bool = True
    ptc_tau0: float = 1.0
    ptc_max: int = 60
    ptc_switch: float = 1e6

    def asdict(self):
        return asdict(self)


def _block(model, k):
    """A readable name for unknown k: 'cell (i, j) soil|fill' or 'surface i'."""
    nx = model.m.nx
    if k >= model.nc:
        return f"surface {k - model.nc}"
    return f"cell ({k % nx}, {k // nx}) {'fill' if model.mat[k] == 1 else 'soil'}"


def _count(timer, key, t0):
    """Adds the time since t0 and one call to the counter `key` (assembly, projection or linear)."""
    if timer is not None:
        timer[key] += time.perf_counter() - t0
        timer["n_" + key] += 1


def _named(reason, rec):
    """A failed attempt's reason, with its non-finite trial points of the line search named (they were rejected points)."""
    n = rec.get("ls_nonfinite", 0)
    return f"{reason} (non-finite trial points: {n}, first: {rec['ls_nonfinite_first']})" if n else reason


def newton(model, u0, u_old, dt, rain, Qin, st, timer=None, info=None, beat=None):
    """Returns (ok, u, iterations, reason, block of the largest scaled residual, last norm). If `info` is a dict, it records
    the fallback's use (ptc_iters: the length of its tau history; ptc_norm: its final norm) and the line search's non-finite
    trial points (ls_nonfinite: their count; ls_nonfinite_first: the first one's message; ls_nonfinite_candidate: that
    state). A non-finite trial point is a rejected trial point (lambda halves), as any point without descent. `timer` counts
    every residual evaluation (assembly), surface projection and linear solve, with their times. `beat` is called at every
    Newton and fallback iteration (the run's wall-time checkpoint)."""
    w = model.scale()
    u = u0.copy()
    rec = info if info is not None else {}
    if timer is not None:
        for k in ("assembly", "projection", "linear"):
            timer.setdefault(k, 0.0)
            timer.setdefault("n_" + k, 0)

    def proj(x):
        if not model.ns:
            return x
        t0 = time.perf_counter()
        try:
            return model.project_surface(x, u_old, dt, rain, Qin)
        finally:
            _count(timer, "projection", t0)

    def evaluate(x, jac=True):
        t0 = time.perf_counter()
        try:
            return model.residual(x, u_old, dt, rain, Qin, jac=jac)
        finally:
            _count(timer, "assembly", t0)

    try:
        u = proj(u)
        R, J = evaluate(u)
    except NonFiniteError as e:
        return False, u, 0, f"non-finite: {e}", "", np.inf
    r = np.abs(R / w).max()
    for it in range(1, st.max_newton + 1):
        if beat is not None:
            beat()
        if r <= st.tol:
            return True, u, it - 1, "", _block(model, int(np.argmax(np.abs(R / w)))), r
        t0 = time.perf_counter()
        try:
            d = -spla.splu(J).solve(R)
        except RuntimeError as e:                               # a singular factor
            return False, u, it, _named(f"linear solve: {e}", rec), _block(model, int(np.argmax(np.abs(R / w)))), r
        finally:
            _count(timer, "linear", t0)
        if not np.all(np.isfinite(d)):
            return False, u, it, _named("non-finite: Newton update", rec), _block(model, int(np.argmax(~np.isfinite(d)))), r
        lam = 1.0
        failed_ls = False
        while True:
            v = u + lam * d
            try:
                v = proj(v)
                R2, _ = evaluate(v, jac=False)
                r2 = np.abs(R2 / w).max()
            except NonFiniteError as e:                         # a rejected trial point, logged by name
                r2 = np.inf
                rec["ls_nonfinite"] = rec.get("ls_nonfinite", 0) + 1
                if "ls_nonfinite_first" not in rec:
                    rec.update(ls_nonfinite_first=str(e), ls_nonfinite_candidate=np.array(v, copy=True),
                               ls_nonfinite_lambda=lam)
            if r2 <= (1.0 - st.armijo * lam) * r:
                break
            lam *= 0.5
            if lam < st.ls_min:
                failed_ls = True
                break
        if failed_ls:
            if not st.ptc:
                return False, u, it, _named("line search", rec), _block(model, int(np.argmax(np.abs(R / w)))), r
            return _ptc(model, u, R, J, r, u_old, dt, rain, Qin, st, timer, proj, evaluate, w, it, rec, beat)
        u = v
        try:
            R, J = evaluate(u)
        except NonFiniteError as e:
            return False, u, it, _named(f"non-finite: {e}", rec), "", np.inf
        r = np.abs(R / w).max()
    if r <= st.tol:
        return True, u, st.max_newton, "", _block(model, int(np.argmax(np.abs(R / w)))), r
    return False, u, st.max_newton, _named("iterations", rec), _block(model, int(np.argmax(np.abs(R / w)))), r


def _ptc(model, u, R, J, r, u_old, dt, rain, Qin, st, timer, proj, evaluate, w, it0, rec, beat=None):
    """The fallback: pseudo-transient continuation from the current iterate, then Newton with the line search. A non-finite
    update or value ends the attempt, named, and returns the candidate that caused it."""
    import scipy.sparse as sp
    nc = model.nc
    tau = st.ptc_tau0
    for k in range(1, st.ptc_max + 1):
        if beat is not None:
            beat()
        rec.update(ptc_iters=k - 1, ptc_norm=float(r))
        if r <= st.tol:
            return True, u, it0 + k - 1, "ptc", _block(model, int(np.argmax(np.abs(R / w)))), r
        if tau >= st.ptc_switch:
            ok, v, it2, reason, block, r2 = newton(model, u, u_old, dt, rain, Qin, _no_ptc(st), timer, rec, beat)
            rec.update(ptc_norm=float(r2))
            return ok, v, it0 + k + it2, ("ptc" if ok else f"ptc then {reason}"), block, r2
        D = np.zeros(model.n)
        D[:nc] = model.V / tau
        t0 = time.perf_counter()
        try:
            d = -spla.splu((J + sp.diags(D)).tocsc()).solve(R)
        except RuntimeError as e:
            return False, u, it0 + k, _named(f"ptc linear solve: {e}", rec), "", r
        finally:
            _count(timer, "linear", t0)
        v = u + d
        if not np.all(np.isfinite(d)):
            return False, v, it0 + k, _named("ptc non-finite: update", rec), _block(model, int(np.argmax(~np.isfinite(d)))), r
        try:
            v = proj(v)
            R2, J2 = evaluate(v)
        except NonFiniteError as e:
            return False, v, it0 + k, _named(f"ptc non-finite: {e}", rec), "", r
        r2 = np.abs(R2 / w).max()
        tau = min(tau * r / max(r2, 1e-300), 1e14)
        u, R, J, r = v, R2, J2, r2
    rec.update(ptc_iters=st.ptc_max, ptc_norm=float(r))
    if r <= st.tol:
        return True, u, it0 + st.ptc_max, "ptc", _block(model, int(np.argmax(np.abs(R / w)))), r
    return False, u, it0 + st.ptc_max, _named("ptc iterations", rec), _block(model, int(np.argmax(np.abs(R / w)))), r


def _no_ptc(st):
    from dataclasses import replace
    return replace(st, ptc=False)


def step_growth(iters, st):
    if iters <= 4:
        return st.grow
    if iters <= 8:
        return 1.0
    return st.shrink


def integrate(model, u0, phases, st, on_accept, on_fail, deadline=None, timer=None, on_tick=None):
    """Run the phases [(name, rain, duration, Qin)] from state u0. on_accept(t0, dt, u_old, u, phase, iters, landing, block)
    is called after every accepted step; on_fail(t0, dt, u_try, reason, iters, block) after every failed attempt;
    on_tick(t, u) with the last accepted state after every attempt and at every Newton and fallback iteration (the run's
    wall-time checkpoint; it must not change the state). Returns (outcome, t, u): 'completed', 'stalled' or 'capped'."""
    u = u0.copy()
    t = 0.0
    for k, (name, rain, dur, Qin) in enumerate(phases):
        t_end = t + dur
        dt = st.dt_start
        while t < t_end - 1e-12:
            if deadline is not None and time.time() > deadline:
                return "capped", t, u
            dt_try = min(dt, t_end - t)
            landing = dt_try < dt - 1e-15
            info = {}
            beat = (lambda: on_tick(t, u, info, dt_try)) if on_tick is not None else None
            ok, v, iters, reason, block, nrm = newton(model, u, u, dt_try, rain, Qin, st, timer, info, beat)
            if not ok:
                on_fail(t, dt_try, v, reason, iters, block, nrm, info)
                if on_tick is not None:
                    on_tick(t, u)
                dt = dt_try / 2.0
                if dt < st.dt_min:
                    return "stalled", t, u
                continue
            on_accept(t, dt_try, u, v, k, iters, landing, block if not reason else f"{reason}: {block}", nrm, info)
            u = v
            t = t_end if (t_end - t) - dt_try <= 1e-15 else t + dt_try
            if not landing:
                dt = min(dt_try * step_growth(iters, st), st.dt_max)
            if on_tick is not None:
                on_tick(t, u)
    return "completed", t, u
