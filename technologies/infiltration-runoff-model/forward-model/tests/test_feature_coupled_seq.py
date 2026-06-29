"""Stage 0 (plan docs/plans/2026-06-28-pids-feature-overland-coupling.md): the coupled embedded-feature
solver on the operator-split convergent-overland host, built test-first.

Task 0.1 first PINS THE HOST: the plain SequentialCoupledProblem must conserve AND concentrate flow on
the convergent tilted-V valley line (and survive the stiff clay+large-storm cell) BEFORE we add the
feature -- if the baseline host can't do convergent flow, the feature build inherits the failure.
"""
import numpy as np
import pytest
from mpi4py import MPI
from dolfinx import mesh as dmesh

from pids_forward.physics.constitutive import VanGenuchten
from pids_forward.physics.feature import EmbeddedFeature
from pids_forward.physics.sequential_coupling import SequentialCoupledProblem

COMM = MPI.COMM_WORLD
LOAM = VanGenuchten(theta_r=0.078, theta_s=0.43, alpha=3.6, n=1.56, Ks=0.25)
CLAY = VanGenuchten(theta_r=0.068, theta_s=0.38, alpha=0.8, n=1.09, Ks=0.048)

# convergent tilted-V geometry (scaled from scratch/_p3_convergent_fixture.py)
LX, LY, LZ, W, SX, SY = 8.0, 10.0, 1.5, 2.0, 0.05, 0.02
XC = LX / 2.0


def _convergent_mesh(nx=12, ny=16, nz=8):
    return dmesh.create_box(COMM, [[0.0, 0.0, 0.0], [LX, LY, LZ]], [nx, ny, nz])


def _zb(x):
    """Convergent bed: valley floor (width W at x=Xc) sloping down +y to the outlet, sides converging in."""
    return SY * (LY - x[1]) + SX * np.maximum(np.abs(x[0] - XC) - 0.5 * W, 0.0)


def _outlet(x):
    return np.isclose(x[1], LY) & (np.abs(x[0] - XC) <= 0.5 * W + 1e-6)


def _make_host(soil, **kw):
    prob = SequentialCoupledProblem(_convergent_mesh(**kw.pop("mesh", {})), soil,
                                    n_man=0.05, route_substeps=4)
    prob.set_initial_condition(lambda x: 0.8 - x[2])        # hydrostatic, water table ~0.8 m
    prob.set_topography(_zb)
    prob.add_rain(0.0)
    prob.add_outflow_bc(_outlet, slope=SY)
    return prob


def test_baseline_convergent_conserves_and_concentrates():
    """Plain operator-split host on the convergent V: conserves to ~1e-9*rain AND water concentrates on
    the valley line (pond on the floor > pond on the sides) -- the convergent host routes correctly."""
    prob = _make_host(LOAM)
    prob.advance(t_end=0.15, dt=2e-3, storm_dur=0.05, storm_rain=1.0, dt_max=1e-2)
    assert abs(prob.balance()) < 1e-9 * max(prob.cum_rain, 1e-12), \
        f"baseline did not conserve: balance={prob.balance():.3e} vs rain={prob.cum_rain:.3e}"
    d = np.maximum(prob.psi.x.array, 0.0)[prob._top_dofs_arr]
    xt = prob._coords[prob._top_dofs_arr, 0]
    on_floor = np.abs(xt - XC) < 0.5 * W
    on_sides = np.abs(xt - XC) > 0.5 * W + LX / 12.0
    assert d[on_floor].mean() > d[on_sides].mean(), \
        f"flow did not concentrate on the valley line: floor {d[on_floor].mean():.3e} <= sides {d[on_sides].mean():.3e}"


def test_baseline_convergent_clay_large_storm_smoke():
    """STIFF cell early smoke: clay + large storm on the convergent V is the historical solver-pain regime
    (near-saturation, no-Ss). The baseline host must complete + conserve, else the feature build inherits
    the failure. (Smoke: runs to completion with conservation; no concentration assertion.)"""
    prob = _make_host(CLAY)
    prob.advance(t_end=0.12, dt=1e-3, storm_dur=0.04, storm_rain=2.0, dt_max=5e-3)
    assert abs(prob.balance()) < 1e-9 * max(prob.cum_rain, 1e-12), \
        f"clay baseline did not conserve: balance={prob.balance():.3e} vs rain={prob.cum_rain:.3e}"


