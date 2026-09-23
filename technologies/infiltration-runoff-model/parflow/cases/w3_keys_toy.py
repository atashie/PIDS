#!/usr/bin/env python3
"""W3 ParFlow-side key verification (plan §3.7; record W3_sidecar_core §5) on a 4x4x6 loam box, run
natively. Each test sets ONE unverified key the sidecar needs and checks it does what the manual says,
by mass balance from the pfb outputs. Run: PARFLOW_DIR=~/parflow/install python w3_keys_toy.py [--out DIR]

  A  OverlandFlowPFB          per-cell top flux from a .pfb (rain on one column only)
  B  EvapTransFile            per-cell subsurface source from a .pfb (steady within a chunk)
  C  Mannings PFBFile         per-cell roughness (identical to Constant at the same value; differs otherwise)
  D  OverlandDiffusive        diffusive-wave overland routing runs and closes its books
  E  FlowBarrierZ + FBz PFB   a 1e-6 face multiplier under one column blocks vertical flow there
  F  restart + InitialStep    2 chunks via ICPressure PFBFile reproduce the monolithic run; overhead ratio
"""
import argparse
import glob
import os
import shutil
import time

import numpy as np
from parflow import Run
from parflow.tools.io import read_pfb, write_pfb

NX, NY, NZ = 4, 4, 6
DX, DY, DZ = 1.0, 1.0, 0.25
LOAM = dict(theta_r=0.078, theta_s=0.43, alpha=3.6, n=1.56, Ks=0.25)
AREA = DX * DY
VCELL = DX * DY * DZ
N_DAY = 0.03 / 86400.0      # Manning n = 0.03 s m^-1/3 in ParFlow's day time unit


BASE = 1e-6      # TimingInfo.BaseUnit: every time value (stop, dump, InitialStep) must be a multiple of it


