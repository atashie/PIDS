"""W4b-2g (prereg docs/plans/2026-11-19-W4b-2g-pond-wait-prereg.md, amended §10 and §11): the sump-pond wait -- M49, the host's m pieces
per coupled chunk on top of M47, in the refresh mode (each piece drains its own starting pond) or the restart mode (the coarse chunk's
drain held for every piece).

Arms (§10-2): G1 (one piece: the identity with W4b-2d's D80), R2 and R4 (restart controls), G2 and G4 (refresh treatments), all at
C_id's 80 coupled chunks with D80's settings. The references are W4b-2d's D80, D160 and D320 and W4b-2u's C_id, H and Q, read only.
Stages (§2, §10-8): B (the tests, the source closure frozen before the suites, the manifest), freeze (the eligible populations of
D80 - D160 and D80 - D320, §10-6), G1, its meter, I0, the gate (I1 on G1), R2, G2, R4 and G4 with their meters, E, S. Every stage
writes its JSON once.

    PARFLOW_DIR=~/parflow/install caffeinate -s -i ../../.venv/bin/python w4b2g.py --stage B
    ... --stage freeze ; --stage run --arm G1 ; --stage M --arm G1 ; --stage I0 ; --stage gate ; --stage run --arm R2 ; ... ; --stage E ; --stage S

§8-2 (post hoc, Arik's call, 2026-11-20): B2, E2 and S2 beside B, E and S -- A5's identity carry-aware and, for the refresh arms, Z4
without its coarse drain-law clause.

    ... --stage B2 ; --stage E2 ; --stage S2
"""
import argparse
import contextlib
import copy
import glob
import hashlib
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import w4b2d as d                                                  # noqa: E402

u, p, l2, z, h, v, i, fl, j, k = d.u, d.p, d.l2, d.z, d.h, d.v, d.i, d.fl, d.j, d.k

PREREG = "docs/plans/2026-11-19-W4b-2g-pond-wait-prereg.md"
REPO = d.REPO
OUT = os.path.expanduser("~/parflow-runs/w4b2g")
SRC_D = d.OUT                                                      # W4b-2d's archive: D80, D160, D320 (read only)
SRC_U = d.SRC_U                                                    # W4b-2u's: C_id, H, Q (read only)
ARMS = ("G1", "R2", "G2", "R4", "G4")
PIECES = dict(G1=1, R2=2, G2=2, R4=4, G4=4)
MODE = dict(G1="refresh", R2="restart", G2="refresh", R4="restart", G4="refresh")
CAP_MIN = dict(G1=180, R2=240, G2=240, R4=360, G4=360)            # §10-9: the per-arm hard deadlines [min]
ALLOW_NATIVE_MIN = 600                                             # §10-9: the cumulative native allowance [min]
M_DEADLINE_S = dict(G1=900.0, R2=900.0, G2=900.0, R4=1800.0, G4=1800.0)   # §10-9: M2's deadlines, outside the allowance
CHANGE = dict(G1="D80's settings, one piece (W4b-2g §10-2: the identity with W4b-2d's D80)",
              R2="D80's settings, two host pieces, the coarse drain held (the restart control)",
              G2="D80's settings, two host pieces, each draining its own starting pond (M49 refresh)",
              R4="D80's settings, four host pieces, the coarse drain held (the restart control)",
              G4="D80's settings, four host pieces, each draining its own starting pond (M49 refresh)")
PAIR = dict(G2="D160", G4="D320", R2="D160", R4="D320")            # §10-2, §10-6: the M47 arm of the nominal sump delay
TREAT, CONTROL = ("G2", "G4"), ("R2", "R4")
D_KINDS = d.D_KINDS
POPS = ("OBS",) + tuple(D_KINDS)
FLOOR = 20                                                         # §10-6: a population with fewer eligible items is unscored
RHO_SMALL, RHO_LARGE = 1.0 / 3.0, 2.0 / 3.0
P5_LIMIT = dict(G2=1.4, G4=2.2)
P6_OBS, P6_DENSE = 0.1, 0.2
RD_P = {"D160": dict(OBS=413, **{"V_F rows": 23760, "V_F totals": 1256, "depth rows": 26381, "depth means": 1375}),
        "D320": dict(OBS=505, **{"V_F rows": 29857, "V_F totals": 1535, "depth rows": 32224, "depth means": 1713})}   # §10-6, RD-P
STAGE_JSON = dict(B="W4b2g_B", freeze="W4b2g_freeze", I0="W4b2g_I0", gate="W4b2g_gate", E="W4b2g_E", S="W4b2g_summary",
                  B2="W4b2g_B2", E2="W4b2g_E2", S2="W4b2g_S2",                                    # §8-2
                  **{a_: f"W4b2g_{a_}" for a_ in ARMS}, **{f"launch_{a_}": f"W4b2g_{a_}_launch" for a_ in ARMS},
                  **{f"timer_{a_}": f"W4b2g_{a_}_timer" for a_ in ARMS})
TESTS = ("tests/test_w4b2g.py", "tests/test_w4b2g_coupler.py", "tests/test_w4b2g_host.py")
RUN_PATH = d.RUN_PATH + ("parflow/cases/w4b2g.py",)
UNSCORED = "unscored (insufficient eligible items)"


def _m_key(arm):
    return f"W4b2g_M2_{arm}"


def _finite(x):
    return d._finite(x)


