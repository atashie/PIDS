#!/usr/bin/env python3
"""The strip record's appendix (registration d4df945 §8), from the reader's JSON, the part D deviation's JSON, K1's JSON, the
ledger and the K1 runs' own step tables. Reads only; writes Markdown, never over a file that exists.

Usage: strip_record_tables.py READ_JSON PARTD_JSON K1_JSON LEDGER VERIFY_DIR OUT_MD"""
import csv
import hashlib
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
SOILS = ("loam", "clay")
C_KEYS = ("loam_9", "clay_9", "loam_36", "clay_36")
D_KEYS = ("loam_10", "clay_10", "loam_2", "clay_2")
NUMBER = re.compile(r"(?<![\w.])\d+(?:,\d{3})*(?:\.\d+)?(?:e[-−+]?\d+)?(?![\w])")


def g(x, n=3, none="not reached"):
    if x is None or (isinstance(x, float) and math.isinf(x)):
        return none
    if isinstance(x, float):
        return f"{x:.{n}g}".replace("-", "−")
    return str(x)


def f(x, d=2):
    s = f"{x:,.{d}f}".replace("-", "−")
    return s.lstrip("−") if s.strip("−0.,") == "" else s


def pct(x):
    return f(100.0 * x)


def yn(v):
    return "yes" if v else "**no**"


def over_rows(e, end_e):
    """Every reading over 1 mark: a row per unit, then one for the end's (None and infinity are t95's and t90's "not reached")."""
    units = {}
    for k, v in e.items():
        if v > 1.0:
            head, name = k.split(" ", 1)
            units.setdefault(int(head[1:]), []).append(f"{name} {g(v)}")
    out = [(f"u{u}", ", ".join(units[u])) for u in sorted(units)]
    end = [f"{k.split(' ', 1)[1]} {g(v)}" for k, v in end_e.items() if v is None or v > 1.0]
    return out + ([("end", ", ".join(end))] if end else [])


def site_row(s):
    """Q, Q % of rain, ΔW, ΔW %, surface change, B, the fills' F and C + I sums (a control and a difference of effects: none)."""
    return [f(s["Q_L"]), pct(s["Q_L_share"]), f(s["dW_L"]), pct(s["dW_L_share"]), f(s["dSurf_L"]), f(s["B_L"])] + [
        f(s[k]) if k in s else "–" for k in ("F_sum_L", "CI_sum_L")]


SITE_HEAD = ["Q [L/m]", "Q [% of rain]", "ΔW [L/m]", "ΔW [% of rain]", "Surface change [L/m]", "B [L/m]", "Sum of F [L/m]",
             "Sum of C + I [L/m]"]


def export_rows(pc, keys):
    """Per open / closed pair: Q and B with the open end, their sum, the closed run's, and open minus closed [L/m]."""
    rows = []
    for k in keys:
        o, c = pc[k]["site_open"], pc[k]["site_closed"]
        eo, ec = o["Q_L"] + o["B_L"], c["Q_L"] + c["B_L"]
        rows.append([k.replace("_", " "), f(o["Q_L"]), f(o["B_L"]), f(eo), f(ec), f(eo - ec)])
    return rows


def d_label(k):
    soil, slope = k.split("_")
    return f"{soil} {slope} %" + (" (supplemental)" if slope == "2" else "")


def supplemental_note(notes):
    when = notes["rulings_after_results"][0]["when"]
    assert "about 22:25 EST" in when and "about 22:28 EST" in when, when
    return ("The 2 % values are supplemental: they come from reruns of SS1 and SS4 chosen after the results were seen. pids-5d "
            "ruled on the reruns on 2026-12-25 between 22:25 and 22:28 EST, before the first rerun's launch "
            "(reviewer/reviewer_notes.json). The registered reader gives no comparison at 2 %.")


def input_rows(paths, root):
    return [[os.path.relpath(p, root), _sha(p)] for p in paths]


def difference(a, b):
    return {k: a[k] - b[k] for k in a if k in b and isinstance(a[k], (int, float))}


