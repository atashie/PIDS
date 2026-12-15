"""pmono.radial_block: RadialRichards' own residual and Jacobian as a block, with the coupling derivatives (wall head, far pressure)."""
import numpy as np
import pytest

from pids_network.exchange.vg import VanGenuchten
from pids_network.sidecar import parflow_host as ph
from pmono.radial_block import RadialBlock

CLAY = ph.SOILS["clay"]


def block():
    vg = VanGenuchten(theta_r=CLAY["theta_r"], theta_s=CLAY["theta_s"], alpha=CLAY["alpha"], n=CLAY["n"], Ks=CLAY["Ks"], h_s=0.0)
    return RadialBlock(vg, r_w=0.1393, r_out=0.5, n=96)


def state(b):
    r = (b.rr.r_c - b.rr.r_c[0]) / (b.rr.r_c[-1] - b.rr.r_c[0])
    return -0.05 - 120.0 * r ** 0.5                                  # wet at the wall, dry far out


def test_block_residual_is_radialrichards_own():
    b = block()
    psi = state(b)
    theta_n = b.rr.soil.theta(psi - 0.01)
    F, J, Q, dQ0 = b.evaluate(psi, theta_n, 1e-4, ("head", -0.02), -150.0)
    F0, ab0, Q0 = b.rr._residual_jac(psi, theta_n, 1e-4, ("head", -0.02), ("dirichlet", -150.0))
    assert np.array_equal(F, F0) and np.array_equal(Q, Q0)
    assert np.allclose(J.toarray(), _banded_to_dense(ab0))


def _banded_to_dense(ab):
    n = ab.shape[1]
    A = np.zeros((n, n))
    A[np.arange(n), np.arange(n)] = ab[1]
    A[np.arange(n - 1), np.arange(1, n)] = ab[0, 1:]
    A[np.arange(1, n), np.arange(n - 1)] = ab[2, :-1]
    return A


@pytest.mark.parametrize("wall", [("head", -0.02), ("seepage", -1 / 14.5), ("noflow", None)])
def test_coupling_derivatives_by_differences(wall):
    b = block()
    psi = state(b)
    psi[0] = -0.01 if wall[0] == "seepage" else psi[0]               # seepage active: the wall cell wetter than h_ae
    theta_n = b.rr.soil.theta(psi - 0.01)
    dt, pf = 1e-4, -140.0
    F, J, Q, dQ0 = b.evaluate(psi, theta_n, dt, wall, pf)
    if wall[0] == "head":
        e = 1e-7
        Fp = b.evaluate(psi, theta_n, dt, ("head", wall[1] + e), pf)
        Fm = b.evaluate(psi, theta_n, dt, ("head", wall[1] - e), pf)
        assert b.dF0_dwall(wall, dt) == pytest.approx((Fp[0][0] - Fm[0][0]) / (2 * e), rel=1e-4)
        assert dQ0["wall"] == pytest.approx((Fp[2][0] - Fm[2][0]) / (2 * e), rel=1e-4)
    e = 1e-6
    Fp, Fm = b.evaluate(psi, theta_n, dt, wall, pf + e), b.evaluate(psi, theta_n, dt, wall, pf - e)
    assert b.dFn_dfar(pf, dt) == pytest.approx((Fp[0][-1] - Fm[0][-1]) / (2 * e), rel=1e-4)
    e = 1e-7
    pp, pm = psi.copy(), psi.copy()
    pp[0] += e; pm[0] -= e
    q = (b.evaluate(pp, theta_n, dt, wall, pf)[2][0] - b.evaluate(pm, theta_n, dt, wall, pf)[2][0]) / (2 * e)
    assert dQ0["psi0"] == pytest.approx(q, rel=1e-3, abs=1e-12)


def test_seepage_face_is_closed_when_the_soil_is_drier_than_h_ae():
    """Q0 = -A max(phi(psi0) - phi(h_ae), 0) / d_w: arm A re-solves a seepage step closed when Q0 > 0."""
    b = block()
    psi = state(b)
    psi[0] = -0.5                                                     # drier than h_ae = -0.069
    theta_n = b.rr.soil.theta(psi)
    F, J, Q, dQ0 = b.evaluate(psi, theta_n, 1e-4, ("seepage", -1 / 14.5), -150.0)
    assert Q[0] == 0.0 and dQ0["psi0"] == 0.0
    F2, J2, Q2, _ = b.evaluate(psi, theta_n, 1e-4, ("noflow", None), -150.0)
    assert np.array_equal(F, F2)
