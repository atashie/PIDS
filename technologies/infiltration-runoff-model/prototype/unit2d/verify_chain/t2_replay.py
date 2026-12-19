#!/usr/bin/env python3
"""T2 (chain registration 48e5bd2 §2.5): the nine units of the cascade record's B_loam_long, replayed in the ParFlow-like
mode on PF(1, 1), loam long. Unit k receives the archived outflow of archived unit k - 1: the source series stored in the
archive's manifest for unit k (the upstream unit's ParFlow steps, as unitcascade.unit_outflow_series read them), each step a
constant rate. Source step ends within 1e-12 d of a phase end are set to it, keeping every volume (compare.align_to_phase_ends;
ParFlow itself ran on these steps snapped to its 1e-9 d time unit). Verification only. Usage: t2_replay.py OUT [--kind verify]"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import case  # noqa: E402
import compare as vc  # noqa: E402
import series_runon as sr  # noqa: E402
import unitrun  # noqa: E402
from solver import Settings  # noqa: E402

CASCADE = vc.CASCADE


def main(out, kind="verify", cap_s=3300.0):
    os.makedirs(out, exist_ok=False)
    deadline = time.time() + cap_s
    ph = case.STORMS["long"]
    ends = [ph[0][2], ph[0][2] + ph[1][2]]
    log = []
    for k in range(1, 10):
        src = None
        if k > 1:
            m = json.load(open(os.path.join(CASCADE, f"B_loam_long_u{k}", "manifest.json")))
            edges, t = [], 0.0
            for s in m["source"]:
                t = t + s["dt"]
                edges.append(t)
            e, r, moved = vc.align_to_phase_ends(edges, [s["Q"] for s in m["source"]], ends)
            src = sr.Source(e, r)
            log.append(dict(unit=k, steps=len(e), ends_moved=moved))
        s = unitrun.run(os.path.join(out, f"u{k}"), "loam", "unit", ph, "PF1x1", "parflow", 5e-4, Settings(), source=src,
                        kind=kind, deadline=deadline, label=f"archive B_loam_long_u{k - 1}" if k > 1 else None)
        if s["outcome"] != "completed":
            break
    json.dump(dict(units=log, done=k), open(os.path.join(out, "replay.json"), "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1], *(sys.argv[3:4] if len(sys.argv) > 3 and sys.argv[2] == "--kind" else []))
