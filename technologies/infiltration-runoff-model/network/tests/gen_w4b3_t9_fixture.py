"""W4b-3 T9 (prereg docs/plans/2026-11-23-W4b-3-transfer-rungs-prereg.md §12-5): the fixture generator. Run ONCE from a temporary checkout of the
revision before M49 (47be373^ = 02a0fdb); it imports that checkout's coupler and mock hosts, runs W4b-2d's one-piece M47 mock run (test_w4b2d_coupler
._run(r_c, handoff="same"), 8 chunks) and pickles every chunk-start checkpoint. Usage:

    git worktree add <tmp>/pre_m49 02a0fdb
    <repo>/.venv/bin/python <tmp>/pre_m49/technologies/infiltration-runoff-model/network/tests/gen_w4b3_t9_fixture.py \
        <tmp>/pre_m49/technologies/infiltration-runoff-model <out.pkl>

(the generator itself is copied into the checkout before the run; it imports nothing from the current tree)."""
import os
import pickle
import sys

root = os.path.abspath(sys.argv[1])
out = os.path.abspath(sys.argv[2])
for p_ in (os.path.join(root, "network"), os.path.join(root, "network", "tests")):
    sys.path.insert(0, p_)

import numpy as np                                                   # noqa: E402

import pids_network.sidecar.coupler as cp                            # noqa: E402
from test_w4b1d_stability import _calibrate_g                        # noqa: E402
from test_w4b_extensions import ROWS_SEG                             # noqa: E402
import test_w4b2d_coupler as t2d                                     # noqa: E402

if not os.path.abspath(cp.__file__).startswith(root):
    raise SystemExit(f"the coupler was imported from {cp.__file__}, not from {root}")
g, _net0, cfg0 = _calibrate_g()
r_c = np.zeros(cfg0.ny)
for k, rows in enumerate(ROWS_SEG["pad"]):
    for j in rows:
        r_c[j] = 2.0 / max(float(g[k]), 1e-9)
c, net, host, res, cks = t2d._run(r_c, handoff="same")
with open(out, "wb") as f:
    pickle.dump(dict(cks={int(k): ck for k, ck in sorted(cks.items())}, coupler=os.path.abspath(cp.__file__), n_chunks=len(cks)), f, protocol=4)
print(f"wrote {out}: {len(cks)} checkpoints from {cp.__file__}")
