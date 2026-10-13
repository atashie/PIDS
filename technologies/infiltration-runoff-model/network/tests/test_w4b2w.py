"""W4b-2w (prereg docs/plans/2026-10-13-W4b-2w-water-limited-contact-prereg.md §2.8, as amended §8): M32 the water-limited
contact (WL) as a setting, M33 its record and books, the solver's and the sub-models' added diagnostics, M31's attempt index,
the mock transition gates T and the driver's readings. Mock hosts; no ParFlow.

Written before the code (prereg §5). The GOLDEN fingerprints were taken on the code at 8e5ff80, before any W4b-2w change: "off
is bit-identical to the current code" is tested against them, not against the new code itself."""
import dataclasses
import hashlib
import json

import numpy as np
import pytest

from test_w4b_extensions import _ladder                                 # noqa: E402
from test_w4b1d_stability import RespondingHost, _chain, ROWS_SEG, _calibrate_g      # noqa: E402
from test_w4b2 import _dw_coupler, _dw_pair, _rc_cfg, _chain3          # noqa: E402
from test_w4b_extensions import HydrostaticHost                         # noqa: E402
from pids_network import Segment, Network
from pids_network.solver import NetworkSolver
from pids_network.exchange.radial import RadialRichards, WallMonitor
from pids_network.exchange.planar_stack import HEAD, SEEPAGE
from pids_network.sidecar import parflow_host as ph

DT, Q, WT = 1 / 288, 0.02, 0.9
# taken at 8e5ff80 (before the build) by the same `_fp` on the same constructions (prereg §2.8 test 1)
GOLDEN = {"e_mock": "7a0920dc9c1b3ef0", "e_mock_corr": "1e2cb85ea30c7b96", "p1_corr1": "bbbb216d035eb903",
          "m_mock_corr": "de27e16ff96dd8cd", "dw_corr": "ab0556787891733a", "solver_routed": "95435bd8f4bc12d3",
          "solver_chain3": "c08cae9cb086a7e1", "solver_dw": "30b3d9e63f000aba", "radial": "dc571b11fb912e26", "stack": "93ea4e4303adb58f"}
SOLVER_FIELDS = ("times", "V", "h", "outlet_rate", "outlet_cum", "overflow_rate", "overflow_cum", "exchange_cum", "newton_iters",
                 "link_cum", "routed_cum")                                 # the Result fields at 8e5ff80


def _w():
    _ladder()
    import w4b2w
    return w4b2w


def _canon(x):
    if isinstance(x, dict):
        return {str(k): _canon(v) for k, v in sorted(x.items(), key=lambda kv: str(kv[0]))}
    if isinstance(x, (list, tuple)):
        return [_canon(v) for v in x]
    if isinstance(x, np.ndarray):
        return _canon(x.tolist())
    if isinstance(x, np.floating):
        return float(x)
    if isinstance(x, np.integer):
        return int(x)
    if isinstance(x, np.bool_):
        return bool(x)
    return x


def _fp(x):
    return hashlib.sha256(json.dumps(_canon(x), sort_keys=True, allow_nan=True).encode()).hexdigest()[:16]


def _strip(recs):
    """The iterate records without the `wl` block (WL off has none; prereg §2.7)."""
    return [{k: v for k, v in r.items() if k != "wl"} for r in recs]


def _coupler_fp(c, res, strip=False):
    d = {f.name: getattr(res, f.name) for f in dataclasses.fields(res)}
    recs = getattr(c, "fb_iterates", None) or []
    return _fp(dict(res=d, iters=_strip(recs) if strip else recs))


def _resp(wt=WT, r_c=0.3):
    return lambda cfg: RespondingHost(cfg, wt, r_c=np.full(cfg.ny, r_c) if np.isscalar(r_c) else r_c, kernel_cols=(5, 6, 7), ring_cols=(4, 8))


def _mock(wl, n_chunks=2, q=Q, supply=None, V0=None, host=True, corr=True, prep=None, cks=None, start=None, t_end=None, probe=None,
          probe_attempt=0, schedule=None, **kw):
    """The W4b-2e mock (pad chain, loam, table 0.9 m, the responding host), with the correction (§8-4) and WL on or off."""
    sup = supply if supply is not None else (lambda t0, t1: np.full(19, q * (t1 - t0)))
    c, net, cfg, h = _chain("pad", "loam", WT, 0.21, host=_resp(), feedback=dict(host=host, **kw), archive_iterates=True,
                            supply=sup, exchange_correction=corr, water_limited=wl)
    c.dt_h = DT
    if prep is not None:
        prep(c, net)
    if probe is not None:
        return c, net, c.run(t_end=t_end, rain=lambda t: 0.0, start=start, probe=probe, probe_attempt=probe_attempt)
    on = None if cks is None else (lambda k, ck: cks.__setitem__(k, ck))
    res = c.run(t_end=(n_chunks * DT if t_end is None else t_end), rain=lambda t: 0.0,
                V0=(None if start is not None else (np.zeros(net.n) if V0 is None else V0)), start=start, on_chunk_start=on,
                schedule=schedule)
    return c, net, res


def _retained(c):
    return [r for r in c.fb_iterates if r["retained"]]


def _chunks(c):
    out = {}
    for r in c.fb_iterates:
        out.setdefault(r["k"], []).append(r)
    return out


# ---- test 1: the setting -----------------------------------------------------------------------------------------------------
@pytest.fixture(scope="module")
def off_corr():
    """The corrected W4b-2e mock with WL off over two chunks (the T2 contrast and the golden e_mock_corr)."""
    c, net, res = _mock(False)
    return dict(c=c, net=net, res=res)


def test_off_is_bit_identical_to_the_code_before_the_build(off_corr):
    c, net, res = _mock(False, corr=False)
    assert _coupler_fp(c, res) == GOLDEN["e_mock"]
    assert _coupler_fp(off_corr["c"], off_corr["res"]) == GOLDEN["e_mock_corr"]
    c, net, cfg, _h = _chain("pad", "loam", 0.23, 0.21, feedback=dict(host=False), archive_iterates=True, exchange_correction=True)
    c.dt_h = 1 / 288
    res = c.run(t_end=10 / 288, rain=lambda t: 0.0, V0=net.V_max() * 0.8)
    assert _coupler_fp(c, res) == GOLDEN["p1_corr1"]
    c, net, cfg, host = _dw_coupler(1.5, feedback=dict(host=False), archive_iterates=True, exchange_correction=True,
                                    supply=lambda t0, t1: np.array([0.0, 0.05 * (t1 - t0)]))
    c.dt_h = 1 / 288
    res = c.run(t_end=2 / 288, rain=lambda t: 0.0, V0=np.zeros(2))
    assert _coupler_fp(c, res) == GOLDEN["dw_corr"]


def _m_mock(wl):
    g, net0, cfg0 = _calibrate_g()
    r_c = np.zeros(cfg0.ny)
    for k, rows in enumerate(ROWS_SEG["pad"]):
        for j in rows:
            r_c[j] = 2.0 / max(float(g[k]), 1e-9)
    c, net, cfg, host = _chain("pad", "loam", 0.25, 0.21, host=_resp(0.25, r_c), feedback=dict(host=True), archive_iterates=True,
                               exchange_correction=True, water_limited=wl)
    c.dt_h = 1 / 48
    V0 = np.array([seg.V_of_h(seg.z_bed + seg.D - 0.25 + 0.02) for seg in net.segments])
    return c, c.run(t_end=20 / 48, rain=lambda t: 0.0, V0=V0)


