"""The reader (read_case.py) on made-up files: parsing, the readings' definitions, the gates, the confirmations, and that
a smoke report holds no outflow or reading."""
import json
import os

import numpy as np
import pytest

import chain_read
import made_up as mu
import read_case as rc
import spec as sp

L = 1000.0
NM = sp.NM


def test_load_obs_reads_names_and_values(tmp_path):
    p = str(tmp_path / "obs.dat")
    mu.write_obs(p, dict(rain=[0.0, 1.5, 2.0, np.nan], outlet=[0.0, 3.0, 4.0, 5.0]))
    o = rc.load_obs(p)
    np.testing.assert_array_equal(o["time"], mu.TIMES)
    np.testing.assert_array_equal(o["outlet"], [0.0, 3.0, 4.0, 5.0])
    assert np.isnan(o["rain"][3])


@pytest.mark.parametrize("bad", ["short row", "twice", "no rows"])
def test_load_obs_refuses(tmp_path, bad):
    p = tmp_path / "obs.dat"
    head = '"time [s]" "a" "b"\n' if bad != "twice" else '"time [s]" "a" "a"\n'
    body = {"short row": "0.0 1.0\n", "twice": "0.0 1.0 2.0\n", "no rows": ""}[bad]
    p.write_text("# x\n" + head + body)
    with pytest.raises(ValueError):
        rc.load_obs(str(p))


def _readings_case():
    """Two units, known increments [mol] in the three steps."""
    s = sp.Spec("loam", level=0, n_units=2)
    c = mu.columns(s)
    step = lambda a, b, d: np.array([0.0, a, b, d]) * NM / L            # noqa: E731  (given in L)
    for k in range(2):
        m = k + 1
        c[f"top_fill_{k}"][:] = -step(1.0 * m, 2.0 * m, 3.0 * m)        # soil to surface is positive
        c[f"top_unit_{k}"][:] = -step(11.0 * m, 22.0 * m, 33.0 * m)
        c[f"wall_in_{k}"][:] = step(0.1, 0.2, 0.3)
        c[f"base_in_{k}"][:] = step(0.01, 0.02, 0.03)
        c[f"wall_out_{k}"][:] = step(0.5, 0.0, 0.0)
        c[f"base_out_{k}"][:] = step(0.0, 0.7, 0.9)
    c["pass_1"][:] = step(4.0, 5.0, 6.0)
    c["outlet"][:] = step(10.0, 70.0, 20.0)
    th = sp.FILL["theta_s"]
    c["sat_fill_0"][:] = np.array([0.0, 14.285, 57.14, 40.0]) / L / th      # crosses 28.57 L between steps 1 and 2
    c["sat_fill_1"][:] = np.array([20.0, 1.0, 2.0, 3.0]) / L / th           # never crosses; its largest is the start's
    rhog = sp.RHO * sp.G
    half = sp.psi_half(s)
    psi = np.array([9.0, 0.1, 0.3, 0.2])                                    # the start's is the largest and is left out
    for k in range(2):
        c[f"psi_a_{k}"][:] = sp.PATM + rhog * (psi - half - 0.01)
        c[f"psi_b_{k}"][:] = sp.PATM + rhog * (psi - half + 0.01)
    return s, dict(time=np.array(mu.TIMES), **c)


