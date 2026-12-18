"""V1: the meters close (registration 5df0baf §2.2 item 9)."""
import numpy as np
import pytest

import case
import mesh as ms
from meters import L, Meters
from model import Model
from solver import Settings, integrate


@pytest.mark.parametrize("mode,channels,fed", [("inhouse", True, True), ("inhouse", False, False), ("parflow", True, True)])
def test_meters_close(mode, channels, fed):
    m = ms.family("F", 0) if mode == "inhouse" else ms.uniform(1, 1)
    mod = Model(m, "loam", channels, mode, 5e-4)
    u0 = case.initial_state(mod)
    phases = [("storm", 0.5, 0.03, 0.25 if fed else 0.0), ("rec", 0.0, 0.02, 0.0)]
    mod.residual(u0, u0, 1e-6, 0.0, 0.0, jac=False)
    met = Meters(mod, u0)
    met.start(u0)
    ends = np.cumsum([p[2] for p in phases])

    def acc(t0, dt, u_old, u, k, iters, landing, block, *extra):
        name, rain, _d, Qin = phases[k]
        mod.residual(u, u_old, dt, rain, Qin, jac=False)
        met.accept(t0, dt, u_old, u, rain, Qin, k, iters, landing)
        if abs(t0 + dt - ends[k]) < 1e-12:
            met.reading(name)

    out, t, u = integrate(mod, u0, phases, Settings(), acc, lambda *a: None)
    assert out == "completed"
    s = met.summary()
    r = s["readings"]["rec"]
    assert s["worst_imbalance_L"]["unit"] < 1e-5 and s["worst_imbalance_L"]["fill"] < 1e-5
    assert sum(r["bins"]) == pytest.approx(r["C"] + r["I"] + r["I_ch"], abs=1e-9)
    last = met.rows[-1]
    assert sum(r["regions_change"].values()) == pytest.approx(L * (last["region_below"] + last["region_up"] + last["region_down"]
                                                                   + last["region_channel"])
                                                              - L * sum(met.stor0["regions"].values()), abs=1e-9)
    assert r["runon"] == pytest.approx(L * (0.25 * 0.03 if fed else 0.0), rel=1e-12)
    # the unit's balance in volumes: rain + run-on - outflow = change of storage and pond
    pond = met.rows[-1]["pond"]
    d = L * (sum(last[f"region_{k}"] for k in met.stor0["regions"]) - sum(met.stor0["regions"].values()) + pond - met._pond0)
    assert r["rain"] + r["runon"] - r["Q"] == pytest.approx(d, abs=1e-5)
    if channels:
        assert r["Xout"] - r["Xin"] == pytest.approx(r["Xnet"], abs=1e-9)
        assert r["Xwall_out"] + r["Xbase_out"] == pytest.approx(r["Xout"], abs=1e-9)


def _metered_run(mode, channels, fed, mesh=None):
    m = mesh or (ms.family("F", 0) if mode == "inhouse" else ms.uniform(1, 1))
    mod = Model(m, "loam", channels, mode, 5e-4)
    u0 = case.initial_state(mod)
    phases = [("storm", 0.5, 0.03, 0.25 if fed else 0.0), ("rec", 0.0, 0.02, 0.0)]
    mod.residual(u0, u0, 1e-6, 0.0, 0.0, jac=False)
    met = Meters(mod, u0)
    met.start(u0)
    ends = np.cumsum([p[2] for p in phases])

    def acc(t0, dt, u_old, u, k, iters, landing, block, *extra):
        name, rain, _d, Qin = phases[k]
        mod.residual(u, u_old, dt, rain, Qin, jac=False)
        met.accept(t0, dt, u_old, u, rain, Qin, k, iters, landing)
        if abs(t0 + dt - ends[k]) < 1e-12:
            met.reading(name)

    out, _t, u = integrate(mod, u0, phases, Settings(), acc, lambda *a: None)
    assert out == "completed"
    return mod, met, u0, u


@pytest.mark.parametrize("mode,channels,fed", [("inhouse", True, True), ("inhouse", True, False), ("inhouse", False, False),
                                               ("parflow", True, True)])
