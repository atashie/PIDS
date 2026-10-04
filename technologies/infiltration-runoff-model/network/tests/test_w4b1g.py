"""W4b-1g (prereg 2026-10-03 §4): V2b's target on the solver's own meter, the footprint seal (M23), the sliver rule
(M25), the binned hydrograph, and the depth-resolved contact (K1). Mock hosts and synthetic fields; no ParFlow."""
import os

import numpy as np
import pytest

from test_w4b_extensions import _ladder                              # noqa: E402


def _g():
    _ladder()
    import w4b1g as g
    return g


# ---- (i) the overlandsum meter -------------------------------------------------------------------------------------
def _write_overland(tmp_path, name, arrays):
    from parflow.tools.io import write_pfb
    for i, a in enumerate(arrays, start=1):
        write_pfb(str(tmp_path / f"{name}.out.overlandsum.{i:05d}.pfb"), np.asarray(a, float)[None], dx=1.0, dy=1.0, dz=1.0)


def test_overland_intervals_lanes_and_interpolation(tmp_path):
    g = _g()
    rng = np.random.default_rng(3)
    ny, nx = 4, 5
    storm = [np.zeros((ny, nx)) for _ in range(3)]
    rec = [np.zeros((ny, nx)) for _ in range(2)]
    for a in storm + rec:
        a[-1, :] = rng.uniform(0.0, 1e-3, nx)                    # the edge row
    storm[1][0, 2] = 5e-4                                         # an off-row booking (reported, not a lane)
    _write_overland(tmp_path, "r_storm", storm)
    _write_overland(tmp_path, "r_rec", rec)
    edges, O = g.overland_intervals(str(tmp_path), [("r_storm", 0.0, 0.2), ("r_rec", 0.6, 0.15)])
    assert np.allclose(edges, [0.0, 0.2, 0.4, 0.6, 0.75, 0.9])
    assert O.shape == (5, ny, nx)
    gap, rest = [0, 1], [2, 3, 4]
    cg, cr = g.lane_cumulative(O, gap, ny - 1), g.lane_cumulative(O, rest, ny - 1)
    call = g.lane_cumulative(O, None, ny - 1)
    assert np.allclose(cg + cr, call)                             # disjoint lanes sum to the row
    assert call[-1] == pytest.approx(sum(a[-1].sum() for a in storm + rec), rel=1e-12)
    # inside an interval the outflow accrues at a uniform rate
    assert g.cum_at(0.3, edges, call) == pytest.approx(0.5 * (call[1] + call[2]), rel=1e-12)
    # the x-edge form reads the last column
    cx = g.lane_cumulative(O, None, nx - 1, axis="x")
    assert cx[-1] == pytest.approx(sum(a[:, -1].sum() for a in storm + rec), rel=1e-12)


def test_overland_intervals_rejects_gaps_and_misaligned_phases(tmp_path):
    g = _g()
    _write_overland(tmp_path, "s_storm", [np.zeros((2, 2))] * 2)
    os.remove(tmp_path / "s_storm.out.overlandsum.00001.pfb")
    with pytest.raises(ValueError):
        g.overland_intervals(str(tmp_path), [("s_storm", 0.0, 0.1)])
    _write_overland(tmp_path, "t_storm", [np.zeros((2, 2))] * 2)
    _write_overland(tmp_path, "t_rec", [np.zeros((2, 2))] * 2)
    with pytest.raises(ValueError):
        g.overland_intervals(str(tmp_path), [("t_storm", 0.0, 0.1), ("t_rec", 0.6, 0.1)])   # storm ends at 0.2, not 0.6


def test_band_rule_and_gate_T():
    g = _g()
    lo, hi = g.band_of(0.1617)                                    # the banked centre 0.77 x 0.210: [156.87, 166.53] L, outward
    assert lo == pytest.approx(0.1568, abs=1e-9) and hi == pytest.approx(0.1666, abs=1e-9)   # (the plan rounded to [157, 167])
    lo, hi = g.band_of(0.150)
    c = 0.150 / 0.210
    assert lo - 1e-12 <= (c - 0.1 * (1 - c)) * 0.210 <= lo + 1e-4 and hi - 1e-4 <= (c + 0.1 * (1 - c)) * 0.210 <= hi + 1e-12
    rains = dict(amp864=4.32, base=4.32)
    ok = g.gate_T(dict(amp864=1e-4, base=-2e-4), rains)
    assert ok["passes"]
    bad_run = g.gate_T(dict(amp864=5e-3, base=4.5e-3), rains)     # 1.2e-3 of the rain
    assert not bad_run["passes"] and bad_run["paired_ok"]
    bad_pair = g.gate_T(dict(amp864=2e-3, base=-2e-3), rains)     # each within 1e-3 x rain, but 4 L apart
    assert not bad_pair["passes"] and not bad_pair["paired_ok"]
    assert g.closure(1.0, 0.3, 0.05, 0.6) == pytest.approx(0.05)


