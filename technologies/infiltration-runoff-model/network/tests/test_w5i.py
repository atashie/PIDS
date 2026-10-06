"""W5-i (prereg docs/plans/2026-10-05-W5-i-dense-vs-sparse-prereg.md §4): B1 the host's fractional soil, B2 the coupler's
rain split and spill chain, B3 the strips, the networks and the meters. Mock hosts and synthetic fields; no ParFlow."""
import numpy as np
import pytest

from test_w4b_extensions import _ladder, HydrostaticHost               # noqa: E402
from pids_network import Segment, Network
from pids_network.sidecar.host import MockHost
from pids_network.sidecar.coupler import Coupler
from pids_network.sidecar import parflow_host as ph


def _w5():
    _ladder()
    import w5i
    return w5i


# ---- B1: the fractional soil ----------------------------------------------------------------------------------------
def _frac_cfg(**kw):
    base = dict(soil="loam", nx=1, ny=40, nz=48, L=1.0, W=40.0, H=3.0, thick=[0.0625] * 48, tfg=False, sx=0.0, sy=0.02,
                sump_cells=tuple((k, 0) for k in range(39)), liner=False, band_depth=(0.0625, 0.3125),
                frac_soil=dict(f=0.25, depth=0.3125, cells=tuple((k, 0) for k in range(39))))
    base.update(kw)
    return ph.HostConfig(**base)


def test_fractional_soil_fields():
    cfg = _frac_cfg()
    por, perm = cfg.porosity_field(), cfg.perm_field()
    s = ph.SOILS["loam"]
    top5 = slice(cfg.nz - 5, cfg.nz)
    assert np.allclose(por[top5, :39, 0], 0.75 * s["theta_s"]) and np.allclose(perm[top5, :39, 0], 0.75 * s["Ks"])
    assert np.allclose(por[:cfg.nz - 5, :, 0], s["theta_s"]) and np.allclose(por[:, 39, 0], s["theta_s"])     # below, and row 39
    assert np.allclose(perm[:cfg.nz - 5, :, 0], s["Ks"])
    plain = _frac_cfg(frac_soil=None)
    assert plain.porosity_field() is None and plain.perm_field() is None
    with pytest.raises(ValueError):
        _frac_cfg(frac_soil=dict(f=1.2, depth=0.3125, cells=((0, 0),)))


def test_storage_uses_the_porosity_field():
    cfg = _frac_cfg()
    sat = np.full((cfg.nz, cfg.ny, cfg.nx), 0.5)
    s = ph.SOILS["loam"]
    full = s["theta_s"] * 0.5 * 3.0 * cfg.area * cfg.ny
    deficit = 0.25 * s["theta_s"] * 0.5 * 0.3125 * cfg.area * 39
    assert ph.storage_of(cfg, sat) == pytest.approx(full - deficit, rel=1e-12)
    assert ph.storage_of(_frac_cfg(frac_soil=None), sat) == pytest.approx(full, rel=1e-12)
    assert ph.column_storage(cfg, sat, [(0, 0)]) == pytest.approx(s["theta_s"] * 0.5 * cfg.area * (3.0 - 0.25 * 0.3125), rel=1e-12)


# ---- B2: the coupler's rain split and the spill chain ---------------------------------------------------------------
def _pit_chain(n=3, frac=None, spill_chain=False, V_full=False):
    segs = [Segment(sid=k, kind="channel", L=1.0, w=0.25, D=0.3, z_bed=1.0, n_f=0.4, K_f=864.0) for k in range(n)]
    net = Network(segs)
    host = MockHost(nx=1, ny=n + 1, dx=1.0, dy=1.0, f_inf=np.zeros((n + 1, 1)), s_cap=np.zeros((n + 1, 1)),
                    sump_cells=[(k, 0) for k in range(n)], d_s=0.05, route_to={})
    supply = None
    if frac is not None:
        supply = lambda t0, t1: np.full(n, (1.0 - frac) * 0.5 * (t1 - t0) * 1.0)    # the direct share, as W5-i's
    spill_to = {(k, 0): (k + 1, 0) for k in range(n)}
    c = Coupler(host, net, seg_sump_cells={k: [(k, 0)] for k in range(n)}, seg_kernel_cells={k: [(k, 0)] for k in range(n)},
                z_rim={k: 1.3 for k in range(n)}, dt_h=1 / 144, spill_to=spill_to, d_s=0.05, d_s_full=0.0,
                sump_rain_frac=frac, supply=supply, spill_chain=spill_chain)
    V0 = net.V_max().copy() if V_full else None
    return c, host, net, V0


