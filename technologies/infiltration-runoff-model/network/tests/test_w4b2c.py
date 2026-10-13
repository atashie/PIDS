"""W4b-2c (prereg docs/plans/2026-10-13-W4b-2c-continuation-prereg.md §2.7, §3.1, §7 deviation 1): M34 the capped mean wall
(`correction_wall="capped"`), M35 its record (`m34`) and the wet part's counterfactual soil-to-fill diagnostic (`wet_gain_diag`),
the U gates and the driver's readers. Mock hosts; no ParFlow.

Written before the code. The mock set-up values marked "chosen in B" are asserted where they are used, so no gate is vacuous."""
import contextlib
import json
import os
import subprocess
import sys

import numpy as np
import pytest

import test_w4b2w as T
from test_w4b2w import (DT, Q, _mock, _dw, _retained, _chunks, _t_gates, _supply, _set_wall, _fp, _coupler_fp, _w, DW_SUPPLY_EXCESS,
                        DW_WT_DRY, _bottom)
from test_w4b_extensions import _ladder                                  # noqa: E402
from test_w4b1d_stability import _chain                                  # noqa: E402
from test_w4b2 import _dw_pair, _dw_coupler                              # noqa: E402
from pids_network.sidecar import coupler as cmod
from pids_network.sidecar.coupler import capped_wall
from pids_network.exchange.radial import RadialRichards

TOL_V = 1e-12


@contextlib.contextmanager
def _wall(w, **extra):
    """Every Coupler built inside takes correction_wall=w (and `extra`) unless given explicitly."""
    orig = cmod.Coupler.__init__

    def init(self, *a, **kw):
        kw.setdefault("correction_wall", w)
        for key, v in extra.items():
            kw.setdefault(key, v)
        orig(self, *a, **kw)
    cmod.Coupler.__init__ = init
    try:
        yield
    finally:
        cmod.Coupler.__init__ = orig


def _c():
    _ladder()
    import w4b2c
    return w4b2c


def _no(recs, *keys):
    """The records without the named top-level keys (and `wl.<key>` for 'wl.<key>')."""
    out = []
    for r in recs:
        r = json.loads(json.dumps(r))
        for key in keys:
            if key.startswith("wl."):
                if "wl" in r:
                    r["wl"].pop(key[3:], None)
            else:
                r.pop(key, None)
        out.append(r)
    return out


def _res_fp(res):
    import dataclasses
    return _fp({f.name: getattr(res, f.name) for f in dataclasses.fields(res)})


# ---- U1: the default and the guards ------------------------------------------------------------------------------------------
def test_U1_default_is_mean():
    c0, net, r0 = _mock(True)
    with _wall("mean"):
        c1, net, r1 = _mock(True)
    assert _coupler_fp(c0, r0) == _coupler_fp(c1, r1)
    sup = lambda t0, t1: np.array([0.0, DW_SUPPLY_EXCESS * (t1 - t0)])
    V0 = np.array([0.0, _dw_pair().V_max()[1]])
    c0, net, r0 = _dw(True, sup, V0)
    with _wall("mean"):
        c1, net, r1 = _dw(True, sup, V0)
    assert _coupler_fp(c0, r0) == _coupler_fp(c1, r1)
    assert all("m34" not in r for r in c0.fb_iterates) and all("wet_gain_cf" not in r["wl"] for r in c0.fb_iterates)


