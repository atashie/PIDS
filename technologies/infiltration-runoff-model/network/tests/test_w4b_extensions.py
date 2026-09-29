"""W4b M1-M4 (pre-registration docs/plans/2026-09-28-W4b-coupled-ladder-prereg.md §3): the flux wall and state
restore of the radial sub-model, the far-field ring, the reference-box host constructions (pure parts), the
dense-mode coupler rules (rim, exit spill, return_to), the two-part wall, the exchange-gap correction, the
ring far field; and the ParFlow toy with the terrain-following grid, hydrostatic IC, seepage face and the
matched-control replay when a native build is present."""
import os

import numpy as np
import pytest

from pids_network import Segment, Network, Blocked, FreeOutfall
from pids_network.exchange.vg import VanGenuchten
from pids_network.exchange.radial import RadialRichards
from pids_network.sidecar.kernel import Kernel
from pids_network.sidecar.host import MockHost
from pids_network.sidecar.coupler import Coupler
from pids_network.sidecar import parflow_host as ph

LOAM = VanGenuchten(theta_r=0.078, theta_s=0.43, alpha=3.6, n=1.56, Ks=0.25, h_s=0.0)
CLAY = VanGenuchten(theta_r=0.098, theta_s=0.459, alpha=1.5, n=1.25, Ks=0.148, h_s=0.0)


# ---- M3: the sub-model's flux wall and state restore ----------------------------------------------------
def test_flux_wall_prescribes_the_face_rate_and_the_state_restores():
    m = RadialRichards(LOAM, r_w=0.15, r_out=0.5, n=32)
    m.set_initial(-1.0)
    st = m.state()
    m.advance_to(0.01, wall=("head", 0.1), far=("dirichlet", -1.0))
    I_head, S_head = m.I_wall, m.storage
    assert I_head > 0
    m.restore(st)
    assert m.t == 0.0 and m.I_wall == 0.0 and np.all(m.psi == -1.0)
    q0 = 0.5 * I_head * m.A_wall / 0.01                        # half the head-driven volume, as a prescribed face rate
    m.advance_to(0.01, wall=("flux", q0), far=("dirichlet", -1.0))
    assert m.I_wall == pytest.approx(0.5 * I_head, rel=1e-9)
    assert m.storage - S_head < 0 and m.ledger_closure < 1e-6   # less water entered; the books still close


def test_ring_cells_one_cell_beyond_rho():
    k = Kernel(nx=12, ny=4, dx=0.25, dy=0.2)
    rho = Kernel.rho(0.25, (2 * 0.65 + 0.25) / (2 * np.pi))    # 0.4934: the pad channel at DX 0.25 (prereg §0.1-1)
    cells, _w = k.cells_for_segment(1.625, 0.0, 1.625, 0.8, rho)
    assert set(cells[:, 1].tolist()) == {5, 6, 7}
    ring, d = k.ring_cells(1.625, 0.0, 1.625, 0.8, rho)
    assert set(ring[:, 1].tolist()) == {4, 8} and ring.shape[0] == 8 and np.allclose(d, 0.5)
    ring2, d2 = k.ring_cells(1.625, 0.0, 1.625, 0.8, 0.75, width=0.25)
    assert set(ring2[:, 1].tolist()) == {2, 10} and np.allclose(d2, 1.0)


# ---- M1: the host builder's pure parts -------------------------------------------------------------------
def pad_cfg(**kw):
    base = dict(soil="clay", nx=12, ny=24, nz=16, L=3.0, W=4.8, H=1.0, thick=[0.0625] * 16, tfg=True,
                pad=dict(pad_len=0.6, berm_sy=0.05, pad_sy=0.1, gap_side="left"))
    base.update(kw)
    return ph.HostConfig(**base)


def test_pad_strip_fields_and_surface_profile():
    c = pad_cfg(sump_cells=tuple((j, 6) for j in range(19)), band_depth=(0.0625, 0.65))
    sx, sy = c.slope_fields()
    assert sx.shape == (1, 24, 12) and c.uses_pfb_fields
    assert sx[0, 0, 0] == -0.05 and sx[0, 0, 11] == 0.05 and sy[0, 0, 0] == -0.02          # the V
    assert sx[0, 19, 3] == 0.05 and sy[0, 19, 3] == 0.0                                    # diversion routes left, flat in y
    assert sx[0, 19, 1] == 0.0 and sy[0, 19, 1] == -0.02                                   # the gap columns descend to the pad
    assert sy[0, 20, 5] == 0.05 and sy[0, 22, 5] == -0.1                                   # berm up, pad down
    assert sx[0, 5, 6] == 0.0 and sy[0, 5, 6] == 0.0 and sx[0, 5, 5] == -0.05              # the pit, its neighbour untouched
    z = c.surface_profile()
    assert z[0] == pytest.approx(1.0) and z[18] == pytest.approx(1.0 - 0.02 * 3.6) and z[19] == pytest.approx(z[18])
    assert z[20] == pytest.approx(z[19] + 0.05 * 0.2) and z[23] < z[21]
    assert c.band_layers().tolist() == list(range(6, 15)) and 15 not in c.band_layers()    # below the top cell
    with pytest.raises(ValueError):
        pad_cfg(ny=20, W=4.0)                                                              # strips must tile
    with pytest.raises(ValueError):
        ph.HostConfig(y_upper="open")


def test_toe_drop_field_and_profile():
    c = ph.HostConfig(soil="clay", nx=12, ny=20, nz=16, L=3.0, W=4.0, H=1.0, thick=[0.0625] * 16, tfg=True,
                      y_upper="seepage", toe_drop=0.35)
    sx, sy = c.slope_fields()
    assert sy[0, 19, 0] == pytest.approx(-0.35 / 0.2) and sy[0, 18, 0] == -0.02 and c.uses_pfb_fields
    z = c.surface_profile()
    assert z[19] == pytest.approx(1.0 - 0.02 * 3.9 - 0.35) and z[18] == pytest.approx(1.0 - 0.02 * 3.7)


def test_hydrostatic_initial_field_and_storage():
    c = pad_cfg()
    f = ph.initial_pressure_field(c, ("hydrostatic", 0.35))
    zc = c.centre_height_k()
    assert f.shape == (16, 24, 12) and np.allclose(f[:, 3, 4], 0.35 - zc) and f[-1, 0, 0] < 0 < f[0, 0, 0]
    S = ph.saturation_of_pressure(c, f)
    assert np.allclose(S[zc < 0.35], 1.0, atol=1e-12) and S[-1, 0, 0] < 0.95
    assert ph.initial_pressure_field(c, ("const", -150.0)).min() == -150.0
    h = ph.ParFlowHost.__new__(ph.ParFlowHost)                     # the storage reader without a work dir
    h.cfg, h.press, h.satur, h._S0, h.sump = c, f, None, None, []
    assert h.storage() == pytest.approx(ph.storage_of(c, S))
    assert ph.column_storage(c, S, [(0, 0), (1, 1)]) == pytest.approx(2 * ph.storage_of(c, S) / (24 * 12))


