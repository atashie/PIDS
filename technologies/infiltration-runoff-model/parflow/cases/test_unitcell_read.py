"""Tests of the repeat-unit reader's arithmetic (written before unitcell_read.py)."""
import numpy as np
import pytest

import unitcell_read as ur


def test_layout_registered_and_refined_mesh():
    for f in (1, 2):
        lay = ur.Layout(refine=f)
        assert lay.nx == 144 * f and lay.nz == 48 * f
        assert lay.unit_cols(0) == list(range(0, 16 * f))
        fc = lay.fill_cols(4)                                        # unit 5 (0-based 4): soil 0.375, channel 0.25, soil 0.375
        assert fc == list(range(64 * f + 6 * f, 64 * f + 10 * f))
        assert lay.soil_top_cols(4) == list(range(64 * f, 64 * f + 6 * f)) + list(range(64 * f + 10 * f, 80 * f))
        assert lay.fill_layers() == list(range(43 * f, 48 * f))      # the channel's 0.3125 m: 5 cells, 10 at half size
        assert lay.plane_face(3) == 48 * f                           # the plane x = 3 m between units 3 and 4
        assert lay.base_center_cols(4) == [fc[len(fc) // 2 - 1], fc[len(fc) // 2]]


def test_kinematic_face_flux_matches_parflow_upwinding():
    lay = ur.Layout()
    p_top = np.zeros(lay.nx)
    p_top[10] = 0.002
    p_top[11] = -0.1
    F = ur.overland_faces(p_top, lay)                                # (nx + 1) faces, m^3/d, + toward +x
    q = np.sqrt(ur.SLOPE) / ur.N_PF * 0.002 ** (5.0 / 3.0) * lay.dy
    assert F.shape == (lay.nx + 1,)
    assert F[11] == pytest.approx(q)                                 # the face east of cell 10 carries cell 10's q
    assert F[10] == 0.0 and F[12] == 0.0
    assert F[0] == 0.0                                               # the upslope edge is closed
    p_top[-1] = 0.001
    F = ur.overland_faces(p_top, lay)
    assert F[-1] == pytest.approx(np.sqrt(ur.SLOPE) / ur.N_PF * 0.001 ** (5.0 / 3.0) * lay.dy)   # the outlet


def test_top_exchange_from_the_surface_balance():
    lay = ur.Layout()
    nx = lay.nx
    rain, dt = 0.5, 0.01
    pond0, pond1 = np.zeros(nx), np.zeros(nx)
    pond1[5] = 1e-4                                                  # m^3 of new pond on cell 5
    F = np.zeros(nx + 1)
    F[5] = 2e-3                                                      # m^3/d arriving at cell 5 from the west
    E = ur.top_exchange(rain, dt, F, pond0, pond1, lay)
    a = lay.dx * lay.dy
    assert E[5] == pytest.approx(rain * a * dt + 2e-3 * dt - 1e-4)
    assert E[4] == pytest.approx(rain * a * dt - 2e-3 * dt)
    assert E[0] == pytest.approx(rain * a * dt)


def test_gross_and_net_exchange_of_one_fill():
    lay = ur.Layout()
    nz, nx = lay.nz, lay.nx
    vx = np.zeros((nz, nx + 1))
    vz = np.zeros((nz + 1, nx))
    fc, fl = lay.fill_cols(0), lay.fill_layers()
    vx[fl[0], fc[0]] = -1.0                                          # left wall: flow toward -x = out of the fill
    vx[fl[1], fc[0]] = +0.5                                          # left wall: into the fill
    vx[fl[0], fc[-1] + 1] = +2.0                                     # right wall: toward +x = out of the fill
    vz[fl[0], fc[1]] = -3.0                                          # base face under the fill: downward = out
    X = ur.fill_exchange(vx, vz, 0, lay, dt=0.1)
    A_x, A_z = lay.dy * lay.dz, lay.dx * lay.dy
    assert X["wall_out"] == pytest.approx(0.1 * (1.0 + 2.0) * A_x)
    assert X["wall_in"] == pytest.approx(0.1 * 0.5 * A_x)
    assert X["base_out"] == pytest.approx(0.1 * 3.0 * A_z)
    assert X["base_in"] == 0.0
    assert X["net"] == pytest.approx(X["wall_out"] + X["base_out"] - X["wall_in"] - X["base_in"])


def test_plane_flows_split_surface_and_subsurface():
    lay = ur.Layout()
    vx = np.zeros((lay.nz, lay.nx + 1))
    vx[:, lay.plane_face(2)] = 0.01
    F = np.zeros(lay.nx + 1)
    F[lay.plane_face(2)] = 0.3
    M = ur.plane_flows(vx, F, lay, dt=0.2)
    assert M["sub"][2] == pytest.approx(0.2 * 0.01 * lay.nz * lay.dy * lay.dz)
    assert M["surf"][2] == pytest.approx(0.2 * 0.3)
    assert M["sub"].shape == (10,) and M["sub"][0] == 0.0


def test_equilibrium_profile_law():
    D, w = ur.CH_D, ur.CH_W
    S_full = ur.eq_store(10.0)                                       # the whole fill saturated
    assert S_full == pytest.approx(ur.FILL["theta_s"] * w * D * ur.DY, rel=1e-9)
    S_dry = ur.eq_store(-50.0)
    assert S_dry == pytest.approx(ur.FILL["theta_r"] * w * D * ur.DY, rel=1e-3)
    z = np.linspace(0.0, D, 200001)
    num = np.trapezoid(ur.theta_vg(0.05 - z, ur.FILL), z) * w * ur.DY
    assert ur.eq_store(0.05) == pytest.approx(num, rel=1e-6)


def test_linear_law():
    assert ur.lin_store(0.1, s0=0.002) == pytest.approx(0.002 + 0.385 * ur.CH_W * ur.DY * 0.1)
    assert ur.lin_store(-1.0, s0=0.002) == pytest.approx(0.002)
    assert ur.lin_store(0.5, s0=0.0) == pytest.approx(0.385 * ur.CH_W * ur.DY * ur.CH_D)


def test_cumulate():
    v = np.array([[0.0, 1.0], [2.0, 3.0]])
    c = ur.cumulate(v)
    assert c.shape == (3, 2)
    assert np.allclose(c[0], 0.0) and np.allclose(c[-1], [2.0, 4.0])


# ---- the unit-cascade change (registration 2026-12-18 §3, §9): run-on counted as an inflow ------------------------------
def test_run_on_enters_the_first_surface_face():
    lay = ur.Layout(n_units=1)
    assert lay.nx == 16 and lay.fill_cols(0) == [6, 7, 8, 9] and lay.plane_face(1) == 16
    p_top = np.zeros(lay.nx)
    F = ur.overland_faces(p_top, lay, inflow=0.3)
    assert F[0] == pytest.approx(0.3) and F[1] == 0.0 and F[-1] == 0.0
    E = ur.top_exchange(0.5, 0.01, F, np.zeros(lay.nx), np.zeros(lay.nx), lay)
    assert E[0] == pytest.approx(0.5 * lay.dx * lay.dy * 0.01 + 0.3 * 0.01)    # rain on the cell + the run-on of the step
    assert E[1] == pytest.approx(0.5 * lay.dx * lay.dy * 0.01)


def test_plane_flows_of_one_unit_carry_the_run_on_and_the_outflow():
    lay = ur.Layout(n_units=1)
    vx = np.zeros((lay.nz, lay.nx + 1))
    F = np.zeros(lay.nx + 1)
    F[0], F[-1] = 0.3, 0.2
    M = ur.plane_flows(vx, F, lay, dt=0.1)
    assert M["surf"].shape == (2,) and M["surf"][0] == pytest.approx(0.03) and M["surf"][1] == pytest.approx(0.02)


def test_the_strip_default_is_unchanged():
    lay = ur.Layout()
    assert lay.nx == 144 and ur.overland_faces(np.zeros(lay.nx), lay)[0] == 0.0


def test_applied_run_on_from_the_first_cells_soil_side():
    """The run-on ParFlow took in over a step: the first top cell's soil-side intake (storage change + outflow through its
    subsurface faces) minus what its surface balance supplies without run-on (rain - surface out - change of pond)."""
    lay = ur.Layout(n_units=1)
    rain, dt, a = 0.5, 0.01, lay.dx * lay.dy
    F = np.zeros(lay.nx + 1)
    F[1] = 0.2                                                     # passed on from cell 0 to cell 1, m^3/d
    pond0, pond1 = 0.0, 1e-5
    soil_side = 4e-3                                               # storage change + subsurface outflow of cell 0 [m^3]
    got = ur.applied_run_on(soil_side, rain, dt, F, pond0, pond1, lay)
    assert got == pytest.approx(soil_side - (rain * a * dt - 0.2 * dt - 1e-5))


# ---- the single-unit mesh and stall change (registration 2026-12-18, §2, §3, §9): levels (rx, rz) and variable dz ----------
GRADED = [0.0625] * 47 + [0.03125, 0.015625, 0.0078125, 0.0078125]


def test_layout_at_unequal_levels():
    lay = ur.Layout(n_units=1, rx=2, rz=1)
    assert (lay.nx, lay.nz, lay.dx, lay.dz) == (32, 48, 0.03125, 0.0625)
    assert lay.fill_cols(0) == list(range(12, 20)) and lay.fill_layers() == list(range(43, 48))
    lay = ur.Layout(n_units=1, rx=1, rz=4)
    assert (lay.nx, lay.nz) == (16, 192) and lay.fill_cols(0) == [6, 7, 8, 9]
    assert lay.fill_layers() == list(range(172, 192))               # 0.3125 m in cells of 0.015625 m
    assert np.allclose(lay.dzk, 0.015625) and lay.uniform


def test_layout_with_graded_layers():
    lay = ur.Layout(n_units=1, rx=1, rz=1, dz_layers=GRADED)
    assert lay.nz == 51 and not lay.uniform
    assert lay.dzk.sum() == pytest.approx(3.0)
    assert lay.fill_layers() == list(range(43, 51))                 # 4 layers of 0.0625 m and the 4 thin top layers
    assert lay.dzk[lay.fill_layers()].sum() == pytest.approx(0.3125)
    zc = lay.zc()
    assert zc[0] == pytest.approx(0.03125) and zc[46] == pytest.approx(2.90625)
    assert zc[47] == pytest.approx(2.953125) and zc[50] == pytest.approx(3.0 - 0.00390625)
    assert lay.dzk[lay.fill_layers()[0]] == 0.0625                  # the fill's base layer, for the base-head rule
    with pytest.raises(ValueError):                                 # the channel's base must lie on a cell face
        ur.Layout(n_units=1, dz_layers=[0.0625] * 44 + [0.1, 0.1, 0.0125])


def test_cell_volumes_and_face_areas_follow_the_layers():
    lay = ur.Layout(n_units=1, dz_layers=GRADED)
    V = ur.cell_volumes(lay)
    assert V.shape == (51, 1) and V[50, 0] == pytest.approx(lay.dx * lay.dy * 0.0078125)
    assert V.sum() * lay.nx == pytest.approx(3.0 * 1.0 * lay.dy)
    uni = ur.Layout(n_units=1)
    assert np.all(ur.cell_volumes(uni) == uni.dx * uni.dy * uni.dz)  # the uniform case is the old scalar, bit for bit


def test_fill_exchange_uses_each_layers_wall_area():
    lay = ur.Layout(n_units=1, dz_layers=GRADED)
    vx = np.zeros((lay.nz, lay.nx + 1))
    vz = np.zeros((lay.nz + 1, lay.nx))
    fc = lay.fill_cols(0)
    vx[50, fc[-1] + 1] = 2.0                                         # out through the right wall in the thinnest layer
    vx[43, fc[0]] = -1.0                                             # out through the left wall in a 0.0625 m layer
    X = ur.fill_exchange(vx, vz, 0, lay, dt=0.5)
    assert X["wall_out"] == pytest.approx((2.0 * 0.0078125 + 1.0 * 0.0625) * lay.dy * 0.5)


def test_plane_flows_use_each_layers_area():
    lay = ur.Layout(n_units=1, dz_layers=GRADED)
    vx = np.zeros((lay.nz, lay.nx + 1))
    vx[:, 8] = 1.0                                                   # a uniform velocity through x = 0.5 m (not a plane)
    vx[:, 16] = 1.0                                                  # the downslope edge is a plane (closed in ParFlow)
    M = ur.plane_flows(vx, np.zeros(lay.nx + 1), lay, dt=1.0)
    assert M["sub"][1] == 0.0                                        # the sides are closed
    assert ur.layer_face_flow(vx, 8, lay) == pytest.approx(3.0 * lay.dy)


def test_surface_bins_and_first_cell():
    for rx in (1, 2, 8):
        lay = ur.Layout(n_units=1, rx=rx, rz=1)
        E = np.arange(lay.nx, dtype=float)
        b = ur.surface_bins(E, lay)
        assert b.shape == (16,) and b.sum() == pytest.approx(E.sum())
        assert b[0] == pytest.approx(E[:rx].sum()) and b[15] == pytest.approx(E[-rx:].sum())


def test_regions_partition_the_unit():
    for kw in (dict(rx=1, rz=1), dict(rx=4, rz=2), dict(dz_layers=GRADED)):
        lay = ur.Layout(n_units=1, **kw)
        R = ur.region_masks(lay)
        assert list(R) == ["up", "channel", "down", "below"]
        total = sum(m.astype(int) for m in R.values())
        assert np.all(total == 1)
        fl = lay.fill_layers()
        assert R["up"][fl[0], lay.fill_cols(0)[0] - 1] and not R["up"][fl[0] - 1, 0]
        assert R["channel"][fl[-1], lay.fill_cols(0)[0]] and R["down"][fl[0], lay.fill_cols(0)[-1] + 1]
        assert R["below"][fl[0] - 1, lay.fill_cols(0)[0]]
        x0 = lay.dx * np.array([c for c in range(lay.nx) if R["up"][fl[0], c]])
        assert x0.max() + lay.dx == pytest.approx(0.375)             # every level resolves the same x and z limits
        assert lay.zc()[fl[0]] - lay.dzk[fl[0]] / 2 == pytest.approx(3.0 - 0.3125)


def test_base_head_and_top_pressure_use_the_local_layer():
    lay = ur.Layout(n_units=1, dz_layers=GRADED)
    P = np.zeros((lay.nz, lay.nx))
    c = lay.base_center_cols(0)
    P[43, c] = 0.1
    P[50, c] = 0.02
    assert ur.base_head(P, lay, 0) == pytest.approx(0.1 + 0.0625 / 2)
    assert ur.fill_top_pressure(P, lay, 0) == pytest.approx(0.02)


def test_layout_of_a_manifest():
    assert ur.layout_of(dict(refine=2)).nx == 288                           # the strip
    assert ur.layout_of(dict(refine=1, n_units=1)).nx == 16                  # a cascade unit
    lay = ur.layout_of(dict(refine=None, n_units=1, rx=2, rz=4, dz_layers=None))
    assert (lay.nx, lay.nz) == (32, 192)
    lay = ur.layout_of(dict(refine=None, n_units=1, rx=1, rz=1, dz_layers=GRADED))
    assert lay.nz == 51
