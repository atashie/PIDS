"""The series run-on (chain registration 48e5bd2 §2.3), written before the code: each source step's volume is a constant rate
over that source step; receiver steps may subdivide a source step but never cross a source step end, a rain boundary or a
reading time; the proposed step is carried across source step ends; the step control restarts only at the storm's phase
boundaries. The six registered tests, and the carry."""
import numpy as np
import pytest

import case
import mesh as ms
import solver
from model import Model
from solver import Settings

import series_runon as sr

PH = [("storm", 0.5, 0.02), ("rec", 0.0, 0.01)]                    # short phases on F0: about a second per run


def _model(soil="loam"):
    return Model(ms.family("F", 0), soil, True, "inhouse", 5e-4)


def _run(source, phases=PH, st=None, soil="loam", newton=None, monkeypatch=None):
    mod = _model(soil)
    u0 = case.initial_state(mod)
    if newton is not None:
        monkeypatch.setattr(sr, "newton", newton)
    acc, fails = [], []

    def on_accept(t0, dt, u_old, u, k, iters, landing, block, nrm, info, Qin):
        acc.append(dict(t0=t0, dt=dt, t=t0 + dt, k=k, iters=iters, landing=landing, Qin=Qin, u=u.copy()))

    def on_fail(t0, dt, u_try, reason, iters, block, nrm=None, info=None):
        fails.append(dict(t0=t0, dt=dt, reason=reason))
    out, t, u = sr.integrate_series(mod, u0, phases, source, st or Settings(), on_accept, on_fail)
    return out, acc, fails, u


def _ends(acc):
    return [a["t"] for a in acc]


def _vol_by_interval(acc, edges):
    """The run-on volume the receiver took in over each source interval (edges with the start 0 implied)."""
    e = np.concatenate([[0.0], edges])
    v = np.zeros(len(edges))
    for a in acc:
        j = int(np.searchsorted(e, a["t0"], side="right")) - 1
        assert e[j] <= a["t0"] and a["t0"] + a["dt"] <= e[j + 1] + 1e-15      # no step crosses a source step end
        v[j] += a["Qin"] * a["dt"]
    return v


def _check_exact(acc, src):
    ends = _ends(acc)
    for edge in src.edges:                                           # every source step end is a receiver step end
        assert min(abs(np.array(ends) - edge)) == 0.0
    v = _vol_by_interval(acc, src.edges)
    want = np.array(src.rates) * np.diff(np.concatenate([[0.0], src.edges]))
    assert np.allclose(v, want, rtol=1e-12, atol=1e-18)              # each source volume enters over exactly its interval


def test_unequal_source_intervals():
    edges = [0.0013, 0.0021, 0.0090, 0.0091, 0.0150, 0.0200, 0.0300]
    src = sr.Source(edges, [0.20, 0.35, 0.10, 0.50, 0.05, 0.30, 0.02])
    out, acc, fails, _u = _run(src)
    assert out == "completed"
    _check_exact(acc, src)


def test_a_short_pulse():
    edges = [0.0100, 0.0100 + 2e-6, 0.0300]
    src = sr.Source(edges, [0.0, 5.0, 0.0])
    out, acc, _f, _u = _run(src)
    assert out == "completed"
    _check_exact(acc, src)
    pulse = [a for a in acc if a["Qin"] > 0]
    assert sum(a["Qin"] * a["dt"] for a in pulse) == pytest.approx(5.0 * 2e-6, rel=1e-12)


def test_gaps_of_zero_flow():
    edges = [0.004, 0.008, 0.012, 0.016, 0.030]
    src = sr.Source(edges, [0.3, 0.0, 0.3, 0.0, 0.0])
    out, acc, _f, _u = _run(src)
    _check_exact(acc, src)
    assert all(a["Qin"] == 0.0 for a in acc if 0.004 <= a["t0"] < 0.008 or 0.012 <= a["t0"])


def test_subdivision_after_a_rejected_step(monkeypatch):
    """A rejected attempt halves the step; the receiver still lands on every source step end and takes every volume."""
    calls = dict(n=0)
    real = solver.newton

    def flaky(model, u, u_old, dt, rain, Qin, st, timer=None, info=None, beat=None):
        calls["n"] += 1
        if calls["n"] in (5, 6, 12):                                 # three rejected attempts
            return False, u, 1, "iterations", "", 1.0
        return real(model, u, u_old, dt, rain, Qin, st, timer, info, beat)
    edges = [0.0013, 0.0051, 0.0300]
    src = sr.Source(edges, [0.2, 0.4, 0.1])
    out, acc, fails, _u = _run(src, newton=flaky, monkeypatch=monkeypatch)
    assert out == "completed" and len(fails) == 3
    for f in fails:                                                  # the retry is half the failed step, from the same start
        nxt = [a for a in acc if a["t0"] == f["t0"]][0]
        assert nxt["dt"] <= f["dt"] / 2.0 + 1e-18
    _check_exact(acc, src)


def test_run_on_continues_after_the_rain_stops():
    edges = [0.010, 0.020, 0.025, 0.030]                             # the source flows on into the recession (0.02 to 0.03 d)
    src = sr.Source(edges, [0.1, 0.3, 0.2, 0.05])
    out, acc, _f, _u = _run(src)
    _check_exact(acc, src)
    rec = [a for a in acc if a["k"] == 1]
    assert rec and all(a["Qin"] > 0 for a in rec)
    assert any(abs(a["t"] - 0.02) == 0.0 for a in acc)               # the rain boundary is a step end


def test_the_phase_constant_feed_of_the_trial_is_solver_integrate():
    """The trial's feed (0.25 during rain, zero otherwise, the phases' own boundaries) gives the same steps and states as
    solver.integrate, bit for bit."""
    mod = _model()
    u0 = case.initial_state(mod)
    ref = []
    phases_q = [(n, r, d, (0.25 if r > 0 else 0.0)) for n, r, d in PH]
    solver.integrate(mod, u0, phases_q, Settings(), lambda t0, dt, uo, u, k, it, land, blk, *x: ref.append((t0 + dt, dt, it, u.copy())),
                     lambda *a: None)
    src = sr.Source.phase_feed(PH, 0.25)
    out, acc, _f, _u = _run(src)
    assert out == "completed" and len(acc) == len(ref)
    for a, (t, dt, it, u) in zip(acc, ref):
        assert a["t"] == t and a["dt"] == dt and a["iters"] == it and np.array_equal(a["u"], u)


def test_the_proposed_step_is_carried_across_source_step_ends():
    """Steps shortened to land on source step ends do not reset or grow the step: the next free step equals the proposal
    made before the landings (the step control restarts only at the phases' own boundaries)."""
    edges = [0.0102, 0.0103, 0.0300]
    src = sr.Source(edges, [0.2, 0.2, 0.2])
    st = Settings()
    out, acc, _f, _u = _run(src, st=st)
    i = [n for n, a in enumerate(acc) if a["t"] == 0.0102][0]
    assert acc[i]["landing"] and not acc[i - 1]["landing"]
    proposal = min(acc[i - 1]["dt"] * solver.step_growth(acc[i - 1]["iters"], st), st.dt_max)
    assert acc[i + 1]["t"] == 0.0103                                 # the next source end, landed on too
    free = acc[i + 2]
    assert free["t0"] == 0.0103 and free["dt"] == proposal           # carried, not dt_start, not grown
