#!/usr/bin/env python3
"""V6 (registration 5df0baf §2.4): steady saturated flow through fill and loam, in series (fill for x < 0.5, loam beyond)
and side by side (fill above z = 1.5 m, loam below), on F1's graded mesh, with heads held at x = 0 (1.0 m) and x = 1
(0.0 m). The model's own face conductances (Model.fT: the series of the two half cells, harmonic at material interfaces)
with kr = 1; the two held edges use the same half-cell rule. The flow through the unit against the analytic value; passes
within 1e-6 relative. Writes v6.json."""
import json
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import numpy as np  # noqa: E402
import scipy.sparse as sp  # noqa: E402
import scipy.sparse.linalg as spla  # noqa: E402

import curves as cv  # noqa: E402
import mesh as ms  # noqa: E402
from model import Model  # noqa: E402

HL, HR = 1.0, 0.0


def flow(arrangement):
    m = ms.family("F", 1)
    X, Z = np.meshgrid(m.xc, m.zc)
    mat = ((X < 0.5) if arrangement == "series" else (Z > 1.5)).astype(int).ravel()
    mod = Model(m, "loam", True, "inhouse", 5e-4, materials=mat)
    K = np.where(mat == 1, cv.FILL["Ks"], cv.LOAM["Ks"])
    n = m.ncell
    # head form: the faces carry T (H_a - H_b) with H = p + z (kr = 1, saturated)
    A = sp.coo_matrix((np.concatenate([mod.fT, mod.fT, -mod.fT, -mod.fT]),
                       (np.concatenate([mod.fa, mod.fb, mod.fa, mod.fb]), np.concatenate([mod.fa, mod.fb, mod.fb, mod.fa]))),
                      shape=(n, n)).tocsr()
    b = np.zeros(n)
    J = np.arange(m.nz)
    left, right = J * m.nx, J * m.nx + m.nx - 1
    Tl = m.dz * K[left] / (0.5 * m.dx[0])
    Tr = m.dz * K[right] / (0.5 * m.dx[-1])
    A = A + sp.coo_matrix((np.concatenate([Tl, Tr]), (np.concatenate([left, right]), np.concatenate([left, right]))), shape=(n, n))
    b[left] += Tl * HL
    b[right] += Tr * HR
    H = spla.spsolve(A.tocsc(), b)
    q_in = float((Tl * (HL - H[left])).sum())
    q_out = float((Tr * (H[right] - HR)).sum())
    Kf, Ks = cv.FILL["Ks"], cv.LOAM["Ks"]
    if arrangement == "series":
        exact = (HL - HR) / (0.5 / Kf + 0.5 / Ks) * 3.0          # per unit height, times the 3 m of height
    else:
        exact = (HL - HR) / 1.0 * (Kf * 1.5 + Ks * 1.5)
    return dict(q_in=q_in, q_out=q_out, exact=exact, rel=abs(q_in / exact - 1.0), rel_out=abs(q_out / exact - 1.0))


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/parflow-runs/unit2d/verify/v6.json")
    if os.path.exists(out):
        raise SystemExit(f"{out} exists: a written JSON is not rewritten")
    res = {a: flow(a) for a in ("series", "side by side")}
    ok = all(v["rel"] <= 1e-6 and v["rel_out"] <= 1e-6 for v in res.values())
    for k, v in res.items():
        print(k, f"flow {v['q_in']:.10g} against {v['exact']:.10g}: relative {v['rel']:.1e} (out {v['rel_out']:.1e})")
    res["passes"] = ok
    print("V6 passes:", ok)
    json.dump(res, open(out, "w"), indent=1)
    sys.exit(0 if ok else 1)
