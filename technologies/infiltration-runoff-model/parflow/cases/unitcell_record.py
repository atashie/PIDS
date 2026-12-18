#!/usr/bin/env python3
"""The repeat-unit test's record numbers (registration §4 with §8a, §9): every run's facts, the gates, the mesh levels,
Q1-Q4 and the storage-limited rule, from ~/parflow-runs/unitcell. Writes record.json there and prints the tables.
A run that stalls through the ladder at 1e-8 is replaced in the readings by its 1e-6 rerun when that rerun completes and
passes the balance gate (§8a item 1); otherwise the case is not read."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import unitcell_marks as mk  # noqa: E402
import unitcell_read as ur  # noqa: E402

OUT = os.path.expanduser("~/parflow-runs/unitcell")
SOILS, STORMS, CONS = ("clay", "loam"), ("long", "short", "two"), ("strip", "strip0")
_cache = {}


def load(tag):
    if tag not in _cache:
        _cache[tag] = ur.read_run(os.path.join(OUT, tag))
    return _cache[tag]


def exists(tag):
    return os.path.exists(os.path.join(OUT, tag, "manifest.json"))


def free_pore_mm(tag):
    """Sum of (1 - S) phi V at t = 0 over the strip, in mm (the storage-limited rule's denominator)."""
    from parflow.tools.io import read_pfb
    m = json.load(open(os.path.join(OUT, tag, "manifest.json")))
    wd = os.path.join(OUT, tag, "rung0")
    run = f"{m['tag']}_{m['phases'][0][0]}"
    por = np.asarray(read_pfb(os.path.join(wd, f"{run}.out.porosity.pfb")))[:, 0, :]
    S = np.asarray(read_pfb(os.path.join(wd, f"{run}.out.satur.00000.pfb")))[:, 0, :]
    lay = ur.Layout(m["refine"])
    return float(((1.0 - S) * por).sum() * lay.dx * lay.dy * lay.dz / 9.0 * 1000.0)


def case_tag(cons, soil, storm, extra=""):
    """The tag that is read for a case: the 1e-8 run, or its 1e-6 rerun under §8a item 1; and why."""
    t = f"{cons}_{soil}_{storm}{extra}"
    if not exists(t):
        return None, "not run"
    info = mk.run_info(os.path.join(OUT, t))
    if info["outcome"] == "completed":
        return t, "1e-8"
    if info["outcome"] == "capped":
        return None, "capped at 1e-8"
    t6 = t + "_tol1e-6"
    if not exists(t6):
        return None, "stalled at 1e-8; no 1e-6 rerun"
    i6 = mk.run_info(os.path.join(OUT, t6))
    if i6["outcome"] != "completed":
        return None, f"stalled at 1e-8 and at 1e-6 ({i6['outcome']})"
    b = mk.gate_balance(load(t6))
    if not (b["run_ok"] and b["unit_ok"]):
        return None, "stalled at 1e-8; the 1e-6 rerun fails the balance gate"
    return t6, "stalled at 1e-8; read at 1e-6 (§8a item 1)"


def main(out_path=None):
    rec = dict(runs={}, gates={}, mesh={}, cases={}, q1={}, q2={}, q3a={}, q3b={}, q4={}, storage={})
    tags = sorted(d for d in os.listdir(OUT) if exists(d) and d != "smoke")
    for t in tags:                                            # every run's facts
        info = mk.run_info(os.path.join(OUT, t))
        if info["outcome"] != "capped" and "norain" not in t:
            b = mk.gate_balance(load(t))
            info["balance_run_pct"] = 100 * b["run_frac"]
            info["balance_unit_pct"] = 100 * b["unit_frac"]
        if "norain" in t:
            info["rest_max_L"] = mk.gate_rest(load(t))["max_change_L"]
        rec["runs"][t] = info
    for soil in SOILS:                                        # the mesh levels and the gate (§4 gate row; §8a item 3)
        for tol in ("", "_tol1e-6"):
            ref = f"strip_{soil}_long{tol}"
            for test, lab in ((f"strip_{soil}_long_r2{tol}", "half size"), (f"strip_{soil}_long_dt0.5{tol}", "half step")):
                if all(exists(x) and mk.run_info(os.path.join(OUT, x))["outcome"] == "completed" for x in (ref, test)):
                    g = mk.gate_mesh(load(ref), load(test))
                    rec["mesh"][f"{soil}{tol} {lab}"] = g
    for cons in CONS:                                         # which run is read for each case
        for soil in SOILS:
            for storm in STORMS:
                t, why = case_tag(cons, soil, storm)
                rec["cases"][f"{cons} {soil} {storm}"] = dict(tag=t, why=why)
    free = {}
    for cons in CONS:
        for soil in SOILS:
            t = f"{cons}_{soil}_short"
            free[(cons, soil)] = free_pore_mm(t) if exists(t) else None
    for key, c in rec["cases"].items():
        cons, soil, storm = key.split()
        if c["tag"] is None:
            continue
        R = load(c["tag"])
        rec["storage"][key] = mk.storage_limited(R, free[(cons, soil)])
        rec["q1"][key] = mk.q1(R) if cons == "strip" else None
        if cons == "strip":
            rec["q2"][key] = mk.q2(R)
            if storm == "two":
                rec["q3a"][key] = mk.q3a(R)
            if storm == "long":
                rec["q3b"][key] = mk.q3b(R)
    for soil in SOILS:
        for storm in STORMS:
            a, b = rec["cases"][f"strip {soil} {storm}"]["tag"], rec["cases"][f"strip0 {soil} {storm}"]["tag"]
            if a and b:
                rec["q4"][f"{soil} {storm}"] = dict(strip=a, strip0=b, **mk.q4(load(a), load(b)))
    # every read case's per-unit readings at every reading time (units 1-9), for the record's tables
    rec["readings"] = {key: mk.readings(load(c["tag"])) for key, c in rec["cases"].items() if c["tag"]}
    json.dump(rec, open(out_path or os.path.join(OUT, "record.json"), "w"), indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o))
    return rec


if __name__ == "__main__":
    rec = main(sys.argv[1] if len(sys.argv) > 1 else None)
    for t, i in rec["runs"].items():
        print(f"{t:32s} {i['outcome']:9s} rung {i['rung']} steps {i['steps_last_rung']:5d} (all rungs {i['logged_steps_all_rungs']:5d}) "
              f"wall {i['wall_s']:7.1f} s tol {i['tol']} bal {i.get('balance_run_pct', float('nan')):.5f} % unit "
              f"{i.get('balance_unit_pct', float('nan')):.4f} % rest {i.get('rest_max_L', '')}")
    print(json.dumps({k: v for k, v in rec["cases"].items()}, indent=0))
