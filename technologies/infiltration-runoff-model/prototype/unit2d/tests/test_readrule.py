"""The trial's reading rule reproduces the record's readings on the record's own series wherever its one addition does not
apply (the reviewer's condition (d), 2026-12-18)."""
import json
import os

import pytest

import readrule as rr

REC = os.path.expanduser("~/parflow-runs/unitmesh/M/m_record.json")


@pytest.mark.skipif(not os.path.exists(REC), reason="the record's m_record.json is not on this machine")
def test_reproduces_the_records_readings_where_the_addition_does_not_apply():
    S = json.load(open(REC))["series"]
    n_same = n_add = 0
    for name, s in S.items():
        for key, x in s.items():
            if not isinstance(x, dict) or "values" not in x:
                continue
            ours = rr.statement(x["values"], x["mark"], x["floor"])
            if rr.addition_applies(x["values"], x["mark"]):
                n_add += 1
                assert ours["reading"] == "settled"
                continue
            assert (ours["reading"], ours["level"]) == (x["reading"], x["level"]), (name, key)
            n_same += 1
    assert n_same > 100


def test_the_addition():
    m = 0.5
    assert rr.settled([10.0, 10.0 + 2e-3, 10.0 - 1e-3, 10.0 + 4e-3], m) == 0      # tiny differences that grow: equal
    assert rr.settled([10.0, 10.2, 10.0, 10.3], m) is None                        # real differences that grow: not settled
    assert rr.qualifies_from([12.0, 11.0, 10.5, 10.25], m) == 2
    assert rr.qualifies_from([10.0, 11.0, 10.5, 10.6], 0.05) is None
