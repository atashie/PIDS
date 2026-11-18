"""W4b-2d (prereg docs/plans/2026-11-17-W4b-2d-delivery-prereg.md, amended §10 and §11): M47, the native same-chunk delivery of
the captured water (`Coupler(native_handoff="same")`), on mock hosts, no ParFlow. Written before the code.

The contract: §1 as amended by §10-1 (the plan, a predictor at the chunk-start state), §10-2 (delivery A, capture R, the signed carry
c_{k+1} = c_k + R_k - A_k, the clipped target and residual), §10-3 and §11-3 (each iterate, the commit of the evaluated iterate, Aitken on
the existing components only, the archive, failures, the scope refusals, checkpoints), §11-1 (the cap oscillation, flagged), §11-2 (the
debt), §5, §10-6, §11-6 (the tests)."""
import json

import numpy as np
import pytest

from pids_network.sidecar.coupler import Coupler                      # noqa: F401
from test_w4b_extensions import _ladder, ROWS_SEG                     # noqa: E402
from test_w4b1d_stability import _chain, _calibrate_g                 # noqa: E402
from test_w4b1e_timing import PondingHost                             # noqa: E402
from test_w4b2i import _res_equal                                     # noqa: E402

TOL_CAP = 1e-7
FB = dict(host=True, on_limit="flag", max_iter=16)    # 16, not the default 8: at 8 the mock's PRESSURE part flags row 6 under both
# handoffs, the lag included (found at the code's first run, 2026-11-17; the capture part was 0 at every iterate); at 12 and 16 none flags
Q_ON = lambda t: 0.6 if t < 4 / 48 - 1e-12 else 0.0                    # m/d per sump cell: a 2-h pulse, then a recession


@pytest.fixture(scope="module")
def r_c():
    g, net0, cfg0 = _calibrate_g()
    r = np.zeros(cfg0.ny)
    for k, rows in enumerate(ROWS_SEG["pad"]):
        for j in rows:
            r[j] = 2.0 / max(float(g[k]), 1e-9)
    return r


class PartialHost(PondingHost):
    """The ponding mock whose sump ponds lose a fraction `phi` to the soil before the drain acts: the host removes less than the
    request (partial acceptance, prereg §10-6)."""
    def __init__(self, *a, phi=0.3, **kw):
        super().__init__(*a, **kw)
        self.phi = float(phi)

    def run_chunk(self, dt, top, src):
        for c in self.sump:
            self.pond[c] *= (1.0 - self.phi)
        super().run_chunk(dt, top, src)


def _make(r_c, cls=PondingHost, **kw):
    return lambda cfg: cls(cfg, 0.25, r_c=r_c, kernel_cols=(5, 6, 7), ring_cols=(4, 8), q_on=Q_ON, **kw)


def _run(r_c, handoff=None, n_chunks=8, dt_h=1 / 48, cls=PondingHost, feedback=None, host_kw=None, start=None, sink=None, **kw):
    hk = host_kw or {}
    extra = {} if handoff is None else dict(native_handoff=handoff)
    c, net, cfg, host = _chain("pad", "loam", 0.25, 0.21, host=_make(r_c, cls, **hk), feedback=(feedback or FB), archive_iterates=True,
                               **extra, **kw)
    c.dt_h = dt_h
    c.iterate_sink = sink
    cks = {}
    res = c.run(t_end=n_chunks * dt_h, rain=lambda t: 0.0, on_chunk_start=lambda k, ck: cks.__setitem__(k, ck), start=start)
    return c, net, host, res, cks


# ==== off is bit for bit (§5) ===============================================================================================================
def test_D1_lag_explicit_equals_the_code_without_the_option(r_c):
    _c0, _n0, _h0, a, cka = _run(r_c)
    _c1, _n1, _h1, b, ckb = _run(r_c, handoff="lag")
    assert _res_equal(a, b) == []
    assert json.dumps([r for r in _c0.fb_iterates], sort_keys=True, default=repr) == json.dumps([r for r in _c1.fb_iterates], sort_keys=True, default=repr)
    assert all("carry" not in ck and "handoff" not in ck for ck in ckb.values())       # lag checkpoints unchanged
    assert all("m47" not in r for r in _c1.fb_iterates)
    assert a.seg_delivered.size == 0 and a.seg_carry.size == 0                        # the new series empty under the lag


# ==== the books (§10-2) ======================================================================================================================
@pytest.mark.parametrize("cls", [PondingHost, PartialHost])
def test_D2_same_delivers_in_chunk_k_what_the_host_books_in_chunk_k(r_c, cls):
    c, net, host, res, cks = _run(r_c, handoff="same", cls=cls)
    A, R, C = res.seg_delivered, res.seg_capture, res.seg_carry
    n = len(res.times) - 1
    assert A.shape == (n + 1, net.n) and R.shape == (n + 1, net.n) and C.shape == (n + 1, net.n)
    assert np.all(C[0] == 0.0)
    for k in range(1, n + 1):                                         # the recurrence, per segment
        assert np.allclose(C[k], C[k - 1] + R[k] - A[k], rtol=0, atol=1e-15)
    conv = ~res.fb_flag[1:].astype(bool)
    assert conv.all()                                                 # the ponding mocks converge
    assert np.abs(R[1:] - A[1:]).max() <= TOL_CAP                     # delivered in the same chunk, within tol_cap
    assert abs(A[1:].sum() - (R[1:].sum() + C[0].sum() - C[-1].sum())) <= 1e-12
    assert np.allclose(res.network_inflow[1:], A[1:].sum(axis=1), rtol=0, atol=1e-15)
    assert abs(res.ledger["pending"] - C[-1].sum()) <= 1e-15 and abs(res.ledger["pending0"] - C[0].sum()) <= 1e-15
    assert np.all(A >= 0.0)


