"""W4b-3d -- M47's capture iteration at A3's full drywell, archive first (prereg docs/plans/2026-12-10-W4b-3d-capture-iteration-prereg.md,
amended §11 and §12).

Stage A reads W4b-3b attempt 3's archive (`~/parflow-runs/w4b3b_a3/`) for the frozen populations (F, C1, C2): per evaluation M47's
per-segment books, the gap label and its ratios (§11-1, §12-2), the cap decision table over cell-piece pairs (§11-2, §12-1), the A3
supplement (§11-8, §12-6); P1 and P2. The dry check (§11-6, §12-5) compares W4b-3c attempt 2's B0_A3_102 replay through its first-quarter
view against the source, before B. Stage B replays each A3 lineage's first flagged quarter from its projected start three times -- B0
(identity, the quarter gate), BR (M52 at w = 0.5), BM (max_iter 32) -- with the statuses, the validity and the lineage readings (§11-4,
§12-3, §12-4); R scores P1-P4. Part 1: stage A's readers."""
import contextlib
import glob
import json
import os
import re
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import w4b3 as b3                                                  # noqa: E402  (the constructions, the case specs, classify_failure)
import w4b3b as bb                                                 # noqa: E402  (the name map, the launch evidence contract)
import w4b3c as c3                                                 # noqa: E402  (the stream, the lineages, G-A, gate I's parts, the seals)
import w4b3diag as dg                                              # noqa: E402  (the checkpoint loader, the strict digests, save/load)

w = b3.w
ph = b3.ph

PREREG = "docs/plans/2026-12-10-W4b-3d-capture-iteration-prereg.md"
SRC = c3.SRC                                                       # W4b-3b attempt 3, read only
DRY_SRC = os.path.expanduser("~/parflow-runs/w4b3c_a2")            # §12-5: W4b-3c attempt 2, read only
DRY_RUN = "B0_A3_102"
OUT = os.path.expanduser("~/parflow-runs/w4b3d")
ARM_CASE = dict(A2="rc_loam_dry", A3="rc_clay_dry")
CAP_TOL = 1e-7                                                     # M47's capture tolerance [m^3]
GUARD = 1e-12                                                      # §12-2: the fixed component's |A_{i+1} - A_i| guard [m^3]
BAND = 1e-12                                                       # §12-1: the cap band (relative)
ACC_ABS, ACC_REL = 1e-12, 1e-9                                     # §12-1: the acceptance band [m^3], relative
F_IDS = (102, 103, 104, 105, 108, 109, 110, 111, 114, 115, 116, 117, 118, 119)   # §11-7: frozen by attempt id
C1_IDS = (99, 100, 101, 107, 113)
C1_WINDOW = (0.29, 0.3148)                                         # §2: the inclusive start window [d]
C2_N = (20, 68)                                                    # §11-7: A2's refined roots, their attempts
QUARTERS = {102: (104, "c0097.npz", "c0098.npz"), 108: (110, "c0101.npz", "c0102.npz"), 114: (116, "c0105.npz", "c0106.npz")}   # §11-6
OFFSET = 16
DRYWELL = 20
EIGHT = 8                                                          # G3's max_iter
MAX_ITER_BM = 32
OMEGA_BR = 0.5
M47_LISTS = ("delivered_m3", "target_m3", "capture_m3", "carry_in_m3", "plan_m3")
PIECE_LISTS = ("W_start_m", "request_m_d", "drain_m_d", "capture_m3")
U, MX, CC, NR = "uniform observed decrease", "mixed or nondecreasing", "capture-converged", "not read"
_fin = c3._fin


# ---- §3 A-1, §11-1, §12-2: the gaps and the gap label --------------------------------------------------------------------------------------
def gaps(rec):
    """One evaluation's per-segment books: A, T, R, c, P and the signed gap A - T; E = max |A - T| and its segment (a tie: the lowest
    index). None when a list is missing, of unequal length, or A or T is not finite."""
    m = rec.get("m47") or {}
    if any(not isinstance(m.get(f), list) for f in M47_LISTS):
        return None
    A, T, R, c, P = (m[f] for f in M47_LISTS)
    n = len(A)
    if n == 0 or any(len(x) != n for x in (T, R, c, P)) or not _fin(*A, *T):
        return None
    g_ = [float(a) - float(t) for a, t in zip(A, T)]
    seg = int(min(range(n), key=lambda i: (-abs(g_[i]), i)))
    return dict(A=[float(x) for x in A], T=[float(x) for x in T], R=R, c=c, P=P, signed=g_, E=abs(g_[seg]), seg=seg)


def gap_reading(a_):
    """§11-1 with §12-2: E per evaluation and its maximiser; the label -- 'capture-converged' (a finite terminal E <= 1e-7 m^3, whatever the
    number of evaluations), else with four or more evaluations and E_{last-3}, E_{last-2}, E_{last-1} finite and positive and the three
    ratios finite 'uniform observed decrease' (all three below 1) or 'mixed or nondecreasing', else 'not read'; reported apart: the ratios,
    their absolute values and maximum, E_last / E_{last-3}, the fixed terminal-selected component's signed ratios (T_{i+1} - T_i) /
    (A_{i+1} - A_i) over the same transitions, guarded ('unavailable' when |A_{i+1} - A_i| <= 1e-12 m^3 or not finite), the clipped
    targets per evaluation and the changes of the maximiser."""
    ev = a_["evals"]
    G = [gaps(e_) for e_ in ev]
    E = [g["E"] if g else float("nan") for g in G]
    arg = [g["seg"] if g else None for g in G]
    label, ratios = NR, None
    if len(E) >= 4 and _fin(*E[-4:-1]) and all(x > 0 for x in E[-4:-1]):   # review finding 4: reported whatever the label
        rr = [E[-3] / E[-4], E[-2] / E[-3], E[-1] / E[-2]]
        if _fin(*rr):
            ratios = rr
    if E and _fin(E[-1]) and E[-1] <= CAP_TOL:
        label = CC
    elif ratios is not None:
        label = U if all(x < 1.0 for x in ratios) else MX
    cum = (E[-1] / E[-4]) if (len(E) >= 4 and _fin(E[-1], E[-4]) and E[-4] > 0) else None
    fixed = G[-1]["seg"] if (G and G[-1]) else None
    fr = []
    if fixed is not None and len(ev) >= 4:
        for i in range(len(ev) - 4, len(ev) - 1):
            g0, g1 = G[i], G[i + 1]
            if g0 is None or g1 is None:
                fr.append("unavailable")
                continue
            dA, dT = g1["A"][fixed] - g0["A"][fixed], g1["T"][fixed] - g0["T"][fixed]
            fr.append(dT / dA if (_fin(dA, dT) and abs(dA) > GUARD) else "unavailable")
    return dict(n=len(ev), E=E, E_argmax=arg, label=label, E_ratios=ratios, abs_ratios=(None if ratios is None else [abs(x) for x in ratios]),
                max_abs_ratio=(None if ratios is None else max(abs(x) for x in ratios)), cumulative=cum, fixed_seg=fixed, fixed_ratios=fr,
                fixed_signed=[(g["signed"][fixed] if (g and fixed is not None) else None) for g in G],
                clipped=[(sum(1 for t in g["T"] if t == 0.0) if g else None) for g in G],
                gap_changes=sum(1 for a, b in zip(arg[:-1], arg[1:]) if a is not None and b is not None and a != b))


# ---- §11-2, §12-1: the cap decision table -------------------------------------------------------------------------------------------------
def _pair(cell, j, p, cap_l, pc, scale, area):
    out = dict(cell=list(cell), piece=p, label="invalid", acceptance=None)
    try:
        cap, d_, W = float(cap_l[j]), float(pc["d"]), float(pc["W_start_m"][j])
        req, dr, capt, sc = float(pc["request_m_d"][j]), float(pc["drain_m_d"][j]), float(pc["capture_m3"][j]), float(scale)
    except (TypeError, KeyError, IndexError, ValueError):
        return dict(out, why="a field missing")
    out.update(cap=cap, d=d_, W=W, request=req, drain=dr, capture=capt, scale=sc)
    if not _fin(cap, d_, W, req, dr, capt, sc) or d_ <= 0:
        return out
    if W <= 0:
        out["label"] = "no demand"
    elif cap <= 0:
        out["label"] = "cap-blocked"
    elif W / d_ > cap * (1.0 + BAND):
        out["label"] = "cap-active"
    elif W / d_ < cap * (1.0 - BAND):
        out["label"] = "pond-active"
    else:
        out["label"] = "tie"
    if W > 0:
        comp = dr * d_ * float(area)
        out["comparator"] = comp
        out["acceptance"] = ("no scaled demand" if comp == 0 else ("full acceptance" if abs(capt - comp) <= ACC_ABS + ACC_REL * comp
                                                                   else ("shortfall" if capt < comp else "excess")))
    return out


def cap_table(rec, cells, area):
    """§12-1: over the cell-piece pairs of the given sump cells (the gap segment's) on this evaluation's M49 block, each pair's label in
    the table's order (invalid, no demand, cap-blocked, cap-active, pond-active, tie) and its acceptance against drain x d x area
    (reported, not used); the label -- 'unavailable' (an invalid pair, no sump cells, no M49 block), 'no demand', 'cap-active' (every pair
    with W > 0 cap-active or cap-blocked), 'pond-active', 'mixed' (ties included)."""
    m49 = rec.get("m49")
    if not isinstance(m49, dict):
        return dict(label="unavailable", pairs=[], why="no M49 block")
    if not cells:
        return dict(label="unavailable", pairs=[], why="no sump cells")
    idx = {tuple(int(x) for x in c_): j for j, c_ in enumerate(m49.get("cells") or [])}
    pieces = m49.get("pieces") or [None]
    pairs = [_pair(c_, idx.get(tuple(int(x) for x in c_)), p, m49.get("cap_m_d"), pc, m49.get("scale"), area)
             for c_ in cells for p, pc in enumerate(pieces)]
    if any(x["label"] == "invalid" for x in pairs):
        return dict(label="unavailable", pairs=pairs, why="an invalid pair")
    dem = [x for x in pairs if x["W"] > 0]
    if not dem:
        lab = "no demand"
    elif all(x["label"] in ("cap-active", "cap-blocked") for x in dem):
        lab = "cap-active"
    elif all(x["label"] == "pond-active" for x in dem):
        lab = "pond-active"
    else:
        lab = "mixed"
    return dict(label=lab, pairs=pairs, why=None)


