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
def cum_rain_series(times, top_area, rate, storm_dur, rain_schedule=None):
    """Cumulative rain volume [m^3] vs time. Default = one storm (rate x storm_dur from t=0);
    ``rain_schedule`` = [(t0, t1, rate), ...] integrates an arbitrary storm sequence (B1's
    two-storm boundary; the deck saves the schedule it actually ran)."""
    times = np.asarray(times, float)
    if rain_schedule is None:
        return rate * top_area * np.minimum(times, storm_dur)
    cum = np.zeros_like(times)
    for t0, t1, r in np.asarray(rain_schedule, float):
        cum += r * top_area * np.clip(times - t0, 0.0, t1 - t0)
    return cum


def _storage_series(press, theta, dx, dy, dz, dz_scale):
    nz = press.shape[1]
    dzs = np.ones(nz) if dz_scale is None else np.asarray(dz_scale, float)
    W_soil = (theta.sum(axis=(2, 3)) * dzs[None, :]).sum(axis=1) * (dx * dy * dz)
    pond = np.maximum(press[:, -1, :, :], 0.0).sum(axis=(1, 2)) * (dx * dy)
    return W_soil, pond


def partition(times, press, theta, dx, dy, dz, rate, storm_dur, dz_scale=None, rain_schedule=None):
    """Lumped water-budget partition from a run's fields. total_out is the DEFINING IDENTITY
    (rain - dSoil - dPond), robust but not an independent check (see gate_edgeflux for that).
    ``dz_scale`` (per-z-layer multiplier, k=0 bottom) weights the W_soil volume integral for
    variable-dz (near-surface) grids; None -> uniform. ``rain_schedule`` -> cum_rain_series."""
    times = np.asarray(times, float)
    press = np.asarray(press, float)
    theta = np.asarray(theta, float)
    nx, ny = press.shape[3], press.shape[2]
    W_soil, pond = _storage_series(press, theta, dx, dy, dz, dz_scale)
    cum_rain = cum_rain_series(times, (nx * dx) * (ny * dy), rate, storm_dur, rain_schedule)
    soil_storage_change = float(W_soil[-1] - W_soil[0])
    pond_change = float(pond[-1] - pond[0])
    total_out = float(cum_rain[-1] - soil_storage_change - pond_change)
    frac = total_out / cum_rain[-1] if cum_rain[-1] > 0 else float("nan")
    return dict(cum_rain=float(cum_rain[-1]), soil_storage_change=soil_storage_change,
                pond_change=pond_change, total_out=total_out, frac=frac)


def windowed_partition(times, press, theta, dx, dy, dz, rain_schedule, windows, dz_scale=None):
    """Per-window budgets [(rain, total_out, dW, dPond) dicts] for the B1 storm-2-benefit gate.
    Window boundaries MUST land on saved frames (registered: dumps land on phase boundaries) --
    raises ValueError otherwise, no silent interpolation."""
    times = np.asarray(times, float)
    press = np.asarray(press, float)
    theta = np.asarray(theta, float)
    nx, ny = press.shape[3], press.shape[2]
    W_soil, pond = _storage_series(press, theta, dx, dy, dz, dz_scale)
    cum = cum_rain_series(times, (nx * dx) * (ny * dy), 0.0, 0.0, rain_schedule)
    out = []
    for t0, t1 in windows:
        i0 = np.flatnonzero(np.abs(times - t0) < 1e-9)
        i1 = np.flatnonzero(np.abs(times - t1) < 1e-9)
        if i0.size == 0 or i1.size == 0:
            raise ValueError(f"window boundary ({t0}, {t1}) not on a saved frame")
        i0, i1 = int(i0[0]), int(i1[0])
        rain_w = float(cum[i1] - cum[i0])
        dW = float(W_soil[i1] - W_soil[i0])
        dP = float(pond[i1] - pond[i0])
        out.append(dict(rain=rain_w, soil_storage_change=dW, pond_change=dP,
                        total_out=rain_w - dW - dP))
    return out


