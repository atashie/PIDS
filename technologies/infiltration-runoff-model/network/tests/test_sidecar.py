"""W3 (Mac part) sidecar gates: kernel, chunk rule, two-cell round trip on the mock host, Δt_h-halving,
exchange in the loop (pre-registration docs/plans/2026-09-23-W3-sidecar-core-prereg.md §2)."""
import numpy as np
import pytest

from pids_network import Segment, Network, FreeOutfall, Blocked
from pids_network.sidecar.kernel import Kernel, drain_limit
from pids_network.sidecar.chunking import chunk_length
from pids_network.sidecar.host import MockHost
from pids_network.sidecar.coupler import Coupler
from pids_network.exchange.vg import VanGenuchten


# ---------------------------------------------------------------------------
def test_kernel_weights_normalized_and_total_mesh_independent():
    # rho = max(DX, 2 r_w) shrinks with DX by design: the TOTAL is exact at any DX; the footprint is the
    # analytic band 2 rho L + pi rho^2 up to cell quantization
    for dx in (1.0, 0.5):
        k = Kernel(nx=int(10 / dx), ny=int(10 / dx), dx=dx, dy=dx)
        rho = max(dx, 2 * 0.15)
        cells, w = k.cells_for_segment(x0=5.0, y0=2.0, x1=5.0, y1=8.0, rho=rho)
        assert w.sum() == pytest.approx(1.0)
        field = k.distribute([2.0], [(cells, w)])
        assert field.sum() == pytest.approx(2.0)
        band = 2 * rho * 6.0 + np.pi * rho ** 2
        assert abs(cells.shape[0] * dx * dx / band - 1) < 0.15


def test_drain_limit_caps_at_available_water():
    sink = np.array([1.0, 0.2])          # m3/d requested from each cell
    avail = np.array([0.01, 1.0])        # m3 drainable over the chunk
    out = drain_limit(sink, avail, dt=0.1)
    assert out[0] == pytest.approx(0.1) and out[1] == pytest.approx(0.2)


def test_chunk_rule():
    # q_in,max 1.2 m/d, d_s 0.05 -> 0.0125 d ; network response 0.02 d ; dt_max 1/24
    assert chunk_length(q_in_max=1.2, d_s=0.05, t_response=0.02, dt_max=1 / 24) == pytest.approx(0.0125)
    assert chunk_length(q_in_max=0.0, d_s=0.05, t_response=0.02, dt_max=1 / 24) == pytest.approx(0.02)
    assert chunk_length(q_in_max=0.0, d_s=0.05, t_response=1.0, dt_max=1 / 24) == pytest.approx(1 / 24)


# ---------------------------------------------------------------------------
def _toy(K_out=8.64, dt_h=1 / 144, rain=0.5, t_end=0.375, with_submodel=False, blocked=False):
    """Two columns: 0 = upslope (infiltrating loam-ish bucket), 1 = lined sump. One channel segment
    under the sump with a weak outfall (fills, overflows, returns)."""
    host = MockHost(nx=1, ny=2, dx=1.0, dy=1.0, f_inf=np.array([[0.05], [0.0]]),     # m/d capacity
                    s_cap=np.array([[0.2], [0.2]]), sump_cells=[(1, 0)], d_s=0.05, psi_kernel=-1.0)
    seg = Segment(sid=0, kind="channel", L=1.0, w=0.3, D=0.3, z_bed=0.0, n_f=0.4, K_f=864.0)
    net = Network([seg])
    net.add_outlet(0, Blocked() if blocked else FreeOutfall(z_out=0.0, L_end=1.0, K=K_out))
    sub = None
    if with_submodel:
        soil = VanGenuchten(theta_r=0.078, theta_s=0.43, alpha=3.6, n=1.56, Ks=0.25, h_s=-0.02)
        sub = {"soil": soil, "n": 32, "r_out": 0.5}
    c = Coupler(host, net, seg_sump_cells={0: [(1, 0)]}, seg_kernel_cells={0: [(1, 0), (0, 0)]},
                z_rim={0: 0.3}, submodel=sub, dt_h=dt_h)
    # rain off at 0.25 d = 12/48 = 24/96 = 48/192 chunks: the storm end lands on a chunk boundary at every
    # dt_h in the halving test, so refinement differences are the coupling lag, not rain sampling
    res = c.run(t_end=t_end, rain=lambda t: rain if t < 0.25 - 1e-12 else 0.0)
    return res, host, net


def test_two_cell_round_trip_closes_and_orders_events():
    res, host, net = _toy()
    L = res.ledger
    assert L["resid"] / L["rain"] < 1e-10
    for k in ("dS_host", "dS_pond", "dS_network", "runoff_out", "Q_outlet", "return"):
        assert L[k] >= -1e-12, k
    assert L["Q_outlet"] > 0 and L["runoff_out"] > 0
    t_full = res.first_time(res.network_full)
    t_run = res.first_time(res.runoff_rate > 0)
    assert t_full <= t_run                             # the network fills BEFORE the sump overtops
    assert np.all(res.pond_sump >= -1e-12)
    assert res.pond_sump.max() == pytest.approx(0.05 * host.area)        # overtops at the rim d_s
    # with the drain capped at the network's remaining capacity + outlet rate there is no
    # capture -> overflow -> return circulation: the full, outlet-limited network leaves the water
    # in the sump and the host overtops it (plan §3.4); the return path is reserved for within-chunk overflow
    assert L["return"] == 0.0


def test_blocked_outlet_stores_exactly_the_air_volume_then_returns():
    res, host, net = _toy(blocked=True)
    assert res.ledger["dS_network"] == pytest.approx(net.segments[0].V_max, rel=1e-9)
    assert res.ledger["resid"] / res.ledger["rain"] < 1e-10


