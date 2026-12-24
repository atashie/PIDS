#!/usr/bin/env python3
"""One run of the unit (registration 5df0baf §2.2 item 11; build addendum §9): builds the model, integrates the storm, and
writes into its own folder. Every file a run must leave is written as it occurs, so that a run killed by its cap (capped.py,
SIGKILL) keeps its evidence:

- settings.json, at the start: the case, the solver settings, the kind (read, smoke, verify or test) and the manifest: the
  git head, every repository file the run imports (capped.py and pf_proc.py included) with its blob hash, whether it is
  tracked and whether it differs from the head, and the whole tree's status. A read run refuses to start unless every
  manifest file is tracked and unchanged and the whole tree is clean. Other kinds run and stay marked by their manifest.
- steps.csv: one row per accepted step and per failed attempt, appended and flushed when it ends.
- series.jsonl: one row per accepted step (every cumulative volume, the regions' storage, the state's extremes), appended
  and flushed. series.npz holds the same rows at the end.
- checkpoint.npz: the last accepted state, at the start and then at least every 60 s of wall time, also during long
  solves and between failed attempts (the solver calls it at every iteration); replaced atomically.
- failed_iterate.npz: the iterate of the last failed attempt, when it fails (replaced atomically).
- nonfinite_candidate.npz: the first state that gave a non-finite value in a line search, when it occurs.
- state_<phase>.npz at each reading time; at the end last_accepted.npz and summary.json (the readings, balances, run-on
  gap, admissibility, costs, wall time).
"""
import argparse
import csv
import json
import os
import subprocess
import sys
import tempfile
import time

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mesh as ms  # noqa: E402
from meters import Meters  # noqa: E402
from model import Model  # noqa: E402
from solver import Settings, integrate  # noqa: E402

STORMS = {"long": [("storm", 0.5, 0.6), ("rec", 0.0, 0.3)],
          "two": [("s1", 0.5, 0.3), ("gap", 0.0, 0.2), ("s2", 0.5, 0.3), ("rec", 0.0, 0.3)],
          "norain": [("dry", 0.0, 0.9)]}
Q_RUNON = 0.25
Z_WT = 0.35


def git(*a):
    """A git command in this folder; any failure is an error (a run must not take a failed command for a clean tree)."""
    r = subprocess.run(["git", *a], cwd=HERE, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"git {' '.join(a)} failed ({r.returncode}): {r.stderr.strip()}")
    return r.stdout


RUNNER = [os.path.join(HERE, "capped.py"), os.path.join(HERE, "..", "..", "parflow", "cases", "pf_proc.py")]


def manifest():
    """The git head, every repository file this process has imported plus the runner (capped.py, pf_proc.py), each with its
    blob hash, tracked and dirty flags, and the whole tree's status. Files of the environment (.venv) are not listed."""
    root = git("rev-parse", "--show-toplevel").strip()
    files = set()
    for m in list(sys.modules.values()):
        f = getattr(m, "__file__", None)
        if f:
            f = os.path.realpath(f)
            if f.startswith(root + os.sep) and "/.venv/" not in f and "site-packages" not in f:
                files.add(f)
    files |= {os.path.realpath(f) for f in RUNNER}
    rel = sorted(os.path.relpath(f, root) for f in files)
    tracked = set(git("-C", root, "ls-files", "--", *rel).split())
    dirty = {line[3:] for line in git("-C", root, "status", "--porcelain", "--", *rel).splitlines()}
    blobs = git("-C", root, "hash-object", "--", *rel).split()
    status = git("-C", root, "status", "--porcelain").splitlines()
    return dict(head=git("rev-parse", "HEAD").strip(), tree_clean=(status == []), tree_status=status,
                files=[dict(path=r, tracked=r in tracked, dirty=(r in dirty or r not in tracked), blob=b)
                       for r, b in zip(rel, blobs)])


def check_read(man):
    """A read run starts only on a clean tree with every manifest file tracked and unchanged."""
    bad = [f["path"] for f in man["files"] if not f["tracked"] or f["dirty"]]
    if bad or not man["tree_clean"]:
        raise SystemExit(f"read run refused: files {bad}, tree status {man['tree_status'][:5]}")


def save_atomic(path, **arrays):
    """np.savez_compressed to a temporary file in the same folder, then os.replace: a reader never sees half a file."""
    d = os.path.dirname(os.path.abspath(path))
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".tmp_", suffix=".npz")
    try:
        with os.fdopen(fd, "wb") as f:
            np.savez_compressed(f, **arrays)
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.remove(tmp)
        raise


