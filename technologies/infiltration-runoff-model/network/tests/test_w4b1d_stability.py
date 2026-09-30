"""W4b-1d (prereg 2026-09-29): D2 the linear two-node model of the sequential wall coupling; the D1 metrics on
synthetic series; M15/M16 the feedback loop on mock hosts (P1', M-mock); the reducer's rules."""
import numpy as np
import pytest

from pids_network.sidecar.interface_stability import (TwoNode, aitken_omega, sequential_roots, growth_ratio, alternating_amplitude,
                                                       sign_flips, oscillation_metrics)


# ---- D2: the linear model (prereg §2.2, §3 D2) --------------------------------------------------------------------

@pytest.mark.parametrize("G", [0.3, 0.8, 1.7, 5.0])
def test_D2_sequential_differences_alternate_with_ratio_minus_g_rc_on_the_pure_conductive_case(G):
    """Delta E_{n+1} = -g r_c Delta E_n exactly when the fill and the ring are pinned (C_f = inf, C_h = None)."""
    m = TwoNode(C_f=np.inf, g=1.3, C_h=None, b=0.0, r_c=G / 1.3)
    _h, _p, E = m.run("sequential", h0=1.0, psi0=0.0, T=8.0, dt=1.0)
    dE = np.diff(E)
    ratios = dE[1:] / dE[:-1]
    assert np.allclose(ratios, -G, atol=1e-10), ratios
    if G > 1:
        assert np.all(np.abs(dE[1:]) > np.abs(dE[:-1]))                 # growth
    else:
        assert np.all(np.abs(dE[1:]) < np.abs(dE[:-1]))                 # decay toward the fixed point
        assert abs(E[-1] - 1.3 * 1.0 / (1.0 + G)) < 0.1 * abs(E[0])      # E* = g h / (1 + g r_c)


def test_D2_threshold_is_G_equal_one_and_the_conductive_gain_does_not_shrink_with_the_chunk():
    m = TwoNode(C_f=np.inf, g=2.0, C_h=None, b=0.0, r_c=0.6)           # G = 1.2
    for dt in (1.0, 0.5, 0.25):
        _h, _p, E = m.run("sequential", 1.0, 0.0, T=8.0, dt=dt)
        rho, n0, npk = growth_ratio(E)
        assert n0 >= 0 and rho == pytest.approx(1.2, abs=1e-9), (dt, rho)   # level-independent (conductive)
    mc = TwoNode(C_f=np.inf, g=2.0, C_h=0.5, b=0.0, r_c=0.0)            # capacitive: G = g dt / C_h = 4 dt
    rhos = []
    for dt in (0.6, 0.3):
        _h, _p, E = mc.run("sequential", 1.0, 0.0, T=6.0, dt=dt)
        rhos.append(abs(np.diff(E)[1] / np.diff(E)[0]))
    assert rhos[0] == pytest.approx(abs(1 - 2.4), abs=1e-9) and rhos[1] == pytest.approx(abs(1 - 1.2), abs=1e-9), rhos


