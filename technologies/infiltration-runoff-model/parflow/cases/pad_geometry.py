"""A0 outlet-pad construction geometry -- the SINGLE SOURCE OF TRUTH shared by the deck and the
analysis (design + registrations: docs/plans/2026-07-02-A0-conveyance-outlet-spike.md §2).

The conveyance archetype extends the tilted-V down-valley with three strips (diversion, kinematic
berm, outlet pad) so the catchment's overland exit (the spillway gap) and the trench's daylighted
discharge lane are spatially disjoint at the y=w_total edge row -- independently meterable per
column. Pure numpy; the deck emits ParFlow slope boxes from ``build`` and the analysis takes its
lane masks and metering-plane constants from the SAME call, so they cannot disagree.

Sign convention (deck idiom): a TopoSlopes value -s means the surface DESCENDS in +axis (kinematic
routing goes +axis); +s ascends (a wall -- kinematic flow cannot ascend any positive slope).
v1 passthrough: ``build(pad_on=False)`` changes nothing (the deck's v1 slope block is untouched).
"""
import numpy as np


def cols_in(x0, x1, nx, dx):
    """Column indices whose centers lie in [x0, x1] (center-in-box, the deck's por-mask idiom)."""
    cents = (np.arange(nx) + 0.5) * dx
    return np.flatnonzero((cents >= x0 - 1e-12) & (cents <= x1 + 1e-12))


def eff_width(x0, x1, nx, dx):
    """EFFECTIVE feature width [m] = (# columns whose centers fall in the box) * dx.

    The standing ruler (probe record §6): geometry quantization means the nominal width is not what
    the grid realizes; per-eff-width normalization is the default for any width-sensitive claim."""
    return float(cols_in(x0, x1, nx, dx).size * dx)


def monitor_cols(nx, gap_cols, trench_cols):
    """Everything that is neither spillway gap nor trench lane (must carry pad rain only)."""
    used = np.concatenate([np.asarray(gap_cols), np.asarray(trench_cols)])
    return np.setdiff1d(np.arange(nx), used)


def _check_multiple(value, quantum, what):
    if abs(value / quantum - round(value / quantum)) > 1e-9:
        raise ValueError(f"{what} = {value} does not tile at quantum {quantum}")


def build(nx, dy, l=3.0, xc=None, sx=0.05, sy=0.02, w_catch_total=4.0,
          pad_on=False, pad_len=0.6, div_len=0.2, berm_len=0.2, berm_sy=0.05,
          pad_sy=0.02, gap_w=0.5, gap_side="left"):
    """Construction table: strips, ParFlow slope boxes, lane masks, metering-plane constants.

    ``w_catch_total`` is the v1 domain length (4.0 m); in pad mode the V catchment is shortened by
    the diversion strip so catchment+diversion+berm+pad tile [0, w_total]. All strip boundaries
    must land on row faces (raise otherwise -- no silent quantization; standing rule 2)."""
    dx = l / nx
    xc = l / 2.0 if xc is None else xc
    if not pad_on:
        return dict(pad_on=False, w_total=w_catch_total, ny_total=int(round(w_catch_total / dy)),
                    strips=[], slope_x_boxes=[], slope_y_boxes=[],
                    default_sx=None, default_sy=None,
                    meter_jpair=None, meter_sy_pair=None, meter_delev=None, gap_cols=None)

    for v, what in ((div_len, "div_len"), (berm_len, "berm_len"), (pad_len, "pad_len")):
        _check_multiple(v, dy, what)
    _check_multiple(gap_w, dx, "gap_w")

    y_catch = w_catch_total - div_len            # V catchment ends where the diversion strip starts
    _check_multiple(y_catch, dy, "catchment length")
    y_div, y_berm = w_catch_total, w_catch_total + berm_len
    w_total = y_berm + pad_len
    strips = [("catchment", 0.0, y_catch), ("diversion", y_catch, y_div),
              ("berm", y_div, y_berm), ("pad", y_berm, w_total)]

    if gap_side == "left":
        gx0, gx1 = 0.0, gap_w                    # spillway gap columns
        mx0, mx1 = gap_w, l                      # the diverted/bermed main span
        div_sx = +sx                             # descends in -x -> routes toward the left gap
    elif gap_side == "right":
        gx0, gx1 = l - gap_w, l
        mx0, mx1 = 0.0, l - gap_w
        div_sx = -sx                             # descends in +x -> routes toward the right gap
    else:
        raise ValueError(f"gap_side must be left|right, got {gap_side!r}")

    slope_x_boxes = [("catch_left", 0.0, xc, 0.0, y_catch, -sx),
                     ("catch_right", xc, l, 0.0, y_catch, +sx),
                     ("div_main", mx0, mx1, y_catch, y_div, div_sx)]
    # the pad has its OWN grade (iteration 2, doc §11): the trench daylights at a downhill bank --
    # pad_sy > sy gives the outlet head room below the catchment-end surface (the iter-1 pinning fix)
    slope_y_boxes = [("div_main", mx0, mx1, y_catch, y_div, 0.0),
                     ("berm_main", mx0, mx1, y_div, y_berm, +berm_sy),
                     ("pad_all", 0.0, l, y_berm, w_total, -pad_sy)]

    # metering plane: the y-face between the (last) berm row and the first pad row -- everything
    # crossing it can only daylight on the pad. Piecewise-planar terrain => the elevation step
    # between the two cell CENTERS is the half-cell integral of each side's local slope.
    j_berm_last = int(round(y_berm / dy)) - 1
    meter_jpair = (j_berm_last, j_berm_last + 1)
    meter_sy_pair = (+berm_sy, -pad_sy)
    meter_delev = 0.5 * dy * (+berm_sy) + 0.5 * dy * (-pad_sy)

    return dict(pad_on=True, w_total=w_total, ny_total=int(round(w_total / dy)), strips=strips,
                slope_x_boxes=slope_x_boxes, slope_y_boxes=slope_y_boxes,
                default_sx=0.0, default_sy=-sy,
                meter_jpair=meter_jpair, meter_sy_pair=meter_sy_pair, meter_delev=meter_delev,
                gap_cols=cols_in(gx0, gx1, nx, dx))
