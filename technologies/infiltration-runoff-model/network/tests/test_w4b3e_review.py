"""W4b-3e, Codex's landed review (validation/sanity/W4b-3e_landed_critical_review__2026-12-13.md): the corrections, written before the
code. V1 (finding 2): a valid demonstrated numerical failure counts as a failing screen in the proceed table. V2 (finding 3): the manifest
checks the inventory's membership and the mandatory comparators apart from discovery; the route tests are in the source closure. V3
(finding 4): the launch records and the staged gate inputs sealed; B's record sealed and its gate records verified on use. V4 (finding
5): an untracked input refuses the reading. V5 (finding 6): every raw commit validated; the stop reason parsed; a model failure needs its
evidence. V6 (finding 7): the replay comparator refuses an empty or schema-short pair. V7 (finding 9): the route stops on invalid evidence,
reads an unflagged endpoint after a flag as decisive and a control's failure as 'not available'. The drywell report (finding 8)."""
import json
import os

import numpy as np
import pytest

from test_w4b_extensions import _ladder                                    # noqa: E402
from test_w4b3e import _attempt, _write, _replay                           # noqa: E402
from test_w4b3e_route import _setup, _child_writes                         # noqa: E402


def _m():
    _ladder()
    import w4b3e
    return w4b3e


# ==== V1: the proceed table (finding 2) =======================================================================================================
def test_V1_a_decisive_arm_is_a_failing_screen_not_a_missing_one():
    m = _m()
    arms = dict(A1=dict(cls="decisive", valid=True, screen=None), A3=dict(cls="decisive", valid=True, screen=None),
                A2=dict(cls="complete", valid=True, screen="pass"), A4=dict(cls="censored", valid=True, screen=None))
    ok = dict(pass_=True, **{f"S{i}": dict(pass_=True) for i in range(1, 6)})
    scr = m.sa_screens(arms, dict(A1=None, A3=None, A2=ok, A4=None))
    T = m.b3.sa_table(dict(pass_=True), scr, {})
    assert T["V8"]["outcome"] == "not run (screen)" and T["V8"]["failing"] == ["A1"] and T["V8"]["not_attempted"] == []
    assert T["V4"]["outcome"] == "not run (screen)" and T["V4"]["failing"] == ["A3"] and T["V4"]["not_attempted"] == ["A4"]
    inv = m.sa_screens(dict(A1=dict(cls="decisive", valid=False, screen=None)), dict(A1=None))
    assert inv["A1"] is None                                                               # invalid evidence is not a counterexample


# ==== V2: membership and the mandatory comparators (finding 3) ================================================================================
def test_V2_an_added_inventory_member_and_a_missing_mandatory_file_refuse(tmp_path, monkeypatch):
    m, out = _setup(tmp_path, monkeypatch)
    extra = tmp_path / "new.json"
    extra.write_text("{}")
    inv0 = m.inventory_files()
    monkeypatch.setattr(m, "inventory_files", lambda: inv0 + [str(extra)])
    with pytest.raises(SystemExit, match="membership"):
        m.stage_run(out, "A0a", log=lambda *_: None)
    monkeypatch.setattr(m, "mandatory_files", lambda: [str(tmp_path / "gone.json")])
    assert m.build_manifest(m.z.hash_files([str(tmp_path / "src.py")]))["pass_"] is False
    assert "tests/test_w4b3e_route.py" in m.TESTS and "tests/test_w4b3e_review.py" in m.TESTS


# ==== V3: the seals (finding 4) =================================================================================================================
def test_V3_the_launch_record_is_sealed_and_B_is_verified_on_use(tmp_path, monkeypatch):
    m, out = _setup(tmp_path, monkeypatch)
    monkeypatch.setattr(m.d, "launch", _child_writes(m, out, "A0a"))
    m.stage_run(out, "A0a", log=lambda *_: None)
    files = m._load(out, m._key("seal_A0a"))["files"]
    assert any(p_.endswith("W4b3e_launch_A0a.json") for p_ in files)
    assert m._seal_paths(out, "N32")[-1].endswith("N32_src")
    open(os.path.join(out, m._key("B") + ".json"), "a").write(" ")                      # B's record changed after its seal
    m._seal_file(out, "seal_B_probe", [])                                                 # (another seal does not help)
    with pytest.raises(SystemExit, match="B"):
        m.require_B(out, "probe")


# ==== V4: an untracked input refuses the reading (finding 5) ==================================================================================
def test_V4_an_input_outside_the_frozen_manifest_refuses(tmp_path):
    m = _m()
    out = tmp_path / "out"
    out.mkdir()
    Mf = dict(source={"/a/src.py": "x"}, comparators={"/c/inv.json": "y"})
    m.assert_traced({"/c/inv.json": "y", str(out / "A3" / "f.npz"): "z"}, Mf, str(out))
    with pytest.raises(SystemExit, match="untracked"):
        m.assert_traced({"/elsewhere/z.npz": "w"}, Mf, str(out))
    with pytest.raises(SystemExit, match="digest"):
        m.assert_traced({"/c/inv.json": "changed"}, Mf, str(out))


# ==== V5: every raw commit; the stop reason; the failure's evidence (finding 6) ================================================================
def test_V5_an_orphan_or_incoherent_commit_is_a_contradiction(tmp_path):
    m = _m()
    orphan = _attempt(0, 0, 3) + [dict(event="chunk_commit", k=5, t=0.2, dt=0.001, t_end=0.201, flagged=True, depth=0, parent=None, attempt_id=55)]
    assert m.decisive_flags(_write(tmp_path / "o", orphan))["contradictions"]
    deep = _attempt(0, 0, 32, flagged=True, last_cap=5e-7)
    deep[-1] = dict(deep[-1], depth=2)                                                    # the commit's depth against its attempt's 0
    assert m.decisive_flags(_write(tmp_path / "d", deep))["contradictions"]


