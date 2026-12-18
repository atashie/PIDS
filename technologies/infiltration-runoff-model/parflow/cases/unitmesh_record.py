#!/usr/bin/env python3
"""Part M's record numbers (registration 4d34358 §3, §4, §9.10) from ~/parflow-runs/unitmesh: every run's quantities, the
gates, and per series and quantity the reading (step- or tolerance-dependent; settled at L; inside the mark by estimate
at L; not established). Writes m_record.json to the path given. Reads only."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pf_logs  # noqa: E402
import unitcell_marks as mk  # noqa: E402
import unitcell_read as ur  # noqa: E402
import unitmesh_marks as mm  # noqa: E402

OUT = os.path.expanduser("~/parflow-runs/unitmesh/M")
L = 1000.0
S_TARGET = 28.57                                   # L/m: 95 % of the nominal store (§3)
S = os.environ.get("SETTING", "B1")
DIAG = [(1, 1), (2, 2), (4, 4), (8, 8)]


def tag(construction, storm, fed, lv, extra="", graded=False, soil="loam", setting=None):
    lvl = "graded" if graded else f"l{lv[0]}x{lv[1]}"
    return f"{construction}_{soil}_{storm}_{'fed' if fed else 'unfed'}_{lvl}_{setting or S}{extra}"


def fourth(main, fed):
    """The (8, 8) level of a loam diagonal: the K2 run if it completed, else the B1 run added after the K2 stall (§9.14;
    read as the fourth level because row 2b holds at (4, 4)). Returns (info, which)."""
    if main and main.get("outcome") == "completed":
        return main, S
    b = quantities(tag("unit", "long", fed, (8, 8), setting="B1"))
    if b and b.get("outcome") == "completed":
        return b, "B1 (added after the K2 stall)"
    return main, S


def geometry(root, man):
    """§2's checks on a graded run's own dumps: depths, the material of every cell, the layers, and the start."""
    from parflow.tools.io import read_pfb
    import unitcell as uc
    lay = ur.layout_of(man)
    r = man["rungs"][-1]
    wd = os.path.join(root, f"rung{r['rung']}")
    run0 = r["segments"][0]["name"]
    K = np.asarray(read_pfb(os.path.join(wd, f"{run0}.out.perm_x.pfb")))[:, 0, :]
    fill = np.zeros_like(K, bool)
    fill[np.ix_(lay.fill_layers(), lay.fill_cols(0))] = True
    zm = np.asarray(read_pfb(os.path.join(wd, f"{run0}.out.dz_mult.pfb")))[:, 0, :]
    P0 = np.asarray(read_pfb(os.path.join(wd, f"{run0}.out.press.00000.pfb")))[:, 0, :]
    return dict(depth_m=float(lay.dzk.sum()), fill_depth_m=float(lay.dzk[lay.fill_layers()].sum()),
                fill_layers=len(lay.fill_layers()), top_layer_m=float(lay.dzk[-1]),
                materials_match=bool(np.all((K == uc.FILL["Ks"]) == fill)),
                dz_mult_matches=bool(np.allclose(zm * man["grid"]["dz"], lay.dzk[:, None], rtol=0, atol=1e-15)),
                start_max_err_m=float(np.abs(P0 - (uc.Z_WT - lay.zc())[:, None]).max()),
                base_layer_m=float(lay.dzk[lay.fill_layers()[0]]))


def solves(root, man):
    r = man["rungs"][-1]
    out = {}
    for s in r["segments"]:
        log = os.path.join(root, f"rung{r['rung']}", f"{s['name']}.out.log")
        for x in pf_logs.kinsol_solves(pf_logs.kinsol_log_for(log)):
            out[x["path"]] = out.get(x["path"], 0) + 1
    return out


def quantities(t):
    root = os.path.join(OUT, t)
    if not os.path.exists(os.path.join(root, "manifest.json")):
        return None
    man = json.load(open(os.path.join(root, "manifest.json")))
    info = dict(tag=t, outcome=man["outcome"], wall_s=round(man["wall_s"], 1), rung=man["rungs"][-1]["rung"],
                solves=solves(root, man))
    if man["outcome"] != "completed":
        return info
    R = ur.read_run(root)
    tot = L * (R["stor_u"][:, 0] + R["pond_u"][:, 0])
    info["storage_change_max_L"] = float(np.abs(tot - tot[0]).max())
    if man.get("graded"):
        info["geometry"] = geometry(root, man)
    inp = np.cumsum(R["rain_step_unit"] + R["run_on"])
    info["balance_pct"] = 100 * float(np.abs(np.cumsum(R["run_resid"])).max() / inp[-1]) if inp[-1] > 0 else None
    info["runon_gap_L"] = L * abs(float(np.sum(R["run_on_applied"]) - np.sum(R["run_on"])))
    info["steps"] = int(len(R["dt"]))
    info["closure_m3"] = R["sub_chk_max"]
    q = {}
    rain_phases = [p[0] for p in man["phases"] if p[1] > 0]
    reads = [(n, i) for n, _t, i in R["phase_end"] if n in rain_phases] + [("end", R["phase_end"][-1][2])]
    ser = {"I": R["I"][:, 0], "Q": R["Q"]}
    if "C" in R:
        ser.update(C=R["C"][:, 0], Xout=R["X_wall_out"][:, 0] + R["X_base_out"][:, 0], Xnet=R["X_net"][:, 0])
        ser["CI"] = ser["C"] + ser["I"]
    else:
        ser["I_ch"] = R["I_chpos"][:, 0]
    for name, i in reads:
        for k, v in ser.items():
            q[f"{k}@{name}"] = L * float(np.sum(v[:i]))
    if "S_f" in R:
        sf = L * R["S_f"][:, 0]
        q["Sf_max"] = float(sf.max())
        q["t_Sf_28.57"] = mm.first_time(R["t"], sf, S_TARGET)
        q["psi_b_max"] = float(R["psi_b"][:, 0].max())
        q["p_top_f_max"] = float(np.max(R["p_top_f"]))
    eb = L * R["E_bins"].sum(axis=0)
    for b in range(len(eb)):
        q[f"bin{b + 1:02d}@end"] = float(eb[b])
    q["cell0@end"] = L * float(R["E_cell0"].sum())
    dreg = L * (R["regions"][-1] - R["regions"][0])
    for n, v in zip(R["region_names"], dreg):
        q[f"region_{n}@end"] = float(v)
    info["q"] = q
    if man["storm"] == "two" and "S_f" in R:
        mk.INTERIOR = [0]
        info["q2"] = mk.q2(R)[1]
        info["q3a"] = mk.q3a(R)[1]
    return info


def storm_end_of_capped(t):
    """A capped run whose storm phase completed (reviewer, 2026-12-18): its values at the storm's end, its balance there and
    its failed-solve share in the storm. Reported beside the series; not used in §4's rows."""
    root = os.path.join(OUT, t)
    if not os.path.exists(os.path.join(root, "manifest.json")):
        return None
    man = json.load(open(os.path.join(root, "manifest.json")))
    segs = man["rungs"][-1]["segments"]
    if man["outcome"] != "capped" or not segs or not segs[0]["complete"]:
        return None
    m2 = dict(man)
    m2["rungs"] = [dict(man["rungs"][-1], segments=[segs[0]])]          # the completed storm phase only
    import tempfile
    view = os.path.join(tempfile.mkdtemp(prefix="unitmesh_view_"), t)          # outside the run folder and the repository
    if not os.path.exists(view):
        os.makedirs(view)
        rg = f"rung{man['rungs'][-1]['rung']}"
        os.symlink(os.path.join(root, rg), os.path.join(view, rg))      # a read-only view; the run folder is not changed
    json.dump(m2, open(os.path.join(view, "manifest.json"), "w"))
    R = ur.read_run(view)
    i = R["phase_end"][0][2]
    inp = np.cumsum(R["rain_step_unit"] + R["run_on"])
    q = {"I@storm": L * float(np.sum(R["I"][:i, 0])), "Q@storm": L * float(np.sum(R["Q"][:i]))}
    if "C" in R:
        q.update({"C@storm": L * float(np.sum(R["C"][:i, 0])),
                  "Xout@storm": L * float(np.sum(R["X_wall_out"][:i, 0] + R["X_base_out"][:i, 0])),
                  "Xnet@storm": L * float(np.sum(R["X_net"][:i, 0]))})
        q["CI@storm"] = q["C@storm"] + q["I@storm"]
    ks = segs[0]["kinsol"]
    return dict(tag=t, label="capped run; storm phase completed; not used in §4's rows", q=q,
                balance_pct_storm=100 * float(np.abs(np.cumsum(R["run_resid"])).max() / inp[-1]),
                failed_solves_storm=f"{ks['failed']} of {ks['n']} ({100 * ks['failed'] / ks['n']:.0f} %)")


