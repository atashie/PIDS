"""W4b-3e (prereg docs/plans/2026-12-12-W4b-3e-capture-budget-prereg.md, amended §11 and §12): the driver's tests, written before the
code. The driver is `parflow/cases/w4b3e.py`. G4's calls; the budget-activity gate and the continuation census (§11-1, §11-5); A0a's
projection with `max_iter` normalized (§11-1); the decisive-flag reader (§12-2); P5's refinement-event count with its boundary (§11-4,
§12-3); the outcome classes and the frozen scoring (§11-3, §12-2); N32/N0's full replay comparator with the policy-specific schema and
the enumerated exemptions (§11-2, §12-1); the comparator inventory and the traced-input check (§12-4); the fallback seals. Synthetic data,
no ParFlow; the archive tests check structure only."""
import json
import os

import numpy as np
import pytest

from test_w4b_extensions import _ladder                                    # noqa: E402

SRCB = os.path.expanduser("~/parflow-runs/w4b3b_a3")
SRCD = os.path.expanduser("~/parflow-runs/w4b3d_a2")


def _m():
    _ladder()
    import w4b3e
    return w4b3e


def _need(*paths):
    for p_ in paths:
        if not os.path.exists(p_):
            pytest.skip(f"archive absent: {p_}")


def _w():
    _ladder()
    import w4b_ladder as w
    return w


# ---- synthetic streams ---------------------------------------------------------------------------------------------------------------------
def _it(k, attempt, it, r=0.5, cap=0.0, aid=None, depth=0, parent=None, t=0.1, dt=0.001, omega_out=None, lim="far:1:0"):
    rec = dict(k=k, attempt=attempt, it=it, t=t, dt=dt, resid_max=r, limiting=lim, m47=dict(cap_resid_m3=cap), omega_in=0.5,
               omega_out=omega_out, depth=depth, parent=parent, attempt_id=(k if aid is None else aid), host=dict(run_name=f"c{k:04d}p1a0"))
    return dict(event="iterate", rec=rec)


def _attempt(k, attempt, n, conv_at=None, flagged=False, aid=None, depth=0, parent=None, t=0.1, dt=0.001, commit=True, discard=None, last_cap=0.0,
             last_r=0.5):
    """An attempt's events: n evaluations (a finite outgoing weight on every one but the last), its accept and commit, or a discard."""
    ev = []
    for i in range(n):
        last = i == n - 1
        ev.append(_it(k, attempt, i, r=(last_r if last else 5.0), cap=(last_cap if last else 1e-5), aid=aid, depth=depth, parent=parent, t=t, dt=dt,
                      omega_out=(None if last else 0.6)))
    if discard:
        ev.append(dict(event="attempt_discard", k=k, attempt=attempt, attempt_id=(k if aid is None else aid), reason=discard))
        return ev
    if commit:
        ev.append(dict(event="accept", k=k, attempt=attempt, it=n - 1, t=t, dt=dt, flagged=flagged))
        ev.append(dict(event="chunk_commit", k=k, t=t, dt=dt, t_end=round(t + dt, 9), flagged=flagged, depth=depth, parent=parent,
                       attempt_id=(k if aid is None else aid)))
    return ev


def _write(d, events, end=True):
    w = _w()
    d.mkdir(parents=True, exist_ok=True)
    ev = [dict(event="header", schema=w.ITERATES_JSONL_SCHEMA, settings=dict(feedback=dict(max_iter=32, on_limit="refine", max_refine=2)))]
    ev += events
    if end:
        ev.append(dict(event="end", status="ok", stopped=None, n_records=0))
    (d / "iterates.jsonl").write_text("".join(json.dumps(e_) + "\n" for e_ in ev))
    return str(d / "iterates.jsonl")