def approval_rows(b46, c4, walls):
    """Run, which projection, projection, table, projection / table, rule 4 at a registered projection, wall,
    wall / table, wall / cap [s]."""
    def rule4(proj, tab):
        return "stops the launch" if proj > 1.5 * tab else "allows the launch"

    def row(code, basis, proj, tab, cap, rule):
        w = walls[code]
        return [code, basis, f(proj, 0), f(tab, 0), f(proj / tab), rule, f(w, 0), f(w / tab), f(w / cap)]
    rows = [row(code, "refit", v["projection_s"], v["table_s"], v["cap_s"], rule4(v["projection_s"], v["table_s"]))
            for code, v in b46["covers"].items()]
    p = c4["projection_s"]
    return rows + [
        row("C4", "registered formula", p["registered_formula"], p["table"], p["cap"], rule4(p["registered_formula"], p["table"])),
        row("C4", "from B4's measured wall", p["from_B4_measured_wall"], p["table"], p["cap"],
            "not registered: the reviewer's hold")]


def counted_runs(soil_runs, pairs):
    """The runs whose K0, K4 and K5 a soil's column counts: parts A and B and the members of K2's and K3's pairs."""
    return list(dict.fromkeys(list(soil_runs) + list(pairs["k2"]) + list(pairs["k3"])))


def gate_rows(r, soil, soil_runs, pairs):
    """(gate, result) for one soil's outcome. pairs: k2 and k3 as (run under test, comparator)."""
    runs = counted_runs(soil_runs, pairs)

    def count(gate):
        n = sum(1 for c in runs if r["runs"][c]["valid"][gate]["ok"])
        return (f"{n} of {len(runs)}" if n == len(runs) else f"**{n} of {len(runs)}**") + " runs pass"

    def screen(key, limit):
        x = r[key][soil]
        n = count_over(x["e"], limit)
        a, b = pairs[key]
        return (f"{a} against {b}: {'0' if n == 0 else f'**{n}**'} of {len(x['e'])} readings over {g(limit)} mark; "
                f"largest e {g(x['worst'][1])} ({x['worst'][0]})")
    return [("K1 verification", "passes" if r["k1_passes"] else "**fails**"), ("K0 balances", count("k0")),
            ("K2 mesh screen", screen("k2", 1.0)), ("K3 largest step halved", screen("k3", 0.25)),
            ("K4 completion", count("k4")), ("K5 readings", count("k5")), ("Outcome", f"**{r['outcomes'][soil]}**")]


def gate_summary(r, rs):
    pairs = {soil: dict(k2=rs.K2_PAIRS[soil], k3=rs.K3_PAIRS[soil]) for soil in SOILS}
    cols = {soil: dict(gate_rows(r, soil, rs.SOIL_RUNS[soil], pairs[soil])) for soil in SOILS}
    head = [f"{soil} (runs {', '.join(counted_runs(rs.SOIL_RUNS[soil], pairs[soil]))})" for soil in SOILS]
    return table(["Gate"] + head, [[name] + [cols[s][name] for s in SOILS] for name in cols["loam"]])


def excerpt(md, section, key, rows=None, cols=None):
    """A part of one generated table, for the record's body: in section "### {section}.", the first table whose header holds
    `key`; its rows by first cell in the asked order, its columns by name. A missing row, column or table is a KeyError."""
    body = md.split(f"### {section}. ", 1)[1].split("\n### ", 1)[0]
    for block in body.split("\n\n"):
        lines = [x for x in block.strip().split("\n") if x.startswith("|")]
        if not lines:
            continue
        cells = [[c.strip() for c in x.strip("|").split("|")] for x in lines]
        head, data = cells[0], cells[2:]
        if key not in head:
            continue
        index = [head.index(c) if c in head else _no(c) for c in (cols or head)]
        if rows is not None:
            first = {r[0]: r for r in data}
            data = [first[name] for name in rows]
        return table([head[i] for i in index], [[r[i] for i in index] for r in data])
    raise KeyError(f"no table with {key!r} in {section}")


def _no(name):
    raise KeyError(name)


def table(head, rows):
    return "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] +
                     ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]) + "\n"


def groups(e):
    """Quantity -> (largest e, its unit); an end reading keeps its own name and has no unit."""
    out = {}
    for k, v in e.items():
        head, rest = k.split(" ", 1)
        name, unit = (k, None) if head == "end" else (rest, int(head[1:]))
        if name not in out or v > out[name][0]:
            out[name] = (v, unit)
    return out


def count_over(e, limit):
    return sum(1 for v in e.values() if v > limit)


