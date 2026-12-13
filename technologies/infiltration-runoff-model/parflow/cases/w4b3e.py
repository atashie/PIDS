"""W4b-3e -- a larger coupled budget under G3 (G4), then W4b-3's screen again (prereg docs/plans/2026-12-12-W4b-3e-capture-budget-prereg.md,
amended §11 and §12).

G4 = G3 with `max_iter` 32. B runs the package tests, the network and cases suites and two native gates (N32: G4-flag reproduces W4b-3d's
BM_A3_102; N0: G3-flag reproduces its B0_A3_102 and W4b-3d's quarter gate). Stage A repeats W4b-3b's screen under G4 in the order A0a,
M A0a, A0b, M A0b, A3, A4, M A4, A2, A1, with fresh matched controls; SA reads A0, the screens, the outcome classes, the continuations
and the refinement events; S scores P1-P5. No stage B. Part 1: the calls and the archive readers."""
import argparse
import contextlib
import glob
import hashlib
import json
import os
import re
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import w4b3 as b3                                                  # noqa: E402  (the screen, A0's readers, the meters, the references)
import w4b3b as bb                                                 # noqa: E402  (G3, the A0a projection, the stage A readings)
import w4b3c as c3                                                 # noqa: E402  (the stream, the lineages, the staging, the seals)
import w4b3d as d3                                                 # noqa: E402  (the flag calls, the quarter gate, the bundles)
import w4b3diag as dg                                              # noqa: E402  (the checkpoint loader, the strict digests, save/load)

w, z, d, n2, ph, g, k = b3.w, b3.z, b3.d, b3.n2, b3.ph, b3.g, b3.k
u, v, i_ = b3.u, b3.v, b3.i_

PREREG = "docs/plans/2026-12-12-W4b-3e-capture-budget-prereg.md"
REPO = b3.REPO
OUT = os.path.expanduser("~/parflow-runs/w4b3e")
SRC_B = c3.SRC                                                     # W4b-3b attempt 3 (read only)
SRC_D = d3.OUT + "_a2"                                             # W4b-3d attempt 2 (read only): BM_A3_102, B0_A3_102
G3_MAX_ITER, G4_MAX_ITER = 8, 32
RUNS = ("A0a", "A0b", "A3", "A4", "A2", "A1")                       # §11-6: A3 right after A0
METERED = ("A0a", "A0b", "A4")
ORDER = ("A0a", "M:A0a", "A0b", "M:A0b", "A3", "A4", "M:A4", "A2", "A1")
CAP_S = dict(A0a=75 * 60.0, A0b=75 * 60.0, A3=20 * 3600.0, A4=12 * 3600.0, A2=24 * 3600.0, A1=8 * 3600.0)
ALLOW_S = 24 * 3600.0
N_RUNS = ("N32", "N0")
N_CAP_S = 1800.0
BOUNDARY_UNITS = 314793                                            # §12-3: W4b-3b's A3 stop, in base units of 1e-6 d
P5_BASE = dict(A2=24, A3=13)                                       # §11-0: G3's refinement events (A2 over 0.9 d; A3 before the boundary)
ARM_RUN, CONTROLLED = b3.ARM_RUN, b3.CONTROLLED
_NOTE = re.compile(r"(^|/)validation/sanity/W4b-3e_stageA__\d{4}-\d{2}-\d{2}\.md$")
LOCK = "W4b3e_running.lock"


# ---- the calls (§1, §11-2) -----------------------------------------------------------------------------------------------------------------
def g4_kw(case, lv="L1"):
    """G3's call with max_iter 32; nothing else changes."""
    kw = bb.g3r_kw(case, lv)
    if kw["feedback"].get("max_iter") != G3_MAX_ITER:
        raise ValueError(f"G3's max_iter is {kw['feedback'].get('max_iter')!r}, not {G3_MAX_ITER}")
    kw["feedback"] = dict(kw["feedback"], max_iter=G4_MAX_ITER)
    return kw


def g4_a0a_kw():
    """A0a: G4 on C_id's 80 chunks."""
    kw = g4_kw("FOw", "L1")
    kw["schedule"] = b3.cid_schedule()
    return kw


def flag_kw(max_iter, case="rc_clay_dry"):
    """§11-2: G3-flag (8) and G4-flag (32) -- W4b-3c's g3flag_kw (on_limit 'flag', max_refine removed, M51 kept, no capture_relax) with
    max_iter set; at 32 it is W4b-3d's BM, at 8 its B0."""
    kw = c3.g3flag_kw(case)
    kw["feedback"] = dict(kw["feedback"], max_iter=int(max_iter))
    return kw


# ---- the stream: events, budget activity, the continuation census (§11-1, §11-5) ------------------------------------------------------------
def _events(path):
    """The stream's events (a last line cut by a kill is dropped)."""
    out = []
    lines = [x for x in open(path).read().split("\n") if x.strip()]
    for i, x in enumerate(lines):
        try:
            out.append(json.loads(x))
        except json.JSONDecodeError:
            if i != len(lines) - 1:
                raise
    return out


def _attempts(path):
    """Every attempt keyed (k, attempt) with its evaluations (updates applied), its terminal events and its disposition."""
    A, idx = {}, {}
    for e_ in _events(path):
        kind = e_.get("event")
        if kind == "iterate":
            r_ = dict(e_["rec"])
            key = (int(r_["k"]), int(r_["attempt"]))
            a_ = A.setdefault(key, dict(k=key[0], attempt=key[1], attempt_id=r_.get("attempt_id"), depth=r_.get("depth", 0), parent=r_.get("parent"),
                                        evals=[], accept=None, commit=None, discard=None))
            idx[(key, int(r_["it"]))] = len(a_["evals"])
            a_["evals"].append(r_)
        elif kind == "update":
            key = (int(e_["k"]), int(e_["attempt"]))
            j = idx.get((key, int(e_["it"])))
            if j is not None:
                A[key]["evals"][j].update(e_["fields"])
        elif kind == "accept":
            key = (int(e_["k"]), int(e_["attempt"]))
            if key in A:
                A[key]["accept"] = e_
        elif kind == "attempt_discard":
            key = (int(e_["k"]), int(e_["attempt"]))
            if key in A:
                A[key]["discard"] = e_
        elif kind == "chunk_commit":
            for key, a_ in A.items():
                if a_["k"] == int(e_["k"]) and (e_.get("attempt_id") is None or a_["attempt_id"] == e_.get("attempt_id")) and a_["discard"] is None:
                    a_["commit"] = e_
    for a_ in A.values():
        a_["evals"].sort(key=lambda r_: int(r_["it"]))
        a_["disposition"] = "discarded" if a_["discard"] else ("committed" if a_["commit"] else "partial")
    return A


def _cont(a_):
    ev = a_["evals"]
    return len(ev) > EIGHT_IT or (len(ev) == EIGHT_IT and c3._fin(ev[-1].get("omega_out")))


EIGHT_IT = 8


def budget_activity(path):
    """§11-1: an attempt whose eighth evaluation does not converge and continues -- a ninth evaluation, or a finite outgoing weight on the
    eighth (a killed run's continuation included); committed, discarded and partial attempts alike."""
    acts = [(a_["k"], a_["attempt"], len(a_["evals"])) for a_ in _attempts(path).values() if _cont(a_)]
    return dict(n=len(acts), attempts=sorted(acts))


def _re(rec):
    c_ = (rec.get("m47") or {}).get("cap_resid_m3")
    return dict(r=rec.get("resid_max"), E=c_, limiting=rec.get("limiting"), m47_limiting=(rec.get("m47") or {}).get("limiting"))


def continuations(path):
    """§11-5: per continued attempt its k, ids, depth, evaluation count, disposition, and its head residual and capture mismatch at the
    eighth evaluation and at its end."""
    out = []
    for a_ in _attempts(path).values():
        if _cont(a_):
            out.append(dict(k=a_["k"], attempt=a_["attempt"], attempt_id=a_["attempt_id"], depth=a_["depth"], n=len(a_["evals"]),
                            disposition=a_["disposition"], t=a_["evals"][0].get("t"), dt=a_["evals"][0].get("dt"),
                            at8=_re(a_["evals"][EIGHT_IT - 1]), end=_re(a_["evals"][-1])))
    return sorted(out, key=lambda x: (x["k"], x["attempt"]))


# ---- the decisive flag (§12-2) -------------------------------------------------------------------------------------------------------------
def decisive_flags(path):
    """§12-2 with the landed review's finding 6: every raw chunk commit joined to exactly one attempt (its k and attempt id; its depth and
    parent coherent); a flagged commit joined to its accept (same k and attempt, flagged) and its accepted evaluation with a finite
    R = max(r, E / 1e-7 m^3) > 1. A commit without its attempt, an ambiguous or incoherent one, a duplicate, or a flag without that evidence
    or with R <= 1 is a contradiction."""
    A = _attempts(path)
    flags, bad, n, seen = [], [], 0, set()
    for e_ in _events(path):
        if e_.get("event") != "chunk_commit":
            continue
        n += 1
        k_, aid = int(e_["k"]), e_.get("attempt_id")
        cand = [a_ for a_ in A.values() if a_["k"] == k_ and a_["discard"] is None and (aid is None or a_["attempt_id"] == aid)]
        item = dict(k=k_, attempt_id=aid, depth=e_.get("depth"), t=e_.get("t"), t_end=e_.get("t_end"))
        if len(cand) != 1:
            bad.append(dict(item, why=f"{len(cand)} attempts for the commit"))
            continue
        a_ = cand[0]
        key = (a_["k"], a_["attempt"])
        if key in seen:
            bad.append(dict(item, why="a duplicate commit"))
            continue
        seen.add(key)
        if ("depth" in e_ and e_.get("depth") != a_["depth"]) or ("parent" in e_ and e_.get("parent") != a_["parent"]):
            bad.append(dict(item, why=f"depth/parent {e_.get('depth')}/{e_.get('parent')} against {a_['depth']}/{a_['parent']}"))
            continue
        if not e_.get("flagged"):
            continue
        acc = a_["accept"]
        why = None
        if acc is None or not acc.get("flagged"):
            why = "no flagged accept"
        else:
            ev = [r_ for r_ in a_["evals"] if int(r_["it"]) == int(acc["it"])]
            R = c3.R_of(ev[0]) if ev else float("nan")
            if not ev:
                why = "no accepted evaluation"
            elif not (c3._fin(R) and R > 1.0):
                why = f"R {R!r} with a flag"
        item = dict(item, attempt=a_["attempt"], depth=a_["depth"])
        (bad if why else flags).append(dict(item, why=why) if why else item)
    return dict(flags=flags, contradictions=bad, commits=n)


