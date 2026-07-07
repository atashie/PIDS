"""TDD for the A0 conveyance-archetype analysis functions (spike doc §3-§4).

New observables (all pure numpy over saved fields, per the registered metering design):
  * lane_edge_flux      -- per-lane Manning edge flux (column-masked; full row == overland_edge_flux)
  * darcy_plane_flux_y  -- CQ_plane, the throughput observable: internal Darcy flux across a y-face
                           plane, TFG local-slope elevation term, SATURATED-FACE gating (registered:
                           vessel throughput = saturated conveyance; sub-saturation trickle excluded,
                           the G-meter sub-budget cross-check catches material undercount)
  * lane_pad_rain       -- a lane's own pad-row rain share (the monitor/meter subtraction term)
  * vessel_drainable_storage -- max_t sum((theta_t - theta_0) * V) over the vessel mask (B1 rule)
  * gates: gate_lane / gate_meter / gate_reach / gate_books_pad

Run (WSL): /root/miniforge3/envs/pids-fem/bin/python -m pytest test_conveyance_analysis.py -q
"""
import numpy as np
import pytest

import feature_analysis as fa

NSI = 0.05          # Manning n (SI)
SY = 0.02
DX, DY, DZ = 0.0625, 0.2, 0.0625


def _press_cube(nt=3, nz=2, ny=4, nx=6, fill=-1.0):
    return np.full((nt, nz, ny, nx), fill, float)


# ---------------------------------------------------------------------------
# lane_edge_flux
# ---------------------------------------------------------------------------
def test_lane_edge_flux_full_row_matches_overland_edge_flux():
    rng = np.random.default_rng(7)
    press = rng.uniform(-0.5, 0.05, size=(4, 2, 3, 6))
    times = np.array([0.0, 0.1, 0.2, 0.3])
    full = fa.overland_edge_flux(times, press, SY, NSI, DX)
    lane = fa.lane_edge_flux(times, press, np.arange(6), SY, NSI, DX)
    assert lane == pytest.approx(full, rel=1e-12)


def test_lane_edge_flux_splits_by_columns():
    press = _press_cube(nt=2, nz=2, ny=3, nx=6)
    press[:, -1, -1, 1] = 0.01          # ponded outlet-row cell in lane A (col 1)
    press[:, -1, -1, 4] = 0.02          # deeper pond in lane B (col 4)
    times = np.array([0.0, 0.5])
    qa = fa.lane_edge_flux(times, press, [1], SY, NSI, DX)
    qb = fa.lane_edge_flux(times, press, [4], SY, NSI, DX)
    qab = fa.lane_edge_flux(times, press, [1, 4], SY, NSI, DX)
    assert qa[-1] > 0 and qb[-1] > qa[-1]
    assert qab[-1] == pytest.approx(qa[-1] + qb[-1], rel=1e-12)
    # d^(5/3) scaling of the split
    assert qb[-1] / qa[-1] == pytest.approx(2.0 ** (5.0 / 3.0), rel=1e-9)


# ---------------------------------------------------------------------------
# darcy_plane_flux_y (CQ_plane)
# ---------------------------------------------------------------------------
def test_darcy_plane_exact_two_cell():
    # single face, saturated both sides, K uniform: q = K*(psi_a - psi_b - delev)/dy * (dx*dz)
    nt, nz, ny, nx = 2, 1, 2, 1
    press = np.zeros((nt, nz, ny, nx))
    press[:, 0, 0, 0] = 0.30       # up-valley cell (row a)
    press[:, 0, 1, 0] = 0.10       # down-valley cell (row b)
    times = np.array([0.0, 1.0])
    K, delev = 864.0, 0.003
    cq = fa.darcy_plane_flux_y(times, press, (0, 1), [0], K, K, DX, DY, DZ,
                               dz_scale=np.ones(nz), delev=delev)
    q_rate = K * (0.30 - 0.10 - delev) / DY * (DX * DZ)
    assert cq[-1] == pytest.approx(q_rate * 1.0, rel=1e-12)   # trapezoid over [0,1] at constant rate


