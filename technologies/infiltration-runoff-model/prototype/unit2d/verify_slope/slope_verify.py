#!/usr/bin/env python3
"""J1's constructed runs of the sloped test (registration 68de303 §4 J1 (d), (f), (g); build addendum §9). Each writes into
its own folder (never over one that exists); verify_slope/check.py reads them against §9's tolerances.

  rest   OUT --what unit|strip3 --soil S --mesh M [--x0 X]   (d) from §2.2's start at S = 0.10, no rain, for 0.9 d, through
                                                                 the read runs' own code (unitrun.run, strip9.run); the state
                                                                 at every 0.1 d; start.npz the start
  mirror OUT --soil S --mesh M                               (f) subsurface only: no rain, no run-on, a dry surface, a start
                                                                 with the table parallel to the surface; the unit at +0.10
                                                                 (OUT/plus) and on the mirrored mesh at -0.10 (OUT/minus),
                                                                 0.5 d in steps of 0.0025 d, the state at every 0.1 d
  relax  OUT --soil S --mesh M                               (g) a closed unit at 0.10 from a table parallel to the surface,
                                                                 0.15 m below it, no rain, 3 d; the state at 0.01, 0.03,
                                                                 0.1, 0.3, 1 and 3 d
The sheet's slope is 0.10 in every one (the read runs' setting). The mirror and relaxation runs use the model, the solver and
the meters directly (solver.integrate, meters.Meters), with each accepted state's flows metered as in unitrun.

The supplements (registration 2026-12-23-slope-supplements §2.1): --tol sets Settings.tol for the mirror and relaxation
runs (default: Settings' own, 1e-8), and those runs add output only: steps.csv (per accepted step: time, step, Newton
iterations, whether the fallback was used) and, in summary.json, every failed attempt, the smallest step after a failed
attempt, the fallback uses, the accepted steps, the Newton total and tol. "fails" keeps its first 20, as before."""
import argparse
import json
import os
import sys
import time

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import case  # noqa: E402
import mesh as ms  # noqa: E402
import strip9  # noqa: E402
import unitrun  # noqa: E402
from meters import Meters  # noqa: E402
from model import Model  # noqa: E402
from solver import Settings, integrate  # noqa: E402

S = 0.10
REST = [(f"r{k}", 0.0, 0.1) for k in range(1, 10)]
MIRROR = [(f"m{k}", 0.0, 0.1) for k in range(1, 6)]
MIRROR_DT = 0.0025
RELAX_ENDS = (0.01, 0.03, 0.1, 0.3, 1.0, 3.0)
RELAX = [(f"t{e:g}", 0.0, e - s) for s, e in zip((0.0,) + RELAX_ENDS[:-1], RELAX_ENDS)]
Z_PARALLEL_MIRROR, Z_PARALLEL_RELAX = case.Z_WT, 2.85


def parallel_start(model, z_table):
    """A table parallel to the surface at z_table (in z): p = sqrt(1 - S^2) (z_table - z), hydrostatic normal to the slope,
    the surface stores at the same depth; not at rest when S is not 0. c from S here, not the model's (change B)."""
    c = np.sqrt(1.0 - model.slope * model.slope)
    p = c * (z_table - model.z)
    return np.concatenate([p, np.full(model.ns, c * (z_table - 3.0))])


def mirrored(m):
    return ms.Mesh(m.dx[::-1], m.dz, f"{m.name} mirrored")


def rest_run(out, what, soil, mesh, x0=0.0, kind="verify", phases=REST):
    if what == "unit":
        s = unitrun.run(out, soil, "unit", phases, mesh, "inhouse", 5e-4, Settings(), kind=kind, slope=S, sheet_slope=S, x0=x0)
        model = Model(case.make_mesh(mesh), soil, True, "inhouse", 5e-4, slope=S, sheet_slope=S)
    elif what == "strip3":
        s = strip9.run(out, soil, phases, mesh, "inhouse", 5e-4, Settings(), n_units=3, kind=kind, slope=S, sheet_slope=S)
        model = Model(strip9.StripMesh(case.make_mesh(mesh), 3), soil, True, "inhouse", 5e-4, slope=S, sheet_slope=S)
    else:
        raise ValueError(what)
    case.save_atomic(os.path.join(out, "start.npz"), u=case.initial_state(model, x0))
    return s