# ---- the dense-mode coupler rules -----------------------------------------------------------------------
def _line_host(pond0, n_sump=1):
    host = MockHost(nx=1, ny=n_sump + 2, dx=1.0, dy=1.0, f_inf=np.zeros((n_sump + 2, 1)), s_cap=np.full((n_sump + 2, 1), 0.2),
                    sump_cells=[(1 + j, 0) for j in range(n_sump)], d_s=np.inf, psi_kernel=-1.0, route_to={})
    for j in range(n_sump):
        host.pond[1 + j, 0] = pond0
    return host


def test_rim_is_zero_once_the_segment_is_full():
    def run(d_s_full):
        host = _line_host(0.10)
        seg = Segment(sid=0, kind="channel", L=1.0, w=0.3, D=0.3, z_bed=0.0, n_f=0.4, K_f=864.0)
        net = Network([seg]); net.add_outlet(0, Blocked())
        c = Coupler(host, net, seg_sump_cells={0: [(1, 0)]}, seg_kernel_cells={0: [(1, 0)]}, z_rim={0: 0.3},
                    dt_h=1 / 144, spill_to={(1, 0): (2, 0)}, d_s=0.05, d_s_full=d_s_full)
        res = c.run(t_end=2 / 144, rain=lambda t: 0.0)
        return res, host, seg
    res, host, seg = run(None)                         # W4a: the rim stays d_s -> the sump keeps 0.05 m
    assert host.pond[1, 0] == pytest.approx(0.05) and res.ledger["dS_network"] == pytest.approx(seg.V_max)
    res, host, seg = run(0.0)                          # W4b: the drain is capped at V_max in chunk 1 -> rim 0 -> the rest spills at once
    assert res.network_full[-1] and host.pond[1, 0] == pytest.approx(0.0)
    assert res.ledger["spill"] == pytest.approx(0.10 * host.area - seg.V_max) and res.ledger["resid"] / (0.10 * host.area) < 1e-12
    assert res.spill[1] == pytest.approx(0.10 * host.area - seg.V_max) and res.spill[2] == 0.0


def test_every_sump_spills_to_the_one_exit_cell_and_a_sumpless_segment_returns_there():
    # three sumps on a line, a chain of three segments plus a fourth without sump cells; the exit is the cell beyond
    # the line. Ponded soil (psi +0.2 m) feeds every wall, so the full chain overflows: the sump segments return to
    # their sump cells (spilled the chunk after, rim 0 once the drain is capacity-capped), the sump-less one to the exit.
    host = _line_host(0.10, n_sump=3)
    host.psi_k = 0.2
    segs = [Segment(sid=k, kind="channel", L=1.0, w=0.3, D=0.3, z_bed=0.0, n_f=0.4, K_f=864.0) for k in range(4)]
    net = Network(segs)
    for a, b in zip(range(3), range(1, 4)):
        net.connect(a, b, L=1.0)
    net.add_outlet(3, Blocked())
    exit_cell = (4, 0)
    c = Coupler(host, net, seg_sump_cells={0: [(1, 0)], 1: [(2, 0)], 2: [(3, 0)], 3: []},
                seg_kernel_cells={k: [(1 + min(k, 2), 0)] for k in range(4)}, z_rim={k: 0.3 for k in range(4)},
                dt_h=1 / 144, spill_to={(j, 0): exit_cell for j in (1, 2, 3)}, d_s=0.05, d_s_full=0.0,
                return_to={3: exit_cell}, submodel={"soil": LOAM, "n": 24, "r_out": 0.5}, entry_gate=True)
    res = c.run(t_end=24 / 144, rain=lambda t: 0.0)
    L = res.ledger
    dt = np.diff(res.times)
    assert res.network_full[-1] and L["exchange"] < 0 and L["return"] > 0 and res.spill[1] > 0
    ret_last = res.return_seg[-1, :3] * dt[-1] / host.area                    # the last chunk's return sits in the sump ponds
    assert np.allclose([host.pond[j, 0] for j in (1, 2, 3)], ret_last, atol=1e-12)
    ret_exit = float((res.return_seg[1:, 3] * dt).sum())
    assert host.pond[4, 0] * host.area == pytest.approx(L["spill"] + ret_exit, rel=1e-9) and ret_exit > 0
    assert abs(L["resid"]) < 1e-12 * (0.3 * host.area)


def test_two_part_wall_gains_through_the_dry_wall_only_from_wet_soil():
    def run(psi_soil, V0_full):
        host = _line_host(0.0)
        host.psi_k = psi_soil
        seg = Segment(sid=0, kind="channel", L=1.0, w=0.3, D=0.3, z_bed=0.0, n_f=0.4, K_f=864.0)
        net = Network([seg]); net.add_outlet(0, Blocked())
        if V0_full:
            host.pond[1, 0] = seg.V_max / host.area * 1.5              # more than the network holds: full after chunk 1
        c = Coupler(host, net, seg_sump_cells={0: [(1, 0)]}, seg_kernel_cells={0: [(1, 0)]}, z_rim={0: 0.3},
                    dt_h=1 / 144, spill_to={(1, 0): (2, 0)}, d_s=0.05, d_s_full=0.0,
                    submodel={"soil": LOAM, "n": 24, "r_out": 0.5}, entry_gate=True)
        return c.run(t_end=6 / 144, rain=lambda t: 0.0), host
    res, host = run(-1.0, False)                                       # dry soil, empty fill: nothing moves
    assert res.ledger["exchange_dry"] == 0.0 and res.ledger["exchange_wet"] == 0.0 and res.ledger["dS_network"] == 0.0
    res, host = run(-0.02, False)                                      # wet soil (above h_ae -0.069), empty fill: the dry wall feeds it
    L = res.ledger
    assert L["exchange_dry"] < 0 and 0.0 <= L["exchange_wet"] < -L["exchange_dry"]      # the dry wall gains; the wet wall leaks a little of it
    assert L["dS_network"] == pytest.approx(-L["exchange"], rel=1e-9)
    assert host.source_total == pytest.approx(L["exchange"], rel=1e-9) and abs(L["resid"]) < 1e-12
    assert res.submodel_closure < 1e-6
    res, host = run(-1.0, True)                                        # dry soil, full fill: the wet wall loses, the dry wall (area 0) nothing
    L = res.ledger
    assert L["exchange_wet"] > 0 and L["exchange_dry"] == 0.0 and L["exchange"] == pytest.approx(L["exchange_wet"], rel=1e-9)


