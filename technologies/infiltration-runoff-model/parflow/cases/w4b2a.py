#!/usr/bin/env python3
"""W4b-2a (docs/plans/2026-10-14-W4b-2a-comparison-accounting-repair-prereg.md, §7 deviation 1): the comparison and accounting
repair, archive only -- the represented coefficient read from the constructed model; the depth, the physical incremental fill
water and the stored free-water volume compared per row; onset and depletion at 1 mm and at the bottom cell centre's
saturation, with the bracket between them; the free-water reconstruction on every resolved frame; both constructions'
budgets on drawn control volumes; the contact's face map; the readability terms of every compared quantity.

    B        tests/test_w4b2a.py, the network and cases suites                                   -> W4b2a_B.json
    A        A-I1 - A-I4 on the archives, then the baseline on K_fo and R1 - R3                  -> W4b2a_A.json
    summary  the contract reading and the predictions                                            -> W4b2a_gates.json
    review   Codex's review of 2026-10-15 (record §10): its values recomputed, read only            -> W4b2a_review.json

Read only: W4b-2r's archive (~/parflow-runs/w4b2r: R1 - R3 and W4b2r_{R,E,review}.json) and W4b-2c's K_fo; no native run, no
input written. A JSON once written is not rewritten, and a stage refuses to run over one. Stops (prereg §1): B fails -> stop;
an A identity fails -> stop (the reader does not reproduce the archive).

    PARFLOW_DIR=~/parflow/install .venv/bin/python parflow/cases/w4b2a.py --stage A --out ~/parflow-runs/w4b2a
"""
import argparse
import json
import math
import os
import subprocess
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "network")))

import w4b_ladder as w                                             # noqa: E402
import w4b2 as w2                                                  # noqa: E402
import w4b2r as r                                                  # noqa: E402
import w4b1f_loam as fl                                            # noqa: E402
from pids_network.sidecar import parflow_host as ph                # noqa: E402

PREREG = "docs/plans/2026-10-14-W4b-2a-comparison-accounting-repair-prereg.md"
OUT = os.path.expanduser("~/parflow-runs/w4b2a")
SRC = r.OUT                                                        # W4b-2r's archive (read only)
RUN_KEYS = tuple(r.RUNS)                                           # R1, R2, R3
PRIMARY = "R3"                                                     # §2.6: the baseline's primary reference
ENDPOINTS, T_A, T_B, NROW = r.ENDPOINTS, r.T_A, r.T_B, r.NROW
THR_MM = (1.0, 31.25)                                              # §2.4: E1, E2 (dz / 2) [mm of the side's own depth]
SAT = 0.999                                                        # §2.4: a saturated cell
TOL = 1e-12                                                        # §3.2 [m^3]
CELL_AREA = r.SEG_W * r.SEG_L                                      # the represented top cell = the resolved strip, per row [m^2]
LAYERS, STRIP = slice(r.FILL_K0, r.FILL_K1 + 1), slice(r.FILL_C0, r.FILL_C1 + 1)
BOOK_KEYS = ("L_in", "L_out", "R_in", "R_out", "Q_out", "O", "wet_in", "wet_out", "G", "resid")
TERMS = ("state", "reconstruction", "bracketing", "conservation")
# §3.5: the predictions' numbers
P3_REL, P4_MIN, P5_MAX, P6_MAX, P7_MIN, P8_REL, P8_MIN, P11_MAX_S = 0.10, 0.010, 0.0174, 5e-4, 15, 0.10, 15, 600


# ---- the coefficient and the depths (pure) ------------------------------------------------------------------------------------
def thr_volume(mm, n):
    """§2.4, §7 deviation 1 (c): a depth threshold as a volume on the side's own coefficient, n w L d [m^3]."""
    return float(n) * r.SEG_W * r.SEG_L * (float(mm) * 1e-3)


def rep_depth(V, n_f):
    """§2.2 (a): the represented row depth [m] from V and the constructed channel's n_f (never the fill's N_F)."""
    return np.asarray(V, float) / (float(n_f) * r.SEG_W * r.SEG_L)


def row_F(d, n, dx, dy):
    """The free water [m^3] of a row from its columns' depths d (..., columns), as w4b2r.frame_meter forms F."""
    return float(n) * (dx * dy * np.asarray(d, float)).sum(axis=-1)


def rep_side(t, V, C):
    """§2.2 (a), §2.4: the represented depth [mm] per boundary and row, and the events at E1 / E2 on V with the constructed n_f."""
    n = C["n_f"]
    thr = tuple(thr_volume(mm, n) for mm in THR_MM)
    return dict(depth_mm=rep_depth(V, n) * 1e3, thr=thr, bracket=bracket(t, V, thr))


# ---- the resolved reconstruction (pure) ------------------------------------------------------------------------------------------
def recon_meter(press, satur, vely, velz, g):
    """§2.4 on one frame: per fill column (all rows, columns 22-25) the bottom extrapolation d_reg (the registered functional)
    and the pressure-zero crossing d_x [m], the head spread over the five layers [m]; per row the saturated fill cells
    (s > SAT), the columns with p_b >= 0 and the strip's pond [m^3]; the domain's subsurface boundary outflows [m^3/d]
    through y = 0, y = ny and z = 0 (§7 deviation 1 (f))."""
    p, s = np.asarray(press, float), np.asarray(satur, float)
    dx, dy, dz = float(g["dx"]), float(g["dy"]), float(g["dz"])
    dzs = np.asarray(g["dzs"], float)
    dzk = dz * dzs[LAYERS]
    zc = np.cumsum(dzk) - 0.5 * dzk
    pf = p[LAYERS, :, STRIP]
    d_reg = r.free_depth(pf[0], dzk[0], r.SEG_D)
    d_x = np.array([[r.zero_crossing_depth(pf[:, j, i], zc, r.SEG_D) for i in range(pf.shape[2])] for j in range(pf.shape[1])])
    vy, vz = np.asarray(vely, float), np.asarray(velz, float)
    ay = (dx * dz * dzs)[:, None]
    return dict(d_reg=d_reg, d_x=d_x, spread=r.head_spread(pf, zc), n_sat=(s[LAYERS, :, STRIP] > SAT).sum(axis=(0, 2)),
                pb_sat=(pf[0] >= 0.0).sum(axis=1), pond_row=(np.maximum(p[-1], 0.0) * dx * dy)[:, STRIP].sum(axis=1),
                bnd_y0=float((-vy[:, 0, :] * ay).sum()), bnd_yN=float((vy[:, -1, :] * ay).sum()), bnd_z0=float((-vz[0] * dx * dy).sum()))


def row_closure(W, s, a, y, y0):
    """§2.3: per row (arrays (frames, rows), cumulative) dW - (s - a - (y_out - y_in)); y[:, j] the face j | j+1 (+ = down the
    trench), y0 the face below the first row."""
    W, s, a, y = (np.asarray(x, float) for x in (W, s, a, y))
    y_in = np.concatenate([np.asarray(y0, float)[:, None], y[:, :-1]], axis=1)
    return W - (s - a - (y - y_in))


def res_rows(S, rule):
    """§2.3: the resolved fill rows' cumulative balance terms under one rule (w4b2r.cumulate): W, s, the net exchange a, y, the
    y = 0 face; the closure of each row 0-18 (they sum to G-R3's) and of the outlet reach (row 19: in from row 18, out through
    the toe's downstream face)."""
    t, M = S["t"], S["M"]
    cum = lambda q: r.cumulate(t, r._rate(np.asarray(q, float), rule), rule)
    W = M["Wc"] - M["Wc"][0]
    s, y, y0 = cum(M["top_in"]), cum(M["y"]), cum(M["y0_fill"])
    an = cum(M["q_net"]).sum(axis=2)
    rows = row_closure(W[:, :NROW], s[:, :NROW], an[:, :NROW], y[:, :NROW], y0)
    reach = row_closure(W[:, NROW:NROW + 1], s[:, NROW:NROW + 1], an[:, NROW:NROW + 1], y[:, NROW:NROW + 1], y[:, NROW - 1])[:, 0]
    return dict(W=W, s=s, a=an, y=y, y0=y0, closure=rows, reach=reach)


# ---- the represented fill system (pure) --------------------------------------------------------------------------------------------
def rep_geom_of(d):
    """The represented host's storage geometry and the per-row masks: the top cell (top layer, j, col) and the sealed cells of
    (j, col). d: shape, dx, dy, thick (per layer k), por, ss, col, sealed (the host's sealed mask)."""
    sh = tuple(d["shape"])
    col = int(d["col"])
    sealed = np.asarray(d["sealed"], bool)
    top_rows, sealed_rows = [], []
    for j in range(NROW):
        m = np.zeros(sh, bool)
        m[sh[0] - 1, j, col] = True
        top_rows.append(m)
        s_ = np.zeros(sh, bool)
        s_[:, j, col] = sealed[:, j, col]
        sealed_rows.append(s_)
    vol = d["dx"] * d["dy"] * np.asarray(d["thick"], float)[:, None, None] * np.ones(sh)
    return dict(por=np.full(sh, float(d["por"])), ss=np.full(sh, float(d["ss"])), vol=vol, area=float(d["dx"] * d["dy"]), col=col,
                top_rows=top_rows, sealed_rows=sealed_rows)


def rep_rows(st, st0, geom, V, pending):
    """§2.2 (b): per row j < NROW at the host state st against st0 -- the top cell's storage gain, its pond's gain, the sealed
    cells' gain (Ss included), V_j and the pending at (j, col) (pending: {segment: m^3}); P_j their sum."""
    S = lambda s_, m: fl.storage(s_["press"], s_["satur"], geom["por"], geom["ss"], geom["vol"], m)
    top = np.array([S(st, m) - S(st0, m) for m in geom["top_rows"]])
    sealed = np.array([S(st, m) - S(st0, m) for m in geom["sealed_rows"]])
    col = geom["col"]
    pond = np.array([(float(st["pond"][j, col]) - float(st0["pond"][j, col])) * geom["area"] for j in range(NROW)])
    Vr = np.asarray(V, float)[:NROW]
    pend = np.array([float(pending.get(j, 0.0)) for j in range(NROW)])
    return dict(V=Vr, top=top, pond=pond, pending=pend, sealed=sealed, P=Vr + top + pond + pend + sealed)


def books_of(ret, n):
    """The booked march's volumes per chunk and segment (chunks 0..n-1) from the retained records [m^3]."""
    return {q: np.array([[0.0 if x is None else float(x) for x in ret[k]["wl"]["books"][q]] for k in range(n)]) for q in BOOK_KEYS}


def books_link(B):
    """§7 deviation 1 (b): each segment's net transfer out through the network's own terms per chunk -- links and routing (out
    minus in), its outlet and its overflow (returned to (19, 6), outside the fill system)."""
    return B["L_out"] - B["L_in"] + B["R_out"] - B["R_in"] + B["Q_out"] + B["O"]


def network_balance(V, I, a, B):
    """A-I3: per chunk and segment, (V_end - V_start) - (I - a - Q_out + L_in - L_out + R_in - R_out - O)."""
    V = np.asarray(V, float)
    return (V[1:] - V[:-1]) - (np.asarray(I, float) - np.asarray(a, float) - B["Q_out"] + B["L_in"] - B["L_out"] + B["R_in"] - B["R_out"] - B["O"])


def books_closure(B, A):
    """A-I4: per chunk, the sum over segments of (gross out + gross in) from the books, minus the chunk's exchange A."""
    return (B["wet_in"] - B["wet_out"] - B["G"]).sum(axis=1) - np.asarray(A, float)


def rep_gross(place, B, i):
    """§2.3: the represented gross exchange over chunks 0..i-1 -- by band layer from the placement (split per chunk) and per
    segment from the books (within-chunk reversals included); + = out of the fill."""
    op, ip = r.directional_place(place, i)
    ob, ib = r.directional_books(B["wet_in"], B["wet_out"], B["G"], i)
    return dict(out_place=op, in_place=ip, out_books=ob, in_books=ib, net_books=ob + ib)


def rep_intake(P, a, link, rain):
    """§2.3: the represented fill system's total intake per chunk and row, T = dP + a + link (its boundary balance), and the
    lateral intake L = T - rain on the top cell; cumulative from t = 0 (row 0 of the cumulative arrays is zero)."""
    P = np.asarray(P, float)
    T = np.diff(P, axis=0) + np.asarray(a, float) + np.asarray(link, float)
    L = T - np.asarray(rain, float)
    cum = lambda x: np.concatenate([np.zeros((1,) + x.shape[1:]), np.cumsum(x, axis=0)])
    return dict(T=T, L=L, T_cum=cum(T), L_cum=cum(L))


def rep_cvs(b, fill_P, pond_fill, Q, A, T, rain_top, net_resid):
    """§2.1, §2.3: the represented control volumes at one endpoint from the domain budget b (w4b2r.domain_budget): the fill
    system (T is its balance: the identity dP - (T - A - Q), and the network books' residual), the soil (rain on it + A - L -
    edge runoff - its storage and pond changes; the host's residual by identity) and the domain."""
    Roff = b["outflow"] - Q
    pond_soil = b["parts"]["pond"] - pond_fill
    L = T - rain_top
    rain_soil = b["rain"] - rain_top
    soil = dict(rain=rain_soil, A=A, L=L, Roff=Roff, dS=b["parts"]["soil"], dPond=pond_soil)
    soil["resid"] = rain_soil + A - L - Roff - soil["dS"] - pond_soil
    return dict(T=T, L=L, fill_system=dict(dP=fill_P, T=T, A=A, Q=Q, identity=fill_P - (T - A - Q), resid=net_resid), soil=soil,
                domain=dict(resid=b["resid"], rain=b["rain"], outflow=b["outflow"]))


