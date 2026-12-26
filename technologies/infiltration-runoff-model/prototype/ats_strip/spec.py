"""The sloped strip in ATS (step 1: the outside check of the strip of registration d4df945): the case's parameters,
geometry, rain, start and observations, in one place for the generator and the reader. Pure numpy: used on the host and in
the ATS container. The unit mesh and the curves are imported from ../unit2d (mesh.py, curves.py). The storm's values are
those of case.STORMS['long'] (tested; case.py is not imported here because it needs the solver).

Frames: x down the slope and z up from the base are the in-house coordinates. ATS gets them rotated by asin(S) about y
(X = x C + z S, Z = z C - x S), so that Z is the elevation and gravity stays standard. ATS flattens the surface mesh: the
surface cells keep X and y, so their area is the horizontal projection (x C per m of slope) and their slope is S / C."""
import dataclasses
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "unit2d"))
import curves as cv  # noqa: E402
import mesh as ms  # noqa: E402

S = 0.1
C = float(np.sqrt(1.0 - S * S))
Z_TABLE, X_TABLE = 0.35, 4.5
H = 3.0
SOILS = dict(loam=cv.LOAM, clay=cv.CLAY)
FILL = cv.FILL
SS = cv.SS
N_MAN = 0.05                                                     # Manning n [s m^-1/3]
STORM = [("storm", 0.5, 0.6), ("rec", 0.0, 0.3)]                 # (name, rain [m/d] on the slope length, duration [d])
T_STORM, T_END = 51840.0, 77760.0                                # the reading times [s]
T_RAIN_OFF = 51840.000001                                        # the table's switch, after the step that ends at 0.6 d
RHO, G, MU, PATM = 997.0, 9.80665, 8.9e-4, 101325.0
NM = 55347.3783                                                  # molar density of water [mol/m^3]
KR = ("upwind with Darcy flux", "arithmetic mean")
PRECON = ("block ilu", "amesos: klu")                            # solver settings; the first of each is the one in use
PARTITIONER = ("", "metis")                                      # "": ATS's own default


@dataclasses.dataclass(frozen=True)
class Spec:
    soil: str
    level: int = 1
    n_units: int = 9
    features: bool = True
    nltol: float = 1e-6
    kr: str = KR[0]
    max_dt: float = 43.2                                         # [s] = 0.0005 d
    precon: str = PRECON[0]
    min_its: int = 7                                             # the step grows below this Newton count
    partitioner: str = PARTITIONER[0]
    kr_smooth: float = 0.0                                       # saturation width below 1 with a spline on kr

    def __post_init__(self):
        if self.soil not in SOILS or self.level not in (0, 1, 2) or not 1 <= self.n_units <= 9 or self.kr not in KR \
                or not self.nltol > 0 or not self.max_dt > 0 or self.precon not in PRECON \
                or not 0 < self.min_its < 18 or self.partitioner not in PARTITIONER \
                or not 0.0 <= self.kr_smooth <= 1e-3:                           # min_its: below the input's max, 18
            raise ValueError(f"outside the case: {self}")

    def to_dict(self):
        return dataclasses.asdict(self)

    @classmethod
    def from_dict(cls, d):
        return cls(**d)


def unit_mesh(s):
    return ms.family("F", s.level)


def xe_strip(s):
    """The strip's x lines (in-house x): the unit's lines, n times."""
    return np.concatenate([[0.0], np.cumsum(np.tile(unit_mesh(s).dx, s.n_units))])


def dz_top_down(s):
    return unit_mesh(s).dz[::-1].copy()


def material_table(s):
    """(layers from the top, columns) of element block ids: the soil of unit k 10000 + k, its fill 20000 + k."""
    u = unit_mesh(s)
    unit = np.zeros((u.nz, u.nx), int) + 10000
    if s.features:
        unit[u.fill_mask()] = 20000
    return np.concatenate([unit[::-1] + k for k in range(s.n_units)], axis=1)


def rotate(x, z):
    x, z = np.asarray(x, float), np.asarray(z, float)
    return x * C + z * S, z * C - x * S


def surface_X(x):
    """The flattened surface's X of the in-house x."""
    return np.asarray(x, float) * C + H * S


def rain_table(s):
    """x and y of the tabular source [s, m/s]. The rate is over the flattened surface's area, 1/C of the in-house rate, so
    that the volume is the in-house one."""
    rate = STORM[0][1] / 86400.0 / C
    return [0.0, T_RAIN_OFF], [rate, 0.0]


def rain_total_m3(s):
    """Per m of channel width: the in-house rain, rate x duration x slope length."""
    return sum(r * d for _n, r, d in STORM) * s.n_units


def pressure(s, Z):
    """The start [Pa]: a level table, the constant potential of case.initial_state with the anchor last_nine."""
    phi = Z_TABLE * C - X_TABLE * S + (9 - s.n_units) * S
    return PATM + RHO * G * (phi - np.asarray(Z, float))


def base_cells(s, k):
    """The rotated centroids of unit k's two psi_b cells."""
    u = unit_mesh(s)
    z = u.zc[u.fill_layers()[0]]
    return [rotate(u.xc[i] + k, z) for i in u.base_center_cols()]


def psi_half(s):
    u = unit_mesh(s)
    return 0.5 * float(u.dz[u.fill_layers()[0]])