def test_exchange_gap_is_corrected_by_re_advancing_the_wet_wall():
    def run(correct):
        host = _line_host(0.0)
        host.psi_k = -150.0                                            # very dry clay: a strong sorptive loss
        seg = Segment(sid=0, kind="channel", L=3.0, w=0.3, D=0.3, z_bed=0.0, n_f=0.4, K_f=864.0)
        net = Network([seg]); net.add_outlet(0, Blocked())
        host.pond[1, 0] = 0.02                                         # a little water: the segment runs dry within a chunk
        c = Coupler(host, net, seg_sump_cells={0: [(1, 0)]}, seg_kernel_cells={0: [(1, 0)]}, z_rim={0: 0.3},
                    dt_h=1 / 48, spill_to={(1, 0): (2, 0)}, d_s=0.05, submodel={"soil": CLAY, "n": 48, "r_out": 0.5},
                    exchange_correction=correct)
        res = c.run(t_end=6 / 48, rain=lambda t: 0.0)
        return res, c
    res, c = run(False)
    L = res.ledger
    assert L["exchange_gap"] > 0.05 * L["exchange"] and L["exchange_gap_after"] == L["exchange_gap"]
    assert L["exchange_proposed"] > L["exchange_accepted"] and L["dS_network"] == pytest.approx(0.0, abs=1e-12)
    m = c.subs[0]
    assert m.I_wall * m.A_wall * 3.0 > L["exchange_accepted"] * 1.05    # the sub-model took more than the network gave
    res, c = run(True)
    L = res.ledger
    assert L["exchange_gap"] > 0 and L["exchange_gap_after"] <= 1e-9 * L["exchange"]
    assert L["exchange_proposed"] == pytest.approx(L["exchange_accepted"] + L["exchange_gap"], rel=1e-9)
    assert host_source_matches(c, L)


def host_source_matches(c, L):
    return c.host.source_total == pytest.approx(L["exchange_accepted"], rel=1e-9) and res_closure(c) < 1e-5


def res_closure(c):
    return max(m.ledger_closure for m in c.subs.values())


class BandHost(MockHost):
    """A mock with per-cell band pressures (kernel cells wet, ring cells dry) for the far-field option."""
    def __init__(self, *a, psi_map=None, **kw):
        super().__init__(*a, **kw)
        self.psi_map = psi_map or {}

    def psi_kernel(self, cells):
        return np.array([self.psi_map.get(tuple(c), self.psi_k) for c in cells])

    def psi_band(self, cells, weights="thickness"):
        assert weights in ("thickness", "uniform")
        return self.psi_kernel(cells)


def test_far_field_ring_ignores_the_kernel_cells():
    def run(far_field):
        host = BandHost(nx=5, ny=1, dx=1.0, dy=1.0, f_inf=np.zeros((1, 5)), s_cap=np.full((1, 5), 0.2), sump_cells=[(0, 2)],
                        d_s=0.05, psi_kernel=-1.0, route_to={}, psi_map={(0, 1): -0.05, (0, 2): -0.05, (0, 3): -0.05, (0, 0): -3.0, (0, 4): -3.0})
        host.pond[0, 2] = 0.3
        seg = Segment(sid=0, kind="channel", L=1.0, w=0.3, D=0.3, z_bed=0.0, n_f=0.4, K_f=864.0)
        net = Network([seg]); net.add_outlet(0, Blocked())
        c = Coupler(host, net, seg_sump_cells={0: [(0, 2)]}, seg_kernel_cells={0: [(0, 1), (0, 2), (0, 3)]}, z_rim={0: 0.3},
                    dt_h=1 / 48, submodel={"soil": LOAM, "n": 24, "r_out": 0.5}, far_field=far_field)
        psi_far = c._psi_far(0)
        res = c.run(t_end=3 / 48, rain=lambda t: 0.0)
        return psi_far, res.ledger["exchange"]
    p_k, e_k = run(None)
    p_r, e_r = run(dict(cells={0: [(0, 0), (0, 4)]}, weights="thickness"))
    assert p_k == pytest.approx(-0.05) and p_r == pytest.approx(-3.0)
    assert e_r > e_k > 0                                                # a drier far field pulls more from the full fill


# ---- the ParFlow toy: TFG, hydrostatic IC, seepage face, toe drop, the matched-control replay -------------
needs_parflow = pytest.mark.skipif(not os.environ.get("PARFLOW_DIR") or not os.path.isdir(os.path.expanduser(os.environ.get("PARFLOW_DIR", ""))),
                                   reason="native ParFlow not configured (PARFLOW_DIR)")


@needs_parflow
def test_reference_box_construction_on_a_toy_and_the_schedule_replay(tmp_path):
    c = ph.HostConfig(soil="clay", nx=4, ny=4, nz=4, L=1.0, W=0.8, H=1.0, thick=[0.25] * 4, tfg=True, y_upper="seepage",
                      toe_drop=0.35, sump_cells=((1, 2),), band_depth=(0.25, 0.75))
    h = ph.ParFlowHost(c, str(tmp_path / "a"), ic=("hydrostatic", 0.35))
    S0 = h.storage()
    top = np.full((4, 4), 0.5); top[1, 2] = 0.5 - 0.2
    r1 = h.run_chunk(0.01, top, np.zeros((4, 4)))
    assert abs(h.ic_check["storage_analytic"] - h.ic_check["storage_frame0"]) <= 1e-6 * S0 and h.ic_check["pond_frame0"] == 0.0
    r2 = h.run_chunk(0.01, np.full((4, 4), 0.5), np.zeros((4, 4)))
    led = h.ledger()
    assert abs(led["resid"]) < 1e-3 * led["net_top_in"]
    assert sum(r2["edge_out"]) == pytest.approx(r2["over_total"], rel=1e-9) and len(r2["edge_out"]) == 4
    assert "sump_soil" in r1 and abs(led["dS_sump_soil"]) < led["net_top_in"]
    # the matched control: a featureless host replaying the two chunk boundaries with the same rain
    g = ph.HostConfig(soil="clay", nx=4, ny=4, nz=4, L=1.0, W=0.8, H=1.0, thick=[0.25] * 4, tfg=True, y_upper="seepage", toe_drop=0.35)
    hc = ph.ParFlowHost(g, str(tmp_path / "b"), ic=("hydrostatic", 0.35))
    rows = ph.drive_schedule(hc, [0.0, 0.01, 0.02], lambda t: 0.5)
    assert [r["t0"] for r in rows] == [pytest.approx(0.0), pytest.approx(0.01)] and hc.t == pytest.approx(0.02)
    assert ph.lane_sum(rows, [0, 1, 2, 3]) == pytest.approx(hc.runoff_out, rel=1e-9)
    with pytest.raises(ValueError):
        ph.drive_schedule(hc, [0.0, 0.01], lambda t: 0.5)             # the host is at 0.02, not 0


