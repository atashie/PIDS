"""W4b-3b (prereg docs/plans/2026-12-02-W4b-3b-refine-on-flag-prereg.md, amended §11 and §12): M50 in the coupler, written before the
code -- `on_limit` "refine" with `max_refine` under M47 (§1-1, §11-1, §11-2, §11-6, §12-1, §12-5, §12-6). On W4b-2g's pieced ponding
mock host (M47 'same', M49 refresh, two pieces), no ParFlow. A flag is forced on chosen attempts by inflating the iterate's residual, so
that a refined chunk can be compared with the same interval prescribed as sub-chunks."""
import json
import os

import numpy as np
import pytest

from test_w4b1d_stability import _chain                               # noqa: E402
from test_w4b2g_coupler import r_c, _make, DT                          # noqa: E402,F401
from test_w4b_extensions import _ladder                                # noqa: E402

FB = dict(host=True, on_limit="flag", max_iter=16)                     # W4b-2d's mock setting: no flag at 16
FBR = dict(FB, on_limit="refine", max_refine=2)
LINEAGE = ("depth", "parent", "attempt_id")
SCI = ("times", "V_seg", "seg_carry", "seg_delivered", "seg_capture", "exchange_rate", "fb_flag", "fb_resid", "fb_iters", "outlet_vol",
       "network_inflow", "pond_sump")                                     # W4b-3c (h): top_storage is not produced by this mock (it was skipped)


def _g3(r_c, fb, n_chunks=6, schedule=None, inject=None, start=None, **kw):
    c, net, cfg, host = _chain("pad", "loam", 0.25, 0.21, host=_make(r_c, m=2), feedback=fb, archive_iterates=True,
                               native_handoff="same", drain_pieces=2, drain_mode="refresh", **kw)
    c.dt_h = DT
    events, cks = [], {}
    c.iterate_sink = events.append
    if inject is not None:                                             # force a flag: the residual of a chosen attempt never converges
        real = c._fb_iterate

        def wrapped(dt, r, V, inflow, V_mid, Psi, fb_host, q_hat, cells_all, on_fail=None):
            x = real(dt, r, V, inflow, V_mid, Psi, fb_host, q_hat, cells_all, on_fail=on_fail)
            if inject(c.host.t, dt):
                x = dict(x)
                x["rvec"] = np.abs(np.asarray(x["rvec"], float)) * 1e6 + 1e3
            return x
        c._fb_iterate = wrapped
    res = c.run(t_end=n_chunks * DT, rain=lambda t: 0.0, schedule=schedule, start=start,
                on_chunk_start=lambda k, ck: cks.__setitem__(k, ck))
    return c, res, events, cks


def _window(a, b, min_dt):
    """Inject when the attempt ends inside (a, b] (the host's clock after its run) and is longer than min_dt."""
    return lambda t_host, dt: (a * DT + 1e-12 < t_host <= b * DT + 1e-12) and dt > min_dt * DT


def _sci_equal(x, y):
    """W4b-3c (h): a field absent on either side is unequal (it used to be skipped)."""
    return [f for f in SCI if not (hasattr(x, f) and hasattr(y, f)) or not np.array_equal(np.asarray(getattr(x, f)), np.asarray(getattr(y, f)))]


# ==== M50's split rule (§11-2, §12-6) =======================================================================================================
def test_M1_the_split_tiles_the_attempt_and_refuses_what_cannot_be_split():
    _ladder()
    from pids_network.sidecar.coupler import refine_split
    assert refine_split(0.003472, quantized=True, drain_pieces=2, dt_h_min=1e-4) == (0.001736, 0.001736)
    assert refine_split(0.003123, quantized=True, drain_pieces=2, dt_h_min=1e-4) == (0.001562, 0.001561)   # the first takes the extra unit
    assert refine_split(0.00015, quantized=True, drain_pieces=2, dt_h_min=1e-4) is None                     # a child below dt_h_min
    assert refine_split(3e-6, quantized=True, drain_pieces=2, dt_h_min=0.0) is None                         # below drain_pieces units
    a_, b_ = refine_split(DT, quantized=False, drain_pieces=2, dt_h_min=1e-4)
    assert a_ + b_ == DT and a_ == DT / 2.0


