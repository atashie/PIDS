"""W4b-1f (prereg 2026-10-03 §4): the loam physics package -- the wall meter, the zone storage and the paired identity,
the B reference and SupplyHost, the contact harness, the contour box's slope fields, the readings' rules, and the named
candidates M22 / M23 / M24 (each built only when its stage triggers it). Mock hosts and synthetic fields; no ParFlow."""
import numpy as np
import pytest

from test_w4b_extensions import _ladder                              # noqa: E402


def _lm():
    _ladder()
    import w4b1f_loam as lm
    return lm


# ---- (i) the wall meter --------------------------------------------------------------------------------------------
def _synthetic_box(nt=6, dt=0.05, drop=None):
    """A 5 x 6 x 4 (nz, ny, nx) grid, a 2-row x 2-col box (rows 1-2, cols 1-2) with prescribed constant face fluxes
    and a storage that rises by exactly (top - walls - bottom) per unit time in one box cell -- the trapezoid is exact."""
    lm = _lm()
    nz, ny, nx = 5, 6, 4
    dx, dy, dz = 0.5, 0.4, 0.1
    box = (1, 2, 1, 2)
    velx = np.zeros((nz, ny, nx + 1)); vely = np.zeros((nz, ny + 1, nx)); velz = np.zeros((nz + 1, ny, nx))
    velx[:, 1:3, 1] = -0.3                       # low-x face: flow toward -x = OUT of the box
    velx[:, 1:3, 3] = -0.2                       # high-x face: flow toward -x = INTO the box
    vely[:, 3, 1:3] = 0.25                       # high-y face (the end): OUT
    vely[:, 1, 1:3] = 0.1                        # low-y face: INTO
    velz[nz, 1:3, 1:3] = -0.8                    # top: downward = INTO
    rates = lm.face_rates(velx, vely, velz, box, dx, dy, dz, np.ones(nz))
    W = sum(rates[p].sum() for p in lm.WALLS)
    top = rates["top_in"].sum()
    net = top - W
    por, ss = np.full((nz, ny, nx), 0.4), np.zeros((nz, ny, nx))
    vol = np.full((nz, ny, nx), dx * dy * dz)
    frames = []
    for n in range(nt):
        t = n * dt
        satur = np.full((nz, ny, nx), 0.5)
        satur[2, 1, 1] += net * t / (0.4 * dx * dy * dz)
        press = np.full((nz, ny, nx), -0.2)
        press[:2] = 0.1                          # the two lowest layers saturated -> a fill head of 0.2 m
        f = dict(t=t, press=press, satur=satur, velx=velx, vely=vely, velz=velz)
        frames.append(f)
    zc = (np.arange(nz) + 0.5)[:, None, None] * dz * np.ones((nz, ny, nx))
    geom = dict(dx=dx, dy=dy, dz=dz, dzs=np.ones(nz), por=por, ss=ss, vol=vol, zc=zc, psi0=frames[0]["press"])
    return lm, frames, box, geom, dict(W=W, top=top, net=net, T=(nt - 1) * dt)


def test_the_wall_meter_closes_exactly_on_a_synthetic_box_and_fails_on_a_dropped_face():
    lm, frames, box, geom, ex = _synthetic_box()
    m = lm.phase_meter(frames, box, geom)
    T = ex["T"]
    assert m["W"] == pytest.approx(ex["W"] * T, rel=1e-12)
    assert m["top"] == pytest.approx(ex["top"] * T, rel=1e-12)
    assert abs(m["bottom"]) == 0.0
    assert abs(m["resid"]) <= 1e-15 and m["validated"]
    # the walls by sign: low-x out (0.3), high-x in (0.2), high-y out (0.25), low-y in (0.1) [m/d] x face areas x T
    ax, ay = 0.4 * 0.1, 0.5 * 0.1
    out_ = (0.3 * ax * 2 * 5 + 0.25 * ay * 2 * 5) * T
    in_ = -(0.2 * ax * 2 * 5 + 0.1 * ay * 2 * 5) * T
    assert m["W_out"] == pytest.approx(out_, rel=1e-12) and m["W_in"] == pytest.approx(in_, rel=1e-12)
    assert m["W_wet"] + m["W_dry"] == pytest.approx(m["W"], rel=1e-12)
    assert m["W_above"] + m["W_below"] == pytest.approx(m["W"], rel=1e-12)
    assert m["W_sides"] + m["W_end"] == pytest.approx(m["W"], rel=1e-12)
    # the wet band: the layers whose centre lies below the fill head (layers 0-1 at p = 0.1 -> head 0.2; centres 0.05, 0.15)
    assert m["W_wet"] == pytest.approx(m["W"] * 2 / 5, rel=1e-12)
    # a dropped face: the end wall removed from the velocity field (the flux still leaves the storage) -> not validated
    for f in frames:
        f["vely"] = f["vely"].copy(); f["vely"][:, 3, 1:3] = 0.0
    bad = lm.phase_meter(frames, box, geom)
    assert abs(bad["resid"]) > 0.05 * bad["gross_intake"] and not bad["validated"]


