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


# ---- M29 (a): the incremental iterate archive -------------------------------------------------------------------------
def test_the_jsonl_archive_equals_the_in_memory_records(tmp_path):
    w = _ladder()
    c, net, cfg, _h = _chain("pad", "loam", 0.23, 0.21, host=lambda cfg: _SnapHost(cfg, 0.23), feedback=dict(host=False), archive_iterates=True)
    c.dt_h = 1 / 288
    log = w.IterateLog(str(tmp_path / "iterates.jsonl"))
    seen = []
    def hook(k, ck):
        log.flush(c.fb_iterates)
        seen.append(log.n)
    c.run(t_end=5 / 288, rain=lambda t: 0.0, V0=net.V_max() * 0.8, on_chunk_start=hook)
    log.flush(c.fb_iterates)
    lines = [json.loads(s) for s in open(tmp_path / "iterates.jsonl")]
    assert lines == json.loads(json.dumps(c.fb_iterates)) and len(lines) == len(c.fb_iterates) > 5
    assert seen[0] == 0 and all(b >= a for a, b in zip(seen, seen[1:]))
    log.flush(c.fb_iterates)                                              # idempotent
    assert sum(1 for _ in open(tmp_path / "iterates.jsonl")) == len(c.fb_iterates)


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
