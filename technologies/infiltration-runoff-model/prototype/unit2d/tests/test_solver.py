"""The nonlinear solver: the pseudo-transient fallback changes nothing where the line search never fails, and is logged."""
import numpy as np
import pytest

import case
import mesh as ms
from model import Model
from solver import Settings, integrate


def _run(st):
    mod = Model(ms.family("F", 0), "loam", True, "inhouse", 5e-4)
    u0 = case.initial_state(mod)
    seen = []
    out, t, u = integrate(mod, u0, [("storm", 0.5, 0.02, 0.25)], st,
                          lambda t0, dt, uo, uu, k, it, land, blk, *extra: seen.append((t0 + dt, it)), lambda *a: None)
    return out, u, seen


def test_fallback_is_inert_where_the_line_search_never_fails():
    a = _run(Settings(ptc=False))
    b = _run(Settings(ptc=True))
    assert a[0] == b[0] == "completed" and np.array_equal(a[1], b[1]) and a[2] == b[2]


def test_settings_record_the_fallback():
    s = Settings().asdict()
    assert s["ptc"] is True and s["ptc_tau0"] == 1.0 and s["ptc_max"] == 60 and s["ptc_switch"] == 1e6


class _Toy:
    """One unknown, R(u) = atan(u) (a root at 0, where Newton's full step overshoots from |u| > 1.39), with the interface the
    solver uses. `bound`: a state with |u| above it is non-finite (NonFiniteError), as a stand-in for an overflow."""

    def __init__(self, bound=None):
        self.n = self.nc = 1
        self.ns = 0
        self.V = np.ones(1)
        self.mat = np.zeros(1, int)
        self.bound = bound
        self.calls = 0

        class _M:
            nx = 1
        self.m = _M()

    def scale(self):
        return self.V.copy()

    def residual(self, u, u_old, dt, rain, Qin, jac=True):
        import scipy.sparse as sp
        from model import NonFiniteError
        self.calls += 1
        if self.bound is not None and abs(u[0]) > self.bound:
            raise NonFiniteError("state: unknown 0")
        R = np.array([np.arctan(u[0])])
        return R, (sp.csc_matrix(np.array([[1.0 / (1.0 + u[0] ** 2)]])) if jac else None)


def _solve(toy, u0, **kw):
    from solver import newton
    info = {}
    out = newton(toy, np.array([u0]), np.array([u0]), 1e-3, 0.0, 0.0, Settings(**kw), info=info)
    return out, info


def test_fallback_succeeds_where_the_line_search_fails():
    """Codex A7: with only the full step allowed (ls_min = 1), Newton's step from u = 3 overshoots and the line search fails;
    the fallback converges to the root, and the stop is the same norm and tolerance."""
    (ok, u, its, reason, block, r), info = _solve(_Toy(), 3.0, ls_min=1.0)
    assert ok and reason == "ptc" and r <= 1e-8 and abs(np.arctan(u[0])) <= 1e-8
    assert info["ptc_iters"] >= 1


def test_fallback_exhausted_is_a_failed_attempt():
    (ok, u, its, reason, block, r), info = _solve(_Toy(), 3.0, ls_min=1.0, ptc_max=2)
    assert not ok and reason == "ptc iterations" and r > 1e-8 and info["ptc_iters"] == 2


def test_fallback_rejects_a_state_above_the_stop():
    """When the fallback hands over to Newton (tau past the switch) and Newton then fails, the attempt fails with the norm
    above the stop; nothing above the stop is accepted."""
    (ok, u, its, reason, block, r), info = _solve(_Toy(), 3.0, ls_min=1.0, ptc_switch=1.1, max_newton=1)
    assert not ok and reason.startswith("ptc then") and r > 1e-8


def test_a_non_finite_trial_point_is_rejected_and_logged():
    """Codex A8, reading (b) accepted by the reviewer: a non-finite trial point in the line search stays a rejected trial point
    (lambda halves), and it is logged by name with the first offending candidate kept."""
    (ok, u, its, reason, block, r), info = _solve(_Toy(bound=5.0), 3.0)
    (ok2, u2, its2, *_), _ = _solve(_Toy(), 3.0)
    assert ok and info["ls_nonfinite"] == 1 and info["ls_nonfinite_first"] == "state: unknown 0"
    assert info["ls_nonfinite_candidate"][0] == pytest.approx(3.0 - np.arctan(3.0) * 10.0)
    assert ok2 and np.array_equal(u, u2) and its == its2              # the same path as without the bound


def test_a_failed_attempt_names_its_non_finite_trial_points():
    (ok, u, its, reason, block, r), info = _solve(_Toy(bound=5.0), 3.0, max_newton=1, ptc=False)
    assert not ok and reason.startswith("iterations (non-finite trial points: 1, first: state: unknown 0)")


def test_fallback_non_finite_keeps_the_offending_candidate():
    """A non-finite value in the fallback ends the attempt, named, and returns the candidate that caused it (not the previous
    iterate)."""
    (ok, u, its, reason, block, r), info = _solve(_Toy(bound=5.0), 3.0, ls_min=1.0, ptc_tau0=100.0)
    d = -np.arctan(3.0) / (0.1 + 0.01)
    assert not ok and reason.startswith("ptc non-finite: state: unknown 0") and u[0] == pytest.approx(3.0 + d)


def test_heartbeat_and_cost_counters():
    """Codex A1/A11: the solver calls the heartbeat (the run's wall-time checkpoint) at every Newton and fallback iteration,
    and counts every residual evaluation, projection and linear solve, the first evaluation and the fallback's included."""
    from solver import newton
    toy = _Toy()
    beats, timer = [], {}
    ok, *_ = newton(toy, np.array([3.0]), np.array([3.0]), 1e-3, 0.0, 0.0, Settings(ls_min=1.0), timer=timer,
                    info={}, beat=lambda: beats.append(1))
    assert ok and len(beats) >= 5
    assert timer["n_assembly"] == toy.calls and timer["n_linear"] >= 5 and timer["assembly"] > 0.0
    toy0, timer0 = _Toy(), {}
    newton(toy0, np.array([0.0]), np.array([0.0]), 1e-3, 0.0, 0.0, Settings(), timer=timer0)
    assert timer0["n_assembly"] == 1 and timer0["n_linear"] == 0       # the first evaluation is counted