# ---- §11-8, §12-6: the A3 supplement; the family and component marks ----------------------------------------------------------------------
def _changed(prev, cur, f):
    if prev is None:
        return []
    a_, b_ = prev.get(f), cur.get(f)
    if not isinstance(a_, list) or not isinstance(b_, list) or len(a_) != len(b_):
        return "unavailable"
    return [i for i, (x, y) in enumerate(zip(a_, b_)) if x != y]


def _switch(prev, cur, f, test):
    if prev is None:
        return []
    a_, b_ = prev.get(f), cur.get(f)
    if not isinstance(a_, list) or not isinstance(b_, list) or len(a_) != len(b_) or not _fin(*a_, *b_):
        return "unavailable"
    return [i for i, (x, y) in enumerate(zip(a_, b_)) if test(float(x), float(y))]


def supplement(a_, names, vmax, cells_gap, gap_seg):
    """§12-6: per evaluation -- V_end, the fill V_end / V_max, the ponds W_start_m at the gap segment's cells per piece, the fullness flags,
    the contact and contact_dry switches, the wet switch (wet_frac between 0 and > 0) and the U switch (u_sum's sign) apart, the drywell's
    head mask and its complement, the branch, the head trajectory (resid_raw_m at the terminal head limiter's names index) and the capture
    trajectory (A - T at the terminal gap segment); a missing source is 'unavailable'."""
    ev = a_["evals"]
    hl = ev[-1].get("limiting") if ev else None
    hi = names.index(hl) if (names and hl in names) else None
    out, prev = [], None
    for e_ in ev:
        wl = e_.get("wl") if isinstance(e_.get("wl"), dict) else None
        V = ((wl or {}).get("books") or {}).get("V_end")
        s = dict(it=e_.get("it"))
        s["V_end"] = V if isinstance(V, list) else "unavailable"
        s["fill"] = ([float(x) / float(y) for x, y in zip(V, vmax)] if (isinstance(V, list) and len(V) == len(vmax) and _fin(*V)) else "unavailable")
        m49 = e_.get("m49") if isinstance(e_.get("m49"), dict) else None
        try:
            idx = {tuple(int(x) for x in c_): j for j, c_ in enumerate(m49["cells"])}
            s["ponds"] = [[float(pc["W_start_m"][idx[tuple(c_)]]) for pc in m49["pieces"]] for c_ in cells_gap]
        except (TypeError, KeyError, IndexError):
            s["ponds"] = "unavailable"
        s["full_seg"] = e_.get("full_seg", "unavailable")
        s["network_full"] = e_.get("network_full", "unavailable")
        s["contact_switch"] = _changed(prev, e_, "contact")
        s["contact_dry_switch"] = _changed(prev, e_, "contact_dry")
        s["wet_switch"] = _switch(prev, e_, "wet_frac", lambda x, y: (x == 0.0) != (y == 0.0))
        s["u_switch"] = _switch(prev, e_, "u_sum", lambda x, y: np.sign(x) != np.sign(y))
        sl = (wl or {}).get("slices")
        dw = sl[DRYWELL] if (isinstance(sl, list) and len(sl) > DRYWELL and isinstance(sl[DRYWELL], dict)) else None
        hm = (dw or {}).get("head")
        if isinstance(hm, list):
            s["dw_head"] = [i for i, h in enumerate(hm) if h]
            s["dw_complement"] = [i for i, h in enumerate(hm) if not h]
        else:
            s["dw_head"] = s["dw_complement"] = "unavailable"
        s["branch"] = (wl or {}).get("branch", "unavailable")
        rr = e_.get("resid_raw_m")
        s["head_traj"] = float(rr[hi]) if (hi is not None and isinstance(rr, list) and hi < len(rr)) else "unavailable"
        g = gaps(e_)
        s["cap_traj"] = g["signed"][gap_seg] if (g is not None and gap_seg is not None and gap_seg < len(g["signed"])) else "unavailable"
        out.append(s)
        prev = e_
    return dict(evals=out, head_index=hi, gap_seg=gap_seg, vmax=[float(x) for x in vmax])


def family_marks(a_):
    """§11-8: per evaluation the dominant family of R = max(r, E / 1e-7) ('head' on a tie), the head limiter and the capture segment, and
    the evaluations where each changes."""
    fam, hl, cs = [], [], []
    for e_ in a_["evals"]:
        r_, c_ = e_.get("resid_max"), (e_.get("m47") or {}).get("cap_resid_m3")
        fam.append(None if not _fin(r_, c_) else ("head" if float(r_) >= float(c_) / CAP_TOL else "capture"))
        hl.append(e_.get("limiting"))
        g = gaps(e_)
        cs.append(g["seg"] if g else None)

    def ch(xs):
        return [i for i in range(1, len(xs)) if xs[i] != xs[i - 1]]
    return dict(family=fam, family_changes=ch(fam), head_limiter=hl, head_limiter_changes=ch(hl), capture_segment=cs,
                capture_segment_changes=ch(cs))


# ---- §11-7: G-A's added checks, the construction, the populations ---------------------------------------------------------------------------
def _m49_cover(m49, cells):
    if not isinstance(m49, dict):
        return ["no M49 block"]
    why = []
    cs = [tuple(int(x) for x in c_) for c_ in (m49.get("cells") or [])]
    if not cells <= set(cs):
        why.append(f"M49 cells miss {sorted(cells - set(cs))[:4]}")
    n = len(cs)
    if not isinstance(m49.get("cap_m_d"), list) or len(m49["cap_m_d"]) != n:
        why.append("M49 cap_m_d")
    pcs = m49.get("pieces")
    if not isinstance(pcs, list) or m49.get("m") != 2 or len(pcs) != 2:
        why.append(f"M49 pieces {None if not isinstance(pcs, list) else len(pcs)} (m {m49.get('m')})")
    for p, pc in enumerate(pcs or []):
        if not isinstance(pc, dict) or "d" not in pc or any(not isinstance(pc.get(f), list) or len(pc[f]) != n for f in PIECE_LISTS):
            why.append(f"M49 piece {p}")
    return why


SIZED = ("full_seg", "wet_frac", "u_sum", "contact", "contact_dry")
WL_SIZED = (("books", "V_end"), ("branch",), ("slices",))


def _sized(e_, n_seg):
    """Review finding 2: a supplied construction-sized field the readers consume has the construction's length (an absent one is
    'unavailable' to the supplement, not malformed)."""
    bad = [f for f in SIZED if f in e_ and (not isinstance(e_[f], list) or len(e_[f]) != n_seg)]
    if "network_full" in e_ and not isinstance(e_["network_full"], bool):
        bad.append("network_full")
    wl = e_.get("wl")
    if "wl" in e_ and not isinstance(wl, dict):
        return bad + ["wl"]
    for path in WL_SIZED:
        x, ok = wl or {}, True
        for p_ in path:
            if isinstance(x, dict) and p_ in x:
                x = x[p_]
            else:
                ok = False
                break
        if ok and (not isinstance(x, list) or len(x) != n_seg):
            bad.append("wl." + ".".join(path))
    return bad


def ga_extra(a_, sump, n_seg=21):
    """§11-7: every evaluation's M47 lists at the construction's segment count and its capture residual; the M49 block on the terminal
    evaluation (and wherever present) covering every sump cell of the construction, with two pieces of the cells' length. Review finding 2:
    the recorded residual equals the vectors' max |A - T| and its scaled value and convergence flag agree with it; the supplied
    construction-sized fields have the construction's length."""
    cells = {tuple(int(x) for x in c_) for c_ in sump}
    why = []
    for j, e_ in enumerate(a_["evals"]):
        m = e_.get("m47") or {}
        bad = [f for f in M47_LISTS if not isinstance(m.get(f), list) or len(m[f]) != n_seg] + ([] if "cap_resid_m3" in m else ["cap_resid_m3"])
        if bad:
            why.append(f"{a_['id']} it {e_.get('it')}: m47 {bad}")
        else:
            g, cap, tol = gaps(e_), m.get("cap_resid_m3"), m.get("tol_cap_m3", CAP_TOL)
            if g is None or not _fin(cap, tol) or abs(g["E"] - float(cap)) > 1e-12 * max(abs(g["E"]), abs(float(cap))) + 1e-20:
                why.append(f"{a_['id']} it {e_.get('it')}: the capture residual {cap!r} against the vectors' {None if g is None else g['E']!r}")
            else:
                if "converged_capture" in m and bool(m["converged_capture"]) != bool(float(cap) / float(tol) <= 1.0):
                    why.append(f"{a_['id']} it {e_.get('it')}: converged_capture {m['converged_capture']!r} against the residual")
                sc = m.get("cap_resid_scaled")
                if sc is not None and (not _fin(sc) or abs(float(sc) - float(cap) / float(tol)) > 1e-12 * max(1.0, abs(float(sc)))):
                    why.append(f"{a_['id']} it {e_.get('it')}: cap_resid_scaled {sc!r} against the residual")
        sz = _sized(e_, n_seg)
        if sz:
            why.append(f"{a_['id']} it {e_.get('it')}: malformed {sz}")
        if e_.get("m49") is not None or j == len(a_["evals"]) - 1:
            why += [f"{a_['id']} it {e_.get('it')}: {x}" for x in _m49_cover(e_.get("m49"), cells)]
    return dict(pass_=not why, why=why[:20])


def sids_check(stream_sids, sids):
    """§11-7: the stream header's segment order is the construction's."""
    ok = isinstance(stream_sids, list) and [int(x) for x in stream_sids] == [int(x) for x in sids]
    return dict(pass_=bool(ok), stream=stream_sids, construction=list(sids))


def construction(case):
    """The bound construction: the segment ids in order, each segment's sump cells, V_max per segment [m^3], the cell area [m^2]."""
    sp, net, ss, info = b3._constructed(case)
    sids = [int(s_.sid) for s_ in net.segments]
    sump = {int(s_.sid): [tuple(int(x) for x in c_) for c_ in (ss.get(s_.sid) or [])] for s_ in net.segments}
    return sids, sump, [float(x) for x in net.V_max()], float(sp["cfg"].area)


