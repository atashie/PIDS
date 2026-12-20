"""The loam mesh study's reader and gates (registration 0aebcd9 §2, §4), written before the reader: M1-M3 as the page writes
them, t95's "not reached" as a value, missing values failing, the classes, the 88 known and 17 unseen readings, the outcome by
the first row that applies, and C12 against C11 at 1e-9 relative."""
import math
import os
import sys

import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "reading_chain"))
import read_c12 as rc  # noqa: E402


def test_the_105_readings_and_the_88_known():
    labels = rc.labels()
    assert len(labels) == 105 and len(set(labels)) == 105
    known = [k for k in labels if rc.known(k)]
    assert len(known) == 88 and all(k.split()[0] in {f"u{i}" for i in range(1, 9)} for k in known)
    unseen = [k for k in labels if not rc.known(k)]
    assert len(unseen) == 17 and sum(k.startswith("u9 ") for k in unseen) == 11 and sum(k.startswith("end ") for k in unseen) == 6


@pytest.mark.parametrize("key,cls", [("F@end", "volumes"), ("CI@storm", "volumes"), ("passed_on@end", "volumes"),
                                     ("Xout@storm", "volumes"), ("outlet@end", "volumes"), ("Sf_max", "fill state"),
                                     ("psi_b_max", "fill state"), ("t95", "times"), ("t50", "times"), ("peak", "peak")])
def test_classes(key, cls):
    assert rc.cls(key) == cls


def test_m_gates_on_a_volume():
    # mark of 100 L/m at F3: 2.0. D = |v3 - v1|.
    r = rc.gates("F@end", [97.0, 98.0, 99.0, 99.4])                 # d21 1, d32 0.4, D 1.4; rho 0.4, r 0.2667; mark 1.988
    assert r["M1"] and r["M2"] and r["M3"] and r["r"] == pytest.approx(0.4 * 0.4 / 0.6) and r["mark"] == pytest.approx(1.988)
    r = rc.gates("F@end", [97.0, 98.0, 99.0, 99.5])                 # D 1.5, rho 0.5, r 0.5: D + r = 2.0 > the mark 1.99
    assert r["M1"] and r["M2"] and not r["M3"]
    r = rc.gates("F@end", [97.0, 96.0, 99.0, 99.5])                 # D 3.5 over the mark
    assert not r["M1"]
    r = rc.gates("F@end", [99.0, 99.2, 99.3, 99.9])                 # d32 0.6 > d21 0.1 and > a quarter of 1.998
    assert not r["M2"] and not r["M3"]                               # rho >= 1: the estimate is unavailable
    r = rc.gates("F@end", [99.0, 99.0, 99.0, 99.15])                 # d21 = 0, d32 0.15 <= a tenth (0.1993): r = 0
    assert r["M3"] and r["r"] == 0.0
    r = rc.gates("F@end", [99.0, 99.0, 99.0, 99.3])                  # d21 = 0, d32 over a tenth: unavailable
    assert not r["M3"]


def test_t95_not_reached_and_missing_values():
    assert all(rc.gates("t95", [None, None, None, None])[g] for g in ("M1", "M2", "M3"))
    r = rc.gates("t95", [0.2, 0.2, None, None])
    assert not r["M1"]                                               # reached against not reached
    for v in ("missing", float("nan")):
        r = rc.gates("Sf_max", [30.0, 30.0, 30.0, v])
        assert not (r["M1"] or r["M2"] or r["M3"])                   # an absent or non-finite value fails
    assert not rc.gates("Sf_max", [30.0, None, 30.0, 30.0])["M1"]    # null is not "not reached" for S_f max


def test_the_outcome_by_the_first_row():
    ok = dict(M1=True, M2=True, M3=True)
    assert rc.outcome(False, [ok]) == "Incomplete"
    assert rc.outcome(True, [dict(ok, M1=False), dict(ok, M2=False)]) == "F1 not within the mark of F3"
    assert rc.outcome(True, [dict(ok, M2=False, M3=False)]) == "Change not shrinking"
    assert rc.outcome(True, [dict(ok, M3=False)]) == "Estimate unavailable or leaves the mark"
    assert rc.outcome(True, [ok, ok]) == "F1 inside the mark by estimate (loam, long storm)"


def test_c12_against_c11():
    a = [{"F@end": 100.0, "t95": None, "C@end": 50.0}]
    assert rc.reproduces(a, [{"F@end": 100.0 * (1 + 5e-10), "t95": None, "C@end": 50.0}])["identical_within"]
    r = rc.reproduces(a, [{"F@end": 100.0 * (1 + 2e-9), "t95": None, "C@end": 50.0}])
    assert not r["identical_within"] and r["largest_rel"] == pytest.approx(2e-9, rel=1e-3)
    assert not rc.reproduces(a, [{"F@end": 100.0, "t95": 0.3, "C@end": 50.0}])["identical_within"]
