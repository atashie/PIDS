"""W4b-2k (prereg docs/plans/2026-11-02-W4b-2k-host-tolerance-prereg.md, as amended §9 and §8-1): the runs' and the replays' arguments
(U1), the deck gate D (U2), L's reading and the predicate V on a replay set (U3), the balance reading and V on a coupled run (U4), the
screens, the candidate and its tolerance status (U5), the order and the stopping rule (U6), the power gate, `main` and the provenance
(U7), the clause-level scoring (U8), the norm gate and the solver histories (U9), the deadlines (U10), the localisation reading (U11);
the landed review's integration (U12-U19): every block's final statistics and every printed norm, distinct complete coverage on a replay
set and a coupled meter, the meter arrays behind R_L, missing old cohort evidence, the deadline before launch and after metering and the
whole-L deadline, the attribution's cell closures, the endpoint balances, the window rows. U3, U4 and U10's fixtures were tightened with
them (the review's §9, §10).
Synthetic inputs, a fake child process, synthetic stage records; no ParFlow. Written before the code."""
import copy
import json
import os
import subprocess
import sys
import textwrap
import time

import numpy as np
import pytest

import test_w4b2h as H
import test_w4b2i as I
from test_w4b_extensions import _ladder                                  # noqa: E402

R0_32 = -2.737437980082358
R0_16 = -0.07244332508816659
quiet = lambda *a, **k: None


def _k():
    _ladder()
    import w4b2k
    return w4b2k


# ---- U1. the runs' and the replays' arguments ------------------------------------------------------------------------------------------
def test_U1_each_run_is_its_twins_record_with_host_tol_factor_0_001_and_the_replays_tol_mult_0_1(tmp_path, monkeypatch):
    k = _k()
    import w4b2h as h
    import w4b2j as j
    import w4b2q as q
    import w4b_ladder as w
    got = []

    def rec(*a, **kw):
        got.append((a, kw))
        raise RuntimeError("recorded, not run")
    monkeypatch.setattr(w, "run_coupled", rec)
    orig = (j._arm_record, j.PREREG, dict(j.CHANGE))
    for arm, twin in (("H16p", "H16"), ("H32p", "H32"), ("J2p", "J2")):
        if twin == "J2":
            j._arm_run(str(tmp_path / f"t{twin}"), "J2", log=quiet)
        else:
            h._arm_run(str(tmp_path / f"t{twin}"), twin, h.SETTINGS[twin], log=quiet)
        b_a, b_k = got[-1]
        out = str(tmp_path / f"k{arm}")
        r_, wd = k._arm_run(out, arm, log=quiet)
        a_, k_ = got[-1]
        assert repr(a_[:3]) == repr(b_a[:3]) and os.path.basename(a_[3]) == arm and os.path.dirname(os.path.abspath(a_[3])) == os.path.abspath(out)
        apart = {"log", "log_header", "wall_cap_s", "host_tol_factor"}
        js = lambda d: json.dumps({kk: vv for kk, vv in d.items() if kk not in apart}, sort_keys=True, default=repr)
        assert js(k_) == js(b_k) and set(k_) == set(b_k), arm                 # nothing but the tolerance (and the names) changes
        assert b_k["host_tol_factor"] == 0.01 and k_["host_tol_factor"] == 0.001
        assert k_["wall_cap_s"] == b_k["wall_cap_s"] == k.CAP_MIN[arm] * 60.0
        assert k_["log_header"]["prereg"] == k.PREREG and k_["log_header"]["arm"] == arm
        assert r_["arm"] == arm and r_["prereg"] == k.PREREG and r_["host_tol_factor"] == 0.001 and r_["base"]["run"] == twin
        assert r_["infeasible"] == "stalled: recorded, not run"
        assert (j._arm_record, j.PREREG, dict(j.CHANGE)) == orig, "W4b-2j's globals restored"
    assert k.CAP_MIN == dict(H16p=120, H32p=180, J2p=240) and k.TWIN == dict(H16p="H16", H32p="H32", J2p="J2")
    assert k.REPLAYS == dict(L32="H32", L16="H16") and k.TOL_MULT == 0.1 and k.STEP_DIV == 1.0 and k.TOL_FACTOR == 0.001
    assert k.STAGE_JSON["L"] == "W4b2k_L" and k._m_key("H32p") == "W4b2k_M_H32p" and k.OUT.endswith("parflow-runs/w4b2k")
    # the replays: W4b-2q's stage_replay with tol_mult 0.1 and step_div 1, nothing else
    calls = []

    def stage(src, name, d, tm, sd):
        calls.append((src, name, tm, sd))
        os.makedirs(d)
        return dict(name=name, changed={}, staged=[], db={})
    monkeypatch.setattr(q, "stage_replay", stage)
    monkeypatch.setattr(k, "run_replay_bounded", lambda d, name, limit_s: dict(rc=1, capped=False, wall_s=0.0, complete=False))
    rows = [dict(name="c0000a0"), dict(name="c0001a0")]
    recs, meters, info = k.replay_set(str(tmp_path / "L"), "L32", "/src/H32", rows, 2, k.TOL_MULT, None, None, False, deadline=1e9,
                                      clock=lambda: 0.0, log=quiet)
    assert calls == [("/src/H32", "c0000a0", 0.1, 1.0), ("/src/H32", "c0001a0", 0.1, 1.0)]
    assert [x["stalled"] for x in recs] == [True, True] and meters == [None, None] and info["deadline_hit"] is False


# ---- U2. the deck gate D ---------------------------------------------------------------------------------------------------------------
TOLK = "Solver.Nonlinear.ResidualTol"


def test_U2_the_deck_gate_on_synthetic_key_databases():
    k = _k()
    import w4b2q as q
    assert k.expected_tol(0) == pytest.approx(1e-9, rel=1e-12) and k.expected_tol(2) == pytest.approx(1e-8, rel=1e-12)
    assert k.expected_tol(1) == pytest.approx(1e-9, rel=1e-12) and k.expected_tol(3) == pytest.approx(1e-9, rel=1e-12)
    assert k.expected_tol(0, 0.01) == pytest.approx(1e-8, rel=1e-12)
    assert (k.deck_rung("c0076r3a0d1"), k.deck_rung("c0001r2a2"), k.deck_rung("c0000a0"), k.deck_rung("c0003a3"), k.deck_rung("x")) == (0, 2, 0, 3, None)
    twin = {TOLK: "1e-08", "TimeStep.MaxStep": "0.001", "A": "1"}
    first = dict(twin, **{TOLK: "1e-09"})
    decks = {"c0000a0": first, "c0001r2a2": {TOLK: "1e-08"}, "c0076r3a0d1": {TOLK: "1e-09"}, "c0002a1": {TOLK: "1e-09"}, "c0003a3": {TOLK: "1e-09"}}
    g = k.deck_gate_coupled(first, twin, decks)
    assert g["pass_"] and g["why"] == [] and g["n_decks"] == 5 and g["differ"] == [TOLK]

    def fails(f, t, d, what):
        g_ = k.deck_gate_coupled(f, t, d)
        assert not g_["pass_"] and g_["why"], what
    fails(dict(first, A="2"), twin, dict(decks, c0000a0=dict(first, A="2")), "another key differs")
    fails(dict(first, B="1"), twin, decks, "a key only in the run's deck")
    fails(dict(twin), twin, dict(decks, c0000a0=dict(twin)), "the tolerance not changed")
    fails(first, dict(twin, **{TOLK: "1e-07"}), decks, "the twin not at x0.01")
    fails(first, twin, dict(decks, c0001r2a2={TOLK: "1e-09"}), "a rung-2 deck at rung 0's tolerance")
    fails(first, twin, dict(decks, c0002a1={TOLK: "1e-08"}), "a rung-1 deck at the old tolerance")
    fails(first, twin, dict(decks, weird={TOLK: "1e-09"}), "a deck name without a rung")
    fails(first, twin, dict(decks, c0004a0={}), "a deck without the tolerance")
    fails(first, twin, {}, "no decks")
    # each replay: exactly replay_db's keys, ResidualTol x 0.1
    arch = {TOLK: "1e-08", "TimingInfo.DumpInterval": "0.5", "Solver.PrintVelocities": "False", "Solver.PrintQxOverland": "False",
            "Solver.PrintQyOverland": "True", "TimeStep.MaxStep": "0.001"}
    new, _ch = q.replay_db(arch, 0.1, 1.0)
    g = k.deck_gate_replay(arch, new)
    assert g["pass_"] and float(new[TOLK]) == pytest.approx(1e-9, rel=1e-15) and TOLK in g["changed"]
    assert not k.deck_gate_replay(arch, dict(new, **{"TimeStep.MaxStep": "0.0005"}))["pass_"]          # one more key changed
    assert not k.deck_gate_replay(arch, q.replay_db(arch, 1.0, 1.0)[0])["pass_"]                     # the tolerance not changed
    assert not k.deck_gate_replay(arch, q.replay_db(arch, 0.01, 1.0)[0])["pass_"]                    # not x 0.1
    bad = dict(new)
    bad.pop("Solver.PrintVelocities")
    assert not k.deck_gate_replay(arch, bad)["pass_"]


