"""W4b-3d (prereg docs/plans/2026-12-10-W4b-3d-capture-iteration-prereg.md, amended §11 and §12): the driver's tests, written before the
code. The driver is `parflow/cases/w4b3d.py`. Stage A's pure readers on synthetic records: the gap label and its precedence (§11-1, §12-2),
the fixed component's guarded ratios, the cap decision table and the acceptance (§11-2, §12-1), the supplement's sources (§12-6), G-A's
added checks (§11-7). Stage B's helpers: the arms' configurations, the statuses and the lineage reading (§11-4, §12-3), the quarter's
remainder and gate (§11-6), BM's prefix and BR's first-evaluation identity (§12-4), the dry check's first-quarter view (§12-5), the frozen
scoring (§11-3, §12-1, §12-3), the allowance. The archive tests (skipped without the archives) check structure only -- no registered
reading is computed."""
import json
import math
import os

import numpy as np
import pytest

from test_w4b_extensions import _ladder                                    # noqa: E402
from test_w4b3c import _ev, _lineage, GEO, _launch3                        # noqa: E402

SRC = os.path.expanduser("~/parflow-runs/w4b3b_a3")
DRY = os.path.expanduser("~/parflow-runs/w4b3c_a2")


def _m():
    _ladder()
    import w4b3d
    return w4b3d


def _need(*paths):
    for p_ in paths:
        if not os.path.exists(p_):
            pytest.skip(f"archive absent: {p_}")


# ---- synthetic records -------------------------------------------------------------------------------------------------------------------
def _m47(A, T, R=None, c=None, P=None):
    n = len(A)
    gap = [abs(float(a) - float(t)) for a, t in zip(A, T)]
    return dict(delivered_m3=[float(x) for x in A], target_m3=[float(x) for x in T], capture_m3=[float(x) for x in (R if R is not None else T)],
                carry_in_m3=[float(x) for x in (c or [0.0] * n)], plan_m3=[float(x) for x in (P or A)], drain_evaluated_m3=[0.0] * n,
                cap_resid_m3=max(gap), cap_resid_scaled=max(gap) / 1e-7, converged_capture=max(gap) <= 1e-7, limiting="capture:0")


def _rec(it, A, T, r=0.5, **kw):
    rec = dict(k=0, attempt=0, it=it, t=0.1, dt=0.001, resid_max=r, limiting="far:1:0", host=dict(run_name=f"c0005r{it}p1a0"),
               m47=_m47(A, T))
    rec.update(kw)
    return rec


def _att(seq, r=0.5):
    """An attempt from a list of (A, T) per evaluation."""
    return dict(id=1, evals=[_rec(i, A, T, r=r) for i, (A, T) in enumerate(seq)])


def _geo_seq(e0, q, n=8, seg=1, nseg=3):
    """Evaluations whose gap at segment `seg` is e0 q^i (A = T + gap), the other segments without a gap."""
    out = []
    for i in range(n):
        T = [0.01] * nseg
        A = list(T)
        A[seg] = T[seg] + e0 * q ** i
        out.append((A, T))
    return out


# ==== D1: the gap label, its precedence and the reported ratios (§11-1, §12-2) ===============================================================
def test_D1_a_uniform_decrease_and_its_ratios():
    m = _m()
    g = m.gap_reading(_att(_geo_seq(1e-4, 0.5)))
    assert g["label"] == "uniform observed decrease" and len(g["E"]) == 8 and g["E_argmax"] == [1] * 8
    assert g["E_ratios"] == pytest.approx([0.5, 0.5, 0.5]) and g["max_abs_ratio"] == pytest.approx(0.5)
    assert g["cumulative"] == pytest.approx(0.125) and g["fixed_seg"] == 1


def test_D1b_one_increase_in_the_last_three_is_mixed():
    m = _m()
    seq = _geo_seq(1e-4, 0.5)
    A, T = seq[6]
    seq[6] = ([A[0], T[1] + 1e-3, A[2]], T)                                   # E rises at the 6th transition
    assert m.gap_reading(_att(seq))["label"] == "mixed or nondecreasing"
    flat = _geo_seq(1e-4, 1.0)
    assert m.gap_reading(_att(flat))["label"] == "mixed or nondecreasing"     # a ratio of 1 is not a decrease


def test_D1c_the_precedence_converged_then_read_then_not_read():
    m = _m()
    two = [([0.01, 0.01 + 1e-5], [0.01, 0.01]), ([0.01, 0.01 + 5e-8], [0.01, 0.01])]
    assert m.gap_reading(_att(two))["label"] == "capture-converged"         # a terminal E <= 1e-7, whatever the number of evaluations
    three = _geo_seq(1e-4, 0.5, n=3)
    assert m.gap_reading(_att(three))["label"] == "not read"                  # fewer than four evaluations
    z = _geo_seq(1e-4, 0.5)
    z[4] = ([0.01, 0.01, 0.01], [0.01, 0.01, 0.01])                           # E_{last-3} = 0
    assert m.gap_reading(_att(z))["label"] == "not read"
    nn = _geo_seq(1e-4, 0.5)
    nn[7] = ([0.01, float("nan"), 0.01], [0.01, 0.01, 0.01])
    assert m.gap_reading(_att(nn))["label"] == "not read"


