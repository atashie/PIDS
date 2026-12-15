"""D5 (registration §6, §6.1): the control reader, the comparison and the run driver."""
import json
import os

import numpy as np
import pytest

import d5
from pmono import control as ctl
from test_host import small_box


def series(t, rain, lane, store, soil=None):
    t = np.asarray(t, float)
    return dict(t=t, rain=np.asarray(rain, float), lane=np.asarray(lane, float), store=np.asarray(store, float),
                soil=np.asarray(store if soil is None else soil, float))


# ---- the reader --------------------------------------------------------------------------------------------------
@pytest.mark.skipif(not os.path.exists(d5.CASES["d5a"]["control"]), reason="the W4b-3e archive is not on this machine")
def test_reader_on_the_real_a3_ctl():
    c = d5.CASES["d5a"]
    s = ctl.load(c["control"], c["sha256"])
    assert s["t"].size == 191 and s["t"][0] == 0.0 and abs(s["t"][-1] - 0.437363) < 1e-9
    assert abs(s["rain"][-1] - 2.624178) < 1e-9
    assert abs(s["lane"][-1] - 1.3052896382247283) < 1e-9
    assert abs(s["soil"][-1] - 1.31449111227165) < 1e-9                                   # ledger dS
    assert abs(s["store"][-1] - (1.31449111227165 + 0.00036013566167504134)) < 1e-9       # + ledger dS_ss
    assert s["press"].shape == (48, 20, 12)
    for k in ("rain", "lane", "store", "soil"):
        assert np.all(np.isfinite(s[k])) and s[k][0] == 0.0


def test_reader_refuses_a_wrong_hash(tmp_path):
    p = tmp_path / "c.npz"
    np.savez(p, rows=json.dumps([]))
    with pytest.raises(RuntimeError):
        ctl.load(str(p), "0" * 64)


def test_reader_refuses_mismatched_lane_times(tmp_path):
    rows = [dict(t0=0.0, dt=0.1, net_top_in=1.0, dS=0.5, dS_ss=0.0, resid=0.0, resid_ss=0.0)]
    p = tmp_path / "c.npz"
    np.savez(p, rows=json.dumps(rows), lane_all=np.array([[0.0, 0.2], [0.0, 0.5]]), press=np.zeros((1, 1, 1)))
    with pytest.raises(ValueError):
        ctl.load(str(p), None)


# ---- the comparison ------------------------------------------------------------------------------------------------
def test_compare_identical_passes_and_skips_t0():
    t = [0.0, 0.1, 0.2]
    c = series(t, [0, 1, 2], [0, 0.2, 0.5], [0, 0.7, 1.4])
    p = dict(series(t, [0, 1, 2], [0, 0.2, 0.5], [0, 0.7, 1.4]), books=np.zeros(3), books_ledger=np.zeros(3))
    r = d5.compare(p, c)
    assert r["n_times"] == 2 and r["pass"]
    assert r["lane"]["worst_pct"] == 0 and r["store"]["worst_pct"] == 0


def test_compare_names_the_worst_time_and_fails_above_the_bar():
    t = [0.0, 0.1, 0.2, 0.3]
    c = series(t, [0, 1, 2, 2], [0, 0.2, 0.5, 0.9], [0, 0.7, 1.4, 1.0])
    lane = np.array([0, 0.2, 0.5 + 0.012, 0.9])                       # +0.6 % of rain at t = 0.2
    p = dict(series(t, [0, 1, 2, 2], lane, [0, 0.7, 1.4, 1.0]), books=np.zeros(4), books_ledger=np.zeros(4))
    r = d5.compare(p, c)
    assert not r["pass"] and not r["lane"]["pass"] and r["store"]["pass"]
    assert r["lane"]["worst_t"] == 0.2 and abs(r["lane"]["worst_pct"] - 0.6) < 1e-12


def test_compare_reads_books_against_the_bar():
    t = [0.0, 0.1]
    c = series(t, [0, 1], [0, 0.2], [0, 0.7])
    p = dict(series(t, [0, 1], [0, 0.2], [0, 0.7]), books=np.array([0.0, 0.006]), books_ledger=np.array([0.0, 0.006]))
    r = d5.compare(p, c)
    assert not r["books"]["pass"] and not r["pass"]


def test_compare_refuses_different_times_or_rain():
    c = series([0.0, 0.1], [0, 1], [0, 0.2], [0, 0.7])
    p = dict(series([0.0, 0.1], [0, 1.001], [0, 0.2], [0, 0.7]), books=np.zeros(2), books_ledger=np.zeros(2))
    with pytest.raises(ValueError):
        d5.compare(p, c)


# ---- the driver ----------------------------------------------------------------------------------------------------
def test_run_series_on_a_small_box_closes_books_and_meters_the_north_edge(tmp_path):
    from pmono.host import Host
    h = Host(small_box(soil="loam", nx=2, ny=2, nz=8, dz=np.full(8, 0.05), Ks=1e-4))
    times = np.array([0.0, 0.01, 0.04, 0.06])                           # 20 mm of rain: the top cell fills and ponds
    p = d5.run_series(h, np.full(h.shape, -0.5), times, rain=lambda t: 0.5 if t < 0.04 - 1e-9 else 0.0, cap_div=32,
                      switches=(0.04,))
    assert np.allclose(p["t"], times)
    assert np.allclose(p["rain"], [0, 0.5 * 0.01 * 0.2, 0.5 * 0.04 * 0.2, 0.5 * 0.04 * 0.2])
    assert p["lane"][-1] > 0
    assert np.all(np.abs(p["books"]) <= p["steps"] * h.N * 1e-9 + 1e-15)          # each step closes to its Newton tolerance
    assert p["other_edges"][-1] == 0
    assert len(p["its_log"]) == p["steps"][-1]


def test_driver_refuses_an_existing_directory(tmp_path):
    with pytest.raises(FileExistsError):
        d5.check_fresh(str(tmp_path))


def test_run_series_returns_the_prefix_and_the_stall():
    from pmono.host import Host
    from pmono.stepper import StepRule
    h = Host(small_box(soil="loam", nx=2, ny=2, nz=4, dz=np.full(4, 0.05)))
    times = np.array([0.0, 0.004, 0.01])
    p = d5.run_series(h, np.full(h.shape, -0.5), times, rain=lambda t: 0.5, cap_div=32, rule=StepRule(max_newton=0))
    assert p["stall"] is not None and p["stall"]["last_time_reached"] == 0.0
    assert p["t"].size == 1 and p["fail_reason"].size >= 1 and set(p["fail_reason"].tolist()) == {"max_newton"}
    q = d5.run_series(h, np.full(h.shape, -0.5), times, rain=lambda t: 0.5, cap_div=32)
    assert q["stall"] is None and q["t"].size == 3 and q["fail_t"].size == 0
