"""W4b-2g (prereg docs/plans/2026-11-19-W4b-2g-pond-wait-prereg.md, amended §10 and §11): the driver `parflow/cases/w4b2g.py` -- the
m-piece readers (the deck gate generalized from W4b-2u's, equal to it at one and two pieces on the archives; the meter aggregation of m
pieces; the booked native runs from the piece rows), I1's piece checks, I2's signed progress over frozen populations (§10-6), I0's meter
normalization (§11-3), the decision and P1-P6's table (§11-5), the arm records and calls, the remaining-allowance deadline (§10-9,
§11-6), the stage order (§10-8), and read-only integrations on the archives (the frozen populations reproduce RD-P). No ParFlow.
Written before the code."""
import copy
import sys
import json
import os

import numpy as np
import pytest

from test_w4b_extensions import _ladder                                  # noqa: E402

quiet = lambda *a, **k: None                                             # noqa: E731
SRC_U = os.path.expanduser("~/parflow-runs/w4b2u")
SRC_D = os.path.expanduser("~/parflow-runs/w4b2d")


def _g():
    _ladder()
    import w4b2g
    return w4b2g


def _rows(spec):
    return [dict(key=list(k_), d=float(d_), b=float(b_), over_b=abs(d_) / b_) for k_, (d_, b_) in spec.items()]


# ==== the m-piece readers (§10-5) ==========================================================================================================
def _deck_inputs(g, wd, arm_like, durs):
    u = g.u
    recs = u.booked_native(wd, arm_like, durs)
    decks = u._decks_of(wd)
    _zr, rrows = u.q._ledger_rows(os.path.join(u.SRC_K, u.TWIN))
    refs = {int(r_["chunk"]): g.u.pf_logs.read_pfidb(os.path.join(u.SRC_K, u.TWIN, f"{r_['name']}.pfidb")) for r_ in rrows}
    last = {nm: u.pf_logs.last_dt(os.path.join(wd, f"{nm}.out.log"), default=float("nan")) for nm in decks}
    srcs = {f_ for f_ in os.listdir(wd) if f_.startswith("src") and f_.endswith(".pfb")}
    return dict(decks=decks, fine=u.fine_schedule(durs, 1), durs=durs, ref_decks=refs, booked=[r_.get("name") for r_ in recs], last=last, srcs=srcs)


@pytest.mark.parametrize("arm,split", [("Rh", 2), ("Cid", 1)])
def test_G1_the_generalized_deck_gate_equals_W4b2us_at_one_and_two_pieces(arm, split):
    g = _g()
    u = g.u
    durs = u._durs_of_twin()
    kw = _deck_inputs(g, os.path.join(SRC_U, arm), arm, durs)
    a = u.deck_gate_u(factor=u.TOL[arm], fh=u.FH[arm], split=split, **kw)
    b = g.deck_gate_g(factor=u.TOL[arm], fh=u.FH[arm], split=split, **kw)
    assert json.dumps(g.z.canon(a), sort_keys=True) == json.dumps(g.z.canon(b), sort_keys=True)
    assert b["n_decks"] > 0


def test_G2_run_lengths_and_the_predecessor_rule_for_four_pieces():
    g = _g()
    ph = g.u.ph
    fine = [dict(dt=ph.rnd(20833e-6), parent=0, i=0)]
    assert [int(round(g.run_len_g(fine, 4, 0, p_) / ph.BASE)) for p_ in range(4)] == [5208, 5208, 5208, 5209]
    assert [int(round(g.run_len_g(fine, 2, 0, p_) / ph.BASE)) for p_ in range(2)] == [10416, 10417]
    assert g.run_len_g(fine, 1, 0, None) == fine[0]["dt"]