def build(name, out_dir, *, top=("OverlandFlow", -0.5), ic=("Constant", -1.0), mannings=("Constant", N_DAY),
          evap_file=None, fbz_file=None, stop=0.05, dump=0.01, dt0=1e-4, slope_x=-0.02, nx=NX, ny=NY,
          max_step=None):
    r = Run(name, __file__)
    r.FileVersion = 4
    r.Process.Topology.P = r.Process.Topology.Q = r.Process.Topology.R = 1
    r.ComputationalGrid.Lower.X = r.ComputationalGrid.Lower.Y = r.ComputationalGrid.Lower.Z = 0.0
    r.ComputationalGrid.DX, r.ComputationalGrid.DY, r.ComputationalGrid.DZ = DX, DY, DZ
    r.ComputationalGrid.NX, r.ComputationalGrid.NY, r.ComputationalGrid.NZ = nx, ny, NZ
    r.GeomInput.Names = "domain_input"
    r.GeomInput.domain_input.InputType = "Box"
    r.GeomInput.domain_input.GeomName = "domain"
    r.Geom.domain.Lower.X = r.Geom.domain.Lower.Y = r.Geom.domain.Lower.Z = 0.0
    r.Geom.domain.Upper.X, r.Geom.domain.Upper.Y, r.Geom.domain.Upper.Z = nx * DX, ny * DY, NZ * DZ
    r.Geom.domain.Patches = "x_lower x_upper y_lower y_upper z_lower z_upper"
    r.Geom.Perm.Names = "domain"
    r.Geom.domain.Perm.Type = "Constant"
    r.Geom.domain.Perm.Value = LOAM["Ks"]
    r.Perm.TensorType = "TensorByGeom"
    r.Geom.Perm.TensorByGeom.Names = "domain"
    r.Geom.domain.Perm.TensorValX = r.Geom.domain.Perm.TensorValY = r.Geom.domain.Perm.TensorValZ = 1.0
    r.SpecificStorage.Type = "Constant"
    r.SpecificStorage.GeomNames = "domain"
    r.Geom.domain.SpecificStorage.Value = 1e-6
    r.Phase.Names = "water"
    r.Phase.water.Density.Type = "Constant"; r.Phase.water.Density.Value = 1.0
    r.Phase.water.Viscosity.Type = "Constant"; r.Phase.water.Viscosity.Value = 1.0
    r.Contaminants.Names = ""
    r.Geom.Retardation.GeomNames = ""
    r.Gravity = 1.0
    dt0 = max(round(dt0 / BASE) * BASE, BASE)                    # a multiple of the base unit
    r.TimingInfo.BaseUnit = BASE; r.TimingInfo.StartCount = 0; r.TimingInfo.StartTime = 0.0
    r.TimingInfo.StopTime = stop; r.TimingInfo.DumpInterval = dump
    r.TimeStep.Type = "Growth"; r.TimeStep.InitialStep = dt0; r.TimeStep.GrowthFactor = 1.3
    r.TimeStep.MaxStep = dump if max_step is None else max_step; r.TimeStep.MinStep = BASE
    r.Geom.Porosity.GeomNames = "domain"
    r.Geom.domain.Porosity.Type = "Constant"; r.Geom.domain.Porosity.Value = LOAM["theta_s"]
    r.Domain.GeomName = "domain"
    r.Phase.RelPerm.Type = "VanGenuchten"; r.Phase.RelPerm.GeomNames = "domain"
    r.Geom.domain.RelPerm.Alpha = LOAM["alpha"]; r.Geom.domain.RelPerm.N = LOAM["n"]
    r.Phase.Saturation.Type = "VanGenuchten"; r.Phase.Saturation.GeomNames = "domain"
    r.Geom.domain.Saturation.Alpha = LOAM["alpha"]; r.Geom.domain.Saturation.N = LOAM["n"]
    r.Geom.domain.Saturation.SRes = LOAM["theta_r"] / LOAM["theta_s"]; r.Geom.domain.Saturation.SSat = 1.0
    r.Wells.Names = ""
    r.Cycle.Names = "constant"; r.Cycle.constant.Names = "alltime"; r.Cycle.constant.alltime.Length = 1
    r.Cycle.constant.Repeat = -1
    r.BCPressure.PatchNames = "x_lower x_upper y_lower y_upper z_lower z_upper"
    for p in ("x_lower", "x_upper", "y_lower", "y_upper", "z_lower"):
        getattr(r.Patch, p).BCPressure.Type = "FluxConst"
        getattr(r.Patch, p).BCPressure.Cycle = "constant"
        getattr(r.Patch, p).BCPressure.alltime.Value = 0.0
    r.Patch.z_upper.BCPressure.Type = top[0]
    r.Patch.z_upper.BCPressure.Cycle = "constant"
    if top[0] in ("OverlandFlow", "OverlandKinematic", "OverlandDiffusive"):
        r.Patch.z_upper.BCPressure.alltime.Value = top[1]
    elif top[0] == "OverlandFlowPFB":
        r.Patch.z_upper.BCPressure.alltime.FileName = top[1]
    if isinstance(slope_x, str):                                   # 2-D (nz=1) slope field from a .pfb
        r.TopoSlopesX.Type = "PFBFile"; r.TopoSlopesX.GeomNames = "domain"; r.TopoSlopesX.FileName = slope_x
    else:
        r.TopoSlopesX.Type = "Constant"; r.TopoSlopesX.GeomNames = "domain"; r.TopoSlopesX.Geom.domain.Value = slope_x
    r.TopoSlopesY.Type = "Constant"; r.TopoSlopesY.GeomNames = "domain"; r.TopoSlopesY.Geom.domain.Value = 0.0
    if mannings[0] == "Constant":
        r.Mannings.Type = "Constant"; r.Mannings.GeomNames = "domain"; r.Mannings.Geom.domain.Value = mannings[1]
    else:
        r.Mannings.Type = "PFBFile"; r.Mannings.FileName = mannings[1]
    r.PhaseSources.water.Type = "Constant"; r.PhaseSources.water.GeomNames = "domain"
    r.PhaseSources.water.Geom.domain.Value = 0.0
    if evap_file is not None:
        r.Solver.EvapTransFile = True
        r.Solver.EvapTrans.FileName = evap_file
    if fbz_file is not None:
        r.Solver.Nonlinear.FlowBarrierZ = True
        r.FBz.Type = "PFBFile"
        r.Geom.domain.FBz.FileName = fbz_file          # per-geometry key (Geom.<name>.FBz.FileName)
    r.ICPressure.GeomNames = "domain"; r.Geom.domain.ICPressure.RefGeom = "domain"
    if ic[0] == "Constant":
        r.ICPressure.Type = "Constant"; r.Geom.domain.ICPressure.Value = ic[1]
    else:
        r.ICPressure.Type = "PFBFile"; r.Geom.domain.ICPressure.RefPatch = "z_upper"
        r.Geom.domain.ICPressure.FileName = ic[1]
    r.KnownSolution = "NoKnownSolution"
    r.Solver = "Richards"
    r.Solver.TerrainFollowingGrid = True
    if top[0] in ("OverlandKinematic", "OverlandDiffusive"):
        r.Solver.TerrainFollowingGrid.SlopeUpwindFormulation = "Upwind"
        r.Solver.OverlandDiffusive.Epsilon = 1e-5
    r.Solver.MaxIter = 25000; r.Solver.Nonlinear.MaxIter = 200; r.Solver.Nonlinear.ResidualTol = 1e-6
    r.Solver.Nonlinear.EtaChoice = "EtaConstant"; r.Solver.Nonlinear.EtaValue = 1e-3
    r.Solver.Nonlinear.UseJacobian = True; r.Solver.Nonlinear.DerivativeEpsilon = 1e-12
    r.Solver.Nonlinear.StepTol = 1e-16; r.Solver.Nonlinear.Globalization = "LineSearch"
    r.Solver.Linear.KrylovDimension = 20; r.Solver.Linear.MaxRestart = 2; r.Solver.Linear.Preconditioner = "PFMG"
    r.Solver.PrintSaturation = True; r.Solver.PrintOverlandSum = True; r.Solver.PrintEvapTransSum = True
    r.Solver.PrintSubsurfData = False
    return r


