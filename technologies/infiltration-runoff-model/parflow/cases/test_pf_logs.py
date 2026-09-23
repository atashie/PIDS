"""Tests for pf_logs.py -- the run's own proof of progress (review G0-2 / W0-7)."""
import os
import time

import pf_logs

LOG = """Total Timesteps: 3

-------------------------
Sequence #       Time         \\Delta t         Dumpfile #   Recompute?
----------   ------------   ------------ -     ----------   ----------
  000000     0.000000e+00   0.000000e+00 i       000000          n
  000001     9.750000e-04   9.750000e-04 p                       y
  000002     2.242500e-03   1.267500e-03 p                       y
  000003     2.654437e-03   4.119375e-04 p                       y

Overland flow Results
"""


def test_step_table_reached_and_last_dt(tmp_path):
    p = tmp_path / "x.out.log"; p.write_text(LOG)
    t, d = pf_logs.step_table(str(p))
    assert t == [0.0, 9.75e-4, 2.2425e-3, 2.654437e-3] and d[-1] == 4.119375e-4
    assert pf_logs.reached(str(p)) == 2.654437e-3
    assert pf_logs.last_dt(str(p)) == 4.119375e-4


def test_missing_log_is_zero_progress(tmp_path):
    assert pf_logs.reached(str(tmp_path / "none.out.log")) == 0.0
    assert pf_logs.last_dt(str(tmp_path / "none.out.log"), default=1e-4) == 1e-4


def test_own_dumps_rejects_files_older_than_the_run_database(tmp_path):
    stale = tmp_path / "r.out.press.00005.pfb"; stale.write_text("old")
    old = time.time() - 3600
    os.utime(stale, (old, old))
    db = tmp_path / "r.pfidb"; db.write_text("db")
    fresh = tmp_path / "r.out.press.00001.pfb"; fresh.write_text("new")
    kept = pf_logs.own_dumps([str(stale), str(fresh)], str(db))
    assert kept == [str(fresh)]