# ---- U3. L's reading and V on a replay set ---------------------------------------------------------------------------------------------
def _lset(n=80, **over):
    ch = [dict(k=i, name=f"c{i:04d}a0", complete=True, stalled=False, deck=dict(pass_=True), steps=2, rows=[["0.1", "0.1"], ["0.2", "0.1"]],
               norms=dict(state="pass", n=2, nni=[2, 2], history_ok=True)) for i in range(n)]
    s = dict(info=dict(deadline_hit=False, error=None), chunks=ch)
    s.update(over)
    return s


def test_U3_Ls_four_states_on_full_precision_R0_and_V_on_a_replay_set():
    k = _k()
    for R0 in (R0_32, R0_16):
        a = abs(R0)
        t10, t2 = a / 10.0, a / 2.0
        assert k.l_state(-t10, R0, True) == "local recovery" and k.l_state(t10, R0, True) == "local recovery"
        assert k.l_state(-float(np.nextafter(t10, np.inf)), R0, True) == "partial"
        assert k.l_state(-float(np.nextafter(t10, 0.0)), R0, True) == "local recovery"
        assert k.l_state(-t2, R0, True) == "no local recovery"
        assert k.l_state(-float(np.nextafter(t2, 0.0)), R0, True) == "partial"
        assert k.l_state(-float(np.nextafter(t2, np.inf)), R0, True) == "no local recovery"
        assert k.l_state(0.0, R0, True) == "local recovery" and k.l_state(R0, R0, True) == "no local recovery"
        assert k.l_state(0.0, R0, False) == "incomplete (evidence)"
    assert k.l_state(float("nan"), R0_32, True) == "incomplete (evidence)"
    rv = dict(runs=dict(H32=dict(host_balance=dict(resid_ss_total_L=R0_32)), H16=dict(host_balance=dict(resid_ss_total_L=R0_16))))
    assert k.r0_of(rv, "H32") == R0_32 and k.r0_of(rv, "H16") == R0_16
    ok, why = k.replay_valid(_lset())
    assert ok and why == []
    cases = dict(deadline=_lset(info=dict(deadline_hit=True, error=None)), error=_lset(info=dict(deadline_hit=False, error="boom")),
                 short=_lset(n=79))
    s = _lset()
    s["chunks"][3]["stalled"], s["chunks"][3]["complete"] = True, False
    cases["stalled"] = s
    s = _lset()
    s["chunks"][4]["deck"] = dict(pass_=False, why=["x"])
    cases["deck"] = s
    s = _lset()
    s["chunks"][5]["norms"] = dict(state="fails")
    cases["norms fail"] = s
    s = _lset()
    s["chunks"][6]["norms"] = dict(state="incomplete (clock)")
    cases["norms incomplete"] = s
    for name, s in cases.items():
        ok, why = k.replay_valid(s)
        assert not ok and why, name


# ---- U4. the balance reading and V on a coupled run -------------------------------------------------------------------------------------
def _L(st, valid=True, RL=0.0, R0=R0_32):
    return dict(valid=valid, state=st, R_L=RL, R0=R0)


def _H(**o):
    x = dict(valid=True, why=[], reached_t_b=True, complete=True, R_H=-0.05, acceptance="accepted", failed=[])
    x.update(o)
    return x


def _mchunks(n=80):
    return [dict(k=i, stalled=False, logs=dict(equal=True), norms=dict(state="pass"), I1=dict(pass_=True), I2=dict(pass_=True)) for i in range(n)]


def test_U4_the_balance_reading_needs_valid_evidence_before_any_substantive_state():
    k = _k()
    a = abs(R0_32)
    b = lambda L, H_: k.balance_reading(L, H_)["state"]
    assert b(_L("local recovery"), _H()) == "supported"
    assert b(_L("local recovery"), _H(valid=False, why=["norms fails"], R_H=-2.0)) == "incomplete"            # not "mixed"
    assert b(_L("local recovery"), _H(valid=False, why=["D"], R_H=-2.5)) == "incomplete"                      # not "not supported"
    assert b(_L("local recovery"), _H(complete=False, acceptance="not accepted (A6)", failed=["A6"], R_H=-1.5)) == "not supported"
    assert b(_L("partial"), _H(complete=False, acceptance="not accepted (A6)", R_H=-1.5)) == "not supported"
    assert b(_L("local recovery"), _H(R_H=-(a / 10.0))) == "supported"
    assert b(_L("local recovery"), _H(R_H=-float(np.nextafter(a / 10.0, np.inf)))) == "mixed"
    assert b(_L("local recovery"), _H(R_H=-(a / 2.0))) == "not supported"
    assert b(_L("local recovery"), _H(R_H=-float(np.nextafter(a / 2.0, 0.0)))) == "mixed"
    assert b(_L("partial"), _H(R_H=-0.01)) == "mixed"
    assert b(_L("local recovery"), _H(complete=False, acceptance="not accepted (A2)", R_H=-0.01)) == "mixed"
    assert b(_L("no local recovery"), None) == "not supported"
    assert b(_L("local recovery"), None) == "incomplete"
    assert b(_L("incomplete (evidence)", valid=False), None) == "incomplete"
    assert b(_L("local recovery"), _H(valid=False, why=["rung-2 chunks [3]"])) == "incomplete"
    assert b(_L("local recovery"), _H(valid=False, reached_t_b=False, why=["t_b not reached"])) == "incomplete"
    r = k.balance_reading(_L("partial", RL=-0.5), _H(R_H=-0.4))
    assert r["state"] == "mixed" and r["parts"]["L_state"] == "partial" and r["parts"]["R_L_over_R0"] == pytest.approx(0.5 / a)
    assert r["parts"]["R_H_over_R0"] == pytest.approx(0.4 / a) and r["parts"]["H_acceptance"] == "accepted" and r["parts"]["failed_criterion"]
    assert k.balance_reading(_L("local recovery"), _H())["parts"]["failed_criterion"] is None
    # V on a coupled run
    M = dict(n=80, metered=80, stalled=[], info=dict(deadline_hit=False, error=None), I1=dict(pass_=True), I2=dict(pass_=True),
             logs=dict(all_equal=True), norms=dict(state="pass"), chunks=_mchunks())
    X = dict(reached_t_b=True, rungs=dict(rung2_chunks=[]))
    ok, why = k.coupled_valid(dict(pass_=True), X, M)
    assert ok and why == []
    breaks = dict(D=(dict(pass_=False), X, M), rung2=(dict(pass_=True), dict(X, rungs=dict(rung2_chunks=[3])), M),
                  t_b=(dict(pass_=True), dict(X, reached_t_b=False), M), no_meter=(dict(pass_=True), X, None),
                  not_read=(dict(pass_=True), X, dict(M, not_read="x")), short=(dict(pass_=True), X, dict(M, n=79)),
                  stalled=(dict(pass_=True), X, dict(M, stalled=[2])), deadline=(dict(pass_=True), X, dict(M, info=dict(deadline_hit=True, error=None))),
                  I1=(dict(pass_=True), X, dict(M, I1=dict(pass_=False))), I2=(dict(pass_=True), X, dict(M, I2=dict(pass_=False))),
                  logs=(dict(pass_=True), X, dict(M, logs=dict(all_equal=False))), norms=(dict(pass_=True), X, dict(M, norms=dict(state="fails"))))
    for name, args in breaks.items():
        ok, why = k.coupled_valid(*args)
        assert not ok and why, name


