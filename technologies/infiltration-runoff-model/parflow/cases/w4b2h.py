#!/usr/bin/env python3
"""W4b-2h (docs/plans/2026-10-30-W4b-2h-host-step-prereg.md, as amended §9): the host step at the joint arm's other settings.
Every run is W4b-2j's J construction (W'' + M40 + M43: W4b-2j's _arm_run and _finish, unchanged) with its registered settings
(submodel_dt_frac, host_max_step_frac, network_substeps):
    H16  (1/128, 1/16, 40)    H16 - J: the host cap /8 -> /16; J2 - H16: the radial and network refinement at host /16
    H32  (1/128, 1/32, 40)    H32 - H16: the next host level
    K    E1's candidate with the radial and host fractions halved and the substeps doubled (§3.4, §9-2); at most one

    B        tests/test_w4b2h.py, tests/test_w4b2j.py (+ the network and cases suites if shared code changed)       -> W4b2h_B.json
    H16, H32 the runs (§2), as two separate processes                                                             -> W4b2h_<run>.json
    M        --arm H16|H32|K: H1's meter on the run's accepted chunks (W4b-2j's stage_M under W4b-2h's names)      -> W4b2h_M_<run>.json
    E1       H16 and H32 against W''' (five parts apart, §9-3); the screens H32 - H16 and J2 - H16 (three states, §9-1);
             the candidate (§9-2); H16 - J and the split (§9-4); the carried sets (§9-6); the b/3 event comparisons       -> W4b2h_E1.json
    K        only on E1's candidate, with the table's settings                                                       -> W4b2h_K.json
    E        K against W''' and K - C (§9-1); the rectangle when C = H16 (§9-2); the package reading                  -> W4b2h_E.json
    summary  the predictions (§3.6 as amended §9-8)                                                                 -> W4b2h_gates.json
    diag     the landing diagnosis: why H32 is not accepted (A6); post hoc, archive only, gating nothing           -> W4b2h_diag.json
    kinsol   the landing diagnosis: the host's nonlinear solve per accepted step (KINSOL logs); post hoc              -> W4b2h_diag_kinsol.json
    review   Codex's landed review (2026-11-02): the full residual, the per-step attribution, the stopping norms; post hoc -> W4b2h_review.json

The numerical construction and W4b-2j's readers are reused by import, unchanged; only the stage plumbing that W4b-2j hard-wires to J
and J2 (its record, names and meter lookups) is adapted here (§9-7). J's and J2's values, acceptance and reads come from
~/parflow-runs/w4b2j/W4b2j_EJ.json and W4b2j_E.json (W''''s gate there is §8-2's); their dense series from W3/, J/, J2/ (read only), and
through W4b-2j's readers ~/parflow-runs/w4b2i/, w4b2v/, w4b2q/, w4b2s/. Every run directory is fresh; a JSON once written is not
rewritten. `pmset -g batt` is read before every launch, the meters and B included; a battery launch needs --battery-deviation naming a
W4b-2h §8 entry (§9-10). Every launch records its provenance (§9-6).

    PARFLOW_DIR=~/parflow/install caffeinate -s -i .venv/bin/python parflow/cases/w4b2h.py --stage H16 --out ~/parflow-runs/w4b2h
"""
import argparse
import contextlib
import copy
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from collections import Counter

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "network")))

import pf_logs                                                     # noqa: E402
import w4b2q as q                                                  # noqa: E402
import w4b2r as r                                                  # noqa: E402
import w4b2s as s                                                  # noqa: E402
import w4b2v as v                                                  # noqa: E402
import w4b2i as i                                                  # noqa: E402
import w4b2j as j                                                  # noqa: E402
import w4b1f_loam as fl                                            # noqa: E402

PREREG = "docs/plans/2026-10-30-W4b-2h-host-step-prereg.md"
OUT = os.path.expanduser("~/parflow-runs/w4b2h")
SRC_J, SRC_V = j.OUT, v.OUT
MODEL = os.path.normpath(os.path.join(HERE, "..", ".."))
ENDPOINTS, T_B = v.ENDPOINTS, v.T_B
RUNS = ("H16", "H32", "K")
SETTINGS = dict(H16=(1.0 / 128, 1.0 / 16, 40), H32=(1.0 / 128, 1.0 / 32, 40))
SETTINGS_OF = dict(H16=SETTINGS["H16"], H32=SETTINGS["H32"], J2=tuple(j.SETTINGS["J2"]))
ARCHIVED = dict(W3=20, J=40, J2=80)                                # W4b-2j's runs and their network substeps (strict M43)
CAP_MIN = dict(H16=120, H32=180, K=240)
CHANGE = dict(H16="J with the host cap rnd(chunk/16)", H32="J with the host cap rnd(chunk/32)",
              K="E1's candidate with the radial and host fractions halved and the network substeps doubled")
STATES = ("pass", "exceeds", "incomplete")
TABLE = {("pass", "pass"): "H16", ("exceeds", "pass"): "H32", ("pass", "exceeds"): "J2", ("exceeds", "exceeds"): None}   # (host, rn)
UNTESTED = dict(H16="both screens start at H16; a pass of each does not guarantee the joint pass (K tests the joint)",
                H32="the radial and network smallness was tested at host /16, not /32; host settlement at /32 was not tested",
                J2="the host settlement was tested at radial 1/128 and 40 substeps, not at J2's 1/256 and 80")
SETTLED_FRAC, SIXTH = 1.0 / 3.0, 1.0 / 6.0
N_COMPARABLE, N_EVENTS, N_CHUNKS = 1640, 80, q.N_K
CLOCK = dict(H16=1360, H32=2737)                                   # F3: the failure-free clock's accepted host steps
E_DEPTH, E_IV = "0.166656", "0.20831999999999998"
SETTLE8 = [("depth_mm", "row", k, E_DEPTH) for k in range(11, 19)]                       # §9-6
EXC22 = ([("depth_mm", "row", k, E_DEPTH) for k in range(19)] + [("depth_mm", "mean", None, E_DEPTH), ("iv_out", "total", None, E_IV),
                                                                  ("iv_net", "total", None, E_IV)])
NAMED_15 = list(j.NAMED_15)
_NAMED = set(NAMED_15)
W_IN = j.W_IN
STAGE_JSON = dict(B="W4b2h_B", H16="W4b2h_H16", H32="W4b2h_H32", K="W4b2h_K", E1="W4b2h_E1", E="W4b2h_E", summary="W4b2h_gates")
SHARED = ("network/pids_network", "parflow/cases/w4b_ladder.py", "parflow/cases/w4b2v.py", "parflow/cases/w4b2i.py")   # F1
RUN_PATH = SHARED + ("parflow/cases/w4b2j.py", "parflow/cases/w4b2h.py")
THREAD_ENV = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS")


def _m_key(arm):
    return f"W4b2h_M_{arm}"


# ==== §9-1 the three states (pure) ======================================================================================================
def run_complete(acc):
    """§9-1 (1): ran; acceptance exactly 'accepted'; reached t_b; no flagged chunk; no rung-2 chunk; all 8 endpoints read."""
    acc = acc or {}
    why = []
    if not acc.get("ran"):
        why.append("not run")
    if acc.get("acceptance") != "accepted":
        why.append(f"acceptance {acc.get('acceptance')!r}")
    if not acc.get("reached_t_b"):
        why.append("t_b not reached")
    if acc.get("flagged") != []:
        why.append(f"flagged {acc.get('flagged')!r}")
    if acc.get("rung2_chunks") != []:
        why.append(f"rung-2 chunks {acc.get('rung2_chunks')!r}")
    reads = acc.get("reads") or {}
    for e in ENDPOINTS:
        if str(e) not in reads:
            why.append(f"endpoint {e}: absent")
        elif reads[str(e)] is not None:
            why.append(f"endpoint {e}: {reads[str(e)]}")
    return (not why), why


def _num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return float("nan")


