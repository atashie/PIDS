#!/usr/bin/env python3
"""W4b-2s (docs/plans/2026-10-16-W4b-2s-area-candidate-prereg.md): the area candidate -- M36 'area' (Coupler(contact_override=
'area')), unchanged, as a candidate. Its contract is checked on W4b-2t's mock through a closure and a reopening at active and
inactive dry walls (L); then one paired window from t = 0 to t_b against W4b-2q's C2, everything else identical (W); the flags'
bounded diagnostic (F, only if W flags); H1's meter on W (M); the acceptance and the sensitivity W - C2 (E); the predictions.

    B        tests/test_w4b2s.py, the network and cases suites                                      -> W4b2s_B.json
    L        the mock: L0-L4 and the loop reading (§2.4, §3.1); L5: M38 on C2's archive              -> W4b2s_L.json
    W        C2's construction with contact_override 'area', t = 0 to t_b; W-C, W-I1 (§2.3, §3.2)        -> W4b2s_W.json
    F        only if W flags: the classification and the continuation at max_iter 24 (§2.5)          -> W4b2s_F.json
    M        H1's construction on W's accepted chunks; M-I1, M-I2 (§2.6)                              -> W4b2s_M.json (+ M_W_meter.npz)
    E        the acceptance A1-A10 (§3.4) and the sensitivity W - C2 (§3.5)                           -> W4b2s_E.json (+ W4b2s_E_histories.npz)
    summary  the predictions P1-P15 (§3.6)                                                           -> W4b2s_gates.json
    review   Codex's review (2026-10-18), archive only: the wall and far switches apart, R_k, reopening memory -> W4b2s_review.json

M38 (§2.2) is the package's one new construction: a read-only ledger over a run's checkpoints, coupled.npz and iterates. No
coupler, host or ladder code changes. Read only: W4b-2q's C2 and its JSONs; K_fo's coupled.npz (the forced schedule). Every run
directory is fresh (an existing one is moved aside); a JSON once written is not rewritten, and a stage refuses to run over one.
Stops (prereg §1): B fails -> nothing runs; L0 fails -> L reads nothing else (a §7 deviation, then `--attempt 2`); L5 fails -> L
reads 'not readable (ledger)'; L 'stop' -> no native stage; W-C fails -> W does not run; W-I1 fails -> F, M and E are not read.

    PARFLOW_DIR=~/parflow/install caffeinate -s -i .venv/bin/python parflow/cases/w4b2s.py --stage W --out ~/parflow-runs/w4b2s
"""
import argparse
import copy
import json
import math
import os
import sys
import time
from collections import Counter

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "network")))

import w4b_ladder as w                                             # noqa: E402
import w4b2 as w2                                                  # noqa: E402
import w4b2a as a                                                  # noqa: E402
import w4b2c as c                                                  # noqa: E402
import w4b2e as e                                                  # noqa: E402
import w4b2n as n2                                                 # noqa: E402
import w4b2q as q                                                  # noqa: E402
import w4b2r as r                                                  # noqa: E402
import w4b2t as t2                                                 # noqa: E402
import w4b1f_loam as fl                                            # noqa: E402

PREREG = "docs/plans/2026-10-16-W4b-2s-area-candidate-prereg.md"
OUT = os.path.expanduser("~/parflow-runs/w4b2s")
SRC_Q = q.OUT
SRC_C2 = os.path.join(SRC_Q, "C2")
KIND = "rc_fo"
RULE = "area"
ENDPOINTS, T_A, T_B, NROW = q.ENDPOINTS, q.T_A, q.T_B, q.NROW
LITRE = 1e-3
N_K = q.N_K
# §2.2, §3.1, §3.4: the tolerances
TOL_ID = 1e-12                                                     # M38's identity (L4, L5, A9)
TOL_STORE = 1e-12                                                  # L2: |part_dS(dry)| per closed chunk; the interval bound per chunk
TOL_PARTS = 1e-14                                                  # the parts' consistency (L4, A8)
TOL_BOOKS = 1e-9                                                   # A6: the network books' residual in total
TOL_GAP = 1e-12                                                    # A7: transfer_gap per retained segment
TOL_METERED = 1e-12                                                # A5: the metered identity
DOMAIN_MAX = 2.0 * LITRE / 3.0                                     # A6: the host domain residual (tau's minimum, 2 L, over 3)
L5_CHUNKS = 79                                                     # L5, A9: chunks 0-78 (F5: no checkpoint at t_b)
C2_FIRST_U0 = (62, 0, 1)                                           # F4
C2_FLAGGED = (64, 66, 71)
CAP_MIN = dict(L=30, W=120, F=120, M=15)                           # §5 (soft)
F_MAX_ITER = 24                                                    # §2.5
# §2.4: the mock. q [m^3/d per segment], n_on and n_off set at B from the registered/inactive run's retained u_sum (§7 deviation 1)
MOCK_Q, MOCK_N_ON, MOCK_N_OFF = 0.6, 8, 10
MOCK_F0 = 0.75                                                     # V0 = 0.75 V_max (U > 0; the mock's V_thr is 0.798 V_max)
SWEEP_F0 = 0.8                                                     # W4b-2t's drain-down start
PSI_ACTIVE = -0.02                                                 # the active prep [m], wetter than h_ae,f = -0.069 m
SWEEP_D = (1e-10, 1e-9, 1e-8)                                      # [m^3]
D1, D2 = 1e-10, 1e-9
N_MIN = 3                                                          # L0: closed >= 3 chunks, then open >= 3
PREPS = ("active", "inactive")
SWEEP_PREPS = ("active", "inactive", "wet_dry")
RULES = ("area", "registered")
WT_ED_8_1 = -3.721382977323e-4                                     # W4b-2t record §8.1: Ed(V_thr - 1e-10) on the wet/dry prep
# §2.3 gate W-C: the run record's fields that do not name the package, and the run's configuration ('the coupled header',
# §7 deviation 2): run_coupled's out carries no contact_override; W's record carries it apart
WC_FIELDS = ("feedback", "schedule", "rain_schedule", "extra_switches", "t_end", "host_tol_factor", "cap_min", "stop_flagged",
             "correction_wall", "window")
COUPLED_HEADER = ("mapping", "submodel_dt_frac", "refine", "elevation", "host_tol_factor", "capacity_law", "min_chunk_frac", "contact",
                  "seal_footprint", "profile", "picard", "drain_down", "t_end")
# §3.6: the registered numbers
P10_U0, P10_ABOVE = 99, 304.3e-6
P11_MAX = 1.284 * LITRE
P12_CONTACT, P12_IV = 138.01 * LITRE, 93.83 * LITRE
P13_MAX = 1.0 * LITRE
P14_LAST = 0.20832
OK_P15 = ("identical", "≤ τ/3", "τ/3 to τ")
STAGE_JSON = dict(B="W4b2s_B", L="W4b2s_L", W="W4b2s_W", F="W4b2s_F", M="W4b2s_M", E="W4b2s_E", summary="W4b2s_gates")
_MISSING = "<missing>"


# ==== M38 (prereg §2.2): the accepted-state contact ledger -- pure ===========================================================
def closed_flags(U, Vmid):
    """§2.2: a segment is closed at a state when the band has no dry thickness (U <= 0) and its midpoint volume is positive."""
    return (np.asarray(U, float) <= 0.0) & (np.asarray(Vmid, float) > 0.0)


def _closed_runs(col):
    """The maximal runs of closed chunks in one segment's series: [(start, end exclusive)]."""
    out, k, n = [], 0, len(col)
    while k < n:
        if col[k]:
            s0 = k
            while k < n and col[k]:
                k += 1
            out.append((s0, k))
        else:
            k += 1
    return out


def transitions(closed, t, Ed, F_dry, S_d=None, psi_d=None, L=None, tol=TOL_STORE):
    """§2.2: closures (open at k - 1, closed at k) and reopenings (closed at k - 1, open at k) per segment, with the open side's
    accepted Ed and F_dry (rates; chunk k - 1 for a closure, k for a reopening); the closed intervals with their duration, the
    dry storage and psi profile at the closure (the start of the first closed chunk) and the reopening (the start of the first open
    chunk), L |S_d(reopening) - S_d(closure)| against tol x the interval's chunks (None unless both ends are checkpointed)."""
    closed = np.asarray(closed, bool)
    n, m = closed.shape
    t = np.asarray(t, float)
    n_ck = 0 if S_d is None else len(S_d)
    cls, ros, ivs = [], [], []
    for j in range(m):
        for s0, e0 in _closed_runs(closed[:, j]):
            from_start, open_end = s0 == 0, e0 >= n
            if not from_start:
                cls.append(dict(seg=j, k=s0, t=float(t[s0]), k_open=s0 - 1, Ed_open=float(Ed[s0 - 1][j]), F_dry_open=float(F_dry[s0 - 1][j])))
            if not open_end:
                ros.append(dict(seg=j, k=e0, t=float(t[e0]), k_open=e0, Ed_open=float(Ed[e0][j]), F_dry_open=float(F_dry[e0][j])))
            x = dict(seg=j, start=s0, end=(None if open_end else e0), from_start=from_start, open_end=open_end,
                     chunks=(None if open_end else e0 - s0), days=(None if open_end else float(t[e0] - t[s0])))
            if not open_end and e0 < n_ck:
                lo, hi = float(S_d[s0][j]), float(S_d[e0][j])
                LdS = float(L[j]) * abs(hi - lo)
                x.update(S_d_close=lo, S_d_open=hi, L_dS=LdS, bound=tol * (e0 - s0), within=bool(LdS <= tol * (e0 - s0)),
                         dpsi_max=(None if psi_d is None else float(np.abs(np.asarray(psi_d[e0][j]) - np.asarray(psi_d[s0][j])).max())))
            else:
                x.update(S_d_close=(float(S_d[s0][j]) if s0 < n_ck else None), S_d_open=None, L_dS=None, bound=None, within=None, dpsi_max=None)
            ivs.append(x)
    return dict(closures=cls, reopenings=ros, intervals=ivs)


def ledger(inp, tol=TOL_ID, tol_store=TOL_STORE):
    """M38 on prepared inputs (`inputs_from`). inp: L, P = 2D + w (m,); t (n + 1,) the boundary times; per accepted chunk (n, m):
    w, S, U (the retained wet fraction and layer sums), Vmid (the retained V_mid_in), Ed, Ew, F_dry (accepted rates), Q_dry,
    F_dry_vol, dS_wet, dS_dry (the parts' volumes), dS_sub; S_w, S_d (n_ck, m) per unit axial length at the starts of chunks
    0..n_ck-1; optional psi_d (n_ck, m, cells), sk, uk (n, m, band layers), psi_far, psi_far_dry, contact_dry, endpoints.

    I_k = L [w_k S_w(end k) + (1 - w_k) S_d(end k)], A_k = dS_wet + dS_dry, R_k = L (w_k - w_(k-1)) (S_w(start k) - S_d(start k))
    with w_(-1) = w_0; the identity I_k - I_(k-1) = A_k + R_k holds by algebra when the inputs agree, so it checks the storages
    restored from the checkpoints against the booked part changes, on every chunk with both ends checkpointed."""
    L = np.asarray(inp["L"], float)
    PL = np.asarray(inp["P"], float) * L
    t = np.asarray(inp["t"], float)
    w_ = np.asarray(inp["w"], float)
    n, m = w_.shape
    S_, U_ = np.asarray(inp["S"], float), np.asarray(inp["U"], float)
    closed = closed_flags(U_, inp["Vmid"])
    S_w, S_d = np.asarray(inp["S_w"], float), np.asarray(inp["S_d"], float)
    n_ck = S_w.shape[0]
    dSw, dSd, dSs = (np.asarray(inp[k], float) for k in ("dS_wet", "dS_dry", "dS_sub"))
    A = dSw + dSd
    n_R = min(n, n_ck)
    w_prev = np.vstack([w_[:1], w_[:-1]])
    R = L * (w_[:n_R] - w_prev[:n_R]) * (S_w[:n_R] - S_d[:n_R])
    n_id = max(min(n, n_ck - 1), 0)
    I = L * (w_[:n_id] * S_w[1:n_id + 1] + (1.0 - w_[:n_id]) * S_d[1:n_id + 1])
    I_m1 = L * (w_[0] * S_w[0] + (1.0 - w_[0]) * S_d[0])
    I_prev = np.vstack([I_m1[None, :], I[:-1]])[:n_id]
    res = I - I_prev - A[:n_id] - R[:n_id]
    ab = np.abs(res)
    identity = dict(max_abs=(float(ab.max()) if ab.size else 0.0), chunks=int(n_id), tol=tol,
                    at=([int(x) for x in np.unravel_index(int(np.argmax(ab)), ab.shape)] if ab.size else None),
                    by_segment=(ab.max(axis=0).tolist() if ab.size else None))
    R_cum = {}
    for e_ in inp.get("endpoints") or ():
        hit = np.flatnonzero(np.abs(t - e_) <= r.EPS_T)
        if hit.size:
            i = int(hit[0])
            R_cum[str(e_)] = float(R[:i].sum()) if i <= n_R else None
    share = np.array([[a.wet_share_L47(float(x)) for x in row] for row in w_]) if w_.size else w_
    areas = dict(wet=(w_ * PL).tolist(), wet_L47=(share * w_ * PL).tolist(), dry_active=np.where(U_ > 0.0, (1.0 - w_) * PL, 0.0).tolist(),
                 inactive=np.where(closed, (1.0 - w_) * PL, 0.0).tolist())
    recv = None
    if inp.get("sk") is not None:
        sk, uk = np.asarray(inp["sk"], float), np.asarray(inp["uk"], float)
        Ss, Us = sk.sum(axis=-1), uk.sum(axis=-1)
        dt = np.diff(t)[:n]
        Ew_, Ed_ = np.asarray(inp["Ew"], float), np.asarray(inp["Ed"], float)
        fw = np.where(Ss > 0.0, Ew_ / np.where(Ss > 0.0, Ss, 1.0), 0.0)
        fd = np.where(Us > 0.0, Ed_ / np.where(Us > 0.0, Us, 1.0), 0.0)
        recv = dict(layers=inp.get("layers"), wet=(fw[..., None] * sk * dt[:, None, None]).sum(axis=(0, 1)).tolist(),
                    dry=(fd[..., None] * uk * dt[:, None, None]).sum(axis=(0, 1)).tolist(), layer_47=0.0,
                    s_sum_mismatch=float(np.abs(Ss - S_).max()), u_sum_mismatch=float(np.abs(Us - U_).max()))
    bnd = None
    if inp.get("contact_dry") is not None:
        cw, ow = Counter(), Counter()
        for k in range(n):
            for j in range(m):
                v = inp["contact_dry"][k][j]
                if v is not None:
                    (cw if closed[k, j] else ow)[v] += 1
        pfd = inp.get("psi_far_dry")
        bnd = dict(closed_wall=dict(cw), open_wall=dict(ow),
                   closed_far_finite=(None if pfd is None else int(np.isfinite(np.asarray(pfd, float)[closed]).sum())))
    Qd, Fdv = np.asarray(inp["Q_dry"], float), np.asarray(inp["F_dry_vol"], float)
    fails = []
    for k, j in zip(*np.nonzero(closed)):
        if not (Qd[k, j] == 0.0 and Fdv[k, j] == 0.0 and abs(dSd[k, j]) <= tol_store):
            fails.append(dict(k=int(k), seg=int(j), Q_dry=float(Qd[k, j]), F_dry=float(Fdv[k, j]), dS_dry=float(dSd[k, j])))
    cc = dict(checked=int(closed.sum()), n_failures=len(fails), failures=fails[:50], pass_=not fails,
              max_abs_dS_dry=(float(np.abs(dSd[closed]).max()) if closed.any() else 0.0))
    tr = transitions(closed, t, np.asarray(inp["Ed"], float), np.asarray(inp["F_dry"], float), S_d=S_d, psi_d=inp.get("psi_d"), L=L, tol=tol_store)
    return dict(n=int(n), n_ck=int(n_ck), identity=identity, R=R.tolist(), R_total=float(R.sum()), R_abs_total=float(np.abs(R).sum()),
                R_by_segment=R.sum(axis=0).tolist(), R_abs_by_segment=np.abs(R).sum(axis=0).tolist(), R_cum_to=R_cum, I=I.tolist(),
                parts_consistency=float(np.abs(A - dSs).max()) if A.size else 0.0, closed=closed.tolist(), closed_count=int(closed.sum()),
                areas=areas, areas_total={k: np.asarray(v, float).sum(axis=1).tolist() for k, v in areas.items()}, receiving=recv,
                boundaries=bnd, closed_chunks=cc, transitions=tr)


