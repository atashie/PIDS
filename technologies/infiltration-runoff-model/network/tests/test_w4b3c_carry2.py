"""W4b-3c (prereg docs/plans/2026-12-07-W4b-3c-late-flags-prereg.md §6, §11-4, §11-8, §12-4): W4b-3b's carry-forward fixes in the
drivers, written before the code (W4b-3b record §11). (a) the native launches and failed decks by attempt disposition; (c) the rung
reader for five rungs, piece by piece; (d) the A0 projection validates every value it exempts, and the stream header records the abort
rung; (e) the per-launch evidence contract and exact lineage in the N50 comparators. Synthetic archives, no ParFlow."""
import json
import os
import shutil

import numpy as np
import pytest

from test_w4b_extensions import _ladder                                    # noqa: E402


def _bb():
    _ladder()
    import w4b3b
    return w4b3b


def _deck(path, kv):
    path.write_text(f"{len(kv)}\n" + "".join(f"{len(k_)}\n{k_}\n{len(v_)}\n{v_}\n" for k_, v_ in kv.items()))


TABLE = ("Sequence #       Time         \\Delta t         Dumpfile #   Recompute?\n"
         "----------   ------------   ------------ -     ----------   ----------\n")


def _launch(d, name, completed=True, table=True, press=True, dump_row=True, last_kinsol=None):
    """One native launch's files: deck, .out.txt, .out.log (a step table, the last row with a dump marker), KINSOL log, press."""
    d.mkdir(parents=True, exist_ok=True)
    _deck(d / f"{name}.pfidb", {"Solver.Nonlinear.ResidualTol": "1e-09", "TimingInfo.StopTime": "0.001"})
    (d / f"{name}.out.txt").write_text("Node 0: x\n" + ("Problem solved\n" if completed else ""))
    rows = "  000000     0.000000e+00   0.000000e+00 i       000000          n\n  000001     5.000000e-04   5.000000e-04 p                       y\n"
    rows += ("  000002     1.000000e-03   5.000000e-04 p       000001          y\n" if dump_row else "")
    (d / f"{name}.out.log").write_text("head\n" + (TABLE + rows if table else "") + "\nEND Log Info\n")
    lk = last_kinsol if last_kinsol is not None else (1 if completed else 3)
    (d / f"{name}.out.kinsol.log").write_text(f"KINSol return value 1\nKINSol return value {lk}\n")
    if press:
        (d / f"{name}.out.press.00001.pfb").write_bytes(b"P")          # the same endpoint on both sides
    elif (d / f"{name}.out.press.00001.pfb").exists():
        os.remove(d / f"{name}.out.press.00001.pfb")                    # a launch without an endpoint


# ==== (c) the rung reader for five rungs, piece by piece ====================================================================================
def _rung_archive(d, tol_p0, tol_p1, att_rung=4):
    _ladder()
    from pids_network.sidecar import parflow_host as ph
    d.mkdir(parents=True, exist_ok=True)
    for nm, tl in (("c0004p0a4", tol_p0), ("c0004p1a0", tol_p1)):
        _deck(d / f"{nm}.pfidb", {"Solver.Nonlinear.ResidualTol": repr(tl)})
    pr = [dict(name="c0004p0a4", chunk=4, piece=0, attempt=4, tol_used=tol_p0), dict(name="c0004p1a0", chunk=4, piece=1, attempt=0, tol_used=tol_p1)]
    rows = [dict(name="c0004p1a0", chunk=4, attempt=att_rung, tol_used=tol_p1)]
    np.savez(d / "coupled.npz", rows=np.array(json.dumps(rows)), piece_rows=np.array(json.dumps(pr)),
             attempts=np.array(json.dumps([[4, att_rung, ph.rung_name(att_rung)]])))
    return ph


