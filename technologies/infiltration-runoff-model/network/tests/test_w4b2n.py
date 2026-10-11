"""W4b-2n (prereg docs/plans/2026-10-09-W4b-2n-numerical-probes-prereg.md §2.3): M28 the dimensional closure meter, M29 the
incremental iterate archive, the stop rule, the drywell checkpoint, the per-part series and the control's tolerance; the
driver's construction and its pure readers. Mock hosts and synthetic series; no ParFlow."""
import json
import os

import numpy as np
import pytest

from pids_network.exchange.closure import closure_meter, segment_terms
from pids_network.exchange.radial import RadialRichards
from pids_network.exchange.planar_stack import PlanarStack, HEAD
from pids_network.sidecar.coupler import Coupler, stop_rule
from test_w4b_extensions import _ladder, HydrostaticHost                # noqa: E402
from test_w4b1d_stability import _chain, RespondingHost                # noqa: E402


def _n():
    _ladder()
    import w4b2n
    return w4b2n


def _soil(name="loam"):
    from pids_network.sidecar import parflow_host as ph
    w = _ladder()
    return ph.vg_of(w.box("pad", name, 0.25, sumps=True))


# ---- M28: the meter ---------------------------------------------------------------------------------------------------
def test_closure_meter_on_synthetic_series():
    dS = np.array([[1.0, 2.0], [0.5, -1.0]])
    Q = np.array([[1.5, 2.0], [0.5, -0.5]])
    F = np.array([[0.5, 0.0], [0.0, 0.5]])
    m = closure_meter(dS, Q, F)
    assert np.array_equal(m["e"], dS - (Q - F))                         # every entry 0 by construction
    assert m["E"] == 0.0 and m["E_net"] == 0.0
    assert m["G"] == pytest.approx(1.5 + 0.5 + 2.0 + 0.5 + 0.5 + 0.5)
    assert m["passes"] and m["bound"] == pytest.approx(1e-6 + 1e-8 * m["G"])
    src = np.array([[0.1, 0.0], [0.0, 0.0]])
    m2 = closure_meter(dS, Q, F, src=src)
    assert m2["e"][0, 0] == pytest.approx(-0.1) and m2["G"] == pytest.approx(m["G"] + 0.1)
    assert m2["E"] == pytest.approx(0.1) and not m2["passes"]


def test_an_inactive_slice_is_not_degenerate_under_the_dimensional_meter():
    z = np.zeros((5, 3))
    m = closure_meter(z, z, z)
    assert m["E"] == 0.0 and m["G"] == 0.0 and m["passes"] and m["max_rel"] == 0.0
    # the relative meter on the same slice divides round-off by its floor
    assert abs(1e-13 - 0.0) / max(0.0, 0.0, 1e-30) == pytest.approx(1e17)


def test_an_injected_imbalance_is_recovered_in_cubic_metres():
    rng = np.random.default_rng(0)
    Q = rng.normal(size=(20, 4)) * 1e-2
    F = rng.normal(size=(20, 4)) * 1e-3
    dS = Q - F
    dS[7, 2] += 2e-6
    m = closure_meter(dS, Q, F)
    assert m["E"] == pytest.approx(2e-6, rel=1e-6) and m["E_net"] == pytest.approx(2e-6, rel=1e-6)
    assert not m["passes"]
    assert m["max_abs"] == pytest.approx(2e-6, rel=1e-6)
    dS[7, 2] -= 1.5e-6                                                   # 0.5 mL: inside the 1 mL floor
    assert closure_meter(dS, Q, F)["passes"]


def test_segment_terms_read_an_archive():
    t = np.array([0.0, 0.1, 0.3])
    z = dict(times=t, seg_dS_sub=np.array([[0, 0], [1.0, 2.0], [3.0, 4.0]]), seg_wet=np.array([[0, 0], [5.0, 10.0], [10.0, 10.0]]),
             seg_dry=np.array([[0, 0], [-1.0, 0.0], [0.0, 0.0]]), seg_far=np.array([[0, 0], [-6.0, -10.0], [-5.0, -10.0]]))
    dS, Q, F = segment_terms(z)
    assert np.allclose(dS, [[1.0, 2.0], [3.0, 4.0]])
    assert np.allclose(Q, [[0.4, 1.0], [2.0, 2.0]]) and np.allclose(F, [[-0.6, -1.0], [-1.0, -2.0]])


def test_the_meter_on_a_radial_march_equals_the_models_own_ledger_at_its_physical_weight():
    soil = _soil()
    m = RadialRichards(soil, r_w=0.2, r_out=0.6, n=24)
    m.set_initial(-2.0)
    L, share = 2.0, 0.7
    w_S, w_I = L * share, m.A_wall * L * share
    rows = []
    for k in range(6):
        S0, I0, F0 = m.storage, m.I_wall, m.I_far
        m.advance_to(m.t + 0.01, wall=("head", 0.1 if k < 3 else -0.5), far=("dirichlet", -2.0))
        rows.append(((m.storage - S0) * w_S, (m.I_wall - I0) * w_I, (m.I_far - F0) * w_I))
    dS, Q, F = (np.array(c)[:, None] for c in zip(*rows))
    mt = closure_meter(dS, Q, F)
    own = (m.dS_per_wall - (m.I_wall - m.I_far)) * w_I                  # the model's cumulative numerator, physical
    assert mt["E_net"] == pytest.approx(own, abs=1e-15)
    assert mt["passes"] and mt["G"] > 1e-4 and mt["E"] <= 1e-12


def test_the_meter_on_a_cylindrical_stack_per_slice():
    soil = _soil()
    st = PlanarStack(soil, r_w=0.126, r_out=0.5, m=3, n=24, geometry="cylindrical")
    st.set_initial(np.array([-1.0, -1.5, -2.0]))
    sc = st.A_wall * np.array([0.0625, 0.0625, 0.125]) * 0.8          # each slice's wall area [m^2]
    w_S = np.array([0.0625, 0.0625, 0.125]) * 0.8
    rows = []
    idx = np.arange(3)
    for k in range(5):
        I0, F0, S0 = st.I_wall.copy(), st.I_far.copy(), st.storage_cols()
        st.advance(idx, 0.01, [HEAD, HEAD, HEAD], [0.2, 0.1, -0.3], [-1.0, -1.5, -2.0])
        rows.append(((st.storage_cols() - S0) * w_S, (st.I_wall - I0) * sc, (st.I_far - F0) * sc))
    dS, Q, F = (np.array(c) for c in zip(*rows))
    mt = closure_meter(dS, Q, F)
    assert mt["e"].shape == (5, 3) and mt["passes"] and mt["E"] <= 1e-12
    own = (((st.storage_cols() - st.S0) / st.A_wall) - (st.I_wall - st.I_far)) * sc
    assert np.allclose(mt["e"].sum(axis=0), own, atol=1e-15)