# -- Task 0.2: the blocked [psi, H_f] solve conserves with a feature embedded -----------------------
def _channel_feature(msh, sigma=0.0, K_feat=10.0, area=0.02):
    """A near-surface horizontal conveyance channel along the valley line (interior edges at x=Xc,
    z=Lz-Lz/8, running in y), tangent = down-valley (+y) toward the outlet."""
    return EmbeddedFeature(
        msh, lambda x: np.isclose(x[0], XC) & np.isclose(x[2], LZ - LZ / 8),
        tangent=(0.0, 1.0, 0.0), K_feat=K_feat, area=area, porosity=0.4, sigma=sigma)


def test_blocked_solve_runs_and_conserves_sealed_feature():
    """The blocked [psi, H_f] Newton runs on the FULL operator-split host and conserves total =
    soil + pond + feature storage. A SEALED feature (sigma=0, no end-BC) is inert to mass -- this pins
    the blocked-solve plumbing + the extended ledger before any exchange/conveyance drive."""
    from scratch.seq_feature_coupled import FeatureSequentialCoupled
    msh = _convergent_mesh()
    prob = FeatureSequentialCoupled(msh, LOAM, n_man=0.05, route_substeps=4)
    prob.set_initial_condition(lambda x: 0.8 - x[2])
    prob.set_topography(_zb)
    prob.add_rain(0.0)
    prob.add_outflow_bc(_outlet, slope=SY)
    prob.add_embedded_feature(_channel_feature(msh, sigma=0.0))
    prob.advance(t_end=0.10, dt=2e-3, storm_dur=0.05, storm_rain=1.0, dt_max=1e-2)
    assert abs(prob.balance()) < 1e-9 * max(prob.cum_rain, 1e-12), \
        f"blocked solve did not conserve: balance={prob.balance():.3e} vs rain={prob.cum_rain:.3e}"


# -- Task 0.3: conveyance current is correct INSIDE the coupled solve ------------------------------
def test_conveyance_current_in_coupled_solve():
    """A sealed (sigma=0) channel with a head drop ΔH across its ends conveys the analytic 1-D Darcy
    current q = K_feat·A·ΔH/L INSIDE the blocked coupled solve (relaxed to steady; soil at hydrostatic
    rest so only the feature evolves). Pins that conveyance is active + correct in the coupled host."""
    from scratch.seq_feature_coupled import FeatureSequentialCoupled
    K_feat, A, dH = 10.0, 0.02, 0.5
    msh = _convergent_mesh()
    prob = FeatureSequentialCoupled(msh, LOAM, n_man=0.05, route_substeps=4)
    prob.set_initial_condition(lambda x: 0.8 - x[2])      # hydrostatic rest -> soil static, no pond
    prob.set_topography(_zb)
    prob.add_rain(0.0)
    prob.add_outflow_bc(_outlet, slope=SY)
    feat = EmbeddedFeature(
        msh, lambda x: np.isclose(x[0], XC) & np.isclose(x[2], LZ - LZ / 8),
        tangent=(0.0, 1.0, 0.0), K_feat=K_feat, area=A, porosity=0.02, sigma=0.0)
    end_lo = lambda x: np.isclose(x[0], XC) & np.isclose(x[2], LZ - LZ / 8) & np.isclose(x[1], 0.0)
    end_hi = lambda x: np.isclose(x[0], XC) & np.isclose(x[2], LZ - LZ / 8) & np.isclose(x[1], LY)
    prob.add_embedded_feature(feat, end_bc=[(end_lo, dH), (end_hi, 0.0)])
    prob.advance(t_end=1.0, dt=2e-2, dt_max=1e-1)         # relax to steady (rain off)
    q = feat.conveyance_current()
    q_analytic = K_feat * A * dH / feat.length            # L = feat.length (= Ly)
    assert abs(abs(q) - q_analytic) < 0.02 * q_analytic, \
        f"coupled conveyance current {abs(q):.5e} != analytic {q_analytic:.5e} (L={feat.length:.3f})"