def test_c1_a_rung_4_piece_then_a_rung_0_piece_reads_correctly(tmp_path):
    _ladder()
    import w4b3 as b3
    import w4b2v as v
    f = 0.001
    ph = _rung_archive(tmp_path / "ok", 0, 0)
    tol = ph.HostConfig.tol
    shutil.rmtree(tmp_path / "ok")
    _rung_archive(tmp_path / "ok", 100.0 * tol * f, tol * f)
    got = b3.rungs_by_piece(str(tmp_path / "ok"), f, abort_rung=True)
    assert got["pass_"] is True and [p_["rung"] for p_ in got["pieces"]] == [4, 0] and got["chunks"][0]["rung"] == 4
    with pytest.raises(IndexError):
        v.rungs(str(tmp_path / "ok"), f)                                     # the old reader (documented: four rungs only)
    assert b3.rungs_by_piece(str(tmp_path / "ok"), f, abort_rung=False)["pass_"] is False      # rung 4 without the option
    _rung_archive(tmp_path / "bad", 100.0 * tol * f, tol * f * 10)
    assert b3.rungs_by_piece(str(tmp_path / "bad"), f, abort_rung=True)["pass_"] is False      # piece 1's deck at the wrong tolerance
    _rung_archive(tmp_path / "att", 100.0 * tol * f, tol * f, att_rung=0)
    assert b3.rungs_by_piece(str(tmp_path / "att"), f, abort_rung=True)["pass_"] is False      # the chunk's rung is not the pieces' maximum


# ==== (a) the native launches and failed decks by attempt disposition =======================================================================
def _stream(path, events):
    _ladder()
    import w4b_ladder as w
    with open(path, "w") as fh:
        fh.write(json.dumps(dict(event="header", schema=w.ITERATES_JSONL_SCHEMA)) + "\n")
        for e_ in events:
            fh.write(json.dumps(e_) + "\n")


def _rec(k, attempt, it, aid, run_name, depth=0, parent=None):
    return dict(event="iterate", rec=dict(k=k, attempt=attempt, it=it, attempt_id=aid, depth=depth, parent=parent, host=dict(run_name=run_name)))


def test_a1_launches_and_failed_decks_are_split_by_disposition(tmp_path):
    b = _bb()
    wd = tmp_path / "run"
    wd.mkdir()
    ev = [_rec(5, 0, 0, 10, "c0005p1a0"), _rec(5, 0, 1, 10, "c0005r1p1a0"), dict(event="attempt_discard", k=5, attempt=0, attempt_id=10),
          _rec(5, 1, 0, 11, "c0005r2p1a0", 1, 10), dict(event="accept", k=5, attempt=1, it=0), dict(event="chunk_commit", k=5),
          dict(event="end", status="ok")]
    _stream(wd / "iterates.jsonl", ev)
    wl = [dict(name=n_, outcome="completed") for n_ in ("c0005p0a0", "c0005p1a0", "c0005r1p0a0", "c0005r1p1a0", "c0005r2p0a0", "c0005r2p1a0")]
    np.savez(wd / "coupled.npz", host_work_log=np.array(json.dumps(wl)))
    got = b.native_by_disposition(str(wd), failures={"c0005r1p0a0": 2, "c0005r2p1a0": 1})
    assert got["pass_"] is True and got["launches"] == dict(discarded=4, committed=2) and got["failed_decks"] == dict(discarded=1, committed=1)
    wl.append(dict(name="c0005r7p0a0", outcome="completed"))                 # a launch no evaluation owns
    np.savez(wd / "coupled.npz", host_work_log=np.array(json.dumps(wl)))
    bad = b.native_by_disposition(str(wd), failures={})
    assert bad["pass_"] is False and bad["unowned"] == ["c0005r7p0a0"]


# ==== (e) the per-launch evidence and exact lineage ==========================================================================================
def test_e1_the_launch_evidence_contract(tmp_path):
    b = _bb()
    g, o = tmp_path / "g", tmp_path / "o"
    _launch(g, "c0015r8p0a0")
    _launch(o, "c0015p0a0")
    eq = lambda outcome=None: b.launch_equal(b.launch_evidence(str(g), "c0015r8p0a0"), b.launch_evidence(str(o), "c0015p0a0"),   # noqa: E731
                                             outcome=outcome)
    assert eq() == [] and eq("completed") == []
    os.remove(g / "c0015r8p0a0.out.press.00001.pfb")
    os.remove(o / "c0015p0a0.out.press.00001.pfb")
    assert eq("completed") != []                                             # W4b-3c §14-1: a completed launch's endpoint missing on both sides
    _launch(g, "c0015r8p0a0", table=False)
    _launch(o, "c0015p0a0", table=False)
    assert eq() != []                                                        # a completed launch without its step table on both sides
    _launch(g, "c0015r8p0a0", completed=False, press=False)
    _launch(o, "c0015p0a0", completed=False, press=False)
    assert eq() == []                                                        # a failed launch, evidenced alike
    _launch(g, "c0015r8p0a0", completed=True)
    assert eq() != []                                                        # the replay completes what the archive failed
    _launch(g, "c0015r8p0a0", dump_row=False)
    _launch(o, "c0015p0a0")
    assert eq() != []                                                        # the dump marker differs (an early dump against an endpoint)


