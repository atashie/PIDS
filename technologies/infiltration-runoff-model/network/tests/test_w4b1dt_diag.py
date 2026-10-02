"""W4b-1d-tol (prereg 2026-10-01 §4): the one-chunk forced replay's B0 clauses, the same-input divergence (H2), the B1
clause, the decision reading, the host's tolerance factor -- on the responding mock host and synthetic inputs, no ParFlow."""
import numpy as np
import pytest

from pids_network.sidecar import parflow_host as ph                   # noqa: E402
from test_w4b_extensions import _ladder                               # noqa: E402
from test_w4b1dd_diag import r_c, _run                                # noqa: F401,E402


def _mods():
    _ladder()
    import w4b1dd_diag as dg
    import w4b1dt_diag as dt
    return dg, dt


def _series(res):
    return dict(times=res.times, V_seg=res.V_seg, exchange_wet=res.exchange_wet, network_inflow=res.network_inflow, fb_resid=res.fb_resid,
                fb_iters=res.fb_iters, fb_halvings=res.fb_halvings, fb_host_restores=res.fb_host_restores, fb_flag=res.fb_flag)


# ---- (i) B0: a one-chunk forced replay from a chunk-start checkpoint reproduces that chunk -------------------------------
def test_B0_a_one_chunk_forced_replay_reproduces_the_chunk_and_a_wrong_checkpoint_fails(r_c):
    dg, dt = _mods()
    cks = {}
    c, net, host, res = _run(r_c, dict(host=True), n_chunks=6, archive_iterates=True, on_chunk_start=lambda k, ck: cks.__setitem__(k, ck))
    row = 4
    d = dg.schedule_from_records(c.fb_iterates, [row])[0]
    c2, net2, host2, res2 = _run(r_c, dict(host=True, on_limit="flag"), start=cks[row - 1], t_end=cks[row - 1]["t"] + d, schedule=[d], archive_iterates=True)
    assert len(res2.times) == 2 and res2.times[1] == pytest.approx(res.times[row], abs=0)
    b0 = dt.b0_clauses(c.fb_iterates, _series(res), row, c2.fb_iterates, _series(res2), require_native=False)   # the mock writes no KINSOL log
    assert b0["pass_"], b0
    assert b0["iters_equal"] and b0["resid_equal"] and b0["names"]["equal"] and b0["native"]["compared"] == 0 and b0["native"]["runs"] == b0["iters"][0]
    # Codex W4b-1d-tol review finding 4 (prereg §7 deviation 11): without a step table on both sides the clause is INCOMPLETE and fails by default
    b0d = dt.b0_clauses(c.fb_iterates, _series(res), row, c2.fb_iterates, _series(res2))
    assert not b0d["pass_"] and not b0d["native"]["complete"] and b0d["resid_equal"] and b0d["names"]["equal"]
    assert all(r["host"]["native"] is None and r["host"]["rung"] is None and r["host"]["tol_used"] is None for r in c2.fb_iterates)   # the mock has no rows
    # the native clause discriminates when both sides carry a step table (the mock's run names are None: name them)
    import copy
    ra, rb = copy.deepcopy(c.fb_iterates), copy.deepcopy(c2.fb_iterates)
    names = []
    for j, r in enumerate(r for r in ra if r["k"] == row - 1):
        r["host"]["run_name"] = f"c{row - 1:04d}r{j}a0"; names.append(r["host"]["run_name"])
    for j, r in enumerate(rb):
        r["host"]["run_name"] = names[j]
    nat0 = [[dict(t=1e-3, nni=3, ret=1)] for n in names]
    nat1 = [[dict(t=1e-3, nni=3, ret=1)] for n in names]
    b = dt.b0_clauses(ra, _series(res), row, rb, _series(res2), nat0, nat1)
    assert b["pass_"] and b["names"]["equal"] and b["names"]["identical"] and b["names"]["restore_offset"] == 0 and b["native"]["compared"] == len(names) == 5
    assert b["native"]["complete"] and b["native"]["steps"] == (5, 5)
    assert not dt.b0_clauses(ra, _series(res), row, rb, _series(res2), nat0, nat1[:-1] + [None])["pass_"]        # one side's last table missing: incomplete
    assert not dt.b0_clauses(ra, _series(res), row, rb, _series(res2), nat0, nat1[:-1] + [[]])["native"]["complete"]
    nat1[-1] = [dict(t=1e-3, nni=4, ret=1)]
    b = dt.b0_clauses(ra, _series(res), row, rb, _series(res2), nat0, nat1)
    assert not b["pass_"] and b["native"]["n_bad"] == 1 and b["resid_equal"]
    # prereg §7 deviation 3: the replay's restore counter restarts -- the names repeat up to a constant offset
    for j, r in enumerate(rb):
        r["host"]["run_name"] = f"c{row - 1:04d}r{j + 16}a0" if j + 16 else f"c{row - 1:04d}a0"
    b = dt.b0_clauses(ra, _series(res), row, rb, _series(res2), nat0, nat0)
    assert b["pass_"] and b["names"]["equal"] and not b["names"]["identical"] and b["names"]["restore_offset"] == -16
    assert dt.names_repeat(["c0020r16a0", "c0020r17a0"], ["c0020a0", "c0020r1a0"]) == (True, 16)
    assert dt.names_repeat(["c0020r16a0", "c0020r17a0"], ["c0020a0", "c0020r2a0"]) == (False, None)   # the offset changes
    assert dt.names_repeat(["c0020r16a0", "c0020r17a1"], ["c0020a0", "c0020r1a0"]) == (False, None)   # the rung differs
    assert dt.names_repeat(["c0020a0"], ["c0021a0"]) == (False, None) and dt.names_repeat([None], [None]) == (True, 0)
    rb[-1]["host"]["run_name"] = "other"
    assert not dt.b0_clauses(ra, _series(res), row, rb, _series(res2))["names"]["equal"]
    # a wrong checkpoint fails the clauses
    c3, net3, host3, res3 = _run(r_c, dict(host=True, on_limit="flag"), start=cks[row - 2], t_end=cks[row - 2]["t"] + d, schedule=[d], archive_iterates=True)
    b3 = dt.b0_clauses(c.fb_iterates, _series(res), row, c3.fb_iterates, _series(res3))
    assert not b3["pass_"] and not (b3["resid_equal"] and all(v["pass_"] for v in b3["series"].values()))


