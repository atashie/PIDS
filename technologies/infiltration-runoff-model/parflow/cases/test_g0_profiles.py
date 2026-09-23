"""Tests for g0_profiles.py -- the G0 vertical packages (plan rev. 3 §5)."""
import numpy as np
import pytest

import g0_profiles as gp


@pytest.mark.parametrize("name", list(gp.G0_RUNGS))
def test_rung_sums_to_H_and_has_NZ_layers(name):
    p = gp.G0_RUNGS[name]
    th = gp.dz_profile(**p)
    assert len(th) == p["NZ"]
    assert sum(th) == pytest.approx(p["H"], abs=1e-12)
    assert th[0] == pytest.approx(p["t_top"])


@pytest.mark.parametrize("name", list(gp.G0_RUNGS))
def test_rung_is_monotone_nondecreasing_downward(name):
    th = gp.dz_profile(**gp.G0_RUNGS[name])
    assert all(b >= a - 1e-12 for a, b in zip(th, th[1:]))


def test_three_A_rungs_have_monotone_decreasing_top_cells():
    tops = [gp.dz_profile(**gp.G0_RUNGS[k])[0] for k in ("A1", "A2", "A3")]
    assert tops[0] > tops[1] > tops[2]


def test_dz_scale_mirrors_deck_convention():
    th = gp.dz_profile(**gp.G0_RUNGS["A3"])
    dzs = gp.dz_scale_from_profile(th, 3.0, 24)
    assert sum(dzs) == pytest.approx(24.0)
    assert dzs[-1] == pytest.approx(th[0] / (3.0 / 24))     # Cell NZ-1 = TOP = t_top
    assert dzs[0] == pytest.approx(th[-1] / (3.0 / 24))     # Cell 0 = BOTTOM


def test_profile_string_round_trips():
    th = gp.dz_profile(**gp.G0_RUNGS["A2"])
    back = [float(v) for v in gp.profile_string(th).split(",")]
    assert np.allclose(back, th, rtol=1e-5)
