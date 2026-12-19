"""STRIP-9 (chain registration 48e5bd2 §2.1, §2.2): the nine-fill mesh, its masks, unit and fill boundaries and the plane
faces, tested explicitly; the strip meters close (the domain, every fill with its specific-storage part, every unit as a
region with the surface and subsurface flows through both planes); a one-unit strip's meters equal the trial's meters."""
import numpy as np
import pytest

import case
import mesh as ms
import series_runon as sr
from meters import Meters
from model import Model
from solver import Settings

import strip9

PH = [("storm", 0.5, 0.02), ("rec", 0.0, 0.01)]


@pytest.mark.parametrize("unit", ["F0", "F1", "PF1x1"])
def test_geometry_and_masks(unit):
    um = case.make_mesh(unit)
    sm = strip9.StripMesh(um, 9)
    assert sm.nx == 9 * um.nx and sm.nz == um.nz and sm.ncell == 9 * um.ncell
    assert sm.xe[-1] == pytest.approx(9.0, abs=1e-12) and np.array_equal(sm.dz, um.dz)
    for k in range(1, 9):                                            # the planes x = 1, ..., 8 are mesh lines
        assert sm.xe[k * um.nx] == pytest.approx(float(k), abs=1e-12)
    m = sm.fill_mask()
    assert m.sum() == 9 * um.fill_mask().sum()
    for k in range(9):
        cols = sm.unit_cols(k)
        assert list(cols) == list(range(k * um.nx, (k + 1) * um.nx))
        fc = sm.fill_cols(k)
        assert list(fc) == list(um.fill_cols() + k * um.nx)
        assert sm.xe[fc[0]] == pytest.approx(k + 0.375, abs=1e-12) and sm.xe[fc[-1] + 1] == pytest.approx(k + 0.625, abs=1e-12)
        assert m[:, cols].sum() == um.fill_mask().sum()                # one fill per unit, inside it
        il, ir = sm.base_center_cols(k)
        assert sm.xe[ir] == pytest.approx(k + 0.5, abs=1e-12) and ir == il + 1
    mod = Model(sm, "loam", True, "inhouse" if unit != "PF1x1" else "parflow", 5e-4)
    one = Model(um, "loam", True, "inhouse" if unit != "PF1x1" else "parflow", 5e-4)
    assert mod.fill.sum() == 9 * one.fill.sum() and len(mod.fx_faces) == 9 * len(one.fx_faces)
    for k in range(1, 9):                                            # each plane: one x face per layer
        f = sm.plane_faces(mod, k)
        assert len(f) == sm.nz and all(mod.f_is_x[f])
        assert set(mod.fa[f] % sm.nx) == {k * um.nx - 1} and set(mod.fb[f] % sm.nx) == {k * um.nx}


def _strip_run(tmp_path, unit="F0", n=9, mode="inhouse", soil="loam"):
    d = str(tmp_path / f"strip_{unit}_{n}")
    strip9.run(d, soil, PH, unit, mode, 5e-4, Settings(), n_units=n, kind="test")
    return d


def test_the_strip_meters_close(tmp_path):
    d = _strip_run(tmp_path)
    s = strip9.load_summary(d)
    w = s["worst_imbalance_L"]
    assert w["domain"] < 1e-5 * s["rain_L"]                          # m^2 -> L/m; far inside H0's 0.1 %
    assert max(w["fill"]) < 1e-6 and max(w["unit"]) < 1e-5
    r = s["readings"]["rec"]
    assert len(r["C"]) == 9 and len(r["plane_surf"]) == 10 and len(r["plane_sub_pos"]) == 10
    assert r["plane_surf"][0] == 0.0 and r["plane_sub_pos"][0] == 0.0 and r["plane_sub_pos"][9] == 0.0   # closed edges
    assert r["plane_surf"][9] == pytest.approx(r["outlet"], abs=1e-12)
    for k in range(9):                                               # what a unit passes on is the next one's surface inflow
        assert r["passed_on"][k] == pytest.approx(r["plane_surf"][k + 1], abs=1e-12)
        assert r["F"][k] == pytest.approx(r["C"][k] + r["Xin"][k], abs=1e-12)


def test_a_one_unit_strip_is_the_trial_unit(tmp_path):
    """StripMesh(F0, 1) gives the unit's model; its meters equal meters.py's (C, I, X parts, Q, S_f, psi_b, t95)."""
    d = _strip_run(tmp_path, n=1)
    s = strip9.load_summary(d)
    mod = Model(ms.family("F", 0), "loam", True, "inhouse", 5e-4)
    u0 = case.initial_state(mod)
    met = Meters(mod, u0)
    met.start(u0)
    ends = np.cumsum([p[2] for p in PH])

    def acc(t0, dt, u_old, u, k, iters, landing, block, nrm, info, Qin):
        name, rain, _d = PH[k]
        mod.residual(u, u_old, dt, rain, Qin, jac=False)
        met.accept(t0, dt, u_old, u, rain, Qin, k, iters, landing)
        if abs(t0 + dt - ends[k]) < 1e-12:
            met.reading(name)
    sr.integrate_series(mod, u0, PH, None, Settings(), acc, lambda *a: None)
    ref = met.summary()
    for ph in ("storm", "rec"):
        a, b = s["readings"][ph], ref["readings"][ph]
        for k in ("C", "I", "Xout", "Xin", "Xnet", "Xwall_out", "Xbase_out", "Xwall_in", "Xbase_in"):
            assert a[k][0] == pytest.approx(b[k], abs=1e-9), (ph, k)
        assert a["outlet"] == pytest.approx(b["Q"], abs=1e-9)
    assert s["units"][0]["Sf_max"] == pytest.approx(ref["Sf_max"], abs=1e-9)
    assert s["units"][0]["psi_b_max"] == pytest.approx(ref["psi_b_max"], abs=1e-12)
    assert s["units"][0]["t95"] == ref["t95"]


def test_parflow_like_strip_closes(tmp_path):
    d = _strip_run(tmp_path, unit="PF1x1", n=3, mode="parflow")
    s = strip9.load_summary(d)
    assert s["outcome"] == "completed" and s["worst_imbalance_L"]["domain"] < 1e-4
