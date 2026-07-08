"""Tests for feature_analysis.py -- host-side ParFlow trench-workflow analysis.

The load-bearing piece is the direct Manning edge-flux reconstruction of overland outflow at the
y=W outlet (Codex flagged it needs its own validation gate). These tests pin the ARITHMETIC with
clean hand-computable values; the physical validation (does it match ParFlow's scheme) is the
run-time G-edgeflux gate against total_out_nogw.

Run (WSL pids-fem):  cd parflow/cases && python -m pytest test_feature_analysis.py -q
"""
import numpy as np
import pytest

import feature_analysis as fa


# ---- manning_outflow_rate: volumetric overland outflow across an edge row [m^3/day] ----
# rate = sum_x (sqrt(slope)/n_pf) * d^(5/3) * dx

def test_manning_single_cell_unit_everything():
    # d=1, slope=1 (sqrt=1), n=1, dx=1 -> 1 * 1^(5/3) * 1 = 1.0
    assert fa.manning_outflow_rate(np.array([1.0]), slope=1.0, n_pf=1.0, dx=1.0) == pytest.approx(1.0)


def test_manning_depth_five_thirds_power():
    # d=8 -> 8^(5/3) = 2^5 = 32  (pins the exponent)
    assert fa.manning_outflow_rate(np.array([8.0]), slope=1.0, n_pf=1.0, dx=1.0) == pytest.approx(32.0)


def test_manning_scales_inverse_n_sqrt_slope_and_dx():
    # d=1, slope=0.04 (sqrt=0.2), n=2, dx=3 -> 0.2/2 * 1 * 3 = 0.3
    assert fa.manning_outflow_rate(np.array([1.0]), slope=0.04, n_pf=2.0, dx=3.0) == pytest.approx(0.3)


def test_manning_sums_over_cells_zero_depth_no_contribution():
    # cells [0,1,0,1], unit params -> 2 * 1 = 2.0
    assert fa.manning_outflow_rate(np.array([0.0, 1.0, 0.0, 1.0]), slope=1.0, n_pf=1.0, dx=1.0) == pytest.approx(2.0)


# ---- cumulative_edge_flux: time-integrated overland volume [m^3] (trapezoid) ----

def test_cumulative_constant_rate_is_rate_times_duration():
    d = np.array([[1.0], [1.0], [1.0]])  # (nt=3, nx=1), constant depth
    out = fa.cumulative_edge_flux(d, times=np.array([0.0, 1.0, 2.0]), slope=1.0, n_pf=1.0, dx=1.0)
    assert out[0] == pytest.approx(0.0)
    assert out[-1] == pytest.approx(2.0)  # rate 1.0 over duration 2.0


def test_cumulative_ramp_uses_trapezoid():
    d = np.array([[0.0], [1.0]])  # rate ramps 0 -> 1
    out = fa.cumulative_edge_flux(d, times=np.array([0.0, 1.0]), slope=1.0, n_pf=1.0, dx=1.0)
    assert out[-1] == pytest.approx(0.5)  # trapz((0,1)) over dt=1


# ---- partition: cum_rain / soil_storage_change / pond_change / total_out / frac ----

def test_partition_arithmetic():
    # W_soil = theta.sum * cell_vol(=1): [0.20, 0.22] -> dSoil = 0.02
    theta = np.array([0.20, 0.22]).reshape(2, 1, 1, 1)
    # top-cell pressure -> d = max(psi,0): [0, 0.03] -> pond_change 0.03
    press = np.array([-0.5, 0.03]).reshape(2, 1, 1, 1)
    p = fa.partition(times=np.array([0.0, 0.3]), press=press, theta=theta,
                     dx=1.0, dy=1.0, dz=1.0, rate=0.5, storm_dur=0.3)
    assert p["cum_rain"] == pytest.approx(0.15)            # 0.5 * area(1) * 0.3
    assert p["soil_storage_change"] == pytest.approx(0.02)
    assert p["pond_change"] == pytest.approx(0.03)
    assert p["total_out"] == pytest.approx(0.10)           # 0.15 - 0.02 - 0.03
    assert p["frac"] == pytest.approx(0.10 / 0.15)


