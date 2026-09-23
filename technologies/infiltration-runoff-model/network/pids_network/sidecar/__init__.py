"""Sequential sidecar (plan §3.4-§3.7): the engine-agnostic chunk driver that couples the network to a
host through a small Host interface, plus the distribution kernel, the chunk-length rule, a mock host
for the mechanics tests, and ParFlow binary I/O."""
from .pfb import read_pfb, write_pfb
from .kernel import Kernel, drain_limit
from .chunking import chunk_length
from .host import MockHost
from .coupler import Coupler, CouplerResult

__all__ = ["read_pfb", "write_pfb", "Kernel", "drain_limit", "chunk_length", "MockHost", "Coupler", "CouplerResult"]
