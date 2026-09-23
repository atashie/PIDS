"""Conductance cross-check form of the soil->fill leg (plan §3.3, clock engine only):
q = C_d k_r(psi_wall) (H_soil - h_i), C_d = K_s Omega / ell, Omega = 2 pi / ln(ell / r_w) per unit length.
The fill->soil leg is NOT this form (it is the sorptive clock): a negative drive returns 0 here."""
import numpy as np


def thiem_omega(ell, r_w):
    return 2.0 * np.pi / np.log(ell / r_w)


def gated_conductance_flux(psi_wall, z, h_i, Cd, kr, h_ae_f):
    """Volumetric rate per unit length INTO the fill (>= 0)."""
    if h_i > z:                                   # below the fill water level
        if psi_wall < h_ae_f:
            return 0.0                            # capillary barrier closed
        drive = (psi_wall + z) - h_i
        return Cd * kr * drive if drive > 0 else 0.0
    if psi_wall >= h_ae_f:                        # above: seepage into the dry fill
        return Cd * kr * (psi_wall - h_ae_f)
    return 0.0