def _f(x, j):
    return 0.0 if x is None or x[j] is None else float(x[j])


def iterate_ledger(records, sids):
    """§2.2 over every iterate record: the crossings (consecutive iterates of one attempt whose segment changes into or out of
    'U = 0', W4b-2q's wet_branch) with the open side's Ed; the closed segment-iterates (U <= 0, V_mid_in > 0) with their dry wall
    and Ed, Ed_proposal (L2's first condition); W4b-2t's dry_wall_activity."""
    by = {}
    for x in records:
        by.setdefault((int(x["k"]), int(x["attempt"])), []).append(x)
    br = lambda x, j: q.wet_branch(float(x["u_sum"][j]), float(x["s_sum"][j]))
    cross = []
    for (k, at), rs in sorted(by.items()):
        rs = sorted(rs, key=lambda x: int(x["it"]))
        for x0, x1 in zip(rs, rs[1:]):
            for j in range(len(x0["u_sum"])):
                b0, b1 = br(x0, j), br(x1, j)
                if not t2._across(b0, b1):
                    continue
                op = x1 if b0 == "U = 0" else x0
                cross.append(dict(k=k, attempt=at, it=int(x0["it"]), seg=j, sid=sids[j], direction=("into U = 0" if b1 == "U = 0" else "out of U = 0"),
                                  Ed_open=_f(op["Ed"], j), Ed_proposal_open=_f(op.get("Ed_proposal"), j), contact_dry_open=op["contact_dry"][j],
                                  V_from=float(x0["V_mid_in"][j]), V_to=float(x1["V_mid_in"][j])))
    checked, fails = 0, []
    for x in records:
        for j, u in enumerate(x["u_sum"]):
            if float(u) <= 0.0 and float(x["V_mid_in"][j]) > 0.0 and x["contact_dry"][j] is not None:
                checked += 1
                edp = x.get("Ed_proposal")
                if not (x["contact_dry"][j] == "noflow" and float(x["Ed"][j]) == 0.0 and edp is not None and float(edp[j]) == 0.0):
                    fails.append(dict(k=int(x["k"]), attempt=int(x["attempt"]), it=int(x["it"]), seg=j))
    return dict(crossings=cross, n_crossings=len(cross), crossing_chunks=sorted({x["k"] for x in cross}),
                closed_iterates=dict(checked=checked, failures=fails[:50], passes=not fails), closed_iterate_failures=len(fails),
                activity=t2.dry_wall_activity(records))


# ---- the inputs (the archive or the mock run; read only) ------------------------------------------------------------------------
class StorageReader:
    """M38's reader (§2.2): copies of a coupler's wet and dry sub-models, used only to restore a checkpoint's states and read
    `.storage` (per unit axial length) and the dry psi profile; and the coupler's layer_weights (pure: its offsets are put back)."""

    def __init__(self, cpl):
        self.c = cpl
        self.segs = [s for s in cpl.net.segments if s.sid in cpl.subs]
        self.wet = {s.sid: copy.deepcopy(cpl.subs[s.sid]) for s in self.segs}
        self.dry = {s.sid: copy.deepcopy(cpl.dry[s.sid]) for s in self.segs}
        self.band = [int(b) for b in getattr(cpl.host, "band", [])]

    def storages(self, ck):
        sw, sd, pd = [], [], []
        for s in self.segs:
            m_ = self.wet[s.sid]
            m_.restore(ck["subs"][s.sid])
            sw.append(float(m_.storage))
            md = self.dry[s.sid]
            md.restore(ck["dry"][s.sid])
            sd.append(float(md.storage))
            pd.append(np.array(md.psi, float))
        return sw, sd, pd

    def weights(self, Vmid):
        cpl = self.c
        keep = (getattr(cpl, "_off_wet", None), getattr(cpl, "_off_dry", None))
        sk, uk = [], []
        for k in range(Vmid.shape[0]):
            row_s, row_u = [], []
            for j, s in enumerate(self.segs):
                s_, u_, _p = cpl.layer_weights(s, float(Vmid[k, j]))
                row_s.append(np.array(s_, float))
                row_u.append(np.array(u_, float))
            sk.append(row_s)
            uk.append(row_u)
        cpl._off_wet, cpl._off_dry = keep
        return np.array(sk), np.array(uk)

    def v_thr(self):
        """V_thr per segment (W4b-2t's bisection on the code's own U)."""
        cpl = self.c
        keep = (getattr(cpl, "_off_wet", None), getattr(cpl, "_off_dry", None))
        U_of = lambda j, V: float(cpl.layer_weights(self.segs[j], V)[1].sum())
        out = [t2.v_thr(U_of, j, self.segs[j].V_max)["V_thr"] for j in range(len(self.segs))]
        cpl._off_wet, cpl._off_dry = keep
        return out


def retained_by_chunk(records, n):
    ret = {}
    for x in records:
        if x.get("retained"):
            k = int(x["k"])
            if k in ret:
                raise ValueError(f"chunk {k}: two retained records")
            ret[k] = x
    missing = [k for k in range(n) if k not in ret]
    if missing:
        raise ValueError(f"no retained record for chunks {missing[:10]}")
    return ret


def inputs_from(z, records, cks, reader, endpoints=ENDPOINTS):
    """M38's inputs from a run's series (z: coupled.npz, or a dict of the same keys), its iterate records and its chunk-start
    checkpoints (cks[k] = the start of chunk k)."""
    segs = reader.segs
    t = np.asarray(z["times"], float)
    n = t.size - 1
    ret = retained_by_chunk(records, n)
    names = [str(x) for x in np.asarray(z["part_names"], dtype=object)]
    iw = [names.index(f"wet:{s.sid}") for s in segs]
    idr = [names.index(f"dry:{s.sid}") for s in segs]
    row = lambda key: np.asarray(z[key], float)[1:]
    dt = np.diff(t)[:, None]
    pdS, pQ, pF = row("part_dS"), row("part_Q"), row("part_F")
    Vmid = np.array([[float(v) for v in ret[k]["V_mid_in"]] for k in range(n)])
    st = [reader.storages(ck) for ck in cks]
    sk, uk = reader.weights(Vmid)
    return dict(L=[float(s.L) for s in segs], P=[float(2 * s.D + s.w) for s in segs], t=t, w=row("seg_wet_frac"), S=row("seg_s_sum"),
                U=row("seg_u_sum"), Vmid=Vmid, Ed=row("seg_dry"), Ew=row("seg_wet"), F_dry=pF[:, idr] / dt, Q_dry=pQ[:, idr], F_dry_vol=pF[:, idr],
                dS_wet=pdS[:, iw], dS_dry=pdS[:, idr], dS_sub=row("seg_dS_sub"), S_w=np.array([x[0] for x in st]), S_d=np.array([x[1] for x in st]),
                psi_d=np.array([x[2] for x in st]), sk=sk, uk=uk, psi_far=row("seg_psi_far"), psi_far_dry=row("seg_psi_far_dry"),
                contact_dry=[ret[k]["contact_dry"] for k in range(n)], endpoints=endpoints, layers=reader.band)


MOCK_Z = ("times", "seg_dS_sub", "seg_wet", "seg_dry", "seg_far", "seg_wet_frac", "seg_s_sum", "seg_u_sum", "seg_psi_far", "seg_psi_far_dry",
          "V_seg", "part_dS", "part_Q", "part_F", "part_src", "fb_flag", "fb_iters", "fb_resid")


def mock_z(cpl, res):
    """A mock run's series in coupled.npz's form (M28's and M38's input)."""
    z = {k: np.asarray(getattr(res, k)) for k in MOCK_Z}
    z["part_names"] = np.array(cpl.part_names, dtype=object)
    return z


def mock_inputs(cpl, res, cks, records):
    ks = sorted(cks)
    if ks != list(range(len(ks))):
        raise ValueError("the checkpoints must be the starts of chunks 0..n_ck-1")
    return inputs_from(mock_z(cpl, res), records, [cks[k] for k in ks], StorageReader(cpl), endpoints=())


def m28_of(z):
    """M28 (C_sub) and the parts' consistency, W4b-2n's part_meter."""
    return n2.part_meter(z)


def fo_reader(rule=RULE):
    """The FO run's own coupler (w4b_ladder.coupler_for's chain and sub-model settings, K's options) on a pressure-reader host,
    for M38's reader only: nothing is advanced."""
    import w4b1dd_diag as dd
    psi, cfg, S_eff, kw = w2.v4_kw("loam", "dry", KIND, "L1")
    ck = dd.load_ck(os.path.join(SRC_C2, "checkpoints", "c0001.npz"))
    host = fl.FieldHost(cfg, np.asarray(ck["host"]["press"], float))
    kw["feedback"] = dict(q.c_feedback(), host=False)                # water_limited needs the loop; nothing runs, so no host snapshots
    cpl = w.coupler_for(cfg, KIND, S_eff, host, water_limited=True, correction_wall="capped", wet_gain_diag=True, contact_override=rule, **kw)[0]
    return StorageReader(cpl)


def _ck_path(wd, k):
    return os.path.join(wd, "checkpoints", f"c{k + 1:04d}.npz")


def archive_inputs(wd, reader, endpoints=ENDPOINTS):
    """M38's inputs from a run directory: coupled.npz, iterates.json, checkpoints c0001.. (the starts of chunks 0..)."""
    import w4b1dd_diag as dd
    z = fl._npz(os.path.join(wd, "coupled.npz"))
    J = n2._records(wd)
    if [int(x) for x in J["sids"]] != [s.sid for s in reader.segs]:
        raise ValueError("the archive's segments are not the reader's")
    cks, k = [], 0
    while os.path.exists(_ck_path(wd, k)):
        cks.append(dd.load_ck(_ck_path(wd, k)))
        k += 1
    return inputs_from(z, J["records"], cks, reader, endpoints), J, z


def ledger_summary(led):
    """M38's JSON entry without the per-chunk arrays."""
    keep = ("n", "n_ck", "identity", "R_total", "R_abs_total", "R_by_segment", "R_abs_by_segment", "R_cum_to", "parts_consistency",
            "closed_count", "receiving", "boundaries", "closed_chunks", "transitions")
    out = {k: led[k] for k in keep}
    out["areas_max"] = {k: float(np.max(v)) if len(v) else 0.0 for k, v in led["areas_total"].items()}
    return out


# ==== the readers (prereg §3; pure) ==============================================================================================
def l2_reading(led, itl):
    """§3.1 L2 (and A4): every closed segment-iterate has a no-flow dry wall and Ed = Ed_proposal = 0 exactly; every closed
    accepted segment-chunk has part_Q(dry) = part_F(dry) = 0 exactly and |part_dS(dry)| <= 1e-12 m^3; every closed interval with
    both ends checkpointed keeps L |S_d| within 1e-12 m^3 per chunk."""
    ivs = [x for x in led["transitions"]["intervals"] if x["within"] is not None]
    bad = [dict(seg=x["seg"], start=x["start"], end=x["end"], L_dS=x["L_dS"], bound=x["bound"]) for x in ivs if not x["within"]]
    intervals = dict(checked=len(ivs), pass_=not bad, failures=bad[:50])
    it = itl["closed_iterates"]
    return dict(pass_=bool(it["passes"] and led["closed_chunks"]["pass_"] and intervals["pass_"]),
                iterates=dict(checked=it["checked"], passes=it["passes"], n_failures=itl.get("closed_iterate_failures", len(it["failures"]))),
                chunks=led["closed_chunks"], intervals=intervals)