def test_D2_the_general_sequential_recurrence_is_second_order_and_not_the_prereg_0_formula():
    """Codex W4b-1d review (2026-09-30) finding 5: -(g r_c + g dt/C) is the differences' ratio on the pure conductive
    case only. With the fill pinned and b = 0 the capacitive part gives E_{n+1} = (1 - g dt/C_h) E_n; with both parts
    the recurrence has memory and its characteristic roots (sequential_roots) govern the temporal growth."""
    m = TwoNode(C_f=np.inf, g=1.0, C_h=1.0, b=0.0, r_c=0.0)
    _h, _p, E = m.run("sequential", 1.0, 0.0, T=2.0, dt=0.25)
    assert np.allclose(E[1:] / E[:-1], 0.75, atol=1e-12), E                   # +0.75, not -(0 + 0.25)
    _h, _p, E = m.run("sequential", 1.0, 0.0, T=9.6, dt=1.2)
    assert np.allclose(E[1:] / E[:-1], -0.2, atol=1e-12), E                   # decays although g dt/C_h = 1.2 > 1 ...
    F = m.fixed_point_map(1.0, 0.0, 1.2)
    x, norms = np.array([1.0, 0.0]), []
    for _ in range(4):
        out, _E = F(x); norms.append(float(np.abs(out - x).max())); x = out
    assert norms[-1] > norms[0] > 1.0, norms                                   # ... while the within-chunk plain map diverges
    g, Ch, rc, dt = 1.0, 1.0, 0.4, 0.25
    a, br = g * dt / Ch, g * rc
    m2 = TwoNode(C_f=np.inf, g=g, C_h=Ch, b=0.0, r_c=rc)
    _h, _p, E = m2.run("sequential", 1.0, 0.0, T=2.5, dt=dt)
    assert np.allclose(E[2:], (1 - a - br) * E[1:-1] + br * E[:-2], atol=1e-12)   # the memory recurrence, exactly
    roots = sequential_roots(g, Ch, rc, dt)
    assert np.allclose(sorted(roots), sorted(np.roots([1.0, -(1 - a - br), -br])))
    assert not np.isclose(max(abs(roots)), a + br), (roots, a + br)           # the growth is not the sum of the gains (0.65)
    assert np.allclose(sequential_roots(2.0, None, 0.6, 1.0), [-1.2])          # the registered conductive clause: -g r_c


@pytest.mark.parametrize("G", [0.5, 2.0, 5.0, 20.0])
def test_D2_plain_iteration_diverges_above_one_and_aitken_converges_in_four(G):
    m = TwoNode(C_f=np.inf, g=1.0, C_h=None, b=0.0, r_c=G)
    _h, _p, E_star = m.step_implicit(1.0, 0.0, dt=1.0, far="end")
    tol_rel = 0.005
    scale = np.array([1.0, tol_rel * max(abs(E_star), 1e-6) * G])       # psi_read scaled by tol_rel |E| r_c (the coupler's rule)
    x, E, it, norms, ok = m.iterate_implicit(1.0, 0.0, dt=1.0, far="end", relax=None, max_iter=12, tol=1.0, scale=scale)
    if G > 1:
        assert not ok and norms[-1] > norms[0], norms                  # plain: divergence
    else:
        assert ok
    x, E, it, norms, ok = m.iterate_implicit(1.0, 0.0, dt=1.0, far="end", relax="aitken", omega0=0.5, max_iter=12, tol=1.0, scale=scale)
    assert ok, (G, it, norms)
    if G <= 5.0:
        assert it <= 4, (G, it, norms)                                  # the registered clause
    else:
        # prereg §7 deviation 1: at G = 20 the registered clamp (omega >= 0.05 > 1/21) makes the relaxed map contract by
        # 0.05 per iteration instead of landing in one step -- 6 iterations, converged; the registered miss stands
        assert it == 6, (G, it, norms)
    assert abs(E - E_star) <= tol_rel * abs(E_star) * 1.01, (E, E_star)


def test_D2_end_reading_damps_the_stiff_ring_where_the_mid_reading_rings():
    """b dt / C_h = 20 and g / b = 20 (clarification, prereg §7): the ring equilibrates within the chunk and the wall
    dominates its balance. The chunk map psi -> psi_next is affine; its slope is the mode's amplification."""
    b, dt = 1.0, 1.0
    m = TwoNode(C_f=np.inf, g=20.0 * b, C_h=b * dt / 20.0, b=b, r_c=0.0)
    amp = {}
    for far in ("end", "mid"):
        p1 = [m.step_implicit(1.0, psi0, dt, far=far)[1] for psi0 in (0.0, 0.1)]
        amp[far] = (p1[1] - p1[0]) / 0.1
    assert abs(amp["end"]) <= 0.1, amp
    assert abs(amp["mid"]) >= 0.8 and amp["mid"] < 0, amp
    a_exact = np.exp(-(m.g + b) * dt / m.C_h)                           # the true decay of the ring toward the wall
    assert a_exact < 1e-100