@pytest.mark.parametrize("bad", ["no_correction", "k1", "no_submodel", "value", "diag_without_wl"])
def test_U1_capped_is_refused_outside_its_configuration(bad):
    from test_w4b2 import _rc_cfg, DW_KERNEL, DW_RING
    kw = dict(correction_wall="capped", exchange_correction=True)
    if bad == "no_correction":
        kw["exchange_correction"] = False
    if bad == "value":
        kw["correction_wall"] = "profile"
    if bad == "diag_without_wl":
        kw = dict(wet_gain_diag=True, exchange_correction=True)
    if bad == "k1":
        with pytest.raises(ValueError, match="correction_wall"):
            _chain("pad", "loam", 0.9, 0.21, feedback=dict(host=False), contact="K1", elevation=True, **kw)
        return
    if bad == "no_submodel":
        from pids_network.sidecar.coupler import Coupler
        from test_w4b_extensions import HydrostaticHost
        cfg = _rc_cfg("loam")
        with pytest.raises(ValueError, match="correction_wall"):
            Coupler(HydrostaticHost(cfg, 1.5), _dw_pair(), seg_sump_cells={}, seg_kernel_cells={0: [(19, 6)], 1: DW_KERNEL}, z_rim={0: 3.0},
                    submodel=None, mapping="layers", return_to={0: (19, 9), 1: (19, 9)}, correction_wall="capped")
        return
    with pytest.raises(ValueError, match="correction_wall|wet_gain_diag"):
        _chain("pad", "loam", 0.9, 0.21, feedback=dict(host=False), **kw)


# ---- U2: the mean path ---------------------------------------------------------------------------------------------------------
def test_U2_t2s_water_limited_chunks_take_the_mean_path_bit_for_bit():
    cm, net, rm = _mock(True)
    with _wall("capped"):
        cc, net, rc = _mock(True)
    n_corr = 0
    for r in cc.fb_iterates:
        for k, m in enumerate(r["m34"]):
            if r["wl"]["corrected"][k]:
                n_corr += 1
                assert m is not None and m["path"] == "mean" and m["n_capped"] == 0 and m["n_gain"] == 0, (k, m)
                assert m["c"] == pytest.approx((r["accepted"][k] - r["Ed"][k]) / (net.segments[k].L * r["wet_frac"][k]), rel=1e-12)
            else:
                assert m is None
    assert n_corr > 0                                                                          # not vacuous
    assert _fp(_no(cc.fb_iterates, "m34")) == _fp(cm.fb_iterates) and _res_fp(rc) == _res_fp(rm)


# ---- U3: T7c (b) resolved --------------------------------------------------------------------------------------------------------
def test_U3_t7c_b_passes_under_the_capped_wall():
    sup = lambda t0, t1: np.array([0.0, DW_SUPPLY_EXCESS * (t1 - t0)])
    V0 = np.array([0.0, _dw_pair().V_max()[1]])
    cks = {}
    with _wall("capped"):
        c, net, res = _dw(True, sup, V0, cks=cks, wt=1.5)
        replayed = 0
        for r in _retained(c):
            m = r["m34"][0]
            if r["wl"]["corrected"][0] and r["wl"]["branch"][0] == "head":
                assert m["path"] == "replay" and (m["n_capped"] > 0 or m["n_gain"] > 0), m
                assert abs(m["gap"]) <= 1e-12 * max(1.0, abs(m["W"])), m
                assert r["wl"]["pressure"]["ok"][0] is True and r["wl"]["pressure"]["n_viol"][0] == 0
                replayed += 1
        assert replayed > 0                                                                        # the finding's segment (not vacuous)
        _t_gates(c, cks, lambda **kw: _dw(True, sup, None, wt=1.5, **kw), 2 * DT, host=False)      # every clause, no allow


# ---- U4: a ponded segment depleting within the chunk -----------------------------------------------------------------------------
U4_PSI = -3.0                 # the wet and dry models' soil [m] (chosen in B): a dry wall, so the head's flux decays within the chunk
U4_FRAC = 1.0                 # V0 as a fraction of the WL capacity's chunk volume (chosen in B; the accepted fraction asserted)


def _u4_prep(c, net):
    for s in net.segments:
        c.subs[s.sid].psi[:] = U4_PSI
        c.subs[s.sid].S0 = c.subs[s.sid].storage
        c.dry[s.sid].psi[:] = U4_PSI
        c.dry[s.sid].S0 = c.dry[s.sid].storage


