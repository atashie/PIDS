"""Along-network flow: Q_ij = K_f A_w,ij (h_i - h_j)/L_ij with the UPWIND wetted area (plan §3.2)."""
import numpy as np
import pytest

from pids_network import Segment, Network, FreeOutfall, Blocked


def two(z0=0.0, z1=0.0, K=864.0):
    a = Segment(sid=0, kind="channel", L=1.0, w=0.3, D=0.3, z_bed=z0, n_f=0.4, K_f=K)
    b = Segment(sid=1, kind="channel", L=1.0, w=0.3, D=0.3, z_bed=z1, n_f=0.4, K_f=K)
    net = Network([a, b])
    net.connect(0, 1)
    return net


def test_link_length_defaults_to_centre_to_centre():
    net = two()
    assert net.links[0].L == pytest.approx(1.0)


def test_darcy_flow_hand_value_and_sign():
    net = two()
    h = np.array([0.2, 0.1])
    Q = net.link_flows(h)[0]
    # upwind = seg 0 (h=0.2): A_w = 0.3*0.2 = 0.06; Q = 864 * 0.06 * 0.1 / 1.0 = 5.184 m3/d, from 0 to 1
    assert Q[0] == pytest.approx(5.184)
    Qr = net.link_flows(h[::-1])[0]
    assert Qr[0] == pytest.approx(-5.184)


def test_upwind_area_uses_the_higher_head_segment():
    net = two(z0=0.0, z1=0.5)                        # seg 1 bed is higher
    h = np.array([0.4, 0.6])                         # seg 1 is upstream (higher head) with 0.1 m of water
    Q = net.link_flows(h)[0]
    assert Q[0] == pytest.approx(-864 * (0.3 * 0.1) * 0.2)   # A_w from seg 1's saturated depth 0.1
    # reversed: seg 0 upstream with 0.4 m depth but capped at D=0.3 -> A_w = 0.09
    h2 = np.array([0.8, 0.6])
    assert net.link_flows(h2)[0][0] == pytest.approx(864 * 0.09 * 0.2)


def test_dry_upstream_segment_conveys_nothing():
    net = two()
    h = np.array([0.0, -0.2])                        # both at/below bed
    assert net.link_flows(h)[0][0] == 0.0


def test_link_flow_derivatives_match_finite_differences():
    net = two(z0=0.0, z1=0.05)
    rng = np.random.default_rng(0)
    for _ in range(20):
        h = np.array([0.02 + 0.25 * rng.random(), 0.06 + 0.2 * rng.random()])
        Q, dQi, dQj = net.link_flows(h)
        eps = 1e-7
        for k, (arr) in enumerate((dQi, dQj)):
            hp = h.copy(); hp[k] += eps
            hm = h.copy(); hm[k] -= eps
            fd = (net.link_flows(hp)[0][0] - net.link_flows(hm)[0][0]) / (2 * eps)
            assert arr[0] == pytest.approx(fd, rel=1e-5, abs=1e-6)


def test_free_outfall_flow_and_derivative():
    seg = Segment(sid=0, kind="channel", L=1.0, w=0.3, D=0.3, z_bed=1.0, n_f=0.4, K_f=864.0)
    net = Network([seg])
    net.add_outlet(0, FreeOutfall(z_out=0.65, L_end=0.2))
    h = np.array([1.1])
    Q, dQ = net.outlet_flows(h)
    # A_w = 0.3*0.1 = 0.03 ; Q = 864*0.03*(1.1-0.65)/0.2 = 58.32
    assert Q[0] == pytest.approx(58.32)
    eps = 1e-7
    fd = (net.outlet_flows(h + eps)[0][0] - net.outlet_flows(h - eps)[0][0]) / (2 * eps)
    assert dQ[0] == pytest.approx(fd, rel=1e-5)
    assert net.outlet_flows(np.array([0.5]))[0][0] == 0.0       # below the outfall: nothing


def test_free_outfall_can_carry_its_own_conductivity_for_a_soil_plug():
    seg = Segment(sid=0, kind="channel", L=1.0, w=0.3, D=0.3, z_bed=1.0, n_f=0.4, K_f=864.0)
    net = Network([seg])
    net.add_outlet(0, FreeOutfall(z_out=0.65, L_end=0.2, K=0.148))   # one row of clay before the drop
    assert net.outlet_flows(np.array([1.1]))[0][0] == pytest.approx(0.148 * 0.03 * 0.45 / 0.2)


def test_blocked_outlet_is_zero():
    seg = Segment(sid=0, kind="channel", L=1.0, w=0.3, D=0.3, z_bed=1.0, n_f=0.4, K_f=864.0)
    net = Network([seg])
    net.add_outlet(0, Blocked())
    assert net.outlet_flows(np.array([1.3]))[0][0] == 0.0


def test_net_inflow_assembly_is_antisymmetric():
    net = two()
    h = np.array([0.25, 0.05])
    net_in = net.net_link_inflow(h)
    assert net_in[0] == pytest.approx(-net_in[1])
    assert net_in[1] > 0
