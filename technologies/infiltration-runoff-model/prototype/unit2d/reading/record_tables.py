#!/usr/bin/env python3
"""The record's tables (registration 5df0baf §3, §4; build addendum §9.12 item 6, §9.14 ruling 10, §9.19), generated from the
run files and the reading JSONs so that no number is typed by hand. Writes a Markdown file of tables and a JSON of the
readings computed here (G1b at F2; part R by the record's rule). Reads only.
Usage: record_tables.py OUT_MD OUT_JSON"""
import csv
import glob
import json
import os
import statistics
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import read_n as rn  # noqa: E402

CASES_DIR = os.path.join(rn.UNIT2D, "..", "..", "parflow", "cases")
sys.path.insert(0, CASES_DIR)
import unitmesh_marks as mm  # noqa: E402

N = rn.N
U2 = os.path.expanduser("~/parflow-runs/unit2d")
REC = os.path.expanduser("~/parflow-runs/unitmesh/M/m_record.json")
F, G = rn.F, rn.G


def f(x, n=2):
    return "–" if x is None else (f"{x:.{n}f}" if isinstance(x, float) else str(x))


def table(head, rows):
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out) + "\n"


def summ(name):
    p = os.path.join(N, name, "summary.json")
    return json.load(open(p)) if os.path.exists(p) else None


def cap_wall(name):
    p = os.path.join(N, name, "cap.json")
    return json.load(open(p))["wall_s"] if os.path.exists(p) else None