def ratios(k0):
    unit = max(u["unit_L"] / u["limit_L"] for u in k0["units"])
    fill = max(u["fill_L"] / u["limit_L"] for u in k0["units"]) if k0["fills_read"] else None
    return unit, fill


def plane_summary(planes):
    net = [p["net_L"] for p in planes]
    return min(net), max(net), max(p["gross_neg_L"] for p in planes)


def steps_iters(path):
    """(accepted steps, their Newton iterations, failed attempts)."""
    rows = list(csv.DictReader(open(path)))
    acc = [r for r in rows if r["ok"] == "1"]
    return len(acc), sum(int(r["iters"]) for r in acc), len(rows) - len(acc)


def tokens(text):
    text = re.sub(r"\d{4}-\d{2}-\d{2}|\b\d{1,2}:\d{2}(?::\d{2})?\b|§\s?\d+(?:\.\d+)*", " ", text)
    text = re.sub(r"(?m)^(#+ )?\s*\d+(\.\d+)*\. ", " ", text)
    return [m.group(0).replace(",", "").replace("−", "-") for m in NUMBER.finditer(text)]


def unmatched(prose, tables, allow=()):
    """Numbers of the prose (without sign) that neither the tables nor the allow list hold."""
    have = set(tokens(tables)) | {a.replace(",", "") for a in allow}
    return [x for x in tokens(prose) if x not in have]


def _sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def _e(v):
    return g(v[0]) + (f" (u{v[1]})" if v[1] is not None else "")


def _quantity_table(cols, es):
    gs = [groups(e) for e in es]
    names = list(gs[0])
    return table(["Reading"] + cols, [[n] + [_e(x[n]) if n in x else "–" for x in gs] for n in names])


def k1_tables(k1, led, vdir):
    md = ["### A2. K1, verification (k1_check.json; Newton iterations from each run's steps.csv)\n\n"]
    rows = []
    for name, v in k1["a_regression"].items():
        site = v.get("site_files", {}).get("max_diff_L")
        rows.append([name, yn(v["identity"]["identical"]), yn(v["k0"]["ok"]), g(site, none="–"), yn(v["ok"])])
    md.append("(a) Regression through the built code, and the summary's site totals against the files' [L/m]:\n\n")
    md.append(table(["Run", "Identical", "K0", "Site totals, largest difference", "Passes"], rows))
    b = k1["b_v1_v7"]
    md.append(f"\n(b) Suite and V1–V7, with (c), (f) and (h)'s material test in the suite: exit {b['returncode']}, capped: "
              f"{'yes' if b['capped'] else 'no'}, passes: {yn(b['ok'])}.\n\n(d), (e), (h) Rest runs:\n\n")
    rows = []
    for sec, label, stem in (("d_rest_closed", "d closed", "d/rest_closed_{}_N18"), ("e_rest_open", "e open", "e/rest_open_{}_N18"),
                             ("h_control_rest", "h control", "h/control_rest_{}_N3")):
        for soil, v in k1[sec].items():
            n, it, bad = steps_iters(os.path.join(vdir, stem.format(soil), "steps.csv"))
            rows.append([label, soil, n, it, bad, g(v["dp_step_max_m"]), g(v["B_out_L"]), g(v["B_in_L"]), yn(v["ok"])])
    md.append(table(["Item", "Soil, mesh", "Accepted steps", "Newton iterations", "Failed", "Largest change per step [m]",
                     "B_out [L/m]", "B_in [L/m]", "Passes"], rows))
    md.append("\n(g) Drain-down, three units:\n\n")
    rows = []
    for soil, v in k1["g_drain"].items():
        s = json.load(open(os.path.join(vdir, f"g/drain_{soil}_N3", "summary.json")))
        rows.append([soil, f(v["B_L"]), g(v["B_in_L"]), v["steps"], v["inward_steps"], g(v["start_phi_err_m"]), s["failed"],
                     g(s["smallest_step_after_failure"], none="–"), yn(v["ok"])])
    md.append(table(["Soil, mesh", "B [L/m]", "B_in [L/m]", "Accepted steps", "Steps not outward", "Start potential, error [m]",
                     "Failed attempts", "Smallest step after a failure [d]", "Passes"], rows))
    ver = [r for r in led if r["kind"] == "verify"]
    md.append(f"\nK1 passes: {yn(k1['K1_passes'])}. {len(ver)} verification runs, {f(sum(r['wall_s'] for r in ver), 0)} s of 14,400 s "
              "(ledger).\n")
    return "".join(md)