def test_D2_sequential_and_end_schemes_are_first_order_on_a_smooth_case():
    m = TwoNode(C_f=1.0, g=1.0, C_h=1.0, b=1.0, r_c=0.3)
    hT, pT = m.exact(1.0, 0.0, T=2.0)
    for scheme in ("sequential", "implicit"):
        errs = []
        for dt in (0.1, 0.05, 0.025):
            h, p, _E = m.run(scheme, 1.0, 0.0, T=2.0, dt=dt, far="end")
            errs.append(max(abs(h - hT), abs(p - pT)))
        r1, r2 = errs[1] / errs[0], errs[2] / errs[1]
        assert 0.4 <= r1 <= 0.6 and 0.4 <= r2 <= 0.6, (scheme, errs)


def test_aitken_update_is_exact_on_a_scalar_affine_map():
    G = 3.0
    F = lambda x: 1.0 - G * x                                            # slope -G, fixed point 1 / (1 + G)
    x, om, r_prev = 0.0, 0.5, None
    for _ in range(2):
        r = np.array([F(x) - x])
        if r_prev is not None:
            om = aitken_omega(om, r_prev, r)
        x = x + om * r[0]; r_prev = r
    assert om == pytest.approx(1.0 / (1.0 + G)) and x == pytest.approx(1.0 / (1.0 + G), abs=1e-12)


# ---- the D1 metrics on synthetic series ------------------------------------------------------------------------------

def test_D1_metrics_recover_a_known_growth_ratio_and_read_a_smooth_series_as_quiet():
    n = np.arange(12)
    alt = 0.01 * (-1.7) ** n                                             # alternating, growing by 1.7 per chunk
    w = 0.2 + alt                                                         # on a positive mean the sign flips once |alt| > 0.2
    m = oscillation_metrics(w)
    assert m["rho"] == pytest.approx(1.7, rel=1e-9), m
    assert m["flips"] >= 4 and m["growing_from"] >= 0
    smooth = 0.05 * np.exp(-np.arange(20) / 5.0)
    ms = oscillation_metrics(smooth)
    assert ms["flips"] == 0 and np.isnan(ms["rho"]) and ms["alt_amplitude_last_third"] < 1e-4
    vol = smooth * (1 / 48.0)
    assert oscillation_metrics(vol, dts=np.full(20, 1 / 48.0))["amplitude_max"] == pytest.approx(0.05)
    assert sign_flips([1, -1, 1, 1]) == 2 and alternating_amplitude([1, -1, 1]).tolist() == [1.0]


# ---- M15 / M16: the interface loop on mock hosts (prereg §3 P1', M-mock; §4) --------------------------------------------

from pids_network.sidecar.coupler import Coupler                      # noqa: E402
from pids_network.sidecar import parflow_host as ph                    # noqa: E402
from test_w4b_extensions import HydrostaticHost, _ladder, _levels_at_table, ROWS_SEG   # noqa: E402


class RespondingHost(HydrostaticHost):
    """The hydrostatic mock with a CONDUCTIVE ring response (prereg §2.4, §4): after a chunk, every ring column's
    pressure in row j is the hydrostatic profile plus clip(r_c[j] * Q_j), Q_j the chunk's kernel source rate in that
    row [m^3/d] -- the lateral drop between the source cells and the ring, felt within the chunk. The surface is
    ignored (no pond, no capture: a returned overflow is dropped). snapshot/restore for the interface loop."""
    def __init__(self, cfg, wt_depth, r_c, kernel_cols, ring_cols, clip=0.2):
        super().__init__(cfg, wt_depth)
        self.hyd = self.press.copy()
        self.r_c = np.asarray(r_c, float)                             # per row
        self.kernel_cols, self.ring_cols, self.clip = list(kernel_cols), list(ring_cols), float(clip)
        self.Q_rows = np.zeros(cfg.ny)

    def run_chunk(self, dt, top, src):
        src = np.asarray(src, float)
        Q = src[:, :, self.kernel_cols].sum(axis=(0, 2)) if src.ndim == 3 else src[:, self.kernel_cols].sum(axis=1)
        self.Q_rows = Q
        self.press = self.hyd.copy()
        for j in range(self.cfg.ny):
            resp = float(np.clip(self.r_c[j] * Q[j], -self.clip, self.clip))
            for i in self.ring_cols:
                self.press[:, j, i] += resp
        self.t += dt

    def snapshot(self):
        return dict(press=self.press.copy(), t=self.t, Q=self.Q_rows.copy())

    def restore(self, snap, reason="policy"):
        self.press, self.t, self.Q_rows = snap["press"].copy(), snap["t"], snap["Q"].copy()


