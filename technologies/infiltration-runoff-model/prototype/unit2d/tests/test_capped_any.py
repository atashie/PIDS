"""capped_any.py: any run under a wall cap with the trial's kill (pf_proc.run_capped): a run that will not finish is killed,
nothing is left, and cap.json records it; a run that ends records its wall time."""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_a_capped_strip_is_killed_and_recorded(tmp_path):
    out = str(tmp_path / "strip")
    r = subprocess.run([sys.executable, os.path.join(HERE, "capped_any.py"), "3", out, "--", sys.executable,
                        os.path.join(HERE, "strip9.py"), out, "--soil", "loam", "--unit-mesh", "F1", "--kind", "test"],
                       capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stderr
    cap = json.load(open(out + ".cap.json"))
    assert cap["capped"] and cap["left"] == [] and cap["wall_s"] < 10
    assert subprocess.run(["pgrep", "-f", out], capture_output=True, text=True).stdout.split() == []
    assert not os.path.exists(os.path.join(out, "summary.json"))


def test_a_finished_run_records_its_wall(tmp_path):
    out = str(tmp_path / "quick")
    r = subprocess.run([sys.executable, os.path.join(HERE, "capped_any.py"), "60", out, "--", sys.executable, "-c",
                        "import time; time.sleep(0.2)"], capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stderr
    cap = json.load(open(out + ".cap.json"))
    assert not cap["capped"] and 0.2 <= cap["wall_s"] < 5 and cap["returncode"] == 0