def compare(items_x, acc_x, x, items_y, acc_y, y, keys, frac=SETTLED_FRAC):
    """§9-1: X - Y on the registered comparable keys, signed and unrounded. 'incomplete' unless both runs are complete, both item lists
    have unique keys and exactly the registered comparable set, and every key is read on both sides with finite values and a finite,
    positive, equal b; then 'exceeds' if |X - Y| > frac b on a key, else 'pass'."""
    keys = [tuple(k) for k in keys]
    ks = set(keys)
    why = []
    for nm, acc in ((x, acc_x), (y, acc_y)):
        why += [f"{nm}: {w_}" for w_ in run_complete(acc)[1]]
    if not keys:
        why.append("no registered keys")
    if len(ks) != len(keys):
        why.append("registered keys not unique")
    maps = {}
    for nm, items in ((x, items_x), (y, items_y)):
        kk = [j._key(it) for it in items]
        if len(set(kk)) != len(kk):
            why.append(f"{nm}: {len(kk) - len(set(kk))} duplicate keys")
        comp = {j._key(it) for it in items if it.get("comparable")}
        if comp != ks:
            why.append(f"{nm}: the comparable set differs ({len(comp - ks)} extra, {len(ks - comp)} missing)")
        maps[nm] = {j._key(it): it for it in items}
    rows, missing, unread, bad = [], [], [], []
    for k in keys:
        a_, b_ = maps[x].get(k), maps[y].get(k)
        if a_ is None or b_ is None:
            missing.append(list(k))
            continue
        if not (j._read(a_, x) and j._read(b_, y)):
            unread.append(list(k))
            continue
        va, vb, ba, bb = _num(a_["values"][x]), _num(b_["values"][y]), _num(a_.get("b")), _num(b_.get("b"))
        if not (np.isfinite(va) and np.isfinite(vb) and np.isfinite(ba) and ba > 0.0 and ba == bb):
            bad.append(list(k))
            continue
        d = va - vb
        rows.append(dict(key=list(k), b=ba, d=d, over_b=abs(d) / ba))
    for lab, lst in (("missing", missing), ("not read", unread), ("not finite or b invalid", bad)):
        if lst:
            why.append(f"{len(lst)} keys {lab} (first {lst[0]})")
    exceed = [dict(key=r_["key"], d=r_["d"], over_b=r_["over_b"]) for r_ in rows if abs(r_["d"]) > frac * r_["b"]]
    complete = bool(not why and len(rows) == len(keys))
    top = max(rows, key=lambda r_: r_["over_b"]) if rows else None
    return dict(state=("incomplete" if not complete else ("exceeds" if exceed else "pass")), x=x, y=y, n=len(rows), n_keys=len(keys),
                max_over_b=(top["over_b"] if top else None), at=(top["key"] if top else None), exceed=exceed, n_exceed=len(exceed),
                n_over_sixth=sum(1 for r_ in rows if abs(r_["d"]) > SIXTH * r_["b"]), why=why[:50], rows=rows,
                note="a chosen screen on finite differences (b/3 = tau/27), not an error bound (§9-5)")


# ==== §9-2 the candidate (pure) ===========================================================================================================
def k_settings(c):
    """§3.4: one further joint refinement -- the radial and host fractions halved, the network substeps doubled."""
    return (float(c[0]) / 2.0, float(c[1]) / 2.0, int(c[2]) * 2)


def candidate(host, rn):
    """§3.4 as amended §9-2: (host settled at /16, radial and network small at /16) -> the provisional candidate and its K; an
    incomplete screen names none and runs no K."""
    if host not in STATES or rn not in STATES:
        raise ValueError(f"not a §9-1 state: {host!r}, {rn!r}")
    out = dict(host=host, rn=rn, C=None, C_settings=None, K=None, provisional=False, untested=None)
    if "incomplete" in (host, rn):
        return dict(out, reading="incomplete (screen)", note="an incomplete screen selects no candidate and is no numerical result")
    c_ = TABLE[(host, rn)]
    if c_ is None:
        return dict(out, reading="no candidate", note="no candidate selected by this rule; the two screens can fail on different items")
    return dict(out, C=c_, C_settings=tuple(SETTINGS_OF[c_]), K=k_settings(SETTINGS_OF[c_]), provisional=True, untested=UNTESTED[c_],
                reading=f"provisional candidate {c_}")


# ==== §9-4 the signed comparisons (pure; reported, gating nothing) ========================================================================
def _vals(items, arm):
    out = {}
    for x in items:
        if j._read(x, arm):
            val, b = _num(x["values"][arm]), _num(x.get("b"))
            if np.isfinite(val) and np.isfinite(b) and b > 0.0:
                out[j._key(x)] = (val, b)
    return out


def _sum(rows, f):
    if not rows:
        return dict(n=0)
    top = max(rows, key=lambda r_: abs(r_[f]) / r_["b"])
    return dict(n=len(rows), max_over_b=abs(top[f]) / top["b"], at=top["key"], n_over_sixth_b=sum(1 for r_ in rows if abs(r_[f]) > SIXTH * r_["b"]),
                n_over_third_b=sum(1 for r_ in rows if abs(r_[f]) > SETTLED_FRAC * r_["b"]))


def path_split(items_J, items_H16, items_J2, keys, named=SETTLE8):
    """§9-4: d_h1 = H16 - J, d_rn = J2 - H16, total = J2 - J on every key all three read; the residual of the split (roundoff), the
    opposite signs, and the keys where |total| <= b/3 while a part exceeds b/3. A path split, host first: not a decomposition."""
    vJ, vH, v2 = _vals(items_J, "J"), _vals(items_H16, "H16"), _vals(items_J2, "J2")
    rows, left = [], 0
    for k in map(tuple, keys):
        if k not in vJ or k not in vH or k not in v2:
            left += 1
            continue
        (a_, b_), (h_, _bh), (c_, _b2) = vJ[k], vH[k], v2[k]
        d1, d2, tot = h_ - a_, c_ - h_, c_ - a_
        rows.append(dict(key=list(k), read=True, b=b_, d_h1=d1, d_rn=d2, total=tot, residual=tot - (d1 + d2),
                         opposite=bool(d1 != 0.0 and d2 != 0.0 and np.sign(d1) != np.sign(d2)),
                         masked=bool(abs(tot) <= SETTLED_FRAC * b_ and max(abs(d1), abs(d2)) > SETTLED_FRAC * b_)))
    by = {tuple(r_["key"]): r_ for r_ in rows}
    return dict(n=len(rows), left_out=left, max_residual=max((abs(r_["residual"]) for r_ in rows), default=None),
                opposite=sum(1 for r_ in rows if r_["opposite"]), masked=sum(1 for r_ in rows if r_["masked"]),
                d_h1=_sum(rows, "d_h1"), d_rn=_sum(rows, "d_rn"), total=_sum(rows, "total"),
                named=[by.get(tuple(k)) or dict(key=list(k), read=False) for k in named], rows=rows,
                note="a split along one path (host first): not the reverse path, not separate radial and network parts, not an error")


def rectangle(items_K, items_H32, items_J2, items_H16, keys):
    """§9-2 (the first row; reported): K - H32, K - J2 and K - H32 - J2 + H16 on every key all four read."""
    vK, v32, v2, v16 = _vals(items_K, "K"), _vals(items_H32, "H32"), _vals(items_J2, "J2"), _vals(items_H16, "H16")
    rows, left = [], 0
    for k in map(tuple, keys):
        if not all(k in d_ for d_ in (vK, v32, v2, v16)):
            left += 1
            continue
        b_ = vK[k][1]
        kh, kj = vK[k][0] - v32[k][0], vK[k][0] - v2[k][0]
        rows.append(dict(key=list(k), b=b_, K_H32=kh, K_J2=kj, interaction=vK[k][0] - v32[k][0] - v2[k][0] + v16[k][0]))
    return dict(n=len(rows), left_out=left, K_H32=_sum(rows, "K_H32"), K_J2=_sum(rows, "K_J2"), interaction=_sum(rows, "interaction"), rows=rows)


def carried(items, arm, keys):
    """§9-6: the carried keys by exact key -- read or why not; the value, W' and |value - W'| / b."""
    by = {j._key(x): x for x in items}
    out = []
    for k in map(tuple, keys):
        x = by.get(k)
        if x is None:
            out.append(dict(key=list(k), read=False, why="absent"))
        elif not j._read(x, arm):
            out.append(dict(key=list(k), read=False, why=(((x.get("contrib") or {}).get(arm) or {}).get("why") or "not comparable")))
        else:
            val, W, b = _num(x["values"][arm]), _num(x["W"]), _num(x["b"])
            out.append(dict(key=list(k), read=True, value=val, W=W, e_over_b=abs(val - W) / b, category=x.get("category")))
    return out


# ==== §9-3 the events behind strict M43 (pure but for the archive read) ====================================================================
def m43_dir(wd, substeps):
    """W4b-2j's strict m43_check (001f23c) on a run directory's coupled.npz."""
    p = os.path.join(wd, "coupled.npz")
    if not os.path.exists(p):
        return dict(present=False, pass_=False, why="no coupled.npz")
    return j.m43_check(np.load(p, allow_pickle=True), int(substeps))


def events_between(loc_base, ok_base, loc_arm, ok_arm, Eq, read_arm, arm, scale=1.0, resolution=True, read_base=None):
    """§9-3: W4b-2j's located_events of a pair, built only when the strict M43 check passes on both members. The arm's read status
    goes to located_events; a base that is not read at t_b reads the whole pair as not read (review 2026-11-02 §8 (2)). W''' as
    the base is accepted by W4b-2j's gate, which `_archived` requires."""
    m = dict(base=bool(ok_base), arm=bool(ok_arm))
    if not (ok_base and ok_arm):
        return dict(status="not read (M43)", m43=m, events=[])
    if read_base is not None:
        return dict(status="not read (acceptance)", m43=m, events=[], read_base=read_base)
    ev = j.located_events(loc_base["br"], loc_arm["br"], Eq, read_arm, loc_base["t"], loc_arm["t"], arm, scale=scale, resolution=resolution)
    return dict(status="read", m43=m, events=ev)


