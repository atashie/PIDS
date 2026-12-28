#!/usr/bin/env python3
"""The control screen's runs (registration 2026-12-27-control-screen): each is a part D control's command with one change,
under its cap, into ~/parflow-runs/unit2d_control_screen/. Before each run: mains power, a clean tree, nothing else
running, a fresh folder.

  control_runs.py CODE [CODE ...]        (G1 G2 G3 G4, one after the other)"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import strip_runs as sr  # noqa: E402

ROOT = os.path.expanduser("~/parflow-runs/unit2d_control_screen")
# code: (the part D control it copies, unit mesh, largest step [d] or None for the control's own, cap [s])
RUNS = dict(G1=("D1", "F1", None, 10800.0), G2=("D1", "F2", sr.HALF_STEP, 10800.0),
            G3=("D2", "F2", None, 21600.0), G4=("D2", "F1", sr.HALF_STEP, 10800.0))


def job(code):
    base, mesh, dt, cap = RUNS[code]
    name = f"{code}_{sr.RUNS[base]['soil']}_{mesh}_N9_S0.1_control" + ("_dt0.5" if dt else "")
    out = os.path.join(ROOT, name)
    cmd = list(sr.run_job(base)["cmd"])
    cmd[2] = out
    cmd[cmd.index("--unit-mesh") + 1] = mesh
    if dt:
        cmd += ["--dt-max", str(dt)]
    return dict(name=name, code=code, cap=cap, out=out, cmd=cmd)


def run(code):
    j = job(code)
    sr._ready(j["name"])
    if os.path.exists(j["out"]):
        raise SystemExit(f"{j['out']} exists: every run folder is fresh")
    os.makedirs(ROOT, exist_ok=True)
    with open(j["out"] + ".runner.log", "w") as log:
        subprocess.run([sr.PY, os.path.join(HERE, "capped_any.py"), str(j["cap"]), j["out"], "--"] + j["cmd"], cwd=HERE,
                       stdout=log, stderr=subprocess.STDOUT)
    print(open(j["out"] + ".runner.log").read().strip(), flush=True)


if __name__ == "__main__":
    codes = sys.argv[1:]
    if not codes or any(c not in RUNS for c in codes):
        raise SystemExit(__doc__)
    for c in codes:
        run(c)
