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
