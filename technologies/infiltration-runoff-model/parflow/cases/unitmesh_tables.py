#!/usr/bin/env python3
"""Prints part M's record tables (markdown) from m_record.json."""
import json
import sys

rec = json.load(open(sys.argv[1]))
LV = ["(1, 1)", "(2, 2)", "(4, 4)", "(8, 8)"]
NAMES = {"1 diagonal fed": LV, "3 diagonal unfed": LV, "4 depth only (reported)": ["(1, 1)", "(1, 2)", "(1, 4)", "(1, 8)"],
         "5 across only (reported)": ["(1, 1)", "(2, 1)", "(4, 1)", "(8, 1)"], "6 UNIT-0 depth (reported)": ["(1, 1)", "(1, 2)", "(1, 4)", "(1, 8)"],
         "8 two-storm": LV[:3], "9 clay fed": LV[:3], "9 clay unfed": LV[:3]}
MAIN = ["C@storm", "C@s1", "C@s2", "C@end", "I@storm", "I@s1", "I@s2", "I@end", "Xout@storm", "Xout@end", "Xnet@storm", "Xnet@end",
        "CI@storm", "CI@end", "Q@end", "I_ch@end", "Sf_max", "t_Sf_28.57", "psi_b_max", "p_top_f_max", "cell0@end"]


def f(v, k):
    if v is None:
        return "–"
    return f"{v:.4f}" if k.startswith(("psi", "p_top", "t_")) else f"{v:.2f}"


def table(name, keys, statements=True):
    s = rec["series"].get(name, {})
    lv = NAMES[name]
    print(f"\n### {name}\n")
    head = "| Quantity | " + " | ".join(lv) + (" | Mark | Floor | Reading |" if statements else " |")
    print(head)
    print("|---" * (len(lv) + (4 if statements else 1)) + "|")
    for k in keys:
        if k not in s:
            continue
        x = s[k]
        vals = " | ".join(f(v, k) for v in x["values"])
        if statements:
            lvl = "" if x["level"] is None else f" at {lv[x['level']]}"
            est = x.get("estimate") or {}
            extra = ""
            if est.get("q_star") is not None:
                extra = f" (q* {f(est['q_star'], k)}" + ("" if est.get("uncertainty") is None else f" ± {f(est['uncertainty'], k)}") + \
                        f"; p {est['p_coarse']:.2f}" + ("" if est.get("p_fine") is None else f"/{est['p_fine']:.2f}") + ")"
            elif est.get("p_coarse") is not None or est.get("p_fine") is not None:
                pc, pf = est.get("p_coarse"), est.get("p_fine")
                extra = " (p " + ("–" if pc is None else f"{pc:.2f}") + "/" + ("–" if pf is None else f"{pf:.2f}") + ")"
            fl = "–" if x["floor"] is None else f(x["floor"], k)
            print(f"| {k} | {vals} | {f(x['mark'], k)} | {fl} | {x['reading']}{lvl}{extra} |")
        else:
            print(f"| {k} | {vals} |")


print("## Runs\n")
print("| Run | Outcome | Rung | Steps | Failed solves | Balance [%] | Run-on gap [L/m] | Wall [s] |")
print("|---|---|---|---|---|---|---|---|")
for t, x in sorted(rec["runs"].items()):
    fails = sum(v for k, v in x.get("solves", {}).items() if k not in ("converged", "step stagnation (accepted by ParFlow)", "initial guess (accepted by ParFlow)"))
    tot = sum(x.get("solves", {}).values())
    bal = "–" if x.get("balance_pct") is None else f"{x['balance_pct']:.4f}"
    gap = "–" if x.get("runon_gap_L") is None else f"{x['runon_gap_L']:.1e}"
    print(f"| {t} | {x['outcome']} | {x['rung']} | {x.get('steps', '–')} | {fails} of {tot} | {bal} | {gap} | {x['wall_s']} |")
for name in ("1 diagonal fed", "3 diagonal unfed", "8 two-storm", "9 clay fed", "9 clay unfed"):
    table(name, MAIN)
for name in ("4 depth only (reported)", "5 across only (reported)", "6 UNIT-0 depth (reported)"):
    table(name, MAIN, statements=False)
print("\n### Bins and regions, diagonal fed, event end [L/m]\n")
s = rec["series"]["1 diagonal fed"]
print("| Quantity | " + " | ".join(LV) + " | Reading |")
print("|---|---|---|---|---|---|")
for k in sorted(k for k in s if k.startswith(("bin", "region", "cell0"))):
    x = s[k]
    lvl = "" if x["level"] is None else f" at {LV[x['level']]}"
    print(f"| {k} | " + " | ".join(f(v, k) for v in x["values"]) + f" | {x['reading']}{lvl} |")
print("\n### Graded level against (1, 8) and the diagonal's finest level\n")
print("| Quantity | Graded − (1, 8) | inside | Graded − finest diagonal | inside |")
print("|---|---|---|---|---|")
for k, row in rec["graded"].items():
    if k.startswith(("bin", "region")):
        continue
    a, b = row.get("vs_1x8", {}), row.get("vs_finest_diagonal", {})
    print(f"| {k} | {f(a.get('diff'), k)} | {a.get('inside', '–')} | {f(b.get('diff'), k)} | {b.get('inside', '–')} |")
