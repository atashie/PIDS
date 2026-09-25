"""ParFlow host adapter (W4a pre-registration 2026-09-25 §3): the W3 host contract on native ParFlow.

The construction is the G0 quarter-acre (tilted-V, A3 skin, closed faces, kinematic `OverlandFlow`) as a
function of a HostConfig; `ParFlowHost.run_chunk` runs ONE ParFlow chunk restarted from the previous chunk's
final pressure with the carried step. The contract's per-cell top flux (+ into the surface) is split into its
uniform part (the rain), applied as the constant `OverlandFlow` BC that populates ParFlow's `overlandsum` edge
meter, and its per-cell deviation (sump drain, spill), applied as an `EvapTransFile` sink/source in the TOP cell
(W4a prereg deviation 1: under `OverlandFlowPFB` ParFlow writes `overlandsum` but never fills it; the top cell's
positive pressure IS the pond, so a top-cell sink drains it -- verified on the 4 x 4 toy 2026-09-25). The
per-column subsurface source goes into the same EvapTrans field over the registered layer band (plan §3.5
rev. 3.1). ParFlow applies EvapTrans rates per TRUE (dz-scaled) cell volume but its `evaptranssum` output is
scaled by the nominal DZ (62.5x here): the ledger books the requested volumes and keeps that file as a raw
diagnostic only. Sumps are
zero-slope cells (a kinematic pit releases nothing; W3 keys record §3), optionally lined with an FBz
multiplier below the top cell. Every attempt of every chunk is its own ParFlow run name (no splice; review
G0-2); a chunk is complete only when its step table reaches the chunk length AND its final nonlinear solve
succeeded (`pf_logs.phase_complete`, Codex G0-S2-05); the retry ladder is the registered one.

`parflow` (pftools) is imported lazily so the pure parts (fields, bands, ledger) are testable anywhere.
"""
import contextlib
import json
import os
import shutil
import sys
import time
from dataclasses import dataclass, field

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_CASES = os.path.normpath(os.path.join(_HERE, "..", "..", "..", "parflow", "cases"))
if _CASES not in sys.path:
    sys.path.insert(0, _CASES)
import pf_logs                                    # noqa: E402  (the run's own proof of progress)
import g0_profiles                                # noqa: E402

BASE = 1e-6                    # TimingInfo.BaseUnit [d]: every time value is a multiple (W3 keys record)
N_PF = 0.05 / 86400.0          # Manning 0.05 s m^-1/3 in ParFlow's day units (the G0 deck's N_PF)
SOILS = {
    "loam": dict(theta_r=0.078, theta_s=0.43, alpha=3.6, n=1.56, Ks=0.25),
    "clay": dict(theta_r=0.098, theta_s=0.459, alpha=1.50, n=1.25, Ks=0.148),
    "sand": dict(theta_r=0.045, theta_s=0.43, alpha=14.5, n=2.68, Ks=7.128),
}
# the registered per-chunk retry ladder (W4a prereg §2): each rung = settings overriding attempt 1
LADDER = (dict(), dict(dt_div=4.0), dict(tol=1e-5), dict(maxfail=9))
LADDER_NAMES = ("carried step", "step/4", "tol 1e-5", "mf9")


@contextlib.contextmanager
def _clean_argv(script):
    """pftools' Run parses sys.argv (its own -p/-q/--working-directory options) and exits on anything else:
    under pytest or a driver with its own arguments it must see a bare command line."""
    saved = sys.argv
    sys.argv = [script]
    try:
        yield
    finally:
        sys.argv = saved


def rnd(x):
    """Round a time value to the base unit (never below it)."""
    return max(round(float(x) / BASE) * BASE, BASE)


