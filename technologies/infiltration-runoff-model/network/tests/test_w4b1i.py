"""W4b-1i (prereg 2026-10-04 §4): the early-storm deficit by region -- the footprint FP and the rest OUT, one owner per
face; the network's books cumulated; the readings' rules. Synthetic fields; no ParFlow."""
import numpy as np
import pytest

from test_w4b_extensions import _ladder                              # noqa: E402


def _i():
    _ladder()
    import w4b1i as i
    return i


def _vel(rng, nz=4, ny=6, nx=5):
    return rng.normal(size=(nz, ny, nx + 1)), rng.normal(size=(nz, ny + 1, nx)), rng.normal(size=(nz + 1, ny, nx))


# ---- the regions and their faces -----------------------------------------------------------------------------------
def test_region_masks_partition_the_domain():
    i = _i()
    m = i.region_masks((4, 6, 5), (0, 3, 2, 2))
    assert set(m) == {"FP", "OUT"}
    assert np.all(m["FP"] ^ m["OUT"])
    assert m["FP"].sum() == 4 * 4 * 1 and m["FP"][:, :4, 2].all()


def test_region_faces_own_every_face_once():
    i = _i()
    import w4b1f_loam as fl
    rng = np.random.default_rng(11)
    velx, vely, velz = _vel(rng)
    nz, ny, nx = 4, 6, 5
    dzs = np.linspace(0.8, 1.2, nz)
    box = (0, 3, 2, 2)                                                     # touches the domain at row 0 (end_lo)
    r = i.region_faces(velx, vely, velz, box, 0.3, 0.2, 0.1, dzs)
    fr = fl.face_rates(velx, vely, velz, box, 0.3, 0.2, 0.1, dzs)
    walls = sum(fr[p].sum() for p in fl.WALLS)
    assert r["L_FP"] == pytest.approx(walls - fr["end_lo"].sum(), abs=1e-12)      # the domain-boundary face is not interior
    assert r["L_FP"] == pytest.approx(float(np.sum(r["L_FP_layers"])), abs=1e-12)
    assert r["L_FP"] == pytest.approx(float(np.sum(r["L_FP_side_layers"]) + np.sum(r["L_FP_end_layers"])), abs=1e-12)
    dom = fl.face_rates(velx, vely, velz, (0, ny - 1, 0, nx - 1), 0.3, 0.2, 0.1, dzs)
    outer = sum(dom[p].sum() for p in fl.WALLS) + dom["bottom"].sum()
    assert r["B_FP"] + r["B_OUT"] == pytest.approx(outer, abs=1e-12)
    assert r["B_FP"] == pytest.approx(fr["end_lo"].sum() + fr["bottom"].sum(), abs=1e-12)
    assert r["surf_FP"] == pytest.approx(fr["top_in"].sum(), abs=1e-12) and r["surf_dom"] == pytest.approx(dom["top_in"].sum(), abs=1e-12)
    assert r["cut_FP"] == pytest.approx(float((-velz[nz - 1, 0:4, 2] * 0.3 * 0.2).sum()), abs=1e-12)
    # an interior box: no domain face; the faces between two OUT cells are nobody's lateral
    r2 = i.region_faces(velx, vely, velz, (1, 3, 1, 2), 0.3, 0.2, 0.1, dzs)
    fr2 = fl.face_rates(velx, vely, velz, (1, 3, 1, 2), 0.3, 0.2, 0.1, dzs)
    assert r2["L_FP"] == pytest.approx(sum(fr2[p].sum() for p in fl.WALLS), abs=1e-12)
    assert r2["B_FP"] == pytest.approx(fr2["bottom"].sum(), abs=1e-12)


