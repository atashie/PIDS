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
scaled by the nominal DZ per layer: the ledger books the requested volumes and checks them every chunk against
the per-layer corrected file (`applied_source_volume`; W4a review 2026-09-26, finding 6). The chunk ledger also
carries ParFlow's specific-storage term Ss V d(pS) (`dS_ss`, `resid_ss`; review finding 4). Sumps are
zero-slope cells (a kinematic pit releases nothing; W3 keys record §3), optionally lined with an FBz
multiplier below the top cell. Every attempt of every chunk is its own ParFlow run name (no splice; review
G0-2); a chunk is complete only when its step table reaches the chunk length AND its final nonlinear solve
succeeded (`pf_logs.phase_complete`, Codex G0-S2-05); the retry ladder is the registered one.

W4b (prereg 2026-09-28 §3 M1): the reference boxes' constructions -- terrain-following grid, hydrostatic
initial condition (water table), a SeepageFace down-valley face, the FO toe drop, the A0 pad strips
(`pad_geometry.build`), an explicit uniform vertical grid -- as `HostConfig` options; the initial storage from
the actual initial field (checked against ParFlow's own frame 0 on the first chunk); the edge row's
`overlandsum` and the sump columns' soil water per chunk (the lane meters and the drain-provenance balance);
`drive_schedule` replays a coupled run's chunk boundaries on a featureless host (the matched control).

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
import pad_geometry                               # noqa: E402  (the A0 pad strips; W4b M1)

BASE = 1e-6                    # TimingInfo.BaseUnit [d]: every time value is a multiple (W3 keys record)
SS = 1.0e-6                    # SpecificStorage [1/m] of the deck; ParFlow's term is Ss * V * d(p * S) (nl_function_eval.c)
N_PF = 0.05 / 86400.0          # Manning 0.05 s m^-1/3 in ParFlow's day units (the G0 deck's N_PF)
SOILS = {
    "loam": dict(theta_r=0.078, theta_s=0.43, alpha=3.6, n=1.56, Ks=0.25),
    "clay": dict(theta_r=0.098, theta_s=0.459, alpha=1.50, n=1.25, Ks=0.148),
    "sand": dict(theta_r=0.045, theta_s=0.43, alpha=14.5, n=2.68, Ks=7.128),
}
# the registered per-chunk retry ladder (W4a prereg §2): each rung = settings overriding attempt 1
LADDER = (dict(), dict(dt_div=4.0), dict(tol=1e-5), dict(maxfail=9))
DUMP_RETRIES = 3                 # W4b-1d prereg §7 deviation 8: a dump written before the last step -> the same rung again, first step x 0.8
LADDER_NAMES = ("carried step", "step/4", "tol 1e-5", "mf9")
ABORT_RUNG_NAME = "tol x100"     # W4b-3b M51 (prereg 2026-12-02 §1-2, §11-4): rung 4, only with abort_rung


def rung_name(a):
    return LADDER_NAMES[a] if a < len(LADDER_NAMES) else ABORT_RUNG_NAME


def abort_evidence(wd, name, err, validation_errors):
    """W4b-3b M51 (§12-4): whether a pftools exit from deck `name` is an evidenced solver abort -- no validation error, exit code 1, the
    deck's .out.txt and KINSOL log present, the KINSOL log's last return a failure, and no 'Problem solved'."""
    txt, kl = os.path.join(wd, f"{name}.out.txt"), os.path.join(wd, f"{name}.out.kinsol.log")
    have = os.path.exists(txt) and os.path.exists(kl)
    codes = pf_logs.kinsol_returns(kl) if os.path.exists(kl) else []
    solved = bool(have and "Problem solved" in open(txt, errors="replace").read())
    code = err.code if isinstance(err.code, int) else str(err.code)
    eligible = bool(int(validation_errors) == 0 and code == 1 and have and codes and codes[-1] not in pf_logs.KINSOL_OK and not solved)
    return dict(eligible=eligible, validation_errors=int(validation_errors), code=code, evidence_files=have,
                last_kinsol=(codes[-1] if codes else None), kinsol_failures=sum(1 for c in codes if c not in pf_logs.KINSOL_OK),
                problem_solved=solved)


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
    # ---- W4b M1: the reference boxes' constructions ----
    tfg: bool = False          # Solver.TerrainFollowingGrid (the references' pad and FO decks)
    y_upper: str = "flux0"     # the down-valley subsurface face: "flux0" (closed) | "seepage" (SeepageFace, FO)
    toe_drop: float = 0.0      # FO §7: the last `toe_rows` rows fall `toe_drop` in total (slope override)
    toe_rows: int = 1
    pad: dict = None           # pad_geometry.build kwargs (pad_len, berm_sy, pad_sy, gap_side); None = the plain tilted-V
    velocities: bool = False   # W4b-1b M7: Solver.PrintVelocities (face Darcy fluxes at every dump, for the column balance)
    contour: float = 0.0       # W4b-1f §2.3: a plane of this grade toward x = L (S_x = -contour, S_y = 0), the edge at x = L; 0 = off
    seal_footprint: bool = False   # W4b-1g M23: FBx / FBy / FBz = liner_mult on every face of the sump cells' columns below the top cell
    seal_extra: tuple = ()     # W4b-1h M26 (a): ((j, i), ...) more footprint columns sealed below the top cell as M23 seals the sump cells (not pits)
    frac_soil: dict = None     # W5-i B1: dict(f, depth, cells) -- the sparse closure's fractional soil: porosity and Ks x (1 - f) in the
                               # listed columns' layers whose centres lie within `depth` (the fill's area share); None = one soil
    seal_depth: float = None   # W4b-2 B7: the sump columns sealed only in the layers whose centres lie within this depth (a 0.3125 m channel
                               # in a 3 m box); `seal_extra` stays full-depth; None = the full column (M23 as recorded, the original code path)
    geo: dict = field(default=None, init=False, repr=False, compare=False)

    def __post_init__(self):
        if not self.thick:
            self.thick = g0_profiles.dz_profile(**g0_profiles.G0_RUNGS[self.rung])
        assert len(self.thick) == self.nz and abs(sum(self.thick) - self.H) < 1e-9
        if self.y_upper not in ("flux0", "seepage"):
            raise ValueError(f"y_upper must be flux0|seepage, got {self.y_upper!r}")
        if self.pad is not None:
            self.geo = pad_geometry.build(nx=self.nx, dy=self.dy, l=self.L, sx=self.sx, sy=self.sy, pad_on=True, **self.pad)
            if self.geo["ny_total"] != self.ny or abs(self.geo["w_total"] - self.W) > 1e-9:
                raise ValueError(f"pad strips need ny = {self.geo['ny_total']}, W = {self.geo['w_total']} (got {self.ny}, {self.W})")
            if self.toe_drop:
                raise ValueError("the toe drop belongs to the FO construction, not the pad")
        if self.toe_drop and self.toe_rows < 1:
            raise ValueError("toe_rows must be >= 1")
        if self.contour and (self.pad is not None or self.toe_drop or self.y_upper != "flux0"):
            raise ValueError("the contour plane is its own construction (no pad, no toe, closed faces)")
        if self.seal_footprint and not self.sump_cells:
            raise ValueError("seal_footprint needs sump cells")
        if self.seal_extra and not self.seal_footprint:
            raise ValueError("seal_extra needs seal_footprint")
        if set(map(tuple, self.seal_extra)) & set(map(tuple, self.sump_cells)):
            raise ValueError("seal_extra cells are not sump cells")
        if self.seal_depth is not None and (not self.seal_footprint or self.seal_depth <= float(self.thick[0])):
            raise ValueError("seal_depth needs seal_footprint and a depth below the top cell")
        if self.frac_soil is not None:
            f = float(self.frac_soil["f"])
            if not (0.0 < f < 1.0) or float(self.frac_soil["depth"]) <= 0.0:
                raise ValueError("frac_soil needs 0 < f < 1 and a positive depth")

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

    def centre_height_k(self):
        """Height above the column bottom of each layer centre, by k (the hydrostatic IC's coordinate)."""
        return self.H - self.centre_depth_k()

    @property
    def uses_pfb_fields(self):
        """Slopes and Manning go in as PFB fields (not geom constants) whenever the construction has sumps,
        pad strips or a toe drop."""
        return bool(self.sump_cells) or self.pad is not None or self.toe_drop > 0 or self.contour > 0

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
        """(slope_x, slope_y) as (1, ny, nx): the tilted-V (or the pad strip map, centre-in-box as ParFlow assigns
        its geoms), the toe rows' drop, zero at the sump cells (kinematic pits)."""
        xcent = (np.arange(self.nx) + 0.5) * self.dx
        ycent = (np.arange(self.ny) + 0.5) * self.dy
        if self.contour:                                            # W4b-1f: the contour plane
            sx = np.full((self.ny, self.nx), -float(self.contour))
            sy = np.zeros((self.ny, self.nx))
        elif self.geo is not None:
            sx = np.full((self.ny, self.nx), float(self.geo["default_sx"]))
            sy = np.full((self.ny, self.nx), float(self.geo["default_sy"]))
            X, Y = np.meshgrid(xcent, ycent)
            for fld, boxes in ((sx, self.geo["slope_x_boxes"]), (sy, self.geo["slope_y_boxes"])):
                for _name, x0, x1, y0, y1, v in boxes:
                    m = (X >= x0 - 1e-12) & (X <= x1 + 1e-12) & (Y >= y0 - 1e-12) & (Y <= y1 + 1e-12)
                    fld[m] = v
        else:
            sx = np.where(xcent < self.xc, -self.sx, self.sx)[None, :].repeat(self.ny, axis=0)
            sy = np.full((self.ny, self.nx), -self.sy)
            if self.toe_drop > 0:
                sy[self.ny - self.toe_rows:, :] = -(self.toe_drop / (self.toe_rows * self.dy))   # the deck's toe geom
        for (j, i) in self.sump_cells:
            sx[j, i] = 0.0; sy[j, i] = 0.0
        return sx[None], sy[None]

    def discrete_elevation(self, cells, ref):
        """W4b-1c §2.1: the elevation [m] of each cell relative to the cell `ref` = (j0, i0) under ParFlow's
        terrain-following face rule (`face_jump`), summed along the path "down the reference COLUMN in y to the cell's
        row, then along that ROW in x". Positive = the cell stands higher. Zero on a flat host."""
        sx, sy = (f[0] for f in self.slope_fields())
        j0, i0 = ref
        out = []
        for (j, i) in cells:
            z = 0.0
            step = 1 if j >= j0 else -1
            for jj in range(j0, j, step):
                z += step * face_jump(sy[jj, i0], sy[jj + step, i0], self.dy)
            step = 1 if i >= i0 else -1
            for ii in range(i0, i, step):
                z += step * face_jump(sx[j, ii], sx[j, ii + step], self.dx)
            out.append(z)
        return np.array(out, float)

    def regular_column(self):
        """The column beside the sump line (the kernel's flank, inside the pad's strip boxes): the first non-sump
        column to the right of the first sump column; the middle column on a host without sumps."""
        sumps = sorted({i for (_j, i) in self.sump_cells})
        if not sumps:
            return self.nx // 2
        return next(i for i in range(sumps[0] + 1, self.nx) if i not in sumps)

    def row_elevation(self, cells, i0):
        """W4b-1c §2.1: each cell's elevation [m] above column i0 of ITS OWN ROW by the row's x-face jumps (`face_jump`)."""
        sx, _sy = (f[0] for f in self.slope_fields())
        out = []
        for (j, i) in cells:
            z, step = 0.0, (1 if i >= i0 else -1)
            for ii in range(i0, i, step):
                z += step * face_jump(sx[j, ii], sx[j, ii + step], self.dx)
            out.append(z)
        return np.array(out, float)

    def discrete_surface_profile(self, col=None):
        """W4b-1c §2.2: the surface elevation [m] per row along the line by the face rule down a REGULAR column (default:
        `regular_column()`), starting where the continuous profile starts (row 0's centre, half a face below z = H).
        On the 0.02 rows it equals `surface_profile` to 1e-5; a toe row falls by dy (sin a + sin b)/(cos a + cos b),
        0.11875 for 0.02 | 1.75 over 0.2 m, not the nominal 0.35."""
        sx, sy = (f[0] for f in self.slope_fields())
        col = self.regular_column() if col is None else col
        z = np.empty(self.ny)
        z[0] = self.H + 0.5 * face_jump(sy[0, col], sy[0, col], self.dy)
        for j in range(1, self.ny):
            z[j] = z[j - 1] + face_jump(sy[j - 1, col], sy[j, col], self.dy)
        return z

    def surface_profile(self):
        """Surface elevation [m] at each row's centre along the valley line (the network's bed datum, plan §3.2):
        the piecewise-planar terrain integrated from y = 0 at z = H, as `pids_network.reference.surface_profile`
        does for the references; the toe rows are lowered by the full drop (W1's V1a construction)."""
        ycent = (np.arange(self.ny) + 0.5) * self.dy
        if self.geo is None:
            z = self.H - self.sy * ycent
            if self.toe_drop > 0:
                for k in range(self.toe_rows):
                    z[-1 - k] -= self.toe_drop * (self.toe_rows - k) / self.toe_rows
            return z
        slopes = {"catchment": -self.sy, "diversion": 0.0, "berm": +float(self.pad.get("berm_sy", 0.05)),
                  "pad": -float(self.pad.get("pad_sy", 0.02))}
        z = np.empty(self.ny)
        zprev, yprev = self.H + 0.5 * self.sy * self.dy, 0.0
        for j, yj in enumerate(ycent):
            strip = next((n for n, a, b in self.geo["strips"] if a - 1e-12 <= yj <= b + 1e-12), None)
            sl = slopes.get(strip, -self.sy)
            z[j] = zprev + sl * (yj - yprev)
            zprev, yprev = z[j], yj
        return z

    def manning_field(self):
        m = np.full((1, self.ny, self.nx), self.n_man)
        for (j, i) in self.sump_cells:
            m[0, j, i] = self.sump_manning
        return m

    def _frac_mask(self):
        m = np.zeros((self.nz, self.ny, self.nx), bool)
        d = self.centre_depth_k()
        ks = np.flatnonzero(d <= float(self.frac_soil["depth"]) + 1e-12)
        for (j, i) in self.frac_soil["cells"]:
            m[ks, j, i] = True
        return m

    def porosity_field(self):
        """W5-i B1: the porosity (nz, ny, nx), theta_s x (1 - f) in the fractional cells; None without `frac_soil`."""
        if self.frac_soil is None:
            return None
        th = SOILS[self.soil]["theta_s"]
        return np.where(self._frac_mask(), (1.0 - float(self.frac_soil["f"])) * th, th)

    def perm_field(self):
        """W5-i B1: the saturated conductivity (nz, ny, nx) [m/d], Ks x (1 - f) in the fractional cells; None without it."""
        if self.frac_soil is None:
            return None
        ks = SOILS[self.soil]["Ks"]
        return np.where(self._frac_mask(), (1.0 - float(self.frac_soil["f"])) * ks, ks)

    def sealed_mask(self):
        """W4b-2 B7: the sealed cells (nz, ny, nx) -- below the top cell in every `seal_extra` column; in the sump columns
        down to `seal_depth` (the layers whose centres lie within it), or to the bottom when None."""
        m = np.zeros((self.nz, self.ny, self.nx), bool)
        if not self.seal_footprint:
            return m
        d = self.centre_depth_k()
        ks = np.flatnonzero((d > float(self.thick[0]) - 1e-12) & ((d <= self.seal_depth + 1e-12) if self.seal_depth is not None else True))
        ks = ks[ks < self.nz - 1]
        for (j, i) in self.sump_cells:
            m[ks, j, i] = True
        for (j, i) in self.seal_extra:
            m[:self.nz - 1, j, i] = True
        return m

    def _mask_faces(self):
        """FBx / FBy / FBz from the sealed mask: liner_mult on every face between a sealed and an unsealed cell (FB*[k, j, i]
        scales the face between the cell and its +x / +y / +z neighbour); faces between two sealed cells stay open."""
        m = self.sealed_mask()
        fx, fy, fz = (np.ones((self.nz, self.ny, self.nx)) for _ in range(3))
        fx[:, :, :-1][m[:, :, :-1] != m[:, :, 1:]] = self.liner_mult
        fy[:, :-1, :][m[:, :-1, :] != m[:, 1:, :]] = self.liner_mult
        fz[:-1, :, :][m[:-1, :, :] != m[1:, :, :]] = self.liner_mult
        return fx, fy, fz

    def fbz_field(self):
        """FBz multiplier (nz, ny, nx): 1 everywhere, liner_mult in cell nz-2 of the sump columns (scales the
        face between the top cell and the one below it; W3 keys record). None without sumps or liner (M23's seal keeps
        the liner face sealed whatever `liner` says, and W4b-1h M26 adds `seal_extra`'s columns)."""
        if not self.sump_cells or not (self.liner or self.seal_footprint):
            return None
        if self.seal_depth is not None:                         # W4b-2 B7: the depth-limited seal (the mask's faces)
            return self._mask_faces()[2]
        f = np.ones((self.nz, self.ny, self.nx))
        for (j, i) in self._sealed_columns() if self.seal_footprint else self.sump_cells:
            f[self.nz - 2, j, i] = self.liner_mult
        return f

    def _sealed_columns(self):
        """M23's sealed columns (the sump cells) and M26's `seal_extra`."""
        return tuple(self.sump_cells) + tuple(tuple(c) for c in self.seal_extra)

    def fbx_field(self):
        """W4b-1g M23: FBx (nz, ny, nx) -- ParFlow scales the face between cells i and i+1 by FBx[k, j, i]
        (`nl_function_eval.c`) -- liner_mult on both x-faces of every sealed column's cell below the top cell (the sump cells; W4b-1h M26: and
        `seal_extra`); None unless sealed."""
        if not self.seal_footprint:
            return None
        if self.seal_depth is not None:
            return self._mask_faces()[0]
        f = np.ones((self.nz, self.ny, self.nx))
        for (j, i) in self._sealed_columns():
            if i - 1 >= 0:
                f[:self.nz - 1, j, i - 1] = self.liner_mult
            if i + 1 < self.nx:
                f[:self.nz - 1, j, i] = self.liner_mult
        return f

    def fby_field(self):
        """W4b-1g M23: FBy (nz, ny, nx), the face between rows j and j+1 scaled by FBy[k, j, i]: liner_mult on the y-faces
        from a sealed column to an unsealed row (the sealed line's ends) below the top cell; None unless sealed."""
        if not self.seal_footprint:
            return None
        if self.seal_depth is not None:
            return self._mask_faces()[1]
        f = np.ones((self.nz, self.ny, self.nx))
        cells = set(self._sealed_columns())
        for (j, i) in self._sealed_columns():
            if j + 1 < self.ny and (j + 1, i) not in cells:
                f[:self.nz - 1, j, i] = self.liner_mult
            if j - 1 >= 0 and (j - 1, i) not in cells:
                f[:self.nz - 1, j - 1, i] = self.liner_mult
        return f


def face_jump(sa, sb, dl):
    """The elevation RISE [m] from a cell of slope `sa` to its neighbour of slope `sb` across the face between them,
    `dl` apart, under ParFlow's terrain-following rule (nl_function_eval.c, tfgupwind 0: the gravity term is the MEAN
    of the two sines and the pressure gradient is scaled by the mean of the cosines, so the zero-flux pressure jump
    is dl (sin a + sin b)/(cos a + cos b)). A positive slope means the surface rises along the axis."""
    ta, tb = np.arctan(float(sa)), np.arctan(float(sb))
    return float(dl) * (np.sin(ta) + np.sin(tb)) / (np.cos(ta) + np.cos(tb))


def sloping_hydrostatic_field(cfg, wt0, ref_col=None):
    """W4b-1c E5a: the pressure field (nz, ny, nx) of a common water-table ELEVATION on the sloping host under the
    discrete face rule: p = c_k - wt_j - dz_x(j, i), where wt_j is the table's local depth in row j at the reference
    column (wt0 at row 0, following a REGULAR column's y-faces) and dz_x(j, i) the cell's elevation above the reference
    column along its row's x-faces. Returns (field, wt_j, dz_x)."""
    sx, sy = (f[0] for f in cfg.slope_fields())
    col = ref_col
    if col is None:
        sumps = sorted({i for (_j, i) in cfg.sump_cells})
        col = sumps[0] if sumps else cfg.nx // 2
    zrow = cfg.discrete_surface_profile()
    wt = float(wt0) - (zrow[0] - zrow)                          # shallower where the surface is lower
    dz = np.zeros((cfg.ny, cfg.nx))
    for j in range(cfg.ny):
        dz[j] = cfg.row_elevation([(j, i) for i in range(cfg.nx)], col)
    c = cfg.centre_depth_k()
    field = c[:, None, None] - wt[None, :, None] - dz[None, :, :]
    return field, wt, dz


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


def layer_source_field(cfg, src3):
    """EvapTransFile field (nz, ny, nx) [1/d] from a per-CELL volume rate (nz, ny, nx) [m^3/d] (W4b-1b: the contact's
    own layer weights place the exchange; ParFlow applies the rate per true cell volume)."""
    src3 = np.asarray(src3, float)
    return src3 / (cfg.area * cfg.thick_k()[:, None, None])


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
    """Soil water [m^3] from a saturation field (nz, ny, nx) (W5-i B1: with the porosity field when `frac_soil`)."""
    pf = cfg.porosity_field() if getattr(cfg, "frac_soil", None) is not None else None
    por = SOILS[cfg.soil]["theta_s"] if pf is None else pf
    return float((por * satur * cfg.thick_k()[:, None, None]).sum() * cfg.area)


def column_storage(cfg, satur, cells):
    """Soil water [m^3] in the listed columns (j, i) of a saturation field."""
    pf = cfg.porosity_field() if getattr(cfg, "frac_soil", None) is not None else None
    tk = cfg.thick_k()
    if pf is None:
        por = SOILS[cfg.soil]["theta_s"]
        return float(sum((por * np.asarray(satur)[:, j, i] * tk).sum() * cfg.area for (j, i) in cells))
    return float(sum((pf[:, j, i] * np.asarray(satur)[:, j, i] * tk).sum() * cfg.area for (j, i) in cells))


def vg_of(cfg):
    from pids_network.exchange.vg import VanGenuchten
    s = SOILS[cfg.soil]
    return VanGenuchten(theta_r=s["theta_r"], theta_s=s["theta_s"], alpha=s["alpha"], n=s["n"], Ks=s["Ks"], h_s=0.0)


def initial_pressure_field(cfg, ic):
    """The initial pressure (nz, ny, nx) of `ic` = ('const', psi) | ('hydrostatic', z_wt): the deck's
    HydroStaticPatch from z_lower puts psi = z_wt - z at every column (under the terrain-following grid z is the
    height above the column bottom)."""
    if ic[0] == "const":
        return np.full((cfg.nz, cfg.ny, cfg.nx), float(ic[1]))
    if ic[0] == "field":                                            # W4b-1c: an explicit (nz, ny, nx) pressure field
        f = np.asarray(ic[1], float)
        assert f.shape == (cfg.nz, cfg.ny, cfg.nx), f.shape
        return f.copy()
    if ic[0] == "hydrostatic":
        psi = float(ic[1]) - cfg.centre_height_k()
        return np.broadcast_to(psi[:, None, None], (cfg.nz, cfg.ny, cfg.nx)).copy()
    raise ValueError(f"unsupported initial condition {ic!r}")


def psi_at_depths(cfg, press, cells, depths):
    d = cfg.centre_depth_k()
    order = np.argsort(d)
    dd = d[order]
    depths = np.asarray(depths, float)
    out = []
    for (j, i) in cells:
        p = np.asarray(press)[order, j, i]
        q = np.interp(depths, dd, p)
        lo, hi = depths < dd[0], depths > dd[-1]
        q[lo] = p[0] - (dd[0] - depths[lo])
        q[hi] = p[-1] + (depths[hi] - dd[-1])
        out.append(q)
    return np.array(out, float)


def saturation_of_pressure(cfg, press):
    """ParFlow's van Genuchten saturation S = SRes + (1 - SRes) Se(psi) (identical to theta(psi)/theta_s)."""
    vg = vg_of(cfg)
    return vg.theta(np.asarray(press, float)) / vg.theta_s


def pond_of(press):
    """Pond depth (ny, nx) [m] = max(top-layer pressure, 0) (ParFlow's mass-consistent surface store)."""
    return np.maximum(np.asarray(press)[-1], 0.0)


def ledger_row(net_top_in, source_in, dS, dPond, overland_out):
    """net_top_in + source_in - dS - dPond - overland_out = resid  (all m^3)."""
    resid = net_top_in + source_in - dS - dPond - overland_out
    return dict(net_top_in=float(net_top_in), source_in=float(source_in), dS=float(dS), dPond=float(dPond),
                overland_out=float(overland_out), resid=float(resid))


def ladder_settings(attempt, dt0, tol, maxfail, tol_factor=1.0):
    """(dt0, tol, maxfail) for ladder attempt `attempt` (0-based). W4b-1d-tol M19 (prereg 2026-10-01 §2.1):
    `tol_factor` scales EVERY rung's residual tolerance (rung 2's own 1e-5 included); 1.0 is bit-identical."""
    s = LADDER[attempt]
    return rnd(dt0 / s.get("dt_div", 1.0)), float(s.get("tol", tol)) * float(tol_factor), s.get("maxfail", maxfail)


# ---- the ParFlow run -------------------------------------------------------------------------------

def build_host_run(name, cfg, work_dir, *, ic, stop, dump, dt0, max_step, top=("const", 0.0), evap_pfb=None,
                   tol=None, maxfail=None, slopes="const", manning="const", fbz_pfb=None, script=None, fbx_pfb=None, fby_pfb=None,
                   perm_pfb=None, por_pfb=None):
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
    r.Geom.Perm.Names = "domain"
    if perm_pfb is None:
        r.Geom.domain.Perm.Type = "Constant"; r.Geom.domain.Perm.Value = soil["Ks"]
    else:                                                                    # W5-i B1: the fractional soil's field
        r.Geom.domain.Perm.Type = "PFBFile"; r.Geom.domain.Perm.FileName = perm_pfb
    r.Perm.TensorType = "TensorByGeom"; r.Geom.Perm.TensorByGeom.Names = "domain"
    r.Geom.domain.Perm.TensorValX = r.Geom.domain.Perm.TensorValY = r.Geom.domain.Perm.TensorValZ = 1.0
    r.SpecificStorage.Type = "Constant"; r.SpecificStorage.GeomNames = "domain"; r.Geom.domain.SpecificStorage.Value = SS
    r.Phase.Names = "water"
    r.Phase.water.Density.Type = "Constant"; r.Phase.water.Density.Value = 1.0
    r.Phase.water.Viscosity.Type = "Constant"; r.Phase.water.Viscosity.Value = 1.0
    r.Contaminants.Names = ""; r.Geom.Retardation.GeomNames = ""; r.Gravity = 1.0
    r.Geom.Porosity.GeomNames = "domain"
    if por_pfb is None:
        r.Geom.domain.Porosity.Type = "Constant"; r.Geom.domain.Porosity.Value = soil["theta_s"]
    else:
        r.Geom.domain.Porosity.Type = "PFBFile"; r.Geom.domain.Porosity.FileName = por_pfb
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
    if cfg.y_upper == "seepage":                                            # the FO construction's free toe face
        r.Patch.y_upper.BCPressure.Type = "SeepageFace"
    r.Patch.z_upper.BCPressure.Cycle = "constant"
    if top[0] == "const":
        r.Patch.z_upper.BCPressure.Type = "OverlandFlow"; r.Patch.z_upper.BCPressure.alltime.Value = float(top[1])
    else:
        r.Patch.z_upper.BCPressure.Type = "OverlandFlowPFB"; r.Patch.z_upper.BCPressure.alltime.FileName = top[1]
    if slopes == "const" and not cfg.uses_pfb_fields:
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
    if fbx_pfb is not None:                                                  # W4b-1g M23: the footprint seal's side faces
        r.Solver.Nonlinear.FlowBarrierX = True; r.FBx.Type = "PFBFile"; r.Geom.domain.FBx.FileName = fbx_pfb
    if fby_pfb is not None:
        r.Solver.Nonlinear.FlowBarrierY = True; r.FBy.Type = "PFBFile"; r.Geom.domain.FBy.FileName = fby_pfb
    r.PhaseSources.water.Type = "Constant"; r.PhaseSources.water.GeomNames = "domain"; r.PhaseSources.water.Geom.domain.Value = 0.0
    if evap_pfb is not None:
        r.Solver.EvapTransFile = True; r.Solver.EvapTrans.FileName = evap_pfb
    r.ICPressure.GeomNames = "domain"; r.Geom.domain.ICPressure.RefGeom = "domain"
    if ic[0] == "const":
        r.ICPressure.Type = "Constant"; r.Geom.domain.ICPressure.Value = float(ic[1])
    elif ic[0] == "hydrostatic":                                            # the references' water table (z_wt above z_lower)
        r.ICPressure.Type = "HydroStaticPatch"; r.Geom.domain.ICPressure.RefPatch = "z_lower"; r.Geom.domain.ICPressure.Value = float(ic[1])
    else:
        r.ICPressure.Type = "PFBFile"; r.Geom.domain.ICPressure.RefPatch = "z_upper"; r.Geom.domain.ICPressure.FileName = ic[1]
    r.KnownSolution = "NoKnownSolution"
    dt0, stop, dump, max_step = rnd(dt0), rnd(stop), rnd(dump), rnd(max_step)
    r.TimingInfo.BaseUnit = BASE; r.TimingInfo.StartCount = 0; r.TimingInfo.StartTime = 0.0
    r.TimingInfo.StopTime = stop; r.TimingInfo.DumpInterval = dump
    r.TimeStep.Type = "Growth"; r.TimeStep.InitialStep = dt0; r.TimeStep.GrowthFactor = 1.3
    r.TimeStep.MaxStep = max_step; r.TimeStep.MinStep = rnd(dt0 * 1e-3)
    r.Solver = "Richards"
    if cfg.tfg:
        r.Solver.TerrainFollowingGrid = True                                # the pad / FO decks' bed gradient
    r.Solver.MaxIter = 25000
    r.Solver.MaxConvergenceFailures = int(cfg.maxfail if maxfail is None else maxfail)
    r.Solver.Nonlinear.MaxIter = 200
    r.Solver.Nonlinear.ResidualTol = float(cfg.tol if tol is None else tol)
    r.Solver.Nonlinear.EtaChoice = "EtaConstant"; r.Solver.Nonlinear.EtaValue = 1e-3
    r.Solver.Nonlinear.UseJacobian = True; r.Solver.Nonlinear.DerivativeEpsilon = 1e-12
    r.Solver.Nonlinear.StepTol = 1e-16; r.Solver.Nonlinear.Globalization = "LineSearch"
    r.Solver.Linear.KrylovDimension = 20; r.Solver.Linear.MaxRestart = 2; r.Solver.Linear.Preconditioner = cfg.precond
    r.Solver.PrintOverlandSum = True
    if cfg.velocities:
        r.Solver.PrintVelocities = True
    if evap_pfb is not None:
        r.Solver.PrintEvapTransSum = True
    return r


def read_frame(work_dir, name, i, require_overland=False, require_evap=False):
    """(press, satur, overlandsum, evaptranssum) of dump i; a missing overlandsum/evaptranssum -> None unless
    required, in which case it is an error (a required meter must never read as zero; W4a review finding 6)."""
    from parflow.tools.io import read_pfb
    P = np.asarray(read_pfb(os.path.join(work_dir, f"{name}.out.press.{i:05d}.pfb")))
    S = np.asarray(read_pfb(os.path.join(work_dir, f"{name}.out.satur.{i:05d}.pfb")))
    of = os.path.join(work_dir, f"{name}.out.overlandsum.{i:05d}.pfb")
    ef = os.path.join(work_dir, f"{name}.out.evaptranssum.{i:05d}.pfb")
    if require_overland and not os.path.exists(of):
        raise RuntimeError(f"required meter missing: {of}")
    if require_evap and not os.path.exists(ef):
        raise RuntimeError(f"required meter missing: {ef}")
    O = np.asarray(read_pfb(of)) if os.path.exists(of) else None
    E = np.asarray(read_pfb(ef)) if os.path.exists(ef) else None
    return P, S, O, E


def read_velocities(work_dir, name, i):
    """(velx (nz, ny, nx+1), vely (nz, ny+1, nx), velz (nz+1, ny, nx)) Darcy fluxes [m/d] at dump i (ParFlow's staggered
    face output; the domain-boundary planes are zero)."""
    from parflow.tools.io import read_pfb
    out = []
    for ax in ("velx", "vely", "velz"):
        f = os.path.join(work_dir, f"{name}.out.{ax}.{i:05d}.pfb")
        if not os.path.exists(f):
            raise RuntimeError(f"required meter missing: {f}")
        out.append(np.asarray(read_pfb(f)))
    return tuple(out)


def column_faces(cfg, vel, cells, top_only=False):
    """Per cell (j, i): the volume rates [m^3/d, positive INTO the cell] across the six faces of its top cell (top_only) or
    of the whole column below the top cell's bottom face: x_lo, x_hi, y_lo, y_hi, z_lo (the liner face for the top cell;
    the domain bottom for the column), z_hi (the top face: not a subsurface flux, 0). A face's rate = flux x area, with
    the sign turned so that + enters the cell. ParFlow's velz index k is the face between layers k-1 and k."""
    vx, vy, vz = vel
    tk = cfg.thick_k()
    out = {}
    for (j, i) in cells:
        ks = [cfg.nz - 1] if top_only else list(range(0, cfg.nz - 1))
        x_lo = float(sum(vx[k, j, i] * cfg.dy * tk[k] for k in ks))            # +x flux at the low face enters
        x_hi = -float(sum(vx[k, j, i + 1] * cfg.dy * tk[k] for k in ks))
        y_lo = float(sum(vy[k, j, i] * cfg.dx * tk[k] for k in ks))
        y_hi = -float(sum(vy[k, j + 1, i] * cfg.dx * tk[k] for k in ks))
        if top_only:
            z_lo = float(vz[cfg.nz - 1, j, i] * cfg.area)                       # the liner face: +z flux enters the top cell
            z_hi = 0.0
        else:
            z_lo = float(vz[0, j, i] * cfg.area)
            z_hi = -float(vz[cfg.nz - 1, j, i] * cfg.area)                      # the liner face, seen from below
        out[(j, i)] = dict(x_lo=x_lo, x_hi=x_hi, y_lo=y_lo, y_hi=y_hi, z_lo=z_lo, z_hi=z_hi)
    return out


def vertical_convergence(cfg, velz):
    """W4b-1g K2: each cell's vertical flux convergence [1/d] from ParFlow's velz (nz + 1, ny, nx) [m/d, + up; plane k = the
    bottom face of cell k]: (q_in from below - q_out at the top) / the layer thickness."""
    vz = np.asarray(velz, float)
    return (vz[:-1] - vz[1:]) / cfg.thick_k()[:, None, None]


def applied_source_volume(cfg, evaptranssum):
    """The volume ParFlow applied from an `evaptranssum` field [m^3]: the file is scaled by the nominal DZ
    (H/nz) while the source acts on the true cell volume, so each layer is corrected by thick_k / DZ_nominal
    (W4a prereg deviation 1; review finding 6: the correction is per layer, 62.5x for the 2 mm top cell only)."""
    scale = cfg.thick_k() / (cfg.H / cfg.nz)
    return float((np.asarray(evaptranssum, float) * scale[:, None, None]).sum())


def specific_storage_change(cfg, press0, satur0, press1, satur1):
    """ParFlow's compressibility store change Ss * V * d(p * S) [m^3] summed over the domain (nl_function_eval.c:
    `ss * vol * z_mult * (p * s * rho - p_old * s_old * rho_old)`, unit density)."""
    vol = cfg.thick_k()[:, None, None] * cfg.area
    d = np.asarray(press1) * np.asarray(satur1) - np.asarray(press0) * np.asarray(satur0)
    return SS * float((vol * d).sum())


class ParFlowHost:
    """The W3 host contract on ParFlow (see the module docstring). One chunk = one ParFlow run."""

    def __init__(self, cfg, work_dir, psi_i=-150.0, dt0=None, keep=True, ic=None, tol_factor=1.0, max_step_frac=None, restart_split=1,
                 abort_rung=False):
        """ic = ('const', psi) [default: psi_i] | ('hydrostatic', z_wt) (W4b M1: the references' water table).
        tol_factor (W4b-1d-tol M19): a labelled diagnostic -- every ladder rung's Solver.Nonlinear.ResidualTol times
        this factor; the default 1.0 writes the registered values bit-identically.
        max_step_frac (W4b-2i M41', prereg 2026-10-29 §9-2): a labelled diagnostic -- on a chunk dt the native step is capped at
        h = rnd(dt * f) on every rung and dump retry (MaxStep = h), the starting step clamped to h once, before the ladder;
        0 < f <= 1. None (the default) is MaxStep = dt with no clamp, bit for bit.
        W4b-2u M44 (prereg 2026-11-12 §2.1): `max_step_abs` (an attribute, None by default) is a cap in days set per chunk by the coupler
        (`chunk_controls`); when set it replaces M41''s rnd(dt * f), with the same once-only clamp of the start step.
        restart_split (W4b-2u M45, prereg 2026-11-12 §2.2, §9-3, §8-1): 1 (the default) is one native run per chunk, bit for bit; 2 runs
        each chunk as two native runs back to back (`_run_split`). W4b-2g (prereg 2026-11-19 §10-3, §10-4, §11-1): 4 runs four pieces by
        recursive halving; `run_chunk(..., top_of_piece=fn)` gives each piece its own top flux (the refresh mode); `atomic_all` (an
        attribute, False by default: M45's conditional rollback, bit for bit) makes any failure inside a pieced chunk restore its start."""
        if max_step_frac is not None and not (isinstance(max_step_frac, (int, float)) and 0.0 < float(max_step_frac) <= 1.0):
            raise ValueError(f"max_step_frac must be None or in (0, 1], not {max_step_frac!r}")
        if isinstance(restart_split, bool) or not isinstance(restart_split, (int, np.integer)) or int(restart_split) not in (1, 2, 4):
            raise ValueError(f"restart_split must be 1, 2 or 4, not {restart_split!r}")
        self.cfg = cfg
        self.tol_factor = float(tol_factor)
        self.max_step_frac = None if max_step_frac is None else float(max_step_frac)
        self.max_step_abs = None                                    # W4b-2u M44: set per chunk by the coupler
        self.restart_split = int(restart_split)                     # W4b-2u M45; W4b-2g: 1, 2 or 4 pieces
        self.atomic_all = False                                     # W4b-2g §10-4: set by the coupler for M49's transaction
        self.removed_pieces = None                                  # W4b-2g: each piece's removed / inflow field of the last pieced chunk
        self.inflow_pieces = None
        self.nx, self.ny, self.dx, self.dy, self.area = cfg.nx, cfg.ny, cfg.dx, cfg.dy, cfg.area
        self.work_dir = work_dir
        os.makedirs(work_dir, exist_ok=True)
        self.psi_i = float(psi_i)
        self.sump = list(cfg.sump_cells)
        self.band = cfg.band_layers()
        self.pond = np.zeros((cfg.ny, cfg.nx))
        self.ic0 = tuple(ic) if ic is not None else ("const", self.psi_i)
        self.press = initial_pressure_field(cfg, self.ic0)
        self.satur = None
        self.vconv = np.zeros((cfg.nz, cfg.ny, cfg.nx))          # W4b-1g K2: the last chunk-end vertical convergence (0 at the IC)
        self.ic_check = None                # analytic initial storage minus ParFlow's frame 0 (first chunk)
        self.removed = np.zeros((cfg.ny, cfg.nx))
        self.inflow = np.zeros((cfg.ny, cfg.nx))
        self.runoff_out = 0.0
        self.subsurf_out = 0.0
        self.source_total = 0.0
        self.source_booked = 0.0            # what ParFlow's evaptranssum says arrived
        self.t = 0.0
        self.k = 0
        self.ic = self.ic0
        if self.ic0[0] == "field":                                  # written once; the first chunk restarts from it
            from parflow.tools.io import write_pfb
            write_pfb(os.path.join(work_dir, "ic_field.pfb"), self.press, dx=cfg.dx, dy=cfg.dy, dz=cfg.H / cfg.nz)
            self.ic = ("pfb", "ic_field.pfb")
        self.dt0 = dt0                      # None: first chunk uses dt/5 (the deck's SUBSTEPS rule)
        self.rows, self.attempts, self.dry_out, self.wall = [], [], 0, 0.0
        self.piece_rows, self.rejected_piece_rows = [], []          # W4b-2u M45 (§8-1): one row per native piece
        self.dump_near_misses = []          # (chunk, run name, dump time, chunk length): the dump came before the last step
        self.rej, self.rej_chunk, self.rejected_rows = 0, -1, []   # rejections of chunk rej_chunk (drain policy); rows kept
        self.rejected_reasons, self.restores = [], {}               # W4b-1d: why each rejected row was discarded; restores per reason
        self.abort_rung = bool(abort_rung)                          # W4b-3b M51: off by default (bit for bit)
        self.work_log, self.caught_aborts = [], []                  # W4b-3b §12-5: append-only, never cut back by a restore
        self.attempt_id = None                                      # W4b-3c (f): the coupling attempt the coupler is running (refine only)
        self.work_log_path = os.path.join(work_dir, "host_work_log.jsonl") if self.abort_rung else None   # W4b-3c (f): durable
        self.fbz = self.fbx = self.fby = None
        self.perm_pfb = self.por_pfb = None                         # W5-i B1: the fractional soil's fields
        for ax, f in (("perm_pfb", cfg.perm_field()), ("por_pfb", cfg.porosity_field())):
            if f is not None:
                from parflow.tools.io import write_pfb
                fname = "perm.pfb" if ax == "perm_pfb" else "porosity.pfb"
                write_pfb(os.path.join(work_dir, fname), f, dx=cfg.dx, dy=cfg.dy, dz=cfg.H / cfg.nz)
                setattr(self, ax, fname)
        for ax, f in (("fbz", cfg.fbz_field()), ("fbx", cfg.fbx_field()), ("fby", cfg.fby_field())):
            if f is not None:
                from parflow.tools.io import write_pfb
                write_pfb(os.path.join(work_dir, f"{ax}.pfb"), f, dx=cfg.dx, dy=cfg.dy, dz=cfg.H / cfg.nz)
                setattr(self, ax, f"{ax}.pfb")
        self._S0 = None

    # ---- contract reads ----
    def storage(self):
        if self.satur is None:
            return self._storage_initial()
        return storage_of(self.cfg, self.satur)

    def _storage_initial(self):
        if self._S0 is None:
            self._S0 = storage_of(self.cfg, self._satur_now())
        return self._S0

    def pond_volume(self):
        return float(self.pond.sum() * self.area)

    def psi_kernel(self, cells):
        return np.array([float(self.press[self.band, j, i].mean()) for (j, i) in cells])

    def psi_layers(self, cells):
        """The band layers' pressure, each the mean over `cells` (W4b-1b: the per-layer far field of the contacts)."""
        return np.array([self.press[self.band, j, i] for (j, i) in cells]).mean(axis=0)

    def psi_at(self, cells, depths):
        """W4b-1c §2.1: each cell's pressure profile linearly interpolated at the local `depths` [m below its own
        surface], continued hydrostatically (1 m per m) beyond the outermost layer centres; (len(cells), len(depths))."""
        return psi_at_depths(self.cfg, self.press, cells, depths)

    def psi_band(self, cells, weights="thickness"):
        """Band-mean pressure per cell with thickness or uniform layer weights (W4b M4; the two coincide on a
        uniform vertical grid)."""
        w = self.cfg.thick_k()[self.band] if weights == "thickness" else np.ones(self.band.size)
        w = w / w.sum()
        return np.array([float((self.press[self.band, j, i] * w).sum()) for (j, i) in cells])

    def sump_soil(self):
        """Soil water [m^3] in the sump columns (the drain-provenance balance, W4b prereg §0.1-8)."""
        return column_storage(self.cfg, self._satur_now(), self.sump) if self.sump else 0.0

    def top_pressure(self, cells):
        """Top-cell pressure [m] per cell (the pond when positive; a collapsed cell reads -1e5 .. -1e7 m, H5)."""
        return np.array([float(self.press[-1, j, i]) for (j, i) in cells])

    def _satur_now(self):
        """The saturation field of the current state (van Genuchten of the initial pressure before the first chunk)."""
        if self.satur is not None:
            return self.satur
        return saturation_of_pressure(self.cfg, self.press)

    # ---- the one-clock / rejection parts of the contract ----
    @staticmethod
    def quantize(dt):
        """The host's clock: every chunk length is a multiple of the base unit (one clock, W4a review finding 2)."""
        return rnd(dt)

    def snapshot(self):
        snap = dict(ic=self.ic, t=self.t, k=self.k, dt0=self.dt0, press=self.press.copy(),
                    satur=None if self.satur is None else self.satur.copy(), pond=self.pond.copy(),
                    removed=self.removed.copy(), inflow=self.inflow.copy(), runoff_out=self.runoff_out,
                    subsurf_out=self.subsurf_out, source_total=self.source_total, source_booked=self.source_booked,
                    n_rows=len(self.rows), n_attempts=len(self.attempts), dry_out=self.dry_out, n_near=len(self.dump_near_misses),
                    vconv=self.vconv.copy())
        if self.restart_split > 1:                                  # W4b-2u M45 (m = 1: today's keys, bit for bit)
            snap["n_piece_rows"] = len(self.piece_rows)
        return snap

    def restore(self, snap, reason="policy"):
        """Roll the host back to `snap` (a rejected chunk; its run files stay on disk, its row goes to
        `rejected_rows`); the next run of the same chunk gets a new run name (`c<k>r<n>a<a>`). `reason` tags the
        restore ('policy' = the drain ladder; 'feedback' = a discarded iterate of the W4b-1d interface loop, prereg
        §2.4) in `rejected_reasons` (parallel to `rejected_rows`) and `restores[reason]`."""
        self.rejected_reasons.extend(reason for _ in self.rows[snap["n_rows"]:])
        self.restores[reason] = self.restores.get(reason, 0) + 1
        self.rejected_rows.extend((snap["k"], r) for r in self.rows[snap["n_rows"]:])
        del self.rows[snap["n_rows"]:]
        if "n_piece_rows" in snap:                                  # W4b-2u M45: a discarded evaluation's pieces
            self.rejected_piece_rows.extend(self.piece_rows[snap["n_piece_rows"]:])
            del self.piece_rows[snap["n_piece_rows"]:]
        del self.attempts[snap["n_attempts"]:]
        del self.dump_near_misses[snap.get("n_near", len(self.dump_near_misses)):]
        self.ic, self.t, self.k, self.dt0 = snap["ic"], snap["t"], snap["k"], snap["dt0"]
        self.press = snap["press"].copy()                          # W4b-3b §11-0: copies, so no later in-place write reaches the snapshot
        self.satur = None if snap["satur"] is None else snap["satur"].copy()
        self.pond = snap["pond"].copy()
        self.removed, self.inflow = snap["removed"].copy(), snap["inflow"].copy()
        self.runoff_out, self.subsurf_out = snap["runoff_out"], snap["subsurf_out"]
        self.source_total, self.source_booked, self.dry_out = snap["source_total"], snap["source_booked"], snap["dry_out"]
        if "vconv" in snap:
            self.vconv = snap["vconv"].copy()
        if self.removed_pieces is not None:                          # W4b-2g: a restored chunk has no piece fields
            self.removed_pieces = self.inflow_pieces = None
        self.rej += 1

    def restore_from(self, snap, src_dir=None):
        """W4b-1d-diag M18 (prereg 2026-09-30 §2.2): a FRESH host set to a checkpointed chunk-start state (another run's
        `snapshot()`): the referenced pressure PFB (and its .dist, if any) is copied from `src_dir` into this working
        directory, the clock, chunk index, carried native step, fields and meters are set; no rejection bookkeeping
        (this host's rows start empty). The chunk counter continues, so the run names repeat the original's here."""
        ic = tuple(snap["ic"])
        if ic[0] == "pfb":
            if src_dir is None:
                raise ValueError("restore_from needs src_dir for a PFB initial condition")
            for suffix in ("", ".dist"):
                src = os.path.join(src_dir, ic[1] + suffix)
                dst = os.path.join(self.work_dir, ic[1] + suffix)
                if os.path.exists(src) and os.path.abspath(src) != os.path.abspath(dst):
                    shutil.copy2(src, dst)
            if not os.path.exists(os.path.join(self.work_dir, ic[1])):
                raise FileNotFoundError(f"restore_from: {ic[1]} not found in {src_dir}")
        self.ic, self.t, self.k, self.dt0 = ic, float(snap["t"]), int(snap["k"]), snap["dt0"]
        self.press = np.array(snap["press"], float).copy()
        self.satur = None if snap["satur"] is None else np.array(snap["satur"], float).copy()
        self.pond = np.array(snap["pond"], float).copy()
        self.removed, self.inflow = np.array(snap["removed"], float).copy(), np.array(snap["inflow"], float).copy()
        self.runoff_out, self.subsurf_out = float(snap["runoff_out"]), float(snap["subsurf_out"])
        self.source_total, self.source_booked, self.dry_out = float(snap["source_total"]), float(snap["source_booked"]), int(snap["dry_out"])
        self.ic_check = dict(restored_from=ic[1] if ic[0] == "pfb" else str(ic), t=self.t, k=self.k)
        self.rej, self.rej_chunk = 0, -1
        self._S0 = None

    # ---- one chunk ----
    def _log_work(self, entry):
        """W4b-3b §12-5, W4b-3c (f): one native launch, with the coupling attempt id, appended to the in-memory log and -- with the abort
        rung -- written at once to `host_work_log.jsonl` (flushed and synced), so an interrupted run keeps its launch history."""
        entry = dict(entry, attempt_id=self.attempt_id)
        self.work_log.append(entry)
        if self.work_log_path is not None:
            with open(self.work_log_path, "a") as fh:
                fh.write(json.dumps(entry, default=float) + "\n")
                fh.flush()
                os.fsync(fh.fileno())

    def run_chunk(self, dt, top_flux, sub_source, top_of_piece=None):
        """One coupled chunk. W4b-2g: with `top_of_piece` (the refresh mode) each piece's top flux is top_of_piece(i, d_i, pond) with the
        pond at the piece's start (a copy); without it every piece takes `top_flux` (the restart mode; M45 at two pieces)."""
        if self.restart_split == 1:
            if top_of_piece is not None:
                top_flux = top_of_piece(0, dt, self.pond.copy())
            return self._run_native(dt, top_flux, sub_source)
        return self._run_split(dt, top_flux, sub_source, top_of_piece=top_of_piece)

    def _run_native(self, dt, top_flux, sub_source, piece=None, h_cap=None, advance=True):
        """One native run of length dt (today's chunk; under M45 one piece: `piece` tags its names, `h_cap` is its whole chunk's cap,
        `advance` False keeps the chunk index for piece 1)."""
        tag = "" if piece is None else f"p{int(piece)}"
        if abs(rnd(dt) - dt) > 1e-12:
            raise ValueError(f"chunk length {dt!r} d is not a multiple of the base unit {BASE} (use host.quantize)")
        from parflow.tools.io import write_pfb
        cfg, wd = self.cfg, self.work_dir
        if self.rej_chunk != self.k:                 # a new chunk: its rejection count starts at zero
            self.rej, self.rej_chunk = 0, self.k
        top = np.asarray(top_flux, float)
        src = np.asarray(sub_source, float)
        base, dev = split_top_flux(top)
        ev = None
        if src.ndim == 3:                                 # per-cell volume rates (W4b-1b layer placement)
            field = layer_source_field(cfg, src) if np.any(src != 0.0) else None
        else:
            field = source_field(cfg, src, self.band) if np.any(src != 0.0) else None
        if np.any(dev != 0.0):
            sf = surface_deviation_field(cfg, dev)
            field = sf if field is None else field + sf
        if field is not None:
            ev = f"src{self.k:04d}{tag}.pfb" if self.rej == 0 else f"src{self.k:04d}r{self.rej}{tag}.pfb"   # one input per rejection (provenance)
            write_pfb(os.path.join(wd, ev), field, dx=cfg.dx, dy=cfg.dy, dz=cfg.H / cfg.nz)
        dt0 = self.dt0 if self.dt0 is not None else dt / 5.0
        dt0 = min(dt0, dt)
        h_max = dt
        if h_cap is not None:                             # W4b-2u M45: a piece runs at its whole chunk's cap, the start clamped once
            h_max = float(h_cap)
            dt0 = min(dt0, h_max)
        elif self.max_step_abs is not None:               # W4b-2u M44: the parent's cap, the start clamped once
            h_max = float(self.max_step_abs)
            dt0 = min(dt0, h_max)
        elif self.max_step_frac is not None:              # W4b-2i M41': the cap, and the start clamped once
            h_max = rnd(dt * self.max_step_frac)
            dt0 = min(dt0, h_max)
        S_before, P_before = self.storage(), self.pond_volume()
        Q_before = self.sump_soil()
        p0, s0 = self.press, self._satur_now()
        if cfg.velocities and self.sump:                  # the column balance needs the stores BEFORE the chunk too
            por0 = SOILS[cfg.soil]["theta_s"]
            store_top_before = {f"{j},{i}": float(por0 * s0[-1, j, i] * cfg.thick_k()[-1] * self.area) for (j, i) in self.sump}
            store_col_before = {f"{j},{i}": float((por0 * s0[:-1, j, i] * cfg.thick_k()[:-1]).sum() * self.area) for (j, i) in self.sump}
        t0 = time.perf_counter()
        done = None
        for a in range(len(LADDER) + (1 if self.abort_rung else 0)):
            if a < len(LADDER):
                d0, tol, mf = ladder_settings(a, dt0, cfg.tol, cfg.maxfail, self.tol_factor)
            else:                                         # W4b-3b M51 rung 4: ResidualTol x 100, the baseline step and maxfail
                d0, tol, mf = rnd(dt0), 100.0 * float(cfg.tol) * float(self.tol_factor), cfg.maxfail
            for m in range(DUMP_RETRIES + 1):
                # the same rung with the first step x 0.8 per retry when ParFlow dumped before its last step (deviation 8)
                name = (f"c{self.k:04d}{tag}a{a}" if self.rej == 0 else f"c{self.k:04d}r{self.rej}{tag}a{a}") + (f"d{m}" if m else "")
                r = build_host_run(name, cfg, wd, ic=self.ic, stop=dt, dump=dt, dt0=max(rnd(d0 * 0.8 ** m), BASE), max_step=h_max,
                                   top=("const", -base), evap_pfb=ev, tol=tol, maxfail=mf,
                                   slopes="pfb" if cfg.uses_pfb_fields else "const", manning="pfb" if self.sump else "const",
                                   fbz_pfb=self.fbz, fbx_pfb=self.fbx, fby_pfb=self.fby, perm_pfb=self.perm_pfb, por_pfb=self.por_pfb)
                caught = None
                wl = dict(name=name, k=self.k, rej=self.rej, piece=piece, rung=a, retry=m, t=self.t, dt=float(dt))
                with _clean_argv(__file__):
                    if self.abort_rung:                   # W4b-3b M51 (§12-4): validated apart; only an evidenced solver abort is caught
                        errs = int(r.validate(working_directory=wd, enable_print=False))
                        if errs:                          # W4b-3c (b): an invalid deck is refused before it runs
                            self._log_work(dict(wl, outcome="invalid", validation_errors=errs))
                            raise RuntimeError(f"{name}: {errs} validation error(s); M51 refuses the deck (W4b-3c (b))")
                        try:
                            r.run(working_directory=wd, skip_validation=True)
                        except SystemExit as err:
                            caught = abort_evidence(wd, name, err, errs)
                            if not caught["eligible"]:
                                err.pf_deck, err.m51 = name, dict(caught)   # W4b-3c (b): the deck and the evidence travel with it
                                self._log_work(dict(wl, outcome="raised"))
                                raise
                    else:
                        try:
                            r.run(working_directory=wd)
                        except SystemExit as err:
                            err.pf_deck = name                    # W4b-3c (b): the deck travels with the exit
                            raise
                log = os.path.join(wd, f"{name}.out.log")
                if caught is not None:
                    self.caught_aborts.append(dict(caught, name=name, k=self.k, rej=self.rej, piece=piece, rung=a, retry=m))
                    self._log_work(dict(wl, outcome="caught_abort"))
                    break                                                   # the rung fails; no further dump retries at it
                if not pf_logs.phase_complete(log, dt):
                    self._log_work(dict(wl, outcome="failed"))
                    break                                                   # the next rung
                if pf_logs.dump_at(log, dt):
                    self._log_work(dict(wl, outcome="completed"))
                    done = (name, a, log)
                    break
                self._log_work(dict(wl, outcome="early_dump"))
                self.dump_near_misses.append((self.k, name, pf_logs.dump_time(log), float(dt)))
            if done is not None:
                break
        self.wall += time.perf_counter() - t0
        if done is None:
            raise RuntimeError(f"chunk {self.k} at t = {self.t:.5f} d stalled on every ladder rung")
        name, a, log = done
        self.attempts.append((self.k, a, rung_name(a)))
        if self.satur is None:
            # the first chunk: ParFlow's own frame 0 is the initial state; the analytic one must agree (M1)
            P0f, S0f, _, _ = read_frame(wd, name, 0)
            S_frame0, P_frame0 = storage_of(cfg, S0f), float(pond_of(P0f).sum() * self.area)
            self.ic_check = dict(storage_analytic=S_before, storage_frame0=S_frame0, pond_analytic=P_before, pond_frame0=P_frame0)
            if abs(S_frame0 - S_before) > 1e-6 * max(S_before, 1.0) or abs(P_frame0 - P_before) > 1e-9:
                raise RuntimeError(f"initial state: analytic storage {S_before!r} / pond {P_before!r} vs ParFlow frame 0 "
                                   f"{S_frame0!r} / {P_frame0!r}")
        P, S, O, E = read_frame(wd, name, 1, require_overland=True, require_evap=ev is not None)
        if ev is None:
            E = None                                  # only the field THIS run wrote is a meter
        self.press, self.satur = P, S
        self.pond = pond_of(P)
        over = float(O.sum())
        req_src = float(src.sum() * dt)
        req_field = req_src + float(dev.sum() * dt * self.area)      # everything in the EvapTrans field this chunk
        booked = applied_source_volume(cfg, E) if E is not None else 0.0   # per-layer corrected: what ParFlow applied
        if abs(booked - req_field) > 1e-8 * max(1.0, abs(req_field)):
            raise RuntimeError(f"chunk {self.k}: ParFlow applied {booked!r} m^3 of EvapTrans against {req_field!r} requested")
        self.runoff_out += over
        self.source_total += req_src
        self.source_booked += booked
        dS_ss = specific_storage_change(cfg, p0, s0, P, S)
        self.removed[:] = np.maximum(-top, 0.0) * dt * self.area           # what the net negative flux took
        self.inflow[:] = np.maximum(top, 0.0) * dt * self.area
        net_top_in = float(top.sum() * dt * self.area)
        row = ledger_row(net_top_in, req_src, self.storage() - S_before, self.pond_volume() - P_before, over)
        row.update(t0=self.t, dt=dt, attempt=a, source_booked=booked, chunk=self.k, base_rain=base, source_file=ev, name=name,
                   tol_used=float(tol), native=pf_logs.kinsol_native(pf_logs.kinsol_log_for(log)),   # W4b-1d-tol M19: the native solve's record
                   deviation_in=float(dev.sum() * dt * self.area), dS_ss=dS_ss, resid_ss=row["resid"] - dS_ss,
                   rejections=self.rej, p_top_min_sump=float(min((P[-1][c] for c in self.sump), default=float("nan"))))
        dry = [c for c in self.sump if top[c] < 0.0 and P[-1][c] <= 1e-9]
        row["dry_out"] = len(dry)
        row["pond_sump"] = [float(self.pond[c]) for c in self.sump]
        row["edge_out"] = ([float(v) for v in O[0, :, -1]] if cfg.contour      # W4b-1f: the contour plane's x = L edge, per row
                           else [float(v) for v in O[0, -1, :]])                # the y = W edge row per column (the lane meters)
        if cfg.velocities and self.sump:
            vel = read_velocities(wd, name, 1)
            self.vconv = vertical_convergence(cfg, vel[2])
            row["faces_top"] = {f"{j},{i}": v for (j, i), v in column_faces(cfg, vel, self.sump, top_only=True).items()}
            row["faces_col"] = {f"{j},{i}": v for (j, i), v in column_faces(cfg, vel, self.sump, top_only=False).items()}
            row["source_top"] = {f"{j},{i}": float(dev[j, i] * self.area) for (j, i) in self.sump}       # the drain/spill sink [m^3/d]
            row["source_col"] = {f"{j},{i}": (float((src[:, j, i][:-1]).sum()) if src.ndim == 3 else float(src[j, i])) for (j, i) in self.sump}
            por = SOILS[cfg.soil]["theta_s"]
            row["store_top"] = {f"{j},{i}": float(por * S[-1, j, i] * cfg.thick_k()[-1] * self.area) for (j, i) in self.sump}
            row["store_col"] = {f"{j},{i}": float((por * S[:-1, j, i] * cfg.thick_k()[:-1]).sum() * self.area) for (j, i) in self.sump}
            row["store_top_before"], row["store_col_before"] = store_top_before, store_col_before
        row["over_total"] = over
        row["sump_soil"] = self.sump_soil()                                  # soil water in the sump columns after the chunk
        row["dS_sump_soil"] = row["sump_soil"] - Q_before
        self.dry_out += len(dry)
        self.rows.append(row)
        self.ic = ("pfb", f"{name}.out.press.00001.pfb")
        self.dt0 = min(pf_logs.last_dt(log), dt)
        self.t += dt
        if advance:
            self.k += 1
        return row

    _M45_ADD = ("net_top_in", "source_in", "dS", "dPond", "overland_out", "resid", "source_booked", "deviation_in", "dS_ss", "resid_ss",
                "over_total", "dS_sump_soil")

    @staticmethod
    def _aggregate_pieces(p0, p1, dt):
        """§8-1: the coupled row of a two-piece chunk (W4b-2g: `_aggregate_all` of the two)."""
        return ParFlowHost._aggregate_all([p0, p1], dt)

    @staticmethod
    def _aggregate_all(ps, dt):
        """The coupled row of a pieced chunk (W4b-2u §8-1; W4b-2g §10-5 for m pieces): the additive terms summed in piece order; t0 from
        the first piece and dt the chunk's; the end state, the terminal face rates (`faces_top`, `faces_col`: rates at the chunk end, not
        integrals) and the native identity from the last piece; the before-storages from the first."""
        first, last = ps[0], ps[-1]
        agg = {kk: v_ for kk, v_ in last.items() if kk not in ("piece", "dry_out_piece")}
        for f in ParFlowHost._M45_ADD:
            v_ = first[f]
            for p_ in ps[1:]:
                v_ = v_ + p_[f]
            agg[f] = v_
        eo = [float(x) for x in first["edge_out"]]
        for p_ in ps[1:]:
            eo = [a_ + float(b_) for a_, b_ in zip(eo, p_["edge_out"])]
        agg["edge_out"] = eo
        agg["t0"], agg["dt"], agg["pieces"] = first["t0"], dt, [p_["name"] for p_ in ps]
        for f in ("store_top_before", "store_col_before"):
            if f in first:
                agg[f] = first[f]
        return agg

    def piece_lengths(self, dt):
        """W4b-2g §10-3: the pieces of a chunk of length dt [d] -- `restart_split` native runs by recursive halving on the base unit (n units
        into floor(n/2) and the rest; for 4 pieces each half again). One piece: [dt]."""
        if abs(rnd(dt) - dt) > 1e-12:
            raise ValueError(f"chunk length {dt!r} d is not a multiple of the base unit {BASE} (use host.quantize)")
        m = int(self.restart_split)
        n = int(round(dt / BASE))
        if n < m:
            raise ValueError(f"a chunk of {dt!r} d cannot be split into {m} native runs")
        units = [n]
        for _ in range({1: 0, 2: 1, 4: 2}[m]):
            units = [x for u_ in units for x in (u_ // 2, u_ - u_ // 2)]
        return [rnd(u_ * BASE) for u_ in units]

    def _run_split(self, dt, top_flux, sub_source, top_of_piece=None):
        """W4b-2u M45 (prereg 2026-11-12 §2.2, §9-3, §8-1), generalized in W4b-2g (§10-3, §10-4, §11-1): the chunk as m = restart_split native
        runs back to back, the pieces by recursive halving (n units into floor(n/2) and the rest, then each half again for m = 4), each from
        the previous piece's pressure output and printed last step, at the whole chunk's cap, with the same source rates; the top flux is
        `top_flux` for every piece (the restart mode) or top_of_piece(i, d_i, pond) (the refresh mode). Booked only when every piece
        succeeds: under M45 (m = 2, no callback, `atomic_all` False) a failure restores the chunk start when a piece was booked, as before;
        otherwise (W4b-2g) any failure restores it unconditionally. `rows` gets one coupled row (`_aggregate_all`); `piece_rows` gets every
        piece; `removed` and `inflow` are the pieces' integrals (each piece's in `removed_pieces` / `inflow_pieces`); `dry_out` counts the
        coarse end only."""
        pieces = self.piece_lengths(dt)
        m = len(pieces)
        if self.max_step_abs is not None:
            cap = float(self.max_step_abs)
        elif self.max_step_frac is not None:
            cap = rnd(dt * self.max_step_frac)
        else:
            cap = dt
        snap = self.snapshot()
        n_rows0, n_att0, dry0 = len(self.rows), len(self.attempts), self.dry_out
        removed, inflow = np.zeros_like(self.removed), np.zeros_like(self.inflow)
        rp, ip = [], []
        unconditional = bool(self.atomic_all or top_of_piece is not None or m != 2)
        try:                                              # the pieces, the aggregation and the booking are atomic (review 2026-11-12 §4)
            for i, d in enumerate(pieces):
                top_i = top_flux if top_of_piece is None else top_of_piece(i, d, self.pond.copy())
                self._run_native(d, top_i, sub_source, piece=i, h_cap=cap, advance=(i == len(pieces) - 1))
                removed += self.removed
                inflow += self.inflow
                rp.append(self.removed.copy())
                ip.append(self.inflow.copy())
            prs = self.rows[n_rows0:]
            att = self.attempts[n_att0:]
            if len(prs) != m or len(att) != m:
                raise RuntimeError(f"M45: {len(prs)} piece rows and {len(att)} attempts for one chunk of {m} pieces")
            for i, r_ in enumerate(prs):
                r_["piece"], r_["dry_out_piece"] = i, r_["dry_out"]
            agg = self._aggregate_pieces(prs[0], prs[1], dt) if m == 2 else self._aggregate_all(prs, dt)   # M45's seam kept at two pieces
            rung = max(a_[1] for a_ in att)
        except BaseException:
            if unconditional or len(self.rows) > n_rows0 or len(self.attempts) > n_att0:   # piece 0 (or more) was booked: roll back
                self.restore(snap, reason="m45_partial")
            raise
        del self.rows[n_rows0:]
        del self.attempts[n_att0:]
        self.removed[:] = removed
        self.inflow[:] = inflow
        self.removed_pieces, self.inflow_pieces = rp, ip
        self.dry_out = dry0 + int(prs[-1]["dry_out"])
        self.attempts.append((att[0][0], rung, rung_name(rung)))
        self.rows.append(agg)
        self.piece_rows.extend(prs)
        return agg

    def ledger(self):
        rows = self.rows
        tot = {k: float(sum(r[k] for r in rows)) for k in ("net_top_in", "source_in", "dS", "dPond", "overland_out", "resid",
                                                          "dS_ss", "resid_ss")}
        tot["source_booked"] = float(sum(r["source_booked"] for r in rows))
        tot["chunks"] = len(rows)
        tot["retried"] = int(sum(1 for (_, a, _) in self.attempts if a > 0))
        tot["dump_retries"] = len(self.dump_near_misses)
        tot["rejected"] = len(self.rejected_rows)
        tot["rejected_policy"] = int(sum(1 for r in self.rejected_reasons if r == "policy"))
        tot["rejected_feedback"] = int(sum(1 for r in self.rejected_reasons if r == "feedback"))
        tot["restores"] = dict(self.restores)
        tot["dry_out"] = self.dry_out
        tot["dS_sump_soil"] = float(sum(r["dS_sump_soil"] for r in rows))
        tot["p_top_min_sump"] = float(min((r["p_top_min_sump"] for r in rows), default=float("nan")))
        tot["wall_s"] = self.wall
        if self.restart_split > 1:                                  # W4b-2u M45 (m = 1: today's keys)
            tot["native_runs"] = len(self.piece_rows)
        return tot

    def save(self, path, **extra):
        np.savez(path, rows=json.dumps(self.rows), attempts=json.dumps(self.attempts), ledger=json.dumps(self.ledger()),
                 rejected_rows=json.dumps(self.rejected_rows), rejected_reasons=json.dumps(self.rejected_reasons), press=self.press,
                 dump_near_misses=json.dumps(self.dump_near_misses),
                 satur=self.satur if self.satur is not None else np.zeros(0), pond=self.pond,
                 **({} if self.restart_split == 1 else dict(piece_rows=json.dumps(self.piece_rows),          # W4b-2u M45
                                                            rejected_piece_rows=json.dumps(self.rejected_piece_rows))), **extra)


# ---- W4b M1: matched featureless controls and lane meters ---------------------------------------------

def drive_schedule(host, times, rain, sub_source=None):
    """Replay chunk boundaries `times` (the coupled run's `CouplerResult.times`) on `host` with the uniform rain
    `rain(t)` and no sump: the matched control (W4b prereg §2.4). Every chunk length is quantized by the host;
    the replayed boundaries must coincide with the originals to 1e-9 d (raise otherwise)."""
    times = np.asarray(times, float)
    if abs(host.t - times[0]) > 1e-12:
        raise ValueError(f"host at t = {host.t!r}, schedule starts at {times[0]!r}")
    rows = []
    for t0, t1 in zip(times[:-1], times[1:]):
        dt = host.quantize(t1 - t0)
        if abs((host.t + dt) - t1) > 1e-9:
            raise ValueError(f"schedule boundary {t1!r} not reproducible from {host.t!r} + {dt!r}")
        top = np.full((host.ny, host.nx), float(rain(host.t)))
        src = np.zeros((host.ny, host.nx)) if sub_source is None else sub_source(host.t)
        rows.append(host.run_chunk(dt, top, src))
    return rows


def lane_sum(rows, cols):
    """Cumulative edge-row overland outflow [m^3] over the listed columns from chunk rows (`edge_out`)."""
    cols = np.asarray(cols, int)
    return float(sum(sum(r["edge_out"][i] for i in cols) for r in rows))


def lane_series(rows, cols):
    """(chunk-end times, cumulative lane outflow) from chunk rows, starting at (0, 0)."""
    cols = np.asarray(cols, int)
    t = np.array([0.0] + [r["t0"] + r["dt"] for r in rows])
    v = np.concatenate([[0.0], np.cumsum([sum(r["edge_out"][i] for i in cols) for r in rows])])
    return t, v


def column_balance(rows, cell, sump_index=None, area=None):
    """The finite-volume balance of one sump cell's top cell and of its column (W4b-1b C3) from chunk rows that carry
    the face rates (`faces_top` / `faces_col`, at chunk ends), the applied sink/source and the stored water. Face
    volumes are trapezoids over successive chunk ends (an approximation of the same kind as the references' Manning
    meter); the residual = storage change - (faces + sources [+ for the top cell: the surface intake = rain in minus
    the pond change, which the velocity files do not carry]) is reported, not assumed zero. `sump_index` / `area`
    locate the cell in `pond_sump` for the surface term. Returns cumulative series per term and the residual."""
    key = f"{cell[0]},{cell[1]}"
    t = np.array([0.0] + [r["t0"] + r["dt"] for r in rows])
    out = {}
    for part, fk, sk, stk in (("top", "faces_top", "source_top", "store_top"), ("col", "faces_col", "source_col", "store_col")):
        faces = {f: np.array([0.0] + [r[fk][key][f] for r in rows]) for f in ("x_lo", "x_hi", "y_lo", "y_hi", "z_lo", "z_hi")}
        src = np.array([0.0] + [r[sk][key] for r in rows])
        store = np.array([rows[0].get(stk + "_before", {}).get(key, np.nan)] + [r[stk][key] for r in rows])
        cum = {}
        for f, v in faces.items():
            cum[f] = np.concatenate([[0.0], np.cumsum(0.5 * (v[1:] + v[:-1]) * np.diff(t))])
        cum["source"] = np.concatenate([[0.0], np.cumsum(src[1:] * np.diff(t))])          # the sink/source is a chunk constant
        cum["faces"] = sum(cum[f] for f in faces)
        cum["surface"] = np.zeros_like(t)
        if part == "top" and sump_index is not None and area is not None:
            rain_in = np.concatenate([[0.0], np.cumsum([r["base_rain"] * area * r["dt"] for r in rows])])
            pond = np.array([0.0] + [r["pond_sump"][sump_index] for r in rows]) * area
            cum["surface"] = rain_in - (pond - pond[0])
        dS = store - (store[0] if np.isfinite(store[0]) else store[1])       # from t = 0 when the pre-chunk store is known
        cum["dS"] = np.where(np.isnan(dS), 0.0, dS)
        cum["residual"] = cum["dS"] - cum["faces"] - cum["source"] - cum["surface"]
        cum["gross"] = np.concatenate([[0.0], np.cumsum(sum(np.abs(0.5 * (v[1:] + v[:-1])) for v in faces.values()) * np.diff(t))]) + np.abs(cum["source"])
        out[part] = cum
    out["t"] = t
    return out
