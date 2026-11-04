"""W4b-2m (prereg docs/plans/2026-11-03-W4b-2m-candidate-tolerance-prereg.md): H32''s arguments and W's replays (U1), the deck gates (U2),
W's reading (U3), tol32 and the tolerance status (U4), the order (U5), the power gate, `main` and the provenance (U6), the clause-level
scoring (U7), W's deadline and the process-group kill (U8). Codex's landed review (2026-11-04): the tolerance status needs V on both
members, through stage E (U9); the settling rule's boundaries (U10); W's evidence once each, named, M-I1 whole, and the first-order
extrapolation (U11); the W meter's pond sum and its missing end state (U12); the scoring contracts (U13); the review diagnostics (U14).

Synthetic inputs, fake children, synthetic stage records; no ParFlow. Written before the code."""
import json
import os
import sys
import textwrap
import time

import numpy as np
import pytest

import test_w4b2h as H
import test_w4b2i as I
import test_w4b2k as K
from test_w4b_extensions import _ladder                                  # noqa: E402

quiet = lambda *a, **k: None
TOLK = "Solver.Nonlinear.ResidualTol"
REF32, REF16 = 0.4369002350854561, 0.3288834187403839


def _m():
    _ladder()
    import w4b2m
    return w4b2m


# ---- U1. H32''s arguments and W's replays -------------------------------------------------------------------------------------------
def test_U1_H32pp_is_H32p_with_host_tol_factor_0_0001_and_W_replays_step_div_only(tmp_path, monkeypatch):
    m = _m()
    import w4b2k as k
    import w4b2j as j
    import w4b2q as q
    import w4b_ladder as w
    got = []

    def rec(*a, **kw):
        got.append((a, kw))
        raise RuntimeError("recorded, not run")
    monkeypatch.setattr(w, "run_coupled", rec)
    orig = (j._arm_record, j.PREREG, dict(j.CHANGE))
    k._arm_run(str(tmp_path / "k"), "H32p", log=quiet)
    b_a, b_k = got[-1]
    out = str(tmp_path / "m")
    r_, wd = m._arm_run(out, "H32pp", log=quiet)
    a_, k_ = got[-1]
    assert repr(a_[:3]) == repr(b_a[:3]) and os.path.basename(a_[3]) == "H32pp"
    apart = {"log", "log_header", "wall_cap_s", "host_tol_factor"}
    js = lambda d: json.dumps({kk: vv for kk, vv in d.items() if kk not in apart}, sort_keys=True, default=repr)
    assert js(k_) == js(b_k) and set(k_) == set(b_k)
    assert b_k["host_tol_factor"] == 0.001 and k_["host_tol_factor"] == 0.0001 and k_["wall_cap_s"] == b_k["wall_cap_s"] == 180 * 60.0
    assert k_["log_header"]["prereg"] == m.PREREG and k_["log_header"]["arm"] == "H32pp"
    assert r_["prereg"] == m.PREREG and r_["base"]["run"] == "H32p" and r_["base"]["host_tol_factor"] == 0.001 and r_["host_tol_factor"] == 0.0001
    assert (j._arm_record, j.PREREG, dict(j.CHANGE)) == orig
    assert m.RUN == "H32pp" and m.TWIN == "H32p" and m.STEP_DIVS == (1, 2, 4, 8) and m.W_CHUNK == 73 and m.W_SETS == dict(W32="H32p", W16="H16p")
    assert m.STAGE_JSON["W"] == "W4b2m_W" and m._m_key() == "W4b2m_M_H32pp" and m.OUT.endswith("parflow-runs/w4b2m")
    # W's replays: stage_replay with tol_mult 1 and step_div 1, 2, 4, 8
    calls = []

    def stage(src, name, d, tm, sd):
        calls.append((src, name, tm, sd))
        os.makedirs(d)
        return dict(name=name, changed={}, staged=[], db={})
    monkeypatch.setattr(q, "stage_replay", stage)
    monkeypatch.setattr(k, "run_replay_bounded", lambda d, name, limit_s: dict(rc=1, capped=False, wall_s=0.0, complete=False))
    recs, info = m.w_set(str(tmp_path / "W"), "W32", "/src/H32p", "c0073r2a0", [], m.STEP_DIVS, None, None, deadline=1e9, clock=lambda: 0.0, log=quiet)
    assert calls == [("/src/H32p", "c0073r2a0", 1.0, float(s)) for s in (1, 2, 4, 8)]
    assert [x["s"] for x in recs] == [1, 2, 4, 8] and all(x["stalled"] for x in recs) and info["deadline_hit"] is False


