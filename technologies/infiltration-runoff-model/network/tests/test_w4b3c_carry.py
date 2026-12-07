"""W4b-3c (prereg docs/plans/2026-12-07-W4b-3c-late-flags-prereg.md §6, §11-12, §12-5): W4b-3b's carry-forward fixes, written before the
code (W4b-3b record §11). (b) M51 refuses a deck with validation errors, and an exit it re-raises carries its deck and its evidence;
`classify_failure` reads only that deck and never calls an ineligible exit 'infeasible'. (f) the host's durable work log with attempt ids,
the full checkpoint metadata, `flag_run` refreshed before the final checkpoint, and the discarded attempt's M40 marches in its
`attempt_discard` event. On W4b-3b's fake native run and pieced ponding mock host, no ParFlow."""
import json
import os

import numpy as np
import pytest

from test_w4b1d_stability import _chain                                   # noqa: E402
from test_w4b2g_coupler import r_c, _make, DT                              # noqa: E402,F401
from test_w4b3b_host import _host, DT as DTH                               # noqa: E402
from test_w4b3b_coupler import FB, FBR, _window                            # noqa: E402
from test_w4b_extensions import _ladder                                    # noqa: E402


# ==== (b) M51: validation errors, deck-tagged exits, classify_failure =======================================================================
def test_b1_a_deck_with_validation_errors_is_refused_before_it_runs(monkeypatch, tmp_path):
    host, nv, cfg, top, src, ph = _host(monkeypatch, tmp_path, abort_rung=True, vfail={"c0004p0a0": 2})
    with pytest.raises(RuntimeError, match="validation error"):
        host.run_chunk(DTH, top, src)
    assert nv.skip == [] and host.rows == [] and host.caught_aborts == []
    assert [(x["name"], x["outcome"]) for x in host.work_log] == [("c0004p0a0", "invalid")]


@pytest.mark.parametrize("abort_rung", [False, True])
def test_b2_a_re_raised_exit_carries_its_deck_and_under_M51_its_evidence(monkeypatch, tmp_path, abort_rung):
    host, nv, cfg, top, src, ph = _host(monkeypatch, tmp_path, abort_rung=abort_rung, aborts={"c0004p0a0"}, codes={"c0004p0a0": 2})
    with pytest.raises(SystemExit) as ei:
        host.run_chunk(DTH, top, src)
    assert ei.value.pf_deck == "c0004p0a0"
    if abort_rung:
        assert ei.value.m51["eligible"] is False and ei.value.m51["code"] == 2
        assert [(x["name"], x["outcome"]) for x in host.work_log] == [("c0004p0a0", "raised")]
    else:
        assert not hasattr(ei.value, "m51")


def _outs(wd, lines):
    os.makedirs(wd, exist_ok=True)
    for nm, txt in lines.items():
        with open(os.path.join(wd, nm + ".out.txt"), "w") as fh:
            fh.write(txt)


def test_b3_classify_failure_reads_the_tagged_deck_only_and_never_calls_an_ineligible_exit_infeasible(tmp_path):
    w = _ladder()                                                              # noqa: F841
    import w4b3 as b3
    wd = str(tmp_path / "run")
    _outs(wd, {"c0020p0a0": "Time step failed\n", "c0020r1p0a3d1": "Node 0: x\n"})
    untagged = SystemExit(1)
    assert b3.classify_failure(untagged, wd)["kind"] == "infeasible"          # W4b-3's rule for an untagged exit stays
    tagged = SystemExit(1)
    tagged.pf_deck = "c0020r1p0a3d1"
    got = b3.classify_failure(tagged, wd)
    assert got["kind"] == "crash" and got.get("deck") == "c0020r1p0a3d1"       # another deck's failure line does not count
    tagged2 = SystemExit(1)
    tagged2.pf_deck = "c0020p0a0"
    assert b3.classify_failure(tagged2, wd)["kind"] == "infeasible"
    inel = SystemExit(1)
    inel.pf_deck, inel.m51 = "c0020p0a0", dict(eligible=False, code=1)
    got = b3.classify_failure(inel, wd)
    assert got["kind"] == "crash" and "M51" in got["why"]                      # explicitly ineligible: never infeasible
    assert b3.classify_failure(RuntimeError("c0004p0a0: 2 validation errors (M51 refuses the deck)"), wd)["kind"] == "crash"


