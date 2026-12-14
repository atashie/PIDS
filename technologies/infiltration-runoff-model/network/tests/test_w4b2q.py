"""W4b-2q (prereg docs/plans/2026-10-15-W4b-2q-reference-qualification-prereg.md §5.1): U1 - U11 -- the replay builder, the
represented host meter and its region classes on synthetic steps with known answers, the domain closure against the ledger's
residual, the metered T_rep identity, the resolved partition meter, the contact's allocation, the forced schedule, the
tolerances and the qualification categories, the identity gates' arithmetic, the stages' refusals and stop rules, and the
readers given a run directory (skipped when the archives are absent). No ParFlow run.

Written before the code."""
import json
import os
from collections import Counter

import numpy as np
import pytest

from test_w4b_extensions import _ladder                                  # noqa: E402

K_FO = os.path.expanduser("~/parflow-runs/w4b2c/K_fo")
W4B2R = os.path.expanduser("~/parflow-runs/w4b2r")
W4B2A = os.path.expanduser("~/parflow-runs/w4b2a")
LITRE = 1e-3


def _q():
    _ladder()
    import w4b2q
    return w4b2q


def _r():
    _ladder()
    import w4b2r
    return w4b2r


def _a():
    _ladder()
    import w4b2a
    return w4b2a


# ---- a small synthetic host: 5 layers, 4 rows, 3 columns; the region = the top cell and two sealed cells of column 1, rows 0-2
NZ, NY, NX, TOP, COL, NR = 5, 4, 3, 4, 1, 3
DX, DY = 0.25, 0.2
THICK = np.array([0.5, 0.5, 0.25, 0.25, 0.0625])
DZN = 0.3                                                                 # the nominal DZ the evaptranssum file is scaled by


def _g(por=0.4, ss=0.0):
    q = _q()
    return q.host_geom(dx=DX, dy=DY, thick=THICK, por=por, ss=ss, dz_nom=DZN, shape=(NZ, NY, NX))


def _rowmap():
    q = _q()
    sealed = np.zeros((NZ, NY, NX), bool)
    sealed[2:4, :NR, COL] = True
    return q.rowmap_of(sealed, top=TOP, col=COL, nrow=NR, shape=(NZ, NY, NX))


def _zero_vel():
    return np.zeros((NZ, NY, NX + 1)), np.zeros((NZ, NY + 1, NX)), np.zeros((NZ + 1, NY, NX))


def _state(p=-1.0, s=0.5):
    return dict(press=np.full((NZ, NY, NX), float(p)), satur=np.full((NZ, NY, NX), float(s)))


def _step(g, st0, st1, vel=None, qx=None, qy=None, osum=None, esum=None, bc=0.0, dt=0.01):
    q = _q()
    vel = _zero_vel() if vel is None else vel
    qx = np.zeros((NY, NX)) if qx is None else qx
    qy = np.zeros((NY, NX)) if qy is None else qy
    osum = np.zeros((NY, NX)) if osum is None else osum
    esum = np.zeros((NZ, NY, NX)) if esum is None else esum
    return q.cell_closure(g, st0, st1, vel, qx, qy, osum, esum, bc, dt)


# ---- U1: the replay builder ------------------------------------------------------------------------------------------------
def _db():
    return {"FileVersion": "4", "TimingInfo.DumpInterval": "0.003472", "TimingInfo.StopTime": "0.003472", "TimeStep.InitialStep": "8.6e-05",
            "TimeStep.MaxStep": "0.003472", "TimeStep.MinStep": "1e-06", "Solver.Nonlinear.ResidualTol": "1e-06",
            "Solver.PrintOverlandSum": "True", "Solver.PrintEvapTransSum": "True", "Geom.domain.ICPressure.FileName": "c0019r2a0.out.press.00001.pfb",
            "Solver.EvapTrans.FileName": "src0020r2.pfb", "Geom.domain.FBx.FileName": "fbx.pfb", "Mannings.FileName": "manning.pfb",
            "TopoSlopesX.FileName": "slope_x.pfb", "Patch.z_upper.BCPressure.alltime.Value": "-0.5"}


def test_U1_the_replay_changes_only_the_named_keys_and_stages_the_file_inputs(tmp_path):
    q = _q()
    db = _db()
    new, ch = q.replay_db(db)                                                # H1: the identity + the meter
    assert set(ch) == {"TimingInfo.DumpInterval", "Solver.PrintVelocities", "Solver.PrintQxOverland", "Solver.PrintQyOverland"}
    assert new["TimingInfo.DumpInterval"] == "-1" and all(new[k] == "True" for k in q.PRINTS)
    assert {k: v for k, v in new.items() if k not in ch} == {k: v for k, v in db.items() if k not in ch}
    new2, ch2 = q.replay_db(db, tol_mult=0.01)                               # H2
    assert set(ch2) - set(ch) == {"Solver.Nonlinear.ResidualTol"} and float(new2["Solver.Nonlinear.ResidualTol"]) == 1e-06 * 0.01
    new3, ch3 = q.replay_db(db, tol_mult=0.01, step_div=2.0)                 # H3
    assert set(ch3) - set(ch2) == {"TimeStep.InitialStep", "TimeStep.MaxStep"}
    assert float(new3["TimeStep.InitialStep"]) == 8.6e-05 / 2 and float(new3["TimeStep.MaxStep"]) == 0.003472 / 2
    assert new3["TimeStep.MinStep"] == "1e-06" and new3["TimingInfo.StopTime"] == "0.003472"
    assert q.staged_inputs(db) == sorted(["c0019r2a0.out.press.00001.pfb", "src0020r2.pfb", "fbx.pfb", "manning.pfb", "slope_x.pfb"])
    src, dst = tmp_path / "src", tmp_path / "dst"
    src.mkdir()
    for f in q.staged_inputs(db) + ["fbx.pfb.dist", "unrelated.pfb"]:
        (src / f).write_text(f)
    q.write_db(str(src / "c0020r2a0.pfidb"), db)
    import pf_logs
    assert pf_logs.read_pfidb(str(src / "c0020r2a0.pfidb")) == db                  # the writer round-trips ParFlow's layout
    rec = q.stage_replay(str(src), "c0020r2a0", str(dst), tol_mult=1.0, step_div=1.0)
    assert sorted(os.listdir(dst)) == sorted(q.staged_inputs(db) + ["fbx.pfb.dist", "c0020r2a0.pfidb"])
    assert pf_logs.read_pfidb(str(dst / "c0020r2a0.pfidb")) == new and set(rec["changed"]) == set(ch)
    with pytest.raises(FileExistsError):                                       # a replay directory is fresh
        q.stage_replay(str(src), "c0020r2a0", str(dst))
    (src / "slope_x.pfb").unlink()
    with pytest.raises(FileNotFoundError):                                     # a missing input is an error, never skipped
        q.stage_replay(str(src), "c0020r2a0", str(tmp_path / "dst2"))