def test_readings_are_the_in_house_definitions():
    s, o = _readings_case()
    units = rc.unit_readings(s, o)
    for k, q in enumerate(units):
        m = k + 1
        want = {"C@storm": 3.0 * m, "C@end": 6.0 * m, "I@storm": 30.0 * m, "I@end": 60.0 * m,
                "Xin@storm": 0.33, "Xin@end": 0.66, "Xout@storm": 1.2, "Xout@end": 2.1}
        want.update({f"F@{t}": want[f"C@{t}"] + want[f"Xin@{t}"] for t in ("storm", "end")})
        want.update({f"CI@{t}": want[f"C@{t}"] + want[f"I@{t}"] for t in ("storm", "end")})
        want.update({f"Xnet@{t}": want[f"Xout@{t}"] - want[f"Xin@{t}"] for t in ("storm", "end")})
        want.update({"passed_on@storm": 9.0 if k == 0 else 80.0, "passed_on@end": 15.0 if k == 0 else 100.0})
        for key, v in want.items():
            assert q[key] == pytest.approx(v, rel=1e-11), key
        assert q["psi_b_max"] == pytest.approx(0.3, rel=1e-9)
    assert units[0]["Sf_max"] == pytest.approx(57.14, rel=1e-11) and units[1]["Sf_max"] == pytest.approx(20.0, rel=1e-11)
    t = np.array(mu.TIMES) / 86400.0
    assert units[0]["t95"] == pytest.approx(t[1] + (28.57 - 14.285) / (57.14 - 14.285) * (t[2] - t[1]), rel=1e-9)
    assert units[1]["t95"] is None
    assert set(units[0]) == {f"{k}@{t}" for k in ("C", "I", "CI", "Xin", "F", "Xout", "Xnet", "passed_on")
                             for t in ("storm", "end")} | {"Sf_max", "psi_b_max", "t95"}


def test_control_has_no_fill_readings():
    s = sp.Spec("loam", level=0, n_units=2, features=False)
    o = dict(time=np.array(mu.TIMES), **mu.columns(s))
    units = rc.unit_readings(s, o)
    assert "Sf_max" not in units[0] and units[0]["Xin@end"] == 0.0 and units[0]["Xout@end"] == 0.0


def test_end_readings_go_through_the_in_house_function():
    s, o = _readings_case()
    got = rc.end_readings(o, ref_final_L=100.0)
    t = np.array(mu.TIMES[1:]) / 86400.0
    want = chain_read.end_quantities(t, np.array([10.0, 70.0, 20.0]) / L, np.diff(np.array(mu.TIMES)) / 86400.0,
                                     {"storm": 0.6, "end": 0.9}, 100.0)
    for k, v in want.items():
        assert got[k] == pytest.approx(v, rel=1e-11), k
    assert got["outlet@storm"] == pytest.approx(80.0) and got["t10"] == pytest.approx(t[0])


def test_a_missing_reading_time_is_refused():
    s, o = _readings_case()
    o = {k: v[[0, 1, 3]] for k, v in o.items()}
    with pytest.raises(ValueError, match="51840"):
        rc.unit_readings(s, o)


@pytest.mark.parametrize("soil,level,water_L", [("loam", 0, 7116.981), ("loam", 1, 7107.373), ("clay", 0, 10502.803)])
def test_in_house_start_water(soil, level, water_L):
    assert rc.inhouse_start_water_m3(sp.Spec(soil, level=level)) * L == pytest.approx(water_L, abs=6e-4)


def _gate_case(**kw):
    s = sp.Spec("loam", level=0, n_units=2, **kw)
    start = rc.inhouse_start_water_m3(s)
    return s, dict(time=np.array(mu.TIMES), **mu.closed_books(s, start)), start


def test_gates_pass_on_closed_books():
    for kw in (dict(), dict(features=False)):
        s, o, start = _gate_case(**kw)
        g = rc.gates(s, o, start, dict(rc=0, capped=False))
        assert set(g) == {"completed", "start_water", "start_surface_water", "rain", "books", "series"}
        assert all(v["ok"] for v in g.values()), g


def test_books_count_the_surface_water():
    s, o, _start = _gate_case()
    pond = np.array([0.0, 0.01, 0.02, 0.005])                              # [m^3], taken out of the soil
    o["swc_total"] = pond * NM
    o["wc_total"] = o["wc_total"] - pond * NM
    g = rc.gates(s, o, o["wc_total"][0] / NM, dict(rc=0, capped=False))
    assert g["books"]["ok"] and abs(g["books"]["imbalance_L"]) < 1e-6, g["books"]
    assert rc.site_totals(o)["dSurf_L"] == pytest.approx(5.0)