# ---- (ii) H2: the same-input divergence on synthetic iterate pairs ---------------------------------------------------------
def _rec(psi_in, psi_out, v_in=(0.1, 0.2), acc=(0.01, 0.02), resid=5.0):
    return dict(Psi_in={"a": list(psi_in)}, Psi_out={"a": list(psi_out)}, V_mid_in=list(v_in), accepted=list(acc), resid_max=resid)


def test_pair_spread_reads_the_first_same_input_divergence_and_stops_at_an_input_disagreement():
    dg, dt = _mods()
    a = [_rec([1.0, 2.0], [1.1, 2.1]), _rec([1.05, 2.05], [1.2, 2.2]), _rec([1.1, 2.1], [1.3, 2.3])]
    b = [_rec([1.0, 2.0], [1.1 + 1e-14, 2.1]), _rec([1.05 + 3e-14, 2.05], [1.2, 2.2 + 8.7e-5]), _rec([1.1 + 1e-6, 2.1], [1.3, 2.3])]
    s = dt.pair_spread(a, b)
    assert s["divergence_it"] == 1 and s["spread_mm"] == pytest.approx(0.087, rel=1e-6) and not s["no_reading"] and s["compared"] == 2
    assert s["per_it"][0]["same_input"] and not s["per_it"][0]["diverged"] and s["per_it"][1]["same_input"] and s["per_it"][1]["diverged"]
    # no divergence: no reading, spread 0
    s0 = dt.pair_spread(a, [dict(r, Psi_out={"a": [x + 1e-13 for x in r["Psi_out"]["a"]]}) for r in a])
    assert s0["no_reading"] and s0["spread_mm"] == 0.0 and s0["divergence_it"] is None and s0["compared"] == 3
    # the inputs differ before any divergence: not a reading, the comparison stops there
    c = [_rec([1.0, 2.0], [1.1, 2.1]), _rec([1.05 + 1e-6, 2.05], [1.2, 2.2 + 1e-3])]
    s2 = dt.pair_spread(a, c)
    assert s2["no_reading"] and s2["inputs_differ_first"] == 1 and s2["compared"] == 2 and not s2["per_it"][1]["same_input"]
    # unequal lengths compare the common prefix
    assert dt.pair_spread(a, b[:1])["compared"] == 1


