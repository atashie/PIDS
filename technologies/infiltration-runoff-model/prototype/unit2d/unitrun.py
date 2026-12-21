"""One unit with a series run-on (chain registration 48e5bd2 §2.2, §2.3): case.run's files and meters (case.py, meters.py,
model.py and solver.py are not changed), with series_runon.integrate_series in place of solver.integrate. Every file is
written as case.run writes it; added: source.npz (the run-on series the unit was given, at the start) and two series
columns, q_out (the outflow rate at each accepted step's end, which over the step is its volume) and qin (the run-on rate
of the step). outflow_source(run folder) gives the series as the next unit's source.

The slope (registration 68de303 §2.1, §2.2): slope and sheet_slope go to the model; x0 is the unit's offset in the strip's x
for its start state (chain unit k: k - 1). The defaults are the level soil, the sheet at 0.02 and no offset.

Usage (smoke): unitrun.py OUT --soil loam --storm long --mesh F1 [--feed 0.25 | --source-from RUN_FOLDER] [--kind ...]
               [--slope S --sheet-slope S --x0 X]"""
import argparse
import csv
import json
import os
import sys
import time

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import case  # noqa: E402
import curves as cv  # noqa: E402
import series_runon as sr  # noqa: E402
from meters import Meters  # noqa: E402
from model import Model  # noqa: E402
from solver import Settings  # noqa: E402


def outflow_source(run_dir):
    """The unit's surface outflow as a Source: its accepted steps' ends and the outflow rate over each."""
    s = np.load(os.path.join(run_dir, "series.npz"))
    return sr.Source.from_steps([float(x) for x in s["t"]], [float(x) for x in s["q_out"]])