@dataclass
class HostConfig:
    soil: str = "loam"
    nx: int = 26
    ny: int = 40
    nz: int = 24
    L: float = 26.0
    W: float = 40.0
    H: float = 3.0
    rung: str = "A3"
    sx: float = 0.05           # cross-slope toward the channel line (x < XC routes +x, x > XC routes -x)
    sy: float = 0.02           # down-valley slope, routes +y toward the y = W edge
    n_man: float = N_PF        # ParFlow day units
    tol: float = 1e-6
    precond: str = "PFMG"
    maxfail: int = 3
    procs: tuple = (1, 1)
    sump_cells: tuple = ()     # ((j, i), ...): zero-slope pits
    sump_manning: float = 1.0 / 86400.0   # plan §3.4: high roughness on sump cells (1.0 s m^-1/3)
    liner: bool = True         # FBz 1e-6 in cell k = nz-2 of the sump columns (blocks the face below the top cell)
    liner_mult: float = 1e-6
    band_depth: tuple = (0.0, 0.5)   # subsurface sources are spread over layers whose centres lie in this depth range
    thick: list = field(default_factory=list)   # layer thicknesses top -> bottom (filled from the rung)

    def __post_init__(self):
        if not self.thick:
            self.thick = g0_profiles.dz_profile(**g0_profiles.G0_RUNGS[self.rung])
        assert len(self.thick) == self.nz and abs(sum(self.thick) - self.H) < 1e-9

    @property
    def dx(self):
        return self.L / self.nx

    @property
    def dy(self):
        return self.W / self.ny

    @property
    def area(self):
        return self.dx * self.dy

    @property
    def xc(self):
        return self.L / 2.0

    def thick_k(self):
        """Layer thickness by ParFlow layer index k (0 = bottom)."""
        return np.array(self.thick[::-1], float)

    def centre_depth_k(self):
        """Depth below the surface of each layer centre, by k."""
        top_down = np.array(self.thick, float)
        centres = np.cumsum(top_down) - 0.5 * top_down            # top -> bottom
        return centres[::-1]

    def band_layers(self, z0=None, z1=None):
        """ParFlow layer indices whose centres lie in [z0, z1] below the surface (the source band)."""
        z0 = self.band_depth[0] if z0 is None else z0
        z1 = self.band_depth[1] if z1 is None else z1
        d = self.centre_depth_k()
        ks = np.flatnonzero((d >= z0 - 1e-12) & (d <= z1 + 1e-12))
        if ks.size == 0:
            ks = np.array([self.nz - 1])
        return ks

    # ---- 2-D / 3-D fields ----
    def slope_fields(self):
        """(slope_x, slope_y) as (1, ny, nx): the tilted-V, zero at the sump cells (kinematic pits)."""
        xcent = (np.arange(self.nx) + 0.5) * self.dx
        sx = np.where(xcent < self.xc, -self.sx, self.sx)[None, :].repeat(self.ny, axis=0)
        sy = np.full((self.ny, self.nx), -self.sy)
        for (j, i) in self.sump_cells:
            sx[j, i] = 0.0; sy[j, i] = 0.0
        return sx[None], sy[None]

    def manning_field(self):
        m = np.full((1, self.ny, self.nx), self.n_man)
        for (j, i) in self.sump_cells:
            m[0, j, i] = self.sump_manning
        return m

    def fbz_field(self):
        """FBz multiplier (nz, ny, nx): 1 everywhere, liner_mult in cell nz-2 of the sump columns (scales the
        face between the top cell and the one below it; W3 keys record). None without sumps or liner."""
        if not self.sump_cells or not self.liner:
            return None
        f = np.ones((self.nz, self.ny, self.nx))
        for (j, i) in self.sump_cells:
            f[self.nz - 2, j, i] = self.liner_mult
        return f


def split_top_flux(top_flux):
    """(base, deviation): the uniform part of a top-flux field (its most common value, the rain) and the per-cell
    remainder (drain, spill), so base goes to the constant `OverlandFlow` BC and the remainder to the top cell."""
    t = np.asarray(top_flux, float)
    vals, counts = np.unique(t, return_counts=True)
    base = float(vals[np.argmax(counts)])
    return base, t - base


def surface_deviation_field(cfg, deviation):
    """EvapTrans field (nz, ny, nx) [1/d] putting a surface flux deviation [m/d, + into the surface] into the top
    cell: rate = deviation / top-cell thickness (ParFlow applies it per true cell volume)."""
    f = np.zeros((cfg.nz, cfg.ny, cfg.nx))
    f[-1] = np.asarray(deviation, float) / cfg.thick_k()[-1]
    return f