def test_D3_same_removes_the_lag_against_the_registered_rule(r_c):
    """Under the lag the network receives chunk k - 1's capture in chunk k; under M47 chunk k's in chunk k."""
    _c, _n, _h, lag, cks = _run(r_c)
    _c2, _n2, _h2, same, _ = _run(r_c, handoff="same")
    pend = np.array([[cks[k]["removed_prev"][s.sid] for s in _n.segments] for k in sorted(cks)])
    assert np.allclose(lag.network_inflow[1:], pend.sum(axis=1)[: len(lag.network_inflow) - 1], rtol=0, atol=1e-15)
    # the pond is empty at chunk 0's start; the run-on of chunk 0 is drained in chunk 1: M47 delivers it in chunk 1, the lag in chunk 2
    assert same.network_inflow[2] > 0.0 and lag.network_inflow[2] == 0.0


# ==== the plan and the capture against independent arithmetic (§10-1, §11-1) ================================================================
def _cap_of(c, net, V, dt, area):
    h = net.h_of_V(V)
    q_out, _ = net.outlet_flows(h)
    caps = {}
    for k, s in enumerate(net.segments):
        cs = c.seg_sump.get(s.sid, [])
        if not cs:
            continue
        q_seg = float(sum(q_out[m] for m, (idx, _o) in enumerate(net.outlets) if idx == k))
        caps[s.sid] = ((s.V_max - V[k]) / dt + q_seg) / (len(cs) * area)
    return caps


def test_D4_the_plan_is_the_capped_request_at_the_chunk_start_state(r_c):
    c, net, cfg, host = _chain("pad", "loam", 0.25, 0.21, host=_make(r_c), feedback=FB, archive_iterates=True, native_handoff="same")
    dt, area = 1 / 48, host.area
    cells_all = sorted({cc for cs in c.seg_sump.values() for cc in cs})
    for V, pond in ((np.zeros(net.n), 0.02), (net.V_max() * 0.999, 0.02), (np.zeros(net.n), 0.0)):
        for cc in cells_all:
            host.pond[cc] = pond
        P = c._m47_plan(dt, np.asarray(V, float), cells_all)
        caps = _cap_of(c, net, np.asarray(V, float), dt, area)
        for s in net.segments:
            cs = c.seg_sump.get(s.sid, [])
            want = sum(min(host.pond[cc] / dt, max(caps[s.sid], 0.0)) for cc in cs) * dt * area if cs else 0.0
            assert abs(P[s.sid] - want) <= 1e-18, (s.sid, P[s.sid], want)


@pytest.mark.parametrize("cls", [PondingHost, PartialHost])
def test_D5_the_capture_is_the_evaluated_drain_under_full_acceptance_and_less_under_partial(r_c, cls):
    c, net, host, res, cks = _run(r_c, handoff="same", cls=cls, n_chunks=4)
    recs = [r for r in c.fb_iterates if r["retained"]]
    for r_ in recs:
        m = r_["m47"]
        if cls is PondingHost:
            assert np.allclose(m["capture_m3"], m["drain_evaluated_m3"], rtol=0, atol=1e-15)
        else:
            assert all(x <= y + 1e-15 for x, y in zip(m["capture_m3"], m["drain_evaluated_m3"]))
    if cls is PartialHost:                                            # the plan over-predicts; iterate 1 corrects it
        assert any(r_["it"] >= 1 for r_ in recs)


# ==== the cap oscillation (§11-1), expected flagged ==========================================================================================
def test_D6_a_binding_end_state_cap_alternates_and_the_chunk_is_flagged(r_c):
    """A nearly full segment and a large pond: the plan delivers the pond, the end-state cap then admits less; the unrelaxed update
    alternates. The chunk reaches the limit, is flagged, and its difference is carried."""
    c, net, cfg, host = _chain("pad", "loam", 0.25, 0.21, host=_make(r_c), feedback=dict(host=True, on_limit="flag", max_iter=6),
                               archive_iterates=True, native_handoff="same")
    c.dt_h = 1 / 48
    cells_all = sorted({cc for cs in c.seg_sump.values() for cc in cs})
    for cc in cells_all:
        host.pond[cc] = 0.5
    V0 = net.V_max() * 0.98
    res = c.run(t_end=1 / 48, rain=lambda t: 0.0, V0=V0)
    deliv = [r_["m47"]["delivered_m3"] for r_ in c.fb_iterates]
    tot = [sum(x) for x in deliv]
    assert res.fb_flag[1]                                             # flagged at the limit
    assert len(tot) >= 3 and (tot[0] - tot[1]) * (tot[1] - tot[2]) < 0  # it alternates
    C = res.seg_carry
    assert np.allclose(C[1], C[0] + res.seg_capture[1] - res.seg_delivered[1], rtol=0, atol=1e-15)


