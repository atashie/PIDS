"""W2 radial sub-model gates (pre-registration 2026-09-23 §3): ledger, Philip, disperse/drain references,
extended range, mesh self-consistency, V7 dry clay."""
from pathlib import Path

import numpy as np
import pytest

from pids_network.exchange.vg import VanGenuchten
from pids_network.exchange.radial import RadialRichards
from pids_network.exchange.sorptivity import F_cylindrical, parlange_sorptivity, rel_l2, sorptive_clock

DATA = Path(__file__).parent / "data"
R_W, R_OUT = 0.05, 0.55
SOILS = {
    "SAND": VanGenuchten(theta_r=0.045, theta_s=0.43, alpha=14.5, n=2.68, Ks=7.13, h_s=-0.02),
    "LOAM": VanGenuchten(theta_r=0.078, theta_s=0.43, alpha=3.6, n=1.56, Ks=0.25, h_s=-0.02),
    "SILT": VanGenuchten(theta_r=0.034, theta_s=0.46, alpha=1.6, n=1.37, Ks=0.06, h_s=-0.02),
    "CLAY": VanGenuchten(theta_r=0.068, theta_s=0.38, alpha=0.8, n=1.09, Ks=0.048, h_s=-0.02),
    "GRAVEL": VanGenuchten(theta_r=0.030, theta_s=0.38, alpha=20.0, n=3.00, Ks=500.0, h_s=-0.02),
    "TIGHTCLAY": VanGenuchten(theta_r=0.100, theta_s=0.45, alpha=0.50, n=1.10, Ks=1.0e-3, h_s=-0.02),
}
PF_CLAY = VanGenuchten(theta_r=0.098, theta_s=0.459, alpha=1.50, n=1.25, Ks=0.148, h_s=0.0)


def run_I(soil, psi_i, psi_wall, times, n=400, geometry="cylindrical", r_out=R_OUT, far="dirichlet"):
    """Cumulative uptake per unit wall area at the sample times (positive = into the soil)."""
    m = RadialRichards(soil, r_w=R_W, r_out=r_out, n=n, geometry=geometry)
    m.set_initial(psi_i)
    out = []
    for t in times:
        m.advance_to(t, wall=("head", psi_wall), far=(far, psi_i) if far == "dirichlet" else ("noflow", None))
        out.append(m.dS_per_wall)         # the references' I(t) = domain storage change per wall area
    return np.array(out), m


# ---------------------------------------------------------------------------
def test_ledger_closes_every_step():
    m = RadialRichards(SOILS["LOAM"], r_w=R_W, r_out=R_OUT, n=60)
    m.set_initial(-1.0)
    m.advance_to(2e-2, wall=("head", 0.0), far=("dirichlet", -1.0))
    assert m.max_ledger_error < 1e-8
    assert m.I_wall > 0 and abs(m.I_far) < 1e-6 * m.I_wall


def test_planar_sorption_matches_philip_early_time():
    s = SOILS["LOAM"]
    S = parlange_sorptivity(s, -1.0, 0.0)
    t = np.geomspace(1e-5, 2e-3, 8)
    I, _ = run_I(s, -1.0, 0.0, t, n=400, geometry="planar", r_out=R_W + 0.3)
    ratio = I / np.sqrt(t)
    assert np.all(np.abs(ratio / S - 1) < 0.05)


@pytest.mark.parametrize("name", ["SAND", "LOAM", "SILT"])
def test_disperse_tunnel_vs_resolved_reference(name):
    d = np.load(DATA / "m4_phase1b_disperse_refs.npz")
    t, Iref = d[f"{name}_t"], d[f"{name}_tunnel_I"]
    I, _ = run_I(SOILS[name], -1.0, 0.0, t, n=400)
    assert rel_l2(I, Iref) <= 0.05


def test_clay_disperse_reported():
    d = np.load(DATA / "m4_phase1b_disperse_refs.npz")
    t, Iref = d["CLAY_t"], d["CLAY_tunnel_I"]
    I, _ = run_I(SOILS["CLAY"], -1.0, 0.0, t, n=400)
    err = rel_l2(I, Iref)
    print(f"\nCLAY disperse sub-model rel-L2 = {err:.2%} (reported, not gated)")
    assert np.isfinite(err)


@pytest.mark.parametrize("name", ["SAND", "LOAM", "SILT"])
def test_drain_tunnel_vs_resolved_reference(name):
    d = np.load(DATA / "m4_phase1c_drain_refs.npz")
    t, Iref = d[f"{name}_t"], d[f"{name}_tunnel_I"]
    I, _ = run_I(SOILS[name], 0.0, -1.0, t, n=400)
    assert rel_l2(-I, Iref) <= 0.10          # drain: water leaves the soil -> I_wall negative


@pytest.mark.parametrize("name", ["GRAVEL", "TIGHTCLAY"])
def test_extended_range_vs_resolved_reference(name):
    d = np.load(DATA / "m4_extended_range_refs.npz")
    t, Iref = d[f"{name}_t"], d[f"{name}_tunnel_I"]
    I, _ = run_I(SOILS[name], -1.0, 0.0, t, n=400)
    assert rel_l2(I, Iref) <= 0.05


@pytest.mark.parametrize("case", ["loam_disperse", "loam_drain"])
def test_mesh_self_consistency_production_vs_fine(case):
    if case == "loam_disperse":
        t = np.load(DATA / "m4_phase1b_disperse_refs.npz")["LOAM_t"]; args = (-1.0, 0.0)
    else:
        t = np.load(DATA / "m4_phase1c_drain_refs.npz")["LOAM_t"]; args = (0.0, -1.0)
    I48, _ = run_I(SOILS["LOAM"], *args, t, n=48)
    I400, _ = run_I(SOILS["LOAM"], *args, t, n=400)
    assert rel_l2(I48, I400) <= 0.10


# ---------------------------------------------------------------------------
# V7: dry clay, psi_i = -150 m, wall ponded (psi = 0), r_w = 0.05 m, R_out = 1 m
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("name,soil", [("CP_CLAY", SOILS["CLAY"]), ("PF_CLAY", PF_CLAY)])
def test_v7_dry_clay_self_consistency_and_clock_report(name, soil):
    t = np.geomspace(1e-4, 1.0, 16)
    I48, _ = run_I(soil, -150.0, 0.0, t, n=48, r_out=1.0)
    I400, _ = run_I(soil, -150.0, 0.0, t, n=400, r_out=1.0)
    self_err = rel_l2(I48, I400)
    S = parlange_sorptivity(soil, -150.0, 0.0)
    dth = abs(float(soil.theta(0.0) - soil.theta(-150.0)))
    clock_err = rel_l2(sorptive_clock(t, S, dth, R_W, F_cylindrical), I400)
    print(f"\nV7 {name}: self-consistency N48 vs N400 = {self_err:.2%}; clock rel-L2 vs fine = {clock_err:.2%}; "
          f"I(1 d) = {I400[-1]:.4f} m; S = {S:.4f}, dtheta = {dth:.4f}")
    assert self_err <= 0.10