def gate_table(r, pd):
    md = ["\n### A3. Every strip run: K0, K4, K5 (read_strip.json; SS1 and SS4 are the reruns, part_d_2pct.json)\n\n",
          "K0: the domain's worst imbalance with its limit, and the worst unit region's and fill's imbalance as a share of its "
          "own limit.\n\n"]
    rows = []
    for code, info in list(r["runs"].items()) + [(c + " rerun", v) for c, v in pd["runs"].items()]:
        if code in ("SS1", "SS4"):
            continue
        v = info["valid"]
        unit, fill = ratios(v["k0"])
        k4, k5 = v["k4"], v["k5"]
        rows.append([code, os.path.basename(info["dir"]).split("_", 1)[1], g(v["k0"]["domain_L"]), g(v["k0"]["domain_limit_L"]),
                     g(unit), g(fill, none="–"), f(k4["wall_s"], 0), f(k4["cap_s"], 0),
                     g(k4["smallest_step_after_failure"], none="–"), k5["units_read"], len(k5["missing"]), "yes" if v["ok"] else "**no**"])
    md.append(table(["Run", "Name", "Domain [L/m]", "Limit [L/m]", "Unit, share of limit", "Fill, share of limit", "Wall [s]",
                     "Cap [s]", "Smallest step after a failure [d]", "Units read", "Readings missing", "Valid"], rows))
    for c in ("SS1", "SS4"):
        v = r["runs"][c]["valid"]
        md.append(f"\nThe archived {c} (read_strip.json): {r['runs'][c]['ended']}; missing {', '.join(v['k5']['missing'])}.\n")
    return "".join(md)


def screen_table(r, key, limit, title):
    md = [f"\n### {title}\n\n"]
    for soil in SOILS:
        x = r[key][soil]
        md.append(f"- {soil}: {len(x['e'])} readings, {count_over(x['e'], limit)} over {g(limit)}, largest e {g(x['worst'][1])} "
                  f"({x['worst'][0]}).\n")
    md.append("\nLargest e per reading over the nine units (the unit that has it); the end's readings are the outlet's:\n\n")
    md.append(_quantity_table(list(SOILS), [r[key][s]["e"] for s in SOILS]))
    return "".join(md)


def _counts(code, c):
    why = ", ".join(f"{k} {v}" for k, v in c["failed_by_reason"].items()) or "–"
    return [code, f(c["cells"], 0), f(c["accepted"], 0), f(c["failed"], 0), why, f"{c['fallback_accepted']} / {f(c['fallback_all'], 0)}",
            f"{f(c['iters_accepted'], 0)} / {f(c['iters_all'], 0)}", pct(c["share_steps_over_half"]),
            pct(c["share_time_over_half"]), g(c["smallest_step_after_failure"], none="–")]


def cost_tables(r, pd, led, sr, rs):
    proj = {x["code"]: x for x in led if x["kind"] == "run"}
    md = ["\n### A6. Costs of the 22 runs (read_strip.json; table values from strip_runs.py; projections from the ledger)\n\n"]
    a, b = [], []
    for code in sr.ORDER:
        c = r["runs"][code]["costs"]
        a.append(_counts(code, c))
        t = sr.RUNS[code]["proj"]
        cap = r["runs"][code]["valid"]["k4"]["cap_s"]
        b.append([code, f(c["wall_s"], 0), f(t, 0), f(proj[code]["projection_s"], 0), f(c["wall_s"] / t),
                  f(c["wall_s"] / proj[code]["projection_s"]), f(c["wall_s"] / cap), f(c["wall_s"] / 3600.0),
                  f(c["maxrss_bytes"] / 1e6, 0)])
    others = [("SS2 rerun (K1)", r["runs"]["SS2"]["costs"]), ("SS5 rerun (K1)", r["runs"]["SS5"]["costs"])]
    others += [(f"{x} rerun (part D)", rs.costs(pd["runs"][x]["dir"])) for x in ("SS1", "SS4")]
    others += [(f"{x} archived (68de303)", r["runs"][x]["costs"]) for x in ("SS1", "SS4")]
    for name, c in others:
        a.append(_counts(name, c))
        rss = c["maxrss_bytes"]
        b.append([name, f(c["wall_s"], 0), "–", "–", "–", "–", "–", f(c["wall_s"] / 3600.0),
                  "–" if rss is None else f(rss / 1e6, 0)])
    md.append(table(["Run", "Cells", "Accepted", "Failed", "By reason", "Fallback: accepted / all", "Iterations: accepted / all",
                     "Steps over 0.00125 d [%]", "Event time in them [%]", "Smallest step after a failure [d]"], a))
    md.append("\n")
    md.append(table(["Run", "Wall [s]", "Table [s]", "Projection at launch [s]", "Wall / table", "Wall / projection",
                     "Wall / cap", "Wall [h]", "Peak memory [MB]"], b))
    total = sum(r["runs"][c]["costs"]["wall_s"] for c in sr.ORDER)
    re_runs = sum(x["wall_s"] for x in led if x["kind"] == "run" and x["code"] not in sr.ORDER)
    md.append(f"\nThe 22 runs: {f(total, 0)} s ({f(total / 3600.0, 1)} h). The deviation's two reruns: {f(re_runs, 0)} s (ledger). "
              f"Together {f(total + re_runs, 0)} s of 144,000 s.\n")
    return "".join(md)


