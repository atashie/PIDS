#!/usr/bin/env python3
"""S2 of the single-unit mesh and stall registration (4d34358 §2, §9.9): each stall described from the run's own files,
no new run. For every rung whose phase did not complete: the stop time; the last steps; every solve of the phase by return
path (pf_logs.kinsol_solves: the executed path, not the label); the final step's failed attempts; and the state at the
LAST ACCEPTED step (the last solve that returned 1 or 2, matched to its dump by time; ParFlow dumps the failed iterate of
the last attempt, which is not used) and at the accepted step before it: pond depth per surface cell, saturated cells,
the unsaturated cells nearest saturation, and the cells and surface cells that changed side between those two states.
Usage: unitmesh_s2.py <run dir> ... --out <json> (the run folders are only read)."""
import argparse
import collections
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pf_logs  # noqa: E402
import unitcell_read as ur  # noqa: E402


def step_rows(log):
    """[(seq, time, dt, dump)] of the step table (dump None on a row without one)."""
    rows, on = [], False
    for line in open(log, errors="ignore"):
        if line.startswith("Sequence #"):
            on = True
            continue
        if not on:
            continue
        p = line.split()
        if len(p) >= 3 and p[0].isdigit():
            rows.append((int(p[0]), float(p[1]), float(p[2]), int(p[4]) if len(p) >= 5 and p[4].isdigit() else None))
        elif p and not p[0].startswith("-"):
            break
    return rows


def dump_at(rows, t, tol=6e-7):
    """The dump number of the step-table row nearest time t (KINSOL prints the time to 6 decimals), or None if no row is
    within tol."""
    best, err = None, tol
    for _s, tt, _dt, d in rows:
        if d is not None and abs(tt - t) <= err:
            best, err = d, abs(tt - t)
    return best


def side_changes(P0, P1):
    """Cells that crossed saturation between two states (p < 0 to p >= 0, and back)."""
    a, b = P0 >= 0.0, P1 >= 0.0
    return int((~a & b).sum()), int((a & ~b).sum())


def _bottom_run(col):
    """The number of saturated cells in the run that starts at the base of a column."""
    k = 0
    while k < len(col) and col[k]:
        k += 1
    return k


def state(P, S, lay, channels):
    top = P[-1]
    pond = np.maximum(top, 0.0)
    sat = P >= 0.0
    uns = np.where(sat, -np.inf, P)
    idx = np.argsort(uns, axis=None)[::-1][:10]
    near = [dict(k=int(k), i=int(i), p=round(float(P[k, i]), 6)) for k, i in zip(*np.unravel_index(idx, P.shape))]
    fill = np.zeros_like(sat)
    if channels:
        for u in range(lay.n_units):
            fill[np.ix_(lay.fill_layers(), lay.fill_cols(u))] = True
    wt = []                                                     # per column: the top of the lowest saturated run [m]
    zc = lay.zc()
    for i in range(P.shape[1]):
        col = sat[:, i]
        k = 0
        while k < len(col) and col[k]:
            k += 1
        wt.append(round(float(zc[k - 1] + lay.dzk[k - 1] / 2) if k > 0 else 0.0, 4))
    return dict(pond_mm=[round(1000 * v, 4) for v in pond], ponded_cells=int((pond > 0).sum()),
                sat_cells=int(sat.sum()), sat_fill=int((sat & fill).sum()), sat_soil=int((sat & ~fill).sum()),
                sat_above_water_table=int(sat.sum() - sum(_bottom_run(sat[:, i]) for i in range(P.shape[1]))),
                within_1cm=int(((P < 0) & (P > -0.01)).sum()), within_1mm=int(((P < 0) & (P > -0.001)).sum()),
                near_saturation=near, water_table_m=wt,
                top_p_min=round(float(top.min()), 6), top_p_max=round(float(top.max()), 6))