def _chain(kind, soil, wt_depth, S_drain, host=None, **kw):
    w = _ladder()
    from dataclasses import replace
    base = w.box(kind, soil, 0.25, sumps=True)
    cfg = replace(base, sx=0.0, sy=0.0, pad=None) if kind == "pad" else replace(base, sx=0.0, sy=0.0, toe_drop=0.0)
    host = HydrostaticHost(cfg, wt_depth) if host is None else host(cfg)
    net, ss, sk, zr, sp, ff, info, rt = w.chain(cfg, kind, S_drain)
    c = Coupler(host, net, ss, sk, zr, submodel=dict(soil=ph.vg_of(cfg), n=96, r_out=0.5), far_field=ff, entry_gate=True,
                mapping="layers", return_to=rt, **kw)
    return c, net, cfg, host


def _drain_down_fb(dt_h, feedback, t_end=10.0 / 288.0):
    c, net, cfg, _h = _chain("pad", "loam", 0.23, 0.21, feedback=feedback)    # fill 0.8 D, table 0.10 m lower (P1's case)
    c.dt_h = dt_h
    V0 = net.V_max() * 0.8
    res = c.run(t_end=t_end, rain=lambda t: 0.0, V0=V0)
    return float(V0.sum() - res.V_seg[-1].sum()), res, c


def test_P1_prime_the_policy_reproduces_the_W4b1c_fixed_point_with_its_residual_measured():
    """P1' (prereg §3): every chunk's fresh residual <= 1 (scaled), flagged 0, halvings 0, and the drained volumes within
    5e-5 m^3 of W4b-1c's Picard values 0.018436 / 0.018433 / 0.018410."""
    got = []
    for dt, ref in ((1 / 288, 0.018436), (1 / 576, 0.018433), (1 / 1152, 0.018410)):
        d, res, c = _drain_down_fb(dt, dict(host=False))
        got.append(d)
        assert abs(d - ref) < 5e-5, (dt, d, ref)
        assert np.all(res.fb_resid[1:] <= 1.0) and res.fb_flag[1:].sum() == 0 and res.fb_halvings[1:].sum() == 0
        assert res.fb_iters[1:].max() <= 8 and res.fb_iters[1:].min() >= 1
        L = res.ledger
        moved = abs(L["exchange"]) + abs(L["Q_outlet"])
        assert abs(L["resid"] - L["exchange"]) <= 1e-9 * max(moved, 1e-9)          # the mock books no storage
        assert L["feedback_flagged"] == 0 and L["feedback_halvings"] == 0
    print("P1':", got)