def test_partition_weights_z_layers_by_dz_scale():
    # variable-dz (near-surface package): W_soil is a VOLUME integral -> weight each z-layer by dz_scale.
    # 2 layers, dz_scale=[0.5, 1.5] (sum=NZ=2); only the thick top layer's theta changes by 0.2.
    theta = np.array([[[[0.1]], [[0.2]]], [[[0.1]], [[0.4]]]])   # (nt=2, nz=2, ny=1, nx=1)
    press = np.full((2, 2, 1, 1), -0.5)                          # no ponding
    p = fa.partition(times=np.array([0.0, 0.3]), press=press, theta=theta,
                     dx=1.0, dy=1.0, dz=1.0, rate=0.0, storm_dur=0.3,
                     dz_scale=np.array([0.5, 1.5]))
    assert p["soil_storage_change"] == pytest.approx(0.30)      # 1.5 * (0.4 - 0.2) = 0.30 (not the uniform 0.20)


# ---- overland_edge_flux from a press field: must pick TOP-z + OUTLET-y (last indices) ----

def test_overland_edge_flux_picks_top_z_and_outlet_y():
    # n_man_si=86400 -> n_pf=1.0; only the top-z / outlet-y cell is wet at t=1
    press = np.full((2, 2, 2, 1), -1.0)   # (nt, nz, ny, nx)
    press[1, 1, 1, 0] = 1.0               # t=1, top-z, outlet-y
    out = fa.overland_edge_flux(times=np.array([0.0, 1.0]), press=press,
                                slope_y=1.0, n_man_si=86400.0, dx=1.0)
    assert out[-1] == pytest.approx(0.5)  # rate 0->1, trapz = 0.5


def test_overland_edge_flux_ignores_nonoutlet_and_subsurface_cells():
    press = np.full((2, 2, 2, 1), -1.0)
    press[1, 1, 1, 0] = 1.0   # top-z, outlet-y -> counts
    press[1, 1, 0, 0] = 5.0   # top-z, y=0 (not the outlet) -> must be ignored
    press[1, 0, 1, 0] = 5.0   # outlet-y, z=0 (subsurface) -> must be ignored
    out = fa.overland_edge_flux(times=np.array([0.0, 1.0]), press=press,
                                slope_y=1.0, n_man_si=86400.0, dx=1.0)
    assert out[-1] == pytest.approx(0.5)


# ---- difference_of_runs: overland = total_out(nogw); gw = total_out(full) - total_out(nogw) ----

def test_difference_of_runs_splits_overland_and_gw():
    d = fa.difference_of_runs(full={"total_out": 1.0}, nogw={"total_out": 0.7})
    assert d["overland"] == pytest.approx(0.7)
    assert d["gw"] == pytest.approx(0.3)


# ---- feature_delta: feature - baseline ----

def test_feature_delta_lumped_and_overland():
    base = {"frac": 0.90, "overland_edge": 0.5, "total_out": 0.68, "cum_rain": 1.0}
    feat = {"frac": 0.85, "overland_edge": 0.4, "total_out": 0.64, "cum_rain": 1.0}
    d = fa.feature_delta(base, feat)
    assert d["d_lumped_frac_pp"] == pytest.approx(-5.0)         # (0.85-0.90)*100
    assert d["d_overland"] == pytest.approx(-0.1)              # 0.4 - 0.5
    assert d["d_overland_frac_pp"] == pytest.approx(-10.0)     # -0.1 / 1.0 * 100


# ---- gate_edgeflux: does the reconstruction close to the overland-only NOGW total_out? ----

