"""Backward-Euler integration of the network ODE with Newton on the stored volumes (plan §3.2):

    V_i^{n+1} = V_i^n + dt * ( I_i + sum_j Q_ji(h^{n+1}) - Q_out,i(h^{n+1}) - E_i - O_i )

I = prescribed inflow (sump capture, direct rain, W2's soil->fill leg), E = external exchange rate
leaving through the walls (evaluated at the start of the step: the sequential-coupling convention of
§3.6), O = overflow of a full segment (V pinned at V_max; the excess is booked, not stored -- it is
the sump return of §3.4 in coupled mode). Full/empty segments are handled by an active set around
the Newton solve. The stiff fill dynamics live entirely here; sub-cycle with ``dt``.
"""
from dataclasses import dataclass, field

import numpy as np

from .ledger import Ledger


@dataclass
class Result:
    times: np.ndarray
    V: np.ndarray
    h: np.ndarray
    outlet_rate: np.ndarray
    outlet_cum: np.ndarray
    overflow_rate: np.ndarray
    overflow_cum: np.ndarray
    exchange_cum: np.ndarray
    ledger: Ledger
    newton_iters: np.ndarray = field(default_factory=lambda: np.zeros(0, int))
    link_cum: np.ndarray = field(default_factory=lambda: np.zeros((0, 0)))   # W4b-2 B3: (steps + 1, links) cumulative Q dt, i -> j
    routed_cum: np.ndarray = field(default_factory=lambda: np.zeros((0, 0)))  # W4b-2 M5: (steps + 1, n) a full segment's excess moved to its target


