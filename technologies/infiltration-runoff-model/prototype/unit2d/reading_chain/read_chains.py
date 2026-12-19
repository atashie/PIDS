#!/usr/bin/env python3
"""Chains alone (chain registration 48e5bd2 §4): H0 and H5 per chain; H3 (C5-C8 with C1, C3) and H4 (C9, C10 against C1, C3)
by chain_gates; H6 from the cost runs' process walls. Reads only. Usage: read_chains.py WHAT OUT_JSON
WHAT: h0h5 NAME... | h3 | h4 | h6"""
import json
import os
import sys

U2 = "/Users/arik/github/PIDS/technologies/infiltration-runoff-model/prototype/unit2d"
sys.path.insert(0, U2)
import chain9  # noqa: E402
import chain_gates as cg  # noqa: E402
import chain_read as cr  # noqa: E402

ROOT = os.path.expanduser("~/parflow-runs/unit2d_chain")


def h0h5(name):
    d = os.path.join(ROOT, name)
    ch = json.load(open(os.path.join(d, "chain.json"))) if os.path.exists(os.path.join(d, "chain.json")) else None
    cap = json.load(open(d + ".cap.json")) if os.path.exists(d + ".cap.json") else {}
    units = []
    for k in range(1, 10):
        p = os.path.join(d, f"u{k}", "summary.json")
        if os.path.exists(p):
            u = json.load(open(p))
            units.append(dict(unit=k, outcome=u["outcome"], wall_s=u["wall_s"], steps=u["accepted"], failed=u["failed"],
                              failed_by_reason=u["failed_by_reason"], fallback=u["fallback_uses"],
                              smallest_after_fail=u["smallest_step_after_failure"], landing_share=u["landing_steps"] / max(u["accepted"], 1)))
    h0 = chain9.h0_chain(d) if ch else dict(ok=False)
    h5 = bool(ch and ch["outcome"] == "completed" and not cap.get("capped") and len(units) == 9
              and all(cg.h5_one(u["outcome"], u["smallest_after_fail"]) for u in units))
    return dict(outcome=(ch or {}).get("outcome", "no chain.json"), wall_s=cap.get("wall_s"), capped=cap.get("capped"), units=units, h0=h0, h5=h5)


def levels(name):
    d = os.path.join(ROOT, name)
    units = [cr.unit_quantities(os.path.join(d, f"u{k}")) for k in range(1, 10)]
    return units, d


def h3():
    out = {}
    for soil, names in (("loam", ("C5_chain_loam_long_F0", "C1_chain_loam_long_F1", "C6_chain_loam_long_F2")),
                        ("clay", ("C7_chain_clay_long_F0", "C3_chain_clay_long_F1", "C8_chain_clay_long_F2"))):
        (u0, d0), (u1, d1), (u2, d2) = (levels(n) for n in names)
        e2 = cr.unit_end(os.path.join(d2, "u9"))
        ref = e2["final_L"]
        e0, e1 = (cr.unit_end(os.path.join(d, "u9"), ref_final_L=ref) for d in (d0, d1))
        e2 = cr.unit_end(os.path.join(d2, "u9"), ref_final_L=ref)
        out[soil] = cg.h3((u0, e0), (u1, e1), (u2, e2), readings=("storm", "end"))
    return out


def h4():
    out = {}
    for soil, half, base in (("loam", "C9_chain_loam_long_F1_dt0.5", "C1_chain_loam_long_F1"),
                             ("clay", "C10_chain_clay_long_F1_dt0.5", "C3_chain_clay_long_F1")):
        (ut, dt_), (ub, db) = levels(half), levels(base)
        eb = cr.unit_end(os.path.join(db, "u9"))
        et = cr.unit_end(os.path.join(dt_, "u9"), ref_final_L=eb["final_L"])
        out[soil] = cg.h4((ut, et), (ub, eb), readings=("storm", "end"))
    return out


def h6():
    led = [json.loads(l) for l in open(os.path.join(ROOT, "ledger.jsonl"))]
    out = {}
    for c, storm in (("C1_chain_loam_long_F1", "long"), ("C2_chain_loam_two_F1", "two"), ("C3_chain_clay_long_F1", "long"),
                     ("C4_chain_clay_two_F1", "two")):
        runs = [r for r in led if r["name"].startswith(c + "_cost")]
        walls = [r["wall_s"] for r in runs if r.get("outcome") == "completed"]
        out[c] = dict(walls=walls, outcomes=[r.get("outcome") for r in runs], ok=cg.h6(walls, storm) and len(walls) == len(runs) and
                      (len(walls) == 3 or (walls and walls[0] > 1200.0)))
    return out


if __name__ == "__main__":
    what, out = sys.argv[1], sys.argv[-1]
    if os.path.exists(out):
        raise SystemExit(f"{out} exists")
    res = {n: h0h5(n) for n in sys.argv[2:-1]} if what == "h0h5" else dict(h3=h3, h4=h4, h6=h6)[what]()
    json.dump(res, open(out, "w"), indent=1, default=float)
    for k, v in res.items():
        print(k, {x: v[x] for x in ("outcome", "h5") if x in v}, "H0", v.get("h0", {}).get("ok"), "ok", v.get("ok"))