# ==== M1-M2: off and untriggered are bit for bit (§11-5, §12-3) ============================================================================
def test_M2_refine_without_a_flag_equals_flag_bit_for_bit(r_c):
    c0, a, ev0, ck0 = _g3(r_c, FB)
    c1, b, ev1, ck1 = _g3(r_c, FBR)
    assert _sci_equal(a, b) == [] and not any(a.fb_flag)
    strip = lambda recs: [{k_: v for k_, v in r.items() if k_ not in LINEAGE} for r in recs]   # noqa: E731
    assert json.dumps(strip(c0.fb_iterates), sort_keys=True, default=repr) == json.dumps(strip(c1.fb_iterates), sort_keys=True, default=repr)
    assert all(set(LINEAGE) <= set(r) for r in c1.fb_iterates) and not any(set(LINEAGE) & set(r) for r in c0.fb_iterates)
    assert not any(e["event"] == "attempt_discard" for e in ev1) and c1.refine_log == []
    assert all("refine_meta" not in ck for ck in ck0.values()) and all(ck["refine_meta"]["queue"] == [] for ck in ck1.values())


# ==== M3: a refined chunk equals its interval prescribed as two sub-chunks (§11-1, §11-3) ===================================================
def test_M3_a_refined_chunk_equals_the_prescribed_sub_chunks(r_c):
    c, a, ev, cks = _g3(r_c, FBR, inject=_window(2, 3, 0.75))                 # chunk [2 DT, 3 DT] flags at its full length only
    c2, b, ev2, ck2 = _g3(r_c, FB, schedule=[DT, DT, DT / 2, DT - DT / 2, DT, DT, DT])
    assert _sci_equal(a, b) == [] and len(a.times) == 8
    assert len(c.refine_log) == 1 and c.refine_log[0]["depth"] == 0 and c.refine_log[0]["L1"] + c.refine_log[0]["L2"] == DT
    disc = [e for e in ev if e["event"] == "attempt_discard"]
    assert len(disc) == 1 and disc[0]["reason"] == "refine" and disc[0]["k"] == 2
    com = [e for e in ev if e["event"] == "chunk_commit"]
    assert [e.get("depth") for e in com] == [0, 0, 1, 1, 0, 0] + [0] * (len(com) - 6)
    parent = [r for r in c.fb_iterates if r["k"] == 2 and r["attempt"] == 0]
    child = [r for r in c.fb_iterates if r["k"] == 2 and r["attempt"] == 1]
    assert len(parent) == 16 and child and all(r["depth"] == 1 and r["parent"] == parent[0]["attempt_id"] for r in child)


def test_M4_the_depth_limit_books_the_quarters_flagged(r_c):
    c, a, ev, cks = _g3(r_c, FBR, inject=_window(2, 3, 0.0))                  # every attempt in the window flags
    com = [e for e in ev if e["event"] == "chunk_commit"]
    w = [e for e in com if 2 * DT - 1e-12 <= e["t"] < 3 * DT - 1e-12]
    assert [e["depth"] for e in w] == [2, 2, 2, 2] and all(e["flagged"] for e in w)
    assert abs(sum(e["dt"] for e in w) - DT) <= 1e-15 and len(c.refine_log) == 3
    assert abs(a.times[-1] - 6 * DT) <= 1e-12


