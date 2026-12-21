"""CHAIN-9 (chain registration 48e5bd2 §2.1, §2.3, §4 H0): nine closed units solved one after another (unitrun.run), unit 1
with no run-on, unit k + 1 fed by the surface outflow of unit k at unit k's own step ends (series_runon.Source). Every
chain is computed whole from unit 1 within one wall cap (55 min); a unit that does not complete stops the chain.

h0_chain reads a chain's H0: each unit's and fill's balance against the unit's rain plus run-on; the transfer (the
source's cumulative outflow against the receiver's applied run-on, which meters.py reconstructs from the first cell's
storage and fluxes independently of the prescribed term, at every source step end, within 0.01 L/m); and the chain
balance (rain on the units, minus the last unit's outflow, minus the change of every unit's stored water, within 0.1 % of
the rain, on the union of the units' step ends, with stored water and cumulative volumes linear between each unit's step
ends: rain, run-on and outflow are constant over a step, so the linear form is exact).

The slope (registration 68de303 §2.1, §2.2): every unit takes the chain's slope and sheet slope, and unit k starts at the
offset k - 1 in the strip's x; the chain balance takes each unit's own start. A chain.json without them (every archived
chain) is level with the sheet at 0.02.
"""
import argparse
import json
import os
import sys
import time

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import case  # noqa: E402
import chain_read  # noqa: E402
import curves as cv  # noqa: E402
import unitrun  # noqa: E402
from model import Model  # noqa: E402
from solver import Settings  # noqa: E402

L = 1000.0
CAP_S = 3300.0


def run_chain(out, soil, phases, mesh_spec, mode, st, n_units=9, kind="smoke", deadline=None, cap_s=CAP_S, checkpoint_s=60.0,
              slope=0.0, sheet_slope=cv.SLOPE):
    os.makedirs(out, exist_ok=False)
    t0 = time.time()
    deadline = deadline if deadline is not None else t0 + cap_s
    units, source = [], None
    for k in range(1, n_units + 1):
        d = os.path.join(out, f"u{k}")
        s = unitrun.run(d, soil, "unit", phases, mesh_spec, mode, 5e-4, st, source=source, kind=kind,
                        checkpoint_s=checkpoint_s, deadline=deadline, label=(f"u{k - 1}" if k > 1 else None),
                        slope=slope, sheet_slope=sheet_slope, x0=float(k - 1))
        units.append(dict(unit=k, outcome=s["outcome"], wall_s=s["wall_s"], steps=s["accepted"], failed=s["failed"]))
        if s["outcome"] != "completed":
            break
        source = unitrun.outflow_source(d)
    outcome = "completed" if len(units) == n_units and all(u["outcome"] == "completed" for u in units) else \
        ("capped" if units[-1]["outcome"] == "capped" else "stopped")
    res = dict(soil=soil, phases=phases, mesh=mesh_spec, mode=mode, n_units=n_units, solver=st.asdict(), kind=kind,
               slope=float(slope), sheet_slope=float(sheet_slope),
               units=units, outcome=outcome, wall_s=time.time() - t0, cap_s=cap_s, git=case.manifest())
    with open(os.path.join(out, "chain.json"), "w") as f:
        json.dump(res, f, indent=1)
    print(f"{os.path.basename(out)}: chain {outcome} in {res['wall_s']:.0f} s ({len(units)} units)", flush=True)
    return res


def _rain_cum(phases, t):
    """The rain on 1 m of surface up to times t [m^2], piecewise linear over the phases."""
    t = np.asarray(t, float)
    out, t0 = np.zeros_like(t), 0.0
    for _n, r, d in phases:
        out += r * np.clip(t - t0, 0.0, d)
        t0 += d
    return out


