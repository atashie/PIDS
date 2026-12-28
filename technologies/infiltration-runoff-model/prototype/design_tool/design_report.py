"""The design tool's report (step 2 plan §1-§4): each run's gates (strip_gates, unchanged), the strip's totals with and
without fills, the storm screen, the level and the fixed text. It reads only: build() gives report.json's content and
markdown() the text of report.md."""
import csv
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import design_case as dc  # noqa: E402  (puts unit2d and its readers on the path)
import chain_gates as cg  # noqa: E402
import chain_read as cr  # noqa: E402
import read_strip as rs  # noqa: E402
import strip_gates as sg  # noqa: E402

CONTROL_SCREENED = dict(loam=True, clay=True)               # per soil, from validation/sanity/strip_control_screen__2026-12-28.md
LEVELS = dict(
    A="**Level A: screened.** The run with fills passed one mesh screen and one step screen.",
    B="**Level B: completed only.** A run like this completed with its balances and readings. Its accuracy was not checked.",
    C="**Level C: OUTSIDE the qualified range.** Nothing shows how good this result is.")
CONTROL_LINE = ("The reduction rests on a control run without fills. The control is outside the K0-K5 statement.")
SCREENED_LINE = "Control screened at nine units (long storm, 10 %)."
TIMES_LINE = ("In the ATS check, t10, t50 and t90 missed their mark of 0.005 d in both soils (loam 0.0175 to 0.0223 d, "
              "clay 0.0056 to 0.0083 d). The peak met its mark.")
NOT_MEASURED = "None of these figures was measured for this storm."
TRUST = """How far to trust these numbers. These are not error bounds. Nothing is compared with field data.

- Another code (ATS) gave less outflow than this model, by 0.8 to 1.9 % of the rain. The cause is not found.
- ATS gave a smaller reduction, by 0.2 to 0.8 % of the rain.
- ATS reached 10, 50 and 90 % of the outflow 8 to 32 minutes later. The ATS figures come from one case: 9 units, 10 %, long storm. The loam ATS result depends on its mesh.
- The start is a level water table 0.35 m above the base. One lower table (0.15 m) changed the outflow by 0.4 to 0.6 % of the rain and the reduction by 0.3 to 0.5 % (9 units, 10 %).
- The downslope end is closed. An open end changed the last one or two units by more than a mark, and lowered the outlet outflow by 0.4 to 2.7 % of the rain (10 %, 9 and 36 units). The total that left the strip was higher."""
FIXED_INPUTS = ("Fixed: a fill 0.25 m wide and 0.3125 m deep in each 1 m unit, Manning n 0.05, a level water table 0.35 m "
                "above the base at mid-length of the lowest nine units, a closed downslope end.")


def _json(path):
    return json.load(open(path)) if os.path.exists(path) else None


def _cap(d):
    return _json(d.rstrip("/") + ".cap.json") or {}


def _reached_h(d):
    """The time of the last accepted step, from steps.csv (a killed run has it; its last line can be cut)."""
    p, t = os.path.join(d, "steps.csv"), 0.0
    if os.path.exists(p):
        for row in csv.DictReader(open(p)):
            if row.get("ok") == "1":
                t = float(row["t"])
    return 24.0 * t


def _k0_reason(k):
    if "why" in k:
        return k["why"]
    bad = [] if k["domain_ok"] else [f"domain {k['domain_L']:.3g} L/m, limit {k['domain_limit_L']:.3g}"]
    bad += [f"unit {u['unit']}: {u['unit_L']:.3g} L/m, its fill {u['fill_L']:.3g} L/m, limit {u['limit_L']:.3g}"
            for u in k["units"] if not u["ok"]]
    return "a balance is over its limit (" + "; ".join(bad[:3]) + ")"


