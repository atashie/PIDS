"""The extruded and rotated mesh (make_case.build_mesh): cells, materials, volumes, the fill's wall and base face sets."""
import numpy as np
import pytest

import case
import make_case as mk
import spec as sp
import strip9


def _unrotate(xyz):
    X, Z = xyz[:, 0], xyz[:, 2]
    return np.array([X * sp.C - Z * sp.S, xyz[:, 1], X * sp.S + Z * sp.C]).T


@pytest.fixture(scope="module", params=[dict(level=0, n_units=2), dict(level=1, n_units=9)])
def built(request):
    s = sp.Spec("loam", **request.param)
    m3 = mk.build_mesh(s)
    xyz = _unrotate(m3.coords)
    nodes = [np.unique(np.concatenate([m3.face_to_node_conn[f] for f in c])) for c in m3.elem_to_face_conn]
    lo = np.array([xyz[i].min(axis=0) for i in nodes])
    hi = np.array([xyz[i].max(axis=0) for i in nodes])
    return s, m3, xyz, lo, hi


def test_cells_volumes_and_materials(built):
    s, m3, _xyz, lo, hi = built
    sm = strip9.StripMesh(case.make_mesh(f"F{s.level}"), s.n_units)
    assert m3.num_cells() == sm.ncell
    vol = np.prod(hi - lo, axis=1)
    assert vol.sum() == pytest.approx(3.0 * s.n_units, rel=1e-12)
    mat = np.asarray(m3.material_ids)
    assert vol[mat >= 20000].sum() == pytest.approx(0.25 * 0.3125 * s.n_units, rel=1e-12)
    cx, cz = 0.5 * (lo[:, 0] + hi[:, 0]), 0.5 * (lo[:, 2] + hi[:, 2])
    i = np.searchsorted(sm.xe, cx) - 1
    j = np.searchsorted(sm.ze, cz) - 1
    np.testing.assert_array_equal(mat >= 20000, sm.fill_mask()[j, i])
    np.testing.assert_array_equal(mat % 10000, i // sm.nxu)


def test_fill_face_sets(built):
    s, m3, xyz, _lo, _hi = built
    sets = {ss.name: ss for ss in m3.side_sets}
    counts = sp.expected_counts(s)
    for k in range(s.n_units):
        for kind, ident in (("walls", 100 + k), ("base", 200 + k)):
            ss = sets[f"{kind}_{k}"]
            assert ss.setid == ident and len(ss.elem_list) == counts[f"n_{kind}_{k}"]
            faces = [m3.elem_to_face_conn[e][i] for e, i in zip(ss.elem_list, ss.side_list)]
            assert len(set(faces)) == len(faces)
            assert all(m3.material_ids[e] == 20000 + k for e in ss.elem_list)
            for f in faces:
                p = xyz[m3.face_to_node_conn[f]]
                if kind == "base":
                    np.testing.assert_allclose(p[:, 2], 2.6875, atol=1e-9)
                else:
                    assert min(abs(p[:, 0].mean() - (k + 0.375)), abs(p[:, 0].mean() - (k + 0.625))) < 1e-9
                    assert np.ptp(p[:, 0]) < 1e-9


def test_surface_set_is_the_top_and_the_rotation_is_the_in_house_frame(built):
    s, m3, xyz, _lo, _hi = built
    top = next(ss for ss in m3.side_sets if ss.name == "surface")
    for e, i in zip(top.elem_list, top.side_list):
        np.testing.assert_allclose(xyz[m3.face_to_node_conn[m3.elem_to_face_conn[e][i]]][:, 2], 3.0, atol=1e-9)
    X = m3.coords[:, 0]
    assert X.min() == pytest.approx(0.0, abs=1e-12)                        # x = 0, z = 0
    assert X.max() == pytest.approx(s.n_units * sp.C + 3.0 * sp.S, abs=1e-12)


def test_control_mesh_has_no_fill_sets():
    m3 = mk.build_mesh(sp.Spec("clay", level=0, n_units=2, features=False))
    assert sorted(ss.name for ss in m3.side_sets) == ["bottom", "external_sides", "surface"]
    assert max(m3.material_ids) == 10001
