"""W4b-2 (prereg docs/plans/2026-10-05-W4b-2-transfer-V8-V4-N-prereg.md §4): B1 the rain schedule, B2 the open pad chain,
B3 the network's link volumes, B4 the V8 meters; B6 M5 (the drywell segment, the backing-up rule, the cylindrical stack,
the coupler's slices) and B7 the RC host (the depth-limited seal, the R meter). Mock hosts and synthetic fields; no
ParFlow."""
import numpy as np
import pytest

from test_w4b_extensions import _ladder, HydrostaticHost                # noqa: E402
from pids_network import Segment, Network, Blocked, FreeOutfall
from pids_network.solver import NetworkSolver
from pids_network.sidecar.host import MockHost
from pids_network.sidecar.coupler import Coupler

TWO = ((0.0, 0.3, 0.5), (0.5, 0.8, 0.5))


def _w2():
    _ladder()
    import w4b2
    return w4b2


# ---- B1: the rain schedule ------------------------------------------------------------------------------------------
def test_single_schedule_is_the_registered_storm():
    w = _ladder()
    assert w.SINGLE == ((0.0, w.STORM, w.RATE),)
    f = w.rain_fn(w.SINGLE)
    for t in (0.0, 1e-9, 0.3, w.STORM - 2e-9, w.STORM - 1e-9, w.STORM - 5e-10, w.STORM, w.STORM + 1e-9, 0.75, w.T_END):
        assert f(t) == w.rain_of(t), t
    assert w.schedule_switches(w.SINGLE) == [w.STORM]
    assert w.schedule_depth(w.SINGLE) == pytest.approx(w.RATE * w.STORM, rel=1e-15)
    assert w.schedule_end(w.SINGLE) == w.STORM


def test_two_storm_schedule():
    w = _ladder()
    f = w.rain_fn(TWO)
    assert [f(t) for t in (0.0, 0.2999, 0.3, 0.4, 0.5, 0.79, 0.8, 1.0)] == [0.5, 0.5, 0.0, 0.0, 0.5, 0.5, 0.0, 0.0]
    assert w.schedule_switches(TWO, extra=(1.0,)) == [0.3, 0.5, 0.8, 1.0]
    assert w.schedule_depth(TWO) == pytest.approx(0.3)
    assert w.schedule_end(TWO) == 0.8
    with pytest.raises(ValueError):
        w.rain_fn(((0.0, 0.3, 0.5), (0.2, 0.4, 0.5)))                     # overlapping pulses


def test_coupler_for_takes_the_schedule():
    w = _ladder()
    from dataclasses import replace
    cfg = replace(w.box("pad", "loam", 0.25, sumps=True), sx=0.0, sy=0.0, pad=None)
    host = HydrostaticHost(cfg, 0.325)
    c0, *_ = w.coupler_for(cfg, "pad", 0.21, host, mapping="layers")
    assert c0.switch_times == [w.STORM]
    c, net, info, rain, dd = w.coupler_for(cfg, "pad", 0.21, host, mapping="layers", rain_schedule=TWO, extra_switches=(1.0,))
    assert c.switch_times == [0.3, 0.5, 0.8, 1.0]
    assert rain(0.4) == 0.0 and rain(0.6) == 0.5
    assert c.dt_h_fn(0.4) == w.DT_REC and c.dt_h_fn(0.6) == w.DT_STORM


# ---- B2: the open pad chain (sb1) -----------------------------------------------------------------------------------
def test_pad_open_chain():
    w = _ladder()
    cfg = w.box("pad", "clay", 0.25, sumps=True)
    net, ss, sk, zr, sp, ff, info, rt = w.chain(cfg, "pad_open", 0.2298, profile="discrete")
    z = cfg.discrete_surface_profile()
    assert net.n == 21 and info["L_total"] == pytest.approx(4.6)
    assert [s.L for s in net.segments][-3:] == pytest.approx([0.6, 0.2, 0.2])
    assert float(net.V_max().sum()) == pytest.approx(0.2298, rel=1e-12)
    assert all(ss[k] == [] for k in (19, 20)) and ss[18] == [(18, w.SUMP_COL)]
    assert {c for cs in ss.values() for c in cs} == {(j, w.SUMP_COL) for j in range(19)}
    (idx, o), = net.outlets
    assert idx == 20 and isinstance(o, FreeOutfall)
    assert o.z_out == pytest.approx(float(z[22]) - 0.1 * cfg.dy / 2, abs=1e-12) and o.L_end == cfg.dy and o.K == w.K_F
    assert net.segments[20].z_bed + net.segments[20].D == pytest.approx(float(z[22]))
    assert o.z_out < net.segments[20].z_bed + net.segments[20].D               # the lip below the segment's top can flow
    assert rt[19] == (21, w.SUMP_COL) and rt[20] == (22, w.SUMP_COL) and all(rt[k] == w.EXIT for k in range(19))
    assert sk[19] == [(21, i) for i in w.KERNEL_COLS] and ff["cells"][20] == [(22, i) for i in w.RING_COLS]
    assert info["outlet"]["kind"] == "FreeOutfall"
    # the amputated chain is unchanged
    net3, *_ = w.chain(cfg, "pad", 0.2098, profile="discrete")
    assert net3.n == 19 and isinstance(net3.outlets[0][1], Blocked)


def test_v8_hosts_and_capacity():
    w2 = _w2()
    w = _ladder()
    c_open, c_amp = w2.v8_cfg("open"), w2.v8_cfg("amp")
    assert c_open.soil == c_amp.soil == "clay" and c_open.seal_footprint and c_amp.seal_footprint
    assert c_open.seal_extra == tuple((j, w.SUMP_COL) for j in (19, 20, 21, 22))
    assert c_amp.seal_extra == tuple((j, w.SUMP_COL) for j in (19, 20))
    S_open, C_open = w2.v8_drain("open")
    S_amp, C_amp = w2.v8_drain("amp")
    assert C_open == pytest.approx(3.1522e-3, abs=1e-7) and C_amp == pytest.approx(2.8781e-3, abs=1e-7)
    assert S_open == pytest.approx(0.2297554373618827 - C_open, abs=1e-15) and S_amp == pytest.approx(0.20978673456260155 - C_amp, abs=1e-15)   # the archives' own


# ---- B3: the network's link volumes ---------------------------------------------------------------------------------
def _chain3(outlet=None):
    segs = [Segment(sid=k, kind="channel", L=0.2, w=0.25, D=0.3, z_bed=1.0 - 0.004 * k, n_f=0.4, K_f=864.0) for k in range(3)]
    net = Network(segs)
    net.connect(0, 1); net.connect(1, 2)
    net.add_outlet(2, outlet if outlet is not None else Blocked())
    return net


