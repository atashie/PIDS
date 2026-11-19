"""W4b-2d (prereg docs/plans/2026-11-17-W4b-2d-delivery-prereg.md, amended §10 and §11): the driver `parflow/cases/w4b2d.py` -- the readings
D1-D5 and R6 on W4b-2u's schemas (§10-5, §11-5, §11-7), the decision rows and the predictions (§10-5, §10-10), M47's books and the readers'
three views (§10-2, §10-4, §11-4), D4's manifest, the stream's completeness (§11-3), D0's identities (§10-8), the arm adapters, records and
calls (§2, §10-4), the deadline, the disk and the power (§10-12, §11-8), the stage order (§10-12), and read-only integrations on W4b-2u's
archive (the reference reading reproduces RD6; the adapters reproduce W4b-2u's parts and W4b-2p's gates on a lag arm; E and S end to end
on a toy archive linked to C_id). No ParFlow. Written beside a draft of the driver (the scratchpad) and committed before it; the draft
passed them before the commit, so this commit does not show a failing-first run."""
import copy
import json
import os
import sys

import numpy as np
import pytest

from test_w4b_extensions import _ladder                                  # noqa: E402

quiet = lambda *a, **k: None                                             # noqa: E731
SRC_U = os.path.expanduser("~/parflow-runs/w4b2u")
TOL_CAP = 1e-7


def _d():
    _ladder()
    import w4b2d
    return w4b2d


# ---- constructed W4b-2u comparison rows -------------------------------------------------------------------------------------------------
E_T = ["0.083328", "0.12499199999999999", "0.166656", "0.20831999999999998"]
PT = [0.0] * 81
for _p, _e in zip((24, 36, 48, 60), E_T):
    PT[_p] = float(_e)
for _q in range(81):
    if PT[_q] == 0.0 and _q > 0:
        PT[_q] = _q * 1e-3 + 1e-4                                       # other parents: not an OBS endpoint


def _rows(spec):
    """spec: {(id, level, row, e): (d, b)} -> W4b-2u rows."""
    return [dict(key=list(k_), d=float(d_), b=float(b_), over_b=abs(d_) / b_) for k_, (d_, b_) in spec.items()]


def _ref_spec(n_keys=1640, n_exc=652, top=37.5676378941):
    """A C_id - Q population reproducing the registered reference reading (1,640 keys, 652 above b, max 37.5676378941 b)."""
    sp = {}
    for n_ in range(n_keys):
        k_ = ("P", "row", n_, "0.333316")
        sp[k_] = ((top if n_ == 0 else (2.0 if n_ < n_exc else 0.5)), 1.0)
    return sp


def _d2_spec():
    """The registered D2 cells (wall 40 x 4, storage 39/40/33) plus outlet items (0, 0, 0, 2) and filler keys up to 1,640."""
    sp = {}
    cells = {("wall", 24): 40, ("wall", 36): 40, ("wall", 48): 40, ("wall", 60): 40, ("storage", 36): 39, ("storage", 48): 40, ("storage", 60): 33,
             ("outlet", 60): 2}
    ids = dict(wall=("iii_out", "iii_net"), storage=("V_F", "depth_mm"), outlet=("iv_in", "iv_out", "iv_net"))
    for (fam, p_), n_ in cells.items():
        e_ = E_T[(24, 36, 48, 60).index(p_)]
        for m_ in range(n_):
            sp[(ids[fam][m_ % len(ids[fam])], "row", m_, e_)] = (4.0, 1.0)            # eligible: |C - Q| = 4 b
    for m_ in range(10):
        sp[("iii_in", "row", m_, E_T[0])] = (0.5, 1.0)                               # wall items not eligible
    return sp


# ==== D1 (§10-5, §11-5) ======================================================================================================================
def test_D1_obs_reproduces_the_reference_and_applies_both_rules_with_equality_passing():
    d = _d()
    C = _ref_spec()
    T = {k_: (37.5676378941 / 3.0 if n_ == 0 else (2.0 if n_ < 217 else 0.5), b_) for n_, (k_, (_x, b_)) in enumerate(C.items())}
    r = d.d1_obs(_rows(T), _rows(C))
    assert r["state"] == "pass" and r["n_T"] == 217 and r["n_limit"] == 217 and abs(r["max_limit"] - 12.5225459647) < 1e-9
    T2 = dict(T)
    T2[("P", "row", 300, "0.333316")] = (2.0, 1.0)                                    # 218 above b: the count rule fails
    assert d.d1_obs(_rows(T2), _rows(C))["state"] == "fail" and d.d1_obs(_rows(T2), _rows(C))["count_pass"] is False
    T3 = dict(T)
    T3[("P", "row", 0, "0.333316")] = (12.53, 1.0)                                    # the maximum rule fails
    assert d.d1_obs(_rows(T3), _rows(C))["max_pass"] is False


@pytest.mark.parametrize("how", ["missing_key", "duplicate", "nan", "zero_b", "ref_not_reproduced", "unit_error", "empty"])
def test_D1_obs_is_unread_never_false_on_bad_inputs(how):
    d = _d()
    C = _ref_spec()
    T = {k_: (0.1, b_) for k_, (_x, b_) in C.items()}
    rT, rC = _rows(T), _rows(C)
    if how == "missing_key":
        rT = rT[1:]
    elif how == "duplicate":
        rT = rT + [rT[0]]
    elif how == "nan":
        rT[3]["d"] = float("nan")
    elif how == "zero_b":
        rT[3]["b"] = 0.0
    elif how == "ref_not_reproduced":
        rC[5]["d"] = 0.5
    elif how == "unit_error":
        rT[7]["b"] *= 1000.0                                                       # a budget in litres, not m^3
    else:
        rT = []
    assert d.d1_obs(rT, rC)["state"] == "unread", how


def _dense(n_per_kind=6, d_=0.5, b_=1.0, top=None):
    out = {}
    for m_ in range(n_per_kind):
        out[("V_F", m_ % 19, (m_, 1))] = (d_, b_)
        out[("V_F", "total", (m_, 1))] = (d_, b_)
        out[("depth_mm", m_ % 19, (m_, 1))] = (d_, b_)
        out[("depth_mm", "mean", (m_, 1))] = (d_, b_)
    if top is not None:
        out[("V_F", 0, (0, 1))] = (top, b_)
    return out


def test_D1_dense_applies_both_rules_per_kind_and_a_missing_kind_is_unread():
    d = _d()
    C = _dense(d_=3.0)
    assert d.d1_dense(_dense(d_=0.9), C)["state"] == "pass"
    assert d.d1_dense(_dense(d_=1.0), C)["state"] == "pass"                       # equality: 1.0 = 3.0 / 3, not above b
    bad = d.d1_dense(_dense(d_=2.0), C)
    assert bad["state"] == "fail" and all(bad["kinds"][kd]["state"] == "fail" for kd in d.D_KINDS)
    C2 = {k_: w_ for k_, w_ in C.items() if k_[1] != "mean"}
    T2 = {k_: w_ for k_, w_ in _dense(d_=0.9).items() if k_[1] != "mean"}
    r = d.d1_dense(T2, C2)
    assert r["state"] == "unread" and r["kinds"]["depth means"]["state"] == "unread"
    T3 = _dense(d_=0.9)
    T3[("V_F", "total", (0, 1))] = (float("inf"), 1.0)
    assert d.d1_dense(T3, C)["state"] == "unread"
    assert d.dense_kind(("V_F", True, (0, 1))) is None and d.dense_kind(("X_c", 0, (0, 1))) is None


def test_combine_reads_unread_and_fail():
    d = _d()
    assert d.combine("pass", "pass") == "pass" and d.combine("pass", "fail") == "fail" and d.combine("pass", "unread") == "unread"
    assert d.combine() == "unread" and d.combine("pass", None) == "unread"