# ---- events (pure) ---------------------------------------------------------------------------------------------------------------
def bracket(times, X, thr):
    """§2.4: X (times, rows) in the units of thr = (E1, E2). Per row the events (w4b2r.events) at each and the brackets: onset
    t(E2) - t(E1), depletion t(E1) - t(E2); a bracket missing an end is open (+inf)."""
    e1, e2 = (r.events(times, X, th, T_A, T_B) for th in thr)
    width = lambda lo, hi: (hi - lo) if (lo is not None and hi is not None) else float("inf")
    return dict(E1=e1, E2=e2, onset_width=[width(x, y) for x, y in zip(e1["onset"], e2["onset"])],
                depletion_width=[width(y, x) for x, y in zip(e1["depletion"], e2["depletion"])])


def median_row(widths):
    """§7 deviation 1 (c): the median over rows (None or open = +inf), w4b2r.trench_onsets' convention."""
    vals = sorted(float("inf") if x is None else float(x) for x in widths)
    return vals[len(vals) // 2]


def quantum(times, t_ev):
    """The step that ends at an event time: the chunk length (represented) or the frame interval (resolved)."""
    if t_ev is None or (isinstance(t_ev, float) and math.isinf(t_ev)):
        return None
    t = np.asarray(times, float)
    i = int(np.flatnonzero(np.abs(t - t_ev) <= r.EPS_T)[0])
    return float(t[i] - t[i - 1]) if i > 0 else 0.0


# ---- readability (pure) ------------------------------------------------------------------------------------------------------------
def _num(x):
    return isinstance(x, (int, float, np.integer, np.floating)) and not isinstance(x, (bool, np.bool_)) and not math.isnan(float(x))


def _d(x, y):
    if x is None and y is None:
        return 0.0
    if x is None or y is None:
        return float("inf")
    if x == y:
        return 0.0
    return abs(float(x) - float(y))


def readability(rep, res, recon=None, bracket=None, cons=None):
    """§2.6, §7 deviation 1 (d): the four readability terms of one compared quantity and its category. rep: the represented
    value; res: {R1, R2, R3}; recon / bracket / cons: a number, or 'n/a: <reason>'. delta = |rep - R3|; 'sensitive on <terms>'
    where a term exceeds delta / 3; 'undefined' when a side has no value."""
    v1, v2, v3 = (res.get(k) for k in RUN_KEYS)
    st = dict(max_R1=max(_d(v2, v1), _d(v3, v1)), R3_R2=_d(v3, v2))
    na = lambda x, why: x if x is not None else f"n/a: {why}"
    terms = dict(state=max(st.values()), reconstruction=na(recon, "not given"), bracketing=na(bracket, "not given"),
                 conservation=na(cons, "not given"))
    bad = [q for q, v in (("represented", rep), ("R3", v3)) if v is None or not _num(v) or math.isinf(float(v))]
    if bad:
        return dict(rep=rep, res=res, delta=None, state=st, terms=terms, category=f"undefined: no finite value on {' and '.join(bad)}")
    delta = abs(float(rep) - float(v3))
    sens = [q for q in TERMS if _num(terms[q]) and float(terms[q]) > delta / 3.0]
    return dict(rep=rep, res=res, delta=delta, state=st, terms=terms, category=("sensitive on " + ", ".join(sens)) if sens else "readable")


# ---- §2.5: the face map (data) -------------------------------------------------------------------------------------------------------
_W, _D, _L, _DZ = r.SEG_W, r.SEG_D, r.SEG_L, 0.0625
_HOST_G = "the host grids' terrain-following rule (a slope term on lateral faces)"
_CONTACT_G = "the contact: a radial law, no gravity term"
FACE_MAP = [
    dict(id="side_xm_band", face="side", side="x-", layers="43-46", rows="0-18", area=4 * _DZ * _L, normal="-x (horizontal)",
         gravity=f"{_HOST_G}; {_CONTACT_G}",
         res_owner="the fill | soil x-face at x = 1.375 m (velx[k, j, 22]), layers 43-46",
         res_meter="frame_meter q_net / q_pos / q_neg, bins L46-L43 (summed with the x+ wall)",
         rep_owners=["the lumped contact's side share: its exchange placed in (43-46, j, 5), half the total, by the wet / dry thickness weights"],
         rep_closed=["the sealed cells' x-faces (43-46, j, 5 | 6), FBx 1e-6"],
         placed="in place (the band layers, by the contact's thickness weights)", status="once",
         candidate=dict(owner="a side face of the contact in layers 43-46, placed in its own layer's soil cell (j, 5)")),
    dict(id="side_xp_band", face="side", side="x+", layers="43-46", rows="0-18", area=4 * _DZ * _L, normal="+x (horizontal)",
         gravity=f"{_HOST_G}; {_CONTACT_G}",
         res_owner="the fill | soil x-face at x = 1.625 m (velx[k, j, 26]), layers 43-46",
         res_meter="frame_meter q_net / q_pos / q_neg, bins L46-L43 (summed with the x- wall)",
         rep_owners=["the lumped contact's side share: its exchange placed in (43-46, j, 7), half the total, by the wet / dry thickness weights"],
         rep_closed=["the sealed cells' x-faces (43-46, j, 6 | 7), FBx 1e-6"],
         placed="in place (the band layers, by the contact's thickness weights)", status="once",
         candidate=dict(owner="a side face of the contact in layers 43-46, placed in its own layer's soil cell (j, 7)")),
    dict(id="side_xm_L47", face="side", side="x-", layers="47", rows="0-18", area=_DZ * _L, normal="-x (horizontal)",
         gravity=f"{_HOST_G}; {_CONTACT_G}",
         res_owner="the fill | soil x-face at x = 1.375 m, layer 47", res_meter="frame_meter bin L47 (summed with the x+ wall)",
         rep_owners=["the lumped contact's perimeter share (2D + w includes the layer-47 sides, wet or dry), placed in the band layers 43-46",
                     "the M26 top cell's host x-face (47, j, 5 | 6), FBx 1 (open)"],
         rep_closed=[], placed="misplaced (the contact's share, in the band layers 43-46); the host face in place", status="twice",
         candidate=dict(one_of=["the M26 host face as the top layer's path; the lumped perimeter loses the layer-47 side area",
                                "a contact face in layer 47; the M26 x-face closed"], exclusive=True)),
    dict(id="side_xp_L47", face="side", side="x+", layers="47", rows="0-18", area=_DZ * _L, normal="+x (horizontal)",
         gravity=f"{_HOST_G}; {_CONTACT_G}",
         res_owner="the fill | soil x-face at x = 1.625 m, layer 47", res_meter="frame_meter bin L47 (summed with the x- wall)",
         rep_owners=["the lumped contact's perimeter share (2D + w includes the layer-47 sides, wet or dry), placed in the band layers 43-46",
                     "the M26 top cell's host x-face (47, j, 6 | 7), FBx 1 (open)"],
         rep_closed=[], placed="misplaced (the contact's share, in the band layers 43-46); the host face in place", status="twice",
         candidate=dict(one_of=["the M26 host face as the top layer's path; the lumped perimeter loses the layer-47 side area",
                                "a contact face in layer 47; the M26 x-face closed"], exclusive=True)),
    dict(id="bottom", face="bottom", side="-z", layers="below 43", rows="0-18", area=_W * _L, normal="-z (vertical)",
         gravity="the full gravity term on the resolved face; " + _CONTACT_G,
         res_owner="the fill | soil z-face below layer 43 (velz[43, j, 22:26])", res_meter="frame_meter bin 'bottom'",
         rep_owners=["the lumped contact's perimeter share w (in the wet part whenever supplied), placed laterally in the band layers 43-46 of (j, 5) and (j, 7)"],
         rep_closed=["the sealed cell's bottom face (42 | 43, j, 6), FBz 1e-6"],
         placed="misplaced (laterally, in the band layers; not below the footprint)", status="once",
         candidate=dict(one_of=["kept in the lumped perimeter (as now)",
                                "a bottom face below the footprint, its area w L removed from the lumped perimeter"], exclusive=True)),
    dict(id="top", face="top", side="+z", layers="land surface", rows="0-18", area=_W * _L, normal="+z (vertical)",
         gravity="ParFlow's land-surface face on both",
         res_owner="the land surface over the fill cells (velz[48, j, 22:26]) and the strip's pond", res_meter="frame_meter top_in (s)",
         rep_owners=["the M26 top cell (47, j, 6)'s land surface: rain, its pond, overland; the capture sink in the top cell -> pending -> the network"],
         rep_closed=[], placed="in place", status="once", candidate=dict(owner="unchanged: the M26 cell's land surface and the capture")),
    dict(id="up_row0", face="up", side="-y", layers="43-47", rows="0", area=_W * _D, normal="-y (horizontal)", gravity=_HOST_G,
         res_owner="the domain's y = 0 face at the fill (FluxConst 0; vely[43:48, 0, 22:26])", res_meter="frame_meter y0_fill",
         rep_owners=[], rep_closed=["segment 0 has no upstream link", "the host's y = 0 face (no flow)"],
         placed="no flow on both", status="no flow on both", candidate=dict(owner="no flow (unchanged)")),
    dict(id="up_band", face="up", side="-y", layers="43-46", rows="1-18", area=_W * 4 * _DZ, normal="-y (horizontal)", gravity=_HOST_G,
         res_owner="the fill | fill y-face j-1 | j (vely[43:47, j, 22:26])", res_meter="frame_meter y (row j-1), fill layers",
         rep_owners=["the network link j-1 -> j (Darcy through the upwind wetted section; the channel spans layers 43-47)",
                     "the sealed strip's host y-face (43-46, j-1 | j, 6), FBy 1 (open between two sealed cells)"],
         rep_closed=[], placed="in place", status="twice",
         candidate=dict(owner="the network link; the sealed strip's y-faces closed (FBy 1e-6)")),
    dict(id="up_L47", face="up", side="-y", layers="47", rows="1-18", area=_W * _DZ, normal="-y (horizontal)", gravity=_HOST_G,
         res_owner="the fill | fill y-face j-1 | j, layer 47", res_meter="frame_meter y (row j-1), fill layers",
         rep_owners=["the network link j-1 -> j (its section spans layer 47)", "the M26 top cells' host y-face (47, j-1 | j, 6), FBy 1 (open)"],
         rep_closed=[], placed="in place", status="twice",
         candidate=dict(one_of=["the M26 host y-face as the top layer's along path; the link's section limited to layers 43-46",
                                "the network link; the M26 y-faces closed"], exclusive=True)),
    dict(id="down_band", face="down", side="+y", layers="43-46", rows="0-17", area=_W * 4 * _DZ, normal="+y (horizontal)", gravity=_HOST_G,
         res_owner="the fill | fill y-face j | j+1 (vely[43:47, j+1, 22:26])", res_meter="frame_meter y (row j), fill layers",
         rep_owners=["the network link j -> j+1 (Darcy through the upwind wetted section; the channel spans layers 43-47)",
                     "the sealed strip's host y-face (43-46, j | j+1, 6), FBy 1 (open between two sealed cells)"],
         rep_closed=[], placed="in place", status="twice",
         candidate=dict(owner="the network link; the sealed strip's y-faces closed (FBy 1e-6)")),
    dict(id="down_L47", face="down", side="+y", layers="47", rows="0-17", area=_W * _DZ, normal="+y (horizontal)", gravity=_HOST_G,
         res_owner="the fill | fill y-face j | j+1, layer 47", res_meter="frame_meter y (row j), fill layers",
         rep_owners=["the network link j -> j+1 (its section spans layer 47)", "the M26 top cells' host y-face (47, j | j+1, 6), FBy 1 (open)"],
         rep_closed=[], placed="in place", status="twice",
         candidate=dict(one_of=["the M26 host y-face as the top layer's along path; the link's section limited to layers 43-46",
                                "the network link; the M26 y-faces closed"], exclusive=True)),
    dict(id="down_band_row18", face="down", side="+y", layers="43-46", rows="18", area=_W * 4 * _DZ, normal="+y (horizontal)", gravity=_HOST_G,
         res_owner="the fill | toe-fill y-face 18 | 19 (vely[43:47, 19, 22:26]): internal, into the outlet reach",
         res_meter="frame_meter y (row 18) -> y18",
         rep_owners=["the network outlet (FreeOutfall at segment 18: K_f A_w (h - z_out) / L_end); Q leaves the model"],
         rep_closed=["the sealed cells' y-face (43-46, 18 | 19, 6), FBy 1e-6 (the toe row's column 6 is soil)"],
         placed="an external boundary (the resolved transfer is internal, into the toe fill)", status="once", external=True,
         candidate=dict(owner="the network outlet")),
    dict(id="down_L47_row18", face="down", side="+y", layers="47", rows="18", area=_W * _DZ, normal="+y (horizontal)", gravity=_HOST_G,
         res_owner="the fill | toe-fill y-face 18 | 19, layer 47: internal", res_meter="frame_meter y (row 18) -> y18",
         rep_owners=["the network outlet (its section spans layer 47); Q leaves the model",
                     "the M26 top cell's host y-face (47, 18 | 19, 6), FBy 1 (open), into the toe row's soil cell"],
         rep_closed=[], placed="the outlet part an external boundary; the host part into the toe soil", status="twice", external=True,
         candidate=dict(one_of=["the network outlet; the M26 y-face closed",
                                "the M26 host face as the top layer's outlet path; the outlet's section limited to layers 43-46"], exclusive=True)),
]
FACE_ROW_GROUPS = dict(up=("0", "1-18"), down=("0-17", "18"))
P9_PREDICTED = dict(twice=["side_xm_L47", "side_xp_L47"], misplaced=["bottom"], external=["down_band_row18", "down_L47_row18"], absent=[])


def face_checks(fm):
    """§2.5's identities: the side areas sum to 2 D L, the bottom is w L, the radial perimeter (2D + w) L their sum, the top w L,
    each up / down group w D; ids unique; each face's status agrees with its owners; each candidate has one owner (or an
    exclusive choice of one)."""
    a = lambda **k: sum(f["area"] for f in fm if all(f[q] == v for q, v in k.items()))
    eq = lambda x, y: abs(x - y) <= 1e-15 * max(abs(y), 1.0)
    side, bottom = a(face="side"), a(face="bottom")
    chk = dict(ids_unique=len({f["id"] for f in fm}) == len(fm), sides=eq(side, 2 * _D * _L), bottom=eq(bottom, _W * _L),
               perimeter=eq((2 * _D + _W) * _L, side + bottom), top=eq(a(face="top"), _W * _L),
               up_down=all(eq(a(face=k, rows=g), _W * _D) for k, gs in FACE_ROW_GROUPS.items() for g in gs))
    bad_status, bad_cand = [], []
    for f in fm:
        n = len(f["rep_owners"])
        ok = dict(once=n == 1, twice=n == 2).get(f["status"], n == 0 and f["status"] in ("not at all", "no flow on both"))
        if not ok:
            bad_status.append(f["id"])
        c = f["candidate"]
        one = isinstance(c.get("owner"), str) and "one_of" not in c
        choice = ("owner" not in c and isinstance(c.get("one_of"), list) and len(c["one_of"]) >= 2 and all(isinstance(x, str) for x in c["one_of"])
                  and c.get("exclusive") is True)
        if not (one or choice):
            bad_cand.append(f["id"])
    chk.update(status=not bad_status, candidates=not bad_cand)
    return dict(pass_=bool(all(chk.values())), checks=chk, bad_status=bad_status, bad_candidates=bad_cand)


def face_findings(fm):
    """§2.5: the faces with two owners, the misplaced ones, the ones represented as an external boundary where the resolved
    transfer is internal, and the ones not represented at all."""
    return dict(twice=[f["id"] for f in fm if f["status"] == "twice"], misplaced=[f["id"] for f in fm if f["placed"].startswith("misplaced")],
                external=[f["id"] for f in fm if f.get("external")], absent=[f["id"] for f in fm if f["status"] == "not at all"])


# ---- the deep comparison (A-I1) and the contract reading (pure) ------------------------------------------------------------------
def deep_diff(x, y, exact=(), _path="", _ex=False, _out=None):
    """A-I1: walk two JSON-ready structures; the largest absolute numeric difference, and the paths that differ in structure,
    type, text, truth or (under a key in `exact`) in any number at all."""
    out = _out if _out is not None else dict(max_abs=0.0, mismatch=[], n=0)
    if isinstance(x, dict) and isinstance(y, dict):
        if set(x) != set(y):
            out["mismatch"].append(f"{_path}: keys {sorted(set(x) ^ set(y))[:5]}")
        for k in sorted(set(x) & set(y)):
            deep_diff(x[k], y[k], exact, f"{_path}/{k}", _ex or k in exact, out)
    elif isinstance(x, (list, tuple)) and isinstance(y, (list, tuple)):
        if len(x) != len(y):
            out["mismatch"].append(f"{_path}: length {len(x)} != {len(y)}")
        else:
            for i, (p, q) in enumerate(zip(x, y)):
                deep_diff(p, q, exact, f"{_path}[{i}]", _ex, out)
    elif _num(x) and _num(y):
        out["n"] += 1
        d = 0.0 if x == y else abs(float(x) - float(y))
        if _ex and x != y:
            out["mismatch"].append(f"{_path}: {x} != {y} (exact)")
        out["max_abs"] = max(out["max_abs"], d)
    else:
        nan = lambda v: isinstance(v, float) and math.isnan(v)
        same = (nan(x) and nan(y)) or (type(x) is type(y) and x == y) or (x is None and y is None)
        if not same:
            out["mismatch"].append(f"{_path}: {x!r} != {y!r}")
    return out


def _finite_tree(v):
    if v is None:
        return True                                                   # an event that does not occur
    if isinstance(v, (bool, np.bool_, str)):
        return True
    if _num(v):
        return True
    if isinstance(v, float) and math.isnan(v):
        return False
    if isinstance(v, dict):
        return len(v) > 0 and all(_finite_tree(x) for x in v.values())
    if isinstance(v, (list, tuple)):
        return len(v) > 0 and all(_finite_tree(x) for x in v)
    return False


def _defined(v):
    if v is None:
        return False
    if isinstance(v, str):
        return v.startswith("absent")                                 # a marked absence, with its reason
    if _num(v):
        return True
    if isinstance(v, float) and math.isnan(v):
        return False
    return isinstance(v, (dict, list, tuple)) and _finite_tree(v)


def _resid_ok(v):
    if isinstance(v, (list, tuple)):
        return len(v) > 0 and all(_num(x) for x in v)
    return _num(v)


def contract_reading(Ac):
    """§3.4: 'complete' when every term is defined on both sides or marked absent on one with its reason, every control
    volume's budget carries a residual, and every compared quantity carries its four readability terms; else 'incomplete'
    with the list."""
    miss = []
    for t_ in Ac["terms"]:
        for side in ("rep", "res"):
            if not _defined(t_.get(side)):
                miss.append(f"term {t_['id']} ({side})")
    for b in Ac["budgets"]:
        if not _resid_ok(b.get("resid")):
            miss.append(f"budget {b['cv']} ({b['side']})")
    for q in Ac["compared"]:
        if not all(k in q["readability"]["terms"] for k in TERMS):
            miss.append(f"readability {q['id']}")
    return ("complete", []) if not miss else ("incomplete", miss)


# ---- Codex review 2026-10-15 (record §10): the schema reader, the closure kinds, the semantic flags (pure) -----------------------
# The registered reader above stays as it was (W4b2a_gates.json's reading). Version 2 reads the declared evidence by field: every
# expected term, budget and compared item present, each value in its declared shape and finite, and None / +inf only where the
# field declares an event that does not occur, a right-censored one, or an open bracket. "complete" means the declared evidence
# is present, explicit unknowns included -- not that its physics is validated or its uncertainty qualified.
READER_VERSION = 2
NE = len(ENDPOINTS)
_SER, _ABS = ("arr", (NE, NROW)), ("absent",)
CONTRACT_SCHEMA = {
    "2.2 coefficient": (("num",), ("num",)),
    "2.2 (a) depth per row": (_SER, _SER),
    "2.2 (a) depth at the zero crossing": (_ABS, _SER),
    "2.2 (b) physical fill water per row": (_SER, _SER),
    "2.2 (b) its parts": (("map", {q: _SER for q in ("V", "top", "pond", "pending", "sealed")}), ("map", dict(W=_SER, strip_pond=_SER))),
    "2.2 (c) stored free water": (_SER, _SER),
    "2.2 outlet reach (row 19)": (_ABS, ("records", NE, ("W", "F", "s", "a", "a_pos", "a_neg", "y_in", "y_out", "closure"))),
    "2.3 net exchange": (_SER, _SER),
    "2.3 gross out": (_SER, _SER),
    "2.3 gross in": (_SER, _SER),
    "2.3 exchange by layer": (("map", dict(out=("arr", (NE, NROW, len(r.REP_BAND))), in_=("arr", (NE, NROW, len(r.REP_BAND))))),
                              ("map", dict(out=("arr", (NE, len(r.BINS))), in_=("arr", (NE, len(r.BINS)))))),
    "2.3 the network's delivery I": (_SER, _ABS),
    "2.3 external outflow / downstream transfer": (("arr", (NE,)), ("arr", (NE,))),
    "2.3 total intake": (_SER, _SER),
    "2.3 lateral intake": (_SER, _SER),
    "2.3 top intake": (_ABS, _SER),
    "2.3 along-fill transfers": (_SER, _SER),
    "2.3 host residual": (("arr", (NE,)), _ABS),
    "2.4 events and brackets": (("events",), ("events",)),
    "2.4 the reconstruction": (_ABS, ("recon",)),
    "2.5 face map": (("faces", len(FACE_MAP)), ("faces", len(FACE_MAP))),
}
BUDGET_IDS = (("fill system", "rep"), ("fill system", "res"), ("outlet reach", "res"), ("soil", "rep"), ("soil", "res"),
              ("domain", "rep"), ("domain", "res"))
# review §2: what each budget's residual is. 'metered': independent meters on every term; 'identity': a term defined by the
# balance, so the residual cannot test it; 'allocation': a remainder assigned to this volume, not located in it.
CLOSURE_KINDS = {
    ("fill system", "rep"): dict(kind="identity", note="T is defined by the fill system's balance (dP - (T - A - Q) = 0); the network "
                                 "books' own residual is metered (<= 2.6e-11 L), the composite fill's host part is not"),
    ("fill system", "res"): dict(kind="metered", note="dW - (in - out) on the resolved fill's metered faces"),
    ("outlet reach", "res"): dict(kind="metered", note="the toe reach's metered faces"),
    ("soil", "rep"): dict(kind="allocation", note="the domain residual assigned to the soil because the fill's is an identity; not located"),
    ("soil", "res"): dict(kind="allocation", note="the domain residual less the metered fill and reach closures; not located"),
    ("domain", "rep"): dict(kind="metered", note="the host ledger with Ss: rain, outflow and storage"),
    ("domain", "res"): dict(kind="metered", note="ParFlow's domain balance: rain, outflow and storage"),
}
TOTAL_IDS = ("depth_mean_mm", "P", "V_F", "A_net", "gross_out", "gross_in", "T", "L")
ROW_IDS = ("depth_mm", "P", "V_F", "A_net", "gross_out", "gross_in", "T", "L")
EVENT_IDS = ("E1_onset", "E2_onset", "E1_depletion", "E2_depletion")
SUMMARY_IDS = ("E1_onset_first", "E1_onset_median", "E2_onset_first", "E2_onset_median")
EV_LABELS = ("dry at t_a", "depleted", "ponded at t_b")
RECON_KEYS = ("max_abs_dF_total", "at_t", "max_abs_dF_row", "n_frames", "n_frames_differ", "first_differ", "last_differ", "E1_same",
              "E2_onset_rows_differ", "E2_depletion_rows_differ", "E2_columns", "E1_is_registered", "fill_closure_matches_GR3")


def expected_compared_ids():
    """The ids `contract` gives the compared items (prereg §2.6, §3.3): totals and rows at every endpoint, events per row, the
    onsets' first and median rows."""
    ids = {f"{q}@{e}#None" for e in ENDPOINTS for q in TOTAL_IDS}
    ids |= {f"{q}@{e}#{j}" for e in ENDPOINTS for q in ROW_IDS for j in range(NROW)}
    ids |= {f"{q}@None#{j}" for q in EVENT_IDS for j in range(NROW)}
    return ids | {f"{q}@None#None" for q in SUMMARY_IDS}


def _fin(x):
    return _num(x) and math.isfinite(float(x))


def _arr_check(v, shape, path=""):
    if not isinstance(v, (list, tuple)):
        return [f"{path or '.'}: missing value" if v is None else f"{path or '.'}: not an array"]
    if len(v) != shape[0]:
        return [f"{path or '.'}: shape (length {len(v)}, not {shape[0]})"]
    out = []
    for i, x in enumerate(v):
        if len(shape) > 1:
            out += _arr_check(x, shape[1:], f"{path}[{i}]")
        elif x is None:
            out.append(f"{path}[{i}]: missing value")
        elif not _fin(x):
            out.append(f"{path}[{i}]: non-finite")
    return out


def _events_check(v):
    out = []
    if not isinstance(v, dict) or not {"E1", "E2", "onset_width", "depletion_width"} <= set(v):
        return ["events: missing fields"]
    for E in ("E1", "E2"):
        e = v[E]
        if not isinstance(e, dict) or not all(isinstance(e.get(k), list) and len(e[k]) == NROW for k in ("onset", "depletion", "state_ta", "ponded_tb", "label")):
            out.append(f"{E}: missing or short fields")
            continue
        for j in range(NROW):
            on, dep, st, pb, lab = (e[k][j] for k in ("onset", "depletion", "state_ta", "ponded_tb", "label"))
            if lab not in EV_LABELS or st not in ("ponded", "dry") or not isinstance(pb, bool):
                out.append(f"{E} row {j}: label / state / ponded_tb not declared")
                continue
            if on is not None and not _fin(on):
                out.append(f"{E} row {j}: onset non-finite")
            if dep is not None and not _fin(dep):
                out.append(f"{E} row {j}: depletion non-finite")
            if (lab == "dry at t_a") != (st == "dry"):
                out.append(f"{E} row {j}: label and state at t_a disagree")
            if on is None and st != "dry":
                out.append(f"{E} row {j}: no onset, but ponded at t_a")
            if (dep is None) != (lab != "depleted"):
                out.append(f"{E} row {j}: depletion missing without its censoring" if dep is None else f"{E} row {j}: a depletion time on a row not depleted")
            if lab == "ponded at t_b" and not pb:
                out.append(f"{E} row {j}: right-censored but not ponded at t_b")
    for wkey, kind in (("onset_width", "onset"), ("depletion_width", "depletion")):
        w = v[wkey]
        if not isinstance(w, list) or len(w) != NROW:
            out.append(f"{wkey}: missing or short")
            continue
        if out:
            continue
        for j in range(NROW):
            open_ = v["E1"][kind][j] is None or v["E2"][kind][j] is None
            x = w[j]
            if not _num(x):
                out.append(f"{wkey} row {j}: missing value")
            elif open_ != (math.isinf(float(x)) and float(x) > 0):
                out.append(f"{wkey} row {j}: open bracket {'not declared' if open_ else 'with both ends'}")
    return out


def _recon_check(v):
    out = []
    if not isinstance(v, dict) or set(v) != set(RUN_KEYS):
        return ["recon: not one entry per run"]
    for k, x in v.items():
        if not isinstance(x, dict) or not set(RECON_KEYS) <= set(x):
            out.append(f"{k}: missing fields")
            continue
        for q in ("max_abs_dF_total", "at_t", "max_abs_dF_row", "fill_closure_matches_GR3"):
            if not _fin(x[q]):
                out.append(f"{k}/{q}: missing or non-finite")
        for q in ("n_frames", "n_frames_differ"):
            if not (isinstance(x[q], int) and not isinstance(x[q], bool) and x[q] >= 0):
                out.append(f"{k}/{q}: not a count")
        for q in ("E1_same", "E1_is_registered"):
            if not isinstance(x[q], bool):
                out.append(f"{k}/{q}: not a truth value")
        span = (x["first_differ"], x["last_differ"])
        if isinstance(x["n_frames_differ"], int) and x["n_frames_differ"] > 0:
            if not all(_fin(s) for s in span):
                out.append(f"{k}: frames differ without their span")
        elif any(s is not None for s in span):
            out.append(f"{k}: a span without differing frames")
        for q in ("E2_onset_rows_differ", "E2_depletion_rows_differ"):          # the empty set is a value ('no row differs')
            if not (isinstance(x[q], list) and all(isinstance(j, int) and 0 <= j < NROW for j in x[q])):
                out.append(f"{k}/{q}: not a set of rows")
        c = x["E2_columns"]
        if not (isinstance(c, list) and len(c) == NROW):
            out.append(f"{k}/E2_columns: not one per row")
            continue
        for j, y in enumerate(c):
            n = y.get("cols_at_E2") if isinstance(y, dict) else "x"
            a4 = y.get("all4") if isinstance(y, dict) else "x"
            if not (n is None or (isinstance(n, int) and 0 <= n <= 4)) or not (a4 is None or _fin(a4)):   # None: E2 / all four not reached by t_a
                out.append(f"{k}/E2_columns row {j}: not declared")
    return out


def _check(v, spec):
    """Review §5: the reasons value v fails its declared spec (an empty list when it conforms)."""
    kind = spec[0]
    if kind == "num":
        return [] if _fin(v) else ["missing or non-finite"]
    if kind == "absent":
        return [] if isinstance(v, str) and v.startswith("absent") else ["not a declared absence"]
    if kind == "arr":
        return _arr_check(v, spec[1])
    if kind == "map":
        if not isinstance(v, dict):
            return ["not a map"]
        out = [f"{k}: missing" for k in spec[1] if k not in v]
        return out + [f"{k}{m}" for k, s in spec[1].items() if k in v for m in _check(v[k], s)]
    if kind == "records":
        n, keys = spec[1], spec[2]
        if not (isinstance(v, list) and len(v) == n and all(isinstance(x, dict) for x in v)):
            return ["records: missing or short"]
        return [f"[{i}]/{k}: missing or non-finite" for i, x in enumerate(v) for k in keys if not _fin(x.get(k))]
    if kind == "faces":
        if not (isinstance(v, list) and len(v) == spec[1]):
            return ["faces: missing or short"]
        ok = lambda x: (isinstance(x, str) and x != "") or (isinstance(x, list) and x and all(isinstance(y, str) and y for y in x))
        return [f"[{i}]: no owner or closure named" for i, x in enumerate(v) if not ok(x)]
    if kind == "events":
        return _events_check(v)
    if kind == "recon":
        return _recon_check(v)
    raise ValueError(f"unknown spec {spec!r}")


def _compared_ok(it):
    """Review §5: one compared item -- the four readability terms (a finite number or 'n/a: <reason>'; +inf only as an event's
    open bracket), a category, and a finite delta unless the category declares it undefined."""
    x = it.get("readability")
    if not isinstance(x, dict) or not {"terms", "category", "delta"} <= set(x):
        return ["readability: missing fields"]
    out = []
    terms = x["terms"]
    event = it.get("id", "").split("@")[0] in EVENT_IDS + SUMMARY_IDS
    for q in TERMS:
        v = terms.get(q) if isinstance(terms, dict) else None
        if isinstance(v, str):
            if not v.startswith("n/a:"):
                out.append(f"{q}: not 'n/a: <reason>'")
        elif not _num(v):
            out.append(f"{q}: missing")
        elif not math.isfinite(float(v)) and not (q == "bracketing" and event and float(v) > 0):
            out.append(f"{q}: non-finite")
    cat = x["category"]
    if not (isinstance(cat, str) and (cat == "readable" or cat.startswith("sensitive on ") or cat.startswith("undefined: "))):
        out.append("category: not declared")
    elif not cat.startswith("undefined") and not _fin(x["delta"]):
        out.append("delta: missing without 'undefined'")
    return out


def contract_reading_v2(Ac):
    """Review §5: the schema reading (READER_VERSION 2) -- 'complete' when every term in CONTRACT_SCHEMA is present and conforms
    on both sides, every budget in BUDGET_IDS carries NE finite residuals, the compared items are exactly expected_compared_ids()
    and each conforms, and the face map's checks are present; else 'incomplete' with the reasons."""
    miss = []
    terms = {t.get("id"): t for t in Ac.get("terms", []) if isinstance(t, dict)}
    for tid, specs in CONTRACT_SCHEMA.items():
        t = terms.get(tid)
        if t is None:
            miss.append(f"term {tid}: missing")
            continue
        for side, spec in zip(("rep", "res"), specs):
            why = _check(t.get(side), spec)
            if why:
                miss.append(f"term {tid} ({side}): {'; '.join(why[:3])}{' ...' if len(why) > 3 else ''}")
    miss += [f"term {tid}: not in the schema" for tid in terms if tid not in CONTRACT_SCHEMA]
    bud = {(b.get("cv"), b.get("side")): b for b in Ac.get("budgets", []) if isinstance(b, dict)}
    for key in BUDGET_IDS:
        if key not in bud:
            miss.append(f"budget {key[0]} ({key[1]}): missing")
        elif _arr_check(bud[key].get("resid"), (NE,)):
            miss.append(f"budget {key[0]} ({key[1]}): residuals not {NE} finite values")
    miss += [f"budget {k[0]} ({k[1]}): not in the schema" for k in bud if k not in BUDGET_IDS]
    comp = {q.get("id"): q for q in Ac.get("compared", []) if isinstance(q, dict)}
    exp = expected_compared_ids()
    if exp - set(comp):
        miss.append(f"compared: {len(exp - set(comp))} missing")
    if set(comp) - exp:
        miss.append(f"compared: {len(set(comp) - exp)} not expected")
    bad = [k for k in sorted(set(comp) & exp) if _compared_ok(comp[k])]
    if bad:
        miss.append(f"compared: {len(bad)} not conforming (first {bad[0]})")
    fmc = Ac.get("face_map_checks")
    if not (isinstance(fmc, dict) and isinstance(fmc.get("pass_"), bool)):
        miss.append("face map checks: missing")
    return ("complete", []) if not miss else ("incomplete", miss)


# review §1, §2: what each compared quantity compares, and the status of its error qualification (reported beside the registered
# category, which is kept as the historical output)
_COMPARABILITY = dict(
    P="declared inventories: the represented fill system's physical incremental water against the resolved fill's",
    depth="each side's own functional: the represented stored level against the resolved reconstruction",
    T="provisional: a balance-inferred intake remainder (represented) against metered gross intake (resolved); the boundary partitions "
      "and sign conventions differ",
    A="not like-for-like: different boundary bookings (the represented contact against the resolved fill's faces; record §3.8)",
    event="declared numerical observables: each side's own depth thresholds, sampled at its own interval")
_QUALIFICATION = dict(
    total="unqualified: the represented composite-fill closure is unmeasured (host part); the domain residual is a screening "
          "allocation, not an error bound; R3 is not qualified",
    row="unqualified: the represented host part of the row closure is unknown (the conservation term carries only the network's "
        "residual and the resolved row closure); R3 is not qualified",
    event="unqualified: sampling intervals and threshold sensitivity reported (W4b2a_review.json onset); no spatial / discretization "
          "bound at the thresholds; R3 is not qualified")
_SEM_OF = dict(P="P", depth_mm="depth", depth_mean_mm="depth", V_F="depth", T="T", L="T", A_net="A", gross_out="A", gross_in="A",
               **{q: "event" for q in EVENT_IDS + SUMMARY_IDS})


def semantics(qid, row):
    """Review §2: (comparability, qualification) of one compared quantity; KeyError for an id the contract does not declare."""
    k = _SEM_OF[qid]
    level = "event" if k == "event" else ("total" if row is None else "row")
    return dict(comparability=_COMPARABILITY[k], qualification=_QUALIFICATION[level])


def t_decomposition(rep_e, res_e):
    """Review §1: T_rep - T_res at one endpoint as (sum P + Q) - (sum W + y_last) + (gross out rep - gross out res) + gross in rep
    + the resolved fill closure (dW - (in - out)). A bookkeeping decomposition, not a matched outlet or intake comparison."""
    s1 = float(np.sum(rep_e["P"])) + float(rep_e["Q"])
    s2 = float(np.sum(res_e["W"])) + float(np.asarray(res_e["y"], float)[-1])
    go = float(np.sum(rep_e["out_books"])) - float(np.sum(res_e["a_pos"]))
    gi = float(np.sum(rep_e["in_books"]))
    c = float(res_e["cvs"]["fill_system"]["resid"])
    dT = float(np.sum(rep_e["T"])) - float(np.sum(res_e["T"]))
    return dict(rep_P_plus_Q=s1, res_W_plus_y_last=s2, diff_of_sums=s1 - s2, gross_out_diff=go, rep_gross_in=gi, res_closure=c, T_diff=dT,
                identity=dT - (s1 - s2 + go + gi + c))


# review §3: the face map's thirteen classes as physical interfaces (an up class and a down class describe the same interface)
_INTERFACES = (
    ("x- side, layers 43-46", ("side_xm_band",), "0-18"), ("x+ side, layers 43-46", ("side_xp_band",), "0-18"),
    ("x- side, layer 47", ("side_xm_L47",), "0-18"), ("x+ side, layer 47", ("side_xp_L47",), "0-18"),
    ("bottom", ("bottom",), "0-18"), ("top (land surface)", ("top",), "0-18"), ("y = 0 at row 0", ("up_row0",), "0"),
    ("internal along-trench faces, layers 43-46", ("up_band", "down_band"), "j | j+1, j = 0-17"),
    ("internal along-trench faces, layer 47", ("up_L47", "down_L47"), "j | j+1, j = 0-17"),
    ("toe face 18 | 19, layers 43-46", ("down_band_row18",), "18 | 19"), ("toe face 18 | 19, layer 47", ("down_L47_row18",), "18 | 19"))


def face_interfaces(fm):
    """Review §3: the deduplicated interfaces, each with its face classes, its represented owners (the union over the classes) and
    their number -- a geometric-capacity overlap where two; activity and transfers are read separately (W4b2a_review.json)."""
    by = {f["id"]: f for f in fm}
    out = []
    for name, cls, rows in _INTERFACES:
        owners = []
        for c in cls:
            for o in by[c]["rep_owners"]:
                key = o.replace("j-1 -> j", "j -> j+1").replace("j-1 | j", "j | j+1")
                if key not in owners:
                    owners.append(key)
        out.append(dict(interface=name, classes=list(cls), rows=rows, rep_owners=owners, geometric_owners=len(owners),
                        res_owner=by[cls[0]]["res_owner"]))
    return out


def order_gap(t_rep, dq_rep, t_res, dq_res):
    """Review §4: per row, the earliest the resolved crossing can be (its sampled time less its interval) less the latest the
    represented one can be (its sampled time); > 0: the represented crossing is first whatever the sampling. dq_*: a number or
    a per-row list. Rows without an event on either side are reported, not ordered."""
    q = lambda d, j: d[j] if isinstance(d, (list, tuple, np.ndarray)) else d
    gap, ordered, not_ordered, unobs = [], [], [], []
    for j, (a_, b_) in enumerate(zip(t_rep, t_res)):
        if a_ is None or b_ is None:
            gap.append(None)
            unobs.append(j)
            continue
        g = float(b_) - float(q(dq_res, j)) - float(a_)
        gap.append(g)
        (ordered if g > 0 else not_ordered).append(j)
    fin = [g for g in gap if g is not None]
    return dict(gap=gap, ordered=ordered, not_ordered=not_ordered, not_observed=unobs, min_gap=(min(fin) if fin else None))


def depletion_order(t_rep, lab_rep, dq_rep, t_res, lab_res, dq_res):
    """Review §4: per row, the depletion order with each side's sampling interval and right-censoring at t_b ('ponded at t_b')."""
    q = lambda d, j: d[j] if isinstance(d, (list, tuple, np.ndarray)) else d
    out = []
    for j in range(len(t_rep)):
        lr, ls = lab_rep[j], lab_res[j]
        if lr == "dry at t_a" or ls == "dry at t_a":
            out.append("no event on rep" if lr == "dry at t_a" else "no event on res")
        elif lr == "ponded at t_b" and ls == "ponded at t_b":
            out.append("both right-censored")
        elif lr == "ponded at t_b":
            out.append("rep later (rep right-censored at t_b)")
        elif ls == "ponded at t_b":
            out.append("rep earlier (res right-censored at t_b)")
        else:
            a_, b_ = float(t_rep[j]), float(t_res[j])
            if a_ - float(q(dq_rep, j)) >= b_:
                out.append("rep later")
            elif b_ - float(q(dq_res, j)) >= a_:
                out.append("rep earlier")
            else:
                out.append("overlapping intervals")
    return out


def wet_share_L47(wet, D=r.SEG_D, w=r.SEG_W, band_top=4 * _DZ):
    """Review §3: the share of the lumped contact's wet area on the layer-47 sides, from its wet fraction of 2D + w (the lumped
    law has one flux density over its wet area): the side height above band_top, both sides, over the wet perimeter."""
    per = float(wet) * (2 * D + w)
    if per <= 0.0:
        return 0.0
    hw = (per - w) / 2.0
    return max(hw - band_top, 0.0) * 2.0 / per


# ---- the represented side (K_fo, read only) ------------------------------------------------------------------------------------
def sump_map():
    """The constructed chain's segment -> sump cell (the pending's row): segment j must be (j, REP_COL)."""
    psi, cfg, S_eff, kw = w2.v4_kw("loam", "dry", "rc_fo", "L1")
    seg_sump = w.chain(cfg, "rc_fo", S_eff, profile=kw["profile"])[1]
    return {int(sid): [tuple(int(x) for x in cl) for cl in cells] for sid, cells in seg_sump.items()}


def rep_baseline(C, rb, log=print, kdir=None, endpoints=None):
    """§2.2 - §2.4 on K_fo: per boundary to t_b the row inventories; per chunk the intake T and L; at each endpoint the rows'
    inventories, transfers, gross terms, the control volumes; the events and brackets on V with the constructed n_f.
    W4b-2q: `kdir` = another run directory of the same construction (default K_fo, unchanged); rb['represented'] must be
    that run's (w4b2r.rep_budget(kdir)); `endpoints` = the endpoints a run that stopped early reached (default all eight; the
    events and brackets of a run that did not reach t_b are not read by W4b-2q)."""
    kdir = r.SRC_K if kdir is None else kdir
    eps = ENDPOINTS if endpoints is None else tuple(endpoints)
    X = r.rep_load(kdir)
    t, z = X["t"], X["z"]
    n = t.size - 1
    B = books_of(X["ret"], n)
    cfg = w2.v4_cfg("loam", "rc_fo")
    geom = rep_geom_of(dict(shape=np.asarray(z["press"]).shape, dx=cfg.dx, dy=cfg.dy, thick=cfg.thick_k(), por=ph.vg_of(cfg).theta_s,
                            ss=ph.SS, col=r.REP_COL, sealed=cfg.sealed_mask()))
    iB = r._ix(t, max(eps))
    st0 = r.rep_state(kdir, 0, z)
    rows, subs, keys = [], [], set()
    for i in range(iB + 1):
        ck = r._ck_at(kdir, i, X["ret"])
        keys |= set(int(k) for k in ck["removed_prev"])
        rows.append(rep_rows(r.rep_state(kdir, i, z), st0, geom, X["V"][i], ck["removed_prev"]))
        subs.append(float(ck["host"]["subsurf_out"]))
    parts = {q: np.array([x[q] for x in rows]) for q in ("V", "top", "pond", "pending", "sealed", "P")}
    rain = np.array([r._rain_to(t[k + 1]) - r._rain_to(t[k]) for k in range(iB)]) * (CELL_AREA / r.BOX_AREA)
    link = books_link(B)
    it = rep_intake(parts["P"], X["a"][:iB], link[:iB], rain[:, None])
    nb = network_balance(X["V"], X["s"], X["a"], B)
    crow = json.loads(str(z["rows"]))
    if np.any(np.abs(t - T_B) <= r.EPS_T):
        side = rep_side(t, X["V"], C)
    else:                                                              # W4b-2q §10 deviation 2: a run short of t_b has no events
        side = dict(depth_mm=rep_depth(X["V"], C["n_f"]) * 1e3, thr=None, bracket=None)
    spill = np.asarray(z["spill"], float)
    checks = dict(pending_keys=sorted(keys), spill_max=float(np.abs(spill).max()), O_max=float(np.abs(B["O"]).max()),
                  R_max=float(max(np.abs(B["R_in"]).max(), np.abs(B["R_out"]).max())),
                  per_row_T_complete=bool(np.abs(spill[:iB + 1]).max() == 0.0))
    at = {}
    for e in eps:
        i = r._ix(t, e)
        g = rep_gross(X["place"], B, i)
        rain_top = r._rain_to(e) * CELL_AREA / r.BOX_AREA
        a_rows = X["a"][:i].sum(axis=0)
        Q = float(X["Q"][:i].sum())
        b = rb["represented"][str(e)]
        T, L = it["T_cum"][i], it["L_cum"][i]
        cv = rep_cvs(b, fill_P=float(parts["P"][i].sum()), pond_fill=float(parts["pond"][i].sum()), Q=Q, A=float(a_rows.sum()), T=float(T.sum()),
                     rain_top=rain_top * NROW, net_resid=float(nb[:i].sum()))
        at[str(e)] = dict(i=i, t=float(t[i]), depth_mm=side["depth_mm"][i, :NROW], **{q: parts[q][i] for q in parts}, A=a_rows,
                          out_books=g["out_books"], in_books=g["in_books"], out_place=g["out_place"], in_place=g["in_place"],
                          I=X["s"][:i].sum(axis=0), link=link[:i].sum(axis=0), Q=Q, Roff=float(X["Roff"][:i].sum()), T=T, L=L,
                          rain_top=rain_top, T_plus_gross_in=T + np.abs(g["in_books"]), net_resid_rows=nb[:i].sum(axis=0),
                          host_resid=float(sum(float(crow[k]["resid"]) for k in range(i))), subsurf_out=subs[i], cvs=cv)
    q = lambda ts: [quantum(t, x) for x in ts]
    ev = side["bracket"]
    return dict(t=t, at=at, bracket=ev, thr=side["thr"], checks=checks,
                quanta=(None if ev is None else dict(E1_onset=q(ev["E1"]["onset"]), E2_onset=q(ev["E2"]["onset"]), E1_depletion=q(ev["E1"]["depletion"]),
                                                     E2_depletion=q(ev["E2"]["depletion"]))),
                chunk_T=it["T"], chunk_L=it["L"], chunk_t=t[:iB + 1])


# ---- the resolved side (R1 - R3, read only) ---------------------------------------------------------------------------------------
def res_frames(run, log=print, extra=None):
    """Every frame of the run read once: w4b2r.frame_meter (stacked as w4b2r.res_series stacks it) and recon_meter. W4b-2q:
    `extra(frame, meter, geom)` is called on every frame too, its dicts stacked into S['extra'] (default None: unchanged)."""
    idx = run.index()
    g = run.geom()
    frames, rec, missing, ext = [], [], [], []
    t0 = time.perf_counter()
    for n, (ph_, i, _t) in enumerate(idx):
        f = run.frame(ph_, i)
        m = r.frame_meter(f["press"], f["satur"], f["velx"], f["vely"], f["velz"], g)
        if i > 0 and not m["vel_any"]:
            missing.append([ph_, i])
        frames.append(m)
        rec.append(recon_meter(f["press"], f["satur"], f["vely"], f["velz"], g))
        if extra is not None:
            ext.append(extra(f, m, g))
        if n and n % 400 == 0:
            log(f"    {run.name}: {n} / {len(idx)} frames ({time.perf_counter() - t0:.0f} s)")
    S = dict(t=np.array([x[2] for x in idx]), idx=idx, M=r._stack(frames), vel_missing=missing)
    if extra is not None:
        S["extra"] = {k: np.array([x[k] for x in ext]) for k in ext[0]}
    return S, {k: np.array([x[k] for x in rec]) for k in rec[0]}


def res_baseline(run, S, Rc, rb_k):
    """§2.2 - §2.4 on one resolved run: the reconstructions on every frame, the events and brackets under each, and at every
    endpoint the rows' inventories, transfers and closures, the outlet reach, the boundary faces and the control volumes
    (right-endpoint rule primary; the trapezoid's totals beside)."""
    t = S["t"]
    F_reg, F_x = row_F(Rc["d_reg"], r.N_F, run.dx, run.dy), row_F(Rc["d_x"], r.N_F, run.dx, run.dy)
    thr = tuple(thr_volume(mm, r.N_F) for mm in THR_MM)
    br = dict(reg=bracket(t, F_reg[:, :NROW], thr), cross=bracket(t, F_x[:, :NROW], thr))
    dF = F_x[:, :NROW] - F_reg[:, :NROW]
    differ = (Rc["d_x"][:, :NROW] != Rc["d_reg"][:, :NROW]).any(axis=(1, 2))
    tot = np.abs(dF.sum(axis=1))
    rowmax = np.abs(dF).max(axis=1)
    ia = r._ix(t, T_A)
    e2 = []
    for j in range(NROW):
        on2 = br["reg"]["E2"]["onset"][j]
        hit = np.flatnonzero(Rc["pb_sat"][:ia + 1, j] == 4)
        e2.append(dict(cols_at_E2=(int(Rc["pb_sat"][r._ix(t, on2), j]) if on2 is not None else None), all4=(float(t[hit[0]]) if hit.size else None)))
    recon = dict(max_abs_dF_total=float(tot.max()), at_t=float(t[int(np.argmax(tot))]), max_abs_dF_row=float(rowmax.max()),
                 n_frames=int(t.size), n_frames_differ=int(differ.sum()),
                 first_differ=(float(t[np.flatnonzero(differ)[0]]) if differ.any() else None),
                 last_differ=(float(t[np.flatnonzero(differ)[-1]]) if differ.any() else None),
                 E1_same=bool(br["reg"]["E1"] == br["cross"]["E1"]), E2_onset_rows_differ=[j for j in range(NROW) if br["reg"]["E2"]["onset"][j] != br["cross"]["E2"]["onset"][j]],
                 E2_depletion_rows_differ=[j for j in range(NROW) if br["reg"]["E2"]["depletion"][j] != br["cross"]["E2"]["depletion"][j]],
                 dF_total=dF.sum(axis=1), E2_columns=e2)
    rows = {rule: res_rows(S, rule) for rule in ("right", "trap")}
    q = {rule: r.res_at(S, rule) for rule in ("right", "trap")}
    bnd = {rule: {k: r.cumulate(t, r._rate(Rc[f"bnd_{k}"], rule), rule) for k in ("y0", "yN", "z0")} for rule in ("right", "trap")}
    at = {}
    for e in ENDPOINTS:
        n = r._ix(t, e)
        R_, q_ = rows["right"], q["right"]
        a_pos, a_neg = q_["a_pos"][n].sum(axis=1), q_["a_neg"][n].sum(axis=1)
        rain_strip = r._rain_to(e) * CELL_AREA / r.BOX_AREA
        s = R_["s"][n, :NROW]
        b_out = float(sum(bnd["right"][k][n] for k in ("y0", "yN", "z0")))
        dom = rb_k[str(e)]
        fill_tot, reach = float(R_["closure"][n].sum()), float(R_["reach"][n])
        Rt, qt = rows["trap"], q["trap"]
        at[str(e)] = dict(
            n=n, t=float(t[n]), W=R_["W"][n, :NROW], F_reg=F_reg[n, :NROW], F_x=F_x[n, :NROW],
            d_reg_mm=Rc["d_reg"][n, :NROW].mean(axis=1) * 1e3, d_x_mm=Rc["d_x"][n, :NROW].mean(axis=1) * 1e3, pond_row=Rc["pond_row"][n, :NROW],
            s=s, a=R_["a"][n, :NROW], a_pos=a_pos[:NROW], a_neg=a_neg[:NROW], a_pos_bins=q_["a_pos"][n, :NROW].sum(axis=0),
            a_neg_bins=q_["a_neg"][n, :NROW].sum(axis=0), y=R_["y"][n, :NROW], y0=float(R_["y0"][n]), closure=R_["closure"][n],
            T=s + np.abs(a_neg[:NROW]), L=s - rain_strip + np.abs(a_neg[:NROW]), rain_strip=rain_strip,
            spread_max=float(Rc["spread"][n, :NROW].max()), n_sat=int(Rc["n_sat"][n, :NROW].sum()),
            reach=dict(W=float(R_["W"][n, NROW]), F=float(F_reg[n, NROW]), s=float(R_["s"][n, NROW]), a=float(R_["a"][n, NROW]),
                       a_pos=float(a_pos[NROW]), a_neg=float(a_neg[NROW]), y_in=float(R_["y"][n, NROW - 1]), y_out=float(R_["y"][n, NROW]), closure=reach),
            bnd={k: float(bnd["right"][k][n]) for k in ("y0", "yN", "z0")},
            cvs=dict(fill_system=dict(resid=fill_tot, sign="dS - (in - out)"), outlet_reach=dict(resid=reach, sign="dS - (in - out)"),
                     soil=dict(resid=dom["resid"] - b_out + fill_tot + reach, sign="in - out - dS (the domain's)", boundary_out=b_out),
                     domain=dict(resid=dom["resid"], resid_with_boundary_faces=dom["resid"] - b_out, sign="in - out - dS", outflow=dom["outflow"])),
            trap=dict(A=float(Rt["a"][n, :NROW].sum()), gross_out=float(qt["a_pos"][n, :NROW].sum()), gross_in=float(qt["a_neg"][n, :NROW].sum()),
                      s=float(Rt["s"][n, :NROW].sum()), T=float(Rt["s"][n, :NROW].sum() + np.abs(qt["a_neg"][n, :NROW].sum())),
                      closure=float(Rt["closure"][n].sum()), reach=float(Rt["reach"][n])))
    q_ = lambda ts: [quantum(t, x) for x in ts]
    ev = br["reg"]
    return dict(at=at, bracket=br, recon=recon, frame_dt=float(np.diff(t).max()),
                quanta=dict(E1_onset=q_(ev["E1"]["onset"]), E2_onset=q_(ev["E2"]["onset"]), E1_depletion=q_(ev["E1"]["depletion"]),
                            E2_depletion=q_(ev["E2"]["depletion"])))


# ---- the comparison under the contract ---------------------------------------------------------------------------------------------
def _mx(*xs):
    v = [float(x) for x in xs if x is not None]
    return max(v) if v else None


def compared(rep, res, C):
    """§2.6, §3.3: every compared quantity with its represented and resolved values (R1 - R3) and its readability -- the
    inventories (a) - (c) and the transfers per row and in total at each endpoint; the events per row and their first / median
    rows. The external outflow against the downstream transfer is reported, not compared."""
    items = []
    nrep, nres = C["n_f"], r.N_F
    to_mm = lambda vol, rows: _mx(vol / (nrep * r.SEG_W * r.SEG_L * rows) * 1e3, vol / (nres * r.SEG_W * r.SEG_L * rows) * 1e3)
    P3 = res[PRIMARY]
    for e in ENDPOINTS:
        se = str(e)
        A_, R = rep["at"][se], {k: res[k]["at"][se] for k in RUN_KEYS}
        p = R[PRIMARY]
        c_tot = _mx(abs(A_["cvs"]["domain"]["resid"]), abs(p["cvs"]["domain"]["resid"]), abs(p["cvs"]["fill_system"]["resid"]))
        endpoint = "n/a: an endpoint state (exact frames and chunk boundaries)"
        metered = "n/a: metered, not reconstructed"
        tot = dict(
            depth_mean_mm=(float(np.mean(A_["depth_mm"])), {k: float(np.mean(R[k]["d_reg_mm"])) for k in RUN_KEYS},
                           abs(float(np.mean(p["d_reg_mm"])) - float(np.mean(p["d_x_mm"]))), to_mm(c_tot, NROW)),
            P=(float(np.sum(A_["P"])), {k: float(np.sum(R[k]["W"])) for k in RUN_KEYS}, metered, c_tot),
            V_F=(float(np.sum(A_["V"])), {k: float(np.sum(R[k]["F_reg"])) for k in RUN_KEYS}, abs(float(np.sum(p["F_reg"]) - np.sum(p["F_x"]))), c_tot),
            A_net=(float(np.sum(A_["A"])), {k: float(np.sum(R[k]["a"])) for k in RUN_KEYS}, metered, c_tot),
            gross_out=(float(np.sum(A_["out_books"])), {k: float(np.sum(R[k]["a_pos"])) for k in RUN_KEYS}, metered, c_tot),
            gross_in=(float(np.sum(A_["in_books"])), {k: float(np.sum(R[k]["a_neg"])) for k in RUN_KEYS}, metered, c_tot),
            T=(float(np.sum(A_["T"])), {k: float(np.sum(R[k]["T"])) for k in RUN_KEYS}, metered, c_tot),
            L=(float(np.sum(A_["L"])), {k: float(np.sum(R[k]["L"])) for k in RUN_KEYS}, metered, c_tot))
        for qid, (rv, rs, rc, cs) in tot.items():
            items.append(dict(id=qid, e=se, row=None, readability=readability(rv, rs, recon=rc, bracket=endpoint, cons=cs)))
        for j in range(NROW):
            c_row = _mx(abs(p["closure"][j]), abs(A_["net_resid_rows"][j]))
            per = dict(
                depth_mm=(A_["depth_mm"][j], {k: R[k]["d_reg_mm"][j] for k in RUN_KEYS}, abs(p["d_reg_mm"][j] - p["d_x_mm"][j]), to_mm(c_row, 1)),
                P=(A_["P"][j], {k: R[k]["W"][j] for k in RUN_KEYS}, metered, c_row),
                V_F=(A_["V"][j], {k: R[k]["F_reg"][j] for k in RUN_KEYS}, abs(p["F_reg"][j] - p["F_x"][j]), c_row),
                A_net=(A_["A"][j], {k: R[k]["a"][j] for k in RUN_KEYS}, metered, c_row),
                gross_out=(A_["out_books"][j], {k: R[k]["a_pos"][j] for k in RUN_KEYS}, metered, c_row),
                gross_in=(A_["in_books"][j], {k: R[k]["a_neg"][j] for k in RUN_KEYS}, metered, c_row),
                T=(A_["T"][j], {k: R[k]["T"][j] for k in RUN_KEYS}, metered, c_row),
                L=(A_["L"][j], {k: R[k]["L"][j] for k in RUN_KEYS}, metered, c_row))
            for qid, (rv, rs, rc, cs) in per.items():
                items.append(dict(id=qid, e=se, row=j, readability=readability(float(rv), {k: float(v) for k, v in rs.items()}, recon=rc,
                                                                               bracket=endpoint, cons=cs)))
    no_t = "n/a: a volume residual has no time equivalent (the endpoint residuals are reported)"
    for ev, kind, wkey in (("E1", "onset", "onset_width"), ("E2", "onset", "onset_width"), ("E1", "depletion", "depletion_width"),
                           ("E2", "depletion", "depletion_width")):
        qk = f"{ev}_{kind}"
        for j in range(NROW):
            rv = rep["bracket"][ev][kind][j]
            rs = {k: res[k]["bracket"]["reg"][ev][kind][j] for k in RUN_KEYS}
            rc = _d(P3["bracket"]["reg"][ev][kind][j], P3["bracket"]["cross"][ev][kind][j])
            bk = _mx(rep["bracket"][wkey][j], P3["bracket"]["reg"][wkey][j], rep["quanta"][qk][j], P3["quanta"][qk][j])
            items.append(dict(id=qk, e=None, row=j, readability=readability(rv, rs, recon=rc, bracket=bk, cons=no_t)))
        if kind == "onset":
            for pos, name in ((0, "first"), (1, "median")):
                on = lambda br: r.trench_onsets(br[ev]["onset"][:NROW])[pos]
                rv, rs = on(rep["bracket"]), {k: on(res[k]["bracket"]["reg"]) for k in RUN_KEYS}
                rc = _d(on(P3["bracket"]["reg"]), on(P3["bracket"]["cross"]))
                bk = _mx(median_row(rep["bracket"][wkey]), median_row(P3["bracket"]["reg"][wkey]), quantum(rep["t"], rv), P3["frame_dt"])
                items.append(dict(id=f"{qk}_{name}", e=None, row=None, readability=readability(rv, rs, recon=rc, bracket=bk, cons=no_t)))
    reported = [dict(id="outflow_vs_downstream", e=str(e), rep_Q=rep["at"][str(e)]["Q"], res_y18={k: float(res[k]["at"][str(e)]["y"][NROW - 1]) for k in RUN_KEYS},
                     note="reported, not compared: the represented Q leaves the model, the resolved y18 enters the toe fill") for e in ENDPOINTS]
    return items, reported


def contract(C, rep, res, items, fm_checks):
    """§3.4's inputs: every term of §2.2 - §2.5 on each side (a value, or 'absent: <reason>'), every control volume's
    residuals at the endpoints, and the compared quantities' readability."""
    p = res[PRIMARY]
    ser = lambda side, q: [side["at"][str(e)][q] for e in ENDPOINTS]
    terms = [
        dict(id="2.2 coefficient", rep=C["n_f"], res=r.N_F),
        dict(id="2.2 (a) depth per row", rep=ser(rep, "depth_mm"), res=ser(p, "d_reg_mm")),
        dict(id="2.2 (a) depth at the zero crossing", rep="absent: the network stores its depth; nothing is reconstructed", res=ser(p, "d_x_mm")),
        dict(id="2.2 (b) physical fill water per row", rep=ser(rep, "P"), res=ser(p, "W")),
        dict(id="2.2 (b) its parts", rep={q: ser(rep, q) for q in ("V", "top", "pond", "pending", "sealed")}, res=dict(W=ser(p, "W"), strip_pond=ser(p, "pond_row"))),
        dict(id="2.2 (c) stored free water", rep=ser(rep, "V"), res=ser(p, "F_reg")),
        dict(id="2.2 outlet reach (row 19)", rep="absent: the toe row is soil on the represented side (§2.1)", res=ser(p, "reach")),
        dict(id="2.3 net exchange", rep=ser(rep, "A"), res=ser(p, "a")),
        dict(id="2.3 gross out", rep=ser(rep, "out_books"), res=ser(p, "a_pos")),
        dict(id="2.3 gross in", rep=ser(rep, "in_books"), res=ser(p, "a_neg")),
        dict(id="2.3 exchange by layer", rep=dict(out=ser(rep, "out_place"), in_=ser(rep, "in_place")), res=dict(out=ser(p, "a_pos_bins"), in_=ser(p, "a_neg_bins"))),
        dict(id="2.3 the network's delivery I", rep=ser(rep, "I"), res="absent: no network on the resolved side (its analogue is the top intake s)"),
        dict(id="2.3 external outflow / downstream transfer", rep=ser(rep, "Q"), res=[float(x[NROW - 1]) for x in ser(p, "y")]),
        dict(id="2.3 total intake", rep=ser(rep, "T"), res=ser(p, "T")),
        dict(id="2.3 lateral intake", rep=ser(rep, "L"), res=ser(p, "L")),
        dict(id="2.3 top intake", rep="absent: not separable from L (the host's flux fields were not archived)", res=ser(p, "s")),
        dict(id="2.3 along-fill transfers", rep=ser(rep, "link"), res=ser(p, "y")),
        dict(id="2.3 host residual", rep=ser(rep, "host_resid"),
             res="absent: ParFlow books no per-step residual; the fill closure and the domain residual stand for it"),
        dict(id="2.4 events and brackets", rep=rep["bracket"], res=p["bracket"]["reg"]),
        dict(id="2.4 the reconstruction", rep="absent: the network stores its depth; nothing is reconstructed",
             res={k: {q: v for q, v in res[k]["recon"].items() if q != "dF_total"} for k in RUN_KEYS}),
        dict(id="2.5 face map", rep=[f["rep_owners"] or f["rep_closed"] for f in FACE_MAP], res=[f["res_owner"] for f in FACE_MAP]),
    ]
    cv = lambda side, name: [side["at"][str(e)]["cvs"][name]["resid"] for e in ENDPOINTS]
    budgets = [dict(cv="fill system", side="rep", resid=cv(rep, "fill_system"), note="the network books' residual; T is the fill system's balance"),
               dict(cv="fill system", side="res", resid=cv(p, "fill_system")),
               dict(cv="outlet reach", side="res", resid=cv(p, "outlet_reach")),
               dict(cv="soil", side="rep", resid=cv(rep, "soil")), dict(cv="soil", side="res", resid=cv(p, "soil")),
               dict(cv="domain", side="rep", resid=cv(rep, "domain")), dict(cv="domain", side="res", resid=cv(p, "domain"))]
    comp = [dict(id=f"{it['id']}@{it['e']}#{it['row']}", readability=it["readability"]) for it in items]
    return dict(terms=terms, budgets=budgets, compared=comp, face_map_checks=fm_checks)


# ---- the stages --------------------------------------------------------------------------------------------------------------
STAGE_JSON = dict(B="W4b2a_B", A="W4b2a_A", summary="W4b2a_gates", review="W4b2a_review")


def stage_B(out, log=print):
    """The tests (tests/test_w4b2a.py), the network and cases suites; archived (P1)."""
    import concurrent.futures as cf
    import xml.etree.ElementTree as ET
    r._refuse(out, STAGE_JSON["B"])
    os.makedirs(out, exist_ok=True)
    net_dir = os.path.normpath(os.path.join(HERE, "..", "..", "network"))
    t0 = time.perf_counter()

    def suite(key, cwd, args):
        xml = os.path.join(out, f"B_{key}_junit.xml")
        if os.path.exists(xml):
            raise SystemExit(f"{xml} exists (immutable)")
        p = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", f"--junitxml={xml}"] + args, cwd=cwd,
                           capture_output=True, text=True)
        cases = {}
        for tc in ET.parse(xml).getroot().iter("testcase"):
            st = ("failed" if tc.find("failure") is not None or tc.find("error") is not None else
                  ("skipped" if tc.find("skipped") is not None else "passed"))
            cases[f"{tc.get('classname')}::{tc.get('name')}"] = st
        counts = {s: sum(1 for v in cases.values() if v == s) for s in ("passed", "failed", "skipped")}
        return key, dict(returncode=p.returncode, counts=counts, failed=[k for k, v in cases.items() if v == "failed"],
                         tail=p.stdout.splitlines()[-3:], cases=(cases if key == "U" else None), wall_s=time.perf_counter() - t0)

    jobs = (("U", net_dir, ["tests/test_w4b2a.py"]), ("network", net_dir, ["tests"]), ("cases", HERE, ["."]))
    with cf.ThreadPoolExecutor(max_workers=3) as ex:
        res = dict(f.result() for f in [ex.submit(suite, *j) for j in jobs])
    for k, v in res.items():
        log(f"  B {k}: {v['counts']}; rc {v['returncode']}; {v['wall_s']:.0f} s")
    u = res["U"]
    rec = dict(prereg=PREREG, deviation=1, wall_s=time.perf_counter() - t0, results=res,
               u_pass=bool(u["returncode"] == 0 and u["counts"]["failed"] == 0 and u["counts"]["skipped"] == 0 and u["cases"]),
               all_pass=bool(all(v["returncode"] == 0 for v in res.values()) and u["counts"]["skipped"] == 0))
    fl._save_json(out, STAGE_JSON["B"], rec)
    log(f"  B: U pass {rec['u_pass']}; all pass {rec['all_pass']}; {rec['wall_s']:.0f} s")
    if not rec["all_pass"]:
        raise SystemExit("B failed: stop (prereg §1)")


