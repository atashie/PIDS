"""W4b-2d (prereg docs/plans/2026-11-17-W4b-2d-delivery-prereg.md, amended §10 and §11): the delivery -- M47, the native same-chunk
delivery of the captured water (`Coupler(native_handoff="same")`), at the coupling intervals of W4b-2u's C_id (80), H (160) and Q (320).

Arms: C0 (C_id's settings, the lag: the identity with W4b-2u's C_id archive), D80 (C_id's settings, M47), D160 (H's, M47), D320 (Q's, M47).
The references C_id, H and Q are W4b-2u's archive, read only. Stages (§2, §10-12, §11-8): B (the tests and the source closure, the
binding), the arm runs (each a child process under a hard deadline, one at a time, on AC under caffeinate), the meters (W4b-2u's M / M2,
as the arm's reference), E (W4b-2u's parts and comparison reader through this package's arm adapters; W4b-2f's Z gates through M47's
three views), S (D0-D5, the decision, the predictions). Every stage writes its JSON once.

    PARFLOW_DIR=~/parflow/install caffeinate -s -i ../../.venv/bin/python w4b2d.py --stage B
    ... --stage run --arm C0 ; --stage M --arm C0 ; --stage D0 ; --stage run --arm D80 ; --stage M --arm D80 ; --stage gate ;
    ... --stage run --arm D160 ; ... D320 ; --stage E ; --stage S
"""
import argparse
import contextlib
import copy
import glob
import hashlib
import json
import math
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "network")))

import w4b2u as u                                                  # noqa: E402
import w4b2p as p                                                  # noqa: E402
import w4b2l as l2                                                 # noqa: E402

j, k, z, h, v, i, fl = u.j, u.k, u.z, u.h, u.v, u.i, u.fl

PREREG = "docs/plans/2026-11-17-W4b-2d-delivery-prereg.md"
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
OUT = os.path.expanduser("~/parflow-runs/w4b2d")
SRC_U = u.OUT                                                      # W4b-2u's archive: C_id, H, Q, read only
ARMS = ("C0", "D80", "D160", "D320")
REF = dict(C0="Cid", D80="Cid", D160="H", D320="Q")                # each arm's reference (its settings; §2, §10-9)
HANDOFF = dict(C0="lag", D80="same", D160="same", D320="same")
CAP_MIN = dict(C0=180, D80=180, D160=240, D320=360)                # §11-8: the hard deadline per arm [min] (= W4b-2u's CAP_MIN of the reference)
METER = dict(C0="M", D80="M", D160="M", D320="M2")                 # the reference's meter (W4b-2u: Q's is M2, §8-7)
CHANGE = dict(C0="C_id's settings, the lag (W4b-2d §2: the identity with W4b-2u's C_id)",
              D80="C_id's settings with native_handoff='same' (M47)", D160="H's settings with native_handoff='same' (M47)",
              D320="Q's settings with native_handoff='same' (M47)")
ALLOW_NATIVE_MIN, ALLOW_METER_MIN = 16 * 60, 75                    # §11-8: the package's allowance
DISK_MIN_GB, DISK_STOP_GB = 50.0, 20.0                             # §10-12, §11-8
STOP_FLAGGED = 3                                                   # §11-8: W4b-2u's inherited stop after the third flagged chunk
TOL_CAP = 1e-7                                                     # m^3 (§1 item 3)
TOL_TOTAL = 1e-12                                                  # m^3: the run's total delivered against captured - final carry (§3 D4)
D1_REF = dict(max_over_b=37.5676378941, n_exceed=652, n_keys=1640)  # §11-5: C_id - Q on W4b-2u E's keys (RD6)
E_SHA = ("2e6edcef", "abb18")                                      # §11-5: W4b-2u E's sha256, its first and last characters as registered
ENDPOINT_P = (24, 36, 48, 60)                                      # §10-5: D2's endpoints (W4b-2p's phases)
FAMILY = dict(V_F="storage", depth_mm="storage", iii_in="wall", iii_out="wall", iii_net="wall", iv_in="outlet", iv_out="outlet", iv_net="outlet")
D2_CELLS = {("wall", 24): 40, ("wall", 36): 40, ("wall", 48): 40, ("wall", 60): 40, ("storage", 36): 39, ("storage", 48): 40, ("storage", 60): 33}
D2_MIN_N = 5
D_KINDS = ("V_F rows", "V_F totals", "depth rows", "depth means")
R6_BAND = (0.67, 1.5)
R5_FACTOR, D3_FACTOR = 1.2, 1.5
R2_ITER = 8
STAGE_JSON = dict(B="W4b2d_B", B2="W4b2d_B2", D0="W4b2d_D0", gate="W4b2d_gate", gate2="W4b2d_gate2", E="W4b2d_E", S="W4b2d_summary",
                  **{a_: f"W4b2d_{a_}" for a_ in ARMS}, **{f"launch_{a_}": f"W4b2d_{a_}_launch" for a_ in ARMS},
                  **{f"timer_{a_}": f"W4b2d_{a_}_timer" for a_ in ARMS})
TESTS = ("tests/test_w4b2d.py", "tests/test_w4b2d_coupler.py")
RUN_PATH = u.RUN_PATH + ("parflow/cases/w4b2d.py",)
POWER_FN = None                                                    # the tests set a fixture; None: pmset
FREE_GB_FN = None                                                  # the tests set a fixture; None: shutil.disk_usage


def _m_key(arm):
    return f"W4b2d_{METER[arm]}_{arm}"


def _meter_npz(out, arm):
    return os.path.join(out, f"{METER[arm]}_{arm}_meter.npz")


def _finite(x):
    try:
        return x is not None and not isinstance(x, bool) and math.isfinite(float(x))
    except (TypeError, ValueError):
        return False


# ==== the readings, pure (§3 as amended §10-5, §11-5, §11-7) ================================================================================
def obs_index(rows):
    """W4b-2u's comparison rows -> {key: (d, b)} and the problems (a duplicate key, a nonfinite d or b, b <= 0). The unread rule (§10-5):
    any problem makes the reading unread, never false."""
    idx, why = {}, []
    for r_ in rows or []:
        kk = tuple(r_.get("key") or ())
        if kk in idx:
            why.append(f"a duplicate key {list(kk)}")
            continue
        d_, b_ = r_.get("d"), r_.get("b")
        if not (_finite(d_) and _finite(b_)) or float(b_) <= 0.0:
            why.append(f"a nonfinite or nonpositive value at {list(kk)}")
            continue
        idx[kk] = (float(d_), float(b_))
    if not idx:
        why.append("no rows")
    return idx, why


def same_budgets(ia, ib, rel=1e-12):
    """§11-5: the budgets b are frozen and identical on every arm (W4b-2u E); a budget that differs between two comparisons (a unit error,
    a different key) makes the reading unread."""
    bad = [kk for kk in ia if kk in ib and abs(ia[kk][1] - ib[kk][1]) > rel * max(abs(ia[kk][1]), abs(ib[kk][1]))]
    return [f"{len(bad)} budgets differ between the comparisons (first {list(bad[0])})"] if bad else []


def _max_count(idx):
    over = [abs(d_) / b_ for d_, b_ in idx.values()]
    return (max(over) if over else None), sum(1 for d_, b_ in idx.values() if abs(d_) > b_)


def d1_obs(rows_T, rows_C, ref=D1_REF):
    """D1-OBS (§10-5, §11-5): max |T - Q| / b <= max |C_id - Q| / b / 3 and #(|T - Q| > b) <= floor(#(|C_id - Q| > b) / 3), on the same full
    key set; the reference reading must reproduce the registered 37.5676378941 b, 652 and 1,640 (else unread)."""
    iT, wT = obs_index(rows_T)
    iC, wC = obs_index(rows_C)
    why = [f"T: {x}" for x in wT] + [f"C_id: {x}" for x in wC]
    if not why and set(iT) != set(iC):
        why.append(f"the key sets differ ({len(set(iT) ^ set(iC))} keys)")
    why += same_budgets(iT, iC) if not why else []
    if why:
        return dict(state="unread", why=why[:10])
    mT, nT = _max_count(iT)
    mC, nC = _max_count(iC)
    if len(iC) != ref["n_keys"] or nC != ref["n_exceed"] or abs(mC - ref["max_over_b"]) > 1e-9:
        return dict(state="unread", why=[f"the reference reading does not reproduce: {len(iC)} keys, {nC} above b, max {mC!r}"], max_C=mC, n_C=nC)
    lim_m, lim_n = mC / 3.0, nC // 3
    ok_m, ok_n = mT <= lim_m, nT <= lim_n
    return dict(state=("pass" if ok_m and ok_n else "fail"), max_T=mT, max_C=mC, max_limit=lim_m, n_T=nT, n_C=nC, n_limit=lim_n,
                max_pass=bool(ok_m), count_pass=bool(ok_n), n_keys=len(iT), why=[])


def dense_kind(key):
    """A dense value's kind (§10-5): (V_F, row, id) rows, (V_F, total, id) totals, (depth_mm, row, id) rows, (depth_mm, mean, id) means."""
    obs, row = key[0], key[1]
    if obs == "V_F":
        return "V_F totals" if row == "total" else ("V_F rows" if isinstance(row, (int, np.integer)) and not isinstance(row, bool) else None)
    if obs == "depth_mm":
        return "depth means" if row == "mean" else ("depth rows" if isinstance(row, (int, np.integer)) and not isinstance(row, bool) else None)
    return None


def dense_index(values):
    """W4b-2u's dense values {(obs, row, id): (d, b)} -> per kind {key: (d, b)} and the problems."""
    out, why = {kd: {} for kd in D_KINDS}, []
    for kk, vb in (values or {}).items():
        kd = dense_kind(kk)
        if kd is None:
            why.append(f"a dense key of no kind {kk!r}")
            continue
        try:
            d_, b_ = vb
        except (TypeError, ValueError):
            why.append(f"a malformed dense value at {kk!r}")
            continue
        if not (_finite(d_) and _finite(b_)) or float(b_) <= 0.0:
            why.append(f"a nonfinite or nonpositive dense value at {kk!r}")
            continue
        out[kd][kk] = (float(d_), float(b_))
    return out, why


def dense_kind_of_msg(msg):
    """The dense kind a dense_index problem names (None: not known, so it counts against every kind)."""
    for kd, (obs, row) in (("V_F totals", ("'V_F'", "'total'")), ("depth means", ("'depth_mm'", "'mean'"))):
        if obs in msg and row in msg:
            return kd
    if "'V_F'" in msg:
        return "V_F rows"
    if "'depth_mm'" in msg:
        return "depth rows"
    return None


def d1_dense(vals_T, vals_C):
    """D1-dense (§10-5): both rules within each kind, on the same keys per kind; a kind without values is unread."""
    iT, wT = dense_index(vals_T)
    iC, wC = dense_index(vals_C)
    kinds, why = {}, [f"T: {x}" for x in wT[:3]] + [f"C_id: {x}" for x in wC[:3]]
    for kd in D_KINDS:
        a_, c_ = iT[kd], iC[kd]
        if why:
            kinds[kd] = dict(state="unread", why=["the values are not all readable"])
            continue
        if not c_ or set(a_) != set(c_):
            kinds[kd] = dict(state="unread", why=[f"{len(a_)} T values against {len(c_)} C_id values (or different keys)"])
            continue
        sb = same_budgets(a_, c_)
        if sb:
            kinds[kd] = dict(state="unread", why=sb)
            continue
        mT, nT = _max_count(a_)
        mC, nC = _max_count(c_)
        ok_m, ok_n = mT <= mC / 3.0, nT <= nC // 3
        kinds[kd] = dict(state=("pass" if ok_m and ok_n else "fail"), max_T=mT, max_C=mC, max_limit=mC / 3.0, n_T=nT, n_C=nC, n_limit=nC // 3,
                         n=len(a_), max_pass=bool(ok_m), count_pass=bool(ok_n))
    sts = [kinds[kd]["state"] for kd in D_KINDS]
    st = "unread" if "unread" in sts else ("pass" if all(x == "pass" for x in sts) else "fail")
    return dict(state=st, kinds=kinds, why=why)


