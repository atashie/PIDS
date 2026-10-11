"""W4b-1e (prereg 2026-10-02 §4, amended §8): M21 the fixed-history mode, the History reader and its representation on a
non-nested schedule, A0-a's identity contract, A0-b, A1-b's books and the decision reading -- on mock hosts, no ParFlow.
Tests (v)-(xii) (M20's cases B1-B8) are built only if stage A reads 'delivery timing' (prereg §4, §5 step 6)."""
import json
import os

import numpy as np
import pytest

from pids_network.sidecar.coupler import Coupler                      # noqa: F401
from test_w4b_extensions import _ladder, ROWS_SEG                     # noqa: E402
from test_w4b1d_stability import RespondingHost, _chain, _calibrate_g  # noqa: E402


def _tm():
    _ladder()
    import w4b1e_timing as tm
    return tm


class PondingHost(RespondingHost):
    """The responding mock (a conductive ring response to the kernel source) with PONDING sump cells: every sump cell
    receives a run-on q_on(t) [m/d] during the chunk plus the coupler's net top flux; a negative net flux removes
    min(request, pond) -- so the coupled loop captures water and the capture depends on the network's room."""
    def __init__(self, cfg, wt_depth, r_c, kernel_cols, ring_cols, q_on):
        super().__init__(cfg, wt_depth, r_c, kernel_cols, ring_cols)
        self.sump = list(cfg.sump_cells)
        self.q_on = q_on

    def run_chunk(self, dt, top, src):
        t0 = self.t
        super().run_chunk(dt, top, src)
        top = np.asarray(top, float)
        self.removed[:] = 0.0
        for c in self.sump:
            self.pond[c] += self.q_on(t0) * dt
            f = float(top[c])
            if f >= 0.0:
                self.pond[c] += f * dt
            else:
                rem = min(-f * dt, self.pond[c])
                self.pond[c] -= rem
                self.removed[c] = rem * self.area

    def snapshot(self):
        d = super().snapshot()
        d.update(pond=self.pond.copy(), removed=self.removed.copy())
        return d

    def restore(self, snap, reason="policy"):
        super().restore(snap, reason)
        self.pond, self.removed = snap["pond"].copy(), snap["removed"].copy()


@pytest.fixture(scope="module")
def r_c():
    g, net0, cfg0 = _calibrate_g()
    r = np.zeros(cfg0.ny)
    for k, rows in enumerate(ROWS_SEG["pad"]):
        for j in rows:
            r[j] = 2.0 / max(float(g[k]), 1e-9)
    return r


Q_ON = lambda t: 0.6 if t < 4 / 48 - 1e-12 else 0.0                    # m/d per sump cell: a 2-h pulse, then a recession


def _coupled(r_c, feedback, n_chunks=8, dt_h=1 / 48, **kw):
    make = lambda cfg: PondingHost(cfg, 0.25, r_c=r_c, kernel_cols=(5, 6, 7), ring_cols=(4, 8), q_on=Q_ON)
    c, net, cfg, host = _chain("pad", "loam", 0.25, 0.21, host=make, feedback=feedback, archive_iterates=True, **kw)
    c.dt_h = dt_h
    res = c.run(t_end=n_chunks * dt_h, rain=lambda t: 0.0)
    return c, net, cfg, host, res


def _with_captures(r_c, feedback, n_chunks=8, dt_h=1 / 48):
    """A coupled run of n + 1 chunks; the EXACT per-segment capture of chunk k (k < n) = the pending the checkpoint at the
    start of chunk k + 1 carries (`removed_prev`), which the archive's capture_diag_m3 lacks under feedback host=False
    (the host step runs after the loop). Returns the first n chunks' retained records and their captures."""
    tm = _tm()
    cks = {}
    make = lambda cfg: PondingHost(cfg, 0.25, r_c=r_c, kernel_cols=(5, 6, 7), ring_cols=(4, 8), q_on=Q_ON)
    c, net, cfg, host = _chain("pad", "loam", 0.25, 0.21, host=make, feedback=feedback, archive_iterates=True)
    c.dt_h = dt_h
    res = c.run(t_end=(n_chunks + 1) * dt_h, rain=lambda t: 0.0, on_chunk_start=lambda k, ck: cks.__setitem__(k, ck["removed_prev"]))
    recs = tm.retained(c.fb_iterates)[:n_chunks]
    C = np.array([[cks[k + 1][s.sid] for s in net.segments] for k in range(n_chunks)])
    return c, net, res, recs, C


