"""W4b-2z (prereg docs/plans/2026-11-09-W4b-2z-joint-confirmation-prereg.md, amended §9): K'' and K'''s call against H32''s frozen
baseline (U1, §9-2); the deck gates on every deck of both runs (U2, §9-7); the clock in four parts, with the chain rebuilt from stage A
(U3, §9-3, §9-4); the comparisons gated by V on both members, through stage E (U4, §9-5); the decision rows and their qualifiers (U5, §9-9);
the order and fresh directories (U6, §9-12); the power gate, `main` and the manifest binding (U7, §9-10); the rain-off follow-through
(U8, §9-6); the clause-level scoring (U9, §9-8); the meter deadline, the stop records and the process-group kill (U10, §9-12).

Synthetic inputs, fake children and synthetic stage records, plus read-only integration tests on the landed archives (H32', stage A).
No ParFlow. Written before the code: a test of new behavior fails before it; none documents imported behavior alone."""
import copy
import json
import math
import os
import sys
import textwrap

import numpy as np
import pytest

import test_w4b2h as H
import test_w4b2i as I
import test_w4b2k as K
from test_w4b_extensions import _ladder                                  # noqa: E402

quiet = lambda *a, **k: None
TOLK = "Solver.Nonlinear.ResidualTol"
IS, MS, MN = "TimeStep.InitialStep", "TimeStep.MaxStep", "TimeStep.MinStep"
H32P_CALL_SHA = "966ca00bbb80ee1fd09809bf16f98f1beb31accb5754266bdfb029beeb85e544"   # §9-2: H32''s call, frozen at the test commit
SRC_K = os.path.expanduser("~/parflow-runs/w4b2k")
SRC_Y = os.path.expanduser("~/parflow-runs/w4b2y")
ARCH = os.path.isdir(os.path.join(SRC_K, "H32p")) and os.path.exists(os.path.join(SRC_Y, "W4b2y_A.json"))
DT = 0.003472
CHUNK0_STEPS = [5.4e-05] * 64 + [1.6e-05]                                 # §9-11: stage A's chunk 0 at /64, as literals
HALVED_STEPS = [2.7e-05, 3.51e-05, 4.563e-05] + [5.4e-05] * 62 + [1.627e-05]  # seed = cap, the first solve fails: by hand


def _z():
    _ladder()
    import w4b2z
    return w4b2z


def _ph():
    _ladder()
    from pids_network.sidecar import parflow_host as ph
    return ph


def _rec(chunk=0, steps=CHUNK0_STEPS, seed=5.4e-05, cap=5.4e-05, name=None, dt=DT, blocks=None, **o):
    ph = _ph()
    r = dict(chunk=chunk, row_chunk=chunk, name=name or f"c{chunk:04d}a0", dt=dt, rung=0, m=0, r=0, seed=seed, seed_str=repr(seed),
             cap_str=repr(cap), min_str=repr(ph.rnd(seed * 1e-3)), steps=list(steps), last=steps[-1], complete=True,
             blocks=(["success"] * len(steps) if blocks is None else list(blocks)), unread=None)
    r.update(o)
    return r


# ---- U1. the call, the allowlist and the frozen baseline (§9-2) ------------------------------------------------------------------------
@pytest.mark.skipif(not ARCH, reason="the landed archives are not on this machine")
def test_U1_Kp_and_Kpp_calls_are_H32ps_apart_from_the_allowlist_checked_on_run_coupled(tmp_path, monkeypatch):
    z = _z()
    import w4b2j as j
    import w4b2k as k
    import w4b_ladder as w
    orig = (j._arm_record, j.PREREG, dict(j.CHANGE), w.run_coupled)
    calls = {a: z.capture_call(a) for a in ("H32p", "Kp", "Kpp")}
    assert (j._arm_record, j.PREREG, dict(j.CHANGE), w.run_coupled) == orig                 # globals restored
    assert z.call_sha(calls["H32p"]) == H32P_CALL_SHA == z.H32P_CALL_SHA
    assert z.call_diff(calls["H32p"], calls["Kp"]) == sorted(["args.3", "kw.wall_cap_s", "kw.submodel_dt_frac", "kw.host_max_step_frac",
                                                              "kw.network_substeps", "kw.log_header.prereg", "kw.log_header.arm",
                                                              "kw.log_header.change"])
    kw = calls["Kp"]["kw"]
    assert (kw["submodel_dt_frac"], kw["host_max_step_frac"], kw["network_substeps"], kw["host_tol_factor"], kw["wall_cap_s"]) == \
        (1.0 / 256, 1.0 / 64, 80, 0.001, 240 * 60.0)
    assert calls["Kp"]["args"][3] == "Kp" and kw["log_header"]["prereg"] == z.PREREG
    assert z.call_diff(calls["Kp"], calls["Kpp"]) == sorted(["args.3", "kw.host_tol_factor", "kw.log_header.arm", "kw.log_header.change"])
    assert calls["Kpp"]["kw"]["host_tol_factor"] == 0.0001
    recs = dict(H32p=k._arm_record("H32p"), Kp=z._arm_record("Kp"), Kpp=z._arm_record("Kpp"))
    arch = json.load(open(os.path.join(SRC_K, "W4b2k_H32p.json")))
    assert z.record_vs_archive(recs["H32p"], arch)["pass_"]
    for arm in ("Kp", "Kpp"):
        g = z.call_gate(arm, calls, recs, arch)
        assert g["pass_"], g["why"]
    assert recs["Kp"]["cap_min"] == 240 and recs["H32p"]["cap_min"] == 180
    assert sorted(z.record_diff(recs["Kp"], recs["Kpp"])) == ["arm", "change", "host_tol_factor", "tag"]
    # a forbidden change, each alone, is refused (the feedback, schedule, contact, recording, checkpoints, K''s tolerance)
    for path, val in (("feedback.max_iter", 9), ("schedule.3", 0.001736), ("contact_override", "off"), ("substep_record", False),
                      ("network_record", False), ("archive_iterates", False), ("final_checkpoint", False), ("checkpoints", False),
                      ("host_tol_factor", 0.0001)):
        c2 = copy.deepcopy(calls)
        node, keys = c2["Kp"]["kw"], path.split(".")
        for kk in keys[:-1]:
            node = node[kk]
        last = keys[-1]
        node[int(last) if isinstance(node, list) else last] = val
        g = z.call_gate("Kp", c2, recs, arch)
        assert not g["pass_"] and any(path.split(".")[0] in x for x in g["why"]), (path, g["why"])
    c3 = copy.deepcopy(calls)
    c3["H32p"]["kw"]["feedback"]["max_iter"] = 9                                           # both sides moved: the frozen sha refuses
    c3["Kp"]["kw"]["feedback"]["max_iter"] = 9
    assert not z.call_gate("Kp", c3, recs, arch)["pass_"]
    a2 = dict(arch, network_substeps=80)                                                   # the archived record governs H32''s
    assert not z.record_vs_archive(recs["H32p"], a2)["pass_"] and not z.call_gate("Kp", calls, recs, a2)["pass_"]
    r2 = copy.deepcopy(recs)
    r2["Kp"]["schedule"] = list(r2["Kp"]["schedule"])[:-1]
    assert not z.call_gate("Kp", calls, r2, arch)["pass_"]
    # the refusal comes before any directory or launch
    out = str(tmp_path / "o")
    I._jw(out, "W4b2z_B2", dict(all_pass=True))
    monkeypatch.setattr(z, "power", lambda: dict(source="AC", text="Now drawing from 'AC Power'", at="t"))
    monkeypatch.setattr(z, "_require_manifest", lambda out_, stage: dict(pass_=True))
    monkeypatch.setattr(z, "_call_gate_now", lambda arm: dict(pass_=False, why=["kw.feedback differs"]))
    launched, guard_fn = [], z._guarded_arm_run
    monkeypatch.setattr(z, "_guarded_arm_run", lambda *a, **kw_: launched.append(a))
    with pytest.raises(SystemExit, match="refuses"):
        z.stage_run(out, "Kp", log=quiet)
    assert not launched and not os.path.exists(os.path.join(out, "Kp"))
    # the guard on the real call raises past _arm_run's own handlers (they catch RuntimeError and SystemExit)
    assert not issubclass(z.CallRefused, (RuntimeError, SystemExit))
    seen = []
    monkeypatch.setattr(w, "run_coupled", lambda *a, **kw_: seen.append(1) or {})
    bad = copy.deepcopy(calls["Kp"])
    bad["kw"]["network_substeps"] = 40
    with pytest.raises(z.CallRefused):
        guard_fn(str(tmp_path / "g"), "Kp", bad, quiet)
    assert not seen


