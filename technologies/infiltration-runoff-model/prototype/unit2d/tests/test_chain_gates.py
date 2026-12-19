"""The chain package's gates (registration 48e5bd2 §4), on synthetic readings: the marks, H2 with its tail screen, H3's
three-level screen, H4, H5, H6, and each soil's outcome by the first row that applies."""
import pytest

import chain_gates as g


def test_marks():
    assert g.mark("F@end", 100.0) == 2.0 and g.mark("F@end", 10.0) == 0.5
    assert g.mark("psi_b_max", 0.3) == 0.005 and g.mark("t95", 0.2) == 0.005 and g.mark("t50", 0.5) == 0.005
    assert g.mark("peak", 400.0) == 20.0                             # 5 % of the comparator


def _units(v, n=9):
    return [{"F@end": v, "CI@end": 2 * v, "passed_on@end": v, "Xout@end": v, "Sf_max": 30.0, "psi_b_max": 0.31, "t95": 0.2}
            for _ in range(n)]


def test_h2_within_marks_and_the_tail_screen():
    strip = _units(100.0)
    chain = _units(100.0)
    end = {"outlet@end": 50.0, "peak": 400.0, "t10": 0.2, "t50": 0.5, "t90": 0.8}
    r = g.h2(chain, dict(end), strip, dict(end), readings=('end',))
    assert r["ok"]
    chain[7]["F@end"] = 101.9                                        # inside the mark, but units 7-9 far over 3-5
    chain[8]["F@end"] = 101.9
    r = g.h2(chain, dict(end), strip, dict(end), readings=('end',))
    assert r["within_marks"] and not r["tail"]["F@end"]["ok"] and not r["ok"]
    chain[2]["F@end"] = 101.0                                        # units 3-5 show half as much: the screen passes
    assert g.h2(chain, dict(end), strip, dict(end), readings=('end',))["tail"]["F@end"]["ok"]


def test_h2_outlet_not_read_under_half_a_litre_and_t95_values():
    strip, chain = _units(100.0), _units(100.0)
    end_s = {"outlet@end": 0.3, "peak": 1.0, "t10": None, "t50": None, "t90": None}
    end_c = {"outlet@end": 0.4, "peak": 9.0, "t10": None, "t50": None, "t90": None}
    assert g.h2(chain, end_c, strip, end_s, readings=('end',))["ok"]                    # the comparator passes on under 0.5 L/m: not read
    chain[4]["t95"] = None                                           # reached against not reached fails
    assert not g.h2(chain, end_s, strip, end_s, readings=('end',))["ok"]


def test_h3_three_levels():
    f0, f1, f2 = _units(100.0), _units(101.0), _units(101.5)
    end = {"outlet@end": 50.0, "peak": 400.0, "t10": 0.2, "t50": 0.5, "t90": 0.8}
    assert g.h3((f0, end), (f1, end), (f2, end), readings=('end',))["ok"]                # 0.5 within the mark and under the 1.0 before
    f2 = _units(102.6)                                               # 1.6 > 1.0 and over a quarter of the mark
    assert not g.h3((f0, end), (f1, end), (f2, end), readings=('end',))["ok"]
    f0, f1, f2 = _units(100.0), _units(100.1), _units(100.3)         # growing, but both under a quarter of the mark
    assert g.h3((f0, end), (f1, end), (f2, end), readings=('end',))["ok"]


def test_h4_quarter_mark():
    a, b = _units(100.0), _units(100.4)
    end = {"outlet@end": 50.0, "peak": 400.0, "t10": 0.2, "t50": 0.5, "t90": 0.8}
    assert g.h4((b, end), (a, end), readings=('end',))["ok"]                            # 0.4 under a quarter of 2.0
    assert not g.h4((_units(100.6), end), (a, end), readings=('end',))["ok"]


def test_h5_and_h6():
    assert g.h5_one("completed", 2e-7) and not g.h5_one("completed", 9e-8) and not g.h5_one("capped", None)
    assert g.h5_one("completed", None)                               # no failed attempt at all
    assert g.h6([500.0, 610.0, 590.0], "long") and not g.h6([700.0], "long") and g.h6([1300.0], "two") is False
    assert g.h6([], "long") is False


