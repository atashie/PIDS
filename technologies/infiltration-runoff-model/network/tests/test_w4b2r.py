"""W4b-2r (prereg docs/plans/2026-10-14-W4b-2r-resolved-first-wetting-prereg.md §3.1, §7 deviation 1): the resolved meters on
synthetic fields with known answers, the resolved reader on a fake run directory, the comparison arithmetic on hand-built pairs,
and the represented readers against W4b-2c's K_fo archive (G-K1 - G-K6; skipped when the archive is absent). No ParFlow.

Written before the code."""
import json
import os

import numpy as np
import pytest

from test_w4b_extensions import _ladder                                  # noqa: E402

NZ, NY, NX = 48, 20, 48
DX, DY, DZ = 0.0625, 0.2, 0.0625
SHAPE = (NZ, NY, NX)
AX, AZ, AY = DY * DZ, DX * DY, DX * DZ                                   # x-, z- and y-face areas
K_FO = os.path.expanduser("~/parflow-runs/w4b2c/K_fo")


def _r():
    _ladder()
    import w4b2r
    return w4b2r


def _geom(por=0.43, ss=0.0):
    return dict(dx=DX, dy=DY, dz=DZ, dzs=np.ones(NZ), por=np.full(SHAPE, por), ss=np.full(SHAPE, ss), vol=np.full(SHAPE, DX * DY * DZ))


def _vel0():
    return np.zeros((NZ, NY, NX + 1)), np.zeros((NZ, NY + 1, NX)), np.zeros((NZ + 1, NY, NX))


def _state(p=-150.0, s=0.5):
    return np.full(SHAPE, p), np.full(SHAPE, s)


# ---- the constants the prereg fixes ------------------------------------------------------------------------------------------
def test_registered_constants():
    r = _r()
    assert (r.FILL_C0, r.FILL_C1, r.FILL_K0, r.FILL_K1, r.NROW, r.OUTLET_ROW) == (22, 25, 43, 47, 19, 19)
    assert r.BINS == ("L47", "L46", "L45", "L44", "L43", "bottom")
    assert r.BIN_DEPTH == (0.03125, 0.09375, 0.15625, 0.21875, 0.28125, 0.3125)
    assert r.N_F == pytest.approx(0.384999, abs=5e-7)
    assert r.V_THR == pytest.approx(r.N_F * 0.25 * 0.2 * 1e-3, rel=1e-15)
    assert r.V_THR == pytest.approx(1.925e-5, rel=1e-3)
    assert (r.T_A, r.T_B) == pytest.approx((0.249984, 0.374982), abs=1e-12)
    assert r.ENDPOINTS == pytest.approx((0.083328, 0.124992, 0.166656, 0.20832, 0.249984, 0.29165, 0.333316, 0.374982), abs=1e-12)
    assert r.REC_DUR == 0.124998


def test_run_environments_and_tags():
    r = _r()
    e1, e2, e3 = (r.run_env(k) for k in ("R1", "R2", "R3"))
    for e in (e1, e2, e3):
        assert (e["PF_STORM_DUR"], e["PF_REC_DUR"], e["PF_SUBSTEPS"], e["OMP_NUM_THREADS"]) == ("0.249984", "0.124998", "20", "1")
        assert (e["PF_SCENARIOS"], e["PF_FREE_OUTLET"], e["PF_TOE_DROP"], e["PF_IC_PSI"], e["PF_DOMAIN_H"]) == ("loam", "1", "0.35", "-150", "3")
    assert (e1["PF_FRAME_MULT"], e2["PF_FRAME_MULT"], e3["PF_FRAME_MULT"]) == ("9", "18", "9")
    assert "PF_TOL" not in e1 and "PF_TOL" not in e2 and e3["PF_TOL"] == "1e-8"
    base = "loam_feat_w0.3_td0.3_fo_toe0.35_ic-150_sd0.249984_rd0.124998"
    assert r.run_tag("R1") == base + "_fm9_h3_g48x20x48"
    assert r.run_tag("R2") == base + "_fm18_h3_g48x20x48"
    assert r.run_tag("R3") == base + "_tol1e-8_fm9_h3_g48x20x48"