def test_the_booked_iterate_residual_is_its_own_outputs():
    """The residual reported for a chunk is recomputed from the accepted iterate's inputs and outputs, and those outputs
    ARE the booked network solve (V_end) and the host's standing state (the far pressures) -- fresh by construction."""
    ring, kern = (4, 8), (5, 6, 7)
    make = lambda cfg: RespondingHost(cfg, 0.23, r_c=np.full(cfg.ny, 0.3), kernel_cols=kern, ring_cols=ring)
    c, net, cfg, host = _chain("pad", "loam", 0.23, 0.21, host=make, feedback=dict(host=True))
    c.dt_h = 1 / 48
    res = c.run(t_end=3 / 48, rain=lambda t: 0.0, V0=net.V_max() * 0.8)
    last = c.fb_last
    tol_p = c.feedback["tol_p"]
    r = np.concatenate([(net.h_of_V(last["V_mid_out"]) - net.h_of_V(last["V_mid"])) / tol_p]
                       + [(last["Psi_out"][sid] - last["Psi"][sid]) / tol_p for sid in last["Psi"]])
    assert float(np.abs(r).max()) == pytest.approx(res.fb_resid[-1], rel=1e-12)
    assert np.allclose(last["V_mid_out"], 0.5 * (res.V_seg[-2] + res.V_seg[-1]), atol=1e-15)
    for sid, arr in last["Psi_out"].items():
        assert np.allclose(arr, c._far_psi(sid), atol=1e-15)              # the accepted host run stands
    assert res.fb_resid[-1] <= 1.0 and res.fb_iters[-1] >= 2               # the response makes iterate 0 miss


def test_a_tight_pressure_scale_forces_a_second_iterate_on_every_chunk():
    """With tol_p = 1e-12 no chunk is accepted at iterate 0 (the residual is never exactly zero); the acceptance of iterate
    0 -- the sequential scheme -- at the registered 0.2 mm is read on the M-mock run's tail (below). (A chain at or 1 mm
    above its table is NOT a sub-tolerance case for the first chunk: the sub-model's start-up transient against its
    uniform initial profile moves the head 2.4-2.5 mm in a 5-min chunk.)"""
    c, net, cfg, _h = _chain("pad", "loam", 0.23, 0.21, feedback=dict(host=False, tol_p=1e-12))
    c.dt_h = 1 / 288
    res = c.run(t_end=2 / 288, rain=lambda t: 0.0, V0=_levels_at_table(net, "pad", np.full(cfg.ny, 0.23)))
    assert np.all(res.fb_iters[1:] >= 2), res.fb_iters


def test_the_rule_at_the_limit_halves_then_flags_and_the_options_are_exclusive():
    def run(**fb):
        c, net, cfg, _h = _chain("pad", "loam", 0.23, 0.21, feedback=dict(host=False, tol_p=1e-15, max_iter=1, **fb))
        c.dt_h = 1 / 288
        return c.run(t_end=2 / 288, rain=lambda t: 0.0, V0=net.V_max() * 0.8), c
    res, c = run(on_limit="halve", max_halvings=2)
    assert res.fb_halvings[1] == 2 and bool(res.fb_flag[1]) and res.times[1] == pytest.approx(1 / 288 / 4, rel=1e-6)
    assert res.ledger["feedback_flagged"] >= 1 and len(c.fb_log) >= 1 and c.fb_log[0]["halvings"] == 2
    res, c = run(on_limit="flag")
    assert res.fb_halvings[1] == 0 and bool(res.fb_flag[1]) and res.times[1] == pytest.approx(1 / 288, rel=1e-9)
    with pytest.raises(ValueError):
        _chain("pad", "loam", 0.23, 0.21, feedback=dict(host=False), picard=dict(max_iter=3, tol=0.02))
    with pytest.raises(ValueError):
        w = _ladder()
        from dataclasses import replace
        cfg = replace(w.box("pad", "loam", 0.25, sumps=True), sx=0.0, sy=0.0, pad=None)
        net, ss, sk, zr, sp, ff, info, rt = w.chain(cfg, "pad", 0.21)
        Coupler(HydrostaticHost(cfg, 0.23), net, ss, sk, zr, submodel=dict(soil=ph.vg_of(cfg), n=96, r_out=0.5), far_field=ff,
                entry_gate=True, mapping="band", return_to=rt, feedback=dict(host=False))


def _calibrate_g(chunks=1):
    """The chunk-effective wall conductance per segment [m^2/d] from one 30-min chunk on the plain hydrostatic host with the
    chain 2 cm above its table."""
    c, net, cfg, _h = _chain("pad", "loam", 0.25, 0.21)
    c.dt_h = 1 / 48
    V0 = np.array([seg.V_of_h(seg.z_bed + seg.D - 0.25 + 0.02) for seg in net.segments])
    res = c.run(t_end=chunks / 48, rain=lambda t: 0.0, V0=V0)
    E, head, far = res.seg_wet[1], res.seg_head[1], res.seg_psi_far[1]
    g = E / (head - far)
    return g, net, cfg