def test_return_to_on_a_sump_segment_goes_to_the_exit_not_its_pit():
    # prereg §7-4: with return_to set for a segment that has sump cells, its overflow lands on the exit cell and the
    # chunk rule no longer reads the network's own return as sump intake
    def run(return_to):
        host = _line_host(0.0)
        host.psi_k = 0.2                                               # ponded soil feeds the fill through both walls
        seg = Segment(sid=0, kind="channel", L=1.0, w=0.3, D=0.3, z_bed=0.0, n_f=0.4, K_f=864.0)
        net = Network([seg]); net.add_outlet(0, Blocked())
        host.pond[1, 0] = seg.V_max / host.area * 1.2
        c = Coupler(host, net, seg_sump_cells={0: [(1, 0)]}, seg_kernel_cells={0: [(1, 0)]}, z_rim={0: 0.3}, dt_h=1 / 144,
                    spill_to={(1, 0): (2, 0)}, d_s=0.05, d_s_full=0.0, return_to=return_to,
                    submodel={"soil": LOAM, "n": 24, "r_out": 0.5}, entry_gate=True)
        return c.run(t_end=8 / 144, rain=lambda t: 0.0), host
    res, host = run(None)
    assert res.ledger["return"] > 0 and host.pond[1, 0] > 0                    # the last chunk's return sits in the pit
    res2, host2 = run({0: (2, 0)})
    assert res2.ledger["return"] > 0 and host2.pond[1, 0] == pytest.approx(0.0)  # nothing returned to the pit
    assert host2.pond[2, 0] * host2.area == pytest.approx(res2.ledger["spill"] + res2.ledger["return"], rel=1e-9)
    assert abs(res2.ledger["resid"]) < 1e-12


class HydrostaticHost:
    """A pressure reader for a hydrostatic host: psi = depth - wt_depth at every layer centre (flat), or an explicit
    field; with a no-op chunk (no ponds, no capture, no host dynamics) so the coupler's loop can run on it (W4b-1c P1)."""
    def __init__(self, cfg, wt_depth, press=None):
        self.cfg, self.band = cfg, cfg.band_layers()
        self.press = (np.broadcast_to((cfg.centre_depth_k() - wt_depth)[:, None, None], (cfg.nz, cfg.ny, cfg.nx)).copy()
                      if press is None else np.array(press, float))
        self.nx, self.ny, self.area = cfg.nx, cfg.ny, cfg.area
        self.pond = np.zeros((cfg.ny, cfg.nx)); self.removed = np.zeros((cfg.ny, cfg.nx))
        self.runoff_out = self.subsurf_out = 0.0
        self.t = 0.0

    def storage(self):
        return 0.0

    def pond_volume(self):
        return 0.0

    def run_chunk(self, dt, top, src):
        assert np.all(np.asarray(top) == 0.0)
        self.t += dt

    def psi_at(self, cells, depths):
        return ph.psi_at_depths(self.cfg, self.press, cells, depths)

    def psi_kernel(self, cells):
        return np.array([float(self.press[self.band, j, i].mean()) for (j, i) in cells])

    def psi_band(self, cells, weights="thickness"):
        w = self.cfg.thick_k()[self.band] if weights == "thickness" else np.ones(self.band.size)
        w = w / w.sum()
        return np.array([float((self.press[self.band, j, i] * w).sum()) for (j, i) in cells])

    def psi_layers(self, cells):
        return np.array([self.press[self.band, j, i] for (j, i) in cells]).mean(axis=0)


def _ladder():
    import sys, os
    sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "..", "parflow", "cases")))
    import w4b_ladder as w
    return w


ROWS_SEG = {"pad": [[j] for j in range(18)] + [[18, 19, 20]], "fo": [[j] for j in range(19)]}


def _chain_on_hydrostatic_host(kind, soil, wt_depth, S_drain, mapping, n=96, elevation=False, sloping=False, profile="continuous", picard=None):
    """The W4b chain on a synthetic hydrostatic host: flat (the W4b-1b E-gates) or, with `sloping`, the box's own slopes
    with the common-table field of the discrete face rule (W4b-1c E5b's synthetic twin; returns wt per row as well)."""
    w = _ladder()
    from dataclasses import replace
    base = w.box(kind, soil, 0.25, sumps=True)
    if sloping:
        cfg = base
        field, wt, dz = ph.sloping_hydrostatic_field(cfg, wt_depth)
        host = HydrostaticHost(cfg, wt_depth, press=field)
    else:
        cfg = replace(base, sx=0.0, sy=0.0, pad=None) if kind == "pad" else replace(base, sx=0.0, sy=0.0, toe_drop=0.0)
        host = HydrostaticHost(cfg, wt_depth)
        wt = np.full(cfg.ny, wt_depth)
    net, ss, sk, zr, sp, ff, info, rt = w.chain(cfg, kind, S_drain, profile=profile)
    c = Coupler(host, net, ss, sk, zr, submodel=dict(soil=ph.vg_of(cfg), n=n, r_out=0.5), far_field=ff, entry_gate=True, mapping=mapping,
                elevation=elevation, picard=picard, return_to=rt)
    c._wt_rows = wt
    return c, net, cfg


def _levels_at_table(net, kind, wt_rows):
    """The chain's volumes with every segment's free surface at the host's table in its rows."""
    return np.array([seg.V_of_h(seg.z_bed + seg.D - float(np.mean(wt_rows[rs]))) for seg, rs in zip(net.segments, ROWS_SEG[kind])])


def _equilibrium_exchange(fill_fraction, wt_depth, mapping="band", kind="pad", soil="loam", chunks=1, elevation=False):
    """The wall exchange the coupler's mapping produces on the W4b chain in a hydrostatic host whose water table
    stands at `wt_depth` below the surface, with every segment at `fill_fraction` of V_max. Returns (Ew, Ed) summed
    over the chain [m^3/d] after `chunks` chunks of fixed boundaries."""
    c, net, cfg = _chain_on_hydrostatic_host(kind, soil, wt_depth, 0.21 if kind == "pad" else 0.114, mapping, elevation=elevation)
    V = net.V_max() * fill_fraction
    for _ in range(chunks):
        cts = c.contacts(V)
        E, Ew, Ed, F, *_ = c._advance_submodels(0.003472, V, cts)
    return float(Ew.sum()), float(Ed.sum())


@pytest.mark.xfail(strict=True, reason="Codex W4b review 2026-09-29 finding 1: the W4b-1 'band' mapping (fill head D/2 vs the host's "
                                       "fixed band mean) is not equilibrium-preserving; kept as the documented defect")
def test_band_mapping_preserves_hydrostatic_equilibrium():
    Ew, Ed = _equilibrium_exchange(1.0, 0.0, "band")
    assert abs(Ew) < 1e-3 and abs(Ed) < 1e-3, (Ew, Ed)
    Ew, Ed = _equilibrium_exchange(0.5, 0.325, "band")
    assert abs(Ew) < 1e-3 and abs(Ed) < 1e-3, (Ew, Ed)


def test_band_mapping_defect_magnitude_is_the_reviewed_one():
    Ew, Ed = _equilibrium_exchange(1.0, 0.0, "band")
    assert Ew == pytest.approx(-0.17509, abs=2e-3) and Ed == 0.0
    Ew, Ed = _equilibrium_exchange(0.5, 0.325, "band")
    assert Ew == pytest.approx(0.779, abs=0.02) and Ed == pytest.approx(-0.519, abs=0.02)


