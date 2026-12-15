"""pmono.soil: ParFlow's van Genuchten saturation and relative permeability (problem_saturation.c,
problem_phase_rel_perm.c:786-789) and their derivatives."""
import numpy as np
import pytest

from pids_network.exchange.vg import VanGenuchten
from pids_network.sidecar import parflow_host as ph
from pmono.soil import Soil

SOILS = ("clay", "loam")


def parflow_kr(p, alpha, n):
    """The C expression, written out independently: head = |p|, opahn = 1 + (alpha head)^n, ahnm1 = (alpha head)^(n-1)."""
    m = 1.0 - 1.0 / n
    out = np.ones_like(p)
    neg = p < 0
    h = np.abs(p[neg])
    opahn = 1.0 + (alpha * h) ** n
    ahnm1 = (alpha * h) ** (n - 1)
    out[neg] = (1.0 - ahnm1 / opahn ** m) ** 2 / opahn ** (m / 2)
    return out


def parflow_sat(p, alpha, n, sres):
    m = 1.0 - 1.0 / n
    out = np.ones_like(p)
    neg = p < 0
    out[neg] = (1.0 - sres) / (1.0 + (alpha * np.abs(p[neg])) ** n) ** m + sres
    return out


P = np.array([-150.0, -40.0, -3.3, -1.0, -0.3, -0.05, -1e-3, -1e-6, 0.0, 1e-4, 0.02])


@pytest.mark.parametrize("name", SOILS)
def test_values_match_parflow_and_pids_vg(name):
    s = ph.SOILS[name]
    soil = Soil.of(name)
    S, _ = soil.sat(P)
    kr, _ = soil.kr(P)
    sres = s["theta_r"] / s["theta_s"]
    assert np.allclose(S, parflow_sat(P, s["alpha"], s["n"], sres), rtol=1e-13, atol=1e-15)
    assert np.allclose(kr, parflow_kr(P, s["alpha"], s["n"]), rtol=1e-10, atol=1e-300)
    vg = VanGenuchten(theta_r=s["theta_r"], theta_s=s["theta_s"], alpha=s["alpha"], n=s["n"], Ks=s["Ks"], h_s=0.0)
    assert np.allclose(S * s["theta_s"], vg.theta(P), rtol=1e-13)
    assert np.allclose(kr * s["Ks"], vg.K(P), rtol=1e-8, atol=1e-300)


@pytest.mark.parametrize("name", SOILS)
def test_derivatives_by_central_difference(name):
    soil = Soil.of(name)
    p = np.array([-150.0, -40.0, -3.3, -1.0, -0.3, -0.05, -1e-3])
    h = 1e-6 * np.abs(p)
    for f in (soil.sat, soil.kr):
        _, d = f(p)
        fd = (f(p + h)[0] - f(p - h)[0]) / (2 * h)
        assert np.allclose(d, fd, rtol=2e-5, atol=1e-300), (f.__name__, d, fd)


@pytest.mark.parametrize("name", SOILS)
def test_saturated_branch(name):
    soil = Soil.of(name)
    p = np.array([0.0, 1e-9, 0.5])
    S, dS = soil.sat(p)
    kr, dkr = soil.kr(p)
    assert np.all(S == 1.0) and np.all(dS == 0.0) and np.all(kr == 1.0) and np.all(dkr == 0.0)


def test_monotone_and_finite_on_a_wide_range():
    for name in SOILS:
        soil = Soil.of(name)
        p = -np.geomspace(1e4, 1e-10, 2000)
        S, dS = soil.sat(p)
        kr, dkr = soil.kr(p)
        assert np.all(np.isfinite(S)) and np.all(np.isfinite(dS)) and np.all(np.isfinite(kr)) and np.all(np.isfinite(dkr))
        assert np.all(np.diff(S) >= 0) and np.all(np.diff(kr) >= 0)
        assert np.all(dS >= 0) and np.all(dkr >= 0)
