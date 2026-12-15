"""The chunk grid of the 0.9 d dry-clay featureless control (registration §6.1, reviewer's accept 2026-12-15)."""
import numpy as np
import pytest

import clay_control as cc


def test_grid_ends_and_switch():
    t = cc.nominal_times()
    assert t[0] == 0.0
    assert abs(t[-1] - 0.9) < 1e-12
    assert np.any(np.abs(t - 0.6) < 1e-12)
    assert np.all(np.diff(t) > 0)


def test_grid_is_on_the_host_clock():
    t = cc.nominal_times()
    d = np.diff(t)
    assert np.allclose(np.round(d / cc.ph.BASE) * cc.ph.BASE, d, atol=1e-12, rtol=0)
    assert np.allclose(np.round(t / cc.ph.BASE) * cc.ph.BASE, t, atol=1e-9, rtol=0)


def test_grid_chunk_lengths():
    t = cc.nominal_times()
    d, t0 = np.diff(t), t[:-1]
    rain = t0 < 0.6 - 1e-9
    assert d[rain].max() <= cc.w.DT_STORM + 1e-12
    assert d[~rain].max() <= cc.w.DT_REC + 1e-12
    assert np.allclose(d[:10], cc.w.DT_STORM)
    # every chunk but the one before the switch and the last is a full nominal chunk
    full = np.where(rain, cc.w.DT_STORM, cc.w.DT_REC)
    short = np.flatnonzero(np.abs(d - full) > 1e-12)
    assert set(short.tolist()) <= {int(np.flatnonzero(rain)[-1]), len(d) - 1}


def test_no_chunk_crosses_the_switch():
    t = cc.nominal_times()
    assert not np.any((t[:-1] < 0.6 - 1e-12) & (t[1:] > 0.6 + 1e-12))


def test_construction_kwargs_match_w4b3e_a3():
    k = cc.CONTROL_KW
    assert k == dict(host_tol_factor=1e-3, host_max_step_frac=0.03125, host_restart_split=2, host_abort_rung=True)
    cfg = cc.clay_box()
    assert (cfg.soil, cfg.nx, cfg.ny, cfg.nz, cfg.tfg, cfg.y_upper, cfg.sump_cells) == ("clay", 12, 20, 48, False, "flux0", ())
    assert cc.IC == ("const", -150.0)


def test_refuses_existing_directory(tmp_path):
    with pytest.raises(FileExistsError):
        cc.check_fresh(str(tmp_path))


@pytest.mark.skipif(not __import__("os").path.exists(cc.A3_CTL), reason="the W4b-3e archive is not on this machine")
def test_control_series_on_the_real_a3_ctl():
    s = cc.control_series(cc.A3_CTL)
    assert s["t"].size == 191 and s["t"][0] == 0.0 and abs(s["t"][-1] - 0.437363) < 1e-9
    assert abs(s["rain"][-1] - 2.624178) < 1e-9                      # ledger net_top_in
    assert abs(s["dS"][-1] - 1.31449111227165) < 1e-9                # ledger dS
    assert abs(s["lane_all"][-1] - 1.3052896382247283) < 1e-9        # ledger overland_out (one outflow edge)
    assert abs(s["resid"][-1] - 0.00018293789351972467) < 1e-12
    for k in ("rain", "lane_all", "dS", "resid", "resid_ss"):
        assert np.all(np.isfinite(s[k])) and s[k][0] == 0.0


def test_control_series_rejects_mismatched_lane_times(tmp_path):
    import json
    rows = [dict(t0=0.0, dt=0.1, net_top_in=1.0, dS=0.5, resid=0.0, resid_ss=0.0)]
    p = tmp_path / "c.npz"
    np.savez(p, rows=json.dumps(rows), lane_all=np.array([[0.0, 0.2], [0.0, 0.5]]))
    with pytest.raises(ValueError):
        cc.control_series(str(p))


def _series(t, rain, lane, dS):
    t = np.asarray(t, float)
    return dict(t=t, rain=np.asarray(rain, float), lane_all=np.asarray(lane, float), dS=np.asarray(dS, float),
                resid=np.zeros_like(t), resid_ss=np.zeros_like(t))


def test_interp_cross_check_identity_and_offset():
    t = np.linspace(0.0, 0.4, 41)
    ref = _series(t, 2.0 * t, 0.5 * t, 1.0 * t)
    new = _series(np.linspace(0.0, 0.4, 17), 2.0 * np.linspace(0.0, 0.4, 17), 0.5 * np.linspace(0.0, 0.4, 17), np.linspace(0.0, 0.4, 17))
    x = cc.interp_cross_check(new, ref)
    assert x["n"] == 40 and abs(x["worst_lane_pct"]) < 1e-12 and abs(x["worst_dS_pct"]) < 1e-12
    new2 = dict(new, lane_all=new["lane_all"] + 0.01 * new["rain"])        # +1 % of rain everywhere
    assert abs(cc.interp_cross_check(new2, ref)["worst_lane_pct"] - 1.0) < 1e-9


def test_first_chunk_books_split():
    rows = [dict(resid=2.742e-05, dS_ss=2.799e-05, net_top_in=0.0208)]
    b = cc.books_split(rows)
    assert abs(b["resid_pct"] - 100 * 2.742e-05 / 0.0208) < 1e-12
    assert abs(b["resid_ss_pct"] - 100 * (2.742e-05 - 2.799e-05) / 0.0208) < 1e-12
