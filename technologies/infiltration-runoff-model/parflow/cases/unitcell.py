#!/usr/bin/env python3
"""The repeat-unit test (docs/plans/2026-12-17-unit-cell-test-registration.md): the deck and the run driver.

Two resolved 2-D ParFlow strips down one plane of slope 0.02 (x down the slope, one cell of 1 m along the channels, z up):
STRIP (nine units: soil 0.375 m, channel 0.25 m wide and 0.3125 m deep, soil 0.375 m) and STRIP-0 (the same, no channels).
Upslope edge closed; downslope edge a surface outlet (the kinematic OverlandFlow edge); subsurface sides and base closed.
Terrain-following grid off (the W5-i convention): the plane exists in the overland routing; the soil layers are flat.

This file only builds and runs decks and leaves ParFlow's own dumps (every accepted step) in the run directory; every
meter is computed by unitcell_read.py. One run = the storm's phases chained by a pressure restart (the reference decks'
idiom), at one rung of the ladder; a run that stalls is rerun from t = 0 at the next rung, all rungs inside one wall cap.
"""
import argparse
import json
import os
import subprocess
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pf_logs  # noqa: E402  (the repository's tested log readers)

# ---- the registration's constructions (§2), verbatim ---------------------------------------------------------------
CLAY = dict(theta_r=0.098, theta_s=0.459, alpha=1.50, n=1.25, Ks=0.148)      # feature_trench_tiltedv.py lines 192-197
LOAM = dict(theta_r=0.078, theta_s=0.43, alpha=3.6, n=1.56, Ks=0.25)
FILL = dict(theta_r=0.045, theta_s=0.43, alpha=14.5, n=2.68, Ks=864.0)
SOILS = dict(clay=CLAY, loam=LOAM)
N_UNITS, UNIT_L = 9, 1.0
SOIL_A, CH_W, CH_D = 0.375, 0.25, 0.3125                                    # W5-i lines 62-68
SLOPE = 0.02
H = 3.0
DX0 = DZ0 = 0.0625                                                          # the registered mesh: 144 x 48
DY = 1.0                                                                    # one cell of 1 m along the channels
Z_WT = 0.35                                                                 # hydrostatic above a water table 0.35 m above the base
SS = 1.0e-6
N_PF = 0.05 / 86400.0                                                       # Manning 0.05 s m^-1/3 in day units (the decks')
RATE = 0.5
STORMS = {                                                                  # (phase name, rain m/d, duration d)
    "long": [("storm", RATE, 0.6), ("rec", 0.0, 0.3)],
    "short": [("storm", RATE, 0.05), ("rec", 0.0, 0.3)],
    "two": [("s1", RATE, 0.3), ("gap", 0.0, 0.2), ("s2", RATE, 0.3), ("rec", 0.0, 0.3)],
    "norain": [("dry", 0.0, 0.9)],
}
# the ladder (registration §2: "5 substeps, then 20, then SMG"); substeps set the first step of each phase only
LADDER = [dict(substeps=5, precond="PFMG"), dict(substeps=20, precond="PFMG"), dict(substeps=20, precond="SMG")]
DT_MAX = 0.0025                                                             # the largest step [d] (build addendum)
CAP_S = 3600.0
TOL = 1e-8                                                                  # registration §8a item 1 (the decks used 1e-6)


def grid(refine=1):
    nx, nz = int(round(N_UNITS * UNIT_L / (DX0 / refine))), int(round(H / (DZ0 / refine)))
    return dict(nx=nx, ny=1, nz=nz, dx=DX0 / refine, dy=DY, dz=DZ0 / refine)


def fill_boxes():
    """[(x0, x1, z0, z1)] of the nine channels' fill (unit k occupies [k, k + 1] m)."""
    return [(k * UNIT_L + SOIL_A, k * UNIT_L + SOIL_A + CH_W, H - CH_D, H) for k in range(N_UNITS)]


