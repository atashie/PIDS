"""W4b-3c (prereg docs/plans/2026-12-07-W4b-3c-late-flags-prereg.md, amended §11 and §12): the driver's tests, written before the code.
The driver is `parflow/cases/w4b3c.py`. Part 1 -- stage A's pure readers on synthetic streams: the attempts and their terminal events,
the lineages and paths, R, X and M, the scaling (rho_w) and its reading, the projection (sigma, d*) with its guards, the eligibility and the
largest qualifying depth, G-A, the frozen scoring. The archive tests (skipped without attempt 3's archive) check structure only: the
population manifest, the checkpoint table, the per-host-chunk offsets and the launch join -- no registered reading is computed."""
import json
import math
import os

import numpy as np
import pytest

from test_w4b_extensions import _ladder                                    # noqa: E402

SRC = os.path.expanduser("~/parflow-runs/w4b3b_a3")


def _c():
    _ladder()
    import w4b3c
    return w4b3c


def _need(*paths):
    for p_ in paths:
        if not os.path.exists(p_):
            pytest.skip(f"archive absent: {p_}")


# ---- synthetic streams ---------------------------------------------------------------------------------------------------------------------
def _ev(aid, k, ordinal, depth, parent, t, dt, rs, cs=None, terminal="commit", flagged=False, accept=None, run="c0005"):
    """One attempt's events: its evaluations (resid_max r, capture c), then its terminal event."""
    cs = cs or [0.0] * len(rs)
    evs = []
    for i, (r_, c_) in enumerate(zip(rs, cs)):
        evs.append(dict(event="iterate", rec=dict(k=k, attempt=ordinal, it=i, t=t, dt=dt, attempt_id=aid, depth=depth, parent=parent,
                                                  resid_max=r_, m47=dict(cap_resid_m3=c_, limiting="x"), limiting="far:1:0",
                                                  host=dict(run_name=f"{run}r{i}p1a0"))))
    if accept is not None:
        evs.append(dict(event="accept", k=k, attempt=ordinal, it=accept))
    if terminal == "commit":
        evs.append(dict(event="chunk_commit", k=k, t=t, dt=dt, flagged=flagged, depth=depth, parent=parent, attempt_id=aid))
    elif terminal == "discard":
        evs.append(dict(event="attempt_discard", k=k, attempt=ordinal, attempt_id=aid, reason="refine"))
    return evs


def _lineage(r0, r1, r2, q2_flag=True, c=None):
    """A refined parent (id 10, L = 0.004), its first child refined (11, L/2), the child's quarters (12 flagged, 13), the second child (14)."""
    E = 8
    ev = _ev(10, 5, 0, 0, None, 0.1, 0.004, r0, c, terminal="discard")
    ev += _ev(11, 5, 1, 1, 10, 0.1, 0.002, r1, terminal="discard")
    ev += _ev(12, 5, 2, 2, 11, 0.1, 0.001, r2, terminal="commit", flagged=q2_flag)
    ev += _ev(13, 6, 0, 2, 11, 0.101, 0.001, [2.0, 0.5], terminal="commit", accept=1, run="c0006")
    ev += _ev(14, 7, 0, 1, 10, 0.102, 0.002, [2.0, 0.5], terminal="commit", accept=1, run="c0007")
    assert len(r0) == len(r1) == len(r2) == E
    return ev


GEO = lambda a, q: [a * q ** i for i in range(8)]                          # noqa: E731


# ==== T1: attempts, terminal events, lineages, paths (§2, §11-7) =============================================================================
def test_T1_attempts_lineages_and_paths_from_the_events():
    m = _c()
    ev = _lineage(GEO(100, 0.9), GEO(50, 0.9), GEO(25, 0.9))
    A = m.attempts_of(ev)
    assert sorted(A) == [10, 11, 12, 13, 14] and A[10]["terminal"] == "discard" and A[12]["terminal"] == "commit" and A[12]["flagged"] is True
    assert [len(A[i]["evals"]) for i in (10, 11, 12, 13, 14)] == [8, 8, 8, 2, 2] and A[13]["accepted"] == 1
    L = m.lineages(A)
    assert list(L) == [10] and L[10]["children"] == {10: [11, 14], 11: [12, 13]}
    P = m.paths(L[10], A)
    assert P == [[10, 11, 12], [10, 11, 13], [10, 14]]
    assert m.flagged_paths(L[10], A) == [[10, 11, 12]]


# ==== T2: R, X, M, the per-attempt status (§3 A-1, A-2; §11-6) ==============================================================================
def test_T2_R_X_M_and_the_status():
    m = _c()
    assert m.R_of(dict(resid_max=0.5, m47=dict(cap_resid_m3=3e-7))) == pytest.approx(3.0)
    assert m.R_of(dict(resid_max=2.0, m47=dict(cap_resid_m3=0.0))) == 2.0
    assert math.isnan(m.R_of(dict(resid_max=float("nan"), m47=dict(cap_resid_m3=0.0))))
    rs = [8, 7, 6, 5, 4, 3, 2.5, 2.0]
    ev = _ev(1, 0, 0, 0, None, 0.0, 0.004, rs, cs=[0.0] * 8, terminal="commit", flagged=True)
    a = m.attempts_of(ev)[1]
    s = m.attempt_summary(a)
    assert s["X"] == pytest.approx(np.median([4, 3, 2.5, 2.0])) and s["M"] == 4 and s["status"] == "head-limited"
    assert s["q"] == pytest.approx(np.median([3 / 4, 2.5 / 3, 2.0 / 2.5])) and s["increases"] == 0
    cap = m.attempts_of(_ev(2, 0, 0, 0, None, 0.0, 0.004, [0.5] * 8, cs=[5e-7] * 8, flagged=True))[2]
    assert m.attempt_summary(cap)["status"] == "capture-limited"
    ok = m.attempts_of(_ev(3, 0, 0, 0, None, 0.0, 0.004, [2.0, 0.5], cs=[0.0, 5e-8], accept=1))[3]
    assert m.attempt_summary(ok)["status"] == "converged"