def _why_not_valid(d, v, total_h):
    if v.get("why") == "missing":
        return "missing"
    cap, s = _cap(d), _json(os.path.join(d, "summary.json"))
    if cap.get("capped"):
        head = f"K4: capped at {cap['cap_s']:.0f} s"
    elif s is None:
        head = f"K4: no summary, the run ended early (exit code {cap.get('returncode')})"
    elif s.get("outcome") != "completed":
        head = f"K4: stalled ({s.get('outcome')})"
    else:
        parts = []
        if not v["k0"]["ok"]:
            parts.append("K0: " + _k0_reason(v["k0"]))
        if not v["k4"]["ok"]:
            k = v["k4"]
            parts.append(k.get("why") and "K4: " + k["why"] or
                         f"K4: exit code {k['returncode']}, wall {k['wall_s']} s, cap {k['cap_s']} s, smallest step after a "
                         f"failure {k['smallest_step_after_failure']} d")
        if not v["k5"]["ok"]:
            k = v["k5"]
            parts.append(f"K5: readings missing {k['missing'][:3]}, not finite {k['nonfinite'][:3]}, wrong size {k['size'][:3]}")
        head = ". ".join(parts)
    return f"{head}. Time reached: {_reached_h(d):.1f} h of {total_h:.1f} h"


def pair_e(a, b, control):
    """read_strip.pair_e with the run's own reading times (b is the comparator); for a control without S_f max, psi_b max
    and t95, which do not exist without fills (as read_control.pair_e)."""
    st = _json(os.path.join(b, "settings.json"))
    tags, n = tuple(cr.tag(p[0]) for p in st["phases"]), st["n_units"]
    ua, ub = cr.strip_quantities(a), cr.strip_quantities(b)
    if len(ua) != n or len(ub) != n:
        raise ValueError(f"{a} and {b} have {len(ua)} and {len(ub)} units, not {n}")
    final = cr.strip_end(b)["final_L"]
    ea, eb = cr.strip_end(a, ref_final_L=final), cr.strip_end(b, ref_final_L=final)
    keys = [k for k in cg.required_unit_keys(tags) if not (control and k in cg.UNIT_SCALARS)]
    e = {f"u{i + 1} {k}": cg._e(k, ua[i].get(k, "missing"), ub[i].get(k, "missing")) for i in range(n) for k in keys}
    e.update({f"end {k}": cg._e(k, ea.get(k, "missing"), eb.get(k, "missing")) for k in cg.required_end_keys(eb, tags)})
    return e


def screen_pairs(c):
    """(name, run under test, comparator, control, limit in marks). Mesh: the finer mesh is the comparator, as in K2; step:
    the registered step is the comparator, as in K3."""
    base = "" if dc.base_is_case(c) else "screen/base_"
    test, comp = ("screen/mesh_", base) if c["soil"] == "loam" else (base, "screen/mesh_")
    out = []
    for part, control in (("features", False), ("control", True)):
        label = "without fills" if control else "with fills"
        out.append((f"mesh, {label}", test + part, comp + part, control, 1.0))
        out.append((f"step, {label}", "screen/half_" + part, base + part, control, 0.25))
    return out


def _screen(out, c, not_launched, total_h):
    pairs = screen_pairs(c)
    bad = []
    for key in sorted({k for p in pairs for k in p[1:3]}):
        d = os.path.join(out, key)
        v = sg.valid(d)
        if not v["ok"]:
            bad.append(f"{key or 'case'}: {not_launched.get(key) or _why_not_valid(d, v, total_h)}")
    if bad:
        return dict(result="not evaluated: " + "; ".join(bad), evaluated=False, n_outlet=0, pairs={})
    res = {}
    for name, a, b, control, limit in pairs:
        e = pair_e(os.path.join(out, a), os.path.join(out, b), control)
        res[name] = dict(runs=[a, b], limit=limit, n_readings=len(e), n_outlet=sum(k.startswith("end ") for k in e),
                         over={k: v for k, v in e.items() if v > limit}, worst=list(max(e.items(), key=lambda kv: kv[1])))
    n_outlet = sum(p["n_outlet"] for p in res.values())
    n_over = sum(len(p["over"]) for p in res.values())
    empty = sum(p["n_outlet"] == 0 for p in res.values())
    if empty == len(res):
        result = "no outflow to compare" + (f", and {n_over} other readings over the mark" if n_over else "")
    elif n_over:
        result = "not passed"
    elif empty:
        result = f"pass on the readings compared; {empty} of {len(res)} pairs had no outflow to compare"
    else:
        result = "pass"
    return dict(result=result, evaluated=True, n_outlet=n_outlet, pairs=res)


