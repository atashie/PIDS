#!/usr/bin/env python3
"""Deviation from registration d4df945, decided after the results were seen (the reviewer, 2026-12-25): part D at 2 %.
The archived SS1 and SS4 lack §4's saved data, so read_strip.py gives no number. Each is rerun through the build (f9dc404)
with its archive's own command, under a 3,600 s cap; it must be identical to its archive run (K1 (a)'s comparison) and pass
K0, K4 and K5, or the script stops and part D at 2 % stays "not compared". Part D at 2 % is then read from the reruns into a
second JSON. read_strip.json is not touched. No tracked file is changed."""
import hashlib
import json
import os
import subprocess
import sys

UNIT = "/Users/arik/github/PIDS/technologies/infiltration-runoff-model/prototype/unit2d"
for p in ("verify_chain", "reading_strip", ""):
    sys.path.insert(0, os.path.join(UNIT, p))
import compare  # noqa: E402
import read_strip as rs  # noqa: E402
import strip_gates as sg  # noqa: E402
import strip_runs as sr  # noqa: E402

HEAD, CAP = "f9dc404", 3600.0
HERE = os.path.join(sr.ROOT, "deviation_partD_2pct")
OUT = os.path.join(HERE, "part_d_2pct.json")
REG = os.path.join(sr.ROOT, "read_strip.json")
REG_SHA = "346af5ece06dc48f1c66c9aa38ce927f96355b732eba7cda7374db9b3a185b8d"
RUNS = dict(SS1=("loam", "F2", "D3", "loam_2"), SS4=("clay", "F1", "D4", "clay_2"))


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def job(code):
    soil, mesh = RUNS[code][:2]
    name = os.path.basename(rs.run_dir(code))
    out = os.path.join(HERE, name)
    cmd = [sr.PY, os.path.join(UNIT, "strip9.py"), out, "--soil", soil, "--storm", "long", "--unit-mesh", mesh,
           "--slope", "0.02", "--sheet-slope", "0.02", "--kind", "read"]
    return dict(name=f"{name}_deviation_rerun", code=code, cap=CAP, kind="run", out=out, cmd=cmd, alone=True)


def write(res):
    json.dump(res, open(OUT, "x"), indent=1, default=float)


def main():
    if os.path.exists(OUT):
        raise SystemExit(f"{OUT} exists: a written JSON is not rewritten")
    head = subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], capture_output=True, text=True, cwd=UNIT).stdout.strip()
    if head != HEAD:
        raise SystemExit(f"HEAD is {head}, not {HEAD}")
    if sha(REG) != REG_SHA:
        raise SystemExit("read_strip.json is not the registered reading")
    res = dict(deviation="part D at 2 %, from reruns of SS1 and SS4; decided after the results were seen", head=head,
               registered_json=REG, registered_sha256=REG_SHA, script_sha256=sha(os.path.abspath(__file__)), runs={},
               part_d={})
    for code in RUNS:
        j = job(code)
        sr._ready(j["name"])
        if sr.used(sr.ledger(), "run") + CAP > sr.RUN_BUDGET_S:
            raise SystemExit(f"run budget: {j['name']} does not fit")
        print(f"launch {j['name']} (cap {CAP:.0f} s)", flush=True)
        rec = sr.run_one(j)
        try:
            ident = compare.identity(j["out"], rs.run_dir(code))
        except (OSError, ValueError, KeyError) as e:
            ident = dict(identical=False, why=str(e))
        valid = sg.valid(j["out"])
        res["runs"][code] = dict(dir=j["out"], archive=rs.run_dir(code), ledger=rec, identity=ident, valid=valid)
        if not (ident["identical"] and valid["ok"]):
            write(res)
            raise SystemExit(f"{code}: identical {ident['identical']}, valid {valid['ok']}: part D at 2 % stays not compared")
        print(f"{code}: identical to its archive; K0, K4, K5 pass", flush=True)
    for code, (_, _, ctrl, key) in RUNS.items():
        res["part_d"][key] = rs.part_d(res["runs"][code]["dir"], rs.run_dir(ctrl))
    write(res)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