# ---- U2. the deck gates -----------------------------------------------------------------------------------------------------------
def test_U2_the_deck_gates_for_H32pp_and_for_W():
    m = _m()
    import w4b2q as q
    assert m.expected(0) == pytest.approx(1e-10, rel=1e-12) and m.expected(2) == pytest.approx(1e-9, rel=1e-12)
    twin = {TOLK: "1e-09", "TimeStep.MaxStep": "0.001"}
    first = dict(twin, **{TOLK: "1e-10"})
    decks = {"c0000a0": first, "c0001r2a2": {TOLK: "1e-09"}, "c0076r3a0d1": {TOLK: "1e-10"}}
    assert m.deck_gate_H(first, twin, decks)["pass_"]
    assert not m.deck_gate_H(first, twin, dict(decks, c0001r2a2={TOLK: "1e-10"}))["pass_"]          # rung 2 is 1e-9 at x0.0001
    assert not m.deck_gate_H(dict(twin), twin, dict(decks, c0000a0=dict(twin)))["pass_"]             # the tolerance not changed
    assert not m.deck_gate_H(first, dict(twin, **{TOLK: "1e-08"}), decks)["pass_"]                   # the twin not at x0.001
    arch = {TOLK: "1e-09", "TimingInfo.DumpInterval": "0.5", "Solver.PrintVelocities": "False", "Solver.PrintQxOverland": "False",
            "Solver.PrintQyOverland": "False", "TimeStep.InitialStep": "1.7e-05", "TimeStep.MaxStep": "0.000127"}
    for s in (1, 2, 4, 8):
        new, _ch = q.replay_db(arch, 1.0, float(s))
        g = m.deck_gate_w(arch, new, s)
        assert g["pass_"], s
        assert (("TimeStep.MaxStep" in g["changed"]) == (s > 1)) and TOLK not in g["changed"]
    assert not m.deck_gate_w(arch, q.replay_db(arch, 1.0, 2.0)[0], 4)["pass_"]                     # the wrong step_div
    assert not m.deck_gate_w(arch, q.replay_db(arch, 0.1, 2.0)[0], 2)["pass_"]                     # the tolerance changed
    assert not m.deck_gate_w(arch, dict(q.replay_db(arch, 1.0, 2.0)[0], **{"TimeStep.MinStep": "1e-7"}), 2)["pass_"]


# ---- U3. W's reading ---------------------------------------------------------------------------------------------------------------
def _wrec(s, pond, **o):
    x = dict(s=s, name="c0073r2a0", complete=True, stalled=False, deck=dict(pass_=True), norms=dict(state="pass"), pond_L=pond, I1=(dict(pass_=True, exact=True) if s == 1 else None))
    x.update(o)
    return x


def _W(p, q_, **o):
    W = dict(sets=dict(W32=dict(name="c0073r2a0", ref_L=REF32, recs=[_wrec(s, v) for s, v in zip((1, 2, 4, 8), p)], info=dict(deadline_hit=False, error=None)),
                       W16=dict(name="c0073r2a0", ref_L=REF16, recs=[_wrec(s, v) for s, v in zip((1, 2, 4, 8), q_)], info=dict(deadline_hit=False, error=None))))
    W.update(o)
    return W


