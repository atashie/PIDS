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