# ---- (iii) B1 on synthetic step tables and pfidbs (as corrected for the Codex review's finding 4, prereg §7 deviation 10) ----
def _st(fnormtol, n=1, ret=1, nni=3):
    return [dict(t=1e-3 * (j + 1), nni=nni, fnorm0=1e-5, fnorm=1e-9, ret=ret, fnormtol=fnormtol) for j in range(n)]


REF = {"Solver.Nonlinear.ResidualTol": "1e-06", "Solver.MaxIter": "25000", "Geom.x": "1", "TimeStep.InitialStep": "0.000145", "TimeStep.MinStep": "1e-06",
       "Solver.MaxConvergenceFailures": "3", "Solver.EvapTrans.FileName": "src0016r16.pfb"}


def test_b1_clause_counts_real_steps_requires_the_evidence_and_validates_the_rung_keys_against_the_ladder_rule():
    dg, dt = _mods()
    assert dt.rung_of("c0016a0") == 0 and dt.rung_of("c0020r23a0") == 0 and dt.rung_of("c0001r2a2d1") == 2 and dt.rung_of("x") is None
    assert dt.expected_tol(0, 1e-6, 0.01) == pytest.approx(1e-8) and dt.expected_tol(2, 1e-6, 0.1) == pytest.approx(1e-6) and dt.expected_tol(1, 1e-6, 1.0) == 1e-6
    steps = {"c0016a0": _st(1e-8, 3), "c0016r1a0": _st(1e-8, 4)}
    ref = [dict(REF), dict(REF, **{"Solver.EvapTrans.FileName": "src0016r17.pfb"})]
    new = {"c0016a0": dict(REF, **{"Solver.Nonlinear.ResidualTol": "1e-08", "Solver.EvapTrans.FileName": "src0016.pfb"}),
           "c0016r1a0": dict(REF, **{"Solver.Nonlinear.ResidualTol": "1e-08", "Solver.EvapTrans.FileName": "src0016r1.pfb"})}
    b = dt.b1_clauses(steps, 0.01, 1e-6, ref, new, expected_runs=list(steps))
    assert b["pass_"] and b["steps_checked"] == 7 and b["runs_checked"] == 2 and b["pfidb_pass"] and b["pfidbs_compared"] == 2       # REAL steps, not distinct values
    assert b["beyond_reference"] == [] and b["n_source_file_names"] == 2 and b["missing_logs"] == [] and b["missing_pfidbs"] == []
    assert [c["values"]["Solver.Nonlinear.ResidualTol"]["expected"] for c in b["rung_changes"]] == [1e-8, 1e-8]
    # a run beyond the reference's count pairs with the reference's last: compared, reported
    b2 = dt.b1_clauses(dict(steps, c0016r2a0=_st(1e-8, 2)), 0.01, 1e-6, ref, dict(new, c0016r2a0=new["c0016r1a0"]))
    assert b2["pass_"] and b2["beyond_reference"] == ["c0016r2a0"] and b2["steps_checked"] == 9
    assert not dt.b1_clauses(steps, 0.1, 1e-6, ref, new)["tol_pass"]                                    # the wrong factor
    assert not dt.b1_clauses(steps, 0.01, 1e-6, ref, {k: dict(REF) for k in new})["pfidb_pass"]          # ResidualTol unchanged at f < 1
    assert dt.b1_clauses({k: _st(1e-6, 2) for k in steps}, 1.0, 1e-6, ref, {k: dict(REF) for k in new})["pass_"]
    assert not dt.b1_clauses(steps, 0.01, 1e-6, ref, {k: dict(v, **{"Solver.MaxIter": "100"}) for k, v in new.items()})["pfidb_pass"]   # another key differs
    # the evidence: a step without fnormtol, an expected run without a table, empty inputs
    bad = dict(steps, c0016a0=_st(1e-8, 2) + [dict(t=3e-3, nni=1, fnorm0=1.0, fnorm=1.0, ret=3, fnormtol=None)])
    b3 = dt.b1_clauses(bad, 0.01, 1e-6, ref, new)
    assert not b3["tol_pass"] and b3["n_missing_fnormtol"] == 1 and b3["steps_checked"] == 7
    b4 = dt.b1_clauses(dict(steps, c0016r1a0=None), 0.01, 1e-6, ref, new, expected_runs=list(steps))
    assert not b4["tol_pass"] and b4["missing_logs"] == ["c0016r1a0"]
    b5 = dt.b1_clauses(dict(steps, c0016a3=[]), 0.01, 1e-6, ref, dict(new, c0016a3=dict(new["c0016a0"], **{"Solver.MaxConvergenceFailures": "9"})), expected_runs=list(steps))
    assert b5["pass_"] and b5["empty_logs"] == ["c0016a3"]                                                 # an aborted rung's truncated log: reported
    assert not dt.b1_clauses({}, 0.01, 1e-6, ref, {})["pass_"] and not dt.b1_clauses({}, 0.01, 1e-6, ref, {})["tol_pass"]
    assert dt.b1_clauses({}, 0.01, 1e-6, ref, {}, require_evidence=False)["pass_"]                         # the mock exception, explicit
    assert not dt.b1_clauses(steps, 0.01, 1e-6, ref, new, expected_runs=list(steps) + ["c0016r2a0"])["pfidb_pass"]   # an expected run without a pfidb
    assert dt.b1_clauses(steps, 0.01, 1e-6)["pfidb_pass"] is None
    # the ladder keys VALIDATED against the host's rule (deviation 8 → 10): rung 1 step / 4, a dump retry x 0.8, rung 2's 1e-5 x f, rung 3's budget 9
    e1 = dt.ladder_expectations(REF, 1, 0, 1e-6, 0.01)
    assert e1["TimeStep.InitialStep"] == pytest.approx(3.6e-5) and e1["TimeStep.MinStep"] == pytest.approx(1e-6) and e1["Solver.Nonlinear.ResidualTol"] == pytest.approx(1e-8)
    assert dt.ladder_expectations(REF, 1, 1, 1e-6, 0.01)["TimeStep.InitialStep"] == pytest.approx(2.9e-5)
    assert dt.ladder_expectations(REF, 2, 0, 1e-6, 0.01)["Solver.Nonlinear.ResidualTol"] == pytest.approx(1e-7)
    assert dt.ladder_expectations(REF, 3, 0, 1e-6, 0.01)["Solver.MaxConvergenceFailures"] == 9
    assert dt.ladder_expectations(REF, 1, 0, 1e-6, 0.01, ref_rung=(1, 0))["TimeStep.InitialStep"] is None   # a reference not on rung 0: not checked
    r1 = dict(new["c0016a0"], **{"TimeStep.InitialStep": "3.6e-05"})
    r1d = dict(new["c0016a0"], **{"TimeStep.InitialStep": "2.9e-05"})
    r2 = dict(new["c0016a0"], **{"Solver.Nonlinear.ResidualTol": "1e-07"})
    r3 = dict(new["c0016a0"], **{"Solver.MaxConvergenceFailures": "9"})
    st = dict(c0016a0=_st(1e-8, 2), c0016a1=_st(1e-8, 2), c0016a1d1=_st(1e-8, 2), c0016a2=_st(1e-7, 2), c0016a3=_st(1e-8, 2))
    b6 = dt.b1_clauses(st, 0.01, 1e-6, ref, dict(c0016a0=new["c0016a0"], c0016a1=r1, c0016a1d1=r1d, c0016a2=r2, c0016a3=r3))
    assert b6["pass_"] and b6["n_rung_changes"] == 5 and {c["run"] for c in b6["rung_changes"]} == set(st)
    assert not dt.b1_clauses(st, 0.01, 1e-6, ref, dict(c0016a0=new["c0016a0"], c0016a1=dict(r1, **{"TimeStep.InitialStep": "7.2e-05"})))["pfidb_pass"]   # a wrong rung-1 step
    assert not dt.b1_clauses(st, 0.01, 1e-6, ref, dict(c0016a1d1=r1))["pfidb_pass"]                                                                  # a dump retry without the x 0.8
    assert not dt.b1_clauses(st, 0.01, 1e-6, ref, dict(c0016a2=new["c0016a0"]))["pfidb_pass"]                                                        # rung 2 without its 1e-5 x f
    assert not dt.b1_clauses(st, 0.01, 1e-6, ref, dict(c0016a3=new["c0016a0"]))["pfidb_pass"]                                                        # rung 3 without its budget
    assert not dt.b1_clauses(dict(c0016a0=_st(1e-8, 2), c0016a1=_st(1e-8, 2)), 0.01, 1e-6, ref, dict(c0016a0=dict(new["c0016a0"], **{"Solver.MaxIter": "1"}), c0016a1=r1),
                             expected_runs=["c0016a1"])["pfidb_pass"]                                                                                  # a FAILED rung's pfidb is compared too
    # the failed rung's steps count in the clause: a wrong fnormtol on a discarded run fails it
    assert not dt.b1_clauses(dict(c0016a0=_st(1e-7, 2), c0016a1=_st(1e-8, 2)), 0.01, 1e-6, ref, dict(c0016a0=new["c0016a0"], c0016a1=r1), expected_runs=["c0016a1"])["tol_pass"]