@pytest.mark.skipif(not os.path.isdir(K_FO), reason="K_fo archive absent")
def test_U1_on_an_archived_key_database():
    q = _q()
    import pf_logs
    db = pf_logs.read_pfidb(os.path.join(K_FO, "c0020r2a0.pfidb"))
    assert q.staged_inputs(db) == sorted(["c0019r2a0.out.press.00001.pfb", "src0020r2.pfb", "fbx.pfb", "fby.pfb", "fbz.pfb", "manning.pfb",
                                          "slope_x.pfb", "slope_y.pfb"])
    new, ch = q.replay_db(db)
    assert set(ch) == {"TimingInfo.DumpInterval", "Solver.PrintVelocities", "Solver.PrintQxOverland", "Solver.PrintQyOverland"}


# ---- the exact native step sequence -----------------------------------------------------------------------------------------
def _parflow_steps(initial, max_step, stop, fails, growth=1.3, min_step=1e-6):
    """ParFlow's Growth rule with failures (solver_richards.c: dt = InitialStep before the loop, a selection at every converged
    step, so the first step is grown; t -= dt, dt *= 0.5 on a failure; the stop truncation). §10 deviation 3."""
    t, dt, out = 0.0, initial, []
    s = 0
    while t < stop:
        dt = min(max(dt * growth, min_step), max_step)
        for a in range(fails.get(s, 0) + 1):
            if t + dt >= stop:
                dt = stop - t
            t += dt
            if a < fails.get(s, 0):
                t -= dt
                dt = 0.5 * dt
        out.append((t, dt))
        s += 1
    return out


def test_the_step_sequence_is_rebuilt_exactly_from_the_keys_and_the_printed_table():
    q = _q()
    for fails in ({}, {2: 1, 5: 2}):
        ref = _parflow_steps(8.6e-05, 0.003472, 0.003472, fails)
        rows = [(f"{t:e}", f"{d:e}") for t, d in ref]
        got = q.step_sequence(initial=8.6e-05, max_step=0.003472, min_step=1e-6, stop=0.003472, rows=rows)
        assert got["ok"] and got["t"] == [t for t, _ in ref] and got["dt"] == [d for _, d in ref]
        assert got["failures"] == [fails.get(s, 0) for s in range(len(ref))]
    rows = [(f"{t:e}", f"{d:e}") for t, d in _parflow_steps(8.6e-05, 0.003472, 0.003472, {})]
    rows[3] = (rows[3][0], f"{float(rows[3][1]) * 1.01:e}")                     # a table the rule cannot produce
    assert not q.step_sequence(initial=8.6e-05, max_step=0.003472, min_step=1e-6, stop=0.003472, rows=rows)["ok"]


# ---- U2: the host meter on a synthetic state ---------------------------------------------------------------------------------
def test_U2_storage_pond_sources_rain_and_a_conservative_step_closes_to_zero():
    q = _q()
    g = _g(por=0.4, ss=1e-4)
    dt = 0.01
    st0, st1 = _state(-1.0, 0.5), _state(-1.0, 0.5)
    V = DX * DY * THICK
    # cell A (1, 0, 0) gives 2 mL to cell B (1, 0, 1) across their x-face; the face's flux is + x
    st1["satur"][1, 0, 0] -= 2e-6 / (0.4 * V[1])
    st1["satur"][1, 0, 1] += 2e-6 / (0.4 * V[1])
    vel = _zero_vel()
    vel[0][1, 0, 1] = 2e-6 / (DY * THICK[1] * dt)
    # rain 0.5 m/d on every column ponds on the top cells (no infiltration): the pond rises by 0.5 dt
    st0["press"][TOP], st1["press"][TOP] = 0.0, 0.5 * dt
    st1["satur"][TOP] = st0["satur"][TOP]
    # a source of 3 mL in cell (2, 1, 2), booked by ParFlow's evaptranssum on the nominal DZ
    esum = np.zeros((NZ, NY, NX))
    esum[2, 1, 2] = 3e-6 * DZN / THICK[2]
    st1["satur"][2, 1, 2] += 3e-6 / (0.4 * V[2])
    # the specific storage of the source cell's pressure change is booked as storage
    cc = _step(g, st0, st1, vel=vel, esum=esum, bc=-0.5, dt=dt)
    assert cc["rain"] == pytest.approx(np.full((NY, NX), 0.5 * DX * DY * dt), rel=1e-14)
    assert cc["dPond"] == pytest.approx(np.full((NY, NX), 0.5 * dt * DX * DY), rel=1e-12)
    assert cc["src"][2, 1, 2] == pytest.approx(3e-6, rel=1e-12) and np.count_nonzero(cc["src"]) == 1
    assert cc["dS"][1, 0, 0] == pytest.approx(-2e-6, rel=1e-9) and cc["dS"][1, 0, 1] == pytest.approx(2e-6, rel=1e-9)
    ss_top = 1e-4 * DX * DY * THICK[TOP] * (0.5 * dt * 0.5 - 0.0)
    assert cc["dSs"][TOP, 0, 0] == pytest.approx(ss_top, rel=1e-12)
    c = cc["c"] - cc["dSs"]                                                    # the Ss terms are the only imbalance left
    assert np.abs(c).max() <= 1e-15
    # a 1 mL imbalance (the source booked 1 mL short) appears in its cell, with the closure's sign dS - (in - out)
    esum[2, 1, 2] -= 1e-6 * DZN / THICK[2]
    c2 = _step(g, st0, st1, vel=vel, esum=esum, bc=-0.5, dt=dt)["c"] - cc["dSs"]
    assert c2[2, 1, 2] == pytest.approx(1e-6, rel=1e-9) and np.abs(np.delete(c2.ravel(), np.ravel_multi_index((2, 1, 2), c2.shape))).max() <= 1e-15


def test_U2_surface_edges_by_sign_and_the_domain_edge_outflow():
    g = _g()
    dt = 0.01
    st0, st1 = _state(0.0, 1.0), _state(0.0, 1.0)                     # saturated, no specific storage: only the ponds change
    qx, qy, osum = np.zeros((NY, NX)), np.zeros((NY, NX)), np.zeros((NY, NX))
    qx[2, 0] = 0.3                         # the east edge of (2, 0): 0.3 m^2/d into (2, 1)
    qy[0, 1] = -0.2                        # the north edge of (0, 1): 0.2 m^2/d from row 1 into row 0
    osum[0, 1] = 4e-7                      # (0, 1) loses 0.4 mL over the y = 0 edge
    v_x, v_y, h = 0.3 * DY * dt, 0.2 * DX * dt, 1.0 / (DX * DY)
    st0["press"][TOP, 2, 0], st1["press"][TOP, 2, 0] = v_x * h, 0.0      # (2, 0) hands its pond on
    st1["press"][TOP, 2, 1] = v_x * h
    st0["press"][TOP, 1, 1], st1["press"][TOP, 1, 1] = v_y * h, 0.0
    st1["press"][TOP, 0, 1] = (v_y - 4e-7) * h
    cc = _step(g, st0, st1, qx=qx, qy=qy, osum=osum, dt=dt)
    assert cc["edges_in"][2, 1] == pytest.approx(v_x, rel=1e-14) and cc["edges_in"][2, 0] == pytest.approx(-v_x, rel=1e-14)
    assert cc["edges_in"][0, 1] == pytest.approx(v_y, rel=1e-14) and cc["edges_in"][1, 1] == pytest.approx(-v_y, rel=1e-14)
    assert cc["bnd_out"][0, 1] == 4e-7
    assert np.abs(cc["c"]).max() <= 1e-15


