#!/usr/bin/env python3
"""The sloped strip's ATS case: case.exo (the in-house unit mesh tiled n times, one cell of 1 m across, rotated; one
element block per unit's soil and per fill; face sets on each fill's walls and base), case.xml (ats_xml.py), spec.json and
mesh.json (counts, volumes, hashes). Run inside the ATS container; refuses to write over a case.

  make_case.py OUTDIR SPEC_JSON
"""
import hashlib
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if "AMANZI_TPLS_DIR" in os.environ:
    sys.path.append(os.path.join(os.environ["AMANZI_TPLS_DIR"], "SEACAS", "lib"))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "vendor"))
import ats_xml  # noqa: E402
import meshing_ats  # noqa: E402
import spec as sp  # noqa: E402

SOURCES = ("spec.py", "ats_xml.py", "make_case.py", os.path.join("vendor", "meshing_ats.py"),
           os.path.join("vendor", "ref_hillslope_inf.xml"), os.path.join("..", "unit2d", "mesh.py"),
           os.path.join("..", "unit2d", "curves.py"))


def build_mesh(s):
    """The extruded, rotated mesh with the fill's face sets (ids 100 + k walls, 200 + k base)."""
    xe = sp.xe_strip(s)
    nx = len(xe) - 1
    coords = np.array([[x, y, sp.H] for y in (0.0, 1.0) for x in xe])
    conn = [[i, i + 1, i + nx + 2, i + nx + 1] for i in range(nx)]
    m2 = meshing_ats.Mesh2D(coords, conn)
    dz = [float(v) for v in sp.dz_top_down(s)]
    mat = sp.material_table(s)
    m3 = meshing_ats.Mesh3D.extruded_Mesh2D(m2, ["constant"] * len(dz), dz, [1] * len(dz), mat)
    if s.features:
        for k in range(s.n_units):
            walls, base = ([], []), ([], [])
            for e in np.where(np.asarray(m3.material_ids) == 20000 + k)[0]:
                for i, f in enumerate(m3.elem_to_face_conn[e]):
                    p = m3.coords[m3.face_to_node_conn[f]]
                    if any(np.all(np.abs(p[:, 0] - (k + x)) < 1e-9) for x in (sp.ms.X_WALL0, sp.ms.X_WALL1)):
                        walls[0].append(int(e)), walls[1].append(i)
                    elif np.all(np.abs(p[:, 2] - sp.ms.Z_BASE) < 1e-9):
                        base[0].append(int(e)), base[1].append(i)
            m3.side_sets.append(meshing_ats.SideSet(f"walls_{k}", 100 + k, *walls))
            m3.side_sets.append(meshing_ats.SideSet(f"base_{k}", 200 + k, *base))
    X, Z = sp.rotate(m3.coords[:, 0], m3.coords[:, 2])
    m3.coords = np.array([X, m3.coords[:, 1], Z]).T
    return m3


def volumes(s, m3):
    """Each block's volume from the unrotated cell sizes (the rotation is rigid)."""
    u = sp.unit_mesh(s)
    cell = np.outer(sp.dz_top_down(s), np.tile(u.dx, s.n_units)).T.ravel()      # column by column, top to bottom
    mat = np.asarray(m3.material_ids)
    return {str(int(i)): float(cell[mat == i].sum()) for i in np.unique(mat)}


def _sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def main(out, spec_json):
    s = sp.Spec.from_dict(json.load(open(spec_json)))
    exo = os.path.join(out, "case.exo")
    if os.path.exists(exo) or os.path.exists(os.path.join(out, "case.xml")):
        raise SystemExit(f"{out}: a case is there already")
    os.makedirs(out, exist_ok=True)
    m3 = build_mesh(s)
    vol = volumes(s, m3)
    total, fill = sum(vol.values()), sum(v for k, v in vol.items() if int(k) >= 20000)
    want_fill = 0.25 * 0.3125 * s.n_units if s.features else 0.0
    if abs(total - 3.0 * s.n_units) > 1e-9 or abs(fill - want_fill) > 1e-9:
        raise SystemExit(f"volumes {total} m^3 (fill {fill}), not {3.0 * s.n_units} ({want_fill})")
    m3.write_exodus(exo)
    ats_xml.build(s).write(os.path.join(out, "case.xml"))
    with open(os.path.join(out, "spec.json"), "x") as f:
        json.dump(s.to_dict(), f, indent=1)
    info = dict(cells=m3.num_cells(), nodes=m3.num_nodes(), faces=m3.num_faces(), block_volumes_m3=vol,
                side_sets={ss.name: len(ss.elem_list) for ss in m3.side_sets},
                outputs={n: _sha(os.path.join(out, n)) for n in ("case.exo", "case.xml", "spec.json")},
                sources={n: _sha(os.path.join(HERE, n)) for n in SOURCES})
    with open(os.path.join(out, "mesh.json"), "x") as f:
        json.dump(info, f, indent=1)
    print(f"{out}: {info['cells']} cells")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    main(sys.argv[1], sys.argv[2])
