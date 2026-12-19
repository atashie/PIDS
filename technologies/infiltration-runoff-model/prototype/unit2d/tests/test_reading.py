"""The trial's reading code (prototype/unit2d/reading/): G0's limits, the working mesh's naming, the totals set, G1b's value
choice, G4's rule, G2's F reference, and the two-storm record form. Synthetic inputs, and one short two-storm run.
(Written after the reading code, which produced the record's JSON files unchanged.)"""
import json
import os
import sys

import numpy as np
import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "reading"))
import read_g2  # noqa: E402
import read_n as rn  # noqa: E402
import read_n9_n11 as r911  # noqa: E402


def _summary(rain=300.0, runon=150.0, unit=0.1, fill=0.01, gap=0.001, outcome="completed", scale=1.0):
    rd = {k: 100.0 * scale for k in ("C", "I", "Xout", "Xin", "Xnet", "CI", "Q", "I_ch")}
    rd["bins"] = [1.0] * 16
    return dict(outcome=outcome, rain_L=rain, runon_L=runon, worst_imbalance_L=dict(unit=unit, fill=fill),
                worst_runon_gap_L=gap, readings=dict(storm=dict(rd), rec=dict(rd)), t95=0.3, psi_b_max=0.31, Sf_max=33.59)


def test_g0_limits():
    assert rn.g0(_summary())["ok"]
    assert not rn.g0(_summary(unit=0.46))["ok"]                      # over 0.1 % of 450 L/m
    assert not rn.g0(_summary(fill=0.46))["ok"]
    assert not rn.g0(_summary(gap=0.011))["ok"]                      # the run-on over 0.01 L/m


def test_W_is_the_coarsest_level_that_qualifies_for_all():
    assert rn.coarsest_all([dict(qualifies_from=0), dict(qualifies_from=1)]) == 1
    assert rn.coarsest_all([dict(qualifies_from=0), dict(qualifies_from=None)]) is None


def test_the_totals_set_and_F():
    names = rn.totals_names("unit")
    assert {"CI@end", "Q@end", "F@end", "Xout@end", "t95", "psi_b_max", "Sf_max"} <= set(names)
    assert not ({"C@end", "I@end", "Xnet@end"} & set(names))
    assert rn.totals_names("unit0") == rn.g1_names("unit0")
    q = rn.quantities(_summary(), "unit")
    assert q["F@end"] == 200.0                                       # C + gross X in


def test_g1b_takes_G_estimate_or_settled_G2_else_fails():
    mark = 1.0
    read_f = {"q": dict(levels=[10.0, 10.5, 10.6, 10.62], mark=mark, estimate=10.63)}
    ok = rn.g1b(read_f, {"q": [10.0, 10.4, 10.5]}, 2)["q"]           # shrinking: a provisional estimate
    assert ok["ok"] and ok["g_how"] == "G provisional estimate"
    settled = rn.g1b(read_f, {"q": [10.0, 10.1, 10.05]}, 2)["q"]     # turns, changes shrink: settled at G0, G2's value
    assert settled["ok"] and settled["g_how"] == "G settled at G0: G2's value" and settled["g"] == 10.05
    turn = rn.g1b(read_f, {"q": [10.0, 10.05, 9.9]}, 2)["q"]         # turns and the changes grow: no value
    assert not turn["ok"] and turn["why"] == "no G value"
    grow = rn.g1b(read_f, {"q": [10.0, 10.1, 10.3]}, 2)["q"]         # one sign, changes grow: no value
    assert not grow["ok"] and grow["why"] == "no G value"


