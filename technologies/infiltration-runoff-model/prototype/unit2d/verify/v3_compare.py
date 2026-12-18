#!/usr/bin/env python3
"""V3 (registration 5df0baf §2.4): the ParFlow-like mode against the record's runs, long storm. Strict form (Codex A10):
every registered metric must exist on both sides (UNIT: C, I, gross X out, net X, C + I, Q at both reading times, S_f max,
psi_b max, t95; UNIT-0: I, I at the channel's position, Q at both), and t95 must be reached on both sides or on neither. ParFlow's values at full
precision from ~/parflow-runs/unitmesh/M/m_record.json. A difference passes inside 0.5 % or 0.1 L/m (heads 0.001 m, times
0.001 d). Clay rows are reported and not gated. Writes v3.json and prints a table."""
import json
import os
import sys

REC = os.path.expanduser("~/parflow-runs/unitmesh/M/m_record.json")
D = os.path.expanduser(os.environ.get("V3DIR", "~/parflow-runs/unit2d/verify/v3"))
RUNS = [("loam_unit_fed_PF1x1", "unit_loam_long_fed_l1x1_K2", True), ("loam_unit_fed_PF2x2", "unit_loam_long_fed_l2x2_K2", True),
        ("loam_unit_fed_PF4x4", "unit_loam_long_fed_l4x4_K2", True), ("loam_unit_unfed_PF1x1", "unit_loam_long_unfed_l1x1_K2", True),
        ("loam_unit_unfed_PF2x2", "unit_loam_long_unfed_l2x2_K2", True), ("loam_unit_unfed_PF4x4", "unit_loam_long_unfed_l4x4_K2", True),
        ("loam_unit_fed_PF4x1", "unit_loam_long_fed_l4x1_K2", True), ("loam_unit0_PF1x1", "unit0_loam_long_unfed_l1x1_K2", True),
        ("loam_unit0_PF1x4", "unit0_loam_long_unfed_l1x4_K2", True), ("clay_unit_unfed_PF1x1", "unit_clay_long_unfed_l1x1_K2", False),
        ("clay_unit_unfed_PF2x2", "unit_clay_long_unfed_l2x2_K2", False)]
UNIT = [f"{k}@{w}" for k in ("C", "I", "Xout", "Xnet", "CI", "Q") for w in ("storm", "end")] + ["Sf_max", "psi_b_max",
                                                                                                 "t_Sf_28.57"]
UNIT0 = [f"{k}@{w}" for k in ("I", "I_ch", "Q") for w in ("storm", "end")]
T95 = "t_Sf_28.57"


def ours(s):
    """Our values under the record's names; a missing reading is None."""
    q = {}
    for name, key in (("storm", "storm"), ("rec", "end")):
        r = s["readings"].get(name, {})
        for k in ("C", "I", "Xout", "Xnet", "CI", "Q", "I_ch"):
            q[f"{k}@{key}"] = r.get(k)
    q.update(Sf_max=s.get("Sf_max"), psi_b_max=s.get("psi_b_max"), **{T95: s.get("t95")})
    return q


def mark(k, ref):
    if k.startswith("psi_b"):
        return 0.001
    if k.startswith("t_"):
        return 0.001
    return max(0.005 * abs(ref), 0.1)


def row(k, mine, pf, have_pf):
    """One metric. Missing on either side fails. t95: both 'not reached' agree; one side only fails."""
    if k == T95 and have_pf and mine is None and pf is None:
        return dict(ours=None, parflow=None, diff=0.0, mark=0.001, ok=True, missing=False, note="not reached on both")
    if mine is None or pf is None or not have_pf:
        note = "reached on one side only" if k == T95 and have_pf else "missing"
        return dict(ours=mine, parflow=pf, diff=None, mark=None, ok=False, missing=(note == "missing"), note=note)
    d = mine - pf
    return dict(ours=mine, parflow=pf, diff=d, mark=mark(k, pf), ok=bool(abs(d) <= mark(k, pf)), missing=False)


def compare(runs=RUNS, d=D, rec_path=REC):
    """The strict form (Codex A10): each run must carry its construction's whole metric set."""
    rec = json.load(open(rec_path))["runs"]
    res, ok_all = {}, True
    for run, tag, gated in runs:
        if not os.path.exists(os.path.join(d, run, "summary.json")):
            res[run] = dict(missing=True, gated=gated, ok=False)
            ok_all = ok_all and not gated
            continue
        s = json.load(open(os.path.join(d, run, "summary.json")))
        q = ours(s)
        pf = rec.get(tag, {}).get("q", {})
        want = UNIT0 if "unit0" in run else UNIT
        rows = {k: row(k, q.get(k), pf.get(k), k in pf) for k in want}
        good = s["outcome"] == "completed" and all(r["ok"] for r in rows.values())
        res[run] = dict(tag=tag, gated=gated, outcome=s["outcome"], wall_s=s.get("wall_s"), rows=rows, ok=good)
        if gated:
            ok_all = ok_all and good
    res["V3 passes"] = ok_all
    return res


def main(out):
    if os.path.exists(out):
        raise SystemExit(f"{out} exists: a written JSON is not rewritten")
    res = compare()
    json.dump(res, open(out, "w"), indent=1)
    for run, r in res.items():
        if not isinstance(r, dict):
            continue
        if r.get("missing"):
            print(run, "missing")
            continue
        bad = {k: v.get("note", round(v["diff"], 4) if v["diff"] is not None else None) for k, v in r["rows"].items() if not v["ok"]}
        num = [(k, v) for k, v in r["rows"].items() if v["diff"] is not None and v["mark"]]
        worst = max(num, key=lambda kv: abs(kv[1]["diff"]) / kv[1]["mark"]) if num else None
        big = max(num, key=lambda kv: abs(kv[1]["diff"]) if not kv[0].startswith(("psi", "t_")) else 0.0) if num else None
        print(f"{run} ({'gated' if r['gated'] else 'reported'}): {r['outcome']}, ok {r['ok']}, {len(r['rows'])} metrics; "
              f"worst fraction {worst[0]} {worst[1]['diff']:+.4f} (mark {worst[1]['mark']:.3f}); "
              f"largest volume difference {big[0]} {big[1]['diff']:+.6f}; failing {bad}" if worst else run)
    print("V3 passes:", res["V3 passes"])
    return res["V3 passes"]


if __name__ == "__main__":
    ok = main(sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/parflow-runs/unit2d/verify/v3.json"))
    sys.exit(0 if ok else 1)
