#!/usr/bin/env python3
"""W4b-1f stage C (prereg 2026-10-03 §2.3; §7 deviation 6): the contour box -- one elevation function, two grids.

A plane z_s(x) = 1.0 - 0.02 x over a 3.0 x 2.0 x 1.0 m box (x across a straight trench, y along it), the trench at
x 1.25-1.50 for the whole y length, the surface sheet flow leaving over the x = 3 edge; every subsurface face no-flow.
Both twins carry S_x = -0.02 on every cell and S_y = 0 (the represented twin's sump column S_x = 0, a pit), so every
elementary loop of the terrain-following face jumps sums to zero on both. The initial condition is hydrostatic on a
FLAT water table at true elevation 0.35 m (datum: the base at x = 0), the true elevation of a cell being its layer
centre plus its column's base offset by ParFlow's face rule (`face_jump`).

This module holds the shared geometry (pure, tested) and the RESOLVED deck (48 x 10 x 16, DX 0.0625; the trench =
columns 20-23, full depth, the B' fill) as a pftools Run; the represented twin is `w4b_ladder.box("contour", ...)` on
the ParFlowHost. The resolved runs save every field at every dump (press, satur, velx/y/z) for A2's wall meter and the
C1 harness. `feature_trench_tiltedv.py` is untouched (deviation 6).
"""
import contextlib
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

SLOPE = 0.02                       # the plane's grade toward x = 3
L, W, H = 3.0, 2.0, 1.0
TRENCH_X = (1.25, 1.50)
Z_WT = 0.35                        # the flat water table's true elevation [m]
NZ, DZ = 16, 0.0625
DY = 0.2
RES = dict(nx=48, ny=10, dx=0.0625)                 # the resolved grid; the trench = columns 20-23
REP = dict(nx=12, ny=10, dx=0.25, sump_col=5)       # the represented grid; kernel 4-6, ring 3 and 7
LOAM = dict(theta_r=0.078, theta_s=0.43, alpha=3.6, n=1.56, Ks=0.25)
FILL = dict(theta_r=0.045, theta_s=0.43, alpha=14.5, n=2.68, Ks=864.0)
N_PF = 0.05 / 86400.0
SS = 1e-6
D_EFF = 0.6225                     # the trench column's surface (0.9725 m on the plane) minus the water table (§2.3)
BASE_UNIT = 1e-6


def face_jump(sa, sb, dl):
    """ParFlow's terrain-following zero-flux pressure jump: the elevation rise from a cell of slope sa to its neighbour of
    slope sb, dl apart = dl (sin a + sin b) / (cos a + cos b) (parflow_host.face_jump)."""
    ta, tb = np.arctan(float(sa)), np.arctan(float(sb))
    return float(dl) * (np.sin(ta) + np.sin(tb)) / (np.cos(ta) + np.cos(tb))


def trench_cols(nx, dx):
    xc = (np.arange(nx) + 0.5) * dx
    return [int(i) for i in np.flatnonzero((xc >= TRENCH_X[0] - 1e-12) & (xc <= TRENCH_X[1] + 1e-12))]


def slope_fields(nx, ny, pits=()):
    """(S_x, S_y) as (ny, nx): -SLOPE everywhere, S_y = 0; zero at the pit cells (j, i)."""
    sx = np.full((ny, nx), -SLOPE)
    sy = np.zeros((ny, nx))
    for (j, i) in pits:
        sx[j, i] = 0.0
        sy[j, i] = 0.0
    return sx, sy


def loop_sums(sx, sy, dx, dy):
    """Every elementary loop's sum of face jumps [m] (cells (j, i) -> (j, i+1) -> (j+1, i+1) -> (j+1, i) -> back):
    zero for an integrable field. Returns the (ny-1, nx-1) array."""
    ny, nx = sx.shape
    out = np.zeros((ny - 1, nx - 1))
    for j in range(ny - 1):
        for i in range(nx - 1):
            a = face_jump(sx[j, i], sx[j, i + 1], dx)
            b = face_jump(sy[j, i + 1], sy[j + 1, i + 1], dy)
            c = face_jump(sx[j + 1, i], sx[j + 1, i + 1], dx)
            d = face_jump(sy[j, i], sy[j + 1, i], dy)
            out[j, i] = a + b - c - d
    return out


def base_offsets(sx, dx):
    """E (ny, nx) [m]: each column's base elevation (its centre, under the face rule) relative to x = 0's base; the
    first column's centre on the plane (-SLOPE dx / 2 with its own slope), then the row's x-face jumps. S_y = 0, so
    rows are independent."""
    ny, nx = sx.shape
    E = np.zeros((ny, nx))
    for j in range(ny):
        E[j, 0] = 0.5 * face_jump(sx[j, 0], sx[j, 0], dx)
        for i in range(1, nx):
            E[j, i] = E[j, i - 1] + face_jump(sx[j, i - 1], sx[j, i], dx)
    return E


