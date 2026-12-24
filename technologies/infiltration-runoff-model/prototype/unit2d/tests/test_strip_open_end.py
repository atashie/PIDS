"""The open downslope end (registration d4df945 §2.3; K1 (a), (f)), written before the code: off by default and then the
model of fa1e52a bit for bit; on, each face's flow equals §2.3's hand value from the soil's curves (not the model's flow
routine), with both signs at once and unsaturated rows; the arithmetic kr mean, the half-cell distance and the S h term
each tested by a case they change by over 1 %; the residual's sign; the Jacobian against finite differences."""
import importlib.util
import os
import subprocess

import numpy as np
import pytest

import curves as cv
import mesh as ms
from model import Model
from strip9 import StripMesh
from test_model import fd_jacobian

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TINY = ([0.25, 0.125, 0.25, 0.25, 0.125], [1.0, 1.0, 0.6875, 0.1875, 0.125])
EPS = 5e-4


@pytest.fixture(scope="module")
def frozen(tmp_path_factory):
    """model.py as committed at fa1e52a (the sloped test's frozen implementation), as its own module."""
    src = subprocess.run(["git", "show", "fa1e52a:./model.py"], cwd=HERE, capture_output=True, text=True, check=True).stdout
    path = str(tmp_path_factory.mktemp("frozen") / "model_fa1e52a.py")
    open(path, "w").write(src)
    spec = importlib.util.spec_from_file_location("model_fa1e52a", path)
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


@pytest.mark.parametrize("mesh", ["tiny", "F0"])
@pytest.mark.parametrize("S", [0.0, 0.02, 0.10])
@pytest.mark.parametrize("features", [True, False])
def test_with_the_end_closed_the_model_is_fa1e52a_s_bit_for_bit(frozen, mesh, S, features):
    """K1 (a)'s unit test: residual, Jacobian, flows and projection, bit for bit, open end off (the default)."""
    m = ms.Mesh(*TINY, "tiny") if mesh == "tiny" else ms.family("F", 0)
    sheet = S if S else 0.02
    a = frozen.Model(m, "loam", features, "inhouse", EPS, slope=S, sheet_slope=sheet)
    b = Model(m, "loam", features, "inhouse", EPS, slope=S, sheet_slope=sheet)
    assert b.open_H is None
    for name, u in _states(a).items():
        u_old = u - 0.003
        for Qin in (0.0, 0.25):
            Ra, Ja = a.residual(u, u_old, 1e-3, 0.5, Qin)
            Rb, Jb = b.residual(u, u_old, 1e-3, 0.5, Qin)
            assert Ra.tobytes() == Rb.tobytes(), name
            assert Ja.toarray().tobytes() == Jb.toarray().tobytes(), name
            assert set(a.last_fluxes()) == set(b.last_fluxes())                       # no "B" key when closed
            for k in a.last_fluxes():
                assert a.last_fluxes()[k].tobytes() == b.last_fluxes()[k].tobytes(), (name, k)
            assert a.project_surface(u, u_old, 1e-3, 0.5, Qin).tobytes() == b.project_surface(u, u_old, 1e-3, 0.5, Qin).tobytes()


def _strip(soil="loam", S=0.10, n=3, unit=None, H=None):
    um = ms.family("F", 0) if unit is None else unit
    sm = StripMesh(um, n)
    return sm, Model(sm, soil, True, "inhouse", EPS, slope=S, sheet_slope=S, open_end_H=H)


def _hand(soil, p_i, z_i, dz_i, dx, H, xN, S, rule="arithmetic", half=True, gravity=True):
    """§2.3 by hand with the soil's own curves (curves.Curves, not the model's routine): outward flow per face [m^2/d]."""
    c = np.sqrt(1.0 - S * S)
    cur = cv.Curves(cv.SOILS[soil], EPS)
    p_b = H - z_i * c + xN * S
    h = dx / 2.0 if half else dx
    dH = p_i - p_b + (S * h if gravity else 0.0)
    ki, kb = cur.kr(np.atleast_1d(p_i))[0], cur.kr(np.atleast_1d(p_b))[0]
    kr = 0.5 * (ki + kb) if rule == "arithmetic" else np.where(dH > 0, ki, kb)
    return cv.SOILS[soil]["Ks"] * dz_i / h * kr * dH


def _last_col(sm):
    return np.array([j * sm.nx + sm.nx - 1 for j in range(sm.nz)])


@pytest.mark.parametrize("soil", ["loam", "clay"])
def test_each_face_flow_is_the_hand_value_with_both_signs_and_unsaturated_rows(soil):
    S, H = 0.10, -0.4
    sm, mod = _strip(soil, S, H=H)
    ob = _last_col(sm)
    c = np.sqrt(1.0 - S * S)
    xN = sm.xe[-1]
    z = sm.zc
    p_b = H - z * c + xN * S
    u = np.full(mod.n, -1.0)
    offs = np.where(np.arange(sm.nz) % 2 == 0, 0.35, -0.6)                      # both signs of dH at once
    u[ob] = p_b + offs
    u[ob[-3:]] = 0.05                                                              # a saturated row or three
    mod.residual(u, u, 1e-3, 0.0, 0.0, jac=False)
    Q = mod.last_fluxes()["B"]
    hand = _hand(soil, u[ob], z, sm.dz, sm.dx[-1], H, xN, S)
    assert np.allclose(Q, hand, rtol=1e-12, atol=0.0)
    assert (Q > 0).any() and (Q < 0).any() and np.all(np.sign(Q) == np.sign(hand))
    assert (u[ob] < 0).any() and (u[ob] >= 0).any()
    ki = cv.Curves(cv.SOILS[soil], EPS).kr(u[ob])[0]
    kb = cv.Curves(cv.SOILS[soil], EPS).kr(p_b)[0]
    assert np.all(np.abs(ki - kb) > 1e-6 * np.maximum(ki, kb))                  # kr(p_i) differs from kr(p_b)


