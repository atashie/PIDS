"""V1 standalone rungs (plan §5): build a network from a reference run's metadata, force it with the
run's own net intake, and compare its outfall delivery with the banked meter.

Reads the small npz files W0 archives in validation/sanity/reference_series/ (extract_reference_series.py).
Modeling choices declared here (and in the W1 record) BEFORE the series exist:

  * Chain: one channel segment per grid row the trench occupies (feat_box y-extent), length DY,
    width = eff_width, fill depth D = feat_box z-extent, bed = terrain-following surface - D along
    the valley line (surface falls at slope_y; the toe-drop row is lowered by toe_drop).
  * Drainable porosity n_f = feat_porosity * (1 - S_vessel(t=0)): the record's theta-measured rule
    (drainable storage is measured, not nominal); the run's own antecedent saturation is used.
  * Forcing: the run's intake_cum (vessel rise + metered delivery) differentiated on the frame
    axis and spread UNIFORMLY per unit length over the chain (uniform contributing width along a
    tilted-V valley line). Registered sensitivity: proportional-to-row-rain weighting.
  * fo6/fo7 outfall (toe drop): FreeOutfall over the dropped row, z_out = that row's bed, L_end = DY.
  * fo9 (one row short of the drop): FreeOutfall through a clay plug, K = K_s,soil (saturated).
    EXPECTED to overshoot the banked 0.002x: the plug's unsaturated k_r is W2's leg, not W1's.
  * A2/B' pad construction: the chain runs through the berm row; the outfall is the pad daylight:
    z_out = the pad's mean surface elevation, L_end = DY, K = K_f (the record: the pad-reach vessel
    head pins at its daylight elevation).
"""
import os

import numpy as np

from .geometry import Segment
from .graph import Network
from .outlets import FreeOutfall
from .solver import NetworkSolver

DEFAULT_ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                             "..", "..", "validation", "sanity", "reference_series"))


def load_series(key, root=None):
    p = os.path.join(root or DEFAULT_ROOT, f"{key}.npz")
    if not os.path.exists(p):
        return None
    with np.load(p, allow_pickle=False) as z:
        return {k: z[k] for k in z.files}


def _f(s, k):
    return float(np.asarray(s[f"meta_{k}"]))


def surface_profile(s):
    """Surface elevation along the valley line per row (terrain-following grid), rows head -> toe."""
    y = np.asarray(s["meta_y"], float)
    H = _f(s, "domain_h") if "meta_domain_h" in s else _f(s, "H")
    sy = _f(s, "slope_y")
    z = H - sy * (y - y[0])
    if bool(np.asarray(s.get("meta_pad_on", False))):
        # pad construction: catchment at -sy, diversion flat, berm +berm_sy, pad -pad_sy (pad_geometry.build)
        names = [str(n) for n in np.asarray(s["meta_strips_names"])] if "meta_strips_names" in s else []
        y0s = np.asarray(s.get("meta_strips_y0", []), float)
        y1s = np.asarray(s.get("meta_strips_y1", []), float)
        dy = _f(s, "dy")
        z = np.empty_like(y)
        zc = H
        slopes = {"catchment": -sy, "diversion": 0.0, "berm": +_f(s, "berm_sy"), "pad": -_f(s, "pad_sy")}
        # integrate the piecewise-planar surface at cell centres
        zprev, yprev = H + 0.5 * sy * dy, 0.0
        for j, yj in enumerate(y):
            strip = None
            for n, a, b in zip(names, y0s, y1s):
                if a - 1e-12 <= yj <= b + 1e-12:
                    strip = n
            sl = slopes.get(strip, -sy)
            z[j] = zprev + sl * (yj - yprev)
            zprev, yprev = z[j], yj
    toe = _f(s, "toe_drop") if "meta_toe_drop" in s else 0.0
    if toe > 0:
        rows = int(np.asarray(s["meta_toe_rows"])) if "meta_toe_rows" in s else 1
        for k in range(rows):
            z[-1 - k] -= toe * (rows - k) / rows
    return z