def make_mesh(spec):
    if spec.startswith("PF"):
        rx, rz = (int(v) for v in spec[2:].split("x"))
        return ms.uniform(rx, rz)
    return ms.family(spec[0], int(spec[1:]))


X_TABLE = 4.5                                                     # the strip's mid-length (registration 68de303 §2.2)


def initial_state(model, x0=0.0, z_table=Z_WT):
    """Constant Phi (registration 68de303 §2.2): a level water table at rest, Z_WT above the base (in z) at the strip's
    x = 4.5 m; x0 is the model's offset in the strip's x (chain unit k: k - 1; a strip: 0). From the registration's formula
    with the coordinates alone (the reviewer's change A: not the model's gravity term, so that a wrong one cannot make the
    rest hold by construction): c = sqrt(1 - S^2), Phi0 = Z_WT c - 4.5 S, p = Phi0 - z c + (x + x0) S, and the surface stores
    at Phi0 - 3 c + (x + x0) S. At S = 0 it is Z_WT - z (and Z_WT - 3 m), bit for bit. z_table (registration d4df945
    §2.2, part E): the table's height above the base at x = 4.5 m of the anchored strip; its default is Z_WT, today's."""
    S = model.slope
    c = np.sqrt(1.0 - S * S)
    phi0 = z_table * c - X_TABLE * S
    p = phi0 - model.z * c + (model.x + x0) * S
    return np.concatenate([p, phi0 - 3.0 * c + (model.m.xc + x0) * S]) if model.ns else p


STEP_FIELDS = ["t", "dt", "ok", "iters", "reason", "block", "landing", "norm", "ptc_iters", "ptc_norm", "ls_nonfinite",
               "ls_nonfinite_first"]


def _category(reason):
    """A failed attempt's reason without its details ('iterations (non-finite ...)' -> 'iterations')."""
    return reason.split(":")[0].split(" (")[0]