def event_status(E_):
    """§9-3 (4): all 80 records; the unread; the bad (a changed censoring state, a both-observed pair not within its bracket-based budget,
    a named depletion not a pair within it); complete = 80 records all read; all_ok = complete with nothing bad and the 15 named."""
    if (E_ or {}).get("status") != "read":
        return dict(status=(E_ or {}).get("status"), n=0, n_read=0, n_not_read=0, n_bad=0, bad=[], counts={}, complete=False, all_ok=False,
                    named=dict(n=0, within=0))
    ev = E_["events"]
    nr = [y for y in ev if not y.get("read")]
    pair_in = lambda y: y.get("kind") == "both observed" and y.get("located") == W_IN
    bad = [dict(id=y["id"], row=y["row"], kind=y.get("kind"), located=y.get("located"), state_differs=bool(y.get("state_differs")))
           for y in ev if y.get("read") and (y.get("state_differs") or (y.get("kind") == "both observed" and not pair_in(y))
                                             or ((y["id"], y["row"]) in _NAMED and not pair_in(y)))]
    nm = [y for y in ev if (y["id"], y["row"]) in _NAMED]
    complete = bool(len(ev) == N_EVENTS and not nr)
    return dict(status="read", n=len(ev), n_read=len(ev) - len(nr), n_not_read=len(nr), n_bad=len(bad), bad=bad[:40],
                counts=dict(Counter(str(y.get("located")) for y in ev)), complete=complete, all_ok=bool(complete and not bad and len(nm) == len(NAMED_15)),
                named=dict(n=len(nm), within=sum(1 for y in nm if pair_in(y))))


def events_desc(E_):
    """§9-3 (5): the b/3 event comparisons with the resolution check on (descriptive)."""
    if E_["status"] != "read":
        return dict(status=E_["status"], m43=E_["m43"])
    ev = E_["events"]
    w_ = [y["width"] / y["b"] for y in ev if y.get("width") and y.get("b")]
    return dict(status="read", m43=E_["m43"], counts=dict(Counter(str(y.get("located")) for y in ev)),
                unresolved=[dict(id=y["id"], row=y["row"]) for y in ev if y.get("located") == "unresolved (localization)"],
                max_width_over_b=(max(w_) if w_ else None), events=ev)


def events_b3(P, loc2, ok2, r2, Eq):
    """§9-3 (5): the two b/3 comparisons of stage E1, H16 the base of both; each pair read only when both members are accepted
    (review 2026-11-02 §8 (2))."""
    ok16, r16 = P["H16"]["m43"].get("pass_"), P["H16"]["read_tb"]
    b3 = lambda loc, ok, r, arm: events_desc(events_between(P["H16"]["loc"], ok16, loc, ok, Eq, r, arm, scale=SETTLED_FRAC, resolution=True,
                                                             read_base=r16))
    return dict(H32_H16=b3(P["H32"]["loc"], P["H32"]["m43"].get("pass_"), P["H32"]["read_tb"], "H32"), J2_H16=b3(loc2, ok2, r2, "J2"))


def obs_facts(items, arm, keys):
    """The OBS part against W' (§9-3 (3)): all registered keys read and finite; the comparable items beyond b (OBS exceptions only)."""
    ks = {tuple(k) for k in keys}
    vals = _vals(items, arm)
    comp = {j._key(x) for x in items if x.get("comparable")}
    beyond = [list(j._key(x)) for x in items if j._key(x) in vals and x.get("comparable")
              and _num(((x.get("contrib") or {}).get(arm) or {}).get("e")) > _num(x.get("b"))]
    return dict(obs_complete=bool(ks and comp == ks and all(k in vals for k in ks)), n_beyond_b=len(beyond), beyond=beyond[:40])


def run_facts(X, acc, m43, items, arm, keys, est):
    """The facts the predictions read (§9-8), each part apart."""
    X = X or {}
    ok, why = run_complete(acc)
    m40 = i.m40_check(X.get("M40"), i.M40_PER_CHUNK * N_CHUNKS)
    clk = X.get("clock") or {}
    return dict(complete=ok, why=why, reached_t_b=bool((acc or {}).get("reached_t_b")), M40=bool(m40["pass_"]), M40_checked=m40["checked"],
                M43=bool((m43 or {}).get("pass_")), M43_chunks=(m43 or {}).get("chunks"), accepted_steps=(X.get("accepted_steps") or {}).get("steps"),
                clock_steps=clk.get("steps"), clock_tables_equal=(clk.get("vs_logs") or {}).get("all_equal"),
                events=dict((k, est.get(k)) for k in ("status", "complete", "all_ok", "n_bad", "n_not_read")), **obs_facts(items, arm, keys))


def _line(obs_reading, est):
    if est["status"] != "read":
        ev = f"events {est['status']}"
    elif est["all_ok"]:
        ev = "every event record within"
    else:
        ev = f"events: {est['n_bad']} outside or censoring changed, {est['n_not_read']} not read"
    return f"{obs_reading}; {ev}"


# ==== §3.6 as amended §9-8 the predictions (pure) =========================================================================================
CLAIMS = dict(P1="B passes on its first reading",
              P2="H16 and H32 reach t_b, accepted, no flag, no rung-2 run, M40 (3,040) and strict M43 (80) pass",
              P3="H16's and H32's accepted host steps equal the clock: 1,360 and 2,737",
              P4="on the 8 settlement rows |J2 - H16| <= b/6",
              P5="'radial and network small at /16'",
              P6="'host settled at /16'",
              P7="C = H16, and K confirms it",
              P8="H32 against W' has at least one comparable OBS item beyond b",
              P9="every event record of H16 and H32 against W''' read, no censoring change, every pair within (the 15 named among them)")
_STATE_HIT = {"pass": True, "exceeds": False, "incomplete": None}


def _p9(f):
    ev = f.get("events") or {}
    if ev.get("status") != "read":
        return None
    if int(ev.get("n_bad") or 0) > 0:
        return False
    if not ev.get("complete"):
        return None
    return bool(ev.get("all_ok"))


def score_predictions(B, E1, E):
    """P1-P9 (§3.6 as amended §9-8): a miss stays a miss; None ('not scoreable') on unavailable or incomplete evidence."""
    B = B or {}
    P = {k: None for k in CLAIMS}
    P["P1"] = bool(B.get("all_pass"))
    if E1:
        f = {k: (E1["parts"][k]["facts"]) for k in ("H16", "H32")}
        P["P2"] = all(f[k]["complete"] and f[k]["M40"] and f[k]["M43"] and f[k]["M43_chunks"] == N_CHUNKS for k in f)
        if all(f[k]["reached_t_b"] for k in f):
            P["P3"] = all(f[k]["accepted_steps"] == CLOCK[k] for k in f)
        nm = (E1.get("split") or {}).get("named") or []
        if f["H16"]["complete"] and len(nm) == len(SETTLE8) and all(x_.get("read") for x_ in nm):
            P["P4"] = all(abs(x_["d_rn"]) <= SIXTH * x_["b"] for x_ in nm)
        host, rn = E1["screens"]["host"]["state"], E1["screens"]["rn"]["state"]
        P["P5"], P["P6"] = _STATE_HIT[rn], _STATE_HIT[host]
        C = (E1.get("candidate") or {}).get("C")
        if "incomplete" not in (host, rn):
            if C != "H16":
                P["P7"] = False
            else:
                P["P7"] = _STATE_HIT.get(((E or {}).get("confirmation") or {}).get("state"))
        if f["H32"]["complete"] and f["H32"]["obs_complete"]:
            P["P8"] = f["H32"]["n_beyond_b"] >= 1
        p9 = [_p9(f[k]) for k in f]
        P["P9"] = False if False in p9 else (None if None in p9 else True)
    return {k: dict(claim=CLAIMS[k], hit=(None if h is None else bool(h))) for k, h in P.items()}


# ==== the stages ==========================================================================================================================
def _save(out, key, rec):
    j._save(out, key, rec)


def _b_passed(out):
    B = fl._load_json(out, STAGE_JSON["B"])
    if B is None or not B.get("all_pass"):
        raise SystemExit("B has not passed: nothing runs (prereg §1)")
    return B


def power():
    return i.power()


def _power_gate(deviation, log):
    p = power()
    log(f"  power: {p['source']} ({p['text'].splitlines()[-1].strip() if p['text'] else ''})")
    if p["source"] != "AC" and not deviation:
        raise SystemExit("not on AC power: a launch on battery needs a W4b-2h §8 deviation first (--battery-deviation, §9-10)")
    return dict(p, deviation=deviation)


def _git(*args):
    try:
        return subprocess.run(["git", *args], cwd=MODEL, capture_output=True, text=True, timeout=60).stdout
    except Exception as err:                                       # noqa: BLE001 -- recorded, not hidden
        return f"git failed: {err!r}"


def provenance():
    """§9-6: the git HEAD and the run path's status, the ParFlow executable's sha256, the Python, NumPy and pftools versions, the
    thread settings in the environment."""
    pf = os.path.join(os.environ.get("PARFLOW_DIR", ""), "bin", "parflow")
    sha = None
    if os.path.isfile(pf):
        with open(pf, "rb") as fh:
            sha = hashlib.sha256(fh.read()).hexdigest()
    try:
        from importlib.metadata import version
        pft = version("pftools")
    except Exception:                                              # noqa: BLE001
        pft = None
    return dict(git_head=_git("rev-parse", "HEAD").strip(), run_path_status=[x for x in _git("status", "--porcelain", "--", *RUN_PATH).splitlines() if x.strip()],
                parflow=pf, parflow_sha256=sha, python=sys.version, numpy=np.__version__, pftools=pft,
                threads={k: os.environ.get(k) for k in THREAD_ENV}, at=time.strftime("%Y-%m-%dT%H:%M:%S"))