# ---- U5. the screens, the candidate and its tolerance status ----------------------------------------------------------------------------
def test_U5_the_candidate_needs_V_on_all_three_and_carries_its_tolerance_status():
    k = _k()
    V = dict(H16p=True, H32p=True, J2p=True)
    c = k.candidate_p("pass", "pass", V, "pass", "exceeds")
    assert c["C"] == "H16p" and c["provisional"] is True and c["tolerance"] == "pass" and c["reading"].startswith("provisional candidate")
    c = k.candidate_p("exceeds", "pass", V, "pass", "pass")
    assert c["C"] == "H32p" and c["tolerance"] == "untested"
    c = k.candidate_p("pass", "exceeds", V, "pass", "exceeds")
    assert c["C"] == "J2p" and c["tolerance"] == "exceeds"
    c = k.candidate_p("exceeds", "exceeds", V, "pass", "pass")
    assert c["C"] is None and c["reading"] == "no candidate"
    for host, rn in (("incomplete", "pass"), ("pass", "incomplete")):
        c = k.candidate_p(host, rn, V, "pass", "pass")
        assert c["C"] is None and c["reading"] == "incomplete (screen)"
    for bad in ("H16p", "H32p", "J2p"):
        c = k.candidate_p("pass", "pass", dict(V, **{bad: False}), "pass", "pass")
        assert c["C"] is None and c["reading"] == "incomplete (evidence)" and bad in " ".join(c["why"])
    with pytest.raises(ValueError):
        k.candidate_p("maybe", "pass", V, "pass", "pass")
    # a screen: W4b-2h's compare, and incomplete when D fails on a member
    s = 0.2 * H.B_
    Y = H._items("H16p", {kk: 0.0 for kk in H.KEYS})
    X = H._items("H32p", {kk: s for kk in H.KEYS})
    g = k.screen(X, H._acc(), "H32p", dict(pass_=True), Y, H._acc(), "H16p", dict(pass_=True), H.KEYS)
    assert g["state"] == "pass" and g["max_over_b"] == pytest.approx(0.2)
    g = k.screen(X, H._acc(), "H32p", dict(pass_=False), Y, H._acc(), "H16p", dict(pass_=True), H.KEYS)
    assert g["state"] == "incomplete" and any("D" in w_ for w_ in g["why"])
    Y16 = H._items("H16", {kk: 0.0 for kk in H.KEYS})
    g = k.screen(X, H._acc(), "H32p", None, Y16, H._acc(), "H16", None, H.KEYS)                  # an archived twin: no D
    assert g["state"] == "pass"


# ---- U6. the order and the stopping rule ----------------------------------------------------------------------------------------------
def _ac(monkeypatch, k):
    monkeypatch.setattr(k, "power", lambda: dict(source="AC", text="Now drawing from 'AC Power'", at="t"))


def _launch(calls):
    def f(out, arm, log=print):
        calls.append(arm)
        raise RuntimeError("launched")
    return f


def _EL(launch, state="local recovery", valid=True):
    return dict(launch=launch, sets=dict(L32=dict(valid=valid, why=[], state=state, R_L=-0.05, R0=R0_32,
                                                  tables=dict(read=80, unequal=[]), one=dict(read=True, share=0.05)),
                                         L16=dict(valid=True, why=[], state="local recovery", R_L=-0.001, R0=R0_16,
                                                  tables=dict(read=80, unequal=[]), one=dict(read=True, share=0.05))),
                package=dict(lines=dict(L32=state)))


def test_U6_the_order_no_coupled_run_unless_L32_reads_local_recovery_or_partial_with_V(tmp_path, monkeypatch):
    k = _k()
    _ac(monkeypatch, k)
    calls = []
    monkeypatch.setattr(k, "_arm_run", _launch(calls))
    out = str(tmp_path / "o")
    os.makedirs(out)
    with pytest.raises(SystemExit, match="B"):
        k.stage_L(out, log=quiet)
    for arm in k.RUNS:
        with pytest.raises(SystemExit, match="B"):
            k.stage_run(out, arm, log=quiet)
    I._jw(out, "W4b2k_B", dict(all_pass=True))
    with pytest.raises(SystemExit, match="L has not run"):
        k.stage_EL(out, log=quiet)
    for arm in k.RUNS:
        with pytest.raises(SystemExit, match="EL"):
            k.stage_run(out, arm, log=quiet)
    for st, valid in (("no local recovery", True), ("incomplete (evidence)", False), ("partial", False)):
        I._jw(out, "W4b2k_EL", _EL(False, st, valid))
        for arm in k.RUNS:
            with pytest.raises(SystemExit, match="stopping rule"):
                k.stage_run(out, arm, log=quiet)
    assert calls == []
    I._jw(out, "W4b2k_EL", _EL(True))
    for arm in k.RUNS:
        with pytest.raises(RuntimeError, match="launched"):
            k.stage_run(out, arm, log=quiet)
    assert calls == list(k.RUNS)
    I._jw(out, "W4b2k_H16p", dict(reached=[]))
    with pytest.raises(SystemExit, match="exists"):                                       # one run each, no rerun
        k.stage_run(out, "H16p", log=quiet)
    # E: needs EL; with the stopping rule, written without the runs; with a launch, the three runs and their meters first
    with pytest.raises(SystemExit, match="EL"):
        k.stage_E(str(tmp_path / "e0"), log=quiet)
    e1 = str(tmp_path / "e1")
    I._jw(e1, "W4b2k_EL", _EL(False, "no local recovery"))
    k.stage_E(e1, log=quiet)
    E = json.load(open(os.path.join(e1, "W4b2k_E.json")))
    assert E["launched"] is False and E["balance"]["state"] == "not supported" and E["runs"] == {}
    assert "did not meet the registered local-recovery screen" in E["package"]["lines"]["stop"]
    e2 = str(tmp_path / "e2")
    I._jw(e2, "W4b2k_EL", _EL(True))
    with pytest.raises(SystemExit, match="has not run"):
        k.stage_E(e2, log=quiet)
    for arm in k.RUNS:
        I._jw(e2, f"W4b2k_{arm}", dict(reached=[0.083328]))
    with pytest.raises(SystemExit, match="meter"):
        k.stage_E(e2, log=quiet)
    # the meter needs B and the run
    o6 = str(tmp_path / "o6")
    I._jw(o6, "W4b2k_B", dict(all_pass=True))
    with pytest.raises(SystemExit, match="has not run"):
        k.stage_M(o6, "H16p", log=quiet)
    # the summary is written without E (an early stop)
    o7 = str(tmp_path / "o7")
    I._jw(o7, "W4b2k_B", dict(all_pass=True))
    I._jw(o7, "W4b2k_EL", _EL(False, "no local recovery"))
    k.stage_summary(o7, log=quiet)
    S = json.load(open(os.path.join(o7, "W4b2k_gates.json")))
    assert S["predictions"]["P1"]["hit"] is True and S["predictions"]["P12a"]["hit"] is False and S["predictions"]["P5"]["hit"] is None
    assert S["package"]["lines"]["L32"] == "no local recovery"