def main(out_md, out_json):
    for p in (out_md, out_json):
        if os.path.exists(p):
            raise SystemExit(f"{p} exists: a written result is not rewritten")
    first = json.load(open(os.path.join(N, "read_first_v2.json")))     # the readers' second form (Codex's record read)
    n911 = json.load(open(os.path.join(N, "read_n9_n11_v2.json")))
    g2 = json.load(open(os.path.join(N, "read_g2_v2.json")))
    two = json.load(open(os.path.join(N, "two_storm.json")))
    rec = json.load(open(REC))["series"]
    md, extra = [], {}

    # ---- T1: every read run --------------------------------------------------------------------------------------------
    rows = []
    for p in sorted(glob.glob(os.path.join(N, "*", "summary.json"))):
        name = os.path.basename(os.path.dirname(p))
        s = json.load(open(p))
        c = s["cost"]
        g0 = rn.g0(s)
        adm = s["admissibility"]
        reasons = ", ".join(f"{k} {v}" for k, v in s["failed_by_reason"].items()) or "–"
        rows.append([name, s["outcome"], f"{s['accepted']} / {s['failed']}", reasons, s["fallback_uses"],
                     f"{s['smallest_step_after_failure']:.3e}" if s["smallest_step_after_failure"] else "–",
                     f"{g0['unit']:.1e}", f"{(g0['fill'] or 0):.1e}", f"{g0['runon_gap']:.1e}", "yes" if g0["ok"] else "NO",
                     f"{cap_wall(name):.1f}", f"{c['assembly_s']:.0f} / {c['projection_s']:.0f} / {c['linear_s']:.0f} / {c['meters_s']:.0f} / {c['other_s']:.0f}",
                     f"[{adm['S_min']['value']:.4f}, {adm['S_max']['value']:.6f}]", f"{adm['undershoot']['value']:.1e}",
                     f"{s['deep_dp_max']['value']:.4f} ({s['deep_dp_max']['cell_depth_m']:.2f} m, {s['deep_dp_max']['t']:.3f} d)",
                     s["nonfinite_trial_points"]])
    md.append("### T1. Every read run\n\nOutcome; accepted steps / failed attempts; failed attempts by reason; fallback uses; the smallest step after a failed "
              "attempt [d]; G0: the unit's and the fill's largest cumulative imbalance and the largest run-on gap [L/m], and "
              "whether G0 passes (limit: 0.1 % of rain plus run-on for the balances, 0.01 L/m for the run-on); the process wall "
              "time [s] (`cap.json`); the cost counters [s]: assembly / projection / linear solves / meters / other; S's range; "
              "the largest fall of p below its start [m]; the largest |p − p_start| in the cells deeper than 1.53 m [m] (its cell's "
              "depth and the time); non-finite trial points.\n\n")
    md.append(table(["Run", "Outcome", "Steps / failed", "Failed by reason", "Fallback", "Smallest after fail [d]", "Unit imb.", "Fill imb.", "Run-on gap",
                     "G0", "Wall", "Asm / proj / lin / met / other", "S range", "Undershoot", "Deep change", "Non-finite"], rows))
    extra["runs"] = len(rows)

    # ---- T2: G1 per row ------------------------------------------------------------------------------------------------
    md.append("\n### T2. G1 on the F family (event end and storm end; levels F0, F1, F2, F3)\n\n")
    for row in ("N1", "N2", "N3", "N5", "N6", "N7"):
        g1 = first["rows"][row]["g1"]
        rows = []
        for q, r in g1.items():
            lv = r["levels"]
            d = [None if (a is None or b is None) else b - a for a, b in zip(lv[:-1], lv[1:])]
            rows.append([q, " / ".join(f(v, 3 if not q.startswith(("t95", "psi")) else 4) for v in lv),
                         " / ".join(f(v, 3 if not q.startswith(("t95", "psi")) else 4) for v in d), f(r["mark"], 3), r["reading"],
                         "–" if r["qualifies_from"] is None else F[r["qualifies_from"]], f(r.get("estimate"), 3)])
        soil, cons, storm, fed = rn.CASES[row]
        md.append(f"**{row}** ({soil} {'UNIT-0' if cons == 'unit0' else 'UNIT'} {storm} storm {'fed' if fed else 'unfed'})\n\n")
        md.append(table(["Quantity", "F0 / F1 / F2 / F3", "Changes per halving", "Mark", "Reading", "Qualifies from", "Estimate"], rows))
        md.append("\n")

    # ---- T3: corner reading (S2) ---------------------------------------------------------------------------------------
    md.append("\n### T3. The corner reading (§9.19 S2), event end\n\n")
    rows = []
    for row in ("N1", "N2", "N5", "N6"):
        for fam in ("F@end", "G@end"):
            for q in ("bin6", "Xin", "C", "Xnet"):
                x = first["rows"][row]["corner"][fam][q]
                rows.append([row, fam[0], q, " / ".join(f(v) for v in x["levels"]), " / ".join(f(v) for v in x["changes"]),
                             " / ".join(f(v) for v in x["ratios"]), ", ".join(b or "–" for b in x["behaviour"])])
    md.append(table(["Row", "Family", "Quantity", "Levels", "Changes", "Ratios", "Behaviour (S2)"], rows))

    # ---- T4: §9.12 item 6, N1 and N2 beside ParFlow's three series ------------------------------------------------------
    md.append("\n### T4. bin 6, Xin, C and F at the event's end, per level and family (§9.12 item 6) [L/m]\n\n")
    rows = []
    for row in ("N1", "N2"):
        for fam, lv in (("F", F), ("G", G)):
            for m in lv:
                s = summ(rn.tag(row, m))["readings"]["rec"]
                rows.append([f"in-house {row}", m, f(s["bins"][5]), f(s["Xin"]), f(s["C"]), f(s["C"] + s["Xin"])])
    for key, lab in (("1 diagonal fed", "ParFlow fed diagonal (1,1)…(8,8)"), ("4 depth only (reported)", "ParFlow fed depth-only (1,1)…(1,8)"),
                     ("5 across only (reported)", "ParFlow fed across-only (1,1)…(8,1)"), ("3 diagonal unfed", "ParFlow unfed diagonal (1,1)…(8,8)")):
        sr = rec[key]
        for i in range(4):
            c, xo, xn, b6 = (sr[k]["values"][i] for k in ("C@end", "Xout@end", "Xnet@end", "bin06@end"))
            rows.append([lab, i, f(b6), f(xo - xn), f(c), f(c + xo - xn)])
    md.append(table(["Series", "Level", "bin 6", "Xin", "C", "F = C + Xin"], rows))

    # ---- T5: floors -----------------------------------------------------------------------------------------------------
    md.append("\n### T5. Floors (N9): the largest floor as a fraction of its quarter mark, per case and level\n\n")
    rows = []
    for level in ("F2", "F1"):
        for k, v in n911[level]["floors"].items():
            fr = [(q["floor"] / q["quarter"], n) for n, q in v["quantities"].items() if q.get("floor") is not None]
            w = max(fr) if fr else (None, None)
            rows.append([f"{level} set", k, v["all_ok"], f(w[0], 3), w[1]])
    md.append(table(["Set", "Case @ level", "All under a quarter", "Largest floor / quarter mark", "Quantity"], rows))

    # ---- T6: G1b at F2 (for the record) and at W_tot -------------------------------------------------------------------
    md.append("\n### T6. G1b: the G family's value against F's\n\n")
    rows = []
    g1b_f2 = {}
    for row in ("N1", "N2", "N5", "N6"):
        vals_g = {n: first["rows"][row]["g_family"][n]["levels"] for n in first["rows"][row]["g1"]}
        g1b_f2[row] = rn.g1b(first["rows"][row]["g1"], vals_g, 2)
        for lab, res in (("F2", g1b_f2[row]), ("W_tot = F1", first["rows"][row]["g1b_at_Wtot"])):
            bad = [f"{n} ({v.get('why') or f(v.get('diff'), 3)})" for n, v in res.items() if not v["ok"]]
            rows.append([row, lab, f"{sum(v['ok'] for v in res.values())} of {len(res)}", "; ".join(bad) or "–"])
    extra["g1b_at_F2"] = g1b_f2
    md.append(table(["Row", "F's value at", "Pass", "Failing (why or difference)"], rows))

    # ---- T7: G2 ---------------------------------------------------------------------------------------------------------
    md.append("\n### T7. G2 (as amended, §9.12)\n\n")
    rows = [[r["case"], r["quantity"], f(r["parflow"], 4), r["parflow_reading"], f(r["inhouse"], 4), r["inhouse_how"],
             f(r["diff"], 4), r["mark"], "yes" if r["ok"] else "NO", f(r["at_Wtot"], 4), f(r["diff_at_Wtot"], 4),
             "yes" if r["ok_at_Wtot"] else "NO"] for r in g2]
    md.append(table(["Case", "Quantity", "ParFlow", "ParFlow's reading", "In-house limit", "How", "Difference", "Mark", "Within",
                     "In-house at F1", "Difference", "Within"], rows))
    # reference not established: in-house values beside ParFlow's (the registration's table, §9.12 item 1)
    def pf_cell(series_key, q):
        x = rec[series_key][q]
        e = (x.get("estimate") or {})
        est = "" if e.get("q_star") is None else f"; estimate {e['q_star']:.2f}" + ("" if e.get("uncertainty") is None else f" ± {e['uncertainty']:.2f}")
        return f"{' / '.join(f(v) for v in x['values'])} ({x['reading']}{est})"
    PATH = "removed from G2: depends on the refinement path in ParFlow (§9.12)"
    rows = []
    for row, q, lab, sk, why in (
            ("N1", "C@end", "loam fed C", "1 diagonal fed", PATH), ("N1", "Xnet@end", "loam fed net X", "1 diagonal fed", PATH),
            ("N2", "I@end", "loam unfed I", "3 diagonal unfed", PATH),
            ("N1", "I@end", "loam fed I", "1 diagonal fed", "registered: not established"),
            ("N1", "t95", "loam fed t95", "1 diagonal fed", "registered: not established"),
            ("N2", "Q@end", "loam unfed Q", "3 diagonal unfed", "registered: not established"),
            ("N2", "C@end", "loam unfed C", "3 diagonal unfed", "registered: not established"),
            ("N2", "Xnet@end", "loam unfed net X", "3 diagonal unfed", "registered: not established"),
            ("N3", "I@end", "loam UNIT-0 I", "6 UNIT-0 depth (reported)", "registered: not established; part R in T10"),
            ("N3", "Q@end", "loam UNIT-0 Q", "6 UNIT-0 depth (reported)", "registered: not established; part R in T10"),
            ("N6", "CI@end", "clay unfed C + I", "9 clay unfed", "registered: three levels, no floor measured"),
            ("N6", "Q@end", "clay unfed Q", "9 clay unfed", "registered: three levels, no floor measured"),
            ("N5", "C@end", "clay fed C", "9 clay fed", "registered: two levels"),
            ("N5", "I@end", "clay fed I", "9 clay fed", "registered: two levels"),
            ("N5", "CI@end", "clay fed C + I", "9 clay fed", "registered: two levels"),
            ("N5", "Q@end", "clay fed Q", "9 clay fed", "registered: two levels")):
        r = first["rows"][row]["g1"][q]
        qp = "t_Sf_28.57" if q == "t95" else q
        rows.append([lab, " / ".join(f(v, 3) for v in r["levels"]), r["reading"], f(r.get("estimate"), 3), pf_cell(sk, qp), why])
    md.append("\n**The quantities whose ParFlow reference is not established, and the three rows removed from G2** (in-house F0 / F1 / F2 / F3; ParFlow's series as the record reads them, from `m_record.json`: diagonal (1,1)…(8,8), UNIT-0 depth (1,1)…(1,8), clay (1,1)…)\n\n")
    md.append(table(["Quantity", "In-house F0 / F1 / F2 / F3", "In-house reading", "In-house estimate", "ParFlow (reading; estimate)", "Why no gate"], rows))

    # ---- T8: G4 ---------------------------------------------------------------------------------------------------------
    md.append("\n### T8. G4 (N10): ε, ε/2, ε/4\n\n")
    rows = []
    for level in ("F2", "F1"):
        for k, v in n911[level]["g4"].items():
            if "quantities" not in v:
                rows.append([f"{level} set", k, "–", v.get("why"), "", "", ""])
                continue
            bad = [n for n, q in v["quantities"].items() if not q["ok"]]
            q = v["quantities"]["I@end"]
            rows.append([f"{level} set", k, "pass" if v["all_ok"] else "FAIL", ", ".join(bad) or "–",
                         f"{q['eps']:.4f} / {q['eps2']:.4f} / {q['eps4']:.4f}", f"{q['d1']:+.4f} / {q['d2']:+.4f}", f"{q['rho']:.2f}"])
    md.append(table(["Set", "Case @ level", "G4", "Failing quantities", "I at the end: ε / ε/2 / ε/4", "d1 / d2", "ρ"], rows))
    # ε against failures, fallback and wall (reviewer's point 2)
    rows = []
    for row, soil, fed in (("N5", "clay", "fed"), ("N6", "clay", "unfed")):
        for lv in ("F1", "F2", "F3"):
            for e, suf in (("ε", ""), ("ε/2", "_eps2.5e-4"), ("ε/4", "_eps1.25e-4")):
                s = summ(f"{row}_{soil}_unit_long_{fed}_{lv}{suf}")
                if s:
                    rows.append([row, lv, e, s["accepted"], s["failed"], s["fallback_uses"], f(s["wall_s"], 0),
                                 f(s["smallest_step_after_failure"], 9)])
    md.append("\n**Clay: failed attempts, fallback uses and wall time against ε** (wall: `summary.json`, shared machine)\n\n")
    md.append(table(["Row", "Level", "Width", "Accepted", "Failed", "Fallback uses", "Wall [s]", "Smallest step after a failure [d]"], rows))

    # ---- T9: G5 ---------------------------------------------------------------------------------------------------------
    md.append("\n### T9. G5 (N11): process wall times from `cap.json` (process start to exit), and the in-process times\n\n")
    rows = []
    for level in ("F2", "F1"):
        for row, v in n911[level]["g5"].items():
            inproc = [summ(rn.tag(row, level) + f"_cost{k}")["wall_s"] for k in (1, 2, 3) if summ(rn.tag(row, level) + f"_cost{k}")]
            rows.append([level, row, " / ".join(f(w) for w in v["walls"]), f(v["median"]), " / ".join(f(w) for w in inproc),
                         f(v["limit"], 0), "pass" if v["ok"] else "FAIL"])
    md.append(table(["Level", "Row", "Process walls [s]", "Median", "In-process walls [s]", "Limit", "G5"], rows))

    # ---- T10: part R ------------------------------------------------------------------------------------------------------
    import unitmesh_record as umr
    umr.OUT = os.path.join(U2, "partR")
    pr = {t: umr.quantities(t) for t in sorted(os.listdir(umr.OUT)) if os.path.isdir(os.path.join(umr.OUT, t))}
    extra["partR"] = {t: (v.get("q") if v else None) for t, v in pr.items()}
    md.append("\n### T10. Part R (ParFlow 3.15.0, K2, information): depth-only series by the record's rule\n\n")
    rows = []
    def series_read(vals, label, inh_f3, inh_w):
        mk = mm.mark_L([v for v in vals if v is not None][-1])
        st = mm.statement(vals, mk, None)
        e = mm.estimate(vals, mk)
        return [label, " / ".join(f(v) for v in vals), f(mk, 3), st["reading"], f(e["q_star"], 3), f(inh_f3, 3), f(inh_w, 3)]
    fed_c = rec["4 depth only (reported)"]["C@end"]["values"][2:] + [pr["unit_loam_long_fed_l1x16_K2"]["q"]["C@end"],
                                                                      pr["unit_loam_long_fed_l1x32_K2"]["q"]["C@end"]]
    n1 = first["rows"]["N1"]["g1"]["C@end"]["levels"]
    rows.append(series_read(fed_c, "loam fed C, depth-only (1,4) (1,8) (1,16) (1,32)", n1[3], n1[1]))
    ud = [rec["3 diagonal unfed"]["C@end"]["values"][0], pr["unit_loam_long_unfed_l1x16_K2"]["q"]["C@end"],
          pr["unit_loam_long_unfed_l1x32_K2"]["q"]["C@end"]]
    n2 = first["rows"]["N2"]["g1"]["C@end"]["levels"]
    rows.append(["loam unfed C, (1,1) (1,16) (1,32)", " / ".join(f(v) for v in ud), "–", "not a series of halvings; reported", "–", f(n2[3], 3), f(n2[1], 3)])
    u0 = rec["6 UNIT-0 depth (reported)"]["I@end"]["values"] + [pr[f"unit0_loam_long_unfed_l1x{k}_K2"]["q"]["I@end"] for k in (16, 32, 64)]
    n3 = first["rows"]["N3"]["g1"]["I@end"]["levels"]
    rows.append(series_read(u0[3:], "loam UNIT-0 I, depth-only (1,8) (1,16) (1,32) (1,64)", n3[3], n3[1]))
    q0 = rec["6 UNIT-0 depth (reported)"]["Q@end"]["values"][3:] + [pr[f"unit0_loam_long_unfed_l1x{k}_K2"]["q"]["Q@end"] for k in (16, 32, 64)]
    n3q = first["rows"]["N3"]["g1"]["Q@end"]["levels"]
    rows.append(series_read(q0, "loam UNIT-0 Q, depth-only (1,8) (1,16) (1,32) (1,64)", n3q[3], n3q[1]))
    md.append(table(["ParFlow series", "Values", "Mark", "Reading", "Estimate", "In-house F3", "In-house F1"], rows))
    rows = [[t, f(v["q"].get("C@end")), f(v["q"].get("I@end")), f(v["q"].get("Q@end")), f(v["q"].get("bin06@end")),
             f((v["q"].get("Xout@end") or 0) - (v["q"].get("Xnet@end") or 0)) if "Xout@end" in v["q"] else "–", v["wall_s"]]
            for t, v in pr.items() if v and v.get("q")]
    md.append("\n" + table(["Part R run", "C", "I", "Q", "bin 6", "Xin", "Wall [s]"], rows))

    # ---- T11: two-storm ---------------------------------------------------------------------------------------------------
    md.append("\n### T11. The two-storm rows (N4, N8): Q2a and Q3a by the record's code; volumes at each storm's end and the event's end\n\n")
    rows = []
    for row in ("N4", "N8"):
        for m, v in two[row]["levels"].items():
            r = v["q3a_rates"]
            rows.append([row, m, f(v["q2a_gap_L"], 3), f(100 * v["q2a_gap_frac_full"], 2),
                         " / ".join(f(r["s1"][k], 4) for k in ("0.1", "0.2", "0.3")), " / ".join(f(r["s2"][k], 4) for k in ("0.1", "0.2", "0.3")),
                         " / ".join(f(100 * x, 1) for x in v["q3a_rel_diffs"]), f(v["wall_s"], 0)])
    md.append(table(["Row", "Level", "Q2a gap [L/m]", "% of 30.078", "Q3a storm 1 at ψ_b 0.1 / 0.2 / 0.3 [m³/d per m]",
                     "Storm 2", "Differences [%]", "Wall [s]"], rows))
    rows = [[row, k, " / ".join(f(v, 3) for v in r["levels"]), r["reading"]] for row in ("N4", "N8")
            for k, r in two[row]["readings"].items() if k.endswith(("@s1", "@s2", "@rec"))]
    md.append("\n" + table(["Row", "Quantity at the end of s1 (storm 1), s2 (storm 2), rec (the event)", "F1 / F2 / F3", "Reading (three levels)"], rows))

    # ---- T12: hydrograph and pond at W_tot and F2 (§3) -------------------------------------------------------------------
    md.append("\n### T12. Hydrograph and pond, fed and unfed long storms (§3), at F1 (W_tot) and F2\n\n")
    rows = []
    for row in ("N1", "N2", "N5", "N6"):
        for m in ("F1", "F2"):
            s = np.load(os.path.join(N, rn.tag(row, m), "series.npz"))
            q = s["Q"] / s["dt"]
            k = int(np.argmax(q))
            kp = int(np.argmax(s["pond"]))
            end_storm = int(np.searchsorted(s["t"], 0.6 - 1e-9))
            t50 = mm.first_time(s["t"], q, 0.5 * float(q[k]))
            t95 = mm.first_time(s["t"], q, 0.95 * float(q[k]))
            rows.append([row, m, f(1000 * float(q[k]), 1), f(float(s["t"][k]), 4), f(t50, 4), f(t95, 4), f(1000 * float(q[end_storm]), 1),
                         f(1000 * float(q[-1]), 2), f(1000 * float(s["pond"][kp]), 3), f(float(s["t"][kp]), 4), f(1000 * float(s["pond"][-1]), 4)])
    md.append(table(["Row", "Level", "Peak outflow [L/d per m]", "At [d]", "Half of peak at [d]", "95 % of peak at [d]", "Outflow at 0.6 d", "Outflow at 0.9 d",
                     "Largest pond [L/m]", "At [d]", "Pond at 0.9 d"], rows))

    # ---- T13: every observable of §2.2 item 9 at the reading times, N1-N8 -------------------------------------------------
    md.append("\n### T13. The observables at the reading times (§2.2 item 9, §3), every N1–N8 run [L/m]\n\n"
              "C, I, I at the channel's position (UNIT-0's I_ch), the four exchange parts (wall out, wall in, base out, base in) and "
              "net X, Q, run-on and applied run-on, the first column's intake, the four regions' storage change, S_f and its "
              "specific-storage part at the reading time, and the 16 bins (bin 1 is the first 0.0625 m).\n\n")
    rows, brows = [], []
    for row in ("N1", "N2", "N3", "N5", "N6", "N7", "N4", "N8"):
        levels = {"N3": F, "N7": F, "N4": F[1:], "N8": F[1:]}.get(row, F + G)
        for m in levels:
            name = rn.tag(row, m)
            sj = summ(name)
            ser = np.load(os.path.join(N, name, "series.npz"))
            for ph, r in sj["readings"].items():
                k = int(np.argmin(np.abs(ser["t"] - r["t"])))
                sf = f(1000 * float(ser["S_f"][k]), 3) if "S_f" in ser.files else "–"
                ssf = f"{1000 * float(ser['ss_f'][k]):.2e}" if "ss_f" in ser.files else "–"
                rc = r["regions_change"]
                rows.append([name, ph, f(r["C"]), f(r["I"]), f(r["I_ch"]), f(r["Xwall_out"]), f(r["Xwall_in"]), f(r["Xbase_out"]),
                             f(r["Xbase_in"]), f(r["Xnet"]), f(r["Q"]), f(r["runon"]), f(r["runon_applied"]), f(r["col0"], 3),
                             " / ".join(f(rc[x]) for x in ("up", "channel", "down", "below")), sf, ssf])
                brows.append([name, ph, " ".join(f(b) for b in r["bins"])])
    md.append(table(["Run", "Reading", "C", "I", "I_ch", "Wall out", "Wall in", "Base out", "Base in", "Net X", "Q", "Run-on",
                     "Applied", "First column", "Regions up / channel / down / below", "S_f", "Ss part"], rows))
    md.append("\n**The 16 bins** (x = 0 to 1 m in steps of 0.0625 m) [L/m]\n\n")
    md.append(table(["Run", "Reading", "bin 1 … bin 16"], brows))

    open(out_md, "w").write("\n".join(md))
    json.dump(extra, open(out_json, "w"), indent=1, default=float)
    print("written", out_md, out_json)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