# ==== the carry, clipping and the debt (§10-2, §11-2) ========================================================================================
def test_D7_a_negative_carry_clips_the_delivery_and_persists_through_converged_chunks(r_c):
    c0, net, host0, res0, cks = _run(r_c, handoff="same", n_chunks=6)
    ck = cks[2]
    debt = {s.sid: -5.0 * (float(res0.seg_capture[3].max()) + TOL_CAP) for s in net.segments}
    ck2 = dict(ck, carry=debt)
    c, net2, cfg, host = _chain("pad", "loam", 0.25, 0.21, host=_make(r_c), feedback=FB, archive_iterates=True, native_handoff="same")
    c.dt_h = 1 / 48
    res = c.run(t_end=6 / 48, rain=lambda t: 0.0, start=ck2)
    A, R, C = res.seg_delivered, res.seg_capture, res.seg_carry
    assert np.all(A[1:] >= 0.0)
    assert np.all(C[0] < 0.0)
    for k in range(1, A.shape[0]):
        assert np.allclose(C[k], C[k - 1] + R[k] - A[k], rtol=0, atol=1e-15)
    assert (~res.fb_flag[1:].astype(bool)).all() and np.any(C[1:] < -TOL_CAP)   # converged chunks, the debt persists


def test_D8_a_restart_from_a_checkpoint_equals_the_uninterrupted_run(r_c):
    _c, net, _h, full, cks = _run(r_c, handoff="same", n_chunks=6)
    c, net2, cfg, host = _chain("pad", "loam", 0.25, 0.21, host=_make(r_c), feedback=FB, archive_iterates=True, native_handoff="same")
    c.dt_h = 1 / 48
    assert cks[3]["handoff"] == "same" and set(cks[3]["carry"]) == {s.sid for s in net.segments}
    res = c.run(t_end=6 / 48, rain=lambda t: 0.0, start=cks[3])
    assert np.array_equal(res.V_seg, full.V_seg[3:]) and np.array_equal(res.seg_delivered[1:], full.seg_delivered[4:])
    assert np.array_equal(res.seg_carry, full.seg_carry[3:])


@pytest.mark.parametrize("how", ["lag_ck_under_same", "same_ck_under_lag", "carry_missing", "carry_nan"])
def test_D9_checkpoints_across_handoffs_and_malformed_carries_are_refused(r_c, how):
    _c, net, _h, _res, cks_lag = _run(r_c, n_chunks=3)
    _c2, _n2, _h2, _res2, cks_same = _run(r_c, handoff="same", n_chunks=3)
    if how == "lag_ck_under_same":
        ck, hand = cks_lag[1], "same"
    elif how == "same_ck_under_lag":
        ck, hand = cks_same[1], "lag"
    elif how == "carry_missing":
        ck, hand = {k_: v_ for k_, v_ in cks_same[1].items() if k_ != "carry"}, "same"
    else:
        ck, hand = dict(cks_same[1], carry={s.sid: float("nan") for s in net.segments}), "same"
    c, net3, cfg, host = _chain("pad", "loam", 0.25, 0.21, host=_make(r_c), feedback=FB, archive_iterates=True, native_handoff=hand)
    c.dt_h = 1 / 48
    with pytest.raises(ValueError):
        c.run(t_end=3 / 48, rain=lambda t: 0.0, start=ck)


# ==== the iteration, the archive and Aitken (§10-3, §11-6) ==================================================================================
def test_D10_each_iterate_records_its_books_with_units_and_the_committed_iterate_is_the_evaluated_one(r_c):
    events = []
    c, net, host, res, cks = _run(r_c, handoff="same", cls=PartialHost, n_chunks=4, sink=events.append)
    for r_ in c.fb_iterates:
        m = r_["m47"]
        assert set(m) >= {"delivered_m3", "capture_m3", "carry_in_m3", "target_m3", "cap_resid_m3", "cap_resid_scaled", "drain_evaluated_m3",
                          "converged_capture", "limiting"}
        assert abs(m["cap_resid_scaled"] - m["cap_resid_m3"] / TOL_CAP) <= 1e-9 * max(1.0, m["cap_resid_scaled"])
        assert len(r_["resid_raw_m"]) == len(r_["resid_scaled"])      # the capture part is not in the metre residual
    recs = [r_ for r_ in c.fb_iterates if r_["retained"]]
    for k_, r_ in enumerate(recs):
        assert np.allclose(r_["m47"]["delivered_m3"], res.seg_delivered[k_ + 1], rtol=0, atol=0)
        assert np.allclose(r_["m47"]["capture_m3"], res.seg_capture[k_ + 1], rtol=0, atol=0)
    stream = [e["rec"] for e in events if e.get("event") == "iterate"]
    assert json.dumps([x["m47"] for x in stream], sort_keys=True) == json.dumps([x["m47"] for x in c.fb_iterates], sort_keys=True)


