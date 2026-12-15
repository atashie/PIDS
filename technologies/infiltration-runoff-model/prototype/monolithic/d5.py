#!/usr/bin/env python3
"""Arm B, day-5 check (registration §6 and §6.1): the prototype host, featureless, against ParFlow's featureless RC-box
controls on the same grid. At every archived time t > 0, the cumulative edge runoff (`lane_all`) and the complete
storage change (with specific storage, as the reviewer required on 2026-12-15) each within 0.5 % of the cumulative rain,
and the prototype's books within 0.5 %. The worst time is reported. See README.md for the step rule and the readings.

    caffeinate -s -i ../../.venv/bin/python d5.py run --case d5a --out ~/parflow-runs/armB/d5a
    caffeinate -s -i ../../.venv/bin/python d5.py run --case d5a --out ~/parflow-runs/armB/d5a_half --cap-div 64
"""
import argparse
import json
import os
import subprocess
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
for _p in (HERE, os.path.join(ROOT, "network"), os.path.join(ROOT, "parflow", "cases")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
from pmono import control as ctl                                  # noqa: E402
from pmono.box import Box                                         # noqa: E402
from pmono.host import Host                                       # noqa: E402
from pmono.stepper import Integrator, Stall, StepRule             # noqa: E402

RUNS = os.path.expanduser("~/parflow-runs")
BAR_PCT = 0.5
CASES = {
    "d5a": dict(control=os.path.join(RUNS, "w4b3e/A3_ctl/control.npz"),
                sha256="1b058f6732e99f23554d7aac608b0a27e8ab78491e10d509599051d0e47a4a09", soil="clay", psi=-150.0, gate=True),
    "d5b": dict(control=os.path.join(RUNS, "w4b3e/A2_ctl/control.npz"),
                sha256="8edad1eb6dac031680a62423a6c3aab123537ba7d3d1638112557dd62f0336a1", soil="loam", psi=-150.0, gate=True),
    # §6.1: the clay host after rain, before C1 is read (not a day-5 condition)
    "d5c": dict(control=os.path.join(RUNS, "armB/clay_ctl_09/ctl/control.npz"),
                sha256="11970c899a7bb63216c4960f7e0663a680f69fa5e028acf1b6f13cc612ae337d", soil="clay", psi=-150.0, gate=False),
}
RAIN_SWITCH = 0.6


def check_fresh(d):
    if os.path.exists(d):
        raise FileExistsError(f"{d} exists; every run directory is fresh")


def power():
    out = subprocess.run(["pmset", "-g", "batt"], capture_output=True, text=True).stdout.splitlines()
    return out[0].strip() if out else "unknown"


def git_state():
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=HERE, capture_output=True, text=True).stdout.strip()
    dirty = subprocess.run(["git", "status", "--porcelain", "."], cwd=HERE, capture_output=True, text=True).stdout.strip()
    return dict(head=head, prototype_dirty=bool(dirty))