# ---- P5: the refinement events (§11-4, §12-3) ----------------------------------------------------------------------------------------------
def _units(t):
    return int(round(float(t) * 1e6))


def refine_events(path, npz=None):
    """§12-3: the unique 'refine' discards, each joined to its attempt's start (its first evaluation's t, in base units); a duplicate or an
    orphan is invalid; when the refine log exists, it reconciles exactly (the attempt ids and starts)."""
    A = _attempts(path)
    by_id = {a_["attempt_id"]: a_ for a_ in A.values() if a_["attempt_id"] is not None}
    seen, ev, why = set(), [], []
    for e_ in _events(path):
        if e_.get("event") == "attempt_discard" and e_.get("reason") == "refine":
            aid = e_.get("attempt_id")
            if aid in seen:
                why.append(f"a duplicate discard of {aid}")
                continue
            seen.add(aid)
            a_ = by_id.get(aid)
            if a_ is None or not a_["evals"]:
                why.append(f"a discard of {aid} without its evaluations")
                continue
            ev.append((aid, _units(a_["evals"][0]["t"])))
    rec = None
    if npz and os.path.exists(npz):
        z_ = np.load(npz, allow_pickle=True)
        if "refine_log" in z_.files:
            rl = json.loads(str(z_["refine_log"]))
            rec = sorted((x.get("attempt_id"), _units(x["t"])) for x in rl) == sorted(ev)
            if not rec:
                why.append("the refine log does not reconcile with the discards")
    return dict(valid=not why, why=why[:10], n=len(ev), events=sorted(ev, key=lambda x: (x[1], x[0])), reconciled=rec)


def count_before(R, units):
    return sum(1 for _a, s_ in R["events"] if s_ < int(units))


# ---- the outcome classes and the scoring (§11-3, §11-4, §12-2, §12-3) ---------------------------------------------------------------------
def _reached(path, t_end):
    A = _attempts(path)
    com = [a_["commit"] for a_ in A.values() if a_["commit"] is not None]
    return bool(com and max(float(c_.get("t_end", -1.0)) for c_ in com) >= float(t_end) - 1e-9)


def outcome_class(rec, stream, t_end):
    """§12-2: one arm's class -- 'complete' (reached its end), 'decisive' (a booked flag recovered first), 'model failure' (an evidenced
    failure in the coupled run), 'not available' (a control failure), 'censored' (a deadline, the allowance, a disk or wall-cap stop),
    'not attempted' (no record), 'crash'; with the evidence's validity (a contradictory flag is invalid)."""
    if rec is None:
        return dict(cls="not attempted", valid=True)
    o = str(rec.get("outcome", ""))
    if o.startswith("error"):
        return dict(cls="crash", valid=True)
    D = decisive_flags(stream) if (stream and os.path.exists(stream)) else dict(flags=[], contradictions=[], commits=0)
    if D["contradictions"]:
        return dict(cls="decisive" if D["flags"] else "invalid", valid=False, decisive=D)
    if D["flags"]:
        return dict(cls="decisive", valid=True, decisive=D)
    if o.startswith("not attempted") or o.startswith("censored"):
        return dict(cls="censored", valid=True, decisive=D)
    if o == "ran (infeasible)":
        ok = (rec.get("failure_evidence") or {}).get("kind") == "infeasible"    # landed review finding 6: the evidence required
        return dict(cls=("not available" if rec.get("failure_where") == "control" else "model failure"), valid=bool(ok), decisive=D,
                    why=(None if ok else "no failure evidence"))
    if o == "ran":
        st = rec.get("stopped")
        st = str((st.get("reason") if isinstance(st, dict) else st) or "")      # landed review finding 6: the ladder's dict parsed
        if st.startswith("disk") or st == "wall_cap":
            return dict(cls="censored", valid=True, decisive=D)
        if st == "flagged":
            return dict(cls="invalid", valid=False, decisive=D, why="stopped on flags without a decisive flag")
        if stream and _reached(stream, t_end):
            ok = os.path.exists(os.path.join(os.path.dirname(stream), "coupled.npz"))
            return dict(cls="complete", valid=bool(ok), decisive=D, why=(None if ok else "complete without its archive"))
        return dict(cls="censored", valid=True, decisive=D, why="the end not reached")
    return dict(cls="crash", valid=True)


FAIL_CLASSES = ("decisive", "model failure")


def sa_screens(arms, screens):
    """Landed review finding 2: the proceed table's screens -- a read screen as it is; a valid demonstrated numerical failure (decisive or
    a model failure) as a failing screen; anything else missing (not attempted, censored, not available, invalid)."""
    out = {}
    for a_, x in arms.items():
        s_ = (screens or {}).get(a_)
        if s_ is not None:
            out[a_] = s_
        elif x.get("valid") and x.get("cls") in FAIL_CLASSES:
            out[a_] = dict(pass_=False, why=x["cls"])
        else:
            out[a_] = None
    return out


def drywell_report(path, vmax, seg=20):
    """Landed review finding 8 (§3's report): per continued or flagged attempt, its terminal evaluation's midpoint fill of the drywell
    (V_mid_out / V_max), its full flags and the network's, its end-of-evaluation fill (wl.books.V_end) when present."""
    out = []
    for a_ in sorted(_attempts(path).values(), key=lambda a_: (a_["k"], a_["attempt"])):
        flagged = bool(a_["commit"] and a_["commit"].get("flagged"))
        if not (_cont(a_) or flagged):
            continue
        e_ = a_["evals"][-1]
        vm = e_.get("V_mid_out")
        ve = ((e_.get("wl") or {}).get("books") or {}).get("V_end")
        fs = e_.get("full_seg")
        out.append(dict(k=a_["k"], attempt=a_["attempt"], attempt_id=a_["attempt_id"], depth=a_["depth"], n=len(a_["evals"]),
                        disposition=a_["disposition"], flagged=flagged,
                        fill_mid=(float(vm[seg]) / float(vmax[seg]) if isinstance(vm, list) and len(vm) > seg else None),
                        fill_end=(float(ve[seg]) / float(vmax[seg]) if isinstance(ve, list) and len(ve) > seg else None),
                        full=(bool(fs[seg]) if isinstance(fs, list) and len(fs) > seg else None), network_full=e_.get("network_full")))
    return out


def _limitation(rec):
    g_ = d3.gaps(rec)
    r_ = rec.get("resid_max")
    E = g_["E"] if g_ else None
    lim = (None if not (c3._fin(r_) and E is not None) else
           ("both" if (r_ > 1.0 and E > CAP_TOL) else ("head" if r_ > 1.0 else ("capture" if E > CAP_TOL else "converged"))))
    return dict(r=r_, E_vec=E, E_rec=(rec.get("m47") or {}).get("cap_resid_m3"), limitation=lim)


CAP_TOL = 1e-7


def flag_residuals(path):
    """Landed review finding 1: per booked flag, its head residual and its capture residual recomputed from the vectors at its end and at its
    eighth evaluation, each classified head, capture, both or converged."""
    out = []
    for a_ in sorted(_attempts(path).values(), key=lambda a_: (a_["k"], a_["attempt"])):
        if not (a_["commit"] and a_["commit"].get("flagged")):
            continue
        ev = a_["evals"]
        out.append(dict(k=a_["k"], attempt=a_["attempt"], attempt_id=a_["attempt_id"], depth=a_["depth"], t=ev[0].get("t"), n=len(ev),
                        end=_limitation(ev[-1]), at8=(_limitation(ev[EIGHT_IT - 1]) if len(ev) >= EIGHT_IT else None)))
    return out


def _counter(x):
    """A valid demonstrated numerical failure of a screened arm."""
    return bool(x and x.get("valid") and (x.get("cls") in ("decisive", "model failure") or (x.get("cls") == "complete" and x.get("screen") == "fail")))


def _passed(x):
    return bool(x and x.get("valid") and x.get("cls") == "complete" and x.get("screen") == "pass")


def score(name, inp):
    """§11-3, §11-4, §12-2, §12-3: a valid demonstrated counterexample first, then a hit, otherwise unscored."""
    if name == "P1":
        xs = [inp.get("A0a"), inp.get("A0b")]
        return "miss" if "fail" in xs else ("hit" if all(x == "pass" for x in xs) else "unscored")
    if name == "P2":
        x = inp.get("A3")
        return "miss" if _counter(x) else ("hit" if _passed(x) else "unscored")
    if name == "P3":
        xs = [inp.get("A4"), inp.get("A2")]
        return "miss" if any(_counter(x) for x in xs) else ("hit" if all(_passed(x) for x in xs) else "unscored")
    if name == "P4":
        x = inp.get("A1")
        return "hit" if _counter(x) else ("miss" if _passed(x) else "unscored")
    if name == "P5":
        a2, a3 = inp.get("A2") or {}, inp.get("A3") or {}
        if (a2.get("valid") and a2.get("n", 0) >= P5_BASE["A2"]) or (a3.get("valid") and a3.get("n", 0) >= P5_BASE["A3"]):
            return "miss"
        ok = all(x.get("valid") and x.get("covered") for x in (a2, a3))
        return "hit" if (ok and a2["n"] < P5_BASE["A2"] and a3["n"] < P5_BASE["A3"]) else "unscored"
    raise ValueError(f"not a prediction: {name!r}")


# ---- A0a's projection (§11-1) --------------------------------------------------------------------------------------------------------------
def _call_max_iter(call):
    kw = (call or {}).get("kw") or call or {}
    return (kw.get("feedback") or {}).get("max_iter")