def configure(r, soil, channels, g, rain, precond, ic, tol=None):
    from parflow.tools.fs import get_absolute_path  # noqa: F401  (pftools import side effects)
    r.FileVersion = 4
    r.Process.Topology.P = 1
    r.Process.Topology.Q = 1
    r.Process.Topology.R = 1
    r.ComputationalGrid.Lower.X = 0.0
    r.ComputationalGrid.Lower.Y = 0.0
    r.ComputationalGrid.Lower.Z = 0.0
    r.ComputationalGrid.DX, r.ComputationalGrid.DY, r.ComputationalGrid.DZ = g["dx"], g["dy"], g["dz"]
    r.ComputationalGrid.NX, r.ComputationalGrid.NY, r.ComputationalGrid.NZ = g["nx"], g["ny"], g["nz"]
    L = g["nx"] * g["dx"]
    names = ["domain_input"] + ([f"fill{k}_input" for k in range(N_UNITS)] if channels else [])
    r.GeomInput.Names = " ".join(names)
    r.GeomInput.domain_input.InputType = "Box"
    r.GeomInput.domain_input.GeomName = "domain"
    r.Geom.domain.Lower.X, r.Geom.domain.Lower.Y, r.Geom.domain.Lower.Z = 0.0, 0.0, 0.0
    r.Geom.domain.Upper.X, r.Geom.domain.Upper.Y, r.Geom.domain.Upper.Z = L, DY, H
    r.Geom.domain.Patches = "x_lower x_upper y_lower y_upper z_lower z_upper"
    fills = [f"fill{k}" for k in range(N_UNITS)] if channels else []
    for k, (x0, x1, z0, z1) in (enumerate(fill_boxes()) if channels else []):
        r.GeomInput[f"fill{k}_input"].InputType = "Box"
        r.GeomInput[f"fill{k}_input"].GeomName = f"fill{k}"
        r.Geom[f"fill{k}"].Lower.X, r.Geom[f"fill{k}"].Upper.X = x0, x1
        r.Geom[f"fill{k}"].Lower.Y, r.Geom[f"fill{k}"].Upper.Y = 0.0, DY
        r.Geom[f"fill{k}"].Lower.Z, r.Geom[f"fill{k}"].Upper.Z = z0, z1
    zone = " ".join(["domain"] + fills)
    r.Geom.Perm.Names = zone
    r.Geom.domain.Perm.Type = "Constant"
    r.Geom.domain.Perm.Value = soil["Ks"]                                     # rho = mu = g = 1: K == Perm
    r.Geom.Porosity.GeomNames = zone
    r.Geom.domain.Porosity.Type = "Constant"
    r.Geom.domain.Porosity.Value = soil["theta_s"]
    r.Phase.RelPerm.Type = "VanGenuchten"
    r.Phase.RelPerm.GeomNames = zone
    r.Geom.domain.RelPerm.Alpha, r.Geom.domain.RelPerm.N = soil["alpha"], soil["n"]
    r.Phase.Saturation.Type = "VanGenuchten"
    r.Phase.Saturation.GeomNames = zone
    r.Geom.domain.Saturation.Alpha, r.Geom.domain.Saturation.N = soil["alpha"], soil["n"]
    r.Geom.domain.Saturation.SRes, r.Geom.domain.Saturation.SSat = soil["theta_r"] / soil["theta_s"], 1.0
    for f in fills:
        r.Geom[f].Perm.Type = "Constant"
        r.Geom[f].Perm.Value = FILL["Ks"]
        r.Geom[f].Porosity.Type = "Constant"
        r.Geom[f].Porosity.Value = FILL["theta_s"]
        r.Geom[f].RelPerm.Alpha, r.Geom[f].RelPerm.N = FILL["alpha"], FILL["n"]
        r.Geom[f].Saturation.Alpha, r.Geom[f].Saturation.N = FILL["alpha"], FILL["n"]
        r.Geom[f].Saturation.SRes, r.Geom[f].Saturation.SSat = FILL["theta_r"] / FILL["theta_s"], 1.0
    r.Perm.TensorType = "TensorByGeom"
    r.Geom.Perm.TensorByGeom.Names = "domain"
    r.Geom.domain.Perm.TensorValX = r.Geom.domain.Perm.TensorValY = r.Geom.domain.Perm.TensorValZ = 1.0
    r.SpecificStorage.Type = "Constant"
    r.SpecificStorage.GeomNames = "domain"
    r.Geom.domain.SpecificStorage.Value = SS
    r.Phase.Names = "water"
    r.Phase.water.Density.Type = "Constant"
    r.Phase.water.Density.Value = 1.0
    r.Phase.water.Viscosity.Type = "Constant"
    r.Phase.water.Viscosity.Value = 1.0
    r.Contaminants.Names = ""
    r.Geom.Retardation.GeomNames = ""
    r.Gravity = 1.0
    r.Domain.GeomName = "domain"
    r.Wells.Names = ""
    r.Cycle.Names = "constant"
    r.Cycle.constant.Names = "alltime"
    r.Cycle.constant.alltime.Length = 1
    r.Cycle.constant.Repeat = -1
    r.BCPressure.PatchNames = "x_lower x_upper y_lower y_upper z_lower z_upper"
    for p in ("x_lower", "x_upper", "y_lower", "y_upper", "z_lower"):           # every subsurface face closed
        r.Patch[p].BCPressure.Type = "FluxConst"
        r.Patch[p].BCPressure.Cycle = "constant"
        r.Patch[p].BCPressure.alltime.Value = 0.0
    r.Patch.z_upper.BCPressure.Type = "OverlandFlow"
    r.Patch.z_upper.BCPressure.Cycle = "constant"
    r.Patch.z_upper.BCPressure.alltime.Value = -rain                           # negative = into the domain
    r.TopoSlopesX.Type = "Constant"                                            # one plane falling toward +x
    r.TopoSlopesX.GeomNames = "domain"
    r.TopoSlopesX.Geom.domain.Value = -SLOPE
    r.TopoSlopesY.Type = "Constant"
    r.TopoSlopesY.GeomNames = "domain"
    r.TopoSlopesY.Geom.domain.Value = 0.0
    r.Mannings.Type = "Constant"
    r.Mannings.GeomNames = "domain"
    r.Mannings.Geom.domain.Value = N_PF
    r.PhaseSources.water.Type = "Constant"
    r.PhaseSources.water.GeomNames = "domain"
    r.PhaseSources.water.Geom.domain.Value = 0.0
    r.KnownSolution = "NoKnownSolution"
    r.ICPressure.GeomNames = "domain"
    r.Geom.domain.ICPressure.RefGeom = "domain"
    if ic is None:
        r.ICPressure.Type = "HydroStaticPatch"                                 # psi = Z_WT - z (TFG off: z from the flat base)
        r.Geom.domain.ICPressure.RefPatch = "z_lower"
        r.Geom.domain.ICPressure.Value = Z_WT
    else:
        r.ICPressure.Type = "PFBFile"
        r.Geom.domain.ICPressure.RefPatch = "z_upper"
        r.Geom.domain.ICPressure.FileName = ic
    # the reference decks' solver block (feature_trench_tiltedv.py 546-568), TFG off
    r.Solver = "Richards"
    r.Solver.TerrainFollowingGrid = False
    r.Solver.MaxIter = 250000
    r.Solver.MaxConvergenceFailures = 3
    r.Solver.Nonlinear.MaxIter = 200
    r.Solver.Nonlinear.ResidualTol = TOL if tol is None else tol
    r.Solver.Nonlinear.EtaChoice = "EtaConstant"
    r.Solver.Nonlinear.EtaValue = 1e-3
    r.Solver.Nonlinear.UseJacobian = True
    r.Solver.Nonlinear.DerivativeEpsilon = 1e-12
    r.Solver.Nonlinear.StepTol = 1e-16
    r.Solver.Nonlinear.Globalization = "LineSearch"
    r.Solver.Linear.KrylovDimension = 20
    r.Solver.Linear.MaxRestart = 2
    r.Solver.Linear.Preconditioner = precond
    r.Solver.PrintOverlandSum = True
    r.Solver.PrintVelocities = True                                            # ParFlow's own face fluxes, every step
    r.Solver.PrintSubsurfData = True                                           # perm and porosity, once