def identities(C, E, RV, Rj, log=print):
    """§3.2: A-I1 (the registered values through the reused readers), A-I2 (the coefficient), A-I3 (the network balance),
    A-I4 (the directional books). Returns the record and what the baseline reuses (the frames, the budget)."""
    ids = dict()
    ids["A-I2"] = dict(pass_=bool(C["check"] is not None and C["check"]["pass_"]), check=C["check"])
    rp = r._js(r.rep_at())
    Er = E["represented"]
    mine = dict(at={e: {k: rp["at"][e][k] for k in Er["at"][e]} for e in Er["at"]}, events=rp["events"], events_gt0=rp["events_gt0"], onsets=rp["onsets"])
    d = dict(represented=deep_diff(mine, Er, exact=("events", "events_gt0", "onsets")))
    extra = sorted(set(rp["at"][str(T_A)]) - set(Er["at"][str(T_A)]))
    frames = {}
    keep = ("onsets", "events", "GR2", "GR3", "closure", "rules", "state", "G_at_rep_onset")
    for k in RUN_KEYS:
        g = Rj["runs"][k]
        run = r.ResRun(g["run_dir"], g["tag"])
        t0 = time.perf_counter()
        S, Rc = res_frames(run, log)
        if S["vel_missing"]:
            raise SystemExit(f"{k}: frames without a velocity field: the archive is not what E read")
        d[k] = deep_diff(r._js({q: v for q, v in r._res_quantities(S).items() if q in keep}), E["resolved"][k], exact=("events", "onsets", "GR2", "GR3"))
        frames[k] = (run, S, Rc)
        log(f"  A-I1 {k}: {S['t'].size} frames, max |d| {d[k]['max_abs']:.3e}, {len(d[k]['mismatch'])} mismatches ({time.perf_counter() - t0:.0f} s)")
    rb = r.review_budget(Rj, E)
    d["review_budget"] = deep_diff(r._js(rb), RV["budget"])
    for v in d.values():
        v["mismatch"] = v["mismatch"][:20]
    ids["A-I1"] = dict(pass_=bool(all(not v["mismatch"] and v["max_abs"] <= TOL for v in d.values())), diffs=d, review_fields_not_in_E=extra)
    X = r.rep_load()
    B = books_of(X["ret"], X["t"].size - 1)
    nb = network_balance(X["V"], X["s"], X["a"], B)
    ids["A-I3"] = dict(pass_=bool(np.abs(nb).max() <= TOL), max_abs_m3=float(np.abs(nb).max()), chunks=int(nb.shape[0]), segments=int(nb.shape[1]),
                       solver_resid_max=float(np.abs(B["resid"]).max()))
    bc = books_closure(B, X["A"])
    pc = X["place"].sum(axis=(1, 2)) - X["A"]
    ids["A-I4"] = dict(pass_=bool(np.abs(bc).max() <= TOL), max_abs_m3=float(np.abs(bc).max()), placement_max_abs_m3=float(np.abs(pc).max()),
                       negative_placements=int((X["place"] < 0).sum()), reversals_in_books=int(((B["wet_out"] + B["G"]) > 0).sum()))
    ids["pass_"] = all(v["pass_"] for v in ids.values())
    return ids, frames, rb


