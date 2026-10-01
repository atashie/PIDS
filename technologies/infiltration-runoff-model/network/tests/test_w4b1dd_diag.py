"""W4b-1d-diag (prereg 2026-09-30 §4): M17 the per-iterate archive, M18 the checkpoint / replay, the hold_rate and
schedule options, the classification rule of §2.4 and the evaluator's clauses -- on the responding mock host, no ParFlow."""
import numpy as np
import pytest

from pids_network.sidecar.coupler import Coupler                      # noqa: F401
from test_w4b_extensions import _ladder, ROWS_SEG                     # noqa: E402
from test_w4b1d_stability import RespondingHost, _chain, _calibrate_g  # noqa: E402


def _diag():
    _ladder()
    import w4b1dd_diag as dg
    return dg


@pytest.fixture(scope="module")
def r_c():
    g, net0, cfg0 = _calibrate_g()
    r = np.zeros(cfg0.ny)
    for k, rows in enumerate(ROWS_SEG["pad"]):
        for j in rows:
            r[j] = 2.0 / max(float(g[k]), 1e-9)
    return r


def _run(r_c, feedback, n_chunks=8, start=None, t_end=None, schedule=None, on_chunk_start=None, **kw):
    make = lambda cfg: RespondingHost(cfg, 0.25, r_c=r_c, kernel_cols=(5, 6, 7), ring_cols=(4, 8))
    c, net, cfg, host = _chain("pad", "loam", 0.25, 0.21, host=make, feedback=feedback, **kw)
    c.dt_h = 1 / 48
    V0 = None if start is not None else np.array([seg.V_of_h(seg.z_bed + seg.D - 0.25 + 0.02) for seg in net.segments])
    res = c.run(t_end=(n_chunks / 48 if t_end is None else t_end), rain=lambda t: 0.0, V0=V0, start=start, schedule=schedule,
                on_chunk_start=on_chunk_start)
    return c, net, host, res


# ---- (i) the archive's identities (prereg §3 A1) ------------------------------------------------------------------
def test_M17_the_archive_holds_every_iterate_of_every_attempt_and_the_retained_records_reproduce_the_series(r_c):
    dg = _diag()
    c, net, host, res = _run(r_c, dict(host=True), n_chunks=8, archive_iterates=True)
    rec = c.fb_iterates
    assert len(rec) == int((1 + res.fb_host_restores[1:]).sum()) == len(res.times) - 1 + int(res.fb_host_restores[1:].sum())
    a1 = dg.gate_A1(rec, res.fb_iters, res.fb_resid, res.fb_host_restores, res.fb_halvings, res.fb_flag, c.fb_log, max_iter=8)
    assert a1["pass_"], a1
    assert sum(1 for r in rec if r["retained"]) == len(res.times) - 1
    assert len(c.fb_iterates_names) == net.n + sum(np.atleast_1d(v).size for v in rec[0]["Psi_in"].values())
    assert rec[0]["omega_in"] is None and all(r["host"]["run_name"] is None for r in rec)      # the mock has no rows
    # a flagged run: discarded attempts carry exactly max_iter records and the retained history equals fb_log's
    c2, net2, host2, res2 = _run(r_c, dict(host=True, tol_p=1e-9, max_iter=3, max_halvings=1), n_chunks=3, archive_iterates=True)
    assert res2.fb_flag[1:].sum() >= 1 and res2.fb_halvings[1:].sum() >= 1
    a1b = dg.gate_A1(c2.fb_iterates, res2.fb_iters, res2.fb_resid, res2.fb_host_restores, res2.fb_halvings, res2.fb_flag, c2.fb_log, max_iter=3)
    assert a1b["pass_"], a1b
    by = dg.records_by_row(c2.fb_iterates)
    for i, atts in by.items():
        for a in range(max(atts)):
            assert len(atts[a]) == 3
    # the identity fails when a record is dropped
    bad = dg.gate_A1(c2.fb_iterates[:-1], res2.fb_iters, res2.fb_resid, res2.fb_host_restores, res2.fb_halvings, res2.fb_flag, c2.fb_log, max_iter=3)
    assert not bad["pass_"]


