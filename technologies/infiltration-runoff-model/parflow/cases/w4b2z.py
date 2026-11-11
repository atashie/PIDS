#!/usr/bin/env python3
"""W4b-2z (docs/plans/2026-11-09-W4b-2z-joint-confirmation-prereg.md, amended §9): K', the joint confirmation of the candidate H32' with
M41' unchanged, and K'' only after a V-gated pass.
    Kp    K':  W4b-2k's run record for H32' with radial 1/256, host rnd(dK/64) and 80 network substeps together, x0.001 kept; cap 240 min
    Kpp   K'': K''s record with host_tol_factor 0.0001 (ResidualTol 1e-10), nothing else; only after E reads K' - H32' "pass"

    B        the six test files; then the manifest (§9-10): the import closure, stage A, the comparators, the executable -> W4b2z_B.json
    Kp       the call checked against H32''s frozen baseline and the allowlist (§9-2), then the coupled run           -> W4b2z_Kp.json
    M        H1's meter on a run's booked chunks under a 15-min deadline (W4b-2k's replay loop; --arm Kp or Kpp)    -> W4b2z_M_<arm>.json
    E        K''s D, acceptance and V; K' - H32' at b/3 with V on both; the clock in four parts; the rain-off follow-through; the
             descriptive comparisons; K'''s eligibility                                                               -> W4b2z_E.json
    Kpp      as Kp, after E's gated "pass"                                                                            -> W4b2z_Kpp.json
    EK       K'''s D, acceptance and V; tolK = K'' - K' with V on both; K'''s clock against K''s                     -> W4b2z_EK.json
    summary  the predictions clause by clause (§9-8), the decision row with its qualifiers (§9-9), the manifest re-read -> W4b2z_gates.json

W4b-2k's construction, gates, readers, screen, window reader and meter loop, W4b-2m's tolerance pattern and W4b-2y's clock model and
input binding are reused by import, unchanged. Read only: ~/parflow-runs/w4b2k/, w4b2m/, w4b2y/W4b2y_A.json and, through the readers,
w4b2h/, w4b2j/, w4b2i/, w4b2v/, w4b2q/, w4b2s/. Every run and meter directory is fresh; a JSON once written is not rewritten.
`pmset -g batt` is read at the start and end of B, Kp, M and Kpp; a battery launch needs --battery-deviation naming a W4b-2z §8 entry.

    PARFLOW_DIR=~/parflow/install caffeinate -s -i .venv/bin/python parflow/cases/w4b2z.py --stage Kp --out ~/parflow-runs/w4b2z
"""
import argparse
import builtins
import concurrent.futures as cf
import contextlib
import copy
import dataclasses
import functools
import glob
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from collections import Counter

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "network")))

import pf_logs                                                     # noqa: E402
import w4b2q as q                                                  # noqa: E402
import w4b2r as r                                                  # noqa: E402
import w4b2i as i                                                  # noqa: E402
import w4b2j as j                                                  # noqa: E402
import w4b2h as h                                                  # noqa: E402
import w4b2k as k                                                  # noqa: E402
import w4b2m as m                                                  # noqa: E402
import w4b2y as y                                                  # noqa: E402
import w4b1f_loam as fl                                            # noqa: E402
from pids_network.sidecar import parflow_host as ph                # noqa: E402

PREREG = "docs/plans/2026-11-09-W4b-2z-joint-confirmation-prereg.md"
OUT = os.path.expanduser("~/parflow-runs/w4b2z")
RUNS_ROOT = os.path.realpath(os.path.expanduser("~/parflow-runs"))
SRC_K, SRC_M, SRC_Y = k.OUT, m.OUT, y.OUT
A_PATH = os.path.join(SRC_Y, "W4b2y_A.json")
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
T_B = k.T_B
ENDPOINTS = [str(e) for e in k.ENDPOINTS]
E29 = "0.29164999999999996"                                         # §3.7: host''s 37 exceedances
LATER = (E29, "0.333316", "0.374982")                               # §3.5: the later coupled response
KP, KPP, TWIN = "Kp", "Kpp", "H32p"
RUNS = (KP, KPP)
NAME = dict(Kp="K′", Kpp="K″", H32p="H32′")
FRAC = 64                                                           # the host cap rnd(dK/64)
SETTINGS = dict(Kp=dict(submodel_dt_frac=1.0 / 256, host_max_step_frac=1.0 / 64, network_substeps=80, host_tol_factor=0.001),
                Kpp=dict(submodel_dt_frac=1.0 / 256, host_max_step_frac=1.0 / 64, network_substeps=80, host_tol_factor=0.0001))
TWIN_SUBSTEPS = 40
CAP_MIN = 240
CHANGE = dict(Kp="H32' with radial 1/256, host rnd(dK/64) and 80 network substeps together (x0.001 kept, M41' unchanged)",
              Kpp="K' with host_tol_factor 0.0001 (ResidualTol 1e-10) in place of 0.001")
REF = dict(Kp=TWIN, Kpp=KP)                                         # each run's reference
H32P_CALL_SHA = "966ca00bbb80ee1fd09809bf16f98f1beb31accb5754266bdfb029beeb85e544"   # §9-2: H32''s run_coupled call, canonical form
ALLOWED_REC = dict(Kp=("prereg", "tag", "arm", "change", "base", "cap_min", "submodel_dt_frac", "host_max_step_frac", "network_substeps"),
                   Kpp=("tag", "arm", "change", "host_tol_factor"))
ALLOWED_CALL = dict(Kp={"args.3": "Kp", "kw.wall_cap_s": CAP_MIN * 60.0, "kw.submodel_dt_frac": 1.0 / 256, "kw.host_max_step_frac": 1.0 / 64,
                        "kw.network_substeps": 80, "kw.log_header.prereg": PREREG, "kw.log_header.arm": "Kp", "kw.log_header.change": CHANGE["Kp"]},
                    Kpp={"args.3": "Kpp", "kw.host_tol_factor": 0.0001, "kw.log_header.arm": "Kpp", "kw.log_header.change": CHANGE["Kpp"]})
CHAIN_KEY = "R0 /64"
DETAIL_CHUNKS = (73, 74)
DENSE_CHUNKS = (73, 74, 75)                                         # §3.5: 0.249984 -> 0.291650 d
FAR_K, N_SEG, N_BAND = 75, 19, 4
TIME_TOL_D = 1e-12
B_TOTAL_L, B_ROW8_L = 2.0 / 9.0, 1.0 / 90.0                          # §9-6: the V_F b at 0.29165 d (total, row 8), L
STEPS_A, SEEDS_A = 5251, {73: 16, 74: 38}                           # F3 (P3)
NNI_BAND, ONE_MAX, RESID_MAX_L, TOLK_MAX_B = (8000, 12500), 0.10, 0.05, 0.05
M_DEADLINE_S = k.M_DEADLINE_S
LITRE = k.LITRE
N_CHUNKS = k.N_CHUNKS
IS, MS, MN, TOLK = "TimeStep.InitialStep", "TimeStep.MaxStep", "TimeStep.MinStep", k.TOLK
EVAP = ("Solver.EvapTrans.FileName", "Solver.EvapTransFile", "Solver.PrintEvapTransSum")   # present only when the evaluation has a source
IC_FILE, MAXFAIL = "Geom.domain.ICPressure.FileName", "Solver.MaxConvergenceFailures"
DYNAMIC = (IS, MS, MN, TOLK, IC_FILE, MAXFAIL) + EVAP                      # review 2026-11-11 §2: each checked by its own rule
COMPLETE_ROWS = (("pass", "pass"), ("pass", "exceeds"), ("exceeds", None))   # review 2026-11-11 §6
EXE_KEYS = ("parflow", "parflow_sha256", "python", "numpy", "pftools")
STAGE_JSON = dict(B="W4b2z_B", Kp="W4b2z_Kp", E="W4b2z_E", Kpp="W4b2z_Kpp", EK="W4b2z_EK", summary="W4b2z_gates", B2="W4b2z_B2", E2="W4b2z_E2")
B_KEY, AMEND_E = "B2", "E2"                                       # §8-2: every stage after B2 binds to B2; the second run follows E2
POST_HOC = ("§8-2: D's key-set rule corrected after E (each deck against the reference's booked deck at the same chunk); a post hoc "
            "reading beside the registered E, after a post-failure amendment")
RUN_PATH = y.RUN_PATH + ("parflow/cases/w4b2y.py", "parflow/cases/w4b2z.py")
TESTS = ("tests/test_w4b2z.py", "tests/test_w4b2y.py", "tests/test_w4b2m.py", "tests/test_w4b2k.py", "tests/test_w4b2h.py", "tests/test_w4b2j.py")
REGISTERED_AT = "957e87a"                                           # the registration; the amendment 3d272bd


def _m_key(arm):
    return f"W4b2z_M_{arm}"


def _clock():
    return time.perf_counter()


def _finite(v):
    try:
        return v is not None and bool(np.isfinite(float(v)))
    except (TypeError, ValueError):
        return False


# ==== §9-2 the records, the call and the frozen baseline =====================================================================================
def _arm_record(arm):
    """K' (K''): H32''s record with the registered numerical fields, its names, this prereg and the 240-min cap."""
    rec = k._arm_record(TWIN)
    base = dict(prereg=k.PREREG, run=TWIN, host_tol_factor=rec["host_tol_factor"])
    rec.update(prereg=PREREG, tag=arm, arm=arm, change=CHANGE[arm], cap_min=CAP_MIN, base=base, **SETTINGS[arm])
    return rec


@contextlib.contextmanager
def _as_j(arm, rec):
    """W4b-2j's _arm_run with this run's record, prereg and change (k._as_j reads k.CHANGE and k.PREREG: it takes no new labels)."""
    saved = (j._arm_record, j.PREREG, j.CHANGE)
    j._arm_record = lambda _a: copy.deepcopy(rec)
    j.PREREG = PREREG
    j.CHANGE = dict(saved[2], **{arm: CHANGE[arm]})
    try:
        yield
    finally:
        j._arm_record, j.PREREG, j.CHANGE = saved


def _arm_run(out, arm, log=print):
    rec = _arm_record(arm)
    with _as_j(arm, rec):
        return j._arm_run(out, arm, log)


def canon(x):
    """A value's canonical JSON form: dataclasses by field, tuples as lists, numpy scalars and arrays as Python values, callables by name."""
    if dataclasses.is_dataclass(x) and not isinstance(x, type):
        return {"__dataclass__": type(x).__name__, **{f_.name: canon(getattr(x, f_.name)) for f_ in dataclasses.fields(x)}}
    if isinstance(x, dict):
        return {str(kk): canon(v_) for kk, v_ in x.items()}
    if isinstance(x, (list, tuple)):
        return [canon(v_) for v_ in x]
    if isinstance(x, np.ndarray):
        return {"__ndarray__": str(x.dtype), "shape": list(x.shape), "data": canon(x.tolist())}
    if isinstance(x, np.bool_):
        return bool(x)
    if isinstance(x, np.integer):
        return int(x)
    if isinstance(x, np.floating):
        return float(x)
    if x is None or isinstance(x, (bool, int, float, str)):
        return x
    if callable(x):
        return {"__callable__": getattr(x, "__qualname__", repr(x))}
    return {"__repr__": repr(x)}


def _cj(x):
    return json.dumps(canon(x), sort_keys=True)


def call_record(a, kw):
    """run_coupled's arguments: the run directory by its name, the log callable left out."""
    args = [canon(x) for x in a]
    if len(a) > 3:
        args[3] = os.path.basename(str(a[3]))
    return dict(args=args, kw={kk: canon(v_) for kk, v_ in kw.items() if kk != "log"})


def call_sha(call):
    return hashlib.sha256(json.dumps(call, sort_keys=True).encode()).hexdigest()


def _flat(x, path, out):
    if isinstance(x, dict):
        for kk in x:
            _flat(x[kk], f"{path}.{kk}", out)
    else:
        out[path] = json.dumps(x, sort_keys=True)
    return out


def _flat_call(call):
    out = {}
    for n_, v_ in enumerate((call or {}).get("args") or []):
        _flat(v_, f"args.{n_}", out)
    _flat((call or {}).get("kw") or {}, "kw", out)
    return out


def call_diff(a, b):
    """The paths at which two call records differ (dicts by key, lists whole)."""
    fa, fb = _flat_call(a), _flat_call(b)
    return sorted(p_ for p_ in set(fa) | set(fb) if fa.get(p_, "<absent>") != fb.get(p_, "<absent>"))


def record_vs_archive(rec, arch):
    """§9-2: H32''s record from the current constructor against its archived run record, field by field."""
    arch = arch or {}
    missing = sorted(kk for kk in rec if kk not in arch)
    differ = sorted(kk for kk in rec if kk in arch and _cj(rec[kk]) != _cj(arch[kk]))
    return dict(pass_=not missing and not differ, missing=missing, differ=differ)


def record_diff(a, b):
    return sorted(kk for kk in set(a) | set(b) if _cj(a.get(kk)) != _cj(b.get(kk)))


def call_gate(arm, calls, recs, arch):
    """§9-2: H32''s record equals its archive and its call its frozen sha; the run's record and call differ from its reference's only on
    the allowlist, with the registered values (K'': also K''s own gate)."""
    why = []
    ra = record_vs_archive(recs[TWIN], arch)
    if not ra["pass_"]:
        why.append(f"H32''s record differs from its archived record in {ra['differ'] + ra['missing']}")
    sha = call_sha(calls[TWIN])
    if sha != H32P_CALL_SHA:
        why.append(f"H32''s call differs from its frozen baseline (sha {sha[:12]})")
    ref = REF[arm]
    rd = record_diff(recs[arm], recs[ref])
    bad = [x for x in rd if x not in ALLOWED_REC[arm]]
    if bad:
        why.append(f"{arm}'s record differs from {ref}'s outside the allowlist: {bad}")
    for kk, v_ in SETTINGS[arm].items():
        if recs[arm].get(kk) != v_:
            why.append(f"{arm}'s record has {kk} {recs[arm].get(kk)!r}, not {v_!r}")
    if recs[arm].get("cap_min") != CAP_MIN:
        why.append(f"{arm}'s cap_min {recs[arm].get('cap_min')!r}, not {CAP_MIN}")
    cd = call_diff(calls[ref], calls[arm])
    badc = [p_ for p_ in cd if p_ not in ALLOWED_CALL[arm]]
    if badc:
        why.append(f"{arm}'s call differs from {ref}'s outside the allowlist: {badc}")
    fl_ = _flat_call(calls[arm])
    for p_, v_ in ALLOWED_CALL[arm].items():
        if fl_.get(p_) != json.dumps(canon(v_), sort_keys=True):
            why.append(f"{arm}'s {p_} is {fl_.get(p_)}, not {v_!r}")
    if arm == KPP:
        why += [f"K': {x}" for x in call_gate(KP, calls, recs, arch)["why"]]
    return dict(pass_=not why, why=why, sha=sha, diff=cd, rec_diff=rd, archive=ra)