# ---- U7. the power gate, main and the provenance -----------------------------------------------------------------------------------------
def test_U7_every_launch_refuses_battery_without_a_deviation_main_forwards_it_and_provenance_is_recorded(tmp_path, monkeypatch):
    k = _k()
    monkeypatch.setattr(k, "power", lambda: dict(source="battery", text="Now drawing from 'Battery Power'", at="t"))
    calls = []
    monkeypatch.setattr(k, "_arm_run", _launch(calls))
    out = str(tmp_path / "o")
    I._jw(out, "W4b2k_B", dict(all_pass=True))
    I._jw(out, "W4b2k_EL", _EL(True))
    with pytest.raises(SystemExit, match="AC"):
        k.stage_B(str(tmp_path / "b"), log=quiet)
    assert not os.path.exists(os.path.join(str(tmp_path / "b"), "W4b2k_B.json"))
    for arm in k.RUNS:
        with pytest.raises(SystemExit, match="AC"):
            k.stage_run(out, arm, log=quiet)
        with pytest.raises(RuntimeError, match="launched"):
            k.stage_run(out, arm, log=quiet, deviation="8-2")
    assert calls == list(k.RUNS)
    # L
    ol = str(tmp_path / "ol")
    I._jw(ol, "W4b2k_B", dict(all_pass=True))
    with pytest.raises(SystemExit, match="AC"):
        k.stage_L(ol, log=quiet)
    assert not os.path.exists(os.path.join(ol, "W4b2k_L.json"))
    monkeypatch.setattr(k, "_geom", lambda: (dict(shape=(2, 3, 4)), None))
    monkeypatch.setattr(k, "_source", lambda twin: (str(tmp_path / twin), [dict(name=f"c{i:04d}a0") for i in range(80)]))
    monkeypatch.setattr(k, "replay_set", lambda *a, **kw: ([], [], dict(deadline_hit=False, error=None, n=80, n_done=0, wall_s=0.0)))
    k.stage_L(ol, log=quiet, deviation="8-2")
    L = json.load(open(os.path.join(ol, "W4b2k_L.json")))
    assert L["power"]["deviation"] == "8-2" and L["provenance"]["git_head"] and L["power_end"]
    # M
    om = str(tmp_path / "om")
    I._jw(om, "W4b2k_B", dict(all_pass=True))
    I._jw(om, "W4b2k_H16p", dict(reached=[]))
    with pytest.raises(SystemExit, match="AC"):
        k.stage_M(om, "H16p", log=quiet)
    k.stage_M(om, "H16p", log=quiet, deviation="8-2")
    M = json.load(open(os.path.join(om, "W4b2k_M_H16p.json")))
    assert M["power"]["deviation"] == "8-2" and M["not_read"] and M["provenance"]["git_head"]
    # the provenance: the run path includes the driver; the executable's sha256
    pf = tmp_path / "pf" / "bin"
    os.makedirs(pf)
    (pf / "parflow").write_bytes(b"not a solver")
    monkeypatch.setenv("PARFLOW_DIR", str(tmp_path / "pf"))
    p = k.provenance()
    import hashlib
    assert p["parflow_sha256"] == hashlib.sha256(b"not a solver").hexdigest() and "parflow/cases/w4b2k.py" in k.RUN_PATH
    assert "parflow/cases/w4b2q.py" in k.RUN_PATH and "parflow/cases/w4b2h.py" in k.RUN_PATH
    # main forwards the deviation
    seen = []
    for stage, fn in (("B", "stage_B"), ("L", "stage_L"), ("H16p", "stage_run"), ("H32p", "stage_run"), ("J2p", "stage_run"), ("M", "stage_M")):
        monkeypatch.setattr(k, fn, lambda *a, deviation=None, **kw: seen.append(deviation))
        argv = ["w4b2k.py", "--stage", stage, "--out", str(tmp_path / "m"), "--battery-deviation", f"d-{stage}"] + (["--arm", "H16p"] if stage == "M" else [])
        monkeypatch.setattr(sys, "argv", argv)
        k.main()
    assert seen == ["d-B", "d-L", "d-H16p", "d-H32p", "d-J2p", "d-M"]


# ---- U8. the clause-level scoring -------------------------------------------------------------------------------------------------------
def _facts(arm, **o):
    k = _k()
    f = dict(reached_t_b=True, acceptance="accepted", flagged=[], rung2=[], M40=True, M43=True, M43_chunks=80, D=True,
             steps=k.STEPS_TWIN[arm], nni=dict(H16p=3500, H32p=6000, J2p=3500)[arm],
             dump_retries=(["c0076r3a0d1"] if arm == "H32p" else []), one_share=0.05, valid=True, R_H_L=-0.05,
             events=dict(status="read", complete=True, all_ok=True, n_bad=0))
    f.update(o)
    return f


def _cmp(state="pass", mx=0.1, rows=None):
    return dict(state=state, max_over_b=(mx if state != "incomplete" else None), settle8=(rows if rows is not None else [-0.2] * 8))


def _E(**o):
    k = _k()
    E = dict(launched=True, runs={a: dict(facts=_facts(a)) for a in k.RUNS},
             comparisons=dict(host=_cmp(), rn=_cmp(), tol16=_cmp(), tolJ2=_cmp()),
             candidate=dict(reading="provisional candidate H16p", C="H16p"), balance=dict(state="supported"))
    E.update(o)
    return E


def test_U8_each_prediction_is_scored_by_its_clauses():
    k = _k()
    B = dict(all_pass=True)
    P = k.score_predictions(B, _EL(True), _E())
    assert all(P[x]["hit"] is True for x in k.ORDER), {x: P[x]["hit"] for x in k.ORDER}
    assert k.ORDER == ["P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8", "P9", "P10", "P11", "P12a", "P12b", "P12c", "P13"]
    # a run that reaches t_b and fails A6: P5 a miss
    E = _E()
    E["runs"]["H32p"]["facts"] = _facts("H32p", acceptance="not accepted (A6)")
    assert k.score_predictions(B, _EL(True), E)["P5"]["hit"] is False
    # a failed deck: P5 a miss
    E = _E()
    E["runs"]["J2p"]["facts"] = _facts("J2p", D=False)
    assert k.score_predictions(B, _EL(True), E)["P5"]["hit"] is False
    # a stop before the coupled launch: P5-P11, P12b, P12c and P13 not scoreable; P12a scored; P2 a miss
    Ps = k.score_predictions(B, _EL(False, "no local recovery"), None)
    assert all(Ps[x]["hit"] is None for x in ("P5", "P6", "P7", "P8", "P9", "P10", "P11", "P12b", "P12c", "P13"))
    assert Ps["P12a"]["hit"] is False and Ps["P2"]["hit"] is False and Ps["P1"]["hit"] is True
    Ps = k.score_predictions(B, _EL(False, "incomplete (evidence)", valid=False), None)
    assert Ps["P12a"]["hit"] is None and Ps["P2"]["hit"] is None
    Ps = k.score_predictions(B, _EL(True, "partial"), _E(balance=dict(state="incomplete")))
    assert Ps["P12a"]["hit"] is False                                                          # "supported" impossible once L32 is partial
    # a known failed clause with another clause unread: a miss; unread evidence only: not scoreable
    E = _E()
    E["comparisons"]["tol16"], E["comparisons"]["tolJ2"] = _cmp("exceeds", 0.5), _cmp("incomplete")
    assert k.score_predictions(B, _EL(True), E)["P8"]["hit"] is False
    E["comparisons"]["tol16"] = _cmp("incomplete")
    assert k.score_predictions(B, _EL(True), E)["P8"]["hit"] is None
    E = _E()
    E["comparisons"]["tol16"] = _cmp("pass", 0.25)                                              # passes b/3 but not <= 0.2 b
    assert k.score_predictions(B, _EL(True), E)["P8"]["hit"] is False
    # P9's band, P10's bound, P11's two clauses
    E = _E()
    E["comparisons"]["host"] = _cmp("pass", 0.1, rows=[-0.2] * 7 + [-0.05])
    assert k.score_predictions(B, _EL(True), E)["P9"]["hit"] is False
    E = _E()
    E["comparisons"]["rn"] = _cmp("pass", 0.31)
    assert k.score_predictions(B, _EL(True), E)["P10"]["hit"] is False
    E = _E(candidate=dict(reading="incomplete (evidence)", C=None))
    assert k.score_predictions(B, _EL(True), E)["P11"]["hit"] is None
    E["comparisons"]["tol16"] = _cmp("exceeds", 0.5)
    assert k.score_predictions(B, _EL(True), E)["P11"]["hit"] is False
    assert k.score_predictions(B, _EL(True), _E(candidate=dict(reading="provisional candidate J2p", C="J2p")))["P11"]["hit"] is False
    # P6 / P7 on the runs that reach t_b, whatever their acceptance
    E = _E()
    E["runs"]["H32p"]["facts"] = _facts("H32p", reached_t_b=False, steps=None, nni=None, dump_retries=[], acceptance="incomplete (run)")
    Pp = k.score_predictions(B, _EL(True), E)
    assert Pp["P6"]["hit"] is None and Pp["P7"]["hit"] is None and Pp["P5"]["hit"] is False
    E = _E()
    E["runs"]["H32p"]["facts"] = _facts("H32p", acceptance="not accepted (A6)", dump_retries=[])
    assert k.score_predictions(B, _EL(True), E)["P6"]["hit"] is False
    E["runs"]["H32p"]["facts"] = _facts("H32p", nni=4999)
    assert k.score_predictions(B, _EL(True), E)["P7"]["hit"] is False
    # P12b / P12c; P13
    E = _E()
    E["runs"]["H32p"]["facts"] = _facts("H32p", R_H_L=-0.11)
    assert k.score_predictions(B, _EL(True), E)["P12b"]["hit"] is False
    E["runs"]["H32p"]["facts"] = _facts("H32p", valid=False, R_H_L=-0.01, one_share=None)
    Pq = k.score_predictions(B, _EL(True), E)
    assert Pq["P12b"]["hit"] is None and Pq["P12c"]["hit"] is None
    E = _E()
    E["runs"]["J2p"]["facts"] = _facts("J2p", events=dict(status="read", complete=False, all_ok=False, n_bad=1))
    assert k.score_predictions(B, _EL(True), E)["P13"]["hit"] is False
    E["runs"]["J2p"]["facts"] = _facts("J2p", events=dict(status="not read (M43)", complete=False, all_ok=False, n_bad=0))
    assert k.score_predictions(B, _EL(True), E)["P13"]["hit"] is None
    # P4's clauses
    EL = _EL(True)
    EL["sets"]["L16"]["tables"] = dict(read=80, unequal=[7])
    assert k.score_predictions(B, EL, _E())["P4"]["hit"] is False
    EL = _EL(True)
    EL["sets"]["L32"]["one"] = dict(read=True, share=0.11)
    assert k.score_predictions(B, EL, _E())["P4"]["hit"] is False
    EL = _EL(True)
    EL["sets"]["L32"]["tables"] = dict(read=79, unequal=[])
    assert k.score_predictions(B, EL, _E())["P4"]["hit"] is None
    # P2's bound
    EL = _EL(True)
    EL["sets"]["L32"]["R_L"] = -0.11
    assert k.score_predictions(B, EL, _E())["P2"]["hit"] is False
    assert k.score_predictions(dict(all_pass=False), _EL(True), _E())["P1"]["hit"] is False