# ---- B ------------------------------------------------------------------------------------------------------------------------------------
def shared_changes():
    """§2, F1: the shared run path against cf01aa8 (J's and J2's code) and w4b2j.py against 001f23c, in the working tree."""
    return dict(shared=[x for x in _git("diff", "--name-only", "cf01aa8", "--", *SHARED).splitlines() if x.strip()],
                w4b2j=[x for x in _git("diff", "--name-only", "001f23c", "--", "parflow/cases/w4b2j.py").splitlines() if x.strip()])


def stage_B(out, log=print, deviation=None):
    """§2 as amended §9-7: tests/test_w4b2h.py and tests/test_w4b2j.py; the network and cases suites too if shared code changed."""
    import concurrent.futures as cf
    import xml.etree.ElementTree as ET
    j._refuse(out, STAGE_JSON["B"])
    os.makedirs(out, exist_ok=True)
    pw = _power_gate(deviation, log)
    prov, ch = provenance(), shared_changes()
    net_dir = os.path.normpath(os.path.join(HERE, "..", "..", "network"))
    t0 = time.perf_counter()

    def suite(key, cwd, args):
        xml = os.path.join(out, f"B_{key}_junit.xml")
        if os.path.exists(xml):
            raise SystemExit(f"{xml} exists (immutable)")
        p = subprocess.run([sys.executable, "-m", "pytest", "-p", "no:cacheprovider", f"--junitxml={xml}"] + args, cwd=cwd,
                           capture_output=True, text=True)
        cases = {}
        for tc in ET.parse(xml).getroot().iter("testcase"):
            st = ("failed" if tc.find("failure") is not None or tc.find("error") is not None else
                  ("skipped" if tc.find("skipped") is not None else "passed"))
            cases[f"{tc.get('classname')}::{tc.get('name')}"] = st
        counts = {k: sum(1 for x in cases.values() if x == k) for k in ("passed", "failed", "skipped")}
        return key, dict(returncode=p.returncode, counts=counts, failed=[k for k, x in cases.items() if x == "failed"],
                         tail=p.stdout.splitlines()[-3:], cases=(cases if key == "U" else None), wall_s=time.perf_counter() - t0)

    jobs = [("U", net_dir, ["tests/test_w4b2h.py", "tests/test_w4b2j.py"])]
    if ch["shared"] or ch["w4b2j"]:
        jobs += [("network", net_dir, ["tests"]), ("cases", HERE, ["."])]
    with cf.ThreadPoolExecutor(max_workers=len(jobs)) as ex:
        res = dict(f.result() for f in [ex.submit(suite, *jb) for jb in jobs])
    for k, x in res.items():
        log(f"  B {k}: {x['counts']}; rc {x['returncode']}; {x['wall_s']:.0f} s")
    u = res["U"]
    rec = dict(prereg=PREREG, power=pw, power_end=power(), provenance=prov, shared_changes=ch, wall_s=time.perf_counter() - t0, results=res,
               u_pass=bool(u["returncode"] == 0 and u["counts"]["failed"] == 0 and u["counts"]["skipped"] == 0 and u["cases"]),
               all_pass=bool(all(x["returncode"] == 0 for x in res.values()) and u["counts"]["skipped"] == 0 and u["cases"]))
    _save(out, STAGE_JSON["B"], rec)
    log(f"  B: U pass {rec['u_pass']}; all pass {rec['all_pass']}; shared changes {ch}; {rec['wall_s']:.0f} s")
    if not rec["all_pass"]:
        raise SystemExit("B failed: nothing runs (prereg §1)")


# ---- the runs ----------------------------------------------------------------------------------------------------------------------------
def _arm_record(arm, settings):
    """§2: W4b-2j's record for J (W'' + M40 + M43) with the run's tag, cap and registered settings."""
    rec = j._arm_record("J")
    rec.update(prereg=PREREG, tag=arm, arm=arm, change=CHANGE[arm], cap_min=CAP_MIN[arm], base=dict(prereg=j.PREREG, run="J"))
    rec["submodel_dt_frac"], rec["host_max_step_frac"], rec["network_substeps"] = float(settings[0]), float(settings[1]), int(settings[2])
    return rec


@contextlib.contextmanager
def _as_j(arm, rec):
    """§9-7: W4b-2j's _arm_run with this run's record, prereg and change (its module globals restored after)."""
    saved = (j._arm_record, j.PREREG, j.CHANGE)
    j._arm_record = lambda _a: copy.deepcopy(rec)
    j.PREREG = PREREG
    j.CHANGE = dict(saved[2], **{arm: CHANGE[arm]})
    try:
        yield
    finally:
        j._arm_record, j.PREREG, j.CHANGE = saved


def _arm_run(out, arm, settings, log=print):
    """§2: exactly W4b-2j's _arm_run (J's construction), with the run's registered settings, wall cap and names."""
    rec = _arm_record(arm, settings)
    with _as_j(arm, rec):
        return j._arm_run(out, arm, log)


def _finish(rec, wd, log=print):
    """W4b-2j's _finish (W4b-2i's: readings, rungs, costs, M40, the accepted steps, the dump retries; the strict M43 check), then the
    failure-free clock at the run's host cap against its printed step tables (P3)."""
    j._finish(rec, wd, log)
    if os.path.exists(os.path.join(wd, "coupled.npz")):
        _z, rows = q._ledger_rows(wd)
        tabs = i.clock([float(x["dt"]) for x in rows], max_step_frac=rec["host_max_step_frac"])
        rec["clock"] = dict(steps=int(sum(i.clock_steps(tabs))), per_chunk=i.clock_steps(tabs), vs_logs=i.clock_vs_logs(tabs, wd, rows))
        log(f"  {rec['arm']}: accepted steps {(rec.get('accepted_steps') or {}).get('steps')}; clock {rec['clock']['steps']}; tables equal "
            f"{rec['clock']['vs_logs']['equal']} / {rec['clock']['vs_logs']['chunks']}")


def stage_run(out, arm, log=print, deviation=None):
    """§1: H16 and H32 after B; K after B and only on E1's candidate, with the table's settings; at most one K (write-once)."""
    j._refuse(out, STAGE_JSON[arm])
    _b_passed(out)
    cand = None
    if arm == "K":
        E1 = j._need(out, STAGE_JSON["E1"], "E1 has not run: K needs E1's candidate (§3.4)")
        cand = E1.get("candidate") or {}
        if not cand.get("C"):
            raise SystemExit(f"E1 named no candidate ({cand.get('reading')}): K is not run (§3.4, §9-2)")
        st = k_settings(SETTINGS_OF[cand["C"]])
        if tuple(cand.get("K") or ()) != st:
            raise SystemExit(f"E1's K {cand.get('K')} is not the table's {st} for {cand['C']} (§3.4): K is not run")
    else:
        st = SETTINGS[arm]
    pw = _power_gate(deviation, log)
    prov = provenance()
    rec, wd = _arm_run(out, arm, st, log)
    rec["power"], rec["power_end"], rec["provenance"] = pw, power(), prov
    if cand is not None:
        rec["candidate"] = cand
    _finish(rec, wd, log)
    _save(out, STAGE_JSON[arm], rec)
    log(f"  {arm}: saved ({(rec.get('reached') or [])[-1:]} reached; infeasible {rec.get('infeasible')}; {rec.get('wall_s', 0):.0f} s)")


# ---- M ------------------------------------------------------------------------------------------------------------------------------------
def stage_M(out, arm, log=print, deviation=None):
    """W4b-2j's stage_M (H1's meter on the run's accepted chunks to the last endpoint it reached) under W4b-2h's names."""
    key = _m_key(arm)
    j._refuse(out, key)
    _b_passed(out)
    if arm not in RUNS:
        raise SystemExit(f"{arm}: not a W4b-2h run")
    X = j._need(out, STAGE_JSON[arm], f"{arm} has not run")
    rec = dict(prereg=PREREG, arm=arm, power=_power_gate(deviation, log), provenance=provenance())
    wd = os.path.join(out, arm)
    if not X.get("reached") or not os.path.exists(os.path.join(wd, "coupled.npz")):
        rec["not_read"] = f"{arm} reached no endpoint"
        _save(out, key, rec)
        return
    t0 = time.perf_counter()
    _cfg, g, reg = q.rep_geom()
    z, rows = q._ledger_rows(wd)
    t = np.asarray(z["times"], float)
    n = r._ix(t, max(X["reached"]))
    recs, meters, wall = q._replay_arm(out, f"M_{arm}", wd, rows, n, 1.0, 1.0, g, reg, True, log)
    q._save_meters(os.path.join(out, f"M_{arm}_meter.npz"), meters)
    per = [None if x.get("stalled") else x["resid_ss_meter"] for x in recs]
    cR = [None if x.get("stalled") else x["c_R"] for x in recs]
    rec.update(chunks=recs, n=n, stalled=[x["k"] for x in recs if x.get("stalled")], I1=q._gate_summary(recs, "I1"), I2=q._gate_summary(recs, "I2"),
               resid_ss_to=q._to_endpoints(t, per), c_R_to=q._to_endpoints(t, cR), steps=int(sum(x.get("steps", 0) for x in recs)), replay_wall_s=wall,
               wall_s=time.perf_counter() - t0, cost_limited=bool(time.perf_counter() - t0 > v.CAP_M_MIN * 60.0), power_end=power())
    _save(out, key, rec)
    log(f"  M {arm}: {n} chunks; {rec['wall_s']:.0f} s; M-I1 {rec['I1']['pass_']}; M-I2 {rec['I2']['pass_']}")