def test_g4_rule_on_the_record_s_N5_numbers(tmp_path, monkeypatch):
    """The reviewer's check: N5 at F2, I at the end 38.3755, 38.3561, 38.3345 fails (d1 -0.0194, d2 -0.0216, rho 1.11, a tenth
    of the mark 0.0192); a shrinking pair passes."""
    monkeypatch.setattr(r911, "N", str(tmp_path))
    first = {"rows": {r: {"g1": {"I@end": {}}} for r in ("N1", "N2", "N5", "N6")}}
    vals = {"": 38.3755, "_eps2.5e-4": 38.3561, "_eps1.25e-4": 38.3345}
    for row in ("N1", "N2", "N5", "N6"):
        for lv in ("F2", "F3"):
            for suf, v in vals.items():
                d = tmp_path / (rn.tag(row, lv) + suf)
                d.mkdir()
                s = _summary()
                for ph in ("storm", "rec"):
                    s["readings"][ph]["I"] = v if row == "N5" and lv == "F2" else {"": 40.0, "_eps2.5e-4": 39.99, "_eps1.25e-4": 39.985}[suf]
                (d / "summary.json").write_text(json.dumps(s))
    res = r911.g4(first, "F2")
    q = res["N5@F2"]["quantities"]["I@end"]
    assert not q["ok"] and q["rho"] == pytest.approx(1.11, abs=0.01) and q["mark"] == pytest.approx(0.192, abs=1e-3)
    assert res["N1@F2"]["quantities"]["I@end"]["ok"]                 # d 0.01 then 0.005: both under a tenth of 0.2


def test_g2_reference_for_F_is_the_rule_s_estimate():
    """§9.12 item 2: F's reference is the rule's estimate from the series, even where the series reads settled."""
    vals = [148.7227, 153.5848, 155.4824, 156.2758]                  # the record's unfed F series (C + Xout - Xnet)
    series = {"C@end": dict(values=vals), "Xout@end": dict(values=[0.0] * 4), "Xnet@end": dict(values=[0.0] * 4)}
    r = read_g2.parflow_ref(series, "F@end")
    assert r["ref"] == pytest.approx(156.8459, abs=1e-3)


def test_two_storm_record_form(tmp_path, monkeypatch):
    """The record's array form from a short two-storm run: states at every step boundary with the start, per-step X parts that
    sum to the cumulative ones, and phase ends that index the steps."""
    import case
    import two_storm
    from solver import Settings
    out = tmp_path / rn.tag("N4", "F0")
    st = Settings()
    ph = [("s1", 0.5, 0.02), ("gap", 0.0, 0.01), ("s2", 0.5, 0.02), ("rec", 0.0, 0.01)]
    case.run(str(out), "loam", "unit", "two", True, "F0", "inhouse", 5e-4, st, phases_override=ph, kind="test")
    monkeypatch.setattr(two_storm, "N", str(tmp_path))
    R, summ = two_storm.record_form("N4", "F0")
    n = summ["accepted"]
    assert R["S_f"].shape == (n + 1, 1) and R["psi_b"].shape == (n + 1, 1) and R["dt"].shape == (n,)
    assert R["X_wall_out"][:, 0].sum() * 1000 == pytest.approx(summ["readings"]["rec"]["Xwall_out"], rel=1e-9)
    ends = [i for _n, _t, i in R["phase_end"]]
    assert ends[-1] == n and all(a < b for a, b in zip(ends[:-1], ends[1:]))
    assert R["t"][ends[0]] == pytest.approx(0.02, abs=1e-12)
    assert R["psi_b"][0, 0] == pytest.approx(0.35 - 2.6875, abs=1e-12)  # the start: hydrostatic at the fill's base


# ---- Codex's record read, finding 4 (2026-12-18): the readers follow the gate text ------------------------------------------
def test_g0_needs_the_fill_imbalance_where_there_is_a_fill():
    s = _summary()
    del s["worst_imbalance_L"]["fill"]
    assert not rn.g0(s, "unit")["ok"]
    assert rn.g0(s, "unit0")["ok"]                                   # no fill: no fill balance


