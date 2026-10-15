"""W4b-2a (prereg docs/plans/2026-10-14-W4b-2a-comparison-accounting-repair-prereg.md §3.1, §7 deviation 1): the comparison
contract's arithmetic on synthetic states and series with known answers -- the represented coefficient and depth, the
inventories on both sides, the represented fill system's balance, the events and their brackets, the reconstruction, the
row closures, the readability terms, the face map's identities, the identities A gates on, and the contract reading. The
coefficient is also checked against W4b-2c's K_fo archive (skipped when absent). No ParFlow.

Written before the code."""
import math
import os

import numpy as np
import pytest

from test_w4b_extensions import _ladder                                  # noqa: E402

NZ, NY, NX = 48, 20, 48
DX, DY, DZ = 0.0625, 0.2, 0.0625
SHAPE = (NZ, NY, NX)
K_FO = os.path.expanduser("~/parflow-runs/w4b2c/K_fo")
ZC = (0.03125, 0.09375, 0.15625, 0.21875, 0.28125)                       # the fill's layer centres above its bottom [m]


def _a():
    _ladder()
    import w4b2a
    return w4b2a


def _r():
    _ladder()
    import w4b2r
    return w4b2r


def _geom(por=0.43, ss=0.0):
    return dict(dx=DX, dy=DY, dz=DZ, dzs=np.ones(NZ), por=np.full(SHAPE, por), ss=np.full(SHAPE, ss), vol=np.full(SHAPE, DX * DY * DZ))


def _vel0():
    return np.zeros((NZ, NY, NX + 1)), np.zeros((NZ, NY + 1, NX)), np.zeros((NZ + 1, NY, NX))


def _column(p):
    """A pressure field (dry elsewhere) whose fill columns (rows 0-19, columns 22-25) all carry the profile p (5 layers, bottom up)."""
    P = np.full(SHAPE, -1.0)
    P[43:48, :, 22:26] = np.asarray(p, float)[:, None, None]
    return P


# ---- the constants ---------------------------------------------------------------------------------------------------------
def test_registered_constants():
    a, r = _a(), _r()
    assert a.PRIMARY == "R3" and a.RUN_KEYS == ("R1", "R2", "R3")
    assert a.THR_MM == (1.0, 31.25)
    assert a.ENDPOINTS == r.ENDPOINTS and (a.T_A, a.T_B) == (r.T_A, r.T_B) and a.NROW == 19
    assert a.CELL_AREA == pytest.approx(0.05, rel=1e-15)
    assert a.TOL == 1e-12 and a.SAT == 0.999
    assert (a.P3_REL, a.P4_MIN, a.P5_MAX, a.P6_MAX, a.P7_MIN, a.P8_REL, a.P8_MIN, a.P11_MAX_S) == (0.10, 0.010, 0.0174, 5e-4, 15, 0.10, 15, 600)


# ---- §3.1: the coefficient ---------------------------------------------------------------------------------------------------
def test_the_represented_depth_uses_the_constructed_coefficient():
    a, r = _a(), _r()
    C = r.rep_coefficient(kjson=None)
    n = C["n_f"]
    assert n == pytest.approx(0.3166698204, abs=1e-10)
    V = n * 0.25 * 0.2 * 0.010                                           # 10 mm of represented depth
    assert a.rep_depth(V, n) == pytest.approx(0.010, rel=1e-14)
    assert a.rep_depth(V, r.N_F) != pytest.approx(0.010, rel=0.05)       # the fill's porosity gives 8.2 mm: must not be used
    assert a.thr_volume(1.0, n) == C["V_thr"]                           # the review's 1 mm, bit for bit
    assert a.thr_volume(1.0, r.N_F) == r.V_THR                          # the registered resolved threshold, bit for bit
    assert a.thr_volume(31.25, n) == pytest.approx(31.25e-3 * n * 0.05, rel=1e-14)


def test_the_represented_side_takes_its_events_at_its_own_depth():
    a, r = _a(), _r()
    C = r.rep_coefficient(kjson=None)
    t = np.append(np.round(np.arange(0, 108) * 0.003472, 6), r.T_B)      # chunk ends; t_a = 72 chunks
    t[72] = r.T_A
    ramp = np.clip((t - 0.05) / 0.10, 0.0, None) * 2.0e-3 * C["n_f"] * 0.05   # depth rising 2 mm per 0.1 d from 0.05 d
    V = np.repeat(ramp[:, None], 2, axis=1)
    out = a.rep_side(t, V, C)
    t1 = t[np.flatnonzero(ramp >= a.thr_volume(1.0, C["n_f"]))[0]]
    assert out["bracket"]["E1"]["onset"][0] == t1
    assert out["depth_mm"][-1, 0] == pytest.approx(ramp[-1] / (C["n_f"] * 0.05) * 1e3, rel=1e-12)
    wrong = t[np.flatnonzero(ramp >= a.thr_volume(1.0, r.N_F))[0]]
    assert wrong > t1                                                     # the fill's porosity would delay the onset


@pytest.mark.skipif(not os.path.exists(os.path.join(K_FO, "coupled.npz")), reason="W4b-2c's K_fo archive is not on this machine")
def test_the_coefficient_against_the_archive():
    r = _r()
    C = r.rep_coefficient()
    assert C["check"]["pass_"] and C["check"]["diff"] == 0.0


# ---- §3.1: inventories on synthetic states ---------------------------------------------------------------------------------
def test_the_depth_from_a_hydrostatic_column_is_the_same_under_both_reconstructions():
    a = _a()
    h = 0.1                                                               # free surface 0.1 m above the fill bottom
    P = _column([h - z for z in ZC])
    S = np.where(P >= 0, 1.0, 0.5)
    _vx, vy, vz = _vel0()
    m = a.recon_meter(P, S, vy, vz, _geom())
    assert m["d_reg"].shape == (NY, 4) and m["d_x"].shape == (NY, 4)
    assert np.allclose(m["d_reg"], h, atol=1e-15) and np.allclose(m["d_x"], h, atol=1e-15)
    assert np.all(m["pb_sat"] == 4) and np.all(m["n_sat"] == 8)          # layers 43 and 44 saturated in 4 columns
    assert np.allclose(m["spread"], 0.0, atol=1e-15)                      # hydrostatic: one head
    F = a.row_F(m["d_reg"], 0.385, DX, DY)
    assert F == pytest.approx(np.full(NY, 0.385 * 0.25 * 0.2 * h), rel=1e-12)


