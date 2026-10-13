#!/usr/bin/env python3
"""W4b-2c (docs/plans/2026-10-13-W4b-2c-continuation-prereg.md, §7 deviation 1): the short continuation -- WL (M32) with the capped
mean wall (M34) and its record (M35) through ponding onset, rain-off and rewetting on the dry-loam windows.

    B        the U gates, W4b-2w's T suite under "capped" (U11), the network and cases suites      -> W4b2c_B.json
    I        each window from t = 0 to A's stop, WL on, the mean wall: D's chunks 0-13 and A's chunks -> W4b2c_I_fo.json, W4b2c_I_rc.json
    K        each window from t = 0 to t_c, the controlled schedule, WL + M34 at tol_p (+ K0, K-A, K6) -> W4b2c_K_<w>.json
    K10      K at tol_p / 10, max_iter 16                                                            -> W4b2c_K10_<w>.json
    Km       K with the mean wall                                                                    -> W4b2c_Km_<w>.json
    summary  S, Tm, the combined reading, the predictions                                            -> W4b2c_gates.json

D's runs and checkpoints are W4b-2n's, A's runs W4b-2w's (read only). Every run directory is fresh (an existing one is moved aside,
never overwritten); a JSON once written is not rewritten, and a stage refuses to run over one. Stops (prereg §1): a U gate fails
-> nothing native; I fails -> stop; K0 fails -> stop; K stopped before the first endpoint -> stop.

    PARFLOW_DIR=~/parflow/install caffeinate -s -i .venv/bin/python parflow/cases/w4b2c.py --stage K --out ~/parflow-runs/w4b2c
"""
import argparse
import json
import os
import subprocess
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "network")))

import w4b_ladder as w                                             # noqa: E402
import w4b2n as n2                                                 # noqa: E402
import w4b2e as e                                                  # noqa: E402
import w4b2w as ww                                                 # noqa: E402
from pids_network.sidecar import parflow_host as ph                # noqa: E402

PREREG = "docs/plans/2026-10-13-W4b-2c-continuation-prereg.md"
OUT = os.path.expanduser("~/parflow-runs/w4b2c")
SRC = e.SRC                                                        # W4b-2n's archive (D; read only)
SRC_W = ww.OUT                                                     # W4b-2w's archive (A; read only)
WINDOWS = ww.WINDOWS
TOL_V = 1e-12                                                      # m^3 (W4b-2w deviation 2)
TOL_P = w.FEEDBACK_1D["tol_p"]
STAB_FRAC = 0.01                                                   # §3.4: 1 % of K's A_cum(e)
K5_FRAC = 0.01                                                     # §3.3 K5: 1 % of A_cum(t_c)
CAP_MIN = dict(I=10, K=60, K10=120, Km=60)                         # §5, per window
K0_LAST = 13                                                       # §3.2: chunks 0-13 reproduce D
A_START = 14
ONSET_RANGE = (0.07, 0.20)                                         # P4

# §2.5: the controlled schedule and the common endpoints, multiples of the quantized nominals (ph.rnd)
_S, _R = w.DT_STORM, w.DT_REC
T_A = ph.rnd(72 * _S)
T_B = ph.rnd(T_A + 6 * _R)
T_C = ph.rnd(T_B + 24 * _S)
ENDPOINTS = (ph.rnd(24 * _S), ph.rnd(36 * _S), ph.rnd(48 * _S), ph.rnd(60 * _S), T_A, ph.rnd(T_A + 2 * _R), ph.rnd(T_A + 4 * _R), T_B,
             ph.rnd(T_B + 12 * _S), T_C)
SCHEDULE = ((0.0, T_A, w.RATE), (T_B, T_C, w.RATE))
EXTRA = tuple(x for x in ENDPOINTS if x not in (T_A, T_B, T_C))
QUANTITIES = ("A", "A_wet", "A_dry", "I", "R", "Q", "Roff", "V_tot")

ARMS = dict(K=dict(wall="capped", tight=False, checkpoints=True),
            K10=dict(wall="capped", tight=True, checkpoints=False),
            Km=dict(wall="mean", tight=False, checkpoints=False))
STAGE_JSON = dict(B=["W4b2c_B"], I=["W4b2c_I_fo", "W4b2c_I_rc"], K=["W4b2c_K_fo", "W4b2c_K_rc"], K10=["W4b2c_K10_fo", "W4b2c_K10_rc"],
                  Km=["W4b2c_Km_fo", "W4b2c_Km_rc"], summary=["W4b2c_gates"])
WL_W4B2W = ("version", "kind", "branch", "sigma", "eligibility", "books", "pressure", "corrected", "transfer_gap_m3", "newton_resid_max",
            "dry_per_area", "slices", "placement")                    # the `wl` block's keys as W4b-2w landed (deviation 1 (c))


def feedback_of(arm):
    fb = dict(w.FEEDBACK_1D)
    if ARMS[arm]["tight"]:                                         # §2.6: tol_p / 10, max_iter 16
        fb.update(tol_p=0.1 * TOL_P, max_iter=16)
    return fb


# ---- the readers (prereg §3) ------------------------------------------------------------------------------------------------
def _branches(rec):
    return rec["wl"]["branch"]