# ==== T3: the descriptive scaling, rho_w (§11-5) =============================================================================================
@pytest.mark.parametrize("x, want", [((100, 50, 25), "length-scaling"), ((100, 60, 36), "length-scaling"), ((100, 60, 36.6), "weakly scaling"),
                                      ((100, 50, 47.5), "not scaling"), ((100, 94, 47), "weakly scaling"), ((100, 120, 36), "not scaling")])
def test_T3_rho_w_is_the_worse_transition(x, want):
    m = _c()
    ev = _lineage([float(x[0])] * 8, [float(x[1])] * 8, [float(x[2])] * 8)
    A = m.attempts_of(ev)
    sc = m.scaling([10, 11, 12], A)
    q1, q2 = x[1] / x[0], x[2] / x[1]
    assert sc["rho1"] == q1 and sc["rho2"] == q2 and sc["rho_w"] == max(q1, q2)
    assert sc["reading"] == want


def test_T3b_the_child_does_not_cancel_and_nonfinite_is_not_read():
    m = _c()
    A = m.attempts_of(_lineage([256.0] * 8, [2.0] * 8, [4.0] * 8))           # Codex's 256 -> 2 -> 4: deterioration at the last halving
    assert m.scaling([10, 11, 12], A)["reading"] == "not scaling"
    A2 = m.attempts_of(_lineage([float("nan")] * 8, [2.0] * 8, [1.5] * 8))
    assert m.scaling([10, 11, 12], A2)["reading"] == "not read"


# ==== T4: the projection, its guards, the eligibility (§11-5, §12-6) =========================================================================
def test_T4_the_projection_uses_the_last_four_maximum_and_the_worse_transition():
    m = _c()
    A = m.attempts_of(_lineage([40.0] * 8, [20.0] * 8, [10.0] * 8))         # sigma = 0.5, M(quarter) = 10: d* = 2 + ceil(ln 10 / ln 2) = 6
    p_ = m.projection([10, 11, 12], A)
    assert p_["sigma"] == pytest.approx(0.5) and p_["d_star"] == 6
    A = m.attempts_of(_lineage([8.0] * 8, [4.0] * 8, [2.0] * 8))            # d* = 2 + ceil(ln 2 / ln 2) = 3
    assert m.projection([10, 11, 12], A)["d_star"] == 3
    A = m.attempts_of(_lineage([16.0] * 8, [8.0] * 8, [4.0] * 8))           # 2 + 2 = 4
    assert m.projection([10, 11, 12], A)["d_star"] == 4
    A = m.attempts_of(_lineage([3.0] * 8, [3.0] * 8, [3.0] * 8))            # sigma = 1: unsupported
    assert m.projection([10, 11, 12], A)["d_star"] is None and m.projection([10, 11, 12], A)["why"] == "unsupported"
    rs = [1.5, 1.5, 1.5, 1.5, 9.0, 1.5, 1.5, 1.5]                            # a spike in the last four: M sees it, X does not
    A = m.attempts_of(_lineage([40.0] * 8, [20.0] * 8, rs))
    assert m.projection([10, 11, 12], A)["M"][2] == 9.0 and m.attempt_summary(A[12])["X"] == 1.5


@pytest.mark.parametrize("bad", ["inf_parent", "zero_parent", "nan_child"])
def test_T4b_the_guards(bad):
    m = _c()
    r0 = {"inf_parent": [float("inf")] * 8, "zero_parent": [0.0] * 8, "nan_child": [40.0] * 8}[bad]
    r1 = [float("nan")] * 8 if bad == "nan_child" else [20.0] * 8
    A = m.attempts_of(_lineage(r0, r1, [10.0] * 8))
    assert m.projection([10, 11, 12], A)["d_star"] is None


def test_T4c_a_flagged_quarter_whose_terminal_R_is_at_most_one_is_a_consistency_failure():
    m = _c()
    rs = [5.0, 4.0, 3.0, 2.0, 1.5, 1.2, 1.1, 0.9]
    A = m.attempts_of(_lineage([40.0] * 8, [20.0] * 8, rs))
    assert m.projection([10, 11, 12], A)["why"] == "consistency"


def test_T4d_eligibility_and_the_largest_qualifying_depth():
    m = _c()
    assert m.eligibility({"a": 3, "b": 4, "c": None}) == dict(eligible=True, depth=4, qualifying=["a", "b"])
    assert m.eligibility({"a": 5, "b": None}) == dict(eligible=False, depth=None, qualifying=[])
    assert m.eligibility({"a": 2}) == dict(eligible=False, depth=None, qualifying=[])


# ==== T5: the shared-start edges and the per-family ratios (§11-6, §12-6) ====================================================================
def test_T5_edges_and_families():
    m = _c()
    A = m.attempts_of(_lineage([40.0] * 8, [20.0] * 8, [10.0] * 8))
    assert m.edge_kind(A[10], A[11]) == "shared start" and m.edge_kind(A[10], A[14]) == "later start" and m.edge_kind(A[11], A[13]) == "later start"
    f = m.family_ratios([10, 11, 12], A)
    assert f["head"]["rho1"] == pytest.approx(0.5) and f["capture"]["rho1"] == "undefined"    # a zero capture: the ratio is undefined


