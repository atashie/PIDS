"""One unit with a series run-on (chain registration §2.2, §2.3; T1's form): with the trial's phase-constant feed it repeats
case.run bit for bit in every state, step and reading; its outflow series is a source for the next unit, volume for volume;
it keeps what it was given."""
import csv
import json
import os

import numpy as np

import case
import series_runon as sr
import unitrun
from solver import Settings

PH = [("storm", 0.5, 0.02), ("rec", 0.0, 0.01)]


def _steps(d):
    return list(csv.DictReader(open(os.path.join(d, "steps.csv"))))


def test_phase_feed_repeats_case_run(tmp_path):
    a, b = str(tmp_path / "case"), str(tmp_path / "unit")
    case.run(a, "loam", "unit", "long", True, "F0", "inhouse", 5e-4, Settings(), phases_override=PH, kind="test")
    unitrun.run(b, "loam", "unit", PH, "F0", "inhouse", 5e-4, Settings(), source=sr.Source.phase_feed(PH, 0.25), kind="test")
    for f in ("state_storm.npz", "state_rec.npz", "last_accepted.npz"):
        assert np.array_equal(np.load(os.path.join(a, f))["u"], np.load(os.path.join(b, f))["u"])
    sa, sb = _steps(a), _steps(b)
    assert len(sa) == len(sb) and all(x[c] == y[c] for x, y in zip(sa, sb) for c in ("t", "dt", "ok", "iters", "landing", "norm"))
    ja, jb = (json.load(open(os.path.join(d, "summary.json"))) for d in (a, b))
    assert ja["readings"] == jb["readings"]
    na, nb = np.load(os.path.join(a, "series.npz")), np.load(os.path.join(b, "series.npz"))
    for k in na.files:
        assert np.array_equal(na[k], nb[k]), k


def test_the_outflow_series_is_the_next_source(tmp_path):
    d = str(tmp_path / "u1")
    unitrun.run(d, "loam", "unit", PH, "F0", "inhouse", 5e-4, Settings(), source=sr.Source.phase_feed(PH, 0.25), kind="test")
    src = unitrun.outflow_source(d)
    s = np.load(os.path.join(d, "series.npz"))
    assert src.edges == list(s["t"])                                 # the source's own step ends
    vol = np.array(src.rates) * np.diff(np.concatenate([[0.0], src.edges]))
    assert np.allclose(vol, s["Q"], rtol=1e-12, atol=1e-18)          # each step's outflow volume, as the meters count it
    given = np.load(os.path.join(d, "source.npz"))
    assert list(given["edges"]) == sr.Source.phase_feed(PH, 0.25).edges


def test_the_applied_run_on_at_every_source_step_end(tmp_path):
    """H0's transfer check needs the receiver's applied run-on at every source step end: every one is a receiver step end."""
    d = str(tmp_path / "r")
    src = sr.Source([0.004, 0.011, 0.0205, 0.03], [0.2, 0.5, 0.1, 0.02])
    unitrun.run(d, "loam", "unit", PH, "F0", "inhouse", 5e-4, Settings(), source=src, kind="test")
    s = np.load(os.path.join(d, "series.npz"))
    for e in src.edges:
        assert e in list(s["t"])
    cum_src = np.cumsum(np.array(src.rates) * np.diff(np.concatenate([[0.0], src.edges])))
    at = [int(np.where(s["t"] == e)[0][0]) for e in src.edges]
    assert np.allclose(s["runon"][at], cum_src, rtol=1e-12)
    assert np.abs(s["runon_applied"][at] - cum_src).max() < 1e-8      # m^2: the reconstruction agrees (H0's 0.01 L/m is 1e-5)
