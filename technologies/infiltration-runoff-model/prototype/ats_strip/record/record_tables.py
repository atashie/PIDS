#!/usr/bin/env python3
"""The record's tables from the 14 readings: the marks, the counts and the outcome words of registration c671c95 §5-§7,
and the settings check of §3. It reads the reader's JSON files and each run's saved settings. It writes tables.md and
tables.json, never over an older one.

  record_tables.py OUTDIR [--missing CODE ...]"""
import argparse
import hashlib
import json
import math
import os
import shlex

import read_all as ra

LAUNCH = os.path.join(ra.WORK, "reviewer", "launch_lines_v3.txt")
LAUNCH_SHA = "6c5aa7be5fc6f50a687a5f073f6a199631c0032d1c9a17bd0b3f61fb9ee70c9d"
HEAD = "c671c959306211a04a097295e879268cdc79106b"
READER_SHA = {"read_case.py": "cb274e75b7f5defae55d5af44c3746db5a7053a108aa86c2415061e320772f06",
              "spec.py": "d3cca8bf4d0b00dd6fea470071cbf681bf658f5374b2dcc27d74a4794572457c",
              "chain_read.py": "61b31227c49fd37caa03d28359a1f7ae0e4dd6d5adf4e4092fe8a78978396414"}
MARK_H = dict(loam=17.05, clay=12.55)                                            # [L], §6: fixed, not recomputed
WIDE = 54.0                                                                      # [L], 2 % of the rain
H_REF = dict(primary_loam=-852.28, samemesh_loam=-846.48, primary_clay=-627.42)  # §2
TIMES = ("t10", "t50", "t90")
GATE = dict(completed="G1", rain="G2", start_water="G3", start_surface_water="G3", books="G4", series="G5", readings="G6")
NOT_SHOWN = ("What no outcome shows: one storm, one start, one geometry, nine units, 10 %. Agreement of two codes that "
             "share the equations, the parameters and the mesh is not agreement with field behaviour.")
READING = (("Q", "site", "Q_L"), ("dW", "site", "dW_L"), ("dSurf", "site", "dSurf_L"), ("peak", "end", "peak"),
           ("t10", "end", "t10"), ("t50", "end", "t50"), ("t90", "end", "t90"))
UNIT_KEYS = ("C@end", "Xin@end", "Xout@end", "Sf_max", "t95", "psi_b_max")
# pair: soil, fills run, its comparator, control run, its comparator, title
PAIRS = dict(
    primary_loam=("loam", "L1", "SS2", "L2", "D1", "Loam, primary: ATS F1 against in-house F2"),
    primary_clay=("clay", "C1", "SS5", "C2", "D2", "Clay, primary: ATS F1 against in-house F1"),
    samemesh_loam=("loam", "L1", "A1", "L2", "ctlF1", "Loam, same mesh: ATS F1 against in-house F1"),
    screen_F0=("loam", "L3", "SS2", "L4", "D1", "Loam, screen: ATS F0 against in-house F2"),
    screen_tol7=("loam", "L5", "SS2", "L6", "D1", "Loam, screen: ATS F0, tolerance 1e-7, against in-house F2"),
    face_rule=("loam", "L7", "SS2", "L8", "D1", "Loam, ATS with the in-house face rule against in-house F2"),
    face_rule_samemesh=("loam", "L7", "A1", "L8", "ctlF1", "Loam, ATS with the in-house face rule against in-house F1"))
SCREEN = "ATS checked on two meshes (F0, F1) and, on F0 only, at a tighter nonlinear tolerance"
SENSITIVE = "ATS result sensitive to mesh or tolerance"
CLAY_ALWAYS = ["no ATS mesh or tolerance check for clay", "no ATS run with the in-house face rule for clay"]


def _sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def launch_lines(path=LAUNCH):
    """run name -> the settings its launch command spells out."""
    if _sha(path) != LAUNCH_SHA:
        raise SystemExit(f"{path} is not the registered launch file")
    out = {}
    for line in open(path):
        if not line.strip():
            continue
        v = shlex.split(line)
        i = [n for n, x in enumerate(v) if x.endswith("/run_ats.py")][0]
        name, rest = v[i + 1], v[i + 2:]
        control = "--control" in rest
        rest = [x for x in rest if x != "--control"]
        f = dict(zip(rest[0::2], rest[1::2], strict=True))
        spec = dict(soil=f["--soil"], level=int(f["--level"]), n_units=int(f["--n-units"]), features=not control,
                    nltol=float(f["--nltol"]), kr=f["--kr"], max_dt=float(f["--max-dt"]), precon=f["--precon"],
                    min_its=int(f["--min-its"]), partitioner=f["--partitioner"], kr_smooth=float(f["--kr-smooth"]))
        out[name] = dict(spec=spec, cap_s=int(f["--cap"]), ranks=int(f["--ranks"]), kind=f["--kind"],
                         concurrent=int(f["--concurrent"]))
    return out


