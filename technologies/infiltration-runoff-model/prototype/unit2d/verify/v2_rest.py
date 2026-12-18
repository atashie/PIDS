#!/usr/bin/env python3
"""V2 (registration 5df0baf §2.4): no rain for 0.9 d on F0, F2 and G0, both soils, UNIT. Every pressure stays within 1e-6 m
of its start and every face flux under 1e-9 m/d, at every accepted step. Writes v2.json."""
import json
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import numpy as np  # noqa: E402

import case  # noqa: E402
import mesh as ms  # noqa: E402
from model import Model  # noqa: E402
from solver import Settings, integrate  # noqa: E402


def one(mesh_name, soil, eps=5e-4):
    m = case.make_mesh(mesh_name)
    mod = Model(m, soil, True, "inhouse", eps)
    u0 = case.initial_state(mod)
    worst = dict(dp=0.0, face=0.0, surface=0.0, steps=0, failed=0)

    def acc(t0, dt, u_old, u, k, iters, landing, block, *extra):
        mod.residual(u, u_old, dt, 0.0, 0.0, jac=False)
        fl = mod.last_fluxes()
        worst["dp"] = max(worst["dp"], float(np.abs(u - u0).max()))
        worst["face"] = max(worst["face"], float(np.abs(fl["F"] / mod.fA).max()))
        worst["surface"] = max(worst["surface"], float(np.abs(fl["e"] / mod.dxc).max()))
        worst["steps"] += 1

    def fail(*a):
        worst["failed"] += 1

    out, t, u = integrate(mod, u0, [("dry", 0.0, 0.9, 0.0)], Settings(), acc, fail)
    worst.update(outcome=out, t=t, ok=bool(out == "completed" and worst["dp"] <= 1e-6 and worst["face"] < 1e-9 and worst["surface"] < 1e-9))
    return worst


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/parflow-runs/unit2d/verify/v2.json")
    if os.path.exists(out):
        raise SystemExit(f"{out} exists: a written JSON is not rewritten")
    res = {f"{m} {s}": one(m, s) for m in ("F0", "F2", "G0") for s in ("loam", "clay")}
    for k, v in res.items():
        print(k, {a: (f"{b:.2e}" if isinstance(b, float) else b) for a, b in v.items()})
    print("V2 passes:", all(v["ok"] for v in res.values()))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump(res, open(out, "w"), indent=1)
    sys.exit(0 if all(v["ok"] for v in res.values()) else 1)