# ---- (iii) M25: the sliver rule ------------------------------------------------------------------------------------
def _sched_coupler(min_chunk_frac=None, dt_h=0.01, switches=(0.1,)):
    _ladder()
    import w4b1f_loam as fl
    from pids_network.sidecar.coupler import Coupler
    host = fl.SupplyHost([(0.0, 0.05, 1.0)])
    net = fl.b_network("KL-a")
    return Coupler(host, net, {0: [fl.SUMP_B], 1: []}, {0: [fl.SUMP_B], 1: [fl.SUMP_B]}, {0: 0.0, 1: 0.0}, submodel=None, dt_h=dt_h,
                   substeps=20, spill_to={fl.SUMP_B: fl.EXIT_B}, d_s=fl.B_RIM, d_s_full=0.0, return_to={0: fl.EXIT_B, 1: fl.EXIT_B},
                   switch_times=list(switches), min_chunk_frac=min_chunk_frac)


def _march(c, t_end):
    t, out = 0.0, []
    while t < t_end - 1e-12:
        dt = c.chunk_length(t, t_end, {}, {})
        out.append((t, dt))
        t += dt
    return out


def test_m25_off_is_the_registered_schedule():
    c = _sched_coupler(None)
    for t in (0.0, 0.085, 0.0899, 0.095, 0.0999, 0.1, 0.193):
        ts = 0.1 if t < 0.1 - 1e-12 else None
        expect = min(0.01, (ts - t) if ts is not None else 1e9, 0.2 - t)
        assert c.chunk_length(t, 0.2, {}, {}) == expect
    with pytest.raises(ValueError):
        _sched_coupler(0.0)


def test_m25_no_short_chunk_before_a_boundary():
    c0, c1 = _sched_coupler(None, switches=(0.0937,)), _sched_coupler(0.5, switches=(0.0937,))
    s0, s1 = _march(c0, 0.2), _march(c1, 0.2)
    short0 = [dt for _t, dt in s0 if dt < 0.5 * 0.01 - 1e-15]
    assert short0                                                  # the registered rule leaves a sliver (0.0037 then 0.003)
    assert all(dt >= 0.5 * 0.01 - 1e-15 for _t, dt in s1)         # M25: none shorter than half the nominal
    ends = [t + dt for t, dt in s1]
    assert any(abs(e - 0.0937) < 1e-12 for e in ends) and abs(ends[-1] - 0.2) < 1e-12   # still lands on the switch and the end
    # a remainder in (dt, 1.5 dt) is split in two equal chunks; one at >= 1.5 dt is not
    assert c1.chunk_length(0.0817, 0.2, {}, {}) == pytest.approx(0.5 * (0.0937 - 0.0817), abs=1e-15)   # r = 1.2 dt -> 0.6 dt
    assert c1.chunk_length(0.088, 0.2, {}, {}) == pytest.approx(0.0937 - 0.088, abs=1e-15)             # r = 0.57 dt: taken whole
    assert c1.chunk_length(0.0787, 0.2, {}, {}) == pytest.approx(0.01, abs=1e-15)


# ---- (ii) M23: the footprint seal ----------------------------------------------------------------------------------
def test_m23_flow_barrier_fields_on_the_right_faces():
    w = _ladder()
    from dataclasses import replace
    cfg0 = w.box("pad", "loam", 0.25, sumps=True)
    assert cfg0.fbx_field() is None and cfg0.fby_field() is None          # off: no new field, the deck unchanged
    cfg = replace(cfg0, seal_footprint=True)
    m, nz = cfg.liner_mult, cfg.nz
    fx, fy, fz = cfg.fbx_field(), cfg.fby_field(), cfg.fbz_field()
    assert np.array_equal(fz, cfg0.fbz_field())                            # the liner face, as before
    sump = set(cfg.sump_cells)
    for j in range(cfg.ny):
        # x-faces 5|6 and 6|7 (FBx at i = 5 and i = 6) of the sump rows, below the top cell only
        expect = m if (j, w.SUMP_COL) in sump else 1.0
        assert np.all(fx[:nz - 1, j, w.SUMP_COL - 1] == expect) and np.all(fx[:nz - 1, j, w.SUMP_COL] == expect)
        assert np.all(fx[nz - 1, j, :] == 1.0)
    assert np.count_nonzero(fx != 1.0) == 2 * (nz - 1) * len(sump)
    # y: only the line's open end (row 18 | 19) is sealed; row 0's low face is the domain boundary
    assert np.all(fy[:nz - 1, 18, w.SUMP_COL] == m) and np.count_nonzero(fy != 1.0) == nz - 1
    with pytest.raises(ValueError):
        replace(w.box("pad", "loam", 0.25, sumps=False), seal_footprint=True)


