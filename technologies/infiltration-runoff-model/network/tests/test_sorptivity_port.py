"""W2-port: the clock port reproduces the Phase-3 gate on the copied resolved fixtures."""
from pathlib import Path

import numpy as np
import pytest

from pids_network.exchange.vg import VanGenuchten
from pids_network.exchange.sorptivity import F_cylindrical, parlange_sorptivity, rel_l2, sorptive_clock

DATA = Path(__file__).parent / "data"
R_W = 0.05
SOILS = {
    "SAND": VanGenuchten(theta_r=0.045, theta_s=0.43, alpha=14.5, n=2.68, Ks=7.13, h_s=-0.02),
    "LOAM": VanGenuchten(theta_r=0.078, theta_s=0.43, alpha=3.6, n=1.56, Ks=0.25, h_s=-0.02),
    "SILT": VanGenuchten(theta_r=0.034, theta_s=0.46, alpha=1.6, n=1.37, Ks=0.06, h_s=-0.02),
    "CLAY": VanGenuchten(theta_r=0.068, theta_s=0.38, alpha=0.8, n=1.09, Ks=0.048, h_s=-0.02),
    "GRAVEL": VanGenuchten(theta_r=0.030, theta_s=0.38, alpha=20.0, n=3.00, Ks=500.0, h_s=-0.02),
    "TIGHTCLAY": VanGenuchten(theta_r=0.100, theta_s=0.45, alpha=0.50, n=1.10, Ks=1.0e-3, h_s=-0.02),
}
EXPECT = {"SAND": 0.0097, "LOAM": 0.0044, "SILT": 0.0014}      # Phase-3 record, tunnel


def _clock(name, t, F):
    s = SOILS[name]
    S = parlange_sorptivity(s, -1.0, 0.0)
    dth = abs(float(s.theta(0.0) - s.theta(-1.0)))
    return sorptive_clock(t, S, dth, R_W, F)


@pytest.mark.parametrize("name", ["SAND", "LOAM", "SILT"])
def test_disperse_tunnel_gate_reproduced(name):
    d = np.load(DATA / "m4_phase1b_disperse_refs.npz")
    t, I = d[f"{name}_t"], d[f"{name}_tunnel_I"]
    err = rel_l2(_clock(name, t, F_cylindrical), I)
    assert err <= 0.05
    assert err == pytest.approx(EXPECT[name], abs=0.0015)       # the port is the same code


@pytest.mark.parametrize("name", ["SAND", "LOAM", "SILT"])
def test_planar_clock_fails(name):
    d = np.load(DATA / "m4_phase1b_disperse_refs.npz")
    t, I = d[f"{name}_t"], d[f"{name}_tunnel_I"]
    Im = _clock(name, t, lambda z: 1.0)
    assert rel_l2(Im, I) > 0.05 and Im[-1] < I[-1]


@pytest.mark.parametrize("name", ["GRAVEL", "TIGHTCLAY"])
def test_extended_range(name):
    d = np.load(DATA / "m4_extended_range_refs.npz")
    t, I = d[f"{name}_t"], d[f"{name}_tunnel_I"]
    assert rel_l2(_clock(name, t, F_cylindrical), I) <= 0.05