def l3_reading(led):
    """§3.1 L3: every reopened dry model starts from its closed state (L2's interval bound); reported: the redistribution max |dpsi|
    and the first open chunk's Ed and F_dry, signed. No reopening: not read as holding."""
    ro = {(x["seg"], x["k"]): x for x in led["transitions"]["reopenings"]}
    reps = []
    for x in led["transitions"]["intervals"]:
        if x["end"] is None or x["within"] is None:
            continue
        o = ro.get((x["seg"], x["end"])) or {}
        reps.append(dict(seg=x["seg"], k=x["end"], chunks=x["chunks"], within=x["within"], L_dS=x["L_dS"], dpsi=x.get("dpsi_max"),
                         Ed=o.get("Ed_open"), F_dry=o.get("F_dry_open")))
    dps = [x["dpsi"] for x in reps if x["dpsi"] is not None]
    return dict(pass_=bool(reps and all(x["within"] for x in reps)), n=len(reps), reopenings=reps, dpsi_max=(max(dps) if dps else None))


def l4_reading(led, m28, parts, tol=TOL_ID, tol_parts=TOL_PARTS):
    """§3.1 L4: M38's identity <= 1e-12 m^3 on every segment-chunk with both ends checkpointed; M28 within its bound; the parts'
    consistency <= 1e-14 m^3."""
    idn = led["identity"]
    ok_i = bool(idn["chunks"] > 0 and idn["max_abs"] <= tol)
    ok_p = bool(parts["max_abs_diff_m3"] <= tol_parts)
    return dict(pass_=bool(ok_i and m28["passes"] and ok_p), identity=ok_i, identity_max=idn["max_abs"], identity_chunks=idn["chunks"],
                m28=bool(m28["passes"]), m28_E=m28.get("E"), m28_bound=m28.get("bound"), parts=ok_p, parts_max=parts["max_abs_diff_m3"],
                ledger_parts=led.get("parts_consistency"))


def l5_reading(led, tol=TOL_ID, chunks=L5_CHUNKS):
    """§3.1 L5: M38's identity <= 1e-12 m^3 on chunks 0-78 of C2's archive; otherwise 'not readable (ledger)'."""
    idn = led["identity"]
    ok = bool(idn["chunks"] >= chunks and idn["max_abs"] <= tol)
    return dict(reading=("passes" if ok else "not readable (ledger)"), max_abs=idn["max_abs"], chunks=idn["chunks"], at=idn.get("at"))


def cycle_of(col, n_min=N_MIN):
    """L0 (a): the first closure (an open chunk, then closed) closed >= n_min chunks, reopened, then open >= n_min chunks:
    (closure chunk, reopening chunk) or None."""
    col = [bool(x) for x in col]
    n = len(col)
    for s0, e0 in _closed_runs(col):
        if s0 == 0 or e0 >= n or e0 - s0 < n_min:
            continue
        k = e0
        while k < n and not col[k]:
            k += 1
        if k - e0 >= n_min:
            return s0, e0
    return None


def l0_reading(runs, sweep):
    """§3.1 L0 (non-vacuity; the construction only). runs[(rule, prep)] = dict(closed (n, m), Ed (n, m) accepted, activity);
    sweep[prep] = segment 0's dry wall and Ed at V_thr - 1e-10 ('area', local)."""
    cyc = {k: [cycle_of(np.asarray(v["closed"], bool)[:, j]) for j in range(np.asarray(v["closed"]).shape[1])] for k, v in runs.items()}
    act = {}
    for k, v in runs.items():
        if k[1] != "active":
            continue
        Ed = np.asarray(v["Ed"], float)
        act[k] = [bool(cy is not None and Ed[cy[0] - 1, j] < 0.0 and Ed[cy[1], j] < 0.0) for j, cy in enumerate(cyc[k])]
    cl = dict(cycles=bool(cyc and all(all(x is not None for x in v) for v in cyc.values())),
              active_seg0=bool(act and all(v[0] for v in act.values())), active_any=bool(act and all(any(v) for v in act.values())),
              inactive_zero=bool(all(int(v["activity"]["active"]) == 0 for k, v in runs.items() if k[1] == "inactive")),
              sweep=bool(all(sweep[p]["dry_wall"] == "seepage" and float(sweep[p]["Ed"]) < 0.0 for p in ("active", "wet_dry"))))
    return dict(pass_=bool(all(cl.values())), clauses=cl, cycles={"/".join(k): [list(x) if x else None for x in v] for k, v in cyc.items()},
                active_segments={"/".join(k): int(sum(v)) for k, v in act.items()})


def l1_reading(pts, d1=D1, d2=D2, tol=TOL_STORE):
    """§3.1 L1 on segment 0's points under 'area' (pts[offset] = dict(detail (M37), E, F)): J_x = |x(+d1) - x(-d1)|, K_x =
    |x(+d2) - x(+d1)| + |x(-d2) - x(-d1)|. L1a: J_wet <= K_wet and J_Ew <= K_Ew. L1b: |J_E - |Ed(-d1)|| <= K_Ew + K_E,
    |J_F - |F_dry(-d1)|| <= K_Fwet + K_F, and at +d1 and +d2 the dry wall and far no-flow, Ed = F_dry = 0 exactly,
    L (1 - w) |dS_d| <= 1e-12 m^3."""
    det = lambda key: (lambda o: float(pts[o]["detail"][key]))
    f = dict(wet=det("wet"), Ew=det("Ew"), Ed=det("Ed"), F_wet=det("F_wet"), F_dry=det("F_dry"), E=lambda o: float(pts[o]["E"]),
             F=lambda o: float(pts[o]["F"]))
    J = {k: abs(g(d1) - g(-d1)) for k, g in f.items()}
    K = {k: abs(g(d2) - g(d1)) + abs(g(-d2) - g(-d1)) for k, g in f.items()}
    ed_m, fd_m, e_m = abs(f["Ed"](-d1)), abs(f["F_dry"](-d1)), abs(f["E"](-d1))
    sE, sF = abs(J["E"] - ed_m), abs(J["F"] - fd_m)
    bE, bF = bool(sE <= K["Ew"] + K["E"]), bool(sF <= K["F_wet"] + K["F"])
    closed = []
    for o in (d1, d2):
        d = pts[o]["detail"]
        dS = float(d["L"]) * (1.0 - float(d["wet"])) * abs(float(d["S_d1"]) - float(d["S_d0"]))
        ok = bool(d["dry_wall"] == "noflow" and d["dry_far"] == "noflow" and float(d["Ed"]) == 0.0 and float(d["F_dry"]) == 0.0 and dS <= tol)
        closed.append(dict(off=o, pass_=ok, dry_wall=d["dry_wall"], dry_far=d["dry_far"], Ed=float(d["Ed"]), F_dry=float(d["F_dry"]), L_dS=dS))
    return dict(L1a=bool(J["wet"] <= K["wet"] and J["Ew"] <= K["Ew"]), L1b=bool(bE and bF and all(x["pass_"] for x in closed)), J=J, K=K,
                switch_E=dict(lhs=sE, bound=K["Ew"] + K["E"], pass_=bE), switch_F=dict(lhs=sF, bound=K["F_wet"] + K["F"], pass_=bF), closed=closed,
                abs_Ed_minus=ed_m, ratio_Ed_E=(ed_m / e_m if e_m else None), F_dry_minus=f["F_dry"](-d1), wet_minus=f["wet"](-d1), wet_plus=f["wet"](d1))


def contract_reading(x):
    fails = [k for k in ("L1a", "L1b", "L2", "L3", "L4") if not x[k]]
    return "contract holds" if not fails else f"contract fails ({' | '.join(fails)})"


def attempt_class(rs, sids):
    """One attempt's limiting segment (its last record's component), that segment's branch per iterate, its switches across U = 0
    from it 2 (W4b-2t's switch_counts), and whether its dry wall is active on the open side (Ed or Ed_proposal != 0 at an iterate
    off 'U = 0')."""
    rs = sorted(rs, key=lambda x: int(x["it"]))
    lim = rs[-1]["limiting"]
    sid = int(str(lim).split(":")[1])
    j = list(sids).index(sid)
    ser = [q.wet_branch(float(x["u_sum"][j]), float(x["s_sum"][j])) for x in rs]
    sw = t2.switch_counts(ser)
    opn = [x for x, b in zip(rs, ser) if b != "U = 0"]
    active = any(_f(x["Ed"], j) != 0.0 or _f(x.get("Ed_proposal"), j) != 0.0 for x in opn)
    return dict(seg=j, sid=sid, limiting=lim, branch=ser, switches_from_it2=int(sw["from_it2"]), last8=int(sw["last8"]), active=bool(active),
                Ed_open_max=max((abs(_f(x["Ed"], j)) for x in opn), default=0.0), iterates=len(rs), resid_last=float(rs[-1]["resid_max"]))


def stall_list(records, sids, max_iter):
    """§3.1: a stall is an attempt at a transition chunk (one with an iterate crossing) that ends unconverged at max_iter iterates,
    with its limiting segment switching across U = 0 at least twice from it 2; classified by that segment's open-side Ed."""
    chunks = set(iterate_ledger(records, sids)["crossing_chunks"])
    by = {}
    for x in records:
        by.setdefault((int(x["k"]), int(x["attempt"])), []).append(x)
    out = []
    for (k, at), rs in sorted(by.items()):
        if k not in chunks:
            continue
        last = max(rs, key=lambda x: int(x["it"]))
        if int(last["it"]) != max_iter - 1 or float(last["resid_max"]) <= 1.0:
            continue
        x = attempt_class(rs, sids)
        if x["switches_from_it2"] >= 2:
            out.append(dict(k=k, attempt=at, **x))
    return out


def loop_reading(stalls):
    """§3.1 the loop reading from stalls[(rule, prep)]: both 'area' labels can hold."""
    area = [x for k, v in stalls.items() if k[0] == "area" for x in v]
    reg = [x for k, v in stalls.items() if k[0] == "registered" for x in v]
    labels = []
    if any(x["active"] for x in area):
        labels.append("the switch stalls the mock loop")
    if any(not x["active"] for x in area):
        labels.append("area stalls at an inactive wall")
    if not area:
        labels.append("no stall shown" if reg else "the mock does not resolve a stall")
    return labels


def l_reading(contract, loop):
    ok = contract == "contract holds" and list(loop) in (["no stall shown"], ["the mock does not resolve a stall"])
    return "proceed" if ok else "stop"


def f_class(rs, sids):
    """§2.5 per flagged chunk's attempt: 'at the stated switch' (>= 2 switches from it 2, an active dry wall on the open side),
    'at U = 0, inactive dry wall' (>= 2 switches, Ed = 0), 'elsewhere'."""
    x = attempt_class(rs, sids)
    lab = ("at the stated switch" if x["active"] else "at U = 0, inactive dry wall") if x["switches_from_it2"] >= 2 else "elsewhere"
    return dict(x, label=lab)


def f_reading(conv, effects):
    """§2.5: 'flags resolved' when every chunk of the continuation converges within 24; 'bounded' when every compared item is
    <= tau / 3."""
    over = [x for x in effects if x["tau"] is None or not (abs(x["d"]) <= x["tau"] / 3.0)]
    return dict(resolved=("flags resolved" if (conv and all(conv)) else "flags not resolved"), effect=("bounded" if (effects and not over) else "material"))


def acceptance_reading(A, wi1):
    """§3.4, in its registered order."""
    if not wi1:
        return "not readable (identity)"
    if not A["A1"]["pass_"]:
        return "incomplete (run)"
    bad = [k for k in ("A4", "A6", "A7", "A8", "A9") if not A[k]["pass_"]]
    if bad:
        return f"not accepted ({' | '.join(bad)})"
    if not A["A5"]["pass_"]:
        return "incomplete (meters)"
    if not A["A2"]["pass_"]:
        return "incomplete (flags)"
    return "accepted (flags resolved)" if int(A["A2"].get("flags", 0)) else "accepted"


def a6_check(ep, metered, tol_nb=TOL_BOOKS, dom_max=DOMAIN_MAX):
    """§3.4 A6 at one endpoint: the network books' residual <= 1e-9 m^3 in total; every OBS item's closure term (c_R or nb) <=
    tau / 3 (c_R read only when A5 passes); the host domain residual <= 0.667 L in magnitude."""
    fails = []
    if not abs(float(ep["nb_total"])) <= tol_nb:
        fails.append("network books")
    if not abs(float(ep["domain_resid"])) <= dom_max:
        fails.append("host domain")
    read = [x for x in ep["terms"] if (metered or x["kind"] != "c_R") and x["val"] is not None]
    over = [x for x in read if x["tau"] is not None and not (abs(float(x["val"])) <= float(x["tau"]) / 3.0)]
    return dict(pass_=bool(not fails and not over), fails=fails, over=over[:20], n_over=len(over), n_read=len(read),
                n_not_read=len(ep["terms"]) - len(read), nb_total=float(ep["nb_total"]), domain_resid=float(ep["domain_resid"]),
                max_ratio=max((abs(float(x["val"])) / float(x["tau"]) for x in read if x["tau"]), default=0.0))


def sens_class(d, tau):
    """§3.5: 'identical' (d = 0), '≤ τ/3', 'τ/3 to τ', '> τ'; 'no τ' without a tau; 'not read' without a value."""
    if d is None:
        return "not read"
    if d == 0.0:
        return "identical"
    if tau is None:
        return "no τ"
    x = abs(float(d))
    return "≤ τ/3" if x <= tau / 3.0 else ("τ/3 to τ" if x <= tau else "> τ")