def integrate_metered(out, model, u0, phases, st, kind, extra):
    """One run of `model` from u0 over phases (no run-on), metered at every accepted step; the state at each phase end; the
    attempts' log (output only)."""
    os.makedirs(out, exist_ok=False)
    t0w = time.time()
    with open(os.path.join(out, "settings.json"), "w") as f:
        json.dump(dict(extra, mesh=model.m.name, dx=list(model.m.dx), slope=model.slope, sheet_slope=model.sheet_slope,
                       soil=model.soil, phases=phases, solver=st.asdict(), kind=kind, git=case.manifest()), f, indent=1)
    case.save_atomic(os.path.join(out, "start.npz"), u=u0)
    model.residual(u0, u0, 1e-6, 0.0, 0.0, jac=False)
    met = Meters(model, u0)
    met.start(u0)
    ends = np.cumsum([d for _n, _r, d in phases])
    fails, log = [], []

    def on_accept(t0, dt, u_old, u, k, iters, landing, block, norm, info):
        name, rain, _d = phases[k]
        log.append(dict(ok=True, t=t0 + dt, dt=dt, iters=iters, fallback=int(bool(info) and "ptc_iters" in info)))
        model.residual(u, u_old, dt, rain, 0.0, jac=False)
        met.accept(t0, dt, u_old, u, rain, 0.0, k, iters, landing)
        if abs(t0 + dt - ends[k]) < 1e-12:
            met.reading(name)
            case.save_atomic(os.path.join(out, f"state_{name}.npz"), u=u, t=t0 + dt)

    def on_fail(t0, dt, u_try, reason, iters, block, norm=None, info=None):
        fails.append(dict(t=t0, dt=dt, reason=reason))
        log.append(dict(ok=False, t=t0, dt=dt, iters=iters))

    outcome, t_end, u_end = integrate(model, u0, [(n, r, d, 0.0) for n, r, d in phases], st, on_accept, on_fail)
    summ = met.summary()
    summ.update(outcome=outcome, t_end=t_end, failed=len(fails), fails=fails[:20], kind=kind, wall_s=time.time() - t0w)
    acc = [r for r in log if r["ok"]]
    after_fail = [log[i + 1]["dt"] for i in range(len(log) - 1) if not log[i]["ok"]]
    summ.update(failed_attempts=fails, smallest_step_after_failure=(min(after_fail) if after_fail else None),
                fallback_uses=sum(r["fallback"] for r in acc), accepted_steps=len(acc), newton_total=sum(r["iters"] for r in log),
                tol=st.tol)
    with open(os.path.join(out, "steps.csv"), "w") as f:
        f.write("t,dt,iters,fallback\n" + "".join(f"{r['t']!r},{r['dt']!r},{r['iters']},{r['fallback']}\n" for r in acc))
    with open(os.path.join(out, "summary.json"), "w") as f:
        json.dump(summ, f, indent=1, default=float)
    return summ


def _settings(tol, **kw):
    """The run's Settings; tol only when given (None: Settings' own default, 1e-8)."""
    return Settings(**kw) if tol is None else Settings(tol=tol, **kw)


def mirror_run(out, soil, mesh, kind="verify", phases=MIRROR, tol=None):
    os.makedirs(out, exist_ok=False)
    st = _settings(tol, dt_start=MIRROR_DT, dt_max=MIRROR_DT)
    m = case.make_mesh(mesh)
    res = {}
    for name, mm_, s in (("plus", m, S), ("minus", mirrored(m), -S)):
        model = Model(mm_, soil, True, "inhouse", 5e-4, slope=s, sheet_slope=S)
        res[name] = integrate_metered(os.path.join(out, name), model, parallel_start(model, Z_PARALLEL_MIRROR), phases, st, kind,
                                      dict(test="mirror", side=name))
    return res


def relax_run(out, soil, mesh, kind="verify", phases=RELAX, tol=None):
    model = Model(case.make_mesh(mesh), soil, True, "inhouse", 5e-4, slope=S, sheet_slope=S)
    return integrate_metered(out, model, parallel_start(model, Z_PARALLEL_RELAX), phases, _settings(tol), kind,
                             dict(test="relax"))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["rest", "mirror", "relax"])
    ap.add_argument("out")
    ap.add_argument("--soil", choices=["loam", "clay"], required=True)
    ap.add_argument("--mesh", required=True)
    ap.add_argument("--unit", choices=["unit", "strip3"], default="unit")
    ap.add_argument("--x0", type=float, default=0.0)
    ap.add_argument("--kind", choices=["verify", "test"], default="verify")
    ap.add_argument("--tol", type=float, default=None, help="Settings.tol for the mirror and relaxation runs (supplements §2)")
    a = ap.parse_args(argv)
    if a.what == "rest":
        rest_run(a.out, a.unit, a.soil, a.mesh, a.x0, a.kind)
    elif a.what == "mirror":
        mirror_run(a.out, a.soil, a.mesh, a.kind, tol=a.tol)
    else:
        relax_run(a.out, a.soil, a.mesh, a.kind, tol=a.tol)
    print(f"{a.what} {os.path.basename(a.out)}: done", flush=True)


if __name__ == "__main__":
    main()