RATIO_RUNS = (("9 to 18", ("SS2", "B1"), ("SS5", "B2")), ("18 to 36", ("B1", "B3"), ("B2", "B4")),
              ("9 to 36 (two doublings, at 2 %)", ("SS1", "B5"), ("SS4", "B6")))


def ratio_walls(w):
    """The process walls behind each log2 ratio, as the reader took them (read_strip.json part_b.walls_s): at nine units the
    sloped test's ledger."""
    def cell(pair):
        return ", ".join(f"{c} {f(w[c], 0)}" for c in pair)
    return table(["Ratio", "loam: walls [s]", "clay: walls [s]"], [[name, cell(lo), cell(cl)] for name, lo, cl in RATIO_RUNS])


def part_b(r, pd):
    lr = r["part_b"]["log2_wall_ratios"]
    md = ["\n### A7. Part B: cost growth and runoff share by length (read_strip.json; the 2 % nine-unit Q and ΔW are "
          "supplemental, from part_d_2pct.json)\n\n"]
    keys = list(lr["loam"])
    md.append(table(["log2 of the wall ratio"] + list(SOILS), [[k.replace("_over_two_doublings_2pct", " (two doublings, at 2 %)").replace("_", " ")] + [f(lr[s][k]) for s in SOILS]
                                                       for k in keys]))
    md.append("\nThe walls behind the ratios; SS1, SS2, SS4 and SS5 are the sloped test's archived runs:\n\n")
    md.append(ratio_walls(r["part_b"]["walls_s"]))
    md.append("\n")
    rows = []
    codes = dict(loam={("10", 9): "SS2", ("10", 18): "B1", ("10", 36): "B3", ("2", 36): "B5"},
                 clay={("10", 9): "SS5", ("10", 18): "B2", ("10", 36): "B4", ("2", 36): "B6"})
    for soil in SOILS:
        for slope, n, src in (("10", 9, None), ("10", 18, None), ("10", 36, None), ("2", 9, "pd"), ("2", 36, None)):
            if src:
                code, s = ("SS1" if soil == "loam" else "SS4") + " rerun (supplemental)", pd["part_d"][f"{soil}_2"]["site"]["features"]
            else:
                code = codes[soil][(slope, n)]
                s = r["runs"][code]["site"]
            rows.append([soil, slope, n, code, f(s["rain_L"], 0), f(s["Q_L"]), pct(s["Q_L_share"]), f(s["dW_L"]), pct(s["dW_L_share"])])
    md.append(table(["Soil", "Slope [%]", "Units", "Run", "Rain [L/m]", "Q [L/m]", "Q [% of rain]", "ΔW [L/m]", "ΔW [% of rain]"], rows))
    return "".join(md)


