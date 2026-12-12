"""W4b-3d, Codex's landed review (validation/sanity/W4b-3d_landed_critical_review__2026-12-12.md): the gate and reader corrections, written
before the code. R1 (finding 1): an evaluation's host evidence must cover its row and its two piece rows, each owned by its launches.
R2 (finding 2): G-A reconciles the capture residual with the vectors and validates the construction-sized fields the readers consume.
R3 (finding 3): a committed flagged chunk before the end is recovered; a child's id is required against its commit event; the driver's
fallback records are sealed. R4 (finding 4): the descriptive E ratios apart from the label's precedence; the per-evaluation books and
the supplement for every featured attempt. R5 (finding 5): the populations checked before any feature; features for the registered ids
only. The addendum's check against the sealed stage A record. Synthetic data, no ParFlow; R5b reads the archive's structure."""
import ast
import json
import os

import numpy as np
import pytest

from test_w4b_extensions import _ladder                                    # noqa: E402
from test_w4b3d import _m, _host_dir, _full_rec, _rec, _need, SRC          # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


def _strip_rejected(d):
    z_ = dict(np.load(os.path.join(d, "coupled.npz"), allow_pickle=True))
    z_ = {k_: v for k_, v in z_.items() if k_ not in ("rejected_rows", "rejected_piece_rows")}
    np.savez(os.path.join(d, "coupled.npz"), **z_)


# ==== R1: the host evidence covers the evaluation's row and pieces (finding 1) ================================================================
def test_R1_missing_inventories_fail_the_identity(tmp_path):
    m = _m()
    rec0 = dict(host=dict(run_name="c0096p1a0"))
    a = _host_dir(tmp_path / "b0", booked=["c0096r7"], rejected=[f"c0096r{i}" if i else "c0096" for i in range(7)])
    b = _host_dir(tmp_path / "br", booked=["c0096r4"], rejected=[f"c0096r{i}" if i else "c0096" for i in range(4)])
    assert m.host_evidence_equal(a, rec0, b, rec0)["pass_"] is True
    _strip_rejected(a)
    _strip_rejected(b)                                                      # both sides lose the first evaluation's rows
    assert m.host_evidence_equal(a, rec0, b, rec0)["pass_"] is False


def test_R1b_a_row_must_be_owned_by_the_evaluations_launches(tmp_path):
    m = _m()
    rec = dict(host=dict(run_name="c0096r7p1a0"))
    a = _host_dir(tmp_path / "a", booked=["c0096r7"], rejected=[])
    b = _host_dir(tmp_path / "b", booked=["c0096r7"], rejected=[])
    for d in (a, b):                                                        # a deck and its work-log entry lost on both sides
        z_ = dict(np.load(os.path.join(d, "coupled.npz"), allow_pickle=True))
        z_["host_work_log"] = np.array(json.dumps([x for x in json.loads(str(z_["host_work_log"])) if x["name"] != "c0096r7p0a0"]))
        np.savez(os.path.join(d, "coupled.npz"), **z_)
        os.remove(os.path.join(d, "c0096r7p0a0.pfidb"))
    assert m.host_evidence_equal(a, rec, b, rec)["pass_"] is False         # piece 0's row has no launch


# ==== R2: G-A reconciles the residual and validates the fields (finding 2) ====================================================================
SUMP = [(0, 5), (0, 6), (1, 5)]


def test_R2_the_capture_residual_must_match_the_vectors():
    m = _m()
    good = _rec(0, [0.01] * 20 + [0.0105], [0.01] * 21)
    good.update({k_: v for k_, v in _full_rec(0).items() if k_ not in ("m47",)})
    assert m.ga_extra(dict(id=1, evals=[good]), SUMP, n_seg=21)["pass_"] is True
    same = dict(good, m47=dict(good["m47"], target_m3=list(good["m47"]["delivered_m3"])))   # vectors converged, the scalar not
    assert m.ga_extra(dict(id=1, evals=[same]), SUMP, n_seg=21)["pass_"] is False
    conv = dict(good, m47=dict(good["m47"], converged_capture=True))
    assert m.ga_extra(dict(id=1, evals=[conv]), SUMP, n_seg=21)["pass_"] is False
    scl = dict(good, m47=dict(good["m47"], cap_resid_scaled=1.0))
    assert m.ga_extra(dict(id=1, evals=[scl]), SUMP, n_seg=21)["pass_"] is False


