#!/usr/bin/env python3
"""K1's constructed runs of the strip tool (registration d4df945 §5 K1 (d), (e), (g), (h); build addendum §9). Each runs
strip9.run (the read runs' own code) at S = 0.10 (the sheet's slope 0.10) with the package's anchor (last_nine), no rain,
for 0.9 d in nine phases of 0.1 d (the state at every 0.1 d); verify_strip/k1_check.py reads them.

  rest  OUT --soil S --mesh M --n-units N [--open-end] [--no-features]   (d) closed, (e) open end at the start's own
                                                                          potential, (h) the control without fills
  drain OUT --soil S --mesh M                                             (g) three units, the open end's outside state at
                                                                          H_N, the start a level table 0.30 m above it"""
import argparse
import os
import sys

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import case  # noqa: E402
import strip9  # noqa: E402
from solver import Settings  # noqa: E402

S = 0.10
REST = [(f"r{k}", 0.0, 0.1) for k in range(1, 10)]
DRAIN_RISE = 0.30
EPS = 5e-4


def rest(out, soil, mesh, n_units, open_end=False, features=True, kind="verify"):
    return strip9.run(out, soil, REST, mesh, "inhouse", EPS, Settings(), n_units=n_units, kind=kind, slope=S, sheet_slope=S,
                      anchor="last_nine", open_end=open_end, features=features)


def drain(out, soil, mesh, kind="verify"):
    """(g): N = 3; the outside potential H_N (the registered start's, given to the model on its own) and the start's
    potential H_N + 0.30 m (the table 0.30 / c higher in z)."""
    n = 3
    x0 = strip9.anchor_x0("last_nine", n)
    H_N = strip9.start_potential(S, x0, case.Z_WT)
    z_table = case.Z_WT + DRAIN_RISE / np.sqrt(1.0 - S * S)
    return strip9.run(out, soil, REST, mesh, "inhouse", EPS, Settings(), n_units=n, kind=kind, slope=S, sheet_slope=S,
                      anchor="last_nine", z_table=z_table, open_end_H=H_N)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["rest", "drain"])
    ap.add_argument("out")
    ap.add_argument("--soil", choices=["loam", "clay"], required=True)
    ap.add_argument("--mesh", required=True)
    ap.add_argument("--n-units", type=int, default=None)
    ap.add_argument("--open-end", action="store_true")
    ap.add_argument("--no-features", action="store_true")
    ap.add_argument("--kind", choices=["verify", "test"], default="verify")
    a = ap.parse_args(argv)
    if a.what == "rest":
        if a.n_units is None:
            raise SystemExit("rest needs --n-units")
        return rest(a.out, a.soil, a.mesh, a.n_units, open_end=a.open_end, features=not a.no_features, kind=a.kind)
    if a.n_units is not None or a.open_end or a.no_features:
        raise SystemExit("drain takes no --n-units, --open-end or --no-features")
    return drain(a.out, a.soil, a.mesh, kind=a.kind)


if __name__ == "__main__":
    main()