# ---- U9. the norm gate and the solver histories --------------------------------------------------------------------------------------
SHAPE = (2, 3, 4)


def _blk(t, fn, ret=1, tol="1e-09", its=None, stats=True):
    lines = [f"KINSOL starting step for time {t}", "scsteptol used:        1e-16 "]
    if tol is not None:
        lines.append(f"fnormtol  used:        {tol} ")
    lines.append(f"KINSolInit nni=    0  fnorm=      {fn[0]!r}  nfe=     1 ")
    for i_, f in enumerate(fn[1:], 1):
        lines.append(f"KINSol nni=    {i_} fnorm=      {f!r} nfe=     {i_ + 1}")
    if ret is not None:
        lines.append(f"KINSol return value {ret}")
    if stats:
        lines.append(f"Nonlin. Its.:               {len(fn) - 1 if its is None else its}                 0")
    return "\n".join(lines) + "\n\n"


def _cl(scale, n=24):
    c = np.linspace(-1.0, 1.0, n).reshape(SHAPE) * scale
    return c, float(np.sqrt((c ** 2).sum()))


def test_U9_the_norm_gate_returns_a_record_and_never_raises():
    k = _k()
    c1, n1 = _cl(1e-10)
    c2, n2 = _cl(2e-10)
    seq = dict(ok=True, failures=[0, 0])
    text = _blk(0.1, [1e-5, n1]) + _blk(0.2, [1e-5, 1e-7, n2])
    g = k.chunk_norms(text, 2, seq, 1e-9, [c1, c2], SHAPE)
    assert g["state"] == "pass" and g["n"] == 2 and g["nni"] == [1, 2] and g["n_fail_blocks"] == 0 and g["max_rel_l2"] < 1e-12
    assert g["max_inf_over_tol"] == pytest.approx(2e-10 / 1e-9)
    st = lambda *a, **kw: k.chunk_norms(*a, **kw)["state"]
    # zero
    z = np.zeros(SHAPE)
    assert st(_blk(0.1, [0.0], ret=None, its=0), 1, dict(ok=True, failures=[0]), 1e-9, [z], SHAPE) == "pass"       # INITIAL_GUESS_OK
    assert st(_blk(0.1, [0.0], ret=2, its=0), 1, dict(ok=True, failures=[0]), 1e-9, [z], SHAPE) == "pass"         # printed code 2
    r = k.chunk_norms(_blk(0.1, [1e-5, 0.0]), 1, dict(ok=True, failures=[0]), 1e-9, [c1], SHAPE)
    assert r["state"] == "fails" and "zero print" in " ".join(r["why"])
    # nonfinite and invalid values
    for bad in (np.nan, np.inf, -np.inf):
        cb = c1.copy()
        cb.flat[3] = bad
        assert st(_blk(0.1, [1e-5, n1]), 1, dict(ok=True, failures=[0]), 1e-9, [cb], SHAPE) == "incomplete (nonfinite)"
    for pr in ("nan", "inf", "-1e-10"):
        tx = _blk(0.1, [1e-5, 1.0]).replace(repr(1.0), pr)
        assert st(tx, 1, dict(ok=True, failures=[0]), 1e-9, [c1], SHAPE) == "incomplete (nonfinite)", pr
    assert st(_blk(0.1, [1e-5, n1], tol="0"), 1, dict(ok=True, failures=[0]), 0.0, [c1], SHAPE) == "incomplete (nonfinite)"
    assert st(_blk(0.1, [1e-5, n1], tol="-1e-09"), 1, dict(ok=True, failures=[0]), -1e-9, [c1], SHAPE) == "incomplete (nonfinite)"
    assert st(_blk(0.1, [1e-5, n1], tol="nan"), 1, dict(ok=True, failures=[0]), 1e-9, [c1], SHAPE) == "incomplete (tolerance)"
    # coverage
    assert st("", 0, dict(ok=True, failures=[]), 1e-9, [], SHAPE) == "incomplete (coverage)"
    assert st(text, 2, seq, 1e-9, [c1], SHAPE) == "incomplete (coverage)"
    assert st(text, 2, seq, 1e-9, [c1, np.zeros((2, 3, 5))], SHAPE) == "incomplete (coverage)"
    # the tolerance
    assert st(_blk(0.1, [1e-5, n1], tol=None), 1, dict(ok=True, failures=[0]), 1e-9, [c1], SHAPE) == "incomplete (tolerance)"
    assert st(_blk(0.1, [1e-5, n1], tol="1e-08"), 1, dict(ok=True, failures=[0]), 1e-9, [c1], SHAPE) == "incomplete (tolerance)"
    assert st(_blk(0.1, [1e-5, n1], tol="1e-09"), 1, dict(ok=True, failures=[0]), 1.0000000000000001e-09, [c1], SHAPE) == "pass"  # %g precision
    # the clock
    assert st(text, 2, dict(ok=False, failures=[None, 0]), 1e-9, [c1, c2], SHAPE) == "incomplete (clock)"
    # failure blocks (§8-1: any printed code other than 1 and 2)
    tf = _blk(0.1, [1e-5, 1e-6, 1e-6], ret=4) + _blk(0.05, [1e-5, n1]) + _blk(0.15, [1e-5, 1e-7, n2])
    r = k.chunk_norms(tf, 2, dict(ok=True, failures=[1, 0]), 1e-9, [c1, c2], SHAPE)
    assert r["state"] == "pass" and r["n_fail_blocks"] == 1 and r["nni"] == [1, 2]
    assert st(tf, 2, dict(ok=True, failures=[0, 0]), 1e-9, [c1, c2], SHAPE) == "incomplete (history)"
    tf8 = _blk(0.1, [1e-5, 1e-6], ret=8) + _blk(0.05, [1e-5, n1])
    assert st(tf8, 1, dict(ok=True, failures=[1]), 1e-9, [c1], SHAPE) == "pass"
    tr = text + _blk(0.3, [1e-5, 1e-6], ret=7)                                                     # a trailing failure
    assert st(tr, 2, seq, 1e-9, [c1, c2], SHAPE) == "incomplete (history)"
    # blocks that do not parse
    assert st(_blk(0.1, [1e-5, n1], ret=None, its=1), 1, dict(ok=True, failures=[0]), 1e-9, [c1], SHAPE) == "incomplete (history)"
    assert st(_blk(0.1, [1e-5, n1], ret=None, stats=False), 1, dict(ok=True, failures=[0]), 1e-9, [c1], SHAPE) == "incomplete (history)"
    assert st("nonsense", 1, dict(ok=True, failures=[0]), 1e-9, [c1], SHAPE) == "incomplete (history)"
    assert st(text, 3, dict(ok=True, failures=[0, 0, 0]), 1e-9, [c1, c2, c2], SHAPE) == "incomplete (history)"   # fewer successes than rows
    # the two checks
    r = k.chunk_norms(_blk(0.1, [1e-5, n1 * (1 + 2e-6)]), 1, dict(ok=True, failures=[0]), 1e-9, [c1], SHAPE)
    assert r["state"] == "fails" and r["n_l2_bad"] == 1
    cbig, nbig = _cl(2e-9)
    r = k.chunk_norms(_blk(0.1, [1e-5, nbig]), 1, dict(ok=True, failures=[0]), 1e-9, [cbig], SHAPE)
    assert r["state"] == "fails" and r["n_inf_bad"] == 1
    # the aggregate
    assert k.norm_gate([])["state"] == "incomplete (coverage)"
    assert k.norm_gate([dict(state="pass", n=3), dict(state="pass", n=2)])["state"] == "pass"
    assert k.norm_gate([dict(state="pass", n=3), dict(state="fails", n=2)])["state"] == "fails"
    assert k.norm_gate([dict(state="fails", n=3), dict(state="incomplete (clock)", n=0)])["state"].startswith("incomplete")
    assert k.norm_gate([dict(state="pass", n=3), None])["state"].startswith("incomplete")
    # a booked log and a meter-replay log
    assert k.logs_equal(text, text)["equal"] is True
    assert k.logs_equal(text, _blk(0.1, [1e-5, n1]) + _blk(0.2, [1e-5, 1e-7, n2 * 1.01]))["equal"] is False
    assert k.logs_equal(tf, text)["equal"] is False
    assert k.logs_equal(text, text.replace("1e-09", "1e-08"))["equal"] is False
    assert k.logs_equal("nonsense", "nonsense")["equal"] is False