# ---- the readings -------------------------------------------------------------------------------------------------------------------------
@contextlib.contextmanager
def _as_v(arm):
    """W4b-2v's arm_acceptance on a W4b-2h run: its stage JSON and meter looked up under W4b-2h's names (the reader unchanged)."""
    had, prev = arm in v.STAGE_JSON, v.STAGE_JSON.get(arm)
    meter_of = v._meter_of
    v.STAGE_JSON[arm] = STAGE_JSON[arm]
    v._meter_of = lambda o, a_: (fl._load_json(o, _m_key(a_)), os.path.join(o, f"M_{a_}_meter.npz"))
    try:
        yield
    finally:
        v._meter_of = meter_of
        if had:
            v.STAGE_JSON[arm] = prev
        else:
            v.STAGE_JSON.pop(arm, None)


def arm_acceptance(out, arm, taus, Cn, t62):
    """W4b-2j's acceptance wrapper under W4b-2h's names: A1-A10, the read rule with the rung rule, the OBS values; M40 and M43 in the A
    record, gating nothing."""
    with _as_v(arm):
        x = v.arm_acceptance(out, arm, taus, Cn, t62)
    X = j._need(out, STAGE_JSON[arm])
    rung2 = i.rung2_of(X)
    if x.get("times") is not None:
        z = np.load(os.path.join(out, arm, "coupled.npz"), allow_pickle=True)
        info = v.arm_info(x["times"], np.asarray(z["fb_flag"], bool), rung2, X.get("stopped"), X.get("infeasible"), x["accepted"])
        x.update(info=info, reads={str(e): v.read_status(info, e) for e in ENDPOINTS}, rung2_chunks=rung2)
    if x.get("A") is not None:
        x["A"]["M40"] = dict(i.m40_check(X.get("M40"), i.M40_PER_CHUNK * int(X.get("chunks") or 0)), gates=False)
        x["A"]["M43"] = dict(X.get("M43") or dict(present=False), gates=False)
    return x


def _archived():
    """J and J2 from W4b-2j's archive (§9-1): items, acceptance and reads; the 1,640 registered comparable keys (J's)."""
    EJ = json.load(open(os.path.join(SRC_J, "W4b2j_EJ.json")))
    E = json.load(open(os.path.join(SRC_J, "W4b2j_E.json")))
    if not (EJ.get("gate") or {}).get("pass_"):
        raise SystemExit("W4b-2j's W''' gate (as read by EJ) does not pass: nothing is read")
    keys = [j._key(x) for x in EJ["items"]["J"] if x.get("comparable")]
    if len(keys) != N_COMPARABLE or len(EJ["items"]["J"]) != 1800:
        raise SystemExit(f"the registered key set is not J's 1,640 comparable of 1,800 ({len(keys)})")
    return dict(keys=keys, gate=EJ["gate"], thresholds=EJ["thresholds"], J=dict(items=EJ["items"]["J"], acc=EJ["arms"]["J"]),
                J2=dict(items=E["J2"]["items"], acc=E["J2"]["arm"]))


def _located(d, arm, thr, m43):
    """The located brackets, built only behind a passing strict M43 check (review 2026-11-02 §8 (1); it had checked `present`)."""
    return j._located_run(d, arm, thr) if (m43 or {}).get("pass_") else None


def _run_part(out, arm, base, clo, taus, Cn, t62, Eq, loc3, ok3, thr, keys):
    """One run against W''' (§9-3): acceptance and closures, M40 and strict M43, the OBS reading, the events at the ordinary budget."""
    X = arm_acceptance(out, arm, taus, Cn, t62)
    items = i.arm_items(base["obs"], X["obs"], arm, taus, X["reads"], clo)
    Xs = j._need(out, STAGE_JSON[arm])
    m43 = m43_dir(os.path.join(out, arm), int(Xs.get("network_substeps") or 0))
    loc = _located(out, arm, thr, m43) if X.get("ran") else None
    read = X["reads"].get(str(T_B), "not run")
    ev = events_between(loc3, ok3, loc, m43.get("pass_"), Eq, read, arm)
    est = event_status(ev)
    obs = v.package_reading(items, [], identity=True)
    acc = j._slim_acc(X)
    facts = run_facts(Xs, acc, m43, items, arm, keys, est)
    return dict(acc=acc, items=items, m43=m43, loc=loc, events=ev, event_status=est, obs=obs, facts=facts, read_tb=read,
                named=[y for y in ev["events"] if (y["id"], y["row"]) in _NAMED], line=_line(obs["reading"], est))


def _part_rec(P):
    return dict((k, P[k]) for k in ("acc", "items", "m43", "event_status", "obs", "facts", "named", "line")) | dict(events=P["events"]["events"],
                                                                                                          events_m43=P["events"]["m43"])


def _readers():
    Eq, taus, Cn, t62 = j._common()
    thr = j.thresholds()
    base = v.arm_acceptance(SRC_V, "Wp", taus, Cn, t62)
    clo = v._baseline_closure(base, taus, Cn)
    m3 = m43_dir(os.path.join(SRC_J, "W3"), ARCHIVED["W3"])
    return dict(Eq=Eq, taus=taus, Cn=Cn, t62=t62, thr=thr, base=base, clo=clo, m3=m3, loc3=_located(SRC_J, "W3", thr, m3))


def stage_E1(out, log=print):
    """§3.2-§3.4 as amended §9: H16 and H32 against W'''; the screens; the candidate; H16 - J, the split and the carried sets; the b/3
    event comparisons."""
    j._refuse(out, STAGE_JSON["E1"])
    _b_passed(out)
    X = {k: j._need(out, STAGE_JSON[k], f"{k} has not run") for k in ("H16", "H32")}
    for k, x in X.items():
        if x.get("reached") and fl._load_json(out, _m_key(k)) is None:
            raise SystemExit(f"{k} reached an endpoint but its meter has not run")
    t0 = time.perf_counter()
    A = _archived()
    keys = A["keys"]
    R = _readers()
    if [float(x) for x in A["thresholds"]] != [float(x) for x in R["thr"]]:
        raise SystemExit("the event thresholds differ from W4b-2j's")
    m43a = {k: (R["m3"] if k == "W3" else m43_dir(os.path.join(SRC_J, k), n)) for k, n in ARCHIVED.items()}
    P = {k: _run_part(out, k, R["base"], R["clo"], R["taus"], R["Cn"], R["t62"], R["Eq"], R["loc3"], R["m3"].get("pass_"), R["thr"], keys)
         for k in ("H16", "H32")}
    host = compare(P["H32"]["items"], P["H32"]["acc"], "H32", P["H16"]["items"], P["H16"]["acc"], "H16", keys)
    rn = compare(A["J2"]["items"], A["J2"]["acc"], "J2", P["H16"]["items"], P["H16"]["acc"], "H16", keys)
    h1 = compare(P["H16"]["items"], P["H16"]["acc"], "H16", A["J"]["items"], A["J"]["acc"], "J", keys)
    cand = candidate(host["state"], rn["state"])
    split = path_split(A["J"]["items"], P["H16"]["items"], A["J2"]["items"], keys)
    runs = dict(H16=P["H16"]["items"], H32=P["H32"]["items"], J=A["J"]["items"], J2=A["J2"]["items"])
    car = dict(settle8={k: carried(x, k, SETTLE8) for k, x in runs.items()}, exc22={k: carried(x, k, EXC22) for k, x in runs.items()},
               named15={k: [dict(id=y["id"], row=y["row"], kind=y.get("kind"), located=y.get("located"), diff=y.get("diff")) for y in P[k]["named"]]
                        for k in ("H16", "H32")})
    loc2 = _located(SRC_J, "J2", R["thr"], m43a["J2"])
    r2 = A["J2"]["acc"]["reads"].get(str(T_B))
    evd = events_b3(P, loc2, m43a["J2"].get("pass_"), r2, R["Eq"])
    lines = dict(H16=P["H16"]["line"], H32=P["H32"]["line"], host=f"host settled at /16: {host['state']}",
                 rn=f"radial and network small at /16: {rn['state']}", candidate=cand["reading"])
    rec = dict(prereg=PREREG, base="W' archive values (W''' = W'' = W' bit for bit on every series)", W3_gate=A["gate"], thresholds=list(R["thr"]),
               keys=dict(n=len(keys), source="W4b2j_EJ.json items J, comparable"),
               archived=dict(m43={k: dict((kk, x.get(kk)) for kk in ("present", "pass_", "chunks", "n_bad")) for k, x in m43a.items()},
                             J=dict(zip(("complete", "why"), run_complete(A["J"]["acc"]))), J2=dict(zip(("complete", "why"), run_complete(A["J2"]["acc"])))),
               parts={k: _part_rec(P[k]) for k in ("H16", "H32")}, screens=dict(host=host, rn=rn), h1=h1, candidate=cand, split=split,
               carried=car, events_b3=evd, dense_steps={k: (None if P[k]["loc"] is None else int(P[k]["loc"]["t"].size - 1)) for k in ("H16", "H32")},
               package=dict(lines=lines), wall_s=time.perf_counter() - t0)
    _save(out, STAGE_JSON["E1"], rec)
    log(f"  E1: {lines}; host max {host['max_over_b']} b ({host['n_exceed']} > b/3); rn max {rn['max_over_b']} b ({rn['n_exceed']} > b/3); "
        f"H16 - J max {h1['max_over_b']} b; split residual {split['max_residual']}, opposite {split['opposite']}, masked {split['masked']}; "
        f"b/3 events {({k: x.get('counts') for k, x in evd.items()})}; {rec['wall_s']:.0f} s")


