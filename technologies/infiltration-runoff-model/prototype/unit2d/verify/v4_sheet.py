#!/usr/bin/env python3
"""V4 as amended by the reviewer (2026-12-18, after the builder's probe, before any read run): the kinematic sheet alone on a
sealed plane (no exchange with the ground), rain 0.5 m/d, the in-house surface equations on the x spacing of F0, F1 and
F2, backward Euler at a fixed step of t_c / 400 (fixed before reading; the read runs use the run's own step rule).

1. steady outflow within 0.1 % of r L, on F0 and F2; 2. steady outlet depth within 1 % of (r L n_M / sqrt(0.02))^(3/5), on
F2; 3. the outflow rate at ten times over [0.1, 0.6] t_c within 2 % of r L of the analytic rate, on F2; 4. the cumulative
outflow at ten times over [0.2, 2] t_c within 2 % of r L t_c, on F2, and its largest error falling by at least 1.5 per
halving from F0 to F2; 5. the rate error over the whole rise, reported. Writes v4.json."""
import json
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import numpy as np  # noqa: E402

import curves as cv  # noqa: E402
import mesh as ms  # noqa: E402
from model import Model  # noqa: E402
from solver import Settings, integrate  # noqa: E402

R_RAIN, LEN = 0.5, 1.0
A = cv.A_SHEET
TC = (LEN / (A * R_RAIN ** (2 / 3))) ** 0.6
H_STEADY = (R_RAIN * LEN / A) ** 0.6                     # = (r L n_M / sqrt(S0))^(3/5)
DT = TC / 400.0


def rate_analytic(t):
    t = np.asarray(t, float)
    return np.where(t < TC, A * (R_RAIN * t) ** (5 / 3), R_RAIN * LEN)


def cum_analytic(t):
    t = np.asarray(t, float)
    return A * R_RAIN ** (5 / 3) * np.minimum(t, TC) ** (8 / 3) * 3 / 8 + R_RAIN * LEN * np.maximum(t - TC, 0.0)


def run(level):
    m = ms.family("F", level)
    mod = Model(m, "loam", False, "inhouse", 5e-4)
    mod.T_top[:] = 0.0                                      # sealed: no exchange with the ground
    u0 = np.concatenate([0.35 - mod.z, np.zeros(mod.ns)])
    t, q, hs = [0.0], [0.0], [0.0]

    def acc(t0, dt, u_old, u, k, iters, landing, block, *extra):
        mod.residual(u, u_old, dt, R_RAIN, 0.0, jac=False)
        fl = mod.last_fluxes()
        t.append(t0 + dt)
        q.append(float(fl["q"][-1]))
        hs.append(float(fl["h"][-1]))

    st = Settings(dt_max=DT, dt_start=DT, grow=1.0, shrink=1.0)
    out, _t, _u = integrate(mod, u0, [("rain", R_RAIN, 12 * TC, 0.0)], st, acc, lambda *a: None)
    t, q = np.array(t), np.array(q)
    cum = np.concatenate([[0.0], np.cumsum(q[1:] * np.diff(t))])   # backward Euler: end-of-step rate x dt
    ts_rate = np.linspace(0.1, 0.6, 10) * TC
    ts_cum = np.linspace(0.2, 2.0, 10) * TC
    rise = np.linspace(0.05, 1.0, 20) * TC
    return dict(level=level, nx=m.nx, outcome=out,
                steady_rel=float(q[-1] / (R_RAIN * LEN) - 1.0), depth_rel=float(hs[-1] / H_STEADY - 1.0),
                rate_err=[float(x) for x in (np.interp(ts_rate, t, q) - rate_analytic(ts_rate)) / (R_RAIN * LEN)],
                cum_err=[float(x) for x in (np.interp(ts_cum, t, cum) - cum_analytic(ts_cum)) / (R_RAIN * LEN * TC)],
                rise_rate_err=[[float(f), float(e)] for f, e in zip(rise / TC, (np.interp(rise, t, q) - rate_analytic(rise)) / (R_RAIN * LEN))])


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/parflow-runs/unit2d/verify/v4.json")
    if os.path.exists(out):
        raise SystemExit(f"{out} exists: a written JSON is not rewritten")
    res = {f"F{k}": run(k) for k in (0, 1, 2)}
    f0, f1, f2 = res["F0"], res["F1"], res["F2"]
    worst = {k: max(abs(x) for x in v["cum_err"]) for k, v in res.items()}
    checks = {
        "1 steady outflow within 0.1 % (F0, F2)": abs(f0["steady_rel"]) <= 1e-3 and abs(f2["steady_rel"]) <= 1e-3,
        "2 steady outlet depth within 1 % (F2)": abs(f2["depth_rel"]) <= 1e-2,
        "3 rate at [0.1, 0.6] t_c within 2 % (F2)": max(abs(x) for x in f2["rate_err"]) <= 0.02,
        "4a cumulative over [0.2, 2] t_c within 2 % (F2)": worst["F2"] <= 0.02,
        "4b cumulative error falls >= 1.5x per halving": worst["F0"] / worst["F1"] >= 1.5 and worst["F1"] / worst["F2"] >= 1.5,
    }
    summary = dict(t_c_d=TC, t_c_s=TC * 86400, dt_fraction="t_c / 400", h_steady_m=H_STEADY, runs=res, worst_cum=worst,
                   checks=checks, passes=all(checks.values()))
    for k, v in res.items():
        print(k, f"nx {v['nx']}: steady {v['steady_rel']:+.1e}, depth {v['depth_rel']:+.1e}, rate [0.1,0.6] max "
              f"{max(abs(x) for x in v['rate_err']):.4f}, cumulative max {worst[k]:.4f}")
    for k, v in checks.items():
        print(k, v)
    print("V4 passes:", summary["passes"])
    json.dump(summary, open(out, "w"), indent=1)
    sys.exit(0 if summary["passes"] else 1)
