"""Package 1 step A, the check runs K1 to K5m (registration docs/plans/2026-12-29-package1-step-a-registration.md §4).

stepa_checks.py ID OUT [--ref K5OUT]        (K5m needs K5's folder: it takes K5's accepted steps)

Each check is one run of the head-driven surface law with the column widths of the nine-unit strip at F1 (378 columns over
9 m; the halved twins 756). K1 is the loam strip with fills, on F1's rows. The others are sealed (every cell's conductivity
1e-12 m/d, no fills) and use the F0 rows (33, not 66): the rows of a sealed ground do not change the surface flow. The
start is the strip's level water table (case.initial_state, anchor last_nine), with the surface as named per check.

The runner writes settings.json, steps.csv, series.jsonl, run.npz (per accepted step; the surface depth at each phase end)
and summary.json. It judges nothing: stepa_read.py does.
"""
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
sys.path.insert(0, os.path.join(HERE, "..", "..", "parflow", "cases"))
import case  # noqa: E402
import curves as cv  # noqa: E402
import mesh as ms  # noqa: E402
import solver  # noqa: E402
import strip9  # noqa: E402
from model import Model  # noqa: E402

N_UNITS = 9
SEALED_KS = 1e-12                    # [m/d]
EPS = 5e-4
SEALED_ROWS = 0                      # the mesh family level of the sealed runs' rows
RAIN = 0.5                           # [m/d]
QIN_K3 = 4.5                         # [m^2/d]
H0_X = 6.0                           # K1's still water surface is the ground's height at this x [m]
K5_DEPTH = 0.02                      # [m]
K5_TIMES = (0.0003, 0.001, 0.003, 0.01, 0.1)


def t_c(slope=0.1, rain=RAIN, length=9.0):
    """The kinematic time of concentration of the steep plane [d]: the steady end depth over the rain."""
    a = np.sqrt(slope) / cv.N_MANNING
    return float((rain * length / a) ** 0.6 / rain)


def _phases(times, rain=0.0, qin=0.0, names=None):
    ends = [0.0] + list(times)
    names = names or [f"t{v:g}" for v in times]
    return [(n, rain, float(b - a), qin) for n, a, b in zip(names, ends[:-1], ends[1:])]


def _k2():
    tc = t_c()
    return dict(slope=0.1, end="normal", start="dry", settings=dict(dt_max=1e-5, dt_start=1e-5),
                phases=_phases((tc, 2 * tc, 4 * tc), rain=RAIN, names=["tc", "2tc", "4tc"]))


def _k3(slope, depth):
    return dict(slope=slope, end=("depth", depth), start="dry", settings=dict(dt_max=1e-3),
                phases=_phases((0.2,), qin=QIN_K3, names=["end"]))


CHECKS = {
    "K1": dict(slope=0.1, end="closed", start="level_pool", sealed=False, settings={},
               phases=_phases((0.1,), names=["end"])),
    "K2": _k2(),
    "K2h": dict(_k2(), halved=True),
    "K3a": _k3(0.002, 0.030),
    "K3ah": dict(_k3(0.002, 0.030), halved=True),
    "K3b": _k3(0.0, 0.005),
    "K3bh": dict(_k3(0.0, 0.005), halved=True),
    "K3c": _k3(0.1, 0.050),
    "K3ch": dict(_k3(0.1, 0.050), halved=True),
    "K4": dict(slope=0.1, end="closed", start="dry", settings={},
               phases=[("rain", RAIN, 0.01, 0.0), ("end", 0.0, 0.99, 0.0)]),
    "K5": dict(slope=0.0, end="closed", start="water_down", settings=dict(dt_max=1e-4, dt_start=1e-4),
               phases=_phases(K5_TIMES)),
    "K5m": dict(slope=0.0, end="closed", start="water_up", settings=dict(dt_max=1e-4, dt_start=1e-4), mirrored=True,
                phases=_phases(K5_TIMES)),
}