def _prescribed_run(r_c, prescribed, schedule, feedback=None, sink=None):
    """M21 on the same chain: the host object supplies the geometry and the t = 0 state only (it is never run)."""
    make = lambda cfg: PondingHost(cfg, 0.25, r_c=r_c, kernel_cols=(5, 6, 7), ring_cols=(4, 8), q_on=Q_ON)
    fb = dict(host=False, on_limit="flag") if feedback is None else feedback
    c, net, cfg, host = _chain("pad", "loam", 0.25, 0.21, host=make, feedback=fb, archive_iterates=True, prescribed=prescribed)
    c.iterate_sink = sink
    t_host = host.t
    res = c.run(t_end=float(sum(schedule)), rain=lambda t: 0.0, schedule=list(schedule))
    assert host.t == t_host                                              # no host step
    return c, res


def _archive(wd, c, res):
    """The coupled run's archive as run_coupled writes it (the keys the History reader and the books use)."""
    os.makedirs(wd, exist_ok=True)
    recs = [r for r in c.fb_iterates if r["retained"]]
    np.savez(os.path.join(wd, "coupled.npz"), times=res.times, network_inflow=res.network_inflow, V_seg=res.V_seg,
             exchange_wet=res.exchange_wet, exchange_dry=res.exchange_dry, exchange_rate=res.exchange_rate, return_seg=res.return_seg,
             outlet_vol=res.outlet_vol, spill=res.spill, fb_flag=res.fb_flag, fb_iters=res.fb_iters,
             coupler_ledger=json.dumps(res.ledger), rows=json.dumps([dict(dt=r["dt"]) for r in recs]))
    with open(os.path.join(wd, "iterates.json"), "w") as f:
        json.dump(dict(sids=[s.sid for s in c.net.segments], band=[0], records=c.fb_iterates), f)


# ---- (i) the representation (prereg §2.1, §8-4) ------------------------------------------------------------------
def test_the_overlap_representation_conserves_water_on_a_non_nested_schedule_and_the_psi_mean_is_the_exact_mean():
    tm = _tm()
    rng = np.random.default_rng(3)
    src = np.concatenate([[0.0], np.cumsum(rng.uniform(0.5, 1.5, 37))])
    tgt = np.concatenate([[0.0], np.cumsum(rng.uniform(0.3, 2.0, 60))])
    tgt = tgt[tgt < src[-1]]
    tgt = np.append(tgt, src[-1])                                        # both tile [0, T]; the edges never coincide inside
    C = rng.uniform(0.0, 2.0, (37, 3))
    Ct = tm.represent_capture(C, src, tgt)
    assert np.all(Ct >= 0.0)
    assert np.abs(Ct.sum(axis=0) - C.sum(axis=0)).max() <= 1e-12
    # the rate is piecewise constant: the integral over any target span by hand
    j = 7
    a, b = tgt[j], tgt[j + 1]
    by_hand = sum(C[k] / (src[k + 1] - src[k]) * max(min(b, src[k + 1]) - max(a, src[k]), 0.0) for k in range(37))
    assert np.allclose(Ct[j], by_hand, rtol=0, atol=1e-14)
    psi = {0: rng.normal(size=(37, 4)), 5: rng.normal(size=(37, 4))}
    pm = tm.represent_psi(psi, src, tgt, "mean")
    for s in psi:
        for j in (0, 11, len(tgt) - 2):
            a, b = tgt[j], tgt[j + 1]
            exact = sum(psi[s][k] * max(min(b, src[k + 1]) - max(a, src[k]), 0.0) for k in range(37)) / (b - a)
            assert np.allclose(pm[s][j], exact, rtol=0, atol=1e-13)
    pmid = tm.represent_psi(psi, src, tgt, "mid")
    mid = 0.5 * (tgt[3] + tgt[4])
    k = int(np.searchsorted(src, mid, side="right") - 1)
    assert np.array_equal(pmid[5][3], psi[5][k])
    chk = tm.representation_checks(C, Ct, psi, pm, src, tgt)
    assert chk["pass_"] and chk["psi_out_of_range"] == 0, chk
    bad = {s: v.copy() for s, v in pm.items()}
    bad[0][2, 1] = 1e3
    assert not tm.representation_checks(C, Ct, psi, bad, src, tgt)["pass_"]
    assert not tm.representation_checks(C, Ct * (1 + 1e-9), psi, pm, src, tgt)["pass_"]
    # on the source's own clock the representation is the identity (to rounding; the self path takes the records' own values)
    assert np.allclose(tm.represent_capture(C, src, src), C, rtol=1e-14, atol=0)