def test_darcy_plane_harmonic_k():
    nt, nz, ny, nx = 2, 1, 2, 1
    press = np.zeros((nt, nz, ny, nx))
    press[:, 0, 0, 0], press[:, 0, 1, 0] = 0.5, 0.1
    times = np.array([0.0, 2.0])
    ka, kb = 864.0, 86.4
    kf = 2.0 / (1.0 / ka + 1.0 / kb)
    cq = fa.darcy_plane_flux_y(times, press, (0, 1), [0], ka, kb, DX, DY, DZ,
                               dz_scale=np.ones(nz), delev=0.0)
    assert cq[-1] == pytest.approx(kf * (0.4 / DY) * DX * DZ * 2.0, rel=1e-12)


def test_darcy_plane_zero_at_equal_head():
    # equilibrium: psi_a - psi_b == delev  =>  equal hydraulic head  =>  no flux
    press = np.zeros((2, 1, 2, 1))
    press[:, 0, 0, 0], press[:, 0, 1, 0] = 0.103, 0.100
    times = np.array([0.0, 1.0])
    cq = fa.darcy_plane_flux_y(times, press, (0, 1), [0], 864.0, 864.0, DX, DY, DZ,
                               dz_scale=np.ones(1), delev=0.003)
    assert cq[-1] == pytest.approx(0.0, abs=1e-15)


def test_darcy_plane_saturated_face_gate():
    # either side unsaturated (psi <= 0) => the face contributes ZERO (registered CQ definition)
    press = np.zeros((2, 2, 2, 1))
    press[:, 0, 0, 0], press[:, 0, 1, 0] = 0.30, 0.10     # z=0 saturated both sides -> counts
    press[:, 1, 0, 0], press[:, 1, 1, 0] = -0.05, 0.10    # z=1 upwind side unsaturated -> gated out
    times = np.array([0.0, 1.0])
    cq = fa.darcy_plane_flux_y(times, press, (0, 1), [0], 864.0, 864.0, DX, DY, DZ,
                               dz_scale=np.ones(2), delev=0.0)
    only_z0 = 864.0 * (0.2 / DY) * DX * DZ
    assert cq[-1] == pytest.approx(only_z0, rel=1e-12)


def test_darcy_plane_dz_scale_weighting():
    press = np.zeros((2, 2, 2, 1))
    press[:, :, 0, 0], press[:, :, 1, 0] = 0.3, 0.1
    times = np.array([0.0, 1.0])
    dzs = np.array([1.5, 0.5])
    cq = fa.darcy_plane_flux_y(times, press, (0, 1), [0], 864.0, 864.0, DX, DY, DZ,
                               dz_scale=dzs, delev=0.0)
    per_unit = 864.0 * (0.2 / DY) * DX * DZ
    assert cq[-1] == pytest.approx(per_unit * (1.5 + 0.5), rel=1e-12)


# ---------------------------------------------------------------------------
# lane_pad_rain + vessel_drainable_storage
# ---------------------------------------------------------------------------
def test_lane_pad_rain_storm_capped():
    times = np.array([0.0, 0.3, 0.6, 0.9])
    r = fa.lane_pad_rain(times, rate=0.5, storm_dur=0.6, ncols=4, dx=DX, pad_len=0.6)
    area = 4 * DX * 0.6
    assert r[0] == 0.0
    assert r[1] == pytest.approx(0.5 * area * 0.3)
    assert r[2] == pytest.approx(0.5 * area * 0.6)
    assert r[3] == pytest.approx(0.5 * area * 0.6)    # capped after storm end


def test_vessel_drainable_storage_max_over_time():
    nt, nz, ny, nx = 4, 2, 2, 2
    theta = np.full((nt, nz, ny, nx), 0.10)
    mask = np.zeros((nz, ny, nx), bool)
    mask[:, 0, 0] = True                               # a 2-cell vessel column
    theta[1, :, 0, 0] = 0.30                           # fills ...
    theta[2, :, 0, 0] = 0.43                           # ... peaks ...
    theta[3, :, 0, 0] = 0.35                           # ... then partially drains
    layer_vol = np.array([1.0, 2.0])                   # per-layer cell volume
    series, smax = fa.vessel_drainable_storage(theta, mask, layer_vol)
    assert series[0] == 0.0
    assert smax == pytest.approx((0.43 - 0.10) * (1.0 + 2.0))
    assert series[3] == pytest.approx((0.35 - 0.10) * 3.0)


