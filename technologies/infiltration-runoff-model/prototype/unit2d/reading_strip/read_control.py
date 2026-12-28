#!/usr/bin/env python3
"""The mesh and step screen of the no-fill control (registration 2026-12-27-control-screen). Reads only; writes a JSON (never
over one that exists).

  read_control.py OUT_JSON

The comparison is read_strip.pair_e (same functions and marks) without S_f max, psi_b max and t95, which do not exist
without fills: 78 readings on nine units. K2 (one mesh level): no reading over 1 mark. K3 (half the largest step): none
over 0.25 mark. A pair is read only if both runs pass K0, K4 and K5 and differ in nothing but the registered change."""
import json
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "reading_strip"))
import chain_gates as cg  # noqa: E402
import control_runs as crun  # noqa: E402
import read_strip as rs  # noqa: E402

N_READINGS = 78
PASS, NOT_PASSED = "Control screened at nine units", "Control screen not passed"
# (run under test, comparator); in K2 the finer mesh is the comparator
PAIRS = dict(loam=dict(K2=("G1", "D1"), K3=("G2", "D1")), clay=dict(K2=("D2", "G3"), K3=("G4", "D2")))
MESHES = dict(loam=dict(K2=("F1", "F2"), K3=("F2", "F2")), clay=dict(K2=("F1", "F2"), K3=("F1", "F1")))
STEPS = dict(K2=(rs.REGISTERED_STEP, rs.REGISTERED_STEP), K3=(rs.HALF_STEP, rs.REGISTERED_STEP))
LIMITS = dict(K2=1.0, K3=0.25)
OWN_KEYS = ("git", "started", "pid")                             # differ between any two runs
MESH_KEYS = ("unit_mesh", "mesh", "nx", "nz", "cells", "unknowns")  # differ between two mesh levels


def pair_e(a, b):
    return {k: v for k, v in rs.pair_e(a, b).items() if k.split(" ", 1)[1] not in cg.UNIT_SCALARS}


def not_registered(a, b, soil, screen):
    """What makes (a, b) another pair than the registered one: the names of the settings, and "code" if the two runs'
    files differ."""
    x, y = (json.load(open(os.path.join(d, "settings.json"))) for d in (a, b))
    bad = []
    if (x["unit_mesh"], y["unit_mesh"]) != MESHES[soil][screen]:
        bad.append("unit_mesh")
    if (x["solver"]["dt_max"], y["solver"]["dt_max"]) != STEPS[screen]:
        bad.append("dt_max")
    if any(x["solver"].get(k) != y["solver"].get(k) for k in set(x["solver"]) | set(y["solver"]) if k != "dt_max"):
        bad.append("solver")
    skip = set(OWN_KEYS) | {"solver"} | set(MESH_KEYS if screen == "K2" else ())
    bad += sorted(k for k in set(x) | set(y) if k not in skip and x.get(k) != y.get(k))
    if x.get("features", True) or y.get("features", True):
        bad.append("features")
    if x["soil"] != soil:
        bad.append("soil")
    files = [{f["path"]: f["blob"] for f in s["git"]["files"]} for s in (x, y)]
    if files[0] != files[1]:
        bad.append("code")
    return bad


def one_pair(dirs, soil, screen):
    test, comp = PAIRS[soil][screen]
    a, b = dirs[test], dirs[comp]
    out = dict(pair=[test, comp], ok=False)
    why = rs._pair_why(a, b)
    if why is None:
        bad = not_registered(a, b, soil, screen)
        why = f"not the registered pair: {', '.join(bad)}" if bad else None
    if why:
        return dict(out, why=why)
    e = pair_e(a, b)
    over = {k: v for k, v in e.items() if v > LIMITS[screen]}
    out.update(ok=bool(len(e) == N_READINGS and not over), n_readings=len(e), over=over,
               worst=list(max(e.items(), key=lambda kv: kv[1])), e=e)
    return out


def screen(dirs):
    res = {}
    for soil, pairs in PAIRS.items():
        r = {k: one_pair(dirs, soil, k) for k in pairs}
        r["outcome"] = PASS if all(r[k]["ok"] for k in pairs) else NOT_PASSED
        res[soil] = r
    return res


def run_dirs():
    return dict({c: rs.run_dir(c) for c in ("D1", "D2")}, **{c: crun.job(c)["out"] for c in crun.RUNS})


def _cap(d):
    p = d.rstrip("/") + ".cap.json"
    c = json.load(open(p)) if os.path.exists(p) else {}
    return dict(dir=d, wall_s=c.get("wall_s"), capped=c.get("capped"))


def read_all(out, dirs=None):
    if os.path.exists(out):
        raise SystemExit(f"{out} exists: a written JSON is not rewritten")
    dirs = run_dirs() if dirs is None else dirs
    res = screen(dirs)
    res["runs"] = {c: _cap(d) for c, d in dirs.items()}
    with open(out, "w") as f:
        json.dump(res, f, indent=1, default=float)
    for soil, pairs in PAIRS.items():
        print(f"{soil}: {res[soil]['outcome']}")
        for k in pairs:
            p = res[soil][k]
            text = p.get("why") or (f"largest e {p['worst'][1]:.3g} at {p['worst'][0]}; {p['n_readings']} readings, "
                                    f"{len(p['over'])} over {LIMITS[k]:g} mark")
            print(f"  {k} {p['pair'][0]} against {p['pair'][1]}: {text}")
    return res


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    read_all(sys.argv[1])