# ==== D2 (§10-5, §11-5) ======================================================================================================================
def test_D2_scores_the_seven_registered_cells_at_two_thirds_and_reports_the_outlet():
    d = _d()
    C = _d2_spec()
    T = {k_: ((2.0 if d_ > 1.0 else 0.4), b_) for k_, (d_, b_) in C.items()}       # every eligible item halved
    r = d.d2(_rows(T), _rows(C), PT)
    assert r["state"] == "pass" and r["cells"]["outlet@60"]["state"] == "reported" and r["cells"]["storage@24"]["n"] == 0
    assert r["cells"]["wall@24"]["n"] == 40 and r["cells"]["storage@60"]["n"] == 33 and r["wall_pass"]
    T2 = dict(T)
    wall24 = [k_ for k_ in C if k_[3] == E_T[0] and k_[0] in ("iii_out", "iii_net")]
    for k_ in wall24[:13]:                                                         # 27 of 40 kept: 3 * 27 = 81 >= 80, a pass
        T2[k_] = (3.0, 1.0)
    assert d.d2(_rows(T2), _rows(C), PT)["cells"]["wall@24"]["state"] == "pass"
    T2[wall24[13]] = (3.0, 1.0)                                                    # 26 of 40: 78 < 80, a fail
    r2 = d.d2(_rows(T2), _rows(C), PT)
    assert r2["cells"]["wall@24"]["state"] == "fail" and r2["state"] == "fail" and not r2["wall_pass"]


def test_D2_is_unread_when_the_scored_cells_do_not_reproduce_or_an_input_is_bad():
    d = _d()
    C = _d2_spec()
    T = {k_: (0.1, b_) for k_, (_d_, b_) in C.items()}
    C2 = dict(C)
    C2.pop(next(k_ for k_ in C if k_[0] == "V_F" and k_[3] == E_T[1]))            # storage@36: 38, not 39
    T2 = {k_: w_ for k_, w_ in T.items() if k_ in C2}
    assert d.d2(_rows(T2), _rows(C2), PT)["state"] == "unread"
    rT = _rows(T)
    rT[0]["d"] = float("nan")
    assert d.d2(rT, _rows(C), PT)["state"] == "unread"
    assert d.d2(_rows(T)[1:], _rows(C), PT)["state"] == "unread"


# ==== D3, D5, R6 (§10-5, §10-7, §10-10, §11-5) =================================================================================================
def test_D3_the_cost_ratio_with_equality_passing_and_unread_walls():
    d = _d()
    assert d.d3(1000.0, 1500.0)["state"] == "pass" and d.d3(1000.0, 1500.0001)["state"] == "fail"
    for bad in ((None, 10.0), (10.0, float("nan")), (0.0, 1.0), (1.0, -1.0)):
        assert d.d3(*bad)["state"] == "unread"


def test_D5_reports_the_signed_statistics_and_the_sequence_per_population():
    d = _d()
    k_ = [("P", "row", n_, "0.333316") for n_ in range(4)]
    mk = lambda xs: _rows({kk: (x, 1.0) for kk, x in zip(k_, xs)})                  # noqa: E731
    obs = {"T-D160": mk([3.0, -2.0, 0.5, 0.0]), "D160-D320": mk([1.0, -1.5, 0.2, 0.0]), "D320-Q": mk([0.5, 0.5, 0.5, 0.5]), "T-H": mk([1, 1, 1, 1])}
    dn = {nm: _dense(d_=w_) for nm, w_ in (("T-D160", 2.0), ("D160-D320", 1.0), ("D320-Q", 0.5), ("T-H", 0.5))}
    r = d.d5(obs, dn)
    assert r["OBS"]["state"] == "read" and r["OBS"]["sequence"] == "decreasing"
    assert r["OBS"]["stats"]["T-D160"]["max"] == 3.0 and r["OBS"]["stats"]["T-D160"]["min"] == -2.0 and r["OBS"]["stats"]["T-D160"]["n_exceed"] == 2
    assert all(r[kd]["sequence"] == "decreasing" for kd in d.D_KINDS)
    r2 = d.d5(dict(obs, **{"D320-Q": None}), dn)
    assert r2["OBS"]["state"] == "report unread"


def test_R6_the_median_ratio_over_the_items_beyond_b():
    d = _d()
    k_ = [("P", "row", n_, "0.333316") for n_ in range(5)]
    H = _rows({kk: (x, 1.0) for kk, x in zip(k_, [2.0, 4.0, -2.0, 0.5, 3.0])})     # the 0.5 item is not eligible
    T = _rows({kk: (x, 1.0) for kk, x in zip(k_, [2.0, 2.0, 2.0, 9.0, 6.0])})       # ratios 1, 0.5, 1, 2 -> median 1.0
    r = d.r6(T, H)
    assert r["score"] == "hit" and r["n"] == 4 and r["median"] == 1.0
    T2 = _rows({kk: (x, 1.0) for kk, x in zip(k_, [0.2, 0.2, 0.2, 0.0, 0.2])})
    assert d.r6(T2, H)["score"] == "miss"
    assert d.r6(T, H[1:])["score"] == "unscored"


# ==== the decision and the predictions (§10-5, §10-10) =========================================================================================
@pytest.mark.parametrize("st,row", [(("pass", "pass", "pass", "pass", "pass"), "supported"),
                                    (("pass", "pass", "pass", "fail", "pass"), "partial"),
                                    (("pass", "pass", "fail", "pass", "pass"), "partial"),
                                    (("pass", "pass", "pass", "pass", "fail"), "not supported"),
                                    (("pass", "pass", "fail", "fail", "pass"), "not supported"),
                                    (("fail", "pass", "pass", "pass", "pass"), "not read"),
                                    (("pass", "fail", "pass", "pass", "pass"), "not read"),
                                    (("pass", "pass", "unread", "pass", "pass"), "not read"),
                                    (("pass", "pass", "pass", "pass", "unread"), "not read"),
                                    (("unread", "pass", "pass", "pass", "pass"), "not read")])
def test_every_decision_row(st, row):
    d = _d()
    r = d.decision(*st)
    assert r["row"] == row
    assert set(r["failing"]) == {kk for kk, s_ in zip(("D0", "D4_primary", "D1", "D2", "D3"), st) if s_ != "pass"}


def test_the_predictions_are_scored_each_from_its_own_clause():
    d = _d()
    D2p = dict(state="fail", wall_pass=True)
    it = dict(D80=5, D160=8, D320=4)
    pr = d.score_predictions("pass", "pass", "pass", D2p, dict(C0=1000.0, D80=1200.0), it, dict(score="miss"))
    assert pr == dict(R1="hit", R2="hit", R3=pr["R3"], R4="hit", R5="hit", R6="miss") and pr["R3"].startswith("unscored")
    pr2 = d.score_predictions("fail", "pass", "fail", dict(state="unread"), dict(C0=1000.0, D80=1201.0), dict(it, D160=9), {})
    assert pr2["R1"] == "miss" and pr2["R2"] == "miss" and pr2["R4"] == "unscored" and pr2["R5"] == "miss" and pr2["R6"] == "unscored"
    pr3 = d.score_predictions("unread", "unread", "pass", D2p, dict(C0=None, D80=1.0), it, None)
    assert pr3["R1"] == "unscored" and pr3["R2"] == "unscored" and pr3["R5"] == "unscored"


# ==== M47's books (§10-2, §11-2, §3 D4) ============================================================================================================
def _books(n=6, ns=3, carry0=0.0, flag_at=None):
    rng = np.random.default_rng(3)
    R = np.zeros((n + 1, ns))
    R[1:] = rng.uniform(0.0, 1e-3, (n, ns))
    A = np.zeros((n + 1, ns))
    C = np.zeros((n + 1, ns))
    C[0] = carry0
    for k_ in range(1, n + 1):
        A[k_] = np.maximum(R[k_] + C[k_ - 1], 0.0)
        C[k_] = C[k_ - 1] + R[k_] - A[k_]
    fl_ = np.zeros(n + 1, bool)
    if flag_at is not None:
        fl_[flag_at] = True
    Z = dict(seg_capture=R, seg_delivered=A, seg_carry=C, network_inflow=A.sum(axis=1), fb_flag=fl_)
    return Z, dict(pending=float(C[-1].sum()), pending0=float(C[0].sum()))


