"""Tests for g0_report.py -- the G0 gate evaluator (pre-registration 2026-09-23)."""
import numpy as np
import pytest

import g0_report as g


def test_tags_are_the_decks_tags_with_the_closed_subsurface():
    # PF_NOGW=1 (review G0-1): the toe face is FluxConst 0, tagged _nogw
    assert g.tag_for("clay_ref", "A3", 1.0) == "clay_base_nogw_ic-150_sd0.6_dzA3_h3_g26x40x24"
    assert g.tag_for("sand_int", "A1", 0.25) == "sand_base_nogw_ic-150_sd0.15_rr1_dzA1_h3_g104x160x24"
    assert g.tag_for("loam_ref", "A2", 1.0, precond="SMG") == "loam_base_nogw_ic-150_sd0.6_dzA2_pcSMG_h3_g26x40x24"
    assert g.tag_for("clay_ref", "A2", 1.0, precond="SMG", rec_precond="PFMG") == "clay_base_nogw_ic-150_sd0.6_dzA2_pcSMG_recPFMG_h3_g26x40x24"
    assert g.tag_for("loam_int", "A1", 1.0) == "loam_base_nogw_ic-150_sd0.15_rr1_dzA1_h3_g26x40x24"
    assert g.env_for("clay_ref", "A1", 1.0)["PF_NOGW"] == "1"


def test_grids_are_quarter_acre_at_both_dx():
    for dx, (nx, ny, nz) in g.GRIDS.items():
        assert nx * dx == pytest.approx(26.0) and ny * dx == pytest.approx(40.0)
        assert nx * dx * ny * dx >= 1011.7        # 0.25 acre = 1011.7 m^2
        assert nz == 24


def test_three_rung_criterion():
    assert g.evaluate({"A1": 0.50, "A2": 0.40, "A3": 0.395})[0]                       # 10 pp, 0.5 pp
    assert not g.evaluate({"A1": 0.50, "A2": 0.40, "A3": 0.38})[0]                    # 2 pp > 1 pp
    assert g.evaluate({"A1": 0.40, "A2": 0.405, "A3": 0.412})[0]                      # both increments <= 1 pp: converged (prereg §7.1)
    assert not g.evaluate({"A1": 0.40, "A2": 0.42, "A3": 0.435})[0]                   # 2 pp then 1.5 pp: not converged
    assert g.evaluate({"A1": 0.000, "A2": 0.000, "A3": 0.000})[0]                     # degenerate zero-runoff cell: converged
    assert g.evaluate({"A1": 0.362, "A2": 0.386, "A3": 0.387})[0]                     # 2.4 pp then 0.1 pp
    assert g.evaluate({"A1": 0.44, "A2": 0.59})[3] == "missing rung"                  # the reach's two rungs


def test_runoff_fraction_from_synthetic_npz():
    nt, nz, ny, nx = 3, 2, 2, 2
    times = np.array([0.0, 0.5, 1.0])
    press = np.full((nt, nz, ny, nx), -0.5)
    press[:, -1, -1, :] = 0.01                 # constant 1 cm sheet at the outlet row -> steady edge flux
    theta = np.full((nt, nz, ny, nx), 0.2)
    npz = dict(times=times, press=press, theta=theta, x=np.array([0.5, 1.5]), y=np.array([0.5, 1.5]),
               z=np.array([0.5, 1.5]), dx=1.0, dy=1.0, dz=1.0, dz_scale=np.ones(nz), slope_y=0.02,
               edge_sy=0.02, n_man=0.03, rate=0.1, storm_dur=1.0, t_end=1.0, porosity=0.43,
               feature_on=False, nogw=False, trench_w=np.nan, setback_cells=0,
               rain_schedule=np.array([[0.0, 1.0, 0.1]]))
    f_e, f_i, books, stalled, loss, f_se, f_man = g.runoff_fraction(npz)
    assert stalled is False and np.isfinite(loss) and np.isfinite(f_se)   # synthetic field: finiteness only
    # identity: rain 0.4 m3, dSoil 0, dPond 0 -> total_out = 0.4 -> f_i = 1.0
    assert f_i == pytest.approx(1.0)
    assert np.isfinite(f_e) and f_e > 0       # steady sheet at the edge row -> a positive metered fraction


def test_clean_run_dir_removes_a_used_directory(tmp_path, monkeypatch):
    import run_g0_local as rl
    monkeypatch.setattr(rl, "RUN_DIR", str(tmp_path))
    d = tmp_path / "runs" / "some_tag"; d.mkdir(parents=True); (d / "x.out.press.00007.pfb").write_text("stale")
    rl.clean_run_dir("some_tag")
    assert not d.exists()


def test_a4_extension_evaluates_the_three_finest_rungs():
    ok, d21, d32, why = g.evaluate({"A1": 0.456, "A2": 0.510, "A3": 0.530, "A4": 0.537})
    assert ok and d21 == pytest.approx(2.0, abs=0.01) and d32 == pytest.approx(0.7, abs=0.01) and "[A2-A4]" in why
    ok2, *_ = g.evaluate({"A1": 0.456, "A2": 0.510, "A3": 0.530})
    assert not ok2                                              # 5.4 then 2.0 pp: not converged on A1-A3