class Captured(Exception):
    """The dry call is recorded (not a RuntimeError or SystemExit: W4b-2j's _arm_run catches those)."""


class CallRefused(Exception):
    """§9-2: the actual run_coupled call differs from the checked call; raised past _arm_run's handlers."""


def capture_call(arm):
    """§9-2: the run_coupled call that a launch of `arm` makes, recorded in a temporary directory; nothing runs."""
    got = {}

    def fake(*a, **kw):
        got["call"] = call_record(a, kw)
        raise Captured()
    saved = j.w.run_coupled
    j.w.run_coupled = fake
    try:
        with tempfile.TemporaryDirectory() as td:
            try:
                (k._arm_run if arm == TWIN else _arm_run)(td, arm, log=lambda *_a, **_k: None)
            except Captured:
                pass
    finally:
        j.w.run_coupled = saved
    if "call" not in got:
        raise RuntimeError(f"{arm}: no run_coupled call was made")
    return got["call"]


def _call_gate_now(arm):
    calls = {a_: capture_call(a_) for a_ in (TWIN, KP, KPP)}
    recs = {TWIN: k._arm_record(TWIN), KP: _arm_record(KP), KPP: _arm_record(KPP)}
    arch = json.load(open(os.path.join(SRC_K, "W4b2k_H32p.json")))
    g = call_gate(arm, calls, recs, arch)
    g["expected"] = calls[arm]
    return g


def _guarded_arm_run(out, arm, expected, log=print):
    """The launch, with the actual run_coupled call compared to the checked one before it runs (§9-2)."""
    saved = j.w.run_coupled

    def guard(*a, **kw):
        d = call_diff(expected, call_record(a, kw))
        if d:
            raise CallRefused(f"{arm}'s actual call differs from the checked call in {d} (§9-2)")
        return saved(*a, **kw)
    j.w.run_coupled = guard
    try:
        return _arm_run(out, arm, log)
    finally:
        j.w.run_coupled = saved


# ==== §3.1, §9-7 the deck gates (pure) ======================================================================================================
_DNAME = re.compile(r"^c(\d{4})(?:r(\d+))?a(\d+)(?:d(\d+))?$")


def deck_name(name):
    """(chunk, restores, rung, dump retry) of c<k>[r<rej>]a<rung>[d<m>], or None."""
    mt = _DNAME.match(str(name))
    return None if mt is None else (int(mt.group(1)), int(mt.group(2) or 0), int(mt.group(3)), int(mt.group(4) or 0))


def _readable(rec, kk):
    """A booked record that can be read at position kk: its ledger chunk and its name's chunk are kk (review 2026-11-11 §7), complete,
    finite, and its printed last step is its last accepted step."""
    ok = bool(isinstance(rec, dict) and rec.get("unread") is None and rec.get("row_chunk") == kk and (deck_name(rec.get("name")) or (None,))[0] == kk
              and rec.get("complete") is True and _finite(rec.get("seed")) and _finite(rec.get("dt")) and _finite(rec.get("last")) and rec.get("steps")
              and all(_finite(v_) and float(v_) > 0.0 for v_ in rec["steps"]) and isinstance(rec.get("blocks"), list))
    return ok and abs(float(rec["last"]) - float(rec["steps"][-1])) <= y.REL_EQ * max(abs(float(rec["last"])), abs(float(rec["steps"][-1])))


def carries(recs, dts):
    """The carry into each chunk (§9-4): chunk 0 dt/5; then the previous booked chunk's printed last step, clamped to its length (the
    host's dt0 = min(last_dt, dt)); None after an unread chunk."""
    out = [float(dts[0]) / 5.0] if dts else []
    for kk, r_ in enumerate(recs or []):
        out.append(min(float(r_["last"]), float(r_["dt"])) if _readable(r_, kk) else None)
    return out


def deck_gate(arm, first, first_ref, decks, carries_, dts, *, ref_keys, ref_decks=None, srcs=None, booked=None):
    """§3.1 as extended §9-7: the first deck against the reference's (K': exactly InitialStep and MaxStep; K'': exactly ResidualTol); every
    deck the run wrote: (§8-2) the key set of the reference's booked deck at the same chunk (`ref_keys`, chunk -> key set: chunk 0 starts
    from a constant pressure, later chunks from a PFB file, a source chunk adds the EvapTrans keys), MaxStep = rnd(dK/64), InitialStep = M41''s seed for its name from the booked carry,
    MinStep = rnd(seed x 1e-3), and its rung's tolerance at the run's factor. With `ref_decks` (review 2026-11-11 §2): the source keys present
    exactly when the run wrote that evaluation's source file (`srcs`); every key outside DYNAMIC equal to the reference's same-chunk deck;
    the initial pressure file the run's own previous booked chunk's (`booked`); the source file the evaluation's; the rung's maxfail."""
    factor = SETTINGS[arm]["host_tol_factor"]
    first, first_ref, decks = dict(first or {}), dict(first_ref or {}), dict(decks or {})
    why = []
    if set(first) != set(first_ref):
        why.append(f"the first decks' key sets differ: {sorted(set(first) ^ set(first_ref))[:10]}")
    differ = sorted(kk for kk in set(first) & set(first_ref) if first[kk] != first_ref[kk])
    exp_differ = [IS, MS] if arm == KP else [TOLK]
    if differ != exp_differ:
        why.append(f"the first decks differ in {differ[:10]}, not exactly in {exp_differ}")
    if arm == KPP:
        t_ref = k._tol_of(first_ref)
        if t_ref is None or not k._close(t_ref, k.expected_tol(0, SETTINGS[KP]["host_tol_factor"])):
            why.append(f"K''s first {TOLK} is {t_ref}, not {k.expected_tol(0, SETTINGS[KP]['host_tol_factor'])}")
    bad = []
    for name, db in sorted(decks.items()):
        p_ = deck_name(name)
        if p_ is None:
            bad.append(dict(name=name, why="the name does not parse"))
            continue
        kk, _r, a_, m_ = p_
        if ref_decks is not None:
            rd_ = ref_decks.get(kk)
            src_nm = f"src{kk:04d}.pfb" if _r == 0 else f"src{kk:04d}r{_r}.pfb"
            ks = None if rd_ is None else ((set(rd_) - set(EVAP)) | (set(EVAP) if src_nm in (srcs or set()) else set()))
        else:
            ks = (ref_keys or {}).get(kk)
        if ks is None:
            bad.append(dict(name=name, why="no reference booked deck for its chunk"))
            continue
        if set(db) != set(ks):
            bad.append(dict(name=name, why=f"the key set differs from the reference's booked deck at chunk {kk}: {sorted(set(db) ^ set(ks))[:5]}"))
            continue
        if kk >= len(dts) or kk >= len(carries_) or carries_[kk] is None:
            bad.append(dict(name=name, why="no booked carry for its chunk"))
            continue
        if a_ >= len(ph.LADDER) or m_ > ph.DUMP_RETRIES:
            bad.append(dict(name=name, why=f"rung {a_} or dump retry {m_} outside the ladder"))
            continue
        dt = float(dts[kk])
        cap = ph.rnd(dt / FRAC)
        seed = y.seed_of(carries_[kk], dt, cap, a_, m_)
        exp = {MS: repr(cap), IS: repr(seed), MN: repr(ph.rnd(seed * 1e-3))}
        wrong = [x for x, v_ in exp.items() if db.get(x) != v_]
        tol = k._tol_of(db)
        if tol is None or not k._close(tol, k.expected_tol(a_, factor)):
            wrong.append(TOLK)
        if ref_decks is not None:
            wrong += [x for x in sorted(set(db) - set(DYNAMIC)) if db.get(x) != rd_.get(x)]
            if kk >= 1:
                prev = (booked or [])[kk - 1] if kk - 1 < len(booked or []) else None
                if prev is None or db.get(IC_FILE) != f"{prev}.out.press.00001.pfb":
                    wrong.append(IC_FILE)
            if EVAP[0] in db and (db.get(EVAP[0]) != src_nm or db.get(EVAP[1]) != "True" or db.get(EVAP[2]) != "True"):
                wrong.append(EVAP[0])
            if MAXFAIL in db and db.get(MAXFAIL) != str(ph.LADDER[a_].get("maxfail", ph.HostConfig.maxfail)):
                wrong.append(MAXFAIL)
        if wrong:
            bad.append(dict(name=name, why=f"{wrong} differ", got={x: db.get(x) for x in wrong}, expected=dict(exp, **{TOLK: k.expected_tol(a_, factor)})))
    if not decks:
        why.append("no decks")
    if bad:
        why.append(f"{len(bad)} decks fail (first {bad[0]})")
    return dict(pass_=not why, why=why, differ=differ, n_decks=len(decks), bad=bad[:20], n_bad=len(bad),
                rungs=dict(Counter(str((deck_name(n_) or (None, None, None))[2]) for n_ in decks)))


def deck_gate_dir(arm, wd, ref_dir, recs, dts, values=False):
    """D on a run directory against its reference's first deck (every top-level c*.pfidb of the run); `values` adds review 2026-11-11 §2's
    value checks against the reference's same-chunk booked decks and the run's own history."""
    try:
        first = pf_logs.read_pfidb(os.path.join(wd, "c0000a0.pfidb"))
        ref = pf_logs.read_pfidb(os.path.join(ref_dir, "c0000a0.pfidb"))
        decks = {os.path.basename(p_)[:-len(".pfidb")]: pf_logs.read_pfidb(p_) for p_ in sorted(glob.glob(os.path.join(wd, "c*.pfidb")))}
        _zr, rrows = q._ledger_rows(ref_dir)
        ref_decks = {int(r_["chunk"]): pf_logs.read_pfidb(os.path.join(ref_dir, f"{r_['name']}.pfidb")) for r_ in rrows}
        ref_keys = {kk: set(v_) for kk, v_ in ref_decks.items()}
        extra = {}
        if values:
            _zw, wrows = q._ledger_rows(wd)
            extra = dict(ref_decks=ref_decks, srcs={f_ for f_ in os.listdir(wd) if f_.startswith("src") and f_.endswith(".pfb")},
                         booked=[str(r_["name"]) for r_ in wrows])
    except (OSError, ValueError, IndexError, KeyError) as err:
        return dict(pass_=False, why=[f"the decks are not read: {err!r}"], differ=None, n_decks=0, bad=[], n_bad=0)
    return deck_gate(arm, first, ref, decks, carries(recs, dts), list(dts or []), ref_keys=ref_keys, **extra)


# ==== §9-3, §9-4 the clock in four parts (pure, except the readers) =========================================================================
def chain_prediction(A):
    """§9-3: stage A's /64 chain rebuilt from its durations; its compact form and summary must equal A's stored ones."""
    try:
        dur = [float(x) for x in A["durations"]]
        stored, summ = A["chains"][CHAIN_KEY], A["summaries"][CHAIN_KEY]
    except (KeyError, TypeError, ValueError) as err:
        return dict(ok=False, why=[f"stage A's record is not read: {err!r}"], chain=None, summary=None)
    ch = y.chain(dur, FRAC, "R0")
    rt = lambda v_: json.loads(json.dumps(v_))                    # noqa: E731
    why = []
    if rt(y._strip(ch)) != stored:
        why.append("the rebuilt chain's compact form differs from stage A's")
    s_ = y.chain_summary(ch)
    s_ = dict(s_, seeds={str(kk): v_ for kk, v_ in s_["seeds"].items()})
    if rt(s_) != summ:
        why.append("the rebuilt chain's summary differs from stage A's")
    return dict(ok=not why, why=why, chain=ch, summary=s_)


def booked_records(wd):
    """Each booked chunk of a coupled run directory (read only): the ledger row, the deck's floats, the printed steps, the printed last
    step, the log's completeness and the KINSOL solve blocks in order. A chunk that cannot be read records why."""
    _z, rows = q._ledger_rows(wd)
    out = []
    for kk, r_ in enumerate(rows):
        rec = dict(chunk=kk, unread=None)
        try:
            nm = str(r_["name"])
            p_ = deck_name(nm)
            if p_ is None:
                raise ValueError(f"the booked name {nm!r} does not parse")
            db = pf_logs.read_pfidb(os.path.join(wd, f"{nm}.pfidb"))
            log = os.path.join(wd, f"{nm}.out.log")
            dt = float(r_["dt"])
            with open(pf_logs.kinsol_log_for(log)) as fh:
                hist = k.history(fh.read())
            rec.update(row_chunk=int(r_["chunk"]), name=nm, dt=dt, r=p_[1], rung=p_[2], m=p_[3], seed=float(db[IS]), seed_str=db[IS],
                       cap_str=db[MS], min_str=db[MN], steps=[float(b_) for _a, b_ in q.log_rows(log)], last=float(pf_logs.last_dt(log)),
                       complete=bool(pf_logs.phase_complete(log, dt)), blocks=[b_["kind"] for b_ in hist["blocks"]])
        except Exception as err:                                   # noqa: BLE001 -- recorded: the chunk is unread
            rec["unread"] = repr(err)
        out.append(rec)
    return out