# ---- the resolved meters on synthetic fields -------------------------------------------------------------------------------
def test_face_volumes_by_wall_layer_and_row_match_a_brute_force_sum():
    r = _r()
    rng = np.random.default_rng(7)
    vx, vy, vz = rng.normal(size=(NZ, NY, NX + 1)), rng.normal(size=(NZ, NY + 1, NX)), rng.normal(size=(NZ + 1, NY, NX))
    m = r.frame_meter(*_state(), vx, vy, vz, _geom())
    for j in range(20):
        for b, k in enumerate((47, 46, 45, 44, 43)):
            lo, hi = -vx[k, j, 22] * AX, vx[k, j, 26] * AX
            assert m["q_net"][j, b] == pytest.approx(lo + hi, abs=1e-14)
            assert m["q_pos"][j, b] == pytest.approx(max(lo, 0) + max(hi, 0), abs=1e-14)
            assert m["q_neg"][j, b] == pytest.approx(min(lo, 0) + min(hi, 0), abs=1e-14)
        bot = [-vz[43, j, c] * AZ for c in range(22, 26)]
        assert m["q_net"][j, 5] == pytest.approx(sum(bot), abs=1e-14)
        assert m["q_pos"][j, 5] == pytest.approx(sum(max(x, 0) for x in bot), abs=1e-14)
        assert m["q_neg"][j, 5] == pytest.approx(sum(min(x, 0) for x in bot), abs=1e-14)
        assert m["top_in"][j] == pytest.approx(sum(-vz[48, j, c] * AZ for c in range(22, 26)), abs=1e-14)
        assert m["in47"][j] == pytest.approx(sum(-vz[47, j, c] * AZ for c in range(22, 26)), abs=1e-14)
        assert m["y"][j] == pytest.approx(sum(vy[k, j + 1, c] * AY for k in range(43, 48) for c in range(22, 26)), abs=1e-13)
    assert m["y0_fill"] == pytest.approx(sum(vy[k, 0, c] * AY for k in range(43, 48) for c in range(22, 26)), abs=1e-13)
    assert m["y_band18"] == pytest.approx(sum(vy[k, 19, c] * AY for k in range(43, 47) for c in range(22, 26)), abs=1e-13)
    assert m["y0_band"] == pytest.approx(sum(vy[k, 0, c] * AY for k in range(43, 47) for c in range(22, 26)), abs=1e-13)
    assert m["y18_all"] == pytest.approx(sum(vy[k, 19, c] * AY for k in range(48) for c in range(22, 26)), abs=1e-12)
    assert m["vel_any"] is True


def test_a_uniform_flux_through_the_box():
    r = _r()
    vx, vy, vz = _vel0()
    vx[:] = 0.7                                                          # +x everywhere: in at the low side, out at the high side
    vy[:] = 0.3
    vz[:] = -0.2                                                         # downward: out through the bottom, in at the top
    m = r.frame_meter(*_state(), vx, vy, vz, _geom())
    np.testing.assert_allclose(m["q_net"][:, :5], 0.0, atol=1e-15)
    np.testing.assert_allclose(m["q_pos"][:, :5], 0.7 * AX, rtol=1e-14)
    np.testing.assert_allclose(m["q_neg"][:, :5], -0.7 * AX, rtol=1e-14)
    np.testing.assert_allclose(m["q_net"][:, 5], 4 * 0.2 * AZ, rtol=1e-14)
    np.testing.assert_allclose(m["top_in"], 4 * 0.2 * AZ, rtol=1e-14)
    np.testing.assert_allclose(m["y"], 20 * 0.3 * AY, rtol=1e-14)


def test_no_velocity_field_is_flagged():
    r = _r()
    assert r.frame_meter(*_state(), *_vel0(), _geom())["vel_any"] is False


def test_the_sign_split_is_per_face_cell():
    r = _r()
    vx, vy, vz = _vel0()
    vx[45, 3, 22] = 1.0                                                  # low side: flux +x = INTO the fill (-AX)
    vx[45, 3, 26] = 1.0                                                  # high side: +x = OUT (+AX)
    vz[43, 3, 22] = -2.0                                                 # downward through the bottom: out
    vz[43, 3, 23] = 1.0                                                  # upward: in
    m = r.frame_meter(*_state(), vx, vy, vz, _geom())
    b45 = r.BINS.index("L45")
    assert (m["q_net"][3, b45], m["q_pos"][3, b45], m["q_neg"][3, b45]) == pytest.approx((0.0, AX, -AX), abs=1e-16)
    assert (m["q_net"][3, 5], m["q_pos"][3, 5], m["q_neg"][3, 5]) == pytest.approx((AZ, 2 * AZ, -AZ), abs=1e-16)
    assert np.count_nonzero(m["q_pos"]) == 2 and np.count_nonzero(m["q_neg"]) == 2


