"""W4b-3-diag (prereg docs/plans/2026-12-01-W4b-3-diag-flags-prereg.md, amended §11): the build's tests, written before the code. The
driver is `parflow/cases/w4b3diag.py`. Mock tests first (no ParFlow); the archive tests read W4b-3's attempt-2 archive and skip without it."""
import json
import os
import sys

import numpy as np
import pytest

from test_w4b_extensions import _ladder                                  # noqa: E402

quiet = lambda *a, **k: None                                             # noqa: E731
SRC = os.path.expanduser("~/parflow-runs/w4b3_a2")


def _dg():
    _ladder()                                                            # the cases directory on the path
    import w4b3diag
    return w4b3diag


def _need(*paths):
    for p_ in paths:
        if not os.path.exists(p_):
            pytest.skip(f"archive absent: {p_}")


def _rec(k, it, r, lim="far:1:0", n=3, contact="head", cdry="seepage", full=False, wet=0.5, U=0.1, head=None, branch="head", cap=0.0,
         conv=False, sid=1):
    """A synthetic iterate record: segment `sid` carries the given states, the others steady."""
    rec = dict(k=k, attempt=0, it=it, resid_max=float(r), limiting=lim, limiting_raw_m=float(r) * 2e-4,
               contact=["head"] * n, contact_dry=["seepage"] * n, full_seg=[False] * n, wet_frac=[0.5] * n, u_sum=[0.1] * n,
               wl=dict(slices=[None] * n, branch=["head"] * n),
               m47=dict(cap_resid_m3=float(cap), converged=bool(conv), resid_max_all=float(r), limiting=lim),
               host=dict(rejected=0, rung=0, tol_used=1e-9, native=dict(failures=0)))
    rec["contact"][sid], rec["contact_dry"][sid], rec["full_seg"][sid] = contact, cdry, full
    rec["wet_frac"][sid], rec["u_sum"][sid], rec["wl"]["branch"][sid] = wet, U, branch
    if head is not None:
        rec["wl"]["slices"][sid] = dict(head=list(head), gross_in=[0.0] * len(head), gross_out=[0.0] * len(head), shares=[0.0] * len(head))
    return rec


# ==== T1: names and limiting components ====================================================================================================
def test_T1a_the_limiting_component_is_parsed():
    b = _dg()
    assert b.parse_limiting("far:18:0") == dict(side="far", sid=18, layer=0)
    assert b.parse_limiting("fill:20") == dict(side="fill", sid=20, layer=None)
    with pytest.raises(ValueError):
        b.parse_limiting("cap:3")


def test_T1b_the_deck_names_are_parsed():
    """§11-2: c<k>[r<n>]p<i>a<a>[d<m>] -- r the host's restores (here the feedback iterate), p the piece, a the ladder attempt, d the dump retry."""
    b = _dg()
    assert b.deck_name("c0020r1p0a3d1") == dict(k=20, r=1, p=0, a=3, d=1)
    assert b.deck_name("c0020p1a0") == dict(k=20, r=0, p=1, a=0, d=0)
    assert b.deck_name("c0019r7p1a0") == dict(k=19, r=7, p=1, a=0, d=0)
    assert b.deck_name("c0020r1a0") is None                             # no piece label: not a G2r deck


# ==== T2: M47 status and the trajectory (§11-2, §11-3) ======================================================================================
def test_T2a_capture_limited_needs_converged_heads_and_an_unconverged_capture():
    b = _dg()
    assert b.m47_status(_rec(5, 7, 0.27, cap=3.1e-6))["capture_limited"] is True
    assert b.m47_status(_rec(5, 7, 1.5, cap=3.1e-6))["capture_limited"] is False
    assert b.m47_status(_rec(5, 7, 0.2, cap=5e-8))["capture_limited"] is False
    s = b.m47_status(_rec(5, 7, 0.2, cap=5e-8, conv=True))
    assert s["success"] is True and b.m47_status(_rec(5, 7, 0.2, cap=2e-7))["success"] is False


