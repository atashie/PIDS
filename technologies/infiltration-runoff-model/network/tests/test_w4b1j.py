"""W4b-1j (prereg 2026-10-05 §4): stage R -- C1 at four grids. The deck's grid option, each grid's trench box, the depth
grouping, the paired outcome, the readings' labels and the decision. Synthetic fields; no ParFlow run."""
import numpy as np
import pytest

from test_w4b_extensions import _ladder                              # noqa: E402


def _j():
    _ladder()
    import w4b1j as j
    return j


def _cb():
    _ladder()
    import contour_box as cb
    return cb


# ---- the grids and the deck -------------------------------------------------------------------------------------------
def test_every_grid_puts_the_trench_on_cell_faces():
    j = _j()
    import w4b1f_loam as fl
    assert j.grid_box(j.GRIDS["G0"]) == fl.RES_BOX_C
    for name, gd in j.GRIDS.items():
        r0, r1, c0, c1 = j.grid_box(gd)
        assert (r0, r1) == (0, 9)
        assert c0 * gd["dx"] == pytest.approx(1.25, abs=1e-12) and (c1 + 1) * gd["dx"] == pytest.approx(1.50, abs=1e-12)
        assert gd["nx"] * gd["dx"] == pytest.approx(3.0, abs=1e-12) and gd["nz"] * gd["dz"] == pytest.approx(1.0, abs=1e-12)


def test_the_deck_without_a_grid_is_the_archived_deck():
    j, cb = _j(), _cb()
    kw = dict(feature=True, ic_pfb="ic.pfb", stop=0.6, dump=0.015, rain=0.5)
    a = cb.build_resolved_run("x", "/tmp", **kw).to_dict()
    b = cb.build_resolved_run("x", "/tmp", grid=j.GRIDS["G0"], **kw).to_dict()
    assert a == b
    c = cb.build_resolved_run("x", "/tmp", grid=j.GRIDS["G1"], **kw).to_dict()
    assert {k for k in a if a[k] != c.get(k)} == {"ComputationalGrid.NX", "ComputationalGrid.DX"}
    z = cb.build_resolved_run("x", "/tmp", grid=j.GRIDS["Gz"], **kw).to_dict()
    assert {k for k in a if a[k] != z.get(k)} == {"ComputationalGrid.NX", "ComputationalGrid.DX", "ComputationalGrid.NZ", "ComputationalGrid.DZ"}


def test_the_supply_field_keeps_its_volume_rate_on_every_grid():
    j, cb = _j(), _cb()
    assert np.array_equal(cb.fill_supply_field(0.5), cb.fill_supply_field(0.5, grid=j.GRIDS["G0"]))
    for gd in j.GRIDS.values():
        f = cb.fill_supply_field(0.5, grid=gd)
        assert f.shape == (gd["nz"], 10, gd["nx"])
        assert float(f.sum() * gd["dx"] * cb.DY * gd["dz"]) == pytest.approx(0.5, rel=1e-12)
        assert np.flatnonzero(f.reshape(gd["nz"], -1).any(axis=1)).tolist() == [gd["nz"] - 1]   # the top layer only


def test_the_ic_is_hydrostatic_on_each_grid():
    j, cb = _j(), _cb()
    for gd in j.GRIDS.values():
        sx, _ = cb.slope_fields(gd["nx"], 10)
        p = cb.flat_wt_field(sx, gd["dx"], gd["nz"], gd["dz"])
        z = cb.true_elevation(sx, gd["dx"], gd["nz"], gd["dz"])
        assert p.shape == (gd["nz"], 10, gd["nx"])
        assert np.abs(p + z - cb.Z_WT).max() < 1e-14


# ---- the quantities ---------------------------------------------------------------------------------------------------
def test_top_layers_are_the_top_0p0625_m():
    j = _j()
    assert j.top_layers(16, 0.0625) == [15]
    assert j.top_layers(32, 0.03125) == [30, 31]
    top, below = j.split_top(np.arange(32, dtype=float), 32, 0.03125)
    assert top == 30.0 + 31.0 and below == float(np.arange(30).sum())


def test_phase_windows_pick_frames_by_time():
    j = _j()
    t = np.concatenate([np.arange(41) * 0.015, 0.6 + np.arange(1, 41) * 0.0075])
    idx = j.phase_windows(t, dict(filling=(0.0, 0.15), full=(0.15, 0.66), drain=(0.66, 0.9)))
    assert idx == dict(filling=(0, 10), full=(10, 48), drain=(48, 80))
    with pytest.raises(ValueError):
        j.phase_windows(t, dict(x=(0.0, 0.151)))


def test_paired_outcome_is_the_storage_difference():
    j = _j()
    Sf, Sb = np.array([10.0, 12.0, 15.0]), np.array([10.0, 11.0, 11.5])
    Pf, Pb = np.array([0.0, 0.5, 0.0]), np.array([0.0, 1.0, 2.0])
    assert j.paired_outcome(Sf, Pf, Sb, Pb).tolist() == [0.0, 0.5, 1.5]


