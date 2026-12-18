"""V1: the Jacobian against finite differences on wet, dry and ponded states; the switch tests of §2.2 item 4."""
import numpy as np
import pytest

import mesh as ms
from model import Model, NonFiniteError


def hydro(mod):
    p = 0.35 - mod.z
    u = np.concatenate([p, (0.35 - 3.0) * np.ones(mod.ns)]) if mod.ns else p
    return u


def fd_jacobian(mod, u, u_old, dt, rain, Qin, h=1e-7):
    n = len(u)
    J = np.zeros((n, n))
    for k in range(n):
        up, dn = u.copy(), u.copy()
        up[k] += h
        dn[k] -= h
        J[:, k] = (mod.residual(up, u_old, dt, rain, Qin, jac=False)[0] - mod.residual(dn, u_old, dt, rain, Qin, jac=False)[0]) / (2 * h)
    return J


def small(mode, soil="clay", channels=True, krmean=None):
    return Model(ms.Mesh([0.25, 0.125, 0.25, 0.25, 0.125], [1.0, 1.0, 0.6875, 0.1875, 0.125], "tiny"), soil, channels, mode,
                 eps=5e-4, krmean=krmean)


def _jit(mod):
    """A small irregular offset, so that no two neighbours have exactly equal potentials (that is the upwind switch,
    tested on its own below)."""
    k = np.arange(len(hydro(mod)))
    return 1e-3 * np.sin(1.7 * k + 0.3)


STATES = {
    "dry": lambda mod: hydro(mod) - 0.5 + _jit(mod),
    "wet": lambda mod: hydro(mod) + 0.2 * np.sin(np.arange(len(hydro(mod)))) + _jit(mod),
    "ponded": lambda mod: np.where(np.arange(len(hydro(mod))) % 3 == 0, 0.004, hydro(mod) * 0.01 + 0.001) + 0.1 * _jit(mod),
}


@pytest.mark.parametrize("mode,krmean", [("inhouse", None), ("inhouse", "upstream"), ("parflow", None)])
@pytest.mark.parametrize("state", list(STATES))
@pytest.mark.parametrize("soil", ["clay", "loam"])
def test_jacobian_matches_finite_differences(mode, krmean, state, soil):
    mod = small(mode, soil, krmean=krmean)
    u = STATES[state](mod)
    u_old = u - 0.003
    for Qin in (0.0, 0.25):
        R, J = mod.residual(u, u_old, 1e-3, 0.5, Qin)
        Jfd = fd_jacobian(mod, u, u_old, 1e-3, 0.5, Qin)
        assert np.allclose(J.toarray(), Jfd, rtol=1e-5, atol=1e-7 * np.abs(Jfd).max())


def _across(mod, u, k, at, d=1e-9):
    """Residual and Jacobian with unknown k just below and just above `at`."""
    lo, hi = u.copy(), u.copy()
    lo[k], hi[k] = at - d, at + d
    Rl, Jl = mod.residual(lo, u, 1e-3, 0.5, 0.25)
    Rh, Jh = mod.residual(hi, u, 1e-3, 0.5, 0.25)
    return lo, hi, Rl, Rh, Jl, Jh


SWITCHES = [
    ("saturation at p = 0 (S, kr)", lambda mod: (mod.top[1] - mod.m.nx, 0.0)),
    ("regularisation join at p = -eps", lambda mod: (mod.top[1] - mod.m.nx, -mod.eps)),
    ("a pond appears (surface unknown or top cell at 0)", lambda mod: (mod.nc + 1 if mod.ns else mod.top[1], 0.0)),
    ("the C1 pond's join at p_s = delta (in-house)", lambda mod: (mod.nc + 1 if mod.ns else mod.top[1], mod.delta)),
]


