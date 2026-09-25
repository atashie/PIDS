"""Tests for g0_report.py -- the G0 gate evaluator (pre-registration 2026-09-23, reconciled §7.17 after the
Codex review of 2026-09-25: verdicts need the cell x DX context; the null control is its own verdict)."""
import os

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


def test_storm_substeps_are_tagged_for_g0_and_the_legacy_name_is_still_derivable():
    # Codex G0-S2-03: ss5 and ss20 were one file name; G0 now tags _ss20 (PF_TAG_SUBSTEPS=1), reference tags unchanged
    assert g.tag_for("clay_ref", "A3", 1.0, substeps=20) == "clay_base_nogw_ic-150_sd0.6_dzA3_ss20_h3_g26x40x24"
    assert g.tag_for("clay_ref", "A3", 1.0, substeps=5) == g.tag_for("clay_ref", "A3", 1.0)
    assert g.tag_for("clay_ref", "A3", 1.0, substeps=20, tag_substeps=False) == "clay_base_nogw_ic-150_sd0.6_dzA3_h3_g26x40x24"
    assert g.tag_for("clay_ref", "A2", 1.0, tol="1e-5", substeps=20, precond="SMG", rec_precond="PFMG") == \
        "clay_base_nogw_ic-150_sd0.6_tol1e-5_dzA2_ss20_pcSMG_recPFMG_h3_g26x40x24"
    lv = g.Lever("PFMG", "EtaConstant", "", "1e-6", 0, "", 3, 0, 20)
    paths = g.summary_paths("/r", "clay_ref", "A3", 1.0, lv)
    assert [os.path.basename(p) for p, _ in paths] == ["trench_clay_base_nogw_ic-150_sd0.6_dzA3_ss20_h3_g26x40x24.npz",
                                                       "trench_clay_base_nogw_ic-150_sd0.6_dzA3_h3_g26x40x24.npz"]
    assert [legacy for _, legacy in paths] == [False, True]
    assert len(g.summary_paths("/r", "clay_ref", "A3", 1.0, lv._replace(ss=5))) == 1


def test_grids_are_quarter_acre_at_both_dx():
    for dx, (nx, ny, nz) in g.GRIDS.items():
        assert nx * dx == pytest.approx(26.0) and ny * dx == pytest.approx(40.0)
        assert nx * dx * ny * dx >= 1011.7        # 0.25 acre = 1011.7 m^2
        assert nz == 24


def test_registered_sets():
    assert g.registered_rungs("clay_ref", 1.0) == ("A1", "A2", "A3")
    assert g.registered_rungs("sand_int", 1.0) == ("A1", "A2", "A3")
    assert g.registered_rungs("loam_ref", 0.25) == ("A2", "A3")
    assert g.registered_rungs("sand_int", 0.25) == ("A3",)


def test_three_rung_criterion_at_1m():
    ev = lambda f: g.evaluate(f, "loam_ref", 1.0)
    assert ev({"A1": 0.50, "A2": 0.40, "A3": 0.395}).passed                       # 10 pp, 0.5 pp
    assert not ev({"A1": 0.50, "A2": 0.40, "A3": 0.38}).passed                    # 2 pp > 1 pp
    assert ev({"A1": 0.40, "A2": 0.405, "A3": 0.412}).passed                      # both increments <= 1 pp (§7.1)
    assert not ev({"A1": 0.40, "A2": 0.42, "A3": 0.435}).passed                   # 2 pp then 1.5 pp: not converged
    v = ev({"A1": 0.362, "A2": 0.386, "A3": 0.387})
    assert v.passed and v.status == "CONVERGED" and v.window == ("A1", "A2", "A3")
    assert v.criteria == {"c1_registered_rungs": "PASS", "c2_decreasing": "PASS", "c3_finest_le_1pp": "PASS"}
    v2 = ev({"A1": 0.44, "A2": 0.59})                                              # the reach's two rungs
    assert not v2.passed and v2.status == "NOT_EVALUABLE" and "missing registered rung(s) A3" in v2.reason
    assert v2.criteria["c1_registered_rungs"] == "FAIL"


def test_codex_counterexamples_fail_outside_their_context():
    # Codex G0-S2-01: these all PASSED the context-free evaluator
    assert g.evaluate({"A1": 0.009}, "loam_ref", 1.0).status == "NOT_EVALUABLE"
    assert g.evaluate({"A4": -0.009}, "loam_ref", 1.0).status == "NOT_EVALUABLE"
    assert g.evaluate({"A4": -0.009}, "sand_int", 0.25).status == "NOT_EVALUABLE"         # A3 is the registered rung
    assert g.evaluate({"A2": 0.4, "A3": 0.405}, "loam_ref", 1.0).status == "NOT_EVALUABLE"  # stage 1 needs A1
    assert g.evaluate({"A2": 0.4, "A3": 0.405}, "loam_ref", 0.25).passed                   # the registered stage-2 set
    v = g.evaluate({"A1": 0.10, "A2": 0.12, "A3": 0.15, "A4": 0.155}, "clay_ref", 1.0)
    assert not v.passed and v.window == ("A1", "A2", "A3") and "A4 unused" in v.reason    # increasing: no §7.12 trigger