def test_the_physical_fill_water_per_row_on_both_sides():
    a, r = _a(), _r()
    sh = (48, 20, 12)
    geom = a.rep_geom_of(dict(shape=sh, dx=0.25, dy=0.2, thick=np.full(48, 0.0625), por=0.43, ss=1e-4, col=6,
                              sealed=np.zeros(sh, bool)))
    geom["sealed_rows"] = [np.zeros(sh, bool) for _ in range(19)]
    geom["sealed_rows"][3][45, 3, 6] = True
    st0 = dict(press=np.full(sh, -1.0), satur=np.full(sh, 0.2), pond=np.zeros((20, 12)))
    st = dict(press=st0["press"].copy(), satur=st0["satur"].copy(), pond=st0["pond"].copy())
    st["satur"][47, 3, 6] = 0.7                                            # the top cell gains 0.5 of its pore volume
    st["satur"][45, 3, 6] = 0.3                                            # a sealed cell gains 0.1
    st["pond"][3, 6] = 0.01                                                # 1 cm of pond over the top cell
    V = np.zeros(19)
    V[3] = 2e-4
    out = a.rep_rows(st, st0, geom, V, {3: 1e-4, 4: 0.0})
    vol = 0.25 * 0.2 * 0.0625
    top = (0.7 * 0.43 + 1e-4 * 0.7 * -1.0 - (0.2 * 0.43 + 1e-4 * 0.2 * -1.0)) * vol
    sealed = (0.3 * 0.43 + 1e-4 * 0.3 * -1.0 - (0.2 * 0.43 + 1e-4 * 0.2 * -1.0)) * vol
    assert out["top"][3] == pytest.approx(top, rel=1e-12) and out["sealed"][3] == pytest.approx(sealed, rel=1e-12)
    assert out["pond"][3] == pytest.approx(0.01 * 0.05, rel=1e-12) and out["pending"][3] == 1e-4
    assert out["P"][3] == pytest.approx(2e-4 + top + sealed + 0.01 * 0.05 + 1e-4, rel=1e-12)
    assert np.all(out["P"][np.arange(19) != 3] == 0.0)


def test_the_stored_free_water_V_against_F():
    a = _a()
    d = np.zeros((NY, 4))
    d[0] = (0.01, 0.02, 0.03, 0.04)
    F = a.row_F(d, 0.385, DX, DY)
    assert F[0] == pytest.approx(0.385 * DX * DY * 0.10, rel=1e-14) and np.all(F[1:] == 0.0)


# ---- §3.1: the represented fill system's balance ----------------------------------------------------------------------------
def _books(n, m):
    return {q: np.zeros((n, m)) for q in ("L_in", "L_out", "R_in", "R_out", "Q_out", "O", "wet_in", "wet_out", "G")}


def test_the_represented_intake_recovers_a_known_intake():
    a = _a()
    T_true = np.array([[3.0, 1.0], [2.0, 0.5], [0.0, 4.0]]) * 1e-3          # (chunks, rows)
    an = np.array([[1.0, 0.5], [-0.5, 0.25], [0.25, 0.0]]) * 1e-3            # net exchange (a reversal at chunk 1)
    B = _books(3, 2)
    B["L_out"][:, 0] = B["L_in"][:, 1] = np.array([0.5, 0.25, 0.0]) * 1e-3   # row 0 -> row 1
    B["Q_out"][:, 1] = np.array([0.0, 0.125, 0.5]) * 1e-3
    link = a.books_link(B)
    assert link[:, 0] == pytest.approx(B["L_out"][:, 0]) and link[:, 1] == pytest.approx(B["Q_out"][:, 1] - B["L_in"][:, 1])
    dP = T_true - an - link
    P = np.vstack([np.zeros(2), np.cumsum(dP, axis=0)])
    rain = np.array([[1.0], [1.0], [0.0]]) * 1e-3
    out = a.rep_intake(P, an, link, rain)
    assert out["T"] == pytest.approx(T_true, abs=1e-15)
    assert out["L"] == pytest.approx(T_true - rain, abs=1e-15)
    assert out["T_cum"][-1] == pytest.approx(T_true.sum(axis=0), abs=1e-15) and np.all(out["T_cum"][0] == 0.0)
    assert out["T_cum"][-1].sum() == pytest.approx((P[-1] - P[0]).sum() + an.sum() + B["Q_out"].sum(), abs=1e-15)   # links cancel


def test_a_reversal_across_and_within_chunks_is_kept_in_the_gross_terms():
    a = _a()
    place = np.zeros((2, 1, 4))
    place[0, 0, 1], place[1, 0, 1] = 2e-4, -1e-4                           # across chunks, in layer 44
    B = _books(2, 1)
    B["wet_in"][:, 0] = (3e-4, 0.0)                                         # within chunk 0: 3 out, 1 back
    B["wet_out"][:, 0] = (1e-4, 0.0)
    B["G"][:, 0] = (0.0, 0.5e-4)
    g = a.rep_gross(place, B, 2)
    assert g["out_place"][0] == pytest.approx([0.0, 2e-4, 0.0, 0.0]) and g["in_place"][0] == pytest.approx([0.0, -1e-4, 0.0, 0.0])
    assert g["out_books"][0] == pytest.approx(3e-4) and g["in_books"][0] == pytest.approx(-1.5e-4)
    assert g["net_books"][0] == pytest.approx(1.5e-4)                       # the net cancels; the gross terms do not