# ---- M29 (d): the per-part series sum to the segment series ---------------------------------------------------------
def _check_parts(c, n, dt, Ew, Ed, F):
    d = c._diag
    for k in range(n):
        sl = c.part_slices[k]
        assert abs(d["part_dS"][sl].sum() - d["dS_sub"][k]) <= 1e-15, k
        assert abs(d["part_Q"][sl].sum() - (Ew[k] + Ed[k]) * dt) <= 1e-15 * max(1.0, abs(Ew[k] + Ed[k])), k
        assert abs(d["part_F"][sl].sum() - F[k] * dt) <= 1e-15 * max(1.0, abs(F[k])), k


def test_parts_sum_to_segments_lumped():
    c, net, cfg, host = _chain("pad", "loam", 0.30, 0.21)
    assert len(c.part_names) == 2 * net.n and c.part_names[0].startswith("wet:") and c.part_names[1].startswith("dry:")
    V = net.V_max() * 0.6
    dt = 1 / 288
    E, Ew, Ed, F, *_ = c._advance_submodels(dt, V, c.contacts(V))
    _check_parts(c, net.n, dt, Ew, Ed, F)


def _dw():
    import test_w4b2 as t2
    return t2


def test_parts_sum_to_segments_drywell_and_the_correction_keeps_them():
    t2 = _dw()
    c, net, cfg, host = t2._dw_coupler(3.0, exchange_correction=True)
    names = c.part_names
    assert names[0] == "wet:0" and sum(n.startswith("dw:1:") for n in names) == c.drywells[1]["k"].size
    V = np.array([0.0, 1e-7])                                            # nearly empty in a dry host: the correction binds
    cts = c.contacts(V)
    dt = 0.003472
    E, Ew, Ed, F, states, wets = c._advance_submodels(dt, V, cts)
    res = c.solver.run(V, t_end=dt, dt=dt / 20, inflow=lambda t: np.zeros(2), exchange=lambda t, h: E)
    E2, Ew2, Ed2, F2, gap, gap_after, accepted, proposed = c._correct(dt, V, cts, E, Ew, Ed, F, states, res)
    assert gap > 0
    _check_parts(c, net.n, dt, Ew2, Ed2, F2)


def test_parts_sum_to_segments_k1():
    import test_w4b1g as tg
    c, net, cfg, host = tg._contour_k1()
    assert sum(n.startswith("k1:") for n in c.part_names) == c.k1.m
    V = net.V_max() * 0.5
    dt = 1 / 288
    E, Ew, Ed, F, *_ = c._advance_submodels(dt, V, c.contacts(V))
    _check_parts(c, net.n, dt, Ew, Ed, F)


def test_a_coupled_run_carries_the_part_series_and_they_close():
    t2 = _dw()
    c, net, cfg, host = t2._dw_coupler(3.0)
    V0 = np.array([0.0, net.segments[1].V_max * 0.5])
    res = c.run(t_end=4 * 0.003472, rain=lambda t: 0.0, V0=V0)
    P = len(c.part_names)
    for a in (res.part_dS, res.part_Q, res.part_F, res.part_src):
        assert a.shape == (len(res.times), P) and np.all(a[0] == 0.0)
    dt = np.diff(res.times)
    for k in range(net.n):
        sl = c.part_slices[k]
        assert np.allclose(res.part_dS[1:, sl].sum(axis=1), res.seg_dS_sub[1:, k], atol=1e-15)
        assert np.allclose(res.part_Q[1:, sl].sum(axis=1), (res.seg_wet[1:, k] + res.seg_dry[1:, k]) * dt, atol=1e-15)
        assert np.allclose(res.part_F[1:, sl].sum(axis=1), res.seg_far[1:, k] * dt, atol=1e-15)
    m = closure_meter(res.part_dS[1:], res.part_Q[1:], res.part_F[1:], res.part_src[1:])
    assert m["passes"] and m["E"] <= 1e-12 and m["G"] > 0


# ---- M29 (b): the stop rule -------------------------------------------------------------------------------------------
def _flagging(**kw):
    return _chain("pad", "loam", 0.23, 0.21, feedback=dict(host=False, tol_p=1e-15, max_iter=1, on_limit="halve", max_halvings=2), **kw)


def test_the_stop_rule_ends_the_run_after_three_consecutive_flagged_chunks_with_its_books():
    c, net, cfg, _h = _flagging()
    c.dt_h = 1 / 288
    V0 = net.V_max() * 0.8
    res = c.run(t_end=12 / 288, rain=lambda t: 0.0, V0=V0, stop_when=stop_rule(consecutive=3))
    assert len(res.times) == 4 and res.fb_flag[1:].all()
    assert c.stopped["reason"] == "flagged" and c.stopped["chunk"] == 2 and c.stopped["flagged"] == 3
    assert c.stopped["t"] == pytest.approx(res.times[-1], abs=0)
    L = res.ledger
    assert abs(L["resid"] - L["exchange"]) <= 1e-9 * max(abs(L["exchange"]), 1e-9)        # the mock books no storage (P1')
    assert L["t_end"] == res.times[-1]


def test_no_stop_rule_and_a_rule_that_never_fires_are_bit_identical():
    out = []
    for sw in (None, stop_rule(consecutive=99)):
        c, net, cfg, _h = _flagging()
        c.dt_h = 1 / 288
        res = c.run(t_end=6 / 288, rain=lambda t: 0.0, V0=net.V_max() * 0.8, stop_when=sw)
        out.append((res, c))
    (a, ca), (b, cb) = out
    assert ca.stopped is None and cb.stopped is None
    for f in ("times", "V_seg", "exchange_rate", "seg_wet", "seg_far", "fb_resid", "fb_flag"):
        assert np.array_equal(getattr(a, f), getattr(b, f)), f
    assert a.ledger == b.ledger