# ---- U2. the deck gates on every deck of both runs (§3.1, §9-7) -----------------------------------------------------------------------
def _decks(ph, carry1=1.6e-05, tol=1e-09, tol2=1e-08):
    cap = ph.rnd(DT / 64)
    def deck(seed, rung=0, t=None):
        return {IS: repr(seed), MS: repr(cap), MN: repr(ph.rnd(seed * 1e-3)), TOLK: repr(t if t is not None else (tol2 if rung == 2 else tol)),
                "TimingInfo.StopTime": repr(DT)}
    s0 = ph.rnd(min(DT / 5.0, cap))
    s1 = ph.rnd(min(carry1, cap))
    return {"c0000a0": deck(s0), "c0001a0": deck(s1), "c0001r1a0": deck(s1), "c0001r1a1": deck(ph.rnd(s1 / 4.0), rung=1),
            "c0001r1a2": deck(s1, rung=2), "c0001r1a2d1": deck(max(ph.rnd(s1 * 0.8), ph.BASE), rung=2), "c0001r1a3": deck(s1, rung=3)}


def test_U2_the_deck_gates_check_cap_seed_MinStep_and_tolerance_on_every_deck_of_both_runs():
    z = _z()
    ph = _ph()
    import w4b2k as k
    assert [k.expected_tol(r, 0.001) for r in range(4)] == pytest.approx([1e-09, 1e-09, 1e-08, 1e-09], rel=1e-12)
    assert [k.expected_tol(r, 0.0001) for r in range(4)] == pytest.approx([1e-10, 1e-10, 1e-09, 1e-10], rel=1e-12)
    dts, carries = [DT, DT], [DT / 5.0, 1.6e-05]
    ref = {IS: "0.000108", MS: "0.000108", MN: "1e-06", TOLK: "1e-09", "TimingInfo.StopTime": repr(DT)}
    D = _decks(ph)
    rk = {0: set(ref), 1: set(ref)}                                                          # §8-2: the reference's same-chunk key sets
    assert D["c0000a0"][IS] == D["c0000a0"][MS] == "5.4e-05" and D["c0000a0"][MN] == "1e-06"
    g = z.deck_gate("Kp", D["c0000a0"], ref, D, carries, dts, ref_keys=rk)
    assert g["pass_"], g["why"]
    assert g["differ"] == [IS, MS] and g["n_decks"] == 7
    for name, key, val in (("c0001a0", MS, "0.000108"), ("c0001r1a0", IS, "5.4e-05"), ("c0001a0", MN, "2e-06"), ("c0001r1a2", TOLK, "1e-09"),
                           ("c0001r1a1", IS, "1.6e-05"), ("c0001r1a2d1", IS, "1.6e-05"), ("c0001r1a3", TOLK, "1e-08")):
        D2 = copy.deepcopy(D)
        D2[name][key] = val
        g = z.deck_gate("Kp", D2["c0000a0"], ref, D2, carries, dts, ref_keys=rk)
        assert not g["pass_"] and any(b["name"] == name for b in g["bad"]), (name, key, g)
    D2 = dict(copy.deepcopy(D), c01a0=dict(D["c0000a0"]))                                   # a malformed name
    assert not z.deck_gate("Kp", D2["c0000a0"], ref, D2, carries, dts, ref_keys=rk)["pass_"]
    D2 = copy.deepcopy(D)
    D2["c0001a0"]["Extra.Key"] = "1"                                                          # a key set that differs
    assert not z.deck_gate("Kp", D2["c0000a0"], ref, D2, carries, dts, ref_keys=rk)["pass_"]
    D2 = dict(copy.deepcopy(D), c0002a0=dict(D["c0001a0"]))                                  # a deck with no booked carry
    assert not z.deck_gate("Kp", D2["c0000a0"], ref, D2, carries, dts, ref_keys={**rk, 2: set(ref)})["pass_"]
    ref2 = dict(ref, **{"TimingInfo.StopTime": "0.001"})                                     # the first decks differ in another key
    assert not z.deck_gate("Kp", D["c0000a0"], ref2, D, carries, dts, ref_keys=rk)["pass_"]
    # K'': its first deck against K''s differs only in ResidualTol; rung 2 at 1e-09
    DK = _decks(ph, tol=1e-10, tol2=1e-09)
    g = z.deck_gate("Kpp", DK["c0000a0"], D["c0000a0"], DK, carries, dts, ref_keys=rk)
    assert g["pass_"] and g["differ"] == [TOLK], g["why"]
    DK2 = copy.deepcopy(DK)
    DK2["c0001a0"][TOLK] = "1e-09"
    assert not z.deck_gate("Kpp", DK2["c0000a0"], D["c0000a0"], DK2, carries, dts, ref_keys=rk)["pass_"]
    DK3 = copy.deepcopy(DK)
    DK3["c0001a0"][MS] = "0.000108"
    assert not z.deck_gate("Kpp", DK3["c0000a0"], D["c0000a0"], DK3, carries, dts, ref_keys=rk)["pass_"]
    assert z.carries([_rec(0)], [DT, DT]) == [DT / 5.0, 1.6e-05]
    assert z.carries([_rec(0, unread="log")], [DT, DT]) == [DT / 5.0, None]


# ---- U3. the clock: the chain rebuilt, the per-chunk arithmetic, the failures, the states (§9-3, §9-4) -------------------------------
def test_U3_the_chain_is_rebuilt_from_stage_A_and_compared_chunk_by_chunk():
    z = _z()
    import w4b2y as y
    dts = [DT, DT, DT]
    ch = y.chain(dts, 64, "R0")
    c0 = ch["chunks"][0]
    assert (c0["seed"], c0["cap"], c0["n"], c0["first"], c0["last"], c0["last_full"]) == (5.4e-05, 5.4e-05, 65, 5.4e-05, 1.6e-05, 5.4e-05)
    assert c0["steps"] == pytest.approx(CHUNK0_STEPS, rel=1e-6)
    A = json.loads(json.dumps(dict(durations=dts, chains={"R0 /64": y._strip(ch)},
                                   summaries={"R0 /64": dict(y.chain_summary(ch), seeds={str(kk): v for kk, v in y.chain_summary(ch)["seeds"].items()})})))
    cp = z.chain_prediction(A)
    assert cp["ok"] and "steps" in cp["chain"]["chunks"][0]
    A2 = copy.deepcopy(A)
    A2["chains"]["R0 /64"]["chunks"][1]["seed"] = 1.7e-05
    assert not z.chain_prediction(A2)["ok"]
    A3 = copy.deepcopy(A)
    A3["summaries"]["R0 /64"]["booked"] += 1
    assert not z.chain_prediction(A3)["ok"]
    assert not z.chain_prediction(dict(durations=dts))["ok"]
    with pytest.raises(KeyError):                                                            # the compact chain alone cannot be read
        y.gate_A1(A["chains"]["R0 /64"], [_rec(0)])
    model = dict(chunks=[c0])
    a = z.chain_part(model, [_rec(0)], [DT], n=1)
    assert a["state"] == "agrees", a
    assert z.chain_part(model, [_rec(0, steps=CHUNK0_STEPS[:-1] + [1.5e-05, 1e-06])], [DT], n=1)["state"] == "departs at chunk 0"
    assert z.chain_part(model, [_rec(0, steps=CHUNK0_STEPS[:-1] + [float("nan")])], [DT], n=1)["state"] == "unread"
    assert z.chain_part(model, [_rec(0, unread="no log")], [DT], n=1)["state"] == "unread"
    assert z.chain_part(model, [_rec(0, row_chunk=5)], [DT], n=1)["state"] == "unread"                      # a chunk identity that differs
    assert z.chain_part(model, [_rec(0, complete=False)], [DT], n=1)["state"] == "unread"
    assert z.chain_part(model, [], [DT], n=1)["state"] == "unread"                                         # missing
    m2 = dict(chunks=[c0, ch["chunks"][1]])
    assert z.chain_part(m2, [_rec(0), _rec(0)], [DT, DT], n=2)["state"] == "unread"                        # duplicate and reordered
    assert z.chain_part(model, [_rec(0, dt=0.003473)], [DT], n=1)["state"] == "departs at chunk 0"          # a chunk length
    assert z.chain_part(dict(chunks=[A["chains"]["R0 /64"]["chunks"][0]]), [_rec(0)], [DT], n=1)["state"] == "unread"   # compact model