def _solver_runs():
    segs = [Segment(sid=k, kind="channel", L=0.2, w=0.25, D=0.3, z_bed=1.0, n_f=0.4, K_f=864.0) for k in range(2)]
    net = Network(segs); net.overflow_to = {0: 1}
    routed = NetworkSolver(net).run(np.array([net.V_max()[0], 0.0]), t_end=0.01, dt=0.001, inflow=lambda t: np.array([0.1, 0.0]),
                                    exchange=lambda t, h: np.array([0.0, 1.0]))
    chain3 = NetworkSolver(_chain3()).run(np.zeros(3), t_end=0.05, dt=0.001, inflow=lambda t: np.array([0.4, 0.0, 0.0]),
                                          exchange=lambda t, h: np.array([0.0, 0.01, 0.02]))
    dw = NetworkSolver(_dw_pair()).run(np.zeros(2), t_end=0.06, dt=0.0002, inflow=lambda t: np.array([2.0, 0.0]))
    return dict(solver_routed=routed, solver_chain3=chain3, solver_dw=dw), net


def test_the_solver_and_the_sub_models_are_bit_identical_with_their_diagnostics():
    runs, _net = _solver_runs()
    for key, res in runs.items():
        assert _fp({f: getattr(res, f) for f in SOLVER_FIELDS}) == GOLDEN[key], key
    soil = ph.vg_of(_rc_cfg("loam"))
    for mon in (False, True):
        m = RadialRichards(soil, 0.1, 0.12, n=12, geometry="planar"); m.set_initial(-0.02)
        if mon:
            m.monitor = WallMonitor(soil, m.A_wall, m.d_w, p0=-0.03125)
        m.advance_to(0.003472, ("flux", 1e-5), ("dirichlet", -150.0))
        assert _fp(dict(psi=m.psi, I_wall=m.I_wall, I_far=m.I_far, n=m.n_steps, dt=m.dt)) == GOLDEN["radial"], mon
    for mon in (False, True):
        c, net, cfg, host = _dw_coupler(1.5)
        dw = c.drywells[1]; st = dw["stack"]; idx = np.arange(dw["k"].size)
        kind = np.full(idx.size, SEEPAGE); kind[-1] = HEAD
        val = np.full(idx.size, c.h_ae_f); val[-1] = -0.03125
        if mon:
            st.monitor = WallMonitor(st.soil, st.A_wall, st.d_w, p0=np.where(kind == HEAD, val, np.nan), m=idx.size)
        st.advance(idx, 0.003472, kind, val, c._dw_far(dw))
        assert _fp(dict(psi=st.psi, I_wall=st.I_wall, I_far=st.I_far, carry=st.carry, n=st.n_steps)) == GOLDEN["stack"], mon


@pytest.mark.parametrize("bad", ["feedback", "mapping", "contact", "submodel", "correction", "entry_gate", "prescribed"])
def test_on_is_refused_outside_its_configuration(bad):
    """§2.1 as amended §8-4: feedback=, mapping 'layers', contact 'lumped', a sub-model, the correction, the entry gate (the
    two-part rule) and not prescribed=; each missing piece refused on its own, the message naming it."""
    from pids_network.sidecar.coupler import Coupler
    from test_w4b1d_stability import HydrostaticHost
    w = _ladder()
    from dataclasses import replace
    cfg = replace(w.box("pad", "loam", 0.25, sumps=True), sx=0.0, sy=0.0, pad=None)
    net, ss, sk, zr, sp, ff, info, rt = w.chain(cfg, "pad", 0.21)
    kw = dict(submodel=dict(soil=ph.vg_of(cfg), n=24, r_out=0.5), far_field=ff, entry_gate=True, mapping="layers", return_to=rt,
              feedback=dict(host=False), exchange_correction=True, water_limited=True)
    Coupler(HydrostaticHost(cfg, 0.9), net, ss, sk, zr, **kw)                   # the full configuration is accepted
    change = dict(feedback=dict(feedback=None), mapping=dict(mapping="band", feedback=None), contact=dict(contact="K1"),
                  submodel=dict(submodel=None, entry_gate=False, exchange_correction=False), correction=dict(exchange_correction=False),
                  entry_gate=dict(entry_gate=False), prescribed=dict(prescribed=dict(capture=[], psi={})))[bad]
    word = dict(feedback="feedback", mapping="mapping", contact="contact", submodel="submodel", correction="exchange_correction",
                entry_gate="entry_gate", prescribed="prescribed")[bad]
    with pytest.raises(ValueError, match=word):
        Coupler(HydrostaticHost(cfg, 0.9), net, ss, sk, zr, **dict(kw, **change))


# ---- the solver's added diagnostics (§8-1) -----------------------------------------------------------------------------------
def test_the_routed_volumes_are_gross_and_directional():
    runs, net = _solver_runs()
    r = runs["solver_routed"]
    assert np.allclose(r.routed_out_cum[-1], [1e-3, 0.0], rtol=0, atol=1e-15) and np.allclose(r.routed_in_cum[-1], [0.0, 1e-3], rtol=0, atol=1e-15)
    assert np.array_equal(r.routed_out_cum - r.routed_in_cum, r.routed_cum)            # the signed book is their difference
    assert np.all(np.diff(r.routed_in_cum, axis=0) >= 0.0) and np.all(np.diff(r.routed_out_cum, axis=0) >= 0.0)
    assert r.clip_cum.shape == r.routed_cum.shape and np.all(r.clip_cum == 0.0)
    assert r.newton_resid.shape == r.times.shape and np.all(r.newton_resid[1:] <= 1.0)


def test_a_nonconverged_newton_is_recorded_not_hidden():
    net = _chain3()
    res = NetworkSolver(net, max_newton=1).run(np.zeros(3), t_end=0.01, dt=0.005, inflow=lambda t: np.array([40.0, 0.0, 0.0]))
    assert res.newton_resid[1:].max() > 1.0


# ---- the sub-model monitor (§8-2, §8-3) --------------------------------------------------------------------------------------
def test_T2b_the_monitor_finds_the_reviews_interval_violation():
    """T2b: the review's counterexample (an initially wet wall cell draining to a dry far boundary under a constant positive flux):
    18 of 82 accepted steps have q > Q_cap, the maximum +2.00225 at t 2.64e-6 d, while the endpoint passes (Q_cap 12.9472)."""
    soil = ph.vg_of(_rc_cfg("loam"))
    m = RadialRichards(soil, 0.1, 0.12, n=12, geometry="planar"); m.set_initial(-0.02)
    m.monitor = mon = WallMonitor(soil, m.A_wall, m.d_w, p0=-0.03125)
    m.advance_to(0.003472, ("flux", 1e-5), ("dirichlet", -150.0))
    s = mon.summary(0)
    assert s["n_steps"] == 82 and s["n_viol"] == 18 and not s["ok"]
    assert s["m_max"] == pytest.approx(2.00225, abs=5e-6) and s["t_max"] == pytest.approx(2.64375e-06, rel=1e-6)
    assert s["Qcap_end"] == pytest.approx(12.9472, abs=5e-5) and s["q_end"] == 1e-5 and s["q_end"] <= s["Qcap_end"]
    assert s["sign_q"] == "positive" and s["sign_Qcap"] == "negative"
    assert s["gross_in"] == pytest.approx(1e-5 * 0.003472, rel=1e-12) and s["gross_out"] == 0.0


