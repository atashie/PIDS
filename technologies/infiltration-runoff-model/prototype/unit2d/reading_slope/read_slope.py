#!/usr/bin/env python3
"""The sloped test's reader and gates (registration 68de303 §3, §4; build addendum §9): per cell, the strip and the chain (and,
for the two 10 % cells, the screen runs) with J0, J5, J2, J3, J4 and J6, the outcome by the first row that applies, the 2 %
soils' word, and §3's reported values. Reads only; writes a JSON (never over one that exists).

The gates are the chain test's (chain_gates, 48e5bd2 §3, §4) where this registration takes them over: J0 is H0 with the
slope term in every metered flow (verify_chain/compare.h0_strip, chain9.h0_chain with each unit's own start); J2 is H2 with
its tail screen (chain_gates.h2), with the condition each observable passes by; J4 is H4 (chain_gates.h4: the half-step chain
within a quarter of the mark of the chain at the registered step); J5 is H5 (complete, not capped, no step under 1e-7 d
after a failed attempt). New here: J3, a two-level screen, every gated reading of the chain at the working mesh within the
mark of the chain at the other level, the F2 chain the comparator (loam: F2 against F1; clay: F1 against F2); J6, the
chain's own process wall (one run, alone) at most 600 s for a long storm and 1,200 s for a two-storm. The end's crossings
are read against the comparator's final outflow (the strip in J2, the F2 chain in J3, the registered step in J4).

Reported, not gated (§3): per plane of each strip, the gross subsurface flow each way and the net by the event's end; per
unit, the change of soil water (pore and specific storage) over the event in strip and chain; per cell, the chain against
the level chain of the archive at the same soil, mesh and storm (C6, C3, C4), as differences in the gated readings (end
crossings against the cell's strip's final); bin 6 per unit for the chains (the strip does not meter bins); the costs.
Usage: read_slope.py OUT_JSON"""
import csv
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "verify_chain"))
import case  # noqa: E402
import chain9  # noqa: E402
import chain_gates as cg  # noqa: E402
import chain_read as cr  # noqa: E402
import compare as vc  # noqa: E402
import slope_runs  # noqa: E402
import strip9  # noqa: E402
from model import Model  # noqa: E402

L = 1000.0
ROOT = slope_runs.ROOT
ARCHIVE = os.path.expanduser("~/parflow-runs/unit2d_chain")
READINGS = {"long": ("storm", "end"), "two": ("s1", "gap", "s2", "end")}
OUTCOMES = ("Incomplete", "Chain fails", "Mesh or step dependence not excluded", "Too slow", "Pass")
# cell: (strip, chain, soil, storm, S)
CELLS = {"L2-long": ("SS1", "SC1", "loam", "long", 0.02), "L10-long": ("SS2", "SC2", "loam", "long", 0.10),
         "L2-two": ("SS3", "SC3", "loam", "two", 0.02), "K2-long": ("SS4", "SC4", "clay", "long", 0.02),
         "K10-long": ("SS5", "SC5", "clay", "long", 0.10), "K2-two": ("SS6", "SC6", "clay", "two", 0.02)}
# the 10 % cells' screens: J3 (test, the F2 comparator), J4 (the half-step chain, the chain at the registered step)
SCREENS = {"L10-long": dict(j3=("SC7", "SC2"), j4=("SC9", "SC2")), "K10-long": dict(j3=("SC5", "SC8"), j4=("SC10", "SC5"))}
LEVEL_ARCHIVE = {"L2-long": "C6_chain_loam_long_F2", "L10-long": "C6_chain_loam_long_F2", "K2-long": "C3_chain_clay_long_F1",
                 "K10-long": "C3_chain_clay_long_F1", "K2-two": "C4_chain_clay_two_F1"}


def run_name(code):
    return slope_runs.read_name(code)


def _cap(d):
    p = d + ".cap.json"
    return json.load(open(p)) if os.path.exists(p) else None