def test_D11_a_capture_residual_alone_keeps_the_chunk_iterating(r_c):
    """The partial host: the pressure parts pass at iterate 0 while the capture part fails; the chunk iterates. tol_p = 1e3 m makes
    the pressure parts pass at every iterate 0 (on the mock with the registered tol_p they never do: found at the code's first run,
    2026-11-17), so the capture part alone decides; the mock accepts less than the request at chunk 4 (its run-on has stopped)."""
    c, net, host, res, cks = _run(r_c, handoff="same", cls=PartialHost, n_chunks=6,
                                  feedback=dict(host=True, on_limit="flag", max_iter=16, tol_p=1e3))
    it0 = [r_ for r_ in c.fb_iterates if r_["it"] == 0]
    assert all(r_["resid_max"] <= 1.0 for r_ in it0)
    assert any(r_["m47"]["cap_resid_scaled"] > 1.0 for r_ in it0)
    n_it = {}
    for r_ in c.fb_iterates:
        n_it[r_["k"]] = n_it.get(r_["k"], 0) + 1
    for r_ in it0:                                                    # one iterate where the capture passes, more where it fails
        assert (n_it[r_["k"]] == 1) == (r_["m47"]["cap_resid_scaled"] <= 1.0), (r_["k"], n_it[r_["k"]])
    assert (~res.fb_flag[1:].astype(bool)).all()
    nxt = {(r_["k"], r_["it"]): r_ for r_ in c.fb_iterates}
    for (k_, it), r_ in nxt.items():                                  # the next iterate delivers the clipped target
        if (k_, it + 1) in nxt:
            assert np.allclose(nxt[(k_, it + 1)]["m47"]["delivered_m3"], r_["m47"]["target_m3"], rtol=0, atol=0)


def test_D12_aitken_sees_the_existing_components_only(r_c, monkeypatch):
    seen = []
    import pids_network.sidecar.coupler as cp
    real = cp.aitken_omega

    def spy(om, r_prev, rvec, **kw):
        seen.append((np.asarray(r_prev).size, np.asarray(rvec).size))
        return real(om, r_prev, rvec, **kw)
    monkeypatch.setattr(cp, "aitken_omega", spy)
    c, net, host, res, cks = _run(r_c, handoff="same", cls=PartialHost, n_chunks=3)
    n_exist = {len(r_["resid_scaled"]) for r_ in c.fb_iterates}
    assert seen and all(a == b and a in n_exist for a, b in seen)


# ==== failures and rollback (§10-3, §11-3) ==================================================================================================
@pytest.mark.parametrize("where", ["network", "host", "readback"])
def test_D13_a_failure_before_the_commit_point_restores_the_chunk_start_and_keeps_the_carry(r_c, monkeypatch, where):
    c, net, cfg, host = _chain("pad", "loam", 0.25, 0.21, host=_make(r_c, PartialHost), feedback=FB, archive_iterates=True,
                               native_handoff="same")
    c.dt_h = 1 / 48
    state = dict(n=0)
    cks = {}
    if where == "network":
        real = c.solver.run

        def boom(*a, **kw):
            state["n"] += 1
            if state["n"] == 4:
                raise RuntimeError("a toy network failure")
            return real(*a, **kw)
        monkeypatch.setattr(c.solver, "run", boom)
    elif where == "host":
        real = host.run_chunk

        def boom(dt, top, src):
            state["n"] += 1
            if state["n"] == 3:
                raise RuntimeError("a toy host failure")
            return real(dt, top, src)
        monkeypatch.setattr(host, "run_chunk", boom)
    else:
        real = c._readback

        def boom(*a, **kw):
            state["n"] += 1
            if state["n"] == 3:
                raise RuntimeError("a toy read-back failure")
            return real(*a, **kw)
        monkeypatch.setattr(c, "_readback", boom)
    with pytest.raises(RuntimeError):
        c.run(t_end=4 / 48, rain=lambda t: 0.0, on_chunk_start=lambda k, ck: cks.__setitem__(k, ck))
    last = cks[max(cks)]
    assert abs(host.t - last["t"]) <= 1e-12                           # the host is back at the failed chunk's start
    assert c._m47_carry == last["carry"]                              # the incoming carry kept, no new carry booked


# ==== the scope (§10-3, §11-3) ==============================================================================================================
@pytest.mark.parametrize("how", ["no_feedback", "host_false", "halve", "hold_rate", "supply", "picard", "beta", "prescribed",
                                 "two_pieces", "bad_value"])     # §12-1: 'axial' is no longer refused (D26, D27)
def test_D14_the_scope_refusals(r_c, how):
    kw = dict(feedback=FB, native_handoff="same")
    if how == "no_feedback":
        kw["feedback"] = None
    elif how == "host_false":
        kw["feedback"] = dict(host=False, on_limit="flag")
    elif how == "halve":
        kw["feedback"] = dict(host=True, on_limit="halve")
    elif how == "hold_rate":
        kw["feedback"] = dict(host=True, on_limit="flag", halving="hold_rate")
    elif how == "supply":
        kw["supply"] = lambda t0, t1: np.zeros(3)
    elif how == "picard":
        kw["picard"] = dict(max_iter=3, tol=0.02)
    elif how == "beta":
        kw["drain_q_hat_weight"] = 0.5
    elif how == "prescribed":
        kw["feedback"] = dict(host=False, on_limit="flag")
        kw["prescribed"] = dict(handoff="same", psi={}, capture=[])
    elif how == "bad_value":
        kw["native_handoff"] = "soon"
    hk = {}

    def make(cfg):
        h = PondingHost(cfg, 0.25, r_c=r_c, kernel_cols=(5, 6, 7), ring_cols=(4, 8), q_on=Q_ON)
        if how == "two_pieces":
            h.restart_split = 2
        return h
    with pytest.raises(ValueError):
        _chain("pad", "loam", 0.25, 0.21, host=make, archive_iterates=True, **kw, **hk)