@pytest.mark.parametrize("gate,spoil", [
    ("start_water", lambda o: o["wc_total"].__setitem__(slice(None), o["wc_total"] * (1 + 2e-5))),
    ("start_surface_water", lambda o: o["swc_total"].__setitem__(slice(None), o["swc_total"] + 1e-8 * NM)),
    ("rain", lambda o: o["rain"].__setitem__(1, o["rain"][1] * (1 + 4e-6))),
    ("books", lambda o: o["wc_total"].__setitem__(3, o["wc_total"][3] + 2e-3 * 0.6 * NM)),
    ("series", lambda o: o["n_walls_1"].__setitem__(0, o["n_walls_1"][0] - 1)),
    ("series", lambda o: o["n_outlet"].__setitem__(3, 2.0)),
    ("series", lambda o: o["n_soil_0"].__setitem__(2, o["n_soil_0"][2] - 1)),          # a middle row
    ("series", lambda o: o["psi_a_0"].__setitem__(2, np.nan)),
    ("series", lambda o: o["top_unit_1"].__setitem__(1, np.inf)),
    ("series", lambda o: o["time"].__setitem__(2, o["time"][1])),
    ("completed", lambda o: o["time"].__setitem__(3, 70000.0))])
def test_each_gate_fails_on_its_own_fault(gate, spoil):
    s, o, start = _gate_case()
    spoil(o)
    g = rc.gates(s, o, start, dict(rc=0, capped=False))
    assert not g[gate]["ok"], g[gate]
    others = [k for k in g if k not in (gate, "books") and not g[k]["ok"]]
    assert not others, others


@pytest.mark.parametrize("done", [dict(rc=1, capped=False), dict(rc=124, capped=True), None])
def test_completed_needs_a_clean_end(done):
    s, o, start = _gate_case()
    assert not rc.gates(s, o, start, done)["completed"]["ok"]


def test_the_series_gate_names_columns_and_rows_and_no_value():
    s, o, start = _gate_case()
    o["outlet"][2] = np.nan
    o["n_outlet"][1:3] = 2.0
    o["time"][2] = o["time"][1]
    g = rc.gates(s, o, start, dict(rc=0, capped=False))["series"]
    assert g == dict(ok=False, rows=4, columns=len(o), not_finite=["outlet"], not_finite_rows=1,
                     time_not_increasing=1, wrong_counts=dict(n_outlet=[2, 1]), counts=len(sp.expected_counts(s)))


def test_confirmations_read_area_and_slope():
    s, o, _start = _gate_case()
    c = rc.confirmations(s, o)
    assert c["area_from_rain_m2"] == pytest.approx(sp.C * 2, rel=1e-9)
    assert c["area_surf_m2"] == pytest.approx(sp.C * 2, rel=1e-11)
    assert c["slope_from_flux"]["median"] == pytest.approx(sp.S / sp.C, rel=1e-9)
    assert c["slope_magnitude"]["mean"] == pytest.approx(sp.S / sp.C, rel=1e-11)
    assert c["slope_from_flux"]["rows"] == 3 and c["tan_theta"] == pytest.approx(0.100503781525921)


def _flat_keys(x, pre=""):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from _flat_keys(v, f"{pre}/{k}")
    else:
        yield pre