def test_D1d_the_fixed_component_is_guarded_apart_and_never_suppresses_the_label():
    m = _m()
    seq = []
    for i in range(8):                                                       # segment 0 holds the terminal gap; segment 1 the largest early
        T = [0.01 + 1e-6 * i, 0.02, 0.0]
        A = [T[0] + 2e-4 * 0.5 ** i, 0.02 + 4e-3 * 0.3 ** i, 0.0]
        seq.append((A, T))
    seq[5] = ([seq[4][0][0], seq[5][0][1], 0.0], seq[5][1])                  # no change of A on segment 0 at the 5th transition
    g = m.gap_reading(_att(seq))
    assert g["fixed_seg"] == 0 and g["label"] in ("uniform observed decrease", "mixed or nondecreasing")
    assert g["fixed_ratios"][0] == "unavailable"                             # the transition 4 -> 5 among the last four
    i, j = 6, 7
    want = (seq[j][1][0] - seq[i][1][0]) / (seq[j][0][0] - seq[i][0][0])
    assert g["fixed_ratios"][2] == pytest.approx(want)                       # (T_{i+1} - T_i) / (A_{i+1} - A_i)
    assert g["E_argmax"][0] == 1 and g["E_argmax"][-1] == 0 and g["gap_changes"] >= 1
    assert g["clipped"] == [1] * 8                                            # segment 2's target is 0 (clipped) at every evaluation


def test_D1e_a_tie_selects_the_lowest_index():
    m = _m()
    seq = [([1.5, 2.5], [1.0, 2.0])] * 4                                     # exact binary gaps of 0.5 on both segments
    assert m.gap_reading(_att(seq))["fixed_seg"] == 0


# ==== D2: the cap decision table, the acceptance, the quarter's label (§11-2, §12-1) ========================================================
def _m49(cells, cap, pieces, scale=1.0):
    return dict(mode="refresh", m=2, scale=scale, cells=[list(c_) for c_ in cells], cap_m_d=list(cap), pieces=pieces)


def _piece(d, W, req=None, drain=None, capture=None):
    n = len(W)
    return dict(d=d, W_start_m=list(W), request_m_d=list(req or [1.0] * n), drain_m_d=list(drain or [1.0] * n),
                capture_m3=list(capture if capture is not None else [x * d for x in (drain or [1.0] * n)]), pos_m_d=[0.0] * n,
                removed_m3=[0.0] * n, spill_m_d=[0.0] * n, top_m_d=[0.0] * n)


CELLS = [(0, 5), (0, 6), (1, 5)]


@pytest.mark.parametrize("W, cap, d, want", [
    (0.002, 2.0, 0.0005, "cap-active"), (0.0005, 2.0, 0.0005, "pond-active"), (0.001, 2.0, 0.0005, "tie"),
    (0.0, 2.0, 0.0005, "no demand"), (0.001, 0.0, 0.0005, "cap-blocked"), (0.001, 2.0, 0.0, "invalid"),
    (float("nan"), 2.0, 0.0005, "invalid"), (0.001, float("inf"), 0.0005, "invalid")])
def test_D2_the_pair_decision_table(W, cap, d, want):
    m = _m()
    rec = dict(m49=_m49(CELLS, [cap] * 3, [_piece(d, [W] * 3)] * 2))
    t = m.cap_table(rec, [(0, 5)], area=1.0)
    assert [p_["label"] for p_ in t["pairs"]] == [want, want]                 # one cell, two pieces


def test_D2b_the_quarters_label():
    m = _m()
    act, pond = _piece(0.0005, [0.002, 0.002, 0.002]), _piece(0.0005, [0.0005, 0.0005, 0.0005])
    assert m.cap_table(dict(m49=_m49(CELLS, [2.0] * 3, [act, act])), [(0, 5), (0, 6)], 1.0)["label"] == "cap-active"
    assert m.cap_table(dict(m49=_m49(CELLS, [2.0] * 3, [pond, pond])), [(0, 5), (0, 6)], 1.0)["label"] == "pond-active"
    assert m.cap_table(dict(m49=_m49(CELLS, [2.0] * 3, [act, pond])), [(0, 5), (0, 6)], 1.0)["label"] == "mixed"
    blk = _m49(CELLS, [0.0, 2.0, 2.0], [act, act])
    assert m.cap_table(dict(m49=blk), [(0, 5), (0, 6)], 1.0)["label"] == "cap-active"   # cap-blocked counts with cap-active
    tie = _piece(0.0005, [0.001, 0.002, 0.002])
    assert m.cap_table(dict(m49=_m49(CELLS, [2.0] * 3, [tie, act])), [(0, 5), (0, 6)], 1.0)["label"] == "mixed"   # a tie: mixed
    nod = _piece(0.0005, [0.0, 0.0, 0.0])
    assert m.cap_table(dict(m49=_m49(CELLS, [2.0] * 3, [nod, nod])), [(0, 5)], 1.0)["label"] == "no demand"
    bad = _piece(0.0, [0.002, 0.002, 0.002])
    assert m.cap_table(dict(m49=_m49(CELLS, [2.0] * 3, [bad, act])), [(0, 5)], 1.0)["label"] == "unavailable"
    assert m.cap_table(dict(m49=_m49(CELLS, [2.0] * 3, [act, act])), [], 1.0)["label"] == "unavailable"          # no sump cells (the drywell)
    assert m.cap_table(dict(), [(0, 5)], 1.0)["label"] == "unavailable"                                            # no M49 block
    assert m.cap_table(dict(m49=_m49(CELLS, [2.0] * 3, [act, act])), [(3, 3)], 1.0)["label"] == "unavailable"     # a cell not covered


