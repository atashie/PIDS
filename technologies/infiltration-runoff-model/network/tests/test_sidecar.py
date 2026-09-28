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


# ---------------------------------------------------------------------------
# W4a review response (2026-09-27; findings 1-4 of validation/sanity/W4a_critical_review__2026-09-26.md):
# one clock, the schedule snapped to forcing switches, the spill after the drain, the rejection ladder,
# the chunk rule on the extrapolated inflow.
def _pit(quantum=None, rain=lambda t: 2.0, t_end=0.5, adaptive=0.3, switch_times=None, extrapolate=False, beta=0.0,
         policy=None, blocked=True, K_out=8640.0, host_cls=MockHost):
    """Three rows: 0 = upslope (routes into the sump), 1 = the lined sump, 2 = the spill target."""
    host = host_cls(nx=1, ny=3, dx=1.0, dy=1.0, f_inf=np.zeros((3, 1)), s_cap=np.full((3, 1), 0.2), sump_cells=[(1, 0)],
                    d_s=np.inf, psi_kernel=-1.0, route_to={(0, 0): (1, 0)}, quantum=quantum)
    seg = Segment(sid=0, kind="channel", L=1.0, w=0.3, D=0.3, z_bed=0.0, n_f=0.4, K_f=864.0)
    net = Network([seg]); net.add_outlet(0, Blocked() if blocked else FreeOutfall(z_out=0.0, L_end=1.0, K=K_out))
    c = Coupler(host, net, seg_sump_cells={0: [(1, 0)]}, seg_kernel_cells={0: [(1, 0)]}, z_rim={0: 0.3},
                dt_h=1 / 144, spill_to={(1, 0): (2, 0)}, d_s=0.05, adaptive_ratio=adaptive, switch_times=switch_times,
                drain_q_hat_weight=beta, drain_policy=policy, chunk_rule_extrapolate=extrapolate)
    res = c.run(t_end=t_end, rain=rain)
    return res, host, net


def test_one_clock_no_false_capture_with_a_quantizing_host():
    # W4a H3b: adaptive chunk lengths the host rounded to its base unit while the coupler kept the float, so
    # captured = (spill - rain)(dt_host - dt_coupler) area alternated in sign and fed a 48 mL "return" (finding 2).
    # The host now quantizes the ONE chunk length: exact zero return, no negative network inflow, equal clocks.
    res, host, net = _pit(quantum=1e-6, rain=lambda t: 2.0 + 0.7 * np.sin(37 * t), t_end=0.5)
    assert res.ledger["return"] == 0.0
    assert np.all(res.network_inflow >= 0.0)
    assert host.t == res.times[-1] == res.ledger["t_end"]
    assert all(abs(round(dt / 1e-6) * 1e-6 - dt) < 1e-12 for dt in np.diff(res.times))
    assert res.ledger["resid"] / res.ledger["rain"] < 1e-10
    with pytest.raises(ValueError):                                   # the contract the coupler now honours
        host.run_chunk(1 / 144, np.zeros((3, 1)), np.zeros((3, 1)))


def test_schedule_snaps_to_forcing_switches_and_the_forcing_is_exact():
    # W4a H3b ran its storm 8 min long: an adaptive chunk straddled the rain switch with rain held on (finding 3)
    rain = lambda t: 0.5 if t < 0.25 - 1e-12 else 0.0
    nominal = 0.5 * 0.25 * 3 * 1.0
    r0, h0, _ = _pit(quantum=1e-6, rain=rain, t_end=0.375)
    r1, h1, _ = _pit(quantum=1e-6, rain=rain, t_end=0.375, switch_times=[0.25])
    assert r0.ledger["rain"] > nominal + 1e-9                          # the unsnapped schedule over-delivers
    assert np.any(np.abs(r1.times - 0.25) < 1e-12)                     # a chunk boundary sits on the switch
    assert r1.ledger["rain"] == pytest.approx(nominal, abs=1e-12)
    assert r1.times[-1] == pytest.approx(0.375, abs=1e-12)