@pytest.mark.parametrize("outlet", [None, FreeOutfall(z_out=1.0 - 0.008 + 0.25, L_end=0.2)])
def test_link_cum_balances_the_downstream_segment(outlet):
    net = _chain3(outlet)
    sol = NetworkSolver(net)
    res = sol.run(np.zeros(3), t_end=0.05, dt=0.001, inflow=lambda t: np.array([0.4, 0.0, 0.0]),
                  exchange=lambda t, h: np.array([0.0, 0.01, 0.02]))
    assert res.link_cum.shape == (res.times.size, 2)
    last = res.link_cum[-1, 1]                                   # into segment 2
    dV = res.V[-1, 2] - res.V[0, 2]
    out = res.outlet_cum[-1].sum() + res.overflow_cum[-1, 2] + res.exchange_cum[-1, 2]
    assert last == pytest.approx(dV + out, rel=1e-9, abs=1e-14)
    first = res.link_cum[-1, 0]                                  # 0 -> 1
    assert first - last == pytest.approx(res.V[-1, 1] - res.V[0, 1] + res.overflow_cum[-1, 1] + res.exchange_cum[-1, 1], rel=1e-9, abs=1e-14)


def test_coupler_archives_link_vol_per_chunk():
    net = _chain3()
    host = MockHost(nx=1, ny=5, dx=1.0, dy=1.0, f_inf=np.zeros((5, 1)), s_cap=np.zeros((5, 1)), sump_cells=[(0, 0)], d_s=0.05,
                    route_to={(1, 0): (0, 0), (2, 0): (0, 0), (3, 0): (0, 0)})
    c = Coupler(host, net, seg_sump_cells={0: [(0, 0)]}, seg_kernel_cells={0: [(0, 0)], 1: [(1, 0)], 2: [(2, 0)]}, z_rim={0: 1.3},
                dt_h=1 / 144, return_to={1: (4, 0), 2: (4, 0)})
    res = c.run(t_end=6 / 144, rain=lambda t: 0.2)
    assert res.link_vol.shape == (res.times.size, 2) and np.all(res.link_vol[0] == 0.0)
    # every chunk's volume into segment 2 = its storage change + its overflow (no wall, Blocked)
    dV2 = np.diff(res.V_seg[:, 2])
    ov2 = res.return_seg[1:, 2] * np.diff(res.times)
    assert np.allclose(res.link_vol[1:, 1], dV2 + ov2, rtol=1e-9, atol=1e-14)


# ---- B4: the V8 meters ----------------------------------------------------------------------------------------------
def test_v8_windows_and_ratio():
    w2 = _w2()
    t = np.array([0.0, 0.25, 0.5, 0.75, 1.0, 1.1])
    cq = np.array([0.0, 0.3, 0.7, 1.2, 1.6, 1.65])
    r = w2.cq_windows(t, cq)
    assert r["storm1"] == pytest.approx(0.7) and r["storm2"] == pytest.approx(0.9) and r["ratio"] == pytest.approx(0.9 / 0.7)
    with pytest.raises(ValueError):
        w2.cq_windows(np.array([0.0, 0.49, 1.1]), np.array([0.0, 1.0, 2.0]))   # 0.5 and 1.0 must be boundaries


def test_v8_vessel_and_gain():
    w2 = _w2()
    t = np.array([0.0, 0.1, 0.3, 0.5, 0.8, 1.1])
    Vt = np.array([0.0, 0.15, 0.21, 0.205, 0.2098, 0.18])
    assert w2.s_eq(0.205, 0.2098, 0.4515) == pytest.approx(1 - 0.0048 / 0.4515)
    g = w2.storm2_gain(t, Vt, 0.2098)
    assert g["formula"] == pytest.approx((0.2098 - 0.205) / 0.21)
    assert g["literal"] == pytest.approx((0.2098 - 0.205) / 0.21)
    assert w2.P_BOX == dict(open=pytest.approx(0.43 * 0.25 * 4.6), amp=pytest.approx(0.43 * 0.25 * 4.2))


def test_v8_reference_values():
    w2 = _w2()
    r = w2.ref_v8()
    assert r["open"]["ratio"] == pytest.approx(1.2225, abs=1e-4)
    assert r["open"]["storm1"] == pytest.approx(0.7454, abs=1e-4) and r["open"]["storm2"] == pytest.approx(0.9112, abs=1e-4)
    assert r["open"]["vessel_S_0p5"] == pytest.approx(0.9870, abs=1e-4)
    assert r["amp"]["gain_formula"] == pytest.approx(0.0166, abs=1e-4)
    assert r["open"]["s_drain"] == pytest.approx(0.2298, abs=1e-4) and r["amp"]["s_drain"] == pytest.approx(0.2098, abs=1e-4)
    assert r["open"]["P_box_check"] == pytest.approx(w2.P_BOX["open"], rel=2e-3)    # S_drain / (1 - vessel_S(0))


def test_top_storage_probe():
    w2 = _w2()
    w = _ladder()
    from pids_network.sidecar import parflow_host as ph
    import w4b1f_loam as fl
    cfg = w2.v8_cfg("amp")
    p0 = ph.initial_pressure_field(cfg, ("hydrostatic", w.Z_WT))
    s0 = ph.saturation_of_pressure(cfg, p0)
    cells = tuple((j, w.SUMP_COL) for j in range(21))
    p1 = p0.copy(); p1[-1, 3, w.SUMP_COL] = 0.0
    s1 = ph.saturation_of_pressure(cfg, p1)
    d = w2.top_storage(cfg, p1, s1, cells) - w2.top_storage(cfg, p0, s0, cells)
    vol = cfg.dx * cfg.dy * cfg.thick[0]                                    # the top layer's cell volume
    phi, i = ph.vg_of(cfg).theta_s, w.SUMP_COL
    term = lambda p, s: (s * phi + ph.SS * s * p) * vol
    assert d == pytest.approx(term(p1[-1, 3, i], s1[-1, 3, i]) - term(p0[-1, 3, i], s0[-1, 3, i]), rel=1e-12)
    assert d > 0