def test_the_monitor_reads_a_head_wall_as_equality_and_splits_the_directions():
    soil = ph.vg_of(_rc_cfg("loam"))
    m = RadialRichards(soil, 0.1, 0.12, n=12, geometry="planar"); m.set_initial(-0.5)
    m.monitor = mon = WallMonitor(soil, m.A_wall, m.d_w, p0=-0.03125)
    m.advance_to(0.003472, ("head", -0.03125), ("dirichlet", -150.0))
    s = mon.summary(0)
    assert s["ok"] and abs(s["m_max"]) <= 1e-12 * max(abs(s["q_end"]), 1e-30) and s["n_viol"] == 0
    I_wall = m.I_wall * m.A_wall
    assert s["gross_in"] - s["gross_out"] == pytest.approx(I_wall, rel=1e-12) and s["gross_in"] > 0.0
    m = RadialRichards(soil, 0.1, 0.12, n=12, geometry="planar"); m.set_initial(-0.01)           # wetter than the head: soil -> wall
    m.monitor = mon = WallMonitor(soil, m.A_wall, m.d_w, p0=-0.03125)
    m.advance_to(0.003472, ("head", -0.03125), ("noflow", None))
    s = mon.summary(0)
    assert s["gross_out"] > 0.0 and s["gross_in"] == 0.0 and s["sign_q"] == "negative"


# ---- test 2: continuity at zero ----------------------------------------------------------------------------------------------
def _same_contact(a, b):
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(_same_contact(a[k], b[k]) for k in a)
    if isinstance(a, (tuple, list)):
        return len(a) == len(b) and all(_same_contact(x, y) for x, y in zip(a, b))
    if isinstance(a, np.ndarray) or isinstance(b, np.ndarray):
        return np.asarray(a).shape == np.asarray(b).shape and np.asarray(a).tobytes() == np.asarray(b).tobytes()
    if isinstance(a, float) and isinstance(b, float) and np.isnan(a) and np.isnan(b):
        return True
    return a == b


def test_wl_is_the_head_contact_at_zero_depth_bit_for_bit():
    """§2.2 test 2: WL's contact at V = 0 equals the head contact at the smallest positive V (its depth rounds to 0), channel and
    drywell; the channel's wet fraction is the zero-depth fringe fraction (2|h_ae,f| + w) / (2D + w)."""
    c, net, cfg, h = _chain("pad", "loam", WT, 0.21, host=_resp(), feedback=dict(host=False), exchange_correction=True, water_limited=True)
    far = {s.sid: np.array(c._far_psi(s.sid), float) for s in net.segments}
    V0, Vt = np.zeros(net.n), np.full(net.n, np.nextafter(0.0, 1.0))
    wl = c.contacts(V0, far=far, wl=set(range(net.n)))
    head = c.contacts(Vt, far=far)
    empty = c.contacts(V0, far=far)
    seg = net.segments[0]
    for k in range(net.n):
        assert _same_contact(wl[k], head[k]), k
        assert wl[k][0][0] == "head" and empty[k][0][0] == "noflow" and empty[k][1] == 0.0
        assert wl[k][1] == pytest.approx(min((2 * min(-c.h_ae_f, seg.D) + seg.w) / (2 * seg.D + seg.w), 1.0), rel=1e-15)
    assert _same_contact(c.contacts(V0, far=far, wl=set()), empty)
    c, net, cfg, host = _dw_coupler(1.5, feedback=dict(host=False), exchange_correction=True, water_limited=True)
    far = {s.sid: np.array(c._far_psi(s.sid), float) for s in net.segments}
    wl = c.contacts(np.zeros(2), far=far, wl={0, 1})
    head = c.contacts(np.full(2, np.nextafter(0.0, 1.0)), far=far)
    assert _same_contact(wl[1], head[1]) and wl[1][0] == ("head", -0.03125) and wl[1][1] == pytest.approx(1 / 43, rel=1e-12)
    assert c.contacts(np.zeros(2), far=far)[1][0] == ("seepage", c.h_ae_f)


# ---- test 3: the projection --------------------------------------------------------------------------------------------------
def test_the_update_is_projected_with_wl_and_unchanged_without():
    c_on, *_ = _chain("pad", "loam", WT, 0.21, host=_resp(), feedback=dict(host=False), exchange_correction=True, water_limited=True)
    c_off, *_ = _chain("pad", "loam", WT, 0.21, host=_resp(), feedback=dict(host=False), exchange_correction=True)
    V = np.array([0.0, 1e-9, 2e-6] + [1e-7] * 16)
    out = np.array([-3e-9, 0.0, 1e-6] + [-1e-7] * 16)
    for om in (0.5, 1.0, 1.0875, 1.5):
        raw = V + om * (out - V)
        assert np.array_equal(c_off._fb_update(V, om, out), raw)
        got = c_on._fb_update(V, om, out)
        assert np.array_equal(got, np.maximum(raw, 0.0)) and np.all(got >= 0.0)
        pos = raw >= 0.0
        assert np.array_equal(got[pos], raw[pos])                               # every nonnegative update unchanged, bit for bit


# ---- test 4: the selector ----------------------------------------------------------------------------------------------------
def test_each_eligibility_term_alone_selects_wl():
    """§2.2 as amended §8-3: terms 1-3 (chunk-start storage, prescribed inflow, a link flow toward k or route eligibility), each
    alone; all zero: empty. Term 3 (a) is a rate at the trial heads, (b) a Boolean."""
    c, net, cfg, h = _chain("pad", "loam", WT, 0.21, host=_resp(), feedback=dict(host=False), exchange_correction=True, water_limited=True)
    n = net.n
    z = np.zeros(n)
    e = c._wl_eligibility(z, z, z)
    assert not e["sel"].any() and np.all(e["link_in"] == 0.0) and not e["route"].any()
    V = z.copy(); V[3] = 1e-9
    assert np.flatnonzero(c._wl_eligibility(V, z, z)["sel"]).tolist() == [3]
    I = z.copy(); I[5] = 1e-12
    assert np.flatnonzero(c._wl_eligibility(z, I, z)["sel"]).tolist() == [5]
    Vp = z.copy(); Vp[7] = net.V_max()[7] * 0.5                                # a ponded neighbour: link flow toward 6 and / or 8
    e = c._wl_eligibility(z, z, Vp)
    toward = sorted(set(np.flatnonzero(e["link_in"] > 0.0).tolist()))
    assert toward and set(toward) <= {6, 8} and np.array_equal(e["sel"], e["link_in"] > 0.0)
    cd, netd, cfgd, hostd = _dw_coupler(1.5, feedback=dict(host=False), exchange_correction=True, water_limited=True)
    Vp = np.array([0.0, netd.V_max()[1]])                                      # the drywell full: route-eligible channel 0
    e = cd._wl_eligibility(np.zeros(2), np.zeros(2), Vp)
    assert e["route"].tolist() == [True, False] and e["sel"].tolist() == [True, False]
    e = cd._wl_eligibility(np.zeros(2), np.zeros(2), np.array([0.0, netd.V_max()[1] * 0.999]))
    assert not e["route"].any()


