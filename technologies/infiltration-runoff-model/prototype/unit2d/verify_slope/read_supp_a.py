#!/usr/bin/env python3
"""Part A's reader (registration 2026-12-23-slope-supplements §2.2, §2.3): A0 (each run at 1e-8 against J1's archived run, in
everything the archive holds: start.npz, every state_*.npz, every summary value except wall times, costs, timestamps, paths
and the new tol and output fields; the archive holds no step table, series or last-accepted state), A1, A2, A3 and the
outcome by the first row that applies; and what §2.3 reports. Reads only; writes a JSON, never over one that exists.
Usage: read_supp_a.py OUT_JSON"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check as ck  # noqa: E402
import supp_runs as su  # noqa: E402

ARCHIVE = os.path.expanduser("~/parflow-runs/unit2d_slope/verify")
EXCLUDED = {"wall_s", "cost", "ended", "started", "failed_attempts", "smallest_step_after_failure", "fallback_uses",
            "accepted_steps", "newton_total", "tol"}
RUNS = [("mirror", "loam", "F2", "plus"), ("mirror", "loam", "F2", "minus"), ("mirror", "clay", "F1", "plus"),
        ("mirror", "clay", "F1", "minus"), ("relax", "loam", "F2", ""), ("relax", "clay", "F1", "")]
DT_MIN = 1e-7


def summary_differences(archived, new):
    """The archived summary's keys (except the excluded) whose values the new summary does not equal (or lacks)."""
    return sorted(k for k, v in archived.items() if k not in EXCLUDED and (k not in new or new[k] != v))


def run_dir(root, test, soil, mesh, side):
    return os.path.join(root, test, f"{soil}_{mesh}", side) if side else os.path.join(root, test, f"{soil}_{mesh}")


def a0_one(arch, new):
    out = dict(differ=[])
    for f in sorted(x for x in os.listdir(arch) if x.endswith(".npz")):
        p = os.path.join(new, f)
        if not os.path.exists(p):
            out["differ"].append(f"{f}: missing")
            continue
        za, zb = np.load(os.path.join(arch, f)), np.load(p)
        bad = [k for k in za.files if k not in zb.files or not np.array_equal(za[k], zb[k])]
        if bad:
            out["differ"].append(f"{f}: {bad}")
    sa, sb = (json.load(open(os.path.join(d, "summary.json"))) for d in (arch, new))
    out["summary_differ"] = summary_differences(sa, sb)
    out["ok"] = not out["differ"] and not out["summary_differ"]
    return out


def b_of(summary):
    w = summary["worst_imbalance_L"]
    return max(w["unit"], w["fill"])


def a2(b8, b9, b10):
    return dict(ok=bool(b9 <= b8 / 3 and b10 <= b8 / 30 and b10 <= b9), b8=b8, b9=b9, b10=b10, ratio=b10 / b8 if b8 else None)


def a3(r8, r9, r10, ranges10):
    """R at 3 d per level; and at 1e-10, with the floor f = R10, every consecutive pair (a, b): if a > f then b < a; if a <= f
    then b <= f."""
    f = r10
    steps = [bool(b < a) if a > f else bool(b <= f) for a, b in zip(ranges10[:-1], ranges10[1:])]
    ok = r9 <= r8 / 3 and r10 <= r8 / 30 and r10 <= r9 and all(steps)
    return dict(ok=bool(ok), r8=r8, r9=r9, r10=r10, ratio=r10 / r8 if r8 else None, steps10=steps)


def outcome(d):
    if not d["a0"]:
        return "No outcome"
    if not d["complete"]:
        return "Incomplete"
    if d["a2_all"] and d["a3_all"]:
        return "Reading supported"
    if (d["worst_b"]["ratio"] is not None and d["worst_b"]["ratio"] > 1 / 3) or \
            (d["worst_r"]["ratio"] is not None and d["worst_r"]["ratio"] > 1 / 3):
        return "Reading not supported"
    return "Partly supported"


def _launch_dir(tol, test, soil, mesh):
    return su.folder(tol, test, soil, mesh)