def test_U2_the_region_classes():
    q = _q()
    g, rm = _g(), _rowmap()
    reg = q.region_of(rm, top=TOP)
    dt = 0.01
    st = _state()
    vx, vy, vz = _zero_vel()
    ax = lambda k: DY * THICK[k] * dt
    ay = lambda k: DX * THICK[k] * dt
    vx[TOP, 0, COL] = 1.0                  # into the row-0 top cell over 0 | 1: (ii) in
    vx[TOP, 1, COL + 1] = 2.0              # out of the row-1 top cell over 1 | 2: (ii) out
    vx[3, 2, COL] = -3.0                   # out of the row-2 sealed cell (layer 3) over 0 | 1: (iii) out
    vz[2, 0, COL] = 4.0                    # up into the row-0 sealed column's bottom: (iii) in
    vy[TOP, 1, COL] = 5.0                  # row 0 -> row 1 at the top layer: (v), internal
    vy[2, NR, COL] = 6.0                   # row 2 -> row 3 (outside the region), layer 2: (iv) out
    vy[3, 0, COL] = 0.0                    # the y = 0 boundary
    vz[TOP + 1, 1, COL] = -7.0             # 7 m/d down through the row-1 top face: the infiltration (reported)
    vz[3, 0, COL] = 9.0                    # between the sealed cell and the top cell of row 0: internal
    qx, qy, osum = np.zeros((NY, NX)), np.zeros((NY, NX)), np.zeros((NY, NX))
    qx[0, COL - 1] = 0.5                   # surface: into row 0's top cell over its west edge
    qy[NR - 1, COL] = 0.25                 # surface: row 2 -> row 3 (the downstream edge): into (i), as out
    osum[0, COL] = 1e-7
    cc = _step(g, st, st, vel=(vx, vy, vz), qx=qx, qy=qy, osum=osum, bc=-0.5, dt=dt)
    rs = q.region_step(reg, g, cc, (vx, vy, vz), qx, qy, osum, -0.5, dt)
    z = np.zeros(NR)
    assert list(rs["ii_in"]) == pytest.approx([1.0 * ax(TOP), 0, 0]) and list(rs["ii_out"]) == pytest.approx([0, 2.0 * ax(TOP), 0])
    assert list(rs["iii_out"]) == pytest.approx([0, 0, 3.0 * ax(3)]) and list(rs["iii_in"]) == pytest.approx([4.0 * DX * DY * dt, 0, 0])
    assert list(rs["v_out"]) == pytest.approx([5.0 * ay(TOP), 0, 0]) and list(rs["v_in"]) == pytest.approx([0, 5.0 * ay(TOP), 0])
    assert list(rs["v_face"]) == pytest.approx([5.0 * ay(TOP), 0])
    assert list(rs["iv_out"]) == pytest.approx([0, 0, 6.0 * ay(2)]) and list(rs["iv_in"]) == pytest.approx(z)
    assert list(rs["infil"]) == pytest.approx([0, 7.0 * DX * DY * dt, 0])
    assert list(rs["rain"]) == pytest.approx([0.5 * DX * DY * dt] * NR)
    assert list(rs["sx_in"]) == pytest.approx([0.5 * DY * dt, 0, 0]) and list(rs["sy_out"]) == pytest.approx([0, 0, 0.25 * DX * dt])
    assert list(rs["s_down_out"]) == pytest.approx([0, 0, 0.25 * DX * dt]) and list(rs["sbnd_out"]) == pytest.approx([1e-7, 0, 0])
    i_net = q.class_i_net(rs)
    assert list(i_net) == pytest.approx([0.5 * DX * DY * dt + 0.5 * DY * dt - 1e-7, 0.5 * DX * DY * dt, 0.5 * DX * DY * dt - 0.25 * DX * dt])
    # each row's storage change = its classes + its sources + its closure (the identity the T_rep decomposition rests on)
    lhs = rs["dS_R"] + rs["dSs_R"] + rs["dPond_R"]
    rhs = i_net + rs["ii_in"] - rs["ii_out"] + rs["iii_in"] - rs["iii_out"] + rs["iv_in"] - rs["iv_out"] + rs["v_in"] - rs["v_out"] + \
        rs["y0_in"] - rs["y0_out"] + rs["src_R"] + rs["c_R"]
    assert np.abs(lhs - rhs).max() <= 1e-15


def test_U2_the_region_must_be_the_registered_shape():
    q = _q()
    sealed = np.zeros((NZ, NY, NX), bool)
    sealed[2:4, :NR, COL] = True
    sealed[1, 0, COL + 1] = True                                                # a sealed cell outside the trench column
    with pytest.raises(ValueError):
        q.rowmap_of(sealed, top=TOP, col=COL, nrow=NR, shape=(NZ, NY, NX))


# ---- U3: the domain closure against the ledger --------------------------------------------------------------------------------
def test_U3_the_domain_sum_of_the_cell_closures_is_minus_resid_ss_plus_the_subsurface_boundary_outflow():
    q = _q()
    _ladder()
    from pids_network.sidecar import parflow_host as ph
    g = _g(por=0.4, ss=1e-5)
    rng = np.random.default_rng(3)
    dt = 0.004
    st0 = dict(press=rng.uniform(-2, 0.01, (NZ, NY, NX)), satur=rng.uniform(0.3, 1.0, (NZ, NY, NX)))
    st1 = dict(press=st0["press"] + rng.uniform(-0.01, 0.01, (NZ, NY, NX)), satur=np.clip(st0["satur"] + rng.uniform(-0.01, 0.01, (NZ, NY, NX)), 0, 1))
    vel = tuple(rng.normal(0, 0.1, s) for s in ((NZ, NY, NX + 1), (NZ, NY + 1, NX), (NZ + 1, NY, NX)))
    qx, qy = rng.normal(0, 0.1, (NY, NX)), rng.normal(0, 0.1, (NY, NX))
    osum = np.abs(rng.normal(0, 1e-6, (NY, NX)))
    esum = rng.normal(0, 1e-6, (NZ, NY, NX))
    cc = _step(g, st0, st1, vel=vel, qx=qx, qy=qy, osum=osum, esum=esum, bc=-0.5, dt=dt)
    V = (DX * DY * THICK)[:, None, None]
    dS = float((0.4 * (st1["satur"] - st0["satur"]) * V).sum())
    dSs = float((1e-5 * V * (st1["press"] * st1["satur"] - st0["press"] * st0["satur"])).sum())
    dPond = float((np.maximum(st1["press"][-1], 0) - np.maximum(st0["press"][-1], 0)).sum() * DX * DY)
    rain = 0.5 * DX * DY * NX * NY * dt
    src = float((esum * (THICK / DZN)[:, None, None]).sum())
    row = ph.ledger_row(rain, src, dS, dPond, float(osum.sum()))
    resid_ss = row["resid"] - dSs
    assert float(cc["c"].sum()) == pytest.approx(-resid_ss + cc["sub_bnd_out"], abs=1e-15)
    vx, vy, vz = vel
    out = ((vx[:, :, -1] - vx[:, :, 0]) * (DY * THICK)[:, None] * dt).sum() + ((vy[:, -1, :] - vy[:, 0, :]) * (DX * THICK)[:, None] * dt).sum() \
        - (vz[0] * DX * DY * dt).sum()
    assert cc["sub_bnd_out"] == pytest.approx(float(out), rel=1e-12)