def test_U3_the_per_chunk_arithmetic_with_failures_clipping_and_carries():
    z = _z()
    b = z.arith_part([_rec(0)], frac=64, n=1)
    assert b["state"] == "holds", b
    assert b["per_chunk"][0]["clipped"] is True and b["per_chunk"][0]["fails"] == []           # a clipped terminal step, no failure
    assert b["per_chunk"][0]["last_full"] == 5.4e-05 and b["per_chunk"][0]["terminal"] == 1.6e-05
    halved = _rec(0, steps=HALVED_STEPS, blocks=["failure"] + ["success"] * 66)
    b = z.arith_part([halved], frac=64, n=1)
    assert b["state"] == "holds" and b["per_chunk"][0]["fails"] == [0], b
    assert z.arith_part([_rec(0, steps=HALVED_STEPS)], frac=64, n=1)["state"] == "mismatch at chunk 0, needs diagnosis"
    assert z.arith_part([_rec(0, blocks=["bad"] + ["success"] * 64)], frac=64, n=1)["state"] == "unread"
    # the carry: chunk 1 starts from chunk 0's printed last step (1.6e-05), not from a rejected evaluation
    ok1 = z.arith_part([_rec(0), _rec(1, seed=5.4e-05)], frac=64, n=2)
    assert ok1["state"] == "mismatch at chunk 1, needs diagnosis" and ok1["per_chunk"][1]["seed_expected"] == 1.6e-05
    mixed = z.arith_part([_rec(0, unread="log"), _rec(1, seed=5.4e-05)], frac=64, n=2)
    assert mixed["state"] == "unread" and mixed["per_chunk"][1]["state"] == "unread"
    mixed = z.arith_part([_rec(0, seed=4e-05), _rec(1, unread="log")], frac=64, n=2)            # a readable mismatch, a later unread
    assert mixed["state"] == "mismatch at chunk 0, needs diagnosis"


def test_U3_the_four_parts_the_departure_labels_and_the_discarded_failures():
    z = _z()
    import w4b2y as y
    ch = y.chain([DT, DT], 64, "R0")
    c1 = ch["chunks"][1]
    r1 = _rec(1, steps=c1["steps"], seed=c1["seed"])
    ev = [dict(name="c0000a0", k=0, r=0, a=0, m=0, booked=True, n_fail=0, n_bad=0),
          dict(name="c0001a0", k=1, r=0, a=0, m=0, booked=False, n_fail=2, n_bad=0),
          dict(name="c0001r1a0", k=1, r=1, a=0, m=0, booked=True, n_fail=0, n_bad=0)]
    R = z.clock_reading(ch, [_rec(0), dict(r1, name="c0001r1a0", r=1)], [DT, DT], ev, "not accepted (A1)", frac=64, n=2)
    assert R["a"]["state"] == "agrees" and R["b"]["state"] == "holds" and R["state"] == "as predicted"
    assert R["c"]["discarded"]["n_fail"] == 2 and R["c"]["booked"]["n_fail"] == 0 and R["c"]["discarded"]["chunks"] == [1]
    assert R["d"] == "not accepted (A1)"                                                        # the clock reading waives no acceptance
    # a realized departure with the arithmetic holding: chunk 1 booked after a failed solve
    from_fail = y.clock(c1["seed"], c1["cap"], DT, min_step=1e-06, dump=DT, fails=[0])
    pr = lambda v: float("%e" % v)
    r1f = _rec(1, steps=[pr(v) for v in from_fail["dt"]], seed=c1["seed"], blocks=["failure"] + ["success"] * len(from_fail["dt"]))
    R = z.clock_reading(ch, [_rec(0), r1f], [DT, DT], ev[:1], "not accepted (A1)", frac=64, n=2)
    assert R["a"]["state"] == "departs at chunk 1" and R["b"]["state"] == "holds"
    assert R["label"] == "a realized host-step sequence departure at chunk 1" and R["state"] != "as predicted"
    ant = R["antecedents"]
    assert ant["failed_solves_at_n"] == 1 and ant["chunk_length_differs"] is False and ant["carry_changed"] is False
    # a changed coupling schedule
    r1d = _rec(1, steps=c1["steps"], seed=c1["seed"], dt=0.003471)
    R = z.clock_reading(ch, [_rec(0), r1d], [DT, DT], ev[:1], "not accepted (A1)", frac=64, n=2)
    assert R["label"].startswith("a changed coupling schedule at chunk 1")
    # an arithmetic mismatch is not proof that the model is wrong
    R = z.clock_reading(ch, [_rec(0), _rec(1, steps=c1["steps"], seed=5.4e-05)], [DT, DT], ev[:1], "accepted", frac=64, n=2)
    assert R["b"]["state"].startswith("mismatch at chunk 1") and "needs diagnosis" in R["label"] and R["state"] != "as predicted"
    # the detail of chunks 73 and 74 is reported in every state
    assert set(z.DETAIL_CHUNKS) == {73, 74}
    assert z.failures_part(ev)["dump_retries"] == dict(booked=[], discarded=[])


@pytest.mark.skipif(not ARCH, reason="the landed archives are not on this machine")
def test_integration_stage_A_rebuilt_and_H32ps_80_booked_chunks_at_32_hold_and_agree():
    z = _z()
    import w4b2y as y
    A = json.load(open(os.path.join(SRC_Y, "W4b2y_A.json")))
    cp = z.chain_prediction(A)
    assert cp["ok"], cp["why"]
    cs = cp["chain"]["chunks"]
    assert sum(c["n"] for c in cs) == 5251 and len(cs) == 80
    assert (y.units(cs[73]["seed"]), y.units(cs[73]["cap"]), cs[73]["n"]) == (16, 64, 66) and (y.units(cs[74]["seed"]), y.units(cs[74]["cap"]), cs[74]["n"]) == (38, 326, 69)
    assert cs[0]["n"] == 65 and cs[0]["steps"] == pytest.approx(CHUNK0_STEPS, rel=1e-6)
    wd = os.path.join(SRC_K, "H32p")
    recs = z.booked_records(wd)
    assert len(recs) == 80 and all(r_["unread"] is None for r_ in recs)
    b = z.arith_part(recs, frac=32, n=80)
    assert b["state"] == "holds", b["per_chunk"][:3]
    dur = [r_["dt"] for r_ in recs]
    assert z.chain_part(y.chain(dur, 32, "R0"), recs, dur, n=80)["state"] == "agrees"
    ev = z.evaluations(wd, [r_["name"] for r_ in recs])
    f = z.failures_part(ev)
    assert f["booked"]["n_fail"] == 0 and f["discarded"]["n_fail"] == 0
    assert f["dump_retries"]["booked"] == ["c0076r3a0d1"] and sorted(f["dump_retries"]["discarded"]) == ["c0076a0d1", "c0076r1a0d1", "c0076r2a0d1"]


# ---- U4. the comparisons need V on both members, through E and the K'' decision (§9-5) ------------------------------------------------
def test_U4_V_on_both_members_gates_the_comparison_and_K2s_eligibility_through_stage_E(tmp_path, monkeypatch):
    z = _z()
    assert z.twin_valid(dict(runs=dict(H32p=dict(V=dict(valid=True)))), dict(runs=dict(H32p=dict(valid=True)))) is True
    assert z.twin_valid(dict(runs=dict(H32p=dict(V=dict(valid=True)))), dict(runs=dict(H32p=dict(valid=False)))) is False   # no fallback
    assert z.twin_valid(dict(runs=dict(H32p=dict(V=dict(valid=True)))), None) is True
    assert z.twin_valid(dict(runs=dict(H32p=dict())), dict(runs=dict(H32p=dict()))) is None
    assert z.v_gate(dict(state="pass"), True, True, "Kp", "H32p")["state"] == "pass"
    assert z.v_gate(dict(state="exceeds"), True, True, "Kp", "H32p")["state"] == "exceeds"
    g = z.v_gate(dict(state="pass"), False, True, "Kp", "H32p")
    assert g["state"] == "incomplete" and g["screen"] == "pass" and any("Kp" in x for x in g["why"])
    assert z.v_gate(dict(state="pass"), True, None, "Kp", "H32p")["state"] == "incomplete"
    assert z.v_gate(None, True, True, "Kp", "H32p")["state"] == "incomplete"
    Y = H._items("H32p", {kk: 0.0 for kk in H.KEYS})
    X = H._items("Kp", {kk: 0.01 * H.B_ for kk in H.KEYS})
    n = [0]

    def run(vx, vy):
        n[0] += 1
        out = str(tmp_path / f"o{n[0]}")
        I._jw(out, "W4b2z_B2", dict(all_pass=True))
        I._jw(out, "W4b2z_Kp", dict(reached=[0.083328], arm="Kp"))
        I._jw(out, "W4b2z_M_Kp", dict(not_read="synthetic"))
        monkeypatch.setattr(z, "_require_manifest", lambda out_, stage: dict(pass_=True))
        monkeypatch.setattr(z, "_twin_side", lambda: dict(keys=H.KEYS, items=Y, acc=H._acc(), valid=vy, m43=dict(pass_=True), at29=[],
                                                           desc={}, window={}, dense=None, iterates=None, rows=None))
        monkeypatch.setattr(z, "_k_part", lambda out_, arm: dict(P=dict(items=X, acc=H._acc(), m43=dict(pass_=True, chunks=80), event_status={},
                                                                         events=dict(status="read", events=[]), line="accepted"),
                                                                 X=dict(M40=None), D=dict(pass_=True), M=None, V=(vx, [] if vx else ["the norm gate"])))
        monkeypatch.setattr(z, "_clock_of", lambda out_, arm, acc: dict(state="as predicted", a=dict(state="agrees"), b=dict(state="holds")))
        monkeypatch.setattr(z, "_rain_off", lambda *a, **kw: dict(read=False))
        monkeypatch.setattr(z, "_facts", lambda P, X_, D, M, ok, clock: dict(valid=ok))
        z.stage_E(out, log=quiet)
        return out, json.load(open(os.path.join(out, "W4b2z_E.json")))
    out, E = run(True, True)
    assert E["comparison"]["state"] == "pass" and E["k2_eligible"] is True
    out, E = run(False, True)
    assert E["comparison"]["state"] == "incomplete" and E["comparison"]["screen"] == "pass" and E["k2_eligible"] is False
    monkeypatch.setattr(z, "power", lambda: dict(source="AC", text="AC", at="t"))
    with pytest.raises(SystemExit, match="pass"):
        z.stage_run(out, "Kpp", log=quiet)                                                  # K'' needs E's gated "pass"
    out, E = run(True, None)
    assert E["comparison"]["state"] == "incomplete" and E["k2_eligible"] is False


