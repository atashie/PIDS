"""W4b-3d (prereg docs/plans/2026-12-10-W4b-3d-capture-iteration-prereg.md §4, §11-5, §12-4): M52, the opt-in relaxed capture delivery,
written before the code. `feedback["capture_relax"] = w` (finite, 0 < w <= 1, only under M47): later evaluations deliver
A + w (T - A) with T M47's clipped target; absent or w = 1 runs M47's own assignment, bit for bit; the convergence test, the carry and the
transactions stay M47's. On W4b-2g's pad mock and W4b-3c's RC-chain mock, no ParFlow."""
import json

import numpy as np
import pytest

from test_w4b2g_coupler import r_c, DT                                     # noqa: E402,F401
from test_w4b3b_coupler import FB, FBR, _window                            # noqa: E402
from test_w4b3c_carry import _g3c, _rc, _same, HOST_SCI                    # noqa: E402
from test_w4b_extensions import _ladder                                    # noqa: E402

SER = ("times", "V_seg", "seg_carry", "seg_delivered", "seg_capture", "exchange_rate", "fb_flag", "fb_resid", "fb_iters", "outlet_vol",
       "network_inflow", "pond_sump")


def _js(x):
    return json.dumps(x, sort_keys=True, default=repr)


def _series_equal(a, b):
    return [f for f in SER if not np.array_equal(np.asarray(getattr(a, f)), np.asarray(getattr(b, f)))]


# ==== M52-1: absent and w = 1 are M47, bit for bit ===========================================================================================
def test_M52_1_absent_and_one_are_M47_bit_for_bit_on_the_pad_and_RC_chains(r_c):
    c0, a, ev0, ck0, s0 = _g3c(r_c, FB)
    c1, b, ev1, ck1, s1 = _g3c(r_c, dict(FB, capture_relax=1.0))
    assert _series_equal(a, b) == [] and _js(c0.fb_iterates) == _js(c1.fb_iterates) and _js(ev0) == _js(ev1)
    assert all(_same(ck0[k_], ck1[k_]) for k_ in ck0)
    d0, x, cka, _i = _rc(r_c, dict(on_limit="flag"))
    d1, y, ckb, _j = _rc(r_c, dict(on_limit="flag", capture_relax=1.0))
    assert _series_equal(x, y) == [] and _js(d0.fb_iterates) == _js(d1.fb_iterates)
    assert sorted(cka) == sorted(ckb) and all(_same(cka[k_], ckb[k_]) for k_ in cka)


# ==== M52-2, M52-3: the relaxed delivery from the second evaluation; the unrelaxed mismatch decides ===========================================
def _by_attempt(c):
    out = {}
    for r_ in c.fb_iterates:
        out.setdefault((r_["k"], r_["attempt"]), []).append(r_)
    return {k_: sorted(v, key=lambda r_: r_["it"]) for k_, v in out.items()}


def test_M52_2_the_first_evaluation_is_M47s_and_later_deliveries_are_relaxed(r_c):
    d1, x, cka, _i = _rc(r_c, dict(on_limit="flag"))
    dh, y, ckb, _j = _rc(r_c, dict(on_limit="flag", capture_relax=0.5))
    first = [(k_, v[0]) for k_, v in _by_attempt(dh).items()]
    k0 = sorted(_by_attempt(dh))[0]
    assert _js(_by_attempt(d1)[k0][0]) == _js(_by_attempt(dh)[k0][0])     # the run's first evaluation: nothing relaxed yet
    moved = 0
    for key, ev in _by_attempt(dh).items():
        for e0, e1 in zip(ev[:-1], ev[1:]):
            A0, T0, A1 = (np.asarray(e_["m47"][f], float) for e_, f in ((e0, "delivered_m3"), (e0, "target_m3"), (e1, "delivered_m3")))
            assert np.array_equal(A1, A0 + 0.5 * (T0 - A0))                  # A_{i+1} = A_i + w (T_i - A_i), the clipped target
            moved += int(np.any(T0 != A0))
            for e_ in (e0, e1):
                m = e_["m47"]
                gap = np.abs(np.asarray(m["delivered_m3"], float) - np.asarray(m["target_m3"], float))
                assert m["cap_resid_m3"] == float(gap.max())                 # convergence reads the unrelaxed mismatch
    assert moved > 0 and first                                               # the relaxation acted somewhere (not vacuous)


