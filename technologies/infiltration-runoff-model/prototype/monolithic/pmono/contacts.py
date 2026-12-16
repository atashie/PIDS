"""The wall contacts of arm A's lumped closure, as functions of the state (registration §4.2: kept; evaluated at the new state).

Channel (coupler.py:914-975, `layer_weights` and `contacts` with contact "lumped", mapping "layers", contact_override "area"):
d = h(V) - z_bed (0 at V = 0), z_f = D - d, z_top = max(z_f + h_ae, 0) (the fill's fringe top, depth below the fill top);
s_k = clip(bot_k - z_top, 0, t_k), u_k = t_k - s_k; mid_wet = (max(top_k, z_top) + bot_k)/2, mid_dry = (top_k + min(bot_k, z_top))/2;
off = mid - c_k; p_k = mid_wet - z_f; the wet fraction min((2 min(d - h_ae, D) + w)/(2D + w), 1), 0 where no submerged thickness;
the head sum(s p)/S; the dry contact closed where U = 0. V = 0 gives the zero-depth contact (the coupler's water-limited M32 form).

Drywell slice (coupler.py:630-655): arm A takes a HEAD wall where p = h - z_c >= h_ae, else a SEEPAGE face. Here the switch is a
linear ramp f = clip((h - h_ae - z_c)/width + 1/2, 0, 1) centred on arm A's switch point (DIFFERENCES B8)."""
from dataclasses import dataclass

import numpy as np

from pids_network.exchange.gate import H_AE_SAND


@dataclass
class ChannelContact:
    wet: float
    d_wet: float
    s: np.ndarray
    d_s: np.ndarray
    u: np.ndarray
    d_u: np.ndarray
    p: np.ndarray
    d_p: np.ndarray
    off_wet: np.ndarray
    d_off_wet: np.ndarray
    off_dry: np.ndarray
    d_off_dry: np.ndarray
    head: float
    d_head: float
    dry_closed: bool


def channel_contact(seg, V, c, t, h_ae=H_AE_SAND):
    """The lumped contact of channel `seg` at volume V (0 <= V <= V_max), with d/dV of every part (the one-sided value at a kink)."""
    c, t = np.asarray(c, float), np.asarray(t, float)
    V = float(V)
    d = seg.h_of_V(V) - seg.z_bed if V > 0.0 else 0.0
    dd = seg.dh_dV if 0.0 < V < seg.V_max else 0.0
    z_f, dz_f = seg.D - d, -dd
    zt_raw = z_f + h_ae
    z_top, dz_top = (zt_raw, dz_f) if zt_raw > 0.0 else (0.0, 0.0)
    top, bot = c - 0.5 * t, c + 0.5 * t
    raw = bot - z_top
    s = np.clip(raw, 0.0, t)
    ds = np.where((raw > 0.0) & (raw < t), -dz_top, 0.0)
    u, du = t - s, -ds
    hi = np.maximum(top, z_top)
    dhi = np.where(z_top > top, dz_top, 0.0)
    lo = np.minimum(bot, z_top)
    dlo = np.where(z_top < bot, dz_top, 0.0)
    mid_wet, dmid_wet = 0.5 * (hi + bot), 0.5 * dhi
    mid_dry, dmid_dry = 0.5 * (top + lo), 0.5 * dlo
    p, dp = mid_wet - z_f, dmid_wet - dz_f
    a = d - h_ae
    if a < seg.D:
        num, dnum = 2.0 * a + seg.w, 2.0 * dd
    else:
        num, dnum = 2.0 * seg.D + seg.w, 0.0
    den = 2.0 * seg.D + seg.w
    wet, dwet = (num / den, dnum / den) if num < den else (1.0, 0.0)
    S, U = float(s.sum()), float(u.sum())
    if S <= 0.0 and U > 0.0:
        wet, dwet = 0.0, 0.0
    if S > 0.0:
        sp = float((s * p).sum())
        head = sp / S
        dS = float(ds.sum())
        d_head = (float((ds * p + s * dp).sum()) * S - sp * dS) / (S * S)
    else:
        head, d_head = float("nan"), 0.0
    return ChannelContact(wet=wet, d_wet=dwet, s=s, d_s=ds, u=u, d_u=du, p=p, d_p=dp, off_wet=mid_wet - c, d_off_wet=dmid_wet,
                          off_dry=mid_dry - c, d_off_dry=dmid_dry, head=head, d_head=d_head, dry_closed=bool(U <= 0.0))