def chain_part(model, recs, durations, n=N_CHUNKS):
    """§9-4 (a): each booked chunk against the rebuilt chain (W4b-2y's gate_A1 chunk by chunk) and its length against A's (1e-12 d).
    'agrees', 'departs at chunk n' (the first readable departure) or 'unread'."""
    mc = list((model or {}).get("chunks") or [])
    recs = list(recs or [])
    per = []
    for kk in range(n):
        r_ = recs[kk] if kk < len(recs) else None
        c = mc[kk] if kk < len(mc) else None
        if r_ is None:
            per.append(dict(chunk=kk, state="unread", why=["no booked chunk"]))
            continue
        if not _readable(r_, kk):
            per.append(dict(chunk=kk, state="unread", why=[str(r_.get("unread") or "the chunk's record is not valid (identity, completeness, finiteness)")]))
            continue
        if c is None or c.get("stall") or "steps" not in c:
            per.append(dict(chunk=kk, state="unread", why=["the model has no accepted steps for this chunk"]))
            continue
        g = y.gate_A1(dict(chunks=[c]), [r_])
        dur_ok = kk < len(durations) and abs(float(r_["dt"]) - float(durations[kk])) <= TIME_TOL_D
        why = list(g["why"]) + ([] if dur_ok else [f"chunk length {r_['dt']!r} against A's {durations[kk] if kk < len(durations) else None!r}"])
        per.append(dict(chunk=kk, state=("agree" if g["pass_"] and dur_ok else "depart"), why=why, length_differs=not dur_ok, carry_model=c.get("carry")))
    dep = [p_["chunk"] for p_ in per if p_["state"] == "depart"]
    unread = [p_["chunk"] for p_ in per if p_["state"] == "unread"]
    state = f"departs at chunk {dep[0]}" if dep else ("unread" if unread else "agrees")
    extra = max(0, len(recs) - n)
    if extra and state == "agrees":
        state = "unread"                                           # review 2026-11-11 §7: records beyond the expected chunks
    return dict(state=state, first_departure=(dep[0] if dep else None), per_chunk=per, unread=unread, n=n, extra=extra)


def arith_part(recs, frac=FRAC, n=N_CHUNKS):
    """§9-4 (b): each booked chunk against the clock model given its own carry (the previous booked chunk's printed last step), cap, stop,
    rung, dump retry and failed solves (the zero-based solve attempts of its ordered KINSOL blocks). 'holds', 'mismatch at chunk m, needs
    diagnosis' (the first readable mismatch) or 'unread'."""
    recs = list(recs or [])
    per = []
    for kk in range(n):
        r_ = recs[kk] if kk < len(recs) else None
        if r_ is None or not _readable(r_, kk):
            per.append(dict(chunk=kk, state="unread", why=[str((r_ or {}).get("unread") or "no valid booked chunk")]))
            continue
        if kk == 0:
            carry = float(r_["dt"]) / 5.0
        elif _readable(recs[kk - 1], kk - 1):
            carry = min(float(recs[kk - 1]["last"]), float(recs[kk - 1]["dt"]))
        else:
            per.append(dict(chunk=kk, state="unread", why=["the carry is not read (the previous chunk is unread)"]))
            continue
        if any(b_ not in ("success", "failure") for b_ in r_["blocks"]):
            per.append(dict(chunk=kk, state="unread", why=["a solver block does not parse"]))
            continue
        fails = [n_ for n_, b_ in enumerate(r_["blocks"]) if b_ == "failure"]
        dt, a_, m_ = float(r_["dt"]), int(r_["rung"]), int(r_["m"])
        cap = ph.rnd(dt / float(frac))
        seed_exp, seed = y.seed_of(carry, dt, cap, a_, m_), float(r_["seed"])
        why = []
        if abs(seed - seed_exp) > y.SEED_TOL_D:
            why.append(f"the seed {seed!r} against M41''s {seed_exp!r}")
        if r_.get("cap_str") != repr(cap):
            why.append(f"MaxStep {r_.get('cap_str')} against {cap!r}")
        if r_.get("min_str") != repr(ph.rnd(seed * 1e-3)):
            why.append(f"MinStep {r_.get('min_str')} against {ph.rnd(seed * 1e-3)!r}")
        st = [float(v_) for v_ in r_["steps"]]
        try:
            ck = y.clock(seed, cap, dt, min_step=ph.rnd(seed * 1e-3), dump=dt, fails=fails)
            exp = [y._pr(v_) for v_ in ck["dt"]]
            if len(st) != len(exp):
                why.append(f"{len(st)} steps against the clock's {len(exp)}")
            elif any(abs(a__ - b__) > y.REL_EQ * max(abs(a__), abs(b__)) for a__, b__ in zip(st, exp)):
                why.append("an accepted step differs from the clock's beyond 1e-06 relative")
            if len(r_["blocks"]) != int(ck["attempts"]):
                why.append(f"{len(r_['blocks'])} solver blocks against the clock's {ck['attempts']} solve attempts")
        except y.ClockError:
            why.append("the clock stops: the time increment is too small")
        last_full, terminal = (st[-2] if len(st) >= 2 else None), st[-1]
        clipped = bool(last_full is not None and terminal < min(last_full * y.GROWTH, cap) * (1.0 - y.REL_EQ))
        per.append(dict(chunk=kk, state=("mismatch" if why else "holds"), why=why, carry=carry, seed=seed, seed_expected=seed_exp, cap=cap,
                        rung=a_, m=m_, r=r_.get("r"), name=r_.get("name"), fails=fails, n=len(st), first=st[0], last_full=last_full,
                        terminal=terminal, clipped=clipped))
    mis = [p_["chunk"] for p_ in per if p_["state"] == "mismatch"]
    unread = [p_["chunk"] for p_ in per if p_["state"] == "unread"]
    state = f"mismatch at chunk {mis[0]}, needs diagnosis" if mis else ("unread" if unread else "holds")
    extra = max(0, len(recs) - n)
    if extra and state == "holds":
        state = "unread"                                           # review 2026-11-11 §7
    return dict(state=state, first_mismatch=(mis[0] if mis else None), per_chunk=per, unread=unread, n=n, extra=extra)


def evaluations(wd, booked_names):
    """Every host evaluation the run wrote (c*.pfidb): its chunk, restores, rung and dump retry, whether it was booked, and its failed and
    unparsed KINSOL blocks."""
    booked = set(booked_names or [])
    out = []
    for p_ in sorted(glob.glob(os.path.join(wd, "c*.pfidb"))):
        nm = os.path.basename(p_)[:-len(".pfidb")]
        dn = deck_name(nm) or (None, None, None, None)
        rec = dict(name=nm, k=dn[0], r=dn[1], a=dn[2], m=dn[3], booked=nm in booked, n_fail=None, n_bad=None)
        try:
            with open(pf_logs.kinsol_log_for(os.path.join(wd, f"{nm}.out.log"))) as fh:
                hh = k.history(fh.read())
            if hh["blocks"]:
                rec.update(n_fail=sum(1 for b_ in hh["blocks"] if b_["kind"] == "failure"), n_bad=len(hh["bad"]), n_blocks=len(hh["blocks"]))
            else:
                rec["unread"] = "no solve block (an empty history)"          # review 2026-11-11 §7
        except OSError as err:
            rec["unread"] = repr(err)
        out.append(rec)
    return out


def failures_part(evals):
    """§9-4 (c): the failed solves, the dump retries and the rungs, for the booked and the discarded evaluations apart."""
    evals = list(evals or [])
    B = [e for e in evals if e.get("booked")]
    D_ = [e for e in evals if not e.get("booked")]
    part = lambda L: dict(n=len(L), n_fail=int(sum(int(e.get("n_fail") or 0) for e in L)),          # noqa: E731
                          chunks=sorted({e["k"] for e in L if int(e.get("n_fail") or 0) > 0 and e.get("k") is not None}),
                          names=[e["name"] for e in L if int(e.get("n_fail") or 0) > 0], n_unread=sum(1 for e in L if e.get("n_fail") is None),
                          n_bad=int(sum(int(e.get("n_bad") or 0) for e in L)))
    return dict(booked=part(B), discarded=part(D_), dump_retries=dict(booked=[e["name"] for e in B if e.get("m")], discarded=[e["name"] for e in D_ if e.get("m")]),
                rungs=dict(booked=[e["name"] for e in B if e.get("a")], discarded=[e["name"] for e in D_ if e.get("a")]), n_evaluations=len(evals))


def clock_reading(model, recs, durations, evals, acceptance, frac=FRAC, n=N_CHUNKS):
    """§9-4: the four parts -- (a) the chain, (b) the per-chunk arithmetic, (c) the failures and retries, (d) the coupled acceptance (as
    read elsewhere, unchanged) -- with "as predicted" = (a) agrees and (b) holds; a departure's label and its antecedents (an order of
    display, not a cause); chunks 73 and 74 in full."""
    a_ = chain_part(model, recs, durations, n)
    b_ = arith_part(recs, frac, n)
    c_ = failures_part(evals)
    recs = list(recs or [])
    n0 = a_["first_departure"]
    ant = None
    if a_["state"] == "agrees" and b_["state"] == "holds":
        label = "as predicted"
    else:
        sched = n0 is not None and a_["per_chunk"][n0].get("length_differs")
        if sched:
            label = f"a changed coupling schedule at chunk {n0} (the arithmetic {b_['state']})"
        elif b_["state"].startswith("mismatch"):
            label = f"an arithmetic mismatch at chunk {b_['first_mismatch']}, needs diagnosis (the chain {a_['state']})"
        elif n0 is not None and b_["state"] == "holds":
            label = f"a realized host-step sequence departure at chunk {n0}"
        elif n0 is not None:
            label = f"departs at chunk {n0} (the arithmetic unread)"
        else:
            label = "unread"
    if n0 is not None:
        cr = carries(recs, durations)
        r0 = recs[n0]
        cm = a_["per_chunk"][n0].get("carry_model")
        fb = lambda r__: sum(1 for x in (r__.get("blocks") or []) if x == "failure")      # noqa: E731
        ant = dict(chunk=n0, chunk_length_differs=bool(a_["per_chunk"][n0].get("length_differs")), failed_solves_at_n=fb(r0),
                   failed_solves_before=[kk for kk in range(n0) if kk < len(recs) and fb(recs[kk])], dump_retry=r0.get("m"), rung=r0.get("rung"),
                   rejections=r0.get("r"), carry_booked=(cr[n0] if n0 < len(cr) else None), carry_model=cm,
                   carry_changed=bool(cm is not None and n0 < len(cr) and cr[n0] is not None and abs(float(cr[n0]) - float(cm)) > TIME_TOL_D),
                   note="every antecedent is listed; the order is a display convention, not a cause (§9-4)")
    detail = {}
    for ch in DETAIL_CHUNKS:
        if ch < n:
            detail[str(ch)] = dict(chain=(a_["per_chunk"][ch] if ch < len(a_["per_chunk"]) else None), arithmetic=(b_["per_chunk"][ch] if ch < len(b_["per_chunk"]) else None))
    all_read = len(recs) >= n and all(_readable(recs[kk], kk) for kk in range(n))
    seed_u = lambda ch: (y.units(recs[ch]["seed"]) if ch < len(recs) and _readable(recs[ch], ch) else None)      # noqa: E731
    p3 = dict(steps=(int(sum(len(recs[kk]["steps"]) for kk in range(n))) if all_read else None), seed73=seed_u(73), seed74=seed_u(74))
    return dict(a=a_, b=b_, c=c_, d=acceptance, state=label, label=label, antecedents=ant, detail=detail, p3=p3,
                note="(b) holding shows consistency with the supplied carry, rung, retry and failures; it names no cause. A mismatch does not "
                     "prove the model wrong. The clock reading waives no acceptance requirement (§9-4).")


def clock_diff(recs_x, recs_y):
    """§9-7: K'''s booked clock against K''s, chunk by chunk (descriptive): the seeds, the names and the full printed step vectors (review 2026-11-11 §7)."""
    out = []
    for kk in range(max(len(recs_x or []), len(recs_y or []))):
        a_ = (recs_x or [])[kk] if kk < len(recs_x or []) else None
        b_ = (recs_y or [])[kk] if kk < len(recs_y or []) else None
        if not (_readable(a_, kk) and _readable(b_, kk)):
            out.append(dict(chunk=kk, read=False))
        elif (a_["seed"] != b_["seed"] or a_["name"] != b_["name"] or [float(v_) for v_ in a_["steps"]] != [float(v_) for v_ in b_["steps"]]):
            out.append(dict(chunk=kk, read=True, seeds=[a_["seed"], b_["seed"]], steps=[len(a_["steps"]), len(b_["steps"])], names=[a_["name"], b_["name"]]))
    return dict(differ=[x for x in out if x.get("read")], unread=[x["chunk"] for x in out if not x.get("read")],
                steps=[int(sum(len(x.get("steps") or []) for x in (rr or []) if isinstance(x, dict))) for rr in (recs_x, recs_y)])


# ==== §3.4, §9-5 the comparisons (pure) =====================================================================================================
def twin_valid(Ek, R):
    """H32''s V: W4b-2k's review re-reading when it reads it; the landed E's only when the review's value is absent (an explicit False never
    falls back)."""
    v_ = (((R or {}).get("runs") or {}).get(TWIN) or {}).get("valid")
    if v_ is None:
        v_ = ((((Ek or {}).get("runs") or {}).get(TWIN) or {}).get("V") or {}).get("valid")
    return v_


def v_gate(scr, valid_x, valid_y, x, y_):
    """§3.4: a registered comparison reads only with V on both members; a failed or unread V makes it 'incomplete', the screen kept beside."""
    screen = (scr or {}).get("state")
    why = [f"{arm}: V {'fails' if v_ is False else 'not read'}" for arm, v_ in ((x, valid_x), (y_, valid_y)) if v_ is not True]
    return dict(state=("incomplete" if why or screen is None else screen), screen=screen, why=why)


def reported(scr, at29):
    """§3.4's reported parts (no gate): the largest, the counts, the settlement rows, each endpoint's largest and its items above b/3, the
    37 host' items, the later coupled response."""
    rows = list((scr or {}).get("rows") or [])
    per_e, n_exc, exc = {}, ({e: 0 for e in ENDPOINTS} if rows else {}), {}
    by = {tuple(r_["key"]): r_ for r_ in rows}
    for r_ in rows:
        e = str(r_["key"][3])
        per_e[e] = max(per_e.get(e, 0.0), float(r_["over_b"]))
        if abs(r_["d"]) > h.SETTLED_FRAC * r_["b"]:
            n_exc[e] = n_exc.get(e, 0) + 1
            exc.setdefault(e, []).append(r_["key"])
    later = {}
    for e in LATER:
        g_ = lambda key: (by[key]["d"] / by[key]["b"]) if key in by else None             # noqa: E731
        later[e] = dict(V_F_total=g_(("V_F", "total", None, e)), depth_mean=g_(("depth_mm", "mean", None, e)))
    return dict(max_over_b=(scr or {}).get("max_over_b"), at=(scr or {}).get("at"), n_over_sixth=(scr or {}).get("n_over_sixth"),
                n_over_third=(scr or {}).get("n_exceed"), settle8=(scr or {}).get("settle8"), max_at=per_e, n_exceed_at=n_exc, exceed_at=exc,
                at_0_29165=[dict(key=list(kk), d_over_b=(by[tuple(kk)]["d"] / by[tuple(kk)]["b"]) if tuple(kk) in by else None) for kk in (at29 or [])],
                later=later)


