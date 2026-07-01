#!/usr/bin/env python3
"""ParFlow feature-probe W0b (convergent) -- tilted-V catchment + a high-K feature ON the convergence line.

The stringent W0b test. Prior W0b showed ParFlow STABLY resolves a 0.15 m coarse-sand feature in a clay
matrix (~5838x contrast) on a coupled 3-D hillslope AND that the runoff/infiltration partition is
grid-converged -- BUT on a FLAT hillslope the single feature moved only ~9% of the storm (incremental),
so the feature was barely probed. This deck puts the SAME feature ON the CONVERGENCE LINE of a tilted-V,
where surface water concentrates from both hillslope planes -- the PIDS-relevant regime (networks install
along convergence lines) and a much more stringent feasibility test of ParFlow's stability there.

It is ``feature_probe_3d.py`` -- REUSED VERBATIM in its {soils (CLAY base + coarse-sand FEATURE Ks=864),
feature-Box wiring into all four property lists, BCs idiom, storm, IC, ANALYTIC-Jacobian solver block,
partition readout} -- with ONLY these changes, borrowed from ``tilted_v_catchment.py``:
  * a CONVERGENT tilted-V topography: TopoSlopesX = -SX for x<XC and +SX for x>XC (both hillslope planes
    route overland toward the central channel line at x = XC = L/2), plus a gentle down-valley
    TopoSlopesY = -SY (routes toward the y=W outlet). Built from SLOPES on left/right geom boxes, not
    geometry (the ParFlow tilted-V idiom), exactly as tilted_v_catchment.py.
  * the outlet + lateral-GW DirEquil drain face MOVED from x_upper (feature_probe_3d's downslope face) to
    y_upper (y=W, the down-valley outlet of the V) -- because here x is the CROSS-slope (channel) direction
    and the catchment drains down-valley in +y. Everything else (top OverlandFlow, no-flow base/sides/
    up-valley) is the same idiom. PF_NOGW=1 -> y_upper becomes a no-flow wall (the overland-only control).
  * the feature Box is CENTRED ON the convergence line: x in [XC-0.075, XC+0.075], y mid-domain, full-column
    vertical shaft (as feature_probe_3d).
  * grid REFINED to ~2-3 cells across the 0.15 m feature on a MODEST domain (coarse, so it finishes fast).

CRITICAL (kept verbatim from feature_probe_3d): the ANALYTIC Jacobian (Solver.Nonlinear.UseJacobian=True,
the PF_JAC logic). The finite-difference default STALLS on the clay+feature contrast (KINSol non-convergence,
residual frozen just above tol); the analytic Jacobian is what makes clay+feature run to completion.

Run (inside the ParFlow Docker container, from a copy of this file in the mounted dir):
    docker run --rm -v $HOME/parflow-runs/feature_probe_tiltedv:/data \
        parflow/parflow:latest feature_probe_tiltedv.py 1 1 1

  No-GW overland-only control (y_upper -> no-flow wall):
    docker run --rm -e PF_NOGW=1 -v $HOME/parflow-runs/feature_probe_tiltedv:/data \
        parflow/parflow:latest feature_probe_tiltedv.py 1 1 1

  Finite-diff Jacobian A/B (expected to STALL, per feature_probe_3d): PF_JAC=0.
  Loam-base wiring control: PF_SCENARIOS=loam_feature.

See ``feature_probe_3d.py`` and ``tilted_v_catchment.py`` for the full source formulations.
"""
import glob
import os

import numpy as np
from parflow import Run
from parflow.tools.fs import mkdir, get_absolute_path

try:
    from parflow.tools.io import read_pfb
except ImportError:
    from parflow import read_pfb