def face_jump(sa, sb, dl):
    """ParFlow's terrain-following zero-flux pressure jump across a lateral face (W4b-1c §0): the elevation rise from
    a cell of slope sa to its neighbour of slope sb, dl apart = dl (sin a + sin b)/(cos a + cos b)."""
    ta, tb = np.arctan(float(sa)), np.arctan(float(sb))
    return float(dl) * (np.sin(ta) + np.sin(tb)) / (np.cos(ta) + np.cos(tb))


def surface_profile_discrete(s):
    """W4b-1c §2.2: the along-line surface elevation per row as the discrete reference holds it -- the face rule
    applied to the rows' y-slopes (the valley grade, the toe rows' drop), from the same start as `surface_profile`.
    The toe row falls dy (sin a + sin b)/(cos a + cos b) below its neighbour (0.11875 m for 0.02 | 1.75 over 0.2),
    not the nominal drop; the plain rows match `surface_profile` to 1e-5."""
    y = np.asarray(s["meta_y"], float)
    H = _f(s, "domain_h") if "meta_domain_h" in s else _f(s, "H")
    sy = _f(s, "slope_y"); dy = _f(s, "dy")
    if bool(np.asarray(s.get("meta_pad_on", False))):
        raise NotImplementedError("the discrete profile is registered for the FO family (W4b-1c §2.2)")
    slopes = np.full(y.size, -sy)
    toe = _f(s, "toe_drop") if "meta_toe_drop" in s else 0.0
    if toe > 0:
        rows = int(np.asarray(s["meta_toe_rows"])) if "meta_toe_rows" in s else 1
        slopes[y.size - rows:] = -toe / (rows * dy)
    z = np.empty(y.size)
    z[0] = H + 0.5 * face_jump(slopes[0], slopes[0], dy)
    for j in range(1, y.size):
        z[j] = z[j - 1] + face_jump(slopes[j - 1], slopes[j], dy)
    return z


def build_fo_network(s, profile="continuous"):
    """Channel chain + toe outfall for the FO family (fo6/fo7/fo9 constructions). `profile="discrete"` (W4b-1c §2.2):
    the beds from the face-rule profile and the open toe's lip at the toe row's TOP-CELL CENTRE (ParFlow's ponding
    datum, z_toe - dz/2) instead of its bed."""
    y = np.asarray(s["meta_y"], float)
    dy = _f(s, "dy")
    fb = np.asarray(s["meta_feat_box"], float)
    rows = np.flatnonzero((y >= fb[2] - 1e-12) & (y <= fb[3] + 1e-12))
    if profile not in ("continuous", "discrete"):
        raise ValueError("profile must be continuous|discrete")
    z_surf = surface_profile(s) if profile == "continuous" else surface_profile_discrete(s)
    D = fb[5] - fb[4]
    w = _f(s, "eff_width")
    por_f = _f(s, "feat_porosity")
    S0 = float(np.asarray(s["vessel_S"])[0])
    n_f = por_f * (1.0 - S0)
    K_f = _f(s, "feat_Ks")
    toe = _f(s, "toe_drop") if "meta_toe_drop" in s else 0.0
    ny = y.size
    # chain = trench rows that are NOT the dropped row (the dropped row is the outfall)
    dropped = ny - 1 if toe > 0 else None
    chain_rows = [j for j in rows if j != dropped]
    segs = [Segment(sid=j, kind="channel", L=dy, w=w, D=D, z_bed=z_surf[j] - D, n_f=n_f, K_f=K_f)
            for j in chain_rows]
    net = Network(segs)
    for a, b in zip(chain_rows, chain_rows[1:]):
        net.connect(a, b, L=dy)
    end = chain_rows[-1]
    if dropped is not None:
        if dropped in rows:                            # fill continues into the dropped row: open toe
            lip = D if profile == "continuous" else 0.5 * _f(s, "dz")
            net.add_outlet(end, FreeOutfall(z_out=z_surf[dropped] - lip, L_end=dy))
        else:                                          # fo9: the dropped row is soil -> a plug
            K_soil = _f(s, "Ks")
            net.add_outlet(end, FreeOutfall(z_out=z_surf[dropped] - D, L_end=(dropped - end) * dy,
                                            K=K_soil))
    return net, chain_rows