def _u4_V0():
    """WL's chunk capacity volume per segment on the U4 soil (iterate 0 of a supplied chunk at V = 0), scaled by U4_FRAC."""
    c, net, res = _mock(True, q=Q, n_chunks=1, prep=_u4_prep)
    it0 = _chunks(c)[0][0]
    assert all(b == "wl" for b in it0["wl"]["branch"])
    return np.array([U4_FRAC * it0["E_proposal"][k] * it0["dt"] for k in range(19)])


def _u4(wall, extra_prep=None, cks=None):
    V0 = _u4_V0()
    def prep(c, net):
        _u4_prep(c, net)
        if extra_prep is not None:
            extra_prep(c, net)
    with _wall(wall):
        return _mock(True, q=0.0, V0=V0, n_chunks=1, prep=prep, cks=cks)


def test_U4_a_depleting_segment_fails_the_step_wise_check_under_mean_and_passes_under_capped():
    cm, net, rm = _u4("mean")
    rmean = _retained(cm)[0]
    frac = [rmean["accepted"][k] / rmean["E_proposal"][k] for k in range(19)]
    assert all(0.9 <= f < 1.0 for f in frac), frac                                             # the cap binds near the proposal
    assert any(ok is False for ok in rmean["wl"]["pressure"]["ok"])                              # mean fails (not vacuous)
    cks = {}
    cc, net, rc = _u4("capped", cks=cks)
    r = _retained(cc)[0]
    assert all(r["wl"]["pressure"]["ok"][k] is True for k in range(19))
    for k in range(19):
        m = r["m34"][k]
        assert r["wl"]["corrected"][k] and m["path"] in ("mean", "replay") and abs(m["gap"]) <= 1e-12 * max(1.0, abs(m["W"]))
    assert any(r["m34"][k]["path"] == "replay" for k in range(19))
    with _wall("capped"):
        _t_gates(cc, cks, lambda **kw: _mock(True, q=0.0, prep=_u4_prep, **kw), DT)


# ---- U5: the c solver --------------------------------------------------------------------------------------------------------------
def _check(h, Qm, sc, W):
    out = capped_wall(h, Qm, sc, W)
    assert out["ok"]
    q, c = np.asarray(out["q"], float), out["c"]
    w = np.asarray(sc, float)[:, None] * np.asarray(h, float)[None, :]
    assert float((w * q).sum()) == pytest.approx(W, rel=1e-14, abs=1e-300)
    assert np.all(q <= np.asarray(Qm, float) + 1e-15) and c <= max(float(np.max(Qm)), 0.0) + 1e-15
    return out


def test_U5_the_c_solver():
    h = [0.1, 0.2, 0.3]
    out = _check(h, [[3.0, 2.0, 1.0]], [1.0], 0.8)
    assert out["c"] == pytest.approx(5.0 / 3.0, rel=1e-14) and out["n_capped"] == 2 and out["n_gain"] == 0
    out = _check(h, [[2.0, -1.0, 1.0]], [1.0], 0.1)                                     # mixed sign: the gain kept
    assert out["c"] == pytest.approx(0.75, rel=1e-14) and out["q"][0][1] == -1.0 and out["n_gain"] == 1
    assert out["G"] == pytest.approx(-0.2) and out["P"] == pytest.approx(0.5)
    out = _check(h, [[2.0, 2.0, 2.0]], [2.0], 1.2)                                      # equal fluxes
    assert out["c"] == pytest.approx(1.0, rel=1e-14)
    out = _check(h, [[3.0, 2.0, 1.0]], [1.0], 0.0)                                      # all capped
    assert out["c"] == 0.0 and np.all(np.asarray(out["q"]) == 0.0)
    out = _check(h, [[3.0, 0.0, 1.0], [1.0, 1.0, 1.0]], [1.0, 0.5], 0.5)              # two columns, one common c
    assert out["c"] > 0.0
    assert capped_wall(h, [[0.0, 0.0, 0.0]], [1.0], 0.0)["ok"]                          # zero
    assert not capped_wall(h, [[3.0, 2.0, 1.0]], [1.0], 1.5)["ok"]                      # W - G > P: fallback
    assert not capped_wall(h, [[2.0, -1.0, 1.0]], [1.0], -0.5)["ok"]                    # W - G < 0: fallback
    mp = cmod.mean_path_ok
    assert mp([[3.0, 2.0, 1.0]], 1.0) and not mp([[3.0, 2.0, 1.0]], 1.0 + 1e-15) and not mp([[3.0, -1.0, 4.0]], 0.5)


