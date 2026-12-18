"""V7: the cap kills a run that will not finish in time, and nothing is left running."""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_cap_kills_a_run_and_leaves_nothing(tmp_path):
    out = str(tmp_path / "v7")
    r = subprocess.run([sys.executable, os.path.join(HERE, "capped.py"), "3", out, "--soil", "loam", "--fed", "--mesh", "F3"],
                       capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, r.stderr
    cap = json.load(open(os.path.join(out, "cap.json")))
    assert cap["capped"] and cap["left"] == [] and cap["wall_s"] < 10
    left = subprocess.run(["pgrep", "-f", out], capture_output=True, text=True).stdout.split()
    assert left == []
    assert not os.path.exists(os.path.join(out, "summary.json"))          # the run did not finish


def test_a_capped_run_keeps_its_evidence(tmp_path):
    """Codex A1: under the cap's kill the files written so far survive: the settings, every step up to the kill, one series row
    per accepted step, and a checkpoint that loads (replaced atomically)."""
    import csv
    import numpy as np
    out = str(tmp_path / "ev")
    r = subprocess.run([sys.executable, os.path.join(HERE, "capped.py"), "10", out, "--soil", "clay", "--fed", "--mesh", "F2",
                        "--checkpoint-s", "1"], capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, r.stderr
    assert json.load(open(os.path.join(out, "cap.json")))["capped"]
    assert not os.path.exists(os.path.join(out, "summary.json"))
    rows = list(csv.DictReader(open(os.path.join(out, "steps.csv"))))
    acc = [x for x in rows if x["ok"] == "1"]
    ser = open(os.path.join(out, "series.jsonl")).read().splitlines()
    assert len(acc) >= 5 and abs(len(ser) - len(acc)) <= 1
    z = np.load(os.path.join(out, "checkpoint.npz"))
    assert int(z["n"]) >= 3 and z["u"].shape[0] > 11088
    assert json.load(open(os.path.join(out, "settings.json")))["kind"] == "smoke"


def test_a_capped_run_during_failed_attempts_keeps_the_failed_iterate(tmp_path):
    """Codex A1: with a stop it cannot reach (tol 1e-30) every attempt fails after a long solve; under the kill, the failed
    attempts are in steps.csv, the last failed iterate is on disk, and the checkpoint was written during the attempts."""
    import csv
    import numpy as np
    out = str(tmp_path / "fail")
    r = subprocess.run([sys.executable, os.path.join(HERE, "capped.py"), "10", out, "--soil", "clay", "--fed", "--mesh", "F2",
                        "--tol", "1e-30", "--checkpoint-s", "1"], capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, r.stderr
    rows = list(csv.DictReader(open(os.path.join(out, "steps.csv"))))
    assert rows and all(x["ok"] == "0" for x in rows)
    f = np.load(os.path.join(out, "failed_iterate.npz"))
    assert f["u"].shape[0] > 11088 and str(f["reason"])
    z = np.load(os.path.join(out, "checkpoint.npz"))
    assert float(z["t"]) == 0.0 and int(z["n"]) >= 3                   # rewritten during the failed attempts
