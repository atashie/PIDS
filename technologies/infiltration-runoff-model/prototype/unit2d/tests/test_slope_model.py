"""The slope in the model (registration 68de303 §2.1, §4 J1 (c), (e)), written before the code: the tilted frame's potential
Phi = p + z sqrt(1 - S^2) - x S, the sheet's own coefficient, and at S = 0 with the sheet at 0.02 the frozen model of 765a855
bit for bit."""
import importlib.util
import os
import subprocess

import numpy as np
import pytest

import curves as cv
import mesh as ms
from model import Model
from test_model import fd_jacobian

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S10 = 0.10
TINY = ([0.25, 0.125, 0.25, 0.25, 0.125], [1.0, 1.0, 0.6875, 0.1875, 0.125])


def tiny(soil="clay", channels=True, mode="inhouse", **kw):
    return Model(ms.Mesh(*TINY, "tiny"), soil, channels, mode, eps=5e-4, **kw)


@pytest.fixture(scope="module")
def frozen_model(tmp_path_factory):
    """model.py as committed at 765a855 (the trial's code, byte-identical through the chain package), as its own module."""
    src = subprocess.run(["git", "show", "765a855:./model.py"], cwd=HERE, capture_output=True, text=True, check=True).stdout
    path = str(tmp_path_factory.mktemp("frozen") / "model_765a855.py")
    open(path, "w").write(src)
    spec = importlib.util.spec_from_file_location("model_765a855", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _states(mod):
    p = 0.35 - mod.z
    u = np.concatenate([p, (0.35 - 3.0) * np.ones(mod.ns)]) if mod.ns else p
    k = np.arange(len(u))
    jit = 1e-3 * np.sin(1.7 * k + 0.3)
    return {"dry": u - 0.5 + jit, "wet": u + 0.2 * np.sin(k) + jit,
            "ponded": np.where(k % 3 == 0, 0.004, u * 0.01 + 0.001) + 0.1 * jit}


@pytest.mark.parametrize("mode,krmean", [("inhouse", None), ("inhouse", "upstream"), ("parflow", None)])
@pytest.mark.parametrize("mesh", ["tiny", "F0"])
def test_level_with_the_sheet_at_002_is_the_frozen_model_bit_for_bit(frozen_model, mode, krmean, mesh):
    """J1 (a) at the level of the equations: residual, Jacobian, the surface projection and the fluxes of the new model at
    S = 0 and sheet slope 0.02 equal those of 765a855's model.py exactly, on dry, wet and ponded states, with and without
    run-on, and with V5's held head."""
    old = frozen_model
    m = ms.Mesh(*TINY, "tiny") if mesh == "tiny" else ms.family("F", 0)
    for bh in (None, 0.2):
        a = old.Model(m, "loam", True, mode, 5e-4, krmean, bottom_head=bh)
        b = Model(m, "loam", True, mode, 5e-4, krmean, bottom_head=bh, slope=0.0, sheet_slope=0.02)
        for name, u in _states(a).items():
            u_old = u - 0.003
            for Qin in (0.0, 0.25):
                Ra, Ja = a.residual(u, u_old, 1e-3, 0.5, Qin)
                Rb, Jb = b.residual(u, u_old, 1e-3, 0.5, Qin)
                assert Ra.tobytes() == Rb.tobytes(), name
                assert (Ja != Jb).nnz == 0 and Ja.toarray().tobytes() == Jb.toarray().tobytes(), name
                for k in ("F", "e", "q", "h"):
                    assert a.last_fluxes()[k].tobytes() == b.last_fluxes()[k].tobytes(), (name, k)
                if mode == "inhouse":
                    va = a.project_surface(u, u_old, 1e-3, 0.5, Qin)
                    vb = b.project_surface(u, u_old, 1e-3, 0.5, Qin)
                    assert va.tobytes() == vb.tobytes(), name


def test_the_defaults_are_the_level_soil_and_the_sheet_at_002():
    m = tiny()
    assert m.slope == 0.0 and m.sheet_slope == 0.02
    assert m.elev.tobytes() == m.z.tobytes() and np.all(m.elev_s == 3.0)


def test_the_sheet_coefficient_at_002_is_a_sheet_bit_for_bit():
    """J1 (c)."""
    assert tiny(sheet_slope=0.02).A_sheet.hex() == float(cv.A_SHEET).hex()
    assert tiny(slope=S10, sheet_slope=S10).A_sheet == np.sqrt(0.10) / cv.N_MANNING


def _uniform(mod, p=-0.5, ps=None):
    u = np.full(mod.n, p)
    if mod.ns:
        u[mod.nc:] = p if ps is None else ps
    return u


def _kr(mod, k, p):
    return float(mod.cur[mod.mat[k]].kr(np.array([p]))[0][0])


def test_face_flux_between_equal_pressures_hand_values():
    """J1 (e): with equal p in every cell, the flux across an x face is T kr S dx (downslope, +x), and across a z face
    T kr sqrt(1 - S^2) dz downward (a -> b is +z, so the value is negative), T the series conductance and dx, dz the
    distances between the cell centres."""
    mod = tiny("loam", channels=False, slope=S10, sheet_slope=S10)
    u = _uniform(mod)
    mod.residual(u, u, 1e-3, 0.0, 0.0, jac=False)
    F = mod.last_fluxes()["F"]
    Ks, kr = cv.LOAM["Ks"], _kr(mod, 0, -0.5)
    m, nx = mod.m, mod.m.nx
    c = np.sqrt(1.0 - S10 ** 2)
    for f in range(len(F)):
        a, b = mod.fa[f], mod.fb[f]
        ia, ja, ib, jb = a % nx, a // nx, b % nx, b // nx
        if mod.f_is_x[f]:
            T = m.dz[ja] / (0.5 * m.dx[ia] / Ks + 0.5 * m.dx[ib] / Ks)
            hand = T * kr * S10 * (m.xc[ib] - m.xc[ia])
            assert hand > 0.0
        else:
            T = m.dx[ia] / (0.5 * m.dz[ja] / Ks + 0.5 * m.dz[jb] / Ks)
            hand = -T * kr * c * (m.zc[jb] - m.zc[ja])
            assert hand < 0.0
        assert F[f] == pytest.approx(hand, rel=1e-12)


@pytest.mark.parametrize("soil", ["loam", "clay"])
def test_top_exchange_hand_value_with_the_tilted_half_cell(soil):
    """J1 (e): with p_s equal to the top cell's p, the exchange into the ground is T_top kr(p_s) sqrt(1 - S^2) dz_top / 2,
    T_top = dx Ks / (dz_top / 2), kr from the surface side with the top cell's material (water enters the ground)."""
    mod = tiny(soil, slope=S10, sheet_slope=S10)
    u = _uniform(mod, -0.3, -0.3)
    mod.residual(u, u, 1e-3, 0.0, 0.0, jac=False)
    e = mod.last_fluxes()["e"]
    m, c = mod.m, np.sqrt(1.0 - S10 ** 2)
    for i in range(m.nx):
        k = mod.top[i]
        Ks = cv.FILL["Ks"] if mod.mat[k] == 1 else cv.SOILS[soil]["Ks"]
        hand = m.dx[i] * Ks / (0.5 * m.dz[-1]) * _kr(mod, k, -0.3) * c * 0.5 * m.dz[-1]
        assert e[i] == pytest.approx(hand, rel=1e-12) and e[i] > 0.0


def test_sheet_discharge_in_the_residual_and_the_projection_agree_at_010():
    """J1 (e): the sheet's discharge for a given depth is (sqrt(0.10) / n) h^(5/3) in the residual; the surface projection
    solves the residual's own surface rows (they vanish at its result) and its discharge equals the residual's there."""
    mod = tiny("loam", slope=S10, sheet_slope=S10)
    u = _uniform(mod, -0.05, 0.004)
    u_old = u.copy()
    u_old[mod.nc:] = 0.002
    A = np.sqrt(0.10) / cv.N_MANNING
    mod.residual(u, u_old, 1e-3, 0.5, 0.25, jac=False)
    fl = mod.last_fluxes()
    assert np.allclose(fl["q"], A * fl["h"] ** (5.0 / 3.0), rtol=1e-14, atol=0.0)
    v = mod.project_surface(u, u_old, 1e-3, 0.5, 0.25)
    R, _ = mod.residual(v, u_old, 1e-3, 0.5, 0.25, jac=False)
    assert np.abs(R[mod.nc:]).max() <= 1e-12 * mod.dxc.min()
    hs0 = cv.pond(u_old[mod.nc:], mod.delta)[0]
    q_in = np.concatenate([[0.25], mod.last_fluxes()["q"][:-1]])
    col = [mod._project_column(i, v[:mod.nc], v, hs0, 1e-3, 0.5, q_in[i], mod.A_sheet, mod.delta) for i in range(mod.m.nx)]
    assert np.allclose([c[0] for c in col], v[mod.nc:], rtol=1e-12, atol=1e-15)          # the same root
    assert np.allclose([c[1] for c in col], mod.last_fluxes()["q"], rtol=1e-12, atol=0.0)    # the same discharge


@pytest.mark.parametrize("mode", ["inhouse", "parflow"])
@pytest.mark.parametrize("soil", ["clay", "loam"])
def test_jacobian_matches_finite_differences_at_010(mode, soil):
    """J1 (e): the analytic Jacobian against central differences at S = 0.10 (sheet 0.10) on a wet state."""
    mod = tiny(soil, mode=mode, slope=S10, sheet_slope=S10)
    u = _states(mod)["wet"]
    u_old = u - 0.003
    for Qin in (0.0, 0.25):
        R, J = mod.residual(u, u_old, 1e-3, 0.5, Qin)
        Jfd = fd_jacobian(mod, u, u_old, 1e-3, 0.5, Qin)
        assert np.allclose(J.toarray(), Jfd, rtol=1e-5, atol=1e-7 * np.abs(Jfd).max())


def test_mirrored_unit_has_the_mirrored_subsurface_residual():
    """The discrete form of J1 (f): with no rain, no run-on and a dry surface, the unit with slope -S on the mirrored mesh, at
    the mirrored state, has the mirrored cell residual (to rounding)."""
    m = ms.family("F", 0)
    mm_ = ms.Mesh(m.dx[::-1], m.dz, "F0 mirrored")
    a = Model(m, "loam", True, "inhouse", 5e-4, slope=S10, sheet_slope=S10)
    b = Model(mm_, "loam", True, "inhouse", 5e-4, slope=-S10, sheet_slope=S10)
    rng = np.random.default_rng(3)
    p = (0.35 - a.z) * np.sqrt(1 - S10 ** 2) + 0.05 * rng.standard_normal(a.nc)
    flip = lambda v: v.reshape(m.nz, m.nx)[:, ::-1].ravel()          # noqa: E731
    ua = np.concatenate([p, np.full(a.ns, -2.0)])
    ub = np.concatenate([flip(p), np.full(b.ns, -2.0)])
    ua_old, ub_old = ua - 0.002, ub - 0.002
    Ra, _ = a.residual(ua, ua_old, 1e-3, 0.0, 0.0, jac=False)
    Rb, _ = b.residual(ub, ub_old, 1e-3, 0.0, 0.0, jac=False)
    assert np.allclose(flip(Ra[:a.nc]), Rb[:b.nc], rtol=1e-9, atol=1e-15)