# ---- (ii) M21 on the ponding mock --------------------------------------------------------------------------------
def test_M21_with_the_far_side_fixed_reproduces_the_registered_loop_to_the_bit(r_c):
    """The coupled loop with feedback host=False iterates V_mid with the chunk-start far pressures fixed -- exactly what
    M21 does with the history's Psi. The self-history under lag (the records' own Psi, capture and delivered rates) must
    reproduce every network and sub-model series to the bit."""
    c, net, res, recs, C = _with_captures(r_c, dict(host=False, on_limit="flag"), n_chunks=8)
    n = len(recs)
    assert res.network_inflow[1:].sum() > 1e-3                         # the mock captures water (m^3)
    psi = {s.sid: np.array([r["Psi_in"][str(s.sid)] for r in recs]) for s in net.segments}
    inflow = np.array([r["inflow"] for r in recs])
    sched = [r["dt"] for r in recs]
    c2, res2 = _prescribed_run(r_c, dict(capture=C, psi=psi, handoff="lag", inflow=inflow), sched)
    for k in ("times", "network_inflow", "V_seg", "exchange_wet", "exchange_dry", "exchange_rate", "far_rate", "return_seg", "outlet_vol",
              "seg_wet", "seg_dry", "seg_psi_far", "fb_iters", "fb_resid", "fb_flag", "fb_shift", "exchange_gap"):
        a, b = getattr(res, k)[:n + 1], getattr(res2, k)
        assert np.array_equal(a, b, equal_nan=a.dtype.kind == "f"), k
    # the lag rule computed from the capture (no explicit rates) delivers the same rates bit for bit
    c3, res3 = _prescribed_run(r_c, dict(capture=C, psi=psi, handoff="lag"), sched)
    assert np.array_equal(res3.network_inflow, res.network_inflow[:n + 1]) and np.array_equal(res3.V_seg, res.V_seg[:n + 1])
    L2 = res2.ledger
    assert abs(L2["resid_network"]) <= 1e-12 and abs(L2["capture_identity"]) <= 1e-12 and abs(L2["resid"]) <= 1e-12
    assert L2["pending"] == float(C[-1].sum()) and res.network_inflow[n + 1] == pytest.approx(L2["pending"], abs=1e-15)


def test_M21_under_the_registered_loop_delivers_the_inflows_to_the_bit_and_the_exchange_within_the_A1a_allowance(r_c):
    tm = _tm()
    c, net, cfg, host, res = _coupled(r_c, dict(host=True), n_chunks=8)
    recs = tm.retained(c.fb_iterates)
    C = np.array([[r["capture_diag_m3"][s.sid] for s in net.segments] for r in recs])
    psi = {s.sid: np.array([r["Psi_in"][str(s.sid)] for r in recs]) for s in net.segments}
    sched = [r["dt"] for r in recs]
    c2, res2 = _prescribed_run(r_c, dict(capture=C, psi=psi, handoff="lag", inflow=np.array([r["inflow"] for r in recs])), sched)
    assert np.array_equal(res2.network_inflow, res.network_inflow) and np.array_equal(res2.times, res.times)
    E1, E2 = float((res.exchange_wet[1:] * np.diff(res.times)).sum()), float((res2.exchange_wet[1:] * np.diff(res2.times)).sum())
    assert abs(E2 - E1) <= 0.02 * abs(E1), (E1, E2)
    # the archive's capture identity (A0-b) on the mock's coupled run
    a0b = tm.identity_A0b(recs, res.ledger, [s.sid for s in net.segments])
    assert a0b["pass_"] and a0b["rate_not_bitwise"] == 0, a0b
    _c, _net, _res, recs4, C4 = _with_captures(r_c, dict(host=True), n_chunks=8)
    assert np.array_equal(C4, np.array([[r["capture_diag_m3"][s.sid] for s in net.segments] for r in recs4]))


def test_M21_the_iterate_stream_commits_each_prescribed_chunk_after_its_acceptance(r_c, tmp_path):
    """Codex W4b-2n follow-up review (2026-10-11) §3 on the fixed-history loop: one acceptance and one chunk commit per
    chunk, the commit on the run's clock; the stream's records equal the in-memory ones."""
    w = _ladder()
    c, net, res, recs, C = _with_captures(r_c, dict(host=False, on_limit="flag"), n_chunks=4)
    psi = {s.sid: np.array([r["Psi_in"][str(s.sid)] for r in recs]) for s in net.segments}
    dts = [r["dt"] for r in recs]
    p = str(tmp_path / "iterates.jsonl")
    log = w.IterateLog(p)
    c2, res2 = _prescribed_run(r_c, dict(capture=C, psi=psi, handoff="lag"), dts, sink=log)
    log.close()
    r = w.read_iterates_jsonl(p)
    assert [a["k"] for a in r["accepts"]] == [cm["k"] for cm in r["commits"]] == [0, 1, 2, 3]
    assert [(cm["t"], cm["t_end"]) for cm in r["commits"]] == [(res2.times[k], res2.times[k + 1]) for k in range(4)]
    assert r["records"] == json.loads(json.dumps(c2.fb_iterates)) and r["partial"] == [] and r["end"] is None


