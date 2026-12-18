"""Tests of the single-unit mesh and stall driver's pure parts (written before unitmesh.py)."""
import json
import re

import numpy as np
import pytest

import unitmesh as um


def test_levels():
    g = um.grid(1, 1)
    assert (g["nx"], g["nz"], g["dx"], g["dz"]) == (16, 48, 0.0625, 0.0625) and g["dz_layers"] is None
    g = um.grid(8, 2)
    assert (g["nx"], g["nz"], g["dx"], g["dz"]) == (128, 96, 0.0078125, 0.03125)
    for rx in (1, 2, 4, 8):                                           # the channel's walls and base on cell faces
        for rz in (1, 2, 4, 8):
            g = um.grid(rx, rz)
            assert 0.375 / g["dx"] == int(0.375 / g["dx"]) and 0.3125 / g["dz"] == int(0.3125 / g["dz"])


def test_graded_layers():
    g = um.grid(1, 1, graded=True)
    L = np.array(g["dz_layers"])
    assert g["nz"] == 51 and len(L) == 51 and L.sum() == pytest.approx(3.0)
    assert list(L[-4:]) == [0.03125, 0.015625, 0.0078125, 0.0078125] and np.all(L[:47] == 0.0625)
    assert L[-1] == 0.0625 / 8                                        # the top layer is the (8, 8) cell's depth
    assert L[-4:].sum() == 0.0625                                     # only the registered top cell is split
    assert g["dz"] == 0.0625 and g["z_top_nominal"] == pytest.approx(51 * 0.0625)
    assert list(g["dz_scale"]) == list(L / 0.0625)


def test_hydrostatic_start_from_physical_centres():
    for g in (um.grid(1, 1), um.grid(1, 1, graded=True), um.grid(2, 4)):
        P = um.ic_hydrostatic(g)
        L = np.full(g["nz"], g["dz"]) if g["dz_layers"] is None else np.array(g["dz_layers"])
        zc = np.cumsum(L) - L / 2
        assert P.shape == (g["nz"], 1, g["nx"])
        assert np.allclose(P[:, 0, 0], um.uc.Z_WT - zc)
        # ParFlow's vertical flux has (p_k - p_k+1) / sep - 1 with sep the distance between centres (nl_function_eval.c
        # 817-829): zero at this start
        sep = 0.5 * (L[:-1] + L[1:])
        assert np.allclose((P[:-1, 0, 0] - P[1:, 0, 0]) / sep - 1.0, 0.0)


def test_forcing_phases():
    ph = um.phases("long", fed=True)
    assert ph == [("storm", 0.5, 0.6, 0.25), ("rec", 0.0, 0.3, 0.0)]
    assert um.phases("two", fed=False) == [("s1", 0.5, 0.3, 0.0), ("gap", 0.0, 0.2, 0.0), ("s2", 0.5, 0.3, 0.0),
                                           ("rec", 0.0, 0.3, 0.0)]
    assert [p[3] for p in um.phases("two", fed=True)] == [0.25, 0.0, 0.25, 0.0]


def test_top_flux_keeps_the_run_on_volume_on_every_level():
    for rx in (1, 4):
        g = um.grid(rx, 1)
        a = um.top_flux(g, 0.5, 0.25)
        assert a.shape == (g["nz"], 1, g["nx"]) and np.all(a[:-1] == 0.0)
        assert np.all(a[-1, 0, 1:] == -0.5)
        extra = -(a[-1, 0, 0] + 0.5) * g["dx"] * g["dy"]
        assert extra == pytest.approx(0.25)                           # m^3/d per m on every level


def test_baselines_and_candidates():
    S = um.SETTINGS
    assert S["B0"]["keys"] == {} and S["B1"]["keys"] == {"Solver.Linear.MaxRestarts": 2}
    names = [n for n in S if re.fullmatch(r"C\d+", n)]              # the fourteen candidates, in the registered order
    assert names == [f"C{i}" for i in range(1, 15)]
    for n in names:                                                   # one change from B1 each
        s = S[n]
        assert s["base"] == "B1" and s["what"]
    assert S["C1"]["keys"] == {"Solver.Nonlinear.MaxIter": 600}
    assert S["C2"]["keys"] == {"Solver.Linear.KrylovDimension": 50, "Solver.Linear.MaxRestarts": 5}
    assert S["C3"]["keys"] == {"Solver.Linear.Preconditioner.PCMatrixType": "FullJacobian"}
    assert S["C4"]["keys"] == {"Solver.Nonlinear.EtaValue": 1e-5}
    assert S["C5"]["keys"] == {"Solver.Nonlinear.EtaChoice": "Walker1"}
    assert S["C6"]["dt_frac"] == 0.25                                 # 0.000625 d
    assert S["C7"]["substeps"] == 320
    assert S["C8"]["keys"] == {"Solver.MaxConvergenceFailures": 6} and S["C8"]["min_step_frac"] == 1 / 8
    assert S["C9"]["keys"] == {"Solver.Nonlinear.ResidualTol": 1e-7}
    assert S["C10"]["keys"] == {"Solver.Nonlinear.UseJacobian": False}
    assert S["C11"]["keys"] == {"Solver.Nonlinear.Globalization": "InexactNewton"}
    assert S["C12"]["relperm_table"] == dict(NumSamplePoints=20000, MinPressureHead=-10, InterpolationMethod="Spline")
    assert S["C13"]["bc"] == "OverlandKinematic" and S["C13"]["unfed_only"] and S["C13"]["diagnostic"]
    assert S["C14"]["specific_storage"] == 1e-4 and S["C14"]["diagnostic"]
    assert S["C12d"]["relperm_table"]["NumSamplePoints"] == 40000      # the doubling check of candidate 12
    assert S["C12e"]["relperm_table"]["NumSamplePoints"] == 80000      # and C12d against 80000 (reviewer's condition 4)