class _RecordingHost:
    def __init__(self, cfg, wt_depth):
        import test_w4b_extensions as te
        self._h = te.HydrostaticHost(cfg, wt_depth)
        self.src = None

    def __getattr__(self, k):
        return getattr(self._h, k)

    def run_chunk(self, dt, top, src):
        self.src = np.array(src, float)
        self._h.run_chunk(dt, top, src)


@pytest.mark.parametrize("sealed", [False, True])
def test_m23_places_the_exchange_beside_the_sealed_column(sealed):
    w = _ladder()
    from dataclasses import replace
    from pids_network.sidecar import parflow_host as ph
    from pids_network.sidecar.coupler import Coupler
    cfg = replace(w.box("pad", "loam", 0.25, sumps=True), sx=0.0, sy=0.0, pad=None, seal_footprint=sealed)
    host = _RecordingHost(cfg, 0.325)
    net, ss, sk, zr, sp, ff, info, rt = w.chain(cfg, "pad", 0.21)
    c = Coupler(host, net, ss, sk, zr, submodel=dict(soil=ph.vg_of(cfg), n=48, r_out=0.5), far_field=ff, entry_gate=True, mapping="layers",
                return_to=rt, footprint_sealed=sealed)
    V = net.V_max() * 0.5
    cts = c.contacts(V)
    E, Ew, Ed, F, *_ = c._advance_submodels(0.003472, V, cts)
    cells = sorted({cc for cs in ss.values() for cc in cs})
    c._host_step(0.003472, 0.0, V, np.zeros(net.n), E, Ew, Ed, cts, {cc: 0.0 for cc in cells}, cells)
    src = host.src
    assert src.sum() == pytest.approx(E.sum(), rel=1e-12, abs=1e-15)      # all of it placed
    col = src[:, :19, w.SUMP_COL]
    if sealed:
        assert np.all(col == 0.0)                                          # nothing into the sealed column
    else:
        assert np.any(col != 0.0)
    with pytest.raises(ValueError):                                        # the host and the coupler must agree
        Coupler(host, net, ss, sk, zr, submodel=None, return_to=rt, footprint_sealed=not sealed)


# ---- (iv) K1: the planar stack -------------------------------------------------------------------------------------
def _loam():
    w = _ladder()
    from pids_network.sidecar import parflow_host as ph
    return ph.vg_of(w.box("pad", "loam", 0.25))


def _wall(kind, val):
    from pids_network.exchange import planar_stack as ps
    return {"head": ps.HEAD, "seepage": ps.SEEPAGE, "noflow": ps.NOFLOW, "flux": ps.FLUX}[kind], (np.nan if val is None else val)


def test_planar_stack_single_column_reproduces_radial_planar():
    from pids_network.exchange.planar_stack import PlanarStack
    from pids_network.exchange.radial import RadialRichards
    soil = _loam()
    ref = RadialRichards(soil, 0.125, 0.5, n=96, geometry="planar")
    ref.set_initial(-0.3)
    st = PlanarStack(soil, 0.125, 0.5, m=1, n=96)
    st.set_initial(-0.3)
    for k, (wall, far) in enumerate([(("head", 0.05), ("dirichlet", -0.3)), (("head", 0.12), ("dirichlet", -0.25)),
                                      (("seepage", -1 / 14.5), ("dirichlet", -0.2)), (("noflow", None), ("noflow", None))]):
        ref.advance_to(ref.t + 0.0035, wall=wall, far=far)
        kd, v = _wall(*wall)
        st.advance([0], 0.0035, [kd], [v], [far[1] if far[0] == "dirichlet" else np.nan])
        rel = float(np.abs(st.psi[0] - ref.psi).max() / np.abs(ref.psi).max())
        assert rel <= 1e-12, (k, rel)                              # the registered 1e-12 (bit-equal on the head walls)
        assert st.I_wall[0] == pytest.approx(ref.I_wall, rel=1e-12, abs=1e-18) and st.I_far[0] == pytest.approx(ref.I_far, rel=1e-12, abs=1e-18)