# ==== T6: G-A (§11-7) =======================================================================================================================
def test_T6_GA_passes_a_complete_lineage_and_fails_each_defect():
    m = _c()
    ev = _lineage(GEO(100, 0.9), GEO(50, 0.9), GEO(25, 0.9))
    A = m.attempts_of(ev)
    L = m.lineages(A)[10]
    assert m.ga_gate(L, A)["pass_"] is True
    bad = [dict(x) for x in ev]
    bad = [x for x in bad if not (x["event"] == "iterate" and x["rec"]["attempt_id"] == 11 and x["rec"]["it"] == 3)]   # a gap in 11's evaluations
    assert m.ga_gate(m.lineages(m.attempts_of(bad))[10], m.attempts_of(bad))["pass_"] is False
    nt = [x for x in ev if not (x["event"] == "attempt_discard" and x["attempt_id"] == 11)]   # no terminal event for 11
    An = m.attempts_of(nt)
    assert m.ga_gate(m.lineages(An)[10], An)["pass_"] is False
    short = [x for x in ev if not (x["event"] == "iterate" and x["rec"]["attempt_id"] == 12 and x["rec"]["it"] == 7)]   # a flagged quarter of 7
    As = m.attempts_of(short)
    assert m.ga_gate(m.lineages(As)[10], As)["pass_"] is False
    cov = [dict(x, rec=dict(x["rec"], dt=0.0015)) if x["event"] == "iterate" and x["rec"]["attempt_id"] == 14 else x for x in ev]
    Ac = m.attempts_of(cov)                                                 # the children no longer tile the parent
    assert m.ga_gate(m.lineages(Ac)[10], Ac)["pass_"] is False
    assert m.ga_gate(m.lineages(Ac)[10], Ac, cut=True)["pass_"] is False   # a cut lineage may lack attempts, not mis-tile them


def test_T6b_a_cut_lineage_lacks_its_unrun_attempts_only():
    m = _c()
    ev = _lineage(GEO(100, 0.9), GEO(50, 0.9), GEO(25, 0.9))
    cut = [x for x in ev if not ((x["event"] in ("iterate", "accept") and x.get("rec", x).get("attempt_id", x.get("attempt")) in (13, 14))
                                 or (x["event"] == "chunk_commit" and x["attempt_id"] in (13, 14)))]
    cut = [x for x in cut if not (x["event"] == "iterate" and x["rec"]["attempt_id"] in (13, 14))]
    cut = [x for x in cut if not (x["event"] == "accept" and x["k"] in (6, 7))]
    A = m.attempts_of(cut)
    L = m.lineages(A)[10]
    assert m.ga_gate(L, A)["pass_"] is False and m.ga_gate(L, A, cut=True)["pass_"] is True


# ==== T7: the frozen scoring (§11-11) ========================================================================================================
@pytest.mark.parametrize("name, inp, want", [
    ("P1", dict(statuses=["capture-limited"] * 7), "hit"), ("P1", dict(statuses=["capture-limited"] * 6 + ["head-limited"]), "miss"),
    ("P1", dict(statuses=["capture-limited"] * 6 + [None]), "unscored"),
    ("P2", dict(items=[("head-limited", "far:5:0", "channel")] * 5), "hit"),
    ("P2", dict(items=[("head-limited", "far:5:0", "channel")] * 4 + [("head-limited", "fill:5", "channel")]), "miss"),
    ("P2", dict(items=[("head-limited", "far:5:0", "channel")] * 4 + [None]), "unscored"),
    ("P3", dict(readings=["length-scaling"] * 7), "hit"), ("P3", dict(readings=["length-scaling"] * 6 + ["weakly scaling"]), "miss"),
    ("P3", dict(readings=["length-scaling"] * 6 + ["not read"]), "unscored"), ("P3", dict(readings=["not read", "not scaling"]), "miss"),
    ("P4", dict(readings=["not scaling"] * 5), "hit"), ("P4", dict(readings=["not scaling"] * 4 + ["length-scaling"]), "miss"),
    ("P5", dict(outcomes=[]), "unscored"), ("P5", dict(outcomes=["resolved at d*", "resolved at d*"]), "hit"),
    ("P5", dict(outcomes=["resolved at d*", "not resolved at d*"]), "miss"), ("P5", dict(outcomes=["resolved at d*", "censored"]), "unscored"),
    ("P5", dict(outcomes=["unread", "not resolved at d*"]), "miss"), ("P5", dict(outcomes=["resolved at d*", None]), "unscored"),
])
def test_T7_the_frozen_scoring(name, inp, want):
    assert _c().score(name, inp) == want


# ==== T8: the archive's structure (skips without attempt 3's archive) ========================================================================
def _arch(arm):
    _need(os.path.join(SRC, arm, "iterates.jsonl"))
    m = _c()
    return m, m.events_of(os.path.join(SRC, arm, "iterates.jsonl"))


