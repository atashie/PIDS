"""One run's files (registration 5df0baf §2.2 item 11; Codex A1, A9): written as they occur, replaced atomically, with a
manifest of every file the run imports; a read run refuses anything but a clean tree."""
import csv
import json
import os

import numpy as np
import pytest

import case
from solver import Settings

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_git_failure_is_an_error():
    with pytest.raises(RuntimeError, match="git"):
        case.git("no-such-git-command")


def test_manifest_covers_every_imported_repo_file():
    man = case.manifest()
    names = {os.path.basename(f["path"]) for f in man["files"]}
    assert {"case.py", "curves.py", "mesh.py", "meters.py", "model.py", "solver.py", "unitmesh_marks.py", "capped.py",
            "pf_proc.py"} <= names
    assert not any("/.venv/" in f["path"] or "site-packages" in f["path"] for f in man["files"])
    assert len(man["head"]) == 40 and isinstance(man["tree_clean"], bool)
    for f in man["files"]:
        assert set(f) >= {"path", "tracked", "dirty", "blob"}


@pytest.mark.parametrize("change", ["dirty file", "untracked file", "tree not clean"])
def test_a_read_run_refuses_anything_but_a_clean_tree(change):
    files = [dict(path="a.py", tracked=True, dirty=False, blob="x")]
    clean = dict(head="0" * 40, files=files, tree_clean=True, tree_status=[])
    case.check_read(clean)                                           # passes
    bad = json.loads(json.dumps(clean))
    if change == "dirty file":
        bad["files"][0]["dirty"] = True
    elif change == "untracked file":
        bad["files"][0]["tracked"] = False
    else:
        bad["tree_clean"], bad["tree_status"] = False, ["?? x"]
    with pytest.raises(SystemExit, match="read run refused"):
        case.check_read(bad)


def test_save_atomic_replaces_whole_files(tmp_path):
    p = str(tmp_path / "checkpoint.npz")
    case.save_atomic(p, u=np.arange(3.0), t=1.0)
    case.save_atomic(p, u=np.arange(4.0), t=2.0)
    z = np.load(p)
    assert z["u"].tolist() == [0.0, 1.0, 2.0, 3.0] and float(z["t"]) == 2.0
    assert os.listdir(tmp_path) == ["checkpoint.npz"]                # no temporary file left


def test_a_run_writes_its_evidence_as_it_goes(tmp_path):
    """A short smoke run: steps.csv has every accepted step and failed attempt, series.jsonl one row per accepted step, the
    checkpoint and the summary's cost counters exist, and the run is marked a smoke run with its manifest."""
    out = str(tmp_path / "r")
    summ = case.run(out, "loam", "unit", "long", True, "F0", "inhouse", 5e-4, Settings(),
                    phases_override=[("storm", 0.5, 0.02), ("rec", 0.0, 0.01)], kind="smoke", checkpoint_s=0.0)
    rows = list(csv.DictReader(open(os.path.join(out, "steps.csv"))))
    ser = [json.loads(l) for l in open(os.path.join(out, "series.jsonl"))]
    assert sum(int(r["ok"]) for r in rows) == len(ser) == summ["accepted"]
    assert {"ls_nonfinite", "ls_nonfinite_first"} <= set(rows[0])
    z = np.load(os.path.join(out, "checkpoint.npz"))
    assert float(z["t"]) == pytest.approx(ser[-1]["t"]) and int(z["n"]) >= len(ser)
    st = json.load(open(os.path.join(out, "settings.json")))
    assert st["kind"] == "smoke" and "files" in st["git"] and st["checkpoint_s"] == 0.0
    assert summ["kind"] == "smoke"
    for k in ("assembly_s", "projection_s", "linear_s", "meters_s", "n_assembly", "n_projection", "n_linear"):
        assert k in summ["cost"]
    assert summ["cost"]["n_assembly"] > summ["accepted"]
    assert summ["worst_runon_gap_L"] < 1e-6 and "admissibility" in summ and "deep_dp_max" in summ
