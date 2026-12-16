"""pmono.stepper: Newton with a line search, the step rule (registration §5 ladder; §6.1 D5 rule), the meters."""
import numpy as np
import pytest

from pmono.host import Host
from pmono.stepper import Integrator, StepRule, Stall
from test_host import small_box


def column(Ks=None, nz=10):
    return Host(small_box(soil="loam", nx=2, ny=2, nz=nz, dz=np.full(nz, 0.05), Ks=Ks))


def books(it, rec0, rec):
    """rain in - storage change - pond change - outflow, with and without the specific-storage store."""
    out = sum(np.sum(v) for v in rec["out"].values()) - sum(np.sum(v) for v in rec0["out"].values())
    d_soil, d_ss, d_pond = (rec[k] - rec0[k] for k in ("soil", "ss", "pond"))
    rain = rec["rain"] - rec0["rain"]
    return rain - d_soil - d_pond - out, rain - d_soil - d_ss - d_pond - out


def test_infiltration_closes_its_books_and_lands_on_the_times():
    h = column()
    it = Integrator(h, np.full(h.shape, -1.0), rain=lambda t: 0.5, rule=StepRule())
    rec0 = it.record()
    times = [0.0, 0.01, 0.025, 0.05]
    recs = [it.advance_to(t1, cap=(t1 - t0) / 32) for t0, t1 in zip(times[:-1], times[1:])]
    assert [r["t"] for r in recs] == times[1:]
    _, full = books(it, rec0, recs[-1])
    assert abs(full) <= recs[-1]["steps"] * 4 * 1e-9                  # each step closes to its Newton tolerance
    assert recs[-1]["rain"] == pytest.approx(0.5 * 0.05 * h.box.area * 4, rel=1e-12)
    assert recs[-1]["max_step"] <= 0.025 / 32 * (1 + 1e-12)                  # the largest interval's cap
    assert recs[-1]["failures"] == 0 and recs[-1]["newton"] >= recs[-1]["steps"]


def test_ponding_runoff_leaves_by_the_north_edge_only():
    h = column(Ks=1e-4)
    it = Integrator(h, np.full(h.shape, -0.5), rain=lambda t: 0.5, rule=StepRule())
    rec0 = it.record()
    rec = it.advance_to(0.05, cap=0.05 / 32)
    assert rec["pond"] > 0 and np.sum(rec["out"]["north"]) > 0
    assert all(np.sum(rec["out"][k]) == 0 for k in ("south", "east", "west"))
    _, full = books(it, rec0, rec)
    assert abs(full) <= rec["steps"] * 4 * 1e-9


def test_steps_respect_the_cap_and_growth():
    h = column()
    it = Integrator(h, np.full(h.shape, -1.0), rain=lambda t: 0.5, rule=StepRule(first=1e-5, growth=1.3))
    rec = it.advance_to(0.004, cap=0.004 / 32)
    s = np.array(it.step_log)
    assert s[0] == pytest.approx(1e-5)
    assert np.all(s[1:-1] <= s[:-2] * 1.3 + 1e-15) and np.all(s <= 0.004 / 32 + 1e-15)
    assert rec["t"] == 0.004


def test_a_rain_switch_inside_an_interval_is_refused():
    h = column()
    it = Integrator(h, np.full(h.shape, -1.0), rain=lambda t: 0.5 if t < 0.003 else 0.0, rule=StepRule(), switches=(0.003,))
    with pytest.raises(ValueError):
        it.advance_to(0.004, cap=1e-4)


def test_newton_failure_halves_the_step_then_stalls_at_the_floor():
    h = column()
    it = Integrator(h, np.full(h.shape, -1.0), rain=lambda t: 0.5, rule=StepRule(max_newton=0))
    with pytest.raises(Stall) as e:
        it.advance_to(0.01, cap=1e-3)
    assert e.value.h < 1e-7 and e.value.t == 0.0