def test_m47_books_pass_on_consistent_series():
    d = _d()
    Z, L = _books()
    r = d.m47_books(Z, L)
    assert r["pass_"], r["why"]
    assert len(r["per_segment"]["carry_max_m3"]) == 3


@pytest.mark.parametrize("how", ["recurrence", "gap", "debt", "final", "ledger", "ledger0", "inflow", "negative", "nan", "shape", "missing"])
def test_m47_books_fail_on_each_broken_identity(how):
    d = _d()
    Z, L = _books()
    Z = {kk: np.array(w_, copy=True) for kk, w_ in Z.items()}
    if how == "recurrence":
        Z["seg_carry"][3, 1] += 1e-12
    elif how == "gap":
        Z["seg_delivered"][2, 0] += 2e-7
        Z["seg_carry"][2:, 0] -= 2e-7
        Z["network_inflow"] = Z["seg_delivered"].sum(axis=1)
        L["pending"] = float(Z["seg_carry"][-1].sum())
    elif how == "debt":
        Z["seg_carry"][:, 2] -= 5e-7
        Z["seg_carry"][0, 2] = 0.0
        Z["seg_delivered"][1, 2] += 5e-7
        Z["network_inflow"] = Z["seg_delivered"].sum(axis=1)
        L["pending"] = float(Z["seg_carry"][-1].sum())
    elif how == "final":
        Z["seg_carry"][-1, 0] += 2e-7
        Z["seg_capture"][-1, 0] += 2e-7
        L["pending"] = float(Z["seg_carry"][-1].sum())
    elif how == "ledger":
        L["pending"] += 1e-9
    elif how == "ledger0":
        L["pending0"] = 1e-9
    elif how == "inflow":
        Z["network_inflow"][2] += 1e-9
    elif how == "negative":
        Z["seg_delivered"][1, 0] = -1e-20
    elif how == "nan":
        Z["seg_capture"][2, 2] = float("nan")
    elif how == "shape":
        Z["seg_carry"] = Z["seg_carry"][:-1]
    else:
        Z.pop("seg_carry")
    assert d.m47_books(Z, L)["pass_"] is False, how


def test_m47_books_read_the_registered_residual_and_exempt_a_flagged_chunk():
    """§3's |R_k - D_k| with D_k = A_k - c_k is the convergence residual |A_k - max(R_k + c_k, 0)|: a carry of +0.9 tol then -0.9 tol on
    converged chunks passes (|R - A| = 1.8 tol there); a residual above tol at a flagged chunk is exempt, its carry delivered next."""
    d = _d()
    Z, L = _books()
    Z = {kk: np.array(w_, copy=True) for kk, w_ in Z.items()}
    Z["seg_delivered"][2, 0] -= 0.9 * TOL_CAP                                      # residual 0.9 tol at chunk 2: c_2 = +0.9 tol
    Z["seg_delivered"][3, 0] += 1.8 * TOL_CAP                                      # residual 0.9 tol at chunk 3: c_3 = -0.9 tol
    Z["seg_carry"][2, 0] += 0.9 * TOL_CAP
    Z["seg_carry"][3:, 0] -= 0.9 * TOL_CAP
    Z["seg_delivered"][4, 0] -= 0.9 * TOL_CAP                                      # chunk 4 delivers the debt back: c_4 = 0
    Z["seg_carry"][4:, 0] += 0.9 * TOL_CAP
    Z["network_inflow"] = Z["seg_delivered"].sum(axis=1)
    L["pending"] = float(Z["seg_carry"][-1].sum())
    r = d.m47_books(Z, L)
    assert r["pass_"], r["why"]
    assert max(r["per_segment"]["gap_max_m3"]) > TOL_CAP and r["converged_gap_m3"] <= TOL_CAP
    Zf, Lf = _books(flag_at=3)
    Zf = {kk: np.array(w_, copy=True) for kk, w_ in Zf.items()}
    Zf["seg_delivered"][3, 0] -= 5e-7                                              # 5 tol at the flagged chunk, carried and delivered next
    Zf["seg_carry"][3, 0] += 5e-7
    Zf["seg_delivered"][4, 0] += 5e-7
    Zf["network_inflow"] = Zf["seg_delivered"].sum(axis=1)
    Lf["pending"] = float(Zf["seg_carry"][-1].sum())
    rf = d.m47_books(Zf, Lf)
    assert rf["pass_"] and rf["n_flagged"] == 1, rf["why"]
    Zg = {kk: np.array(w_, copy=True) for kk, w_ in Zf.items()}
    Zg["fb_flag"] = np.zeros_like(Zg["fb_flag"])                                   # the same residual at a converged chunk fails
    assert not d.m47_books(Zg, Lf)["pass_"]


# ==== the views (§11-4) ======================================================================================================================
def _toy_A(n=4, nr=3, seed=1):
    rng = np.random.default_rng(seed)
    P_ = rng.uniform(0.0, 1e-3, (n + 1, nr))
    P_[0] = 0.0
    Cap = np.concatenate([np.zeros((1, nr)), np.cumsum(P_[1:], axis=0)])
    Del = np.concatenate([np.zeros((1, nr)), np.cumsum(P_[:-1], axis=0)])
    Cap_h = Cap.sum(axis=1) + rng.uniform(0.0, 1e-15, n + 1)
    host = dict(Cap_h=Cap_h, Sh=Cap_h - Cap.sum(axis=1), Rain=np.zeros(n + 1))
    return dict(arm="X", Pend=P_, Cap=Cap, Del=Del, host=host, Z={}, ok=True)


def test_the_views_of_a_lag_arm_are_its_own_books_bit_for_bit():
    d = _d()
    A = _toy_A()
    D, R, c = d.series(A, "lag")
    V = d.views(A, D, R, c)
    for nm in ("D", "R", "c"):
        for kk in ("Pend", "Cap", "Del"):
            assert np.array_equal(V[nm][kk], A[kk]) and V[nm][kk].dtype == A[kk].dtype, (nm, kk)
        assert np.array_equal(V[nm]["host"]["Sh"], A["host"]["Sh"])


def test_the_views_of_an_M47_arm_carry_each_meaning():
    d = _d()
    A = _toy_A()
    n, nr = 4, 3
    rng = np.random.default_rng(7)
    R = rng.uniform(0.0, 1e-3, (n + 1, nr)); R[0] = 0.0
    Av = np.zeros((n + 1, nr)); C = np.zeros((n + 1, nr)); C[0] = 2e-8
    for k_ in range(1, n + 1):
        Av[k_] = np.maximum(R[k_] + C[k_ - 1] - 1e-9, 0.0)
        C[k_] = C[k_ - 1] + R[k_] - Av[k_]
    A["Pend"] = np.zeros((n + 1, nr))                                              # removed_prev stays 0 under M47
    A["Z"] = dict(seg_capture=R, seg_delivered=Av, seg_carry=C)
    D, Rr, c = d.series(A, "same")
    assert np.array_equal(D, Av[1:]) and np.array_equal(Rr, R[1:]) and np.array_equal(c, C)
    V = d.views(A, D, Rr, c)
    assert np.array_equal(V["D"]["Pend"][:-1], Av[1:])                             # Pend[k] = delivered in chunk k
    assert np.array_equal(V["R"]["Pend"][1:], R[1:]) and V["R"]["Pend"][0].tolist() == C[0].tolist()   # Pend[k + 1] = captured in chunk k
    assert np.array_equal(V["c"]["Pend"], C)                                       # pending at boundary k
    assert np.allclose(V["c"]["Cap"][-1], R[1:].sum(axis=0)) and np.allclose(V["c"]["Del"][-1], Av[1:].sum(axis=0))
    assert np.allclose(V["c"]["Cap"] - V["c"]["Del"], C - C[0], atol=1e-18)        # captured - delivered = the carry's change