def describe(root):
    from parflow.tools.io import read_pfb
    man = json.load(open(os.path.join(root, "manifest.json")))
    lay = ur.layout_of(man)
    channels = man.get("channels", man.get("construction", "strip") == "strip")
    out = dict(tag=man["tag"], outcome=man["outcome"], setting=man.get("setting"), rungs=[])
    for rung in man["rungs"]:
        wd = os.path.join(root, f"rung{rung['rung']}")
        segs = rung.get("segments") or [dict(name=f"{man['tag']}_{p['name']}", phase=p["name"], complete=p.get("complete"))
                                         for p in rung.get("phases", []) if "dur" in p or "name" in p]
        bad = [s for s in segs if not s.get("complete")]
        if not bad:
            continue
        sg = bad[0]
        log = os.path.join(wd, f"{sg['name']}.out.log")
        if not os.path.exists(log):
            continue
        sol = pf_logs.kinsol_solves(pf_logs.kinsol_log_for(log))
        rows = step_rows(log)
        acc = [s for s in sol if s["ret"] in (1, 2)]
        t_acc = acc[-1]["t"] if acc else None
        t_prev = acc[-2]["t"] if len(acc) > 1 else None
        last_fail = []
        for s in reversed(sol):
            if s["ret"] in (1, 2):
                break
            last_fail.append(s)
        last_fail.reverse()
        fails = [s for s in sol if s["ret"] not in (1, 2)]
        r = dict(rung=rung["rung"], phase=sg.get("phase"), run=sg["name"], reached=pf_logs.reached(log),
                 n_solves=len(sol), n_failed=len(fails),
                 failed_by_path=dict(collections.Counter(s["path"] for s in fails)),
                 failed_code4_nni=dict(collections.Counter(s["nni"] for s in fails if s["ret"] == 4)),
                 lin_conv_fails_failed=sum(s["lin_conv_fails"] or 0 for s in fails),
                 lin_conv_fails_accepted=sum(s["lin_conv_fails"] or 0 for s in acc),
                 lin_its_per_newton_failed=round(sum(s["lin_its"] or 0 for s in fails) / max(1, sum(s["nni"] or 0 for s in fails)), 2),
                 lin_its_per_newton_accepted=round(sum(s["lin_its"] or 0 for s in acc) / max(1, sum(s["nni"] or 0 for s in acc)), 2),
                 final_step_attempts=[{k: s[k] for k in ("t", "ret", "path", "label", "nni", "lin_its", "lin_conv_fails",
                                                         "beta_fails", "backtracks", "fnorm_last", "fmax_last", "fmax_min")}
                                      for s in last_fail],
                 last_steps=[dict(t=t, dt=dt, dump=d) for _q, t, dt, d in rows[-10:]],
                 t_last_accepted=t_acc)
        d1, d0 = (dump_at(rows, t_acc) if t_acc is not None else None), (dump_at(rows, t_prev) if t_prev is not None else None)
        r["dump_last_accepted"], r["dump_before"] = d1, d0
        if d1 is not None:
            rd = lambda kind, d: np.asarray(read_pfb(os.path.join(wd, f"{sg['name']}.out.{kind}.{d:05d}.pfb")))[:, 0, :]
            P1, S1 = rd("press", d1), rd("satur", d1)
            r["state"] = state(P1, S1, lay, channels)
            if d0 is not None:
                P0 = rd("press", d0)
                up, down = side_changes(P0, P1)
                pu, pd = side_changes(P0[-1:], P1[-1:])
                r["between_last_two_accepted"] = dict(cells_saturating=up, cells_desaturating=down,
                                                      ponds_appearing=pu, ponds_vanishing=pd,
                                                      max_dp=round(float(np.abs(P1 - P0).max()), 6))
        out["rungs"].append(r)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("roots", nargs="+")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    res = {}
    for root in a.roots:
        res[os.path.basename(root.rstrip("/"))] = describe(root)
        d = res[os.path.basename(root.rstrip("/"))]
        for r in d["rungs"]:
            st = r.get("state", {})
            print(f"{d['tag']} rung {r['rung']} {r['phase']}: stop {r['reached']:.6f}, last accepted {r['t_last_accepted']}, "
                  f"failed {r['n_failed']}/{r['n_solves']} {r['failed_by_path']}, code4 nni {r['failed_code4_nni']}, "
                  f"LCF failed/acc {r['lin_conv_fails_failed']}/{r['lin_conv_fails_accepted']}; ponded {st.get('ponded_cells')}, "
                  f"sat {st.get('sat_cells')} (fill {st.get('sat_fill')}), within 1 cm {st.get('within_1cm')}, "
                  f"changes {r.get('between_last_two_accepted')}", flush=True)
    json.dump(res, open(a.out, "w"), indent=1, default=float)