# --- domain: MODEST convergent-V box; grid COARSE (~2-3 cells across the 0.15 m feature) ------
# Cross-slope x (toward the channel at XC=L/2): L=3.0, NX=48 (even -> channel on a cell face) -> DX=0.0625
#   -> 0.15/0.0625 = 2.4 cells across the feature. Down-valley y: W=4.0, NY=20 -> DY=0.20 (coarse; routing).
#   Depth z: H=1.0, NZ=16 -> DZ=0.0625. Total cells = 48*20*16 = 15,360 (~same as feature_probe_3d's
#   coarsest 67x13x16=13,936 rung -> comparable ~coarse runtime).
L, W, H = 3.0, 4.0, 1.0
NX = int(os.environ.get("PF_NX", "48"))       # cross-slope (channel) direction; even -> channel on a face
NY = int(os.environ.get("PF_NY", "20"))       # down-valley (outlet) direction
NZ = int(os.environ.get("PF_NZ", "16"))
DX, DY, DZ = L / NX, W / NY, H / NZ
XC = L / 2.0                                  # central convergence (channel) line
SX = 0.05                                     # cross-slope toward the channel (= feature_probe_3d S0, tilted_v SX)
SY = 0.02                                     # gentle down-valley slope toward the y=W outlet (= tilted_v SY)
Z_WT = 0.35                                   # antecedent hydrostatic water table elevation (m) (= feature_probe_3d)
H_EXT = 0.20                                  # down-valley external head the lateral GHB drains toward (m)
N_SI = 0.05
N_PF = N_SI / 86400.0                          # SI Manning (s) -> ParFlow day-units (~5.79e-7)

# --- feature geometry: a vertical shaft 0.15 x 0.15 m in (x,y), ON the convergence line -------
FEAT_W = 0.15                                  # feature footprint (square) [m]
FEAT_DEPTH = 1.4                               # shaft depth from the surface [m] (clamped to H below)
FX0, FX1 = XC - FEAT_W / 2, XC + FEAT_W / 2         # x in [1.425, 1.575] -> STRADDLES the channel line XC=1.5
FY0, FY1 = W / 2 - FEAT_W / 2, W / 2 + FEAT_W / 2   # y in [1.925, 2.075] (mid down-valley)
FZ0, FZ1 = max(H - FEAT_DEPTH, 0.0), H              # z in [0, 1] (H=1 < 1.4 -> full-column shaft)

# --- soils (SI m/day) -- VERBATIM from feature_probe_3d --------------------------------------
CLAY = dict(theta_r=0.098, theta_s=0.459, alpha=1.50, n=1.25, Ks=0.148)
FEATURE = dict(theta_r=0.045, theta_s=0.43, alpha=14.5, n=2.68, Ks=864.0)   # ~5838x contrast to clay
LOAM = dict(theta_r=0.078, theta_s=0.43, alpha=3.6, n=1.56, Ks=0.25)        # wiring-vs-contrast control

STORM = dict(rate=0.50, storm_dur=0.30, t_end=0.50)   # VERBATIM from feature_probe_3d
SCENARIOS = {
    "clay_feature": dict(soil=CLAY, feature=FEATURE, **STORM),
    "loam_feature": dict(soil=LOAM, feature=FEATURE, **STORM),
    # H2H (2026-07-01): baseline = the feature Box filled with CLAY (identical grid/mesh, zone K == matrix
    # -> NO feature) so the feature-vs-baseline delta isolates ONLY the coarse-sand contrast.
    "clay_baseline": dict(soil=CLAY, feature=CLAY, **STORM),
}

N_STORM_FRAMES = 20
N_REC_FRAMES = 20
SUBSTEPS = 5