def test_T8_the_population_manifest_is_the_frozen_one():
    m = _c()
    _need(*(os.path.join(SRC, a_, "iterates.jsonl") for a_ in ("A1", "A2", "A3")))
    man = m.population_manifest(SRC)
    assert {a_: sorted(x) for a_, x in man["flagged_roots"].items()} == dict(A1=[18, 42, 49], A3=[102, 108, 114])
    assert sum(len(ps) for x in man["flagged_paths"].values() for ps in x.values()) == 12     # one path per flagged quarter (A3 7, A1 5)
    assert {a_: len(x) for a_, x in man["resolved_roots"].items()} == dict(A1=3, A2=20, A3=6)
    assert man["unrefined_controls"] == dict(A1={18: 14, 42: 32, 49: 32}, A3={102: 95, 108: 99, 114: 103})


def test_T8b_the_checkpoint_table_validates_on_the_archive():
    m = _c()
    for arm, root in (("A1", 18), ("A1", 42), ("A1", 49), ("A3", 102), ("A3", 108), ("A3", 114)):
        _need(os.path.join(SRC, arm, "checkpoints"))
        k, start, end, cut = m.ROOTS[arm][root]
        v_ = m.start_validate(SRC, arm, root)
        assert v_["pass_"] is True, (arm, root, v_["why"])
    assert m.ROOTS["A1"][49][3] is True and m.ROOTS["A3"][114][3] is True and m.ROOTS["A3"][102] == (96, "c0097.npz", "c0100.npz", False)


def test_T8c_the_offsets_per_host_chunk():
    m, ev = _arch("A1")
    A = m.attempts_of(ev)
    assert m.committed_offsets(m.lineages(A)[18], A) == [16, 0, 8, 0]
    m, ev = _arch("A3")
    A = m.attempts_of(ev)
    assert m.committed_offsets(m.lineages(A)[102], A) == [16, 0, 0]


def test_T8d_the_launch_join_owns_every_launch():
    m = _c()
    for arm in ("A1", "A3"):
        _need(os.path.join(SRC, arm, "coupled.npz"))
        j = m.launch_join(os.path.join(SRC, arm))
        assert j["pass_"] is True and j["unowned"] == [] and j["inventory_equal"] is True, (arm, j.get("why"))


# ==== Part 2 -- stage B's helpers: the call, the schedules, gate I's pieces, the success rule, N-I's policy, B's temporary directory =========
def test_T9_G3_flag_differs_from_G3_only_in_the_feedback_limit():
    m = _c()
    for case in ("rc_clay_dry", "v8_open"):
        g3, gf = m.bb.g3r_kw(case, "L1"), m.g3flag_kw(case)
        assert {k_ for k_ in set(g3) | set(gf) if g3.get(k_) != gf.get(k_)} == {"feedback"}
        fb3, fbf = dict(g3["feedback"]), dict(gf["feedback"])
        assert fbf == {k_: x for k_, x in fb3.items() if k_ != "max_refine"} | dict(on_limit="flag") and gf["host_abort_rung"] is True


@pytest.mark.parametrize("L, depth", [(0.003472, 3), (0.003123, 3), (0.002951, 4), (0.002372, 4)])   # parents' lengths (the floor is 1e-4 d)
def test_T10_the_recursive_tile(L, depth):
    m = _c()
    leaves = m.tile_schedule(L, depth)
    units = [int(round(x / 1e-6)) for x in leaves]
    assert len(leaves) == 2 ** depth and sum(units) == int(round(L / 1e-6)) and max(units) - min(units) <= 1
    assert units == sorted(units, reverse=False) or units[0] >= units[-1]            # the first child takes the extra unit at each split
    half = m.tile_schedule(L, 1)
    assert half[0] >= half[1] and abs(sum(half) - L) <= 1e-12


def test_T10b_an_impossible_split_refuses():
    m = _c()
    with pytest.raises(ValueError):
        m.tile_schedule(0.000008, 3)                                         # 8 units: leaves of one unit, below drain_pieces = 2


def test_T11_the_committed_tiling_and_the_ordinals():
    m = _c()
    A = m.attempts_of(_lineage(GEO(100, 0.9), GEO(50, 0.9), GEO(25, 0.9)))
    til = m.committed_tiling(m.lineages(A)[10], A)
    assert [x["id"] for x in til] == [12, 13, 14] and [x["dt"] for x in til] == [0.001, 0.001, 0.002]
    assert m.ordinals_valid(m.lineages(A)[10], A)["pass_"] is True
    bad = [dict(e_, rec=dict(e_["rec"], attempt=5)) if e_["event"] == "iterate" and e_["rec"]["attempt_id"] == 12 else e_ for e_ in
           _lineage(GEO(100, 0.9), GEO(50, 0.9), GEO(25, 0.9))]
    Ab = m.attempts_of(bad)
    assert m.ordinals_valid(m.lineages(Ab)[10], Ab)["pass_"] is False


def _rrec(k, it, run, **kw):
    r_ = dict(k=k, attempt=0, it=it, t=0.1, dt=0.001, resid_max=0.5, m47=dict(cap_resid_m3=0.0), host=dict(run_name=run, rejected=0), retained=(it == 1))
    r_.update(kw)
    return r_


def test_T12_the_record_comparison_maps_k_attempt_and_names_only():
    m = _c()
    arch = [dict(id=12, k=5, ordinal=2, evals=[dict(_rrec(5, i, f"c0005r{16 + i}p1a0"), attempt=2, depth=2, parent=11, attempt_id=12,
                                                       disposition="committed") for i in range(2)])]
    rep = [_rrec(0, i, f"c0005r{i}p1a0") if i else _rrec(0, i, "c0005p1a0") for i in range(2)]
    offs = {5: 16}
    assert m.records_equal_I(rep, arch, offs)["pass_"] is True
    assert m.records_equal_I([rep[0], dict(rep[1], resid_max=0.6)], arch, offs)["pass_"] is False      # a scientific field
    assert m.records_equal_I(rep + [_rrec(0, 2, "c0005r2p1a0")], arch, offs)["pass_"] is False          # an extra evaluation
    assert m.records_equal_I(rep, arch, {5: 15})["pass_"] is False                                     # a wrong offset
    assert m.records_equal_I([rep[0], dict(rep[1], host=dict(rep[1]["host"], rejected=16))], arch, offs)["pass_"] is False   # rejected raw