def e_value(key, ats, ref):
    """|ATS - in-house| / mark (§6, d4df945's marks)."""
    if key in TIMES:
        if ats is None and ref is None:
            return 0.0
        if ats is None or ref is None:
            return math.inf
        return abs(ats - ref) / 0.005
    if key == "peak":
        return abs(ats - ref) / (0.05 * abs(ref))
    return abs(ats - ref) / max(0.02 * abs(ref), 0.5)


def outcome_word(difference, mark):
    """§7; difference = H(ATS) - H(in-house) [L], None when the pair gives no comparison."""
    if difference is None:
        return "No comparison"
    if abs(difference) / mark <= 1.0:
        return "Agrees within the mark"
    if abs(difference) <= WIDE:
        return "Agrees within 2 % of rain"
    return "Disagrees"


def _settings_differ(run_dir, want):
    """§3: the saved settings against the launch command."""
    st = json.load(open(os.path.join(run_dir, "settings.json")))
    spec = json.load(open(os.path.join(run_dir, "spec.json")))
    out = []
    for where, have in (("settings.json", st["spec"]), ("spec.json", spec)):
        for k, v in want["spec"].items():
            text = f"{k}: saved {have.get(k)!r}, launch {v!r}"
            if have.get(k) != v and text not in out:
                out.append(text)
    for k in ("cap_s", "ranks", "kind", "concurrent"):
        if st.get(k) != want[k]:
            out.append(f"{k}: saved {st.get(k)!r}, launch {want[k]!r}")
    return out


def _load_run(code, runs_dir, out_dir, missing, want):
    """One run: its reads by comparator, its gate status, its run facts."""
    if code in missing:
        return dict(status="missing", ok=False, settings_differ=[], facts={}), {}
    run_dir = os.path.join(runs_dir, ra.RUNS[code])
    reads, errors, verdicts = {}, {}, {}
    for c, k in ra.READS:
        if c != code:
            continue
        path, err = os.path.join(out_dir, ra.out_name(c, k)), os.path.join(out_dir, ra.error_name(c, k))
        if os.path.exists(path) == os.path.exists(err):
            raise SystemExit(f"{code} against {k}: need one of {path} or its error file; a run is missing only if declared")
        if os.path.exists(err):
            lines = [x for x in open(err).read().splitlines() if x.strip()]
            errors[k], verdicts[k] = lines[-1] if lines else "no text", None
            continue
        r = json.load(open(path))
        for f, sha in READER_SHA.items():
            if r["files"][f] != sha:
                raise SystemExit(f"{path}: {f} is not the registered one")
        if r["mode"] != "full" or os.path.basename(r["run"]) != ra.RUNS[code]:
            raise SystemExit(f"{path}: not the full reading of {ra.RUNS[code]}")
        if "comparator" in r and r["comparator"]["dir"] != os.path.abspath(ra.COMPARATORS[k]):
            raise SystemExit(f"{path}: read against {r['comparator']['dir']}, not {k}")
        reads[k], verdicts[k] = r, {g: v["ok"] for g, v in r["gates"].items()}
    if len({json.dumps(v, sort_keys=True) for v in verdicts.values()}) != 1:
        raise SystemExit(f"{code}: the two readings disagree on the gates: {verdicts} {errors}")
    st = json.load(open(os.path.join(run_dir, "settings.json")))
    done = json.load(open(os.path.join(run_dir, "done.json")))
    facts = dict(rc=done.get("rc"), capped=done.get("capped"), wall_s=done.get("wall_s"),
                 on_mains_after=done.get("on_mains_after"), manifest_unchanged=done.get("manifest_unchanged"),
                 leftover_ats=done.get("leftover_ats"), head=st["manifest"]["head"],
                 tree_clean=st["manifest"]["tree_clean"], head_is_registration=st["manifest"]["head"] == HEAD)
    if errors:
        status, ok = f"fails: reader error: {next(iter(errors.values()))}", False
        if done.get("capped"):
            status = "capped; " + status
    else:
        r = next(iter(reads.values()))
        if r["files"]["obs.dat"] != done.get("outputs", {}).get("obs.dat", r["files"]["obs.dat"]):
            raise SystemExit(f"{code}: obs.dat is not the file the run ended with")
        failed = [g for g, v in r["gates"].items() if not v["ok"]]
        ok = not failed
        status = "all gates pass" if ok else "fails: " + ", ".join(f"{GATE[g]} {g}" for g in failed)
        if done.get("capped"):
            status, ok = "capped; " + status, False
        facts.update(accepted=r["cost"]["accepted"], failure_lines=r["cost"]["failure_lines"],
                     dt_median_s=(r["cost"]["dt_s"] or {}).get("median"),
                     books_imbalance_L=r["gates"]["books"]["imbalance_L"],
                     start_water_relative=r["gates"]["start_water"]["relative"],
                     exchange_minus_storage_L=r["residuals"]["exchange_minus_storage_L"],
                     fill_balance_L=r["residuals"].get("fill_balance_L"),
                     not_reached=r["gates"]["readings"].get("not_reached"))
    return dict(status=status, ok=ok, settings_differ=_settings_differ(run_dir, want), facts=facts), reads


