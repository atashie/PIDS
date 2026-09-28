"""W4a (pre-registration 2026-09-25 §3): the ParFlow host adapter's pure parts, and its ParFlow integration
when a native build is present (skipped otherwise)."""
import os

import numpy as np
import pytest

from pids_network.sidecar import parflow_host as ph


def cfg(**kw):
    return ph.HostConfig(**kw)


def test_construction_matches_g0():
    c = cfg()
    assert (c.nx, c.ny, c.nz, c.dx, c.dy, c.H) == (26, 40, 24, 1.0, 1.0, 3.0)
    assert c.thick[0] == pytest.approx(0.002) and sum(c.thick) == pytest.approx(3.0)      # A3 skin
    assert c.thick_k()[-1] == pytest.approx(0.002)                                          # ParFlow k = nz-1 is the top
    assert c.n_man == pytest.approx(0.05 / 86400.0)


def test_source_band_is_the_wetted_depth_thickness_weighted():
    c = cfg()
    ks = c.band_layers(0.0, 0.5)
    d = c.centre_depth_k()
    assert np.all(d[ks] <= 0.5) and np.all(d[ks] >= 0.0) and ks.size == 12               # 2..172 mm layers
    assert c.nz - 1 in ks
    f = ph.source_field(c, np.array([[0.0, 2.4], [0.0, 0.0]]) if False else _col(c, (19, 6), 2.4), ks)
    vals = f[ks, 19, 6]
    assert np.allclose(vals, vals[0])                                                        # one uniform rate over the band
    delivered = float((f * c.thick_k()[:, None, None]).sum() * c.area)
    assert delivered == pytest.approx(2.4)                                                   # m^3/d in = m^3/d out
    assert f[ks, 19, 7].sum() == 0.0


def _col(c, cell, v):
    a = np.zeros((c.ny, c.nx)); a[cell] = v
    return a


def test_top_flux_splits_into_uniform_rain_and_top_cell_deviations():
    # W4a deviation 1: rain -> constant OverlandFlow BC (the overlandsum meter works); drain/spill -> top-cell EvapTrans
    c = cfg()
    top = np.full((c.ny, c.nx), 0.5) - _col(c, (19, 6), 1.2) + _col(c, (20, 6), 0.7)
    base, dev = ph.split_top_flux(top)
    assert base == 0.5 and dev[19, 6] == pytest.approx(-1.2) and dev[20, 6] == pytest.approx(0.7) and np.count_nonzero(dev) == 2
    f = ph.surface_deviation_field(c, dev)
    assert f[-1, 19, 6] == pytest.approx(-1.2 / 0.002) and f[-1, 20, 6] == pytest.approx(0.7 / 0.002) and f[:-1].sum() == 0.0
    delivered = float((f * c.thick_k()[:, None, None]).sum() * c.area)
    assert delivered == pytest.approx(-0.5)                                                  # -1.2 + 0.7 m^3/d net
    assert ph.split_top_flux(np.zeros((3, 3)))[0] == 0.0


def test_pit_fields():
    s = ((19, 5), (19, 6), (19, 7))
    c = cfg(sump_cells=s)
    sx, sy = c.slope_fields()
    assert sx.shape == (1, 40, 26) and sx[0, 0, 0] == -0.05 and sx[0, 0, 25] == 0.05 and sy[0, 0, 0] == -0.02
    for (j, i) in s:
        assert sx[0, j, i] == 0.0 and sy[0, j, i] == 0.0
    assert sx[0, 19, 4] == -0.05 and sy[0, 20, 6] == -0.02                                  # neighbours untouched
    m = c.manning_field()
    assert m[0, 19, 6] == pytest.approx(1.0 / 86400.0) and m[0, 0, 0] == pytest.approx(0.05 / 86400.0)
    f = c.fbz_field()
    assert f.shape == (24, 40, 26) and f[22, 19, 6] == 1e-6 and f[23, 19, 6] == 1.0 and f[22, 19, 4] == 1.0
    assert cfg().fbz_field() is None and cfg(sump_cells=s, liner=False).fbz_field() is None


