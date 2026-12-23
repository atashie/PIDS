#!/usr/bin/env python3
"""The sloped test's record tables (registration 68de303 §3, §4), rendered from the final reading (read_slope.py's JSON),
the ledger and J1's verdicts (verify_slope/check.py's JSON with both tolerance sets). Reads only; the J2 values beside each
e are recomputed from the run folders by chain_read, as the reader does. Writes Markdown, never over a file that exists.
Usage: slope_record_tables.py FINAL_JSON LEDGER J1_JSON OUT_MD"""
import json
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import chain_gates as cg  # noqa: E402
import chain_read as cr  # noqa: E402

TIMES = ("t95", "t10", "t50", "t90")


def f(x, n=3):
    if x is None:
        return "–"
    if isinstance(x, bool):
        return "pass" if x else "**fail**"
    if isinstance(x, float):
        return f"{x:.{n}f}" if abs(x) >= 10 ** -n or x == 0.0 else f"{x:.2g}"
    return str(x)


def g(x):
    return "–" if x is None else f"{x:.2g}"


def table(head, rows):
    return "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] +
                     ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]) + "\n"


def value(key, v):
    """A J2 value by its whole label ("u1 t95", "u4 F@end", "end t10"): a null time is "not reached", a null volume "null"."""
    if v is None:
        return "not reached" if key.split(" ")[-1].split("@")[0] in TIMES else "null"
    if v == "missing":
        return "missing"
    return f"{v:.5f}" if key.split(" ")[-1] in TIMES else f"{v:.3f}"


def tail_rows(cell, e, conds):
    rows = []
    for key, c in conds.items():
        es = [e[f"u{u} {key}"] for u in range(1, 10)]
        rows.append([cell, key, f"{max(es[6:9]):.3f}", f"{max(es[2:5]):.3f}", f"{max(es[2:9]):.3f}", c])
    return rows


def _readings(storm):
    return ("storm", "end") if storm == "long" else ("s1", "gap", "s2", "end")