def census(retained, t_a, t_b, vmax=None, tol=TOL_V):
    """K3 (§3.3): per retained chunk and segment -- onset (V0 <= tol, V_end > tol), depletion (V0 > tol, V_end <= tol), supply end
    ("wl" -> "empty"), rewetting ("empty" -> "wl"/"head" at t >= t_b on a segment that was "wl"/"head" before t_a), full
    (V_end >= V_max (1 - 1e-12)). Exercised: onset in [0, t_a), depletion and supply end in [t_a, t_b), rewetting at t >= t_b."""
    recs = sorted(retained, key=lambda r: float(r["t"]))
    eps = 1e-9
    events, active_before_a, prev = [], set(), None
    vt_peak = 0.0
    for r in recs:
        t, br, b = float(r["t"]), _branches(r), r["wl"]["books"]
        vt_peak = max(vt_peak, float(sum(b["V_end"])))
        for k, x in enumerate(br):
            if x is None:
                continue
            V0, Ve = float(b["V0"][k]), float(b["V_end"][k])
            ev = lambda kind: events.append(dict(kind=kind, seg=k, k=int(r["k"]), t=t))
            if V0 <= tol and Ve > tol:
                ev("onset")
            if V0 > tol and Ve <= tol:
                ev("depletion")
            if prev is not None and prev[k] == "wl" and x == "empty":
                ev("supply_end")
            if prev is not None and prev[k] == "empty" and x in ("wl", "head") and t >= t_b - eps and k in active_before_a:
                ev("rewetting")
            if vmax is not None and Ve >= float(vmax[k]) * (1.0 - 1e-12):
                ev("full")
        if t < t_a - eps:
            active_before_a |= {k for k, x in enumerate(br) if x in ("wl", "head")}
        prev = br
    first = {}
    for x in events:
        first.setdefault(x["kind"], x["t"])
    inp = lambda x, lo, hi: lo - eps <= x["t"] < hi - eps
    exercised = dict(onset=any(x["kind"] == "onset" and inp(x, 0.0, t_a) for x in events),
                     depletion=any(x["kind"] == "depletion" and inp(x, t_a, t_b) for x in events),
                     supply_end=any(x["kind"] == "supply_end" and inp(x, t_a, t_b) for x in events),
                     rewetting=any(x["kind"] == "rewetting" and x["t"] >= t_b - eps for x in events))
    at_a = [r for r in recs if abs(float(r["t"]) + float(r["dt"]) - t_a) <= eps]
    ponded_at_a = sum(1 for v in at_a[-1]["wl"]["books"]["V_end"] if v > tol) if at_a else None
    counts = {}
    for x in events:
        counts[x["kind"]] = counts.get(x["kind"], 0) + 1
    depleted_by_b = sorted({x["seg"] for x in events if x["kind"] == "depletion" and x["t"] < t_b - eps})
    return dict(events=events, exercised=exercised, first=first, counts=counts, ponded_at_t_a=ponded_at_a, V_tot_peak=vt_peak,
                depleted_by_t_b=depleted_by_b)


def empty_boundary(rec, tol=TOL_V):
    """§3.3 K1: some segment at V0 <= tol or V_end <= tol with water present (inflow > 0 or V0 > tol)."""
    b, inflow = rec["wl"]["books"], rec["inflow"]
    for k, x in enumerate(_branches(rec)):
        if x is None:
            continue
        V0, Ve = float(b["V0"][k]), float(b["V_end"][k])
        if (V0 <= tol or Ve <= tol) and (float(inflow[k]) > 0.0 or V0 > tol):
            return True
    return False


def k1_reading(rows):
    """K1 (§3.3) on the chunks in order, each dict(rec=retained record, attempt, flagged, evaluations): "repeated empty-branch
    failure" is any flagged chunk, or two consecutive empty-boundary chunks both halved; otherwise "none"."""
    eb = [empty_boundary(x["rec"]) for x in rows]
    why = None
    for x in rows:
        if x["flagged"]:
            why = f"repeated empty-branch failure (flagged at t {float(x['rec']['t']):.6f})"
            break
    if why is None:
        for i in range(1, len(rows)):
            if eb[i - 1] and eb[i] and rows[i - 1]["attempt"] > 0 and rows[i]["attempt"] > 0:
                why = f"repeated empty-branch failure (halved at t {float(rows[i - 1]['rec']['t']):.6f} and {float(rows[i]['rec']['t']):.6f})"
                break
    ev = [int(x["evaluations"]) for x in rows]
    return dict(chunks=len(rows), flagged=int(sum(bool(x["flagged"]) for x in rows)), halved=int(sum(x["attempt"] > 0 for x in rows)),
                evaluations_mean=(float(np.mean(ev)) if ev else None), evaluations_max=(max(ev) if ev else None),
                empty_boundary_chunks=int(sum(eb)), repeated_empty_branch_failure=(why or "none"))


def integrated(z, endpoints=ENDPOINTS):
    """§3.4: the integrated transfers at each endpoint the run reached, cumulative from t = 0 [m^3]: A (accepted; wet, dry), I (the
    network inflow), R (the return + spill to the host), Q (the outlet), Roff (the edge runoff), and the network storage V_tot."""
    t = np.asarray(z["times"], float)
    dt = np.diff(t)
    ex = np.asarray(z["exchange_rate"], float)[1:] * dt
    ew = np.asarray(z["exchange_wet"], float)[1:] * dt
    ed = np.asarray(z["exchange_dry"], float)[1:] * dt
    inf = np.asarray(z["network_inflow"], float)[1:]
    R = np.asarray(z["return_seg"], float).sum(axis=1)[1:] * dt + np.asarray(z["spill"], float)[1:]
    Q = np.asarray(z["outlet_vol"], float)[1:]
    Ro = np.asarray(z["runoff_rate"], float)[1:] * dt
    V = np.asarray(z["V_seg"], float).sum(axis=1)
    out = {}
    for x in endpoints:
        hit = np.flatnonzero(np.abs(t - float(x)) <= 1e-9)
        if not hit.size:
            continue
        i = int(hit[0])
        out[float(x)] = dict(A=float(ex[:i].sum()), A_wet=float(ew[:i].sum()), A_dry=float(ed[:i].sum()), I=float(inf[:i].sum()),
                             R=float(R[:i].sum()), Q=float(Q[:i].sum()), Roff=float(Ro[:i].sum()), V_tot=float(V[i]))
    return out