def test_dt_h_halving_converges_first_order():
    outs = []
    for dt in (1 / 48, 1 / 96, 1 / 192):
        res, _, _ = _toy(dt_h=dt)
        outs.append((res.ledger["Q_outlet"], res.ledger["runoff_out"]))
    d1 = abs(outs[1][0] - outs[0][0]) + abs(outs[1][1] - outs[0][1])
    d2 = abs(outs[2][0] - outs[1][0]) + abs(outs[2][1] - outs[1][1])
    assert d2 / d1 < 0.65 and d2 / d1 > 0.25


def test_exchange_in_loop_books_host_source_and_closes():
    res, host, net = _toy(with_submodel=True, K_out=0.864)
    L = res.ledger
    assert L["resid"] / L["rain"] < 1e-8
    assert L["exchange"] > 0                                   # fill -> dry loam: water left the network
    assert host.source_total == pytest.approx(L["exchange"], rel=1e-8)   # and arrived in the host
    assert np.isfinite(res.submodel_closure) and res.submodel_closure < 1e-6


def test_sidecar_spill_equals_host_overtop_up_to_the_lag():
    # plan §3.4 rev. 3.1: a kinematic pit never overtops; the coupler moves the pond above the rim to the
    # neighbour one chunk late. On the mock host the two mechanisms must deliver the same water (lag aside).
    from pids_network.sidecar.host import MockHost
    from pids_network.sidecar.coupler import Coupler
    from pids_network import Segment, Network, Blocked

    def run(spill):
        # 3 rows: 0 = upslope (routes into the sump), 1 = sump, 2 = the spill target (a plain cell that keeps its pond)
        host = MockHost(nx=1, ny=3, dx=1.0, dy=1.0, f_inf=np.array([[0.05], [0.0], [0.0]]),
                        s_cap=np.array([[0.2], [0.2], [0.2]]), sump_cells=[(1, 0)],
                        d_s=(np.inf if spill else 0.05), psi_kernel=-1.0, route_to={(0, 0): (1, 0)})
        seg = Segment(sid=0, kind="channel", L=1.0, w=0.3, D=0.3, z_bed=0.0, n_f=0.4, K_f=864.0)
        net = Network([seg]); net.add_outlet(0, Blocked())
        c = Coupler(host, net, seg_sump_cells={0: [(1, 0)]}, seg_kernel_cells={0: [(1, 0)]}, z_rim={0: 0.3}, dt_h=1 / 144,
                    spill_to={(1, 0): (2, 0)} if spill else None, d_s=0.05 if spill else None)
        res = c.run(t_end=0.3, rain=lambda t: 0.5 if t < 0.25 else 0.0)
        return res, host

    r0, h0 = run(spill=False)
    r1, h1 = run(spill=True)
    assert r0.ledger["resid"] / r0.ledger["rain"] < 1e-10 and r1.ledger["resid"] / r1.ledger["rain"] < 1e-10
    assert r0.ledger["dS_network"] == pytest.approx(r1.ledger["dS_network"])                  # both fill the segment
    delivered0 = h0.runoff_out                                                              # the host's own overtop
    delivered1 = h1.pond[2, 0] * h1.area - 0.5 * 0.25 * h1.area                             # the target's pond minus its own rain
    assert r1.ledger["spill"] == pytest.approx(delivered1)
    assert abs(delivered1 - delivered0) <= 1.5 * 0.5 * (1 / 144) * h1.area + 1e-12          # one chunk of rain of lag
    assert h1.pond[1, 0] <= 0.05 + 0.5 * (1 / 144) + 1e-12                                   # never beyond rim + one chunk
    assert r1.ledger["spill"] > 0.0


def test_adaptive_chunk_rule_bounds_the_sump_overshoot():
    # plan §3.4 (rev. 3 R3-2): dt <= ratio * d_s / q_in,max from the previous chunk's measured inflow, so the pond
    # above the rim at a chunk end stays at ratio * d_s (steady inflow) instead of one fixed chunk's inflow
    from pids_network.sidecar.host import MockHost
    from pids_network.sidecar.coupler import Coupler
    from pids_network import Segment, Network, Blocked

    def run(adaptive):
        host = MockHost(nx=1, ny=3, dx=1.0, dy=1.0, f_inf=np.array([[0.0], [0.0], [0.0]]),
                        s_cap=np.array([[0.2], [0.2], [0.2]]), sump_cells=[(1, 0)], d_s=np.inf, psi_kernel=-1.0,
                        route_to={(0, 0): (1, 0)})
        seg = Segment(sid=0, kind="channel", L=1.0, w=0.3, D=0.3, z_bed=0.0, n_f=0.4, K_f=864.0)
        net = Network([seg]); net.add_outlet(0, Blocked())
        c = Coupler(host, net, seg_sump_cells={0: [(1, 0)]}, seg_kernel_cells={0: [(1, 0)]}, z_rim={0: 0.3},
                    dt_h=1 / 144, spill_to={(1, 0): (2, 0)}, d_s=0.05, adaptive_ratio=0.3 if adaptive else None)
        res = c.run(t_end=0.5, rain=lambda t: 2.0)            # 2 m/d on two cells -> 4 m/d into the sump
        return res, host

    r0, h0 = run(False)
    r1, h1 = run(True)
    assert r0.pond_sump.max() / h0.area > 0.05 + 0.3 * 0.05 + 0.005     # 10-min chunks: 4/144 = 0.028 m per chunk over the rim
    assert r1.pond_sump.max() / h1.area <= 0.05 + 0.3 * 0.05 + 1e-9       # adaptive: at most 0.3 d_s over the rim
    assert len(r1.times) > len(r0.times)                                 # shorter chunks were taken
    assert r1.ledger["resid"] / r1.ledger["rain"] < 1e-10
