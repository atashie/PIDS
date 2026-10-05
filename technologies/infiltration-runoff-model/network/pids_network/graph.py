"""The network graph: segments, links (along-fill Darcy flow, upwind wetted area), outlets (plan §3.2)."""
from dataclasses import dataclass

import numpy as np


@dataclass
class Link:
    i: int
    j: int
    L: float
    area: float | None = None         # W4b-2 M5: the junction's interface area; None = the upwind wetted section (the chains)
    area_rule: str = "cap"            # "cap": min(upwind wetted section, area) (§7 deviation 1); "switch": area whenever wet


class Network:
    def __init__(self, segments):
        self.segments = list(segments)
        self.n = len(self.segments)
        self.index = {s.sid: k for k, s in enumerate(self.segments)}
        self.links: list[Link] = []
        self.outlets: list[tuple[int, object]] = []      # (segment index, outlet)
        self.overflow_to: dict[int, int] = {}            # W4b-2 M5: a full segment's excess goes INTO this segment (index), not out

    # ---- construction ----
    def connect(self, sid_i, sid_j, L=None, area=None, area_rule="cap"):
        i, j = self.index[sid_i], self.index[sid_j]
        if L is None:
            L = 0.5 * (self.segments[i].L + self.segments[j].L)
        if area_rule not in ("cap", "switch"):
            raise ValueError("area_rule must be cap|switch")
        self.links.append(Link(i, j, float(L), None if area is None else float(area), area_rule))

    def add_outlet(self, sid, outlet):
        self.outlets.append((self.index[sid], outlet))

    @property
    def n_outlets(self):
        return len(self.outlets)

    # ---- state helpers ----
    def V_max(self):
        return np.array([s.V_max for s in self.segments])

    def dh_dV(self):
        return np.array([s.dh_dV for s in self.segments])

    def h_of_V_ext(self, V):
        return np.array([s.h_of_V_ext(v) for s, v in zip(self.segments, V)])

    def h_of_V(self, V):
        return np.array([s.h_of_V(v) for s, v in zip(self.segments, V)])

    # ---- flows ----
    def link_flows(self, h):
        """(Q, dQ/dh_i, dQ/dh_j) per link; Q > 0 flows i -> j. Upwind wetted area of the higher head."""
        m = len(self.links)
        Q, dQi, dQj = np.zeros(m), np.zeros(m), np.zeros(m)
        for k, ln in enumerate(self.links):
            si, sj = self.segments[ln.i], self.segments[ln.j]
            hi, hj = h[ln.i], h[ln.j]
            if hi >= hj:
                up, hup, K = si, hi, si.K_f
            else:
                up, hup, K = sj, hj, sj.K_f
            A = up.wetted_area(hup)
            if A == 0.0:
                continue
            dA = up.d_wetted_area(hup)
            if ln.area is not None:                       # W4b-2 M5: the junction's interface
                if ln.area_rule == "switch" or A >= ln.area:
                    A, dA = ln.area, 0.0
            dh = hi - hj
            Q[k] = K * A * dh / ln.L
            if hi >= hj:
                dQi[k] = K * (dA * dh + A) / ln.L
                dQj[k] = -K * A / ln.L
            else:
                dQi[k] = K * A / ln.L
                dQj[k] = K * (dA * dh - A) / ln.L
        return Q, dQi, dQj

    def net_link_inflow(self, h):
        Q = self.link_flows(h)[0]
        out = np.zeros(self.n)
        for k, ln in enumerate(self.links):
            out[ln.i] -= Q[k]
            out[ln.j] += Q[k]
        return out

    def outlet_flows(self, h):
        """(Q_out per outlet, dQ/dh of its segment)."""
        q = np.zeros(self.n_outlets)
        dq = np.zeros(self.n_outlets)
        for k, (i, o) in enumerate(self.outlets):
            q[k], dq[k] = o.flow(self.segments[i], h[i])
        return q, dq

    def rates(self, h):
        """Per-segment net rate from links and outlets: Qnet_links - Qout, plus per-outlet Q."""
        net_in = self.net_link_inflow(h)
        q_out, _ = self.outlet_flows(h)
        for k, (i, _o) in enumerate(self.outlets):
            net_in[i] -= q_out[k]
        return net_in, q_out

    def jacobian_dh(self, h):
        """d(rates)/dh as a dense (n, n) matrix (links + outlets)."""
        J = np.zeros((self.n, self.n))
        Q, dQi, dQj = self.link_flows(h)
        for k, ln in enumerate(self.links):
            J[ln.i, ln.i] -= dQi[k]; J[ln.i, ln.j] -= dQj[k]
            J[ln.j, ln.i] += dQi[k]; J[ln.j, ln.j] += dQj[k]
        _q, dq = self.outlet_flows(h)
        for k, (i, _o) in enumerate(self.outlets):
            J[i, i] -= dq[k]
        return J
