"""pmono.c1: the coupled residual and Jacobian -- conservation, the complementarity rows, and the Jacobian by differences."""
import numpy as np
import pytest

from pmono.c1 import C1


@pytest.fixture(scope="module")
def sys_():
    return C1()


def wetted_state(s, seed=3):
    """A state away from kinks: some water in the stores, wetter host near the top, columns between the wall and far values."""
    rng = np.random.default_rng(seed)
    x = s.initial()
    L = s.layout
    p = x[L["p"]].reshape(s.host.shape)
    p[-8:] = -rng.uniform(0.3, 3.0, p[-8:].shape)
    p[-1] = rng.uniform(-0.02, -0.005, p[-1].shape)
    for (j, i) in s.sumps:
        p[-1, j, i] = -0.003
    x[L["V"]] = s.Vmax * rng.uniform(0.2, 0.7, s.Vmax.size)
    for b in ("wet", "dry", "dw"):
        n = x[L[b]].size // 96
        r = np.linspace(0, 1, 96)[None, :]
        x[L[b]] = (-0.5 - 100.0 * r ** 0.5 * rng.uniform(0.8, 1.2, (n, 1))).ravel()
    x[L["r"]] = 0.0
    return x


def test_water_books_close_exactly(sys_):
    """The residual's water rows sum to: host storage change + pond change + network storage change + edge outflow - rain, all
    over the step; the wall exchange moves water between stores and cancels; the columns are a closure and are not in the books."""
    s = sys_
    x0 = wetted_state(s)
    old = s.old_of(x0)
    x = x0.copy()
    L = s.layout
    rng = np.random.default_rng(5)
    x[L["p"]] += rng.uniform(-1e-3, 1e-3, s.host.N)
    x[L["V"]] += s.Vmax * 0.01
    x[L["c"]] = rng.uniform(0, 0.05, x[L["c"]].size)
    x[L["s"]] = rng.uniform(0, 0.01, x[L["s"]].size)
    x[L["O"]] = rng.uniform(0, 0.01, x[L["O"]].size)
    x[L["r"]] = 0.0
    dt, rain = 1e-4, 0.5
    F = s.residual(x, old, dt, rain) / s.row_scale
    water = F[L["p"]].sum() + F[L["V"]].sum()
    h = s.host
    p, p0 = x[L["p"]], x0[L["p"]]
    store = (h.soil_water(p) + h.ss_water(p) + h.pond_volume(p)) - (h.soil_water(p0) + h.ss_water(p0) + h.pond_volume(p0))
    net = (x[L["V"]] - x0[L["V"]]).sum()
    out = dt * sum(v.sum() for v in h.edge_out(p).values())
    rain_v = dt * rain * h.box.area * h.box.nx * h.box.ny
    assert abs(water - (store + net + out - rain_v)) < 1e-12


def test_jacobian_by_differences_on_the_coupling_columns(sys_):
    s = sys_
    x = wetted_state(s)
    old = s.old_of(x)
    dt, rain = 1e-4, 0.5
    F, J = s.residual(x, old, dt, rain, jacobian=True)
    J = J.tocsc()
    L = s.layout
    cols = list(range(L["V"].start, L["V"].stop)) + [L["wet"].start, L["wet"].start + 95, L["dry"].start, L["dw"].start, L["dw"].start + 20 * 96]
    cols += [L["c"].start, L["s"].start, L["O"].start, L["r"].start]
    p = x[L["p"]].reshape(s.host.shape)
    for (k, j, i) in ((43, 3, 4), (45, 3, 8), (10, 19, 4), (46, 5, 6), (47, 2, 6), (47, 19, 6)):
        cols.append(int(np.ravel_multi_index((k, j, i), s.host.shape)))
    for c in cols:
        e = 1e-7 * max(abs(x[c]), 1e-3)
        xp, xm = x.copy(), x.copy()
        xp[c] += e; xm[c] -= e
        fd = (s.residual(xp, old, dt, rain) - s.residual(xm, old, dt, rain)) / (2 * e)
        col = J[:, c].toarray().ravel()
        scale = max(np.abs(col).max(), np.abs(fd).max(), 1e-30)
        # 3e-3 per entry: RadialRichards' own Jacobian (kept as is) takes K(psi) for the slope of its TABULATED phi, a 0.1 % mismatch
        # (radial.py:225-246); the coupling entries keep that convention. Sign, term and factor errors still fail.
        bad = np.flatnonzero(np.abs(col - fd) > 3e-3 * np.abs(fd) + 1e-5 * scale + 1e-12)
        assert bad.size == 0, (c, bad[:5], col[bad[:5]], fd[bad[:5]])