def populations(src=SRC):
    """§11-7: F (the attempts on A3's flagged paths), the seven flagged quarters, C1 (A3's committed unrefined depth-0 attempts starting in
    the inclusive window), C2 (A2's refined roots and their attempts) -- by the recipe, for the check against the frozen ids."""
    A3 = c3.attempts_of(c3.events_of(os.path.join(src, "A3", "iterates.jsonl")))
    L3 = c3.lineages(A3)
    paths, quarters = [], []
    for r_ in sorted(L3):
        fp = sorted(c3.flagged_paths(L3[r_], A3), key=lambda p_: A3[p_[-1]]["t"])
        paths += fp
        quarters += [p_[-1] for p_ in fp]
    lo, hi = C1_WINDOW
    C1 = sorted(a_["id"] for a_ in A3.values() if a_["depth"] == 0 and a_["terminal"] == "commit" and a_["id"] not in L3
                and lo <= float(a_["t"]) <= hi)
    A2 = c3.attempts_of(c3.events_of(os.path.join(src, "A2", "iterates.jsonl")))
    L2 = c3.lineages(A2)
    C2 = sorted({i for L in L2.values() for i in [L["root"]] + [c_ for ch in L["children"].values() for c_ in ch]})
    return dict(F=sorted({i for p_ in paths for i in p_}), paths=paths, quarters=quarters, C1=C1, C2_roots=sorted(L2), C2=C2)


# ==== Part 2 -- stage B's helpers: the arms, the statuses, the readings, the scoring, the identities, the bundles, the quarter gate ==========
def arm_kw(case, arm):
    """§4, §11-6: B0 is G3-flag; BR adds M52 (capture_relax 0.5); BM raises max_iter from 8 to 32; nothing else changes."""
    kw = c3.g3flag_kw(case)
    if arm == "B0":
        return kw
    fb = dict(kw["feedback"])
    if arm == "BR":
        fb["capture_relax"] = OMEGA_BR
    elif arm == "BM":
        if fb.get("max_iter") != EIGHT:
            raise ValueError(f"G3-flag's max_iter is {fb.get('max_iter')!r}, not {EIGHT}")
        fb["max_iter"] = MAX_ITER_BM
    else:
        raise ValueError(f"not a W4b-3d arm: {arm!r}")
    return dict(kw, feedback=fb)


_ABSENT = object()


def kw_diff(a, b):
    """The settings that differ between two calls (the feedback's keys as 'feedback.<key>')."""
    def eq(x, y):
        return (x is _ABSENT and y is _ABSENT) or (x is not _ABSENT and y is not _ABSENT and dg._canon(x) == dg._canon(y))
    out = {k_ for k_ in set(a) | set(b) if k_ != "feedback" and not eq(a.get(k_, _ABSENT), b.get(k_, _ABSENT))}
    fa, fb = dict(a.get("feedback") or {}), dict(b.get("feedback") or {})
    return out | {f"feedback.{k_}" for k_ in set(fa) | set(fb) if not eq(fa.get(k_, _ABSENT), fb.get(k_, _ABSENT))}


def stream_status(run_dir, t_end):
    """§12-3 with (m): the run's commits from its stream (a killed run's too), the last commit at the endpoint (within 1e-9 d), its flag and
    R_combined = max(r, E / 1e-7 m^3) on its retained evaluation (its last when none is retained). None without a stream."""
    p_ = os.path.join(run_dir, "iterates.jsonl")
    if not os.path.exists(p_):
        return None
    st = w.read_iterates_jsonl(p_)
    com = sorted(st["commits"] or [], key=lambda x: int(x["k"]))
    out = dict(commits=len(com), at_end=False, flagged=None, R=None, complete=bool(st.get("complete")), truncated=bool(st.get("truncated")))
    if com:
        last = com[-1]
        out["at_end"] = bool(_fin(last.get("t_end")) and abs(float(last["t_end"]) - float(t_end)) <= 1e-9)
        out["flagged"] = bool(last.get("flagged"))
        recs = [r_ for r_ in st["records"] if int(r_["k"]) == int(last["k"])]
        ret = [r_ for r_ in recs if r_.get("retained")]
        pick = ret[-1] if ret else (max(recs, key=lambda r_: int(r_["it"])) if recs else None)
        out["R"] = c3.R_of(pick) if pick else float("nan")
    return out


def _commit_status(ss):
    if ss is None or ss["commits"] != 1 or not ss["at_end"]:
        return "invalid completion"
    R = ss["R"]
    if ss["flagged"]:
        return "flagged" if (_fin(R) and R > 1.0) else "invalid completion"
    return "success" if (_fin(R) and R <= 1.0) else "invalid completion"


def arm_status(outcome, ss):
    """§11-4, §12-3: the arm's execution outcome from its record's outcome and its stream -- a commit at the endpoint is recovered first
    from a censored or aborted run; 'success' (one commit at the endpoint, unflagged, R_combined <= 1), 'flagged' (flagged, R_combined > 1),
    'aborted', 'censored', 'unrun (stage stopped)', 'invalid completion' (a wrong count or endpoint, or flag and R inconsistent), 'crash'."""
    if outcome is None:
        return "unrun (stage stopped)"
    o = str(outcome)
    if o.startswith("error"):
        return "crash"
    rec_ = bool(ss and ss["commits"] >= 1 and ss["at_end"])
    if o.startswith("censored") or o.startswith("not attempted"):
        return _commit_status(ss) if rec_ else "censored"
    if o == "aborted":
        return _commit_status(ss) if rec_ else "aborted"
    if o == "ran":
        return _commit_status(ss)
    return "crash"


def lineage_reading(b0_pass, br, bm):
    """§11-4: 'unread' when B0 fails the quarter gate; 'either', 'budget', 'relaxation', 'neither'; otherwise 'partial'."""
    if not b0_pass:
        return "unread"
    ok = ("flagged", "aborted")
    if br == "success" and bm == "success":
        return "either"
    if bm == "success" and br in ok:
        return "budget"
    if br == "success" and bm in ok:
        return "relaxation"
    if br in ok and bm in ok:
        return "neither"
    return "partial"


def score(name, inp):
    """§11-3, §12-1, §12-3: a demonstrated counterexample is a miss first, then a hit, otherwise unscored; 'not read' and 'unavailable'
    are never counterexamples; P3 and P4 count valid arms only."""
    if name == "P1":
        xs = list(inp.get("labels") or [])
        if sum(1 for x in xs if x not in (U, NR, None)) >= 3:
            return "miss"
        return "hit" if sum(1 for x in xs if x == U) >= 5 else "unscored"
    if name == "P2":
        xs = list(inp.get("labels") or [])
        if sum(1 for x in xs if x in ("pond-active", "mixed", "no demand")) >= 3:
            return "miss"
        return "hit" if sum(1 for x in xs if x == "cap-active") >= 5 else "unscored"
    if name in ("P3", "P4"):
        arms = list(inp.get("arms") or [])
        valid = [s_ for s_, ok in arms if ok]
        if name == "P3":
            if any(s_ in ("flagged", "aborted") for s_ in valid):
                return "miss"
            return "hit" if (len(arms) == 3 and len(valid) == 3 and all(s_ == "success" for s_ in valid)) else "unscored"
        if any(s_ == "success" for s_ in valid):
            return "miss"
        return "hit" if (len(arms) == 3 and len(valid) == 3 and all(s_ in ("flagged", "aborted") for s_ in valid)) else "unscored"
    raise ValueError(f"not a prediction: {name!r}")


def quarter_remainder(L, A, qid):
    """§11-6: the quarter-end queue as the coupler holds it (deepest first): each ancestor whose first child is on the quarter's branch
    contributes its second child [L2, depth + 1, its id], L2 from the recursive base-unit split."""
    from pids_network.sidecar.coupler import refine_split
    out, x = [], A[qid]
    while x["parent"] is not None:
        p_ = A[x["parent"]]
        ch = L["children"].get(p_["id"], [])
        if ch and ch[0] == x["id"]:
            out.append([refine_split(float(p_["dt"]), quantized=True, drain_pieces=2, dt_h_min=0.0)[1], p_["depth"] + 1, p_["id"]])
        x = p_
    return out


def _by_it(recs, k=0):
    return sorted((r_ for r_ in recs if int(r_.get("k", -1)) == k), key=lambda r_: int(r_["it"]))


def _rec_diff(x, y):
    if set(x) != set(y):
        return [f"fields on one side only {sorted(set(x) ^ set(y))}"]
    bad = [f for f in sorted(x) if dg._canon(x[f]) != dg._canon(y[f])]
    return [f"unequal {bad[:8]}"] if bad else []


def prefix_equal(new, old, n=EIGHT):
    """§12-4: BM's first n evaluations against B0's -- every field equal; at the n-th, B0's omega_out null and retained (the limit), BM's
    omega_out finite and not retained, validated as the expected difference."""
    a_, b_ = _by_it(new)[:n], _by_it(old)
    if len(a_) != n or len(b_) != n:
        return dict(pass_=False, why=[f"{len(a_)} and {len(b_)} evaluations (want {n})"])
    why = []
    for i, (x, y) in enumerate(zip(a_, b_)):
        xx, yy = dict(x), dict(y)
        if i == n - 1:
            if not (yy.get("omega_out") is None and yy.get("retained") is True):
                why.append(f"B0's evaluation {i + 1} is not the retained limit")
            if not (_fin(xx.get("omega_out")) and not xx.get("retained")):
                why.append(f"BM's evaluation {i + 1} does not continue")
            for f in ("omega_out", "retained"):
                xx.pop(f, None)
                yy.pop(f, None)
        why += [f"evaluation {i + 1}: {m_}" for m_ in _rec_diff(xx, yy)]
    return dict(pass_=not why, why=why[:20])


def first_equal(new, old):
    """§12-4: BR's first evaluation against B0's, every field (the outgoing head update included)."""
    a_, b_ = _by_it(new), _by_it(old)
    if not a_ or not b_ or int(a_[0]["it"]) != 0 or int(b_[0]["it"]) != 0:
        return dict(pass_=False, why=["no first evaluation on a side"])
    why = _rec_diff(dict(a_[0]), dict(b_[0]))
    return dict(pass_=not why, why=why)


def _key_of(name):
    mm = c3._RUNK.match(str(name))
    return (int(mm.group(1)), int(mm.group(2) or 0)) if mm else None


def _npz_json(z_, f):
    return json.loads(str(z_[f])) if f in z_.files else []