def test_smoke_report_holds_no_outflow_and_no_reading(tmp_path):
    s, o, _start = _gate_case()
    cols = {k: v for k, v in o.items() if k != "time"}
    d = mu.write_run(str(tmp_path / "run"), s, cols)
    out = str(tmp_path / "smoke.json")
    rc.main([d, out, "--smoke"])
    r = json.load(open(out))
    assert set(r) == {"mode", "run", "spec", "cost", "gates", "all_gates_ok", "residuals", "confirmations", "files"}
    assert r["all_gates_ok"] and r["mode"] == "smoke"
    assert r["cost"]["accepted"] == 3 and r["cost"]["advance_calls"] == 5 and r["cost"]["failure_lines"] == 2
    assert r["cost"]["wall_s"] == 12.0
    for key in _flat_keys({k: v for k, v in r.items() if k != "spec"}):      # spec holds n_units
        assert not any(w in key.lower() for w in ("outlet", "passed", "q_l", "dw_l", "readings", "units", "final")), key
    q = float(np.sum(o["outlet"]) / NM)

    def numbers(x):
        if isinstance(x, dict):
            x = list(x.values())
        if isinstance(x, list):
            for v in x:
                yield from numbers(v)
        elif isinstance(x, float):
            yield x

    assert not any(abs(v - m * q) < 1e-6 * m * q for v in numbers(r) for m in (1.0, 1000.0))


def test_report_is_never_written_over(tmp_path):
    s, o, _start = _gate_case()
    d = mu.write_run(str(tmp_path / "run"), s, {k: v for k, v in o.items() if k != "time"})
    out = tmp_path / "r.json"
    out.write_text("{}")
    with pytest.raises(SystemExit):
        rc.main([d, str(out), "--smoke"])
    assert out.read_text() == "{}"


def _comparator(d, s, **over):
    """A made-up in-house strip archive in strip9's layout."""
    os.makedirs(d)
    n = s.n_units
    st = dict(soil=s.soil, n_units=n, slope=0.1, sheet_slope=0.1, features=s.features, x0=9.0 - n, z_table=0.35,
              phases=[list(p) for p in sp.STORM], unit_mesh="F0")
    st.update(over)
    json.dump(st, open(os.path.join(d, "settings.json"), "w"))
    keys = ("C", "I", "CI", "Xin", "F", "Xout", "Xnet", "passed_on")
    readings = {name: dict({k: [1.0] * n for k in keys}, t=t) for name, t in (("storm", 0.6), ("rec", 0.9))}
    units = [dict(Sf_max=1.0, psi_b_max=1.0, t95=None) if s.features else {} for _ in range(n)]
    json.dump(dict(readings=readings, units=units, site=dict(rain_L=600.0, Q_L=100.0, dW_L=499.0, dSurf_L=1.0)),
              open(os.path.join(d, "summary.json"), "w"))
    np.savez(os.path.join(d, "series.npz"), t=[0.6, 0.9], dt=[0.6, 0.3], outlet_step=[0.08, 0.02])
    return d


def test_full_report_has_the_differences(tmp_path):
    s, o, _start = _gate_case()
    cols = {k: v for k, v in o.items() if k != "time"}
    d = mu.write_run(str(tmp_path / "run"), s, cols)
    ref = _comparator(str(tmp_path / "ref"), s)
    out = str(tmp_path / "full.json")
    rc.main([d, out, "--comparator", ref])
    r = json.load(open(out))
    q = float(np.sum(o["outlet"]) / NM) * L
    assert r["ats"]["site"]["Q_L"] == pytest.approx(q) and r["comparator"]["site"]["Q_L"] == 100.0
    assert r["differences"]["site"]["Q_L"] == pytest.approx(q - 100.0)
    assert r["differences"]["units"][0]["C@end"] == pytest.approx(r["ats"]["units"][0]["C@end"] - 1.0)
    assert r["differences"]["units"][0]["t95"] is None
    assert r["comparator"]["end"]["outlet@storm"] == pytest.approx(80.0)
    assert set(r["differences"]["end"]) == set(r["ats"]["end"])
    assert r["files"]["comparator/summary.json"] and "marks" not in r


@pytest.mark.parametrize("over", [dict(soil="clay"), dict(n_units=9), dict(slope=0.0), dict(sheet_slope=0.05),
                                  dict(features=False), dict(x0=0.0), dict(z_table=0.4), dict(phases=[["storm", 0.5, 0.6]])])
