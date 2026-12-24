#!/usr/bin/env python3
"""Any run under a wall cap (chain registration 48e5bd2 §6 rule 3, §7), with the trial's kill (parflow/cases/pf_proc.py's
kill_tree and alive, read and not changed): at the cap the run's whole process tree is killed. OUT.cap.json, beside the run's
folder, records the cap, the process wall time (launch to exit), whether it was capped, the exit code and any process left;
a copy goes into the folder when it exists. One thread for NumPy's libraries.
Usage: capped_any.py CAP_S OUT -- command ..."""
import json
import os
import resource
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "parflow", "cases"))
import pf_proc  # noqa: E402


def main(cap_s, out, cmd):
    for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
        os.environ[v] = "1"
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    t0 = time.time()
    with open(out.rstrip("/") + ".log", "w") as lf:
        p = subprocess.Popen(cmd, cwd=HERE, stdout=lf, stderr=subprocess.STDOUT, start_new_session=True)
        try:
            p.wait(timeout=max(cap_s, 0.1))
            capped, left = False, []
        except subprocess.TimeoutExpired:
            pids = pf_proc.kill_tree(p.pid)
            p.wait()
            capped, left = True, pf_proc.alive(pids)
    rss = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss        # the largest waited child's resident set
    rss_bytes = rss if sys.platform == "darwin" else rss * 1024              # bytes on macOS, KiB on Linux
    rec = dict(cap_s=cap_s, wall_s=time.time() - t0, capped=capped, left=left, returncode=p.returncode, cmd=cmd,
               started=t0, ended=time.time(), maxrss_bytes=int(rss_bytes), maxrss_source="getrusage(RUSAGE_CHILDREN).ru_maxrss")
    with open(out.rstrip("/") + ".cap.json", "w") as f:
        json.dump(rec, f, indent=1)
    if os.path.isdir(out):
        with open(os.path.join(out, "cap.json"), "w") as f:
            json.dump(rec, f, indent=1)
    if left:
        raise SystemExit(f"{out}: processes {left} still alive after the cap's kill")
    print(f"{os.path.basename(out)}: {'CAPPED' if capped else 'ended'} after {rec['wall_s']:.1f} s (exit {p.returncode})", flush=True)
    return rec


if __name__ == "__main__":
    if len(sys.argv) < 5 or sys.argv[3] != "--":
        raise SystemExit(__doc__)
    main(float(sys.argv[1]), sys.argv[2], sys.argv[4:])