def test_rain_split_books_close():
    c, host, net, V0 = _pit_chain(frac=0.75, spill_chain=True)
    res = c.run(t_end=6 / 144, rain=lambda t: 0.5)
    led = res.ledger
    full = 0.5 * (6 / 144) * host.nx * host.ny * host.area
    assert led["rain"] + led["supplied"] == pytest.approx(full, rel=1e-12)            # the host's share + the direct share
    assert led["rain"] == pytest.approx(full - 0.25 * 0.5 * (6 / 144) * 3 * 1.0, rel=1e-12)
    assert abs(led["resid"]) <= 1e-12 * full


def test_rain_split_default_unchanged():
    c, host, net, V0 = _pit_chain(spill_chain=True)
    res = c.run(t_end=3 / 144, rain=lambda t: 0.5)
    assert res.ledger["rain"] == pytest.approx(0.5 * (3 / 144) * host.nx * host.ny * host.area, rel=1e-15)
    assert "supplied" not in res.ledger


def test_spill_chain_moves_a_full_pit_downslope():
    with pytest.raises(AssertionError):                                   # the W4a rule stands without the option
        _pit_chain(spill_chain=False)
    c, host, net, V0 = _pit_chain(spill_chain=True, V_full=True)
    host.pond[0, 0] = 0.2                                                 # a full segment under a deep pond
    res = c.run(t_end=2 / 144, rain=lambda t: 0.0, V0=V0)
    assert res.ledger["spill"] > 0                                         # the full pit spilled into the next pit
    assert abs(res.ledger["resid"]) <= 1e-12


# ---- B3: the strips, the networks, the meters -----------------------------------------------------------------------
def test_strips():
    w5 = _w5()
    d, s = w5.strip_cfg("dense"), w5.strip_cfg("sparse")
    assert (d.nx, d.ny, d.nz, d.L, d.W, d.H) == (4, 160, 48, 1.0, 40.0, 3.0) and (s.nx, s.ny) == (1, 40)
    assert d.dx == d.dy == 0.25 and s.dx == s.dy == 1.0 and not d.tfg and not s.tfg
    assert len(d.sump_cells) == 39 * 4 and {r for r, _i in d.sump_cells} == {4 * k + 2 for k in range(39)}
    assert len(s.sump_cells) == 39 and {r for r, _i in s.sump_cells} == set(range(39))
    m = d.sealed_mask()
    assert m.sum() == 39 * 4 * 4 and m[d.nz - 2, 2, 0] and not m[d.nz - 6, 2, 0]                # 4 layers below the top cell
    assert s.fbz_field() is None and s.fbx_field() is None and s.frac_soil["f"] == 0.25          # no liner, no seal
    assert w5.f_c("sparse") == 0.25 and w5.f_c("dense") == 1.0
    for cfg in (w5.strip_cfg("dense", channels=False), w5.strip_cfg("sparse", channels=False)):
        assert cfg.sump_cells == () and cfg.fbz_field() is None and cfg.frac_soil is None
    sx, sy = d.slope_fields()
    assert np.all(sx == 0.0) and sy[0, 3, 0] == -0.02 and sy[0, 2, 0] == 0.0                     # the pits are flat