# ==== (f) the host's durable work log with attempt ids ======================================================================================
def test_f1_the_work_log_is_written_launch_by_launch_with_the_attempt_id(monkeypatch, tmp_path):
    host, nv, cfg, top, src, ph = _host(monkeypatch, tmp_path, abort_rung=True, aborts={"c0004p0a0"})
    host.attempt_id = 7
    host.run_chunk(DTH, top, src)
    p_ = os.path.join(str(tmp_path), "host_work_log.jsonl")
    lines = [json.loads(x) for x in open(p_).read().splitlines()]
    assert [(x["name"], x["outcome"], x["attempt_id"]) for x in lines] == [(y["name"], y["outcome"], 7) for y in host.work_log]
    assert all(y["attempt_id"] == 7 for y in host.work_log)
    host2, nv2, cfg2, top2, src2, ph2 = _host(monkeypatch, tmp_path / "x", abort_rung=True, aborts={"c0004p0a0"}, codes={"c0004p0a0": 2})
    with pytest.raises(SystemExit):
        host2.run_chunk(DTH, top2, src2)
    got = [json.loads(x) for x in open(os.path.join(str(tmp_path / "x"), "host_work_log.jsonl")).read().splitlines()]
    assert [(x["name"], x["outcome"]) for x in got] == [("c0004p0a0", "raised")]   # the history survives the exception


def test_f1b_without_the_option_no_work_log_file_is_written(monkeypatch, tmp_path):
    host, nv, cfg, top, src, ph = _host(monkeypatch, tmp_path)
    host.run_chunk(DTH, top, src)
    assert not os.path.exists(os.path.join(str(tmp_path), "host_work_log.jsonl"))


# ==== (f) the coupler: checkpoint metadata, the final flag run, the discarded marches, the host's attempt id =================================
def _g3c(r_c, fb, n_chunks=6, inject=None, final_checkpoint=False, **kw):
    seen = []

    def make(cfg):
        h = _make(r_c, m=2)(cfg)
        real = h.run_chunk

        def run_chunk(*a, **k):
            seen.append(getattr(h, "attempt_id", "unset"))
            return real(*a, **k)
        h.run_chunk = run_chunk
        return h
    c, net, cfg, host = _chain("pad", "loam", 0.25, 0.21, host=make, feedback=fb, archive_iterates=True, native_handoff="same",
                               drain_pieces=2, drain_mode="refresh", **kw)
    c.dt_h = DT
    events, cks = [], {}
    c.iterate_sink = events.append
    if inject is not None:
        real = c._fb_iterate

        def wrapped(dt, r, V, inflow, V_mid, Psi, fb_host, q_hat, cells_all, on_fail=None):
            x = real(dt, r, V, inflow, V_mid, Psi, fb_host, q_hat, cells_all, on_fail=on_fail)
            if inject(c.host.t, dt):
                x = dict(x)
                x["rvec"] = np.abs(np.asarray(x["rvec"], float)) * 1e6 + 1e3
            return x
        c._fb_iterate = wrapped
    res = c.run(t_end=n_chunks * DT, rain=lambda t: 0.0, on_chunk_start=lambda k, ck: cks.__setitem__(k, ck), final_checkpoint=final_checkpoint)
    return c, res, events, cks, seen


def test_f2_the_final_checkpoint_holds_the_run_of_flags_at_the_end(r_c):
    c, a, ev, cks, seen = _g3c(r_c, FBR, inject=_window(5, 6, 0.0), final_checkpoint=True)
    n = max(cks)
    tail = 0
    for x in reversed(list(a.fb_flag[1:])):
        if not x:
            break
        tail += 1
    assert tail == 4 and cks[n]["refine_meta"]["flag_run"] == tail          # the last chunk's four quarters, all flagged


def test_f3_the_checkpoint_names_the_interval_about_to_run(r_c):
    c, a, ev, cks, seen = _g3c(r_c, FBR, inject=_window(2, 3, 0.75))
    m2, m3 = cks[2]["refine_meta"], cks[3]["refine_meta"]
    assert m2["next"] == dict(depth=0, parent=None, attempt_id=m2["next_id"])  # a parent about to run
    q = m3["queue"][0]
    assert m3["next"] == dict(depth=q[1], parent=q[2], attempt_id=m3["next_id"])   # the forced second child about to run
    assert q[1] == 1 and isinstance(q[2], int)


def test_f4_a_discarded_attempt_carries_its_M40_marches(r_c):
    c, a, ev, cks, seen = _g3c(r_c, FBR, inject=_window(2, 3, 0.75), substep_record=True)
    disc = [e for e in ev if e["event"] == "attempt_discard"]
    o = c.m40_arrays()["m40_other"]
    assert len(disc) == 1 and disc[0]["m40_n_acc"] > 0 and disc[0]["m40_n_acc"] == o[:, -2].sum() and disc[0]["m40_n_fail"] == o[:, -1].sum()


def test_f5_the_host_runs_each_evaluation_under_its_attempt_id(r_c):
    c, a, ev, cks, seen = _g3c(r_c, FBR, inject=_window(2, 3, 0.75))
    ids = [r_["attempt_id"] for r_ in c.fb_iterates]
    assert seen and set(seen) == set(ids) and "unset" not in seen and None not in seen
    c2, a2, ev2, cks2, seen2 = _g3c(r_c, FB)
    assert set(seen2) <= {None, "unset"}                                     # outside refine: no attempt ids