def stage_A(out, log=print):
    """A-I1 - A-I4, then the baseline under the contract -> W4b2a_A.json (prereg §3.2 - §3.3)."""
    r._refuse(out, STAGE_JSON["A"])
    B = r._need(out, STAGE_JSON["B"], "B has not run")
    if not B["all_pass"]:
        raise SystemExit("B did not pass: stop (prereg §1)")
    t0 = time.perf_counter()
    Rj, E, RV = (r._need(SRC, n, "W4b-2r's archive") for n in ("W4b2r_R", "W4b2r_E", "W4b2r_review"))
    C = r.rep_coefficient()
    log(f"  A: n_f {C['n_f']:.10f}; check {C['check']}")
    ids, frames, rb = identities(C, E, RV, Rj, log)
    log("  A: " + ", ".join(f"{k} {v['pass_']}" for k, v in ids.items() if k != "pass_"))
    if not ids["pass_"]:
        fl._save_json(out, STAGE_JSON["A"], r._js(dict(prereg=PREREG, deviation=1, stopped="an A identity failed", identities=ids,
                                                       wall_s=time.perf_counter() - t0)))
        raise SystemExit("an A identity failed: stop (prereg §1)")
    smap = sump_map()
    rep = rep_baseline(C, rb, log)
    rep["checks"]["sump_map_rows"] = bool(all(smap[j] == [(j, r.REP_COL)] for j in range(NROW)) and rep["checks"]["pending_keys"] == list(range(NROW)))
    res = {k: res_baseline(run, S, Rc, rb["resolved"][k]) for k, (run, S, Rc) in frames.items()}
    for k in RUN_KEYS:
        res[k]["recon"]["E1_is_registered"] = bool(res[k]["bracket"]["reg"]["E1"]["onset"] == E["resolved"][k]["events"]["onset"]
                                                    and res[k]["bracket"]["reg"]["E1"]["depletion"] == E["resolved"][k]["events"]["depletion"])
        res[k]["recon"]["fill_closure_matches_GR3"] = max(abs(res[k]["at"][str(e)]["cvs"]["fill_system"]["resid"] - E["resolved"][k]["closure"]["right"][str(e)]["fill_resid"])
                                                          for e in ENDPOINTS)
    items, reported = compared(rep, res, C)
    fm = face_checks(FACE_MAP)
    ct = contract(C, rep, res, items, fm)
    log(f"  A: {len(items)} compared quantities; face map checks {fm['pass_']}; findings {face_findings(FACE_MAP)}")
    rec = dict(prereg=PREREG, deviation=1, identities=ids, coefficient=C,
               represented=dict(at=rep["at"], bracket=rep["bracket"], thr=rep["thr"], quanta=rep["quanta"], checks=rep["checks"],
                                chunks=dict(t=rep["chunk_t"], T=rep["chunk_T"], L=rep["chunk_L"])),
               resolved={k: dict(at=v["at"], bracket=v["bracket"], recon=v["recon"], quanta=v["quanta"], frame_dt=v["frame_dt"]) for k, v in res.items()},
               compared=items, reported=reported, face_map=FACE_MAP, face_findings=face_findings(FACE_MAP), contract=ct)
    rec["wall_s"] = time.perf_counter() - t0
    fl._save_json(out, STAGE_JSON["A"], r._js(rec))
    log(f"  A: {rec['wall_s']:.0f} s")