def test_planar_stack_columns_are_independent_and_match_standalone():
    from pids_network.exchange.planar_stack import PlanarStack
    from pids_network.exchange.radial import RadialRichards
    soil = _loam()
    walls = [("head", 0.08), ("head", -0.05), ("seepage", -1 / 14.5), ("seepage", -1 / 14.5), ("flux", 0.02), ("noflow", None)]
    psi0 = [-0.3, -0.5, -0.4, -0.02, -0.3, -0.6]
    fars = [-0.3, -0.5, -0.4, 0.05, None, -0.1]
    st = PlanarStack(soil, 0.125, 0.5, m=len(walls), n=96)
    st.set_initial(psi0)
    refs = []
    for p in psi0:
        r = RadialRichards(soil, 0.125, 0.5, n=96, geometry="planar"); r.set_initial(p); refs.append(r)
    kinds, vals = zip(*[_wall(*w_) for w_ in walls])
    farv = [np.nan if f is None else f for f in fars]
    for h in (1e-6, 3e-6, 1e-5, 4e-5, 1e-4, 2e-4):                 # a common fixed step sequence
        ok, _it = st._step(np.arange(len(walls)), h, np.array(kinds), np.array(vals), np.array(farv), None)
        assert ok
        for c, r in enumerate(refs):
            okr, _ = r.step(h, walls[c] if walls[c][0] != "flux" else ("flux", walls[c][1]), ("dirichlet", fars[c]) if fars[c] is not None else ("noflow", None))
            assert okr
    for c, r in enumerate(refs):
        rel = float(np.abs(st.psi[c] - r.psi).max() / max(np.abs(r.psi).max(), 1e-30))
        assert rel <= 1e-12, (c, rel)
        assert st.I_wall[c] == pytest.approx(r.I_wall, rel=1e-12, abs=1e-18)
    assert st.I_wall[2] == 0.0                                    # a dry seepage face passes nothing into the soil
    assert st.I_wall[3] < 0.0                                      # a wet soil seeps into the wall


def test_planar_stack_steady_flux_is_the_kirchhoff_conductance():
    from pids_network.exchange.planar_stack import PlanarStack, HEAD
    soil = _loam()
    st = PlanarStack(soil, 0.125, 0.5, m=2, n=96)
    st.set_initial([-0.3, -0.3])
    pw, pf = np.array([0.0, -0.1]), np.array([-0.4, -0.6])
    for _ in range(40):
        st.advance([0, 1], 1.0, [HEAD, HEAD], pw, pf)
    q0 = st.I_wall.copy()
    st.advance([0, 1], 1.0, [HEAD, HEAD], pw, pf)
    q = st.I_wall - q0                                             # m / d per unit wall area
    analytic = -(soil.phi(pf) - soil.phi(pw)) / (0.5 - 0.125)
    assert np.allclose(q, analytic, rtol=1e-4)


def test_planar_stack_equilibrium_is_exactly_still_and_the_ledger_closes():
    from pids_network.exchange.planar_stack import PlanarStack, HEAD, NOFLOW
    soil = _loam()
    st = PlanarStack(soil, 0.125, 0.5, m=3, n=96)
    st.set_initial([-0.2, 0.1, -0.4])
    st.advance([0, 1, 2], 0.01, [HEAD, HEAD, NOFLOW], [-0.2, 0.1, np.nan], [-0.2, 0.1, np.nan])
    assert np.all(st.I_wall == 0.0) and np.all(st.I_far == 0.0)
    # a sealed column with a source stores exactly what the source adds
    st.advance([2], 0.05, [NOFLOW], [np.nan], [np.nan], src=[0.5])
    dS = float(st.storage_cols([2])[0] - st.S0[2])
    assert st.I_src[2] == pytest.approx(0.5 * 0.05 * 0.375, rel=1e-12)
    assert dS == pytest.approx(st.I_src[2], rel=1e-8)
    assert float(st.ledger_closure([2])[0]) <= 1e-8
    # a subset's state round-trips
    s0 = st.state([1, 2]); st.advance([1, 2], 0.01, [HEAD, NOFLOW], [0.3, np.nan], [0.1, np.nan]); st.restore(s0)
    assert np.array_equal(st.psi[2], s0["psi"][1])


# ---- (v) K1 inside the coupler -------------------------------------------------------------------------------------
def _contour_k1(V_frac=0.0, sealed=False, wt_shift=0.0):
    w = _ladder()
    import w4b1f_loam as fl
    from dataclasses import replace
    cfg = fl._rep_cfg()
    if sealed:
        cfg = replace(cfg, seal_footprint=True)
    host = fl.FieldHost(cfg, fl.rep_ic(cfg) + wt_shift)
    c, net, info, _r, _d = w.coupler_for(cfg, "contour", 0.0947, host, mapping="layers", elevation=True, profile="discrete", contact="K1")
    return c, net, cfg, host


def test_k1_zero_head_on_the_contour_ic():
    c, net, cfg, host = _contour_k1()
    assert c.k1.m == net.n * 2 * (cfg.nz - 1)                     # 10 segments x 2 walls x 15 layers
    V = np.zeros(net.n)
    for _ in range(60):
        E, Ew, Ed, F, *_ = c._advance_submodels(1.0 / 288, V, c.contacts(V))
    assert float(np.abs(E).max()) <= 1e-3, E                       # K0 (i); not exactly 0: the contour's bed sits 2.5 mm above
    assert np.all(E > 0.0)                                         # the table (the pit; D_eff from the true plane), a slow loss
    assert c.k1.ledger_closure().max() <= 1e-6                     # K0 (iii)