def desc_summary(sg):
    """A descriptive comparison (h.signed): the largest |d|/b and its item, the counts above b/6 and b/3, the 8 settlement rows."""
    rows = list((sg or {}).get("rows") or [])
    ob = [(abs(r_["d"]) / r_["b"], r_["key"]) for r_ in rows if r_.get("b")]
    top = max(ob) if ob else (None, None)
    by = {tuple(r_["key"]): r_ for r_ in rows}
    return dict(n=len(rows), left_out=(sg or {}).get("left_out"), max_over_b=top[0], at=top[1], n_over_sixth=sum(1 for x, _ in ob if x > h.SIXTH),
                n_over_third=sum(1 for x, _ in ob if x > h.SETTLED_FRAC),
                settle8=[(by[tuple(kk)]["d"] / by[tuple(kk)]["b"]) if tuple(kk) in by else None for kk in h.SETTLE8], note="descriptive: no state")


# ==== §3.5, §9-6 the rain-off follow-through (pure) =========================================================================================
def _int(v_):
    try:
        return int(v_)
    except (TypeError, ValueError):
        return None


def psi_far(iterates, k=FAR_K, n_seg=N_SEG, n_band=N_BAND):
    """§9-6: chunk k's Psi_in at attempt 0, iterate 0 -- the far pressure from booked chunk k-1's end state, before feedback relaxation:
    exactly one record, the archive's segment set, n_seg x n_band finite values (m)."""
    recs = [x for x in (iterates or {}).get("records") or [] if _int(x.get("k")) == k and _int(x.get("attempt")) == 0 and _int(x.get("it")) == 0]
    if len(recs) != 1:
        return dict(ok=False, why=[f"{len(recs)} records at (k={k}, attempt 0, it 0)"], psi=None)
    P = recs[0].get("Psi_in")
    sids = [str(s_) for s_ in (iterates or {}).get("sids") or []]
    if not isinstance(P, dict) or len(sids) != n_seg or sorted(P) != sorted(sids):
        return dict(ok=False, why=["the segment set differs from the archive's"], psi=None)
    try:
        psi = [[float(v_) for v_ in P[s_]] for s_ in sids]
    except (TypeError, ValueError) as err:
        return dict(ok=False, why=[repr(err)], psi=None)
    if any(len(r_) != n_band for r_ in psi) or not np.all(np.isfinite(np.asarray(psi, float))):
        return dict(ok=False, why=[f"not {n_seg} x {n_band} finite values"], psi=None)
    return dict(ok=True, why=[], psi=psi, sids=sids, units="m")


def delivery(iterates, rows, k=FAR_K):
    """§9-6: chunk k-1's capture (its deviation field, negative: taken from the surface) against chunk k's pending delivery to the network
    (the booked iterate's pending_delivered_m3: the retained record, whose iterate is the booked rejections)."""
    rec = [x for x in (iterates or {}).get("records") or [] if _int(x.get("k")) == k and x.get("retained") is True]
    row, prev = (rows or {}).get(k), (rows or {}).get(k - 1)
    if len(rec) != 1 or row is None or prev is None:
        return dict(ok=False, why=[f"{len(rec)} retained records at chunk {k}; ledger rows {row is not None}, {prev is not None}"])
    rec = rec[0]
    if _int(rec.get("it")) != _int(row.get("rejections") or 0):
        return dict(ok=False, why=[f"the retained iterate {rec.get('it')} is not the booked one ({row.get('rejections')} rejections)"])
    try:
        dl = float(np.sum(np.asarray(rec["pending_delivered_m3"], float))) / LITRE
        cp = float(prev["deviation_in"]) / LITRE
    except (KeyError, TypeError, ValueError) as err:
        return dict(ok=False, why=[repr(err)])
    if not (np.isfinite(dl) and np.isfinite(cp)):
        return dict(ok=False, why=["not finite"])
    return dict(ok=True, why=[], delivered_L=dl, capture_L=cp, sum_L=dl + cp, chunk=k,
                note="capture: chunk k-1's deviation field (booked - requested; negative = removed); delivery: chunk k's pending water given to "
                     "the network; the exchange (source_in_L) is neither")


def dense_match(zx, zy, chunks, sx, sy):
    """§9-6: the M43 samples matched per chunk by their offsets -- x's sample (sx/sy) j against y's sample j, each chunk's last sample
    against the other's last; a shared chunk endpoint counted once; an extra (truncated) terminal sample reported, not compared; a time
    difference above 1e-12 d makes the reading unread."""
    if sx % sy:
        return dict(read=False, why=[f"{sx} substeps are not a multiple of {sy}"])
    ratio = sx // sy
    try:
        ox, oy = np.asarray(zx["m43_off"], np.int64), np.asarray(zy["m43_off"], np.int64)
        tx, ty = np.asarray(zx["m43_t"], float), np.asarray(zy["m43_t"], float)
        Vx, Vy = np.asarray(zx["m43_V"], float), np.asarray(zy["m43_V"], float)
    except (KeyError, TypeError, ValueError) as err:
        return dict(read=False, why=[repr(err)])
    ts, dV, extra = [], [], []
    for n_, kk in enumerate(chunks):
        if kk + 1 >= ox.size or kk + 1 >= oy.size:
            return dict(read=False, why=[f"chunk {kk}: no M43 offsets"])
        xs, xe, ys, ye = int(ox[kk]), int(ox[kk + 1]), int(oy[kk]), int(oy[kk + 1])
        nx, ny = xe - xs, ye - ys
        if nx not in (sx + 1, sx + 2) or ny not in (sy + 1, sy + 2):
            return dict(read=False, why=[f"chunk {kk}: {nx} and {ny} samples"])
        if nx == sx + 2 or ny == sy + 2:
            extra.append(int(kk))
        for jj in range(sy + 1):
            if n_ > 0 and jj == 0:
                continue
            xi = xs + (ratio * jj if jj < sy else nx - 1)
            yi = ys + (jj if jj < sy else ny - 1)
            if not (np.isfinite(tx[xi]) and np.isfinite(ty[yi])) or abs(tx[xi] - ty[yi]) > TIME_TOL_D:
                return dict(read=False, why=[f"chunk {kk} sample {jj}: the times differ by {float(tx[xi] - ty[yi])!r} d"])
            ts.append(float(ty[yi]))
            dV.append((Vx[xi] - Vy[yi]).tolist())
    return dict(read=True, why=[], t=ts, dV=dV, extra=extra, n=len(ts))


def dense_gated(zx, zy, chunks, sx, sy, m43_x, m43_y):
    """Review 2026-11-11 §6: the dense comparison reads only behind strict M43 passing on both members."""
    why = [f"strict M43 {'fails' if v_ is False else 'is not read'} on the {nm}" for nm, v_ in (("run", m43_x), ("reference", m43_y)) if v_ is not True]
    return dict(read=False, why=why) if why else dense_match(zx, zy, chunks, sx, sy)


def over_b(dV, b_total, b_row8):
    dV = np.asarray(dV, float)
    return dict(total=(dV.sum(axis=1) / float(b_total)).tolist(), row8=(dV[:, 8] / float(b_row8)).tolist())


# ==== §5, §9-9 the decision rows (pure) =====================================================================================================
PROHIBITION = ("no /128 run with M41' unchanged and no carry floor without a separately registered rule decision (W4b-2y record §9.5 (7)); "
               "the 37 host' exceedances stay historical")
_TABLE = {
    ("pass", "pass"): ("pass / pass",
                       "H32' stays the provisional candidate, supported by one finite joint check on K_fo's schedule, with x0.001 screened at the "
                       "finest setting; not an accuracy claim; not each component converged; cancellation not excluded",
                       "the coupling-interval package at C''s physical controls, with all of W4b-2h §9-9's requirements: the physical inner controls "
                       "on the common coarse intervals, the realized histories archived, an inner check on the finest intended schedule, one host "
                       "tolerance with its sensitivity on the fine configuration, a restart diagnostic, coarse -> half -> quarter for a trend claim, "
                       "M43 on every arm with validated event grids"),
    ("pass", "exceeds"): ("pass / exceeds", "the joint check passes at x0.001, but x0.001 -> x0.0001 at K' moves items above b/3: the candidate is "
                                            "not tolerance-screened at the finest setting",
                          "a registered tolerance decision (for example common-tolerance comparisons such as K'' - H32'') before any qualification"),
    ("pass", "incomplete"): ("pass / incomplete", "the joint check passes; the tolerance at K' is untested", "resolve K''; no qualification"),
    ("exceeds", None): ("exceeds", "the joint refinement moves the listed items by more than b/3: the qualification stays open; a difference at "
                                   "x0.001 with K''s tolerance sensitivity untested; it names no integrator and no startup mechanism",
                        "one of: R3's own coupled /32 and /64 pair with every control stated; a registration on the listed observables; K' as an "
                        "explicitly unqualified working candidate"),
    ("incomplete", None): ("incomplete", "no comparison reading", "resolve the run, acceptance, meter or reader problem"),
}


def decision(cmp_state, tol_state, qual):
    """§5 with §9-9's qualifiers, each read apart: each run's clock, M40 and strict M43, the failure inventory, the events, the dense
    trench volume and the direct event comparison. A required piece that is missing or failed (an unread clock or an arithmetic mismatch,
    a failed or missing M40 or M43, an unread failure inventory, an unread dense reading) keeps the readable results but opens an audit;
    K'' is required only after a pass. 'pass / incomplete' is not a complete package (review 2026-11-11 §6)."""
    if cmp_state == "pass":
        key = ("pass", tol_state if tol_state in ("pass", "exceeds") else "incomplete")
    elif cmp_state == "exceeds":
        key = ("exceeds", None)
    else:
        key = ("incomplete", None)
    row, supports, nxt = _TABLE[key]
    qual = qual or {}
    req = [KP] + ([KPP] if key[0] == "pass" else [])
    qualifiers, audit = [], []
    for arm in RUNS:
        ck = (qual.get("clock") or {}).get(arm)
        if ck is None:
            if arm in req and key[0] != "incomplete":
                audit.append(f"{arm} clock (required, missing)")
            continue
        if ck == "as predicted":
            qualifiers.append(f"{arm}'s clock: as predicted (stage A's /64 chain confirmed for {arm})")
        elif ck.startswith("a realized") or ck.startswith("a changed coupling schedule"):
            qualifiers.append(f"{arm}'s clock: {ck}: the chain prediction is not confirmed; the comparison stands on its own gates")
        else:
            qualifiers.append(f"{arm}'s clock: {ck}: the readable numerical results stay; the clock audit is open")
            audit.append(f"{arm} clock ({ck})")
    for nm in ("m40", "m43"):
        for arm in RUNS:
            v_ = (qual.get(nm) or {}).get(arm)
            if v_ is False:
                qualifiers.append(f"{arm}: {nm.upper()} fails: instrumentation failed; the OBS state stays as the screen gives it")
                audit.append(f"{arm} {nm.upper()}")
            elif v_ is None and arm in req and key[0] != "incomplete":
                audit.append(f"{arm} {nm.upper()} (required, missing)")
    for arm, n_u in (qual.get("c_unread") or {}).items():
        if n_u:
            audit.append(f"{arm} failure inventory ({n_u} evaluations unread)")
    for arm, es in (qual.get("events") or {}).items():
        if es is None:
            continue
        if es.get("status") != "read" or not es.get("complete") or not es.get("all_ok"):
            qualifiers.append(f"{arm}'s events: status {es.get('status')}, {es.get('n_bad')} outside or censoring changed, {es.get('n_not_read')} "
                              "not read: not a full-trajectory confirmation (W4b-2h §9-9)")
    dn = qual.get("dense")
    if dn is not None:
        if not dn.get("read"):
            audit.append(f"the dense reading ({'; '.join(dn.get('why') or [])})")
        else:
            mt, mr = dn.get("max_abs_total_over_b"), dn.get("max_abs_row_over_b")
            hi = [x for x in (mt, mr) if x is not None and x > h.SETTLED_FRAC]
            qualifiers.append(("Endpoint OBS pass only: " if hi else "") + f"the dense trench volume between endpoints reaches {mt:.3g} b (total) and "
                              f"{mr:.3g} b (row {dn.get('row')}) under the registered endpoint normalization"
                              + (", above b/3; the registered screen reads only the endpoints" if hi else ", within b/3"))
    for arm, eb in (qual.get("events_b3") or {}).items():
        if eb and eb.get("status") == "read":
            c_ = eb.get("counts") or {}
            qualifiers.append(f"the direct {arm} event comparison at b/3: {c_.get('unresolved (localization)', 0)} unresolved by localization, "
                              f"{c_.get('None', 0)} not both observed (localization and censoring limits)")
    return dict(row=row, supports=supports, next=nxt, prohibition=PROHIBITION, qualifiers=qualifiers, open_audit=audit,
                complete_package=bool(key in COMPLETE_ROWS and not audit))


# ==== §3.10, §9-8 the predictions (pure) ====================================================================================================
ORDER = ["P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8"]
CLAIMS = dict(P1="B passes on its first reading",
              P2="K' is complete: D; t_b accepted, no flag, rung 0 on all 80 chunks; M40 and strict M43; V",
              P3="the clock reads 'as predicted', with 5,251 booked host steps, the chunk-73 seed 1.6e-05 d and the chunk-74 seed 3.8e-05 d",
              P4="K' - H32' within b/3 on every comparable item at the seven endpoints other than 0.29165 d",
              P5="K''s full residual at t_b within +-0.05 L, and A6 passes at every endpoint",
              P6="K''s accepted Newton iterations in 8,000-12,500, and at most 10 % of its accepted steps stop after one iteration",
              P7="if K'' runs: it is complete, and tolK reads 'pass' with the largest |d| at most 0.05 b",
              P8="every event record of K' against W''' read, every both-observed pair within, no censoring change, the 15 named within")