def score_predictions(B, A):
    """§3.5: P1 - P11 against the archived readings."""
    rp, R3, R1 = A["represented"], A["resolved"][PRIMARY], A["resolved"]["R1"]
    ta = str(T_A)
    P = {}
    P["P1"] = dict(hit=bool(B["all_pass"]))
    P["P2"] = dict(hit=bool(A["identities"]["pass_"]))
    T_rep = float(sum(rp["at"][ta]["T"]))
    T_res = float(sum(R3["at"][ta]["T"]))
    P["P3"] = dict(hit=bool(abs(T_rep - T_res) <= P3_REL * T_res), T_rep=T_rep, T_res_R3=T_res, rel=(T_rep - T_res) / T_res,
                   T_res_R1=float(sum(R1["at"][ta]["T"])))
    w_res = median_row(R3["bracket"]["reg"]["onset_width"])
    w_rep = median_row(rp["bracket"]["onset_width"])
    P["P4"] = dict(hit=bool(w_res >= P4_MIN), median_width_R3=w_res)
    P["P5"] = dict(hit=bool(w_rep <= P5_MAX and w_rep < w_res), median_width_rep=w_rep, median_width_R3=w_res)
    P["P6"] = dict(hit=bool(R1["recon"]["max_abs_dF_total"] <= P6_MAX), max_abs_dF_total=R1["recon"]["max_abs_dF_total"], at_t=R1["recon"]["at_t"])
    Pr, Wr = rp["at"][ta]["P"], R3["at"][ta]["W"]
    n7 = sum(1 for a, b in zip(Pr, Wr) if a < b)
    P["P7"] = dict(hit=bool(n7 >= P7_MIN), rows=n7)
    dr, dres = rp["at"][ta]["depth_mm"], R3["at"][ta]["d_reg_mm"]
    n8 = sum(1 for a, b in zip(dr, dres) if abs(a - b) <= P8_REL * b)
    tot = lambda x: float(sum(x)) / len(x)
    P["P8"] = dict(hit=bool(n8 >= P8_MIN), rows=n8, total_rel_R3=tot(dr) / tot(dres) - 1.0, total_rel_R1=tot(dr) / tot(R1["at"][ta]["d_reg_mm"]) - 1.0)
    f = A["face_findings"]
    P["P9"] = dict(hit=bool(all(sorted(f[k]) == sorted(v) for k, v in P9_PREDICTED.items())), found=f, predicted=P9_PREDICTED)
    reading, lst = contract_reading(A["contract"])
    P["P10"] = dict(hit=bool(reading == "complete"), reading=reading, on=lst)
    P["P11"] = dict(hit=bool(A["wall_s"] <= P11_MAX_S), wall_s=A["wall_s"])
    return P


