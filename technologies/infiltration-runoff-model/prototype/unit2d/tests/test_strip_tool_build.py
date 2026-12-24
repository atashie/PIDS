"""The strip tool's build (registration d4df945 §2.2-§2.5, §4; K1 (c), (f)'s meters, (h)), written before the code: the
anchor and the table height (defaults: today's start, bit for bit against fa1e52a's case.py); the open end through the
strip's run and meters (outward and inward kept apart per face; the domain and the last region balance with B); the
control without features; the per-step change of p; the saved settings and start; the command line."""
import importlib.util
import json
import os
import subprocess
import sys

import numpy as np
import pytest

import case
import curves as cv
import mesh as ms
from model import Model
from solver import Settings

import strip9

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EPS = 5e-4
PH = [("storm", 0.5, 0.02), ("rec", 0.0, 0.01)]


@pytest.fixture(scope="module")
def frozen_case(tmp_path_factory):
    src = subprocess.run(["git", "show", "fa1e52a:./case.py"], cwd=HERE, capture_output=True, text=True, check=True).stdout
    path = str(tmp_path_factory.mktemp("frozen") / "case_fa1e52a.py")
    open(path, "w").write(src)
    spec = importlib.util.spec_from_file_location("case_fa1e52a", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.mark.parametrize("S", [0.0, 0.02, 0.10])
@pytest.mark.parametrize("n", [3, 9])
def test_the_default_start_is_fa1e52a_s_bit_for_bit(frozen_case, S, n):
    sm = strip9.StripMesh(ms.family("F", 0), n)
    mod = Model(sm, "loam", True, "inhouse", EPS, slope=S, sheet_slope=S or 0.02)
    for x0 in (0.0, 2.0):
        assert case.initial_state(mod, x0).tobytes() == frozen_case.initial_state(mod, x0).tobytes()
        assert case.initial_state(mod, x0, case.Z_WT).tobytes() == frozen_case.initial_state(mod, x0).tobytes()
    assert strip9.anchor_x0("today", n) == 0.0 and strip9.anchor_x0("last_nine", n) == 9.0 - n


@pytest.mark.parametrize("S,n,unit", [(S, n, u) for S in (0.02, 0.10) for n in (18, 36) for u in ("F0", "F1")]
                         + [(0.02, 36, "F2"), (0.10, 36, "F2")])            # the reviewer's addition (c): loam's F2 at 36
def test_k1c_the_last_nine_units_start_as_the_nine_unit_strip(S, n, unit):
    """K1 (c): the anchored start over the last nine units equals the nine-unit strip's start (cells and surface stores) to
    1e-12 m, and its potential, from coordinates, is constant over the whole strip to 1e-12 m."""
    um = case.make_mesh(unit)
    long_, nine = strip9.StripMesh(um, n), strip9.StripMesh(um, 9)
    assert long_.ncell == n * um.ncell and (unit != "F2" or long_.ncell == 399168)     # §1: 399,168 cells at F2 and 36
    ml = Model(long_, "loam", True, "inhouse", EPS, slope=S, sheet_slope=S)
    m9 = Model(nine, "loam", True, "inhouse", EPS, slope=S, sheet_slope=S)
    ul = case.initial_state(ml, strip9.anchor_x0("last_nine", n))
    u9 = case.initial_state(m9, strip9.anchor_x0("last_nine", 9))
    cl = ul[:long_.ncell].reshape(long_.nz, long_.nx)[:, (n - 9) * um.nx:]
    assert np.abs(cl - u9[:nine.ncell].reshape(nine.nz, nine.nx)).max() <= 1e-12
    assert np.abs(ul[long_.ncell:][(n - 9) * um.nx:] - u9[nine.ncell:]).max() <= 1e-12
    c = np.sqrt(1.0 - S * S)
    z, x = np.repeat(long_.zc, long_.nx), np.tile(long_.xc, long_.nz)
    phi = ul[:long_.ncell] + z * c - x * S
    phis = ul[long_.ncell:] + 3.0 * c - long_.xc * S
    allphi = np.concatenate([phi, phis])
    assert allphi.max() - allphi.min() <= 1e-12
    assert allphi[0] == pytest.approx(case.Z_WT * c - 4.5 * S - (n - 9) * S, abs=1e-12)        # H_N


def test_the_table_height_input_lowers_the_whole_start():
    S, n = 0.10, 9
    sm = strip9.StripMesh(ms.family("F", 0), n)
    mod = Model(sm, "loam", True, "inhouse", EPS, slope=S, sheet_slope=S)
    a, b = case.initial_state(mod, 0.0), case.initial_state(mod, 0.0, 0.15)
    c = np.sqrt(1.0 - S * S)
    assert np.allclose(a - b, 0.20 * c, rtol=0, atol=1e-14)                  # 0.20 m lower in z everywhere, cells and surface
    assert strip9.start_potential(S, 0.0, 0.15) == pytest.approx(0.15 * c - 4.5 * S, abs=1e-15)


def _last_col(sm):
    return np.array([j * sm.nx + sm.nx - 1 for j in range(sm.nz)])


def test_k1f_the_meters_keep_outward_and_inward_apart_and_the_balances_take_b():
    """K1 (f)'s meters: on a constructed state with both signs at the open end and no change of storage, B_out and B_in are
    the per-face sums of the outward and the inward flows times dt; the last region and the domain lose B."""
    S, H = 0.10, -0.4
    sm = strip9.StripMesh(ms.family("F", 0), 3)
    mod = Model(sm, "loam", True, "inhouse", EPS, slope=S, sheet_slope=S, open_end_H=H)
    ob = _last_col(sm)
    u = np.full(mod.n, -1.0)
    u[mod.nc:] = -2.0
    p_b = H - sm.zc * np.sqrt(1 - S * S) + sm.xe[-1] * S
    u[ob] = p_b + np.where(np.arange(sm.nz) % 2 == 0, 0.35, -0.6)
    mod.residual(u, u, 1e-3, 0.0, 0.0, jac=False)
    met = strip9.StripMeters(mod, sm, u)
    dt = 1e-3
    met.accept(0.0, dt, u, u, 0.0)
    Q = mod.last_fluxes()["B"]
    assert met.B_out == pytest.approx(float(np.maximum(Q, 0).sum() * dt), rel=1e-12)
    assert met.B_in == pytest.approx(float(np.maximum(-Q, 0).sum() * dt), rel=1e-12)
    assert met.B_out > 0 and met.B_in > 0
    row = met.rows[-1]
    assert row["B_out"] == met.B_out and row["B_in"] == met.B_in
    sub = met.pl["sub_pos"][2] - met.pl["sub_neg"][2]                         # the plane x = 2 m into the last unit
    assert row["unit_imb"][2] == pytest.approx(sub - (met.B_out - met.B_in), rel=1e-12, abs=1e-18)
    assert row["domain_imb"] == pytest.approx(-(met.B_out - met.B_in), rel=1e-12, abs=1e-18)  # no rain, no change


def test_a_short_open_end_run_closes_its_balances_and_saves_b(tmp_path):
    d = str(tmp_path / "open")
    H = strip9.start_potential(0.10, strip9.anchor_x0("last_nine", 3), case.Z_WT)
    s = strip9.run(d, "loam", PH, "F0", "inhouse", EPS, Settings(), n_units=3, kind="test", slope=0.1, sheet_slope=0.1,
                   anchor="last_nine", open_end=True)
    st = json.load(open(os.path.join(d, "settings.json")))
    assert st["open_end_H"] == pytest.approx(H, abs=1e-15) and st["anchor"] == "last_nine" and st["x0"] == 6.0          # 9 - N
    assert st["features"] is True and st["z_table"] == case.Z_WT and st["solver"]["dt_max"] == Settings().dt_max
    w = s["worst_imbalance_L"]
    assert w["domain"] < 1e-5 * s["rain_L"] and max(w["unit"]) < 1e-5
    z = np.load(os.path.join(d, "series.npz"))
    assert {"B_out", "B_in", "B_out_step", "B_in_step", "dp_step_max", "dp_start_max"} <= set(z.files)
    assert s["B_out_L"] == pytest.approx(1000.0 * z["B_out"][-1]) and s["B_in_L"] == pytest.approx(1000.0 * z["B_in"][-1])
    u0 = np.load(os.path.join(d, "start.npz"))["u"]
    assert u0.tobytes() == case.initial_state(Model(strip9.StripMesh(case.make_mesh("F0"), 3), "loam", True, "inhouse", EPS,
                                                    slope=0.1, sheet_slope=0.1), 6.0).tobytes()


def test_k1h_the_control_has_no_fill_and_no_fill_readings(tmp_path):
    sm = strip9.StripMesh(ms.family("F", 0), 3)
    mod = Model(sm, "clay", False, "inhouse", EPS, slope=0.1, sheet_slope=0.1)
    assert not (mod.mat == 1).any() and not mod.fill.any()                   # K1 (h): no cell has the fill's material
    d = str(tmp_path / "control")
    s = strip9.run(d, "clay", PH, "F0", "inhouse", EPS, Settings(), n_units=3, kind="test", slope=0.1, sheet_slope=0.1,
                   features=False)
    assert json.load(open(os.path.join(d, "settings.json")))["features"] is False
    assert s["units"] == [{}, {}, {}]                                        # S_f, psi_b, t95 do not exist for a control
    assert s["worst_imbalance_L"]["domain"] < 1e-5 * s["rain_L"]


def test_the_defaults_reproduce_the_strip_run(tmp_path):
    """The built run at its defaults equals the run with every new input given at its default, in every saved array."""
    a, b = str(tmp_path / "a"), str(tmp_path / "b")
    strip9.run(a, "loam", PH, "F0", "inhouse", EPS, Settings(), n_units=3, kind="test", slope=0.1, sheet_slope=0.1)
    strip9.run(b, "loam", PH, "F0", "inhouse", EPS, Settings(), n_units=3, kind="test", slope=0.1, sheet_slope=0.1,
               anchor="today", z_table=case.Z_WT, open_end=False, features=True)
    for f in ("series.npz", "last_accepted.npz", "state_rec.npz", "start.npz"):
        za, zb = np.load(os.path.join(a, f)), np.load(os.path.join(b, f))
        assert all(np.array_equal(za[k], zb[k]) for k in za.files)


def test_the_command_line(tmp_path, monkeypatch):
    seen = []
    monkeypatch.setattr(strip9, "run", lambda *a, **k: seen.append((a, k)))
    strip9.main([str(tmp_path / "o"), "--soil", "clay", "--unit-mesh", "F1", "--n-units", "36", "--slope", "0.1",
                 "--sheet-slope", "0.1", "--anchor", "last_nine", "--z-table", "0.15", "--open-end", "--no-features",
                 "--dt-max", "0.00125", "--kind", "read"])
    a, k = seen[0]
    assert k["n_units"] == 36 and k["anchor"] == "last_nine" and k["z_table"] == 0.15 and k["open_end"] is True
    assert k["features"] is False and a[6].dt_max == 0.00125 and k["kind"] == "read"
    seen.clear()
    strip9.main([str(tmp_path / "p"), "--soil", "loam", "--unit-mesh", "F0", "--open-end-H", "-0.25"])
    a, k = seen[0]
    assert k["open_end_H"] == -0.25 and k["anchor"] == "today" and k["features"] is True and a[6].dt_max == Settings().dt_max


@pytest.mark.parametrize("open_end,features", [(False, True), (True, True), (False, False)])
def test_the_site_totals_close_and_the_per_unit_change_sums(tmp_path, open_end, features):
    """§4's site totals in the summary: rain, the outflow Q, the change of subsurface water (the strip's stor) and of surface
    water, with the open end B_out, B_in and B; per unit the change of subsurface water; with features the sums over units
    of F and C + I at the last reading (exchange totals, not parts of the rain)."""
    d = str(tmp_path / "site")
    s = strip9.run(d, "loam", PH, "F0", "inhouse", EPS, Settings(), n_units=3, kind="test", slope=0.1, sheet_slope=0.1,
                   anchor="last_nine", open_end=open_end, features=features)
    t = s["site"]
    assert t["rain_L"] == pytest.approx(s["rain_L"]) and t["Q_L"] == pytest.approx(s["outlet_L"])
    assert t["B_L"] == pytest.approx(t["B_out_L"] - t["B_in_L"]) and (t["B_out_L"] > 0) == open_end
    gap = t["rain_L"] - t["Q_L"] - t["B_L"] - t["dW_L"] - t["dSurf_L"]
    assert abs(gap) <= s["worst_imbalance_L"]["domain"] + 1e-9
    assert len(t["dW_unit_L"]) == 3 and sum(t["dW_unit_L"]) == pytest.approx(t["dW_L"], rel=1e-12, abs=1e-12)
    z = np.load(os.path.join(d, "series.npz"))
    u0 = np.load(os.path.join(d, "start.npz"))["u"]
    sm = strip9.StripMesh(case.make_mesh("F0"), 3)
    mod = Model(sm, "loam", features, "inhouse", EPS, slope=0.1, sheet_slope=0.1)
    st0 = strip9.StripMeters(mod, sm, u0).st0
    assert np.allclose(t["dW_unit_L"], 1000.0 * (z["stor"][-1] - st0["stor"]), rtol=1e-12, atol=1e-12)
    if features:
        last = s["readings"]["rec"]
        assert t["F_sum_L"] == pytest.approx(sum(last["F"])) and t["CI_sum_L"] == pytest.approx(sum(last["CI"]))
    else:
        assert "F_sum_L" not in t and "CI_sum_L" not in t


@pytest.fixture(scope="module")
def frozen_strip(tmp_path_factory):
    src = subprocess.run(["git", "show", "fa1e52a:./strip9.py"], cwd=HERE, capture_output=True, text=True, check=True).stdout
    path = str(tmp_path_factory.mktemp("frozen") / "strip9_fa1e52a.py")
    open(path, "w").write(src)
    spec = importlib.util.spec_from_file_location("strip9_fa1e52a", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.mark.parametrize("S", [0.0, 0.10])
def test_k1a_in_small_the_built_strip_reproduces_fa1e52a_s_by_the_identity_contract(tmp_path, frozen_strip, S):
    """K1 (a) on a small case: fa1e52a's strip9.run against the built one at the defaults, read by 68de303 §9.3 (a)'s
    contract (verify_chain/compare.identity, the archived run as the reference: every state, step, series array, reading
    and summary value; fields only the new run has are allowed at the top level of the summary and in the series)."""
    sys.path.insert(0, os.path.join(HERE, "verify_chain"))
    import compare
    a, b = str(tmp_path / "old"), str(tmp_path / "new")
    kw = dict(n_units=3, kind="test", slope=S, sheet_slope=S or 0.02)
    frozen_strip.run(a, "loam", PH, "F0", "inhouse", EPS, Settings(), **kw)
    strip9.run(b, "loam", PH, "F0", "inhouse", EPS, Settings(), **kw)
    r = compare.identity(b, a)
    assert r["identical"], {k: v for k, v in r.items() if isinstance(v, dict) and not v.get("equal", True)}