def test_complementarity_rows(sys_):
    s = sys_
    x = wetted_state(s)
    old = s.old_of(x)
    L = s.layout
    F = s.residual(x, old, 1e-4, 0.5)
    V = x[L["V"]]
    assert np.allclose(F[L["r"]], np.minimum(V, 0.0))                    # r = 0, V > 0 -> min(V, 0) = 0
    x2 = x.copy()
    x2[L["V"]][0] = 0.0
    x2[L["r"]][0] = 0.3
    F2 = s.residual(x2, old, 1e-4, 0.5)
    assert F2[L["r"]][0] == 0.0
    # sump: min((c + s) dt, -p_top area); a sump top cell at -0.003 m and c = s = 0 -> 0
    assert np.allclose(F[L["c"]], 0.0)
    # spill: min(s dt, Vmax - V) with s = 0 -> 0 ; overflow likewise
    assert np.allclose(F[L["s"]], 0.0) and np.allclose(F[L["O"]], 0.0)


def test_jacobian_with_a_valve_cut_on_an_empty_drywell_and_channel(sys_):
    s = sys_
    x = wetted_state(s, seed=7)
    L = s.layout
    x[L["V"]][0] = 0.0
    x[L["V"]][s.k_dw] = 0.0
    x[L["r"]][0] = 0.2
    x[L["r"]][s.k_dw] = 0.3
    old = s.old_of(x)
    dt, rain = 1e-4, 0.5
    F, J = s.residual(x, old, dt, rain, jacobian=True)
    J = J.tocsc()
    cols = [L["r"].start, L["r"].start + s.k_dw, L["wet"].start] + [L["dw"].start + i * 96 for i in (0, 1, 2, 5)]
    for c in cols:
        e = 1e-7 * max(abs(x[c]), 1e-3)
        xp, xm = x.copy(), x.copy()
        xp[c] += e; xm[c] -= e
        fd = (s.residual(xp, old, dt, rain) - s.residual(xm, old, dt, rain)) / (2 * e)
        col = J[:, c].toarray().ravel()
        scale = max(np.abs(col).max(), np.abs(fd).max(), 1e-30)
        bad = np.flatnonzero(np.abs(col - fd) > 3e-3 * np.abs(fd) + 1e-5 * scale + 1e-12)
        assert bad.size == 0, (c, bad[:5], col[bad[:5]], fd[bad[:5]])


def test_jacobian_with_arm_a_s_cap_sharing_on_an_empty_drywell():
    s = C1(dw_share="cap")
    x = wetted_state(s, seed=7)
    L = s.layout
    x[L["V"]][s.k_dw] = 0.0
    x[L["r"]][s.k_dw] = 0.2                     # below the slices' positive head demand (0.27 here): a feasible cut
    old = s.old_of(x)
    dt, rain = 1e-4, 0.5
    F, J = s.residual(x, old, dt, rain, jacobian=True)
    J = J.tocsc()
    for c in [L["r"].start + s.k_dw] + [L["dw"].start + i * 96 for i in (0, 1, 2, 5)]:
        e = 1e-7 * max(abs(x[c]), 1e-3)
        xp, xm = x.copy(), x.copy()
        xp[c] += e; xm[c] -= e
        fd = (s.residual(xp, old, dt, rain) - s.residual(xm, old, dt, rain)) / (2 * e)
        col = J[:, c].toarray().ravel()
        scale = max(np.abs(col).max(), np.abs(fd).max(), 1e-30)
        bad = np.flatnonzero(np.abs(col - fd) > 3e-3 * np.abs(fd) + 1e-5 * scale + 1e-12)
        assert bad.size == 0, (c, bad[:5], col[bad[:5]], fd[bad[:5]])