def stage_summary(out, log=print):
    r._refuse(out, STAGE_JSON["summary"])
    B, A = (r._need(out, STAGE_JSON[k], f"{k} has not run") for k in ("B", "A"))
    reading, lst = contract_reading(A["contract"])
    g = dict(prereg=PREREG, reading=reading, on=lst, predictions=score_predictions(B, A))
    fl._save_json(out, STAGE_JSON["summary"], r._js(g))
    log(json.dumps(dict(reading=reading, on=lst, predictions={k: v["hit"] for k, v in g["predictions"].items()}), indent=1))


# ---- Codex review 2026-10-15 (record §10): the read-only review stage ----------------------------------------------------------
REVIEW = "validation/sanity/W4b-2a_critical_review__2026-10-15.md"
ONSET_THR_MM = (1.0, 2.0, 5.0, 10.0, 20.0, 31.25)                  # review §4: the threshold sensitivity (each side's own depth)


def _paths(v, p=""):
    """(empty containers, None / non-finite leaves) of a JSON-ready tree, by path."""
    emp, nf = [], []
    if isinstance(v, dict):
        if not v:
            emp.append(p)
        for k, x in v.items():
            e, n = _paths(x, f"{p}/{k}")
            emp, nf = emp + e, nf + n
    elif isinstance(v, list):
        if not v:
            emp.append(p)
        for i, x in enumerate(v):
            e, n = _paths(x, f"{p}[{i}]")
            emp, nf = emp + e, nf + n
    elif v is None or (isinstance(v, float) and not math.isfinite(v)):
        nf.append((p, repr(v)))
    return emp, nf


