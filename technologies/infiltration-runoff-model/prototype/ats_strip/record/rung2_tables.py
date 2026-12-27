#!/usr/bin/env python3
"""Rung 2, loam: one sloped unit in both codes (plan_v2.md, sha256 6537fdfc...). Diagnostic: it gives no outcome word.
It reads the four one-unit readings of read_case.py, the in-house runs' caps and summaries, and for plan §7 the saved
nine-unit outputs. It writes one new file, never over an older one.

  rung2_tables.py OUT.md"""
import hashlib
import json
import os
import sys

sys.dont_write_bytecode = True
import numpy as np

STRIP = "/Users/arik/github/PIDS/technologies/infiltration-runoff-model/prototype/ats_strip"
sys.path[:0] = [STRIP, STRIP + "/record"]
import read_case as rc  # noqa: E402
import record_tables as rt  # noqa: E402
import spec as sp  # noqa: E402

W = os.path.expanduser("~/parflow-runs/ats_strip")
RUNS = dict(U1="U1_loam_F1_N1_S0.1", U2="U2_loam_F1_N1_S0.1_control", L1=rt.ra.RUNS["L1"], L2=rt.ra.RUNS["L2"])
PILOTS = dict(U1="smoke_loam_F1_N1_s1", U2="smoke_loam_F1_N1_s1c")
MESHES = ("F1", "F2")
NINE = dict(F1=("A1", "ctlF1"), F2=("SS2", "D1"))                # nine-unit comparators: (fills, control)
PLAN_NINE = dict(F1=(-2.93, -4.72, 1.79), F2=(-3.18, -5.61, 2.43))          # plan §3: (Q fills, Q control, H) [L]
IMBALANCE_L = 0.3
GATE_NOTE = ("In-house gate as read here: the domain and unit entries of worst_imbalance_L, and the fill entry only for "
             "a run with fills. In a control there is no fill cell and no fill face, so the fill entry is the surface "
             "intake over the fill footprint (strip9.py:176-177), not an imbalance. The plan's words were 'worst "
             "imbalance at most 0.3 L'; this reading was made after the runs.")
CFG = dict(r2=W + "/rung2", ats=W, rec=W + "/record", nine=rt.ra.COMPARATORS)
CLASS_TEXT = dict(
    same="about the per-unit size (0.5 <= r <= 1.5). This points to something each unit does (infiltration).",
    smaller="much smaller, or the other sign (r < 0.5). This points to something that builds along the slope (run-on, "
            "routing).",
    more="more than the strip's average (r > 1.5). The strip takes part of it back, or this unit (wettest start) is not "
         "typical. This run cannot tell which.")
CAVEATS = ("Read these figures with two facts. (1) The one unit is the last, wettest unit of the strip, and it gets no "
           "run-on. (2) The meanings of r were written with the step 1 per-unit figures known: fill-top intake 3.8 to "
           "4.9 L lower in ATS in every unit.")


def need(ok, message):
    if not ok:
        raise SystemExit(message)


def load(path):
    with open(path) as f:
        return json.load(f)


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def inhouse_dir(cfg, mesh, control):
    return f"{cfg['r2']}/inhouse_loam_{mesh}_N1_S0.1" + ("_control" if control else "")


def read_path(cfg, code, mesh):
    return f"{cfg['r2']}/{code}.vs_inhouse_{mesh}.json"


def ats_spec(control):
    return sp.Spec(soil="loam", level=1, n_units=1, features=not control, nltol=1e-6, kr=sp.KR[0], max_dt=43.2,
                   precon="amesos: klu", min_its=7, partitioner="", kr_smooth=2e-5).to_dict()


def klass(r):
    return "more" if r > 1.5 else "same" if r >= 0.5 else "smaller"


def row(key, ats, ref):
    """(ATS, in-house, ATS - in-house, e) with the registration's marks."""
    return ats, ref, None if ats is None or ref is None else ats - ref, rt.e_value(key, ats, ref)