def part_c(r):
    pc = r["part_c"]
    md = ["\n### A8. Part C: open end against closed (read_strip.json)\n\nIn this part t10, t50 and t90 of both runs are "
          "against the closed run's final outflow.\n\n"]
    rows = []
    for k in C_KEYS:
        v = pc[k]
        units = sorted({int(x.split()[0][1:]) for x in v["over"]})
        ends = [n for n, e in v["end_e"].items() if e is None or e > 1.0]
        rows.append([k.replace("_", ", ") + " units", v["reach"], len(v["e"]), len(v["over"]), ", ".join(f"u{u}" for u in units) or "none",
                     len(v["end_e"]), len(ends)])
    md.append(table(["Pair", "Reach [units]", "Unit readings", "Over 1", "Units with a reading over 1", "End readings", "End over 1"], rows))
    md.append("\nLargest e per reading (the unit that has it):\n\n")
    md.append(_quantity_table([k.replace("_", " ") for k in C_KEYS], [dict(pc[k]["e"], **pc[k]["end_e"]) for k in C_KEYS]))
    md.append("\nEvery reading over 1 mark:\n\n")
    md.append(table(["Pair", "Unit or end", "Readings (e)"],
                    [[k.replace("_", " "), u, what] for k in C_KEYS for u, what in over_rows(pc[k]["e"], pc[k]["end_e"])]))
    md.append("\nSite totals:\n\n")
    rows = []
    for k in C_KEYS:
        o, c = pc[k]["site_open"], pc[k]["site_closed"]
        for name, v in (("open", o), ("closed", c), ("open − closed", difference(o, c))):
            rows.append([k.replace("_", " "), name] + site_row(v))
    md.append(table(["Pair", "End"] + SITE_HEAD, rows))
    md.append("\nWater through the open end:\n\n")
    md.append(table(["Pair", "B_out [L/m]", "B_in [L/m]", "B [L/m]", "B [% of rain]"],
                    [[k.replace("_", " "), f(pc[k]["B_out_L"]), g(pc[k]["B_in_L"]), f(pc[k]["B_L"]), pct(pc[k]["site_open"]["B_L_share"])]
                     for k in C_KEYS]))
    md.append("\nTotal export: the surface outflow Q at the outlet plus the net water B through the open end (0 when closed):\n\n")
    md.append(table(["Pair", "Q, open [L/m]", "B, open [L/m]", "Q + B, open [L/m]", "Q + B, closed [L/m]", "Open − closed [L/m]"],
                    export_rows(pc, C_KEYS)))
    return "".join(md)


def part_d(r, pd, notes):
    src = {k: (pd if k.endswith("_2") else r)["part_d"][k] for k in D_KEYS}
    md = ["\n### A9. Part D: features against the control (10 %: read_strip.json; 2 %: part_d_2pct.json)\n\n",
          supplemental_note(notes) + "\n\n",
          "In this part t10, t50 and t90 are each against the run's own final outflow.\n\n"]
    for k in ("loam_2", "clay_2"):
        md.append(f"In read_strip.json, {k.replace('_', ' ')} % has no comparison: {r['part_d'][k]['why']}.\n\n")
    head = ["[L/m] unless said"] + [d_label(k) for k in D_KEYS]
    rows = []

    def row(name, fn):
        rows.append([name] + [fn(src[k]) for k in D_KEYS])
    for key, name in (("Q_L", "Q"), ("dW_L", "ΔW")):
        row(f"{name}, features", lambda v: f(v["site"]["features"][key]))
        row(f"{name}, control", lambda v: f(v["site"]["control"][key]))
        for who in ("features", "control"):
            row(f"{name}, {who} [% of rain]", lambda v: pct(v["site"][who][key + "_share"]))
        row(f"{name}, features − control", lambda v: f(v["difference"][key]))
        row(f"{name}, difference [% of rain]", lambda v: pct(v["difference"][key + "_share"]))
    row("Surface water, difference", lambda v: f(v["difference"]["dSurf_L"]))
    for key, name, d in (("outlet@storm", "Outflow at the storm's end", 2), ("outlet@end", "Outflow at the event's end", 2),
                         ("peak", "Peak rate [L/d per m]", 0), ("t10", "t10 [d]", 3), ("t50", "t50 [d]", 3), ("t90", "t90 [d]", 3)):
        for who in ("features", "control"):
            row(f"{name}, {who}", lambda v: f(v["outlet"][who][key], d))
    row("Sum of F, features (exchange total)", lambda v: f(v["site"]["features"]["F_sum_L"]))
    row("Sum of C + I, features (exchange total)", lambda v: f(v["site"]["features"]["CI_sum_L"]))
    md.append(table(head, rows))
    md.append("\nChange of subsurface water per unit [L/m], features then control:\n\n")
    n = len(src["loam_10"]["dW_unit_L"]["features"])
    md.append(table(["Unit"] + [f"{d_label(k)}, {w}" for k in D_KEYS for w in ("features", "control")],
                    [[u + 1] + [f(src[k]["dW_unit_L"][w][u], 1) for k in D_KEYS for w in ("features", "control")] for u in range(n)]))
    return "".join(md)