def _landing_share(d, accepted):
    p = os.path.join(d, "steps.csv")
    if not os.path.exists(p) or not accepted:
        return None
    rows = [r for r in csv.DictReader(open(p)) if r["ok"] == "1"]
    return sum(int(r["landing"]) for r in rows) / max(len(rows), 1)


def strip_info(code):
    d = os.path.join(ROOT, run_name(code))
    p, cap = os.path.join(d, "summary.json"), _cap(d)
    if not os.path.exists(p) or cap is None:
        return dict(dir=d, exists=False, complete=False, j0=dict(ok=False), j5=False)
    s = json.load(open(p))
    out = dict(dir=d, exists=True, outcome=s["outcome"], wall_s=cap.get("wall_s"), capped=bool(cap.get("capped")),
               steps=s.get("accepted"), failed=s.get("failed"), failed_by_reason=s.get("failed_by_reason"),
               fallback=s.get("fallback_uses"), smallest_after_fail=s.get("smallest_step_after_failure"),
               landing_share=_landing_share(d, s.get("accepted")))
    out["j0"] = vc.h0_strip(d) if not out["capped"] else dict(ok=False, why="capped: no J0 reading")
    out["j5"] = bool(cg.h5_one(s["outcome"], s["smallest_step_after_failure"], capped=out["capped"]))
    out["complete"] = bool(out["j5"] and out["j0"]["ok"])
    return out


def chain_info(code):
    d = os.path.join(ROOT, run_name(code))
    p, cap = os.path.join(d, "chain.json"), _cap(d)
    if not os.path.exists(p) or cap is None:
        return dict(dir=d, exists=False, complete=False, j0=dict(ok=False), j5=False)
    ch = json.load(open(p))
    units = []
    for k in range(1, 10):
        q = os.path.join(d, f"u{k}", "summary.json")
        if os.path.exists(q):
            u = json.load(open(q))
            units.append(dict(unit=k, outcome=u["outcome"], wall_s=u["wall_s"], steps=u["accepted"], failed=u["failed"],
                              failed_by_reason=u["failed_by_reason"], fallback=u["fallback_uses"],
                              smallest_after_fail=u["smallest_step_after_failure"],
                              landing_share=u["landing_steps"] / max(u["accepted"], 1)))
    capped = bool(cap.get("capped"))
    out = dict(dir=d, exists=True, outcome=ch["outcome"], wall_s=cap.get("wall_s"), capped=capped, units=units)
    out["j0"] = chain9.h0_chain(d) if ch["outcome"] == "completed" and not capped else dict(ok=False, why="not complete: no J0")
    out["j5"] = bool(ch["outcome"] == "completed" and not capped and len(units) == 9
                     and all(cg.h5_one(u["outcome"], u["smallest_after_fail"]) for u in units))
    out["complete"] = bool(out["j5"] and out["j0"]["ok"])
    return out


def chain_levels(code, ref_final_L=None):
    d = os.path.join(ROOT, run_name(code))
    units = [cr.unit_quantities(os.path.join(d, f"u{k}")) for k in range(1, 10)]
    return units, cr.unit_end(os.path.join(d, "u9"), ref_final_L=ref_final_L)


def j3(test, comp, readings):
    """Every required reading of `test` within the whole mark of `comp` (the F2 chain): |test - comp| / mark(comp) <= 1."""
    (ut, et), (uc, ec) = test, comp
    e = {}
    for k in range(9):
        a, b = (ut[k] if k < len(ut) else {}), (uc[k] if k < len(uc) else {})
        for key in cg.required_unit_keys(readings):
            e[f"u{k + 1} {key}"] = cg._e(key, a.get(key, "missing"), b.get(key, "missing"))
    for key in cg.required_end_keys(ec, readings):
        e[f"end {key}"] = cg._e(key, et.get(key, "missing"), ec.get(key, "missing"))
    return dict(ok=bool(all(v <= 1.0 for v in e.values())), e=e, worst=max(e.items(), key=lambda kv: kv[1]) if e else None)