def test_v8_readings_on_synthetic_series():
    w2 = _w2()
    t = np.array([0.0, 0.3, 0.5, 0.8, 1.0, 1.1])
    V = np.array([0.0, 0.20, 0.19, 0.21, 0.20, 0.19])
    top = np.c_[t, np.array([1.0, 1.003, 1.0029, 1.003, 1.003, 1.0028])]
    lv = np.zeros((6, 20)); lv[1:, w2.V8_LINK] = [0.4, 0.3, 0.5, 0.4, 0.05]
    r = w2.v8_readings("open", t, V, top, lv, 0.2298)
    assert r["storm1"] == pytest.approx(0.7) and r["storm2"] == pytest.approx(0.9) and r["cq_tail"] == pytest.approx(0.05)
    assert r["V_tot_0p5"] == pytest.approx(0.19 + 0.0029) and r["s_eq_0p5"] == pytest.approx(1 - (0.2298 - 0.1929) / w2.P_BOX["open"])
    ra = w2.v8_readings("amp", t, V, top, lv, 0.2098)
    assert ra["gain_formula"] == pytest.approx((0.2098 - 0.1929) / 0.203)
    with pytest.raises(ValueError):
        w2.v8_readings("amp", t, V, top[:-1], lv, 0.2098)


# ---- B5: N's references -------------------------------------------------------------------------------------------
def test_n_reference_tags_invert_to_the_registered_environment():
    w2 = _w2()
    import run_reference_set as rrs
    e = rrs.env_from_tag(w2.N_REF["amp864"])
    assert e["PF_SCENARIOS"] == "loam" and e["PF_FEATURE"] == "1" and e["PF_TRENCH_SETBACK"] == "3" and e["PF_STORM_DUR"] == "0.08"
    assert e["PF_OUTLET_PAD"] == "1" and e["PF_PAD_SY"] == "0.1" and (e["PF_NX"], e["PF_NY"], e["PF_NZ"]) == ("48", "24", "16")
    b = rrs.env_from_tag(w2.N_REF["base"])
    assert b["PF_FEATURE"] == "0" and b["PF_STORM_DUR"] == "0.08"
    assert w2.n_dense_name(w2.N_REF["base"]) == "loam_base_pad_ps0.1_sd0.08_fm10_g48x24x16"
    # the archived reference differs from N only in the storm
    import w4b1f_loam as fl
    assert fl.RES_RUNS["amp864"].replace("_sd0.6", "_sd0.08") == w2.N_REF["amp864"]
    assert fl.RES_RUNS["base"].replace("_sd0.6", "_sd0.08") == w2.N_REF["base"]


def test_n_vessel_and_top_layer_readers():
    w2 = _w2()
    nz, ny, nx = 4, 24, 48
    vol = np.full((nz, ny, nx), 0.5)
    th0 = np.full((nz, ny, nx), 0.1)
    th1 = th0.copy(); th1[:, 0:21, 22:26] += 0.2; th1[:, 22, 22] += 1.0           # outside the fill: not counted
    mask = np.zeros((nz, ny, nx), bool); mask[:, w2.N_FILL[0], w2.N_FILL[1]] = True
    V = w2.vessel_series(np.array([th0, th1]), mask, vol)
    assert V[0] == 0.0 and V[1] == pytest.approx(0.2 * 0.5 * nz * 21 * 4)
    sat = np.zeros((2, nz, ny, nx)); sat[1, -1, 0:21, 22:26] = 0.5; sat[1, -1, 0, 22] = 1.0
    top = w2.top_saturation(sat, mask[-1])
    assert top[0] == 0.0 and top[1] == pytest.approx((0.5 * 83 + 1.0) / 84)
    v = w2.n_validity(dict(vessel_peak=0.15, top_sat_max=0.7), 0.2098)
    assert v["valid"] and v["vessel_frac_peak"] == pytest.approx(0.15 / 0.2098)
    assert not w2.n_validity(dict(vessel_peak=0.2, top_sat_max=0.7), 0.2098)["valid"]
    assert not w2.n_validity(dict(vessel_peak=0.1, top_sat_max=0.995), 0.2098)["valid"]


def test_n_readings_on_synthetic_runs():
    w2 = _w2()
    t = np.array([0.0, 0.04, 0.08, 0.2, 0.38])
    z = dict(times=t, lane_gap=np.array([t, [0.0, 0.0, 0.004, 0.01, 0.012]]), lane_all=np.array([t, [0.0, 0.001, 0.006, 0.014, 0.016]]),
             top_storage=np.c_[t, [1.0, 1.001, 1.002, 1.002, 1.0015]], V_seg=np.array([[0.0, 0.0], [0.01, 0.0], [0.03, 0.01], [0.04, 0.02], [0.035, 0.02]]))
    zc = dict(lane_gap=np.array([t, [0.0, 0.002, 0.03, 0.06, 0.07]]), lane_all=np.array([t, [0.0, 0.003, 0.034, 0.07, 0.08]]))
    re = np.array([0.0, 0.08, 0.38])
    ref = dict(arrest=0.06, all_lanes_reduction=0.065, band=[0.05, 0.07],
               runs=dict(base=dict(edges=re.tolist(), lanes_cum=dict(gap=[0.0, 0.03, 0.08])),
                         amp864=dict(lanes_cum=dict(gap=[0.0, 0.003, 0.02]), vessel_V=[0.0, 0.05, 0.06])))
    r = w2.n_readings(z, zc, ref)
    assert r["arrest"] == pytest.approx(0.058) and r["d_arrest"] == pytest.approx(-0.002) and r["inside_band"]
    assert r["all_lanes_reduction"] == pytest.approx(0.064)
    assert r["reduction_rain_off"] == pytest.approx(0.026) and r["reduction_rain_off_ref"] == pytest.approx(0.027)
    assert r["V_tot_peak"] == pytest.approx(0.06 + 0.002) and r["V_tot_end"] == pytest.approx(0.055 + 0.0015)
    assert r["vessel_ref_peak"] == pytest.approx(0.06)


# ---- B6 (a): the drywell segment, the capped junction, the backing-up rule ------------------------------------------
N_F = 0.384999


def _dw_pair(V0=(0.0, 0.0), rule="cap"):
    ch = Segment(sid=0, kind="channel", L=0.2, w=0.25, D=0.3125, z_bed=2.6875, n_f=N_F, K_f=864.0)
    dw = Segment(sid=1, kind="drywell", L=0.2, w=0.25, D=2.6875, z_bed=0.0, n_f=N_F, K_f=864.0)
    net = Network([ch, dw])
    net.connect(0, 1, L=1.5, area=0.05, area_rule=rule)
    net.overflow_to = {1: 0}
    return net


