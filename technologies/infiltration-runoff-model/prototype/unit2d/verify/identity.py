#!/usr/bin/env python3
"""Bit-identity of two runs of one case (the reviewer's rule: a fix may not change a solution): every state at the reading
times and the last accepted state, every step (time, length, outcome, iterations, landing, norm, fallback use), every series
column the two have in common, and every reading and summary value the two have in common, compared exactly. One reading
is excluded by name and reported with both values: runon_applied, the meter that Codex's A2 corrected (it was always 0).
Usage: identity.py OUT_JSON NEW_DIR REF_DIR [NEW_DIR REF_DIR ...]; exits 1 on any difference."""
import csv
import glob
import json
import os
import sys

import numpy as np

STEP_COLS = ("t", "dt", "ok", "iters", "landing", "norm", "ptc_iters", "ptc_norm")
EXCLUDED = {"runon_applied": "the corrected meter (Codex A2): the code before the fixes left it at 0"}
SUMMARY_KEYS = ("outcome", "t_end", "accepted", "failed", "Sf_max", "psi_b_max", "t95", "worst_imbalance_L", "rain_L",
                "runon_L", "smallest_step_after_failure", "newton_total", "landing_steps", "fallback_uses", "fallback_accepted")


def compare(new, ref):
    res = {}
    for f in sorted(glob.glob(os.path.join(ref, "state_*.npz"))) + [os.path.join(ref, "last_accepted.npz")]:
        a, b = np.load(os.path.join(new, os.path.basename(f))), np.load(f)
        res[os.path.basename(f)] = bool(np.array_equal(a["u"], b["u"]) and float(a["t"]) == float(b["t"]))
    rn = list(csv.DictReader(open(os.path.join(new, "steps.csv"))))
    rr = list(csv.DictReader(open(os.path.join(ref, "steps.csv"))))
    res["steps.csv"] = len(rn) == len(rr) and all(x[c] == y[c] for x, y in zip(rn, rr) for c in STEP_COLS)
    sn, sr = np.load(os.path.join(new, "series.npz")), np.load(os.path.join(ref, "series.npz"))
    common = sorted(set(sn.files) & set(sr.files))
    res["series.npz"] = dict(columns=common, equal=all(np.array_equal(sn[k], sr[k]) for k in common))
    jn, jr = json.load(open(os.path.join(new, "summary.json"))), json.load(open(os.path.join(ref, "summary.json")))
    rd, excluded = {}, {}
    for ph, r in jr["readings"].items():
        for k, v in r.items():
            if k in EXCLUDED and k in jn["readings"][ph]:
                excluded[f"{ph}.{k}"] = dict(new=jn["readings"][ph][k], ref=v, why=EXCLUDED[k])
            elif k in jn["readings"][ph]:
                rd[f"{ph}.{k}"] = jn["readings"][ph][k] == v
    res["readings"] = dict(compared=len(rd), equal=all(rd.values()), differ=[k for k, v in rd.items() if not v],
                           excluded=excluded)
    sk = {k: jn.get(k) == jr.get(k) for k in SUMMARY_KEYS if k in jr}
    res["summary"] = dict(compared=sorted(sk), equal=all(sk.values()), differ=[k for k, v in sk.items() if not v])
    res["identical"] = all(v if isinstance(v, bool) else v["equal"] for k, v in res.items())
    return res


if __name__ == "__main__":
    out = sys.argv[1]
    if os.path.exists(out):
        raise SystemExit(f"{out} exists: a written JSON is not rewritten")
    pairs = sys.argv[2:]
    allres = {}
    for new, ref in zip(pairs[0::2], pairs[1::2]):
        r = compare(new, ref)
        allres[os.path.basename(new.rstrip("/"))] = dict(new=new, ref=ref, **r)
        print(os.path.basename(new.rstrip("/")), "identical" if r["identical"] else "DIFFERS",
              f"(series columns {len(r['series.npz']['columns'])}, readings {r['readings']['compared']})", flush=True)
    ok = all(v["identical"] for v in allres.values())
    allres["all identical"] = ok
    json.dump(allres, open(out, "w"), indent=1)
    print("all identical:", ok)
    sys.exit(0 if ok else 1)