# ---- U5. the decision rows and their qualifiers (§5, §9-9) ----------------------------------------------------------------------------
def _qual(**o):
    q = dict(clock=dict(Kp="as predicted", Kpp="as predicted"), m40=dict(Kp=True, Kpp=True), m43=dict(Kp=True, Kpp=True),
             events=dict(Kp=dict(status="read", complete=True, all_ok=True, n_bad=0, n_not_read=0)))
    q.update(o)
    return q


def test_U5_every_row_carries_its_qualifiers_and_an_open_audit_is_not_a_complete_package():
    z = _z()
    rows = {("pass", "pass"): "pass / pass", ("pass", "exceeds"): "pass / exceeds", ("pass", "incomplete"): "pass / incomplete",
            ("exceeds", None): "exceeds", ("incomplete", None): "incomplete"}
    for (c, t), row in rows.items():
        d = z.decision(c, t, _qual())
        assert d["row"] == row and d["qualifiers"] and d["next"]
        assert d["complete_package"] is ((c, t) in (("pass", "pass"), ("pass", "exceeds"), ("exceeds", None))), (c, t)   # review 2026-11-11 §6
    d = z.decision("pass", "pass", _qual())
    assert "coupling-interval" in d["next"] and "/128" in d["prohibition"] and "restart" in d["next"]
    assert "untested" in z.decision("exceeds", None, _qual(clock=dict(Kp="as predicted"), m40=dict(Kp=True), m43=dict(Kp=True)))["supports"]
    for q in (_qual(clock=dict(Kp="unread", Kpp="as predicted")), _qual(clock=dict(Kp="an arithmetic mismatch at chunk 3, needs diagnosis", Kpp="as predicted")),
              _qual(m40=dict(Kp=False, Kpp=True)), _qual(m43=dict(Kp=False, Kpp=True))):
        d = z.decision("pass", "pass", q)
        assert d["complete_package"] is False and d["open_audit"], q
    d = z.decision("pass", "pass", _qual(clock=dict(Kp="a realized host-step sequence departure at chunk 9", Kpp="as predicted")))
    assert d["complete_package"] is True and any("chain prediction is not confirmed" in x for x in d["qualifiers"])
    d = z.decision("pass", "pass", _qual(events=dict(Kp=dict(status="read", complete=True, all_ok=False, n_bad=2, n_not_read=0))))
    assert any("not a full-trajectory confirmation" in x for x in d["qualifiers"])
    d = z.decision("pass", "pass", _qual(clock=dict(Kp="as predicted", Kpp="unread")))
    assert d["complete_package"] is False and any("Kpp" in x for x in d["open_audit"])


# ---- U6. the order and fresh directories (§1, §9-12) ----------------------------------------------------------------------------------
def test_U6_the_order_fresh_directories_and_no_second_launch(tmp_path, monkeypatch):
    z = _z()
    monkeypatch.setattr(z, "power", lambda: dict(source="AC", text="AC", at="t"))
    monkeypatch.setattr(z, "_require_manifest", lambda out_, stage: dict(pass_=True))
    monkeypatch.setattr(z, "_call_gate_now", lambda arm: dict(pass_=True, why=[], expected=dict(args=[], kw={})))
    calls = []

    def launch(out, arm, expected, log=print):
        calls.append(arm)
        raise RuntimeError("launched")
    monkeypatch.setattr(z, "_guarded_arm_run", launch)
    out = str(tmp_path / "o")
    os.makedirs(out)
    with pytest.raises(SystemExit, match="B"):
        z.stage_run(out, "Kp", log=quiet)
    I._jw(out, "W4b2z_B2", dict(all_pass=True))
    os.makedirs(os.path.join(out, "Kp"))
    with pytest.raises(SystemExit, match="exists"):                                          # a partial directory, no stage JSON
        z.stage_run(out, "Kp", log=quiet)
    os.rmdir(os.path.join(out, "Kp"))
    with pytest.raises(RuntimeError, match="launched"):
        z.stage_run(out, "Kp", log=quiet)
    assert calls == ["Kp"]
    R = json.load(open(os.path.join(out, "W4b2z_Kp.json")))                                  # the outcome is written on an exception
    assert "launched" in R["outcome"] and R["power_end"]
    with pytest.raises(SystemExit, match="exists"):
        z.stage_run(out, "Kp", log=quiet)
    with pytest.raises(SystemExit, match="E"):
        z.stage_run(out, "Kpp", log=quiet)
    o2 = str(tmp_path / "o2")
    I._jw(o2, "W4b2z_B2", dict(all_pass=True))
    with pytest.raises(SystemExit, match="has not run"):
        z.stage_M(o2, "Kp", log=quiet)
    with pytest.raises(SystemExit, match="has not run"):
        z.stage_E(o2, log=quiet)
    I._jw(o2, "W4b2z_Kp", dict(reached=[0.083328]))
    with pytest.raises(SystemExit, match="meter"):
        z.stage_E(o2, log=quiet)
    os.makedirs(os.path.join(o2, "M_Kp"))
    with pytest.raises(SystemExit, match="exists"):
        z.stage_M(o2, "Kp", log=quiet)
    with pytest.raises(SystemExit, match="has not run"):
        z.stage_EK(o2, log=quiet)
    I._jw(o2, "W4b2z_E", dict(k2_eligible=False, comparison=dict(state="exceeds")))
    with pytest.raises(SystemExit, match="pass"):
        z.stage_run(o2, "Kpp", log=quiet)
    o3 = str(tmp_path / "o3")
    I._jw(o3, "W4b2z_B", dict(all_pass=True))
    I._jw(o3, "W4b2z_B2", dict(all_pass=True))
    monkeypatch.setattr(z, "_summary_manifest", lambda out_: dict(pass_=True))
    z.stage_summary(o3, log=quiet)                                                          # written with whatever exists
    S = json.load(open(os.path.join(o3, "W4b2z_gates.json")))
    assert S["predictions"]["P1"]["hit"] is True and S["predictions"]["P2"]["hit"] is None and S["predictions"]["P7"]["hit"] is None


