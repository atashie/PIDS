#!/usr/bin/env python3
"""Part A of the supplements to the sloped test (registration 2026-12-23-slope-supplements §2.1): J1's mirror and relaxation
runs at three stopping tolerances, 1e-8, 1e-9 and 1e-10, each level whole before the next. A mirror pair is one launch, as in
J1: twelve launches, eighteen runs, into ~/parflow-runs/unit2d_slope_supp/A/ (no folder of the sloped test is written to),
with their own ledger. Each launch alone (no other unit2d run, no parflow process), on mains power, from a clean tree, capped
at 1,800 s; the budget is 3,600 s of summed process wall, and a launch whose cap does not fit what is left stops the
launcher (that run, and those after it, are not complete). A run already in the ledger is not run again.
Usage: supp_runs.py"""
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
U2 = os.path.dirname(HERE)
sys.path.insert(0, U2)
import slope_runs as sr  # noqa: E402  (its power, tree and alone checks; not its ledger)

ROOT = os.path.expanduser("~/parflow-runs/unit2d_slope_supp")
LEDGER = os.path.join(ROOT, "ledger.jsonl")
PY = sys.executable
BUDGET_S, CAP_S = 3600.0, 1800.0
LEVELS = (1e-8, 1e-9, 1e-10)
CASES = (("mirror", "loam", "F2"), ("mirror", "clay", "F1"), ("relax", "loam", "F2"), ("relax", "clay", "F1"))


def folder(tol, test, soil, mesh):
    return os.path.join(ROOT, "A", f"tol{tol:.0e}", test, f"{soil}_{mesh}")


def jobs():
    out = []
    for tol in LEVELS:
        for test, soil, mesh in CASES:
            o = folder(tol, test, soil, mesh)
            out.append(dict(name=f"A_tol{tol:.0e}_{test}_{soil}_{mesh}", cap=CAP_S, alone=True, out=o, tol=tol,
                            cmd=[PY, os.path.join(HERE, "slope_verify.py"), test, o, "--soil", soil, "--mesh", mesh, "--kind",
                                 "verify", "--tol", repr(tol)]))
    return out


def ledger():
    return [json.loads(l) for l in open(LEDGER)] if os.path.exists(LEDGER) else []


def fits(led, cap):
    return sum(r.get("wall_s", 0.0) for r in led) + cap <= BUDGET_S


def _record(rec):
    with open(LEDGER, "a") as f:
        f.write(json.dumps(rec) + "\n")


def run_one(job):
    if os.path.exists(job["out"]):
        raise SystemExit(f"{job['out']} exists: every run folder is fresh")
    os.makedirs(os.path.dirname(job["out"]), exist_ok=True)
    t0 = time.time()
    p = subprocess.run([PY, os.path.join(U2, "capped_any.py"), str(job["cap"]), job["out"], "--"] + job["cmd"], cwd=U2,
                       stdout=open(job["out"] + ".runner.log", "w"), stderr=subprocess.STDOUT)
    cj = job["out"] + ".cap.json"
    cap = json.load(open(cj)) if os.path.exists(cj) else {}
    rec = dict(name=job["name"], tol=job["tol"], wall_s=cap.get("wall_s", time.time() - t0), cap_s=job["cap"],
               capped=cap.get("capped"), returncode=cap.get("returncode", p.returncode), ended=time.strftime("%Y-%m-%d %H:%M:%S"))
    _record(rec)
    print(f"{rec['ended']} {rec['name']}: rc {rec['returncode']}, capped {rec['capped']}, {rec['wall_s']:.0f} s "
          f"(used {sum(r['wall_s'] for r in ledger()):.0f} s)", flush=True)
    return rec


def run_all():
    os.makedirs(ROOT, exist_ok=True)
    for job in jobs():
        led = ledger()
        if any(r["name"] == job["name"] for r in led):
            print(f"already in the ledger, not run again: {job['name']}", flush=True)
            continue
        if not sr.on_ac():
            raise SystemExit(f"on battery: stopped before {job['name']}")
        if not sr.git_clean():
            raise SystemExit(f"the tree is not clean: stopped before {job['name']}")
        if sr.others_running():
            raise SystemExit(f"{job['name']}: the machine is not alone: {sr.others_running()[:3]}")
        if not fits(led, job["cap"]):
            raise SystemExit(f"budget: {job['name']} does not fit; it and the runs after it are not complete")
        print(f"{time.strftime('%H:%M:%S')} launch {job['name']} (cap {job['cap']:.0f} s)", flush=True)
        run_one(job)


if __name__ == "__main__":
    if len(sys.argv) != 1:
        raise SystemExit(__doc__)
    run_all()