# ---- §3.2's identities, on synthetic books -----------------------------------------------------------------------------------
def test_the_network_balance_and_the_books_closure():
    a = _a()
    B = _books(2, 2)
    B["L_out"][:, 0] = B["L_in"][:, 1] = (1e-4, 2e-4)
    B["Q_out"][:, 1] = (0.0, 1e-4)
    B["wet_in"][:] = [[3e-4, 1e-4], [0.0, 2e-4]]
    B["G"][:] = [[0.0, 0.0], [0.5e-4, 0.0]]
    I = np.array([[5e-4, 0.0], [5e-4, 0.0]])
    an = B["wet_in"] - B["wet_out"] - B["G"]
    V = np.zeros((3, 2))
    for k in range(2):
        V[k + 1] = V[k] + I[k] - an[k] - B["Q_out"][k] + B["L_in"][k] - B["L_out"][k]
    assert np.abs(a.network_balance(V, I, an, B)).max() <= 1e-18
    V[2, 1] += 1e-9
    assert np.abs(a.network_balance(V, I, an, B)).max() == pytest.approx(1e-9, rel=1e-6)
    A = an.sum(axis=1)
    assert np.abs(a.books_closure(B, A)).max() <= 1e-18
    assert np.abs(a.books_closure(B, A + 1e-10)).max() == pytest.approx(1e-10, rel=1e-6)


# ---- §3.1: events and brackets --------------------------------------------------------------------------------------------
def test_events_at_E1_and_E2_with_their_brackets():
    a, r = _a(), _r()
    t = np.array([0.0, 0.05, 0.10, 0.15, 0.20, r.T_A, 0.28, 0.31, 0.34, r.T_B])
    thr = (1.0, 31.25)                                                    # depths [mm] as the series' own units
    X = np.zeros((t.size, 3))
    X[:, 0] = (0, 0.5, 2, 20, 40, 50, 30, 20, 0.5, 0)                    # E1 at 0.10, E2 at 0.20; E2 depletes 0.28, E1 0.34
    X[:, 1] = (0, 0, 0, 2, 5, 8, 5, 2, 1, 1)                             # E1 only; never E2
    X[:, 2] = 0.5                                                         # never E1
    b = a.bracket(t, X, thr)
    assert b["E1"]["onset"] == [0.10, 0.15, None] and b["E2"]["onset"] == [0.20, None, None]
    assert b["E2"]["depletion"][0] == 0.28 and b["E1"]["depletion"][0] == 0.34
    assert b["onset_width"][0] == pytest.approx(0.10) and math.isinf(b["onset_width"][1]) and math.isinf(b["onset_width"][2])
    assert b["depletion_width"][0] == pytest.approx(0.06) and math.isinf(b["depletion_width"][1])
    assert b["E1"]["depletion"][1] is None and b["E1"]["ponded_tb"][1]   # row 1 still at 1 mm at t_b
    assert a.median_row([0.1, float("inf"), float("inf")]) == float("inf")
    assert a.median_row([0.3, 0.1, 0.2, float("inf"), 0.05]) == 0.2
    assert a.median_row([None, 0.1, 0.2]) == 0.2
    assert a.quantum(t, 0.20) == pytest.approx(0.05) and a.quantum(t, None) is None


# ---- §3.1: the reconstruction on synthetic columns ---------------------------------------------------------------------------
def test_the_reconstruction_on_synthetic_columns():
    a = _a()
    P = np.full(SHAPE, -1.0)
    P[43:48, 0, 22] = [0.05, -0.01, -0.07, -0.13, -0.19]                  # non-hydrostatic: saturated bottom, p falls faster
    P[43:48, 0, 23] = [-0.02, -0.08, -0.14, -0.2, -0.26]                  # unsaturated bottom
    P[43:48, 0, 24] = [0.34375 - z for z in ZC]                           # saturated to the top (hydrostatic, surface 0.34375 m)
    P[43:48, 0, 25] = [0.1, 0.1, 0.1, 0.1, 0.1]                           # saturated, non-hydrostatic (upward head gradient)
    S = np.where(P >= 0, 1.0, 0.5)
    _vx, vy, vz = _vel0()
    m = a.recon_meter(P, S, vy, vz, _geom())
    dr, dx_ = m["d_reg"][0], m["d_x"][0]
    assert dr[0] == pytest.approx(0.08125) and dx_[0] == pytest.approx(0.03125 + 0.05 / 0.06 * 0.0625)
    assert dr[1] == dx_[1] == pytest.approx(0.01125)                      # an unsaturated bottom: the extrapolation in both
    assert dr[2] == pytest.approx(0.3125) and dx_[2] == pytest.approx(0.3125)   # capped at D
    assert dr[3] == pytest.approx(0.13125) and dx_[3] == pytest.approx(0.3125)  # zc_top + p_top = 0.38125 -> capped
    assert m["pb_sat"][0] == 3 and m["n_sat"][0] == 1 + 0 + 5 + 5
    assert m["spread"][0, 2] == pytest.approx(0.0, abs=1e-12) and m["spread"][0, 3] == pytest.approx(0.25)


def test_E1_is_the_same_under_both_reconstructions_by_construction():
    a = _a()
    rng = np.random.default_rng(20261015)
    _vx, vy, vz = _vel0()
    for _ in range(40):
        P = np.full(SHAPE, -1.0)
        P[43:48, :, 22:26] = rng.uniform(-0.35, 0.12, size=(5, NY, 4))
        m = a.recon_meter(P, np.where(P >= 0, 1.0, 0.5), vy, vz, _geom())
        thr = a.thr_volume(1.0, 0.385)
        e_reg = a.row_F(m["d_reg"], 0.385, DX, DY) >= thr
        e_x = a.row_F(m["d_x"], 0.385, DX, DY) >= thr
        assert np.array_equal(e_reg, e_x)
        # where no bottom cell is saturated the two depths are one number
        dry = m["pb_sat"] == 0
        assert np.array_equal(m["d_reg"][dry], m["d_x"][dry])


def test_the_boundary_faces_and_the_strip_pond():
    a = _a()
    P = np.full(SHAPE, -1.0)
    P[47, 2, 22:26] = 0.004                                               # a 4 mm pond over row 2's strip
    P[47, 2, 10] = 0.01                                                   # elsewhere: not the strip's
    _vx, vy, vz = _vel0()
    vy[:, NY, :] = 0.5                                                    # out through y = 4 m
    vy[:, 0, :] = 0.25                                                    # in through y = 0
    vz[0] = -0.125                                                        # out through the bottom
    m = a.recon_meter(P, np.where(P >= 0, 1.0, 0.5), vy, vz, _geom())
    assert m["pond_row"][2] == pytest.approx(0.004 * DX * DY * 4) and m["pond_row"][3] == 0.0
    ay = DX * DZ * NZ * NX
    assert m["bnd_yN"] == pytest.approx(0.5 * ay) and m["bnd_y0"] == pytest.approx(-0.25 * ay)
    assert m["bnd_z0"] == pytest.approx(0.125 * DX * DY * NX * NY)