def test_T2b_q_is_the_median_of_the_last_three_ratios():
    """§11-2: q over r_4..r_7 (three ratios); the increases among them; the four-ratio median beside it; n* only when q < 1 and r_7 > 1."""
    b = _dg()
    r = [100.0, 50.0, 40.0, 30.0, 12.697, 124.168, 120.516, 11.993]
    t = b.trajectory(r)
    rat = [124.168 / 12.697, 120.516 / 124.168, 11.993 / 120.516]
    assert abs(t["q"] - float(np.median(rat))) < 1e-15 and t["n_increase"] == 1
    assert abs(t["q4"] - float(np.median([12.697 / 30.0] + rat))) < 1e-15
    g = b.trajectory([64.0, 32.0, 16.0, 8.0, 4.0, 2.0, 1.6, 1.28])
    assert abs(g["q"] - 0.8) < 1e-12 and g["n_star"] == 8 + int(np.ceil(np.log(1 / 1.28) / np.log(0.8)))
    assert b.trajectory([4.0, 3.0, 2.0, 1.0, 0.9, 0.8, 0.7, 0.6])["n_star"] is None        # r_7 <= 1
    assert b.trajectory([1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0])["n_star"] is None        # q >= 1


# ==== T3: the switching rule as written (P2) and the inventory (§11-2) ===================================================================
def test_T3a_P2s_rule_reads_the_lumped_states_only():
    b = _dg()
    steady = [_rec(5, i, 2.0) for i in (5, 6, 7)]
    assert b.switch_p2(steady, 1) is False
    sw = [_rec(5, 5, 2.0), _rec(5, 6, 2.0, contact="noflow"), _rec(5, 7, 2.0)]
    assert b.switch_p2(sw, 1) is True
    assert b.switch_p2([_rec(5, 5, 2.0, wet=0.0), _rec(5, 6, 2.0, wet=0.2), _rec(5, 7, 2.0)], 1) is True
    assert b.switch_p2([_rec(5, 5, 2.0, U=-0.1), _rec(5, 6, 2.0, U=0.3), _rec(5, 7, 2.0)], 1) is True
    assert b.switch_p2([_rec(5, 5, 2.0, full=True), _rec(5, 6, 2.0), _rec(5, 7, 2.0)], 1) is True
    dw = [_rec(5, 5, 2.0, head=[1] * 5), _rec(5, 6, 2.0, head=[1] * 4 + [0]), _rec(5, 7, 2.0, head=[1] * 4 + [0])]
    assert b.switch_p2(dw, 1) is False                                   # a drywell slice change does not score P2


def test_T3b_the_inventory_reports_every_item_apart():
    b = _dg()
    dw = [_rec(5, 5, 2.0, head=[1] * 5, cdry=None), _rec(5, 6, 2.0, head=[1] * 4 + [0], cdry=None),
          _rec(5, 7, 2.0, head=[1] * 4 + [0], cdry=None, branch="flux")]
    inv = b.switch_inventory(dw, 1)
    assert inv["slices_head"] == [5, 4, 4] and inv["slices_change"] is True and inv["branch_change"] is True
    assert inv["contact_change"] is False and inv["contact_dry_change"] is False and inv["p2"] is False
    cnt = b.switch_counts(dw)
    assert cnt["slices_change"] == 1 and cnt["branch_change"] == 1 and cnt["contact_change"] == 0


# ==== T4: the populations and G-A (§11-1) =================================================================================================
def test_T4a_G_A_per_population():
    b = _dg()
    recs = {44: [_rec(44, i, 2.0) for i in range(8)], 43: [_rec(43, i, 0.5) for i in range(6)], 20: [_rec(20, 0, 3.0)]}
    ok = b.ga_gate(recs[44], 8, True)
    assert ok["pass_"] is True
    assert b.ga_gate(recs[44][:7], 8, True)["pass_"] is False             # a committed flag needs its eight records
    assert b.ga_gate(recs[44], 8, False)["pass_"] is False                # and its start checkpoint
    bad = [dict(x) for x in recs[44]]
    del bad[3]["wl"]
    assert b.ga_gate(bad, 8, True)["pass_"] is False                      # a missing field
    assert b.ga_gate(recs[43], None, True)["pass_"] is True               # a control: its own count
    assert b.ga_gate(recs[20], 1, True)["pass_"] is True                  # the censored chunk: its one completed evaluation