def unit_mesh(spec, level):
    """One unit's mesh: the columns of family F at `level` (split in two if halved, in reverse order if mirrored); the rows of
    the same level with fills, of level SEALED_ROWS (at most `level`) if sealed."""
    dx = ms.family("F", level).dx
    if spec.get("halved"):
        dx = np.repeat(dx / 2.0, 2)
    if spec.get("mirrored"):
        dx = dx[::-1].copy()
    rows = level if not spec.get("sealed", True) else min(SEALED_ROWS, level)
    tag = "h" if spec.get("halved") else ("r" if spec.get("mirrored") else "")
    return ms.Mesh(dx, ms.family("F", rows).dz, f"F{level}{tag}/rows{rows}")


def build(cid, level=1):
    """The check's model, its strip mesh and its start state."""
    spec = CHECKS[cid]
    sm = strip9.StripMesh(unit_mesh(spec, level), N_UNITS)
    sealed = spec.get("sealed", True)
    model = Model(sm, "loam", not sealed, "inhouse", EPS, slope=spec["slope"], surface="head", surface_end=spec["end"],
                  ground_Ks=SEALED_KS if sealed else None)
    u0 = case.initial_state(model, 0.0)
    nc, x = model.nc, sm.xc
    if spec["start"] == "level_pool":                                # p + elevation = H0 everywhere: exact rest
        H0 = model.elev_s[0] + sm.xc[0] * model.slope - H0_X * model.slope
        u0 = np.concatenate([H0 - model.elev, H0 - model.elev_s])
    elif spec["start"] in ("water_down", "water_up"):
        wet = x > 4.5 if spec["start"] == "water_down" else x < 4.5
        u0[nc:][wet] = K5_DEPTH + 0.5 * model.delta
    return model, sm, u0


def replay_phases(ref):
    """K5m's phases: one per accepted step of K5 (read from K5's folder), named where K5 ended a phase."""
    s = json.load(open(os.path.join(ref, "summary.json")))
    st = json.load(open(os.path.join(ref, "settings.json")))
    if st["check"] != "K5" or s["outcome"] != "completed":
        raise SystemExit(f"{ref}: not a completed K5 run")
    r = np.load(os.path.join(ref, "run.npz"))
    dt, ph = r["dt"], r["phase"]
    names = [p[0] for p in st["phases"]]
    last = np.concatenate([ph[1:] != ph[:-1], [True]])
    return [(names[k] if end else f"step{i}", 0.0, float(d), 0.0)
            for i, (d, k, end) in enumerate(zip(dt, ph, last))]


def water(model, u):
    """Ground water (pores and specific storage) and surface water [m^2]."""
    pore, ss = model.storage(u[:model.nc])
    return float(pore.sum() + ss.sum() + (model.dxc * model.pond_depth(u)).sum())


