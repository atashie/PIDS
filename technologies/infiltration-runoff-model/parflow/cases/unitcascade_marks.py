#!/usr/bin/env python3
"""The unit-cascade test's marks (docs/plans/2026-12-18-unit-cascade-test-registration.md §4, §9.5) and record numbers.
Every quantity in L/m. Agreement: within 2 % or under 0.5 L/m. Reads ~/parflow-runs/unitcascade and the reference strips
in ~/parflow-runs/unitcell (read only); writes cascade_record.json to the path given."""
import glob
import json
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import unitcell_read as ur  # noqa: E402

REF = os.path.expanduser("~/parflow-runs/unitcell")
OUT = os.path.expanduser("~/parflow-runs/unitcascade")
L = 1000.0
FRAC, FLOOR = 0.02, 0.5
KEYS = ("C", "I", "Xout", "Xnet")
_cache = {}


def agree(v, ref, frac=FRAC, floor=FLOOR):
    return bool(abs(v - ref) <= frac * abs(ref) or abs(v - ref) < floor)


def load(path):
    if path not in _cache:
        _cache[path] = ur.read_run(path)
    return _cache[path]


def series(R, key, u):
    if key == "Xout":
        v = R["X_wall_out"][:, u] + R["X_base_out"][:, u]
    elif key == "Xnet":
        v = R["X_net"][:, u]
    else:
        v = R[key][:, u]
    return L * np.cumsum(v)


def at_readings(R, u):
    """{phase: {key: cumulative value}} at the phase ends of R for unit index u."""
    out = {}
    for name, _t, i in R["phase_end"]:
        out[name] = {k: float(series(R, k, u)[i - 1]) for k in KEYS}
    return out


def compare_unit(Ru, uu, Rs, us):
    """Unit uu of run Ru against unit us of the strip Rs at every reading time, and the S_f series (strip dump times)."""
    a, b = at_readings(Rs, us), at_readings(Ru, uu)
    rows = {}
    for name in a:
        rows[name] = {k: dict(strip=round(a[name][k], 3), unit=round(b[name][k], 3), diff=round(b[name][k] - a[name][k], 3),
                              ok=agree(b[name][k], a[name][k])) for k in KEYS}
    S_s = L * Rs["S_f"][:, us]
    S_u = np.interp(Rs["t"], Ru["t"], L * Ru["S_f"][:, uu])
    dS = float(np.abs(S_u - S_s).max())
    ok = all(all(v["ok"] for v in r.values()) for r in rows.values())
    return dict(readings=rows, Sf_max_diff=round(dS, 4), Sf_ok=dS <= 1.5, ok=bool(ok and dS <= 1.5))


def gate_unit_balance(R):
    inp = np.cumsum(R["rain_step_unit"] * R["n_units"] + R["run_on"])
    res = np.abs(np.cumsum(R["run_resid"])).max()
    return dict(frac=float(res / inp[-1]), ok=bool(res <= 1e-3 * inp[-1]))


def gate_transfer(R, src_dt, src_vol, phase_end_src):
    """The run-on the unit took in (cell 0's soil side) against the source's volumes, cumulated at every source step
    (0.5 L/m) and at every reading time (0.1 %)."""
    edges = np.concatenate([[0.0], np.cumsum(src_dt)])
    k = np.searchsorted(edges, R["t"][1:] - 2e-9) - 1             # step ends within 2 base units of a source edge (the snap)
    got = np.bincount(k, weights=R["run_on_applied"], minlength=len(src_dt))[:len(src_dt)]
    gap = L * (np.cumsum(got) - np.cumsum(src_vol))
    worst = float(np.abs(gap).max()) if gap.size else 0.0
    read = []
    for name, _t, i in phase_end_src:
        tot = L * float(np.sum(src_vol[:i]))
        g = float(gap[i - 1]) if i > 0 else 0.0
        read.append(dict(phase=name, source_L=tot, gap_L=g, ok=bool(abs(g) <= 1e-3 * max(abs(tot), 1e-12) or tot == 0.0)))
    return dict(worst_step_gap_L=worst, step_ok=worst <= 0.5, readings=read,
                ok=bool(worst <= 0.5 and all(r["ok"] for r in read)))


def outflow_marks(Rs, R9):
    """Unit 9 against the strip's outflow: cumulative at every reading time; peak step-mean rate; the times at which the
    cumulative reaches 10, 50 and 90 % of the strip's final value."""
    cs, cu = L * np.cumsum(Rs["Q"]), L * np.cumsum(R9["Q"])
    final = float(cs[-1])
    out = dict(strip_final_L=final, read=final >= 0.5)
    rows = {}
    for (name, _t, i), (_n2, _t2, j) in zip(Rs["phase_end"], R9["phase_end"]):
        rows[name] = dict(strip=round(float(cs[i - 1]), 3), unit9=round(float(cu[j - 1]), 3), ok=agree(cu[j - 1], cs[i - 1]))
    out["cumulative"] = rows
    ps, pu = float((Rs["Q"] / Rs["dt"]).max()), float((R9["Q"] / R9["dt"]).max())
    out["peak"] = dict(strip=ps * L, unit9=pu * L, rel=(pu - ps) / ps if ps > 0 else None,
                       ok=bool(ps > 0 and abs(pu - ps) <= 0.05 * ps))
    ts, tu = Rs["t"], R9["t"]
    cs0, cu0 = np.concatenate([[0.0], cs]), np.concatenate([[0.0], cu])
    times = {}
    for p in (0.1, 0.5, 0.9):
        lev = p * final
        def t_at(c, t):
            i = int(np.argmax(c >= lev)) if (c >= lev).any() else None
            if i is None:
                return None
            if i == 0:
                return float(t[0])
            return float(t[i - 1] + (lev - c[i - 1]) / (c[i] - c[i - 1]) * (t[i] - t[i - 1]))
        a, b = t_at(cs0, ts), t_at(cu0, tu)
        times[str(p)] = dict(strip=a, unit9=b, ok=bool(a is not None and b is not None and abs(a - b) <= 0.005))
    out["times"] = times
    out["ok"] = bool(out["read"] and all(r["ok"] for r in rows.values()) and out["peak"]["ok"]
                     and all(v["ok"] for v in times.values())) if out["read"] else None
    return out