def test_M_mock_the_sequential_coupling_alternates_on_a_responding_host_and_the_interface_loop_does_not():
    """M-mock (prereg §3): g r_c ~ 2 per row; 20 recession-length chunks; sequential: >= 80 % of the transitions flip sign
    with a growing envelope; M15+M16: <= 2 flips after chunk 2, flagged 0 (converged within max_iter = 8, no halving; the
    counts reported -- prereg §7 deviation 6, re-registered from "iterations <= 6"), the ledger closes."""
    g, net0, cfg0 = _calibrate_g()
    r_c = np.zeros(cfg0.ny)
    for k, rows in enumerate(ROWS_SEG["pad"]):
        for j in rows:
            r_c[j] = 2.0 / max(float(g[k]), 1e-9)
    ring, kern = (4, 8), (5, 6, 7)
    make = lambda cfg: RespondingHost(cfg, 0.25, r_c=r_c, kernel_cols=kern, ring_cols=ring)
    out = {}
    for label, fb in (("sequential", None), ("feedback", dict(host=True))):
        c, net, cfg, host = _chain("pad", "loam", 0.25, 0.21, host=make, feedback=fb)
        c.dt_h = 1 / 48
        V0 = np.array([seg.V_of_h(seg.z_bed + seg.D - 0.25 + 0.02) for seg in net.segments])
        res = c.run(t_end=20 / 48, rain=lambda t: 0.0, V0=V0)
        w = res.exchange_wet[1:]
        out[label] = dict(w=w, m=oscillation_metrics(w), res=res, c=c)
    ms, mf = out["sequential"]["m"], out["feedback"]["m"]
    print("M-mock sequential:", np.round(out["sequential"]["w"], 4), ms)
    print("M-mock feedback:", np.round(out["feedback"]["w"], 4), mf, "iters", out["feedback"]["res"].fb_iters[1:])
    assert ms["flip_fraction"] >= 0.8, ms
    assert ms["alt_amplitude_thirds"][2] > ms["alt_amplitude_thirds"][0], ms      # the envelope grows (to the mock's clip)
    wf = out["feedback"]["w"]
    assert sign_flips(wf[2:]) <= 2, wf
    rf = out["feedback"]["res"]
    assert rf.fb_flag[1:].sum() == 0 and np.all(rf.fb_resid[1:] <= 1.0)
    # prereg §7 deviation 4: the registered clause "iterations <= 6 per chunk" MISSES on chunk 3 (7: the Aitken weight at
    # the registered clamp floor 0.05 from the fourth iterate); the miss stands and the §5 stop rule fired -- pinned
    assert rf.fb_iters[1:].max() == 7 and int(rf.fb_iters[1:][2]) == 7 and rf.fb_iters[1:].mean() <= 4.0, rf.fb_iters[1:]
    # prereg §7 deviation 6: the clause re-registered as "flagged 0 (converged within max_iter 8, no halving), counts reported"
    assert rf.fb_iters[1:].max() <= 8 and rf.fb_halvings[1:].sum() == 0 and rf.fb_flag[1:].sum() == 0
    assert (rf.fb_iters[1:] == 1).sum() >= 3 and np.all(rf.fb_resid[1:][rf.fb_iters[1:] == 1] <= 1.0)   # iterate 0 accepted on the tail
    L = rf.ledger
    moved = abs(L["exchange"]) + abs(L["Q_outlet"])
    assert abs(L["resid"] - L["exchange"]) <= 1e-9 * max(moved, 1e-9)
    assert L["feedback_host_restores"] == int(rf.fb_host_restores[1:].sum()) and L["feedback_host_restores"] >= 1


# ---- the reducer's rules (prereg §2.6) on synthetic summaries ------------------------------------------------------------