def test_M52_3_the_carry_is_M47s_signed_recurrence(r_c):
    dh, y, ckb, _j = _rc(r_c, dict(on_limit="flag", capture_relax=0.5))
    car, cap, dl = (np.asarray(getattr(y, f), float) for f in ("seg_carry", "seg_capture", "seg_delivered"))
    for k_ in range(1, car.shape[0]):
        assert np.array_equal(car[k_], car[k_ - 1] + cap[k_] - dl[k_])


def _rc_from(r_c, fb_change, start, t_end):
    """W4b-3c's RC chain (`_rc`), resumed from a chunk-start checkpoint with a fresh host."""
    _ladder()
    import w4b3 as b3
    from test_w4b2g_coupler import PolicyPieced
    sp = b3.case_spec("rc_loam_dry")
    host = PolicyPieced(sp["cfg"], 3.0, r_c=r_c, kernel_cols=(5, 6, 7), ring_cols=(4, 8), q_on=(lambda t: 3.0 if t < 2 / 48 - 1e-12 else 0.0),
                        m=2, p_end=-1.0)
    kw = b3.coupler_kw(b3.g2r_kw("rc_loam_dry", "L1"))
    kw.update(elevation=False, submodel_dt_frac=1 / 8)
    kw["feedback"] = dict(kw["feedback"], **fb_change)
    saved = b3.w.N_SUB
    b3.w.N_SUB = 24
    try:
        c, net, info, rain, dd = b3.w.coupler_for(sp["cfg"], "rc", sp["S_eff"], host, **kw)
    finally:
        b3.w.N_SUB = saved
    c.dt_h_fn, c.dt_h, c.adaptive_ratio = None, 1 / 48, None
    return c, c.run(t_end=t_end, rain=lambda t: 0.0, start=start)


@pytest.mark.parametrize("debt", [-0.002, -0.004])
def test_M52_2b_clipping_the_first_delivery_and_the_target_at_half_weight(r_c, debt):
    """Chunk 1 of the RC chain (plan 1.5625e-3, capture 3.125e-3 m^3 per segment) resumed with a debt on every segment: at -0.002 the
    first delivery max(P + c, 0) clips to 0 and the relaxed deliveries climb toward the clipped target; at -0.004 the target
    max(R + c, 0) clips to 0, nothing is delivered, and the carry stays signed (the debt reported apart, not clipped)."""
    import copy
    d1, x, cka, _i = _rc(r_c, dict(on_limit="flag"))
    st = copy.deepcopy(cka[1])
    st["carry"] = {sid: float(debt) for sid in st["carry"]}
    c, res = _rc_from(r_c, dict(on_limit="flag", capture_relax=0.5), st, 2 / 48)
    b_ = _by_attempt(c)
    assert sorted(b_) == [(0, 0)]                                                                   # the resumed chunk, one attempt
    ev = b_[(0, 0)]
    P, R0, A0, T0 = (np.asarray(ev[0]["m47"][f], float) for f in ("plan_m3", "capture_m3", "delivered_m3", "target_m3"))
    assert np.array_equal(A0, np.maximum(P + debt, 0.0)) and np.all(P + debt < 0)                # the first delivery clipped
    for e0, e1 in zip(ev[:-1], ev[1:]):
        m0 = e0["m47"]
        A_, R_, c_, T_ = (np.asarray(m0[f], float) for f in ("delivered_m3", "capture_m3", "carry_in_m3", "target_m3"))
        assert np.array_equal(T_, np.maximum(R_ + c_, 0.0))                                      # the clipped target
        assert np.array_equal(np.asarray(e1["m47"]["delivered_m3"], float), A_ + 0.5 * (T_ - A_))
    if debt == -0.004:
        assert np.all(R0 + debt < 0) and np.all(T0 == 0.0) and len(ev) >= 1
    else:
        assert np.all((R0 + debt > 0) | (R0 == 0.0)) and np.any(R0 + debt > 0) and len(ev) >= 2   # two segments capture nothing and np.any(np.asarray(ev[1]["m47"]["delivered_m3"], float) > 0)
    car, cap, dl = (np.asarray(getattr(res, f), float) for f in ("seg_carry", "seg_capture", "seg_delivered"))
    assert np.array_equal(car[0], np.full(car.shape[1], debt)) and np.array_equal(car[1], car[0] + cap[1] - dl[1])
    if debt == -0.004:
        assert np.all(car[1] < 0)                                                                   # signed: the debt stays


# ==== M52-4: validation ======================================================================================================================
@pytest.mark.parametrize("w", [0.0, 1.5, float("nan"), "x", -0.1])
def test_M52_4_a_bad_weight_refuses(r_c, w):
    with pytest.raises(ValueError, match="capture_relax"):
        _rc(r_c, dict(on_limit="flag", capture_relax=w))