def combine(*states):
    """'unread' if any part is unread (or missing), else 'pass' if all pass, else 'fail'."""
    if not states or any(s_ not in ("pass", "fail") for s_ in states):
        return "unread"
    return "pass" if all(s_ == "pass" for s_ in states) else "fail"


def endpoint_times(rows, pt):
    """The OBS endpoints' times (the rows' 4th key part) mapped to their parent boundary p (pt: the parent times; within 1e-9 d)."""
    out = {}
    for e_ in sorted({str(r_["key"][3]) for r_ in rows or []}, key=float):
        ii = int(np.argmin(np.abs(np.asarray(pt, float) - float(e_))))
        if abs(float(pt[ii]) - float(e_)) <= 1e-9:
            out[ii] = e_
    return out


def d2(rows_T, rows_C, pt):
    """D2 (§10-5, §11-5): per family (storage V_F + depth, wall iii, outlet iv) and endpoint 24, 36, 48, 60, the eligible items have
    |C_id - Q| > b; a cell of >= 5 is scored and passes when |T - Q| <= |C_id - Q| / 2 at >= 2/3 of them (3 k >= 2 n). The scored cells
    and their sizes must reproduce §11-5's seven (else unread); D2 passes when all seven pass. The outlet is never scored by construction."""
    iT, wT = obs_index(rows_T)
    iC, wC = obs_index(rows_C)
    why = [f"T: {x}" for x in wT] + [f"C_id: {x}" for x in wC]
    if not why and set(iT) != set(iC):
        why.append("the key sets differ")
    why += same_budgets(iT, iC) if not why else []
    if why:
        return dict(state="unread", why=why[:10], cells={})
    et = endpoint_times(rows_C, pt)
    cells = {}
    for p_ in ENDPOINT_P:
        e_ = et.get(p_)
        for fam in ("storage", "wall", "outlet"):
            keys = [kk for kk in iC if e_ is not None and str(kk[3]) == e_ and FAMILY.get(kk[0]) == fam]
            elig = [kk for kk in keys if abs(iC[kk][0]) > iC[kk][1]]
            n_ = len(elig)
            k_ = sum(1 for kk in elig if abs(iT[kk][0]) <= 0.5 * abs(iC[kk][0]))
            sc = n_ >= D2_MIN_N
            cells[f"{fam}@{p_}"] = dict(family=fam, endpoint=p_, t=e_, n_items=len(keys), n=n_, k=k_, scored=sc,
                                       state=(("pass" if 3 * k_ >= 2 * n_ else "fail") if sc else "reported"))
    scored = {(c_["family"], c_["endpoint"]): c_["n"] for c_ in cells.values() if c_["scored"]}
    if scored != D2_CELLS:
        return dict(state="unread", why=[f"the scored cells do not reproduce §11-5's seven: {sorted(scored.items())}"], cells=cells)
    st = "pass" if all(c_["state"] == "pass" for c_ in cells.values() if c_["scored"]) else "fail"
    return dict(state=st, cells=cells, why=[], wall_pass=all(c_["state"] == "pass" for c_ in cells.values() if c_["scored"] and c_["family"] == "wall"))


def d3(wall_C0, wall_D80):
    """D3 (§3, §10-5, §11-8): D80's stage wall <= 1.5 x C0's, both measured alone on AC."""
    if not (_finite(wall_C0) and _finite(wall_D80)) or float(wall_C0) <= 0.0 or float(wall_D80) <= 0.0:
        return dict(state="unread", why=[f"the walls are not readable: C0 {wall_C0!r}, D80 {wall_D80!r}"])
    r_ = float(wall_D80) / float(wall_C0)
    return dict(state=("pass" if r_ <= D3_FACTOR else "fail"), ratio=r_, wall_C0_s=float(wall_C0), wall_D80_s=float(wall_D80), limit=D3_FACTOR, why=[])


def signed_stats(idx):
    """D5 (§11-5): the signed maximum and minimum of d / b and the count above b."""
    if not idx:
        return dict(n=0, max=None, min=None, n_exceed=None, max_abs=None)
    q = [d_ / b_ for d_, b_ in idx.values()]
    return dict(n=len(q), max=max(q), min=min(q), max_abs=max(abs(x) for x in q), n_exceed=sum(1 for d_, b_ in idx.values() if abs(d_) > b_))


def d5(pairs_obs, pairs_dense, ref_obs=None, ref_dense=None):
    """D5 (reported, §10-5, §11-5): T - D160, D160 - D320, D320 - Q and T - H per population (OBS, each dense kind); 'decreasing' in a
    population if max |T - D160| > max |D160 - D320| there. pairs_*: {name: rows | dense values}. Codex's landed review, finding 2: a
    missing pair, a parser error (a duplicate key, a nonfinite value), a key set other than the reference comparison's (ref_obs /
    ref_dense: C_id - Q's) or a budget other than its frozen one makes that population 'report unread'."""
    need = ("T-D160", "D160-D320", "D320-Q", "T-H")
    out = {}
    pops, errs = {"OBS": {}}, {"OBS": []}
    for nm in need:
        if pairs_obs.get(nm) is None:
            pops["OBS"][nm] = None
            continue
        ix, w_ = obs_index(pairs_obs[nm])
        pops["OBS"][nm] = ix
        errs["OBS"] += [f"{nm}: {x}" for x in w_]
    for kd in D_KINDS:
        pops[kd], errs[kd] = {}, []
    for nm in need:
        if pairs_dense.get(nm) is None:
            for kd in D_KINDS:
                pops[kd][nm] = None
            continue
        ix, w_ = dense_index(pairs_dense[nm])
        for kd in D_KINDS:
            pops[kd][nm] = ix[kd]
            errs[kd] += [f"{nm}: {x}" for x in w_ if dense_kind_of_msg(x) in (None, kd)]
    refs = {"OBS": (obs_index(ref_obs)[0] if ref_obs is not None else None)}
    rd = dense_index(ref_dense)[0] if ref_dense is not None else None
    for kd in D_KINDS:
        refs[kd] = None if rd is None else rd[kd]
    for pop, by in pops.items():
        ref = refs[pop]
        for nm in need:
            if by[nm] and ref is not None:
                if set(by[nm]) != set(ref):
                    errs[pop].append(f"{nm}: {len(set(by[nm]) ^ set(ref))} keys differ from the reference population")
                errs[pop] += [f"{nm}: {x}" for x in same_budgets(by[nm], ref)]
        if any(by[nm] is None or not by[nm] for nm in need) or errs[pop]:
            out[pop] = dict(state="report unread", why=([nm for nm in need if not by.get(nm)] + errs[pop])[:10])
            continue
        st = {nm: signed_stats(by[nm]) for nm in need}
        out[pop] = dict(state="read", stats=st, sequence=("decreasing" if st["T-D160"]["max_abs"] > st["D160-D320"]["max_abs"] else "not decreasing"))
    return out


def r6(rows_T, rows_H):
    """R6 (§10-7, §10-10): the median of |T - Q| / |H - Q| over the OBS items with |H - Q| > b (rows: T - Q and H - Q); in [0.67, 1.5]: hit.
    Items where both differences are zero are excluded (none can be eligible)."""
    iT, wT = obs_index(rows_T)
    iH, wH = obs_index(rows_H)
    if wT or wH or set(iT) != set(iH) or same_budgets(iT, iH):
        return dict(score="unscored", why=(wT + wH)[:5] or ["the key sets or the budgets differ"])
    rs = sorted(abs(iT[kk][0]) / abs(iH[kk][0]) for kk in iH if abs(iH[kk][0]) > iH[kk][1])
    if not rs:
        return dict(score="unscored", why=["no eligible item"], n=0)
    med = float(np.median(rs))
    return dict(score=("hit" if R6_BAND[0] <= med <= R6_BAND[1] else "miss"), median=med, n=len(rs), band=list(R6_BAND))


def decision(D0, D4p, D1_, D2_, D3_):
    """§10-5: 'not read' if D0 or D4-primary fails or any of D1-D3 is unread; else 'supported' (D1, D2, D3 pass); else 'partial' (D3 and
    (D1 or D2)); else 'not supported'. Every failing clause is listed."""
    st = dict(D0=D0, D4_primary=D4p, D1=D1_, D2=D2_, D3=D3_)
    failing = [kk for kk, s_ in st.items() if s_ != "pass"]
    if D0 != "pass" or D4p != "pass" or "unread" in (D1_, D2_, D3_) or any(s_ not in ("pass", "fail") for s_ in (D1_, D2_, D3_)):
        row = "not read"
    elif D1_ == "pass" and D2_ == "pass" and D3_ == "pass":
        row = "supported"
    elif D3_ == "pass" and (D1_ == "pass" or D2_ == "pass"):
        row = "partial"
    else:
        row = "not supported"
    return dict(row=row, states=st, failing=failing)


def score_predictions(D0, D4p, D4s, D2_, wall, iters, r6_):
    """§4 as amended §10-10: R1 D0 holds; R2 D4 holds (primary and sensitivity) and every M47 chunk converges within 8 iterates; R3
    unscored; R4 D2's scored wall cells pass; R5 D80's wall <= 1.2 x C0's; R6 the median ratio in [0.67, 1.5]. Unread evidence: unscored."""
    sc = lambda ok: ("unscored" if ok is None else ("hit" if ok else "miss"))          # noqa: E731

    def all3(parts):
        """Three-valued AND: a False part makes the clause false; all True, true; else unknown (None)."""
        if any(x is False for x in parts):
            return False
        return True if parts and all(x is True for x in parts) else None
    tri = lambda st: None if st not in ("pass", "fail") else st == "pass"              # noqa: E731
    r1 = tri(D0)
    its = [(None if (iters or {}).get(a_) is None else int(iters[a_]) <= R2_ITER) for a_ in ("D80", "D160", "D320")]
    r2 = all3([tri(D4p), tri(D4s)] + its)
    r4 = None if (D2_ or {}).get("state") not in ("pass", "fail") else bool(D2_.get("wall_pass"))
    w0, w1 = (wall or {}).get("C0"), (wall or {}).get("D80")
    r5 = None if not (_finite(w0) and _finite(w1) and float(w0) > 0) else float(w1) <= R5_FACTOR * float(w0)
    return dict(R1=sc(r1), R2=sc(r2), R3="unscored (by design, §10-10)", R4=sc(r4), R5=sc(r5), R6=(r6_ or {}).get("score", "unscored"))


# ==== M47's books and the readers' three views (§10-2, §10-4, §11-2, §11-4) =================================================================
M47_KEYS = ("seg_capture", "seg_delivered", "seg_carry")