# ==== T5: the replays' controls (§11-3) ===================================================================================================
def test_T5a_sub_chunks_tile_the_interval_on_the_base_unit():
    b = _dg()
    assert b.subchunks(0.003472, 2) == [0.001736, 0.001736]
    h = b.subchunks(0.003123, 2)
    assert h == [0.001562, 0.001561] and abs(sum(h) - 0.003123) < 1e-12
    q = b.subchunks(0.003123, 4)
    assert len(q) == 4 and max(q) - min(q) <= 1.0000001e-6 and abs(sum(q) - 0.003123) < 1e-12
    assert all(abs(x * 1e6 - round(x * 1e6)) < 1e-6 for x in h + q)


def test_T5b_each_mode_changes_only_its_named_keys():
    b = _dg()
    ck = dict(t=0.1, k=7)
    base = b.replay_kw("A2", 0.003472, ck, "/tmp/src", "B0")
    g2 = b.b3.g2r_kw("rc_loam_dry", "L1")
    assert {k_ for k_ in base if base[k_] != g2.get(k_)} == {"start", "src_dir", "schedule", "t_end"}
    assert base["schedule"] == [0.003472] and abs(base["t_end"] - 0.103472) < 1e-12
    b1 = b.replay_kw("A2", 0.003472, ck, "/tmp/src", "B1")
    assert b1["feedback"] == dict(g2["feedback"], max_iter=32) and {k_ for k_ in b1 if b1[k_] != base[k_]} == {"feedback"}
    b2 = b.replay_kw("A2", 0.003472, ck, "/tmp/src", "B2")
    assert b2["schedule"] == [0.001736, 0.001736] and {k_ for k_ in b2 if b2[k_] != base[k_]} == {"schedule"}
    assert b.replay_kw("A2", 0.003472, ck, "/tmp/src", "B2b")["schedule"] == b.subchunks(0.003472, 4)
    b3_ = b.replay_kw("A2", 0.003472, ck, "/tmp/src", "B3")
    assert b3_["feedback"]["max_iter"] == 32 and b3_["schedule"] == [0.001736, 0.001736]
    b4 = b.replay_kw("A1", 0.003006, ck, "/tmp/src", "B4_0.1")
    assert b4["host_tol_factor"] == 0.1 and {k_ for k_ in b4 if b4[k_] != b.replay_kw("A1", 0.003006, ck, "/tmp/src", "B0")[k_]} == {"host_tol_factor"}
    with pytest.raises(ValueError):
        b.replay_kw("A2", 0.003472, ck, "/tmp/src", "B4_0.1")             # B4 is A1's only


# ==== T6: gate I's clauses (§11-4) ========================================================================================================
def test_T6a_records_are_equal_after_the_index_map_only():
    b = _dg()
    old = [_rec(44, i, 2.0 - 0.1 * i) for i in range(8)]
    new = [dict(x, k=0) for x in old]
    assert b.records_equal(new, old, 44)["pass_"] is True
    one = [dict(x) for x in new]
    del one[2]["wl"]
    assert b.records_equal(one, old, 44)["pass_"] is False                # a field on one side only
    two = [dict(x) for x in new]
    two[5] = dict(two[5], resid_max=1.2345)
    assert b.records_equal(two, old, 44)["pass_"] is False
    assert b.records_equal(new[:7], old, 44)["pass_"] is False


def test_T6b_the_end_state_exempts_only_the_row_counters_and_vconv():
    b = _dg()
    ck = dict(t=0.2, V=np.arange(3.0), carry=dict(c=np.ones(2)), host=dict(press=np.ones((2, 2)), n_rows=16, n_piece_rows=32, n_attempts=16,
                                                                            vconv=np.ones(2), dt0=1e-4, k=45))
    new = dict(t=0.2, V=np.arange(3.0), carry=dict(c=np.ones(2)), host=dict(press=np.ones((2, 2)), n_rows=1, n_piece_rows=2, n_attempts=1,
                                                                             vconv=np.zeros(2), dt0=1e-4, k=45))
    assert b.state_equal(new, ck)["pass_"] is True
    new["host"]["press"] = np.ones((2, 2)) * 1.0000001
    assert b.state_equal(new, ck)["pass_"] is False
    new["host"]["press"] = np.ones((2, 2))
    new["host"]["dt0"] = 2e-4
    assert b.state_equal(new, ck)["pass_"] is False