# ---- the row closures --------------------------------------------------------------------------------------------------------
def test_the_row_closures_sum_to_the_fill_closure():
    a, r = _a(), _r()
    rng = np.random.default_rng(7)
    nf = 30
    t = np.cumsum(np.r_[0.0, rng.uniform(1e-4, 1e-3, nf - 1)])
    M = dict(Wc=np.cumsum(rng.normal(0, 1e-4, (nf, NY)), axis=0), top_in=rng.uniform(0, 1, (nf, NY)),
             q_net=rng.normal(0, 0.1, (nf, NY, 6)), y=rng.normal(0, 0.05, (nf, NY)), y0_fill=rng.normal(0, 0.01, nf))
    for rule in ("right", "trap"):
        rows = a.res_rows(dict(t=t, M=M), rule)
        whole = r.fill_closure(t, M, rule)["resid"]
        assert rows["closure"].shape == (nf, 19)
        assert rows["closure"].sum(axis=1) == pytest.approx(whole, abs=1e-12)
        y = r.cumulate(t, r._rate(M["y"], rule), rule)
        s = r.cumulate(t, r._rate(M["top_in"], rule), rule)
        an = r.cumulate(t, r._rate(M["q_net"], rule), rule).sum(axis=2)
        W = M["Wc"] - M["Wc"][0]
        want19 = W[:, 19] - (s[:, 19] - an[:, 19] - (y[:, 19] - y[:, 18]))
        assert rows["reach"] == pytest.approx(want19, abs=1e-15)


def test_a_closed_row_sequence_has_no_residual():
    a = _a()
    W = np.array([[0.0, 0.0], [2.0, 1.0]])
    s = np.array([[0.0, 0.0], [3.0, 1.0]])
    an = np.array([[0.0, 0.0], [0.5, 0.5]])
    y = np.array([[0.0, 0.0], [0.5, 0.0]])                                # 0.5 from row 0 to row 1; nothing through row 1's far face
    out = a.row_closure(W, s, an, y, np.zeros(2))
    assert out == pytest.approx(np.zeros((2, 2)), abs=1e-15)


# ---- §3.1: the domain budget and the control volumes --------------------------------------------------------------------------
def test_the_domain_budget_on_a_synthetic_partition():
    a, r = _a(), _r()
    b = r.domain_budget(dict(soil=1.0, network=0.25, top_cells=0.125, sealed=0.0, pond=0.0625, pending=0.03125), outflow=0.5, rain=2.0)
    assert b["resid"] == pytest.approx(2.0 - 1.96875)
    cv = a.rep_cvs(b, fill_P=0.25 + 0.125 + 0.03125 + 0.03125, pond_fill=0.03125, Q=0.25, A=0.375, T=0.25 + 0.125 + 0.03125 + 0.03125 + 0.375 + 0.25,
                   rain_top=0.125, net_resid=0.0)
    assert cv["soil"]["resid"] == pytest.approx(b["resid"], abs=1e-15)    # the host's residual is the soil CV's, by identity
    assert cv["fill_system"]["resid"] == 0.0 and cv["L"] == pytest.approx(cv["T"] - 0.125)


# ---- §2.6: readability ----------------------------------------------------------------------------------------------------------
def test_readability_terms_and_category():
    a = _a()
    x = a.readability(10.0, dict(R1=9.0, R2=9.5, R3=8.0), recon=0.1, bracket="n/a: endpoint", cons=0.5)
    assert x["delta"] == 2.0 and x["state"] == dict(max_R1=1.0, R3_R2=1.5) and x["terms"]["state"] == 1.5
    assert x["category"] == "sensitive on state"
    y = a.readability(10.0, dict(R1=8.0, R2=8.1, R3=8.05), recon=0.5, bracket=0.2, cons=0.7)
    assert y["category"] == "sensitive on conservation"                   # 0.7 > 1.95 / 3
    z = a.readability(10.0, dict(R1=8.0, R2=8.0, R3=8.0), recon="n/a: metered", bracket="n/a: endpoint", cons=0.1)
    assert z["category"] == "readable" and set(z["terms"]) == {"state", "reconstruction", "bracketing", "conservation"}
    u = a.readability(None, dict(R1=8.0, R2=8.0, R3=8.0), recon=None, bracket=None, cons=None)
    assert u["category"].startswith("undefined")
    v = a.readability(0.3, dict(R1=0.2, R2=None, R3=0.25), recon=0.0, bracket=0.0, cons="n/a: time")
    assert math.isinf(v["terms"]["state"]) and v["category"] == "sensitive on state"
    w_ = a.readability(float("inf"), dict(R1=0.2, R2=0.2, R3=0.2), recon=0.0, bracket=0.0, cons="n/a: time")
    assert w_["category"].startswith("undefined")


# ---- §2.5: the face map --------------------------------------------------------------------------------------------------------
def test_the_face_map_area_identities():
    a = _a()
    w, D, L = 0.25, 0.3125, 0.2
    fm = a.FACE_MAP
    ids = [f["id"] for f in fm]
    assert len(ids) == len(set(ids))
    side = sum(f["area"] for f in fm if f["face"] == "side")
    bottom = sum(f["area"] for f in fm if f["face"] == "bottom")
    assert side == pytest.approx(2 * D * L, rel=1e-15) and bottom == pytest.approx(w * L, rel=1e-15)
    assert (2 * D + w) * L == pytest.approx(side + bottom, rel=1e-15)
    assert sum(f["area"] for f in fm if f["face"] == "top") == pytest.approx(w * L, rel=1e-15)
    for kind in ("up", "down"):
        for rows in a.FACE_ROW_GROUPS[kind]:
            assert sum(f["area"] for f in fm if f["face"] == kind and f["rows"] == rows) == pytest.approx(w * D, rel=1e-15)
    chk = a.face_checks(fm)
    assert chk["pass_"], chk