def test_gates_arm_routes_each_reader_to_its_view(monkeypatch):
    d = _d()
    seen = {}

    def z_arm(A, cfg):
        seen.setdefault("z_arm", []).append(A["view"])
        return dict(pass_=True, gates=dict(Z0=dict(pass_=True), Z1=dict(pass_=True, view=A["view"])), z4=dict(pass_=True, view=A["view"]),
                    z5=dict(pass_=True, view=A["view"]), why=[])
    monkeypatch.setattr(d.l2, "z_arm", z_arm)
    monkeypatch.setattr(d.p, "m46_arm", lambda A, ex, cfg: seen.__setitem__("m46", A["view"]) or dict(chunks=[], z7=dict(pass_=True, why=[])))
    monkeypatch.setattr(d.p, "z8_arm", lambda A, ex, cfg, src: seen.__setitem__("z8", A["view"]) or dict(pass_=True, why=[]))
    monkeypatch.setattr(d.p, "z11_arm", lambda A, ex, cfg, base: seen.__setitem__("z11", A["view"]) or dict(pass_=True, why=[]))
    A = _toy_A()
    g = d.gates_arm(A, {}, "/nonexistent", "lag")
    assert g["pass_"] and g["gates"]["Z1"]["view"] == "D" and g["z4"]["view"] == "R" and g["z5"]["view"] == "c"
    assert seen["m46"] == "D" and seen["z8"] == "R" and seen["z11"] == "D" and seen["z_arm"] == ["c", "D", "R"]


# ==== the stream (§11-3) and D4's manifest (§11-5) =================================================================================================
def _stream(path, n, commits=None, end="ok", partial=False, truncated=False):
    import w4b_ladder as w
    ev = [dict(event="header", schema=w.ITERATES_JSONL_SCHEMA, created="x"), dict(event="names", names=["fill:0"])]
    for k_ in range(n):
        rec = dict(k=k_, attempt=0, it=0, t=k_ * 0.1, dt=0.1, retained=False)
        ev.append(dict(event="iterate", rec=rec))
        ev.append(dict(event="accept", k=k_, attempt=0, it=0, t=k_ * 0.1, dt=0.1, flagged=False))
        if commits is None or k_ in commits:
            ev.append(dict(event="chunk_commit", k=k_, t=k_ * 0.1, dt=0.1, t_end=(k_ + 1) * 0.1, flagged=False))
    if partial:
        ev.append(dict(event="iterate", rec=dict(k=n, attempt=0, it=0, t=n * 0.1, dt=0.1, retained=False)))
    if end is not None:
        ev.append(dict(event="end", status=end))
    txt = "\n".join(json.dumps(e_) for e_ in ev) + "\n"
    if truncated:
        txt += '{"event": "iter'
    with open(path, "w") as f_:
        f_.write(txt)


@pytest.mark.parametrize("how,ok", [("ok", True), ("missing_commit", False), ("partial", False), ("killed", False), ("truncated", False), ("short", False)])
def test_the_stream_is_complete_only_when_every_chunk_is_committed(tmp_path, how, ok):
    d = _d()
    p_ = str(tmp_path / "iterates.jsonl")
    if how == "ok":
        _stream(p_, 4)
    elif how == "missing_commit":
        _stream(p_, 4, commits={0, 1, 3})
    elif how == "partial":
        _stream(p_, 4, partial=True)
    elif how == "killed":
        _stream(p_, 4, end=None)
    elif how == "truncated":
        _stream(p_, 4, truncated=True)
    else:
        _stream(p_, 3)
    assert d.stream_check(p_, 4)["pass_"] is ok, how


def _ev(**kw):
    e_ = dict(handoff="same", reached_t_b=True, stopped=None, n_flagged=0, stream=dict(pass_=True), M43=True, Z=dict(pass_=True), V=True,
              books=dict(pass_=True))
    e_.update(kw)
    return e_


@pytest.mark.parametrize("kw,failing", [({}, []), (dict(reached_t_b=False), ["reached"]), (dict(stopped="the wall cap"), ["not_stopped"]),
                                        (dict(n_flagged=1), ["flags"]), (dict(stream=dict(pass_=False)), ["stream"]), (dict(M43=None), ["M43"]),
                                        (dict(Z=dict(pass_=False)), ["Z"]), (dict(V=False), ["V"]), (dict(books=None), ["books"]),
                                        (dict(handoff="lag", books=None), [])])
def test_D4_the_manifest_requires_every_item(kw, failing):
    d = _d()
    r = d.d4_arm(_ev(**kw))
    assert r["failing"] == failing and r["pass_"] is (not failing)
    ev_ = _ev()
    ev_.pop("stopped")
    assert d.d4_arm(ev_)["pass_"] is False                                         # a missing item fails


def test_D4_over_arms():
    d = _d()
    ok, bad = dict(pass_=True), dict(pass_=False)
    assert d.d4(dict(C0=ok, D80=ok), ("C0", "D80")) == "pass" and d.d4(dict(C0=ok, D80=bad), ("C0", "D80")) == "fail"
    assert d.d4(dict(C0=ok), ("C0", "D80")) == "unread" and d.d4(dict(C0=ok, D80=None), ("C0", "D80")) == "unread"


# ==== D0's identities (§10-8) ======================================================================================================================
def test_id_record_drops_the_exemptions_at_every_depth_and_finds_a_scientific_difference():
    d = _d()
    a_ = dict(prereg="x", arm="C0", tag="C0", change="c", wall_s=1.0, reached=[0.1], costs=dict(steps=5, wall_s=9.0), coupled=dict(V=1.0, wall_s=3.0),
              provenance=dict(at="t"), power=dict(source="AC"))
    b_ = dict(prereg="y", arm="Cid", tag="Cid", change="d", wall_s=2.0, reached=[0.1], costs=dict(steps=5, wall_s=1.0), coupled=dict(V=1.0, wall_s=4.0),
              provenance=dict(at="u"), power=dict(source="AC"), baseline=dict(run="H32p"))
    assert d.id_record(a_, b_)["pass_"]
    b2 = copy.deepcopy(b_)
    b2["costs"]["steps"] = 6
    r = d.id_record(a_, b2)
    assert not r["pass_"] and r["unequal"] == ["costs"]
    b3 = dict(b_, chunks=80)
    assert d.id_record(a_, b3)["unequal"] == ["chunks"]


def test_id_meter_compares_the_record_and_every_array(tmp_path):
    d = _d()
    M = dict(prereg="x", arm="C0", wall_s=1.0, replay_wall_s=2.0, n=2, metered=2, chunks=[dict(k=0, wall_s=1.0, limit_s=600.0, steps=3), dict(k=1, wall_s=2.0, steps=4)],
             info=dict(deadline=5.0, wall_s=1.0, n=2), I1=dict(pass_=True))
    Mr = copy.deepcopy(M)
    Mr.update(prereg="y", arm="Cid", wall_s=9.0)
    Mr["chunks"][0]["wall_s"] = 7.0
    Mr["info"]["deadline"] = 6.0
    pa, pb = str(tmp_path / "a.npz"), str(tmp_path / "b.npz")
    np.savez(pa, c0000_t=np.array([0.1, 0.2]), c0000_cls_rain=np.ones((2, 3)))
    np.savez(pb, c0000_t=np.array([0.1, 0.2]), c0000_cls_rain=np.ones((2, 3)))
    assert d.id_meter(M, Mr, pa, pb)["pass_"]
    M2 = copy.deepcopy(M)
    M2["chunks"][1]["steps"] = 5
    assert d.id_meter(M2, Mr, pa, pb)["record_unequal"] == ["chunks"]
    np.savez(pb, c0000_t=np.array([0.1, 0.2000000001]), c0000_cls_rain=np.ones((2, 3)))
    assert d.id_meter(M, Mr, pa, pb)["arrays_unequal"] == ["c0000_t"]