def stage_E(out, log=print):
    """§3.4, §3.5 as amended §9: K against W''' and K - C; the rectangle when C = H16; the package reading. With no candidate, the package
    reading without K."""
    j._refuse(out, STAGE_JSON["E"])
    E1 = j._need(out, STAGE_JSON["E1"], "E1 has not run")
    cand = E1.get("candidate") or {}
    lines = dict((E1.get("package") or {}).get("lines") or {})
    if not cand.get("C"):
        _save(out, STAGE_JSON["E"], dict(prereg=PREREG, candidate=cand, K=None, confirmation=None,
                                         package=dict(lines=dict(lines, K="not run", confirmation=cand.get("reading")))))
        log(f"  E: {cand.get('reading')}; K not run")
        return
    XK = j._need(out, STAGE_JSON["K"], "E1 named a candidate but K has not run")
    if XK.get("reached") and fl._load_json(out, _m_key("K")) is None:
        raise SystemExit("K reached an endpoint but its meter has not run")
    t0 = time.perf_counter()
    A = _archived()
    keys = A["keys"]
    R = _readers()
    PK = _run_part(out, "K", R["base"], R["clo"], R["taus"], R["Cn"], R["t62"], R["Eq"], R["loc3"], R["m3"].get("pass_"), R["thr"], keys)
    C = cand["C"]
    if C in ("H16", "H32"):
        Ci, Ca = E1["parts"][C]["items"], E1["parts"][C]["acc"]
        mC = m43_dir(os.path.join(out, C), SETTINGS[C][2])
        locC = _located(out, C, R["thr"], mC)
    else:
        Ci, Ca = A["J2"]["items"], A["J2"]["acc"]
        mC = m43_dir(os.path.join(SRC_J, "J2"), ARCHIVED["J2"])
        locC = _located(SRC_J, "J2", R["thr"], mC)
    conf = compare(PK["items"], PK["acc"], "K", Ci, Ca, C, keys)
    rect = (rectangle(PK["items"], E1["parts"]["H32"]["items"], A["J2"]["items"], E1["parts"]["H16"]["items"], keys) if C == "H16" else None)
    evd = events_desc(events_between(locC, mC.get("pass_"), PK["loc"], PK["m43"].get("pass_"), R["Eq"], PK["read_tb"], "K", scale=SETTLED_FRAC,
                                     resolution=True))
    reading = {"pass": "confirmed at C", "exceeds": "not confirmed at C", "incomplete": "incomplete (K)"}[conf["state"]]
    confirmation = dict(state=conf["state"], reading=reading, C=C, K=cand["K"], untested=cand.get("untested"),
                        note="one finite joint OBS refinement check on K_fo's schedule: not convergence, not another schedule (§3.4, §9-2)")
    rec = dict(prereg=PREREG, candidate=cand, K=_part_rec(PK), confirmation=confirmation, K_C=conf, rectangle=rect, events_b3=dict(K_C=evd),
               package=dict(lines=dict(lines, K=PK["line"], confirmation=f"{reading} ({C})")), wall_s=time.perf_counter() - t0)
    _save(out, STAGE_JSON["E"], rec)
    log(f"  E: {rec['package']['lines']}; K - {C} max {conf['max_over_b']} b ({conf['n_exceed']} > b/3)"
        + (f"; rectangle K-H32 {rect['K_H32'].get('max_over_b')} b, K-J2 {rect['K_J2'].get('max_over_b')} b, interaction "
           f"{rect['interaction'].get('max_over_b')} b" if rect else "") + f"; {rec['wall_s']:.0f} s")


def stage_summary(out, log=print):
    j._refuse(out, STAGE_JSON["summary"])
    B, E1, E = (fl._load_json(out, STAGE_JSON[k]) for k in ("B", "E1", "E"))
    P = score_predictions(B, E1, E)
    order = lambda ks: sorted(ks, key=lambda k: int(k[1:]))
    rec = dict(prereg=PREREG, predictions=P, hits=order(k for k, x in P.items() if x["hit"] is True),
               misses=order(k for k, x in P.items() if x["hit"] is False), not_scoreable=order(k for k, x in P.items() if x["hit"] is None),
               package=((E or {}).get("package") or (E1 or {}).get("package") or {}))
    _save(out, STAGE_JSON["summary"], rec)
    log(f"  summary: {rec['package']}; hits {rec['hits']}; misses {rec['misses']}; not scoreable {rec['not_scoreable']}")


# ==== the landing diagnosis (post hoc, archive only, gating nothing) ========================================================================
LITRE = 1e-3


def host_balance(rows, times, ends=ENDPOINTS):
    """Post hoc: the host's own water-balance residual of each booked chunk (coupled.npz `rows`, m^3) beside its native steps and
    nonlinear iterations; the chunks whose every step took one iteration; the residual on them and on the rest; the chunks above 10 mL;
    the cumulative residual at the endpoints (L).

    Review 2026-11-02: a chunk is one-iteration when its total equals its steps AND its largest count is 1 (the total alone also
    counts a mixture of 0- and 2-iteration steps, §8). `resid` leaves out specific storage; the full residual `resid_ss` = resid -
    dS_ss is what A6's domain budget books (§2), reported beside it when the rows carry it."""
    res = np.array([float(x["resid"]) for x in rows])
    st = np.array([int(x["native"]["steps"]) for x in rows])
    nn = np.array([int(x["native"]["nni_total"]) for x in rows])
    nm = np.array([int(x["native"].get("nni_max", -1)) for x in rows])
    one = (nn == st) & (nm == 1)
    t = np.asarray(times, float)
    ss = bool(rows) and all("resid_ss" in x and "dS_ss" in x for x in rows)
    rss = np.array([float(x["resid_ss"]) for x in rows]) if ss else None
    dss = np.array([float(x["dS_ss"]) for x in rows]) if ss else None
    L = lambda a: (None if a is None else float(a.sum()) / LITRE)
    return dict(chunks=int(res.size), steps=int(st.sum()), nni=int(nn.sum()), nni_per_step=float(nn.sum() / st.sum()),
                one_iteration_chunks=[int(k) for k in np.flatnonzero(one)], n_one_iteration=int(one.sum()),
                resid_total_L=float(res.sum()) / LITRE, resid_one_iteration_L=float(res[one].sum()) / LITRE, resid_other_L=float(res[~one].sum()) / LITRE,
                n_over_10mL=int((np.abs(res) > 10e-6).sum()), cum_L={str(e): float(res[:r._ix(t, e)].sum()) / LITRE for e in ends},
                resid_L=[float(x) / LITRE for x in res],
                dS_ss_total_L=L(dss), resid_ss_total_L=L(rss), resid_ss_one_iteration_L=(None if rss is None else L(rss[one])),
                resid_ss_other_L=(None if rss is None else L(rss[~one])),
                cum_ss_L=(None if rss is None else {str(e): float(rss[:r._ix(t, e)].sum()) / LITRE for e in ends}))


def signed(items_x, x, items_y, y, keys):
    """Post hoc: X - Y on every registered key both read, signed, with no state (descriptive only)."""
    vx, vy = _vals(items_x, x), _vals(items_y, y)
    rows, left = [], 0
    for k in map(tuple, keys):
        if k not in vx or k not in vy:
            left += 1
            continue
        rows.append(dict(key=list(k), b=vx[k][1], d=vx[k][0] - vy[k][0]))
    return dict(n=len(rows), n_keys=len(keys), left_out=left, d=_sum(rows, "d"), rows=rows)