# ==== M5: checkpoints, the schedule cursor, the refusals (§11-2, §12-1) ======================================================================
def test_M5_the_checkpoints_hold_the_queue_with_the_interval_about_to_run(r_c):
    c, a, ev, cks = _g3(r_c, FBR, inject=_window(2, 3, 0.75))
    assert cks[2]["refine_meta"]["queue"] == []                               # the parent's start
    q3 = cks[3]["refine_meta"]["queue"]
    assert len(q3) == 1 and q3[0][1] == 1 and abs(q3[0][0] - (DT - DT / 2)) <= 1e-18   # the second child, about to run
    assert cks[4]["refine_meta"]["queue"] == [] and {"cursor", "next_id", "flag_run"} <= set(cks[4]["refine_meta"])


def test_M6_a_schedule_cursor_moves_per_parent(r_c):
    c, a, ev, cks = _g3(r_c, FBR, schedule=[DT] * 6, inject=_window(2, 3, 0.75))
    assert len(a.times) == 8 and abs(a.times[-1] - 6 * DT) <= 1e-12 and cks[5]["refine_meta"]["cursor"] == 4


def test_M7_the_refusals(r_c):
    c, a, ev, cks = _g3(r_c, FBR, inject=_window(2, 3, 0.75))
    with pytest.raises(ValueError, match="continuation"):
        _g3(r_c, FBR, start=cks[3])                                           # a G3 checkpoint: continuation refused (§12-1)
    with pytest.raises(ValueError, match="chunk_controls"):
        cc, net, cfg, host = _chain("pad", "loam", 0.25, 0.21, host=_make(r_c, m=2), feedback=FBR, native_handoff="same", drain_pieces=2,
                                    drain_mode="refresh")
        cc.dt_h = DT
        cc.run(t_end=2 * DT, rain=lambda t: 0.0, schedule=[DT, DT], chunk_controls=[dict(radial_frac=1 / 128, host_cap=1e-4, substeps=40)] * 2)


# ==== M8: M40's refine columns only under refine (§11-1, §12-3) =============================================================================
def test_M8_the_discarded_marches_go_to_the_refine_columns(r_c):
    c0, a, ev0, ck0 = _g3(r_c, FB, substep_record=True)
    c1, b, ev1, ck1 = _g3(r_c, FBR, substep_record=True, inject=_window(2, 3, 0.75))
    n0, n1 = list(c0.m40_arrays()["m40_names"]), list(c1.m40_arrays()["m40_names"])
    assert not any("refine" in x for x in n0) and n1[-2:] == ["other:refine_n_acc", "other:refine_n_fail"]
    o = c1.m40_arrays()["m40_other"]
    assert o[2, -2] > 0 and o[:, -2].sum() == o[2, -2]                        # the parent's marches, booked on the first child's row


# ==== M9: the stream reader (§11-6, §12-5) ==================================================================================================
def _write_stream(path, events):
    w = _ladder()
    with open(path, "w") as fh:
        fh.write(json.dumps(dict(event="header", schema=w.ITERATES_JSONL_SCHEMA)) + "\n")
        for e in events:
            fh.write(json.dumps(e, default=float) + "\n")
    return w


def test_M9_the_reader_keeps_committed_and_discarded_attempts_apart(r_c, tmp_path):
    c, a, ev, cks = _g3(r_c, FBR, inject=_window(2, 3, 0.0))
    w = _write_stream(tmp_path / "s.jsonl", ev)
    st = w.read_iterates_jsonl(str(tmp_path / "s.jsonl"))
    keys = lambda rr: {(r["k"], r["attempt"]) for r in rr}                   # noqa: E731
    assert keys(st["discarded"]) and not (keys(st["discarded"]) & keys(st["records"]))
    assert all(r["disposition"] == "committed" for r in st["records"]) and all(r["disposition"] == "discarded" for r in st["discarded"])
    cut = [e for e in ev]
    i = max(j for j, e in enumerate(cut) if e["event"] == "chunk_commit" and e["depth"] == 2)
    w = _write_stream(tmp_path / "t.jsonl", cut[:i])                         # the last quarter interrupted before its commit
    st2 = w.read_iterates_jsonl(str(tmp_path / "t.jsonl"))
    assert st2["partial"] and all(r.get("disposition") == "partial" for r in st2["partial"])