# ---- (iv) the decision reading -----------------------------------------------------------------------------------------------
def test_the_decision_reading_s_four_outcomes_and_precedence():
    dg, dt = _mods()
    h1_ok = {r: dict(infeasible_at_le_001=False) for r in (17, 21, 254)}
    h2 = {17: dict(divergent_f1=True, held=True), 21: dict(divergent_f1=True, held=True), 254: dict(divergent_f1=False, held=False)}
    assert dt.decision(h2, h1_ok)["reading"] == "host-tolerance-sensitive"
    h2n = {17: dict(divergent_f1=True, held=False), 21: dict(divergent_f1=True, held=False), 254: dict(divergent_f1=True, held=True)}
    assert dt.decision(h2n, h1_ok)["reading"] == "not resolved by the host tolerance"
    h2x = {17: dict(divergent_f1=True, held=True), 21: dict(divergent_f1=False, held=False), 254: dict(divergent_f1=False, held=False)}
    assert dt.decision(h2x, h1_ok)["reading"] == "no reading"
    h2m = {17: dict(divergent_f1=True, held=True), 21: dict(divergent_f1=True, held=False), 254: dict(divergent_f1=False, held=False)}
    assert dt.decision(h2m, h1_ok)["reading"] == "no reading"                                   # 1 held, 1 not: neither threshold
    h1_inf = {r: dict(infeasible_at_le_001=True) for r in (17, 21, 254)}
    assert dt.decision(h2, h1_inf)["reading"] == "infeasible"                                    # precedence over 'sensitive'
    assert dt.decision(h2, {**h1_inf, 17: dict(infeasible_at_le_001=False)})["reading"] == "host-tolerance-sensitive"