def test_M21_same_delivers_each_chunks_own_capture_with_a_zero_tail_and_the_books_close(r_c):
    c, net, res, recs, C = _with_captures(r_c, dict(host=False, on_limit="flag"), n_chunks=8)
    psi = {s.sid: np.array([r["Psi_in"][str(s.sid)] for r in recs]) for s in net.segments}
    dts = np.array([r["dt"] for r in recs])
    c2, res2 = _prescribed_run(r_c, dict(capture=C, psi=psi, handoff="same"), list(dts))
    assert np.array_equal(res2.seg_inflow[1:], (C / dts[:, None]) * dts[:, None])
    assert np.allclose(res2.network_inflow[1:], C.sum(axis=1), rtol=1e-14, atol=0)
    L2 = res2.ledger
    assert L2["pending"] == 0.0 and L2["handoff"] == "same"
    assert abs(L2["delivered"] - C.sum()) <= 1e-12 and abs(L2["resid_network"]) <= 1e-12
    # the lag rule with a nonzero pending0 delivers it in chunk 0 (B8's restart identity on M21: delivered = captured + P0 - pending)
    P0 = np.full(net.n, 1e-4)
    c3, res3 = _prescribed_run(r_c, dict(capture=C, psi=psi, handoff="lag", pending0=P0), list(dts))
    L3 = res3.ledger
    assert abs(res3.network_inflow[1] - P0.sum()) <= 1e-15 and abs(L3["capture_identity"]) <= 1e-12
    assert abs(L3["delivered"] - (C.sum() + P0.sum() - C[-1].sum())) <= 1e-12


def test_M21_refuses_a_host_loop_halving_a_missing_schedule_or_a_bad_history(r_c):
    make = lambda cfg: PondingHost(cfg, 0.25, r_c=r_c, kernel_cols=(5, 6, 7), ring_cols=(4, 8), q_on=Q_ON)
    pres = dict(capture=np.zeros((2, 19)), psi={k: np.zeros((2, 9)) for k in range(19)}, handoff="lag")
    for fb in (dict(host=True, on_limit="flag"), dict(host=False), None):
        with pytest.raises(ValueError):
            _chain("pad", "loam", 0.25, 0.21, host=make, feedback=fb, prescribed=pres)
    with pytest.raises(ValueError):
        _chain("pad", "loam", 0.25, 0.21, host=make, feedback=dict(host=False, on_limit="flag"), prescribed=dict(pres, handoff="next"))
    with pytest.raises(ValueError):
        _chain("pad", "loam", 0.25, 0.21, host=make, feedback=dict(host=False, on_limit="flag"),
               prescribed=dict(pres, handoff="same", inflow=np.zeros((2, 19))))
    c, net, cfg, host = _chain("pad", "loam", 0.25, 0.21, host=make, feedback=dict(host=False, on_limit="flag"), prescribed=pres)
    with pytest.raises(ValueError):
        c.run(t_end=2 / 48, rain=lambda t: 0.0)                         # no schedule
    with pytest.raises(ValueError):
        c.run(t_end=2 / 48, rain=lambda t: 0.0, schedule=[1 / 48, 1 / 96])    # does not tile
    c.prescribed = dict(pres, capture=-np.ones((2, 19)))
    with pytest.raises(ValueError):
        c.run(t_end=2 / 48, rain=lambda t: 0.0, schedule=[1 / 48, 1 / 48])
    c.prescribed = dict(pres, psi={k: np.zeros((3, 9)) for k in range(19)})
    with pytest.raises(ValueError):
        c.run(t_end=2 / 48, rain=lambda t: 0.0, schedule=[1 / 48, 1 / 48])