def render(final, led, j1):
    cells = final["cells"]
    md = []
    md.append("### T1. The ledger: every verification and read run (process wall time, cap, outcome)\n\n")
    md.append(table(["Run", "Kind", "Wall [s]", "Cap [s]", "Capped", "Outcome", "Approval over 3,600 s"],
                    [[r["name"], r.get("kind"), f"{r.get('wall_s', 0.0):.0f}", f"{r.get('cap_s', 0.0):.0f}", r.get("capped"),
                      r.get("outcome"), r.get("approved_over_3600", "")] for r in led]))
    v = sum(r.get("wall_s", 0.0) for r in led if r.get("kind") == "verify")
    rd = sum(r.get("wall_s", 0.0) for r in led if r.get("kind") == "read")
    md.append(f"\nVerification: {v:.0f} s of 7,200 s. Read runs: {rd:.0f} s of 36,000 s.\n")
    md.append("\n### T2. J1 item by item, as first registered and as amended (§11)\n\n")
    rows = [["(a) regression", f(j1["a_regression"]["ok"]), f(j1["a_regression"]["ok"])],
            ["(b) the suite and V1-V7", f(j1["b_v1_v7"]["ok"]), f(j1["b_v1_v7"]["ok"])]]
    for item, key in (("(d) rest", "d_rest"), ("(f) mirror", "f_mirror"), ("(g) relaxation", "g_relax")):
        for n in j1["registered"][key]:
            rows.append([f"{item} {n}", f(j1["registered"][key][n]["ok"]), f(j1["amended"][key][n]["ok"])])
    rows += [[f"(i) {n}", f(x["ok"]), f(x["ok"])] for n, x in j1["i_t1"].items()]
    rows.append(["**J1**", f(j1["registered"]["J1_passes"]), f(j1["amended"]["J1_passes"])])
    md.append(table(["Item", "As first registered", "As amended"], rows))
    md.append("\n### T3. The outcome of every cell (first row that applies), and per soil and slope\n\n")
    rows = []
    for c, r in cells.items():
        fl = r["flags"]
        rows.append([c, r["soil"], r["slope"], r["storm"], f(r["strip"].get("j0", {}).get("ok")), f(r["strip"].get("j5")),
                     f(r["chain"].get("j0", {}).get("ok")), f(r["chain"].get("j5")), f(fl["complete"]), f(fl["j2"]),
                     "–" if fl["j3"] is None else f(fl["j3"]), "–" if fl["j4"] is None else f(fl["j4"]),
                     f"{f(fl['j6'])} ({f(r['chain'].get('wall_s'), 0)} s)", f"**{r['outcome']}**"])
    md.append(table(["Cell", "Soil", "S", "Storm", "J0 strip", "J5 strip", "J0 chain", "J5 chain", "Runs complete", "J2", "J3",
                     "J4", "J6 (chain wall)", "Outcome"], rows))
    md.append("\n" + "\n".join(f"- {k}: **{v}**" for k, v in final["by_soil_and_slope"].items()) + "\n")
    md.append("\n### T4. J0 of every read run [L/m; the chain balance as a fraction of the rain]\n\n")
    rows = []
    for c, r in cells.items():
        s = r["strip"]
        if s.get("exists"):
            h = s["j0"]
            rows.append([c, os.path.basename(s["dir"]), f(h.get("ok")), g(h.get("domain_L")), g(1e-3 * h["rain_L"]) if "rain_L" in h else "–",
                         g(max(u["unit_L"] for u in h["units"])) if h.get("units") else "–",
                         g(max(u["fill_L"] for u in h["units"])) if h.get("units") else "–", "–", "–"])
        for ch in [r["chain"]] + list(r.get("screens", {}).values()):
            if ch.get("exists"):
                h = ch["j0"]
                rows.append([c, os.path.basename(ch["dir"]), f(h.get("ok")), "–", "–",
                             g(max(u["unit_imb_L"] for u in h["units"])) if h.get("units") else "–",
                             g(max(u["fill_imb_L"] for u in h["units"])) if h.get("units") else "–",
                             g(h.get("chain_balance_frac")), g(h.get("transfer_worst_L"))])
    md.append(table(["Cell", "Run", "J0", "Strip domain", "Its limit", "Worst unit (region)", "Worst fill", "Chain balance",
                     "Worst transfer"], rows))
    md.append("\n### T5. J2: every gated reading, chain and strip, e = |chain − strip| / mark (over the mark: e > 1)\n\n")
    rows, notes = [], []
    for c, r in cells.items():
        if r["j2"] is None:
            notes.append(f"- {c}: not read ({r['outcome']}: its strip or chain is missing, capped, or fails J0 or J5)")
            continue
        sd, cd = r["strip"]["dir"], r["chain"]["dir"]
        su, se = cr.strip_quantities(sd), cr.strip_end(sd)
        cu = [cr.unit_quantities(os.path.join(cd, f"u{k}")) for k in range(1, 10)]
        ce = cr.unit_end(os.path.join(cd, "u9"), ref_final_L=se["final_L"])
        for lab, e in r["j2"]["e"].items():
            where, key = lab.split(" ", 1)
            a, b = (ce.get(key, "missing"), se.get(key, "missing")) if where == "end" else \
                (cu[int(where[1:]) - 1].get(key, "missing"), su[int(where[1:]) - 1].get(key, "missing"))
            rows.append([c, lab, value(lab, a), value(lab, b), f"{e:.3f}", "**over**" if e > 1.0 else ""])
    md.append("\n".join(notes) + ("\n\n" if notes else ""))
    md.append(table(["Cell", "Reading", "Chain", "Strip", "e", "Over"], rows))
    md.append("\n### T6. The tail screen per observable: max e of units 7–9, of units 3–5, of units 3–9, and the condition it "
              "passes by (first: 7–9 ≤ 2 × 3–5; second: every e of 3–9 ≤ 0.25)\n\n")
    rows = []
    for c, r in cells.items():
        if r["j2"] is not None:
            rows += tail_rows(c, r["j2"]["e"], r["j2"]["tail_conditions"])
    md.append(table(["Cell", "Observable", "Max e 7–9", "Max e 3–5", "Max e 3–9", "Condition"], rows))
    md.append("\n### T7. The screens of the 10 % cells: J3 (e against the F2 chain's mark, limit 1) and J4 (e against the "
              "registered step's mark, limit 0.25), every reading\n\n")
    rows = []
    for c, r in cells.items():
        for gate in ("j3", "j4"):
            if r.get(gate):
                rows += [[c, gate.upper(), lab, f"{e:.3f}"] for lab, e in r[gate]["e"].items()]
    md.append(table(["Cell", "Gate", "Reading", "e"], rows))
    md.append("\n### T8. The strips' planes: subsurface flow by the event's end [L/m; + is downslope]\n\n")
    rows = []
    for c, r in cells.items():
        if r.get("reported"):
            rows += [[c, p["plane"], f"{p['gross_pos_L']:.3f}", f"{p['gross_neg_L']:.3f}", f"{p['net_L']:.3f}"] for p in r["reported"]["planes"]]
    md.append(table(["Cell", "Plane (x m)", "Gross +x", "Gross −x", "Net"], rows))
    md.append("\n### T9. Per unit: the change of soil water (pore and specific storage) over the event, strip and chain, "
              "and bin 6 of the chain [L/m] (the strip does not meter bins)\n\n")
    rows = []
    for c, r in cells.items():
        if r.get("reported"):
            sw = r["reported"]["soil_water_change_L"]
            rows += [[c, f"u{k + 1}", f"{sw['strip'][k]:.3f}", f"{sw['chain'][k]:.3f}", f"{sw['strip'][k] - sw['chain'][k]:.3f}",
                      f"{r['reported']['bin6_chain_L'][k]:.3f}"] for k in range(9)]
    md.append(table(["Cell", "Unit", "Strip", "Chain", "Strip − chain", "Bin 6 (chain)"], rows))
    md.append("\n### T10. The chain against the level chain of the archive (same soil, mesh and storm): chain − archive in "
              "every gated reading (the end's crossings against the cell's strip final)\n\n")
    rows = []
    for c, r in cells.items():
        la = (r.get("reported") or {}).get("level_archive")
        if la:
            rows += [[c, la["name"], lab, "–" if d is None else f"{d:.4f}"] for lab, d in la["difference"].items()]
    md.append(table(["Cell", "Archive chain", "Reading", "Chain − archive"], rows))
    md.append("\n### T11. Costs: every strip, and every unit of every chain (process wall of the run; failed attempts by "
              "reason; fallback uses; the smallest step after a failed attempt; the share of landing steps)\n\n")
    rows = []
    for c, r in cells.items():
        s = r["strip"]
        if s.get("exists"):
            rows.append([c, os.path.basename(s["dir"]), "strip", f"{s['wall_s']:.0f}", s["steps"],
                         f"{s['failed']} {s['failed_by_reason'] or ''}", s["fallback"], g(s["smallest_after_fail"]), f(s["landing_share"], 2)])
        for ch in [r["chain"]] + list(r.get("screens", {}).values()):
            if ch.get("exists"):
                rows.append([c, os.path.basename(ch["dir"]), "chain", f"{ch['wall_s']:.0f}", "", "", "", "", ""])
                rows += [["", "", f"u{u['unit']}", f"{u['wall_s']:.0f}", u["steps"], f"{u['failed']} {u['failed_by_reason'] or ''}",
                          u["fallback"], g(u["smallest_after_fail"]), f(u["landing_share"], 2)] for u in ch["units"]]
    md.append(table(["Cell", "Run", "Part", "Wall [s]", "Steps", "Failed (by reason)", "Fallback uses",
                     "Smallest step after a failure [d]", "Landing share"], rows))
    return "".join(md)


def main(final_json, ledger, j1_json, out):
    if os.path.exists(out):
        raise SystemExit(f"{out} exists: a written result is not rewritten")
    md = render(json.load(open(final_json)), [json.loads(l) for l in open(ledger)], json.load(open(j1_json)))
    open(out, "w").write(md)
    return md


if __name__ == "__main__":
    if len(sys.argv) != 5:
        raise SystemExit(__doc__)
    main(*sys.argv[1:5])