def stability(XK, XB, frac=STAB_FRAC, labels=("stable", "not stable")):
    """S / Tm (§3.4, §3.5): XB against the reference XK at every endpoint both reached, on the scale s(e) = XK's A at e."""
    common = sorted(x for x in XK if x in XB)
    missing = sorted(x for x in XK if x not in XB)
    rows, first, worst = [], None, 0.0
    for x in common:
        s = abs(float(XK[x]["A"]))
        for q in QUANTITIES:
            if q not in XK[x] or q not in XB[x]:
                continue
            d = abs(float(XB[x][q]) - float(XK[x][q]))
            f = d / s if s > 0.0 else (float("inf") if d > 0.0 else 0.0)
            own = abs(float(XK[x][q]))
            rows.append(dict(e=x, quantity=q, diff=d, scale=s, frac=f, own_rel=(d / own if own > 0.0 else None)))
            worst = max(worst, f)
            if first is None and d > frac * s:
                first = dict(e=x, quantity=q, diff=d, scale=s, frac=f)
    if not common:
        reading = "not readable"
    elif first is not None:
        reading = f"{labels[1]} (first e {first['e']}, {first['quantity']})"
    elif missing:
        reading = f"readable to {common[-1]}"
    else:
        reading = labels[0]
    return dict(reading=reading, max_frac=worst, first=first, compared=common, missing=missing, rows=rows)


def timing(XK, Xm):
    return stability(XK, Xm, labels=("timing immaterial at the 1 % scale", "material"))


def d_failures(chunks):
    """Tm (§3.5): the retained chunks failing clause (d), with each failing segment's branch, correction and step-wise record."""
    out = []
    for c in chunks:
        if "d" not in c["clauses"]["failing"]:
            continue
        r = c["rec"]
        segs = []
        for k in c["clauses"]["detail"]["d"]:
            p = r["wl"]["pressure"]
            segs.append(dict(seg=k, branch=r["wl"]["branch"][k], corrected=r["wl"]["corrected"][k], ok=p["ok"][k], n_viol=p["n_viol"][k],
                             n_steps=p["n_steps"][k], q_at=p["q_at"][k], Qcap_at=p["Qcap_at"][k]))
        out.append(dict(k=c["k"], t=c["t"], segs=segs))
    return out


def k5_reading(retained, A_tc):
    """K5 (§3.3): the wet part's counterfactual soil -> fill volume over the run [m^3]; "material" above 1 % of A_cum(t_c)."""
    tot, mx, n_adv = 0.0, 0.0, 0
    for r in retained:
        for x in r["wl"].get("wet_gain_cf") or []:
            if x is None:
                continue
            tot += float(x["gross_out"])
            mx = max(mx, float(x["gross_out"]))
            n_adv += int(bool(x["advanced"]))
    lim = K5_FRAC * abs(float(A_tc)) if A_tc is not None else None
    return dict(gross_out_m3=tot, max_segment_chunk_m3=mx, advanced=n_adv, limit_m3=lim,
                reading=(None if lim is None else ("material" if tot > lim else "immaterial here")))


def combined_reading(I_pass, K0_pass, KA_pass, k1, adm_all, m28, k6_pass, cost_limited, S):
    """§3.6, on K with S."""
    if not I_pass or not K0_pass or KA_pass is False:
        return "not admissible (identity)"
    if cost_limited:
        return f"cost-limited ({cost_limited})"
    if k1 != "none":
        return k1
    if not adm_all or not m28 or k6_pass is False:
        return "not admissible (clause, transition)"
    if S is None or S != "stable":
        return "admissible, not stable"
    return "admissible, stable continuation"


# ---- the runs -------------------------------------------------------------------------------------------------------------------
def _refuse(out, names, only=None):
    for nm in names:
        if only and not any(nm.endswith("_" + o) for o in only.split(",")):
            continue
        if os.path.exists(os.path.join(out, nm + ".json")):
            raise SystemExit(f"{nm}.json exists (immutable): the stage is not re-run")


def _win(name):
    """D's window (W4b-2e's `window`) and A's run (W4b-2w)."""
    win = e.window(name)
    A = n2._fl()._load_json(SRC_W, f"W4b2w_A_{name}")
    win["A_dir"] = os.path.join(SRC_W, f"A_{name}")
    win["A_stop_t"] = float(A["stop_t"])
    return win


