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
    """A pressure reader for a flat, hydrostatic host: psi = depth - wt_depth at every layer centre."""
    def __init__(self, cfg, wt_depth):
        self.cfg, self.band = cfg, cfg.band_layers()
        self.press = np.broadcast_to((cfg.centre_depth_k() - wt_depth)[:, None, None], (cfg.nz, cfg.ny, cfg.nx)).copy()
        self.nx, self.ny, self.area = cfg.nx, cfg.ny, cfg.area

    def psi_kernel(self, cells):
        return np.array([float(self.press[self.band, j, i].mean()) for (j, i) in cells])

    def psi_band(self, cells, weights="thickness"):
        w = self.cfg.thick_k()[self.band] if weights == "thickness" else np.ones(self.band.size)
        w = w / w.sum()
        return np.array([float((self.press[self.band, j, i] * w).sum()) for (j, i) in cells])

    def psi_layers(self, cells):
        return np.array([self.press[self.band, j, i] for (j, i) in cells]).mean(axis=0)


def _chain_on_hydrostatic_host(kind, soil, wt_depth, S_drain, mapping, n=96):
    import sys, os
    sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "..", "parflow", "cases")))
    import w4b_ladder as w
    from dataclasses import replace
    base = w.box(kind, soil, 0.25, sumps=True)
    cfg = replace(base, sx=0.0, sy=0.0, pad=None) if kind == "pad" else replace(base, sx=0.0, sy=0.0, toe_drop=0.0)
    host = HydrostaticHost(cfg, wt_depth)
    net, ss, sk, zr, sp, ff, info, rt = w.chain(cfg, kind, S_drain)
    c = Coupler(host, net, ss, sk, zr, submodel=dict(soil=ph.vg_of(cfg), n=n, r_out=0.5), far_field=ff, entry_gate=True, mapping=mapping)
    return c, net, cfg


def _equilibrium_exchange(fill_fraction, wt_depth, mapping="band", kind="pad", soil="loam", chunks=1):
    """The wall exchange the coupler's mapping produces on the W4b chain in a hydrostatic host whose water table
    stands at `wt_depth` below the surface, with every segment at `fill_fraction` of V_max. Returns (Ew, Ed) summed
    over the chain [m^3/d] after `chunks` chunks of fixed boundaries."""
    c, net, cfg = _chain_on_hydrostatic_host(kind, soil, wt_depth, 0.21 if kind == "pad" else 0.114, mapping)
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
def test_layer_mapping_preserves_hydrostatic_equilibrium(fill, wt, kind):
    # the sub-models start from the whole band's mean (the coupled run's t = 0 state, an empty fill); the test fills the
    # trench instantly, so the dry contact relaxes over fixed boundaries (loam: exactly zero by chunk 39, clay by 29)
    # before the equilibrium is read
    Ew, Ed = _equilibrium_exchange(fill, wt, "layers", kind=kind, chunks=60)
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
@pytest.mark.xfail(strict=True, reason="Codex W4b-1b review finding 1: the layer mapping compares the ring's LOCAL-depth layers with the "
                                       "fill's; under the terrain-following grid the ring columns sit 0.019-0.031 m higher than the axis, "
                                       "so a common total head reads as a drier ring (+0.156 m3/d); the elevation transfer is W4b-1c's")
def test_layer_mapping_preserves_equilibrium_on_the_sloping_host():
    from dataclasses import replace
    c, net, cfg = _chain_on_hydrostatic_host("pad", "loam", 0.325, 0.21, "layers")
    x = (np.arange(cfg.nx) + 0.5) * cfg.dx
    c.host.cfg = replace(cfg, sx=0.05, sump_cells=())
    c.host.press -= (0.05 * np.abs(x - cfg.xc))[None, None, :]        # a common water-table ELEVATION under the tilted V
    c.subs = {0: c.subs[0]}; c.dry = {0: c.dry[0]}
    V = net.V_max() * 0.5
    for _ in range(60):
        _, Ew, Ed, *_ = c._advance_submodels(0.003472, V, c.contacts(V))
    assert abs(Ew.sum() * 21) < 1e-3 and abs(Ed.sum() * 21) < 1e-3, (Ew.sum() * 21, Ed.sum() * 21)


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