# ---- U10. the deadlines ------------------------------------------------------------------------------------------------------------------
def _gone(pid, wait=8.0):
    t0 = time.time()
    while time.time() - t0 < wait:
        p = subprocess.run(["ps", "-o", "stat=", "-p", str(pid)], capture_output=True, text=True)
        if p.returncode != 0 or not p.stdout.strip() or p.stdout.strip().startswith("Z"):
            return True
        time.sleep(0.1)
    return False


def test_U10_the_deadlines_bound_every_child_and_kill_its_process_group(tmp_path, monkeypatch):
    k = _k()
    import w4b2q as q
    # a child that starts a grandchild and sleeps
    pidf = tmp_path / "grandchild.pid"
    script = tmp_path / "child.py"
    script.write_text(textwrap.dedent(f"""
        import subprocess, time
        p = subprocess.Popen(["sleep", "60"])
        open({str(pidf)!r}, "w").write(str(p.pid))
        time.sleep(60)
    """))
    t0 = time.time()
    rr = k.run_child([sys.executable, str(script)], str(tmp_path), dict(os.environ), 1.5, str(tmp_path / "run.stdout"))
    assert rr["capped"] is True and time.time() - t0 < 20
    gpid = int(pidf.read_text())
    assert _gone(gpid), "the grandchild outlived the timeout"
    rr = k.run_child([sys.executable, "-c", "pass"], str(tmp_path), dict(os.environ), 10.0, str(tmp_path / "run2.stdout"))
    assert rr["capped"] is False and rr["rc"] == 0
    # each child's limit is min(600 s, the remaining time); no launch after the deadline
    monkeypatch.setattr(q, "stage_replay", lambda src, name, d, tm, sd: os.makedirs(d) or dict(name=name, changed={}, staged=[], db={}))
    limits = []

    def run(d, name, limit_s):
        limits.append(limit_s)
        cap = limit_s < k.CHILD_CAP_S
        return dict(rc=(-9 if cap else 0), capped=cap, wall_s=limit_s, complete=not cap)
    monkeypatch.setattr(k, "run_replay_bounded", run)
    monkeypatch.setattr(k, "_meter_chunk", lambda *a, **kw: (dict(stalled=False, steps=1), dict(fake=True)))
    ticks = iter([0.0, 100.0, 1500.0])                                          # before launch, after meter, before launch
    rows = [dict(name=f"c{i:04d}a0") for i in range(4)]
    recs, meters, info = k.replay_set(str(tmp_path / "L"), "L32", str(tmp_path / "src"), rows, 4, 0.1, None, None, False, deadline=1800.0,
                                      clock=lambda: next(ticks), log=quiet)
    assert limits == [600.0, 300.0] and info["deadline_hit"] is True and len(recs) == 2 and recs[1]["stalled"] is True
    assert recs[1]["why"] == "deadline" and meters[0] == dict(fake=True) and meters[1] is None
    limits.clear()
    recs, meters, info = k.replay_set(str(tmp_path / "L2"), "L16", str(tmp_path / "src"), rows, 4, 0.1, None, None, False, deadline=1800.0,
                                      clock=lambda: 1800.0, log=quiet)
    assert limits == [] and recs == [] and info["deadline_hit"] is True
    # the stage JSON written once, "incomplete (deadline)", with the completed coverage; one deadline over both sets
    _ac(monkeypatch, k)
    seen = []

    def rset(out, label, src, rows_, n, tm, g, reg, gates, deadline, clock=None, log=print, booked=False):
        seen.append((label, deadline, tm, gates, booked))
        if label == "L32":
            return ([dict(k=0, stalled=False, complete=True, deck=dict(pass_=True), norms=dict(state="pass"))], [None],
                    dict(deadline_hit=True, error=None, n=n, n_done=1, wall_s=1800.0))
        return [], [], dict(deadline_hit=True, error=None, n=n, n_done=0, wall_s=0.0)
    monkeypatch.setattr(k, "replay_set", rset)
    monkeypatch.setattr(k, "_geom", lambda: (dict(shape=SHAPE), None))
    monkeypatch.setattr(k, "_source", lambda twin: (str(tmp_path / twin), [dict(name=f"c{i:04d}a0") for i in range(80)]))
    monkeypatch.setattr(k, "_clock", lambda: 100.0)
    out = str(tmp_path / "o")
    I._jw(out, "W4b2k_B", dict(all_pass=True))
    k.stage_L(out, log=quiet)
    L = json.load(open(os.path.join(out, "W4b2k_L.json")))
    assert L["state"] == "incomplete (deadline)" and L["sets"]["L32"]["coverage"] == dict(replayed=1, metered=1, checked=1, of=80)
    assert L["sets"]["L16"]["coverage"]["replayed"] == 0 and L["deadline_s"] == k.L_DEADLINE_S == 1800.0
    assert [x[0] for x in seen] == ["L32", "L16"] and seen[0][1] == seen[1][1] == 100.0 + 1800.0
    assert seen[0][2:] == (0.1, False, False)
    with pytest.raises(SystemExit, match="exists"):
        k.stage_L(out, log=quiet)
    # the meters' deadline, the same way
    seen.clear()
    om = str(tmp_path / "om")
    I._jw(om, "W4b2k_B", dict(all_pass=True))
    I._jw(om, "W4b2k_H16p", dict(reached=[0.083328]))
    monkeypatch.setattr(k, "_ledger", lambda wd: (np.array([0.0, 0.083328]), [dict(name="c0000a0")]))
    monkeypatch.setattr(k, "replay_set", lambda out_, label, src, rows_, n, tm, g, reg, gates, deadline, clock=None, log=print, booked=False:
                        seen.append((label, deadline, tm, gates, booked, n)) or ([], [], dict(deadline_hit=True, error=None, n=n, n_done=0, wall_s=0.0)))
    k.stage_M(om, "H16p", log=quiet)
    M = json.load(open(os.path.join(om, "W4b2k_M_H16p.json")))
    assert seen == [("M_H16p", 100.0 + k.M_DEADLINE_S, 1.0, True, True, 1)] and k.M_DEADLINE_S == 900.0
    assert M["info"]["deadline_hit"] is True and M["deadline_s"] == 900.0


