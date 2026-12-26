#!/usr/bin/env python3
"""Read a written case.exo back (ncdump) and check the file itself: each block's cells, and each face set's faces on the
surface, the fill's walls and base of its own unit. The writer renumbers cells by block, which the in-memory tests
(test_mesh.py) do not see. Run inside the ATS container:  exo_readback.py CASEDIR"""
import json
import os
import re
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import spec as sp  # noqa: E402

NCDUMP = os.path.join(os.environ["AMANZI_TPLS_DIR"], "bin", "ncdump")


def dump(path):
    text = subprocess.run([NCDUMP, "-p", "17", path], capture_output=True, text=True, check=True).stdout
    data = text.split("\ndata:\n", 1)[1]
    return {m.group(1): m.group(2) for m in re.finditer(r"^ (\w+) =(.*?);$", data, re.M | re.S)}


def nums(v, name, kind=float):
    return np.array([kind(x) for x in v[name].replace("\n", " ").split(",")])


def main(case_dir):
    s = sp.Spec.from_dict(json.load(open(os.path.join(case_dir, "spec.json"))))
    v = dump(os.path.join(case_dir, "case.exo"))
    if "coord" in v:
        X, _y, Z = nums(v, "coord").reshape(3, -1)
    else:
        X, Z = nums(v, "coordx"), nums(v, "coordz")
    x, z = X * sp.C - Z * sp.S, X * sp.S + Z * sp.C
    per_face = nums(v, "fbepecnt1", int)
    faces = np.split(nums(v, "fbconn1", int) - 1, np.cumsum(per_face)[:-1])
    ids = nums(v, "eb_prop1", int)
    elems, block = [], []
    for b, bid in enumerate(ids, 1):
        count = nums(v, f"ebepecnt{b}", int)
        elems += np.split(nums(v, f"facconn{b}", int) - 1, np.cumsum(count)[:-1])
        block += [bid] * len(count)
    block = np.array(block)
    names = re.findall(r'"([^"]*)"', v["ss_names"])
    counts = sp.expected_counts(s)
    seen = {}
    for i, name in enumerate(names, 1):
        if not re.match(r"(surface|walls_\d+|base_\d+)$", name):
            continue
        e, side = nums(v, f"elem_ss{i}", int) - 1, nums(v, f"side_ss{i}", int) - 1
        picked = [elems[a][b] for a, b in zip(e, side)]
        assert len(set(picked)) == len(picked), f"{name}: a face twice"
        pts = [faces[f] for f in picked]
        if name == "surface":
            assert len(picked) == s.n_units * sp.unit_mesh(s).nx, f"{name}: {len(picked)} faces"
            assert all(np.all(np.abs(z[p] - sp.H) < 1e-9) for p in pts), name
        else:
            kind, k = name.split("_")
            k = int(k)
            assert len(picked) == counts[f"n_{kind}_{k}"], f"{name}: {len(picked)} faces"
            assert np.all(block[e] == 20000 + k), f"{name}: cells outside fill_{k}"
            for p in pts:
                if kind == "base":
                    assert np.all(np.abs(z[p] - sp.ms.Z_BASE) < 1e-9), name
                else:
                    assert np.ptp(x[p]) < 1e-9 and min(abs(x[p][0] - (k + sp.ms.X_WALL0)),
                                                       abs(x[p][0] - (k + sp.ms.X_WALL1))) < 1e-9, name
        seen[name] = len(picked)
    want = 1 + (2 * s.n_units if s.features else 0)
    assert len(seen) == want, f"{len(seen)} of {want} sets"
    u = sp.unit_mesh(s)
    nfill = len(u.fill_cols()) * len(u.fill_layers()) if s.features else 0
    for k in range(s.n_units):
        assert int((block == 10000 + k).sum()) == u.ncell - nfill, f"soil_{k}"
        assert int((block == 20000 + k).sum()) == nfill, f"fill_{k}"
    print(f"{case_dir}: {len(block)} cells, {len(seen)} face sets on their faces: ok")


if __name__ == "__main__":
    main(sys.argv[1])