@pytest.mark.parametrize("mode", ["inhouse", "parflow"])
@pytest.mark.parametrize("name,where", SWITCHES)
def test_switch_continuity_and_one_sided_jacobians(mode, name, where):
    """Across each switch the residual is continuous (its change is of the order of the step across it), and on each side
    the Jacobian equals the one-sided finite difference."""
    mod = small(mode)
    u = STATES["wet"](mod)
    k, at = where(mod)
    d = 1e-6 if at != mod.delta or mod.delta == 0.0 else mod.delta / 10
    lo, hi, Rl, Rh, Jl, Jh = _across(mod, u, k, at, d)
    assert np.abs(Rh - Rl).max() <= 2 * d * max(1.0, np.abs(Jl.toarray()[:, k]).max(), np.abs(Jh.toarray()[:, k]).max()) * 1.01
    for x, J, s in ((lo, Jl, -1), (hi, Jh, +1)):
        h = min(1e-9, d / 100)                              # well inside the side: the sheet's h^(5/3) is strongly curved
        y = x.copy()
        y[k] += s * h
        fd = s * (mod.residual(y, u, 1e-3, 0.5, 0.25, jac=False)[0] - mod.residual(x, u, 1e-3, 0.5, 0.25, jac=False)[0]) / h
        assert np.allclose(J.toarray()[:, k], fd, rtol=1e-3, atol=1e-6 * max(1.0, np.abs(fd).max()))


@pytest.mark.parametrize("mode,krmean", [("inhouse", "upstream"), ("parflow", None)])
def test_upwind_switch_at_zero_potential_difference(mode, krmean):
    """The upstream choice flips where Phi_a = Phi_b: the flux is zero there from both sides, so the residual is continuous.
    (The in-house interior faces use the arithmetic mean, with no such switch; tested below.)"""
    mod = small(mode, krmean=krmean)
    u = STATES["wet"](mod)
    f = 3
    a, b = mod.fa[f], mod.fb[f]
    for side in (-1e-9, 0.0, 1e-9):
        v = u.copy()
        v[a] = v[b] + mod.z[b] - mod.z[a] + side
        mod.residual(v, u, 1e-3, 0.5, 0.0)
        assert abs(mod.last_fluxes()["F"][f]) <= 2e-9 * mod.fT[f]


def test_upwind_switch_at_the_surface_exchange():
    mod = small("inhouse")
    u = STATES["wet"](mod)
    i = 2
    for side in (-1e-9, 1e-9):
        v = u.copy()
        v[mod.nc + i] = v[mod.top[i]] + mod.z[mod.top[i]] - 3.0 + side
        mod.residual(v, u, 1e-3, 0.5, 0.0)
        assert abs(mod.last_fluxes()["e"][i]) <= 2e-9 * mod.T_top[i]


def test_non_finite_values_raise_a_named_error():
    mod = small("inhouse")
    u = STATES["wet"](mod)
    v = u.copy()
    v[5] = np.nan
    with pytest.raises(NonFiniteError, match="state: unknown 5"):
        mod.residual(v, u, 1e-3, 0.5, 0.0)


@pytest.mark.parametrize("Qin", [0.0, 0.25])
@pytest.mark.parametrize("state", ["dry", "wet", "ponded"])
def test_surface_projection_zeroes_every_surface_residual(Qin, state):
    """The in-house surface unknowns, solved column by column downslope for given cell pressures (each column's equation is
    increasing in its p_s), leave the surface residuals at round-off, from any start."""
    mod = small("inhouse", "loam")
    u_old = STATES[state](mod)
    for guess in (-3.0, 0.0, 0.5):
        u = u_old.copy()
        u[mod.nc:] = guess
        v = mod.project_surface(u, u_old, 1e-3, 0.5, Qin)
        R, _ = mod.residual(v, u_old, 1e-3, 0.5, Qin, jac=False)
        assert np.abs(R[mod.nc:] / mod.dxc).max() < 1e-13
        assert np.array_equal(v[:mod.nc], u[:mod.nc])


@pytest.mark.parametrize("state", list(STATES))
def test_jacobian_with_the_arithmetic_kr_mean(state):
    mod = small("inhouse", "loam", krmean="arithmetic")
    u = STATES[state](mod)
    u_old = u - 0.003
    R, J = mod.residual(u, u_old, 1e-3, 0.5, 0.25)
    assert np.allclose(J.toarray(), fd_jacobian(mod, u, u_old, 1e-3, 0.5, 0.25), rtol=1e-5, atol=1e-7 * np.abs(J.toarray()).max())