# ==== F1: the calls (§1, §11-2) =============================================================================================================
def test_F1_G4_differs_from_G3_only_in_max_iter_and_the_flag_calls_are_W4b3ds():
    m = _m()
    for case in ("rc_clay_dry", "v8_open", "FOw"):
        g3, g4 = m.bb.g3r_kw(case, "L1"), m.g4_kw(case, "L1")
        assert m.d3.kw_diff(g3, g4) == {"feedback.max_iter"} and g3["feedback"]["max_iter"] == 8 and g4["feedback"]["max_iter"] == 32
    a0 = m.g4_a0a_kw()
    assert a0["schedule"] == m.b3.cid_schedule() and a0["feedback"]["max_iter"] == 32
    assert m.flag_kw(32) == m.d3.arm_kw("rc_clay_dry", "BM") and m.flag_kw(8) == m.d3.arm_kw("rc_clay_dry", "B0")


# ==== F2: budget activity and the continuation census (§11-1, §11-5) ========================================================================
def test_F2_activity_is_an_unconverged_eighth_that_continues(tmp_path):
    m = _m()
    quiet = _write(tmp_path / "q", _attempt(0, 0, 5) + _attempt(1, 0, 8))              # converged at the eighth: no activity
    assert m.budget_activity(quiet)["n"] == 0
    act = _write(tmp_path / "a", _attempt(0, 0, 5) + _attempt(1, 0, 10))
    A = m.budget_activity(act)
    assert A["n"] == 1 and A["attempts"][0][:3] == (1, 0, 10)
    cut = _attempt(0, 0, 8, commit=False)
    cut[7]["rec"]["omega_out"] = 0.7                                                      # killed after the eighth continued
    assert m.budget_activity(_write(tmp_path / "c", cut, end=False))["n"] == 1


def test_F2b_the_census_reports_each_continued_attempt(tmp_path):
    m = _m()
    ev = _attempt(0, 0, 12, discard="refine", aid=0) + _attempt(0, 1, 9, aid=1, depth=1, parent=0) + _attempt(1, 0, 4, aid=2)
    C = m.continuations(_write(tmp_path / "s", ev))
    got = {(x["attempt_id"], x["n"], x["disposition"]) for x in C}
    assert got == {(0, 12, "discarded"), (1, 9, "committed")}
    x = next(x for x in C if x["attempt_id"] == 0)
    assert x["at8"]["r"] == 5.0 and x["at8"]["E"] == 1e-5 and x["end"]["r"] == 0.5 and x["depth"] == 0


# ==== F3: the decisive flag (§12-2) ===========================================================================================================
def test_F3_a_booked_flag_is_decisive_only_with_its_accept_and_a_consistent_residual(tmp_path):
    m = _m()
    ok = _attempt(0, 0, 3) + _attempt(1, 0, 32, flagged=True, last_cap=5e-7)
    D = m.decisive_flags(_write(tmp_path / "ok", ok, end=False))
    assert [f["k"] for f in D["flags"]] == [1] and D["contradictions"] == [] and D["commits"] == 2
    bad = _attempt(0, 0, 3) + _attempt(1, 0, 32, flagged=True, last_cap=5e-8, last_r=0.5)   # flagged with R <= 1
    D2 = m.decisive_flags(_write(tmp_path / "bad", bad))
    assert D2["flags"] == [] and len(D2["contradictions"]) == 1
    noacc = [e_ for e_ in ok if not (e_["event"] == "accept" and e_["k"] == 1)]
    assert m.decisive_flags(_write(tmp_path / "noacc", noacc))["contradictions"]
    later = _attempt(0, 0, 32, flagged=True, last_cap=5e-7) + _attempt(1, 0, 3)              # an unflagged endpoint after an earlier flag
    assert [f["k"] for f in m.decisive_flags(_write(tmp_path / "later", later))["flags"]] == [0]


