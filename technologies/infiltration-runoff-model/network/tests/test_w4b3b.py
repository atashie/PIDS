"""W4b-3b (prereg docs/plans/2026-12-02-W4b-3b-refine-on-flag-prereg.md, amended §11 and §12): the driver's tests, written before the
code. The driver is `parflow/cases/w4b3b.py`: G3's call, N50's name bijection and comparison (§11-3, §12-2), A0a's projected copy
(§11-5, §12-3), the frozen scoring (§11-7, §12-7), the proceed rule with the reused references (§3, §11-10), the order and the records.
Mock tests (no ParFlow); the archive tests read W4b-3's and W4b-3-diag's archives and skip without them."""
import json
import os

import numpy as np
import pytest

from test_w4b_extensions import _ladder                                  # noqa: E402

SRC3 = os.path.expanduser("~/parflow-runs/w4b3_a2")
SRCD = os.path.expanduser("~/parflow-runs/w4b3diag")


def _bb():
    _ladder()
    import w4b3b
    return w4b3b


def _need(*paths):
    for p_ in paths:
        if not os.path.exists(p_):
            pytest.skip(f"archive absent: {p_}")


# ==== T1: G3's call (§1, §11-4) =============================================================================================================
def test_T1_G3_is_G2r_with_refine_and_the_abort_rung_only():
    b = _bb()
    for case in ("FOw", "rc_loam_dry", "rc_clay_dry", "v8_open", "v8_amp", "rc_fo_loam_dry"):
        g2, g3 = b.b3.g2r_kw(case, "L1"), b.g3r_kw(case, "L1")
        assert {k_ for k_ in set(g2) | set(g3) if g2.get(k_) != g3.get(k_)} == {"feedback", "host_abort_rung"}
        assert g3["feedback"] == dict(g2["feedback"], on_limit="refine", max_refine=2) and g3["host_abort_rung"] is True
    a = b.g3_a0a_kw()
    assert a["schedule"] == b.b3.cid_schedule() and "chunk_controls" not in a and a["feedback"]["on_limit"] == "refine"


# ==== T2: N50's name bijection (§12-2) ======================================================================================================
def test_T2_the_name_map_shifts_the_restore_index_by_the_offset_only():
    b = _bb()
    m = b.name_map(8)
    assert m("c0015r8p0a0") == "c0015p0a0" and m("c0015r15p1a2d1") == "c0015r7p1a2d1" and m("src0015r9p0.pfb") == "src0015r1p0.pfb"
    assert m("src0015r8p1.pfb") == "src0015p1.pfb" and m("c0015r8p1a0.out.press.00001.pfb") == "c0015p1a0.out.press.00001.pfb"
    with pytest.raises(ValueError):
        m("c0015p0a0")                                                        # below the offset: not a first-child name
    assert b.name_map(0)("c0016p0a0") == "c0016p0a0"                          # the second child: no mapping


def test_T3_the_mapped_record_comparison_and_its_negative_cases():
    b = _bb()
    base = dict(k=0, attempt=0, it=0, resid_max=1.5, limiting="far:1:0", host=dict(run_name="c0015p1a0", rejected=0, rung=0),
                contact=["head"], wl=dict(slices=[None]), m47=dict(cap_resid_m3=0.0), contact_dry=["seepage"], full_seg=[False],
                wet_frac=[0.5], u_sum=[0.1])
    g3 = dict(base, attempt=1, depth=1, parent=0, attempt_id=1, disposition="committed",
              host=dict(run_name="c0015r8p1a0", rejected=0, rung=0))
    assert b.child_records_equal([g3], [base], offset=8, k_map=0, expect_id=1)["pass_"] is True
    assert b.child_records_equal([dict(g3, resid_max=1.6)], [base], offset=8, k_map=0, expect_id=1)["pass_"] is False      # a scientific field
    # §14-1: the record's `rejected` is the drain policy's count, compared raw; the offset is the host rows' `rejections` only
    assert b.child_records_equal([dict(g3, host=dict(g3["host"], rejected=8))], [base], offset=8, k_map=0, expect_id=1)["pass_"] is False
    assert b.child_records_equal([dict(g3, host=dict(g3["host"], rejected=1))], [base], offset=8, k_map=0, expect_id=1)["pass_"] is False
    assert b.child_records_equal([dict(g3, host=dict(g3["host"], run_name="c0015p1a0"))], [base], offset=8, k_map=0, expect_id=1)["pass_"] is False
    assert b.child_records_equal([dict(g3, depth=2)], [base], offset=8, k_map=0, expect_id=1)["pass_"] is False             # the lineage is checked
    assert b.child_records_equal([g3, g3], [base], offset=8, k_map=0, expect_id=1)["pass_"] is False                        # an extra evaluation