def test_D15_the_probe_is_refused_under_M47(r_c):
    c, net, cfg, host = _chain("pad", "loam", 0.25, 0.21, host=_make(r_c), feedback=FB, archive_iterates=True, native_handoff="same")
    with pytest.raises(ValueError):
        c.run(t_end=1 / 48, rain=lambda t: 0.0, probe=lambda evaluate, info: None)


def test_D16_the_prescribed_handoff_is_unchanged():
    """The prescribed mode's handoff='same' is a separate parameter: a coupler with prescribed handoff and native_handoff absent builds
    as before (its own tests, test_w4b1e_timing.py, run in B)."""
    import inspect
    sig = inspect.signature(Coupler)
    assert sig.parameters["native_handoff"].default == "lag"


# ==== the second batch (prereg §10-6, §11-6): written after the first code, before any native run ===========================================
# The first batch (dc90529) did not cover every item of §10-6 / §11-6. These tests cover the rest: the capture at the evaluated (end-state)
# cap with a spill and a return, the policy scales, rain with and without a starting pond, nonfinite values, a positive initial carry with
# an early stop and the final carry, M44's realization and a restart with the M44 suffix, Aitken's inputs by value, a failure after the
# commit point, and the forwarding through the ladder.
def test_D17_the_capture_is_the_drain_at_the_end_state_cap_with_a_spill_and_a_return(r_c):
    """The cap binds at the evaluated (end) state; d_s_full = 0 spills the undrained pond; a full segment returns its overflow. Under full
    acceptance R = sum_c min(pond_0 / dt, max(cap(V_end), 0)) * dt * area at every iterate, independent of the spill and the return."""
    c0, *_ = _chain("pad", "loam", 0.25, 0.21, host=_make(r_c), feedback=FB, native_handoff="same")
    cells_all = sorted({cc for cs in c0.seg_sump.values() for cc in cs})
    nx = c0.host.nx
    spill_to = {cc: (cc[0], cc[1] + 1 if cc[1] + 1 < nx and (cc[0], cc[1] + 1) not in cells_all else cc[1] - 1) for cc in cells_all}
    assert not set(spill_to.values()) & set(cells_all)
    c, net, cfg, host = _chain("pad", "loam", 0.25, 0.21, host=_make(r_c), feedback=dict(host=True, on_limit="flag", max_iter=6),
                               archive_iterates=True, native_handoff="same", d_s=0.002, d_s_full=0.0, spill_to=spill_to)
    c.dt_h = 1 / 48
    for cc in cells_all:
        host.pond[cc] = 0.5
    V0 = net.V_max() * 0.98
    dt, area = 1 / 48, host.area
    res = c.run(t_end=1 / 48, rain=lambda t: 0.0, V0=V0)
    seen_spill = seen_return = seen_cap = False
    for r_ in c.fb_iterates:
        V_end = 2.0 * np.asarray(r_["V_mid_out"]) - V0
        caps = _cap_of(c, net, V_end, dt, area)
        for k, s in enumerate(net.segments):
            cs = c.seg_sump.get(s.sid, [])
            want = sum(min(0.5 / dt, max(caps[s.sid], 0.0)) for _cc in cs) * dt * area if cs else 0.0
            assert abs(r_["m47"]["capture_m3"][k] - want) <= 1e-12 * max(1.0, want), (r_["it"], s.sid, r_["m47"]["capture_m3"][k], want)
            assert abs(r_["m47"]["drain_evaluated_m3"][k] - r_["m47"]["capture_m3"][k]) <= 1e-15
        seen_spill |= r_["host"]["spill_m3_per_d"] > 0.0
        seen_return |= r_["host"]["return_m3_per_d"] > 0.0
        seen_cap |= any(r_["host"]["cap_bound"])
    assert seen_spill and seen_return and seen_cap
    C = res.seg_carry
    assert np.allclose(C[1], C[0] + res.seg_capture[1] - res.seg_delivered[1], rtol=0, atol=1e-15)


class PolicyHost(PondingHost):
    """The ponding mock with a top pressure below every trip level: the drain policy's ladder runs to its last scale."""
    def top_pressure(self, cells):
        return [-100.0 for _ in cells]