def test_G3_the_meter_aggregation_of_m_pieces_equals_W4b2us_at_two_and_concatenates_four():
    g = _g()
    u = g.u
    m = lambda v, n=2: dict(dt=np.full(n, 1e-4), t=np.arange(1, n + 1) * 1e-4, cmap=np.full((1, 1), v), vface=np.zeros((n, 1)),   # noqa: E731
                            dom={"c_sum": np.ones(n)}, cls={"c_R": np.ones((n, 19))})
    rows2 = [dict(chunk=c, piece=p, dt=0.001) for c in range(3) for p in range(2)]
    ms = [m(1.0), m(1.0), None, m(1.0), m(1.0), m(2.0)]
    a, b = u._aggregate_meters(rows2, ms), g.aggregate_meters_g(rows2, ms, 2)
    assert len(a) == len(b) and all((x is None and y is None) or json.dumps(g.z.canon(x), sort_keys=True) == json.dumps(g.z.canon(y), sort_keys=True)
                                    for x, y in zip(a, b))
    rows4 = [dict(chunk=c, piece=p, dt=0.0005) for c in range(2) for p in range(4)]
    agg = g.aggregate_meters_g(rows4, [m(1.0)] * 8, 4)
    assert len(agg) == 2 and agg[0]["cmap"].tolist() == [[4.0]] and len(agg[0]["t"]) == 8
    assert np.allclose(agg[0]["t"][2:4], np.array([1e-4, 2e-4]) + 0.0005)            # piece 1 offset by piece 0's length
    assert np.allclose(agg[0]["t"][6:8], np.array([1e-4, 2e-4]) + 0.0015)            # piece 3 by the first three
    with pytest.raises(ValueError):
        g.aggregate_meters_g(rows4[:3] + rows4[4:], [m(1.0)] * 7, 4)                 # a missing piece
    with pytest.raises(ValueError):
        g.aggregate_meters_g([rows4[1], rows4[0]] + rows4[2:], [m(1.0)] * 8, 4)      # out of order


# ==== I1's piece checks (§10-3, §10-5, §11-1) ==============================================================================================
def _piece_rows(m, n=3, dt=0.004):
    add = ("net_top_in", "source_in", "dS", "dPond", "overland_out", "resid", "source_booked", "deviation_in", "dS_ss", "resid_ss",
           "over_total", "dS_sump_soil")
    prs, rows = [], []
    for c in range(n):
        ps = [dict(chunk=c, piece=p, name=f"c{c:04d}p{p}a0", dt=dt / m, **{f: 0.1 * (p + 1) for f in add}) for p in range(m)]
        prs += ps
        rows.append(dict(chunk=c, dt=dt, name=ps[-1]["name"], pieces=[x["name"] for x in ps], **{f: sum(x[f] for x in ps) for f in add}))
    return rows, prs


def _m49(m, mode, n=3, cells=2, W=0.01, d=0.001):
    out = []
    for c in range(n):
        pcs = []
        Wc = W
        for p in range(m):
            dr = Wc / d if mode == "refresh" else W / (m * d)
            pcs.append(dict(d=d, W_start_m=[Wc] * cells if (mode == "refresh" or p == 0) else [None] * cells, request_m_d=[dr] * cells,
                            drain_m_d=[dr] * cells, spill_m_d=[0.0] * cells, pos_m_d=[0.0] * cells, top_m_d=[-dr] * cells))
            Wc = max(Wc - dr * d, 0.0) if mode == "refresh" else Wc
        out.append(dict(mode=mode, m=m, scale=1.0, cells=[[0, c_] for c_ in range(cells)], pieces=pcs))
    return out


@pytest.mark.parametrize("mode", ["refresh", "restart"])
def test_G4_the_piece_checks_pass_on_consistent_records(mode):
    g = _g()
    rows, prs = _piece_rows(4)
    r = g.piece_checks(rows, prs, 4, mode, _m49(4, mode))
    assert r["pass_"], r["why"]