def part_e(r):
    pe = r["part_e"]
    md = ["\n### A10. Part E: the lowered start table (read_strip.json)\n\n"]
    rows = []
    for soil in SOILS:
        v = pe[soil]
        for name, x in (("lowered table, features", v["site_low"]), ("registered table, features", v["site_registered"]),
                        ("lowered − registered", difference(v["site_low"], v["site_registered"])),
                        ("features' effect, lowered table", v["effect_low"]),
                        ("features' effect, registered table", v["effect_registered"]),
                        ("features' effect, lowered − registered", difference(v["effect_low"], v["effect_registered"]))):
            rows.append([soil, name] + site_row(x))
    md.append(table(["Soil", "Row"] + SITE_HEAD, rows))
    return "".join(md)


def site_table(r, pd, sr):
    md = ["\n### A12. Site totals of every run (read_strip.json; SS1 and SS4 are the reruns, part_d_2pct.json)\n\n"]
    runs = [("SS2", r["runs"]["SS2"]["site"]), ("SS5", r["runs"]["SS5"]["site"]),
            ("SS1 rerun (supplemental)", pd["part_d"]["loam_2"]["site"]["features"]),
            ("SS4 rerun (supplemental)", pd["part_d"]["clay_2"]["site"]["features"])]
    runs += [(code, r["runs"][code]["site"]) for code in sr.ORDER]
    md.append(table(["Run", "Rain [L/m]"] + SITE_HEAD + ["B_out [L/m]", "B_in [L/m]"],
                    [[code, f(v["rain_L"], 0)] + site_row(v) + [f(v["B_out_L"]), g(v["B_in_L"])] for code, v in runs]))
    return "".join(md)


def approvals_table(b46, c4, r):
    md = ["\n### A13. The launches that waited for Arik's answer: B4 and B6 (rule 4), C4 (the reviewer's hold) "
          "(approval_B4_B6.json, approval_C4.json; walls from read_strip.json)\n\n"]
    walls = {code: r["runs"][code]["costs"]["wall_s"] for code in ("B4", "B6", "C4")}
    md.append(table(["Run", "Projection", "Projected [s]", "Table [s]", "Projected / table", "Rule 4 (1.5 × table)", "Wall [s]",
                     "Wall / table", "Wall / cap"],
                    approval_rows(b46, c4, walls)))
    return "".join(md)


def planes_table(r, pd, sr):
    md = ["\n### A11. Per plane and per unit, in summary (read_strip.json holds every value, under runs.CODE.planes and "
          "runs.CODE.site.dW_unit_L)\n\nPlanes 1 to N − 1, by the event's end; positive is downslope.\n\n"]
    rows = []
    for code in ["SS2", "SS5"] + sr.ORDER:
        lo, hi, up = plane_summary(r["runs"][code]["planes"])
        dw = r["runs"][code]["site"]["dW_unit_L"]
        rows.append([code, len(r["runs"][code]["planes"]), f(lo), f(hi), f(up), f(min(dw), 1), f(max(dw), 1)])
    md.append(table(["Run", "Planes", "Net, smallest [L/m]", "Net, largest [L/m]", "Upslope gross, largest [L/m]",
                     "ΔW per unit, smallest [L/m]", "ΔW per unit, largest [L/m]"], rows))
    return "".join(md)


EVIDENCE = ("deviation_partD_2pct/part_d_2pct.py", "reviewer/reviewer_notes.json", "reviewer/my_strip_check.py",
            "reviewer/my_strip_check.out", "reviewer/series_scan.py", "reviewer/series_scan.out",
            "reviewer/series_recompute.py", "reviewer/series_recompute.out")