def test_wall_layers_reproduce_the_face_meter():
    j = _j()
    import w4b1f_loam as fl
    rng = np.random.default_rng(3)
    nz, ny, nx = 4, 3, 8
    box = (0, ny - 1, 3, 4)
    geom = dict(dx=0.25, dy=0.2, dz=0.1, dzs=np.ones(nz))
    frames = []
    for n, t in enumerate((0.0, 0.1, 0.25)):
        z = (n == 0)
        frames.append(dict(t=t, velx=np.zeros((nz, ny, nx + 1)) if z else rng.normal(size=(nz, ny, nx + 1)),
                           vely=np.zeros((nz, ny + 1, nx)) if z else rng.normal(size=(nz, ny + 1, nx)),
                           velz=np.zeros((nz + 1, ny, nx)) if z else rng.normal(size=(nz + 1, ny, nx))))
    w = j.wall_layers(frames, box, geom)
    r = [fl.face_rates(f["velx"], f["vely"], f["velz"], box, 0.25, 0.2, 0.1, np.ones(nz)) for f in frames[1:]]
    r = [r[0]] + r                                                          # A2's initial rule: frame 0 takes frame 1's
    lo = [x["side_lo"].sum(axis=1) for x in r]
    exp = 0.5 * 0.1 * (lo[0] + lo[1]) + 0.5 * 0.15 * (lo[1] + lo[2])
    assert np.allclose(w["side_lo"], exp, rtol=0, atol=1e-12)
    assert np.allclose(w["all"], sum(w[p] for p in fl.WALLS), rtol=0, atol=1e-12)


# ---- the readings and the decision ------------------------------------------------------------------------------------
def test_labels_at_their_boundaries():
    j = _j()
    lab = lambda g0, g1, g2, gz, tau=0.1: j.label(dict(G0=g0, G1=g1, G2=g2, Gz=gz), tau)["label"]
    assert lab(100.0, 101.0, 100.0, 101.0) == "converged at the reference resolution"
    assert lab(80.0, 101.0, 100.0, 101.0) == "converged above the reference resolution"
    assert lab(50.0, 80.0, 100.0, 80.0) == "not converged"                   # r2 = 0.2
    assert lab(100.0, 100.0, 100.0, 120.0) == "not converged"                # rz = 0.2
    r = j.label(dict(G0=90.0, G1=99.0, G2=100.0, Gz=99.0), 0.1)
    assert r["r2"] == pytest.approx(0.01) and r["r0"] == pytest.approx(0.1) and r["label"] == "converged at the reference resolution"
    assert j.label(dict(G0=1.0, G1=1.0, G2=0.0, Gz=1.0), 0.1)["label"] == "not converged"   # a zero finest value


def test_the_decision_table():
    j = _j()
    at, above, no = "converged at the reference resolution", "converged above the reference resolution", "not converged"
    assert j.decision(at, at, at) == "(i)"
    assert j.decision(at, no, at) == "(i)"                                  # (i) reads R-T and R-O only
    assert j.decision(no, at, at) == "(ii)"
    assert j.decision(above, at, at) == "(ii)"
    assert j.decision(no, at, above) == "(iii)"
    assert j.decision(at, at, no) == "(iii)"
    assert j.decision(no, no, at) == "(iii)"                                # not covered -> (iii)
    assert j.decision(at, at, "not readable") == "(iii)"


# ---- prereg §7 deviation 1: the linear block ---------------------------------------------------------------------------
def test_the_linear_block_changes_only_the_linear_keys():
    j, cb = _j(), _cb()
    kw = dict(feature=True, ic_pfb="ic.pfb", stop=0.6, dump=0.015, rain=0.5, grid=j.GRIDS["G1"])
    a = cb.build_resolved_run("x", "/tmp", **kw).to_dict()
    assert a == cb.build_resolved_run("x", "/tmp", linear=None, **kw).to_dict()
    b = cb.build_resolved_run("x", "/tmp", linear=j.LINEAR_LADDER[0], **kw).to_dict()
    assert {k for k in set(a) | set(b) if a.get(k) != b.get(k)} == {"Solver.Linear.KrylovDimension", "Solver.Linear.MaxRestart"}
    assert (b["Solver.Linear.KrylovDimension"], b["Solver.Linear.MaxRestart"]) == (60, 6)
    c = cb.build_resolved_run("x", "/tmp", linear=j.LINEAR_LADDER[2], **kw).to_dict()
    assert {k for k in set(a) | set(c) if a.get(k) != c.get(k)} == {"Solver.Linear.KrylovDimension", "Solver.Linear.MaxRestart",
                                                                       "Solver.Linear.Preconditioner.PCMatrixType"}


def test_g_lin_flags_a_quantity_beyond_a_tenth_of_tau():
    j = _j()
    assert j.g_lin(100.0, 100.9, 0.1)["passes"] and not j.g_lin(100.0, 101.1, 0.1)["passes"]
    assert j.g_lin(-20.0, -20.09, 0.05)["passes"] and not j.g_lin(-20.0, -20.11, 0.05)["passes"]


def test_face_law_on_a_synthetic_face():
    j = _j()
    nz, ny, nx = 2, 3, 6
    zc = np.zeros((nz, ny, nx))
    press = np.zeros((nz, ny, nx))
    press[-1, :, 3] = -0.15                                                # the fill's first column at -0.15 m
    q = j.face_law(press, zc, (0, ny - 1, 3, 4), dict(dx=0.0625, dz=0.0625), 0.25, 864.0, top=[nz - 1])
    K = 2 * 0.25 * 864.0 / (0.25 + 864.0)
    assert q == pytest.approx(K * 0.15 / 0.0625 * ny * 0.2 * 0.0625, rel=1e-12)