def set_timing(r, dur, substeps, dt_max):
    dt0 = dt_max / substeps
    r.TimingInfo.BaseUnit = dt0
    r.TimingInfo.StartCount = 0
    r.TimingInfo.StartTime = 0.0
    r.TimingInfo.StopTime = dur
    r.TimingInfo.DumpInterval = -1                                             # a dump after EVERY accepted step
    r.TimeStep.Type = "Growth"
    r.TimeStep.InitialStep = dt0
    r.TimeStep.GrowthFactor = 1.3
    r.TimeStep.MaxStep = dt_max
    r.TimeStep.MinStep = dt0 * 1e-3


def run_parflow(r, run_name, wd, timeout_s):
    """Write the database and run ParFlow; at the cap its whole process tree is killed (pf_proc; the group kill used
    before 2026-12-18 left parflow running). (wall_s, timed_out); a process still alive after the kill is an error."""
    import pf_proc
    from parflow.tools import settings
    settings.set_working_directory(wd)
    r.write()
    errs = int(r.validate(working_directory=wd, enable_print=False))
    if errs:
        raise SystemExit(f"{run_name}: {errs} validation errors")
    with open(os.path.join(wd, f"{run_name}.driver.stdout"), "w") as fo:
        wall, timed_out, left = pf_proc.run_capped(["sh", os.path.join(os.environ["PARFLOW_DIR"], "bin", "run"), run_name, "1"],
                                                   cwd=wd, timeout_s=max(timeout_s, 1.0), stdout=fo)
    if left:
        raise SystemExit(f"{run_name}: processes {left} still alive after the cap's kill")
    return wall, timed_out