def test_the_stop_rule_counts_consecutive_chunks_and_the_wall_cap():
    r = stop_rule(consecutive=3)
    seq = [True, True, False, True, True]
    assert [r(k, dict(flagged=f, wall_s=0.0)) for k, f in enumerate(seq)] == [None] * 5
    assert r(5, dict(flagged=True, wall_s=0.0)) == "flagged"
    rw = stop_rule(consecutive=None, wall_cap_s=10.0)
    assert rw(0, dict(flagged=True, wall_s=9.0)) is None and rw(1, dict(flagged=False, wall_s=10.5)) == "wall_cap"
    rt = stop_rule(consecutive=None, t_stop=0.0625)                     # a replay's window (prereg §7 deviation 1)
    assert rt(0, dict(t=0.061, flagged=True)) is None and rt(1, dict(t=0.0625 - 1e-13, flagged=True)) == "window"


def test_a_replay_window_ends_at_the_first_chunk_end_past_t_stop():
    c, net, cfg, _h = _flagging()
    c.dt_h = 1 / 288
    res = c.run(t_end=12 / 288, rain=lambda t: 0.0, V0=net.V_max() * 0.8, stop_when=stop_rule(consecutive=None, t_stop=0.6 / 288))
    assert c.stopped["reason"] == "window" and res.times[-1] >= 0.6 / 288 - 1e-12 and res.times[-2] < 0.6 / 288


# ---- M29 (c): the drywell checkpoint ----------------------------------------------------------------------------------
class _SnapHost(HydrostaticHost):
    def snapshot(self):
        return dict(press=self.press.copy(), t=self.t)

    def restore(self, snap, reason="policy"):
        self.press, self.t = snap["press"].copy(), snap["t"]


def test_the_checkpoint_carries_the_drywells_last_exchange():
    t2 = _dw()
    cfg = t2._rc_cfg()
    c, net, cfg, host = t2._dw_coupler(3.0, host=_SnapHost(cfg, 3.0))
    cks = {}
    c.dt_h = 0.003472
    V0 = np.array([0.0, net.segments[1].V_max * 0.5])
    c.run(t_end=3 * 0.003472, rain=lambda t: 0.0, V0=V0, on_chunk_start=lambda k, ck: cks.__setitem__(k, ck))
    assert sorted(cks) == [0, 1, 2]
    ck = cks[2]
    assert "dw_E" in ck and np.any(np.asarray(ck["dw_E"][1]) != 0.0)
    c2, *_ = t2._dw_coupler(3.0, host=_SnapHost(cfg, 3.0))
    assert np.all(c2.drywells[1]["E"] == 0.0)
    c2.run(t_end=ck["t"], rain=lambda t: 0.0, start=ck)                 # t_end = the start: no chunk runs
    assert np.array_equal(c2.drywells[1]["E"], np.asarray(ck["dw_E"][1]))


# ---- M29 (e): the featureless control's tolerance ---------------------------------------------------------------------
def test_the_control_host_takes_the_tolerance_factor(tmp_path):
    w = _ladder()
    cfg = w.box("rc_fo", "loam", 0.25, sumps=False)
    h1 = w.control_host(cfg, str(tmp_path / "a"), ("const", -3.3))
    h01 = w.control_host(cfg, str(tmp_path / "b"), ("const", -3.3), host_tol_factor=0.1)
    assert h1.tol_factor == 1.0 and h01.tol_factor == 0.1


# ---- the driver: the construction and the readers --------------------------------------------------------------------
def test_v4_kw_is_the_registered_construction():
    _ladder()
    import w4b2
    w = _ladder()
    psi, cfg, S_eff, kw = w4b2.v4_kw("loam", "wet", "rc_fo", "L1")
    assert psi == -3.3 and cfg.seal_footprint and cfg.seal_depth == w.RC_D
    assert kw == dict(refine=1.0, submodel_dt_frac=1.0 / 64, mapping="layers", elevation=True, profile="discrete",
                      feedback=dict(w.FEEDBACK_1D), capacity_law="axial", min_chunk_frac=0.5, contact="lumped")
    psi, cfg, S_eff_rc, kw_rc = w4b2.v4_kw("loam", "dry", "rc", "L1")
    assert psi == -150.0 and kw_rc["elevation"] is False and kw_rc["chain_kw"] == dict(dw_nf=w4b2.v4_capacities(-150.0)["n_f"])
    cap = w4b2.v4_capacities(-3.3)
    assert S_eff == pytest.approx(cap["S_fo"] - w4b2.v4_c_top("loam", -3.3, "rc_fo"), abs=0)


def test_contraction_and_oscillation_classes():
    n = _n()
    assert n.contraction([10, 8, 6, 5, 4, 3, 2, 1.5]) == pytest.approx((1.5 / 5) ** 0.25)
    assert n.contraction_class(0.85) == "slow contraction" and n.contraction_class(1.0) == "stagnation" and n.contraction_class(1.2) == "growth"
    assert n.contraction_class(0.9) == "slow contraction" and n.contraction_class(1.1) == "stagnation"
    assert n.oscillating([1, -1, 1, -1, 1, -1, 1, -1]) and not n.oscillating([1, 1, 1, 1, -1, -1, -1, -1])
    assert n.oscillating([5, 1, -1, 1, -1, 1, 1, -1])                 # 5 of the last 7 pairs change sign
    assert n.limiting_class("far:3:2") == "far band" and n.limiting_class("fill:0") == "fill head" and n.limiting_class("far:20:4", drywells={"20"}) == "drywell slice"
    assert n.majority_class(["fill:0", "far:1:0", "far:1:0", "fill:0"]) == "far band"            # ties go to far band
    assert n.majority_class(["fill:0", "fill:1", "far:1:0", "fill:0"]) == "fill head"