def test_region_intake_identity_and_the_lateral_cancels():
    i = _i()
    rng = np.random.default_rng(5)
    n = 6
    ser = {k: rng.normal(size=n) for k in ("S_FP", "pond_FP", "S_OUT", "pond_OUT", "L_cum", "B_FP_cum", "B_OUT_cum")}
    net = {k: rng.normal(size=n) for k in ("V", "pending", "exchange", "outlet", "src_OUT")}
    I = i.region_intake(ser, net)
    d = lambda k: ser[k] - ser[k][0]
    assert np.allclose(I["I_FP"], d("S_FP") + d("pond_FP") + (net["V"] - net["V"][0]) + (net["pending"] - net["pending"][0])
                       + ser["L_cum"] + ser["B_FP_cum"] + net["exchange"] + net["outlet"], atol=1e-14)
    assert np.allclose(I["I_OUT"], d("S_OUT") + d("pond_OUT") - ser["L_cum"] + ser["B_OUT_cum"] - net["src_OUT"], atol=1e-14)
    tot = I["I_FP"] + I["I_OUT"]                                           # the interior faces cancel in the sum
    assert np.allclose(tot, d("S_FP") + d("pond_FP") + d("S_OUT") + d("pond_OUT") + (net["V"] - net["V"][0])
                       + (net["pending"] - net["pending"][0]) + ser["B_FP_cum"] + ser["B_OUT_cum"] + net["exchange"] + net["outlet"]
                       - net["src_OUT"], atol=1e-14)
    I0 = i.region_intake(ser, None)                                        # no network: X = 0
    assert np.allclose(I0["I_FP"], d("S_FP") + d("pond_FP") + ser["L_cum"] + ser["B_FP_cum"], atol=1e-14)
    assert np.allclose(I0["supply_OUT"], ser["L_cum"], atol=1e-14)
    assert np.allclose(I["supply_OUT"], ser["L_cum"] + net["src_OUT"], atol=1e-14)


def test_trapezoid_with_the_initial_rule():
    i = _i()
    t = np.array([0.0, 0.1, 0.3])
    rates = [None, 2.0, 4.0]                                               # frame 0 printed no velocity: it takes frame 1's
    c = i.cumulate(t, rates)
    assert c.tolist() == pytest.approx([0.0, 0.2, 0.2 + 0.6])
    assert i.cumulate(t, [None, None, 1.0]).tolist() == pytest.approx([0.0, 0.1, 0.3])   # the rule carries back, as cv_meter's
    with pytest.raises(ValueError):                                        # no later frame to take it from
        i.cumulate(t, [1.0, 2.0, None])
    a = i.cumulate(t, [None, np.array([1.0, 2.0]), np.array([3.0, 0.0])])  # per-layer arrays
    assert a.shape == (3, 2) and a[-1].tolist() == pytest.approx([0.1 + 0.4, 0.2 + 0.2])


def test_interp_is_exact_at_the_nodes():
    i = _i()
    t = np.array([0.0, 0.1, 0.25])
    y = np.array([1.0, 3.0, 0.0])
    assert i.interp_at(t, y, 0.1) == 3.0 and i.interp_at(t, y, 0.25) == 0.0
    assert i.interp_at(t, y, 0.05) == pytest.approx(2.0)


# ---- the network's books cumulated ------------------------------------------------------------------------------------
def _books_z(rng, n=7, nseg=3, t_end=0.9):
    times = np.linspace(0.0, t_end, n + 1)
    z = dict(times=times, network_inflow=np.concatenate([[0.0], rng.uniform(0, 1, n)]), V_seg=rng.uniform(0, 1, (n + 1, nseg)),
             exchange_wet=rng.normal(size=n + 1), exchange_dry=rng.normal(size=n + 1), return_seg=rng.uniform(0, 1, (n + 1, nseg)),
             outlet_vol=np.zeros(n + 1), spill=rng.uniform(0, 1, n + 1), fb_flag=np.zeros(n + 1, bool), fb_iters=np.ones(n + 1))
    z["exchange_rate"] = z["exchange_wet"] + z["exchange_dry"]
    z["network_inflow"][1] = 0.0                                           # chunk 0 delivers what was pending at t0 (none)
    return z, dict(pending=0.37, pending0=0.0)


def test_cum_books_reproduce_the_phase_books():
    i = _i()
    import w4b1e_timing as tm
    z, led = _books_z(np.random.default_rng(2))
    b = tm.books(z, led)
    c = i.cum_books(z, led)
    k = b["i_rain_off"]
    for key, bk in (("captured", "captured"), ("delivered", "delivered"), ("exchange", "exchange"), ("exchange_wet", "exchange_wet"),
                    ("return_", "return_"), ("spill", "spill"), ("outlet", "outlet")):
        assert c[key][k] == pytest.approx(b["storm"][bk], abs=1e-14)
        assert c[key][-1] == pytest.approx(b["storm"][bk] + b["recession"][bk], abs=1e-14)
    assert c["V"][k] - c["V"][0] == pytest.approx(b["storm"]["dS"], abs=1e-14)
    assert c["pending"][k] == pytest.approx(b["storm"]["pending_end"], abs=1e-14) and c["pending"][0] == 0.0
    # the lag: the pending after chunk k is the next chunk's delivery (the ledger's pending after the last), as fl._network_terms
    import w4b1f_loam as fl
    _V, pend = fl._network_terms(_Z(z, led))
    assert np.allclose(c["pending"], pend, atol=1e-15)
    assert np.allclose(c["captured"] - c["delivered"], c["pending"] - c["pending"][0], atol=1e-14)   # captured = delivered + d(pending)