def test_drywell_segment_geometry():
    dw = Segment(sid=1, kind="drywell", L=0.2, w=0.25, D=2.6875, z_bed=0.0, n_f=N_F, K_f=864.0)
    assert dw.plan_area == pytest.approx(0.05) and dw.V_max == pytest.approx(N_F * 0.05 * 2.6875)
    assert dw.wetted_area(1.0) == pytest.approx(0.05) and dw.wetted_area(0.0) == 0.0 and dw.d_wetted_area(1.0) == 0.0
    assert dw.h_of_V(dw.V_max / 2) == pytest.approx(2.6875 / 2)
    with pytest.raises(ValueError):
        Segment(sid=2, kind="well", L=0.2, w=0.25, D=1.0, z_bed=0.0, n_f=0.4, K_f=1.0)


def test_junction_area_is_the_capped_wetted_section():
    net = _dw_pair()
    ch = net.segments[0]
    for d, A in ((0.0, 0.0), (0.01, 0.0025), (0.2, 0.05), (0.3, 0.05)):
        h = np.array([ch.z_bed + d, 1.0])
        Q, dQi, dQj = net.link_flows(h)
        assert Q[0] == pytest.approx(864.0 * A * (h[0] - h[1]) / 1.5, rel=1e-12, abs=1e-15), d
    # a horizontal link without an area keeps the upwind wetted section (the registered chains, bit-identical)
    net2 = _chain3()
    assert net2.links[0].area is None


def test_switched_junction_has_no_root_near_empty():
    """§7 deviation 1: the registered switch (A_v whenever the channel holds water) leaves the implicit step without a root
    while the channel is nearly empty -- the solve ends on a residual; the capped rule closes."""
    out = {}
    for rule in ("switch", "cap"):
        net = _dw_pair(rule=rule)
        res = NetworkSolver(net).run(np.zeros(2), t_end=0.002, dt=0.0002, inflow=lambda t: np.array([2.0, 0.0]))
        out[rule] = abs(res.ledger.residual()) / (2.0 * 0.002)
    assert out["cap"] <= 1e-10 and out["switch"] > 1e-3, out


def test_drywell_fills_before_the_channel():
    net = _dw_pair()
    res = NetworkSolver(net).run(np.zeros(2), t_end=0.06, dt=0.0002, inflow=lambda t: np.array([2.0, 0.0]))
    Vch, Vdw = res.V[:, 0] / net.V_max()[0], res.V[:, 1] / net.V_max()[1]
    early = Vdw < 0.75
    assert early.sum() > 10 and np.all(Vch[early] <= 0.1)                      # the channel stays nearly empty while the well fills
    assert Vch[np.flatnonzero(Vdw >= 0.9)[0]] < 0.5                            # the well is 90 % full before the channel is half full
    assert abs(res.ledger.residual()) <= 1e-10 * 2.0 * 0.06


def test_full_drywell_backs_up_into_the_channel():
    net = _dw_pair()
    Vmax = net.V_max()
    res = NetworkSolver(net).run(np.array([0.0, Vmax[1]]), t_end=0.01, dt=0.0005, inflow=lambda t: np.array([0.5, 0.0]))
    assert 0.5 * 0.01 < Vmax[0]                                                  # the channel can hold it
    assert np.all(res.overflow_cum[-1] == 0.0)                                   # nothing booked as overflow
    assert res.V[-1, 1] == pytest.approx(Vmax[1], rel=1e-12)
    assert res.V[-1, 0] == pytest.approx(0.5 * 0.01, rel=1e-9)                  # all of it held in the channel
    assert res.routed_cum[-1, 1] > 0 and abs(res.ledger.residual()) <= 1e-12


def test_full_drywell_releases_under_its_own_loss():
    net = _dw_pair()
    Vmax = net.V_max()
    res = NetworkSolver(net).run(np.array([0.0, Vmax[1]]), t_end=0.01, dt=0.0005, inflow=lambda t: np.zeros(2),
                                 exchange=lambda t, h: np.array([0.0, 1.0]))
    assert res.V[-1, 1] == pytest.approx(Vmax[1] - 0.01, rel=1e-9) and res.V[-1, 0] == 0.0
    assert np.all(res.overflow_cum[-1] == 0.0) and abs(res.ledger.residual()) <= 1e-12


def test_both_full_overflow_from_the_channel_only():
    net = _dw_pair()
    Vmax = net.V_max()
    res = NetworkSolver(net).run(Vmax.copy(), t_end=0.01, dt=0.0005, inflow=lambda t: np.array([2.0, 0.0]))
    assert res.overflow_cum[-1, 0] == pytest.approx(2.0 * 0.01, rel=1e-9) and res.overflow_cum[-1, 1] == 0.0
    assert abs(res.ledger.residual()) <= 1e-12


# ---- B6 (b): the cylindrical stack ----------------------------------------------------------------------------------
def test_cylindrical_stack_single_column_reproduces_radial():
    from pids_network.exchange.planar_stack import PlanarStack, HEAD, SEEPAGE, NOFLOW, FLUX
    from pids_network.exchange.radial import RadialRichards
    w = _ladder()
    from pids_network.sidecar import parflow_host as ph
    soil = ph.vg_of(w.box("pad", "loam", 0.25))
    r_eq = np.sqrt(0.05 / np.pi)
    ref = RadialRichards(soil, r_eq, 0.5, n=96, geometry="cylindrical")
    ref.set_initial(-0.4)
    st = PlanarStack(soil, r_eq, 0.5, m=1, n=96, geometry="cylindrical")
    st.set_initial(-0.4)
    A = ref.A_wall
    for k, (wall, far) in enumerate([(("head", 0.05), ("dirichlet", -0.4)), (("head", 0.3), ("dirichlet", -0.35)),
                                      (("seepage", -1 / 14.5), ("dirichlet", -0.02)), (("noflow", None), ("noflow", None)),
                                      (("flux", 0.004 * A), ("dirichlet", -0.3))]):
        ref.advance_to(ref.t + 0.0035, wall=wall, far=far)
        kd = {"head": HEAD, "seepage": SEEPAGE, "noflow": NOFLOW, "flux": FLUX}[wall[0]]
        v = np.nan if wall[1] is None else (wall[1] / A if wall[0] == "flux" else wall[1])   # the stack's flux is per unit wall area
        st.advance([0], 0.0035, [kd], [v], [far[1] if far[0] == "dirichlet" else np.nan])
        rel = float(np.abs(st.psi[0] - ref.psi).max() / np.abs(ref.psi).max())
        assert rel <= 1e-12, (k, rel)
        assert st.I_wall[0] == pytest.approx(ref.I_wall, rel=1e-12, abs=1e-18) and st.I_far[0] == pytest.approx(ref.I_far, rel=1e-12, abs=1e-18)
    assert st.ledger_closure([0])[0] == pytest.approx(ref.ledger_closure, rel=1e-6, abs=1e-14)
    assert st.storage_cols([0])[0] == pytest.approx(ref.storage, rel=1e-12)