def test_M52_4b_without_M47_it_refuses(r_c):
    from test_w4b1d_stability import _chain
    from test_w4b2g_coupler import _make
    with pytest.raises(ValueError, match="capture_relax"):
        _chain("pad", "loam", 0.25, 0.21, host=_make(r_c, m=1), feedback=dict(FB, capture_relax=0.5), native_handoff="lag")


# ==== M52-5: the refinement transaction at w = 0.5 ============================================================================================
def test_M52_5_a_refined_chunk_equals_its_prescribed_sub_chunks_at_half_weight(r_c):
    dt_ = 1 / 48
    inj = lambda t_host, d: (2 * dt_ + 1e-12 < t_host <= 3 * dt_ + 1e-12) and d > 0.75 * dt_   # noqa: E731
    c, a, cka, info = _rc(r_c, dict(on_limit="refine", max_refine=2, capture_relax=0.5), inject=inj)
    assert any(abs(x["t"] - 2 * dt_) <= 1e-9 and x["depth"] == 0 for x in c.refine_log)
    ret = sorted((r_ for r_ in c.fb_iterates if r_.get("retained")), key=lambda r_: (r_["t"], r_["k"]))
    c2, b, ckb, _i = _rc(r_c, dict(on_limit="flag", capture_relax=0.5), schedule=[float(r_["dt"]) for r_ in ret])
    assert len(a.times) == len(b.times) and _series_equal(a, b) == []
    for k_ in cka:
        x, y = cka[k_], ckb[k_]
        assert all(_same(x[f], y[f]) for f in y if f not in ("refine_meta", "host")) and all(_same(x["host"][f], y["host"][f]) for f in HOST_SCI)


# ==== M52-6: a piece failure and a restart at w = 0.5 ========================================================================================
def _rc_fail(r_c, fail, w=0.5):
    import test_w4b3c_carry as tc
    from test_w4b_extensions import _ladder
    _ladder()
    import w4b3 as b3
    from test_w4b2g_coupler import PolicyPieced
    sp = b3.case_spec("rc_loam_dry")
    host = PolicyPieced(sp["cfg"], 3.0, r_c=r_c, kernel_cols=(5, 6, 7), ring_cols=(4, 8), q_on=(lambda t: 3.0 if t < 2 / 48 - 1e-12 else 0.0),
                        m=2, p_end=-1.0, fail_piece=fail[0], fail_chunk=fail[1])
    kw = b3.coupler_kw(b3.g2r_kw("rc_loam_dry", "L1"))
    kw.update(elevation=False, submodel_dt_frac=1 / 8)
    kw["feedback"] = dict(kw["feedback"], capture_relax=w)
    saved = b3.w.N_SUB
    b3.w.N_SUB = 24
    try:
        c, net, info, rain, dd = b3.w.coupler_for(sp["cfg"], "rc", sp["S_eff"], host, **kw)
    finally:
        b3.w.N_SUB = saved
    c.dt_h_fn, c.dt_h, c.adaptive_ratio = None, 1 / 48, None
    cks = {}
    with pytest.raises(RuntimeError):
        c.run(t_end=4 / 48, rain=lambda t: 0.0, on_chunk_start=lambda k_, ck: cks.__setitem__(k_, ck))
    assert tc is not None
    return c, host, cks


def test_M52_6_a_piece_failure_restores_the_chunk_start_with_its_carry(r_c):
    c, host, cks = _rc_fail(r_c, fail=(1, 2))
    last = cks[max(cks)]
    assert max(cks) == 2 and abs(host.t - last["t"]) <= 1e-12 and c._m47_carry == last["carry"]


def test_M52_7_a_run_resumed_from_a_checkpoint_equals_the_uninterrupted_one(r_c):
    from test_w4b1d_stability import _chain
    from test_w4b2g_coupler import _run, _make
    fb = dict(FB, capture_relax=0.5)
    c, net, host, full, cks = _run(r_c, m=2, n_chunks=6, feedback=fb)
    c2, net2, cfg, host2 = _chain("pad", "loam", 0.25, 0.21, host=_make(r_c, m=2), feedback=fb, archive_iterates=True,
                                  native_handoff="same", drain_pieces=2, drain_mode="refresh")
    c2.dt_h = DT
    res = c2.run(t_end=6 * DT, rain=lambda t: 0.0, start=cks[3])
    assert np.array_equal(res.V_seg, full.V_seg[3:]) and np.array_equal(res.seg_delivered[1:], full.seg_delivered[4:])
    assert np.array_equal(res.seg_carry, full.seg_carry[3:])
