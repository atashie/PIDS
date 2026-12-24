"""The slope in the run code (registration 68de303 §2.1, §2.2, §4 J0, J1 (e), (h)), written before the code: the inputs
reach the model and are recorded; chain unit k starts at the offset k - 1; the chain balance takes every unit's own start;
the strip's plane meters on a constructed gradient; the command lines."""
import json
import os
import runpy
import sys
import time

import numpy as np
import pytest

import case
import mesh as ms
from model import Model
from solver import Settings

import chain9
import strip9
import unitrun

PH = [("storm", 0.5, 0.02), ("rec", 0.0, 0.01)]
S10 = 0.10


def _calls(monkeypatch, module):
    """Record every start-state call (the model's slope and sheet slope, the offset) made through `module`'s case."""
    seen, real = [], case.initial_state

    def spy(model, x0=0.0, z_table=case.Z_WT):                      # z_table: registration d4df945 §2.2 (default today's)
        assert z_table == case.Z_WT
        seen.append((model.slope, model.sheet_slope, x0))
        return real(model, x0, z_table)
    monkeypatch.setattr(module.case, "initial_state", spy)
    return seen


def test_a_unit_takes_the_slope_the_sheet_and_its_offset(tmp_path, monkeypatch):
    seen = _calls(monkeypatch, unitrun)
    d = str(tmp_path / "u")
    s = unitrun.run(d, "loam", "unit", PH, "F0", "inhouse", 5e-4, Settings(), kind="test", slope=S10, sheet_slope=S10, x0=3.0)
    assert s["outcome"] == "completed" and seen == [(S10, S10, 3.0)]
    st = json.load(open(os.path.join(d, "settings.json")))
    assert (st["slope"], st["sheet_slope"], st["x0"]) == (S10, S10, 3.0)


def test_a_chain_gives_unit_k_the_offset_k_minus_1_and_its_h0_takes_each_start(tmp_path, monkeypatch):
    """J1 (h)'s construction in the chain, and J0's chain balance at S = 0.10: every unit's own start storage (one start for
    all nine would leave the difference of the starts as an imbalance)."""
    seen = _calls(monkeypatch, unitrun)
    d = str(tmp_path / "c3")
    res = chain9.run_chain(d, "loam", PH, "F0", "inhouse", Settings(), n_units=3, kind="test", slope=S10, sheet_slope=S10)
    assert res["outcome"] == "completed" and (res["slope"], res["sheet_slope"]) == (S10, S10)
    assert seen == [(S10, S10, 0.0), (S10, S10, 1.0), (S10, S10, 2.0)]
    for k in (1, 2, 3):
        st = json.load(open(os.path.join(d, f"u{k}", "settings.json")))
        assert (st["slope"], st["sheet_slope"], st["x0"]) == (S10, S10, float(k - 1))
    monkeypatch.undo()
    h0 = chain9.h0_chain(d)
    assert h0["ok"], h0
    assert h0["chain_balance_frac"] < 1e-6 and h0["transfer_worst_L"] < 1e-6
    one = Model(case.make_mesh("F0"), "loam", True, "inhouse", 5e-4, slope=S10, sheet_slope=S10)
    s = [float(sum(x.sum() for x in one.storage(case.initial_state(one, k)[:one.nc]))) for k in (0, 2)]
    assert abs(s[1] - s[0]) * 1000.0 > 1.0                           # the starts differ by more than 1 L/m


def test_an_archived_level_chain_reads_as_before(tmp_path):
    """A chain.json without the slope fields (every archived chain) is read as level with the sheet at 0.02."""
    d = str(tmp_path / "c2")
    chain9.run_chain(d, "loam", PH, "F0", "inhouse", Settings(), n_units=2, kind="test")
    ch = json.load(open(os.path.join(d, "chain.json")))
    assert (ch["slope"], ch["sheet_slope"]) == (0.0, 0.02)
    for k in ("slope", "sheet_slope"):
        del ch[k]
    json.dump(ch, open(os.path.join(d, "chain.json"), "w"))
    h0 = chain9.h0_chain(d)
    assert h0["ok"] and h0["chain_balance_frac"] < 1e-6


def test_a_strip_takes_the_slope_and_the_strip_s_x(tmp_path, monkeypatch):
    seen = _calls(monkeypatch, strip9)
    d = str(tmp_path / "s")
    s = strip9.run(d, "loam", PH, "F0", "inhouse", 5e-4, Settings(), n_units=3, kind="test", slope=S10, sheet_slope=S10)
    assert s["outcome"] == "completed" and seen == [(S10, S10, 0.0)]
    st = json.load(open(os.path.join(d, "settings.json")))
    assert (st["slope"], st["sheet_slope"]) == (S10, S10)
    w = s["worst_imbalance_L"]
    assert w["domain"] < 1e-5 * s["rain_L"] and max(w["unit"]) < 1e-5 and max(w["fill"]) < 1e-6