def configure_static(r, soil, feature):
    """Grid, soil + embedded feature, phases, CONVERGENT V slopes/Manning, BCs, ANALYTIC-Jac solver."""
    r.FileVersion = 4
    r.Process.Topology.P = 1
    r.Process.Topology.Q = 1
    r.Process.Topology.R = 1

    r.ComputationalGrid.Lower.X = 0.0
    r.ComputationalGrid.Lower.Y = 0.0
    r.ComputationalGrid.Lower.Z = 0.0
    r.ComputationalGrid.DX = DX
    r.ComputationalGrid.DY = DY
    r.ComputationalGrid.DZ = DZ
    r.ComputationalGrid.NX = NX
    r.ComputationalGrid.NY = NY
    r.ComputationalGrid.NZ = NZ

    # geoms: full domain (matrix) + left/right half-planes (the V cross-slopes) + the feature shaft Box
    r.GeomInput.Names = "domain_input left_input right_input feature_input"
    r.GeomInput.domain_input.InputType = "Box"
    r.GeomInput.domain_input.GeomName = "domain"
    r.Geom.domain.Lower.X = 0.0
    r.Geom.domain.Lower.Y = 0.0
    r.Geom.domain.Lower.Z = 0.0
    r.Geom.domain.Upper.X = L
    r.Geom.domain.Upper.Y = W
    r.Geom.domain.Upper.Z = H
    r.Geom.domain.Patches = "x_lower x_upper y_lower y_upper z_lower z_upper"

    # left/right half-planes about the channel line XC (for the split cross-slope; tilted_v idiom)
    r.GeomInput.left_input.InputType = "Box"
    r.GeomInput.left_input.GeomName = "left"
    r.Geom.left.Lower.X = 0.0
    r.Geom.left.Upper.X = XC
    r.Geom.left.Lower.Y = 0.0
    r.Geom.left.Upper.Y = W
    r.Geom.left.Lower.Z = 0.0
    r.Geom.left.Upper.Z = H
    r.GeomInput.right_input.InputType = "Box"
    r.GeomInput.right_input.GeomName = "right"
    r.Geom.right.Lower.X = XC
    r.Geom.right.Upper.X = L
    r.Geom.right.Lower.Y = 0.0
    r.Geom.right.Upper.Y = W
    r.Geom.right.Lower.Z = 0.0
    r.Geom.right.Upper.Z = H

    r.GeomInput.feature_input.InputType = "Box"
    r.GeomInput.feature_input.GeomName = "feature"
    r.Geom.feature.Lower.X = FX0
    r.Geom.feature.Lower.Y = FY0
    r.Geom.feature.Lower.Z = FZ0
    r.Geom.feature.Upper.X = FX1
    r.Geom.feature.Upper.Y = FY1
    r.Geom.feature.Upper.Z = FZ1

    # permeability: matrix on "domain", overridden by "feature" (order matters -> feature last)
    r.Geom.Perm.Names = "domain feature"
    r.Geom.domain.Perm.Type = "Constant"
    r.Geom.domain.Perm.Value = soil["Ks"]      # rho=mu=g=1 -> K == Perm
    r.Geom.feature.Perm.Type = "Constant"
    r.Geom.feature.Perm.Value = feature["Ks"]
    r.Perm.TensorType = "TensorByGeom"
    r.Geom.Perm.TensorByGeom.Names = "domain"
    r.Geom.domain.Perm.TensorValX = 1.0
    r.Geom.domain.Perm.TensorValY = 1.0
    r.Geom.domain.Perm.TensorValZ = 1.0

    r.SpecificStorage.Type = "Constant"
    r.SpecificStorage.GeomNames = "domain"
    r.Geom.domain.SpecificStorage.Value = 1.0e-6

    r.Phase.Names = "water"
    r.Phase.water.Density.Type = "Constant"
    r.Phase.water.Density.Value = 1.0
    r.Phase.water.Viscosity.Type = "Constant"
    r.Phase.water.Viscosity.Value = 1.0
    r.Contaminants.Names = ""
    r.Geom.Retardation.GeomNames = ""
    r.Gravity = 1.0

    # porosity: matrix + feature
    r.Geom.Porosity.GeomNames = "domain feature"
    r.Geom.domain.Porosity.Type = "Constant"
    r.Geom.domain.Porosity.Value = soil["theta_s"]
    r.Geom.feature.Porosity.Type = "Constant"
    r.Geom.feature.Porosity.Value = feature["theta_s"]
    r.Domain.GeomName = "domain"

    # relative permeability + saturation: matrix + feature van-Genuchten
    r.Phase.RelPerm.Type = "VanGenuchten"
    r.Phase.RelPerm.GeomNames = "domain feature"
    r.Geom.domain.RelPerm.Alpha = soil["alpha"]
    r.Geom.domain.RelPerm.N = soil["n"]
    r.Geom.feature.RelPerm.Alpha = feature["alpha"]
    r.Geom.feature.RelPerm.N = feature["n"]
    r.Phase.Saturation.Type = "VanGenuchten"
    r.Phase.Saturation.GeomNames = "domain feature"
    r.Geom.domain.Saturation.Alpha = soil["alpha"]
    r.Geom.domain.Saturation.N = soil["n"]
    r.Geom.domain.Saturation.SRes = soil["theta_r"] / soil["theta_s"]
    r.Geom.domain.Saturation.SSat = 1.0
    r.Geom.feature.Saturation.Alpha = feature["alpha"]
    r.Geom.feature.Saturation.N = feature["n"]
    r.Geom.feature.Saturation.SRes = feature["theta_r"] / feature["theta_s"]
    r.Geom.feature.Saturation.SSat = 1.0

    r.Wells.Names = ""

    r.Cycle.Names = "constant"
    r.Cycle.constant.Names = "alltime"
    r.Cycle.constant.alltime.Length = 1
    r.Cycle.constant.Repeat = -1

    r.BCPressure.PatchNames = "x_lower x_upper y_lower y_upper z_lower z_upper"
    # no-flow on: both cross-slope side faces (x_lower/x_upper), the up-valley face (y_lower), base (z_lower)
    for p in ("x_lower", "x_upper", "y_lower", "z_lower"):
        r.Patch[p].BCPressure.Type = "FluxConst"
        r.Patch[p].BCPressure.Cycle = "constant"
        r.Patch[p].BCPressure.alltime.Value = 0.0
    # down-valley y=W outlet FACE: lateral-GW outlet as a constant-head (DirEquil) BC -> water table z=H_ext.
    # (feature_probe_3d put this on x_upper; here the V drains down-valley so it belongs on y_upper.)
    # PF_NOGW=1 -> no-flow wall = the OVERLAND-only control (overland = total_out(no-GW);
    # lateral_GW = total_out(full) - total_out(no-GW), the difference-of-runs separation).
    if os.environ.get("PF_NOGW", "").strip() == "1":
        r.Patch.y_upper.BCPressure.Type = "FluxConst"
        r.Patch.y_upper.BCPressure.Cycle = "constant"
        r.Patch.y_upper.BCPressure.alltime.Value = 0.0
    else:
        r.Patch.y_upper.BCPressure.Type = "DirEquilRefPatch"
        r.Patch.y_upper.BCPressure.Cycle = "constant"
        r.Patch.y_upper.BCPressure.RefGeom = "domain"
        r.Patch.y_upper.BCPressure.RefPatch = "z_lower"      # ref at the base (z=0)
        r.Patch.y_upper.BCPressure.alltime.Value = H_EXT     # psi at z=0 -> head = H_EXT everywhere on the face
    # top surface: OverlandFlow ponding store + convergent routing (rain value set per phase)
    r.Patch.z_upper.BCPressure.Type = "OverlandFlow"
    r.Patch.z_upper.BCPressure.Cycle = "constant"

    # CONVERGENT tilted-V topography (tilted_v idiom): both planes route overland toward the channel line,
    # then down-valley to the y=W outlet. x<XC -> +x slope; x>XC -> -x slope; everywhere -> +y slope.
    r.TopoSlopesX.Type = "Constant"
    r.TopoSlopesX.GeomNames = "left right"
    r.TopoSlopesX.Geom.left.Value = -SX              # x<XC: surface decreases in +x -> routes toward the channel
    r.TopoSlopesX.Geom.right.Value = SX              # x>XC: surface decreases in -x -> routes toward the channel
    r.TopoSlopesY.Type = "Constant"
    r.TopoSlopesY.GeomNames = "domain"
    r.TopoSlopesY.Geom.domain.Value = -SY            # routes toward +y (the outlet at y=W)
    r.Mannings.Type = "Constant"
    r.Mannings.GeomNames = "domain"
    r.Mannings.Geom.domain.Value = N_PF

    r.PhaseSources.water.Type = "Constant"
    r.PhaseSources.water.GeomNames = "domain"
    r.PhaseSources.water.Geom.domain.Value = 0.0
    r.KnownSolution = "NoKnownSolution"

    # robust nonlinear/overland solver block -- VERBATIM from feature_probe_3d, INCLUDING the ANALYTIC
    # Jacobian (UseJacobian=True default). feature_probe_3d W0b FINDING: with the finite-difference default
    # (UseJacobian=False) the CLAY+coarse-sand feature (~5838x contrast) STALLS -- KINSol line-search
    # non-convergence, residual frozen ~2.5e-8 just above the 1e-8 tol, storm dies at t~0.028d (~9%). The
    # analytic Jacobian makes clay+feature run to completion. (PF_JAC=0 restores the finite-diff default.)
    r.Solver = "Richards"
    r.Solver.MaxIter = 25000
    r.Solver.Nonlinear.MaxIter = 200
    # ResidualTol 1e-6 (was 1e-8): W0b/B3 FINDING -- the strict 1e-8 STALLS in the stiff convergent regime
    # (KINSOL_STEP_LT_STPTOL, residual plateaus ~1e-7 near-miss); 1e-6 completes the full storm, 0 failures,
    # 3x faster. 1e-6 is a standard, defensible nonlinear tol for overland-coupled Richards. (PF_TOL overrides.)
    r.Solver.Nonlinear.ResidualTol = float(os.environ.get("PF_TOL", "1e-6"))
    r.Solver.Nonlinear.EtaChoice = "EtaConstant"
    r.Solver.Nonlinear.EtaValue = 1e-3
    r.Solver.Nonlinear.UseJacobian = os.environ.get("PF_JAC", "1").strip() != "0"
    r.Solver.Nonlinear.DerivativeEpsilon = 1e-12
    r.Solver.Nonlinear.StepTol = 1e-16
    r.Solver.Nonlinear.Globalization = "LineSearch"
    r.Solver.Linear.KrylovDimension = 20
    r.Solver.Linear.MaxRestart = 2
    r.Solver.Linear.Preconditioner = "PFMG"
    r.Solver.PrintOverlandSum = True


