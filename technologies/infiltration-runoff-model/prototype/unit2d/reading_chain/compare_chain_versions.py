#!/usr/bin/env python3
"""The chain readers' first form against their second (Codex's read of the record draft, 2026-12-19): every reading and verdict
the two files have in common, compared exactly; keys only in one file are listed. Usage: compare_chain_versions.py OUT_JSON
[A B]: the two suffixes, by default "" (the first form) and "_v2"; "_v2 _v3" for the rerun after Codex's second read."""
import json
import os
import sys

R = os.path.expanduser("~/parflow-runs/unit2d_chain")
PAIRS = ["read_step5", "read_step6", "read_step7_loam", "read_S4_C4", "read_step7_C4", "read_step8", "read_step9",
         "read_step10_h0", "read_C11_h0", "read_h3", "read_h4", "read_h6"]


def flat(x, pre=""):
    out = {}
    if isinstance(x, dict):
        for k, v in x.items():
            out.update(flat(v, f"{pre}{k}/"))
    elif isinstance(x, list):
        for i, v in enumerate(x):
            out.update(flat(v, f"{pre}{i}/"))
    else:
        out[pre[:-1]] = x
    return out


def main(out, a_suffix="", b_suffix="_v2"):
    if os.path.exists(out):
        raise SystemExit(f"{out} exists")
    res, total, differ = {}, 0, 0
    for name in PAIRS:
        a = flat(json.load(open(os.path.join(R, name + a_suffix + ".json"))))
        b = flat(json.load(open(os.path.join(R, name + b_suffix + ".json"))))
        common = set(a) & set(b)
        d = sorted(k for k in common if a[k] != b[k] and not k.endswith("wall_s"))
        res[name] = dict(compared=len(common), differ=d, only_first=sorted(set(a) - set(b)), only_second=sorted(set(b) - set(a)))
        total += len(common)
        differ += len(d)
    res["total_compared"], res["total_differ"] = total, differ
    json.dump(res, open(out, "w"), indent=1)
    print(f"compared {total}; differ {differ}")
    for k, v in res.items():
        if isinstance(v, dict) and (v["differ"] or v["only_first"] or v["only_second"]):
            print(k, "differ", v["differ"][:5], "only first", v["only_first"][:5], "only second", v["only_second"][:5])


if __name__ == "__main__":
    main(*sys.argv[1:4])