def test_the_strip_plane_meters_on_a_constructed_gradient():
    """J1 (e): equal p in every cell of a three-unit strip at S = 0.10, a dry surface: the gradient across each plane is the
    slope's. The meters' gross flow each way and net through the planes x = 1, 2 m equal the sums of the hand face fluxes
    T kr S dx times dt (downslope: all positive); unit 1's region loses that water, unit 3's gains it, unit 2's passes it."""
    sm = strip9.StripMesh(ms.family("F", 0), 3)
    mod = Model(sm, "loam", False, "inhouse", 5e-4, slope=S10, sheet_slope=S10)
    u = np.full(mod.n, -0.5)
    u[mod.nc:] = -2.0
    mod.residual(u, u, 1e-3, 0.0, 0.0, jac=False)
    met = strip9.StripMeters(mod, sm, u)
    dt = 1e-3
    met.accept(0.0, dt, u, u, 0.0)
    Ks, kr = 0.25, float(mod.cur[0].kr(np.array([-0.5]))[0][0])
    hands = []
    for k in (1, 2):
        f = sm.plane_faces(mod, k)
        ia, ib = mod.fa[f] % sm.nx, mod.fb[f] % sm.nx
        j = mod.fa[f] // sm.nx
        T = sm.dz[j] / (0.5 * sm.dx[ia] / Ks + 0.5 * sm.dx[ib] / Ks)
        hand = float((T * kr * S10 * (sm.xc[ib] - sm.xc[ia])).sum()) * dt
        hands.append(hand)
        assert hand > 0.0
        assert met.pl["sub_pos"][k] == pytest.approx(hand, rel=1e-12) and met.pl["sub_neg"][k] == 0.0
    imb = np.array(met.rows[-1]["unit_imb"])                          # no storage change: the region's net inflow
    assert imb[0] == pytest.approx(-hands[0], rel=1e-12) and imb[2] == pytest.approx(hands[1], rel=1e-12)
    assert abs(imb[1]) <= 1e-12 * hands[0]


class _Stop(Exception):
    pass


def _cli(monkeypatch, tmp_path, script, args):
    """Run a script's command line up to its start state: the model it builds and the offset it passes (nothing is run)."""
    import model as model_module
    seen = {}

    class Fake:
        def __init__(self, *a, **k):
            seen.update(k)
    def stop(m, x0=0.0, z_table=case.Z_WT):
        seen["x0"], seen["z_table"] = x0, z_table
        raise _Stop
    monkeypatch.setattr(model_module, "Model", Fake)
    monkeypatch.setattr(case, "initial_state", stop)
    monkeypatch.setattr(sys, "argv", [script, str(tmp_path / script)] + args)
    with pytest.raises(_Stop):
        runpy.run_path(os.path.join(os.path.dirname(chain9.__file__), script), run_name="__main__")
    return seen


def test_the_command_lines_take_the_slope(tmp_path, monkeypatch):
    k = _cli(monkeypatch, tmp_path, "unitrun.py", ["--soil", "loam", "--mesh", "F0", "--slope", "0.1", "--sheet-slope", "0.1",
                                                   "--x0", "2"])
    assert (k["slope"], k["sheet_slope"], k["x0"]) == (0.1, 0.1, 2.0)
    k = _cli(monkeypatch, tmp_path, "strip9.py", ["--soil", "loam", "--unit-mesh", "F0", "--slope", "0.1", "--sheet-slope",
                                                  "0.1"])
    assert (k["slope"], k["sheet_slope"], k["x0"]) == (0.1, 0.1, 0.0)
    for args, want in ((["--slope", "0.1", "--sheet-slope", "0.1", "--cap-s", "7200"], (0.1, 0.1, 7200.0)),
                       ([], (0.0, 0.02, chain9.CAP_S))):                 # the defaults: level, the sheet at 0.02
        seen = []
        monkeypatch.setattr(unitrun, "run", lambda out, *a, deadline=None, **k: seen.append(dict(k, left=deadline - time.time()))
                            or dict(outcome="completed", wall_s=0.0, accepted=0, failed=0))
        monkeypatch.setattr(unitrun, "outflow_source", lambda d: None)
        monkeypatch.setattr(sys, "argv", ["chain9.py", str(tmp_path / f"c{len(args)}"), "--soil", "loam", "--mesh", "F0",
                                          "--n-units", "2"] + args)
        runpy.run_path(os.path.join(os.path.dirname(chain9.__file__), "chain9.py"), run_name="__main__")
        assert [(x["slope"], x["sheet_slope"], x["x0"]) for x in seen] == [want[:2] + (0.0,), want[:2] + (1.0,)]
        assert all(abs(x["left"] - want[2]) < 5.0 for x in seen)