def test_written_keys_of_a_setting():
    """The keys that a setting writes over the B0 deck, merged from its base (a setting can sit on another)."""
    k = um.written_keys("C1")
    assert k == {"Solver.Linear.MaxRestarts": 2, "Solver.Nonlinear.MaxIter": 600}
    assert um.written_keys("B0") == {}
    assert um.written_keys("C2")["Solver.Linear.MaxRestarts"] == 5


def test_part_budget(tmp_path):
    led = tmp_path / "ledger.jsonl"
    assert um.budget_left(str(led), "S") == um.PART_CAP["S"]
    with open(led, "a") as f:
        f.write(json.dumps(dict(tag="a", part="S", wall_s=1000.0)) + "\n")
        f.write(json.dumps(dict(tag="b", part="M", wall_s=500.0)) + "\n")
    assert um.budget_left(str(led), "S") == um.PART_CAP["S"] - 1000.0
    assert um.budget_left(str(led), "M") == um.PART_CAP["package"] - 1500.0   # M is bounded by the package's 16 h
    assert um.PART_CAP["S"] == 3 * 3600 and um.PART_CAP["package"] == 16 * 3600


def test_tags():
    assert um.tag_of("unit", "clay", "long", 1, 1, False, False, "B0") == "unit_clay_long_unfed_l1x1_B0"
    assert um.tag_of("unit0", "clay", "long", 1, 8, False, True, "C3") == "unit0_clay_long_fed_l1x8_C3"
    assert um.tag_of("unit", "loam", "long", 1, 1, True, True, "B1") == "unit_loam_long_fed_graded_B1"
    assert um.tag_of("unit", "loam", "long", 2, 2, False, True, "B1", dt_frac=0.5, tol=1e-9) == \
        "unit_loam_long_fed_l2x2_B1_dt0.5_tol1e-09"


def test_the_two_combinations_named_by_the_reviewer():
    """§6 rule 2 (reviewer, 2026-12-18): K1 = C8 + C4 + C6, K2 = C8 + C12d, each one setting on B1."""
    S = um.SETTINGS
    k1, k2 = um.setting("K1"), um.setting("K2")
    assert S["K1"]["base"] == "B1" and S["K2"]["base"] == "B1"
    assert k1["keys"] == {"Solver.Linear.MaxRestarts": 2, "Solver.MaxConvergenceFailures": 6, "Solver.Nonlinear.EtaValue": 1e-5}
    assert k1["min_step_frac"] == S["C8"]["min_step_frac"] and k1["dt_frac"] == S["C6"]["dt_frac"]
    assert k2["keys"] == {"Solver.Linear.MaxRestarts": 2, "Solver.MaxConvergenceFailures": 6}
    assert k2["min_step_frac"] == S["C8"]["min_step_frac"] and k2["relperm_table"] == S["C12d"]["relperm_table"]


class _Keys:
    """A stand-in for a pftools Run: records every dotted key set on it."""

    def __init__(self, store=None, path=""):
        object.__setattr__(self, "_store", {} if store is None else store)
        object.__setattr__(self, "_path", path)

    def __getattr__(self, name):
        return _Keys(self._store, f"{self._path}.{name}" if self._path else name)

    def __setattr__(self, name, value):
        self._store[f"{self._path}.{name}" if self._path else name] = value


def test_a_table_setting_reaches_every_fill_of_the_strip():
    """S4 (d) runs the setting on the nine-unit strip: the relative-permeability table must be set on all nine fills."""
    r = _Keys()
    um.apply_setting(r, um.setting("K2"), True, n_fills=9)
    for k in ["domain"] + [f"fill{i}" for i in range(9)]:
        assert r._store[f"Geom.{k}.RelPerm.NumSamplePoints"] == 40000
    r = _Keys()
    um.apply_setting(r, um.setting("K2"), True)                      # one unit: one fill
    assert "Geom.fill0.RelPerm.NumSamplePoints" in r._store and "Geom.fill1.RelPerm.NumSamplePoints" not in r._store


def test_k2e_is_k2_with_the_80000_point_table():
    """K2's eligibility check (registration §2 S3 item 12; condition 4): K2 with the sample points doubled."""
    k2, k2e = um.setting("K2"), um.setting("K2e")
    assert um.SETTINGS["K2e"]["base"] == "B1"
    assert k2e["keys"] == k2["keys"] and k2e["min_step_frac"] == k2["min_step_frac"]
    assert k2e["relperm_table"] == um.SETTINGS["C12e"]["relperm_table"]