def host_evidence(run_dir, rec):
    """§12-4 with §11-8's join: one evaluation's host rows and piece rows from the booked and the rejected inventories, and its work-log
    launches, by its host run's (chunk, restore) key."""
    key = c3._host_chunk(rec)
    z_ = np.load(os.path.join(run_dir, "coupled.npz"), allow_pickle=True)
    miss = [f for f in ("rows", "rejected_rows", "piece_rows", "rejected_piece_rows", "host_work_log") if f not in z_.files]
    if miss:                                                       # review finding 1: an absent inventory is not an empty one
        raise ValueError(f"{run_dir}: inventories missing {miss}")
    rows = [r_ for r_ in _npz_json(z_, "rows") if _key_of(r_.get("name")) == key] + \
        [r_ for _k, r_ in _npz_json(z_, "rejected_rows") if _key_of(r_.get("name")) == key]
    prow = [r_ for r_ in _npz_json(z_, "piece_rows") + _npz_json(z_, "rejected_piece_rows") if _key_of(r_.get("name")) == key]
    wl = [x for x in _npz_json(z_, "host_work_log") if _key_of(x.get("name")) == key]
    return dict(key=key, rows=sorted(rows, key=lambda r_: json.dumps(dg._canon(r_), sort_keys=True)),
                piece_rows=sorted(prow, key=lambda r_: (int(r_.get("piece", 0)), str(r_.get("name")))), launches=sorted(wl, key=lambda x: x["name"]))


def _coverage(ev):
    """Review finding 1: one row and the two piece rows (pieces 0 and 1), each named by one of the evaluation's launches."""
    names = {x["name"] for x in ev["launches"]}
    why = [] if len(ev["rows"]) == 1 else [f"{len(ev['rows'])} rows (want 1)"]
    pcs = sorted(int(r_.get("piece", -1)) for r_ in ev["piece_rows"])
    if pcs != [0, 1]:
        why.append(f"pieces {pcs} (want [0, 1])")
    unowned = [r_.get("name") for r_ in ev["rows"] + ev["piece_rows"] if r_.get("name") not in names]
    if unowned:
        why.append(f"rows without their launch {unowned[:3]}")
    return why


def _deck_equal(dir_a, dir_b, nm):
    import pf_logs
    why = []
    da, db = pf_logs.read_pfidb(os.path.join(dir_a, nm + ".pfidb")), pf_logs.read_pfidb(os.path.join(dir_b, nm + ".pfidb"))
    if da != db:
        why.append(f"{nm}: deck keys differ")
    for key_ in sorted(k_ for k_ in da if k_.endswith(".FileName")):
        fa, fb = os.path.join(dir_a, da[key_]), os.path.join(dir_b, db.get(key_, ""))
        if not (os.path.isfile(fa) and os.path.isfile(fb)) or open(fa, "rb").read() != open(fb, "rb").read():
            why.append(f"{nm}: input {key_}")
    return why


def host_evidence_equal(dir_a, rec_a, dir_b, rec_b):
    """§12-4: two runs' evidence for the same evaluation equal -- rows, piece rows, work-log entries (outcomes included), each launch's
    deck, its referenced inputs byte for byte and its evidence under its work-log outcome."""
    try:
        ea, eb = host_evidence(dir_a, rec_a), host_evidence(dir_b, rec_b)
    except (OSError, KeyError, ValueError) as err:
        return dict(pass_=False, why=[f"evidence: {err!r}"])
    why = []
    if not ea["launches"] or not eb["launches"]:
        why.append(f"no launches for {ea['key']} on a side ({len(ea['launches'])}, {len(eb['launches'])})")
    for side, ev_ in (("new", ea), ("old", eb)):                    # review finding 1: the evaluation's row and pieces, owned
        why += [f"{side}: {x}" for x in _coverage(ev_)]
    for f in ("rows", "piece_rows", "launches"):
        if dg._canon(ea[f]) != dg._canon(eb[f]):
            why.append(f"{f} differ")
    if not why:
        for x in ea["launches"]:
            try:
                why += _deck_equal(dir_a, dir_b, x["name"])
                why += [f"{x['name']}: {m_}" for m_ in bb.launch_equal(bb.launch_evidence(dir_a, x["name"]), bb.launch_evidence(dir_b, x["name"]),
                                                                        outcome=x.get("outcome"))]
            except (OSError, ValueError) as err:
                why.append(f"{x['name']}: {err!r}")
    return dict(pass_=not why, why=why[:20], key=ea.get("key"))


SERIES = c3.STATE_SERIES + c3.CHUNK_SERIES + c3.M40_SERIES


def replay_join(records, wl, decks):
    """§11-8 for a replay: every work-log launch owned by exactly one evaluation (by its host run's key), and the work log's names equal to
    the deck inventory."""
    own = {}
    for r_ in records:
        hc = c3._host_chunk(r_)
        if hc is not None:
            own.setdefault(hc, set()).add((int(r_["k"]), int(r_["it"])))
    unowned = [x["name"] for x in wl if len(own.get(_key_of(x["name"]), ())) == 0]
    amb = [x["name"] for x in wl if len(own.get(_key_of(x["name"]), ())) > 1]
    inv = set(decks) == {x["name"] for x in wl}
    return dict(pass_=bool(wl and not unowned and not amb and inv), unowned=unowned[:10], ambiguous=amb[:10], inventory_equal=inv, n=len(wl))


def bundle(run_dir):
    """A replay's objects for the quarter gate: records, commits, series, rows, piece rows, the M49 book, checkpoints, decks, work-log
    outcomes and the launch join."""
    st = w.read_iterates_jsonl(os.path.join(run_dir, "iterates.jsonl"))
    z_ = np.load(os.path.join(run_dir, "coupled.npz"), allow_pickle=True)
    wl = _npz_json(z_, "host_work_log")
    decks = sorted(os.path.basename(p_)[:-len(".pfidb")] for p_ in glob.glob(os.path.join(run_dir, "c*.pfidb")))
    recs = list(st["records"]) + list(st["partial"])
    return dict(dir=run_dir, records=recs, commits=list(st["commits"] or []), series={f: z_[f] for f in z_.files if f in SERIES},
                rows=_npz_json(z_, "rows"), piece_rows=_npz_json(z_, "piece_rows"),
                m49=(_npz_json(z_, "m49_pieces") if "m49_pieces" in z_.files else None),
                checkpoints=sorted(glob.glob(os.path.join(run_dir, "checkpoints", "c*.npz"))), decks=decks,
                outcomes={x["name"]: x["outcome"] for x in wl}, join=replay_join(recs, wl, decks))


def view_bundle(run_dir, k=0):
    """§12-5: the first-quarter view of a longer replay -- chunk k's evaluations and commit, the state and per-chunk series at its two
    boundaries, M40 at its own row, its rows, pieces and M49 entry, checkpoints c{k+1} and c{k+2}, the launches its evaluations own; the
    containing replay's join kept."""
    B = bundle(run_dir)
    recs = [r_ for r_ in B["records"] if int(r_["k"]) == k]
    keys = {c3._host_chunk(r_) for r_ in recs} - {None}
    hcs = {x[0] for x in keys}
    ser = {f: (np.asarray(x)[k:k + 2] if f in c3.STATE_SERIES + c3.CHUNK_SERIES else np.asarray(x)[k:k + 1]) for f, x in B["series"].items()}
    want = {f"c{k + 1:04d}.npz", f"c{k + 2:04d}.npz"}
    return dict(B, records=recs, commits=[c_ for c_ in B["commits"] if int(c_["k"]) == k], series=ser,
                rows=[r_ for r_ in B["rows"] if int(r_["chunk"]) in hcs], piece_rows=[r_ for r_ in B["piece_rows"] if int(r_["chunk"]) in hcs],
                m49=(None if B["m49"] is None else B["m49"][k:k + 1]), checkpoints=[p_ for p_ in B["checkpoints"] if os.path.basename(p_) in want],
                decks=[nm for nm in B["decks"] if _key_of(nm) in keys], view=k)


def natives_equal_Q(Bn, arch_dir, owned, offsets, outcomes_old):
    """§11-6 (gate I's natives for one quarter): the archive's launches owned by the quarter, mapped by the restore offset, equal to the
    bundle's deck inventory; each deck's keys after the map, its referenced inputs byte for byte, its evidence under the archived
    work-log outcome, and the outcomes equal."""
    import pf_logs
    mp = bb.name_map(dict(offsets))
    if not owned:
        return dict(pass_=False, why=["an empty inventory"], n=0)
    try:
        mapped = {mp(x): x for x in owned}
    except ValueError as err:
        return dict(pass_=False, why=[str(err)], n=len(owned))
    rep, why = set(Bn["decks"]), []
    if set(mapped) != rep:
        why.append(f"inventory: only the replay {sorted(rep - set(mapped))[:5]}, only the archive {sorted(set(mapped) - rep)[:5]}")
    for nm_n in sorted(set(mapped) & rep):
        nm_o = mapped[nm_n]
        dbn, dbo = pf_logs.read_pfidb(os.path.join(Bn["dir"], nm_n + ".pfidb")), pf_logs.read_pfidb(os.path.join(arch_dir, nm_o + ".pfidb"))
        if {k_: bb._safe(mp, x) for k_, x in dbo.items()} != dbn:
            why.append(f"{nm_n}: deck keys differ after the map")
        for key_ in sorted(k_ for k_ in dbo if k_.endswith(".FileName")):
            fa, fb = os.path.join(Bn["dir"], dbn.get(key_, "")), os.path.join(arch_dir, dbo[key_])
            if not (os.path.isfile(fa) and os.path.isfile(fb)) or open(fa, "rb").read() != open(fb, "rb").read():
                why.append(f"{nm_n}: input {key_}")
        oc = (outcomes_old or {}).get(nm_o, "missing")
        if Bn["outcomes"].get(nm_n) != oc or oc == "missing":
            why.append(f"{nm_n}: outcome {Bn['outcomes'].get(nm_n)!r} against the archive's {oc!r}")
        try:
            why += [f"{nm_n}: {x}" for x in bb.launch_equal(bb.launch_evidence(Bn["dir"], nm_n), bb.launch_evidence(arch_dir, nm_o),
                                                             outcome=(None if oc == "missing" else oc))]
        except ValueError as err:
            why.append(f"{nm_n}: {err}")
    return dict(pass_=not why, why=why[:20], n_why=len(why), n=len(owned))