def test_one_injected_failure_is_recovered_by_halving(monkeypatch):
    h = column()
    it = Integrator(h, np.full(h.shape, -1.0), rain=lambda t: 0.5, rule=StepRule())
    real, calls = it.newton, []

    def flaky(*a, **k):
        calls.append(1)
        return None if len(calls) == 3 else real(*a, **k)
    monkeypatch.setattr(it, "newton", flaky)
    rec = it.advance_to(0.002, cap=1e-4)
    assert rec["failures"] == 1 and rec["t"] == 0.002
    s = it.step_log
    assert s[2] == pytest.approx(s[1] * 1.3 / 2)                       # the third step was halved after the failure


def test_failures_are_logged_with_time_and_reason():
    h = column()
    it = Integrator(h, np.full(h.shape, -1.0), rain=lambda t: 0.5, rule=StepRule(max_newton=0))
    with pytest.raises(Stall) as e:
        it.advance_to(0.01, cap=1e-3)
    log = it.fail_log
    assert len(log) == it.failures and all(x[2] == "max_newton" and x[0] == 0.0 for x in log)
    assert [x[1] for x in log[:3]] == pytest.approx([1e-5, 5e-6, 2.5e-6])
    assert e.value.fail_log == log[-30:]


# ---- the interval rung (registration §6.2: one redo of a stalled interval with a max-norm Armijo line search at the same tol) ----
def _march(rule, times=(0.0, 0.002, 0.005, 0.01)):
    h = column()
    it = Integrator(h, np.full(h.shape, -1.0), rain=lambda t: 0.5, rule=rule)
    recs = [it.advance_to(t1, cap=(t1 - t0) / 32) for t0, t1 in zip(times[:-1], times[1:])]
    return it, recs


def test_rung_leaves_the_path_bit_identical_when_no_interval_stalls():
    a, ra = _march(StepRule())
    b, rb = _march(StepRule(rung="max"))
    assert np.array_equal(a.p, b.p)
    assert a.step_log == b.step_log and a.its_log == b.its_log and a.fail_log == b.fail_log
    assert [r["newton"] for r in ra] == [r["newton"] for r in rb] and b.rung_log == []


def test_max_norm_line_search_converges():
    a, _ = _march(StepRule(norm="max"))
    assert a.t == 0.01 and a.failures == 0


def test_a_stalled_interval_is_redone_once_with_the_max_norm():
    h = column()
    it = Integrator(h, np.full(h.shape, -1.0), rain=lambda t: 0.5, rule=StepRule(rung="max"))
    real = it.newton

    def fails_on_l2_in_the_second_interval(p, old, dt, rain):
        if it._norm == "l2" and it.t >= 0.002 - 1e-12:
            it.last_fail = ("line_search", 1.0, 1)
            return None
        return real(p, old, dt, rain)
    it.newton = fails_on_l2_in_the_second_interval
    it.advance_to(0.002, cap=0.002 / 32)
    n_traj = len(it.step_log)
    rec = it.advance_to(0.005, cap=0.003 / 32)
    assert rec["t"] == 0.005 and it._norm == "l2"                                 # no carry
    assert len(it.rung_log) == 1
    u = it.rung_log[0]
    assert (u["t0"], u["T"], u["norm"]) == (0.002, 0.005, "max")
    assert u["stalled_pass"]["steps"] == 0 and u["stalled_pass"]["failures"] >= 1
    assert u["rung_pass"]["steps"] == len(it.step_log) - n_traj > 0
    assert all(x[2].startswith("rung:") for x in it.fail_log if x[0] >= 0.002 and it.fail_log.index(x) >= u["stalled_pass"]["failures"])
    it.advance_to(0.01, cap=0.005 / 32)                                          # the next interval starts on l2 again, and stalls again
    assert len(it.rung_log) == 2