def m47_books(Z, ledger, tol_cap=TOL_CAP, tol_total=TOL_TOTAL):
    """§3 D4, §10-2, §10-5, §11-2: on one M47 run's coupled.npz arrays Z (with `network_inflow`, `fb_flag`) and its ledger: the shapes and
    finiteness; c_{k+1} = c_k + R_k - A_k per segment (to 1e-15 m^3); at every converged chunk §3's |R_k - D_k| <= tol_cap, with §1's
    D_k = A_k - c_k and §10-2's clipped target, i.e. the convergence residual |A_k - max(R_k + c_k, 0)| <= tol_cap (a plain |R_k - A_k| can
    reach 2 tol_cap on converged chunks); sum A = sum R + c_0 - c_N to 1e-12 m^3; no carry below -tol_cap at any chunk; |c_N| <= tol_cap per
    segment; the ledger's pending = sum c_N and pending0 = sum c_0; the network inflow per chunk = sum A; A >= 0."""
    why = [f"{kk} missing" for kk in M47_KEYS + ("network_inflow", "fb_flag") if kk not in Z]
    if why:
        return dict(pass_=False, why=why)
    R, A, C = (np.asarray(Z[kk], float) for kk in M47_KEYS)
    n1 = len(np.asarray(Z["network_inflow"]))
    if R.ndim != 2 or R.shape != A.shape or R.shape != C.shape or R.shape[0] != n1:
        return dict(pass_=False, why=[f"shapes {R.shape} {A.shape} {C.shape} for {n1} rows"])
    if not (np.all(np.isfinite(R)) and np.all(np.isfinite(A)) and np.all(np.isfinite(C))):
        return dict(pass_=False, why=["a nonfinite M47 value"])
    flag = np.asarray(Z["fb_flag"], bool)[1:]
    rec = float(np.abs(C[1:] - (C[:-1] + R[1:] - A[1:])).max()) if n1 > 1 else 0.0
    conv = ~flag
    res_ = np.abs(A[1:] - np.maximum(R[1:] + C[:-1], 0.0))                           # the convergence residual per chunk and segment
    gap = float(res_[conv].max()) if conv.any() else 0.0
    tot = float(abs(A[1:].sum() - (R[1:].sum() + C[0].sum() - C[-1].sum())))
    debt = float(C.min())
    end = float(np.abs(C[-1]).max())
    infl = float(np.abs(np.asarray(Z["network_inflow"], float)[1:] - A[1:].sum(axis=1)).max()) if n1 > 1 else 0.0
    led = ledger or {}
    pend = abs(float(led.get("pending", np.nan)) - float(C[-1].sum()))
    pend0 = abs(float(led.get("pending0", np.nan)) - float(C[0].sum()))
    for ok, msg in ((rec <= 1e-15, f"the carry recurrence off by {rec:.3g} m3"), (gap <= tol_cap, f"the convergence residual {gap:.3g} m3 above tol_cap at a converged chunk"),
                    (tot <= tol_total, f"the run's totals off by {tot:.3g} m3"), (debt >= -tol_cap, f"a carry of {debt:.3g} m3 below -tol_cap"),
                    (end <= tol_cap, f"a final carry of {end:.3g} m3"), (infl <= TOL_TOTAL, f"the network inflow off the delivered by {infl:.3g} m3"),
                    (pend <= 1e-15, f"the ledger's pending off the final carry by {pend!r}"), (pend0 <= 1e-15, f"the ledger's pending0 off c_0 by {pend0!r}"),
                    (float(A.min()) >= 0.0, "a negative delivery")):
        if not ok:
            why.append(msg)
    seg = dict(carry_max_m3=[float(x) for x in C.max(axis=0)], carry_min_m3=[float(x) for x in C.min(axis=0)],
               gap_max_m3=[float(x) for x in (np.abs(R[1:] - A[1:]).max(axis=0) if n1 > 1 else np.zeros(R.shape[1]))],
               residual_max_m3=[float(x) for x in (res_.max(axis=0) if n1 > 1 else np.zeros(R.shape[1]))],
               delivered_m3=[float(x) for x in A[1:].sum(axis=0)], captured_m3=[float(x) for x in R[1:].sum(axis=0)])
    return dict(pass_=not why, why=why, per_segment=seg, recurrence_m3=rec, converged_gap_m3=gap, total_m3=tot, carry_min_m3=debt, carry_end_m3=end,
                inflow_m3=infl, pending_m3=pend, pending0_m3=pend0, n_flagged=int(flag.sum()),
                tol=dict(recurrence_m3=1e-15, gap_m3=tol_cap, total_m3=tol_total, carry_m3=tol_cap, inflow_m3=TOL_TOTAL))


def series(A, handoff):
    """§11-4: an arm's three delivery series -- D (row k: delivered in chunk k), R (row k: captured in chunk k), c (row k: pending at
    boundary k). The lag: D = Pend[:-1], R = Pend[1:], c = Pend (W4b-2l's reconstruction, unchanged); M47: the archived seg_delivered[1:],
    seg_capture[1:], seg_carry."""
    if handoff == "lag":
        P_ = np.asarray(A["Pend"], float)
        return P_[:-1], P_[1:], P_
    Z = A["Z"]
    nr = np.asarray(A["Pend"]).shape[1]
    return (np.asarray(Z["seg_delivered"], float)[1:, :nr], np.asarray(Z["seg_capture"], float)[1:, :nr], np.asarray(Z["seg_carry"], float)[:, :nr])


def views(A, D, R, c):
    """§11-4: the three views of one arm's books, each with `Pend` in one meaning of W4b-2l's / W4b-2p's readers: 'D' (Pend[k] = delivered
    in chunk k), 'R' (Pend[k + 1] = captured in chunk k), 'c' (Pend[k] = pending at boundary k); every view with Cap = the prefix sum of R,
    Del = the prefix sum of D and the host's Sh = Cap_h - Cap. On a lag arm every view is the arm's own books, bit for bit."""
    n = D.shape[0]
    z_ = np.zeros((1, D.shape[1]))
    Cap = np.concatenate([z_, np.cumsum(R, axis=0)])
    Del = np.concatenate([z_, np.cumsum(D, axis=0)])
    host = dict(A["host"])
    host["Sh"] = host["Cap_h"] - Cap.sum(axis=1)
    pend = dict(D=np.concatenate([D, R[-1:] if n else z_]), R=np.concatenate([c[:1], R]), c=np.asarray(c, float))
    out = {}
    for nm, P_ in pend.items():
        B_ = dict(A)
        B_.update(Pend=P_, Cap=Cap, Del=Del, host=host, view=nm)
        out[nm] = B_
    return out


def _fix_m46(M, A, D, R, c):
    """§11-4: on an M47 arm the in-chunk books of W4b-2p's m46 (run on view D) carry Cap and the pending at M47's rates: Cap = Cap_k +
    f R_k, the pending c_k + f (R_k - D_k)."""
    for k_, rows in enumerate(M.get("chunks") or []):
        if rows is None:
            continue
        f_ = rows["f"]
        rows["Cap"] = A["Cap"][k_][None, :] + f_[:, None] * R[k_][None, :]
        rows["Pend"] = c[k_][None, :] + f_[:, None] * (R[k_] - D[k_])[None, :]
    return M


def gates_arm(A, cfg, src, handoff):
    """§11-5: W4b-2f's per-arm gates (W4b-2p's `gates`: Z0-Z3, Z4, Z5, Z7, Z8, Z11) on the views of §11-4 -- W4b-2l's book gates on view c
    with Z1 on view D and Z4 on view R; Z7 (m46) and Z11 on view D; Z8 on view R. A lag arm reads its own books in every view (its gates
    equal W4b-2p's). The pairs and the halves are not read (no R_h)."""
    if not A.get("ok"):
        base = l2.z_arm(A, cfg)
        return dict(pass_=False, why=list(base.get("why") or [])[:20], gates={}, views=None)
    D, R, c = series(A, handoff)
    V = views(A, D, R, c)
    base = l2.z_arm(V["c"], cfg)
    zD, zR = l2.z_arm(V["D"], cfg), l2.z_arm(V["R"], cfg)
    gates_ = dict(base["gates"], Z1=zD["gates"]["Z1"])
    z4, z5 = zR["z4"], base["z5"]
    ex = A.get("extras") or {}
    M = p.m46_arm(V["D"], ex, cfg)
    if handoff != "lag":
        M = _fix_m46(M, V["c"], D, R, c)
    z8 = p.z8_arm(V["R"], ex, cfg, src)
    bp = all(g_["pass_"] for g_ in gates_.values())
    z11 = p.z11_arm(V["D"], ex, cfg, dict(base, z5=z5))
    ok = bool(bp and z4["pass_"] and z5["pass_"] and M["z7"]["pass_"] and z8["pass_"] and z11["pass_"])
    why = [f"{kk}: {g_.get('why') or g_}" for kk, g_ in gates_.items() if not g_["pass_"]] + \
        [f"Z7: {x}" for x in M["z7"]["why"][:3]] + [f"Z8: {x}" for x in z8.get("why", [])[:3]] + [f"Z11: {x}" for x in z11.get("why", [])[:3]]
    if not z4["pass_"]:
        why.append(f"Z4: {z4.get('why')}")
    if not z5["pass_"]:
        why.append(f"Z5: {z5.get('why')}")
    A["M46"] = M
    try:                                                          # Codex's landed review, finding 1: Z9 on view c, reported apart (as W4b-2p's)
        z9 = p.z9_arm(V["c"], ex, cfg)
        z9 = dict(pass_=z9["pass_"], families=z9["families"], errors=z9.get("errors"))
    except Exception as err:                                       # noqa: BLE001 -- recorded: every family unread
        z9 = dict(pass_=False, families={f_: dict(pass_=False, max_m3=None, n=0, missing=0) for f_ in p.FAMILIES}, errors=[repr(err)])
    return dict(pass_=ok, why=why[:20], gates=p._with_tols(gates_), z4=dict(z4, tol=dict(capture_vs_W=p.TOL_CHUNK, sh_max=p.TOL_CHUNK)),
                z5=dict(z5, tol="exact (zero)"), z7=M["z7"], z8=z8, z11=z11, z9=z9,
                views=dict(base="c", Z1="D", Z4="R", Z7="D", Z8="R", Z9="c", Z11="D"),
                inapplicable=dict(halves="no R_h arm (W4b-2p's Z10)", pairs="W4b-2p's pairs are its own comparisons; this package's are W4b-2u's"),
                note="Z9 is reported apart from the per-arm Boolean, as W4b-2p's gates report it")


def stream_check(path, n_chunks):
    """§11-3, §11-5: the iterate stream complete -- every chunk 0..n-1 committed once, no partial (an uncommitted chunk's) record, the end
    event 'ok', no truncated line."""
    import w4b_ladder as w
    try:
        S_ = w.read_iterates_jsonl(path)
    except Exception as err:                                       # noqa: BLE001 -- recorded: unread
        return dict(pass_=False, why=[f"the stream is not read: {err!r}"])
    why = []
    ks = [int(x["k"]) for x in S_.get("commits") or []]
    if ks != list(range(int(n_chunks))):
        why.append(f"{len(ks)} chunk commits for {n_chunks} chunks")
    if S_.get("partial"):
        why.append(f"{len(S_['partial'])} records of uncommitted chunks")
    if not S_.get("complete") or (S_.get("end") or {}).get("status") != "ok":
        why.append(f"the stream's end: {(S_.get('end') or {}).get('status')!r}")
    if S_.get("truncated"):
        why.append("a truncated last line")
    return dict(pass_=not why, why=why, n_commits=len(ks), n_partial=len(S_.get("partial") or []))


def d4_arm(ev):
    """§11-5 D4's gate manifest for one arm (each item required; a missing item fails): reached t_end and not stopped; zero flagged chunks;
    the stream complete; strict M43; W4b-2f's Z gates (the views); W4b-2u's meter completeness and identities (V); M47's books (M47 arms)."""
    why = []
    req = dict(reached=ev.get("reached_t_b") is True, not_stopped=ev.get("stopped", "missing") is None, flags=ev.get("n_flagged") == 0,
               stream=(ev.get("stream") or {}).get("pass_") is True, M43=ev.get("M43") is True, Z=(ev.get("Z") or {}).get("pass_") is True,
               V=ev.get("V") is True)
    if ev.get("handoff") == "same":
        req["books"] = (ev.get("books") or {}).get("pass_") is True
    why = [kk for kk, ok in req.items() if not ok]
    return dict(pass_=not why, failing=why, items=req)