def source_field(cfg, sub_source, layers=None):
    """EvapTransFile field (nz, ny, nx) [1/d] from a per-column volume rate [m^3/d]: one uniform volumetric
    rate over the band (thickness-weighted = uniform), zero elsewhere."""
    layers = cfg.band_layers() if layers is None else np.asarray(layers)
    tk = cfg.thick_k()
    band_thick = float(tk[layers].sum())
    f = np.zeros((cfg.nz, cfg.ny, cfg.nx))
    rate = np.asarray(sub_source, float) / (cfg.area * band_thick)      # 1/d, same in every band layer
    for k in layers:
        f[k] = rate
    return f


def storage_of(cfg, satur):
    """Soil water [m^3] from a saturation field (nz, ny, nx)."""
    por = SOILS[cfg.soil]["theta_s"]
    return float((por * satur * cfg.thick_k()[:, None, None]).sum() * cfg.area)


def pond_of(press):
    """Pond depth (ny, nx) [m] = max(top-layer pressure, 0) (ParFlow's mass-consistent surface store)."""
    return np.maximum(np.asarray(press)[-1], 0.0)


def ledger_row(net_top_in, source_in, dS, dPond, overland_out):
    """net_top_in + source_in - dS - dPond - overland_out = resid  (all m^3)."""
    resid = net_top_in + source_in - dS - dPond - overland_out
    return dict(net_top_in=float(net_top_in), source_in=float(source_in), dS=float(dS), dPond=float(dPond),
                overland_out=float(overland_out), resid=float(resid))


def ladder_settings(attempt, dt0, tol, maxfail):
    """(dt0, tol, maxfail) for ladder attempt `attempt` (0-based)."""
    s = LADDER[attempt]
    return rnd(dt0 / s.get("dt_div", 1.0)), s.get("tol", tol), s.get("maxfail", maxfail)


# ---- the ParFlow run -------------------------------------------------------------------------------