def read_run(out_dir, name, dump, ny=NY, nx=NX):
    files = sorted(glob.glob(os.path.join(out_dir, f"{name}.out.press.*.pfb")),
                   key=lambda p: int(os.path.basename(p).split(".")[-2]))
    t, P, S, O, E = [], [], [], [], []
    for pf in files:
        i = int(os.path.basename(pf).split(".")[-2])
        t.append(i * dump)
        P.append(np.asarray(read_pfb(pf)))
        S.append(np.asarray(read_pfb(os.path.join(out_dir, f"{name}.out.satur.{i:05d}.pfb"))))
        of = os.path.join(out_dir, f"{name}.out.overlandsum.{i:05d}.pfb")
        O.append(np.asarray(read_pfb(of)) if os.path.exists(of) else np.zeros((1, ny, nx)))
        ef = os.path.join(out_dir, f"{name}.out.evaptranssum.{i:05d}.pfb")
        E.append(np.asarray(read_pfb(ef)) if os.path.exists(ef) else np.zeros((NZ, ny, nx)))
    return np.array(t), np.array(P), np.array(S), np.array(O), np.array(E)


def balance(t, P, S, O, E, rain_in_rate=0.0):
    """Water-content balance [m^3]: dStorage + dPond vs rain_in + evaptrans_in - overland_out."""
    stor = (LOAM["theta_s"] * S).sum(axis=(1, 2, 3)) * VCELL
    pond = np.maximum(P[:, -1], 0.0).sum(axis=(1, 2)) * AREA
    ovl = O.sum(axis=(1, 2, 3))                       # per-interval overland outflow volume (cumulative below)
    evt = E.sum(axis=(1, 2, 3))
    d = (stor[-1] - stor[0]) + (pond[-1] - pond[0])
    rain = rain_in_rate * t[-1]
    out_cum, evt_cum = float(np.sum(ovl[1:])), float(np.sum(evt[1:]))
    return dict(dStore=stor[-1] - stor[0], dPond=pond[-1] - pond[0], rain=rain, overland_out=out_cum,
                evaptrans=evt_cum, resid=rain + evt_cum - out_cum - d)