def stage_diag(out, log=print):
    """Post hoc, archive only, gating nothing: why H32 is not accepted (A6's host domain residual) -- the host balance by chunk for J,
    J2, H16 and H32 beside their nonlinear iterations; A6 by endpoint; H32's dump retry and clock tables; H32's unaccepted values
    against H16 and W' (descriptive: H32 reads nothing under the registered rule)."""
    key = "W4b2h_diag"
    j._refuse(out, key)
    t0 = time.perf_counter()
    E1 = j._need(out, STAGE_JSON["E1"], "E1 has not run")
    X32 = j._need(out, STAGE_JSON["H32"])
    dirs = dict(J=os.path.join(SRC_J, "J"), J2=os.path.join(SRC_J, "J2"), H16=os.path.join(out, "H16"), H32=os.path.join(out, "H32"))
    hb = {}
    for k, d in dirs.items():
        z = np.load(os.path.join(d, "coupled.npz"), allow_pickle=True)
        hb[k] = host_balance(json.loads(str(z["rows"])), z["times"])
    a6 = {k: {e: dict((kk, x.get(kk)) for kk in ("pass_", "fails", "domain_resid", "n_over", "max_ratio"))
              for e, x in E1["parts"][k]["acc"]["A"]["A6"]["by_endpoint"].items()} for k in ("H16", "H32")}
    A, R = _archived(), _readers()
    X = arm_acceptance(out, "H32", R["taus"], R["Cn"], R["t62"])
    items32 = i.arm_items(R["base"]["obs"], X["obs"], "H32", R["taus"], {str(e): None for e in ENDPOINTS}, R["clo"])
    d16 = signed(items32, "H32", E1["parts"]["H16"]["items"], "H16", A["keys"])
    rec = dict(prereg=PREREG, note="post hoc, archive only, gating nothing; H32 is not accepted (A6) and reads nothing under the registered rule",
               host_tol_factor=X32.get("host_tol_factor"), host_balance=hb, A6=a6, domain_max_L=float(s.DOMAIN_MAX) / LITRE,
               H32_dump_retries=X32.get("dump_retries"), H32_clock=dict((k, X32["clock"][k]) for k in ("steps",)) | dict(vs_logs=X32["clock"]["vs_logs"]),
               H32_accepted_steps=X32.get("accepted_steps"),
               H32_unaccepted=dict(minus_H16=d16, vs_W=obs_facts(items32, "H32", A["keys"]),
                                   settle8=[x_ for x_ in d16["rows"] if tuple(x_["key"]) in set(SETTLE8)],
                                   caveat="includes H32's host balance residual (-2.56 L over the run); not a host-step effect"),
               wall_s=time.perf_counter() - t0)
    _save(out, key, rec)
    log("  diag: " + "; ".join(f"{k} {x['steps']} steps, nni/step {x['nni_per_step']:.3f}, one-iteration chunks {x['n_one_iteration']}, "
                               f"resid {x['resid_total_L']:+.3f} L (one-iteration {x['resid_one_iteration_L']:+.3f})" for k, x in hb.items())
        + f"; H32 - H16 (unaccepted) max {d16['d'].get('max_over_b')} b, {d16['d'].get('n_over_third_b')} > b/3; {rec['wall_s']:.0f} s")


_KIN = re.compile(r"KINSol(?:Init)? nni=\s*(\d+)\s+fnorm=\s*([0-9.eE+-]+)")


def kinsol_steps(text):
    """Post hoc: ParFlow's KINSOL log, one entry per host step: the initial and final printed fnorm (the L2 norm; the stopping test
    uses the maximum norm) and the nonlinear iterations. Review 2026-11-02 §8: every block must be complete and successful -- a
    return value of 1, or no iteration and no return line (INITIAL_GUESS_OK); anything else raises."""
    out = []
    for blk in text.split("KINSOL starting step")[1:]:
        m = _KIN.findall(blk)
        ret = re.search(r"KINSol return value\s+(-?\d+)", blk)
        its = re.search(r"Nonlin\. Its\.:\s+(\d+)", blk)
        if ret is None and m and its and int(its.group(1)) == 0:
            out.append(dict(initial=float(m[0][1]), final=float(m[0][1]), nni=0))
            continue
        if not m or ret is None:
            raise ValueError(f"an incomplete KINSOL step block: {blk[:60]!r}")
        if int(ret.group(1)) != 1:
            raise ValueError(f"a KINSOL step returned {ret.group(1)}: {blk[:60]!r}")
        out.append(dict(initial=float(m[0][1]), final=float(m[-1][1]), nni=int(m[-1][0])))
    return out


def kinsol_tols(text):
    """Review 2026-11-02 §8: the `fnormtol used` of every block (sorted, distinct) and the blocks that print none."""
    blk = text.split("KINSOL starting step")[1:]
    got = [re.search(r"fnormtol\s+used:\s+([0-9.eE+-]+)", b) for b in blk]
    return dict(values=sorted({float(m.group(1)) for m in got if m}), missing=sum(1 for m in got if not m))


def kinsol_summary(steps):
    fin = np.array([x["final"] for x in steps], float)
    one = np.array([x["nni"] == 1 for x in steps], bool)
    med = lambda a: (float(np.median(a)) if a.size else None)
    return dict(steps=int(fin.size), one_iteration=int(one.sum()), final_sum=float(fin.sum()), final_median=med(fin),
                final_median_one=med(fin[one]) if fin.size else None, final_median_more=med(fin[~one]) if fin.size else None,
                initial_median=med(np.array([x["initial"] for x in steps], float)))


def stage_kinsol(out, log=print):
    """Post hoc, archive only, gating nothing: the host's nonlinear solve per accepted step (each accepted chunk's KINSOL log) for J,
    J2, H16 and H32 -- the steps that stopped after one iteration and the final printed fnorm -- with each chunk's host balance."""
    key = "W4b2h_diag_kinsol"
    j._refuse(out, key)
    t0 = time.perf_counter()
    dirs = dict(J=os.path.join(SRC_J, "J"), J2=os.path.join(SRC_J, "J2"), H16=os.path.join(out, "H16"), H32=os.path.join(out, "H32"))
    runs = {}
    for k, d in dirs.items():
        z = np.load(os.path.join(d, "coupled.npz"), allow_pickle=True)
        rows = json.loads(str(z["rows"]))
        per, allst, tols, miss = [], [], set(), 0
        for x in rows:
            with open(os.path.join(d, x["name"] + ".out.kinsol.log")) as fh:
                text = fh.read()
            st = kinsol_steps(text)
            tt = kinsol_tols(text)                                          # every booked chunk (review 2026-11-02 §8)
            tols, miss = tols | set(tt["values"]), miss + tt["missing"]
            allst += st
            per.append(dict(name=x["name"], steps=len(st), one_iteration=sum(1 for y in st if y["nni"] == 1), final_sum=float(sum(y["final"] for y in st)),
                            resid_L=float(x["resid"]) / LITRE))
        runs[k] = dict(summary=kinsol_summary(allst), per_chunk=per, fnormtol=sorted(tols), fnormtol_missing=miss)
    rec = dict(prereg=PREREG, note="post hoc, archive only, gating nothing; fnorm as ParFlow prints it", runs=runs, wall_s=time.perf_counter() - t0)
    _save(out, key, rec)
    log("  kinsol: " + "; ".join(f"{k} {x['summary']['steps']} steps, {x['summary']['one_iteration']} one-iteration, final median "
                                 f"{x['summary']['final_median']:.2e}, sum {x['summary']['final_sum']:.3e}" for k, x in runs.items()))


# ==== the review supplement (Codex's landed review 2026-11-02; post hoc, archive only, gating nothing) ===================================
def step_localise(nni, t_nat, t_met, c_sum, tol_t=1e-6):
    """Review §3: the meter's per-step domain closure matched to the solver's per-step iterations. The host balance is -c (the
    meter's closure is dS + dSs + dPond - (in - out) - src). The step times must agree within the log's printed precision."""
    n = len(nni)
    if not (len(t_nat) == n == len(t_met) == len(c_sum)):
        return dict(ok=False, why="step counts differ", n=n)
    dev = float(np.max(np.abs(np.asarray(t_nat, float) - np.asarray(t_met, float)))) if n else 0.0
    if dev > tol_t:
        return dict(ok=False, why=f"step times differ (by {dev:.3g} d)", n=n)
    one = np.asarray(nni) == 1
    bal = -np.asarray(c_sum, float)
    return dict(ok=True, why=None, n=n, n_one=int(one.sum()), balance_one_L=float(bal[one].sum()) / LITRE,
                balance_other_L=float(bal[~one].sum()) / LITRE)


def reconcile(rows, times, a6, ends=ENDPOINTS):
    """Review §2: `resid`, the specific-storage change and the full residual over the run; the cumulative full residual at each
    endpoint against A6's domain residual (m^3), when A6 is given."""
    a = lambda f: np.array([float(x[f]) for x in rows])
    res, dss, rss = a("resid"), a("dS_ss"), a("resid_ss")
    t = np.asarray(times, float)
    by = {}
    for e in ends:
        cum = float(rss[:r._ix(t, e)].sum())
        x = None if a6 is None else a6.get(str(e))
        by[str(e)] = dict(cum_resid_ss_L=cum / LITRE, A6_L=(None if x is None else float(x) / LITRE), diff_m3=(None if x is None else cum - float(x)))
    d = [abs(y["diff_m3"]) for y in by.values() if y["diff_m3"] is not None]
    return dict(resid_L=float(res.sum()) / LITRE, dS_ss_L=float(dss.sum()) / LITRE, resid_ss_L=float(rss.sum()) / LITRE, by_endpoint=by,
                max_abs_vs_A6_m3=(max(d) if d else None))


def _ranks(a):
    a = np.asarray(a, float)
    rk = np.empty(a.size)
    rk[np.argsort(a, kind="mergesort")] = np.arange(1, a.size + 1)
    for u in np.unique(a):
        m = a == u
        rk[m] = rk[m].mean()
    return rk


def spearman(x, y):
    """The rank correlation, ties at their average rank (descriptive; chunks share forcing and history, so no test is read)."""
    return float(np.corrcoef(_ranks(x), _ranks(y))[0, 1])


def chunk_groups(share, resid, hi=0.9, lo=0.5):
    """Review §3: the residual (m^3 in, L out) on the chunks whose one-iteration share is >= hi and < lo, and the rank correlation."""
    sh, rs = np.asarray(share, float), np.asarray(resid, float)
    H, Lo = sh >= hi, sh < lo
    return dict(hi=dict(n=int(H.sum()), L=float(rs[H].sum()) / LITRE), lo=dict(n=int(Lo.sum()), L=float(rs[Lo].sum()) / LITRE),
                spearman=spearman(sh, rs))