def test_k1_loses_from_a_raised_fill_and_the_dry_faces_stay_shut():
    c, net, cfg, host = _contour_k1()
    V = net.V_max() * 0.5
    cts = c.contacts(V)
    E, Ew, Ed, F, *_ = c._advance_submodels(1.0 / 288, V, cts)
    assert np.all(E > 0.0) and np.all(Ew > 0.0)                    # the raised fill loses into drier soil
    assert np.all(Ed == 0.0)                                       # dry loam above the fringe passes nothing
    # a wetter host (the table raised 0.3 m) seeps into the fill's dry faces
    c2, net2, _, _ = _contour_k1(wt_shift=0.3)
    V0 = np.zeros(net2.n)
    E2, Ew2, Ed2, *_ = c2._advance_submodels(1.0 / 288, V0, c2.contacts(V0))
    assert np.all(E2 < 0.0)


@pytest.mark.parametrize("sealed", [False, True])
def test_k1_places_every_column_and_respects_the_seal(sealed):
    c, net, cfg, host = _contour_k1(sealed=sealed)
    w = _ladder()
    rec = _RecordingHost.__new__(_RecordingHost)
    rec._h, rec.src = host, None
    c.host = rec
    c.drain_policy = None                                          # the mock has no snapshot / restore
    V = net.V_max() * 0.5
    cts = c.contacts(V)
    E, Ew, Ed, F, *_ = c._advance_submodels(1.0 / 288, V, cts)
    cells = sorted({cc for cs in c.seg_sump.values() for cc in cs})
    host.removed = np.zeros((cfg.ny, cfg.nx))
    c._host_step(1.0 / 288, 0.0, V, np.zeros(net.n), E, Ew, Ed, cts, {cc: 0.0 for cc in cells}, cells)
    src = rec.src
    assert src.sum() == pytest.approx(E.sum(), rel=1e-12)
    assert np.all(src[cfg.nz - 1] == 0.0)                          # nothing into the top cell
    col = src[:cfg.nz - 1, :, w.CONTOUR_SUMP_COL]
    nK = cfg.nz - 1
    lay = sum(c._k1_E[k][:nK] + c._k1_E[k][nK:] for k in range(net.n))   # each layer's total over the chain
    if sealed:
        assert np.all(col == 0.0)
    else:                                                          # the lumped spread: a third of each layer's total
        assert np.allclose(col.sum(axis=1), lay / 3.0, rtol=1e-12, atol=1e-18) and np.any(col != 0.0)
    if sealed:                                                     # each wall into its own side
        left, right = src[:, :, w.CONTOUR_SUMP_COL - 1].sum(), src[:, :, w.CONTOUR_SUMP_COL + 1].sum()
        nK = cfg.nz - 1
        assert left == pytest.approx(sum(c._k1_E[k][:nK].sum() for k in range(net.n)), rel=1e-12)
        assert right == pytest.approx(sum(c._k1_E[k][nK:].sum() for k in range(net.n)), rel=1e-12)


def test_k1_availability_correction_books_what_the_network_gave():
    c, net, cfg, host = _contour_k1()
    V = net.V_max() * 0.5
    V[3] = 1e-7                                                    # segment 3 nearly empty: it cannot give its proposal
    cts = c.contacts(V)
    E, Ew, Ed, F, states, wets = c._advance_submodels(1.0 / 288, V, cts)
    res = c.solver.run(V, t_end=1.0 / 288, dt=1.0 / 288 / 20, inflow=lambda tt: np.zeros(net.n), exchange=lambda tt, h: E)
    E2, Ew2, Ed2, F2, gap, gap_after, accepted, proposed = c._correct(1.0 / 288, V, cts, E.copy(), Ew.copy(), Ed.copy(), F.copy(), states, res)
    assert gap > 0.0 and accepted[3] < E[3]
    assert gap_after <= 1e-12 * max(1.0, float(np.abs(E).max()))
    assert c._k1_E[3].sum() == pytest.approx(accepted[3], rel=1e-10, abs=1e-15)


# ---- (vi) the binned hydrograph; (vii) the readings' rules ---------------------------------------------------------
def test_binned_apportioning_is_exact_and_the_peak_ignores_a_sliver():
    g = _g()
    t = np.array([0.0, 0.004, 0.009, 0.0099, 0.02])               # a sliver chunk 0.009-0.0099
    vol = np.array([0.004, 0.005, 0.003, 0.0101])                 # m^3 per chunk; the sliver's rate 3.33 m^3/d
    cum = np.concatenate([[0.0], np.cumsum(vol)])
    bins = np.array([0.0, 0.01, 0.02])
    b = g.binned(t, cum, bins)
    assert b.sum() == pytest.approx(vol.sum(), rel=1e-14)
    assert b[0] == pytest.approx(0.004 + 0.005 + 0.003 + 0.0101 * (0.0001 / 0.0101), rel=1e-12)
    pc = g.per_chunk_peak(t, cum)
    assert pc["dt"] == pytest.approx(0.0009) and pc["peak"] == pytest.approx(0.003 / 0.0009)
    hm = g.hydro_metrics(t, cum, t, 0.5 * cum, bins)
    assert hm["peak"] == pytest.approx(b.max() / 0.01) and hm["max_excess"] == pytest.approx(0.5 * b.max() / 0.01)