# ==== F4: P5's refinement events (§11-4, §12-3) ===============================================================================================
def test_F4_refinement_events_counted_by_attempt_start_with_the_boundary(tmp_path):
    m = _m()
    ev = (_attempt(0, 0, 32, discard="refine", aid=0, t=0.3147) + _attempt(0, 1, 32, discard="refine", aid=1, depth=1, parent=0, t=0.3147)
          + _attempt(0, 2, 3, aid=2, depth=2, parent=1, t=0.3147) + _attempt(1, 0, 32, discard="refine", aid=3, t=0.314793))
    R = m.refine_events(_write(tmp_path / "s", ev))
    assert R["valid"] is True and R["n"] == 3 and sorted(u for _a, u in R["events"]) == [314700, 314700, 314793]
    assert m.count_before(R, 314793) == 2                                                  # strictly before the boundary
    dup = ev + [dict(event="attempt_discard", k=0, attempt=0, attempt_id=0, reason="refine")]
    assert m.refine_events(_write(tmp_path / "d", dup))["valid"] is False
    orphan = ev + [dict(event="attempt_discard", k=9, attempt=0, attempt_id=99, reason="refine")]
    assert m.refine_events(_write(tmp_path / "o", orphan))["valid"] is False


def test_F4b_the_count_reconciles_with_the_refine_log(tmp_path):
    m = _m()
    ev = _attempt(0, 0, 32, discard="refine", aid=0, t=0.2) + _attempt(0, 1, 3, aid=1, depth=1, parent=0, t=0.2)
    s = _write(tmp_path / "s", ev)
    np.savez(tmp_path / "s" / "coupled.npz", refine_log=np.array(json.dumps([dict(t=0.2, depth=0, attempt_id=0, k=0)])))
    assert m.refine_events(s, str(tmp_path / "s" / "coupled.npz"))["valid"] is True
    np.savez(tmp_path / "s" / "coupled.npz", refine_log=np.array(json.dumps([dict(t=0.2, depth=0, attempt_id=0, k=0)] * 2)))
    assert m.refine_events(s, str(tmp_path / "s" / "coupled.npz"))["valid"] is False


# ==== F5: the frozen scoring (§11-3, §11-4, §12-2, §12-3) ======================================================================================
@pytest.mark.parametrize("name, inp, want", [
    ("P1", dict(A0a="pass", A0b="pass"), "hit"), ("P1", dict(A0a="pass", A0b="fail"), "miss"), ("P1", dict(A0a="pass", A0b="not read"), "unscored"),
    ("P2", dict(A3=dict(cls="complete", screen="pass", valid=True)), "hit"),
    ("P2", dict(A3=dict(cls="decisive", screen=None, valid=True)), "miss"),
    ("P2", dict(A3=dict(cls="model failure", screen=None, valid=True)), "miss"),
    ("P2", dict(A3=dict(cls="complete", screen="fail", valid=True)), "miss"),
    ("P2", dict(A3=dict(cls="censored", screen=None, valid=True)), "unscored"),
    ("P2", dict(A3=dict(cls="decisive", screen=None, valid=False)), "unscored"),
    ("P3", dict(A4=dict(cls="complete", screen="pass", valid=True), A2=dict(cls="complete", screen="pass", valid=True)), "hit"),
    ("P3", dict(A4=dict(cls="complete", screen="pass", valid=True), A2=dict(cls="decisive", screen=None, valid=True)), "miss"),
    ("P3", dict(A4=dict(cls="censored", screen=None, valid=True), A2=dict(cls="complete", screen="pass", valid=True)), "unscored"),
    ("P4", dict(A1=dict(cls="decisive", screen=None, valid=True)), "hit"), ("P4", dict(A1=dict(cls="complete", screen="fail", valid=True)), "hit"),
    ("P4", dict(A1=dict(cls="complete", screen="pass", valid=True)), "miss"), ("P4", dict(A1=dict(cls="censored", screen=None, valid=True)), "unscored"),
    ("P4", dict(A1=dict(cls="not available", screen=None, valid=True)), "unscored"),
    ("P5", dict(A2=dict(n=20, valid=True, covered=True), A3=dict(n=10, valid=True, covered=True)), "hit"),
    ("P5", dict(A2=dict(n=24, valid=True, covered=True), A3=dict(n=10, valid=True, covered=True)), "miss"),
    ("P5", dict(A2=dict(n=20, valid=True, covered=False), A3=dict(n=13, valid=True, covered=False)), "miss"),
    ("P5", dict(A2=dict(n=20, valid=True, covered=False), A3=dict(n=10, valid=True, covered=True)), "unscored"),
    ("P5", dict(A2=dict(n=30, valid=False, covered=True), A3=dict(n=10, valid=True, covered=True)), "unscored"),
])
def test_F5_the_frozen_scoring(name, inp, want):
    assert _m().score(name, inp) == want


