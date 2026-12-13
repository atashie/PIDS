"""W4b-3e (prereg §11-8, §12-2): the production route with mocked execution, written before the stage code. A real B record and binding
(the manifest built from small source and inventory sets); the parent stage launches its child through the driver's own launcher with
the order and the binding checks in place; the native child is mocked. A child's record and seal; a deadline kill; the allowance spent;
a crash; a disk refusal before the launch; a flag recovered from a killed run's stream; the order; a meter with no archive to read."""
import json
import os

import pytest

from test_w4b_extensions import _ladder                                    # noqa: E402
from test_w4b3e import _attempt, _write                                    # noqa: E402


def _setup(tmp_path, monkeypatch):
    _ladder()
    import w4b3e as m
    src, inv = tmp_path / "src.py", tmp_path / "inv.json"
    src.write_text("x = 1\n")
    inv.write_text("{}")
    monkeypatch.setattr(m, "inventory_files", lambda: [str(inv)])
    monkeypatch.setattr(m, "mandatory_files", lambda: [str(inv)])                       # landed review finding 3: the mandatory set, consistent
    monkeypatch.setattr(m, "source_files", lambda: [str(src)])
    out = tmp_path / "out"
    out.mkdir()
    mf = m.build_manifest(m.z.hash_files([str(src)]))
    m._save(str(out), m._key("B"), dict(all_pass=True, manifest=mf, provenance=m.provenance()))
    m._seal_file(str(out), "seal_B", [os.path.join(str(out), m._key("B") + ".json")])     # landed review finding 4: B sealed
    monkeypatch.setattr(m.d, "power_gate", lambda dev, log=None: dict(source="AC"))
    monkeypatch.setattr(m.d, "free_gb", lambda p: 500.0)
    return m, str(out)


def _child_writes(m, out, run, outcome="ran", stopped=None, stream=None):
    """A mocked native child: its run directory, its control directory and its record, as the child stage writes them."""
    def launch(cmd, dl, **k):
        os.makedirs(os.path.join(out, run), exist_ok=True)
        if stream is not None:
            open(os.path.join(out, run, "iterates.jsonl"), "w").write(open(stream).read())
        if outcome is not None:
            m._save(out, m._key(run), dict(prereg=m.PREREG, run=run, outcome=outcome, stopped=stopped))
        return dict(rc=(0 if outcome is not None else -15), killed=(outcome is None), wall_s=3.0)
    return launch


def test_R1_a_child_record_is_sealed_and_the_order_holds(tmp_path, monkeypatch):
    m, out = _setup(tmp_path, monkeypatch)
    monkeypatch.setattr(m.d, "launch", _child_writes(m, out, "A0a"))
    m.stage_run(out, "A0a", log=lambda *_: None)
    assert m._load(out, m._key("A0a"))["outcome"] == "ran" and m.verify_run(out, "A0a")["pass_"] is True
    with pytest.raises(SystemExit, match="M:A0a"):
        m.stage_run(out, "A0b", log=lambda *_: None)                        # the meter first
    with pytest.raises(SystemExit, match="A0a"):
        m.stage_run(out, "A0a", log=lambda *_: None)                        # written once


def test_R2_a_deadline_kill_is_censored_and_a_flag_in_its_stream_is_recovered(tmp_path, monkeypatch):
    m, out = _setup(tmp_path, monkeypatch)
    s = _write(tmp_path / "s", _attempt(0, 0, 32, flagged=True, last_cap=5e-7, t=0.1), end=False)
    monkeypatch.setattr(m.d, "launch", _child_writes(m, out, "A0a", outcome=None, stream=s))
    m.stage_run(out, "A0a", log=lambda *_: None)
    X = m._load(out, m._key("A0a"))
    assert X["outcome"] == "censored (deadline)" and m.verify_run(out, "A0a")["pass_"] is True
    assert m.outcome_class(X, os.path.join(out, "A0a", "iterates.jsonl"), 0.2)["cls"] == "decisive"


def test_R3_the_allowance_spent_writes_a_sealed_not_attempted_record(tmp_path, monkeypatch):
    m, out = _setup(tmp_path, monkeypatch)
    monkeypatch.setattr(m, "_used_s", lambda o: m.ALLOW_S)
    m.stage_run(out, "A0a", log=lambda *_: None)
    assert m._load(out, m._key("A0a"))["outcome"] == "not attempted (allowance)" and m.verify_run(out, "A0a")["pass_"] is True


def test_R4_a_crash_stops_the_stage(tmp_path, monkeypatch):
    m, out = _setup(tmp_path, monkeypatch)
    monkeypatch.setattr(m.d, "launch", lambda cmd, dl, **k: dict(rc=1, killed=False, wall_s=1.0))
    with pytest.raises(SystemExit, match="crash"):
        m.stage_run(out, "A0a", log=lambda *_: None)
    assert str(m._load(out, m._key("A0a"))["outcome"]).startswith("error") and m.verify_run(out, "A0a")["pass_"] is True


def test_R5_a_disk_refusal_before_the_launch_writes_nothing(tmp_path, monkeypatch):
    m, out = _setup(tmp_path, monkeypatch)
    monkeypatch.setattr(m.d, "free_gb", lambda p: 10.0)
    launched = []
    monkeypatch.setattr(m.d, "launch", lambda *a, **k: launched.append(1))
    with pytest.raises(SystemExit, match="GB"):
        m.stage_run(out, "A0a", log=lambda *_: None)
    assert launched == [] and m._load(out, m._key("A0a")) is None


def test_R6_a_meter_without_an_archive_writes_sealed_not_available_records(tmp_path, monkeypatch):
    m, out = _setup(tmp_path, monkeypatch)
    monkeypatch.setattr(m.d, "launch", _child_writes(m, out, "A0a", outcome=None))
    m.stage_run(out, "A0a", log=lambda *_: None)                            # censored: no coupled.npz
    m.stage_M(out, "A0a", log=lambda *_: None)
    assert m._load(out, m._key("M2_A0a"))["outcome"] == "not available" and m._load(out, m._key("link_A0a"))["outcome"] == "not available"
    assert m._verify(out, "seal_M2_A0a")["pass_"] is True
    monkeypatch.setattr(m.d, "launch", _child_writes(m, out, "A0b"))
    m.stage_run(out, "A0b", log=lambda *_: None)                            # the order goes on after the sealed meter records


def test_R7_the_binding_refuses_a_changed_source(tmp_path, monkeypatch):
    m, out = _setup(tmp_path, monkeypatch)
    open(str(tmp_path / "src.py"), "a").write("y = 2\n")
    with pytest.raises(SystemExit, match="manifest"):
        m.stage_run(out, "A0a", log=lambda *_: None)


def test_R8_the_chain_runs_the_order_and_stops_on_a_crash(tmp_path, monkeypatch):
    m, out = _setup(tmp_path, monkeypatch)
    done = []

    def run(o, n, deviation=None, log=print):
        done.append(n)
        if n == "A3":
            raise SystemExit("A3: a stage crash")
    monkeypatch.setattr(m, "stage_run", run)
    monkeypatch.setattr(m, "stage_M", lambda o, n, deviation=None, log=print: done.append("M:" + n))
    with pytest.raises(SystemExit):
        m.stage_chainA(out, log=lambda *_: None)
    assert done == ["A0a", "M:A0a", "A0b", "M:A0b", "A3"]
    assert json.dumps(m.ORDER) == json.dumps(["A0a", "M:A0a", "A0b", "M:A0b", "A3", "A4", "M:A4", "A2", "A1"])