def quarter_gate(Bn, root, A, L, case="rc_clay_dry", src=SRC):
    """§11-6, §12-5: gate I (as corrected by (k), (l)) for one quarter -- the ordinals; the quarter's evaluations, its series at two
    boundaries, its row, pieces and M49 entry, its owned launches under the restore offset; the end against the quarter-end checkpoint
    with the two pending queue entries validated against the recursive split and the refinement metadata then excluded; exactly two
    boundaries, one commit; the bundle's launch join."""
    q, start, end = QUARTERS[root]
    arm_dir = os.path.join(src, "A3")
    til = c3.committed_tiling(L, A)
    if not til or til[0]["id"] != q:
        return dict(pass_=False, why=[f"the lineage's first committed attempt is {til[0]['id'] if til else None}, not {q}"])
    off = c3.committed_offsets(L, A)[0]
    hc = c3._host_chunk(A[q]["evals"][0])[0]
    offsets = {hc: off}
    G = dict(offset=dict(pass_=off == OFFSET, offset=off), ordinals=c3.ordinals_valid(L, A),
             records=c3.records_equal_I(Bn["records"], [A[q]], offsets))
    zo = np.load(os.path.join(arm_dir, "coupled.npz"), allow_pickle=True)
    hit = np.flatnonzero(np.asarray(zo["times"], float) == float(A[root]["t"]))
    if hit.size != 1:
        return dict(G, start=dict(pass_=False, why=f"{hit.size} archive rows at the root's time"), pass_=False)
    i0 = int(hit[0])
    G["series"] = c3.series_equal(Bn["series"], {f: zo[f] for f in zo.files}, i0, 1)
    rows_o = _npz_json(zo, "rows")[i0:i0 + 1]
    G["rows"] = c3.rows_equal(Bn["rows"], rows_o, offsets)
    chunks_o = [int(r_["chunk"]) for r_ in rows_o]
    G["piece_rows"] = c3.rows_equal(Bn["piece_rows"], [p_ for p_ in _npz_json(zo, "piece_rows") if int(p_["chunk"]) in chunks_o], offsets)
    G["m49_book"] = c3.m49_equal(Bn["m49"], _npz_json(zo, "m49_pieces") if "m49_pieces" in zo.files else None, i0, 1)
    G["natives"] = natives_equal_Q(Bn, arm_dir, c3.owned_launches(arm_dir, A, [x for x in til if x["id"] == q]), offsets, c3.work_outcomes(arm_dir))
    cks = Bn["checkpoints"]
    G["n_boundaries"] = dict(pass_=len(cks) == 2, n=len(cks))
    old_start, old_end = (dg.dd.load_ck(os.path.join(arm_dir, "checkpoints", x)) for x in (start, end))
    G["end"] = (c3.end_equal(dg.dd.load_ck(cks[-1]), old_end, old_start, offsets, remainder=quarter_remainder(L, A, q)) if cks
                else dict(pass_=False, why=["no checkpoints"]))
    cs = b3.case_spec(case)
    G["boundaries"] = c3.boundaries_equal([dg.dd.load_ck(p_) for p_ in cks], [old_start, old_end],
                                          lambda p_, s_: w.top_storage(cs["cfg"], p_, s_, cs["top_cells"]))
    G["counts"] = dict(pass_=len(Bn["commits"]) == 1, commits=len(Bn["commits"]))
    G["join"] = Bn["join"]
    return dict(G, pass_=bool(all(x["pass_"] for x in G.values())))


def deadline_s(left):
    """§11-7: a launch's deadline, the smaller of 30 min and the allowance left; None when the allowance is spent."""
    return None if left <= 0 else min(LAUNCH_CAP_S, float(left))


# ==== Part 3 -- the binding, the order, the stages (D, B, A, child, Bq, R), the CLI ==========================================================
z, d, v = b3.z, b3.d, b3.v
REPO = b3.REPO
TESTS = ("tests/test_w4b3d.py", "tests/test_w4b3d_carry.py", "tests/test_w4b3d_m52.py")
RUN_PATH = ("parflow/cases/w4b3d.py",)
ALLOW_S = 3600.0                                                   # §7: stage B's allowance
LAUNCH_CAP_S = 1800.0
_NOTE = re.compile(r"(^|/)validation/sanity/W4b-3d_stageA__\d{4}-\d{2}-\d{2}\.md$")
_PREREG_FILE = re.compile(r"(^|/)docs/plans/2026-12-10-W4b-3d-capture-iteration-prereg\.md$")
LOCK = "W4b3d.lock"
DRY_DOCS = ("docs/plans/2026-12-07-W4b-3c-late-flags-prereg.md", "validation/sanity/W4b-3c_late_flags__2026-12-10.md",
            "validation/sanity/W4b-3c_landed_critical_review__2026-12-10.md")
_save, _load = dg._save, dg._load


def _key(x):
    return f"W4b3d_{x}"


def _test_helpers():
    """The network/tests modules this package's test files import, transitively."""
    import ast
    tdir = os.path.join(REPO, "network", "tests")
    out, todo = set(), [os.path.join(REPO, "network", t_) for t_ in TESTS]
    while todo:
        tree = ast.parse(open(todo.pop()).read())
        for node in ast.walk(tree):
            names = ([a_.name for a_ in node.names] if isinstance(node, ast.Import)
                     else ([node.module] if isinstance(node, ast.ImportFrom) and node.module else []))
            for nm in names:
                f_ = os.path.realpath(os.path.join(tdir, nm.split(".")[0] + ".py"))
                if os.path.isfile(f_) and f_ not in out:
                    out.add(f_)
                    todo.append(f_)
    return sorted(out)


def source_files():
    root = os.path.realpath(REPO) + os.sep
    venv = os.path.join(os.path.realpath(REPO), ".venv") + os.sep
    fs = set()
    for mod in list(sys.modules.values()):
        f_ = getattr(mod, "__file__", None)
        if f_:
            f_ = os.path.realpath(f_)
            if f_.startswith(root) and not f_.startswith(venv) and f_.endswith(".py"):
                fs.add(f_)
    fs |= {os.path.realpath(os.path.join(REPO, "network", t_)) for t_ in TESTS}
    fs |= set(_test_helpers()) | set(b3._test_helpers()) | set(dg._test_helpers())
    fs.add(os.path.realpath(os.path.join(REPO, PREREG)))
    return sorted(fs)


def provenance():
    p_ = d.provenance()
    p_["driver_sha256"] = z._sha_file(os.path.abspath(__file__))
    p_["run_path_status"] = [x for x in b3.h._git("status", "--porcelain", "--", *RUN_PATH).splitlines() if x.strip()]
    return p_


def _binding(out, rec, stage):
    """B's manifest verified (source, seal, executable, configuration); the driver as recorded; commits since B may change only stage A's
    note and this prereg (deviations)."""
    v_ = c3.manifest_verify(rec["manifest"])
    if not v_["pass_"]:
        raise SystemExit(f"{stage} refuses: the manifest does not verify: {v_['why'][:3]}")
    a_, p_ = rec.get("provenance") or {}, provenance()
    for kk in ("run_path_status", "driver_sha256"):
        if a_.get(kk) != p_.get(kk):
            raise SystemExit(f"{stage} refuses: {kk} differs from B's record")
    if a_.get("git_head") != p_.get("git_head"):
        ch = dg.commits_since(a_.get("git_head"), p_.get("git_head"))
        if not all(all(_NOTE.search(x) or _PREREG_FILE.search(x) for x in c_) for c_ in ch):
            raise SystemExit(f"{stage} refuses: the commits since B change {[x for c_ in ch for x in c_][:5]}")
    return dict(pass_=True, n_source=v_["n_source"], n_sealed=v_["n_sealed"], at=v_["at"], git_head=p_.get("git_head"))


def _seal_file(out, name, paths):
    sl = c3.seal([], extra=list(paths))
    _save(out, _key(name), sl)
    return sl


def _verify(out, name):
    sl = _load(out, _key(name))
    return c3.seal_verify(sl) if sl else dict(pass_=False, why=[f"no seal {name}"], n=0)


def seal_run(out, run):
    """(o): a run's directory and record sealed once."""
    sl = c3.seal([os.path.join(out, run)], extra=[os.path.join(out, _key(run) + ".json")])
    _save(out, _key(f"seal_{run}"), sl)
    return sl


def note_committed(out):
    p_ = os.path.join(out, _key("A") + ".json")
    if not os.path.exists(p_):
        return False
    sha = z._sha_file(p_)
    for f in dg._git_checked("ls-files", "--", "validation/sanity").splitlines():
        if _NOTE.search(f) and sha in dg._git_checked("show", f"HEAD:./{f}"):
            return True
    return False


def dry_verified(out):
    """§12-5: the dry check passed, its sealed inputs and its sealed output verify."""
    D = _load(out, _key("D"))
    vi, vo = _verify(out, "D_inputs"), _verify(out, "D_output")
    why = ([] if (D or {}).get("pass_") else ["the dry check has not passed"]) + [f"inputs: {x}" for x in vi["why"]] + [f"output: {x}" for x in vo["why"]]
    return dict(pass_=not why, why=why)


def order_check(out, stage):
    """§7 with §12-5: B after the dry check; A after B; the replays and stage B after stage A's record and its committed note; R after
    stage B."""
    B = _load(out, _key("B"))
    if B is None or not B.get("all_pass"):
        raise SystemExit(f"{stage} refuses: B has not passed")
    mv = _binding(out, B, stage)
    dv = dry_verified(out)
    if not dv["pass_"]:
        raise SystemExit(f"{stage} refuses: {dv['why'][:3]}")
    if stage == "A":
        return mv
    if _load(out, _key("A")) is None or not _verify(out, "seal_A")["pass_"]:
        raise SystemExit(f"{stage} refuses: stage A's record is missing or does not verify")
    if not note_committed(out):
        raise SystemExit(f"{stage} refuses: stage A's note is not committed")
    if stage in ("Bq", "child"):
        return mv
    if stage == "R":
        if _load(out, _key("Bq")) is None:
            raise SystemExit(f"{stage} refuses: stage B has not run")
        return mv
    raise SystemExit(f"not a W4b-3d stage: {stage!r}")


def _exit(out, name):
    B = _load(out, _key("B")) or {}
    v_ = c3.manifest_verify(B.get("manifest") or {})
    if not v_["pass_"]:
        raise SystemExit(f"{name}: the exit check failed, nothing saved: {v_['why'][:3]}")
    return v_