# ==== F6: the outcome classes (§11-3, §12-2) ===================================================================================================
def test_F6_the_outcome_classes(tmp_path):
    m = _m()
    t_end = 0.103
    full = _write(tmp_path / "full", _attempt(0, 0, 3, t=0.1) + _attempt(1, 0, 3, t=0.101) + _attempt(2, 0, 3, t=0.102))
    flag = _write(tmp_path / "flag", _attempt(0, 0, 32, flagged=True, last_cap=5e-7, t=0.1), end=False)
    none = _write(tmp_path / "none", _attempt(0, 0, 3, t=0.1, commit=False), end=False)
    C = lambda rec, s: m.outcome_class(rec, s, t_end)                                      # noqa: E731
    assert C(dict(outcome="ran", stopped=None), full)["cls"] == "complete"
    assert C(dict(outcome="ran", stopped="flagged"), flag)["cls"] == "decisive"
    assert C(dict(outcome="censored (deadline)"), flag)["cls"] == "decisive"               # a flag recovered before the censoring
    assert C(dict(outcome="censored (deadline)"), none)["cls"] == "censored"
    assert C(dict(outcome="ran", stopped="disk: 15.0 GB free"), none)["cls"] == "censored"
    assert C(dict(outcome="ran", stopped="wall_cap"), none)["cls"] == "censored"
    assert C(dict(outcome="not attempted (allowance)"), None)["cls"] == "censored"
    assert C(dict(outcome="ran (infeasible)", failure_where="coupled"), none)["cls"] == "model failure"
    assert C(dict(outcome="ran (infeasible)", failure_where="control"), full)["cls"] == "not available"
    assert C(dict(outcome="error: RuntimeError('x')"), full)["cls"] == "crash" and C(None, None)["cls"] == "not attempted"
    bad = _write(tmp_path / "bad", _attempt(0, 0, 32, flagged=True, last_cap=5e-8, last_r=0.5, t=0.1), end=False)
    assert C(dict(outcome="ran", stopped="flagged"), bad)["valid"] is False                 # a contradictory flag is invalid evidence


# ==== F7: the A0a projection with max_iter normalized (§11-1) =================================================================================
def test_F7_the_projection_requires_32_then_normalizes_to_8(tmp_path, monkeypatch):
    m = _m()
    src = tmp_path / "A0a"
    src.mkdir()
    ev = _attempt(0, 0, 4)
    hdr = dict(event="header", schema=_w().ITERATES_JSONL_SCHEMA, settings=dict(feedback=dict(max_iter=32, on_limit="refine", max_refine=2), host_abort_rung=True))
    (src / "iterates.jsonl").write_text("".join(json.dumps(e_) + "\n" for e_ in [hdr] + ev))
    (src / "iterates.json").write_text(json.dumps(dict(feedback=dict(max_iter=32, on_limit="refine", max_refine=2), records=[])))

    def fake(s_, d_, call=None):                                                           # W4b-3b's projection, its own work elsewhere tested
        os.makedirs(d_)
        for f in ("iterates.jsonl", "iterates.json"):
            open(os.path.join(d_, f), "w").write(open(os.path.join(s_, f)).read())
        return dict(activity=dict(pass_=True, why=[]), dst=d_)
    monkeypatch.setattr(m.bb, "project_a0a", fake)
    call = dict(kw=dict(feedback=dict(max_iter=32)))
    P = m.project_a0a_e(str(src), str(tmp_path / "p"), call)
    assert P["activity"]["pass_"] is True
    h = json.loads(open(tmp_path / "p" / "iterates.jsonl").readline())
    assert h["settings"]["feedback"]["max_iter"] == 8 and json.load(open(tmp_path / "p" / "iterates.json"))["feedback"]["max_iter"] == 8
    P2 = m.project_a0a_e(str(src), str(tmp_path / "p2"), dict(kw=dict(feedback=dict(max_iter=8))))
    assert P2["activity"]["pass_"] is False                                                # the call must carry 32
    (src / "iterates.jsonl").write_text("".join(json.dumps(e_) + "\n" for e_ in [hdr] + _attempt(0, 0, 10)))
    assert m.project_a0a_e(str(src), str(tmp_path / "p3"), call)["activity"]["pass_"] is False   # budget activity fails A0