@pytest.mark.parametrize("gates,want", [
    (dict(complete=True, h0=True, h5=True, h2=True, h3=True, h4=True, h6=True), "Pass"),
    (dict(complete=False, h0=True, h5=True, h2=True, h3=True, h4=True, h6=True), "Incomplete"),
    (dict(complete=True, h0=False, h5=True, h2=True, h3=True, h4=True, h6=True), "Incomplete"),
    (dict(complete=True, h0=True, h5=True, h2=False, h3=False, h4=True, h6=False), "Chain fails"),
    (dict(complete=True, h0=True, h5=True, h2=True, h3=True, h4=False, h6=False), "Mesh or step dependence not excluded"),
    (dict(complete=True, h0=True, h5=True, h2=True, h3=True, h4=True, h6=False), "Too slow")])
def test_soil_outcome(gates, want):
    assert g.soil_outcome(**gates) == want


@pytest.mark.parametrize("loam,clay,want", [("Pass", "Pass", "Pass"), ("Pass", "Chain fails", "Loam only"),
                                            ("Too slow", "Pass", "Clay only"), ("Incomplete", "Too slow", "Not established")])
def test_overall(loam, clay, want):
    assert g.overall(loam, clay) == want


# ---- Codex's read of the record draft (2026-12-19): the comparison lists come from the registration, not from fields present ----
LONG = ("storm", "end")


def _full(v):
    q = {f"{k}@{t}": (2 * v if k == "CI" else v) for k in ("F", "CI", "passed_on", "Xout") for t in LONG}
    q.update(Sf_max=30.0, psi_b_max=0.31, t95=0.2)
    return q


def _end():
    return {"outlet@storm": 40.0, "outlet@end": 50.0, "peak": 400.0, "t10": 0.2, "t50": 0.5, "t90": 0.8}


def _pair():
    return [_full(100.0) for _ in range(9)], _end(), [_full(100.0) for _ in range(9)], _end()


def test_required_list_full_pair_passes():
    cu, ce, su, se = _pair()
    r = g.h2(cu, ce, su, se, readings=LONG)
    assert r["ok"] and len(r["e"]) == 9 * 11 + 6


def test_a_comparator_t95_removed_fails():
    cu, ce, su, se = _pair()
    for q in su:
        del q["t95"]
    assert not g.h2(cu, ce, su, se, readings=LONG)["ok"]


def test_a_comparator_outlet_removed_fails():
    cu, ce, su, se = _pair()
    del se["outlet@end"]
    assert not g.h2(cu, ce, su, se, readings=LONG)["ok"]


def test_null_sf_max_on_both_sides_fails():
    cu, ce, su, se = _pair()
    cu[3]["Sf_max"] = su[3]["Sf_max"] = None
    assert not g.h2(cu, ce, su, se, readings=LONG)["ok"]


def test_unreached_crossings_fail_even_on_both_sides():
    cu, ce, su, se = _pair()
    ce["t90"] = se["t90"] = None
    assert not g.h2(cu, ce, su, se, readings=LONG)["ok"]
    cu, ce, su, se = _pair()
    cu[2]["t95"] = su[2]["t95"] = None                               # t95 "not reached" on both sides is a value: agrees
    assert g.h2(cu, ce, su, se, readings=LONG)["ok"]


def test_h3_h4_use_the_required_list():
    a, b, c = ([_full(v) for _ in range(9)] for v in (100.0, 100.5, 100.7))
    e = _end()
    assert g.h3((a, e), (b, e), (c, e), readings=LONG)["ok"]
    del c[0]["psi_b_max"]
    assert not g.h3((a, e), (b, e), (c, e), readings=LONG)["ok"]
    assert g.h4((b, e), (a, e), readings=LONG)["ok"]
    e2 = dict(e)
    del e2["peak"]
    assert not g.h4((b, e2), (a, e), readings=LONG)["ok"]


def test_a_capped_run_fails_h5():
    assert not g.h5_one("completed", 2e-7, capped=True)
    assert g.h5_one("completed", 2e-7, capped=False)