def windowed_cum(times, cum_series, windows):
    """Per-window DIFFERENCES of a cumulative volume series (meter-plane CQ, a lane's cumulative
    edge flux) -- the B1' delivery-attribution observable (Codex #3/#8): a storm's delivery =
    cum(t1) - cum(t0) over its registered attribution window. Boundaries MUST land on saved
    frames (raises ValueError; no silent interpolation), same rule as windowed_partition."""
    times = np.asarray(times, float)
    cum_series = np.asarray(cum_series, float)
    out = []
    for t0, t1 in windows:
        i0 = np.flatnonzero(np.abs(times - t0) < 1e-9)
        i1 = np.flatnonzero(np.abs(times - t1) < 1e-9)
        if i0.size == 0 or i1.size == 0:
            raise ValueError(f"window boundary ({t0}, {t1}) not on a saved frame")
        out.append(float(cum_series[int(i1[0])] - cum_series[int(i0[0])]))
    return out


def fill_time(times, series, frac=0.95):
    """B1' (iv) operational fill time: the FIRST saved frame where ``series`` (the vessel-storage
    rise from vessel_drainable_storage) reaches ``frac`` of its maximum. Frame-quantized by
    construction -- no interpolation, consistent with the windowed machinery."""
    times = np.asarray(times, float)
    series = np.asarray(series, float)
    hit = np.flatnonzero(series >= frac * series.max())
    return float(times[int(hit[0])])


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
# A0 conveyance archetype (spike doc §3): per-lane edge metering + the internal
# Darcy plane (CQ_plane) + vessel storage + the registered gates
# ---------------------------------------------------------------------------
def lane_edge_flux(times, press, cols, slope_y, n_man_si, dx):
    """Cumulative overland outflow [m^3] off the outlet edge row, COLUMN-MASKED (one lane).

    Same reconstruction as overland_edge_flux; ``cols`` selects the lane's x-columns. Summing
    disjoint lanes reproduces the full row exactly (d^(5/3) is per-cell, additive across cells)."""
    press = np.asarray(press, float)
    n_pf = n_man_si / SECONDS_PER_DAY
    d_outlet = np.maximum(press[:, -1, -1, :], 0.0)[:, np.asarray(cols, int)]
    return cumulative_edge_flux(d_outlet, times, slope_y, n_pf, dx)


def darcy_plane_flux_y(times, press, jpair, cols, k_a, k_b, dx, dy, dz, dz_scale, delev):
    """CQ_plane: cumulative Darcy flux [m^3] in +y across the y-face between rows jpair=(ja, jb),
    over the ``cols`` columns (the trench cross-section), from saved pressure fields.

    TFG-aware: hydraulic-head difference = psi_a - psi_b - delev, where ``delev`` is the
    piecewise-planar elevation step between the two cell CENTERS (pad_geometry meter_delev --
    local slopes only, no global elevation integration). K_face = harmonic(k_a, k_b).
    REGISTERED saturated-face gating: a face with EITHER side unsaturated (psi <= 0) contributes
    zero -- CQ_plane measures saturated vessel throughput; the sub-saturation trickle is excluded
    by definition and the G-meter sub-budget cross-check bounds any material undercount."""
    times = np.asarray(times, float)
    press = np.asarray(press, float)
    cols = np.asarray(cols, int)
    ja, jb = jpair
    psi_a = press[:, :, ja, cols]                     # (nt, nz, ncols)
    psi_b = press[:, :, jb, cols]
    k_face = 2.0 / (1.0 / np.asarray(k_a, float) + 1.0 / np.asarray(k_b, float))
    a_face = dx * dz * np.asarray(dz_scale, float)[None, :, None]     # (1, nz, 1)
    sat = (psi_a > 0.0) & (psi_b > 0.0)
    q = np.where(sat, k_face * (psi_a - psi_b - delev) / dy * a_face, 0.0)
    rate = q.sum(axis=(1, 2))                          # (nt,) volumetric rate [m^3/day]
    cum = np.zeros_like(rate)
    for i in range(1, rate.size):
        cum[i] = cum[i - 1] + 0.5 * (rate[i] + rate[i - 1]) * (times[i] - times[i - 1])
    return cum


