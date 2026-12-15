"""pmono.box and pmono.host: the host's residual and Jacobian on ParFlow's discretization (TFG off)."""
import numpy as np
import pytest

import w4b_ladder as w
from pids_network.sidecar import parflow_host as ph
from pmono.box import Box
from pmono.host import Host, OldState
from pmono.soil import Soil


def small_box(soil="loam", nx=4, ny=5, nz=6, dz=None, sx=None, sy=None, Ks=None):
    dz = np.full(nz, 0.1) if dz is None else np.asarray(dz, float)
    sxf = np.where((np.arange(nx) + 0.5) < nx / 2, -0.05, 0.05)[None, :].repeat(ny, 0) if sx is None else sx
    syf = np.full((ny, nx), -0.02) if sy is None else sy
    return Box(nx=nx, ny=ny, nz=nz, dx=0.25, dy=0.2, dz=dz, soil=Soil.of(soil), Ss=ph.SS, sx=sxf, sy=syf,
               n_man=np.full((ny, nx), ph.N_PF), Ks=None if Ks is None else np.full((nz, ny, nx), float(Ks)))


# ---- the box ----------------------------------------------------------------------------------------------------
def test_box_from_the_rc_config():
    cfg = w.box("rc", "clay", 0.25, sumps=False, liner=True)
    b = Box.from_config(cfg)
    assert (b.nx, b.ny, b.nz, b.dx, b.dy) == (12, 20, 48, 0.25, 0.2)
    assert np.allclose(b.dz, 0.0625)
    assert np.all(b.sx[:, :6] == -0.05) and np.all(b.sx[:, 6:] == 0.05) and np.all(b.sy == -0.02)
    assert np.all(b.n_man == ph.N_PF) and b.Ss == ph.SS
    assert np.all(b.Ks == ph.SOILS["clay"]["Ks"]) and np.all(b.porosity == ph.SOILS["clay"]["theta_s"])
    assert all(np.all(f == 1.0) for f in (b.fbx, b.fby, b.fbz))
    assert b.fbx.shape == (48, 20, 11) and b.fby.shape == (48, 19, 12) and b.fbz.shape == (47, 20, 12)


def test_box_refuses_the_terrain_following_grid():
    with pytest.raises(NotImplementedError):
        Box.from_config(w.box("pad", "loam", 0.25, sumps=False, liner=True))


# ---- residual -----------------------------------------------------------------------------------------------------
def test_discrete_hydrostatic_state_is_still():
    b = small_box(dz=[0.1, 0.2, 0.05, 0.1, 0.15, 0.1])
    h = Host(b)
    zc = np.cumsum(b.dz) - 0.5 * b.dz                                   # centre heights by k
    p = (0.3 - zc)[:, None, None] * np.ones((b.nz, b.ny, b.nx))        # water table at 0.3 m
    F = h.residual(p, OldState.of(h, p), dt=0.01, rain=0.0)
    assert np.max(np.abs(F)) < 1e-15


def test_conservation_identity():
    rng = np.random.default_rng(1)
    b = small_box()
    h = Host(b)
    p = -rng.uniform(0.05, 3.0, (b.nz, b.ny, b.nx))
    p[-1] = rng.uniform(-0.02, 0.01, (b.ny, b.nx))
    p_old = p - rng.uniform(-0.05, 0.05, p.shape)
    dt, rain = 0.003, 0.5
    old = OldState.of(h, p_old)
    F = h.residual(p, old, dt=dt, rain=rain)
    S_new, _ = b.soil.sat(p)
    S_old, _ = b.soil.sat(p_old)
    V = b.cell_volume()
    store = (b.porosity * V * (S_new - S_old)).sum() + (b.Ss * V * (p * S_new - p_old * S_old)).sum()
    pond = b.area * (np.maximum(p[-1], 0) - np.maximum(p_old[-1], 0)).sum()
    out = sum(v.sum() for v in h.edge_out(p).values())
    expect = store + pond + dt * out - dt * rain * b.area * b.nx * b.ny
    assert abs(F.sum() - expect) < 1e-13 * max(1.0, abs(expect))


def test_horizontal_and_vertical_flux_by_hand():
    b = small_box(nx=2, ny=1, nz=2, dz=[0.1, 0.1], sx=np.array([[-0.05, 0.05]]), sy=np.zeros((1, 2)))
    h = Host(b)
    p = np.array([[[-0.5, -0.8]], [[-0.6, -0.65]]])                    # (k, j, i)
    F = h.residual(p, OldState.of(h, p), dt=1.0, rain=0.0).reshape(p.shape)
    kr, _ = b.soil.kr(p)
    Ks = b.soil.Ks
    ux0 = b.dy * 0.1 * Ks * (p[0, 0, 0] - p[0, 0, 1]) / b.dx * kr[0, 0, 0]        # bottom row, i0 -> i1 (i0 upstream)
    ux1 = b.dy * 0.1 * Ks * (p[1, 0, 0] - p[1, 0, 1]) / b.dx * kr[1, 0, 0]
    d0 = (p[0, 0, 0] - p[1, 0, 0]) / 0.1 - 1.0                                     # k0 -> k1 in column i0 (< 0: down)
    uz0 = b.dx * b.dy * Ks * d0 * (kr[0, 0, 0] if d0 >= 0 else kr[1, 0, 0])
    d1 = (p[0, 0, 1] - p[1, 0, 1]) / 0.1 - 1.0
    uz1 = b.dx * b.dy * Ks * d1 * (kr[0, 0, 1] if d1 >= 0 else kr[1, 0, 1])
    assert np.isclose(F[0, 0, 0], ux0 + uz0, rtol=1e-13)
    assert np.isclose(F[0, 0, 1], -ux0 + uz1, rtol=1e-13)
    assert np.isclose(F[1, 0, 0], ux1 - uz0, rtol=1e-13)
    assert np.isclose(F[1, 0, 1], -ux1 - uz1, rtol=1e-13)


