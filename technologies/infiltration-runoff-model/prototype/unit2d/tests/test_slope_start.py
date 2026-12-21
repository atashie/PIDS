"""The start state under slope (registration 68de303 §2.2, §4 J1 (h)), written before the code: constant Phi, a level
water table at rest, 0.35 m above the base (in z) at the strip's x = 4.5 m; chain unit k from the strip's metre k; and the
level start unchanged bit for bit."""
import numpy as np
import pytest

import case
import mesh as ms
from model import Model
from strip9 import StripMesh


def _strip(S, unit="F0", n=9):
    return Model(StripMesh(ms.family(unit[0], int(unit[1:])), n), "loam", True, "inhouse", 5e-4, slope=S, sheet_slope=S or 0.02)


def _unit(S, unit="F0"):
    return Model(ms.family(unit[0], int(unit[1:])), "loam", True, "inhouse", 5e-4, slope=S, sheet_slope=S or 0.02)


def test_the_level_start_is_unchanged_bit_for_bit():
    for mod in (_unit(0.0), _strip(0.0)):
        for x0 in (0.0, 5.0):
            u = case.initial_state(mod, x0)
            assert u[:mod.nc].tobytes() == (case.Z_WT - mod.z).tobytes()
            assert u[mod.nc:].tobytes() == np.full(mod.ns, case.Z_WT - 3.0).tobytes()
    mod = _unit(0.0)
    u = case.initial_state(mod)                                         # the old call, without an offset
    assert u[:mod.nc].tobytes() == (case.Z_WT - mod.z).tobytes()


@pytest.mark.parametrize("S", [0.02, 0.10])
def test_constant_phi_is_at_rest(S):
    """Phi = p + elev is the same in every cell and surface store (to rounding), so no face carries a flow."""
    for mod, x0 in ((_strip(S), 0.0), (_unit(S), 0.0), (_unit(S), 8.0)):
        u = case.initial_state(mod, x0)
        phi = np.concatenate([u[:mod.nc] + mod.elev, u[mod.nc:] + mod.elev_s])
        assert phi.max() - phi.min() <= 1e-14 * 10
        mod.residual(u, u, 1e-3, 0.0, 0.0, jac=False)
        fl = mod.last_fluxes()
        assert np.abs(fl["F"]).max() <= 1e-13 and np.abs(fl["e"]).max() <= 1e-12 and fl["q"].max() == 0.0


@pytest.mark.parametrize("S,lo,hi", [(0.02, 0.259982, 0.440018), (0.10, -0.102267, 0.802267)])
def test_the_table_height_along_the_strip(S, lo, hi):
    """§2.2: the table (p = 0) is 0.35 m above the base, in z, at x = 4.5 m, and runs from lo to hi over the strip's ends
    (the registration's values, confirmed by Codex)."""
    mod = _strip(S)
    u = case.initial_state(mod)
    c = np.sqrt(1.0 - S * S)
    zt = (mod.z + u[:mod.nc] / c).reshape(mod.m.nz, mod.m.nx)        # hydrostatic in z: p = c (z_table - z)
    assert np.allclose(zt, zt[0], rtol=0, atol=1e-12)                    # one table height per column
    xe = np.concatenate([[0.0], np.cumsum(mod.m.dx)])
    table = lambda x: 0.35 + (x - 4.5) * S / c                           # noqa: E731
    assert np.allclose(zt[0], table(mod.m.xc), rtol=0, atol=1e-12)
    assert table(0.0) == pytest.approx(lo, abs=5e-7) and table(xe[-1]) == pytest.approx(hi, abs=5e-7)


@pytest.mark.parametrize("S", [0.02, 0.10])
@pytest.mark.parametrize("unit", ["F0", "F1"])
def test_chain_unit_k_starts_from_the_strip_s_metre_k(S, unit):
    """J1 (h): chain unit k's start (its own x, offset k - 1) equals the strip's over x in [k - 1, k], cells and surface,
    to 1e-12 m (the strip's x is a cumulative sum over the tiles, the unit's is its own plus k - 1)."""
    sm, one = _strip(S, unit), _unit(S, unit)
    us = case.initial_state(sm)
    nxu, nz = one.m.nx, one.m.nz
    cells = us[:sm.nc].reshape(nz, 9 * nxu)
    for k in range(1, 10):
        uk = case.initial_state(one, k - 1)
        assert np.abs(uk[:one.nc].reshape(nz, nxu) - cells[:, (k - 1) * nxu:k * nxu]).max() <= 1e-12
        assert np.abs(uk[one.nc:] - us[sm.nc + (k - 1) * nxu:sm.nc + k * nxu]).max() <= 1e-12


@pytest.mark.parametrize("S", [0.0, 0.02, 0.10])
def test_the_start_is_built_from_coordinates_not_from_the_model_s_gravity_term(S):
    """The reviewer's change A (2026-12-21): the start follows §2.2's formula from z, x and S alone, so a wrong gravity term
    in the model cannot make (d)'s rest hold by construction. Corrupting the model's elev, elev_s and cos changes nothing."""
    for mod, x0 in ((_strip(S), 0.0), (_unit(S), 3.0)):
        u = case.initial_state(mod, x0)
        mod.elev, mod.elev_s, mod.cos = mod.elev + 1.0, mod.elev_s - 1.0, 2.0
        assert case.initial_state(mod, x0).tobytes() == u.tobytes()
        c = np.sqrt(1.0 - S * S)
        phi0 = case.Z_WT * c - 4.5 * S
        assert np.allclose(u[:mod.nc], phi0 - mod.z * c + (mod.x + x0) * S, rtol=0, atol=1e-15)
        assert np.allclose(u[mod.nc:], phi0 - 3.0 * c + (mod.m.xc + x0) * S, rtol=0, atol=1e-15)
