"""Wall exchange between a network segment and the host soil (plan §3.3, W2): van Genuchten soils,
the a-priori sorptive clock (port), a 1-D radial/planar Richards sub-model, the capillary-barrier
entry gate and the conductance cross-check form."""
from .vg import VanGenuchten
from .sorptivity import F_cylindrical, parlange_sorptivity, sorptive_clock, dIdt, rel_l2
from .radial import RadialRichards
from .gate import wall_condition, H_AE_SAND
from .conductance import gated_conductance_flux, thiem_omega

__all__ = ["VanGenuchten", "F_cylindrical", "parlange_sorptivity", "sorptive_clock", "dIdt", "rel_l2",
           "RadialRichards", "wall_condition", "H_AE_SAND", "gated_conductance_flux", "thiem_omega"]