# ---- §6.3: the full drywell's head, blended in over the last ramp width of the drywell's depth ----
def test_full_drywell_head_blend(sys_):
    s = sys_
    seg, k, k19 = s.net.segments[s.k_dw], s.k_dw, s.dw["sink"]
    top, w = seg.z_bed + seg.D, s.ramp_width
    V = s.Vmax * 0.5
    V[k19] = 0.4 * s.Vmax[k19]
    h19 = s.net.segments[k19].h_of_V(V[k19])
    assert h19 > top
    V[k] = 0.5 * s.Vmax[k]                                            # far below the ramp: the drywell's own level
    hd, _ = s.drywell_head(V)
    assert hd == seg.h_of_V(V[k])
    V[k] = s.Vmax[k]                                                  # full: arm A's max(h_19, top)
    hd, _ = s.drywell_head(V)
    assert hd == pytest.approx(max(h19, top))
    V[k] = s.Vmax[k] * (1 - 1e-12)                                    # continuous through "full"
    assert s.drywell_head(V)[0] == pytest.approx(max(h19, top), abs=1e-9)
    V[k] = (top - 0.5 * w - seg.z_bed) / seg.dh_dV                     # mid-ramp: half the extra head
    assert s.drywell_head(V)[0] == pytest.approx(top - 0.5 * w + 0.5 * (h19 - top))
    V[k] = (top - w - seg.z_bed) / seg.dh_dV * (1 - 1e-9)             # just below the ramp
    assert s.drywell_head(V)[0] == pytest.approx(seg.h_of_V(V[k]), abs=1e-9)


def test_jacobian_inside_the_blend(sys_):
    s = sys_
    x = wetted_state(s, seed=11)
    L = s.layout
    seg = s.net.segments[s.k_dw]
    x[L["V"]][s.k_dw] = (seg.D - 0.4 * s.ramp_width) / seg.dh_dV       # inside the ramp
    x[L["V"]][s.dw["sink"]] = 0.45 * s.Vmax[s.dw["sink"]]
    old = s.old_of(x)
    dt, rain = 1e-4, 0.5
    F, J = s.residual(x, old, dt, rain, jacobian=True)
    J = J.tocsc()
    for c in (L["V"].start + s.k_dw, L["V"].start + s.dw["sink"]):
        e = 1e-7 * max(abs(x[c]), 1e-3)
        xp, xm = x.copy(), x.copy()
        xp[c] += e; xm[c] -= e
        fd = (s.residual(xp, old, dt, rain) - s.residual(xm, old, dt, rain)) / (2 * e)
        col = J[:, c].toarray().ravel()
        scale = max(np.abs(col).max(), np.abs(fd).max(), 1e-30)
        bad = np.flatnonzero(np.abs(col - fd) > 3e-3 * np.abs(fd) + 1e-5 * scale + 1e-12)
        assert bad.size == 0, (c, bad[:5], col[bad[:5]], fd[bad[:5]])


def test_failed_attempts_log_the_block_of_the_largest_residual(sys_):
    from pmono.stepper import Integrator, StepRule, Stall
    s = sys_
    it = Integrator(s, s.initial(), rain=lambda t: 0.5, rule=StepRule(max_newton=0))
    with pytest.raises(Stall):
        it.advance_to(1e-3, cap=1e-4)
    assert len(it.fail_block) == len(it.fail_log) > 0 and all(isinstance(b, str) and b for b in it.fail_block)