def layer_centres(nz=NZ, dz=DZ):
    return (np.arange(nz) + 0.5) * dz


def true_elevation(sx, dx, nz=NZ, dz=DZ):
    """(nz, ny, nx) true cell-centre elevations [m] = layer centre + the column's base offset."""
    E = base_offsets(sx, dx)
    return layer_centres(nz, dz)[:, None, None] + E[None]


def flat_wt_field(sx, dx, nz=NZ, dz=DZ, z_wt=Z_WT):
    """The hydrostatic pressure (nz, ny, nx) of a flat water table at true elevation z_wt: psi = z_wt - z_true."""
    return z_wt - true_elevation(sx, dx, nz, dz)


# ---- the resolved deck ---------------------------------------------------------------------------------------------
@contextlib.contextmanager
def _clean_argv(script):
    saved = sys.argv
    sys.argv = [script]
    try:
        yield
    finally:
        sys.argv = saved


def _rnd(x):
    return max(round(float(x) / BASE_UNIT) * BASE_UNIT, BASE_UNIT)


def _grid(grid):
    """W4b-1j: a grid dict(nx, dx, nz, dz); None = the archived resolved grid (RES, NZ, DZ)."""
    g = dict(nx=RES["nx"], dx=RES["dx"], nz=NZ, dz=DZ)
    if grid is not None:
        g.update({k: grid[k] for k in ("nx", "dx", "nz", "dz")})
    return g