def build(read_json, partd_json, k1_json, ledger, vdir):
    import strip_runs as sr
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(sr.__file__)), "reading_strip"))
    import read_strip as rs
    root = os.path.dirname(os.path.abspath(ledger))
    approvals = [os.path.join(root, n) for n in ("approval_B4_B6.json", "approval_C4.json")]
    evidence = [os.path.join(root, n) for n in EVIDENCE]
    notes = json.load(open(os.path.join(root, "reviewer", "reviewer_notes.json")))
    r, pd, k1, b46, c4 = (json.load(open(p)) for p in (read_json, partd_json, k1_json, *approvals))
    led = [json.loads(x) for x in open(ledger)]
    md = ["## Appendix: tables, generated by `reading_strip/strip_record_tables.py`, not edited\n\n",
          "### A1. Inputs\n\n",
          "Paths from the run folder `~/parflow-runs/unit2d_strip_tool/`.\n\n",
          table(["File", "sha256"], input_rows([read_json, partd_json, k1_json, ledger, *approvals, *evidence], root)),
          "\n", k1_tables(k1, led, vdir), gate_table(r, pd),
          screen_table(r, "k2", 1.0, "A4. K2, the mesh screen: A1 against SS2 (loam), SS5 against A2 (clay) (read_strip.json)"),
          screen_table(r, "k3", 0.25, "A5. K3, the largest step halved: A3 against SS2 (loam), A4 against SS5 (clay) (read_strip.json)"),
          cost_tables(r, pd, led, sr, rs), part_b(r, pd), part_c(r), part_d(r, pd, notes), part_e(r), planes_table(r, pd, sr),
          site_table(r, pd, sr), approvals_table(b46, c4, r)]
    return "".join(md)


B_RUNS = ("SS2 rerun (K1)", "B1", "B3", "SS1 rerun (part D)", "B5", "SS5 rerun (K1)", "B2", "B4", "SS4 rerun (part D)", "B6")
D_ROWS = ("Q, features", "Q, control", "Q, features − control", "Q, difference [% of rain]", "ΔW, features − control",
          "Peak rate [L/d per m], features", "Peak rate [L/d per m], control", "t10 [d], features", "t10 [d], control",
          "t50 [d], features", "t50 [d], control", "t90 [d], features", "t90 [d], control")


def body_tables(read_json, appendix):
    """The tables the record's body shows, by marker name: the gate summary, and excerpts of the appendix."""
    import strip_runs as sr
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(sr.__file__)), "reading_strip"))
    import read_strip as rs
    a = appendix
    return dict(
        GATES=gate_summary(json.load(open(read_json)), rs),
        B_COST=excerpt(a, "A6", "Wall / cap", rows=B_RUNS, cols=["Run", "Wall [s]", "Wall [h]", "Wall / cap", "Peak memory [MB]"]),
        B_STEPS=excerpt(a, "A6", "Cells", rows=B_RUNS, cols=["Run", "Cells", "Accepted", "Failed"]),
        B_RATIOS=excerpt(a, "A7", "log2 of the wall ratio"),
        B_WALLS=excerpt(a, "A7", "loam: walls [s]"),
        B_RUNOFF=excerpt(a, "A7", "Q [% of rain]", cols=None),
        C_REACH=excerpt(a, "A8", "Reach [units]"),
        C_SITE=_rows_where(excerpt(a, "A8", "Surface change [L/m]", cols=["Pair", "End", "Q [L/m]", "Q [% of rain]", "ΔW [L/m]"]),
                           1, "open − closed"),
        C_WATER=excerpt(a, "A8", "B_out [L/m]"),
        C_EXPORT=excerpt(a, "A8", "Q + B, open [L/m]"),
        D_SITE=excerpt(a, "A9", "[L/m] unless said", rows=D_ROWS),
        E_SITE=excerpt(a, "A10", "Row", cols=["Soil", "Row", "Q [L/m]", "Q [% of rain]", "ΔW [L/m]"]),
        APPROVALS=excerpt(a, "A13", "Projection"))


def _rows_where(md, column, value):
    lines = md.rstrip("\n").split("\n")
    keep = [x for x in lines[2:] if x.strip("|").split("|")[column].strip() == value]
    if not keep:
        raise KeyError(value)
    return "\n".join(lines[:2] + keep) + "\n"


def main(argv):
    if len(argv) != 6:
        raise SystemExit(__doc__)
    out = argv[5]
    if os.path.exists(out):
        raise SystemExit(f"{out} exists: a written table is not rewritten")
    text = build(*argv[:5])
    with open(out, "x") as fh:
        fh.write(text)
    print(out)


if __name__ == "__main__":
    main(sys.argv[1:])