def test_the_history_reader_the_schedule_check_and_an_overlap_path_run_on_a_non_nested_schedule(r_c, tmp_path):
    tm = _tm()
    c, net, cfg, host, res = _coupled(r_c, dict(host=True), n_chunks=6)          # 6 x 1/48 d
    wd = str(tmp_path / "V2b_L4")
    _archive(wd, c, res)
    h = tm.History(wd)
    sc = h.schedule_check()
    assert sc["pass_"] and sc["rows_equal_records"], sc
    assert h.C.shape == (len(h.dt), net.n) and len(h.dt) >= 6 and set(h.psi) == {s.sid for s in net.segments}
    assert np.array_equal(h.psi_first[0], np.asarray(c.fb_iterates[0]["Psi_in"]["0"]))
    # a second level on a non-nested clock (1/32 d chunks over the same 0.125 d) as the target schedule
    c2, net2, _cfg, _h2, res2 = _coupled(r_c, dict(host=True), n_chunks=4, dt_h=1 / 32)
    wd2 = str(tmp_path / "V2b_L1")
    _archive(wd2, c2, res2)
    hists = {"L4": h, "L1": tm.History(wd2)}
    spec = dict(C="L4", P="L4", S="L1", handoff="lag", psi_rep="mean", max_iter=8)
    pres, info = tm.prescribed_for(spec, hists)
    assert info["C_path"] == "overlap" and info["P_path"] == "overlap" and info["checks"]["pass_"], info
    assert pres["inflow"] is None and pres["capture"].shape == (len(hists["L1"].dt), net.n)
    c3, res3 = _prescribed_run(r_c, pres, list(hists["L1"].dt))
    L3 = res3.ledger
    assert abs(L3["delivered"] + L3["pending"] - info["C_source_total_m3"]) <= 1e-12
    b = tm.books(dict(times=res3.times, network_inflow=res3.network_inflow, capture=res3.capture, V_seg=res3.V_seg,
                      exchange_wet=res3.exchange_wet, exchange_dry=res3.exchange_dry, exchange_rate=res3.exchange_rate,
                      return_seg=res3.return_seg, outlet_vol=res3.outlet_vol, spill=res3.spill, fb_flag=res3.fb_flag, fb_iters=res3.fb_iters), L3)
    a1b = tm.gate_A1b(b, L3, info, res3.seg_inflow)
    assert a1b["pass_"], a1b
    # the self path at its own level: the records' own values, the explicit rates under lag
    pres_s, info_s = tm.prescribed_for(dict(spec, S="L4"), hists)
    assert info_s["C_path"] == info_s["P_path"] == "self" and np.array_equal(pres_s["inflow"], h.inflow)
    # a crossed case: L4's capture (self) with L1's psi represented on the L4 clock
    pres_x, info_x = tm.prescribed_for(dict(C="L4", P="L1", S="L4", handoff="lag", psi_rep="mean", max_iter=8), hists)
    assert info_x["C_path"] == "self" and info_x["P_path"] == "overlap" and info_x["checks"]["pass_"], info_x


# ---- (iii) A1-b's clauses ----------------------------------------------------------------------------------------
def test_the_A1b_clauses_pass_on_closed_books_and_fail_on_each_defect(r_c):
    tm = _tm()
    c, net, res, recs, C = _with_captures(r_c, dict(host=False, on_limit="flag"), n_chunks=6)
    psi = {s.sid: np.array([r["Psi_in"][str(s.sid)] for r in recs]) for s in net.segments}
    c2, res2 = _prescribed_run(r_c, dict(capture=C, psi=psi, handoff="lag"), [r["dt"] for r in recs])
    z = dict(times=res2.times, network_inflow=res2.network_inflow, capture=res2.capture, V_seg=res2.V_seg, exchange_wet=res2.exchange_wet,
             exchange_dry=res2.exchange_dry, exchange_rate=res2.exchange_rate, return_seg=res2.return_seg, outlet_vol=res2.outlet_vol,
             spill=res2.spill, fb_flag=res2.fb_flag, fb_iters=res2.fb_iters)
    L2 = dict(res2.ledger)
    info = dict(checks=dict(pass_=True), C_source_total_m3=float(C.sum()))
    b = tm.books(z, L2)
    ok = tm.gate_A1b(b, L2, info, res2.seg_inflow)
    assert ok["pass_"], ok
    for key, val in (("resid_network", 2e-9), ("resid_network", float("nan")), ("capture_identity", -5e-9)):
        assert not tm.gate_A1b(b, dict(L2, **{key: val}), info, res2.seg_inflow)["pass_"], (key, val)
    assert not tm.gate_A1b(b, {k: v for k, v in L2.items() if k != "resid_network"}, info, res2.seg_inflow)["pass_"]
    assert not tm.gate_A1b(b, L2, dict(info, C_source_total_m3=float(C.sum()) + 1e-8), res2.seg_inflow)["pass_"]
    neg = res2.seg_inflow.copy(); neg[2, 3] = -1e-15
    assert not tm.gate_A1b(b, L2, info, neg)["pass_"]
    assert not tm.gate_A1b(b, L2, dict(info, checks=dict(pass_=False)), res2.seg_inflow)["pass_"]
    assert not tm.gate_A1b(b, dict(L2, handoff="same", pending=1e-6), info, res2.seg_inflow)["pass_"]   # a "same" run with a pending
    bb = json.loads(json.dumps(b)); bb["storm"]["identity"] = 3e-9
    assert not tm.gate_A1b(bb, L2, info, res2.seg_inflow)["pass_"]
    # §7 deviation 4: the residual clause read as registered, labelled against the registered path's closure on the schedule
    r = tm.gate_A1b(b, dict(L2, resid_network=2.5e-9), info, res2.seg_inflow, closure_ref=3.0e-9)
    assert not r["pass_"] and r["other_clauses_pass"] and not r["resid_clause_pass"] and r["resid_label"].startswith("the solver")
    r = tm.gate_A1b(b, dict(L2, resid_network=7e-9), info, res2.seg_inflow, closure_ref=3.0e-9)
    assert r["resid_label"].startswith("unexplained")
    r = tm.gate_A1b(bb, dict(L2, resid_network=2.5e-9), info, res2.seg_inflow, closure_ref=3.0e-9)
    assert not r["other_clauses_pass"]