def test_D2c_the_acceptance_is_reported_apart():
    m = _m()
    d_, a_ = 0.0005, 2.0
    full = _piece(d_, [0.002] * 3, drain=[1.5] * 3, capture=[1.5 * d_ * a_] * 3)
    short = _piece(d_, [0.002] * 3, drain=[1.5] * 3, capture=[1.0 * d_ * a_] * 3)
    over = _piece(d_, [0.002] * 3, drain=[1.5] * 3, capture=[2.0 * d_ * a_] * 3)
    zero = _piece(d_, [0.002] * 3, drain=[0.0] * 3, capture=[0.0] * 3)
    acc = lambda p_: m.cap_table(dict(m49=_m49(CELLS, [2.0] * 3, [p_, p_])), [(0, 5)], a_)["pairs"][0]["acceptance"]   # noqa: E731
    assert (acc(full), acc(short), acc(over), acc(zero)) == ("full acceptance", "shortfall", "excess", "no scaled demand")
    assert m.cap_table(dict(m49=_m49(CELLS, [2.0] * 3, [short, short])), [(0, 5)], a_)["label"] == "cap-active"    # not used by the label


# ==== D3: the supplement's sources (§11-8, §12-6) ===========================================================================================
def _full_rec(it, contact="lumped", wet=0.0, u=1.0, head=(True, False, False), branch="head", V=0.5):
    n = 21
    sl = [None] * n
    sl[20] = dict(head=list(head), gross_in=[0.0] * len(head), gross_out=[0.0] * len(head), shares=None)
    rec = _rec(it, [0.01] * n, [0.01] * n, resid_raw_m=[0.1 * (it + 1), -0.2, 0.3])
    rec.update(full_seg=[False] * 20 + [True], network_full=False, contact=[contact] * n, contact_dry=["noflow"] * n, wet_frac=[wet] * n,
               u_sum=[u] * n, wl=dict(books=dict(V_end=[V] * n), slices=sl, branch=[branch] * n),
               m49=_m49(CELLS, [2.0] * 3, [_piece(0.0005, [0.001 * (it + 1)] * 3)] * 2))
    return rec


def test_D3_the_supplement_per_evaluation_and_its_switches():
    m = _m()
    vmax = [1.0] * 21
    evs = [_full_rec(0), _full_rec(1, contact="head", wet=0.2, u=-1.0, head=(False, False, True), V=1.0)]
    S = m.supplement(dict(id=1, evals=evs), names=["a", "far:1:0", "c"], vmax=vmax, cells_gap=[(0, 5)], gap_seg=0)
    s0, s1 = S["evals"]
    assert s0["fill"][0] == 0.5 and s1["fill"][20] == 1.0 and s0["ponds"] == [[0.001, 0.001]] and s1["ponds"] == [[0.002, 0.002]]
    assert s1["contact_switch"] == list(range(21)) and s0["contact_switch"] == []
    assert s1["wet_switch"] == list(range(21)) and s1["u_switch"] == list(range(21))                # reported apart, never merged
    assert s0["dw_head"] == [0] and s0["dw_complement"] == [1, 2] and s1["dw_head"] == [2]
    assert s0["head_traj"] == pytest.approx(-0.2) and s0["cap_traj"] == pytest.approx(0.0) and s0["branch"][0] == "head"
    gone = dict(_full_rec(2))
    gone.pop("wl")
    S2 = m.supplement(dict(id=2, evals=[gone]), names=["a", "far:1:0", "c"], vmax=vmax, cells_gap=[(0, 5)], gap_seg=0)
    assert S2["evals"][0]["fill"] == "unavailable" and S2["evals"][0]["dw_head"] == "unavailable"
    S3 = m.supplement(dict(id=3, evals=[_full_rec(0)]), names=["a", "c"], vmax=vmax, cells_gap=[(0, 5)], gap_seg=0)
    assert S3["evals"][0]["head_traj"] == "unavailable"                       # the limiter is not in names


def test_D3b_the_family_and_component_marks():
    m = _m()
    evs = [_rec(0, [0.01, 0.01 + 1e-5], [0.01, 0.01], r=500.0), _rec(1, [0.01, 0.01 + 1e-5], [0.01, 0.01], r=5.0, limiting="far:2:0")]
    F = m.family_marks(dict(id=1, evals=evs))
    assert F["family"] == ["head", "capture"] and F["family_changes"] == [1] and F["head_limiter_changes"] == [1]


