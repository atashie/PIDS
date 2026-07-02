"""Host-side analysis for the ParFlow PIDS trench workflow (see the design doc, rev. 2).

The deck (``feature_trench_tiltedv.py``) only RUNS + SAVES raw fields to ``.npz``; ALL partition /
edge-flux / delta / gate logic lives here so the load-bearing math is unit-tested
(``test_feature_analysis.py``). Nothing here imports ParFlow -- pure numpy over the saved arrays.

Metric structure (Codex rev. 2):
  * PRIMARY (robust)   -- lumped outlet fraction total_out/cum_rain (``partition``).
  * HEADLINE (gated)   -- overland runoff via a DIRECT Manning edge-flux at the y=W outlet
                          (``overland_edge_flux``), reportable only if ``gate_edgeflux`` passes.
  * CROSS-CHECK (diag) -- difference-of-runs overland/GW split (``difference_of_runs``).
"""
import numpy as np

SECONDS_PER_DAY = 86400.0


# ---------------------------------------------------------------------------
# Direct Manning edge-flux overland reconstruction (the load-bearing piece)
# ---------------------------------------------------------------------------
def manning_outflow_rate(d_row, slope, n_pf, dx):
    """Volumetric overland outflow rate across one edge row [m^3/day].

    ParFlow kinematic OverlandFlow (Kollet & Maxwell 2006): flux per unit width =
    (sqrt(|S|)/n) * d^(5/3). Summed over the edge's x-cells (width dx each) -> volumetric rate.
    ``n_pf`` is Manning's n already in ParFlow day-units (n_SI / 86400).
    """
    d_row = np.asarray(d_row, float)
    return float(np.sum((np.sqrt(slope) / n_pf) * np.power(d_row, 5.0 / 3.0)) * dx)


def cumulative_edge_flux(d_outlet_series, times, slope, n_pf, dx):
    """Time-integrated overland volume [m^3] at an outlet edge, via the trapezoid rule.

    ``d_outlet_series`` is (nt, nx) ponding depth at the outlet row per frame; ``times`` is (nt,).
    Returns the cumulative volume series (nt,), starting at 0.
    """
    d_outlet_series = np.asarray(d_outlet_series, float)
    times = np.asarray(times, float)
    rate = np.array([manning_outflow_rate(d_outlet_series[t], slope, n_pf, dx)
                     for t in range(d_outlet_series.shape[0])])
    cum = np.zeros_like(rate)
    for i in range(1, rate.size):
        cum[i] = cum[i - 1] + 0.5 * (rate[i] + rate[i - 1]) * (times[i] - times[i - 1])
    return cum


def overland_edge_flux(times, press, slope_y, n_man_si, dx):
    """Cumulative overland outflow [m^3] off the y=W surface edge, from the pressure field.

    Uses d = max(psi_top, 0) at the TOP-z / OUTLET-y (last indices of z and y). Converts Manning's
    n from SI to ParFlow day-units internally. Returns the cumulative series (nt,).
    """
    press = np.asarray(press, float)
    n_pf = n_man_si / SECONDS_PER_DAY
    d_top = np.maximum(press[:, -1, :, :], 0.0)   # (nt, ny, nx) top-cell ponding depth
    d_outlet = d_top[:, -1, :]                    # (nt, nx) at the y=W outlet row
    return cumulative_edge_flux(d_outlet, times, slope_y, n_pf, dx)


# ---------------------------------------------------------------------------
# Partition (lumped, robust) + difference-of-runs cross-check + deltas
# ---------------------------------------------------------------------------
def partition(times, press, theta, dx, dy, dz, rate, storm_dur, dz_scale=None):
    """Lumped water-budget partition from a run's fields. total_out is the DEFINING IDENTITY
    (rain - dSoil - dPond), robust but not an independent check (see gate_edgeflux for that).
    ``dz_scale`` (per-z-layer multiplier, k=0 bottom) weights the W_soil volume integral for
    variable-dz (near-surface) grids; None -> uniform."""
    times = np.asarray(times, float)
    press = np.asarray(press, float)
    theta = np.asarray(theta, float)
    cell_area = dx * dy
    nz, ny, nx = press.shape[1], press.shape[2], press.shape[3]
    dzs = np.ones(nz) if dz_scale is None else np.asarray(dz_scale, float)
    W_soil = (theta.sum(axis=(2, 3)) * dzs[None, :]).sum(axis=1) * (dx * dy * dz)   # dz-weighted volume
    d_top = np.maximum(press[:, -1, :, :], 0.0)
    pond = d_top.sum(axis=(1, 2)) * cell_area
    top_area = (nx * dx) * (ny * dy)
    cum_rain = rate * top_area * np.minimum(times, storm_dur)
    soil_storage_change = float(W_soil[-1] - W_soil[0])
    pond_change = float(pond[-1] - pond[0])
    total_out = float(cum_rain[-1] - soil_storage_change - pond_change)
    frac = total_out / cum_rain[-1] if cum_rain[-1] > 0 else float("nan")
    return dict(cum_rain=float(cum_rain[-1]), soil_storage_change=soil_storage_change,
                pond_change=pond_change, total_out=total_out, frac=frac)


def difference_of_runs(full, nogw):
    """Overland/GW split by difference of runs (DIAGNOSTIC only -- see the design doc rev. 2 caveat).
    overland ~= total_out(NOGW, overland-only); gw ~= total_out(FULL) - total_out(NOGW)."""
    overland = nogw["total_out"]
    return dict(overland=overland, gw=full["total_out"] - overland)


