#!/usr/bin/env python3
"""The single-unit mesh and stall test (docs/plans/2026-12-18-single-unit-mesh-and-stall-registration.md): one closed
unit of the repeat-unit strip (UNIT, or UNIT-0 without the channel) at a mesh level (rx, rz) -- cells 0.0625 m / rx across
and 0.0625 m / rz deep -- or at (1, 1) with the top 0.0625 m in graded layers, under a named solver setting.

The deck is the cascade's unit deck (unitcascade.configure_unit: unitcell.configure for one unit; tolerance 1e-8, largest
step 0.0025 d, the three-rung ladder). B0 is that deck as run so far: it writes the misspelt `Solver.Linear.MaxRestart`,
which ParFlow does not read, so it has no Krylov restarts. B1 adds `Solver.Linear.MaxRestarts` 2. Every candidate of §2 S3
is one change from B1 (SETTINGS). Forcing: unfed (rain only) or fed (rain plus a run-on of 0.25 m^3/d per m during every
rain phase, put on the first cell's top as Q / (dx dy) through an OverlandFlowPFB file, one file and one ParFlow run per
phase). The graded deck uses ParFlow's variable dz (Solver.Nonlinear.VariableDz, dzScale nzList) on the level grid; its
geometry boxes are in ParFlow's nominal coordinates (k DZ) and its start is written from the physical cell centres.
Every run's KINSOL log is written at NormalVerbosity, which adds the max norm KINSOL tests at each iteration (output only).
"""
import argparse
import hashlib
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pf_logs  # noqa: E402
import unitcell as uc  # noqa: E402

OUT = os.path.expanduser("~/parflow-runs/unitmesh")
Q_RUNON = 0.25                                                   # m^3/d per m of channel, during every rain phase (§2)
GRADED_TOP = [0.03125, 0.015625, 0.0078125, 0.0078125]           # the registered top cell split, bottom to top [m]
PART_CAP = dict(S=3 * 3600.0, package=16 * 3600.0)               # §6 rule 3
CAP_RUN = dict(S=600.0, M=3600.0)                                # §6 rule 1
LADDER = [dict(rung=0, substeps=5, precond="PFMG"), dict(rung=1, substeps=20, precond="PFMG"),
          dict(rung=2, substeps=20, precond="SMG")]               # unitcell.LADDER