def run_series(host, p0, times, rain, cap_div=32, switches=(), log=None, rule=StepRule()):
    """Integrate over the archived `times` (each an interval end; cap = interval / cap_div). Returns the series at every
    time (t = 0 first) and the step logs."""
    it = Integrator(host, p0, rain, rule, switches)
    recs = [it.record()]
    last_log = time.perf_counter()
    stall = None
    try:
        for t0, t1 in zip(times[:-1], times[1:]):
            recs.append(it.advance_to(t1, cap=(t1 - t0) / cap_div))
            if log is not None and time.perf_counter() - last_log > 300:
                r = recs[-1]
                log(f"t {r['t']:.5f} d, steps {r['steps']}, newton {r['newton']}, failures {r['failures']}, wall {r['wall']:.0f} s; {power()}")
                last_log = time.perf_counter()
    except Stall as e:                                            # a result (registration §5): the series up to the last time reached
        stall = dict(t=float(e.t), h=float(e.h), message=str(e), last_time_reached=float(recs[-1]["t"]),
                     fail_log=[[float(a), float(b), str(c), float(d), int(k)] for a, b, c, d, k in e.fail_log])
        if log is not None:
            log(f"STALL: {e}")
    r0 = recs[0]
    a = lambda k: np.array([r[k] for r in recs], float)
    north = np.array([np.sum(r["out"]["north"]) for r in recs])
    other = np.array([sum(np.sum(r["out"][k]) for k in ("south", "east", "west")) for r in recs])
    d_soil, d_ss, d_pond = a("soil") - r0["soil"], a("ss") - r0["ss"], a("pond") - r0["pond"]
    rain_v = a("rain")
    return dict(t=a("t"), rain=rain_v, lane=north, other_edges=other, soil=d_soil, store=d_soil + d_ss, pond=d_pond,
                books=rain_v - d_soil - d_ss - d_pond - north - other, books_ledger=rain_v - d_soil - d_pond - north - other,
                steps=a("steps"), newton=a("newton"), solves=a("solves"), failures=a("failures"), backtracks=a("backtracks"),
                wall=a("wall"), max_step=float(recs[-1]["max_step"]), min_step=float(recs[-1]["min_step"]),
                step_log=np.array(it.step_log), t_log=np.array(it.t_log), its_log=np.array(it.its_log, int), p=it.p.copy(),
                soil0=float(r0["soil"]), ss0=float(r0["ss"]), stall=stall,
                fail_t=np.array([x[0] for x in it.fail_log], float), fail_h=np.array([x[1] for x in it.fail_log], float),
                fail_reason=np.array([x[2] for x in it.fail_log], str), fail_fmax=np.array([x[3] for x in it.fail_log], float),
                fail_its=np.array([x[4] for x in it.fail_log], int), rung_log=list(it.rung_log), trajectory_steps=len(it.step_log))


def compare(p, c, bar=BAR_PCT):
    """The D5 reading at every archived time t > 0: (prototype - control) / cumulative rain [%] for `lane` and `store`,
    `soil` informative; the prototype's books / cumulative rain [%]. Worst |value| named with its time."""
    if p["t"].size != c["t"].size or not np.allclose(p["t"], c["t"], atol=1e-9, rtol=0):
        raise ValueError("the prototype's times differ from the control's")
    if not np.allclose(p["rain"], c["rain"], rtol=1e-9, atol=1e-12):
        raise ValueError("the prototype's rain differs from the control's")
    m = c["rain"] > 0
    t, R = c["t"][m], c["rain"][m]

    def worst(v):
        i = int(np.argmax(np.abs(v)))
        return dict(worst_pct=float(v[i]), worst_t=float(t[i]), at_end_pct=float(v[-1]), max_abs_pct=float(abs(v[i])), pass_=bool(abs(v[i]) <= bar))

    out = dict(n_times=int(m.sum()), bar_pct=bar)
    for k in ("lane", "store", "soil"):
        out[k] = worst(100.0 * (p[k][m] - c[k][m]) / R)
    out["books"] = worst(100.0 * p["books"][m] / R)
    out["books_ledger"] = worst(100.0 * p["books_ledger"][m] / R)
    for k in ("lane", "store", "soil", "books", "books_ledger"):
        out[k]["pass"] = out[k].pop("pass_")
    out["pass"] = bool(out["lane"]["pass"] and out["store"]["pass"] and out["books"]["pass"])
    return out


def rain_of(t):
    return 0.5 if t < RAIN_SWITCH - 1e-9 else 0.0                 # w4b_ladder.rain_of (RATE 0.5 m/d, STORM 0.6 d)