def _all(cl):
    vals = list(cl.values())
    if any(x is False for x in vals):
        return False
    if vals and all(x is True for x in vals):
        return True
    return None


def _count(v_):
    """A finite integral count, or None (review 2026-11-11 §9)."""
    try:
        x = float(v_)
    except (TypeError, ValueError):
        return None
    return int(x) if (np.isfinite(x) and x == int(x)) else None


def _b(v_):
    return None if v_ is None else bool(v_)


def _complete_clauses(f):
    """P2's clauses (P7's completion too): a recorded failure is a readable miss; a missing record is unread (§9-8)."""
    if not f:
        return {x: None for x in ("D", "t_b", "accepted", "no flag", "rung 0", "M40", "strict M43", "V")}
    fl_ = f.get("flagged")
    return {"D": _b(f.get("D")), "t_b": _b(f.get("reached_t_b")),
            "accepted": (None if f.get("acceptance") is None else f.get("acceptance") == "accepted"),
            "no flag": (None if fl_ is None else fl_ == []), "rung 0": _b(f.get("rungs_zero")), "M40": _b(f.get("M40")),
            "strict M43": (None if f.get("M43") is None else bool(f.get("M43") and f.get("M43_chunks", N_CHUNKS) == N_CHUNKS)),
            "V": _b(f.get("valid"))}


_GATED = {"pass": True, "exceeds": False}


def score_predictions(B, E, EK):
    """§3.10 as amended §9-8: each prediction a set of clauses (hit, miss, unread); a miss if any clause is a readable miss, a hit if every
    clause hits, else not scoreable."""
    C = {p_: {} for p_ in ORDER}
    C["P1"]["B"] = bool((B or {}).get("all_pass")) if B is not None else None
    f = (E or {}).get("facts") or {}
    C["P2"] = _complete_clauses(f if E else None)
    ck = (E or {}).get("clock") or {}
    a_, b_ = ((ck.get("a") or {}).get("state")), ((ck.get("b") or {}).get("state"))
    if a_ is None and b_ is None:
        pred = None
    elif str(a_).startswith("departs") or str(b_).startswith("mismatch"):
        pred = False
    elif a_ == "agrees" and b_ == "holds":
        pred = True
    else:
        pred = None
    p3 = ck.get("p3") or {}
    cnt = lambda v_, ref: (None if _count(v_) is None else _count(v_) == ref)        # noqa: E731
    C["P3"] = {"as predicted": pred, "5,251 steps": cnt(p3.get("steps"), STEPS_A), "chunk-73 seed": cnt(p3.get("seed73"), SEEDS_A[73]),
               "chunk-74 seed": cnt(p3.get("seed74"), SEEDS_A[74])}
    st = ((E or {}).get("comparison") or {}).get("state")
    nx = ((E or {}).get("reported") or {}).get("n_exceed_at") or {}
    C["P4"] = {e: ((None if _count(nx.get(e)) is None else _count(nx[e]) == 0) if st in _GATED else None) for e in ENDPOINTS if e != E29}
    R_L = f.get("R_L")
    C["P5"] = {"|R| <= 0.05 L": ((abs(float(R_L)) <= RESID_MAX_L) if (f.get("valid") is True and _finite(R_L)) else None), "A6": _b(f.get("A6"))}
    nni = f.get("nni")
    C["P6"] = {"8,000-12,500": ((NNI_BAND[0] <= _count(nni) <= NNI_BAND[1]) if (f.get("reached_t_b") and _count(nni) is not None) else None),
               "share <= 10 %": ((float(f["one_share"]) <= ONE_MAX) if _finite(f.get("one_share")) else None)}
    if EK and EK.get("launched"):
        fk = EK.get("facts") or None
        tk = EK.get("tolK") or {}
        C["P7"] = {"K'' complete": _all(_complete_clauses(fk)), "tolK pass": _GATED.get(tk.get("state")),
                   "<= 0.05 b": ((float(tk["max_over_b"]) <= TOLK_MAX_B) if (tk.get("state") in _GATED and _finite(tk.get("max_over_b"))) else None)}
    else:
        C["P7"] = {"K'' complete": None, "tolK pass": None, "<= 0.05 b": None}
    ev = f.get("events4") or {}
    C["P8"] = {x: _b(ev.get(x)) for x in ("coverage", "pairs", "censoring", "named")}
    return {p_: dict(claim=CLAIMS[p_], hit=_all(C[p_]), clauses=C[p_]) for p_ in ORDER}


def events4(ev, m43_ok):
    """§9-8 P8's four clauses on the events against W''': coverage, both-observed pairs within, no censoring change, the 15 named within. A
    failed strict M43 on K' misses the coverage clause and leaves the other three unread."""
    if not m43_ok:
        return dict(coverage=False, pairs=None, censoring=None, named=None)
    if (ev or {}).get("status") != "read":
        return dict(coverage=None, pairs=None, censoring=None, named=None)
    E_ = list(ev.get("events") or [])
    rd = [x for x in E_ if x.get("read")]
    nm = [x for x in E_ if (x.get("id"), x.get("row")) in h._NAMED]
    pair_in = lambda x: x.get("kind") == "both observed" and x.get("located") == j.W_IN                # noqa: E731
    return dict(coverage=bool(len(E_) == h.N_EVENTS and len(rd) == len(E_)), pairs=bool(all(pair_in(x) for x in rd if x.get("kind") == "both observed")),
                censoring=bool(not any(x.get("state_differs") for x in rd)), named=bool(len(nm) == len(h.NAMED_15) and all(x.get("read") and pair_in(x) for x in nm)))


# ==== §9-10 the manifest ===================================================================================================================
def _sha_file(path):
    hh = hashlib.sha256()
    with open(path, "rb") as fh:
        for blk in iter(lambda: fh.read(1 << 20), b""):
            hh.update(blk)
    return hh.hexdigest()


def hash_files(paths):
    paths = list(paths)
    with cf.ThreadPoolExecutor(max_workers=8) as ex:
        return dict(zip(paths, ex.map(_sha_file, paths)))


def exe_now():
    p_ = h.provenance()
    return {kk: p_.get(kk) for kk in EXE_KEYS}


def build_manifest(source, comparators, A_path, exe_ref, binding):
    """§9-10: the sha256 of the source closure, the comparators and stage A; stage A's input binding; the executable and the launcher's
    identity equal to H32''s provenance."""
    en = exe_now()
    ew = [kk for kk in EXE_KEYS if en.get(kk) != (exe_ref or {}).get(kk)]
    why = []
    if ew:
        why.append(f"the executable or launcher differs from H32''s provenance: {ew}")
    if not (binding or {}).get("pass_"):
        why.append(f"stage A's input binding fails: {binding}")
    return dict(pass_=not why, why=why, source=hash_files(source), comparators=hash_files(comparators),
                stage_A=dict(path=A_path, sha256=_sha_file(A_path), binding=binding), exe=dict(ref=dict(exe_ref or {}), now=en),
                n_source=len(list(source)), n_comparators=len(list(comparators)))


def manifest_verify(Mf):
    """Every file of the manifest still has its sha256, and the executable its identity; a changed or missing file is named."""
    Mf = Mf or {}
    allp = dict(Mf.get("source") or {})
    allp.update(Mf.get("comparators") or {})
    sa = Mf.get("stage_A") or {}
    if sa.get("path"):
        allp[sa["path"]] = sa.get("sha256")
    missing = sorted(p_ for p_ in allp if not os.path.isfile(p_))
    now = hash_files([p_ for p_ in allp if p_ not in missing])
    changed = sorted(p_ for p_, s_ in now.items() if s_ != allp[p_])
    en = exe_now()
    ew = [kk for kk in EXE_KEYS if en.get(kk) != ((Mf.get("exe") or {}).get("ref") or {}).get(kk)]
    why = []
    if not allp:
        why.append("the manifest is empty")
    if changed:
        why.append(f"{len(changed)} files changed (first {changed[0]})")
    if missing:
        why.append(f"{len(missing)} files missing (first {missing[0]})")
    if ew:
        why.append(f"the executable or launcher differs: {ew}")
    return dict(pass_=not why, why=why, changed=changed, missing=missing, exe=dict(now=en, why=ew), n=len(allp), at=time.strftime("%Y-%m-%dT%H:%M:%S"))


def source_files():
    """The import closure in the repository (the network package and every parflow/cases module loaded) and the six test files."""
    root = os.path.realpath(REPO) + os.sep
    venv = os.path.join(os.path.realpath(REPO), ".venv") + os.sep          # the interpreter's packages are not repository files
    fs = set()
    for mod in list(sys.modules.values()):
        f_ = getattr(mod, "__file__", None)
        if f_:
            f_ = os.path.realpath(f_)
            if f_.startswith(root) and not f_.startswith(venv) and f_.endswith(".py"):
                fs.add(f_)
    fs |= {os.path.realpath(os.path.join(REPO, "network", t_)) for t_ in TESTS}
    return sorted(fs)


def comparator_files(extra=()):
    """§9-10 (3): every regular file of the comparator directories and their meters, the top-level records, and the files E's readers opened
    in the dry read (outside this package's archive)."""
    dirs = [os.path.join(SRC_K, x) for x in ("H32p", "H16p", "J2p", "M_H32p", "M_H16p", "M_J2p")] + [os.path.join(SRC_M, x) for x in ("H32pp", "M_H32pp")]
    fs = set()
    for d_ in dirs:
        for dp, _dn, fn in os.walk(d_):
            fs |= {os.path.join(dp, f_) for f_ in fn if os.path.isfile(os.path.join(dp, f_)) and not os.path.islink(os.path.join(dp, f_))}
    for pat in (os.path.join(SRC_K, "W4b2k_*.json"), os.path.join(SRC_K, "*_meter.npz"), os.path.join(SRC_M, "W4b2m_*.json")):
        fs |= set(glob.glob(pat))
    out_root = os.path.realpath(OUT) + os.sep
    fs |= {p_ for p_ in extra if os.path.isfile(p_) and not os.path.realpath(p_).startswith(out_root) and os.path.realpath(p_) != os.path.realpath(A_PATH)}
    return sorted(os.path.realpath(p_) for p_ in fs)


def dry_read_paths():
    """§9-10 (3): the files under ~/parflow-runs that the H32'-side readers open (an `open` hook around _twin_side)."""
    seen, real = set(), builtins.open

    def hook(file, *a, **kw):
        try:
            p_ = os.path.realpath(os.fspath(file))
            if p_.startswith(RUNS_ROOT + os.sep):
                seen.add(p_)
        except TypeError:
            pass
        return real(file, *a, **kw)
    builtins.open = hook
    try:
        _twin_side()
    finally:
        builtins.open = real
    return sorted(seen)


def generated_inputs(out, arms, extra=()):
    """Review 2026-11-11 §5: the sha256 of this package's generated evidence a reader consumes (relative to `out`): each run's and meter's
    records, its ledger, iterate archive and meter arrays, and every deck, log and KINSOL log; `extra`: stage records (E2, the eligibility)."""
    rel = []
    for a_ in arms:
        rel += [f"{STAGE_JSON[a_]}.json", f"{_m_key(a_)}.json", f"M_{a_}_meter.npz", f"{a_}/coupled.npz", f"{a_}/iterates.json"]
        rel += sorted(os.path.relpath(p_, out) for pat in ("c*.pfidb", "c*.out.log", "c*.out.kinsol.log") for p_ in glob.glob(os.path.join(out, a_, pat)))
    rel += [f"{STAGE_JSON[x]}.json" for x in extra]
    hs = hash_files([os.path.join(out, p_) for p_ in rel if os.path.isfile(os.path.join(out, p_))])
    return {os.path.relpath(p_, out): s_ for p_, s_ in hs.items()}


def _summary_binding(out, recs):
    """Review 2026-11-11 §5: the summary's conclusions are current only when B2's manifest verifies, git HEAD, the run path's status and the
    driver equal B2's, and every generated input the stage records name keeps its sha256."""
    why = []
    mv = _summary_manifest(out)
    if mv.get("pass_") is not True:
        why.append(f"the manifest: {(mv.get('why') or ['not verified'])[:2]}")
    b_, p_ = (fl._load_json(out, STAGE_JSON[B_KEY]) or {}).get("provenance") or {}, provenance()
    why += [f"{kk} differs from {B_KEY}'s" for kk in ("git_head", "run_path_status", "driver_sha256") if b_.get(kk) != p_.get(kk)]
    for nm, R_ in recs.items():
        ins = (R_ or {}).get("inputs") or {}
        ch = [x for x, s_ in ins.items() if not os.path.isfile(os.path.join(out, x)) or _sha_file(os.path.join(out, x)) != s_]
        if ch:
            why.append(f"{nm}'s generated inputs changed or missing: {ch[:3]}")
    return dict(pass_=not why, why=why, manifest=mv)


def _require_manifest(out, stage):
    """§9-10 and §1: B's manifest verifies, and git HEAD, the run path's status and the driver's sha256 equal B's; otherwise the stage refuses."""
    B = fl._load_json(out, STAGE_JSON[B_KEY]) or {}
    Mf = B.get("manifest")
    if not Mf:
        raise SystemExit(f"{stage} refuses: {B_KEY} recorded no manifest (§9-10, §8-2)")
    v_ = manifest_verify(Mf)
    if not v_["pass_"]:
        raise SystemExit(f"{stage} refuses: the manifest frozen at B does not verify (§9-10): {v_['why'][:3]}")
    b_, p_ = B.get("provenance") or {}, provenance()
    for kk in ("git_head", "run_path_status", "driver_sha256"):
        if b_.get(kk) != p_.get(kk):
            raise SystemExit(f"{stage} refuses: {kk} differs from {B_KEY}'s record (§1; the manifest verified): {B_KEY} {b_.get(kk)}, now {p_.get(kk)}")
    return dict(pass_=True, n=v_["n"], at=v_["at"])


def _summary_manifest(out):
    Mf = (fl._load_json(out, STAGE_JSON[B_KEY]) or {}).get("manifest")
    return manifest_verify(Mf) if Mf else dict(pass_=None, why=[f"{B_KEY} recorded no manifest"])