def _arm_run(out, tag, win, arm, stop_t=None, cap_min=60, checkpoints=None, log=print):
    """One arm from t = 0 under the controlled schedule (§2.5, §2.6); (run JSON pieces, wd)."""
    import w4b2
    n2._fresh(out, tag)
    wd = w.fresh(os.path.join(out, tag))
    psi, cfg, S_eff, kw = w4b2.v4_kw("loam", "dry", win["kind"], "L1")
    kw["feedback"] = feedback_of(arm)
    ck = ARMS[arm]["checkpoints"] if checkpoints is None else checkpoints
    t0 = time.perf_counter()
    r = dict(prereg=PREREG, tag=tag, arm=arm, window=win["name"], correction_wall=ARMS[arm]["wall"], feedback=kw["feedback"],
             schedule=[list(x) for x in SCHEDULE], extra_switches=list(EXTRA), t_end=T_C, stop_t=stop_t)
    try:
        cpl, _res, _host = w.run_coupled(cfg, win["kind"], S_eff, wd, log=log, ic=("const", psi), rain_schedule=SCHEDULE, extra_switches=EXTRA,
                                         t_end=T_C, stop_t=stop_t, host_tol_factor=1.0, archive_iterates=True, incremental=True, checkpoints=ck,
                                         stop_flagged=3, wall_cap_s=cap_min * 60.0, water_limited=True, correction_wall=ARMS[arm]["wall"],
                                         wet_gain_diag=True, log_header=dict(prereg=PREREG, arm=arm, window=win["name"]), **kw)
        r["infeasible"] = None
    except RuntimeError as err:
        cpl, r["infeasible"] = None, f"stalled: {err}"
    except SystemExit as err:
        cpl, r["infeasible"] = None, f"ParFlow aborted (pftools sys.exit {err.code})"
    r["wall_s"] = time.perf_counter() - t0
    r["native"] = n2.native_totals(wd)
    if cpl is not None:
        r.update(stopped=cpl.get("stopped"), t_end_coupler=cpl["t_end_coupler"], t_end_host=cpl["t_end_host"],
                 coupled={k: v for k, v in cpl.items() if not isinstance(v, (list, dict))})
    return r, wd


def _deck_chunk(name):
    m = n2._DECK.match(name + ".out.pftcl")
    return int(m.group(1)) if m else None


def sub_identity(d_dir, x_dir, k1, ck_ref, lanes):
    """K0 / I (1) (§3.2, deviation 1 (d)): chunks 0..k1 of a run from t = 0 against D's -- the records (R0 fields), the decks of
    those chunks, the times, rows and series, and the run's checkpoint at chunk k1 + 1's start against D's (host fields, the
    sub-models' states, the drywell's last exchange)."""
    import w4b1dd_diag as dd
    zD, zX = (np.load(os.path.join(d, "coupled.npz"), allow_pickle=True) for d in (d_dir, x_dir))
    cl = {}
    rD = [r for r in n2._records(d_dir)["records"] if int(r["k"]) <= k1]
    rX = [r for r in n2._records(x_dir)["records"] if int(r["k"]) <= k1]
    cl["1_records"] = dict(pass_=bool(n2.records_identical(rD, rX)["pass_"]), records=n2.records_identical(rD, rX))
    bad, n = [], 0
    for f in sorted(os.listdir(x_dir)):
        if not n2._DECK.match(f) or _deck_chunk(f[:-len(".out.pftcl")]) > k1:
            continue
        nm = f[:-len(".out.pftcl")]
        n += 1
        if not os.path.exists(os.path.join(d_dir, f)) or n2._deck_keys(os.path.join(x_dir, f)) != n2._deck_keys(os.path.join(d_dir, f)):
            bad.append(dict(name=nm, why="deck"))
            continue
        pa, pb = (os.path.join(dd_, f"{nm}.out.press.00001.pfb") for dd_ in (x_dir, d_dir))
        if not (os.path.exists(pa) and os.path.exists(pb)) or open(pa, "rb").read() != open(pb, "rb").read():
            bad.append(dict(name=nm, why="press"))
    want = {f for f in os.listdir(d_dir) if n2._DECK.match(f) and _deck_chunk(f[:-len(".out.pftcl")]) <= k1}
    have = {f for f in os.listdir(x_dir) if n2._DECK.match(f) and _deck_chunk(f[:-len(".out.pftcl")]) <= k1}
    cl["2_native"] = dict(pass_=bool(n > 0 and not bad and want == have), compared=n, bad=bad[:50], missing=sorted(want ^ have)[:20])
    tD, tX = np.asarray(zD["times"], float), np.asarray(zX["times"], float)
    cl["3_times"] = dict(pass_=bool(len(tX) >= k1 + 2 and e._same(tD[:k1 + 2], tX[:k1 + 2])))
    rowsD, rowsX = json.loads(str(zD["rows"]))[:k1 + 1], json.loads(str(zX["rows"]))[:k1 + 1]
    rbad = [dict(row=i, field=f) for i, (a, b) in enumerate(zip(rowsD, rowsX)) for f in sorted(set(a) | set(b)) if e._js(a.get(f)) != e._js(b.get(f))]
    cl["4_rows"] = dict(pass_=bool(len(rowsD) == len(rowsX) == k1 + 1 and not rbad), bad=rbad[:50])
    kD = e._series_keys(zD, len(tD))
    sbad = []
    for key in kD:
        if key not in zX.files:
            sbad.append(key)
            continue
        a, b = np.asarray(zD[key]), np.asarray(zX[key])
        ok = e._same(a[:, :k1 + 2], b[:, :k1 + 2]) if key.startswith("lane_") else e._same(a[:k1 + 2], b[:k1 + 2])
        if not ok:
            sbad.append(key)
    cl["5_series"] = dict(pass_=not sbad, bad=sbad, compared=len(kD))
    ckD = dd.load_ck(ck_ref)
    ckX = dd.load_ck(os.path.join(x_dir, "checkpoints", f"c{k1 + 2:04d}.npz"))
    cbad = [f for f in e.END_FIELDS if not e._same(ckD["host"][f], ckX["host"][f])]
    for part in ("subs", "dry"):
        for sid, st in ckD[part].items():
            for key, v in st.items():
                if not e._same(np.asarray(v), np.asarray(ckX[part][sid][key])):
                    cbad.append(f"{part}:{sid}:{key}")
    for sid, v in (ckD.get("dw_E") or {}).items():
        if not e._same(v, ckX["dw_E"][sid]):
            cbad.append(f"dw_E:{sid}")
    for key in ("t", "V"):
        if not e._same(np.asarray(ckD[key]), np.asarray(ckX[key])):
            cbad.append(key)
    cl["6_state"] = dict(pass_=not cbad, bad=cbad[:50], against=os.path.basename(ck_ref))
    return dict(passes=bool(all(c["pass_"] for c in cl.values())), clauses=cl)