def test_planar_stack_default_is_unchanged():
    from pids_network.exchange.planar_stack import PlanarStack
    st = PlanarStack(_loam_soil(), 0.125, 0.5, m=2, n=16)
    assert st.geometry == "planar" and np.all(st.A_f == 1.0) and st.A_wall == 1.0 and np.allclose(st.V, np.diff(st.r_f))


def _loam_soil():
    w = _ladder()
    from pids_network.sidecar import parflow_host as ph
    return ph.vg_of(w.box("pad", "loam", 0.25))


def test_n_prime_references_differ_only_in_the_tolerance():
    w2 = _w2()
    import run_reference_set as rrs
    for k in ("amp864", "base"):
        e, e2 = rrs.env_from_tag(w2.N_REF[k]), rrs.env_from_tag(w2.N_REF2[k])
        assert e2.pop("PF_TOL") == "1e-7" and e2 == e
    assert w2.n_dense_name(w2.N_REF2["amp864"]) == "loam_feat_w0.3_sb3_pad_ps0.1_sd0.08_tol1e-7_fm10_g48x24x16"
    assert w2.N_TARGET_JSON == "W4b2_Nref2"


# ---- B6 (c): the coupler's drywell slices ---------------------------------------------------------------------------
DW_RING = [(19, 4), (19, 8), (18, 5), (18, 7), (17, 5), (17, 6), (17, 7)]
DW_KERNEL, DW_W = [(19, 5), (19, 7), (18, 6)], [0.2, 0.2, 0.25]


def _rc_cfg(soil="loam"):
    from pids_network.sidecar import parflow_host as ph
    return ph.HostConfig(soil=soil, nx=12, ny=20, nz=48, L=3.0, W=4.0, H=3.0, thick=[0.0625] * 48, tfg=False, sx=0.0, sy=0.0,
                         sump_cells=tuple((j, 6) for j in range(19)), band_depth=(0.0625, 0.3125))


def _dw_layers(cfg):
    d = cfg.centre_depth_k()
    return np.flatnonzero((d >= 0.3125 - 1e-12) & (d <= 3.0 + 1e-12))


def _dw_coupler(wt_depth, soil="loam", n=48, host=None, **kw):
    from pids_network.sidecar import parflow_host as ph
    cfg = _rc_cfg(soil)
    host = HydrostaticHost(cfg, wt_depth) if host is None else host
    net = _dw_pair()
    spec = {1: dict(layers=_dw_layers(cfg), kernel=DW_KERNEL, weights=DW_W, ring=DW_RING, f_wall=0.65 / (2 * np.pi * np.sqrt(0.05 / np.pi)),
                    sink=0, r_out=0.5)}
    c = Coupler(host, net, seg_sump_cells={}, seg_kernel_cells={0: [(19, 5), (19, 6), (19, 7)], 1: DW_KERNEL}, z_rim={0: 3.0},
                submodel=dict(soil=ph.vg_of(cfg), n=n, r_out=0.5), far_field=dict(cells={0: [(19, 4), (19, 8)], 1: DW_RING}, weights="thickness"),
                entry_gate=True, mapping="layers", return_to={0: (19, 9), 1: (19, 9)}, drywells=spec, **kw)
    return c, net, cfg, host


def test_drywell_slices_are_the_registered_stack():
    c, net, cfg, host = _dw_coupler(1.5)
    dw = c.drywells[1]
    assert dw["k"].size == 43 and np.allclose(dw["t"], 0.0625)
    assert dw["stack"].geometry == "cylindrical" and dw["stack"].r_w == pytest.approx(np.sqrt(0.05 / np.pi)) and dw["stack"].r_out == 0.5
    assert dw["f_wall"] == pytest.approx(0.820018, abs=1e-6)
    assert np.allclose(c._far_psi(1), (cfg.centre_depth_k()[dw["k"]] - 1.5))                 # the ring's own layers
    assert np.allclose(dw["stack"].psi[:, 0], cfg.centre_depth_k()[dw["k"]] - 1.5)          # each slice starts at its far reading
    with pytest.raises(ValueError):                                                          # a drywell needs its spec
        Coupler(host, net, seg_sump_cells={}, seg_kernel_cells={0: [(19, 5)], 1: DW_KERNEL}, z_rim={0: 3.0},
                submodel=dict(soil=c.subs[0].soil, n=16, r_out=0.5), mapping="layers", return_to={0: (19, 9), 1: (19, 9)})


@pytest.mark.parametrize("level", [1.5, 0.6, 2.4])
def test_drywell_hydrostatic_zero_exchange(level):
    c, net, cfg, host = _dw_coupler(3.0 - level)                       # the table at the drywell's level
    V = np.array([0.0, net.segments[1].V_of_h(level)])
    for _ in range(5):
        E, Ew, Ed, F, *_ = c._advance_submodels(0.003472, V, c.contacts(V))
    assert abs(E[1]) <= 1e-12 and abs(F[1]) <= 1e-12, (E[1], F[1])


def test_drywell_wall_conditions_follow_the_level():
    from pids_network.exchange.planar_stack import HEAD, SEEPAGE
    c, net, cfg, host = _dw_coupler(3.0)
    z = cfg.centre_height_k()[c.drywells[1]["k"]]
    for level in (0.3, 1.2, 2.5):
        V = np.array([0.0, net.segments[1].V_of_h(level)])
        info = c.contacts(V)[1][4]
        wet = (level - z) >= c.h_ae_f
        assert np.array_equal(info["wet"], wet) and np.all(info["kind"][wet] == HEAD) and np.all(info["kind"][~wet] == SEEPAGE)
        assert np.allclose(info["val"][wet], (level - z)[wet]) and np.allclose(info["val"][~wet], c.h_ae_f)
    info0 = c.contacts(np.zeros(2))[1][4]                              # empty: every slice a seepage face
    assert not info0["wet"].any()


def test_full_drywell_head_is_the_channel_level():
    c, net, cfg, host = _dw_coupler(3.0)
    ch, dw = net.segments
    V = np.array([ch.V_of_h(ch.z_bed + 0.2), dw.V_max])
    info = c.contacts(V)[1][4]
    z = cfg.centre_height_k()[c.drywells[1]["k"]]
    assert np.allclose(info["val"][info["wet"]], (ch.z_bed + 0.2 - z)[info["wet"]])            # §7 deviation 2
    assert info["wet"].all()