def _outlet(d):
    """The outflow at the downslope end, in mm/h over the strip and hours; no times or peak under 0.5 L/m in all."""
    end = cr.strip_end(d)
    n = _json(os.path.join(d, "settings.json"))["n_units"]
    q_end = float(np.load(os.path.join(d, "series.npz"))["q_out"][-1])
    flows = end["final_L"] >= 0.5
    out = dict(peak_mm_h=end["peak"] / 24.0 / n if flows else None, end_rate_mm_h=1000.0 * q_end / 24.0 / n,
               final_L=end["final_L"])
    for k in ("t10", "t50", "t90"):
        out[k + "_h"] = 24.0 * end[k] if flows and end[k] is not None else None
    return out


def _totals(sf, sc, length):
    rain = sf["rain_L"]
    rows = [("Rain", rain), ("Outflow with fills", sf["Q_L"]), ("Outflow without fills (control)", sc["Q_L"]),
            ("Reduction (control minus fills)", sc["Q_L"] - sf["Q_L"]),
            ("Stored water dW, with fills", sf["dW_L"]), ("Stored water dW, without fills", sc["dW_L"]),
            ("Change of water on the surface, with fills", sf["dSurf_L"]),
            ("Change of water on the surface, without fills", sc["dSurf_L"])]
    return [dict(name=k, L_per_m=v, mm=v / length, percent_of_rain=100.0 * v / rain) for k, v in rows]


def build(out, c, screen=False, not_launched=None, expected=None):
    not_launched = not_launched or {}
    total_h = 24.0 * sum(d for _n, _r, d in c["phases"])
    level, why = dc.level(c)
    runs, commit = {}, None
    for run in dc.runs(c, screen):
        key = run["key"]
        d = os.path.join(out, key)
        v, cap, s = sg.valid(d), _cap(d), _json(os.path.join(d, "summary.json"))
        r = dict(ok=v["ok"], wall_s=cap.get("wall_s"), cap_s=cap.get("cap_s", run["cap"]),
                 retried_steps=None if s is None else s.get("failed"),
                 gates={k: v[k]["ok"] for k in ("k0", "k4", "k5")} if "k0" in v else None)
        if not v["ok"]:
            r["why"] = not_launched.get(key) or _why_not_valid(d, v, total_h)
        st = _json(os.path.join(d, "settings.json"))
        commit = commit or (st and st["git"]["head"])
        runs[key] = r
    valid = runs["features"]["ok"] and runs["control"]["ok"]
    rep = dict(valid=valid, level=level, level_reasons=why, control_screened=CONTROL_SCREENED[c["soil"]],
               case=dict(soil=c["soil"], slope_percent=c["slope_percent"], length_m=c["length_m"], storm=c["storm_name"],
                         preset=c["preset"], storm_text=dc.describe_storm(c), phases=[list(p) for p in c["phases"]]),
               expected=None if expected is None else dict(how=expected[0], wall_s=expected[1]),
               commit=commit, runs=runs)
    if valid:
        site = {k: _json(os.path.join(out, k, "summary.json"))["site"] for k in ("features", "control")}
        for k in ("features", "control"):
            runs[k].update(site=site[k], outlet=_outlet(os.path.join(out, k)))
        rep["totals"] = _totals(site["features"], site["control"], c["length_m"])
        rep["reduction_L"] = site["control"]["Q_L"] - site["features"]["Q_L"]
    if screen:
        rep["screen"] = _screen(out, c, not_launched, total_h)
    return rep