def _wl_w(r):
    return {k: v for k, v in r["wl"].items() if k in WL_W4B2W}


def a_identity(a_dir, x_dir, chunks):
    """I (2) / K-A (§3.2): the run's records of `chunks` against A's (A's k + 14), on the R0 fields and the `wl` block's W4b-2w keys."""
    rA = [r for r in n2._records(a_dir)["records"] if A_START + int(r["k"]) in chunks]
    rX = [r for r in n2._records(x_dir)["records"] if int(r["k"]) in chunks]
    rec = n2.records_identical(rA, rX)
    wbad = [i for i, (a, b) in enumerate(zip(rA, rX)) if e._js(_wl_w(a)) != e._js(_wl_w(b))]
    return dict(passes=bool(rec["pass_"] and not wbad and len(rA) == len(rX) and rA), chunks=sorted(chunks), records=rec, wl_bad=wbad[:50],
                n=len(rX))


def _retained_by_chunk(records):
    out = {}
    for r in records:
        if r["retained"]:
            out[int(r["k"])] = r
    return out


def _chunk_rows(records, z):
    byk = n2.by_chunk(records)
    ret = _retained_by_chunk(records)
    fl_ = np.asarray(z["fb_flag"], bool)
    rows = []
    for j in sorted(ret):
        rec = ret[j]
        ev = sum(len(v) for v in byk[j].values())
        cl = ww.wl_clauses(rec)
        rows.append(dict(k=j, t=float(rec["t"]), dt=float(rec["dt"]), attempt=int(rec["attempt"]), evaluations=int(ev),
                         flagged=bool(fl_[j + 1]) if j + 1 < fl_.size else None, clauses=cl, rec=rec))
    return rows


def _probe_k6(out, tag, win, ck_path, ret, log=print):
    """K6 (§3.3): the retained iterate re-evaluated once from K's checkpoint at its attempt, in K's construction; equal on
    M0_COUPLED + wl + m34."""
    import w4b2
    n2._fresh(out, tag)
    wd = w.fresh(os.path.join(out, tag))
    psi, cfg, S_eff, kw = w4b2.v4_kw("loam", "dry", win["kind"], "L1")
    kw["feedback"] = feedback_of("K")
    ck = ww._load_ck(ck_path)
    Psi = {int(k): v for k, v in ret["Psi_in"].items()}
    plan = lambda evaluate, info: evaluate(ret["V_mid_in"], Psi, host=True)
    got, _none, _host = w.run_coupled(cfg, win["kind"], S_eff, wd, log=log, ic=("const", psi), start=ck, src_dir=os.path.join(out, "K_" + win["name"]),
                                      rain_schedule=SCHEDULE, extra_switches=EXTRA, t_end=T_C, host_tol_factor=1.0, probe=plan, water_limited=True,
                                      probe_attempt=int(ret["attempt"]), correction_wall="capped", wet_gain_diag=True, **kw)
    got = json.loads(json.dumps(got["probe"], default=float))
    with open(os.path.join(wd, "probe_records.json"), "x") as f:
        json.dump(got, f)
    rt = lambda x: json.loads(json.dumps(x, default=float))
    return ww.fields_identical(rt(ret), got, e.M0_COUPLED + ("wl", "m34"))


def _vmax(win):
    """The window's per-segment V_max [m^3] (run_coupled's chain, as coupler_for builds it)."""
    import w4b2
    psi, cfg, S_eff, kw = w4b2.v4_kw("loam", "dry", win["kind"], "L1")
    net = w.chain(cfg, win["kind"], S_eff, profile=kw.get("profile", "continuous"), **(kw.get("chain_kw") or {}))[0]
    return [float(x) for x in net.V_max()]