# ---- U11. the localisation reading -------------------------------------------------------------------------------------------------------
def _old(n_one=8, n_other=4, c_one=1e-4, c_other=1e-6):
    rows = [(f"{i}", "1") for i in range(n_one + n_other)]
    c = np.array([c_one] * n_one + [c_other] * n_other)
    return dict(rows=rows, c_sum=c, c_abs=np.abs(c) * 1.2, one=np.array([True] * n_one + [False] * n_other))


def test_U11_localisation_to_the_x0_01_cohort_is_a_separate_reported_reading():
    k = _k()
    old = [_old(), _old(c_one=1e-5)]
    new = []
    for o in old:
        c = np.where(o["one"], o["c_sum"] / 20.0, o["c_sum"])
        new.append(dict(rows=list(o["rows"]), c_sum=c, c_abs=np.abs(c), nni=[2] * len(c)))
    r = k.localise(old, new, True)
    assert r["state"] == "localised" and r["matched"] == [0, 1] and r["unmatched"] == []
    assert r["cohort"]["new"]["abs_r"] == pytest.approx(r["cohort"]["old"]["abs_r"] / 20.0)
    assert r["cohort"]["old"]["n"] == 16 and r["share_of_change"] == pytest.approx(1.0)
    assert r["cohort"]["old"]["sum_r"] == pytest.approx(-(8 * 1e-4 + 8 * 1e-5) / 1e-3)                          # r = -c_sum, in L
    assert k.localise(old, new, False)["state"] == "not shown"
    # cancellation: a small signed sum, a large sum of |r|
    canc = []
    for o in old:
        c = np.where(o["one"], o["c_sum"] * np.array([1.0, -1.0] * 6)[:len(o["c_sum"])], o["c_sum"])
        canc.append(dict(rows=list(o["rows"]), c_sum=c, c_abs=np.abs(c), nni=[1] * len(c)))
    r = k.localise(old, canc, True)
    assert r["state"] == "not shown" and any("cancellation" in w_ or "one by one" in w_ for w_ in r["why"])
    # the chunk that carries most of the cohort unmatched: unavailable
    um = copy.deepcopy(new)
    um[0]["rows"] = [(f"{i}", "2") for i in range(12)]
    r = k.localise(old, um, True)
    assert r["state"] == "unavailable" and r["unmatched"] == [0] and r["coverage"] < 0.9
    um[0] = None                                                                             # not metered
    assert k.localise(old, um, True)["state"] == "unavailable"
    # the complement's change dominates
    dom = []
    for o in old:
        c = np.where(o["one"], o["c_sum"] / 20.0, o["c_sum"] - 1e-3)
        dom.append(dict(rows=list(o["rows"]), c_sum=c, c_abs=np.abs(c), nni=[2] * len(c)))
    r = k.localise(old, dom, True)
    assert r["state"] == "not shown" and r["share_of_change"] < 0.9
    # the cohort is the x0.01 archive's, not the new steps'
    alt = copy.deepcopy(new)
    for x in alt:
        x["nni"] = [1] * len(x["nni"])
    assert k.localise(old, alt, True)["cohort"] == k.localise(old, new, True)["cohort"]


# ---- U12-U19. the landed review's integration (review §8-§10) ------------------------------------------------------------------------
def test_U12_every_block_needs_final_statistics_and_every_printed_norm_is_finite():
    k = _k()
    c1, n1 = _cl(1e-10)
    one = dict(ok=True, failures=[0])
    st = lambda *a: k.chunk_norms(*a)["state"]
    # ParFlow prints the final statistics after every solve (kinsol_nonlin_solver.c PrintFinalStats): a block without them is incomplete
    assert st(_blk(0.1, [1e-5, n1], ret=1, stats=False), 1, one, 1e-9, [c1], SHAPE) == "incomplete (history)"
    tf = _blk(0.1, [1e-5, 1e-6], ret=4, stats=False) + _blk(0.05, [1e-5, n1])
    assert st(tf, 1, one | dict(failures=[1]), 1e-9, [c1], SHAPE) == "incomplete (history)"
    assert k.history(_blk(0.1, [1e-5, n1], ret=1, stats=False))["bad"] == [0]
    # every printed norm: the initial, the intermediate, a failure block's
    assert st(_blk(0.1, [float("nan"), n1]), 1, one, 1e-9, [c1], SHAPE) == "incomplete (nonfinite)"
    assert st(_blk(0.1, [1e-5, float("inf"), n1]), 1, one, 1e-9, [c1], SHAPE) == "incomplete (nonfinite)"
    assert st(_blk(0.1, [-1e-5, n1]), 1, one, 1e-9, [c1], SHAPE) == "incomplete (nonfinite)"
    tn = _blk(0.1, [1e-5, float("nan")], ret=4) + _blk(0.05, [1e-5, n1])
    assert st(tn, 1, dict(ok=True, failures=[1]), 1e-9, [c1], SHAPE) == "incomplete (nonfinite)"
    assert st(_blk(0.1, [1e-5, n1]), 1, one, 1e-9, [c1], SHAPE) == "pass"


def test_U13_V_on_a_replay_set_needs_distinct_expected_chunks_with_consistent_summaries():
    k = _k()
    names = [f"c{i:04d}a0" for i in range(80)]
    assert k.replay_valid(_lset(), names) == (True, [])
    dup = _lset()
    dup["chunks"] = [copy.deepcopy(dup["chunks"][0]) for _ in range(80)]                    # eighty copies of one chunk record
    assert not k.replay_valid(dup)[0] and not k.replay_valid(dup, names)[0]
    gap = _lset()
    gap["chunks"][5]["k"] = 81
    assert not k.replay_valid(gap)[0]
    assert not k.replay_valid(_lset(), names[:79] + ["c9999a0"])[0]                           # a name not the expected chunk's
    for f_, val in (("steps", 3), ("rows", [["0.1", "0.1"]])):
        s = _lset()
        s["chunks"][7][f_] = val
        assert not k.replay_valid(s)[0], f_
    s = _lset()
    s["chunks"][8]["norms"] = dict(state="pass", n=2, nni=[2])
    assert not k.replay_valid(s)[0]
    ok, why = k.replay_valid(_lset(), names, stage_deadline=True)
    assert not ok and any("deadline" in w_ for w_ in why)
    assert k.stage_deadline_of(dict(state="incomplete (deadline)")) is True and k.stage_deadline_of(dict(state="covered", deadline_expired=True)) is True
    assert k.stage_deadline_of(dict(state="covered", deadline_expired=False)) is False


