"""Segment geometry: storage <-> level, capacity, wetted area (plan §3.2)."""
import numpy as np
import pytest

from pids_network import Segment, channel_chain


def test_channel_capacity_and_level_round_trip():
    s = Segment(sid=0, kind="channel", L=2.0, w=0.3, D=0.5, z_bed=10.0, n_f=0.4, K_f=864.0)
    assert s.plan_area == pytest.approx(0.6)
    assert s.V_max == pytest.approx(0.4 * 0.6 * 0.5)          # n_f * plan_area * D = 0.12
    for V in (0.0, 0.03, 0.12):
        assert s.V_of_h(s.h_of_V(V)) == pytest.approx(V)
    assert s.h_of_V(0.0) == pytest.approx(10.0)
    assert s.h_of_V(0.12) == pytest.approx(10.5)
    assert s.h_of_V(0.06) == pytest.approx(10.25)


def test_level_is_clamped_to_bed_and_top():
    s = Segment(sid=0, kind="channel", L=1.0, w=0.3, D=0.3, z_bed=0.0, n_f=0.4, K_f=864.0)
    assert s.h_of_V(-1.0) == pytest.approx(0.0)
    assert s.h_of_V(10.0) == pytest.approx(0.3)


def test_wetted_area_is_upwind_saturated_depth_times_width_capped_at_depth():
    s = Segment(sid=0, kind="channel", L=1.0, w=0.3, D=0.3, z_bed=5.0, n_f=0.4, K_f=864.0)
    assert s.wetted_area(4.9) == 0.0                    # below the bed: dry
    assert s.wetted_area(5.1) == pytest.approx(0.03)    # 0.3 * 0.1
    assert s.wetted_area(5.3) == pytest.approx(0.09)    # full
    assert s.wetted_area(9.0) == pytest.approx(0.09)    # capped at D
    assert s.d_wetted_area(5.1) == pytest.approx(0.3)   # slope w inside (bed, top)
    assert s.d_wetted_area(9.0) == 0.0


def test_tunnel_has_constant_cross_section():
    t = Segment(sid=1, kind="tunnel", L=1.8, w=0.15, D=1.8, z_bed=0.0, n_f=0.4, K_f=864.0)
    assert t.plan_area == pytest.approx(np.pi * 0.075 ** 2)
    assert t.wetted_area(0.5) == pytest.approx(t.plan_area)
    assert t.wetted_area(-1.0) == 0.0
    assert t.V_max == pytest.approx(0.4 * np.pi * 0.075 ** 2 * 1.8)


def test_channel_chain_builder_lays_segments_along_a_graded_bed():
    segs = channel_chain(n=4, L=0.5, w=0.3, D=0.3, z_bed_head=10.0, slope=0.02, n_f=0.4, K_f=864.0)
    assert [s.sid for s in segs] == [0, 1, 2, 3]
    assert segs[0].z_bed == pytest.approx(10.0)
    assert segs[3].z_bed == pytest.approx(10.0 - 0.02 * 1.5)   # centre-to-centre drop
    assert all(s.L == 0.5 for s in segs)
