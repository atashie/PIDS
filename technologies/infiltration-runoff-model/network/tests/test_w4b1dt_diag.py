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
    b0 = dt.b0_clauses(c.fb_iterates, _series(res), row, c2.fb_iterates, _series(res2))
    assert b0["pass_"], b0
    assert b0["iters_equal"] and b0["resid_equal"] and b0["names"]["equal"] and b0["native"]["compared"] == 0 and b0["native"]["runs"] == b0["iters"][0]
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


# ---- (iii) B1 on synthetic natives and pfidbs ---------------------------------------------------------------------------------
def test_b1_clause_checks_every_steps_fnormtol_against_the_rung_and_factor_and_the_pfidb_keys():
    dg, dt = _mods()
    assert dt.rung_of("c0016a0") == 0 and dt.rung_of("c0020r23a0") == 0 and dt.rung_of("c0001r2a2d1") == 2 and dt.rung_of("x") is None
    assert dt.expected_tol(0, 1e-6, 0.01) == pytest.approx(1e-8) and dt.expected_tol(2, 1e-6, 0.1) == pytest.approx(1e-6) and dt.expected_tol(1, 1e-6, 1.0) == 1e-6
    nat = {"c0016a0": dict(fnormtol=[1e-8], steps=3), "c0016r1a0": dict(fnormtol=[1e-8], steps=4)}
    ref = [{"Solver.Nonlinear.ResidualTol": "1e-06", "Solver.MaxIter": "25000", "Geom.x": "1"}] * 2
    new = [{"Solver.Nonlinear.ResidualTol": "1e-08", "Solver.MaxIter": "25000", "Geom.x": "1"}] * 2
    b = dt.b1_clauses(nat, 0.01, 1e-6, ref, new)
    assert b["pass_"] and b["steps_checked"] == 2 and b["pfidb_pass"] and b["unpaired_runs"] == 0
    assert dt.b1_clauses(nat, 0.01, 1e-6, ref, new + new)["unpaired_runs"] == 2                 # extra replay runs: reported, not compared
    assert not dt.b1_clauses(nat, 0.1, 1e-6, ref, new)["tol_pass"]                            # the wrong factor
    assert not dt.b1_clauses(nat, 0.01, 1e-6, ref, ref)["pfidb_pass"]                          # ResidualTol unchanged at f < 1
    assert dt.b1_clauses({k: dict(fnormtol=[1e-6]) for k in nat}, 1.0, 1e-6, ref, ref)["pass_"]
    other = [dict(v, **{"Solver.MaxIter": "100"}) for v in new]
    assert not dt.b1_clauses(nat, 0.01, 1e-6, ref, other)["pfidb_pass"]                        # another Solver key differs
    # prereg §7 deviation 8: a later ladder rung's own keys are allowed differences, the tolerance ratio follows the rung
    new2 = [dict(new[0]), dict(new[1], **{"Solver.Nonlinear.ResidualTol": "1e-07", "TimeStep.InitialStep": "3.6e-05"})]   # run 1 on rung 2 (1e-5 x 0.01) after a dump retry
    b = dt.b1_clauses(nat, 0.01, 1e-6, ref, new2, rungs=[(0, 0), (2, 1)])
    assert b["pfidb_pass"] and b["rung_changes"] and b["rung_changes"][0]["keys"] == ["TimeStep.InitialStep"]
    assert not dt.b1_clauses(nat, 0.01, 1e-6, ref, new2, rungs=[(0, 0), (0, 0)])["pfidb_pass"]   # the same pfidb read as rung 0: a wrong ratio and a stray key
    new3 = [dict(new[0]), dict(new[1], **{"Solver.MaxConvergenceFailures": "9"})]
    assert dt.b1_clauses(nat, 0.01, 1e-6, ref, new3, rungs=[(0, 0), (3, 0)])["pfidb_pass"] and not dt.b1_clauses(nat, 0.01, 1e-6, ref, new3)["pfidb_pass"]
    assert not dt.b1_clauses({"c0016a0": None}, 1.0, 1e-6)["tol_pass"]                         # no native record
    assert dt.b1_clauses(nat, 0.01, 1e-6)["pfidb_pass"] is None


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