def build_resolved_run(name, wd, *, feature, ic_pfb, stop, dump, rain, evap_pfb=None, substeps=5, grid=None, linear=None):
    """The resolved twin as a pftools Run: loam (+ the fill box, full depth, when `feature`), TFG with constant S_x =
    -0.02 / S_y = 0, Manning 0.05, Ss 1e-6, the IC from `ic_pfb`, every subsurface face FluxConst 0, the top
    OverlandFlow at `rain` [m/d, + down]; `evap_pfb` = an EvapTrans source field (C1-off's fill supply). The solver block
    is the B' references' (KINSol, analytic Jacobian, ResidualTol 1e-6, EtaConstant 1e-3, LineSearch, PFMG, Growth 1.3,
    first step dump / 5, max step = dump). Velocities printed at every dump. `grid` (W4b-1j): dict(nx, dx, nz, dz); None =
    the archived grid. `linear` (W4b-1j prereg §7 deviation 1): dict(krylov, restart[, pcmatrix]) -- the linear block only;
    None = the archived block."""
    from parflow import Run
    with _clean_argv(__file__):
        r = Run(name, __file__)
    gd = _grid(grid)
    nx, ny, dx, nz, dz = gd["nx"], RES["ny"], gd["dx"], gd["nz"], gd["dz"]
    r.FileVersion = 4
    r.Process.Topology.P, r.Process.Topology.Q, r.Process.Topology.R = 1, 1, 1
    r.ComputationalGrid.Lower.X = r.ComputationalGrid.Lower.Y = r.ComputationalGrid.Lower.Z = 0.0
    r.ComputationalGrid.DX, r.ComputationalGrid.DY, r.ComputationalGrid.DZ = dx, DY, dz
    r.ComputationalGrid.NX, r.ComputationalGrid.NY, r.ComputationalGrid.NZ = nx, ny, nz
    r.GeomInput.Names = "domain_input" + (" feature_input" if feature else "")
    r.GeomInput.domain_input.InputType = "Box"; r.GeomInput.domain_input.GeomName = "domain"
    r.Geom.domain.Lower.X = r.Geom.domain.Lower.Y = r.Geom.domain.Lower.Z = 0.0
    r.Geom.domain.Upper.X, r.Geom.domain.Upper.Y, r.Geom.domain.Upper.Z = L, W, H
    r.Geom.domain.Patches = "x_lower x_upper y_lower y_upper z_lower z_upper"
    geoms = "domain"
    if feature:
        r.GeomInput.feature_input.InputType = "Box"; r.GeomInput.feature_input.GeomName = "feature"
        r.Geom.feature.Lower.X, r.Geom.feature.Upper.X = TRENCH_X
        r.Geom.feature.Lower.Y, r.Geom.feature.Upper.Y = 0.0, W
        r.Geom.feature.Lower.Z, r.Geom.feature.Upper.Z = 0.0, H
        r.Geom.feature.Patches = "left right front back bottom top"
        geoms = "domain feature"
    r.Geom.Perm.Names = geoms
    r.Geom.domain.Perm.Type = "Constant"; r.Geom.domain.Perm.Value = LOAM["Ks"]
    r.Perm.TensorType = "TensorByGeom"; r.Geom.Perm.TensorByGeom.Names = "domain"
    r.Geom.domain.Perm.TensorValX = r.Geom.domain.Perm.TensorValY = r.Geom.domain.Perm.TensorValZ = 1.0
    r.SpecificStorage.Type = "Constant"; r.SpecificStorage.GeomNames = "domain"; r.Geom.domain.SpecificStorage.Value = SS
    r.Phase.Names = "water"
    r.Phase.water.Density.Type = "Constant"; r.Phase.water.Density.Value = 1.0
    r.Phase.water.Viscosity.Type = "Constant"; r.Phase.water.Viscosity.Value = 1.0
    r.Contaminants.Names = ""; r.Geom.Retardation.GeomNames = ""; r.Gravity = 1.0
    r.Geom.Porosity.GeomNames = geoms
    r.Geom.domain.Porosity.Type = "Constant"; r.Geom.domain.Porosity.Value = LOAM["theta_s"]
    r.Domain.GeomName = "domain"
    r.Phase.RelPerm.Type = "VanGenuchten"; r.Phase.RelPerm.GeomNames = geoms
    r.Phase.Saturation.Type = "VanGenuchten"; r.Phase.Saturation.GeomNames = geoms
    for g, s in (("domain", LOAM), ("feature", FILL)):
        if g == "feature" and not feature:
            continue
        if g == "feature":
            r.Geom.feature.Perm.Type = "Constant"; r.Geom.feature.Perm.Value = s["Ks"]
            r.Geom.feature.Porosity.Type = "Constant"; r.Geom.feature.Porosity.Value = s["theta_s"]
        r.Geom[g].RelPerm.Alpha, r.Geom[g].RelPerm.N = s["alpha"], s["n"]
        r.Geom[g].Saturation.Alpha, r.Geom[g].Saturation.N = s["alpha"], s["n"]
        r.Geom[g].Saturation.SRes = s["theta_r"] / s["theta_s"]; r.Geom[g].Saturation.SSat = 1.0
    r.Wells.Names = ""
    r.Cycle.Names = "constant"; r.Cycle.constant.Names = "alltime"; r.Cycle.constant.alltime.Length = 1; r.Cycle.constant.Repeat = -1
    r.BCPressure.PatchNames = "x_lower x_upper y_lower y_upper z_lower z_upper"
    for p in ("x_lower", "x_upper", "y_lower", "y_upper", "z_lower"):
        r.Patch[p].BCPressure.Type = "FluxConst"; r.Patch[p].BCPressure.Cycle = "constant"; r.Patch[p].BCPressure.alltime.Value = 0.0
    r.Patch.z_upper.BCPressure.Type = "OverlandFlow"; r.Patch.z_upper.BCPressure.Cycle = "constant"
    r.Patch.z_upper.BCPressure.alltime.Value = -float(rain)
    r.TopoSlopesX.Type = "Constant"; r.TopoSlopesX.GeomNames = "domain"; r.TopoSlopesX.Geom.domain.Value = -SLOPE
    r.TopoSlopesY.Type = "Constant"; r.TopoSlopesY.GeomNames = "domain"; r.TopoSlopesY.Geom.domain.Value = 0.0
    r.Mannings.Type = "Constant"; r.Mannings.GeomNames = "domain"; r.Mannings.Geom.domain.Value = N_PF
    r.PhaseSources.water.Type = "Constant"; r.PhaseSources.water.GeomNames = "domain"; r.PhaseSources.water.Geom.domain.Value = 0.0
    if evap_pfb is not None:
        r.Solver.EvapTransFile = True; r.Solver.EvapTrans.FileName = evap_pfb
        r.Solver.PrintEvapTransSum = True
    r.ICPressure.Type = "PFBFile"; r.ICPressure.GeomNames = "domain"
    r.Geom.domain.ICPressure.RefPatch = "z_upper"; r.Geom.domain.ICPressure.FileName = ic_pfb
    r.KnownSolution = "NoKnownSolution"
    r.TimingInfo.BaseUnit = BASE_UNIT; r.TimingInfo.StartCount = 0; r.TimingInfo.StartTime = 0.0
    r.TimingInfo.StopTime = _rnd(stop); r.TimingInfo.DumpInterval = _rnd(dump)
    r.TimeStep.Type = "Growth"; r.TimeStep.InitialStep = _rnd(dump / substeps); r.TimeStep.GrowthFactor = 1.3
    r.TimeStep.MaxStep = _rnd(dump); r.TimeStep.MinStep = _rnd(dump / substeps * 1e-3)
    r.Solver = "Richards"
    r.Solver.TerrainFollowingGrid = True
    r.Solver.MaxIter = 25000; r.Solver.MaxConvergenceFailures = 3
    r.Solver.Nonlinear.MaxIter = 200; r.Solver.Nonlinear.ResidualTol = 1e-6
    r.Solver.Nonlinear.EtaChoice = "EtaConstant"; r.Solver.Nonlinear.EtaValue = 1e-3
    r.Solver.Nonlinear.UseJacobian = True; r.Solver.Nonlinear.DerivativeEpsilon = 1e-12
    r.Solver.Nonlinear.StepTol = 1e-16; r.Solver.Nonlinear.Globalization = "LineSearch"
    r.Solver.Linear.KrylovDimension = 20; r.Solver.Linear.MaxRestart = 2; r.Solver.Linear.Preconditioner = "PFMG"
    if linear is not None:
        r.Solver.Linear.KrylovDimension = int(linear["krylov"]); r.Solver.Linear.MaxRestart = int(linear["restart"])
        if linear.get("pcmatrix"):
            r.Solver.Linear.Preconditioner.PCMatrixType = linear["pcmatrix"]
    r.Solver.PrintSubsurfData = True; r.Solver.PrintPressure = True; r.Solver.PrintSaturation = True
    r.Solver.PrintVelocities = True; r.Solver.PrintOverlandSum = True
    return r