def _fin(x):
    return None if x is None or (isinstance(x, float) and math.isinf(x)) else x


def event_pair(kind, t_w, lab_w, t_c, lab_c, tau, t_end=T_B):
    """§3.5 one event item by W4b-2q's event states: both observed -> |dt| against tau; one side right-censored -> the delay
    bound ('> τ (lower bound)' when it reaches tau, else 'unresolved at this horizon'); jointly censored or dry at rain-off ->
    labelled, no comparison. W plays censored_reading's 'rep' side, C2 its 'res' side."""
    t_w, t_c = _fin(t_w), _fin(t_c)
    sw, sc = q.event_state(kind, t_w, lab_w), q.event_state(kind, t_c, lab_c)
    rd = q.censored_reading(sw, t_w, sc, t_c, tau, t_end)
    if rd["kind"] == "both observed":
        cls = sens_class(rd["diff"], tau)
    elif rd["kind"] in ("rep right-censored", "res right-censored"):
        cls = "no τ" if tau is None else ("> τ (lower bound)" if rd["bound"] >= tau else "unresolved at this horizon")
    else:
        cls = rd["kind"]
    return dict(states=dict(W=sw, C2=sc), reading=rd, **{"class": cls})


# ---- W-C and W-I1 (§2.3; pure on the archives) -----------------------------------------------------------------------------------
def _js(x):
    return json.dumps(q.r._js(x), sort_keys=True)


def wc_gate(rec, ref, post=True):
    """§2.3 W-C: the run record equals the reference on WC_FIELDS; after the run (post) also on the run's configuration
    (COUPLED_HEADER of the `coupled` record). contact_override is W's own field, apart."""
    bad = [f for f in WC_FIELDS if _js(rec.get(f, _MISSING)) != _js(ref.get(f, _MISSING))]
    hb = []
    if post:
        x, y = rec.get("coupled") or {}, ref.get("coupled") or {}
        hb = [f for f in COUPLED_HEADER if _js(x.get(f, _MISSING)) != _js(y.get(f, _MISSING))]
    return dict(pass_=bool(not bad and not hb), post=post, fields_unequal=bad, header_unequal=hb)


def first_u0_record(records):
    """The first record (in archive order) with a segment at U <= 0 and V_mid_in > 0."""
    for i, x in enumerate(records):
        if any(float(u) <= 0.0 and float(v) > 0.0 for u, v in zip(x["u_sum"], x["V_mid_in"])):
            return dict(i=i, k=int(x["k"]), attempt=int(x["attempt"]), it=int(x["it"]), t=float(x["t"]))
    return None


def _keys(z):
    return list(z.files) if hasattr(z, "files") else list(z)


def wi1_series(zn, zr, k_first):
    """W-I1 clause 2: every per-boundary series of the reference's coupled.npz, rows 0..k_first, bit-equal in the new one (the
    lane series along their second axis); the host's ledger rows (one per chunk) 0..k_first-1 equal as JSON."""
    n = np.asarray(zr["times"]).shape[0]
    kn = set(_keys(zn))
    bad, cmp_ = [], []
    for key in sorted(_keys(zr)):
        if key == "rows":
            continue
        x = np.asarray(zr[key])
        if x.ndim >= 1 and x.shape[0] == n:
            sl = (slice(0, k_first + 1),)
        elif key.startswith("lane_") and x.ndim == 2 and x.shape[1] == n:
            sl = (slice(None), slice(0, k_first + 1))
        else:
            continue
        cmp_.append(key)
        if key not in kn:
            bad.append(key)
            continue
        y = np.asarray(zn[key])
        if y.ndim != x.ndim:
            bad.append(key)
            continue
        xa, ya = x[sl], y[sl]
        if xa.shape != ya.shape or xa.dtype != ya.dtype or xa.tobytes() != ya.tobytes():
            bad.append(key)
    rows_ok = None
    if "rows" in _keys(zr):
        ra = json.loads(str(zr["rows"]))[:k_first]
        rb = json.loads(str(zn["rows"]))[:k_first] if "rows" in kn else None
        rows_ok = bool(rb is not None and len(ra) == len(rb) == k_first and json.dumps(ra, sort_keys=True) == json.dumps(rb, sort_keys=True))
        if not rows_ok:
            bad.append("rows")
    return dict(pass_=not bad, rows=k_first + 1, compared=cmp_, unequal=bad, ledger_rows=rows_ok)


def _deep_eq(x, y):
    if isinstance(x, dict) or isinstance(y, dict):
        return isinstance(x, dict) and isinstance(y, dict) and set(x) == set(y) and all(_deep_eq(x[k], y[k]) for k in x)
    if isinstance(x, (list, tuple)) or isinstance(y, (list, tuple)):
        return type(x) is type(y) and len(x) == len(y) and all(_deep_eq(u, v) for u, v in zip(x, y))
    if isinstance(x, np.ndarray) or isinstance(y, np.ndarray):
        xa, ya = np.asarray(x), np.asarray(y)
        if xa.dtype == object or ya.dtype == object:
            return xa.shape == ya.shape and all(_deep_eq(u, v) for u, v in zip(xa.ravel(), ya.ravel()))
        return xa.shape == ya.shape and xa.dtype == ya.dtype and xa.tobytes() == ya.tobytes()
    if isinstance(x, (float, np.floating)) or isinstance(y, (float, np.floating)):
        return type(x) is type(y) and np.float64(x).tobytes() == np.float64(y).tobytes()
    return type(x) is type(y) and x == y


def wi1_checkpoints(dn, dr, k_first):
    """W-I1 clause 3: checkpoints c0001..c<k_first + 1> (the starts of chunks 0..k_first) equal in content."""
    import w4b1dd_diag as dd
    bad = []
    for row in range(1, k_first + 2):
        pa, pb = (os.path.join(d, "checkpoints", f"c{row:04d}.npz") for d in (dn, dr))
        if not (os.path.exists(pa) and os.path.exists(pb)) or not _deep_eq(dd.load_ck(pa), dd.load_ck(pb)):
            bad.append(row)
    return dict(pass_=not bad, compared=k_first + 1, unequal_or_missing=bad)


def _wi1_names(d, k_first):
    out = set()
    for f in os.listdir(d):
        m_ = n2._DECK.match(f)
        if not m_:
            continue
        k, rr, att = int(m_.group(1)), m_.group(2), int(m_.group(3))
        if k < k_first or (k == k_first and rr is None and att == 0):
            out.add(f[:-len(".out.pftcl")])
    return out


def wi1_natives(dn, dr, k_first):
    """W-I1 clause 4: every native evaluation of chunks 0..k_first-1 and chunk k_first's first evaluation (c<k>a0): the same set
    on both sides, each deck and press.00001 byte-equal."""
    nr, nn = _wi1_names(dr, k_first), _wi1_names(dn, k_first)
    dk = e.full_decks_equal(dn, dr, sorted(nr)) if nr else dict(pass_=False, unequal=[], missing=[])
    bad_p = [nm for nm in sorted(nr) if not t2._press_equal(dn, dr, nm)]
    return dict(pass_=bool(nr and nr == nn and dk["pass_"] and not bad_p), compared=len(nr), only_ref=sorted(nr - nn)[:20], only_new=sorted(nn - nr)[:20],
                decks_unequal=dk.get("unequal", [])[:20], decks_missing=dk.get("missing", [])[:20], press_unequal_or_missing=bad_p[:20])


def gate_wi1(new, ref, zn, zr, dn, dr, first):
    """§2.3 W-I1, exact: (1) the records before the reference's first U <= 0 record equal on R0_FIELDS (retained included); (2) the
    coupled.npz series rows 0..k_first; (3) checkpoints c0001..c<k_first + 1>; (4) the natives of chunks 0..k_first-1 and c<k>a0."""
    i, k = int(first["i"]), int(first["k"])
    r1 = n2.records_identical(ref[:i], new[:i], fields=n2.R0_FIELDS)
    cl = {"1_records": dict(pass_=bool(r1["pass_"] and len(new) >= i), compared=i, n_bad=r1.get("n_bad"), bad=r1.get("bad", [])[:20], why=r1.get("why")),
          "2_series": wi1_series(zn, zr, k), "3_checkpoints": wi1_checkpoints(dn, dr, k), "4_native": wi1_natives(dn, dr, k)}
    return dict(pass_=bool(all(v["pass_"] for v in cl.values())), first=first, clauses=cl)


# ---- the predictions (§3.6) ----------------------------------------------------------------------------------------------------
def score_predictions(B, L1, L, W, E):
    """§3.6 P1-P15 from the stage records (L1: L's first attempt; L: the attempt read). A miss stays a miss; a prediction whose
    inputs are missing is a miss."""
    B, L1, L, W, E = (x or {} for x in (B, L1, L, W, E))
    A = E.get("A") or {}
    pi = E.get("P_inputs") or {}
    items = (E.get("sensitivity") or {}).get("items") or []
    early = {str(x) for x in ENDPOINTS if x <= P14_LAST + 1e-9}
    sel14 = [x for x in items if x["e"] in early]
    sel15 = [x for x in items if x["e"] == str(T_A) and x["level"] in ("total", "mean") and x["comparable"] and x["id"] != "ii_out"]
    num = lambda k: pi.get(k)
    intake = pi.get("intake_W") or {}
    P = dict(
        P1=("B passes on its first reading", B.get("all_pass")),
        P2=("L0 passes on its first reading", (L1.get("L0") or {}).get("pass_")),
        P3=("L reads 'contract holds', and L5 passes", L.get("contract") == "contract holds" and (L.get("L5") or {}).get("reading") == "passes"),
        P4=("L's loop reading is 'no stall shown' or 'the mock does not resolve a stall'",
            bool(L.get("loop")) and set(L["loop"]) <= {"no stall shown", "the mock does not resolve a stall"} and len(L["loop"]) == 1),
        P5=("W-C and W-I1 pass", all((W.get(g) or {}).get("pass_") for g in ("WC_pre", "WC_post", "WI1"))),
        P6=("W reaches t_b with no flagged chunk", bool(W.get("reached_t_b")) and W.get("flagged") == []),
        P7=("no dry wall is active on W", ((A.get("A10") or {}).get("activity") or {}).get("active") == 0),
        P8=("A4-A9 pass", all((A.get(f"A{i}") or {}).get("pass_") for i in range(4, 10))),
        P9=("the acceptance reads 'accepted'", E.get("acceptance") == "accepted"),
        P10=("W has >= 99 retained U = 0 segment-chunks and its largest boundary volume above V_thr is > 304.3 mL",
             num("u0_W") is not None and num("above_W") is not None and num("u0_W") >= P10_U0 and num("above_W") > P10_ABOVE),
        P11=("at t_a, W's allocated layer-47 contact out < 1.284 L", num("ii_out_contact_ta") is not None and num("ii_out_contact_ta") < P11_MAX),
        P12=("at t_a, W's allocated contact out < 138.01 L and its (iv) out > 93.83 L",
             num("contact_out_ta") is not None and num("iv_out_ta") is not None and num("contact_out_ta") < P12_CONTACT and num("iv_out_ta") > P12_IV),
        P13=("W's subsurface intake < 1 L at every endpoint", bool(intake) and len(intake) == len(ENDPOINTS) and all(v < P13_MAX for v in intake.values())),
        P14=("every item at 0.083-0.208 d reads 'identical'", bool(sel14) and all(x["cls"] == "identical" for x in sel14)),
        P15=("at t_a, every comparable total and mean item except (ii) out reads <= tau", bool(sel15) and all(x["cls"] in OK_P15 for x in sel15)))
    return {k: dict(claim=cl, hit=bool(h)) for k, (cl, h) in P.items()}


# ==== the stages ==================================================================================================================
def _refuse(out, key):
    if os.path.exists(os.path.join(out, key + ".json")):
        raise SystemExit(f"{key}.json exists (immutable): the stage is not re-run")


def _save(out, key, rec):
    fl._save_json(out, key, q.r._js(rec))


def _need(out, key, why=None):
    J = fl._load_json(out, key)
    if J is None:
        raise SystemExit(why or f"{key}.json is missing")
    return J


def _b_passed(out):
    B = fl._load_json(out, STAGE_JSON["B"])
    if B is None or not B.get("all_pass"):
        raise SystemExit("B has not passed: nothing runs (prereg §1)")
    return B


def _L_key(attempt):
    return STAGE_JSON["L"] if int(attempt) == 1 else f"{STAGE_JSON['L']}_a{int(attempt)}"


def _L_all(out):
    got, k = [], 1
    while (J := fl._load_json(out, _L_key(k))) is not None:
        got.append(J)
        k += 1
    return got


# ---- B ---------------------------------------------------------------------------------------------------------------------------
def stage_B(out, log=print):
    """§2.7: tests/test_w4b2s.py, the network suite and the cases suite."""
    import concurrent.futures as cf
    import subprocess
    import xml.etree.ElementTree as ET
    _refuse(out, STAGE_JSON["B"])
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

    jobs = (("U", net_dir, ["tests/test_w4b2s.py"]), ("network", net_dir, ["tests"]), ("cases", HERE, ["."]))
    with cf.ThreadPoolExecutor(max_workers=3) as ex:
        res = dict(f.result() for f in [ex.submit(suite, *jb) for jb in jobs])
    for k, v in res.items():
        log(f"  B {k}: {v['counts']}; rc {v['returncode']}; {v['wall_s']:.0f} s")
    u = res["U"]
    rec = dict(prereg=PREREG, wall_s=time.perf_counter() - t0, results=res,
               u_pass=bool(u["returncode"] == 0 and u["counts"]["failed"] == 0 and u["counts"]["skipped"] == 0 and u["cases"]),
               all_pass=bool(all(v["returncode"] == 0 for v in res.values()) and u["counts"]["skipped"] == 0))
    _save(out, STAGE_JSON["B"], rec)
    log(f"  B: U pass {rec['u_pass']}; all pass {rec['all_pass']}; {rec['wall_s']:.0f} s")
    if not rec["all_pass"]:
        raise SystemExit("B failed: nothing runs (prereg §1)")