def test_id_series_exact_finds_a_new_key_and_exempts_only_the_ledger_wall(tmp_path):
    d = _d()
    for nm in ("n", "r"):
        os.makedirs(tmp_path / nm)
    led = lambda w_: json.dumps(dict(wall_s=w_, pending=0.0))                    # noqa: E731
    np.savez(str(tmp_path / "r" / "coupled.npz"), times=np.arange(3.0), ledger=led(1.0))
    np.savez(str(tmp_path / "n" / "coupled.npz"), times=np.arange(3.0), ledger=led(2.0))
    assert d.id_series_exact(str(tmp_path / "n"), str(tmp_path / "r"))["pass_"]
    np.savez(str(tmp_path / "n" / "coupled.npz"), times=np.arange(3.0), ledger=led(2.0), seg_carry=np.zeros((3, 2)))
    r = d.id_series_exact(str(tmp_path / "n"), str(tmp_path / "r"))
    assert not r["pass_"] and r["m47_keys"] == ["seg_carry"]
    np.savez(str(tmp_path / "n" / "coupled.npz"), times=np.arange(3.0).astype(np.float32), ledger=led(2.0))
    assert not d.id_series_exact(str(tmp_path / "n"), str(tmp_path / "r"))["pass_"]


def test_id_items_compares_values_budgets_and_dense_samples():
    d = _d()
    it = lambda a_, x: dict(id="V_F", level="row", row=3, e="0.1", b=1e-4, comparable=True, values={a_: x})      # noqa: E731
    P0 = dict(P=dict(items=[it("C0", 0.5)]), dense=dict(ids={"a": 1}, V=np.arange(4.0)))
    P1 = dict(P=dict(items=[it("Cid", 0.5)]), dense=dict(ids={"a": 1}, V=np.arange(4.0)))
    assert d.id_items(P0, P1, "C0", "Cid")["pass_"]
    P2 = dict(P=dict(items=[it("Cid", 0.5000001)]), dense=P1["dense"])
    assert not d.id_items(P0, P2, "C0", "Cid")["pass_"]
    P3 = dict(P=P1["P"], dense=dict(ids={"a": 1}, V=np.arange(4.0) + 1e-16))
    assert d.id_items(P0, P3, "C0", "Cid")["dense_unequal"] == ["V"]


# ==== the arm adapters, the records and the calls (§2, §10-3, §10-4) ==========================================================================================
def test_as_u_registers_the_arms_under_their_references_and_restores_everything():
    d = _d()
    u = d.u
    before = {nm: copy.deepcopy(getattr(u, nm)) for nm in d._U_TABLES + ("STAGE_JSON", "CAP_MIN", "CHANGE")}
    fns = (u._m_key, u._extra_kw, u.PREREG)
    with d.as_u(prereg=True):
        for a_ in d.ARMS:
            for nm in ("SPLIT", "FR", "FH", "NSUB", "TOL"):
                assert getattr(u, nm)[a_] == getattr(u, nm)[d.REF[a_]]
            assert u.STAGE_JSON[a_] == f"W4b2d_{a_}" and u._m_key(a_) == f"W4b2d_M_{a_}" and u._m_key("Cid") == "W4b2u_M_Cid"
            assert u.CAP_MIN[a_] == u.CAP_MIN[d.REF[a_]] == d.CAP_MIN[a_]
        assert u.PREREG == d.PREREG
        assert "native_handoff" not in u._extra_kw(dict(native_handoff="lag"))
        assert u._extra_kw(dict(native_handoff="same"))["native_handoff"] == "same"
    for nm, x in before.items():
        assert getattr(u, nm) == x, nm
    assert (u._m_key, u._extra_kw, u.PREREG) == fns


def test_the_arm_records_differ_from_their_references_only_in_names_and_the_handoff():
    d = _d()
    for a_ in d.ARMS:
        rec, ref = d.arm_record(a_), d.u._arm_record(d.REF[a_])
        diff = sorted(kk for kk in set(rec) | set(ref) if json.dumps(d.z.canon(rec.get(kk)), sort_keys=True) != json.dumps(d.z.canon(ref.get(kk)), sort_keys=True))
        assert set(diff) <= {"prereg", "tag", "arm", "change", "ref", "native_handoff"}, (a_, diff)
        assert rec["native_handoff"] == d.HANDOFF[a_] and rec["ref"] == d.REF[a_]


def test_the_calls_differ_from_the_references_only_on_the_allowlist():
    d = _d()
    for a_ in d.ARMS:
        call, ref = d.capture_call(a_), d.capture_call(d.REF[a_])
        g = d.call_gate(a_, call, ref)
        assert g["pass_"], (a_, g["why"])
        fl_ = d.z._flat_call(call)
        assert (fl_.get("kw.native_handoff") == json.dumps("same")) is (d.HANDOFF[a_] == "same")
    bad = d.capture_call("D80")
    assert not d.call_gate("C0", bad, d.capture_call("Cid"))["pass_"]             # a lag arm with native_handoff is refused
    assert not d.call_gate("D80", d.capture_call("C0"), d.capture_call("Cid"))["pass_"]   # an M47 arm without it is refused


# ==== the deadline, the disk, the power (§10-12, §11-8) =========================================================================================
def test_launch_terminates_a_child_at_the_deadline_and_reports_a_normal_exit():
    d = _d()
    r = d.launch([sys.executable, "-c", "import time; time.sleep(30)"], 1.0, poll_s=0.2, log=quiet)
    assert r["killed"] and r["wall_s"] < 20 and r["rc"] != 0
    r2 = d.launch([sys.executable, "-c", "raise SystemExit(3)"], 30.0, poll_s=0.2, log=quiet)
    assert not r2["killed"] and r2["rc"] == 3


def test_the_disk_rule_stops_at_a_chunk_end_below_the_floor_and_keeps_the_inherited_answer(monkeypatch):
    d = _d()
    free = dict(gb=100.0)
    monkeypatch.setattr(d, "FREE_GB_FN", lambda path: free["gb"])
    base = lambda **kw: (lambda k_, info: "flags" if info.get("flag") else None)   # noqa: E731
    rule = d.disk_rule(base, "/x")(consecutive=3)
    assert rule(0, dict(flag=False)) is None and rule(0, dict(flag=True)) == "flags"
    free["gb"] = 19.9
    assert rule(1, dict(flag=False)).startswith("disk:") and rule(1, dict(flag=True)) == "flags"


def test_the_power_gate_refuses_battery_without_a_deviation(monkeypatch):
    d = _d()
    monkeypatch.setattr(d, "POWER_FN", lambda: dict(source="Battery", text=""))
    with pytest.raises(SystemExit):
        d.power_gate(None, log=quiet)
    assert d.power_gate("dev 1 (Arik's authorization)", log=quiet)["deviation"]
    monkeypatch.setattr(d, "POWER_FN", lambda: dict(source="AC", text=""))
    assert d.power_gate(None, log=quiet)["source"] == "AC"


# ==== the stage order (§10-12, §11-8) ============================================================================================================
def _toy_out(tmp_path, recs):
    out = str(tmp_path / "out")
    os.makedirs(out, exist_ok=True)
    for kk, rec in recs.items():
        with open(os.path.join(out, kk + ".json"), "w") as f_:
            json.dump(rec, f_)
    return out