def test_T13_the_rows_comparison_subtracts_the_offset_from_rejections_only():
    m = _c()
    old = [dict(name="c0005r17p1a0", source_file="src0005r17p1.pfb", pieces=["c0005r17p0a0", "c0005r17p1a0"], rejections=17, attempt=0,
                chunk=5, resid=1e-9)]
    new = [dict(name="c0005r1p1a0", source_file="src0005r1p1.pfb", pieces=["c0005r1p0a0", "c0005r1p1a0"], rejections=1, attempt=0,
                chunk=5, resid=1e-9)]
    assert m.rows_equal(new, old, {5: 16})["pass_"] is True
    assert m.rows_equal([dict(new[0], attempt=1)], old, {5: 16})["pass_"] is False                     # the rung is compared unchanged
    assert m.rows_equal([dict(new[0], rejections=17)], old, {5: 16})["pass_"] is False
    assert m.rows_equal([], old, {5: 16})["pass_"] is False


def test_T14_the_alignment_table():
    m = _c()
    n, i0 = 2, 3
    old = dict(times=np.arange(7.0), V_seg=np.arange(14.0).reshape(7, 2), seg_carry=np.ones((7, 2)), exchange_rate=np.arange(7.0) * 2,
               fb_flag=np.zeros(7, bool), m40_booked=np.arange(6.0 * 2).reshape(6, 2), m40_proposal=np.zeros((6, 2)))
    for f in ("seg_delivered", "seg_capture"):                               # W4b-3d (k): every registered series on both sides
        old[f] = np.arange(14.0).reshape(7, 2) + 1
    for f in ("fb_resid", "fb_iters", "outlet_vol", "network_inflow", "pond_sump"):
        old[f] = np.arange(7.0) + 3
    new = dict(times=old["times"][i0:i0 + n + 1], V_seg=old["V_seg"][i0:i0 + n + 1], seg_carry=old["seg_carry"][i0:i0 + n + 1],
               exchange_rate=np.r_[0.0, old["exchange_rate"][i0 + 1:i0 + n + 1]], fb_flag=np.r_[False, old["fb_flag"][i0 + 1:i0 + n + 1]],
               m40_booked=old["m40_booked"][i0:i0 + n], m40_proposal=old["m40_proposal"][i0:i0 + n])
    for f in ("seg_delivered", "seg_capture", "fb_resid", "fb_iters", "outlet_vol", "network_inflow", "pond_sump"):
        new[f] = np.concatenate([np.zeros_like(old[f][:1]), old[f][i0 + 1:i0 + n + 1]])
    assert m.series_equal(new, old, i0, n)["pass_"] is True
    bad = dict(new, exchange_rate=new["exchange_rate"] + np.r_[0.0, 1.0, 0.0])
    assert m.series_equal(bad, old, i0, n)["pass_"] is False
    assert m.series_equal(dict(new, V_seg=new["V_seg"][:-1]), old, i0, n)["pass_"] is False             # a series of the wrong length
    assert m.series_equal(dict(new, exchange_rate=np.r_[9.0, new["exchange_rate"][1:]]), old, i0, n)["pass_"] is True   # the init row is excluded


def test_T15_the_end_state_n_near_as_an_increment_and_the_cut_queue():
    m = _c()
    host = lambda n_near, ic: dict(press=np.zeros(2), pond=np.zeros(2), n_near=n_near, ic=("pfb", ic))   # noqa: E731
    ck = lambda n_near, ic, q=None: dict(t=1.0, V=np.zeros(2), host=host(n_near, ic), refine_meta=dict(queue=q or []))   # noqa: E731
    old_start, old_end = ck(5, "c0004r9p1a0.out.press.00001.pfb"), ck(7, "c0005r17p1a0.out.press.00001.pfb")
    new_end = dict(t=1.0, V=np.zeros(2), host=host(2, "c0005r1p1a0.out.press.00001.pfb"))
    assert m.end_equal(new_end, old_end, old_start, {5: 16})["pass_"] is True
    assert m.end_equal(dict(new_end, host=host(7, "c0005r1p1a0.out.press.00001.pfb")), old_end, old_start, {5: 16})["pass_"] is False
    assert m.end_equal(dict(new_end, V=np.ones(2)), old_end, old_start, {5: 16})["pass_"] is False
    cut_end = ck(7, "c0005r17p1a0.out.press.00001.pfb", q=[[0.000739, 2, 118]])
    assert m.end_equal(new_end, cut_end, old_start, {5: 16})["pass_"] is False                         # a pending queue on a lineage not cut
    assert m.end_equal(new_end, cut_end, old_start, {5: 16}, remainder=[[0.000739, 2, 118]])["pass_"] is True
    assert m.end_equal(new_end, cut_end, old_start, {5: 16}, remainder=[[0.0007, 2, 118]])["pass_"] is False