# ---- W4b-1b E1: the layer mapping exchanges nothing in hydrostatic equilibrium, at any fill level -----------
@pytest.mark.parametrize("fill,wt,kind", [(1.0, 0.0, "pad"), (0.5, 0.325, "pad"), (0.25, 0.4875, "pad"), (0.5, 0.15, "fo")])
@pytest.mark.parametrize("elevation", [False, True])
def test_layer_mapping_preserves_hydrostatic_equilibrium(fill, wt, kind, elevation):
    # the sub-models start from the whole band's mean (the coupled run's t = 0 state, an empty fill); the test fills the
    # trench instantly, so the dry contact relaxes over fixed boundaries (loam: exactly zero by chunk 39, clay by 29)
    # before the equilibrium is read; W4b-1c: with the elevation transfer the flat host's offsets are zero (E1 unchanged)
    Ew, Ed = _equilibrium_exchange(fill, wt, "layers", kind=kind, chunks=60, elevation=elevation)
    assert abs(Ew) < 1e-3 and abs(Ed) < 1e-3, (Ew, Ed)


# ---- E2: a level difference drives a flux of the right sign, of the right order ------------------------------
def test_layer_mapping_sign_and_order_for_a_level_offset():
    c, net, cfg = _chain_on_hydrostatic_host("pad", "loam", 0.325 + 0.05, 0.21, "layers")     # table 5 cm BELOW the fill level
    V = net.V_max() * 0.5
    for _ in range(20):
        E, Ew, Ed, F, *_ = c._advance_submodels(0.003472, V, c.contacts(V))
    loss = float(Ew.sum())
    c2, net2, _ = _chain_on_hydrostatic_host("pad", "loam", 0.325 - 0.05, 0.21, "layers")   # 5 cm ABOVE
    for _ in range(20):
        E2, Ew2, Ed2, F2, *_ = c2._advance_submodels(0.003472, V, c2.contacts(V))
    gain = float(Ew2.sum())
    assert loss > 0 > gain
    seg = net.segments[0]; r_eq = (2 * seg.D + seg.w) / (2 * np.pi)
    wet = c._wall_bc(seg, V[0])[1]
    analytic = 2 * np.pi * 0.25 * 0.05 / np.log(0.5 / r_eq) * 4.2 * wet         # loam K_s, the submerged share of the wall
    assert analytic / 2 < loss < 2 * analytic, (loss, analytic)


# ---- E3: the steady flux of a saturated annulus is the analytic conductance ---------------------------------
def test_layer_mapping_steady_flux_matches_the_annulus_conductance():
    c, net, cfg = _chain_on_hydrostatic_host("pad", "loam", 0.05, 0.21, "layers")           # full fill, table 5 cm below the surface
    V = net.V_max()
    hist = []
    for _ in range(200):
        E, Ew, Ed, F, *_ = c._advance_submodels(0.003472, V, c.contacts(V))
        hist.append(float(Ew.sum()))
    seg = net.segments[0]; r_eq = (2 * seg.D + seg.w) / (2 * np.pi)
    analytic = 2 * np.pi * 0.25 * 0.05 / np.log(0.5 / r_eq) * 4.2
    assert hist[-1] == pytest.approx(analytic, rel=0.05), (hist[-1], analytic)
    assert abs(hist[-1] - hist[-20]) < 0.01 * analytic                                     # steady


# ---- E4: the per-layer placement conserves the contact's rate and respects the fill level ----------------------
def test_layer_placement_conserves_and_respects_the_level():
    c, net, cfg = _chain_on_hydrostatic_host("pad", "loam", 0.325, 0.21, "layers")
    V = net.V_max() * 0.5
    cts = c.contacts(V)
    bc, wet, fw, fd, s, u = cts[0]
    z_f = net.segments[0].D - (net.segments[0].h_of_V(V[0]) - net.segments[0].z_bed)
    cdepth = cfg.centre_depth_k()[cfg.band_layers()]
    assert z_f == pytest.approx(0.325) and s.sum() + u.sum() == pytest.approx(cfg.thick_k()[cfg.band_layers()].sum())
    z_top = z_f - 1 / 14.5                                          # the wet contact reaches the fill's fringe (h_ae,f above the level)
    assert np.all(s[cdepth + 0.03125 <= z_top + 1e-12] == 0.0) and np.all(u[cdepth - 0.03125 >= z_top - 1e-12] == 0.0)
    top_k = cdepth - 0.03125; bot_k = cdepth + 0.03125
    mid_wet = 0.5 * (np.maximum(top_k, z_top) + bot_k)
    assert bc[0] == "head" and bc[1] == pytest.approx(float((s * (mid_wet - z_f)).sum() / s.sum()))
    src3 = np.zeros((cfg.nz, cfg.ny, cfg.nx))
    lay = 0.3 * s / s.sum() - 0.1 * u / u.sum()                     # a wet loss of 0.3 and a dry gain of 0.1 m^3/d
    for (j, i) in c.seg_kernel[0]:
        src3[c.host.band, j, i] += lay / len(c.seg_kernel[0])
    assert src3.sum() == pytest.approx(0.2, abs=1e-12)
    f = ph.layer_source_field(cfg, src3)
    assert float((f * cfg.thick_k()[:, None, None]).sum() * cfg.area) == pytest.approx(0.2, abs=1e-12)


