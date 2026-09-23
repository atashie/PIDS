"""Backward-Euler / Newton integration of the network ODE: conservation, analytic drain-down,
equalisation, steady states, capping with overflow, binary connectivity, conveyance regime."""
import numpy as np
import pytest

from pids_network import Segment, Network, FreeOutfall, Blocked, NetworkSolver, channel_chain


def make_single(K=864.0, z_out_drop=0.0, L_end=1.0, n_f=0.4, L=1.0, w=0.3, D=0.3, K_out=None):
    s = Segment(sid=0, kind="channel", L=L, w=w, D=D, z_bed=1.0, n_f=n_f, K_f=K)
    net = Network([s])
    net.add_outlet(0, FreeOutfall(z_out=1.0 - z_out_drop, L_end=L_end, K=K_out))
    return net


def test_analytic_drain_down_to_an_outfall_at_bed_level():
    # dV/dt = -K w (h-z)^2 / L, V = n_f w L (h-z)  ->  1/(h-z) = 1/(h0-z) + K t/(n_f L^2)
    K, n_f, L = 864.0, 0.4, 1.0
    net = make_single(K=K, n_f=n_f, L=L)
    seg = net.segments[0]
    h0 = 0.25
    V0 = np.array([seg.V_of_h(1.0 + h0)])
    solver = NetworkSolver(net)
    t_end = 0.02
    res = solver.run(V0, t_end=t_end, dt=1e-5, inflow=lambda t: np.zeros(1))
    d_end = res.h[-1, 0] - 1.0
    d_exact = 1.0 / (1.0 / h0 + K * t_end / (n_f * L ** 2))
    assert d_end == pytest.approx(d_exact, rel=2e-3)
    # every drop of water left the vessel through the outfall (ledger)
    assert res.outlet_cum[-1].sum() == pytest.approx(V0[0] - res.V[-1, 0], rel=1e-9)
    assert res.ledger.residual_rel() < 1e-9


def test_implicit_step_is_stable_and_conservative_at_large_dt():
    net = make_single()
    seg = net.segments[0]
    V0 = np.array([seg.V_max])
    res = NetworkSolver(net).run(V0, t_end=0.5, dt=0.05, inflow=lambda t: np.zeros(1))
    assert np.all(np.diff(res.V[:, 0]) <= 1e-12)          # monotone drain-down, no oscillation
    assert res.V[-1, 0] >= 0.0
    assert res.ledger.residual_rel() < 1e-9


def test_two_segments_equalise_and_conserve_volume():
    a = Segment(sid=0, kind="channel", L=1.0, w=0.3, D=0.3, z_bed=0.0, n_f=0.4, K_f=864.0)
    b = Segment(sid=1, kind="channel", L=1.0, w=0.3, D=0.3, z_bed=0.0, n_f=0.4, K_f=864.0)
    net = Network([a, b]); net.connect(0, 1)
    V0 = np.array([a.V_of_h(0.25), b.V_of_h(0.05)])
    res = NetworkSolver(net).run(V0, t_end=0.05, dt=1e-4, inflow=lambda t: np.zeros(2))
    assert res.V.sum(axis=1) == pytest.approx(V0.sum(), rel=1e-12)
    assert res.h[-1, 0] == pytest.approx(res.h[-1, 1], abs=1e-6)
    assert res.h[-1, 0] == pytest.approx(0.15, abs=1e-6)
    dh = res.h[:, 0] - res.h[:, 1]
    assert np.all(np.diff(dh) <= 1e-12) and dh[-1] >= 0.0    # monotone approach, no overshoot


