#!/usr/bin/env python3
"""The readers' first form against their second (Codex's record read, finding 4): every reading and verdict the two have in
common, compared exactly. Usage: compare_versions.py OUT_JSON; exits 1 on any difference."""
import json
import os
import sys

N = os.path.expanduser("~/parflow-runs/unit2d/N")


def load(name):
    return json.load(open(os.path.join(N, name)))


def main(out):
    if os.path.exists(out):
        raise SystemExit(f"{out} exists: a written JSON is not rewritten")
    a, b = load("read_first.json"), load("read_first_v2.json")
    diffs, n = [], 0

    def same(label, x, y):
        nonlocal n
        n += 1
        if x != y:
            diffs.append(dict(what=label, first=x, second=y))
    same("W", a["W"], b["W"])
    for row in a["rows"]:
        for part in ("g1", "totals", "g_family"):
            for q, r in a["rows"][row].get(part, {}).items():
                r2 = b["rows"][row][part][q]
                for k in ("levels", "mark", "reading", "level", "qualifies_from", "estimate"):
                    same(f"{row} {part} {q} {k}", r.get(k), r2.get(k))
        if "corner" in a["rows"][row]:
            same(f"{row} corner", a["rows"][row]["corner"], b["rows"][row]["corner"])
        for part in ("g1b_at_W", "g1b_at_Wtot"):
            for q, r in a["rows"][row].get(part, {}).items():
                r2 = b["rows"][row][part][q]
                same(f"{row} {part} {q} ok", r["ok"], r2["ok"])
                same(f"{row} {part} {q} g", r.get("g"), r2.get("g"))
    for row in a["completion"]:
        for m, x in a["completion"][row].items():
            same(f"{row} {m} completion", (x["outcome"], x["g0"] and x["g0"]["ok"]), (b["completion"][row][m]["outcome"],
                 b["completion"][row][m]["g0"] and b["completion"][row][m]["g0"]["ok"]))
    a9, b9 = load("read_n9_n11.json"), load("read_n9_n11_v2.json")
    for lv in a9:
        for k, v in a9[lv]["floors"].items():
            same(f"floors {lv} {k} all_ok", v["all_ok"], b9[lv]["floors"][k]["all_ok"])
            for q, x in v["quantities"].items():
                same(f"floors {lv} {k} {q}", (x.get("floor"), x["ok"]), (b9[lv]["floors"][k]["quantities"][q].get("floor"),
                                                                         b9[lv]["floors"][k]["quantities"][q]["ok"]))
        for k, v in a9[lv]["g4"].items():
            same(f"G4 {lv} {k}", v, b9[lv]["g4"][k])
        for k, v in a9[lv]["g5"].items():
            same(f"G5 {lv} {k}", (v["walls"], v["median"], v["ok"]), (b9[lv]["g5"][k]["walls"], b9[lv]["g5"][k]["median"], b9[lv]["g5"][k]["ok"]))
    ga, gb = load("read_g2_F_reference_fixed.json"), load("read_g2_v2.json")
    for x, y in zip(ga, gb):
        for k in ("parflow", "inhouse", "diff", "ok", "at_Wtot", "diff_at_Wtot", "ok_at_Wtot"):
            same(f"G2 {x['case']} {x['quantity']} {k}", x[k], y[k])
    res = dict(compared=n, differ=len(diffs), diffs=diffs, identical=not diffs)
    json.dump(res, open(out, "w"), indent=1, default=float)
    print(f"compared {n} readings and verdicts; differ {len(diffs)}")
    for d in diffs[:20]:
        print("  ", d)
    sys.exit(0 if not diffs else 1)


if __name__ == "__main__":
    main(sys.argv[1])