# ---- (v) the host's tolerance factor (M19) -------------------------------------------------------------------------------
def test_the_tolerance_factor_scales_every_rung_and_the_default_is_bit_identical():
    assert ph.ladder_settings(0, 1e-3, 1e-6, 3)[1] == 1e-6 and ph.ladder_settings(0, 1e-3, 1e-6, 3, 1.0)[1] == 1e-6
    assert ph.ladder_settings(2, 1e-3, 1e-6, 3)[1] == 1e-5 and ph.ladder_settings(2, 1e-3, 1e-6, 3, 0.01)[1] == pytest.approx(1e-7)
    assert ph.ladder_settings(1, 1e-3, 1e-6, 3, 0.001)[1] == pytest.approx(1e-9) and ph.ladder_settings(1, 1e-3, 1e-6, 3, 0.001)[0] == ph.ladder_settings(1, 1e-3, 1e-6, 3)[0]
    parflow = pytest.importorskip("parflow")                                                    # the pftools Run: the key written, no ParFlow run
    w = _ladder()
    import tempfile
    cfg = w.box("pad", "clay", 0.25, sumps=True)
    with tempfile.TemporaryDirectory() as d:
        r = ph.build_host_run("t", cfg, d, ic=("const", -1.0), stop=1e-3, dump=1e-3, dt0=1e-4, max_step=1e-3, tol=ph.ladder_settings(0, 1e-4, cfg.tol, cfg.maxfail, 0.01)[1])
        assert float(r.Solver.Nonlinear.ResidualTol) == pytest.approx(1e-8) and r.Solver.Nonlinear.StepTol == 1e-16
        r1 = ph.build_host_run("t1", cfg, d, ic=("const", -1.0), stop=1e-3, dump=1e-3, dt0=1e-4, max_step=1e-3, tol=ph.ladder_settings(0, 1e-4, cfg.tol, cfg.maxfail, 1.0)[1])
        assert float(r1.Solver.Nonlinear.ResidualTol) == cfg.tol == 1e-6


