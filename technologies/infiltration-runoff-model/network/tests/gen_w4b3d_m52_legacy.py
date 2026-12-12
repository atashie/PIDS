"""W4b-3d review finding 6: write M52's pinned legacy digests. Run from the tests directory of the pre-M52 tree (commit d003c03, M52's
tests before its code), with that tree's network package first on the path and this tree's legacy_digest.py importable:
    PYTHONPATH=..:.:<dir with legacy_digest.py> python gen_w4b3d_m52_legacy.py <out.json>"""
import json
import subprocess
import sys

from legacy_digest import m52_digests

D = m52_digests({})
D["_provenance"] = dict(commit=subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip(),
                        what="the coupler before M52 (no capture_relax); digests of every committed series, the evaluation records "
                             "(discarded included), the chunk-start checkpoints and the pad chain's events")
json.dump(D, open(sys.argv[1], "w"), indent=1, sort_keys=True)
print("ok", D["_provenance"]["commit"][:7], D["rc_refine"]["n_discarded_evaluations"])