def read_arm(r, wd, win, arm):
    """K1-K5 (and the identities K0 / K-A on K) on one arm's run directory."""
    fl = n2._fl()
    z = fl._npz(os.path.join(wd, "coupled.npz"))
    recs = n2._records(wd)["records"]
    rows = _chunk_rows(recs, z)
    stopped = r.get("stopped") or {}
    k1 = k1_reading(rows)
    k1.update(wall_s=r["wall_s"], native=r["native"], halvings=r.get("coupled", {}).get("feedback_halvings"),
              host_restores=r.get("coupled", {}).get("feedback_host_restores"), stopped=stopped,
              cost_limited=(f"t {stopped.get('t')}" if stopped.get("reason") == "wall_cap" else None))
    fails = [dict(k=x["k"], t=x["t"], failing=x["clauses"]["failing"], detail={c: x["clauses"]["detail"][c] for c in x["clauses"]["failing"]})
             for x in rows if not x["clauses"]["admissible"]]
    closure_ok, m28 = ww._closure_ok(z)
    k2 = dict(admissible_all=not fails, failing_chunks=fails[:100], n_failing=len(fails), M28=m28, closure_ok=closure_ok)
    ret = [x["rec"] for x in rows]
    vmax = _vmax(win)
    X = integrated(z)
    k3 = census(ret, T_A, T_B, vmax=vmax)
    k3["events"] = k3["events"][:2000]
    cpl = r.get("coupled", {})
    k4 = dict(M28_closure_ok=closure_ok, ledger_resid=float(fl._json(z, "coupler_ledger")["resid"]),
              host_resid_over_rain=cpl.get("host_resid_over_rain"), resid_over_rain=cpl.get("resid_over_rain"), ledger_gap_m3=cpl.get("ledger_gap_m3"),
              exchange_m3=cpl.get("exchange_m3"))
    A_tc = X[max(X)]["A"] if X else None
    k5 = k5_reading(ret, A_tc)
    m34_paths = {}
    for x in ret:
        for m in x.get("m34") or []:
            if m is not None:
                m34_paths[m["path"]] = m34_paths.get(m["path"], 0) + 1
    out = dict(K1=k1, K2=k2, K3=k3, K4=k4, K5=k5, integrated={str(k): v for k, v in X.items()}, m34_paths_retained=m34_paths,
               d_failures=d_failures(rows), chunks=[dict(k=x["k"], t=x["t"], dt=x["dt"], attempt=x["attempt"], evaluations=x["evaluations"],
                                                         flagged=x["flagged"], failing=x["clauses"]["failing"],
                                                         branches={b: sum(1 for y in x["rec"]["wl"]["branch"] if y == b) for b in ("wl", "head", "empty")},
                                                         V_tot=float(sum(x["rec"]["wl"]["books"]["V_end"])), inflow=float(sum(x["rec"]["inflow"])),
                                                         accepted=float(sum(x["rec"]["accepted"])),
                                                         paths=[(m or {}).get("path") for m in (x["rec"].get("m34") or [])]) for x in rows])
    out["records_0_13_equal_D"] = bool(n2.records_identical([q for q in n2._records(win["dwd"])["records"] if int(q["k"]) <= K0_LAST],
                                                             [q for q in recs if int(q["k"]) <= K0_LAST])["pass_"])
    return out, rows


# ---- the stages -----------------------------------------------------------------------------------------------------------------
def stage_B(out, log=print):
    """The U gates (tests/test_w4b2c.py, U11 inside it), the whole network suite and the cases suite, once; archived (P1)."""
    _refuse(out, STAGE_JSON["B"])
    os.makedirs(out, exist_ok=True)
    net_dir = os.path.normpath(os.path.join(HERE, "..", "..", "network"))
    import xml.etree.ElementTree as ET
    res = {}
    t0 = time.perf_counter()
    for key, cwd, args in (("U", net_dir, ["tests/test_w4b2c.py"]), ("network", net_dir, ["tests"]), ("cases", HERE, ["."])):
        xml = os.path.join(out, f"B_{key}_junit.xml")
        if os.path.exists(xml):
            raise SystemExit(f"{xml} exists (immutable)")
        p = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", f"--junitxml={xml}"] + args, cwd=cwd, capture_output=True, text=True)
        cases = {}
        for tc in ET.parse(xml).getroot().iter("testcase"):
            st = ("failed" if tc.find("failure") is not None or tc.find("error") is not None else
                  ("skipped" if tc.find("skipped") is not None else "passed"))
            cases[f"{tc.get('classname')}::{tc.get('name')}"] = st
        counts = {s: sum(1 for v in cases.values() if v == s) for s in ("passed", "failed", "skipped")}
        res[key] = dict(returncode=p.returncode, counts=counts, failed=[k for k, v in cases.items() if v == "failed"],
                        tail=p.stdout.splitlines()[-3:], cases=(cases if key == "U" else None))
        log(f"  B {key}: {counts}; rc {p.returncode}")
    u_cases = res["U"]["cases"]
    r = dict(prereg=PREREG, wall_s=time.perf_counter() - t0, results=res, u_pass=bool(res["U"]["returncode"] == 0 and u_cases),
             all_pass=bool(all(v["returncode"] == 0 for v in res.values())))
    n2._fl()._save_json(out, "W4b2c_B", r)
    log(f"  B: U pass {r['u_pass']}; all pass {r['all_pass']}; {r['wall_s']:.0f} s")
    if not r["u_pass"]:
        raise SystemExit("a U gate failed: no native stage runs (prereg §1)")


def _b_passed(out):
    B = n2._fl()._load_json(out, "W4b2c_B")
    if B is None or not B["u_pass"]:
        raise SystemExit("the U gates have not passed (W4b2c_B.json): no native stage runs (prereg §1)")
    return B


def _gate(out, stage):
    fl = n2._fl()
    got = {name: fl._load_json(out, f"W4b2c_{stage}_{name}") for name in WINDOWS}
    bad = [name for name, r in got.items() if r is None or not r[stage]["passes"]]
    if bad:
        raise SystemExit(f"gate {stage} has not passed on {bad}: the later stages are not run (prereg §1)")
    return got


def stage_I(out, only=None, log=print):
    _refuse(out, STAGE_JSON["I"], only)
    _b_passed(out)
    fl = n2._fl()
    for name in WINDOWS:
        if only and name not in only.split(","):
            continue
        win = _win(name)
        tag = f"I_{name}"
        r, wd = _arm_run(out, tag, win, "Km", stop_t=win["A_stop_t"], cap_min=CAP_MIN["I"], checkpoints=True, log=log)
        if r["infeasible"] is None:
            ck_ref = os.path.join(win["dwd"], "checkpoints", f"c{K0_LAST + 2:04d}.npz")
            i1 = sub_identity(win["dwd"], wd, K0_LAST, ck_ref, win["lanes"])
            a_chunks = sorted(A_START + int(x["k"]) for x in n2._records(win["A_dir"])["records"] if x["retained"])
            i2 = a_identity(win["A_dir"], wd, set(a_chunks))
            r["I"] = dict(passes=bool(i1["passes"] and i2["passes"]), D_0_13=i1, A=i2)
        else:
            r["I"] = dict(passes=False, why=r["infeasible"])
        fl._save_json(out, f"W4b2c_{tag}", r)
        log(f"  I {name}: passes {r['I']['passes']}; {r['wall_s']:.0f} s")