def _set_wall(m, psi_w, cells=3):
    m.psi[:cells] = psi_w
    m.S0 = m.storage


def test_term_4_re_advances_only_the_channels_it_selects_and_their_dry_advance_is_bit_identical():
    """Term 4 (channels): the empty prepass's dry gain selects WL; only those segments are restored and re-advanced, and the dry
    model's per-area advance is the same in both branches, bit for bit (§8-3); a drywell's term 4 is not applied."""
    def prep(c, net):
        _set_wall(c.dry[net.segments[4].sid], -0.02)
    c, net, res = _mock(True, n_chunks=1, q=0.0, prep=prep)
    it0 = _chunks(c)[0][0]
    wl = it0["wl"]
    assert wl["branch"][4] == "wl" and wl["eligibility"]["Ed_prepass"][4] < 0.0 and wl["sigma"][4] == 1
    assert all(b == "empty" for k, b in enumerate(wl["branch"]) if k != 4)
    assert wl["dry_per_area"]["prepass"][4] == wl["dry_per_area"]["selected"][4]          # bit for bit (float equality)
    assert wl["eligibility"]["Ed_prepass"][4] * (1.0 - it0["wet_frac"][4]) == pytest.approx(it0["Ed_proposal"][4], rel=1e-12)


# ---- test 5: the mock transition gates T (§3.1 as amended §8) ----------------------------------------------------------------
def _supply(on, q, n=19, seg=None):
    """A piecewise supply: rate q on the chunk intervals in `on` [(t0, t1), ...] (chunk units of DT), per segment (or only `seg`)."""
    def f(t0, t1):
        v = sum(max(0.0, min(t1, b * DT) - max(t0, a * DT)) for a, b in on) * q
        out = np.full(n, v)
        if seg is not None:
            out = np.zeros(n); out[seg] = v
        return out
    return f


def _t_gates(c, cks, mk, t_end, host=True, reeval=True, allow=None):
    """Each chunk's retained iterate passes N2's clauses (a)-(e), (g) and the transfer agreement (`wl_clauses`), every iterate's
    trial is nonnegative, and the re-evaluation from the chunk's checkpoint at the retained (V_mid_in, Psi_in) and attempt equals
    the retained record on M0_COUPLED + wl, bit for bit. The re-evaluation runs to the original run's `t_end` (a last chunk's
    length is t_end - t, not dt_h) and, for a loop without the host, on the local map. `allow(k, cl, ret)` (§7 deviation 2 (c)(i)):
    a pinned finding outside WL's contract -- it asserts the finding and returns True. Returns the clauses per chunk."""
    w = _w()
    out = {}
    for k, recs in sorted(_chunks(c).items()):
        ret = [r for r in recs if r["retained"]][-1]
        assert all(min(r["V_mid_in"]) >= 0.0 for r in recs), k
        cl = w.wl_clauses(ret)
        assert cl["admissible"] or (allow is not None and allow(k, cl, ret)), (k, cl["failing"])
        if reeval:
            ck = cks[k]
            Psi = {int(s): v for s, v in ret["Psi_in"].items()}
            c2, net2, got = mk(start=ck, t_end=t_end, probe=lambda evaluate, info: evaluate(ret["V_mid_in"], Psi, host=host),
                               probe_attempt=ret["attempt"])
            rt = lambda x: json.loads(json.dumps(x))                        # both as archived (a dict's int keys become strings)
            fi = w.fields_identical(rt(ret), rt(got), w.M0_COUPLED + ("wl",))
            assert fi["pass_"], (k, fi)
        out[k] = cl
    return out


def test_T1_empty_without_supply_is_untouched():
    c_on, net, r_on = _mock(True, q=0.0)
    c_off, net, r_off = _mock(False, q=0.0)
    assert _coupler_fp(c_on, r_on, strip=True) == _coupler_fp(c_off, r_off)
    for r in c_on.fb_iterates:
        wl = r["wl"]
        assert all(b == "empty" for b in wl["branch"]) and all(s == 0 for s in wl["sigma"])
        e = wl["eligibility"]
        assert all(x == 0.0 for x in e["V0"] + e["I_dt"] + e["link_in"]) and not any(e["route"])
        assert all(x is not None and x >= 0.0 for x in e["Ed_prepass"])
        assert all(a == 0.0 for a in r["accepted"])


@pytest.fixture(scope="module")
def t2():
    cks = {}
    c, net, res = _mock(True, cks=cks)
    return dict(c=c, net=net, res=res, cks=cks)


def test_T2_empty_with_supply_below_capacity_is_water_limited_at_exact_zero(t2, off_corr):
    c, res = t2["c"], t2["res"]
    _t_gates(c, t2["cks"], lambda **kw: _mock(True, **kw), 2 * DT)
    for ret in _retained(c):
        wl = ret["wl"]
        assert all(b == "wl" for b in wl["branch"]) and all(v == 0.0 for v in ret["V_mid_in"])
        assert all(abs(a - i) <= 1e-12 * i for a, i in zip(ret["accepted"], ret["inflow"]))
        assert all(v <= 1e-12 for v in wl["books"]["V_end"])                                   # §7 deviation 2 (a)
        assert all(wl["pressure"]["ok"]) and all(n > 0 for n in wl["pressure"]["n_steps"])     # every step of the booked march
    assert not res.fb_flag[1:].any()
    assert all("empty" not in r["wl"]["branch"] for r in c.fb_iterates)                       # never the empty branch while I > 0
    print("T2 iterates per chunk:", res.fb_iters[1:].tolist())
    # WL off, the same corrected mock: it returns to the empty branch (W4b-2e's test bed; §8-4: re-asserted with the correction)
    recs = off_corr["c"].fb_iterates
    assert any(r["it"] > 0 and all(x == "noflow" for x in r["contact"]) and min(r["V_mid_in"]) < 0.0 for r in recs)


def _timing(q, supply, V0=None, label=""):
    """§2.5: the chunk against the same forcing over 8 equal sub-chunks (reported, not gated)."""
    c1, net, r1 = _mock(True, q=q, supply=supply, V0=V0, n_chunks=1)
    c8, net, r8 = _mock(True, q=q, supply=supply, V0=V0, t_end=DT, schedule=[DT / 8] * 8, on_limit="flag")
    acc = lambda c: sum(float(np.sum(r["accepted"])) * r["dt"] for r in _retained(c))
    empty_or_pond = [float(t) for t, V in zip(r8.times[1:], r8.V_seg[1:]) if (V.sum() > 0.0) != (r8.V_seg[0].sum() > 0.0)]
    rep = dict(label=label, accepted_1=acc(c1), accepted_8=acc(c8), V_end_1=float(r1.V_seg[-1].sum()), V_end_8=float(r8.V_seg[-1].sum()),
               first_change_8=(empty_or_pond[0] if empty_or_pond else None), flagged_8=int(r8.fb_flag[1:].sum()))
    print("timing:", rep)
    return rep