@pytest.mark.parametrize("how", ["missing_piece", "order", "aggregate", "withdrawal", "held_top", "coarse_bound", "count"])
def test_G5_the_piece_checks_fail_on_each_broken_rule(how):
    g = _g()
    mode = "restart" if how in ("held_top", "coarse_bound") else "refresh"
    rows, prs = _piece_rows(4)
    m49 = _m49(4, mode)
    if how == "missing_piece":
        prs = prs[:2] + prs[3:]
    elif how == "order":
        prs[0], prs[1] = prs[1], prs[0]
    elif how == "aggregate":
        rows[1]["dS"] += 1e-9
    elif how == "withdrawal":
        m49[1]["pieces"][2]["drain_m_d"][0] += 100.0
    elif how == "held_top":
        m49[0]["pieces"][3]["top_m_d"][1] -= 1e-6
    elif how == "coarse_bound":
        for pc in m49[2]["pieces"]:
            pc["drain_m_d"][0] *= 2.0
            pc["top_m_d"][0] *= 2.0
    else:
        m49 = m49[:2]
    assert g.piece_checks(rows, prs, 4, mode, m49)["pass_"] is False, how


# ==== I2, signed progress (§10-6) ===========================================================================================================
def _i2_rows(n=30, base=4.0, g_d=1.0):
    kk = [("V_F", "row", j_, "0.1") for j_ in range(n)]
    B = _rows({k_: (base, 1.0) for k_ in kk})                                         # D80 - Y
    G = _rows({k_: (g_d, 1.0) for k_ in kk})                                          # G - Y
    return B, G


def test_G6_signed_progress_rho_and_its_labels_with_equality_at_the_thresholds():
    g = _g()
    B, G = _i2_rows(g_d=4.0 / 3.0)                                                    # |G - Y| / |D80 - Y| = 1/3 exactly
    r = g.i2_obs(B, G)
    assert abs(r["rho"] - 1.0 / 3.0) < 1e-15 and r["label"] == "small residual distance" and r["n"] == 30
    B, G = _i2_rows(g_d=8.0 / 3.0)
    assert g.i2_obs(B, G)["label"] == "large residual distance"                      # 2/3 exactly: large
    B, G = _i2_rows(g_d=2.0)
    assert g.i2_obs(B, G)["label"] == "intermediate residual distance"
    B, G = _i2_rows(g_d=-1.0)                                                         # G past Y: an overshoot (s > 1)
    r = g.i2_obs(B, G)
    assert r["share_overshoot"] == 1.0 and r["share_wrong"] == 0.0
    B, G = _i2_rows(g_d=6.0)                                                          # G farther than D80: the wrong direction (s < 0)
    r = g.i2_obs(B, G)
    assert r["share_wrong"] == 1.0 and r["label"] == "large residual distance"


def test_G7_I2_unscored_below_20_and_unread_on_bad_input():
    g = _g()
    B, G = _i2_rows(n=19)
    assert g.i2_obs(B, G)["state"] == "unscored (insufficient eligible items)"
    B, G = _i2_rows()
    G2 = copy.deepcopy(G)
    G2[3]["d"] = float("nan")
    assert g.i2_obs(B, G2)["state"] == "unread"
    G3 = copy.deepcopy(G)
    G3[4]["b"] = 2.0
    assert g.i2_obs(B, G3)["state"] == "unread"                                       # a changed budget
    assert g.i2_obs(B, G[1:])["state"] == "unread"                                    # a missing key
    assert g.i2_obs(B, G + [G[0]])["state"] == "unread"                               # a duplicate key
    fz = g.freeze_obs(B)
    assert g.i2_obs(B, G, frozen=fz)["state"] == "read"
    B2 = copy.deepcopy(B)
    B2[5]["d"] = 0.5                                                                  # the baseline's eligible set changed
    assert g.i2_obs(B2, G, frozen=fz)["state"] == "unread"


def test_G8_I2_dense_per_kind():
    g = _g()
    base = {("V_F", j_ % 19, (j_, 1)): (4.0, 1.0) for j_ in range(25)}
    base.update({("depth_mm", "mean", (j_, 1)): (4.0, 1.0) for j_ in range(25)})
    gv = {k_: (1.0, 1.0) for k_ in base}
    r = g.i2_dense(base, gv)
    assert r["V_F rows"]["label"] == "small residual distance" and r["depth means"]["n"] == 25
    assert r["V_F totals"]["state"] == "unscored (insufficient eligible items)"