def test_T3b_the_parent_is_compared_without_retained_and_its_disposition_apart():
    """§12-2, §14-1: the discarded parent's evaluations equal the source chunk's on every field except `retained` (the source booked its
    last iterate, G3 discards the parent); every parent evaluation is booked discarded and not retained."""
    b = _bb()
    req = dict(resid_max=1.5, limiting="far:1:0", contact=["head"], contact_dry=["seepage"], full_seg=[False], wet_frac=[0.5], u_sum=[0.1],
               wl=dict(slices=[None]), m47=dict(cap_resid_m3=0.0), host=dict(run_name="c0015p1a0", rejected=0))
    old = [dict(req, k=15, attempt=0, it=i, retained=(i == 1)) for i in range(2)]
    par = [dict(req, k=0, attempt=0, it=i, retained=False, depth=0, parent=None, attempt_id=0, disposition="discarded") for i in range(2)]
    assert b.parent_records_equal(par, old, 15)["pass_"] is True
    assert b.parent_records_equal([par[0], dict(par[1], resid_max=1.6)], old, 15)["pass_"] is False             # a scientific field
    assert b.parent_records_equal([par[0], dict(par[1], disposition="committed")], old, 15)["pass_"] is False    # booked committed
    assert b.parent_records_equal([par[0], dict(par[1], retained=True)], old, 15)["pass_"] is False             # retained
    assert b.parent_records_equal(par[:1], old, 15)["pass_"] is False                                           # an evaluation missing
    assert b.parent_records_equal([], [], 15)["pass_"] is False                                                 # nothing to compare


def _launch_files(dd, nm):
    """W4b-3c (e): the evidence a completed native launch leaves (an .out.txt that says 'Problem solved', a log with its step table,
    a KINSOL log) -- the per-launch contract requires them on both sides."""
    (dd / f"{nm}.out.txt").write_text("Node 0: x\nProblem solved\n")
    (dd / f"{nm}.out.log").write_text("Sequence #       Time         \\Delta t         Dumpfile #   Recompute?\n"
                                      "  000000     0.000000e+00   0.000000e+00 i       000000          n\n"
                                      "  000001     1.736000e-03   1.736000e-03 p       000001          y\n\nEND Log Info\n")
    (dd / f"{nm}.out.kinsol.log").write_text("KINSol return value 1\n")


def test_T4_the_mapped_natives_and_their_negative_cases(tmp_path):
    """§12-2: the first child's decks against B2's -- the deck keys equal after the name map (own name, initial pressure, EvapTrans), the
    referenced inputs and the pressure outputs byte-equal; a missing deck or a changed input fails."""
    b = _bb()

    def deck(path, kv):
        path.write_text(f"{len(kv)}\n" + "".join(f"{len(k_)}\n{k_}\n{len(v_)}\n{v_}\n" for k_, v_ in kv.items()))
    for d_, nm, ic, src in (("g", "c0015r8p0a0", "c0014r7p1a0.out.press.00001.pfb", "src0015r8p0.pfb"),
                            ("g", "c0015r8p1a0", "c0015r8p0a0.out.press.00001.pfb", "src0015r8p1.pfb"),
                            ("o", "c0015p0a0", "c0014r7p1a0.out.press.00001.pfb", "src0015p0.pfb"),
                            ("o", "c0015p1a0", "c0015p0a0.out.press.00001.pfb", "src0015p1.pfb")):
        dd = tmp_path / d_
        dd.mkdir(exist_ok=True)
        piece = nm[nm.index("p") + 1]
        deck(dd / f"{nm}.pfidb", {"Geom.domain.ICPressure.FileName": ic, "Solver.EvapTrans.FileName": src, "TimingInfo.StopTime": "0.001736"})
        (dd / f"{nm}.out.press.00001.pfb").write_bytes(b"P" + piece.encode())
        _launch_files(dd, nm)
        (dd / src).write_bytes(b"S" + piece.encode())
        if not (dd / ic).exists():
            (dd / ic).write_bytes(b"I")
    got = b.child_natives_equal(str(tmp_path / "g"), str(tmp_path / "o"), 15, offset=8, step_tables=False)
    assert got["pass_"] is True and got["decks"] == 2
    (tmp_path / "g" / "src0015r8p1.pfb").write_bytes(b"X")
    assert b.child_natives_equal(str(tmp_path / "g"), str(tmp_path / "o"), 15, offset=8, step_tables=False)["pass_"] is False
    (tmp_path / "g" / "src0015r8p1.pfb").write_bytes(b"S1")
    os.remove(tmp_path / "g" / "c0015r8p1a0.pfidb")
    assert b.child_natives_equal(str(tmp_path / "g"), str(tmp_path / "o"), 15, offset=8, step_tables=False)["pass_"] is False