def test_gate_edgeflux_passes_within_tolerance():
    nogw = {"overland_edge": 0.500, "total_out": 0.505, "cum_rain": 1.0}
    passed, err_pp = fa.gate_edgeflux(nogw, tol_pp=1.0)
    assert passed
    assert err_pp == pytest.approx(0.5)   # |0.500 - 0.505| / 1.0 * 100


def test_gate_edgeflux_fails_when_mismatch_exceeds_tolerance():
    nogw = {"overland_edge": 0.5, "total_out": 0.6, "cum_rain": 1.0}
    passed, err_pp = fa.gate_edgeflux(nogw, tol_pp=1.0)
    assert not passed
    assert err_pp == pytest.approx(10.0)


# ---- analyze_run: wires partition + overland_edge_flux from an npz-like dict + carries metadata ----

def test_analyze_run_merges_partition_overland_and_metadata():
    press = np.full((2, 2, 2, 1), -1.0)
    press[1, 1, 1, 0] = 1.0          # top-z, outlet-y wet at t=1 -> overland_edge = 0.5
    theta = np.full((2, 2, 2, 1), 0.1)   # constant -> soil_storage_change = 0
    npz = dict(times=np.array([0.0, 1.0]), press=press, theta=theta,
               dx=1.0, dy=1.0, dz=1.0, rate=0.5, storm_dur=1.0,
               slope_y=1.0, n_man=86400.0,             # n_pf = 1.0
               feature_on=True, trench_w=0.30, setback_cells=0, nogw=False,
               # feature npzs always carry the porosity-correction keys (the deck saves them):
               porosity=0.459, feat_box=np.array([0.0, 1.0, 0.0, 1.0, 0.0, 1.0]),
               x=np.array([0.5]), y=np.array([0.5, 1.5]), z=np.array([0.5, 1.5]))
    s = fa.analyze_run(npz)
    assert s["overland_edge"] == pytest.approx(0.5)
    assert s["soil_storage_change"] == pytest.approx(0.0)
    assert bool(s["feature_on"]) is True
    assert bool(s["nogw"]) is False
    assert s["trench_w"] == pytest.approx(0.30)


def test_partition_with_rain_schedule_two_storms():
    # B1 boundary (v): cum rain must integrate the actual storm schedule, not rate*min(t, storm_dur)
    times = np.array([0.0, 0.3, 0.5, 0.8, 1.1])
    press = np.full((5, 1, 2, 1), -1.0)          # dry surface: no pond
    theta = np.full((5, 1, 2, 1), 0.2)           # constant storage
    sched = [(0.0, 0.3, 0.5), (0.5, 0.8, 0.5)]   # storm, gap, storm, recession
    p = fa.partition(times, press, theta, dx=1.0, dy=1.0, dz=1.0, rate=0.5, storm_dur=0.3,
                     rain_schedule=sched)
    area = 2.0
    assert p["cum_rain"] == pytest.approx(2 * (0.5 * area * 0.3))
    assert p["total_out"] == pytest.approx(p["cum_rain"])    # nothing stored or ponded


def test_windowed_partition_per_storm_budgets():
    # per-window budgets for the storm-2-benefit gate; boundaries must land on saved frames
    times = np.array([0.0, 0.3, 0.5, 0.8, 1.1])
    press = np.full((5, 1, 1, 1), -1.0)
    theta = np.array([0.2, 0.3, 0.3, 0.3, 0.3]).reshape(5, 1, 1, 1)   # soaks 0.1 m3 in storm 1 only
    sched = [(0.0, 0.3, 0.5), (0.5, 0.8, 0.5)]
    wins = fa.windowed_partition(times, press, theta, dx=1.0, dy=1.0, dz=1.0,
                                 rain_schedule=sched, windows=[(0.0, 0.3), (0.5, 0.8)])
    assert wins[0]["rain"] == pytest.approx(0.15)
    assert wins[0]["total_out"] == pytest.approx(0.05)       # 0.15 rain - 0.10 soaked
    assert wins[1]["rain"] == pytest.approx(0.15)
    assert wins[1]["total_out"] == pytest.approx(0.15)       # storage full: all runs off
    with pytest.raises(ValueError):
        fa.windowed_partition(times, press, theta, dx=1.0, dy=1.0, dz=1.0,
                              rain_schedule=sched, windows=[(0.0, 0.31)])   # off-frame boundary


