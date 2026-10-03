"""W4b-1g (prereg 2026-10-03 §4): V2b's target on the solver's own meter, the footprint seal (M23), the sliver rule
(M25), the binned hydrograph, and the depth-resolved contact (K1). Mock hosts and synthetic fields; no ParFlow."""
import os

import numpy as np
import pytest

from test_w4b_extensions import _ladder                              # noqa: E402


def _g():
    _ladder()
    import w4b1g as g
    return g


# ---- (i) the overlandsum meter -------------------------------------------------------------------------------------
def _write_overland(tmp_path, name, arrays):
    from parflow.tools.io import write_pfb
    for i, a in enumerate(arrays, start=1):
        write_pfb(str(tmp_path / f"{name}.out.overlandsum.{i:05d}.pfb"), np.asarray(a, float)[None], dx=1.0, dy=1.0, dz=1.0)


def test_overland_intervals_lanes_and_interpolation(tmp_path):
    g = _g()
    rng = np.random.default_rng(3)
    ny, nx = 4, 5
    storm = [np.zeros((ny, nx)) for _ in range(3)]
    rec = [np.zeros((ny, nx)) for _ in range(2)]
    for a in storm + rec:
        a[-1, :] = rng.uniform(0.0, 1e-3, nx)                    # the edge row
    storm[1][0, 2] = 5e-4                                         # an off-row booking (reported, not a lane)
    _write_overland(tmp_path, "r_storm", storm)
    _write_overland(tmp_path, "r_rec", rec)
    edges, O = g.overland_intervals(str(tmp_path), [("r_storm", 0.0, 0.2), ("r_rec", 0.6, 0.15)])
    assert np.allclose(edges, [0.0, 0.2, 0.4, 0.6, 0.75, 0.9])
    assert O.shape == (5, ny, nx)
    gap, rest = [0, 1], [2, 3, 4]
    cg, cr = g.lane_cumulative(O, gap, ny - 1), g.lane_cumulative(O, rest, ny - 1)
    call = g.lane_cumulative(O, None, ny - 1)
    assert np.allclose(cg + cr, call)                             # disjoint lanes sum to the row
    assert call[-1] == pytest.approx(sum(a[-1].sum() for a in storm + rec), rel=1e-12)
    # inside an interval the outflow accrues at a uniform rate
    assert g.cum_at(0.3, edges, call) == pytest.approx(0.5 * (call[1] + call[2]), rel=1e-12)
    # the x-edge form reads the last column
    cx = g.lane_cumulative(O, None, nx - 1, axis="x")
    assert cx[-1] == pytest.approx(sum(a[:, -1].sum() for a in storm + rec), rel=1e-12)


def test_overland_intervals_rejects_gaps_and_misaligned_phases(tmp_path):
    g = _g()
    _write_overland(tmp_path, "s_storm", [np.zeros((2, 2))] * 2)
    os.remove(tmp_path / "s_storm.out.overlandsum.00001.pfb")
    with pytest.raises(ValueError):
        g.overland_intervals(str(tmp_path), [("s_storm", 0.0, 0.1)])
    _write_overland(tmp_path, "t_storm", [np.zeros((2, 2))] * 2)
    _write_overland(tmp_path, "t_rec", [np.zeros((2, 2))] * 2)
    with pytest.raises(ValueError):
        g.overland_intervals(str(tmp_path), [("t_storm", 0.0, 0.1), ("t_rec", 0.6, 0.1)])   # storm ends at 0.2, not 0.6


def test_band_rule_and_gate_T():
    g = _g()
    lo, hi = g.band_of(0.1617)                                    # the banked centre 0.77 x 0.210: [156.87, 166.53] L, outward
    assert lo == pytest.approx(0.1568, abs=1e-9) and hi == pytest.approx(0.1666, abs=1e-9)   # (the plan rounded to [157, 167])
    lo, hi = g.band_of(0.150)
    c = 0.150 / 0.210
    assert lo - 1e-12 <= (c - 0.1 * (1 - c)) * 0.210 <= lo + 1e-4 and hi - 1e-4 <= (c + 0.1 * (1 - c)) * 0.210 <= hi + 1e-12
    rains = dict(amp864=4.32, base=4.32)
    ok = g.gate_T(dict(amp864=1e-4, base=-2e-4), rains)
    assert ok["passes"]
    bad_run = g.gate_T(dict(amp864=5e-3, base=4.5e-3), rains)     # 1.2e-3 of the rain
    assert not bad_run["passes"] and bad_run["paired_ok"]
    bad_pair = g.gate_T(dict(amp864=2e-3, base=-2e-3), rains)     # each within 1e-3 x rain, but 4 L apart
    assert not bad_pair["passes"] and not bad_pair["paired_ok"]
    assert g.closure(1.0, 0.3, 0.05, 0.6) == pytest.approx(0.05)
