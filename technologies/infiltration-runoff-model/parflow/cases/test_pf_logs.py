"""Tests for pf_logs.py -- the run's own proof of progress (review G0-2 / W0-7)."""
import os
import time

import pf_logs

LOG = """Total Timesteps: 3

-------------------------
Sequence #       Time         \\Delta t         Dumpfile #   Recompute?
----------   ------------   ------------ -     ----------   ----------
  000000     0.000000e+00   0.000000e+00 i       000000          n
  000001     9.750000e-04   9.750000e-04 p                       y
  000002     2.242500e-03   1.267500e-03 p                       y
  000003     2.654437e-03   4.119375e-04 p                       y

Overland flow Results
"""


def test_step_table_reached_and_last_dt(tmp_path):
    p = tmp_path / "x.out.log"; p.write_text(LOG)
    t, d = pf_logs.step_table(str(p))
    assert t == [0.0, 9.75e-4, 2.2425e-3, 2.654437e-3] and d[-1] == 4.119375e-4
    assert pf_logs.reached(str(p)) == 2.654437e-3
    assert pf_logs.last_dt(str(p)) == 4.119375e-4


def test_missing_log_is_zero_progress(tmp_path):
    assert pf_logs.reached(str(tmp_path / "none.out.log")) == 0.0
    assert pf_logs.last_dt(str(tmp_path / "none.out.log"), default=1e-4) == 1e-4


def test_own_dumps_rejects_files_older_than_the_run_database(tmp_path):
    stale = tmp_path / "r.out.press.00005.pfb"; stale.write_text("old")
    old = time.time() - 3600
    os.utime(stale, (old, old))
    db = tmp_path / "r.pfidb"; db.write_text("db")
    fresh = tmp_path / "r.out.press.00001.pfb"; fresh.write_text("new")
    kept = pf_logs.own_dumps([str(stale), str(fresh)], str(db))
    assert kept == [str(fresh)]


def test_strip_rec_levers_removes_only_recession_suffixes():
    base = "clay_base_nogw_ic-150_sd0.6_tol1e-5_dzA2_pcSMG_h3_g26x40x24"
    assert pf_logs.strip_rec_levers(base) == base
    assert pf_logs.strip_rec_levers("clay_base_nogw_ic-150_sd0.6_tol1e-5_dzA2_pcSMG_recPFMG_h3_g26x40x24") == base
    assert pf_logs.strip_rec_levers("loam_base_nogw_ic-150_sd0.6_dzA2_recSMG_recss20_rectol1e-5_h3_g104x160x24") == \
        "loam_base_nogw_ic-150_sd0.6_dzA2_h3_g104x160x24"
    assert pf_logs.strip_rec_levers("x_recss20_g1x1x1") == "x_g1x1x1"          # _recss is not a preconditioner name
    assert pf_logs.strip_rec_levers("x_mf9_recmf9_g1x1x1") == "x_mf9_g1x1x1"   # _mf is a storm lever, _recmf recession-only


KIN_OK = "KINSol return value 1\n---KINSOL_SUCCESS\n"
KIN_INIT = "KINSol return value 2\n"                       # KINSOL_INITIAL_GUESS_OK: a success too
KIN_KRY = "KINSol return value 8\n---KINSOL_KRYLOV_FAILURE\n"
KIN_7 = "KINSol return value 7\n"                          # logged WITHOUT a ---KINSOL_* label in this build


def test_phase_complete_needs_the_table_time_and_a_successful_final_solve(tmp_path):
    # Codex G0-S2-05: the 0.25 m loam A2 recession logged one table row (0.000975 d) with KINSOL returns 8, 8, 4
    p = tmp_path / "x.out.log"; p.write_text(LOG)
    k = tmp_path / "x.out.kinsol.log"
    assert pf_logs.kinsol_log_for(str(p)) == str(k)
    assert not pf_logs.phase_complete(str(p), 2.654437e-3)                 # no KINSOL log: the final solve is unproven
    k.write_text(KIN_OK + KIN_KRY + KIN_OK + KIN_OK)
    assert pf_logs.phase_complete(str(p), 2.654437e-3)                     # recovered intermediate failure: complete
    assert not pf_logs.phase_complete(str(p), 0.3)
    k.write_text(KIN_OK + KIN_OK + KIN_KRY + KIN_KRY + KIN_7)
    assert not pf_logs.phase_complete(str(p), 2.654437e-3)                 # at the boundary, but the final solve failed
    assert pf_logs.reached(str(p)) == 2.654437e-3                          # attempted
    assert pf_logs.accepted(str(p)) == 2.2425e-3                           # the last row was the failed attempt
    k.write_text(KIN_OK + KIN_INIT)
    assert pf_logs.accepted(str(p)) == 2.654437e-3 and pf_logs.last_solve_ok(str(k)) is True
    assert pf_logs.last_solve_ok(str(tmp_path / "none.kinsol.log")) is None