def h0_chain(d, _drop_last_outflow=False):
    ch = json.load(open(os.path.join(d, "chain.json")))
    phases, n = ch["phases"], ch["n_units"]
    res = dict(units=[], transfer=[], ok=True)
    ser, summ = [], []
    for k in range(1, n + 1):
        p = os.path.join(d, f"u{k}")
        if not os.path.exists(os.path.join(p, "summary.json")):
            res.update(ok=False, why=f"unit {k} has no summary")
            return res
        s = json.load(open(os.path.join(p, "summary.json")))
        summ.append(s)
        ser.append(np.load(os.path.join(p, "series.npz")))
        denom = s["rain_L"] + s["runon_L"]
        w = s["worst_imbalance_L"]
        u_ok = w.get("unit") is not None and np.isfinite(w["unit"]) and w["unit"] <= 1e-3 * denom
        f_ok = w.get("fill") is not None and np.isfinite(w["fill"]) and w["fill"] <= 1e-3 * denom
        res["units"].append(dict(unit=k, unit_imb_L=w.get("unit"), fill_imb_L=w.get("fill"), denom_L=denom, unit_ok=bool(u_ok),
                                 fill_ok=bool(f_ok), outcome=s["outcome"]))
        res["ok"] = res["ok"] and u_ok and f_ok and s["outcome"] == "completed"
    worst = 0.0
    for k in range(2, n + 1):                                        # the transfer, at every source step end
        src, rec = ser[k - 2], ser[k - 1]
        r = chain_read.transfer_check(src["t"], src["Q"], rec["t"], rec["runon_applied"])
        res["transfer"].append(dict(unit=k, **r))
        worst = max(worst, r["worst_L"])
        res["ok"] = res["ok"] and r["ok"]
    res["transfer_worst_L"] = worst
    # the chain balance on the union of step ends
    mod = Model(case.make_mesh(ch["mesh"]), ch["soil"], True, ch["mode"], 5e-4, slope=ch.get("slope", 0.0),
                sheet_slope=ch.get("sheet_slope", cv.SLOPE))
    s0 = []                                                          # each unit's own start (unit k at the offset k - 1)
    for k in range(n):
        u0 = case.initial_state(mod, float(k))
        pore, ss = mod.storage(u0[:mod.nc])
        s0.append(float((pore + ss).sum() + (mod.m.dx * mod.pond_depth(u0)).sum()))
    tu = np.unique(np.concatenate([[0.0]] + [s["t"] for s in ser]))
    stored = np.zeros_like(tu)
    for s, s0k in zip(ser, s0):
        tot = sum(s[f"region_{r}"] for r in ("up", "channel", "down", "below")) + s["pond"]
        stored += np.interp(tu, np.concatenate([[0.0], s["t"]]), np.concatenate([[s0k], tot])) - s0k
    out_n = np.interp(tu, np.concatenate([[0.0], ser[-1]["t"]]), np.concatenate([[0.0], np.cumsum(ser[-1]["Q"])]))
    if _drop_last_outflow:
        out_n = np.zeros_like(out_n)
    rain = n * _rain_cum(phases, tu)
    imb = rain - out_n - stored
    total_rain = n * _rain_cum(phases, [sum(p[2] for p in phases)])[0]
    frac = float(np.abs(imb).max() / total_rain) if np.all(np.isfinite(imb)) else np.inf
    res.update(chain_balance_frac=frac, chain_balance_worst_L=L * float(np.abs(imb).max()), union_times=len(tu))
    res["ok"] = res["ok"] and frac <= 1e-3
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--soil", choices=["loam", "clay"], required=True)
    ap.add_argument("--storm", choices=list(case.STORMS), default="long")
    ap.add_argument("--mesh", required=True)
    ap.add_argument("--mode", choices=["inhouse", "parflow"], default="inhouse")
    ap.add_argument("--n-units", type=int, default=9)
    ap.add_argument("--dt-max", type=float, default=Settings.dt_max)
    ap.add_argument("--kind", choices=["read", "smoke", "verify", "test"], default="smoke")
    ap.add_argument("--cap-s", type=float, default=CAP_S, help="the whole chain's cap [s] (loam mesh study, 2026-12-19)")
    ap.add_argument("--slope", type=float, default=0.0, help="the soil slope S = sin theta (registration 68de303)")
    ap.add_argument("--sheet-slope", type=float, default=cv.SLOPE, help="the slope in the sheet's coefficient")
    a = ap.parse_args()
    run_chain(a.out, a.soil, case.STORMS[a.storm], a.mesh, a.mode, Settings(dt_max=a.dt_max), n_units=a.n_units, kind=a.kind,
              cap_s=a.cap_s, slope=a.slope, sheet_slope=a.sheet_slope)