def test_drywell_exchange_closure_and_placement():
    import test_w4b1g as tg
    cfg = _rc_cfg()
    host = tg._RecordingHost(cfg, 3.0)                                 # a dry host: the half-full drywell exfiltrates
    c, net, cfg, host = _dw_coupler(3.0, host=host)
    V = np.array([0.0, net.segments[1].V_max * 0.5])
    cts = c.contacts(V)
    E, Ew, Ed, F, *_ = c._advance_submodels(0.003472, V, cts)
    assert E[1] > 0 and Ew[1] > 0 and Ed[1] <= 0
    assert c.drywells[1]["stack"].ledger_closure().max() <= 1e-8
    c._host_step(0.003472, 0.0, V, np.zeros(2), E, Ew, Ed, cts, {}, [])
    src = host.src
    ks = c.drywells[1]["k"]
    dwsrc = sum(src[ks, j, i].sum() for (j, i) in DW_KERNEL)
    assert dwsrc == pytest.approx(E[1], rel=1e-12)
    for (j, i), wgt in zip(DW_KERNEL, DW_W):
        assert src[ks, j, i].sum() == pytest.approx(E[1] * wgt / 0.65, rel=1e-12)
    others = src.copy()
    for (j, i) in DW_KERNEL:
        others[ks, j, i] = 0.0
    assert others[:, :, :].sum() == pytest.approx(E[0], abs=1e-15)    # the channel's (empty: zero) is the rest


def test_drywell_availability_correction():
    c, net, cfg, host = _dw_coupler(3.0, exchange_correction=True)
    V = np.array([0.0, 1e-7])                                          # nearly empty, in a dry host
    cts = c.contacts(V)
    E, Ew, Ed, F, states, wets = c._advance_submodels(0.003472, V, cts)
    res = c.solver.run(V, t_end=0.003472, dt=0.003472 / 20, inflow=lambda t: np.zeros(2), exchange=lambda t, h: E)
    E2, Ew2, Ed2, F2, gap, gap_after, accepted, proposed = c._correct(0.003472, V, cts, E, Ew, Ed, F, states, res)
    assert gap > 0 and gap_after <= 1e-9 * max(abs(E[1]), 1e-12)
    assert E2[1] == pytest.approx(accepted[1], rel=1e-9, abs=1e-15)


def test_drywell_coupled_run_books():
    c, net, cfg, host = _dw_coupler(3.0)
    V0 = np.array([0.0, net.segments[1].V_max * 0.5])
    res = c.run(t_end=4 * 0.003472, rain=lambda t: 0.0, V0=V0)
    led = res.ledger
    assert led["exchange"] > 0 and -led["dS_network"] == pytest.approx(led["exchange"], rel=1e-9)
    assert res.V_seg[-1, 1] < V0[1] and res.submodel_closure <= 1e-8


# ---- B7: the RC host (the depth-limited seal), the RC chain, the R meter ---------------------------------------------
def test_mask_seal_reproduces_the_recorded_fields_on_the_pad():
    """The mask path with the seal to the bottom (seal_depth = H) gives M23 + M26's recorded fields on the pad exactly."""
    w = _ladder()
    from dataclasses import replace
    import w4b1h as h
    cfg = h.m26_cfg("pad")
    cfg_mask = replace(cfg, seal_depth=cfg.H)
    for f in ("fbx_field", "fby_field", "fbz_field"):
        assert np.array_equal(getattr(cfg, f)(), getattr(cfg_mask, f)()), f
    assert replace(cfg, seal_depth=None).fbx_field() is not None and cfg.seal_depth is None


def test_rc_boxes():
    w = _ladder()
    rc, fo = w.box("rc", "clay", 0.25, sumps=True), w.box("rc_fo", "clay", 0.25, sumps=True)
    for c in (rc, fo):
        assert (c.nx, c.ny, c.nz, c.H, c.L, c.W) == (12, 20, 48, 3.0, 3.0, 4.0) and np.allclose(c.thick, 0.0625)
        assert list(c.centre_depth_k()[c.band_layers()]) == pytest.approx([0.28125, 0.21875, 0.15625, 0.09375])
        assert c.sump_cells == tuple((j, w.SUMP_COL) for j in range(19))
    assert not rc.tfg and rc.y_upper == "flux0" and rc.toe_drop == 0.0
    assert fo.tfg and fo.y_upper == "seepage" and fo.toe_drop == 0.35


def test_rc_depth_limited_seal_fields():
    w = _ladder()
    from dataclasses import replace
    cfg = replace(w.box("rc", "loam", 0.25, sumps=True), seal_footprint=True, seal_depth=w.RC_D, seal_extra=((19, w.SUMP_COL),))
    m, nz, i = cfg.liner_mult, cfg.nz, w.SUMP_COL
    mask = cfg.sealed_mask()
    assert mask[nz - 5:nz - 1, 3, i].all() and not mask[:nz - 5, 3, i].any() and not mask[nz - 1, 3, i]   # the channel's 4 layers
    assert mask[:nz - 1, 19, i].all() and not mask[nz - 1, 19, i]                                          # the drywell column
    assert mask.sum() == 19 * 4 + 47
    fx, fy, fz = cfg.fbx_field(), cfg.fby_field(), cfg.fbz_field()
    assert fz[nz - 2, 3, i] == m and fz[nz - 6, 3, i] == m and fz[nz - 7, 3, i] == 1.0 and fz[nz - 3, 3, i] == 1.0   # top and bottom of the block
    assert fx[nz - 3, 3, i - 1] == m and fx[nz - 3, 3, i] == m and fx[10, 3, i - 1] == 1.0                            # sides in the block only
    assert fx[10, 19, i - 1] == m and fx[10, 19, i] == m                                                              # the drywell's x faces
    assert fy[10, 18, i] == m and fy[nz - 3, 18, i] == 1.0                     # 18 | 19 open in the channel's layers, sealed below
    assert fz[nz - 2, 19, i] == m and np.all(fz[:nz - 2, 19, i] == 1.0)       # the drywell column: only its top face to the top cell
    with pytest.raises(ValueError):
        replace(w.box("rc", "loam", 0.25, sumps=True), seal_depth=w.RC_D)                                 # needs the seal


