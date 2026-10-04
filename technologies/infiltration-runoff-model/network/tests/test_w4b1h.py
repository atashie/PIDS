"""W4b-1h (prereg 2026-10-04 §4): M26 (the footprint completed -- the tail seal `seal_extra` and the open top cells'
capacity), I's control-volume face accounting and the contour's footprint parts, L's replay wall and reading. Mock hosts
and synthetic fields; no ParFlow."""
import numpy as np
import pytest

from test_w4b_extensions import _ladder                              # noqa: E402
from test_w4b1g import _RecordingHost, _box_frames                   # noqa: E402


def _h():
    _ladder()
    import w4b1h as h
    return h


# ---- (i) M26 (a): the tail seal's flow-barrier fields ---------------------------------------------------------------
def test_seal_extra_fields_on_the_right_faces():
    w = _ladder()
    from dataclasses import replace
    i = w.SUMP_COL
    cfg0 = replace(w.box("pad", "loam", 0.25, sumps=True), seal_footprint=True)
    assert cfg0.seal_extra == ()                                           # the default is M23 exactly
    cfg = replace(cfg0, seal_extra=((19, i), (20, i)))
    m, nz = cfg.liner_mult, cfg.nz
    fx0, fy0, fz0 = cfg0.fbx_field(), cfg0.fby_field(), cfg0.fbz_field()
    fx, fy, fz = cfg.fbx_field(), cfg.fby_field(), cfg.fbz_field()
    for j in (19, 20):
        assert np.all(fx[:nz - 1, j, i - 1] == m) and np.all(fx[:nz - 1, j, i] == m)      # both x-faces below the top cell
        assert fx[nz - 1, j, i - 1] == 1.0 and fx[nz - 1, j, i] == 1.0                    # the top cells stay open
        assert fz[nz - 2, j, i] == m                                                       # the face below the top cell
    assert np.all(fy[:nz - 1, 18, i] == 1.0)                               # 18 | 19: between sealed cells, open
    assert np.all(fy[:nz - 1, 20, i] == m) and fy[nz - 1, 20, i] == 1.0    # 20 | 21: the footprint's end, below the top
    assert np.count_nonzero(fx != fx0) == 2 * 2 * (nz - 1)
    assert np.count_nonzero(fy != fy0) == 2 * (nz - 1)
    assert np.count_nonzero(fz != fz0) == 2
    with pytest.raises(ValueError):                                        # needs the seal
        replace(w.box("pad", "loam", 0.25, sumps=True), seal_extra=((19, i),))
    with pytest.raises(ValueError):                                        # not a sump cell
        replace(cfg0, seal_extra=((3, i),))


# ---- (ii) M26 (a): the coupler places nothing in the tail ------------------------------------------------------------
@pytest.mark.parametrize("extra", [False, True])
def test_m26_places_nothing_in_the_sealed_tail(extra):
    w = _ladder()
    from dataclasses import replace
    from pids_network.sidecar import parflow_host as ph
    from pids_network.sidecar.coupler import Coupler
    i = w.SUMP_COL
    cfg = replace(w.box("pad", "loam", 0.25, sumps=True), sx=0.0, sy=0.0, pad=None, seal_footprint=True,
                  seal_extra=((19, i), (20, i)) if extra else ())
    host = _RecordingHost(cfg, 0.325)
    net, ss, sk, zr, sp, ff, info, rt = w.chain(cfg, "pad", 0.21)
    c = Coupler(host, net, ss, sk, zr, submodel=dict(soil=ph.vg_of(cfg), n=48, r_out=0.5), far_field=ff, entry_gate=True, mapping="layers",
                return_to=rt, footprint_sealed=True)
    assert all(cc not in c._place[net.segments[-1].sid] for cc in ((19, i), (20, i))) == extra
    V = net.V_max() * 0.5
    cts = c.contacts(V)
    E, Ew, Ed, F, *_ = c._advance_submodels(0.003472, V, cts)
    cells = sorted({cc for cs in ss.values() for cc in cs})
    c._host_step(0.003472, 0.0, V, np.zeros(net.n), E, Ew, Ed, cts, {cc: 0.0 for cc in cells}, cells)
    src = host.src
    assert src.sum() == pytest.approx(E.sum(), rel=1e-12, abs=1e-15)      # all of it placed
    assert np.all(src[:, :19, i] == 0.0)                                   # M23 as before
    tail = src[:, 19:21, i]
    assert np.all(tail == 0.0) if extra else np.any(tail != 0.0)


