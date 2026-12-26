"""spec.py against the in-house code: parameters, strip mesh, rain volume, start state, counts."""
import numpy as np
import pytest

import case
import curves as cv
import spec as sp
import strip9
from model import Model


def test_parameters_are_the_in_house_ones():
    assert sp.SOILS == dict(loam=cv.LOAM, clay=cv.CLAY) and sp.FILL == cv.FILL
    assert sp.SS == cv.SS and sp.N_MAN == pytest.approx(cv.N_MANNING * 86400.0, rel=1e-15)
    assert sp.S == 0.1 and sp.Z_TABLE == case.Z_WT
    assert sp.STORM == case.STORMS["long"]


@pytest.mark.parametrize("level,n", [(0, 1), (1, 9)])
def test_strip_mesh_is_strip9_s(level, n):
    s = sp.Spec("loam", level=level, n_units=n)
    sm = strip9.StripMesh(case.make_mesh(f"F{level}"), n)
    np.testing.assert_allclose(sp.xe_strip(s), sm.xe, rtol=0, atol=1e-13)
    np.testing.assert_allclose(sp.dz_top_down(s), sm.dz[::-1], rtol=0, atol=0)
    fill = sp.material_table(s) // 10000 == 2                    # (layers from the top, columns)
    np.testing.assert_array_equal(fill[::-1], sm.fill_mask())


def test_control_has_soil_blocks_only():
    m = sp.material_table(sp.Spec("clay", level=0, n_units=3, features=False))
    assert sorted(set(m.ravel())) == [10000, 10001, 10002]


@pytest.mark.parametrize("n", [1, 2, 9])
def test_rain_volume_on_the_projected_surface_is_the_in_house_one(n):
    s = sp.Spec("loam", n_units=n)
    xs, ys = sp.rain_table(s)
    area = n * sp.C * 1.0                                        # ATS flattens the surface: projected area
    assert ys[0] * area * 51840.0 == pytest.approx(0.3 * n, rel=1e-14)
    assert sp.rain_total_m3(s) == pytest.approx(0.3 * n, rel=1e-15)
    assert xs == [0.0, 51840.000001] and ys[1] == 0.0


@pytest.mark.parametrize("n", [1, 9])
def test_start_pressure_is_case_initial_state(n):
    s = sp.Spec("loam", level=0, n_units=n)
    sm = strip9.StripMesh(case.make_mesh("F0"), n)
    model = Model(sm, "loam", True, slope=0.1, sheet_slope=0.1)
    u0 = case.initial_state(model, 9.0 - n, 0.35)
    rhog = sp.RHO * sp.G
    _x, Z = sp.rotate(model.x, model.z)
    np.testing.assert_allclose((sp.pressure(s, Z) - sp.PATM) / rhog, u0[:model.nc], rtol=0, atol=1e-10)
    _x, Ztop = sp.rotate(sm.xc, np.full(sm.nx, 3.0))
    np.testing.assert_allclose((sp.pressure(s, Ztop) - sp.PATM) / rhog, u0[model.nc:], rtol=0, atol=1e-10)


def test_expected_counts_on_f1():
    s = sp.Spec("clay", level=1, n_units=9)
    c = sp.expected_counts(s)
    u = case.make_mesh("F1")
    nfc, nfl = len(u.fill_cols()), len(u.fill_layers())
    assert c["n_walls_0"] == 2 * nfl and c["n_base_8"] == nfc and c["n_fill_3"] == nfc * nfl
    assert c["n_soil_3"] == u.ncell - nfc * nfl and c["n_surf_unit_0"] == u.nx and c["n_surf_fill_0"] == nfc
    assert c["n_outlet"] == 1 and c["n_plane_8"] == 1 and "n_plane_9" not in c


@pytest.mark.parametrize("bad", [dict(soil="sand"), dict(soil="loam", n_units=10), dict(soil="loam", level=3),
                                 dict(soil="loam", kr="geometric")])
def test_spec_refuses_values_outside_the_case(bad):
    with pytest.raises(ValueError):
        sp.Spec(**bad)


def test_spec_round_trips_through_a_dict():
    s = sp.Spec("clay", level=0, n_units=2, features=False, nltol=1e-7, kr="arithmetic mean")
    assert sp.Spec.from_dict(s.to_dict()) == s


def test_solver_settings_default_to_the_present_ones():
    s = sp.Spec("loam")
    assert (s.precon, s.min_its, s.partitioner) == ("block ilu", 7, "")
    old = {k: v for k, v in s.to_dict().items() if k not in ("precon", "min_its", "partitioner")}
    assert sp.Spec.from_dict(old) == s                              # a spec.json written before these fields


@pytest.mark.parametrize("kw", [dict(precon="boomer amg"), dict(min_its=0), dict(min_its=18),
                                dict(partitioner="zoltan_rcb")])
def test_a_solver_setting_outside_the_list_is_refused(kw):
    with pytest.raises(ValueError):
        sp.Spec("loam", **kw)


def test_the_kr_smoothing_is_off_by_default_and_old_specs_read():
    s = sp.Spec("clay")
    assert s.kr_smooth == 0.0
    old = {k: v for k, v in s.to_dict().items() if k != "kr_smooth"}
    assert sp.Spec.from_dict(old) == s


@pytest.mark.parametrize("w", [-1e-6, 2e-3, float("nan")])
def test_a_kr_smoothing_width_outside_the_range_is_refused(w):
    with pytest.raises(ValueError):
        sp.Spec("clay", kr_smooth=w)