def test_windowed_cum_storm_attribution():
    # B1' (v) delivery attribution (Codex #3/#8): per-window DIFFERENCES of a cumulative series
    # (meter-plane CQ or a lane's cumulative edge flux), boundaries on saved frames only
    times = np.array([0.0, 0.3, 0.5, 0.8, 1.0, 1.1])
    cq = np.array([0.0, 0.4, 0.7, 1.1, 1.4, 1.45])   # keeps accruing through gap + recession
    d = fa.windowed_cum(times, cq, [(0.0, 0.5), (0.5, 1.0)])
    assert d[0] == pytest.approx(0.7)    # storm 1 + its gap drain-down
    assert d[1] == pytest.approx(0.7)    # storm 2 + an equal-length drain-down
    with pytest.raises(ValueError):
        fa.windowed_cum(times, cq, [(0.0, 0.45)])    # off-frame boundary: no silent interpolation


def test_fill_time_first_frame_at_fraction_of_max():
    # B1' (iv): t_fill = the first saved frame where the vessel-storage rise reaches 95% of its max
    times = np.array([0.0, 0.1, 0.2, 0.3, 0.4])
    series = np.array([0.0, 0.10, 0.21, 0.22, 0.21])   # max 0.22 -> 95% = 0.209 -> first hit t=0.2
    assert fa.fill_time(times, series) == pytest.approx(0.2)
    assert fa.fill_time(times, series, frac=0.4) == pytest.approx(0.1)   # 40% = 0.088 -> t=0.1


def test_lane_pad_rain_schedule_aware():
    # two-storm npzs must feed the lane gates BOTH storms' rain (else the one-sided monitor gate
    # sees a phantom surplus); default single-storm path unchanged
    times = np.array([0.0, 0.3, 0.5, 0.8, 1.1])
    sched = [(0.0, 0.3, 0.5), (0.5, 0.8, 0.5)]
    r = fa.lane_pad_rain(times, 0.5, 0.3, ncols=4, dx=0.0625, pad_len=0.6, rain_schedule=sched)
    lane_area = 4 * 0.0625 * 0.6
    assert r[-1] == pytest.approx(2 * 0.5 * lane_area * 0.3)     # both storms
    assert r[1] == pytest.approx(0.5 * lane_area * 0.3)          # after storm 1 only
    r1 = fa.lane_pad_rain(times, 0.5, 0.3, ncols=4, dx=0.0625, pad_len=0.6)   # default unchanged
    assert r1[-1] == pytest.approx(0.5 * lane_area * 0.3)


def test_stalled_flags_missing_phase_boundary_frame():
    # the 2s_base hole: a MIDDLE phase dt-collapses to zero frames while the next phase restarts
    # on the planned clock -> t reaches t_end and the old checks pass. Rule: every schedule phase
    # boundary must be a saved frame.
    press = np.full((4, 1, 2, 1), -1.0)
    theta = np.full((4, 1, 2, 1), 0.2)
    base = dict(press=press, theta=theta, dx=1.0, dy=1.0, dz=1.0, rate=0.5, storm_dur=0.3,
                t_end=1.1, slope_y=1.0, n_man=86400.0, feature_on=False, trench_w=np.nan,
                setback_cells=0, nogw=True,
                rain_schedule=np.array([[0.0, 0.3, 0.5], [0.5, 0.8, 0.5]]))
    # storm-2's end boundary t=0.8 missing from the frames -> stalled
    bad = dict(base, times=np.array([0.0, 0.3, 0.5, 1.1]))
    assert fa.analyze_run(bad)["stalled"] is True
    # all boundaries present -> clean
    good = dict(base, times=np.array([0.0, 0.3, 0.5, 0.8, 1.1]))
    good["press"] = np.full((5, 1, 2, 1), -1.0)
    good["theta"] = np.full((5, 1, 2, 1), 0.2)
    assert fa.analyze_run(good)["stalled"] is False