def test_a_stall_in_the_redo_is_a_stall():
    h = column()
    it = Integrator(h, np.full(h.shape, -1.0), rain=lambda t: 0.5, rule=StepRule(rung="max", max_newton=0))
    with pytest.raises(Stall):
        it.advance_to(0.002, cap=1e-4)
    assert len(it.rung_log) == 1 and it.rung_log[0]["rung_pass"]["stalled"] and it._norm == "l2"


# ---- coupled-run options (off by default: the D5 path is unchanged) ----
def test_stretch_removes_slivers_below_the_floor():
    h = column()
    a = Integrator(h, np.full(h.shape, -1.0), rain=lambda t: 0.5, rule=StepRule())
    b = Integrator(h, np.full(h.shape, -1.0), rain=lambda t: 0.5, rule=StepRule(stretch=True))
    times = np.array([0.0, 0.0011, 0.00234, 0.0041])
    for t0, t1 in zip(times[:-1], times[1:]):
        a.advance_to(t1, cap=(t1 - t0) / 7)
        b.advance_to(t1, cap=(t1 - t0) / 7)
    assert min(b.step_log) >= 1e-7
    assert max(b.step_log) <= max((t1 - t0) / 7 for t0, t1 in zip(times[:-1], times[1:])) + 1e-7
    assert b.t == a.t == 0.0041


def test_stretch_off_is_the_registered_rule():
    a, _ = _march(StepRule())
    b, _ = _march(StepRule(stretch=False))
    assert a.step_log == b.step_log and np.array_equal(a.p, b.p)


def test_on_accept_sees_every_accepted_step():
    h = column()
    it = Integrator(h, np.full(h.shape, -1.0), rain=lambda t: 0.5, rule=StepRule())
    seen = []
    it.on_accept = lambda x, t0, hs: seen.append((t0, hs))
    it.advance_to(0.002, cap=1e-4)
    assert [s[1] for s in seen] == it.step_log and [s[0] for s in seen] == it.t_log


def test_snapshot_hooks_roll_meters_back_with_a_discarded_pass():
    """A redo discards the stalled pass: a meter kept through on_accept must roll back with it (Codex's finding on c1run)."""
    h = column()
    it = Integrator(h, np.full(h.shape, -1.0), rain=lambda t: 0.5, rule=StepRule(rung="max"))
    acc = {"v": 0.0}
    it.on_accept = lambda x, t0, hs: acc.__setitem__("v", acc["v"] + hs)
    it.on_snapshot = lambda: dict(acc)
    it.on_restore = lambda tok: acc.update(tok)
    real = it.newton

    def fails_on_l2_late(p, old, dt, rain):
        if it._norm == "l2" and it.t >= 0.0015:
            it.last_fail = ("line_search", 1.0, 1)
            return None
        return real(p, old, dt, rain)
    it.newton = fails_on_l2_late
    it.advance_to(0.001, cap=1e-4)
    it.advance_to(0.002, cap=1e-4)
    assert len(it.rung_log) == 1 and it.rung_log[0]["stalled_pass"]["steps"] > 0
    assert acc["v"] == pytest.approx(sum(it.step_log)) and acc["v"] == pytest.approx(0.002)


def test_a_nonfinite_jacobian_raises_at_once_with_the_block_named():
    """The reviewer, 2026-12-16: a NaN Jacobian is a tooling error, raised at once (not halved to the floor)."""
    from pmono.stepper import NonFiniteJacobian
    h = column()
    real = h.residual

    def bad(p, old, dt, rain, src=None, jacobian=False):
        out = real(p, old, dt, rain, src=src, jacobian=jacobian)
        if jacobian:
            F, J = out
            J = J.tocsc(copy=True)
            J.data[0] = np.nan
            return F, J
        return out
    h.residual = bad
    h.row_block = lambda i: "testblock"
    it = Integrator(h, np.full(h.shape, -1.0), rain=lambda t: 0.5, rule=StepRule())
    with pytest.raises(NonFiniteJacobian) as e:
        it.advance_to(1e-4, cap=1e-5)
    assert "testblock" in str(e.value) and it.failures == 0
