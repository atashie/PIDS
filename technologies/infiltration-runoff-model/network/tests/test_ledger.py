"""The network ledger: in = dS + out (outlets) + overflow + exchange + residual."""
import numpy as np
import pytest

from pids_network import Ledger


def test_ledger_closes_and_reports_relative_residual():
    led = Ledger(n_segments=2, n_outlets=1)
    led.book(dt=0.1, inflow=np.array([1.0, 0.5]), dV=np.array([0.05, 0.02]),
             outlet=np.array([0.5]), overflow=np.array([0.0, 0.3]), exchange=np.array([0.0, 0.0]))
    # rates x dt: in = 0.15 ; dS = 0.07 ; out = 0.05 ; overflow = 0.03 ; residual = 0.15-0.07-0.05-0.03 = 0
    assert led.inflow_cum == pytest.approx(0.15)
    assert led.residual() == pytest.approx(0.0, abs=1e-15)
    assert led.residual_rel() == pytest.approx(0.0, abs=1e-14)


def test_ledger_flags_a_leak():
    led = Ledger(n_segments=1, n_outlets=1)
    led.book(dt=1.0, inflow=np.array([1.0]), dV=np.array([0.5]), outlet=np.array([0.4]),
             overflow=np.array([0.0]), exchange=np.array([0.0]))
    assert led.residual() == pytest.approx(0.1)
    assert led.residual_rel() == pytest.approx(0.1)