def test_a_comparator_of_another_case_is_refused(tmp_path, over):
    s = sp.Spec("loam", level=0, n_units=2)
    ref = _comparator(str(tmp_path / "ref"), s, **over)
    with pytest.raises(ValueError):
        rc.load_comparator(ref, s)


def _ats_readings():
    s, o, _start = _gate_case()
    return s, dict(site=rc.site_totals(o), units=rc.unit_readings(s, o), end=rc.end_readings(o, 100.0))


def test_the_readings_gate_takes_a_crossing_that_is_not_reached():
    s, ats = _ats_readings()
    assert ats["end"]["t90"] is None and ats["units"][0]["t95"] is None
    g = rc.readings_gate(s, ats)
    assert g["ok"] and g["missing"] == [] and g["not_finite"] == []
    assert g["number"] == 4 + 7 + 2 * (16 + 3)
    assert set(g["not_reached"]) >= {"end t90", "unit 0 t95", "unit 1 t95"}


def test_a_control_has_no_fill_readings_to_miss():
    s = sp.Spec("loam", level=0, n_units=2, features=False)
    o = dict(time=np.array(mu.TIMES), **mu.columns(s))
    g = rc.readings_gate(s, dict(site=rc.site_totals(o), units=rc.unit_readings(s, o), end=rc.end_readings(o, 100.0)))
    assert g["ok"] and g["number"] == 4 + 7 + 2 * 16, g


@pytest.mark.parametrize("field,name,spoil", [
    ("missing", "unit 1 I@end", lambda a: a["units"][1].pop("I@end")),
    ("missing", "unit 0 t95", lambda a: a["units"][0].pop("t95")),
    ("missing", "end t10", lambda a: a["end"].pop("t10")),
    ("missing", "unit 1", lambda a: a["units"].pop()),
    ("not_finite", "end peak", lambda a: a["end"].__setitem__("peak", None)),
    ("not_finite", "unit 0 Sf_max", lambda a: a["units"][0].__setitem__("Sf_max", float("nan"))),
    ("not_finite", "site Q_L", lambda a: a["site"].__setitem__("Q_L", float("inf"))),
    ("not_finite", "end t50", lambda a: a["end"].__setitem__("t50", float("nan")))])
def test_the_readings_gate_fails_on_a_missing_or_non_finite_reading(field, name, spoil):
    s, ats = _ats_readings()
    spoil(ats)
    g = rc.readings_gate(s, ats)
    assert not g["ok"] and g[field] == [name], g


def _full(tmp_path, s, o):
    cols = {k: v for k, v in o.items() if k != "time"}
    d = mu.write_run(str(tmp_path / "run"), s, cols, times=list(o["time"]))
    ref = _comparator(str(tmp_path / "ref"), s)
    out = str(tmp_path / "full.json")
    rc.main([d, out, "--comparator", ref])
    return json.load(open(out))


def test_the_full_report_counts_the_readings_gate(tmp_path):
    s, o, _start = _gate_case()
    r = _full(tmp_path, s, o)
    assert r["gates"]["readings"]["ok"] and r["all_gates_ok"]


def test_a_non_finite_reading_fails_the_full_report(tmp_path):
    s, o, _start = _gate_case()
    o["sat_fill_1"][2] = np.nan
    r = _full(tmp_path, s, o)
    assert not r["gates"]["readings"]["ok"] and r["gates"]["readings"]["not_finite"] == ["unit 1 Sf_max"]
    assert not r["all_gates_ok"]


def test_a_run_that_stops_early_is_reported_without_readings(tmp_path):
    s, o, _start = _gate_case()
    r = _full(tmp_path, s, {k: v[:3] for k, v in o.items()})
    assert not r["gates"]["completed"]["ok"] and not r["gates"]["readings"]["ok"] and not r["all_gates_ok"]
    assert "77760" in r["gates"]["readings"]["error"]
    assert not {"ats", "comparator", "differences"} & set(r)