def test_the_registered_readings():
    n = _n()
    assert n.a2_reading(old_fails=True, csub_passes=True) == "normalization"
    assert n.a2_reading(old_fails=True, csub_passes=False) == "real closure error"
    assert n.a2_reading(old_fails=False, csub_passes=False) == "real closure error"
    assert n.a2_reading(old_fails=False, csub_passes=True) == "both pass"
    assert n.r1_reading(flagged_r0=3, flagged_r1=0, final_r0=10.0, final_r1=9.0) == "converts"
    assert n.r1_reading(flagged_r0=3, flagged_r1=2, final_r0=10.0, final_r1=9.0) == "partly"
    assert n.r1_reading(flagged_r0=3, flagged_r1=3, final_r0=10.0, final_r1=5.0) == "partly"
    assert n.r1_reading(flagged_r0=3, flagged_r1=3, final_r0=10.0, final_r1=5.1) == "does not convert"
    assert n.r1_reading(flagged_r0=3, flagged_r1=None, final_r0=10.0, final_r1=None, infeasible=True) == "infeasible"
    assert n.t2_reading(0.05) == "the free-outlet deficit is not the host tolerance"
    assert n.t2_reading(0.5) == "the deficit is mostly the host tolerance"
    assert n.t2_reading(0.1) == "partly" and n.t2_reading(-0.2) == "the free-outlet deficit is not the host tolerance"   # as registered: f < 0.1
    assert n.BOOKS_L == pytest.approx(3.61) and n.BOOKS_L * 1e-3 / 12.0 * 1e3 == pytest.approx(0.30, abs=0.001)


def test_bit_identity_comparators(tmp_path):
    n = _n()
    a = dict(x=np.array([1.0, 2.0]), y=np.array([[1.0]]), coupler_ledger=json.dumps(dict(a=1.0)))
    b = dict(x=np.array([1.0, 2.0]), y=np.array([[1.0]]), coupler_ledger=json.dumps(dict(a=1.0)))
    assert n.arrays_identical(a, b, ["x", "y"])["pass_"]
    b["x"] = np.array([1.0, 2.0 + 1e-16 * 4])
    r = n.arrays_identical(a, b, ["x", "y"])
    assert not r["pass_"] and r["bad"] == ["x"]
    assert not n.arrays_identical(a, dict(x=a["x"]), ["x", "y"])["pass_"]          # a missing key fails
    ra = [dict(k=4, attempt=0, it=0, t=0.1, retained=False, resid_scaled=[1.0, 2.0], E=[0.5], host=dict(run_name="c0004a0"), limiting="far:1:0")]
    rb = [dict(k=0, attempt=0, it=0, t=0.1, retained=False, resid_scaled=[1.0, 2.0], E=[0.5], host=dict(run_name="c0000a0"), limiting="far:1:0")]
    assert n.records_identical(ra, rb)["pass_"]                              # the chunk index and the run names are excluded
    rb[0]["E"] = [0.5 + 1e-17]
    rb2 = [dict(rb[0], E=[np.nextafter(0.5, 1.0)])]
    assert not n.records_identical(ra, rb2)["pass_"]
    assert not n.records_identical(ra, ra + ra)["pass_"]


def test_deck_identity(tmp_path):
    n = _n()
    A, B = tmp_path / "A", tmp_path / "B"
    A.mkdir(); B.mkdir()
    for d in (A, B):
        (d / "c0000a0.out.pftcl").write_text('TimingInfo.StopTime "0.003472"\nGeom.domain.ICPressure.FileName "ic.pfb"\n')
        (d / "c0000a0.out.press.00001.pfb").write_bytes(b"\x00\x01\x02")
    (B / "c0001a0.out.pftcl").write_text('TimingInfo.StopTime "0.003472"\nGeom.domain.ICPressure.FileName "c0000a0.out.press.00001.pfb"\n')
    (B / "c0001a0.out.press.00001.pfb").write_bytes(b"\x05")
    r = n.deck_identity(str(A), str(B))
    assert r["pass_"] and r["compared"] == 1 and r["missing_in_ref"] == []
    (A / "c0000a0.out.press.00001.pfb").write_bytes(b"\x00\x01\x03")
    assert not n.deck_identity(str(A), str(B))["pass_"]


# ---- the Codex W4b-2n review (2026-10-10): the harness fixes ---------------------------------------------------------
# §5: a non-finite, mis-shaped or overflowing input cannot produce a passing closure gate
def test_closure_meter_rejects_non_finite_terms_and_tolerances():
    z = np.zeros((1, 1))
    for bad in (np.inf, -np.inf, np.nan):
        for pos in range(4):
            args = [z.copy(), z.copy(), z.copy(), z.copy()]
            args[pos][0, 0] = bad
            with pytest.raises(ValueError):
                closure_meter(*args[:3], src=args[3])
    for kw in (dict(eps_abs=np.nan), dict(eps_abs=np.inf), dict(eps_abs=-1e-6), dict(eps_rel=np.nan), dict(eps_rel=-1e-8)):
        with pytest.raises(ValueError):
            closure_meter(z, z, z, **kw)


def test_closure_meter_rejects_mismatched_shapes():
    with pytest.raises(ValueError):
        closure_meter(np.zeros((2, 1)), np.zeros((2, 3)), np.zeros((2, 1)))          # the review's broadcast pass
    with pytest.raises(ValueError):
        closure_meter(np.zeros((2, 3)), np.zeros((2, 3)), np.zeros((2, 3)), src=np.zeros((1, 3)))
    with pytest.raises(ValueError):
        closure_meter(np.zeros((2, 3, 1)), np.zeros((2, 3, 1)), np.zeros((2, 3, 1)))


def test_closure_meter_rejects_overflow_in_its_totals():
    with pytest.raises(ValueError):
        closure_meter([[1e308]], [[-1e308]], [[1e308]])                               # e overflows
    big = np.full((1, 2), 1e308)
    with pytest.raises(ValueError):
        closure_meter(big, big, np.zeros((1, 2)))                                     # e = 0, G = 2e308 overflows


def test_closure_meter_empty_and_inactive_contract():
    with pytest.raises(ValueError):
        closure_meter(np.zeros((0, 3)), np.zeros((0, 3)), np.zeros((0, 3)))
    m = closure_meter(np.zeros((0, 3)), np.zeros((0, 3)), np.zeros((0, 3)), allow_empty=True)
    assert m["n_entries"] == 0 and m["E"] == 0.0 and m["G"] == 0.0 and m["passes"]
    m = closure_meter(np.zeros((4, 2)), np.zeros((4, 2)), np.zeros((4, 2)))             # inactive parts pass by construction
    assert m["n_entries"] == 8 and m["passes"] and m["max_rel_at"] is None