# ---- U7. the power gate, main and the manifest (§1, §9-10) ----------------------------------------------------------------------------
def test_U7_the_power_gate_main_and_the_manifest_refuse_through_the_launch_path(tmp_path, monkeypatch):
    z = _z()
    monkeypatch.setattr(z, "power", lambda: dict(source="battery", text="Now drawing from 'Battery Power'", at="t"))
    with pytest.raises(SystemExit, match="AC"):
        z.stage_B(str(tmp_path / "b"), log=quiet)
    out = str(tmp_path / "o")
    I._jw(out, "W4b2z_B2", dict(all_pass=True))
    monkeypatch.setattr(z, "_require_manifest", lambda out_, stage: dict(pass_=True))
    monkeypatch.setattr(z, "_call_gate_now", lambda arm: dict(pass_=True, why=[], expected={}))
    monkeypatch.setattr(z, "_guarded_arm_run", lambda *a, **kw: (_ for _ in ()).throw(RuntimeError("launched")))
    with pytest.raises(SystemExit, match="AC"):
        z.stage_run(out, "Kp", log=quiet)
    assert not os.path.exists(os.path.join(out, "W4b2z_Kp.json"))
    with pytest.raises(RuntimeError, match="launched"):
        z.stage_run(out, "Kp", log=quiet, deviation="8-1")
    R = json.load(open(os.path.join(out, "W4b2z_Kp.json")))
    assert R["power"]["deviation"] == "8-1"
    with pytest.raises(SystemExit, match="AC"):
        z.stage_M(out, "Kp", log=quiet)
    seen = []
    for stage, fn in (("B", "stage_B"), ("Kp", "stage_run"), ("Kpp", "stage_run"), ("M", "stage_M")):
        monkeypatch.setattr(z, fn, lambda *a, deviation=None, **kw: seen.append(deviation))
        argv = ["w4b2z.py", "--stage", stage, "--out", str(tmp_path / "x"), "--battery-deviation", f"d-{stage}"] + (["--arm", "Kp"] if stage == "M" else [])
        monkeypatch.setattr(sys, "argv", argv)
        z.main()
    assert seen == ["d-B", "d-Kp", "d-Kpp", "d-M"]
    # the manifest: changed content with an unchanged name and status, a changed archive input, a changed executable
    src, cmp_ = tmp_path / "src.py", tmp_path / "arch.json"
    src.write_text("x = 1\n")
    cmp_.write_text("{}")
    A = tmp_path / "A.json"
    A.write_text(json.dumps(dict(inputs={})))
    ref = dict(parflow_sha256="e", python="p", numpy="n", pftools="t", parflow="/pf")
    monkeypatch.setattr(z, "exe_now", lambda: dict(ref))
    Mf = z.build_manifest([str(src)], [str(cmp_)], str(A), ref, binding=dict(pass_=True))
    assert Mf["pass_"] and z.manifest_verify(Mf)["pass_"]
    src.write_text("x = 2\n")
    v = z.manifest_verify(Mf)
    assert not v["pass_"] and v["changed"] == [str(src)]
    src.write_text("x = 1\n")
    cmp_.unlink()
    v = z.manifest_verify(Mf)
    assert not v["pass_"] and v["missing"] == [str(cmp_)]
    cmp_.write_text("{}")
    monkeypatch.setattr(z, "exe_now", lambda: dict(ref, parflow_sha256="f"))
    v = z.manifest_verify(Mf)
    assert not v["pass_"] and any("parflow_sha256" in x for x in v["why"])
    assert not z.build_manifest([str(src)], [str(cmp_)], str(A), dict(ref, numpy="m"), binding=dict(pass_=True))["pass_"]
    assert not z.build_manifest([str(src)], [str(cmp_)], str(A), ref, binding=dict(pass_=False))["pass_"]
    # through the real launch path: B's manifest no longer verifies, so the launch refuses
    monkeypatch.undo()
    monkeypatch.setattr(z, "power", lambda: dict(source="AC", text="AC", at="t"))
    monkeypatch.setattr(z, "exe_now", lambda: dict(ref, parflow_sha256="f"))
    launched = []
    monkeypatch.setattr(z, "_guarded_arm_run", lambda *a, **kw: launched.append(1))
    monkeypatch.setattr(z, "_call_gate_now", lambda arm: dict(pass_=True, why=[], expected={}))
    o2 = str(tmp_path / "o2")
    I._jw(o2, "W4b2z_B2", dict(all_pass=True, manifest=Mf))
    with pytest.raises(SystemExit, match="manifest"):
        z.stage_run(o2, "Kp", log=quiet)
    assert not launched and not os.path.exists(os.path.join(o2, "W4b2z_Kp.json"))
    I._jw(o2, "W4b2z_Kp", dict(reached=[0.083328]))
    I._jw(o2, "W4b2z_M_Kp", dict(not_read="synthetic"))
    with pytest.raises(SystemExit, match="manifest"):
        z.stage_E(o2, log=quiet)


# ---- U8. the rain-off follow-through (§3.5, §9-6) ---------------------------------------------------------------------------------------
def _iters(n_seg=3, n_band=2, recs=None):
    sids = list(range(n_seg))
    psi = {str(s): [-1.0 - s] * n_band for s in sids}
    if recs is None:
        recs = [dict(k=75, attempt=0, it=0, Psi_in=psi, pending_delivered_m3=[1e-4] * n_seg, retained=False),
                dict(k=75, attempt=0, it=1, Psi_in=psi, pending_delivered_m3=[1e-4] * n_seg, retained=True)]
    return dict(sids=sids, band=list(range(n_band)), records=recs)


def test_U8_the_far_pressures_the_capture_and_delivery_and_the_dense_samples():
    z = _z()
    it = _iters()
    f = z.psi_far(it, k=75, n_seg=3, n_band=2)
    assert f["ok"] and np.asarray(f["psi"]).shape == (3, 2) and f["psi"][2] == [-3.0, -3.0]
    dup = _iters(recs=_iters()["records"] + [dict(_iters()["records"][0])])
    assert not z.psi_far(dup, k=75, n_seg=3, n_band=2)["ok"]                                # a duplicate record
    assert not z.psi_far(_iters(recs=_iters()["records"][1:]), k=75, n_seg=3, n_band=2)["ok"]   # no (75, 0, 0)
    bad = copy.deepcopy(it)
    bad["records"][0]["Psi_in"]["1"] = [float("nan"), -1.0]
    assert not z.psi_far(bad, k=75, n_seg=3, n_band=2)["ok"]
    bad = copy.deepcopy(it)
    del bad["records"][0]["Psi_in"]["2"]
    assert not z.psi_far(bad, k=75, n_seg=3, n_band=2)["ok"]
    rows = [dict(chunk=74, deviation_in=-3e-4, rejections=0), dict(chunk=75, deviation_in=0.0, rejections=1)]
    d = z.delivery(it, {74: rows[0], 75: rows[1]}, k=75)
    assert d["ok"] and d["delivered_L"] == pytest.approx(0.3) and d["capture_L"] == pytest.approx(-0.3) and d["sum_L"] == pytest.approx(0.0, abs=1e-12)
    rows2 = {74: rows[0], 75: dict(rows[1], rejections=0)}                                   # the retained iterate is not the booked one
    assert not z.delivery(it, rows2, k=75)["ok"]
    # dense samples matched per chunk by the M43 offsets: x has 4 substeps, y has 2; the shared endpoint counted once
    def arch(sub, chunks=2, shift=0.0, extra=False):
        times = np.array([0.0, 1.0, 2.0])
        mt, mV, off = [], [], [0]
        for kk in range(chunks):
            tt = list(np.linspace(times[kk], times[kk + 1], sub + 1))
            if extra and kk == 1:
                tt = tt[:-1] + [tt[-1] - 1e-3, tt[-1]]
            tt = [t_ + (shift if 0 < i < len(tt) - 1 else 0.0) for i, t_ in enumerate(tt)]
            mt += tt
            mV += [[t_, 2 * t_] for t_ in tt]
            off.append(len(mt))
        return dict(times=times, m43_t=np.array(mt), m43_V=np.array(mV), m43_off=np.array(off))
    m = z.dense_match(arch(4), arch(2), chunks=(0, 1), sx=4, sy=2)
    assert m["read"] and len(m["t"]) == 5 and np.allclose(m["dV"], 0.0)
    assert not z.dense_match(arch(4, shift=2e-12), arch(2), chunks=(0, 1), sx=4, sy=2)["read"]
    m = z.dense_match(arch(4, extra=True), arch(2), chunks=(0, 1), sx=4, sy=2)
    assert m["read"] and m["extra"] == [1] and len(m["t"]) == 5
    o = z.over_b(np.array([[2.2222222222222223e-4 / 19] * 19]), 2.2222222222222223e-4, 1.1111111111111112e-05)
    assert o["total"][0] == pytest.approx(1.0) and o["row8"][0] == pytest.approx(2.2222222222222223e-4 / 19 / 1.1111111111111112e-05)
    assert z.B_TOTAL_L == pytest.approx(0.2222, rel=1e-3) and z.B_ROW8_L == pytest.approx(0.01111, rel=1e-3)


@pytest.mark.skipif(not ARCH, reason="the landed archives are not on this machine")
def test_integration_H32ps_rain_off_records_reconcile():
    z = _z()
    wd = os.path.join(SRC_K, "H32p")
    it = json.load(open(os.path.join(wd, "iterates.json")))
    zz = np.load(os.path.join(wd, "coupled.npz"), allow_pickle=True)
    rows = {int(r_["chunk"]): r_ for r_ in json.loads(str(zz["rows"]))}
    assert z.psi_far(it, k=75)["ok"]
    d = z.delivery(it, rows, k=75)
    assert d["ok"] and d["delivered_L"] == pytest.approx(0.4369002350854561) and abs(d["sum_L"]) < 1e-12
    m = z.dense_match(zz, zz, chunks=z.DENSE_CHUNKS, sx=40, sy=40)
    assert m["read"] and np.all(np.asarray(m["dV"]) == 0.0)


# ---- U9. the clause-level scoring (§3.10, §9-8) ----------------------------------------------------------------------------------------
E29 = "0.29164999999999996"


def _facts(**o):
    f = dict(D=True, reached_t_b=True, acceptance="accepted", flagged=[], rungs_zero=True, M40=True, M43=True, M43_chunks=80, valid=True,
             R_L=-0.01, A6=True, nni=11000, one_share=0.03, events4=dict(coverage=True, pairs=True, censoring=True, named=True))
    f.update(o)
    return f


def _E(**o):
    ends = ["0.083328", "0.12499199999999999", "0.166656", "0.20831999999999998", "0.24998399999999998", E29, "0.333316", "0.374982"]
    E = dict(facts=_facts(), clock=dict(a=dict(state="agrees"), b=dict(state="holds"), p3=dict(steps=5251, seed73=16, seed74=38)),
             comparison=dict(state="exceeds", max_over_b=0.5), reported=dict(n_exceed_at={e: (3 if e == E29 else 0) for e in ends}))
    E.update(o)
    return E