# ==== (h) the full transaction on the RC chain, refined by the capture alone ================================================================
HOST_SCI = ("press", "pond", "removed", "Q", "t")                       # the PolicyPieced mock's snapshot (n_chunk is its call counter)
CK_SKIP = ("refine_meta", "host")


def _same(a_, b_):
    if isinstance(a_, dict) and isinstance(b_, dict):
        return set(a_) == set(b_) and all(_same(a_[k_], b_[k_]) for k_ in a_)
    if isinstance(a_, (list, tuple)) and isinstance(b_, (list, tuple)):
        return len(a_) == len(b_) and all(_same(x, y) for x, y in zip(a_, b_))
    if isinstance(a_, np.ndarray) or isinstance(b_, np.ndarray):
        return np.array_equal(np.asarray(a_), np.asarray(b_))
    return a_ == b_


def _rc(r_c, fb_change, schedule=None, inject=None, n_chunks=4):
    _ladder()
    import w4b3 as b3
    from test_w4b2g_coupler import PolicyPieced
    w = b3.w
    sp = b3.case_spec("rc_loam_dry")
    cfg = sp["cfg"]
    host = PolicyPieced(cfg, 3.0, r_c=r_c, kernel_cols=(5, 6, 7), ring_cols=(4, 8), q_on=(lambda t: 3.0 if t < 2 / 48 - 1e-12 else 0.0), m=2,
                        p_end=-1.0)
    kw = b3.coupler_kw(b3.g2r_kw("rc_loam_dry", "L1"))
    kw.update(elevation=False, submodel_dt_frac=1 / 8)
    kw["feedback"] = dict(kw["feedback"], **fb_change)
    saved = w.N_SUB
    w.N_SUB = 24
    try:
        c, net, info, rain, dd = w.coupler_for(cfg, "rc", sp["S_eff"], host, **kw)
    finally:
        w.N_SUB = saved
    c.dt_h_fn, c.dt_h, c.adaptive_ratio = None, 1 / 48, None
    if inject is not None:                                                     # the capture alone never converges on the chosen attempts
        real = c._m47_books

        def m47b(dt, hs, captured, A, carry):
            R, tg, rec = real(dt, hs, captured, A, carry)
            if inject(c.host.t, dt):
                rec = dict(rec, cap_resid_m3=1e-4, cap_resid_scaled=1e3, converged_capture=False)
            return R, tg, rec
        c._m47_books = m47b
    cks = {}
    res = c.run(t_end=n_chunks / 48, rain=lambda t: 0.0, schedule=schedule, on_chunk_start=lambda k_, ck: cks.__setitem__(k_, ck))
    return c, res, cks, info


def test_h2_a_capture_only_refinement_on_the_drywell_chain_equals_its_prescribed_sub_chunks(r_c):
    dt_ = 1 / 48
    inj = lambda t_host, d: (2 * dt_ + 1e-12 < t_host <= 3 * dt_ + 1e-12) and d > 0.75 * dt_   # noqa: E731
    c, a, cka, info = _rc(r_c, dict(on_limit="refine", max_refine=2), inject=inj)
    inj = [x for x in c.refine_log if abs(x["t"] - 2 * dt_) <= 1e-9 and x["depth"] == 0]   # the mock also refines on its own elsewhere
    assert info["drywells"] and len(inj) == 1
    par = [r_ for r_ in c.fb_iterates if r_.get("attempt_id") == inj[0]["attempt_id"]]
    assert len(par) == 8 and par[-1]["resid_max"] <= 1.0                     # the heads converged: the capture alone refined it
    ret = sorted((r_ for r_ in c.fb_iterates if r_.get("retained")), key=lambda r_: (r_["t"], r_["k"]))
    sched = [float(r_["dt"]) for r_ in ret]                                 # the attempts' own lengths (a diff of the clock differs by an ulp)
    c2, b, ckb, _i = _rc(r_c, dict(on_limit="flag"), schedule=sched)
    assert len(a.times) == len(b.times) > 5
    SCI = ("times", "V_seg", "seg_carry", "seg_delivered", "seg_capture", "exchange_rate", "fb_flag", "fb_resid", "fb_iters", "outlet_vol",
           "network_inflow")
    assert [f for f in SCI if not np.array_equal(np.asarray(getattr(a, f)), np.asarray(getattr(b, f)))] == []
    assert sorted(cka) == sorted(ckb)
    for k_ in cka:                                                            # every chunk-start state: the transaction left nothing behind
        x, y = cka[k_], ckb[k_]
        assert set(x) - {"refine_meta"} == set(y) and all(_same(x[f], y[f]) for f in y if f not in CK_SKIP), k_
        assert all(f in x["host"] for f in HOST_SCI) and all(_same(x["host"][f], y["host"][f]) for f in HOST_SCI), k_
        assert _same(x["dw_E"], y["dw_E"]) and _same(x["dry"], y["dry"]) and _same(x.get("carry"), y.get("carry")), k_