def test_V5b_the_stop_reason_is_parsed_and_a_model_failure_needs_its_evidence(tmp_path):
    m = _m()
    none = _write(tmp_path / "n", _attempt(0, 0, 3, commit=False), end=False)
    assert m.outcome_class(dict(outcome="ran", stopped=dict(reason="flagged", t=0.2)), none, 0.3)["valid"] is False
    assert m.outcome_class(dict(outcome="ran", stopped=dict(reason="disk: 20.0 GB free")), none, 0.3)["cls"] == "censored"
    assert m.outcome_class(dict(outcome="ran (infeasible)", failure_where="coupled"), none, 0.3)["valid"] is False
    ev = dict(outcome="ran (infeasible)", failure_where="coupled", failure_evidence=dict(kind="infeasible"))
    assert m.outcome_class(ev, none, 0.3)["cls"] == "model failure" and m.outcome_class(ev, none, 0.3)["valid"] is True


# ==== V6: the replay comparator refuses an empty or schema-short pair (finding 7) =============================================================
def test_V6_empty_or_schema_short_replays_fail(tmp_path):
    m = _m()
    (tmp_path / "e1").mkdir()
    (tmp_path / "e2").mkdir()
    assert m.replay_equal(str(tmp_path / "e1"), str(tmp_path / "e2"))["pass_"] is False
    a = _replay(tmp_path / "a", dict(prereg="a", run="r", arm="x", root=102, quarter=104), "/x")
    b = _replay(tmp_path / "b", dict(prereg="b", run="r", arm="x", root=102, quarter=104), "/y")
    assert m.replay_equal(a, b, required_npz=("times", "V_seg", "ledger"))["pass_"] is True
    assert m.replay_equal(a, b, required_npz=("times", "V_seg", "ledger", "m49_pieces"))["pass_"] is False


# ==== V7: the route (finding 9) =================================================================================================================
def test_V7_the_route_stops_on_a_contradictory_flag(tmp_path, monkeypatch):
    m, out = _setup(tmp_path, monkeypatch)
    s = _write(tmp_path / "s", _attempt(0, 0, 32, flagged=True, last_cap=5e-8, last_r=0.5, t=0.1))
    monkeypatch.setattr(m.d, "launch", _child_writes(m, out, "A0a", stopped=dict(reason="flagged"), stream=s))
    with pytest.raises(SystemExit, match="invalid"):
        m.stage_run(out, "A0a", log=lambda *_: None)
    assert m.verify_run(out, "A0a")["pass_"] is True


def test_V7b_an_unflagged_endpoint_after_a_flag_and_a_controls_failure(tmp_path, monkeypatch):
    m, out = _setup(tmp_path, monkeypatch)
    s = _write(tmp_path / "s", _attempt(0, 0, 32, flagged=True, last_cap=5e-7, t=0.1) + _attempt(1, 0, 3, t=0.101))
    monkeypatch.setattr(m.d, "launch", _child_writes(m, out, "A0a", stream=s))
    m.stage_run(out, "A0a", log=lambda *_: None)
    X = m._load(out, m._key("A0a"))
    assert m.outcome_class(X, os.path.join(out, "A0a", "iterates.jsonl"), 0.102)["cls"] == "decisive"
    rec = dict(outcome="ran (infeasible)", failure_where="control", failure_evidence=dict(kind="infeasible"))
    assert m.outcome_class(rec, _write(tmp_path / "c", _attempt(0, 0, 3, t=0.1)), 0.101)["cls"] == "not available"


# ==== the drywell report (finding 8) ===========================================================================================================
def test_V8_the_drywell_report_per_continued_or_flagged_attempt(tmp_path):
    m = _m()
    ev = _attempt(0, 0, 10) + _attempt(1, 0, 3)
    for e_ in ev:
        if e_["event"] == "iterate":
            e_["rec"].update(V_mid_out=[0.0] * 20 + [2.0], full_seg=[False] * 20 + [True], network_full=True)
    R = m.drywell_report(_write(tmp_path / "s", ev), vmax=[1.0] * 20 + [2.0])
    assert [(x["k"], x["fill_mid"], x["full"]) for x in R] == [(0, 1.0, True)]                # only the continued attempt


# ==== the flags' residuals (finding 1) ==========================================================================================================
def test_V9_each_flag_is_classified_at_its_end_and_at_the_eighth_with_E_from_its_vectors(tmp_path):
    m = _m()
    ev = _attempt(0, 0, 32, flagged=True, last_cap=5e-7) + _attempt(1, 0, 32, flagged=True, last_cap=5e-8, last_r=1.7)
    for e_ in ev:
        if e_["event"] == "iterate":
            c_ = e_["rec"]["m47"]["cap_resid_m3"]
            e_["rec"]["m47"].update(delivered_m3=[0.01, 0.01 + c_], target_m3=[0.01, 0.01], capture_m3=[0.0, 0.0], carry_in_m3=[0.0, 0.0],
                                    plan_m3=[0.0, 0.0])
    F = m.flag_residuals(_write(tmp_path / "s", ev))
    assert [(x["k"], x["end"]["limitation"], x["at8"]["limitation"]) for x in F] == [(0, "capture", "both"), (1, "head", "both")]
    assert F[0]["end"]["E_vec"] == pytest.approx(5e-7) and F[1]["end"]["r"] == 1.7