# ---- L: the mock (§2.4, §3.1) ----------------------------------------------------------------------------------------------------
def _tests():
    tdir = os.path.normpath(os.path.join(HERE, "..", "..", "network", "tests"))
    if tdir not in sys.path:
        sys.path.insert(0, tdir)
    import test_w4b2t as U
    import test_w4b2w as T
    from test_w4b1d_stability import _chain
    return U, T, _chain


def prep_active(cpl, net):
    """§2.4 'active': every dry model uniform at PSI_ACTIVE, wetter than h_ae,f everywhere, so its wall seeps where it is open."""
    for s in net.segments:
        md = cpl.dry[s.sid]
        md.psi[:] = PSI_ACTIVE
        md.S0 = md.storage


def mock_coupler(rule, prep, supply=None):
    """§2.4: W4b-2t's mock (test_w4b2t._mk's construction: the pad chain, loam, the responding host, WL + 'capped' + wet_gain_diag,
    archive_iterates) with FEEDBACK_1D at on_limit 'flag' (W's form), chunks of T.DT, the supply, the prep."""
    U, T, _chain = _tests()
    fb = dict(w.FEEDBACK_1D, on_limit="flag")
    cpl, net, _cfg, _h = _chain("pad", "loam", T.WT, 0.21, host=T._resp(), feedback=fb, archive_iterates=True, exchange_correction=True,
                                water_limited=True, correction_wall="capped", wet_gain_diag=True, contact_override=rule, supply=supply)
    cpl.dt_h = T.DT
    p = dict(active=prep_active, inactive=None, wet_dry=U._wet_dry)[prep]
    if p is not None:
        p(cpl, net)
    return cpl, net, T.DT


def mock_run(rule, prep, q_=MOCK_Q, n_on=MOCK_N_ON, n_off=MOCK_N_OFF, f0=MOCK_F0):
    """One L sequence: V0 = f0 V_max, q to every segment for n_on chunks, then 0 for n_off; the checkpoints in memory; M38, the
    iterate ledger, M28 and the stalls."""
    hold = {}

    def sup(t0, t1):
        return np.full(hold["n"], (q_ if t0 < n_on * hold["DT"] - 1e-12 else 0.0) * (t1 - t0))
    cpl, net, DT = mock_coupler(rule, prep, supply=sup)
    hold.update(n=net.n, DT=DT)
    cks = {}
    t0 = time.perf_counter()
    res = cpl.run(t_end=(n_on + n_off) * DT, rain=lambda t_: 0.0, V0=net.V_max() * f0, on_chunk_start=lambda k, ck: cks.__setitem__(k, ck))
    wall = time.perf_counter() - t0
    recs = json.loads(json.dumps(cpl.fb_iterates))
    sids = [s.sid for s in net.segments]
    inp = mock_inputs(cpl, res, cks, recs)
    led = ledger(inp)
    itl = iterate_ledger(recs, sids)
    m28, parts = m28_of(mock_z(cpl, res))
    closed = np.asarray(led["closed"], bool)
    return dict(rule=rule, prep=prep, chunks=int(len(res.times) - 1), wall_s=wall, closed=closed, Ed=np.asarray(inp["Ed"], float), led=led, itl=itl,
                m28=m28, parts=parts, stalls=stall_list(recs, sids, int(cpl.feedback["max_iter"])),
                flagged=[int(k) for k in np.flatnonzero(np.asarray(res.fb_flag)[1:])], iters=[int(x) for x in np.asarray(res.fb_iters)[1:]],
                pattern=["".join("C" if x else "." for x in closed[:, j]) for j in range(closed.shape[1])])


def mock_sweep(prep, f0=SWEEP_F0):
    """§2.4 L1: W4b-2t's sweep construction -- chunk 0 of the drain-down from 0.8 V_max, segment 0 at V_thr -+ d (d in SWEEP_D),
    local under both rules at every point, coupled at -+ 1e-10; the others at the chunk start. Nothing is booked."""
    cpl, net, DT = mock_coupler("registered", prep)
    V0 = net.V_max() * f0
    seg0 = net.segments[0]

    def fn(evaluate, info):
        vt = t2.v_thr(info["U_of"], 0, seg0.V_max)
        x, Psi = np.array(V0, float), info["Psi0"]

        def at(o):
            v = x.copy()
            v[0] = vt["V_thr"] + o
            return v
        loc, cpd = [], []
        for rule in RULES:
            for d in SWEEP_D:
                for sg in (-1.0, 1.0):
                    loc.append(dict(rule=rule, off=sg * d, rec=evaluate(at(sg * d), Psi, host=False, override=rule)))
            for o in (-D1, D1):
                cpd.append(dict(rule=rule, off=o, rec=evaluate(at(o), Psi, host=True, override=rule)))
        return dict(V_thr=vt, local=loc, coupled=cpd, sid0=seg0.sid)
    got = cpl.run(t_end=DT, rain=lambda t_: 0.0, V0=V0, probe=fn)
    return json.loads(json.dumps(got, default=float))


def sweep_points(sw, rule, kind="local"):
    return {float(x["off"]): dict(detail=x["rec"]["detail"]["seg"][0], E=float(x["rec"]["E_proposal"][0]), F=float(x["rec"]["F_proposal"][0]),
                                  Psi_out=x["rec"]["Psi_out"], contact_dry=x["rec"]["contact_dry"][0], resid_max=float(x["rec"]["resid_max"]))
            for x in sw[kind] if x["rule"] == rule}


def _l1_reported(sw):
    """§3.1 L1's reported quantities beyond the gate: the registered jump J_E, the coupled far response J_Psi under each rule."""
    reg = sweep_points(sw, "registered")
    out = dict(J_E_registered=abs(reg[D1]["E"] - reg[-D1]["E"]), V_thr=sw["V_thr"]["V_thr"])
    sid0 = str(sw["sid0"])
    for rule in RULES:
        cp = sweep_points(sw, rule, "coupled")
        a_, b_ = cp[D1]["Psi_out"], cp[-D1]["Psi_out"]
        seg0 = max(abs(float(x) - float(y)) for x, y in zip(a_[sid0], b_[sid0]))
        allc = max(abs(float(x) - float(y)) for s_ in a_ for x, y in zip(a_[s_], b_[s_]))
        out[f"J_psi_{rule}"] = dict(seg0=seg0, all=allc)
    out["points_area"] = {str(o): dict(wet=p["detail"]["wet"], Ew=p["detail"]["Ew"], Ed=p["detail"]["Ed"], F_wet=p["detail"]["F_wet"],
                                       F_dry=p["detail"]["F_dry"], E=p["E"], F=p["F"], dry_wall=p["detail"]["dry_wall"], dry_far=p["detail"]["dry_far"])
                          for o, p in sorted(sweep_points(sw, "area").items())}
    return out


def stage_L(out, attempt=1, log=print):
    """§2.4, §3.1: L0 first (if it fails, L reads nothing else); L1 on the sweeps; L2-L4 on the four sequences; the loop reading;
    L5 (M38 on C2's archive); L's reading for the native stages."""
    key = _L_key(attempt)
    _refuse(out, key)
    _b_passed(out)
    if attempt > 1 and fl._load_json(out, _L_key(attempt - 1)) is None:
        raise SystemExit(f"L attempt {attempt - 1} has not run")
    t_st = time.perf_counter()
    rec = dict(prereg=PREREG, attempt=int(attempt), mock=dict(q=MOCK_Q, n_on=MOCK_N_ON, n_off=MOCK_N_OFF, V0_frac=MOCK_F0, psi_active=PSI_ACTIVE,
                                                               sweep_f0=SWEEP_F0, sweep_d=list(SWEEP_D), feedback=dict(w.FEEDBACK_1D, on_limit="flag")),
               cost_limited=False)
    runs = {}
    for rule in RULES:
        for prep in PREPS:
            if time.perf_counter() - t_st > CAP_MIN["L"] * 60.0:
                rec["cost_limited"] = True
                continue
            runs[(rule, prep)] = x = mock_run(rule, prep)
            log(f"  L {rule}/{prep}: {x['chunks']} chunks, {x['wall_s']:.0f} s; flagged {x['flagged']}; stalls {len(x['stalls'])}; "
                f"identity {x['led']['identity']['max_abs']:.2e}; active {x['itl']['activity']['active']}")
    sweeps = {}
    for prep in SWEEP_PREPS:
        if time.perf_counter() - t_st > CAP_MIN["L"] * 60.0:
            rec["cost_limited"] = True
            continue
        sweeps[prep] = mock_sweep(prep)
    rec["runs"] = {"/".join(k): dict(chunks=v["chunks"], wall_s=v["wall_s"], flagged=v["flagged"], iters=v["iters"], pattern=v["pattern"])
                   for k, v in runs.items()}
    if rec["cost_limited"] or len(runs) != 4 or len(sweeps) != 3:
        rec["reading"] = "not readable (L cost cap)"
        rec["wall_s"] = time.perf_counter() - t_st
        _save(out, key, rec)
        log("  L: the cost cap -- not readable")
        return
    sw0 = {}
    for prep, sw in sweeps.items():
        d = sweep_points(sw, "area")[-D1]["detail"]
        sw0[prep] = dict(dry_wall=d["dry_wall"], Ed=float(d["Ed"]))
    L0 = l0_reading({k: dict(closed=v["closed"], Ed=v["Ed"], activity=v["itl"]["activity"]) for k, v in runs.items()}, sw0)
    L0["sweep_seg0"] = sw0
    rec["L0"] = L0
    log(f"  L0: {L0['pass_']} {L0['clauses']}")
    if not L0["pass_"]:
        rec["reading"] = "not read (L0)"
        rec["wall_s"] = time.perf_counter() - t_st
        _save(out, key, rec)
        log("  L: L0 failed -- L reads nothing else (prereg §1)")
        return
    L1 = {p: dict(l1_reading(sweep_points(sw, "area")), reported=_l1_reported(sw)) for p, sw in sweeps.items()}
    wt = sweep_points(sweeps["wet_dry"], "area")[-D1]["detail"]["Ed"]
    L2 = {"/".join(k): l2_reading(v["led"], v["itl"]) for k, v in runs.items() if k[0] == "area"}
    L3 = {"/".join(k): l3_reading(v["led"]) for k, v in runs.items() if k[0] == "area"}
    L4 = {"/".join(k): l4_reading(v["led"], v["m28"], v["parts"]) for k, v in runs.items()}
    con = dict(L1a=all(x["L1a"] for x in L1.values()), L1b=all(x["L1b"] for x in L1.values()), L2=all(x["pass_"] for x in L2.values()),
               L3=all(x["pass_"] for x in L3.values()), L4=all(x["pass_"] for x in L4.values()))
    stalls = {k: v["stalls"] for k, v in runs.items()}
    loop = loop_reading(stalls)
    log(f"  L1 {[(p, x['L1a'], x['L1b']) for p, x in L1.items()]}; L2 {con['L2']}; L3 {con['L3']}; L4 {con['L4']}; loop {loop}")
    # L5: M38 on C2's archive (read only)
    t5 = time.perf_counter()
    reader = fo_reader("registered")
    inp, J, _z = archive_inputs(SRC_C2, reader)
    led5 = ledger(inp)
    itl5 = iterate_ledger(J["records"], J["sids"])
    L5 = dict(l5_reading(led5), ledger=ledger_summary(led5), iterates=dict(n_crossings=itl5["n_crossings"], crossing_chunks=itl5["crossing_chunks"],
                                                                           closed_iterates=itl5["closed_iterates"], activity=itl5["activity"]),
              l2_as_A4=l2_reading(led5, itl5), V_thr=reader.v_thr(), wall_s=time.perf_counter() - t5)
    log(f"  L5: {L5['reading']} (identity {L5['max_abs']:.2e} on {L5['chunks']} chunks; closed {led5['closed_count']}; R total {led5['R_total']:.3e})")
    contract = contract_reading(con)
    rec.update(L1=L1, L1_wt_8_1=dict(Ed=wt, reproduces=bool(abs(wt - WT_ED_8_1) <= 1e-15)), L2=L2, L3=L3, L4=L4, contract_items=con, contract=contract,
               stalls={"/".join(k): v for k, v in stalls.items()}, loop=loop, L5=L5,
               ledgers={"/".join(k): ledger_summary(v["led"]) for k, v in runs.items()},
               iterates={"/".join(k): dict(n_crossings=v["itl"]["n_crossings"], crossing_chunks=v["itl"]["crossing_chunks"],
                                           crossings=v["itl"]["crossings"][:200], closed_iterates=v["itl"]["closed_iterates"], activity=v["itl"]["activity"])
                         for k, v in runs.items()})
    rec["reading"] = "not readable (ledger)" if L5["reading"] != "passes" else l_reading(contract, loop)
    rec["wall_s"] = time.perf_counter() - t_st
    _save(out, key, rec)
    log(f"  L: {contract}; loop {loop}; L5 {L5['reading']} -> {rec['reading']}; {rec['wall_s']:.0f} s")


# ---- W: the window (§2.3, §3.2) ------------------------------------------------------------------------------------------------
def _w_record():
    """W's run record before the run: _c_run's fields for C2, with W's own tag and contact_override."""
    zK, _ = q._ledger_rows(q.SRC_K)
    sch = q.k_schedule(np.asarray(zK["times"], float))
    s_ = q.C_ARMS["C2"]
    return dict(prereg=PREREG, tag="W", arm="W", window="fo", correction_wall="capped", contact_override=RULE, feedback=q.c_feedback(), schedule=sch,
                rain_schedule=[list(x) for x in c.SCHEDULE], extra_switches=list(c.EXTRA), t_end=T_B, host_tol_factor=s_["host_tol_factor"],
                cap_min=s_["cap_min"], stop_flagged=q.STOP_FLAGGED)