# ---- the settings (§2 Baselines and S3; keys and values checked against the 3.15.0 source in §9) --------------------
SETTINGS = {
    "B0": dict(base=None, keys={}, what="the deck as run so far (MaxRestart misspelt: no Krylov restarts)"),
    "B1": dict(base="B0", keys={"Solver.Linear.MaxRestarts": 2}, what="the deck as meant: MaxRestarts 2"),
    "C1": dict(keys={"Solver.Nonlinear.MaxIter": 600}, what="Newton iteration limit 200 -> 600"),
    "C2": dict(keys={"Solver.Linear.KrylovDimension": 50, "Solver.Linear.MaxRestarts": 5},
               what="Krylov dimension 50 with 5 restarts"),
    "C3": dict(keys={"Solver.Linear.Preconditioner.PCMatrixType": "FullJacobian"}, what="preconditioner matrix FullJacobian"),
    "C4": dict(keys={"Solver.Nonlinear.EtaValue": 1e-5}, what="EtaValue 1e-3 -> 1e-5 (EtaConstant)"),
    "C5": dict(keys={"Solver.Nonlinear.EtaChoice": "Walker1"}, what="EtaChoice EtaConstant -> Walker1"),
    "C6": dict(keys={}, dt_frac=0.25, what="largest step 0.0025 -> 0.000625 d"),
    "C7": dict(keys={}, substeps=320, what="first step of each phase dt_max / 320"),
    "C8": dict(keys={"Solver.MaxConvergenceFailures": 6}, min_step_frac=1 / 8,
               what="MaxConvergenceFailures 3 -> 6; MinStep / 8"),
    "C9": dict(keys={"Solver.Nonlinear.ResidualTol": 1e-7}, what="tolerance 1e-8 -> 1e-7"),
    "C10": dict(keys={"Solver.Nonlinear.UseJacobian": False},
                what="finite-difference Jacobian-vector products (DerivativeEpsilon stays 1e-12)"),
    "C11": dict(keys={"Solver.Nonlinear.Globalization": "InexactNewton"}, what="globalization LineSearch -> InexactNewton"),
    # MinPressureHead: ParFlow reads a double (problem_phase_rel_perm.c 1900); the pftools schema accepts only an integer
    "C12": dict(keys={}, relperm_table=dict(NumSamplePoints=20000, MinPressureHead=-10, InterpolationMethod="Spline"),
                what="relative permeability from a spline table, 20000 points over 0 to -10 m"),
    "C13": dict(keys={}, bc="OverlandKinematic", unfed_only=True, diagnostic=True,
                what="top boundary OverlandKinematic (Epsilon default 1e-5); unfed cases only"),
    "C14": dict(keys={}, specific_storage=1e-4, diagnostic=True, what="specific storage 1e-6 -> 1e-4 per m"),
    "C12d": dict(keys={}, relperm_table=dict(NumSamplePoints=40000, MinPressureHead=-10, InterpolationMethod="Spline"),
                 what="candidate 12 with the sample points doubled (its eligibility check)"),
    "C12e": dict(keys={}, relperm_table=dict(NumSamplePoints=80000, MinPressureHead=-10, InterpolationMethod="Spline"),
                 what="candidate 12 at 80000 points (reviewer's condition 4: C12d against it too)"),
    # the two combinations of §6 rule 2, named by the reviewer on 2026-12-18 as evidence on the cause
    "K1": dict(keys={"Solver.MaxConvergenceFailures": 6, "Solver.Nonlinear.EtaValue": 1e-5}, min_step_frac=1 / 8,
               dt_frac=0.25, what="combination C8 + C4 + C6"),
    "K2": dict(keys={"Solver.MaxConvergenceFailures": 6}, min_step_frac=1 / 8,
               relperm_table=dict(NumSamplePoints=40000, MinPressureHead=-10, InterpolationMethod="Spline"),
               what="combination C8 + C12d"),
    "K2e": dict(keys={"Solver.MaxConvergenceFailures": 6}, min_step_frac=1 / 8,
                relperm_table=dict(NumSamplePoints=80000, MinPressureHead=-10, InterpolationMethod="Spline"),
                what="K2 with the sample points doubled (its table check)"),
}
for _n, _s in SETTINGS.items():
    if _n[0] in "CK":
        _s.setdefault("base", "B1")


def setting(name):
    """A setting with its base's fields merged under its own (keys merged; scalar fields from the nearest definition)."""
    s = SETTINGS[name]
    if s["base"] is None:
        return dict(s, keys=dict(s["keys"]))
    b = setting(s["base"])
    out = dict(b)
    out.update({k: v for k, v in s.items() if k != "keys"})
    out["keys"] = {**b["keys"], **s["keys"]}
    return out


def written_keys(name):
    return setting(name)["keys"]


# ---- the levels and the forcing (tested) ----------------------------------------------------------------------------
def grid(rx, rz, graded=False):
    """The level (rx, rz); graded: (1, 1) with the top 0.0625 m split into GRADED_TOP. dz is ParFlow's nominal DZ."""
    dx = uc.DX0 / rx
    if graded:
        if (rx, rz) != (1, 1):
            raise ValueError("the graded deck is registered at (1, 1) only")
        layers = [uc.DZ0] * 47 + GRADED_TOP
        return dict(nx=16, ny=1, nz=len(layers), dx=dx, dy=uc.DY, dz=uc.DZ0, dz_layers=layers,
                    dz_scale=[v / uc.DZ0 for v in layers], z_top_nominal=len(layers) * uc.DZ0)
    dz = uc.DZ0 / rz
    return dict(nx=16 * rx, ny=1, nz=48 * rz, dx=dx, dy=uc.DY, dz=dz, dz_layers=None, dz_scale=None,
                z_top_nominal=48 * rz * dz)


def _layers(g):
    return np.full(g["nz"], g["dz"]) if g["dz_layers"] is None else np.asarray(g["dz_layers"], float)


def ic_hydrostatic(g):
    """psi = Z_WT - z at the physical cell centres, (nz, 1, nx). ParFlow's HydroStaticPatch uses the nominal centres
    (problem_ic_phase_pressure.c has no z_mult), so the graded deck starts from this file instead."""
    L = _layers(g)
    zc = np.cumsum(L) - 0.5 * L
    return np.repeat((uc.Z_WT - zc)[:, None, None], g["nx"], axis=2)