# ---------------------------------------------------------------------------
# gates
# ---------------------------------------------------------------------------
def test_gate_lane_one_sided():
    # iteration 2 (doc §11): only a monitor SURPLUS over its rain share = contamination; a deficit
    # is pad-clay infiltration (real physics, benign) -- reported signed, gated one-sided
    ok, err = fa.gate_lane(q_monitor=1.004, monitor_rain=1.0, cum_rain=10.0, tol_frac=0.005)
    assert ok and err == pytest.approx(0.0004)
    okd, errd = fa.gate_lane(q_monitor=0.90, monitor_rain=1.0, cum_rain=10.0, tol_frac=0.005)
    assert okd and errd == pytest.approx(-0.01)
    bad, err2 = fa.gate_lane(q_monitor=1.06, monitor_rain=1.0, cum_rain=10.0, tol_frac=0.005)
    assert not bad and err2 == pytest.approx(0.006)


def test_gate_meter_sub_budget():
    # CQ_plane vs (vessel pad-reach storage rise + trench-lane edge out - that lane's own rain)
    ok, err = fa.gate_meter(cq_plane=1.0, ds_vessel_pad=0.3, q_trenchlane=0.75,
                            trenchlane_rain=0.1, s_drain=0.26, tol_frac=0.10)
    assert ok and err == pytest.approx(0.05)
    bad, _ = fa.gate_meter(cq_plane=1.0, ds_vessel_pad=0.5, q_trenchlane=0.75,
                           trenchlane_rain=0.1, s_drain=0.26, tol_frac=0.10)
    assert not bad


def test_gate_meter_floor_semantics_below_floor_uses_absolute():
    # A1 #9: CQ below 0.1*S_drain -> ABSOLUTE tolerance (0.02*S_drain), no divide-by-near-zero
    s = 0.26
    ok, err = fa.gate_meter(cq_plane=0.001, ds_vessel_pad=0.004, q_trenchlane=0.0,
                            trenchlane_rain=0.0, s_drain=s)                # |err|=0.003 < 0.0052
    assert ok and err == pytest.approx(0.003)
    bad, err2 = fa.gate_meter(cq_plane=0.001, ds_vessel_pad=0.010, q_trenchlane=0.0,
                              trenchlane_rain=0.0, s_drain=s)              # |err|=0.009 > 0.0052
    assert not bad and err2 == pytest.approx(0.009)
    # exactly zero CQ must not raise
    ok0, _ = fa.gate_meter(cq_plane=0.0, ds_vessel_pad=0.0, q_trenchlane=0.0,
                           trenchlane_rain=0.0, s_drain=s)
    assert ok0


# ---------------------------------------------------------------------------
# ParFlow-native vely metering (A1 #4) + sampling self-check (A1 #8)
# ---------------------------------------------------------------------------
def test_plane_flux_from_vely_exact():
    # vely_plane (nt, nz, nx_cols): Darcy flux density [m/day] at the metering face
    vely = np.zeros((3, 2, 4))
    vely[:, 0, 1] = 2.0                     # one face flowing +y at 2 m/d, layer dzs=1.5
    vely[:, 1, 2] = -1.0                    # one face flowing -y, layer dzs=0.5
    times = np.array([0.0, 0.5, 1.0])
    dzs = np.array([1.5, 0.5])
    cq = fa.plane_flux_from_vely(times, vely, DX, DZ, dzs)
    rate = 2.0 * DX * DZ * 1.5 + (-1.0) * DX * DZ * 0.5
    assert cq[-1] == pytest.approx(rate * 1.0, rel=1e-12)
    assert cq[1] == pytest.approx(rate * 0.5, rel=1e-12)


def test_gate_sampling_selfcheck():
    # smooth rate: half-sampling agrees; a single-frame spike: it does not
    times = np.linspace(0.0, 1.0, 41)
    smooth = 1.0 + 0.2 * times
    ok, err = fa.gate_sampling(times, smooth, tol_frac=0.03)
    assert ok and err < 0.001
    spiky = np.zeros(41)
    spiky[19] = 10.0                        # odd index: vanishes under [::2] subsampling
    bad, err2 = fa.gate_sampling(times, spiky, tol_frac=0.03)
    assert not bad and err2 == pytest.approx(1.0)


