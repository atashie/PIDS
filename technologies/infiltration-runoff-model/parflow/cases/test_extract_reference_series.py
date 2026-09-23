"""Tests for extract_reference_series.py -- W0 of the represented-network plan (rev. 3).

The extractor turns a 4-D ParFlow summary npz (trench_<tag>.npz) into ONE small npz of 1-D time
series + metadata for the validation ladder (plan §5). The rule under test: every series is
produced by the SAME feature_analysis / fo_report / spike_a0_analyze meter the binding records used
(never re-derived), and the file round-trips with nothing but 1-D arrays and scalars.

Fixtures are tiny hand-computable synthetic runs shaped exactly like the deck's npz.

Run (WSL pids-fem / Mac .venv):  cd parflow/cases && python -m pytest test_extract_reference_series.py -q
"""
import os

import numpy as np
import pytest

import feature_analysis as fa
import extract_reference_series as ers


# ---------------------------------------------------------------------------
# synthetic run builder: (nt, nz, ny, nx) with a trench box over the middle columns
# ---------------------------------------------------------------------------
def _synthetic(family="fo", nt=5, nz=2, ny=4, nx=4, dx=0.5, dy=0.5, dz=0.5, two_storm=False):
    times = np.linspace(0.0, 0.4, nt)
    rate, sd = 0.5, 0.2
    x = (np.arange(nx) + 0.5) * dx
    y = (np.arange(ny) + 0.5) * dy
    z = (np.arange(nz) + 0.5) * dz
    press = np.full((nt, nz, ny, nx), -0.5)
    # a pond that grows in ONE trench column (col 1, row 0) on the top layer
    for t in range(nt):
        press[t, -1, 0, 1] = 0.01 * t
    theta0 = 0.20
    theta = np.full((nt, nz, ny, nx), theta0)
    # vessel (trench cols 1..2, all rows, top layer) wets up linearly: +0.02 per frame
    for t in range(nt):
        theta[t, -1, :, 1:3] = theta0 + 0.02 * t
    # metered plane flux density [m/day]: constant 0.1 across the trench columns, top layer only
    vely = np.zeros((nt, nz, nx))
    vely[:, -1, 1:3] = 0.1
    npz = dict(
        x=x, y=y, z=z, times=times, press=press, theta=theta,
        porosity=0.43, feat_porosity=0.43, theta_percell=True,
        dx=dx, dy=dy, dz=dz, L=nx * dx, W=ny * dy, H=nz * dz, domain_h=nz * dz,
        slope_x=0.05, slope_y=0.02, edge_sy=0.02, n_man=0.03, z_wt=0.35, h_ext=0.2, Ks=0.148,
        feat_Ks=864.0, feat_box=np.array([0.5, 1.5, 0.0, ny * dy, dz, nz * dz]),
        feature_on=True, trench_w=0.3, trench_depth=dz, setback_cells=0,
        dz_scale=np.ones(nz), zgrowth=1.0, rate=rate, storm_dur=sd, t_end=times[-1], nogw=False,
        precond="PFMG", eta_choice="EtaConstant", eff_width=0.5 * 2, trench_cols=np.array([1, 2]),
        pad_on=(family == "pad"), tfg=True, pad_len=0.6, berm_sy=0.05, pad_sy=0.02, gap_side="left",
        fo_mode=(family != "pad"), fo_closed=False, well_on=(family == "rc"),
        well_box=(np.array([0.5, 1.5, (ny - 1) * dy, ny * dy, 0.0, dz]) if family == "rc"
                  else np.array([np.nan] * 6)),
        ic_psi=np.nan, toe_drop=0.35, toe_rows=1,
        gap_cols=np.array([0], int) if family == "pad" else np.array([], int),
        strips_names=np.array(["catch", "berm", "pad"]),
        strips_y0=np.array([0.0, 1.0, 1.5]), strips_y1=np.array([1.0, 1.5, 2.0]),
        meter_jpair=np.array([ny - 2, ny - 1]) if family == "pad" else np.array([-1, -1]),
        meter_sy_pair=np.array([0.02, 0.02]), meter_delev=-0.01,
        vely_plane=vely, vely_mode="faces", vely_missing=0,
        rain_schedule=(np.array([[0.0, 0.1, rate], [0.2, 0.3, rate]]) if two_storm
                       else np.array([[0.0, sd, rate]])),
        two_storm=two_storm, basal_on=False, runon_on=False,
    )
    return npz


# ---------------------------------------------------------------------------
# common series
# ---------------------------------------------------------------------------
def test_common_series_shapes_and_time_axis():
    npz = _synthetic()
    s = ers.extract(npz, family="fo")
    nt = npz["times"].size
    for k in ers.SERIES_KEYS_COMMON:
        assert k in s, k
        assert np.asarray(s[k]).shape == (nt,), k
    assert np.allclose(s["times"], npz["times"])


def test_cum_rain_is_schedule_aware():
    npz = _synthetic(two_storm=True)
    s = ers.extract(npz, family="fo")
    area = npz["L"] * npz["W"]
    expect = fa.cum_rain_series(npz["times"], area, 0.0, 0.0, npz["rain_schedule"])
    assert np.allclose(s["cum_rain"], expect)
    # NOT the single-storm formula
    assert not np.allclose(s["cum_rain"], 0.5 * area * np.minimum(npz["times"], 0.2))


def test_pond_and_pond_trench_by_hand():
    npz = _synthetic()
    s = ers.extract(npz, family="fo")
    cell = npz["dx"] * npz["dy"]
    # only cell (row 0, col 1) ponds: d = 0.01*t
    expect = 0.01 * np.arange(npz["times"].size) * cell
    assert np.allclose(s["pond"], expect)
    assert np.allclose(s["pond_trench"], expect)      # col 1 IS a trench column
    npz2 = _synthetic()
    npz2["trench_cols"] = np.array([2])                # move the trench off the ponded column
    npz2["feat_box"] = np.array([1.0, 1.5, 0.0, 2.0, 0.5, 1.0])
    s2 = ers.extract(npz2, family="fo")
    assert np.allclose(s2["pond_trench"], 0.0)