def test_T3_supply_above_capacity_ponds_on_the_head_branch():
    q = 0.4                                                       # >= 2 x every segment's WL capacity (segment 18 spans three rows)
    cks = {}
    c, net, res = _mock(True, q=q, n_chunks=1, cks=cks)
    it0 = _chunks(c)[0][0]
    assert all(b == "wl" for b in it0["wl"]["branch"]) and q >= 2.0 * max(it0["E_proposal"])       # WL's capacity on chunk 0
    ret = _retained(c)[0]
    assert all(b == "head" for b in ret["wl"]["branch"]) and min(ret["V_mid_in"]) > 0.0 and min(ret["wl"]["books"]["V_end"]) > 0.0
    assert all(abs(a - e) <= 1e-12 * e for a, e in zip(ret["accepted"], ret["E_proposal"]))     # the cap does not bind
    assert not res.fb_flag[1:].any()
    _t_gates(c, cks, lambda **kw: _mock(True, q=q, **kw), DT)
    _timing(q, None, label="T3 onset")


def test_T4_a_ponded_fill_depletes_then_takes_its_branch():
    V0 = np.full(19, 0.5 * 0.064 * DT)                          # about half the chunk's capacity volume: empties within chunk 0
    for q, want in ((0.0, "empty"), (Q, "wl")):
        sup = _supply([(1, 2)], q)
        cks = {}
        c, net, res = _mock(True, supply=sup, V0=V0, cks=cks)
        r0, r1 = _retained(c)[:2]
        assert r0["k"] == 0 and r1["k"] == 1
        b0 = r0["wl"]["books"]
        assert all(v <= 1e-12 for v in b0["V_end"]) and all(v > 0.0 for v in b0["V0"])          # it empties within chunk 0 (dev. 2 (a))
        assert all(b == "head" for b in r0["wl"]["branch"]) and min(r0["V_mid_in"]) > 0.0
        assert all(a < e for a, e in zip(r0["accepted"], r0["E_proposal"])) and r0["correction_applied"]
        zero = [k for k in range(19) if r1["wl"]["books"]["V0"][k] == 0.0]                     # §7 deviation 2 (a): exact-zero starts
        assert len(zero) >= 17 and all(r1["wl"]["branch"][k] == want for k in zero), (q, r1["wl"]["branch"])
        print("T4 residue segments (start of chunk 1):", {k: (r1["wl"]["books"]["V0"][k], r1["wl"]["branch"][k]) for k in range(19) if k not in zero})
        assert not res.fb_flag[1:].any()
        _t_gates(c, cks, lambda **kw: _mock(True, supply=sup, **kw), 2 * DT)
    _timing(0.0, _supply([], 0.0), V0=V0, label="T4 depletion")


def _wet_dry_walls(c, net):
    for s in net.segments:
        _set_wall(c.dry[s.sid], -0.02)                           # the dry part's soil seeping into the fill


def test_T5_soil_to_fill_gain_through_the_dry_wall_is_re_infiltrated_at_zero():
    cks = {}
    c, net, res = _mock(True, q=0.0, prep=_wet_dry_walls, n_chunks=1, cks=cks)
    ret = _retained(c)[0]
    wl, b = ret["wl"], ret["wl"]["books"]
    e = wl["eligibility"]
    for k in range(19):
        assert wl["branch"][k] == "wl" and e["V0"][k] == 0.0 and e["I_dt"][k] == 0.0 and e["link_in"][k] == 0.0 and not e["route"][k]
        assert e["Ed_prepass"][k] < 0.0                                                         # term 4 alone
        assert b["G"][k] > 0.0 and ret["accepted"][k] == 0.0 and b["V_end"][k] == 0.0
        assert b["wet_in"][k] - b["wet_out"][k] == pytest.approx(b["G"][k], rel=1e-9)          # the wet wall carries G
        assert b["G"][k] / ret["dt"] < ret["Ew_proposal"][k]                                    # G below WL's capacity (chosen)
    _t_gates(c, cks, lambda **kw: _mock(True, q=0.0, **kw), DT)
    c_off, net, r_off = _mock(False, q=0.0, prep=_wet_dry_walls, n_chunks=1)
    recs = c_off.fb_iterates
    returned = any(r["it"] > 0 and all(x == "noflow" for x in r["contact"]) for r in recs)
    positive = max(_retained(c_off)[-1]["V_mid_in"]) > 0.0
    assert bool(r_off.fb_flag[1]) or returned or positive                                     # §7 deviation 2 (b): not an exact-zero state


def test_T5b_the_wet_parts_soil_to_fill_direction_is_not_selected():
    """§8-3 (found in the integration): a wet model wetter than p0 at the wall, the dry model dry, no supply: sigma cannot see the
    source (the empty branch's wet wall is no-flow), so the segment stays empty, bit-identical to WL off. Not vacuous: at the
    restored state the zero-depth head would drain the soil into the fill."""
    def prep(c, net):
        for s in net.segments:
            _set_wall(c.subs[s.sid], -0.005)
    c_on, net, r_on = _mock(True, q=0.0, prep=prep, n_chunks=1)
    c_off, net, r_off = _mock(False, q=0.0, prep=prep, n_chunks=1)
    assert _coupler_fp(c_on, r_on, strip=True) == _coupler_fp(c_off, r_off)
    it0 = _chunks(c_on)[0][0]
    assert all(b == "empty" for b in it0["wl"]["branch"])
    c, net2, cfg, h = _chain("pad", "loam", WT, 0.21, host=_resp(), feedback=dict(host=False), exchange_correction=True, water_limited=True)
    prep(c, net2)
    far = {s.sid: np.array(c._far_psi(s.sid), float) for s in net2.segments}
    bc = c.contacts(np.zeros(net2.n), far=far, wl={0})[0][0]
    m = c.subs[net2.segments[0].sid]
    q = -m.A_wall * (m.soil.phi(m.psi[0]) - m.soil.phi(bc[1])) / m.d_w
    assert bc[0] == "head" and q < 0.0                                                          # soil -> fill under the head


def test_T6_interruption_and_rewetting():
    sup = _supply([(0, 2), (4, 6)], Q)
    cks = {}
    c, net, res = _mock(True, supply=sup, n_chunks=6, cks=cks)
    want = ["wl", "wl", "empty", "empty", "wl", "wl"]
    got = [set(r["wl"]["branch"]) for r in _retained(c)]
    assert got == [{w_} for w_ in want], got
    assert not res.fb_flag[1:].any()
    L = res.ledger
    moved = abs(L["exchange"]) + abs(L["Q_outlet"])
    assert abs(L["resid"] - L["exchange"]) <= 1e-9 * max(moved, 1e-9)                          # the mock books no storage
    _t_gates(c, cks, lambda **kw: _mock(True, supply=sup, **kw), 6 * DT)


@pytest.mark.parametrize("q0, label", [(0.15, "a"), (Q, "b")])
def test_T7_asymmetric_links(q0, label):
    sup = _supply([(0, 2)], q0, seg=0)
    cks = {}
    c, net, res = _mock(True, supply=sup, cks=cks)
    for ret in _retained(c):
        wl, b = ret["wl"], ret["wl"]["books"]
        src = [k for k in range(19) if b["V0"][k] > 0 or b["I_dt"][k] > 0 or b["L_in"][k] > 0 or b["R_in"][k] > 0]
        assert all(ret["accepted"][k] == 0.0 for k in range(19) if k not in src)                # no source: A = 0 exactly
        if label == "b":
            assert wl["branch"][0] == "wl" and all(x == "empty" for x in wl["branch"][1:])
    if label == "a":
        r = _retained(c)[-1]
        fed = [k for k in range(1, 19) if r["wl"]["books"]["L_in"][k] > 0.0]
        assert fed, "segment 0's ponding feeds a neighbour (not vacuous)"
        for k in fed:
            if r["wl"]["branch"][k] == "wl":
                assert r["wl"]["eligibility"]["link_in"][k] > 0.0
                assert r["wl"]["books"]["V_end"][k] <= r["wl"]["books"]["transfer_in_last"][k] * (1 + 1e-12) + 1e-12   # dev. 2 (a)
    _t_gates(c, cks, lambda **kw: _mock(True, supply=sup, **kw), 2 * DT)