def test_equalisation_rate_matches_linearised_exponential():
    # near-equal levels: d(dh)/dt = -2 K A_w/(n_f w L^2) dh with A_w ~ w * dbar  ->  rate 2 K dbar/(n_f L^2)
    K, n_f, L, dbar = 864.0, 0.4, 1.0, 0.2
    a = Segment(sid=0, kind="channel", L=L, w=0.3, D=0.3, z_bed=0.0, n_f=n_f, K_f=K)
    b = Segment(sid=1, kind="channel", L=L, w=0.3, D=0.3, z_bed=0.0, n_f=n_f, K_f=K)
    net = Network([a, b]); net.connect(0, 1)
    eps = 1e-3
    V0 = np.array([a.V_of_h(dbar + eps), b.V_of_h(dbar - eps)])
    rate = 2 * K * dbar / (n_f * L ** 2)
    t_end = 1.0 / rate
    res = NetworkSolver(net).run(V0, t_end=t_end, dt=t_end / 4000, inflow=lambda t: np.zeros(2))
    dh_end = res.h[-1, 0] - res.h[-1, 1]
    assert dh_end == pytest.approx(2 * eps * np.exp(-1.0), rel=2e-2)


def test_steady_state_with_constant_inflow_and_outfall():
    # steady: K w d (d)/L_end = I  with z_out = z_bed -> d = sqrt(I L_end/(K w))
    K, w, L_end, I = 864.0, 0.3, 1.0, 0.5
    net = make_single(K=K, w=w, L_end=L_end)
    res = NetworkSolver(net).run(np.zeros(1), t_end=0.5, dt=1e-3, inflow=lambda t: np.array([I]))
    d = res.h[-1, 0] - 1.0
    assert d == pytest.approx(np.sqrt(I * L_end / (K * w)), rel=1e-3)
    assert res.outlet_rate[-1].sum() == pytest.approx(I, rel=1e-3)
    assert res.ledger.residual_rel() < 1e-9


def test_flat_chain_steady_state_satisfies_the_discrete_dupuit_identity():
    # chain on a flat bed, inflow I at the head, outfall at the toe: at steady state every link
    # carries I, so K w d_i (h_i - h_{i+1})/L = I  (upwind area = upstream depth)
    n, L, w, K, I = 6, 0.5, 0.3, 864.0, 0.3
    segs = channel_chain(n=n, L=L, w=w, D=0.5, z_bed_head=0.0, slope=0.0, n_f=0.4, K_f=K)
    net = Network(segs)
    for i in range(n - 1):
        net.connect(i, i + 1)
    net.add_outlet(n - 1, FreeOutfall(z_out=0.0, L_end=L))
    inflow = lambda t: np.array([I] + [0.0] * (n - 1))
    res = NetworkSolver(net).run(np.zeros(n), t_end=2.0, dt=2e-3, inflow=inflow)
    h = res.h[-1]
    assert np.all(np.diff(h) < 0)                              # head falls toward the toe
    for i in range(n - 1):
        q = K * w * h[i] * (h[i] - h[i + 1]) / L
        assert q == pytest.approx(I, rel=2e-3)
    assert res.outlet_rate[-1].sum() == pytest.approx(I, rel=2e-3)


def test_capping_books_overflow_and_keeps_the_ledger_closed():
    # inflow far above what the outfall can pass: the segment fills to V_max, the excess is overflow
    net = make_single(K=8.64, L_end=1.0)                       # weak fill: outfall capacity is small
    seg = net.segments[0]
    I = 5.0
    res = NetworkSolver(net).run(np.zeros(1), t_end=0.2, dt=1e-3, inflow=lambda t: np.array([I]))
    assert res.V[-1, 0] == pytest.approx(seg.V_max)
    assert res.overflow_cum[-1, 0] > 0
    q_out_full = 8.64 * seg.wetted_area(1.3) * 0.3 / 1.0
    assert res.overflow_rate[-1, 0] == pytest.approx(I - q_out_full, rel=1e-6)
    assert res.ledger.residual_rel() < 1e-9