@pytest.mark.parametrize("scales,last", [((0.5,), 0.5), ((0.0,), 0.0), ((1.0, 0.5, 0.0), 0.0)])
def test_D18_the_policy_scale_reaches_the_capture_and_the_plan_stays_at_scale_one(r_c, scales, last):
    c, net, cfg, host = _chain("pad", "loam", 0.25, 0.21, host=_make(r_c, PolicyHost), feedback=FB, archive_iterates=True,
                               native_handoff="same", drain_policy=dict(p_trip=-10.0, scales=scales))
    c.dt_h = 1 / 48
    cells_all = sorted({cc for cs in c.seg_sump.values() for cc in cs})
    for cc in cells_all:
        host.pond[cc] = 0.01
    res = c.run(t_end=3 / 48, rain=lambda t: 0.0)
    assert (~res.fb_flag[1:].astype(bool)).all()
    for r_ in c.fb_iterates:
        m = r_["m47"]
        assert r_["host"]["scale_index"] == len(scales) - 1
        assert not any(r_["host"]["cap_bound"])
        for k in range(net.n):
            assert abs(m["capture_m3"][k] - last * m["plan_m3"][k]) <= 1e-15 * max(1.0, m["plan_m3"][k])
            assert abs(m["drain_evaluated_m3"][k] - m["capture_m3"][k]) <= 1e-15
    recs = [r_ for r_ in c.fb_iterates if r_["retained"]]
    for k_, r_ in enumerate(recs):
        assert np.allclose(res.seg_delivered[k_ + 1], res.seg_capture[k_ + 1], rtol=0, atol=TOL_CAP)
    if last < 1.0:                                                   # the plan (scale 1) over-predicts; the chunk iterates
        first = [r_ for r_ in c.fb_iterates if r_["it"] == 0 and sum(r_["m47"]["plan_m3"]) > 0.0]
        assert first and all(r_["m47"]["cap_resid_scaled"] > 1.0 for r_ in first)


@pytest.mark.parametrize("pond0", [0.0, 0.02])
def test_D19_rain_with_and_without_a_starting_pond(r_c, pond0):
    c, net, cfg, host = _chain("pad", "loam", 0.25, 0.21, host=_make(r_c), feedback=FB, archive_iterates=True, native_handoff="same")
    c.dt_h = 1 / 48
    cells_all = sorted({cc for cs in c.seg_sump.values() for cc in cs})
    for cc in cells_all:
        host.pond[cc] = pond0
    cks = {}
    res = c.run(t_end=4 / 48, rain=lambda t: 0.3, on_chunk_start=lambda k, ck: cks.__setitem__(k, ck))
    dt, area = 1 / 48, host.area
    assert (~res.fb_flag[1:].astype(bool)).all()
    for r_ in c.fb_iterates:
        ck = cks[r_["k"]]
        caps = _cap_of(c, net, np.asarray(ck["V"], float), dt, area)
        pond = ck["host"]["pond"]
        for k, s in enumerate(net.segments):
            cs = c.seg_sump.get(s.sid, [])
            want = sum(min(pond[cc] / dt, max(caps[s.sid], 0.0)) for cc in cs) * dt * area if cs else 0.0
            assert abs(r_["m47"]["plan_m3"][k] - want) <= 1e-18
            assert abs(r_["m47"]["drain_evaluated_m3"][k] - r_["m47"]["capture_m3"][k]) <= 1e-15
    assert res.seg_capture[1:].sum() > 0.0
    if pond0 > 0.0:
        assert res.seg_delivered[1].sum() > 0.0                      # the starting pond is delivered in chunk 0


class BadHost(PondingHost):
    """Removes a nonfinite volume at the third chunk."""
    def __init__(self, *a, bad=float("nan"), **kw):
        super().__init__(*a, **kw)
        self.bad = bad

    def run_chunk(self, dt, top, src):
        t0 = self.t
        super().run_chunk(dt, top, src)
        if t0 >= 2 / 48 - 1e-12:
            for cc in self.sump:
                self.removed[cc] = self.bad


@pytest.mark.parametrize("bad", [float("nan"), float("inf")])
def test_D20_a_nonfinite_capture_is_a_failure_before_the_commit_point(r_c, bad):
    c, net, cfg, host = _chain("pad", "loam", 0.25, 0.21, host=_make(r_c, BadHost, bad=bad), feedback=FB, archive_iterates=True,
                               native_handoff="same")
    c.dt_h = 1 / 48
    cks = {}
    with pytest.raises(RuntimeError):
        c.run(t_end=4 / 48, rain=lambda t: 0.0, on_chunk_start=lambda k, ck: cks.__setitem__(k, ck))
    last = cks[max(cks)]
    assert max(cks) == 2 and abs(host.t - last["t"]) <= 1e-12
    assert c._m47_carry == last["carry"]
    assert all(np.isfinite(x) for r_ in c.fb_iterates if r_["k"] < 2 for x in r_["m47"]["capture_m3"])


def test_D21_a_positive_initial_carry_is_delivered_and_an_early_stop_keeps_the_final_carry(r_c):
    _c, net, _h, full, cks = _run(r_c, handoff="same", n_chunks=6)
    plus = {s.sid: 1e-4 for s in net.segments}
    c, net2, cfg, host = _chain("pad", "loam", 0.25, 0.21, host=_make(r_c), feedback=FB, archive_iterates=True, native_handoff="same")
    c.dt_h = 1 / 48
    ends = {}
    res = c.run(t_end=6 / 48, rain=lambda t: 0.0, start=dict(cks[2], carry=plus), final_checkpoint=True,
                on_chunk_start=lambda k, ck: ends.__setitem__(k, ck), stop_when=lambda k, info: "stop" if k == 1 else None)
    A, R, C = res.seg_delivered, res.seg_capture, res.seg_carry
    assert c.stopped is not None and A.shape[0] == 3
    assert np.all(C[0] == 1e-4)
    assert np.allclose(A[1], R[1] + 1e-4, rtol=0, atol=TOL_CAP) and np.abs(C[1]).max() <= TOL_CAP
    assert abs(res.ledger["pending"] - C[-1].sum()) <= 1e-15 and abs(res.ledger["pending0"] - C[0].sum()) <= 1e-15
    fin = ends[max(ends)]
    assert fin["handoff"] == "same" and np.allclose([fin["carry"][s.sid] for s in net.segments], C[-1], rtol=0, atol=0)