def parflow_time(root):
    """ParFlow's own logged 'Total Run Time' summed over every run of a unit (all rungs), seconds."""
    tot = 0.0
    for f in glob.glob(os.path.join(root, "rung*", "*.out.log")):
        for line in open(f, errors="ignore"):
            m = re.search(r"Total Run Time:\s+([0-9.eE+-]+)", line)
            if m:
                tot += float(m.group(1))
    return tot


def unit_cost(root):
    m = json.load(open(os.path.join(root, "manifest.json")))
    R = load(root) if m["outcome"] == "completed" else None
    return dict(outcome=m["outcome"], wall_s=round(m["wall_s"], 1), parflow_s=round(parflow_time(root), 2),
                rung=m["rungs"][-1]["rung"], parflow_runs=len(m["rungs"][-1]["segments"]),
                steps=(len(R["dt"]) if R is not None else None))


CASES = [("loam", "long", 1, 1.0), ("loam", "short", 1, 1.0), ("loam", "two", 1, 1.0), ("clay", "short", 1, 1.0),
         ("loam", "long", 2, 1.0)]


def strip_tag(soil, storm, refine):
    return f"strip_{soil}_{storm}" + ("_r2" if refine == 2 else "")


def main(out_path):
    rec = dict(A={}, B={}, Bstep={}, cost={})
    for soil, storm, refine, _ in CASES:
        key = f"{soil} {storm}" + (" half size" if refine == 2 else "")
        Rs = load(os.path.join(REF, strip_tag(soil, storm, refine)))
        # Test A
        ta = os.path.join(OUT, f"A_{soil}_{storm}" + ("_r2" if refine == 2 else ""))
        if os.path.exists(os.path.join(ta, "manifest.json")):
            rec["cost"][os.path.basename(ta)] = unit_cost(ta)
            if rec["cost"][os.path.basename(ta)]["outcome"] == "completed":
                RA = load(ta)
                rec["A"][key] = dict(balance=gate_unit_balance(RA),
                                     transfer=gate_transfer(RA, Rs["dt"], Rs["M_surf"][:, 4], Rs["phase_end"]),
                                     compare=compare_unit(RA, 0, Rs, 4))
        # Test B
        base = f"B_{soil}_{storm}" + ("_r2" if refine == 2 else "")
        if os.path.exists(os.path.join(OUT, base + "_rerun1", "cascade.json")):   # a tooling failure rerun (§6 rule 3)
            rec.setdefault("tooling_failures", {})[base] = _cascade(base, Rs, rec["cost"])
            base += "_rerun1"
        rec["B"][key] = _cascade(base, Rs, rec["cost"])
    # the half-step cascade against the registered-step cascade (loam long)
    rec["Bstep"]["loam long"] = _cascade("B_loam_long_dt0.5", None, rec["cost"], ref_base="B_loam_long")
    json.dump(rec, open(out_path, "w"), indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o))
    return rec


def _cascade(base, Rs, cost, ref_base=None):
    d = os.path.join(OUT, base)
    if not os.path.exists(os.path.join(d, "cascade.json")):
        return dict(missing=True)
    cas = json.load(open(os.path.join(d, "cascade.json")))
    out = dict(outcome=cas["outcome"], wall_s=round(cas["wall_s"], 1), units={})
    Rprev, rain_tot, dS_tot = None, 0.0, 0.0
    for u in cas["units"]:
        if "tag" not in u:
            continue
        root = os.path.join(d, u["tag"])
        cost[u["tag"]] = unit_cost(root)
        if u["outcome"] != "completed":
            out["units"][u["unit"]] = dict(outcome=u["outcome"])
            break
        R = load(root)
        k = u["unit"] - 1
        row = dict(balance=gate_unit_balance(R))
        if Rprev is not None:
            row["transfer"] = gate_transfer(R, Rprev["dt"], Rprev["Q"], Rprev["phase_end"])
        if Rs is not None:
            row["compare"] = compare_unit(R, 0, Rs, k)
        elif ref_base is not None:                                   # the half-step cascade against the registered-step one
            Rr = load(os.path.join(OUT, ref_base, f"{ref_base}_u{u['unit']}"))
            row["compare"] = compare_unit(R, 0, Rr, 0)
        out["units"][u["unit"]] = row
        rain_tot += float(np.sum(R["rain_step_unit"]))
        dS_tot += float((R["stor_u"][-1, 0] + R["pond_u"][-1, 0]) - (R["stor_u"][0, 0] + R["pond_u"][0, 0]))
        Rprev = R
    if cas["outcome"] == "completed":
        res = rain_tot - float(np.sum(Rprev["Q"])) - dS_tot
        out["cascade_balance"] = dict(resid_L=L * res, frac=res / rain_tot, ok=bool(abs(res) <= 1e-3 * rain_tot))
        if Rs is not None:
            out["outflow"] = outflow_marks(Rs, Rprev)
        elif ref_base is not None:
            out["outflow"] = outflow_marks(load(os.path.join(OUT, ref_base, f"{ref_base}_u9")), Rprev)
    return out


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(OUT, "cascade_record.json"))