def test_a4_extension_only_on_its_trigger():
    v = g.evaluate({"A1": 0.456, "A2": 0.510, "A3": 0.530, "A4": 0.537}, "loam_int", 1.0)
    assert v.passed and v.window == ("A2", "A3", "A4") and v.d21 == pytest.approx(2.0, abs=0.01) and v.d32 == pytest.approx(0.7, abs=0.01)
    assert not g.evaluate({"A1": 0.456, "A2": 0.510, "A3": 0.530}, "loam_int", 1.0).passed   # 5.4 then 2.0 pp on A1-A3
    # A3 increment already <= 1 pp: an A4 file present anyway does not move the window
    v2 = g.evaluate({"A1": 0.362, "A2": 0.386, "A3": 0.393, "A4": 0.40}, "loam_ref", 1.0)
    assert v2.passed and v2.window == ("A1", "A2", "A3") and "A4 unused" in v2.reason
    # stage 2 (deviation 14): trigger = finest increment > 1 pp, no decreasing clause (no A1 to judge it by)
    v3 = g.evaluate({"A2": 0.6116, "A3": 0.6268, "A4": 0.6264}, "clay_ref", 0.25)
    assert v3.passed and v3.window == ("A2", "A3", "A4") and v3.d32 == pytest.approx(0.04, abs=0.01)


def test_two_rung_stage2_set_is_evaluated_on_criterion_three_only():
    v = g.evaluate({"A2": 0.3859, "A3": 0.3942}, "loam_ref", 0.25)
    assert v.passed and np.isnan(v.d21) and v.d32 == pytest.approx(0.83, abs=0.01) and "two-rung" in v.reason
    assert v.criteria["c2_decreasing"] == "NOT_EVALUABLE" and v.criteria["c3_finest_le_1pp"] == "PASS"
    v2 = g.evaluate({"A2": 0.40, "A3": 0.42}, "loam_ref", 0.25)
    assert not v2.passed and v2.status == "NOT_CONVERGED" and v2.d32 == pytest.approx(2.0, abs=0.01)


def test_null_control_is_its_own_verdict_with_separate_tolerances():
    # sand_int: edge exactly zero; identity within the books tripwire; the actual values are printed, not "= 0"
    v = g.evaluate({"A3": 0.0}, "sand_int", 0.25, "edge")
    assert v.passed and v.status == "NULL_CONTROL" and "f(A3) = +0.0000" in v.reason
    assert not g.evaluate({"A3": 0.009}, "sand_int", 0.25, "edge").passed                # 0.9 % metered runoff is not zero
    assert g.evaluate({"A3": -0.0046}, "sand_int", 0.25, "identity").passed              # water-content noise at 0.25 m
    assert "-0.0046" in g.evaluate({"A3": -0.0046}, "sand_int", 0.25, "identity").reason
    assert not g.evaluate({"A3": -0.012}, "sand_int", 0.25, "identity").passed           # beyond the tripwire
    v1 = g.evaluate({"A1": 0.0, "A2": 0.0, "A3": 0.0}, "sand_int", 1.0, "edge")
    assert v1.passed and v1.status == "NULL_CONTROL" and v1.criteria["null_zero_runoff"] == "PASS"
    assert g.evaluate({"A3": 0.0}, "sand_int", 1.0, "edge").status == "NOT_EVALUABLE"    # 1 m registers three rungs
    assert g.evaluate({"A3": 0.05}, "loam_ref", 0.25).status == "NOT_EVALUABLE"          # a runoff cell has no single-rung rule


def test_lever_table_and_selection_rule():
    assert len(set(g.LEVERS)) == len(g.LEVERS)
    assert all(lv.rtol != lv.tol for lv in g.LEVERS)
    d = g.Lever("PFMG", "EtaConstant", "", "1e-6", 0, "", 3, 0, 5)
    assert g.lever_count(d) == 0
    assert g.lever_count(d._replace(tol="1e-5", ss=20)) == 2                 # the counted 1 m clay A2 realization
    assert g.lever_count(d._replace(tol="1e-5", ss=20, pc="SMG", rpc="PFMG")) == 4   # its duplicate: not preferred
    assert g.lever_label(d._replace(tol="1e-7")) == "PFMG tol7"
    assert g.lever_label(d._replace(ss=20, rss=20, mf=9)) == "PFMG/recss20 mf9 ss20"


