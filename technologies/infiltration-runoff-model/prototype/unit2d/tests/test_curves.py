"""V1: the curves and their derivatives (registration 5df0baf §2.1, §2.2 items 4-5)."""
import numpy as np
import pytest

import curves as cv

CLAY, LOAM, FILL = cv.CLAY, cv.LOAM, cv.FILL


def parflow_S(p, mat):
    """ParFlow's VanGenuchten saturation (problem_saturation.c), transcribed: S = (Ssat - Sres) / (1 + (alpha h)^n)^m + Sres
    for p < 0 with h = -p, else Ssat (= 1)."""
    sres = mat["theta_r"] / mat["theta_s"]
    m = 1 - 1 / mat["n"]
    h = np.abs(p)
    return np.where(p < 0, (1 - sres) / (1 + (mat["alpha"] * h) ** mat["n"]) ** m + sres, 1.0)


def parflow_kr(p, mat):
    """ParFlow's VanGenuchten relative permeability (problem_phase_rel_perm.c): (1 - (ah)^(n-1)/(1+(ah)^n)^m)^2 /
    (1+(ah)^n)^(m/2) for p < 0, else 1."""
    n, a = mat["n"], mat["alpha"]
    m = 1 - 1 / n
    h = np.abs(p)
    opahn = 1 + (a * h) ** n
    return np.where(p < 0, (1 - (a * h) ** (n - 1) / opahn ** m) ** 2 / opahn ** (m / 2), 1.0)


@pytest.mark.parametrize("mat", [CLAY, LOAM, FILL])
def test_exact_branch_matches_parflow(mat):
    c = cv.Curves(mat, eps=1e-3)
    p = -np.logspace(-2.9, 1.5, 200)                       # below -eps: the exact van Genuchten-Mualem curves
    S, _ = c.S(p)
    kr, _ = c.kr(p)
    assert np.allclose(S, parflow_S(p, mat), rtol=0, atol=1e-14)
    assert np.allclose(kr, parflow_kr(p, mat), rtol=1e-12, atol=1e-15)


@pytest.mark.parametrize("mat", [CLAY, LOAM, FILL])
@pytest.mark.parametrize("eps", [1e-3, 2.5e-4])
def test_derivatives_against_finite_differences_everywhere(mat, eps):
    c = cv.Curves(mat, eps=eps)
    p = np.concatenate([-np.logspace(-6, 1, 300), np.linspace(-1.2 * eps, 0.2 * eps, 101)[1:-1], [0.01, 1.0]])
    h = 1e-5 * np.maximum(np.abs(p), eps)
    keep = (np.abs(p + eps) > 3 * h) & (np.abs(p) > 3 * h)  # both FD points on the same branch (the joins: tested below)
    p, h = p[keep], h[keep]
    for f in (c.S, c.kr):
        v, d = f(p)
        fd = (8 * (f(p + h)[0] - f(p - h)[0]) - (f(p + 2 * h)[0] - f(p - 2 * h)[0])) / (12 * h)
        assert np.allclose(d, fd, rtol=1e-5, atol=1e-6 * np.abs(d).max())


@pytest.mark.parametrize("mat", [CLAY, LOAM, FILL])
def test_regularisation_is_C1_monotone_and_reaches_saturation(mat):
    eps = 5e-4
    c = cv.Curves(mat, eps=eps)
    for f, exact in ((c.S, parflow_S), (c.kr, parflow_kr)):
        lo, hi = f(np.array([-eps * (1 + 1e-12)])), f(np.array([-eps * (1 - 1e-12)]))
        assert lo[0][0] == pytest.approx(hi[0][0], rel=1e-9) and lo[1][0] == pytest.approx(hi[1][0], rel=1e-6)   # join at -eps
        assert lo[0][0] == pytest.approx(float(exact(np.array([-eps]), mat)[0]), rel=1e-12)
        z = f(np.array([-1e-15, 0.0, 1e-15]))
        assert np.allclose(z[0], 1.0) and np.allclose(z[1], 0.0, atol=1e-6)          # S = kr = 1 with zero slope at p = 0
        p = np.linspace(-eps, 0, 2001)
        v, d = f(p)
        assert np.all(np.diff(v) >= -1e-15) and np.all(d >= -1e-12)                   # monotone, no overshoot
        assert v.max() <= 1.0 + 1e-15
        assert np.all(np.isfinite(d)) and d.max() < 1e6                               # bounded slope (the point of it)


def test_bounded_derivative_where_the_exact_curve_is_unbounded():
    c = cv.Curves(CLAY, eps=5e-4)
    _, d = c.kr(np.array([-1e-7, -1e-5, -4.99e-4]))
    assert np.all(np.isfinite(d)) and d.max() < 1e4
    # the exact curve's slope at -1e-7 m is far larger: the regularisation removes it
    e = parflow_kr(np.array([-1e-7 - 1e-10]), CLAY)[0] - parflow_kr(np.array([-1e-7 + 1e-10]), CLAY)[0]
    assert abs(e / 2e-10) > 5e4                                                    # about 9.6e4 per m at -1e-7 m


def test_storage_and_pond():
    h, dh = cv.pond(np.array([-1.0, 0.0, 1e-3]))
    assert np.allclose(h, [0.0, 0.0, 1e-3]) and np.allclose(dh, [0.0, 0.0, 1.0])
    q, dq = cv.sheet(np.array([0.0, 4e-4]))
    a = np.sqrt(0.02) / (0.05 / 86400.0)
    assert q[0] == 0.0 and dq[0] == 0.0 and q[1] == pytest.approx(a * 4e-4 ** (5 / 3))
    assert dq[1] == pytest.approx(5 / 3 * a * 4e-4 ** (2 / 3))


@pytest.mark.parametrize("mat", [CLAY, LOAM, FILL])
def test_scalar_kr_equals_the_vector_one(mat):
    c = cv.Curves(mat, eps=5e-4)
    for p in (-3.0, -0.2, -6e-4, -5e-4, -2e-4, -1e-9, 0.0, 0.01):
        v, d = c.kr(np.array([p]))
        vs, ds = c.kr_scalar(p)
        assert vs == pytest.approx(v[0], rel=1e-13, abs=1e-300) and ds == pytest.approx(d[0], rel=1e-12, abs=1e-300)


def test_c1_pond():
    d = 1e-5
    h, dh = cv.pond(np.array([-1.0, 0.0, 0.5e-5, 1e-5, 2e-5]), d)
    assert h[2] == pytest.approx(0.5e-5 ** 2 / (2 * d)) and h[3] == pytest.approx(0.5e-5) and h[4] == pytest.approx(1.5e-5)
    assert np.allclose(dh, [0, 0, 0.5, 1.0, 1.0])
    for x in (-1e-6, 3e-6, 2e-5):
        assert cv.pond_scalar(x, d) == pytest.approx(tuple(v[0] for v in cv.pond(np.array([x]), d)))