def final_press(wd, run_name):
    files = sorted((f for f in os.listdir(wd) if f.startswith(f"{run_name}.out.press.") and f.endswith(".pfb")),
                   key=lambda f: int(f.split(".")[-2]))
    return files[-1] if files else None


def _git_state():
    """The repository's head and whether the unit-cell code differs from it (a read run is launched on a clean tree)."""
    def g(*a):
        return subprocess.run(["git", *a], cwd=HERE, capture_output=True, text=True).stdout.strip()
    dirty = g("status", "--porcelain", "--", "unitcell.py", "unitcell_read.py")
    return dict(head=g("rev-parse", "HEAD"), unitcell_dirty=bool(dirty))


def run_case(construction, soil, storm, refine=1, step_frac=1.0, out_root=None, cap_s=CAP_S, tag_extra="", hook=None,
             setting=None):
    """hook(r, dur, rung, dt_max), if given, runs after the deck and its timing are set (a solver setting of the single-unit
    mesh and stall registration, S4 (d)); `setting` names it in the manifest."""
    from parflow import Run
    channels = construction == "strip"
    g = grid(refine)
    dt_max = DT_MAX * step_frac
    tag = f"{construction}_{soil}_{storm}" + (f"_r{refine}" if refine != 1 else "") + \
          (f"_dt{step_frac:g}" if step_frac != 1.0 else "") + tag_extra
    root = os.path.join(out_root, tag)
    if os.path.exists(root):
        raise SystemExit(f"{root} exists: every run directory is fresh")
    os.makedirs(root)
    t_start = time.time()
    manifest = dict(tag=tag, construction=construction, soil=soil, storm=storm, refine=refine, step_frac=step_frac,
                    grid=g, dt_max=dt_max, cap_s=cap_s, tol=TOL, ladder=LADDER, phases=STORMS[storm], rungs=[],
                    driver_sha256=__import__("hashlib").sha256(open(__file__, "rb").read()).hexdigest(),
                    git=_git_state(), setting=setting,
                    started=time.strftime("%Y-%m-%d %H:%M:%S"))
    outcome = "stalled"
    for ri, rung in enumerate(LADDER):
        wd = os.path.join(root, f"rung{ri}")
        os.makedirs(wd)
        rec = dict(rung=ri, **rung, phases=[])
        ic, ok = None, True
        for pname, rain, dur in STORMS[storm]:
            left = cap_s - (time.time() - t_start)
            if left <= 0:
                ok = False
                rec["phases"].append(dict(name=pname, skipped="cap"))
                break
            run_name = f"{tag}_{pname}"
            r = Run(run_name, __file__)
            configure(r, SOILS[soil], channels, g, rain, rung["precond"], ic)
            set_timing(r, dur, rung["substeps"], dt_max)
            if hook is not None:
                hook(r, dur, rung, dt_max)
            wall, timed_out = run_parflow(r, run_name, wd, left)
            log = os.path.join(wd, f"{run_name}.out.log")
            ks = pf_logs.kinsol_summary(pf_logs.kinsol_log_for(log))
            done = (not timed_out) and pf_logs.phase_complete(log, dur)
            t_, d_ = pf_logs.step_table(log)
            rec["phases"].append(dict(name=pname, rain=rain, dur=dur, wall_s=wall, timed_out=timed_out, complete=done,
                                      reached=pf_logs.reached(log), logged_steps=len(t_), kinsol=ks))
            print(f"  {tag} rung {ri} {pname}: complete {done}, reached {pf_logs.reached(log):.6f} of {dur} d, "
                  f"{len(t_)} logged steps, KINSOL {ks['n']} solves / {ks['failed']} failed, wall {wall:.0f} s"
                  + (" -- CAP" if timed_out else ""), flush=True)
            if not done:
                ok = False
                if timed_out:
                    rec["capped"] = True
                break
            ic = final_press(wd, run_name)
            if ri == 0 and ic is None:
                raise SystemExit(f"{run_name}: no pressure dump")
            # the next phase reads this phase's final pressure from its own directory (copied beside it)
        manifest["rungs"].append(rec)
        if ok:
            outcome = "completed"
            break
        if rec.get("capped"):
            outcome = "capped"
            break
    manifest.update(outcome=outcome, wall_s=time.time() - t_start, ended=time.strftime("%Y-%m-%d %H:%M:%S"))
    json.dump(manifest, open(os.path.join(root, "manifest.json"), "w"), indent=1, default=str)
    print(f"{tag}: {outcome} in {manifest['wall_s']:.0f} s", flush=True)
    return manifest


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("construction", choices=["strip", "strip0"])
    ap.add_argument("soil", choices=list(SOILS))
    ap.add_argument("storm", choices=list(STORMS))
    ap.add_argument("--refine", type=int, default=1)
    ap.add_argument("--step-frac", type=float, default=1.0)
    ap.add_argument("--out", default=os.path.expanduser("~/parflow-runs/unitcell"))
    ap.add_argument("--cap-s", type=float, default=CAP_S)
    ap.add_argument("--tag-extra", default="")
    ap.add_argument("--phases", default="", help="smoke only: a comma list of phase durations overriding the storm's")
    ap.add_argument("--tol", type=float, default=None, help="the nonlinear ResidualTol (default 1e-8; 1e-6 only for the rerun of §8a item 1)")
    a = ap.parse_args()
    if a.phases:
        durs = [float(v) for v in a.phases.split(",")]
        STORMS[a.storm] = [(n, r_, d) for (n, r_, _), d in zip(STORMS[a.storm], durs)]
    if a.tol is not None:
        TOL = a.tol
    run_case(a.construction, a.soil, a.storm, a.refine, a.step_frac, a.out, a.cap_s, a.tag_extra)
