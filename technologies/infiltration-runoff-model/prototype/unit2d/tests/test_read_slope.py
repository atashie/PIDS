"""The sloped test's reader and gates (registration 68de303 §3, §4), written before the reader: the cells and their runs,
J3 (two levels, the F2 chain the comparator, within the mark), J4 (= H4), J5, J6 (the chain's own wall), the outcome by the
first row that applies, the 2 % soils' word, the tail screen's condition, and a cell read end to end on short runs."""
import json
import os
import sys

import numpy as np
import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "reading_slope"))
import read_slope as rs  # noqa: E402

import chain9  # noqa: E402
import strip9  # noqa: E402
from solver import Settings  # noqa: E402


def test_the_cells_their_runs_and_screens():
    assert list(rs.CELLS) == ["L2-long", "L10-long", "L2-two", "K2-long", "K10-long", "K2-two"]
    assert [rs.CELLS[c][:2] for c in rs.CELLS] == [("SS1", "SC1"), ("SS2", "SC2"), ("SS3", "SC3"), ("SS4", "SC4"), ("SS5", "SC5"),
                                                   ("SS6", "SC6")]
    assert rs.SCREENS == {"L10-long": dict(j3=("SC7", "SC2"), j4=("SC9", "SC2")),
                          "K10-long": dict(j3=("SC5", "SC8"), j4=("SC10", "SC5"))}   # J3: (test, the F2 comparator)
    assert rs.LEVEL_ARCHIVE == {"L2-long": "C6_chain_loam_long_F2", "L10-long": "C6_chain_loam_long_F2",
                                "K2-long": "C3_chain_clay_long_F1", "K10-long": "C3_chain_clay_long_F1",
                                "K2-two": "C4_chain_clay_two_F1"}                    # none for loam two-storm at F2


def _q(v):
    return dict(v)


def test_j3_is_within_the_whole_mark_of_the_f2_chain():
    readings = ("storm", "end")
    keys = [f"{k}@{t}" for t in readings for k in ("F", "CI", "passed_on", "Xout")]
    comp = [dict({k: 100.0 for k in keys}, Sf_max=30.0, psi_b_max=0.3, t95=0.2) for _ in range(9)]
    test = [dict(c) for c in comp]
    end = {"outlet@storm": 300.0, "outlet@end": 400.0, "peak": 1000.0, "t10": 0.3, "t50": 0.4, "t90": 0.5}
    test[4]["F@end"] = 101.9                                                         # 0.95 of the mark (2 L/m)
    assert rs.j3((test, dict(end)), (comp, dict(end)), readings)["ok"]
    test[4]["F@end"] = 102.1                                                         # over the mark
    r = rs.j3((test, dict(end)), (comp, dict(end)), readings)
    assert not r["ok"] and r["e"]["u5 F@end"] == pytest.approx(1.05)
    test[4]["F@end"] = 100.0
    del test[2]["t95"]                                                               # a missing reading fails
    assert not rs.j3((test, dict(end)), (comp, dict(end)), readings)["ok"]


def test_j6_takes_the_chain_s_own_process_wall():
    assert rs.j6(599.0, "long") and not rs.j6(601.0, "long") and rs.j6(1199.0, "two") and not rs.j6(1201.0, "two")
    assert not rs.j6(None, "long")


def test_the_outcome_by_the_first_row_that_applies():
    ok = dict(complete=True, j2=True, j3=True, j4=True, j6=True)
    assert rs.cell_outcome(dict(ok, complete=False)) == "Incomplete"
    assert rs.cell_outcome(dict(ok, j2=False, j6=False)) == "Chain fails"
    assert rs.cell_outcome(dict(ok, j3=False, j6=False)) == "Mesh or step dependence not excluded"
    assert rs.cell_outcome(dict(ok, j4=False)) == "Mesh or step dependence not excluded"
    assert rs.cell_outcome(dict(ok, j3=None, j4=None, j6=False)) == "Too slow"           # a 2 % cell: no screens
    assert rs.cell_outcome(dict(ok, j3=None, j4=None)) == "Pass" and rs.cell_outcome(ok) == "Pass"


def test_the_2_percent_soils_pass_only_with_both_storms():
    out = {"L2-long": "Pass", "L2-two": "Too slow", "K2-long": "Pass", "K2-two": "Pass", "L10-long": "Pass", "K10-long": "Chain fails"}
    w = rs.by_soil_and_slope(out)
    assert w == {"loam 2 %": "not Pass (L2-two: Too slow)", "clay 2 %": "Pass", "loam 10 %": "Pass", "clay 10 %": "Chain fails"}