def test_evaluate_c1d_rules_and_the_driver_metrics():
    w = _ladder()
    def r(**kw):
        return {l: dict(coupled=dict(exchange_wet_rec_m3=v[0], dS_network_m3=v[1], pending_m3=v[2], gap_m3=v[3],
                                     V_storm_end_m3=v[4], exchange_wet_storm_m3=v[5], exchange_dry_m3=v[6], runoff_m3=v[7]))
                for l, v in kw.items()}
    # recession set within tol_sci without a trend: pass; a storm quantity failing does not touch the recession claim
    d = r(L1=(0.010, 0.200, 0.004, 0.100, 0.150, 0.080, 0.0, 0.900), L2=(0.0115, 0.2012, 0.004, 0.1004, 0.180, 0.080, 0.0, 0.900),
          L4=(0.0122, 0.2010, 0.004, 0.1006, 0.200, 0.080, 0.0, 0.900))
    c = w.evaluate_c1d(d)
    assert c["complete"] and c["pass_recession"] and c["recession"]["exchange_wet_rec_m3"]["pass_"]
    assert not c["storm"]["V_storm_end_m3"]["pass_"] and not c["storm_all_pass_no_claim"]
    # d2 above tol_sci with d2 > 0.6 d1: fail; the runoff tolerance is 1.0 L on V2b
    d = r(L1=(0.010, 0.200, 0.004, 0.100, 0.15, 0.08, 0.0, 0.9), L2=(0.014, 0.200, 0.004, 0.100, 0.15, 0.08, 0.0, 0.9),
          L4=(0.017, 0.200, 0.004, 0.1015, 0.15, 0.08, 0.0, 0.9))
    c = w.evaluate_c1d(d)
    assert not c["recession"]["exchange_wet_rec_m3"]["pass_"] and not c["recession"]["gap_m3"]["pass_"] and not c["pass_recession"]
    assert c["recession"]["gap_m3"]["tol_sci"] == pytest.approx(0.001)
    assert w.evaluate_c1d({"L1": d["L1"]})["complete"] is False
    # the run-level metrics: a smooth recession reads quiet, an alternating one reads its ratio
    t = np.concatenate([[0.0], np.cumsum(np.full(40, 1 / 48.0))]) + 0.0
    t = 0.6 - 4 / 48.0 + t                                              # 4 storm chunks then 36 recession chunks
    ex = np.zeros(41); ex[5:] = 0.05 * np.exp(-np.arange(36) / 10.0)
    m = w.osc_metrics(t, ex)
    assert m["flips"] == 0 and m["alt_amplitude_last_third"] < 1e-3
    ex2 = ex.copy(); ex2[5:] += 0.001 * (-1.5) ** np.arange(36)
    m2 = w.osc_metrics(t, ex2)
    assert m2["rho"] == pytest.approx(1.5, rel=0.05) and m2["flip_fraction"] > 0.5
    assert w.FEEDBACK_1D["tol_p"] == 2e-4 and w.FEEDBACK_1D["host"] is True and w.FEEDBACK_1D["max_iter"] == 8