def test_T7c_a_routed_only_receiver_owns_its_routed_inflow():
    """§8-1: the review's case. The amended ownership holds; the registered bound (without R_in) rejects the conservative state."""
    from pids_network.solver import segment_books
    runs, net = _solver_runs()
    r = runs["solver_routed"]
    b = segment_books(net, r, np.array([0.1, 0.0]))
    assert b["R_in"][1] == pytest.approx(1e-3, abs=1e-15) and b["A_dt"][1] == pytest.approx(9e-4, abs=1e-15)
    assert b["V_end"][1] == pytest.approx(1e-4, abs=1e-15) and max(abs(x) for x in b["resid"]) <= 1e-12
    assert b["transfer_in_last"][1] == pytest.approx(1e-4, abs=1e-15) and b["V_end"][1] <= b["transfer_in_last"][1] * (1 + 1e-12)
    amended = [a <= v + i + l + rr + 1e-12 for a, v, i, l, rr in zip(b["A_dt"], b["V0"], b["I_dt"], b["L_in"], b["R_in"])]
    registered = [a <= v + i + l + 1e-12 for a, v, i, l in zip(b["A_dt"], b["V0"], b["I_dt"], b["L_in"])]
    assert all(amended) and registered == [True, False]


DW_SUPPLY_EXCESS = 10.0                                          # m^3/d into a full drywell: >= 2 x its wall's acceptance (4.50; asserted)


class _SnapHost(HydrostaticHost):
    """The hydrostatic mock with snapshot / restore (checkpoints, the probe); the surface return is dropped, as RespondingHost
    drops it (the T gates read the network's and the sub-models' books, not the host's)."""
    def run_chunk(self, dt, top, src):
        self.t += dt

    def snapshot(self):
        return dict(press=self.press.copy(), t=self.t)

    def restore(self, snap, reason="policy"):
        self.press, self.t = snap["press"].copy(), snap["t"]


def _dw(wl, supply, V0, n_chunks=2, cks=None, start=None, t_end=None, probe=None, probe_attempt=0, prep=None, wt=1.5):
    c, net, cfg, host = _dw_coupler(wt, host=_SnapHost(_rc_cfg("loam"), wt), feedback=dict(host=False), archive_iterates=True,
                                    exchange_correction=True, water_limited=wl, supply=supply)
    c.dt_h = DT
    if prep is not None:
        prep(c, net)
    if probe is not None:
        return c, net, c.run(t_end=t_end, rain=lambda t: 0.0, start=start, probe=probe, probe_attempt=probe_attempt)
    on = None if cks is None else (lambda k, ck: cks.__setitem__(k, ck))
    return c, net, c.run(t_end=(n_chunks * DT if t_end is None else t_end), rain=lambda t: 0.0, V0=(None if start is not None else V0),
                         start=start, on_chunk_start=on)


def test_T7c_coupled_the_channel_below_a_full_drywell_is_route_eligible():
    sup = lambda t0, t1: np.array([0.0, DW_SUPPLY_EXCESS * (t1 - t0)])
    net0 = _dw_pair()
    V0 = np.array([0.0, net0.V_max()[1]])
    cks = {}
    wt = 1.5
    c, net, res = _dw(True, sup, V0, cks=cks, wt=wt)
    ret = _retained(c)
    assert DW_SUPPLY_EXCESS >= 2.0 * c.fb_iterates[0]["E_proposal"][1]                       # the full drywell's acceptance (chosen)
    assert any(r["wl"]["books"]["R_in"][0] > 0.0 for r in ret)                                 # not vacuous
    for r in ret:
        if r["wl"]["books"]["R_in"][0] > 0.0 and r["wl"]["branch"][0] == "wl":
            assert r["wl"]["eligibility"]["route"][0]

    def finding(k, cl, r):
        """§7 deviation 2 (c)(i), pinned: the reused correction's chunk-mean flux wall on channel 0, a routed-fed corrected HEAD
        segment, fails the step-wise pressure check (B: 29 of 77 steps, q 1.61 vs Q_cap -6.96 at the end); nothing else fails."""
        p = r["wl"]["pressure"]
        assert cl["failing"] == ["d"] and cl["detail"]["d"] == [0], cl
        assert r["wl"]["branch"][0] == "head" and r["wl"]["corrected"][0] and p["ok"][0] is False and p["n_viol"][0] > 0
        assert r["wl"]["eligibility"]["route"][0] and r["wl"]["books"]["R_in"][0] > 0.0
        print("T7c (b) pinned finding:", dict(k=k, n_viol=p["n_viol"][0], n_steps=p["n_steps"][0], q_end=p["q_end"][0], Qcap_end=p["Qcap_end"][0]))
        return True
    _t_gates(c, cks, lambda **kw: _dw(True, sup, None, wt=wt, **kw), 2 * DT, host=False, allow=finding)


DW_WT_DRY = 4.0                                                  # m: the table below the 3 m domain (chosen in B): no slice seeps


def test_T8_the_drywell_takes_its_supply_water_limited_at_zero():
    wt = DW_WT_DRY
    c, net, res = _dw(True, lambda t0, t1: np.array([0.0, 1e-6 * (t1 - t0)]), np.zeros(2), n_chunks=1, wt=wt)
    cap = _chunks(c)[0][0]["E_proposal"][1]                                                     # WL's capacity (iterate 0, V+ = 0)
    assert _chunks(c)[0][0]["wl"]["branch"][1] == "wl" and cap > 0.0
    q = 0.5 * cap
    sup = lambda t0, t1: np.array([0.0, q * (t1 - t0)])
    cks = {}
    c, net, res = _dw(True, sup, np.zeros(2), cks=cks, wt=wt)
    for r in _retained(c):
        wl = r["wl"]
        assert wl["branch"] == ["empty", "wl"] and r["V_mid_in"][1] == 0.0 and wl["books"]["V_end"][1] <= 1e-12
        assert abs(r["accepted"][1] - r["inflow"][1]) <= 1e-12 * r["inflow"][1]
        assert wl["pressure"]["ok"][1] and wl["pressure"]["slice"][1] is not None
    assert not res.fb_flag[1:].any()
    _t_gates(c, cks, lambda **kw: _dw(True, sup, None, wt=wt, **kw), 2 * DT, host=False)


def _bottom(dw):
    return int(np.argmin(dw["z"]))


