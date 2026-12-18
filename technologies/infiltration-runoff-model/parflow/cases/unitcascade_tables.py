#!/usr/bin/env python3
"""Prints the unit-cascade record's tables (markdown) from cascade_record.json."""
import json
import os
import sys

p = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/parflow-runs/unitcascade/cascade_record.json")
rec = json.load(open(p))
KEYS = ("C", "I", "Xout", "Xnet")


def yn(b):
    return "yes" if b else ("—" if b is None else "**no**")


print("## Test A\n")
print("| Case | Balance [%] | Transfer: worst step gap [L/m] | Reading time | C strip / unit / diff | I | gross X out | net X | S_f max diff [L/m] | All inside |")
print("|---|---|---|---|---|---|---|---|---|---|")
for case, a in rec["A"].items():
    c = a["compare"]
    for i, (name, r) in enumerate(c["readings"].items()):
        cells = " | ".join(f"{r[k]['strip']:.2f} / {r[k]['unit']:.2f} / {r[k]['diff']:+.3f}{'' if r[k]['ok'] else ' **out**'}" for k in KEYS)
        lead = (f"{case} | {100 * a['balance']['frac']:.5f} | {a['transfer']['worst_step_gap_L']:.1e}" if i == 0 else " | | ")
        tail = (f"{c['Sf_max_diff']:.4f} | {yn(c['ok'] and a['balance']['ok'] and a['transfer']['ok'])}" if i == 0 else " | ")
        print(f"| {lead} | {name} | {cells} | {tail} |")

print("\n## Test B: difference from the strip at the end of the event, by unit [L/m] (cascade − strip)\n")
for case, b in list(rec["B"].items()) + [("half step: against the registered-step cascade, loam long", rec["Bstep"].get("loam long", {}))]:
    if b.get("missing"):
        print(f"{case}: not run\n")
        continue
    print(f"### {case} — cascade {b['outcome']}, wall {b['wall_s']} s" +
          (f"; cascade balance {100 * b['cascade_balance']['frac']:.5f} % ({yn(b['cascade_balance']['ok'])})" if "cascade_balance" in b else ""))
    print("\n| Unit | C | I | gross X out | net X | S_f max | inside (all times) | balance [%] | transfer worst [L/m] |")
    print("|---|---|---|---|---|---|---|---|---|")
    for u, row in b["units"].items():
        if "compare" not in row:
            print(f"| {u} | {row.get('outcome', '')} | | | | | | | |")
            continue
        c = row["compare"]
        end = list(c["readings"].keys())[-1]
        r = c["readings"][end]
        ok_all = c["ok"]
        cells = " | ".join(f"{r[k]['diff']:+.3f}" for k in KEYS)
        tr = row.get("transfer")
        print(f"| {u} | {cells} | {c['Sf_max_diff']:.3f} | {yn(ok_all)} | {100 * row['balance']['frac']:.5f} | "
              f"{'' if tr is None else f'{tr['worst_step_gap_L']:.1e}' + ('' if tr['ok'] else ' **out**')} |")
    if "outflow" in b:
        o = b["outflow"]
        print(f"\nUnit 9's outflow against the reference (final {o['strip_final_L']:.2f} L/m; read: {yn(o['read'])}):")
        for name, r in o["cumulative"].items():
            print(f"- cumulative at {name}: {r['strip']:.3f} against {r['unit9']:.3f} L/m ({yn(r['ok'])})")
        pk = o["peak"]
        print(f"- peak rate: {pk['strip']:.3f} against {pk['unit9']:.3f} L/m per d "
              f"({'' if pk['rel'] is None else f'{100 * pk['rel']:+.2f} %'}; {yn(pk['ok'])})")
        for q, v in o["times"].items():
            print(f"- time at {int(float(q) * 100)} %: {v['strip']} against {v['unit9']} d ({yn(v['ok'])})")
        print(f"- all outflow marks: {yn(o['ok'])}")
    print()

print("## Cost\n")
print("| Run | Outcome | Rung | ParFlow runs | Steps | Wall [s] | ParFlow's own time [s] |")
print("|---|---|---|---|---|---|---|")
for t, c in rec["cost"].items():
    print(f"| {t} | {c['outcome']} | {c['rung']} | {c['parflow_runs']} | {c['steps']} | {c['wall_s']} | {c['parflow_s']} |")