# ---- (iv) the decision reading -------------------------------------------------------------------------------------
def _E(lag, same, h1):
    E = {f"HL4_S{s}_lag": v for s, v in zip(("L1", "L2", "L4"), lag)}
    E.update({f"HL4_S{s}_same": v for s, v in zip(("L1", "L2", "L4"), same)})
    E["HL1_SL4_lag"] = h1
    return E


def test_the_decision_reading_its_three_outcomes_the_margins_and_the_precedence():
    tm = _tm()
    eps = lambda t: 0.1
    d = tm.decision(_E((60.0, 70.0, 76.0), (80.0, 81.0, 81.5), 70.0), eps)
    assert d["reading"] == d["determinative"] == "delivery timing", d
    d = tm.decision(_E((80.0, 80.5, 80.8), (80.2, 80.6, 81.0), 65.0), eps)
    assert d["reading"].startswith("history dependence") and d["determinative"] == d["reading"], d
    d = tm.decision(_E((60.0, 70.0, 76.0), (60.0, 70.0, 76.0), 70.0), eps)
    assert d["reading"] == d["determinative"] == "other", d
    d = tm.decision(_E((76.0, 70.0, 60.0), (80.0, 81.0, 81.5), 70.0), eps)       # the drift in the wrong direction
    assert d["reading"] == "other" and d["clauses"]["lag_finer_larger_12"]["state"] == "fails", d
    # a decisive clause within eps of its threshold: inconclusive under both readings
    d = tm.decision(_E((80.0, 81.0, 82.0), (80.2, 80.6, 81.0), 82.0 - 11.0), lambda t: 0.5)
    assert d["reading"] == d["determinative"] == "inconclusive" and d["within"] == ["history_ge"], d
    # a non-decisive clause within eps (the direction of a negligible lag drift): the registered reading is inconclusive
    # (any clause, §8-5 as written), the determinative reading is the outcome its own clauses decide (§7 deviation 2)
    d = tm.decision(_E((80.0, 80.3, 80.6), (80.2, 80.6, 81.0), 65.0), lambda t: 0.5)
    assert d["reading"] == "inconclusive" and d["determinative"].startswith("history dependence"), d
    assert set(d["within"]) <= {"lag_finer_larger_12", "lag_finer_larger_24"}
    # the margins are read with the eps of the clause's two runs (the larger)
    d = tm.decision(_E((80.0, 80.5, 80.8), (80.2, 80.6, 81.0), 65.0), lambda t: 3.0 if t == "HL4_SL2_same" else 0.1)
    assert d["clauses"]["same_d1_le"]["eps"] == 3.0 and d["clauses"]["same_d1_le"]["state"] == "within"
    c = tm.clause(5.0, ">=", 4.0, 0.5)
    assert c["state"] == "holds" and c["margin"] == 1.0
    assert tm.clause(4.2, ">=", 4.0, 0.5)["state"] == "within" and tm.clause(3.4, ">=", 4.0, 0.5)["state"] == "fails"
    assert tm.clause(3.4, "<=", 4.0, 0.5)["state"] == "holds" and tm.clause(4.6, "<=", 4.0, 0.5)["state"] == "fails"


def test_the_attribution_labels():
    tm = _tm()
    E = {"HL4_SL4_lag": 86.0, "HL1_SL4_lag": 66.0, "CL1_PL4_SL4_lag": 67.0, "CL4_PL1_SL4_lag": 85.5}
    a = tm.attribution(E, 0.1, 20.0)
    assert a["label"] == "capture-history dominated" and a["delta_C"] == 19.0 and a["delta_Psi"] == 0.5
    E2 = dict(E, **{"CL1_PL4_SL4_lag": 85.0, "CL4_PL1_SL4_lag": 67.0})
    assert tm.attribution(E2, 0.1, 20.0)["label"] == "pressure-history dominated"
    E3 = dict(E, **{"CL1_PL4_SL4_lag": 76.0, "CL4_PL1_SL4_lag": 76.0})
    assert tm.attribution(E3, 0.1, 20.0)["label"] == "mixed"
    assert tm.attribution(dict(E, **{"CL1_PL4_SL4_lag": 76.0}), 0.1, 20.0)["interaction"] == pytest.approx(86 - 76 - 85.5 + 66)