def slice_wet(h, z_c, width, h_ae=H_AE_SAND):
    """(f, df/dh) per drywell slice: the head-wall share, a linear ramp of `width` centred on arm A's switch h - z_c = h_ae."""
    x = (float(h) - h_ae - np.asarray(z_c, float)) / float(width) + 0.5
    f = np.clip(x, 0.0, 1.0)
    df = np.where((x > 0.0) & (x < 1.0), 1.0 / float(width), 0.0)
    return f, df


def dw_cut(mode, r, qh, a):
    """An empty drywell's valve cut r [m^3/d] shared among its slices: (cut_i, d cut/d r, d cut_i/d qh_j, d cut_i/d a_j), with qh the
    head flux per unit wall length of each slice's column and a = f t f_wall its wetted wall [m] (the head part of E_i is a_i qh_i).
    "headflux": in proportion to max(a qh, 0). "cap": arm A's capped replay on C1 (coupler.py:63-94, 1538-1575): one common cap c >= 0
    on the positive head fluxes, cut_i = a_i max(qh_i - c, 0), gains (qh <= 0) kept. With no positive head flux both share by wetted
    wall a (the coupler's fallback shares by the signed proposals; DIFFERENCES B7)."""
    qh, a = np.asarray(qh, float), np.asarray(a, float)
    n = qh.size
    d_q, d_a = np.zeros((n, n)), np.zeros((n, n))
    pos = (qh > 0.0) & (a > 0.0)        # only wetted slices draw water (an unwetted slice must not hold the cap: C1_capshare, 2026-12-16)
    P = float((a * np.where(pos, qh, 0.0)).sum())
    if not P > 1e-300:                                          # no head flux anywhere: by wetted wall
        Wa = float(a.sum())
        cut = r * a / Wa
        d_a = r * (np.eye(n) * Wa - a[:, None]) / Wa ** 2
        return cut, a / Wa, d_q, d_a
    if mode == "headflux":
        w = np.where(pos, a * qh, 0.0)
        W = float(w.sum())
        dw_dq, dw_da = np.where(pos, a, 0.0), np.where(pos, qh, 0.0)
        cut = r * w / W
        base = r * (np.eye(n) * W - w[:, None]) / W ** 2          # d cut_i / d w_j
        return cut, w / W, base * dw_dq[None, :], base * dw_da[None, :]
    if mode != "cap":
        raise ValueError(f"unknown sharing mode {mode!r}")
    T = min(max(float(r), 0.0), P)
    order = np.argsort(-np.where(pos, qh, -np.inf), kind="stable")
    qs, as_ = qh[order], a[order]
    m_pos = int(pos.sum())
    c, m = 0.0, m_pos
    if T <= 0.0:
        c, m = float(qs[0]), 1                                  # no cut: the cap sits on the largest flux
    else:
        SA = SQ = 0.0
        for m_ in range(1, m_pos + 1):
            SA += as_[m_ - 1]
            SQ += as_[m_ - 1] * qs[m_ - 1]
            c_ = (SQ - T) / SA
            nxt = float(qs[m_]) if m_ < m_pos else 0.0
            if c_ >= nxt - 1e-15:
                c, m = max(c_, 0.0), m_
                break
    act = np.zeros(n, bool)
    act[order[:m]] = True
    WA = float(a[act].sum())
    cut = np.where(act, a * np.maximum(qh - c, 0.0), 0.0)
    if T <= 0.0:
        cut = np.zeros(n)
    d_r = np.where(act, a / WA, 0.0)
    if T >= P:                                                  # the cap at 0: c no longer moves with qh or a
        d_q[act, act] = a[act]
        d_a[act, act] = qh[act]
        return cut, d_r, d_q, d_a
    if T <= 0.0:
        return cut, d_r, d_q, d_a
    ia = np.flatnonzero(act)
    for i in ia:
        for j in ia:
            d_q[i, j] = a[i] * ((1.0 if i == j else 0.0) - a[j] / WA)
            d_a[i, j] = ((qh[i] - c) if i == j else 0.0) - a[i] * (qh[j] - c) / WA
    return cut, d_r, d_q, d_a