def _whole(v):
    return "-" if v is None else str(int(round(v)))


def _one(v):
    return "-" if v is None else f"{round(v, 1) + 0.0:.1f}"          # + 0.0: no "-0.0"


def _pair_line(name, p):
    outlet = f"{p['n_outlet']} outlet readings compared" if p["n_outlet"] else "no outflow to compare"
    over = len(p["over"])
    tail = f", {over} reading{'' if over == 1 else 's'} over it" if over else ""
    return f"- {name}: {outlet}, largest e {p['worst'][1]:.3g} at {p['worst'][0]} (limit {p['limit']:g} mark){tail}"


def _table(head, rows):
    lines = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    return lines + ["| " + " | ".join(str(x) for x in r) + " |" for r in rows]


def markdown(rep):
    case = rep["case"]
    if rep["valid"]:
        lines = [LEVELS[rep["level"]]]
        lines += [f"- {w}" for w in rep["level_reasons"]]
        lines += ["", CONTROL_LINE + (" " + SCREENED_LINE if rep["control_screened"] else "")]
    else:
        lines = ["**NOT VALID. No totals and no reduction are shown.**", ""]
        lines += [f"- {k}: {rep['runs'][k]['why']}" for k in ("features", "control") if not rep["runs"][k]["ok"]]
    sc = rep.get("screen")
    if sc:
        lines += ["", f"Storm screened at nine units, 10 %: {sc['result']}"]
        lines += [_pair_line(name, p) for name, p in sc["pairs"].items()]
    lines += ["", "## Case", "",
              f"- soil {case['soil']}, slope {case['slope_percent']:g} %, length {case['length_m']} m",
              f"- storm {case['storm_text']}", f"- {FIXED_INPUTS}"]
    if rep["valid"]:
        lines += ["", "## Totals of the strip", ""]
        lines += _table(["", "L per m of width", "mm over the strip", "% of rain"],
                        [[t["name"], _whole(t["L_per_m"]), _one(t["mm"]), _whole(t["percent_of_rain"])]
                         for t in rep["totals"]])
        f, c = (rep["runs"][k]["outlet"] for k in ("features", "control"))
        rows = [("Peak outflow rate [mm/h]", "peak_mm_h"), ("10 % of the outflow reached [h]", "t10_h"),
                ("50 % of the outflow reached [h]", "t50_h"), ("90 % of the outflow reached [h]", "t90_h"),
                ("Outflow rate at the end of the window [mm/h]", "end_rate_mm_h")]
        lines += ["", "## Outflow at the downslope end", ""]
        lines += _table(["", "with fills", "without fills"], [[n, _one(f[k]), _one(c[k])] for n, k in rows])
        lines += ["", TIMES_LINE]
    lines += ["", "## Limits", ""] + ([] if case["preset"] else [NOT_MEASURED, ""]) + [TRUST]
    lines += ["", "## Runs", ""]
    mark = {True: "pass", False: "FAIL"}
    lines += _table(["Run", "K0", "K4", "K5", "Retried steps", "Wall [s]", "Cap [s]"],
                    [[k] + [mark[r["gates"][g]] if r["gates"] else "-" for g in ("k0", "k4", "k5")]
                     + [_whole(r["retried_steps"]), _whole(r["wall_s"]), _whole(r["cap_s"])] for k, r in rep["runs"].items()])
    exp = rep["expected"]
    if exp:
        text = "not measured for this storm" if exp["wall_s"] is None else f"{exp['wall_s']:.0f} s ({exp['how']})"
        lines += ["", f"Run time of the run with fills, expected before the start: {text}."]
    lines += ["", f"Commit: {rep['commit']}"]
    return "\n".join(lines) + "\n"