# ---- (vi) the native work in two scopes and a pair's native inputs (Codex review findings 2, 3; deviations 9, 13) ---------
KIN = ("\nKINSOL starting step for time {t}\nscsteptol used:        1e-16 \nfnormtol  used:        {ft} \n"
       "KINSolInit nni=    0  fnorm=      3.0e-05  nfe=     1 \nKINSol nni=    {n} fnorm=      8.0e-06 nfe=     2\n"
       "KINSol return value {ret}\n\n-------\n Nonlin. Its.:               {n}                 {n}\n-------\n")


def _kinsol_log(path, rows):
    path.write_text("".join(KIN.format(t=t, ft=ft, n=n, ret=ret) for t, ft, n, ret in rows))


def test_native_totals_have_an_explicit_scope_and_steps_all_in_dir_reads_every_log(tmp_path):
    dg, dt = _mods()
    _kinsol_log(tmp_path / "c0020a0.out.kinsol.log", [(1e-4, "1e-07", 5, 3), (2e-4, "1e-07", 7, 3)])          # a failed rung 0 (discarded)
    _kinsol_log(tmp_path / "c0020a1.out.kinsol.log", [(1e-4, "1e-07", 2, 1), (2e-4, "1e-07", 3, 1), (3e-4, "1e-07", 4, 1)])   # retained
    _kinsol_log(tmp_path / "c0020r1a0.out.kinsol.log", [(1e-4, "1e-07", 1, 1)])                               # retained
    (tmp_path / "c0020r2a0.out.kinsol.log").write_text("\nKINSOL starting step for time 1e-4\n")           # an aborted run's truncated log
    st = dt.steps_all_in_dir(str(tmp_path))
    assert set(st) == {"c0020a0", "c0020a1", "c0020r1a0", "c0020r2a0"} and st["c0020r2a0"] == []
    ret = dt.native_totals({n: st.get(n) for n in ("c0020a1", "c0020r1a0")})
    al = dt.native_totals(st)
    assert (ret["runs"], ret["runs_with_steps"], ret["steps"], ret["nni_total"], ret["nni_max"], ret["step_tol_stops"], ret["failures"], ret["rung_max"]) == (2, 2, 4, 10, 4, 0, 0, 1)
    assert (al["runs"], al["runs_with_steps"], al["steps"], al["nni_total"], al["nni_max"], al["step_tol_stops"], al["failures"], al["rung_max"]) == (4, 3, 6, 22, 7, 2, 2, 1)
    assert al["returns"] == {"1": 4, "3": 2} and dt.native_totals({})["steps"] == 0 and dt.native_totals({"x": None})["runs_with_steps"] == 0
    # B1 over the directory counts every step of every log, the aborted one reported empty
    b = dt.b1_clauses(st, 0.1, 1e-6, expected_runs=["c0020a1", "c0020r1a0"])
    assert b["tol_pass"] and b["steps_checked"] == 6 and b["runs_checked"] == 3 and b["empty_logs"] == ["c0020r2a0"]