def _EK(**o):
    EK = dict(launched=True, facts=_facts(), tolK=dict(state="pass", max_over_b=0.01))
    EK.update(o)
    return EK


def test_U9_each_prediction_by_its_clauses_readable_misses_and_the_boundaries():
    z = _z()
    B = dict(all_pass=True)
    P = z.score_predictions(B, _E(), _EK())
    assert z.ORDER == ["P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8"]
    assert all(P[x]["hit"] is True for x in z.ORDER), {x: (P[x]["hit"], P[x]["clauses"]) for x in z.ORDER}
    sc = lambda x, E=None, EK=None: z.score_predictions(B, E or _E(), EK if EK is not None else _EK())[x]["hit"]
    assert z.score_predictions(dict(all_pass=False), _E(), _EK())["P1"]["hit"] is False
    # P2: a recorded failure is a readable miss; a missing record is unread
    for o in (dict(reached_t_b=False, valid=False), dict(D=False), dict(flagged=[3]), dict(rungs_zero=False), dict(M40=False), dict(M43=False),
              dict(valid=False), dict(acceptance="not accepted (A1)")):
        assert sc("P2", _E(facts=_facts(**o))) is False, o
    assert sc("P2", _E(facts=_facts(valid=None))) is None
    assert sc("P2", dict(comparison=dict(state="incomplete"))) is None
    # P3: a readable departure is a miss even with a later chunk unread
    assert sc("P3", _E(clock=dict(a=dict(state="departs at chunk 4"), b=dict(state="unread"), p3=dict(steps=None, seed73=None, seed74=None)))) is False
    assert sc("P3", _E(clock=dict(a=dict(state="agrees"), b=dict(state="mismatch at chunk 2, needs diagnosis"), p3=dict(steps=5251, seed73=16, seed74=38)))) is False
    assert sc("P3", _E(clock=dict(a=dict(state="unread"), b=dict(state="holds"), p3=dict(steps=None, seed73=16, seed74=38)))) is None
    assert sc("P3", _E(clock=dict(a=dict(state="agrees"), b=dict(state="holds"), p3=dict(steps=5252, seed73=16, seed74=38)))) is False
    # P4: equality with b/3 is within; the 0.29165 d endpoint carries no clause; an incomplete comparison is unread
    assert set(z.score_predictions(B, _E(), _EK())["P4"]["clauses"]) == {e for e in _E()["reported"]["n_exceed_at"] if e != E29}
    E4 = _E()
    E4["reported"]["n_exceed_at"]["0.333316"] = 1
    assert sc("P4", E4) is False
    assert sc("P4", _E(comparison=dict(state="incomplete"))) is None
    # P5: the bound +-0.05 L inclusive; a recorded A6 failure misses; a missing residual is unread
    assert sc("P5", _E(facts=_facts(R_L=0.05))) is True and sc("P5", _E(facts=_facts(R_L=np.nextafter(0.05, 1.0)))) is False
    assert sc("P5", _E(facts=_facts(R_L=-0.05))) is True and sc("P5", _E(facts=_facts(A6=False))) is False
    assert sc("P5", _E(facts=_facts(R_L=None))) is None and sc("P5", _E(facts=_facts(R_L=float("nan")))) is None
    # P6: 8,000-12,500 inclusive and the share <= 10 %
    assert sc("P6", _E(facts=_facts(nni=8000))) is True and sc("P6", _E(facts=_facts(nni=12500))) is True
    assert sc("P6", _E(facts=_facts(nni=7999))) is False and sc("P6", _E(facts=_facts(nni=12501))) is False
    assert sc("P6", _E(facts=_facts(one_share=0.10))) is True and sc("P6", _E(facts=_facts(one_share=np.nextafter(0.10, 1.0)))) is False
    assert sc("P6", _E(facts=_facts(nni=None))) is None
    # P7: not scoreable without K''; completion read as P2; tolK clauses need valid comparison evidence
    assert z.score_predictions(B, _E(), None)["P7"]["hit"] is None and z.score_predictions(B, _E(), dict(launched=False))["P7"]["hit"] is None
    assert sc("P7", EK=_EK(facts=_facts(reached_t_b=False, valid=False))) is False
    assert sc("P7", EK=_EK(tolK=dict(state="pass", max_over_b=0.05))) is True
    assert sc("P7", EK=_EK(tolK=dict(state="pass", max_over_b=np.nextafter(0.05, 1.0)))) is False
    assert sc("P7", EK=_EK(tolK=dict(state="exceeds", max_over_b=0.4))) is False
    assert z.score_predictions(B, _E(), _EK(tolK=dict(state="incomplete", max_over_b=None)))["P7"]["clauses"]["tolK pass"] is None
    # P8: a failed strict M43 misses the coverage clause; the other three are then unread
    P8 = z.score_predictions(B, _E(facts=_facts(events4=dict(coverage=False, pairs=None, censoring=None, named=None))), _EK())["P8"]
    assert P8["hit"] is False and list(P8["clauses"].values()).count(None) == 3
    assert sc("P8", _E(facts=_facts(events4=dict(coverage=True, pairs=True, censoring=False, named=True)))) is False
    Pn = z.score_predictions(B, None, None)
    assert Pn["P1"]["hit"] is True and all(Pn[x]["hit"] is None for x in z.ORDER[1:])
    f = z.events4(dict(status="not read (M43)", m43=dict(base=True, arm=False), events=[]), m43_ok=False)
    assert f == dict(coverage=False, pairs=None, censoring=None, named=None)


# ---- U10. the meter deadline, the stop records and the process-group kill (§9-12) ---------------------------------------------------
def test_U10_the_meter_deadline_and_errors_are_recorded_and_the_child_group_is_killed(tmp_path, monkeypatch):
    z = _z()
    import w4b2k as k
    import w4b2q as q
    assert z.M_DEADLINE_S == 900.0 and z.CAP_MIN == 240
    monkeypatch.setattr(z, "power", lambda: dict(source="AC", text="AC", at="t"))
    monkeypatch.setattr(z, "_require_manifest", lambda out_, stage: dict(pass_=True))
    monkeypatch.setattr(k, "_ledger", lambda wd: (np.array([0.0, 0.083328, 0.374982]), [dict(name="c0000a0")]))
    seen = {}

    def rs(out, label, wd, rows, n, tm, g, reg, gates, deadline, clock=None, log=print, booked=False):
        seen.update(label=label, deadline=deadline - clock(), booked=booked, tm=tm)
        return [], {}, dict(deadline_hit=True, n=n, n_done=0, wall_s=900.0)              # (records, meters, info), as replay_set
    monkeypatch.setattr(k, "replay_set", rs)
    monkeypatch.setattr(z, "_geom", lambda: (None, None))
    monkeypatch.setattr(q, "_save_meters", lambda p, m: None)
    out = str(tmp_path / "o")
    I._jw(out, "W4b2z_B2", dict(all_pass=True))
    I._jw(out, "W4b2z_Kp", dict(reached=[0.083328, 0.374982]))
    z.stage_M(out, "Kp", log=quiet)
    M = json.load(open(os.path.join(out, "W4b2z_M_Kp.json")))
    assert seen["label"] == "M_Kp" and seen["booked"] is True and seen["tm"] == 1.0 and 899.0 < seen["deadline"] <= 900.0
    assert M["cost_limited"] is True and M["power_end"] and M["info"]["deadline_hit"] is True
    ok, why = k.coupled_valid(dict(pass_=True), dict(reached_t_b=True), M)
    assert not ok and any("deadline" in x for x in why)
    monkeypatch.setattr(k, "replay_set", lambda *a, **kw: (_ for _ in ()).throw(OSError("disk")))
    o2 = str(tmp_path / "o2")
    I._jw(o2, "W4b2z_B2", dict(all_pass=True))
    I._jw(o2, "W4b2z_Kp", dict(reached=[0.374982]))
    z.stage_M(o2, "Kp", log=quiet)
    M = json.load(open(os.path.join(o2, "W4b2z_M_Kp.json")))
    assert "disk" in M["info"]["error"] and M["power_end"]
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