def test_e2_a_child_must_name_its_parent_and_a_parent_its_own_lineage():
    b = _bb()
    base = dict(k=0, attempt=0, it=0, resid_max=1.5, limiting="far:1:0", host=dict(run_name="c0015p1a0", rejected=0, rung=0),
                contact=["head"], wl=dict(slices=[None]), m47=dict(cap_resid_m3=0.0), contact_dry=["seepage"], full_seg=[False],
                wet_frac=[0.5], u_sum=[0.1])
    g3 = dict(base, attempt=1, depth=1, parent=7, attempt_id=8, disposition="committed", host=dict(run_name="c0015r8p1a0", rejected=0, rung=0))
    assert b.child_records_equal([g3], [base], offset=8, k_map=0, parent_id=7, expect_id=8)["pass_"] is True
    assert b.child_records_equal([dict(g3, parent=999)], [base], offset=8, k_map=0, parent_id=7, expect_id=8)["pass_"] is False
    req = dict(resid_max=1.5, limiting="far:1:0", contact=["head"], contact_dry=["seepage"], full_seg=[False], wet_frac=[0.5], u_sum=[0.1],
               wl=dict(slices=[None]), m47=dict(cap_resid_m3=0.0), host=dict(run_name="c0015p1a0", rejected=0))
    old = [dict(req, k=15, attempt=0, it=i, retained=(i == 1)) for i in range(2)]
    par = [dict(req, k=0, attempt=0, it=i, retained=False, depth=0, parent=None, attempt_id=7, disposition="discarded") for i in range(2)]
    assert b.parent_records_equal(par, old, 15)["pass_"] is True
    assert b.parent_records_equal([par[0], dict(par[1], depth=1)], old, 15)["pass_"] is False        # off depth 0
    assert b.parent_records_equal([par[0], dict(par[1], attempt_id=9)], old, 15)["pass_"] is False   # two attempt ids
    assert b.parent_records_equal([par[0], dict(par[1], parent=3)], old, 15)["pass_"] is False       # a parent with a parent


# ==== (d) the A0 projection validates what it exempts =======================================================================================
def _a0_archive(d, n=2, fb=None, abort_in_header=True, mutate=None):
    _ladder()
    import w4b_ladder as w
    (d / "checkpoints").mkdir(parents=True)
    arr = dict(refine_log=np.array("[]"), refine_depths=np.zeros(n, int), host_work_log=np.array("[]"), host_caught_aborts=np.array("[]"),
               times=np.linspace(0.0, 0.1 * n, n + 1))
    cks = {j: dict(t=0.1 * j, refine_meta=dict(queue=[], cursor=j, next_id=j, flag_run=0, next=dict(depth=0, parent=None, attempt_id=j)))
           for j in range(n + 1)}
    st = dict(feedback=dict(fb or dict(on_limit="refine", max_refine=2, max_iter=8)), **(dict(host_abort_rung=True) if abort_in_header else {}))
    ev = [dict(event="header", schema=w.ITERATES_JSONL_SCHEMA, settings=st)]
    for k in range(n):
        ev += [dict(event="iterate", rec=dict(k=k, attempt=0, it=0, depth=0, parent=None, attempt_id=k)),
               dict(event="accept", k=k, attempt=0, it=0), dict(event="chunk_commit", k=k, depth=0, parent=None, attempt_id=k)]
    ev.append(dict(event="end", status="ok"))
    if mutate is not None:
        mutate(arr, cks, ev)
    np.savez(d / "coupled.npz", **arr)
    for j, ck in cks.items():
        np.savez(d / "checkpoints" / f"c{j + 1:04d}.npz", ck=np.array(ck, dtype=object))
    with open(d / "iterates.jsonl", "w") as fh:
        for e_ in ev:
            fh.write(json.dumps(e_) + "\n")