def test_the_face_map_candidate_has_one_owner_per_face():
    a = _a()
    for f in a.FACE_MAP:
        c = f["candidate"]
        assert ("owner" in c) != ("one_of" in c), f["id"]
        if "one_of" in c:
            assert len(c["one_of"]) >= 2 and c["exclusive"] is True
        assert f["status"] in ("once", "twice", "not at all", "no flow on both")
        assert (f["status"] == "twice") == (len(f["rep_owners"]) == 2)
        assert (f["status"] == "once") == (len(f["rep_owners"]) == 1)
    bad = [dict(f, candidate=dict(owner=("a", "b"))) for f in a.FACE_MAP[:1]]
    assert not a.face_checks(bad + a.FACE_MAP[1:])["pass_"]


def test_the_face_map_findings():
    a = _a()
    f = a.face_findings(a.FACE_MAP)
    assert set(f) == {"twice", "misplaced", "external", "absent"}
    assert {"side_xm_L47", "side_xp_L47"} <= set(f["twice"])
    assert "bottom" in f["misplaced"] and f["absent"] == []
    assert a.P9_PREDICTED == dict(twice=["side_xm_L47", "side_xp_L47"], misplaced=["bottom"], external=["down_band_row18", "down_L47_row18"],
                                  absent=[])


# ---- helpers: the deep comparison A-I1 uses -----------------------------------------------------------------------------------
def test_deep_diff():
    a = _a()
    x = dict(a=[1.0, 2.0, dict(b=3.0)], ev=dict(onset=[0.1, None]), s="x", f=True)
    y = dict(a=[1.0, 2.0 + 1e-13, dict(b=3.0)], ev=dict(onset=[0.1, None]), s="x", f=True)
    d = a.deep_diff(x, y, exact=("ev",))
    assert d["max_abs"] == pytest.approx(1e-13, rel=1e-3) and not d["mismatch"]
    y2 = dict(y, ev=dict(onset=[0.1 + 1e-15, None]))
    assert a.deep_diff(x, y2, exact=("ev",))["mismatch"]
    assert a.deep_diff(x, dict(y, s="z"))["mismatch"] and a.deep_diff(x, dict(y, a=[1.0]))["mismatch"]
    assert a.deep_diff({"0.5": 1.0}, {"0.5": 1.0, "0.6": 2.0})["mismatch"]


# ---- §3.4: the contract reading ------------------------------------------------------------------------------------------------
def test_the_contract_reading():
    a = _a()
    ok = dict(terms=[dict(id="x", rep=1.0, res=2.0), dict(id="y", rep="absent: none on that side", res=0.5)],
              budgets=[dict(cv="domain", side="rep", resid=0.1), dict(cv="domain", side="res", resid=-0.1)],
              compared=[dict(id="x", readability=dict(terms=dict(state=0.1, reconstruction="n/a: m", bracketing="n/a: e", conservation=0.2)))])
    assert a.contract_reading(ok) == ("complete", [])
    bad = dict(ok, terms=ok["terms"] + [dict(id="z", rep=None, res=1.0)], budgets=ok["budgets"] + [dict(cv="soil", side="res", resid=float("nan"))])
    reading, lst = a.contract_reading(bad)
    assert reading == "incomplete" and set(lst) == {"term z (rep)", "budget soil (res)"}
    miss = dict(ok, compared=[dict(id="x", readability=dict(terms=dict(state=0.1, reconstruction=0.0, bracketing=0.0)))])
    assert a.contract_reading(miss) == ("incomplete", ["readability x"])


# ---- end to end: the represented reader on K_fo, a fake resolved run, the comparison and the contract ----------------------------
W4B2R = os.path.expanduser("~/parflow-runs/w4b2r")


class _FakeRun:
    """A resolved run whose fill columns are hydrostatic at a level h(t) (rising to 0.1 m at t_a, then falling), with a top
    inflow into the fill strip so every frame after the first carries a velocity field."""
    name, dx, dy, dz = "fake", DX, DY, DZ

    def __init__(self, times, scale=1.0):
        self.times, self.scale = list(times), scale

    def level(self, t):
        from w4b2r import T_A
        return self.scale * (0.1 * min(t / T_A, 1.0) if t <= T_A else max(0.1 * (1.0 - (t - T_A) / 0.1), -0.05))

    def index(self):
        return [("storm", i, t) for i, t in enumerate(self.times)]

    def geom(self):
        return _geom()

    def frame(self, ph_, i):
        h = self.level(self.times[i])
        P = _column([h - z for z in ZC])
        vx, vy, vz = _vel0()
        if i > 0:
            vz[48, :, 22:26] = -0.01
            vy[:, NY, :] = 1e-4
        return dict(press=P, satur=np.where(P >= 0, 1.0, 0.5), velx=vx, vely=vy, velz=vz)


@pytest.mark.skipif(not (os.path.exists(os.path.join(K_FO, "coupled.npz")) and os.path.exists(os.path.join(W4B2R, "W4b2r_review.json"))),
                    reason="W4b-2c's K_fo or W4b-2r's review archive is not on this machine")