def feature_delta(base, feat):
    """Feature - baseline deltas. Lumped (robust) + overland (edge-flux, gated)."""
    d_overland = feat["overland_edge"] - base["overland_edge"]
    return dict(
        d_lumped_frac_pp=(feat["frac"] - base["frac"]) * 100.0,
        d_overland=d_overland,
        d_overland_frac_pp=d_overland / base["cum_rain"] * 100.0,
        d_soil_storage=feat.get("soil_storage_change", float("nan")) - base.get("soil_storage_change", float("nan")),
    )


# ---------------------------------------------------------------------------
# Gates
# ---------------------------------------------------------------------------
def gate_edgeflux(nogw, tol_pp=1.0):
    """G-edgeflux: the reconstructed overland edge-flux must close to the overland-only NOGW
    total_out within tol_pp (percentage points of cum_rain). Returns (passed, err_pp)."""
    err_pp = abs(nogw["overland_edge"] - nogw["total_out"]) / nogw["cum_rain"] * 100.0
    return (err_pp <= tol_pp, err_pp)


# ---------------------------------------------------------------------------
# Feature-zone porosity correction (E1-verification finding, 2026-07-02)
# ---------------------------------------------------------------------------
FEAT_POROSITY_LEGACY = 0.43   # every v1 run used the coarse-sand fill (deck FEATURE dict theta_s)


def corrected_theta(npz):
    """theta with per-cell porosity inside the feature box.

    v1 npzs saved theta = matrix_theta_s * S EVERYWHERE, overstating water inside the fill
    (porosity 0.43 vs clay 0.459) and biasing the trench delta ~1 pp toward more runoff cut.
    Legacy npzs (no ``theta_percell`` flag): rescale in-box theta by feat_porosity/matrix_porosity.
    Fixed-deck npzs carry ``theta_percell=True`` and pass through untouched. Cell membership is by
    center-in-box (matching ParFlow's geometry assignment; all current runs use full-depth trenches,
    so the z mask is trivially all-true and the uniform-z ``z`` centers stored in zg npzs are moot).
    """
    theta = np.asarray(npz["theta"], float)
    if not bool(np.asarray(npz["feature_on"])):
        return theta
    if "theta_percell" in npz and bool(np.asarray(npz["theta_percell"])):
        return theta
    por_m = float(np.asarray(npz["porosity"]))
    por_f = float(np.asarray(npz["feat_porosity"])) if "feat_porosity" in npz else FEAT_POROSITY_LEGACY
    fb = np.asarray(npz["feat_box"], float)
    x, y, z = (np.asarray(npz[k], float) for k in ("x", "y", "z"))
    ix = np.flatnonzero((x >= fb[0] - 1e-12) & (x <= fb[1] + 1e-12))
    iy = np.flatnonzero((y >= fb[2] - 1e-12) & (y <= fb[3] + 1e-12))
    iz = np.flatnonzero((z >= fb[4] - 1e-12) & (z <= fb[5] + 1e-12))
    out = theta.copy()
    out[np.ix_(np.arange(theta.shape[0]), iz, iy, ix)] *= por_f / por_m
    return out


# ---------------------------------------------------------------------------
# Glue: load an .npz + produce a per-run summary
# ---------------------------------------------------------------------------
def _f(npz, key):
    """Scalar float from a dict or an npz (which returns 0-d arrays)."""
    return float(np.asarray(npz[key]))


def load(path):
    """Load a run .npz into a plain dict of arrays/scalars."""
    with np.load(path, allow_pickle=False) as z:
        return {k: z[k] for k in z.files}


def analyze_run(npz):
    """Full per-run summary: lumped partition + the direct overland edge-flux + carried metadata."""
    p = partition(times=npz["times"], press=npz["press"], theta=corrected_theta(npz),
                  dx=_f(npz, "dx"), dy=_f(npz, "dy"), dz=_f(npz, "dz"),
                  rate=_f(npz, "rate"), storm_dur=_f(npz, "storm_dur"),
                  dz_scale=(npz.get("dz_scale") if hasattr(npz, "get") else None))
    oe = overland_edge_flux(times=npz["times"], press=npz["press"],
                            slope_y=_f(npz, "slope_y"), n_man_si=_f(npz, "n_man"), dx=_f(npz, "dx"))
    summary = dict(p)
    summary["overland_edge"] = float(oe[-1])
    summary["feature_on"] = bool(np.asarray(npz["feature_on"]))
    summary["nogw"] = bool(np.asarray(npz["nogw"]))
    summary["trench_w"] = _f(npz, "trench_w")
    summary["setback_cells"] = int(np.asarray(npz["setback_cells"]))
    summary["n_frames"] = int(np.asarray(npz["times"]).size)
    # STALL flag: the storm phase did not reach ~storm_dur (KINSOL failure truncates it -> partial-storm,
    # INVALID partition). Robust to variable frame counts. See the solver-fragility finding.
    t = np.asarray(npz["times"], float)
    sd = _f(npz, "storm_dur")
    storm_reached = float(t[t < sd + 1e-9].max()) if bool((t < sd + 1e-9).any()) else 0.0
    summary["stalled"] = bool(storm_reached < 0.95 * sd)
    return summary