def test_closure_meter_reports_per_part_maxima_and_their_locations():
    dS = np.zeros((3, 2))
    Q = np.array([[1.0, 0.0], [2.0, 0.0], [0.5, 0.0]])
    dS[:, 0] = Q[:, 0]
    dS[1, 0] += 3e-6                                                                  # part 0: |e| 3e-6 at chunk 1, g = 2
    dS[2, 1] = 1e-9                                                                   # part 1: inactive (g = 0), |e| 1e-9 at chunk 2
    m = closure_meter(dS, Q, np.zeros((3, 2)))
    assert m["max_abs"] == pytest.approx(3e-6) and m["max_abs_at"] == (1, 0)
    assert m["max_rel"] == pytest.approx(1.5e-6) and m["max_rel_at"] == (1, 0)
    assert np.allclose(m["per_part_max_abs"], [3e-6, 1e-9]) and np.allclose(m["per_part_max_rel"], [1.5e-6, 0.0])
    n = _n()
    e = n.meter_entry(m, names=["wet:0", "dw:1:0"])
    assert e["max_abs_at"] == [1, 0] and e["max_rel_at"] == [1, 0]
    assert e["per_part"]["wet:0"]["max_abs"] == pytest.approx(3e-6) and e["per_part"]["dw:1:0"]["max_rel"] == 0.0
    assert e["per_part"]["dw:1:0"]["max_abs"] == pytest.approx(1e-9)


def test_segment_terms_reject_bad_times_and_rows():
    good = dict(times=np.array([0.0, 0.1, 0.3]), seg_dS_sub=np.zeros((3, 2)), seg_wet=np.zeros((3, 2)), seg_dry=np.zeros((3, 2)),
                seg_far=np.zeros((3, 2)))
    segment_terms(good)
    for bad in (dict(good, times=np.array([0.0, 0.1, 0.1])), dict(good, times=np.array([0.0, np.nan, 0.3])),
                dict(good, seg_far=np.zeros((2, 2))), dict(good, seg_wet=np.zeros((3, 3)))):
        with pytest.raises(ValueError):
            segment_terms(bad)


# §5: a stopped run, an incomplete window or a failed replay identity cannot receive an ordinary gate reading; Codex follow-up
# (2026-10-11) §2: every operand of a comparative reading (the baselines too) needs positive completion evidence -- both clocks
# at the requested endpoint, the registered tolerance factor, the same endpoint and configuration -- and its identity gate
def _t_json(R, books, stopped=None, wall=600.0, kind="rc_fo", factor=0.1, t_end=0.9, t_coupler=None, t_host=None):
    tc = t_end if t_coupler is None else t_coupler
    return dict(T1=dict(passes=True), books_L=dict(coupled=books[0], featureless=books[1]), M28=dict(passes=True), R=R, stopped=stopped,
                overflow_edge_m3=0.25, Q_outlet_m3=1.06, exchange_m3=0.39, flags=dict(count=0),
                coupled=dict(wall_s=wall, t_end=t_end, t_end_coupler=tc, t_end_host=tc if t_host is None else t_host, stopped=stopped),
                native=dict(coupled=dict(steps=2000, nni_total=3000)), run=f"{kind}_loam_wet_L1", soil="loam", level="L1", ic="wet",
                kind=kind, long=False, host_tol_factor=factor)


def _t_set():
    return {"W4b2n_T_fo_f1": _t_json(2.275298, (-21.13, -23.87), factor=1.0), "W4b2n_T_fo_f01": _t_json(2.258793, (-1.94, -3.03)),
            "W4b2n_T_rc_f01": _t_json(3.324012, (-0.73, -3.0), kind="rc")}


def _src_rc(**coupled):
    return dict(R=3.336546, coupled=dict(dict(wall_s=2579.4, t_end=0.9, t_end_coupler=0.9, t_end_host=0.9, stopped=None), **coupled),
                run="rc_loam_wet_L1", soil="loam", level="L1", ic="wet", kind="rc", long=False)


def _r_json(flagged, final, factor=1.0, stopped=dict(reason="window"), passes=True, infeasible=None, times=(0.06076, 0.0620, 0.063364),
            t_start=0.06076, t_end=0.063364):
    return dict(R0=dict(passes=passes), flagged=flagged, final_resid=final, wall_s=184.0, native=dict(steps=296, nni_total=311),
                stopped=stopped, infeasible=infeasible, factor=factor, k_star=18, source="D_rc_fo", t_start=t_start, t_end=t_end,
                times=None if times is None else list(times))


def _r_set():
    return {"W4b2n_R_f1": _r_json(3, 8.392), "W4b2n_R_f0.1": _r_json(3, 2.396, factor=0.1)}


def _summary(J, src_rc=None):
    n = _n()
    src = {"W4b2_V4_rc_loam_wet_L1": _src_rc() if src_rc is None else src_rc}
    return n.summary_of(J.get, src.get, lambda: dict(steps=4871, nni_total=10095))


def test_the_summary_does_not_read_a_stopped_run_as_a_gate():
    J = _t_set()
    g = _summary(J)
    assert g["T2_books"]["reading"] == "books resolved at x0.1" and g["T2_sub"]["T_fo_f01"] is True
    assert g["T2_R"]["reading"] == "the free-outlet deficit is not the host tolerance"
    J["W4b2n_T_fo_f01"]["stopped"] = J["W4b2n_T_fo_f01"]["coupled"]["stopped"] = dict(reason="wall_cap", t=0.4, chunk=90, flagged=0)
    g = _summary(J)
    assert g["T2_books"]["reading"] == "not readable (stopped)" and g["T2_books"]["stopped"] == dict(T_fo_f01=J["W4b2n_T_fo_f01"]["stopped"])
    assert g["T2_books"]["partial"]["T_fo_f01_coupled"]["L"] == -1.94                     # the measured value kept, apart
    assert "runs" not in g["T2_books"]
    assert g["T2_sub"]["T_fo_f01"] == "not readable (stopped)" and g["T2_sub"]["T_rc_f01"] is True
    assert g["T2_sub"]["partial"] == dict(T_fo_f01=True)
    assert g["T2_R"]["reading"] == "not readable (stopped)"


def _no_comparison(g, why):
    """No comparative T gate is read: T2-R not readable for `why`, its ratios absent; the cost ratios withheld, the raw counts kept."""
    assert g["T2_R"]["reading"] == f"not readable ({why})" and "f" not in g["T2_R"] and "dR_fo_L" not in g["T2_R"]
    assert g["T2_R"]["ineligible"] and "R" in g["T2_R"]["partial"]["T_fo_f1"]
    assert g["T2_cost"]["reading"].startswith("withheld") and "fo_wall" not in g["T2_cost"] and "rc_nni" not in g["T2_cost"]
    assert g["T2_cost"]["partial"]["fo_native_f1"] == dict(steps=2000, nni_total=3000)