def test_strip_networks():
    w5 = _w5()
    nf = w5.fill_nf()
    assert nf == pytest.approx(0.384999, abs=1e-6)
    S = nf * 0.25 * 0.3125 * 1.0
    d, s = w5.strip_cfg("dense"), w5.strip_cfg("sparse")
    netd, sumpd, kernd, rimd, spilld, fard, infod = w5.strip_network(d, "dense")
    nets, sumps, kerns, rims, spills, fars, infos = w5.strip_network(s, "sparse")
    assert netd.n == nets.n == 39 and not netd.links and not nets.links and netd.n_outlets == nets.n_outlets == 0
    assert infos["V_max_total"] == pytest.approx(39 * S, rel=1e-12) and infos["n_f"] == pytest.approx(nf)
    C = infod["C_top_per_segment"]
    assert 0 < C < S and infod["V_max_total"] == pytest.approx(39 * (S - C), rel=1e-12)
    assert sumpd[3] == [(14, i) for i in range(4)] and kernd[3] == [(r, i) for r in (13, 14, 15) for i in range(4)]
    assert fard["cells"][3] == [(r, i) for r in (12, 16) for i in range(4)] and fars is None
    assert sumps[3] == [(3, 0)] and kerns[3] == [(3, 0)]
    assert spilld[(14, 1)] == (15, 1) and spills[(3, 0)] == (4, 0) and spills[(38, 0)] == (39, 0)
    assert not (set(spilld.values()) & {c for cs in sumpd.values() for c in cs})                  # dense spills onto soil


def test_sparse_supply_and_readings():
    w5 = _w5()
    s = w5.strip_cfg("sparse")
    rain = lambda t: 0.5 if t < 0.05 else 0.0
    sup = w5.supply_fn("sparse", s, rain)
    assert np.allclose(sup(0.0, 0.01), 0.25 * 1.0 * 0.5 * 0.01) and np.allclose(sup(0.1, 0.11), 0.0)
    assert w5.supply_fn("dense", w5.strip_cfg("dense"), rain) is None
    led = dict(runoff_out=0.2, pending=0.01, pending0=0.0, ret=0.0, dS_network=0.5, exchange=0.3, Q_outlet=0.0, dS_host=1.0, dS_pond=0.0,
               spill=0.05, supplied=0.25, **{"return": 0.04})
    r = w5.readings(led, 2.0, 0.83)
    assert r["P"] == pytest.approx(0.1) and r["N_d"] == pytest.approx(0.83 + 0.01 - 0.04) and r["N_d_identity"] == pytest.approx(0.81)
    g = w5.g_run(dict(resid=1.5e-3), 1.0, 1e-9, 5e-8, True)
    assert g["passes"]                                                     # the 2 L absolute floor
    assert not w5.g_run(dict(resid=2.5e-3), 1.0, 1e-9, 5e-8, True)["passes"]


def test_compare():
    w5 = _w5()
    mk = lambda P, N, Pc: dict(readings=dict(P=P, N_d=N, rain_total=40.0), G_run=dict(passes=True), G_gap=True, G_split=True, control=dict(P=Pc))
    c = w5.compare(mk(0.30, 10.0, 0.40), mk(0.315, 10.8, 0.401))
    assert c["dP"] == pytest.approx(0.015) and c["P_ok"] and c["dN_rel"] == pytest.approx(0.08) and c["N_ok"] and c["readable"]
    c2 = w5.compare(mk(0.30, 10.0, 0.40), mk(0.33, 11.5, 0.40))
    assert not c2["P_ok"] and not c2["N_ok"]


# ---- the Codex review (2026-10-06): its numbers from the construction and the archives ------------------------------
def test_review_accounting_constraint():
    w5 = _w5()
    assert w5.direct_supply("S2") == pytest.approx(39 * 0.25 * 0.5 * 0.05, rel=1e-12)            # 0.24375 m^3 per strip
    assert w5.direct_supply("S1") == pytest.approx(39 * 0.25 * 0.5 * 0.6, rel=1e-12)
    need = w5.return_needed(0.24375, 0.02419754760267746)
    assert need == pytest.approx(0.24375 - 1.1 * 0.02419754760267746, rel=1e-12)                 # 217.1327 L, zero capture
    assert w5.return_needed(0.01, 0.02) == 0.0