def test_a_frame_without_velocities_takes_the_next_frames_rates():
    lm, frames, box, geom, ex = _synthetic_box()
    for v in ("velx", "vely", "velz"):
        frames[0][v] = np.zeros_like(frames[0][v])                     # ParFlow's initial frame: no flux computed
    m = lm.phase_meter(frames, box, geom)
    assert m["frames_without_velocity"] == [0]
    assert m["W"] == pytest.approx(ex["W"] * ex["T"], rel=1e-12) and abs(m["resid"]) <= 1e-15


# ---- (ii) zone storage and the paired identity ---------------------------------------------------------------------
def test_zone_storage_and_the_paired_identity_on_synthetic_fields():
    lm = _lm()
    shape = (16, 24, 12)
    z = lm.zone_masks_represented(shape)
    assert z["sump_col"].sum() == 16 * 19 and z["kernel_nb"].sum() == 2 * 16 * 19 and z["ring"].sum() == 2 * 16 * 19
    assert (z["sump_col"] | z["kernel_nb"] | z["ring"] | z["rest"]).all()
    assert not (z["sump_col"] & z["rest"]).any() and z["sump_col_below_top"].sum() == 15 * 19
    por, ss = np.full(shape, 0.43), np.full(shape, 1e-6)
    vol = np.full(shape, 0.25 * 0.2 * 0.0625)
    p0, s0 = np.full(shape, -0.3), np.full(shape, 0.6)
    p1, s1 = p0.copy(), s0.copy()
    s1[z["sump_col"]] += 0.1
    S = lambda p, s, m=None: lm.storage(p, s, por, ss, vol, m)
    d_col = S(p1, s1, z["sump_col"]) - S(p0, s0, z["sump_col"])
    assert d_col == pytest.approx(0.1 * 0.43 * vol[0, 0, 0] * 16 * 19 + 1e-6 * 0.1 * -0.3 * vol[0, 0, 0] * 16 * 19, rel=1e-12)
    assert S(p1, s1) - S(p0, s0) == pytest.approx(d_col, rel=1e-12)
    pond = np.full(shape, -0.1); pond[-1, 3, 4] = 0.02
    assert lm.pond_volume(pond, 0.25, 0.2) == pytest.approx(0.02 * 0.05, rel=1e-12)
    P = lm.paired_P(dict(dS_host=0.77, dV_network=0.19, pending=0.001, dPond=0.0), dict(dS_host=0.77 - 0.004, dPond=0.0))
    assert P == pytest.approx(0.195, abs=1e-12)
    assert lm.identity_check(P, 0.196)["closes"] and not lm.identity_check(P, 0.196 * 1.06)["closes"]
    # the resolved zones: the fill box, the soil within 0.25 m, 0.25-0.75 m, the rest
    xc, yc = (np.arange(48) + 0.5) * 0.0625, (np.arange(24) + 0.5) * 0.2
    zr = lm.zone_masks_resolved((16, 24, 48), xc, yc, (1.375, 1.625, 0.0, 4.2))
    assert zr["fill"][0].sum() == 21 * 4
    near_cols = sorted(set(np.flatnonzero(zr["near"][0, 5])))
    assert near_cols == [18, 19, 20, 21, 26, 27, 28, 29]
    assert zr["near"][0, 21, 22] and not zr["near"][0, 22, 22] and zr["mid"][0, 22, 22]
    assert not (zr["fill"] & zr["near"]).any() and (zr["fill"] | zr["near"] | zr["mid"] | zr["rest"]).all()