# ---- (ii) the checkpoint replays bit-for-bit on the mock (prereg §3 R1) --------------------------------------------
def test_M18_a_checkpoint_replays_the_rest_of_the_run_to_1e12_on_a_fresh_chain(r_c):
    dg = _diag()
    cks = {}
    c, net, host, res = _run(r_c, dict(host=True), n_chunks=12, archive_iterates=True, on_chunk_start=lambda k, ck: cks.__setitem__(k, ck))
    assert sorted(cks) == list(range(12)) and cks[4]["t"] == pytest.approx(res.times[4], abs=0) and cks[4]["host_k"] is None
    c2, net2, host2, res2 = _run(r_c, dict(host=True), start=cks[4], t_end=12 / 48, archive_iterates=True)
    z_ref = dict(times=res.times, V_seg=res.V_seg, exchange_wet=res.exchange_wet, network_inflow=res.network_inflow, fb_resid=res.fb_resid,
                 fb_iters=res.fb_iters, fb_halvings=res.fb_halvings, fb_host_restores=res.fb_host_restores, fb_flag=res.fb_flag)
    z_new = dict(times=res2.times, V_seg=res2.V_seg, exchange_wet=res2.exchange_wet, network_inflow=res2.network_inflow, fb_resid=res2.fb_resid,
                 fb_iters=res2.fb_iters, fb_halvings=res2.fb_halvings, fb_host_restores=res2.fb_host_restores, fb_flag=res2.fb_flag)
    assert res2.times[0] == res.times[4] and len(res2.times) == 9
    sm = dg.series_match(z_ref, z_new, np.arange(5, 13), np.arange(1, 9))
    assert sm["pass_"], sm
    im = dg.iterates_match(c.fb_iterates, c2.fb_iterates, list(range(5, 13)), 4)
    assert im["pass_"] and im["compared"] == sum(1 for r in c.fb_iterates if r["k"] >= 4), im
    L = res2.ledger
    assert L["pending0"] == pytest.approx(sum(cks[4]["removed_prev"].values()), abs=0)
    # prereg §7 deviation 6: a replay's ledger books the WINDOW's runoff, not the host's cumulative meter
    make = lambda cfg: RespondingHost(cfg, 0.25, r_c=r_c, kernel_cols=(5, 6, 7), ring_cols=(4, 8))
    c4, net4, cfg4, host4 = _chain("pad", "loam", 0.25, 0.21, host=make, feedback=dict(host=True))
    c4.dt_h = 1 / 48
    host4.runoff_out, host4.subsurf_out = 1.0, 0.5                                   # the mock's restore leaves these meters alone
    res4 = c4.run(t_end=12 / 48, rain=lambda t: 0.0, start=cks[4])
    assert res4.ledger["runoff_out"] == 0.0 and res4.ledger["subsurf_out"] == 0.0 and abs(res4.ledger["resid"] - res2.ledger["resid"]) <= 1e-15
    # the replay starting elsewhere does not match (the clause discriminates)
    c3, net3, host3, res3 = _run(r_c, dict(host=True), start=cks[3], t_end=12 / 48)
    z3 = dict(z_new, times=res3.times, V_seg=res3.V_seg, exchange_wet=res3.exchange_wet, network_inflow=res3.network_inflow, fb_resid=res3.fb_resid,
              fb_iters=res3.fb_iters, fb_halvings=res3.fb_halvings, fb_host_restores=res3.fb_host_restores, fb_flag=res3.fb_flag)
    assert not dg.series_match(z_ref, z3, np.arange(5, 13), np.arange(1, 9))["pass_"]