def build_pad_network(s):
    """Channel chain through the berm row + pad-daylight outfall for the A2/B' construction."""
    y = np.asarray(s["meta_y"], float)
    dy = _f(s, "dy")
    fb = np.asarray(s["meta_feat_box"], float)
    rows = np.flatnonzero((y >= fb[2] - 1e-12) & (y <= fb[3] + 1e-12))
    z_surf = surface_profile(s)
    D = fb[5] - fb[4]
    w = _f(s, "eff_width")
    por_f = _f(s, "feat_porosity")
    S0 = float(np.asarray(s["vessel_S"])[0])
    n_f = por_f * (1.0 - S0)
    K_f = _f(s, "feat_Ks")
    jp = np.asarray(s["meta_meter_jpair"], int)
    chain_rows = [j for j in rows if j <= jp[0]]
    segs = [Segment(sid=j, kind="channel", L=dy, w=w, D=D, z_bed=z_surf[j] - D, n_f=n_f, K_f=K_f)
            for j in chain_rows]
    net = Network(segs)
    for a, b in zip(chain_rows, chain_rows[1:]):
        net.connect(a, b, L=dy)
    end = chain_rows[-1]
    if end == jp[0]:                                  # trench reaches the meter: daylight on the pad
        pad_rows = np.arange(jp[1], y.size)
        net.add_outlet(end, FreeOutfall(z_out=float(z_surf[pad_rows].mean()), L_end=dy))
    else:                                             # amputated (sb3): ends in soil before the berm
        K_soil = _f(s, "Ks")
        net.add_outlet(end, FreeOutfall(z_out=float(z_surf[jp[1]:].mean()), L_end=(jp[0] - end + 1) * dy,
                                        K=K_soil))
    return net, chain_rows


def intake_rate_fn(s, n_segments):
    """Uniform-per-segment inflow rate from the run's intake_cum series (piecewise-linear)."""
    t = np.asarray(s["times"], float)
    cum = np.asarray(s["intake_cum"], float)
    rate = np.gradient(cum, t)
    rate = np.maximum(rate, 0.0)

    def fn(tt):
        r = float(np.interp(tt, t, rate))
        return np.full(n_segments, r / n_segments)
    return fn


def run_reference(s, family, dt=None):
    net, rows = (build_fo_network if family == "fo" else build_pad_network)(s)
    t = np.asarray(s["times"], float)
    dt = dt or float(np.min(np.diff(t))) / 20.0
    inflow = intake_rate_fn(s, net.n)
    res = NetworkSolver(net).run(np.zeros(net.n), t_end=float(t[-1]), dt=dt, inflow=inflow)
    V_model = np.interp(t, res.times, res.V.sum(axis=1))
    out = dict(cq_model=float(res.outlet_cum[-1].sum()), cq_ref=float(np.asarray(s["cq"])),
               s_drain_ref=float(np.asarray(s["s_drain"])), V_max_model=float(net.V_max().sum()),
               overflow_model=float(res.overflow_cum[-1].sum()),
               vessel_rms=float(np.sqrt(np.mean((V_model - np.asarray(s["vessel_V"], float)) ** 2))),
               ledger_rel=float(res.ledger.residual_rel()), n_segments=net.n, rows=rows)
    out["ratio_model"] = out["cq_model"] / out["s_drain_ref"]
    out["ratio_ref"] = out["cq_ref"] / out["s_drain_ref"]
    return out, res
