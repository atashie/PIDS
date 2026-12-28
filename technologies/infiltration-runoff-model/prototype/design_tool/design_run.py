#!/usr/bin/env python3
"""One strip run of the design tool: strip9.run() with the qualified runs' settings (the storm is a list of blocks, which
strip9's command line does not take).

  design_run.py SPEC.json OUT          SPEC: soil, phases, mesh, dt_max, n_units, S, features, kind"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "unit2d"))
import strip9  # noqa: E402
from solver import Settings  # noqa: E402


def main(spec_path, out):
    s = json.load(open(spec_path))
    strip9.run(out, s["soil"], s["phases"], s["mesh"], "inhouse", 5e-4, Settings(dt_max=s["dt_max"]), n_units=s["n_units"],
               kind=s["kind"], slope=s["S"], sheet_slope=s["S"], anchor="last_nine", features=s["features"])


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    main(sys.argv[1], sys.argv[2])