def test_kinsol_summary_counts_numeric_codes_not_labels(tmp_path):
    k = tmp_path / "k.out.kinsol.log"
    k.write_text(KIN_OK + KIN_KRY + KIN_7 + KIN_OK + KIN_KRY + KIN_OK + KIN_INIT)
    s = pf_logs.kinsol_summary(str(k))
    assert s == {"n": 7, "failed": 3, "longest_failed": 2, "codes": {8: 2, 7: 1}, "last": 2}
    assert pf_logs.kinsol_summary(str(tmp_path / "none")) == {"n": 0, "failed": 0, "longest_failed": 0, "codes": {}, "last": None}


def test_config_string_is_sorted_and_excludes_topology_paths_and_naming():
    env = {"PF_SUBSTEPS": "20", "PF_NOGW": "1", "PF_P": "2", "PF_Q": "5", "PF_G0_RUN_DIR": "/x", "PF_TAG_SUBSTEPS": "1",
           "PARFLOW_DIR": "/pf", "PF_STORM_FROM": "/Users/a/runs/loam_base_nogw_dzA2_h3_g104x160x24/"}
    assert pf_logs.config_string(env) == "PF_NOGW=1 PF_STORM_FROM=loam_base_nogw_dzA2_h3_g104x160x24 PF_SUBSTEPS=20"
    assert pf_logs.config_string(dict(env, PF_P="1")) == pf_logs.config_string(env)
    assert pf_logs.config_string(dict(env, PF_SUBSTEPS="5")) != pf_logs.config_string(env)


def test_initial_guess_ok_blocks_count_as_accepted_solves(tmp_path):
    # W4b 2026-09-28: a steady-state step returns KINSOL_INITIAL_GUESS_OK before the return-value print; the
    # stats table then shows zero nonlinear iterations. Such a block is an accepted solve (code 2), not silence.
    log = tmp_path / "x.out.kinsol.log"
    log.write_text(
        "\nKINSOL starting step for time 0.001\nscsteptol used: 1e-16\nfnormtol  used: 1e-06\n"
        "KINSolInit nni=    0  fnorm= 7e-07  nfe= 1\nKINSol nni= 1 fnorm= 7e-09 nfe= 2\nKINSol return value 1\n---KINSOL_SUCCESS\n"
        "-----\n                    Iteration             Total\nNonlin. Its.:               1                 1\n-----\n"
        "\nKINSOL starting step for time 0.002\nscsteptol used: 1e-16\nfnormtol  used: 1e-06\n"
        "-----\n                    Iteration             Total\nNonlin. Its.:               0                 1\nFunc. Evals.:               0                 2\n-----\n"
        "\nKINSOL starting step for time 0.003\nscsteptol used: 1e-16\nfnormtol  used: 1e-06\n"
        "KINSolInit nni=    0  fnorm= 2e-03  nfe= 1\nKINSol return value 3\n"
        "-----\n                    Iteration             Total\nNonlin. Its.:               0                 1\n-----\n")
    assert pf_logs.kinsol_returns(str(log)) == [1, 2, 3]
    s = pf_logs.kinsol_summary(str(log))
    assert s["n"] == 3 and s["failed"] == 1 and s["last"] == 3
    assert pf_logs.last_solve_ok(str(log)) is False
    log.write_text(log.read_text().split("KINSOL starting step for time 0.003")[0])
    assert pf_logs.kinsol_returns(str(log)) == [1, 2] and pf_logs.last_solve_ok(str(log)) is True