# ---- (iii) M26 (b): the open top cells' capacity ---------------------------------------------------------------------
def test_open_top_capacity_is_the_storage_to_saturation():
    h = _h()
    rng = np.random.default_rng(3)
    nz, ny, nx = 4, 5, 3
    p0 = -rng.uniform(0.1, 0.9, (nz, ny, nx))
    s0 = rng.uniform(0.4, 0.95, (nz, ny, nx))
    por = np.full((nz, ny, nx), 0.43)
    ss = np.full((nz, ny, nx), 1e-6)
    vol = rng.uniform(0.002, 0.004, (nz, ny, nx))
    cells = ((0, 1), (3, 2))
    want = sum(por[nz - 1, j, i] * vol[nz - 1, j, i] * (1.0 - s0[nz - 1, j, i]) - ss[nz - 1, j, i] * s0[nz - 1, j, i] * p0[nz - 1, j, i] * vol[nz - 1, j, i]
               for (j, i) in cells)
    assert h.open_top_capacity(p0, s0, por, ss, vol, cells) == pytest.approx(want, rel=1e-14)


def test_m26_capacity_from_the_construction():
    h = _h()
    w = _ladder()
    import w4b1f_loam as fl
    from pids_network.sidecar import parflow_host as ph
    cfg = h.m26_cfg("pad")
    assert cfg.seal_footprint and cfg.seal_extra == ((19, w.SUMP_COL), (20, w.SUMP_COL))
    C = h.m26_capacity(cfg, ("hydrostatic", w.Z_WT), h.top_cells("pad"))
    p0 = ph.initial_pressure_field(cfg, ("hydrostatic", w.Z_WT))
    s0 = ph.saturation_of_pressure(cfg, p0)
    vol = cfg.dx * cfg.dy * np.asarray(cfg.thick_k(), float)[:, None, None] * np.ones(p0.shape)
    assert C == pytest.approx(h.open_top_capacity(p0, s0, np.full(p0.shape, ph.vg_of(cfg).theta_s), np.full(p0.shape, ph.SS), vol,
                                                  h.top_cells("pad")), rel=1e-14)
    assert C == pytest.approx(9.6248e-3, abs=1e-6)                        # prereg F4: 21 cells x 0.4583 L
    cc = h.m26_cfg("contour")
    assert cc.seal_extra == () and cc.seal_footprint
    Cc = h.m26_capacity(cc, ("field", fl.rep_ic(cc)), h.top_cells("contour"))
    assert Cc == pytest.approx(4.4679e-3, abs=1e-6)                       # prereg F4: 10 cells x 0.4468 L (the pit's frame)
    # the chain built on S_drain - C_top: n_f and V_max as registered
    net = w.chain(cfg, "pad", 0.210 - C)[0]
    assert float(net.V_max().sum()) == pytest.approx(0.210 - C, abs=1e-12)
    assert net.segments[0].n_f == pytest.approx((0.210 - C) / (0.25 * 0.65 * 4.2), rel=1e-12)


