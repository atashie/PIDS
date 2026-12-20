#!/usr/bin/env python3
"""The loam mesh study record's appendix (registration 0aebcd9 §4 "Reported, not gated"), generated from read_c12's JSON.
Reads only. Usage: c12_record_tables.py READ_C12_JSON OUT_MD"""
import json
import os
import sys

TIMES = ("t95", "t10", "t50", "t90")
CLASSES = ("volumes", "fill state", "times", "peak")
LEVELS = ("F0", "F1", "F2", "F3")


def val(key, v):
    """A reading's value: times [d] to 7 decimals, ψ_b max [m] to 6, the peak [L/d per m] to 3, volumes and S_f max [L/m] to 4."""
    if v is None:
        return "not reached" if key in TIMES else "null"
    if v == "missing":
        return "missing"
    n = 7 if key in TIMES else 6 if key == "psi_b_max" else 3 if key == "peak" else 4
    return f"{v:.{n}f}"


def g(x):
    if x is None:
        return "–"
    return "0" if x == 0.0 else f"{x:.4g}"


def f3(x):
    return "–" if x is None else f"{x:.3f}"


def rho_cell(x):
    """ρ for B2: the ratio M3 used; under the r = 0 convention, d32 / d21 as a diagnostic M3 does not use (†), marked ‡
    instead where d21 and d32 are both roundoff-sized (at most 1e-9 of the mark); "–" where d21 is zero or a value is missing."""
    if x["rho"] is not None:
        return f3(x["rho"])
    m, d21, d32 = x.get("mark"), x["d21"], x["d32"]
    if m is None or not (0.0 < d21 < float("inf")) or not (0.0 <= d32 < float("inf")):
        return "–"
    return f"{d32 / d21:.3f} {'‡' if d21 <= 1e-9 * m and d32 <= 1e-9 * m else '†'}"


def table(head, rows):
    return "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] +
                     ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]) + "\n"


def t95_spread(rows):
    """{k: [max - min of t95 over units k..9, at F0 .. F3]} for k = 2 .. 5; None where a unit has no reached t95."""
    out = {}
    for k in (2, 3, 4, 5):
        out[k] = []
        for lv in range(4):
            v = [rows[f"u{u} t95"]["values"][lv] for u in range(k, 10)]
            out[k].append(None if any(not isinstance(x, float) for x in v) else max(v) - min(v))
    return out


def how_m3(rows):
    """Per class: how M3 was read (the r = 0 convention: d32 <= a tenth of the mark; the ratio; or unavailable), readings with
    no change (d21 and d32 both at most 1e-9 of the mark), the readings passing M1-M3 and the largest (D + r) / mark of those."""
    out = {c: dict(n=0, convention=0, ratio=0, unavailable=0, no_change=0, passing=0, largest=None, largest_at="")
           for c in CLASSES}
    for lab, x in rows.items():
        h = out[x["cls"]]
        h["n"] += 1
        m = x.get("mark")
        if m is None or x["d32"] != x["d32"] or x["d32"] == float("inf"):
            h["unavailable"] += 1
            continue
        if x["d32"] <= 0.1 * m:
            h["convention"] += 1
        elif x["rho"] is not None and x["rho"] < 1.0:
            h["ratio"] += 1
        else:
            h["unavailable"] += 1
        if x["d21"] <= 1e-9 * m and x["d32"] <= 1e-9 * m:
            h["no_change"] += 1
        if x["M1"] and x["M2"] and x["M3"]:
            h["passing"] += 1
            if h["largest"] is None or x["D_r_over_mark"] > h["largest"]:
                h["largest"], h["largest_at"] = x["D_r_over_mark"], lab
    return out