# ==== D4: G-A's added checks (§11-7) ========================================================================================================
def test_D4_GA_extra_checks_dimensions_fields_and_M49_coverage():
    m = _m()
    sump = [(0, 5), (0, 6), (1, 5)]
    good = _full_rec(0)
    assert m.ga_extra(dict(id=1, evals=[good]), sump, n_seg=21)["pass_"] is True
    short = dict(good, m47=dict(good["m47"], target_m3=[0.0] * 20))
    assert m.ga_extra(dict(id=1, evals=[short]), sump, n_seg=21)["pass_"] is False
    nom = {k_: x for k_, x in good.items() if k_ != "m49"}
    assert m.ga_extra(dict(id=1, evals=[nom]), sump, n_seg=21)["pass_"] is False
    cov = dict(good, m49=_m49(CELLS[:2], [2.0] * 2, [_piece(0.0005, [0.001] * 2)] * 2))
    assert m.ga_extra(dict(id=1, evals=[cov]), sump, n_seg=21)["pass_"] is False          # a sump cell not covered
    one = dict(good, m49=dict(good["m49"], pieces=good["m49"]["pieces"][:1]))
    assert m.ga_extra(dict(id=1, evals=[one]), sump, n_seg=21)["pass_"] is False          # m = 2 pieces required
    nof = dict(good, m47={k_: x for k_, x in good["m47"].items() if k_ != "plan_m3"})
    assert m.ga_extra(dict(id=1, evals=[nof]), sump, n_seg=21)["pass_"] is False


def test_D4b_GA_checks_the_stream_segment_order():
    m = _m()
    assert m.sids_check(list(range(21)), list(range(21)))["pass_"] is True
    assert m.sids_check(list(range(20)) + [21], list(range(21)))["pass_"] is False
    assert m.sids_check(None, list(range(21)))["pass_"] is False


# ==== D5: the arms' configurations (§4, §11-6) ==============================================================================================
def test_D5_BM_and_BR_differ_from_B0_in_one_setting_each():
    m = _m()
    for case in ("rc_clay_dry",):
        b0, br, bm = (m.arm_kw(case, a_) for a_ in ("B0", "BR", "BM"))
        assert b0 == m.c3.g3flag_kw(case)
        assert m.kw_diff(b0, bm) == {"feedback.max_iter"} and b0["feedback"]["max_iter"] == 8 and bm["feedback"]["max_iter"] == 32
        assert m.kw_diff(b0, br) == {"feedback.capture_relax"} and "capture_relax" not in b0["feedback"] and br["feedback"]["capture_relax"] == 0.5
    with pytest.raises(ValueError):
        m.arm_kw("rc_clay_dry", "BX")


# ==== D6: the statuses (§11-4, §12-3) =======================================================================================================
def _stream(d, commits, t_end=0.101, n_eval=3, flagged=False, R_last=0.5, cap_last=0.0, end=True, retained=True):
    _ladder()
    import w4b_ladder as w
    d.mkdir(parents=True, exist_ok=True)
    ev = [dict(event="header", schema=w.ITERATES_JSONL_SCHEMA), dict(event="names", names=["far:1:0"])]
    for k in range(commits):
        for i in range(n_eval):
            last = i == n_eval - 1
            ev.append(dict(event="iterate", rec=dict(k=k, attempt=0, it=i, t=0.1, dt=0.001, resid_max=(R_last if last else 5.0),
                                                     m47=dict(cap_resid_m3=(cap_last if last else 1e-5)), limiting="far:1:0")))
        if retained:
            ev.append(dict(event="accept", k=k, attempt=0, it=n_eval - 1, t=0.1, dt=0.001, flagged=flagged))
        ev.append(dict(event="chunk_commit", k=k, t=0.1, dt=0.001, t_end=t_end, flagged=flagged))
    if end:
        ev.append(dict(event="end", status="ok", stopped=None, n_records=commits * n_eval))
    (d / "iterates.jsonl").write_text("".join(json.dumps(e_) + "\n" for e_ in ev))
    return str(d)


def test_D6_the_execution_outcome_from_the_record_and_the_stream(tmp_path):
    m = _m()
    t1 = 0.101
    ok = m.stream_status(_stream(tmp_path / "ok", 1), t1)
    assert m.arm_status("ran", ok) == "success"
    fl = m.stream_status(_stream(tmp_path / "fl", 1, flagged=True, R_last=0.5, cap_last=5e-7), t1)
    assert m.arm_status("ran", fl) == "flagged"
    inc = m.stream_status(_stream(tmp_path / "inc", 1, flagged=True, R_last=0.5, cap_last=5e-8), t1)
    assert m.arm_status("ran", inc) == "invalid completion"                  # flagged with R_combined <= 1
    two = m.stream_status(_stream(tmp_path / "two", 2), t1)
    assert m.arm_status("ran", two) == "invalid completion"                  # a wrong commit count
    early = m.stream_status(_stream(tmp_path / "early", 1, t_end=0.1005), t1)
    assert m.arm_status("ran", early) == "invalid completion"                # a wrong endpoint
    none = m.stream_status(_stream(tmp_path / "none", 0, end=False), t1)
    assert m.arm_status("aborted", none) == "aborted" and m.arm_status("censored (deadline)", none) == "censored"
    assert m.arm_status("not attempted (allowance)", None) == "censored"
    assert m.arm_status("censored (deadline)", m.stream_status(_stream(tmp_path / "rec", 1, end=False), t1)) == "success"   # (m) recovered
    assert m.arm_status("aborted", m.stream_status(_stream(tmp_path / "rec2", 1, flagged=True, cap_last=5e-7), t1)) == "flagged"
    assert m.arm_status("error: RuntimeError('x')", ok) == "crash" and m.arm_status(None, None) == "unrun (stage stopped)"