def d4(per_arm, arms):
    """D4 over a set of arms: 'pass' when every arm passes, 'fail' when one fails, 'unread' when one has no record."""
    if any(per_arm.get(a_) is None for a_ in arms):
        return "unread"
    return "pass" if all(per_arm[a_]["pass_"] for a_ in arms) else "fail"


# ==== the arm adapters (§10-4): W4b-2u's tables and readers for this package's arms =============================================================
_U_TABLES = ("SPLIT", "FR", "FH", "NSUB", "TOL", "M_DEADLINE_S", "STEPS_F4", "RETRIES_F4", "SMALL_F4", "PIECES_F4")


@contextlib.contextmanager
def as_u(prereg=False):
    """W4b-2u's module tables with this package's arms registered under their references' settings (§2: only the handoff differs), its
    stage and meter names (W4b2d_*), and -- with `prereg` (a run, a call, a meter) -- this package's prereg and extra keyword (native_handoff
    on M47 arms). The tables are changed in place and restored in place (every reference to them stays valid); W4b-2u's own arms are untouched."""
    tabs = [getattr(u, nm) for nm in _U_TABLES + ("STAGE_JSON", "CAP_MIN", "CHANGE", "ALLOWED_REC", "ALLOWED_CALL")] + [l2.M_ARM]
    prior = [{a_: tb[a_] for a_ in ARMS if a_ in tb} for tb in tabs]
    fns = {nm: getattr(u, nm) for nm in ("_m_key", "_m2_key", "_extra_kw", "PREREG")}
    try:
        for a_ in ARMS:
            r_ = REF[a_]
            for nm in _U_TABLES:
                tb = getattr(u, nm)
                if r_ in tb:
                    tb[a_] = copy.deepcopy(tb[r_])
            u.STAGE_JSON[a_] = STAGE_JSON[a_]
            u.CAP_MIN[a_] = CAP_MIN[a_]
            u.CHANGE[a_] = CHANGE[a_]
            u.ALLOWED_REC[a_] = set(u.ALLOWED_REC[r_])
            u.ALLOWED_CALL[a_] = set(u.ALLOWED_CALL[r_])
            l2.M_ARM[a_] = l2.M_ARM[r_]
        u._m_key = lambda a_: f"W4b2d_M_{a_}" if a_ in ARMS else fns["_m_key"](a_)
        u._m2_key = lambda a_: f"W4b2d_M2_{a_}" if a_ in ARMS else fns["_m2_key"](a_)
        if prereg:
            u.PREREG = PREREG

            def extra(rec):
                ex = fns["_extra_kw"](rec)
                hd = rec.get("native_handoff", "lag")
                if hd != "lag":
                    ex["native_handoff"] = hd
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
    """§2: the reference's W4b-2u record with this arm's names, prereg, change and cap; M47 arms carry native_handoff 'same'."""
    with as_u(prereg=True):
        rec = u._arm_record(arm)
    rec.update(ref=REF[arm], native_handoff=HANDOFF[arm])
    return rec


def _arm_run(out, arm, log=print):
    """W4b-2u's _arm_run (W4b-2j's, unchanged) on this arm's record; run_coupled receives native_handoff on M47 arms."""
    rec = arm_record(arm)
    with as_u(prereg=True):
        saved = u._arm_record
        u._arm_record = lambda _a: copy.deepcopy(rec)
        try:
            return u._arm_run(out, arm, log)
        finally:
            u._arm_record = saved


def capture_call(arm):
    """The run_coupled call a launch of `arm` makes (nothing runs); a reference arm (Cid, H, Q) through W4b-2u's own code."""
    if arm not in ARMS:
        return u.capture_call(arm)
    got = {}

    def fake(*a, **kw):
        got["call"] = z.call_record(a, kw)
        raise z.Captured()
    saved = j.w.run_coupled
    j.w.run_coupled = fake
    try:
        with tempfile.TemporaryDirectory() as td:
            try:
                _arm_run(td, arm, log=lambda *_a, **_k: None)
            except z.Captured:
                pass
    finally:
        j.w.run_coupled = saved
    if "call" not in got:
        raise RuntimeError(f"{arm}: no run_coupled call was made")
    return got["call"]


ALLOWED_DIFF = {"args.3", "kw.log_header.prereg", "kw.log_header.arm", "kw.log_header.change"}


def call_gate(arm, call, ref_call):
    """§2, §10-3: the arm's call equals its reference's apart from the run directory, the stream header's prereg, arm and change, and (M47
    arms) native_handoff = 'same'; each of those with the registered value."""
    allowed = ALLOWED_DIFF | ({"kw.native_handoff"} if HANDOFF[arm] != "lag" else set())
    d_ = z.call_diff(ref_call, call)
    why = [f"the call differs from {REF[arm]}'s outside the allowlist: {x}" for x in d_ if x not in allowed]
    fl_ = z._flat_call(call)
    exp = {"args.3": arm, "kw.log_header.prereg": PREREG, "kw.log_header.arm": arm, "kw.log_header.change": CHANGE[arm]}
    if HANDOFF[arm] != "lag":
        exp["kw.native_handoff"] = "same"
    elif "kw.native_handoff" in fl_:
        why.append("the lag arm passes native_handoff")
    for p_, v_ in exp.items():
        if fl_.get(p_) != json.dumps(z.canon(v_), sort_keys=True):
            why.append(f"{p_} is not the registered value")
    rf = z._flat_call(ref_call)
    if fl_.get("kw.wall_cap_s") != rf.get("kw.wall_cap_s") or fl_.get("kw.wall_cap_s") != json.dumps(z.canon(CAP_MIN[arm] * 60.0), sort_keys=True):
        why.append("the soft wall cap is not the reference's (§11-8)")
    return dict(pass_=not why, why=why, diff=d_, sha=z.call_sha(call), ref_sha=z.call_sha(ref_call))


# ==== power, disk, the deadline, the binding (§6, §10-12, §11-8) ================================================================================
def power():
    return POWER_FN() if POWER_FN is not None else u.power()


def power_gate(deviation, log=print):
    p_ = power()
    log(f"  power: {p_.get('source')}")
    if p_.get("source") != "AC" and not deviation:
        raise SystemExit("not on AC power: a launch on battery needs a logged W4b-2d §8 deviation and Arik's explicit authorization (§6)")
    return dict(p_, deviation=deviation)


def free_gb(path):
    if FREE_GB_FN is not None:
        return float(FREE_GB_FN(path))
    p_ = path
    while not os.path.exists(p_):
        p_ = os.path.dirname(p_)
    return shutil.disk_usage(p_).free / 1e9


def disk_rule(base_factory, path, min_gb=DISK_STOP_GB):
    """§11-8: the inherited chunk-end stop rule with the disk check added -- below `min_gb` free the run stops at the chunk end, the reason
    recorded; otherwise the inherited rule's answer, unchanged."""
    def factory(**kw):
        base = base_factory(**kw)

        def rule(k_, info):
            why = base(k_, info)
            if why:
                return why
            gb = free_gb(path)
            return f"disk: {gb:.1f} GB free, below {min_gb:.0f} GB (W4b-2d §11-8)" if gb < min_gb else None
        return rule
    return factory


def launch(cmd, deadline_s, poll_s=5.0, env=None, cwd=None, log=print):
    """§11-8: a child process under a hard deadline -- at the deadline the driver terminates its process group (SIGTERM, then SIGKILL
    after 30 s) and records it. Returns the exit code, the termination, the wall [s] from launch to exit."""
    t0 = time.perf_counter()
    pr = subprocess.Popen(cmd, cwd=cwd, env=env, start_new_session=True)
    killed, rc = False, None
    while True:
        rc = pr.poll()
        if rc is not None:
            break
        if time.perf_counter() - t0 >= deadline_s:
            killed = True
            log(f"  the deadline ({deadline_s:.0f} s): terminating the child (pid {pr.pid})")
            with contextlib.suppress(ProcessLookupError):
                os.killpg(pr.pid, signal.SIGTERM)
            try:
                rc = pr.wait(timeout=30)
            except subprocess.TimeoutExpired:
                with contextlib.suppress(ProcessLookupError):
                    os.killpg(pr.pid, signal.SIGKILL)
                rc = pr.wait()
            break
        time.sleep(min(poll_s, max(0.0, deadline_s - (time.perf_counter() - t0)) + 0.01))
    return dict(rc=rc, killed=killed, wall_s=time.perf_counter() - t0, deadline_s=float(deadline_s), pid=pr.pid)


def provenance():
    p_ = u.provenance()
    p_["driver_sha256"] = z._sha_file(os.path.abspath(__file__))
    p_["run_path_status"] = [x for x in h._git("status", "--porcelain", "--", *RUN_PATH).splitlines() if x.strip()]
    p_["exe_libs"] = exe_libs()
    return p_


def exe_libs():
    """§11-8: the ParFlow executable's linked libraries outside the system's, each by its sha256 (otool -L)."""
    pf = os.path.join(os.environ.get("PARFLOW_DIR", ""), "bin", "parflow")
    if not os.path.isfile(pf):
        return dict(error=f"no executable at {pf}")
    try:
        txt = subprocess.run(["otool", "-L", pf], capture_output=True, text=True).stdout
    except OSError as err:
        return dict(error=repr(err))
    libs = sorted({ln.strip().split(" (")[0] for ln in txt.splitlines()[1:] if ln.strip()})
    libs = [x for x in libs if not (x.startswith("/usr/lib/") or x.startswith("/System/"))]
    out = {}
    for x in libs:
        rp = os.path.realpath(x) if not x.startswith("@") else x
        out[x] = z._sha_file(rp) if os.path.isfile(rp) else None
    return dict(libs=out, n=len(out))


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
    fs.add(os.path.realpath(os.path.join(REPO, PREREG)))
    return sorted(fs)


def comparator_files():
    """§2: W4b-2u's archive read here -- the C_id, H and Q run and meter directories, their meters and records, W4b-2u E -- and the files
    W4b-2u's twin-side readers open (H32', stage A)."""
    fs = set()
    for d_ in ("Cid", "H", "Q", "M_Cid", "M_H", "M_Q", "M2_Q"):
        for dp, _dn, fn in os.walk(os.path.join(SRC_U, d_)):
            fs |= {os.path.join(dp, f_) for f_ in fn if os.path.isfile(os.path.join(dp, f_)) and not os.path.islink(os.path.join(dp, f_))}
    for pat in ("W4b2u_*.json", "M_Cid_meter.npz", "M_H_meter.npz", "M_Q_meter.npz", "M2_Q_meter.npz"):
        fs |= set(glob.glob(os.path.join(SRC_U, pat)))
    fs |= set(u.dry_read_paths())
    return sorted(os.path.realpath(p_) for p_ in fs)