def test_U3_W_reads_settling_not_settling_mixed_or_incomplete():
    m = _m()
    q_ = [REF16, REF32 + 0.002, 0.49, 0.52]
    r = m.w_reading(_W([REF32, REF32 + 0.06, REF32 + 0.088, REF32 + 0.1], q_), resp_b=0.419)
    assert r["state"] == "settling" and r["complete"] is True
    assert r["d"] == pytest.approx([0.06, 0.028, 0.012]) and r["local_check_L"] == pytest.approx(0.002)
    assert r["projection_b"] == pytest.approx(0.06 / (REF32 - REF16) * 0.419) and r["extrapolation_L"] is not None
    assert m.w_reading(_W([REF32, REF32 + 0.06, REF32 + 0.12, REF32 + 0.15], q_))["state"] == "not settling"        # |d3| >= |d2|
    assert m.w_reading(_W([REF32, REF32 + 0.06, REF32 + 0.09, REF32 + 0.12], q_))["state"] == "not settling"        # |d4| >= |d3|
    assert m.w_reading(_W([REF32, REF32 + 0.06, REF32 + 0.10, REF32 + 0.115], q_))["state"] == "mixed"              # d2/2 < d3 < d2, d4 <= d3/2
    assert m.w_reading(_W([REF32, REF32 + 0.06, REF32 + 0.088, REF32 + 0.1], q_))["extrapolation_L"] == pytest.approx(REF32 + 0.1 + 0.012)     # first order: p8 + d4
    for bad in ("identity", "I1", "deck", "norms", "stalled", "missing", "deadline"):
        W = _W([REF32, REF32 + 0.06, REF32 + 0.088, REF32 + 0.1], q_)
        S = W["sets"]["W32"]
        if bad == "identity":
            S["recs"][0]["pond_L"] = REF32 + 2e-9
        elif bad == "I1":
            S["recs"][0]["I1"] = dict(pass_=True, exact=False)
        elif bad == "deck":
            S["recs"][2]["deck"] = dict(pass_=False)
        elif bad == "norms":
            S["recs"][3]["norms"] = dict(state="incomplete (clock)")
        elif bad == "stalled":
            S["recs"][1].update(stalled=True, complete=False)
        elif bad == "missing":
            S["recs"] = S["recs"][:3]
        else:
            S["info"]["deadline_hit"] = True
        r = m.w_reading(W)
        assert r["state"] == "incomplete" and r["why"], bad
    W = _W([REF32, REF32 + 0.06, REF32 + 0.088, REF32 + 0.1], q_)
    W["sets"]["W16"]["recs"][0]["pond_L"] = REF16 - 5e-9                                            # W16's identity enters too
    assert m.w_reading(W)["state"] == "incomplete"


# ---- U4. tol32 and the tolerance status ---------------------------------------------------------------------------------------------
def test_U4_tol32_in_three_states_and_the_tolerance_status():
    m = _m()
    s = 0.01 * H.B_
    Y = H._items("H32p", {kk: 0.0 for kk in H.KEYS})
    X = H._items("H32pp", {kk: s for kk in H.KEYS})
    g = m.tol32(X, H._acc(), dict(pass_=True), Y, H._acc(), H.KEYS)
    assert g["state"] == "pass" and g["max_over_b"] == pytest.approx(0.01)
    Xe = H._items("H32pp", {H.KEYS[0]: float(np.nextafter(H.B_ / 3.0, np.inf)), H.KEYS[1]: 0.0, H.KEYS[2]: 0.0})
    assert m.tol32(Xe, H._acc(), dict(pass_=True), Y, H._acc(), H.KEYS)["state"] == "exceeds"
    assert m.tol32(X, H._acc(), dict(pass_=False), Y, H._acc(), H.KEYS)["state"] == "incomplete"
    assert m.tol32(X, H._acc(acceptance="not accepted (A1)"), dict(pass_=True), Y, H._acc(), H.KEYS)["state"] == "incomplete"
    assert m.tol_status("pass") == "pass (x0.001 against x0.0001 at /32)" and m.tol_status("exceeds") == "exceeds"
    assert m.tol_status("incomplete") == "untested (incomplete)"


# ---- U5. the order ----------------------------------------------------------------------------------------------------------------
def test_U5_the_order_W_gates_nothing_and_E_needs_the_run_and_its_meter(tmp_path, monkeypatch):
    m = _m()
    monkeypatch.setattr(m, "power", lambda: dict(source="AC", text="Now drawing from 'AC Power'", at="t"))
    calls = []

    def launch(out, arm="H32pp", log=print):
        calls.append(arm)
        raise RuntimeError("launched")
    monkeypatch.setattr(m, "_arm_run", launch)
    out = str(tmp_path / "o")
    os.makedirs(out)
    with pytest.raises(SystemExit, match="B"):
        m.stage_run(out, log=quiet)
    with pytest.raises(SystemExit, match="B"):
        m.stage_W(out, log=quiet)
    I._jw(out, "W4b2m_B", dict(all_pass=True))
    with pytest.raises(RuntimeError, match="launched"):                                     # no W JSON: W gates nothing
        m.stage_run(out, log=quiet)
    assert calls == ["H32pp"]
    I._jw(out, "W4b2m_H32pp", dict(reached=[]))
    with pytest.raises(SystemExit, match="exists"):
        m.stage_run(out, log=quiet)
    with pytest.raises(SystemExit, match="W has not run"):
        m.stage_EW(out, log=quiet)
    o2 = str(tmp_path / "o2")
    I._jw(o2, "W4b2m_B", dict(all_pass=True))
    with pytest.raises(SystemExit, match="has not run"):
        m.stage_E(o2, log=quiet)
    I._jw(o2, "W4b2m_H32pp", dict(reached=[0.083328]))
    with pytest.raises(SystemExit, match="meter"):
        m.stage_E(o2, log=quiet)
    o3 = str(tmp_path / "o3")
    I._jw(o3, "W4b2m_B", dict(all_pass=True))
    with pytest.raises(SystemExit, match="has not run"):
        m.stage_M(o3, log=quiet)
    o4 = str(tmp_path / "o4")
    I._jw(o4, "W4b2m_B", dict(all_pass=True))
    m.stage_summary(o4, log=quiet)                                                          # written with whatever exists
    S = json.load(open(os.path.join(o4, "W4b2m_gates.json")))
    assert S["predictions"]["P1"]["hit"] is True and S["predictions"]["P5"]["hit"] is None