def test_D22_M44_is_realized_under_M47_and_a_restart_with_the_M44_suffix_equals_the_uninterrupted_run(r_c):
    from pids_network.sidecar.coupler import BASE_UNIT
    sched = [1 / 48] * 6
    ctl = [dict(radial_frac=(1 / 64 if k % 2 == 0 else 1 / 32), host_cap=BASE_UNIT * (1000 + 10 * k), substeps=(20 if k % 2 == 0 else 10))
           for k in range(6)]
    c, net, cfg, host = _chain("pad", "loam", 0.25, 0.21, host=_make(r_c), feedback=FB, archive_iterates=True, native_handoff="same")
    c.dt_h = 1 / 48
    cks = {}
    full = c.run(t_end=6 / 48, rain=lambda t: 0.0, schedule=sched, chunk_controls=ctl, on_chunk_start=lambda k, ck: cks.__setitem__(k, ck))
    m = c.m44_arrays()
    assert np.array_equal(m["m44_radial_frac"], [x["radial_frac"] for x in ctl])
    assert np.array_equal(m["m44_host_cap"], [x["host_cap"] for x in ctl]) and np.array_equal(m["m44_substeps"], [x["substeps"] for x in ctl])
    c2, net2, cfg2, host2 = _chain("pad", "loam", 0.25, 0.21, host=_make(r_c), feedback=FB, archive_iterates=True, native_handoff="same")
    c2.dt_h = 1 / 48
    res = c2.run(t_end=6 / 48, rain=lambda t: 0.0, schedule=sched[3:], chunk_controls=ctl[3:], start=cks[3])
    assert np.array_equal(res.V_seg, full.V_seg[3:]) and np.array_equal(res.seg_delivered[1:], full.seg_delivered[4:])
    assert np.array_equal(res.seg_capture[1:], full.seg_capture[4:]) and np.array_equal(res.seg_carry, full.seg_carry[3:])
    m2 = c2.m44_arrays()
    assert np.array_equal(m2["m44_substeps"], m["m44_substeps"][3:])


def test_D23_aitken_sees_the_existing_residuals_by_value(r_c, monkeypatch):
    seen = []
    import pids_network.sidecar.coupler as cp
    real = cp.aitken_omega

    def spy(om, r_prev, rvec, **kw):
        seen.append((np.array(r_prev, float).copy(), np.array(rvec, float).copy()))
        return real(om, r_prev, rvec, **kw)
    monkeypatch.setattr(cp, "aitken_omega", spy)
    c, net, host, res, cks = _run(r_c, handoff="same", cls=PartialHost, n_chunks=5)
    pairs = [(np.array(a["resid_scaled"]), np.array(b["resid_scaled"])) for a, b in zip(c.fb_iterates, c.fb_iterates[1:])
             if a["k"] == b["k"] and b["it"] == a["it"] + 1]
    assert seen
    for rp, rv in seen:
        assert any(np.array_equal(rp, p) and np.array_equal(rv, q) for p, q in pairs)


def test_D24_a_failure_after_the_commit_point_stops_the_run_and_publishes_no_carry(r_c, monkeypatch):
    events = []
    c, net, cfg, host = _chain("pad", "loam", 0.25, 0.21, host=_make(r_c), feedback=FB, archive_iterates=True, native_handoff="same")
    c.dt_h = 1 / 48
    c.iterate_sink = events.append
    real = c._chunk_commit

    def boom(k, t0, dt, t1, flagged):
        if k == 2:
            raise RuntimeError("a toy publication failure")
        return real(k, t0, dt, t1, flagged)
    monkeypatch.setattr(c, "_chunk_commit", boom)
    cks = {}
    with pytest.raises(RuntimeError):
        c.run(t_end=4 / 48, rain=lambda t: 0.0, on_chunk_start=lambda k, ck: cks.__setitem__(k, ck))
    assert any(e.get("event") == "accept" and e["k"] == 2 for e in events)
    assert not any(e.get("event") == "chunk_commit" and e["k"] == 2 for e in events)
    assert c._m47_carry == cks[2]["carry"]                           # the published carry is chunk 2's incoming one


def test_D25_the_ladder_forwards_the_option_only_when_it_is_on(monkeypatch):
    w = _ladder()
    got = []

    class Spy:
        def __init__(self, *a, **kw):
            got.append(kw)
    monkeypatch.setattr(w, "Coupler", Spy)
    cfg = w.box("pad", "loam", 0.25, sumps=True)
    w.coupler_for(cfg, "pad", 0.21, host=None)
    w.coupler_for(cfg, "pad", 0.21, host=None, native_handoff="same")
    assert "native_handoff" not in got[0] and got[1]["native_handoff"] == "same"

    class Stop(Exception):
        pass
    seen = {}

    def fake_for(*a, **kw):
        seen.update(kw)
        raise Stop
    monkeypatch.setattr(w, "coupler_for", fake_for)
    monkeypatch.setattr(w.ph, "ParFlowHost", lambda *a, **kw: None)
    for val in ("lag", "same"):
        seen.clear()
        with pytest.raises(Stop):
            w.run_coupled(cfg, "pad", 0.21, "/nonexistent", native_handoff=val)
        assert seen["native_handoff"] == val