def run(cid, out, ref=None, kind="read", level=1, time_scale=1.0):
    """One check. level and time_scale are for the tests on small meshes (the command line has neither)."""
    spec = CHECKS[cid]
    if (cid == "K5m") != (ref is not None):
        raise SystemExit("K5m, and only K5m, takes --ref (K5's folder)")
    model, sm, u0 = build(cid, level)
    st = solver.Settings(**spec["settings"])
    phases = replay_phases(ref) if ref else [(n, r, d * time_scale, q) for n, r, d, q in spec["phases"]]
    keep = {p[0] for p in spec["phases"]}                            # phase ends at which the surface depth is kept
    man = case.manifest()
    if kind == "read":
        case.check_read(man)
    os.makedirs(out, exist_ok=False)
    t_wall0 = time.time()
    settings = dict(check=cid, level=level, time_scale=time_scale, mesh=sm.name, nx=sm.nx, nz=sm.nz, unknowns=model.n,
                    sealed=spec.get("sealed", True), slope=model.slope, surface=model.surface, surface_end=model.end,
                    g0=model.g0, delta=model.delta, eps=EPS, solver=st.asdict(), phases=spec["phases"], n_phases=len(phases),
                    ref=None if ref is None else os.path.abspath(ref), kind=kind, git=man,
                    started=time.strftime("%Y-%m-%d %H:%M:%S"), pid=os.getpid())
    with open(os.path.join(out, "settings.json"), "w") as f:
        json.dump(settings, f, indent=1)
    steps_f = open(os.path.join(out, "steps.csv"), "w", newline="")
    steps = csv.DictWriter(steps_f, fieldnames=case.STEP_FIELDS)
    steps.writeheader()
    series_f = open(os.path.join(out, "series.jsonl"), "w")
    W0, length = water(model, u0), float(sm.dx.sum())
    rows, snaps, log = [], {}, []
    cum = dict(rain=0.0, inflow=0.0, outflow=0.0)
    ends = np.cumsum([p[2] for p in phases])

    def step_row(t0, dt, ok, iters, reason, block, landing, norm, info):
        info = info or {}
        row = dict(t=t0 + dt if ok else t0, dt=dt, ok=ok, iters=iters, reason=reason, block=block, landing=landing,
                   norm=norm, ptc_iters=info.get("ptc_iters", ""), ptc_norm=info.get("ptc_norm", ""),
                   ls_nonfinite=info.get("ls_nonfinite", ""), ls_nonfinite_first=info.get("ls_nonfinite_first", ""))
        log.append(row)
        steps.writerow(row)
        steps_f.flush()

    def on_accept(t0, dt, u_old, u, k, iters, landing, block, norm, info):
        name, rain, _d, qin = phases[k]
        model.residual(u, u_old, dt, rain, qin, jac=False)
        q = model.last_fluxes()["q"]
        cum["rain"] += rain * length * dt
        cum["inflow"] += qin * dt
        cum["outflow"] += float(q[-1]) * dt
        h = model.pond_depth(u)
        row = dict(t=t0 + dt, dt=dt, phase=k, q_out=float(q[-1]), rain_cum=cum["rain"], inflow_cum=cum["inflow"],
                   outflow_cum=cum["outflow"], imb=W0 + cum["rain"] + cum["inflow"] - cum["outflow"] - water(model, u),
                   h_min=float(h.min()), dp_max=float(np.abs(u - u0).max()), q_up=float(max(-q.min(), 0.0)))
        rows.append(row)
        series_f.write(json.dumps(row) + "\n")
        series_f.flush()
        step_row(t0, dt, 1, iters, "", block, int(landing), norm, info)
        if abs(t0 + dt - ends[k]) < 1e-12 and name in keep:
            snaps[name] = (t0 + dt, h.copy())

    def on_fail(t0, dt, u_try, reason, iters, block, norm=None, info=None):
        step_row(t0, dt, 0, iters, reason, block, 0, norm, info)

    outcome, t_end, u_end = solver.integrate(model, u0, phases, st, on_accept, on_fail)
    steps_f.close()
    series_f.close()
    arrays = {k: np.array([r[k] for r in rows]) for k in rows[0]} if rows else {}
    arrays.update(xc=sm.xc, dx=sm.dx, h0=model.pond_depth(u0), h_end=model.pond_depth(u_end))
    for name, (t, h) in snaps.items():
        arrays[f"h_{name}"], arrays[f"t_{name}"] = h, np.float64(t)
    case.save_atomic(os.path.join(out, "run.npz"), **arrays)
    case.save_atomic(os.path.join(out, "last_accepted.npz"), u=u_end, t=t_end)
    fails = [r for r in log if not r["ok"]]
    after_fail = [log[i + 1]["dt"] for i in range(len(log) - 1) if not log[i]["ok"]]
    imb = [1000.0 * abs(r["imb"]) for r in rows]
    summ = dict(check=cid, outcome=outcome, t_end=t_end, accepted=len(rows), failed=len(fails),
                smallest_step_after_failure=(min(after_fail) if after_fail else None),
                water_start=W0, water_end=water(model, u_end), rain=cum["rain"], inflow=cum["inflow"],
                outflow=cum["outflow"], imbalance_L=1000.0 * rows[-1]["imb"] if rows else None,
                worst_imbalance_L=max(imb) if imb else None, surface_solve=model.head_stats, wall_s=time.time() - t_wall0,
                ended=time.strftime("%Y-%m-%d %H:%M:%S"))
    with open(os.path.join(out, "summary.json"), "w") as f:
        json.dump(summ, f, indent=1)
    print(f"{cid}: {outcome} at t = {t_end:.6f} d; {len(rows)} steps, {len(fails)} failed; wall {summ['wall_s']:.1f} s",
          flush=True)
    return summ


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("check", choices=list(CHECKS))
    ap.add_argument("out")
    ap.add_argument("--ref", default=None, help="K5's folder (K5m only)")
    a = ap.parse_args(argv)
    run(a.check, a.out, ref=a.ref)


if __name__ == "__main__":
    main()