# ---- the dry check (§11-6, §12-5): before B, archive only -----------------------------------------------------------------------------------
def dry_inputs():
    """§12-5: the dry check's inputs -- W4b-3c attempt 2's records, the B0_A3_102 replay inventory, the parent registration, record and
    review, the A3 source objects it compares, and the view's recipe (this driver)."""
    arm_dir = os.path.join(SRC, "A3")
    A = c3.attempts_of(c3.events_of(os.path.join(arm_dir, "iterates.jsonl")))
    q, start, end = QUARTERS[102]
    til = [x for x in c3.committed_tiling(c3.lineages(A)[102], A) if x["id"] == q]
    owned = c3.owned_launches(arm_dir, A, til)
    import pf_logs
    src_objs = {p_ for nm in owned for p_ in glob.glob(os.path.join(arm_dir, nm + "*"))}
    for nm in owned:                                               # the inputs the owned decks reference
        db = pf_logs.read_pfidb(os.path.join(arm_dir, nm + ".pfidb"))
        src_objs |= {os.path.join(arm_dir, x) for k_, x in db.items() if k_.endswith(".FileName") and os.path.isfile(os.path.join(arm_dir, x))}
    src_objs |= {os.path.join(arm_dir, f) for f in ("iterates.jsonl", "coupled.npz")} | {os.path.join(arm_dir, "checkpoints", x) for x in (start, end)}
    extra = sorted(glob.glob(os.path.join(DRY_SRC, "W4b3c_*.json"))) + [os.path.join(REPO, x) for x in DRY_DOCS] + sorted(src_objs) + \
        [os.path.abspath(__file__)]
    return dict(dirs=[os.path.join(DRY_SRC, DRY_RUN), os.path.join(DRY_SRC, DRY_RUN + "_src")], extra=extra)


def stage_D(out, log=print):
    """§11-6, §12-5: the inputs sealed first; W4b-3c's gate I record for the containing replay validated; its first-quarter view's
    ownership (16 launches) and the quarter gate against the source; the output sealed. No native run."""
    if _load(out, _key("D")) is not None:
        raise SystemExit("D exists (written once)")
    os.makedirs(out, exist_ok=True)
    t0 = time.perf_counter()
    di = dry_inputs()
    sl = c3.seal(di["dirs"], extra=di["extra"])
    _save(out, _key("D_inputs"), sl)
    X = _load(DRY_SRC, "W4b3c_" + DRY_RUN) or {}
    containing = dict(pass_=bool((X.get("gate") or {}).get("pass_") is True and X.get("outcome") == "ran"), outcome=X.get("outcome"))
    A = c3.attempts_of(c3.events_of(os.path.join(SRC, "A3", "iterates.jsonl")))
    L = c3.lineages(A)[102]
    V = view_bundle(os.path.join(DRY_SRC, DRY_RUN), k=0)
    own = dict(pass_=bool(len(V["decks"]) == 16 and V["join"]["pass_"]), n=len(V["decks"]), join=V["join"])
    G = quarter_gate(V, 102, A, L)
    ok = bool(containing["pass_"] and own["pass_"] and G["pass_"])
    _save(out, _key("D"), dict(prereg=PREREG, containing=containing, ownership=own, gate=G, pass_=ok, n_inputs=len(sl["files"]),
                               provenance=provenance(), wall_s=time.perf_counter() - t0))
    _seal_file(out, "D_output", [os.path.join(out, _key(x) + ".json") for x in ("D", "D_inputs")])
    log(f"  D: containing {containing['pass_']}; ownership {own['pass_']} ({own['n']}); quarter gate {G['pass_']}"
        + ("" if G["pass_"] else f" {[(k_, x.get('why')) for k_, x in G.items() if isinstance(x, dict) and not x.get('pass_')][:3]}"))


# ---- B (§7): the suites, the manifest, the dry check's seals --------------------------------------------------------------------------------
def exe_gate():
    """§14-1: the ParFlow executable found and hashed, and its linked libraries all hashed -- the manifest's executable check, at B's start."""
    en, libs = z.exe_now(), d.exe_libs()
    unhashed = [k_ for k_, x in (libs.get("libs") or {}).items() if x is None]
    why = ([] if en.get("parflow_sha256") else [f"no executable hash ({en.get('parflow')})"]) + \
        ([f"libraries: {libs['error']}"] if libs.get("error") else []) + ([f"libraries not hashed: {unhashed[:3]}"] if unhashed else [])
    return dict(pass_=not why, why=why)


def stage_B(out, deviation=None, log=print):
    """The package tests, the network suite and the cases suite (each with its temporary directory inside the archive, removed after its
    record), the source closure before and after them, the manifest with attempt 3's sealed inventory, and the dry check verified."""
    import concurrent.futures as cf
    import subprocess
    import xml.etree.ElementTree as ET
    if _load(out, _key("B")) is not None:
        raise SystemExit("B exists (written once)")
    dv = dry_verified(out)
    if not dv["pass_"]:
        raise SystemExit(f"B refuses: {dv['why'][:3]}")
    eg = exe_gate()
    if not eg["pass_"]:
        raise SystemExit(f"B refuses before the suites: the executable is not found and hashed: {eg['why']} (§14-1; set PARFLOW_DIR)")
    pw = d.power_gate(deviation, log)
    t0 = time.perf_counter()
    for case in ARM_CASE.values():
        for a_ in ("B0", "BR", "BM"):
            arm_kw(case, a_)
    src0 = z.hash_files(source_files())
    prov = provenance()
    net_dir = os.path.join(REPO, "network")

    def suite(key_, cwd, args):
        xml = os.path.join(out, f"B_{key_}_junit.xml")
        cmd, tmp = c3.pytest_cmd(out, key_, args, xml)
        p_ = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
        cases = {}
        for tc in ET.parse(xml).getroot().iter("testcase"):
            st = ("failed" if tc.find("failure") is not None or tc.find("error") is not None else ("skipped" if tc.find("skipped") is not None else "passed"))
            cases[f"{tc.get('classname')}::{tc.get('name')}"] = st
        counts = {x: sum(1 for v_ in cases.values() if v_ == x) for x in ("passed", "failed", "skipped")}
        c3.remove_basetemp(tmp, out)
        return key_, dict(returncode=p_.returncode, counts=counts, failed=[x for x, v_ in cases.items() if v_ == "failed"],
                          tail=p_.stdout.splitlines()[-3:], wall_s=time.perf_counter() - t0, basetemp_removed=not os.path.exists(tmp))
    jobs = [("P", net_dir, list(TESTS)), ("network", net_dir, ["tests"] + [f"--ignore={t_}" for t_ in TESTS]), ("cases", HERE, ["."])]
    with cf.ThreadPoolExecutor(max_workers=len(jobs)) as ex:
        res = dict(f_.result() for f_ in [ex.submit(suite, *jb) for jb in jobs])
    for x, v_ in res.items():
        log(f"  B {x}: {v_['counts']}; rc {v_['returncode']}; {v_['wall_s']:.0f} s")
    tests_pass = bool(all(v_["returncode"] == 0 and v_["counts"]["failed"] == 0 for v_ in res.values()) and res["P"]["counts"]["skipped"] == 0
                      and res["P"]["counts"]["passed"])
    src1 = z.hash_files(list(src0))
    frozen = dict(pass_=src0 == src1, changed=sorted(p_ for p_ in src0 if src0[p_] != src1.get(p_))[:20], n=len(src0))
    mf, err = None, None
    try:
        mf = c3.build_manifest(src0)
        dirty = [x for x in b3.h._git("status", "--porcelain", "--", *[os.path.relpath(p_, REPO) for p_ in mf["source"]]).splitlines() if x.strip()]
        mf["dirty"] = dirty
        if dirty:
            mf["pass_"], mf["why"] = False, mf["why"] + [f"the source closure is not clean in git: {dirty[:5]}"]
    except Exception as e_:                                        # noqa: BLE001 -- recorded: B fails
        err = repr(e_)
    dv2 = dry_verified(out)
    ok = bool(tests_pass and frozen["pass_"] and mf and mf.get("pass_") and dv2["pass_"])
    rec = dict(prereg=PREREG, power=pw, power_end=d.power(), provenance=prov, results=res, tests_pass=tests_pass, source_frozen=frozen,
               manifest=mf, manifest_error=err, dry=dict(before=dv, after=dv2), wall_s=time.perf_counter() - t0, all_pass=ok)
    _save(out, _key("B"), rec)
    log(f"  B: tests {tests_pass}; frozen {frozen['pass_']}; manifest {(mf or {}).get('pass_')} ({(mf or {}).get('n_source')} source, "
        f"{len(((mf or {}).get('seal') or {}).get('files') or {})} sealed); dry {dv2['pass_']}; all pass {ok}; free {d.free_gb(out):.0f} GB")


# ---- stage A (§3, §11-1, §11-2, §11-7, §11-8, §12-1, §12-2, §12-6) -------------------------------------------------------------------------
def m40_refine(arm_dir):
    """§12-6: M40's refinement work per committed chunk (its own row), from m40_other's refine columns; never split among ancestors."""
    z_ = np.load(os.path.join(arm_dir, "coupled.npz"), allow_pickle=True)
    if "m40_other" not in z_.files or "m40_names" not in z_.files:
        return None
    names = [str(x) for x in z_["m40_names"]]
    other = [x for x in names if x.startswith("other:")]
    mo = np.asarray(z_["m40_other"], float)
    if mo.ndim != 2 or mo.shape[1] != len(other):
        return None
    cols = [j for j, x in enumerate(other) if x.startswith("other:refine")]
    times = np.asarray(z_["times"], float)
    return dict(times=times[:mo.shape[0]].tolist(), names=[other[j] for j in cols], rows=mo[:, cols].tolist())


def read_attempt(a_, names, cons, ok):
    """One attempt's features when its G-A passed: the gap reading, the family marks, the cap table on its terminal evaluation at the
    terminal gap segment's sump cells, the per-evaluation books (A-1: A, R, T, c, P, E, r and the raw head residuals) and the supplement
    (review finding 4: for every featured attempt); 'not read' / 'unavailable' otherwise."""
    sids, sump, vmax, area = cons
    if not ok:
        return dict(id=a_["id"], ga=False, gap=dict(label=NR), cap=dict(label="unavailable"))
    g = gap_reading(a_)
    seg = g["fixed_seg"]
    cells = sump.get(sids[seg], []) if seg is not None else []
    out = dict(id=a_["id"], ga=True, depth=a_["depth"], t=a_["t"], dt=a_["dt"], terminal=a_["terminal"], flagged=a_["flagged"], gap=g,
               marks=family_marks(a_), cap=cap_table(a_["evals"][-1], cells, area), gap_segment=(None if seg is None else sids[seg]),
               omega=[(e_.get("omega_in"), e_.get("omega_out")) for e_ in a_["evals"]], books=[_books(e_) for e_ in a_["evals"]],
               supplement=supplement(a_, names, vmax, cells, seg))
    return out