# ---- U6. the power gate, main and the provenance -----------------------------------------------------------------------------------
def test_U6_every_launch_refuses_battery_without_a_deviation_main_forwards_it_and_provenance_is_recorded(tmp_path, monkeypatch):
    m = _m()
    monkeypatch.setattr(m, "power", lambda: dict(source="battery", text="Now drawing from 'Battery Power'", at="t"))
    monkeypatch.setattr(m, "_arm_run", lambda out, arm="H32pp", log=print: (_ for _ in ()).throw(RuntimeError("launched")))
    with pytest.raises(SystemExit, match="AC"):
        m.stage_B(str(tmp_path / "b"), log=quiet)
    out = str(tmp_path / "o")
    I._jw(out, "W4b2m_B", dict(all_pass=True))
    with pytest.raises(SystemExit, match="AC"):
        m.stage_run(out, log=quiet)
    with pytest.raises(RuntimeError, match="launched"):
        m.stage_run(out, log=quiet, deviation="8-1")
    with pytest.raises(SystemExit, match="AC"):
        m.stage_W(out, log=quiet)
    assert not os.path.exists(os.path.join(out, "W4b2m_W.json"))
    monkeypatch.setattr(m, "_geom", lambda: (dict(shape=(2, 3, 4)), None))
    monkeypatch.setattr(m, "_w_source", lambda twin: (str(tmp_path / twin), "c0073r2a0", [dict(name="c0073r2a0")] * 80, 0.4))
    monkeypatch.setattr(m, "w_set", lambda *a, **kw: ([], dict(deadline_hit=False, error=None, wall_s=0.0)))
    m.stage_W(out, log=quiet, deviation="8-1")
    W = json.load(open(os.path.join(out, "W4b2m_W.json")))
    assert W["power"]["deviation"] == "8-1" and W["provenance"]["git_head"] and W["power_end"]
    om = str(tmp_path / "om")
    I._jw(om, "W4b2m_B", dict(all_pass=True))
    I._jw(om, "W4b2m_H32pp", dict(reached=[]))
    with pytest.raises(SystemExit, match="AC"):
        m.stage_M(om, log=quiet)
    m.stage_M(om, log=quiet, deviation="8-1")
    M = json.load(open(os.path.join(om, "W4b2m_M_H32pp.json")))
    assert M["power"]["deviation"] == "8-1" and M["not_read"]
    assert "parflow/cases/w4b2m.py" in m.RUN_PATH and "parflow/cases/w4b2k.py" in m.RUN_PATH
    seen = []
    for stage, fn in (("B", "stage_B"), ("W", "stage_W"), ("H32pp", "stage_run"), ("M", "stage_M")):
        monkeypatch.setattr(m, fn, lambda *a, deviation=None, **kw: seen.append(deviation))
        monkeypatch.setattr(sys, "argv", ["w4b2m.py", "--stage", stage, "--out", str(tmp_path / "x"), "--battery-deviation", f"d-{stage}"])
        m.main()
    assert seen == ["d-B", "d-W", "d-H32pp", "d-M"]


# ---- U7. the clause-level scoring ---------------------------------------------------------------------------------------------------
def _EW(state="settling", p=(REF32, REF32 + 0.05, REF32 + 0.075, REF32 + 0.0875), q_=(REF16, REF32 + 0.003, 0.5, 0.52), complete=True, identity=True):
    return dict(reading=dict(state=state, complete=complete, identity=identity, p=list(p), q=list(q_), d=[p[1] - p[0], p[2] - p[1], p[3] - p[2]],
                             local_check_L=abs(q_[1] - REF32)), package=dict(lines=dict(W=state)))