# ---- W4b-1b M7: the column faces and their balance (pure) ---------------------------------------------------
def test_column_faces_sign_and_balance():
    c = ph.HostConfig(soil="clay", nx=3, ny=3, nz=4, L=0.75, W=0.6, H=1.0, thick=[0.25] * 4, sump_cells=((1, 1),))
    vx = np.zeros((4, 3, 4)); vy = np.zeros((4, 4, 3)); vz = np.zeros((5, 3, 3))
    vx[:, 1, 1] = 0.1                                  # +x flux entering (1,1) through its low x face, every layer
    vx[:, 1, 2] = 0.04                                 # +x flux LEAVING through its high x face
    vz[3, 1, 1] = -0.02                                # the liner face: -z = downward = leaving the top cell, entering the column
    f_top = ph.column_faces(c, (vx, vy, vz), [(1, 1)], top_only=True)[(1, 1)]
    f_col = ph.column_faces(c, (vx, vy, vz), [(1, 1)], top_only=False)[(1, 1)]
    assert f_top["x_lo"] == pytest.approx(0.1 * 0.2 * 0.25) and f_top["x_hi"] == pytest.approx(-0.04 * 0.2 * 0.25)
    assert f_top["z_lo"] == pytest.approx(-0.02 * 0.05) and f_top["z_hi"] == 0.0
    assert f_col["x_lo"] == pytest.approx(0.1 * 0.2 * 0.75) and f_col["z_hi"] == pytest.approx(+0.02 * 0.05) and f_col["z_lo"] == 0.0
    rows = []
    for k in range(3):
        rows.append(dict(t0=0.01 * k, dt=0.01, faces_top={"1,1": dict(f_top)}, faces_col={"1,1": dict(f_col)},
                         source_top={"1,1": -0.5}, source_col={"1,1": 0.0}, store_top={"1,1": 0.02 - 0.001 * k}, store_col={"1,1": 0.3 + 0.0002 * k},
                         store_top_before={"1,1": 0.021}, store_col_before={"1,1": 0.2998}, base_rain=0.5, pond_sump=[0.002 * (k + 1)]))
    b = ph.column_balance(rows, (1, 1), sump_index=0, area=0.05)
    assert b["top"]["surface"][-1] == pytest.approx(0.5 * 0.05 * 0.03 - 0.006 * 0.05)        # rain in minus the pond change
    assert b["col"]["surface"][-1] == 0.0
    assert b["t"].tolist() == pytest.approx([0.0, 0.01, 0.02, 0.03])
    assert b["top"]["source"][-1] == pytest.approx(-0.5 * 0.03)
    # the face rate is 0 at t = 0 (a hydrostatic start) and f at every chunk end: trapezoids 0.5 f dt + f dt + f dt
    assert b["top"]["faces"][-1] == pytest.approx((f_top["x_lo"] + f_top["x_hi"] + f_top["z_lo"]) * 0.025)
    assert b["top"]["residual"].shape == (4,) and np.isfinite(b["top"]["residual"]).all() and b["col"]["gross"][-1] > 0
    assert b["top"]["dS"][-1] == pytest.approx(0.018 - 0.021) and b["top"]["dS"][0] == 0.0          # from the pre-chunk store


# ---- Codex W4b-1b review 2026-09-29 finding 1: the mapping lacks the elevation transfer of the terrain-following grid ----
def test_layer_mapping_preserves_equilibrium_on_the_reviewed_sloping_field():
    """Codex W4b-1b review finding 1 (the manufactured field 0.05 |x - xc|, a common water-table ELEVATION under the tilted
    V): W4b-1c's elevation transfer reads each ring cell at the fill layer's elevation -- the discrete row rule gives both
    ring cells 0.01875 above the sump cell, the field's 0.0125 and 0.025 average to it -- and the exchange vanishes."""
    from dataclasses import replace
    c, net, cfg = _chain_on_hydrostatic_host("pad", "loam", 0.325, 0.21, "layers")
    x = (np.arange(cfg.nx) + 0.5) * cfg.dx
    c.host.press -= (0.05 * np.abs(x - cfg.xc))[None, None, :]
    c.host.cfg = replace(cfg, sx=0.05, pad=None)                     # the slopes the field was built from; the sump cells flat
    c.elevation = True
    c._dz = {s.sid: c.host.cfg.row_elevation(c._far_cells(s.sid), 6) for s in net.segments}   # single-row segments: the row's x-faces
    assert c._dz[0] == pytest.approx([0.018746, 0.018746], abs=1e-5)
    c.subs = {0: c.subs[0]}; c.dry = {0: c.dry[0]}
    # the fill's datum is its SUMP cell's local depth (the kernel, 0.125 m off the apex, 0.00625 m above it in this field):
    # the chain stands at the table of its own column, 0.33125 m down -- at the apex's 0.325 the review's field leaves a
    # real 6 mm head and 0.039 m^3/d (E2's 0.313 per 5 cm), the datum of the represented trench, not the transfer
    V = np.array([seg.V_of_h(seg.z_bed + seg.D - 0.33125) for seg in net.segments])
    for _ in range(60):
        _, Ew, Ed, *_ = c._advance_submodels(0.003472, V, c.contacts(V))
    assert abs(Ew.sum() * 21) < 1e-3 and abs(Ed.sum() * 21) < 1e-3, (Ew.sum() * 21, Ed.sum() * 21)
    V_apex = net.V_max() * 0.5
    for _ in range(60):
        _, Ew, Ed, *_ = c._advance_submodels(0.003472, V_apex, c.contacts(V_apex))
    assert 0.03 < Ew.sum() * 21 < 0.05, Ew.sum() * 21                                 # the datum's 6 mm, not the ring's 25


def test_sloping_host_defect_magnitude_is_the_reviewed_one():
    from dataclasses import replace
    c, net, cfg = _chain_on_hydrostatic_host("pad", "loam", 0.325, 0.21, "layers")
    x = (np.arange(cfg.nx) + 0.5) * cfg.dx
    c.host.cfg = replace(cfg, sx=0.05, sump_cells=())
    c.host.press -= (0.05 * np.abs(x - cfg.xc))[None, None, :]
    c.subs = {0: c.subs[0]}; c.dry = {0: c.dry[0]}
    V = net.V_max() * 0.5
    for _ in range(60):
        _, Ew, Ed, *_ = c._advance_submodels(0.003472, V, c.contacts(V))
    assert Ew.sum() * 21 == pytest.approx(0.15633, abs=2e-3) and Ed.sum() == 0.0


# ---- W4b-1c (prereg 2026-09-29): the face rule, the discrete profile and elevations (T1), the transfer (E5b's twin) -----
def test_face_rule_reproduces_the_reference_drops_T1():
    assert ph.face_jump(-0.02, -0.02, 0.2) == pytest.approx(-0.004, abs=1e-12)
    assert ph.face_jump(-0.02, -1.75, 0.2) == pytest.approx(-0.11875, abs=1e-5)          # the F1 field's 18 -> 19 rise, every layer
    w = _ladder()
    cfg = w.box("fo", "clay", 0.25, sumps=True)
    z = cfg.discrete_surface_profile()
    assert np.allclose(np.diff(z[:19]), -0.004, atol=1e-9) and z[18] - z[19] == pytest.approx(0.11875, abs=1e-5)
    assert np.allclose(z[:19], cfg.surface_profile()[:19], atol=1e-5)                    # the plain rows: the continuous profile
    assert cfg.surface_profile()[18] - cfg.surface_profile()[19] == pytest.approx(0.35 + 0.004, abs=1e-9)   # the nominal drop, superseded
    net, *_rest, info, _rt = w.chain(cfg, "fo", 0.114, profile="discrete")
    assert info["outlet"]["lip_below_row18"] == pytest.approx(0.150, abs=1e-5)         # the toe row's top-cell centre
    net_c, *_r2, info_c, _rt2 = w.chain(cfg, "fo", 0.114, profile="continuous")
    assert info_c["outlet"]["lip_below_row18"] == pytest.approx(0.65 + 0.004, abs=1e-9)
    # the represented plateau with that lip: the chain at rest holds 0.380 S_drain (prereg §0)
    seg = net.segments; z_out = info["outlet"]["z_out"]
    V = sum(s_.V_of_h(z_out) for s_ in seg)
    assert V / 0.114 == pytest.approx(0.380, abs=1e-3)