# ---- U4: the metered T_rep identity ---------------------------------------------------------------------------------------------
def test_U4_the_metered_intake_identity_on_a_synthetic_chunk_series():
    """Per chunk and row: host flows into the region by class, the capture sink in it, the network's inflow (the previous
    chunk's capture), exchange and links, the network books' residual, the region's closure. T_rep = dP + A + link (W4b-2a's
    definition) must equal (i) + (ii) + (iii) + (iv) + (v) host + c_R + the books' residual + (capture + the sink applied)."""
    q = _q()
    rng = np.random.default_rng(5)
    n, R = 6, 4
    cls = {c: rng.normal(0, 1e-3, (n, R)) for c in ("i", "ii", "iii", "iv", "v")}
    cls["iv"][:, :-1] = 0.0
    cls["v"] -= cls["v"].mean(axis=1, keepdims=True)                            # internal: cancels over the rows
    cap = np.abs(rng.normal(0, 1e-3, (n, R)))
    eps = rng.normal(0, 1e-9, (n, R))                                           # the sink ParFlow applied differs from the capture
    src_R = -cap + eps
    c_R = rng.normal(0, 1e-5, (n, R))
    a, link, nb = rng.normal(0, 1e-3, (n, R)), rng.normal(0, 1e-3, (n, R)), rng.normal(0, 1e-12, (n, R))
    pend_prev = np.vstack([np.zeros(R), cap[:-1]])
    I = pend_prev
    dV = I - a - link + nb
    dRst = cls["i"] + cls["ii"] + cls["iii"] + cls["iv"] + cls["v"] + src_R + c_R
    dP = dV + dRst + (cap - pend_prev)
    T_rep = dP + a + link
    got = q.t_rep_metered(cls, c_R=c_R, nb=nb, cap_src=cap + src_R)
    assert np.abs(got["rows"] - T_rep).max() <= 1e-15
    assert abs(got["total"].sum() - T_rep.sum()) <= 1e-15 and "v" not in got["total_terms"]


# ---- U5: the resolved partition meter ---------------------------------------------------------------------------------------------
def test_U5_the_resolved_classes_sum_to_w4b2r_s_a_and_y():
    q, r = _q(), _r()
    nz, ny, nx = 48, 20, 48
    g = dict(dx=0.0625, dy=0.2, dz=0.0625, dzs=np.ones(nz), por=np.full((nz, ny, nx), 0.43), ss=np.zeros((nz, ny, nx)),
             vol=np.full((nz, ny, nx), 0.0625 * 0.2 * 0.0625))
    rng = np.random.default_rng(7)
    f = dict(press=rng.uniform(-1, 0.2, (nz, ny, nx)), satur=rng.uniform(0.3, 1, (nz, ny, nx)), velx=rng.normal(0, 1, (nz, ny, nx + 1)),
             vely=rng.normal(0, 1, (nz, ny + 1, nx)), velz=rng.normal(0, 1, (nz + 1, ny, nx)))
    m = r.frame_meter(f["press"], f["satur"], f["velx"], f["vely"], f["velz"], g)
    cl = q.res_class_frame(f, m, g)
    NR = r.NROW
    assert np.array_equal(cl["s"], m["top_in"][:NR])
    a = m["q_net"].sum(axis=1)[:NR]
    sc = np.abs(m["q_pos"]).max()
    assert np.abs(cl["ii_pos"] + cl["ii_neg"] + cl["iii_pos"] + cl["iii_neg"] - a).max() <= 1e-12 * sc
    assert np.array_equal(cl["ii_pos"], m["q_pos"][:NR, 0]) and np.array_equal(cl["iii_neg"], m["q_neg"][:NR, 1:].sum(axis=1))
    y = m["y"][:NR]
    assert np.abs(cl["v_pos"] + cl["v_neg"] - y[:NR - 1]).max() <= 1e-12 * np.abs(y).max()
    assert abs(cl["iv_pos"] + cl["iv_neg"] - y[NR - 1]) <= 1e-12 * np.abs(y).max()
    assert cl["iv_pos"] >= 0 and cl["iv_neg"] <= 0 and (cl["v_pos"] >= 0).all() and (cl["v_neg"] <= 0).all()
    assert cl["y0"] == m["y0_fill"]


def test_U5_the_resolved_partition_closes_each_row_with_the_fill_closure():
    q, a = _q(), _a()
    rng = np.random.default_rng(11)
    nf, NR = 9, 19
    t = np.linspace(0.0, 0.08, nf)
    cl = dict(s=rng.normal(0, 1, (nf, NR)), ii_pos=np.abs(rng.normal(0, 1, (nf, NR))), ii_neg=-np.abs(rng.normal(0, 1, (nf, NR))),
              iii_pos=np.abs(rng.normal(0, 1, (nf, NR))), iii_neg=-np.abs(rng.normal(0, 1, (nf, NR))), iv_pos=np.abs(rng.normal(0, 1, nf)),
              iv_neg=-np.abs(rng.normal(0, 1, nf)), v_pos=np.abs(rng.normal(0, 1, (nf, NR - 1))), v_neg=-np.abs(rng.normal(0, 1, (nf, NR - 1))),
              y0=np.zeros(nf))
    W = rng.normal(0, 1e-3, (nf, NR))
    pond = rng.normal(0, 1e-3, (nf, NR))
    P = q.res_partition(t, cl, W, pond, rule="right")
    y = np.concatenate([cl["v_pos"] + cl["v_neg"], (cl["iv_pos"] + cl["iv_neg"])[:, None]], axis=1)
    from w4b2r import cumulate
    cum = lambda x: cumulate(t, x, "right")
    a_ = cum(cl["ii_pos"] + cl["ii_neg"] + cl["iii_pos"] + cl["iii_neg"])
    closure = a.row_closure(W - W[0], cum(cl["s"]), a_, cum(y), cum(cl["y0"]))
    dW = (W - W[0]) + (pond - pond[0])
    net = P["i"] + P["ii_in"] - P["ii_out"] + P["iii_in"] - P["iii_out"] + P["v_in"] - P["v_out"]
    net[:, -1] += P["iv_in"] - P["iv_out"]
    assert np.abs(dW - net - closure).max() <= 1e-12