def test_soil_recharge_excludes_feature_boxes():
    # coupled-recharge metric: soil-moisture GAIN from t=0, over cells NOT in the feature/well boxes
    x = np.array([0.5, 1.5, 2.5]); y = np.array([0.5, 1.5]); z = np.array([0.5, 1.5])
    # theta rises by 0.1 everywhere between the two frames
    theta = np.zeros((2, 2, 2, 3))
    theta[0] = 0.2
    theta[1] = 0.3
    layer_vol = np.array([1.0, 1.0])           # per-z cell volume (nz,)
    # exclude the box covering x in [1,2], all y, all z (the middle column = 2 cells x 2 z x 2 y = 4 cells... here x-col 1)
    feat = np.array([1.0, 2.0, 0.0, 2.0, 0.0, 2.0])
    series, total = fa.soil_recharge(theta, x, y, z, layer_vol, [feat])
    # soil cells = x-cols 0 and 2 (2 cols x 2 y x 2 z = 8 cells), each gains 0.1 * vol 1.0 = 0.1
    assert total == pytest.approx(8 * 0.1)
    assert series[0] == pytest.approx(0.0)
    # excluding TWO boxes (feat + a second) removes more cells
    well = np.array([2.0, 3.0, 0.0, 2.0, 0.0, 2.0])   # x-col 2
    _, total2 = fa.soil_recharge(theta, x, y, z, layer_vol, [feat, well])
    assert total2 == pytest.approx(4 * 0.1)           # only x-col 0 remains (4 cells)


def test_analyze_run_uses_saved_rain_schedule():
    # a two-storm npz carries its schedule; cum_rain must integrate it, not rate*min(t, storm_dur)
    press = np.full((5, 1, 2, 1), -1.0)
    theta = np.full((5, 1, 2, 1), 0.2)
    npz = dict(times=np.array([0.0, 0.3, 0.5, 0.8, 1.1]), press=press, theta=theta,
               dx=1.0, dy=1.0, dz=1.0, rate=0.5, storm_dur=0.3, t_end=1.1,
               slope_y=1.0, n_man=86400.0, feature_on=False, trench_w=np.nan,
               setback_cells=0, nogw=True,
               rain_schedule=np.array([[0.0, 0.3, 0.5], [0.5, 0.8, 0.5]]))
    s = fa.analyze_run(npz)
    assert s["cum_rain"] == pytest.approx(2 * 0.5 * 2.0 * 0.3)   # both storms, area=2
    assert s["stalled"] is False


def test_analyze_run_flags_truncated_recession():
    # the A0 iteration-1 silent-rec class: storm completes, rec phase dt-collapses after its t=0
    # dump ("ParFlow ran successfully") -> times end at ~storm_dur while t_end promises recession
    press = np.full((3, 2, 2, 1), -1.0)
    theta = np.full((3, 2, 2, 1), 0.1)
    base = dict(times=np.array([0.0, 0.5, 1.0]), press=press, theta=theta,
                dx=1.0, dy=1.0, dz=1.0, rate=0.5, storm_dur=1.0, t_end=1.5,
                slope_y=1.0, n_man=86400.0, feature_on=False, trench_w=np.nan,
                setback_cells=0, nogw=True)
    assert fa.analyze_run(base)["stalled"] is True
    full = dict(base, times=np.array([0.0, 0.5, 1.0, 1.25, 1.5]),
                press=np.full((5, 2, 2, 1), -1.0), theta=np.full((5, 2, 2, 1), 0.1))
    assert fa.analyze_run(full)["stalled"] is False