# ---- (vi) the readings' rules --------------------------------------------------------------------------------------
def test_A_reading_rules_with_precedence_and_margins():
    lm = _lm()
    col_fp = {lv: (0.050, 0.052) for lv in ("L1", "L2", "L4")}        # the coupled column fills as the control's
    col_no = {lv: (0.090, 0.052) for lv in ("L1", "L2", "L4")}
    r = lm.reading_A(col_fp, 0.040, 0.045, +0.010, True, True)
    assert r["reading"] == "footprint" and r["prediction_held"]
    assert lm.reading_A(col_fp, 0.040, 0.045, -0.030, True, True)["reading"] == "both"
    assert lm.reading_A(col_no, 0.040, 0.045, -0.030, True, True)["reading"] == "contact"
    assert lm.reading_A(col_no, 0.040, 0.045, -0.010, True, True)["reading"] == "neither"
    assert lm.reading_A(col_fp, 0.010, 0.045, +0.010, True, True)["reading"] == "neither"     # (b) fails
    assert lm.reading_A(col_fp, 0.040, 0.045, +0.010, False, True)["reading"] == "not readable"
    assert lm.reading_A(col_fp, 0.040, 0.045, +0.010, True, False)["reading"] == "not readable"
    fp_gain16 = lm.reading_A(col_fp, 0.040, 0.045, -0.016, True, True)
    assert fp_gain16["reading"] == "footprint" and not fp_gain16["prediction_held"]           # a 16 L gain: not the predicted <= 15 L
    one = dict(col_fp); one["L2"] = (0.0395, 0.052)                                            # 0.0125 / 0.052 = 0.240
    assert lm.reading_A(one, 0.040, 0.045, 0.0, True, True)["clauses"]["a_L2"]["marginal"]
    assert lm.reading_A(col_fp, 0.040, 0.045, -0.0205, True, True)["clauses"]["gain"]["marginal"]


def test_A1_adequacy_budgets():
    lm = _lm()
    assert lm.adequacy([0.2049, 0.2053, 0.2052], "arrest")[2]                                  # 0.44 L <= 1.25 L
    assert not lm.adequacy([0.2049, 0.2073, 0.2052], "arrest")[2]
    sp, b, ok = lm.adequacy([0.21874, 0.21283, 0.20951], "pp", scale=1.44)                     # 9.2 L vs 0.5 pp of 1.44 m^3
    assert b == pytest.approx(0.0072) and not ok
    assert lm.adequacy([1.015, 1.221, 1.373], "delivery")[2] is False
    assert lm.adequacy([0.065, 0.078, 0.087], "sign")[2] and not lm.adequacy([-0.001, 0.002, 0.003], "sign")[2]
    assert lm.adequacy([1.0, 2.0, 3.0], None)[1] is None


# ---- (iii) B: SupplyHost, the reference, the coupler's books --------------------------------------------------------
def test_supply_host_conserves_and_integrates_the_supply_exactly():
    lm = _lm()
    h = lm.SupplyHost([(0.0, 0.06, 1.0), (0.2, 0.3, 2.0)])
    assert lm.supply_volume(h.schedule, 0.05, 0.25) == pytest.approx(0.01 + 0.1, abs=1e-15)
    top = np.zeros((1, 2))
    h.run_chunk(0.05, top, None)                                          # 50 L into the pond
    top[0, 0], top[0, 1] = -0.03 / 0.05, 0.01 / 0.05                      # drain 30 L, 10 L into the exit
    h.run_chunk(0.05, top, None)                                          # + 10 L supplied in [0.05, 0.06]
    assert h.supplied == pytest.approx(0.06, abs=1e-15)
    assert h.removed[0, 0] == pytest.approx(0.03, abs=1e-15)
    assert h.pond_volume() == pytest.approx(0.06 - 0.03, abs=1e-15) and h.runoff_out == pytest.approx(0.01, abs=1e-15)
    top[0, 0], top[0, 1] = -1.0, 0.0                                      # a request beyond the pond removes the pond only
    h.run_chunk(0.05, top, None)
    assert h.removed[0, 0] == pytest.approx(0.03, abs=1e-15) and h.pond_volume() == 0.0


