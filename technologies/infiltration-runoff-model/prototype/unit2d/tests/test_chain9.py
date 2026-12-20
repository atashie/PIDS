"""CHAIN-9 (chain registration 48e5bd2 §2.1, §4 H0): units solved one after another, each fed by the one before; H0's
transfer check (the source's cumulative outflow against the receiver's applied run-on, reconstructed from the first cell, at
every source step end) and the chain balance (on the union of the units' step ends, interpolated); the whole-chain cap."""
import json
import os
import time

import numpy as np
import pytest

from solver import Settings

import chain9
import unitrun

PH = [("storm", 0.5, 0.02), ("rec", 0.0, 0.01)]


def test_a_short_chain_and_its_H0(tmp_path):
    d = str(tmp_path / "c3")
    res = chain9.run_chain(d, "loam", PH, "F0", "inhouse", Settings(), n_units=3, kind="test")
    assert res["outcome"] == "completed" and [u["outcome"] for u in res["units"]] == ["completed"] * 3
    assert json.load(open(os.path.join(d, "u1", "settings.json")))["source"] is None
    for k in (2, 3):                                                 # each unit's source is the one before's outflow
        given = np.load(os.path.join(d, f"u{k}", "source.npz"))
        src = unitrun.outflow_source(os.path.join(d, f"u{k - 1}"))
        assert list(given["edges"]) == src.edges and list(given["rates"]) == src.rates
    h0 = chain9.h0_chain(d)
    assert h0["ok"], h0
    assert h0["transfer_worst_L"] < 1e-6 and len(h0["transfer"]) == 2
    assert h0["chain_balance_frac"] < 1e-6
    for u in h0["units"]:
        assert u["unit_ok"] and u["fill_ok"]


def test_the_chain_balance_sees_a_lost_volume(tmp_path):
    """The balance is not circular: dropping a unit's outflow from the record breaks it."""
    import case
    d = str(tmp_path / "c2")
    chain9.run_chain(d, "loam", case.STORMS["long"], "F0", "inhouse", Settings(), n_units=2, kind="test")   # outflow occurs
    good = chain9.h0_chain(d)
    assert good["ok"] and good["transfer_worst_L"] < 1e-6 and good["transfer"][0]["n_ends"] > 100
    bad = chain9.h0_chain(d, _drop_last_outflow=True)
    assert good["chain_balance_frac"] < 1e-6 and bad["chain_balance_frac"] > 1e-3 and not bad["ok"]


def test_the_whole_chain_is_capped(tmp_path):
    d = str(tmp_path / "cap")
    res = chain9.run_chain(d, "loam", PH, "F0", "inhouse", Settings(), n_units=3, kind="test", deadline=time.time() - 1.0)
    assert res["outcome"] == "capped" and res["units"][0]["outcome"] == "capped" and len(res["units"]) == 1


def test_the_cli_cap_reaches_the_chain_s_deadline(tmp_path, monkeypatch):
    """The loam mesh study (registration 2026-12-19, §3): chain9.py takes the whole chain's cap as an argument, its default
    unchanged; 7,200 s on the command line becomes the deadline every unit is given."""
    import runpy
    import sys
    import unitrun
    seen = []

    def fake_run(out, *a, deadline=None, **k):
        seen.append(deadline - time.time())
        return dict(outcome="completed", wall_s=0.0, accepted=0, failed=0)
    monkeypatch.setattr(unitrun, "run", fake_run)
    monkeypatch.setattr(unitrun, "outflow_source", lambda d: None)
    for args, want in ((["--cap-s", "7200"], 7200.0), ([], chain9.CAP_S)):
        seen.clear()
        monkeypatch.setattr(sys, "argv", ["chain9.py", str(tmp_path / f"c{len(args)}"), "--soil", "loam", "--mesh", "F0",
                                          "--n-units", "2"] + args)
        runpy.run_path(os.path.join(os.path.dirname(chain9.__file__), "chain9.py"), run_name="__main__")
        assert len(seen) == 2 and all(abs(s - want) < 5.0 for s in seen)
    assert chain9.CAP_S == 3300.0
