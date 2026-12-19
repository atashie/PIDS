"""The chain package's readers (registration 48e5bd2 §3, §4 H1): per-unit totals from a ParFlow archive and from in-house runs
in one form; the outlet's peak and crossing times against the comparator's final value; H1's criterion with missing
readings failing and t95's "not reached" as a value."""
import numpy as np
import pytest

import chain_read as cr


def _R(n_units=2, steps=4):
    """A synthetic archive in unitcell_read.read_run's form: per-step volumes [m^3 per m], states at step ends with the start."""
    dt = np.full(steps, 0.25)
    t = np.concatenate([[0.0], np.cumsum(dt)])
    one = np.ones((steps, n_units)) * 1e-3
    R = dict(t=t, dt=dt, phase_end=[("storm", 0.5, 2), ("rec", 1.0, 4)], n_units=n_units,
             C=one * 2, I=one, X_wall_out=one * 0.5, X_wall_in=one * 0.1, X_base_out=one * 0.2, X_base_in=one * 0.05,
             X_net=one * 0.55, M_surf=np.ones((steps, n_units + 1)) * 4e-3, Q=np.array([0.0, 1e-3, 2e-3, 1e-3]),
             S_f=np.linspace(0.02, 0.03, steps + 1)[:, None] * np.ones((1, n_units)), psi_b=np.zeros((steps + 1, n_units)) + 0.3)
    R["M_surf"][:, 0] = 0.0
    return R


def test_archive_quantities_per_unit():
    R = _R()
    q = cr.archive_units(R, kind="strip")
    assert len(q) == 2
    a = q[0]
    assert a["C@storm"] == pytest.approx(4.0) and a["C@end"] == pytest.approx(8.0)          # L/m: 2 steps x 2 L/m
    assert a["F@end"] == pytest.approx(8.0 + 4 * 0.15) and a["CI@end"] == pytest.approx(12.0)
    assert a["Xout@end"] == pytest.approx(4 * 0.7) and a["Xnet@end"] == pytest.approx(4 * 0.55)
    assert a["passed_on@end"] == pytest.approx(16.0)                 # the strip: plane u + 1
    assert a["Sf_max"] == pytest.approx(30.0) and a["psi_b_max"] == 0.3
    assert a["t95"] == pytest.approx(cr.first_time(R["t"], 1000 * R["S_f"][:, 0], 28.57))


def test_outlet_peak_and_times():
    t_end = np.array([0.25, 0.5, 0.75, 1.0])
    vol = np.array([0.0, 1e-3, 2e-3, 1e-3])                          # m^3 per m per step
    dt = np.full(4, 0.25)
    e = cr.end_quantities(t_end, vol, dt, phase_ends={"storm": 0.5, "end": 1.0}, ref_final_L=4.0)
    assert e["outlet@storm"] == pytest.approx(1.0) and e["outlet@end"] == pytest.approx(4.0)
    assert e["peak"] == pytest.approx(1000 * 2e-3 / 0.25)            # the largest mean rate over a step [L/d per m]
    assert e["t10"] == pytest.approx(0.25 + 0.25 * 0.4)              # 0.4 L/m of the 1 L/m step from 0.25 to 0.5
    assert e["t50"] == pytest.approx(0.5 + 0.25 * 0.5) and e["t90"] == pytest.approx(0.75 + 0.25 * 0.6)
    short = cr.end_quantities(t_end, vol, dt, phase_ends={"storm": 0.5, "end": 1.0}, ref_final_L=10.0)
    assert short["t90"] is None                                      # not reached: a required crossing that fails


def test_h1_criterion():
    ref = {"C@end": 100.0, "Sf_max": 30.0, "psi_b_max": 0.3, "t95": None, "x@end": 5.0}
    ok = cr.compare_h1({"C@end": 100.4, "Sf_max": 30.1, "psi_b_max": 0.3009, "t95": None, "x@end": 5.09}, ref)
    assert ok["ok"], ok
    bad = cr.compare_h1({"C@end": 100.6, "Sf_max": 30.0, "psi_b_max": 0.3, "t95": 0.4, "x@end": 5.0}, ref)
    assert not bad["rows"]["C@end"]["ok"] and not bad["rows"]["t95"]["ok"]          # 0.5 % exceeded; reached against not
    miss = cr.compare_h1({"C@end": 100.0, "Sf_max": 30.0, "psi_b_max": 0.3, "t95": None}, ref)
    assert not miss["ok"] and miss["rows"]["x@end"]["missing"]


def test_transfer_check_matches_ends_within_1e_12():
    src_t = np.array([0.1, 0.3, 0.6])
    src_vol = np.array([1e-3, 2e-3, 0.0])
    rec_t = np.array([0.05, 0.1 + 1e-16, 0.2, 0.3, 0.6])
    rec_app = np.array([0.5e-3, 1e-3, 2e-3, 3e-3, 3e-3])
    r = cr.transfer_check(src_t, src_vol, rec_t, rec_app)
    assert r["ok"] and r["missing_ends"] == 0 and r["worst_L"] < 1e-12
    r2 = cr.transfer_check(src_t, src_vol, rec_t, rec_app + 2e-5)
    assert not r2["ok"]                                              # 0.02 L/m over the limit of 0.01 L/m


def test_an_absent_t95_is_missing_not_unreached(tmp_path):
    """Codex's second read of the chain record (2026-12-19): an absent t95 field in a unit's summary is a missing reading, which
    fails its gate; only an explicit null is "not reached"."""
    import json
    import chain_gates as g
    readings = {"rec": dict(C=1.0, I=1.0, Xin=0.0, Xout=0.0, Xnet=0.0, Q=1.0)}
    for name, extra in (("absent", {}), ("null", {"t95": None})):
        d = tmp_path / name
        d.mkdir()
        (d / "summary.json").write_text(json.dumps(dict(readings=readings, Sf_max=30.0, psi_b_max=0.3, **extra)))
    absent, null = cr.unit_quantities(str(tmp_path / "absent")), cr.unit_quantities(str(tmp_path / "null"))
    assert "t95" not in absent and null["t95"] is None
    ref = dict(null)
    assert g._e("t95", absent.get("t95", "missing"), ref["t95"]) == float("inf")      # absent: fails
    assert g._e("t95", null["t95"], ref["t95"]) == 0.0                                # not reached on both sides: agrees
