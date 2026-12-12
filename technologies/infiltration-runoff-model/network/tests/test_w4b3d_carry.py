"""W4b-3d (prereg docs/plans/2026-12-10-W4b-3d-capture-iteration-prereg.md §6, §11-8, §12-3): W4b-3c's carry-forward (j)-(o), written before
the code (W4b-3c record §11). (j) G-A's required fields, flag/R consistency and the cut rule's trailing remainder; 'not read' never scored
as a miss. (k) gate I's full field set on both sides, the exported M49 book, no replay refinement metadata. (l) each launch outcome
validated against its evidence. (m) a committed chunk recovered from an interrupted stream. (n) the A0 projection's population checks and
child ids. (o) a run's sealed inventory verified on reuse. Synthetic data, no ParFlow."""
import json
import os

import numpy as np
import pytest

from test_w4b_extensions import _ladder                                    # noqa: E402
from test_w4b3c import _lineage, _ev, GEO, _launch3                        # noqa: E402
from test_w4b3c_carry2 import _launch, _a0_archive                         # noqa: E402


def _c():
    _ladder()
    import w4b3c
    return w4b3c


def _bb():
    _ladder()
    import w4b3b
    return w4b3b


# ==== (j) G-A ===============================================================================================================================
def _drop(ev, aid, it, field):
    out = []
    for e_ in ev:
        if e_["event"] == "iterate" and e_["rec"]["attempt_id"] == aid and e_["rec"]["it"] == it:
            r_ = dict(e_["rec"])
            if "." in field:
                a, b = field.split(".")
                r_[a] = {k_: v for k_, v in r_[a].items() if k_ != b}
            else:
                r_.pop(field)
            e_ = dict(e_, rec=r_)
        out.append(e_)
    return out


@pytest.mark.parametrize("field", ["resid_max", "limiting", "m47.cap_resid_m3", "t", "dt"])
def test_j1_GA_requires_the_fields_its_readers_read(field):
    m = _c()
    ev = _drop(_lineage(GEO(100, 0.9), GEO(50, 0.9), GEO(25, 0.9)), 11, 3, field)
    A = m.attempts_of(ev)
    assert m.ga_gate(m.lineages(A)[10], A)["pass_"] is False


def test_j2_GA_checks_flag_and_R_consistency():
    m = _c()
    rs = [5.0, 4.0, 3.0, 2.0, 1.5, 1.2, 1.1, 0.9]                            # a flagged quarter whose terminal R is below 1
    A = m.attempts_of(_lineage(GEO(100, 0.9), GEO(50, 0.9), rs))
    assert m.ga_gate(m.lineages(A)[10], A)["pass_"] is False
    ev = _lineage(GEO(100, 0.9), GEO(50, 0.9), GEO(25, 0.9))
    ev = [dict(e_, it=0) if (e_["event"] == "accept" and e_["k"] == 6) else e_ for e_ in ev]   # an unflagged commit accepted at R 2.0
    A2 = m.attempts_of(ev)
    assert m.ga_gate(m.lineages(A2)[10], A2)["pass_"] is False


def test_j3_a_cut_lineage_may_lack_only_its_trailing_remainder():
    m = _c()
    ev = _lineage(GEO(100, 0.9), GEO(50, 0.9), GEO(25, 0.9))
    hole = [e_ for e_ in ev if not ((e_["event"] == "iterate" and e_["rec"]["attempt_id"] == 13) or (e_["event"] == "chunk_commit" and e_["attempt_id"] == 13)
                                    or (e_["event"] == "accept" and e_["k"] == 6))]   # 13 missing, the later 14 present
    A = m.attempts_of(hole)
    assert m.ga_gate(m.lineages(A)[10], A, cut=True)["pass_"] is False


def test_j4_P1_not_read_is_never_a_miss():
    m = _c()
    assert m.score("P1", dict(statuses=["capture-limited"] * 6 + ["not read"])) == "unscored"
    assert m.score("P2", dict(items=[("head-limited", "far:5:0", "channel")] * 4 + [("not read", None, None)])) == "unscored"