def phases(storm, fed):
    """(name, rain m/d, duration d, run-on m^3/d per m) for each phase."""
    return [(n, rain, dur, (Q_RUNON if (fed and rain > 0) else 0.0)) for n, rain, dur in uc.STORMS[storm]]


def top_flux(g, rain, Q):
    """The OverlandFlowPFB field [m/d, negative = in]: -rain on every top cell, -(rain + Q / (dx dy)) on the first."""
    a = np.zeros((g["nz"], 1, g["nx"]))
    a[-1, 0, :] = -rain
    a[-1, 0, 0] = -(rain + Q / (g["dx"] * g["dy"]))
    return a


def tag_of(construction, soil, storm, rx, rz, graded, fed, name, dt_frac=1.0, tol=None):
    return (f"{construction}_{soil}_{storm}_{'fed' if fed else 'unfed'}_" + ("graded" if graded else f"l{rx}x{rz}") +
            f"_{name}" + (f"_dt{dt_frac:g}" if dt_frac != 1.0 else "") + (f"_tol{tol:g}" if tol else ""))


def budget_left(ledger, part):
    """Seconds left for a part: part S has 3 h; every run of the package (S and M) shares 16 h (§6 rule 3)."""
    used = dict(S=0.0, all=0.0)
    if os.path.exists(ledger):
        for line in open(ledger):
            e = json.loads(line)
            used["all"] += e["wall_s"]
            if e["part"] == "S":
                used["S"] += e["wall_s"]
    left = PART_CAP["package"] - used["all"]
    if part == "S":
        left = min(left, PART_CAP["S"] - used["S"])
    return left


def _git_state():
    """The repository's head and whether the code a run uses differs from it (a read run is launched on a clean tree)."""
    import subprocess

    def g(*a):
        return subprocess.run(["git", *a], cwd=HERE, capture_output=True, text=True).stdout.strip()
    files = ["unitmesh.py", "unitcell.py", "unitcell_read.py", "pf_proc.py", "pf_logs.py"]
    return dict(head=g("rev-parse", "HEAD"), dirty=g("status", "--porcelain", "--", *files).splitlines())


# ---- the deck -------------------------------------------------------------------------------------------------------
def _set(r, path, value):
    obj = r
    parts = path.split(".")
    for p in parts[:-1]:
        obj = getattr(obj, p)
    setattr(obj, parts[-1], value)


def configure(r, soil, g, channels, rain, precond, ic, top_file=None):
    """unitcell.configure for one unit (as unitcascade.configure_unit), then the level's variable dz and the run-on file."""
    n_save = uc.N_UNITS
    uc.N_UNITS = 1
    try:
        uc.configure(r, uc.SOILS[soil], channels, g, rain, precond, ic)
    finally:
        uc.N_UNITS = n_save
    if g["dz_layers"] is not None:                               # geometry in nominal coordinates; layers by dzScale
        r.Geom.domain.Upper.Z = g["z_top_nominal"]
        if channels:
            r.Geom.fill0.Upper.Z = g["z_top_nominal"]            # Lower.Z = H - CH_D is nominal = physical (layers 0-46)
        r.Solver.Nonlinear.VariableDz = True
        r.dzScale.GeomNames = "domain"
        r.dzScale.Type = "nzList"
        r.dzScale.nzListNumber = g["nz"]
        for k, v in enumerate(g["dz_scale"]):
            getattr(r.Cell, f"_{k}").dzScale.Value = v
        r.Solver.PrintDZMultiplier = True
    if top_file is not None:
        r.Patch.z_upper.BCPressure.Type = "OverlandFlowPFB"
        r.Patch.z_upper.BCPressure.alltime.FileName = top_file
    r.Solver.Nonlinear.PrintFlag = "NormalVerbosity"             # output only: the max norm KINSOL tests, per iteration


def apply_setting(r, s, channels, n_fills=1):
    for k, v in s["keys"].items():
        _set(r, k, v)
    if s.get("relperm_table"):
        for reg in ["domain"] + ([f"fill{i}" for i in range(n_fills)] if channels else []):
            for k, v in s["relperm_table"].items():
                _set(r, f"Geom.{reg}.RelPerm.{k}", v)
    if s.get("bc"):
        r.Patch.z_upper.BCPressure.Type = s["bc"]
    if s.get("specific_storage"):
        r.Geom.domain.SpecificStorage.Value = s["specific_storage"]