# ==== the stages ==========================================================================================================================
def _save(out, key, rec):
    j._save(out, key, rec)


def _b_passed(out):
    B = fl._load_json(out, STAGE_JSON[B_KEY])
    if B is None or not B.get("all_pass"):
        raise SystemExit(f"{B_KEY} has not passed: nothing runs (prereg §1, §8-2)")
    return B


def power():
    return i.power()


def _power_gate(deviation, log):
    p_ = power()
    log(f"  power: {p_['source']} ({p_['text'].splitlines()[-1].strip() if p_['text'] else ''})")
    if p_["source"] != "AC" and not deviation:
        raise SystemExit("not on AC power: a launch on battery needs a W4b-2z §8 deviation first (--battery-deviation, §1)")
    return dict(p_, deviation=deviation)


def provenance():
    p_ = h.provenance()
    p_["run_path_status"] = [x for x in h._git("status", "--porcelain", "--", *RUN_PATH).splitlines() if x.strip()]
    p_["driver_sha256"] = _sha_file(os.path.abspath(__file__))
    return p_


def shared_changes():
    """§2: the run path's shared code against the registration (this driver aside)."""
    return [x for x in h._git("diff", "--name-only", REGISTERED_AT, "--", *y.RUN_PATH).splitlines() if x.strip() and not x.endswith("w4b2z.py")]


def stage_B(out, log=print, deviation=None, key="B"):
    """§2: the six test files (+ the network and cases suites if shared code changed); then §9-10's manifest. B passes only when both do."""
    import xml.etree.ElementTree as ET
    bkey = key                                                     # §8-2: B2 is the same stage under its own record
    j._refuse(out, STAGE_JSON[bkey])
    os.makedirs(out, exist_ok=True)
    pw = _power_gate(deviation, log)
    prov, ch = provenance(), shared_changes()
    net_dir = os.path.join(REPO, "network")
    t0 = time.perf_counter()

    def suite(key, cwd, args):
        xml = os.path.join(out, f"{bkey}_{key}_junit.xml")
        if os.path.exists(xml):
            raise SystemExit(f"{xml} exists (immutable)")
        p_ = subprocess.run([sys.executable, "-m", "pytest", "-p", "no:cacheprovider", f"--junitxml={xml}"] + args, cwd=cwd, capture_output=True, text=True)
        cases = {}
        for tc in ET.parse(xml).getroot().iter("testcase"):
            st = ("failed" if tc.find("failure") is not None or tc.find("error") is not None else ("skipped" if tc.find("skipped") is not None else "passed"))
            cases[f"{tc.get('classname')}::{tc.get('name')}"] = st
        counts = {x: sum(1 for v_ in cases.values() if v_ == x) for x in ("passed", "failed", "skipped")}
        return key, dict(returncode=p_.returncode, counts=counts, failed=[x for x, v_ in cases.items() if v_ == "failed"], tail=p_.stdout.splitlines()[-3:],
                         cases=(cases if key == "U" else None), wall_s=time.perf_counter() - t0)

    jobs = [("U", net_dir, list(TESTS))]
    if ch:
        jobs += [("network", net_dir, ["tests"]), ("cases", HERE, ["."])]
    with cf.ThreadPoolExecutor(max_workers=len(jobs)) as ex:
        res = dict(f_.result() for f_ in [ex.submit(suite, *jb) for jb in jobs])
    for x, v_ in res.items():
        log(f"  B {x}: {v_['counts']}; rc {v_['returncode']}; {v_['wall_s']:.0f} s")
    u = res["U"]
    tests_pass = bool(all(v_["returncode"] == 0 for v_ in res.values()) and u["counts"]["skipped"] == 0 and u["cases"])
    mf, err = None, None
    try:
        for a_ in (TWIN, KP, KPP):                                 # every lazily imported module of the launch path is loaded
            capture_call(a_)
        dry = dry_read_paths()
        src = source_files()
        rel = [os.path.relpath(p_, REPO) for p_ in src]
        dirty = [x for x in h._git("status", "--porcelain", "--", *rel).splitlines() if x.strip()]
        A = json.load(open(A_PATH))
        arch = json.load(open(os.path.join(SRC_K, "W4b2k_H32p.json")))
        mf = build_manifest(src, comparator_files(dry), A_PATH, {kk: (arch.get("provenance") or {}).get(kk) for kk in EXE_KEYS}, y.input_binding(A))
        mf.update(dirty=dirty, dry_read=dry)
        if dirty:
            mf["pass_"] = False
            mf["why"].append(f"the source closure is not clean in git: {dirty[:5]}")
    except Exception as e_:                                        # noqa: BLE001 -- recorded: B fails
        err = repr(e_)
    rec = dict(prereg=PREREG, power=pw, power_end=power(), provenance=prov, shared_changes=ch, wall_s=time.perf_counter() - t0, results=res,
               tests_pass=tests_pass, u_pass=bool(u["returncode"] == 0 and u["counts"]["failed"] == 0 and u["counts"]["skipped"] == 0 and u["cases"]),
               manifest=mf, manifest_error=err, all_pass=bool(tests_pass and mf and mf.get("pass_")), stage=bkey)
    _save(out, STAGE_JSON[bkey], rec)
    log(f"  {bkey}: tests {tests_pass}; manifest {(mf or {}).get('pass_')} ({(mf or {}).get('n_source')} source, {(mf or {}).get('n_comparators')} comparator "
        f"files; {(mf or {}).get('why')}; {err}); all pass {rec['all_pass']}; {rec['wall_s']:.0f} s")
    if not rec["all_pass"]:
        raise SystemExit(f"{bkey} failed: nothing runs (prereg §1)")


def _finish(rec, wd, log=print):
    h._finish(rec, wd, log)


def stage_run(out, arm, log=print, deviation=None):
    """§1, §9-2, §9-12: K' after B; K'' after E's gated 'pass'; a fresh directory; the manifest; the power; the call checked before the
    launch and on the real call; the outcome, the stop and the end power written on every return once launched."""
    j._refuse(out, STAGE_JSON[arm])
    wd = os.path.join(out, arm)
    if os.path.exists(wd):
        raise SystemExit(f"{wd} exists: a run directory is fresh (§9-12)")
    _b_passed(out)
    if arm == KPP:
        E = j._need(out, STAGE_JSON[AMEND_E], f"{AMEND_E} has not run: K'' needs {AMEND_E}'s gated 'pass' (§1, §8-2)")
        if not E.get("k2_eligible"):
            raise SystemExit(f"{AMEND_E}'s comparison K' - H32' does not read 'pass' ({(E.get('comparison') or {}).get('state')}): K'' is not run "
                             "(§1, §9-7, §8-2)")
    mv = _require_manifest(out, arm)
    pw = _power_gate(deviation, log)
    g = _call_gate_now(arm)
    if not g.get("pass_"):
        raise SystemExit(f"{arm} refuses: the call check fails (§9-2): {list(g.get('why') or [])[:3]}")
    prov = provenance()
    gs = {kk: v_ for kk, v_ in g.items() if kk != "expected"}
    rec = None
    try:
        rec, wd_ = _guarded_arm_run(out, arm, g.get("expected"), log)
        rec.update(power=pw, provenance=prov, call_gate=gs, manifest_check=mv,
                   eligibility_sha256=(_sha_file(os.path.join(out, STAGE_JSON[AMEND_E] + ".json")) if arm == KPP else None))
        _finish(rec, wd_, log)
        rec["outcome"] = "ran"
    except BaseException as err:                                   # noqa: BLE001 -- recorded, then raised
        rec = dict(rec or {}, prereg=PREREG, arm=arm, power=pw, provenance=prov, call_gate=gs, manifest_check=mv, outcome=f"error: {err!r}")
        rec["power_end"] = power()
        _save(out, STAGE_JSON[arm], rec)
        raise
    rec["power_end"] = power()
    _save(out, STAGE_JSON[arm], rec)
    log(f"  {arm}: saved ({(rec.get('reached') or [])[-1:]} reached; stopped {rec.get('stopped')}; infeasible {rec.get('infeasible')}; "
        f"{rec.get('wall_s', 0):.0f} s)")


def _geom():
    return k._geom()


def stage_M(out, arm, log=print, deviation=None):
    """§2: H1's meter on the run's booked chunks to its last endpoint under the 15-min deadline (W4b-2k's replay loop); a fresh meter
    directory; the JSON written in every case."""
    key = _m_key(arm)
    j._refuse(out, key)
    md = os.path.join(out, f"M_{arm}")
    if os.path.exists(md):
        raise SystemExit(f"{md} exists: a meter directory is fresh (§9-12)")
    _b_passed(out)
    X = j._need(out, STAGE_JSON[arm], f"{arm} has not run")
    mv = _require_manifest(out, f"M_{arm}")
    rec = dict(prereg=PREREG, arm=arm, power=_power_gate(deviation, log), provenance=provenance(), deadline_s=M_DEADLINE_S, manifest_check=mv)
    wd = os.path.join(out, arm)
    try:
        if not X.get("reached"):
            rec["not_read"] = f"{arm} reached no endpoint"
            return
        try:
            t, rows = k._ledger(wd)
        except (OSError, KeyError, ValueError) as err:
            rec["not_read"] = f"{arm}: no ledger ({err!r})"
            return
        t0 = time.perf_counter()
        deadline = _clock() + M_DEADLINE_S
        n = r._ix(t, max(X["reached"]))
        try:
            g, reg = _geom()
            recs, meters, info = k.replay_set(out, f"M_{arm}", wd, rows, n, 1.0, g, reg, True, deadline=deadline, clock=_clock, log=log, booked=True)
            q._save_meters(os.path.join(out, f"M_{arm}_meter.npz"), meters)
        except Exception as err:                                   # noqa: BLE001 -- recorded; the JSON is written
            recs, info = [], dict(deadline_hit=False, error=repr(err), n=n, n_done=0)
        pad = [None] * max(0, n - len(recs))
        per = [None if x.get("stalled") else x.get("resid_ss_meter") for x in recs] + pad
        cR = [None if x.get("stalled") else x.get("c_R") for x in recs] + pad
        eq = [bool((x.get("logs") or {}).get("equal")) for x in recs if not x.get("stalled")]
        rec.update(chunks=recs, info=info, n=n, metered=sum(1 for x in recs if not x.get("stalled")),
                   stalled=[x["k"] for x in recs if x.get("stalled")] + list(range(len(recs), n)), I1=q._gate_summary(recs, "I1"),
                   I2=q._gate_summary(recs, "I2"), resid_ss_to=q._to_endpoints(t, per), c_R_to=q._to_endpoints(t, cR),
                   steps=int(sum(int(x.get("steps") or 0) for x in recs)), norms=k.norm_gate([x.get("norms") for x in recs] + pad),
                   logs=dict(all_equal=bool(recs and len(eq) == n and all(eq)),
                             not_equal=[x["k"] for x in recs if not x.get("stalled") and not (x.get("logs") or {}).get("equal")]),
                   replay_wall_s=info.get("wall_s"), wall_s=time.perf_counter() - t0, cost_limited=bool(info.get("deadline_hit")))
        log(f"  M {arm}: {rec['metered']} / {n} chunks; {rec['wall_s']:.0f} s; M-I1 {rec['I1']['pass_']}; M-I2 {rec['I2']['pass_']}; logs equal "
            f"{rec['logs']['all_equal']}; norms {rec['norms']['state']}; deadline hit {info.get('deadline_hit')}")
    finally:
        rec["power_end"] = power()
        _save(out, key, rec)


@contextlib.contextmanager
def _as_h(arm):
    saved_json, saved_m = dict(h.STAGE_JSON), h._m_key
    h.STAGE_JSON[arm] = STAGE_JSON[arm]
    h._m_key = lambda a_: _m_key(a_)
    try:
        yield
    finally:
        h.STAGE_JSON.clear()
        h.STAGE_JSON.update(saved_json)
        h._m_key = saved_m


@functools.lru_cache(maxsize=1)
def _shared():
    A = h._archived()
    return dict(keys=A["keys"], R=h._readers())


def _part_rec(P):
    P = P or {}
    return dict({kk: P.get(kk) for kk in ("acc", "items", "m43", "event_status", "obs", "facts", "named", "line", "read_tb")},
                events=(P.get("events") or {}).get("events"), events_m43=(P.get("events") or {}).get("m43"))


def _k_part(out, arm):
    """One run's evidence: W4b-2h's run part against W''' (acceptance, items, M40/M43 in the A record, events), the booked records, D, the
    meter and V. A run whose readers fail is recorded as not read (its comparisons 'incomplete')."""
    X = j._need(out, STAGE_JSON[arm], f"{arm} has not run")
    wd = os.path.join(out, arm)
    S = _shared()
    R = S["R"]
    try:
        with _as_h(arm):
            P = h._run_part(out, arm, R["base"], R["clo"], R["taus"], R["Cn"], R["t62"], R["Eq"], R["loc3"], R["m3"].get("pass_"), R["thr"], S["keys"])
    except Exception as err:                                       # noqa: BLE001 -- recorded: nothing of this run is read
        P = dict(items=[], acc=dict(ran=bool(X.get("reached")), acceptance=f"not read ({err!r})"), m43=dict(pass_=False), event_status={},
                 events=dict(status="not read"), line=f"not read ({err!r})", error=repr(err))
    recs = booked_records(wd) if os.path.exists(os.path.join(wd, "coupled.npz")) else []
    ref_dir = os.path.join(SRC_K, TWIN) if arm == KP else os.path.join(out, KP)
    D = deck_gate_dir(arm, wd, ref_dir, recs, list(X.get("schedule") or []))
    M = fl._load_json(out, _m_key(arm))
    return dict(P=P, X=X, D=D, M=M, V=k.coupled_valid(D, X, M), recs=recs)