def run(out, soil, construction, phases, mesh_spec, mode, eps, st, source=None, kind="smoke", checkpoint_s=60.0,
        deadline=None, label=None, slope=0.0, sheet_slope=cv.SLOPE, x0=0.0):
    """phases: [(name, rain, duration)]; source: a series_runon.Source or None (no run-on)."""
    man = case.manifest()
    if kind == "read":
        case.check_read(man)
    os.makedirs(out, exist_ok=False)
    t_wall0 = time.time()
    mesh = case.make_mesh(mesh_spec)
    model = Model(mesh, soil, construction == "unit", mode, eps, slope=slope, sheet_slope=sheet_slope)
    u0 = case.initial_state(model, x0)
    src = dict(steps=len(source.edges), volume_L=1000.0 * float(np.sum(np.array(source.rates) * np.diff(np.concatenate([[0.0], source.edges])))),
               label=label) if source is not None else None
    settings = dict(soil=soil, construction=construction, mesh=mesh.name, nx=mesh.nx, nz=mesh.nz, cells=mesh.ncell,
                    unknowns=model.n, mode=mode, eps=eps, krmean=model.krmean, delta=model.delta, solver=st.asdict(),
                    phases=phases, source=src, slope=model.slope, sheet_slope=model.sheet_slope, x0=float(x0), kind=kind,
                    checkpoint_s=checkpoint_s, git=man,
                    started=time.strftime("%Y-%m-%d %H:%M:%S"), pid=os.getpid())
    with open(os.path.join(out, "settings.json"), "w") as f:
        json.dump(settings, f, indent=1)
    if source is not None:
        case.save_atomic(os.path.join(out, "source.npz"), edges=np.array(source.edges), rates=np.array(source.rates))
    model.residual(u0, u0, 1e-6, 0.0, 0.0, jac=False)
    met = Meters(model, u0)
    met.start(u0)
    ends = np.cumsum([d for _n, _r, d in phases])
    steps_f = open(os.path.join(out, "steps.csv"), "w", newline="")
    steps = csv.DictWriter(steps_f, fieldnames=case.STEP_FIELDS)
    steps.writeheader()
    steps_f.flush()
    series_f = open(os.path.join(out, "series.jsonl"), "w")
    log = []
    timer = dict(assembly=0.0, projection=0.0, linear=0.0, meters=0.0, n_assembly=0, n_projection=0, n_linear=0)
    ck = dict(t=-np.inf, n=0, nonfinite_saved=False)

    def step_row(row):
        log.append(row)
        steps.writerow(row)
        steps_f.flush()

    def keep_nonfinite(t0, dt, info):
        if info and info.get("ls_nonfinite") and not ck["nonfinite_saved"]:
            case.save_atomic(os.path.join(out, "nonfinite_candidate.npz"), u=info["ls_nonfinite_candidate"], t=t0, dt=dt,
                             lam=info["ls_nonfinite_lambda"], message=info["ls_nonfinite_first"])
            ck["nonfinite_saved"] = True

    def row_of(t0, dt, ok, iters, reason, block, landing, norm, info):
        info = info or {}
        return dict(t=t0 + dt if ok else t0, dt=dt, ok=ok, iters=iters, reason=reason, block=block, landing=landing,
                    norm=norm, ptc_iters=info.get("ptc_iters", ""), ptc_norm=info.get("ptc_norm", ""),
                    ls_nonfinite=info.get("ls_nonfinite", ""), ls_nonfinite_first=info.get("ls_nonfinite_first", ""))

    def on_accept(t0, dt, u_old, u, k, iters, landing, block, norm, info, Qin):
        name, rain, _d = phases[k]
        tm = time.perf_counter()
        model.residual(u, u_old, dt, rain, Qin, jac=False)          # the flows of the accepted state (the meters' source)
        met.accept(t0, dt, u_old, u, rain, Qin, k, iters, landing)
        met.rows[-1].update(q_out=float(model.last_fluxes()["q"][-1]), qin=float(Qin))
        timer["meters"] += time.perf_counter() - tm
        step_row(row_of(t0, dt, 1, iters, "", block, int(landing), norm, info))
        series_f.write(json.dumps(met.rows[-1], default=float) + "\n")
        series_f.flush()
        keep_nonfinite(t0, dt, info)
        if abs(t0 + dt - ends[k]) < 1e-12:
            met.reading(name)
            case.save_atomic(os.path.join(out, f"state_{name}.npz"), u=u, t=t0 + dt)

    def on_fail(t0, dt, u_try, reason, iters, block, norm=None, info=None):
        step_row(row_of(t0, dt, 0, iters, reason, block, 0, norm, info))
        case.save_atomic(os.path.join(out, "failed_iterate.npz"), u=np.asarray(u_try), t=t0, dt=dt, reason=reason)
        keep_nonfinite(t0, dt, info)

    def on_tick(t, u, info=None, dt=None):
        if info:
            keep_nonfinite(t, dt, info)
        if time.time() - ck["t"] >= checkpoint_s:
            ck["n"] += 1
            case.save_atomic(os.path.join(out, "checkpoint.npz"), u=u, t=t, n=ck["n"], wall=time.time() - t_wall0)
            ck["t"] = time.time()

    on_tick(0.0, u0)
    outcome, t_end, u_end = sr.integrate_series(model, u0, phases, source, st, on_accept, on_fail, deadline=deadline,
                                                timer=timer, on_tick=on_tick)
    steps_f.close()
    series_f.close()
    case.save_atomic(os.path.join(out, "last_accepted.npz"), u=u_end, t=t_end,
                     phase=int(np.searchsorted(ends, t_end + 1e-12)) if t_end < ends[-1] - 1e-12 else len(ends))
    rows = met.rows
    keys = list(rows[0]) if rows else []
    np.savez_compressed(os.path.join(out, "series.npz"), **{k: np.array([r[k] for r in rows]) for k in keys})
    summ = met.summary()
    fails = [r for r in log if not r["ok"]]
    after_fail = [log[i + 1]["dt"] for i in range(len(log) - 1) if not log[i]["ok"]]
    wall = time.time() - t_wall0
    cost = {f"{k}_s": timer[k] for k in ("assembly", "projection", "linear", "meters")}
    cost.update({k: timer[k] for k in ("n_assembly", "n_projection", "n_linear")})
    cost["other_s"] = wall - sum(cost[f"{k}_s"] for k in ("assembly", "projection", "linear", "meters"))
    summ.update(outcome=outcome, t_end=t_end, accepted=sum(r["ok"] for r in log), failed=len(fails),
                failed_by_reason={k: sum(1 for r in fails if case._category(r["reason"]) == k)
                                  for k in sorted({case._category(r["reason"]) for r in fails})},
                smallest_step_after_failure=(min(after_fail) if after_fail else None),
                newton_total=sum(r["iters"] for r in log), landing_steps=sum(r["landing"] for r in log),
                fallback_uses=sum(1 for r in log if r["ptc_iters"] != ""),
                fallback_accepted=sum(1 for r in log if r["ok"] and r["ptc_iters"] != ""),
                nonfinite_trial_points=sum(int(r["ls_nonfinite"] or 0) for r in log),
                kind=kind, checkpoints=ck["n"], wall_s=wall, cost=cost, source=src,
                ended=time.strftime("%Y-%m-%d %H:%M:%S"))
    with open(os.path.join(out, "summary.json"), "w") as f:
        json.dump(summ, f, indent=1)
    print(f"{os.path.basename(out)}: {outcome} at t = {t_end:.6f} d; {summ['accepted']} steps, {summ['failed']} failed; "
          f"wall {summ['wall_s']:.1f} s", flush=True)
    return summ


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--soil", choices=["loam", "clay"], required=True)
    ap.add_argument("--construction", choices=["unit", "unit0"], default="unit")
    ap.add_argument("--storm", choices=list(case.STORMS), default="long")
    ap.add_argument("--mesh", required=True)
    ap.add_argument("--mode", choices=["inhouse", "parflow"], default="inhouse")
    ap.add_argument("--feed", type=float, default=None, help="the trial's phase-constant feed [m^3/d per m] during rain")
    ap.add_argument("--source-from", default=None, help="a unit run folder whose outflow is this unit's run-on")
    ap.add_argument("--dt-max", type=float, default=Settings.dt_max)
    ap.add_argument("--kind", choices=["read", "smoke", "verify", "test"], default="smoke")
    ap.add_argument("--slope", type=float, default=0.0, help="the soil slope S = sin theta (registration 68de303)")
    ap.add_argument("--sheet-slope", type=float, default=cv.SLOPE, help="the slope in the sheet's coefficient")
    ap.add_argument("--x0", type=float, default=0.0, help="the unit's offset in the strip's x, for its start state [m]")
    a = ap.parse_args()
    ph = case.STORMS[a.storm]
    src = sr.Source.phase_feed(ph, a.feed) if a.feed is not None else (outflow_source(a.source_from) if a.source_from else None)
    run(a.out, a.soil, a.construction, ph, a.mesh, a.mode, 5e-4, Settings(dt_max=a.dt_max), source=src, kind=a.kind,
        slope=a.slope, sheet_slope=a.sheet_slope, x0=a.x0)