def timing(r, dur, substeps, dt_max, s):
    uc.set_timing(r, dur, s.get("substeps") or substeps, dt_max)
    if s.get("min_step_frac"):
        r.TimeStep.MinStep = r.TimeStep.MinStep * s["min_step_frac"]


def _write_pfb(path, a, g):
    from parflow.tools.io import write_pfb
    write_pfb(path, a, p=1, q=1, r=1, dx=g["dx"], dy=g["dy"], dz=g["dz"], dist=True)


def run_level(root, part, construction, soil, storm, rx, rz, graded, fed, name, cap_s, rungs=None, dt_frac=1.0,
              tol=None, ledger=None, suffix=""):
    """One run of one unit (all rungs of `rungs`, default the whole ladder, inside one wall cap). Returns the manifest."""
    from parflow import Run
    channels = construction == "unit"
    s = setting(name)
    if s.get("unfed_only") and fed:
        raise SystemExit(f"{name} takes no flux file: unfed cases only")
    g = grid(rx, rz, graded)
    tag = tag_of(construction, soil, storm, rx, rz, graded, fed, name, dt_frac, tol) + suffix
    d = os.path.join(root, tag)
    if os.path.exists(d):
        raise SystemExit(f"{d} exists: every run directory is fresh")
    os.makedirs(d)
    t0 = time.time()
    deadline = t0 + cap_s
    dt_max = uc.DT_MAX * s.get("dt_frac", 1.0) * dt_frac
    ladder = LADDER if rungs is None else [LADDER[i] for i in rungs]
    ph = phases(storm, fed)
    man = dict(tag=tag, part=part, construction=construction, channels=channels, soil=soil, storm=storm, fed=fed,
               Q_runon=Q_RUNON if fed else 0.0, rx=rx, rz=rz, graded=graded, refine=None, n_units=1,
               dz_layers=g["dz_layers"], grid=g, setting=name, setting_def=s, dt_frac=dt_frac, dt_max=dt_max,
               tol=(tol if tol is not None else s["keys"].get("Solver.Nonlinear.ResidualTol", uc.TOL)),
               specific_storage=s.get("specific_storage", uc.SS), cap_s=cap_s, ladder=ladder, phases=ph, rungs=[],
               driver_sha256=hashlib.sha256(open(__file__, "rb").read()).hexdigest(), git=_git_state(),
               started=time.strftime("%Y-%m-%d %H:%M:%S"))
    outcome = "stalled"
    for rung in ladder:
        wd = os.path.join(d, f"rung{rung['rung']}")
        os.makedirs(wd)
        ic = None
        if graded:
            ic = "ic_graded.pfb"
            _write_pfb(os.path.join(wd, ic), ic_hydrostatic(g), g)
        segs, ok, capped = [], True, False
        for pname, rain, dur, Q in ph:
            run = f"{tag}_{pname}"
            top = None
            if Q > 0.0:
                top = f"{run}_top.pfb"
                _write_pfb(os.path.join(wd, top), top_flux(g, rain, Q), g)
            r = Run(run, __file__)
            configure(r, soil, g, channels, rain, rung["precond"], ic, top)
            apply_setting(r, s, channels)
            if tol is not None:
                r.Solver.Nonlinear.ResidualTol = tol
            timing(r, dur, rung["substeps"], dt_max, s)
            wall, timed_out = uc.run_parflow(r, run, wd, deadline - time.time())
            log = os.path.join(wd, f"{run}.out.log")
            done = (not timed_out) and pf_logs.phase_complete(log, dur)
            t_, _d = pf_logs.step_table(log)
            ks = pf_logs.kinsol_summary(pf_logs.kinsol_log_for(log))
            segs.append(dict(name=run, phase=pname, rain=rain, dur=dur, Q=Q, wall_s=wall, timed_out=timed_out,
                             complete=done, reached=pf_logs.reached(log), logged_steps=len(t_), kinsol=ks))
            print(f"  {tag} rung {rung['rung']} {pname}: complete {done}, reached {pf_logs.reached(log):.6f} of {dur} d, "
                  f"KINSOL {ks['n']} solves / {ks['failed']} failed, wall {wall:.0f} s" + (" -- CAP" if timed_out else ""),
                  flush=True)
            if not done:
                ok, capped = False, timed_out
                break
            ic = uc.final_press(wd, run)
        man["rungs"].append(dict(rung=rung["rung"], precond=rung["precond"], substeps=s.get("substeps") or rung["substeps"],
                                 segments=segs))
        if ok:
            outcome = "completed"
            break
        if capped or time.time() >= deadline:
            outcome = "capped"
            break
    man.update(outcome=outcome, wall_s=time.time() - t0, ended=time.strftime("%Y-%m-%d %H:%M:%S"))
    json.dump(man, open(os.path.join(d, "manifest.json"), "w"), indent=1, default=str)
    if ledger:
        with open(ledger, "a") as f:
            f.write(json.dumps(dict(tag=tag, part=part, wall_s=man["wall_s"], outcome=outcome, started=man["started"],
                                    ended=man["ended"])) + "\n")
    print(f"{tag}: {outcome} in {man['wall_s']:.0f} s", flush=True)
    return man