def _facts(**o):
    f = dict(reached_t_b=True, acceptance="accepted", flagged=[], rung2=[], M40=True, M43=True, M43_chunks=80, D=True, valid=True, native_failures=0,
             steps=2723, nni=7000, dump_retries=["c0076r3a0d1"], R_L=-0.002, beyond_equal=True, n_beyond=35, obs_complete=True,
             events=dict(status="read", complete=True, all_ok=True, n_bad=0))
    f.update(o)
    return f


def _E(**o):
    E = dict(facts=_facts(), tol32=dict(state="pass", max_over_b=0.01), status="pass (x0.001 against x0.0001 at /32)")
    E.update(o)
    return E


def test_U7_each_prediction_is_scored_by_its_clauses():
    m = _m()
    B = dict(all_pass=True)
    P = m.score_predictions(B, _EW(), _E())
    assert all(P[x]["hit"] is True for x in m.ORDER), {x: P[x]["hit"] for x in m.ORDER}
    assert m.ORDER == ["P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8", "P9", "P10"]
    assert m.score_predictions(B, _EW(identity=False), _E())["P2"]["hit"] is False
    assert m.score_predictions(B, _EW(q_=(REF16, REF32 + 0.02, 0.5, 0.52)), _E())["P3"]["hit"] is False
    assert m.score_predictions(B, _EW(state="not settling"), _E())["P4"]["hit"] is False
    assert m.score_predictions(B, _EW(p=(REF32, REF32 + 0.09, REF32 + 0.1, REF32 + 0.105)), _E())["P4"]["hit"] is False     # d2 > 0.08
    assert m.score_predictions(B, _EW(state="incomplete", complete=False), _E())["P4"]["hit"] is None                  # the state unread
    assert m.score_predictions(B, _EW(), _E(facts=_facts(native_failures=2, acceptance="not accepted (A1)")))["P5"]["hit"] is False
    assert m.score_predictions(B, _EW(), _E(facts=_facts(reached_t_b=False, steps=None, nni=None, acceptance="incomplete (run)")))["P6"]["hit"] is None
    assert m.score_predictions(B, _EW(), _E(facts=_facts(steps=2724)))["P6"]["hit"] is False
    assert m.score_predictions(B, _EW(), _E(facts=_facts(nni=9001)))["P7"]["hit"] is False
    assert m.score_predictions(B, _EW(), _E(tol32=dict(state="pass", max_over_b=0.03)))["P8"]["hit"] is False
    assert m.score_predictions(B, _EW(), _E(tol32=dict(state="incomplete", max_over_b=None)))["P8"]["hit"] is None
    assert m.score_predictions(B, _EW(), _E(facts=_facts(R_L=-0.004)))["P9"]["hit"] is False
    assert m.score_predictions(B, _EW(), _E(facts=_facts(valid=False)))["P9"]["hit"] is None
    assert m.score_predictions(B, _EW(), _E(facts=_facts(beyond_equal=False)))["P10"]["hit"] is False
    assert m.score_predictions(B, _EW(), _E(facts=_facts(events=dict(status="read", complete=True, all_ok=False, n_bad=1))))["P10"]["hit"] is False
    Pn = m.score_predictions(B, None, None)
    assert Pn["P1"]["hit"] is True and all(Pn[x]["hit"] is None for x in m.ORDER[1:])