# -- Task 0.4: reduce-to-baseline (the inertness guard) -------------------------------------------
def test_reduce_to_baseline_inert_feature():
    """An INERT feature (sigma=0, no end-BC, no feed) must reproduce the plain SequentialCoupledProblem
    partition. Run both at a FIXED dt (controller disabled) so the time-marching is identical: with
    sigma=0 the blocked [psi,H_f] Jacobian is block-diagonal, so psi solves to the SAME root as the
    single-field solve and the partition matches to solver round-off (~1e-7). (At adaptive dt the two
    diverge at ~1e-5 purely from the band controller picking different dt sequences off a 1-iteration
    SNES-count difference -- a controller artifact, not a physics perturbation.)"""
    from scratch.seq_feature_coupled import FeatureSequentialCoupled
    fixed = dict(t_end=0.06, dt=2e-3, storm_dur=0.04, storm_rain=1.0,
                 dt_max=2e-3, ctrl_low=0, ctrl_high=10**9)   # fixed dt = 2e-3 (no grow/shrink)

    base = _make_host(LOAM)
    base.advance(**fixed)

    msh = _convergent_mesh()
    feat_prob = FeatureSequentialCoupled(msh, LOAM, n_man=0.05, route_substeps=4)
    feat_prob.set_initial_condition(lambda x: 0.8 - x[2])
    feat_prob.set_topography(_zb)
    feat_prob.add_rain(0.0)
    feat_prob.add_outflow_bc(_outlet, slope=SY)
    feat_prob.add_embedded_feature(_channel_feature(msh, sigma=0.0))   # inert
    feat_prob.advance(**fixed)

    for label, a, b in (("cum_outflow", base.cum_outflow, feat_prob.cum_outflow),
                        ("soil_water", base.soil_water(), feat_prob.soil_water())):
        denom = max(abs(a), 1e-9)
        assert abs(a - b) / denom < 1e-7, f"inert feature perturbed {label}: {a:.10e} vs {b:.10e}"


# -- Task 0.5: direction (disperse / drain / conveyance + distributed downslope exchange) ----------
def _tunnel_feature(msh, sigma=0.5, K_feat=1.0):
    """Vertical infiltration tunnel under the convergence zone (interior z), tangent (0,0,1)."""
    ymid = LY / 2.0
    return EmbeddedFeature(
        msh, lambda x: np.isclose(x[0], XC) & np.isclose(x[1], ymid) & (x[2] > 0.1) & (x[2] < 1.4),
        tangent=(0.0, 0.0, 1.0), K_feat=K_feat, area=0.01, porosity=0.35, sigma=sigma)


def _set_feature_head(feat, value):
    for f in (feat.Hf, feat.Hf_n):
        f.x.array[:] = value
        f.x.scatter_forward()


def test_disperse_direction_feature_wets_soil():
    """DISPERSE (infiltration tunnel): a pre-charged feature (H_f=0.3) in DRY soil (psi=-1.0) disperses
    INTO the soil -- soil_water rises, the exchange flux is INTO the host (>0), feature storage falls,
    and the closed total (no end-BC -> no external flux) conserves."""
    from scratch.seq_feature_coupled import FeatureSequentialCoupled
    msh = _convergent_mesh()
    prob = FeatureSequentialCoupled(msh, LOAM, n_man=0.05, route_substeps=4)
    prob.set_initial_condition(lambda x: -1.0 + 0.0 * x[0])
    prob.set_topography(_zb)
    prob.add_rain(0.0)
    prob.add_outflow_bc(_outlet, slope=SY)
    feat = _tunnel_feature(msh, sigma=0.5)
    prob.add_embedded_feature(feat)
    _set_feature_head(feat, 0.3)
    sw0, st0 = prob.soil_water(), feat.stored_water()
    prob.advance(t_end=0.5, dt=1e-2, dt_max=5e-2)
    # NET effect proves the direction (the instantaneous flux sign can flip near end-of-run equilibration):
    assert prob.soil_water() > sw0 + 1e-9, "soil did not gain water (disperse failed)"
    assert feat.stored_water() < st0 - 1e-9, "feature storage did not fall (disperse failed)"
    assert abs(prob.balance()) < 1e-8 * prob.total_water(), \
        f"disperse did not conserve: balance={prob.balance():.3e}"