def test_sliver_readings():
    g = _g()
    t = np.concatenate([np.arange(0, 0.598, 0.0025), [0.5975, 0.6], 0.6 + np.arange(1, 13) * 0.025])
    t = np.unique(np.round(t, 10))
    spill = np.full(t.size, 0.002); spill[0] = 0.0
    j = int(np.flatnonzero(np.abs(t - 0.6) < 1e-9)[0])
    r = g.sliver_readings(t, spill)
    assert r["i_holds"]
    t2 = t.copy(); t2[j - 1] = 0.5999                               # a sliver of 1e-4 d before the switch
    spill2 = spill.copy(); spill2[j] = 0.004
    r2 = g.sliver_readings(t2, spill2)
    assert not r2["i_holds"] and not r2["ii_holds"]


def test_d_matrix_follows_the_frozen_set():
    g = _g()
    old = g.FROZEN
    try:
        g.FROZEN = None
        with pytest.raises(SystemExit):
            g.d_runs()
        g.FROZEN = dict(M23=True, contact="K1")
        names = [n for n, _lv, _s in g.d_runs()]
        assert names == ["full_L1", "full_L2", "full_L4", "base_L4", "M23_L4", "K_L4"]
        g.FROZEN = dict(M23=True, contact="lumped")
        names = [n for n, _lv, _s in g.d_runs()]
        assert names == ["full_L1", "full_L2", "full_L4", "base_L4"]
    finally:
        g.FROZEN = old


# ---- K2 (built on K-dev's 'vertical wetting under K1') ----------------------------------------------------------------
def _contour(contact):
    w = _ladder()
    import w4b1f_loam as fl
    cfg = fl._rep_cfg()
    host = fl.FieldHost(cfg, fl.rep_ic(cfg))
    c, net, info, _r, _d = w.coupler_for(cfg, "contour", 0.0947, host, mapping="layers", elevation=True, profile="discrete", contact=contact)
    return c, net, cfg, host


def test_k2_with_no_convergence_is_k1_and_the_source_feeds_the_seepage_columns_only():
    c1, net, cfg, h1 = _contour("K1")
    c2, _n, _c, h2 = _contour("K2")
    V = net.V_max() * 0.4
    for _ in range(3):
        E1, *_ = c1._advance_submodels(1.0 / 288, V, c1.contacts(V))
        E2, *_ = c2._advance_submodels(1.0 / 288, V, c2.contacts(V))
    assert np.array_equal(E1, E2) and np.array_equal(c1.k1.psi, c2.k1.psi)
    assert np.all(c2.k1.I_src == 0.0)
    h2.vconv = np.full((cfg.nz, cfg.ny, cfg.nx), 3.0)               # strong wetting from above everywhere
    for _ in range(6):
        cts = c2.contacts(V)
        E3, Ew3, Ed3, *_ = c2._advance_submodels(1.0 / 288, V, cts)
        cts1 = c1.contacts(V)
        c1._advance_submodels(1.0 / 288, V, cts1)
    seep = np.concatenate([cts[k][4]["kind"] for k in range(net.n)]) == 2
    assert np.all(c2.k1.I_src[seep] == pytest.approx(3.0 * 6 / 288 * 0.375)) and np.all(c2.k1.I_src[~seep] == 0.0)
    assert np.all(c2.k1.psi[seep, 0] > c1.k1.psi[seep, 0] + 0.05)  # the source wets the near-wall soil of the dry columns
    assert np.array_equal(c2.k1.psi[~seep], c1.k1.psi[~seep])       # and nothing else
    assert c2.k1.ledger_closure().max() <= 1e-6