def strip_hook(name):
    """S4 (d): the setting applied to the nine-unit strip of unitcell.run_case (its hook runs after configure and timing)."""
    s = setting(name)

    def hook(r, dur, rung, dt_max):
        apply_setting(r, s, True, n_fills=uc.N_UNITS)               # the strip has nine fills
        timing(r, dur, rung["substeps"], dt_max * s.get("dt_frac", 1.0), s)
        r.Solver.Nonlinear.PrintFlag = "NormalVerbosity"
    return hook


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("part", choices=["S", "M", "smoke"])
    ap.add_argument("construction", choices=["unit", "unit0", "strip"], help="strip: S4 (d), the nine-unit strip")
    ap.add_argument("soil", choices=list(uc.SOILS))
    ap.add_argument("storm", choices=list(uc.STORMS))
    ap.add_argument("setting", choices=list(SETTINGS))
    ap.add_argument("--fed", action="store_true")
    ap.add_argument("--rx", type=int, default=1)
    ap.add_argument("--rz", type=int, default=1)
    ap.add_argument("--graded", action="store_true")
    ap.add_argument("--rungs", default="", help="a comma list of rungs (default: the ladder)")
    ap.add_argument("--dt-frac", type=float, default=1.0)
    ap.add_argument("--tol", type=float, default=None)
    ap.add_argument("--phases", default="", help="smoke only: a comma list of phase durations overriding the storm's")
    ap.add_argument("--suffix", default="", help="a name suffix, e.g. _rerun1 after a tooling failure (§6 rule 4)")
    ap.add_argument("--cap-s", type=float, default=None, help="a lower cap for this run [s] (S3: 180, the reviewer's)")
    a = ap.parse_args()
    rungs = [int(v) for v in a.rungs.split(",")] if a.rungs else None
    if a.part == "smoke":
        root, ledger, cap = os.path.join(OUT, "smoke"), None, CAP_RUN["S"]
        if a.phases:
            durs = [float(v) for v in a.phases.split(",")]
            uc.STORMS[a.storm] = [(n, r_, dd) for (n, r_, _), dd in zip(uc.STORMS[a.storm], durs)]
    else:
        if a.phases:
            raise SystemExit("--phases is for smoke runs only")
        # part M's runs have a folder of their own: some share a configuration (and so a name) with an S4 (b) run
        root, ledger = (OUT if a.part == "S" else os.path.join(OUT, "M")), os.path.join(OUT, "ledger.jsonl")
        left = budget_left(ledger, a.part)
        if left <= 0:
            raise SystemExit(f"part {a.part}: no run time left under §6 rule 3")
        cap = min(uc.CAP_S if a.construction == "strip" else CAP_RUN[a.part], left)   # S4 (d): one run, 1 h cap
    if a.cap_s is not None:
        cap = min(cap, a.cap_s)
    os.makedirs(root, exist_ok=True)
    if a.construction == "strip":                                # S4 (d): unitcell.run_case with the setting's hook
        m = uc.run_case("strip", a.soil, a.storm, out_root=root, cap_s=cap, tag_extra=f"_{a.setting}{a.suffix}",
                        hook=strip_hook(a.setting), setting=a.setting)
        if ledger:
            with open(ledger, "a") as f:
                f.write(json.dumps(dict(tag=m["tag"], part=a.part, wall_s=m["wall_s"], outcome=m["outcome"],
                                        started=m["started"], ended=m["ended"])) + "\n")
    else:
        run_level(root, a.part, a.construction, a.soil, a.storm, a.rx, a.rz, a.graded, a.fed, a.setting, cap, rungs,
                  a.dt_frac, a.tol, ledger, a.suffix)