class _Z(dict):
    """A dict that also answers fl._json's ledger lookup."""
    def __init__(self, z, led):
        super().__init__(z)
        import json
        self["coupler_ledger"] = np.array(json.dumps(led))
        self.files = list(self)


# ---- the readings' rules -----------------------------------------------------------------------------------------------
def test_where_reading():
    i = _i()
    assert i.where_reading(-2.0, -30.0)["verdict"] == "outside"
    assert i.where_reading(-30.0, -2.0)["verdict"] == "footprint"
    assert i.where_reading(-16.0, -16.0)["verdict"] == "shared"
    r = i.where_reading(+48.0, -80.0)                                      # offsetting: s_OUT = 2.5
    assert r["verdict"] == "outside" and r["s_OUT"] == pytest.approx(2.5) and r["s_FP"] == pytest.approx(-1.5)


def test_out_and_store_readings():
    i = _i()
    # dI_out = dS_out - dSup: the extra supply displaced the surface intake
    assert i.out_reading(-30.0, +5.0, +35.0)["verdict"] == "displacement"
    assert i.out_reading(-30.0, -28.0, +2.0)["verdict"] == "outside storage"
    assert i.out_reading(-30.0, -15.0, +15.0)["verdict"] == "mixed"
    assert i.store_reading(-30.0, -2.0)["verdict"] == "footprint storage"
    assert i.store_reading(-2.0, -30.0)["verdict"] == "outside storage"
    assert i.store_reading(-16.0, -16.0)["verdict"] == "shared"


# ---- review 2026-10-05 (validation/sanity/W4b-1i_critical_review__2026-10-05.md §6, §1, §3) -------------------------
def _side0(**kw):
    s = dict(I_FP=0.0, I_OUT=0.0, dS_FP=0.0, dS_OUT=0.0, supply_OUT=0.0, B_OUT_cum=0.0)
    s.update(kw)
    return s


def test_readings_all_zero_state_is_not_readable():
    i = _i()
    z = dict(f=_side0(), c=_side0())
    r = i._readings(z, dict(f=_side0(), c=_side0()), dict(all=dict(discrepancy=0.0)))      # no ZeroDivisionError
    assert {k: r[k]["verdict"] for k in ("where", "out", "store")} == dict.fromkeys(("where", "out", "store"), "not readable")
    assert r["G_close"]["passes"]                                          # 0 <= 0.1 * 0
    assert r["where"]["s_OUT"] is None and r["out"]["lateral_share"] is None and r["store"]["s_store"] is None
    assert i.where_reading(0.0, 0.0)["verdict"] == "not readable"
    assert i.out_reading(0.0, 1.0, 1.0)["verdict"] == "not readable"
    assert i.store_reading(1.0, -1.0)["verdict"] == "not readable"


def test_readings_floors_apply_before_the_rule():
    i = _i()
    L = i.L
    rep = dict(f=_side0(I_FP=+3 * L, I_OUT=-6 * L, dS_FP=-4 * L, dS_OUT=+1 * L, supply_OUT=+7 * L), c=_side0())
    r = i._readings(rep, dict(f=_side0(), c=_side0()), dict(all=dict(discrepancy=-3 * L)))
    assert r["where"]["verdict"] == "not readable" and r["where"]["s_OUT"] == pytest.approx(2.0)   # |D| < 10 L; ratio report-only
    assert r["out"]["verdict"] == "displacement"                            # |dI_OUT| = 6 L >= 5 L
    assert r["store"]["verdict"] == "not readable"                          # |dS| = 3 L < 10 L


def test_stop_gates_name_every_failure():
    i = _i()
    G = dict(G_parts=dict(res_amp864=True, rep_L1=False), G_books=dict(L1=True), G_src=dict(L1=dict(passes=False)),
             G_walls=dict(passes=True), G_ctl=dict(L1=True))
    assert i.stop_gates(G) == ["G_parts:rep_L1", "G_src:L1"]
    assert i.stop_gates(dict(G_walls=dict(passes=True), G_parts={}, G_books={}, G_src={}, G_ctl={})) == []