def test_vertical_convergence_and_the_resolved_mapping():
    w = _ladder()
    import w4b1f_loam as fl
    from pids_network.sidecar import parflow_host as ph
    cfg = fl._rep_cfg()
    vz = np.zeros((cfg.nz + 1, cfg.ny, cfg.nx)); vz[5] = 0.2; vz[6] = -0.1          # cell 5: in 0.2 from below, out -0.1 at its top
    vc = ph.vertical_convergence(cfg, vz)
    assert vc[5, 0, 0] == pytest.approx((0.2 + 0.1) / 0.0625) and vc[4, 0, 0] == pytest.approx(-0.2 / 0.0625)
    assert vc[6, 0, 0] == pytest.approx(-0.1 / 0.0625) and np.count_nonzero(vc) == 3 * cfg.ny * cfg.nx
    res = np.zeros((cfg.nz + 1, cfg.ny, 4 * cfg.nx)); res[5, :, 0:4] = 0.4             # one represented cell's footprint
    frames = [dict(velz=np.zeros_like(res)), dict(velz=res)]                         # frame 0: ParFlow's zero initial frame
    out = fl.resolved_vconv(frames, cfg, 0.0625)
    assert np.array_equal(out[0], out[1])
    assert out[1][5, 0, 0] == pytest.approx(0.4 / 0.0625) and out[1][4, 0, 0] == pytest.approx(-0.4 / 0.0625) and out[1][5, 0, 1] == 0.0


# ---- the Codex review's partitions (record §11, 2026-10-04) -------------------------------------------------------
def _box_frames(nz=3, ny=4, nx=5, box=(0, 1, 1, 2), heads=(None, 0.8, 1.6)):
    """Synthetic frames on a 1 m grid: per-layer side-wall rates (+ = out of the box) set through velx; frame 0 all zero
    (ParFlow's initial frame), the fill head per frame set through the box's pressure."""
    r0, r1, c0, c1 = box
    zc = (np.arange(nz) + 0.5)[:, None, None] * np.ones((nz, ny, nx))
    frames = []
    for i, h in enumerate(heads):
        velx, vely, velz = np.zeros((nz, ny, nx + 1)), np.zeros((nz, ny + 1, nx)), np.zeros((nz + 1, ny, nx))
        if i > 0:
            for k in range(nz):
                velx[k, r0:r1 + 1, c1 + 1] = (k + 1) * i        # side_hi: + out
                velx[k, r0:r1 + 1, c0] = 0.5 * i                 # side_lo: + into the box (-> a gain of 0.5 i per row)
        press = -np.ones((nz, ny, nx))
        if h is not None:
            press[:, r0:r1 + 1, c0:c1 + 1] = np.where(zc[:, r0:r1 + 1, c0:c1 + 1] < h, h - zc[:, r0:r1 + 1, c0:c1 + 1], -0.5)
        frames.append(dict(t=0.1 * i, press=press, satur=np.ones((nz, ny, nx)), velx=velx, vely=vely, velz=velz))
    geom = dict(dx=1.0, dy=1.0, dz=1.0, dzs=np.ones(nz), por=np.full((nz, ny, nx), 0.4), ss=np.zeros((nz, ny, nx)),
                vol=np.ones((nz, ny, nx)), zc=zc, psi0=-np.ones((nz, ny, nx)))
    return frames, box, geom


def test_wall_layer_partition_reproduces_the_meter_and_splits_it():
    g = _g()
    import w4b1f_loam as fl
    frames, box, geom = _box_frames()
    m = fl.phase_meter(frames, box, geom)
    p = g.wall_layer_partition(frames, box, geom, h_ae=-0.25, bands={"0": [0], "1-2": [1, 2]})
    assert p["all"] == pytest.approx(m["W"], abs=1e-15)
    assert p["wet"] + p["dry"] == pytest.approx(m["W"], abs=1e-15) and p["wet"] == pytest.approx(m["W_wet"], abs=1e-15)
    assert p["top"] + p["below_top"] == pytest.approx(p["all"], abs=1e-15)
    assert sum(p["per_layer"]) == pytest.approx(p["all"], abs=1e-15)
    assert sum(p["bands"].values()) == pytest.approx(p["all"], abs=1e-15)
    # per layer: frame 0 takes frame 1's rates (2 rows x ((k + 1) - 0.5) x i); trapezoid over 0.1-d frames with i = 1, 1, 2
    per = [2 * ((k + 1) - 0.5) * (0.1 * (1 + 1) / 2 + 0.1 * (1 + 2) / 2) for k in range(3)]
    assert np.allclose(p["per_layer"], per, atol=1e-15)
    assert p["top"] == pytest.approx(per[2]) and p["below_top"] == pytest.approx(per[0] + per[1])
    # K1's fringe: above it = zc > head - h_ae (head 0.8: zc 1.5, 2.5 above 1.05; head 1.6: zc 2.5 above 1.85); no head -> all
    w = np.array([2 * ((k + 1) - 0.5) for k in range(3)])
    above = [w * 1, w * 1 * np.array([0, 1, 1]), w * 2 * np.array([0, 0, 1])]          # frames 0 (= frame 1's rates, no head), 1, 2
    series = [a[:2].sum() for a in above]
    want = 0.1 * (series[0] + series[1]) / 2 + 0.1 * (series[1] + series[2]) / 2
    assert p["above_fringe_below_top"] == pytest.approx(want, abs=1e-15)
    assert p["above_fringe_below_top"] + p["fringe_or_wet_below_top"] == pytest.approx(p["below_top"], abs=1e-15)
    assert p["by_wall"]["side_lo"]["all"] < 0 < p["by_wall"]["side_hi"]["all"]