def project_a0a_e(src, dst, call):
    """§11-1: G4's call and both archived headers carry max_iter 32 (asserted) and no attempt continues past eight (budget activity); then
    W4b-3b's projection, and in the projected stream header and iterates.json max_iter set to G2's 8."""
    why = []
    if _call_max_iter(call) != G4_MAX_ITER:
        why.append(f"the call's max_iter {_call_max_iter(call)!r}")
    sj, ij = os.path.join(src, "iterates.jsonl"), os.path.join(src, "iterates.json")
    hd = next((e_ for e_ in _events(sj) if e_.get("event") == "header"), {})
    if ((hd.get("settings") or {}).get("feedback") or {}).get("max_iter") != G4_MAX_ITER:
        why.append("the stream header's max_iter")
    if not os.path.exists(ij) or (json.load(open(ij)).get("feedback") or {}).get("max_iter") != G4_MAX_ITER:
        why.append("iterates.json's max_iter")
    act = budget_activity(sj)
    if act["n"]:
        why.append(f"budget activity: {act['attempts'][:3]}")
    P = bb.project_a0a(src, dst, call=call)
    lines = [json.loads(x) for x in open(os.path.join(dst, "iterates.jsonl")).read().splitlines() if x.strip()]
    with open(os.path.join(dst, "iterates.jsonl"), "w") as fh:
        for e_ in lines:
            if e_.get("event") == "header" and isinstance((e_.get("settings") or {}).get("feedback"), dict):
                e_["settings"]["feedback"] = dict(e_["settings"]["feedback"], max_iter=G3_MAX_ITER)
            fh.write(json.dumps(e_) + "\n")
    pj = os.path.join(dst, "iterates.json")
    if os.path.exists(pj):
        J = json.load(open(pj))
        if isinstance(J.get("feedback"), dict):
            J["feedback"] = dict(J["feedback"], max_iter=G3_MAX_ITER)
        json.dump(J, open(pj, "w"))
    a0 = dict(P["activity"])
    a0["why"] = list(a0.get("why") or []) + why
    a0["pass_"] = bool(a0.get("pass_") and not why)
    a0["budget"] = act
    return dict(P, activity=a0)


# ==== Part 2 -- N32/N0's replay comparator (§11-2, §12-1); the inventory and the traced inputs (§12-4) ======================================
CALLER_EXEMPT = ("prereg", "run", "arm", "root", "quarter")
_LOG_EXEMPT = re.compile(r"^\s*(Run Name:|wall clock time|wall MFLOPS|Total Run Time:)")
_ABS = re.compile(r'"(/[^"]*/)([^"/]*)"')
REFINE_EXPORTS = ("refine_log", "refine_depths")


def _files(d_):
    return {os.path.relpath(p_, d_) for p_ in glob.glob(os.path.join(d_, "**"), recursive=True) if os.path.isfile(p_)}


def _header_norm(e_):
    e_ = dict(e_)
    e_.pop("created", None)
    cal = dict(e_.get("caller") or {})
    e_["caller"] = {k_: (None if k_ in CALLER_EXEMPT else x) for k_, x in cal.items()}
    st = dict(e_.get("start") or {})
    st.pop("src_dir", None)
    e_["start"] = st
    return e_


def _stream_equal(a, b):
    ea, eb = _events(a), _events(b)
    if len(ea) != len(eb):
        return [f"{len(ea)} events against {len(eb)}"]
    why = []
    for i, (x, y) in enumerate(zip(ea, eb)):
        if x.get("event") == "header" or y.get("event") == "header":
            x, y = _header_norm(x), _header_norm(y)
        if dg._canon(x) != dg._canon(y):
            why.append(f"event {i} ({x.get('event')}) differs")
    return why


def _npz_equal(a, b):
    za, zb = np.load(a, allow_pickle=True), np.load(b, allow_pickle=True)
    why = [f"flag policy: {f} present" for f in REFINE_EXPORTS if f in za.files or f in zb.files]
    if set(za.files) != set(zb.files):
        return why + [f"keys on one side only {sorted(set(za.files) ^ set(zb.files))[:6]}"]
    for f in sorted(za.files):
        x, y = za[f], zb[f]
        if f == "ledger":
            jx, jy = json.loads(str(x)), json.loads(str(y))
            jx.pop("wall_s", None)
            jy.pop("wall_s", None)
            ok = dg._canon(jx) == dg._canon(jy)
        elif x.dtype.kind == "U" and x.shape == ():
            ok = str(x) == str(y)
        elif x.dtype == object:
            ok = dg._canon(x.tolist()) == dg._canon(y.tolist())
        else:
            ok = x.shape == y.shape and (np.array_equal(x, y, equal_nan=True) if x.dtype.kind == "f" else np.array_equal(x, y))
        if not ok:
            why.append(f"{f} differs")
    return why


def _text(p_):
    return open(p_, errors="replace").read()


def _timing(p_):
    """ParFlow's timing table without its wall-clock time and MFLOPS columns: the timer names and the FLOP counts."""
    rows = [x.split(",") for x in _text(p_).splitlines() if x.strip()]
    return [(r_[0], r_[3] if len(r_) > 3 else None) for r_ in rows]


def _deep(x):
    """A checkpoint's canonical form: mappings by the repr of their keys (cells are tuples), arrays by dtype, shape and the sha256 of their
    bytes (object arrays element by element), floats by repr."""
    if isinstance(x, np.ndarray):
        a_ = np.ascontiguousarray(x)
        if a_.dtype == object:
            return ["nd-object", list(a_.shape), [_deep(y) for y in a_.ravel().tolist()]]
        return ["nd", str(a_.dtype), list(a_.shape), hashlib.sha256(a_.tobytes()).hexdigest()]
    if isinstance(x, dict):
        return [[repr(k_), _deep(v_)] for k_, v_ in sorted(x.items(), key=lambda kv: repr(kv[0]))]
    if isinstance(x, (list, tuple)):
        return [type(x).__name__, [_deep(v_) for v_ in x]]
    if isinstance(x, (bool, np.bool_)):
        return bool(x)
    if isinstance(x, (int, np.integer)):
        return int(x)
    if isinstance(x, (float, np.floating)):
        return repr(float(x))
    if x is None or isinstance(x, str):
        return x
    return [type(x).__name__, repr(x)]


CORE_FILES = ("iterates.jsonl", "coupled.npz", "host_work_log.jsonl", os.path.join("checkpoints", "c0001.npz"), os.path.join("checkpoints", "c0002.npz"))
REQUIRED_NPZ = ("times", "V_seg", "seg_carry", "seg_delivered", "seg_capture", "fb_flag", "fb_iters", "fb_resid", "rows", "piece_rows",
                "rejected_rows", "rejected_piece_rows", "host_work_log", "m49_pieces", "ledger", "m40_booked", "m40_proposal")


def _population(d_, required_npz):
    """Landed review finding 7: the core files, a stream with its header, evaluations and a commit, two checkpoints, the schema's keys."""
    why = [f"missing {f}" for f in CORE_FILES if not os.path.isfile(os.path.join(d_, f))]
    if not why:
        ev = _events(os.path.join(d_, "iterates.jsonl"))
        kinds = {e_.get("event") for e_ in ev}
        why += [f"the stream has no {x}" for x in ("header", "iterate", "chunk_commit") if x not in kinds]
        zf = set(np.load(os.path.join(d_, "coupled.npz"), allow_pickle=True).files)
        why += [f"coupled.npz lacks {f}" for f in required_npz if f not in zf]
    return why


def replay_equal(new, old, required_npz=()):
    """§11-2, §12-1: a replay against its comparator, object by object -- the file inventory; the stream's events (the header's created,
    caller identifiers and src_dir exempt); every array and entry of coupled.npz (the ledger's wall_s exempt; the refinement exports must
    be absent under the flag policy); the checkpoints; the logs without their run-name, wall-clock and MFLOPS lines; the timing tables
    without their time and MFLOPS columns; the metadata without absolute directory prefixes; every other file byte for byte."""
    fn, fo = _files(new), _files(old)
    why = [f"replay: {x}" for x in _population(new, required_npz)] + [f"comparator: {x}" for x in _population(old, required_npz)]
    if fn != fo:
        why.append(f"files: only the replay {sorted(fn - fo)[:5]}, only the comparator {sorted(fo - fn)[:5]}")
    for rel in sorted(fn & fo):
        a, b = os.path.join(new, rel), os.path.join(old, rel)
        if rel == "iterates.jsonl":
            why += [f"stream: {x}" for x in _stream_equal(a, b)]
        elif rel == "coupled.npz":
            why += [f"coupled.npz: {x}" for x in _npz_equal(a, b)]
        elif rel.startswith("checkpoints" + os.sep) and rel.endswith(".npz"):
            if _deep(dg.dd.load_ck(a)) != _deep(dg.dd.load_ck(b)):
                why.append(f"{rel} differs")
        elif rel.endswith(".out.log"):
            la = [x for x in _text(a).splitlines() if not _LOG_EXEMPT.search(x)]
            lb = [x for x in _text(b).splitlines() if not _LOG_EXEMPT.search(x)]
            if la != lb:
                why.append(f"{rel} differs")
        elif rel.endswith(".pfmetadata"):
            if _ABS.sub(r'"\2"', _text(a)) != _ABS.sub(r'"\2"', _text(b)):
                why.append(f"{rel} differs")
        elif rel.endswith(".out.timing.csv"):
            if _timing(a) != _timing(b):
                why.append(f"{rel} differs")
        elif open(a, "rb").read() != open(b, "rb").read():
            why.append(f"{rel} differs")
    return dict(pass_=not why, why=why[:20], n_why=len(why), n_files=len(fn))


def _stage_records():
    """W4b-3b attempt 3's stage A records whose traced inputs the same readers read again."""
    names = list(RUNS) + [f"M2_{a_}" for a_ in METERED] + [f"link_{a_}" for a_ in METERED] + ["SA"]
    return [os.path.join(SRC_B, f"W4b3b_{x}.json") for x in names]


def inventory_files():
    """§12-4: the comparators, mandatory -- W4b-3b's comparator files (W4b-3's comparators, G2, the reference chains and summaries, the
    banked series, W4b-3's B record and the N-gate sources); the external inputs W4b-3b's stage A traced (G2, D160, the acceptance
    dependencies); W4b-3d attempt 2's BM and B0 replays with their records and seals; the A3 objects N0's ancestry reads; P5's baselines."""
    fs = set(bb.comparator_files())
    own = os.path.realpath(SRC_B) + os.sep
    for p_ in _stage_records():
        fs.add(p_)
        X = json.load(open(p_)) if os.path.exists(p_) else {}
        for q in (X.get("inputs") or {}):
            if not os.path.realpath(q).startswith(own):
                fs.add(q)
    for r_ in ("BM_A3_102", "B0_A3_102"):
        for sub in (r_, r_ + "_src"):
            fs |= {p_ for p_ in glob.glob(os.path.join(SRC_D, sub, "**"), recursive=True) if os.path.isfile(p_)}
        fs |= {os.path.join(SRC_D, f"W4b3d_{r_}.json"), os.path.join(SRC_D, f"W4b3d_seal_{r_}.json")}
    fs |= set(d3.dry_inputs()["extra"]) - {os.path.abspath(d3.__file__)}
    for arm in ("A2", "A3"):
        fs |= {os.path.join(SRC_B, arm, "iterates.jsonl"), os.path.join(SRC_B, arm, "coupled.npz")}
    return sorted(os.path.realpath(p_) for p_ in fs)