def test_the_tail_screen_s_condition_per_observable():
    e = {f"u{k} F@end": v for k, v in zip(range(1, 10), [0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.15, 0.15, 0.15])}
    e.update({f"u{k} CI@end": v for k, v in zip(range(1, 10), [0.1, 0.1, 0.01, 0.01, 0.01, 0.1, 0.2, 0.2, 0.2])})
    e.update({f"u{k} Xout@end": v for k, v in zip(range(1, 10), [0.1, 0.1, 0.2, 0.2, 0.2, 0.3, 0.3, 0.3, 0.3])})
    e.update({f"u{k} t95": v for k, v in zip(range(1, 10), [0.1, 0.1, 0.1, 0.1, 0.1, 0.3, 0.3, 0.3, 0.3])})
    c = rs.tail_conditions(e)
    assert c == {"F@end": "both", "CI@end": "second only", "Xout@end": "first only", "t95": "neither"}


PH = [("storm", 0.5, 0.02), ("rec", 0.0, 0.01)]


@pytest.fixture(scope="module")
def cell(tmp_path_factory):
    """K10-long's four runs, short (F0, 0.03 d, S = 0.10): its strip, chain and two screen chains, with their cap files."""
    root = tmp_path_factory.mktemp("slope")
    names = {}
    for code, kind, dt in (("SS5", "strip", None), ("SC5", "chain", None), ("SC8", "chain", None), ("SC10", "chain", 0.00125)):
        d = str(root / rs.run_name(code))
        if kind == "strip":
            strip9.run(d, "clay", PH, "F0", "inhouse", 5e-4, Settings(), kind="test", slope=0.1, sheet_slope=0.1)
        else:
            chain9.run_chain(d, "clay", PH, "F0", "inhouse", Settings(**({"dt_max": dt} if dt else {})), kind="test",
                             slope=0.1, sheet_slope=0.1)
        json.dump(dict(cap_s=7200.0, wall_s=12.0, capped=False, returncode=0), open(d + ".cap.json", "w"))
        names[code] = d
    return str(root)


def test_a_cell_read_end_to_end(cell, monkeypatch):
    monkeypatch.setattr(rs, "ROOT", cell)
    r = rs.read_cell("K10-long")
    assert r["strip"]["j0"]["ok"] and r["strip"]["j5"] and r["chain"]["j0"]["ok"] and r["chain"]["j5"]
    assert r["j2"] is not None and set(r["j2"]["tail_conditions"]) == {f"{k}@{t}" for t in ("storm", "end")
                                                                         for k in ("F", "CI", "passed_on", "Xout")} | {"Sf_max", "psi_b_max", "t95"}
    assert r["j3"]["e"]["u1 F@end"] == 0.0 and r["j3"]["ok"]                 # the same mesh in this test: identical chains
    assert "j4" in r and r["j6"] is True and r["outcome"] in rs.OUTCOMES
    rep = r["reported"]
    assert len(rep["planes"]) == 8 and all(set(p) == {"plane", "gross_pos_L", "gross_neg_L", "net_L"} for p in rep["planes"])
    assert len(rep["soil_water_change_L"]["strip"]) == 9 and len(rep["soil_water_change_L"]["chain"]) == 9
    assert len(rep["bin6_chain_L"]) == 9 and rep["bin6_strip"] == "not metered by the strip (§3)"
    assert set(rep["costs"]) == {"strip", "chain"} and len(rep["costs"]["chain"]["units"]) == 9
    assert 0.0 <= rep["costs"]["strip"]["landing_share"] <= 1.0


def test_a_missing_or_capped_run_makes_the_cell_incomplete(cell, monkeypatch):
    monkeypatch.setattr(rs, "ROOT", cell)
    p = os.path.join(cell, rs.run_name("SC8") + ".cap.json")
    c = json.load(open(p))
    json.dump(dict(c, capped=True), open(p, "w"))
    try:
        assert rs.read_cell("K10-long")["outcome"] == "Incomplete"
    finally:
        json.dump(c, open(p, "w"))
    assert rs.read_cell("K2-long")["outcome"] == "Incomplete"                  # its runs do not exist
