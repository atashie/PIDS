"""K1's constructed runs of the strip tool (registration d4df945 §5 K1 (d), (e), (g), (h); build addendum §9), written before
the code: the rest runs (closed, open, control) and the drain-down, each through strip9.run with the package's anchor at
S = 0.10, no rain, 0.9 d in nine phases of 0.1 d; the drain-down's start 0.30 m above H_N and its outside state H_N, given
apart from the start."""
import json
import os
import sys

import numpy as np
import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "verify_strip"))
import strip_k1 as k1  # noqa: E402

import case  # noqa: E402
import strip9  # noqa: E402


def test_the_phases_and_slope():
    assert k1.REST == [(f"r{k}", 0.0, 0.1) for k in range(1, 10)] and k1.S == 0.10 and k1.DRAIN_RISE == 0.30


@pytest.mark.parametrize("open_end,features,n", [(False, True, 18), (True, True, 18), (False, False, 3)])
def test_rest_calls_the_strip_run(monkeypatch, open_end, features, n):
    seen = []
    monkeypatch.setattr(k1.strip9, "run", lambda *a, **kw: seen.append((a, kw)))
    k1.rest("/o", "clay", "F1", n, open_end=open_end, features=features, kind="verify")
    a, kw = seen[0]
    assert a[:4] == ("/o", "clay", k1.REST, "F1") and kw["n_units"] == n and kw["anchor"] == "last_nine"
    assert (kw["slope"], kw["sheet_slope"], kw["open_end"], kw["features"], kw["kind"]) == (0.1, 0.1, open_end, features, "verify")
    assert "z_table" not in kw and "open_end_H" not in kw


def test_drain_starts_0_30_m_above_h_n_with_the_outside_at_h_n(monkeypatch):
    seen = []
    monkeypatch.setattr(k1.strip9, "run", lambda *a, **kw: seen.append((a, kw)))
    k1.drain("/o", "loam", "F2", kind="verify")
    a, kw = seen[0]
    c = np.sqrt(1 - 0.01)
    H_N = case.Z_WT * c - 4.5 * 0.1 + 6.0 * 0.1                       # N = 3: x0 = 9 - 3 = 6
    assert kw["n_units"] == 3 and kw["anchor"] == "last_nine" and kw["open_end_H"] == pytest.approx(H_N, abs=1e-15)
    assert kw["z_table"] == pytest.approx(case.Z_WT + 0.30 / c, abs=1e-15)
    assert strip9.start_potential(0.1, 6.0, kw["z_table"]) == pytest.approx(H_N + 0.30, abs=1e-14)
    assert a[2] == k1.REST


def test_a_short_drain_flows_out_at_every_step(tmp_path, monkeypatch):
    """The construction on the small mesh F0 for 0.02 d: the potential from coordinates is H_N + 0.30 m at the start, and
    the net flow through the open end is outward at every accepted step."""
    monkeypatch.setattr(k1, "REST", [("r1", 0.0, 0.01), ("r2", 0.0, 0.01)])
    d = str(tmp_path / "drain")
    s = k1.drain(d, "clay", "F0", kind="test")
    st = json.load(open(os.path.join(d, "settings.json")))
    sm = strip9.StripMesh(case.make_mesh("F0"), 3)
    u0 = np.load(os.path.join(d, "start.npz"))["u"]
    c = np.sqrt(1 - 0.01)
    phi = u0[:sm.ncell] + np.repeat(sm.zc, sm.nx) * c - np.tile(sm.xc, sm.nz) * 0.1
    assert np.abs(phi - (st["open_end_H"] + 0.30)).max() <= 1e-12
    z = np.load(os.path.join(d, "series.npz"))
    assert np.all(z["B_out_step"] - z["B_in_step"] > 0) and s["B_out_L"] > 0 and s["rain_L"] == 0.0