def test_T6c_the_natives_need_the_whole_inventory(tmp_path):
    b = _dg()
    for d_ in ("n", "o"):
        (tmp_path / d_).mkdir()
        for nm in ("c0044p0a0", "c0044p1a0", "c0044r1p0a0", "c0044r1p1a0"):
            (tmp_path / d_ / f"{nm}.pfidb").write_text("2\n1\nA\n1\nx\n1\nB\n1\ny\n")
            (tmp_path / d_ / f"{nm}.out.press.00001.pfb").write_bytes(b"P")
    assert b.natives_equal(str(tmp_path / "n"), str(tmp_path / "o"), 44, step_tables=False)["pass_"] is True
    (tmp_path / "n" / "c0044r1p1a0.out.press.00001.pfb").write_bytes(b"Q")
    assert b.natives_equal(str(tmp_path / "n"), str(tmp_path / "o"), 44, step_tables=False)["pass_"] is False
    os.remove(tmp_path / "n" / "c0044r1p1a0.pfidb")
    assert b.natives_equal(str(tmp_path / "n"), str(tmp_path / "o"), 44, step_tables=False)["pass_"] is False


# ==== T7: stage C's staging (§11-5) =======================================================================================================
def _deck(d_, name, tol="1e-9"):
    d_.mkdir(parents=True, exist_ok=True)
    kv = {"TimingInfo.StopTime": "0.0015", "Solver.Nonlinear.ResidualTol": tol, "Geom.domain.ICPressure.FileName": "ic.pfb",
          "Solver.EvapTrans.FileName": "src.pfb"}
    body = f"{len(kv)}\n" + "".join(f"{len(k_)}\n{k_}\n{len(v_)}\n{v_}\n" for k_, v_ in kv.items())
    (d_ / f"{name}.pfidb").write_text(body)
    for f in ("ic.pfb", "src.pfb"):
        (d_ / f).write_bytes(b"I" + f.encode())
        (d_ / (f + ".dist")).write_bytes(b"D")
    return body


def test_T7a_an_unchanged_deck_is_byte_equal_and_a_tolerance_arm_changes_one_key(tmp_path):
    b = _dg()
    body = _deck(tmp_path / "src", "c0020r1p0a0")
    st = b.stage_deck(str(tmp_path / "src"), "c0020r1p0a0", str(tmp_path / "c0"))
    assert (tmp_path / "c0" / "c0020r1p0a0.pfidb").read_text() == body and st["changed"] == {}
    assert sorted(st["staged"]) == ["ic.pfb", "ic.pfb.dist", "src.pfb", "src.pfb.dist"]
    assert not any(os.path.islink(tmp_path / "c0" / f) for f in os.listdir(tmp_path / "c0"))
    st2 = b.stage_deck(str(tmp_path / "src"), "c0020r1p0a0", str(tmp_path / "c1"), residual_tol=1e-7)
    assert st2["changed"] == {"Solver.Nonlinear.ResidualTol": ["1e-9", "1e-07"]}
    db = b.pf_logs.read_pfidb(str(tmp_path / "c1" / "c0020r1p0a0.pfidb"))
    assert db["Solver.Nonlinear.ResidualTol"] == "1e-07" and db["TimingInfo.StopTime"] == "0.0015"
    with pytest.raises(FileExistsError):
        b.stage_deck(str(tmp_path / "src"), "c0020r1p0a0", str(tmp_path / "c0"))
    with pytest.raises(ValueError):
        b.stage_deck(str(tmp_path / "src"), "c0020r1p0a0", str(tmp_path / "src" / "inside"))


# ==== T8: the outcomes and the predictions (§11-3, §11-8) =================================================================================
@pytest.mark.parametrize("res, want", [
    (dict(I=True, B1=True, B2=False, B2b=False), "budget only"),
    (dict(I=True, B1=False, B2=True), "refinement only"),
    (dict(I=True, B1=False, B2=False, B2b=True), "refinement only"),
    (dict(I=True, B1=True, B2=True), "either"),
    (dict(I=True, B1=False, B2=False, B2b=False, B3=True), "combined only"),
    (dict(I=True, B1=False, B2=False, B2b=False, B3=False), "neither"),
    (dict(I=False), "unread"),
    (dict(I=True, B1=None, B2=False, B2b=False), "censored"),
])
def test_T8a_the_outcome_per_arm(res, want):
    assert _dg().arm_outcome(res) == want


