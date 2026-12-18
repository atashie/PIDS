#!/usr/bin/env python3
"""S3 / S4 (a) table: for each setting and S1 case, rung 0's outcome and the event time it reached, against B1's rung 0
("helped" = completed a case that stalled under B1, or reached a later time on it); for a completed case the balance gate
(0.1 % of rain + run-on) and the run-on gate (0.01 L/m). A setting passes S4 (a) if it completes all four on rung 0
inside the gates."""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unitcell_read as ur  # noqa: E402

OUT = os.path.expanduser("~/parflow-runs/unitmesh")
CASES = ["unit_clay_long_unfed", "unit_clay_long_fed", "unit0_clay_long_unfed", "unit_clay_two_fed"]
SETS = ["B1"] + [f"C{i}" for i in range(1, 15)] + sys.argv[1:]


def rung0(tag):
    d = os.path.join(OUT, tag)
    if not os.path.exists(os.path.join(d, "manifest.json")):
        return None
    m = json.load(open(os.path.join(d, "manifest.json")))
    r0 = m["rungs"][0]
    t = 0.0
    for s in r0["segments"]:
        if s["complete"]:
            t += s["dur"]
        else:
            t += s["reached"]
            return dict(outcome="stalled" if not s.get("timed_out") else "capped", t=t, phase=s["phase"], wall=m["wall_s"], d=d)
    return dict(outcome="completed", t=t, phase=None, wall=m["wall_s"], d=d)


def gates(d):
    R = ur.read_run(d)
    inp = np.cumsum(R["rain_step_unit"] + R["run_on"])
    res = np.abs(np.cumsum(R["run_resid"])).max() / inp[-1]
    gap = 1000 * abs(float(np.sum(R["run_on_applied"]) - np.sum(R["run_on"])))
    return dict(balance_pct=100 * res, balance_ok=bool(res <= 1e-3), runon_gap_L=gap, runon_ok=bool(gap <= 0.01))


rows, base = {}, {}
for s in SETS:
    rows[s] = {}
    for c in CASES:
        r = rung0(f"{c}_l1x1_{s}")
        if r is None:
            rows[s][c] = None
            continue
        if r["outcome"] == "completed":
            r.update(gates(r["d"]))
        if s == "B1":
            base[c] = r
        else:
            b = base[c]
            r["helped"] = bool(r["outcome"] == "completed" or r["t"] > b["t"] + 1e-9)
        rows[s][c] = r
print("| Setting | " + " | ".join(CASES) + " | S4 (a) |")
print("|---|" + "---|" * (len(CASES) + 1))
for s, rr in rows.items():
    cells, ok = [], True
    for c in CASES:
        r = rr[c]
        if r is None:
            cells.append("not run")
            ok = False
            continue
        txt = f"{r['outcome']} {r['t']:.4f} d" + (f" ({r['phase']})" if r["phase"] else "")
        if r["outcome"] == "completed":
            txt += f", bal {r['balance_pct']:.4f} %" + ("" if r["balance_ok"] else " **out**")
            ok = ok and r["balance_ok"] and r["runon_ok"]
        else:
            ok = False
        if r.get("helped"):
            txt += " *"
        cells.append(txt)
    print(f"| {s} | " + " | ".join(cells) + f" | {'pass' if ok else '–'} |")
json.dump(rows, open(os.path.join(OUT, "s3_table.json"), "w"), indent=1, default=str)