def _books(e_):
    g = gaps(e_)
    out = dict(it=e_.get("it"), r=e_.get("resid_max"), head_raw=e_.get("resid_raw_m"))
    if g is None:
        return dict(out, unavailable=True)
    return dict(out, A=g["A"], R=g["R"], T=g["T"], c=g["c"], P=g["P"], E=g["E"], seg=g["seg"])


def read_archive(src=SRC):
    """§3 with §11 and §12: the archive reading -- the populations against the frozen ids; G-A (W4b-3c's with (j), §11-7's added checks,
    the stream's segment order); per attempt of F, C1 and C2 its features; the seven quarters' labels; the host censuses; M40's refine
    columns; P1 and P2."""
    P = populations(src)
    pop = dict(pass_=bool(P["F"] == sorted(F_IDS) and P["C1"] == sorted(C1_IDS) and (len(P["C2_roots"]), len(P["C2"])) == C2_N
                          and len(P["quarters"]) == 7), F=P["F"], C1=P["C1"], C2_roots=P["C2_roots"], n_C2=len(P["C2"]), quarters=P["quarters"])
    if not pop["pass_"]:                                           # review finding 5: no feature is read when the populations differ
        return dict(populations=pop, arms={}, quarters=[dict(id=i, gap=NR, cap="unavailable") for i in P["quarters"]],
                    predictions=dict(P1=score("P1", dict(labels=[])), P2=score("P2", dict(labels=[]))),
                    predictor_cap="not rebuilt in this build (§11-2: reported apart where rebuilt; the labels do not use it)")
    featured = dict(A3=set(F_IDS) | set(C1_IDS), A2=set(P["C2"]))  # review finding 5: features for the registered ids only
    arms = {}
    for arm in ("A3", "A2"):
        ad = os.path.join(src, arm)
        ev = c3.events_of(os.path.join(ad, "iterates.jsonl"))
        hd = next((e_ for e_ in ev if e_.get("event") == "header"), {})
        names = next((e_["names"] for e_ in ev if e_.get("event") == "names"), None)
        A = c3.attempts_of(ev)
        Ls = c3.lineages(A)
        cons = construction(ARM_CASE[arm])
        allsump = [c_ for cs in cons[1].values() for c_ in cs]
        sc = sids_check(hd.get("sids"), cons[0])
        fails = {x["name"]: x["failures"] for x in v._native_failures(ad)}
        groups = ({str(r_): Ls[r_] for r_ in sorted(QUARTERS)} if arm == "A3" else {str(r_): Ls[r_] for r_ in P["C2_roots"]})
        if arm == "A3":
            groups.update({f"c1_{i}": dict(root=i, children={}) for i in sorted(C1_IDS)})
        ga, feats, census = {}, {}, {}
        for gk, L in groups.items():
            ids = [L["root"]] + [c_ for ch in L["children"].values() for c_ in ch]
            AL = {i: A[i] for i in ids if i in A}
            g1 = c3.ga_gate(L, AL, cut=(arm == "A3" and L["root"] == 114))
            gx = {str(i): ga_extra(A[i], allsump, n_seg=len(cons[0])) for i in ids if i in A}
            ok = bool(g1["pass_"] and sc["pass_"] and all(x["pass_"] for x in gx.values()))
            ga[gk] = dict(pass_=ok, lineage=g1, extra={k_: x for k_, x in gx.items() if not x["pass_"]}, sids=sc["pass_"])
            for i in ids:
                if i in A and i in featured[arm]:
                    feats[str(i)] = read_attempt(A[i], names, cons, ok)
            census[gk] = c3.host_census(ad, L, A, fails)
        arms[arm] = dict(sids=sc, ga=ga, attempts=feats, census=census, m40_refine=m40_refine(ad), join=c3.launch_join(ad))
    q_lab = [(i, arms["A3"]["attempts"][str(i)]["gap"]["label"], arms["A3"]["attempts"][str(i)]["cap"]["label"]) for i in P["quarters"]]
    pred = dict(P1=score("P1", dict(labels=[x[1] for x in q_lab])), P2=score("P2", dict(labels=[x[2] for x in q_lab])))
    return dict(populations=pop, arms=arms, quarters=[dict(id=i, gap=a_, cap=b_) for i, a_, b_ in q_lab], predictions=pred,
                predictor_cap="not rebuilt in this build (§11-2: reported apart where rebuilt; the labels do not use it)")


def stage_A(out, log=print):
    """§3 with §11 and §12: the archive reading (read_archive), written once and sealed."""
    if _load(out, _key("A")) is not None:
        raise SystemExit("A exists (written once)")
    mv = order_check(out, "A")
    t0 = time.perf_counter()
    with b3.traced_inputs() as seen:
        R_ = read_archive(SRC)
    rec = dict(prereg=PREREG, **R_, manifest_check=mv, manifest_end=_exit(out, "A"), inputs=dg.digests_strict(seen), wall_s=time.perf_counter() - t0)
    _save(out, _key("A"), rec)
    _seal_file(out, "seal_A", [os.path.join(out, _key("A") + ".json")])
    log(f"  A: populations {R_['populations']['pass_']}; quarters {[(x['id'], x['gap'], x['cap']) for x in R_['quarters']]}; "
        + "; ".join(f"{k_} {x}" for k_, x in R_["predictions"].items()))


def addendum_check(A_old, A_new):
    """Review finding 4: the addendum keeps the sealed record's populations check, the quarters' labels and the predictions."""
    def q(R):
        return [(x["id"], x["gap"], x["cap"]) for x in (R.get("quarters") or [])]
    why = ([] if q(A_old) == q(A_new) else ["the quarters' labels differ"]) + \
        ([] if A_old.get("predictions") == A_new.get("predictions") else ["the predictions differ"]) + \
        ([] if (A_old.get("populations") or {}).get("pass_") == (A_new.get("populations") or {}).get("pass_") else ["the population check differs"])
    return dict(pass_=not why, why=why)


def stage_Aadd(out, log=print):
    """Codex's landed review, findings 4 and 5 (post hoc, after the record): stage A's computation with the review's corrections, written
    once beside the sealed record (which stays as it is) and sealed; its quarters' labels and predictions checked against the record."""
    if _load(out, _key("A_addendum")) is not None:
        raise SystemExit("A_addendum exists (written once)")
    if not _verify(out, "seal_A")["pass_"]:
        raise SystemExit("A_addendum refuses: stage A's record does not verify")
    A = _load(out, _key("A"))
    t0 = time.perf_counter()
    with b3.traced_inputs() as seen:
        R_ = read_archive(SRC)
    chk = addendum_check(A, R_)
    _save(out, _key("A_addendum"), dict(prereg=PREREG, kind="post hoc addendum (Codex's landed review, findings 4 and 5)",
                                        stage_A_sha256=z._sha_file(os.path.join(out, _key("A") + ".json")), check=chk, **R_,
                                        provenance=provenance(), inputs=dg.digests_strict(seen), wall_s=time.perf_counter() - t0))
    _seal_file(out, "seal_A_addendum", [os.path.join(out, _key("A_addendum") + ".json")])
    log(f"  A addendum: check {chk['pass_']} {chk['why']}")


# ---- the replays (§4, §11-4, §11-6, §11-7, §12-3, §12-4) -----------------------------------------------------------------------------------
def _used_s(out):
    return sum(float((((_load(out, os.path.basename(p_)[:-5]) or {}).get("launch")) or {}).get("wall_s", 0.0))
               for p_ in glob.glob(os.path.join(out, _key("launch_") + "*.json")))