def surface_boxes(s):
    """name -> (low, high) of the 2-D boxes on the flattened surface (X, y)."""
    xe = xe_strip(s)
    nxu = unit_mesh(s).nx
    eps = 1e-6

    def box(x0, x1):
        return [float(surface_X(x0)), 0.0], [float(surface_X(x1)), 1.0]

    def line(x):
        X = float(surface_X(x))
        return [X - eps, -eps], [X + eps, 1.0 + eps]

    out = {}
    for k in range(s.n_units):
        out[f"surf_unit_{k}"] = box(k, k + 1)
        out[f"surf_fill_{k}"] = box(k + ms.X_WALL0, k + ms.X_WALL1)
    for k in range(1, s.n_units):
        out[f"surf_plane_{k}"] = line(k)
    out["surface outlet"] = line(s.n_units)
    X = float(surface_X(0.5 * (xe[-2] + xe[-1])))
    assert len(xe) == nxu * s.n_units + 1
    out["surf_last"] = ([X - 1e-4, 0.0], [X + 1e-4, 1.0])
    return out


def psi_boxes(s):
    out = {}
    if not s.features:
        return out
    for k in range(s.n_units):
        for name, (X, Z) in zip((f"psi_a_{k}", f"psi_b_{k}"), base_cells(s, k)):
            out[name] = ([float(X) - 1e-4, 0.0, float(Z) - 1e-4], [float(X) + 1e-4, 1.0, float(Z) + 1e-4])
    return out


def _obs(name, variable, region, reduction="extensive integral", location="cell", integrated=False, norm=None,
         modifier=None):
    return dict(name=name, variable=variable, region=region, reduction=reduction, location=location,
                integrated=integrated, norm=norm, modifier=modifier)


def observables(s):
    """ATS's observed quantities, one column each in obs.dat, a row per accepted step. A time-integrated column holds the
    step's increment (rate at the step's end x dt, the scheme's own flux); the others hold the state at the step's end.
    norm 'outward': the face's outward normal; a region's name: outward from that region."""
    o = [_obs("rain", "surface-water_source", "surface domain", "integral", integrated=True)]
    one = "1.0 + 0.0*t"
    counts = []
    for k in range(s.n_units):
        ex = "surface-surface_subsurface_flux"
        o += [_obs(f"top_unit_{k}", ex, f"surf_unit_{k}", integrated=True),
              _obs(f"top_fill_{k}", ex, f"surf_fill_{k}", integrated=True)]
        counts += [(f"n_surf_unit_{k}", "surface-water_content", f"surf_unit_{k}", "cell"),
                   (f"n_surf_fill_{k}", "surface-water_content", f"surf_fill_{k}", "cell"),
                   (f"n_soil_{k}", "water_content", f"soil_{k}", "cell")]
        o.append(_obs(f"wc_soil_{k}", "water_content", f"soil_{k}"))
        o.append(_obs(f"swc_{k}", "surface-water_content", f"surf_unit_{k}"))
        if k > 0:
            o.append(_obs(f"pass_{k}", "surface-water_flux", f"surf_plane_{k}", location="face", integrated=True,
                          norm=f"surf_unit_{k - 1}"))
            counts.append((f"n_plane_{k}", "surface-water_flux", f"surf_plane_{k}", "face"))
        if not s.features:
            continue
        for part, reg in (("wall", f"walls_{k}"), ("base", f"base_{k}")):
            for way, f in (("out", "max(t,0.0)"), ("in", "max(-t,0.0)")):
                o.append(_obs(f"{part}_{way}_{k}", "water_flux", reg, location="face", integrated=True,
                              norm=f"fill_{k}", modifier=f))
            counts.append((f"n_{part}s_{k}" if part == "wall" else f"n_{part}_{k}", "water_flux", reg, "face"))
        o += [_obs(f"wc_fill_{k}", "water_content", f"fill_{k}"),
              _obs(f"sat_fill_{k}", "saturation_liquid", f"fill_{k}", "integral"),
              _obs(f"psi_a_{k}", "pressure", f"psi_a_{k}", "point"),
              _obs(f"psi_b_{k}", "pressure", f"psi_b_{k}", "point")]
        counts += [(f"n_fill_{k}", "water_content", f"fill_{k}", "cell"),
                   (f"n_psi_a_{k}", "pressure", f"psi_a_{k}", "cell"),
                   (f"n_psi_b_{k}", "pressure", f"psi_b_{k}", "cell")]
    counts.append(("n_outlet", "surface-water_flux", "surface outlet", "face"))
    o += [_obs("outlet", "surface-water_flux", "surface outlet", location="face", integrated=True, norm="outward"),
          _obs("wc_total", "water_content", "computational domain"),
          _obs("swc_total", "surface-water_content", "surface domain"),
          _obs("h_out", "surface-ponded_depth", "surf_last", "point"),
          _obs("qrate_out", "surface-water_flux", "surface outlet", location="face", norm="outward"),
          _obs("area_surf", "surface-cell_volume", "surface domain"),
          _obs("slope_mean", "surface-slope_magnitude", "surface domain", "average"),
          _obs("slope_min", "surface-slope_magnitude", "surface domain", "minimum"),
          _obs("slope_max", "surface-slope_magnitude", "surface domain", "maximum")]
    o += [_obs(n, v, r, location=loc, modifier=one) for n, v, r, loc in counts]
    return o


def expected_counts(s):
    """The number of entities each count column must give."""
    u = unit_mesh(s)
    nfc, nfl = len(u.fill_cols()), len(u.fill_layers())
    out = dict(n_outlet=1)
    for k in range(s.n_units):
        out.update({f"n_surf_unit_{k}": u.nx, f"n_surf_fill_{k}": nfc,
                    f"n_soil_{k}": u.ncell - (nfc * nfl if s.features else 0)})
        if k > 0:
            out[f"n_plane_{k}"] = 1
        if s.features:
            out.update({f"n_walls_{k}": 2 * nfl, f"n_base_{k}": nfc, f"n_fill_{k}": nfc * nfl,
                        f"n_psi_a_{k}": 1, f"n_psi_b_{k}": 1})
    return out