def build_manifest():
    """§10-12, §11-8: the source closure, the comparators, the executable and its libraries, the configuration (the arms' records), hashed;
    W4b-2u E's sha256 against the registered prefix and suffix."""
    src = source_files()
    cmp_ = comparator_files()
    en = z.exe_now()
    e_path = os.path.join(SRC_U, "W4b2u_E.json")
    e_sha = z._sha_file(e_path) if os.path.isfile(e_path) else None
    recs = {a_: arm_record(a_) for a_ in ARMS}
    why = []
    if not (e_sha and e_sha.startswith(E_SHA[0]) and e_sha.endswith(E_SHA[1])):
        why.append(f"W4b-2u E's sha256 {e_sha} is not the registered {E_SHA[0]}...{E_SHA[1]}")
    libs = exe_libs()
    if libs.get("error") or any(x is None for x in (libs.get("libs") or {}).values()):
        why.append(f"the executable's libraries are not all hashed: {libs.get('error')}")
    return dict(pass_=not why, why=why, source=z.hash_files(src), comparators=z.hash_files(cmp_), exe=dict(ref=en, now=en), exe_libs=libs,
                config=dict(sha256=hashlib.sha256(json.dumps(z.canon(recs), sort_keys=True).encode()).hexdigest(), records=recs),
                E_sha256=e_sha, n_source=len(src), n_comparators=len(cmp_))


def manifest_verify(Mf):
    """Every file still has its sha256; the executable, its libraries and the configuration are unchanged."""
    allp = dict(Mf.get("source") or {})
    allp.update(Mf.get("comparators") or {})
    missing = sorted(p_ for p_ in allp if not os.path.isfile(p_))
    now = z.hash_files([p_ for p_ in allp if p_ not in missing])
    changed = sorted(p_ for p_, s_ in now.items() if s_ != allp[p_])
    en = z.exe_now()
    ew = [kk for kk in z.EXE_KEYS if en.get(kk) != ((Mf.get("exe") or {}).get("ref") or {}).get(kk)]
    lb = exe_libs()
    lw = [] if lb == Mf.get("exe_libs") else ["the executable's libraries differ"]
    cf = hashlib.sha256(json.dumps(z.canon({a_: arm_record(a_) for a_ in ARMS}), sort_keys=True).encode()).hexdigest()
    cw = [] if cf == (Mf.get("config") or {}).get("sha256") else ["the arms' records differ"]
    why = (["the manifest is empty"] if not allp else []) + ([f"{len(changed)} files changed (first {changed[0]})"] if changed else []) + \
        ([f"{len(missing)} files missing (first {missing[0]})"] if missing else []) + ([f"the executable differs: {ew}"] if ew else []) + lw + cw
    return dict(pass_=not why, why=why, changed=changed[:20], missing=missing[:20], n=len(allp), at=time.strftime("%Y-%m-%dT%H:%M:%S"))


# ==== the archive's records =====================================================================================================================
def _path(out, key):
    return os.path.join(out, key + ".json")


def _load(out, key):
    return fl._load_json(out, key)


def _save(out, key, rec):
    """A stage's JSON, written once (an existing one refuses)."""
    if os.path.exists(_path(out, key)):
        raise SystemExit(f"{key}.json exists (immutable): the stage is not re-run")
    os.makedirs(out, exist_ok=True)
    j._save(out, key, rec)


def _refuse(out, key):
    if os.path.exists(_path(out, key)):
        raise SystemExit(f"{key}.json exists (immutable): the stage is not re-run")


POST_HOC_2 = ("§8-2 (Arik's call, 2026-11-19, after the registered gate failed): this package's arms read D through W4b-2u's general deck gate "
              "(my reader defect: C_id's identity rule cannot hold for an M47 arm's run names); gate2 beside the registered gate; B2")


def b_key(out):
    """§8-2: the binding is B2's once B2 exists (a failed B2 refuses; B does not stand in for it)."""
    return "B2" if os.path.exists(_path(out, STAGE_JSON["B2"])) else "B"


def b_passed(out):
    key = b_key(out)
    B = _load(out, STAGE_JSON[key])
    if B is None or not B.get("all_pass"):
        raise SystemExit(f"{key} has not passed: nothing runs (§2, §8-2)")
    return B


def require_manifest(out, stage):
    """§10-12, §11-8: B's manifest verifies and the git HEAD, the run path's status and the driver equal B's, at a stage's start and end."""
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


def order_check(out, arm):
    """§10-12, §11-8: C0 first; D80 after C0's meter and D0 pass; D160 and D320 after D80's meter and D4-primary (the gate stage) pass; one
    arm at a time (no other arm's launch record open); the package's native allowance (16 h) not exceeded by this arm's cap."""
    if arm == "C0":
        pass
    elif arm == "D80":
        g_ = _load(out, STAGE_JSON["D0"])
        if g_ is None or g_.get("state") != "pass":
            raise SystemExit("D0 has not passed: D80 does not run (§10-12; a failure is a deviation and Arik's call)")
    else:
        g_ = _load(out, STAGE_JSON["gate2"]) or _load(out, STAGE_JSON["gate"])          # §8-2: gate2 beside a failed registered gate
        if g_ is None or g_.get("D4_primary") != "pass":
            raise SystemExit("D4-primary has not passed: D160 and D320 do not run (§11-5, §11-8, §8-2)")
    used = 0.0
    for a_ in ARMS:
        L_ = _load(out, STAGE_JSON[f"launch_{a_}"])
        if L_ is not None:
            used += float((L_.get("child") or {}).get("wall_s") or 0.0)
    if used + CAP_MIN[arm] * 60.0 > ALLOW_NATIVE_MIN * 60.0 + 1e-6:
        raise SystemExit(f"the native allowance: {used / 60:.0f} min used + {CAP_MIN[arm]} min > {ALLOW_NATIVE_MIN} min (§11-8)")
    return dict(native_used_s=used)


# ==== the runs (§2, §11-8): the parent launches the child under the deadline; the child runs the arm =============================================
LOCK = "W4b2d_running.lock"


def guarded_arm_run(out, arm, expected, log=print):
    """The launch, with the actual run_coupled call compared to the checked one before it runs (W4b-2u §2.3's guard)."""
    saved = j.w.run_coupled

    def guard(*a, **kw):
        d_ = z.call_diff(expected, z.call_record(a, kw))
        if d_:
            raise u.CallRefused(f"{arm}'s actual call differs from the checked call in {d_}")
        return saved(*a, **kw)
    j.w.run_coupled = guard
    try:
        return _arm_run(out, arm, log)
    finally:
        j.w.run_coupled = saved


def stage_child(out, arm, deviation=None, log=print):
    """Inside the child process: the arm's run in a fresh directory, W4b-2u's finish, the record; the chunk-end disk stop added to the
    inherited stop rule; the manifest verified at the start and the end; the timer from before the host's construction to after the arm's
    record is written (§11-8, D3)."""
    _refuse(out, STAGE_JSON[arm])
    wd = os.path.join(out, arm)
    if os.path.exists(wd):
        raise SystemExit(f"{wd} exists: a run directory is fresh (§6)")
    b_passed(out)
    order_check(out, arm)
    mv = require_manifest(out, arm)
    pw = power_gate(deviation, log)
    gb = free_gb(out)
    if gb < DISK_MIN_GB:
        raise SystemExit(f"{arm} refuses: {gb:.0f} GB free, fewer than {DISK_MIN_GB:.0f} GB (§10-12)")
    call = capture_call(arm)
    g = call_gate(arm, call, capture_call(REF[arm]))
    if not g["pass_"]:
        raise SystemExit(f"{arm} refuses: the call check fails: {g['why'][:3]}")
    prov = provenance()
    rec = None
    t0 = time.perf_counter()
    saved_rule = j.w.Coupler_stop_rule
    j.w.Coupler_stop_rule = disk_rule(saved_rule, out)
    try:
        rec, wd_ = guarded_arm_run(out, arm, call, log)
        rec.update(power=pw, provenance=prov, call_gate=g, manifest_check=mv, disk=dict(free_gb=gb, min_gb=DISK_MIN_GB, stop_gb=DISK_STOP_GB))
        with as_u():
            u._finish_u(rec, wd_, arm, log)
        rec["outcome"] = "ran"
    except BaseException as err:                                   # noqa: BLE001 -- recorded, then raised
        rec = dict(rec or {}, prereg=PREREG, arm=arm, power=pw, provenance=prov, call_gate=g, manifest_check=mv, outcome=f"error: {err!r}")
        rec["power_end"] = power()
        _save(out, STAGE_JSON[arm], rec)
        raise
    finally:
        j.w.Coupler_stop_rule = saved_rule
    rec["power_end"] = power()
    _save(out, STAGE_JSON[arm], rec)
    wall = time.perf_counter() - t0                                # D3's timer stops here (§11-8); the end check follows, outside it
    _save(out, STAGE_JSON[f"timer_{arm}"], dict(prereg=PREREG, arm=arm, stage_wall_s=wall, run_wall_s=rec.get("wall_s"),
                                                 manifest_end=manifest_verify(b_passed(out)["manifest"]),
                                                 note="from before the host's construction to after the arm's record is written (§11-8)"))
    log(f"  {arm}: reached t_b {rec.get('reached_t_b')}; flagged {rec.get('flagged')}; stopped {rec.get('stopped')}; {rec.get('wall_s', 0):.0f} s")