def _w_run(out, log=print):
    """§2.3: exactly w4b2q._c_run('C2') with contact_override = 'area' (and W's own directory and log header)."""
    import w4b1dd_diag as dd
    moved = dd._fresh_dir(out, "W")
    if moved:
        log(f"  W: an existing directory moved aside to {moved}")
    wd = w.fresh(os.path.join(out, "W"))
    rec = _w_record()
    rec["moved_aside"] = moved
    win = c._win("fo")
    psi, cfg, S_eff, kw = w2.v4_kw("loam", "dry", win["kind"], "L1")
    kw["feedback"] = q.c_feedback()
    s_ = q.C_ARMS["C2"]
    t0 = time.perf_counter()
    try:
        cpl, _res, _host = w.run_coupled(cfg, win["kind"], S_eff, wd, log=log, ic=("const", psi), rain_schedule=c.SCHEDULE, extra_switches=c.EXTRA,
                                         t_end=T_B, schedule=rec["schedule"], host_tol_factor=s_["host_tol_factor"], archive_iterates=True,
                                         incremental=True, checkpoints=True, stop_flagged=q.STOP_FLAGGED, wall_cap_s=s_["cap_min"] * 60.0,
                                         water_limited=True, correction_wall="capped", wet_gain_diag=True,
                                         log_header=dict(prereg=PREREG, arm="W", window="fo", contact_override=RULE), contact_override=RULE, **kw)
        rec["infeasible"] = None
    except RuntimeError as err:
        cpl, rec["infeasible"] = None, f"stalled: {err}"
    except SystemExit as err:
        cpl, rec["infeasible"] = None, f"ParFlow aborted (pftools sys.exit {err.code})"
    rec["wall_s"] = time.perf_counter() - t0
    rec["native"] = n2.native_totals(wd)
    if cpl is not None:
        rec.update(stopped=cpl.get("stopped"), t_end_coupler=cpl["t_end_coupler"], t_end_host=cpl["t_end_host"],
                   coupled={k: v for k, v in cpl.items() if not isinstance(v, (list, dict))})
    return rec, wd


def stage_W(out, log=print):
    _refuse(out, STAGE_JSON["W"])
    _b_passed(out)
    Ls = _L_all(out)
    Lf = Ls[-1] if Ls else None
    if Lf is None or Lf.get("reading") != "proceed":
        raise SystemExit(f"L reads {None if Lf is None else Lf.get('reading')!r}: no native stage runs (prereg §1)")
    C2 = json.load(open(os.path.join(SRC_Q, "W4b2q_C2.json")))
    pre = wc_gate(_w_record(), C2, post=False)
    log(f"  W-C (arguments): {pre['pass_']} {pre['fields_unequal']}")
    if not pre["pass_"]:
        _save(out, STAGE_JSON["W"], dict(prereg=PREREG, WC_pre=pre, not_run="W-C failed on the arguments (prereg §1)"))
        raise SystemExit("W-C failed: W does not run")
    rec, wd = _w_run(out, log)
    rec["WC_pre"] = pre
    rec["L_attempt"] = Lf["attempt"]
    if os.path.exists(os.path.join(wd, "coupled.npz")):
        rec.update(q.c_read(wd, r.rep_coefficient()))
        rec["WC_post"] = wc_gate(rec, C2, post=True)
        new, ref = n2._records(wd)["records"], n2._records(SRC_C2)["records"]
        fu = first_u0_record(ref)
        rec["C2_first_u0"] = dict(fu, registered=list(C2_FIRST_U0), equal_registered=bool((fu["k"], fu["attempt"], fu["it"]) == C2_FIRST_U0))
        rec["WI1"] = gate_wi1(new, ref, fl._npz(os.path.join(wd, "coupled.npz")), fl._npz(os.path.join(SRC_C2, "coupled.npz")), wd, SRC_C2, fu)
        rec["flagged_C2"] = list(C2_FLAGGED)
        rec["costs"] = dict(evaluations=len(new), steps=rec["native"]["steps"], nni_total=rec["native"]["nni_total"], wall_s=rec["wall_s"],
                            C2=dict(evaluations=len(ref), steps=C2["native"]["steps"], nni_total=C2["native"]["nni_total"], wall_s=C2["wall_s"]))
    else:
        rec.update(reached=[], reached_t_b=False)
    _save(out, STAGE_JSON["W"], rec)
    log(f"  W: {rec['wall_s']:.0f} s; reached t_b {rec.get('reached_t_b')}; flagged {rec.get('flagged')} (C2 {list(C2_FLAGGED)}); "
        f"W-C post {rec.get('WC_post', {}).get('pass_')}; W-I1 {rec.get('WI1', {}).get('pass_')}; infeasible {rec.get('infeasible')}")


# ---- F: the flags (§2.5) -------------------------------------------------------------------------------------------------------
def _tau_index(Eq):
    return {(it["id"], it["level"], it["row"], it["e"]): it for it in Eq["items"] if it["e"] is not None}


def stage_F(out, log=print):
    """§2.5: only if W flags a chunk. The classification of each flagged chunk's attempt (no run); then one continuation from W's
    checkpoint at the first flagged chunk, the remaining schedule to t_b at max_iter 24, everything else W's."""
    import w4b1dd_diag as dd
    _refuse(out, STAGE_JSON["F"])
    _b_passed(out)
    W = _need(out, STAGE_JSON["W"], "W has not run")
    if not W.get("flagged"):
        _save(out, STAGE_JSON["F"], dict(prereg=PREREG, not_run="W flagged no chunk (prereg §1)"))
        log("  F: not run (W flagged no chunk)")
        return
    if not (W.get("WI1") or {}).get("pass_"):
        _save(out, STAGE_JSON["F"], dict(prereg=PREREG, not_read="W-I1 failed (prereg §1)"))
        return
    wd = os.path.join(out, "W")
    J = n2._records(wd)
    sids = J["sids"]
    cls = {}
    for k in W["flagged"]:
        rs = [x for x in J["records"] if int(x["k"]) == k]
        at = max(int(x["attempt"]) for x in rs)
        cls[str(k)] = f_class([x for x in rs if int(x["attempt"]) == at], sids)
    k_f = min(W["flagged"])
    ck_path = _ck_path(wd, k_f)
    ck = dd.load_ck(ck_path)
    moved = dd._fresh_dir(out, "F_cont")
    fd = w.fresh(os.path.join(out, "F_cont"))
    win = c._win("fo")
    psi, cfg, S_eff, kw = w2.v4_kw("loam", "dry", win["kind"], "L1")
    fb = q.c_feedback()
    fb["max_iter"] = F_MAX_ITER
    kw["feedback"] = fb
    sch = list(W["schedule"])[k_f:]
    rec = dict(prereg=PREREG, classes=cls, k_f=k_f, start=dict(checkpoint=ck_path, sha256=n2._sha256(ck_path), t=float(ck["t"])), feedback=fb,
               schedule=sch, moved_aside=moved, cap_min=CAP_MIN["F"])
    t0 = time.perf_counter()
    try:
        cpl, _res, _host = w.run_coupled(cfg, win["kind"], S_eff, fd, log=log, ic=("const", psi), rain_schedule=c.SCHEDULE, extra_switches=c.EXTRA,
                                         t_end=T_B, schedule=sch, host_tol_factor=W["host_tol_factor"], archive_iterates=True, incremental=True,
                                         checkpoints=True, stop_flagged=q.STOP_FLAGGED, wall_cap_s=CAP_MIN["F"] * 60.0, water_limited=True,
                                         correction_wall="capped", wet_gain_diag=True, start=ck, src_dir=wd,
                                         log_header=dict(prereg=PREREG, arm="F", contact_override=RULE, checkpoint=ck_path), contact_override=RULE, **kw)
        rec["infeasible"] = None
    except RuntimeError as err:
        cpl, rec["infeasible"] = None, f"stalled: {err}"
    except SystemExit as err:
        cpl, rec["infeasible"] = None, f"ParFlow aborted (pftools sys.exit {err.code})"
    rec["wall_s"] = time.perf_counter() - t0
    rec["native"] = n2.native_totals(fd)
    conv, eff = [], []
    if cpl is not None and os.path.exists(os.path.join(fd, "coupled.npz")):
        rec["stopped"] = cpl.get("stopped")
        zF, zW = fl._npz(os.path.join(fd, "coupled.npz")), fl._npz(os.path.join(wd, "coupled.npz"))
        conv = [not bool(x) for x in np.asarray(zF["fb_flag"])[1:]]
        if float(zF["times"][-1]) < T_B - r.EPS_T:
            conv.append(False)                                            # the continuation did not reach t_b
        taus = _tau_index(json.load(open(os.path.join(SRC_Q, "W4b2q_E.json"))))
        tF, tW = np.asarray(zF["times"], float), np.asarray(zW["times"], float)
        for e_ in ENDPOINTS:
            if e_ <= tF[0] + r.EPS_T or not np.any(np.abs(tF - e_) <= r.EPS_T):
                continue
            iF, iW = r._ix(tF, e_), r._ix(tW, e_)
            se = str(e_)
            vF, vW = np.asarray(zF["V_seg"], float)[iF, :NROW], np.asarray(zW["V_seg"], float)[iW, :NROW]
            eff.append(dict(item="V_F total", e=se, d=float(vF.sum() - vW.sum()), tau=(taus.get(("V_F", "total", None, se)) or {}).get("tau")))
            for j in range(NROW):
                eff.append(dict(item=f"V_F row {j}", e=se, d=float(vF[j] - vW[j]), tau=(taus.get(("V_F", "row", j, se)) or {}).get("tau")))
            oF = float(np.asarray(zF["outlet_vol"], float)[1:iF + 1].sum())
            oW = float(np.asarray(zW["outlet_vol"], float)[k_f + 1:iW + 1].sum())
            eff.append(dict(item="outlet", e=se, d=oF - oW, tau=(taus.get(("iv_out", "total", None, se)) or {}).get("tau")))
            xF = float((np.asarray(zF["exchange_rate"], float)[1:iF + 1] * np.diff(tF)[:iF]).sum())
            xW = float((np.asarray(zW["exchange_rate"], float)[k_f + 1:iW + 1] * np.diff(tW)[k_f:iW]).sum())
            eff.append(dict(item="exchange", e=se, d=xF - xW, tau=(taus.get(("iii_out", "total", None, se)) or {}).get("tau")))
        rec["converged_by_chunk"] = conv
    rec["effects"] = eff
    rec["reading"] = f_reading(conv, eff)
    _save(out, STAGE_JSON["F"], rec)
    log(f"  F: classes {[(k, v['label']) for k, v in cls.items()]}; {rec['reading']}; {rec['wall_s']:.0f} s")


# ---- M: the meter (§2.6) ------------------------------------------------------------------------------------------------------------
def stage_M(out, log=print):
    """§2.6: H1's construction (replay_db, tol_mult 1, step_div 1) on W's accepted chunks to the last endpoint reached; M-I1 and M-I2
    (W4b-2q's H-I1, H-I2) against W's own archive."""
    _refuse(out, STAGE_JSON["M"])
    _b_passed(out)
    W = _need(out, STAGE_JSON["W"], "W has not run")
    rec = dict(prereg=PREREG)
    if not (W.get("WI1") or {}).get("pass_") or not W.get("reached"):
        rec["not_read"] = "W-I1 failed or W reached no endpoint (prereg §1)"
        _save(out, STAGE_JSON["M"], rec)
        return
    t0 = time.perf_counter()
    wd = os.path.join(out, "W")
    _cfg, g, reg = q.rep_geom()
    z, rows = q._ledger_rows(wd)
    t = np.asarray(z["times"], float)
    n = r._ix(t, max(W["reached"]))
    recs, meters, wall = q._replay_arm(out, "M_W", wd, rows, n, 1.0, 1.0, g, reg, True, log)
    q._save_meters(os.path.join(out, "M_W_meter.npz"), meters)
    per = [None if x.get("stalled") else x["resid_ss_meter"] for x in recs]
    cR = [None if x.get("stalled") else x["c_R"] for x in recs]
    rec.update(chunks=recs, stalled=[x["k"] for x in recs if x.get("stalled")], I1=q._gate_summary(recs, "I1"), I2=q._gate_summary(recs, "I2"),
               resid_ss_to=q._to_endpoints(t, per), c_R_to=q._to_endpoints(t, cR), steps=int(sum(x.get("steps", 0) for x in recs)), replay_wall_s=wall,
               wall_s=time.perf_counter() - t0, cost_limited=bool(time.perf_counter() - t0 > CAP_MIN["M"] * 60.0))
    _save(out, STAGE_JSON["M"], rec)
    log(f"  M: {rec['wall_s']:.0f} s; M-I1 {rec['I1']['pass_']}; M-I2 {rec['I2']['pass_']}")


# ---- E: the readings (§3.4, §3.5) --------------------------------------------------------------------------------------------------
def rep_obs_at(kdir, contract_at, meter_path, metered):
    """A represented run's observables at every endpoint its contract reached (W4b-2q's E for one run): the books, the meter, the
    reader's inventories, the closures (c_R needs the meter; nb and the domain residual do not), the metered identity."""
    bk = q.rep_books(kdir)
    n = int(min(N_K, bk["t"].size - 1))
    cc = q.meters_from_npz(meter_path, n) if (metered and meter_path) else [None] * n
    out = {}
    for e_ in ENDPOINTS:
        se = str(e_)
        if se not in contract_at:
            continue
        i = r._ix(bk["t"], e_)
        mt = q.rep_metered_at(bk, cc, i)
        at = contract_at[se]
        clo = dict(c_R=(None if mt is None else np.asarray(mt["c_R"], float)), c_R_total=(None if mt is None else float(np.sum(mt["c_R"]))),
                   nb=np.asarray(at["net_resid_rows"], float), nb_total=float(at["cvs"]["fill_system"]["resid"]))
        ident = None if mt is None else float(np.abs(np.asarray(at["T"], float) - mt["T_rep_metered"]).max())
        out[se] = dict(obs=q._obs_rep(at, mt), mt=mt, at=at, clo=clo, identity=ident, domain=float(at["cvs"]["domain"]["resid"]), i=i)
    return out, bk, cc