# ==== I0's meter part (§11-3) ===============================================================================================================
def test_G9_I0s_meter_part_exempts_a_zero_use_no_solve_and_fails_a_conversion(tmp_path):
    g = _g()
    Md = dict(prereg="x", arm="D80", n=2, metered=2, chunks=[dict(k=0, steps=3, wall_s=1.0), dict(k=1, steps=4, wall_s=2.0)], I1=dict(pass_=True))
    pa, pb = str(tmp_path / "g.npz"), str(tmp_path / "d.npz")
    np.savez(pa, c0000_t=np.array([0.1]))
    np.savez(pb, c0000_t=np.array([0.1]))
    # the real schema of W4b-2u's `_no_solve_check`: {n, all_ok, uses} (W4b2d_M2_D320.json holds n = 1)
    Mg = dict(copy.deepcopy(Md), prereg="y", arm="G1", no_solve=dict(n=0, all_ok=True, uses=[]))
    assert g.meter_identity_g(Mg, Md, pa, pb)["pass_"]
    Mg1 = dict(Mg, no_solve=dict(n=1, all_ok=True, uses=[dict(k=5, name="c0005a0", ok=True)]))
    assert not g.meter_identity_g(Mg1, Md, pa, pb)["pass_"]                           # a conversion: a readable failure
    Mg2 = dict(Mg, no_solve=dict(n=1, all_ok=False, uses=[dict(k=5, name="c0005a0", ok=False)]))
    assert not g.meter_identity_g(Mg2, Md, pa, pb)["pass_"]
    Mg4 = {kk: w_ for kk, w_ in Mg.items() if kk != "no_solve"}
    assert not g.meter_identity_g(Mg4, Md, pa, pb)["pass_"]                           # an M2 record without its check
    Mg3 = copy.deepcopy(Mg)
    Mg3["chunks"][1]["steps"] = 5
    assert not g.meter_identity_g(Mg3, Md, pa, pb)["pass_"]


# ==== the decision and P1-P6 (§3, §10-7, §11-5) ===============================================================================================
def _ev(**kw):
    e_ = dict(I0="pass", I0_parts_read=True, I1={a_: "pass" for a_ in ("G1", "R2", "G2", "R4", "G4")}, flags={a_: 0 for a_ in ("G1", "R2", "G2", "R4", "G4")},
              i2={"G4": dict(OBS=dict(state="read", rho=0.2, label="small residual distance")), "G2": dict(OBS=dict(state="read", rho=0.5, label="intermediate residual distance"))},
              timing={a_: dict(complete=True, wall_s=w_, ac=True) for a_, w_ in (("G1", 1000.0), ("G2", 1300.0), ("G4", 2100.0))},
              p6={m_: dict(state="read", obs_max=0.05, dense_max=0.1) for m_ in (2, 4)})
    e_.update(kw)
    return e_


def test_G10_P1_to_P6_from_their_dependencies():
    g = _g()
    s = g.score_g(_ev())
    assert s == dict(P1="hit", P2="hit", P3="hit", P4="miss", P5="hit", P6="hit")
    s = g.score_g(_ev(I0="fail"))
    assert s["P1"] == "miss" and s["P3"] == "unscored" and s["P4"] == "unscored"        # P3/P4 need G1's I0 and I1
    assert g.score_g(_ev(I0="unread", I0_parts_read=False))["P1"] == "unscored"
    s = g.score_g(_ev(I1=dict(_ev()["I1"], R2="fail", R4="unread")))
    assert s["P2"] == "miss"                                                           # a readable failure with another arm unread
    assert g.score_g(_ev(I1=dict(_ev()["I1"], R4="unread")))["P2"] == "unscored"
    assert g.score_g(_ev(flags=dict(_ev()["flags"], G2=1)))["P2"] == "miss"
    t = _ev()["timing"]
    assert g.score_g(_ev(timing=dict(t, G4=dict(complete=False, wall_s=999.0, ac=True))))["P5"] == "unscored"   # a terminated runtime
    assert g.score_g(_ev(timing=dict(t, G2=dict(complete=True, wall_s=1500.0, ac=True))))["P5"] == "miss"
    assert g.score_g(_ev(p6={2: dict(state="read", obs_max=0.2, dense_max=0.1), 4: dict(state="unread")}))["P6"] == "miss"
    assert g.score_g(_ev(p6={2: dict(state="read", obs_max=0.05, dense_max=0.1), 4: dict(state="unread")}))["P6"] == "unscored"
    assert g.score_g(_ev(i2=dict(_ev()["i2"], G4=dict(OBS=dict(state="unscored (insufficient eligible items)")))))["P3"] == "unscored"


