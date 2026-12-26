"""The ATS input (ats_xml.build): regions select what they name, boundary and start conditions, materials, settings,
observations."""
import difflib
import io

import numpy as np
import pytest

import ats_xml
import case
import spec as sp
import strip9


def find(node, *names):
    for n in names:
        hit = [c for c in node if c.get("name") == n]
        assert len(hit) == 1, f"{n}: {len(hit)} entries"
        node = hit[0]
    return node


def val(node, *names):
    v = find(node, *names).get("value")
    return v


def arr(v):
    return [float(x) for x in v.strip("{}").split(",")]


@pytest.fixture(scope="module", params=[dict(soil="loam", level=1, n_units=9), dict(soil="clay", level=0, n_units=2),
                                        dict(soil="clay", level=0, n_units=2, features=False)])
def built(request):
    s = sp.Spec(**request.param)
    return s, ats_xml.build(s).getroot()


def _box(regs, name):
    b = find(regs, name, "region: box")
    return arr(val(b, "low coordinate")), arr(val(b, "high coordinate"))


def _inside(pts, box):
    lo, hi = box
    return np.all((pts >= lo) & (pts <= hi), axis=1)


def test_material_regions_and_face_sets(built):
    s, root = built
    regs = find(root, "regions")
    for k in range(s.n_units):
        for name, label, entity in [(f"soil_{k}", 10000 + k, "cell")] + ([
                (f"fill_{k}", 20000 + k, "cell"), (f"walls_{k}", 100 + k, "face"), (f"base_{k}", 200 + k, "face")]
                if s.features else []):
            r = find(regs, name, "region: labeled set")
            assert val(r, "label") == str(label) and val(r, "entity") == entity and val(r, "file") == "case.exo"
    assert val(regs, "surface", "region: labeled set", "label") == "2"


def test_surface_boxes_select_the_named_columns_and_planes(built):
    s, root = built
    regs = find(root, "regions")
    sm = strip9.StripMesh(case.make_mesh(f"F{s.level}"), s.n_units)
    cx, _z = sp.rotate(sm.xc, np.full(sm.nx, 3.0))
    ex, _z = sp.rotate(sm.xe, np.full(sm.nx + 1, 3.0))
    cells = np.array([cx, np.full(sm.nx, 0.5)]).T
    faces = np.array([ex, np.full(sm.nx + 1, 0.5)]).T
    for k in range(s.n_units):
        np.testing.assert_array_equal(np.where(_inside(cells, _box(regs, f"surf_unit_{k}")))[0], sm.unit_cols(k))
        np.testing.assert_array_equal(np.where(_inside(cells, _box(regs, f"surf_fill_{k}")))[0], sm.fill_cols(k))
    for k in range(1, s.n_units):
        np.testing.assert_array_equal(np.where(_inside(faces, _box(regs, f"surf_plane_{k}")))[0], [k * sm.nxu])
    np.testing.assert_array_equal(np.where(_inside(faces, _box(regs, "surface outlet")))[0], [sm.nx])
    np.testing.assert_array_equal(np.where(_inside(cells, _box(regs, "surf_last")))[0], [sm.nx - 1])


def test_psi_boxes_each_select_the_in_house_cell(built):
    s, root = built
    if not s.features:
        return
    regs = find(root, "regions")
    sm = strip9.StripMesh(case.make_mesh(f"F{s.level}"), s.n_units)
    x, z = np.meshgrid(sm.xc, sm.zc)
    X, Z = sp.rotate(x.ravel(), z.ravel())
    pts = np.array([X, np.full(X.size, 0.5), Z]).T
    j0 = sm.fill_layers()[0]
    for k in range(s.n_units):
        for name, i in zip((f"psi_a_{k}", f"psi_b_{k}"), sm.base_center_cols(k)):
            np.testing.assert_array_equal(np.where(_inside(pts, _box(regs, name)))[0], [sm.idx(i, j0)])


def test_boundary_conditions_and_rain(built):
    s, root = built
    sbc = find(root, "PKs", "surface flow", "boundary conditions")
    assert [c.get("name") for c in sbc] == ["zero gradient"]
    assert val(sbc, "zero gradient", "outlet", "regions") == "{surface outlet}"
    assert list(find(root, "PKs", "subsurface flow", "boundary conditions")) == []
    tab = find(root, "state", "evaluators", "surface-water_source", "function", "domain", "function", "function-tabular")
    xs, ys = sp.rain_table(s)
    assert arr(val(tab, "x values")) == xs and arr(val(tab, "y values")) == ys


def test_start_is_the_level_table(built):
    s, root = built
    f = find(root, "PKs", "subsurface flow", "initial conditions", "function", "initial pressure cells", "function",
             "function-linear")
    x0, y0, grad = arr(val(f, "x0")), float(val(f, "y0")), arr(val(f, "gradient"))
    assert x0 == [0.0, 0.0, 0.0, 0.0] and grad[:3] == [0.0, 0.0, 0.0]
    Z = np.array([0.0, 1.0, 2.5])
    np.testing.assert_allclose(y0 + grad[3] * Z, sp.pressure(s, Z), rtol=1e-15)


