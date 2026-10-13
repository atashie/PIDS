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
    # W4b-2w M33 (prereg 2026-10-13 §8-1): diagnostics only -- none changes a result. The gross routed volumes (the signed
    # routed_cum = routed_out_cum - routed_in_cum nets a segment that is both in one step), the clip's volume (V after the clip
    # minus V from the Newton solve) and each step's last Newton residual over its tolerance (> 1: not converged)
    routed_in_cum: np.ndarray = field(default_factory=lambda: np.zeros((0, 0)))
    routed_out_cum: np.ndarray = field(default_factory=lambda: np.zeros((0, 0)))
    clip_cum: np.ndarray = field(default_factory=lambda: np.zeros((0, 0)))
    newton_resid: np.ndarray = field(default_factory=lambda: np.zeros(0))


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
        self.last_routed_in = np.zeros(net.n)                      # W4b-2w M33: its gross parts [m^3/d]
        self.last_routed_out = np.zeros(net.n)
        self.last_clip = np.zeros(net.n)                           # W4b-2w M33: the step's clip [m^3]
        self.last_newton_resid = 0.0                               # W4b-2w M33: the step's last Newton residual / tolerance
        self._resid_ratio = 0.0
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
                self._resid_ratio = float(np.abs(Rf).max()) / tol if Rf.size else 0.0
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
        self._resid_ratio = self._final_ratio(V, V_n, dt, S, full, tol)     # W4b-2w M33: not converged -- recorded, not hidden
        return V, it

    def _final_ratio(self, V, V_n, dt, S, full, tol):
        """The residual at the Newton's last iterate over its tolerance (W4b-2w M33; a diagnostic, V unchanged)."""
        net = self.net
        h = net.h_of_V_ext(V)
        h[full] = net.h_of_V(self._Vmax)[full]
        rates, _ = net.rates(h)
        R = V - V_n - dt * (S + rates)
        if self._route and np.any(full):
            for f in np.flatnonzero(full):
                if f in self._route:
                    R[self._sink(f, full)] += R[f]
        Rf = R[~full]
        return float(np.abs(Rf).max()) / tol if Rf.size else 0.0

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
        self.last_clip = np.where(full, 0.0, V_new - V)          # W4b-2w M33: the clip's volume (0 where inactive)
        self.last_newton_resid = self._resid_ratio
        overflow = np.maximum(overflow, 0.0)
        routed = np.zeros(net.n)
        r_in, r_out = np.zeros(net.n), np.zeros(net.n)
        if self._route and np.any(full):                         # W4b-2 M5: the routed excess is not an overflow (a full sink
            for f in np.flatnonzero(full):                       # already carries it in its own, above)
                if f in self._route and overflow[f] > 0.0:
                    t = self._sink(f, full)
                    routed[f] += overflow[f]; routed[t] -= overflow[f]
                    r_out[f] += overflow[f]; r_in[t] += overflow[f]
                    overflow[f] = 0.0
        self.last_routed = routed
        self.last_routed_in, self.last_routed_out = r_in, r_out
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
        ri, rout, cl = np.zeros(net.n), np.zeros(net.n), np.zeros(net.n)          # W4b-2w M33
        ris, routs, cls, nrs = [ri.copy()], [rout.copy()], [cl.copy()], [0.0]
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
            ri = ri + self.last_routed_in * step_dt; ris.append(ri.copy())
            rout = rout + self.last_routed_out * step_dt; routs.append(rout.copy())
            cl = cl + self.last_clip; cls.append(cl.copy()); nrs.append(self.last_newton_resid)
        return Result(times=np.array(times), V=np.array(Vs), h=np.array(hs),
                      outlet_rate=np.array(qo), outlet_cum=np.array(qo_c),
                      overflow_rate=np.array(ov), overflow_cum=np.array(ov_c),
                      exchange_cum=np.array(ex_c), ledger=led, newton_iters=np.array(its), link_cum=np.array(lks).reshape(len(lks), len(net.links)),
                      routed_cum=np.array(ros), routed_in_cum=np.array(ris), routed_out_cum=np.array(routs),
                      clip_cum=np.array(cls), newton_resid=np.array(nrs))


def segment_books(net, res, inflow):
    """W4b-2w M33 (prereg 2026-10-13 §2.4 as amended §8-1): per segment, the volumes [m^3] of one `NetworkSolver.run` from the
    solver's own books -- independent of whatever selected the walls. Link volumes are split by sign per step before summing
    (i -> j positive: out of i, into j); routed volumes are the gross books; each outlet is booked to its own segment. The local
    balance V_end - V0 = I dt + L_in + R_in - L_out - R_out - Q_out - O - A dt, its residual `resid`; `transfer_in_last` is the
    last step's link plus routed inflow (the cap's one-step lag); `V_min` the smallest stored volume on any step."""
    n = net.n
    I = np.asarray(inflow, float)
    steps = np.diff(res.times)
    I_dt = I * float(steps.sum())
    L_in, L_out, last_L = np.zeros(n), np.zeros(n), np.zeros(n)
    if res.link_cum.size:
        dL = np.diff(res.link_cum, axis=0)
        for m, ln in enumerate(net.links):
            pos, neg = np.maximum(dL[:, m], 0.0), np.maximum(-dL[:, m], 0.0)
            L_out[ln.i] += pos.sum(); L_in[ln.j] += pos.sum()
            L_in[ln.i] += neg.sum(); L_out[ln.j] += neg.sum()
            last_L[ln.j] += pos[-1]; last_L[ln.i] += neg[-1]
    R_in = np.asarray(res.routed_in_cum[-1], float) if res.routed_in_cum.size else np.zeros(n)
    R_out = np.asarray(res.routed_out_cum[-1], float) if res.routed_out_cum.size else np.zeros(n)
    last_R = (np.asarray(res.routed_in_cum[-1], float) - np.asarray(res.routed_in_cum[-2], float)) if res.routed_in_cum.shape[0] > 1 else np.zeros(n)
    Q_out = np.zeros(n)
    for o, (i, _out) in enumerate(net.outlets):
        Q_out[i] += float(res.outlet_cum[-1][o])
    O = np.asarray(res.overflow_cum[-1], float)
    A_dt = np.asarray(res.exchange_cum[-1], float)
    V0, V_end = np.asarray(res.V[0], float), np.asarray(res.V[-1], float)
    resid = (V_end - V0) - (I_dt + L_in + R_in - L_out - R_out - Q_out - O - A_dt)
    clip = np.asarray(res.clip_cum[-1], float) if res.clip_cum.size else np.zeros(n)
    nr = float(np.max(res.newton_resid)) if res.newton_resid.size else 0.0
    f = lambda a: [float(x) for x in a]
    return dict(V0=f(V0), I_dt=f(I_dt), L_in=f(L_in), L_out=f(L_out), R_in=f(R_in), R_out=f(R_out), Q_out=f(Q_out), O=f(O), A_dt=f(A_dt),
                V_end=f(V_end), V_min=f(np.asarray(res.V, float).min(axis=0)), transfer_in_last=f(last_L + last_R), resid=f(resid),
                clip=f(clip), newton_resid_max=nr)