# ---- U6: subdivision ---------------------------------------------------------------------------------------------------------
def test_U6_a_failed_replay_step_is_halved_and_the_volume_stays_exact():
    def fail_once(c, net):
        m = c.subs[net.segments[0].sid]
        orig = m.step
        st = dict(n=0)

        def step(dt, wall, far):
            if wall[0] == "flux" and st["n"] == 0:
                st["n"] = 1
                return False, 0
            return orig(dt, wall, far)
        m.step = step
    c, net, res = _u4("capped", extra_prep=fail_once)
    first = _chunks(c)[0][0]["m34"][0]
    assert first["path"] == "replay" and first["subdivisions"] == 1 and abs(first["gap"]) <= 1e-12 * max(1.0, abs(first["W"]))


# ---- U7: the drywell ---------------------------------------------------------------------------------------------------------
U7_LEVEL = 0.3                # m (chosen in B): several head slices
U7_N_DRY = 2                  # the lowest slices' soil at U7_DRY (chosen in B): their uptake binds the cap
U7_DRY = -60.0
U7_WET = -0.002               # the next slices up (to 0.75 m) very wet but unsaturated: a fringe-zone head slice drains into the fill
U7_DT = 0.2                   # d (chosen in B): one long chunk


def _u7_prep(c, net):
    dw = c.drywells[1]
    st = dw["stack"]
    order = np.argsort(np.asarray(dw["z"], float))
    for j in order[:U7_N_DRY]:
        st.psi[j, :] = U7_DRY
    for j in order[U7_N_DRY:12]:
        st.psi[j, :] = U7_WET
    st.S0 = st.storage_cols()
    c.dt_h = U7_DT


def test_U7_the_drywell_replays_with_one_common_c_and_its_gains_kept():
    V0 = np.array([0.0, _dw_pair().segments[1].V_of_h(U7_LEVEL)])
    none = lambda t0, t1: np.zeros(2)
    with _wall("capped"):
        c, net, res = _dw(True, none, V0, n_chunks=1, prep=_u7_prep, wt=DW_WT_DRY, t_end=U7_DT)
    r = _retained(c)[0]
    assert r["wl"]["corrected"][1] and r["accepted"][1] < r["E_proposal"][1]                     # the cap binds (not vacuous)
    m = r["m34"][1]
    assert m["path"] == "replay" and m["n_gain"] > 0 and abs(m["gap"]) <= 1e-12 * max(1.0, abs(m["W"]))
    sl = r["wl"]["slices"][1]
    head = np.array(sl["head"], bool)
    assert head.sum() >= 2 and r["wl"]["pressure"]["ok"][1] is True
    gin, gout = np.array(sl["gross_in"]), np.array(sl["gross_out"])
    assert float((gin - gout)[~head].sum()) == pytest.approx(r["Ed_proposal"][1] * r["dt"], rel=1e-9, abs=1e-18)   # seepage = its proposal
    assert float((gin - gout)[head].sum()) == pytest.approx(m["W"], rel=1e-9)
    assert (gin[head] > 0.0).any() and (gout[head] > 0.0).any()                                 # both directions (T8c's; not vacuous)
    hn, rn = np.array(m["slices"]["head_net"]), np.array(m["slices"]["net"])                    # per head slice [m^3]
    assert hn.size == head.sum() and max(m["n_capped_slices"]) > 0
    assert np.all(np.sign(rn) * np.sign(hn) >= 0.0), (hn, rn)                                    # no slice reverses direction
    assert float(rn.sum()) == pytest.approx(m["W"], rel=1e-9)


