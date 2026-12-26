import os
import sys
import types

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROTO = os.path.dirname(PKG)
sys.path[:0] = [PKG, os.path.join(PROTO, "unit2d"), os.path.join(PROTO, "..", "parflow", "cases")]
# The vendored mesh tool imports the Exodus wrapper at import; only its writer uses it, and no host test calls the writer.
sys.modules.setdefault("exodus3", types.ModuleType("exodus3"))