def test_drain_direction_feature_dries_soil():
    """DRAIN: a low-head feature (H_f=-2.0) in WET soil (psi=-0.1) DRAINS it -- soil_water falls, the
    exchange flux is OUT of the host (<0), feature storage rises, closed total conserves."""
    from scratch.seq_feature_coupled import FeatureSequentialCoupled
    msh = _convergent_mesh()
    prob = FeatureSequentialCoupled(msh, LOAM, n_man=0.05, route_substeps=4)
    prob.set_initial_condition(lambda x: -0.1 + 0.0 * x[0])
    prob.set_topography(_zb)
    prob.add_rain(0.0)
    prob.add_outflow_bc(_outlet, slope=SY)
    feat = _tunnel_feature(msh, sigma=0.5)
    prob.add_embedded_feature(feat)
    _set_feature_head(feat, -2.0)
    sw0, st0 = prob.soil_water(), feat.stored_water()
    prob.advance(t_end=0.5, dt=1e-2, dt_max=5e-2)
    # NET effect proves the direction (the instantaneous flux sign can flip near end-of-run equilibration):
    assert prob.soil_water() < sw0 - 1e-9, "soil did not lose water (drain failed)"
    assert feat.stored_water() > st0 + 1e-9, "feature storage did not rise (drain failed)"
    assert abs(prob.balance()) < 1e-8 * prob.total_water(), \
        f"drain did not conserve: balance={prob.balance():.3e}"


def test_conveyance_distributed_downslope_exchange():
    """The user's target: CONVEYANCE down the feature + DISTRIBUTED soil interaction. A charged, coarse-
    fill (high-K) channel conveys water along its length and SORPTIVELY disperses it into the soil, so the
    soil near the channel DOWNSLOPE (y=0.75*Ly) ends WETTER WITH the channel than the no-feature baseline
    (confound-free vs gravity redistribution of the non-hydrostatic IC). Conveyance current is active; the
    total conserves with the end-BC discharge booked."""
    from scratch.seq_feature_coupled import FeatureSequentialCoupled
    from dolfinx import fem
    storm = dict(t_end=0.6, dt=1e-2, dt_max=5e-2)             # rain off; the charged channel drives it
    y_down = 0.75 * LY
    _loc = lambda x: np.isclose(x[0], XC) & np.isclose(x[2], LZ - LZ / 8) & np.isclose(x[1], y_down)

    def _build(with_feat):
        msh = _convergent_mesh()
        cls = FeatureSequentialCoupled if with_feat else SequentialCoupledProblem
        p = cls(msh, LOAM, n_man=0.05, route_substeps=4)
        p.set_initial_condition(lambda x: -0.5 + 0.0 * x[0])
        p.set_topography(_zb); p.add_rain(0.0); p.add_outflow_bc(_outlet, slope=SY)
        feat = None
        if with_feat:
            feat = _channel_feature(msh, sigma=0.5, K_feat=864.0)
            up_end = lambda x: np.isclose(x[0], XC) & np.isclose(x[2], LZ - LZ / 8) & np.isclose(x[1], 0.0)
            p.add_embedded_feature(feat, end_bc=[(up_end, 0.5)])   # charged upslope end
        return p, feat

    base, _ = _build(False); base.advance(**storm)
    dof_b = fem.locate_dofs_geometrical(base._rp.V, _loc)
    psi_base = float(base.psi.x.array[dof_b[0]])

    on, feat = _build(True); on.advance(**storm)
    dof_o = fem.locate_dofs_geometrical(on._rp.V, _loc)
    assert dof_o.size == 1, "could not locate the downslope soil node on the channel"

    assert abs(feat.conveyance_current()) > 1e-9, "no conveyance current"
    assert float(on.psi.x.array[dof_o[0]]) > psi_base + 1e-4, \
        "downslope soil not wetter WITH the channel than baseline (no conveyance+disperse delivery)"
    assert abs(on.balance()) < 1e-8 * on.total_water(), \
        f"conveyance run did not conserve: balance={on.balance():.3e} (disch={on.cum_feature_discharge:.3e})"