# ---- U8: the transition sequence ---------------------------------------------------------------------------------------------
U8_CAP = 0.0635               # m^3/d: the pad mock's WL capacity per segment (W4b-2w T2: 0.02 against 0.0635); asserted below
U8_PHASES = ((1.5, 1), (0.1, 4), (0.0, 1), (0.3, 2))   # (x WL capacity, chunks): onset, depletion while supplied then WL, supply
                                                        # end, rewetting (chosen in B, §7 deviation 1 (g))


def _u8_supply():
    edges = np.cumsum([0] + [n for _f, n in U8_PHASES])

    def sup(t0, t1):
        tm = 0.5 * (t0 + t1) / DT
        for (f, _n), a, b in zip(U8_PHASES, edges[:-1], edges[1:]):
            if a <= tm < b:
                return np.full(19, f * U8_CAP * (t1 - t0))
        return np.zeros(19)
    return sup, edges


def test_U8_onset_depletion_supply_end_and_rewetting_in_order():
    sup, edges = _u8_supply()
    n = int(edges[-1])
    cks = {}
    with _wall("capped", wet_gain_diag=True):
        c, net, res = _mock(True, supply=sup, n_chunks=n, cks=cks)
        it0 = _chunks(c)[0][0]
        assert all(b == "wl" for b in it0["wl"]["branch"])
        assert U8_PHASES[0][0] * U8_CAP > min(it0["E_proposal"]) and max(it0["E_proposal"]) >= 1.5 * U8_PHASES[-1][0] * U8_CAP
        assert not res.fb_flag[1:].any()
        _t_gates(c, cks, lambda **kw: _mock(True, supply=sup, **kw), n * DT)
    L = res.ledger
    assert abs(L["resid"] - L["exchange"]) <= 1e-9 * max(abs(L["exchange"]) + abs(L["Q_outlet"]), 1e-9)
    cen = _c().census(_retained(c), t_a=edges[1] * DT, t_b=edges[3] * DT, vmax=net.V_max())
    assert all(cen["exercised"].values()), cen["exercised"]
    firsts = {kind: min(e["t"] for e in cen["events"] if e["kind"] == kind) for kind in ("onset", "depletion", "supply_end", "rewetting")}
    assert firsts["onset"] < firsts["depletion"] < firsts["supply_end"] < firsts["rewetting"], firsts


# ---- U9: item 2 ---------------------------------------------------------------------------------------------------------------
def test_U9_the_wet_parts_counterfactual_is_reported_and_changes_nothing():
    def prep(c, net):
        for s in net.segments:
            _set_wall(c.subs[s.sid], -0.005)
    with _wall("capped", wet_gain_diag=True):
        c1, net, r1 = _mock(True, q=0.0, prep=prep, n_chunks=1)
    with _wall("capped"):
        c0, net, r0 = _mock(True, q=0.0, prep=prep, n_chunks=1)
    assert _fp(_no(c1.fb_iterates, "wl.wet_gain_cf")) == _fp(c0.fb_iterates) and _res_fp(r1) == _res_fp(r0)
    cf = _chunks(c1)[0][0]["wl"]["wet_gain_cf"]
    assert all(x is not None and x["advanced"] and x["gross_out"] > 0.0 for x in cf)
    with _wall("capped", wet_gain_diag=True):
        c2, net, r2 = _mock(True, q=0.0, n_chunks=1)
    cf2 = _chunks(c2)[0][0]["wl"]["wet_gain_cf"]
    assert all(x is not None and not x["advanced"] and x["gross_out"] == 0.0 and x["net_into_soil"] == 0.0 for x in cf2)
    assert c2.cf_advances == 0 and c1.cf_advances > 0