@pytest.mark.parametrize("b0, br, bm, want", [
    (True, "success", "success", "either"), (True, "flagged", "success", "budget"), (True, "aborted", "success", "budget"),
    (True, "success", "flagged", "relaxation"), (True, "flagged", "aborted", "neither"), (True, "censored", "flagged", "partial"),
    (True, "success", "censored", "partial"), (False, "success", "success", "unread"), (True, "unrun (stage stopped)", "flagged", "partial")])
def test_D6b_the_lineage_reading(b0, br, bm, want):
    assert _m().lineage_reading(b0, br, bm) == want


# ==== D7: the frozen scoring (§11-3, §12-1, §12-3) ==========================================================================================
U, MX, CC, NR = "uniform observed decrease", "mixed or nondecreasing", "capture-converged", "not read"


@pytest.mark.parametrize("name, inp, want", [
    ("P1", dict(labels=[U] * 5 + [MX] * 2), "hit"), ("P1", dict(labels=[U] * 4 + [MX] * 3), "miss"),
    ("P1", dict(labels=[U] * 4 + [MX, CC, NR]), "unscored"), ("P1", dict(labels=[U] * 4 + [MX, CC, CC]), "miss"),
    ("P1", dict(labels=[NR] * 7), "unscored"), ("P1", dict(labels=[U] * 7), "hit"),
    ("P2", dict(labels=["cap-active"] * 5 + ["mixed"] * 2), "hit"), ("P2", dict(labels=["cap-active"] * 4 + ["pond-active", "mixed", "no demand"]), "miss"),
    ("P2", dict(labels=["cap-active"] * 4 + ["unavailable"] * 3), "unscored"), ("P2", dict(labels=["cap-active"] * 4 + ["pond-active", "unavailable", "mixed"]), "unscored"),
    ("P3", dict(arms=[("success", True)] * 3), "hit"), ("P3", dict(arms=[("success", True)] * 2 + [("flagged", True)]), "miss"),
    ("P3", dict(arms=[("success", True)] * 2 + [("aborted", True)]), "miss"), ("P3", dict(arms=[("success", True)] * 2 + [("flagged", False)]), "unscored"),
    ("P3", dict(arms=[("success", True)] * 2 + [("censored", True)]), "unscored"), ("P3", dict(arms=[("flagged", True), ("censored", True), ("censored", True)]), "miss"),
    ("P4", dict(arms=[("flagged", True)] * 3), "hit"), ("P4", dict(arms=[("flagged", True), ("aborted", True), ("flagged", True)]), "hit"),
    ("P4", dict(arms=[("flagged", True)] * 2 + [("success", True)]), "miss"), ("P4", dict(arms=[("flagged", True)] * 2 + [("success", False)]), "unscored"),
    ("P4", dict(arms=[("flagged", True)] * 2 + [("censored", True)]), "unscored"), ("P4", dict(arms=[("success", True), ("censored", True), ("crash", True)]), "miss"),
])
def test_D7_the_frozen_scoring(name, inp, want):
    assert _m().score(name, inp) == want


# ==== D8: the quarter's remainder and the record identities (§11-6, §12-4) ==================================================================
def test_D8_the_quarters_remainder_by_the_recursive_split():
    m = _m()
    A = m.c3.attempts_of(_lineage(GEO(100, 0.9), GEO(50, 0.9), GEO(25, 0.9)))
    L = m.c3.lineages(A)[10]
    rq = m.quarter_remainder(L, A, 12)
    assert [x[1:] for x in rq] == [[2, 11], [1, 10]] and [x[0] for x in rq] == pytest.approx([0.001, 0.002])
    assert [x[1:] for x in m.quarter_remainder(L, A, 13)] == [[1, 10]]       # a second quarter: only the root's second child


def _evals(n, k=0, retained_last=True, omega_last=None):
    out = []
    for i in range(n):
        r_ = dict(k=k, attempt=0, it=i, t=0.1, dt=0.001, resid_max=5.0 - 0.1 * i, omega_in=0.5, omega_out=(0.6 if i < n - 1 else omega_last),
                  m47=_m47([0.01, 0.01 + 1e-5 * 0.5 ** i], [0.01, 0.01]), host=dict(run_name=f"c0096r{i}p1a0" if i else "c0096p1a0"),
                  retained=(retained_last and i == n - 1))
        out.append(r_)
    return out