def review_reader(A, G):
    """Review §5: the registered reading reproduced; the schema reading; the empty containers and None / non-finite leaves of the
    terms' values; the registered reader's defect on an empty contract."""
    ct = A["contract"]
    v1, v2 = contract_reading(ct), contract_reading_v2(ct)
    emp, nf = [], {}
    for t_ in ct["terms"]:
        for side in ("rep", "res"):
            e, n = _paths(t_[side])
            emp += [f"{t_['id']} ({side}){x}" for x in e]
            for path, val in n:
                key = f"{t_['id']} ({side}): {val}"
                nf[key] = nf.get(key, 0) + 1
    empty = dict(terms=[], budgets=[], compared=[])
    return dict(version=READER_VERSION, v1=list(v1), v1_equals_gates=bool(list(v1) == [G["reading"], G["on"]]), v2=list(v2),
                empty_containers=emp, none_or_nonfinite_leaves=nf, v1_on_an_empty_contract=list(contract_reading(empty)),
                v2_on_an_empty_contract=[contract_reading_v2(empty)[0], len(contract_reading_v2(empty)[1])])


def review_intake(A):
    """Review §1: T_rep - T_res decomposed at every endpoint against each run (t_decomposition)."""
    rp = A["represented"]
    return {k: {e: t_decomposition(rp["at"][e], A["resolved"][k]["at"][e]) for e in rp["at"]} for k in RUN_KEYS}