def test_runoff_fraction_from_synthetic_npz_and_meter_states():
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
    m = g.runoff_fraction(npz)
    assert m.stalled is False and np.isfinite(m.loss) and np.isfinite(m.f_storm_end)   # synthetic field: finiteness only
    assert m.f_ident == pytest.approx(1.0)     # identity: rain 0.4 m3, dSoil 0, dPond 0 -> total_out = 0.4
    assert np.isfinite(m.f_edge) and m.f_edge > 0 and m.meter == "manning-fallback"
    npz["overlandsum"] = np.zeros((nt, 1, ny, nx))        # a genuine zero meter is a valid zero, not a fallback
    m0 = g.runoff_fraction(dict(npz, overlandsum_missing=0))
    assert m0.f_edge == 0.0 and m0.meter == "overlandsum"
    assert g.runoff_fraction(npz).meter.startswith("overlandsum (legacy")
    assert g.runoff_fraction(dict(npz, overlandsum_missing=2)).meter == "MISSING"


def test_clean_run_dir_removes_a_used_directory(tmp_path, monkeypatch):
    import run_g0_local as rl
    monkeypatch.setattr(rl, "RUN_DIR", str(tmp_path))
    d = tmp_path / "runs" / "some_tag"; d.mkdir(parents=True); (d / "x.out.press.00007.pfb").write_text("stale")
    rl.clean_run_dir("some_tag")
    assert not d.exists()


def test_recession_only_levers_are_tagged():
    # prereg §7.15: a recession-only rerun of a completed storm is its own tagged realization
    assert g.tag_for("loam_ref", "A2", 0.25, rec_precond="SMG") == "loam_base_nogw_ic-150_sd0.6_dzA2_recSMG_h3_g104x160x24"
    assert g.tag_for("loam_ref", "A2", 0.25, rec_substeps=20, rec_tol="1e-5") == \
        "loam_base_nogw_ic-150_sd0.6_dzA2_recss20_rectol1e-5_h3_g104x160x24"
    assert g.env_for("clay_ref", "A3", 0.25, rec_substeps=20, rec_tol="1e-5")["PF_REC_SUBSTEPS"] == "20"
    # prereg §7.16: the convergence-failure budget, global or recession-only
    assert g.tag_for("clay_ref", "A2", 0.25, maxfail=9) == "clay_base_nogw_ic-150_sd0.6_dzA2_mf9_h3_g104x160x24"
    assert g.tag_for("loam_ref", "A2", 0.25, rec_maxfail=9) == "loam_base_nogw_ic-150_sd0.6_dzA2_recmf9_h3_g104x160x24"
    assert g.env_for("clay_ref", "A2", 0.25, maxfail=9)["PF_MAXFAIL"] == "9"
    # the deck drops _recss<n> when it equals the storm's substeps: the driver's tag must follow the deck's
    assert g.tag_for("clay_ref", "A2", 0.25, tol="1e-5", rec_substeps=20, maxfail=9, substeps=20, tag_substeps=False) == \
        "clay_base_nogw_ic-150_sd0.6_tol1e-5_dzA2_mf9_h3_g104x160x24"
    assert g.tag_for("clay_ref", "A2", 0.25, tol="1e-5", rec_substeps=20, maxfail=9, substeps=5) == \
        "clay_base_nogw_ic-150_sd0.6_tol1e-5_dzA2_recss20_mf9_h3_g104x160x24"


KINSOL_OK = "KINSol return value 1\n---KINSOL_SUCCESS\n"
KINSOL_FAIL = "KINSol return value 8\n---KINSOL_KRYLOV_FAILURE\n"
TABLE = "Sequence #  Time  dt  Dumpfile #  Recompute?\n  000001     {t:e}   1.0e-03 p\n"


def _stage(d, name, t, kinsol):
    (d / f"{name}.out.log").write_text(TABLE.format(t=t))
    (d / f"{name}.out.kinsol.log").write_text(kinsol)


def test_storm_source_requires_a_complete_storm_with_a_successful_final_solve(tmp_path, monkeypatch):
    import run_g0_local as rl
    monkeypatch.setattr(rl, "RUN_DIR", str(tmp_path))
    src, d, ok = rl.storm_source("loam_ref", "A2", 0.25, "PFMG", "EtaConstant", "1e-6")
    assert src == "loam_base_nogw_ic-150_sd0.6_dzA2_h3_g104x160x24" and not ok
    dd = tmp_path / "runs" / src; dd.mkdir(parents=True)
    _stage(dd, f"{src}_storm", 0.3, KINSOL_OK)
    assert not rl.storm_source("loam_ref", "A2", 0.25, "PFMG", "EtaConstant", "1e-6")[2]   # 0.3 of 0.6 d
    _stage(dd, f"{src}_storm", 0.6, KINSOL_OK + KINSOL_FAIL)
    assert not rl.storm_source("loam_ref", "A2", 0.25, "PFMG", "EtaConstant", "1e-6")[2]   # at 0.6 d but the final solve failed
    _stage(dd, f"{src}_storm", 0.6, KINSOL_FAIL + KINSOL_OK)
    assert rl.storm_source("loam_ref", "A2", 0.25, "PFMG", "EtaConstant", "1e-6")[2]       # recovered failure: complete
    # ss20 request -> the _ss20 source name (its own directory)
    assert rl.storm_source("loam_ref", "A2", 0.25, "PFMG", "EtaConstant", "1e-6", substeps=20)[0] == \
        "loam_base_nogw_ic-150_sd0.6_dzA2_ss20_h3_g104x160x24"