@pytest.mark.parametrize("I0,I1ok,g4,row", [("pass", True, "read", "read"), ("fail", True, "read", "not read"), ("pass", False, "read", "not read"),
                                             ("pass", True, "unread", "not read"), ("pass", True, "unscored (insufficient eligible items)", "unscored")])
def test_G11_the_decision_row(I0, I1ok, g4, row):
    g = _g()
    i2 = {a_: {pop: dict(state=g4 if a_ == "G4" else "read", label="small residual distance", rho=0.2) for pop in ("OBS",) + tuple(g.D_KINDS)}
          for a_ in ("G2", "G4")}
    dec = g.decision_g(I0, {a_: ("pass" if I1ok else "fail") for a_ in g.ARMS}, i2)
    assert dec["row"].startswith(row), dec


# ==== the records, the calls, the deadline, the order (§2, §10-9, §10-8) ====================================================================
def test_G12_the_arm_records_and_calls_differ_from_D80s_only_in_names_and_the_pieces():
    g = _g()
    ref = g.d.arm_record("D80")
    refc = g.d.capture_call("D80")
    for a_ in g.ARMS:
        rec = g.arm_record(a_)
        diff = sorted(kk for kk in set(rec) | set(ref) if json.dumps(g.z.canon(rec.get(kk)), sort_keys=True) != json.dumps(g.z.canon(ref.get(kk)), sort_keys=True))
        allowed = {"prereg", "tag", "arm", "change", "cap_min"} | ({"restart_split", "drain_pieces", "drain_mode"} if g.PIECES[a_] > 1 else set())
        assert set(diff) <= allowed, (a_, diff)
        call = g.capture_call(a_)
        cg = g.call_gate(a_, call, refc)
        assert cg["pass_"], (a_, cg["why"])
    assert "drain_pieces" not in g.arm_record("G1") and g.arm_record("R4")["drain_mode"] == "restart"


def test_G13_the_deadline_is_the_remaining_allowance(tmp_path):
    g = _g()
    assert g.deadline_for("G1", 0.0) == 180 * 60.0
    assert g.deadline_for("G4", (600 - 100) * 60.0) == 100 * 60.0                     # the remainder, not the arm's cap
    assert g.deadline_for("G4", 600 * 60.0) <= 0.0


def _toy_out(tmp_path, recs):
    out = str(tmp_path / "out")
    os.makedirs(out, exist_ok=True)
    for kk, rec in recs.items():
        with open(os.path.join(out, kk + ".json"), "w") as f_:
            json.dump(rec, f_)
    return out


def test_G14_the_order_G1_then_I0_and_I1_then_the_controls_and_treatments_one_after_another(tmp_path):
    g = _g()
    out = _toy_out(tmp_path, {})
    g.order_check(out, "G1")
    with pytest.raises(SystemExit):
        g.order_check(out, "R2")
    out = _toy_out(tmp_path, {"W4b2g_I0": dict(state="pass"), "W4b2g_gate": dict(I1_G1="fail")})
    with pytest.raises(SystemExit):
        g.order_check(out, "R2")
    out = _toy_out(tmp_path, {"W4b2g_I0": dict(state="pass"), "W4b2g_gate": dict(I1_G1="pass")})
    g.order_check(out, "R2")
    with pytest.raises(SystemExit):
        g.order_check(out, "G2")                                                      # R2's meter first
    out = _toy_out(tmp_path, {"W4b2g_I0": dict(state="pass"), "W4b2g_gate": dict(I1_G1="pass"), "W4b2g_M2_R2": dict(metered=1)})
    g.order_check(out, "G2")
    with pytest.raises(SystemExit):
        g.order_check(out, "R4")