# ==== F8: N32/N0's replay comparator (§11-2, §12-1) ============================================================================================
def _replay(d, caller, src_dir, wall_s=1.0, wall_line="0.3161", path="/x/old", refine=False, extra_rec=None):
    w = _w()
    d.mkdir(parents=True, exist_ok=True)
    (d / "checkpoints").mkdir()
    ev = [dict(event="header", schema=w.ITERATES_JSONL_SCHEMA, created="2026-12-12T01:00:00", caller=caller, start=dict(src_dir=src_dir, t=0.1),
               settings=dict(feedback=dict(max_iter=32)))] + _attempt(0, 0, 2)
    if extra_rec:
        ev[1]["rec"].update(extra_rec)
    (d / "iterates.jsonl").write_text("".join(json.dumps(e_) + "\n" for e_ in ev))
    arr = dict(times=np.array([0.1, 0.101]), V_seg=np.zeros((2, 3)), ledger=np.array(json.dumps(dict(wall_s=wall_s, chunks=1, resid=1e-9))))
    if refine:
        arr["refine_log"] = np.array("[]")
    np.savez(d / "coupled.npz", **arr)
    for j in (1, 2):
        np.savez(d / "checkpoints" / f"c{j:04d}.npz", ck=np.array(dict(t=0.1 + 0.001 * (j - 1), V=np.zeros(3)), dtype=object))
    (d / "host_work_log.jsonl").write_text(json.dumps(dict(name="c0096p0a0", outcome="completed")) + "\n")
    (d / "c0096p0a0.pfidb").write_text("2\n4\nkey1\n1\nv\n4\nkey2\n1\nw\n")
    (d / "c0096p0a0.out.log").write_text(f"head\nRun Name: {path}/c0096p0a0\n  wall clock time   = {wall_line} seconds\n"
                                         f"  wall MFLOPS = 231.05 (7.3e+07)\nTotal Run Time: {wall_line} seconds\nsteps 12\n")
    (d / "c0096p0a0.out.pfmetadata").write_text(json.dumps(dict(file=f"{path}/c0096p0a0.out.perm_x.pfb", n=3)))
    (d / "c0096p0a0.out.press.00001.pfb").write_bytes(b"P1")
    return str(d)