def _npz(path, **extra):
    base = dict(phases_complete=np.array([True, True]), substeps=5, storm_source="")
    base.update(extra)
    np.savez(path, **base)


def test_resume_rule_done_stalled_mismatch_and_archive(tmp_path, monkeypatch):
    import run_g0_local as rl
    monkeypatch.setattr(rl, "RUN_DIR", str(tmp_path))
    (tmp_path / "summaries").mkdir(); (tmp_path / "runs").mkdir(); (tmp_path / "logs").mkdir()
    env = {"PF_SUBSTEPS": "5", "PF_NOGW": "1", "PF_P": "2", "PF_Q": "2"}
    s = tmp_path / "summaries" / "trench_t.npz"
    _npz(s, config=pf_config(env))
    assert rl.summary_state(str(s), env, 5) == "done"
    assert rl.summary_state(str(s), dict(env, PF_P="1", PF_Q="1"), 5) == "done"            # topology is not the realization
    assert rl.summary_state(str(s), dict(env, PF_SUBSTEPS="20"), 20) == "mismatch"
    _npz(s, config=pf_config(env), phases_complete=np.array([True, False]))
    assert rl.summary_state(str(s), env, 5) == "stalled"
    _npz(s, config=pf_config(env), overlandsum_missing=3)
    assert rl.summary_state(str(s), env, 5) == "stalled"                                  # a missing meter is not done
    _npz(s)                                                                               # legacy: no config field
    assert rl.summary_state(str(s), env, 5) == "done"
    assert rl.summary_state(str(s), env, 20) == "mismatch"                                # a stalled/legacy ss5 file never blocks ss20
    # the referenced-storm guard and the attempt archive
    _npz(tmp_path / "summaries" / "trench_t_recss20.npz", storm_source="t")
    assert rl.storm_referenced_by("t") == ["trench_t_recss20.npz"] and rl.storm_referenced_by("u") == []
    (tmp_path / "runs" / "t").mkdir(); (tmp_path / "logs" / "t.log").write_text("x")
    dest = rl.archive_attempt("t")
    assert not (tmp_path / "runs" / "t").exists() and not s.exists()
    assert sorted(os.listdir(dest)) == ["run", "t.log", "trench_t.npz"]


def pf_config(env):
    import pf_logs
    return pf_logs.config_string(env)


def test_runtime_rows_read_driver_logs_and_the_misnamed_clay_logs(tmp_path):
    logs = tmp_path; (logs / "a_mf9_x.log").write_text("nproc=10 PF_P=2 PF_Q=2\n...\nWALLCLOCK_SECONDS=120.0 rc=0\n")
    (logs / "src.log").write_text("nproc=10 PF_P=2 PF_Q=2\nWALLCLOCK_SECONDS=600.0 rc=0\n")
    (logs / "c_recss20_mf9_y.log").write_text("nproc=10 PF_P=2 PF_Q=2\nWALLCLOCK_SECONDS=36.0 rc=0\n")   # the driver-defect spelling
    mk = lambda src="": dict(storm_dur=np.array(0.6), t_end=np.array(0.9), storm_source=np.array(src))
    rows = g.runtime_rows(str(logs), {("clay_ref", 0.25, "A2"): ("trench_a_mf9_x.npz", mk()),
                                      ("loam_ref", 0.25, "A2"): ("trench_b.npz", mk("src")),
                                      ("clay_ref", 0.25, "A3"): ("trench_c_mf9_y.npz", mk())})
    by = {r[3]: r for r in rows}
    assert by["a_mf9_x"][4] == 4 and by["a_mf9_x"][5] == 120.0 and by["a_mf9_x"][10] == pytest.approx(120 / 3600)
    assert by["a_mf9_x"][11] == pytest.approx(120 / 3600 / 0.9) and by["a_mf9_x"][12] == pytest.approx(120 / 3600 / 0.6)
    assert np.isnan(by["b"][5]) and by["b"][7] == 600.0            # no own log: event nan, the reused storm's source cost known
    assert by["c_mf9_y"][5] == 36.0                                # found under the old driver's spelling