def test_floors_need_both_runs_and_strictly_under_a_quarter(tmp_path, monkeypatch):
    monkeypatch.setattr(r911, "N", str(tmp_path))
    first = {"rows": {r: {"g1": {"I@end": {"mark": 1.0}}} for r in r911.FLOOR_ROWS}}

    def put(name, v):
        d = tmp_path / name
        d.mkdir()
        s = _summary()
        for ph in ("storm", "rec"):
            s["readings"][ph]["I"] = v
        (d / "summary.json").write_text(json.dumps(s))
    for row in r911.FLOOR_ROWS:
        put(rn.tag(row, "F2"), 10.0)
        put(rn.tag(row, "F2") + "_dt0.5", 10.1)
        if row != "N2":
            put(rn.tag(row, "F2") + "_tol1e-9", 10.25 if row == "N3" else 10.0)   # N3: exactly a quarter of the mark
    for row in ("N1", "N5"):
        put(rn.tag(row, "F3"), 10.0)
        put(rn.tag(row, "F3") + "_dt0.5", 10.0)
        put(rn.tag(row, "F3") + "_tol1e-9", 10.0)
    res = r911.floors(first, "F2")
    assert res["N1@F2"]["all_ok"]
    assert not res["N2@F2"]["all_ok"] and "both" in res["N2@F2"]["quantities"]["I@end"]["why"]   # the tighter run is missing
    assert not res["N3@F2"]["all_ok"]                                # a quarter is not under a quarter


def test_g1b_reads_G_with_its_own_mark():
    """G's self-reading uses G's own finest-level mark; the comparison uses F's mark."""
    read_f = {"q": dict(levels=[9.6, 9.8, 9.9, 10.0], mark=0.5, estimate=10.1)}     # F's mark 0.5
    r = rn.g1b(read_f, {"q": [100.0, 101.0, 100.8]}, 2)["q"]         # G's own mark 2.016: settled at G0
    assert r["g_how"] == "G settled at G0: G2's value" and not r["ok"] and r["mark"] == 0.5


def test_g2_without_an_F_estimate_is_reference_not_established():
    series = {"C@end": dict(values=[1.0, 2.0, 1.5, 3.0]), "Xout@end": dict(values=[0.0] * 4), "Xnet@end": dict(values=[0.0] * 4)}
    r = read_g2.parflow_ref(series, "F@end")
    assert r["ref"] is None and r["reading"].endswith("reference not established")


def test_g3_verdict():
    comp = {row: {m: dict(outcome="completed", smallest_after_fail=2e-7) for m in ("F1", "F2")} for row in ("N5", "N6", "N7", "N8")}
    assert rn.g3(comp)["ok"]
    comp["N8"]["F2"]["smallest_after_fail"] = 0.9e-7
    assert not rn.g3(comp)["ok"]
    comp["N8"]["F2"].update(smallest_after_fail=2e-7, outcome="stalled")
    assert not rn.g3(comp)["ok"]


def test_g5_needs_three_timings_unless_the_first_is_over_300_s_and_G0(tmp_path, monkeypatch):
    monkeypatch.setattr(r911, "N", str(tmp_path))

    def put(name, wall, **kw):
        d = tmp_path / name
        d.mkdir()
        (d / "cap.json").write_text(json.dumps(dict(wall_s=wall)))
        (d / "summary.json").write_text(json.dumps(_summary(**kw)))
    for row in ("N1", "N2", "N3", "N5", "N6", "N7", "N4", "N8"):
        put(rn.tag(row, "F1") + "_cost1", 10.0)
        if row not in ("N2", "N8"):
            put(rn.tag(row, "F1") + "_cost2", 10.0)
            put(rn.tag(row, "F1") + "_cost3", 10.0, unit=(5.0 if row == "N3" else 0.1))   # N3: the third fails G0
    put(rn.tag("N8", "F2") + "_cost1", 301.0)
    res = r911.g5("F1")
    assert res["N1"]["ok"] and not res["N2"]["ok"] and not res["N3"]["ok"]
    assert not res["N8"]["ok"]                                       # one timing under 300 s is not enough
