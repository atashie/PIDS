#!/usr/bin/env python3
"""The design tool (step 2 plan): one case file, the strip with fills and the same strip without, one report.

  caffeinate -s -i .venv/bin/python prototype/design_tool/design.py CASE.json OUTDIR [--screen] [--check]

CASE.json: {"soil": "loam" | "clay", "slope_percent": 2..10, "length_m": 9..36 (whole),
            "storm": "long" | {"name": ..., "blocks": [{"hours": ..., "rain_mm": ...}, ...], "after_hours": ...}}
OUTDIR: a new folder outside the repository. It gets case.json, features/, control/, report.md and report.json.
--screen  also the storm screen: the storm at nine units and 10 % on the other mesh and with half the largest step.
--check   read the case and print the level, the runs and their caps. Nothing is started or written.

Each run is strip9.run() under capped_any.py with a cap; the runs go one after the other. Nothing starts on battery power
or from a tree that is not clean. Exit code 0: the report has its totals (and, with --screen, the screen was evaluated)."""
import argparse
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
UNIT2D = os.path.normpath(os.path.join(HERE, "..", "unit2d"))
sys.path.insert(0, HERE)
import design_case as dc  # noqa: E402  (puts unit2d and its readers on the path)
import design_report as dr  # noqa: E402
import strip_gates as sg  # noqa: E402
import strip_runs as sr  # noqa: E402

LEDGER = os.path.expanduser("~/parflow-runs/design_tool/ledger.jsonl")   # walls of the runs with fills, for projections


def repo_root():
    r = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=HERE, capture_output=True, text=True, check=True)
    return os.path.realpath(r.stdout.strip())


def past():
    if not os.path.exists(LEDGER):
        return []
    with open(LEDGER) as f:
        return [json.loads(line) for line in f if line.strip()]


def record(c, out, wall_s, commit):
    os.makedirs(os.path.dirname(LEDGER), exist_ok=True)
    with open(LEDGER, "a") as f:
        f.write(json.dumps(dict(soil=c["soil"], phases=c["phases"], length_m=c["length_m"],
                                slope_percent=c["slope_percent"], wall_s=wall_s, out=out, commit=commit)) + "\n")


def launch(out, run, c):
    folder = os.path.join(out, run["key"])
    os.makedirs(os.path.dirname(folder), exist_ok=True)
    spec = dict(soil=c["soil"], phases=[list(p) for p in c["phases"]], mesh=run["mesh"], dt_max=run["dt_max"],
                n_units=run["n_units"], S=run["S"], features=run["features"], kind="read")
    with open(folder + ".spec.json", "x") as f:
        json.dump(spec, f, indent=1)
    subprocess.run([sr.PY, os.path.join(UNIT2D, "capped_any.py"), str(run["cap"]), folder, "--", sr.PY,
                    os.path.join(HERE, "design_run.py"), folder + ".spec.json", folder], check=False)


def announce(c, runs, expected):
    level, why = dc.level(c)
    print(f"Case: {c['soil']}, slope {c['slope_percent']:g} %, length {c['length_m']} m. Storm {dc.describe_storm(c)}.")
    print(f"Level {level}" + "".join(f"\n  {w}" for w in why))
    print(f"Runs: {len(runs)}, one after the other, upper bound {sum(r['cap'] for r in runs) / 3600:g} h (the sum of the caps).")
    for r in runs:
        print(f"  {r['key']}: {r['n_units']} units, mesh {r['mesh']}, largest step {r['dt_max']:g} d, cap {r['cap'] / 3600:g} h")
    how, wall = expected
    if wall is None:
        print("This storm has no measured wall time: count it as over 3,600 s.")
    else:
        print(f"Expected wall of the run with fills: {wall:.0f} s ({how}). The control is expected to cost no more.")
        if 2 * wall > 3600:
            print("The two runs of the case can take over 3,600 s.")


def main(argv=None, launcher=launch):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("case")
    ap.add_argument("outdir")
    ap.add_argument("--screen", action="store_true")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    try:
        with open(a.case) as f:
            text = f.read()
        c = dc.parse(json.loads(text))
    except (OSError, ValueError) as err:
        raise SystemExit(f"refused: {err}")
    out, root = os.path.realpath(a.outdir), repo_root()
    if os.path.exists(out):
        raise SystemExit(f"refused: {out} exists")
    if os.path.commonpath([out, root]) == root:
        raise SystemExit(f"refused: {out} is inside the repository")
    runs, expected = dc.runs(c, a.screen), dc.wall_figure(c, past())
    announce(c, runs, expected)
    if a.check:
        return 0
    if not sr.on_ac():
        raise SystemExit("refused: on battery, not launched")
    if not sr.git_clean():
        raise SystemExit("refused: the tree is not clean, not launched")
    os.makedirs(out)
    with open(os.path.join(out, "case.json"), "w") as f:
        f.write(text)
    not_launched, stop = {}, None
    for run in runs:
        key = run["key"]
        if stop is None and not sr.on_ac():
            stop = "the machine went to battery power"
        if stop:
            not_launched[key] = f"not launched: {stop}"
            continue
        print(f"{key}: started", flush=True)
        launcher(out, run, c)
        if key in ("features", "control") and not sg.valid(os.path.join(out, key))["ok"]:
            stop = f"the run {key} failed"
    rep = dr.build(out, c, screen=a.screen, not_launched=not_launched, expected=expected)
    with open(os.path.join(out, "report.json"), "w") as f:
        json.dump(rep, f, indent=1, default=float)
    with open(os.path.join(out, "report.md"), "w") as f:
        f.write(dr.markdown(rep))
    if rep["runs"]["features"]["ok"]:
        record(c, out, rep["runs"]["features"]["wall_s"], rep["commit"])
    ok = rep["valid"] and (not a.screen or rep["screen"]["evaluated"])
    print(f"{'Report' if ok else 'Report with a failure'}: {os.path.join(out, 'report.md')}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