# ==== read-only integrations (§10-6) ==========================================================================================================
def test_G15_the_frozen_populations_reproduce_RD_P_on_the_archives():
    g = _g()
    fz = g.freeze_populations()
    assert fz["D160"]["OBS"]["n"] == 413 and fz["D320"]["OBS"]["n"] == 505
    assert fz["D160"]["V_F rows"]["n"] == 23760 and fz["D320"]["V_F rows"]["n"] == 29857
    assert fz["D160"]["V_F totals"]["n"] == 1256 and fz["D320"]["V_F totals"]["n"] == 1535
    assert fz["D160"]["depth rows"]["n"] == 26381 and fz["D320"]["depth rows"]["n"] == 32224
    assert fz["D160"]["depth means"]["n"] == 1375 and fz["D320"]["depth means"]["n"] == 1713
    assert all(len(fz[y_][pop]["sha256"]) == 64 for y_ in ("D160", "D320") for pop in fz[y_])


# ==== the stages (§2, §10-8, §10-9, §11-6) =====================================================================================================
def test_G16_the_stages_refuse_without_B_and_records_are_written_once(tmp_path):
    g = _g()
    out = _toy_out(tmp_path, {})
    for fn in (lambda: g.stage_freeze(out, log=quiet), lambda: g.stage_I0(out, log=quiet), lambda: g.stage_gate(out, log=quiet),
               lambda: g.stage_E(out, log=quiet), lambda: g.stage_S(out, log=quiet), lambda: g.stage_M(out, "G1", log=quiet)):
        with pytest.raises(SystemExit):
            fn()
    g._save(out, "W4b2g_x", dict(a=1))
    with pytest.raises(SystemExit):
        g._save(out, "W4b2g_x", dict(a=2))


def test_G17_a_launch_ends_at_the_remaining_allowance_and_is_recorded(tmp_path, monkeypatch):
    g = _g()
    out = _toy_out(tmp_path, {"W4b2g_B": dict(all_pass=True, manifest=dict(source={}))})
    monkeypatch.setattr(g, "require_manifest", lambda out_, st: dict(pass_=True))
    monkeypatch.setattr(g.d, "POWER_FN", lambda: dict(source="AC", text=""))
    monkeypatch.setattr(g.d, "FREE_GB_FN", lambda path: 100.0)
    monkeypatch.setattr(g, "ALLOW_NATIVE_MIN", 1.0 / 60.0)                            # one second left of the allowance
    g.stage_run(out, "G1", log=quiet, child_cmd=[sys.executable, "-c", "import time; time.sleep(30)"])
    L = json.load(open(os.path.join(out, "W4b2g_G1_launch.json")))
    X = json.load(open(os.path.join(out, "W4b2g_G1.json")))
    assert L["child"]["killed"] and L["child"]["deadline_s"] <= 1.0 + 1e-9 and X["outcome"].startswith("terminated")
    with pytest.raises(SystemExit):
        g.stage_run(out, "G1", log=quiet, child_cmd=[sys.executable, "-c", "pass"])   # written once


def test_G18_the_freeze_stage_reproduces_the_registered_counts(tmp_path, monkeypatch):
    g = _g()
    out = _toy_out(tmp_path, {"W4b2g_B": dict(all_pass=True, manifest=dict(source={}))})
    monkeypatch.setattr(g, "require_manifest", lambda out_, st: dict(pass_=True))
    monkeypatch.setattr(g, "manifest_verify", lambda Mf: dict(pass_=True))
    g.stage_freeze(out, log=quiet)
    F = json.load(open(os.path.join(out, "W4b2g_freeze.json")))
    assert F["pass_"] and F["populations"]["D320"]["OBS"]["n"] == 505 and F["registered"] == g.RD_P