def test_materials(built):
    s, root = built
    ev = find(root, "state", "evaluators")
    wrm = find(root, "state", "model parameters", "WRM parameters")
    names = [f"soil_{k}" for k in range(s.n_units)] + ([f"fill_{k}" for k in range(s.n_units)] if s.features else [])
    assert sorted(c.get("name") for c in wrm) == sorted(names)
    rhog = sp.RHO * sp.G
    for name in names:
        m = sp.FILL if name.startswith("fill") else sp.SOILS[s.soil]
        assert float(val(ev, "base_porosity", "function", name, "function", "function-constant", "value")) == m["theta_s"]
        k = float(val(ev, "permeability", "function", name, "function", "function-constant", "value"))
        assert k == pytest.approx(m["Ks"] / 86400.0 * sp.MU / rhog, rel=1e-14)
        w = find(wrm, name)
        assert float(val(w, "van Genuchten alpha [Pa^-1]")) == pytest.approx(m["alpha"] / rhog, rel=1e-15)
        assert float(val(w, "van Genuchten n [-]")) == m["n"]
        assert float(val(w, "residual saturation [-]")) == pytest.approx(m["theta_r"] / m["theta_s"], rel=1e-15)
    p = find(ev, "porosity", "compressible porosity model parameters", "rest domain")
    assert float(val(p, "pore compressibility [Pa^-1]")) == pytest.approx(sp.SS / rhog, rel=1e-15)
    assert float(val(p, "pore compressibility inflection point [Pa]")) == 0.0
    man = find(ev, "surface-manning_coefficient", "function", "surface", "function", "function-constant")
    assert float(val(man, "value")) == 0.05


def test_settings(built):
    s, root = built
    cd = find(root, "cycle driver")
    assert float(val(cd, "end time")) == 77760.0 and list(find(cd, "timestep manager")) == []
    mpc = find(root, "PKs", "Top level MPC")
    nk = find(mpc, "time integrator", "nka_bt_ats parameters")
    assert float(val(nk, "nonlinear tolerance")) == s.nltol
    ts = find(mpc, "time integrator", "timestep controller smarter parameters")
    assert float(val(ts, "max timestep")) == s.max_dt and float(val(ts, "initial timestep [s]")) == 1.0
    assert val(root, "PKs", "subsurface flow", "relative permeability method") == s.kr
    assert val(root, "mesh", "domain", "build columns") == "false"
    assert val(mpc, "inverse", "preconditioning method") == "block ilu"
    assert val(ts, "min iterations") == "7" and val(ts, "max iterations") == "18"
    assert "partitioner" not in [c.get("name") for c in find(root, "mesh", "domain")]
    vis = find(root, "visualization")
    for dom in ("domain", "surface"):
        assert arr(val(vis, dom, "times")) == [0.0, 51840.0, 77760.0]
    assert "../data" not in str([c.get("value") for c in root.iter("Parameter")])


def _lines(s):
    b = io.BytesIO()
    ats_xml.build(s).write(b)
    return b.getvalue().decode().replace("><", ">\n<").splitlines()


@pytest.mark.parametrize("kw,names,removed", [(dict(precon="amesos: klu"), "preconditioning method", 1),
                                              (dict(min_its=13), "min iterations", 1),
                                              (dict(partitioner="metis"), "partitioner", 0)])
def test_a_solver_setting_changes_its_own_line_only(kw, names, removed):
    base = dict(soil="loam", level=0, n_units=1)
    d = list(difflib.ndiff(_lines(sp.Spec(**base)), _lines(sp.Spec(**base, **kw))))
    gone, new = [x for x in d if x.startswith("- ")], [x for x in d if x.startswith("+ ")]
    assert len(gone) == removed and len(new) == 1 and f'name="{names}"' in new[0]
    assert f'value="{list(kw.values())[0]}"' in new[0]


def test_the_partitioner_is_on_the_mesh_list_ats_reads():
    root = ats_xml.build(sp.Spec("loam", level=0, n_units=1, partitioner="metis")).getroot()
    assert val(root, "mesh", "domain", "partitioner") == "metis"


def test_observations_are_the_spec_s(built):
    s, root = built
    obs = find(root, "observations", "readings")
    assert val(obs, "observation output filename") == "obs.dat" and val(obs, "delimiter") == " "
    assert val(obs, "cycles start period stop") == "{0, 1, -1}"
    q = find(obs, "observed quantities")
    want = sp.observables(s)
    assert [c.get("name") for c in q] == [o["name"] for o in want]
    regions = {c.get("name") for c in find(root, "regions")}
    for o in want:
        e = find(q, o["name"])
        assert val(e, "variable") == o["variable"] and val(e, "region") == o["region"] and o["region"] in regions
        assert val(e, "reduction") == o["reduction"]
    if s.features:
        w = find(q, "wall_in_0")
        assert val(w, "direction normalized flux relative to region") == "fill_0"
        assert val(w, "modifier", "function-exprtk", "formula") == "max(-t,0.0)"


def test_the_kr_smoothing_changes_the_width_of_every_material_and_nothing_else():
    base = dict(soil="clay", level=0, n_units=2)
    root = ats_xml.build(sp.Spec(**base, kr_smooth=2e-5)).getroot()
    wrm = find(root, "state", "model parameters", "WRM parameters")
    assert [float(val(w, "smoothing interval width [saturation]")) for w in wrm] == [2e-5] * 4
    d = list(difflib.ndiff(_lines(sp.Spec(**base)), _lines(sp.Spec(**base, kr_smooth=2e-5))))
    gone, new = [x for x in d if x.startswith("- ")], [x for x in d if x.startswith("+ ")]
    assert len(gone) == 4 and len(new) == 4
    assert all('name="smoothing interval width [saturation]"' in x for x in gone + new)