def test_the_order_C0_then_D0_then_D80_then_the_gate_then_the_fine_arms(tmp_path):
    d = _d()
    out = _toy_out(tmp_path, {})
    d.order_check(out, "C0")
    with pytest.raises(SystemExit):
        d.order_check(out, "D80")
    out = _toy_out(tmp_path, {"W4b2d_D0": dict(state="fail")})
    with pytest.raises(SystemExit):
        d.order_check(out, "D80")
    out = _toy_out(tmp_path, {"W4b2d_D0": dict(state="pass")})
    d.order_check(out, "D80")
    for a_ in ("D160", "D320"):
        with pytest.raises(SystemExit):
            d.order_check(out, a_)
    out = _toy_out(tmp_path, {"W4b2d_gate": dict(D4_primary="fail")})
    with pytest.raises(SystemExit):
        d.order_check(out, "D160")
    out = _toy_out(tmp_path, {"W4b2d_gate": dict(D4_primary="pass")})
    d.order_check(out, "D160")


def test_the_native_allowance_refuses_an_arm_that_would_exceed_16_hours(tmp_path):
    d = _d()
    recs = {"W4b2d_gate": dict(D4_primary="pass"), "W4b2d_C0_launch": dict(child=dict(wall_s=180 * 60.0)),
            "W4b2d_D80_launch": dict(child=dict(wall_s=180 * 60.0)), "W4b2d_D160_launch": dict(child=dict(wall_s=240 * 60.0 + 1.0))}
    out = _toy_out(tmp_path, recs)
    with pytest.raises(SystemExit):
        d.order_check(out, "D320")


def test_a_stage_record_is_written_once_and_stages_refuse_without_B(tmp_path):
    d = _d()
    out = _toy_out(tmp_path, {})
    d._save(out, "W4b2d_x", dict(a=1))
    with pytest.raises(SystemExit):
        d._save(out, "W4b2d_x", dict(a=2))
    assert json.load(open(os.path.join(out, "W4b2d_x.json")))["a"] == 1
    for fn in (lambda: d.stage_D0(out, log=quiet), lambda: d.stage_gate(out, log=quiet), lambda: d.stage_E(out, log=quiet),
               lambda: d.stage_S(out, log=quiet), lambda: d.stage_M(out, "C0", log=quiet)):
        with pytest.raises(SystemExit):
            fn()


def test_stage_run_writes_the_arm_record_only_when_the_child_wrote_none_and_records_the_deadline(tmp_path, monkeypatch):
    d = _d()
    out = _toy_out(tmp_path, {"W4b2d_B": dict(all_pass=True, manifest=dict(source={}))})
    monkeypatch.setattr(d, "require_manifest", lambda out_, st: dict(pass_=True))
    monkeypatch.setattr(d, "POWER_FN", lambda: dict(source="AC", text=""))
    monkeypatch.setattr(d, "FREE_GB_FN", lambda path: 100.0)
    monkeypatch.setattr(d, "CAP_MIN", dict(d.CAP_MIN, C0=1.0 / 60.0))
    d.stage_run(out, "C0", log=quiet, child_cmd=[sys.executable, "-c", "import time; time.sleep(30)"])
    X = json.load(open(os.path.join(out, "W4b2d_C0.json")))
    L = json.load(open(os.path.join(out, "W4b2d_C0_launch.json")))
    assert X["outcome"].startswith("terminated at the deadline") and L["child"]["killed"] and not os.path.exists(os.path.join(out, d.LOCK))
    with pytest.raises(SystemExit):
        d.stage_run(out, "C0", log=quiet, child_cmd=[sys.executable, "-c", "pass"])
    monkeypatch.setattr(d, "FREE_GB_FN", lambda path: 10.0)
    with pytest.raises(SystemExit):
        d.stage_run(out, "D80", log=quiet, child_cmd=[sys.executable, "-c", "pass"])


# ==== read-only integrations on W4b-2u's archive (§10-4, §11-5) ========================================================================================
@pytest.fixture(scope="module")
def ref_parts():
    d = _d()
    return {a_: d.part_d(SRC_U, a_, ref=True) for a_ in ("Cid", "H", "Q")}


def test_the_reference_reading_reproduces_RD6_through_the_adapters(ref_parts):
    d = _d()
    with d.as_u():
        C = d.u._compare(ref_parts, "Cid", "Q", 1.0, "same")
        Hq = d.u._compare(ref_parts, "H", "Q", 1.0, "same")
    o_ = d.d1_obs(C["rows"], C["rows"])
    assert o_["state"] == "fail" and o_["n_keys"] == 1640 and o_["n_C"] == 652 and abs(o_["max_C"] - 37.5676378941) < 1e-9
    r2 = d.d2(C["rows"], C["rows"], d.p._parent_times(d.config_d(d.OUT)))
    assert {(c_["family"], c_["endpoint"]): c_["n"] for c_ in r2["cells"].values() if c_["scored"]} == d.D2_CELLS
    assert r2["cells"]["outlet@60"]["n"] == 2 and r2["state"] == "fail"                   # T = C_id: no cell halves
    assert d.d1_dense(C["dense_values"], C["dense_values"])["state"] == "fail"
    assert d.r6(Hq["rows"], Hq["rows"])["median"] == 1.0
    with open(os.path.join(SRC_U, "W4b2u_E.json"), "rb") as f_:
        import hashlib
        sha = hashlib.sha256(f_.read()).hexdigest()
    assert sha.startswith(d.E_SHA[0]) and sha.endswith(d.E_SHA[1])


def test_a_toy_C0_copied_from_C_id_reads_as_C_id_through_the_adapters(tmp_path, ref_parts):
    """The arm adapter on this package's names: C0's records and meter copied from C_id's (its run directory linked) read the same items,
    budgets, dense samples, D, V and completeness as W4b-2u's C_id, and D0's item part passes."""
    d = _d()
    out = str(tmp_path / "w4b2d")
    os.makedirs(out)
    os.symlink(os.path.join(SRC_U, "Cid"), os.path.join(out, "C0"))
    for src_, dst in (("W4b2u_Cid.json", "W4b2d_C0.json"), ("W4b2u_M_Cid.json", "W4b2d_M_C0.json")):
        os.symlink(os.path.join(SRC_U, src_), os.path.join(out, dst))
    os.symlink(os.path.join(SRC_U, "M_Cid_meter.npz"), os.path.join(out, "M_C0_meter.npz"))
    P0 = d.part_d(out, "C0")
    Pr = ref_parts["Cid"]
    assert P0["complete"] == Pr["complete"] and P0["D"]["pass_"] == Pr["D"]["pass_"] and P0["V"][0] == Pr["V"][0]
    assert d.id_items(P0, Pr, "C0", "Cid")["pass_"]
    parts = dict(ref_parts, C0=P0)
    with d.as_u():
        a_, b_ = d.u._compare(parts, "C0", "Q", 1.0, "same"), d.u._compare(parts, "Cid", "Q", 1.0, "same")
    assert [(r_["key"], r_["d"], r_["b"]) for r_ in a_["rows"]] == [(r_["key"], r_["d"], r_["b"]) for r_ in b_["rows"]]


def test_gates_arm_on_a_lag_arm_equals_W4b2p_gates():
    """W4b-2f's Z gates through the views on W4b-2u's C_id (a lag arm) equal W4b-2p's own per-arm gates, bit for bit."""
    d = _d()
    cfg = d.p.config()
    A = d.l2.load_arm(os.path.join(SRC_U, "Cid"), "Cid", cfg)
    A["extras"] = d.p.load_extras(A, cfg, SRC_U)
    B_ = copy.deepcopy({kk: w_ for kk, w_ in A.items() if kk not in ("Z",)})       # W4b-2p's per-arm gates on an untouched copy
    B_["Z"] = A["Z"]
    base = d.l2.z_arm(B_, cfg)
    M = d.p.m46_arm(B_, B_["extras"], cfg)
    z8 = d.p.z8_arm(B_, B_["extras"], cfg, SRC_U)
    z11 = d.p.z11_arm(B_, B_["extras"], cfg, base)
    g = d.gates_arm(A, cfg, SRC_U, "lag")
    assert g["pass_"] is bool(base["pass_"] and base["z4"]["pass_"] and base["z5"]["pass_"] and M["z7"]["pass_"] and z8["pass_"] and z11["pass_"])
    assert json.dumps(d.z.canon(g["gates"]), sort_keys=True) == json.dumps(d.z.canon(d.p._with_tols(base["gates"])), sort_keys=True)
    assert json.dumps(d.z.canon(g["z7"]), sort_keys=True) == json.dumps(d.z.canon(M["z7"]), sort_keys=True)
    assert json.dumps(d.z.canon(g["z8"]), sort_keys=True) == json.dumps(d.z.canon(z8), sort_keys=True)
    assert json.dumps(d.z.canon(g["z11"]), sort_keys=True) == json.dumps(d.z.canon(z11), sort_keys=True)
    assert g["pass_"]