def test_gate_reach():
    assert fa.gate_reach(cq_plane=0.60, s_drain=0.26, factor=2.0)[0]
    assert not fa.gate_reach(cq_plane=0.40, s_drain=0.26, factor=2.0)[0]


def test_gate_books_pad():
    # all-lane edge sum must close against the lumped identity within 0.5% of rain
    ok, err = fa.gate_books_pad(total_out=3.00, lane_sum=3.012, cum_rain=4.32)
    assert ok and err == pytest.approx(0.012 / 4.32)
    bad, _ = fa.gate_books_pad(total_out=3.00, lane_sum=3.05, cum_rain=4.32)
    assert not bad


def test_gate_books_drift_flat_after_rainoff_jump_passes():
    # iteration-2 amendment: the rain-off trapezoid artifact is a ONE-TIME frozen jump; a real
    # path leak keeps accruing. Gate = |end| <= 1% AND flat over the late recession.
    times = np.concatenate([np.linspace(0, 0.6, 41), np.linspace(0.615, 0.9, 20)])
    err = np.where(times <= 0.6, 0.0005, 0.0097)          # jump at rain-off, then frozen
    ok, end_err, drift = fa.gate_books_drift(times, err, storm_dur=0.6)
    assert ok and end_err == pytest.approx(0.0097) and drift == pytest.approx(0.0)


def test_gate_books_drift_accruing_leak_fails():
    times = np.concatenate([np.linspace(0, 0.6, 41), np.linspace(0.615, 0.9, 20)])
    err = np.where(times <= 0.6, 0.0, (times - 0.6) * 0.02)   # keeps growing in recession
    ok, _end, drift = fa.gate_books_drift(times, err, storm_dur=0.6)
    assert not ok and drift > 0.001


def test_gate_books_drift_large_end_fails():
    times = np.concatenate([np.linspace(0, 0.6, 41), np.linspace(0.615, 0.9, 20)])
    err = np.full(times.size, 0.015)                      # flat but 1.5% > 1%
    ok, end_err, _ = fa.gate_books_drift(times, err, storm_dur=0.6)
    assert not ok and end_err == pytest.approx(0.015)


# ---------------------------------------------------------------------------
# B0 storage-dominance classifier gates (A0 doc §6 + amendments)
# ---------------------------------------------------------------------------
def test_vessel_mean_saturation():
    theta_t = np.full((2, 2, 2), 0.30)
    mask = np.zeros((2, 2, 2), bool)
    mask[:, 0, 0] = True
    theta_t[:, 0, 0] = 0.43 * 0.98                        # vessel nearly saturated
    s = fa.vessel_mean_saturation(theta_t, mask, porosity=0.43)
    assert s == pytest.approx(0.98)


def test_gate_classifier_all_three_conditions():
    ok = fa.gate_classifier(fracs={0.864: 0.700, 8.64: 0.704, 864: 0.698},
                            mean_s_end=0.97, dvol=0.22, s_drain=0.23)
    assert ok["passed"] and ok["rung_spread_pp"] == pytest.approx(0.6)
    # rung disagreement > 1 pp fails
    bad = fa.gate_classifier(fracs={0.864: 0.70, 8.64: 0.72, 864: 0.698},
                             mean_s_end=0.97, dvol=0.22, s_drain=0.23)
    assert not bad["passed"]
    # unsaturated vessel fails
    uns = fa.gate_classifier(fracs={0.864: 0.700, 8.64: 0.704, 864: 0.698},
                             mean_s_end=0.80, dvol=0.22, s_drain=0.23)
    assert not uns["passed"]
    # benefit far from the run's own S_drain fails (per-RUN rule, Codex #7)
    ben = fa.gate_classifier(fracs={0.864: 0.700, 8.64: 0.704, 864: 0.698},
                             mean_s_end=0.97, dvol=0.15, s_drain=0.23)
    assert not ben["passed"]


def test_gate_box_limited():
    # overfill audit (Codex #9): baseline domain-mean saturation or ponded-area triggers
    assert fa.gate_box_limited(base_mean_s_end=0.985, pond_area_frac=0.2)[0]
    assert fa.gate_box_limited(base_mean_s_end=0.90, pond_area_frac=0.95)[0]
    assert not fa.gate_box_limited(base_mean_s_end=0.90, pond_area_frac=0.5)[0]