def render(r):
    rows = r["rows"]
    md = ["### B1. The gates by class (§2's classes), how M3 was read, readings with no change\n\n",
          f"Outcome on all 105: **{r['outcome']}**; on the 88 known: {r['outcome_88_known']}; on the 17 unseen: "
          f"{r['outcome_17_unseen']}.\n\n"]
    fails = [[s, ", ".join(v["M1"]) or "none", ", ".join(v["M2"]) or "none", ", ".join(v["M3"]) or "none"]
             for s, v in r["failing"].items()]
    md.append(table(["Set", "M1 fails", "M2 fails", "M3 fails"], fails) + "\n")
    h = how_m3(rows)
    md.append(table(["Class", "Readings", "M1 fails", "M2 fails", "M3 fails", "M3 by r = 0 (d32 ≤ mark/10)", "M3 by the ratio",
                     "Estimate unavailable", "No change (d21, d32 ≤ 1e-9 mark)", "Pass M1–M3",
                     "Largest (D + r)/mark of those passing"],
                    [[c, h[c]["n"], r["by_class"][c]["M1"]["fail"], r["by_class"][c]["M2"]["fail"], r["by_class"][c]["M3"]["fail"],
                      h[c]["convention"], h[c]["ratio"], h[c]["unavailable"], h[c]["no_change"], h[c]["passing"],
                      f"{f3(h[c]['largest'])} ({h[c]['largest_at']})" if h[c]["largest"] is not None else "–"] for c in CLASSES]))
    md.append("\n### B2. Every gated reading: the values at F0, F1, F2, F3, the changes and the estimate (F3 the comparator; "
              "volumes and S_f max in L/m, ψ_b max in m, times in d, the peak in L/d per m; d10 = |F1 − F0|, d21 = |F2 − F1|, "
              "d32 = |F3 − F2|, D = |F3 − F1|; ρ = d32/d21; r the remainder by M3, 0 under the convention; † ρ as a diagnostic: M3 used "
              "the r = 0 convention (d32 at most a tenth of the mark), not this ratio; ‡ the same, a ratio of roundoff-sized "
              "differences (d21 and d32 at most 1e-9 of the mark))\n\n")
    body = []
    for lab, x in rows.items():
        key = lab.split(" ", 1)[1]
        body.append([lab, x["cls"], "known" if x["known"] else "unseen"] + [val(key, v) for v in x["values"]] +
                    [g(x["d10"]), g(x["d21"]), g(x["d32"]), g(x["D"]), g(x.get("mark")), rho_cell(x), g(x["r"]),
                     f3(x["D_r_over_mark"])] + ["pass" if x[k] else "**fail**" for k in ("M1", "M2", "M3")])
    md.append(table(["Reading", "Class", "Seen", *LEVELS, "d10", "d21", "d32", "D", "Mark", "ρ", "r", "(D + r)/mark", "M1",
                     "M2", "M3"], body))
    md.append("\n### B3. t95 of every unit at F0 … F3 [d], and its spread across units (max − min over units k–9)\n\n")
    md.append(table(["Unit", *LEVELS, "D", "ρ", "(D + r)/mark"],
                    [[f"u{u}"] + [val("t95", v) for v in rows[f"u{u} t95"]["values"]] +
                     [g(rows[f"u{u} t95"]["D"]), f3(rows[f"u{u} t95"]["rho"]), f3(rows[f"u{u} t95"]["D_r_over_mark"])]
                     for u in range(1, 10)]))
    md.append("\n" + table(["Spread over", *LEVELS], [[f"units {k}–9"] + [g(x) for x in sp] for k, sp in t95_spread(rows).items()]))
    inc = r["increments_passed_on_end"]
    md.append("\n### B4. Water passed on at the end, the increment of each unit (its passed-on water less its feed's) [L/m], "
              "and the changes between meshes\n\n")
    md.append(table(["Unit", *LEVELS, "F1 − F0", "F2 − F1", "F3 − F2"],
                    [[f"u{k + 1}"] + [val("F@end", inc[lv][k]) for lv in range(4)] +
                     [val("F@end", inc[lv + 1][k] - inc[lv][k]) if None not in (inc[lv + 1][k], inc[lv][k]) else "–"
                      for lv in range(3)] for k in range(9)]))
    m0 = r["m0"]
    h0 = m0["h0"]
    md.append(f"\n### B5. M0: C12's completion, H0 and H5\n\nOutcome {m0['outcome']}, capped {m0['capped']}, process wall "
              f"{m0['wall_s']:.1f} s against the 7,200 s cap; H0 {'passes' if h0['ok'] else 'fails'} (chain balance "
              f"{h0['chain_balance_frac']:.2g} of the rain on the chain, worst {h0['chain_balance_worst_L']:.2g} L/m; transfers worst "
              f"{h0['transfer_worst_L']:.2g} L/m); H5 {'passes' if m0['h5'] else 'fails'}. M0 {'passes' if m0['ok'] else 'fails'}.\n\n")
    tr = {x["unit"]: x for x in h0["transfer"]}
    md.append(table(["Unit", "Unit imbalance [L/m]", "Fill imbalance [L/m]", "Denominator [L/m]", "Balances",
                     "Transfer worst [L/m]", "Source ends matched (missing)"],
                    [[f"u{x['unit']}", f"{x['unit_imb_L']:.2g}", f"{x['fill_imb_L']:.2g}", f"{x['denom_L']:.1f}",
                      "pass" if x["unit_ok"] and x["fill_ok"] else "**fail**",
                      f"{tr[x['unit']]['worst_L']:.2g}" if x["unit"] in tr else "–",
                      f"{tr[x['unit']]['n_ends']} ({tr[x['unit']]['missing_ends']})" if x["unit"] in tr else "–"]
                     for x in h0["units"]]))
    md.append("\n### B6. The cost of every unit of C12, and C12 against C11 (units 1–8)\n\n")
    md.append(table(["Unit", "Wall [s]", "Accepted steps", "Failed attempts (by reason)", "Fallback uses",
                     "Smallest step after a failed attempt [d]", "Landing share"],
                    [[f"u{u['unit']}", f"{u['wall_s']:.1f}", u["steps"],
                      f"{u['failed']} ({', '.join(f'{k} {v}' for k, v in u['failed_by_reason'].items()) or '–'})",
                      u["fallback"], g(u["smallest_after_fail"]), f"{u['landing_share']:.2f}"] for u in m0["units"]]))
    md.append(f"\nSum of the units' wall times: {sum(u['wall_s'] for u in m0['units']):.1f} s.\n")
    c = r["c12_vs_c11_units_1_8"]
    md.append(f"\nC12 against C11, units 1–8, every reading both have: identical within 1e-9 relative: {c['identical_within']}; "
              f"largest relative difference {g(c['largest_rel'])}; readings that differ: {', '.join(c['differ']) or 'none'}.\n")
    return "".join(md)


def main(src, out):
    if os.path.exists(out):
        raise SystemExit(f"{out} exists: a written result is not rewritten")
    md = render(json.load(open(src)))
    open(out, "w").write(md)
    return md


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    main(sys.argv[1], sys.argv[2])