# ---- (iii) hold_rate delivers the pending at the first attempt's rate and carries the rest (prereg §2.2) -------------
def test_hold_rate_halving_delivers_the_first_attempt_rate_and_carries_the_remainder_with_the_ledger_closed(r_c):
    cks = {}
    _run(r_c, dict(host=True), n_chunks=3, on_chunk_start=lambda k, ck: cks.__setitem__(k, ck))
    ck = cks[2]
    ck["removed_prev"] = {sid: 0.001 for sid in ck["removed_prev"]}                # a pending volume, 1 L per segment (no overflow: the mock drops returns)
    n_pend = len(ck["removed_prev"])
    out = {}
    for rule in ("registered", "hold_rate"):
        fb = dict(host=True, tol_p=1e-12, max_iter=1, on_limit="halve", max_halvings=2, halving=rule)
        cks2 = {}                                                                    # the pending after chunk 1 = chunk 2's checkpoint
        c, net, host, res = _run(r_c, fb, start=dict(ck, removed_prev=dict(ck["removed_prev"])), t_end=ck["t"] + 1 / 48,
                                 on_chunk_start=lambda k, ck2: cks2.__setitem__(k, ck2))
        assert res.fb_halvings[1] == 2 and bool(res.fb_flag[1]) and res.times[1] - res.times[0] == pytest.approx(1 / 48 / 4, rel=1e-9)
        L = res.ledger                                                               # the run goes on to t_end: the remainder is delivered later
        moved = abs(L["exchange"]) + abs(L["Q_outlet"]) + L["pending0"]
        assert L["return"] == 0.0, (rule, L)
        assert abs(L["resid"] - L["exchange"]) <= 1e-9 * max(moved, 1e-9), (rule, L)
        out[rule] = (float(res.network_inflow[1]), float(sum(cks2[1]["removed_prev"].values())), L["pending0"], L["pending"])
    assert out["registered"][0] == pytest.approx(0.001 * n_pend, rel=1e-12) and out["registered"][1] == pytest.approx(0.0, abs=1e-15)
    assert out["hold_rate"][0] == pytest.approx(0.001 * n_pend / 4, rel=1e-12) and out["hold_rate"][1] == pytest.approx(0.00075 * n_pend, rel=1e-12)
    assert out["hold_rate"][2] == out["registered"][2] == pytest.approx(0.001 * n_pend, rel=1e-12)
    assert out["registered"][3] == 0.0 and out["hold_rate"][3] == 0.0                # everything delivered by the run's end (no capture on the mock)


# ---- (iv) the forced schedule (prereg §2.2) ----------------------------------------------------------------------
def test_schedule_forces_the_chunk_lengths_and_rejects_a_non_tiling_schedule_or_halving(r_c):
    c, net, host, res = _run(r_c, dict(host=True, on_limit="flag"), t_end=4 / 48, schedule=[1 / 48, 1 / 96, 1 / 96, 2 / 48])
    assert np.allclose(np.diff(res.times), [1 / 48, 1 / 96, 1 / 96, 2 / 48], rtol=0, atol=1e-15) and len(res.times) == 5
    with pytest.raises(ValueError):
        _run(r_c, dict(host=True, on_limit="flag"), t_end=4 / 48, schedule=[1 / 48] * 3)
    with pytest.raises(ValueError):
        _run(r_c, dict(host=True, on_limit="halve"), t_end=4 / 48, schedule=[1 / 48] * 4)
    with pytest.raises(ValueError):                                                  # start= and V0= exclusive
        c.run(t_end=1 / 48, rain=lambda t: 0.0, V0=np.zeros(net.n), start=dict(t=0.0))


# ---- (v) the classification rule of §2.4 on the archived histories (prereg §7 deviation 1) ----------------------------
def test_the_classification_rule_reads_the_four_archived_histories_and_synthetic_ones():
    dg = _diag()
    assert {k: dg.classify(v) for k, v in dg.ARCHIVED_HISTORIES.items()} == {19: "converging", 21: "chattering", 22: "converging", 254: "chattering"}
    assert {k: dg.sign_changes(v) for k, v in dg.ARCHIVED_HISTORIES.items()} == {19: 4, 21: 3, 22: 4, 254: 3}
    assert dg.classify([5.0, 4.0, 3.9, 3.8]) == "stalled"
    assert dg.classify([10.0, 20.0, 5.0]) == "converging"
    assert dg.classify([10.0, 3.0, 8.0]) == "irregular"
    assert dg.classify([1.5, 1.4, 0.9]) == "irregular"           # the last is the minimum but not <= half the first
    assert dg.classify([]) == "empty"


