#!/usr/bin/env python3
"""K2e against K2 by S4 (b)'s mark (0.5 % or 0.1 L/m at every reading time; S_f within 0.1 L/m throughout) on every run K2
made in S4 (a) to (c). K2 is accepted only if all agree (reviewer, 2026-12-18)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unitmesh_s4 as sm
STEMS = ["unit_clay_long_unfed_l1x1", "unit_clay_long_fed_l1x1", "unit0_clay_long_unfed_l1x1", "unit_clay_two_fed_l1x1"]
PAIRS = [(f"{s}_K2", f"{s}_K2e") for s in STEMS] + [
    ("unit_clay_long_fed_l1x1_K2_dt0.5", "unit_clay_long_fed_l1x1_K2e_dt0.5"),
    ("unit_clay_long_fed_l1x1_K2_tol1e-09", "unit_clay_long_fed_l1x1_K2e_tol1e-09"),
    ("unit_loam_long_fed_l1x1_K2", "unit_loam_long_fed_l1x1_K2e"), ("unit_loam_long_fed_l2x2_K2", "unit_loam_long_fed_l2x2_K2e"),
    ("unit_clay_short_unfed_l1x1_K2", "unit_clay_short_unfed_l1x1_K2e")]
out, ok = [], True
for a, b in PAIRS:
    mb = os.path.join(sm.OUT, b, "manifest.json")
    if not os.path.exists(mb) or json.load(open(mb))["outcome"] != "completed":
        out.append(dict(ref=a, test=b, ok=False, outcome=(json.load(open(mb))["outcome"] if os.path.exists(mb) else "not run")))
        ok = False
        print(b, out[-1]["outcome"])
        continue
    x = sm.compare(a, b, 0.005, 0.1, 0.1)
    out.append(x)
    ok = ok and x["ok"]
    worst = max(((n, k, v["diff"]) for n, r in x["readings"].items() for k, v in r.items()), key=lambda z: abs(z[2]))
    bad = [(n, k, v["diff"]) for n, r in x["readings"].items() for k, v in r.items() if not v["ok"]]
    print(f"{b}: ok {x['ok']}; worst {worst[2]:+.4f} L/m ({worst[1]} at {worst[0]}); S_f {x['Sf_max_diff']}; outside {bad}")
print("K2 accepted (K2e agrees on every run):", ok)
json.dump(dict(pairs=out, k2_accepted=ok), open(os.path.join(sm.OUT, "k2e_compare.json"), "w"), indent=1)