# ==== (k) gate I ============================================================================================================================
def _series(n_rows, n_m40):
    S = {f: np.arange(float(n_rows)) for f in ("times", "exchange_rate", "fb_resid", "outlet_vol", "network_inflow", "pond_sump")}
    S.update({f: np.arange(n_rows * 2.0).reshape(n_rows, 2) for f in ("V_seg", "seg_carry", "seg_delivered", "seg_capture")})
    S.update(fb_flag=np.zeros(n_rows, bool), fb_iters=np.zeros(n_rows, int), m40_booked=np.zeros((n_m40, 2)), m40_proposal=np.zeros((n_m40, 2)))
    return S


def test_k1_every_registered_series_is_required_on_both_sides():
    m = _c()
    old = _series(7, 6)
    i0, n = 3, 2
    new = {f: (v[i0:i0 + n + 1] if f in m.STATE_SERIES + m.CHUNK_SERIES else v[i0:i0 + n]) for f, v in old.items()}
    assert m.series_equal(new, old, i0, n)["pass_"] is True
    for f in ("seg_capture", "m40_booked"):
        assert m.series_equal({k_: v for k_, v in new.items() if k_ != f}, {k_: v for k_, v in old.items() if k_ != f}, i0, n)["pass_"] is False
    assert m.series_equal({}, {}, i0, n)["pass_"] is False


def test_k2_the_exported_M49_book_is_compared():
    m = _c()
    book = [dict(mode="refresh", m=2, scale=1.0, cells=[[0, 6]], cap_m_d=[3.0 + j], pieces=[dict(d=1e-4, W_start_m=[0.001 * j])]) for j in range(5)]
    assert m.m49_equal(book[2:4], book, 2, 2)["pass_"] is True
    bad = [dict(b, cap_m_d=[9.0]) if j == 1 else b for j, b in enumerate(book[2:4])]
    assert m.m49_equal(bad, book, 2, 2)["pass_"] is False
    assert m.m49_equal(book[2:3], book, 2, 2)["pass_"] is False


def test_k3_a_replay_with_refinement_metadata_fails_the_end():
    m = _c()
    host = lambda n_near: dict(press=np.zeros(2), pond=np.zeros(2), n_near=n_near, ic=("pfb", "c0005p1a0.out.press.00001.pfb"))   # noqa: E731
    old = dict(t=1.0, V=np.zeros(2), host=host(0), refine_meta=dict(queue=[]))
    assert m.end_equal(dict(t=1.0, V=np.zeros(2), host=host(0)), old, old, {})["pass_"] is True
    assert m.end_equal(dict(t=1.0, V=np.zeros(2), host=host(0), refine_meta=dict(queue=[[0.1, 1, 3]])), old, old, {})["pass_"] is False


# ==== (l) the launch outcome validated against its evidence ==================================================================================
def test_l1_each_outcome_needs_its_own_evidence(tmp_path):
    b = _bb()
    g, o = tmp_path / "g", tmp_path / "o"
    ev = lambda d_, n_: b.launch_evidence(str(d_), n_)                        # noqa: E731
    _launch(g, "x0", completed=True)                                         # a completed launch: endpoint, table to the stop, a dump at the end
    _launch(o, "x0", completed=True)
    assert b.launch_equal(ev(g, "x0"), ev(o, "x0"), outcome="completed") == []
    _launch(g, "x1", completed=False, press=False, dump_row=False, last_kinsol=3)   # a failed launch: no endpoint, the table short of the stop
    _launch(o, "x1", completed=False, press=False, dump_row=False, last_kinsol=3)
    assert b.launch_equal(ev(g, "x1"), ev(o, "x1"), outcome="failed") == []
    _launch(g, "x2", completed=False, press=False, table=False, last_kinsol=1)  # 'failed' with no table and a successful last solve
    _launch(o, "x2", completed=False, press=False, table=False, last_kinsol=1)
    assert b.launch_equal(ev(g, "x2"), ev(o, "x2"), outcome="failed") != []
    _launch(g, "x3", completed=True, dump_row=False)                         # 'completed' whose table stops before the stop time
    _launch(o, "x3", completed=True, dump_row=False)
    assert b.launch_equal(ev(g, "x3"), ev(o, "x3"), outcome="completed") != []
    _launch(g, "x4", completed=False, press=False, table=False, last_kinsol=3)  # an evidenced abort: no table allowed
    _launch(o, "x4", completed=False, press=False, table=False, last_kinsol=3)
    assert b.launch_equal(ev(g, "x4"), ev(o, "x4"), outcome="caught_abort") == []
    assert b.launch_equal(ev(g, "x4"), ev(o, "x4"), outcome="failed") != []   # a failure needs its table short of the stop