def test_kernel_footprint_of_the_h4_channel():
    from pids_network.sidecar.kernel import Kernel
    c = cfg()
    k = Kernel(c.nx, c.ny, c.dx, c.dy)
    cells, w = k.cells_for_segment(5.5, 19.5, 7.5, 19.5, rho=max(c.dx, 2 * 0.207))
    got = {tuple(x) for x in cells.tolist()}
    assert got == {(19, i) for i in range(4, 9)} | {(18, i) for i in range(5, 8)} | {(20, i) for i in range(5, 8)}
    assert w.sum() == pytest.approx(1.0) and len(got) == 11


def test_ledger_row_and_ladder():
    r = ph.ledger_row(net_top_in=1.0, source_in=0.5, dS=0.9, dPond=0.4, overland_out=0.15)
    assert r["resid"] == pytest.approx(0.05)
    assert ph.ladder_settings(0, 0.004, 1e-6, 3) == (pytest.approx(0.004), 1e-6, 3)
    assert ph.ladder_settings(1, 0.004, 1e-6, 3)[0] == pytest.approx(0.001)
    assert ph.ladder_settings(2, 0.004, 1e-6, 3)[1] == 1e-5
    assert ph.ladder_settings(3, 0.004, 1e-6, 3)[2] == 9
    assert ph.rnd(1 / 48) == pytest.approx(0.020833) and ph.rnd(1e-9) == ph.BASE


def test_storage_and_pond_readers():
    c = cfg()
    S = np.full((c.nz, c.ny, c.nx), 0.5)
    assert ph.storage_of(c, S) == pytest.approx(0.43 * 0.5 * 3.0 * 26 * 40)
    P = np.full((c.nz, c.ny, c.nx), -1.0); P[-1, 2, 3] = 0.02
    assert ph.pond_of(P)[2, 3] == 0.02 and ph.pond_of(P).sum() == 0.02


needs_parflow = pytest.mark.skipif(not os.environ.get("PARFLOW_DIR") or not os.path.isdir(os.path.expanduser(os.environ.get("PARFLOW_DIR", ""))),
                                   reason="native ParFlow not configured (PARFLOW_DIR)")


@needs_parflow
def test_two_chunks_close_the_books_on_a_toy(tmp_path):
    # a 4 x 4 quarter of the construction, 2 chunks of rain: the identity closes, the pond is a store, the restart carries
    c = cfg(nx=4, ny=4, L=4.0, W=4.0)
    h = ph.ParFlowHost(c, str(tmp_path), psi_i=-1.0)
    top = np.full((4, 4), 0.5)
    r1 = h.run_chunk(0.01, top, np.zeros((4, 4)))
    r2 = h.run_chunk(0.01, top, np.zeros((4, 4)))
    led = h.ledger()
    assert abs(led["resid"]) / led["net_top_in"] < 1e-3
    assert r2["t0"] == pytest.approx(0.01) and h.k == 2 and h.attempts == [(0, 0, "carried step"), (1, 0, "carried step")]
    assert h.pond_volume() >= 0.0 and h.storage() > 0.0


# ---- W4a review response (2026-09-27): the host's clock, state rollback, corrected meters -----------------
def test_run_chunk_refuses_a_chunk_off_the_host_clock(tmp_path):
    h = ph.ParFlowHost(cfg(nx=2, ny=2, L=2.0, W=2.0), str(tmp_path), psi_i=-1.0)
    with pytest.raises(ValueError):
        h.run_chunk(1 / 144, np.zeros((2, 2)), np.zeros((2, 2)))
    assert h.quantize(1 / 144) == pytest.approx(0.006944, abs=1e-15)
    assert h.quantize(0.3) == pytest.approx(0.3, abs=1e-15)


def test_applied_source_is_corrected_per_layer_and_the_ss_term_is_parflows():
    c = cfg(nx=2, ny=2, L=2.0, W=2.0)
    tk, dz = c.thick_k(), c.H / c.nz
    E = np.zeros((c.nz, c.ny, c.nx))                    # what ParFlow writes: each layer scaled by DZ_nominal / thick_k
    E[-1, 0, 0] = (-0.3 * 0.02) * dz / tk[-1]           # a top-cell sink of 0.3 m^3/d over 0.02 d
    band = c.band_layers()
    for k in band:
        E[k, 1, 1] = (1.0 * 0.02 / len(band)) * dz / tk[k]   # a 1 m^3/d band source
    assert ph.applied_source_volume(c, E) == pytest.approx(-0.006 + 0.02, rel=1e-12)
    assert abs(E.sum() - (-0.006 + 0.02)) > 0.05       # the raw sum (-0.065) is not a meter (62.5x on the 2 mm cell)
    p0 = np.full((c.nz, c.ny, c.nx), -1.0); s0 = np.full_like(p0, 0.5)
    p1, s1 = p0.copy(), s0.copy(); p1[-1, 0, 0], s1[-1, 0, 0] = -1e6, 0.2
    assert ph.specific_storage_change(c, p0, s0, p1, s1) == pytest.approx(ph.SS * tk[-1] * c.area * ((-1e6 * 0.2) - (-1.0 * 0.5)))