@pytest.mark.parametrize("field", ["full_seg", "wet_frac", "u_sum", "contact", "contact_dry", "wl.books.V_end", "wl.branch", "wl.slices"])
def test_R2b_a_supplied_field_of_the_wrong_size_fails_and_an_absent_one_does_not(field):
    m = _m()
    good = _full_rec(0)
    assert m.ga_extra(dict(id=1, evals=[good]), SUMP, n_seg=21)["pass_"] is True
    bad, gone = json.loads(json.dumps(good)), json.loads(json.dumps(good))
    path = field.split(".")
    tb, tg = bad, gone
    for p_ in path[:-1]:
        tb, tg = tb[p_], tg[p_]
    tb[path[-1]] = tb[path[-1]][:1]
    tg.pop(path[-1])
    assert m.ga_extra(dict(id=1, evals=[bad]), SUMP, n_seg=21)["pass_"] is False
    assert m.ga_extra(dict(id=1, evals=[gone]), SUMP, n_seg=21)["pass_"] is True


# ==== R3: recovery, child ids, sealed fallbacks (finding 3) ===================================================================================
def test_R3a_a_flagged_commit_before_the_end_is_recovered(tmp_path):
    _ladder()
    import w4b3c as c3
    import w4b_ladder as w
    wd = tmp_path / "run"
    wd.mkdir()
    ev = [dict(event="header", schema=w.ITERATES_JSONL_SCHEMA)]
    for k, fl in ((0, False), (1, True)):
        ev += [dict(event="iterate", rec=dict(k=k, attempt=0, it=0, resid_max=0.5, m47=dict(cap_resid_m3=0.0))),
               dict(event="accept", k=k, attempt=0, it=0, t=0.1, dt=0.001, flagged=fl),
               dict(event="chunk_commit", k=k, t=0.1 + 0.001 * k, dt=0.001, t_end=0.101 + 0.001 * k, flagged=fl)]
    (wd / "iterates.jsonl").write_text("".join(json.dumps(e_) + "\n" for e_ in ev))     # killed before the tile's end at 0.104
    got = c3.stream_outcome(str(wd), t_end=0.104)
    assert got["commits"] == 2 and got["flagged_commits"] == 1 and got["status"] == "flagged (before the end)"


def test_R3b_a_childs_id_is_required_and_the_production_call_passes_it():
    _ladder()
    import w4b3b as bb
    base = dict(k=0, attempt=0, it=0, resid_max=1.5, limiting="far:1:0", host=dict(run_name="c0015p1a0", rejected=0, rung=0))
    g3 = dict(base, attempt=1, depth=1, parent=7, attempt_id=8, disposition="committed", host=dict(run_name="c0015r8p1a0", rejected=0, rung=0))
    with pytest.raises(TypeError):
        bb.child_records_equal([g3], [base], offset=8, k_map=0, parent_id=7)
    tree = ast.parse(open(os.path.join(HERE, "..", "..", "parflow", "cases", "w4b3b.py")).read())
    calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and getattr(n.func, "id", None) == "child_records_equal"]
    assert calls and all(any(k_.arg == "expect_id" for k_ in c_.keywords) for c_ in calls)


def test_R3c_the_drivers_fallback_records_are_sealed(tmp_path, monkeypatch):
    m = _m()
    out = str(tmp_path / "out")
    os.makedirs(out)
    monkeypatch.setattr(m, "_used_s", lambda o: m.ALLOW_S)
    assert m._launch_child(out, "BR_A3_102", None, log=lambda *_: None) is None
    assert m._load(out, m._key("BR_A3_102"))["outcome"] == "not attempted (allowance)" and m.verify_run(out, "BR_A3_102")["pass_"] is True
    monkeypatch.setattr(m, "_used_s", lambda o: 0.0)
    monkeypatch.setattr(m.d, "power_gate", lambda dev, log=None: dict(source="AC"))
    monkeypatch.setattr(m.d, "launch", lambda cmd, dl, **k: dict(rc=-15, killed=True, wall_s=5.0))
    os.makedirs(os.path.join(out, "BM_A3_102"))
    open(os.path.join(out, "BM_A3_102", "partial.txt"), "w").write("x")     # whatever partial inventory exists
    m._launch_child(out, "BM_A3_102", None, log=lambda *_: None)
    assert m._load(out, m._key("BM_A3_102"))["outcome"] == "censored (deadline)" and m.verify_run(out, "BM_A3_102")["pass_"] is True
    monkeypatch.setattr(m.d, "launch", lambda cmd, dl, **k: dict(rc=1, killed=False, wall_s=5.0))
    with pytest.raises(SystemExit):
        m._launch_child(out, "B0_A3_108", None, log=lambda *_: None)
    assert m.verify_run(out, "B0_A3_108")["pass_"] is True