def test_T4b_the_second_childs_decks_map_the_first_childs_names(tmp_path):
    """§12-2, §14-1: the second child's decks (chunk k+1, no offset of their own) name the first child's last output as their initial
    pressure; the map applies the first child's offset to chunk k's names. Without it (attempt 1's error) the comparison fails."""
    b = _bb()

    def deck(path, kv):
        path.write_text(f"{len(kv)}\n" + "".join(f"{len(k_)}\n{k_}\n{len(v_)}\n{v_}\n" for k_, v_ in kv.items()))
    for d_, ic in (("g", "c0015r12p1a0.out.press.00001.pfb"), ("o", "c0015r4p1a0.out.press.00001.pfb")):
        dd = tmp_path / d_
        dd.mkdir()
        (dd / ic).write_bytes(b"I")
        for nm, src in (("c0016p0a0", "src0016p0.pfb"), ("c0016r1p0a0", "src0016r1p0.pfb")):
            deck(dd / f"{nm}.pfidb", {"Geom.domain.ICPressure.FileName": ic, "Solver.EvapTrans.FileName": src, "TimingInfo.StopTime": "0.001736"})
            (dd / f"{nm}.out.press.00001.pfb").write_bytes(b"P" + nm.encode())
            _launch_files(dd, nm)
            (dd / src).write_bytes(b"S" + nm.encode())
    g, o = str(tmp_path / "g"), str(tmp_path / "o")
    got = b.child_natives_equal(g, o, 16, offset=0, step_tables=False, ref_offsets={15: 8})
    assert got["pass_"] is True and got["decks"] == 2
    assert b.child_natives_equal(g, o, 16, offset=0, step_tables=False)["pass_"] is False                      # attempt 1's comparison
    assert b.child_natives_equal(g, o, 16, offset=0, step_tables=False, ref_offsets={15: 7})["pass_"] is False  # a wrong offset
    (tmp_path / "g" / "c0015r12p1a0.out.press.00001.pfb").write_bytes(b"X")                                      # the start differs
    assert b.child_natives_equal(g, o, 16, offset=0, step_tables=False, ref_offsets={15: 8})["pass_"] is False


def test_T4c_a_per_chunk_map_shifts_each_chunk_by_its_own_offset():
    b = _bb()
    m = b.name_map({15: 8, 16: 0})
    assert m("c0015r12p1a0.out.press.00001.pfb") == "c0015r4p1a0.out.press.00001.pfb" and m("c0016r1p0a0") == "c0016r1p0a0"
    assert m("c0014r7p1a0") == "c0014r7p1a0" and m("src0015r8p0.pfb") == "src0015p0.pfb"                      # other chunks unchanged
    with pytest.raises(ValueError):
        m("c0015r3p1a0")                                                                                         # below chunk 15's offset


