#!/usr/bin/env python3
"""Runs case.py in a child process with a wall cap (registration 5df0baf §2.2 item 11, §6): at the cap the child's whole
process tree is killed (parflow/cases/pf_proc.py, read and not changed) and cap.json records it; the runner stops with an
error if any process of the run is left. One thread for NumPy's libraries. Usage: capped.py CAP_S OUT_DIR case.py-args..."""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "parflow", "cases"))
import pf_proc  # noqa: E402

CAP_S = 1800.0


def main(cap_s, out, args):
    env_one = {v: "1" for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS")}
    os.environ.update(env_one)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    t0 = time.time()
    cmd = [sys.executable, os.path.join(HERE, "case.py"), out] + list(args)
    log_path = out.rstrip("/") + ".log"
    with open(log_path, "w") as lf:
        wall, timed_out, left = pf_proc.run_capped(cmd, cwd=HERE, timeout_s=cap_s, stdout=lf, watch=None)
    rec = dict(cap_s=cap_s, wall_s=wall, capped=timed_out, left=left, cmd=cmd, started=t0, ended=time.time())
    if os.path.isdir(out):
        json.dump(rec, open(os.path.join(out, "cap.json"), "w"), indent=1)
    if left:
        raise SystemExit(f"{out}: processes {left} still alive after the cap's kill")
    print(f"{os.path.basename(out)}: {'CAPPED' if timed_out else 'ended'} after {wall:.1f} s", flush=True)
    return rec


if __name__ == "__main__":
    main(float(sys.argv[1]), sys.argv[2], sys.argv[3:])