# ---- (vi) the evaluator's clauses on synthetic inputs (prereg §3) --------------------------------------------------------
def test_the_evaluator_clauses_T1_and_series_match_on_synthetic_inputs():
    dg = _diag()
    b0 = dict(exchange_m3=0.01, capture_m3=0.05, spill_m3=0.011, runoff_m3=0.2)
    assert dg.gate_T1(b0, dict(b0, exchange_m3=0.01 + 5e-5), True)["status"] == "PASS"
    t = dg.gate_T1(b0, dict(b0, runoff_m3=0.2 + 2e-4), True)
    assert t["status"] == "FAIL" and not t["within"]["runoff_m3"] and t["within"]["exchange_m3"]
    t = dg.gate_T1(b0, dict(b0), False)
    assert t["status"] == "FAIL-INCOMPLETE" and not t["pass_"] and all(t["within"].values())
    rng = np.random.default_rng(0)
    times = np.cumsum(np.r_[0.0, np.full(6, 1 / 48)])
    ref = dict(times=times, V_seg=rng.random((7, 3)), exchange_wet=rng.random(7), network_inflow=rng.random(7), fb_resid=rng.random(7),
               fb_iters=np.arange(7), fb_halvings=np.zeros(7, int), fb_host_restores=np.ones(7, int), fb_flag=np.zeros(7, bool))
    same = dg.series_match(ref, ref, np.arange(1, 7), np.arange(1, 7))
    assert same["pass_"] and same["times_equal"]
    new = dict(ref, V_seg=ref["V_seg"] * (1 + 5e-10))
    assert not dg.series_match(ref, new, np.arange(1, 7), np.arange(1, 7))["pass_"]
    new = dict(ref, V_seg=ref["V_seg"] * (1 + 5e-11))
    assert dg.series_match(ref, new, np.arange(1, 7), np.arange(1, 7))["pass_"]
    new = dict(ref, fb_iters=ref["fb_iters"] + 1)
    assert not dg.series_match(ref, new, np.arange(1, 7), np.arange(1, 7))["pass_"]
    # window books from synthetic series: the capture is the delivered volume plus the pending change
    z = dict(times=times, exchange_rate=np.full(7, 2.0), exchange_wet=np.full(7, 1.5), network_inflow=np.full(7, 0.003), spill=np.full(7, 0.001),
             runoff_rate=np.full(7, 48.0), fb_flag=np.zeros(7, bool), fb_halvings=np.zeros(7, int), fb_iters=np.ones(7, int), fb_host_restores=np.zeros(7, int))
    b = dg.window_books(z, np.arange(2, 5), 0.004, 0.001)
    assert b["exchange_m3"] == pytest.approx(3 * 2.0 / 48) and b["capture_m3"] == pytest.approx(3 * 0.003 - 0.003) and b["runoff_m3"] == pytest.approx(3.0)
    assert b["t_start"] == times[1] and b["t_end"] == times[4] and b["n_chunks"] == 3