def test_snapshot_restore_rolls_back_and_keeps_the_rejected_row(tmp_path):
    h = ph.ParFlowHost(cfg(nx=2, ny=2, L=2.0, W=2.0), str(tmp_path), psi_i=-1.0)
    s = h.snapshot()
    h.t, h.k, h.runoff_out = 0.5, 3, 1.0
    h.rows.append(dict(x=1)); h.attempts.append((0, 0, "x")); h.pond[0, 0] = 0.1
    h.restore(s)
    assert (h.t, h.k, h.runoff_out, h.rows, h.attempts, h.rej, float(h.pond.sum())) == (0.0, 0, 0.0, [], [], 1, 0.0)
    assert h.rejected_rows == [(0, dict(x=1))]


@needs_parflow
def test_drain_policy_on_the_toy_rejects_the_over_draw(tmp_path):
    # the 4 x 4 toy with a lined zero-slope pit at (1, 1), the W3 drain (beta = 1) through a rain-off: the chunk
    # after rain-off asks for Q_hat that no longer arrives, ParFlow's sink collapses the top cell, the policy
    # rejects and reruns down the ladder; every ACCEPTED chunk keeps its sump top cell above -10 m.
    from pids_network import Segment, Network, FreeOutfall
    from pids_network.sidecar.coupler import Coupler
    c = cfg(nx=4, ny=4, L=4.0, W=4.0, sump_cells=((1, 1),))
    h = ph.ParFlowHost(c, str(tmp_path), psi_i=-1.0)
    seg = Segment(sid=0, kind="channel", L=1.0, w=0.3, D=0.3, z_bed=0.0, n_f=0.4, K_f=864.0)
    net = Network([seg]); net.add_outlet(0, FreeOutfall(z_out=0.0, L_end=1.0, K=8640.0))
    cp = Coupler(h, net, seg_sump_cells={0: [(1, 1)]}, seg_kernel_cells={0: [(1, 1)]}, z_rim={0: 0.3}, dt_h=0.01,
                 spill_to={(1, 1): (2, 1)}, d_s=0.05, switch_times=[0.02], drain_q_hat_weight=1.0,
                 drain_policy=dict(p_trip=-10.0, scales=(1.0, 0.5, 0.0)))
    res = cp.run(t_end=0.04, rain=lambda t: 1.0 if t < 0.02 - 1e-12 else 0.0)
    led = h.ledger()
    assert res.ledger["rejected"] >= 1 and res.ledger["trips_accepted"] == 0 and res.ledger["over_pond_on_trip"] == 0.0
    assert all(r["p_top_min_sump"] > -10.0 for r in h.rows)
    assert any(os.path.exists(os.path.join(str(tmp_path), f"c{k:04d}r1a0.out.log")) for k in range(4))
    # provenance (confirmation review finding 4): every rejection keeps its own source input, and each row names its file
    kr = next(k for k in range(4) if os.path.exists(os.path.join(str(tmp_path), f"c{k:04d}r1a0.out.log")))
    assert os.path.exists(os.path.join(str(tmp_path), f"src{kr:04d}.pfb")) and os.path.exists(os.path.join(str(tmp_path), f"src{kr:04d}r1.pfb"))
    assert {r["source_file"] for _, r in h.rejected_rows} <= {f"src{kr:04d}.pfb", f"src{kr:04d}r1.pfb"}
    assert all("source_file" in r for r in h.rows)
    assert abs(led["resid"]) < 1e-3 * res.ledger["rain"] and abs(led["resid_ss"]) < 1e-3 * res.ledger["rain"]
    assert res.ledger["rain"] == pytest.approx(1.0 * 0.02 * 16.0, abs=1e-12)