# ---- U6: the contact's allocation -------------------------------------------------------------------------------------------------
def test_U6_the_contact_is_split_by_its_layer47_share_per_chunk_and_by_direction():
    q, a = _q(), _a()
    w_in = np.array([[1.0, 0.0], [0.0, 2.0], [3.0, 0.5]]) * 1e-3
    w_out = np.array([[0.0, 1.0], [2.0, 0.0], [0.0, 0.25]]) * 1e-3
    G = np.array([[0.0, 0.0], [0.5, 0.0], [0.0, 0.0]]) * 1e-3
    wf = np.array([[1.0, 0.2], [0.5, 1.0], [1.0, 0.9]])
    al = q.contact_alloc(w_in, w_out, G, wf)
    sh = np.vectorize(a.wet_share_L47)(wf)
    assert np.allclose(al["share"], sh, rtol=0, atol=0)
    assert np.allclose(al["ii_out"], sh * w_in, rtol=0, atol=1e-18) and np.allclose(al["iii_out"], (1 - sh) * w_in, rtol=0, atol=1e-18)
    assert np.allclose(al["ii_in"], sh * (w_out + G), rtol=0, atol=1e-18) and np.allclose(al["iii_in"], (1 - sh) * (w_out + G), rtol=0, atol=1e-18)
    assert np.abs((al["ii_out"] + al["iii_out"] - al["ii_in"] - al["iii_in"]) - (w_in - w_out - G)).max() <= 1e-18   # = A per chunk
    assert sh[0, 1] == 0.0 and sh[0, 0] > 0.0                                   # below the band top no layer-47 share
    assert al["label"].startswith("allocated by area")


# ---- U7: the prescribed schedule ----------------------------------------------------------------------------------------------------
@pytest.mark.skipif(not os.path.isdir(K_FO), reason="K_fo archive absent")
def test_U7_the_schedule_is_k_fo_s_eighty_chunk_lengths_on_the_host_clock():
    q = _q()
    _ladder()
    from pids_network.sidecar import parflow_host as ph
    t = np.asarray(np.load(os.path.join(K_FO, "coupled.npz"), allow_pickle=True)["times"], float)
    sch = q.k_schedule(t, q.T_B)
    assert len(sch) == 80 and Counter(sch) == Counter(q.F1_COUNTS)
    assert all(ph.rnd(x) == x for x in sch)
    assert abs(sum(sch) - q.T_B) <= 1e-9 and np.abs(np.cumsum(sch) - t[1:81]).max() <= 1e-9


def test_U7_the_feedback_is_k_s_with_on_limit_flag_and_the_coupler_refuses_halve_on_a_schedule():
    q = _q()
    import w4b2c as c
    fb = q.c_feedback()
    K = c.feedback_of("K")
    assert {k: v for k, v in fb.items() if k != "on_limit"} == {k: v for k, v in K.items() if k != "on_limit"}
    assert fb["on_limit"] == "flag" and K["on_limit"] == "halve"
    from test_w4b1dd_diag import _run, _calibrate_g, ROWS_SEG
    g, net0, cfg0 = _calibrate_g()
    r_c = np.zeros(cfg0.ny)
    for k, rows in enumerate(ROWS_SEG["pad"]):
        for j in rows:
            r_c[j] = 2.0 / max(float(g[k]), 1e-9)
    sch = [1 / 48, 1 / 96, 1 / 96, 2 / 48]
    _c, _n, _h, res = _run(r_c, dict(fb), t_end=4 / 48, schedule=sch)
    assert np.allclose(np.diff(res.times), sch, rtol=0, atol=1e-15)
    with pytest.raises(ValueError):
        _run(r_c, dict(K), t_end=4 / 48, schedule=sch)


# ---- U8: the tolerances and the qualification categories --------------------------------------------------------------------------
def test_U8_the_comparison_tolerances():
    q = _q()
    assert q.tau("total", 0.05) == pytest.approx(0.005) and q.tau("total", -0.01) == 2 * LITRE
    assert q.tau("row", 5e-3) == pytest.approx(5e-4) and q.tau("row", 2e-4) == 0.1 * LITRE
    assert q.tau("depth", 80.0) == pytest.approx(8.0) and q.tau("depth", 20.0) == 5.0
    assert q.tau("onset", 0.1) == pytest.approx(0.013472) and q.tau("depletion", q.T_A + 0.05) == pytest.approx(0.025833)
    with pytest.raises(KeyError):
        q.tau("A", 1.0)


def test_U8_the_categories_and_the_represented_outcomes():
    q = _q()
    tau = 3e-3
    assert q.category(dict(step=tau / 3, closure=tau / 3), tau) == "qualified"             # <= tau / 3 on both
    assert q.category(dict(step=1.0001e-3, closure=0.0), tau) == "not qualified on step"
    assert q.category(dict(step=2e-3, closure=2e-3), tau) == "not qualified on step | closure"
    assert q.category(dict(step=None, closure=0.0), tau) == "not read"
    assert q.category(dict(step=0.0, closure=0.0), None) == "not comparable"
    assert q.category(dict(step=1e-4), 1e-2, event=True) == "qualified"                    # events: in time, no closure term
    assert q.rep_outcome(d_tol=5e-4, d_sched=5e-4, c_x1=5e-4, c_x001=0.0, tau=tau) == "qualified at x 1"
    assert q.rep_outcome(d_tol=2e-3, d_sched=5e-4, c_x1=5e-4, c_x001=5e-4, tau=tau) == "qualified at x 0.01 only"
    assert q.rep_outcome(d_tol=5e-4, d_sched=5e-4, c_x1=2e-3, c_x001=5e-4, tau=tau) == "not qualified"   # as registered: x 0.01
    #     only needs |C2 - C1| > tau / 3; K_fo's closure alone above tau / 3 is "otherwise"
    assert q.rep_outcome(d_tol=2e-3, d_sched=2e-3, c_x1=5e-4, c_x001=5e-4, tau=tau) == "not qualified"
    assert q.rep_outcome(d_tol=2e-3, d_sched=5e-4, c_x1=5e-4, c_x001=2e-3, tau=tau) == "not qualified"
    assert q.rep_outcome(d_tol=None, d_sched=5e-4, c_x1=5e-4, c_x001=None, tau=tau) == "not read"
    assert q.event_error(0.1, 0.1004) == pytest.approx(4e-4) and q.event_error(None, None) == 0.0
    assert q.event_error(0.1, None) == float("inf")


