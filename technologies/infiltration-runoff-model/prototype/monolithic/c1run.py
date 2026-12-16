#!/usr/bin/env python3
"""Arm B, C1 (registration §3, §5, §7): the monolithic C1 system from t = 0 to 0.9 d on the coupled step rule (README), with the
records the decision rule reads: every accepted step (time, length, Newton iterations of the accepted attempt), every failed attempt
(time, reason, iterations), the redo rung's uses, and at every archived time the stores, the exchange, capture, spill, overflow, the
edge outflow, the books and R (w4b2.recharge with v4_soil_mask).

    caffeinate -s -i ../../.venv/bin/python c1run.py --out ~/parflow-runs/armB/c1 [--cap-div 64] [--ramp 0.03125] [--share cap]
"""
import argparse
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
for _p in (HERE, os.path.join(ROOT, "network"), os.path.join(ROOT, "parflow", "cases")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
from pmono.c1 import C1                                           # noqa: E402
from pmono.stepper import Integrator, Stall, StepRule             # noqa: E402
import d5                                                         # noqa: E402  (power, git, freshness)

T_END, RAIN_SWITCH = 0.9, 0.6
A3_JSON = os.path.expanduser("~/parflow-runs/w4b3e/W4b3e_A3.json")
A3_JSON_SHA = "88d0327857dbae675b6f267a45852852332d59173efe209887b0883389842c60"
R_REF, R_MARK = 2.7702, 0.067                                     # registration §3 (rc_clay_dry_ref.npz), §7 (October coupler's error)


def rain_of(t):
    return 0.5 if t < RAIN_SWITCH - 1e-9 else 0.0


def recharge(s, p):
    """R [m^3]: w4b2.recharge over v4_soil_mask, the host's final state against the initial one."""
    import w4b2
    from pids_network.sidecar import parflow_host as ph
    cfg = s.cfg
    p1 = np.asarray(p, float).reshape(s.host.shape)
    p0 = ph.initial_pressure_field(cfg, ("const", s.psi_i))
    return float(w4b2.recharge(cfg, p0, ph.saturation_of_pressure(cfg, p0), p1, ph.saturation_of_pressure(cfg, p1), w4b2.v4_soil_mask(cfg, "rc")))


def _jsonable(rec):
    return {k: (v.tolist() if isinstance(v, np.ndarray) else v) for k, v in rec.items()}


def run_series(s, times, cap_div=32, rule=None, log=None, record_dir=None):
    """Integrate C1 over the archived `times` (cap = interval / cap_div); a stall ends the series and is returned as a result.
    `record_dir`: the periodic record (the reviewer, 2026-12-16) -- each archived time appends one line to series.jsonl and writes
    state_####.npz once (x, t, the carried step, the transfer meters), so a crawl or a stall can be inspected from a saved state."""
    rule = StepRule(rung="max", stretch=True) if rule is None else rule
    L = s.layout
    it = Integrator(s, s.initial(), rain_of, rule, switches=(RAIN_SWITCH,))
    n_seg, n_su = s.Vmax.size, len(s.sumps)
    acc = dict(E=np.zeros(n_seg), r=np.zeros(n_seg), c=np.zeros(n_su), s=np.zeros(n_su), O=np.zeros(len(s.no_sump)))

    def on_accept(x, t0, hs):                                     # end-of-step rates (backward Euler) x the step
        info = {}
        s.residual(x, s.old_of(x), hs, rain_of(t0), info=info)    # the exchange at the accepted state (old only shapes the call)
        acc["E"] += hs * info["E"]
        for k in ("r", "c", "s", "O"):
            acc[k] += hs * x[L[k]]
    it.on_accept = on_accept
    it.on_snapshot = lambda: {k: v.copy() for k, v in acc.items()}      # a §6.2 redo rolls the meters back with its state
    it.on_restore = lambda tok: acc.update({k: v.copy() for k, v in tok.items()})
    host0 = dict(soil=s.soil_water(it.p), ss=s.ss_water(it.p), pond=s.pond_volume(it.p))

    def snap(rec):
        x = it.p
        return dict(t=rec["t"], rain=rec["rain"], out=float(sum(np.sum(v) for v in rec["out"].values())),
                    soil=rec["soil"] - host0["soil"], ss=rec["ss"] - host0["ss"], pond=rec["pond"] - host0["pond"],
                    V=x[L["V"]].copy(), E=acc["E"].copy(), r=acc["r"].copy(), c=acc["c"].copy(), s=acc["s"].copy(), O=acc["O"].copy(),
                    R=recharge(s, s.host_p(x)), steps=rec["steps"], newton=rec["newton"], solves=rec["solves"], failures=rec["failures"],
                    wall=rec["wall"])
    def keep(rec):
        recs.append(rec)
        if record_dir is None:
            return
        i = len(recs) - 1
        path = os.path.join(record_dir, f"state_{i:04d}.npz")
        if os.path.exists(path):
            raise FileExistsError(f"{path} exists (written once)")
        np.savez(path, x=it.p, t=rec["t"], h=it.h, **{f"acc_{k}": v for k, v in acc.items()})
        with open(os.path.join(record_dir, "series.jsonl"), "a") as f:
            f.write(json.dumps(_jsonable(rec), default=float) + "\n")
            f.flush()
            os.fsync(f.fileno())

    recs = []
    keep(snap(it.record()))
    stall, last_log = None, time.perf_counter()
    try:
        for t0, t1 in zip(times[:-1], times[1:]):
            keep(snap(it.advance_to(t1, cap=(t1 - t0) / cap_div)))
            if log is not None and time.perf_counter() - last_log > 300:
                r = recs[-1]
                log(f"t {r['t']:.5f} d, steps {r['steps']}, newton {r['newton']}, failures {r['failures']}, rung {len(it.rung_log)}, "
                    f"V {r['V'].sum():.4f} m3, R {r['R']:.4f}, wall {r['wall']:.0f} s; {d5.power()}")
                last_log = time.perf_counter()
    except Stall as e:
        stall = dict(t=float(e.t), h=float(e.h), message=str(e), last_time_reached=float(recs[-1]["t"]),
                     fail_log=[[float(a), float(b), str(c), float(d), int(k)] for a, b, c, d, k in e.fail_log])
        if log is not None:
            log(f"STALL: {e}")
    V0 = 0.0
    books = [r["rain"] - r["soil"] - r["ss"] - r["pond"] - (r["V"].sum() - V0) - r["out"] for r in recs]
    return dict(recs=recs, books=np.array(books), stall=stall, step_log=np.array(it.step_log), t_log=np.array(it.t_log),
                its_log=np.array(it.its_log, int), fail_log=list(it.fail_log), fail_block=list(it.fail_block), rung_log=list(it.rung_log),
                x=it.p.copy())


def flag_windows():
    """Arm A's 39 flagged chunks on C1: (t, t_end) of W4b-3e A3's `decisive.flags` (registration §5 item 5)."""
    import hashlib
    raw = open(A3_JSON, "rb").read()
    if hashlib.sha256(raw).hexdigest() != A3_JSON_SHA:
        raise RuntimeError("W4b3e_A3.json differs from the hash this reading was written for")
    return [(float(f["t"]), float(f["t_end"])) for f in json.loads(raw)["decisive"]["flags"]]


def window_reading(res, windows):
    """Accepted steps that START inside any window, their Newton counts, the failed attempts inside, any redo rung inside."""
    t, its = np.asarray(res["t_log"], float), np.asarray(res["its_log"], int)
    inside = lambda x: any(a <= x < b for a, b in windows)
    m = np.array([inside(x) for x in t], bool)
    nf = sum(1 for f in res["fail_log"] if inside(float(f[0])))
    return dict(steps=int(m.sum()), median_newton=(float(np.median(its[m])) if m.any() else None), max_newton=(int(its[m].max()) if m.any() else None),
                failures=int(nf), rung_used=any(any(a < u["T"] and u["t0"] < b for a, b in windows) for u in res["rung_log"]))


def reading(res):
    """The §7 pieces this run can give alone (the halving term of the accuracy mark needs the cap/64 run)."""
    t, its = res["t_log"], res["its_log"]
    ft = np.array([f[0] for f in res["fail_log"]], float)
    win = {}
    for a, b in ((0.30, 0.42), (0.42, 0.437363 + 1e-9)):
        m = (t >= a) & (t < b)
        nf = int(((ft >= a) & (ft < b)).sum())
        win[f"{a:.2f}-{b:.4f}"] = dict(steps=int(m.sum()), median_newton=(float(np.median(its[m])) if m.any() else None),
                                       max_newton=(int(its[m].max()) if m.any() else None), failures=nf,
                                       failure_rate=(nf / int(m.sum()) if m.any() else None),
                                       rung_used=any(a <= u["t0"] < b for u in res["rung_log"]))
    end = res["recs"][-1]
    try:
        flags = window_reading(res, flag_windows())
    except (OSError, RuntimeError) as err:
        flags = dict(error=str(err))
    return dict(arm_a_flag_windows=flags, completed=res["stall"] is None, t_reached=float(end["t"]), R=float(end["R"]), R_err=float(end["R"] - R_REF),
                min_step=float(res["step_log"].min()) if res["step_log"].size else None, run_median_newton=float(np.median(its)) if its.size else None,
                windows=win, rung_uses=len(res["rung_log"]), books_worst=float(np.max(np.abs(res["books"]))), failures=len(res["fail_log"]))


def run(out, cap_div=32, ramp=0.0625, share="headflux"):
    import clay_control as cc
    d5.check_fresh(out)
    if "AC Power" not in d5.power():
        raise SystemExit("on battery: not launched")
    g = d5.git_state()
    if g["prototype_dirty"]:
        raise SystemExit("the prototype tree has uncommitted changes: not launched")
    os.makedirs(out)
    logf = open(os.path.join(out, "run.log"), "a")

    def log(msg):
        line = f"{time.strftime('%H:%M:%S')} {msg}"
        print(line, flush=True)
        logf.write(line + "\n")
        logf.flush()

    times = cc.nominal_times()
    s = C1(ramp_width=ramp, dw_share=share)
    tag = "C1" + ("" if cap_div == 32 else f"_cap{cap_div}") + ("" if ramp == 0.0625 else f"_ramp{ramp:g}") + ("" if share == "headflux" else "_capshare")
    log(f"{tag}: {len(times)} times to {times[-1]:.6f} d; cap = interval / {cap_div}; ramp {ramp} m; {s.n} unknowns; git {g['head'][:7]}; {d5.power()}")
    w0 = time.perf_counter()
    res = run_series(s, times, cap_div=cap_div, log=log, record_dir=out)
    wall = time.perf_counter() - w0
    rd = reading(res)
    recs = res["recs"]
    out_json = dict(tag=tag, cap_div=cap_div, ramp=ramp, dw_share=share, rule=StepRule(rung="max", stretch=True).__dict__, git=g, wall_s=wall, power_end=d5.power(),
                    unknowns=s.n, stall=res["stall"], rung_log=res["rung_log"], reading=rd,
                    failures_log=[[float(a), float(b), str(c), float(d), int(k)] for a, b, c, d, k in res["fail_log"]],
                    failures_block=list(res["fail_block"]),
                    end=dict(t=float(recs[-1]["t"]), R=float(recs[-1]["R"]), V=[float(v) for v in recs[-1]["V"]],
                             E=[float(v) for v in recs[-1]["E"]], capture=float(recs[-1]["c"].sum()), spill=float(recs[-1]["s"].sum()),
                             overflow=[float(v) for v in recs[-1]["O"]], cut=[float(v) for v in recs[-1]["r"]], out=recs[-1]["out"],
                             rain=recs[-1]["rain"], books=float(res["books"][-1])))
    with open(os.path.join(out, f"{tag}.json"), "x") as f:
        json.dump(out_json, f, indent=1, default=float)
    arr = lambda k: np.array([r[k] for r in recs])
    np.savez(os.path.join(out, f"{tag}.npz"), t=arr("t"), rain=arr("rain"), out=arr("out"), soil=arr("soil"), ss=arr("ss"), pond=arr("pond"),
             V=arr("V"), E=arr("E"), r=arr("r"), c=arr("c"), s=arr("s"), O=arr("O"), R=arr("R"), books=res["books"], steps=arr("steps"),
             newton=arr("newton"), failures=arr("failures"), step_log=res["step_log"], t_log=res["t_log"], its_log=res["its_log"], x=res["x"])
    log(f"{tag}: {'done' if res['stall'] is None else 'STALLED'} in {wall:.0f} s; t {rd['t_reached']:.5f}; R {rd['R']:.4f} (ref 2.7702, "
        f"err {rd['R_err']:+.4f}); rung uses {rd['rung_uses']}; failures {rd['failures']}; books worst {rd['books_worst']:.2e} m3")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--cap-div", type=int, default=32)
    ap.add_argument("--ramp", type=float, default=0.0625)
    ap.add_argument("--share", choices=("headflux", "cap"), default="headflux")
    a = ap.parse_args()
    run(os.path.expanduser(a.out), a.cap_div, a.ramp, a.share)


if __name__ == "__main__":
    main()