class NetworkSolver:
    def __init__(self, net, rtol=1e-12, max_newton=60, max_active_passes=20):
        self.net = net
        self.rtol = rtol
        self.max_newton = max_newton
        self.max_active_passes = max_active_passes
        self._Vmax = net.V_max()
        self._dhdV = net.dh_dV()
        self.last_link_Q = np.zeros(len(net.links))                # W4b-2 B3: the accepted step's link flows [m^3/d]
        self.last_routed = np.zeros(net.n)                         # W4b-2 M5: the accepted step's routed excess [m^3/d] (+ out of the full segment)
        self._route = dict(getattr(net, "overflow_to", {}) or {})
        for f, t in self._route.items():
            if f == t or not (0 <= f < net.n and 0 <= t < net.n):
                raise ValueError(f"overflow_to {f} -> {t} is not a segment pair")

    def _sink(self, f, full):
        """The segment that receives full segment f's excess: follow overflow_to through full targets."""
        t, seen = self._route[f], {f}
        while full[t] and t in self._route and t not in seen:
            seen.add(t)
            t = self._route[t]
        return t

    # ---- one implicit step ----
    def _newton(self, V_n, dt, S, full):
        """Solve R(V) = V - V_n - dt*(S + rates(h(V))) = 0 on the non-full set; full: V = V_max."""
        net = self.net
        free = ~full
        V = V_n.copy()
        V[full] = self._Vmax[full]
        scale = max(float(self._Vmax.max()), float(dt * np.abs(S).sum()), 1e-30)
        tol = self.rtol * scale
        it = 0
        for it in range(1, self.max_newton + 1):
            h = net.h_of_V_ext(V)
            h[full] = net.h_of_V(self._Vmax)[full]
            rates, _ = net.rates(h)
            R = V - V_n - dt * (S + rates)
            J = None
            if self._route and np.any(full):                     # W4b-2 M5: a full segment's balance merged into its sink's
                J = np.eye(net.n) - dt * net.jacobian_dh(h) * self._dhdV[None, :]
                for f in np.flatnonzero(full):
                    if f in self._route:
                        t = self._sink(f, full)
                        R[t] += R[f]; J[t, :] += J[f, :]
            Rf = R[free]
            if Rf.size == 0 or np.abs(Rf).max() <= tol:
                return V, it
            if J is None:
                J = np.eye(net.n) - dt * net.jacobian_dh(h) * self._dhdV[None, :]
            Jf = J[np.ix_(free, free)]
            try:
                dV = np.linalg.solve(Jf, -Rf)
            except np.linalg.LinAlgError:
                dV = np.linalg.lstsq(Jf, -Rf, rcond=None)[0]
            # backtracking on the residual norm; keep V >= 0 (dry clamp)
            lam, r0 = 1.0, np.abs(Rf).max()
            for _ in range(30):
                Vt = V.copy()
                Vt[free] = np.maximum(V[free] + lam * dV, 0.0)
                ht = net.h_of_V_ext(Vt)
                ht[full] = h[full]
                rt, _ = net.rates(ht)
                Rt = Vt - V_n - dt * (S + rt)
                if self._route and np.any(full):
                    for f in np.flatnonzero(full):
                        if f in self._route:
                            Rt[self._sink(f, full)] += Rt[f]
                Rt = Rt[free]
                if np.abs(Rt).max() <= r0 or lam < 1e-6:
                    V = Vt
                    break
                lam *= 0.5
        return V, it

    def step(self, V_n, dt, inflow, exchange_rate):
        """One backward-Euler step. Returns (V_new, out_rate, overflow_rate, exchange_eff, iters)."""
        net = self.net
        I = np.asarray(inflow, float)
        # a wall sink cannot remove more than the segment holds plus what it receives this step
        E = np.minimum(np.asarray(exchange_rate, float), np.maximum(V_n / dt + I, 0.0))
        S = I - E
        full = np.zeros(net.n, bool)
        iters = 0
        for _pass in range(self.max_active_passes):
            V, it = self._newton(V_n, dt, S, full)
            iters += it
            h = net.h_of_V_ext(V)
            h[full] = net.h_of_V(self._Vmax)[full]
            rates, q_out = net.rates(h)
            newly_full = (~full) & (V > self._Vmax * (1 + 1e-12))
            overflow = np.where(full, (V_n + dt * (S + rates) - self._Vmax) / dt, 0.0)
            own = overflow.copy()
            if self._route and np.any(full):                     # W4b-2 M5: a full sink also carries what is routed into it
                for f in np.flatnonzero(full):
                    if f in self._route and own[f] > 0.0:
                        t = self._sink(f, full)
                        if full[t]:
                            overflow[t] += own[f]
            release = full & (overflow < -1e-12 * max(np.abs(S).max(), 1e-30))
            if not newly_full.any() and not release.any():
                break
            full = (full | newly_full) & ~release
        V_new = np.where(full, self._Vmax, np.clip(V, 0.0, self._Vmax))
        overflow = np.maximum(overflow, 0.0)
        routed = np.zeros(net.n)
        if self._route and np.any(full):                         # W4b-2 M5: the routed excess is not an overflow (a full sink
            for f in np.flatnonzero(full):                       # already carries it in its own, above)
                if f in self._route and overflow[f] > 0.0:
                    t = self._sink(f, full)
                    routed[f] += overflow[f]; routed[t] -= overflow[f]
                    overflow[f] = 0.0
        self.last_routed = routed
        self.last_link_Q = net.link_flows(h)[0] if net.links else np.zeros(0)   # at the state the balance was closed on
        return V_new, q_out, overflow, E, iters

    # ---- time integration ----
    def run(self, V0, t_end, dt, inflow, exchange=None, t0=0.0):
        """Integrate from t0 to t_end with fixed sub-steps dt (last step truncated).

        inflow(t) -> per-segment rate [m^3/d]; exchange(t, h) -> per-segment wall-loss rate."""
        net = self.net
        V = np.asarray(V0, float).copy()
        led = Ledger(net.n, net.n_outlets)
        times = [t0]
        Vs, hs, qo, qo_c, ov, ov_c, ex_c, its = [V.copy()], [net.h_of_V(V)], [np.zeros(net.n_outlets)], \
            [np.zeros(net.n_outlets)], [np.zeros(net.n)], [np.zeros(net.n)], [np.zeros(net.n)], [0]
        lk = np.zeros(len(net.links)); lks = [lk.copy()]
        ro = np.zeros(net.n); ros = [ro.copy()]
        t = t0
        while t < t_end - 1e-15:
            h_n = net.h_of_V(V)
            step_dt = min(dt, t_end - t)
            I = np.asarray(inflow(t), float)
            E = np.asarray(exchange(t, h_n), float) if exchange is not None else np.zeros(net.n)
            V_new, q_out, overflow, E_eff, it = self.step(V, step_dt, I, E)
            led.book(step_dt, I, V_new - V, q_out, overflow, E_eff)
            V = V_new
            t += step_dt
            times.append(t)
            Vs.append(V.copy()); hs.append(net.h_of_V(V))
            qo.append(q_out); qo_c.append(led.outlet_cum.copy())
            ov.append(overflow); ov_c.append(led.overflow_cum.copy())
            ex_c.append(led.exchange_cum.copy()); its.append(it)
            lk = lk + self.last_link_Q * step_dt; lks.append(lk.copy())
            ro = ro + self.last_routed * step_dt; ros.append(ro.copy())
        return Result(times=np.array(times), V=np.array(Vs), h=np.array(hs),
                      outlet_rate=np.array(qo), outlet_cum=np.array(qo_c),
                      overflow_rate=np.array(ov), overflow_cum=np.array(ov_c),
                      exchange_cum=np.array(ex_c), ledger=led, newton_iters=np.array(its), link_cum=np.array(lks).reshape(len(lks), len(net.links)),
                      routed_cum=np.array(ros))