def _pfidb(path, d):
    lines = [str(len(d))]
    for k, v in d.items():
        lines += [str(len(k)), k, str(len(v)), v]
    path.write_text("\n".join(lines) + "\n")


def test_pair_native_inputs_reads_the_runs_the_source_and_restart_fields_and_the_native_path(tmp_path):
    pytest.importorskip("parflow")
    from parflow.tools.io import write_pfb
    dg, dt = _mods()
    wa, wb = tmp_path / "a", tmp_path / "b"
    wa.mkdir(); wb.mkdir()
    ic = np.full((2, 2, 2), -0.5)
    src_a = np.zeros((2, 2, 2)); src_b = src_a.copy(); src_b[0, 0, 0] = 7e-14
    for wd, src, press, name, step in ((wa, src_a, -0.40, "c0020a1", "3.6e-05"), (wb, src_b, -0.40 + 0.075, "c0020a1d1", "2.9e-05")):
        write_pfb(str(wd / "ic.pfb"), ic, dist=False); write_pfb(str(wd / "src.pfb"), src, dist=False); write_pfb(str(wd / f"{name}.out.press.00001.pfb"), np.full((2, 2, 2), press), dist=False)
        _pfidb(wd / f"{name}.pfidb", {"Solver.EvapTrans.FileName": "src.pfb", "Geom.domain.ICPressure.FileName": "ic.pfb", "TimeStep.InitialStep": step})
    _kinsol_log(wa / "c0020a1.out.kinsol.log", [(3.6e-5, "1e-07", 2, 1), (1e-4, "1e-07", 3, 1)])
    _kinsol_log(wb / "c0020a1d1.out.kinsol.log", [(2.9e-5, "1e-07", 2, 1), (1e-4, "1e-07", 3, 1)])
    ra = [dict(host=dict(run_name="c0020a1"))]; rb = [dict(host=dict(run_name="c0020a1d1"))]
    ni = dt.pair_native_inputs(str(wa), ra, str(wb), rb, 0)
    assert ni["runs"] == ("c0020a1", "c0020a1d1") and not ni["same_run_name"] and ni["parts"][1]["d"] == 1 and ni["first_step"] == ("3.6e-05", "2.9e-05")
    assert ni["ic_max_abs_diff"] == 0.0 and ni["source_max_abs_diff"] == pytest.approx(7e-14) and ni["end_pressure_max_abs_diff"] == pytest.approx(0.075)
    assert not ni["path_equal"] and ni["steps"] == (2, 2)
    # the same run on both sides with equal tables: the path is equal; a missing pfidb is reported, not raised
    assert dt.pair_native_inputs(str(wa), ra, str(wa), ra, 0)["path_equal"]
    assert dt.pair_native_inputs(str(wa), [dict(host=dict(run_name="nope"))], str(wb), rb, 0)["source_max_abs_diff"] is None