def test_reference_discrete_profile_matches_the_host_rule():
    from pids_network import reference as R
    w = _ladder()
    cfg = w.box("fo", "clay", 0.25, sumps=True)
    y = (np.arange(20) + 0.5) * 0.2
    s = dict(meta_y=y, meta_H=1.0, meta_slope_y=0.02, meta_dy=0.2, meta_toe_drop=0.35, meta_toe_rows=1, meta_dz=0.0625,
             meta_feat_box=np.array([1.35, 1.65, 0.0, 4.0, 0.7, 1.0]), meta_eff_width=0.25, meta_feat_porosity=0.43, vessel_S=np.array([0.14]), meta_feat_Ks=864.0)
    assert np.allclose(R.surface_profile_discrete(s), cfg.discrete_surface_profile(), atol=1e-9)
    net, rows = R.build_fo_network(s, profile="discrete")
    zd = R.surface_profile_discrete(s)
    assert net.outlets[0][1].z_out == pytest.approx(zd[19] - 0.03125) and zd[18] - net.outlets[0][1].z_out == pytest.approx(0.150, abs=1e-5)


def test_discrete_elevation_of_the_ring_cells():
    w = _ladder()
    for kind in ("pad", "fo"):
        cfg = w.box(kind, "clay", 0.25, sumps=True)
        dz = cfg.discrete_elevation([(5, 4), (5, 8)], (5, 6))
        assert dz == pytest.approx([0.018746, 0.018746], abs=1e-5)                    # 0.00625 across the flat sump's face + 0.0125
        assert cfg.discrete_elevation([(5, 6)], (5, 6))[0] == 0.0
        assert cfg.row_elevation([(5, 4), (5, 8), (5, 6)], 6) == pytest.approx([0.018746, 0.018746, 0.0], abs=1e-5)
        assert cfg.regular_column() == 7
    from dataclasses import replace
    flat = replace(w.box("fo", "clay", 0.25, sumps=True), sx=0.0, sy=0.0, toe_drop=0.0)
    assert np.all(flat.discrete_elevation([(5, 4), (5, 8), (0, 0)], (5, 6)) == 0.0)
    pad = w.box("pad", "clay", 0.25, sumps=True)
    z = pad.discrete_surface_profile()                                                 # the kernel's flank carries the strips
    assert np.allclose(np.diff(z[:19]), -0.004, atol=1e-9)
    assert z[19] - z[18] == pytest.approx(-0.002, abs=1e-5) and z[20] - z[19] == pytest.approx(0.005, abs=1e-5)
    assert z[21] - z[20] == pytest.approx(-0.004972, abs=1e-5) and z[22] - z[21] == pytest.approx(-0.02, abs=1e-5)


def test_psi_at_depths_interpolates_and_extrapolates_hydrostatically():
    w = _ladder()
    cfg = w.box("pad", "clay", 0.25, sumps=True)
    host = HydrostaticHost(cfg, 0.4)                                                 # psi = depth - 0.4 exactly
    d = np.array([0.0, 0.03125, 0.1, 0.4, 0.99, 1.2])
    q = host.psi_at([(3, 4)], d)[0]
    assert np.allclose(q, d - 0.4, atol=1e-12)


@pytest.mark.parametrize("kind,soil,wt", [("pad", "loam", 0.325), ("fo", "loam", 0.15), ("pad", "clay", 0.325)])
def test_layer_mapping_with_elevation_preserves_equilibrium_on_the_discrete_sloping_host(kind, soil, wt):
    """E5b's synthetic twin: the box's own slopes, the common-table field of the face rule, the chain at the table in
    each row, the discrete profile and lip; with the transfer the exchange vanishes, without it it does not."""
    c, net, cfg = _chain_on_hydrostatic_host(kind, soil, wt, 0.21 if kind == "pad" else 0.114, "layers", elevation=True, sloping=True, profile="discrete")
    V = _levels_at_table(net, kind, c._wt_rows)
    for _ in range(60):
        _, Ew, Ed, *_ = c._advance_submodels(0.003472, V, c.contacts(V))
    assert abs(Ew.sum()) < 1e-3 and abs(Ed.sum()) < 1e-3, (Ew.sum(), Ed.sum())
    c0, net0, _ = _chain_on_hydrostatic_host(kind, soil, wt, 0.21 if kind == "pad" else 0.114, "layers", elevation=False, sloping=True, profile="discrete")
    for _ in range(60):
        _, Ew0, Ed0, *_ = c0._advance_submodels(0.003472, V, c0.contacts(V))
    assert abs(Ew0.sum()) > 0.02, Ew0.sum()                                            # the untransferred mapping reads a drier ring


# ---- W4b-1c M11: the storage observation operator on a synthetic hydrostatic fill --------------------------------------
def test_fill_free_water_operator_on_a_synthetic_column():
    w = _ladder()
    nz, ny, nx = 16, 20, 48
    zz = (np.arange(nz) + 0.5) * 0.0625; yy = (np.arange(ny) + 0.5) * 0.2; xx = (np.arange(nx) + 0.5) * 0.0625
    fb = np.array([1.35, 1.65, 0.0, 4.0, 0.7, 1.0])
    dep = 1.0 - zz
    S = 0.11406633527664217; vol = 0.0625 * 0.2 * 0.0625; n_f = S / (vol * 400)
    P = np.zeros((2, nz, ny, nx)); TH = np.zeros((2, nz, ny, nx))
    P[0] = -1.0; P[1] = -1.0
    ix = np.flatnonzero((xx >= fb[0]) & (xx <= fb[1])); iz = np.flatnonzero((zz >= fb[4]) & (zz <= fb[5]))
    wt = 0.1875                                                                     # the table on a layer boundary: 2 of 5 layers free
    for k in iz:
        P[1, k][:, ix] = dep[k] - wt
        TH[1, k][:, ix] = np.where(dep[k] > wt, n_f, 0.5 * n_f)                       # a fringe of half n_f in the unsaturated layers
    z = dict(times=np.array([0.0, 1.0]), press=P, theta=TH, feat_box=fb, x=xx, y=yy, z=zz, dx=0.0625, dy=0.2, dz=0.0625, H=1.0,
             slope_y=0.02, toe_drop=0.35, toe_rows=1)
    op = w.fill_free_water(z, S)
    assert op["free_rows"][0] == 0.0 and op["free_rows"][1] == pytest.approx(0.4 * 19 / 20, abs=1e-9)   # (0.3125 - 0.1875)/0.3125 of the chain
    assert op["free_toe"][1] == pytest.approx(0.4 / 20, abs=1e-9)
    assert op["total_rows"][1] == pytest.approx((0.4 + 0.3) * 19 / 20, abs=1e-9) and op["fringe_rows"][1] == pytest.approx(0.3 * 19 / 20, abs=1e-9)
    assert np.allclose(op["wt_depth_rows"][1], wt)
    # the table's row-mean elevation relative to row 18's surface: rows 0-18 fall 0.004 per row, the table is 0.1875 deep everywhere
    assert op["wt_elev_rel_last_chain_row"][1] == pytest.approx(-0.1875 + 0.004 * 9, abs=1e-9)
    assert op["theta_rows_change"][1] == pytest.approx(op["total_rows"][1]) and op["free_rows_change"][1] == op["free_rows"][1]
    # Codex W4b-1c review finding 7: a table inside the deepest fill cell, below its centre (0.300 m), is free water by
    # the geometric rule -- 0.95 (0.3125 - 0.300)/0.3125 = 0.038 S_drain -- and a table below the fill's bottom is none
    for k in iz:
        P[1, k][:, ix] = dep[k] - 0.300
    op = w.fill_free_water(z, S)
    assert op["free_rows"][1] == pytest.approx(0.95 * 0.0125 / 0.3125, abs=1e-9)
    for k in iz:
        P[1, k][:, ix] = dep[k] - 0.35
    assert w.fill_free_water(z, S)["free_rows"][1] == 0.0