# ---- U9: the identity gates' arithmetic -------------------------------------------------------------------------------------------
def test_U9_h_i1():
    q = _q()
    p = np.random.default_rng(1).normal(0, 1, (4, 3, 2))
    o, e = np.abs(p[0]), p * 1e-6
    steps = ([1e-4, 2e-4], [1e-4, 1e-4])
    ok = q.h_i1(p, p.copy(), [o * 0.5, o * 0.5], o, [e * 0.25, e * 0.75], e, steps, steps)
    assert ok["pass_"] and ok["max_dp"] == 0.0 and ok["exact"]
    p2 = p.copy()
    p2[0, 0, 0] += 1e-13
    assert q.h_i1(p2, p, [o], o, [e], e, steps, steps)["pass_"] and not q.h_i1(p2, p, [o], o, [e], e, steps, steps)["exact"]
    p2[0, 0, 0] += 1e-11
    assert not q.h_i1(p2, p, [o], o, [e], e, steps, steps)["pass_"]
    assert not q.h_i1(p, p, [o * 1.001], o, [e], e, steps, steps)["pass_"]
    assert not q.h_i1(p, p, [o], o, [e], e, steps, ([1e-4, 2e-4], [1e-4, 1.1e-4]))["pass_"]
    assert q.h_i1(p, p, [np.zeros_like(o)], np.zeros_like(o), None, None, steps, steps)["pass_"]      # no source, no evaptranssum


def test_U9_h_i2():
    q = _q()
    row = dict(dS=0.02, dS_ss=2e-5, dPond=6e-4, source_booked=-6e-4, net_top_in=0.0202, deviation_in=-6e-4, resid_ss=-1.6e-4, dt=0.003472,
               base_rain=0.5)
    m = dict(dS=0.02, dSs=2e-5, dPond=6e-4, src=-6e-4, rain=0.0208, c_sum=1.6e-4, sub_bnd_out=0.0)
    assert q.h_i2(m, row)["pass_"]
    assert not q.h_i2(dict(m, dS=0.02 + 2e-9), row)["pass_"]
    assert q.h_i2(dict(m, c_sum=1.6e-4 + 5e-10), row)["pass_"]
    assert not q.h_i2(dict(m, c_sum=1.6e-4 + 2e-9), row)["pass_"]
    assert q.h_i2(dict(m, c_sum=1.6e-4 + 3e-4, sub_bnd_out=3e-4), row)["pass_"]            # an unbooked boundary outflow, metered


def test_U9_c_i1_and_the_metered_gates_share_the_arithmetic():
    q = _q()
    a = dict(V=np.ones((5, 3)), E=np.zeros((4, 3)), press=[np.zeros((2, 2))] * 4)
    b = dict(V=np.ones((5, 3)), E=np.zeros((4, 3)), press=[np.zeros((2, 2))] * 4)
    assert q.c_i1(a, b)["pass_"] and q.c_i1(a, b)["exact"]
    b["V"][3, 1] += 2e-12
    assert not q.c_i1(a, b)["pass_"]
    assert q.M_GATES == ("H-I1", "H-I2")


# ---- U10: the stages' refusals and the stop rules ---------------------------------------------------------------------------------
def test_U10_every_stage_refuses_to_overwrite_and_the_native_stages_need_b(tmp_path):
    q = _q()
    out = str(tmp_path)
    for st, nm in q.STAGE_JSON.items():
        p = os.path.join(out, nm + ".json")
        open(p, "w").write("{}")
        with pytest.raises(SystemExit):
            q.STAGES[st](out, log=lambda *x: None)
        os.remove(p)
    json.dump(dict(all_pass=False), open(os.path.join(out, q.STAGE_JSON["B"] + ".json"), "w"))
    for st in ("R", "H", "C1", "C2", "M"):
        with pytest.raises(SystemExit):
            q.STAGES[st](out, log=lambda *x: None)


def test_U10_the_stop_rules():
    q = _q()
    assert q.c2_may_run(dict(reached_t_b=True)) and not q.c2_may_run(dict(reached_t_b=False)) and not q.c2_may_run(None)
    assert q.metered_readable(dict(H1=dict(I1=dict(pass_=True), I2=dict(pass_=True))))
    assert not q.metered_readable(dict(H1=dict(I1=dict(pass_=False), I2=dict(pass_=True))))
    assert not q.metered_readable(dict(H1=dict(I1=dict(pass_=True), I2=dict(pass_=False))))
    assert q.resolved_read(dict(R_I1=dict(pass_=True))) and not q.resolved_read(dict(R_I1=dict(pass_=False)))
    e0, e1 = q.ENDPOINTS[:2]
    assert q.reached_endpoints(np.array([0.0, e0, 0.12, e1]), q.ENDPOINTS) == [e0, e1]


# ---- U11: the readers given a run directory ---------------------------------------------------------------------------------------
@pytest.mark.skipif(not (os.path.isdir(K_FO) and os.path.exists(os.path.join(W4B2A, "W4b2a_A.json"))), reason="archives absent")
def test_U11_the_represented_reader_given_k_fo_reproduces_w4b2a():
    a, r = _a(), _r()
    A = json.load(open(os.path.join(W4B2A, "W4b2a_A.json")))
    rb = dict(represented=r.rep_budget(K_FO))
    rep = r._js(a.rep_baseline(r.rep_coefficient(), rb, log=lambda *x: None, kdir=K_FO))
    d = a.deep_diff(dict(at=rep["at"], bracket=rep["bracket"], quanta=rep["quanta"]),
                    dict(at=A["represented"]["at"], bracket=A["represented"]["bracket"], quanta=A["represented"]["quanta"]))
    assert not d["mismatch"] and d["max_abs"] == 0.0


@pytest.mark.skipif(not os.path.isdir(K_FO), reason="K_fo archive absent")
def test_U11_the_final_boundary_pending_and_the_events_to_t_b():
    r, a = _r(), _a()
    import w4b2c as c
    import w4b2n as n2
    ret = c._retained_by_chunk(n2._records(K_FO)["records"])
    for i in range(1, 106):
        got = r._ck_end(K_FO, i, ret)
        ref = r._ck(K_FO, i + 1)
        assert got["removed_prev"] == {int(k): float(v) for k, v in ref["removed_prev"].items()}
    X = r.rep_load(K_FO)
    C = r.rep_coefficient()
    iB = r._ix(X["t"], r.T_B)
    full, cut = a.rep_side(X["t"], X["V"], C), a.rep_side(X["t"][:iB + 1], X["V"][:iB + 1], C)
    assert full["bracket"] == cut["bracket"]


@pytest.mark.skipif(not os.path.exists(os.path.join(W4B2R, "W4b2r_review.json")), reason="W4b-2r archive absent")
def test_U11_the_resolved_budget_reader_given_r3_reproduces_w4b2a_s_r3_budget():
    r = _r()
    Rj = json.load(open(os.path.join(W4B2R, "W4b2r_R.json")))
    E = json.load(open(os.path.join(W4B2R, "W4b2r_E.json")))
    RV = json.load(open(os.path.join(W4B2R, "W4b2r_review.json")))
    g = Rj["runs"]["R3"]
    gone = os.path.join(W4B2R, "DELETED_pfb_manifest__2026-12-13.json")
    if os.path.exists(gone) and not any(f.endswith(".pfb") and ".overlandsum." in f for f in os.listdir(g["run_dir"])):
        pytest.skip("R3's overlandsum files were deleted by the 2026-12-13 cleanup (DELETED_pfb_manifest__2026-12-13.json; W4b-3f §13-1)")
    got = r._js(r.res_budget(g["run_dir"], g["tag"], E["resolved"]["R3"]))
    assert got == RV["budget"]["resolved"]["R3"]