def a6_terms(o, taus, se, n_f):
    """A6's closure terms at one endpoint over W4b-2q's OBS, as `qualification` reads the represented side's closure."""
    clo, terms = o["clo"], []
    for qid, level, kind, ck, _cmp in q.OBS:
        for j in (range(NROW) if level == "row" else [None]):
            tau_ = (taus.get((qid, level, j, se)) or {}).get("tau")
            if kind == "depth":
                v, kd = q._to_mm(clo["nb"][j] if j is not None else clo["nb_total"], n_f, 1 if j is not None else NROW), "nb"
            else:
                src = clo[ck] if j is not None else clo[ck + "_total"]
                v, kd = (None if src is None else abs(float(src[j] if j is not None else src))), ck
            terms.append(dict(id=qid, level=level, row=j, kind=kd, val=v, tau=tau_))
    return terms


def sens_items(ow, oc, taus):
    """§3.5 over every OBS item at every endpoint both runs reached: W, C2, delta, tau (W4b-2q's, from R4's value), the class; C2
    as W4b-2q registered it and C2 - R4 for scale."""
    items = []
    for e_ in ENDPOINTS:
        se = str(e_)
        if se not in ow or se not in oc:
            continue
        for qid, level, kind, ck, comparable in q.OBS:
            for j in (range(NROW) if level == "row" else [None]):
                vw, vc = q._val(ow[se]["obs"], qid, level, j), q._val(oc[se]["obs"], qid, level, j)
                ref = taus.get((qid, level, j, se)) or {}
                tau_ = ref.get("tau")
                d = None if (vw is None or vc is None) else vw - vc
                items.append(dict(id=qid, level=level, row=j, e=se, W=vw, C2=vc, delta=d, tau=tau_, cls=sens_class(d, tau_), comparable=comparable,
                                  ratio=(None if (d is None or not tau_) else abs(d) / tau_), C2_registered=ref.get("C2"),
                                  C2_minus_R4=(None if (ref.get("C2") is None or ref.get("R4") is None) else ref["C2"] - ref["R4"])))
    return items


def sens_events(brW, brC, Eq):
    """§3.5 every event item (E1, E2 onset and depletion per row; the first and median onsets) by W4b-2q's event states."""
    taus = {(it["id"], it["row"]): it for it in Eq["items"] if it["e"] is None}
    out = []
    for ev in ("E1", "E2"):
        for kind in ("onset", "depletion"):
            for j in range(NROW):
                tw, tc = brW[ev][kind][j], brC[ev][kind][j]
                lw = None if kind == "onset" else brW[ev]["label"][j]
                lc = None if kind == "onset" else brC[ev]["label"][j]
                ref = taus.get((f"{ev}_{kind}", j)) or {}
                out.append(dict(id=f"{ev}_{kind}", row=j, W=tw, C2=tc, tau=ref.get("tau"), C2_registered=ref.get("C2"),
                                **event_pair(kind, tw, lw, tc, lc, ref.get("tau"))))
        for pos, nm in ((0, "first"), (1, "median")):
            tw, tc = r.trench_onsets(brW[ev]["onset"][:NROW])[pos], r.trench_onsets(brC[ev]["onset"][:NROW])[pos]
            ref = taus.get((f"{ev}_onset_{nm}", None)) or {}
            out.append(dict(id=f"{ev}_onset_{nm}", row=None, W=_fin(tw), C2=_fin(tc), tau=ref.get("tau"), C2_registered=ref.get("C2"),
                            **event_pair("onset", tw, None, tc, None, ref.get("tau"))))
    return out


def by_observable(items):
    """§3.5: no endpoint is chosen -- per observable the maximum |delta| / tau over the endpoints, where it occurs, every class."""
    g = {}
    for x in items:
        g.setdefault((x["id"], x["level"], x["row"]), []).append(x)
    out = []
    for (qid, level, j), xs in g.items():
        rat = [(x["ratio"], x["e"]) for x in xs if x["ratio"] is not None]
        mx = max(rat) if rat else (None, None)
        out.append(dict(id=qid, level=level, row=j, max_ratio=mx[0], at=mx[1], classes={x["e"]: x["cls"] for x in xs}))
    return out


def availability(records, z):
    """§3.4 A7: transfer_gap per retained segment, V_seg >= 0 at every boundary; the corrected segment-chunks and their volume."""
    ret = [x for x in records if x.get("retained")]
    gap = max((float(v or 0.0) for x in ret for v in x["wl"]["transfer_gap_m3"]), default=0.0)
    cnt, vol, ks = 0, 0.0, set()
    for x in ret:
        for j in range(len(x["E"])):
            if x["E_proposal"][j] != x["E"][j]:
                cnt += 1
                ks.add(int(x["k"]))
                vol += (float(x["E_proposal"][j]) - float(x["E"][j])) * float(x["dt"])
    vmin = float(np.asarray(z["V_seg"], float).min())
    return dict(pass_=bool(gap <= TOL_GAP and vmin >= 0.0), gap_max=gap, V_min=vmin, corrected=cnt, corrected_m3=vol, corrected_chunks=sorted(ks))


def _hist(kdir, bk, cc, bracket, closed, tag):
    """§3.5 the time histories per chunk boundary (into the E histories npz)."""
    z = fl._npz(os.path.join(kdir, "coupled.npz"))
    n = len(cc)
    h = {f"{tag}_t": np.asarray(z["times"], float), f"{tag}_V": np.asarray(z["V_seg"], float)[:, :NROW],
         f"{tag}_E": (np.asarray(z["seg_wet"], float) + np.asarray(z["seg_dry"], float))[:, :NROW], f"{tag}_pending": np.asarray(bk["cap"], float),
         f"{tag}_U0": np.asarray(closed, bool)}
    for qid in q.CLASS_TERMS:
        h[f"{tag}_cls_{qid}"] = np.array([np.full(NROW, np.nan) if x is None else np.asarray(x[qid], float) for x in cc]).reshape(n, NROW)
    for qid, v in bk["contact"].items():
        h[f"{tag}_contact_{qid}"] = np.asarray(v, float)
    if bracket is not None:
        for ev in ("E1", "E2"):
            for kind in ("onset", "depletion"):
                h[f"{tag}_{ev}_{kind}"] = np.array([np.nan if x is None else float(x) for x in bracket[ev][kind][:NROW]])
    return h


def stage_E(out, log=print):
    """§3.4 the acceptance A1-A10 and its reading; §3.5 the sensitivity W - C2 (reported, gating nothing). No native run."""
    _refuse(out, STAGE_JSON["E"])
    t0 = time.perf_counter()
    W = _need(out, STAGE_JSON["W"], "W has not run")
    if not (W.get("WI1") or {}).get("pass_"):
        _save(out, STAGE_JSON["E"], dict(prereg=PREREG, acceptance="not readable (identity)", not_read="W-I1 failed (prereg §1)"))
        log("  E: not readable (identity)")
        return
    M = _need(out, STAGE_JSON["M"], "M has not run")
    F = fl._load_json(out, STAGE_JSON["F"])
    Ls = _L_all(out)
    C2 = json.load(open(os.path.join(SRC_Q, "W4b2q_C2.json")))
    Eq = json.load(open(os.path.join(SRC_Q, "W4b2q_E.json")))
    Mq = json.load(open(os.path.join(SRC_Q, "W4b2q_M.json")))
    Hq = json.load(open(os.path.join(SRC_Q, "W4b2q_H.json")))
    taus = _tau_index(Eq)
    Cn = r.rep_coefficient()
    wd = os.path.join(out, "W")
    # M38 on W (and on C2, beside it)
    reader = fo_reader(RULE)
    inp, J, zW = archive_inputs(wd, reader)
    led, itl = ledger(inp), iterate_ledger(J["records"], J["sids"])
    inpC, JC, zC = archive_inputs(SRC_C2, fo_reader("registered"))
    ledC, itlC = ledger(inpC), iterate_ledger(JC["records"], JC["sids"])
    vthr = reader.v_thr()
    A = {}
    A["A1"] = dict(pass_=bool(W.get("reached_t_b") and W.get("chunks") == N_K and W.get("schedule_equal") and W.get("stopped") is None
                              and W.get("infeasible") is None and (W.get("native") or {}).get("failures") == 0),
                   chunks=W.get("chunks"), schedule_equal=W.get("schedule_equal"), stopped=W.get("stopped"), infeasible=W.get("infeasible"),
                   native_failures=(W.get("native") or {}).get("failures"))
    flags = list(W.get("flagged") or [])
    if not flags:
        A["A2"] = dict(pass_=True, flags=0)
    else:
        cls = (F or {}).get("classes") or {}
        rd = (F or {}).get("reading") or {}
        A["A2"] = dict(pass_=bool(all(str(k) in cls for k in flags) and rd.get("resolved") == "flags resolved" and rd.get("effect") == "bounded"),
                       flags=len(flags), classes={k: v["label"] for k, v in cls.items()}, F=rd)
    ret = retained_by_chunk(J["records"], inp["w"].shape[0])
    nseg = len(J["sids"])
    A["A3"] = dict(pass_=None, chunks=[dict(k=k, resid_max=float(x["resid_max"]), fill_max=float(np.abs(x["resid_scaled"][:nseg]).max()),
                                            far_max=(float(np.abs(x["resid_scaled"][nseg:]).max()) if len(x["resid_scaled"]) > nseg else None),
                                            limiting=x["limiting"]) for k, x in sorted(ret.items())])
    A["A3"]["max_resid"] = max(x["resid_max"] for x in A["A3"]["chunks"])
    l2 = l2_reading(led, itl)
    A["A4"] = dict(l2, pass_=l2["pass_"])
    metered = bool(M.get("I1", {}).get("pass_") and M.get("I2", {}).get("pass_"))
    oW, bkW, ccW = rep_obs_at(wd, W["contract"]["at"], os.path.join(out, "M_W_meter.npz"), metered)
    idents = {se: o["identity"] for se, o in oW.items()}
    A["A5"] = dict(pass_=bool(metered and len(oW) == len(ENDPOINTS) and all(v is not None and v <= TOL_METERED for v in idents.values())),
                   M_I1=M.get("I1", {}).get("pass_"), M_I2=M.get("I2", {}).get("pass_"), identity_by_endpoint=idents)
    a6 = {se: a6_check(dict(nb_total=o["clo"]["nb_total"], domain_resid=o["domain"], terms=a6_terms(o, taus, se, Cn["n_f"])), metered=A["A5"]["pass_"])
          for se, o in oW.items()}
    A["A6"] = dict(pass_=bool(len(a6) == len(ENDPOINTS) and all(x["pass_"] for x in a6.values())), c_R_read=A["A5"]["pass_"], by_endpoint=a6)
    avW, avC = availability(J["records"], zW), availability(JC["records"], zC)
    A["A7"] = dict(avW, C2=avC)
    m28, parts = m28_of(zW)
    A["A8"] = dict(pass_=bool(m28["passes"] and parts["max_abs_diff_m3"] <= TOL_PARTS), m28=m28, parts=parts)
    L5 = (Ls[-1] if Ls else {}).get("L5") or {}
    A["A9"] = dict(pass_=bool(led["identity"]["chunks"] >= L5_CHUNKS and led["identity"]["max_abs"] <= TOL_ID), identity=led["identity"],
                   R=dict(total=led["R_total"], abs_total=led["R_abs_total"], by_segment=led["R_by_segment"], abs_by_segment=led["R_abs_by_segment"],
                          cum_to=led["R_cum_to"]),
                   C2=dict(total=ledC["R_total"], abs_total=ledC["R_abs_total"], by_segment=ledC["R_by_segment"], cum_to=ledC["R_cum_to"],
                           L5=dict(reading=L5.get("reading"), max_abs=L5.get("max_abs"))))
    tr = led["transitions"]
    dts = np.diff(np.asarray(inp["t"], float))
    opens = [(x["Ed_open"], dts[x["k_open"]]) for x in tr["closures"] + tr["reopenings"]]
    A["A10"] = dict(pass_=None, transitions=tr, crossings=itl["crossings"][:500], n_crossings=itl["n_crossings"], crossing_chunks=itl["crossing_chunks"],
                    switch=dict(max_abs_Ed_open=max([abs(x) for x, _ in opens] + [abs(x["Ed_open"]) for x in itl["crossings"]], default=0.0),
                                sum_abs_Ed_open_dt=float(sum(abs(x) * d for x, d in opens))),
                    activity=itl["activity"], C2=dict(activity=itlC["activity"], n_crossings=itlC["n_crossings"],
                                                       closures=len(ledC["transitions"]["closures"]), reopenings=len(ledC["transitions"]["reopenings"])))
    acceptance = acceptance_reading(A, wi1=True)
    log(f"  E acceptance: {acceptance}; " + "; ".join(f"{k} {v['pass_']}" for k, v in A.items()))
    # §3.5 the sensitivity
    meter_C2 = os.path.join(SRC_Q, "M_C2_meter.npz") if (Mq.get("arms", {}).get("C2", {}).get("chunks")) else None
    oC, bkC, ccC = rep_obs_at(SRC_C2, C2["contract"]["at"], meter_C2, q.metered_readable(Hq))
    items = sens_items(oW, oC, taus)
    mism = [dict(id=x["id"], level=x["level"], row=x["row"], e=x["e"]) for x in items if x["C2_registered"] is not None and x["C2"] != x["C2_registered"]]
    events = sens_events(W["contract"]["bracket"], C2["contract"]["bracket"], Eq) if W.get("reached_t_b") else []
    part = {}
    for nm, o in (("W", oW), ("C2", oC)):
        part[nm] = {se: (None if x["mt"] is None else {qid: dict(host=float(np.sum(x["mt"]["classes"][qid])), contact=float(np.sum(x["mt"]["contact"][qid])))
                                                         for qid in ("ii_in", "ii_out", "iii_in", "iii_out")}) for se, x in o.items()}
    sa = str(T_A)
    tv = lambda o, qid: q._val(o[sa]["obs"], qid, "total") if sa in o else None
    con = lambda o, keys: (None if (sa not in o or o[sa]["mt"] is None) else float(sum(np.sum(o[sa]["mt"]["contact"][k]) for k in keys)))
    above = lambda z: float((np.asarray(z["V_seg"], float)[:, :len(vthr)] - np.asarray(vthr)[None, :]).max())
    intake = lambda o: {se: q._val(x["obs"], "ii_in", "total") + q._val(x["obs"], "iii_in", "total") for se, x in o.items() if x["mt"] is not None}
    P_inputs = dict(u0_W=led["closed_count"], above_W=above(zW), ii_out_contact_ta=con(oW, ("ii_out",)), contact_out_ta=con(oW, ("ii_out", "iii_out")),
                    iv_out_ta=tv(oW, "iv_out"), intake_W=intake(oW))
    C2_facts = dict(u0=ledC["closed_count"], above=above(zC), ii_out_contact_ta=con(oC, ("ii_out",)), contact_out_ta=con(oC, ("ii_out", "iii_out")),
                    iv_out_ta=tv(oC, "iv_out"), intake=intake(oC), corrected=avC["corrected"], corrected_m3=avC["corrected_m3"], gap_max=avC["gap_max"])
    hist = dict(_hist(wd, bkW, ccW, W["contract"].get("bracket"), led["closed"], "W"), **_hist(SRC_C2, bkC, ccC, C2["contract"].get("bracket"), ledC["closed"], "C2"))
    hpath = os.path.join(out, "W4b2s_E_histories.npz")
    if os.path.exists(hpath):
        raise SystemExit(f"{hpath} exists (immutable)")
    np.savez_compressed(hpath, **hist)
    rec = dict(prereg=PREREG, A=A, acceptance=acceptance, metered=metered,
               sensitivity=dict(items=items, events=events, by_observable=by_observable(items), class_counts=dict(Counter(x["cls"] for x in items)),
                                event_class_counts=dict(Counter(x["class"] for x in events)), C2_reproduces=dict(mismatches=len(mism), first=mism[:20])),
               partition=part, P_inputs=P_inputs, C2_facts=C2_facts, V_thr=vthr, ledger_W=ledger_summary(led), ledger_C2=ledger_summary(ledC),
               histories=hpath, wall_s=time.perf_counter() - t0)
    _save(out, STAGE_JSON["E"], rec)
    log(f"  E: {len(items)} items {rec['sensitivity']['class_counts']}; events {rec['sensitivity']['event_class_counts']}; "
        f"C2 reproduces ({len(mism)} mismatches); {rec['wall_s']:.0f} s")