def mandatory_files():
    """Landed review finding 3: the comparators named explicitly, apart from discovery -- G2's record, M2 record and meter; D160's record,
    meter record and meter; W4b-3's B record and its ten reference records; W4b-3d's BM and B0 replays (stream, archive, record, seal);
    W4b-3b's A3 start and quarter-end checkpoints; P5's baselines."""
    fs = [os.path.join(g.OUT, x) for x in ("W4b2g_G2.json", "W4b2g_M2_G2.json", "M2_G2_meter.npz")]
    fs += [os.path.join(g.SRC_D, x) for x in ("W4b2d_D160.json", "W4b2d_M_D160.json", "M_D160_meter.npz")]
    fs += [os.path.join(bb.SRC3, "W4b3_B.json")] + [os.path.join(bb.SRC3, f"W4b3_AR_{r_['ref']}.json") for r_ in b3.AR_REFS]
    for r_ in ("BM_A3_102", "B0_A3_102"):
        fs += [os.path.join(SRC_D, r_, "iterates.jsonl"), os.path.join(SRC_D, r_, "coupled.npz"), os.path.join(SRC_D, f"W4b3d_{r_}.json"),
               os.path.join(SRC_D, f"W4b3d_seal_{r_}.json")]
    fs += [os.path.join(SRC_B, "A3", "checkpoints", x) for x in ("c0097.npz", "c0098.npz")]
    fs += [os.path.join(SRC_B, a_, f) for a_ in ("A2", "A3") for f in ("iterates.jsonl", "coupled.npz")]
    return [os.path.realpath(p_) for p_ in fs]


def inventory_check(paths):
    """A mandatory input that does not exist fails (no existing-files-only glob)."""
    missing = sorted(p_ for p_ in paths if not os.path.isfile(p_))
    return dict(pass_=not missing, missing=missing[:20], n=len(paths))


def assert_traced(traced, Mf, out):
    """Landed review finding 5: every external input a stage traced is in the frozen manifest (source or comparators) with the digest the
    manifest froze; otherwise the stage refuses before it saves a reading. Its own archive apart."""
    allowed = {os.path.realpath(p_): s_ for p_, s_ in list((Mf.get("source") or {}).items()) + list((Mf.get("comparators") or {}).items())}
    ro = os.path.realpath(out) + os.sep
    bad, changed = [], []
    for p_, s_ in traced.items():
        rp = os.path.realpath(p_)
        if rp.startswith(ro):
            continue
        if rp not in allowed:
            bad.append(p_)
        elif allowed[rp] != s_:
            changed.append(p_)
    if bad:
        raise SystemExit(f"refused: {len(bad)} untracked inputs (first {bad[0]})")
    if changed:
        raise SystemExit(f"refused: {len(changed)} inputs whose digest differs from the manifest's (first {changed[0]})")
    return dict(pass_=True, n=len(traced))


def traced_check(traced, inventory, out, sources):
    """§12-4: every external input a stage traced belongs to the inventory (its own archive and the source closure apart)."""
    inv = {os.path.realpath(p_) for p_ in inventory} | {os.path.realpath(p_) for p_ in sources}
    ro = os.path.realpath(out) + os.sep
    bad = sorted(p_ for p_ in traced if not os.path.realpath(p_).startswith(ro) and os.path.realpath(p_) not in inv)
    return dict(pass_=not bad, untracked=bad[:20], n=len(traced))


# ==== Part 3 -- records, seals, the binding, the order, the stages, the CLI ==================================================================
TESTS = ("tests/test_w4b3e.py", "tests/test_w4b3e_coupler.py", "tests/test_w4b3e_route.py", "tests/test_w4b3e_review.py")
RUN_PATH = ("parflow/cases/w4b3e.py",)
_save, _load = dg._save, dg._load


def _key(x):
    return f"W4b3e_{x}"


def _seal_paths(out, run):
    return [os.path.join(out, run), os.path.join(out, run + "_ctl"), os.path.join(out, run + "_src")]


def seal_run(out, run, extra=()):
    """§11-8: a run's directory, its control's directory, its staged inputs, its record and (when written) its launch record sealed once."""
    lr = os.path.join(out, _key(f"launch_{run}") + ".json")
    sl = c3.seal(_seal_paths(out, run), extra=[os.path.join(out, _key(run) + ".json")] + ([lr] if os.path.exists(lr) else []) + list(extra))
    _save(out, _key(f"seal_{run}"), sl)
    return sl


def verify_run(out, run):
    """The run's seal, and its launch record's own seal when the launch record was written after the run's seal."""
    sl = _load(out, _key(f"seal_{run}"))
    if not sl:
        return dict(pass_=False, why=["no seal"], n=0)
    v_ = c3.seal_verify(sl)
    ls_ = _load(out, _key(f"seal_launch_{run}"))
    if ls_:
        v2 = c3.seal_verify(ls_)
        v_ = dict(v_, pass_=bool(v_["pass_"] and v2["pass_"]), why=list(v_["why"]) + [f"launch: {x}" for x in v2["why"]])
    return v_


def _seal_file(out, name, paths):
    sl = c3.seal([], extra=list(paths))
    _save(out, _key(name), sl)
    return sl


def _verify(out, name):
    sl = _load(out, _key(name))
    return c3.seal_verify(sl) if sl else dict(pass_=False, why=[f"no seal {name}"], n=0)


def _crashed(X):
    return str((X or {}).get("outcome", "")).startswith("error")


def _config():
    return dict(G4={c_: g4_kw(c_, "L1") for c_ in ("FOw", "rc_fo_loam_dry", "rc_loam_dry", "rc_clay_dry", "v8_open")}, A0a=g4_a0a_kw(),
                N32=flag_kw(G4_MAX_ITER), N0=flag_kw(G3_MAX_ITER), CAP_S=CAP_S, ALLOW_S=ALLOW_S, N_CAP_S=N_CAP_S, ORDER=ORDER,
                BOUNDARY_UNITS=BOUNDARY_UNITS, P5_BASE=P5_BASE, SRC_B=SRC_B, SRC_D=SRC_D)


def _config_sha():
    return hashlib.sha256(json.dumps(dg._canon(_config()), sort_keys=True).encode()).hexdigest()


def _test_helpers():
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
    fs |= {os.path.realpath(p_) for p_ in glob.glob(os.path.join(REPO, "network", "tests", "fixtures", "*")) if os.path.isfile(p_)}
    fs.add(os.path.realpath(os.path.join(REPO, PREREG)))
    return sorted(fs)


def build_manifest(source_hashes):
    inv = inventory_files()
    mand = mandatory_files()
    ic = inventory_check(inv + [p_ for p_ in mand if p_ not in set(inv)])
    eg = d3.exe_gate()
    libs = d.exe_libs()
    why = ([] if eg["pass_"] else [f"the executable: {eg['why']}"]) + ([] if ic["pass_"] else [f"inventory missing {ic['missing'][:3]}"])
    present = [p_ for p_ in inv if os.path.isfile(p_)]
    return dict(pass_=not why, why=why, source=dict(source_hashes), comparators=z.hash_files(present), inventory_missing=ic["missing"],
                exe=dict(ref=z.exe_now()), exe_libs=libs, config=dict(sha256=_config_sha()), n_source=len(source_hashes), n_comparators=len(present))


def membership_check(Mf):
    """Landed review finding 3: the regenerated inventory's membership equals the frozen one, and every mandatory comparator is in it."""
    now = {os.path.realpath(p_) for p_ in inventory_files()}
    frozen = {os.path.realpath(p_) for p_ in (Mf.get("comparators") or {})}
    mand = set(mandatory_files())
    why = ([f"{len(now - frozen)} inventory members added (first {sorted(now - frozen)[0]})"] if now - frozen else []) + \
        ([f"{len(frozen - now)} inventory members gone (first {sorted(frozen - now)[0]})"] if frozen - now else []) + \
        ([f"{len(mand - frozen)} mandatory comparators outside the manifest"] if mand - frozen else [])
    return dict(pass_=not why, why=why)


def manifest_verify(Mf):
    allp = dict(Mf.get("source") or {})
    allp.update(Mf.get("comparators") or {})
    missing = sorted(p_ for p_ in allp if not os.path.isfile(p_))
    now = z.hash_files([p_ for p_ in allp if p_ not in missing])
    changed = sorted(p_ for p_, s_ in now.items() if s_ != allp[p_])
    en = z.exe_now()
    ew = [kk for kk in z.EXE_KEYS if en.get(kk) != ((Mf.get("exe") or {}).get("ref") or {}).get(kk)]
    why = (["the manifest is empty"] if not allp else []) + ([f"{len(changed)} files changed (first {changed[0]})"] if changed else []) + \
        ([f"{len(missing)} files missing (first {missing[0]})"] if missing else []) + ([f"the executable differs: {ew}"] if ew else []) + \
        ([] if d.exe_libs() == Mf.get("exe_libs") else ["the executable's libraries differ"]) + \
        ([] if _config_sha() == (Mf.get("config") or {}).get("sha256") else ["the configuration differs"])
    return dict(pass_=not why, why=why, n=len(allp), at=time.strftime("%Y-%m-%dT%H:%M:%S"))


def provenance():
    p_ = d.provenance()
    p_["driver_sha256"] = z._sha_file(os.path.abspath(__file__))
    p_["run_path_status"] = [x for x in b3.h._git("status", "--porcelain", "--", *RUN_PATH).splitlines() if x.strip()]
    return p_


