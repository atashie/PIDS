"""J1's checker for the sloped test (registration 68de303 §4 J1; build addendum §9), written before the checker: the rules
with §9's tolerances on constructed values, and each constructed run end to end on F0 with short durations (kind test)."""
import json
import os
import sys

import numpy as np
import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "verify_slope"))
import check as ck  # noqa: E402
import slope_verify as sv  # noqa: E402

import case  # noqa: E402

SHORT = [("r1", 0.0, 0.01), ("r2", 0.0, 0.01)]


def test_the_tolerances_are_those_of_section_9_and_of_amendment_1():
    """§9.3 as first registered; §11 (902b349) changes two: J0 of the no-input runs with flow, (f) and (g), to 1e-3 L/m,
    and (g)'s floor to 1e-5 m. Everything else, (d)'s J0 included, is the same in both."""
    t, a = ck.TOL_REGISTERED, ck.TOL_AMENDED
    for x in (t, a):
        assert (x["rest_dp_m"], x["rest_flow_L"], x["j0_abs_L_per_m"]) == (1e-9, 1e-8, 1e-6)
        assert (x["mirror_dp_m"], x["mirror_vol_L"], x["relax_final_m"]) == (1e-6, 1e-6, 1e-3)
    assert (t["j0_abs_flow_L"], t["relax_floor_m"]) == (1e-6, 1e-6)
    assert (a["j0_abs_flow_L"], a["relax_floor_m"]) == (1e-3, 1e-5)
    assert {k for k in t if t[k] != a[k]} == {"j0_abs_flow_L", "relax_floor_m"}


def test_the_relaxation_rule_under_both_floors():
    clay = [0.098, 0.078, 0.0395, 0.00495, 3.67e-5, 2.014e-6, 2.014e-6]      # J1's measured ranges (clay F1)
    assert not ck.relax_verdict(clay, ck.TOL_REGISTERED)["ok"] and ck.relax_verdict(clay, ck.TOL_AMENDED)["ok"]


def test_the_relaxation_rule():
    ok = ck.relax_verdict([0.1, 0.05, 0.01, 1e-4, 2e-7, 3e-7, 1e-7])
    assert ok["ok"]                                                      # under the floor, a change within it is noise
    assert not ck.relax_verdict([0.1, 0.05, 0.06, 1e-4])["ok"]           # a rise above the floor
    assert not ck.relax_verdict([0.1, 0.05, 0.05, 1e-4])["ok"]           # no fall above the floor
    assert not ck.relax_verdict([0.1, 1e-7, 2e-6, 1e-7])["ok"]           # out of the floor again
    assert not ck.relax_verdict([0.1, 0.05, 0.01, 2e-3])["ok"]           # ends over 1e-3 m


def test_the_mirror_flip():
    u = np.arange(6.0)                                                   # nz = 2, nx = 3
    assert list(ck.flip_cells(u, 3, 2)) == [2.0, 1.0, 0.0, 5.0, 4.0, 3.0]


def test_a_rest_run_passes_and_a_moved_state_fails(tmp_path):
    for what, x0 in (("unit", 0.0), ("unit", 8.0), ("strip3", 0.0)):
        d = str(tmp_path / f"{what}{x0:g}")
        sv.rest_run(d, what, "loam", "F0", x0, kind="test", phases=SHORT)
        r = ck.check_rest(d)
        assert r["ok"], r
        assert r["dp_max_m"] <= 1e-12 and r["flow_max_L"] <= 1e-8
    z = np.load(os.path.join(d, "state_r2.npz"))
    case.save_atomic(os.path.join(d, "state_r2.npz"), u=z["u"] + 1e-8, t=z["t"])
    assert not ck.check_rest(d)["ok"]


def test_a_mirror_run_passes_and_a_moved_state_fails(tmp_path):
    d = str(tmp_path / "m")
    sv.mirror_run(d, "loam", "F0", kind="test", phases=[("m1", 0.0, 0.01), ("m2", 0.0, 0.01)])
    r = ck.check_mirror(d)
    assert r["ok"], r
    assert r["dp_max_m"] <= 1e-9
    assert r["moved_m"] > 1e-6                                           # the runs move: the start is not at rest
    z = np.load(os.path.join(d, "minus", "state_m2.npz"))
    case.save_atomic(os.path.join(d, "minus", "state_m2.npz"), u=z["u"] + 1e-5, t=z["t"])
    assert not ck.check_mirror(d)["ok"]


def test_a_relaxation_run_is_read_from_its_own_samples(tmp_path):
    d = str(tmp_path / "x")
    sv.relax_run(d, "loam", "F0", kind="test", phases=[("t0.01", 0.0, 0.01), ("t0.03", 0.0, 0.02)])
    r = ck.check_relax(d)
    xc = case.make_mesh("F0").xc
    assert len(r["ranges_m"]) == 3 and r["ranges_m"][0] == pytest.approx(0.1 * (xc[-1] - xc[0]), rel=1e-12)
    assert r["ranges_m"][2] < r["ranges_m"][1] < r["ranges_m"][0] and r["j0_ok"]
    assert r["ok"] == ck.relax_verdict(r["ranges_m"])["ok"]


def test_the_settings_of_the_constructed_runs(tmp_path):
    d = str(tmp_path / "m")
    sv.mirror_run(d, "clay", "F0", kind="test", phases=[("m1", 0.0, 0.005)])
    a, b = (json.load(open(os.path.join(d, s, "settings.json"))) for s in ("plus", "minus"))
    assert (a["slope"], b["slope"], a["sheet_slope"], b["sheet_slope"]) == (0.1, -0.1, 0.1, 0.1)
    assert a["dx"] == b["dx"][::-1] and a["solver"]["dt_start"] == a["solver"]["dt_max"] == 0.0025


def test_phi_is_computed_from_the_mesh_s_coordinates():
    """The reviewer's change B: the checker's Phi = p + z sqrt(1 - S^2) - x S from the mesh's coordinates, its own
    expression; the parallel start likewise without the model's cos."""
    m = case.make_mesh("F0")
    z, x = np.repeat(m.zc, m.nx), np.tile(m.xc, m.nz)
    p = np.linspace(-1.0, 0.5, m.ncell)
    c = np.sqrt(1.0 - 0.01)
    assert np.array_equal(ck.phi_from_coordinates(p, "F0", 0.1), p + z * c - x * 0.1)
    from model import Model
    mod = Model(m, "loam", True, "inhouse", 5e-4, slope=0.1, sheet_slope=0.1)
    u = sv.parallel_start(mod, 2.85)
    mod.cos, mod.elev = 2.0, mod.elev + 1.0                            # corrupted: the start must not change
    assert sv.parallel_start(mod, 2.85).tobytes() == u.tobytes()
    assert np.allclose(u[:mod.nc], c * (2.85 - z), rtol=0, atol=1e-15) and np.allclose(u[mod.nc:], c * (2.85 - 3.0))


def test_the_balance_of_the_no_input_runs_with_flow_under_both_sets():
    s = {"worst_imbalance_L": {"unit": 1.45e-5, "fill": 2.27e-4}}             # J1's largest measured values
    assert not ck._j0_flow(s, ck.TOL_REGISTERED) and ck._j0_flow(s, ck.TOL_AMENDED)
    assert not ck._j0_flow({"worst_imbalance_L": {"unit": 2e-3, "fill": 0.0}}, ck.TOL_AMENDED)