def _setk(path, val):
    def f(arr, cks, ev):
        cks[1]["refine_meta"][path] = val
    return f


@pytest.mark.parametrize("why, kw, ok", [
    ("valid", dict(), True),
    ("flag in the header", dict(fb=dict(on_limit="flag", max_iter=8)), False),
    ("max_refine 999", dict(fb=dict(on_limit="refine", max_refine=999, max_iter=8)), False),
    ("cursor 999", dict(mutate=_setk("cursor", 999)), False),
    ("next_id 999", dict(mutate=_setk("next_id", 999)), False),
    ("flag_run 9", dict(mutate=_setk("flag_run", 9)), False),
    ("missing refine_depths", dict(mutate=lambda arr, cks, ev: arr.pop("refine_depths")), False),
    ("an attempt id off its chunk", dict(mutate=lambda arr, cks, ev: ev[1]["rec"].update(attempt_id=5)), False),
    ("no abort rung anywhere", dict(abort_in_header=False), False),
])
def test_d1_the_projection_refuses_what_it_cannot_exempt(tmp_path, why, kw, ok):
    b = _bb()
    _a0_archive(tmp_path / "src", **kw)
    got = b.project_a0a(str(tmp_path / "src"), str(tmp_path / "dst"))
    assert got["activity"]["pass_"] is ok, (why, got["activity"])


def test_d2_the_call_record_can_stand_for_an_older_header_and_the_copy_drops_the_header_option(tmp_path):
    b = _bb()
    _a0_archive(tmp_path / "src", abort_in_header=False)
    got = b.project_a0a(str(tmp_path / "src"), str(tmp_path / "dst"), call=dict(host_abort_rung=True))
    assert got["activity"]["pass_"] is True
    _a0_archive(tmp_path / "src2")
    b.project_a0a(str(tmp_path / "src2"), str(tmp_path / "dst2"))
    h = json.loads(open(tmp_path / "dst2" / "iterates.jsonl").readline())
    assert "host_abort_rung" not in h["settings"] and h["settings"]["feedback"]["on_limit"] == "flag"


def test_d3_the_ladder_header_records_the_abort_rung_only_when_on():
    w = _ladder()
    import inspect
    src = inspect.getsource(w.run_coupled)
    assert "host_abort_rung=True" in src.split("IterateLog(")[1].split("caller=")[0]   # the header's settings carry the option when on



def test_e3_the_contract_follows_the_work_log_outcome(tmp_path):
    """W4b-3c §14-1: 'Problem solved' is printed by failed ladder launches too; the required and forbidden files follow the archived
    work-log outcome."""
    b = _bb()
    g, o = tmp_path / "g", tmp_path / "o"
    for d_, nm in ((g, "c0018r8p0a0"), (o, "c0018p0a0")):                   # a failed launch that still says 'Problem solved', no endpoint
        _launch(d_, nm, completed=True, press=False, dump_row=False, last_kinsol=3)   # W4b-3d (l): its table short of the stop, KINSOL failing
    eq = lambda outcome=None: b.launch_equal(b.launch_evidence(str(g), "c0018r8p0a0"), b.launch_evidence(str(o), "c0018p0a0"),   # noqa: E731
                                             outcome=outcome)
    assert eq("failed") == [] and eq(None) == []                             # failed: no endpoint required; no outcome: no 'solved' rule
    assert eq("completed") != []                                             # completed: the endpoint is required
    for d_, nm in ((g, "c0018r8p0a0"), (o, "c0018p0a0")):
        _launch(d_, nm, completed=True, press=True)
    assert eq("failed") != [] and eq("caught_abort") != []                   # failed / aborted: an endpoint must not be there
    assert eq("completed") == [] and eq("early_dump") != []                  # W4b-3d (l): no dump before the stop, so not an early dump
    _launch(g, "c0018r8p0a0", table=False)
    _launch(o, "c0018p0a0", table=False)
    assert eq(None) != []                                                    # an endpoint without its step table, outcome or not
    with pytest.raises(ValueError):
        eq("unknown")