# ---- U11. §8-2: the key set of the reference's booked deck at the same chunk; E2 governs K'' ---------------------------------------------
def test_U11_the_key_set_is_the_reference_runs_same_chunk_deck_and_E2_governs_K2(tmp_path, monkeypatch):
    z = _z()
    ph = _ph()
    dts, carries = [DT, DT], [DT / 5.0, 1.6e-05]
    D = _decks(ph)
    for n_, d_ in D.items():                                                   # chunk 0: a constant pressure; later: a PFB start and a source
        if z.deck_name(n_)[0] == 0:
            d_["Geom.domain.ICPressure.Value"] = "-150.0"
        else:
            d_.update({"Geom.domain.ICPressure.FileName": "c0000a0.out.press.00001.pfb", "Geom.domain.ICPressure.RefPatch": "z_upper",
                       "Solver.EvapTrans.FileName": "src0001.pfb", "Solver.EvapTransFile": "True"})
    ref = dict(D["c0000a0"], **{IS: "0.000108", MS: "0.000108"})
    rk = {0: set(D["c0000a0"]), 1: set(D["c0001a0"])}
    assert rk[0] != rk[1]
    g = z.deck_gate("Kp", D["c0000a0"], ref, D, carries, dts, ref_keys=rk)
    assert g["pass_"], g["why"]
    D2 = copy.deepcopy(D)
    del D2["c0001r1a0"]["Solver.EvapTransFile"]
    g = z.deck_gate("Kp", D2["c0000a0"], ref, D2, carries, dts, ref_keys=rk)
    assert not g["pass_"] and [b_["name"] for b_ in g["bad"]] == ["c0001r1a0"]
    g = z.deck_gate("Kp", D["c0000a0"], ref, D, carries, dts, ref_keys={0: rk[0]})          # no reference deck for chunk 1
    assert not g["pass_"] and g["n_bad"] == 6
    with pytest.raises(TypeError):
        z.deck_gate("Kp", D["c0000a0"], ref, D, carries, dts)                                  # the reference key sets are required
    # E2: written beside the registered E, labelled post hoc; K'' follows E2's gated reading
    Y = H._items("H32p", {kk: 0.0 for kk in H.KEYS})
    X = H._items("Kp", {kk: 0.01 * H.B_ for kk in H.KEYS})
    out = str(tmp_path / "o")
    I._jw(out, "W4b2z_B", dict(all_pass=True))
    I._jw(out, "W4b2z_B2", dict(all_pass=True))
    I._jw(out, "W4b2z_Kp", dict(reached=[0.083328], arm="Kp"))
    I._jw(out, "W4b2z_M_Kp", dict(not_read="synthetic"))
    monkeypatch.setattr(z, "_require_manifest", lambda out_, stage: dict(pass_=True))
    monkeypatch.setattr(z, "_twin_side", lambda: dict(keys=H.KEYS, items=Y, acc=H._acc(), valid=True, m43=dict(pass_=True), at29=[], desc={}))
    monkeypatch.setattr(z, "_k_part", lambda out_, arm: dict(P=dict(items=X, acc=H._acc(), m43=dict(pass_=True, chunks=80), event_status={},
                                                                     events=dict(status="read", events=[]), line="accepted"),
                                                             X=dict(M40=None), D=dict(pass_=True), M=None, V=(True, [])))
    monkeypatch.setattr(z, "_clock_of", lambda out_, arm, acc: dict(state="as predicted", a=dict(state="agrees"), b=dict(state="holds")))
    monkeypatch.setattr(z, "_rain_off", lambda *a, **kw: dict(read=False))
    monkeypatch.setattr(z, "_facts", lambda P, X_, D, M, ok, clock: dict(valid=ok))
    with pytest.raises(SystemExit, match="registered E"):
        z.stage_E(out, log=quiet, key="E2")                                                  # the registered E first
    I._jw(out, "W4b2z_E", dict(k2_eligible=False, comparison=dict(state="incomplete"), facts=dict(valid=False)))
    z.stage_E(out, log=quiet, key="E2")
    E2 = json.load(open(os.path.join(out, "W4b2z_E2.json")))
    assert E2["k2_eligible"] is True and "8-2" in E2["post_hoc"] and E2["comparison"]["state"] == "pass"
    monkeypatch.setattr(z, "power", lambda: dict(source="AC", text="AC", at="t"))
    monkeypatch.setattr(z, "_call_gate_now", lambda arm: dict(pass_=True, why=[], expected={}))
    monkeypatch.setattr(z, "_guarded_arm_run", lambda *a, **kw: (_ for _ in ()).throw(RuntimeError("launched")))
    with pytest.raises(RuntimeError, match="launched"):
        z.stage_run(out, "Kpp", log=quiet)                                                  # E2's 'pass' governs K''
    assert z.B_KEY == "B2" and z.AMEND_E == "E2"
    monkeypatch.setattr(z, "_summary_manifest", lambda out_: dict(pass_=True))
    z.stage_summary(out, log=quiet)
    S = json.load(open(os.path.join(out, "W4b2z_gates.json")))
    assert S["predictions"]["P2"]["hit"] is False and "predictions_post_hoc" in S and S["decision"]["post_hoc"]     # a recorded V failure misses
    assert S["registered_decision"]["row"] == "incomplete"


OUT_Z = os.path.expanduser("~/parflow-runs/w4b2z")


@pytest.mark.skipif(not (ARCH and os.path.exists(os.path.join(OUT_Z, "W4b2z_Kp.json"))), reason="K''s archive is not on this machine")
def test_integration_Kps_268_decks_pass_the_corrected_D():
    z = _z()
    X = json.load(open(os.path.join(OUT_Z, "W4b2z_Kp.json")))
    wd = os.path.join(OUT_Z, "Kp")
    g = z.deck_gate_dir("Kp", wd, os.path.join(SRC_K, "H32p"), z.booked_records(wd), X["schedule"])
    assert g["pass_"] and g["n_decks"] == 268 and g["differ"] == [IS, MS], g["why"]



# ---- U12-U17: Codex's landed review (2026-11-11) -----------------------------------------------------------------------------------------
def _pattern_decks(z, ph):
    D = _decks(ph)
    for n_, d_ in D.items():
        d_["Solver.MaxConvergenceFailures"] = "9" if z.deck_name(n_)[2] == 3 else "3"
        d_["Solver.MaxIter"] = "25000"
        if z.deck_name(n_)[0] == 0:
            d_["Geom.domain.ICPressure.Value"] = "-150.0"
        else:
            r_ = z.deck_name(n_)[1]
            d_.update({"Geom.domain.ICPressure.FileName": "c0000a0.out.press.00001.pfb", "Geom.domain.ICPressure.RefPatch": "z_upper",
                       "Solver.EvapTrans.FileName": ("src0001.pfb" if r_ == 0 else f"src0001r{r_}.pfb"), "Solver.EvapTransFile": "True",
                       "Solver.PrintEvapTransSum": "True"})
    return D


def test_U12_D_checks_invariant_and_dynamic_values_against_the_reference_and_the_runs_own_history():
    z = _z()
    ph = _ph()
    dts, carries = [DT, DT], [DT / 5.0, 1.6e-05]
    D = _pattern_decks(z, ph)
    refd = {0: dict(D["c0000a0"], **{IS: "0.000108", MS: "0.000108"}), 1: dict(D["c0001a0"], **{MS: "0.000108"})}
    rk = {kk: set(v_) for kk, v_ in refd.items()}
    srcs = {"src0001.pfb", "src0001r1.pfb"}
    kw = dict(ref_keys=rk, ref_decks=refd, srcs=srcs, booked=["c0000a0", "c0001r1a0"])
    g = z.deck_gate("Kp", D["c0000a0"], refd[0], D, carries, dts, **kw)
    assert g["pass_"], g["bad"][:3]
    for name, key, val in (("c0001a0", "Solver.MaxIter", "1"), ("c0001r1a0", "Geom.domain.ICPressure.FileName", "c0000r1a0.out.press.00001.pfb"),
                           ("c0001a0", "Solver.EvapTrans.FileName", "src0001r1.pfb"), ("c0001r1a3", "Solver.MaxConvergenceFailures", "3"),
                           ("c0001a0", "TimingInfo.StopTime", "0.001")):
        D2 = copy.deepcopy(D)
        D2[name][key] = val
        g = z.deck_gate("Kp", D2["c0000a0"], refd[0], D2, carries, dts, **kw)
        assert not g["pass_"] and any(b_["name"] == name for b_ in g["bad"]), (name, key)
    g = z.deck_gate("Kp", D["c0000a0"], refd[0], D, carries, dts, **dict(kw, srcs={"src0001.pfb"}))   # the source keys without its source file
    assert not g["pass_"] and {b_["name"] for b_ in g["bad"]} == {"c0001r1a0", "c0001r1a1", "c0001r1a2", "c0001r1a2d1", "c0001r1a3"}
    D3 = copy.deepcopy(D)
    for kk in ("Solver.EvapTrans.FileName", "Solver.EvapTransFile", "Solver.PrintEvapTransSum"):
        del D3["c0001a0"][kk]
    g = z.deck_gate("Kp", D3["c0000a0"], refd[0], D3, carries, dts, **kw)                            # a source file without its keys
    assert not g["pass_"] and [b_["name"] for b_ in g["bad"]] == ["c0001a0"]
    D4 = copy.deepcopy(D)                                                                            # no source in this run: the keys must be absent
    for n_ in D4:
        if z.deck_name(n_)[0] == 1:
            for kk in ("Solver.EvapTrans.FileName", "Solver.EvapTransFile", "Solver.PrintEvapTransSum"):
                del D4[n_][kk]
    assert z.deck_gate("Kp", D4["c0000a0"], refd[0], D4, carries, dts, **dict(kw, srcs=set()))["pass_"]