LOG_NEAR_MISS = """Total Timesteps: 9

-------------------------
Sequence #       Time         \\Delta t         Dumpfile #   Recompute?
----------   ------------   ------------ -     ----------   ----------
  000000     0.000000e+00   0.000000e+00 i       000000          n
  000001     2.470000e-05   2.470000e-05 p                       y
  000007     4.342961e-04   1.192222e-04 p                       y
  000008     5.892850e-04   1.549888e-04 p       000001          y
  000009     5.900000e-04   7.150397e-07 f                       y

Overland flow Results
"""

LOG_AT_END = """Total Timesteps: 8

-------------------------
Sequence #       Time         \\Delta t         Dumpfile #   Recompute?
----------   ------------   ------------ -     ----------   ----------
  000000     0.000000e+00   0.000000e+00 i       000000          n
  000007     5.714423e-04   1.568713e-04 p                       y
  000008     5.900000e-04   1.855773e-05 f       000001          y

Overland flow Results
"""


def test_dump_time_reads_the_dumpfile_column_and_flags_the_near_miss(tmp_path):
    """W4b-1d R-D chunk 192 (prereg §7 deviation 8): the dump written 7.15e-7 d before the last step."""
    p = tmp_path / "near.out.log"; p.write_text(LOG_NEAR_MISS)
    assert pf_logs.dump_time(str(p)) == 5.892850e-4 and pf_logs.dump_time(str(p), 0) == 0.0 and pf_logs.dump_time(str(p), 2) is None
    assert pf_logs.reached(str(p)) == 5.9e-4 and not pf_logs.dump_at(str(p), 5.9e-4)
    q = tmp_path / "end.out.log"; q.write_text(LOG_AT_END)
    assert pf_logs.dump_time(str(q)) == 5.9e-4 and pf_logs.dump_at(str(q), 5.9e-4) and not pf_logs.dump_at(str(q), 6.0e-4)
    assert pf_logs.dump_time(str(tmp_path / "none.out.log")) is None and not pf_logs.dump_at(str(tmp_path / "none.out.log"), 1.0)
    r = tmp_path / "x.out.log"; r.write_text(LOG)                        # the old fixture has no dump row
    assert pf_logs.dump_time(str(r)) is None


def test_kinsol_steps_and_native_read_every_step_s_newton_count_norms_return_and_fnormtol(tmp_path):
    # W4b-1d-tol M19 (prereg 2026-10-01 §2.1): a success, a step-tolerance stop (return 3: a convergence failure retried
    # at a smaller step) and an INITIAL_GUESS_OK block without a return line
    log = tmp_path / "x.out.kinsol.log"
    log.write_text(
        "\nKINSOL starting step for time 0.000396\nscsteptol used:        1e-16 \nfnormtol  used:        1e-06 \n"
        "KINSolInit nni=    0  fnorm=      3.255572603632222e-05  nfe=     1 \nKINSol nni=    1 fnorm=      8.399799220933351e-06 nfe=     2\n"
        "KINSol nni=    2 fnorm=      6.177464488917919e-06 nfe=     4\nKINSol nni=    3 fnorm=      6.010394038668499e-06 nfe=     7\n"
        "KINSol return value 1\n---KINSOL_SUCCESS\n\n-------\n Nonlin. Its.:               3                 3\n-------\n"
        "\nKINSOL starting step for time 0.000912\nscsteptol used:        1e-16 \nfnormtol  used:        1e-08 \n"
        "KINSolInit nni=    0  fnorm=      4.280341659293845e-05  nfe=     1 \nKINSol nni=    1 fnorm=      7.017257415469913e-06 nfe=     2\n"
        "KINSol return value 3\n---KINSOL_STEP_LT_STPTOL\n\n-------\n Nonlin. Its.:               1                 4\n-------\n"
        "\nKINSOL starting step for time 0.000654\nscsteptol used:        1e-16 \nfnormtol  used:        1e-08 \n"
        "KINSolInit nni=    0  fnorm=      7.0e-11  nfe=     1 \n\n-------\n Nonlin. Its.:               0                 4\n-------\n")
    st = pf_logs.kinsol_steps(str(log))
    assert [s["t"] for s in st] == [0.000396, 0.000912, 0.000654] and [s["nni"] for s in st] == [3, 1, 0] and [s["ret"] for s in st] == [1, 3, 2]
    assert st[0]["fnorm0"] == 3.255572603632222e-05 and st[0]["fnorm"] == 6.010394038668499e-06 and st[0]["fnormtol"] == 1e-6
    assert st[1]["fnormtol"] == 1e-8 and st[2]["fnorm"] is None and st[2]["fnorm0"] == 7e-11
    n = pf_logs.kinsol_native(str(log))
    assert n["steps"] == 3 and n["nni_total"] == 4 and n["nni_max"] == 3 and n["step_tol_stops"] == 1 and n["failures"] == 1
    assert n["fnormtol"] == [1e-8, 1e-6] and n["ret"] == [1, 3, 2] and n["nni"] == [3, 1, 0]
    assert pf_logs.kinsol_steps(str(tmp_path / "none")) == [] and pf_logs.kinsol_native(str(tmp_path / "none")) is None
    assert pf_logs.kinsol_returns(str(log)) == [1, 3, 2]                                       # the two readers agree on the codes