def test_the_arithmetic_mean_has_no_upwind_switch():
    mod = small("inhouse", krmean="arithmetic")
    u = STATES["wet"](mod)
    f = 3
    a, b = mod.fa[f], mod.fb[f]
    v = u.copy()
    v[a] = v[b] + mod.z[b] - mod.z[a]
    mod.residual(v, u, 1e-3, 0.5, 0.0)
    F0 = mod.last_fluxes()["F"][f]
    d = 1e-7
    v2 = v.copy()
    v2[a] += d
    mod.residual(v2, u, 1e-3, 0.5, 0.0)
    kr = mod._curves(v[:mod.nc], mod.mat)[2]
    assert F0 == 0.0 and mod.last_fluxes()["F"][f] == pytest.approx(mod.fT[f] * 0.5 * (kr[a] + kr[b]) * d, rel=1e-6)


def test_default_face_rules():
    assert small("inhouse").krmean == "arithmetic" and small("parflow").krmean == "upstream"
    with pytest.raises(ValueError):
        small("parflow", krmean="arithmetic")


def test_verification_options_jacobian_and_defaults():
    """The base head (V5) and a given material map (V6) are verification options: off by default; when on, the Jacobian
    still matches finite differences."""
    m = ms.Mesh([0.5, 0.5], [1.0, 1.0, 0.6875, 0.3125], "col")
    mod = Model(m, "loam", True, "inhouse", 5e-4, bottom_head=0.0, materials=np.array([0, 1, 0, 1, 1, 0, 0, 0]))
    assert mod.mat.tolist() == [0, 1, 0, 1, 1, 0, 0, 0]
    u = hydro(mod) + _jit(mod)
    J = mod.residual(u, u - 0.01, 1e-2, 0.1, 0.0)[1].toarray()
    assert np.allclose(J, fd_jacobian(mod, u, u - 0.01, 1e-2, 0.1, 0.0), rtol=1e-5, atol=1e-7 * np.abs(J).max())
    assert small("inhouse").bottom_head is None


@pytest.mark.parametrize("soil", ["clay", "loam"])
@pytest.mark.parametrize("material_top", ["soil", "fill"])
def test_the_exchange_increases_with_p_s_across_the_upwind_switch(soil, material_top):
    """Reviewer's ruling 5 (2026-12-18): the surface half-cell keeps upstream kr because the eliminated surface unknown needs
    one root; e = T kr_up (p_s - p_c + dz/2) increases with p_s on both sides of the switch, for inflow and outflow."""
    mod = small("inhouse", soil)
    i = 2 if material_top == "fill" else 0
    t = mod.top[i]
    u = STATES["wet"](mod)
    for p_c in (-1.0, -0.02, -1e-4, 0.0, 0.003):
        u[t] = p_c
        g0 = 3.0 - (p_c + mod.z[t])                      # e = 0 at p_s = -g0
        ps = -g0 + np.concatenate([-np.logspace(-1, -9, 60), [0.0], np.logspace(-9, -1, 60)])
        e = []
        for x in ps:
            v = u.copy()
            v[mod.nc + i] = x
            mod.residual(v, u, 1e-3, 0.5, 0.0, jac=False)
            e.append(mod.last_fluxes()["e"][i])
        assert np.all(np.diff(e) > 0.0)                  # strictly increasing through outflow, zero and inflow


@pytest.mark.parametrize("where,value", [("surface", 1e200), ("surface", np.nan), ("top cell", -1e200)])
def test_surface_projection_raises_a_named_error_not_an_overflow(where, value):
    """Codex A8: a huge or non-finite state in the surface projection gives a NonFiniteError that names the column (it was an
    uncaught OverflowError from Python's scalar powers)."""
    mod = small("inhouse")
    u = STATES["wet"](mod)
    v = u.copy()
    i = 2                                                            # the fill's column
    if where == "surface":
        v[mod.nc + i] = value
    else:
        v[mod.top[i]] = value
    with pytest.raises(NonFiniteError, match=f"surface projection: column {i}"):
        mod.project_surface(v, u, 1e-3, 0.5, 0.0)


def _flip_cases():
    """Interior faces with a material on each side: (name, face index) for a vertical face (x) and a horizontal face (z)
    between soil cells, and the fill's wall (x) and base (z) at the material interface."""
    mod = small("parflow")
    nfx = int(mod.f_is_x.sum())
    soil_x = [f for f in range(nfx) if not mod.fill[mod.fa[f]] and not mod.fill[mod.fb[f]]][3]
    soil_z = [f for f in range(nfx, len(mod.fa)) if not mod.fill[mod.fa[f]] and not mod.fill[mod.fb[f]]][3]
    wall = [f for f in mod.fx_faces if mod.f_is_x[f]][0]
    base = [f for f in mod.fx_faces if not mod.f_is_x[f]][0]
    return [("vertical face, soil", soil_x), ("horizontal face, soil", soil_z), ("fill wall (material interface)", wall),
            ("fill base (material interface)", base)]