def build_host_run(name, cfg, work_dir, *, ic, stop, dump, dt0, max_step, top=("const", 0.0), evap_pfb=None,
                   tol=None, maxfail=None, slopes="const", manning="const", fbz_pfb=None, script=None):
    """The G0 deck's construction as a pftools Run: `ic` = ('const', psi) | ('pfb', filename in work_dir);
    `top` = ('const', rate [ParFlow sign]) | ('pfb', filename); `slopes`/`manning` = 'const' (geom constants,
    exactly the G0 deck) | 'pfb' (the cfg fields written to work_dir). Times are rounded to BASE."""
    from parflow import Run
    from parflow.tools.io import write_pfb
    with _clean_argv(script or __file__):
        r = Run(name, script or __file__)
    r.FileVersion = 4
    r.Process.Topology.P, r.Process.Topology.Q, r.Process.Topology.R = cfg.procs[0], cfg.procs[1], 1
    r.ComputationalGrid.Lower.X = r.ComputationalGrid.Lower.Y = r.ComputationalGrid.Lower.Z = 0.0
    r.ComputationalGrid.DX, r.ComputationalGrid.DY, r.ComputationalGrid.DZ = cfg.dx, cfg.dy, cfg.H / cfg.nz
    r.ComputationalGrid.NX, r.ComputationalGrid.NY, r.ComputationalGrid.NZ = cfg.nx, cfg.ny, cfg.nz
    r.Solver.Nonlinear.VariableDz = True
    r.dzScale.GeomNames = "domain"; r.dzScale.Type = "nzList"; r.dzScale.nzListNumber = cfg.nz
    for k, v in enumerate(g0_profiles.dz_scale_from_profile(cfg.thick, cfg.H, cfg.nz)):
        r.Cell[str(k)].dzScale.Value = v
    r.GeomInput.Names = "domain_input left_input right_input"
    r.GeomInput.domain_input.InputType = "Box"; r.GeomInput.domain_input.GeomName = "domain"
    r.Geom.domain.Lower.X = r.Geom.domain.Lower.Y = r.Geom.domain.Lower.Z = 0.0
    r.Geom.domain.Upper.X, r.Geom.domain.Upper.Y, r.Geom.domain.Upper.Z = cfg.L, cfg.W, cfg.H
    r.Geom.domain.Patches = "x_lower x_upper y_lower y_upper z_lower z_upper"
    for gname, x0, x1 in (("left", 0.0, cfg.xc), ("right", cfg.xc, cfg.L)):
        r.GeomInput[gname + "_input"].InputType = "Box"; r.GeomInput[gname + "_input"].GeomName = gname
        r.Geom[gname].Lower.X, r.Geom[gname].Upper.X = x0, x1
        r.Geom[gname].Lower.Y, r.Geom[gname].Upper.Y = 0.0, cfg.W
        r.Geom[gname].Lower.Z, r.Geom[gname].Upper.Z = 0.0, cfg.H
    soil = SOILS[cfg.soil]
    r.Geom.Perm.Names = "domain"; r.Geom.domain.Perm.Type = "Constant"; r.Geom.domain.Perm.Value = soil["Ks"]
    r.Perm.TensorType = "TensorByGeom"; r.Geom.Perm.TensorByGeom.Names = "domain"
    r.Geom.domain.Perm.TensorValX = r.Geom.domain.Perm.TensorValY = r.Geom.domain.Perm.TensorValZ = 1.0
    r.SpecificStorage.Type = "Constant"; r.SpecificStorage.GeomNames = "domain"; r.Geom.domain.SpecificStorage.Value = 1.0e-6
    r.Phase.Names = "water"
    r.Phase.water.Density.Type = "Constant"; r.Phase.water.Density.Value = 1.0
    r.Phase.water.Viscosity.Type = "Constant"; r.Phase.water.Viscosity.Value = 1.0
    r.Contaminants.Names = ""; r.Geom.Retardation.GeomNames = ""; r.Gravity = 1.0
    r.Geom.Porosity.GeomNames = "domain"; r.Geom.domain.Porosity.Type = "Constant"; r.Geom.domain.Porosity.Value = soil["theta_s"]
    r.Domain.GeomName = "domain"
    r.Phase.RelPerm.Type = "VanGenuchten"; r.Phase.RelPerm.GeomNames = "domain"
    r.Geom.domain.RelPerm.Alpha, r.Geom.domain.RelPerm.N = soil["alpha"], soil["n"]
    r.Phase.Saturation.Type = "VanGenuchten"; r.Phase.Saturation.GeomNames = "domain"
    r.Geom.domain.Saturation.Alpha, r.Geom.domain.Saturation.N = soil["alpha"], soil["n"]
    r.Geom.domain.Saturation.SRes = soil["theta_r"] / soil["theta_s"]; r.Geom.domain.Saturation.SSat = 1.0
    r.Wells.Names = ""
    r.Cycle.Names = "constant"; r.Cycle.constant.Names = "alltime"; r.Cycle.constant.alltime.Length = 1; r.Cycle.constant.Repeat = -1
    r.BCPressure.PatchNames = "x_lower x_upper y_lower y_upper z_lower z_upper"
    for p in ("x_lower", "x_upper", "y_lower", "y_upper", "z_lower"):      # every subsurface face closed (PF_NOGW)
        r.Patch[p].BCPressure.Type = "FluxConst"; r.Patch[p].BCPressure.Cycle = "constant"; r.Patch[p].BCPressure.alltime.Value = 0.0
    r.Patch.z_upper.BCPressure.Cycle = "constant"
    if top[0] == "const":
        r.Patch.z_upper.BCPressure.Type = "OverlandFlow"; r.Patch.z_upper.BCPressure.alltime.Value = float(top[1])
    else:
        r.Patch.z_upper.BCPressure.Type = "OverlandFlowPFB"; r.Patch.z_upper.BCPressure.alltime.FileName = top[1]
    if slopes == "const" and not cfg.sump_cells:
        r.TopoSlopesX.Type = "Constant"; r.TopoSlopesX.GeomNames = "left right"
        r.TopoSlopesX.Geom.left.Value = -cfg.sx; r.TopoSlopesX.Geom.right.Value = cfg.sx
        r.TopoSlopesY.Type = "Constant"; r.TopoSlopesY.GeomNames = "domain"; r.TopoSlopesY.Geom.domain.Value = -cfg.sy
    else:
        sx, sy = cfg.slope_fields()
        write_pfb(os.path.join(work_dir, "slope_x.pfb"), sx, dx=cfg.dx, dy=cfg.dy, dz=cfg.H / cfg.nz)
        write_pfb(os.path.join(work_dir, "slope_y.pfb"), sy, dx=cfg.dx, dy=cfg.dy, dz=cfg.H / cfg.nz)
        r.TopoSlopesX.Type = "PFBFile"; r.TopoSlopesX.GeomNames = "domain"; r.TopoSlopesX.FileName = "slope_x.pfb"
        r.TopoSlopesY.Type = "PFBFile"; r.TopoSlopesY.GeomNames = "domain"; r.TopoSlopesY.FileName = "slope_y.pfb"
    if manning == "const" and not cfg.sump_cells:
        r.Mannings.Type = "Constant"; r.Mannings.GeomNames = "domain"; r.Mannings.Geom.domain.Value = cfg.n_man
    else:
        write_pfb(os.path.join(work_dir, "manning.pfb"), cfg.manning_field(), dx=cfg.dx, dy=cfg.dy, dz=cfg.H / cfg.nz)
        r.Mannings.Type = "PFBFile"; r.Mannings.FileName = "manning.pfb"
    if fbz_pfb is not None:
        r.Solver.Nonlinear.FlowBarrierZ = True; r.FBz.Type = "PFBFile"; r.Geom.domain.FBz.FileName = fbz_pfb
    r.PhaseSources.water.Type = "Constant"; r.PhaseSources.water.GeomNames = "domain"; r.PhaseSources.water.Geom.domain.Value = 0.0
    if evap_pfb is not None:
        r.Solver.EvapTransFile = True; r.Solver.EvapTrans.FileName = evap_pfb
    r.ICPressure.GeomNames = "domain"; r.Geom.domain.ICPressure.RefGeom = "domain"
    if ic[0] == "const":
        r.ICPressure.Type = "Constant"; r.Geom.domain.ICPressure.Value = float(ic[1])
    else:
        r.ICPressure.Type = "PFBFile"; r.Geom.domain.ICPressure.RefPatch = "z_upper"; r.Geom.domain.ICPressure.FileName = ic[1]
    r.KnownSolution = "NoKnownSolution"
    dt0, stop, dump, max_step = rnd(dt0), rnd(stop), rnd(dump), rnd(max_step)
    r.TimingInfo.BaseUnit = BASE; r.TimingInfo.StartCount = 0; r.TimingInfo.StartTime = 0.0
    r.TimingInfo.StopTime = stop; r.TimingInfo.DumpInterval = dump
    r.TimeStep.Type = "Growth"; r.TimeStep.InitialStep = dt0; r.TimeStep.GrowthFactor = 1.3
    r.TimeStep.MaxStep = max_step; r.TimeStep.MinStep = rnd(dt0 * 1e-3)
    r.Solver = "Richards"
    r.Solver.MaxIter = 25000
    r.Solver.MaxConvergenceFailures = int(cfg.maxfail if maxfail is None else maxfail)
    r.Solver.Nonlinear.MaxIter = 200
    r.Solver.Nonlinear.ResidualTol = float(cfg.tol if tol is None else tol)
    r.Solver.Nonlinear.EtaChoice = "EtaConstant"; r.Solver.Nonlinear.EtaValue = 1e-3
    r.Solver.Nonlinear.UseJacobian = True; r.Solver.Nonlinear.DerivativeEpsilon = 1e-12
    r.Solver.Nonlinear.StepTol = 1e-16; r.Solver.Nonlinear.Globalization = "LineSearch"
    r.Solver.Linear.KrylovDimension = 20; r.Solver.Linear.MaxRestart = 2; r.Solver.Linear.Preconditioner = cfg.precond
    r.Solver.PrintOverlandSum = True
    if evap_pfb is not None:
        r.Solver.PrintEvapTransSum = True
    return r