# ==== §12-1 (Arik's 'Amend: allow axial', 2026-11-18): M47 under capacity_law 'axial' (M24), the references' law ===========================
def _axial_cap(c, net, V, dt, area, ex):
    """The host step's M24 cap per segment [m/d per cell], by independent arithmetic: ((V_max - V) / dt + q_out + max(-link_in, 0) +
    max(E, 0)) / (n area) at the network state V and the exchange E [m^3/d]."""
    h = net.h_of_V(V)
    q_out, _ = net.outlet_flows(h)
    lin = net.net_link_inflow(h)
    caps = {}
    for k, s in enumerate(net.segments):
        cs = c.seg_sump.get(s.sid, [])
        if not cs:
            continue
        q_seg = float(sum(q_out[m] for m, (idx, _o) in enumerate(net.outlets) if idx == k))
        caps[s.sid] = ((s.V_max - V[k]) / dt + q_seg + max(-float(lin[k]), 0.0) + max(float(ex[k]), 0.0)) / (len(cs) * area)
    return caps


def test_D26_the_axial_plan_is_the_M24_cap_at_the_chunk_start_with_the_last_booked_exchange(r_c):
    c, net, cfg, host = _chain("pad", "loam", 0.25, 0.21, host=_make(r_c), feedback=FB, archive_iterates=True, native_handoff="same",
                               capacity_law="axial")
    dt, area = 1 / 48, host.area
    cells_all = sorted({cc for cs in c.seg_sump.values() for cc in cs})
    ex = np.linspace(-0.02, 0.05, net.n)                                  # m^3/d: negative and positive parts
    binding = 0
    for V, pond in ((np.zeros(net.n), 0.02), (net.V_max() * 0.999, 0.02), (net.V_max() * 0.97, 0.5)):
        for cc in cells_all:
            host.pond[cc] = pond
        for e_ in (None, ex):
            P = c._m47_plan(dt, np.asarray(V, float), cells_all, e_)
            caps = _axial_cap(c, net, np.asarray(V, float), dt, area, np.zeros(net.n) if e_ is None else e_)
            for s in net.segments:
                cs = c.seg_sump.get(s.sid, [])
                want = sum(min(host.pond[cc] / dt, max(caps[s.sid], 0.0)) for cc in cs) * dt * area if cs else 0.0
                assert abs(P[s.sid] - want) <= 1e-18, (s.sid, P[s.sid], want)
                binding += int(bool(cs) and caps[s.sid] < pond / dt)
    assert binding > 0                                                     # the cap binds somewhere: the extra terms are exercised


@pytest.mark.parametrize("cls", [PondingHost, PartialHost])
def test_D27_an_axial_M47_run_keeps_the_books_and_captures_the_drain_at_the_evaluated_M24_cap(r_c, cls):
    c, net, host, res, cks = _run(r_c, handoff="same", cls=cls, capacity_law="axial", n_chunks=6)
    A, R, C = res.seg_delivered, res.seg_capture, res.seg_carry
    for k in range(1, A.shape[0]):
        assert np.allclose(C[k], C[k - 1] + R[k] - A[k], rtol=0, atol=1e-15)
    assert (~res.fb_flag[1:].astype(bool)).all() and np.abs(C[-1]).max() <= TOL_CAP and A[1:].sum() > 0.0
    assert abs(res.ledger["pending"] - C[-1].sum()) <= 1e-15
    dt, area = 1 / 48, host.area
    for r_ in c.fb_iterates:
        m = r_["m47"]
        ck = cks[r_["k"]]
        V0 = np.asarray(ck["V"], float)
        V_end = 2.0 * np.asarray(r_["V_mid_out"]) - V0
        caps = _axial_cap(c, net, V_end, dt, area, np.asarray(r_["accepted"], float))
        pond = ck["host"]["pond"]
        for k, s in enumerate(net.segments):
            cs = c.seg_sump.get(s.sid, [])
            drain = sum(min(pond[cc] / dt, max(caps[s.sid], 0.0)) for cc in cs) * dt * area if cs else 0.0
            assert abs(m["drain_evaluated_m3"][k] - drain) <= 1e-12 * max(1.0, drain), (r_["k"], r_["it"], s.sid)
            if cls is PondingHost:
                assert abs(m["capture_m3"][k] - drain) <= 1e-15 * max(1.0, drain)
            else:
                assert m["capture_m3"][k] <= drain + 1e-15
        caps0 = _axial_cap(c, net, V0, dt, area, np.asarray(ck["exch_rate"], float))      # the plan: the chunk start, the last booked exchange
        for k, s in enumerate(net.segments):
            cs = c.seg_sump.get(s.sid, [])
            want = sum(min(pond[cc] / dt, max(caps0[s.sid], 0.0)) for cc in cs) * dt * area if cs else 0.0
            assert abs(m["plan_m3"][k] - want) <= 1e-18, (r_["k"], s.sid)
