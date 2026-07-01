#!/usr/bin/env python3
"""ParFlow feature-probe case W0b -- B5 hillslope + an embedded high-K coarse-sand feature shaft.

Feasibility probe (W0b): can ParFlow STABLY resolve a 0.15 m coarse-sand drainage feature embedded
in a clay matrix (~5838x conductivity contrast) on a refined 3-D coupled Richards+overland hillslope,
and does the runoff/infiltration partition converge with grid refinement? The in-house solver STALLS
on this contrast; ParFlow models specific storage, so it may be more robust. This is the FIRST real
ParFlow run WITH the feature -- FEASIBILITY, not an exact match to the in-house setup (that is later).

It REUSES the validated B5 deck (``coupled_hillslope_3d.py``) verbatim -- same 5 x 1 x 1 m domain, same
BCs (OverlandFlow top + lateral-GW DirEquil head face + no-flow base/sides), same partition readout
(no-GW-control difference of runs) -- and changes ONLY:
  * base soil -> CLAY (dict below); a new coarse-sand FEATURE soil (Ks=864 -> the real ~5838x contrast);
  * grid REFINED to the coarsest W0b rung (DX=DY~0.075 -> ~2 cells across the 0.15 m feature);
  * a FEATURE Box zone: a vertical shaft 0.15 x 0.15 m in (x,y), centred in the domain, spanning the
    surface down ~1.4 m (z from H-1.4 to H, i.e. the full 1 m column here since H=1), wired into all
    four property lists (Perm, RelPerm, Saturation, Porosity) with the coarse-sand values.

See ``coupled_hillslope_3d.py`` for the full B5 formulation + documented ParFlow<->in-house deltas.

Run (inside the ParFlow Docker container, from a copy of this file in the mounted dir):
    docker run --rm -v $HOME/parflow-runs/feature_probe_3d:/data \
        parflow/parflow:latest feature_probe_3d.py 1 1 1

  Restrict to one scenario (default is the single clay_feature scenario):
    docker run --rm -e PF_SCENARIOS=clay_feature \
        -v $HOME/parflow-runs/feature_probe_3d:/data \
        parflow/parflow:latest feature_probe_3d.py 1 1 1

  Grid rung via env (coarsest default NX=67 NY=13 NZ=16); loam fallback to isolate contrast-vs-wiring:
    docker run --rm -e PF_SCENARIOS=loam_feature ...   (base=loam, Ks=0.25, same feature)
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

# --- domain = B5 (matched to run_coupling_3d_sanity.py); grid REFINED for the feature ---------
L, W, H = 5.0, 1.0, 1.0
# Coarsest W0b rung: aim ~2 cells across the 0.15 m feature -> DX=DY ~= 0.075 m.
# NX=67 -> DX=0.0746 (~2.01 cells across 0.15); NY=13 -> DY=0.0769 (~1.95 across); NZ=16 -> DZ=0.0625.
NX = int(os.environ.get("PF_NX", "67"))
NY = int(os.environ.get("PF_NY", "13"))
NZ = int(os.environ.get("PF_NZ", "16"))      # env-configurable for the mesh-convergence study
DX, DY, DZ = L / NX, W / NY, H / NZ
S0 = 0.05                                     # bed slope toward the x=L downslope outlet
Z_WT = 0.35                                   # antecedent hydrostatic water table elevation (m)
H_EXT = 0.20                                  # downslope external head the lateral GHB drains toward (m)
N_SI = 0.05
N_PF = N_SI / 86400.0                          # SI Manning (s) -> ParFlow day-units (~5.79e-7)

# --- feature geometry: a vertical shaft 0.15 x 0.15 m in (x,y), centred in the domain -------
FEAT_W = 0.15                                  # feature footprint (square) [m]
FEAT_DEPTH = 1.4                               # shaft depth from the surface [m] (clamped to H below)
FX0, FX1 = L / 2 - FEAT_W / 2, L / 2 + FEAT_W / 2   # x in [2.425, 2.575]
FY0, FY1 = W / 2 - FEAT_W / 2, W / 2 + FEAT_W / 2   # y in [0.425, 0.575]
FZ0, FZ1 = max(H - FEAT_DEPTH, 0.0), H              # z in [0, 1] (H=1 < 1.4 -> full-column shaft)

# --- soils (SI m/day) --------------------------------------------------------
# base matrix = CLAY (van Genuchten; Ks intentionally low -> the ~5838x contrast to the feature)
CLAY = dict(theta_r=0.098, theta_s=0.459, alpha=1.50, n=1.25, Ks=0.148)
# embedded FEATURE = COARSE SAND (deck's SAND shape, Ks bumped to 864 -> the real ~5838x contrast)
FEATURE = dict(theta_r=0.045, theta_s=0.43, alpha=14.5, n=2.68, Ks=864.0)
# loam fallback base (to isolate whether a failure is the CONTRAST vs a wiring bug)
LOAM = dict(theta_r=0.078, theta_s=0.43, alpha=3.6, n=1.56, Ks=0.25)

# Same persistent storm as B5; the matrix texture + the embedded feature are what change.
STORM = dict(rate=0.50, storm_dur=0.30, t_end=0.50)
SCENARIOS = {
    "clay_feature": dict(soil=CLAY, feature=FEATURE, **STORM),   # W0b make-or-break: clay + coarse-sand shaft
    "loam_feature": dict(soil=LOAM, feature=FEATURE, **STORM),   # fallback: isolate contrast vs wiring bug
}

N_STORM_FRAMES = 20    # output frames over the storm phase
N_REC_FRAMES = 20      # output frames over the recession phase
SUBSTEPS = 5           # internal Growth substeps per dump (dump = SUBSTEPS * initial dt)


def configure_static(r, soil, feature):
    """Grid, soil + embedded feature, phases, slope/Manning, BCs (= B5), solver."""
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

    # geoms: full domain (matrix) + an embedded feature Box (the coarse-sand shaft)
    r.GeomInput.Names = "domain_input feature_input"
    r.GeomInput.domain_input.InputType = "Box"
    r.GeomInput.domain_input.GeomName = "domain"
    r.Geom.domain.Lower.X = 0.0
    r.Geom.domain.Lower.Y = 0.0
    r.Geom.domain.Lower.Z = 0.0
    r.Geom.domain.Upper.X = L
    r.Geom.domain.Upper.Y = W
    r.Geom.domain.Upper.Z = H
    r.Geom.domain.Patches = "x_lower x_upper y_lower y_upper z_lower z_upper"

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

    # relative permeability: matrix + feature van-Genuchten
    r.Phase.RelPerm.Type = "VanGenuchten"
    r.Phase.RelPerm.GeomNames = "domain feature"
    r.Geom.domain.RelPerm.Alpha = soil["alpha"]
    r.Geom.domain.RelPerm.N = soil["n"]
    r.Geom.feature.RelPerm.Alpha = feature["alpha"]
    r.Geom.feature.RelPerm.N = feature["n"]
    # saturation: matrix + feature van-Genuchten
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

    # single always-on cycle; rain VALUE is set per phase (storm: -rate, recession: 0)
    r.Cycle.Names = "constant"
    r.Cycle.constant.Names = "alltime"
    r.Cycle.constant.alltime.Length = 1
    r.Cycle.constant.Repeat = -1

    r.BCPressure.PatchNames = "x_lower x_upper y_lower y_upper z_lower z_upper"
    # base + cross-slope sides + upslope x face: no-flow
    for p in ("x_lower", "y_lower", "y_upper", "z_lower"):
        r.Patch[p].BCPressure.Type = "FluxConst"
        r.Patch[p].BCPressure.Cycle = "constant"
        r.Patch[p].BCPressure.alltime.Value = 0.0
    # downslope x=L side FACE: lateral-GW outlet as a constant-head (DirEquil) BC -> water table z=H_ext.
    # NOTE: this is C -> inf (Dirichlet), NOT the in-house finite kr-weighted conductance (over-drain delta).
    # PF_NOGW=1 turns this face into a no-flow wall -> a CONTROL run whose total outflow is OVERLAND ONLY,
    # so lateral_GW = total_out(full) - total_out(no-GW) (difference-of-runs separation; the nonlinearity
    # of removing the toe drainage is a documented caveat, negligible when GW is small).
    if os.environ.get("PF_NOGW", "").strip() == "1":
        r.Patch.x_upper.BCPressure.Type = "FluxConst"
        r.Patch.x_upper.BCPressure.Cycle = "constant"
        r.Patch.x_upper.BCPressure.alltime.Value = 0.0
    else:
        r.Patch.x_upper.BCPressure.Type = "DirEquilRefPatch"
        r.Patch.x_upper.BCPressure.Cycle = "constant"
        r.Patch.x_upper.BCPressure.RefGeom = "domain"
        r.Patch.x_upper.BCPressure.RefPatch = "z_lower"      # ref at the base (z=0)
        r.Patch.x_upper.BCPressure.alltime.Value = H_EXT     # psi at z=0 -> head = H_EXT everywhere on the face
    # top surface: OverlandFlow ponding store + downslope routing (rain value set per phase)
    r.Patch.z_upper.BCPressure.Type = "OverlandFlow"
    r.Patch.z_upper.BCPressure.Cycle = "constant"

    # tilt: surface decreases in +x (TopoSlopesX < 0 routes overland toward +x, B3-verified)
    r.TopoSlopesX.Type = "Constant"
    r.TopoSlopesX.GeomNames = "domain"
    r.TopoSlopesX.Geom.domain.Value = -S0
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

    # robust nonlinear/overland solver block (= B4/B5 base).
    # W0b FINDING: with the B5 default UseJacobian=False (finite-difference Jacobian), the CLAY matrix +
    # coarse-sand feature (~5838x contrast) STALLS -- KINSol line-search non-convergence (return 7),
    # residual frozen at ~2.5e-8 just above the 1e-8 tol, storm dies at t~0.028d (~9% of the storm).
    # The finite-diff Jacobian is too imprecise across the sharp K-contrast at the clay<->feature faces.
    # Switching to the ANALYTIC Jacobian (UseJacobian=True) makes clay+feature run to completion (all
    # frames, 0 timestep failures). The B5 loam base (Ks=0.25) runs either way; only the clay contrast
    # needs it. (Env override PF_JAC=0 restores the finite-diff default for A/B comparison.)
    r.Solver = "Richards"
    r.Solver.MaxIter = 25000
    r.Solver.Nonlinear.MaxIter = 200
    r.Solver.Nonlinear.ResidualTol = 1e-8
    r.Solver.Nonlinear.EtaChoice = "EtaConstant"
    r.Solver.Nonlinear.EtaValue = 1e-3
    r.Solver.Nonlinear.UseJacobian = os.environ.get("PF_JAC", "1").strip() != "0"
    r.Solver.Nonlinear.DerivativeEpsilon = 1e-12
    r.Solver.Nonlinear.StepTol = 1e-16
    r.Solver.Nonlinear.Globalization = "LineSearch"
    r.Solver.Linear.KrylovDimension = 20
    r.Solver.Linear.MaxRestart = 2
    r.Solver.Linear.Preconditioner = "PFMG"
    # report the integrated overland outflow per step (separates overland from lateral GW in the partition)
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
    gridsuf = f"_g{NX}x{NY}x{NZ}"                    # grid rung -> separate outputs (mesh-convergence study)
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
    summary = os.path.join(SUMMARY_DIR, f"coupled_3d_{tag}.npz")
    np.savez(summary, x=xc, y=yc, z=zc, times=times, press=press, theta=theta,
             overlandsum=osum, porosity=theta_s, dx=DX, dy=DY, dz=DZ, L=L, W=W, H=H,
             slope=S0, n_man=N_SI, z_wt=Z_WT, h_ext=H_EXT, Ks=soil["Ks"],
             feat_Ks=feature["Ks"], feat_box=np.array([FX0, FX1, FY0, FY1, FZ0, FZ1]),
             rate=rate, storm_dur=storm_dur, t_end=t_end)

    # ---- physical-sanity readout (global partition; the step-1 make-or-break) ----
    # ParFlow's mass-consistent OverlandFlow surface store is max(psi_top, 0) (B4 / README S5c).
    cell_vol = DX * DY * DZ
    cell_area = DX * DY
    p_top = press[:, -1, :, :]                          # (t, NY, NX) top-cell pressure
    d_map = np.maximum(p_top, 0.0)                      # surface ponding depth d(x,y)
    pond = d_map.sum(axis=(1, 2)) * cell_area           # surface store volume [m^3]
    W_soil = theta.sum(axis=(1, 2, 3)) * cell_vol       # subsurface stored water [m^3]
    top_area = (NX * DX) * (NY * DY)                     # 5 m^2
    cum_rain = rate * top_area * np.minimum(times, storm_dur)
    # total outflow (overland + lateral GW) by global balance:
    total_out = cum_rain - (W_soil - W_soil[0]) - (pond - pond[0])
    # NOTE: PrintOverlandSum (osum) proved UNRELIABLE as an overland-VOLUME measure here -- on this
    # kinematic OverlandFlow BC it read ~0.03 m^3 against a true overland of ~0.48 m^3 (cross-checked
    # vs the Manning-equilibrium ponding depth AND the no-GW control). The VALIDATED overland/GW
    # separation is the difference of two runs: overland = total_out(PF_NOGW=1 control);
    # lateral_GW = total_out(full) - total_out(no-GW control). (osum is still dumped for the record.)
    ov_cum = osum.reshape(osum.shape[0], -1).sum(axis=1)
    ov_cum = ov_cum - ov_cum[0]

    i_se = int(np.argmin(np.abs(times - storm_dur)))
    # mass-balance: the global books should close (total_out is defined to, so report its monotonicity
    # + the overland/GW split as the physical readout instead)
    print(f"  {tag}: {times.size} frames  soil Ks={soil['Ks']} feat Ks={feature['Ks']}  "
          f"rate={rate} storm={storm_dur}d t_end={t_end}d"
          f"{'  [NO-GW CONTROL: total outflow = OVERLAND only]' if nogw else ''}")
    print(f"     peak ponding d   = {1000*d_map.max():.2f} mm "
          f"(at t={times[d_map.reshape(times.size,-1).max(axis=1).argmax()]:.3f}d); "
          f"d at storm-end max = {1000*d_map[i_se].max():.2f} mm; d final max = {1000*d_map[-1].max():.2f} mm")
    # downslope ponding profile (averaged across y) at storm end -- should rise toward the x=L outlet
    prof = d_map[i_se].mean(axis=0)
    print(f"     storm-end d(x) profile [mm], x=0..L: "
          f"{np.array2string(1000*prof, precision=1, max_line_width=200)}")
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
print(f"=== ParFlow W0b feature-probe 3-D hillslope ({len(_keys)} scenario(s): {', '.join(_keys)}) "
      f"grid {NX}x{NY}x{NZ}  DX={DX:.4f} DY={DY:.4f} DZ={DZ:.4f}  "
      f"feature {FEAT_W}x{FEAT_W} m x=[{FX0:.3f},{FX1:.3f}] y=[{FY0:.3f},{FY1:.3f}] z=[{FZ0:.3f},{FZ1:.3f}] ===")
for _key in _keys:
    if _key not in SCENARIOS:
        raise SystemExit(f"unknown scenario {_key!r}; choose from {list(SCENARIOS)}")
    run_scenario(_key, SCENARIOS[_key], RUN_ROOT)
print("DONE")