def test_T8b_the_frozen_scoring():
    b = _dg()
    assert b.score("P1", dict(far=10, n=15)) == "miss" and b.score("P1", dict(far=12, n=15)) == "hit"
    assert b.score("P2", dict(A2=False, A3=True)) == "miss" and b.score("P2", dict(A2=True, A3=True)) == "hit"
    assert b.score("P3", dict(first=[False, False, False])) == "hit" and b.score("P3", dict(first=[False, True, False])) == "miss"
    assert b.score("P4", dict(I=[True, True, True])) == "hit" and b.score("P4", dict(I=[True, False, True])) == "miss"
    assert b.score("P4", dict(I=[True, None, True])) == "unscored"
    assert b.score("P5", dict(A2="refinement only", A3="either")) == "hit"
    assert b.score("P5", dict(A2="budget only", A3="either")) == "miss"
    assert b.score("P5", dict(A2="unread", A3="either")) == "unscored"
    assert b.score("P6", dict(a2_complete=False)) == "miss" and b.score("P6", dict(a2_complete=True)) == "hit"
    assert b.score("P6", dict(a2_complete=None)) == "unscored"


# ==== T9: records and the order (§8, §11-6, §11-7) ========================================================================================
def test_T9a_records_are_created_exclusively(tmp_path):
    b = _dg()
    b._save(str(tmp_path), "W4b3diag_X", dict(a=1))
    with pytest.raises(FileExistsError):
        b._save(str(tmp_path), "W4b3diag_X", dict(a=2))
    assert json.load(open(tmp_path / "W4b3diag_X.json")) == dict(a=1)


def test_T9b_the_stages_run_in_order(tmp_path, monkeypatch):
    b = _dg()
    out = str(tmp_path)
    monkeypatch.setattr(b, "require_B", lambda out_, st: dict(pass_=True))
    with pytest.raises(SystemExit, match="stage A"):
        b.order_check(out, "B0_A2")
    b._save(out, "W4b3diag_A", dict(pass_=True))
    b.order_check(out, "B0_A2")
    with pytest.raises(SystemExit, match="B0_A2"):
        b.order_check(out, "B1_A2")                                       # B1 after B0 of its arm
    b._save(out, "W4b3diag_B0_A2", dict(outcome="ran", I=dict(pass_=True)))
    b.order_check(out, "B1_A2")
    with pytest.raises(SystemExit, match="identity"):
        os.remove(os.path.join(out, "W4b3diag_B0_A2.json"))
        b._save(out, "W4b3diag_B0_A2", dict(outcome="ran", I=dict(pass_=False)))
        b.order_check(out, "B1_A2")                                       # I failed: the arm's replays are unread, not run
    assert set(b.RUNS) >= {"B0_A2", "B1_A2", "B2_A2", "B2b_A2", "B3_A2", "B0_A1", "B0p_A1", "B4_0.1_A1", "B4_1_A1", "B0_A3"}


# ==== T10: the archives (skip without them) ===============================================================================================
def test_T10a_G_A_on_W4b3s_archives():
    """§11-1: every committed flag has eight records and its start checkpoint; the controls have 4, 6 and 4; A1's chunk 20 has one completed
    evaluation; iterates.json equals the stream where both exist."""
    b = _dg()
    _need(os.path.join(SRC, "A1", "iterates.jsonl"), os.path.join(SRC, "A2", "iterates.json"), os.path.join(SRC, "A3", "iterates.json"))
    pops = b.populations(SRC)
    assert all(x["gate"]["pass_"] for x in pops["flags"]) and len(pops["flags"]) == 15
    assert [len(x["records"]) for x in pops["controls"]] == [4, 6, 4]
    assert len(pops["censored"]["records"]) == 1 and pops["censored"]["records"][0]["it"] == 0
    assert all(b.json_matches_stream(SRC, a_)["pass_"] for a_ in ("A2", "A3"))