def test_D8b_BMs_prefix_identity_with_B0():
    m = _m()
    b0 = _evals(8, retained_last=True, omega_last=None)
    bm = _evals(12, retained_last=False)
    bm[7] = dict(bm[7], omega_out=0.6, retained=False)
    assert m.prefix_equal(bm, b0, 8)["pass_"] is True
    bad = [dict(x) for x in bm]
    bad[3] = dict(bad[3], resid_max=9.0)
    assert m.prefix_equal(bad, b0, 8)["pass_"] is False
    bad = [dict(x) for x in bm]
    bad[5] = dict(bad[5], omega_out=0.7)
    assert m.prefix_equal(bad, b0, 8)["pass_"] is False                    # omega_out equal through evaluation 7
    bad = [dict(x) for x in bm]
    bad[7] = dict(bad[7], omega_out=None)
    assert m.prefix_equal(bad, b0, 8)["pass_"] is False                    # BM's eighth must continue (a finite omega_out)
    b0x = [dict(x) for x in b0]
    b0x[7] = dict(b0x[7], retained=False)
    assert m.prefix_equal(bm, b0x, 8)["pass_"] is False                    # B0's eighth must be the retained limit
    assert m.prefix_equal(bm[:7], b0, 8)["pass_"] is False
    b0y = [dict(x) for x in b0]
    b0y[7] = dict(b0y[7], omega_in=0.9)
    assert m.prefix_equal(bm, b0y, 8)["pass_"] is False                    # omega_in at the eighth too


def test_D8c_BRs_first_evaluation_identity_with_B0():
    m = _m()
    b0 = _evals(8, retained_last=True)
    br = _evals(5, retained_last=True, omega_last=None)
    br[1] = dict(br[1], m47=_m47([0.01, 0.01 + 7e-6], [0.01, 0.01]))      # the relaxed delivery from evaluation 2 differs
    assert m.first_equal(br, b0)["pass_"] is True
    bad = [dict(x) for x in br]
    bad[0] = dict(bad[0], omega_out=0.61)
    assert m.first_equal(bad, b0)["pass_"] is False                        # the outgoing head update
    assert m.first_equal([], b0)["pass_"] is False


# ==== D9: one evaluation's host evidence, from both inventories (§12-4 with §11-8's join) ===================================================
def _host_dir(d, booked, rejected, outcome="completed"):
    """A run directory: coupled.npz with rows and piece rows split between the booked and rejected inventories, the work log, the decks."""
    d.mkdir(parents=True, exist_ok=True)
    rows, rrows, prows, rprows, wl = [], [], [], [], []
    for (nm, where) in [(x, "b") for x in booked] + [(x, "r") for x in rejected]:
        base = dict(name=f"{nm}p1a0", chunk=96, attempt=0, resid=1e-9, rejections=0)
        pieces = [dict(base, name=f"{nm}p{p_}a0", piece=p_) for p_ in (0, 1)]
        if where == "b":
            rows.append(base)
            prows.extend(pieces)
        else:
            rrows.append([0, base])
            rprows.extend(pieces)
        for p_ in (0, 1):
            wl.append(dict(name=f"{nm}p{p_}a0", outcome=outcome, rung=0, piece=p_, k=96, rej=0, retry=0, t=0.1, dt=0.0005, attempt_id=None))
            _launch3(d, f"{nm}p{p_}a0", "c0095p1a0.out.press.00001.pfb")
    np.savez(d / "coupled.npz", rows=np.array(json.dumps(rows)), rejected_rows=np.array(json.dumps(rrows)),
             piece_rows=np.array(json.dumps(prows)), rejected_piece_rows=np.array(json.dumps(rprows)), host_work_log=np.array(json.dumps(wl)))
    return str(d)


def test_D9_an_evaluations_host_evidence_is_read_from_both_inventories(tmp_path):
    m = _m()
    rec = dict(host=dict(run_name="c0096r7p1a0"))
    a = _host_dir(tmp_path / "b0", booked=["c0096r7"], rejected=[f"c0096r{i}" if i else "c0096" for i in range(7)])
    b = _host_dir(tmp_path / "bm", booked=[], rejected=[f"c0096r{i}" if i else "c0096" for i in range(9)])
    ea, eb = m.host_evidence(a, rec), m.host_evidence(b, rec)
    assert len(ea["rows"]) == 1 and len(ea["piece_rows"]) == 2 and len(ea["launches"]) == 2
    assert m.host_evidence_equal(a, rec, b, rec)["pass_"] is True
    c = _host_dir(tmp_path / "bx", booked=[], rejected=[f"c0096r{i}" if i else "c0096" for i in range(9)], outcome="failed")
    assert m.host_evidence_equal(a, rec, c, rec)["pass_"] is False         # a work-log outcome differs
    os.remove(os.path.join(b, "c0096r7p0a0.out.txt"))
    assert m.host_evidence_equal(a, rec, b, rec)["pass_"] is False         # the launch evidence differs
    e = _host_dir(tmp_path / "be", booked=[], rejected=["c0096"])
    assert m.host_evidence_equal(a, rec, e, rec)["pass_"] is False         # no evidence for the evaluation