# ---- (iv) I: the control-volume face accounting ----------------------------------------------------------------------
def test_cv_rates_split_the_box_and_the_cut_cancels():
    h = _h()
    import w4b1f_loam as fl
    rng = np.random.default_rng(7)
    nz, ny, nx = 5, 6, 7
    velx, vely, velz = rng.normal(size=(nz, ny, nx + 1)), rng.normal(size=(nz, ny + 1, nx)), rng.normal(size=(nz + 1, ny, nx))
    box, dzs = (1, 3, 2, 4), np.linspace(0.8, 1.2, nz)
    whole = fl.face_rates(velx, vely, velz, box, 0.3, 0.2, 0.1, dzs)
    top = h.cv_rates(velx, vely, velz, box, nz - 1, nz - 1, 0.3, 0.2, 0.1, dzs)
    low = h.cv_rates(velx, vely, velz, box, 0, nz - 2, 0.3, 0.2, 0.1, dzs)
    for part in fl.WALLS:
        assert np.allclose(np.concatenate([low[part], top[part]]), whole[part], rtol=0, atol=1e-15)
    assert np.allclose(top["top_in"], whole["top_in"], atol=1e-15) and np.allclose(low["bottom"], whole["bottom"], atol=1e-15)
    assert np.allclose(top["bottom"], low["top_in"], atol=1e-15)          # the cut: out of the top layer = into the rest
    assert np.allclose(top["bottom"], -velz[nz - 1, 1:4, 2:5] * 0.3 * 0.2, atol=1e-15)


def test_cv_meter_reproduces_the_phase_meter_and_closes():
    h = _h()
    import w4b1f_loam as fl
    frames, box, geom = _box_frames()
    nz = frames[0]["press"].shape[0]
    m = fl.phase_meter(frames, box, geom)
    whole = h.cv_meter(frames, box, 0, nz - 1, geom)
    top, low = h.cv_meter(frames, box, nz - 1, nz - 1, geom), h.cv_meter(frames, box, 0, nz - 2, geom)
    assert whole["walls"] == pytest.approx(m["W"], abs=1e-15)
    assert top["walls"] + low["walls"] == pytest.approx(m["W"], abs=1e-15)
    assert top["cut"] == pytest.approx(low["top_in"], abs=1e-15)
    for cv in (whole, top, low):                                          # closure = in - out - dS, by definition
        assert cv["closure"] == pytest.approx(cv["top_in"] - cv["bottom"] - cv["walls"] - cv["dS"], abs=1e-15)
    # the band split by layers and the wet / fringe split by the whole box's head add up
    b = h.cv_meter(frames, box, 0, nz - 2, geom, head_box=box, h_ae=-0.25, bands={"0": [0], "1": [1]})
    assert sum(b["bands"].values()) == pytest.approx(b["walls"], abs=1e-15)
    assert b["walls_above_fringe"] + b["walls_fringe_or_wet"] == pytest.approx(b["walls"], abs=1e-15)


def test_contour_parts_partition_the_domain():
    h = _h()
    import w4b1f_loam as fl
    shape_r, shape_x = (16, 10, 12), (16, 10, 48)
    rp, xp = h.contour_rep_parts(shape_r), h.contour_res_parts(shape_x)
    tot = sum(rp[k].astype(int) for k in ("sealed", "sump_top", "tail", "outside"))
    assert np.all(tot == 1) and not rp["tail"].any()
    assert rp["sump_top"].sum() == 10 and rp["sealed"].sum() == 150
    tot = sum(xp[k].astype(int) for k in ("fill_sealed", "fill_top", "fill_tail", "outside"))
    assert np.all(tot == 1) and not xp["fill_tail"].any()
    assert np.array_equal(xp["fill"], fl.box_mask(shape_x, fl.RES_BOX_C))


# ---- (v) L: the replay wall --------------------------------------------------------------------------------------------
def _contour_k1():
    w = _ladder()
    import w4b1f_loam as fl
    cfg = fl._rep_cfg()
    host = fl.FieldHost(cfg, fl.rep_ic(cfg))
    c, net, info, _r, _d = w.coupler_for(cfg, "contour", 0.0947, host, mapping="layers", elevation=True, profile="discrete", contact="K1")
    return c, net, cfg, host


