"""Time stepping for the prototype (registration §5, solver ladder): backward Euler; Newton with a backtracking line
search; on a Newton failure the step is halved, down to a floor of 1e-7 d; every linear solve is direct (SuperLU), so the
ladder's last rung is always on. A failure at the floor is a stall (`Stall`), a result.

The step rule (registration §6.1 for D5): inside each interval the step is at most `cap`; after an accepted step the next
is 1.3 times the step as intended (a step shortened to land on the interval's end does not shorten the next); the first
step of the run is `StepRule.first`. Steps never cross an interval end, and no interval may contain a forcing switch.
"""
from dataclasses import dataclass
import time

import numpy as np
import scipy.sparse.linalg as spla

from pmono.host import OldState


@dataclass(frozen=True)
class StepRule:
    first: float = 1e-5          # d: the first step of a run (ParFlow's first native step in W4b-3e A3_ctl)
    growth: float = 1.3          # ParFlow's TimeStep.GrowthFactor in the controls' decks
    floor: float = 1e-7          # d: registration §5
    tol: float = 1e-9            # m^3: max |F|, ParFlow's ResidualTol in the controls (1e-6 x factor 1e-3)
    max_newton: int = 25
    ls_max: int = 10             # line-search halvings before the Newton attempt fails
    armijo: float = 1e-4
    norm: str = "l2"             # the line search's Armijo norm: "l2" (registered) | "max"
    stretch: bool = False        # registration §6.2 (coupled runs): a step whose remainder to the interval end would fall below
                                 # the floor is stretched to land; off = the D5 rule (landing slivers allowed)
    rung: str = None             # registration §6.2: None | "max" -- a stalled interval is redone once with this norm (same tol)


class NonFiniteJacobian(RuntimeError):
    """A non-finite Jacobian entry: a tooling error, raised at once with the row's block named (the reviewer, 2026-12-16), never
    halved to the floor as if it were a convergence failure."""


class Stall(RuntimeError):
    def __init__(self, t, h, msg, fail_log=()):
        super().__init__(msg)
        self.t, self.h, self.fail_log = t, h, list(fail_log)