# ==== the review (validation/sanity/W4b-2s_critical_review__2026-10-18.md): archive-only readers -- pure ========================
def _side(xs, key):
    v = [float(x[key]) for x in xs]
    return dict(n=len(v), nonzero=sum(1 for x in v if x != 0.0), min=(min(v) if v else None), max=(max(v) if v else None),
                max_abs=(max(abs(x) for x in v) if v else None))


def switch_parts(inp, led, k_first):
    """Review §2: the closure's two dry parts apart. The WALL (Ed) enters the host and network solves (`_host_step`); the FAR
    boundary (F_dry) advances the dry sub-model only and is placed in no host cell. Per closure and reopening, the open side's
    rate (M38's transitions); over the run, the integrated volumes [m^3] (all, before chunk k_first, on closed segment-chunks)
    and the active segment-chunks, open and closed."""
    closed = np.asarray(led["closed"], bool)
    n = closed.shape[0]
    dt = np.diff(np.asarray(inp["t"], float))[:n]
    tr = led["transitions"]

    def part(key, vol):
        vol = np.asarray(vol, float)[:n]
        nz = vol != 0.0
        return dict(closures=_side(tr["closures"], key), reopenings=_side(tr["reopenings"], key), integrated_m3=float(vol.sum()),
                    integrated_before_m3=float(vol[:k_first].sum()), integrated_closed_m3=float(vol[closed].sum()),
                    active_open=int((nz & ~closed).sum()), active_closed=int((nz & closed).sum()))
    return dict(wall=part("Ed_open", np.asarray(inp["Ed"], float)[:n] * dt[:, None]), far=part("F_dry_open", inp["F_dry_vol"]), k_first=int(k_first))


def reweighting_profile(led, t, k_first, marks=()):
    """Review §3: M38's unbooked re-weighting summed over the segments, cumulative at the chunk boundaries: at the start of chunk
    k_first (before the intervention first matters), at the marks, at the end; |R| summed; the extremes; the sign changes."""
    R = np.asarray(led["R"], float)
    cum = np.concatenate([[0.0], np.cumsum(R.sum(axis=1))])
    t = np.asarray(t, float)
    at = {}
    for m_ in marks:
        hit = np.flatnonzero(np.abs(t[:cum.size] - m_) <= r.EPS_T)
        at[str(m_)] = float(cum[int(hit[0])]) if hit.size else None
    sg = np.sign(cum[cum != 0.0])
    return dict(k_first=int(k_first), before_first=(float(cum[k_first]) if k_first < cum.size else None), at=at, total=float(cum[-1]),
                abs_total=float(np.abs(R).sum()), max=float(cum.max()), argmax_boundary=int(np.argmax(cum)), min=float(cum.min()),
                argmin_boundary=int(np.argmin(cum)), sign_changes=int((sg[1:] != sg[:-1]).sum()), cum=cum.tolist())


def reopening_memory(inp, led):
    """Review §3: per closed interval that has a closure and a reopening, both checkpointed: its duration, the dry storage, the
    wall cell's and the far cell's psi at the closure and the reopening, max |dpsi|; the open side's far pressure (psi_far_dry) and
    rates (Ed, F_dry) on the chunk before the closure and on the reopening chunk. The profiles are returned apart (for an npz)."""
    psi_d, pfd = np.asarray(inp["psi_d"], float), np.asarray(inp["psi_far_dry"], float)
    Ed, Fd = np.asarray(inp["Ed"], float), np.asarray(inp["F_dry"], float)
    rows, prof = [], {}
    for x in led["transitions"]["intervals"]:
        if x["from_start"] or x["open_end"] or x["S_d_open"] is None:
            continue
        j, s0, e0 = x["seg"], x["start"], x["end"]
        pc, po = psi_d[s0][j], psi_d[e0][j]
        rows.append(dict(seg=j, start=s0, end=e0, chunks=x["chunks"], days=x["days"], S_d_close=x["S_d_close"], S_d_open=x["S_d_open"], L_dS=x["L_dS"],
                         psi_wall_close=float(pc[0]), psi_wall_open=float(po[0]), dpsi_wall=float(po[0] - pc[0]), psi_far_cell_close=float(pc[-1]),
                         psi_far_cell_open=float(po[-1]), dpsi_max=x["dpsi_max"], psi_far_dry_before=float(pfd[s0 - 1][j]),
                         psi_far_dry_reopen=float(pfd[e0][j]), Ed_before=float(Ed[s0 - 1][j]), F_dry_before=float(Fd[s0 - 1][j]),
                         Ed_reopen=float(Ed[e0][j]), F_dry_reopen=float(Fd[e0][j])))
        prof[f"s{j}_k{s0}_close"], prof[f"s{j}_k{e0}_open"] = pc.copy(), po.copy()
    return rows, prof


def resid_split(chunks, k_first):
    """Review §4: the largest accepted scaled interface residual over the run and from chunk k_first on (within the contract; not
    an estimate of the solution error)."""
    a = max(chunks, key=lambda x: x["resid_max"])
    b = max((x for x in chunks if x["k"] >= k_first), key=lambda x: x["resid_max"])
    return dict(max=a["resid_max"], at=a["k"], max_from=b["resid_max"], at_from=b["k"], k_first=int(k_first))


def _rng(rows, key):
    v = [x[key] for x in rows if x[key] is not None]
    return [min(v), max(v)] if v else None


def stage_review(out, log=print):
    """The review's archive-only supplement: W's and C2's M38 inputs re-read from their checkpoints, coupled.npz and iterates; no
    native run, no stage JSON rewritten. -> W4b2s_review.json (+ W4b2s_review_profiles.npz)."""
    key = "W4b2s_review"
    _refuse(out, key)
    ppath = os.path.join(out, "W4b2s_review_profiles.npz")
    if os.path.exists(ppath):
        raise SystemExit(f"{ppath} exists (immutable)")
    t0 = time.perf_counter()
    E, G, W, B = (_need(out, STAGE_JSON[k]) for k in ("E", "summary", "W", "B"))
    Ls = _L_all(out)
    k1 = C2_FIRST_U0[0]
    runs, prof = {}, {}
    for nm, wd, rule in (("W", os.path.join(out, "W"), RULE), ("C2", SRC_C2, "registered")):
        inp, _J, z = archive_inputs(wd, fo_reader(rule))
        led = ledger(inp)
        rows, pr = reopening_memory(inp, led)
        prof.update({f"{nm}_{k}": v for k, v in pr.items()})
        Vt = np.asarray(z["V_seg"], float)[:, :NROW].sum(axis=1)
        runs[nm] = dict(switch=switch_parts(inp, led, k1), reweighting=reweighting_profile(led, inp["t"], k1, marks=ENDPOINTS),
                        memory=dict(intervals=rows, n=len(rows), chunks=_rng(rows, "chunks"), days=_rng(rows, "days"), dpsi_max=_rng(rows, "dpsi_max"),
                                    dpsi_wall=_rng(rows, "dpsi_wall"), psi_wall_close=_rng(rows, "psi_wall_close"), psi_wall_open=_rng(rows, "psi_wall_open"),
                                    psi_far_dry_reopen=_rng(rows, "psi_far_dry_reopen"), F_dry_reopen=_rng(rows, "F_dry_reopen"),
                                    max_L_dS=max((x["L_dS"] for x in rows), default=None)),
                        identity=led["identity"], V_total=Vt.tolist())
    VW, VC = np.asarray(runs["W"]["V_total"]), np.asarray(runs["C2"]["V_total"])
    dV = np.abs(VW - VC)
    fill = dict(max_abs_m3=float(dV.max()), at_boundary=int(np.argmax(dV)))
    resid = resid_split(E["A"]["A3"]["chunks"], k1)
    P = score_predictions(B, Ls[0] if Ls else None, Ls[-1] if Ls else None, W, E)
    registered = dict(acceptance=acceptance_reading(E["A"], wi1=True), acceptance_landed=E["acceptance"],
                      hits=sorted((k for k, v in P.items() if v["hit"]), key=lambda k: int(k[1:])), hits_landed=G["hits"], misses_landed=G["misses"])
    registered["unchanged"] = bool(registered["acceptance"] == registered["acceptance_landed"] and registered["hits"] == registered["hits_landed"])
    for nm in runs:
        runs[nm].pop("V_total")
    np.savez_compressed(ppath, **prof)
    rec = dict(review="validation/sanity/W4b-2s_critical_review__2026-10-18.md", prereg=PREREG, runs=runs, fill=fill, resid=resid,
               registered=registered, profiles=ppath, wall_s=time.perf_counter() - t0)
    _save(out, key, rec)
    sw = {nm: runs[nm]["switch"] for nm in runs}
    log(f"  review: wall integrated W {sw['W']['wall']['integrated_m3']:.3g}, C2 {sw['C2']['wall']['integrated_m3']:.3g} m3; far W "
        f"{sw['W']['far']['integrated_m3'] * 1e3:.3f} L, C2 {sw['C2']['far']['integrated_m3'] * 1e3:.3f} L; registered unchanged "
        f"{registered['unchanged']}; {rec['wall_s']:.1f} s")


# ---- summary ---------------------------------------------------------------------------------------------------------------------
def stage_summary(out, log=print):
    _refuse(out, STAGE_JSON["summary"])
    Ls = _L_all(out)
    B, W, E = (fl._load_json(out, STAGE_JSON[k]) for k in ("B", "W", "E"))
    P = score_predictions(B, Ls[0] if Ls else None, Ls[-1] if Ls else None, W, E)
    rec = dict(prereg=PREREG, predictions=P, hits=sorted((k for k, v in P.items() if v["hit"]), key=lambda k: int(k[1:])),
               misses=sorted((k for k, v in P.items() if not v["hit"]), key=lambda k: int(k[1:])),
               L=(Ls[-1] if Ls else {}).get("reading"), acceptance=(E or {}).get("acceptance"))
    _save(out, STAGE_JSON["summary"], rec)
    log(f"  summary: L {rec['L']}; acceptance {rec['acceptance']}; hits {rec['hits']}; misses {rec['misses']}")


STAGES = {"B": stage_B, "L": stage_L, "W": stage_W, "F": stage_F, "M": stage_M, "E": stage_E, "summary": stage_summary,
          "review": stage_review}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stage", required=True, choices=sorted(STAGES))
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--attempt", type=int, default=1, help="L only: the attempt after a §7 deviation (writes W4b2s_L_a<n>.json)")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    log_path = os.path.join(args.out, f"stage_{args.stage}.log")

    def log(msg):
        print(msg, flush=True)
        with open(log_path, "a") as f:
            f.write(msg + "\n")
    log(f"== W4b-2s stage {args.stage} {time.strftime('%Y-%m-%dT%H:%M:%S')}")
    if args.stage == "L":
        stage_L(args.out, attempt=args.attempt, log=log)
    else:
        STAGES[args.stage](args.out, log=log)


if __name__ == "__main__":
    main()