def test_the_B_reference_reproduces_KL_a_KL_b_exactly_and_KL_c_steady_rates():
    lm = _lm()
    a = lm.b_reference("KL-a", 1e-5)["totals"]
    assert abs(a["captured"] - 0.06) <= 1e-9 and abs(a["V_end"] - 0.06) <= 1e-9 and a["spill"] <= 1e-9 and a["returned"] <= 1e-9
    b = lm.b_reference("KL-b", 1e-5)["totals"]
    vmax = 2 * 0.308 * 0.25 * 1.0 * 0.65
    assert abs(b["captured"] - vmax) <= 1e-9 and b["returned"] == 0.0 and abs(b["books"]) <= 1e-9
    # the registered explicit room overflows by O(delta) at a full segment (§7 deviation 5)
    bx = lm.b_reference("KL-b", 1e-5, room="explicit")["totals"]
    assert bx["returned"] > 1e-9
    c = lm.b_reference("KL-c", 1e-5)
    assert lm.window_rate(c["t"], c["capture"], (0.3, 0.4)) == pytest.approx(lm.Q_A, rel=1e-3)
    assert lm.window_rate(c["t"], c["returned"], (0.3, 0.4)) == pytest.approx(lm.Q_A, rel=1e-3)
    assert lm.window_rate(c["t"], c["spill"], (0.3, 0.4)) == pytest.approx(4.0 - lm.Q_A, rel=1e-3)
    assert lm.Q_A == pytest.approx(2.808, abs=1e-12)


def test_the_B_coupler_path_books_close_and_KL_a_is_captured_whole():
    lm = _lm()
    r = lm.run_B_coupler("KL-a", 1.0 / 288)
    T = r["totals"]
    assert abs(T["books"]) <= 1e-12 and T["spill"] == 0.0 and T["captured"] == pytest.approx(0.06, abs=1e-12)
    assert T["V_end"] == pytest.approx(0.06, abs=1e-12) and T["pending"] == pytest.approx(0.0, abs=1e-15)
    assert len(r["cap_bound"]) == r["chunks"]
    with pytest.raises(ValueError):
        lm.run_B_coupler("KL-a", 1.0 / 288, law="M23")


# ---- (vii) M24: the axial-outflow cap (built on B's reading 'existing law fails', W4b1f_B.json) ----------------------
PRE_M24 = {"KL-c": (0.23866271763041236, 1.3585595045918055, 0.1385627176113313, 0.09937067769024335),
           "KL-d": (0.10651248334467148, 0.09348751665532853, 0.007952483344782466, 0.0985600000001323)}   # W4b1f_B.json, 1/288 d


def test_M24_off_is_bit_identical_to_the_pre_M24_coupler():
    lm = _lm()
    for case, (cap, sp, ret, V) in PRE_M24.items():
        T = lm.run_B_coupler(case, 1.0 / 288)["totals"]
        assert (T["captured"], T["spill"], T["returned"], T["V_end"]) == (cap, sp, ret, V)
    from pids_network.sidecar.coupler import Coupler
    with pytest.raises(ValueError):
        Coupler(lm.SupplyHost([]), lm.b_network("KL-a"), {0: [(0, 0)], 1: []}, {0: [(0, 0)], 1: [(0, 0)]}, {0: 0.0, 1: 0.0},
                capacity_law="bogus")


def test_M24_admits_the_throughflow_of_a_full_segment():
    lm = _lm()
    r = lm.run_B_coupler("KL-c", 1.0 / 1152, law="M24")
    assert abs(r["totals"]["books"]) <= 1e-6 * r["totals"]["throughput"]
    late = lm.window_rate(r["times"], r["capture"], (0.3, 0.4))
    assert late == pytest.approx(lm.Q_A, rel=0.02)                       # the existing law: 1.080 m^3/d at 1/1152 d
    # below capacity the cap does not bind, so M24 changes nothing: KL-a identical under both laws
    a0, a1 = lm.run_B_coupler("KL-a", 1.0 / 288)["totals"], lm.run_B_coupler("KL-a", 1.0 / 288, law="M24")["totals"]
    assert a0 == a1