# ---- U10: the record and the readers ---------------------------------------------------------------------------------------------
def test_U10_the_m34_record_round_trips():
    with _wall("capped", wet_gain_diag=True):
        c, net, res = _mock(True)
    for r in c.fb_iterates:
        assert "m34" in r and len(r["m34"]) == net.n and "wet_gain_cf" in r["wl"]
        assert json.loads(json.dumps(r)) == json.loads(json.dumps(json.loads(json.dumps(r))))
        for m in r["m34"]:
            if m is not None:
                assert set(m) >= {"path", "c", "W", "G", "P", "realized", "gap", "n_steps", "n_capped", "n_gain", "subdivisions"}


def _syn(k, t, dt, branch, V0, V_end, inflow=None, attempt=0):
    n = len(branch)
    return dict(k=k, t=t, dt=dt, attempt=attempt, inflow=list(inflow or [0.0] * n),
                wl=dict(branch=list(branch), books=dict(V0=list(V0), V_end=list(V_end))))


def test_U10_census_on_a_synthetic_sequence():
    w = _c()
    recs = [_syn(0, 0.0, 1.0, ["wl"], [0.0], [0.0], [1.0]),
            _syn(1, 1.0, 1.0, ["head"], [0.0], [0.5], [2.0]),                # onset
            _syn(2, 2.0, 1.0, ["head"], [0.5], [0.0], [0.1]),                # depletion
            _syn(3, 3.0, 1.0, ["wl"], [0.0], [0.0], [0.1]),
            _syn(4, 4.0, 1.0, ["empty"], [0.0], [0.0], [0.0]),               # supply end
            _syn(5, 5.0, 1.0, ["wl"], [0.0], [0.0], [0.1])]                  # rewetting (t >= t_b, wl before t_a)
    cen = w.census(recs, t_a=2.0, t_b=5.0, vmax=[1.0])
    kinds = [(e["kind"], e["k"]) for e in cen["events"]]
    assert ("onset", 1) in kinds and ("depletion", 2) in kinds and ("supply_end", 4) in kinds and ("rewetting", 5) in kinds
    assert cen["exercised"] == dict(onset=True, depletion=True, supply_end=True, rewetting=True)
    assert w.census(recs, t_a=2.0, t_b=6.0, vmax=[1.0])["exercised"]["rewetting"] is False
    assert w.empty_boundary(recs[2]) and not w.empty_boundary(_syn(9, 9.0, 1.0, ["head"], [0.5], [0.4], [0.0]))


def test_U10_k1_reads_repeated_empty_branch_failure():
    w = _c()
    eb = _syn(0, 0.0, 1.0, ["head"], [0.5], [0.0], [0.0])
    ok = w.k1_reading([dict(rec=eb, attempt=1, flagged=False, evaluations=5), dict(rec=eb, attempt=0, flagged=False, evaluations=3)])
    assert ok["repeated_empty_branch_failure"] == "none"
    bad = w.k1_reading([dict(rec=eb, attempt=1, flagged=False, evaluations=5), dict(rec=eb, attempt=2, flagged=False, evaluations=9)])
    assert bad["repeated_empty_branch_failure"].startswith("repeated")
    fl = w.k1_reading([dict(rec=eb, attempt=2, flagged=True, evaluations=24)])
    assert fl["repeated_empty_branch_failure"].startswith("repeated") and fl["flagged"] == 1