def _twin_side():
    """H32''s archived evidence (read only): the keys and readers, its items, acceptance and V (the review's, §9-5), strict M43 at 40
    substeps, its located events, the 37 host' items, the descriptive members, the window rows, its far pressures and delivery, the b."""
    S = _shared()
    Ek = json.load(open(os.path.join(SRC_K, "W4b2k_E.json")))
    Rk = fl._load_json(SRC_K, "W4b2k_review")
    Wk = json.load(open(os.path.join(SRC_K, "W4b2k_window.json")))
    Em = json.load(open(os.path.join(SRC_M, "W4b2m_E.json")))
    wd = os.path.join(SRC_K, TWIN)
    z_ = dict(np.load(os.path.join(wd, "coupled.npz"), allow_pickle=True))
    with open(os.path.join(wd, "iterates.json")) as fh:
        it = json.load(fh)
    rows = {int(x["chunk"]): x for x in json.loads(str(z_["rows"]))}
    tw = Ek["runs"][TWIN]
    m43 = h.m43_dir(wd, TWIN_SUBSTEPS)
    bmap = {tuple(j._key(x)): float(x["b"]) for x in tw["items"] if x.get("comparable")}
    return dict(keys=S["keys"], R=S["R"], items=tw["items"], acc=tw["acc"], valid=twin_valid(Ek, Rk), m43=m43,
                loc=h._located(SRC_K, TWIN, S["R"]["thr"], m43), read_tb=(tw["acc"].get("reads") or {}).get(str(T_B)),
                at29=[x["key"] for x in (Ek["comparisons"]["host"].get("exceed") or [])], beyond=m.beyond(tw["items"], TWIN),
                desc=dict(J2p=(Ek["runs"]["J2p"]["items"], "J2p"), H16p=(Ek["runs"]["H16p"]["items"], "H16p"), H32pp=(Em["run"]["items"], "H32pp")),
                window=Wk.get("rows"), z=z_, far=psi_far(it), delivery=delivery(it, rows),
                b_total=bmap.get(("V_F", "total", None, E29)), b_row8=bmap.get(("V_F", "row", 8, E29)))


def _clock_of(out, arm, acceptance):
    """§9-3, §9-4 on a run directory: stage A bound and its chain rebuilt, the booked records, every evaluation, the four parts."""
    try:
        A = json.load(open(A_PATH))
    except (OSError, ValueError) as err:
        A = {}
        bind = dict(pass_=False, why=repr(err))
    else:
        bind = y.input_binding(A)
    cp = chain_prediction(A) if A else dict(ok=False, why=["stage A is not read"], chain=None)
    wd = os.path.join(out, arm)
    recs = booked_records(wd) if os.path.exists(os.path.join(wd, "coupled.npz")) else []
    ev = evaluations(wd, [x.get("name") for x in recs])
    model = cp["chain"] if (cp["ok"] and bind.get("pass_")) else None
    R_ = clock_reading(model, recs, list(A.get("durations") or []), ev, acceptance)
    R_.update(chain_prediction=dict(ok=cp["ok"], why=cp["why"]), binding=bind, evaluations=len(ev))
    return R_


def _rain_off(out, arm, tw, m43_x=None):
    """§3.5 as amended §9-6: K''s window rows beside H32''s (and H16''s and J2''s from the archive), the capture and the delivery, psi_far
    as K' - H32', the dense trench volume matched per chunk, normalised by the V_F b at 0.29165 d."""
    wd = os.path.join(out, arm)
    try:
        z_ = dict(np.load(os.path.join(wd, "coupled.npz"), allow_pickle=True))
        rows = json.loads(str(z_["rows"]))
        with open(os.path.join(wd, "iterates.json")) as fh:
            it = json.load(fh)
        win = k.window_rows(rows, z_, k.WINDOW)
    except Exception as err:                                       # noqa: BLE001 -- recorded: the follow-through is not read
        return dict(read=False, why=[repr(err)])
    by = {int(x["chunk"]): x for x in rows}
    fx, fy = psi_far(it), tw.get("far") or {}
    far = dict(K=fx, H32p=dict(ok=fy.get("ok"), why=fy.get("why")))
    if fx["ok"] and fy.get("ok"):
        d_ = np.asarray(fx["psi"], float) - np.asarray(fy["psi"], float)
        ix = np.unravel_index(int(np.argmax(np.abs(d_))), d_.shape)
        far.update(diff=d_.tolist(), max_abs_m=float(np.abs(d_).max()), at=dict(segment=fx["sids"][ix[0]], band=int(ix[1])))
    dense = dense_gated(z_, tw.get("z") or {}, DENSE_CHUNKS, SETTINGS[arm]["network_substeps"], TWIN_SUBSTEPS, m43_x, (tw.get("m43") or {}).get("pass_"))
    if dense.get("read") and tw.get("b_total") and tw.get("b_row8"):
        dense.update(over_b(dense["dV"], tw["b_total"], tw["b_row8"]), b_total_m3=tw["b_total"], b_row8_m3=tw["b_row8"])
        dense.pop("dV", None)
    return dict(read=True, window=dict(K=win, archived=tw.get("window")), delivery=dict(K=delivery(it, by), H32p=tw.get("delivery")), far=far, dense=dense,
                frozen_context=dict(R0_32_to_64_L=0.012452381, base_unit_64_to_512_L=0.024308026, projection_b=0.062, projection_other_b=0.160,
                                    note="frozen context (F7): not forecasts; no reading compares them"))


def _facts(P, X, D, M, ok, clock):
    """The facts the predictions read (§9-8), each part apart."""
    P, X = P or {}, X or {}
    acc = P.get("acc") or {}
    m40 = i.m40_check(X.get("M40"), i.M40_PER_CHUNK * N_CHUNKS)
    m43 = P.get("m43") or {}
    rungs = [c_.get("rung") for c_ in ((X.get("rungs") or {}).get("chunks") or [])]
    rz = False if any(x != 0 for x in rungs) else (True if len(rungs) == N_CHUNKS else None)
    rs = ((M or {}).get("resid_ss_to") or {}).get(str(T_B)) if M and not M.get("not_read") else None
    a6 = (((acc.get("A") or {}).get("A6")) or {}).get("pass_")
    est = P.get("event_status") or {}
    return dict(reached_t_b=bool(acc.get("reached_t_b")), acceptance=acc.get("acceptance"), flagged=acc.get("flagged"), rung2=acc.get("rung2_chunks"),
                rungs_zero=rz, M40=bool(m40["pass_"]), M43=bool(m43.get("pass_")), M43_chunks=m43.get("chunks"), D=bool((D or {}).get("pass_")), valid=ok,
                native_failures=(X.get("native") or {}).get("failures"), steps=(X.get("accepted_steps") or {}).get("steps"),
                nni=((X.get("accepted_steps") or {}).get("nni") if acc.get("reached_t_b") else None),
                dump_retries=list((X.get("dump_retries") or {}).get("accepted") or []), one_share=k._one_share(M),
                R_L=(None if rs is None else float(rs) / LITRE), R_L_at={e: (None if v_ is None else float(v_) / LITRE) for e, v_ in
                                                                        (((M or {}).get("resid_ss_to") or {}).items())},
                A6=a6, events4=events4(P.get("events"), m43.get("pass_")),
                events=dict((x, est.get(x)) for x in ("status", "complete", "all_ok", "n_bad", "n_not_read")), clock=(clock or {}).get("state"))


def _events_b3(P, tw, arm, base):
    """§3.4: the event comparisons at b/3, the resolution check on (descriptive); a pair read only when strict M43 passes on both members
    and both are accepted."""
    try:
        return h.events_desc(h.events_between(base["loc"], (base.get("m43") or {}).get("pass_"), P.get("loc"), (P.get("m43") or {}).get("pass_"),
                                              tw["R"]["Eq"], P.get("read_tb"), arm, scale=h.SETTLED_FRAC, resolution=True, read_base=base.get("read_tb")))
    except Exception as err:                                       # noqa: BLE001 -- descriptive: recorded as not read
        return dict(status=f"not read ({err!r})")


def stage_E(out, log=print, key="E"):
    """§3.2-§3.9 as amended §9: K''s D, acceptance and V; K' - H32' at b/3 with V on both; the reported parts; the clock in four parts;
    the rain-off follow-through; the descriptive comparisons; the b/3 events; K'''s eligibility (the gated 'pass')."""
    j._refuse(out, STAGE_JSON[key])                                # §8-2: E2 is this reading with the corrected D, beside the registered E
    if key == AMEND_E:
        j._need(out, STAGE_JSON["E"], "the registered E has not run: E2 is written beside it (§8-2)")
    X = j._need(out, STAGE_JSON[KP], f"{KP} has not run")
    if X.get("reached") and fl._load_json(out, _m_key(KP)) is None:
        raise SystemExit(f"{KP} reached an endpoint but its meter has not run")
    mv = _require_manifest(out, "E")
    t0 = time.perf_counter()
    tw = _twin_side()
    kp = _k_part(out, KP)
    P, D, M = kp["P"], kp["D"], kp["M"]
    ok, vwhy = kp["V"]
    scr = k.screen(P["items"], P["acc"], KP, D, tw["items"], tw["acc"], TWIN, None, tw["keys"])
    gate = v_gate(scr, ok, tw.get("valid"), KP, TWIN)
    clock = _clock_of(out, KP, (P.get("acc") or {}).get("acceptance"))
    facts = _facts(P, kp["X"], D, M, ok, clock)
    rep = reported(scr, tw.get("at29"))
    rain = _rain_off(out, KP, tw, (P.get("m43") or {}).get("pass_"))
    desc = {f"Kp-{nm}": desc_summary(h.signed(P["items"], KP, items, lab, tw["keys"])) for nm, (items, lab) in (tw.get("desc") or {}).items()}
    evd = _events_b3(P, tw, KP, tw) if tw.get("loc") is not None else dict(status="not read (no H32' brackets)")
    beyond = m.beyond(P["items"], KP) if P.get("items") else []
    qual = dict(clock={KP: clock.get("state")}, m40={KP: facts.get("M40")}, m43={KP: facts.get("M43")}, events={KP: facts.get("events")})
    dec = decision(gate["state"], None, qual) if gate["state"] != "pass" else dict(decision(gate["state"], None, qual), pending="K'' (tolK) decides the row")
    lines = dict(Kp=(P.get("line") or "") + ("" if ok else f"; V fails ({'; '.join(vwhy[:3])})"), clock=f"the clock: {clock.get('state')}",
                 comparison=f"K' - H32': {gate['state']}" + (" ('confirmed at C' (finite joint check)')" if gate["state"] == "pass" else "")
                            + (f" ({'; '.join(gate['why'])})" if gate["why"] else ""), decision=dec["row"])
    rec = dict(prereg=PREREG, run=_part_rec(P), facts=facts, D=D, V=dict(valid=ok, why=vwhy), twin_valid=tw.get("valid"),
               comparison=dict(gate, max_over_b=scr.get("max_over_b"), at=scr.get("at"), n_exceed=scr.get("n_exceed")), screen=scr, reported=rep,
               clock=clock, rain_off=rain, descriptive=desc, events_b3=evd, beyond=dict(Kp=beyond, H32p=tw.get("beyond"), equal=(beyond == tw.get("beyond"))),
               k2_eligible=bool(gate["state"] == "pass"), decision=dec, manifest_check=mv, package=dict(lines=lines), wall_s=time.perf_counter() - t0,
               stage=key, post_hoc=(POST_HOC if key == AMEND_E else None), inputs=generated_inputs(out, [KP]))
    _save(out, STAGE_JSON[key], rec)
    log(f"  {key}: {lines}; max {scr.get('max_over_b')} b at {scr.get('at')}; V {ok}; twin V {tw.get('valid')}; {rec['wall_s']:.0f} s")


def stage_EK(out, log=print):
    """§3.6 as amended §9-7: K'''s D, acceptance and V; tolK = K'' - K' at b/3 with V on both; K'''s clock and its difference from K''s;
    K'''s tolerance status; K'' - H32'' (descriptive)."""
    j._refuse(out, STAGE_JSON["EK"])
    X = j._need(out, STAGE_JSON[KPP], f"{KPP} has not run")
    if X.get("reached") and fl._load_json(out, _m_key(KPP)) is None:
        raise SystemExit(f"{KPP} reached an endpoint but its meter has not run")
    E = j._need(out, STAGE_JSON[AMEND_E], f"{AMEND_E} has not run")
    mv = _require_manifest(out, "EK")
    t0 = time.perf_counter()
    S = _shared()
    kq, kp = _k_part(out, KPP), _k_part(out, KP)
    Pq, Pp = kq["P"], kp["P"]
    okq, vwhy = kq["V"]
    okp_stored, okp_fresh = (E.get("V") or {}).get("valid"), kp["V"][0]
    okp = okp_stored if okp_fresh is okp_stored else None          # review 2026-11-11 §5: the recomputed V must equal E2's
    scr = k.screen(Pq["items"], Pq["acc"], KPP, kq["D"], Pp["items"], Pp["acc"], KP, kp["D"], S["keys"])
    gate = v_gate(scr, okq, okp, KPP, KP)
    if okp_fresh is not okp_stored:
        gate["why"].append(f"{KP}'s V recomputed ({okp_fresh}) differs from {AMEND_E}'s ({okp_stored})")
    clock = _clock_of(out, KPP, (Pq.get("acc") or {}).get("acceptance"))
    facts = _facts(Pq, kq["X"], kq["D"], kq["M"], okq, clock)
    status = {"pass": "pass (x0.001 against x0.0001 at the finest setting)", "exceeds": "exceeds"}.get(gate["state"], "untested")
    desc = {"Kpp-H32pp": _kpp_desc(Pq, S["keys"])}
    lines = dict(Kpp=(Pq.get("line") or "") + ("" if okq else f"; V fails ({'; '.join(vwhy[:3])})"), clock=f"K''s clock: {clock.get('state')}",
                 tolK=f"tolK = K'' - K': {gate['state']}" + (f" ({'; '.join(gate['why'])})" if gate["why"] else ""), status=f"K''s tolerance status: {status}")
    rec = dict(prereg=PREREG, launched=True, run=_part_rec(Pq), facts=facts, D=kq["D"], V=dict(valid=okq, why=vwhy),
               tolK=dict(gate, max_over_b=scr.get("max_over_b"), at=scr.get("at"), n_exceed=scr.get("n_exceed")), screen=scr, reported=reported(scr, []),
               clock=clock, clock_vs_Kp=clock_diff(kp["recs"], kq["recs"]), status=status, descriptive=desc, manifest_check=mv,
               package=dict(lines=lines), wall_s=time.perf_counter() - t0, inputs=generated_inputs(out, [KP, KPP], extra=(AMEND_E,)))
    _save(out, STAGE_JSON["EK"], rec)
    log(f"  EK: {lines}; tolK max {scr.get('max_over_b')} b at {scr.get('at')}; {rec['wall_s']:.0f} s")