def stage_run(out, arm, deviation=None, log=print, child_cmd=None):
    """§10-12, §11-8: the order, the power, the disk and the manifest checked; one arm at a time (an exclusive lock); the child launched under
    caffeinate with the arm's hard deadline; at the deadline it is terminated and the arm is unread. The parent writes the arm's record only
    when the child wrote none, and the launch record in every case."""
    _refuse(out, STAGE_JSON[f"launch_{arm}"])
    _refuse(out, STAGE_JSON[arm])
    if os.path.exists(os.path.join(out, arm)):
        raise SystemExit(f"{os.path.join(out, arm)} exists: a run directory is fresh (§6)")
    b_passed(out)
    oc = order_check(out, arm)
    mv = require_manifest(out, f"run {arm}")
    pw = power_gate(deviation, log)
    gb = free_gb(out)
    if gb < DISK_MIN_GB:
        raise SystemExit(f"{arm} refuses: {gb:.0f} GB free, fewer than {DISK_MIN_GB:.0f} GB (§10-12)")
    lk = os.path.join(out, LOCK)
    try:
        fd = os.open(lk, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        raise SystemExit(f"{lk} exists: another arm is running (one at a time, §2)")
    os.write(fd, f"{arm} {os.getpid()}\n".encode())
    os.close(fd)
    try:
        cmd = child_cmd or (["caffeinate", "-s", "-i", sys.executable, os.path.abspath(__file__), "--stage", "child", "--arm", arm, "--out", out]
                            + (["--battery-deviation", deviation] if deviation else []))
        res = launch(cmd, CAP_MIN[arm] * 60.0, env=os.environ.copy(), cwd=HERE, log=log)
    finally:
        os.remove(lk)
    X = _load(out, STAGE_JSON[arm])
    if X is None:
        _save(out, STAGE_JSON[arm], dict(prereg=PREREG, arm=arm, launch=res, reached=[], reached_t_b=False,
                                         outcome=("terminated at the deadline (§11-8): unread" if res["killed"] else f"the child exited {res['rc']} without a record")))
    _save(out, STAGE_JSON[f"launch_{arm}"], dict(prereg=PREREG, arm=arm, child=res, order=oc, power=pw, power_end=power(), disk_before_gb=gb,
                                                  disk_after_gb=free_gb(out), manifest_check=mv, deviation=deviation, cmd=cmd))
    log(f"  {arm}: child rc {res['rc']}; killed {res['killed']}; {res['wall_s']:.0f} s")


# ==== the meters (§2: W4b-2u's M / M2 as the arm's reference) ======================================================================================
def stage_M(out, arm, deviation=None, log=print):
    """W4b-2u's stage_M for one arm under its reference's meter (M, or M2 with the no-solve terminal-step rule) and deadline; a fresh meter
    directory; the JSON written in every case."""
    kind = METER[arm]
    jkey = f"W4b2d_{kind}_{arm}"
    _refuse(out, jkey)
    md = os.path.join(out, f"{kind}_{arm}")
    if os.path.exists(md):
        raise SystemExit(f"{md} exists: a meter directory is fresh (§6)")
    b_passed(out)
    X = _load(out, STAGE_JSON[arm])
    if X is None:
        raise SystemExit(f"{arm} has not run")
    mv = require_manifest(out, f"{kind}_{arm}")
    ds = float(u.M_DEADLINE_S[REF[arm]])
    rec = dict(prereg=PREREG, arm=arm, kind=kind, power=power_gate(deviation, log), provenance=provenance(), deadline_s=ds, manifest_check=mv,
               rule=("W4b-2u §8-7's no-solve terminal-step rule (the reference's meter)" if kind == "M2" else "W4b-2u's registered meter"))
    wd = os.path.join(out, arm)
    try:
        if not X.get("reached"):
            rec["not_read"] = f"{arm} reached no endpoint"
            return
        try:
            zz = np.load(os.path.join(wd, "coupled.npz"), allow_pickle=True)
            t = np.asarray(zz["times"], float)
            rows = json.loads(str(zz["rows"]))
        except (OSError, KeyError, ValueError) as err:
            rec["not_read"] = f"{arm}: no ledger ({err!r})"
            return
        reach = max(float(e) for e in X["reached"])
        n = sum(1 for r_ in rows if float(r_["t0"]) + float(r_["dt"]) <= reach + 1e-9)
        t0 = time.perf_counter()
        deadline = u._clock() + ds
        try:
            g, reg = u._geom()
            with (u._no_solve_patch() if kind == "M2" else contextlib.nullcontext()):
                recs, meters, info = k.replay_set(out, f"{kind}_{arm}", wd, rows, n, 1.0, g, reg, True, deadline=deadline, clock=u._clock, log=log, booked=True)
        except Exception as err:                                   # noqa: BLE001 -- recorded; the JSON is written
            recs, meters, info = [], [], dict(deadline_hit=False, error=repr(err), n=n, n_done=0)
        if kind == "M2":
            rec["no_solve"] = u._no_solve_check(wd, md, recs)
        pad = [None] * max(0, n - len(recs))
        per = [None if x.get("stalled") else x.get("resid_ss_meter") for x in recs] + pad
        cR = [None if x.get("stalled") else x.get("c_R") for x in recs] + pad
        u.q._save_meters(os.path.join(out, f"{kind}_{arm}_meter.npz"), meters)
        eq = [bool((x.get("logs") or {}).get("equal")) for x in recs if not x.get("stalled")]
        rec.update(chunks=recs, info=info, n=n, metered=sum(1 for x in recs if not x.get("stalled")),
                   stalled=[x["k"] for x in recs if x.get("stalled")] + list(range(len(recs), n)), I1=u.q._gate_summary(recs, "I1"),
                   I2=u.q._gate_summary(recs, "I2"), resid_ss_to=u.q._to_endpoints(t, per), c_R_to=u.q._to_endpoints(t, cR),
                   steps=int(sum(int(x.get("steps") or 0) for x in recs)), norms=k.norm_gate([x.get("norms") for x in recs] + pad),
                   logs=dict(all_equal=bool(recs and len(eq) == n and all(eq)),
                             not_equal=[x["k"] for x in recs if not x.get("stalled") and not (x.get("logs") or {}).get("equal")]),
                   replay_wall_s=info.get("wall_s"), wall_s=time.perf_counter() - t0, cost_limited=bool(info.get("deadline_hit")))
        log(f"  {kind} {arm}: {rec['metered']} / {n}; {rec['wall_s']:.0f} s; I1 {rec['I1']['pass_']}; I2 {rec['I2']['pass_']}; logs {rec['logs']['all_equal']}; "
            f"norms {rec['norms']['state']}")
    finally:
        rec["power_end"] = power()
        rec["manifest_end"] = manifest_verify(b_passed(out)["manifest"])
        _save(out, jkey, rec)


# ==== D0, the identity (§10-8) =====================================================================================================================
ARM_EXEMPT = {"prereg", "tag", "arm", "change", "wall_s", "power", "power_end", "provenance", "call_gate", "manifest_check", "manifest_end", "disk",
              "moved_aside", "outcome", "baseline", "ref", "native_handoff"}
METER_EXEMPT = {"prereg", "arm", "kind", "rule", "stage", "post_hoc", "power", "power_end", "provenance", "manifest_check", "manifest_end", "wall_s",
                "replay_wall_s", "deadline_s"}
METER_INFO_EXEMPT = {"deadline", "wall_s", "moved_aside"}
METER_CHUNK_EXEMPT = {"wall_s", "limit_s"}


def _drop(x, keys):
    """A record without the exempt keys at any depth (§10-8: wall times, timestamps, provenance)."""
    if isinstance(x, dict):
        return {kk: _drop(w_, keys) for kk, w_ in x.items() if kk not in keys}
    if isinstance(x, list):
        return [_drop(w_, keys) for w_ in x]
    return x


def _cj(x):
    return json.dumps(z.canon(x), sort_keys=True)


def id_record(Xn, Xr, exempt=ARM_EXEMPT):
    """The decoded scientific record equal key for key, the exemptions dropped at every depth ('wall_s') and at the top (§10-8)."""
    a_, b_ = _drop({kk: w_ for kk, w_ in (Xn or {}).items() if kk not in exempt}, {"wall_s"}), _drop({kk: w_ for kk, w_ in (Xr or {}).items() if kk not in exempt}, {"wall_s"})
    bad = sorted(kk for kk in set(a_) | set(b_) if _cj(a_.get(kk, "<missing>")) != _cj(b_.get(kk, "<missing>")))
    return dict(pass_=bool(Xn and Xr and not bad), unequal=bad, compared=len(set(a_) | set(b_)))


def id_meter(Mn, Mr, npz_n, npz_r):
    """C0's meter against C_id's: the record (the exemptions dropped; per chunk its wall and limit) and every meter array, byte for byte."""
    def norm(M):
        M = {kk: w_ for kk, w_ in (M or {}).items() if kk not in METER_EXEMPT}
        if isinstance(M.get("info"), dict):
            M["info"] = {kk: w_ for kk, w_ in M["info"].items() if kk not in METER_INFO_EXEMPT}
        if isinstance(M.get("chunks"), list):
            M["chunks"] = [{kk: w_ for kk, w_ in c_.items() if kk not in METER_CHUNK_EXEMPT} for c_ in M["chunks"]]
        return M
    a_, b_ = norm(Mn), norm(Mr)
    bad = sorted(kk for kk in set(a_) | set(b_) if _cj(a_.get(kk, "<missing>")) != _cj(b_.get(kk, "<missing>")))
    arr = []
    try:
        zn, zr = np.load(npz_n, allow_pickle=True), np.load(npz_r, allow_pickle=True)
        arr = sorted(set(zn.files) ^ set(zr.files)) + [kk for kk in sorted(set(zn.files) & set(zr.files)) if not v._arr_eq(zn[kk], zr[kk])]
    except (OSError, ValueError) as err:
        arr = [f"not read: {err!r}"]
    return dict(pass_=bool(Mn and Mr and not bad and not arr), record_unequal=bad, arrays_unequal=arr[:20])


def id_series_exact(dn, dr):
    """coupled.npz key for key (no M47 key under the lag), every array equal in dtype, shape and bytes; the JSON records decoded with W4b-2v's
    timing exemption."""
    zn = np.load(os.path.join(dn, "coupled.npz"), allow_pickle=True)
    zr = np.load(os.path.join(dr, "coupled.npz"), allow_pickle=True)
    bad = sorted(set(zn.files) ^ set(zr.files))
    for kk in sorted(set(zn.files) & set(zr.files)):
        if kk in v._TIMING:
            jn, jr = json.loads(str(zn[kk])), json.loads(str(zr[kk]))
            for f_ in v._TIMING[kk]:
                jn.pop(f_, None)
                jr.pop(f_, None)
            ok = json.dumps(jn, sort_keys=True) == json.dumps(jr, sort_keys=True)
        else:
            ok = v._arr_eq(zn[kk], zr[kk])
        if not ok:
            bad.append(kk)
    return dict(pass_=not bad, compared=len(zr.files), unequal=bad[:20], m47_keys=[kk for kk in M47_KEYS if kk in zn.files])


def id_items(Pn, Pr, an, ar):
    """The OBS items (key, budget and value) and the dense samples equal, bit for bit (§10-8)."""
    def items(P, a_):
        out = {}
        for x in (P.get("P") or {}).get("items") or []:
            out[_cj([x.get("id"), x.get("level"), x.get("row"), x.get("e")])] = _cj([x.get("b"), x.get("comparable"), (x.get("values") or {}).get(a_)])
        return out
    a_, b_ = items(Pn, an), items(Pr, ar)
    bad = sorted(kk for kk in set(a_) | set(b_) if a_.get(kk) != b_.get(kk))
    dn, dr = Pn.get("dense"), Pr.get("dense")
    dbad = []
    if dn is None or dr is None:
        dbad.append("a dense record is missing")
    else:
        for kk in sorted(set(dn) | set(dr)):
            x_, y_ = dn.get(kk), dr.get(kk)
            if isinstance(x_, np.ndarray) or isinstance(y_, np.ndarray):
                if not (isinstance(x_, np.ndarray) and isinstance(y_, np.ndarray) and v._arr_eq(x_, y_)):
                    dbad.append(kk)
            elif _cj(x_) != _cj(y_):
                dbad.append(kk)
    return dict(pass_=bool(a_ and not bad and not dbad), n=len(b_), unequal=bad[:20], n_unequal=len(bad), dense_unequal=dbad[:20])


def d0_identity(out, src=None):
    """§10-8: C0 against W4b-2u's C_id -- iterates.json, coupled.npz, the checkpoints, every deck and press output, every step table, the
    stream (its header's prereg, arm, change and creation time exempt), the arm record, the meter, and the E items (OBS and dense)."""
    src = src or SRC_U
    dn, dr = os.path.join(out, "C0"), os.path.join(src, "Cid")
    g = {}
    for nm, fn in (("records", lambda: v._id_records(dn, dr)), ("series", lambda: id_series_exact(dn, dr)),
                   ("checkpoints", lambda: i._id_checkpoints_same(dn, dr)), ("natives", lambda: v._id_natives(dn, dr)),
                   ("logs", lambda: u._id_logs(dn, dr)), ("stream", lambda: u._id_stream(dn, dr)),
                   ("arm_record", lambda: id_record(_load(out, STAGE_JSON["C0"]), fl._load_json(src, u.STAGE_JSON["Cid"]))),
                   ("meter", lambda: id_meter(_load(out, _m_key("C0")), fl._load_json(src, "W4b2u_M_Cid"), _meter_npz(out, "C0"),
                                              os.path.join(src, "M_Cid_meter.npz"))),
                   ("items", lambda: id_items(part_d(out, "C0"), part_d(src, "Cid", ref=True), "C0", "Cid"))):
        try:
            g[nm] = fn()
        except Exception as err:                                   # noqa: BLE001 -- recorded: the part is unread, so D0 is not a pass
            g[nm] = dict(pass_=False, error=repr(err))
    why = [kk for kk, x in g.items() if not x.get("pass_")]
    return dict(state=("pass" if not why else "fail"), parts=g, failing=why,
                exempt=dict(arm=sorted(ARM_EXEMPT), meter=sorted(METER_EXEMPT), meter_info=sorted(METER_INFO_EXEMPT),
                            meter_chunk=sorted(METER_CHUNK_EXEMPT), stream=list(u._STREAM_FREE) + list(u._STREAM_HDR_FREE), series=dict(v._TIMING)))


def stage_D0(out, log=print):
    _refuse(out, STAGE_JSON["D0"])
    b_passed(out)
    if _load(out, STAGE_JSON["C0"]) is None or _load(out, _m_key("C0")) is None:
        raise SystemExit("C0 and its meter have not run: D0 is not read")
    mv = require_manifest(out, "D0")
    t0 = time.perf_counter()
    g = d0_identity(out)
    g.update(prereg=PREREG, manifest_check=mv, wall_s=time.perf_counter() - t0, manifest_end=manifest_verify(b_passed(out)["manifest"]))
    _save(out, STAGE_JSON["D0"], g)
    log(f"  D0: {g['state']}; failing {g['failing']}")


# ==== the evidence of one arm and E (§2, §10-4, §11-4, §11-5) ======================================================================================
def part_d(out, arm, ref=False):
    """One run's evidence through W4b-2u's _part_u (§10-4's adapters): this package's arms in `out` under their references' tables, their
    decks through W4b-2u's general deck gate (§8-2: C_id's identity rule cannot hold for an M47 arm's run names; C0's identity is D0's);
    a reference (ref=True: Cid, H, Q) in W4b-2u's archive as W4b-2u reads it."""
    with as_u():
        return u._part_u(out, arm)


def config_d(out):
    """W4b-2p's configuration with this package's arms: their meters (the selected one in `out`) and network substeps (their references')."""
    cfg = p.config()
    with as_u():
        meters = dict(cfg["meters"], **{a_: os.path.basename(u._meter_npz(out, a_)) for a_ in ARMS})
    return dict(cfg, meters=meters, nsub=dict(cfg["nsub"], **{a_: cfg["nsub"][REF[a_]] for a_ in ARMS}))


def load_d(out, arm, cfg, E_items=None):
    """W4b-2l's books and W4b-2p's extras of one arm in `out`; `E_items` (the arm's OBS items, from its part) feed Z9's class identities
    (Codex's landed review, finding 1)."""
    with as_u():
        A = l2.load_arm(os.path.join(out, arm), arm, cfg)
        A["extras"] = p.load_extras(A, cfg, out, E={arm: list(E_items or [])}) if A.get("ok") else dict(problems=list(A["problems"]), ret={},
                                                                                                     meter=None, E_items=[], states={}, piece0={},
                                                                                                     pieces=None, feedback=None)
    return A


def arm_evidence(out, arm, cfg=None, P=None):
    """D4's manifest items for one arm (§11-5): the record, the flags, the stream, strict M43, the Z gates on the views, V, M47's books."""
    cfg = cfg or config_d(out)
    X = _load(out, STAGE_JSON[arm]) or {}
    wd = os.path.join(out, arm)
    ev = dict(arm=arm, handoff=HANDOFF[arm], reached_t_b=X.get("reached_t_b"), stopped=X.get("stopped", "missing"),
              M43=(X.get("M43") or {}).get("pass_"))
    zp = os.path.join(wd, "coupled.npz")
    if not os.path.exists(zp):
        ev.update(n_flagged=None, stream=dict(pass_=False, why=["no run"]), Z=dict(pass_=False, why=["no run"]), V=None, books=None)
        return ev
    zz = np.load(zp, allow_pickle=True)
    Z = {kk: zz[kk] for kk in zz.files}
    n = len(np.asarray(Z["times"])) - 1
    ev["n_flagged"] = int(np.asarray(Z["fb_flag"], bool)[1:].sum())
    ev["fb_iters_max"] = int(np.asarray(Z["fb_iters"], int)[1:].max()) if n else None
    ev["stream"] = stream_check(os.path.join(wd, "iterates.jsonl"), n)
    P = P if P is not None else part_d(out, arm)
    try:
        A = load_d(out, arm, cfg, E_items=(P.get("P") or {}).get("items"))
        with as_u():
            ev["Z"] = gates_arm(A, cfg, out, HANDOFF[arm])
    except Exception as err:                                       # noqa: BLE001 -- recorded: Z unread, D4 fails
        ev["Z"] = dict(pass_=False, why=[f"not read: {err!r}"])
    ev["V"] = bool(P["V"][0])
    ev["V_why"] = list(P["V"][1])
    ev["books"] = m47_books(Z, json.loads(str(Z["coupler_ledger"]))) if HANDOFF[arm] == "same" else None
    ev["d4"] = d4_arm(ev)
    return ev


@contextlib.contextmanager
def _pair(nm, x, y_):
    """W4b-2l's and W4b-2p's comparison tables with one more labelled comparison (restored after)."""
    sc, sl, pc, pl = dict(l2.COMPARISONS), l2.LABELLED, dict(p.COMPARISONS), p.LABELLED
    try:
        l2.COMPARISONS[nm] = (x, y_)
        p.COMPARISONS = {nm: (x, y_)}
        l2.LABELLED = tuple(sl) + (nm,)
        p.LABELLED = l2.LABELLED
        yield
    finally:
        l2.COMPARISONS.clear()
        l2.COMPARISONS.update(sc)
        l2.LABELLED, p.COMPARISONS, p.LABELLED = sl, pc, pl


PATHWAY_REPORT = dict(first_wetting=list(range(14, 32)), cap_transition=[30, 31], onsets=[34, 35, 36, 37, 50, 51, 52, 53],
                      named_peaks=dict(row18=[44, 48], outlet=[60], row8=[74]), windows=[[32, 33], [62, 63, 64, 65], [68, 69, 70, 71], [73, 74, 75, 76]],
                      odd_halves=[74, 75, 76, 77, 78, 79], rain_off_dry_out="the boundaries after the storm (W4b-2p's §4 phases)")


def pathway_report(out, cfg, ev):
    """§10-11, §11-4 (reported, never a clause): W4b-2p's pathway reader on D80 - C0 through M47's views -- the parent boundaries with their
    fates, carry shares, regime and capture split, the canonical samples and the windows; 'report unread (applicability)' unless both arms'
    Z4 and Z5 pass, 'report unread' unless both arms' Z gates pass. The signed carry is a reconciliation balance, never water in transit."""
    if not all(a_ in ev for a_ in ("C0", "D80")):
        return dict(state="report unread", why=["C0 or D80 has not run"])
    zs = {a_: ev[a_].get("Z") or {} for a_ in ("C0", "D80")}
    if not all((zs[a_].get("z4") or {}).get("pass_") and (zs[a_].get("z5") or {}).get("pass_") for a_ in zs):
        return dict(state="report unread (applicability)", why=[f"{a_}: Z4 {(zs[a_].get('z4') or {}).get('why')} Z5 {(zs[a_].get('z5') or {}).get('why')}" for a_ in zs])
    if not all(zs[a_].get("pass_") for a_ in zs):
        return dict(state="report unread", why=[f"{a_}: {zs[a_].get('why')}" for a_ in zs])
    try:
        arms = {}
        for a_ in ("C0", "D80"):
            A = load_d(out, a_, cfg)
            D, R, c = series(A, HANDOFF[a_])
            Vc = views(A, D, R, c)["c"]
            with as_u():
                g_ = gates_arm(A, cfg, out, HANDOFF[a_])
            Vc.update(M46=A["M46"], Zbase=dict(pass_=g_["pass_"], gates=g_["gates"], z4=g_["z4"], z5=g_["z5"]))
            arms[a_] = (Vc, g_)
        Z = dict(arms={a_: dict(z7=g_["z7"], z11=g_["z11"]) for a_, (_A, g_) in arms.items()}, halves_full=[],
                 pairs={"L_TC0": l2.pair_check(arms["D80"][0], arms["C0"][0])})
        with _pair("L_TC0", "D80", "C0"):
            R_ = p.read_all_comparisons({a_: A_ for a_, (A_, _g) in arms.items()}, Z, cfg)
        c_ = R_["comparisons"]["L_TC0"]
        return dict(state=("read" if c_.get("state") == "read" else f"report unread ({c_.get('state')})"), comparison=c_, items=PATHWAY_REPORT,
                    note="the carry is a reconciliation balance, never water in transit (§11-4)")
    except Exception as err:                                       # noqa: BLE001 -- recorded: report unread
        return dict(state="report unread", why=[repr(err)])


def stage_gate(out, log=print, key="gate"):
    """§11-5: D4-primary on C0 and D80 (after D80's meter), before D160 and D320 run. §8-2: gate2 is the same reading under this package's
    deck rule, written beside the registered gate (which must exist)."""
    _refuse(out, STAGE_JSON[key])
    if key == "gate2" and _load(out, STAGE_JSON["gate"]) is None:
        raise SystemExit("the registered gate has not run: gate2 is written beside it (§8-2)")
    b_passed(out)
    for a_ in ("C0", "D80"):
        if _load(out, STAGE_JSON[a_]) is None or _load(out, _m_key(a_)) is None:
            raise SystemExit(f"{a_} and its meter have not run: the gate is not read")
    mv = require_manifest(out, "gate")
    cfg = config_d(out)
    ev = {a_: arm_evidence(out, a_, cfg) for a_ in ("C0", "D80")}
    st = d4({a_: ev[a_]["d4"] for a_ in ev}, ("C0", "D80"))
    rec = dict(prereg=PREREG, D4_primary=st, arms=ev, manifest_check=mv, manifest_end=manifest_verify(b_passed(out)["manifest"]), stage=key,
               post_hoc=(POST_HOC_2 if key == "gate2" else None), binding=b_key(out))
    _save(out, STAGE_JSON[key], rec)
    log(f"  {key}: D4-primary {st}; " + "; ".join(f"{a_} {ev[a_]['d4']['failing']}" for a_ in ev))


COMPARE = dict(T_Q=("D80", "Q"), C_Q=("Cid", "Q"), H_Q=("H", "Q"), T_H=("D80", "H"), T_D160=("D80", "D160"), D160_D320=("D160", "D320"),
               D320_Q=("D320", "Q"), T_C0=("D80", "C0"))
D5_PAIRS = {"T-D160": "T_D160", "D160-D320": "D160_D320", "D320-Q": "D320_Q", "T-H": "T_H"}


def _readable(c_):
    """A comparison reads only when complete (W4b-2u's state not 'incomplete' in its OBS and dense parts, §10-5's unread rule)."""
    return bool(c_ and c_.get("state") != "incomplete" and (c_.get("obs") or {}).get("state") != "incomplete"
                and (c_.get("dense") or {}).get("state") != "incomplete")


def readings(C, pt):
    """D1, D2, D5, R6 from the comparisons (§3, §10-5, §11-5); an incomplete input makes its clause unread."""
    ok = {nm: _readable(C.get(nm)) for nm in COMPARE}
    if ok["T_Q"] and ok["C_Q"]:
        o_ = d1_obs(C["T_Q"]["rows"], C["C_Q"]["rows"])
        dn = d1_dense(C["T_Q"]["dense_values"], C["C_Q"]["dense_values"])
        D1_ = dict(state=combine(o_["state"], dn["state"]), obs=o_, dense=dn)
        D2_ = d2(C["T_Q"]["rows"], C["C_Q"]["rows"], pt)
    else:
        D1_ = dict(state="unread", why=["T - Q or C_id - Q is incomplete"])
        D2_ = dict(state="unread", why=["T - Q or C_id - Q is incomplete"], cells={})
    D5_ = d5({k5: (C[nm]["rows"] if ok[nm] else None) for k5, nm in D5_PAIRS.items()},
             {k5: (C[nm]["dense_values"] if ok[nm] else None) for k5, nm in D5_PAIRS.items()},
             ref_obs=(C["C_Q"]["rows"] if ok["C_Q"] else None), ref_dense=(C["C_Q"]["dense_values"] if ok["C_Q"] else None))
    R6_ = r6(C["T_Q"]["rows"], C["H_Q"]["rows"]) if ok["T_Q"] and ok["H_Q"] else dict(score="unscored", why=["T - Q or H - Q is incomplete"])
    return dict(D1=D1_, D2=D2_, D5=D5_, R6=R6_, readable=ok)


def stage_E(out, log=print):
    """§2: the parts of every run arm and of C_id, H and Q; the comparisons through W4b-2u's reader; D4 per arm (the sensitivity arms
    included); D1, D2, D5 and R6."""
    _refuse(out, STAGE_JSON["E"])
    b_passed(out)
    ran = [a_ for a_ in ARMS if _load(out, STAGE_JSON[a_]) is not None]
    for a_ in ran:
        X = _load(out, STAGE_JSON[a_])
        if X.get("reached") and _load(out, _m_key(a_)) is None:
            raise SystemExit(f"{a_} reached an endpoint but its meter has not run")
    mv = require_manifest(out, "E")
    t0 = time.perf_counter()
    parts = {a_: part_d(out, a_) for a_ in ran}
    parts.update({r_: part_d(SRC_U, r_, ref=True) for r_ in ("Cid", "H", "Q")})
    with as_u():
        C = {nm: u._compare(parts, x, y_, 1.0, "same") for nm, (x, y_) in COMPARE.items()}
    cfg = config_d(out)
    ev = {a_: arm_evidence(out, a_, cfg, P=parts[a_]) for a_ in ran}
    pt = p._parent_times(cfg)
    R_ = readings(C, pt)
    pw_ = pathway_report(out, cfg, ev)
    slim = {nm: {kk: w_ for kk, w_ in c_.items() if kk not in ("dense_values", "exceed", "dense_maxima")} | dict(n_exceed_total=len(c_.get("exceed") or []))
            for nm, c_ in C.items()}
    runs = {a_: dict(complete=p_["complete"], acceptance=(p_["P"].get("acc") or {}).get("acceptance"), D={kk: p_["D"].get(kk) for kk in ("pass_", "why", "n_decks", "n_bad")},
                     V=p_["V"], M43=p_["P"].get("m43"), items=p_["P"].get("items"), dense_ids=len((p_["dense"] or {}).get("ids") or {}))
            for a_, p_ in parts.items()}
    rec = dict(prereg=PREREG, ran=ran, runs=runs, comparisons=slim, evidence=ev, readings=R_, pathway=pw_,
               D4_sensitivity=d4({a_: (ev.get(a_) or {}).get("d4") for a_ in ("D160", "D320")}, ("D160", "D320")),
               D4_primary=d4({a_: (ev.get(a_) or {}).get("d4") for a_ in ("C0", "D80")}, ("C0", "D80")),
               manifest_check=mv, wall_s=time.perf_counter() - t0, manifest_end=manifest_verify(b_passed(out)["manifest"]), units=UNITS,
               binding=b_key(out), deck_rule="W4b-2u's general deck gate for this package's arms (§8-2)")
    _save(out, STAGE_JSON["E"], rec)
    log(f"  E: D1 {R_['D1']['state']}; D2 {R_['D2']['state']}; D4 primary {rec['D4_primary']}, sensitivity {rec['D4_sensitivity']}; "
        f"R6 {R_['R6'].get('score')} ({R_['R6'].get('median')}); {rec['wall_s']:.0f} s")


UNITS = {"max_T, max_C, max_limit, max, min, max_abs, median, ratio": "multiples of the item's own budget b (d / b), or a ratio",
         "n_T, n_C, n_limit, n_exceed, n, k": "counts of items", "*_m3": "m^3 (1e-6 m^3 = 1 mL)", "*_s, wall_s, stage_wall_s": "s",
         "t, e": "d (the host clock)", "*_gb": "GB (1e9 bytes)"}


# ==== S, the decision and the predictions (§3, §4, §10-5, §10-10) ==================================================================================
def stage_S(out, log=print):
    _refuse(out, STAGE_JSON["S"])
    b_passed(out)
    E = _load(out, STAGE_JSON["E"])
    if E is None:
        raise SystemExit("E has not run")
    mv = require_manifest(out, "S")
    D0r = _load(out, STAGE_JSON["D0"]) or {}
    G = _load(out, STAGE_JSON["gate"]) or {}
    G2 = _load(out, STAGE_JSON["gate2"])
    T = {a_: (_load(out, STAGE_JSON[f"timer_{a_}"]) or {}).get("stage_wall_s") for a_ in ("C0", "D80")}
    D0s = D0r.get("state", "unread")
    D4reg = G.get("D4_primary", "unread")                         # the registered gate's reading
    D4p = D4reg if G2 is None else (E.get("D4_primary") if G2.get("D4_primary") == E.get("D4_primary") else "unread")
    D3_ = d3(T["C0"], T["D80"])
    R_ = E["readings"]
    D5u = E.get("D4_sensitivity") != "pass"
    iters = {a_: ((E.get("evidence") or {}).get(a_) or {}).get("fb_iters_max") for a_ in ("D80", "D160", "D320")}
    dec = decision(D0s, D4reg, R_["D1"]["state"], R_["D2"]["state"], D3_["state"])
    pr = score_predictions(D0s, D4reg, E.get("D4_sensitivity", "unread"), R_["D2"], T, iters, R_["R6"])
    ph = {}
    if G2 is not None:                                            # §8-2: the post hoc reading, beside the registered one
        ph = dict(decision_post_hoc=decision(D0s, D4p, R_["D1"]["state"], R_["D2"]["state"], D3_["state"]),
                  predictions_post_hoc=score_predictions(D0s, D4p, E.get("D4_sensitivity", "unread"), R_["D2"], T, iters, R_["R6"]), post_hoc=POST_HOC_2)
    rec = dict(prereg=PREREG, decision=dec, D0=D0s, D1=R_["D1"], D2=R_["D2"], D3=D3_, D4=dict(registered_gate=D4reg, post_hoc=(D4p if G2 is not None else None),
               primary_E=E.get("D4_primary"), sensitivity=E.get("D4_sensitivity"), gate2_record=(None if G2 is None else G2.get("D4_primary"))),
               D5=("report unread (D4-sensitivity)" if D5u else R_["D5"]), predictions=pr, fb_iters_max=iters, **ph,
               manifest_check=mv, manifest_end=manifest_verify(b_passed(out)["manifest"]), units=UNITS,
               means=("at the coarse interval, same-chunk delivery moves the named observables toward the finest lagged arm's by at least the "
                      "registered factors at a registered cost (§3); Q is a fixed comparator, not a converged reference (§9, §10-9)"))
    _save(out, STAGE_JSON["S"], rec)
    log(f"  S: registered {dec['row']}; failing {dec['failing']}; predictions {pr}"
        + (f"; post hoc {ph['decision_post_hoc']['row']}, {ph['predictions_post_hoc']}" if ph else ""))


# ==== B (§2: the tests and the source closure) ===============================================================================================
def stage_B(out, deviation=None, log=print, key="B"):
    """The package's test files, the network suite (the coupler and the ladder changed) and the cases suite; no test skipped in the
    package's files; then the manifest (the source closure clean in git). §8-2: B2 runs the package's test files only, after a check that
    the shared run path is unchanged since B (B's suite results stand), and rebuilds the manifest."""
    import concurrent.futures as cf
    import xml.etree.ElementTree as ET
    _refuse(out, STAGE_JSON[key])
    shared = None
    if key == "B2":
        B0 = _load(out, STAGE_JSON["B"])
        if B0 is None or not B0.get("all_pass"):
            raise SystemExit("B has not passed: B2 needs the registered B (§8-2)")
        shared = [x for x in h._git("diff", "--name-only", str((B0.get("provenance") or {}).get("git_head")), "--", *RUN_PATH).splitlines()
                  if x.strip() and not x.endswith("w4b2d.py")]
        if shared:
            raise SystemExit(f"B2 refuses: the shared run path changed since B ({shared[:3]}): every suite must run again (§8-2)")
    pw = power_gate(deviation, log)
    os.makedirs(out, exist_ok=True)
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
                          cases=(cases if key_ == "D" else None), wall_s=time.perf_counter() - t0)
    jobs = [("D", net_dir, list(TESTS))] + ([] if key == "B2" else [("network", net_dir, ["tests"] + [f"--ignore={t_}" for t_ in TESTS]), ("cases", HERE, ["."])])
    with cf.ThreadPoolExecutor(max_workers=len(jobs)) as ex:
        res = dict(f_.result() for f_ in [ex.submit(suite, *jb) for jb in jobs])
    for x, w_ in res.items():
        log(f"  B {x}: {w_['counts']}; rc {w_['returncode']}; {w_['wall_s']:.0f} s")
    tests_pass = bool(all(w_["returncode"] == 0 and w_["counts"]["failed"] == 0 for w_ in res.values()) and res["D"]["counts"]["skipped"] == 0
                      and res["D"]["cases"])
    mf, err = None, None
    try:
        for a_ in ARMS:
            capture_call(a_)                                       # every lazily imported module of the launch path is loaded
        mf = build_manifest()
        rel = [os.path.relpath(p_, REPO) for p_ in mf["source"]]
        dirty = [x for x in h._git("status", "--porcelain", "--", *rel).splitlines() if x.strip()]
        mf["dirty"] = dirty
        if dirty:
            mf["pass_"] = False
            mf["why"].append(f"the source closure is not clean in git: {dirty[:5]}")
    except Exception as e_:                                        # noqa: BLE001 -- recorded: B fails
        err = repr(e_)
    rec = dict(prereg=PREREG, power=pw, power_end=power(), provenance=prov, wall_s=time.perf_counter() - t0, results=res, tests_pass=tests_pass,
               manifest=mf, manifest_error=err, all_pass=bool(tests_pass and mf and mf.get("pass_")), stage=key, shared_since_B=shared,
               post_hoc=(POST_HOC_2 if key == "B2" else None))
    _save(out, STAGE_JSON[key], rec)
    log(f"  {key}: tests {tests_pass}; manifest {(mf or {}).get('pass_')} ({(mf or {}).get('n_source')} source, {(mf or {}).get('n_comparators')} comparators; "
        f"{(mf or {}).get('why')}; {err}); all pass {rec['all_pass']}")
    if not rec["all_pass"]:
        raise SystemExit(f"{key} failed: nothing runs (§2)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stage", required=True, choices=["B", "B2", "run", "child", "M", "D0", "gate", "gate2", "E", "S"])
    ap.add_argument("--arm", choices=list(ARMS))
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--battery-deviation", default=None)
    a = ap.parse_args()
    out = os.path.expanduser(a.out)
    dev = a.battery_deviation
    if a.stage in ("run", "child", "M") and not a.arm:
        raise SystemExit(f"--stage {a.stage} needs --arm")
    if a.stage in ("B", "B2"):
        stage_B(out, deviation=dev, key=a.stage)
    elif a.stage == "run":
        stage_run(out, a.arm, deviation=dev)
    elif a.stage == "child":
        stage_child(out, a.arm, deviation=dev)
    elif a.stage == "M":
        stage_M(out, a.arm, deviation=dev)
    elif a.stage == "D0":
        stage_D0(out)
    elif a.stage in ("gate", "gate2"):
        stage_gate(out, key=a.stage)
    elif a.stage == "E":
        stage_E(out)
    else:
        stage_S(out)


if __name__ == "__main__":
    main()
