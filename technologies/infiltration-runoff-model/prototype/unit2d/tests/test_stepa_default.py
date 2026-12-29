"""Package 1 step A, test 1 (registration docs/plans/2026-12-29-package1-step-a-registration.md §3): the default surface
law gives the numbers that it gave before the head-driven law existed, bit for bit. The stored results were written from
the code of commit 621dc74, before any code change: python tests/test_stepa_default.py --write (it refuses to overwrite)."""
import json
import os
import sys
import tempfile

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import strip9  # noqa: E402
from solver import Settings  # noqa: E402

REF = os.path.join(HERE, "stepa_default_reference.npz")
RUNS = {
    "slope": dict(soil="clay", phases=[("storm", 0.5, 0.12), ("rec", 0.0, 0.03)], slope=0.1, sheet_slope=0.1,
                  anchor="last_nine", features=True),
    "level": dict(soil="loam", phases=[("storm", 0.5, 0.12), ("rec", 0.0, 0.03)], slope=0.0, sheet_slope=0.02,
                  anchor="today", features=False),
}
SUMMARY_KEYS = ("readings", "units", "site", "worst_imbalance_L", "unit_rain_L", "unit_gross_in_L", "outlet_L",
                "outlet_peak_rate", "steps", "accepted", "failed", "failed_by_reason", "outcome", "t_end")


def small_run(name, root):
    """One stored case: two F0 units through strip9.run; returns every series, the end state, the start and the summary."""
    kw = dict(RUNS[name])
    d = os.path.join(root, name)
    strip9.run(d, kw.pop("soil"), kw.pop("phases"), "F0", "inhouse", 5e-4, Settings(), n_units=2, kind="test", **kw)
    out = {f"series_{k}": v for k, v in np.load(os.path.join(d, "series.npz")).items()}
    out["end_u"] = np.load(os.path.join(d, "last_accepted.npz"))["u"]
    out["start_u"] = np.load(os.path.join(d, "start.npz"))["u"]
    s = strip9.load_summary(d)
    out["summary_json"] = np.array(json.dumps({k: s[k] for k in SUMMARY_KEYS}, sort_keys=True))
    return out


@pytest.mark.parametrize("name", list(RUNS))
def test_the_default_surface_law_is_unchanged_bit_for_bit(name, tmp_path):
    ref = np.load(REF)
    want = {k.split("/", 1)[1]: ref[k] for k in ref.files if k.startswith(name + "/")}
    got = small_run(name, str(tmp_path))
    assert sorted(got) == sorted(want)
    for k, v in want.items():
        assert got[k].dtype == v.dtype and got[k].shape == v.shape and got[k].tobytes() == v.tobytes(), k


def test_the_stored_runs_pond():
    """The stored cases send water over the surface, so they test the surface law."""
    ref = np.load(REF)
    for name in RUNS:
        assert ref[f"{name}/series_outlet"][-1] > 0.0 and ref[f"{name}/series_pond"].max() > 0.0, name


if __name__ == "__main__":
    if sys.argv[1:] != ["--write"]:
        raise SystemExit(__doc__)
    if os.path.exists(REF):
        raise SystemExit(f"{REF} exists and is not rewritten")
    with tempfile.TemporaryDirectory() as root:
        arrays = {f"{n}/{k}": v for n in RUNS for k, v in small_run(n, root).items()}
    np.savez_compressed(REF, **arrays)
    print(REF, len(arrays))