def test_T10b_A1s_chunk_20_census():
    """§11-5: the archive's own x10 deck (a2) differs from a0 in ResidualTol only and failed; the terminal abort is a3d1 (no 'Problem solved')."""
    b = _dg()
    _need(os.path.join(SRC, "A1", "c0020r1p0a0.pfidb"))
    cen = b.deck_census(os.path.join(SRC, "A1"), 20)
    by = {x["name"]: x for x in cen}
    assert set(by) == {"c0020p0a0", "c0020p1a0", "c0020r1p0a0", "c0020r1p0a1", "c0020r1p0a2", "c0020r1p0a3", "c0020r1p0a3d1"}
    assert by["c0020r1p0a3d1"]["problem_solved"] is False and all(by[n]["problem_solved"] for n in by if n != "c0020r1p0a3d1")
    assert not by["c0020r1p0a0"]["complete"] and not by["c0020r1p0a2"]["complete"]
    assert b.deck_diff(os.path.join(SRC, "A1"), "c0020r1p0a0", "c0020r1p0a2") == {"Solver.Nonlinear.ResidualTol": ["1e-09", "1e-08"]}


def test_T11a_a_later_head_is_admitted_only_for_the_stage_A_note():
    """§11-7: stage A's record is committed before any replay; the stages after it accept a later git head only when the commits since B
    change nothing but that note."""
    b = _dg()
    assert b.head_ok([]) is True
    assert b.head_ok(["technologies/infiltration-runoff-model/validation/sanity/W4b-3-diag_stageA__2026-12-02.md"]) is True
    assert b.head_ok(["technologies/infiltration-runoff-model/parflow/cases/w4b3diag.py"]) is False
    assert b.head_ok(["technologies/infiltration-runoff-model/validation/sanity/W4b-3-diag_stageA__2026-12-02.md", "x.py"]) is False


# ==== T12 (Codex's landed review, 2026-12-02): the corrections, for reuse ================================================================
def test_T12a_B4_success_is_completion_and_the_M47_success_is_kept_apart():
    """Finding 2: B4 succeeds when the chunk commits and reaches its end (§11-3); M47's convergence is reported beside it."""
    b = _dg()
    ch = [dict(m47=dict(success=False))]
    got = b.replay_success("B4_1", aborted=None, reached=True, chunks=ch, n_sched=1)
    assert got == dict(completion=True, m47=False, success=True)
    got = b.replay_success("B1", aborted=None, reached=True, chunks=ch, n_sched=1)
    assert got == dict(completion=True, m47=False, success=False)
    assert b.replay_success("B4_0.1", aborted="SystemExit: 1", reached=False, chunks=[], n_sched=1)["success"] is False


def test_T12b_the_gates_refuse_missing_evidence(tmp_path):
    """Finding 3: records need the registered fields and contiguous iterates; the end state needs its scientific keys; the natives need a
    press for every deck whose archived run completed (`expect_press`; by default from the archive's census); G-A's controls need their
    accepted count."""
    b = _dg()
    bare = [dict(k=0, it=0)]
    assert b.records_equal(bare, [dict(k=44, it=0)], 44)["pass_"] is False
    old = [_rec(44, i, 2.0) for i in (0, 2)]
    assert b.records_equal([dict(x, k=0) for x in old], old, 44)["pass_"] is False             # iterates not contiguous
    assert b.state_equal({}, {})["pass_"] is False
    for d_ in ("n", "o"):
        (tmp_path / d_).mkdir()
        (tmp_path / d_ / "c0044p0a0.pfidb").write_text("1\n1\nA\n1\nx\n")
        (tmp_path / d_ / "c0044p0a0.out.txt").write_text("Problem solved\n")
    assert b.natives_equal(str(tmp_path / "n"), str(tmp_path / "o"), 44, step_tables=False, expect_press=["c0044p0a0"])["pass_"] is False   # no press on either side
    recs = [_rec(43, i, 0.5) for i in range(6)]
    assert b.ga_gate(recs, 6, True)["pass_"] is True and b.ga_gate(recs, 5, True)["pass_"] is False
    nested = [dict(x) for x in recs]
    nested[2] = dict(nested[2], m47={})
    assert b.ga_gate(nested, 6, True)["pass_"] is False                                       # a nested field


