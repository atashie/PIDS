#!/usr/bin/env python3
"""The chain record's tables (registration 48e5bd2 §3, §4), generated from the run files and the reading JSONs. Reads only.
Usage: chain_record_tables.py OUT_MD"""
import json
import os
import sys

U2 = "/Users/arik/github/PIDS/technologies/infiltration-runoff-model/prototype/unit2d"
sys.path.insert(0, U2)
import chain_read as cr  # noqa: E402

R = os.path.expanduser("~/parflow-runs/unit2d_chain")


def f(x, n=3):
    if x is None:
        return "–"
    return f"{x:.{n}f}" if isinstance(x, float) else str(x)


def table(head, rows):
    return "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]) + "\n"


def main(out):
    if os.path.exists(out):
        raise SystemExit(f"{out} exists")
    md = []
    led = [json.loads(l) for l in open(os.path.join(R, "ledger.jsonl"))]
    # T1: every verification and read run in the ledger
    rows = [[r["name"], r.get("outcome"), f(r["wall_s"], 1), f(r.get("cap_s"), 0), r.get("capped")] for r in led]
    md.append("### T1. The ledger: every verification and read run (process wall time, cap)\n\n")
    md.append(table(["Run", "Outcome", "Wall [s]", "Cap [s]", "Capped"], rows))
    pre = sum(r["wall_s"] for r in led if not r["name"].startswith(("S4_", "C11_")))
    md.append(f"\nSum of process wall times: {sum(r['wall_s'] for r in led):.0f} s of the 25,200 s of Arik's amendment of 2026-12-19 "
              f"(the registration's 18,000 s); {pre:.0f} s before S4.\n")
    # T2: per chain unit and per strip: steps, failures by reason, fallback, smallest after fail, landing share, wall, shares
    md.append("\n### T2. Every verification run, every unit of every chain, and every strip: steps, failed attempts by reason, fallback uses, the smallest step "
              "after a failed attempt, the share of landing steps, the wall time and its shares (assembly / projection / linear / "
              "meters / other, s)\n\n")
    rows = []
    V = os.path.join(R, "verify")
    ver = [os.path.join(V, "regression", x) for x in sorted(os.listdir(os.path.join(V, "regression"))) if os.path.isdir(os.path.join(V, "regression", x))]
    ver += [os.path.join(V, "t1", x) for x in sorted(os.listdir(os.path.join(V, "t1"))) if os.path.isdir(os.path.join(V, "t1", x))]
    ver += [os.path.join(V, "t2", f"u{k}") for k in range(1, 10)] + [os.path.join(V, "t3")]
    for p in ver:
        s = json.load(open(os.path.join(p, "summary.json")))
        c = s["cost"]
        name = os.path.relpath(p, V)
        rows.append(["verify/" + name, "strip" if name == "t3" else "unit", s["outcome"], s["accepted"],
                     ", ".join(f"{a} {b}" for a, b in s["failed_by_reason"].items()) or "–", s["fallback_uses"],
                     f"{s['smallest_step_after_failure']:.2e}" if s["smallest_step_after_failure"] else "–",
                     f(s["landing_steps"] / max(s["accepted"], 1), 2) if "landing_steps" in s else "–", f(s["wall_s"], 1),
                     " / ".join(f(c[x], 0) for x in ("assembly_s", "projection_s", "linear_s", "meters_s", "other_s"))])
    for d in sorted(os.listdir(R)):
        p = os.path.join(R, d)
        if not os.path.isdir(p) or d in ("verify", "smoke"):
            continue
        if os.path.exists(os.path.join(p, "chain.json")) or os.path.exists(os.path.join(p, "u1")):
            for k in range(1, 10):
                sp = os.path.join(p, f"u{k}", "summary.json")
                if not os.path.exists(sp):
                    if os.path.isdir(os.path.join(p, f"u{k}")):
                        rows.append([d, f"u{k}", "not complete (the chain's cap)", "–", "–", "–", "–", "–", "–", "–"])
                    continue
                s = json.load(open(sp))
                c = s["cost"]
                rows.append([d, f"u{k}", s["outcome"], s["accepted"], ", ".join(f"{a} {b}" for a, b in s["failed_by_reason"].items()) or "–",
                             s["fallback_uses"], f"{s['smallest_step_after_failure']:.2e}" if s["smallest_step_after_failure"] else "–",
                             f(s["landing_steps"] / max(s["accepted"], 1), 2), f(s["wall_s"], 1),
                             " / ".join(f(c[x], 0) for x in ("assembly_s", "projection_s", "linear_s", "meters_s", "other_s"))])
        elif os.path.exists(os.path.join(p, "summary.json")):
            s = json.load(open(os.path.join(p, "summary.json")))
            c = s["cost"]
            rows.append([d, "strip", s["outcome"], s["accepted"], ", ".join(f"{a} {b}" for a, b in s["failed_by_reason"].items()) or "–",
                         s["fallback_uses"], f"{s['smallest_step_after_failure']:.2e}" if s["smallest_step_after_failure"] else "–", "–",
                         f(s["wall_s"], 1), " / ".join(f(c[x], 0) for x in ("assembly_s", "projection_s", "linear_s", "meters_s", "other_s"))])
    md.append(table(["Run", "Unit", "Outcome", "Steps", "Failed by reason", "Fallback", "Smallest after fail [d]", "Landing share",
                     "Wall [s]", "Shares [s]"], rows))
    # T3: H0 per run
    md.append("\n### T3. H0 for every read run\n\n")
    rows = []
    for fn in ("read_step5_v3.json", "read_step6_v3.json", "read_step7_loam_v3.json", "read_S4_C4_v3.json"):
        r = json.load(open(os.path.join(R, fn)))
        h = r["strip"]["h0"]
        rows.append([fn.replace("read_", "").replace(".json", "") + " strip", h["ok"], f"{h['domain_L']:.1e} of {h['rain_L']:.0f}",
                     f"{max(u['unit_L'] for u in h['units']):.1e}", f"{max(u['fill_L'] for u in h['units']):.1e}", "–", "–"])
        h = r["chain"]["h0"]
        rows.append([fn.replace("read_", "").replace(".json", "") + " chain", h["ok"], "–", f"{max(u['unit_imb_L'] for u in h['units']):.1e}",
                     f"{max(u['fill_imb_L'] for u in h['units']):.1e}", f"{h['transfer_worst_L']:.1e} ({sum(t['n_ends'] - t['missing_ends'] for t in h['transfer'])} of {sum(t['n_ends'] for t in h['transfer'])} ends)",
                     f"{h['chain_balance_frac']:.1e}"])
    for fn in ("read_step7_C4_v3.json", "read_step8_v3.json", "read_step9_v3.json", "read_step10_h0_v3.json"):
        for name, v in json.load(open(os.path.join(R, fn))).items():
            h = v["h0"]
            rows.append([name, h["ok"], "–", f"{max(u['unit_imb_L'] for u in h['units']):.1e}", f"{max(u['fill_imb_L'] for u in h['units']):.1e}",
                         f"{h['transfer_worst_L']:.1e} ({sum(t['n_ends'] - t['missing_ends'] for t in h['transfer'])} of {sum(t['n_ends'] for t in h['transfer'])} ends)",
                         f"{h['chain_balance_frac']:.1e}"])
    md.append(table(["Run", "H0", "Domain [L/m]", "Largest unit or region [L/m]", "Largest fill [L/m]", "Largest transfer gap [L/m] (matched ends)",
                     "Chain balance / rain"], rows))
    # T4: H2 per case, largest e per observable and the tail screen
    md.append("\n### T4. H2, chain against strip: the largest e = |chain − strip| / mark per observable (its unit), and the tail screen "
              "(max e over units 7–9 against max e over units 3–5)\n\n")
    for fn, case in (("read_step5_v3.json", "clay long"), ("read_step6_v3.json", "loam long"), ("read_step7_loam_v3.json", "loam two-storm"),
                     ("read_S4_C4_v3.json", "clay two-storm")):
        r = json.load(open(os.path.join(R, fn)))
        h2 = r["h2"]
        best = {}
        for k, e in h2["e"].items():
            u, key = k.split(" ", 1)
            if key not in best or e > best[key][0]:
                best[key] = (e, u)
        rows = [[key, f(e), u, (f(h2["tail"][key]["e7_9"]) + " vs " + f(h2["tail"][key]["e3_5"])
                                + ((" first condition" if h2["tail"][key]["e7_9"] <= 2 * h2["tail"][key]["e3_5"] else " second condition only")
                                   if h2["tail"][key]["ok"] else " FAIL")) if key in h2["tail"] else "–"]
                for key, (e, u) in sorted(best.items(), key=lambda kv: -kv[1][0])]
        md.append(f"**{case}**: H2 {'passes' if h2['ok'] else 'FAILS'}\n\n" + table(["Observable", "Largest e", "Where", "Tail screen"], rows) + "\n")
    # T5: per-unit totals, chain and strip, every case at the event's end (gated and reported)
    md.append("\n### T5. Per-unit totals at the event's end, chain / strip [L/m] (gated: F, C + I, passed on, gross X out; reported: C, I, "
              "net X, Xin; bin 6 for the chain only: the strip meters do not record the bins, so §3's reporting is not complete)\n\n")
    for case, sd, cd in (("clay long", "S3_strip_clay_long_F1", "C3_chain_clay_long_F1"), ("loam long", "S1_strip_loam_long_F1", "C1_chain_loam_long_F1"),
                         ("loam two-storm", "S2_strip_loam_two_F1", "C2_chain_loam_two_F1"), ("clay two-storm", "S4_strip_clay_two_F1", "C4_chain_clay_two_F1")):
        su = cr.strip_quantities(os.path.join(R, sd))
        rows = []
        for k in range(9):
            cq = cr.unit_quantities(os.path.join(R, cd, f"u{k + 1}"))
            b6 = json.load(open(os.path.join(R, cd, f"u{k + 1}", "summary.json")))["readings"]["rec"]["bins"][5]
            rows.append([f"u{k + 1}"] + [f"{cq[q]:.2f} / {su[k][q]:.2f}" for q in ("F@end", "CI@end", "passed_on@end", "Xout@end", "C@end", "I@end", "Xnet@end", "Xin@end")]
                        + [f"{b6:.2f}"])
        md.append(f"**{case}**\n\n" + table(["Unit", "F", "C + I", "Passed on", "Gross X out", "C", "I", "Net X", "Xin", "bin 6 (chain)"], rows) + "\n")
    # T6: plane flows of the strips at the event's end
    md.append("\n### T6. The strips' flows across the planes x = 1 … 9 m at the event's end [L/m]: surface; subsurface toward +x, toward −x, net\n\n")
    for case, sd in (("clay long", "S3_strip_clay_long_F1"), ("loam long", "S1_strip_loam_long_F1"), ("loam two-storm", "S2_strip_loam_two_F1"),
                     ("clay two-storm", "S4_strip_clay_two_F1")):
        r = json.load(open(os.path.join(R, sd, "summary.json")))["readings"]["rec"]
        rows = [[f"x = {k} m", f(r["plane_surf"][k], 2), f(r["plane_sub_pos"][k], 4), f(r["plane_sub_neg"][k], 4),
                 f(r["plane_sub_pos"][k] - r["plane_sub_neg"][k], 4)] for k in range(1, 10)]
        md.append(f"**{case}**\n\n" + table(["Plane", "Surface", "Subsurface +x", "Subsurface −x", "Net subsurface"], rows) + "\n")
    # T7: H3 and H4 rows
    h3 = json.load(open(os.path.join(R, "read_h3_v3.json")))
    h4 = json.load(open(os.path.join(R, "read_h4_v3.json")))
    md.append("\n### T7. H3: |F2 − F1|, |F1 − F0| and the mark for every gated reading (failed rows marked)\n\n")
    for soil in ("loam", "clay"):
        rows = [[k, f(v["d21"], 4), f(v["d10"], 4), f(v["mark"], 4), "pass" if v["ok"] else "FAIL"] for k, v in h3[soil]["rows"].items()]
        md.append(f"**{soil}**: H3 {'passes' if h3[soil]['ok'] else 'FAILS'} ({sum(not v['ok'] for v in h3[soil]['rows'].values())} of {len(h3[soil]['rows'])} fail)\n\n"
                  + table(["Reading", "|F2 − F1|", "|F1 − F0|", "Mark", "H3"], rows) + "\n")
    md.append("\n### T8. H4: the largest e (|half step − registered step| / mark; the limit is 0.25)\n\n")
    rows = []
    for soil in ("loam", "clay"):
        e = h4[soil]["e"]
        top = sorted(e.items(), key=lambda kv: -kv[1])[:5]
        rows.append([soil, "passes" if h4[soil]["ok"] else "FAILS", "; ".join(f"{k} {v:.3f}" for k, v in top)])
    md.append(table(["Soil", "H4", "Largest five"], rows))
    h6 = json.load(open(os.path.join(R, "read_h6_v3.json")))
    md.append("\n### T9. H6: the cost runs, each alone, process wall times [s]\n\n")
    md.append(table(["Chain", "Walls", "Median", "Limit", "H6"],
                    [[k, " / ".join(f(w, 1) for w in v["walls"]), f(sorted(v["walls"])[len(v["walls"]) // 2], 1),
                      "600" if "long" in k else "1200", "passes" if v["ok"] else "FAILS"] for k, v in h6.items()]))
    # T11: the actual gated values, strip and chain, all four cases; the H3 and H4 chains
    md.append("\n### T11. The gated values themselves (§3): per unit, F, C + I, the water passed on and gross X out at every reading time "
              "[L/m], S_f max [L/m], psi_b max [m], t95 [d]\n\n")
    RD = {"long": ("storm", "end"), "two": ("s1", "gap", "s2", "end")}
    sets = [("clay long", "long", [("strip S3", "S3_strip_clay_long_F1"), ("chain C3", "C3_chain_clay_long_F1")]),
            ("loam long", "long", [("strip S1", "S1_strip_loam_long_F1"), ("chain C1", "C1_chain_loam_long_F1")]),
            ("loam two-storm", "two", [("strip S2", "S2_strip_loam_two_F1"), ("chain C2", "C2_chain_loam_two_F1")]),
            ("clay two-storm", "two", [("strip S4", "S4_strip_clay_two_F1"), ("chain C4", "C4_chain_clay_two_F1")]),
            ("loam long, H3 and H4 chains", "long", [("C5 F0", "C5_chain_loam_long_F0"), ("C1 F1", "C1_chain_loam_long_F1"),
                                                      ("C6 F2", "C6_chain_loam_long_F2"), ("C9 F1 half step", "C9_chain_loam_long_F1_dt0.5")]),
            ("clay long, H3 and H4 chains", "long", [("C7 F0", "C7_chain_clay_long_F0"), ("C3 F1", "C3_chain_clay_long_F1"),
                                                      ("C8 F2", "C8_chain_clay_long_F2"), ("C10 F1 half step", "C10_chain_clay_long_F1_dt0.5")])]
    for title, storm, runs in sets:
        rd = RD[storm]
        keys = [f"{k}@{t}" for t in rd for k in ("F", "CI", "passed_on", "Xout")]
        rows = []
        for label, d in runs:
            qs = cr.strip_quantities(os.path.join(R, d)) if d.startswith("S") else [cr.unit_quantities(os.path.join(R, d, f"u{k}")) for k in range(1, 10)]
            for k, q in enumerate(qs):
                rows.append([label, f"u{k + 1}"] + [f(q.get(x), 3) for x in keys] + [f(q.get("Sf_max"), 3), f(q.get("psi_b_max"), 5), f(q.get("t95"), 5)])
        md.append(f"**{title}**\n\n" + table(["Run", "Unit"] + keys + ["S_f max", "psi_b max", "t95"], rows) + "\n")
    # T12: the outlet's values
    md.append("\n### T12. The outlet (§3): the outflow at every reading time [L/m], its peak [L/d per m], and t10, t50, t90 [d], each run "
              "against its own final outflow and, for a chain, against its comparator's final as the gates read it\n\n")
    rows = []
    for title, storm, runs in sets:
        comp = {"clay long": "S3_strip_clay_long_F1", "loam long": "S1_strip_loam_long_F1", "loam two-storm": "S2_strip_loam_two_F1",
                "clay two-storm": "S4_strip_clay_two_F1", "loam long, H3 and H4 chains": None, "clay long, H3 and H4 chains": None}[title]
        for label, d in runs:
            if d.startswith("S"):
                e = cr.strip_end(os.path.join(R, d))
                rows.append([title, label, "own"] + [f(e.get(f"outlet@{t}"), 3) for t in RD[storm]] + ["–"] * (4 - len(RD[storm]))
                            + [f(e["peak"], 3), f(e["t10"], 5), f(e["t50"], 5), f(e["t90"], 5)])
                continue
            own = cr.unit_end(os.path.join(R, d, "u9"))
            rows.append([title, label, "own"] + [f(own.get(f"outlet@{t}"), 3) for t in RD[storm]] + ["–"] * (4 - len(RD[storm]))
                        + [f(own["peak"], 3), f(own["t10"], 5), f(own["t50"], 5), f(own["t90"], 5)])
            if comp:
                ref = cr.strip_end(os.path.join(R, comp))["final_L"]
                e = cr.unit_end(os.path.join(R, d, "u9"), ref_final_L=ref)
                rows.append([title, label, "the strip's final (H2)"] + ["–"] * 4 + ["–", f(e["t10"], 5), f(e["t50"], 5), f(e["t90"], 5)])
            else:
                # only the comparisons a gate makes (Codex's second read): F0 and F1 against F2's final (H3); the half step
                # against F1's final (H4); F2 is H3's comparator itself (its own row)
                loam = "loam" in title
                run = label.split()[0]                               # the whole run name: "C10" is not "C1"
                if run in ("C5", "C7", "C1", "C3"):
                    gate, cd = "F2's final (H3)", ("C6_chain_loam_long_F2" if loam else "C8_chain_clay_long_F2")
                elif run in ("C9", "C10"):
                    gate, cd = "F1's final (H4)", ("C1_chain_loam_long_F1" if loam else "C3_chain_clay_long_F1")
                else:
                    continue
                ref = cr.unit_end(os.path.join(R, cd, "u9"))["final_L"]
                e = cr.unit_end(os.path.join(R, d, "u9"), ref_final_L=ref)
                rows.append([title, label, gate] + ["–"] * 4 + ["–", f(e["t10"], 5), f(e["t50"], 5), f(e["t90"], 5)])
    md.append(table(["Case", "Run", "Crossings against", "Outflow 1", "Outflow 2", "Outflow 3", "Outflow 4", "Peak", "t10", "t50", "t90"], rows))
    md.append("\nOutflow 1–4 are at the case's reading times in order: long storm 0.6 and 0.9 d; two-storm 0.3, 0.5, 0.8 and 1.1 d.\n")
    c11 = json.load(open(os.path.join(R, "read_c11_v3.json")))
    md.append("\n### T10. C11, the one diagnosis round (the loam long chain at F3; capped in unit 9): H3's failed readings at F0 / F1 / F2 / F3\n\n")
    rows = []
    for k, v in c11["rows"].items():
        if not v["failed_h3"]:
            continue
        if v["d32"] is None:
            rows.append([k, "–", f(v["d10"], 4), f(v["d21"], 4), "not reached (capped)", "–"])
        else:
            rows.append([k, " / ".join(f(x, 4) for x in v["levels"]), f(v["d10"], 4), f(v["d21"], 4), f(v["d32"], 4),
                         "shrinks" if v["shrinks"] else "grows"])
    md.append(table(["Reading", "F0 / F1 / F2 / F3", "|F1 − F0|", "|F2 − F1|", "|F3 − F2|", "At F3"], rows))
    open(out, "w").write("\n".join(md))
    print("written", out)


if __name__ == "__main__":
    main(sys.argv[1])
