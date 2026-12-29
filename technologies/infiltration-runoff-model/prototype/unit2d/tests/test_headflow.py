"""The head-driven surface law (package 1 step A registration §3, tests 2 to 4): the face flow, the Jacobian against finite
differences and the signed balance meters; and the surface solve (headflow.solve)."""
import numpy as np
import pytest

import case
import curves as cv
import headflow as hf
import mesh as ms
import series_runon as sr
import strip9
from model import Model
from solver import Settings
from test_model import fd_jacobian
from test_slope_model import TINY

S10 = 0.10
DELTA = 1e-5                                                         # eps / 50
DX = np.array([0.02, 0.05, 0.02, 0.08, 0.03, 0.02])


def flows(ps, dx, S, end="closed"):
    return hf.face_flows(np.asarray(ps, float), np.asarray(dx, float), S, DELTA, 1e-4, hf.check_end(end))[0]


def head(mesh=None, soil="clay", channels=True, slope=S10, **kw):
    mesh = mesh or ms.Mesh(*TINY, "tiny")
    return Model(mesh, soil, channels, "inhouse", eps=5e-4, slope=slope, sheet_slope=slope or cv.SLOPE, surface="head", **kw)


# ---- test 2: the face flow -----------------------------------------------------------------------------------------

def test_a_level_pool_is_at_rest_on_unequal_widths():
    x = np.cumsum(DX) - 0.5 * DX
    ps = np.where(x > 0.08, S10 * (x - 0.08), -0.3)                  # wet down slope of the shoreline, dry up slope
    assert (ps > 0).sum() >= 3 and (ps < 0).sum() >= 2
    assert np.abs(flows(ps, DX, S10)).max() < 1e-10


def test_no_water_leaves_a_dry_column():
    assert flows([-0.3, 0.02], [0.5, 0.5], S10)[0] == 0.0            # down the slope, out of a dry column
    assert flows([0.001, -0.3], [0.5, 0.5], -S10)[0] == 0.0          # up, out of a dry column
    assert flows([-0.3, 0.02], [0.5, 0.5], S10)[0] == 0.0            # a dry column above a pool's level gets nothing
    assert flows([-0.3, 0.08], [0.5, 0.5], S10)[0] < 0.0             # a pool higher than the dry bed does flow up


def test_uniform_depth_gives_the_kinematic_flow():
    mod = Model(ms.Mesh(*TINY, "tiny"), "clay", True, "inhouse", 5e-4, slope=S10, sheet_slope=S10)
    for p in (3e-6, 1e-4, 1e-3, 0.05):
        ps = np.full(5, p)
        q = flows(ps, mod.dxc, S10, "normal")
        kin = mod.sheet(cv.pond(ps, DELTA)[0])[0]
        assert np.all(kin > 0) and np.abs(q / kin - 1.0).max() < 1e-6


def test_mirrored_input_gives_mirrored_flow():
    ps = np.array([-0.02, 3e-6, 0.012, 0.0005, 0.03, -0.001])
    q = flows(ps, DX, S10)
    qm = flows(ps[::-1], DX[::-1], -S10)
    assert q[-1] == 0.0 and qm[-1] == 0.0 and (q[:-1] < 0).any() and (q[:-1] > 0).any()
    np.testing.assert_array_equal(qm[:-1], -q[:-1][::-1])


def test_the_given_depth_end():
    dx = np.array([0.1, 0.1])
    out = flows([0.02, 0.02], dx, 0.0, ("depth", 0.005))             # leaves: the column's depth is upwind
    G = -(0.005 + DELTA / 2 - 0.02) / 0.05
    assert out[1] == pytest.approx(hf.A * (0.02 - DELTA / 2) ** (5 / 3) * hf.phi(G, 1e-4), rel=1e-12) and out[1] > 0
    into = flows([0.004, 0.004], dx, 0.0, ("depth", 0.03))           # enters: the given depth is upwind
    G = -(0.03 + DELTA / 2 - 0.004) / 0.05
    assert into[1] == pytest.approx(hf.A * 0.03 ** (5 / 3) * hf.phi(G, 1e-4), rel=1e-12) and into[1] < 0


def test_phi_and_its_derivative():
    G = np.array([-0.3, -2e-4, -3e-5, 0.0, 5e-5, 1e-3, 0.1])
    h = 1e-9
    np.testing.assert_allclose(hf.dphi(G, 1e-4), (hf.phi(G + h, 1e-4) - hf.phi(G - h, 1e-4)) / (2 * h), rtol=1e-6)
    assert hf.phi(0.1, 1e-4) == pytest.approx(np.sqrt(0.1), rel=1e-6) and hf.phi(-0.1, 1e-4) == -hf.phi(0.1, 1e-4)