# ==== T5: A0a's projected copy (§11-5, §12-3) ===============================================================================================
def _g3_archive(d_, depth=0, refine_log=None, caught=None, rung=0, queue=None, m40_refine=(0.0, 0.0)):
    d_.mkdir(parents=True)
    (d_ / "checkpoints").mkdir()
    for k_ in range(3):
        ck = dict(t=0.1 * k_, V=np.zeros(2), host=dict(press=np.zeros(2)), refine_meta=dict(queue=(queue or []) if k_ == 1 else [], cursor=k_,
                                                                                            next_id=k_, flag_run=0))
        np.savez(str(d_ / "checkpoints" / f"c{k_ + 1:04d}.npz"), ck=np.array(ck, dtype=object))
    names = ["march:n_acc", "other:contact_n_acc", "other:refine_n_acc", "other:refine_n_fail"]
    np.savez(str(d_ / "coupled.npz"), times=np.array([0.0, 0.1, 0.2]), m40_names=np.array(names, dtype=object),
             m40_other=np.array([[1.0, m40_refine[0], m40_refine[1]], [2.0, 0.0, 0.0]]), m40_booked=np.zeros((2, 1)),
             refine_log=json.dumps(refine_log or []), refine_depths=np.array([depth, 0]), host_work_log=json.dumps([dict(rung=rung)]),
             host_caught_aborts=json.dumps(caught or []))
    recs = [dict(k=0, attempt=0, it=0, depth=depth, parent=None, attempt_id=0, x=1.0)]
    with open(d_ / "iterates.jsonl", "w") as fh:
        fh.write(json.dumps(dict(event="header", schema="iterates-events-2", settings=dict(feedback=dict(on_limit="refine", max_refine=2),
                                                                                         host_abort_rung=True))) + "\n")   # W4b-3c (d)
        fh.write(json.dumps(dict(event="iterate", rec=recs[0])) + "\n")
        fh.write(json.dumps(dict(event="chunk_commit", k=0, t=0.0, dt=0.1, t_end=0.1, flagged=False, depth=depth, parent=None, attempt_id=0)) + "\n")
        fh.write(json.dumps(dict(event="iterate", rec=dict(recs[0], k=1, attempt_id=1))) + "\n")   # W4b-3c (d): every chunk committed
        fh.write(json.dumps(dict(event="chunk_commit", k=1, t=0.1, dt=0.1, t_end=0.2, flagged=False, depth=0, parent=None, attempt_id=1)) + "\n")
    return str(d_)


def test_T5_the_projection_verifies_zero_activity_then_drops_only_the_enumerated_fields(tmp_path):
    b = _bb()
    src = _g3_archive(tmp_path / "ok")
    got = b.project_a0a(src, str(tmp_path / "proj"))
    assert got["activity"]["pass_"] is True
    ck = np.load(str(tmp_path / "proj" / "checkpoints" / "c0002.npz"), allow_pickle=True)["ck"].item()
    assert "refine_meta" not in ck and set(ck) == {"t", "V", "host"}
    z_ = np.load(str(tmp_path / "proj" / "coupled.npz"), allow_pickle=True)
    assert not {"refine_log", "refine_depths", "host_work_log", "host_caught_aborts"} & set(z_.files)
    assert list(z_["m40_names"]) == ["march:n_acc", "other:contact_n_acc"] and z_["m40_other"].shape == (2, 1)
    lines = [json.loads(x) for x in open(tmp_path / "proj" / "iterates.jsonl")]
    assert "depth" not in lines[1]["rec"] and "attempt_id" not in lines[2] and lines[0]["settings"]["feedback"] == dict(on_limit="flag")
    for bad, kw in (("depth", dict(depth=1)), ("refine", dict(refine_log=[dict(t=0.1)])), ("abort", dict(caught=[dict(name="x")])),
                    ("rung", dict(rung=4)), ("queue", dict(queue=[[0.001, 1, 0]])), ("m40", dict(m40_refine=(3.0, 0.0)))):
        g_ = b.project_a0a(_g3_archive(tmp_path / bad, **kw), str(tmp_path / f"p_{bad}"))
        assert g_["activity"]["pass_"] is False, bad


# ==== T6: the scoring (§11-7, §12-7) ========================================================================================================
@pytest.mark.parametrize("name, inp, want", [
    ("P1", dict(A0a="pass", A0b="pass"), "hit"), ("P1", dict(A0a="fail", A0b=None), "miss"), ("P1", dict(A0a="pass", A0b=None), "unscored"),
    ("P2", dict(N50=[True, True, True]), "hit"), ("P2", dict(N50=[True, False, None]), "miss"), ("P2", dict(N50=[True, None, True]), "unscored"),
    ("P3", dict(A4="pass", A2="pass"), "hit"), ("P3", dict(A4="pass", A2="fail"), "miss"), ("P3", dict(A4="pass", A2=None), "unscored"),
    ("P4", dict(A3="fail"), "hit"), ("P4", dict(A3="pass"), "miss"), ("P4", dict(A3=None), "unscored"),
    ("P5", dict(A1="pass"), "hit"), ("P5", dict(A1="fail"), "miss"),
    ("P6a", dict(V8="proceeds"), "hit"), ("P6a", dict(V8="not run (screen)"), "miss"), ("P6a", dict(V8=None), "unscored"),
    ("P6b", dict(proceeds=True, out=["pass", "pass", "fail", "fail"]), "hit"),
    ("P6b", dict(proceeds=True, out=["pass", "chunk-sensitive", "not readable", "fail"]), "miss"),
    ("P6b", dict(proceeds=True, out=["pass", "pass", "not readable", "fail"]), "unscored"),
    ("P6b", dict(proceeds=False, out=None), "unscored"),
    ("P7", dict(A1=(2, 100, True), A2=(5, 80, True)), "hit"), ("P7", dict(A1=(20, 100, True), A2=(1, 50, False)), "miss"),
    ("P7", dict(A1=(2, 100, True), A2=(1, 50, False)), "unscored"),
])
def test_T6_the_frozen_scoring(name, inp, want):
    assert _bb().score(name, inp) == want