def test_recession_only_levers_are_tagged_and_the_lever_table_has_no_duplicates():
    # prereg §7.15: a recession-only rerun of a completed storm is its own tagged realization
    assert g.tag_for("loam_ref", "A2", 0.25, rec_precond="SMG") == "loam_base_nogw_ic-150_sd0.6_dzA2_recSMG_h3_g104x160x24"
    assert g.tag_for("loam_ref", "A2", 0.25, rec_substeps=20, rec_tol="1e-5") == \
        "loam_base_nogw_ic-150_sd0.6_dzA2_recss20_rectol1e-5_h3_g104x160x24"
    assert g.env_for("clay_ref", "A3", 0.25, rec_substeps=20, rec_tol="1e-5")["PF_REC_SUBSTEPS"] == "20"
    assert len(set(g.LEVERS)) == len(g.LEVERS)
    assert all(rtol != tol for (_, _, _, tol, _, rtol, _, _) in g.LEVERS)
    # prereg §7.16: the convergence-failure budget, global or recession-only
    assert g.tag_for("clay_ref", "A2", 0.25, maxfail=9) == "clay_base_nogw_ic-150_sd0.6_dzA2_mf9_h3_g104x160x24"
    assert g.tag_for("loam_ref", "A2", 0.25, rec_maxfail=9) == "loam_base_nogw_ic-150_sd0.6_dzA2_recmf9_h3_g104x160x24"
    assert g.env_for("clay_ref", "A2", 0.25, maxfail=9)["PF_MAXFAIL"] == "9"
    # the deck drops _recss<n> when it equals the storm's substeps: the driver's tag must follow the deck's
    assert g.tag_for("clay_ref", "A2", 0.25, tol="1e-5", rec_substeps=20, maxfail=9, substeps=20) == \
        "clay_base_nogw_ic-150_sd0.6_tol1e-5_dzA2_mf9_h3_g104x160x24"
    assert g.tag_for("clay_ref", "A2", 0.25, tol="1e-5", rec_substeps=20, maxfail=9, substeps=5) == \
        "clay_base_nogw_ic-150_sd0.6_tol1e-5_dzA2_recss20_mf9_h3_g104x160x24"


def test_storm_source_requires_a_complete_storm(tmp_path, monkeypatch):
    import run_g0_local as rl
    monkeypatch.setattr(rl, "RUN_DIR", str(tmp_path))
    src, d, ok = rl.storm_source("loam_ref", "A2", 0.25, "PFMG", "EtaConstant", "1e-6")
    assert src == "loam_base_nogw_ic-150_sd0.6_dzA2_h3_g104x160x24" and not ok
    (tmp_path / "runs" / src).mkdir(parents=True)
    log = tmp_path / "runs" / src / f"{src}_storm.out.log"
    log.write_text("Sequence #  Time  dt  Dumpfile #  Recompute?\n  000001     3.000000e-01   1.0e-03 p\n")
    assert not rl.storm_source("loam_ref", "A2", 0.25, "PFMG", "EtaConstant", "1e-6")[2]   # 0.3 of 0.6 d
    log.write_text("Sequence #  Time  dt  Dumpfile #  Recompute?\n  000001     6.000000e-01   1.0e-03 p\n")
    assert rl.storm_source("loam_ref", "A2", 0.25, "PFMG", "EtaConstant", "1e-6")[2]


def test_two_rung_stage2_set_is_evaluated_on_criterion_three_only():
    # prereg §2 registers stage 2 (0.25 m) as A2/A3: |A3-A2| <= 1 pp decides; criterion 2 is not evaluable
    ok, d21, d32, why = g.evaluate({"A2": 0.3859, "A3": 0.3942})
    assert ok and np.isnan(d21) and d32 == pytest.approx(0.83, abs=0.01) and "two-rung" in why
    ok2, _, d32b, why2 = g.evaluate({"A2": 0.40, "A3": 0.42})
    assert not ok2 and d32b == pytest.approx(2.0, abs=0.01) and ">" in why2
    assert g.evaluate({"A1": 0.44, "A2": 0.59})[3] == "missing rung"                  # A1/A2 alone is not the registered set


def test_single_registered_rung_null_cell():
    # sand at 0.25 m is registered as A3 only (prereg §2): zero runoff on that rung is the null PASS
    ok, _, _, why = g.evaluate({"A3": 0.0})
    assert ok and "null cell" in why
    assert g.evaluate({"A3": -0.0046})[0]                          # the identity meter's books noise at 0.25 m
    assert not g.evaluate({"A3": 0.05})[0]                         # a single rung with runoff is not evaluable
    assert g.evaluate({"A3": 0.05})[3] == "missing rung"
