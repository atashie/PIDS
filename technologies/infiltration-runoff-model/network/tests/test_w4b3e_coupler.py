"""W4b-3e (prereg docs/plans/2026-12-12-W4b-3e-capture-budget-prereg.md §2, §11-5): G4's larger budget on the coupler's mocks, written
before the driver. The coupler is unchanged (`max_iter` is an existing setting); these tests pin the behaviour the package relies on:
convergence before the old limit is bit for bit; an unconverged eighth evaluation continues; convergence at 9 and at exactly 32 commits
without refinement; non-convergence at 32 refines below the depth limit and is booked flagged at it, or at the floor; a head-only trigger
continues; a refinement after a continued attempt equals its prescribed halves. On W4b-2g's pad mock and W4b-3c's RC-chain mock."""
import collections
import json

import numpy as np
import pytest

from test_w4b2g_coupler import r_c, DT                                     # noqa: E402,F401
from test_w4b3b_coupler import FB                                          # noqa: E402
from test_w4b3c_carry import _g3c, _same, HOST_SCI                         # noqa: E402
from test_w4b_extensions import _ladder                                    # noqa: E402

SER = ("times", "V_seg", "seg_carry", "seg_delivered", "seg_capture", "exchange_rate", "fb_flag", "fb_resid", "fb_iters", "outlet_vol",
       "network_inflow", "pond_sump")
D48 = 1 / 48


def _series_equal(a, b):
    return [f for f in SER if not np.array_equal(np.asarray(getattr(a, f)), np.asarray(getattr(b, f)))]


def _rc_build(r_c, fb_change):
    """W4b-3c's RC chain (`_rc`), built and not run."""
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
    c.dt_h_fn, c.dt_h, c.adaptive_ratio = None, D48, None
    return c


def _count_capture(c, hold):
    """The capture is held unconverged for the first hold(t_end, dt) evaluations of each attempt, counted per (end time, length)."""
    real = c._m47_books
    seen = collections.Counter()

    def m47b(dt, hs, captured, A, carry):
        R, tg, rec = real(dt, hs, captured, A, carry)
        key = (round(float(c.host.t), 9), round(float(dt), 12))
        seen[key] += 1
        if seen[key] <= hold(c.host.t, dt):
            rec = dict(rec, cap_resid_m3=max(rec["cap_resid_m3"], 1e-4), cap_resid_scaled=max(rec["cap_resid_scaled"], 1e3), converged_capture=False)
        return R, tg, rec
    c._m47_books = m47b
    return seen


def _run(c, n_chunks=4, schedule=None):
    cks = {}
    res = c.run(t_end=n_chunks / 48, rain=lambda t: 0.0, schedule=schedule, on_chunk_start=lambda k_, ck: cks.__setitem__(k_, ck))
    return res, cks


def _by_attempt(c):
    out = collections.defaultdict(list)
    for r_ in c.fb_iterates:
        out[(r_["k"], r_["attempt"])].append(r_)
    return {k_: sorted(v, key=lambda r_: r_["it"]) for k_, v in out.items()}


def _chunk0(t_end, dt, n):
    """Hold the first chunk's full-length attempt for n - 1 evaluations."""
    return n - 1 if (abs(t_end - D48) < 1e-9 and abs(dt - D48) < 1e-12) else 0


# ==== E1-E3: the budget decides where G3 refined ============================================================================================
@pytest.mark.parametrize("n", [9, 32])
def test_E1_convergence_after_eight_commits_without_refinement(r_c, n):
    c8 = _rc_build(r_c, dict(on_limit="refine", max_refine=2))
    _count_capture(c8, lambda t, dt: _chunk0(t, dt, n))
    res8, _k = _run(c8)
    assert any(abs(x["t"]) < 1e-12 and x["depth"] == 0 for x in c8.refine_log)          # G3 (8): the chunk refines
    c32 = _rc_build(r_c, dict(on_limit="refine", max_refine=2, max_iter=32))
    _count_capture(c32, lambda t, dt: _chunk0(t, dt, n))
    res32, _k = _run(c32)
    assert not any(abs(x["t"]) < 1e-12 for x in c32.refine_log)                          # G4 (32): it continues and converges
    ev = _by_attempt(c32)[(0, 0)]
    assert len(ev) == n and ev[-1].get("retained") and not bool(np.asarray(res32.fb_flag)[1])
    assert ev[7].get("omega_out") is not None and np.isfinite(ev[7]["omega_out"])      # the eighth continued (its outgoing weight)


def test_E2_non_convergence_at_thirty_two_refines_and_the_children_converge(r_c):
    c = _rc_build(r_c, dict(on_limit="refine", max_refine=2, max_iter=32))
    _count_capture(c, lambda t, dt: _chunk0(t, dt, 40))
    res, _k = _run(c)
    assert [(round(x["t"], 9), x["depth"]) for x in c.refine_log][:1] == [(0.0, 0)]
    parent = _by_attempt(c)[(0, 0)]
    assert len(parent) == 32 and not any(r_.get("retained") for r_ in parent)           # 32 evaluations, then discarded
    assert not bool(np.any(np.asarray(res.fb_flag)[1:]))