def test_E_and_S_run_end_to_end_on_a_toy_archive_linked_to_C_id(tmp_path, monkeypatch):
    """E and S on a toy archive whose C0 and D80 are W4b-2u's C_id (linked, read only); B's binding stubbed. C0 (the lag) passes D4; D80
    has no M47 series, so its books and Z gates fail, D4-primary fails and the decision is 'not read'; D1 and D2 read T = C_id, so they fail
    (not unread); D160 and D320 have not run, so D4-sensitivity and D5 are unread; D3 and R5 read the timers."""
    d = _d()
    out = str(tmp_path / "w4b2d")
    os.makedirs(out)
    for a_ in ("C0", "D80"):
        os.symlink(os.path.join(SRC_U, "Cid"), os.path.join(out, a_))
        os.symlink(os.path.join(SRC_U, "W4b2u_Cid.json"), os.path.join(out, f"W4b2d_{a_}.json"))
        os.symlink(os.path.join(SRC_U, "W4b2u_M_Cid.json"), os.path.join(out, f"W4b2d_M_{a_}.json"))
        os.symlink(os.path.join(SRC_U, "M_Cid_meter.npz"), os.path.join(out, f"M_{a_}_meter.npz"))
    for kk, rec in (("W4b2d_C0_timer", dict(stage_wall_s=1000.0)), ("W4b2d_D80_timer", dict(stage_wall_s=1100.0)), ("W4b2d_D0", dict(state="pass")),
                    ("W4b2d_gate", dict(D4_primary="fail"))):
        with open(os.path.join(out, kk + ".json"), "w") as f_:
            json.dump(rec, f_)
    monkeypatch.setattr(d, "b_passed", lambda out_: dict(all_pass=True, manifest={}))
    monkeypatch.setattr(d, "require_manifest", lambda out_, st: dict(pass_=True))
    monkeypatch.setattr(d, "manifest_verify", lambda Mf: dict(pass_=True))
    d.stage_E(out, log=quiet)
    E = json.load(open(os.path.join(out, "W4b2d_E.json")))
    assert E["evidence"]["C0"]["d4"]["pass_"] is True, E["evidence"]["C0"]["d4"]
    assert "books" in E["evidence"]["D80"]["d4"]["failing"] and E["D4_primary"] == "fail" and E["D4_sensitivity"] == "unread"
    assert E["readings"]["D1"]["state"] == "fail" and E["readings"]["D2"]["state"] == "fail"
    assert E["readings"]["D1"]["obs"]["n_T"] == 652 and E["readings"]["R6"]["score"] in ("hit", "miss")
    assert all(v_["state"] == "report unread" for v_ in E["readings"]["D5"].values())
    assert E["pathway"]["state"].startswith("report unread")
    d.stage_S(out, log=quiet)
    S = json.load(open(os.path.join(out, "W4b2d_summary.json")))
    assert S["decision"]["row"] == "not read" and "D4_primary" in S["decision"]["failing"]
    assert S["D3"]["state"] == "pass" and abs(S["D3"]["ratio"] - 1.1) < 1e-12 and S["predictions"]["R5"] == "hit"
    assert S["D5"].startswith("report unread") and S["predictions"]["R2"] == "miss"
    with pytest.raises(SystemExit):
        d.stage_S(out, log=quiet)                                                    # written once


# ==== §8-2 (Arik's 'Post hoc gate2', 2026-11-19): the deck rule, gate2 beside the registered gate, B2 ================================================
def _toy_C0(tmp_path):
    out = str(tmp_path / "w4b2d")
    os.makedirs(out)
    os.symlink(os.path.join(SRC_U, "Cid"), os.path.join(out, "C0"))
    for src_, dst in (("W4b2u_Cid.json", "W4b2d_C0.json"), ("W4b2u_M_Cid.json", "W4b2d_M_C0.json")):
        os.symlink(os.path.join(SRC_U, src_), os.path.join(out, dst))
    os.symlink(os.path.join(SRC_U, "M_Cid_meter.npz"), os.path.join(out, "M_C0_meter.npz"))
    return out


def test_8_2_part_d_reads_this_packages_arms_with_W4b2u_general_deck_gate(tmp_path):
    """§8-2: an M47 arm's native runs carry other names than H32''s (its iterate counts differ), so C_id's identity rule (decks equal to
    H32''s by name) cannot hold; this package's arms read D through W4b-2u's general deck gate, the rule W4b-2u applied to H and Q. C0's
    identity with C_id is D0's job."""
    d = _d()
    out = _toy_C0(tmp_path)
    durs = d.u._durs_of_twin()
    with d.as_u():
        recs = d.u.booked_native(os.path.join(out, "C0"), "C0", durs)
        want = d.u._deck_part(out, "C0", recs, durs)
    P = d.part_d(out, "C0")
    assert json.dumps(d.z.canon(P["D"]), sort_keys=True) == json.dumps(d.z.canon(want), sort_keys=True)
    assert P["D"]["pass_"] and P["V"][0]
    assert not hasattr(d, "_deck_cid")                                             # the identity rule is no longer a reader of D


def test_8_2_the_fine_arms_follow_gate2_when_the_registered_gate_failed(tmp_path):
    d = _d()
    out = _toy_out(tmp_path, {"W4b2d_gate": dict(D4_primary="fail")})
    with pytest.raises(SystemExit):
        d.order_check(out, "D160")
    out = _toy_out(tmp_path, {"W4b2d_gate": dict(D4_primary="fail"), "W4b2d_gate2": dict(D4_primary="fail")})
    with pytest.raises(SystemExit):
        d.order_check(out, "D320")
    out = _toy_out(tmp_path, {"W4b2d_gate": dict(D4_primary="fail"), "W4b2d_gate2": dict(D4_primary="pass")})
    d.order_check(out, "D160")
    d.order_check(out, "D320")


def test_8_2_gate2_and_B2_need_their_registered_stage(tmp_path, monkeypatch):
    d = _d()
    out = _toy_out(tmp_path, {"W4b2d_B": dict(all_pass=True, manifest={})})
    monkeypatch.setattr(d, "require_manifest", lambda out_, st: dict(pass_=True))
    with pytest.raises(SystemExit):
        d.stage_gate(out, log=quiet, key="gate2")                                  # no registered gate
    out2 = _toy_out(tmp_path / "x", {})
    with pytest.raises(SystemExit):
        d.stage_B(out2, log=quiet, key="B2")                                       # no registered B
    assert d.STAGE_JSON["gate2"] == "W4b2d_gate2" and d.STAGE_JSON["B2"] == "W4b2d_B2"