def test_replay_with_k1s_own_pressures_is_k1():
    h = _h()
    c1, net, cfg, host = _contour_k1()
    c2, _n2, _c2, _h2 = _contour_k1()
    V = net.V_max() * 0.999                                               # every layer below the top submerged: all head columns
    cts = c1.contacts(V)
    assert all(bool(cts[k][4]["wet"].all()) for k in cts)
    walls = {k: cts[k][4]["val"].copy() for k in cts}
    E1, *_ = c1._advance_submodels(1.0 / 288, V, cts)
    E2, Ew2, Ed2, cols = h.advance_replay(c2, 1.0 / 288, V, walls)
    assert np.allclose(E2, E1, rtol=1e-12, atol=1e-18)
    assert all(np.allclose(cols[k], c1._k1_E[k], rtol=1e-12, atol=1e-18) for k in cols)
    # every column is a head at the imposed pressure, whatever K1's mask (no seepage face): each column's flux follows the sign of
    # wall - soil (+ = fill -> soil), with the soil uniform at its far reading at the start
    V0 = np.zeros(net.n)
    c3, *_ = _contour_k1()
    cts0 = c3.contacts(V0)
    assert all(bool((~cts0[k][4]["wet"]).any()) for k in cts0)            # K1 alone would seep there (soil -> fill only)
    walls0 = {k: np.full(cts0[k][4]["val"].size, -0.02) for k in cts0}
    E3, Ew3, Ed3, cols3 = h.advance_replay(c3, 1.0 / 288, V0, walls0)
    for k in cols3:
        far = np.asarray(cts0[k][4]["far"], float)
        m = np.abs(far + 0.02) > 1e-3
        assert np.array_equal(np.sign(cols3[k][m]), np.sign(-0.02 - far[m]))
        assert np.any(cols3[k] > 0.0) and np.any(cols3[k] < 0.0)          # into the dry soil above, out of the wet soil below


def test_replay_head_is_conserved_across_the_datum():
    h = _h()
    p_res = np.array([[-0.1, 0.2], [0.05, -0.3]])
    z_res = np.array([[0.40, 0.45], [0.50, 0.55]])
    z_col = np.array([[0.42, 0.42], [0.52, 0.52]])
    p = h.wall_pressure_at_column(p_res, z_res, z_col)
    assert np.allclose(p + z_col, p_res + z_res, atol=1e-15)


# ---- (vi) the readings' rules ----------------------------------------------------------------------------------------------
def test_l_reading_rule():
    h = _h()
    ph = lambda W, U, E1, E2: dict(W=W, U=U, E1=E1, E2=E2)
    # K1 agrees everywhere -> nothing to locate
    assert h.l_reading({"a": ph(10.0, 1.0, 11.0, 30.0)})["verdict"] == "nothing to locate"
    # the replay removes >= 75 % of every failing phase's error -> wall pressure
    assert h.l_reading({"a": ph(10.0, 1.0, 27.0, 12.0), "b": ph(-1.0, 5.0, 13.0, 1.0)})["verdict"] == "wall pressure"
    # <= 25 % removed (or worse) -> soil column
    r = h.l_reading({"a": ph(10.0, 1.0, 27.0, 25.0), "b": ph(-1.0, 5.0, 13.0, 15.0)})
    assert r["verdict"] == "soil column" and r["phases"]["b"]["share"] < 0
    assert h.l_reading({"a": ph(10.0, 1.0, 27.0, 12.0), "b": ph(-1.0, 5.0, 13.0, 12.0)})["verdict"] == "mixed"
    # a phase K1 already agrees on does not vote
    r = h.l_reading({"a": ph(10.0, 1.0, 27.0, 12.0), "b": ph(-1.0, 5.0, 1.0, 9.0)})
    assert r["verdict"] == "wall pressure" and not r["phases"]["b"]["votes"]


# ---- the Codex review's read-only recomputation (record §10) --------------------------------------------------------
def test_depth_errors_expose_cancellation():
    h = _h()
    e = h.depth_errors([1.0, 2.0, 3.0], [2.0, 2.0, 2.0], groups={"lo": [0], "hi": [1, 2]})
    assert e["net"] == pytest.approx(0.0, abs=1e-15) and e["abs_sum"] == pytest.approx(2.0)
    assert e["groups"]["lo"]["error"] == pytest.approx(-1.0) and e["groups"]["hi"]["error"] == pytest.approx(1.0)
    assert e["groups"]["hi"]["model"] == pytest.approx(5.0) and e["groups"]["hi"]["resolved"] == pytest.approx(4.0)
    assert e["grouped_abs_sum"] == pytest.approx(2.0)