def test_review_surface_routing_fields():
    w5 = _w5()
    d, s = w5.strip_cfg("dense"), w5.strip_cfg("sparse")
    assert w5.pit_fraction(d) == pytest.approx(0.24375) and w5.pit_fraction(s) == pytest.approx(0.975)
    assert w5.mean_slope_y(d) == pytest.approx(-0.02 * (1 - 0.24375)) and w5.mean_slope_y(s) == pytest.approx(-0.02 * 0.025)
    assert w5.pit_fraction(w5.strip_cfg("sparse", channels=False)) == 0.0
    assert w5.channel_capacity_mm() == pytest.approx(39 * w5.fill_nf() * 0.25 * 0.3125 / 40.0 * 1e3, rel=1e-12)   # 29.33, not 29.4


def test_review_top_storage_gain():
    w5 = _w5()
    from pids_network.sidecar import parflow_host as ph
    cfg = w5.strip_cfg("dense")
    p0 = ph.initial_pressure_field(cfg, ("const", w5.PSI0))
    s0 = ph.saturation_of_pressure(cfg, p0)
    assert w5.top_storage_gain(cfg, p0, s0, cfg.sump_cells) == pytest.approx(0.0, abs=1e-15)
    s1 = s0.copy()
    cells = cfg.sump_cells[:2]
    for (j, i) in cells:
        s1[cfg.nz - 1, j, i] = 1.0
    phi = ph.vg_of(cfg).theta_s
    vol = cfg.dx * cfg.dy * 0.0625
    expect = sum(phi * (1.0 - s0[cfg.nz - 1, j, i]) * vol + ph.SS * (1.0 - s0[cfg.nz - 1, j, i]) * p0[cfg.nz - 1, j, i] * vol for (j, i) in cells)
    assert w5.top_storage_gain(cfg, p0, s1, cfg.sump_cells) == pytest.approx(expect, rel=1e-12)


def _deck(d, name, stop, ic=None):
    lines = [f'pfset TimingInfo.StopTime "{stop}"']
    lines.append(f'pfset Geom.domain.ICPressure.FileName "{ic}"' if ic else 'pfset ICPressure.Type "Constant"')
    (d / f"{name}.out.pftcl").write_text("\n".join(lines) + "\n")


def test_review_chunk_ladder(tmp_path):
    w5 = _w5()
    stops = [0.003472] * 8 + [0.001736] * 8 + [0.000868] * 8
    for r, st in enumerate(stops):
        _deck(tmp_path, "c0000a0" if r == 0 else f"c0000r{r}a0", st)
    for r in range(2):
        _deck(tmp_path, "c0001a0" if r == 0 else f"c0001r{r}a0", 0.003472, ic="c0000r23a0.out.press.00001.pfb")
    (tmp_path / "c0000a0.out.press.00001.pfb").write_text("")                                 # not a deck
    lad = w5.chunk_ladder(str(tmp_path))
    assert lad["chunks"]["0"]["evaluations"] == 24 and lad["chunks"]["1"]["evaluations"] == 2
    assert lad["chunks"]["0"]["lengths"] == {"0.003472": 8, "0.001736": 8, "0.000868": 8}
    assert lad["chunks"]["0"]["accepted_on"] == "c0000r23a0" and lad["chunks"]["1"]["accepted_on"] is None
    assert lad["completed"] == [0] and lad["started"] == [1] and lad["completed_at_limit"] == [0]
    fin = w5.chunk_ladder(str(tmp_path), finished=True)                                     # a finished run's last chunk
    assert fin["completed"] == [0, 1] and fin["started"] == [] and fin["chunks"]["1"]["accepted_on"] is None