def test_integration_rules_on_a_known_step_series():
    r = _r()
    t = np.array([0.0, 1.0, 3.0, 4.0])
    q = np.array([9.0, 2.0, 4.0, 6.0])
    assert r.cumulate(t, q, "right").tolist() == [0.0, 2.0, 10.0, 16.0]
    q0 = r.frame0(q)
    assert q0.tolist() == [2.0, 2.0, 4.0, 6.0] and q.tolist() == [9.0, 2.0, 4.0, 6.0]
    assert r.cumulate(t, q0, "trap").tolist() == [0.0, 2.0, 8.0, 13.0]
    q2 = np.stack([q, 2 * q, -q], axis=1)
    np.testing.assert_array_equal(r.cumulate(t, q2, "right")[:, 1], 2 * r.cumulate(t, q, "right"))
    with pytest.raises(ValueError):
        r.cumulate(t, q, "left")


def test_free_water_depth_on_a_hydrostatic_column():
    r = _r()
    got = r.free_depth(np.array([-DZ / 2, 0.0, 0.1, 1.0, -1.0, -150.0]), DZ, 0.3125)
    np.testing.assert_allclose(got, [0.0, DZ / 2, 0.1 + DZ / 2, 0.3125, 0.0, 0.0], atol=1e-15)


def _fill_state(r, p_bottom, satur_by_layer):
    Si = 1.0 - r.N_F / 0.43
    p0, s0 = np.full(SHAPE, -150.0), np.full(SHAPE, Si)
    p1, s1 = p0.copy(), s0.copy()
    for k in range(43, 48):
        p1[k, :, 22:26] = p_bottom - (k - 43) * DZ
        s1[k, :, 22:26] = satur_by_layer.get(k, Si)
    return Si, (p0, s0), (p1, s1)


def test_free_water_matrix_water_and_gain_on_a_synthetic_fill():
    r = _r()
    g = _geom(ss=0.0)
    D = 0.3125
    Si, st0, st1 = _fill_state(r, D - DZ / 2, {k: 1.0 for k in range(43, 48)})       # full, hydrostatic from the base
    m0, m1 = r.frame_meter(*st0, *_vel0(), g), r.frame_meter(*st1, *_vel0(), g)
    np.testing.assert_allclose(m0["F"], 0.0, atol=0)
    W = m1["Wc"] - m0["Wc"]
    np.testing.assert_allclose(W, r.N_F * 0.25 * 0.2 * D, rtol=1e-12)
    np.testing.assert_allclose(m1["F"], r.N_F * 0.25 * 0.2 * D, rtol=1e-12)
    np.testing.assert_allclose(W - m1["F"], 0.0, atol=1e-15)                        # G = 0 for a fully saturated fill
    # a capillary profile: free surface 0.1 m above the base, the fringe above it partly saturated
    Si, st0, st1 = _fill_state(r, 0.1 - DZ / 2, {43: 1.0, 44: 1.0, 45: 0.6})
    m0, m1 = r.frame_meter(*st0, *_vel0(), g), r.frame_meter(*st1, *_vel0(), g)
    W = m1["Wc"] - m0["Wc"]
    G = W - m1["F"]
    cell = 4 * DX * DY * DZ
    want_W = 0.43 * ((1.0 - Si) * 2 + (0.6 - Si)) * cell
    np.testing.assert_allclose(W, want_W, rtol=1e-12)
    np.testing.assert_allclose(m1["F"], r.N_F * 0.25 * 0.2 * 0.1, rtol=1e-12)
    np.testing.assert_allclose(G, want_W - r.N_F * 0.25 * 0.2 * 0.1, rtol=1e-10)
    assert (G > 0).all()