def _pair(name, runs, reads):
    soil, fc, fk, cc, ck, title = PAIRS[name]
    out = dict(title=title, soil=soil, runs=[fc, cc], comparators=[fk, ck], mark=MARK_H[soil], H_ats=None, H_ref=None,
               difference=None, e=None, readings=[], outside=[], Q_difference={})
    bad = [c for c in (fc, cc) if not runs[c]["ok"]]
    if bad:
        out["no_comparison"] = "; ".join(f"{c}: {runs[c]['status']}" for c in bad)
        return out
    a, b = reads[fc][fk], reads[cc][ck]
    out["H_ats"] = a["ats"]["site"]["Q_L"] - b["ats"]["site"]["Q_L"]
    out["H_ref"] = a["comparator"]["site"]["Q_L"] - b["comparator"]["site"]["Q_L"]
    if name in H_REF and abs(out["H_ref"] - H_REF[name]) > 0.011:
        raise SystemExit(f"{name}: in-house H {out['H_ref']:.3f} is not the registered {H_REF[name]}")
    out["difference"] = out["H_ats"] - out["H_ref"]
    out["e"] = abs(out["difference"]) / out["mark"]
    for part, r in (("fills", a), ("control", b)):
        out["Q_difference"][part] = r["differences"]["site"]["Q_L"]
        for key, group, field in READING:
            ats, ref = r["ats"][group][field], r["comparator"][group][field]
            e = e_value(key, ats, ref)
            out["readings"].append(dict(name=f"{part} {key}", ats=ats, ref=ref,
                                        difference=None if ats is None or ref is None else ats - ref,
                                        e=None if math.isinf(e) else e))
    out["outside"] = [x["name"] for x in out["readings"] if x["e"] is None or x["e"] > 1]
    return out


def _units(name, runs, reads):
    """Per unit of the fills run: descriptive (§6); a unit whose fill balance exceeds 0.5 L is flagged (§5 G4)."""
    _soil, fc, fk = PAIRS[name][:3]
    if not runs[fc]["ok"]:
        return []
    r = reads[fc][fk]
    bal = r["residuals"]["fill_balance_L"]
    return [dict(unit=k, fill_balance_L=bal[k], flagged=abs(bal[k]) > 0.5,
                 readings={key: dict(ats=r["ats"]["units"][k][key], ref=r["comparator"]["units"][k][key])
                           for key in UNIT_KEYS})
            for k in range(len(bal))]