def cumtrap(times, rate):
    """Cumulative trapezoid of a rate series [units/day] over times [day] -> volume series."""
    times = np.asarray(times, float)
    rate = np.asarray(rate, float)
    cum = np.zeros_like(rate)
    for i in range(1, rate.size):
        cum[i] = cum[i - 1] + 0.5 * (rate[i] + rate[i - 1]) * (times[i] - times[i - 1])
    return cum


def plane_flux_from_vely(times, vely_plane, dx, dz, dz_scale):
    """CQ_plane from ParFlow's OWN saved y-face Darcy flux density (A1 #4 -- the PRIMARY meter).

    ``vely_plane`` is (nt, nz, ncols) [m/day] at the metering face; multiply by the face areas
    (dx * dz * dz_scale[k]) and integrate. No reconstruction assumptions -- it IS the solver flux."""
    vely_plane = np.asarray(vely_plane, float)
    a_face = dx * dz * np.asarray(dz_scale, float)[None, :, None]
    rate = (vely_plane * a_face).sum(axis=(1, 2))
    return cumtrap(times, rate)


def gate_sampling(times, rate, tol_frac=0.03):
    """G-meter-sampling (A1 #8): the cumulative from every-2nd-frame subsampling must agree with
    the full-frame cumulative within tol_frac -- else the dump cadence under-resolves the transient."""
    full = cumtrap(times, rate)[-1]
    half = cumtrap(np.asarray(times, float)[::2], np.asarray(rate, float)[::2])[-1]
    denom = max(abs(full), 1e-300)
    err = abs(half - full) / denom
    return (err <= tol_frac, err)


def lane_pad_rain(times, rate, storm_dur, ncols, dx, pad_len, rain_schedule=None):
    """A lane's OWN rain [m^3]: pad rows only (diversion/berm-row rain is routed to the gap lane
    by construction), storm-capped. The monitor-gate expectation and the G-meter subtraction.
    ``rain_schedule`` (B1' two-storm) integrates the actual sequence -- same rule as
    cum_rain_series, over the lane's area."""
    return cum_rain_series(times, ncols * dx * pad_len, rate, storm_dur, rain_schedule)


def vessel_drainable_storage(theta, mask, layer_vol):
    """(series, max): vessel storage RISE from t=0, summed over ``mask`` (nz,ny,nx) with per-layer
    cell volumes ``layer_vol`` (nz,). The B1 rule: drainable storage is MEASURED from theta fields
    as max_t of this series, not from nominal geometry."""
    theta = np.asarray(theta, float)
    mask = np.asarray(mask, bool)
    vol = np.broadcast_to(np.asarray(layer_vol, float)[:, None, None], mask.shape)
    dtheta = theta - theta[0]
    series = np.array([(dtheta[t] * vol)[mask].sum() for t in range(theta.shape[0])])
    return series, float(series.max())


def soil_recharge(theta, x, y, z, layer_vol, boxes):
    """Coupled-recharge metric: soil-moisture GAIN [m^3] from t=0, integrated over SOIL cells only
    (cells NOT inside any of ``boxes`` = the channel + drywell fill). ``boxes`` = list of
    [x0,x1,y0,y1,z0,z1]; membership by center-in-box (matching ParFlow's geometry assignment).
    Returns (series over frames, total = series[-1]). ``layer_vol`` (nz,) = per-z cell volume."""
    theta = np.asarray(theta, float)
    x, y, z = (np.asarray(a, float) for a in (x, y, z))
    soil = np.ones((z.size, y.size, x.size), bool)
    for b in boxes:
        if not np.all(np.isfinite(b)):
            continue
        ix = (x >= b[0] - 1e-12) & (x <= b[1] + 1e-12)
        iy = (y >= b[2] - 1e-12) & (y <= b[3] + 1e-12)
        iz = (z >= b[4] - 1e-12) & (z <= b[5] + 1e-12)
        soil &= ~(iz[:, None, None] & iy[None, :, None] & ix[None, None, :])
    vol = np.broadcast_to(np.asarray(layer_vol, float)[:, None, None], soil.shape)
    dtheta = theta - theta[0]
    series = np.array([(dtheta[t] * vol)[soil].sum() for t in range(theta.shape[0])])
    return series, float(series[-1])