def one_read(cfg, code, mesh):
    """One ATS run against one in-house run: the reading, the failed gates, both walls and imbalances."""
    control = code == "U2"
    path, d, run = read_path(cfg, code, mesh), inhouse_dir(cfg, mesh, control), os.path.join(cfg["ats"], RUNS[code])
    r = load(path)
    need(r["mode"] == "full" and os.path.basename(r["run"]) == RUNS[code] and r["spec"] == ats_spec(control),
         f"{path}: not the full reading of {RUNS[code]} with the plan's settings")
    for f, want in rt.READER_SHA.items():
        need(r["files"][f] == want, f"{path}: {f} is not the registered one")
    need(r["files"]["obs.dat"] == sha(run + "/obs.dat"), f"{path}: obs.dat changed since the read")
    failed = [f"ATS {code}: gate {g}" for g, v in r["gates"].items() if not v["ok"]]
    if "comparator" in r:
        need(r["comparator"]["dir"] == os.path.abspath(d) and r["comparator"]["unit_mesh"] == mesh,
             f"{path}: not read against {d}")
        need(r["files"]["comparator/summary.json"] == sha(d + "/summary.json"),
             f"{path}: the in-house summary.json changed since the read")
    cap = load(d + ".cap.json")
    w = load(d + "/summary.json")["worst_imbalance_L"]
    fill = [float(x) for x in w.get("fill", [])]
    worst = float(np.max(np.abs([w["domain"], *w.get("unit", []), *([] if control else fill)])))
    name = os.path.basename(d)
    if not (cap["returncode"] == 0 and cap["capped"] is False):
        failed.append(f"{name}: exit {cap['returncode']}, capped {cap['capped']}")
    if not worst <= IMBALANCE_L:
        failed.append(f"{name}: worst imbalance {worst:.3g} L, over {IMBALANCE_L} L")
    books = r["gates"].get("books", {}).get("imbalance_L")
    return r, failed, dict(ats_wall=r["cost"]["wall_s"], wall=cap["wall_s"], worst=worst, books=books,
                           ungated=float(np.max(np.abs(fill))) if control and fill else None)


def nine_read(cfg, code, comp):
    return load(f"{cfg['rec']}/{RUNS[code]}.vs_{comp}.json")


def nine_ninth(cfg, mesh, plan):
    fills, control = (nine_read(cfg, c, k)["differences"]["site"]["Q_L"] for c, k in zip(("L1", "L2"), NINE[mesh]))
    out = dict(fills=fills / 9, control=control / 9, H=(fills - control) / 9)
    if plan:
        need(all(abs(a - b) <= 0.006 for a, b in zip(out.values(), plan[mesh])),
             f"the nine-unit figures on {mesh} are not the plan's: {out}")
    return out


def per_unit(cfg, mesh):
    """Plan §7, post hoc: each unit's change of subsurface water in the nine-unit pairs, ATS - in-house [L]."""
    out = {}
    for part, code, comp in zip(("fills", "control"), ("L1", "L2"), NINE[mesh]):
        r = nine_read(cfg, code, comp)
        path, summary = os.path.join(cfg["ats"], RUNS[code], "obs.dat"), cfg["nine"][comp] + "/summary.json"
        need(r["files"]["obs.dat"] == sha(path), f"{path}: changed since the step 1 read")
        need(r["files"]["comparator/summary.json"] == sha(summary), f"{summary}: changed since the step 1 read")
        o = rc.load_obs(path)
        ats = [sum(float(o[c][-1] - o[c][0]) for c in (f"wc_soil_{k}", f"wc_fill_{k}") if c in o) / sp.NM * rc.L
               for k in range(9)]
        diff = np.array(ats) - np.array(load(summary)["site"]["dW_unit_L"])
        need(abs(diff.sum() - r["differences"]["site"]["dW_L"]) < 0.01,
             f"{code} against {comp}: the units do not add up to the site's storage difference")
        out[part] = diff.tolist()
    return out


def fmt(key, v):
    if v is None:
        return "not reached"
    return f"{v:.4f}" if key in rt.TIMES else f"{v:.4g}" if key == "peak" else f"{v:.2f}"


def line(key, x):
    ats, ref, diff, e = x
    return [fmt(key, ats), fmt(key, ref), "-" if diff is None else fmt(key, diff), f"{e:.2f}"]


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(r) + " |" for r in rows] + [""]


