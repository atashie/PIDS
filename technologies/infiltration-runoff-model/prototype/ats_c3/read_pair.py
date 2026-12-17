#!/usr/bin/env python3
"""Read an ATS pair (registration §6.6): outflow, books, observable. Usage: read_pair.py <tag> [dir]"""
import json, os, re, sys
import numpy as np
MOL = 55347.3783
RAIN_M3 = 0.5 * 0.6 * 3.0 * 4.8
REF = dict(base=dict(S0=5.413193811801714, out=3.5462875921299917), feat=dict(S0=5.259928824893908, out=3.4043540675944834), arrest=0.14193352453550823)
tag = sys.argv[1]; root = sys.argv[2] if len(sys.argv) > 2 else os.path.dirname(os.path.abspath(__file__))
def col(p):
    a = np.array([[float(v) for v in l.split()] for l in open(p) if l.strip() and not l.startswith("#") and len(l.split()) == 2])
    return a[:, 0], a[:, 1]
res = {}
for k in ("base", "feat"):
    d = os.path.join(root, f"{tag}_{k}")
    t, q = col(os.path.join(d, "obs_outlet.dat")); _, wc = col(os.path.join(d, "obs_wc.dat")); _, sw = col(os.path.join(d, "obs_swc.dat"))
    out = np.concatenate([[0.0], np.cumsum(q[1:] * np.diff(t))]) / MOL     # backward Euler: the step's flux times the step
    rain = 0.5 / 86400 * 14.4 * np.minimum(t, 0.6 * 86400)
    S = (wc + sw) / MOL
    books = rain - (S - S[0]) - out
    log = open(os.path.join(d, "run.log")).read()
    fails = len(re.findall(r"Solve failed|not admissible, FAIL", log))
    done = open(os.path.join(d, "done.txt")).read().strip() if os.path.exists(os.path.join(d, "done.txt")) else "running"
    res[k] = dict(t_end_d=t[-1] / 86400, steps=len(t) - 1, failed_solves=fails, done=done, S0=wc[0] / MOL, S0_rel=wc[0] / MOL / REF[k]["S0"] - 1,
                  out_end=out[-1], out_ref=REF[k]["out"], dS=S[-1] - S[0], pond_end=sw[-1] / MOL, books_end=books[-1], books_max=float(np.abs(books).max()),
                  books_rel=books[-1] / RAIN_M3, dt_min=float(np.diff(t).min()), dt_med=float(np.median(np.diff(t))), dt_max=float(np.diff(t).max()))
    res[k]["_t"], res[k]["_out"] = t, out
if abs(res["base"]["t_end_d"] - 0.9) < 1e-6 and abs(res["feat"]["t_end_d"] - 0.9) < 1e-6:
    res["arrest_L"] = 1000 * (res["base"]["out_end"] - res["feat"]["out_end"]); res["arrest_ref_L"] = 1000 * REF["arrest"]
    res["arrest_from_storage_L"] = 1000 * (res["feat"]["dS"] - res["base"]["dS"])
    for th in (0.1, 0.2, 0.6):
        res[f"arrest_{th}_L"] = 1000 * (np.interp(th * 86400, res["base"]["_t"], res["base"]["_out"]) - np.interp(th * 86400, res["feat"]["_t"], res["feat"]["_out"]))
for k in ("base", "feat"):
    del res[k]["_t"], res[k]["_out"]
print(json.dumps(res, indent=1))