def build(runs_dir, out_dir, missing=()):
    want = launch_lines()
    runs, reads = {}, {}
    for code, name in ra.RUNS.items():
        runs[code], reads[code] = _load_run(code, runs_dir, out_dir, missing, want[name])
    pairs = {name: _pair(name, runs, reads) for name in PAIRS}
    qs = lambda c, k: reads[c][k]["ats"]["site"]["Q_L"] if runs[c]["ok"] else None       # noqa: E731
    sub = lambda a, b: None if a is None or b is None else a - b                         # noqa: E731
    base = pairs["screen_F0"]["H_ats"]
    screen = dict(H_mesh=sub(pairs["primary_loam"]["H_ats"], base), H_tol=sub(pairs["screen_tol7"]["H_ats"], base),
                  Q={"mesh fills": sub(qs("L1", "SS2"), qs("L3", "SS2")),
                     "mesh control": sub(qs("L2", "D1"), qs("L4", "D1")),
                     "tol fills": sub(qs("L5", "SS2"), qs("L3", "SS2")),
                     "tol control": sub(qs("L6", "D1"), qs("L4", "D1"))})
    flags = []
    if any(v is not None and abs(v) > MARK_H["loam"] for v in (screen["H_mesh"], screen["H_tol"])):
        flags.append(SENSITIVE)
    incomplete = [f"({PAIRS[n][1]}, {PAIRS[n][3]})" for n in ("primary_loam", "screen_F0", "screen_tol7")
                  if pairs[n]["H_ats"] is None]
    if incomplete:
        flags.append("ATS screen incomplete: " + ", ".join(incomplete))
    fr = pairs["face_rule"]
    face = dict(H_ats=fr["H_ats"], H_ref=fr["H_ref"], difference=fr["difference"], e=fr["e"],
                H_minus_upstream=sub(fr["H_ats"], pairs["primary_loam"]["H_ats"]),
                Q_minus_upstream=dict(fills=sub(qs("L7", "SS2"), qs("L1", "SS2")),
                                      control=sub(qs("L8", "D1"), qs("L2", "D1"))),
                no_comparison=fr.get("no_comparison"))
    p, c = pairs["primary_loam"], pairs["primary_clay"]
    soils = dict(loam=dict(word=outcome_word(p["difference"], p["mark"]), flags=flags, screen=screen, face_rule=face,
                           same_mesh_H_difference=pairs["samemesh_loam"]["difference"]),
                 clay=dict(word=outcome_word(c["difference"], c["mark"]), flags=list(CLAY_ALWAYS)))
    units = {n: _units(n, runs, reads) for n in ("primary_loam", "samemesh_loam", "primary_clay")}
    return dict(runs=runs, pairs=pairs, soils=soils, units=units)


def _n(v, d=2):
    if v is None:
        return "-"
    if isinstance(v, bool):
        return "yes" if v else "no"
    return f"{v:.{d}f}" if isinstance(v, float) else str(v)


def _table(head, rows):
    cell = lambda x: str(x).replace("|", "\\|")                                     # noqa: E731
    return ["| " + " | ".join(cell(x) for x in head) + " |", "|" + "---|" * len(head)] + \
           ["| " + " | ".join(cell(x) for x in r) + " |" for r in rows] + [""]


