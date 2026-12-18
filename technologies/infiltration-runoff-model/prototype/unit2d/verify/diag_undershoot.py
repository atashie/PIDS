#!/usr/bin/env python3
"""Smoke diagnostic for the reviewer's condition on the arithmetic kr mean (2026-12-18): at every accepted step, the
smallest and largest S over all cells, and the largest undershoot: how far any cell's pressure falls below its own start
(nothing dries the unit, so a cell below its start is an overshoot of the scheme), with where it occurs. Not a gate."""
import json
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import numpy as np  # noqa: E402

import case  # noqa: E402
from model import Model  # noqa: E402
from solver import Settings, integrate  # noqa: E402


def one(mesh_name, soil, fed, krmean=None):
    m = case.make_mesh(mesh_name)
    mod = Model(m, soil, True, "inhouse", 5e-4, krmean)
    u0 = case.initial_state(mod)
    p0 = u0[:mod.nc]
    w = dict(S_min=1.0, S_max=0.0, under=0.0, where=None, t=None, steps=0)
    phases = [(n, r, d, (case.Q_RUNON if (fed and r > 0) else 0.0)) for n, r, d in case.STORMS["long"]]

    def acc(t0, dt, u_old, u, k, iters, landing, block, *extra):
        p = u[:mod.nc]
        S = mod._curves(p, mod.mat)[0]
        w["S_min"], w["S_max"] = min(w["S_min"], float(S.min())), max(w["S_max"], float(S.max()))
        d = p - p0
        i = int(np.argmin(d))
        if d[i] < -w["under"]:
            w.update(under=float(-d[i]), where=f"cell ({i % m.nx}, {i // m.nx}) z {mod.z[i]:.4f} {'fill' if mod.mat[i] else 'soil'}",
                     t=t0 + dt)
        w["steps"] += 1

    out, t, u = integrate(mod, u0, phases, Settings(), acc, lambda *a: None)
    w.update(outcome=out, mesh=mesh_name, soil=soil, fed=fed, krmean=mod.krmean)
    return w


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/parflow-runs/unit2d/smoke/diag_undershoot.json")
    if os.path.exists(out):
        raise SystemExit(f"{out} exists: a written JSON is not rewritten")
    res = {}
    for mesh_name in ("F0", "F2"):
        for soil in ("loam", "clay"):
            r = one(mesh_name, soil, True)
            res[f"{mesh_name} {soil} fed"] = r
            print(f"{mesh_name} {soil} fed ({r['krmean']}): {r['outcome']}; S in [{r['S_min']:.6f}, {r['S_max']:.6f}]; largest fall below the "
                  f"start {r['under']:.2e} m at {r['where']} t {r['t']}", flush=True)
    json.dump(res, open(out, "w"), indent=1)
