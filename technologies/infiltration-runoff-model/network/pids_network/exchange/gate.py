"""The plan §3.3 wall partition (rev. 3 R3-3): what boundary condition the soil sees at a point of the
feature wall at elevation z when the fill's free surface stands at h_i."""
H_AE_SAND = -1.0 / 14.5      # air-entry head of the Carsel-Parrish sand fill, -1/alpha_f [m]


def wall_condition(h_i, z, psi_soil_wall, h_ae_f=H_AE_SAND):
    """('head', psi_w) below the fill water level (both legs; the sub-model solves the direction);
    ('seepage', h_ae_f) above it where the soil at the wall has reached the fill's air entry (soil->fill
    only); ('noflow', None) above it otherwise (the coarse fill is a capillary barrier)."""
    if h_i > z:
        return ("head", h_i - z)
    if psi_soil_wall >= h_ae_f:
        return ("seepage", h_ae_f)
    return ("noflow", None)