def test_T8b_a_drywell_slice_that_changes_kind_does_not_select_wl():
    """§8-3: the bottom slice's wall cell between h_ae,f and the zero-depth head, the others dry, no supply: sigma's term 4 is not
    applied to a drywell, so it stays empty, bit-identical to WL off; the empty prepass's gain is archived. Not vacuous: the face
    law reverses at that state."""
    def prep(c, net):
        dw = c.drywells[1]
        st, j = dw["stack"], _bottom(dw)
        st.psi[j, :3] = -0.05
        st.S0 = st.storage_cols()
    none = lambda t0, t1: np.zeros(2)
    c_on, net, r_on = _dw(True, none, np.zeros(2), n_chunks=1, prep=prep)
    c_off, net, r_off = _dw(False, none, np.zeros(2), n_chunks=1, prep=prep)
    assert _coupler_fp(c_on, r_on, strip=True) == _coupler_fp(c_off, r_off)
    it0 = _chunks(c_on)[0][0]
    assert it0["wl"]["branch"][1] == "empty" and it0["wl"]["sigma"][1] == 0
    assert it0["wl"]["eligibility"]["soil_gain_empty"][1] < 0.0
    c, net2, cfg, host = _dw_coupler(1.5, feedback=dict(host=False), exchange_correction=True, water_limited=True)
    prep(c, net2)
    dw = c.drywells[1]; st, j = dw["stack"], _bottom(dw)
    face = lambda p: -st.A_wall * (st.soil.phi(st.psi[j, 0]) - st.soil.phi(p)) / st.d_w
    assert face(c.h_ae_f) < 0.0 < face(-0.03125)


def test_T8c_mixed_sign_head_slices_are_booked_gross_per_slice():
    """§8-3: a ponded drywell with head slices of both directions: the per-slice gross books sum to the net, each once."""
    level = 0.4
    def prep(c, net):
        dw = c.drywells[1]
        st = dw["stack"]
        z = np.asarray(dw["z"], float)
        wet = np.flatnonzero(level - z >= c.h_ae_f)
        lo, hi = wet[np.argmin(z[wet])], wet[np.argmax(z[wet])]
        st.psi[lo, :3] = (level - z[lo]) + 0.2                     # wetter than its fill pressure: soil -> fill
        st.psi[hi, :3] = -2.0                                       # drier: fill -> soil
        st.S0 = st.storage_cols()
    net0 = _dw_pair()
    V0 = np.array([0.0, net0.segments[1].V_of_h(level)])
    none = lambda t0, t1: np.zeros(2)
    c_on, net, r_on = _dw(True, none, V0, n_chunks=1, prep=prep)
    c_off, net, r_off = _dw(False, none, V0, n_chunks=1, prep=prep)
    assert _coupler_fp(c_on, r_on, strip=True) == _coupler_fp(c_off, r_off)
    r = _retained(c_on)[0]
    sl = r["wl"]["slices"][1]
    gin, gout, head = np.array(sl["gross_in"]), np.array(sl["gross_out"]), np.array(sl["head"], bool)
    assert (gin[head] > 0.0).any() and (gout[head] > 0.0).any()                                   # both directions (not vacuous)
    assert float((gin - gout)[head].sum()) == pytest.approx(r["Ew"][1] * r["dt"], rel=1e-9)
    assert float((gin - gout)[~head].sum()) == pytest.approx(r["Ed"][1] * r["dt"], rel=1e-9, abs=1e-18)
    print("T8c shares:", sl.get("shares"))


def test_T9_ponded_runs_are_untouched():
    c, net, cfg, _h = _chain("pad", "loam", 0.23, 0.21, feedback=dict(host=False), archive_iterates=True, exchange_correction=True,
                             water_limited=True)
    c.dt_h = 1 / 288
    res = c.run(t_end=10 / 288, rain=lambda t: 0.0, V0=net.V_max() * 0.8)
    assert _coupler_fp(c, res, strip=True) == GOLDEN["p1_corr1"]
    assert min(min(r["V_mid_in"]) for r in c.fb_iterates) > 0.0
    c, res = _m_mock(True)
    assert _coupler_fp(c, res, strip=True) == GOLDEN["m_mock_corr"]
    assert min(min(r["V_mid_in"]) for r in c.fb_iterates) > 0.0


# ---- test 6: the readings on synthetic inputs (§3 as amended §8) -------------------------------------------------------------
def _rec(n=3, branch=("wl", "wl", "empty"), dt=0.01, inflow=(0.02, 0.02, 0.0), resid=0.5, k=0, attempt=0, t=0.0):
    """A synthetic retained record that passes every N2 clause: two WL channels taking their inflow, one empty."""
    acc = [i if b == "wl" else 0.0 for i, b in zip(inflow, branch)]
    z = [0.0] * n
    wl = dict(version=1, kind=["channel"] * n, branch=list(branch), sigma=[int(b != "empty") for b in branch],
              eligibility=dict(V0=list(z), I_dt=[i * dt for i in inflow], link_in=list(z), route=[False] * n,
                               Ed_prepass=[(0.0 if b == "empty" else None) for b in branch], soil_gain_empty=[None] * n),
              books=dict(V0=list(z), I_dt=[i * dt for i in inflow], L_in=list(z), L_out=list(z), R_in=list(z), R_out=list(z), Q_out=list(z),
                         O=list(z), A_dt=[a * dt for a in acc], V_end=list(z), V_min=list(z), transfer_in_last=list(z), resid=list(z),
                         clip=list(z), G=list(z), wet_in=[a * dt for a in acc], wet_out=list(z)),
              pressure=dict(p0=[(-0.03 if b != "empty" else None) for b in branch], m_max=[(-1.0 if b != "empty" else None) for b in branch],
                            ok=[(True if b != "empty" else None) for b in branch], n_steps=[(5 if b != "empty" else 0) for b in branch],
                            n_viol=[0] * n),
              corrected=[b == "wl" for b in branch], transfer_gap_m3=list(z), newton_resid_max=0.5,
              dry_per_area=dict(prepass=[None] * n, selected=[None] * n), slices=[None] * n)
    return dict(k=k, attempt=attempt, it=2, t=t, dt=dt, retained=True, inflow=list(inflow), V_mid_in=list(z), V_mid_out=list(z),
                resid_max=resid, accepted=acc, E=acc, E_proposal=[(0.05 if b != "empty" else 0.0) for b in branch],
                Psi_in={"0": [-1.0, -1.1]}, Psi_out={"0": [-1.0, -1.1]}, contact=[("head" if b != "empty" else "noflow") for b in branch], wl=wl)


@pytest.mark.parametrize("clause", ["a", "b", "c", "c_transfer", "d_wl_V", "d_wl_pressure", "d_wl_proposal", "d_head", "d_empty",
                                    "e", "g", "none"])