def review_semantics(A):
    """Review §2: every compared item's registered category (kept) beside its comparability and qualification, and the counts."""
    items, counts = [], {}
    for it in A["compared"]:
        s = semantics(it["id"], it["row"])
        cat = it["readability"]["category"]
        items.append(dict(id=it["id"], e=it["e"], row=it["row"], registered_category=cat, **s))
        lvl = "event" if it["id"] in EVENT_IDS + SUMMARY_IDS else ("total" if it["row"] is None else "row")
        key = f"{it['id']} | {lvl} | {cat.split(':')[0] if cat.startswith('undefined') else cat}"
        counts[key] = counts.get(key, 0) + 1
    by_comp = {}
    for x in items:
        k = x["comparability"].split(":")[0]
        by_comp[k] = by_comp.get(k, 0) + 1
    readable_rows = sum(1 for x in items if x["row"] is not None and x["e"] is not None and x["registered_category"] == "readable")
    return dict(items=items, counts=counts, by_comparability=by_comp, readable_per_row=readable_rows,
                per_row_items=sum(1 for x in items if x["row"] is not None and x["e"] is not None),
                qualified=sum(1 for x in items if not x["qualification"].startswith("unqualified")))


def review_closures(A):
    """Review §2: each budget's kind (CLOSURE_KINDS) with its residuals at the endpoints [m^3]."""
    ct = A["contract"]
    return [dict(cv=b["cv"], side=b["side"], **CLOSURE_KINDS[(b["cv"], b["side"])], resid=b["resid"]) for b in ct["budgets"]]


def review_faces(kdir=r.SRC_K):
    """Review §3: the deduplicated interfaces and the activity the K_fo archive shows -- the network's wetted section against
    layer 47 (V_seg at every chunk boundary), the lumped contact's wet area on the layer-47 sides (seg_wet_frac; wet_share_L47) and
    its dry part, the sealed strip's and the M26 top cells' states (checkpoints). No host face transfer is metered here."""
    z = fl._npz(os.path.join(kdir, "coupled.npz"))
    t = np.asarray(z["times"], float)
    dt = np.diff(t)
    iA, iB = r._ix(t, T_A), r._ix(t, T_B)
    C = r.rep_coefficient()
    d = rep_depth(np.asarray(z["V_seg"], float), C["n_f"])
    band_top = 4 * _DZ
    at = lambda D_, i0, i1: (lambda ij: dict(depth_m=float(D_[i0:i1][ij]), t=float(t[i0:i1][ij[0]]), row=int(ij[1])))(
        np.unravel_index(int(np.argmax(D_[i0:i1])), D_[i0:i1].shape))
    net = dict(layer47_base_m=band_top, max_to_t_b=at(d, 0, iB + 1), max_after_t_b=(at(d, iB + 1, t.size) if iB + 1 < t.size else None),
               boundaries_at_or_above_layer47=int((d >= band_top).sum()), rule="Segment.wetted_area: w min(d, D) (links and the outfall)")
    wf = np.asarray(z["seg_wet_frac"], float)[1:]                                   # chunk k's wet fraction (entry 0 the initial)
    sw = np.asarray(z["seg_wet"], float)[1:] * dt[:, None]
    sd = np.asarray(z["seg_dry"], float)[1:] * dt[:, None]
    share = np.vectorize(wet_share_L47)(wf)
    on = share[:iB] > 0
    hw = (wf * (2 * r.SEG_D + r.SEG_W) - r.SEG_W) / 2
    contact = dict(dry_part_max_abs_m3=float(np.abs(sd).max()), chunks_to_t_b=int(iB), chunks_with_L47_share=int(on.any(axis=1).sum()),
                   rows_with_L47_share=sorted(int(j) for j in set(np.argwhere(on)[:, 1])),
                   first_last_chunk_start=([float(t[np.flatnonzero(on.any(axis=1))[0]]), float(t[np.flatnonzero(on.any(axis=1))[-1]])] if on.any() else None),
                   share_values=sorted(set(round(float(x), 12) for x in share[:iB][on])),
                   max_side_height_below_full_m=float(hw[:iB][(wf[:iB] > 0) & (wf[:iB] < 1.0)].max()),
                   wet_total_m3={e: float(sw[:i].sum()) for e, i in (("t_a", iA), ("t_b", iB))},
                   L47_by_area_m3={e: float((sw[:i] * share[:i]).sum()) for e, i in (("t_a", iA), ("t_b", iB))},
                   rule="Coupler.contacts: wet = 1 when the band has no dry thickness (W4b-1c deviation 6); the wet exchange scales "
                        "with wet (one flux density over the wet area)")
    cfg = w2.v4_cfg("loam", "rc_fo")
    m = cfg.sealed_mask()
    vg = ph.vg_of(cfg)
    from pids_network.exchange.vg import VanGenuchten
    vgm = VanGenuchten(theta_r=vg.theta_r, theta_s=vg.theta_s, alpha=vg.alpha, n=vg.n, Ks=vg.Ks, L=vg.L, h_s=vg.h_s)
    states, kr_max, dp_max = {}, 0.0, 0.0
    for i in range(iB + 1):
        st = r.rep_state(kdir, i, z)
        p, s = st["press"], st["satur"]
        ps = p[43:47, :NROW, r.REP_COL]
        kr_max = max(kr_max, float(np.max(vgm.K(np.minimum(ps, 0.0)) / vg.Ks)))
        dp_max = max(dp_max, float(np.abs(np.diff(ps, axis=1)).max()))
        if any(abs(t[i] - e) <= r.EPS_T for e in (0.0,) + tuple(ENDPOINTS)):
            rng = lambda x: [float(np.min(x)), float(np.max(x))]
            states[f"{t[i]:.6f}"] = dict(sealed_p=rng(p[m]), sealed_S=rng(s[m]), top_p=rng(p[r.REP_TOP, :NROW, r.REP_COL]),
                                         top_S=rng(s[r.REP_TOP, :NROW, r.REP_COL]),
                                         side_soil_L47_p=rng(np.concatenate([p[r.REP_TOP, :NROW, r.REP_COL - 1], p[r.REP_TOP, :NROW, r.REP_COL + 1]])),
                                         toe_soil_L47_p=float(p[r.REP_TOP, NROW, r.REP_COL]), toe_soil_L47_S=float(s[r.REP_TOP, NROW, r.REP_COL]))
    A_face = cfg.dx * _DZ
    est = vg.Ks * kr_max * (dp_max / cfg.dy + 1.0) * A_face * T_B
    sealed = dict(liner_mult=float(cfg.liner_mult), cells=int(m.sum()), kr_max_to_t_b=kr_max, dp_max_adjacent_rows_m=dp_max,
                  estimate_per_face_layer_m3=est, estimate_all_72_faces_m3=est * 4 * (NROW - 1),
                  rule="an order-of-magnitude estimate: Ks kr_max (|dp|_max / dy + 1) dx dz t_b from the chunk-boundary states; not a metered transfer")
    return dict(interfaces=face_interfaces(FACE_MAP), network=net, contact=contact, sealed=sealed, states=states)


def review_onset(A, Rj, log=print):
    """Review §4: the onset order with each side's sampling interval (rep E2 against res E1, and every threshold pair of
    ONSET_THR_MM on each side's own depth), and the depletion order with right-censoring, against each run."""
    rp = A["represented"]
    X = r.rep_load()
    C = r.rep_coefficient()
    t_rep, V = X["t"], X["V"]
    ev_rep = {mm: r.events(t_rep, V, thr_volume(mm, C["n_f"]), T_A, T_B) for mm in ONSET_THR_MM}
    q_rep = {mm: [quantum(t_rep, x) for x in ev_rep[mm]["onset"]] for mm in ONSET_THR_MM}
    out = dict(thresholds_mm=list(ONSET_THR_MM), rep_onsets={str(mm): ev_rep[mm]["onset"] for mm in ONSET_THR_MM},
               rep_quanta={str(mm): q_rep[mm] for mm in ONSET_THR_MM}, runs={})
    reg_ok = bool(ev_rep[THR_MM[0]]["onset"] == rp["bracket"]["E1"]["onset"] and ev_rep[THR_MM[1]]["onset"] == rp["bracket"]["E2"]["onset"])
    for k in RUN_KEYS:
        g = Rj["runs"][k]
        run = r.ResRun(g["run_dir"], g["tag"])
        S, Rc = res_frames(run, log=lambda *_: None)
        t = S["t"]
        F = row_F(Rc["d_reg"], r.N_F, run.dx, run.dy)[:, :NROW]
        ev = {mm: r.events(t, F, thr_volume(mm, r.N_F), T_A, T_B) for mm in ONSET_THR_MM}
        q = {mm: [quantum(t, x) if x is not None else None for x in ev[mm]["onset"]] for mm in ONSET_THR_MM}
        res = A["resolved"][k]
        reg = bool(ev[THR_MM[0]]["onset"] == res["bracket"]["reg"]["E1"]["onset"] and ev[THR_MM[1]]["onset"] == res["bracket"]["reg"]["E2"]["onset"])
        reg_ok = reg_ok and reg
        g12 = order_gap(rp["bracket"]["E2"]["onset"], None, res["bracket"]["reg"]["E1"]["onset"], res["quanta"]["E1_onset"])
        mat = {f"{a_}|{b_}": (lambda o: dict(min_gap=o["min_gap"], ordered=len(o["ordered"]), not_ordered=o["not_ordered"]))(
                   order_gap(ev_rep[a_]["onset"], None, ev[b_]["onset"], q[b_])) for a_ in ONSET_THR_MM for b_ in ONSET_THR_MM}
        dep = {}
        for E in ("E1", "E2"):
            br_r, br_s = rp["bracket"][E], res["bracket"]["reg"][E]
            dep[E] = depletion_order(br_r["depletion"], br_r["label"], rp["quanta"][f"{E}_depletion"], br_s["depletion"], br_s["label"],
                                     res["quanta"][f"{E}_depletion"])
        out["runs"][k] = dict(frame_dt=res["frame_dt"], rep_E2_vs_res_E1=g12, threshold_pairs=mat, depletion=dep,
                              depletion_counts={E: {c: dep[E].count(c) for c in sorted(set(dep[E]))} for E in dep})
        log(f"  review onset {k}: rep E2 vs res E1 min gap {g12['min_gap']:.6f} d, ordered {len(g12['ordered'])} / {NROW}; "
            f"worst pair {min(v['min_gap'] for v in mat.values()):.6f} d")
    out["registered_events_reproduce"] = reg_ok
    out["rep_quanta_registered"] = dict(E1_onset=rp["quanta"]["E1_onset"], E2_onset=rp["quanta"]["E2_onset"])
    return out


def stage_review(out, log=print):
    """Codex's review of 2026-10-15 (record §10): the reviewed values recomputed from the archives -> W4b2a_review.json. Read only:
    no native run, no archive rewritten; no registered gate, reading or prediction changes (the summary is re-scored)."""
    r._refuse(out, STAGE_JSON["review"])
    B, A, G = (r._need(out, STAGE_JSON[k], f"{k} has not run") for k in ("B", "A", "summary"))
    Rj = r._need(SRC, "W4b2r_R", "W4b-2r's archive")
    t0 = time.perf_counter()
    rec = dict(review=REVIEW, prereg=PREREG, reader=review_reader(A, G))
    log(f"  review: v1 {rec['reader']['v1']} (= gates {rec['reader']['v1_equals_gates']}); v2 {rec['reader']['v2']}; "
        f"{len(rec['reader']['empty_containers'])} empty containers; v1 on an empty contract {rec['reader']['v1_on_an_empty_contract']}")
    rec["intake"] = review_intake(A)
    d = rec["intake"][PRIMARY][str(T_A)]
    log(f"  review: T at t_a: sums {d['diff_of_sums'] * 1e3:.3f} L, gross out {d['gross_out_diff'] * 1e3:.3f}, closure {d['res_closure'] * 1e3:.3f}, "
        f"T diff {d['T_diff'] * 1e3:.3f} (identity {d['identity']:.1e} m3)")
    rec["semantics"] = review_semantics(A)
    rec["closures"] = review_closures(A)
    rec["faces"] = review_faces()
    f = rec["faces"]
    log(f"  review: network max depth to t_b {f['network']['max_to_t_b']}; contact L47 share in {f['contact']['chunks_with_L47_share']} / "
        f"{f['contact']['chunks_to_t_b']} chunks, {f['contact']['L47_by_area_m3']['t_a'] * 1e3:.3f} L at t_a; sealed kr max {f['sealed']['kr_max_to_t_b']:.2e}")
    rec["onset"] = review_onset(A, Rj, log)
    P = r._js(score_predictions(B, A))
    rec["unchanged"] = dict(predictions_reproduce=bool(P == G["predictions"]), reading=G["reading"], on=G["on"])
    rec["wall_s"] = time.perf_counter() - t0
    fl._save_json(out, STAGE_JSON["review"], r._js(rec))
    log(f"  review: predictions reproduce {rec['unchanged']['predictions_reproduce']}; {rec['wall_s']:.1f} s")


STAGES = {"B": stage_B, "A": stage_A, "summary": stage_summary, "review": stage_review}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True, choices=list(STAGES))
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    STAGES[a.stage](a.out)


if __name__ == "__main__":
    main()
