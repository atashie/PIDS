"""vG port pins (W2-vg): values printed from the in-house constitutive module on 2026-09-23."""
import numpy as np
import pytest

from pids_network.exchange.vg import VanGenuchten

LOAM = VanGenuchten(theta_r=0.078, theta_s=0.43, alpha=3.6, n=1.56, Ks=0.25, h_s=-0.02)
CLAY = VanGenuchten(theta_r=0.068, theta_s=0.38, alpha=0.8, n=1.09, Ks=0.048, h_s=-0.02)

PINS = {
    "LOAM": [(-150.0, 0.088446, 2.777847e-11, 3.899580e-05), (-1.0, 0.243099, 5.714790e-04, 8.141743e-02),
             (-0.5, 0.303795, 4.342186e-03, 1.806698e-01), (-0.1, 0.409330, 9.059112e-02, 3.132981e-01),
             (-0.02, 0.43, 0.25, 0.0), (0.0, 0.43, 0.25, 0.0)],
    "CLAY": [(-150.0, 0.270875, 7.937128e-08, 1.210691e-04), (-1.0, 0.365707, 2.082925e-03, 1.177556e-02),
             (-0.5, 0.372300, 5.156118e-03, 1.474441e-02), (-0.1, 0.378694, 2.124673e-02, 1.675367e-02),
             (-0.02, 0.38, 0.048, 0.0), (0.0, 0.38, 0.048, 0.0)],
}


@pytest.mark.parametrize("name,soil", [("LOAM", LOAM), ("CLAY", CLAY)])
def test_pins_against_in_house_values(name, soil):
    for psi, th, K, C in PINS[name]:
        assert float(soil.theta(psi)) == pytest.approx(th, rel=2e-6)
        assert float(soil.K(psi)) == pytest.approx(K, rel=2e-6)
        assert float(soil.capacity(psi)) == pytest.approx(C, rel=2e-6, abs=1e-12)


def test_sc_and_kirchhoff_pins():
    assert LOAM.Sc == pytest.approx(0.9941430835943664, rel=1e-12)
    assert CLAY.Sc == pytest.approx(0.9990948377585398, rel=1e-12)
    assert LOAM.kirchhoff(-1.0, 0.0) == pytest.approx(0.027693438537584044, rel=5e-3)   # tabulated Phi
    assert CLAY.kirchhoff(-1.0, 0.0) == pytest.approx(0.00908093022713746, rel=5e-3)


def test_plain_vg_when_hs_is_zero():
    s = VanGenuchten(theta_r=0.078, theta_s=0.43, alpha=3.6, n=1.56, Ks=0.25, h_s=0.0)
    m = 1 - 1 / 1.56
    se = (1 + (3.6 * 1.0) ** 1.56) ** (-m)
    assert float(s.theta(-1.0)) == pytest.approx(0.078 + se * (0.43 - 0.078), rel=1e-12)
    assert float(s.K(-1.0)) == pytest.approx(0.25 * se ** 0.5 * (1 - (1 - se ** (1 / m)) ** m) ** 2, rel=1e-12)
    assert float(s.K(0.0)) == pytest.approx(0.25)


def test_vectorised_and_monotone():
    psi = -np.geomspace(1e-4, 1e3, 200)[::-1]
    th, K = LOAM.theta(psi), LOAM.K(psi)
    assert th.shape == psi.shape and np.all(np.diff(th) >= -1e-15) and np.all(np.diff(K) >= -1e-18)


def test_capacity_is_dtheta_dpsi():
    for psi in (-5.0, -1.0, -0.3, -0.05):
        eps = 1e-6
        fd = (float(LOAM.theta(psi + eps)) - float(LOAM.theta(psi - eps))) / (2 * eps)
        assert float(LOAM.capacity(psi)) == pytest.approx(fd, rel=1e-5)


def test_phi_table_derivative_is_K():
    for psi in (-20.0, -1.0, -0.3, -0.05, 0.5):
        eps = 1e-5
        fd = (LOAM.phi(psi + eps) - LOAM.phi(psi - eps)) / (2 * eps)
        assert fd == pytest.approx(float(LOAM.K(psi)), rel=2e-3)