@pytest.mark.parametrize("leaves, want", [
    ([dict(committed=True, flagged=False, R=0.5)] * 8, True), ([dict(committed=True, flagged=False, R=0.5)] * 7 + [dict(committed=True, flagged=True, R=3.0)], False),
    ([dict(committed=True, flagged=False, R=0.5)] * 7, False), ([dict(committed=True, flagged=False, R=0.5)] * 7 + [dict(committed=True, flagged=False, R=1.5)], False),
])
def test_T16_the_B_tile_success_rule(leaves, want):
    m = _c()
    assert m.tile_success(leaves, n_leaves=8, reached=(len(leaves) == 8))["success"] is want


@pytest.mark.parametrize("res, want", [
    (dict(a=dict(gate=True), b=dict(gate=True)), ("pass", None)), (dict(a=dict(gate=False), b=dict(gate=True)), ("stop", "mismatch")),
    (dict(a=dict(gate=True), b=dict(outcome="censored (deadline)")), ("stop", "deadline")),
    (dict(a=dict(gate=True), b=None), ("stop", "missing record")), (dict(a=dict(gate=True), b=dict(outcome="error: x")), ("stop", "crash")),
])
def test_T17_N_I_policy(res, want):
    m = _c()
    got = m.ni_outcome(res)
    assert (got["outcome"], got["why"]) == want


def test_T18_B_runs_each_suite_in_a_temporary_directory_inside_the_archive_and_removes_it(tmp_path):
    m = _c()
    cmd, tmp = m.pytest_cmd(str(tmp_path), "network", ["tests/"], "x.xml")
    assert "--basetemp" in cmd and cmd[cmd.index("--basetemp") + 1] == tmp and tmp.startswith(str(tmp_path))
    os.makedirs(os.path.join(tmp, "deep"))
    m.remove_basetemp(tmp, str(tmp_path))
    assert not os.path.exists(tmp)
    with pytest.raises(ValueError):
        m.remove_basetemp("/tmp", str(tmp_path))                             # never outside the archive


# ==== Part 3 -- the natives, the boundaries, the sealed inventories, the order, stage A's lineage record =====================================
def _deck3(path, kv):
    path.write_text(f"{len(kv)}\n" + "".join(f"{len(k_)}\n{k_}\n{len(v_)}\n{v_}\n" for k_, v_ in kv.items()))


def _launch3(d, name, ic, completed=True, press=True, short=False, kinsol=1):
    d.mkdir(parents=True, exist_ok=True)
    _deck3(d / f"{name}.pfidb", {"Geom.domain.ICPressure.FileName": ic, "Solver.Nonlinear.ResidualTol": "1e-09", "TimingInfo.StopTime": "0.001"})
    (d / f"{name}.out.txt").write_text("Node 0: x\n" + ("Problem solved\n" if completed else ""))
    (d / f"{name}.out.log").write_text("Sequence #       Time         \\Delta t         Dumpfile #   Recompute?\n"
                                       "  000000     0.000000e+00   0.000000e+00 i       000000          n\n"
                                       + ("  000001     5.000000e-04   5.000000e-04 p                       y\n" if short else
                                          "  000001     1.000000e-03   1.000000e-03 p       000001          y\n"))
    (d / f"{name}.out.kinsol.log").write_text(f"KINSol return value {kinsol}\n")
    if press:
        (d / f"{name}.out.press.00001.pfb").write_bytes(b"P")
    if not (d / ic).exists():
        (d / ic).write_bytes(b"I")


def test_T19_the_natives_of_the_committed_launches_only(tmp_path):
    m = _c()
    a, r = tmp_path / "arch", tmp_path / "rep"
    _launch3(a, "c0005p0a0", "c0004p1a0.out.press.00001.pfb")                # a discarded parent's launch (not compared)
    _launch3(a, "c0005r16p0a0", "c0004p1a0.out.press.00001.pfb")
    _launch3(a, "c0005r16p1a0", "c0005r16p0a0.out.press.00001.pfb")
    _launch3(r, "c0005p0a0", "c0004p1a0.out.press.00001.pfb")
    _launch3(r, "c0005p1a0", "c0005p0a0.out.press.00001.pfb")
    owned = ["c0005r16p0a0", "c0005r16p1a0"]
    assert m.natives_equal_I(str(r), str(a), owned, {5: 16})["pass_"] is True
    _launch3(r, "c0005p0a1", "c0004p1a0.out.press.00001.pfb")                # an extra launch in the replay
    assert m.natives_equal_I(str(r), str(a), owned, {5: 16})["pass_"] is False
    os.remove(r / "c0005p0a1.pfidb")
    (r / "c0005p1a0.out.txt").write_text("Node 0: x\n")                      # the evidence differs
    assert m.natives_equal_I(str(r), str(a), owned, {5: 16})["pass_"] is False
    assert m.natives_equal_I(str(r), str(a), [], {5: 16})["pass_"] is False   # an empty inventory


def test_T20_the_boundaries_from_the_checkpoints():
    m = _c()
    ck = lambda t, p: dict(t=t, host=dict(press=np.full(3, p), satur=np.full(3, 0.5), pond=np.full(3, p / 10)))   # noqa: E731
    top = lambda press, satur: float(press.sum() * satur.sum())               # noqa: E731
    old = [ck(0.1, 1.0), ck(0.2, 2.0), ck(0.3, 3.0)]
    assert m.boundaries_equal([ck(0.1, 1.0), ck(0.2, 2.0), ck(0.3, 3.0)], old, top)["pass_"] is True
    assert m.boundaries_equal([ck(0.1, 1.0), ck(0.2, 2.5), ck(0.3, 3.0)], old, top)["pass_"] is False
    assert m.boundaries_equal([ck(0.1, 1.0), ck(0.2, 2.0)], old, top)["pass_"] is False                  # n + 1 samples on both sides