# ==== T7: the proceed rule with the reused references (§3, §11-10) ==========================================================================
def test_T7_V4_reads_reference_only_after_its_screens_pass():
    b = _bb()
    refs = {r_["ref"]: dict(complete=True, stands=True) for r_ in b.b3.AR_REFS}
    refs["rc_clay_wet"] = refs["rc_fo_clay_wet"] = dict(complete=False, stands=None)
    ok = dict(pass_=True, **{k_: dict(pass_=True) for k_ in ("S1", "S2", "S3", "S4", "S5")})
    bad = dict(ok, pass_=False, S1=dict(pass_=False))
    t1 = b.b3.sa_table(dict(pass_=True), dict(A1=ok, A2=ok, A3=ok, A4=ok), refs)
    assert t1["V4"]["outcome"] == "not run (reference)" and t1["V8"]["outcome"] == "proceeds"
    t2 = b.b3.sa_table(dict(pass_=True), dict(A1=ok, A2=ok, A3=bad, A4=ok), refs)
    assert t2["V4"]["outcome"] == "not run (screen)" and set(t2["V4"]["references_not_standing"]) == {"rc_clay_wet", "rc_fo_clay_wet"}


# ==== T8: the order and the records (§7, §11-9) =============================================================================================
def test_T8_the_stages_refuse_out_of_order_and_records_are_written_once(tmp_path, monkeypatch):
    b = _bb()
    out = str(tmp_path)
    with pytest.raises(SystemExit, match="B"):
        b.order_check(out, "A0a")
    monkeypatch.setattr(b, "require_B", lambda out_, st: dict(pass_=True))
    b._save(out, b._key("B"), dict(all_pass=True))
    b.order_check(out, "A0a")
    with pytest.raises(SystemExit, match="A0a"):
        b.order_check(out, "A0b")
    b._save(out, b._key("A0a"), dict(outcome="ran"))
    b.order_check(out, "A0b")
    with pytest.raises(FileExistsError):
        b._save(out, b._key("A0a"), dict(outcome="ran"))
    assert b.ORDER_A == ("A0a", "A0b", "A4", "A2", "A3", "A1") and set(b.B_RUNS) == {"v8_amp_L1", "v8_open_L2", "v8_amp_L2"}


# ==== T9: the reused references and the N gates' sources (archives; skip without them) ======================================================
def test_T9_the_reused_references_are_W4b3s_and_bound():
    b = _bb()
    _need(os.path.join(SRC3, "W4b3_AR_v8_open.json"))
    refs = b.reused_refs()
    assert set(refs) == {r_["ref"] for r_ in b.b3.AR_REFS}
    assert [k_ for k_, x in refs.items() if not x["complete"]] == ["rc_clay_wet", "rc_fo_clay_wet"]
    assert all(len(x["sha256"]) == 64 for x in refs.values())


def test_T10_the_N_gates_start_from_W4b3s_checkpoints_and_compare_with_W4b3_diags_B2():
    b = _bb()
    _need(os.path.join(SRCD, "B2_A2", "coupled.npz"), os.path.join(SRC3, "A2", "checkpoints", "c0045.npz"))
    assert b.N_FIRST == dict(A1=15, A2=44, A3=32) and b.N_OFFSET == 8
    for a_ in ("A1", "A2", "A3"):
        assert os.path.exists(b._ck(a_, b.N_FIRST[a_])) and os.path.exists(os.path.join(SRCD, f"B2_{a_}", "iterates.jsonl"))