def test_T12c_gate_H_compares_the_failure_itself(tmp_path):
    """Finding 3: gate H needs the replay's .out.txt and KINSOL log byte-equal to the archive's, an uncapped launch, and a table equal in
    every column; an absent output fails."""
    b = _dg()
    for d_ in ("n", "o"):
        (tmp_path / d_).mkdir()
        (tmp_path / d_ / "c0020r1p0a3d1.out.txt").write_text("Node 0: x\n")
        (tmp_path / d_ / "c0020r1p0a3d1.out.kinsol.log").write_text("k\n")
    ok = b.gate_H(str(tmp_path / "n"), str(tmp_path / "o"), "c0020r1p0a3d1", dict(rc=1, capped=False))
    assert ok["pass_"] is True
    assert b.gate_H(str(tmp_path / "n"), str(tmp_path / "o"), "c0020r1p0a3d1", dict(rc=1, capped=True))["pass_"] is False
    os.remove(tmp_path / "n" / "c0020r1p0a3d1.out.kinsol.log")
    assert b.gate_H(str(tmp_path / "n"), str(tmp_path / "o"), "c0020r1p0a3d1", dict(rc=1, capped=False))["pass_"] is False


def test_T12d_the_git_checks_fail_closed(monkeypatch):
    """Finding 4: a git error refuses; every commit since B must change the note alone, and B's head must be an ancestor."""
    b = _dg()
    assert b.commits_ok([["technologies/infiltration-runoff-model/validation/sanity/W4b-3-diag_stageA__2026-12-02.md"]]) is True
    assert b.commits_ok([["x.py"], []]) is False
    monkeypatch.setattr(b, "_git_checked", lambda *a: (_ for _ in ()).throw(SystemExit("git failed")))
    with pytest.raises(SystemExit, match="git"):
        b.commits_since("aaa", "bbb")


def test_T12e_the_order_guards(tmp_path, monkeypatch):
    """Finding 5: B4 needs B0''s identity; B3 needs an explicit failed B2b; a censored B0 leaves I unknown (P4 unscored)."""
    b = _dg()
    out = str(tmp_path)
    monkeypatch.setattr(b, "require_B", lambda out_, st: dict(pass_=True))
    monkeypatch.setattr(b, "note_committed", lambda out_: True)
    b._save(out, "W4b3diag_A", dict(pass_=True))
    b._save(out, "W4b3diag_B0p_A1", dict(outcome="aborted", I=dict(pass_=False)))
    with pytest.raises(SystemExit, match="identity"):
        b.order_check(out, "B4_0.1_A1")
    b._save(out, "W4b3diag_B0_A2", dict(outcome="ran", I=dict(pass_=True)))
    b._save(out, "W4b3diag_B1_A2", dict(outcome="ran", success=False))
    b._save(out, "W4b3diag_B2_A2", dict(outcome="ran", success=False))
    with pytest.raises(SystemExit, match="B2b"):
        b.order_check(out, "B3_A2")
    assert b.identity_of(dict(outcome="censored (deadline)")) is None and b.identity_of(dict(outcome="ran", I=dict(pass_=True))) is True
    assert b.identity_of(dict(outcome="not attempted (allowance)")) is None and b.identity_of(None) is None


def test_T12f_strict_digests_and_the_diagnostics(tmp_path):
    """Findings 6, 7: a missing input refuses (no silent omission); each evaluation's diagnostics and the carry debt are read from the
    records."""
    b = _dg()
    (tmp_path / "a").write_text("x")
    assert set(b.digests_strict([str(tmp_path / "a")])) == {str(tmp_path / "a")}
    with pytest.raises(SystemExit, match="missing"):
        b.digests_strict([str(tmp_path / "a"), str(tmp_path / "gone")])
    r_ = _rec(5, 3, 2.0, head=[1, 1, 0])
    r_["omega_in"], r_["omega_out"] = 0.4, 0.5
    r_["host"]["native"] = dict(steps=12, nni_total=30, nni_max=4, failures=1)
    e_ = b.eval_diagnostics(r_, 1)
    assert e_["omega_in"] == 0.4 and e_["head_mask"] == [True, True, False] and e_["seepage_mask"] == [False, False, True]
    assert e_["native"] == dict(steps=12, nni_total=30, nni_max=4, failures=1) and e_["cap_m3"] == 0.0
    cd = b.carry_debt(np.array([1e-9, -2e-8, -1e-8, 3e-9]))
    assert abs(cd["min_m3"] + 2e-8) < 1e-20 and abs(cd["sum_negative_m3"] + 3e-8) < 1e-20