def run(r, out_dir):
    t0 = time.perf_counter()
    r.run(working_directory=out_dir)
    return time.perf_counter() - t0


def last_dt(log_path):
    """Last accepted time step from ParFlow's .out.log step table (columns: Sequence #, Time, Delta t,
    Dumpfile #, Recompute?). This is what the next chunk's TimeStep.InitialStep should carry."""
    rows = []
    in_table = False
    for line in open(log_path):
        if line.startswith("Sequence #"):
            in_table = True
            continue
        if in_table:
            parts = line.split()
            if len(parts) >= 3 and parts[0].isdigit():
                rows.append(float(parts[2]))
            elif rows:
                break
    if not rows:
        raise RuntimeError(f"no step table in {log_path}")
    return rows[-1]


def final_press(out_dir, name):
    files = sorted(glob.glob(os.path.join(out_dir, f"{name}.out.press.*.pfb")),
                   key=lambda p: int(os.path.basename(p).split(".")[-2]))
    return files[-1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.expanduser("~/parflow-runs/w3_keys"))
    args = ap.parse_args()
    out = args.out
    shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
    dump = 0.01
    results = {}

    # ---- A: OverlandFlowPFB -- rain on column (j=1, i=1) only ----
    flux = np.zeros((NZ, NY, NX)); flux[-1, 1, 1] = -0.5           # negative = into the domain [m/d]
    write_pfb(os.path.join(out, "topflux.pfb"), flux, dx=DX, dy=DY, dz=DZ)
    r = build("A_pfbflux", out, top=("OverlandFlowPFB", "topflux.pfb"))
    sec = run(r, out); t, P, S, O, E = read_run(out, "A_pfbflux", dump)
    b = balance(t, P, S, O, E, rain_in_rate=0.5 * AREA)
    col = (LOAM["theta_s"] * (S[-1] - S[0])).sum(axis=0) * VCELL + np.maximum(P[-1, -1], 0) * AREA
    results["A OverlandFlowPFB"] = dict(sec=sec, **b, water_in_rained_column=float(col[1, 1]),
                                        water_elsewhere=float(col.sum() - col[1, 1]))

    # ---- B: EvapTransFile -- source +q [1/d] in cell (k=2, j=1, i=2) ----
    q = 0.4                                                        # 1/d -> 0.4 * VCELL m^3/d = 0.1 m^3/d
    src = np.zeros((NZ, NY, NX)); src[2, 1, 2] = q
    write_pfb(os.path.join(out, "evap.pfb"), src, dx=DX, dy=DY, dz=DZ)
    r = build("B_evap", out, top=("OverlandFlow", 0.0), evap_file="evap.pfb")
    sec = run(r, out); t, P, S, O, E = read_run(out, "B_evap", dump)
    b = balance(t, P, S, O, E)
    results["B EvapTransFile"] = dict(sec=sec, **b, expected_source=q * VCELL * t[-1])

    # ---- C: Mannings PFBFile -- same value as Constant -> identical; 100x -> different ----
    WET = ("Constant", -0.05)                                   # near-saturated: runoff within the run
    r = build("C_const", out, top=("OverlandFlow", -0.5), ic=WET, mannings=("Constant", N_DAY))
    run(r, out); tC, PC, SC, OC, EC = read_run(out, "C_const", dump)
    man = np.full((1, NY, NX), N_DAY); write_pfb(os.path.join(out, "man_same.pfb"), man, dx=DX, dy=DY, dz=DZ)   # 2-D field (nz=1), like slopes
    r = build("C_pfb_same", out, top=("OverlandFlow", -0.5), ic=WET, mannings=("PFBFile", "man_same.pfb"))
    run(r, out); t1, P1, S1, O1, E1 = read_run(out, "C_pfb_same", dump)
    man2 = man.copy(); man2[0, :, 2] = 100 * N_DAY; write_pfb(os.path.join(out, "man_diff.pfb"), man2, dx=DX, dy=DY, dz=DZ)
    r = build("C_pfb_diff", out, top=("OverlandFlow", -0.5), ic=WET, mannings=("PFBFile", "man_diff.pfb"))
    run(r, out); t2, P2, S2, O2, E2 = read_run(out, "C_pfb_diff", dump)
    bC = balance(tC, PC, SC, OC, EC, rain_in_rate=0.5 * AREA * NX * NY)
    results["C Mannings PFBFile"] = dict(max_abs_dP_same=float(np.abs(P1 - PC).max()),
                                         max_abs_dP_diff=float(np.abs(P2 - PC).max()),
                                         pond_rough_col_diff=float(np.maximum(P2[-1, -1, :, 2], 0).mean()),
                                         pond_rough_col_const=float(np.maximum(PC[-1, -1, :, 2], 0).mean()),
                                         overland_out_const=bC["overland_out"], resid_const=bC["resid"],
                                         overland_out_diff=balance(t2, P2, S2, O2, E2, 0.5 * AREA * NX * NY)["overland_out"])

    # ---- D: OverlandDiffusive ----
    r = build("D_diffusive", out, top=("OverlandDiffusive", -0.5), ic=WET)
    sec = run(r, out); t, P, S, O, E = read_run(out, "D_diffusive", dump)
    b = balance(t, P, S, O, E, rain_in_rate=0.5 * AREA * NX * NY)
    r = build("D_kinematic", out, top=("OverlandKinematic", -0.5), ic=WET)
    run(r, out); tk, Pk, Sk, Ok, Ek = read_run(out, "D_kinematic", dump)
    bk = balance(tk, Pk, Sk, Ok, Ek, rain_in_rate=0.5 * AREA * NX * NY)
    results["D OverlandDiffusive"] = dict(sec=sec, **b, overland_out_kinematic=bk["overland_out"],
                                          max_abs_dP_vs_kinematic=float(np.abs(P - Pk).max()),
                                          pond_end_diffusive=float(np.maximum(P[-1, -1], 0).mean()),
                                          pond_end_kinematic=float(np.maximum(Pk[-1, -1], 0).mean()))

    # ---- E: FlowBarrierZ -- 1e-6 multiplier at layer k=3 under column (j=2, i=2); rain everywhere ----
    # barrier under column (j=2, i=2); two placements to learn WHICH face the FBz value of cell k multiplies
    # (k=4: the face between layer 4 and the top layer 5, or between 3 and 4). Rain 0.5 m/d for 0.1 d on
    # psi_i = -1 loam wets the top ~2 layers; the barrier must keep the layers below it at the initial S.
    res_E = dict(sec=0.0)
    for kfb in (5, 4):
        fb = np.ones((NZ, NY, NX)); fb[kfb, 2, 2] = 1e-6
        write_pfb(os.path.join(out, f"fbz{kfb}.pfb"), fb, dx=DX, dy=DY, dz=DZ)
        r = build(f"E_fbz{kfb}", out, top=("OverlandFlow", -0.5), fbz_file=f"fbz{kfb}.pfb", stop=0.1, dump=0.02)
        res_E["sec"] += run(r, out); t, P, S, O, E = read_run(out, f"E_fbz{kfb}", 0.02)
        for k in range(NZ):
            res_E[f"fb@k{kfb}: S layer{k} col"] = float(S[-1, k, 2, 2])
        res_E[f"fb@k{kfb}: pond col"] = float(max(P[-1, -1, 2, 2], 0.0))
    r = build("E_nofb", out, top=("OverlandFlow", -0.5), stop=0.1, dump=0.02)
    run(r, out); tn, Pn, Sn, On, En = read_run(out, "E_nofb", 0.02)
    for k in range(NZ):
        res_E[f"no barrier: S layer{k} col"] = float(Sn[-1, k, 2, 2])
    results["E FlowBarrierZ"] = res_E

    # ---- F: restart in 2 chunks + InitialStep carried; overhead vs monolithic ----
    r = build("F_mono", out, top=("OverlandFlow", -0.5), stop=0.1, dump=0.05)
    sec_mono = run(r, out); tm, Pm, Sm, Om, Em = read_run(out, "F_mono", 0.05)
    r = build("F_c1", out, top=("OverlandFlow", -0.5), stop=0.05, dump=0.05)
    sec_c1 = run(r, out)
    pf = os.path.basename(final_press(out, "F_c1"))
    # last accepted dt from the ParFlow log (the .out.log lists each step's dt)
    dt_last = last_dt(os.path.join(out, "F_c1.out.log"))
    r = build("F_c2", out, top=("OverlandFlow", -0.5), ic=("PFBFile", pf), stop=0.05, dump=0.05, dt0=dt_last)
    sec_c2 = run(r, out); t2, P2, S2, O2, E2 = read_run(out, "F_c2", 0.05)
    results["F restart+InitialStep"] = dict(sec_mono=sec_mono, sec_chunked=sec_c1 + sec_c2,
                                            overhead_ratio=(sec_c1 + sec_c2) / sec_mono, dt_carried=dt_last,
                                            max_abs_dP_end=float(np.abs(P2[-1] - Pm[-1]).max()),
                                            max_abs_dS_end=float(np.abs(S2[-1] - Sm[-1]).max()))

    # ---- G: a converging-slope pit (the sump idiom, slopes from a PFB): kinematic routing can never
    # leave the pit; diffusive routing backs water up onto the neighbours once the pit's depth exceeds
    # the bed step (0.05 m per cell). Saturated IC so rain (1 m/d, 0.2 d) becomes surface water. ----
    nxg = 5
    slopes = np.array([[[-0.05, -0.05, 0.0, +0.05, +0.05]]])       # (1, ny=1, nx=5): descends into i=2 from both sides
    write_pfb(os.path.join(out, "slopes_pit.pfb"), slopes, dx=DX, dy=DY, dz=DZ)
    resG = {}
    for bc in ("OverlandKinematic", "OverlandDiffusive"):
        r = build(f"G_{bc}", out, top=(bc, -1.0), ic=("Constant", 0.0), slope_x="slopes_pit.pfb", stop=0.2, dump=0.05, nx=nxg, ny=1)
        sec = run(r, out); t, P, S, O, E = read_run(out, f"G_{bc}", 0.05, ny=1, nx=nxg)
        pond = np.maximum(P[-1, -1, 0, :], 0.0)
        resG[f"{bc} pond depths [m] i=0..4"] = " ".join(f"{v:.4f}" for v in pond)
        resG[f"{bc} pit depth / neighbour depth"] = f"{pond[2]:.4f} / {pond[1]:.4f}"
        resG[f"{bc} overland_out"] = float(O.sum())
    results["G slopes PFB + sump overtop"] = resG

    print("\n==== W3 key verification (native ParFlow v3.15.0) ====")
    for k, v in results.items():
        print(f"{k}:")
        for kk, vv in v.items():
            print(f"    {kk:>26s} = {vv:.6g}" if isinstance(vv, float) else f"    {kk:>26s} = {vv}")


if __name__ == "__main__":
    main()