def test_T21_the_sealed_inventory_refuses_additions_removals_and_changes(tmp_path):
    m = _c()
    d_ = tmp_path / "arm"
    d_.mkdir()
    (d_ / "a.txt").write_text("a")
    (d_ / "b.txt").write_text("b")
    seal = m.seal([str(d_)])
    assert m.seal_verify(seal)["pass_"] is True
    (d_ / "c.txt").write_text("c")
    assert m.seal_verify(seal)["pass_"] is False
    os.remove(d_ / "c.txt")
    (d_ / "a.txt").write_text("A")
    assert m.seal_verify(seal)["pass_"] is False
    (d_ / "a.txt").write_text("a")
    os.remove(d_ / "b.txt")
    assert m.seal_verify(seal)["pass_"] is False


def test_T22_the_order(tmp_path, monkeypatch):
    m = _c()
    out = str(tmp_path)
    monkeypatch.setattr(m, "_binding", lambda out_, rec, stage: dict(pass_=True))
    with pytest.raises(SystemExit, match="B has not passed"):
        m.order_check(out, "A")
    m._save(out, m._key("B"), dict(all_pass=True))
    m.order_check(out, "A")
    with pytest.raises(SystemExit, match="stage A"):
        m.order_check(out, "NI")
    m._save(out, m._key("A"), dict(prereg=m.PREREG))
    monkeypatch.setattr(m, "note_committed", lambda out_: False)
    with pytest.raises(SystemExit, match="note"):
        m.order_check(out, "NI")
    monkeypatch.setattr(m, "note_committed", lambda out_: True)
    m.order_check(out, "NI")
    with pytest.raises(SystemExit, match="N-I"):
        m.order_check(out, "Bt")
    m._save(out, m._key("NI"), dict(outcome="stop", why="mismatch"))
    with pytest.raises(SystemExit, match="stopped"):
        m.order_check(out, "Bt")
    with pytest.raises(FileExistsError):
        m._save(out, m._key("NI"), dict(outcome="pass"))                     # records are written once


def test_T23_a_lineage_record_holds_GA_the_attempts_the_paths_and_the_eligibility():
    m = _c()
    A = m.attempts_of(_lineage([16.0] * 8, [8.0] * 8, [4.0] * 8))
    L = m.lineages(A)[10]
    rec = m.read_lineage(L, A, names=None, kinds={1: "channel"})
    assert rec["ga"]["pass_"] is True and sorted(rec["attempts"]) == ["10", "11", "12", "13", "14"]
    fp = [p_ for p_ in rec["paths"] if p_["flagged"]]
    assert len(fp) == 1 and fp[0]["path"] == [10, 11, 12] and fp[0]["projection"]["d_star"] == 4 and fp[0]["scaling"]["reading"] == "length-scaling"
    assert fp[0]["edges"] == ["shared start", "shared start"] and rec["eligibility"] == dict(eligible=True, depth=4, qualifying=["10-11-12"])
    assert [p_["path"] for p_ in rec["paths"] if not p_["flagged"]] == [[10, 11, 13], [10, 14]]


# ==== Part 4 -- the stage pieces (written after the stage code's draft; committed before it) ================================================
def test_T24_run_names():
    m = _c()
    assert m._parse("B0_A3_102") == ("B0", "A3", 102) and m._parse("T4_A1_18") == ("T4", "A1", 18)
    for bad in ("B0_A2_5", "T5_A3_102", "B0_A3_999", "x"):
        with pytest.raises(SystemExit):
            m._parse(bad)


def test_T25_the_start_projection():
    m = _c()
    _need(os.path.join(SRC, "A3", "checkpoints", "c0097.npz"))
    ck = m.dg.dd.load_ck(os.path.join(SRC, "A3", "checkpoints", "c0097.npz"))
    p_ = m.project_start(ck, 102)
    assert "refine_meta" not in p_ and set(p_) == set(ck) - {"refine_meta"}
    for bad in (dict(queue=[[0.001, 1, 5]]), dict(cursor=1), dict(next_id=101)):
        with pytest.raises(SystemExit):
            m.project_start(dict(ck, refine_meta=dict(ck["refine_meta"], **bad)), 102)
    with pytest.raises(SystemExit):
        m.project_start(dict(ck, extra=1), 102)


def test_T26_the_cut_remainders_are_the_archived_end_queues():
    m = _c()
    for arm, root in (("A1", 49), ("A3", 114), ("A1", 18)):
        _need(os.path.join(SRC, arm, "iterates.jsonl"))
        A = m.attempts_of(m.events_of(os.path.join(SRC, arm, "iterates.jsonl")))
        L = m.lineages(A)[root]
        k, start, end, cut = m.ROOTS[arm][root]
        q = (m.dg.dd.load_ck(os.path.join(SRC, arm, "checkpoints", end)).get("refine_meta") or {}).get("queue")
        rem = m.remainder(L, A)
        assert len(rem) == len(q) and all(abs(a_[0] - b_[0]) <= 1e-12 and list(a_[1:]) == list(b_[1:]) for a_, b_ in zip(rem, q)), (arm, root)
        assert bool(rem) is cut