def test_spill_is_what_the_drain_leaves_above_the_rim():
    # the drain (network share) and the spill (neighbour share) come out of the same pond: the spill is the
    # remainder above the rim AFTER the drain, so drain + spill never exceeds the pond plus its arrivals
    def run(pond0, blocked):
        host = MockHost(nx=1, ny=3, dx=1.0, dy=1.0, f_inf=np.zeros((3, 1)), s_cap=np.full((3, 1), 0.2), sump_cells=[(1, 0)],
                        d_s=np.inf, psi_kernel=-1.0, route_to={})
        host.pond[1, 0] = pond0
        seg = Segment(sid=0, kind="channel", L=1.0, w=0.3, D=0.3, z_bed=0.0, n_f=0.4, K_f=864.0)
        net = Network([seg]); net.add_outlet(0, Blocked() if blocked else FreeOutfall(z_out=0.0, L_end=1.0, K=8640.0))
        c = Coupler(host, net, seg_sump_cells={0: [(1, 0)]}, seg_kernel_cells={0: [(1, 0)]}, z_rim={0: 0.3},
                    dt_h=1 / 144, spill_to={(1, 0): (2, 0)}, d_s=0.05)
        res = c.run(t_end=1 / 144, rain=lambda t: 0.0)
        return res, host, seg
    res, host, seg = run(0.08, blocked=False)          # the drain takes V_max (the outlet passes nothing at h = 0); the rest stays below the rim
    assert res.ledger["spill"] == 0.0 and host.pond[2, 0] == 0.0
    assert res.ledger["pending"] == pytest.approx(seg.V_max)
    assert host.pond[1, 0] == pytest.approx(0.08 - seg.V_max / host.area)
    res, host, seg = run(0.10, blocked=True)           # capacity V_max: the drain takes V_max, the spill the rest above the rim
    assert res.ledger["pending"] == pytest.approx(seg.V_max)
    assert res.ledger["spill"] == pytest.approx((0.10 - seg.V_max / host.area - 0.05) * host.area)
    assert host.pond[1, 0] == pytest.approx(0.05)      # the sump keeps its rim depth, no more, no less


class TrippingMockHost(MockHost):
    """A mock whose sump top cell 'collapses' (reads -1e6 m) when a chunk's negative top flux asked for more
    than the pond could give -- the ParFlow behaviour H5 measured (an EvapTrans sink is unconditional)."""
    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self._collapsed = np.zeros((self.ny, self.nx), bool)
        self.n_collapsed = 0

    def run_chunk(self, dt, top_flux, sub_source):
        req = np.maximum(-np.asarray(top_flux, float), 0.0) * dt * self.area
        super().run_chunk(dt, top_flux, sub_source)
        self._collapsed = self.removed < req - 1e-15
        self.n_collapsed += int(self._collapsed.sum())

    def top_pressure(self, cells):
        return np.array([-1e6 if self._collapsed[c] else self.pond[c] for c in cells])

    def snapshot(self):
        s = super().snapshot(); s["collapsed"] = self._collapsed.copy(); return s

    def restore(self, snap):
        super().restore(snap); self._collapsed = snap["collapsed"]


def test_drain_policy_rejects_an_over_draw_and_reruns_down_the_ladder():
    # the W3 rule (beta = 1) over-draws the chunk after rain-off: Q_hat from the last rain chunk is applied to a
    # sump that no longer receives it. Without the policy the collapse is silently accepted; with it the chunk is
    # rejected, rerun at half the Q_hat share, then pond-only -- and nothing but surface water reaches the network.
    # (a rising rain: with steady rain the W3 rule consumes the mock's pond exactly, the dry-out rule zeroes Q_hat
    # on alternate chunks, and whether the rain-off chunk over-draws depends on parity)
    rain = lambda t: 2.0 + 20.0 * t if t < 0.1 - 1e-12 else 0.0
    r0, h0, _ = _pit(quantum=1e-6, rain=rain, t_end=0.2, beta=1.0, blocked=False, switch_times=[0.1],
                     host_cls=TrippingMockHost)
    assert h0.n_collapsed >= 1 and r0.ledger["rejected"] == 0          # the failure mode exists and goes unnoticed
    r1, h1, _ = _pit(quantum=1e-6, rain=rain, t_end=0.2, beta=1.0, blocked=False, switch_times=[0.1],
                     host_cls=TrippingMockHost, policy=dict(p_trip=-10.0, scales=(1.0, 0.5, 0.0)))
    assert r1.ledger["rejected"] >= 1 and r1.ledger["trips_accepted"] == 0 and r1.ledger["over_pond_on_trip"] == 0.0
    assert h1.n_collapsed == r1.ledger["rejected"]                      # every rejected attempt collapsed; no accepted one did
    assert np.all(r1.network_inflow >= 0.0)
    water_in = r1.ledger["rain"] * 2 / 3                                # rain on the upslope cell + the sump (2 of 3 cells)
    assert r1.ledger["dS_network"] + r1.ledger["Q_outlet"] + r1.ledger["pending"] == pytest.approx(water_in, rel=1e-9)
    assert r1.ledger["resid"] / r1.ledger["rain"] < 1e-10
    # the pond-only rule (beta = 0) never over-draws on this host: no rejection needed
    r2, h2, _ = _pit(quantum=1e-6, rain=rain, t_end=0.2, beta=0.0, blocked=False, switch_times=[0.1],
                     host_cls=TrippingMockHost, policy=dict(p_trip=-10.0, scales=(1.0, 0.5, 0.0)))
    assert h2.n_collapsed == 0 and r2.ledger["rejected"] == 0