def test_a_stopped_baseline_alone_gets_no_comparative_reading():
    """Codex's reproduction: only the factor-1 baseline stopped, the tighter runs complete."""
    J = _t_set()
    J["W4b2n_T_fo_f1"]["stopped"] = J["W4b2n_T_fo_f1"]["coupled"]["stopped"] = dict(reason="wall_cap", t=0.4, chunk=90, flagged=0)
    J["W4b2n_T_fo_f1"]["coupled"]["t_end_coupler"] = J["W4b2n_T_fo_f1"]["coupled"]["t_end_host"] = 0.4
    g = _summary(J)
    _no_comparison(g, "stopped")
    assert any(x.startswith("T_fo_f1:") for x in g["T2_R"]["ineligible"])


def test_a_failed_baseline_identity_alone_gets_no_comparative_reading():
    J = _t_set()
    J["W4b2n_T_fo_f1"]["T1"]["passes"] = False
    g = _summary(J)
    assert g["T2_R"]["reading"] == "not readable (the baseline identity failed)" and "f" not in g["T2_R"]
    assert g["T2_books"]["reading"] == "books resolved at x0.1"                           # not a comparison against T1


def test_mismatched_or_unevidenced_endpoints_get_no_comparative_reading():
    J = _t_set()                                                            # both clocks complete -- on a different requested endpoint
    J["W4b2n_T_fo_f01"]["coupled"].update(t_end=0.5, t_end_coupler=0.5, t_end_host=0.5)
    g = _summary(J)
    _no_comparison(g, "not comparable")
    assert g["T2_books"]["reading"] == "not readable (not comparable)"
    J = _t_set()                                                            # no stop reason, but the host clock short of the endpoint
    J["W4b2n_T_rc_f01"]["coupled"]["t_end_host"] = 0.7
    g = _summary(J)
    _no_comparison(g, "not complete")
    assert g["T2_sub"]["T_rc_f01"] == "not readable (not complete)"
    J = _t_set()                                                            # a different tolerance factor than registered
    J["W4b2n_T_fo_f01"]["host_tol_factor"] = 1.0
    _no_comparison(_summary(J), "not comparable")
    J = _t_set()                                                            # a different construction
    J["W4b2n_T_fo_f01"]["level"] = "L2"
    _no_comparison(_summary(J), "not comparable")


def test_the_source_rc_baseline_needs_completion_evidence_too():
    g = _summary(_t_set(), src_rc=_src_rc(t_end_host=0.6))
    _no_comparison(g, "not complete")
    assert any(x.startswith("W4b2_rc_f1:") for x in g["T2_R"]["ineligible"])
    g = _summary(_t_set(), src_rc=dict(_src_rc(), ic="dry"))
    _no_comparison(g, "not comparable")


def test_the_summary_reads_r1_only_on_a_completed_window_and_a_passing_replay_identity():
    J = _r_set()
    g = _summary(J)["R1"]
    assert g["reading"] == "partly" and g["cost"]["nni"] == 1.0 and "cost_partial" not in g
    J["W4b2n_R_f0.1"]["stopped"] = dict(reason="wall_cap", t=0.0615, chunk=1, flagged=1)
    g = _summary(J)["R1"]
    assert g["reading"] == "not readable (the window not completed)" and g["final_r1"] == 2.396
    assert "cost" not in g and g["cost_partial"]["nni"] == 1.0                             # a partial run's cost, labelled
    J["W4b2n_R_f0.1"]["stopped"] = dict(reason="window")
    J["W4b2n_R_f1"]["R0"]["passes"] = False
    assert _summary(J)["R1"]["reading"] == "not readable (the replay identity failed)"
    J["W4b2n_R_f1"]["R0"]["passes"] = True
    J["W4b2n_R_f0.1"] = _r_json(None, None, factor=0.1, stopped=None, infeasible="stalled: x", times=None)
    g = _summary(J)["R1"]
    assert g["reading"] == "infeasible" and "cost" not in g and "cost_partial" in g          # as registered; its cost partial


def test_r1_needs_positive_window_evidence_and_matching_windows():
    J = _r_set()                                                            # 'window' named, but the times stop short of it
    J["W4b2n_R_f0.1"]["times"] = [0.06076, 0.0620]
    assert _summary(J)["R1"]["reading"] == "not readable (the window not completed)"
    J = _r_set()                                                            # no stop reason and the window unreached
    J["W4b2n_R_f1"].update(stopped=None, times=[0.06076, 0.0620])
    assert _summary(J)["R1"]["reading"] == "not readable (the window not completed)"
    J = _r_set()                                                            # both complete, on different windows
    J["W4b2n_R_f0.1"].update(t_end=0.0700, times=[0.06076, 0.0700])
    g = _summary(J)["R1"]
    assert g["reading"] == "not readable (not comparable)" and "cost" not in g and g["ineligible"]
    J = _r_set()
    J["W4b2n_R_f0.1"]["factor"] = 1.0
    assert _summary(J)["R1"]["reading"] == "not readable (not comparable)"


def test_the_summary_reproduces_the_archived_gates():
    """The fixes change no registered reading: the summary recomputed from W4b-2n's stage JSONs equals W4b2n_gates.json."""
    n = _n()
    if not os.path.exists(os.path.join(n.OUT, "W4b2n_gates.json")):
        pytest.skip("the W4b-2n archive is not on this machine")
    fl = n._fl()
    g = n.summary_of(lambda nm: fl._load_json(n.OUT, nm), lambda nm: fl._load_json(n.SRC, nm),
                     lambda: n.native_totals(os.path.join(n.SRC, "V4_rc_loam_wet_L1")))
    assert json.loads(json.dumps(g, default=float)) == fl._load_json(n.OUT, "W4b2n_gates")


# §4: the iterate stream is durable per evaluation, and a failure leaves an interpretable partial record
def _stream_chain(max_iter=4, tol_p=1e-15):
    return _chain("pad", "loam", 0.23, 0.21, host=lambda cfg: _SnapHost(cfg, 0.23),
                  feedback=dict(host=False, tol_p=tol_p, max_iter=max_iter, on_limit="halve", max_halvings=2), archive_iterates=True)


class _Injected(Exception):
    pass