def test_wall_parts_by_layer_partition_the_cv_walls():
    h = _h()
    import w4b1f_loam as fl
    frames, box, geom = _box_frames()
    rng = np.random.default_rng(3)
    for f in frames[1:]:                                                   # the ends and the cut carry flow too
        f["vely"] = rng.normal(size=f["vely"].shape)
        f["velz"] = rng.normal(size=f["velz"].shape)
    nz = frames[0]["press"].shape[0]
    bands = {"0": [0], "1": [1]}
    cv = h.cv_meter(frames, box, 0, nz - 2, geom, bands=bands)
    p = h.wall_parts_by_layer(frames, box, 0, nz - 2, geom)
    assert set(p) == set(fl.WALLS)
    assert np.allclose(sum(np.asarray(p[k]) for k in fl.WALLS), cv["per_layer"], rtol=0, atol=1e-14)
    assert sum(np.sum(p[k]) for k in ("side_lo", "side_hi")) == pytest.approx(cv["sides"], abs=1e-14)
    assert sum(np.sum(p[k]) for k in ("end_lo", "end_hi")) == pytest.approx(cv["ends"], abs=1e-14)
    b = h.bands_by_part(p, bands, k0=0)
    for k in bands:                                                        # the bands hold the ends: side-only + ends = the band
        assert b[k]["sides"] + b[k]["ends"] == pytest.approx(cv["bands"][k], abs=1e-14)
        assert b[k]["end_lo"] + b[k]["end_hi"] == pytest.approx(b[k]["ends"], abs=1e-15)


def test_capacity_law_removed_is_the_vessel_laws_difference():
    h = _h()
    S, C, w_, D, Lt = 0.210, 9.6248e-3, 0.25, 0.65, 4.2
    n0, nf = S / (w_ * D * Lt), (S - C) / (w_ * D * Lt)
    for V in (0.0, 0.01, 0.1, S - C):
        depth = V / (nf * w_ * Lt)                                         # the M26 vessel's depth at inventory V
        assert h.capacity_law_removed(C, S, V) == pytest.approx(n0 * w_ * Lt * depth - V, abs=1e-15)
    assert h.capacity_law_removed(C, S, S - C) == pytest.approx(C, abs=1e-15)      # exact at full storage only
    assert h.capacity_law_removed(C, S, 0.01) < C                          # partial while the vessel is filling
    assert h.uniform_depth_shift(0.1, S, C, w_, D, Lt) == pytest.approx(0.1 / (nf * w_ * Lt) - 0.1 / (n0 * w_ * Lt), abs=1e-15)
    assert h.uniform_depth_shift(0.1, S, C, w_, D, Lt) > 0


def test_paired_components_split_the_discrepancy():
    h = _h()
    import w4b1g as g
    t = np.array([0.0, 1.0, 2.0])
    rep = ((t, np.array([0.0, 5.0, 9.0])), (t, np.array([0.0, 3.0, 4.0])))     # (control, feature) cumulative
    res = ((t, np.array([0.0, 4.0, 8.0])), (t, np.array([0.0, 1.0, 3.0])))
    c = h.paired_components(rep, res, 1.5)
    assert c["control"] == pytest.approx(1.0) and c["feature"] == pytest.approx(1.5)
    assert c["discrepancy"] == pytest.approx(-0.5)
    d = g._paired_at(np.array([1.5]), *rep)[0] - g._paired_at(np.array([1.5]), *res)[0]
    assert c["discrepancy"] == pytest.approx(d, abs=1e-15)
    assert c["rep_reduction"] - c["res_reduction"] == pytest.approx(d, abs=1e-15)
