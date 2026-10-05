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