# ==== the m-piece readers (§10-5) ==========================================================================================================
def run_len_g(fine, split, c, piece):
    """A native run's length: the coupled chunk's (split 1), or its piece's by the recursive halving (W4b-2u's _run_len at split 2)."""
    dt = float(fine[c]["dt"])
    if split == 1:
        return dt
    units = [u.y.units(dt)]
    for _ in range({2: 1, 4: 2}[int(split)]):
        units = [x for n_ in units for x in (n_ // 2, n_ - n_ // 2)]
    return u.ph.rnd(units[int(piece)] * u.ph.BASE)


def deck_gate_g(decks, *, fine, durs, ref_decks, booked, last, srcs, factor, fh, split):
    """W4b-2u's deck_gate_u (§3.2, §9-5), for m pieces (§10-5): the run's length by the recursive halving; a piece i >= 1 from its own
    evaluation's accepted piece i - 1; the first piece of chunk c from the booked last piece of chunk c - 1. Equal to deck_gate_u at one and
    two pieces (test G1)."""
    IC_T, IC_V, IC_F, IC_R, IC_ALL = u.IC_T, u.IC_V, u.IC_F, u.IC_R, u.IC_ALL
    STOP, DUMP, MS, IS, MN, TOLK, MAXFAIL, EVAP, DYN_U = u.STOP, u.DUMP, u.MS, u.IS, u.MN, u.TOLK, u.MAXFAIL, u.EVAP, u.DYN_U
    ph, y = u.ph, u.y
    why, bad = [], []
    decks, booked = dict(decks or {}), list(booked or [])
    ref0, ref1 = (ref_decks or {}).get(0), (ref_decks or {}).get(1)
    if ref0 is None or ref1 is None:
        return dict(pass_=False, why=["H32''s chunk-0 and chunk-1 decks are needed for the start schema"], bad=[], n_bad=0, n_decks=len(decks))
    idx = {}
    for n_, nm in enumerate(booked):
        p_ = u.native_name(nm)
        if p_ is None:
            return dict(pass_=False, why=[f"the booked name {nm!r} does not parse"], bad=[], n_bad=0, n_decks=len(decks))
        idx[(p_["chunk"], 0 if p_["piece"] is None else p_["piece"])] = n_
    acc = {}                                                        # (chunk, rej, piece) -> its accepted run (the last attempt written)
    for nm in decks:
        p_ = u.native_name(nm)
        if p_ is not None and p_["piece"] is not None:
            key, rank = (p_["chunk"], p_["rej"], p_["piece"]), (p_["rung"], p_["m"])
            if key not in acc or rank > acc[key][0]:
                acc[key] = (rank, nm)
    last_piece = int(split) - 1 if int(split) > 1 else 0
    for nm, db in sorted(decks.items()):
        p_ = u.native_name(nm)
        if p_ is None or (split == 1) != (p_["piece"] is None) or p_["chunk"] >= len(fine) or (p_["piece"] is not None and p_["piece"] >= split):
            bad.append(dict(name=nm, why="the name does not parse for this arm"))
            continue
        c, rej, pc, a_, m_ = p_["chunk"], p_["rej"], p_["piece"], p_["rung"], p_["m"]
        if a_ >= len(ph.LADDER) or m_ > ph.DUMP_RETRIES:
            bad.append(dict(name=nm, why=f"rung {a_} or dump retry {m_} outside the ladder"))
            continue
        par = int(fine[c]["parent"])
        rp = (ref_decks or {}).get(par)
        if rp is None:
            bad.append(dict(name=nm, why=f"no reference deck for parent {par}"))
            continue
        dt = run_len_g(fine, split, c, pc)
        cap = ph.rnd(float(durs[par]) * float(fh))
        pred, pred_dt = None, None
        if pc is not None and pc >= 1:                              # a piece i from its own evaluation's accepted piece i - 1
            pred = (acc.get((c, rej, pc - 1)) or (None, None))[1]
            pred_dt = run_len_g(fine, split, c, pc - 1)
        elif c >= 1:                                                # any evaluation of chunk c: from the booked end of chunk c - 1
            n_prev = idx.get((c - 1, last_piece))
            if n_prev is not None:
                pred = booked[n_prev]
                pp = u.native_name(pred)
                pred_dt = run_len_g(fine, split, pp["chunk"], pp["piece"])
        first = c == 0 and pc in (None, 0)
        if pred is None and not first:
            bad.append(dict(name=nm, why="its predecessor is not read"))
            continue
        if first:
            carry = dt / 5.0
        else:
            if pred not in last or not _finite(last[pred]):
                bad.append(dict(name=nm, why=f"the predecessor {pred}'s printed last step is not read"))
                continue
            carry = min(float(last[pred]), float(pred_dt))
        seed = y.seed_of(carry, dt, cap, a_, m_)
        src = u._src_name(c, rej, pc)
        ic_ref = ref0 if first else ref1
        ic_keys = {IC_T, IC_V} if first else {IC_T, IC_F, IC_R}
        ks = (set(rp) - set(IC_ALL) - set(EVAP)) | ic_keys | (set(EVAP) if src in (srcs or set()) else set())
        if set(db) != ks:
            bad.append(dict(name=nm, why=f"the key set differs: {sorted(set(db) ^ ks)[:6]}"))
            continue
        exp = {STOP: repr(dt), DUMP: repr(dt), MS: repr(cap), IS: repr(seed), MN: repr(ph.rnd(seed * 1e-3)), IC_T: ic_ref.get(IC_T)}
        if first:
            exp[IC_V] = ic_ref.get(IC_V)
        else:
            exp.update({IC_F: f"{pred}.out.press.00001.pfb", IC_R: ic_ref.get(IC_R)})
        if src in (srcs or set()):
            exp.update({EVAP[0]: src, EVAP[1]: "True", EVAP[2]: "True"})
        if MAXFAIL in db:
            exp[MAXFAIL] = str(ph.LADDER[a_].get("maxfail", ph.HostConfig.maxfail))
        wrong = [x for x, w_ in exp.items() if db.get(x) != w_]
        tol = k._tol_of(db)
        if tol is None or not k._close(tol, k.expected_tol(a_, factor)):
            wrong.append(TOLK)
        wrong += [x for x in sorted(set(db) - set(DYN_U)) if db.get(x) != rp.get(x)]
        if wrong:
            bad.append(dict(name=nm, why=f"{wrong} differ", got={x: db.get(x) for x in wrong}, expected={x: exp.get(x, rp.get(x)) for x in wrong}))
    if not decks:
        why.append("no decks")
    if bad:
        why.append(f"{len(bad)} decks fail (first {bad[0]})")
    return dict(pass_=not why, why=why, n_decks=len(decks), bad=bad[:20], n_bad=len(bad))


def aggregate_meters_g(rows, meters, m):
    """W4b-2u's _aggregate_meters (§8-1) for m pieces (§10-5): each coupled chunk's piece meters as one, by (chunk, piece) identity -- the
    per-step arrays concatenated in piece order (each piece's times offset by the earlier pieces' lengths), the closure maps summed. A chunk
    with a missing piece meter stays in place as None; a duplicate, out-of-order or missing piece row is refused."""
    if len(rows) != len(meters):
        raise ValueError(f"{len(rows)} piece rows against {len(meters)} piece meters")
    by, dts, order = {}, {}, []
    for r_, m_ in zip(rows, meters):
        c, p_ = int(r_["chunk"]), int(r_.get("piece", 0))
        if (c, p_) in by:
            raise ValueError(f"a duplicate piece ({c}, {p_})")
        if order and (c, p_) <= order[-1]:
            raise ValueError(f"piece ({c}, {p_}) out of order")
        by[(c, p_)], order = m_, order + [(c, p_)]
        dts[(c, p_)] = float(r_["dt"])
    chunks = sorted({c for c, _p in by})
    out = []
    for c in chunks:
        if any((c, q) not in by for q in range(m)):
            raise ValueError(f"chunk {c}: a missing piece row")
        ms = [by[(c, q)] for q in range(m)]
        if any(x is None for x in ms):
            out.append(None)
            continue
        offs = [sum(dts[(c, q)] for q in range(n_)) for n_ in range(m)]
        cm = np.asarray(ms[0]["cmap"], float)
        for x in ms[1:]:
            cm = cm + np.asarray(x["cmap"], float)
        out.append(dict(dt=np.concatenate([np.asarray(x["dt"], float) for x in ms]),
                        t=np.concatenate([np.asarray(ms[0]["t"], float)] + [np.asarray(x["t"], float) + offs[n_] for n_, x in enumerate(ms) if n_]),
                        cmap=cm, vface=np.concatenate([np.asarray(x["vface"], float) for x in ms]),
                        dom={kk: np.concatenate([np.asarray(x["dom"][kk], float) for x in ms]) for kk in ms[0]["dom"]},
                        cls={kk: np.concatenate([np.asarray(x["cls"][kk], float) for x in ms]) for kk in ms[0]["cls"]}))
    if chunks and chunks != list(range(chunks[0], chunks[0] + len(chunks))):
        raise ValueError("a missing piece row: the chunks are not contiguous")
    return out


ADD = ("net_top_in", "source_in", "dS", "dPond", "overland_out", "resid", "source_booked", "deviation_in", "dS_ss", "resid_ss", "over_total",
       "dS_sump_soil")                                             # the host's additive row terms (M45's _M45_ADD)


def piece_checks(rows, piece_rows, m, mode, m49):
    """I1's piece checks (§10-3, §10-5, §11-1): every coupled chunk has its m piece rows in order (chunk, piece 0..m-1), each name a piece
    of that chunk; each row's additive terms equal its pieces' sums; one per-piece record per chunk in the registered mode with m pieces;
    refresh: every piece's drain within its request and (drain + spill) d_i within its starting pond; restart: every piece's top equal to the
    first's and the held drain over the chunk within the chunk-start pond."""
    why = []
    if len(piece_rows) != m * len(rows):
        why.append(f"{len(piece_rows)} piece rows for {len(rows)} chunks of {m} pieces")
    else:
        for c, r_ in enumerate(rows):
            ps = piece_rows[c * m:(c + 1) * m]
            if [int(x.get("chunk", -1)) for x in ps] != [c] * m or [int(x.get("piece", -1)) for x in ps] != list(range(m)):
                why.append(f"chunk {c}: the pieces are not 0..{m - 1} in order")
                continue
            for x in ps:
                nn = u.native_name(x.get("name"))
                if nn is None or nn["chunk"] != int(r_.get("chunk", c)) or nn["piece"] != int(x["piece"]):
                    why.append(f"chunk {c}: the piece name {x.get('name')!r} is not of this chunk and piece")
            for f_ in ADD:
                tot = sum(float(x[f_]) for x in ps)
                if abs(float(r_[f_]) - tot) > 1e-12 * max(1.0, abs(tot)) + 1e-15:
                    why.append(f"chunk {c}: {f_} {r_[f_]!r} against the pieces' {tot!r}")
    if m49 is None or len(m49) != len(rows):
        why.append(f"{0 if m49 is None else len(m49)} per-piece records for {len(rows)} chunks")
    else:
        cells0 = None
        close = lambda a_, b_: abs(a_ - b_) <= 1e-12 * max(1.0, abs(a_), abs(b_)) + 1e-15     # noqa: E731
        for c, rec in enumerate(m49):
            if not rec or rec.get("mode") != mode or int(rec.get("m", -1)) != m or len(rec.get("pieces") or []) != m:
                why.append(f"chunk {c}: the per-piece record is not {mode} with {m} pieces")
                continue
            pcs = rec["pieces"]
            cells = rec.get("cells") or []
            ncell = len(cells)
            if cells0 is None:
                cells0 = cells
            if not cells or cells != cells0:                      # Codex's landed review, finding 3: the same sump cells in every chunk
                why.append(f"chunk {c}: the record's cells {cells[:2]!r} are empty or differ from chunk 0's")
                continue
            keys = ("W_start_m", "request_m_d", "drain_m_d", "spill_m_d", "pos_m_d", "top_m_d")
            if any(len(pc.get(kk) or []) != ncell for pc in pcs for kk in keys):
                why.append(f"chunk {c}: a per-piece array does not cover the record's {ncell} cells")
                continue
            sc = rec.get("scale")
            cap = rec.get("cap_m_d")
            for n_ in range(ncell):
                for q, pc in enumerate(pcs):                      # finding 3: the law, not only its bounds (both modes)
                    dr, sp, rq, ps, tp = (pc[kk][n_] for kk in ("drain_m_d", "spill_m_d", "request_m_d", "pos_m_d", "top_m_d"))
                    if not all(_finite(x) for x in (dr, sp, rq, ps, tp)) or not _finite(sc):
                        why.append(f"chunk {c} piece {q}: a missing or nonfinite book")
                    elif not close(dr, sc * rq) or not close(tp, ps - dr - sp):
                        why.append(f"chunk {c} piece {q}: the drain {dr!r} is not scale x request or the top {tp!r} not pos - drain - spill")
                    elif cap is not None and not (_finite(cap[n_]) and rq <= cap[n_] * (1 + 1e-12) + 1e-15):
                        why.append(f"chunk {c} piece {q}: the request {rq!r} exceeds the exported cap {cap[n_]!r}")
                if mode == "refresh":
                    for q, pc in enumerate(pcs):
                        W, dr, sp, rq, dd = pc["W_start_m"][n_], pc["drain_m_d"][n_], pc["spill_m_d"][n_], pc["request_m_d"][n_], pc["d"]
                        if W is None or not (_finite(W) and _finite(dr) and _finite(sp)):
                            why.append(f"chunk {c} piece {q}: a missing or nonfinite book")
                        elif (dr + sp) * dd > W * (1 + 1e-12) + 1e-15 or dr > rq * (1 + 1e-12) + 1e-15:
                            why.append(f"chunk {c} piece {q}: the withdrawal {(dr + sp) * dd!r} exceeds its starting pond {W!r} or its request")
                        elif cap is not None and not close(rq, min(W / dd, cap[n_])):
                            why.append(f"chunk {c} piece {q}: the request {rq!r} is not min(W / d, cap)")
                else:
                    if any(pc["top_m_d"][n_] != pcs[0]["top_m_d"][n_] for pc in pcs):
                        why.append(f"chunk {c}: the restart mode's tops are not held at cell {n_}")
                    W0 = pcs[0]["W_start_m"][n_]
                    tot = sum(pc["drain_m_d"][n_] * pc["d"] for pc in pcs)
                    if W0 is None or tot > W0 * (1 + 1e-12) + 1e-15:
                        why.append(f"chunk {c}: the held drain {tot!r} exceeds the chunk-start pond {W0!r} at cell {n_}")
    return dict(pass_=not why, why=why[:20], n_why=len(why))


# ==== I2, signed progress over frozen populations (§10-6) =====================================================================================
def _pop_sha(idx, eligible):
    blob = json.dumps(sorted([json.dumps(z.canon(list(kk)), sort_keys=True), repr(idx[kk][1])] for kk in eligible), sort_keys=True)
    return hashlib.sha256(blob.encode()).hexdigest()


def _eligible(idx):
    return sorted((kk for kk, (d_, b_) in idx.items() if abs(d_) > b_), key=lambda x: json.dumps(z.canon(list(x)), sort_keys=True))


def freeze_obs(rows_base):
    ix, why = d.obs_index(rows_base)
    if why:
        raise ValueError(f"the baseline's rows are not readable: {why[:3]}")
    el = _eligible(ix)
    return dict(n=len(el), sha256=_pop_sha(ix, el))


def freeze_dense(vals_base):
    ix, why = d.dense_index(vals_base)
    if why:
        raise ValueError(f"the baseline's dense values are not readable: {why[:3]}")
    out = {}
    for kd in D_KINDS:
        el = _eligible(ix[kd])
        out[kd] = dict(n=len(el), sha256=_pop_sha(ix[kd], el))
    return out


def label_of(rho):
    return "small residual distance" if rho <= RHO_SMALL else ("large residual distance" if rho >= RHO_LARGE else "intermediate residual distance")


def _progress(iB, iG, frozen):
    """The registered statistic on one population (§10-6): the eligible items have |D80 - Y| > b; s = (D80 - G) / (D80 - Y) = 1 - (G - Y) /
    (D80 - Y); rho = the median of |1 - s| = |G - Y| / |D80 - Y|."""
    if set(iB) != set(iG):
        return dict(state="unread", why=[f"the key sets differ ({len(set(iB) ^ set(iG))} keys)"])
    sb = d.same_budgets(iB, iG)
    if sb:
        return dict(state="unread", why=sb)
    el = _eligible(iB)
    if frozen is not None and (len(el) != frozen.get("n") or _pop_sha(iB, el) != frozen.get("sha256")):
        return dict(state="unread", why=[f"the eligible set ({len(el)}) is not the frozen one ({frozen.get('n')})"])
    full_over = [abs(iG[kk][0]) / iG[kk][1] for kk in iG]
    rep = dict(max_full=(max(full_over) if full_over else None), n_above_full=sum(1 for x in full_over if x > 1.0), n_full=len(iG))
    if len(el) < FLOOR:
        return dict(state=UNSCORED, n=len(el), **rep)
    ratio = np.array([abs(iG[kk][0]) / abs(iB[kk][0]) for kk in el])
    s_ = np.array([1.0 - iG[kk][0] / iB[kk][0] for kk in el])
    over_el = [abs(iG[kk][0]) / iG[kk][1] for kk in el]
    rho = float(np.median(ratio))
    return dict(state="read", rho=rho, label=label_of(rho), n=len(el), share_wrong=float(np.mean(s_ < 0.0)), share_overshoot=float(np.mean(s_ > 1.0)),
                s_quantiles={str(q): float(np.quantile(s_, q)) for q in (0.1, 0.25, 0.5, 0.75, 0.9)}, max_eligible=float(max(over_el)),
                n_above_eligible=sum(1 for x in over_el if x > 1.0), **rep)


def i2_obs(rows_base, rows_G, frozen=None):
    iB, wB = d.obs_index(rows_base)
    iG, wG = d.obs_index(rows_G)
    if wB or wG:
        return dict(state="unread", why=([f"D80 - Y: {x}" for x in wB] + [f"G - Y: {x}" for x in wG])[:5])
    return _progress(iB, iG, frozen)


def i2_dense(vals_base, vals_G, frozen=None):
    iB, wB = d.dense_index(vals_base)
    iG, wG = d.dense_index(vals_G)
    out = {}
    for kd in D_KINDS:
        if wB or wG:
            out[kd] = dict(state="unread", why=(wB + wG)[:3])
            continue
        out[kd] = _progress(iB[kd], iG[kd], None if frozen is None else frozen.get(kd))
    return out


# ==== I0's meter part (§11-3) =================================================================================================================
def meter_identity_g(Mg, Md, npz_g, npz_d):
    """§11-3: G1's M2 against D80's M -- G1's no-solve check present with zero converted terminal steps (n == 0, all_ok), then the
    no_solve field exempt and every other record field and meter array equal (W4b-2d's id_meter, its exemptions)."""
    ns = (Mg or {}).get("no_solve")
    if not isinstance(ns, dict) or ns.get("n") != 0 or ns.get("all_ok") is not True:
        return dict(pass_=False, why=[f"G1's no-solve record is not zero-use: {ns!r}"[:200]])
    g_ = {kk: w_ for kk, w_ in (Mg or {}).items() if kk != "no_solve"}
    r_ = d.id_meter(g_, Md, npz_g, npz_d)
    return dict(r_, no_solve=ns)


# ==== the decision and the predictions (§3, §10-7, §11-5) ===================================================================================
def decision_g(I0, I1, i2):
    """'not read' if I0 or any arm's I1 fails or is unread, or a G arm's I2 reading is unread; else the labels per G arm and population,
    the row 'unscored (insufficient eligible items) ...' when a population is unscored, else 'read'."""
    labels = {a_: {pop: ((i2.get(a_) or {}).get(pop) or {}).get("label") or ((i2.get(a_) or {}).get(pop) or {}).get("state")
                   for pop in POPS} for a_ in TREAT}
    if I0 != "pass" or any((I1 or {}).get(a_) != "pass" for a_ in ARMS):
        return dict(row="not read", labels=labels, why=["I0 or I1"])
    sts = [((i2.get(a_) or {}).get(pop) or {}).get("state") for a_ in TREAT for pop in POPS]
    if any(s_ not in ("read", UNSCORED) for s_ in sts):
        return dict(row="not read", labels=labels, why=["an I2 reading unread"])
    if any(s_ == UNSCORED for s_ in sts):
        return dict(row=f"{UNSCORED} in part", labels=labels, why=[])
    return dict(row="read", labels=labels, why=[])


def _tri(x):
    return None if x not in ("pass", "fail") else x == "pass"


def score_g(ev):
    """§11-5's table: each prediction hit / miss / unscored from its own dependencies."""
    sc = lambda ok: "unscored" if ok is None else ("hit" if ok else "miss")             # noqa: E731
    I0, I1, fl_ = ev.get("I0"), ev.get("I1") or {}, ev.get("flags") or {}
    p1 = True if I0 == "pass" else (False if I0 == "fail" and ev.get("I0_parts_read") else None)
    if any(I1.get(a_) == "fail" for a_ in ARMS) or any((fl_.get(a_) or 0) > 0 for a_ in ARMS if fl_.get(a_) is not None):
        p2 = False
    elif all(I1.get(a_) == "pass" for a_ in ARMS) and all(fl_.get(a_) == 0 for a_ in ARMS):
        p2 = True
    else:
        p2 = None

    def p34(arm):
        pre = I0 == "pass" and I1.get("G1") == "pass" and I1.get(arm) == "pass"
        o_ = (((ev.get("i2") or {}).get(arm) or {}).get("OBS") or {})
        if not pre or o_.get("state") != "read" or not _finite(o_.get("rho")):
            return None
        return float(o_["rho"]) <= RHO_SMALL
    tm = ev.get("timing") or {}

    def ok_t(a_):
        x = tm.get(a_) or {}
        return bool(x.get("complete") and x.get("ac") and _finite(x.get("wall_s")) and float(x["wall_s"]) > 0)
    if all(ok_t(a_) for a_ in ("G1", "G2", "G4")):
        p5 = all(float(tm[a_]["wall_s"]) / float(tm["G1"]["wall_s"]) <= P5_LIMIT[a_] for a_ in ("G2", "G4"))
    else:
        p5 = None
    p6 = None
    pre6 = all(I1.get(a_) == "pass" for a_ in ("G1", "R2", "R4"))
    rd = ev.get("p6") or {}
    reads = [rd.get(m_) or {} for m_ in (2, 4)]
    if pre6:
        exceed = any(x.get("state") == "read" and (float(x["obs_max"]) > P6_OBS or float(x["dense_max"]) > P6_DENSE) for x in reads)
        if exceed:
            p6 = False
        elif all(x.get("state") == "read" for x in reads):
            p6 = True
    return dict(P1=sc(p1), P2=sc(p2), P3=sc(p34("G4")), P4=sc(p34("G2")), P5=sc(p5), P6=sc(p6))


def deadline_for(arm, used_s):
    """§10-9: the launch's hard deadline -- the smaller of the arm's cap and the native allowance left."""
    return min(CAP_MIN[arm] * 60.0, ALLOW_NATIVE_MIN * 60.0 - float(used_s))


# ==== the arm adapters (§10-5): W4b-2u's tables and readers for this package's arms =============================================================
def _deck_part_g(out, arm, recs, durs):
    """W4b-2u's _deck_part (its general branch) for a pieced arm: deck_gate_g with the arm's pieces."""
    wd, ref_dir = os.path.join(out, arm), os.path.join(u.SRC_K, u.TWIN)
    try:
        decks = u._decks_of(wd)
        _zr, rrows = u.q._ledger_rows(ref_dir)
        refs = {int(r_["chunk"]): u.pf_logs.read_pfidb(os.path.join(ref_dir, f"{r_['name']}.pfidb")) for r_ in rrows}
        last = {nm: u.pf_logs.last_dt(os.path.join(wd, f"{nm}.out.log"), default=float("nan")) for nm in decks}
        srcs = {f_ for f_ in os.listdir(wd) if f_.startswith("src") and f_.endswith(".pfb")}
        return deck_gate_g(decks, fine=u.fine_schedule(durs, u.SPLIT[arm]), durs=durs, ref_decks=refs, booked=[r_.get("name") for r_ in recs],
                           last=last, srcs=srcs, factor=u.TOL[arm], fh=u.FH[arm], split=PIECES[arm])
    except (OSError, ValueError, IndexError, KeyError) as err:
        return dict(pass_=False, why=[f"the decks are not read: {err!r}"], n_decks=0, bad=[], n_bad=0)


@contextlib.contextmanager
def as_g(prereg=False):
    """W4b-2u's module tables with this package's arms registered under C_id's settings (D80's reference: every arm keeps D80's settings
    apart from the pieces), its stage and meter names (W4b2g_*), the pieced arms' booked native runs from their piece rows (W4b-2u reads
    R_h's so; R_h's tables equal C_id's), their decks through deck_gate_g, W4b-2u's clock reading kept from raising; with `prereg`, this
    package's prereg and extra keywords (native_handoff 'same'; drain_pieces and drain_mode with several pieces). Restored in place."""
    tabs = [getattr(u, nm) for nm in d._U_TABLES + ("STAGE_JSON", "CAP_MIN", "CHANGE", "ALLOWED_REC", "ALLOWED_CALL")] + [l2.M_ARM]
    prior = [{a_: tb[a_] for a_ in ARMS if a_ in tb} for tb in tabs]
    fns = {nm: getattr(u, nm) for nm in ("_m_key", "_m2_key", "_extra_kw", "PREREG", "booked_native", "_deck_part", "clock_reading_u")}
    try:
        for a_ in ARMS:
            for nm in d._U_TABLES:
                tb = getattr(u, nm)
                if "Cid" in tb:
                    tb[a_] = copy.deepcopy(tb["Cid"])
            u.STAGE_JSON[a_] = STAGE_JSON[a_]
            u.CAP_MIN[a_] = CAP_MIN[a_]
            u.CHANGE[a_] = CHANGE[a_]
            u.ALLOWED_REC[a_] = set(u.ALLOWED_REC["Cid"])
            u.ALLOWED_CALL[a_] = set(u.ALLOWED_CALL["Cid"])
            l2.M_ARM[a_] = 1
        u._m_key = lambda a_: f"W4b2g_M_{a_}" if a_ in ARMS else fns["_m_key"](a_)
        u._m2_key = lambda a_: f"W4b2g_M2_{a_}" if a_ in ARMS else fns["_m2_key"](a_)
        u.booked_native = lambda wd, arm, durs: fns["booked_native"](wd, "Rh" if PIECES.get(arm, 1) > 1 else arm, durs)
        u._deck_part = lambda out_, arm, recs, durs: (_deck_part_g(out_, arm, recs, durs) if PIECES.get(arm, 1) > 1
                                                      else fns["_deck_part"](out_, arm, recs, durs))

        def clock(*a, **kw):
            try:
                return fns["clock_reading_u"](*a, **kw)
            except Exception as err:                               # noqa: BLE001 -- the clock label is an audit, not a gate
                return dict(label="unread", error=repr(err))
        u.clock_reading_u = clock
        if prereg:
            u.PREREG = PREREG

            def extra(rec):
                ex = fns["_extra_kw"](rec)
                ex["native_handoff"] = "same"
                if int(rec.get("drain_pieces") or 1) > 1:
                    ex.update(drain_pieces=int(rec["drain_pieces"]), drain_mode=rec["drain_mode"])
                return ex
            u._extra_kw = extra
        yield u
    finally:
        for tb, pr in zip(tabs, prior):
            for a_ in ARMS:
                tb.pop(a_, None)
            tb.update(pr)
        for nm, f_ in fns.items():
            setattr(u, nm, f_)


def arm_record(arm):
    """§2, §10-2: W4b-2d's D80 record with this arm's names, prereg, change and cap; with several pieces the host's restart_split and M49's
    drain_pieces and drain_mode."""
    rec = d.arm_record("D80")
    rec.update(prereg=PREREG, tag=arm, arm=arm, change=CHANGE[arm], cap_min=CAP_MIN[arm])
    if PIECES[arm] > 1:
        rec.update(restart_split=PIECES[arm], drain_pieces=PIECES[arm], drain_mode=MODE[arm])
    return rec


def _arm_run(out, arm, log=print):
    rec = arm_record(arm)
    with as_g(prereg=True):
        saved = u._arm_record
        u._arm_record = lambda _a: copy.deepcopy(rec)
        try:
            return u._arm_run(out, arm, log)
        finally:
            u._arm_record = saved


def capture_call(arm):
    """The run_coupled call a launch of `arm` makes (nothing runs)."""
    got = {}

    def fake(*a, **kw):
        got["call"] = z.call_record(a, kw)
        raise z.Captured()
    saved = j.w.run_coupled
    j.w.run_coupled = fake
    try:
        with __import__("tempfile").TemporaryDirectory() as td:
            try:
                _arm_run(td, arm, log=lambda *_a, **_k: None)
            except z.Captured:
                pass
    finally:
        j.w.run_coupled = saved
    if "call" not in got:
        raise RuntimeError(f"{arm}: no run_coupled call was made")
    return got["call"]


def call_gate(arm, call, ref_call):
    """§2: the arm's call equals D80's apart from the run directory, the stream header's prereg, arm and change, the soft wall cap (the arm's
    cap) and, with several pieces, host_restart_split, drain_pieces and drain_mode -- each with its registered value."""
    m_ = PIECES[arm]
    allowed = d.ALLOWED_DIFF | {"kw.wall_cap_s"} | ({"kw.host_restart_split", "kw.drain_pieces", "kw.drain_mode"} if m_ > 1 else set())
    d_ = z.call_diff(ref_call, call)
    why = [f"the call differs from D80's outside the allowlist: {x}" for x in d_ if x not in allowed]
    fl_ = z._flat_call(call)
    exp = {"args.3": arm, "kw.log_header.prereg": PREREG, "kw.log_header.arm": arm, "kw.log_header.change": CHANGE[arm],
           "kw.wall_cap_s": CAP_MIN[arm] * 60.0, "kw.native_handoff": "same"}
    if m_ > 1:
        exp.update({"kw.host_restart_split": m_, "kw.drain_pieces": m_, "kw.drain_mode": MODE[arm]})
    else:
        why += [f"a one-piece arm passes {x}" for x in ("kw.drain_pieces", "kw.drain_mode", "kw.host_restart_split") if x in fl_]
    for p_, v_ in exp.items():
        if fl_.get(p_) != json.dumps(z.canon(v_), sort_keys=True):
            why.append(f"{p_} is not the registered value")
    return dict(pass_=not why, why=why, diff=d_, sha=z.call_sha(call), ref_sha=z.call_sha(ref_call))


def part_g(out, arm):
    """One run's evidence through W4b-2u's _part_u under this package's adapters."""
    with as_g():
        return u._part_u(out, arm)


def config_g(out):
    cfg = p.config()
    with as_g():
        meters = dict(cfg["meters"], **{a_: os.path.basename(u._meter_npz(out, a_)) for a_ in ARMS})
    return dict(cfg, meters=meters, nsub=dict(cfg["nsub"], **{a_: cfg["nsub"]["Cid"] for a_ in ARMS}))


def _load(out, key):
    return fl._load_json(out, key)


def evidence_g(out, arm, cfg=None, P=None):
    """I1 (§3, §10-3, §10-5): W4b-2d's D4 manifest for one arm, and with several pieces the piece checks."""
    cfg = cfg or config_g(out)
    X = _load(out, STAGE_JSON[arm]) or {}
    wd = os.path.join(out, arm)
    ev = dict(arm=arm, handoff="same", reached_t_b=X.get("reached_t_b"), stopped=X.get("stopped", "missing"), M43=(X.get("M43") or {}).get("pass_"))
    zp = os.path.join(wd, "coupled.npz")
    if not os.path.exists(zp):
        ev.update(n_flagged=None, stream=dict(pass_=False, why=["no run"]), Z=dict(pass_=False, why=["no run"]), V=None, books=None,
                  d4=dict(pass_=False, failing=["no run"], items={}))
        return ev
    zz = np.load(zp, allow_pickle=True)
    Z = {kk: zz[kk] for kk in zz.files}
    n = len(np.asarray(Z["times"])) - 1
    ev["n_flagged"] = int(np.asarray(Z["fb_flag"], bool)[1:].sum())
    ev["fb_iters_max"] = int(np.asarray(Z["fb_iters"], int)[1:].max()) if n else None
    ev["stream"] = d.stream_check(os.path.join(wd, "iterates.jsonl"), n)
    P = P if P is not None else part_g(out, arm)
    try:
        with as_g():
            A = l2.load_arm(wd, arm, cfg)
            A["extras"] = p.load_extras(A, cfg, out, E={arm: list((P.get("P") or {}).get("items") or [])})
            ev["Z"] = d.gates_arm(A, cfg, out, "same")
    except Exception as err:                                       # noqa: BLE001 -- recorded: Z unread, I1 fails
        ev["Z"] = dict(pass_=False, why=[f"not read: {err!r}"])
    ev["V"] = bool(P["V"][0])
    ev["V_why"] = list(P["V"][1])
    ev["books"] = d.m47_books(Z, json.loads(str(Z["coupler_ledger"])))
    d4 = d.d4_arm(ev)
    if PIECES[arm] > 1:
        try:
            ev["pieces"] = piece_checks(json.loads(str(Z["rows"])), json.loads(str(Z["piece_rows"])), PIECES[arm], MODE[arm],
                                        json.loads(str(Z["m49_pieces"])))
        except (KeyError, ValueError) as err:
            ev["pieces"] = dict(pass_=False, why=[f"not read: {err!r}"])
        d4 = dict(d4, items=dict(d4["items"], pieces=ev["pieces"]["pass_"]))
        d4["failing"] = [kk for kk, ok in d4["items"].items() if not ok]
        d4["pass_"] = not d4["failing"]
    ev["d4"] = d4
    return ev


def i0_identity(out):
    """I0 (§3, §10-7, §11-3): G1 against W4b-2d's D80 -- W4b-2d's D0 parts with D80 as the reference, the meter part by §11-3."""
    dn, dr = os.path.join(out, "G1"), os.path.join(SRC_D, "D80")
    g_ = {}
    for nm, fn in (("records", lambda: v._id_records(dn, dr)), ("series", lambda: d.id_series_exact(dn, dr)),
                   ("checkpoints", lambda: i._id_checkpoints_same(dn, dr)), ("natives", lambda: v._id_natives(dn, dr)),
                   ("logs", lambda: u._id_logs(dn, dr)), ("stream", lambda: u._id_stream(dn, dr)),
                   ("arm_record", lambda: d.id_record(_load(out, STAGE_JSON["G1"]), fl._load_json(SRC_D, "W4b2d_D80"))),
                   ("meter", lambda: meter_identity_g(_load(out, _m_key("G1")), fl._load_json(SRC_D, "W4b2d_M_D80"),
                                                      os.path.join(out, "M2_G1_meter.npz"), os.path.join(SRC_D, "M_D80_meter.npz"))),
                   ("items", lambda: d.id_items(part_g(out, "G1"), d.part_d(SRC_D, "D80"), "G1", "D80"))):
        try:
            g_[nm] = fn()
        except Exception as err:                                   # noqa: BLE001 -- recorded: the part is unread
            g_[nm] = dict(pass_=False, error=repr(err))
    read = all("error" not in x for x in g_.values())
    why = [kk for kk, x in g_.items() if not x.get("pass_")]
    return dict(state=("pass" if not why else ("fail" if read else "unread")), parts=g_, failing=why, parts_read=read)


def freeze_populations():
    """§10-6: the eligible sets of D80 - D160 and D80 - D320 (W4b-2d's archive, its readers), their keys and budgets by sha256, per population."""
    parts = {a_: d.part_d(SRC_D, a_) for a_ in ("D80", "D160", "D320")}
    with d.as_u():
        C = {y_: u._compare(parts, "D80", y_, 1.0, "same") for y_ in ("D160", "D320")}
    out = {}
    for y_, c_ in C.items():
        if not d._readable(c_):
            raise RuntimeError(f"D80 - {y_} is not readable")
        out[y_] = dict(OBS=freeze_obs(c_["rows"]), **freeze_dense(c_["dense_values"]))
    return out


def order_check(out, arm):
    """§10-8: G1 first; R2 after I0 and I1(G1) pass; G2 after R2's meter; R4 after G2's; G4 after R4's. The allowance is checked apart."""
    prev = dict(G2="R2", R4="G2", G4="R4")
    if arm == "R2":
        a_, b_ = _load(out, STAGE_JSON["I0"]), _load(out, STAGE_JSON["gate"])
        if (a_ or {}).get("state") != "pass" or (b_ or {}).get("I1_G1") != "pass":
            raise SystemExit("I0 and I1(G1) have not both passed: R2 does not run (§10-8)")
    elif arm in prev:
        if _load(out, _m_key(prev[arm])) is None:
            raise SystemExit(f"{prev[arm]}'s meter has not run: {arm} does not run (one at a time, §10-8)")
    used = sum(float(((_load(out, STAGE_JSON[f"launch_{a_}"]) or {}).get("child") or {}).get("wall_s") or 0.0) for a_ in ARMS)
    if deadline_for(arm, used) <= 0.0:
        raise SystemExit(f"the native allowance of {ALLOW_NATIVE_MIN} min is used ({used / 60:.0f} min): {arm} does not run (§10-9)")
    return dict(native_used_s=used, deadline_s=deadline_for(arm, used))


# ==== the binding (§10-9): the source closure frozen before B's suites, the comparators, the executable ===========================================
def provenance():
    p_ = u.provenance()
    p_["driver_sha256"] = z._sha_file(os.path.abspath(__file__))
    p_["run_path_status"] = [x for x in h._git("status", "--porcelain", "--", *RUN_PATH).splitlines() if x.strip()]
    p_["exe_libs"] = d.exe_libs()
    return p_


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
    fs |= set(_test_helpers())                                    # Codex's landed review, finding 5
    fs.add(os.path.realpath(os.path.join(REPO, PREREG)))
    return sorted(fs)


def _test_helpers():
    """The network/tests modules that the package's test files import, transitively (Codex's landed review, finding 5)."""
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


def comparator_files():
    """W4b-2d's D80, D160 and D320 (their run and meter directories, meters and records) and W4b-2d's own comparators (W4b-2u's C_id, H
    and Q; the twin-side reads)."""
    fs = set(d.comparator_files())
    for d_ in ("D80", "D160", "D320", "M_D80", "M_D160", "M2_D320"):
        for dp, _dn, fn in os.walk(os.path.join(SRC_D, d_)):
            fs |= {os.path.join(dp, f_) for f_ in fn if os.path.isfile(os.path.join(dp, f_)) and not os.path.islink(os.path.join(dp, f_))}
    for pat in ("W4b2d_*.json", "M_D80_meter.npz", "M_D160_meter.npz", "M2_D320_meter.npz"):
        fs |= set(glob.glob(os.path.join(SRC_D, pat)))
    return sorted(os.path.realpath(p_) for p_ in fs)


def _config_sha():
    return hashlib.sha256(json.dumps(z.canon({a_: arm_record(a_) for a_ in ARMS}), sort_keys=True).encode()).hexdigest()


def own_archive_files(out):
    """§8-2: this package's own archive as E read it (the arms' run and meter directories, their meters and records), bound at B2."""
    fs = set()
    for a_ in ARMS:
        for d_ in (a_, f"M2_{a_}"):
            for dp, _dn, fn in os.walk(os.path.join(out, d_)):
                fs |= {os.path.join(dp, f_) for f_ in fn if os.path.isfile(os.path.join(dp, f_)) and not os.path.islink(os.path.join(dp, f_))}
    for pat in ("W4b2g_*.json", "M2_*_meter.npz"):
        fs |= set(glob.glob(os.path.join(out, pat)))
    return sorted(os.path.realpath(p_) for p_ in fs)


def build_manifest(source_hashes, extra=()):
    cmp_ = sorted(set(comparator_files()) | set(extra))           # §8-2: B2 adds this package's own archive
    en = z.exe_now()
    libs = d.exe_libs()
    why = []
    if libs.get("error") or any(x is None for x in (libs.get("libs") or {}).values()):
        why.append(f"the executable's libraries are not all hashed: {libs.get('error')}")
    return dict(pass_=not why, why=why, source=dict(source_hashes), comparators=z.hash_files(cmp_), exe=dict(ref=en, now=en), exe_libs=libs,
                config=dict(sha256=_config_sha(), records={a_: arm_record(a_) for a_ in ARMS}), n_source=len(source_hashes), n_comparators=len(cmp_))


def manifest_verify(Mf):
    allp = dict(Mf.get("source") or {})
    allp.update(Mf.get("comparators") or {})
    missing = sorted(p_ for p_ in allp if not os.path.isfile(p_))
    now = z.hash_files([p_ for p_ in allp if p_ not in missing])
    changed = sorted(p_ for p_, s_ in now.items() if s_ != allp[p_])
    en = z.exe_now()
    ew = [kk for kk in z.EXE_KEYS if en.get(kk) != ((Mf.get("exe") or {}).get("ref") or {}).get(kk)]
    lw = [] if d.exe_libs() == Mf.get("exe_libs") else ["the executable's libraries differ"]
    cw = [] if _config_sha() == (Mf.get("config") or {}).get("sha256") else ["the arms' records differ"]
    why = (["the manifest is empty"] if not allp else []) + ([f"{len(changed)} files changed (first {changed[0]})"] if changed else []) + \
        ([f"{len(missing)} files missing (first {missing[0]})"] if missing else []) + ([f"the executable differs: {ew}"] if ew else []) + lw + cw
    return dict(pass_=not why, why=why, changed=changed[:20], missing=missing[:20], n=len(allp), at=time.strftime("%Y-%m-%dT%H:%M:%S"))


def _save(out, key, rec):
    if os.path.exists(os.path.join(out, key + ".json")):
        raise SystemExit(f"{key}.json exists (immutable): the stage is not re-run")
    os.makedirs(out, exist_ok=True)
    j._save(out, key, rec)


def _refuse(out, key):
    if os.path.exists(os.path.join(out, key + ".json")):
        raise SystemExit(f"{key}.json exists (immutable): the stage is not re-run")


def b_key(out):
    """§8-2: the binding is B2's once B2 exists (a failed B2 refuses; B does not stand in for it)."""
    return "B2" if os.path.exists(os.path.join(out, STAGE_JSON["B2"] + ".json")) else "B"


def b_passed(out):
    key = b_key(out)
    B = _load(out, STAGE_JSON[key])
    if B is None or not B.get("all_pass"):
        raise SystemExit(f"{key} has not passed: nothing runs (§2, §8-2)")
    return B


def require_manifest(out, stage):
    B = b_passed(out)
    Mf = B.get("manifest")
    if not Mf:
        raise SystemExit(f"{stage} refuses: B recorded no manifest")
    v_ = manifest_verify(Mf)
    if not v_["pass_"]:
        raise SystemExit(f"{stage} refuses: the manifest frozen at B does not verify: {v_['why'][:3]}")
    b_, p_ = B.get("provenance") or {}, provenance()
    for kk in ("git_head", "run_path_status", "driver_sha256"):
        if b_.get(kk) != p_.get(kk):
            raise SystemExit(f"{stage} refuses: {kk} differs from B's record: B {b_.get(kk)}, now {p_.get(kk)}")
    return dict(pass_=True, n=v_["n"], at=v_["at"])


def _end_check(out):
    try:
        return manifest_verify(b_passed(out)["manifest"])
    except SystemExit as err:
        return dict(pass_=False, why=[str(err)])


# ==== the stages ==================================================================================================================================
def stage_B(out, deviation=None, log=print, key="B"):
    """The package's test files (none skipped), the network and cases suites; the source closure hashed before the suites and verified after
    (§10-9); then the manifest (the source closure clean in git). §8-2: B2 runs the package's test files only, after the registered E and S
    and a check that the shared run path is unchanged since B (B's suite results stand); its manifest adds this package's own archive."""
    import concurrent.futures as cf
    import subprocess
    import xml.etree.ElementTree as ET
    _refuse(out, STAGE_JSON[key])
    shared = None
    if key == "B2":
        B0 = _load(out, STAGE_JSON["B"])
        if B0 is None or not B0.get("all_pass"):
            raise SystemExit("B has not passed: B2 needs the registered B (§8-2)")
        if _load(out, STAGE_JSON["E"]) is None or _load(out, STAGE_JSON["S"]) is None:
            raise SystemExit("the registered E and S have not run: B2 comes after them (§8-2)")
        shared = [x for x in h._git("diff", "--name-only", str((B0.get("provenance") or {}).get("git_head")), "--", *RUN_PATH).splitlines()
                  if x.strip() and not x.endswith("w4b2g.py")]
        if shared:
            raise SystemExit(f"B2 refuses: the shared run path changed since B ({shared[:3]}): every suite must run again (§8-2)")
    pw = d.power_gate(deviation, log)
    os.makedirs(out, exist_ok=True)
    for a_ in ARMS:
        capture_call(a_)                                           # every lazily imported module of the launch path is loaded
    d.capture_call("D80")
    src0 = z.hash_files(source_files())
    prov = provenance()
    net_dir = os.path.join(REPO, "network")
    t0 = time.perf_counter()

    def suite(key_, cwd, args):
        xml = os.path.join(out, f"{key}_{key_}_junit.xml")
        if os.path.exists(xml):
            raise SystemExit(f"{xml} exists (immutable)")
        p_ = subprocess.run([sys.executable, "-m", "pytest", "-p", "no:cacheprovider", f"--junitxml={xml}"] + args, cwd=cwd, capture_output=True, text=True)
        cases = {}
        for tc in ET.parse(xml).getroot().iter("testcase"):
            st = ("failed" if tc.find("failure") is not None or tc.find("error") is not None else ("skipped" if tc.find("skipped") is not None else "passed"))
            cases[f"{tc.get('classname')}::{tc.get('name')}"] = st
        counts = {x: sum(1 for w_ in cases.values() if w_ == x) for x in ("passed", "failed", "skipped")}
        return key_, dict(returncode=p_.returncode, counts=counts, failed=[x for x, w_ in cases.items() if w_ == "failed"], tail=p_.stdout.splitlines()[-3:],
                          cases=(cases if key_ == "G" else None), wall_s=time.perf_counter() - t0)
    jobs = [("G", net_dir, list(TESTS))] + ([] if key == "B2" else [("network", net_dir, ["tests"] + [f"--ignore={t_}" for t_ in TESTS]),
                                                                        ("cases", HERE, ["."])])
    with cf.ThreadPoolExecutor(max_workers=len(jobs)) as ex:
        res = dict(f_.result() for f_ in [ex.submit(suite, *jb) for jb in jobs])
    for x, w_ in res.items():
        log(f"  B {x}: {w_['counts']}; rc {w_['returncode']}; {w_['wall_s']:.0f} s")
    tests_pass = bool(all(w_["returncode"] == 0 and w_["counts"]["failed"] == 0 for w_ in res.values()) and res["G"]["counts"]["skipped"] == 0
                      and res["G"]["cases"])
    src1 = z.hash_files(list(src0))
    frozen = dict(pass_=src0 == src1, changed=sorted(p_ for p_ in src0 if src0[p_] != src1.get(p_))[:20], n=len(src0))
    mf, err = None, None
    try:
        mf = build_manifest(src0, extra=(own_archive_files(out) if key == "B2" else ()))
        rel = [os.path.relpath(p_, REPO) for p_ in mf["source"]]
        dirty = [x for x in h._git("status", "--porcelain", "--", *rel).splitlines() if x.strip()]
        mf["dirty"] = dirty
        if dirty:
            mf["pass_"] = False
            mf["why"].append(f"the source closure is not clean in git: {dirty[:5]}")
    except Exception as e_:                                        # noqa: BLE001 -- recorded: B fails
        err = repr(e_)
    rec = dict(prereg=PREREG, power=pw, power_end=d.power(), provenance=prov, wall_s=time.perf_counter() - t0, results=res, tests_pass=tests_pass,
               source_frozen=frozen, manifest=mf, manifest_error=err, all_pass=bool(tests_pass and frozen["pass_"] and mf and mf.get("pass_")),
               stage=key, shared_since_B=shared, post_hoc=(POST_HOC_2 if key == "B2" else None))
    _save(out, STAGE_JSON[key], rec)
    log(f"  {key}: tests {tests_pass}; source frozen {frozen['pass_']}; manifest {(mf or {}).get('pass_')} ({(mf or {}).get('n_source')} source, "
        f"{(mf or {}).get('n_comparators')} comparators; {(mf or {}).get('why')}; {err}); all pass {rec['all_pass']}")
    if not rec["all_pass"]:
        raise SystemExit(f"{key} failed: nothing runs (§2)")


def stage_freeze(out, log=print):
    """§10-6: the eligible populations of D80 - D160 and D80 - D320 frozen (counts and sha256 of the keys and budgets) before any G or R arm."""
    _refuse(out, STAGE_JSON["freeze"])
    b_passed(out)
    mv = require_manifest(out, "freeze")
    F = freeze_populations()
    counts = {y_: {pop: F[y_][pop]["n"] for pop in POPS} for y_ in F}
    ok = counts == RD_P
    _save(out, STAGE_JSON["freeze"], dict(prereg=PREREG, populations=F, counts=counts, registered=RD_P, pass_=bool(ok), manifest_check=mv,
                                          manifest_end=manifest_verify(b_passed(out)["manifest"])))
    log(f"  freeze: {'reproduces' if ok else 'does NOT reproduce'} RD-P: {counts}")


LOCK = "W4b2g_running.lock"


def guarded_arm_run(out, arm, expected, log=print):
    saved = j.w.run_coupled

    def guard(*a, **kw):
        d_ = z.call_diff(expected, z.call_record(a, kw))
        if d_:
            raise z.CallRefused(f"{arm}'s actual call differs from the checked call in {d_}")
        return saved(*a, **kw)
    j.w.run_coupled = guard
    try:
        return _arm_run(out, arm, log)
    finally:
        j.w.run_coupled = saved


def _launch_ok(out, arm):
    if arm not in ARMS:
        raise SystemExit(f"not an arm: {arm!r}")
    F = _load(out, STAGE_JSON["freeze"])
    if F is None or not F.get("pass_"):
        raise SystemExit("the populations are not frozen: no G or R arm runs (§10-6)")


def stage_child(out, arm, deviation=None, log=print):
    """Inside the child: W4b-2d's child run with this arm's record, call check against D80's, the chunk-end disk stop, the finish, the timer."""
    _refuse(out, STAGE_JSON[arm])
    wd = os.path.join(out, arm)
    if os.path.exists(wd):
        raise SystemExit(f"{wd} exists: a run directory is fresh (§6)")
    b_passed(out)
    _launch_ok(out, arm)
    order_check(out, arm)
    mv = require_manifest(out, arm)
    pw = d.power_gate(deviation, log)
    gb = d.free_gb(out)
    if gb < d.DISK_MIN_GB:
        raise SystemExit(f"{arm} refuses: {gb:.0f} GB free, fewer than {d.DISK_MIN_GB:.0f} GB")
    call = capture_call(arm)
    g_ = call_gate(arm, call, d.capture_call("D80"))
    if not g_["pass_"]:
        raise SystemExit(f"{arm} refuses: the call check fails: {g_['why'][:3]}")
    prov = provenance()
    rec = None
    t0 = time.perf_counter()
    saved_rule = j.w.Coupler_stop_rule
    j.w.Coupler_stop_rule = d.disk_rule(saved_rule, out)
    try:
        rec, wd_ = guarded_arm_run(out, arm, call, log)
        rec.update(power=pw, provenance=prov, call_gate=g_, manifest_check=mv, disk=dict(free_gb=gb, min_gb=d.DISK_MIN_GB, stop_gb=d.DISK_STOP_GB))
        with as_g():
            u._finish_u(rec, wd_, arm, log)
        rec["outcome"] = "ran"
    except BaseException as err:                                   # noqa: BLE001 -- recorded, then raised
        rec = dict(rec or {}, prereg=PREREG, arm=arm, power=pw, provenance=prov, call_gate=g_, manifest_check=mv, outcome=f"error: {err!r}")
        rec["power_end"] = d.power()
        _save(out, STAGE_JSON[arm], rec)
        raise
    finally:
        j.w.Coupler_stop_rule = saved_rule
    rec["power_end"] = d.power()
    _save(out, STAGE_JSON[arm], rec)
    wall = time.perf_counter() - t0
    _save(out, STAGE_JSON[f"timer_{arm}"], dict(prereg=PREREG, arm=arm, stage_wall_s=wall, run_wall_s=rec.get("wall_s"), manifest_end=_end_check(out),
                                                 note="from before the host's construction to after the arm's record is written (§10-7)"))
    log(f"  {arm}: reached t_b {rec.get('reached_t_b')}; flagged {rec.get('flagged')}; stopped {rec.get('stopped')}; {rec.get('wall_s', 0):.0f} s")


def stage_run(out, arm, deviation=None, log=print, child_cmd=None):
    """§10-8, §10-9: the order, the freeze, the power, the disk, the manifest; one arm at a time; the child under caffeinate with the hard
    deadline = the smaller of the arm's cap and the allowance left; the parent writes the arm's record only when the child wrote none."""
    _refuse(out, STAGE_JSON[f"launch_{arm}"])
    _refuse(out, STAGE_JSON[arm])
    if os.path.exists(os.path.join(out, arm)):
        raise SystemExit(f"{os.path.join(out, arm)} exists: a run directory is fresh (§6)")
    b_passed(out)
    if child_cmd is None:
        _launch_ok(out, arm)
    oc = order_check(out, arm)
    mv = require_manifest(out, f"run {arm}")
    pw = d.power_gate(deviation, log)
    gb = d.free_gb(out)
    if gb < d.DISK_MIN_GB:
        raise SystemExit(f"{arm} refuses: {gb:.0f} GB free, fewer than {d.DISK_MIN_GB:.0f} GB")
    lk = os.path.join(out, LOCK)
    try:
        fd = os.open(lk, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        raise SystemExit(f"{lk} exists: another arm is running (one at a time)")
    os.write(fd, f"{arm} {os.getpid()}\n".encode())
    os.close(fd)
    try:
        cmd = child_cmd or (["caffeinate", "-s", "-i", sys.executable, os.path.abspath(__file__), "--stage", "child", "--arm", arm, "--out", out]
                            + (["--battery-deviation", deviation] if deviation else []))
        res = d.launch(cmd, oc["deadline_s"], env=os.environ.copy(), cwd=HERE, log=log)
    finally:
        os.remove(lk)
    X = _load(out, STAGE_JSON[arm])
    if X is None:
        _save(out, STAGE_JSON[arm], dict(prereg=PREREG, arm=arm, launch=res, reached=[], reached_t_b=False,
                                         outcome=("terminated at the deadline (§10-9): unread" if res["killed"] else f"the child exited {res['rc']} without a record")))
    _save(out, STAGE_JSON[f"launch_{arm}"], dict(prereg=PREREG, arm=arm, child=res, order=oc, power=pw, power_end=d.power(), disk_before_gb=gb,
                                                  disk_after_gb=d.free_gb(out), manifest_check=mv, deviation=deviation, cmd=cmd))
    log(f"  {arm}: child rc {res['rc']}; killed {res['killed']}; {res['wall_s']:.0f} s of a {res['deadline_s']:.0f} s deadline")


def stage_M(out, arm, deviation=None, log=print):
    """§10-5, §10-9: M2 (W4b-2u §8-7's no-solve terminal-step rule) on every booked native run of the arm (a pieced arm: every piece), the
    pieces' meters aggregated per coupled chunk; the arm's reference deadline; a fresh meter directory; the JSON written in every case."""
    jkey = _m_key(arm)
    _refuse(out, jkey)
    md = os.path.join(out, f"M2_{arm}")
    if os.path.exists(md):
        raise SystemExit(f"{md} exists: a meter directory is fresh")
    b_passed(out)
    X = _load(out, STAGE_JSON[arm])
    if X is None:
        raise SystemExit(f"{arm} has not run")
    mv = require_manifest(out, f"M2_{arm}")
    m_ = PIECES[arm]
    ds = float(M_DEADLINE_S[arm])
    rec = dict(prereg=PREREG, arm=arm, kind="M2", power=d.power_gate(deviation, log), provenance=provenance(), deadline_s=ds, manifest_check=mv,
               rule="W4b-2u §8-7's no-solve terminal-step rule, for every arm (§10-5)")
    wd = os.path.join(out, arm)
    try:
        if not X.get("reached"):
            rec["not_read"] = f"{arm} reached no endpoint"
            return
        try:
            zz = np.load(os.path.join(wd, "coupled.npz"), allow_pickle=True)
            t = np.asarray(zz["times"], float)
            rows = json.loads(str(zz["piece_rows"] if m_ > 1 else zz["rows"]))
        except (OSError, KeyError, ValueError) as err:
            rec["not_read"] = f"{arm}: no ledger ({err!r})"
            return
        reach = max(float(e) for e in X["reached"])
        n = sum(1 for r_ in rows if float(r_["t0"]) + float(r_["dt"]) <= reach + 1e-9)
        t0 = time.perf_counter()
        deadline = u._clock() + ds
        try:
            g_, reg = u._geom()
            with u._no_solve_patch():
                recs, meters, info = k.replay_set(out, f"M2_{arm}", wd, rows, n, 1.0, g_, reg, True, deadline=deadline, clock=u._clock, log=log, booked=True)
        except Exception as err:                                   # noqa: BLE001 -- recorded; the JSON is written
            recs, meters, info = [], [], dict(deadline_hit=False, error=repr(err), n=n, n_done=0)
        rec["no_solve"] = u._no_solve_check(wd, md, recs)
        pad = [None] * max(0, n - len(recs))
        per = [None if x.get("stalled") else x.get("resid_ss_meter") for x in recs] + pad
        cR = [None if x.get("stalled") else x.get("c_R") for x in recs] + pad
        if m_ > 1:
            allm = list(meters) + [None] * max(0, n - len(meters))
            u.q._save_meters(os.path.join(out, f"M2_{arm}_pieces_meter.npz"), allm)
            u.q._save_meters(os.path.join(out, f"M2_{arm}_meter.npz"), aggregate_meters_g(rows[:n], allm, m_))
            by, byc = {}, {}
            for r_, a_, c_ in zip(rows[:n], per, cR):
                cc = int(r_["chunk"])
                by.setdefault(cc, []).append(a_)
                byc.setdefault(cc, []).append(c_)
            rec.update(n_coupled=len(by), resid_ss_coupled=[None if any(x is None for x in by[cc]) else float(sum(by[cc])) for cc in sorted(by)],
                       c_R_coupled=[None if any(x is None for x in byc[cc]) else float(sum(byc[cc])) for cc in sorted(byc)])
            tt = np.asarray(t, float)
            per_c, cR_c = rec["resid_ss_coupled"], rec["c_R_coupled"]
        else:
            u.q._save_meters(os.path.join(out, f"M2_{arm}_meter.npz"), meters)
            tt, per_c, cR_c = t, per, cR
        eq = [bool((x.get("logs") or {}).get("equal")) for x in recs if not x.get("stalled")]
        rec.update(chunks=recs, info=info, n=n, metered=sum(1 for x in recs if not x.get("stalled")),
                   stalled=[x["k"] for x in recs if x.get("stalled")] + list(range(len(recs), n)), I1=u.q._gate_summary(recs, "I1"),
                   I2=u.q._gate_summary(recs, "I2"), resid_ss_to=u.q._to_endpoints(tt, per_c), c_R_to=u.q._to_endpoints(tt, cR_c),
                   steps=int(sum(int(x.get("steps") or 0) for x in recs)), norms=k.norm_gate([x.get("norms") for x in recs] + pad),
                   logs=dict(all_equal=bool(recs and len(eq) == n and all(eq)),
                             not_equal=[x["k"] for x in recs if not x.get("stalled") and not (x.get("logs") or {}).get("equal")]),
                   replay_wall_s=info.get("wall_s"), wall_s=time.perf_counter() - t0, cost_limited=bool(info.get("deadline_hit")))
        log(f"  M2 {arm}: {rec['metered']} / {n}; {rec['wall_s']:.0f} s; I1 {rec['I1']['pass_']}; I2 {rec['I2']['pass_']}; logs {rec['logs']['all_equal']}; "
            f"norms {rec['norms']['state']}; no-solve uses {rec['no_solve'].get('n')}")
    finally:
        rec["power_end"] = d.power()
        rec["manifest_end"] = _end_check(out)
        _save(out, jkey, rec)


def stage_I0(out, log=print):
    _refuse(out, STAGE_JSON["I0"])
    b_passed(out)
    if _load(out, STAGE_JSON["G1"]) is None or _load(out, _m_key("G1")) is None:
        raise SystemExit("G1 and its meter have not run: I0 is not read")
    mv = require_manifest(out, "I0")
    g_ = i0_identity(out)
    g_.update(prereg=PREREG, manifest_check=mv, manifest_end=_end_check(out))
    _save(out, STAGE_JSON["I0"], g_)
    log(f"  I0: {g_['state']}; failing {g_['failing']}")


def stage_gate(out, log=print):
    """§10-8: I1 on G1, before the controls and treatments."""
    _refuse(out, STAGE_JSON["gate"])
    b_passed(out)
    if _load(out, STAGE_JSON["G1"]) is None or _load(out, _m_key("G1")) is None:
        raise SystemExit("G1 and its meter have not run: the gate is not read")
    mv = require_manifest(out, "gate")
    ev = evidence_g(out, "G1", config_g(out))
    rec = dict(prereg=PREREG, I1_G1=("pass" if ev["d4"]["pass_"] else "fail"), evidence=ev, manifest_check=mv, manifest_end=_end_check(out))
    _save(out, STAGE_JSON["gate"], rec)
    log(f"  gate: I1(G1) {rec['I1_G1']}; {ev['d4']['failing']}")


COMPARE_G = dict(B160=("D80", "D160"), B320=("D80", "D320"), G2_Y=("G2", "D160"), R2_Y=("R2", "D160"), G4_Y=("G4", "D320"), R4_Y=("R4", "D320"),
                 R2_G1=("R2", "G1"), R4_G1=("R4", "G1"), G2_R2=("G2", "R2"), G4_R4=("G4", "R4"),
                 G2_Q=("G2", "Q"), G4_Q=("G4", "Q"), D80_Q=("D80", "Q"), H_Q=("H", "Q"))


def _maxima(c_):
    """The maximum |d| / b and the count above b, OBS and each dense kind, over a comparison's full populations (reported; unread if malformed)."""
    if not d._readable(c_):
        return dict(state="unread")
    io, wo = d.obs_index(c_["rows"])
    idn, wd_ = d.dense_index(c_["dense_values"])
    if wo or wd_:
        return dict(state="unread", why=(wo + wd_)[:3])
    out = dict(state="read", OBS=d.signed_stats(io))
    for kd in D_KINDS:
        out[kd] = d.signed_stats(idn[kd])
    return out


def readings_g(C, F):
    """I2 for the treatments and the controls; P6's restart effects; I3's distances to Q (§10-6, §10-7)."""
    i2 = {}
    for a_ in TREAT + CONTROL:
        y_ = PAIR[a_]
        base, gy = C.get(f"B{y_[1:]}"), C.get(f"{a_}_Y")
        if not (d._readable(base) and d._readable(gy)):
            i2[a_] = {pop: dict(state="unread", why=["a comparison is incomplete"]) for pop in POPS}
            continue
        r_ = dict(OBS=i2_obs(base["rows"], gy["rows"], frozen=(F.get(y_) or {}).get("OBS")))
        r_.update(i2_dense(base["dense_values"], gy["dense_values"], frozen=F.get(y_)))
        i2[a_] = r_
    p6 = {}
    for m_ in (2, 4):
        mx = _maxima(C.get(f"R{m_}_G1"))
        if mx["state"] != "read":
            p6[m_] = dict(state="unread")
            continue
        p6[m_] = dict(state="read", obs_max=mx["OBS"]["max_abs"], dense_max=max((mx[kd]["max_abs"] or 0.0) for kd in D_KINDS), detail=mx)
    rep = {nm: _maxima(C.get(nm)) for nm in ("G2_R2", "G4_R4", "R2_G1", "R4_G1", "G2_Q", "G4_Q", "D80_Q", "H_Q")}
    return dict(i2=i2, p6=p6, maxima=rep)


def pathway_pair(out, cfg, x, y_, ev, post=False):
    """§10-9's mechanism report (reported, never a clause): W4b-2p's pathway reader on x - y through the views, as W4b-2d's on D80 - C0.
    §8-2: post reads Z4′ (z_post) for the refresh arms."""
    zs = {a_: (ev.get(a_) or {}).get("Z") or {} for a_ in (x, y_)}
    if not all(zs[a_].get("pass_") and (zs[a_].get("z4") or {}).get("pass_") and (zs[a_].get("z5") or {}).get("pass_") for a_ in zs):
        return dict(state="report unread (applicability)", why=[f"{a_}: {zs[a_].get('why')}" for a_ in zs])
    try:
        arms = {}
        for a_ in (x, y_):
            with as_g():
                A = l2.load_arm(os.path.join(out, a_), a_, cfg)
                A["extras"] = p.load_extras(A, cfg, out, E={})
                D, R, c = d.series(A, "same")
                Vc = d.views(A, D, R, c)["c"]
                g_ = d.gates_arm(A, cfg, out, "same")
            if post:
                g_ = z_post(g_, post_mode(a_))                      # §8-2 (2); finding 2
            Vc.update(M46=A["M46"], Zbase=dict(pass_=g_["pass_"], gates=g_["gates"], z4=g_["z4"], z5=g_["z5"]))
            arms[a_] = (Vc, g_)
        nm = f"L_{x}{y_}"
        Z = dict(arms={a_: dict(z7=g_["z7"], z11=g_["z11"]) for a_, (_A, g_) in arms.items()}, halves_full=[],
                 pairs={nm: l2.pair_check(arms[x][0], arms[y_][0])})
        with d._pair(nm, x, y_):
            R_ = p.read_all_comparisons({a_: A_ for a_, (A_, _g) in arms.items()}, Z, cfg)
        c_ = R_["comparisons"][nm]
        b_ = {int(q["p"]): q["tot"] for q in c_.get("boundaries") or []}
        named = {pp: {kk: b_[pp].get(kk) for kk in ("dDel", "dEx", "dOut", "dV", "dPend")} for pp in (14, 24, 31, 36, 48, 60, 73, 80) if pp in b_}
        return dict(state=("read" if c_.get("state") == "read" else f"report unread ({c_.get('state')})"), named_boundaries_L=named,
                    windows=c_.get("windows"), regime=c_.get("regime_summary"), note="net partitions, not the fate of the same water (W4b-2d §12)")
    except Exception as err:                                       # noqa: BLE001 -- recorded: report unread
        return dict(state="report unread", why=[repr(err)])


def stage_E(out, log=print):
    _refuse(out, STAGE_JSON["E"])
    b_passed(out)
    ran = [a_ for a_ in ARMS if _load(out, STAGE_JSON[a_]) is not None]
    for a_ in ran:
        if (_load(out, STAGE_JSON[a_]) or {}).get("reached") and _load(out, _m_key(a_)) is None:
            raise SystemExit(f"{a_} reached an endpoint but its meter has not run")
    F = _load(out, STAGE_JSON["freeze"])
    if F is None or not F.get("pass_"):
        raise SystemExit("the populations are not frozen")
    mv = require_manifest(out, "E")
    t0 = time.perf_counter()
    parts = {a_: part_g(out, a_) for a_ in ran}
    parts.update({a_: d.part_d(SRC_D, a_) for a_ in ("D80", "D160", "D320")})
    parts.update({r_: d.part_d(SRC_U, r_, ref=True) for r_ in ("H", "Q")})
    with d.as_u(), as_g():
        C = {nm: u._compare(parts, x, y_, 1.0, "same") for nm, (x, y_) in COMPARE_G.items()}
    cfg = config_g(out)
    ev = {a_: evidence_g(out, a_, cfg, P=parts[a_]) for a_ in ran}
    R_ = readings_g(C, F["populations"])
    pw_ = {f"{x}-{y_}": pathway_pair(out, cfg, x, y_, ev) for x, y_ in (("G4", "R4"), ("G2", "R2"), ("R4", "G1")) if x in ran and y_ in ran}
    slim = {nm: {kk: w_ for kk, w_ in c_.items() if kk not in ("dense_values", "exceed", "dense_maxima", "rows")} for nm, c_ in C.items()}
    rec = dict(prereg=PREREG, ran=ran, comparisons=slim, evidence=ev, readings=R_, pathway=pw_, frozen=F["populations"], manifest_check=mv,
               wall_s=time.perf_counter() - t0, manifest_end=_end_check(out),
               units={"rho, s, d / b": "multiples or ratios of each item's budget b", "*_m3": "m^3", "*_s": "s"})
    _save(out, STAGE_JSON["E"], rec)
    log(f"  E: I2 " + "; ".join(f"{a_} OBS {(R_['i2'][a_].get('OBS') or {}).get('label') or (R_['i2'][a_].get('OBS') or {}).get('state')}" for a_ in TREAT + CONTROL)
        + f"; {rec['wall_s']:.0f} s")


def stage_S(out, log=print):
    _refuse(out, STAGE_JSON["S"])
    b_passed(out)
    E = _load(out, STAGE_JSON["E"])
    if E is None:
        raise SystemExit("E has not run")
    mv = require_manifest(out, "S")
    I0r = _load(out, STAGE_JSON["I0"]) or {}
    evs = E.get("evidence") or {}
    I1 = {a_: (("pass" if (evs[a_].get("d4") or {}).get("pass_") else "fail") if a_ in evs else "unread") for a_ in ARMS}
    flags = {a_: (evs.get(a_) or {}).get("n_flagged") for a_ in ARMS}
    timing = {}
    for a_ in ("G1", "G2", "G4"):
        L_, X, T = _load(out, STAGE_JSON[f"launch_{a_}"]) or {}, _load(out, STAGE_JSON[a_]) or {}, _load(out, STAGE_JSON[f"timer_{a_}"]) or {}
        ch = L_.get("child") or {}
        timing[a_] = dict(complete=bool(ch.get("rc") == 0 and not ch.get("killed") and X.get("outcome") == "ran" and T.get("stage_wall_s") is not None),
                          ac=bool((X.get("power") or {}).get("source") == "AC" and (X.get("power_end") or {}).get("source") == "AC"),
                          wall_s=T.get("stage_wall_s"))
    R_ = E["readings"]
    ev = dict(I0=I0r.get("state", "unread"), I0_parts_read=I0r.get("parts_read"), I1=I1, flags=flags, i2=R_["i2"], timing=timing,
              p6={int(kk): w_ for kk, w_ in (R_.get("p6") or {}).items()})
    dec = decision_g(ev["I0"], I1, {a_: R_["i2"].get(a_) for a_ in TREAT})
    pr = score_g(ev)
    rec = dict(prereg=PREREG, decision=dec, I0=ev["I0"], I1=I1, flags=flags, i2=R_["i2"], p6=R_.get("p6"), timing=timing, predictions=pr,
               maxima=R_.get("maxima"), manifest_check=mv, manifest_end=_end_check(out),
               means=("I2 locates the remaining difference as a residual distance (§10-6); it is the response to a numerical intervention, not a "
                      "separated physical contribution (§10-2); Q is a fixed cross-method comparator"))
    _save(out, STAGE_JSON["S"], rec)
    log(f"  S: {dec['row']}; predictions {pr}")


# ==== §8-2: the post hoc readers (Arik's call, 2026-11-20, after G2's read-only evidence diagnostic and before E) =========================
POST_HOC_2 = ("§8-2 (Arik's call, 2026-11-20, after G2's read-only evidence diagnostic, before E): the registered E and S stand; E2 and S2 "
              "read beside them with (1) W4b-2v's A5 identity carry-aware -- the booked T (delivered) minus the metered T (captured) is "
              "M47's pending carry, nonzero only when the capture depends on the iterate (my registration error: A5 was written for "
              "arms whose carry is exactly 0) -- and (2) for the refresh arms, Z4 without its coarse drain-law clause (the capture equals "
              "the chunk-start pond), I1's per-piece law in its place (my registration error); B2")
Z4_COARSE = "the capture differs from the sump pond at the chunk's start"


def carry_identity(dT, c):
    """§8-2 (1): max over rows |T_booked - T_metered + c| at one boundary (c the archived seg_carry there); None when either is missing,
    the shapes differ or a value is nonfinite (fail-closed: A5 then fails)."""
    if dT is None or c is None:
        return None
    dT, c = np.asarray(dT, float), np.asarray(c, float)
    if dT.shape != c.shape or dT.size == 0 or not (np.all(np.isfinite(dT)) and np.all(np.isfinite(c))):
        return None
    return float(np.abs(dT + c).max())


@contextlib.contextmanager
def carry_aware():
    """§8-2 (1): W4b-2v's obs_at with each boundary's identity read against the arm's archived carry; the registered identity is kept
    beside it as identity_registered; the OBS values are unchanged. Restored on exit."""
    orig = v.obs_at

    def obs_at_c(kdir, contract_at, meter_path, metered):
        o_, bk, cc = orig(kdir, contract_at, meter_path, metered)
        zp = os.path.join(kdir, "coupled.npz")
        car = None
        if os.path.exists(zp):
            zz = np.load(zp, allow_pickle=True)
            car = np.asarray(zz["seg_carry"], float) if "seg_carry" in zz.files else None
        for x in o_.values():
            x["identity_registered"] = x.get("identity")
            if x.get("mt") is None:
                continue
            dT = np.asarray(x["at"]["T"], float) - np.asarray(x["mt"]["T_rep_metered"], float)
            ci = None if (car is None or car.ndim != 2 or not 0 <= int(x["i"]) < car.shape[0]) else car[int(x["i"])]
            x["identity"] = carry_identity(dT, ci)
            x["carry_max"] = None if ci is None else float(np.abs(ci).max())
        return o_, bk, cc
    v.obs_at = obs_at_c
    try:
        yield
    finally:
        v.obs_at = orig


def part_g2(out, arm):
    """§8-2: part_g with A5's identity carry-aware."""
    with carry_aware():
        return part_g(out, arm)


def post_mode(arm):
    """§8-2 (Codex's landed review, finding 2): Z4' applies to the pieced refresh arms only (G2, G4); G1 has one piece."""
    return MODE[arm] if PIECES[arm] > 1 else "one piece"


def z4_post(z4, mode):
    """§8-2 (2): a refresh arm's Z4 without its coarse drain-law clause; every other clause, and every other arm, as registered."""
    z4 = dict(z4 or {})
    if mode != "refresh":
        return dict(z4, post_hoc=False)
    why = [w_ for w_ in (z4.get("why") or []) if not str(w_).startswith(Z4_COARSE)]
    drop = [w_ for w_ in (z4.get("why") or []) if str(w_).startswith(Z4_COARSE)]
    ok = bool(z4.get("why") is not None and not why)
    return dict(z4, pass_=ok, why=why, dropped=drop, post_hoc=True, pass_registered=z4.get("pass_"))


def z_post(Z, mode):
    """§8-2 (2): W4b-2d's Z record with z4_post (its pass: the gates, Z4, Z5, Z7, Z8 and Z11, as gates_arm composes it); an unread Z stays
    failing."""
    Z = dict(Z or {})
    need = ("gates", "z4", "z5", "z7", "z8", "z11")
    if any(not isinstance(Z.get(k_), dict) for k_ in need):
        return dict(Z, pass_=False, post_hoc=True, pass_registered=Z.get("pass_"))
    z4p = z4_post(Z["z4"], mode)
    ok = bool(all(bool(g_.get("pass_")) for g_ in Z["gates"].values()) and z4p["pass_"]
              and all(bool(Z[k_].get("pass_")) for k_ in ("z5", "z7", "z8", "z11")))
    return dict(Z, pass_=ok, z4=z4p, z4_registered=Z["z4"], pass_registered=Z.get("pass_"), post_hoc=True)


def carry_report(out, arm):
    """§8-2: the arm's archived carry (reported beside tol_cap; M47's books item stays the carry's gate)."""
    zp = os.path.join(out, arm, "coupled.npz")
    if not os.path.exists(zp):
        return dict(state="no run")
    zz = np.load(zp, allow_pickle=True)
    if "seg_carry" not in zz.files:
        return dict(state="no carry record")
    c = np.asarray(zz["seg_carry"], float)
    return dict(state="read", max_abs_m3=float(np.abs(c).max()), boundaries_nonzero=int((np.abs(c).sum(axis=-1) > 0).sum()),
                boundaries=int(c.shape[0]), min_sum_m3=float(c.sum(axis=-1).min()), max_sum_m3=float(c.sum(axis=-1).max()),
                end_max_abs_m3=float(np.abs(c[-1]).max()), tol_cap_m3=1e-7)


def evidence_g2(out, arm, cfg=None, P=None):
    """§8-2: I1 with the carry-aware parts and, for a refresh arm, z_post; the registered d4 kept beside it."""
    P = P if P is not None else part_g2(out, arm)
    ev = evidence_g(out, arm, cfg, P=P)
    ev["Z_registered_pass"] = (ev.get("Z") or {}).get("pass_")
    ev["Z"] = z_post(ev.get("Z"), post_mode(arm))
    d4r = ev["d4"]
    items = dict(d4r.get("items") or {}, Z=ev["Z"]["pass_"])
    failing = [k_ for k_, ok in items.items() if not ok]
    ev["d4_registered"] = d4r
    ev["d4"] = dict(d4r, items=items, failing=failing, pass_=bool(items and not failing), post_hoc=True)
    ev["carry"] = carry_report(out, arm)
    return ev


# ---- the stages E2 and S2 (§8-2) ---------------------------------------------------------------------------------------------------------
def stage_E2(out, log=print):
    """§8-2: E's readings with part_g2 and evidence_g2 for this package's arms (the archived comparators as E read them), beside E."""
    _refuse(out, STAGE_JSON["E2"])
    if b_key(out) != "B2":
        raise SystemExit("B2 has not run: E2 is bound to B2 (§8-2)")
    b_passed(out)
    if _load(out, STAGE_JSON["E"]) is None or _load(out, STAGE_JSON["S"]) is None:
        raise SystemExit("the registered E and S have not run: E2 is written beside them (§8-2)")
    F = _load(out, STAGE_JSON["freeze"])
    if F is None or not F.get("pass_"):
        raise SystemExit("the populations are not frozen")
    mv = require_manifest(out, "E2")
    t0 = time.perf_counter()
    ran = [a_ for a_ in ARMS if _load(out, STAGE_JSON[a_]) is not None]
    parts = {a_: part_g2(out, a_) for a_ in ran}
    parts.update({a_: d.part_d(SRC_D, a_) for a_ in ("D80", "D160", "D320")})
    parts.update({r_: d.part_d(SRC_U, r_, ref=True) for r_ in ("H", "Q")})
    with d.as_u(), as_g():
        C = {nm: u._compare(parts, x, y_, 1.0, "same") for nm, (x, y_) in COMPARE_G.items()}
    cfg = config_g(out)
    ev = {a_: evidence_g2(out, a_, cfg, P=parts[a_]) for a_ in ran}
    R_ = readings_g(C, F["populations"])
    pw_ = {f"{x}-{y_}": pathway_pair(out, cfg, x, y_, ev, post=True) for x, y_ in (("G4", "R4"), ("G2", "R2"), ("R4", "G1")) if x in ran and y_ in ran}
    slim = {nm: {kk: w_ for kk, w_ in c_.items() if kk not in ("dense_values", "exceed", "dense_maxima", "rows")} for nm, c_ in C.items()}
    acc = {a_: dict(acceptance=(parts[a_].get("P") or {}).get("acc", {}).get("acceptance"),
                    A5={se: dict(identity=x_) for se, x_ in ((((parts[a_].get("P") or {}).get("acc") or {}).get("A") or {}).get("A5") or {})
                        .get("identity_by_endpoint", {}).items()}) for a_ in ran}
    rec = dict(prereg=PREREG, post_hoc=POST_HOC_2, ran=ran, comparisons=slim, evidence=ev, acceptance=acc, readings=R_, pathway=pw_,
               frozen=F["populations"], manifest_check=mv, binding="B2", wall_s=time.perf_counter() - t0, manifest_end=_end_check(out),
               units={"rho, s, d / b": "multiples or ratios of each item's budget b", "*_m3": "m^3", "*_s": "s"})
    _save(out, STAGE_JSON["E2"], rec)
    log(f"  E2: I1 " + "; ".join(f"{a_} {ev[a_]['d4']['pass_']}" for a_ in ran) + "; I2 "
        + "; ".join(f"{a_} OBS {(R_['i2'][a_].get('OBS') or {}).get('label') or (R_['i2'][a_].get('OBS') or {}).get('state')}" for a_ in TREAT + CONTROL)
        + f"; {rec['wall_s']:.0f} s")


def stage_S2(out, log=print):
    """§8-2: S's decision row and predictions on E2, labelled post hoc, beside S."""
    _refuse(out, STAGE_JSON["S2"])
    b_passed(out)
    E2 = _load(out, STAGE_JSON["E2"])
    if E2 is None or _load(out, STAGE_JSON["S"]) is None:
        raise SystemExit("E2 or the registered S has not run")
    mv = require_manifest(out, "S2")
    I0r = _load(out, STAGE_JSON["I0"]) or {}
    evs = E2.get("evidence") or {}
    I1 = {a_: (("pass" if (evs[a_].get("d4") or {}).get("pass_") else "fail") if a_ in evs else "unread") for a_ in ARMS}
    flags = {a_: (evs.get(a_) or {}).get("n_flagged") for a_ in ARMS}
    S = _load(out, STAGE_JSON["S"])
    R_ = E2["readings"]
    ev = dict(I0=I0r.get("state", "unread"), I0_parts_read=I0r.get("parts_read"), I1=I1, flags=flags, i2=R_["i2"], timing=S["timing"],
              p6={int(kk): w_ for kk, w_ in (R_.get("p6") or {}).items()})
    dec = decision_g(ev["I0"], I1, {a_: R_["i2"].get(a_) for a_ in TREAT})
    pr = score_g(ev)
    rec = dict(prereg=PREREG, post_hoc=POST_HOC_2, decision=dec, decision_registered=S.get("decision"), I0=ev["I0"], I1=I1,
               I1_registered=S.get("I1"), flags=flags, i2=R_["i2"], p6=R_.get("p6"), timing=S["timing"], predictions=pr,
               predictions_registered=S.get("predictions"), maxima=R_.get("maxima"), manifest_check=mv, manifest_end=_end_check(out),
               means=S.get("means"))
    _save(out, STAGE_JSON["S2"], rec)
    log(f"  S2 (post hoc): {dec['row']}; predictions {pr}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stage", required=True, choices=["B", "freeze", "run", "child", "M", "I0", "gate", "E", "S", "B2", "E2", "S2"])
    ap.add_argument("--arm", choices=list(ARMS))
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--battery-deviation", default=None)
    a = ap.parse_args()
    out = os.path.expanduser(a.out)
    dev = a.battery_deviation
    if a.stage in ("run", "child", "M") and not a.arm:
        raise SystemExit(f"--stage {a.stage} needs --arm")
    fn = dict(B=lambda: stage_B(out, deviation=dev), freeze=lambda: stage_freeze(out), run=lambda: stage_run(out, a.arm, deviation=dev),
              child=lambda: stage_child(out, a.arm, deviation=dev), M=lambda: stage_M(out, a.arm, deviation=dev), I0=lambda: stage_I0(out),
              gate=lambda: stage_gate(out), E=lambda: stage_E(out), S=lambda: stage_S(out),
              B2=lambda: stage_B(out, deviation=dev, key="B2"), E2=lambda: stage_E2(out), S2=lambda: stage_S2(out))    # §8-2
    fn[a.stage]()


if __name__ == "__main__":
    main()