def test_rc_chain_and_drywell_spec():
    w = _ladder()
    cfg = w.box("rc", "loam", 0.25, sumps=True)
    net, ss, sk, zr, sp, ff, info, rt = w.chain(cfg, "rc", 0.10, dw_nf=0.384999)
    assert net.n == 21 and [s.kind for s in net.segments].count("drywell") == 1
    ch, dw = net.segments[19], net.segments[20]
    assert all(s.z_bed == pytest.approx(3.0 - 0.3125) and s.D == 0.3125 for s in net.segments[:20])
    assert float(net.V_max()[:20].sum()) == pytest.approx(0.10, rel=1e-12)
    assert dw.V_max == pytest.approx(0.384999 * 0.05 * 2.6875) and dw.z_bed == 0.0 and dw.D == 2.6875
    ln = net.links[-1]
    assert (ln.i, ln.j, ln.L, ln.area, ln.area_rule) == (19, 20, 1.5, pytest.approx(0.05), "cap")
    assert net.overflow_to == {20: 19} and net.n_outlets == 0
    assert ss[19] == [] and ss[0] == [(0, w.SUMP_COL)] and all(rt[k] == w.EXIT for k in range(21))
    spec = info["drywells"][20]
    assert len(spec["layers"]) == 43 and spec["sink"] == 19 and spec["f_wall"] == pytest.approx(0.820018, abs=1e-6)
    assert cfg.centre_depth_k()[spec["layers"]].min() == pytest.approx(0.34375) and cfg.centre_depth_k()[spec["layers"]].max() == pytest.approx(2.96875)
    fo = w.box("rc_fo", "loam", 0.25, sumps=True)
    netf, ssf, *_r, infof, _rt = w.chain(fo, "rc_fo", 0.09, profile="discrete")
    assert netf.n == 19 and all(s.D == 0.3125 for s in netf.segments) and isinstance(netf.outlets[0][1], FreeOutfall)


def test_r_meter_excludes_the_fill_cells():
    w2 = _w2()
    w = _ladder()
    from dataclasses import replace
    from pids_network.sidecar import parflow_host as ph
    cfg = w2.v4_cfg("loam", "rc")
    p0 = ph.initial_pressure_field(cfg, ("const", -3.3))
    s0 = ph.saturation_of_pressure(cfg, p0)
    p1 = p0.copy(); p1[-3, 5, w.SUMP_COL] = -0.1; p1[-1, 5, w.SUMP_COL] = 0.0; p1[10, 5, 3] = -0.2   # fill cells and one soil cell
    s1 = ph.saturation_of_pressure(cfg, p1)
    mask = w2.v4_soil_mask(cfg, "rc")
    assert not mask[-3, 5, w.SUMP_COL] and not mask[-1, 5, w.SUMP_COL] and not mask[-1, 19, w.SUMP_COL] and not mask[5, 19, w.SUMP_COL]
    assert mask[10, 5, 3] and mask[-1, 5, 5] and mask[10, 5, w.SUMP_COL]                 # soil under the channel counts
    R = w2.recharge(cfg, p0, s0, p1, s1, mask)
    phi, vol = ph.vg_of(cfg).theta_s, cfg.dx * cfg.dy * 0.0625
    term = lambda p, s: (s * phi + ph.SS * s * p) * vol
    assert R == pytest.approx(term(p1[10, 5, 3], s1[10, 5, 3]) - term(p0[10, 5, 3], s0[10, 5, 3]), rel=1e-12)
    mf = w2.v4_soil_mask(w2.v4_cfg("loam", "rc_fo"), "rc_fo")
    assert not mf[-1, 18, w.SUMP_COL] and mf[-1, 19, w.SUMP_COL] and mf[5, 19, w.SUMP_COL]  # the FO toe row is soil


def test_v4_constants():
    w2 = _w2()
    for psi, nf, sch, sfo, sdw in ((-150.0, 0.384999, 0.120312, 0.114297, 0.051734), (-3.3, 0.384420, 0.120131, 0.114125, 0.051656)):
        c = w2.v4_capacities(psi)
        assert c["n_f"] == pytest.approx(nf, abs=1e-6) and c["S_ch"] == pytest.approx(sch, abs=1e-6)
        assert c["S_fo"] == pytest.approx(sfo, abs=1e-6) and c["S_dw"] == pytest.approx(sdw, abs=1e-6)
    C = {(soil, psi): w2.v4_c_top(soil, psi, "rc") for soil in ("clay", "loam") for psi in (-150.0, -3.3)}
    assert C[("clay", -150.0)] == pytest.approx(16.742e-3, abs=1e-6) and C[("clay", -3.3)] == pytest.approx(7.816e-3, abs=1e-6)
    assert C[("loam", -150.0)] == pytest.approx(21.353e-3, abs=1e-6) and C[("loam", -3.3)] == pytest.approx(16.539e-3, abs=1e-6)
    assert w2.v4_c_top("clay", -150.0, "rc_fo") == pytest.approx(15.905e-3, abs=1e-6)
    assert w2.v4_c_top("loam", -3.3, "rc_fo") == pytest.approx(15.712e-3, abs=1e-6)


def test_drywell_kernel_is_checked_against_the_3d_seal():
    """(18, 6) is a sump column, sealed in the channel's 4 layers only: open soil at the drywell's depths, a valid kernel
    cell; a kernel cell sealed AT a slice layer is refused (the first V4 launch stopped on the column-level check)."""
    w = _ladder()
    from dataclasses import replace
    from pids_network.sidecar import parflow_host as ph
    w2 = _w2()
    cfg = w2.v4_cfg("loam", "rc")
    host = HydrostaticHost(cfg, 3.0)
    S_eff = w2.v4_capacities(-3.3)["S_ch"] - w2.v4_c_top("loam", -3.3, "rc")
    c, net, info, rain, dd = w.coupler_for(cfg, "rc", S_eff, host, mapping="layers", chain_kw=dict(dw_nf=0.38442))
    assert 20 in c.drywells and (18, w.SUMP_COL) in c.drywells[20]["kernel"]
    spec = dict(info["drywells"][20]); spec["kernel"] = [(19, w.SUMP_COL)] + list(spec["kernel"][1:])
    bad = {20: spec}
    net2, ss, sk, zr, sp, ff, info2, rt = w.chain(cfg, "rc", S_eff, dw_nf=0.38442)
    with pytest.raises(ValueError):
        Coupler(host, net2, ss, sk, zr, submodel=dict(soil=ph.vg_of(cfg), n=16, r_out=0.5), far_field=ff, mapping="layers",
                return_to=rt, footprint_sealed=True, drywells=bad)


# ---- the summary ----------------------------------------------------------------------------------------------------
def _gr(ok=True):
    return dict(G_run=dict(passes=ok, values={}), G_gap=True)