def test_the_baseline_end_to_end():
    import json
    a, r = _a(), _r()
    C = r.rep_coefficient()
    RV = json.load(open(os.path.join(W4B2R, "W4b2r_review.json")))
    rep = a.rep_baseline(C, dict(represented=RV["budget"]["represented"]))
    assert rep["checks"]["pending_keys"] == list(range(19)) and rep["checks"]["spill_max"] == 0.0 and rep["checks"]["per_row_T_complete"]
    for e in a.ENDPOINTS:
        x = rep["at"][str(e)]
        assert abs(x["cvs"]["fill_system"]["identity"]) <= 1e-12                         # T is the fill system's balance
        assert x["cvs"]["soil"]["resid"] == pytest.approx(x["cvs"]["domain"]["resid"], abs=1e-12)
        assert x["P"] == pytest.approx(x["V"] + x["top"] + x["pond"] + x["pending"] + x["sealed"], abs=1e-15)
        assert x["depth_mm"] == pytest.approx(x["V"] / (C["n_f"] * 0.05) * 1e3, rel=1e-12)
    assert rep["bracket"]["E1"]["onset"] == RV["free_water"]["onset_rows_1mm"]           # the review's actual 1 mm, row by row
    times = sorted(set([0.0, 0.02, 0.05, 0.10, 0.15, 0.20, 0.30, 0.35] + list(a.ENDPOINTS)))
    res = {}
    for k, sc in zip(a.RUN_KEYS, (1.0, 1.01, 0.99)):
        run = _FakeRun(times, sc)
        S, Rc = a.res_frames(run, log=lambda *_: None)
        assert not S["vel_missing"] and Rc["d_reg"].shape == (len(times), NY, 4)
        rb_k = {str(e): dict(resid=0.001, outflow=0.0) for e in a.ENDPOINTS}
        res[k] = a.res_baseline(run, S, Rc, rb_k)
        assert res[k]["recon"]["max_abs_dF_total"] <= 1e-15 and res[k]["recon"]["E1_same"]
        x = res[k]["at"][str(a.T_A)]
        assert x["d_reg_mm"] == pytest.approx(np.full(19, 100.0 * sc), rel=1e-12)
        assert x["W"].shape == (19,) and set(x["reach"]) >= {"W", "closure", "y_in", "y_out"}
    items, reported = a.compared(rep, res, C)
    ids = {it["id"] for it in items}
    assert {"depth_mm", "P", "V_F", "A_net", "gross_out", "gross_in", "T", "L", "depth_mean_mm"} <= ids
    assert {"E1_onset", "E2_onset", "E1_depletion", "E2_depletion", "E1_onset_median", "E2_onset_first"} <= ids
    assert all(set(it["readability"]["terms"]) == set(a.TERMS) for it in items)
    assert len(reported) == len(a.ENDPOINTS)
    ct = r._js(a.contract(C, rep, res, items, a.face_checks(a.FACE_MAP)))
    reading, lst = a.contract_reading(ct)
    assert reading in ("complete", "incomplete") and isinstance(lst, list)


# ---- Codex review 2026-10-15 (record §10): written before the code -----------------------------------------------------------
W4B2A = os.path.expanduser("~/parflow-runs/w4b2a")
INF = float("inf")


def test_the_registered_reader_accepts_an_empty_contract_and_rejects_an_empty_answer():
    a = _a()
    assert a.contract_reading(dict(terms=[], budgets=[], compared=[])) == ("complete", [])      # review §5: the v1 defect, kept
    one = dict(terms=[dict(id="r", rep="absent: x", res=dict(rows_differ=[]))], budgets=[], compared=[])
    assert a.contract_reading(one) == ("incomplete", ["term r (res)"])                           # the registered reading's defect


def test_the_schema_reader_requires_the_declared_terms_budgets_and_coverage():
    a = _a()
    assert a.READER_VERSION == 2
    reading, lst = a.contract_reading_v2(dict(terms=[], budgets=[], compared=[]))
    assert reading == "incomplete"
    assert {f"term {t}: missing" for t in a.CONTRACT_SCHEMA} <= set(lst)
    assert {f"budget {cv} ({side}): missing" for cv, side in a.BUDGET_IDS} <= set(lst)
    assert f"compared: {len(a.expected_compared_ids())} missing" in lst
    assert "face map checks: missing" in lst
    ids = a.expected_compared_ids()
    assert len(ids) == len(a.ENDPOINTS) * 8 * (1 + a.NROW) + 4 * a.NROW + 4 == 1360
    assert f"T@{a.T_A}#None" in ids and "E2_depletion@None#18" in ids and "E1_onset_median@None#None" in ids


def test_the_schema_checks_arrays_and_absences():
    a = _a()
    S = ("arr", (8, 19))
    ok = [[1.0] * 19 for _ in range(8)]
    assert a._check(ok, S) == []
    assert a._check([[1.0] * 19 for _ in range(7)], S) and a._check([], S)                          # a missing array / an empty one
    bad = [list(x) for x in ok]
    bad[3][5] = INF
    assert any("non-finite" in x for x in a._check(bad, S))
    bad[3][5] = None
    assert any("missing value" in x for x in a._check(bad, S))
    bad[3][5] = float("nan")
    assert a._check(bad, S)
    assert a._check(1.5, ("num",)) == [] and a._check(INF, ("num",)) and a._check(None, ("num",)) and a._check(True, ("num",))
    assert a._check("absent: why", ("absent",)) == [] and a._check(None, ("absent",)) and a._check("n/a: x", ("absent",))
    assert a._check(dict(W=ok, x=ok), ("map", dict(W=S))) == [] and a._check(dict(x=ok), ("map", dict(W=S)))
    rec = [dict(W=1.0, y=0.0)] * 8
    assert a._check(rec, ("records", 8, ("W", "y"))) == [] and a._check(rec[:7], ("records", 8, ("W", "y")))
    assert a._check([dict(W=1.0, y=None)] * 8, ("records", 8, ("W", "y")))
    assert a._check(["x", ["a", "b"]], ("faces", 2)) == [] and a._check(["x", []], ("faces", 2)) and a._check(["", "y"], ("faces", 2))


def _events(n=19):
    E = dict(onset=[0.1] * n, depletion=[0.3] * (n - 1) + [None], state_ta=["ponded"] * n, ponded_tb=[False] * (n - 1) + [True],
             label=["depleted"] * (n - 1) + ["ponded at t_b"])
    return dict(E1=dict(E), E2={k: list(v) for k, v in E.items()}, onset_width=[0.0] * n, depletion_width=[0.0] * (n - 1) + [INF])


def test_the_schema_allows_explicitly_censored_events_only():
    a = _a()
    ev = _events()
    assert a._check(ev, ("events",)) == []                                                        # row 18 right-censored, its width open
    for mutate in (lambda e: e["E1"]["depletion"].__setitem__(0, None),                            # 'depleted' without a time
                   lambda e: e["depletion_width"].__setitem__(0, INF),                             # an open width with both ends
                   lambda e: e["depletion_width"].__setitem__(18, 0.0),                            # a closed width with an end missing
                   lambda e: e["E2"]["onset"].__setitem__(4, None),                                # no onset, but ponded at t_a
                   lambda e: e["E2"]["onset"].__setitem__(4, float("nan")),
                   lambda e: e["E1"]["label"].__setitem__(2, "wet"),
                   lambda e: e["E1"].__setitem__("onset", e["E1"]["onset"][:18]),
                   lambda e: e.pop("onset_width")):
        x = _events()
        mutate(x)
        assert a._check(x, ("events",)), mutate
    y = _events()
    y["E1"]["onset"][0], y["E1"]["state_ta"][0], y["E1"]["label"][0], y["E1"]["depletion"][0] = None, "dry", "dry at t_a", None
    y["onset_width"][0] = y["depletion_width"][0] = INF
    assert a._check(y, ("events",)) == []                                                         # an event that does not occur, declared


