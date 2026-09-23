"""W2-gate: the §3.3 wall partition and the conductance cross-check form."""
import numpy as np
import pytest

from pids_network.exchange.gate import wall_condition, H_AE_SAND
from pids_network.exchange.conductance import gated_conductance_flux, thiem_omega
from pids_network.exchange.vg import VanGenuchten

LOAM = VanGenuchten(theta_r=0.078, theta_s=0.43, alpha=3.6, n=1.56, Ks=0.25, h_s=-0.02)


def test_air_entry_of_the_sand_fill():
    assert H_AE_SAND == pytest.approx(-1 / 14.5)


def test_below_water_level_is_a_head_condition():
    kind, val = wall_condition(h_i=1.2, z=1.0, psi_soil_wall=-0.5, h_ae_f=H_AE_SAND)
    assert kind == "head" and val == pytest.approx(0.2)


def test_above_water_level_dry_soil_is_no_flow():
    kind, _ = wall_condition(h_i=0.8, z=1.0, psi_soil_wall=-0.5, h_ae_f=H_AE_SAND)
    assert kind == "noflow"


def test_above_water_level_wet_soil_seeps_into_the_fill():
    kind, val = wall_condition(h_i=0.8, z=1.0, psi_soil_wall=-0.01, h_ae_f=H_AE_SAND)
    assert kind == "seepage" and val == pytest.approx(H_AE_SAND)


def test_gated_conductance_signs_and_gate():
    Cd = 0.25 * thiem_omega(ell=1.0, r_w=0.05) / 1.0
    # below h_i, soil head above the fill level and psi >= h_ae: soil -> fill (positive)
    q = gated_conductance_flux(psi_wall=-0.01, z=1.0, h_i=1.1, Cd=Cd, kr=1.0, h_ae_f=H_AE_SAND)
    assert q == 0.0        # fill head above the soil head: that is the fill->soil leg = the CLOCK, not this form (R3-3)
    q2 = gated_conductance_flux(psi_wall=0.3, z=1.0, h_i=1.1, Cd=Cd, kr=1.0, h_ae_f=H_AE_SAND)
    assert q2 == pytest.approx(Cd * (1.3 - 1.1)) and q2 > 0
    # dry soil at the wall: gate closed
    assert gated_conductance_flux(psi_wall=-0.5, z=1.0, h_i=1.1, Cd=Cd, kr=0.1, h_ae_f=H_AE_SAND) == 0.0
    # above the water level: seepage only if psi >= h_ae
    assert gated_conductance_flux(psi_wall=-0.5, z=1.2, h_i=1.1, Cd=Cd, kr=0.1, h_ae_f=H_AE_SAND) == 0.0
    q3 = gated_conductance_flux(psi_wall=-0.02, z=1.2, h_i=1.1, Cd=Cd, kr=0.9, h_ae_f=H_AE_SAND)
    assert q3 == pytest.approx(Cd * 0.9 * (-0.02 - H_AE_SAND)) and q3 > 0


def test_thiem_omega():
    assert thiem_omega(ell=1.0, r_w=0.05) == pytest.approx(2 * np.pi / np.log(20.0))