def test_summary_logic():
    w2 = _w2()
    J = {}
    for lv in ("L1", "L2"):
        J[f"W4b2_V8_open_{lv}"] = dict(readings=dict(ratio=1.27, s_eq_0p5=0.956), criteria=dict(ratio=True, s_eq=False), **_gr())
        J[f"W4b2_V8_amp_{lv}"] = dict(readings=dict(gain_formula=0.056), criteria=dict(gain=False), **_gr())
    v8 = w2.v8_summary(J.get)
    assert not v8["passes"] and v8["criteria_both_levels"] == dict(ratio=True, s_eq=False, gain=False)
    J["W4b2_Nref"], J["W4b2_Nref2"] = dict(reading="no target"), dict(reading="target")
    for lv, ok in (("L1", True), ("L2", False), ("L4", False)):
        J[f"W4b2_N_{lv}"] = dict(readings=dict(inside_band=True, arrest=0.061, d_arrest=-0.012), prediction=dict(held=True), **_gr(ok))
    assert w2.n_summary(J.get)["reading"] == "construction failure at L2,L4"
    R = {("clay", "dry"): (2.7, 1.9), ("clay", "wet"): (2.2, 1.5), ("loam", "dry"): (3.4, 2.6), ("loam", "wet"): (3.38, 2.5)}
    for lv in ("L1", "L2"):
        for (soil, ic), (rc, rf) in R.items():
            J[f"W4b2_V4_rc_{soil}_{ic}_{lv}"] = dict(R=rc, coupled=dict(wall_s=50 * 60), **_gr())
            J[f"W4b2_V4_rc_fo_{soil}_{ic}_{lv}"] = dict(R=rf, **_gr())
    v4 = w2.v4_summary(J.get)
    assert v4["clay_single_level"] and v4["levels"]["clay"] == ["L1"] and v4["passes"]
    assert v4["criteria"]["loam_L2"]["order_ok"] and v4["criteria"]["clay_L1"]["coupled_gt_control"] == dict(dry=True, wet=True)
    J["W4b2_V4_rc_loam_wet_L2"] = dict(R=3.0, **_gr())                                   # loam dry vs wet 13 %: fails
    assert not w2.v4_summary(J.get)["passes"]


def test_v4_posthoc_books_standard():
    w2 = _w2()
    J = {}
    R = {("clay", "dry"): (2.8, 1.7), ("clay", "wet"): (2.3, 1.3), ("loam", "dry"): (3.4, 2.6), ("loam", "wet"): (3.34, 2.27)}
    for lv in ("L1", "L2"):
        for (soil, ic), (rc, rf) in R.items():
            vals = dict(host_resid_over_rain=-0.004, network_closure_m3=1e-12, schedule_identity=True, submodel_closure=3e17)
            J[f"W4b2_V4_rc_{soil}_{ic}_{lv}"] = dict(R=rc, coupled=dict(wall_s=3657.0), G_run=dict(passes=False, values=vals), G_gap=True)
            J[f"W4b2_V4_rc_fo_{soil}_{ic}_{lv}"] = dict(R=rf, G_run=dict(passes=False, values=vals), G_gap=True)
    assert not w2.v4_summary(J.get)["passes"]                               # registered: not readable
    ph_ = w2.v4_posthoc(J.get)
    assert ph_["passes"] and ph_["criteria"]["clay_L1"]["readable"] and "POST HOC" in ph_["label"]
    J["W4b2_V4_rc_loam_wet_L2"]["G_run"]["values"] = dict(J["W4b2_V4_rc_loam_wet_L2"]["G_run"]["values"], host_resid_over_rain=-0.012)
    assert not w2.v4_posthoc(J.get)["criteria"]["loam_L2"]["readable"]


# ---- the Codex review (2026-10-06): its numbers from the archives --------------------------------------------------
def test_review_gap_budget():
    w2 = _w2()
    t = np.array([0.0, 0.2, 0.3, 0.4, 0.5, 0.6])
    V = np.array([[0.0, 0.0], [0.05, 0.05], [0.08, 0.06], [0.07, 0.05], [0.06, 0.045], [0.06, 0.04]])
    inflow = np.array([0.0, 0.1, 0.05, 0.004, 0.003, 0.0])                        # per chunk (index = the chunk's end)
    ex = np.array([0.0, 0.1, 0.1, 0.02, -0.01, 0.0])                              # rates [m^3/d]
    ret = np.array([[0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.1, 0.05], [0.0, 0.05], [0.0, 0.0]])
    out_v = np.array([0.0, 0.0, 0.0, 0.002, 0.001, 0.0])                         # outlet volumes per chunk
    dV = V[4].sum() - V[2].sum()
    b = w2.gap_budget(t, V, inflow, ex, out_v, ret, 0.3, 0.5)
    assert b["dV"] == pytest.approx(dV) and b["inflow"] == pytest.approx(0.007)
    assert b["exchange"] == pytest.approx(0.02 * 0.1 - 0.01 * 0.1) and b["return"] == pytest.approx(0.015 + 0.005)
    assert b["outlet"] == pytest.approx(out_v[3] + out_v[4])
    assert b["closure"] == pytest.approx(b["inflow"] - b["dV"] - b["exchange"] - b["outlet"] - b["return"])
    with pytest.raises(ValueError):
        w2.gap_budget(t, V, inflow, ex, out_v, ret, 0.31, 0.5)


def test_review_v4_increments():
    w2 = _w2()
    J = {"W4b2_V4_rc_clay_dry_L1": dict(R=2.8369, ledger=dict(resid=-0.00687), G_run=dict(values=dict(submodel_closure=2e17))),
         "W4b2_V4_rc_fo_clay_dry_L1": dict(R=1.7223, ledger=dict(resid=-0.01273), G_run=dict(values=dict(submodel_closure=4.3e-5)))}
    r = w2.v4_increments(J.get)
    e = r["clay_dry_L1"]
    assert e["represented"] == pytest.approx(2.8369 - 1.7223) and e["reference"] == pytest.approx(2.7702 - 1.8730)
    assert e["overestimate"] == pytest.approx((2.8369 - 1.7223) / (2.7702 - 1.8730) - 1.0)
    assert e["fo_deficit"] == pytest.approx(1.8730 - 1.7223) and e["fo_resid_abs"] == pytest.approx(0.01273)
    assert e["fo_closure_clause_fails"] and "clay_wet_L1" not in r                # a pair is reported only when both exist


def test_review_m26_head_per_litre():
    w2 = _w2()
    import w4b1h as h
    S_drain = 0.21
    S_eff, _C = h.m26_drain("pad", h.m26_cfg("pad"), S_drain)
    w = _ladder()
    n = w.chain(h.m26_cfg("pad"), "pad", S_eff, profile="discrete")[0].n
    a = w2.m26_head_per_litre(np.full(n, 1e-3), S_eff, S_drain)
    b = w2.m26_head_per_litre(np.full(n, 2e-3), S_eff, S_drain)
    assert a > 0 and a == pytest.approx(b, rel=1e-9)                              # linear below the rims: mm per litre