# ==== T11: the run's readings for runs that are not FOw, on complete archives (§14-2; skip without them) ===================================
READ_KEYS = ("rungs", "native_failures", "M40", "accepted_steps", "M43", "chunks")


def test_T11a_the_run_readings_reproduce_W4b3s_A2_record():
    wd = os.path.join(SRC3, "A2")
    _need(os.path.join(wd, "coupled.npz"), os.path.join(SRC3, "W4b3_A2.json"))
    b = _bb()
    old = json.load(open(os.path.join(SRC3, "W4b3_A2.json")))
    rec = {}
    seen = b.run_readings(rec, wd, "rc_loam_dry", b.b3.g2r_kw("rc_loam_dry", "L1"), log=lambda m_: None)   # W4b-3's run is G2r's
    assert seen and set(READ_KEYS) <= set(rec) and rec["M40"]["present"] is True
    got = {f: b.dg._canon(b.b3._skeys(rec[f])) for f in READ_KEYS}
    m40, m40_old = got.pop("M40"), old["M40"]
    assert got == {f: old[f] for f in READ_KEYS if f != "M40"}
    # W4b-3's landed review (46de4f8) added the census to m40_of after A2's record: the recorded parts equal, only the census added
    assert {f: m40[f] for f in m40_old} == m40_old and set(m40) - set(m40_old) == {"census_why", "pass_", "uninstrumented"}
    assert m40["pass_"] is True
    assert rec["g3_activity"]["refinements"] == 0 and rec["g3_activity"]["caught_aborts"] == 0


def test_T11b_the_run_readings_complete_on_attempt_2s_A4():
    wd = os.path.expanduser("~/parflow-runs/w4b3b_a2/A4")
    _need(os.path.join(wd, "coupled.npz"))
    b = _bb()
    rec = {}
    seen = b.run_readings(rec, wd, "rc_fo_loam_dry", b.g3r_kw("rc_fo_loam_dry", "L1"), log=lambda m_: None)
    assert seen and set(READ_KEYS) <= set(rec) and rec["chunks"] == 189 and rec["M40"]["present"] is True
    assert set(rec["g3_activity"]) == {"refinements", "committed", "depth_positive", "max_depth", "flagged", "caught_aborts", "rung4"}
    json.dumps(b.b3._skeys(rec), default=b.dg._jsdefault)                    # the record serializes as _save writes it


# ==== T12: the record formats W4b-3's identity compares (§14-3) =============================================================================
def test_T12a_A0s_stream_header_has_G2s_caller_shape():
    b = _bb()
    free = set(b.u._STREAM_FREE)
    for name in ("A0a", "A0b"):
        h = b.log_header_of(name, "FOw", "L1")
        assert set(h) == {"prereg", "arm", "window", "contact_override", "change"} and h["arm"] == name and "G3" in h["change"]
        w3 = dict(prereg=b.b3.PREREG, arm=name, window="fo", contact_override=b.b3.G2R["contact_override"], change=b.b3.A0_CHANGE[name])
        assert {k_: x for k_, x in h.items() if k_ not in free} == {k_: x for k_, x in w3.items() if k_ not in free}   # W4b-3's rule
    assert b.log_header_of("A4", "rc_fo_loam_dry", "L1") == dict(prereg=b.PREREG, run="A4", case="rc_fo_loam_dry", level="L1")
    g2 = os.path.join(b.b3.G2_DIR, "iterates.jsonl")
    if os.path.exists(g2):                                                    # against G2's own header, as a0a_stream compares it
        c2 = json.loads(open(g2).readline()).get("caller") or {}
        assert {k_: x for k_, x in b.log_header_of("A0a", "FOw", "L1").items() if k_ not in free} == {k_: x for k_, x in c2.items() if k_ not in free}


def test_T12b_the_M2_record_logs_as_W4b3_writes_them():
    b = _bb()
    recs = [dict(k=0, logs=dict(equal=True)), dict(k=1, logs=dict(equal=False)), dict(k=2, stalled=True)]
    assert b.m2_logs(recs, 3) == dict(all_equal=False, not_equal=[1])
    assert b.m2_logs(recs[:1], 1) == dict(all_equal=True, not_equal=[]) and b.m2_logs(recs[:1], 2)["all_equal"] is False
    p_ = os.path.join(SRC3, "W4b3_M2_A0a.json")
    if os.path.exists(p_):
        assert set(json.load(open(p_))["logs"]) == set(b.m2_logs(recs, 3))
