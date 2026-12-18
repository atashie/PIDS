"""Tests of the unit-cascade driver's source handling (registration 2026-12-18 §9.3)."""
import numpy as np
import pytest

import unitcascade as ucs


def test_snapped_source_keeps_every_volume_and_the_step_edges():
    dts = [0.00065, 0.000845, 7.14025e-05, 4.225e-05, 0.0025, 3.90625e-05]
    src = [dict(phase="storm", rain=0.5, dt=d, Q=0.1 * (k + 1)) for k, d in enumerate(dts)]
    out = ucs.snap_source(src)
    edges = np.cumsum([0.0] + dts)
    new_edges = np.cumsum([0.0] + [s["dt"] for s in out])
    assert np.abs(new_edges - edges).max() <= 5e-10 + 1e-18                     # each edge within half a base unit
    for s in out:                                                                # every step a multiple of the base unit
        assert abs(s["dt"] / ucs.BASE_UNIT - round(s["dt"] / ucs.BASE_UNIT)) < 1e-6
    for a, b in zip(src, out):                                                   # every step's volume kept exactly
        assert b["Q"] * b["dt"] == pytest.approx(a["Q"] * a["dt"], rel=1e-12)
        assert b["phase"] == a["phase"] and b["rain"] == a["rain"]