# ==== R4: the descriptive ratios apart from the label; the persisted books and supplement (finding 4) ========================================
def test_R4_a_converged_attempt_keeps_its_label_and_reports_its_ratios():
    m = _m()
    seq = []
    for i in range(6):
        T = [0.01, 0.01, 0.0]
        A = [0.01, 0.01 + 1e-5 * 0.1 ** i, 0.0]
        seq.append((A, T))
    g = m.gap_reading(dict(id=1, evals=[_rec(i, A, T) for i, (A, T) in enumerate(seq)]))
    assert g["label"] == "capture-converged" and g["E_ratios"] == pytest.approx([0.1, 0.1, 0.1])


def test_R4b_every_featured_attempt_persists_its_books_and_supplement():
    m = _m()
    evs = [_full_rec(0), _full_rec(1)]
    for e_ in evs:
        e_["m47"] = dict(e_["m47"], delivered_m3=[0.01] * 20 + [0.0102], cap_resid_m3=float(abs(0.0102 - 0.01)))
    cons = (list(range(21)), {s: ([(0, 5)] if s == 20 else []) for s in range(21)}, [1.0] * 21, 1.0)
    a_ = dict(id=7, depth=0, t=0.1, dt=0.001, terminal="commit", flagged=False, evals=evs)
    out = m.read_attempt(a_, ["a", "far:1:0", "c"], cons, True)
    assert len(out["books"]) == 2 and set(out["books"][0]) >= {"A", "R", "T", "c", "P", "E", "r", "head_raw"}
    assert out["supplement"]["vmax"] == [1.0] * 21 and len(out["supplement"]["evals"]) == 2


# ==== R5: the populations before the features; the registered ids only (finding 5) ===========================================================
def test_R5_a_population_mismatch_reads_no_feature(monkeypatch):
    m = _m()
    _need(*(os.path.join(SRC, a_, "iterates.jsonl") for a_ in ("A2", "A3")))
    real = m.populations
    monkeypatch.setattr(m, "populations", lambda src=SRC: dict(real(src), F=[1, 2, 3]))
    n = []
    monkeypatch.setattr(m, "read_attempt", lambda *a, **k: n.append(1) or {})
    R = m.read_archive(SRC)
    assert n == [] and R["populations"]["pass_"] is False and set(R["predictions"].values()) == {"unscored"}


def test_R5b_features_for_the_registered_ids_only():
    m = _m()
    _need(*(os.path.join(SRC, a_, "iterates.jsonl") for a_ in ("A2", "A3")))
    R = m.read_archive(SRC)
    assert sorted(int(i) for i in R["arms"]["A3"]["attempts"]) == sorted(m.F_IDS + m.C1_IDS)
    assert len(R["arms"]["A2"]["attempts"]) == m.C2_N[1] and R["populations"]["pass_"] is True


# ==== the addendum's check against the sealed record ==========================================================================================
def test_R6_the_addendum_check_requires_the_same_labels_and_predictions():
    m = _m()
    A = dict(quarters=[dict(id=104, gap="uniform observed decrease", cap="mixed")], predictions=dict(P1="hit", P2="hit"),
             populations=dict(pass_=True))
    assert m.addendum_check(A, json.loads(json.dumps(A)))["pass_"] is True
    B = json.loads(json.dumps(A))
    B["quarters"][0]["cap"] = "cap-active"
    assert m.addendum_check(A, B)["pass_"] is False
    C = json.loads(json.dumps(A))
    C["predictions"]["P2"] = "unscored"
    assert m.addendum_check(A, C)["pass_"] is False