def run(out, soil, construction, storm, fed, mesh_spec, mode, eps, st, phases_override=None, krmean=None, delta=None,
        kind="smoke", checkpoint_s=60.0):
    man = manifest()
    if kind == "read":
        check_read(man)
    os.makedirs(out, exist_ok=False)
    t_wall0 = time.time()
    mesh = make_mesh(mesh_spec)
    model = Model(mesh, soil, construction == "unit", mode, eps, krmean, delta=delta)
    u0 = initial_state(model)
    phases = [(n, r, d, (Q_RUNON if (fed and r > 0) else 0.0)) for n, r, d in (phases_override or STORMS[storm])]
    settings = dict(soil=soil, construction=construction, storm=storm, fed=fed, mesh=mesh.name, nx=mesh.nx, nz=mesh.nz,
                    cells=mesh.ncell, unknowns=model.n, mode=mode, eps=eps, krmean=model.krmean, delta=model.delta,
                    solver=st.asdict(), phases=phases, kind=kind, checkpoint_s=checkpoint_s, git=man,
                    started=time.strftime("%Y-%m-%d %H:%M:%S"), pid=os.getpid())
    with open(os.path.join(out, "settings.json"), "w") as f:
        json.dump(settings, f, indent=1)
    model.residual(u0, u0, 1e-6, 0.0, 0.0, jac=False)
    met = Meters(model, u0)
    met.start(u0)
    ends = np.cumsum([d for _n, _r, d, _q in phases])
    steps_f = open(os.path.join(out, "steps.csv"), "w", newline="")
    steps = csv.DictWriter(steps_f, fieldnames=STEP_FIELDS)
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
            save_atomic(os.path.join(out, "nonfinite_candidate.npz"), u=info["ls_nonfinite_candidate"], t=t0, dt=dt,
                        lam=info["ls_nonfinite_lambda"], message=info["ls_nonfinite_first"])
            ck["nonfinite_saved"] = True

    def row_of(t0, dt, ok, iters, reason, block, landing, norm, info):
        info = info or {}
        return dict(t=t0 + dt if ok else t0, dt=dt, ok=ok, iters=iters, reason=reason, block=block, landing=landing,
                    norm=norm, ptc_iters=info.get("ptc_iters", ""), ptc_norm=info.get("ptc_norm", ""),
                    ls_nonfinite=info.get("ls_nonfinite", ""), ls_nonfinite_first=info.get("ls_nonfinite_first", ""))

    def on_accept(t0, dt, u_old, u, k, iters, landing, block, norm=None, info=None):
        name, rain, _d, Qin = phases[k]
        tm = time.perf_counter()
        model.residual(u, u_old, dt, rain, Qin, jac=False)          # the flows of the accepted state (the meters' source)
        met.accept(t0, dt, u_old, u, rain, Qin, k, iters, landing)
        timer["meters"] += time.perf_counter() - tm
        step_row(row_of(t0, dt, 1, iters, "", block, int(landing), norm, info))
        series_f.write(json.dumps(met.rows[-1], default=float) + "\n")
        series_f.flush()
        keep_nonfinite(t0, dt, info)
        if abs(t0 + dt - ends[k]) < 1e-12:
            met.reading(name)
            save_atomic(os.path.join(out, f"state_{name}.npz"), u=u, t=t0 + dt)

    def on_fail(t0, dt, u_try, reason, iters, block, norm=None, info=None):
        step_row(row_of(t0, dt, 0, iters, reason, block, 0, norm, info))
        save_atomic(os.path.join(out, "failed_iterate.npz"), u=np.asarray(u_try), t=t0, dt=dt, reason=reason)
        keep_nonfinite(t0, dt, info)

    def on_tick(t, u, info=None, dt=None):
        if info:
            keep_nonfinite(t, dt, info)                              # during an attempt: as soon as it occurs
        if time.time() - ck["t"] >= checkpoint_s:
            ck["n"] += 1
            save_atomic(os.path.join(out, "checkpoint.npz"), u=u, t=t, n=ck["n"], wall=time.time() - t_wall0)
            ck["t"] = time.time()

    on_tick(0.0, u0)                                                  # the first checkpoint: the start
    outcome, t_end, u_end = integrate(model, u0, phases, st, on_accept, on_fail, timer=timer, on_tick=on_tick)
    steps_f.close()
    series_f.close()
    save_atomic(os.path.join(out, "last_accepted.npz"), u=u_end, t=t_end,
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
                failed_by_reason={k: sum(1 for r in fails if _category(r["reason"]) == k)
                                  for k in sorted({_category(r["reason"]) for r in fails})},
                smallest_step_after_failure=(min(after_fail) if after_fail else None),
                newton_total=sum(r["iters"] for r in log), landing_steps=sum(r["landing"] for r in log),
                fallback_uses=sum(1 for r in log if r["ptc_iters"] != ""),
                fallback_accepted=sum(1 for r in log if r["ok"] and r["ptc_iters"] != ""),
                nonfinite_trial_points=sum(int(r["ls_nonfinite"] or 0) for r in log),
                kind=kind, checkpoints=ck["n"], wall_s=wall, cost=cost,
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
    ap.add_argument("--storm", choices=list(STORMS), default="long")
    ap.add_argument("--fed", action="store_true")
    ap.add_argument("--mesh", required=True, help="F0..F3, G0..G2, or PFrxXrz (ParFlow-like uniform), e.g. PF1x1")
    ap.add_argument("--mode", choices=["inhouse", "parflow"], default="inhouse")
    ap.add_argument("--eps", type=float, default=5e-4)
    ap.add_argument("--tol", type=float, default=Settings.tol)
    ap.add_argument("--dt-max", type=float, default=Settings.dt_max)
    ap.add_argument("--phases", default="", help="smoke only: phase durations overriding the storm's, comma separated")
    ap.add_argument("--delta", type=float, default=None, help="smoke only: the C1 pond's width (default: the model's rule)")
    ap.add_argument("--krmean", choices=["upstream", "arithmetic"], default=None,
                    help="smoke only: the interior faces' kr mean (default: arithmetic in-house, upstream ParFlow-like)")
    ap.add_argument("--kind", choices=["read", "smoke", "verify", "test"], default="smoke",
                    help="read: refuses anything but a clean tree (n_runs.py passes it); others run and stay marked")
    ap.add_argument("--checkpoint-s", type=float, default=60.0, help="tests only: the checkpoint interval (default 60 s)")
    a = ap.parse_args()
    st = Settings(tol=a.tol, dt_max=a.dt_max)
    ov = None
    if a.phases:
        ov = [(n, r, float(d)) for (n, r, _), d in zip(STORMS[a.storm], a.phases.split(","))]
    run(a.out, a.soil, a.construction, a.storm, a.fed, a.mesh, a.mode, a.eps, st, ov, a.krmean, a.delta, a.kind, a.checkpoint_s)
