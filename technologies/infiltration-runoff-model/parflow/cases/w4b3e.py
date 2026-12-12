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
    """§12-2: every booked flagged commit joined to its accept (same k and attempt, flagged) and its accepted evaluation, with a finite
    R = max(r, E / 1e-7 m^3) > 1; a flagged commit without that evidence, or with R <= 1, is a contradiction. Every commit is inspected."""
    A = _attempts(path)
    flags, bad, n = [], [], 0
    for a_ in sorted(A.values(), key=lambda a_: (a_["k"], a_["attempt"])):
        c_ = a_["commit"]
        if c_ is None:
            continue
        n += 1
        if not c_.get("flagged"):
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
        item = dict(k=a_["k"], attempt=a_["attempt"], attempt_id=a_["attempt_id"], depth=a_["depth"], t=c_.get("t"), t_end=c_.get("t_end"))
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
        return dict(cls=("not available" if rec.get("failure_where") == "control" else "model failure"), valid=True, decisive=D)
    if o == "ran":
        st = str(rec.get("stopped") or "")
        if st.startswith("disk") or st == "wall_cap":
            return dict(cls="censored", valid=True, decisive=D)
        if st == "flagged":
            return dict(cls="invalid", valid=False, decisive=D, why="stopped on flags without a decisive flag")
        if stream and _reached(stream, t_end):
            return dict(cls="complete", valid=True, decisive=D)
        return dict(cls="censored", valid=True, decisive=D, why="the end not reached")
    return dict(cls="crash", valid=True)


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


def replay_equal(new, old):
    """§11-2, §12-1: a replay against its comparator, object by object -- the file inventory; the stream's events (the header's created,
    caller identifiers and src_dir exempt); every array and entry of coupled.npz (the ledger's wall_s exempt; the refinement exports must
    be absent under the flag policy); the checkpoints; the logs without their run-name, wall-clock and MFLOPS lines; the metadata without
    absolute directory prefixes; every other file byte for byte."""
    fn, fo = _files(new), _files(old)
    why = []
    if fn != fo:
        why.append(f"files: only the replay {sorted(fn - fo)[:5]}, only the comparator {sorted(fo - fn)[:5]}")
    for rel in sorted(fn & fo):
        a, b = os.path.join(new, rel), os.path.join(old, rel)
        if rel == "iterates.jsonl":
            why += [f"stream: {x}" for x in _stream_equal(a, b)]
        elif rel == "coupled.npz":
            why += [f"coupled.npz: {x}" for x in _npz_equal(a, b)]
        elif rel.startswith("checkpoints" + os.sep) and rel.endswith(".npz"):
            if dg._canon(dg.dd.load_ck(a)) != dg._canon(dg.dd.load_ck(b)):
                why.append(f"{rel} differs")
        elif rel.endswith(".out.log"):
            la = [x for x in _text(a).splitlines() if not _LOG_EXEMPT.search(x)]
            lb = [x for x in _text(b).splitlines() if not _LOG_EXEMPT.search(x)]
            if la != lb:
                why.append(f"{rel} differs")
        elif rel.endswith(".pfmetadata"):
            if _ABS.sub(r'"\2"', _text(a)) != _ABS.sub(r'"\2"', _text(b)):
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


def inventory_check(paths):
    """A mandatory input that does not exist fails (no existing-files-only glob)."""
    missing = sorted(p_ for p_ in paths if not os.path.isfile(p_))
    return dict(pass_=not missing, missing=missing[:20], n=len(paths))


def traced_check(traced, inventory, out, sources):
    """§12-4: every external input a stage traced belongs to the inventory (its own archive and the source closure apart)."""
    inv = {os.path.realpath(p_) for p_ in inventory} | {os.path.realpath(p_) for p_ in sources}
    ro = os.path.realpath(out) + os.sep
    bad = sorted(p_ for p_ in traced if not os.path.realpath(p_).startswith(ro) and os.path.realpath(p_) not in inv)
    return dict(pass_=not bad, untracked=bad[:20], n=len(traced))


# ==== Part 3 -- records, seals, the binding, the order, the stages, the CLI ==================================================================
TESTS = ("tests/test_w4b3e.py", "tests/test_w4b3e_coupler.py")
RUN_PATH = ("parflow/cases/w4b3e.py",)
_save, _load = dg._save, dg._load


def _key(x):
    return f"W4b3e_{x}"


def _seal_paths(out, run):
    return [os.path.join(out, run), os.path.join(out, run + "_ctl")]


def seal_run(out, run, extra=()):
    """§11-8: a run's directory, its control's directory, its record (and any named extra files) sealed once."""
    sl = c3.seal(_seal_paths(out, run), extra=[os.path.join(out, _key(run) + ".json")] + list(extra))
    _save(out, _key(f"seal_{run}"), sl)
    return sl


def verify_run(out, run):
    sl = _load(out, _key(f"seal_{run}"))
    return c3.seal_verify(sl) if sl else dict(pass_=False, why=["no seal"], n=0)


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
    ic = inventory_check(inv)
    eg = d3.exe_gate()
    libs = d.exe_libs()
    why = ([] if eg["pass_"] else [f"the executable: {eg['why']}"]) + ([] if ic["pass_"] else [f"inventory missing {ic['missing'][:3]}"])
    present = [p_ for p_ in inv if os.path.isfile(p_)]
    return dict(pass_=not why, why=why, source=dict(source_hashes), comparators=z.hash_files(present), inventory_missing=ic["missing"],
                exe=dict(ref=z.exe_now()), exe_libs=libs, config=dict(sha256=_config_sha()), n_source=len(source_hashes), n_comparators=len(present))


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
    B = _load(out, _key(key))
    if B is None or not (B.get("all_pass") if key == "B" else B.get("pass_")):
        raise SystemExit(f"{stage} refuses: {key} has not passed")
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
    if _load(out, _key(name)) is None:
        why = "terminated at its deadline" if res.get("killed") else f"the child exited {res.get('rc')} without a record"
        _save(out, _key(name), dict(prereg=PREREG, run=name, outcome=("censored (deadline)" if res.get("killed") else f"error: {why}"), launch=res))
        seal_run(out, name)
        if not res.get("killed"):
            raise SystemExit(f"{name}: {why} -- a stage crash, Arik's call")
    elif _load(out, _key(f"seal_{name}")) is None:
        seal_run(out, name)
    return res