# ==== (m) a commit recovered from an interrupted stream ======================================================================================
def test_m1_a_committed_chunk_is_read_from_a_stream_without_its_end(tmp_path):
    m = _c()
    _ladder()
    import w4b_ladder as w
    wd = tmp_path / "run"
    wd.mkdir()
    ev = [dict(event="header", schema=w.ITERATES_JSONL_SCHEMA),
          dict(event="iterate", rec=dict(k=0, attempt=0, it=0, resid_max=3.0, m47=dict(cap_resid_m3=0.0))),
          dict(event="chunk_commit", k=0, t=0.1, dt=0.001, t_end=0.101, flagged=True)]           # no 'end': the run was killed
    (wd / "iterates.jsonl").write_text("".join(json.dumps(e_) + "\n" for e_ in ev))
    got = m.stream_outcome(str(wd), t_end=0.101)
    assert got["commits"] == 1 and got["status"] == "flagged" and got["complete"] is False
    assert m.stream_outcome(str(tmp_path / "none"), t_end=0.101) is None


# ==== (n) the A0 projection's population checks; child ids ===================================================================================
def test_n1_the_projection_requires_the_header_every_checkpoint_and_the_array_lengths(tmp_path):
    b = _bb()
    _a0_archive(tmp_path / "ok")
    assert b.project_a0a(str(tmp_path / "ok"), str(tmp_path / "ok_p"))["activity"]["pass_"] is True
    _a0_archive(tmp_path / "short", mutate=lambda arr, cks, ev: arr.update(refine_depths=np.zeros(1, int)))
    assert b.project_a0a(str(tmp_path / "short"), str(tmp_path / "short_p"))["activity"]["pass_"] is False
    _a0_archive(tmp_path / "nohead", mutate=lambda arr, cks, ev: ev.pop(0))
    assert b.project_a0a(str(tmp_path / "nohead"), str(tmp_path / "nohead_p"))["activity"]["pass_"] is False
    _a0_archive(tmp_path / "nock", mutate=lambda arr, cks, ev: cks.pop(1))
    assert b.project_a0a(str(tmp_path / "nock"), str(tmp_path / "nock_p"))["activity"]["pass_"] is False


def test_n2_a_child_id_must_be_its_own():
    b = _bb()
    base = dict(k=0, attempt=0, it=0, resid_max=1.5, limiting="far:1:0", host=dict(run_name="c0015p1a0", rejected=0, rung=0))
    g3 = dict(base, attempt=1, depth=1, parent=7, attempt_id=8, disposition="committed", host=dict(run_name="c0015r8p1a0", rejected=0, rung=0))
    assert b.child_records_equal([g3], [base], offset=8, k_map=0, parent_id=7, expect_id=8)["pass_"] is True
    assert b.child_records_equal([dict(g3, attempt_id=7)], [base], offset=8, k_map=0, parent_id=7, expect_id=8)["pass_"] is False   # its parent's id
    assert b.child_records_equal([dict(g3, attempt_id=999)], [base], offset=8, k_map=0, parent_id=7, expect_id=8)["pass_"] is False


# ==== (o) a run's sealed inventory verified on reuse =========================================================================================
def test_o1_a_sealed_run_refuses_a_changed_inventory(tmp_path):
    m = _c()
    out = tmp_path / "out"
    rd = out / "B0_A3_102"
    rd.mkdir(parents=True)
    (rd / "a.txt").write_text("a")
    m._save(str(out), m._key("B0_A3_102"), dict(outcome="ran"))
    m.seal_run(str(out), "B0_A3_102")
    assert m.verify_run_seal(str(out), "B0_A3_102")["pass_"] is True
    (rd / "b.txt").write_text("b")
    assert m.verify_run_seal(str(out), "B0_A3_102")["pass_"] is False
    with pytest.raises(FileExistsError):
        m.seal_run(str(out), "B0_A3_102")                                    # a seal is written once