def test_curve_gap_on_the_union_of_both_time_axes():
    g = _g()
    ctl_r = (np.array([0.0, 0.5, 1.0]), np.array([0.0, 5.0, 6.0]))
    feat_r = (np.array([0.0, 0.5, 1.0]), np.array([0.0, 1.0, 2.0]))            # reduction 0, 4, 4
    ctl_x = (np.array([0.0, 0.25, 1.0]), np.array([0.0, 4.0, 7.0]))
    feat_x = (np.array([0.0, 0.25, 1.0]), np.array([0.0, 1.0, 4.0]))           # reduction 0, 3, 3
    c = g.curve_gap((ctl_r, feat_r), (ctl_x, feat_x))
    # on the union {0, 0.25, 0.5, 1}: rep 0, 2, 4, 4; res 0, 3, 3, 3 -> the largest |gap| 1.0 at 0.25 (first of the ties)
    assert c["n"] == 4 and c["max_abs"] == pytest.approx(1.0) and c["t"] == pytest.approx(0.25) and c["signed"] == pytest.approx(-1.0)


def test_flag_table_reads_the_booked_flags():
    g = _g()
    z = dict(times=np.array([0.0, 0.1, 0.2, 0.3]), fb_flag=np.array([False, False, True, False]),
             fb_resid=np.array([0.0, 0.5, 3.2, 0.1]), fb_iters=np.array([0, 3, 8, 2]), fb_halvings=np.array([0, 0, 2, 0]))
    t = g.flag_table(z)
    assert t["count"] == 1 and t["chunks"] == 3
    assert t["flagged"] == [dict(index=2, t_end=0.2, resid=3.2, iters=8, halvings=2)]


def test_barrier_counts(tmp_path):
    from parflow.tools.io import write_pfb
    g = _g()
    a = np.ones((2, 3, 4))
    a[0, 1, 2] = a[1, 1, 2] = 1e-6
    write_pfb(str(tmp_path / "fbx.pfb"), a, dx=1.0, dy=1.0, dz=1.0)
    write_pfb(str(tmp_path / "fby.pfb"), np.ones((2, 3, 4)), dx=1.0, dy=1.0, dz=1.0)
    b = np.ones((2, 3, 4)); b[0, 0, 0] = 1e-6
    write_pfb(str(tmp_path / "fbz.pfb"), b, dx=1.0, dy=1.0, dz=1.0)
    assert g.barrier_counts(str(tmp_path)) == dict(fbx=2, fby=0, fbz=1)


def test_paired_decomposition_closes_and_names_the_footprint_parts():
    g = _g()
    rep = dict(f=dict(sealed=0.0, sump_top=0.4, tail=2.0, outside=10.0, pond=0.3, network=20.0),
               c=dict(sealed=4.0, sump_top=0.4, tail=2.0, outside=10.5, pond=0.2))
    res = dict(f=dict(fill=21.0, outside=10.2, pond=0.1),
               c=dict(fill_sealed=4.0, fill_top=0.5, fill_tail=2.2, outside=10.4, pond=0.3))
    d = g.paired_decomposition(rep, res)
    P_rep = (rep["f"]["sealed"] + rep["f"]["sump_top"] + rep["f"]["tail"] + rep["f"]["outside"] + rep["f"]["network"] + rep["f"]["pond"]) \
        - (rep["c"]["sealed"] + rep["c"]["sump_top"] + rep["c"]["tail"] + rep["c"]["outside"] + rep["c"]["pond"])
    P_res = (res["f"]["fill"] + res["f"]["outside"] + res["f"]["pond"]) \
        - (res["c"]["fill_sealed"] + res["c"]["fill_top"] + res["c"]["fill_tail"] + res["c"]["outside"] + res["c"]["pond"])
    assert d["P_rep"] == pytest.approx(P_rep) and d["P_res"] == pytest.approx(P_res)
    parts = ("network_vs_fill", "footprint_sealed", "footprint_top", "footprint_tail", "outside", "pond")
    assert sum(d[k] for k in parts) == pytest.approx(P_rep - P_res, abs=1e-12)
    assert d["network_vs_fill"] == pytest.approx(20.0 - 21.0)
    assert d["footprint_sealed"] == pytest.approx((0.0 - 4.0) + 4.0)          # sealed on both sides
    assert d["footprint_top"] == pytest.approx((0.4 - 0.4) + 0.5)             # the host keeps the top cell's loam
    assert d["footprint_tail"] == pytest.approx((2.0 - 2.0) + 2.2)            # ... and the rows without a sump cell