def stage_arm(out, arm, only=None, log=print):
    _refuse(out, STAGE_JSON[arm], only)
    _b_passed(out)
    _gate(out, "I")
    if arm != "K":
        for name in WINDOWS:
            Kj = n2._fl()._load_json(out, f"W4b2c_K_{name}")
            if Kj is None or not Kj.get("K0", {}).get("passes"):
                raise SystemExit(f"K0 has not passed on {name}: the later stages are not run (prereg §1)")
            if Kj.get("t_end_coupler", 0.0) < ENDPOINTS[0] - 1e-9:
                raise SystemExit(f"K stopped before the first endpoint on {name} (prereg §1)")
    fl = n2._fl()
    for name in WINDOWS:
        if only and name not in only.split(","):
            continue
        win = _win(name)
        tag = f"{arm}_{name}"
        r, wd = _arm_run(out, tag, win, arm, cap_min=CAP_MIN[arm], log=log)
        if r["infeasible"] is None:
            rd, rows = read_arm(r, wd, win, arm)
            r.update(rd)
            if arm == "K":
                ck_ref = os.path.join(win["dwd"], "checkpoints", f"c{K0_LAST + 2:04d}.npz")
                r["K0"] = sub_identity(win["dwd"], wd, K0_LAST, ck_ref, win["lanes"])
                a_chunks = sorted(A_START + int(x["k"]) for x in n2._records(win["A_dir"])["records"] if x["retained"])
                ret = {x["k"]: x["rec"] for x in rows}
                prefix = []
                for kk in a_chunks:
                    paths = [(m or {}).get("path") for m in (ret.get(kk, {}).get("m34") or [])]
                    if kk not in ret or any(p not in (None, "mean") for p in paths):
                        break
                    prefix.append(kk)
                r["K_A"] = dict(a_identity(win["A_dir"], wd, set(prefix)), prefix=prefix, a_chunks=a_chunks,
                                vacuous=not prefix) if prefix else dict(passes=None, vacuous=True, prefix=[], a_chunks=a_chunks)
                k6 = {}
                ev = r["K3"]["events"]
                for kind in ("onset", "depletion", "supply_end", "rewetting"):
                    ks = [x["k"] for x in ev if x["kind"] == kind]
                    if not ks:
                        k6[kind] = None
                        continue
                    kk = min(ks)
                    ck_path = os.path.join(wd, "checkpoints", f"c{kk + 1:04d}.npz")
                    k6[kind] = dict(k=kk, **_probe_k6(out, f"K6_{name}_{kind}", win, ck_path, ret[kk], log=log))
                r["K6"] = dict(passes=bool(all(v["pass_"] for v in k6.values() if v is not None) and any(v is not None for v in k6.values())),
                               by_kind=k6)
        fl._save_json(out, f"W4b2c_{tag}", r)
        log(f"  {arm} {name}: t_end {r.get('t_end_coupler')}; K1 {r.get('K1', {}).get('repeated_empty_branch_failure')}; "
            f"admissible {r.get('K2', {}).get('admissible_all')}; {r['wall_s']:.0f} s")
        if arm == "K" and r.get("K0") is not None and not r["K0"]["passes"]:
            raise SystemExit(f"K0 failed on {name}: stop (prereg §1)")


def stage_K(out, only=None, log=print):
    return stage_arm(out, "K", only, log)


def stage_K10(out, only=None, log=print):
    return stage_arm(out, "K10", only, log)


def stage_Km(out, only=None, log=print):
    return stage_arm(out, "Km", only, log)


def _X(r):
    return {float(k): v for k, v in (r or {}).get("integrated", {}).items()}


def score_predictions(B, win, wall_total_s):
    P = {}
    P["P1"] = dict(hit=bool(B and B["u_pass"]))
    P["P2"] = dict(hit=all(v["I"] is True for v in win.values()))
    P["P3"] = dict(hit=all(v["K0"] is True and v["K_A_full"] is True for v in win.values()))
    P["P4"] = dict(hit=all(v["first_onset_t"] is not None and ONSET_RANGE[0] <= v["first_onset_t"] <= ONSET_RANGE[1] for v in win.values()),
                   first_onset_t={k: v["first_onset_t"] for k, v in win.items()})
    P["P5"] = dict(hit=all(v["K1"] == "none" and v["K_flagged"] == 0 and v["K_admissible"] and v["K_M28"] and v["K6"] is True for v in win.values()))
    P["P6"] = dict(hit=all(v["Km_d_chunks"] >= 1 and v["Km_d_all_head_corrected"] and v["Km_other_clauses_ok"] for v in win.values()))
    P["P7"] = dict(hit=all(v["S"] == "stable" and v["S_max_frac"] is not None and v["S_max_frac"] <= 1e-3 for v in win.values()),
                   max_frac={k: v["S_max_frac"] for k, v in win.items()})
    P["P8"] = dict(hit=all(v["Tm"] == "timing immaterial at the 1 % scale" for v in win.values()))
    P["P9"] = dict(hit=all(v["exercised"] is not None and all(v["exercised"].values()) for v in win.values()))
    P["P10"] = dict(hit=all(v["K5"] == "immaterial here" and v["K5_m3"] is not None and v["K5_m3"] <= 1e-4 for v in win.values()))
    caps = dict(fo=30 * 60.0, rc=45 * 60.0)
    P["P11"] = dict(hit=bool(all(v["K_evals_mean"] is not None and v["K_evals_mean"] <= 5.0 and v["K_wall_s"] is not None and v["K_wall_s"] <= caps[k]
                                 and v["K10_wall_s"] is not None and v["K10_wall_s"] <= 2.0 * v["K_wall_s"] for k, v in win.items())
                             and wall_total_s <= 4 * 3600.0), wall_total_s=wall_total_s)
    return P