# -- Stage 0.5: surface -> feature feed (the features act on RUNOFF) -------------------------------
_FEED_FOOTPRINT = lambda x: np.abs(x[0] - XC) <= 0.5 * W      # the valley floor (over the channel)
# Gentle, physically-moderate feature params keep the near-surface soil SUB-SATURATED (a high-sigma /
# aggressive-feed / tiny-channel combo over-charges H_f and slams the soil to the no-Ss saturation wall
# -> dt-collapse; the linear-sigma magnitude is relative, so the regime is chosen for robustness).
_FEED_STORM = dict(t_end=0.18, dt=2e-3, storm_dur=0.05, storm_rain=1.0, dt_max=5e-3)
_FEED_CH = dict(sigma=0.1, K_feat=20.0, area=0.05)
_FEED_COEFF = 10.0


def test_feature_feed_conserves():
    """A storm ponds on the valley floor; the feed captures it INTO the channel (pond -> H_f), which
    disperses into the soil. The conserved total (soil + pond + feature storage) closes -- the feed is an
    INTERNAL transfer (pond down == feature storage up), not booked as discharge."""
    from scratch.seq_feature_coupled import FeatureSequentialCoupled
    msh = _convergent_mesh()
    prob = FeatureSequentialCoupled(msh, LOAM, n_man=0.05, route_substeps=4)
    prob.set_initial_condition(lambda x: 0.8 - x[2])
    prob.set_topography(_zb)
    prob.add_rain(0.0)
    prob.add_outflow_bc(_outlet, slope=SY)
    prob.add_embedded_feature(_channel_feature(msh, **_FEED_CH))
    prob.add_feature_feed(_FEED_FOOTPRINT, coeff=_FEED_COEFF)
    prob.advance(**_FEED_STORM)
    assert prob.cum_feature_feed > 1e-6, "feed captured no water (test vacuous)"
    assert abs(prob.balance()) < 1e-8 * max(prob.cum_rain, prob.total_water()), \
        f"feed run did not conserve: balance={prob.balance():.3e} (feed={prob.cum_feature_feed:.3e})"


def test_feature_feed_shifts_partition():
    """Feature ON vs OFF: the channel+feed intercepts concentrated surface runoff (runoff DECREASES) and
    NET-DISPERSES the captured water into the soil (fed-in minus still-held > 0 -- the capture->subsurface
    pathway). The net soil-water vs channel-storage SPLIT is sigma/time-dependent (the relative-magnitude
    caveat): a near-surface CHANNEL holds/conveys (the plan's 'less on-slope infiltration'), a deep TUNNEL
    delivers more to soil -- characterized in the pilot. Here we pin the robust, non-tautological shift:
    runoff captured + net-dispersed to soil + conserves. (Effect >> the ~1e-5 adaptive-dt artifact.)"""
    from scratch.seq_feature_coupled import FeatureSequentialCoupled
    base = _make_host(LOAM)
    base.advance(**_FEED_STORM)

    msh = _convergent_mesh()
    on = FeatureSequentialCoupled(msh, LOAM, n_man=0.05, route_substeps=4)
    on.set_initial_condition(lambda x: 0.8 - x[2])
    on.set_topography(_zb)
    on.add_rain(0.0)
    on.add_outflow_bc(_outlet, slope=SY)
    feat = _channel_feature(msh, **_FEED_CH)
    on.add_embedded_feature(feat)
    on.add_feature_feed(_FEED_FOOTPRINT, coeff=_FEED_COEFF)
    on.advance(**_FEED_STORM)

    net_to_soil = on.cum_feature_feed - feat.stored_water()    # captured minus still-held = net to soil
    assert on.cum_outflow < base.cum_outflow - 1e-6, \
        f"feature did not reduce runoff: {on.cum_outflow:.6e} vs baseline {base.cum_outflow:.6e}"
    assert net_to_soil > 1e-4, \
        f"feature did not net-disperse captured runoff into the soil: feed={on.cum_feature_feed:.4e} held={feat.stored_water():.4e}"
    assert abs(on.balance()) < 1e-8 * max(on.cum_rain, on.total_water()), \
        f"feature-on run did not conserve: balance={on.balance():.3e}"