def read_frame(work_dir, name, i):
    """(press, satur, overlandsum, evaptranssum) of dump i; missing overlandsum/evaptranssum -> None."""
    from parflow.tools.io import read_pfb
    P = np.asarray(read_pfb(os.path.join(work_dir, f"{name}.out.press.{i:05d}.pfb")))
    S = np.asarray(read_pfb(os.path.join(work_dir, f"{name}.out.satur.{i:05d}.pfb")))
    of = os.path.join(work_dir, f"{name}.out.overlandsum.{i:05d}.pfb")
    ef = os.path.join(work_dir, f"{name}.out.evaptranssum.{i:05d}.pfb")
    O = np.asarray(read_pfb(of)) if os.path.exists(of) else None
    E = np.asarray(read_pfb(ef)) if os.path.exists(ef) else None
    return P, S, O, E


class ParFlowHost:
    """The W3 host contract on ParFlow (see the module docstring). One chunk = one ParFlow run."""

    def __init__(self, cfg, work_dir, psi_i=-150.0, dt0=None, keep=True):
        self.cfg = cfg
        self.nx, self.ny, self.dx, self.dy, self.area = cfg.nx, cfg.ny, cfg.dx, cfg.dy, cfg.area
        self.work_dir = work_dir
        os.makedirs(work_dir, exist_ok=True)
        self.psi_i = float(psi_i)
        self.sump = list(cfg.sump_cells)
        self.band = cfg.band_layers()
        self.pond = np.zeros((cfg.ny, cfg.nx))
        self.press = np.full((cfg.nz, cfg.ny, cfg.nx), self.psi_i)
        self.satur = None
        self.removed = np.zeros((cfg.ny, cfg.nx))
        self.inflow = np.zeros((cfg.ny, cfg.nx))
        self.runoff_out = 0.0
        self.subsurf_out = 0.0
        self.source_total = 0.0
        self.source_booked = 0.0            # what ParFlow's evaptranssum says arrived
        self.t = 0.0
        self.k = 0
        self.ic = ("const", self.psi_i)
        self.dt0 = dt0                      # None: first chunk uses dt/5 (the deck's SUBSTEPS rule)
        self.rows, self.attempts, self.dry_out, self.wall = [], [], 0, 0.0
        self.fbz = None
        f = cfg.fbz_field()
        if f is not None:
            from parflow.tools.io import write_pfb
            write_pfb(os.path.join(work_dir, "fbz.pfb"), f, dx=cfg.dx, dy=cfg.dy, dz=cfg.H / cfg.nz)
            self.fbz = "fbz.pfb"
        self._S0 = None

    # ---- contract reads ----
    def storage(self):
        if self.satur is None:
            return self._storage_initial()
        return storage_of(self.cfg, self.satur)

    def _storage_initial(self):
        if self._S0 is None:
            from pids_network.exchange.vg import VanGenuchten
            s = SOILS[self.cfg.soil]
            vg = VanGenuchten(theta_r=s["theta_r"], theta_s=s["theta_s"], alpha=s["alpha"], n=s["n"], Ks=s["Ks"], h_s=0.0)
            th = float(vg.theta(np.array([self.psi_i]))[0])
            self._S0 = th * self.cfg.H * self.cfg.L * self.cfg.W
        return self._S0

    def pond_volume(self):
        return float(self.pond.sum() * self.area)

    def psi_kernel(self, cells):
        return np.array([float(self.press[self.band, j, i].mean()) for (j, i) in cells])

    # ---- one chunk ----
    def run_chunk(self, dt, top_flux, sub_source):
        from parflow.tools.io import write_pfb
        cfg, wd = self.cfg, self.work_dir
        dt = rnd(dt)
        top = np.asarray(top_flux, float)
        src = np.asarray(sub_source, float)
        base, dev = split_top_flux(top)
        ev = None
        field = source_field(cfg, src, self.band) if np.any(src != 0.0) else None
        if np.any(dev != 0.0):
            sf = surface_deviation_field(cfg, dev)
            field = sf if field is None else field + sf
        if field is not None:
            ev = f"src{self.k:04d}.pfb"
            write_pfb(os.path.join(wd, ev), field, dx=cfg.dx, dy=cfg.dy, dz=cfg.H / cfg.nz)
        dt0 = self.dt0 if self.dt0 is not None else dt / 5.0
        dt0 = min(dt0, dt)
        S_before, P_before = self.storage(), self.pond_volume()
        t0 = time.perf_counter()
        done = None
        for a in range(len(LADDER)):
            name = f"c{self.k:04d}a{a}"
            d0, tol, mf = ladder_settings(a, dt0, cfg.tol, cfg.maxfail)
            r = build_host_run(name, cfg, wd, ic=self.ic, stop=dt, dump=dt, dt0=d0, max_step=dt,
                               top=("const", -base), evap_pfb=ev, tol=tol, maxfail=mf,
                               slopes="pfb" if self.sump else "const", manning="pfb" if self.sump else "const",
                               fbz_pfb=self.fbz)
            with _clean_argv(__file__):
                r.run(working_directory=wd)
            log = os.path.join(wd, f"{name}.out.log")
            if pf_logs.phase_complete(log, dt):
                done = (name, a, log)
                break
        self.wall += time.perf_counter() - t0
        if done is None:
            raise RuntimeError(f"chunk {self.k} at t = {self.t:.5f} d stalled on every ladder rung")
        name, a, log = done
        self.attempts.append((self.k, a, LADDER_NAMES[a]))
        P, S, O, E = read_frame(wd, name, 1)
        self.press, self.satur = P, S
        self.pond = pond_of(P)
        over = float(O.sum()) if O is not None else 0.0
        booked = float(E.sum()) if E is not None else 0.0            # raw evaptranssum: nominal-DZ scaled, diagnostic only
        self.runoff_out += over
        req_src = float(src.sum() * dt)
        self.source_total += req_src
        self.source_booked += booked
        self.removed[:] = np.maximum(-top, 0.0) * dt * self.area           # what the net negative flux took
        self.inflow[:] = np.maximum(top, 0.0) * dt * self.area
        net_top_in = float(top.sum() * dt * self.area)
        row = ledger_row(net_top_in, req_src, self.storage() - S_before, self.pond_volume() - P_before, over)
        row.update(t0=self.t, dt=dt, attempt=a, source_booked=booked, chunk=self.k, base_rain=base,
                   deviation_in=float(dev.sum() * dt * self.area))
        dry = [c for c in self.sump if top[c] < 0.0 and P[-1][c] <= 1e-9]
        row["dry_out"] = len(dry)
        row["pond_sump"] = [float(self.pond[c]) for c in self.sump]
        self.dry_out += len(dry)
        self.rows.append(row)
        self.ic = ("pfb", f"{name}.out.press.00001.pfb")
        self.dt0 = min(pf_logs.last_dt(log), dt)
        self.t += dt
        self.k += 1
        return row

    def ledger(self):
        rows = self.rows
        tot = {k: float(sum(r[k] for r in rows)) for k in ("net_top_in", "source_in", "dS", "dPond", "overland_out", "resid")}
        tot["source_booked"] = float(sum(r["source_booked"] for r in rows))
        tot["chunks"] = len(rows)
        tot["retried"] = int(sum(1 for (_, a, _) in self.attempts if a > 0))
        tot["dry_out"] = self.dry_out
        tot["wall_s"] = self.wall
        return tot

    def save(self, path, **extra):
        np.savez(path, rows=json.dumps(self.rows), attempts=json.dumps(self.attempts), ledger=json.dumps(self.ledger()),
                 press=self.press, satur=self.satur if self.satur is not None else np.zeros(0), pond=self.pond, **extra)