def test_blocked_outlet_is_pure_storage_up_to_capacity():
    # E1 analog: with the outlet blocked the trench takes exactly its air volume, then overflows
    s = Segment(sid=0, kind="channel", L=3.8, w=0.25, D=0.3125, z_bed=0.0, n_f=0.371, K_f=864.0)
    net = Network([s]); net.add_outlet(0, Blocked())
    I = 1.0
    res = NetworkSolver(net).run(np.zeros(1), t_end=0.3, dt=1e-3, inflow=lambda t: np.array([I]))
    assert res.V[-1, 0] == pytest.approx(s.V_max)
    assert res.overflow_cum[-1, 0] == pytest.approx(I * 0.3 - s.V_max, rel=1e-6)
    assert res.outlet_cum[-1].sum() == 0.0


def test_one_soil_row_before_the_outfall_kills_delivery_by_orders_of_magnitude():
    # fo9 analog (binary connectivity): the same chain with the last link through clay
    I = 0.5
    def run(K_plug):
        segs = channel_chain(n=5, L=0.2, w=0.25, D=0.3125, z_bed_head=0.0, slope=0.0, n_f=0.371, K_f=864.0)
        net = Network(segs)
        for i in range(4):
            net.connect(i, i + 1)
        net.add_outlet(4, FreeOutfall(z_out=-0.35, L_end=0.2, K=K_plug))
        return NetworkSolver(net).run(np.zeros(5), t_end=0.3, dt=1e-3,
                                      inflow=lambda t: np.full(5, I / 5)).outlet_cum[-1].sum()
    r_sat = run(0.148) / run(864.0)                 # saturated clay plug (K_s only)
    r_unsat = run(0.148 * 0.025) / run(864.0)       # clay plug at its antecedent k_r (~0.025 at psi -0.5 m)
    assert r_sat < 0.1 and r_unsat < 0.005          # fo9 banked 0.002x: the plug's k_r is what makes it binary
    assert r_unsat < r_sat


def test_delivery_increases_monotonically_with_fill_conductivity():
    # A2 analog (conveyance regime): fixed supply, outfall delivery rises with K_f
    I = 0.5
    def cq(K):
        segs = channel_chain(n=5, L=0.2, w=0.25, D=0.3125, z_bed_head=0.0, slope=0.0, n_f=0.371, K_f=K)
        net = Network(segs)
        for i in range(4):
            net.connect(i, i + 1)
        net.add_outlet(4, FreeOutfall(z_out=-0.02, L_end=0.2))
        return NetworkSolver(net).run(np.zeros(5), t_end=0.1, dt=5e-4,
                                      inflow=lambda t: np.full(5, I / 5)).outlet_cum[-1].sum()
    vals = [cq(K) for K in (8.64, 86.4, 864.0, 8640.0)]
    assert all(b > a for a, b in zip(vals, vals[1:]))


def test_external_exchange_rate_is_booked_and_capped_by_availability():
    seg = Segment(sid=0, kind="channel", L=1.0, w=0.3, D=0.3, z_bed=1.0, n_f=0.4, K_f=864.0)
    net = Network([seg]); net.add_outlet(0, Blocked())
    V0 = np.array([seg.V_max])                                 # 0.036 m3
    E = 0.2                                                    # m3/d leaving through the walls
    res = NetworkSolver(net).run(V0, t_end=0.1, dt=1e-3, inflow=lambda t: np.zeros(1),
                                 exchange=lambda t, h: np.array([E]))
    assert res.exchange_cum[-1, 0] == pytest.approx(E * 0.1, rel=1e-9)   # 0.02 < 0.036: uncapped
    assert res.ledger.residual_rel() < 1e-9
    res2 = NetworkSolver(net).run(V0, t_end=0.5, dt=1e-3, inflow=lambda t: np.zeros(1),
                                  exchange=lambda t, h: np.array([E]))
    assert res2.V[-1, 0] == pytest.approx(0.0, abs=1e-12)
    assert res2.exchange_cum[-1, 0] == pytest.approx(V0[0], rel=1e-9)  # only what was there left
    assert res2.ledger.residual_rel() < 1e-9