def test_E3_the_depth_limit_books_a_flag_after_thirty_two(r_c):
    c = _rc_build(r_c, dict(on_limit="refine", max_refine=2, max_iter=32))
    _count_capture(c, lambda t, dt: 99 if t <= D48 + 1e-9 else 0)                        # every attempt inside the first chunk
    res, _k = _run(c, n_chunks=2)
    by = _by_attempt(c)
    deep = [v for v in by.values() if v[0].get("depth") == 2]
    assert deep and all(len(v) == 32 for v in deep)
    assert bool(np.asarray(res.fb_flag)[1])                                              # the first booked chunk is a flagged quarter


def test_E3b_the_floor_books_a_flag_at_depth_zero(r_c):
    c = _rc_build(r_c, dict(on_limit="refine", max_refine=2, max_iter=32))
    c.dt_h_min = D48                                                                     # no split is allowed
    _count_capture(c, lambda t, dt: _chunk0(t, dt, 99))
    res, _k = _run(c, n_chunks=2)
    assert not c.refine_log and len(_by_attempt(c)[(0, 0)]) == 32 and bool(np.asarray(res.fb_flag)[1])


# ==== E4: bit for bit where nothing reaches the old limit ====================================================================================
def test_E4_attempts_that_converge_before_the_old_limit_are_bit_for_bit(r_c):
    c12, a, ev12, ck12, s12 = _g3c(r_c, dict(FB, max_iter=12))
    c32, b, ev32, ck32, s32 = _g3c(r_c, dict(FB, max_iter=32))
    assert max(len(v) for v in _by_attempt(c32).values()) < 12
    assert _series_equal(a, b) == [] and json.dumps(c12.fb_iterates, default=repr) == json.dumps(c32.fb_iterates, default=repr)
    assert json.dumps(ev12, default=repr) == json.dumps(ev32, default=repr) and all(_same(ck12[k_], ck32[k_]) for k_ in ck12)


def test_E4b_convergence_at_exactly_eight_is_unchanged(r_c):
    out = []
    for mi in (8, 32):
        c = _rc_build(r_c, dict(on_limit="refine", max_refine=2, max_iter=mi))
        _count_capture(c, lambda t, dt: _chunk0(t, dt, 8))
        res, cks = _run(c, n_chunks=1)
        out.append((c, res, cks))
    (c8, r8, k8), (c32, r32, k32) = out
    assert len(_by_attempt(c8)[(0, 0)]) == 8 and not c8.refine_log
    assert _series_equal(r8, r32) == [] and json.dumps(c8.fb_iterates, default=repr) == json.dumps(c32.fb_iterates, default=repr)


# ==== E5: a head-only trigger continues ======================================================================================================
def test_E5_a_head_only_trigger_continues_past_eight(r_c):
    seen = collections.Counter()

    def inj(t_host, dt):
        key = (round(t_host, 9), round(dt, 12))
        seen[key] += 1
        return abs(t_host - DT) < 1e-9 and seen[key] <= 9
    c, res, ev, cks, s = _g3c(r_c, dict(FB, max_iter=32), inject=inj)
    first = _by_attempt(c)[(0, 0)]
    assert len(first) > 8 and first[7].get("omega_out") is not None


# ==== E6: a refinement after a continued attempt equals its prescribed halves ================================================================
def test_E6_a_refinement_after_thirty_two_equals_its_prescribed_halves(r_c):
    c = _rc_build(r_c, dict(on_limit="refine", max_refine=2, max_iter=32))
    _count_capture(c, lambda t, dt: _chunk0(t, dt, 40))
    a, cka = _run(c)
    ret = sorted((r_ for r_ in c.fb_iterates if r_.get("retained")), key=lambda r_: (r_["t"], r_["k"]))
    c2 = _rc_build(r_c, dict(on_limit="flag", max_iter=32))
    b, ckb = _run(c2, schedule=[float(r_["dt"]) for r_ in ret])
    assert len(a.times) == len(b.times) and _series_equal(a, b) == []
    for k_ in cka:
        x, y = cka[k_], ckb[k_]
        assert all(_same(x[f], y[f]) for f in y if f not in ("refine_meta", "host")) and all(_same(x["host"][f], y["host"][f]) for f in HOST_SCI)


def test_E4c_the_registered_regime_eight_against_thirty_two_under_refine(r_c):
    """W4b-3e landed review finding 9: G3's budget (8) against G4's (32) under the refine policy, on a chunk whose attempts all converge
    before 8 -- every committed series, record and chunk-start state equal."""
    out = []
    for mi in (8, 32):
        c = _rc_build(r_c, dict(on_limit="refine", max_refine=2, max_iter=mi))
        res, cks = _run(c, n_chunks=1)
        out.append((c, res, cks))
    (c8, r8, k8), (c32, r32, k32) = out
    assert max(len(v) for v in _by_attempt(c8).values()) < 8 and not c8.refine_log
    assert _series_equal(r8, r32) == [] and json.dumps(c8.fb_iterates, default=repr) == json.dumps(c32.fb_iterates, default=repr)
    assert sorted(k8) == sorted(k32) and all(_same(k8[k_], k32[k_]) for k_ in k8)