def test_the_options_of_the_head_law_only():
    m = ms.Mesh(*TINY, "tiny")
    with pytest.raises(ValueError):
        Model(m, "clay", True, "parflow", 5e-4, surface="head")
    with pytest.raises(ValueError):
        Model(m, "clay", True, "inhouse", 5e-4, surface_end="closed")
    with pytest.raises(ValueError):
        Model(m, "clay", True, "inhouse", 5e-4, surface="head", surface_end="open")
    with pytest.raises(ValueError):
        Model(m, "clay", True, "inhouse", 5e-4, ground_Ks=1e-12)
    sealed = Model(m, "clay", False, "inhouse", 5e-4, ground_Ks=1e-12)
    assert np.all(sealed.T_top == m.dx * 1e-12 / (0.5 * m.dz[-1]))


# ---- test 3: the Jacobian --------------------------------------------------------------------------------------------

# centre distances of TINY: 0.1875, 0.1875, 0.25, 0.1875; S d = 0.01875, 0.01875, 0.025, 0.01875
SURFACES = {
    "pool flows up, dry neighbors": [-0.05, 0.004, 0.04, -0.002, 0.02],
    "both sides of p_s = 0": [1e-6, -1e-6, 5e-6, -5e-6, 2e-5],
    "G just over and under 0": [0.01, 0.01 + 0.01875 - 2e-4, 0.01 + 0.0375 + 0.0, 0.01 + 0.0625 + 2e-4, 0.01 + 0.08125 - 2e-4],
    "wet everywhere, both ways": [0.03, 0.002, 0.012, 0.001, 0.006],
}


def test_the_states_have_what_they_name():
    mod = head()
    qs = {k: flows(v, mod.dxc, S10) for k, v in SURFACES.items()}
    assert (qs["pool flows up, dry neighbors"][:-1] < 0).any() and (qs["wet everywhere, both ways"][:-1] > 0).any()
    d = 0.5 * (mod.dxc[:-1] + mod.dxc[1:])
    G = S10 - np.diff(SURFACES["G just over and under 0"]) / d
    assert (G > 1e-4).any() and (G < -1e-4).any() and np.abs(G).max() < 0.2


@pytest.mark.parametrize("name", list(SURFACES))
@pytest.mark.parametrize("end", ["normal", "closed", ("depth", 0.03)])
def test_jacobian_against_finite_differences(name, end):
    mod = head(surface_end=end)
    p = 0.35 - mod.z
    k = np.arange(mod.nc)
    u = np.concatenate([p + 1e-3 * np.sin(1.7 * k + 0.3), SURFACES[name]])
    u_old = u - 0.003
    for Qin in (0.0, 0.25):
        R, J = mod.residual(u, u_old, 1e-3, 0.5, Qin)
        Jfd = fd_jacobian(mod, u, u_old, 1e-3, 0.5, Qin, h=1e-9)
        J = J.toarray()
        assert np.allclose(J, Jfd, rtol=1e-5, atol=1e-7 * np.abs(Jfd).max())
        s = slice(mod.nc, mod.n)                                     # the surface block on its own scale
        assert np.allclose(J[s, s], Jfd[s, s], rtol=1e-4, atol=1e-6 * max(np.abs(Jfd[s, s]).max(), 1e-30))


# ---- the surface solve -----------------------------------------------------------------------------------------------

def _state(mod, surface):
    p = 0.35 - mod.z
    return np.concatenate([p, surface])


@pytest.mark.parametrize("name", list(SURFACES))
@pytest.mark.parametrize("sealed", [False, True])
def test_the_solve_zeroes_the_surface_residual(name, sealed):
    mod = head(channels=False, ground_Ks=1e-12) if sealed else head()
    u_old = _state(mod, SURFACES[name])
    for dt, rain, Qin in ((1e-5, 0.5, 0.0), (1e-3, 0.0, 0.25), (0.1, 0.5, 0.0), (1e-7, 0.0, 0.0)):
        u = mod.project_surface(u_old, u_old, dt, rain, Qin)
        R = mod.residual(u, u_old, dt, rain, Qin, jac=False)[0]
        assert np.abs(R[mod.nc:] / mod.dxc).max() <= 1e-10
        assert np.array_equal(u[:mod.nc], u_old[:mod.nc])
        other = u_old.copy()
        other[mod.nc:] = 0.7                                         # the start does not depend on u's surface
        np.testing.assert_array_equal(mod.project_surface(other, u_old, dt, rain, Qin), u)