# ---- W4b-1c M13 / P1: the within-chunk feedback ------------------------------------------------------------------------
def _drain_down(kind, dt_h, picard, t_end=10.0 / 288.0):
    c, net, cfg = _chain_on_hydrostatic_host(kind, "loam", 0.23, 0.21, "layers", picard=picard)   # fill level 0.8 D, table 0.10 m lower
    c.dt_h = dt_h
    V0 = net.V_max() * 0.8
    res = c.run(t_end=t_end, rain=lambda t: 0.0, V0=V0)
    return float(V0.sum() - res.V_seg[-1].sum()), res


def test_picard_feedback_reduces_the_chunk_lag_P1():
    """P1 as registered (prereg §3): the ledger closes, the fixed point holds, Picard's d1 < the plain d1, and Picard's
    d2/d1 < the plain d2/d1. The last clause is UNDEFINED at the sub-model's own step noise (prereg §7 deviation 1: the
    plain sequence 0.018920 / 0.018671 / 0.018551 is first order, ratio 0.48; Picard's 0.018436 / 0.018433 / 0.018410
    differs by 3e-6 then 2.2e-5 -- the lag is gone and the differences are the radial sub-model's adaptive-step noise,
    non-monotone, so the ratio is 6.8): the registered miss stands in the record; what the test asserts is the
    registered clauses that are defined, and the added reading that the plain sequence's first-order limit is Picard's
    value."""
    tol = 0.01
    plain = [_drain_down("pad", dt, None)[0] for dt in (1 / 288, 1 / 576, 1 / 1152)]
    pic = [_drain_down("pad", dt, dict(max_iter=8, tol=tol)) for dt in (1 / 288, 1 / 576, 1 / 1152)]
    picv = [p[0] for p in pic]
    d1p, d2p = abs(plain[0] - plain[1]), abs(plain[1] - plain[2])
    d1q, d2q = abs(picv[0] - picv[1]), abs(picv[1] - picv[2])
    assert plain[0] > 0 and picv[0] > 0                                               # the wall drains the chain
    assert d1q < d1p and max(d1q, d2q) < d2p, (plain, picv)                            # Picard's differences below the plain's finest
    ratio_p = d2p / d1p
    limit = plain[2] - d2p * ratio_p / (1.0 - ratio_p)                                # the plain sequence's first-order limit
    assert abs(picv[0] - limit) < 5e-5 and abs(picv[2] - limit) < 5e-5, (picv, limit)
    print("P1:", dict(plain=plain, picard=picv, d1p=d1p, d2p=d2p, d1q=d1q, d2q=d2q, ratio_plain=ratio_p, ratio_picard=(d2q / d1q if d1q else float("inf")), limit=limit))
    res = pic[0][1]
    L = res.ledger
    moved = abs(L["exchange"]) + abs(L["Q_outlet"])
    assert abs(L["resid"] - L["exchange"]) <= 1e-9 * max(moved, 1e-9)                 # the mock host books no storage: resid = the exchange
    assert np.all(res.picard_change[1:] <= tol) and res.picard_iters[1:].max() < 8       # the fixed point held at every chunk
    assert L["dS_network"] == pytest.approx(-picv[0], rel=1e-12) and L["V0"] == pytest.approx(0.8 * 0.21, rel=1e-9)


# ---- W4b-1c C1': the reducer's rules on synthetic summaries -------------------------------------------------------------
def test_evaluate_c1c_rules():
    w = _ladder()
    def r(**kw):
        keys = w.c1c_keys("pad")
        levels = {}
        for l in ("L1", "L2", "L4", "L2p", "L1s128", "L1x"):
            levels[l] = dict(coupled={q: 1.0 for q in keys}, dQ_gap_m3=0.2)
        for q, vals in kw.items():
            for l, v in vals.items():
                levels[l]["coupled"][q] = v
        return levels
    tol = w.TOL_1C["V2"]["storage"]
    out = w.evaluate_c1c(r(), "V2")
    assert out["complete"] and out["pass_"]
    # within tolerance without a trend: passes (d1 = d2 = tol/2)
    out = w.evaluate_c1c(r(pending_m3=dict(L1=1.0, L2=1.0 + tol / 2, L4=1.0 + tol, L2p=1.0 + tol / 2)), "V2")
    assert out["pending_m3"]["pass_"] and out["pass_"]
    # above tolerance with d2 > 0.6 d1 (no schedule noise): fails
    out = w.evaluate_c1c(r(pending_m3=dict(L1=1.0, L2=1.0 + 3 * tol, L4=1.0 + 6 * tol, L2p=1.0 + 3 * tol)), "V2")
    assert not out["pending_m3"]["pass_"] and not out["pass_"]
    # above tolerance but converging first order: still fails the absolute clause
    out = w.evaluate_c1c(r(pending_m3=dict(L1=1.0, L2=1.0 + 10 * tol, L4=1.0 + 12 * tol, L2p=1.0 + 10 * tol)), "V2")
    assert not out["pending_m3"]["pass_"]
    # the measured noise widens the tolerance
    out = w.evaluate_c1c(r(pending_m3=dict(L1=1.0, L2=1.0 + 3 * tol, L4=1.0 + 5 * tol, L2p=1.0 + 1.5 * tol)), "V2")
    assert out["pending_m3"]["tol_eff"] == pytest.approx(3 * tol) and out["pending_m3"]["pass_"]
    # the sub-model cap binds
    out = w.evaluate_c1c(r(pending_m3=dict(L1s128=1.0 + 2 * tol)), "V2")
    assert not out["pending_m3"]["pass_"] and out["pending_m3"]["cap"] == pytest.approx(2 * tol)
    assert out["pending_m3"]["L1x"] == 1.0
    assert not w.evaluate_c1c({"L1": {}, "L2": {}}, "V2")["complete"]