# ---- (v) the contour box's slope fields integrate; the pad's do not -------------------------------------------------
def test_the_contour_fields_integrate_and_the_pads_do_not():
    lm = _lm()
    import contour_box as cb
    w = _ladder()
    sx, sy = cb.slope_fields(cb.RES["nx"], cb.RES["ny"])
    assert np.abs(cb.loop_sums(sx, sy, cb.RES["dx"], cb.DY)).max() == 0.0
    cfg = w.box("contour", "loam", 0.25, sumps=True)
    sxp, syp = (f[0] for f in cfg.slope_fields())
    assert sxp[0, 5] == 0.0 and sxp[0, 4] == -0.02 and np.all(syp == 0.0)            # the pit at the sump column
    assert np.abs(cb.loop_sums(sxp, syp, cfg.dx, cfg.dy)).max() <= 1e-12
    pad = w.box("pad", "loam", 0.25, sumps=True)
    sxd, syd = (f[0] for f in pad.slope_fields())
    assert np.abs(cb.loop_sums(sxd, syd, pad.dx, pad.dy)).max() == pytest.approx(0.025, abs=1e-9)   # the known defect
    assert lm.c0_integrability()["passes"]


def test_the_flat_water_table_ic_is_hydrostatic_under_the_face_rule():
    import contour_box as cb
    w = _ladder()
    sx, _sy = cb.slope_fields(cb.RES["nx"], cb.RES["ny"])
    p = cb.flat_wt_field(sx, cb.RES["dx"])
    # the plane without pits: psi = 0.35 - (z_k - 0.02 x_i) exactly
    x = (np.arange(cb.RES["nx"]) + 0.5) * cb.RES["dx"]
    assert np.allclose(p, 0.35 - ((np.arange(16) + 0.5) * 0.0625)[:, None, None] + (0.02 * x)[None, None, :], atol=1e-12)
    cfg = w.box("contour", "loam", 0.25, sumps=True)
    sxp = cfg.slope_fields()[0][0]
    pp = cb.flat_wt_field(sxp, cfg.dx)
    for i in range(cfg.nx - 1):                                    # every x face carries the zero-flux jump (no lateral flow)
        assert np.allclose(pp[:, :, i] - pp[:, :, i + 1], cb.face_jump(sxp[0, i], sxp[0, i + 1], cfg.dx), atol=1e-15)
    assert np.allclose(pp[:-1] - pp[1:], 0.0625, atol=1e-15)       # vertical hydrostatics
    # the pit shifts the downslope columns 5 mm above the plane (reported, §7 deviation 6)
    E = cb.base_offsets(sxp, cfg.dx)
    assert E[0, 6] - (-0.02 * 1.625) == pytest.approx(0.005, abs=1e-6)


# ---- (iv) the contact harness reproduces the coupler's own exchange to the bit ----------------------------------------
class _DriftingFieldHost:
    """A FieldHost whose band pressures rise 4 mm per chunk (a deterministic host history), with snapshot / restore /
    top_pressure for the coupler's drain policy."""
    def __init__(self, lm, cfg, press):
        self._h = lm.FieldHost(cfg, press)
        self.cfg, self.band, self.nx, self.ny, self.area = cfg, self._h.band, cfg.nx, cfg.ny, cfg.area
        self.pond, self.removed = self._h.pond, self._h.removed
        self.runoff_out = self.subsurf_out = 0.0
        self.t = 0.0

    @property
    def press(self):
        return self._h.press

    def storage(self):
        return 0.0

    def pond_volume(self):
        return 0.0

    def run_chunk(self, dt, top, src):
        self._h.press = self._h.press + 0.004
        self.t += dt

    def snapshot(self):
        return dict(press=self._h.press.copy(), t=self.t)

    def restore(self, snap, reason="policy"):
        self._h.press, self.t = snap["press"].copy(), snap["t"]

    def top_pressure(self, cells):
        return [float(self._h.press[-1][c]) for c in cells]

    def psi_at(self, cells, depths):
        return self._h.psi_at(cells, depths)

    def psi_kernel(self, cells):
        return self._h.psi_kernel(cells)

    def psi_band(self, cells, weights="thickness"):
        return self._h.psi_band(cells, weights)

    def psi_layers(self, cells):
        return self._h.psi_layers(cells)


