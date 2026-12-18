#!/usr/bin/env python3
"""Part R (registration 5df0baf §2.4, with the reviewer's amendment of 2026-12-18): ParFlow 3.15.0 unchanged, the record's
deck and reader (parflow/cases/unitmesh.py, read and not changed), information only. Loam long: UNIT fed and unfed at
(1, 16) and (1, 32) (the fed pair first), UNIT-0 unfed at (1, 16), (1, 32), (2, 8); UNIT-0 at (2, 16) and (1, 64) only if
UNIT-0 (1, 32) took under 5 min. K2; where K2 stalls, B1. One at a time, each capped at 20 min, part R at 1.5 h in all.
Runs and their ledger in ~/parflow-runs/unit2d/partR/."""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "parflow", "cases"))
import unitmesh as um  # noqa: E402

ROOT = os.path.expanduser("~/parflow-runs/unit2d/partR")
LEDGER = os.path.join(ROOT, "ledger.jsonl")
CAP_RUN, CAP_PART = 1200.0, 5400.0


def used():
    return sum(json.loads(l)["wall_s"] for l in open(LEDGER)) if os.path.exists(LEDGER) else 0.0


def one(construction, fed, rx, rz):
    for setting in ("K2", "B1"):
        left = CAP_PART - used()
        if left <= 0:
            print("part R: no time left", flush=True)
            return None
        if os.system('pmset -g batt | head -1 | grep -q "AC Power"') != 0:
            raise SystemExit("on battery: part R stopped")
        if os.system("pgrep -x parflow > /dev/null") == 0:
            raise SystemExit("a parflow is running: part R stopped")
        m = um.run_level(ROOT, "R", construction, "loam", "long", rx, rz, False, fed, setting, min(CAP_RUN, left), ledger=LEDGER)
        if m["outcome"] != "stalled":
            return m
    return m


if __name__ == "__main__":
    os.makedirs(ROOT, exist_ok=True)
    for rz in (16, 32):                                         # the amendment's four runs, the fed pair first
        one("unit", True, 1, rz)
    for rz in (16, 32):
        one("unit", False, 1, rz)
    m32 = None
    for rx, rz in ((1, 16), (1, 32), (2, 8)):
        m = one("unit0", False, rx, rz)
        if (rx, rz) == (1, 32):
            m32 = m
    if m32 is not None and m32["outcome"] == "completed" and m32["wall_s"] < 300:
        for rx, rz in ((2, 16), (1, 64)):
            one("unit0", False, rx, rz)
    print(f"part R done; used {used():.0f} s", flush=True)
