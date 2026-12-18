#!/usr/bin/env python3
"""V5 (registration 5df0baf §2.4): steady vertical flow at a fixed downward flux q in a loam and in a clay column above a
water table held at the base (p = 0 at z = 0), graded z (the z spacing of F0 and of F1 turned over, so that the fine
cells are at the water table, where the profile varies), the in-house face rules. The
steady pressure profile against an independent quadrature of dpsi/dz = q / (Ks kr(psi)) - 1 from z = 0 (scipy solve_ivp,
rtol 1e-12, with the same curves). Passes when every cell is within 0.001 m on the finer mesh and the largest error falls
from the coarser to the finer. Writes v5.json."""
import json
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import numpy as np  # noqa: E402
from scipy.integrate import solve_ivp  # noqa: E402

import curves as cv  # noqa: E402
import mesh as ms  # noqa: E402
from model import Model  # noqa: E402
from solver import Settings, newton  # noqa: E402

FLUX = dict(loam=0.1, clay=0.05)                           # m/d, under Ks: the surface stays dry


def steady(level, soil):
    dz = ms.family("F", level).dz[::-1]                     # F's graded spacing, turned over: fine at the water table,
    col = ms.Mesh([1.0], dz, f"col F{level} reversed")      # where this profile varies (from p = 0 to its drained value)
    mod = Model(col, soil, False, "inhouse", 5e-4, bottom_head=0.0)
    q = FLUX[soil]
    u = np.concatenate([-mod.z, [-3.0]])                     # hydrostatic above the held water table
    st = Settings(max_newton=60)
    # backward Euler with growing steps, then repeated steps of 1e4 d until the profile stops changing (steady)
    for dt in (1e-3, 1e-2, 0.1, 1.0, 10.0, 100.0, 1e3) + (1e4,) * 40:
        ok, v, it, reason, block, r = newton(mod, u, u, dt, q, 0.0, st)
        if not ok:
            raise SystemExit(f"{soil} F{level}: steady solve failed at dt {dt}: {reason} {block}")
        change = float(np.abs(v - u).max())
        u = v
        if dt == 1e4 and change < 1e-12:
            break
    c = cv.Curves(cv.SOILS[soil], 5e-4)
    sol = solve_ivp(lambda z, y: [q / (c.Ks * c.kr(np.array([y[0]]))[0][0]) - 1.0], (0.0, 3.0), [0.0], rtol=1e-12, atol=1e-14,
                    dense_output=True, method="LSODA")
    ref = sol.sol(mod.z)[0]
    err = u[:mod.nc] - ref
    mod.residual(u, u, 1e4, q, 0.0, jac=False)
    F = mod.last_fluxes()["F"]
    return dict(level=level, cells=col.nz, max_err_m=float(np.abs(err).max()), flux_spread=float(np.abs(-F - q).max()),
                last_change_m=change,
                p_top=float(u[mod.nc - 1]), ref_top=float(ref[-1]))


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/parflow-runs/unit2d/verify/v5.json")
    if os.path.exists(out):
        raise SystemExit(f"{out} exists: a written JSON is not rewritten")
    res, ok = {}, True
    for soil in ("loam", "clay"):
        a, b = steady(0, soil), steady(1, soil)
        good = b["max_err_m"] <= 1e-3 and b["max_err_m"] < a["max_err_m"]
        res[soil] = dict(coarse=a, fine=b, ok=good)
        ok = ok and good
        print(soil, f"F0 z: max err {a['max_err_m']:.2e} m; F1 z: {b['max_err_m']:.2e} m; flux spread {b['flux_spread']:.1e} m/d; ok {good}")
    res["passes"] = ok
    print("V5 passes:", ok)
    json.dump(res, open(out, "w"), indent=1)
    sys.exit(0 if ok else 1)
