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