def _recon_run():
    return dict(max_abs_dF_total=0.1, at_t=0.2, max_abs_dF_row=0.01, n_frames=10, n_frames_differ=0, first_differ=None, last_differ=None,
                E1_same=True, E2_onset_rows_differ=[], E2_depletion_rows_differ=[], E2_columns=[dict(cols_at_E2=2, all4=None)] * 19,
                E1_is_registered=True, fill_closure_matches_GR3=1e-16)


def test_the_schema_allows_an_empty_rows_differ_list_but_not_an_empty_answer_elsewhere():
    a = _a()
    R = {k: _recon_run() for k in a.RUN_KEYS}
    assert a._check(R, ("recon",)) == []                                                          # 'no row differs' is a value
    for k, v in (("E2_onset_rows_differ", [25]), ("E2_columns", []), ("max_abs_dF_total", INF), ("n_frames", 2.5), ("E1_same", None),
                 ("E2_columns", [dict(cols_at_E2=7, all4=0.1)] * 19)):
        x = {q: dict(_recon_run()) for q in a.RUN_KEYS}
        x["R2"][k] = v
        assert a._check(x, ("recon",)), k
    x = {q: dict(_recon_run()) for q in a.RUN_KEYS}
    x["R1"]["n_frames_differ"] = 3                                                                # differing frames without their span
    assert a._check(x, ("recon",))
    x["R1"].update(first_differ=0.1, last_differ=0.3)
    assert a._check(x, ("recon",)) == []
    x = {q: dict(_recon_run()) for q in a.RUN_KEYS}
    del x["R3"]["E1_is_registered"]
    assert a._check(x, ("recon",))
    assert a._check({q: dict(_recon_run()) for q in ("R1", "R2")}, ("recon",))


def test_the_schema_checks_each_compared_item():
    a = _a()
    it = dict(id="P@0.1#3", readability=dict(rep=1.0, res=dict(R1=1.0, R2=1.0, R3=1.1), delta=0.1,
                                              terms=dict(state=0.0, reconstruction="n/a: metered", bracketing="n/a: endpoint", conservation=0.2),
                                              category="sensitive on conservation"))
    assert a._compared_ok(it) == []
    ev = dict(id="E1_depletion@None#3", readability=dict(rep=None, res=dict(R1=0.3, R2=0.3, R3=0.3), delta=None,
                                                         terms=dict(state=0.0, reconstruction=0.0, bracketing=INF, conservation="n/a: time"),
                                                         category="undefined: no finite value on represented"))
    assert a._compared_ok(ev) == []                                                               # an open bracket on an event, declared
    for k, v in (("bracketing", INF), ("conservation", None), ("state", float("nan")), ("reconstruction", "metered")):
        x = dict(it, readability=dict(it["readability"], terms=dict(it["readability"]["terms"], **{k: v})))
        assert a._compared_ok(x), k
    x = dict(it, readability=dict(it["readability"], delta=None))                                 # a missing delta, unexplained
    assert a._compared_ok(x)
    x = dict(it, readability={q: v for q, v in it["readability"].items() if q != "category"})
    assert a._compared_ok(x)
    x = dict(it, readability=dict(it["readability"], terms={q: v for q, v in it["readability"]["terms"].items() if q != "state"}))
    assert a._compared_ok(x)


def test_the_closure_kinds_name_the_identity_and_the_allocations():
    a = _a()
    assert set(a.CLOSURE_KINDS) == set(a.BUDGET_IDS)
    assert a.CLOSURE_KINDS[("fill system", "rep")]["kind"] == "identity"
    assert a.CLOSURE_KINDS[("soil", "rep")]["kind"] == a.CLOSURE_KINDS[("soil", "res")]["kind"] == "allocation"
    assert all(a.CLOSURE_KINDS[k]["kind"] == "metered" for k in (("fill system", "res"), ("outlet reach", "res"), ("domain", "rep"), ("domain", "res")))


@pytest.mark.skipif(not os.path.exists(os.path.join(W4B2A, "W4b2a_A.json")), reason="W4b-2a's archive is not on this machine")
def test_the_schema_reader_on_the_real_contract():
    import copy
    import json
    a = _a()
    ct = json.load(open(os.path.join(W4B2A, "W4b2a_A.json")))["contract"]
    assert a.contract_reading(ct) == ("incomplete", ["term 2.4 the reconstruction (res)"])          # the registered reading, reproduced
    assert a.contract_reading_v2(ct) == ("complete", [])
    term = lambda c, tid: next(t for t in c["terms"] if t["id"] == tid)
    x = copy.deepcopy(ct)
    term(x, "2.2 (b) physical fill water per row")["rep"][3][5] = INF
    r_, lst = a.contract_reading_v2(x)
    assert r_ == "incomplete" and any(m.startswith("term 2.2 (b) physical fill water per row (rep)") for m in lst)
    x = copy.deepcopy(ct)
    x["compared"].pop(17)
    assert a.contract_reading_v2(x) == ("incomplete", ["compared: 1 missing"])
    x = copy.deepcopy(ct)
    term(x, "2.4 the reconstruction")["res"]["R3"]["E2_columns"] = []
    assert a.contract_reading_v2(x)[0] == "incomplete"
    x = copy.deepcopy(ct)
    x["budgets"] = [b for b in x["budgets"] if (b["cv"], b["side"]) != ("soil", "rep")]
    assert a.contract_reading_v2(x) == ("incomplete", ["budget soil (rep): missing"])
    x = copy.deepcopy(ct)
    ev = term(x, "2.4 events and brackets")["rep"]
    j = ev["E1"]["label"].index("depleted")
    ev["E1"]["depletion"][j] = None
    assert a.contract_reading_v2(x)[0] == "incomplete"


