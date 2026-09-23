"""Sump intake rules (plan §3.4, rev. 3 R3-2) as pure functions. Volumes [m^3], rates [m^3/d],
times [d]; the sump depth d_s and q_in_max are per unit area [m], [m/d]."""
import numpy as np


def drain_rate(pond, dt, q_in_prev, prev_dry):
    """Top-flux magnitude to remove a sump cell's pond over the next chunk: the pond that is present
    plus the inflow the chunk is about to receive (previous chunk's measured net inflow), the latter
    dropped after a dry-out. Never negative."""
    r = pond / dt
    if not prev_dry:
        r += max(q_in_prev, 0.0)
    return max(r, 0.0)


def max_chunk_length(q_in_max, d_s, ratio=0.3):
    """Longest chunk such that dt * q_in_max / d_s <= ratio (the sump does not overtop within a chunk)."""
    if q_in_max <= 0.0:
        return np.inf
    return ratio * d_s / q_in_max


def capture(pond, cell_to_seg, n_segments):
    """Move sump-cell ponds into the network: volume per segment."""
    return np.bincount(np.asarray(cell_to_seg, int), weights=np.asarray(pond, float), minlength=n_segments)


def return_rate(h, z_rim, overflow_rate):
    """Where the network level stands above the sump rim, its overflow returns to the sump."""
    return np.where(np.asarray(h) > np.asarray(z_rim), np.asarray(overflow_rate, float), 0.0)