def j6(wall_s, storm):
    if wall_s is None:
        return False
    return bool(wall_s <= (600.0 if storm == "long" else 1200.0))


def tail_conditions(e):
    """Per observable, the tail screen's condition it passes by: the first (max e of units 7-9 <= 2 max e of units 3-5), the
    second (every e of units 3-9 <= 0.25), both, or neither."""
    out = {}
    keys = sorted({k.split(" ", 1)[1] for k in e if k.startswith("u")}, key=lambda s: list(e).index(f"u1 {s}"))
    for key in keys:
        es = [e[f"u{u} {key}"] for u in range(1, 10)]
        far, near, mid = max(es[6:9]), max(es[2:5]), max(es[2:9])
        c1 = bool(math.isfinite(far) and far <= 2 * near)
        c2 = bool(math.isfinite(mid) and mid <= 0.25)
        out[key] = "both" if c1 and c2 else "first only" if c1 else "second only" if c2 else "neither"
    return out


def cell_outcome(c):
    if not c["complete"]:
        return OUTCOMES[0]
    if not c["j2"]:
        return OUTCOMES[1]
    if c["j3"] is not None and not (c["j3"] and c["j4"]):
        return OUTCOMES[2]
    if not c["j6"]:
        return OUTCOMES[3]
    return OUTCOMES[4]


def by_soil_and_slope(outcomes):
    """§4: loam 2 % and clay 2 % read "Pass" only if both their long and two-storm cells pass; the 10 % cells as they are."""
    w = {}
    for soil, p in (("loam", "L"), ("clay", "K")):
        two = {c: outcomes[c] for c in (f"{p}2-long", f"{p}2-two")}
        bad = [f"{c}: {o}" for c, o in two.items() if o != "Pass"]
        w[f"{soil} 2 %"] = "Pass" if not bad else f"not Pass ({'; '.join(bad)})"
        w[f"{soil} 10 %"] = outcomes[f"{p}10-long"]
    return w


def _strip_soil_change(si):
    """Per unit, the change of pore and specific storage over the event [L/m]: the series' last row against the start."""
    d = si["dir"]
    st = json.load(open(os.path.join(d, "settings.json")))
    sm = strip9.StripMesh(case.make_mesh(st["unit_mesh"]), st["n_units"])
    model = Model(sm, st["soil"], True, st["mode"], st["eps"], slope=st["slope"], sheet_slope=st["sheet_slope"])
    u0 = case.initial_state(model)
    model.residual(u0, u0, 1e-6, 0.0, 0.0, jac=False)
    stor0 = strip9.StripMeters(model, sm, u0).st0["stor"]
    end = np.load(os.path.join(d, "series.npz"))["stor"][-1]
    return list(L * (np.asarray(end) - stor0))