def a1_one(tol, test, soil, mesh, side):
    launch = _launch_dir(tol, test, soil, mesh)
    cap = json.load(open(launch + ".cap.json")) if os.path.exists(launch + ".cap.json") else None
    d = os.path.join(launch, side) if side else launch
    p = os.path.join(d, "summary.json")
    if cap is None or not os.path.exists(p):
        return dict(ok=False, why="not launched or no summary", dir=d)
    s = json.load(open(p))
    small = s.get("smallest_step_after_failure")
    ok = s["outcome"] == "completed" and not cap.get("capped") and (small is None or small >= DT_MIN)
    return dict(ok=bool(ok), dir=d, outcome=s["outcome"], capped=cap.get("capped"), wall_s=cap.get("wall_s"),
                accepted=s.get("accepted_steps"), newton_total=s.get("newton_total"), failed=s.get("failed"),
                fallback=s.get("fallback_uses"), smallest_after_fail=small, b=b_of(s),
                unit_L=s["worst_imbalance_L"]["unit"], fill_L=s["worst_imbalance_L"]["fill"])


def _grid(d):
    p = os.path.join(d, "steps.csv")
    return np.loadtxt(p, delimiter=",", skiprows=1, ndmin=2)[:, 0] if os.path.exists(p) else None


def main(out):
    if os.path.exists(out):
        raise SystemExit(f"{out} exists: a written JSON is not rewritten")
    res = dict(levels=list(su.LEVELS), runs={})
    res["a0"] = {}
    for t, s, m, sd in RUNS:
        new = os.path.join(su.folder(1e-8, t, s, m), sd) if sd else su.folder(1e-8, t, s, m)
        res["a0"][f"{t}_{s}_{m}{('_' + sd) if sd else ''}"] = (a0_one(run_dir(ARCHIVE, t, s, m, sd), new) if os.path.exists(new)
                                                              else dict(ok=False, why="not run"))
    a0 = all(v["ok"] for v in res["a0"].values())
    complete, a2s, a3s = True, {}, {}
    for t, s, m, sd in RUNS:
        key = f"{t}_{s}_{m}{('_' + sd) if sd else ''}"
        per = {f"{tol:.0e}": a1_one(tol, t, s, m, sd) for tol in su.LEVELS}
        res["runs"][key] = per
        complete = complete and all(v["ok"] for k, v in per.items() if k != f"{1e-8:.0e}")
        if all(v.get("b") is not None for v in per.values()):
            a2s[key] = a2(*(per[f"{tol:.0e}"]["b"] for tol in su.LEVELS))
            g8 = _grid(per[f"{1e-8:.0e}"]["dir"])
            for tol in su.LEVELS[1:]:
                g = _grid(per[f"{tol:.0e}"]["dir"])
                per[f"{tol:.0e}"]["grid_same_as_1e-8"] = bool(g is not None and g8 is not None and len(g) == len(g8)
                                                              and np.array_equal(g, g8))
    for s, m in (("loam", "F2"), ("clay", "F1")):
        rs = {}
        for tol in su.LEVELS:
            d = su.folder(tol, "relax", s, m)
            rs[tol] = ck.check_relax(d)["ranges_m"] if os.path.exists(os.path.join(d, "summary.json")) else None
        if all(v is not None for v in rs.values()):
            a3s[f"relax_{s}_{m}"] = a3(rs[1e-8][-1], rs[1e-9][-1], rs[1e-10][-1], rs[1e-10])
            a3s[f"relax_{s}_{m}"]["ranges"] = {f"{k:.0e}": v for k, v in rs.items()}
    res["a2"], res["a3"] = a2s, a3s
    res["j1_reread"] = {}
    for tol in su.LEVELS:
        lv = {}
        for s, m in (("loam", "F2"), ("clay", "F1")):
            for test, fn in (("mirror", ck.check_mirror), ("relax", ck.check_relax)):
                d = su.folder(tol, test, s, m)
                if os.path.exists(d):
                    lv[f"{test}_{s}_{m}"] = dict(registered=fn(d, ck.TOL_REGISTERED), amended=fn(d, ck.TOL_AMENDED))
        res["j1_reread"][f"{tol:.0e}"] = lv
    worst_b = max(a2s.values(), key=lambda v: v["ratio"] or 0.0) if a2s else dict(ratio=None)
    worst_r = max(a3s.values(), key=lambda v: v["ratio"] or 0.0) if a3s else dict(ratio=None)
    flags = dict(a0=a0, complete=bool(complete and len(a2s) == 6 and len(a3s) == 2),
                 a2_all=bool(len(a2s) == 6 and all(v["ok"] for v in a2s.values())),
                 a3_all=bool(len(a3s) == 2 and all(v["ok"] for v in a3s.values())), worst_b=worst_b, worst_r=worst_r)
    res["flags"], res["outcome"] = flags, outcome(flags)
    json.dump(res, open(out, "w"), indent=1, default=float)
    print("Part A:", res["outcome"])
    return res


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(sys.argv[1])