def test_each_n2_clause_fails_alone(clause):
    import copy
    w = _w()
    r = _rec()
    want = {"none": None, "c_transfer": "c", "d_wl_V": "d", "d_wl_pressure": "d", "d_wl_proposal": "d", "d_head": "d", "d_empty": "d"}.get(clause, clause)
    r = copy.deepcopy(r)
    wl, b = r["wl"], r["wl"]["books"]
    if clause == "a":
        r["resid_max"] = 1.5
    elif clause == "b":
        b["V_min"][0] = -1e-20
    elif clause == "c":
        b["resid"][1] = 2e-12
    elif clause == "c_transfer":
        wl["transfer_gap_m3"][0] = 2e-12
    elif clause == "d_wl_V":
        b["V_end"][0] = 1e-9                                         # not transfer-fed: V_end must be 0
    elif clause == "d_wl_pressure":
        wl["pressure"]["ok"][1] = False
    elif clause == "d_wl_proposal":
        r["accepted"][0] = 0.06; b["A_dt"][0] = 0.06 * r["dt"]; r["inflow"][0] = 0.06; b["I_dt"][0] = 0.06 * r["dt"]
        wl["eligibility"]["I_dt"][0] = 0.06 * r["dt"]; b["wet_in"][0] = 0.06 * r["dt"]
    elif clause == "d_head":
        wl["branch"][0] = "head"                                     # with V+ = 0
    elif clause == "d_empty":
        r["accepted"][2] = 1e-9; b["A_dt"][2] = 1e-11; b["resid"][2] = 0.0; b["V_end"][2] = 0.0
        b["V0"][2] = 1e-11; wl["eligibility"]["V0"][2] = 0.0         # booked storage, sigma said none: the empty clause fails
    elif clause == "e":
        b["A_dt"][1] = b["A_dt"][1] + 1e-9; b["resid"][1] = 0.0; b["V0"][1] = 0.0
        b["V_end"][1] = 0.0                                           # takes more than V + I dt + L_in + R_in
    elif clause == "g":
        wl["branch"][0] = "head"; r["V_mid_in"][0] = 1e-12           # a supplied capacity-sufficient channel left above zero
    cl = w.wl_clauses(r)
    if want is None:
        assert cl["admissible"] and cl["failing"] == []
    else:
        assert not cl["admissible"] and want in cl["failing"], (clause, cl)
        if clause in ("d_head", "g", "c_transfer", "d_wl_V", "d_wl_pressure", "d_empty"):
            assert set(cl["failing"]) <= {want, "g", "d"}, cl


def test_a_transfer_fed_wl_segment_may_hold_its_last_substeps_inflow():
    w = _w()
    r = _rec()
    b = r["wl"]["books"]
    b["L_in"][0] = 3e-6; b["transfer_in_last"][0] = 1e-6; b["V_end"][0] = 1e-6; b["resid"][0] = 0.0
    assert "d" not in w.wl_clauses(r)["failing"]
    b["V_end"][0] = 1.1e-6
    assert "d" in w.wl_clauses(r)["failing"]


def test_m1p_and_m2p_read_each_class():
    w = _w()
    r = _rec(n=3, branch=("wl", "wl", "empty"))
    r["resid_scaled"] = [0.0, 0.0, 0.0]
    assert w.m1p_reading(r, n_ch=3)["reading"] == "locally consistent at zero"
    for bad in ("branch", "V_out", "A", "r_fill"):
        x = json.loads(json.dumps(r))
        if bad == "branch":
            x["wl"]["branch"][0] = "empty"
        elif bad == "V_out":
            x["V_mid_out"][1] = 1e-9
        elif bad == "A":
            x["accepted"][0] = 0.019
        else:
            x["resid_scaled"][1] = 1.5
        m = w.m1p_reading(x, n_ch=3)
        assert m["reading"] == "jump at zero" and bad in m["failing"], (bad, m)
    a, b = dict(Psi_out={"0": [-1.0, -1.1]}), dict(Psi_out={"0": [-1.0, -1.1 + 1.9e-4]})
    assert w.m2p_reading(a, b, 2e-4)["reading"] == "no jump on this ray"
    b["Psi_out"]["0"][1] = -1.1 + 2.1e-4
    m = w.m2p_reading(a, b, 2e-4)
    assert m["reading"] == "jump on this ray" and m["J"] == pytest.approx(2.1e-4, rel=1e-9)


def test_n1_n3_and_a3_read_conditionally_on_what_ran():
    w = _w()
    assert w.n1_reading(flagged=False, halvings=0) == "converts at attempt 0"
    assert w.n1_reading(flagged=False, halvings=1) == "converts at attempt 1"
    assert w.n1_reading(flagged=True, halvings=2) == "flagged"
    assert w.n1_reading(flagged=None, halvings=None, infeasible="stalled") == "infeasible"
    assert w.n1_reading(flagged=None, halvings=None, cost_limited=True) == "cost-limited"
    r, C = _rec(), _rec()
    assert w.n3_reading(r, C)["reading"] == "agrees with the reference"
    r2 = json.loads(json.dumps(r)); r2["Psi_out"]["0"][0] += 3e-5
    assert w.n3_reading(r2, C)["reading"] == "differs"
    r3 = json.loads(json.dumps(r)); r3["accepted"][0] += 2e-10                     # 2e-12 m^3 over dt 0.01
    assert w.n3_reading(r3, C)["reading"] == "differs"
    r4 = json.loads(json.dumps(r)); r4["attempt"] = 1
    assert w.n3_reading(r4, C)["reading"] == "unmatched (attempt 1)"
    pairs = [(_rec(k=0, t=0.0), _rec(k=0, t=0.0)), (_rec(k=1, t=0.01), _rec(k=1, t=0.01))]
    assert w.a3_reading(pairs)["reading"] == "agrees with D"
    p2 = json.loads(json.dumps(pairs)); p2[1][0]["dt"] = 0.005
    a = w.a3_reading([tuple(x) for x in p2])
    assert a["reading"] == "unmatched (schedule)" and a["rows"][0]["matched"] and not a["rows"][1]["matched"]
    p3 = json.loads(json.dumps(pairs)); p3[0][0]["accepted"][0] *= 1.00001
    assert w.a3_reading([tuple(x) for x in p3])["reading"] == "differs"


def test_the_combined_reading_names_the_first_failing_piece():
    w = _w()
    ok = dict(I=True, R=True, M0=True, M1="locally consistent at zero", M2="no jump on this ray", N1="converts at attempt 0",
              N2="admissible", A=[dict(N1="converts at attempt 0", A2="admissible"), dict(N1="converts at attempt 1", A2="admissible")])
    assert w.combined_reading(**ok) == "admissible candidate"
    for key, bad, name in (("I", False, "I"), ("R", False, "R"), ("M0", False, "M"), ("M1", "jump at zero", "M"), ("M2", "jump on this ray", "M"),
                           ("N1", "converts at attempt 1", "N"), ("N2", "not admissible (d)", "N"),
                           ("A", [dict(N1="flagged", A2="admissible")], "A"), ("A", [dict(N1="converts at attempt 0", A2="not admissible (g)")], "A")):
        got = w.combined_reading(**dict(ok, **{key: bad}))
        assert got.startswith("not admissible (") and name in got, (key, got)


# ---- test 7: the stages refuse an existing output ----------------------------------------------------------------------------
@pytest.mark.parametrize("stage", ["I", "R", "M", "N", "A", "summary", "B2"])
def test_the_stages_refuse_an_existing_output(tmp_path, stage):
    w = _w()
    names = dict(I=["W4b2w_I_fo", "W4b2w_I_rc"], R=["W4b2w_R_fo", "W4b2w_R_rc"], M=["W4b2w_M"], N=["W4b2w_N_fo", "W4b2w_N_rc"],
                 A=["W4b2w_A_fo", "W4b2w_A_rc"], summary=["W4b2w_gates"], B2=["W4b2w_B2"])[stage]
    for nm in names:
        (tmp_path / f"{nm}.json").write_text("{}")
    with pytest.raises(SystemExit, match="exists"):
        w.STAGES[stage](str(tmp_path), log=lambda *a: None)