def test_storage_carries_the_specific_storage_term_and_the_soil_and_pond_split():
    r = _r()
    g = _geom(ss=1e-4)
    p, s = _state(p=-2.0, s=0.4)
    p[-1, 5, 0] = 0.01                                                   # a pond on a soil top cell
    p[-1, 5, 23] = 0.02                                                  # and on the fill strip
    m = r.frame_meter(p, s, *_vel0(), g)
    cell = DX * DY * DZ
    per = (0.4 * 0.43 + 1e-4 * 0.4 * p) * cell
    fill = np.zeros(SHAPE, bool)
    fill[43:48, :, 22:26] = True
    near = np.zeros(SHAPE, bool)
    near[:, :, 16:32] = True
    assert m["S_soil"] == pytest.approx(per[~fill].sum(), rel=1e-12)
    assert m["S_near"] == pytest.approx(per[near & ~fill].sum(), rel=1e-12)
    np.testing.assert_allclose(m["Wc"], [per[43:48, j, 22:26].sum() for j in range(20)], rtol=1e-12)
    np.testing.assert_allclose(m["Wb"], [per[43:47, j, 22:26].sum() for j in range(20)], rtol=1e-12)
    assert m["pond_strip"] == pytest.approx(0.02 * DX * DY, rel=1e-12)
    assert m["pond_else"] == pytest.approx(0.01 * DX * DY, rel=1e-12)


def test_the_interior_closure_holds_exactly_for_a_conservative_step():
    r = _r()
    g = _geom(ss=0.0)
    p0, s0 = _state(p=-1.0, s=0.5)
    v0 = _vel0()
    vx, vy, vz = _vel0()
    vz[47, 0:19, 22:26] = -0.3                                           # in through the face below layer 47
    vx[44, 0:19, 26] = 0.2                                               # out through a band side
    vz[43, 0:19, 22:26] = -0.05                                          # out through the bottom
    vy[45, 19, 22:26] = 0.4                                              # out to the outlet reach
    vx[44, 19, 26] = 5.0                                                 # row 19 is not in the closure
    vz[47, 19, 22:26] = -9.0
    dt = 0.5
    net = (19 * 4 * 0.3 * AZ - 19 * 0.2 * AX - 19 * 4 * 0.05 * AZ - 4 * 0.4 * AY) * dt
    p1, s1 = p0.copy(), s0.copy()
    s1[45, 5, 23] += net / (0.43 * DX * DY * DZ)
    frames = [r.frame_meter(p0, s0, *v0, g), r.frame_meter(p1, s1, vx, vy, vz, g)]
    c = r.band_closure(np.array([0.0, dt]), frames, rule="right")
    assert c["resid"][-1] == pytest.approx(0.0, abs=1e-15)
    assert c["inflow"][-1] == pytest.approx(19 * 4 * 0.3 * AZ * dt, rel=1e-14)
    s1[45, 5, 23] += 1e-3 / (0.43 * DX * DY * DZ)                       # not conservative: the residual is the excess
    frames[1] = r.frame_meter(p1, s1, vx, vy, vz, g)
    assert r.band_closure(np.array([0.0, dt]), frames, rule="right")["resid"][-1] == pytest.approx(1e-3, rel=1e-9)


# ---- the resolved reader ---------------------------------------------------------------------------------------------------
def _fake_run(tmp, name, storm=0.249984, rec=0.124998, n=360):
    for ph, dur in (("storm", storm), ("rec", rec)):
        with open(os.path.join(tmp, f"{name}_{ph}.out.pftcl"), "w") as f:
            f.write(f'pfset TimingInfo.StopTime "{dur}"\npfset TimingInfo.DumpInterval "{dur / n}"\n')
            for a, v in (("NX", 48), ("NY", 20), ("NZ", 48), ("DX", 0.0625), ("DY", 0.2), ("DZ", 0.0625)):
                f.write(f'pfset ComputationalGrid.{a} "{v}"\n')
        for i in range(n + 1):
            open(os.path.join(tmp, f"{name}_{ph}.out.press.{i:05d}.pfb"), "w").close()


def test_the_reader_takes_the_storm_length_and_frame_times_from_the_runs_keys(tmp_path):
    r = _r()
    _fake_run(str(tmp_path), "x")
    run = r.ResRun(str(tmp_path), "x")
    assert (run.dur["storm"], run.dur["rec"], run.offset["storm"], run.offset["rec"]) == (0.249984, 0.124998, 0.0, 0.249984)
    assert run.nframes == dict(storm=361, rec=361)
    idx = run.index()
    assert len(idx) == 721 and idx[0] == ("storm", 0, 0.0) and idx[361][:2] == ("rec", 1)
    t = np.array([x[2] for x in idx])
    assert (np.diff(t) > 0).all() and abs(t[-1] - 0.374982) <= 1e-12
    hits = r.endpoint_frames(idx)
    assert [hits[e][:2] for e in r.ENDPOINTS] == [("storm", 120), ("storm", 180), ("storm", 240), ("storm", 300), ("storm", 360),
                                                   ("rec", 120), ("rec", 240), ("rec", 360)]
    os.makedirs(tmp_path / "x2")
    _fake_run(str(tmp_path / "x2"), "y", storm=0.6, rec=0.3, n=40)
    run = r.ResRun(str(tmp_path / "x2"), "y")
    assert (run.dur["storm"], run.offset["rec"]) == (0.6, 0.6)
    assert r.endpoint_frames(run.index(), strict=False)[0.083328] is None