def _binding(out, rec, stage):
    v_ = manifest_verify(rec["manifest"])
    if not v_["pass_"]:
        raise SystemExit(f"{stage} refuses: the manifest does not verify: {v_['why'][:3]}")
    mc = membership_check(rec["manifest"])
    if not mc["pass_"]:
        raise SystemExit(f"{stage} refuses: the inventory's membership differs: {mc['why'][:3]}")
    a_, p_ = rec.get("provenance") or {}, provenance()
    for kk in ("run_path_status", "driver_sha256"):
        if a_.get(kk) != p_.get(kk):
            raise SystemExit(f"{stage} refuses: {kk} differs from the binding's record")
    if a_.get("git_head") != p_.get("git_head"):
        ch = dg.commits_since(a_.get("git_head"), p_.get("git_head"))
        if not all(all(_NOTE.search(x) for x in c_) for c_ in ch):
            raise SystemExit(f"{stage} refuses: the commits since the binding change {[x for c_ in ch for x in c_][:5]}")
    return dict(pass_=True, n=v_["n"], at=v_["at"], git_head=p_.get("git_head"))


def require_B(out, stage, key="B"):
    """B (or Bpre) passed, its record's seal verifies (landed review finding 4), its native gates' records match their stored digests and
    their seals verify; then the binding."""
    B = _load(out, _key(key))
    if B is None or not (B.get("all_pass") if key == "B" else B.get("pass_")):
        raise SystemExit(f"{stage} refuses: {key} has not passed")
    sv = _verify(out, f"seal_{key}")
    if not sv["pass_"]:
        raise SystemExit(f"{stage} refuses: {key}'s seal does not verify: {sv['why'][:2]}")
    for r_, gt in (B.get("gates") or {}).items():
        p_ = os.path.join(out, _key(r_) + ".json")
        if not os.path.exists(p_) or z._sha_file(p_) != gt.get("sha256") or not verify_run(out, r_)["pass_"]:
            raise SystemExit(f"{stage} refuses: {key}'s gate {r_} does not verify")
    return _binding(out, B, stage)


def _exit(out, name, key="B"):
    R = _load(out, _key(key)) or {}
    v_ = manifest_verify(R.get("manifest") or {})
    if not v_["pass_"]:
        raise SystemExit(f"{name}: the exit check failed, nothing saved: {v_['why'][:3]}")
    return v_


def _step_done(out, step):
    if step.startswith("M:"):
        a_ = step[2:]
        return _load(out, _key(f"M2_{a_}")) is not None and _load(out, _key(f"link_{a_}")) is not None
    return _load(out, _key(step)) is not None


def _step_seal(out, step):
    return _verify(out, f"seal_M2_{step[2:]}") if step.startswith("M:") else verify_run(out, step)


def order_check(out, step):
    """§11-6, §12-5: stage A in order; every earlier step done, sealed and verified, none a crash."""
    mv = require_B(out, step)
    if step not in ORDER:
        raise SystemExit(f"not a W4b-3e step: {step!r}")
    for prev in ORDER[:ORDER.index(step)]:
        if not _step_done(out, prev):
            raise SystemExit(f"{step} refuses: {prev} has not run")
        if not prev.startswith("M:") and _crashed(_load(out, _key(prev))):
            raise SystemExit(f"{step} refuses: {prev} ended in a stage crash -- Arik's call")
        sv = _step_seal(out, prev)
        if not sv["pass_"]:
            raise SystemExit(f"{step} refuses: {prev}'s seal does not verify: {sv['why'][:2]}")
    return mv


def _used_s(out):
    return sum(float((((_load(out, _key(f"launch_{nm}")) or {}).get("launch")) or {}).get("wall_s", 0.0)) for nm in RUNS)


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


def _launch_child(out, name, stage_arg, cap, allow, used, deviation, log):
    """A child under its hard deadline, min(cap, the allowance left), launched through this driver; a fallback record (the allowance
    spent, killed at the deadline, exited without its record) is written and sealed with whatever partial inventory exists; a child that
    exits without its record and was not killed is a crash."""
    left = allow - used
    if left <= 0:
        _save(out, _key(name), dict(prereg=PREREG, run=name, outcome="not attempted (allowance)"))
        seal_run(out, name)
        return None
    pw = d.power_gate(deviation, log)
    dl = min(cap, left)
    cmd = ["caffeinate", "-s", "-i", sys.executable, os.path.abspath(__file__), "--stage", stage_arg, "--run", name, "--out", out]
    res = d.launch(cmd, dl, env=os.environ.copy(), cwd=HERE, log=log)
    _save(out, _key(f"launch_{name}"), dict(prereg=PREREG, run=name, launch=res, power=pw, deadline_s=dl, cmd=cmd))
    if _load(out, _key(f"seal_{name}")) is not None:              # landed review finding 4: a launch record written after the run's seal
        _seal_file(out, f"seal_launch_{name}", [os.path.join(out, _key(f"launch_{name}") + ".json")])
    if _load(out, _key(name)) is None:
        why = "terminated at its deadline" if res.get("killed") else f"the child exited {res.get('rc')} without a record"
        _save(out, _key(name), dict(prereg=PREREG, run=name, outcome=("censored (deadline)" if res.get("killed") else f"error: {why}"), launch=res))
        seal_run(out, name)
        if not res.get("killed"):
            raise SystemExit(f"{name}: {why} -- a stage crash, Arik's call")
    elif _load(out, _key(f"seal_{name}")) is None:
        seal_run(out, name)
    return res


# ---- the native gates N32 and N0 (§11-2, §12-1) ---------------------------------------------------------------------------------------------
N_COMPARATOR = dict(N32="BM_A3_102", N0="B0_A3_102")
N_ROOT, N_QUARTER = 102, 104


def stage_nchild(out, run, deviation=None, log=print):
    """One native gate: G4-flag (N32) or G3-flag (N0) on quarter 104 from root 102's projected start, in a fresh directory; the whole
    replay against W4b-3d's archived replay (its seal verified first); N0 also through W4b-3d's quarter gate (its ancestry)."""
    if run not in N_COMPARATOR:
        raise SystemExit(f"not a W4b-3e gate: {run!r}")
    if _load(out, _key(run)) is not None:
        raise SystemExit(f"{run} exists (written once)")
    mv = require_B(out, run, key="Bpre")
    pw = d.power_gate(deviation, log)
    A = c3.attempts_of(c3.events_of(os.path.join(SRC_B, "A3", "iterates.jsonl")))
    L = c3.lineages(A)[N_ROOT]
    sv = c3.start_validate(SRC_B, "A3", N_ROOT)
    if not sv["pass_"]:
        raise SystemExit(f"{run}: the start does not validate: {sv['why']}")
    cmp_ = N_COMPARATOR[run]
    cs_ = d3.verify_run(SRC_D, cmp_)
    if not cs_["pass_"]:
        raise SystemExit(f"{run}: the comparator's seal does not verify: {cs_['why'][:2]}")
    sd, ck, staged = c3.stage_start(out, run, "A3", c3.ROOTS["A3"][N_ROOT][1])
    ckp = c3.project_start(ck, N_ROOT)
    sched = [float(A[N_QUARTER]["dt"])]
    kw = flag_kw(G4_MAX_ITER if run == "N32" else G3_MAX_ITER)
    t_end = ph.rnd(float(ckp["t"]) + sched[0])
    kw.update(start=ckp, src_dir=sd, schedule=sched, t_end=t_end,
              log_header=dict(prereg=PREREG, run=run, arm=run, root=N_ROOT, quarter=N_QUARTER))
    cs = b3.case_spec("rc_clay_dry")
    wd = os.path.join(out, run)
    rec = dict(prereg=PREREG, run=run, comparator=cmp_, schedule=sched, t_end=t_end, staged=staged, start_check=sv, comparator_seal=cs_, power=pw,
               manifest_check=mv, provenance=provenance(), aborted=None)
    t0 = time.perf_counter()
    try:
        w.run_coupled(cs["cfg"], cs["kind"], cs["S_eff"], w.fresh(wd), log=log, ic=cs["ic"], **kw)
    except (RuntimeError, SystemExit) as err:
        cl = b3.classify_failure(err, wd)
        rec["failure_evidence"] = cl
        if cl["kind"] != "infeasible":
            rec.update(outcome=f"error: {err!r}", wall_s=time.perf_counter() - t0)
            _save(out, _key(run), rec)
            seal_run(out, run)
            raise
        rec["aborted"] = f"{type(err).__name__}: {err}"
    rec["wall_s"] = time.perf_counter() - t0
    with b3.traced_inputs() as seen:
        G = dict(replay=(replay_equal(wd, os.path.join(SRC_D, cmp_), required_npz=REQUIRED_NPZ) if not rec["aborted"]
                         else dict(pass_=False, why=["aborted"])))
        if run == "N0" and not rec["aborted"]:
            G["ancestry"] = d3.quarter_gate(d3.bundle(wd), N_ROOT, A, L)
    rec.update(gate=dict(G, pass_=bool(all(x["pass_"] for x in G.values()))), outcome=("aborted" if rec["aborted"] else "ran"),
               power_end=d.power(), inputs=dg.digests_strict(seen), manifest_end=_exit(out, run, "Bpre"))
    _save(out, _key(run), rec)
    seal_run(out, run)
    log(f"  {run}: {rec['outcome']}; gate {rec['gate']['pass_']} {[(k_, x.get('why')) for k_, x in G.items() if not x['pass_']][:2]}; "
        f"{rec['wall_s']:.0f} s")


