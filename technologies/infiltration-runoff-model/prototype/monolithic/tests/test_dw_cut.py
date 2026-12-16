"""pmono.contacts.dw_cut: how an empty drywell's valve cut r is shared among its slices -- "headflux" (in proportion to each slice's
positive head flux) or "cap" (arm A's capped replay on C1: one common cap c on the head fluxes, gains kept; coupler.py:63-94,
1538-1575)."""
import numpy as np
import pytest

from pids_network.sidecar.coupler import capped_wall
from pmono.contacts import dw_cut

QH = np.array([3.0, 1.0, 0.5, -0.4, 2.0, 0.0])
A = np.array([0.05, 0.05, 0.02, 0.05, 0.03, 0.01])


@pytest.mark.parametrize("r", [0.01, 0.05, 0.1, 0.2])
def test_cap_matches_arm_a_s_capped_wall(r):
    cut, *_ = dw_cut("cap", r, QH, A)
    P = float((A * np.maximum(QH, 0)).sum())
    G = float((A * np.minimum(QH, 0)).sum())
    W = P + G - r                                                  # the accepted net: the proposal less the cut
    cw = capped_wall(np.array([1.0]), QH[:, None], A, W)
    assert cw["ok"]
    q_mine = QH - cut / A
    assert np.allclose(q_mine, cw["q"][:, 0], atol=1e-12)
    assert cut.sum() == pytest.approx(r)


@pytest.mark.parametrize("mode", ["cap", "headflux"])
@pytest.mark.parametrize("r", [0.02, 0.08])
def test_derivatives_by_differences(mode, r):
    cut, d_r, d_q, d_a = dw_cut(mode, r, QH, A)
    e = 1e-7
    assert np.allclose(d_r, (dw_cut(mode, r + e, QH, A)[0] - dw_cut(mode, r - e, QH, A)[0]) / (2 * e), atol=1e-6)
    for j in range(QH.size):
        if abs(QH[j]) < 1e-6:
            continue
        qp, qm = QH.copy(), QH.copy()
        qp[j] += e; qm[j] -= e
        assert np.allclose(d_q[:, j], (dw_cut(mode, r, qp, A)[0] - dw_cut(mode, r, qm, A)[0]) / (2 * e), atol=1e-6), (mode, j)
        ap, am = A.copy(), A.copy()
        ap[j] += e; am[j] -= e
        assert np.allclose(d_a[:, j], (dw_cut(mode, r, QH, ap)[0] - dw_cut(mode, r, QH, am)[0]) / (2 * e), atol=1e-6), (mode, j)


def test_headflux_is_proportional_and_the_cut_never_reverses_a_slice():
    cut, *_ = dw_cut("headflux", 0.1, QH, A)
    w = np.maximum(A * QH, 0)
    assert np.allclose(cut, 0.1 * w / w.sum()) and np.all(cut <= np.maximum(A * QH, 0) + 1e-15)


def test_zero_cut_and_no_positive_flux():
    cut, d_r, _, _ = dw_cut("cap", 0.0, QH, A)
    assert np.all(cut == 0) and d_r.sum() == pytest.approx(1.0)
    qn = -np.abs(QH) - 0.1
    for mode in ("cap", "headflux"):
        cut, d_r, _, _ = dw_cut(mode, 0.05, qn, A)                # no head flux: by wetted wall (the fallback)
        assert np.allclose(cut, 0.05 * A / A.sum()) and d_r.sum() == pytest.approx(1.0)


def test_cap_ignores_unwetted_slices_with_the_largest_flux():
    """C1_capshare's stall (2026-12-16): an unwetted slice (a = 0) with the largest positive qh must not hold the cap; no NaN in any
    derivative, at r = 0 or above."""
    qh = np.array([0.62, 3.94, 3.9452, 1.0])
    a = np.array([0.0512, 0.0053, 0.0, 0.0])
    for r in (0.0, 0.001, 0.02):
        cut, d_r, d_q, d_a = dw_cut("cap", r, qh, a)
        assert np.all(np.isfinite(cut)) and np.all(np.isfinite(d_r)) and np.all(np.isfinite(d_q)) and np.all(np.isfinite(d_a))
        assert np.all(cut[a == 0] == 0) and d_r.sum() == pytest.approx(1.0)
        assert cut.sum() == pytest.approx(min(r, float((a * np.maximum(qh, 0)).sum())))
    e = 1e-7
    cut, d_r, *_ = dw_cut("cap", 0.01, qh, a)
    assert np.allclose(d_r, (dw_cut("cap", 0.01 + e, qh, a)[0] - dw_cut("cap", 0.01 - e, qh, a)[0]) / (2 * e), atol=1e-6)