def _kpp_desc(Pq, keys):
    if not (Pq or {}).get("items"):
        return None
    Em = json.load(open(os.path.join(SRC_M, "W4b2m_E.json")))
    return desc_summary(h.signed(Pq["items"], KPP, Em["run"]["items"], "H32pp", keys))


def stage_summary(out, log=print):
    """§3.9, §9-8, §9-9: the predictions clause by clause; the decision row with its qualifiers; the manifest read again and reported."""
    j._refuse(out, STAGE_JSON["summary"])
    B, E, E2, EK = (fl._load_json(out, STAGE_JSON[x]) for x in ("B", "E", AMEND_E, "EK"))
    mv = _summary_manifest(out)
    P = score_predictions(B, E, None)                             # §8-2: registered -- the registered E (under it the second run does not run)
    Pp = score_predictions(B, E2, EK) if E2 is not None else None  # post hoc -- E2 and EK
    reg_dec = _decision_of(E, None)
    dec = dict(_decision_of(E2, EK), post_hoc="after the post-failure amendment §8-2") if E2 is not None else reg_dec
    lines = dict(((E2 or E or {}).get("package") or {}).get("lines") or {}, **(((EK or {}).get("package") or {}).get("lines") or {}))
    if dec:
        lines["decision"] = dec["row"] + ("" if dec["complete_package"] else f" (open audit: {dec['open_audit']})") + (" (post hoc, §8-2)" if E2 else "")
    if reg_dec:
        lines["registered_decision"] = reg_dec["row"]
    sc = lambda Q: dict(hits=[p_ for p_ in ORDER if Q[p_]["hit"] is True], misses=[p_ for p_ in ORDER if Q[p_]["hit"] is False],   # noqa: E731
                        not_scoreable=[p_ for p_ in ORDER if Q[p_]["hit"] is None])
    bind = _summary_binding(out, {"E": E, AMEND_E: E2, "EK": EK})
    if dec is not None and not bind["pass_"]:                      # review 2026-11-11 §5: a failed binding prevents a current conclusion
        dec = dict(row=f"not current ({bind['why'][0]})", complete_package=False, open_audit=["the binding"] + list(bind["why"]), qualifiers=[],
                   historical=dec, post_hoc=dec.get("post_hoc"))
        lines["decision"] = dec["row"]
    rec = dict(prereg=PREREG, predictions=P, **sc(P), predictions_post_hoc=Pp, scores_post_hoc=(sc(Pp) if Pp else None), registered_decision=reg_dec,
               decision=dec, manifest=mv, binding=bind, current=bool(bind["pass_"]), package=dict(lines=lines),
               note="the registered scoring reads the registered E; the post hoc scoring E2 and EK (§8-2); 'current' needs the binding (review 2026-11-11 §5)")
    _save(out, STAGE_JSON["summary"], rec)
    log(f"  summary: {lines}; registered hits {rec['hits']} misses {rec['misses']} not scoreable {rec['not_scoreable']}; post hoc "
        f"{rec['scores_post_hoc']}; manifest {mv.get('pass_')}")


def _dense_qual(E):
    d_ = ((E or {}).get("rain_off") or {}).get("dense")
    if d_ is None:
        return None
    if not d_.get("read"):
        return dict(read=False, why=d_.get("why"))
    mx = lambda xs: max((abs(float(v_)) for v_ in (xs or [])), default=None)      # noqa: E731
    return dict(read=True, max_abs_total_over_b=mx(d_.get("total")), max_abs_row_over_b=mx(d_.get("row8")), row=8)


def _decision_of(E, EK, dense=None):
    if E is None:
        return None
    fk, fq = (E.get("facts") or {}), ((EK or {}).get("facts") or {})
    cu = lambda R_: (None if R_ is None else sum(int(((((R_.get("clock") or {}).get("c") or {}).get(x) or {}).get("n_unread") or 0)) for x in ("booked", "discarded")))  # noqa: E731
    qual = dict(clock={KP: fk.get("clock"), KPP: (fq.get("clock") if EK else None)}, m40={KP: fk.get("M40"), KPP: (fq.get("M40") if EK else None)},
                m43={KP: fk.get("M43"), KPP: (fq.get("M43") if EK else None)}, events={KP: fk.get("events"), KPP: (fq.get("events") if EK else None)},
                c_unread={KP: cu(E), KPP: cu(EK)}, dense=(dense if dense is not None else _dense_qual(E)),
                events_b3={KP: (E.get("events_b3") if isinstance(E.get("events_b3"), dict) else None)})
    return decision((E.get("comparison") or {}).get("state"), ((EK or {}).get("tolK") or {}).get("state"), qual)


def _dense_rows(dense, tw):
    """Review 2026-11-11 §4: every V_F row and the total, each over its own V_F b at 0.29165 d; the samples above b/3 and their span."""
    if not (dense or {}).get("read"):
        return dict(read=False, why=(dense or {}).get("why"))
    bmap = {tuple(j._key(x)): float(x["b"]) for x in tw["items"] if x.get("comparable")}
    dV, t = np.asarray(dense["dV"], float), np.asarray(dense["t"], float)
    out = {}
    for lab, series, b_ in [("total", dV.sum(axis=1), bmap.get(("V_F", "total", None, E29)))] + \
                           [(f"row {r_}", dV[:, r_], bmap.get(("V_F", "row", r_, E29))) for r_ in range(dV.shape[1])]:
        if not b_:
            out[lab] = dict(read=False)
            continue
        x = series / b_
        hi = np.abs(x) > h.SETTLED_FRAC
        ix = int(np.argmax(np.abs(x)))
        out[lab] = dict(read=True, b_m3=b_, min_over_b=float(x.min()), max_over_b=float(x.max()), max_abs_at_t=float(t[ix]), final_over_b=float(x[-1]),
                        n_above_third=int(hi.sum()), span=([float(t[hi].min()), float(t[hi].max())] if hi.any() else None),
                        peak_d_L=float(series[ix]) / LITRE)
    return dict(read=True, n=int(t.size), rows=out, above_third=[lab for lab, v_ in out.items() if v_.get("n_above_third")],
                note="sampled differences over the fixed endpoint budget at 0.29165 d; not a registered screen")


def stage_review(out, log=print):
    """Codex's landed review (2026-11-11): the landed archive re-read with the corrected readers -- D with its value checks on both runs;
    the clock readers with their identity, cardinality, terminal-step and history checks; K'' against K' on full step vectors; the dense
    trench volume behind strict M43 on both members, every row and the total; the decision with the corrected qualifiers; the bindings
    (B2's manifest, the generated inputs); both scorings with the hardened scorer. Post hoc, archive only; no landed JSON is rewritten."""
    key = "W4b2z_review"
    j._refuse(out, key)
    S0 = j._need(out, STAGE_JSON["summary"], "the summary has not run")
    B, E, E2, EK = (j._need(out, STAGE_JSON[x]) for x in ("B", "E", AMEND_E, "EK"))
    t0 = time.perf_counter()
    tw = _twin_side()
    X = {a_: j._need(out, STAGE_JSON[a_]) for a_ in RUNS}
    recs = {a_: booked_records(os.path.join(out, a_)) for a_ in RUNS}
    ref = {KP: os.path.join(SRC_K, TWIN), KPP: os.path.join(out, KP)}
    Dv = {a_: deck_gate_dir(a_, os.path.join(out, a_), ref[a_], recs[a_], X[a_]["schedule"], values=True) for a_ in RUNS}
    acc = {KP: ((E2.get("run") or {}).get("acc") or {}).get("acceptance"), KPP: ((EK.get("run") or {}).get("acc") or {}).get("acceptance")}
    clk = {a_: _clock_of(out, a_, acc[a_]) for a_ in RUNS}
    cdiff = clock_diff(recs[KP], recs[KPP])
    zk = dict(np.load(os.path.join(out, KP, "coupled.npz"), allow_pickle=True))
    m43k = bool((E2.get("facts") or {}).get("M43") and (E2.get("facts") or {}).get("M43_chunks") == N_CHUNKS)
    dense = dense_gated(zk, tw["z"], DENSE_CHUNKS, SETTINGS[KP]["network_substeps"], TWIN_SUBSTEPS, m43k, (tw.get("m43") or {}).get("pass_"))
    drows = _dense_rows(dense, tw)
    worst = max(((lab, max(abs(v_["min_over_b"]), abs(v_["max_over_b"]))) for lab, v_ in (drows.get("rows") or {}).items() if v_.get("read") and lab != "total"),
                key=lambda x: x[1], default=(None, None))
    dq = (dict(read=True, max_abs_total_over_b=max(abs(drows["rows"]["total"]["min_over_b"]), abs(drows["rows"]["total"]["max_over_b"])),
               max_abs_row_over_b=worst[1], row=(worst[0] or "").replace("row ", "")) if drows.get("read") else dict(read=False, why=drows.get("why")))
    E2c = dict(E2, clock=clk[KP])
    EKc = dict(EK, clock=clk[KPP])
    dec = dict(_decision_of(E2c, EKc, dense=dq), post_hoc="after the post-failure amendment §8-2; qualifiers as corrected by the 2026-11-11 review")
    reg = _decision_of(E, None)
    ev = ((E2.get("run") or {}).get("events")) or []
    ev_counts = dict(both_observed=sum(1 for x in ev if x.get("kind") == "both observed"), other=sum(1 for x in ev if x.get("kind") != "both observed"),
                     within=sum(1 for x in ev if x.get("located") == j.W_IN))
    mv = manifest_verify((fl._load_json(out, STAGE_JSON[B_KEY]) or {}).get("manifest"))
    Mf = (fl._load_json(out, STAGE_JSON[B_KEY]) or {}).get("manifest") or {}
    changed = set(mv.get("changed") or [])
    bind = dict(manifest=dict(source_changed=sorted(changed & set(Mf.get("source") or {})), comparators_changed=sorted(changed & set(Mf.get("comparators") or {})),
                              stage_A_changed=bool((Mf.get("stage_A") or {}).get("path") in changed), missing=mv.get("missing"), exe=mv.get("exe"), n=mv.get("n")),
                generated=dict(Kp_Kpp=generated_inputs(out, [KP, KPP]), records={x: _sha_file(os.path.join(out, STAGE_JSON[x] + ".json")) for x in ("E", AMEND_E, "EK", "summary")}),
                eligibility_recorded=X[KPP].get("eligibility_sha256"),
                note="the source closure changed by design (this integration's reader corrections); the comparators, stage A and the executable are the binding that matters for the landed evidence")
    P_reg, P_post = score_predictions(B, E, None), score_predictions(B, E2, EK)
    same = dict(registered=all(P_reg[p_]["hit"] == S0["predictions"][p_]["hit"] for p_ in ORDER),
                post_hoc=all(P_post[p_]["hit"] == S0["predictions_post_hoc"][p_]["hit"] for p_ in ORDER))
    rec = dict(prereg=PREREG, review="validation/sanity/W4b-2z_critical_review__2026-11-11.md (untracked)", provenance=provenance(),
               D_values={a_: {kk: Dv[a_].get(kk) for kk in ("pass_", "n_decks", "n_bad", "bad", "differ", "why")} for a_ in RUNS},
               clock={a_: dict(state=clk[a_]["state"], a=clk[a_]["a"]["state"], b=clk[a_]["b"]["state"], a_extra=clk[a_]["a"].get("extra"),
                               c=clk[a_]["c"], p3=clk[a_]["p3"], evaluations=clk[a_].get("evaluations")) for a_ in RUNS},
               clock_vs_Kp=dict(differ=cdiff["differ"], unread=cdiff["unread"], steps=cdiff["steps"]),
               dense=dict(gate=dict(Kp_M43=m43k, H32p_M43=(tw.get("m43") or {}).get("pass_")), extra=dense.get("extra"), rows=drows),
               events=dict(against_W3=ev_counts, direct_b3=(E2.get("events_b3") or {}).get("counts")),
               decision=dec, registered_decision=reg, binding=bind, scores=dict(registered=P_reg, post_hoc=P_post, equal_to_landed=same),
               wall_s=time.perf_counter() - t0)
    _save(out, key, rec)
    log(f"  review: D values {[(a_, Dv[a_]['pass_'], Dv[a_].get('n_bad')) for a_ in RUNS]}; clocks {[(a_, clk[a_]['state']) for a_ in RUNS]}; K'' vs K' differ "
        f"{len(cdiff['differ'])}; dense above b/3 {drows.get('above_third')}; decision {dec['row']} complete {dec['complete_package']} audit {dec['open_audit']}; "
        f"binding comparators changed {len(bind['manifest']['comparators_changed'])}, source changed {len(bind['manifest']['source_changed'])}; "
        f"scores equal {same}; {rec['wall_s']:.0f} s")


STAGES = dict(E=stage_E, E2=lambda out, log=print: stage_E(out, log, key=AMEND_E), EK=stage_EK, summary=stage_summary, review=stage_review)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stage", required=True, choices=sorted(list(STAGES) + list(RUNS) + ["B", "B2", "M"]))
    ap.add_argument("--arm", choices=RUNS, help="M only: the run to meter")
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--battery-deviation", default=None, help="the W4b-2z prereg §8 deviation that permits a launch on battery (§1)")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    tag = args.stage + (f"_{args.arm}" if args.stage == "M" else "")
    log_path = os.path.join(args.out, f"stage_{tag}.log")

    def log(msg):
        print(msg, flush=True)
        with open(log_path, "a") as f_:
            f_.write(msg + "\n")
    log(f"== W4b-2z stage {tag} {time.strftime('%Y-%m-%dT%H:%M:%S')}")
    if args.stage == "M":
        if not args.arm:
            raise SystemExit("--stage M needs --arm")
        stage_M(args.out, args.arm, log, deviation=args.battery_deviation)
    elif args.stage in RUNS:
        stage_run(args.out, args.stage, log, deviation=args.battery_deviation)
    elif args.stage in ("B", "B2"):
        stage_B(args.out, log, deviation=args.battery_deviation, key=args.stage)
    else:
        STAGES[args.stage](args.out, log)


if __name__ == "__main__":
    main()