# ---- B (§6, §7, §11-6, §11-8) ---------------------------------------------------------------------------------------------------------------
def stage_B(out, deviation=None, log=print):
    """The executable guard first (W4b-3d §14-1); the package tests, the network and cases suites (temporary directories inside the archive,
    removed after their records); the source closure before and after; the manifest with the complete inventory (Bpre); then N32 and N0
    in children (30 min each). B passes when all of them pass."""
    import concurrent.futures as cf
    import subprocess
    import xml.etree.ElementTree as ET
    if _load(out, _key("B")) is not None or _load(out, _key("Bpre")) is not None:
        raise SystemExit("B exists (written once)")
    eg = d3.exe_gate()
    if not eg["pass_"]:
        raise SystemExit(f"B refuses before the suites: the executable is not found and hashed: {eg['why']} (set PARFLOW_DIR)")
    pw = d.power_gate(deviation, log)
    os.makedirs(out, exist_ok=True)
    t0 = time.perf_counter()
    _config()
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
                          skipped=[x for x, v_ in cases.items() if v_ == "skipped"], tail=p_.stdout.splitlines()[-3:], wall_s=time.perf_counter() - t0,
                          basetemp_removed=not os.path.exists(tmp))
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
        mf = build_manifest(src0)
        dirty = [x for x in b3.h._git("status", "--porcelain", "--", *[os.path.relpath(p_, REPO) for p_ in mf["source"]]).splitlines() if x.strip()]
        mf["dirty"] = dirty
        if dirty:
            mf["pass_"], mf["why"] = False, mf["why"] + [f"the source closure is not clean in git: {dirty[:5]}"]
    except Exception as e_:                                        # noqa: BLE001 -- recorded: B fails
        err = repr(e_)
    pre_ok = bool(tests_pass and frozen["pass_"] and mf and mf.get("pass_"))
    _save(out, _key("Bpre"), dict(prereg=PREREG, power=pw, provenance=prov, results=res, tests_pass=tests_pass, source_frozen=frozen, manifest=mf,
                                  manifest_error=err, exe_gate=eg, pass_=pre_ok))
    _seal_file(out, "seal_Bpre", [os.path.join(out, _key("Bpre") + ".json")])
    log(f"  Bpre: tests {tests_pass}; frozen {frozen['pass_']}; manifest {(mf or {}).get('pass_')} ({(mf or {}).get('n_source')} source, "
        f"{(mf or {}).get('n_comparators')} comparators); pass {pre_ok}")
    if not pre_ok:
        raise SystemExit("B failed before the native gates: nothing runs")
    gates = {}
    for run in N_RUNS:
        used = sum(float((((_load(out, _key(f"launch_{x}")) or {}).get("launch")) or {}).get("wall_s", 0.0)) for x in N_RUNS)
        _launch_child(out, run, "nchild", N_CAP_S, 2 * N_CAP_S, used, deviation, log)
        X = _load(out, _key(run)) or {}
        gates[run] = dict(outcome=X.get("outcome"), gate=(X.get("gate") or {}).get("pass_"), sha256=z._sha_file(os.path.join(out, _key(run) + ".json")),
                          seal=verify_run(out, run)["pass_"])
    n_ok = all(gates[r_]["gate"] is True and gates[r_]["seal"] for r_ in N_RUNS)
    rec = dict(prereg=PREREG, power=pw, power_end=d.power(), provenance=prov, results=res, tests_pass=tests_pass, source_frozen=frozen, manifest=mf,
               manifest_error=err, gates=gates, wall_s=time.perf_counter() - t0, all_pass=bool(pre_ok and n_ok))
    _save(out, _key("B"), rec)
    _seal_file(out, "seal_B", [os.path.join(out, _key(x) + ".json") for x in ("B", "Bpre")])
    log(f"  B: N gates {[(r_, gates[r_]['gate']) for r_ in N_RUNS]}; all pass {rec['all_pass']}")
    if not rec["all_pass"]:
        raise SystemExit("B failed: stage A does not run")


# ---- stage A: the runs and the meters (§3, §11-6, §11-7, §12-2) -----------------------------------------------------------------------------
def log_header_of(name, case, lv):
    if name in b3.A0_CHANGE:
        return dict(prereg=PREREG, arm=name, window="fo", contact_override=b3.G2R["contact_override"], change=f"G4 (W4b-3e): {b3.A0_CHANGE[name]}")
    return dict(prereg=PREREG, run=name, case=case, level=lv)


def stage_child(out, name, deviation=None, log=print):
    """One screen run under G4 (A0a on C_id's schedule) with its fresh matched control where registered; an evidenced model failure is a
    reading ('ran (infeasible)', located in the coupled run or its control), any other exception a crash; then W4b-3's readings, the budget
    activity, the continuations, the refinement events and the traced-input check; the record sealed with the run's directories."""
    if name not in RUNS:
        raise SystemExit(f"not a W4b-3e run: {name!r}")
    if _load(out, _key(name)) is not None:
        raise SystemExit(f"{name} exists (written once)")
    mv = order_check(out, name)
    pw = d.power_gate(deviation, log)
    case, lv = ARM_RUN[name]
    cs = b3.case_spec(case)
    kw = g4_a0a_kw() if name == "A0a" else g4_kw(case, lv)
    kw["log_header"] = log_header_of(name, case, lv)
    wd = os.path.join(out, name)
    rec = dict(prereg=PREREG, run=name, arm=name, case=case, level=lv, call=z.call_record((cs["cfg"], cs["kind"], cs["S_eff"], name), kw),
               ic=cs["ic"], t_end=kw.get("t_end"), power=pw, provenance=provenance(), manifest_check=mv, error=None, infeasible=None)
    saved = w.Coupler_stop_rule
    w.Coupler_stop_rule = d.disk_rule(saved, out)
    t0 = time.perf_counter()
    cpl = ctl = None
    try:
        if name in CONTROLLED:
            dd_ = w.pair(out, name, cs["cfg"], cs["kind"], cs["S_eff"], log, ic_of=((lambda _c: cs["ic"]) if cs["ic"] is not None else None), **kw)
            cpl, ctl = dd_["coupled"], dd_["control"]
        else:
            cpl, _res, _host = w.run_coupled(cs["cfg"], cs["kind"], cs["S_eff"], w.fresh(wd), log=log, ic=cs["ic"], **kw)
    except (RuntimeError, SystemExit) as err:
        cl = b3.classify_failure(err, wd)
        rec["failure_evidence"] = cl
        rec["failure_where"] = "control" if os.path.exists(os.path.join(wd, "coupled.npz")) else "coupled"
        if cl["kind"] != "infeasible" and not (rec["failure_where"] == "control" and b3.classify_failure(err, wd + "_ctl")["kind"] == "infeasible"):
            rec.update(outcome=f"error: {err!r}", error=repr(err), wall_s=time.perf_counter() - t0, power_end=d.power())
            _save(out, _key(name), rec)
            seal_run(out, name)
            raise
        rec["infeasible"] = f"{type(err).__name__}: {err}"
    except BaseException as err:                                   # noqa: BLE001 -- a crash: recorded, sealed, raised
        rec.update(outcome=f"error: {err!r}", error=repr(err), wall_s=time.perf_counter() - t0, power_end=d.power())
        _save(out, _key(name), rec)
        seal_run(out, name)
        raise
    finally:
        w.Coupler_stop_rule = saved
    rec["wall_s"] = time.perf_counter() - t0
    rec["native"] = n2.native_totals(wd)
    rec["stopped"] = (cpl or {}).get("stopped")
    if cpl is not None:
        rec.update(t_end_coupler=cpl["t_end_coupler"], t_end_host=cpl["t_end_host"], coupled=b3._scalars(cpl))
    if ctl is not None:
        rec["control"] = b3._scalars(ctl)
    seen = bb.run_readings(rec, wd, case, kw, log)
    sj = os.path.join(wd, "iterates.jsonl")
    if os.path.exists(sj):
        rec.update(budget=budget_activity(sj), continuations=continuations(sj), refine_events=refine_events(sj, os.path.join(wd, "coupled.npz")),
                   decisive=decisive_flags(sj))
    dig = dg.digests_strict(seen)
    try:
        tr = assert_traced(dig, (_load(out, _key("B")) or {}).get("manifest") or {}, out)
    except SystemExit as err:                                      # landed review finding 5: the reading refused, the stage stops
        rec.update(outcome=f"error: {err}", inputs=dig, power_end=d.power())
        _save(out, _key(name), rec)
        seal_run(out, name)
        raise
    rec.update(outcome=("ran" if cpl is not None else "ran (infeasible)"), power_end=d.power(), inputs=dig, traced=tr, manifest_end=_exit(out, name))
    _save(out, _key(name), rec)
    seal_run(out, name)
    log(f"  {name}: {rec['wall_s']:.0f} s; stopped {rec['stopped']}; infeasible {rec['infeasible']}; budget {(rec.get('budget') or {}).get('n')}; "
        f"refinements {(rec.get('refine_events') or {}).get('n')}")


def stage_run(out, name, deviation=None, log=print):
    """A run's parent: the order and the binding, fresh directories, the disk rule (50 GB at the launch; a refusal writes nothing), then
    the child under min(its cap, the allowance left)."""
    if name not in RUNS:
        raise SystemExit(f"not a W4b-3e run: {name!r}")
    order_check(out, name)
    if _load(out, _key(name)) is not None:
        raise SystemExit(f"{name} exists (written once)")
    for p_ in _seal_paths(out, name):
        if os.path.exists(p_):
            raise SystemExit(f"{p_} exists: a run directory is fresh")
    gb = d.free_gb(out)
    if gb < d.DISK_MIN_GB:
        nm = f"refusal_{name}_{time.strftime('%Y%m%dT%H%M%S')}"    # landed review finding 6: the refusal recorded and sealed, not the run
        _save(out, _key(nm), dict(prereg=PREREG, run=name, outcome="refused (disk)", free_gb=gb, min_gb=d.DISK_MIN_GB))
        _seal_file(out, f"seal_{nm}", [os.path.join(out, _key(nm) + ".json")])
        raise SystemExit(f"{name} refuses: {gb:.0f} GB free, fewer than {d.DISK_MIN_GB:.0f} GB")
    with _locked(out, name):
        _launch_child(out, name, "child", CAP_S[name], ALLOW_S, _used_s(out), deviation, log)
    X = _load(out, _key(name))
    if X is not None and not _crashed(X):                          # landed review finding 6: invalid evidence stops the chain
        sj = os.path.join(out, name, "iterates.jsonl")
        oc = outcome_class(X, sj if os.path.exists(sj) else None, X.get("t_end") or g4_kw(ARM_RUN[name][0])["t_end"])
        if not oc.get("valid"):
            raise SystemExit(f"{name}: invalid evidence ({oc.get('why') or oc.get('cls')}) -- Arik's call")


def _meter_na(out, name, why):
    """§12-2: a meter with nothing to read writes sealed 'not available' records."""
    _save(out, _key(f"M2_{name}"), dict(prereg=PREREG, arm=name, kind="M2", outcome="not available", why=why))
    _save(out, _key(f"link_{name}"), dict(prereg=PREREG, run=name, outcome="not available", why=why))
    _seal_file(out, f"seal_M2_{name}", [os.path.join(out, _key(x) + ".json") for x in (f"M2_{name}", f"link_{name}")])


