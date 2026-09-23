"""Sump drain / capacity rules (plan §3.4, rev. 3 R3-2) as pure functions."""
import numpy as np
import pytest

from pids_network import sump


def test_drain_rate_is_pond_plus_previous_inflow():
    # pond 0.02 m3 present, chunk 10 min = 1/144 d, previous chunk's net inflow 1.0 m3/d
    dt = 1.0 / 144
    assert sump.drain_rate(pond=0.02, dt=dt, q_in_prev=1.0, prev_dry=False) == pytest.approx(0.02 / dt + 1.0)


def test_drain_rate_drops_the_inflow_term_after_a_dry_out():
    dt = 1.0 / 144
    assert sump.drain_rate(pond=0.02, dt=dt, q_in_prev=1.0, prev_dry=True) == pytest.approx(0.02 / dt)
    assert sump.drain_rate(pond=0.0, dt=dt, q_in_prev=1.0, prev_dry=True) == 0.0


def test_drain_rate_never_negative():
    assert sump.drain_rate(pond=0.0, dt=0.01, q_in_prev=-3.0, prev_dry=False) == 0.0


def test_max_chunk_length_from_capacity_criterion():
    # dt * q_in_max / d_s <= 0.3  ->  dt <= 0.3 d_s / q_in_max   (q_in_max in m/d per unit area)
    assert sump.max_chunk_length(q_in_max=1.2, d_s=0.05, ratio=0.3) == pytest.approx(0.3 * 0.05 / 1.2)
    assert sump.max_chunk_length(q_in_max=0.0, d_s=0.05) == np.inf


def test_capture_moves_the_pond_into_the_network_and_books_it():
    pond = np.array([0.01, 0.0, 0.004])          # m3 per sump cell
    cell_to_seg = np.array([0, 0, 1])
    captured = sump.capture(pond, cell_to_seg, n_segments=2)
    assert captured == pytest.approx([0.01, 0.004])
    assert captured.sum() == pytest.approx(pond.sum())


def test_return_flux_where_the_network_is_above_the_sump_rim():
    h = np.array([1.05, 0.90])
    z_rim = np.array([1.00, 1.00])
    overflow_rate = np.array([0.3, 0.2])          # m3/d booked as overflow by the solver
    ret = sump.return_rate(h, z_rim, overflow_rate)
    assert ret[0] == pytest.approx(0.3)           # full and above the rim: returns its overflow
    assert ret[1] == 0.0                          # below the rim: nothing comes back