def test_read_pfidb_parses_the_count_key_value_layout(tmp_path):
    p = tmp_path / "x.pfidb"
    p.write_text("2\n21\nBCPressure.PatchNames\n13\nx_lower upper\n28\nSolver.Nonlinear.ResidualTol\n5\n1e-06\n")
    assert pf_logs.read_pfidb(str(p)) == {"BCPressure.PatchNames": "x_lower upper", "Solver.Nonlinear.ResidualTol": "1e-06"}


# ---- single-unit mesh and stall registration, S2: each solve's return path and counts --------------------------------
_TWO_SOLVES = """
KINSOL starting step for time 0.100000
scsteptol used:        1e-16 
fnormtol  used:        1e-08 
 KINInitialStop:scaled f norm (for stopping):     0.000183
KINSolInit nni=    0  fnorm=      0.0001990210416011332  nfe=     1 
 scaled f norm (for stopping):     2.5e-07
KINSol nni=    1 fnorm=      3.0e-06 nfe=     9
 scaled f norm (for stopping):     4.1e-08
KINSol nni=    2 fnorm=      9.0e-07 nfe=    10
KINSol return value 4
---KINSOL_LNSRCH_NONCONV

-------------------------------------------------- 
                    Iteration             Total
Nonlin. Its.:               2                 2
Lin. Its.:                 40                40
Func. Evals.:              10                10
PC Evals.:                  2                 2
PC Solves:                 42                42
Lin. Conv. Fails:           2                 2
Beta Cond. Fails:           1                 1
Backtracks:                 3                 3
-------------------------------------------------- 

KINSOL starting step for time 0.050000
scsteptol used:        1e-16 
fnormtol  used:        1e-08 
KINSolInit nni=    0  fnorm=      2.0e-05  nfe=     1 
KINSol nni=    1 fnorm=      5.0e-09 nfe=     2
KINSol return value 1
---KINSOL_SUCCESS

-------------------------------------------------- 
                    Iteration             Total
Nonlin. Its.:               1                 3
Lin. Its.:                  5                45
Func. Evals.:               2                12
PC Evals.:                  1                 3
PC Solves:                  6                48
Lin. Conv. Fails:           0                 2
Beta Cond. Fails:           0                 1
Backtracks:                 0                 3
-------------------------------------------------- 
"""


def test_kinsol_solves_read_the_return_path_not_the_label(tmp_path):
    p = tmp_path / "x.out.kinsol.log"
    p.write_text(_TWO_SOLVES)
    s = pf_logs.kinsol_solves(str(p))
    assert len(s) == 2
    a, b = s
    assert (a["t"], a["ret"], a["nni"], a["lin_its"], a["lin_conv_fails"], a["beta_fails"], a["backtracks"]) == \
        (0.1, 4, 2, 40, 2, 1, 3)
    assert a["path"] == "iteration limit"                            # labelled LNSRCH_NONCONV; kinsol.c KINStop returns 4 at nni >= mxiter
    assert a["fmax_last"] == 4.1e-08 and a["fmax_min"] == 4.1e-08 and a["fnorm_last"] == 9.0e-07
    assert a["label"] == "KINSOL_LNSRCH_NONCONV"
    assert b["ret"] == 1 and b["path"] == "converged" and b["fmax_last"] is None and b["lin_its"] == 5
    assert pf_logs.RETURN_PATH[2] == "step stagnation (accepted by ParFlow)"
    assert pf_logs.RETURN_PATH[3] == "global strategy failed"
    assert pf_logs.RETURN_PATH[8] == "Krylov failure"
