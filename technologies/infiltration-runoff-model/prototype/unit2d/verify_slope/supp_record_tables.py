#!/usr/bin/env python3
"""The supplements record's tables (registration 2026-12-23-slope-supplements §5): Part A (gates A0-A3, the outcome word, and
what §2.3 reports) from read_supp_a.py's JSON and the ledger, and Part B (the description of §3.3) from read_supp_b.py's JSON.
Every mean of Part B stands beside the columns it leaves out (the column set changes between states). Reads only; writes
Markdown, never over a file that exists. Usage: supp_record_tables.py A_JSON B_JSON LEDGER OUT_MD"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import read_supp_a as ra  # noqa: E402  (the archive's path and layout)


def g(x, n=3):
    if x is None:
        return "–"
    if isinstance(x, bool):
        return "yes" if x else "**no**"
    if isinstance(x, float):
        return f"{x:.{n}g}"
    return str(x)


def table(head, rows):
    return "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] +
                     ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]) + "\n"


def fmt_mean(m):
    left = "; ".join(f"{k} {v[0]} ({v[1]:.3f} m)" for k, v in sorted(m["left_out"].items()))
    if m["mean"] is None:
        return f"– ({m['n']} col.; left out: {left})" if left else f"– ({m['n']} col.)"
    head = f"{m['mean']:.3f} ({m['n']} col., {m['width']:.3f} m)"
    return f"{head}; left out: {left}" if left else head


def fallback_attempts(summary):
    """Attempts that used the fallback: accepted steps with it, plus failed attempts whose reason names it ("ptc ...")."""
    return int(summary.get("fallback_uses", 0)) + sum(1 for f in summary.get("failed_attempts", []) if f["reason"].startswith("ptc"))


def _steps_iters(d):
    p = os.path.join(d, "steps.csv")
    if not os.path.exists(p):
        return None
    z = np.loadtxt(p, delimiter=",", skiprows=1, ndmin=2)
    return int(z[:, 2].sum()) if len(z) else 0


def _archive_counts(archive, key):
    test, rest = key.split("_", 1)
    parts = rest.split("_")
    soil, mesh, side = parts[0], parts[1], (parts[2] if len(parts) > 2 else "")
    d = ra.run_dir(archive, test, soil, mesh, side)
    if not os.path.isdir(d):
        return None, None
    files = [f for f in os.listdir(d) if f.endswith(".npz")]
    return len(files), sum(len(np.load(os.path.join(d, f)).files) for f in files)


def part_a(a, led, archive=None):
    md = [f"Part A outcome: **{a['outcome']}**\n\n"]
    md.append("### A1. The ledger: every launch (a mirror pair is one launch; process wall, cap)\n\n")
    md.append(table(["Launch", "tol", "Wall [s]", "Cap [s]", "Capped", "Exit"],
                    [[r["name"], f"{r['tol']:.0e}", f"{r['wall_s']:.1f}", f"{r['cap_s']:.0f}", r.get("capped"), r.get("returncode")]
                     for r in led]))
    md.append(f"\nSum: {sum(r['wall_s'] for r in led):.0f} s of 3,600 s.\n")
    archive = ra.ARCHIVE if archive is None else archive
    md.append("\n### A2. A0: each run at 1e-8 against J1's archived run: start.npz, every state_*.npz, and every archived "
              "summary value except the registered exclusions (wall times, costs, timestamps, paths, the new fields). The archive "
              "holds no step table, series or last-accepted state for these runs, so those were not compared\n\n")
    rows = []
    for k, v in a["a0"].items():
        nf, na = _archive_counts(archive, k)
        rows.append([k, g(v["ok"]), g(nf), g(na), ", ".join(v.get("differ", [])) or "none",
                     ", ".join(v.get("summary_differ", [])) or "none"])
    md.append(table(["Run", "A0", "Files (.npz)", "Arrays", "Arrays that differ", "Summary values that differ"], rows))
    md.append(f"\nIn all: {sum(r[2] for r in rows if isinstance(r[2], int))} files, "
              f"{sum(r[3] for r in rows if isinstance(r[3], int))} arrays.\n")
    md.append("\n### A3. A1 and the costs: every run at every level. The run's wall is its own summary's; the launch walls "
              "are in A1. The solver's iteration counter includes the fallback's iterations; per-attempt counts of failed "
              "attempts were not logged (only their total, inside the counter over all attempts)\n\n")
    rows = []
    for k, per in a["runs"].items():
        for lv, x in per.items():
            sp = os.path.join(x["dir"], "summary.json")
            s = json.load(open(sp)) if os.path.exists(sp) else {}
            by = {}
            for f_ in s.get("failed_attempts", []):
                by[f_["reason"]] = by.get(f_["reason"], 0) + 1
            rows.append([k, lv, g(x.get("ok")), x.get("accepted"),
                         f"{x.get('failed')}" + (f" ({', '.join(f'{r} {n}' for r, n in by.items())})" if by else ""),
                         x.get("fallback"), fallback_attempts(s) if s else "–", g(x.get("newton_total")), g(_steps_iters(x["dir"])),
                         g(x.get("smallest_after_fail")), f"{s.get('wall_s', 0.0):.2f}", g(x.get("grid_same_as_1e-8"))])
    md.append(table(["Run", "tol", "A1", "Accepted steps", "Failed attempts (by reason)", "Fallback on accepted steps",
                     "Attempts using the fallback", "Solver iterations, all attempts", "Solver iterations, accepted steps",
                     "Smallest step after a failure [d]", "Run wall [s]", "Grid as at 1e-8"], rows))
    md.append("\n### A4. A2: b = the larger of the worst unit and fill imbalance [L/m]; b9 ≤ b8/3, b10 ≤ b8/30, b10 ≤ b9\n\n")
    rows = []
    for k, v in a["a2"].items():
        per = a["runs"][k]
        rows.append([k, g(v["b8"]), g(v["b9"]), g(v["b10"]), f"{v['b9'] / v['b8']:.3f}", f"{v['ratio']:.4f}",
                     g(v["b9"] <= v["b8"] / 3), g(v["b10"] <= v["b8"] / 30), g(v["b10"] <= v["b9"]), g(v["ok"]),
                     " / ".join(f"{g(per[lv]['unit_L'])}, {g(per[lv]['fill_L'])}" for lv in ("1e-08", "1e-09", "1e-10"))])
    md.append(table(["Run", "b8", "b9", "b10", "b9/b8", "b10/b8", "b9 ≤ b8/3", "b10 ≤ b8/30", "b10 ≤ b9", "A2",
                     "Unit, fill at 1e-8 / 1e-9 / 1e-10"], rows))
    md.append("\n### A5. A3: the range of Φ at 3 d (R) and at every sample; at 1e-10 the floor rule with f = R10\n\n")
    rows = []
    for k, v in a["a3"].items():
        rows.append([k, g(v["r8"]), g(v["r9"]), g(v["r10"]), f"{v['ratio']:.4f}", g(v["ok"]), ", ".join(g(s) for s in v["steps10"])])
    md.append(table(["Run", "R8 [m]", "R9 [m]", "R10 [m]", "R10/R8", "A3", "Floor rule at 1e-10, each pair"], rows))
    for k, v in a["a3"].items():                                     # the samples' names from the run's own phases
        ph = json.load(open(os.path.join(a["runs"][k]["1e-08"]["dir"], "settings.json")))["phases"]
        rows = [[k, lv] + [g(x) for x in rs] for lv, rs in v["ranges"].items()]
        md.append("\n" + table(["Run", "tol", "Start"] + [f"{p_[0][1:]} d" for p_ in ph], rows))
    md.append("\n### A6. J1 (f) and (g) read again at each level, under the first-registered and the amended tolerances "
              "(information only: it changes neither J1's verdict nor the sloped test's outcomes)\n\n")
    rows = []
    for lv, d in a["j1_reread"].items():
        for k, v in d.items():
            reg, amd = v["registered"], v["amended"]
            w = reg.get("worst_imbalance_L")
            w = w if isinstance(w, list) else [w]
            j0 = "; ".join(f"unit {g(x['unit'])}, fill {g(x['fill'])}" for x in w if x)
            rule = g(reg["verdict"]["ok"]) if "verdict" in reg else "–"
            rows.append([lv, k, g(reg["ok"]), g(amd["ok"]), g(reg["j0_ok"]), g(amd["j0_ok"]), j0, rule])
    md.append(table(["tol", "Case", "As first registered", "As amended", "J0 at 1e-6 L/m", "J0 at 1e-3 L/m",
                     "Worst imbalances [L/m]", "Floor rule at 1e-6 m (relaxation)"], rows))
    md.append("\n### A7. The mirror's agreement at each level (cells and surface [m], volumes [L/m])\n\n")
    rows = [[lv, k, g(v["registered"]["dp_max_m"]), g(v["registered"]["dps_max_m"]), g(v["registered"]["vol_max_L"])]
            for lv, d in a["j1_reread"].items() for k, v in d.items() if k.startswith("mirror")]
    md.append(table(["tol", "Case", "Cells", "Surface", "Volumes"], rows))
    return "".join(md)


def part_b(b):
    md = ["The tables below are a selection. The complete tabular supplement is the reader's `read_supp_b.json`: every column "
          "of every strip and chain unit at every saved state, with its saturated zones and their bounds, the base table and its "
          "flag, Φ_wt, Φ_low, Φ_mid and Φ_top, and every plane row with the potentials on each side.\n\n"]
    md.append("### B1. The columns of each strip at each saved state: the base table's flag, and the columns with an upper "
              "saturated zone (a saturated zone above an unsaturated cell); the figure\n\n")
    rows = []
    for code, r in b.items():
        for s in r["strip"]["states"]:
            fl = {}
            for c in s["columns"]:
                fl[c["flag"]] = fl.get(c["flag"], 0) + 1
            rows.append([code, s["name"], f"{s['t']:g}", fl.get("resolved", 0), fl.get("extrapolated", 0), fl.get("below the base", 0),
                         fl.get("column saturated", 0), sum(1 for c in s["columns"] if c["upper_zones"]), r["figure"]])
    md.append(table(["Strip", "State", "t [d]", "Resolved", "Extrapolated", "Below the base", "Column saturated",
                     "With an upper saturated zone", "Figure"], rows))
    md.append("\n### B2. Per plane and interval: the subsurface flow [L/m; + downslope] and, at each end, the drop of Φ_low and "
              "of Φ_wt across the plane (upslope minus downslope) with B1's class\n\n")
    rows = []
    for code, r in b.items():
        for p in r["planes"]:
            s, e = p["ends"]["start"], p["ends"]["end"]
            rows.append([code, p["interval"] + (" (whole event)" if p["whole_event"] else ""), p["plane"], f"{p['gross_pos_L']:.3f}",
                         f"{p['gross_neg_L']:.3f}", f"{p['net_L']:.3f}", f"{s['phi_low_up']:.9f}", f"{s['phi_low_down']:.9f}",
                         g(s["drop_low"]), f"{e['phi_low_up']:.9f}", f"{e['phi_low_down']:.9f}", g(e["drop_low"]),
                         f"{s['b1_low']} / {e['b1_low']}", f"{s['flag_up'][:4]}-{s['flag_down'][:4]} {g(s['drop_wt'])}",
                         f"{e['flag_up'][:4]}-{e['flag_down'][:4]} {g(e['drop_wt'])}", f"{s['b1_wt']} / {e['b1_wt']}"])
    md.append(table(["Strip", "Interval", "Plane", "Gross +x", "Gross −x", "Net", "Φ_low up (start)", "Φ_low down (start)",
                     "Φ_low drop (start)", "Φ_low up (end)", "Φ_low down (end)", "Φ_low drop (end)", "B1 Φ_low",
                     "Φ_wt flags, drop (start)", "Φ_wt flags, drop (end)", "B1 Φ_wt"], rows))
    md.append("\n### B3. B1's counts (every plane, interval and end; thresholds 1e-3 L/m and 1e-6 m) and the planes that "
              "disagree at both ends\n\n")
    rows = []
    for code, r in b.items():
        c = r["counts"]
        for box, v in c["b1"].items():
            rows.append([code, box, v.get("agrees", 0), v.get("disagrees", 0), v.get("neutral", 0), v.get("unavailable", 0)])
    md.append(table(["Strip", "Measure", "Agrees", "Disagrees", "Neutral", "Unavailable"], rows))
    lines = []
    for code, r in b.items():
        c = r["counts"]
        for key in ("b1_disagree_both_ends_low", "b1_disagree_both_ends_wt"):
            lines.append(f"- {code}, {key.split('_')[-1]}: " + (", ".join(f"plane {x['plane']} ({x['interval']}, net {x['net_L']:.3f} L/m)"
                                                                         for x in c[key]) or "none"))
    md.append("\n" + "\n".join(lines) + "\n")
    md.append("\n### B4. B2: every plane and interval whose net flow is upslope (under −1e-3 L/m): Φ_low across the plane at "
              "the interval's start and at its end, in three classes (downslope higher; upslope higher; no drop, under 1e-6 m)\n\n")
    rows = [[code, x["plane"], x["interval"], f"{x['net_L']:.3f}", f"{x['whole_event_net_L']:.3f}", x["start"], x["end"]]
            for code, r in b.items() for x in r["counts"]["b2"]]
    md.append(table(["Strip", "Plane", "Interval", "Net [L/m]", "Whole event's net [L/m]", "At start", "At end"], rows)
              if rows else "None.\n")
    md.append("\n### B5. Per unit: the change of soil water from the start (pore and specific storage, without ponded water) "
              "[L/m], strip and chain\n\n")
    rows = []
    for code, r in b.items():
        names = [s["name"] for s in r["strip"]["states"]]
        for k in range(len(r["strip"]["states"][0]["units"])):
            rows.append([code, k + 1] + [f"{s['units'][k]['soil_water_change_L']:.3f}" for s in r["strip"]["states"][1:]] +
                        [f"{s['soil_water_change_L']:.3f}" for s in r["chain"]["units"][k]["states"][1:]])
        md.append(f"\n{code}: states {', '.join(names[1:])} (strip, then chain)\n\n")
        md.append(table(["Strip", "Unit"] + [f"strip {n}" for n in names[1:]] + [f"chain {n}" for n in names[1:]], rows))
        rows = []
    md.append("\n### B6. B3: per unit, the depth from the top (3 m) to the start's mean base table and its rise to each state. "
              "Each mean is over that state's eligible columns, whose membership can change; it stands beside the columns it "
              "leaves out (resolved; then with the extrapolated)\n")
    for code, r in b.items():
        st = r["strip"]["states"]
        names = [s_["name"] for s_ in st]
        rows = []
        for side in ("strip", "chain"):
            for k, rec in enumerate(r["b3"][side]):
                for name in ("resolved", "with_extrapolated"):
                    x = rec[name]
                    if side == "strip":
                        means = [st_["units"][k][name] for st_ in st]
                    else:
                        means = [s_["mean"][name] for s_ in r["chain"]["units"][k]["states"]]
                    depth = "unavailable" if x == "unavailable" else f"{x['depth_at_start_m']:.3f}"
                    rises = ["unavailable" if x == "unavailable" else g(x["rise_m"][n]) for n in names[1:]]
                    rows.append([code, side, k + 1, name, depth] + rises + [fmt_mean(m) for m in means])
        md.append(f"\n{code}:\n\n")
        md.append(table(["Strip", "Side", "Unit", "Columns", "Depth at start [m]"] + [f"Rise to {n} [m]" for n in names[1:]] +
                        [f"Mean at {n}" for n in names], rows))
    return "".join(md)


def main(a_json, b_json, ledger, out):
    if os.path.exists(out):
        raise SystemExit(f"{out} exists: a written result is not rewritten")
    md = "## Part A\n\n" + part_a(json.load(open(a_json)), [json.loads(l) for l in open(ledger)]) + \
         "\n## Part B\n\n" + part_b(json.load(open(b_json)))
    open(out, "w").write(md)
    return md


if __name__ == "__main__":
    if len(sys.argv) != 5:
        raise SystemExit(__doc__)
    main(*sys.argv[1:5])