def _fail_at(c, n_calls):
    orig, count = c._iterate, [0]
    def it(*a, **kw):
        count[0] += 1
        if count[0] == n_calls:
            raise _Injected(f"injected at call {n_calls}")
        return orig(*a, **kw)
    c._iterate = it


def test_the_event_stream_reconstructs_the_in_memory_records(tmp_path):
    w = _ladder()
    c, net, cfg, _h = _chain("pad", "loam", 0.23, 0.21, host=lambda cfg: _SnapHost(cfg, 0.23), feedback=dict(host=False), archive_iterates=True)
    c.dt_h = 1 / 288
    p = str(tmp_path / "iterates.jsonl")
    log = w.IterateLog(p, header=dict(settings=dict(kind="pad")))
    res = w.run_logged(c, log, t_end=5 / 288, rain=lambda t: 0.0, V0=net.V_max() * 0.8)
    r = w.read_iterates_jsonl(p)
    assert r["schema"] == w.ITERATES_JSONL_SCHEMA and r["header"]["settings"] == dict(kind="pad")
    assert r["records"] == json.loads(json.dumps(c.fb_iterates)) and len(r["records"]) > 5 and r["partial"] == []
    assert r["names"] == c.fb_iterates_names and r["end"]["status"] == "ok" and r["complete"] and not r["truncated"]
    ks = sorted({x["k"] for x in c.fb_iterates})
    assert [x["k"] for x in r["accepts"]] == ks and [x["k"] for x in r["commits"]] == ks
    for cm in r["commits"]:                                                 # a chunk commit = the booked chunk, on the run's clock
        assert cm["t"] == res.times[cm["k"]] and cm["t_end"] == res.times[cm["k"] + 1] and cm["flagged"] == bool(res.fb_flag[cm["k"] + 1])
    with pytest.raises(FileExistsError):
        w.IterateLog(p)                                                     # a stream is never appended to by a second run


def test_a_failure_in_chunk_zero_leaves_its_completed_evaluations(tmp_path):
    w = _ladder()
    c, net, cfg, _h = _stream_chain()
    c.dt_h = 1 / 288
    _fail_at(c, 6)                                                          # attempt 0: 4 iterates; attempt 1: 1; then the failure
    p = str(tmp_path / "iterates.jsonl")
    with pytest.raises(_Injected):
        w.run_logged(c, w.IterateLog(p), t_end=4 / 288, rain=lambda t: 0.0, V0=net.V_max() * 0.8)
    r = w.read_iterates_jsonl(p)
    assert r["records"] == [] and r["commits"] == [] and r["accepts"] == []   # nothing can be mistaken for a committed chunk
    assert [(x["k"], x["attempt"], x["it"]) for x in r["partial"]] == [(0, 0, 0), (0, 0, 1), (0, 0, 2), (0, 0, 3), (0, 1, 0)]
    assert r["partial"] == json.loads(json.dumps(c.fb_iterates))            # vectors and omega_out survive
    assert not any(x["retained"] for x in r["partial"])
    assert r["end"]["status"] == "exception" and "injected at call 6" in r["end"]["error"] and not r["complete"]


def test_a_kill_leaves_an_interpretable_partial_stream(tmp_path):
    """No end record (the process killed): the reader reports the stream incomplete and keeps the written evaluations."""
    w = _ladder()
    c, net, cfg, _h = _stream_chain()
    c.dt_h = 1 / 288
    _fail_at(c, 3)
    p = str(tmp_path / "iterates.jsonl")
    c.iterate_sink = w.IterateLog(p)                                        # no run_logged: nothing writes an end record
    with pytest.raises(_Injected):
        c.run(t_end=4 / 288, rain=lambda t: 0.0, V0=net.V_max() * 0.8)
    with open(p, "a") as f:
        f.write('{"event": "iterate", "rec": {"k": 0, "att')                # a line cut by the kill
    r = w.read_iterates_jsonl(p)
    assert r["end"] is None and not r["complete"] and r["truncated"]
    assert [(x["attempt"], x["it"]) for x in r["partial"]] == [(0, 0), (0, 1)] and r["records"] == []


def test_a_later_chunk_failure_keeps_the_committed_chunks_and_the_partial_one(tmp_path):
    w = _ladder()
    c, net, cfg, _h = _stream_chain()
    c.dt_h = 1 / 288
    _fail_at(c, 27)                                                         # chunks 0 (11 evaluations) and 1 (12) end; chunk 2 fails
    p = str(tmp_path / "iterates.jsonl")
    with pytest.raises(_Injected):
        w.run_logged(c, w.IterateLog(p), t_end=6 / 288, rain=lambda t: 0.0, V0=net.V_max() * 0.8)
    r = w.read_iterates_jsonl(p)
    mem = json.loads(json.dumps(c.fb_iterates))
    assert [x["k"] for x in r["commits"]] == [0, 1] and [x["k"] for x in r["accepts"]] == [0, 1]
    assert r["records"] == [x for x in mem if x["k"] < 2] and r["partial"] == [x for x in mem if x["k"] == 2] and len(r["partial"]) == 3
    for acc in r["accepts"]:                                                # the acceptance names the chunk's last record, and its flag
        last = [x for x in r["records"] if x["k"] == acc["k"]][-1]
        assert (acc["attempt"], acc["it"]) == (last["attempt"], last["it"]) and last["retained"]
        assert acc["flagged"] == (last["resid_max"] > 1.0)
    assert [cm["flagged"] for cm in r["commits"]] == [False, True] == [acc["flagged"] for acc in r["accepts"]]
    assert sum(x["retained"] for x in r["records"]) == 2 and not any(x["retained"] for x in r["partial"])
    assert r["end"]["status"] == "exception" and r["end"]["n_records"] == len(mem)


# Codex follow-up (2026-10-11) §3: the interface's acceptance of an iterate is not a booked chunk -- the chunk commit comes after
# the host step (feedback without the host), the read-back and the chunk's bookkeeping; an accepted, unbooked iterate stays partial
def _fail_method(c, name, n_calls):
    orig, count = getattr(c, name), [0]
    def f(*a, **kw):
        count[0] += 1
        if count[0] == n_calls:
            raise _Injected(f"{name} injected at call {n_calls}")
        return orig(*a, **kw)
    setattr(c, name, f)


