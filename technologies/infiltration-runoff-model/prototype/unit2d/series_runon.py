"""The series run-on (chain registration 48e5bd2 §2.3): a time loop for one unit whose run-on is a series of source steps,
on the unchanged equations and nonlinear solve (solver.newton, solver.step_growth; solver.py is not changed).

The transfer, fixed by the registration: each source step's volume is a constant rate over that source step (Source:
the step ends and the rates). The receiver's steps may subdivide a source step; they never cross a source step end, a
rain boundary or a reading time (every reading time and rain boundary is a phase end). The proposed step is carried
across source step ends: a step shortened to land on one does not change the proposal, as a landing step does in
solver.integrate; the step restarts at dt_start only at the phases' own boundaries. No smoothing, shifting,
extrapolation or dropping of source intervals.

The loop is solver.integrate's, line for line, with one change: the next boundary is the nearer of the phase end and the
next source step end. With no source, or with the trial's phase-constant feed (source step ends = the phase ends), it
makes the same calls in the same order as solver.integrate, so its steps and states are the same bit for bit (a test).
"""
import bisect
import time

from solver import newton, step_growth  # noqa: F401  (newton is looked up here at call time; tests may wrap it)
import solver as _solver


class Source:
    """A run-on series: interval j is (edges[j-1], edges[j]] (edges[-1] = 0 before the first), with the constant rate
    rates[j] [m^3/d per m]. Its volume is rates[j] (edges[j] - edges[j-1])."""

    def __init__(self, edges, rates):
        if len(edges) != len(rates) or not len(edges):
            raise ValueError("one rate per source step, at least one step")
        self.edges = [float(e) for e in edges]
        self.rates = [float(r) for r in rates]
        prev = 0.0
        for e in self.edges:
            if not e > prev:
                raise ValueError("source step ends must increase from 0")
            prev = e

    @classmethod
    def phase_feed(cls, phases, rate):
        """The trial's feed: `rate` during rain and zero otherwise, one source step per phase, its end accumulated as the
        time loop accumulates the phase ends."""
        edges, rates, t = [], [], 0.0
        for _name, rain, dur in phases:
            t = t + dur
            edges.append(t)
            rates.append(rate if rain > 0 else 0.0)
        return cls(edges, rates)

    @classmethod
    def from_steps(cls, t_end, q_rate):
        """A source unit's accepted steps: their end times and the outflow rate over each (the backward-Euler outflow at the
        step's end, so that rate x step = the step's volume)."""
        return cls(list(t_end), list(q_rate))

    def next_edge(self, t):
        """The first source step end after t, or None."""
        j = bisect.bisect_right(self.edges, t)
        return self.edges[j] if j < len(self.edges) else None

    def rate_at(self, t):
        """The rate of the source step that contains the receiver step starting at t."""
        j = bisect.bisect_right(self.edges, t)
        return self.rates[j] if j < len(self.rates) else 0.0


def integrate_series(model, u0, phases, source, st, on_accept, on_fail, deadline=None, timer=None, on_tick=None):
    """Run the phases [(name, rain, duration)] from u0 with run-on from `source` (a Source, or None for none).
    on_accept(t0, dt, u_old, u, phase, iters, landing, block, norm, info, Qin) after every accepted step; on_fail(t0, dt,
    u_try, reason, iters, block, norm, info) after every failed attempt; on_tick(t, u[, info, dt]) as in solver.integrate.
    Returns (outcome, t, u): 'completed', 'stalled' or 'capped'."""
    u = u0.copy()
    t = 0.0
    for k, (name, rain, dur) in enumerate(phases):
        t_end = t + dur
        dt = st.dt_start
        while t < t_end - 1e-12:
            if deadline is not None and time.time() > deadline:
                return "capped", t, u
            b = t_end
            if source is not None:
                e = source.next_edge(t)
                if e is not None and e < b:
                    b = e
            Qin = source.rate_at(t) if source is not None else 0.0
            dt_try = min(dt, b - t)
            landing = dt_try < dt - 1e-15
            info = {}
            beat = (lambda: on_tick(t, u, info, dt_try)) if on_tick is not None else None
            ok, v, iters, reason, block, nrm = _newton()(model, u, u, dt_try, rain, Qin, st, timer, info, beat)
            if not ok:
                on_fail(t, dt_try, v, reason, iters, block, nrm, info)
                if on_tick is not None:
                    on_tick(t, u)
                dt = dt_try / 2.0
                if dt < st.dt_min:
                    return "stalled", t, u
                continue
            on_accept(t, dt_try, u, v, k, iters, landing, block if not reason else f"{reason}: {block}", nrm, info, Qin)
            u = v
            t = b if (b - t) - dt_try <= 1e-15 else t + dt_try
            if not landing:
                dt = min(dt_try * _solver.step_growth(iters, st), st.dt_max)
            if on_tick is not None:
                on_tick(t, u)
    return "completed", t, u


def _newton():
    """solver.newton, looked up through this module so that a test can wrap it."""
    return globals()["newton"]
