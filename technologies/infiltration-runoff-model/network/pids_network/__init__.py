"""pids_network -- the represented PIDS feature network (plan 2026-09-23, §3.2, §3.4, W1).

Engine-agnostic (numpy/scipy only). A network of 1-D segments (channel reaches, tunnels) carried as
explicit stored-volume state with head-driven saturated Darcy flow along the fill, free outfalls,
capped storage with overflow, a mass ledger, and the sump drain/capacity rules of §3.4. Wall
exchange with the host soil is an EXTERNAL rate supplied per segment (W2 provides it).
"""
from .geometry import Segment, channel_chain
from .graph import Network
from .outlets import Blocked, FreeOutfall
from .solver import NetworkSolver, Result
from .ledger import Ledger
from . import sump

__all__ = ["Segment", "channel_chain", "Network", "Blocked", "FreeOutfall", "NetworkSolver",
           "Result", "Ledger", "sump"]