def test_the_sweep_alone_finds_the_same_solution(monkeypatch):
    mod = head()
    u_old = _state(mod, SURFACES["pool flows up, dry neighbors"])
    want = mod.project_surface(u_old, u_old, 1e-3, 0.5, 0.25)
    monkeypatch.setattr(hf, "solve_banded", lambda l_u, ab, b: np.zeros_like(b))
    got = mod.project_surface(u_old, u_old, 1e-3, 0.5, 0.25)
    np.testing.assert_allclose(cv.pond(got[mod.nc:], mod.delta)[0], cv.pond(want[mod.nc:], mod.delta)[0], atol=1e-9)


# ---- test 4: the signed balance meters -------------------------------------------------------------------------------

def _closes(s):
    w = s["worst_imbalance_L"]
    assert w["domain"] < 1e-5 * max(s["rain_L"], 1.0)
    assert max(w["fill"]) < 1e-6 and max(w["unit"]) < 1e-5


def test_the_meters_close_with_flow_up_the_slope():
    """Three units on level ground, water only on the middle one's surface at the start: it goes both ways, so the flow
    across the plane x = 1 m is up slope and is the first unit's inflow."""
    sm = strip9.StripMesh(case.make_mesh("F0"), 3)
    mod = Model(sm, "loam", True, "inhouse", 5e-4, surface="head")
    u0 = case.initial_state(mod)
    nxu = sm.nxu
    u0[mod.nc + nxu:mod.nc + 2 * nxu] = 0.02 + 0.5 * mod.delta
    mod.residual(u0, u0, 1e-6, 0.0, 0.0, jac=False)
    met = strip9.StripMeters(mod, sm, u0)
    phases = [("storm", 0.5, 2e-3), ("rec", 0.0, 1e-3)]

    def acc(t0, dt, u_old, u, k, iters, landing, block, nrm, info, Qin):
        mod.residual(u, u_old, dt, phases[k][1], Qin, jac=False)
        met.accept(t0, dt, u_old, u, phases[k][1])

    outcome = sr.integrate_series(mod, u0, phases, None, Settings(), acc, lambda *a, **k: None)[0]
    met.reading("end")
    s = met.summary()
    assert outcome == "completed"
    _closes(s)
    r = s["readings"]["end"]
    assert r["plane_surf"][1] < -1.0 and r["plane_surf"][2] > 1.0                # L per metre: up slope and down
    assert s["q_up_max"] > 0.0
    # gross_in is what enters through the planes (no rain): up slope into the first unit, down slope into the last
    assert r["gross_in"][0] == pytest.approx(-r["plane_surf"][1] + r["plane_sub_neg"][1], abs=1e-6)
    assert r["gross_in"][2] == pytest.approx(r["plane_surf"][2] + r["plane_sub_pos"][2], abs=1e-6)
    assert r["passed_on"][0] == r["plane_surf"][1]


def test_a_head_strip_run_closes_and_records_its_law(tmp_path):
    d = str(tmp_path / "head")
    strip9.run(d, "loam", [("storm", 0.5, 0.05), ("rec", 0.0, 0.01)], "F0", "inhouse", 5e-4, Settings(), n_units=2,
               kind="test", slope=S10, sheet_slope=S10, anchor="last_nine", surface="head")
    s = strip9.load_summary(d)
    assert s["outcome"] == "completed" and s["outlet_L"] > 0.0 and s["q_up_max"] >= 0.0
    _closes(s)
    import json
    st = json.load(open(d + "/settings.json"))
    assert (st["surface"], st["g0"], st["surface_end"]) == ("head", 1e-4, "normal")
    assert len(np.load(d + "/series.npz")["q_up"]) == s["steps"]


def test_solve_accepts_a_deep_resting_pool_at_round_off():
    """A level pool 0.3 m deep at a 10 % foot, columns as narrow as F1's, the largest step: round-off leaves a residual far
    above the solve's aim, and the solve must still return it."""
    sm = strip9.StripMesh(ms.Mesh(ms.family("F", 1).dx, ms.family("F", 0).dz, "pool"), 3)
    m = Model(sm, "loam", False, "inhouse", 5e-4, slope=S10, sheet_slope=S10, surface="head", surface_end="closed",
              ground_Ks=1e-12)
    ps = np.maximum(S10 * sm.xc, 0.0)
    u = np.concatenate([(3.0 * m.cos - 0.0) - m.elev, ps])
    u[:m.nc] = 0.0
    out = hf.solve(m, u, u, 0.0025, 0.0, 0.0)
    R = m.residual(np.concatenate([u[:m.nc], out]), u, 0.0025, 0.0, 0.0, jac=False)[0]
    assert np.abs(R[m.nc:] / m.dxc).max() <= 1e-8
    np.testing.assert_allclose(out, ps, atol=1e-9)