# ---- the comparison arithmetic -----------------------------------------------------------------------------------------------
def test_distribution_and_depth_centroid():
    r = _r()
    assert r.distribution(np.array([1.0, 1.0, 0.0]), np.array([0.0, 1.0, 1.0])) == pytest.approx(0.5)
    assert r.distribution(np.array([2.0, 2.0]), np.array([1.0, 1.0])) == pytest.approx(0.0)
    assert r.centroid(np.array([1.0, 0, 0, 0, 0, 1.0])) == pytest.approx((0.03125 + 0.3125) / 2)
    assert r.centroid(np.array([0, 0, 0, 0, 3.0, 0])) == pytest.approx(0.28125)


def test_threshold_events_onset_depletion_and_state():
    r = _r()
    t = np.array([0.0, 1.0, 2.0, 3.0, 4.0, 5.0])
    V = np.array([[0, 0, 2, 2, 0.5, 0.5],
                  [0, 0, 0, 0, 0, 0],
                  [0, 1, 1, 1, 1, 1],
                  [0, 0, 0, 1, 1, 0]], float).T                         # (times, rows)
    ev = r.events(t, V, thr=1.0, t_a=3.0, t_b=5.0)
    assert ev["onset"] == [2.0, None, 1.0, 3.0]
    assert ev["depletion"] == [4.0, None, None, 5.0]
    assert ev["state_ta"] == ["ponded", "dry", "ponded", "ponded"]
    assert ev["ponded_tb"] == [False, False, True, False]
    assert ev["label"] == ["depleted", "dry at t_a", "ponded at t_b", "depleted"]


def test_trench_onsets_with_infinite_rows():
    r = _r()
    on = [None] * 9 + [0.1 + 0.01 * i for i in range(10)]
    t1, th, n = r.trench_onsets(on)
    assert (t1, n) == (0.1, 10) and th == pytest.approx(0.19)
    t1, th, n = r.trench_onsets([None] * 10 + [0.1 + 0.01 * i for i in range(9)])
    assert (t1, th, n) == (0.1, None, 9)
    t1, th, n = r.trench_onsets([0.2] * 19)
    assert (t1, th, n) == (0.2, 0.2, 19)


def test_tolerances_and_readability():
    r = _r()
    assert r.tol_T1(0.1) == pytest.approx(0.013472)
    assert r.tol_T2(0.05) == pytest.approx(0.005)
    assert r.tol_T3(0.01) == pytest.approx(0.002) and r.tol_T3(0.05) == pytest.approx(0.005)
    assert r.tol_T6b(0.30) == pytest.approx(0.10 * (0.30 - 0.249984) + 0.020833)
    assert (r.TOL_T4, r.TOL_T5, r.T6A_MIN, r.T6B_MIN_ROWS, r.A_MIN, r.ONSET_MIN_ROWS) == (0.10, 0.0625, 17, 3, 0.010, 10)
    assert r.readable(sigma=0.001, tol=0.003, rule=None, gr2=True)
    assert r.readable(sigma=0.001, tol=0.003, rule=0.0009, gr2=True)
    assert not r.readable(sigma=0.0011, tol=0.003, rule=None, gr2=True)
    assert not r.readable(sigma=0.001, tol=0.003, rule=0.0011, gr2=True)
    assert not r.readable(sigma=0.0, tol=0.003, rule=0.0, gr2=False)
    assert not r.readable(sigma=None, tol=0.003, rule=0.0, gr2=True)


def test_the_combined_reading():
    r = _r()
    ok = dict(id="T2", e=0.1, readable=True, within=True)
    bad = dict(id="T1a", e=None, readable=True, within=False)
    unr = dict(id="T4", e=0.2, readable=False, within=False)
    assert r.combined([ok]) == ("agrees", [])
    assert r.combined([ok, unr]) == ("unreadable", ["T4@0.2"])
    v, lst = r.combined([ok, unr, bad])
    assert v == "disagrees" and lst == ["T1a"]