def test_soil_storage_uses_corrected_theta_and_dz_scale():
    npz = _synthetic()
    s = ers.extract(npz, family="fo")
    th = fa.corrected_theta(npz)
    vol = npz["dx"] * npz["dy"] * npz["dz"] * npz["dz_scale"][None, :, None, None]
    expect = (th * vol).sum(axis=(1, 2, 3))
    assert np.allclose(s["W_soil"], expect)


def test_vessel_storage_by_hand_and_s_drain_is_max():
    npz = _synthetic()
    s = ers.extract(npz, family="fo")
    # vessel = top layer, 2 cols x 4 rows = 8 cells of 0.125 m3; dtheta = 0.02*t
    expect = 0.02 * np.arange(npz["times"].size) * 8 * 0.125
    assert np.allclose(s["vessel_V"], expect)
    assert s["s_drain"] == pytest.approx(expect.max())


def test_cq_cum_is_plane_flux_from_vely_at_trench_cols():
    npz = _synthetic()
    s = ers.extract(npz, family="fo")
    # rate = 0.1 m/d * 2 cols * (dx*dz=0.25 m2) = 0.05 m3/d, cumulative = 0.05 * t
    assert np.allclose(s["cq_cum"], 0.05 * npz["times"])
    assert s["cq"] == pytest.approx(0.05 * npz["times"][-1])


def test_intake_cum_is_vessel_plus_outfall():
    npz = _synthetic()
    s = ers.extract(npz, family="fo")
    assert np.allclose(s["intake_cum"], s["vessel_V"] + s["cq_cum"])


def test_vessel_mean_saturation_series():
    npz = _synthetic()
    s = ers.extract(npz, family="fo")
    expect = (0.20 + 0.02 * np.arange(npz["times"].size)) / 0.43
    assert np.allclose(s["vessel_S"], expect)


def test_stalled_flag_carried_from_analyze_run():
    npz = _synthetic()
    s = ers.extract(npz, family="fo")
    assert s["stalled"] is False
    npz["times"] = npz["times"][:2]                    # truncate the storm -> stall
    for k in ("press", "theta", "vely_plane"):
        npz[k] = npz[k][:2]
    s2 = ers.extract(npz, family="fo")
    assert s2["stalled"] is True


# ---------------------------------------------------------------------------
# family-specific meters
# ---------------------------------------------------------------------------
def test_fo_family_uses_last_interior_face_meter_and_edge_sy():
    npz = _synthetic(family="fo")
    s = ers.extract(npz, family="fo")
    edge = fa.overland_edge_flux(npz["times"], npz["press"], npz["edge_sy"], npz["n_man"], npz["dx"])
    assert np.allclose(s["edge_cum"], edge)
    assert s["meter"] == "fo_last_interior_face"


def test_pad_family_reports_lane_fluxes():
    npz = _synthetic(family="pad")
    s = ers.extract(npz, family="pad")
    assert s["meter"] == "pad_meter_jpair"
    for k in ("edge_gap_cum", "edge_trenchlane_cum"):
        assert np.asarray(s[k]).shape == npz["times"].shape
    gap = fa.lane_edge_flux(npz["times"], npz["press"], np.array([0]), npz["pad_sy"], npz["n_man"], npz["dx"])
    assert np.allclose(s["edge_gap_cum"], gap)


def test_rc_family_recharge_excludes_feature_and_well_boxes():
    npz = _synthetic(family="rc")
    s = ers.extract(npz, family="rc")
    assert "recharge" in s and np.asarray(s["recharge"]).shape == npz["times"].shape
    layer_vol = npz["dx"] * npz["dy"] * npz["dz"] * npz["dz_scale"]
    expect, _ = fa.soil_recharge(fa.corrected_theta(npz), npz["x"], npz["y"], npz["z"], layer_vol,
                                 [npz["feat_box"], npz["well_box"]])
    assert np.allclose(s["recharge"], expect)
    # the vessel wets up but the SOIL (outside the boxes) does not -> recharge stays 0
    assert np.allclose(s["recharge"], 0.0)


# ---------------------------------------------------------------------------
# file round trip + manifest
# ---------------------------------------------------------------------------
def test_write_and_reload_round_trip(tmp_path):
    npz = _synthetic()
    s = ers.extract(npz, family="fo")
    p = ers.write_series(str(tmp_path / "fo_test.npz"), s, source="trench_test.npz")
    with np.load(p, allow_pickle=False) as z:
        keys = set(z.files)
        assert "times" in keys and "cq_cum" in keys and "meta_source" in keys
        assert z["times"].shape == npz["times"].shape
        assert str(z["meta_source"]) == "trench_test.npz"
        assert float(z["meta_feat_Ks"]) == 864.0
        assert z["meta_feat_box"].shape == (6,)
    assert os.path.getsize(p) < 200_000            # small: series + metadata only


def test_compare_against_banked():
    ok, rel = ers.compare_banked(12.64, 12.60, tol=0.005)
    assert ok and rel == pytest.approx(0.04 / 12.60)      # relative to the BANKED value
    ok2, _ = ers.compare_banked(12.64, 13.00, tol=0.005)
    assert not ok2


def test_run_table_families_are_known():
    for key, (fn, fam, banked) in ers.RUNS.items():
        assert fam in ("fo", "pad", "rc"), key
        assert fn.startswith("trench_") and fn.endswith(".npz"), key
