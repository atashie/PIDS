"""c1run: the series, the books and the reading on a short span (no comparison)."""
import numpy as np

import c1run
from pmono.c1 import C1


def test_short_series_closes_its_books_and_reads():
    s = C1()
    times = np.array([0.0, 0.002, 0.004])
    res = c1run.run_series(s, times, cap_div=32)
    assert res["stall"] is None and len(res["recs"]) == 3
    assert np.all(np.abs(res["books"]) < 1e-6)                  # rain = host storage + pond + network + outflow, to tolerance
    assert res["recs"][-1]["rain"] > 0 and res["t_log"].size == res["step_log"].size == res["its_log"].size
    rd = c1run.reading(res)
    assert rd["completed"] and rd["t_reached"] == 0.004 and rd["rung_uses"] == 0
    assert abs(res["recs"][0]["R"]) < 1e-12 and res["recs"][-1]["R"] > 0


def test_arm_a_flag_windows_are_read_from_the_a3_record():
    import os
    import pytest
    if not os.path.exists(c1run.A3_JSON):
        pytest.skip("the W4b-3e archive is not on this machine")
    w = c1run.flag_windows()
    assert len(w) == 39 and abs(w[0][0] - 0.30148) < 1e-9 and abs(w[-1][1] - 0.437363) < 1e-9
    assert abs(sum(b - a for a, b in w) - 0.02851) < 1e-4


def test_window_reading_counts_steps_and_failures_inside():
    res = dict(t_log=np.array([0.1, 0.30, 0.301, 0.3016, 0.302, 0.31]), its_log=np.array([1, 2, 3, 4, 5, 6]),
               fail_log=[(0.3017, 1e-5, "line_search", 1e-9, 3), (0.2, 1e-5, "line_search", 1e-9, 3)], rung_log=[])
    r = c1run.window_reading(res, [(0.3015, 0.3022)])
    assert r["steps"] == 2 and r["median_newton"] == 4.5 and r["failures"] == 1 and not r["rung_used"]


def test_periodic_record_is_appended_and_written_once(tmp_path):
    import json
    s = C1()
    times = np.array([0.0, 0.002, 0.004])
    res = c1run.run_series(s, times, cap_div=32, record_dir=str(tmp_path))
    lines = [json.loads(x) for x in open(tmp_path / "series.jsonl")]
    assert [round(r["t"], 6) for r in lines] == [0.0, 0.002, 0.004]
    states = sorted(p.name for p in tmp_path.glob("state_*.npz"))
    assert states == ["state_0000.npz", "state_0001.npz", "state_0002.npz"]
    z = np.load(tmp_path / "state_0002.npz")
    assert np.array_equal(z["x"], res["x"]) and abs(float(z["t"]) - 0.004) < 1e-12
    assert abs(lines[-1]["R"] - res["recs"][-1]["R"]) < 1e-15