def test_U13_the_clock_readers_validate_identity_cardinality_terminal_steps_and_histories(tmp_path):
    z = _z()
    import w4b2y as y
    model = dict(chunks=[y.chain([DT], 64, "R0")["chunks"][0]])
    assert z.chain_part(model, [_rec(0, name="c0005a0")], [DT], n=1)["state"] == "unread"                 # the name's chunk is not the ledger's
    assert z.arith_part([_rec(0, name="c0005a0")], frac=64, n=1)["state"] == "unread"
    assert z.chain_part(model, [_rec(0), _rec(0)], [DT], n=1)["state"] == "unread"                         # an extra record
    assert z.arith_part([_rec(0), _rec(0)], frac=64, n=1)["state"] == "unread"
    assert z.chain_part(model, [_rec(0, last=5.4e-05)], [DT], n=1)["state"] == "unread"                    # the printed last is not the last step
    a_, b_ = _rec(0), _rec(0, steps=CHUNK0_STEPS[:10] + [5.3e-05] + CHUNK0_STEPS[11:])
    cd = z.clock_diff([a_], [b_])
    assert len(cd["differ"]) == 1 and cd["differ"][0]["chunk"] == 0                                      # an interior step differs
    d = tmp_path / "run"
    d.mkdir()
    (d / "c0000a0.pfidb").write_text("0\n")
    (d / "c0000a0.out.kinsol.log").write_text("")
    ev = z.evaluations(str(d), ["c0000a0"])
    assert ev[0]["n_fail"] is None and ev[0].get("unread")                                                 # an empty history is unread
    f = z.failures_part(ev)
    assert f["booked"]["n_unread"] == 1
    q = _qual(c_unread=dict(Kp=1, Kpp=0))
    dd = z.decision("pass", "pass", q)
    assert dd["complete_package"] is False and any("failure inventory" in x for x in dd["open_audit"])


def test_U14_the_decision_carries_the_dense_excursion_and_the_direct_event_limits():
    z = _z()
    d = z.decision("pass", "pass", _qual(dense=dict(read=True, max_abs_total_over_b=0.287, max_abs_row_over_b=0.36, row=8),
                                         events_b3=dict(Kp=dict(status="read", counts={"within the bracket-based budget": 42, "unresolved (localization)": 15, "None": 23}))))
    assert d["complete_package"] is True
    assert any("dense" in x and "b/3" in x and "endpoint" in x for x in d["qualifiers"])
    assert any("15" in x and "localization" in x for x in d["qualifiers"])
    d = z.decision("pass", "pass", _qual(dense=dict(read=False, why=["strict M43 fails on Kp"])))
    assert d["complete_package"] is False and any("dense" in x for x in d["open_audit"])
    d = z.decision("exceeds", None, dict(clock=dict(Kp="as predicted"), m40=dict(Kp=True), m43=dict(Kp=True)))
    assert d["complete_package"] is True and not d["open_audit"]                                           # K'' not required after an exceedance
    d = z.decision("pass", "pass", dict(clock=dict(Kp="as predicted"), m40=dict(Kp=True), m43=dict(Kp=True)))
    assert d["complete_package"] is False and any("Kpp" in x for x in d["open_audit"])                     # required and missing


def test_U15_the_summary_and_EK_enforce_their_bindings(tmp_path, monkeypatch):
    z = _z()
    out = str(tmp_path / "o")
    prov = z.provenance()
    I._jw(out, "W4b2z_B", dict(all_pass=True))
    I._jw(out, "W4b2z_B2", dict(all_pass=True, provenance=prov))
    g = tmp_path / "o" / "Kp"
    g.mkdir(parents=True)
    (g / "coupled.npz").write_bytes(b"x")
    ins = z.generated_inputs(out, ["Kp"])
    assert "Kp/coupled.npz" in ins
    I._jw(out, "W4b2z_E", dict(comparison=dict(state="incomplete"), facts=dict(valid=False)))
    I._jw(out, "W4b2z_E2", dict(comparison=dict(state="exceeds"), facts=dict(valid=True, clock="as predicted", M40=True, M43=True), inputs=ins))
    monkeypatch.setattr(z, "_summary_manifest", lambda out_: dict(pass_=True))
    z.stage_summary(out, log=quiet)
    S = json.load(open(os.path.join(out, "W4b2z_gates.json")))
    assert S["current"] is True and S["decision"]["row"] == "exceeds"
    for bad in ("manifest", "input"):
        o2 = str(tmp_path / f"o_{bad}")
        I._jw(o2, "W4b2z_B", dict(all_pass=True))
        I._jw(o2, "W4b2z_B2", dict(all_pass=True, provenance=prov))
        (tmp_path / f"o_{bad}" / "Kp").mkdir()
        (tmp_path / f"o_{bad}" / "Kp" / "coupled.npz").write_bytes(b"x")
        I._jw(o2, "W4b2z_E", dict(comparison=dict(state="incomplete"), facts=dict(valid=False)))
        I._jw(o2, "W4b2z_E2", dict(comparison=dict(state="exceeds"), facts=dict(valid=True, clock="as predicted", M40=True, M43=True),
                                    inputs=z.generated_inputs(o2, ["Kp"])))
        if bad == "manifest":
            monkeypatch.setattr(z, "_summary_manifest", lambda out_: dict(pass_=False, why=["1 files changed"]))
        else:
            monkeypatch.setattr(z, "_summary_manifest", lambda out_: dict(pass_=True))
            (tmp_path / f"o_{bad}" / "Kp" / "coupled.npz").write_bytes(b"y")
        z.stage_summary(o2, log=quiet)
        S = json.load(open(os.path.join(o2, "W4b2z_gates.json")))
        assert S["current"] is False and S["decision"]["complete_package"] is False and S["decision"]["row"].startswith("not current"), bad
        assert S["decision"]["historical"]["row"] == "exceeds"
    # EK: K''s V recomputed must equal E2's stored V
    o3 = str(tmp_path / "o3")
    I._jw(o3, "W4b2z_B2", dict(all_pass=True))
    I._jw(o3, "W4b2z_Kpp", dict(reached=[0.083328]))
    I._jw(o3, "W4b2z_M_Kpp", dict(not_read="synthetic"))
    I._jw(o3, "W4b2z_E2", dict(V=dict(valid=True)))
    Y = H._items("Kp", {kk: 0.0 for kk in H.KEYS})
    X = H._items("Kpp", {kk: 0.0 for kk in H.KEYS})
    monkeypatch.setattr(z, "_require_manifest", lambda out_, stage: dict(pass_=True))
    monkeypatch.setattr(z, "_shared", lambda: dict(keys=H.KEYS, R={}))
    part = lambda items, v: dict(P=dict(items=items, acc=H._acc(), m43=dict(pass_=True)), X={}, D=dict(pass_=True), M=None, V=(v, []), recs=[])
    monkeypatch.setattr(z, "_k_part", lambda out_, arm: part(X, True) if arm == "Kpp" else part(Y, False))
    monkeypatch.setattr(z, "_clock_of", lambda out_, arm, acc: dict(state="as predicted"))
    monkeypatch.setattr(z, "_facts", lambda *a, **kw: dict(valid=True))
    monkeypatch.setattr(z, "_kpp_desc", lambda Pq, keys: None)
    z.stage_EK(o3, log=quiet)
    EK = json.load(open(os.path.join(o3, "W4b2z_EK.json")))
    assert EK["tolK"]["state"] == "incomplete" and any("recomputed" in x for x in EK["tolK"]["why"])


def test_U16_the_scorer_reads_nonfinite_or_nonintegral_counts_as_unread():
    z = _z()
    B = dict(all_pass=True)
    for f in (dict(nni=float("nan")), dict(nni=10617.5), dict(nni="x")):
        P = z.score_predictions(B, _E(facts=_facts(**f)), _EK())
        assert P["P6"]["clauses"]["8,000-12,500"] is None
    E = _E(clock=dict(a=dict(state="agrees"), b=dict(state="holds"), p3=dict(steps=float("nan"), seed73=float("inf"), seed74=38)))
    P = z.score_predictions(B, E, _EK())
    assert P["P3"]["clauses"]["5,251 steps"] is None and P["P3"]["clauses"]["chunk-73 seed"] is None
    E = _E()
    E["reported"]["n_exceed_at"]["0.333316"] = float("nan")
    assert z.score_predictions(B, E, _EK())["P4"]["clauses"]["0.333316"] is None


def test_U17_the_dense_reading_needs_strict_M43_on_both_members():
    z = _z()
    zz = dict(m43_off=np.array([0, 3]), m43_t=np.array([0.0, 0.5, 1.0]), m43_V=np.zeros((3, 2)))
    assert z.dense_gated(zz, zz, (0,), 2, 2, True, True)["read"] is True
    for mx, my in ((False, True), (True, False), (None, True), (True, None)):
        r_ = z.dense_gated(zz, zz, (0,), 2, 2, mx, my)
        assert r_["read"] is False and any("M43" in x for x in r_["why"])