def test_T27_the_owned_launches_and_the_census_add_up():
    m = _c()
    _need(os.path.join(SRC, "A1", "coupled.npz"))
    arm_dir = os.path.join(SRC, "A1")
    A = m.attempts_of(m.events_of(os.path.join(arm_dir, "iterates.jsonl")))
    L = m.lineages(A)[18]
    til = m.committed_tiling(L, A)
    own = m.owned_launches(arm_dir, A, til)
    assert own and all(os.path.exists(os.path.join(arm_dir, x + ".pfidb")) for x in own)
    keys = {m._host_chunk(e_) for x in til for e_ in A[x["id"]]["evals"]}
    assert all((int(x[1:5]), int((m._RUNK.match(x).group(2)) or 0)) in keys for x in own)
    cen = m.host_census(arm_dir, L, A, failures={})
    com = {str(x["id"]) for x in til}
    assert sum(c_["launches"] for i, c_ in cen.items() if i in com) == len(own)
    assert all(not c_["missing_evidence"] for c_ in cen.values())


def test_T28_the_tile_reading(tmp_path):
    m = _c()
    _ladder()
    import w4b_ladder as w
    wd = tmp_path / "T"
    wd.mkdir()
    ev = [dict(event="header", schema=w.ITERATES_JSONL_SCHEMA)]
    for k in range(4):
        ev += [dict(event="iterate", rec=dict(k=k, attempt=0, it=0, resid_max=0.5, m47=dict(cap_resid_m3=0.0))),
               dict(event="accept", k=k, attempt=0, it=0), dict(event="chunk_commit", k=k, t=0.1 * k, dt=0.1, t_end=0.1 * (k + 1), flagged=False)]
    ev.append(dict(event="end", status="ok"))
    (wd / "iterates.jsonl").write_text("".join(json.dumps(e_) + "\n" for e_ in ev))
    got = m.tile_read(str(wd), [0.1] * 4, 0.4)
    assert got["success"] is True and got["reached"] is True and len(got["leaves"]) == 4
    assert m.tile_read(str(wd), [0.1] * 8, 0.8)["success"] is False


def test_T29_R_scores_P5_unscored_when_N_I_stopped(tmp_path, monkeypatch):
    m = _c()
    out = str(tmp_path)
    monkeypatch.setattr(m, "order_check", lambda out_, stage: dict(pass_=True))
    monkeypatch.setattr(m, "_exit", lambda out_, name: dict(pass_=True))
    m._save(out, m._key("A"), dict(predictions=dict(P1="hit", P2="miss", P3="hit", P4="unscored"), eligible=[dict(arm="A3", root=102, depth=3)]))
    m._save(out, m._key("NI"), dict(outcome="stop", why="mismatch"))
    m.stage_R(out, log=lambda x: None)
    assert m._load(out, m._key("R"))["predictions"]["P5"] == "unscored"


def test_T1b_an_accept_marks_its_evaluation_retained_as_the_ladder_reader_does(tmp_path):
    m = _c()
    _ladder()
    import w4b_ladder as w
    ev = _lineage(GEO(100, 0.9), GEO(50, 0.9), GEO(25, 0.9))
    A = m.attempts_of(ev)
    assert A[13]["evals"][1].get("retained") is True and not A[13]["evals"][0].get("retained")
    p_ = tmp_path / "s.jsonl"
    p_.write_text(json.dumps(dict(event="header", schema=w.ITERATES_JSONL_SCHEMA)) + "\n" + "".join(json.dumps(e_) + "\n" for e_ in ev))
    st = w.read_iterates_jsonl(str(p_))
    mine = {(r_["attempt_id"], r_["it"]): r_.get("retained") for a_ in A.values() for r_ in a_["evals"]}
    ref = {(r_["attempt_id"], r_["it"]): r_.get("retained") for r_ in st["records"] + st["partial"] + st.get("discarded", [])}
    assert mine == ref



def test_T19b_the_natives_follow_the_work_log_outcomes(tmp_path):
    """§12-4 with §14-1: each launch's contract by its archived outcome, and the replay's outcome equal to the archive's."""
    m = _c()
    a, r = tmp_path / "arch", tmp_path / "rep"
    _launch3(a, "c0005r16p0a0", "c0004p1a0.out.press.00001.pfb", completed=True, press=False, short=True, kinsol=3)   # failed, 'Problem solved'
    _launch3(a, "c0005r16p0a1", "c0004p1a0.out.press.00001.pfb")
    _launch3(r, "c0005p0a0", "c0004p1a0.out.press.00001.pfb", completed=True, press=False, short=True, kinsol=3)
    _launch3(r, "c0005p0a1", "c0004p1a0.out.press.00001.pfb")
    owned = ["c0005r16p0a0", "c0005r16p0a1"]
    old = {"c0005r16p0a0": "failed", "c0005r16p0a1": "completed"}
    new = {"c0005p0a0": "failed", "c0005p0a1": "completed"}
    assert m.natives_equal_I(str(r), str(a), owned, {5: 16}, outcomes_old=old, outcomes_new=new)["pass_"] is True
    assert m.natives_equal_I(str(r), str(a), owned, {5: 16}, outcomes_old=old, outcomes_new=dict(new, c0005p0a0="completed"))["pass_"] is False
    assert m.natives_equal_I(str(r), str(a), owned, {5: 16}, outcomes_old=old, outcomes_new={"c0005p0a1": "completed"})["pass_"] is False
    assert m.natives_equal_I(str(r), str(a), owned, {5: 16}, outcomes_old=dict(old, c0005r16p0a0="completed"), outcomes_new=new)["pass_"] is False