def stage_M(out, name, deviation=None, log=print):
    """W4b-3 §11-5, §12-3 (as W4b-3b's stage_M): the M2 meter of an FO run (A0a, A0b, A4) and its per-piece link; a run without its archive
    gets sealed 'not available' records; the meter's deadline is W4b-3's, outside the allowance; the outputs sealed."""
    if name not in METERED:
        raise SystemExit(f"{name}: the M2 meter reads A0a, A0b and A4 only")
    jkey, lkey = _key(f"M2_{name}"), _key(f"link_{name}")
    for kk in (jkey, lkey):
        if _load(out, kk) is not None:
            raise SystemExit(f"{kk} exists (written once)")
    mv = order_check(out, f"M:{name}")
    md, wd = os.path.join(out, f"M2_{name}"), os.path.join(out, name)
    if not os.path.exists(os.path.join(wd, "coupled.npz")):
        _meter_na(out, name, "the run has no coupled.npz")
        log(f"  M2 {name}: not available")
        return
    if os.path.exists(md):
        raise SystemExit(f"{md} exists: fresh")
    pw = d.power_gate(deviation, log)
    _case, lv = ARM_RUN[name]
    ds = float(b3.M_DEADLINE_S[lv])
    rec = dict(prereg=PREREG, arm=name, kind="M2", power=pw, provenance=provenance(), deadline_s=ds, manifest_check=mv,
               rule="W4b-2u §8-7's no-solve terminal-step rule on every booked piece; the pieces aggregated per coupled chunk (W4b-2g §10-5)")
    zz = np.load(os.path.join(wd, "coupled.npz"), allow_pickle=True)
    t = np.asarray(zz["times"], float)
    rows = json.loads(str(zz["piece_rows"]))
    n_ = len(rows)
    t0 = time.perf_counter()
    with _locked(out, f"M2_{name}"):
        try:
            g_, reg = b3.meter_geom(ARM_RUN[name][0])
            with u._no_solve_patch():
                recs, meters, info = k.replay_set(out, f"M2_{name}", wd, rows, n_, 1.0, g_, reg, True, deadline=u._clock() + ds, clock=u._clock,
                                                  log=log, booked=True)
        except Exception as err:                                   # noqa: BLE001 -- recorded
            recs, meters, info = [], [], dict(deadline_hit=False, error=repr(err), n=n_, n_done=0)
    rec["no_solve"] = u._no_solve_check(wd, md, recs)
    pad = [None] * max(0, n_ - len(recs))
    per = [None if x.get("stalled") else x.get("resid_ss_meter") for x in recs] + pad
    cR = [None if x.get("stalled") else x.get("c_R") for x in recs] + pad
    allm = list(meters) + [None] * max(0, n_ - len(meters))
    pnpz = os.path.join(out, f"M2_{name}_pieces_meter.npz")
    u.q._save_meters(pnpz, allm)
    mnpz = os.path.join(out, f"M2_{name}_meter.npz")
    u.q._save_meters(mnpz, g.aggregate_meters_g(rows, allm, b3.G2R["drain_pieces"]))
    by, byc = {}, {}
    for r_, a_, c_ in zip(rows, per, cR):
        by.setdefault(int(r_["chunk"]), []).append(a_)
        byc.setdefault(int(r_["chunk"]), []).append(c_)
    rec.update(n_coupled=len(by), resid_ss_coupled=[None if any(x is None for x in by[c_]) else float(sum(by[c_])) for c_ in sorted(by)],
               c_R_coupled=[None if any(x is None for x in byc[c_]) else float(sum(byc[c_])) for c_ in sorted(byc)])
    try:
        rec.update(resid_ss_to=u.q._to_endpoints(t, rec["resid_ss_coupled"]), c_R_to=u.q._to_endpoints(t, rec["c_R_coupled"]))
    except Exception as err:                                       # noqa: BLE001
        rec.update(resid_ss_to=None, c_R_to=None, endpoints_error=repr(err))
    rec.update(chunks=recs, info=info, n=n_, metered=sum(1 for x in recs if not x.get("stalled")),
               stalled=[x["k"] for x in recs if x.get("stalled")] + list(range(len(recs), n_)), I1=u.q._gate_summary(recs, "I1"),
               I2=u.q._gate_summary(recs, "I2"), steps=int(sum(int(x.get("steps") or 0) for x in recs)),
               norms=k.norm_gate([x.get("norms") for x in recs] + pad), logs=bb.m2_logs(recs, n_), replay_wall_s=info.get("wall_s"),
               wall_s=time.perf_counter() - t0, cost_limited=bool(info.get("deadline_hit")), power_end=d.power(), manifest_end=_exit(out, f"M2 {name}"))
    _save(out, jkey, rec)
    m49recs = json.loads(str(zz["m49_pieces"])) if "m49_pieces" in zz.files else []
    _save(out, lkey, dict(prereg=PREREG, run=name, link=b3.piece_meter_link(m49recs, rows, pnpz, np.asarray(zz["seg_capture"], float)),
                          sink=b3.sink_report(pnpz, n_)))
    sl = c3.seal([md], extra=[os.path.join(out, _key(x) + ".json") for x in (f"M2_{name}", f"link_{name}")] + [pnpz, mnpz])
    _save(out, _key(f"seal_M2_{name}"), sl)
    log(f"  M2 {name}: {rec['metered']} / {n_}; I1 {rec['I1']['pass_']}; I2 {rec['I2']['pass_']}")


def stage_chainA(out, deviation=None, log=print):
    """Stage A in its registered order; a stage crash or refusal stops the chain (Arik's call); then SA and S."""
    for step in ORDER:
        if step.startswith("M:"):
            if _load(out, _key(f"M2_{step[2:]}")) is None:
                stage_M(out, step[2:], deviation=deviation, log=log)
        elif _load(out, _key(step)) is None:
            stage_run(out, step, deviation=deviation, log=log)
    if _load(out, _key("SA")) is None:
        stage_SA(out, log=log)
    if _load(out, _key("S")) is None:
        stage_S(out, log=log)


# ---- SA and S (§3, §5, §11-3, §11-4, §11-7, §12-2, §12-3) -----------------------------------------------------------------------------------
def a0a_reading_e(out):
    """W4b-3b's A0a reading with §11-1's projection: zero G3 and G4 activity, then W4b-3's repaired identity on the projected copy against
    G2; the link, the cap, the controls and the meter link on the run's own archive."""
    X = _load(out, _key("A0a"))
    wd = os.path.join(out, "A0a")
    if X is None or not os.path.exists(os.path.join(wd, "coupled.npz")):
        return dict(pass_=False, state="not read", outcome=(X or {}).get("outcome"))
    pj = project_a0a_e(wd, os.path.join(out, "A0a_projected"), X.get("call"))
    G2rec = json.load(open(os.path.join(g.OUT, "W4b2g_G2.json")))
    ident = b3.a0a_identity(pj["dst"], b3.G2_DIR, _load(out, _key("M2_A0a")), json.load(open(os.path.join(g.OUT, "W4b2g_M2_G2.json"))),
                            os.path.join(out, "M2_A0a_meter.npz"), os.path.join(g.OUT, "M2_G2_meter.npz"), repaired=True,
                            **b3._native_inventory(X, G2rec))
    zz = np.load(os.path.join(wd, "coupled.npz"), allow_pickle=True)
    sp, net, ss, _info = b3._constructed("FOw")
    area = float(sp["cfg"].dx * sp["cfg"].dy)
    recs = json.loads(str(zz["m49_pieces"]))
    ret = sorted((r_ for r_ in json.load(open(os.path.join(wd, "iterates.json")))["records"] if r_.get("retained")), key=lambda r_: int(r_["k"]))
    link = b3.m49_link(recs, np.asarray(zz["seg_capture"], float), ss, [s_.sid for s_ in net.segments], area)
    cap = b3.cap_check(recs, [r_["accepted"] for r_ in ret], np.asarray(zz["V_seg"], float), np.asarray(zz["times"], float), net, ss, area)
    ctrl = b3.controls_audit(wd)
    mlink = (_load(out, _key("link_A0a")) or {}).get("link") or dict(pass_=False, why=["no meter link record"])
    ok = bool(pj["activity"]["pass_"] and ident["pass_"] and link["pass_"] and cap["pass_"] and ctrl["pass_"] and mlink.get("pass_"))
    return dict(pass_=ok, state=("pass" if ok else "fail"), activity=pj["activity"], identity=ident, link=link, cap=cap, controls=ctrl, meter_link=mlink)


def a0b_reading_e(out):
    """W4b-3b's A0b reading on G4's A0b (its own-schedule acceptance, the frozen 1,640 keys and W4b-3's thresholds) with §11-1's activity
    gate: any budget activity fails A0b."""
    X = _load(out, _key("A0b"))
    wd = os.path.join(out, "A0b")
    if X is None or not os.path.exists(os.path.join(wd, "coupled.npz")):
        return dict(pass_=False, state="not read", outcome=(X or {}).get("outcome"))
    Xa, items = b3.obs_items(out, "A0b", _key("A0b"), _key("M2_A0b"), os.path.join(out, "M2_A0b_meter.npz"))
    PG, PD = g.part_g2(g.OUT, "G2")["P"]["items"], d.part_d(g.SRC_D, "D160")["P"]["items"]
    pop = b3.obs_population(PG, "G2", PD, "D160")
    frozen = ((json.load(open(os.path.join(bb.SRC3, "W4b3_B.json"))).get("readings") or {}).get("a0b_reader") or {}).get("pop_sha")
    pop_ok = bool(len(pop) == b3.A0B_N and b3.pop_sha(pop) == frozen)
    rd = b3.a0b_reading(b3.obs_distance(items, "A0b", PG, "G2", pop), b3.obs_distance(items, "A0b", PD, "D160", pop))
    zz = np.load(os.path.join(wd, "coupled.npz"), allow_pickle=True)
    sp, net, ss, _info = b3._constructed("FOw")
    recs = json.loads(str(zz["m49_pieces"]))
    pc = g.piece_checks(json.loads(str(zz["rows"])), json.loads(str(zz["piece_rows"])), b3.G2R["drain_pieces"], b3.G2R["drain_mode"], recs)
    link = b3.m49_link(recs, np.asarray(zz["seg_capture"], float), ss, [s_.sid for s_ in net.segments], float(sp["cfg"].dx * sp["cfg"].dy))
    mlink = (_load(out, _key("link_A0b")) or {}).get("link") or dict(pass_=False, why=["no meter link record"])
    act = budget_activity(os.path.join(wd, "iterates.jsonl"))
    gates = dict(accepted=bool(Xa.get("accepted")), A5=bool(((Xa.get("A") or {}).get("A5") or {}).get("pass_")), piece_checks=pc["pass_"],
                 link=link["pass_"], meter_link=bool(mlink.get("pass_")), population=pop_ok, no_budget_activity=act["n"] == 0)
    ok = bool(rd["pass_"] and all(gates.values()))
    return dict(pass_=ok, state=("pass" if ok else "fail"), reading=rd, gates=gates, budget=act, activity=bb._activity(wd),
                schedule=b3.schedule_diff(np.asarray(zz["times"], float), b3.cid_schedule()))


