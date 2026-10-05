"""Segment geometry: stored volume <-> free-surface level, capacity, wetted cross-section (plan §3.2).

A channel reach is a prism of coarse fill: length L along its axis, width w, fill depth D, bed
elevation z_bed at its centre, drainable fill porosity n_f. A tunnel is a vertical cylinder of
diameter w and height D (= L). A drywell (W4b-2 M5) is a vertical prism of plan w (x) x L (y) and depth D, z_bed its
bottom; its cross-section to a link is its plan area when wet. State per segment = stored volume V in [0, V_max];
h = z_bed + V / (n_f * A_plan) is the free-surface level.
"""
from dataclasses import dataclass

import numpy as np


@dataclass
class Segment:
    sid: int
    kind: str          # "channel" | "tunnel" | "drywell"
    L: float           # channel: axial length [m]; tunnel: height [m]
    w: float           # channel: width [m]; tunnel: diameter [m]
    D: float           # fill depth [m] (tunnel: == L)
    z_bed: float       # bed (bottom of fill) elevation at the segment centre [m]
    n_f: float         # drainable fill porosity [-]
    K_f: float         # fill saturated conductivity [m/d]

    def __post_init__(self):
        if self.kind not in ("channel", "tunnel", "drywell"):
            raise ValueError(f"kind must be channel|tunnel|drywell, got {self.kind!r}")
        if min(self.L, self.w, self.D, self.n_f, self.K_f) <= 0:
            raise ValueError("L, w, D, n_f, K_f must be positive")

    @property
    def plan_area(self):
        return self.w * self.L if self.kind in ("channel", "drywell") else np.pi * (0.5 * self.w) ** 2

    @property
    def V_max(self):
        return self.n_f * self.plan_area * self.D

    @property
    def dh_dV(self):
        return 1.0 / (self.n_f * self.plan_area)

    def h_of_V_ext(self, V):
        """Unclamped (linear) level -- used inside Newton iterations."""
        return self.z_bed + V * self.dh_dV

    def h_of_V(self, V):
        return self.z_bed + min(max(V, 0.0), self.V_max) * self.dh_dV

    def V_of_h(self, h):
        return min(max(h - self.z_bed, 0.0), self.D) * self.n_f * self.plan_area

    def wetted_area(self, h):
        """Saturated cross-section across the axis for a level h (upwind use): channel w*min(d, D);
        tunnel / drywell = plan area when wet."""
        d = h - self.z_bed
        if d <= 0.0:
            return 0.0
        if self.kind in ("tunnel", "drywell"):
            return self.plan_area
        return self.w * min(d, self.D)

    def d_wetted_area(self, h):
        d = h - self.z_bed
        if self.kind in ("tunnel", "drywell") or d <= 0.0 or d >= self.D:
            return 0.0
        return self.w


def channel_chain(n, L, w, D, z_bed_head, slope, n_f, K_f, sid0=0):
    """n channel segments of length L laid head -> toe along a bed of the given down-axis slope."""
    return [Segment(sid=sid0 + i, kind="channel", L=L, w=w, D=D, z_bed=z_bed_head - slope * i * L,
                    n_f=n_f, K_f=K_f) for i in range(n)]