class Integrator:
    def __init__(self, host, p0, rain, rule=StepRule(), switches=()):
        """rain: t -> rain rate [m/d] (scalar or (ny, nx)), read at the start of each step."""
        self.host, self.rain, self.rule = host, rain, rule
        self.p = np.array(p0, float).reshape(host.shape)
        self.switches = tuple(sorted(float(s) for s in switches))
        self.t, self.h = 0.0, rule.first
        self.steps = self.newton_its = self.solves = self.failures = self.backtracks = 0
        self.max_step, self.min_step = 0.0, np.inf
        self.rain_vol = 0.0
        self.out = {k: np.zeros_like(v) for k, v in host.edge_out(self.p).items()}
        self.step_log, self.t_log, self.its_log = [], [], []
        self.fail_log = []                   # (t, h, reason, max |F| at the last iterate, Newton iterations) per failed attempt;
                                             # the reason of a failure inside a redo starts with "rung:"
        self.last_fail = None
        self.fail_block = []                 # per failed attempt: the block of the largest residual (host.row_block, else "p")
        self._last_argmax = -1
        self._norm = rule.norm
        self.rung_log = []                   # registration §6.2: one entry per redone interval
        self.on_accept = None                # an optional callback (x, t0, h) after each accepted step (a coupled run's meters)
        self.on_snapshot = None              # optional: () -> token, taken with the interval's snapshot
        self.on_restore = None               # optional: (token) -> None, so meters roll back with a discarded pass
        self.wall = 0.0

    def record(self):
        h = self.host
        return dict(t=self.t, rain=self.rain_vol, out={k: v.copy() for k, v in self.out.items()}, soil=h.soil_water(self.p),
                    ss=h.ss_water(self.p), pond=h.pond_volume(self.p), steps=self.steps, newton=self.newton_its, solves=self.solves,
                    failures=self.failures, backtracks=self.backtracks, max_step=self.max_step, min_step=self.min_step, wall=self.wall)

    def newton(self, p0, old, dt, rain):
        """(p, iterations, solves) or None on failure; on failure `last_fail` = (reason, max |F|, iterations)."""
        host, R = self.host, self.rule
        p = p0.ravel().copy()
        its = solves = 0
        while True:
            F, J = host.residual(p, old, dt, rain, jacobian=True)
            if not np.all(np.isfinite(J.data)):
                Jc = J.tocoo()
                bad = int(Jc.row[np.flatnonzero(~np.isfinite(Jc.data))[0]])
                where = host.row_block(bad) if hasattr(host, "row_block") else "host"
                raise NonFiniteJacobian(f"non-finite Jacobian at t = {self.t:.9f} d, dt = {dt:.3e} d: row {bad} ({where}), column "
                                        f"{int(Jc.col[np.flatnonzero(~np.isfinite(Jc.data))[0]])}")
            if not np.all(np.isfinite(F)):
                self.last_fail = ("nonfinite", float("nan"), its)
                return None
            fmax = float(np.max(np.abs(F)))
            self._last_argmax = int(np.argmax(np.abs(F)))
            if fmax <= R.tol:
                return p.reshape(host.shape), its, solves
            if its >= R.max_newton:
                self.last_fail = ("max_newton", fmax, its)
                return None
            try:
                d = spla.splu(J, permc_spec="MMD_AT_PLUS_A").solve(-F)
            except RuntimeError:                                    # singular factor
                self.last_fail = ("singular", fmax, its)
                return None
            solves += 1
            its += 1
            nrm = (lambda v: np.max(np.abs(v))) if self._norm == "max" else np.linalg.norm
            f0, lam = nrm(F), 1.0
            for _ in range(R.ls_max + 1):
                pt = p + lam * d
                Ft = host.residual(pt, old, dt, rain)
                if np.all(np.isfinite(Ft)) and nrm(Ft) <= (1.0 - R.armijo * lam) * f0:
                    break
                lam *= 0.5
                self.backtracks += 1
            else:
                self.last_fail = ("line_search", fmax, its)
                return None
            p = pt

    def _snapshot(self):
        return dict(p=self.p.copy(), t=self.t, h=self.h, out={k: v.copy() for k, v in self.out.items()}, rain_vol=self.rain_vol,
                    max_step=self.max_step, min_step=self.min_step, n_steps=len(self.step_log), steps=self.steps,
                    newton=self.newton_its, failures=self.failures, backtracks=self.backtracks,
                    hook=(self.on_snapshot() if self.on_snapshot is not None else None))

    def _restore(self, s):
        """Back to the interval's start; the work counters keep the discarded pass (work spent counts)."""
        self.p, self.t, self.h = s["p"].copy(), s["t"], s["h"]
        self.out = {k: v.copy() for k, v in s["out"].items()}
        self.rain_vol, self.max_step, self.min_step = s["rain_vol"], s["max_step"], s["min_step"]
        del self.step_log[s["n_steps"]:], self.t_log[s["n_steps"]:], self.its_log[s["n_steps"]:]
        if self.on_restore is not None and s["hook"] is not None:
            self.on_restore(s["hook"])

    def advance_to(self, T, cap):
        """Step from self.t to T with steps <= cap; returns `record()` at T. With `rule.rung`, an interval that stalls is redone
        once from its start with the rung's line-search norm (registration §6.2); a stall in the redo is a stall."""
        T, cap = float(T), float(cap)
        if T <= self.t:
            raise ValueError(f"T = {T} is not after t = {self.t}")
        if any(self.t + 1e-12 < s < T - 1e-12 for s in self.switches):
            raise ValueError(f"a forcing switch lies inside ({self.t}, {T})")
        if self.rule.rung is None:
            return self._march(T, cap)
        snap = self._snapshot()
        try:
            return self._march(T, cap)
        except Stall as e:
            t_stall = e.t
        stalled = dict(t_stall=t_stall, steps=len(self.step_log) - snap["n_steps"], work_steps=self.steps - snap["steps"],
                       newton=self.newton_its - snap["newton"], failures=self.failures - snap["failures"])
        self._restore(snap)
        rec0, mid = self.record(), self._snapshot()
        entry = dict(t0=snap["t"], T=T, norm=self.rule.rung, stalled_pass=stalled, rung_pass=None)
        self.rung_log.append(entry)
        self._norm = self.rule.rung
        try:
            rec = self._march(T, cap)
        except Stall as e:
            entry["rung_pass"] = dict(stalled=True, t_stall=e.t, steps=len(self.step_log) - mid["n_steps"], newton=self.newton_its - mid["newton"],
                                      failures=self.failures - mid["failures"])
            raise
        finally:
            self._norm = self.rule.norm
        books = (rec["rain"] - rec0["rain"]) - (rec["soil"] - rec0["soil"]) - (rec["ss"] - rec0["ss"]) - (rec["pond"] - rec0["pond"]) \
            - sum(np.sum(rec["out"][k]) - np.sum(rec0["out"][k]) for k in rec["out"])
        entry["rung_pass"] = dict(stalled=False, steps=len(self.step_log) - mid["n_steps"], newton=self.newton_its - mid["newton"],
                                  failures=self.failures - mid["failures"], backtracks=self.backtracks - mid["backtracks"], books_m3=float(books))
        return rec

    def _march(self, T, cap):
        w0 = time.perf_counter()
        host, R = self.host, self.rule
        h = min(self.h, cap)
        while True:
            remaining = T - self.t
            last = h >= remaining - 1e-13 or (R.stretch and remaining - h < R.floor)
            hs = remaining if last else h
            old = host.old_of(self.p) if hasattr(host, "old_of") else OldState.of(host, self.p)
            r = self.rain(self.t)
            res = self.newton(self.p, old, hs, r)
            if res is None:
                self.failures += 1
                reason, fmax, its_f = self.last_fail if self.last_fail is not None else ("unknown", float("nan"), -1)
                self.fail_log.append((self.t, hs, reason if self._norm == self.rule.norm else "rung:" + reason, fmax, its_f))
                self.fail_block.append(host.row_block(self._last_argmax) if hasattr(host, "row_block") else "p")
                self.last_fail = None
                h = 0.5 * hs
                if h < R.floor:
                    self.wall += time.perf_counter() - w0
                    raise Stall(self.t, h, f"stall at t = {self.t:.9f} d: the step fell below the floor {R.floor} d", self.fail_log[-30:])
                continue
            p_new, its, solves = res
            self.p = p_new
            if self.on_accept is not None:
                self.on_accept(p_new, self.t, hs)
            for k, v in host.edge_out(p_new).items():
                self.out[k] += hs * v
            if hasattr(host, "rain_volume"):                      # a coupled system: its own host's top
                self.rain_vol += host.rain_volume(r, hs)
            else:
                self.rain_vol += hs * host.box.area * float(np.sum(np.broadcast_to(np.asarray(r, float), host.shape[1:])))
            self.steps += 1
            self.newton_its += its
            self.solves += solves
            self.max_step, self.min_step = max(self.max_step, hs), min(self.min_step, hs)
            self.step_log.append(hs)
            self.t_log.append(self.t)
            self.its_log.append(its)
            h = min(h * R.growth, cap)
            if last:
                self.t = T
                break
            self.t += hs
        self.h = h
        self.wall += time.perf_counter() - w0
        return self.record()
