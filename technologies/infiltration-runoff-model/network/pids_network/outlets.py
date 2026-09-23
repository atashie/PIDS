"""Outlets attached to a segment end (plan §3.2): free outfall (open end over lower ground, or through
a plug of another material), blocked. Sump return is an overflow booked by the solver (§3.4)."""
from dataclasses import dataclass


@dataclass
class FreeOutfall:
    """Q = K * A_w(h) * max(h - z_out, 0) / L_end. K = None -> the segment's own K_f."""
    z_out: float
    L_end: float
    K: float | None = None

    def flow(self, seg, h):
        if h <= self.z_out:
            return 0.0, 0.0
        K = seg.K_f if self.K is None else self.K
        A = seg.wetted_area(h)
        dA = seg.d_wetted_area(h)
        q = K * A * (h - self.z_out) / self.L_end
        dq = K * (dA * (h - self.z_out) + A) / self.L_end
        return q, dq


@dataclass
class Blocked:
    def flow(self, seg, h):
        return 0.0, 0.0