def _harness_case(lm, chunks=12):
    from pids_network.sidecar.coupler import Coupler
    w = _ladder()
    from pids_network.sidecar import parflow_host as ph
    cfg = lm._rep_cfg()
    host = _DriftingFieldHost(lm, cfg, lm.rep_ic(cfg))
    net, seg_sump, seg_kernel, z_rim, _sp, far_field, info, return_to = w.chain(cfg, "contour", 0.11, profile="discrete")
    supply = lambda t0, t1: np.full(net.n, 0.5 * (t1 - t0) / net.n)
    c = Coupler(host, net, {k: [] for k in seg_sump}, seg_kernel, z_rim, submodel=dict(soil=ph.vg_of(cfg), n=w.N_SUB, r_out=w.R_OUT),
                dt_h=w.DT_STORM, return_to=return_to, far_field=far_field, entry_gate=True, exchange_correction=True, mapping="layers",
                submodel_dt_frac=1.0 / 64, elevation=True, d_s_full=0.0, supply=supply)
    fields = []
    res = c.run(chunks * w.DT_STORM, rain=lambda t: 0.0, on_chunk_start=lambda k, ck: fields.append(ck["host"]["press"].copy()))
    return c, res, fields, cfg, net


def test_the_contact_harness_reproduces_the_coupler_exchange_to_the_bit():
    lm = _lm()
    c, res, fields, cfg, net = _harness_case(lm)
    assert float(np.abs(res.exchange_gap[1:]).max()) <= 1e-15                     # rounding only: the correction (trigger 1e-12) never ran
    # the supply is booked; the mock host does not absorb the exchange, so the system residual IS the exchange
    assert abs(res.ledger["supplied"] - 0.5 * res.times[-1]) <= 1e-15
    assert abs(res.ledger["resid"] - res.ledger["exchange"]) <= 1e-12 and res.ledger["exchange"] != 0.0
    from pids_network.sidecar.coupler import Coupler
    w = _ladder()
    from pids_network.sidecar import parflow_host as ph
    host2 = lm.FieldHost(cfg, lm.rep_ic(cfg))
    net2, seg_sump, seg_kernel, z_rim, _sp, far_field, info, return_to = w.chain(cfg, "contour", 0.11, profile="discrete")
    c2 = Coupler(host2, net2, {k: [] for k in seg_sump}, seg_kernel, z_rim, submodel=dict(soil=ph.vg_of(cfg), n=w.N_SUB, r_out=w.R_OUT),
                 dt_h=w.DT_STORM, return_to=return_to, far_field=far_field, entry_gate=True, exchange_correction=True, mapping="layers",
                 submodel_dt_frac=1.0 / 64, elevation=True, d_s_full=0.0)
    t_end = 12 * w.DT_STORM
    dts = [min(w.DT_STORM, t_end - t) for t in res.times[:-1]]                      # the coupler's own chunk rule, exactly
    hz = lm.contact_harness(c2, host2, res.times, fields, res.V_seg[:-1], dts=dts)
    assert np.array_equal(hz["Ew"], res.seg_wet[1:]) and np.array_equal(hz["Ed"], res.seg_dry[1:])
    assert np.abs(hz["E"]).max() > 0.0                                             # a non-trivial exchange was reproduced


def test_the_coupler_supply_option_off_is_bit_identical():
    lm = _lm()
    for case, (cap, sp, ret, V) in PRE_M24.items():                                # the B path builds its coupler without supply
        T = lm.run_B_coupler(case, 1.0 / 288)["totals"]
        assert (T["captured"], T["spill"], T["returned"], T["V_end"]) == (cap, sp, ret, V)