def test_solve_gives_up_early_where_round_off_exceeds_the_tolerance():
    """A level pool 0.9 m deep on F1 columns at the largest step: no p_s reaches the tolerance, and the solve says so soon."""
    sm = strip9.StripMesh(ms.Mesh(ms.family("F", 1).dx, ms.family("F", 0).dz, "deep"), 9)
    m = Model(sm, "loam", False, "inhouse", 5e-4, slope=S10, sheet_slope=S10, surface="head", surface_end="closed",
              ground_Ks=1e-12)
    u = np.zeros(m.n)
    u[m.nc:] = S10 * sm.xc
    with pytest.raises(hf.NotConverged) as e:
        hf.solve(m, u, u, 0.0025, 0.0, 0.0)
    assert int(str(e.value).split()[-2]) < hf.MAX_ITER


@pytest.mark.parametrize("units, dt, how", [(1, 1e-7, "at_aim"), (3, 0.0025, "by_round_off"), (9, 0.0025, "gave_up")])
def test_each_solve_counts_how_it_ended(units, dt, how):
    """Level pools 0.1, 0.3 and 0.9 m deep on F1 columns: the aim, the round-off rule and a solve that gives up."""
    sm = strip9.StripMesh(ms.Mesh(ms.family("F", 1).dx, ms.family("F", 0).dz, "count"), units)
    m = Model(sm, "loam", False, "inhouse", 5e-4, slope=S10, sheet_slope=S10, surface="head", surface_end="closed",
              ground_Ks=1e-12)
    u = np.zeros(m.n)
    u[m.nc:] = S10 * sm.xc
    if how == "gave_up":
        with pytest.raises(hf.NotConverged):
            hf.solve(m, u, u, dt, 0.0, 0.0)
    else:
        hf.solve(m, u, u, dt, 0.0, 0.0)
    got = dict(m.head_stats)
    largest = got.pop("largest_accepted_m")
    assert got == {k: int(k == how) for k in got}
    assert largest == 0.0 if how == "gave_up" else largest <= hf.MOST
    assert (largest > hf.TOL) == (how == "by_round_off")


def dry_model():
    """Three units' columns on F1 widths, sealed and dry: a tiny rain leaves every residual at dt x rain at the start."""
    sm = strip9.StripMesh(ms.Mesh(ms.family("F", 1).dx, ms.family("F", 0).dz, "dry"), 1)
    m = Model(sm, "loam", False, "inhouse", 5e-4, slope=S10, sheet_slope=S10, surface="head", surface_end="closed",
              ground_Ks=1e-12)
    return m, np.zeros(m.n)


@pytest.mark.parametrize("name", ["STALL", "MAX_ITER"])
def test_a_solve_that_stops_iterating_gives_up_under_the_floor(monkeypatch, name):
    """The floor accepts only where the line search finds no lower point (addition 1, rule 2)."""
    m, u = dry_model()
    monkeypatch.setattr(hf, name, 0)
    with pytest.raises(hf.NotConverged):
        hf.solve(m, u, u, 1e-3, 5e-8, 0.0)                           # residual / width 5e-11 m: TOL < r <= FLOOR
    assert m.head_stats["gave_up"] == 1 and m.head_stats["at_floor"] == 0


def test_the_floor_accepts_where_the_line_search_finds_no_lower_point(monkeypatch):
    m, u = dry_model()
    monkeypatch.setattr(hf, "solve_banded", lambda _bands, _ab, rhs: np.zeros_like(rhs))
    hf.solve(m, u, u, 1e-3, 5e-8, 0.0)
    assert m.head_stats["at_floor"] == 1 and m.head_stats["gave_up"] == 0


def test_a_non_finite_derivative_gives_up(monkeypatch):
    """A NaN that only the diagonal carries (the exchange derivative) is not replaced by the fallback value."""
    m, u = dry_model()
    real = m.exchange

    def bad(*a):
        out = list(real(*a))
        out[4] = np.array(out[4], float)
        out[4][3] = np.nan
        return tuple(out)

    monkeypatch.setattr(m, "exchange", bad)
    with pytest.raises(hf.NotConverged, match="column 3: non-finite derivative"):
        hf.solve(m, u, u, 1e-3, 5e-8, 0.0)
    assert m.head_stats["gave_up"] == 1