# ---- U8. W's deadline and the process-group kill ----------------------------------------------------------------------------------
def test_U8_Ws_deadline_and_the_process_group_kill(tmp_path, monkeypatch):
    m = _m()
    import w4b2k as k
    import w4b2q as q
    monkeypatch.setattr(q, "stage_replay", lambda src, name, d, tm, sd: os.makedirs(d) or dict(name=name, changed={}, staged=[], db={}))
    limits = []

    def run(d, name, limit_s):
        limits.append(limit_s)
        cap = limit_s < k.CHILD_CAP_S
        return dict(rc=(-9 if cap else 0), capped=cap, wall_s=limit_s, complete=not cap)
    monkeypatch.setattr(k, "run_replay_bounded", run)
    monkeypatch.setattr(m, "_w_meter", lambda *a, **kw: dict(stalled=False, pond_L=0.4, norms=dict(state="pass")))
    ticks = iter([0.0, 1.0, 590.0])                                                        # before launch, after meter, before launch
    recs, info = m.w_set(str(tmp_path / "a"), "W32", str(tmp_path / "src"), "c0073r2a0", [], (1, 2, 4, 8), None, None, deadline=600.0,
                         clock=lambda: next(ticks), log=quiet)
    assert limits == [600.0, 10.0] and info["deadline_hit"] is True and [x["s"] for x in recs] == [1, 2] and recs[1]["why"] == "deadline"
    limits.clear()
    recs, info = m.w_set(str(tmp_path / "b"), "W32", str(tmp_path / "src"), "c0073r2a0", [], (1, 2), None, None, deadline=600.0,
                         clock=lambda: 700.0, log=quiet)
    assert limits == [] and recs == [] and info["deadline_hit"] is True
    ticks = iter([0.0, 650.0])
    recs, info = m.w_set(str(tmp_path / "c"), "W32", str(tmp_path / "src"), "c0073r2a0", [], (1, 2), None, None, deadline=600.0,
                         clock=lambda: next(ticks), log=quiet)
    assert limits == [600.0] and len(recs) == 1 and info["deadline_hit"] is True and recs[0]["over_deadline_s"] == 50.0
    assert m.W_DEADLINE_S == 600.0
    # the launcher W uses kills the child's whole process group
    pidf = tmp_path / "gc.pid"
    script = tmp_path / "child.py"
    script.write_text(textwrap.dedent(f"""
        import subprocess, time
        p = subprocess.Popen(["sleep", "60"])
        open({str(pidf)!r}, "w").write(str(p.pid))
        time.sleep(60)
    """))
    rr = k.run_child([sys.executable, str(script)], str(tmp_path), dict(os.environ), 1.5, str(tmp_path / "out.txt"))
    assert rr["capped"] is True and K._gone(int(pidf.read_text()))


# ---- U9. the tolerance status needs V on both members, through stage E ------------------------------------------------------------
def test_U9_the_tolerance_status_needs_V_on_both_members_through_stage_E(tmp_path, monkeypatch):
    m = _m()
    import w4b2h as h
    import w4b2i as i
    import w4b2k as k
    Y = H._items("H32p", {kk: 0.0 for kk in H.KEYS})
    X = H._items("H32pp", {kk: 0.01 * H.B_ for kk in H.KEYS})
    monkeypatch.setattr(h, "_archived", lambda: dict(keys=H.KEYS))
    monkeypatch.setattr(h, "_readers", lambda: dict(base=None, clo=None, taus=None, Cn=None, t62=None, Eq=None, loc3=None, m3={}, thr=None))
    monkeypatch.setattr(h, "_run_part", lambda *a: dict(items=X, acc=H._acc(), line="accepted", m43=dict(pass_=True, chunks=80), event_status={}))
    monkeypatch.setattr(h, "_part_rec", lambda P: {})
    monkeypatch.setattr(h, "OUT", str(tmp_path / "h"))
    monkeypatch.setattr(m, "deck_gate_dir_H", lambda wd, tw: dict(pass_=True))
    monkeypatch.setattr(i, "m40_check", lambda mm, e: dict(pass_=True))
    n = [0]

    def run(v_x, review=None, landed=True):
        n[0] += 1
        src, out = str(tmp_path / f"k{n[0]}"), str(tmp_path / f"o{n[0]}")
        twin = dict(items=Y, acc=H._acc())
        if landed is not None:
            twin["V"] = dict(valid=landed, why=[])
        I._jw(src, "W4b2k_E", dict(runs=dict(H32p=twin, H16p=dict(items=Y)), comparisons=dict(host=dict(exceed=[], rows=[]), tol16=dict(rows=[]))))
        if review is not None:
            I._jw(src, "W4b2k_review", dict(runs=dict(H32p=dict(valid=review, why=[]))))
        monkeypatch.setattr(m, "SRC_K", src)
        monkeypatch.setattr(k, "coupled_valid", lambda D, X_, M: (v_x, [] if v_x else ["chunk 0: the norm gate fails"]))
        I._jw(out, "W4b2m_H32pp", dict(reached=[0.083328]))
        I._jw(out, "W4b2m_M_H32pp", dict(not_read="synthetic"))
        m.stage_E(out, log=quiet)
        return json.load(open(os.path.join(out, "W4b2m_E.json")))
    E = run(True, review=True)
    assert E["tol32"]["state"] == "pass" and E["tol_gate"]["state"] == "pass" and E["status"] == "pass (x0.001 against x0.0001 at /32)"
    E = run(False, review=True)                                                    # H32'''s V fails: the screen's numbers stand, the status does not
    assert E["tol32"]["state"] == "pass" and E["tol_gate"]["state"] == "incomplete" and E["status"] == "untested (incomplete)"
    assert any("H32pp" in x for x in E["tol_gate"]["why"]) and "incomplete" in E["package"]["lines"]["tol32"]
    E = run(True, review=False, landed=True)                                       # W4b-2k's corrected re-reading governs the landed one
    assert E["tol_gate"]["state"] == "incomplete" and E["status"] == "untested (incomplete)" and any("H32p" in x for x in E["tol_gate"]["why"])
    E = run(True, review=None, landed=None)                                        # the twin's V not read
    assert E["tol_gate"]["state"] == "incomplete" and E["status"] == "untested (incomplete)"
    E = run(True, review=None, landed=True)
    assert E["tol_gate"]["state"] == "pass" and E["status"] == "pass (x0.001 against x0.0001 at /32)"
    assert m.tol_gate(dict(state="exceeds"), True, True)["state"] == "exceeds" and m.tol_gate(None, True, True)["state"] == "incomplete"