def test_overland_and_rain_by_hand():
    """One layer, a 3 x 2 top: the V in x (cols 0 -> +x, 2 -> -x), +y flow; only the y = W edge sheds (overlandsum.c).
    Ks = 0 removes the soil flow between the top cells, so the residual is the surface terms alone."""
    sx = np.array([[-0.05, 0.0, 0.05], [-0.05, 0.0, 0.05]])
    b = small_box(nx=3, ny=2, nz=1, dz=[0.1], sx=sx, sy=np.full((2, 3), -0.02), Ks=0.0)
    h = Host(b)
    top = np.array([[0.004, 0.006, 0.002], [0.003, -0.01, 0.005]])
    p = top[None]
    dt, rain = 0.001, 0.5
    F = h.residual(p, OldState.of(h, p), dt=dt, rain=rain).reshape(top.shape)
    a = lambda s: np.sqrt(abs(s)) / ph.N_PF
    hp = np.maximum(top, 0) ** (5 / 3)
    qx = np.array([[1, 0, -1], [1, 0, -1]]) * a(0.05) * hp                       # x-direction cell velocities
    qy = a(0.02) * hp                                                          # +y everywhere
    G = np.zeros_like(top)
    for j in range(2):
        for i in range(2):                                                     # interior x faces
            f = max(qx[j, i], 0) - max(-qx[j, i + 1], 0)
            G[j, i] += b.dy * f; G[j, i + 1] -= b.dy * f
    for i in range(3):
        f = max(qy[0, i], 0) - max(-qy[1, i], 0)
        G[0, i] += b.dx * f; G[1, i] -= b.dx * f
        G[1, i] += b.dx * max(qy[1, i], 0)                                     # the y = W edge
    expect = dt * G - dt * rain * b.area                                       # p == p_old: no storage term
    assert np.allclose(F, expect, rtol=1e-12, atol=1e-18)
    out = h.edge_out(p)
    assert np.allclose(out["north"], b.dx * np.maximum(qy[1], 0)) and np.all(out["south"] == 0)
    assert np.all(out["east"] == 0) and np.all(out["west"] == 0)


# ---- Jacobian ------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("soil", ["clay", "loam"])
def test_jacobian_by_central_differences(soil):
    rng = np.random.default_rng(7)
    b = small_box(soil=soil, nx=3, ny=4, nz=5, dz=[0.1, 0.05, 0.1, 0.2, 0.1])
    h = Host(b)
    p = -rng.uniform(0.1, 5.0, (b.nz, b.ny, b.nx))
    p[-1] = rng.uniform(0.002, 0.01, (b.ny, b.nx)) * rng.choice([-1.0, 1.0], (b.ny, b.nx))
    old = OldState.of(h, p - 0.01)
    dt, rain = 0.002, 0.5
    F, J = h.residual(p, old, dt=dt, rain=rain, jacobian=True)
    J = J.toarray()
    flat = p.ravel()
    for c in range(flat.size):
        e = 1e-6 * max(1e-3, abs(flat[c]))              # no kink or upwind switch lies within e of the sample
        pp, pm = flat.copy(), flat.copy()
        pp[c] += e; pm[c] -= e
        fd = (h.residual(pp.reshape(p.shape), old, dt=dt, rain=rain) - h.residual(pm.reshape(p.shape), old, dt=dt, rain=rain)) / (2 * e)
        scale = np.max(np.abs(J[:, c])) + 1e-30
        assert np.allclose(J[:, c], fd, rtol=1e-5, atol=1e-6 * scale), (c, J[:, c], fd)


def test_edge_out_is_the_boundary_part_of_the_residual():
    """With no storage change and no rain, the summed residual is dt x the summed edge outflow."""
    b = small_box(nx=4, ny=5, nz=2, dz=[0.1, 0.1])
    h = Host(b)
    p = np.full((b.nz, b.ny, b.nx), -0.3)
    p[-1] = 0.004
    F = h.residual(p, OldState.of(h, p), dt=0.01, rain=0.0)
    assert np.isclose(F.sum(), 0.01 * sum(v.sum() for v in h.edge_out(p).values()), rtol=1e-12)