def test_chunk_rule_on_the_extrapolated_inflow_holds_the_bound_on_a_rise():
    # H3b's pond peaked 0.33 mm above rim + 0.3 d_s: the previous chunk's measured inflow is not a bound on a
    # rising one (review finding 1). Extrapolating from the last two chunks (never below the last) is.
    rain = lambda t: 0.5 + 40.0 * t
    r0, h0, _ = _pit(quantum=1e-6, rain=rain, t_end=0.2, extrapolate=False)
    r1, h1, _ = _pit(quantum=1e-6, rain=rain, t_end=0.2, extrapolate=True)
    over0 = r0.pond_sump.max() / h0.area - 0.05
    over1 = r1.pond_sump.max() / h1.area - 0.05
    assert over0 > 0.3 * 0.05 + 1e-6                                    # the measured-inflow rule overshoots on a rise
    assert over1 <= 0.3 * 0.05 + 2e-5                                   # the extrapolated rule holds it (quantization aside)
    assert r1.ledger["resid"] / r1.ledger["rain"] < 1e-10
    # C2' (prereg §8.4): the margin m makes the bound literal -- the excess sits at ratio d_s / (1 + m)
    host = MockHost(nx=1, ny=3, dx=1.0, dy=1.0, f_inf=np.zeros((3, 1)), s_cap=np.full((3, 1), 0.2), sump_cells=[(1, 0)],
                    d_s=np.inf, psi_kernel=-1.0, route_to={(0, 0): (1, 0)}, quantum=1e-6)
    seg = Segment(sid=0, kind="channel", L=1.0, w=0.3, D=0.3, z_bed=0.0, n_f=0.4, K_f=864.0)
    net = Network([seg]); net.add_outlet(0, Blocked())
    c = Coupler(host, net, seg_sump_cells={0: [(1, 0)]}, seg_kernel_cells={0: [(1, 0)]}, z_rim={0: 0.3}, dt_h=1 / 144,
                spill_to={(1, 0): (2, 0)}, d_s=0.05, adaptive_ratio=0.3, chunk_rule_extrapolate=True, chunk_rule_margin=0.05)
    r2 = c.run(t_end=0.2, rain=rain)
    over2 = r2.pond_sump.max() / host.area - 0.05
    assert over2 <= 0.3 * 0.05 / 1.05 + 2e-5 and over2 > 0.3 * 0.05 / 1.05 - 5e-4
    assert len(r2.times) > len(r1.times)                                # at the price of more chunks


def test_switch_times_and_t_end_must_lie_on_the_host_clock():
    # confirmation review (2026-09-28) finding 5: clipping at a switch and then rounding to the nearest quantum
    # would step across a switch that is not itself on the clock (0.0250004 d -> a chunk 0.025000..0.025001 with
    # rain still on); the coupler refuses such inputs instead of silently crossing the event
    with pytest.raises(ValueError):
        _pit(quantum=1e-6, rain=lambda t: 0.5, t_end=0.05, switch_times=[0.0250004])
    with pytest.raises(ValueError):
        _pit(quantum=1e-6, rain=lambda t: 0.5, t_end=0.0500004)
    res, host, _ = _pit(quantum=1e-6, rain=lambda t: 0.5 if t < 0.025 - 1e-12 else 0.0, t_end=0.05, switch_times=[0.025])
    assert res.ledger["rain"] == pytest.approx(0.5 * 0.025 * 3 * host.area, abs=1e-12)
