"""Arm B (architecture comparison registration, 2026-12-14): the prototype's import paths. The prototype reads the
existing code and edits none of it."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
for p in (HERE, os.path.join(ROOT, "network"), os.path.join(ROOT, "parflow", "cases")):
    if p not in sys.path:
        sys.path.insert(0, p)