def reported(cell, si, ci, readings):
    out = {}
    s = json.load(open(os.path.join(si["dir"], "summary.json")))
    last = list(s["readings"])[-1]
    r = s["readings"][last]
    out["planes"] = [dict(plane=k, gross_pos_L=r["plane_sub_pos"][k], gross_neg_L=r["plane_sub_neg"][k],
                          net_L=r["plane_sub_pos"][k] - r["plane_sub_neg"][k]) for k in range(1, 9)]
    chain_change, bin6 = [], []
    for k in range(1, 10):
        u = json.load(open(os.path.join(ci["dir"], f"u{k}", "summary.json")))
        x = u["readings"][list(u["readings"])[-1]]
        chain_change.append(sum(x["regions_change"].values()))
        bin6.append(x["bins"][6])
    out["soil_water_change_L"] = dict(strip=_strip_soil_change(si), chain=chain_change)
    out["bin6_chain_L"] = bin6
    out["bin6_strip"] = "not metered by the strip (§3)"
    out["costs"] = dict(strip={k: si.get(k) for k in ("wall_s", "steps", "failed", "failed_by_reason", "fallback",
                                                       "smallest_after_fail", "landing_share")},
                        chain=dict(wall_s=ci.get("wall_s"), units=ci.get("units")))
    arch = LEVEL_ARCHIVE.get(cell)
    if arch:
        se = cr.strip_end(si["dir"])
        cu, ce = chain_levels(CELLS[cell][1], ref_final_L=se["final_L"])
        ad = os.path.join(ARCHIVE, arch)
        au = [cr.unit_quantities(os.path.join(ad, f"u{k}")) for k in range(1, 10)]
        ae = cr.unit_end(os.path.join(ad, "u9"), ref_final_L=se["final_L"])
        diff = {}
        for k in range(9):
            for key in cg.required_unit_keys(readings):
                a, b = cu[k].get(key, "missing"), au[k].get(key, "missing")
                diff[f"u{k + 1} {key}"] = (None if isinstance(a, str) or isinstance(b, str) or a is None or b is None else a - b)
        for key in cg.required_end_keys(ae, readings):
            a, b = ce.get(key), ae.get(key)
            diff[f"end {key}"] = None if a is None or b is None else a - b
        out["level_archive"] = dict(name=arch, difference=diff)
    else:
        out["level_archive"] = None
    return out


def read_cell(cell):
    scode, ccode, soil, storm, S = CELLS[cell]
    readings = READINGS[storm]
    si, ci = strip_info(scode), chain_info(ccode)
    res = dict(cell=cell, soil=soil, storm=storm, slope=S, strip=si, chain=ci, j2=None, j3=None, j4=None)
    screens = SCREENS.get(cell)
    runs_ok = si["complete"] and ci["complete"]
    if screens:
        res["screens"] = {c: chain_info(c) for c in sorted({x for pair in screens.values() for x in pair} - {ccode})}
        runs_ok = runs_ok and all(x["complete"] for x in res["screens"].values())
    if si["complete"] and ci["complete"]:
        su, se = cr.strip_quantities(si["dir"]), cr.strip_end(si["dir"])
        cu, ce = chain_levels(ccode, ref_final_L=se["final_L"])
        h = cg.h2(cu, ce, su, se, readings=readings)
        h["tail_conditions"] = tail_conditions(h["e"])
        res["j2"] = h
        res["reported"] = reported(cell, si, ci, readings)
    if screens and runs_ok:
        t, c = screens["j3"]
        comp = chain_levels(c)
        res["j3"] = j3(chain_levels(t, ref_final_L=comp[1]["final_L"]), comp, readings)
        t, c = screens["j4"]
        comp = chain_levels(c)
        res["j4"] = cg.h4(chain_levels(t, ref_final_L=comp[1]["final_L"]), comp, readings)
    res["j6"] = j6(ci.get("wall_s") if ci["exists"] and not ci.get("capped") else None, storm)
    flags = dict(complete=bool(runs_ok), j2=bool(res["j2"] and res["j2"]["ok"]),
                 j3=(None if not screens else bool(res["j3"] and res["j3"]["ok"])),
                 j4=(None if not screens else bool(res["j4"] and res["j4"]["ok"])), j6=res["j6"])
    res["flags"] = flags
    res["outcome"] = cell_outcome(flags)
    return res


def main(out):
    if os.path.exists(out):
        raise SystemExit(f"{out} exists: a written JSON is not rewritten")
    res = {c: read_cell(c) for c in CELLS}
    outcomes = {c: r["outcome"] for c, r in res.items()}
    final = dict(cells=res, outcomes=outcomes, by_soil_and_slope=by_soil_and_slope(outcomes))
    json.dump(final, open(out, "w"), indent=1, default=float)
    for c, o in outcomes.items():
        print(f"{c}: {o}")
    print(final["by_soil_and_slope"])
    return final


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(sys.argv[1])