def test_evaluate_w4b1d_runs_applies_the_registered_clauses():
    w = _ladder()
    osc_quiet = dict(chunks=30, flips=1, flip_fraction=1 / 29, rho=float("nan"), amplitude_max=0.02, alt_amplitude_thirds=[0.01, 0.002, 0.001], alt_amplitude_last_third=0.001)
    osc_loud = dict(chunks=30, flips=25, flip_fraction=25 / 29, rho=1.3, amplitude_max=1.5, alt_amplitude_thirds=[0.3, 0.8, 0.9], alt_amplitude_last_third=0.9)
    def c(osc, **kw):
        base = dict(recession_oscillation=osc, feedback_flagged_rec=0, feedback_flagged=0, resid_over_rain=1e-5, ledger_gap_m3=1e-6,
                    feedback_iters_mean=2.0, feedback_iters_max=4, feedback_halvings=0, feedback_host_restores=100, feedback_resid_max=0.9,
                    wall_s=1000.0, chunks=300, exchange_wet_rec_m3=0.01, dS_network_m3=0.19, pending_m3=0.0, gap_m3=2.99,
                    V_storm_end_m3=0.207, exchange_wet_storm_m3=0.08, exchange_dry_m3=0.0, runoff_m3=3.37, plateau_0p9=0.383,
                    delivery_rainoff_m3=2.68, delivery_rec_m3=0.089, delivery_total_m3=2.77)
        base.update(kw); return base
    ref = dict(exchange_wet_rec_m3=-0.0154, dS_network_m3=0.04364, plateau_0p9=0.3828, delivery_rainoff_m3=2.6827, delivery_rec_m3=0.0890, delivery_total_m3=2.7717)
    res = dict(V2b={"L1f": dict(coupled=c(osc_loud, feedback_flagged=3), dQ_gap_m3=0.178),
                    "L1": dict(coupled=c(osc_quiet), dQ_gap_m3=0.205), "L2": dict(coupled=c(osc_quiet), dQ_gap_m3=0.16),
                    "L4": dict(coupled=c(osc_quiet, exchange_wet_rec_m3=0.0105), dQ_gap_m3=0.162)},
               V2={"L1": dict(coupled=c(osc_quiet, feedback_flagged_rec=1), dQ_gap_m3=0.20)},
               V3={"L1": dict(coupled=c(osc_quiet, exchange_wet_rec_m3=-0.0150, dS_network_m3=0.04370, plateau_0p9=0.3835, feedback_iters_mean=1.2))})
    res["V2b"]["C1d"] = w.evaluate_c1d(res["V2b"])
    g = w.evaluate_w4b1d_runs(res, ref, sensitive=[dict(t_end=0.7, cls="converged in 3 (history not archived)")])
    assert g["R-A"]["prediction_persists"] and g["R-A"]["flagged"] == 3 and g["R-A"]["sensitive"][0]["t_end"] == 0.7
    assert g["R-B"]["pass_"] and all(g["R-B"]["clauses"].values()) and g["R-B"]["host_restores"] == 100
    assert not g["R-E"]["pass_"] and g["R-E"]["clauses"]["flagged_rec"] is False and g["R-E"]["clauses"]["flip_fraction"]
    rf = g["R-F"]
    assert rf["pass_"] and rf["exchange_wet_rec_m3"]["delta"] == pytest.approx(0.0004) and rf["plateau_0p9"]["pass_"] and rf["iters_mean"]["pass_"]
    assert rf["delivery"]["delivery_rec_m3"]["delta"] == pytest.approx(0.0)
    assert g["C1''"]["complete"] and g["C1''"]["recession"]["exchange_wet_rec_m3"]["pass_"]
    assert g["diagnostic_no_claim"]["V2b_arrest"] == dict(level="L4", value=0.162, band=[0.157, 0.167], inside=True, by_level=dict(L1f=0.178, L1=0.205, L2=0.16, L4=0.162))
    assert g["diagnostic_no_claim"]["V2_dQ_gap"]["inside"] is True
    # the R-B amplitude clause alone fails on a loud recession; a 1.2 mm exchange shift fails R-F
    res2 = dict(V2b={"L1": dict(coupled=c(osc_loud), dQ_gap_m3=0.178)}, V3={"L1": dict(coupled=c(osc_quiet, exchange_wet_rec_m3=-0.0142))})
    g2 = w.evaluate_w4b1d_runs(res2, ref)
    assert not g2["R-B"]["pass_"] and not g2["R-B"]["clauses"]["flip_fraction"] and not g2["R-B"]["clauses"]["alt_amplitude"]
    assert not g2["R-F"]["pass_"] and not g2["R-F"]["exchange_wet_rec_m3"]["pass_"]
    assert w.RB_LIMITS == dict(flip_fraction=0.25, alt_amplitude=0.05, resid_over_rain=1e-3, ledger_gap_m3=1e-3) and w.RF_TOL["iters_mean"] == 2.5