def summary_of(out):
    fl = n2._fl()
    get = lambda nm: fl._load_json(out, nm)
    B = get("W4b2c_B")
    win, wall_total = {}, 0.0
    for name in WINDOWS:
        I, K, K10, Km = (get(f"W4b2c_{s}_{name}") for s in ("I", "K", "K10", "Km"))
        for x in (I, K, K10, Km):
            wall_total += float((x or {}).get("wall_s") or 0.0)
        S = stability(_X(K), _X(K10)) if (K and K10) else None
        Tm = timing(_X(K), _X(Km)) if (K and Km) else None
        dK = (K or {}).get("d_failures", [])
        dM = (Km or {}).get("d_failures", [])
        km_fail = (Km or {}).get("K2", {}).get("failing_chunks", [])
        v = dict(I=(None if I is None else I["I"]["passes"]), K0=(None if K is None else K.get("K0", {}).get("passes")),
                 K_A=(None if K is None else K.get("K_A", {}).get("passes")),
                 K_A_full=(None if K is None else bool(K.get("K_A", {}).get("prefix") == K.get("K_A", {}).get("a_chunks") and K["K_A"].get("passes"))),
                 K1=(K or {}).get("K1", {}).get("repeated_empty_branch_failure"), K_flagged=(K or {}).get("K1", {}).get("flagged"),
                 K_admissible=(K or {}).get("K2", {}).get("admissible_all"), K_M28=(K or {}).get("K2", {}).get("closure_ok"),
                 K6=(K or {}).get("K6", {}).get("passes"), K_cost_limited=(K or {}).get("K1", {}).get("cost_limited"),
                 K_evals_mean=(K or {}).get("K1", {}).get("evaluations_mean"), K_wall_s=(K or {}).get("wall_s"), K10_wall_s=(K10 or {}).get("wall_s"),
                 Km_wall_s=(Km or {}).get("wall_s"), K_t_end=(K or {}).get("t_end_coupler"), K10_t_end=(K10 or {}).get("t_end_coupler"),
                 Km_t_end=(Km or {}).get("t_end_coupler"),
                 exercised=(K or {}).get("K3", {}).get("exercised"), first_onset_t=(K or {}).get("K3", {}).get("first", {}).get("onset"),
                 first=(K or {}).get("K3", {}).get("first"), counts=(K or {}).get("K3", {}).get("counts"),
                 K5=(K or {}).get("K5", {}).get("reading"), K5_m3=(K or {}).get("K5", {}).get("gross_out_m3"),
                 S=(None if S is None else S["reading"]), S_max_frac=(None if S is None else S["max_frac"]), S_first=(None if S is None else S["first"]),
                 Tm=(None if Tm is None else Tm["reading"]), Tm_max_frac=(None if Tm is None else Tm["max_frac"]), Tm_first=(None if Tm is None else Tm["first"]),
                 K_d_chunks=len(dK), Km_d_chunks=len(dM),
                 Km_d_all_head_corrected=bool(dM and all(s["branch"] == "head" and s["corrected"] for c in dM for s in c["segs"])),
                 Km_other_clauses_ok=bool(Km is not None and all(set(c["failing"]) <= {"d"} for c in km_fail)),
                 K10_K1=(K10 or {}).get("K1", {}).get("repeated_empty_branch_failure"), Km_K1=(Km or {}).get("K1", {}).get("repeated_empty_branch_failure"),
                 K10_admissible=(K10 or {}).get("K2", {}).get("admissible_all"), Km_admissible=(Km or {}).get("K2", {}).get("admissible_all"))
        v["combined"] = combined_reading(bool(v["I"]), bool(v["K0"]), v["K_A"], v["K1"] or "none", bool(v["K_admissible"]), bool(v["K_M28"]),
                                         v["K6"], v["K_cost_limited"], v["S"])
        v["S_rows"] = None if S is None else S["rows"]
        v["Tm_rows"] = None if Tm is None else Tm["rows"]
        win[name] = v
    return dict(prereg=PREREG, B=dict(u_pass=(None if B is None else B["u_pass"]), all_pass=(None if B is None else B["all_pass"])),
                windows=win, predictions=score_predictions(B, win, wall_total), wall_total_s=wall_total)


def stage_summary(out, log=print):
    _refuse(out, STAGE_JSON["summary"])
    g = summary_of(out)
    n2._fl()._save_json(out, "W4b2c_gates", g)
    brief = {k: {kk: vv for kk, vv in v.items() if not kk.endswith("_rows")} for k, v in g["windows"].items()}
    log(json.dumps(dict(B=g["B"], windows=brief, predictions=g["predictions"]), indent=1, default=float))


STAGES = {"B": stage_B, "I": stage_I, "K": stage_K, "K10": stage_K10, "Km": stage_Km, "summary": stage_summary}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True, choices=list(STAGES))
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--only", default=None)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    fn = STAGES[a.stage]
    if a.stage in ("I", "K", "K10", "Km"):
        fn(a.out, only=a.only)
    else:
        fn(a.out)


if __name__ == "__main__":
    main()