# ---- Review (Codex, 2026-10-15; record §10): the supplement's readers -- written before the code -----------------------------
W4B2Q = os.path.expanduser("~/parflow-runs/w4b2q")


def test_review_event_states_from_the_bracket_labels():
    q = _q()
    assert q.event_state("depletion", 0.31, "depleted") == "observed"
    assert q.event_state("depletion", None, "ponded at t_b") == "right-censored"
    assert q.event_state("depletion", None, "dry at t_a") == "dry at rain-off"
    assert q.event_state("depletion", None, None, read=False) == "not read"
    assert q.event_state("onset", 0.12, None) == "observed" and q.event_state("onset", None, None) == "right-censored"
    with pytest.raises(ValueError):
        q.event_state("depletion", None, "depleted")                  # a depletion label without its time
    with pytest.raises(ValueError):
        q.event_state("depletion", 0.36, "ponded at t_b")             # a time on a censored row
    with pytest.raises(KeyError):
        q.event_state("depletion", None, "missing")


def test_review_censored_and_observed_combinations():
    q = _q()
    t_b = 0.374982
    both = q.censored_reading("observed", 0.33, "observed", 0.31, 0.03, t_b)
    assert both["kind"] == "both observed" and both["diff"] == pytest.approx(0.02) and both["reading"] == "within tau" and both["bound"] is None
    assert q.censored_reading("observed", 0.27, "observed", 0.31, 0.03, t_b)["reading"] == "outside tau"
    # the represented side above the threshold at t_b, R4 depleted: the delay exceeds t_b - t_R4 (E2 row 18; E1 row 12)
    e2 = q.censored_reading("right-censored", None, "observed", 0.3321007416666667, 0.0290447, t_b)
    assert e2["kind"] == "rep right-censored" and e2["diff"] is None and e2["bound"] == pytest.approx(0.0428813, abs=1e-7)
    assert e2["reading"] == "outside tau (lower bound)"
    e1 = q.censored_reading("right-censored", None, "observed", 0.3461630166666667, 0.0304509, t_b)
    assert e1["bound"] == pytest.approx(0.028819, abs=1e-6) and e1["reading"] == "unresolved at this horizon"
    assert q.censored_reading("right-censored", None, "observed", 0.25, 0.125, 0.375)["reading"] == "outside tau (lower bound)"   # bound = tau:
    #     the censored event is after t_end, so the difference exceeds the bound strictly
    rc = q.censored_reading("observed", 0.30, "right-censored", None, 0.03, t_b)
    assert rc["kind"] == "res right-censored" and rc["bound"] == pytest.approx(t_b - 0.30) and rc["reading"] == "outside tau (lower bound)"
    j = q.censored_reading("right-censored", None, "right-censored", None, None, t_b)
    assert j["kind"] == "jointly censored" and j["diff"] is None and j["reading"] == "jointly censored"    # not an agreement
    assert q.censored_reading("dry at rain-off", None, "observed", 0.3, 0.03, t_b)["reading"] == "no event on rep"
    assert q.censored_reading("observed", 0.3, "dry at rain-off", None, 0.03, t_b)["reading"] == "no event on res"
    assert q.censored_reading("dry at rain-off", None, "dry at rain-off", None, None, t_b)["reading"] == "no event on either"
    assert q.censored_reading("not read", None, "observed", 0.3, 0.03, t_b)["reading"] == "not read"


def test_review_a_tighter_candidate_is_not_qualified():
    q = _q()
    reg = q.rep_outcome(100.0, 0.0, 0.0, 0.0, 0.003)                 # the review's counterexample: as registered
    assert reg == "qualified at x 0.01 only"
    st = q.rep_status(reg)
    assert st == q.REP_CANDIDATE and not st.startswith("qualified")
    assert q.rep_status("qualified at x 1") == "qualified at x 1" and q.rep_status("not qualified") == "not qualified"
    assert q.rep_status("not read") == "not read"
    # event_error(None, None) = 0 made a depletion censored on K_fo, C1 and C2 'qualified at x 1'
    cens = ("right-censored",) * 3
    assert q.rep_outcome(q.event_error(None, None), q.event_error(None, None), 0.0, 0.0, 0.03) == "qualified at x 1"
    assert q.rep_status("qualified at x 1", cens) == "right-censored on every represented run"
    assert q.rep_status("no resolved event", cens) == "right-censored on every represented run"
    assert q.rep_status("qualified at x 1", ("dry at rain-off",) * 3) == "no event on any represented run"
    assert q.rep_status("qualified at x 1", ("observed",) * 3) == "qualified at x 1"


def _rec(it, u, wet, V, E, dry, lim="far:0:0", res=2.0, k=5, attempt=0, retained=False, Ep=None):
    return dict(k=k, attempt=attempt, it=it, V_mid_in=[V, 1.0], wet_frac=[wet, 0.5], u_sum=[u, 0.1], s_sum=[0.25, 0.1], contact=["head", "head"],
                contact_dry=[dry, "seepage"], E=[E, 0.0], E_proposal=[E if Ep is None else Ep, 0.0], correction_applied=Ep is not None,
                limiting=lim, limiting_raw_m=1e-4 * res, resid_max=res, retained=retained)


def test_review_the_wet_branch_and_its_transitions():
    q, a, r = _q(), _a(), _r()
    assert q.wet_branch(0.0, 0.25) == "U = 0" and q.wet_branch(1e-6, 0.25) == "physical" and q.wet_branch(0.2, 0.0) == "S = 0"
    # the physical fraction just below the band top and the override above it (W4b-1c deviation 6); the allocated layer-47 share
    assert (2 * 4 * a._DZ + r.SEG_W) / (2 * r.SEG_D + r.SEG_W) == pytest.approx(6 / 7)
    assert a.wet_share_L47(6 / 7) == 0.0 and a.wet_share_L47(1.0) == pytest.approx(1 / 7)
    recs = [_rec(0, 1e-3, 0.80, 2.86e-3, 0.050, "seepage", lim="far:1:3", res=200.0),
            _rec(1, 6e-6, 0.857128, 2.8663055e-3, 0.055223, "seepage"),
            _rec(2, 0.0, 1.0, 2.8666757e-3, 0.064441, "noflow"),
            _rec(3, 0.0, 1.0, 2.8665978e-3, 0.064438, "noflow", retained=True, res=1.3),
            _rec(0, 0.0, 1.0, 9.9e-3, 0.0, "noflow", k=6)]                       # another chunk: not in the series
    s = q.attempt_series(recs, 5, 0, 0)
    assert [x["it"] for x in s] == [0, 1, 2, 3] and [x["branch"] for x in s] == ["physical", "physical", "U = 0", "U = 0"]
    assert s[2]["correction_seg"] is False
    tr = q.branch_transitions(s)
    assert len(tr) == 1
    t = tr[0]
    assert (t["from_it"], t["to_it"], t["branch_from"], t["branch_to"], t["dry_from"], t["dry_to"]) == (1, 2, "physical", "U = 0", "seepage", "noflow")
    assert t["dV_m3"] == pytest.approx(3.702e-7) and t["dE_m3_d"] == pytest.approx(0.009218)
    assert (t["wet_from"], t["wet_to"]) == (0.857128, 1.0)
    recs[2]["E"][0] = 0.06                                                 # the availability correction acting on segment 0
    recs[2]["E_proposal"][0] = 0.064441
    assert q.attempt_series(recs, 5, 0, 0)[2]["correction_seg"] is True