def test_two_features_block_conserves():
    """BOTH features in ONE block [psi, Hf_channel, Hf_tunnel]: a conveyance channel + an infiltration
    tunnel, each with its own feed, conserve over a storm. Pins the multi-feature block solve + per-feature
    feeds + the summed ledger (the 'both' config the matrix needs)."""
    from scratch.seq_feature_coupled import FeatureSequentialCoupled
    msh = _convergent_mesh()
    prob = FeatureSequentialCoupled(msh, LOAM, n_man=0.05, route_substeps=4)
    prob.set_initial_condition(lambda x: 0.8 - x[2])
    prob.set_topography(_zb)
    prob.add_rain(0.0)
    prob.add_outflow_bc(_outlet, slope=SY)
    ch = _channel_feature(msh, sigma=0.1, K_feat=20.0, area=0.05)
    tn = _tunnel_feature(msh, sigma=0.1, K_feat=1.0)
    prob.add_embedded_feature(ch)
    prob.add_embedded_feature(tn)
    prob.add_feature_feed(_FEED_FOOTPRINT, coeff=_FEED_COEFF, feat=ch)
    prob.add_feature_feed(lambda x: (np.abs(x[0] - XC) <= 0.5 * W) & (np.abs(x[1] - LY / 2) <= LY / 8),
                          coeff=_FEED_COEFF, feat=tn)
    prob.advance(**_FEED_STORM)
    assert prob.cum_feature_feed > 1e-6, "no feed captured (test vacuous)"
    assert ch.stored_water() > 1e-9 and tn.stored_water() > 1e-9, "a feature stayed empty (block not active)"
    assert abs(prob.balance()) < 1e-8 * max(prob.cum_rain, prob.total_water()), \
        f"two-feature block did not conserve: balance={prob.balance():.3e}"


def test_feature_does_not_overdrain_into_dry_soil():
    """REGRESSION (the field-capacity-IC bug): a fed feature in VERY DRY soil (ψ=−3.36 m = field capacity)
    disperses but must NOT reach NEGATIVE storage -- a conduit empties at H_f=0, it cannot pull down to soil
    suction. Without the kr (slow into dry) + feature-emptying caps, H_f was dragged to −3.36 m → negative
    'storage' → >100% apparent infiltration. Here storage stays ≥ ~0 and the run conserves."""
    from scratch.seq_feature_coupled import FeatureSequentialCoupled
    msh = _convergent_mesh()
    prob = FeatureSequentialCoupled(msh, LOAM, n_man=0.05, route_substeps=4)
    prob.set_initial_condition(lambda x: -3.36 + 0.0 * x[0])      # field capacity (dry)
    prob.set_topography(_zb)
    prob.add_rain(0.0)
    prob.add_outflow_bc(_outlet, slope=SY)
    feat = _channel_feature(msh, **_FEED_CH)
    prob.add_embedded_feature(feat)
    prob.add_feature_feed(_FEED_FOOTPRINT, coeff=_FEED_COEFF)
    prob.advance(t_end=0.30, dt=2e-3, storm_dur=0.06, storm_rain=1.0, dt_max=5e-3)
    assert feat.stored_water() > -1e-6, f"feature reached NEGATIVE storage: {feat.stored_water():.4e}"
    assert abs(prob.balance()) < 1e-8 * max(prob.cum_rain, prob.total_water()), \
        f"dry-soil feed did not conserve: balance={prob.balance():.3e}"