# ---- the Codex W4b-1d-diag review (2026-10-01) integrated: findings 1-4 and practical step 1 ------------------------------
def test_the_archive_keeps_the_pre_correction_proposal_where_the_availability_correction_binds(r_c):
    """Finding 3: E / Ew / Ed / F were archived AFTER `_correct` overwrote an availability-limited segment's proposal (X0 row 4
    a0 it1: gap 399.8 mL with E = accepted to rounding). Schema 2 keeps the pre-correction copies; a deep water table and a
    nearly empty chain make the correction bind on the mock."""
    make = lambda cfg: RespondingHost(cfg, 0.9, r_c=r_c, kernel_cols=(5, 6, 7), ring_cols=(4, 8))
    c, net, cfg, host = _chain("pad", "loam", 0.9, 0.21, host=make, feedback=dict(host=True), archive_iterates=True, exchange_correction=True)
    c.dt_h = 1 / 48
    res = c.run(t_end=2 / 48, rain=lambda t: 0.0, V0=net.V_max() * 0.02)
    rec = c.fb_iterates
    bound = [r for r in rec if r["gap_m3"] > 1e-6]
    free = [r for r in rec if r["gap_m3"] < 1e-15]
    assert bound and res.ledger["exchange_gap"] > 1e-6 and res.ledger["exchange_gap_after"] < 1e-12
    for r in bound:
        Ep, E, acc = np.array(r["E_proposal"]), np.array(r["E"]), np.array(r["accepted"])
        assert r["correction_applied"] and np.abs(Ep - E).max() > 1e-9                      # the proposal differs from the corrected flux
        assert r["gap_m3"] == pytest.approx(float(np.abs(Ep - acc).sum() * r["dt"]), rel=1e-9)   # and reconstructs the archived gap
        assert np.abs(E - acc).max() < 1e-9 * max(1.0, np.abs(acc).max())                    # the corrected flux carries the accepted net
        assert all(r[k + "_proposal"] is not None for k in ("E", "Ew", "Ed", "F"))
    for r in free:
        assert r["correction_applied"] is False and r["E_proposal"] == r["E"]
    for r in rec:                                                                           # the per-segment fields and their rules
        assert any(r["full_seg"]) == r["network_full"] and len(r["full_seg"]) == net.n
        for k in range(net.n):
            if r["contact_dry"][k] is not None:
                assert r["contact_dry"][k] == ("seepage" if r["wet_frac"][k] < 1 - 1e-12 else "noflow")
            assert r["contact"][k] in ("head", "noflow", None)
    # the registered path is untouched by the copies: the same run without the archive gives the same series
    c2, net2, cfg2, host2 = _chain("pad", "loam", 0.9, 0.21, host=make, feedback=dict(host=True), exchange_correction=True)
    c2.dt_h = 1 / 48
    res2 = c2.run(t_end=2 / 48, rain=lambda t: 0.0, V0=net2.V_max() * 0.02)
    assert np.array_equal(res.fb_resid, res2.fb_resid) and np.array_equal(res.V_seg, res2.V_seg) and res.ledger["exchange"] == res2.ledger["exchange"]


def test_replay_ledger_reads_a_fresh_ledger_as_it_is_and_migrates_a_legacy_one_once(r_c):
    """Finding 2: the evaluator added the checkpoint's pre-window meters unconditionally -- right for the schema-1 replay
    archives (booked cumulative), a double count on a ledger the landed coupler writes (start-relative, `runoff0` present)."""
    dg = _diag()
    cks = {}
    _run(r_c, dict(host=True), n_chunks=6, on_chunk_start=lambda k, ck: cks.__setitem__(k, ck))
    make = lambda cfg: RespondingHost(cfg, 0.25, r_c=r_c, kernel_cols=(5, 6, 7), ring_cols=(4, 8))
    c, net, cfg, host = _chain("pad", "loam", 0.25, 0.21, host=make, feedback=dict(host=True))
    c.dt_h = 1 / 48
    host.runoff_out, host.subsurf_out = 1.0, 0.5                                             # a nonzero pre-window baseline
    L = c.run(t_end=6 / 48, rain=lambda t: 0.0, start=cks[3]).ledger
    assert L["ledger_version"] == 2 and L["runoff0"] == 1.0 and L["subsurf0"] == 0.5 and L["runoff_out"] == 0.0 and L["subsurf_out"] == 0.0
    hk, Hz = dict(runoff_out=1.0, subsurf_out=0.5), dict(resid=L["resid"])
    fresh = dg.replay_ledger(L, Hz, hk)
    assert fresh["migrated"] is False and fresh["ledger_version"] == 2 and fresh["resid_m3"] == L["resid"] and fresh["gap_m3"] == 0.0
    legacy = {k: v for k, v in L.items() if k not in ("runoff0", "subsurf0", "ledger_version")}
    legacy["resid"] = L["resid"] - 1.5                                                        # what a schema-1 ledger booked
    old = dg.replay_ledger(legacy, Hz, hk)
    assert old["migrated"] is True and old["ledger_version"] == 1 and old["resid_m3"] == pytest.approx(L["resid"], abs=1e-12)
    assert old["archived_resid_m3"] == legacy["resid"] and old["runoff_before_window_m3"] == 1.0
    assert dg.replay_ledger(dict(legacy, ledger_version=2, runoff0=1.0, subsurf0=0.5), Hz, hk)["resid_m3"] == legacy["resid"]   # the key decides