def test_review_stalled_attempts():
    q = _q()
    flip = [_rec(i, (0.0 if i % 2 else 5e-6), (1.0 if i % 2 else 0.857129), 2.8664e-3 + (1e-7 if i % 2 else 0.0), (0.0645 if i % 2 else 0.0552),
                 ("noflow" if i % 2 else "seepage"), lim=("far:1:3" if i < 2 else "far:0:0"), res=(300.0 if i < 2 else 2.0), retained=(i == 7))
            for i in range(8)]
    conv = [_rec(i, 1e-3, 0.8, 2.0e-3, 0.05, "seepage", k=6, res=(0.5 if i == 3 else 5.0), retained=(i == 3)) for i in range(4)]
    out = q.stalled_attempts(flip + conv, max_iter=8)
    assert [(x["k"], x["attempt"]) for x in out] == [(5, 0)]
    x = out[0]
    assert x["limiting"] == "far:0:0" and x["seg"] == 0 and x["layer_index"] == 0 and x["retained"] is True
    assert x["switches_after_it2"] == 5 and x["final_resid_scaled"] == pytest.approx(2.0)


def test_review_the_path_differences_close_on_t_c_and_x_c():
    q = _q()
    tot = lambda i, ii, iii, iv: dict(i=dict(net=i), ii=dict(gross_in=ii[0], gross_out=ii[1]), iii=dict(gross_in=iii[0], gross_out=iii[1]),
                                      iv=dict(gross_in=iv[0], gross_out=iv[1]))
    rep = dict(total=tot(0.334, (6e-5, 6e-3), (2e-5, 0.137), (3e-7, 0.097)), T_c=0.334 + 6e-5 + 2e-5 + 3e-7, X_c=6e-3 + 0.137 + 0.097)
    res = dict(total=tot(0.240, (0.0668, 4e-5), (0.0151, 0.1685), (0.0, 0.056)), T_c=0.240 + 0.0668 + 0.0151, X_c=4e-5 + 0.1685 + 0.056)
    d = q.path_differences(rep, res)
    assert d["land"] == pytest.approx(0.094) and d["subsurface_in"] == pytest.approx(6e-5 + 2e-5 + 3e-7 - 0.0668 - 0.0151)
    assert d["land"] + d["subsurface_in"] == pytest.approx(d["T_c"]) and d["T_c"] == pytest.approx(rep["T_c"] - res["T_c"])
    assert d["ii_out"] + d["iii_out"] + d["iv_out"] == pytest.approx(d["X_c"]) and d["X_c"] == pytest.approx(rep["X_c"] - res["X_c"])
    assert d["closure_T"] == pytest.approx(0.0, abs=1e-15) and d["closure_X"] == pytest.approx(0.0, abs=1e-15)


@pytest.mark.skipif(not os.path.exists(os.path.join(W4B2Q, "C2", "iterates.json")), reason="W4b-2q archive absent")
def test_review_the_three_flagged_c2_attempts_on_the_archive():
    q = _q()
    d = json.load(open(os.path.join(W4B2Q, "C2", "iterates.json")))
    st = q.stalled_attempts(d["records"], max_iter=d["feedback"]["max_iter"])
    assert [(x["k"], x["limiting"]) for x in st] == [(64, "far:9:0"), (66, "far:14:0"), (71, "far:8:0")]
    want = {64: (5, 6, 0.3701e-6, 0.857128, 9.218e-3, 0.2618e-3), 66: (6, 7, 0.0900e-6, 0.857140, 9.008e-3, 0.6357e-3),
            71: (5, 6, 0.2026e-6, 0.857129, 8.505e-3, 0.3617e-3)}
    for x in st:
        i0, i1, dV, w0, dE, res = want[x["k"]]
        s = q.attempt_series(d["records"], x["k"], 0, x["seg"])
        t = [y for y in q.branch_transitions(s) if (y["from_it"], y["to_it"]) == (i0, i1)][0]
        assert t["dV_m3"] == pytest.approx(dV, abs=1e-10) and t["wet_from"] == pytest.approx(w0, abs=1e-6) and t["wet_to"] == 1.0
        assert t["dE_m3_d"] == pytest.approx(dE, abs=1e-6) and (t["dry_from"], t["dry_to"]) == ("seepage", "noflow")
        assert not any(y["correction_seg"] for y in s)
        assert s[-1]["limiting_raw_m"] == pytest.approx(res, abs=1e-7)


@pytest.mark.skipif(not os.path.exists(os.path.join(W4B2Q, "W4b2q_E.json")), reason="W4b-2q archive absent")
def test_review_the_censored_depletions_on_the_archive():
    q = _q()
    E = json.load(open(os.path.join(W4B2Q, "W4b2q_E.json")))
    R = json.load(open(os.path.join(W4B2Q, "W4b2q_R.json")))
    A = json.load(open(os.path.join(W4B2A, "W4b2a_A.json")))
    C1, C2 = (json.load(open(os.path.join(W4B2Q, f"W4b2q_{k}.json"))) for k in ("C1", "C2"))
    labels = dict(R4=R["R4"]["bracket"]["reg"], K_fo=A["represented"]["bracket"], C1=C1["contract"]["bracket"], C2=C2["contract"]["bracket"])
    tab = q.event_state_table(E["items"], labels)
    cen = [x for x in tab if x["reading"]["kind"] == "rep right-censored"]
    assert len(cen) == 22 and all(x["registered_baseline"] is None for x in cen)
    beyond = [x for x in cen if x["reading"]["reading"] == "outside tau (lower bound)"]
    assert len(beyond) == 16 and min(x["reading"]["bound"] - x["tau"] for x in beyond) == pytest.approx(0.0025694, abs=1e-7)
    assert sorted((x["id"], x["row"]) for x in beyond) == sorted([("E1_depletion", j) for j in range(3, 12)] + [("E2_depletion", j) for j in range(12, 19)])
    joint = [x for x in tab if x["reading"]["kind"] == "jointly censored"]
    assert [(x["id"], x["row"]) for x in joint] == [("E1_depletion", 18)]
    assert all(x["rep_status"] == "right-censored on every represented run" for x in cen + joint)
    assert sum(1 for x in tab if x["registered_baseline"] is not None) == sum(1 for b in E["baseline"] if b["e"] is None)