@contextlib.contextmanager
def _locked(out, name):
    lk = os.path.join(out, LOCK)
    fd = os.open(lk, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    os.write(fd, f"{name} {os.getpid()}\n".encode())
    os.close(fd)
    try:
        yield
    finally:
        os.remove(lk)


def _launch_child(out, name, deviation, log):
    """A replay in a child under its deadline (§11-7: the smaller of 30 min and the allowance left; failed and killed launches charged);
    a child without its record is a crash, one killed at its deadline is censored."""
    dl = deadline_s(ALLOW_S - _used_s(out))
    if dl is None:
        _save(out, _key(name), dict(prereg=PREREG, run=name, outcome="not attempted (allowance)"))
        seal_run(out, name)                                        # review finding 3: a fallback record is sealed
        return None
    pw = d.power_gate(deviation, log)
    cmd = ["caffeinate", "-s", "-i", sys.executable, os.path.abspath(__file__), "--stage", "child", "--run", name, "--out", out]
    with _locked(out, name):
        res = d.launch(cmd, dl, env=os.environ.copy(), cwd=HERE, log=log)
    _save(out, _key(f"launch_{name}"), dict(prereg=PREREG, run=name, launch=res, power=pw, deadline_s=dl, cmd=cmd))
    if _load(out, _key(name)) is None:
        why = "terminated at its deadline" if res.get("killed") else f"the child exited {res.get('rc')} without a record"
        _save(out, _key(name), dict(prereg=PREREG, run=name, outcome=("censored (deadline)" if res.get("killed") else f"error: {why}"), launch=res))
        seal_run(out, name)                                        # review finding 3: the record and whatever partial inventory exists
        if not res.get("killed"):
            raise SystemExit(f"{name}: {why} -- a stage crash, Arik's call")
    elif _load(out, _key(f"seal_{name}")) is None:
        seal_run(out, name)                                        # a child stopped between its record and its seal
    return res


def _parse(run):
    mm = re.match(r"^(B0|BR|BM)_A3_(\d+)$", run)
    if not mm or int(mm.group(2)) not in QUARTERS:
        raise SystemExit(f"not a W4b-3d run: {run!r}")
    return mm.group(1), int(mm.group(2))


EXPECT_DIFF = dict(B0=set(), BR={"feedback.capture_relax"}, BM={"feedback.max_iter"})


def identity(arm, wd, b0_dir, out, root):
    """§12-3, §12-4: the arm's own validity -- B0's run sealed and verified first; BM's first eight evaluations and BR's first evaluation
    against B0's, records and host evidence."""
    b0 = f"B0_A3_{root}"
    sv = c3.seal_verify(_load(out, _key(f"seal_{b0}")) or {})
    if not sv["pass_"]:
        return dict(pass_=False, why=[f"B0's seal: {sv['why'][:2]}"])
    try:
        new, old = bundle(wd)["records"], bundle(b0_dir)["records"]
    except (OSError, KeyError, ValueError) as err:
        return dict(pass_=False, why=[f"bundle: {err!r}"])
    n = EIGHT if arm == "BM" else 1
    rec = prefix_equal(new, old, EIGHT) if arm == "BM" else first_equal(new, old)
    host = [host_evidence_equal(wd, x, b0_dir, y) for x, y in zip(_by_it(new)[:n], _by_it(old)[:n])]
    hok = bool(len(host) == n and all(h_["pass_"] for h_ in host))
    return dict(pass_=bool(rec["pass_"] and hok), records=rec, host=[h_ for h_ in host if not h_["pass_"]][:4], n=n)


def stage_child(out, run, deviation=None, log=print):
    """One replay (§4, §11-6): B0, BR or BM on a lineage's first flagged quarter from the staged and projected start, under its call, in a
    fresh directory; its status, its validity (B0: the quarter gate; BR, BM: their identity with B0), its record sealed. A model failure is
    the replay's reading; any other exception a crash."""
    arm, root = _parse(run)
    if _load(out, _key(run)) is not None:
        raise SystemExit(f"{run} exists (written once)")
    mv = order_check(out, "child")
    pw = d.power_gate(deviation, log)
    q, start, end = QUARTERS[root]
    case = ARM_CASE["A3"]
    cs = b3.case_spec(case)
    A = c3.attempts_of(c3.events_of(os.path.join(SRC, "A3", "iterates.jsonl")))
    L = c3.lineages(A)[root]
    sv = c3.start_validate(SRC, "A3", root)
    if not sv["pass_"] or c3.ROOTS["A3"][root][1] != start:
        raise SystemExit(f"{run}: the start does not validate: {sv['why']}")
    kw = arm_kw(case, arm)
    dk = kw_diff(arm_kw(case, "B0"), kw)
    if dk != EXPECT_DIFF[arm]:
        raise SystemExit(f"{run}: the call differs from B0's in {sorted(dk)} (want {sorted(EXPECT_DIFF[arm])})")
    sd, ck, staged = c3.stage_start(out, run, "A3", start)
    ckp = c3.project_start(ck, root)
    sched = [float(A[q]["dt"])]
    t_end = ph.rnd(float(ckp["t"]) + sched[0])
    kw.update(start=ckp, src_dir=sd, schedule=sched, t_end=t_end, log_header=dict(prereg=PREREG, run=run, arm=arm, root=root, quarter=q))
    wd = os.path.join(out, run)
    rec = dict(prereg=PREREG, run=run, arm=arm, root=root, quarter=q, schedule=sched, t_end=t_end, staged=staged, start_check=sv, kw_diff=sorted(dk),
               power=pw, manifest_check=mv, provenance=provenance(), aborted=None)
    t0 = time.perf_counter()
    try:
        w.run_coupled(cs["cfg"], cs["kind"], cs["S_eff"], w.fresh(wd), log=log, ic=cs["ic"], **kw)
    except (RuntimeError, SystemExit) as err:
        cl = b3.classify_failure(err, wd)
        rec["failure_evidence"] = cl
        if cl["kind"] != "infeasible":
            rec.update(outcome=f"error: {err!r}", status="crash", wall_s=time.perf_counter() - t0, power_end=d.power())
            _save(out, _key(run), rec)
            seal_run(out, run)
            raise
        rec["aborted"] = f"{type(err).__name__}: {err}"
    rec["wall_s"] = time.perf_counter() - t0
    rec["outcome"] = "aborted" if rec["aborted"] else "ran"
    with b3.traced_inputs() as seen:
        ss = stream_status(wd, t_end)
        rec["stream"] = ss
        rec["status"] = arm_status(rec["outcome"], ss)
        if arm == "B0":
            try:
                rec["validity"] = (quarter_gate(bundle(wd), root, A, L, case) if rec["status"] in ("success", "flagged")
                                   else dict(pass_=False, why=[f"status {rec['status']}"]))
            except (OSError, KeyError, ValueError) as err:
                rec["validity"] = dict(pass_=False, why=[f"the gate: {err!r}"])
        else:
            rec["validity"] = identity(arm, wd, os.path.join(out, f"B0_A3_{root}"), out, root)
    rec.update(power_end=d.power(), inputs=dg.digests_strict(seen), manifest_end=_exit(out, run))
    _save(out, _key(run), rec)
    seal_run(out, run)
    log(f"  {run}: {rec['status']}; validity {rec['validity']['pass_']}; {rec['wall_s']:.0f} s")


def stage_Bq(out, deviation=None, log=print):
    """§4 with §11-4, §11-7, §12-3: per lineage by root, B0, BR, BM (unconditional); a crash or an invalid completion stops the stage for
    Arik's call, the remaining arms 'unrun (stage stopped)'; the lineage readings."""
    if _load(out, _key("Bq")) is not None:
        raise SystemExit("Bq exists (written once)")
    mv = order_check(out, "Bq")
    stopped, lin = None, {}
    A = c3.attempts_of(c3.events_of(os.path.join(SRC, "A3", "iterates.jsonl")))
    for root in sorted(QUARTERS):
        t_end = ph.rnd(float(A[root]["t"]) + float(A[QUARTERS[root][0]]["dt"]))
        for arm in ("B0", "BR", "BM"):
            run = f"{arm}_A3_{root}"
            if stopped:
                continue
            try:
                _launch_child(out, run, deviation, log)
            except SystemExit as err:
                stopped = f"{run}: {err}"
                continue
            X = _load(out, _key(run)) or {}
            st_ = X.get("status") or arm_status(X.get("outcome"), stream_status(os.path.join(out, run), t_end))
            if st_ in ("invalid completion", "crash"):
                stopped = f"{run}: {st_}"
        arms_ = {}
        for arm in ("B0", "BR", "BM"):
            run = f"{arm}_A3_{root}"
            X = _load(out, _key(run))
            if X is not None and _load(out, _key(f"seal_{run}")) is not None and not verify_run(out, run)["pass_"]:
                raise SystemExit(f"{run}: its seal does not verify")
            st_ = None if X is None else (X.get("status") or arm_status(X.get("outcome"), stream_status(os.path.join(out, run), t_end)))
            arms_[arm] = dict(status=(st_ or "unrun (stage stopped)"), validity=bool(((X or {}).get("validity") or {}).get("pass_")))
        b0ok = arms_["B0"]["validity"]
        for arm in ("BR", "BM"):
            arms_[arm]["valid"] = bool(b0ok and arms_[arm]["validity"])
        lin[str(root)] = dict(arms=arms_, reading=lineage_reading(b0ok, arms_["BR"]["status"], arms_["BM"]["status"]))
    _save(out, _key("Bq"), dict(prereg=PREREG, lineages=lin, stopped=stopped, used_s=_used_s(out), manifest_check=mv, manifest_end=_exit(out, "Bq")))
    _seal_file(out, "seal_Bq", [os.path.join(out, _key("Bq") + ".json")])
    log(f"  stage B: {[(r_, x['reading']) for r_, x in lin.items()]}; stopped {stopped}")


def verify_run(out, run):
    sl = _load(out, _key(f"seal_{run}"))
    return c3.seal_verify(sl) if sl else dict(pass_=False, why=["no seal"], n=0)


def stage_R(out, log=print):
    """The readings, written once: P1, P2 from stage A; P3, P4 from stage B's valid arms; every consumed record's seal verified."""
    if _load(out, _key("R")) is not None:
        raise SystemExit("R exists (written once)")
    mv = order_check(out, "R")
    if not _verify(out, "seal_Bq")["pass_"]:
        raise SystemExit("R refuses: stage B's record does not verify")
    Ar, Bq = _load(out, _key("A")), _load(out, _key("Bq"))
    for root in sorted(QUARTERS):
        for arm in ("B0", "BR", "BM"):
            run = f"{arm}_A3_{root}"
            if _load(out, _key(run)) is not None and not verify_run(out, run)["pass_"]:
                raise SystemExit(f"R refuses: {run}'s seal does not verify")
    P = dict(Ar["predictions"])
    L_ = Bq["lineages"]
    P["P3"] = score("P3", dict(arms=[(L_[str(r_)]["arms"]["BM"]["status"], L_[str(r_)]["arms"]["BM"]["valid"]) for r_ in sorted(QUARTERS)]))
    P["P4"] = score("P4", dict(arms=[(L_[str(r_)]["arms"]["BR"]["status"], L_[str(r_)]["arms"]["BR"]["valid"]) for r_ in sorted(QUARTERS)]))
    _save(out, _key("R"), dict(prereg=PREREG, predictions=P, lineages={r_: x["reading"] for r_, x in L_.items()}, stopped=Bq.get("stopped"),
                               manifest_check=mv, manifest_end=_exit(out, "R")))
    log("  R: " + "; ".join(f"{k_} {x}" for k_, x in P.items()))


STAGES = dict(D=stage_D, B=stage_B, A=stage_A, child=stage_child, Bq=stage_Bq, R=stage_R, Aadd=stage_Aadd)


def main():
    import argparse
    ap = argparse.ArgumentParser(description="W4b-3d: M47's capture iteration at A3's full drywell (prereg " + PREREG + ")")
    ap.add_argument("--stage", required=True, choices=sorted(STAGES))
    ap.add_argument("--run", default=None)
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--battery-deviation", default=None)
    a_ = ap.parse_args()
    log = lambda m_: print(m_, flush=True)                          # noqa: E731
    if a_.stage == "child":
        if not a_.run:
            raise SystemExit("--stage child needs --run")
        return stage_child(a_.out, a_.run, deviation=a_.battery_deviation, log=log)
    if a_.stage in ("B", "Bq"):
        return STAGES[a_.stage](a_.out, deviation=a_.battery_deviation, log=log)
    return STAGES[a_.stage](a_.out, log=log)


if __name__ == "__main__":
    main()
