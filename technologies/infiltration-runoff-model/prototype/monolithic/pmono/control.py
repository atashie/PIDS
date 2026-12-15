"""Reading a featureless ParFlow control archive (`w4b_ladder.run_control` -> `ParFlowHost.save`) for D5.

At each archived chunk end (t = 0 first, all zero): cumulative rain = the rows' `net_top_in`; `lane` = the archive's
`lane_all` (parflow_host.lane_series, line 1287: the rows' `edge_out`, ParFlow's `overlandsum` on the y = W row);
`soil` = the rows' `dS` (storage_of: phi S V, line 478; ledger_row in _run_native); `store` = `soil` plus the rows'
`dS_ss` (specific_storage_change, the Ss V p S store) -- the complete storage change.
"""
import hashlib
import json

import numpy as np


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def load(path, expect_sha256):
    """The control's series; refuses a file whose sha256 differs from `expect_sha256` (None skips the check: tests only)."""
    if expect_sha256 is not None and sha256(path) != expect_sha256:
        raise RuntimeError(f"{path}: sha256 differs from the registered {expect_sha256}")
    z = np.load(path, allow_pickle=True)
    rows = json.loads(str(z["rows"]))
    t = np.concatenate([[0.0], [r["t0"] + r["dt"] for r in rows]])
    cum = {k: np.concatenate([[0.0], np.cumsum([r[k] for r in rows])]) for k in ("net_top_in", "dS", "dS_ss", "resid", "resid_ss")}
    la = np.asarray(z["lane_all"])
    if la.shape != (2, t.size) or not np.allclose(la[0], t, atol=1e-9):
        raise ValueError("lane_all times differ from the rows' chunk ends")
    return dict(t=t, rain=cum["net_top_in"], lane=la[1].astype(float), soil=cum["dS"], store=cum["dS"] + cum["dS_ss"],
                resid=cum["resid"], resid_ss=cum["resid_ss"], press=np.asarray(z["press"], float))