def gate_lane(q_monitor, monitor_rain, cum_rain, tol_frac=0.005):
    """G-lane, ONE-SIDED (spike iteration 2): only a monitor SURPLUS over its rain share indicates
    lane contamination; a deficit is pad-clay infiltration (real physics, benign -- S2/S4 showed a
    consistent ~5% soak). Returns the SIGNED surplus fraction of rain; gate binds on the + side."""
    err = (q_monitor - monitor_rain) / cum_rain
    return (err <= tol_frac, err)


def gate_meter(cq_plane, ds_vessel_pad, q_trenchlane, trenchlane_rain, s_drain,
               tol_frac=0.10, floor_frac=0.1, abs_frac=0.02):
    """G-meter: two independent reconstructions of the outlet path agree -- CQ_plane vs
    (pad-reach vessel storage rise + trench-lane edge out - that lane's own rain).

    Floor semantics (A1 #9): relative agreement is meaningful only when CQ_plane >= floor_frac *
    S_drain; below the floor (conveyance-limited rungs) the check is ABSOLUTE, <= abs_frac * S_drain
    -- no divide-by-near-zero, no vacuous pass."""
    err_abs = abs(cq_plane - (ds_vessel_pad + q_trenchlane - trenchlane_rain))
    if cq_plane < floor_frac * s_drain:
        return (err_abs <= abs_frac * s_drain, err_abs)
    return (err_abs / cq_plane <= tol_frac, err_abs / cq_plane)


def gate_reach(cq_plane, s_drain, factor=2.0):
    """G-reach: cumulative feature throughput >= factor x measured drainable storage, else the
    conveyance regime was never reached and NO conveyance claim (either sign) may be made."""
    return (cq_plane >= factor * s_drain, cq_plane / s_drain if s_drain > 0 else float("inf"))


def gate_books_pad(total_out, lane_sum, cum_rain, tol_frac=0.005):
    """G-books-pad: the all-lane edge sum closes against the lumped identity within 0.5% of rain."""
    err = abs(lane_sum - total_out) / cum_rain
    return (err <= tol_frac, err)


def gate_books_drift(times, err_series, storm_dur, tol_end=0.01, tol_drift=0.001):
    """G-books-pad v2 (spike iteration 2, mechanism-grounded): the rain-off transient leaves a
    ONE-TIME frozen trapezoid jump in the closure series; a genuine unmetered path keeps accruing.
    Gate: |closure at end| <= tol_end of rain AND the closure is FLAT over the LATE half of the
    recession (max-min <= tol_drift). Returns (passed, end_err, late_drift)."""
    times = np.asarray(times, float)
    err_series = np.asarray(err_series, float)
    t_end = times[-1]
    late = times >= storm_dur + 0.5 * (t_end - storm_dur)
    drift = float(err_series[late].max() - err_series[late].min()) if late.any() else float("nan")
    end_err = abs(float(err_series[-1]))
    return (end_err <= tol_end and drift <= tol_drift, end_err, drift)


# ---------------------------------------------------------------------------
# B0 storage-dominance classifier (A0 doc §6 + the Codex Phase-B amendments)
# ---------------------------------------------------------------------------
def vessel_mean_saturation(theta_t, mask, porosity):
    """Mean saturation of the vessel cells at one frame: mean(theta/porosity) over ``mask``."""
    theta_t = np.asarray(theta_t, float)
    return float(theta_t[np.asarray(mask, bool)].mean() / porosity)