def test_evaluate_refuses_predictions_when_a_stop_gate_failed(tmp_path):
    i = _i()
    import json
    rd = dict(G_close=dict(passes=True), where=dict(verdict="outside"), out=dict(verdict="displacement"),
              store=dict(verdict="footprint storage"))
    E = dict(gates=dict(passes=False, G_parts=dict(rep_L4=False), G_books={}, G_src={}, G_walls=dict(passes=True), G_ctl={}),
             represented=dict(L4=dict(per_time={f"{i.T_STAR:g}": dict(readings=rd)})))
    (tmp_path / "W4b1i_E.json").write_text(json.dumps(E))
    r = i.evaluate(str(tmp_path), log=lambda m: None)
    assert r["predictions"] is None and r["invalid"] == ["G_parts:rep_L4"]


def test_paired_supply_split_sums_to_the_paired_supply():
    i = _i()
    bands = lambda t, a, b: dict(top=t, **{"6-14": a, "0-5": b})
    side = lambda top, a, b, src=None: dict(L_FP_side=bands(top, a, b), L_FP_end=bands(0.1 * top, 0.1 * a, 0.1 * b),
                                            supply_OUT=1.1 * (top + a + b) + (src or 0.0), **({} if src is None else dict(src_OUT_cum=src)))
    rf, rc = side(+0.3, 0.0, 0.0, src=63.0), side(-0.3, -0.7, -0.5)
    sf, sc = side(-51.0, 23.0, 27.0), side(-0.6, -0.9, -0.7)
    s = i.paired_supply_split(rf, rc, sf, sc)
    assert s["top"] + s["below_top"] == pytest.approx(s["supply"], abs=1e-12)
    assert s["supply"] == pytest.approx((rf["supply_OUT"] - rc["supply_OUT"]) - (sf["supply_OUT"] - sc["supply_OUT"]), abs=1e-12)
    assert s["top"] == pytest.approx(1.1 * ((0.3 + 0.3) - (-51.0 + 0.6)), abs=1e-12)


def test_neighbour_top_mask_rings_the_box_inside_the_domain():
    i = _i()
    m = i.neighbour_top_mask((3, 8, 9), (0, 4, 3, 5))                     # rows 0-4 (row 0 on the boundary), columns 3-5
    assert m[:2].sum() == 0
    assert m[2].sum() == 5 + 5 + 3                                         # columns 2 and 6 over rows 0-4, row 5 over columns 3-5
    assert m[2, 0:5, 2].all() and m[2, 0:5, 6].all() and m[2, 5, 3:6].all() and not m[2, 0:5, 3:6].any()


def test_top_layer_heads():
    i = _i()
    nz, ny, nx = 3, 4, 4
    zc = np.broadcast_to(np.array([0.1, 0.3, 0.5])[:, None, None], (nz, ny, nx)).copy()
    press = np.full((nz, ny, nx), -0.2)
    press[0, 0:2, 1:3] = 0.25                                              # the box's bottom layer saturated: head 0.35
    satur = np.full((nz, ny, nx), 0.4)
    press[2, 2, 1:3] = 0.001                                               # the ring's row-2 neighbours ponded slightly
    r = i.top_layer_heads(press, satur, zc, (0, 1, 1, 2))
    assert r["top_head"] == pytest.approx(0.5 - 0.2) and r["sat_head"] == pytest.approx(0.35)
    assert r["top_minus_sat_mm"] == pytest.approx((0.3 - 0.35) * 1e3)
    assert r["top_S_min"] == r["top_S_max"] == pytest.approx(0.4) and r["top_p_median"] == pytest.approx(-0.2)
    assert r["neighbour_n"] == 2 + 2 + 2 and r["neighbour_p_median"] == pytest.approx(-0.2)


def test_vessel_head_shift_vanishes_on_the_same_capacity():
    i = _i()
    import w4b1h as h
    w = h._w()
    cfg = h.m26_cfg("pad")
    n = len(w.chain(cfg, "pad", 0.21, profile="discrete")[0].segments)
    Vs = np.full(n, 0.1 / n)
    assert i.vessel_head_shift(cfg, 0.21, 0.21, Vs) == pytest.approx(0.0, abs=1e-15)
    assert i.vessel_head_shift(cfg, 0.2, 0.21, Vs) > 0.0                    # less capacity -> a higher level at the same V