# ---- U10. the settling rule's boundaries ---------------------------------------------------------------------------------------------
def test_U10_the_settling_rule_at_its_boundaries():
    m = _m()
    assert m.w_state([1.0, 0.5, 0.25]) == "settling"                                              # exactly half reads settling (<=)
    assert m.w_state([1.0, 0.5, float(np.nextafter(0.25, np.inf))]) == "mixed"                      # one float above half
    assert m.w_state([1.0, float(np.nextafter(0.5, np.inf)), 0.25]) == "mixed"
    assert m.w_state([1.0, 1.0, 0.5]) == "not settling"                                           # exactly equal reads not settling (>=)
    assert m.w_state([1.0, 0.5, 0.5]) == "not settling"
    assert m.w_state([-1.0, 0.5, -0.25]) == "settling"                                            # magnitudes
    assert m.w_state([0.0, 0.0, 0.0]) == "settling"                                               # both rows hold; settling is read first
    assert "zero" in (m.w_state.__doc__ or "")


# ---- U11. W's evidence once each, named, M-I1 whole; the first-order extrapolation ------------------------------------------------------
def test_U11_W_needs_each_replay_once_named_and_its_whole_identity():
    m = _m()
    q_ = [REF16, REF32 + 0.002, 0.49, 0.52]
    p = [REF32, REF32 + 0.06, REF32 + 0.088, REF32 + 0.1]
    assert m.w_reading(_W(p, q_))["state"] == "settling"
    for bad in ("duplicate", "I1 pass", "I1 missing", "name", "set name"):
        W = _W(p, q_)
        S = W["sets"]["W32"]
        if bad == "duplicate":
            S["recs"].append(_wrec(2, REF32 + 0.07))
        elif bad == "I1 pass":
            S["recs"][0]["I1"] = dict(pass_=False, exact=True)                                 # exact pressure, a failed flux or step identity
        elif bad == "I1 missing":
            S["recs"][0]["I1"] = None
        elif bad == "name":
            S["recs"][1]["name"] = "c0072r2a0"
        else:
            S.pop("name")
        r = m.w_reading(W)
        assert r["state"] == "incomplete" and r["complete"] is False and r["why"], bad
    r = m.w_reading(_W(p, q_), resp_b=0.419)
    assert r["extrapolation_L"] == pytest.approx(p[3] + (p[3] - p[2])) and "first-order" in r["note"]
    assert m.w_reading(_W([REF32, REF32 + 0.06, REF32 + 0.10, REF32 + 0.115], q_))["extrapolation_L"] is None    # only when settling


# ---- U12. the W meter's pond sum and its missing end state -------------------------------------------------------------------------
def test_U12_the_W_meter_sums_the_rows_pond_and_reads_a_missing_end_state_as_no_pond(monkeypatch):
    m = _m()
    import w4b2k as k
    got, end = {}, {}

    def meter(d, name, g, reg, src, rows, k_, gates, booked):
        got.update(k_=k_, gates=gates, booked=booked)
        return dict(end=end.get("e"), rows=[1]), None
    monkeypatch.setattr(k, "_meter_chunk", meter)
    end["e"] = dict(R_pond=[1e-4, 2e-4, 0.0], pond=3e-4)
    f = m._w_meter("/d", "c0073r2a0", None, None, "/src", [], 1)
    assert f["pond_L"] == pytest.approx(0.3) and f["pond_domain_L"] == pytest.approx(0.3) and "rows" not in f
    assert got == dict(k_=73, gates=True, booked=False)
    m._w_meter("/d", "c0073r2a0", None, None, "/src", [], 2)
    assert got["gates"] is False
    for bad in (None, {}, dict(R_pond=[]), dict(R_pond=[1e-4, float("nan")]), dict(R_pond=None)):
        end["e"] = bad
        assert m._w_meter("/d", "c0073r2a0", None, None, "/src", [], 1)["pond_L"] is None, bad