def _set_timing(r, dt, dump, stop):
    r.TimingInfo.BaseUnit = dt
    r.TimingInfo.StartCount = 0
    r.TimingInfo.StartTime = 0.0
    r.TimingInfo.StopTime = stop
    r.TimingInfo.DumpInterval = dump
    r.TimeStep.Type = "Growth"
    r.TimeStep.InitialStep = dt
    r.TimeStep.GrowthFactor = 1.3
    r.TimeStep.MaxStep = dump
    r.TimeStep.MinStep = dt * 1e-3


def _final_press(out_dir, run_name):
    files = sorted(glob.glob(os.path.join(out_dir, f"{run_name}.out.press.*.pfb")),
                   key=lambda p: int(os.path.basename(p).split(".")[-2]))
    if not files:
        raise SystemExit(f"{run_name}: no pressure output -- the ParFlow run failed")
    return files[-1]


def _read_series(out_dir, run_name, dump, theta_s):
    """Read all (time, pressure(z,y,x), theta(z,y,x), overlandsum(y,x)) frames, sorted by step."""
    files = sorted(glob.glob(os.path.join(out_dir, f"{run_name}.out.press.*.pfb")),
                   key=lambda p: int(os.path.basename(p).split(".")[-2]))
    times, press, theta, osum = [], [], [], []
    for pf in files:
        i = int(os.path.basename(pf).split(".")[-2])
        P = np.asarray(read_pfb(pf))                                  # (NZ, NY, NX)
        S = np.asarray(read_pfb(os.path.join(out_dir, f"{run_name}.out.satur.{i:05d}.pfb")))
        times.append(i * dump)
        press.append(P.copy())
        theta.append(theta_s * S)
        of = os.path.join(out_dir, f"{run_name}.out.overlandsum.{i:05d}.pfb")
        osum.append(np.asarray(read_pfb(of)) if os.path.exists(of) else np.zeros((1, NY, NX)))
    return (np.array(times, float), np.array(press, float),
            np.array(theta, float), np.array(osum, float))