# ==== D10: the dry check's first-quarter view (§12-5) =======================================================================================
def _replay_dir(d, n_chunks=2, n_eval=2):
    """A two-chunk replay: a stream, coupled.npz (series, rows, pieces, M49 book, work log), checkpoints, the decks."""
    _ladder()
    import w4b_ladder as w
    import w4b3c as c3
    d.mkdir(parents=True, exist_ok=True)
    (d / "checkpoints").mkdir()
    ev, rows, prows, wl, m49 = [dict(event="header", schema=w.ITERATES_JSONL_SCHEMA)], [], [], [], []
    for k in range(n_chunks):
        hc = 96 + k
        for i in range(n_eval):
            nm = f"c{hc:04d}" + (f"r{i}" if i else "")
            ev.append(dict(event="iterate", rec=dict(k=k, attempt=0, it=i, t=0.1 + 0.001 * k, dt=0.001, resid_max=0.5, limiting="far:1:0",
                                                     m47=dict(cap_resid_m3=0.0), host=dict(run_name=f"{nm}p1a0"))))
            for p_ in (0, 1):
                wl.append(dict(name=f"{nm}p{p_}a0", outcome="completed", rung=0, piece=p_, k=hc, rej=i, retry=0, t=0.1, dt=0.0005, attempt_id=None))
                _launch3(d, f"{nm}p{p_}a0", "c0095p1a0.out.press.00001.pfb")
        last = f"c{hc:04d}" + (f"r{n_eval - 1}" if n_eval > 1 else "")
        rows.append(dict(name=f"{last}p1a0", chunk=hc, attempt=0, resid=1e-9, rejections=n_eval - 1))
        prows.extend(dict(name=f"{last}p{p_}a0", chunk=hc, piece=p_, attempt=0, resid=1e-9, rejections=n_eval - 1) for p_ in (0, 1))
        m49.append(dict(mode="refresh", m=2, scale=1.0, cells=[[0, 5]], cap_m_d=[2.0], pieces=[]))
        ev.append(dict(event="accept", k=k, attempt=0, it=n_eval - 1, t=0.1, dt=0.001, flagged=False))
        ev.append(dict(event="chunk_commit", k=k, t=0.1 + 0.001 * k, dt=0.001, t_end=0.101 + 0.001 * k, flagged=False))
    ev.append(dict(event="end", status="ok", stopped=None, n_records=n_chunks * n_eval))
    (d / "iterates.jsonl").write_text("".join(json.dumps(e_) + "\n" for e_ in ev))
    S = {f: np.arange(float(n_chunks + 1)) for f in ("times", "exchange_rate", "fb_resid", "outlet_vol", "network_inflow", "pond_sump")}
    S.update({f: np.arange((n_chunks + 1) * 2.0).reshape(n_chunks + 1, 2) for f in ("V_seg", "seg_carry", "seg_delivered", "seg_capture")})
    S.update(fb_flag=np.zeros(n_chunks + 1, bool), fb_iters=np.zeros(n_chunks + 1, int), m40_booked=np.zeros((n_chunks, 2)),
             m40_proposal=np.zeros((n_chunks, 2)))
    np.savez(d / "coupled.npz", rows=np.array(json.dumps(rows)), piece_rows=np.array(json.dumps(prows)), m49_pieces=np.array(json.dumps(m49)),
             host_work_log=np.array(json.dumps(wl)), rejected_rows=np.array("[]"), rejected_piece_rows=np.array("[]"), **S)
    for j in range(1, n_chunks + 2):
        (d / "checkpoints" / f"c{j:04d}.npz").write_bytes(b"x")
    assert c3 is not None
    return str(d)


def test_D10_the_first_quarter_view_restricts_every_object_to_chunk_0(tmp_path):
    m = _m()
    rd = _replay_dir(tmp_path / "rep")
    V = m.view_bundle(rd, k=0)
    assert [(r_["k"], r_["it"]) for r_ in V["records"]] == [(0, 0), (0, 1)] and len(V["commits"]) == 1
    assert V["series"]["times"].shape[0] == 2 and V["series"]["V_seg"].shape[0] == 2 and V["series"]["m40_booked"].shape[0] == 1
    assert [r_["chunk"] for r_ in V["rows"]] == [96] and {p_["chunk"] for p_ in V["piece_rows"]} == {96} and len(V["m49"]) == 1
    assert [os.path.basename(p_) for p_ in V["checkpoints"]] == ["c0001.npz", "c0002.npz"]
    assert sorted(V["decks"]) == ["c0096p0a0", "c0096p1a0", "c0096r1p0a0", "c0096r1p1a0"] and V["join"]["pass_"] is True
    Fb = m.bundle(rd)
    assert len(Fb["records"]) == 4 and len(Fb["commits"]) == 2 and len(Fb["checkpoints"]) == 3 and len(Fb["decks"]) == 8


def test_D10b_an_unowned_launch_fails_the_views_join(tmp_path):
    m = _m()
    rd = _replay_dir(tmp_path / "rep")
    _launch3(tmp_path / "rep", "c0099p0a0", "c0095p1a0.out.press.00001.pfb")   # a deck no evaluation owns
    z_ = dict(np.load(os.path.join(rd, "coupled.npz"), allow_pickle=True))
    wl = json.loads(str(z_["host_work_log"])) + [dict(name="c0099p0a0", outcome="completed", rung=0, piece=0, k=99, rej=0, retry=0, t=0.1,
                                                       dt=0.0005, attempt_id=None)]
    z_["host_work_log"] = np.array(json.dumps(wl))
    np.savez(os.path.join(rd, "coupled.npz"), **z_)
    assert m.view_bundle(rd, k=0)["join"]["pass_"] is False


# ==== D11: the allowance and the seals of the dry check (§11-7, §12-5) ======================================================================
def test_D11_the_launch_deadline_and_the_allowance():
    m = _m()
    assert m.ALLOW_S == 3600.0 and m.LAUNCH_CAP_S == 1800.0
    assert m.deadline_s(3600.0) == 1800.0 and m.deadline_s(900.0) == 900.0 and m.deadline_s(0.0) is None and m.deadline_s(-5.0) is None