def gate_classifier(fracs, mean_s_end, dvol, s_drain,
                    tol_pp=1.0, sat_min=0.95, benefit_tol=0.15):
    """B0 classifier: a case is STORAGE-REGIME iff (a) runoff fraction agrees across the Ks rungs
    (pairwise <= tol_pp), (b) the fill saturates by storm end, (c) the measured benefit matches the
    run's OWN theta-measured drainable storage within benefit_tol (per-RUN rule -- never a value
    inherited from another soil/case). Pass => the B2 matrix may run this case at mild contrast."""
    vals = list(fracs.values())
    spread_pp = (max(vals) - min(vals)) * 100.0
    saturated = mean_s_end >= sat_min
    benefit_err = abs(dvol - s_drain) / s_drain if s_drain > 0 else float("inf")
    passed = (spread_pp <= tol_pp) and saturated and (benefit_err <= benefit_tol)
    return dict(passed=passed, rung_spread_pp=spread_pp, saturated=saturated,
                benefit_err_frac=benefit_err)


def gate_box_limited(base_mean_s_end, pond_area_frac, sat_lim=0.98, pond_lim=0.90):
    """Overfill audit (Codex #9): the closed box itself ran out of room -- the case is
    'box-limited' and must not feed classifier/boundary conclusions. Checked on the BASELINE."""
    limited = (base_mean_s_end >= sat_lim) or (pond_area_frac > pond_lim)
    return (limited, dict(base_mean_s_end=base_mean_s_end, pond_area_frac=pond_area_frac))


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
    sched = None
    if "rain_schedule" in npz and np.asarray(npz["rain_schedule"]).size:
        sched = np.asarray(npz["rain_schedule"], float)
    p = partition(times=npz["times"], press=npz["press"], theta=corrected_theta(npz),
                  dx=_f(npz, "dx"), dy=_f(npz, "dy"), dz=_f(npz, "dz"),
                  rate=_f(npz, "rate"), storm_dur=_f(npz, "storm_dur"),
                  dz_scale=(npz.get("dz_scale") if hasattr(npz, "get") else None),
                  rain_schedule=sched)
    oe = overland_edge_flux(times=npz["times"], press=npz["press"],
                            slope_y=_f(npz, "slope_y"), n_man_si=_f(npz, "n_man"), dx=_f(npz, "dx"))
    summary = dict(p)
    summary["overland_edge"] = float(oe[-1])
    summary["feature_on"] = bool(np.asarray(npz["feature_on"]))
    summary["nogw"] = bool(np.asarray(npz["nogw"]))
    summary["trench_w"] = _f(npz, "trench_w")
    summary["setback_cells"] = int(np.asarray(npz["setback_cells"]))
    summary["n_frames"] = int(np.asarray(npz["times"]).size)
    # STALL flag: (a) the storm phase did not reach ~storm_dur (KINSOL failure truncates it ->
    # partial-storm, INVALID partition); (b) the RECESSION phase silently truncated (the A0 iter-1
    # class: rec dumps t=0 then dt-collapses while "ParFlow ran successfully" -- times end at
    # ~storm_dur although t_end promises more). Robust to variable frame counts.
    t = np.asarray(npz["times"], float)
    sd = _f(npz, "storm_dur")
    t_end = _f(npz, "t_end") if "t_end" in npz else sd
    storm_reached = float(t[t < sd + 1e-9].max()) if bool((t < sd + 1e-9).any()) else 0.0
    stalled = bool(storm_reached < 0.95 * sd) or bool(float(t.max()) < 0.95 * t_end)
    # (c) a MIDDLE phase dt-collapsed to zero frames while the next phase restarted on the planned
    # clock (the 2s_base hole: t reaches t_end, checks (a)+(b) pass, but 0.3 d of sim is missing).
    # Rule: every schedule phase boundary must land on a saved frame.
    if sched is not None:
        bounds = {float(b) for row in np.asarray(sched, float) for b in row[:2]}
        stalled = stalled or any(not np.any(np.abs(t - b) < 1e-9) for b in bounds)
    # (d) the deck's own stamp (2026-09-23): a phase whose ParFlow log did not reach its StopTime is a
    # stall even when dump files exist (stale dumps from an earlier attempt in the same directory).
    if "phases_complete" in npz and np.asarray(npz["phases_complete"]).size:
        stalled = stalled or (not bool(np.all(np.asarray(npz["phases_complete"], bool))))
    summary["stalled"] = stalled
    return summary