def run_scenario(key, cfg, out_root):
    soil = cfg["soil"]
    feature = cfg["feature"]
    theta_s = soil["theta_s"]
    rate, storm_dur, t_end = cfg["rate"], cfg["storm_dur"], cfg["t_end"]
    rec_dur = t_end - storm_dur

    nogw = os.environ.get("PF_NOGW", "").strip() == "1"
    gridsuf = f"_g{NX}x{NY}x{NZ}"
    tag = f"{key}{'_nogw' if nogw else ''}{gridsuf}"
    out_dir = os.path.join(out_root, tag)
    mkdir(out_dir)

    # ---- phase 1: storm (constant rain) -------------------------------------
    dump_s = storm_dur / N_STORM_FRAMES
    dt_s = dump_s / SUBSTEPS
    r = Run(f"{tag}_storm", __file__)
    configure_static(r, soil, feature)
    r.ICPressure.Type = "HydroStaticPatch"
    r.ICPressure.GeomNames = "domain"
    r.Geom.domain.ICPressure.RefGeom = "domain"
    r.Geom.domain.ICPressure.RefPatch = "z_lower"     # water table at z = Z_WT (psi = Z_WT - z)
    r.Geom.domain.ICPressure.Value = Z_WT
    r.Patch.z_upper.BCPressure.alltime.Value = -rate  # negative = into the domain
    _set_timing(r, dt_s, dump_s, storm_dur)
    r.run(working_directory=out_dir)
    t_s, p_s, th_s, os_s = _read_series(out_dir, f"{tag}_storm", dump_s, theta_s)
    storm_final = os.path.basename(_final_press(out_dir, f"{tag}_storm"))

    # ---- phase 2: recession (rain off, restart from storm's final pressure) --
    dump_r = rec_dur / N_REC_FRAMES
    dt_r = dump_r / SUBSTEPS
    r = Run(f"{tag}_rec", __file__)
    configure_static(r, soil, feature)
    r.ICPressure.Type = "PFBFile"
    r.ICPressure.GeomNames = "domain"
    r.Geom.domain.ICPressure.RefGeom = "domain"
    r.Geom.domain.ICPressure.RefPatch = "z_upper"
    r.Geom.domain.ICPressure.FileName = storm_final   # in out_dir (the run cwd); carries the pond
    r.Patch.z_upper.BCPressure.alltime.Value = 0.0    # recession: no rain
    _set_timing(r, dt_r, dump_r, rec_dur)
    r.run(working_directory=out_dir)
    t_r, p_r, th_r, os_r = _read_series(out_dir, f"{tag}_rec", dump_r, theta_s)

    # ---- concatenate (drop phase-2 t=0, the shared boundary frame) ----------
    times = np.concatenate([t_s, storm_dur + t_r[1:]])
    press = np.concatenate([p_s, p_r[1:]], axis=0)
    theta = np.concatenate([th_s, th_r[1:]], axis=0)
    osum = np.concatenate([os_s, os_r[1:]], axis=0)

    xc = (np.arange(NX) + 0.5) * DX
    yc = (np.arange(NY) + 0.5) * DY
    zc = (np.arange(NZ) + 0.5) * DZ
    summary = os.path.join(SUMMARY_DIR, f"coupled_tiltedv_{tag}.npz")
    np.savez(summary, x=xc, y=yc, z=zc, times=times, press=press, theta=theta,
             overlandsum=osum, porosity=theta_s, dx=DX, dy=DY, dz=DZ, L=L, W=W, H=H,
             slope_x=SX, slope_y=SY, xc=XC, n_man=N_SI, z_wt=Z_WT, h_ext=H_EXT, Ks=soil["Ks"],
             feat_Ks=feature["Ks"], feat_box=np.array([FX0, FX1, FY0, FY1, FZ0, FZ1]),
             rate=rate, storm_dur=storm_dur, t_end=t_end)

    # ---- physical-sanity readout (global partition; the make-or-break) ----
    # ParFlow's mass-consistent OverlandFlow surface store is max(psi_top, 0) (B4 / README S5c).
    cell_vol = DX * DY * DZ
    cell_area = DX * DY
    p_top = press[:, -1, :, :]                          # (t, NY, NX) top-cell pressure
    d_map = np.maximum(p_top, 0.0)                      # surface ponding depth d(x,y)
    pond = d_map.sum(axis=(1, 2)) * cell_area           # surface store volume [m^3]
    W_soil = theta.sum(axis=(1, 2, 3)) * cell_vol       # subsurface stored water [m^3]
    top_area = (NX * DX) * (NY * DY)                     # L*W m^2
    cum_rain = rate * top_area * np.minimum(times, storm_dur)
    total_out = cum_rain - (W_soil - W_soil[0]) - (pond - pond[0])
    ov_cum = osum.reshape(osum.shape[0], -1).sum(axis=1)
    ov_cum = ov_cum - ov_cum[0]

    i_se = int(np.argmin(np.abs(times - storm_dur)))
    print(f"  {tag}: {times.size} frames  soil Ks={soil['Ks']} feat Ks={feature['Ks']}  "
          f"rate={rate} storm={storm_dur}d t_end={t_end}d"
          f"{'  [NO-GW CONTROL: total outflow = OVERLAND only]' if nogw else ''}")
    print(f"     peak ponding d   = {1000*d_map.max():.2f} mm "
          f"(at t={times[d_map.reshape(times.size,-1).max(axis=1).argmax()]:.3f}d); "
          f"d at storm-end max = {1000*d_map[i_se].max():.2f} mm; d final max = {1000*d_map[-1].max():.2f} mm")
    # CROSS-slope ponding profile (averaged along y) at storm end -- should PEAK at the channel line x=XC
    prof_x = d_map[i_se].mean(axis=0)
    print(f"     storm-end d(x) profile [mm], x=0..L (should PEAK at channel x=XC={XC:.2f}): "
          f"{np.array2string(1000*prof_x, precision=2, max_line_width=200)}")
    # down-valley ponding profile (averaged across x) at storm end -- should rise toward the y=W outlet
    prof_y = d_map[i_se].mean(axis=1)
    print(f"     storm-end d(y) profile [mm], y=0..W (should rise toward outlet y=W): "
          f"{np.array2string(1000*prof_y, precision=2, max_line_width=200)}")
    print(f"     soil dW          = {W_soil[-1]-W_soil[0]:+.4f} m^3   pond final = {pond[-1]:.4f} m^3")
    print(f"     cum_rain         = {cum_rain[-1]:.4f} m^3")
    print(f"     total outflow    = {total_out[-1]:.4f} m^3  "
          f"({'OVERLAND only (no-GW control)' if nogw else 'overland + lateral GW, by global balance'})")
    print(f"     infiltration     = {W_soil[-1]-W_soil[0]:+.4f} m^3 (soil dW); "
          f"runoff+GW = {total_out[-1]:.4f} m^3; "
          f"partition runoff-frac(total_out/cum_rain) = "
          f"{(total_out[-1]/cum_rain[-1] if cum_rain[-1] > 0 else float('nan')):.3f}")
    print(f"     [PrintOverlandSum = {ov_cum[-1]:.4f} m^3 -- UNRELIABLE here; use the no-GW-control difference]")
    print(f"     -> WROTE {os.path.basename(summary)}", flush=True)