# ---- the represented readers against the K_fo archive (G-K1 - G-K6) --------------------------------------------------------
@pytest.mark.skipif(not os.path.exists(os.path.join(K_FO, "coupled.npz")), reason="W4b-2c's K_fo archive is not on this machine")
def test_G_K_the_represented_readers_reproduce_the_archive():
    r = _r()
    gk = r.gk_all()
    for k in ("G-K1", "G-K2", "G-K3", "G-K4", "G-K5a", "G-K5b", "G-K5c", "G-K6"):
        assert gk[k]["pass_"], (k, {x: y for x, y in gk[k].items() if x != "pass_"})


# ---- the comparison, the measured quantities and the scoring, end to end on synthetic inputs (no reading) --------------------
def _synthetic_S(r):
    """Frames at 0, the represented onset and the endpoints; the fill's bottom heads rise row by row, rows 0-2 drain after t_a."""
    t = np.array(sorted({0.0, 0.05, r.T_ON_REP, *r.ENDPOINTS}))
    g = _geom(ss=1e-6)
    rng = np.random.default_rng(3)
    frames = []
    for n, tt in enumerate(t):
        p, s = np.full(SHAPE, -2.0), np.full(SHAPE, 0.3)
        for j in range(20):
            p[43, j, 22:26] = -0.05 + 0.6 * tt - 0.004 * j - (2.5 * max(tt - r.T_A, 0.0) if j < 3 else 0.0)
        vel = _vel0() if n == 0 else tuple(rng.normal(scale=1e-3, size=x.shape) for x in _vel0())
        if n:
            vel[0][43:48, :, 26] = 1.0                                   # out through the high side: A_res above T2's 10 L floor
        frames.append(r.frame_meter(p, s, *vel, g))
    return dict(t=t, idx=None, M=r._stack(frames), vel_missing=[])


def _synthetic_rep(r, t):
    V = np.zeros((t.size, 19))
    for n, tt in enumerate(t):
        V[n] = max(tt - 0.1, 0.0) * 0.1
        if tt > r.T_A + 0.05:
            V[n, :3] = 0.0
    ev = r.events(t, V, r.V_THR, r.T_A, r.T_B)
    at = {e: dict(V_tot=float(V[int(np.flatnonzero(np.abs(t - e) <= 1e-9)[0])].sum()), A=0.2 * e, I=0.3 * e, Q=0.0, Roff=0.0,
                  a=[0.2 * e / 19] * 19, a_pos_bins=[0, 0, 0, 0.1 * e, 0.1 * e, 0], a_neg_bins=[0.0] * 6, top_gain=0.001, dS_soil=0.5 * e,
                  dS_near=0.1 * e, pond_top=0.0, pond_else=0.0) for e in r.ENDPOINTS}
    return dict(at=at, events=ev, events_gt0=r.events(t, V, 1e-12, r.T_A, r.T_B), onsets=r.trench_onsets(ev["onset"]))


def test_the_comparison_runs_end_to_end_on_synthetic_inputs():
    r = _r()
    S = _synthetic_S(r)
    Q = r._res_quantities(S)
    rep = _synthetic_rep(r, S["t"])
    cmp_ = r.compare(dict(R1=Q, R2=Q, R3=Q), rep)
    ids = {it["id"] for it in cmp_["items"]}
    assert {"T1a", "T1b", "T2", "T3", "T4", "T5", "T6a", "T6b"} <= ids and cmp_["T6b"]["exercised"]
    assert cmp_["reading"] in ("agrees", "disagrees", "unreadable")
    assert all(it["sigma"] in (0.0, 0) for it in cmp_["items"] if "sigma" in it and it["id"] != "T6a")
    cmp2 = r.compare(dict(R1=Q, R2=None, R3=Q), rep)
    assert all(not it["readable"] for it in cmp2["items"] if it.get("defined", True))
    meas = r.measured(dict(R1=Q), rep, extractor=dict(edge={str(e): 0.0 for e in r.ENDPOINTS}), banked=None)
    E = json.loads(json.dumps(r.e_record({"pass_": True}, {}, dict(R1=Q, R2=Q, R3=Q), rep, cmp_, meas, 12.0)))
    P = r.score_predictions(dict(all_pass=True, gk_pass=True), dict(runs={k: dict(complete=True, wall_s=60.0) for k in ("R1", "R2", "R3")}), E)
    assert sorted(P) == sorted(f"P{i}" for i in range(1, 14))
    assert all(isinstance(v["hit"], bool) for v in P.values())