def fill_supply_field(rate_m3_per_d, nx=RES["nx"], ny=RES["ny"], dx=RES["dx"], grid=None):
    """C1-off's EvapTrans source [1/d] (nz, ny, nx): `rate` [m^3/d] spread uniformly over the fill's TOP cells. `grid`
    (W4b-1j) overrides nx / dx and sets nz / dz."""
    nz, dz = NZ, DZ
    if grid is not None:
        gd = _grid(grid)
        nx, dx, nz, dz = gd["nx"], gd["dx"], gd["nz"], gd["dz"]
    cols = trench_cols(nx, dx)
    f = np.zeros((nz, ny, nx))
    vol = len(cols) * ny * dx * DY * dz
    f[nz - 1][:, cols] = rate_m3_per_d / vol
    return f


def run_resolved(wd, tag, feature, phases, log=print, grid=None, linear=None):
    """Run the resolved twin through `phases` = [(label, duration, dump, rain, supply m^3/d)] from the flat-water-table IC,
    each phase restarted from the previous phase's last pressure (no splice). Returns the phase run names and timings.
    `grid` (W4b-1j): dict(nx, dx, nz, dz); None = the archived grid. `linear`: the linear block (build_resolved_run)."""
    import pf_logs
    from parflow.tools.io import write_pfb
    os.makedirs(wd, exist_ok=True)
    gd = _grid(grid)
    sx, _sy = slope_fields(gd["nx"], RES["ny"])
    ic = flat_wt_field(sx, gd["dx"], gd["nz"], gd["dz"])
    write_pfb(os.path.join(wd, "ic_flat.pfb"), ic, dx=gd["dx"], dy=DY, dz=gd["dz"])
    ic_name, names, walls = "ic_flat.pfb", [], []
    for label, dur, dump, rain, supply in phases:
        name = f"{tag}_{label}"
        ev = None
        if supply:
            ev = f"{name}_src.pfb"
            write_pfb(os.path.join(wd, ev), fill_supply_field(supply, grid=grid), dx=gd["dx"], dy=DY, dz=gd["dz"])
        r = build_resolved_run(name, wd, feature=feature, ic_pfb=ic_name, stop=dur, dump=dump, rain=rain, evap_pfb=ev, grid=grid, linear=linear)
        t0 = time.perf_counter()
        with _clean_argv(__file__):
            r.run(working_directory=wd)
        walls.append(time.perf_counter() - t0)
        log_path = os.path.join(wd, f"{name}.out.log")
        if not pf_logs.phase_complete(log_path, dur):
            raise RuntimeError(f"{name}: the phase did not complete (see {log_path})")
        n = int(round(dur / dump))
        ic_name = f"{name}.out.press.{n:05d}.pfb"
        names.append(dict(name=name, label=label, duration=dur, dump=dump, rain=rain, supply=supply, frames=n + 1, evap=ev))
        log(f"    resolved {name}: {walls[-1]:.0f} s")
    return names, walls