def _sides(mod, u, k, at, d, Qin=0.25):
    """States with unknown k at `at` - d and `at` + d; on each, the analytic Jacobian and a central finite difference whose
    step (d / 100) keeps every perturbed state on the same side of the switch."""
    out = []
    for s in (-1, +1):
        x = u.copy()
        x[k] = at + s * d
        R, J = mod.residual(x, u, 1e-3, 0.5, Qin)
        Jfd = fd_jacobian(mod, x, u, 1e-3, 0.5, Qin, h=d / 100)
        out.append((x, R, J.toarray(), Jfd))
    return out


@pytest.mark.parametrize("mode,krmean", [("parflow", None), ("inhouse", "upstream")])
@pytest.mark.parametrize("case_i", range(4))
def test_interior_upwind_flip_one_sided_residual_and_jacobian(mode, krmean, case_i):
    """Codex A7 (§2.2 item 4): where the upstream kr flips (Phi_a = Phi_b), on each side the whole Jacobian equals a finite
    difference that stays on that side, and the residual is continuous across. Vertical and horizontal faces, and the fill's
    wall and base. (In-house read runs use the arithmetic mean inside, with no flip; the in-house upstream option is a
    smoke setting, tested here because it shares the code.)"""
    name, f = _flip_cases()[case_i]
    mod = small(mode, krmean=krmean)
    u = STATES["wet"](mod)
    a, b = mod.fa[f], mod.fb[f]
    u[b] = -0.3                                                      # unsaturated, so that kr differs where heights or materials do
    at = u[b] + mod.z[b] - mod.z[a]                                  # Phi_a = Phi_b
    d = 1e-6
    (xl, Rl, Jl, Fl), (xh, Rh, Jh, Fh) = _sides(mod, u, a, at, d)
    for J, Jfd in ((Jl, Fl), (Jh, Fh)):
        assert np.allclose(J, Jfd, rtol=1e-4, atol=1e-7 * np.abs(Jfd).max()), name
    assert np.abs(Rh - Rl).max() <= 2 * d * max(np.abs(Jl[:, a]).max(), np.abs(Jh[:, a]).max()) * 1.01, name
    flux = []
    for x in (xl, xh):                                               # the switch is crossed: the face flux changes sign
        mod.residual(x, u, 1e-3, 0.5, 0.25, jac=False)
        flux.append(mod.last_fluxes()["F"][f])
    assert flux[0] < 0.0 < flux[1], name


@pytest.mark.parametrize("material_top", ["soil", "fill"])
@pytest.mark.parametrize("p_c", [-0.3, 0.2])
def test_surface_exchange_flip_one_sided_residual_and_jacobian(material_top, p_c):
    """Codex A7: the surface half-cell's upstream kr flips where p_s - p_c + dz/2 = 0; on each side the whole Jacobian equals
    a one-sided finite difference and the residual is continuous. Dry (p_c < 0) and ponded (p_s > delta) sides, soil and
    fill columns."""
    mod = small("inhouse")
    u = STATES["wet"](mod)
    i = 2 if material_top == "fill" else 0
    t = mod.top[i]
    u[t] = p_c
    k = mod.nc + i
    at = u[t] + mod.z[t] - 3.0
    d = 1e-6
    (xl, Rl, Jl, Fl), (xh, Rh, Jh, Fh) = _sides(mod, u, k, at, d)
    for J, Jfd in ((Jl, Fl), (Jh, Fh)):
        assert np.allclose(J, Jfd, rtol=1e-4, atol=1e-7 * np.abs(Jfd).max())
    assert np.abs(Rh - Rl).max() <= 2 * d * max(np.abs(Jl[:, k]).max(), np.abs(Jh[:, k]).max()) * 1.01
    e = []
    for x in (xl, xh):                                               # the switch is crossed: the exchange changes sign
        mod.residual(x, u, 1e-3, 0.5, 0.25, jac=False)
        e.append(mod.last_fluxes()["e"][i])
    assert e[0] < 0.0 < e[1]