def test_U14_V_on_a_coupled_run_needs_its_chunk_records():
    k = _k()
    D, X = dict(pass_=True), dict(reached_t_b=True, rungs=dict(rung2_chunks=[]))
    base = dict(n=80, metered=80, stalled=[], info=dict(deadline_hit=False, error=None), I1=dict(pass_=True), I2=dict(pass_=True),
                logs=dict(all_equal=True), norms=dict(state="pass"), chunks=_mchunks())
    assert k.coupled_valid(D, X, base) == (True, [])
    nochunks = {kk: vv for kk, vv in base.items() if kk not in ("chunks", "metered")}                # summaries only
    assert not k.coupled_valid(D, X, nochunks)[0]
    assert not k.coupled_valid(D, X, dict(base, chunks=[copy.deepcopy(base["chunks"][0]) for _ in range(80)]))[0]
    for f_, val in (("logs", dict(equal=False)), ("norms", dict(state="fails")), ("I1", dict(pass_=False)), ("I2", None), ("stalled", True)):
        ch = _mchunks()
        ch[9][f_] = val
        assert not k.coupled_valid(D, X, dict(base, chunks=ch))[0], f_
    assert not k.coupled_valid(D, X, dict(base, metered=79))[0]


def test_U15_R_L_needs_every_chunks_meter_arrays():
    k = _k()
    S = _lset()
    z = {f"c{i:04d}_dom_{q}": np.array([1e-6, 2e-6]) for i in range(80) for q in ("c_sum", "c_abs")}
    assert k.meter_complete(S, z) == (True, [])
    assert not k.meter_complete(S, None)[0]
    z1 = dict(z)
    z1.pop("c0003_dom_c_sum")
    assert not k.meter_complete(S, z1)[0]
    assert not k.meter_complete(S, dict(z, c0004_dom_c_abs=np.array([1e-6])))[0]               # length against the chunk's steps
    assert not k.meter_complete(S, dict(z, c0005_dom_c_sum=np.array([np.nan, 1e-6])))[0]


def test_U16_missing_old_cohort_evidence_makes_the_localisation_unavailable_and_the_steps_are_counted():
    k = _k()
    old = [_old(), _old(c_one=1e-5)]
    new = []
    for o in old:
        c = np.where(o["one"], o["c_sum"] / 20.0, o["c_sum"])
        c[0] = o["c_sum"][0] * 2.0                                                            # one cohort step grows
        c[1] = o["c_sum"][1]                                                                  # one is unchanged
        new.append(dict(rows=list(o["rows"]), c_sum=c, c_abs=np.abs(c)))
    r = k.localise(old, new, True)
    assert r["steps"] == dict(n=16, decrease=12, increase=2, unchanged=2, not_tenfold=4)
    r = k.localise([None, old[1]], [new[0], new[1]], True)
    assert r["state"] == "unavailable" and any("old" in w_ for w_ in r["why"])


def test_U17_the_deadline_before_each_launch_after_each_meter_and_over_the_whole_of_L(tmp_path, monkeypatch):
    k = _k()
    import w4b2q as q
    monkeypatch.setattr(q, "stage_replay", lambda src, name, d, tm, sd: os.makedirs(d) or dict(name=name, changed={}, staged=[], db={}))
    limits = []

    def run(d, name, limit_s):
        limits.append(limit_s)
        return dict(rc=0, capped=False, wall_s=1.0, complete=True)
    monkeypatch.setattr(k, "run_replay_bounded", run)
    monkeypatch.setattr(k, "_meter_chunk", lambda *a, **kw: (dict(stalled=False, steps=1), dict(fake=True)))
    rows = [dict(name=f"c{i:04d}a0") for i in range(3)]
    # staging took the time: the clock read just before the launch is past the deadline -- no launch
    recs, meters, info = k.replay_set(str(tmp_path / "a"), "L32", str(tmp_path / "src"), rows, 3, 0.1, None, None, False, deadline=1.0,
                                      clock=lambda: 2.0, log=quiet)
    assert limits == [] and recs == [] and info["deadline_hit"] is True and info["staged_not_launched"] == 0
    # the meter ran past the deadline: the set is stopped and marked
    ticks = iter([0.0, 2000.0])
    recs, meters, info = k.replay_set(str(tmp_path / "b"), "L32", str(tmp_path / "src"), rows, 3, 0.1, None, None, False, deadline=1800.0,
                                      clock=lambda: next(ticks), log=quiet)
    assert limits == [600.0] and len(recs) == 1 and info["deadline_hit"] is True and recs[0]["over_deadline_s"] == 200.0
    # the whole of L: past the deadline at the stage's end -> 'incomplete (deadline)', and EL's V then fails on both sets
    _ac(monkeypatch, k)
    monkeypatch.setattr(k, "replay_set", lambda *a, **kw: ([], [], dict(deadline_hit=False, error=None, n=80, n_done=0, wall_s=0.0)))
    monkeypatch.setattr(k, "_geom", lambda: (dict(shape=SHAPE), None))
    monkeypatch.setattr(k, "_source", lambda twin: (str(tmp_path / twin), [dict(name=f"c{i:04d}a0") for i in range(80)]))
    clk = iter([0.0, 5000.0])
    monkeypatch.setattr(k, "_clock", lambda: next(clk))
    out = str(tmp_path / "o")
    I._jw(out, "W4b2k_B", dict(all_pass=True))
    k.stage_L(out, log=quiet)
    L = json.load(open(os.path.join(out, "W4b2k_L.json")))
    assert L["state"] == "incomplete (deadline)" and L["deadline_expired"] is True and k.stage_deadline_of(L) is True


def test_U18_the_attribution_carries_each_cohorts_cell_closures():
    k = _k()
    chunks = [dict(k=0, stalled=False, norms=dict(nni=[1, 2, 1])), dict(k=1, stalled=False, norms=dict(nni=[2, 2]))]
    z = {"c0000_dom_c_sum": np.array([1e-6, 2e-6, 3e-6]), "c0000_dom_c_abs": np.array([4e-6, 5e-6, 6e-6]),
         "c0001_dom_c_sum": np.array([1e-6, 1e-6]), "c0001_dom_c_abs": np.array([2e-6, 2e-6])}
    zt = {"c0000_dom_c_sum": np.array([1e-3]), "c0001_dom_c_sum": np.array([2e-3])}
    a = k.attribution_of(chunks, z, zt)
    assert a["one_iteration"]["c_abs"] == pytest.approx((4e-6 + 6e-6) / 1e-3) and a["other"]["c_abs"] == pytest.approx((5e-6 + 4e-6) / 1e-3)
    assert a["all"]["c_abs"] == pytest.approx(a["one_iteration"]["c_abs"] + a["other"]["c_abs"])
    assert a["one_iteration"]["sum_r"] == pytest.approx(-(4e-6) / 1e-3) and a["per_chunk"][1]["old_L"] == pytest.approx(-2.0)


def test_U19_the_endpoint_balances_and_the_window_rows():
    k = _k()
    t = np.array([0.0, 0.083328, 0.12499199999999999, 0.2])
    e = k.endpoint_balances(t, [-1e-6, -2e-6, None])
    assert e["0.083328"] == pytest.approx(-1e-3) and e["0.12499199999999999"] == pytest.approx(-3e-3) and "0.166656" not in e
    assert k.endpoint_balances(t, [None, -2e-6, -1e-6])["0.083328"] is None
    rows = [dict(chunk=i, t0=0.1 * i, dt=0.1, dry_out=(19 if i == 1 else 0), source_in=0.01 * (i + 1), deviation_in=(-3e-4 if i == 1 else 0.0),
                 source_booked=0.01 * (i + 1) - (3e-4 if i == 1 else 0.0)) for i in range(3)]
    z = dict(pond_sump=np.array([0.0, 2e-4, 3e-4, 0.0]), V_seg=np.ones((4, 19)) * np.array([[1.0], [2.0], [3.0], [4.0]]) * 1e-3,
             outlet_vol=np.array([0.0, 1e-4, 0.0, 0.0]), exchange_rate=np.array([0.0, 1.0, 0.5, 0.2]))
    w = k.window_rows(rows, z, [1, 2])
    assert [x["chunk"] for x in w] == [1, 2] and w[0]["dry_out"] == 19 and w[0]["deviation_in_L"] == pytest.approx(-0.3)
    assert w[0]["pond_sump_start_L"] == pytest.approx(0.2) and w[0]["pond_sump_end_L"] == pytest.approx(0.3)
    assert w[1]["V_seg_end_L"] == pytest.approx(19 * 4e-3 / 1e-3) and w[0]["source_in_L"] == pytest.approx(20.0)