def test_F8_the_replay_comparator_exempts_only_the_enumerated_fields(tmp_path):
    m = _m()
    old = _replay(tmp_path / "old", dict(prereg="a", run="BM_A3_102", arm="BM", root=102, quarter=104), "/x/old_src")
    new = _replay(tmp_path / "new", dict(prereg="b", run="N32", arm="N32", root=102, quarter=104), "/y/new_src", wall_s=9.0, wall_line="0.4", path="/y/new")
    assert m.replay_equal(new, old)["pass_"] is True
    assert m.replay_equal(_replay(tmp_path / "s1", dict(prereg="b", run="N32", arm="N32", root=102, quarter=104), "/y", extra_rec=dict(resid_max=9.9)),
                          old)["pass_"] is False                                            # a scientific field
    assert m.replay_equal(_replay(tmp_path / "s2", dict(prereg="b", run="N32", arm="N32", root=102, quarter=104, extra=1), "/y"), old)["pass_"] is False
    assert m.replay_equal(_replay(tmp_path / "s3", dict(prereg="b", run="N32", arm="N32", root=102, quarter=104), "/y", refine=True), old)["pass_"] is False
    s4 = _replay(tmp_path / "s4", dict(prereg="b", run="N32", arm="N32", root=102, quarter=104), "/y")
    open(os.path.join(s4, "c0096p0a0.out.log"), "a").write("steps 13\n")                 # a non-exempt log line
    assert m.replay_equal(s4, old)["pass_"] is False
    s5 = _replay(tmp_path / "s5", dict(prereg="b", run="N32", arm="N32", root=102, quarter=104), "/y")
    open(os.path.join(s5, "c0097p0a0.pfidb"), "w").write("0\n")                         # an unexpected file
    assert m.replay_equal(s5, old)["pass_"] is False
    s6 = _replay(tmp_path / "s6", dict(prereg="b", run="N32", arm="N32", root=102, quarter=104), "/y")
    os.remove(os.path.join(s6, "c0096p0a0.out.press.00001.pfb"))                         # a missing output
    assert m.replay_equal(s6, old)["pass_"] is False
    s7 = _replay(tmp_path / "s7", dict(prereg="b", run="N32", arm="N32", root=102, quarter=104), "/y")
    z_ = dict(np.load(os.path.join(s7, "coupled.npz"), allow_pickle=True))
    z_["ledger"] = np.array(json.dumps(dict(wall_s=1.0, chunks=1, resid=2e-9)))
    np.savez(os.path.join(s7, "coupled.npz"), **z_)
    assert m.replay_equal(s7, old)["pass_"] is False                                       # the ledger beyond its wall time


def test_F8b_the_flag_policy_schema_requires_the_refinement_exports_absent(tmp_path):
    m = _m()
    a = _replay(tmp_path / "a", dict(prereg="a", run="r", arm="x", root=102, quarter=104), "/x", refine=True)
    b = _replay(tmp_path / "b", dict(prereg="b", run="r", arm="x", root=102, quarter=104), "/x", refine=True)
    assert m.replay_equal(a, b)["pass_"] is False                                          # present on both sides: refused under flag policy


# ==== F9: the inventory and the traced inputs (§12-4) =========================================================================================
def test_F9_a_missing_mandatory_input_fails_and_an_untracked_input_is_named(tmp_path):
    m = _m()
    f1, f2 = tmp_path / "a.json", tmp_path / "b.json"
    f1.write_text("{}")
    I = m.inventory_check([str(f1), str(f2)])
    assert I["pass_"] is False and str(f2) in I["missing"][0]
    f2.write_text("{}")
    assert m.inventory_check([str(f1), str(f2)])["pass_"] is True
    out = tmp_path / "out"
    out.mkdir()
    T = m.traced_check({str(f1): "x", str(out / "W4b3e_A3.json"): "y", "/elsewhere/z.npz": "w"}, inventory=[str(f1), str(f2)], out=str(out), sources=[])
    assert T["pass_"] is False and T["untracked"] == ["/elsewhere/z.npz"]


# ==== F10: the fallback records sealed (§11-8, §12-2) =========================================================================================
def test_F10_a_fallback_record_and_its_partial_inventory_are_sealed(tmp_path, monkeypatch):
    m = _m()
    out = str(tmp_path / "out")
    os.makedirs(os.path.join(out, "A3"))
    os.makedirs(os.path.join(out, "A3_ctl"))
    open(os.path.join(out, "A3", "iterates.jsonl"), "w").write("{}\n")
    monkeypatch.setattr(m.d, "power_gate", lambda dev, log=None: dict(source="AC"))
    monkeypatch.setattr(m.d, "launch", lambda cmd, dl, **k: dict(rc=-15, killed=True, wall_s=5.0))
    m._launch_child(out, "A3", "child", 100.0, 1000.0, 0.0, None, log=lambda *_: None)
    assert m._load(out, m._key("A3"))["outcome"] == "censored (deadline)" and m.verify_run(out, "A3")["pass_"] is True
    assert any("A3_ctl" in p_ or "/A3/" in p_ for p_ in m._load(out, m._key("seal_A3"))["files"])
    assert m._launch_child(out, "A4", "child", 100.0, 1000.0, 1000.0, None, log=lambda *_: None) is None
    assert m._load(out, m._key("A4"))["outcome"] == "not attempted (allowance)" and m.verify_run(out, "A4")["pass_"] is True


