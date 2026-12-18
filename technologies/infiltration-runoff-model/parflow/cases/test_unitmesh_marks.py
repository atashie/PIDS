"""Tests of the part M reading rules (registration 4d34358 §4, §9.10), written before unitmesh_marks.py."""
import math

import pytest

import unitmesh_marks as mm


def test_mark():
    assert mm.mark_L(100.0) == 2.0 and mm.mark_L(10.0) == 0.5 and mm.mark_L(-30.0) == pytest.approx(0.6)
    assert mm.MARK_HEAD == 0.005 and mm.MARK_TIME == 0.005


def test_floor():
    assert mm.num_floor(10.0, 10.2, 9.9) == pytest.approx(0.2)
    assert mm.num_floor(10.0, None, 9.9) == pytest.approx(0.1)
    assert mm.num_floor(10.0, None, None) is None


def test_settled_needs_two_finer_levels_inside_the_mark_and_differences_not_growing():
    # levels coarse -> fine; mark 0.5
    assert mm.settled([10.0, 10.3, 10.4, 10.45], 0.5) == 0        # all inside, differences 0.3, 0.1, 0.05 shrink
    assert mm.settled([9.0, 10.3, 10.4, 10.45], 0.5) == 1         # level 0 is 1.45 from the finest
    assert mm.settled([10.0, 10.1, 10.4, 10.45], 0.5) == 1        # from 0: differences 0.1, 0.3 grow; from 1: 0.3, 0.05
    assert mm.settled([10.0, 10.4], 0.5) is None                  # one finer level only
    assert mm.settled([10.0, None, 10.1, 10.2], 0.5) == 0         # a level that did not complete is skipped
    assert mm.settled([10.0, 10.4, 10.45], 0.5) == 0


def test_order_and_estimate_from_two_triples():
    # q(h) = 10 + 2 h with h = 1, 1/2, 1/4, 1/8: first order, limit 10
    q = [12.0, 11.0, 10.5, 10.25]
    e = mm.estimate(q, 0.5)
    assert e["p_coarse"] == pytest.approx(1.0) and e["p_fine"] == pytest.approx(1.0)
    assert e["q_star"] == pytest.approx(10.0) and e["uncertainty"] == pytest.approx(0.0, abs=1e-12)
    assert e["inside_from"] == 2                                   # 10.5 is 0.5 from the limit: inside (<= 0.5)
    assert not e["provisional"]


def test_estimate_refused_when_the_differences_do_not_shrink_or_change_sign():
    assert mm.estimate([10.0, 11.0, 10.5, 10.6], 0.5)["q_star"] is None   # sign change in the finer triple
    assert mm.estimate([10.0, 10.1, 10.3, 10.6], 0.5)["q_star"] is None   # growing differences
    e = mm.estimate([12.0, 11.0, 10.5, 10.25 + 0.2], 0.5)                 # p_fine far from p_coarse
    assert e["q_star"] is None and e["p_fine"] is not None


def test_estimate_with_three_levels_is_provisional():
    e = mm.estimate([12.0, 11.0, 10.5, None], 0.5)
    assert e["provisional"] and e["q_star"] == pytest.approx(10.0) and e["uncertainty"] is None


def test_reading_statement():
    s = mm.statement([10.0, 10.3, 10.4, 10.45], 0.5, floor=0.01)
    assert s["reading"] == "settled" and s["level"] == 0
    s = mm.statement([12.0, 11.0, 10.5, 10.25], 0.5, floor=0.01)    # (4, 4) has one finer level only: not settled
    assert s["reading"] == "inside the mark by estimate" and s["level"] == 2
    s = mm.statement([12.0, 11.0, 10.5, 10.25], 0.5, floor=0.2)            # above a quarter of the mark
    assert s["reading"] == "step- or tolerance-dependent"
    s = mm.statement([10.0, 11.0, 10.5, 10.6], 0.05, floor=0.0)
    assert s["reading"] == "not established"


def test_first_time_to_reach():
    t = [0.0, 0.1, 0.2, 0.3]
    v = [0.0, 10.0, 30.0, 31.0]
    assert mm.first_time(t, v, 20.0) == pytest.approx(0.15)
    assert mm.first_time(t, v, 40.0) is None