@pytest.mark.skipif(not os.path.exists(os.path.join(K_FO, "coupled.npz")), reason="W4b-2c's K_fo archive is not on this machine")
def test_rep_at_reproduces_the_archived_integrals():
    r = _r()
    X = r.rep_at()
    K = json.load(open(r.K_JSON))
    for e in r.ENDPOINTS:
        a = X["at"][e]
        for q in ("A", "I", "Q", "Roff", "V_tot"):
            assert abs(a[q] - K["integrated"][str(e)][q]) <= 1e-12, (e, q)
        assert abs(sum(a["a"]) - a["A"]) <= 1e-12 and abs(sum(a["s"]) - a["I"]) <= 1e-12
        assert abs(sum(a["a_pos_bins"]) + sum(a["a_neg_bins"]) - a["A"]) <= 1e-9 * max(a["A"], 1e-12)
        assert a["a_pos_bins"][0] == 0.0 and a["a_pos_bins"][5] == 0.0
    assert len(X["events"]["onset"]) == 19 and X["onsets"][2] <= 19


# ---- the Codex review of 2026-10-14 (record §12): written before the code ---------------------------------------------------
def test_the_represented_coefficient_is_the_constructed_channels():
    """§12.1: the represented channel's n_f is S_eff / (w D L_total) after M26's C_top, not the fill's drainable porosity."""
    r = _r()
    import w4b2 as w2
    import w4b_ladder as w
    C = r.rep_coefficient()
    psi, cfg, S_eff, kw = w2.v4_kw("loam", "dry", "rc_fo", "L1")
    out = w.chain(cfg, "rc_fo", S_eff, profile=kw["profile"])
    assert all(s.n_f == C["n_f"] for s in out[0].segments)
    assert C["n_f"] == out[6]["n_f_eff"] and C["S_eff"] == S_eff
    assert C["n_f"] == pytest.approx(C["S_eff"] / (0.25 * 0.3125 * 3.8), rel=1e-15)
    assert C["n_f"] == pytest.approx(0.3166698204, abs=1e-10)
    assert C["ratio"] == pytest.approx(0.8225210473, abs=1e-10)
    assert C["n_f_fill"] == r.N_F and C["n_f"] != r.N_F                 # the registered constant is the fill's
    assert C["V_thr"] == pytest.approx(C["n_f"] * 0.25 * 0.2 * 1e-3, rel=1e-15)
    assert C["thr_mm_registered"] == pytest.approx(1.21577, abs=1e-5)  # the registered V_thr in represented depth


@pytest.mark.skipif(not os.path.exists(os.path.join(K_FO, "coupled.npz")), reason="W4b-2c's K_fo archive is not on this machine")
def test_the_represented_coefficient_against_the_archived_run():
    r = _r()
    C = r.rep_coefficient()
    K = json.load(open(r.K_JSON))
    assert abs(C["V_max_total"] - K["coupled"]["V_max_total_m3"]) <= 1e-15
    assert C["check"]["pass_"]


def test_the_directional_split_comes_before_the_temporal_sum():
    """§12.6: +1 then -1 on one face is 1 out and 1 in, not 0 and 0 (the reader at 49b842a summed first)."""
    r = _r()
    place = np.zeros((3, 2, 4))
    place[0, 0, 3], place[1, 0, 3], place[2, 0, 3] = 1.0, -1.0, 0.5
    place[0, 1, 0] = 2.0
    pos, neg = r.directional_place(place, 2)
    assert pos[0, 3] == 1.0 and neg[0, 3] == -1.0 and pos[1, 0] == 2.0 and neg[1, 0] == 0.0
    s = place[:2].sum(axis=0)
    assert np.maximum(s, 0.0)[0, 3] == 0.0 and np.minimum(s, 0.0)[0, 3] == 0.0          # the old order loses the reversal
    pos3, neg3 = r.directional_place(place, 3)
    assert pos3[0, 3] == 1.5 and neg3[0, 3] == -1.0
    b = r.layer_bins(pos)
    assert b.shape == (2, 6) and b[0, r.BINS.index("L43")] == 0.0 and b[0, r.BINS.index("L46")] == 1.0
    assert b[1, r.BINS.index("L43")] == 2.0 and b[:, r.BINS.index("bottom")].sum() == 0.0 and b[:, r.BINS.index("L47")].sum() == 0.0
    # within a chunk: the booked march's directional books (wet_in into the soil, wet_out and the dry part out of it)
    w_in = np.array([[1.0, 0.0], [0.5, 0.0]])
    w_out = np.array([[1.0, 0.0], [0.0, 0.0]])
    G = np.array([[0.0, 0.25], [0.0, 0.0]])
    out_, in_ = r.directional_books(w_in, w_out, G, 2)
    assert list(out_) == [1.5, 0.0] and list(in_) == [-1.0, -0.25]
    out1, in1 = r.directional_books(w_in, w_out, G, 1)
    assert list(out1) == [1.0, 0.0] and list(in1) == [-1.0, -0.25]