def test_min_resid_iterate_the_archived_schedule_and_the_limiting_kinds(r_c):
    """Finding 1's reading (the minimum-residual iterate beside the booked last), finding 4's schedule rule (the archived dt,
    not timestamp differences) and the limiting-kind counts."""
    dg = _diag()
    recs = [dict(resid_max=10.0, accepted=[1.0, 2.0], dt=0.5), dict(resid_max=3.0, accepted=[1.5, 2.0], dt=0.5),
            dict(resid_max=5.0, accepted=[1.0, 2.5], dt=0.5), dict(resid_max=4.0, accepted=[1.2, 2.0], dt=0.5)]
    m = dg.min_resid_iterate(recs, 2e-5)
    assert m["it_min"] == 1 and m["it_last"] == 3 and not m["same"]
    assert m["resid_min_mm"] == pytest.approx(0.06) and m["resid_last_mm"] == pytest.approx(0.08)
    assert m["dE_net_last_vs_min_m3"] == pytest.approx((1.2 + 2.0 - 1.5 - 2.0) * 0.5) and m["dE_abs_last_vs_min_m3"] == pytest.approx(0.3 * 0.5)
    assert dg.min_resid_iterate(recs[:2], 2e-5)["same"]
    c, net, host, res = _run(r_c, dict(host=True), n_chunks=6, archive_iterates=True)
    sched = dg.schedule_from_records(c.fb_iterates, range(1, 7))
    assert len(sched) == 6 and all(s == r["dt"] for s, r in zip(sched, [r for r in c.fb_iterates if r["retained"]]))
    assert abs(sum(sched) - (res.times[-1] - res.times[0])) <= 1e-12
    bad = [dict(r) for r in c.fb_iterates]
    bad[-1]["retained"] = False
    with pytest.raises(ValueError):
        dg.schedule_from_records(bad, range(1, 7))
    syn = [dict(k=0, attempt=0, it=0, limiting="far:a:3"), dict(k=0, attempt=0, it=1, limiting="fill:a"), dict(k=1, attempt=0, it=0, limiting="far:b:0")]
    lk = dg.window_limiting(syn, [1, 2])
    assert lk == dict(iterates=3, far=2, fill=1, fill_list=[(1, 0, 1, "fill:a")])


def test_a_replay_never_overwrites_an_existing_run_directory(tmp_path):
    """Practical step 1: the first X1's native directories were replaced by its re-run; now an existing directory is moved aside."""
    dg = _diag()
    out = str(tmp_path)
    assert dg._fresh_dir(out, "A_replay") is None
    wd = tmp_path / "A_replay"
    wd.mkdir(); (wd / "coupled.npz").write_bytes(b"x")
    moved = dg._fresh_dir(out, "A_replay")
    assert moved is not None and not wd.exists() and (tmp_path / moved.split("/")[-1] / "coupled.npz").read_bytes() == b"x"
    assert "A_replay__superseded_" in moved
    wd.mkdir(); (wd / "coupled.npz").write_bytes(b"y")
    moved2 = dg._fresh_dir(out, "A_replay")
    assert moved2 != moved and not wd.exists() and sorted(p.name for p in tmp_path.iterdir()) == sorted([moved.split("/")[-1], moved2.split("/")[-1]])