# ==== F11: the archive's structure (skips without the archives) ===============================================================================
def test_F11_the_N_gate_sources_and_P5s_baselines():
    m = _m()
    _need(os.path.join(SRCD, "BM_A3_102", "iterates.jsonl"), os.path.join(SRCB, "A3", "iterates.jsonl"))
    for r_ in ("BM_A3_102", "B0_A3_102"):
        assert not {"refine_log", "refine_depths"} & set(np.load(os.path.join(SRCD, r_, "coupled.npz"), allow_pickle=True).files)
    for arm, n in (("A2", 24), ("A3", 13)):
        R = m.refine_events(os.path.join(SRCB, arm, "iterates.jsonl"), os.path.join(SRCB, arm, "coupled.npz"))
        assert R["valid"] is True and R["n"] == n
    R3 = m.refine_events(os.path.join(SRCB, "A3", "iterates.jsonl"))
    assert m.count_before(R3, m.BOUNDARY_UNITS) == 13 and m.P5_BASE == dict(A2=24, A3=13)


def test_F8c_checkpoints_with_tuple_keys_and_arrays_compare(tmp_path):
    """The real checkpoints hold dictionaries keyed by cell tuples (the dry check on W4b-3d's replays found the comparator could not
    serialize them)."""
    m = _m()
    a = _replay(tmp_path / "a", dict(prereg="a", run="r", arm="x", root=102, quarter=104), "/x")
    b = _replay(tmp_path / "b", dict(prereg="b", run="r", arm="x", root=102, quarter=104), "/y")
    for d_, v in ((a, 1.0), (b, 1.0)):
        np.savez(os.path.join(d_, "checkpoints", "c0001.npz"), ck=np.array(dict(t=0.1, removed_prev={(0, 5): np.array([v, 2.0])}), dtype=object))
    assert m.replay_equal(a, b)["pass_"] is True
    np.savez(os.path.join(b, "checkpoints", "c0001.npz"), ck=np.array(dict(t=0.1, removed_prev={(0, 5): np.array([1.5, 2.0])}), dtype=object))
    assert m.replay_equal(a, b)["pass_"] is False


def test_F8d_the_timing_table_is_compared_without_its_time_and_rate_columns(tmp_path):
    """ParFlow's .out.timing.csv: the timer names and FLOP counts are compared, the wall-clock time and the MFLOPS rate are exempt (the dry
    check on W4b-3d's replays found it the one native file that differs between B0 and BM on their shared launches)."""
    m = _m()
    a = _replay(tmp_path / "a", dict(prereg="a", run="r", arm="x", root=102, quarter=104), "/x")
    b = _replay(tmp_path / "b", dict(prereg="b", run="r", arm="x", root=102, quarter=104), "/y")
    hdr = "Timer,Time (s),MFLOPS (mops/s),FLOP (op)\n"
    open(os.path.join(a, "c0096p0a0.out.timing.csv"), "w").write(hdr + "Solver,0.316100,231.05,7.30371e+07\n")
    open(os.path.join(b, "c0096p0a0.out.timing.csv"), "w").write(hdr + "Solver,0.317800,229.82,7.30371e+07\n")
    assert m.replay_equal(a, b)["pass_"] is True
    open(os.path.join(b, "c0096p0a0.out.timing.csv"), "w").write(hdr + "Solver,0.317800,229.82,7.31000e+07\n")
    assert m.replay_equal(a, b)["pass_"] is False