def norm_check(cs, printed, fnormtol):
    """Review §3: per step, the L2 norm of the meter's cell closure against the printed final fnorm, and its maximum norm against
    fnormtol (ParFlow's scaling vector is ones, so the stopping test is max |F| <= fnormtol)."""
    if len(cs) != len(printed):
        raise ValueError("the closures and the printed norms differ in number")
    l2 = [float(np.sqrt((np.asarray(c, float) ** 2).sum())) for c in cs]
    inf = [float(np.abs(np.asarray(c, float)).max()) for c in cs]
    rel = [abs(a / b - 1.0) for a, b in zip(l2, printed)]
    return dict(n=len(cs), max_rel_l2=(max(rel) if rel else None), n_over_tol=sum(1 for x in inf if x > fnormtol),
                max_inf=(max(inf) if inf else None), max_inf_over_tol=(max(inf) / fnormtol if inf else None),
                sum_L=float(sum(float(np.asarray(c, float).sum()) for c in cs)) / LITRE)


def _step_closures(d, name, g):
    """The meter's cell closure of every native step of one replayed chunk, as w4b2q.chunk_meter computes it (its loop, c only)."""
    db = pf_logs.read_pfidb(os.path.join(d, f"{name}.pfidb"))
    rows = q.log_rows(os.path.join(d, f"{name}.out.log"))
    seq = q.step_sequence(float(db["TimeStep.InitialStep"]), float(db["TimeStep.MaxStep"]), float(db["TimeStep.MinStep"]),
                          float(db["TimingInfo.StopTime"]), rows)
    bc = float(db["Patch.z_upper.BCPressure.alltime.Value"])
    evap = db.get("Solver.EvapTransFile", "False") == "True"
    b = os.path.join(d, f"{name}.out")
    p0, s0 = q._pfb(f"{b}.press.00000.pfb"), q._pfb(f"{b}.satur.00000.pfb")
    out = []
    for k in range(1, len(rows) + 1):
        p1, s1 = q._pfb(f"{b}.press.{k:05d}.pfb"), q._pfb(f"{b}.satur.{k:05d}.pfb")
        vel = tuple(q._pfb(f"{b}.{x}.{k:05d}.pfb") for x in ("velx", "vely", "velz"))
        qx, qy = (q._pfb(f"{b}.{x}_overland.{k:05d}.pfb").reshape(g["shape"][1:]) for x in ("qx", "qy"))
        osum = q._pfb(f"{b}.overlandsum.{k:05d}.pfb").reshape(g["shape"][1:])
        esum = q._pfb(f"{b}.evaptranssum.{k:05d}.pfb") if evap else np.zeros(g["shape"])
        out.append(q.cell_closure(g, dict(press=p0, satur=s0), dict(press=p1, satur=s1), vel, qx, qy, osum, esum, bc, seq["dt"][k - 1])["c"])
        p0, s0 = p1, s1
    return out


def stage_review(out, log=print):
    """Post hoc, archive only, gating nothing (Codex's landed review 2026-11-02 §2, §3, §8) for J, J2, H16 and H32: the full residual
    against A6; the hardened host balance and chunk groups on `resid` and `resid_ss`; every booked solver block complete and successful,
    every tolerance, the per-step counts against the run's own record and the meter's replay; the per-step attribution of the meter's
    closure; the stopping norms rebuilt on every metered step; the conditions the event fixes add, read on the landed E1."""
    key = "W4b2h_review"
    j._refuse(out, key)
    t0 = time.perf_counter()
    E1 = j._need(out, STAGE_JSON["E1"], "E1 has not run")
    src = dict(J=SRC_J, J2=SRC_J, H16=out, H32=out)
    _cfg, g, _reg = q.rep_geom()
    runs = {}
    for k, base in src.items():
        d, md = os.path.join(base, k), os.path.join(base, f"M_{k}")
        z = np.load(os.path.join(d, "coupled.npz"), allow_pickle=True)
        rows, times = json.loads(str(z["rows"])), z["times"]
        a6 = ({e: x["domain_resid"] for e, x in E1["parts"][k]["acc"]["A"]["A6"]["by_endpoint"].items()} if k in E1["parts"] else None)
        M = np.load(os.path.join(base, f"M_{k}_meter.npz"))
        tols, miss, eq_run, eq_met, share, loc, nc = set(), 0, 0, 0, [], [], []
        for x in rows:
            c = int(x["chunk"])
            text = open(os.path.join(d, x["name"] + ".out.kinsol.log")).read()
            st = kinsol_steps(text)
            tt = kinsol_tols(text)
            tols, miss = tols | set(tt["values"]), miss + tt["missing"]
            eq_run += int([y["nni"] for y in st] == list(x["native"]["nni"]))
            mdir = os.path.join(md, f"c{c:04d}")
            sm = kinsol_steps(open(os.path.join(mdir, x["name"] + ".out.kinsol.log")).read())
            eq_met += int(sm == st)
            share.append(sum(1 for y in st if y["nni"] == 1) / len(st))
            loc.append(step_localise([y["nni"] for y in st], x["native"]["t"], M[f"c{c:04d}_t"], M[f"c{c:04d}_dom_c_sum"]))
            nc.append(norm_check(_step_closures(mdir, x["name"], g), [y["final"] for y in sm], min(tt["values"])))
        good = [y for y in loc if y["ok"]]
        hb = host_balance(rows, times)
        runs[k] = dict(reconcile=reconcile(rows, times, a6),
                       host_balance=dict((f, hb[f]) for f in hb if f not in ("resid_L",)),
                       chunks=dict(resid=chunk_groups(share, [x["resid"] for x in rows]), resid_ss=chunk_groups(share, [x["resid_ss"] for x in rows])),
                       kinsol=dict(chunks=len(rows), blocks_complete_and_successful=True, fnormtol=sorted(tols), fnormtol_missing=miss,
                                   chunks_equal_to_run_record=eq_run, chunks_meter_log_equal=eq_met),
                       steps=dict(chunks_ok=len(good), not_ok=[dict(chunk=i_, why=y["why"]) for i_, y in enumerate(loc) if not y["ok"]],
                                  n=sum(y["n"] for y in good), n_one=sum(y["n_one"] for y in good),
                                  balance_one_L=sum(y["balance_one_L"] for y in good), balance_other_L=sum(y["balance_other_L"] for y in good)),
                       norms=dict(steps=sum(y["n"] for y in nc), max_rel_l2=max(y["max_rel_l2"] for y in nc), n_over_tol=sum(y["n_over_tol"] for y in nc),
                                  max_inf=max(y["max_inf"] for y in nc), max_inf_over_tol=max(y["max_inf_over_tol"] for y in nc),
                                  sum_L=sum(y["sum_L"] for y in nc)))
        log(f"  review {k}: resid_ss {runs[k]['reconcile']['resid_ss_L']:+.6f} L; one-iteration steps {runs[k]['steps']['n_one']} carry "
            f"{runs[k]['steps']['balance_one_L']:+.6f} L; stopping norm over tol on {runs[k]['norms']['n_over_tol']} steps")
    fixes = dict(m43_pass={**{k: E1["archived"]["m43"][k]["pass_"] for k in ("W3", "J", "J2")}, **{k: E1["parts"][k]["m43"]["pass_"] for k in ("H16", "H32")}},
                 H16_read_t_b=E1["parts"]["H16"]["acc"]["reads"].get(str(T_B)))
    fixes["landed_readings_unchanged"] = bool(all(fixes["m43_pass"].values()) and fixes["H16_read_t_b"] is None)
    rec = dict(prereg=PREREG, review="validation/sanity/W4b-2h_critical_review__2026-11-02.md (untracked)",
               note="post hoc, archive only, gating nothing; the host balance is -c, the meter's closure", runs=runs, event_fixes=fixes,
               wall_s=time.perf_counter() - t0)
    _save(out, key, rec)


STAGES = dict(E1=stage_E1, E=stage_E, summary=stage_summary, diag=stage_diag, kinsol=stage_kinsol, review=stage_review)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stage", required=True, choices=sorted(list(STAGES) + list(RUNS) + ["B", "M"]))
    ap.add_argument("--arm", choices=RUNS, help="M only: the run to meter")
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--battery-deviation", default=None, help="the W4b-2h prereg §8 deviation that permits a launch on battery (§9-10)")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    tag = args.stage + (f"_{args.arm}" if args.stage == "M" else "")
    log_path = os.path.join(args.out, f"stage_{tag}.log")

    def log(msg):
        print(msg, flush=True)
        with open(log_path, "a") as f:
            f.write(msg + "\n")
    log(f"== W4b-2h stage {tag} {time.strftime('%Y-%m-%dT%H:%M:%S')}")
    if args.stage == "M":
        if not args.arm:
            raise SystemExit("--stage M needs --arm")
        stage_M(args.out, args.arm, log, deviation=args.battery_deviation)
    elif args.stage in RUNS:
        stage_run(args.out, args.stage, log, deviation=args.battery_deviation)
    elif args.stage == "B":
        stage_B(args.out, log, deviation=args.battery_deviation)
    else:
        STAGES[args.stage](args.out, log)


if __name__ == "__main__":
    main()