def _a0_state(X):
    return None if X is None or X.get("state") == "not read" else ("pass" if X.get("pass_") else "fail")


def arm_reading(out, name):
    """§11-3, §12-2: an arm's class, its validity (its seal, its traced inputs, a consistent flag record) and, for a valid complete run with
    its control, the screen S1-S5 ('pass' / 'fail'; 'not available' without the control or, for A4, the meter link)."""
    X = _load(out, _key(name))
    wd = os.path.join(out, name)
    sj = os.path.join(wd, "iterates.jsonl")
    t_end = (X or {}).get("t_end") or g4_kw(ARM_RUN[name][0])["t_end"]
    oc = outcome_class(X, sj if os.path.exists(sj) else None, t_end)
    seal_ok = verify_run(out, name)["pass_"] if X is not None else False
    traced_ok = bool(((X or {}).get("traced") or {}).get("pass_", True))
    out_ = dict(oc, valid=bool(oc.get("valid") and seal_ok and traced_ok), seal=seal_ok, traced=traced_ok, screen=None)
    if out_["cls"] == "complete" and out_["valid"]:
        ctl = wd + "_ctl" if name in CONTROLLED else None
        if ctl is not None and not os.path.exists(os.path.join(ctl, "control.npz")):
            out_.update(cls="not available", why="no control")
            return out_, None
        ev = b3.run_evidence(wd, ARM_RUN[name][0], X, ctl_dir=ctl)
        if name in METERED and "m49" in ev:
            lk = (_load(out, _key(f"link_{name}")) or {}).get("link")
            if lk is None:
                out_.update(cls="not available", why="no meter link")
                return out_, None
            ev["m49"] = dict(ev["m49"], meter_link=lk, pass_=bool(ev["m49"].get("pass_") and lk.get("pass_")))
        scr = b3.screen(ev, rc=(b3.case_spec(ARM_RUN[name][0])["kind"] == "rc"))
        out_["screen"] = "pass" if b3._screen_ok(scr) else "fail"
        return out_, scr
    return out_, None


def p5_inputs(out):
    """§11-4, §12-3: A2's refinement events over its run (covered when complete), A3's before the boundary (covered past it)."""
    res = {}
    for arm in ("A2", "A3"):
        sj = os.path.join(out, arm, "iterates.jsonl")
        if not os.path.exists(sj) or not verify_run(out, arm)["pass_"]:
            res[arm] = dict(valid=False, n=0, covered=False)
            continue
        R = refine_events(sj, os.path.join(out, arm, "coupled.npz"))
        X = _load(out, _key(arm)) or {}
        t_end = X.get("t_end") or g4_kw(ARM_RUN[arm][0])["t_end"]
        if arm == "A2":
            n, cov = R["n"], _reached(sj, t_end)
        else:
            com = [a_["commit"] for a_ in _attempts(sj).values() if a_["commit"] is not None]
            n = count_before(R, BOUNDARY_UNITS)
            cov = bool(com and max(_units(c_.get("t_end", 0.0)) for c_ in com) >= BOUNDARY_UNITS)
        res[arm] = dict(valid=bool(R["valid"]), n=n, covered=cov, events_total=R["n"], reconciled=R["reconciled"], why=R["why"])
    return res


def stage_SA(out, log=print):
    """Stage A's reading, written once and sealed: A0, the screens, the outcome classes and validity, the references, the proceed table
    (eligibility for a later package), the continuations, the refinement events, P1-P5."""
    if _load(out, _key("SA")) is not None:
        raise SystemExit("SA exists (written once)")
    for step in ORDER:
        if not _step_done(out, step):
            raise SystemExit(f"SA refuses: {step} has not run")
        if not _step_seal(out, step)["pass_"]:
            raise SystemExit(f"SA refuses: {step}'s seal does not verify")
    mv = require_B(out, "SA")
    t0 = time.perf_counter()
    with b3.traced_inputs() as seen:
        A0a, A0b = a0a_reading_e(out), a0b_reading_e(out)
        arms, screens = {}, {}
        for a_ in ("A3", "A4", "A2", "A1"):
            arms[a_], screens[a_] = arm_reading(out, a_)
        refs = bb.reused_refs()
        A0 = dict(pass_=bool(A0a.get("pass_") and A0b.get("pass_")))
        table = b3.sa_table(A0, sa_screens(arms, screens), refs)
        p5 = p5_inputs(out)
        report = {a_: dict(budget=(_load(out, _key(a_)) or {}).get("budget"), continuations=(_load(out, _key(a_)) or {}).get("continuations"),
                           refine_events=(_load(out, _key(a_)) or {}).get("refine_events"), activity=bb._activity(os.path.join(out, a_))) for a_ in RUNS}
        P = dict(P1=score("P1", dict(A0a=_a0_state(A0a), A0b=_a0_state(A0b))), P2=score("P2", dict(A3=arms["A3"])),
                 P3=score("P3", dict(A4=arms["A4"], A2=arms["A2"])), P4=score("P4", dict(A1=arms["A1"])), P5=score("P5", p5))
    dig = dg.digests_strict(seen)
    tc = assert_traced(dig, (_load(out, _key("B")) or {}).get("manifest") or {}, out)
    me = _exit(out, "SA")
    rec = dict(prereg=PREREG, table=table, A0a=A0a, A0b=A0b, arms=arms, screens=screens, references=refs, p5=p5, report=report, predictions=P,
               traced=tc, manifest_check=mv, manifest_end=me, inputs=dig, wall_s=time.perf_counter() - t0)
    _save(out, _key("SA"), b3._skeys(rec))
    _seal_file(out, "seal_SA", [os.path.join(out, _key("SA") + ".json")])
    log(f"  SA: A0 {A0}; classes {[(a_, x['cls'], x['valid'], x['screen']) for a_, x in arms.items()]}; " + "; ".join(f"{kk} {x}" for kk, x in P.items()))


def stage_S(out, log=print):
    """The scorer, written once: this package's P1-P5 only, from SA's sealed record."""
    if _load(out, _key("S")) is not None:
        raise SystemExit("S exists (written once)")
    if not _verify(out, "seal_SA")["pass_"]:
        raise SystemExit("S refuses: SA's record does not verify")
    mv = require_B(out, "S")
    SA = _load(out, _key("SA"))
    P = {kk: SA["predictions"][kk] for kk in ("P1", "P2", "P3", "P4", "P5")}
    _save(out, _key("S"), dict(prereg=PREREG, predictions=P, sa_sha256=z._sha_file(os.path.join(out, _key("SA") + ".json")), manifest_check=mv,
                               manifest_end=_exit(out, "S")))
    _seal_file(out, "seal_S", [os.path.join(out, _key("S") + ".json")])
    log("  S: " + "; ".join(f"{kk} {x}" for kk, x in P.items()))


def stage_SAfix(out, log=print):
    """Codex's landed review, findings 1, 2 and 8 (post hoc, after the record): the proceed table recomputed from SA's sealed classes and
    screens with valid demonstrated failures as failing screens; A3's drywell report per continued or flagged attempt; every booked flag's
    residuals at its end and its eighth evaluation. Written once beside the sealed SA (which stays as it is) and sealed."""
    if _load(out, _key("SA_correction")) is not None:
        raise SystemExit("SA_correction exists (written once)")
    if not _verify(out, "seal_SA")["pass_"]:
        raise SystemExit("SA_correction refuses: SA does not verify")
    SA = _load(out, _key("SA"))
    for a_ in ("A3", "A1"):
        if not verify_run(out, a_)["pass_"]:
            raise SystemExit(f"SA_correction refuses: {a_}'s seal does not verify")
    A0 = dict(pass_=bool((SA.get("A0a") or {}).get("pass_") and (SA.get("A0b") or {}).get("pass_")))
    table = b3.sa_table(A0, sa_screens(SA["arms"], SA.get("screens") or {}), SA.get("references") or {})
    vmax = d3.construction("rc_clay_dry")[2]
    fl = {a_: flag_residuals(os.path.join(out, a_, "iterates.jsonl")) for a_ in ("A3", "A1")}
    rec = dict(prereg=PREREG, kind="post hoc correction (Codex's landed review, findings 1, 2 and 8)",
               sa_sha256=z._sha_file(os.path.join(out, _key("SA") + ".json")), table_sealed=SA.get("table"), table=table,
               drywell_A3=drywell_report(os.path.join(out, "A3", "iterates.jsonl"), vmax), flags=fl, provenance=provenance())
    _save(out, _key("SA_correction"), rec)
    _seal_file(out, "seal_SA_correction", [os.path.join(out, _key("SA_correction") + ".json")])
    log(f"  SA correction: V8 {table['V8']['outcome']} {table['V8']['failing']}; V4 {table['V4']['outcome']} {table['V4']['failing']}")


STAGES = dict(B=stage_B, nchild=stage_nchild, run=stage_run, child=stage_child, M=stage_M, chainA=stage_chainA, SA=stage_SA, S=stage_S,
              SAfix=stage_SAfix)


def main():
    ap = argparse.ArgumentParser(description="W4b-3e: a larger coupled budget under G3 (G4), then W4b-3's screen (prereg " + PREREG + ")")
    ap.add_argument("--stage", required=True, choices=sorted(STAGES))
    ap.add_argument("--run", default=None)
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--battery-deviation", default=None)
    a_ = ap.parse_args()
    log = lambda m_: print(m_, flush=True)                          # noqa: E731
    if a_.stage in ("nchild", "run", "child", "M"):
        if not a_.run:
            raise SystemExit(f"--stage {a_.stage} needs --run")
        return STAGES[a_.stage](a_.out, a_.run, deviation=a_.battery_deviation, log=log)
    if a_.stage in ("B", "chainA"):
        return STAGES[a_.stage](a_.out, deviation=a_.battery_deviation, log=log)
    return STAGES[a_.stage](a_.out, log=log)


if __name__ == "__main__":
    main()