@pytest.mark.parametrize("soil", ["loam", "clay"])
def test_the_rule_the_half_cell_and_the_gravity_term_are_each_told_apart(soil):
    S, H = 0.10, -0.4
    sm, mod = _strip(soil, S, H=H)
    ob = _last_col(sm)
    c, xN, z = np.sqrt(1.0 - S * S), sm.xe[-1], sm.zc
    p_b = H - z * c + xN * S
    u = np.full(mod.n, -1.0)
    u[ob] = p_b + 0.6                                                              # wetter inside: kr(p_i) >> kr(p_b)
    mod.residual(u, u, 1e-3, 0.0, 0.0, jac=False)
    Q = mod.last_fluxes()["B"]
    up = _hand(soil, u[ob], z, sm.dz, sm.dx[-1], H, xN, S, rule="upstream")
    assert np.all(np.abs(up - Q) > 0.01 * np.abs(Q))                             # the upstream rule differs by over 1 %
    full = _hand(soil, u[ob], z, sm.dz, sm.dx[-1], H, xN, S, half=False)
    assert np.all(np.abs(full - Q) > 0.01 * np.abs(Q))                           # a whole cell differs by over 1 %
    u2 = u.copy()
    u2[ob] = p_b                                                                   # equal pressures: dH = S h only
    mod.residual(u2, u2, 1e-3, 0.0, 0.0, jac=False)
    Q2 = mod.last_fluxes()["B"]
    nog = _hand(soil, u2[ob], z, sm.dz, sm.dx[-1], H, xN, S, gravity=False)
    assert np.allclose(Q2, _hand(soil, u2[ob], z, sm.dz, sm.dx[-1], H, xN, S), rtol=1e-12, atol=0.0)
    assert np.all(Q2 > 0) and np.all(np.abs(nog - Q2) > 0.01 * np.abs(Q2))      # without S h: zero, not Q2


def test_the_residual_gains_dt_q_with_its_sign_and_the_end_has_no_fill():
    S, H = 0.10, -0.4
    sm, opened = _strip("loam", S, H=H)
    _, closed = _strip("loam", S, H=None)
    ob = _last_col(sm)
    assert not opened.fill[ob].any()
    u = np.full(opened.n, -1.0)
    p_b = H - sm.zc * np.sqrt(1 - S * S) + sm.xe[-1] * S
    u[ob] = p_b + np.where(np.arange(sm.nz) % 2 == 0, 0.3, -0.3)
    dt = 1e-3
    Ro, _ = opened.residual(u, u, dt, 0.0, 0.0, jac=False)
    Q = opened.last_fluxes()["B"]
    Rc, _ = closed.residual(u, u, dt, 0.0, 0.0, jac=False)
    d = Ro - Rc
    assert np.allclose(d[ob], dt * Q, rtol=1e-12, atol=1e-18)
    assert np.all(d[np.setdiff1d(np.arange(opened.n), ob)] == 0.0)


@pytest.mark.parametrize("soil", ["clay", "loam"])
def test_the_jacobian_with_the_open_end_matches_finite_differences(soil):
    sm, mod = _strip(soil, 0.10, n=2, unit=ms.Mesh(*TINY, "tiny"), H=-0.3)
    p = 0.35 - mod.z
    k = np.arange(mod.n)
    u = np.concatenate([p, (0.35 - 3.0) * np.ones(mod.ns)]) + 0.2 * np.sin(k) + 1e-3 * np.sin(1.7 * k + 0.3)
    u_old = u - 0.003
    R, J = mod.residual(u, u_old, 1e-3, 0.5, 0.25)
    Jfd = fd_jacobian(mod, u, u_old, 1e-3, 0.5, 0.25)
    assert np.allclose(J.toarray(), Jfd, rtol=1e-5, atol=1e-7 * np.abs(Jfd).max())


def test_the_open_end_exists_only_in_the_inhouse_mode():
    """The reviewer's addition (a) to §9: §2.3's rule is the in-house arithmetic mean; another mode with the end open is
    refused, and the end closed in that mode builds as before."""
    sm = StripMesh(ms.family("F", 0), 2)
    with pytest.raises(ValueError):
        Model(sm, "loam", True, "parflow", EPS, slope=0.1, sheet_slope=0.1, open_end_H=-0.3)
    assert Model(sm, "loam", True, "parflow", EPS, slope=0.1, sheet_slope=0.1).open_H is None
    assert Model(sm, "loam", True, "inhouse", EPS, slope=0.1, sheet_slope=0.1, open_end_H=-0.3).open_H == -0.3