# ---- A0-a and A0-b (prereg §3, §8-4, §7 deviation 1) ----------------------------------------------------------------
class _Npz(dict):
    @property
    def files(self):
        return list(self.keys())


def _fake_archive(tm, extra_host=None, with_dnm=True):
    rows = [dict(dt=0.01, t0=0.0, chunk=0, pond_sump=[0.1, float("nan")], source_file=None)]
    z = _Npz({k: np.arange(6, dtype=float).reshape(2, 3) for k in tm.ARRAY_KEYS})
    z["fb_flag"] = np.array([False, True]); z["fb_iters"] = np.array([0, 2])
    z["seg_head"] = np.array([[np.nan, 1.0]])
    L = {k: 0.5 for k in tm.COUPLER_KEYS}
    H = dict(chunks=1, resid=1e-6, wall_s=12.0, **(extra_host or {}))
    z.update(coupler_ledger=json.dumps(L), ledger=json.dumps(H), rows=json.dumps(rows), attempts=json.dumps([[0, 0, "carried step"]]),
             rejected_rows=json.dumps([[0, rows[0]]]), rejected_reasons=json.dumps(["feedback"]), feedback_log=json.dumps([]))
    if with_dnm:
        z["dump_near_misses"] = json.dumps([])
    return z


def _rerun_of(tm, ref, **kw):
    new = _Npz({k: (v.copy() if isinstance(v, np.ndarray) else v) for k, v in ref.items()})
    L = json.loads(new["coupler_ledger"]); L.update(tm.COUPLER_REQUIRED_NEW); new["coupler_ledger"] = json.dumps(L)
    H = json.loads(new["ledger"]); H["wall_s"] = 99.0; H.update(kw.get("host_new", {})); new["ledger"] = json.dumps(H)
    rows = [dict(r, name="c0000a0", native=dict(steps=3), tol_used=1e-6) for r in json.loads(new["rows"])]
    new["rows"] = json.dumps(rows)
    new["rejected_rows"] = json.dumps([[0, rows[0]]])
    new["dump_near_misses"] = json.dumps([])
    return new


def test_the_A0a_contract_exact_on_the_named_fields_and_failing_on_every_missing_or_changed_one():
    tm = _tm()
    ref = _fake_archive(tm)
    new = _rerun_of(tm, ref)
    ok = tm.identity_A0a(ref, new)
    assert ok["pass_"], ok["bad"]
    assert ok["reported"]["wall_s"] == dict(ref=12.0, new=99.0)                 # reported, not compared
    # §7 deviation 1: an L1 / L2 reference without the near-miss fields -> required on the re-run at their no-event values
    ref12 = _fake_archive(tm, with_dnm=False)
    assert tm.identity_A0a(ref12, _rerun_of(tm, ref12, host_new=dict(dump_retries=0)))["pass_"]
    assert not tm.identity_A0a(ref12, _rerun_of(tm, ref12, host_new=dict(dump_retries=1)))["pass_"]
    r2 = _rerun_of(tm, ref12); r2["dump_near_misses"] = json.dumps([[3, "c0003a0", 0.1, 0.2]])
    assert not tm.identity_A0a(ref12, r2)["pass_"]
    # every kind of difference fails
    for mutate in (lambda z: z["V_seg"].__setitem__((0, 0), 1e-300),
                   lambda z: z.__setitem__("seg_head", np.array([[0.0, 1.0]])),
                   lambda z: z.pop("satur"),
                   lambda z: z.__setitem__("coupler_ledger", json.dumps({k: v for k, v in json.loads(z["coupler_ledger"]).items() if k != "pending0"})),
                   lambda z: z.__setitem__("coupler_ledger", json.dumps(dict(json.loads(z["coupler_ledger"]), resid=0.5000000000000001))),
                   lambda z: z.__setitem__("ledger", json.dumps(dict(json.loads(z["ledger"]), resid=2e-6))),
                   lambda z: z.__setitem__("ledger", json.dumps(dict(json.loads(z["ledger"]), new_meter=0.0))),
                   lambda z: z.__setitem__("rows", json.dumps([dict(json.loads(z["rows"])[0], dt=0.010000000000000002)])),
                   lambda z: z.__setitem__("rows", json.dumps([{k: v for k, v in json.loads(z["rows"])[0].items() if k != "native"}])),
                   lambda z: z.__setitem__("attempts", json.dumps([[0, 1, "carried step"]])),
                   lambda z: z.__setitem__("rejected_reasons", json.dumps(["policy"])),
                   lambda z: z.pop("feedback_log")):
        bad = _rerun_of(tm, ref)
        mutate(bad)
        assert not tm.identity_A0a(ref, bad)["pass_"]
    # a reference missing a contract field fails too (never a silent intersection)
    ref_missing = _fake_archive(tm); ref_missing.pop("lane_all")
    assert not tm.identity_A0a(ref_missing, _rerun_of(tm, _fake_archive(tm)))["pass_"]