@pytest.mark.skipif(not os.path.exists(os.path.join(K_FO, "coupled.npz")), reason="W4b-2c's K_fo archive is not on this machine")
def test_the_directional_reader_on_the_archive():
    """K_fo is one-directional: the fixed reader reproduces the registered bins; the books close on the net exchange."""
    r = _r()
    X = r.rep_at()
    ej = os.path.join(r.OUT, "W4b2r_E.json")
    E = json.load(open(ej)) if os.path.exists(ej) else None
    for e in r.ENDPOINTS:
        a = X["at"][e]
        if E is not None:
            reg = E["represented"]["at"][str(e)]
            assert a["a_pos_bins"] == pytest.approx(reg["a_pos_bins"], abs=1e-18)
            assert a["a_neg_bins"] == pytest.approx(reg["a_neg_bins"], abs=1e-18)
        assert abs(sum(a["a_pos_sub"]) + sum(a["a_neg_sub"]) - a["A"]) <= 1e-12 * max(abs(a["A"]), 1e-12)
        assert sum(a["a_neg_sub"]) == 0.0 and sum(a["a_neg_bins"]) == 0.0


def test_the_pressure_zero_crossing_depth():
    """§12.4: on a hydrostatic column the crossing equals the registered bottom extrapolation; an unsaturated bottom falls back
    to it; a column saturated to the top is capped at D."""
    r = _r()
    dz = np.full(5, 0.0625)
    zc = np.cumsum(dz) - 0.5 * dz
    p = 0.2 - zc
    assert r.zero_crossing_depth(p, zc, 0.3125) == pytest.approx(0.2, abs=1e-15)
    assert r.free_depth(p[0], dz[0], 0.3125) == pytest.approx(0.2, abs=1e-15)
    p2 = np.array([-0.01, -0.05, -0.1, -0.15, -0.2])
    assert r.zero_crossing_depth(p2, zc, 0.3125) == float(r.free_depth(p2[0], dz[0], 0.3125))
    p3 = 0.5 - zc
    assert r.zero_crossing_depth(p3, zc, 0.3125) == 0.3125
    p4 = np.array([0.1, 0.03, -0.02, -0.08, -0.14])                     # non-hydrostatic: the crossing between layers 1 and 2
    assert r.zero_crossing_depth(p4, zc, 0.3125) == pytest.approx(zc[1] + 0.03 / 0.05 * 0.0625, abs=1e-15)
    sp = r.head_spread(np.stack([p, p4], axis=1)[:, :, None], zc)
    assert sp.shape == (2, 1) and sp[0, 0] == pytest.approx(0.0, abs=1e-15) and sp[1, 0] > 0.0


def test_the_delivery_prefix_lead():
    """§12.5: the soil's cumulative uptake under a wall profile against the network's uniform delivery."""
    r = _r()
    L = r.prefix_lead(q=np.array([2.0, 1.0, 0.0]), sc=1.0, h=np.ones(3), inflow=1.0)
    assert L["lead"] == pytest.approx([1.0, 1.0, 0.0]) and L["max"] == 1.0 and L["at"] == 1.0 and L["end"] == 0.0


def test_the_domain_budget_residual():
    r = _r()
    b = r.domain_budget(dict(soil=1.0, network=0.25, pond=0.125), outflow=0.5, rain=2.0)
    assert b["accounted"] == 1.875 and b["resid"] == 0.125