def test_U10_integrated_and_stability():
    w = _c()
    t = np.array([0.0, 0.5, 1.0, 1.5, 2.0])
    z = dict(times=t, exchange_rate=np.array([0, 2.0, 2.0, 4.0, 4.0]), exchange_wet=np.array([0, 1.0, 1.0, 2.0, 2.0]),
             exchange_dry=np.array([0, 1.0, 1.0, 2.0, 2.0]), network_inflow=np.array([0, 1.0, 1.0, 1.0, 1.0]),
             return_seg=np.array([[0, 0], [1.0, 1.0], [0, 0], [0, 0], [0, 0]]), spill=np.array([0, 0.25, 0, 0, 0]),
             outlet_vol=np.array([0, 0.1, 0.1, 0.1, 0.1]), runoff_rate=np.array([0, 2.0, 2.0, 2.0, 2.0]),
             V_seg=np.array([[0, 0], [0.5, 0.5], [0.2, 0.2], [0, 0], [0, 0]]))
    X = w.integrated(z, (1.0, 2.0))
    assert X[1.0]["A"] == pytest.approx(2.0) and X[1.0]["I"] == pytest.approx(2.0) and X[1.0]["R"] == pytest.approx(1.25)
    assert X[1.0]["Q"] == pytest.approx(0.2) and X[1.0]["Roff"] == pytest.approx(2.0) and X[1.0]["V_tot"] == pytest.approx(0.4)
    assert X[2.0]["A"] == pytest.approx(6.0) and X[2.0]["A_wet"] == pytest.approx(3.0)
    Y = json.loads(json.dumps({str(k): v for k, v in X.items()}))
    Y = {float(k): dict(v) for k, v in Y.items()}
    Y[2.0]["Roff"] += 0.05                                         # 0.83 % of s = 6
    s = w.stability(X, Y)
    assert s["reading"] == "stable" and s["max_frac"] == pytest.approx(0.05 / 6.0)
    Y[2.0]["Roff"] += 0.02                                         # 1.17 %
    s = w.stability(X, Y)
    assert s["reading"].startswith("not stable") and s["first"]["e"] == 2.0 and s["first"]["quantity"] == "Roff"
    s = w.stability(X, {1.0: X[1.0]})
    assert s["reading"] == "readable to 1.0"
    assert w.stability(X, Y, labels=("timing immaterial at the 1 % scale", "material"))["reading"].startswith("material")


def test_U10_the_schedule_and_endpoints_are_the_registered_ones():
    w = _c()
    assert [w.T_A, w.T_B, w.T_C] == pytest.approx([0.249984, 0.374982, 0.45831], abs=1e-12)
    assert list(w.ENDPOINTS) == pytest.approx([0.083328, 0.124992, 0.166656, 0.20832, 0.249984, 0.29165, 0.333316, 0.374982, 0.416646, 0.45831], abs=1e-12)
    assert [x for p in w.SCHEDULE for x in p] == pytest.approx([0.0, 0.249984, 0.5, 0.374982, 0.45831, 0.5], abs=1e-12)
    from pids_network.sidecar import parflow_host as ph
    assert all(ph.rnd(x) == x for x in w.ENDPOINTS)                                             # on the host clock
    assert set(w.EXTRA) == set(w.ENDPOINTS) - {w.T_A, w.T_B, w.T_C}


# ---- U11: W4b-2w's T suite under "capped" (§7 deviation 1 (b)) -------------------------------------------------------------------
U11_EXCLUDED = ("test_off_is_bit_identical_to_the_code_before_the_build", "test_T9_ponded_runs_are_untouched")


def test_U11_the_w4b2w_suite_passes_under_capped():
    here = os.path.dirname(os.path.abspath(__file__))
    env = dict(os.environ, PYTHONPATH=os.pathsep.join([here, os.path.dirname(here), os.environ.get("PYTHONPATH", "")]))
    args = [sys.executable, "-m", "pytest", "-q", "-s", "-p", "no:cacheprovider", "-p", "_w4b2c_capped", "tests/test_w4b2w.py"]
    for name in U11_EXCLUDED:
        args += ["--deselect", f"tests/test_w4b2w.py::{name}"]
    p = subprocess.run(args, cwd=os.path.dirname(here), capture_output=True, text=True, env=env)
    tail = "\n".join(p.stdout.splitlines()[-15:])
    assert p.returncode == 0, tail
    assert "W4b-2c plugin: correction_wall=capped" in p.stdout                                   # the switch took
    assert "T7c (b) pinned finding" not in p.stdout                                              # the allow is not invoked
    print(tail)