def test_fill_heads_and_volumes_of_heads():
    lm = _lm()
    w = _ladder()
    press = np.full((4, 3, 5), -0.3)
    press[:2, 1, 1:3] = [[0.2, 0.1], [0.1, 0.0]]
    zc = np.broadcast_to((np.arange(4) * 0.1)[:, None, None], (4, 3, 5))
    h = lm.fill_heads(press, zc, (0, 2, 1, 2))
    assert np.isnan(h[0]) and np.isnan(h[2]) and h[1] == pytest.approx(np.mean([0.2, 0.1, 0.2, 0.1]), abs=1e-15)
    cfg = w.box("contour", "loam", 0.25, sumps=True)
    net = w.chain(cfg, "contour", 0.11, profile="discrete")[0]
    V = lm.volumes_of_heads(np.array([0.35, 0.45, np.nan] + [2.0] * 7), net, 0.35)
    s = net.segments[0]
    assert V[0] == 0.0 and V[1] == pytest.approx(0.1 * s.n_f * s.plan_area, rel=1e-12) and V[2] == 0.0
    assert V[3] == pytest.approx(s.V_max, rel=1e-12)


# ---- (vi) C's rules ------------------------------------------------------------------------------------------------
def test_C1_rule_and_C_reading():
    lm = _lm()
    U = dict(filling=0.002, full=0.002, **{"drain-down": 0.002})
    W = dict(filling=-0.030, full=-0.010, **{"drain-down": 0.004})
    assert lm.c1_rule(dict(filling=-0.028, full=-0.009, **{"drain-down": 0.004}), W, U)["verdict"] == "contact holds"
    assert lm.c1_rule(dict(filling=+0.020, full=-0.009, **{"drain-down": 0.004}), W, U)["verdict"] == "contact fails"   # sign
    assert lm.c1_rule(dict(filling=-0.012, full=-0.009, **{"drain-down": 0.004}), W, U)["verdict"] == "contact fails"   # error 60 %
    assert lm.c1_rule(dict(filling=-0.020, full=-0.009, **{"drain-down": 0.004}), W, U)["verdict"] == "partial"         # error 33 %
    # a phase with |W| <= 2U is not read for sign; its error is scaled by 2U
    assert lm.c1_rule(dict(filling=-0.028, full=-0.009, **{"drain-down": 0.003}), W, dict(U, **{"drain-down": 0.003}))["verdict"] == "contact holds"
    R = lm.reading_C
    assert R(False, "contact holds", "contact holds", True, True) == "construction"
    assert R(True, "contact holds", "contact fails", None, None) == "contact"
    assert R(True, "contact fails", "contact holds", None, None) == "vertical wetting"
    assert R(True, "contact holds", "contact holds", True, False) == "level evolution"
    assert R(True, "contact holds", "contact holds", True, True) == "consistent"
    assert R(True, "partial", "contact holds", True, True) == "none (C1 partial)"
    assert R(True, "contact holds", "partial", True, True) == "none (C1 partial)"
    t = np.linspace(0, 1, 11)
    ph_ = lm.phases_of_heads(t, np.array([0.3, 0.5, 0.8, 0.9, 0.903, 0.902, 0.901, 0.7, 0.5, 0.4, 0.35]))
    assert ph_ == {"filling": (0, 3), "full": (3, 6), "drain-down": (6, 10)}


def test_the_wall_meter_books_a_prescribed_source():
    lm, frames, box, geom, ex = _synthetic_box()
    q = 0.02                                                          # an in-box source of 0.02 m^3 over the phase
    for n, f in enumerate(frames):
        f["satur"] = f["satur"].copy(); f["satur"][3, 2, 2] += q * (n / (len(frames) - 1)) / (0.4 * 0.5 * 0.4 * 0.1)
    bad = lm.phase_meter(frames, box, geom)
    assert bad["resid"] == pytest.approx(q, rel=1e-9)
    good = lm.phase_meter(frames, box, geom, source=q)
    assert abs(good["resid"]) <= 1e-15 and good["gross_intake"] == pytest.approx(bad["gross_intake"] + q, rel=1e-12)