# ---- U13. the scoring contracts ------------------------------------------------------------------------------------------------------
def test_U13_the_scoring_reads_the_registered_literal_the_count_of_35_and_leaves_missing_facts_unread():
    m = _m()
    B = dict(all_pass=True)
    EW = _EW()
    EW["reading"].update(q=[REF16, 0.4369 + 0.0109, 0.5, 0.52], local_check_L=0.0001)       # within 0.0108 of a p1, not of the registered 0.436900
    assert m.score_predictions(B, EW, _E())["P3"]["hit"] is False
    EW["reading"].update(q=[REF16, 0.4369 + 0.0107, 0.5, 0.52], local_check_L=0.05)
    assert m.score_predictions(B, EW, _E())["P3"]["hit"] is True
    EW["reading"].update(q=None)
    assert m.score_predictions(B, EW, _E())["P3"]["hit"] is None
    assert m.score_predictions(B, _EW(), _E(facts=_facts(n_beyond=34)))["P10"]["hit"] is False      # the same keys, but not 35
    for key, p in (("D", "P5"), ("acceptance", "P5"), ("native_failures", "P5"), ("M43_chunks", "P5"), ("flagged", "P5"),
                   ("steps", "P6"), ("dump_retries", "P6"), ("nni", "P7"), ("beyond_equal", "P10"), ("n_beyond", "P10")):
        f = _facts()
        f.pop(key)
        P = m.score_predictions(B, _EW(), _E(facts=f))
        assert P[p]["hit"] is None, (key, P[p])


# ---- U14. the review diagnostics (post hoc, gating nothing) -----------------------------------------------------------------------
def test_U14_the_review_diagnostics():
    m = _m()
    p = [0.4369, 0.4529, 0.4661, 0.4754]
    q_ = [0.3289, 0.3996, 0.4408, 0.4627]
    L = m.ladder_diag(dict(p=p, q=q_, d=[p[1] - p[0], p[2] - p[1], p[3] - p[2]]), 0.4187)
    assert L["equal_cap_gaps_L"] == pytest.approx([p[0] - q_[1], p[1] - q_[2], p[2] - q_[3]])
    assert L["projection_W16_b"] == pytest.approx((q_[2] - q_[1]) / (p[0] - q_[0]) * 0.4187)
    assert L["apparent_orders"] == pytest.approx([np.log2((p[1] - p[0]) / (p[2] - p[1])), np.log2((p[2] - p[1]) / (p[3] - p[2]))])
    assert L["left_fraction"] == pytest.approx((p[0] - q_[1]) / (p[0] - q_[0]))
    assert m.ladder_diag(dict(p=p, q=[None] * 4, d=[None] * 3), 0.4187)["projection_W16_b"] is None
    rec = dict(end=dict(storage=4.5), totals=dict(dS=0.005, dSs=2e-6, src=-0.006))
    assert m.start_storage_L(rec) == pytest.approx((4.5 - 0.005 - 2e-6) / 1e-3) and m.start_storage_L(dict(end={}, totals={})) is None
    a = np.zeros((2, 2, 2))
    b = a.copy()
    b[0, 1, 1], b[1, 0, 0] = 0.18, -0.02
    assert m.field_diff(a, b) == dict(n_differ=2, max_abs=pytest.approx(0.18), n_cells=8)
    S = m.startup([("2.2e-05", "2.2e-05"), ("5.1e-05", "2.9e-05"), ("8.8e-05", "3.7e-05"), ("0.000137", "4.9e-05")], {"TimeStep.InitialStep": "1.7e-05"})
    assert S["seed_d"] == pytest.approx(1.7e-05) and S["first_steps_d"] == pytest.approx([2.2e-05, 2.9e-05, 3.7e-05])
    assert S["first_steps_s"] == pytest.approx([2.2e-05 * 86400, 2.9e-05 * 86400, 3.7e-05 * 86400])