def build(cfg, plan_nine=None):
    text = ["# Rung 2, loam: one sloped unit in both codes (plan_v2.md 6537fdfc). Diagnostic: no outcome word.", ""]
    figures, runs, reads = {}, [], {}
    for mesh in MESHES:
        both = {c: one_read(cfg, c, mesh) for c in ("U1", "U2")}
        reads[mesh] = both
        failed = both["U1"][1] + both["U2"][1]
        figures[mesh] = dict(failed=failed, nine_ninth=nine_ninth(cfg, mesh, plan_nine))
        if not failed:
            u1, u2 = both["U1"][0], both["U2"][0]
            for part, r in (("fills", u1), ("control", u2)):
                figures[mesh][part] = {name: row(name, r["ats"][g][k], r["comparator"][g][k])
                                       for name, g, k in rt.READING}
            q = lambda who: u1[who]["site"]["Q_L"] - u2[who]["site"]["Q_L"]         # noqa: E731
            figures[mesh]["H"] = row("H", q("ats"), q("comparator"))
    text += ["## Runs and gates", ""]
    for code in ("U1", "U2"):
        cost = reads["F1"][code][2]
        gates = [x for x in reads["F1"][code][1] + reads["F2"][code][1] if x.startswith("ATS")]
        runs.append([RUNS[code], f"{cost['ats_wall']:.0f}", "; ".join(dict.fromkeys(gates)) or "all pass",
                     "-" if cost["books"] is None else f"{cost['books']:.3g}"])
    for mesh in MESHES:
        for code in ("U1", "U2"):
            cost = reads[mesh][code][2]
            name = os.path.basename(inhouse_dir(cfg, mesh, code == "U2"))
            bad = [x for x in reads[mesh][code][1] if x.startswith(name + ":")]
            extra = "" if cost["ungated"] is None else f" (fill entry {cost['ungated']:.3g}, not gated)"
            runs.append([name, f"{cost['wall']:.0f}", "; ".join(bad) or "all pass", f"{cost['worst']:.3g}{extra}"])
    text += table(["run", "wall [s]", "gates", "imbalance [L] (ATS books; in-house worst)"], runs)
    text += [GATE_NOTE, ""]
    for code in ("U1", "U2"):
        a, b = sha(os.path.join(cfg["ats"], RUNS[code], "obs.dat")), sha(os.path.join(cfg["ats"], PILOTS[code], "obs.dat"))
        word = "identical to the pilot" if a == b else "DIFFERENT from the pilot"
        text.append(f"- {RUNS[code]} obs.dat: {word} {PILOTS[code]} (run {a[:12]}, pilot {b[:12]}).")
    text.append("")
    for mesh in MESHES:
        f = figures[mesh]
        same = " (same mesh)" if mesh == "F1" else " (loam working mesh)"
        text += [f"## One unit, ATS F1 against in-house {mesh}{same}", ""]
        if f["failed"]:
            text += ["No comparison: " + "; ".join(f["failed"]) + ".", ""]
            continue
        head = ["reading", "fills: ATS", "in-house", "ATS - in-house", "e", "control: ATS", "in-house",
                "ATS - in-house", "e"]
        text += table(head, [[n, *line(n, f["fills"][n]), *line(n, f["control"][n])] for n, _g, _k in rt.READING])
        text += table(["pair", "H: ATS", "in-house", "ATS - in-house", "e"], [["H [L]", *line("H", f["H"])]])
    figures["r"] = None
    if not figures["F1"]["failed"]:
        f = figures["F1"]
        one = dict(fills=f["fills"]["Q"][2], control=f["control"]["Q"][2], H=f["H"][2])
        figures["r"] = {k: one[k] / f["nine_ninth"][k] for k in one}
    text += ["## r = one-unit difference / (nine-unit difference / 9), on F1", "", CAVEATS, ""]
    if figures["r"] is None:
        text += ["No comparison on F1, so no r figure.", ""]
    else:
        names = dict(fills="Q fills", control="Q control", H="H")
        classes = {k: klass(v) for k, v in figures["r"].items()}
        text += table(["quantity", "one unit [L]", "nine units / 9 [L]", "r", "class"],
                      [[names[k], f"{one[k]:.2f}", f"{figures['F1']['nine_ninth'][k]:.2f}", f"{v:.2f}", classes[k]]
                       for k, v in figures["r"].items()])
        if len(set(classes.values())) == 1:
            text += ["All three: " + CLASS_TEXT[classes["H"]], "No class names a cause.", ""]
        else:
            text += ["The three figures fall in different classes, so there is no single reading."]
            text += [f"- {names[k]}: {CLASS_TEXT[c]}" for k, c in classes.items()]
            text += ["No class names a cause.", ""]
    f = figures["F2"]
    if not f["failed"]:
        one = dict(fills=f["fills"]["Q"][2], control=f["control"]["Q"][2], H=f["H"][2])
        text += ["For F2 (no class is assigned):", ""]
        text += table(["quantity", "one unit [L]", "nine units / 9 [L]"],
                      [[n, f"{one[k]:.2f}", f"{f['nine_ninth'][k]:.2f}"]
                       for k, n in (("fills", "Q fills"), ("control", "Q control"), ("H", "H"))])
    figures["per_unit"] = {mesh: per_unit(cfg, mesh) for mesh in MESHES}
    p = figures["per_unit"]
    text += ["## Post hoc (plan §7, no run): change of subsurface water per unit, nine-unit pairs, ATS - in-house [L]", ""]
    cols = [p[m][part] for m in MESHES for part in ("fills", "control")]
    text += table(["unit (0 is upslope)", "fills, F1", "control, F1", "fills, F2", "control, F2"],
                  [[str(k), *[f"{c[k]:.2f}" for c in cols]] for k in range(9)]
                  + [["sum", *[f"{sum(c):.2f}" for c in cols]]])
    return "\n".join(text), figures


def write(out, cfg, plan_nine=None):
    if os.path.exists(out):
        raise FileExistsError(out)
    text, _ = build(cfg, plan_nine)
    with open(out, "x") as f:
        f.write(text)


def main(argv):
    need(len(argv) == 1, __doc__)
    write(argv[0], CFG, PLAN_NINE)
    print(f"{argv[0]}: written")


if __name__ == "__main__":
    main(sys.argv[1:])