def test_D11b_the_dry_checks_seals_are_verified(tmp_path):
    m = _m()
    src = tmp_path / "src"
    src.mkdir()
    (src / "a.json").write_text("{}")
    out = tmp_path / "out"
    out.mkdir()
    sl = m.c3.seal([str(src)])
    m.c3._save(str(out), m._key("D_inputs"), sl)
    assert m.c3.seal_verify(m.c3._load(str(out), m._key("D_inputs")))["pass_"] is True
    (src / "b.json").write_text("{}")
    assert m.c3.seal_verify(m.c3._load(str(out), m._key("D_inputs")))["pass_"] is False


# ==== D12: the archive's structure (skips without the archives) =============================================================================
def test_D12_the_frozen_populations():
    m = _m()
    _need(*(os.path.join(SRC, a_, "iterates.jsonl") for a_ in ("A2", "A3")))
    P = m.populations(SRC)
    assert sorted(P["F"]) == sorted(m.F_IDS) and len(P["F"]) == 14 and sorted(P["C1"]) == sorted(m.C1_IDS)
    assert len(P["C2_roots"]) == 20 and len(P["C2"]) == 68 and len(P["quarters"]) == 7


def test_D12b_the_quarter_table():
    m = _m()
    _need(os.path.join(SRC, "A3", "iterates.jsonl"))
    A = m.c3.attempts_of(m.c3.events_of(os.path.join(SRC, "A3", "iterates.jsonl")))
    Ls = m.c3.lineages(A)
    for root, (q, start, end) in m.QUARTERS.items():
        L = Ls[root]
        fl = sorted((p_[-1] for p_ in m.c3.flagged_paths(L, A)), key=lambda i: A[i]["t"])
        assert fl[0] == q and A[q]["t"] == A[root]["t"] and A[q]["terminal"] == "commit" and A[q]["flagged"] is True
        assert start == f"c{A[root]['k'] + 1:04d}.npz" and end == f"c{A[q]['k'] + 2:04d}.npz"
        assert m.c3.committed_offsets(L, A)[0] == m.OFFSET
        assert os.path.exists(os.path.join(SRC, "A3", "checkpoints", end))


def test_D12c_the_streams_segment_order_and_the_M49_coverage_are_the_constructions():
    m = _m()
    for arm, case in (("A2", "rc_loam_dry"), ("A3", "rc_clay_dry")):
        _need(os.path.join(SRC, arm, "iterates.jsonl"))
        ev = m.c3.events_of(os.path.join(SRC, arm, "iterates.jsonl"))
        hd = next(e_ for e_ in ev if e_.get("event") == "header")
        sids, sump, vmax, area = m.construction(case)
        assert m.sids_check(hd.get("sids"), sids)["pass_"] is True and len(vmax) == 21 and area > 0
        rec = next(e_["rec"] for e_ in ev if e_.get("event") == "iterate" and e_["rec"].get("m49"))
        assert {tuple(c_) for c_ in rec["m49"]["cells"]} >= {c_ for cs in sump.values() for c_ in cs}


def test_D12d_the_dry_checks_view_has_the_registered_shape():
    m = _m()
    _need(os.path.join(DRY, "B0_A3_102", "iterates.jsonl"))
    V = m.view_bundle(os.path.join(DRY, "B0_A3_102"), k=0)
    assert len(V["records"]) == 8 and len(V["commits"]) == 1 and len(V["decks"]) == 16 and V["join"]["pass_"] is True
    assert [os.path.basename(p_) for p_ in V["checkpoints"]] == ["c0001.npz", "c0002.npz"]


# ==== D13: B refuses before the suites without the executable (§14-1) ========================================================================
def test_D13_B_refuses_before_the_suites_without_the_executable(tmp_path, monkeypatch):
    m = _m()
    good_exe = lambda: dict(parflow="/p/bin/parflow", parflow_sha256="cd")                      # noqa: E731
    monkeypatch.setattr(m.z, "exe_now", good_exe)
    monkeypatch.setattr(m.d, "exe_libs", lambda: dict(error="no executable at bin/parflow"))
    assert m.exe_gate()["pass_"] is False
    monkeypatch.setattr(m.d, "exe_libs", lambda: dict(libs={"/x/libA.dylib": "ab", "/x/libB.dylib": None}, n=2))
    assert m.exe_gate()["pass_"] is False
    monkeypatch.setattr(m.d, "exe_libs", lambda: dict(libs={"/x/libA.dylib": "ab"}, n=1))
    assert m.exe_gate()["pass_"] is True
    monkeypatch.setattr(m.z, "exe_now", lambda: dict(parflow="bin/parflow", parflow_sha256=None))
    assert m.exe_gate()["pass_"] is False
    monkeypatch.setattr(m, "dry_verified", lambda out: dict(pass_=True, why=[]))

    def no_suite(*a, **k):
        raise AssertionError("a suite ran")
    monkeypatch.setattr(m.c3, "pytest_cmd", no_suite)
    with pytest.raises(SystemExit, match="executable"):
        m.stage_B(str(tmp_path / "out"), deviation="test")
    assert not os.path.exists(tmp_path / "out" / "W4b3d_B.json")