def test_8_2_the_binding_follows_B2_once_it_exists(tmp_path):
    d = _d()
    out = _toy_out(tmp_path, {"W4b2d_B": dict(all_pass=True, manifest=dict(a=1))})
    assert d.b_key(out) == "B" and d.b_passed(out)["manifest"] == dict(a=1)
    out = _toy_out(tmp_path, {"W4b2d_B": dict(all_pass=True, manifest=dict(a=1)), "W4b2d_B2": dict(all_pass=False, manifest=dict(a=2))})
    assert d.b_key(out) == "B2"
    with pytest.raises(SystemExit):
        d.b_passed(out)                                                            # a failed B2 refuses; B does not stand in
    out = _toy_out(tmp_path, {"W4b2d_B": dict(all_pass=True, manifest=dict(a=1)), "W4b2d_B2": dict(all_pass=True, manifest=dict(a=2))})
    assert d.b_passed(out)["manifest"] == dict(a=2)


def test_8_2_S_reports_the_registered_and_the_post_hoc_decision(tmp_path, monkeypatch):
    """S keeps the registered gate's reading ('fail': the decision 'not read') and writes the post hoc reading beside it (gate2's D4-primary,
    which must equal E's), with both sets of predictions."""
    d = _d()
    out = str(tmp_path / "w4b2d")
    os.makedirs(out)
    E = dict(readings=dict(D1=dict(state="pass"), D2=dict(state="fail", wall_pass=True), D5={}, R6=dict(score="hit")), D4_primary="pass",
             D4_sensitivity="pass", evidence=dict(D80=dict(fb_iters_max=5), D160=dict(fb_iters_max=6), D320=dict(fb_iters_max=4)))
    for kk, rec in (("W4b2d_E", E), ("W4b2d_D0", dict(state="pass")), ("W4b2d_gate", dict(D4_primary="fail")), ("W4b2d_gate2", dict(D4_primary="pass")),
                    ("W4b2d_C0_timer", dict(stage_wall_s=1000.0)), ("W4b2d_D80_timer", dict(stage_wall_s=1100.0))):
        with open(os.path.join(out, kk + ".json"), "w") as f_:
            json.dump(rec, f_)
    monkeypatch.setattr(d, "b_passed", lambda out_: dict(all_pass=True, manifest={}))
    monkeypatch.setattr(d, "require_manifest", lambda out_, st: dict(pass_=True))
    monkeypatch.setattr(d, "manifest_verify", lambda Mf: dict(pass_=True))
    d.stage_S(out, log=quiet)
    S = json.load(open(os.path.join(out, "W4b2d_summary.json")))
    assert S["decision"]["row"] == "not read" and S["D4"]["registered_gate"] == "fail"
    assert S["decision_post_hoc"]["row"] == "partial" and S["D4"]["post_hoc"] == "pass"
    assert S["predictions"]["R2"] == "miss" and S["predictions_post_hoc"]["R2"] == "hit"
    assert "§8-2" in S["post_hoc"]


# ==== Codex's landed review (2026-11-19), findings 1 and 2: Z9 reported beside D4; D5 refuses malformed populations ==========================
def test_review1_gates_arm_reports_Z9_on_the_pending_view_beside_the_aggregate(monkeypatch):
    """Finding 1: W4b-2p's gates report Z9 (the class identities) apart from the per-arm Boolean; gates_arm reports it the same way, on the
    pending view c (class P = V + Pend + W + tau), and marks the halves and pairs inapplicable here."""
    d = _d()
    seen = {}

    def z_arm(A, cfg):
        return dict(pass_=True, gates=dict(Z0=dict(pass_=True), Z1=dict(pass_=True)), z4=dict(pass_=True), z5=dict(pass_=True), why=[])
    monkeypatch.setattr(d.l2, "z_arm", z_arm)
    monkeypatch.setattr(d.p, "m46_arm", lambda A, ex, cfg: dict(chunks=[], z7=dict(pass_=True, why=[])))
    monkeypatch.setattr(d.p, "z8_arm", lambda A, ex, cfg, src: dict(pass_=True, why=[]))
    monkeypatch.setattr(d.p, "z11_arm", lambda A, ex, cfg, base: dict(pass_=True, why=[]))
    monkeypatch.setattr(d.p, "z9_arm", lambda A, ex, cfg: seen.__setitem__("z9", A["view"]) or dict(pass_=False, families=dict(P=dict(pass_=False)), errors=[]))
    g = d.gates_arm(_toy_A(), {}, "/nonexistent", "lag")
    assert seen["z9"] == "c" and g["z9"]["pass_"] is False and g["pass_"] is True             # reported apart, not folded into the Boolean
    assert "halves" in g["inapplicable"] and "pairs" in g["inapplicable"]


def test_review1_Z9_on_W4b2u_C_id_through_the_views_equals_W4b2p_z9():
    d = _d()
    cfg = d.p.config()
    A = d.l2.load_arm(os.path.join(SRC_U, "Cid"), "Cid", cfg)
    A["extras"] = d.p.load_extras(A, cfg, SRC_U)
    B_ = copy.deepcopy({kk: w_ for kk, w_ in A.items() if kk not in ("Z",)})
    B_["Z"] = A["Z"]
    ref = d.p.z9_arm(B_, B_["extras"], cfg)
    g = d.gates_arm(A, cfg, SRC_U, "lag")
    assert g["z9"]["pass_"] is True and json.dumps(d.z.canon(g["z9"]["families"]), sort_keys=True) == json.dumps(d.z.canon(ref["families"]), sort_keys=True)


def test_review1_load_d_carries_the_arm_E_items_into_the_extras(tmp_path):
    d = _d()
    out = _toy_C0(tmp_path)
    cfg = d.config_d(out)
    items = [it for it in json.load(open(os.path.join(SRC_U, "W4b2u_E.json")))["runs"]["Cid"]["items"]]
    items = [dict(it, values={"C0": (it.get("values") or {}).get("Cid")}) for it in items]
    A = d.load_d(out, "C0", cfg, E_items=items)
    assert len(A["extras"]["E_items"]) == len(items) and len(A["extras"]["states"]) > 1


@pytest.mark.parametrize("how", ["ok", "duplicate", "nan", "missing", "budget"])
def test_review2_D5_refuses_a_malformed_population(how):
    """Finding 2: a duplicate key, a nonfinite difference, a missing item or a changed budget makes the population 'report unread' (the
    expected keys and the frozen budgets are the reference comparison's)."""
    d = _d()
    k_ = [("P", "row", n_, "0.333316") for n_ in range(4)]
    mk = lambda xs, b=1.0: _rows({kk: (x, b) for kk, x in zip(k_, xs)})            # noqa: E731
    obs = {"T-D160": mk([3.0, -2.0, 0.5, 0.0]), "D160-D320": mk([1.0, -1.5, 0.2, 0.0]), "D320-Q": mk([0.5, 0.5, 0.5, 0.5]), "T-H": mk([1, 1, 1, 1])}
    ref = mk([9, 9, 9, 9])
    rows = copy.deepcopy(obs["T-H"])
    if how == "duplicate":
        rows = rows + [rows[0]]
    elif how == "nan":
        rows[1]["d"] = float("nan")
    elif how == "missing":
        rows = rows[1:]
    elif how == "budget":
        rows[2]["b"] = 2.0
    obs["T-H"] = rows
    dn = {nm: _dense(d_=w_) for nm, w_ in (("T-D160", 2.0), ("D160-D320", 1.0), ("D320-Q", 0.5), ("T-H", 0.5))}
    r = d.d5(obs, dn, ref_obs=ref, ref_dense=_dense(d_=3.0))
    assert r["OBS"]["state"] == ("read" if how == "ok" else "report unread"), (how, r["OBS"])
    assert all(r[kd]["state"] == "read" for kd in d.D_KINDS)
    dn2 = dict(dn)
    v_ = dict(dn2["T-D160"])
    v_[next(iter(v_))] = (float("nan"), 1.0)
    dn2["T-D160"] = v_
    assert d.d5(obs if how == "ok" else {nm: mk([0, 0, 0, 0]) for nm in obs}, dn2, ref_obs=ref, ref_dense=_dense(d_=3.0))["V_F rows"]["state"] == "report unread"