def test_applied_run_on_from_the_soil_side(mode, channels, fed):
    """Codex A2: the run-on taken in is rebuilt from the first column's top cell (its storage change plus its outflow through
    its subsurface faces) minus what the column's surface balance supplies without run-on (unitcell_read.applied_run_on).
    It equals the run-on to the solver's tolerance, and the gap is reported."""
    mod, met, _u0, _u = _metered_run(mode, channels, fed)
    s = met.summary()
    for name in ("storm", "rec"):
        r = s["readings"][name]
        assert r["runon_applied"] == pytest.approx(r["runon"], abs=1e-6)
        assert r["runon_gap"] == pytest.approx(r["runon"] - r["runon_applied"], abs=1e-12)
    if fed:
        assert s["readings"]["storm"]["runon_applied"] > 0.99 * L * 0.25 * 0.03
    assert s["worst_runon_gap_L"] < 1e-6


def test_applied_run_on_sees_a_missing_run_on():
    """The reconstruction is independent of the run-on term: a state solved without run-on, metered as if fed, shows the
    whole run-on as the gap."""
    mod, met, u0, _u = _metered_run("inhouse", True, False)
    met2 = Meters(mod, u0)
    met2.start(u0)
    u_old = u0
    from solver import newton
    st = Settings()
    ok, u1, *_ = newton(mod, u0, u0, 1e-3, 0.5, 0.0, st)
    assert ok
    mod.residual(u1, u0, 1e-3, 0.5, 0.0, jac=False)
    met2.accept(0.0, 1e-3, u_old, u1, 0.5, 0.25, 0, 1, False)        # metered with Q_in = 0.25 that was not applied
    assert met2.cum["runon"] == pytest.approx(0.25e-3)
    assert abs(met2.cum["runon_applied"]) < 1e-9
    assert met2.summary()["worst_runon_gap_L"] == pytest.approx(L * 0.25e-3, rel=1e-6)


@pytest.mark.parametrize("fed", [True, False])
def test_exchange_parts_and_storage_series_are_kept(fed):
    """Codex A6: wall-in and base-in are kept beside wall-out and base-out, and every accepted step's row carries the four X
    parts, the four regions' storage, the run-on and its applied part, and the state's extremes."""
    mod, met, _u0, _u = _metered_run("inhouse", True, fed)
    r = met.summary()["readings"]["rec"]
    assert r["Xwall_in"] + r["Xbase_in"] == pytest.approx(r["Xin"], abs=1e-12)
    assert (r["Xwall_out"] - r["Xwall_in"]) + (r["Xbase_out"] - r["Xbase_in"]) == pytest.approx(r["Xnet"], abs=1e-9)
    keys = {"Xout", "Xin", "Xwall_out", "Xwall_in", "Xbase_out", "Xbase_in", "Xnet", "runon", "runon_applied", "region_up",
            "region_channel", "region_down", "region_below", "S_min", "S_max", "p_min", "p_max", "ps_min", "ps_max",
            "deep_dp_max"}
    for row in met.rows:
        assert keys <= set(row)
        assert "regions" not in row                                  # flattened, so that every key is a series
    last = met.rows[-1]
    assert sum(last[f"region_{k}"] for k in ("up", "channel", "down", "below")) == pytest.approx(
        sum(met.model.storage(_u[:met.model.nc])[i].sum() for i in (0, 1)), rel=1e-12)


def test_admissibility_extremes_and_deep_pressure_change():
    """§3's admissibility report: the extremes of S and p over every accepted state, each with its cell and time; and the
    reviewer's B3: the largest change of p from the start in the cells whose centre is deeper than 1.53 m."""
    mod, met, u0, u = _metered_run("inhouse", True, True)
    s = met.summary()
    adm = s["admissibility"]
    p_all = np.array([r["p_min"] for r in met.rows])
    assert adm["p_min"]["value"] == pytest.approx(p_all.min())
    assert adm["S_max"]["value"] <= 1.0 + 1e-12 and adm["S_min"]["value"] > 0.0
    for k in ("S_min", "S_max", "p_min", "p_max", "ps_min", "ps_max", "h_min"):
        assert {"value", "cell", "t"} <= set(adm[k])
    deep = (3.0 - mod.z) > 1.53
    want = np.abs(u[:mod.nc][deep] - u0[:mod.nc][deep]).max()
    assert s["deep_dp_max"]["value"] >= want - 1e-15
    assert s["deep_dp_max"]["depth_m"] == 1.53
    assert (3.0 - mod.z[s["deep_dp_max"]["cell"]]) > 1.53