def markdown(r):
    pairs, loam, clay = r["pairs"], r["soils"]["loam"], r["soils"]["clay"]
    s, f = loam["screen"], loam["face_rule"]
    fig = lambda v: "no figure" if v is None else f"{_n(v)} L"                         # noqa: E731
    L = ["## Outcome", ""]
    for soil, p, key in (("Loam", loam, "primary_loam"), ("Clay", clay, "primary_clay")):
        q = pairs[key]
        words = ([SCREEN] if key == "primary_loam" else []) + p["flags"]
        L.append(f"**{soil}: {p['word']}.**" + "".join(f" {w}." for w in words))
        if "no_comparison" in q:
            L.append(f"Reason: {q['no_comparison']}.")
        else:
            L.append(f"H(ATS) = {_n(q['H_ats'])} L, H(in-house) = {_n(q['H_ref'])} L, difference {_n(q['difference'])} L, "
                     f"mark {q['mark']} L, e = {_n(q['e'])}.")
            L.append(f"Single-run readings with e > 1: {len(q['outside'])} of 14"
                     + (f" ({', '.join(q['outside'])})." if q["outside"] else "."))
            L.append("Q difference, ATS minus in-house: "
                     + ", ".join(f"{k} run {_n(v)} L" for k, v in q["Q_difference"].items()) + ".")
        if key == "primary_loam":
            L.append(f"Same mesh: H(ATS) - H(in-house F1) = {_n(p['same_mesh_H_difference'])} L.")
            L.append(f"Screen: H(L1,L2) - H(L3,L4) = {fig(s['H_mesh'])}, H(L5,L6) - H(L3,L4) = {fig(s['H_tol'])}.")
            if f["no_comparison"]:
                L.append(f"ATS with the in-house face rule: no comparison ({f['no_comparison']}).")
            else:
                L.append(f"ATS with the in-house face rule: H(L7,L8) = {fig(f['H_ats'])}, difference "
                         f"{fig(f['difference'])} against in-house F2, e = {_n(f['e'])}. "
                         f"H(L7,L8) - H(L1,L2) = {fig(f['H_minus_upstream'])}.")
        L.append("")
    L += [NOT_SHOWN, "", "## Headline H", ""]
    L += _table(["comparison", "H ATS [L]", "H in-house [L]", "difference [L]", "mark [L]", "e", "readings with e > 1"],
                [[p["title"], _n(p["H_ats"]), _n(p["H_ref"]), _n(p["difference"]), p["mark"], _n(p["e"]),
                  "no comparison" if "no_comparison" in p else f"{len(p['outside'])} of 14"] for p in pairs.values()])
    L += ["## ATS screen (loam only)", "", SCREEN + ".", ""]
    L += _table(["figure", "H(L1,L2) - H(L3,L4)", "H(L5,L6) - H(L3,L4)"], [["H [L]", _n(s["H_mesh"]), _n(s["H_tol"])]]
                + [[f"Q, {k} run [L]", _n(s["Q"][f"mesh {k}"]), _n(s["Q"][f"tol {k}"])] for k in ("fills", "control")])
    L += ["## ATS with the in-house face rule (loam only)", ""]
    if f["no_comparison"]:
        L += [f"No comparison: {f['no_comparison']}.", ""]
    else:
        L += [f"H(L7,L8) = {_n(f['H_ats'])} L against {_n(f['H_ref'])} L in-house: difference {_n(f['difference'])} L, "
              f"e = {_n(f['e'])}. H(L7,L8) - H(L1,L2) = {_n(f['H_minus_upstream'])} L.", "",
              "Written prediction (§3, difference 5): with the in-house face rule each loam run gives about 80 L more "
              "outflow, and H is about 5 L less negative. Measured Q(arithmetic mean) - Q(upstream): fills "
              f"{_n(f['Q_minus_upstream']['fills'])} L, control {_n(f['Q_minus_upstream']['control'])} L.", ""]
    L += ["## Single-run readings", "", "Volumes in L per m of width, peak in L/d per m, times in d. "
          "e = |ATS - in-house| / mark. \"-\" in a time column is \"not reached\".", ""]
    for p in pairs.values():
        L += [f"### {p['title']}", ""]
        if "no_comparison" in p:
            L += [f"No comparison: {p['no_comparison']}.", ""]
            continue
        dec = lambda n: 4 if n.split()[1] in TIMES else 2                                # noqa: E731
        L += _table(["reading", "ATS", "in-house", "difference", "e"],
                    [[x["name"], _n(x["ats"], dec(x["name"])), _n(x["ref"], dec(x["name"])),
                      _n(x["difference"], dec(x["name"])), "> 1 (not reached in one)" if x["e"] is None else _n(x["e"])]
                     for x in p["readings"]])
    L += ["## Runs, gates and settings", ""]
    L += _table(["run", "gates", "exit", "capped", "wall [s]", "steps", "failure lines", "books [L]", "start water, "
                 "relative", "exchange - storage [L]", "settings as launched", "head c671c95, clean", "on mains",
                 "manifest unchanged"],
                [[ra.RUNS[c], g["status"], _n(g["facts"].get("rc")), _n(g["facts"].get("capped")),
                  _n(g["facts"].get("wall_s"), 0), _n(g["facts"].get("accepted")), _n(g["facts"].get("failure_lines")),
                  _e(g["facts"].get("books_imbalance_L")), _e(g["facts"].get("start_water_relative")),
                  _e(g["facts"].get("exchange_minus_storage_L")),
                  "-" if not g["facts"] else "yes" if not g["settings_differ"] else "NO: " + "; ".join(g["settings_differ"]),
                  _n(g["facts"].get("head_is_registration") and g["facts"].get("tree_clean")),
                  _n(g["facts"].get("on_mains_after")), _n(g["facts"].get("manifest_unchanged"))]
                 for c, g in r["runs"].items()])
    L += ["## Per unit (descriptive)", "", "ATS / in-house. Volumes in L per m of width, psi_b in m, t95 in d. "
          "A fill balance over 0.5 L in absolute value is flagged.", ""]
    for name, units in r["units"].items():
        if not units:
            continue
        L += [f"### {pairs[name]['title']}", ""]
        L += _table(["unit"] + list(UNIT_KEYS) + ["fill balance [L]"],
                    [[u["unit"]] + [f"{_n(u['readings'][k]['ats'], 4 if k in ('t95', 'psi_b_max') else 2)} / "
                                    f"{_n(u['readings'][k]['ref'], 4 if k in ('t95', 'psi_b_max') else 2)}"
                                    for k in UNIT_KEYS]
                     + [_e(u["fill_balance_L"]) + (" FLAG" if u["flagged"] else "")] for u in units])
    return "\n".join(L)


def _e(v):
    return "-" if v is None else f"{v:.2g}"


def write(result, out_dir):
    with open(os.path.join(out_dir, "tables.json"), "x") as f:
        json.dump(result, f, indent=1)
    with open(os.path.join(out_dir, "tables.md"), "x") as f:
        f.write(markdown(result))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out")
    ap.add_argument("--missing", nargs="*", default=[])
    a = ap.parse_args(argv)
    write(build(ra.WORK, a.out, tuple(a.missing)), a.out)
    print(os.path.join(a.out, "tables.md"))


if __name__ == "__main__":
    main()