def kind(k):
    if k.startswith(("psi_b", "p_top")):
        return "head"
    if k.startswith("t_"):
        return "time"
    return "L"


def series_reading(levels_info, floors):
    """levels_info: [info or None] coarse to fine; floors: {quantity: floor or None}."""
    keys = set()
    for x in levels_info:
        if x and "q" in x:
            keys |= set(x["q"])
    out = {}
    for k in sorted(keys):
        vals = [(x["q"].get(k) if x and "q" in x else None) for x in levels_info]
        done = [v for v in vals if v is not None]
        if len(done) < 2:
            continue
        mark = {"L": mm.mark_L(done[-1]), "head": mm.MARK_HEAD, "time": mm.MARK_TIME}[kind(k)]
        st = mm.statement(vals, mark, floors.get(k))
        out[k] = dict(values=vals, diffs=[(None if a is None or b is None else b - a) for a, b in zip(vals, vals[1:])], **st)
    return out


def main(path):
    rec = dict(setting=S, runs={}, series={})
    diag_fed = [quantities(tag("unit", "long", True, lv)) for lv in DIAG]
    rec["fourth_fed"] = None
    if S != "B1":
        k2_88 = diag_fed[3]
        diag_fed[3], rec["fourth_fed"] = fourth(k2_88, True)
        if k2_88:
            rec["runs"][k2_88["tag"]] = k2_88
    chk = {e: quantities(tag("unit", "long", True, (4, 4), e)) for e in ("_dt0.5", "_tol1e-09")}
    chk2 = {e: quantities(tag("unit", "long", True, (2, 2), e)) for e in ("_dt0.5", "_tol1e-09")}
    base44 = diag_fed[2]
    floors = {}
    if base44 and "q" in base44:
        for k, v in base44["q"].items():
            a = chk["_dt0.5"]["q"].get(k) if chk["_dt0.5"] and "q" in chk["_dt0.5"] else None
            b = chk["_tol1e-09"]["q"].get(k) if chk["_tol1e-09"] and "q" in chk["_tol1e-09"] else None
            floors[k] = mm.num_floor(v, a, b) if v is not None else None
    rec["floors_44"] = floors
    rec["checks_22"] = {e: x for e, x in chk2.items()}
    rec["series"]["1 diagonal fed"] = series_reading(diag_fed, floors)
    diag_unfed = [quantities(tag("unit", "long", False, lv)) for lv in DIAG]
    rec["fourth_unfed"] = None
    if S != "B1":
        k2_88u = diag_unfed[3]
        diag_unfed[3], rec["fourth_unfed"] = fourth(k2_88u, False)
        if k2_88u:
            rec["runs"][k2_88u["tag"]] = k2_88u
    rec["series"]["3 diagonal unfed"] = series_reading(diag_unfed, floors)
    rec["capped_storm_end"] = storm_end_of_capped(tag("unit", "long", False, (8, 8)))
    depth = [diag_fed[0]] + [quantities(tag("unit", "long", True, (1, z))) for z in (2, 4, 8)]
    across = [diag_fed[0]] + [quantities(tag("unit", "long", True, (x, 1))) for x in (2, 4, 8)]
    unit0 = [quantities(tag("unit0", "long", False, (1, z))) for z in (1, 2, 4, 8)]
    graded = quantities(tag("unit", "long", True, (1, 1), graded=True))
    norain = quantities(tag("unit", "norain", False, (1, 1), graded=True))
    two = [quantities(tag("unit", "two", True, lv)) for lv in DIAG[:3]]
    rec["series"]["4 depth only (reported)"] = series_reading(depth, {})
    rec["series"]["5 across only (reported)"] = series_reading(across, {})
    rec["series"]["6 UNIT-0 depth (reported)"] = series_reading(unit0, {})
    rec["series"]["8 two-storm"] = series_reading(two, {})
    clay_fed = [quantities(tag("unit", "long", True, lv, soil="clay")) for lv in DIAG[:3]]
    clay_unfed = [quantities(tag("unit", "long", False, lv, soil="clay")) for lv in DIAG[:3]]
    rec["series"]["9 clay fed"] = series_reading(clay_fed, {})
    rec["series"]["9 clay unfed"] = series_reading(clay_unfed, {})
    b1_diag = [quantities(tag("unit", "long", True, lv, setting="B1")) for lv in DIAG[:3]]
    for x in clay_fed + clay_unfed + b1_diag:
        if x:
            rec["runs"][x["tag"]] = x
    for x in diag_fed + diag_unfed + depth[1:] + across[1:] + unit0 + two + [graded, norain] + list(chk.values()) + list(chk2.values()):
        if x:
            rec["runs"][x["tag"]] = x
    # the graded level against (1, 8) and against the diagonal's finest completed level
    g = {}
    if graded and "q" in graded:
        fine = next((x for x in reversed(diag_fed) if x and "q" in x), None)
        d18 = depth[3]
        for k, v in graded["q"].items():
            row = {}
            for name, ref in (("vs_1x8", d18), ("vs_finest_diagonal", fine)):
                if ref and "q" in ref and ref["q"].get(k) is not None and v is not None:
                    r = ref["q"][k]
                    mark = {"L": mm.mark_L(r), "head": mm.MARK_HEAD, "time": mm.MARK_TIME}[kind(k)]
                    row[name] = dict(diff=v - r, mark=mark, inside=bool(abs(v - r) <= mark))
            g[k] = row
    rec["graded"] = g
    if norain and "q" not in norain and norain.get("outcome") == "completed":
        pass
    rec["norain_graded"] = norain
    json.dump(rec, open(path, "w"), indent=1, default=float)
    return rec


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(OUT, "m_record.json"))