def test_the_A0b_identity_on_synthetic_records():
    tm = _tm()
    sids = [0, 1]
    dts = [0.01, 0.02, 0.01]
    caps = [[1e-3, 2e-3], [0.0, 5e-4], [3e-4, 1e-4]]
    recs, prev = [], [0.0, 0.0]
    for k, (dt, cap) in enumerate(zip(dts, caps)):
        inflow = [p / dt for p in prev]
        recs.append(dict(k=k, retained=True, dt=dt, inflow=inflow, pending_delivered_m3=[x * dt for x in inflow],
                         capture_diag_m3={"0": cap[0], "1": cap[1]}))
        prev = cap
    ok = tm.identity_A0b(recs, dict(pending=4e-4), sids)
    assert ok["pass_"] and ok["rate_not_bitwise"] == 0, ok
    assert not tm.identity_A0b(recs, dict(pending=4e-4 + 1e-11), sids)["pass_"]
    recs[1]["pending_delivered_m3"][0] += 2e-12
    assert not tm.identity_A0b(recs, dict(pending=4e-4), sids)["pass_"]
    with pytest.raises(ValueError):
        tm.retained([dict(k=1, retained=True)])


def _partition_series():
    """A two-segment coupled series on 0 / 0.3 / 0.6 / 0.9 d: the captures 2.0 / 1.0 / 0.5 delivered one chunk late, the
    exchange 0 / 1.0 / 0.5 per day, segment 0 returning 1.0 per day in chunk 2, the network volume from its own books."""
    z = dict(times=np.array([0.0, 0.3, 0.6, 0.9]), network_inflow=np.array([0.0, 0.0, 2.0, 1.0]),
             exchange_rate=np.array([0.0, 0.0, 1.0, 0.5]), exchange_wet=np.array([0.0, 0.0, 1.0, 0.5]), exchange_dry=np.zeros(4),
             return_seg=np.array([[0.0, 0.0], [0.0, 0.0], [1.0, 0.0], [0.0, 0.0]]), outlet_vol=np.zeros(4),
             V_seg=np.array([[0.0, 0.0], [0.0, 0.0], [1.0, 0.4], [2.0, 0.25]]), spill=np.array([0.0, 0.2, 0.1, 0.0]),
             runoff_rate=np.array([0.0, 1.0, 1.0, 1.0]), fb_flag=np.zeros(4, bool), fb_iters=np.ones(4))
    return z, dict(pending=0.5, rain=4.0, runoff_out=0.9)


def test_the_storm_partition_closes_its_balance_and_is_written_once(tmp_path):
    tm = _tm()
    z, led = _partition_series()
    p = tm.storm_partition(z, led)
    st = p["storm"]
    assert (st["captured"], st["returned"], st["V_rain_off"], st["pending_rain_off"]) == pytest.approx((3.0, 0.3, 1.4, 1.0), abs=1e-15)
    assert st["captured_minus_returned"] == pytest.approx(2.7, abs=1e-15) and st["exchange_net"] == pytest.approx(0.3, abs=1e-15)
    assert abs(st["balance_resid"]) <= 1e-15 and st["captured_plus_spill"] == pytest.approx(3.3, abs=1e-15)
    assert p["whole_run"]["runoff_series"] == pytest.approx(0.9, abs=1e-15) and p["whole_run"]["rain"] == 4.0
    z2 = dict(z, V_seg=z["V_seg"] + np.array([[0, 0], [0, 0], [0.01, 0], [0.01, 0]]))
    assert tm.storm_partition(z2, led)["storm"]["balance_resid"] == pytest.approx(-0.01, abs=1e-15)
    for lv, zz in (("L1", z), ("L2", z2)):
        os.makedirs(tmp_path / f"V2b_{lv}")
        np.savez(tmp_path / f"V2b_{lv}" / "coupled.npz", coupler_ledger=json.dumps(led), **zz)
    g = tm.partition_reading(str(tmp_path), ("L1", "L2"))
    assert g["increments"]["L1->L2"]["V_rain_off"] == pytest.approx(0.01, abs=1e-15)
    assert json.load(open(tmp_path / "W4b1e_partition.json"))["levels"]["L1"]["storm"]["captured"] == pytest.approx(3.0)
    with pytest.raises(SystemExit):
        tm.partition_reading(str(tmp_path), ("L1", "L2"))