def run(case, out, cap_div):
    import w4b_ladder as w
    c = CASES[case]
    check_fresh(out)
    on_ac = "AC Power" in power()
    if not on_ac:
        raise SystemExit("on battery: not launched")
    g = git_state()
    if g["prototype_dirty"]:
        raise SystemExit("the prototype tree has uncommitted changes: not launched")
    os.makedirs(out)
    logf = open(os.path.join(out, "run.log"), "a")

    def log(msg):
        line = f"{time.strftime('%H:%M:%S')} {msg}"
        print(line, flush=True)
        logf.write(line + "\n")
        logf.flush()

    cs = ctl.load(c["control"], c["sha256"])
    cfg = w.box("rc", c["soil"], 0.25, sumps=False, liner=True)
    host = Host(Box.from_config(cfg))
    tag = case.upper() + ("" if cap_div == 32 else f"_cap{cap_div}")
    log(f"{tag}: {c['control']} ({len(cs['t'])} times to {cs['t'][-1]:.6f} d); cap = interval / {cap_div}; git {g['head'][:7]}; {power()}")
    w0 = time.perf_counter()
    rule = StepRule(rung="max")                                   # registration §6.2 (Arik, 2026-12-15): the max-norm redo of a stalled interval
    p = run_series(host, np.full(host.shape, c["psi"]), cs["t"], rain_of, cap_div=cap_div, switches=(RAIN_SWITCH,), log=log, rule=rule)
    wall = time.perf_counter() - w0
    n = p["t"].size
    cpre = {k: cs[k][:n] for k in ("t", "rain", "lane", "store", "soil")}
    r = compare(p, cpre) if n > 1 else None
    dp = p["p"] - cs["press"] if p["stall"] is None else None              # the control's end state is not the stall's time
    res = dict(case=case, tag=tag, control=c["control"], control_sha256=c["sha256"], gate=c["gate"], soil=c["soil"], psi_i=c["psi"],
               cap_div=cap_div, rule=rule.__dict__, rung_log=p["rung_log"], trajectory_steps=p["trajectory_steps"], git=g, wall_s=wall, power_end=power(), completed=p["stall"] is None,
               stall=p["stall"], median_newton_per_step=float(np.median(p["its_log"])) if p["its_log"].size else None,
               failures_log=[[float(ft), float(fh), str(fr), float(ff), int(fi)] for ft, fh, fr, ff, fi in
                             zip(p["fail_t"], p["fail_h"], p["fail_reason"], p["fail_fmax"], p["fail_its"])],
               steps=int(p["steps"][-1]),
               newton=int(p["newton"][-1]), solves=int(p["solves"][-1]), failures=int(p["failures"][-1]), backtracks=int(p["backtracks"][-1]),
               max_step=p["max_step"], min_step=p["min_step"], soil0_m3=p["soil0"], ss0_m3=p["ss0"],
               end=dict(t=float(p["t"][-1]), rain=float(p["rain"][-1]), lane_proto=float(p["lane"][-1]), lane_ctl=float(cs["lane"][-1]),
                        store_proto=float(p["store"][-1]), store_ctl=float(cs["store"][-1]), other_edges=float(p["other_edges"][-1]),
                        pond_proto=float(p["pond"][-1])),
               final_press=None if dp is None else dict(max_abs_dp=float(np.max(np.abs(dp))), max_abs_dp_top=float(np.max(np.abs(dp[-1]))),
                                                         pond_proto_m3=float(host.pond_volume(p["p"])), pond_ctl_m3=float(host.pond_volume(cs["press"]))),
               reading=r, d5_pass=bool(r is not None and r["pass"] and p["stall"] is None))
    with open(os.path.join(out, f"{tag}.json"), "x") as f:
        json.dump(res, f, indent=1)
    np.savez(os.path.join(out, f"{tag}.npz"), **{k: v for k, v in p.items() if isinstance(v, np.ndarray)},
             ctl_t=cs["t"], ctl_rain=cs["rain"], ctl_lane=cs["lane"], ctl_store=cs["store"], ctl_soil=cs["soil"])
    if r is None:
        log(f"{tag}: stalled before the first archived time; {wall:.0f} s")
        return
    log(f"{tag}: {'done' if p['stall'] is None else 'STALLED, read to ' + format(p['t'][-1], '.6f') + ' d,'} in {wall:.0f} s; lane worst "
        f"{r['lane']['worst_pct']:+.4f} % at {r['lane']['worst_t']:.5f}; store worst {r['store']['worst_pct']:+.4f} % at "
        f"{r['store']['worst_t']:.5f}; books worst {r['books']['worst_pct']:+.5f} %; pass {r['pass'] and p['stall'] is None}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=("run",))
    ap.add_argument("--case", choices=sorted(CASES), required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--cap-div", type=int, default=32)
    a = ap.parse_args()
    run(a.case, os.path.expanduser(a.out), a.cap_div)


if __name__ == "__main__":
    main()