SUMMARY_DIR = get_absolute_path("summaries")
mkdir(SUMMARY_DIR)
RUN_ROOT = get_absolute_path("runs")
mkdir(RUN_ROOT)

_only = os.environ.get("PF_SCENARIOS", "").strip()
_keys = [k.strip() for k in _only.split(",") if k.strip()] if _only else ["clay_feature"]
print(f"=== ParFlow W0b feature-probe CONVERGENT tilted-V ({len(_keys)} scenario(s): {', '.join(_keys)}) "
      f"grid {NX}x{NY}x{NZ}  DX={DX:.4f} DY={DY:.4f} DZ={DZ:.4f}  domain {L}x{W}x{H} m  "
      f"channel x=XC={XC:.2f}  SX={SX} SY={SY}  "
      f"feature {FEAT_W}x{FEAT_W} m x=[{FX0:.3f},{FX1:.3f}] y=[{FY0:.3f},{FY1:.3f}] z=[{FZ0:.3f},{FZ1:.3f}] "
      f"(cells across feature ~{FEAT_W/DX:.2f}) ===")
for _key in _keys:
    if _key not in SCENARIOS:
        raise SystemExit(f"unknown scenario {_key!r}; choose from {list(SCENARIOS)}")
    run_scenario(_key, SCENARIOS[_key], RUN_ROOT)
print("DONE")