@pytest.mark.parametrize("where", ["_readback", "_host_step"])
def test_an_accepted_iterate_whose_chunk_fails_after_acceptance_stays_partial(tmp_path, where):
    w = _ladder()
    c, net, cfg, _h = _stream_chain()
    c.dt_h = 1 / 288
    _fail_method(c, where, 1)
    p = str(tmp_path / "iterates.jsonl")
    with pytest.raises(_Injected):
        w.run_logged(c, w.IterateLog(p), t_end=4 / 288, rain=lambda t: 0.0, V0=net.V_max() * 0.8)
    r = w.read_iterates_jsonl(p)
    mem = json.loads(json.dumps(c.fb_iterates))
    assert r["commits"] == [] and r["records"] == []                       # no chunk was booked
    assert r["partial"] == mem and len(mem) == 11                           # chunk 0's evaluations, the selected one included
    assert [x["retained"] for x in r["partial"]] == [False] * 10 + [True]
    assert [(a["k"], a["attempt"], a["it"]) for a in r["accepts"]] == [(0, mem[-1]["attempt"], mem[-1]["it"])]
    assert r["end"]["status"] == "exception" and f"{where} injected" in r["end"]["error"] and not r["complete"]


def test_a_later_readback_failure_keeps_the_booked_chunks_and_the_accepted_iterate_apart(tmp_path):
    w = _ladder()
    c, net, cfg, _h = _stream_chain()
    c.dt_h = 1 / 288
    _fail_method(c, "_readback", 3)                                         # chunks 0 and 1 booked; chunk 2 accepted, not read back
    p = str(tmp_path / "iterates.jsonl")
    with pytest.raises(_Injected):
        w.run_logged(c, w.IterateLog(p), t_end=6 / 288, rain=lambda t: 0.0, V0=net.V_max() * 0.8)
    r = w.read_iterates_jsonl(p)
    mem = json.loads(json.dumps(c.fb_iterates))
    assert [x["k"] for x in r["commits"]] == [0, 1] and [x["k"] for x in r["accepts"]] == [0, 1, 2]
    assert r["records"] == [x for x in mem if x["k"] < 2] and r["partial"] == [x for x in mem if x["k"] == 2]
    assert r["partial"][-1]["retained"] and sum(x["retained"] for x in r["partial"]) == 1
    assert sum(x["retained"] for x in r["records"]) == 2


def test_the_reader_refuses_the_superseded_event_schema(tmp_path):
    """iterates-events-1 (9ea6bb6) committed at the interface's acceptance; no such archive exists, and none is read as booked."""
    w = _ladder()
    p = tmp_path / "iterates.jsonl"
    p.write_text(json.dumps(dict(event="header", schema="iterates-events-1")) + "\n")
    with pytest.raises(ValueError, match="iterates-events-1"):
        w.read_iterates_jsonl(str(p))


def test_a_sink_is_bit_identical_to_no_sink(tmp_path):
    w = _ladder()
    out = []
    for sink in (False, True):
        c, net, cfg, _h = _stream_chain(max_iter=3)
        c.dt_h = 1 / 288
        log = w.IterateLog(str(tmp_path / f"it{int(sink)}.jsonl")) if sink else None
        res = w.run_logged(c, log, t_end=4 / 288, rain=lambda t: 0.0, V0=net.V_max() * 0.8)
        out.append((res, c))
    (a, ca), (b, cb) = out
    for f in ("times", "V_seg", "exchange_rate", "seg_wet", "seg_far", "fb_resid", "fb_flag", "part_dS"):
        assert np.array_equal(getattr(a, f), getattr(b, f)), f
    assert a.ledger == b.ledger and ca.fb_iterates == cb.fb_iterates


def test_the_reader_reads_the_schema_1_stream_as_run(tmp_path):
    """W4b-2n's own archives: one final record per line, no events."""
    w = _ladder()
    p = tmp_path / "iterates.jsonl"
    recs = [dict(k=0, attempt=0, it=0, retained=True, resid_max=1.0)]
    p.write_text("".join(json.dumps(x) + "\n" for x in recs))
    r = w.read_iterates_jsonl(str(p))
    assert r["schema"] == 1 and r["records"] == recs and r["partial"] == [] and r["complete"] is None and r["end"] is None


# the review stage's readers (W4b2n_review.json)
def test_review_branches_lags_and_empty_iterates():
    n = _n()
    E_, W_ = ["noflow", "noflow"], ["head", "head"]
    recs = [dict(it=i, contact=c, V_mid_in=v, omega_in=om, resid_scaled=r, inflow=[0.1, 0.0]) for i, (c, v, om, r) in enumerate((
        (E_, [0.0, 0.0], None, [100.0, 1.0]), (W_, [1e-5, 2e-5], 0.5, [8.0, 1.0]), (W_, [1e-6, 1e-6], 0.9, [7.9, 1.0]),
        (E_, [-1e-10, 0.0], 1.0001, [100.0, 1.0]), (W_, [1e-6, 1e-6], 0.05, [8.0, 1.0]), (["head", "noflow"], [1e-6, 0.0], 0.05, [7.9, 1.0])))]
    assert "".join(n.branch(r, 2) for r in recs) == "EWWEWM"
    d3 = n.lag_distance([r["resid_scaled"] for r in recs], 3)
    assert d3[0] == 0.0 and d3[1] == 0.0 and d3[2] == 0.0                    # period 3: the vectors repeat
    assert n.lag_distance([r["resid_scaled"] for r in recs], 1)[0] == pytest.approx(0.92)
    quiet = [dict(it=i, contact=E_, V_mid_in=[0.0, 0.0], omega_in=(None if i == 0 else 0.5), resid_scaled=[0.0, 0.0], inflow=[0.0, 0.0]) for i in range(2)]
    e = n.empty_iterates(quiet + recs, 2)                                   # a chunk without inflow is not counted
    assert e == dict(no_inflow_iterates=2, at_start=1, at_start_exactly_zero=1, by_update=1, by_update_negative=1, by_update_omega_ge_1=1,
                     by_update_omega_min=1.0001, W_iterates=3, M_iterates=1)


def test_review_wet_area_limit():
    n = _n()
    a = n.wet_area_limit(0.25, 0.3125, -1.0 / 14.5)
    assert a["bottom"] == pytest.approx(0.285714, abs=1e-6) and a["fringe_sidewalls"] == pytest.approx(0.157635, abs=1e-6)
    assert a["total"] == pytest.approx(0.443350, abs=1e-6)