def test_the_intake_remainder_absorbs_an_unmetered_inventory_gain():
    """Review §2: a 1 L host-inventory gain with nothing metered reads as 1 L of intake, and the fill identity still closes."""
    a = _a()
    P = np.array([[0.0], [1e-3]])
    out = a.rep_intake(P, np.zeros((1, 1)), np.zeros((1, 1)), np.zeros((1, 1)))
    assert out["T"][0, 0] == pytest.approx(1e-3, abs=1e-18) and out["L"][0, 0] == pytest.approx(1e-3, abs=1e-18)
    b = dict(outflow=0.0, parts=dict(pond=0.0, soil=0.0), rain=0.0, resid=-1e-3)
    cv = a.rep_cvs(b, fill_P=1e-3, pond_fill=0.0, Q=0.0, A=0.0, T=float(out["T_cum"][-1].sum()), rain_top=0.0, net_resid=0.0)
    assert cv["fill_system"]["identity"] == 0.0 and cv["fill_system"]["resid"] == 0.0
    assert cv["soil"]["resid"] == pytest.approx(-1e-3, abs=1e-18)                                  # the allocation puts it in the soil


def test_the_intake_difference_decomposes_into_storage_exit_and_gross_out():
    a = _a()
    rep = dict(P=[0.010, 0.020], Q=0.005, out_books=[0.004, 0.003], in_books=[0.0, -0.001])
    rep["T"] = [0.025, 0.041 - 0.025]                                                              # T = sum P + A + Q = 0.041
    c = 1e-4
    res = dict(W=[0.012, 0.015], y=[0.001, 0.007], a_pos=[0.006, 0.004], cvs=dict(fill_system=dict(resid=c)))
    res["T"] = [0.02, 0.012 + 0.015 + 0.010 + 0.007 - c - 0.02]                                     # T = W + out + y_last - c
    d = a.t_decomposition(rep, res)
    assert d["rep_P_plus_Q"] == pytest.approx(0.035) and d["res_W_plus_y_last"] == pytest.approx(0.034)
    assert d["gross_out_diff"] == pytest.approx(-0.003) and d["rep_gross_in"] == pytest.approx(-0.001) and d["res_closure"] == c
    assert d["T_diff"] == pytest.approx(0.041 - (0.044 - c), abs=1e-15)
    assert abs(d["identity"]) <= 1e-15


def test_the_semantic_flags():
    a = _a()
    for q in ("P",):
        assert a.semantics(q, None)["comparability"].startswith("declared inventories")
    for q in ("T", "L"):
        assert a.semantics(q, 3)["comparability"].startswith("provisional")
    for q in ("A_net", "gross_out", "gross_in"):
        assert a.semantics(q, None)["comparability"].startswith("not like-for-like")
    for q in ("depth_mm", "depth_mean_mm", "V_F"):
        assert a.semantics(q, None)["comparability"].startswith("each side's own functional")
    for q in ("E1_onset", "E2_depletion", "E1_onset_median"):
        assert a.semantics(q, None)["comparability"].startswith("declared numerical observables")
    assert "host part" in a.semantics("P", 4)["qualification"] and "screening allocation" in a.semantics("P", None)["qualification"]
    assert "sampling" in a.semantics("E1_onset", 2)["qualification"]
    assert all(a.semantics(q, j)["qualification"].startswith("unqualified") for q in ("P", "T", "E1_onset") for j in (None, 0))
    with pytest.raises(KeyError):
        a.semantics("Z", None)


def test_the_face_interfaces_deduplicate_the_up_and_down_classes():
    a = _a()
    fi = a.face_interfaces(a.FACE_MAP)
    classes = [c for x in fi for c in x["classes"]]
    assert sorted(classes) == sorted(f["id"] for f in a.FACE_MAP)                                 # every class once
    assert len(fi) == 11
    two = sorted(x["interface"] for x in fi if x["geometric_owners"] == 2)
    assert len(two) == 5
    band = next(x for x in fi if set(x["classes"]) == {"up_band", "down_band"})
    l47 = next(x for x in fi if set(x["classes"]) == {"up_L47", "down_L47"})
    assert band["geometric_owners"] == l47["geometric_owners"] == 2 and band["rows"] == "j | j+1, j = 0-17"
    toe = next(x for x in fi if x["classes"] == ["down_L47_row18"])
    assert toe["geometric_owners"] == 2
    assert next(x for x in fi if x["classes"] == ["down_band_row18"])["geometric_owners"] == 1


def test_the_onset_ordering_allows_each_sides_sampling_interval():
    a = _a()
    g = a.order_gap([0.10, 0.12, None, 0.11], 0.0035, [0.13, 0.121, 0.2, 0.1105], 0.0007)
    assert g["gap"][0] == pytest.approx(0.13 - 0.0007 - 0.10) and g["gap"][1] == pytest.approx(0.121 - 0.0007 - 0.12)
    assert g["gap"][2] is None and g["gap"][3] == pytest.approx(0.1105 - 0.0007 - 0.11)
    assert g["ordered"] == [0, 1] and g["not_ordered"] == [3] and g["not_observed"] == [2]
    assert g["min_gap"] == pytest.approx(0.1105 - 0.0007 - 0.11)


def test_the_depletion_ordering_reads_right_censoring():
    a = _a()
    rep = [0.33, None, None, 0.30, None, 0.31]
    lab_rep = ["depleted", "ponded at t_b", "ponded at t_b", "depleted", "dry at t_a", "depleted"]
    res = [0.29, 0.30, None, 0.305, 0.2, 0.3098]
    lab_res = ["depleted", "depleted", "ponded at t_b", "depleted", "depleted", "depleted"]
    o = a.depletion_order(rep, lab_rep, [0.02, None, None, 0.02, None, 0.0005], res, lab_res, 0.0007)
    assert o == ["rep later", "rep later (rep right-censored at t_b)", "both right-censored", "rep earlier", "no event on rep",
                 "overlapping intervals"]


def test_the_layer47_share_of_the_contact_area():
    a = _a()
    D, w = 0.3125, 0.25
    assert a.wet_share_L47(1.0) == pytest.approx(2 * 0.0625 / (2 * D + w), rel=1e-15)
    assert a.wet_share_L47(0.85) == 0.0 and a.wet_share_L47(0.0) == 0.0
    wet = (2 * 0.28 + w) / (2 * D + w)
    assert a.wet_share_L47(wet) == pytest.approx(2 * 0.03 / (2 * 0.28 + w), rel=1e-12)
