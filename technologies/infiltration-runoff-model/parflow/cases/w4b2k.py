#!/usr/bin/env python3
"""W4b-2k (docs/plans/2026-11-02-W4b-2k-host-tolerance-prereg.md, as amended §9 and §8-1): the host solver tolerance at the fine host
cap. The one change: host_tol_factor 0.01 -> 0.001 (ResidualTol 1e-8 -> 1e-9).
    L32, L16          H32's and H16's 80 booked chunks replayed from their archived starts at tol_mult 0.1 (W4b-2q's replay and meter)
    H16p, H32p, J2p   H16', H32', J2': W4b-2h's H16 and H32 and W4b-2j's J2 run records with host_tol_factor 0.001, nothing else

    B        tests/test_w4b2k.py, test_w4b2h.py, test_w4b2j.py (+ the network and cases suites if shared code changed)   -> W4b2k_B.json
    L        L32 then L16 under one 30-min deadline (§9-5): the replays, their meters, the norm gate per chunk (§9-2)     -> W4b2k_L.json
    EL       V and L's reading (§3.3 as amended §9-1); the localisation (§9-3); P4's facts; the stopping rule (§3.6)    -> W4b2k_EL.json
    H16p, H32p, J2p   the coupled runs (three processes), only if EL reads L32 as 'local recovery' or 'partial' with V  -> W4b2k_<run>.json
    M        --arm <run>: H1's meter on the run's booked chunks under a 15-min deadline, each replay's log reconciled
             with the booked chunk's, the norm gate                                                                       -> W4b2k_M_<run>.json
    E        D, acceptance and V per run; the four screens; the balance reading (§9-1); the candidate; the events
             (with the stopping rule: L's readings only)                                                                  -> W4b2k_E.json
    summary  the predictions, clause by clause (§3.9 as amended §9-6); written with or without E                        -> W4b2k_gates.json
    review   Codex's landed review (2026-11-03): the corrected readers on the landed archive, the per-step localisation counts, the
             endpoint balances, H32''s attribution with its cell closures; post hoc, archive only                       -> W4b2k_review.json
    window   the review's §12 (1): chunks 72-76 around 0.29165 d at /16 against /32 (the ledger rows, the dense trench volume);
             post hoc, archive only, gating nothing                                                                     -> W4b2k_window.json

The run construction, W4b-2h's and W4b-2j's readers and W4b-2q's replay, meter and identity gates are reused by import, unchanged.
W4b-2k's own code: the deck gate, the replay loop with its deadline and process-group kill (W4b-2q's run_replay kills only `sh`; the
ParFlow command is unchanged), the validating norm gate (W4b-2h's norm_check is a descriptive helper and is not used), the readings
and the scoring. Read only: ~/parflow-runs/w4b2h/ (H16, H32, their meters, W4b2h_E1.json, W4b2h_review.json) and ~/parflow-runs/w4b2j/
(J2, W4b2j_EJ.json, W4b2j_E.json), and through W4b-2j's readers w4b2i/, w4b2v/, w4b2q/, w4b2s/. Every run directory is fresh; a JSON
once written is not rewritten. `pmset -g batt` is read before every launch (B, L, the runs, the meters); a battery launch needs
--battery-deviation naming a W4b-2k §8 entry. Every launch records its provenance.

    PARFLOW_DIR=~/parflow/install caffeinate -s -i .venv/bin/python parflow/cases/w4b2k.py --stage L --out ~/parflow-runs/w4b2k
"""
import argparse
import contextlib
import copy
import glob
import json
import os
import re
import signal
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
import w4b2v as v                                                  # noqa: E402
import w4b2i as i                                                  # noqa: E402
import w4b2j as j                                                  # noqa: E402
import w4b2h as h                                                  # noqa: E402
import w4b1f_loam as fl                                            # noqa: E402
from pids_network.sidecar import parflow_host as ph                # noqa: E402

PREREG = "docs/plans/2026-11-02-W4b-2k-host-tolerance-prereg.md"
OUT = os.path.expanduser("~/parflow-runs/w4b2k")
SRC_H, SRC_J = h.OUT, j.OUT
MODEL = h.MODEL
ENDPOINTS, T_B = v.ENDPOINTS, v.T_B
RUNS = ("H16p", "H32p", "J2p")
TWIN = dict(H16p="H16", H32p="H32", J2p="J2")
TWIN_DIR = dict(H16p=os.path.join(SRC_H, "H16"), H32p=os.path.join(SRC_H, "H32"), J2p=os.path.join(SRC_J, "J2"))
NAME = dict(H16p="H16′", H32p="H32′", J2p="J2′", L32="L32", L16="L16")
C_OF = dict(H16="H16p", H32="H32p", J2="J2p")
REPLAYS = dict(L32="H32", L16="H16")                               # in launch order
TOL_FACTOR, TWIN_TOL_FACTOR, TOL_MULT, STEP_DIV = 0.001, 0.01, 0.1, 1.0
CAP_MIN = dict(H16p=120, H32p=180, J2p=240)
CHANGE = {a: f"{TWIN[a]} with host_tol_factor 0.001 (ResidualTol 1e-9) in place of 0.01" for a in RUNS}
L_DEADLINE_S = 30 * 60.0                                           # §9-5: L's aggregate deadline (both sets, meters, norms)
M_DEADLINE_S = v.CAP_M_MIN * 60.0                                  # §9-5: each coupled run's meter
CHILD_CAP_S = float(q.REPLAY_CAP_S)                                # one replayed chunk at most (W4b-2q's hang guard)
N_CHUNKS = q.N_K
STEPS_TWIN = dict(H16p=1360, H32p=2723, J2p=1360)                  # P6
NNI_BAND = dict(H16p=(3100, 4300), H32p=(5000, 8000), J2p=(3100, 4300))   # P7
LITRE = 1e-3
L2_REL = 1e-6                                                      # §3.3: the rebuilt L2 norm against the printed final fnorm
LOC_COVER, LOC_SHARE, LOC_FACTOR = 0.9, 0.9, 10.0                  # §9-3: the localisation's chosen screens
LAUNCH = ("local recovery", "partial")
STOP_NO = "this tenfold tightening did not meet the registered local-recovery screen"
TOLK = "Solver.Nonlinear.ResidualTol"
STAGE_JSON = dict(B="W4b2k_B", L="W4b2k_L", EL="W4b2k_EL", H16p="W4b2k_H16p", H32p="W4b2k_H32p", J2p="W4b2k_J2p", E="W4b2k_E",
                  summary="W4b2k_gates")
SHARED = ("network/pids_network", "parflow/cases/w4b_ladder.py", "parflow/cases/w4b2i.py", "parflow/cases/w4b2v.py", "parflow/cases/w4b2q.py",
          "parflow/cases/w4b2s.py", "parflow/cases/w4b2r.py", "parflow/cases/pf_logs.py")          # F1, against cf01aa8
RUN_PATH = SHARED + ("parflow/cases/w4b2j.py", "parflow/cases/w4b2h.py", "parflow/cases/w4b2k.py")


def _m_key(arm):
    return f"W4b2k_M_{arm}"


def _clock():
    return time.perf_counter()


# ==== the runs (§2: the twin's record, host_tol_factor 0.001, nothing else) ===============================================================
def _arm_record(arm):
    """§2: H16' and H32' are W4b-2h's run records for H16 and H32, J2' is W4b-2j's for J2, each with host_tol_factor 0.001 and the
    run's names and prereg."""
    twin = TWIN[arm]
    if twin == "J2":
        rec, base = j._arm_record("J2"), dict(prereg=j.PREREG, run="J2")
    else:
        rec, base = h._arm_record(twin, h.SETTINGS[twin]), dict(prereg=h.PREREG, run=twin)
    base["host_tol_factor"] = rec["host_tol_factor"]
    rec.update(prereg=PREREG, tag=arm, arm=arm, change=CHANGE[arm], cap_min=CAP_MIN[arm], base=base, host_tol_factor=TOL_FACTOR)
    return rec


@contextlib.contextmanager
def _as_j(arm, rec):
    """W4b-2j's _arm_run with this run's record, prereg and change (its module globals restored after)."""
    saved = (j._arm_record, j.PREREG, j.CHANGE)
    j._arm_record = lambda _a: copy.deepcopy(rec)
    j.PREREG = PREREG
    j.CHANGE = dict(saved[2], **{arm: CHANGE[arm]})
    try:
        yield
    finally:
        j._arm_record, j.PREREG, j.CHANGE = saved


def _arm_run(out, arm, log=print):
    """§2: exactly W4b-2j's _arm_run (J's construction) with the twin's record and host_tol_factor 0.001."""
    rec = _arm_record(arm)
    with _as_j(arm, rec):
        return j._arm_run(out, arm, log)


def _finish(rec, wd, log=print):
    """W4b-2h's _finish (W4b-2j's, then the failure-free clock at the run's host cap)."""
    h._finish(rec, wd, log)


# ==== §3.1 the deck gate D (pure) =========================================================================================================
_DECK = re.compile(r"^c\d{4}(?:r\d+)?a(\d+)(?:d\d+)?$")


def deck_rung(name):
    """The ladder attempt (rung) a host deck was written at: c<chunk>[r<iterate>]a<rung>[d<dump retry>]."""
    m = _DECK.match(str(name))
    return int(m.group(1)) if m else None


def expected_tol(rung, factor=TOL_FACTOR):
    """ladder_settings' ResidualTol at a rung with the tolerance factor (rung 0: 1e-6 x factor; rung 2: 1e-5 x factor)."""
    return float(ph.ladder_settings(int(rung), 1.0, ph.HostConfig.tol, 1, factor)[1])


def _close(x, y, rel=1e-12):
    return abs(float(x) - float(y)) <= rel * abs(float(y))


def _tol_of(db):
    try:
        return float(db[TOLK])
    except (KeyError, TypeError, ValueError):
        return None


def deck_gate_coupled(first, first_twin, decks, factor=TOL_FACTOR, twin_factor=TWIN_TOL_FACTOR):
    """§3.1: the run's first deck equals its twin's in every key except ResidualTol (1e-9 against 1e-8), and every deck the run wrote has
    the ResidualTol of its rung at the factor."""
    first, first_twin, decks = dict(first or {}), dict(first_twin or {}), dict(decks or {})
    why = []
    if set(first) != set(first_twin):
        why.append(f"the first decks' key sets differ: {sorted(set(first) ^ set(first_twin))[:10]}")
    differ = sorted(k_ for k_ in set(first) & set(first_twin) if first[k_] != first_twin[k_])
    if differ != [TOLK]:
        why.append(f"the first decks differ in {differ[:10]}, not exactly in {TOLK}")
    t, tt = _tol_of(first), _tol_of(first_twin)
    if t is None or not _close(t, expected_tol(0, factor)):
        why.append(f"the first deck's {TOLK} is {t}, not {expected_tol(0, factor)}")
    if tt is None or not _close(tt, expected_tol(0, twin_factor)):
        why.append(f"the twin's first {TOLK} is {tt}, not {expected_tol(0, twin_factor)}")
    bad = []
    for name, db in sorted(decks.items()):
        rung, tol = deck_rung(name), _tol_of(db)
        ok_rung = rung is not None and rung < len(ph.LADDER)
        if not (ok_rung and tol is not None and _close(tol, expected_tol(rung, factor))):
            bad.append(dict(name=name, rung=rung, tol=tol, expected=(expected_tol(rung, factor) if ok_rung else None)))
    if not decks:
        why.append("no decks")
    if bad:
        why.append(f"{len(bad)} decks not at their rung's tolerance (first {bad[0]})")
    return dict(pass_=not why, why=why, differ=differ, n_decks=len(decks), bad=bad[:20],
                rungs=dict(Counter(str(deck_rung(n_)) for n_ in decks)))


def deck_gate_dir(wd, twin_dir):
    """D on a run directory against its twin's (every top-level c*.pfidb of the run)."""
    try:
        first = pf_logs.read_pfidb(os.path.join(wd, "c0000a0.pfidb"))
        twin = pf_logs.read_pfidb(os.path.join(twin_dir, "c0000a0.pfidb"))
        decks = {os.path.basename(p)[:-len(".pfidb")]: pf_logs.read_pfidb(p) for p in sorted(glob.glob(os.path.join(wd, "c*.pfidb")))}
    except (OSError, ValueError, IndexError) as err:
        return dict(pass_=False, why=[f"the decks are not read: {err!r}"], differ=None, n_decks=0, bad=[])
    return deck_gate_coupled(first, twin, decks)


def deck_gate_replay(arch, rep, tol_mult=TOL_MULT):
    """§3.1: a replayed deck differs from the archived booked deck in exactly replay_db's keys, with ResidualTol the archived value x
    tol_mult (and unchanged at tol_mult 1, the meters)."""
    arch, rep = dict(arch or {}), dict(rep or {})
    exp, ch = q.replay_db(arch, tol_mult, STEP_DIV)
    why = []
    if rep != exp:
        why.append(f"the replayed deck differs from replay_db's in {sorted(k_ for k_ in set(rep) | set(exp) if rep.get(k_) != exp.get(k_))[:10]}")
    if tol_mult != 1.0:
        t, ta = _tol_of(rep), _tol_of(arch)
        if TOLK not in ch or t is None or ta is None or not _close(t, ta * tol_mult):
            why.append(f"{TOLK} {t} is not the archived {ta} x {tol_mult}")
    elif TOLK in ch:
        why.append(f"{TOLK} changed at tol_mult 1")
    return dict(pass_=not why, why=why, changed=sorted(ch))


def _deck_check(src_dir, name, d, tol_mult):
    try:
        return deck_gate_replay(pf_logs.read_pfidb(os.path.join(src_dir, f"{name}.pfidb")), pf_logs.read_pfidb(os.path.join(d, f"{name}.pfidb")),
                                tol_mult)
    except (OSError, ValueError, IndexError) as err:
        return dict(pass_=False, why=[f"the decks are not read: {err!r}"], changed=None)


# ==== §9-2 as corrected §8-1 the solver histories and the norm gate (pure; never raise) =================================================
_NORM = re.compile(r"KINSol(?:Init)? nni=\s*(\d+)\s+fnorm=\s*(\S+)")
_RET = re.compile(r"KINSol return value\s+(\S+)")
_ITS = re.compile(r"Nonlin\. Its\.:\s+(\d+)")
_FTOL = re.compile(r"fnormtol\s+used:\s+(\S+)")


def _f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def history(text):
    """One entry per `KINSOL starting step` block: a success (a printed code 1 or 2, or no return line with zero nonlinear iterations:
    code 2, as pf_logs.kinsol_returns reads it); a failure (a printed code other than 1 and 2: ParFlow halves the step); or bad. A block
    without its final statistics is bad: ParFlow prints them after every solve (kinsol_nonlin_solver.c, PrintFinalStats; §8-1; Codex's
    landed review 2026-11-03 §9). `norms` keeps every printed norm of the block for the finiteness check."""
    blocks, bad = [], []
    for n_, blk in enumerate((text or "").split("KINSOL starting step")[1:]):
        norms = [(int(a_), _f(b_)) for a_, b_ in _NORM.findall(blk)]
        tm, rm, its = _FTOL.search(blk), _RET.search(blk), _ITS.search(blk)
        ret = None
        if rm is not None:
            try:
                ret = int(rm.group(1))
            except ValueError:
                ret = "unreadable"
        if ret == "unreadable" or not norms or any(x is None for _, x in norms) or its is None:
            kind = "bad"
        elif ret is None:
            kind = "success" if (int(its.group(1)) == 0 and norms[-1][0] == 0) else "bad"
        else:
            kind = "success" if ret in pf_logs.KINSOL_OK else "failure"
        code = (pf_logs.KINSOL_INITIAL_GUESS_OK if (ret is None and kind == "success") else ret)
        blocks.append(dict(kind=kind, code=code, nni=(norms[-1][0] if norms else None), initial=(norms[0][1] if norms else None),
                           final=(norms[-1][1] if norms else None), tol=(_f(tm.group(1)) if tm else None), tol_printed=tm is not None,
                           norms=[x for _, x in norms]))
        if kind == "bad":
            bad.append(n_)
    return dict(blocks=blocks, bad=bad)


def map_history(hist, failures, n_rows):
    """The successes onto the step table's accepted rows in order, one to one; the failure blocks before each success against the clock's
    failures for that step (a step the clock could not reconstruct is left to the clock check)."""
    succ, before, cur = [], [], 0
    for b in hist["blocks"]:
        if b["kind"] == "success":
            succ.append(b)
            before.append(cur)
            cur = 0
        elif b["kind"] == "failure":
            cur += 1
    why = []
    if hist["bad"]:
        why.append(f"{len(hist['bad'])} blocks do not parse (first block {hist['bad'][0]})")
    if cur:
        why.append(f"{cur} failure blocks after the last success")
    if len(succ) != int(n_rows):
        why.append(f"{len(succ)} successes against {n_rows} step-table rows")
    else:
        fails = list(failures if failures is not None else [])
        if len(fails) != len(succ):
            why.append(f"the clock gives failures for {len(fails)} of {len(succ)} steps")
        else:
            off = [s_ for s_, (a_, b_) in enumerate(zip(before, fails)) if b_ is not None and int(a_) != int(b_)]
            if off:
                why.append(f"{len(off)} steps whose failure blocks differ from the clock (first step {off[0]}: {before[off[0]]} against {fails[off[0]]})")
    return dict(ok=not why, why=why, successes=succ, before=before, n_fail=sum(1 for b in hist["blocks"] if b["kind"] == "failure"))


def _norms_core(text, n_rows, seq, deck_tol, closures, shape):
    n_rows = int(n_rows)
    hist = history(text)
    mp = map_history(hist, (seq or {}).get("failures"), n_rows)
    succ = mp["successes"]
    base = dict(n=0, n_rows=n_rows, history_ok=mp["ok"], n_fail_blocks=mp["n_fail"], nni=[b["nni"] for b in succ],
                one=sum(1 for b in succ if b["nni"] == 1), n_blocks=len(hist["blocks"]))
    if not mp["ok"]:
        return dict(base, state="incomplete (history)", why=mp["why"])
    want = _f(f"{float(deck_tol):g}")
    tols = [b["tol"] for b in hist["blocks"]]
    if any(not b["tol_printed"] for b in hist["blocks"]):
        return dict(base, state="incomplete (tolerance)", why=["a block prints no fnormtol"])
    if want is None or any(not (t_ is not None and t_ == want) for t_ in tols):
        return dict(base, state="incomplete (tolerance)", why=[f"fnormtol {sorted({str(t_) for t_ in tols})} against the deck's {deck_tol!r}"])
    if not (seq or {}).get("ok"):
        return dict(base, state="incomplete (clock)", why=["the clock falls back to the printed times (seq_ok False)"])
    shape = tuple(int(x) for x in shape)
    if n_rows < 1 or len(closures) != n_rows or len(succ) != n_rows or any(tuple(np.shape(c)) != shape for c in closures):
        return dict(base, state="incomplete (coverage)", why=[f"{len(closures)} closures, {len(succ)} successes, {n_rows} rows, shape {shape}"])
    C = [np.asarray(c, float) for c in closures]
    printed = [b["final"] for b in succ]
    stol = [b["tol"] for b in succ]
    alln = [x for b in hist["blocks"] for x in (b.get("norms") or [])]
    if (not all(bool(np.isfinite(c).all()) for c in C) or not all(np.isfinite(p) and p >= 0.0 for p in alln)
            or not all(np.isfinite(t_) and t_ > 0.0 for t_ in tols)):
        return dict(base, state="incomplete (nonfinite)", why=["a nonfinite closure, a nonfinite or negative printed norm (in any block), or a "
                                                                "tolerance <= 0"])
    rels, infs, bad_l2, bad_inf, bad_zero = [], [], [], [], []
    for s_, (c, p, t_) in enumerate(zip(C, printed, stol)):
        l2, inf = float(np.sqrt((c ** 2).sum())), float(np.abs(c).max())
        if p > 0.0:
            rel = abs(l2 / p - 1.0)
            rels.append(rel)
            if rel > L2_REL:
                bad_l2.append(s_)
        elif l2 != 0.0:
            bad_zero.append(s_)
        infs.append(inf / t_)
        if inf > t_:
            bad_inf.append(s_)
    why = []
    if bad_zero:
        why.append(f"{len(bad_zero)} steps with a nonzero rebuilt L2 against a zero print (zero print; first {bad_zero[0]})")
    if bad_l2:
        why.append(f"{len(bad_l2)} steps with |L2 / printed - 1| > {L2_REL} (first {bad_l2[0]})")
    if bad_inf:
        why.append(f"{len(bad_inf)} steps with max |F| > fnormtol (first {bad_inf[0]})")
    return dict(base, state=("fails" if why else "pass"), why=why, n=n_rows, max_rel_l2=(max(rels) if rels else None),
                max_inf_over_tol=(max(infs) if infs else None), n_l2_bad=len(bad_l2), n_inf_bad=len(bad_inf), n_zero_print=len(bad_zero),
                failed_steps=sorted(set(bad_l2) | set(bad_inf) | set(bad_zero))[:20], sum_c=float(sum(float(c.sum()) for c in C)))


def chunk_norms(text, n_rows, seq, deck_tol, closures, shape):
    """§9-2 on one chunk, in order: the history, the tolerance, the clock, the coverage, finiteness, then the L2 check (relative 1e-6; a zero
    print passes only a zero rebuilt L2) and the maximum check (max |F| <= the block's fnormtol) on every successful step. 'pass', 'fails'
    or 'incomplete (reason)'; a record, never an exception."""
    try:
        return _norms_core(text, n_rows, seq, deck_tol, closures, shape)
    except Exception as err:                                       # noqa: BLE001 -- recorded: the stage JSON is written in every case
        return dict(state="incomplete (error)", why=[repr(err)], n=0, history_ok=False, nni=[], one=0, n_fail_blocks=0)


def norm_gate(chunks):
    """The run's (or replay set's) norm reading over its chunks: 'pass' when every chunk passes; 'incomplete (...)' when any chunk is
    unchecked or incomplete; otherwise 'fails'."""
    chunks = list(chunks or [])
    if not chunks:
        return dict(state="incomplete (coverage)", why=["no chunk checked"], chunks=0, steps=0)
    inc = [k_ for k_, x in enumerate(chunks) if x is None or x.get("state") not in ("pass", "fails")]
    fails = [k_ for k_, x in enumerate(chunks) if x is not None and x.get("state") == "fails"]
    got = [x for x in chunks if x is not None]
    mx = lambda f_: max((x[f_] for x in got if x.get(f_) is not None), default=None)
    why = ([f"{len(inc)} chunks unchecked or incomplete (first {inc[0]}: {(chunks[inc[0]] or {}).get('state', 'not checked')})"] if inc else [])
    why += [f"{len(fails)} chunks fail a check (first {fails[0]})"] if fails else []
    state = (f"incomplete ({len(inc)} chunks)" if inc else ("fails" if fails else "pass"))
    return dict(state=state, why=why, chunks=len(chunks), incomplete=inc[:20], failing=fails[:20], steps=int(sum(int(x.get("n") or 0) for x in got)),
                max_rel_l2=mx("max_rel_l2"), max_inf_over_tol=mx("max_inf_over_tol"), n_l2_bad=int(sum(int(x.get("n_l2_bad") or 0) for x in got)),
                n_inf_bad=int(sum(int(x.get("n_inf_bad") or 0) for x in got)), n_fail_blocks=int(sum(int(x.get("n_fail_blocks") or 0) for x in got)))


def logs_equal(a_text, b_text):
    """§9-2: a booked chunk's KINSOL log against its meter replay's: the same blocks in order (kind, code, iterations, final printed
    fnorm, fnormtol), every block parsed."""
    ha, hb = history(a_text), history(b_text)
    why = []
    if not ha["blocks"] or not hb["blocks"]:
        why.append("a log without solver blocks")
    if ha["bad"] or hb["bad"]:
        why.append("a block that does not parse")
    key = lambda hh: [(x["kind"], x["code"], x["nni"], x["final"], x["tol"]) for x in hh["blocks"]]
    ka, kb = key(ha), key(hb)
    if ka != kb:
        d = next((s_ for s_, (x, y) in enumerate(zip(ka, kb)) if x != y), min(len(ka), len(kb)))
        why.append(f"the histories differ at block {d} ({len(ka)} against {len(kb)} blocks)")
    return dict(equal=not why, why=why, blocks=len(ha["blocks"]))


# ==== §9-5 the replay loop with its deadline ==============================================================================================
def run_child(cmd, cwd, env, limit_s, stdout_path):
    """One child in its own process group, bounded by limit_s; on a timeout the whole group is killed (so no ParFlow started by
    `sh $PARFLOW_DIR/bin/run` through `eval` outlives it)."""
    t0 = time.perf_counter()
    with open(stdout_path, "w") as fh:
        p = subprocess.Popen(cmd, cwd=cwd, env=env, stdout=fh, stderr=subprocess.STDOUT, start_new_session=True)
        try:
            rc, capped = p.wait(timeout=max(0.0, float(limit_s))), False
        except subprocess.TimeoutExpired:
            try:
                os.killpg(p.pid, signal.SIGKILL)
            except (ProcessLookupError, PermissionError):
                pass
            rc, capped = p.wait(), True
    return dict(rc=rc, capped=capped, wall_s=time.perf_counter() - t0, limit_s=float(limit_s))


def _replay_cmd(name):
    """W4b-2q's run_replay command and environment, unchanged: `$PARFLOW_DIR/bin/run <name> 1`, one thread."""
    env = dict(os.environ)
    env["PARFLOW_DIR"] = os.path.expanduser(os.environ.get("PARFLOW_DIR", "~/parflow/install"))
    env["OMP_NUM_THREADS"] = "1"
    return ["sh", os.path.join(env["PARFLOW_DIR"], "bin", "run"), name, "1"], env


def run_replay_bounded(d, name, limit_s):
    """W4b-2q's run_replay with a limit and the process-group kill: complete = the step table reached its stop time and the final solve
    succeeded."""
    cmd, env = _replay_cmd(name)
    rr = run_child(cmd, d, env, limit_s, os.path.join(d, "run.stdout"))
    db = pf_logs.read_pfidb(os.path.join(d, f"{name}.pfidb"))
    rr["complete"] = bool(rr["rc"] == 0 and not rr["capped"] and pf_logs.phase_complete(os.path.join(d, f"{name}.out.log"), float(db["TimingInfo.StopTime"])))
    return rr


def _stage_chunk(src_dir, name, d, tol_mult):
    return q.stage_replay(src_dir, name, d, tol_mult, STEP_DIV)


def _read(path):
    try:
        with open(path, errors="ignore") as fh:
            return fh.read()
    except OSError:
        return ""


def _meter_chunk(d, name, g, reg, src_dir, rows, k_, gates, booked):
    """W4b-2q's meter on one replayed chunk (its _replay_arm body: the totals, resid_ss, c_R, the end state, H-I1 / H-I2 with `gates`),
    then the §9-2 norm gate on the chunk; with `booked`, the replay's log reconciled with the booked chunk's own log."""
    m = q.chunk_meter(d, name, g, reg)
    tot = {x: float(m["dom"][x].sum()) for x in m["dom"]}
    rec = dict(stalled=False, steps=m["n"], seq_ok=m["seq_ok"], failures=m["failures"], dt_vs_evaptranssum=m["dt_vs_evaptranssum"], totals=tot,
               resid_ss_meter=-(tot["c_sum"] - tot["sub_bnd_out"]), c_R=float(m["cls"]["c_R"].sum()),
               end=q._end_quantities(g, reg, m["end_press"], m["end_satur"]))
    if gates:
        arch = os.path.join(src_dir, f"{name}.out")
        P_a, _S_a, O_a, E_a = ph.read_frame(src_dir, name, 1, require_overland=True, require_evap=m["has_evap"])
        rec["I1"] = q.h_i1(m["end_press"], P_a, [m["osum_sum"]], O_a.reshape(m["osum_sum"].shape), None if not m["has_evap"] else [m["esum_sum"]],
                           E_a if m["has_evap"] else None, m["steps_log"], pf_logs.step_table(arch + ".log"))
        rec["I2"] = q.h_i2(dict(tot, sub_bnd_out=tot["sub_bnd_out"]), rows[k_])
    log_p = os.path.join(d, f"{name}.out.log")
    text = _read(pf_logs.kinsol_log_for(log_p))
    rows_rep = q.log_rows(log_p)
    rec["rows"] = [list(x) for x in rows_rep]
    rec["tables_equal"] = bool(q.log_rows(os.path.join(src_dir, f"{name}.out.log")) == rows_rep)
    deck_tol = _tol_of(pf_logs.read_pfidb(os.path.join(d, f"{name}.pfidb")))
    try:
        closures = h._step_closures(d, name, g)
    except Exception as err:                                       # noqa: BLE001 -- the norm gate reads the gap as incomplete coverage
        closures, rec["closures_error"] = [], repr(err)
    rec["norms"] = chunk_norms(text, len(rows_rep), dict(ok=m["seq_ok"], failures=m["failures"]), deck_tol if deck_tol is not None else float("nan"),
                               closures, g["shape"])
    if booked:
        lg = logs_equal(_read(os.path.join(src_dir, f"{name}.out.kinsol.log")), text)
        lg["tables_equal"] = rec["tables_equal"]
        lg["equal"] = bool(lg["equal"] and rec["tables_equal"])
        rec["logs"] = lg
    return rec, m


def replay_set(out, label, src_dir, rows, n, tol_mult, g, reg, gates, deadline, clock=None, log=print, booked=False):
    """§9-5: W4b-2q's _replay_arm steps on chunks 0..n-1 of src_dir's booked runs, each from its archived start, under an absolute deadline
    on `clock`. The time remaining is read just before each launch (after staging) and gives the child min(600 s, the time remaining); no
    chunk launches when none remains; a child stopped at the deadline ends the set; the clock is read again after each chunk's meter and
    norm work, and a set past its deadline there ends, marked (Codex's landed review 2026-11-03 §10). Returns the chunk records, the meters
    and the set's info (deadline hit, error, chunks done)."""
    import w4b1dd_diag as dd
    clock = clock or _clock
    moved = dd._fresh_dir(out, label)
    if moved:
        log(f"  {label}: an existing directory moved aside to {moved}")
    base = os.path.join(out, label)
    os.makedirs(base)
    recs, meters = [], []
    info = dict(deadline_hit=False, error=None, n=int(n), n_done=0, moved_aside=moved, deadline=float(deadline), staged_not_launched=None)
    t0 = time.perf_counter()
    for k_ in range(int(n)):
        name = rows[k_]["name"]
        d = os.path.join(base, f"c{k_:04d}")
        try:
            st = _stage_chunk(src_dir, name, d, tol_mult)
            deck = _deck_check(src_dir, name, d, tol_mult)
        except Exception as err:                                   # noqa: BLE001 -- recorded; the set ends
            info["error"] = f"chunk {k_} staging: {err!r}"
            recs.append(dict(k=k_, name=name, stalled=True, complete=False, why="error"))
            meters.append(None)
            break
        rem = float(deadline) - float(clock())
        if rem <= 0.0:
            info["deadline_hit"], info["staged_not_launched"] = True, k_
            log(f"    {label}: the deadline reached before chunk {k_}'s launch")
            break
        limit = min(CHILD_CAP_S, rem)
        try:
            rr = run_replay_bounded(d, name, limit)
        except Exception as err:                                   # noqa: BLE001 -- recorded; the set ends
            info["error"] = f"chunk {k_}: {err!r}"
            recs.append(dict(k=k_, name=name, stalled=True, complete=False, why="error", limit_s=limit))
            meters.append(None)
            break
        rec = dict(k=k_, name=name, changed=st.get("changed"), deck=deck)
        rec.update(rr)
        rec["limit_s"] = limit
        info["n_done"] = k_ + 1
        nat = pf_logs.kinsol_native(pf_logs.kinsol_log_for(os.path.join(d, f"{name}.out.log")))
        rec["native"] = dict(steps=nat.get("steps"), nni_total=nat.get("nni_total"), failures=nat.get("failures")) if nat else None
        if not rr["complete"]:
            at_deadline = bool(rr.get("capped") and limit < CHILD_CAP_S)
            rec.update(stalled=True, why=("deadline" if at_deadline else "not complete"))
            recs.append(rec)
            meters.append(None)
            log(f"    {label} chunk {k_}: not complete (rc {rr.get('rc')}, capped {rr.get('capped')}, limit {limit:.0f} s)")
            if at_deadline:
                info["deadline_hit"] = True
                break
            continue
        try:
            fields, m = _meter_chunk(d, name, g, reg, src_dir, rows, k_, gates, booked)
        except Exception as err:                                   # noqa: BLE001 -- recorded; the chunk is not read
            rec.update(stalled=True, why=f"meter: {err!r}")
            recs.append(rec)
            meters.append(None)
            info["error"] = f"chunk {k_} meter: {err!r}"
            continue
        rec.update(fields)
        recs.append(rec)
        meters.append(m)
        over = float(clock()) - float(deadline)
        if over > 0.0:
            rec["over_deadline_s"] = over
            info["deadline_hit"] = True
            log(f"    {label}: past the deadline after chunk {k_}'s meter ({over:.1f} s)")
            break
        if k_ % 10 == 9 or k_ == int(n) - 1:
            log(f"    {label}: {k_ + 1} / {n} chunks ({time.perf_counter() - t0:.0f} s)")
    info["wall_s"] = time.perf_counter() - t0
    return recs, meters, info


def _coverage(recs, n):
    return dict(replayed=len(recs), metered=sum(1 for x in recs if not x.get("stalled")), checked=sum(1 for x in recs if x.get("norms") is not None),
                of=int(n))


# ==== §3.3 as amended §9-1 L's reading (pure) =============================================================================================
def r0_of(review, twin):
    """R0 at full precision: the twin's archived full residual over its 80 booked chunks (W4b2h_review.json)."""
    return float(review["runs"][twin]["host_balance"]["resid_ss_total_L"])


def _consistent(x):
    nm = x.get("norms") or {}
    try:
        return int(x["steps"]) > 0 and int(x["steps"]) == len(x["rows"]) == int(nm["n"]) == len(nm["nni"])
    except (KeyError, TypeError, ValueError):
        return False


def replay_valid(S, names=None, stage_deadline=False):
    """V on a replay set (§9-1): the chunk records are chunks 0..79, each once (and the expected booked chunks when `names` is given); all
    replayed to their stop time and metered, with consistent summaries (steps = step-table rows = checked steps); no deadline (the set's or,
    with `stage_deadline`, the whole L stage's) and no error; D on every deck; the norm gate passing on every chunk (Codex's landed review
    2026-11-03 §9, §10)."""
    why = []
    if stage_deadline:
        why.append("the L stage's deadline (§9-5: one deadline over the whole of L)")
    info = (S or {}).get("info") or {}
    if info.get("deadline_hit"):
        why.append("the deadline stopped the set")
    if info.get("error"):
        why.append(f"error: {info['error']}")
    ch = (S or {}).get("chunks") or []
    if [x.get("k") for x in ch] != list(range(N_CHUNKS)):
        why.append(f"the chunk records are not chunks 0..{N_CHUNKS - 1}, each once ({len(ch)} records)")
    if names is not None and [x.get("name") for x in ch] != list(names):
        why.append("the chunk records are not the expected booked chunks (names)")
    st = [x.get("k") for x in ch if x.get("stalled") or not x.get("complete")]
    if st:
        why.append(f"{len(st)} chunks not complete or not metered (first {st[0]})")
    inc = [x.get("k") for x in ch if not x.get("stalled") and not _consistent(x)]
    if inc:
        why.append(f"{len(inc)} chunks with inconsistent summaries (first {inc[0]})")
    bd = [x.get("k") for x in ch if not (x.get("deck") or {}).get("pass_")]
    if bd:
        why.append(f"D fails on {len(bd)} chunks (first {bd[0]})")
    bn = [x.get("k") for x in ch if (x.get("norms") or {}).get("state") != "pass"]
    if bn:
        why.append(f"the norm gate does not pass on {len(bn)} chunks (first {bn[0]})")
    return (not why), why


def meter_complete(S, z):
    """R_L's evidence (Codex's landed review 2026-11-03 §9): every metered chunk's c_sum and c_abs in the set's meter file, finite, one
    value per step."""
    if z is None:
        return False, ["no meter file"]
    why = []
    for x in (S or {}).get("chunks") or []:
        if x.get("stalled"):
            continue
        k_, n_ = int(x["k"]), x.get("steps")
        for q_ in ("c_sum", "c_abs"):
            key = f"c{k_:04d}_dom_{q_}"
            if key not in z:
                why.append(f"chunk {k_}: {q_} missing")
                continue
            a = np.asarray(z[key], float)
            if n_ is None or a.size != int(n_) or not np.isfinite(a).all():
                why.append(f"chunk {k_}: {q_} has {a.size} values against {n_} steps, or a nonfinite value")
    return (not why), why[:20]


def stage_deadline_of(L):
    """§9-5: the whole L stage past its deadline (a set's deadline, or the stage's own final reading of the clock)."""
    L = L or {}
    return bool(L.get("state") == "incomplete (deadline)" or L.get("deadline_expired"))


def l_state(R_L, R0, valid):
    """§3.3: 'local recovery' |R_L| <= |R0|/10; 'partial' between; 'no local recovery' |R_L| >= |R0|/2; 'incomplete (evidence)' without V."""
    if not valid:
        return "incomplete (evidence)"
    a, r0 = abs(float(R_L)), abs(float(R0))
    if not (np.isfinite(a) and np.isfinite(r0) and r0 > 0.0):
        return "incomplete (evidence)"
    if a <= r0 / 10.0:
        return "local recovery"
    if a >= r0 / 2.0:
        return "no local recovery"
    return "partial"


def stop_text(L32):
    L32 = L32 or {}
    if L32.get("valid") and L32.get("state") == "no local recovery":
        return STOP_NO
    if L32.get("valid") and L32.get("state") in LAUNCH:
        return None
    return "incomplete (L)"


# ==== §9-3 the localisation (pure; reported, gating nothing) ==============================================================================
def _stats(c_sum, c_abs):
    r_ = -np.asarray(c_sum, float)
    return dict(n=int(r_.size), sum_r=float(r_.sum()) / LITRE, neg=float(r_[r_ < 0].sum()) / LITRE, pos=float(r_[r_ > 0].sum()) / LITRE,
                abs_r=float(np.abs(r_).sum()) / LITRE, c_abs=float(np.sum(np.asarray(c_abs, float))) / LITRE)


def endpoint_balances(times, per_chunk):
    """The cumulative per-chunk balances (m^3) at each endpoint the chunk times reach, in L; None once a chunk is not read."""
    e = q._to_endpoints(np.asarray(times, float), list(per_chunk))
    return {k_: (None if v_ is None else float(v_) / LITRE) for k_, v_ in e.items()}


WINDOW = (72, 73, 74, 75, 76)


def window_rows(rows, z, ks=WINDOW):
    """The ledger around a window of chunks, by the ledger's own names: dry-out, the requested source, ParFlow's booked source and the
    deviation field (booked - requested), the sump pond at the chunk's start and end, the trench volume at its start and end (total and
    per row), the chunk's outlet volume and the exchange rate at its end (series index k + 1)."""
    out = []
    for k_ in ks:
        x = rows[k_]
        out.append(dict(chunk=int(x["chunk"]), t0=float(x["t0"]), dt=float(x["dt"]), t1=float(x["t0"]) + float(x["dt"]), dry_out=int(x.get("dry_out") or 0),
                        source_in_L=float(x["source_in"]) / LITRE, source_booked_L=float(x["source_booked"]) / LITRE,
                        deviation_in_L=float(x.get("deviation_in") or 0.0) / LITRE,
                        pond_sump_start_L=float(z["pond_sump"][k_]) / LITRE, pond_sump_end_L=float(z["pond_sump"][k_ + 1]) / LITRE,
                        V_seg_start_L=float(np.sum(z["V_seg"][k_])) / LITRE, V_seg_end_L=float(np.sum(z["V_seg"][k_ + 1])) / LITRE,
                        V_seg_end_rows_L=[float(v_) / LITRE for v_ in np.asarray(z["V_seg"][k_ + 1], float)],
                        outlet_vol_L=float(z["outlet_vol"][k_ + 1]) / LITRE, exchange_rate_end=float(z["exchange_rate"][k_ + 1])))
    return out


def localise(old, new, l_ok, cover=LOC_COVER, share=LOC_SHARE, factor=LOC_FACTOR):
    """§9-3 claim 2 on the x0.01 one-iteration cohort O (taken from the archive): matched chunks (the replayed step table equals the
    archived one) pair step by step -- the same time interval in two forced chunk experiments, not the same evolving state. 'localised'
    needs L32's local recovery with V, the matched chunks carrying >= 90 % of O's old sum |r|, O's new sum |r| <= old / 10 (the aggregate
    absolute step balance shrinks tenfold, so the signed reduction is not cancellation between step balances; it does not show a decrease
    on every step -- the per-step counts are reported), and O carrying >= 90 % of the matched chunks' signed change; 'unavailable' when the
    coverage fails or old cohort evidence is missing (Codex's landed review 2026-11-03 §3, §9); 'not shown' otherwise. r = -c_sum, in L."""
    matched, unmatched = [], []
    acc = {k_: [] for k_ in ("Oo", "On", "Xo", "Xn", "Oao", "Oan", "Xao", "Xan")}
    um_old, um_new, O_abs_all = 0.0, 0.0, 0.0
    missing_old = [k_ for k_, o in enumerate(old) if o is None]
    for k_, o in enumerate(old):
        n_ = new[k_] if k_ < len(new) else None
        if o is not None:
            one = np.asarray(o["one"], bool)
            O_abs_all += float(np.abs(np.asarray(o["c_sum"], float)[one]).sum()) / LITRE
        same = (o is not None and n_ is not None and [tuple(x) for x in o["rows"]] == [tuple(x) for x in n_["rows"]]
                and len(n_["c_sum"]) == len(o["c_sum"]))
        if not same:
            unmatched.append(k_)
            um_old += (-float(np.sum(o["c_sum"])) / LITRE) if o is not None else 0.0
            um_new += (-float(np.sum(n_["c_sum"])) / LITRE) if n_ is not None else 0.0
            continue
        matched.append(k_)
        co, cn = np.asarray(o["c_sum"], float), np.asarray(n_["c_sum"], float)
        ao, an = np.asarray(o["c_abs"], float), np.asarray(n_["c_abs"], float)
        acc["Oo"].append(co[one]); acc["On"].append(cn[one]); acc["Xo"].append(co[~one]); acc["Xn"].append(cn[~one])
        acc["Oao"].append(ao[one]); acc["Oan"].append(an[one]); acc["Xao"].append(ao[~one]); acc["Xan"].append(an[~one])
    cat = lambda xs: np.concatenate(xs) if xs else np.zeros(0)
    coh = dict(old=_stats(cat(acc["Oo"]), cat(acc["Oao"])), new=_stats(cat(acc["On"]), cat(acc["Oan"])))
    oth = dict(old=_stats(cat(acc["Xo"]), cat(acc["Xao"])), new=_stats(cat(acc["Xn"]), cat(acc["Xan"])))
    ro, rn_ = np.abs(cat(acc["Oo"])), np.abs(cat(acc["On"]))
    steps = dict(n=int(ro.size), decrease=int((rn_ < ro).sum()), increase=int((rn_ > ro).sum()), unchanged=int((rn_ == ro).sum()),
                 not_tenfold=int((rn_ > ro / factor).sum()))
    coverage = coh["old"]["abs_r"] / O_abs_all if O_abs_all > 0.0 else 0.0
    d_O = coh["new"]["sum_r"] - coh["old"]["sum_r"]
    d_M = d_O + oth["new"]["sum_r"] - oth["old"]["sum_r"]
    sh = (d_O / d_M) if d_M != 0.0 else None
    c1, c2 = bool(l_ok), bool(coverage >= cover and not missing_old)
    c3 = bool(coh["new"]["abs_r"] <= coh["old"]["abs_r"] / factor)
    c4 = bool(sh is not None and sh >= share)
    why = []
    if not c1:
        why.append("L32 does not read 'local recovery' with V")
    if missing_old:
        why.append(f"old cohort evidence missing for {len(missing_old)} chunks (first {missing_old[0]}): the coverage cannot be read")
    elif not c2:
        why.append(f"the matched chunks carry {coverage:.4f} of O's old sum |r| (< {cover})")
    if not c3:
        why.append(f"on O the new sum |r| {coh['new']['abs_r']:.6g} L is above the old {coh['old']['abs_r']:.6g} L / {factor:g}: the cohort's "
                   "aggregate absolute step balance does not shrink tenfold, and the signed reduction may be cancellation")
    if not c4:
        why.append(f"O carries {sh} of the matched chunks' signed change (< {share})")
    state = "localised" if (c1 and c2 and c3 and c4) else ("unavailable" if (c1 and not c2) else "not shown")
    return dict(state=state, why=why, matched=matched, unmatched=unmatched, missing_old=missing_old, coverage=coverage, share_of_change=sh,
                cohort=coh, other=oth, steps=steps, unmatched_totals=dict(old=um_old, new=um_new),
                note="claim 2 only; a reported reading, gating nothing (§9-3); the share is of the signed net change")


# ==== §9-1 the balance reading, V on a coupled run, the candidate (pure) =================================================================
def coupled_valid(D, X, M):
    """V on a coupled run (§9-1): D; no rung-2 chunk (rung 2 at x0.001 is the old 1e-8); reached t_b; every booked chunk to t_b metered,
    no deadline, no stall; M-I1 and M-I2; every meter-replay log equal to the booked log; the norm gate passing -- read on the chunk
    records (chunks 0..79, each once), not only on the summaries (Codex's landed review 2026-11-03 §9)."""
    why = []
    if not (D or {}).get("pass_"):
        why.append("D fails")
    rung2 = i.rung2_of(X or {})
    if rung2:
        why.append(f"rung-2 chunks {rung2} (rung 2's tolerance at x0.001 is the old 1e-8)")
    if not (X or {}).get("reached_t_b"):
        why.append("t_b not reached")
    if M is None or M.get("not_read"):
        why.append("not metered")
        return False, why
    info = M.get("info") or {}
    if info.get("deadline_hit"):
        why.append("the meter's deadline stopped it")
    if info.get("error"):
        why.append(f"meter error: {info['error']}")
    if M.get("n") != N_CHUNKS or M.get("metered") != N_CHUNKS:
        why.append(f"{M.get('metered')} of {N_CHUNKS} booked chunks metered (n {M.get('n')})")
    ch = M.get("chunks")
    if not isinstance(ch, list) or [x.get("k") for x in ch] != list(range(N_CHUNKS)):
        why.append(f"the meter's chunk records are not chunks 0..{N_CHUNKS - 1}, each once")
    else:
        bad = [x["k"] for x in ch if x.get("stalled") or not (x.get("logs") or {}).get("equal") or (x.get("norms") or {}).get("state") != "pass"
               or not (x.get("I1") or {}).get("pass_") or not (x.get("I2") or {}).get("pass_")]
        if bad:
            why.append(f"{len(bad)} meter chunk records fail (first {bad[0]}): stalled, log, norm gate, M-I1 or M-I2")
    if M.get("stalled"):
        why.append(f"meter chunks not complete: {list(M['stalled'])[:10]}")
    for g_ in ("I1", "I2"):
        if not (M.get(g_) or {}).get("pass_"):
            why.append(f"M-{g_} fails")
    if not (M.get("logs") or {}).get("all_equal"):
        why.append("a meter-replay log differs from the booked log")
    if (M.get("norms") or {}).get("state") != "pass":
        why.append(f"the norm gate: {(M.get('norms') or {}).get('state')}")
    return (not why), why


def balance_reading(L, H):
    """§3.5 replaced by §9-1: 'supported' (V(L32), local recovery; V(H32'), complete, |R_H| <= |R0|/10), 'not supported' (V(L32) and no
    local recovery; or V(H32'), t_b reached, |R_H| >= |R0|/2, acceptance not required), 'mixed', 'incomplete'. Claim 1 only (§9-3)."""
    L = L or {}
    r0 = abs(_f(L.get("R0")) or float("nan"))
    lv, ls = bool(L.get("valid")), L.get("state")
    hv, hr = bool(H and H.get("valid")), bool(H and H.get("reached_t_b"))
    R_H = abs(float(H["R_H"])) if (H and H.get("R_H") is not None) else float("nan")
    parts = dict(L_state=ls, L_valid=lv, R_L_over_R0=(abs(float(L["R_L"])) / r0 if L.get("R_L") is not None and r0 > 0 else None),
                 H_launched=H is not None, H_valid=hv, H_why=(H or {}).get("why"), H_acceptance=(H or {}).get("acceptance"),
                 H_failed=(H or {}).get("failed"), R_H_over_R0=(R_H / r0 if np.isfinite(R_H) and r0 > 0 else None))
    why = []
    if lv and ls == "no local recovery":
        state, crit = "not supported", "L32: |R_L| >= |R0|/2"
    elif hv and hr and R_H >= r0 / 2.0:
        state, crit = "not supported", "H32': |R_H| >= |R0|/2"
    elif lv and ls == "local recovery" and hv and bool(H.get("complete")) and R_H <= r0 / 10.0:
        state, crit = "supported", None
    elif lv and ls in LAUNCH and hv and hr:
        state, crit = "mixed", []
        if ls != "local recovery":
            crit.append("L32 partial: |R0|/10 < |R_L| < |R0|/2")
        if not H.get("complete"):
            crit.append(f"H32' not complete ({H.get('acceptance')}; {H.get('failed')})")
        if not R_H <= r0 / 10.0:
            crit.append("|R_H| > |R0|/10")
    else:
        state, crit = "incomplete", None
        if not lv:
            why.append("V(L32) fails")
        if H is None:
            why.append("H32' not launched")
        elif not hv:
            why.append(f"V(H32') fails: {H.get('why')}")
        elif not hr:
            why.append("H32' did not reach t_b")
    parts["failed_criterion"] = crit
    return dict(state=state, why=why, parts=parts, note="claim 1 only: the tolerance intervention supports balance recovery (§9-3)")


def candidate_p(host, rn, valid, tol16, tolJ2):
    """§3.6 as amended §9-1: W4b-2h's table on (host', rn'), provisional; 'incomplete (screen)' on an incomplete screen; 'incomplete
    (evidence)' when V fails on H16', H32' or J2'; the tolerance status: tol16 for H16', tolJ2 for J2', 'untested' for H32'."""
    if host not in h.STATES or rn not in h.STATES:
        raise ValueError(f"not a screen state: {host!r}, {rn!r}")
    out = dict(host=host, rn=rn, C=None, provisional=False, tolerance=None, untested=None, why=[])
    if "incomplete" in (host, rn):
        return dict(out, reading="incomplete (screen)", why=["a screen is incomplete: no candidate, no numerical result"])
    bad = [a for a in RUNS if not (valid or {}).get(a)]
    if bad:
        return dict(out, reading="incomplete (evidence)", why=[f"V fails on {', '.join(bad)}: no candidate until explained"])
    c_ = h.TABLE[(host, rn)]
    if c_ is None:
        return dict(out, reading="no candidate", why=["both screens exceed; the two can fail on different items"])
    C = C_OF[c_]
    return dict(out, C=C, provisional=True, tolerance=dict(H16p=tol16, J2p=tolJ2, H32p="untested")[C], untested=h.UNTESTED[c_],
                reading=f"provisional candidate {C}")


def screen(items_x, acc_x, x, D_x, items_y, acc_y, y, D_y, keys):
    """A registered comparison (§3.4): W4b-2h's compare, 'incomplete' also when D fails on a member (an archived twin has no D); the 8
    settlement rows' signed d / b when complete."""
    g = h.compare(items_x, acc_x, x, items_y, acc_y, y, keys)
    bad = [nm for nm, D in ((x, D_x), (y, D_y)) if D is not None and not D.get("pass_")]
    if bad:
        g = dict(g, state="incomplete", why=list(g["why"]) + [f"{nm}: D fails" for nm in bad])
    by = {tuple(r_["key"]): r_ for r_ in g.get("rows") or []}
    g["settle8"] = ([by[tuple(k_)]["d"] / by[tuple(k_)]["b"] for k_ in h.SETTLE8] if g["state"] != "incomplete" and all(tuple(k_) in by for k_ in h.SETTLE8)
                    else None)
    return g


# ==== §9-6 the predictions, clause by clause (pure) =======================================================================================
ORDER = ["P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8", "P9", "P10", "P11", "P12a", "P12b", "P12c", "P13"]
CLAIMS = dict(P1="B passes on its first reading",
              P2="L32 reads 'local recovery', with |R_L| <= 0.10 L",
              P3="L16 reads 'local recovery'",
              P4="in L32 and L16 every replayed step table equals the archived one, and at most 10 % of the steps stop after one iteration",
              P5="H16', H32' and J2' reach t_b, accepted, no flag, no rung-2 chunk; M40, strict M43 and D pass",
              P6="the accepted host steps equal the twins' (1,360, 2,723, 1,360), and H32' again takes one dump retry at chunk 76",
              P7="accepted Newton iterations: H16' and J2' in 3,100-4,300, H32' in 5,000-8,000",
              P8="tol16 and tolJ2 pass, each with largest |d| <= 0.2 b",
              P9="host' passes; on the 8 settlement rows H32' - H16' lies in [-0.25, -0.10] b",
              P10="rn' passes, with largest |d| <= 0.3 b",
              P11="C' = H16', and tol16 passes",
              P12a="the balance reading is 'supported'",
              P12b="|H32''s full residual at t_b| <= 0.10 L",
              P12c="at most 10 % of H32''s steps stop after one iteration",
              P13="every event record of H16', H32' and J2' against W''' read, every both-observed pair within, no censoring change, the 15 named within")
_ST = {"pass": True, "exceeds": False}


def _all(cl):
    vals = list(cl.values())
    if any(x is False for x in vals):
        return False
    if vals and all(x is True for x in vals):
        return True
    return None


def _retry76(lst):
    lst = list(lst or [])
    m = re.match(r"c(\d{4})", str(lst[0])) if len(lst) == 1 else None
    return bool(m and int(m.group(1)) == 76)


def _p13(f):
    ev = (f or {}).get("events") or {}
    if ev.get("status") != "read":
        return None
    if int(ev.get("n_bad") or 0) > 0:
        return False
    if not ev.get("complete"):
        return None
    return bool(ev.get("all_ok"))


def _bound(c, lim):
    return (float(c["max_over_b"]) <= lim) if (c or {}).get("state") in ("pass", "exceeds") and c.get("max_over_b") is not None else None


def score_predictions(B, EL, E):
    """§9-6: each prediction a set of clauses (hit, miss, unread); a miss if any clause misses, a hit if every clause hits, else not
    scoreable. With the stopping rule (no coupled launch), P5-P11, P12b, P12c and P13 are not scoreable and P12a is scored."""
    C = {p: {} for p in ORDER}
    C["P1"]["B"] = bool((B or {}).get("all_pass")) if B is not None else None
    S = (EL or {}).get("sets") or {}
    L32, L16 = S.get("L32") or {}, S.get("L16") or {}
    C["P2"]["state"] = (L32.get("state") == "local recovery") if L32.get("valid") else None
    C["P2"]["<= 0.10 L"] = (abs(float(L32["R_L"])) <= 0.10) if (L32.get("valid") and L32.get("R_L") is not None) else None
    C["P3"]["state"] = (L16.get("state") == "local recovery") if L16.get("valid") else None
    for lab, Sx in (("L32", L32), ("L16", L16)):
        tb, one = Sx.get("tables") or {}, Sx.get("one") or {}
        C["P4"][f"{lab} tables"] = False if tb.get("unequal") else (True if tb.get("read") == N_CHUNKS else None)
        C["P4"][f"{lab} one-iteration share"] = (float(one["share"]) <= 0.10) if (one.get("read") and one.get("share") is not None) else None
    launched = bool(E and E.get("launched"))
    if launched:
        f = {a: ((E.get("runs") or {}).get(a) or {}).get("facts") for a in RUNS}
        for a in RUNS:
            x = f[a]
            if not x:
                C["P5"][a] = C["P6"][a] = C["P7"][a] = C["P13"][a] = None
                continue
            C["P5"].update({f"{a} t_b": bool(x.get("reached_t_b")), f"{a} accepted": x.get("acceptance") == "accepted",
                            f"{a} no flag": x.get("flagged") == [], f"{a} no rung 2": x.get("rung2") == [], f"{a} M40": bool(x.get("M40")),
                            f"{a} M43": bool(x.get("M43") and x.get("M43_chunks") == N_CHUNKS), f"{a} D": bool(x.get("D"))})
            if x.get("reached_t_b"):
                C["P6"][f"{a} steps"] = x.get("steps") == STEPS_TWIN[a]
                if a == "H32p":
                    C["P6"]["H32p one dump retry at chunk 76"] = _retry76(x.get("dump_retries"))
                lo, hi = NNI_BAND[a]
                C["P7"][a] = bool(x.get("nni") is not None and lo <= int(x["nni"]) <= hi)
            else:
                C["P6"][a] = C["P7"][a] = None
            C["P13"][a] = _p13(x)
        cmp = E.get("comparisons") or {}
        for key in ("tol16", "tolJ2"):
            C["P8"][key] = _ST.get((cmp.get(key) or {}).get("state"))
            C["P8"][f"{key} <= 0.2 b"] = _bound(cmp.get(key), 0.2)
        c = cmp.get("host") or {}
        C["P9"]["host'"] = _ST.get(c.get("state"))
        rows8 = c.get("settle8")
        C["P9"]["band"] = (bool(len(rows8) == 8 and all(-0.25 <= float(x_) <= -0.10 for x_ in rows8))
                           if c.get("state") in ("pass", "exceeds") and rows8 is not None else None)
        C["P10"]["rn'"] = _ST.get((cmp.get("rn") or {}).get("state"))
        C["P10"]["<= 0.3 b"] = _bound(cmp.get("rn"), 0.3)
        cand = E.get("candidate") or {}
        rd = str(cand.get("reading") or "")
        C["P11"]["C'"] = None if (not rd or rd.startswith("incomplete") or rd.startswith("not run")) else (cand.get("C") == "H16p")
        C["P11"]["tol16"] = _ST.get((cmp.get("tol16") or {}).get("state"))
        x = f["H32p"] or {}
        C["P12b"]["|R_H| <= 0.10 L"] = (abs(float(x["R_H_L"])) <= 0.10) if (x.get("valid") and x.get("reached_t_b") and x.get("R_H_L") is not None) else None
        C["P12c"]["share <= 10 %"] = (float(x["one_share"]) <= 0.10) if x.get("one_share") is not None else None
    bal = ((E or {}).get("balance") or {}).get("state")
    if bal is None and L32:
        bal = balance_reading(L32, None)["state"]
    if bal == "supported":
        p12a = True
    elif bal in ("not supported", "mixed"):
        p12a = False
    elif L32.get("valid") and L32.get("state") in ("partial", "no local recovery"):
        p12a = False
    else:
        p12a = None
    C["P12a"]["balance"] = p12a
    return {p: dict(claim=CLAIMS[p], hit=_all(C[p]), clauses=C[p]) for p in ORDER}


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
        raise SystemExit("not on AC power: a launch on battery needs a W4b-2k §8 deviation first (--battery-deviation, §1)")
    return dict(p, deviation=deviation)


def provenance():
    """W4b-2h's provenance (git HEAD, the executable's sha256, the Python, NumPy and pftools versions, the threads) with W4b-2k's run path."""
    p = h.provenance()
    p["run_path_status"] = [x for x in h._git("status", "--porcelain", "--", *RUN_PATH).splitlines() if x.strip()]
    return p


def shared_changes():
    """F1: the shared run path against cf01aa8; w4b2j.py against 001f23c; w4b2h.py against 05dd04e."""
    names = lambda rev, *paths: [x for x in h._git("diff", "--name-only", rev, "--", *paths).splitlines() if x.strip()]
    return dict(shared=names("cf01aa8", *SHARED), w4b2j=names("001f23c", "parflow/cases/w4b2j.py"), w4b2h=names("05dd04e", "parflow/cases/w4b2h.py"))


def stage_B(out, log=print, deviation=None):
    """§2: tests/test_w4b2k.py, test_w4b2h.py and test_w4b2j.py; the network and cases suites too if shared code changed."""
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
        p = subprocess.run([sys.executable, "-m", "pytest", "-p", "no:cacheprovider", f"--junitxml={xml}"] + args, cwd=cwd, capture_output=True, text=True)
        cases = {}
        for tc in ET.parse(xml).getroot().iter("testcase"):
            st = ("failed" if tc.find("failure") is not None or tc.find("error") is not None else ("skipped" if tc.find("skipped") is not None else "passed"))
            cases[f"{tc.get('classname')}::{tc.get('name')}"] = st
        counts = {k_: sum(1 for x in cases.values() if x == k_) for k_ in ("passed", "failed", "skipped")}
        return key, dict(returncode=p.returncode, counts=counts, failed=[k_ for k_, x in cases.items() if x == "failed"], tail=p.stdout.splitlines()[-3:],
                         cases=(cases if key == "U" else None), wall_s=time.perf_counter() - t0)

    jobs = [("U", net_dir, ["tests/test_w4b2k.py", "tests/test_w4b2h.py", "tests/test_w4b2j.py"])]
    if any(ch.values()):
        jobs += [("network", net_dir, ["tests"]), ("cases", HERE, ["."])]
    with cf.ThreadPoolExecutor(max_workers=len(jobs)) as ex:
        res = dict(f_.result() for f_ in [ex.submit(suite, *jb) for jb in jobs])
    for k_, x in res.items():
        log(f"  B {k_}: {x['counts']}; rc {x['returncode']}; {x['wall_s']:.0f} s")
    u = res["U"]
    rec = dict(prereg=PREREG, power=pw, power_end=power(), provenance=prov, shared_changes=ch, wall_s=time.perf_counter() - t0, results=res,
               u_pass=bool(u["returncode"] == 0 and u["counts"]["failed"] == 0 and u["counts"]["skipped"] == 0 and u["cases"]),
               all_pass=bool(all(x["returncode"] == 0 for x in res.values()) and u["counts"]["skipped"] == 0 and u["cases"]))
    _save(out, STAGE_JSON["B"], rec)
    log(f"  B: U pass {rec['u_pass']}; all pass {rec['all_pass']}; shared changes {ch}; {rec['wall_s']:.0f} s")
    if not rec["all_pass"]:
        raise SystemExit("B failed: nothing runs (prereg §1)")


def _geom():
    _cfg, g, reg = q.rep_geom()
    return g, reg


def _source(twin):
    """The twin's booked run directory (read only) and its ledger rows."""
    wd = os.path.join(SRC_H, twin)
    _z, rows = q._ledger_rows(wd)
    return wd, rows


def _ledger(wd):
    z, rows = q._ledger_rows(wd)
    return np.asarray(z["times"], float), rows


# ---- L ------------------------------------------------------------------------------------------------------------------------------------
def stage_L(out, log=print, deviation=None):
    """§1, §9-5: L32 then L16 -- each twin's 80 booked chunks replayed at tol_mult 0.1 (gates off: the solution is meant to change), metered,
    the norm gate per chunk -- under one 30-min deadline; the JSON written once in every case."""
    j._refuse(out, STAGE_JSON["L"])
    _b_passed(out)
    pw = _power_gate(deviation, log)
    prov = provenance()
    t0 = time.perf_counter()
    deadline = _clock() + L_DEADLINE_S
    sets = {}
    try:
        g, reg = _geom()
    except Exception as err:                                       # noqa: BLE001 -- recorded
        g = reg = None
        sets = {lab: dict(twin=tw, chunks=[], info=dict(deadline_hit=False, error=f"geometry: {err!r}", n=N_CHUNKS, n_done=0)) for lab, tw in REPLAYS.items()}
    for label, twin in REPLAYS.items():
        if label in sets:
            continue
        S = dict(twin=twin, tol_mult=TOL_MULT, step_div=STEP_DIV, gates=False)
        try:
            src, rows = _source(twin)
            S["src"] = src
            recs, meters, info = replay_set(out, label, src, rows, N_CHUNKS, TOL_MULT, g, reg, False, deadline=deadline, clock=_clock, log=log, booked=False)
            q._save_meters(os.path.join(out, f"{label}_meter.npz"), meters)
        except Exception as err:                                   # noqa: BLE001 -- recorded; the stage JSON is written in every case (§9-2)
            recs, info = [], dict(deadline_hit=False, error=repr(err), n=N_CHUNKS, n_done=0)
        S.update(chunks=recs, info=info)
        sets[label] = S
        log(f"  {label}: {len(recs)} chunks; deadline hit {info.get('deadline_hit')}; error {info.get('error')}")
    for S in sets.values():
        S["coverage"] = _coverage(S["chunks"], N_CHUNKS)
        S["norms"] = norm_gate([x.get("norms") for x in S["chunks"]] + [None] * (N_CHUNKS - len(S["chunks"])))
    expired = bool(_clock() > deadline)                               # the whole of L (Codex's landed review 2026-11-03 §10)
    hit = expired or any((S["info"] or {}).get("deadline_hit") for S in sets.values())
    err = any((S["info"] or {}).get("error") for S in sets.values())
    full = all(S["coverage"]["metered"] == N_CHUNKS for S in sets.values())
    state = "incomplete (deadline)" if hit else ("incomplete (error)" if err else ("covered" if full else "incomplete (coverage)"))
    rec = dict(prereg=PREREG, power=pw, power_end=power(), provenance=prov, deadline_s=L_DEADLINE_S, child_cap_s=CHILD_CAP_S, sets=sets, state=state,
               deadline_expired=expired,
               wall_s=time.perf_counter() - t0, note="process durations (perf_counter); L32 and L16 in one process, one after the other")
    _save(out, STAGE_JSON["L"], rec)
    log(f"  L: {state}; " + "; ".join(f"{k_} {S['coverage']} norms {S['norms']['state']}" for k_, S in sets.items()) + f"; {rec['wall_s']:.0f} s")


# ---- EL -----------------------------------------------------------------------------------------------------------------------------------
def _npz(path):
    try:
        return np.load(path, allow_pickle=True)
    except (OSError, ValueError):
        return None


def _old_cohort(twin):
    """The x0.01 archive per booked chunk: the step table, the meter's c_sum and c_abs (M_<twin>_meter.npz) and the one-iteration mask from
    the booked chunk's KINSOL log (None for a chunk whose parts do not agree in length)."""
    wd = os.path.join(SRC_H, twin)
    _z, rows = q._ledger_rows(wd)
    M = _npz(os.path.join(SRC_H, f"M_{twin}_meter.npz"))
    out = []
    for k_, x in enumerate(rows[:N_CHUNKS]):
        try:
            rw = q.log_rows(os.path.join(wd, f"{x['name']}.out.log"))
            hs = [b for b in history(_read(os.path.join(wd, f"{x['name']}.out.kinsol.log")))["blocks"] if b["kind"] == "success"]
            cs, ca = np.asarray(M[f"c{k_:04d}_dom_c_sum"], float), np.asarray(M[f"c{k_:04d}_dom_c_abs"], float)
            ok = len(rw) == len(hs) == cs.size == ca.size
            out.append(dict(rows=[tuple(r_) for r_ in rw], c_sum=cs, c_abs=ca, one=np.array([b["nni"] == 1 for b in hs], bool)) if ok else None)
        except (OSError, KeyError, TypeError, ValueError):
            out.append(None)
    return out


def _set_reading(S, label, R0, out, names=None, stage_deadline=False):
    valid, why = replay_valid(S, names, stage_deadline)
    z = _npz(os.path.join(out, f"{label}_meter.npz"))
    mok, mwhy = meter_complete(S, z)
    if not mok:
        valid, why = False, why + [f"meter arrays: {w_}" for w_ in mwhy[:5]]
    ch = S.get("chunks") or []
    new = [None] * N_CHUNKS
    for x in ch:
        k_ = int(x["k"])
        if x.get("stalled") or z is None or f"c{k_:04d}_dom_c_sum" not in z or k_ >= N_CHUNKS:
            continue
        new[k_] = dict(rows=[tuple(r_) for r_ in x.get("rows") or []], c_sum=np.asarray(z[f"c{k_:04d}_dom_c_sum"], float),
                       c_abs=np.asarray(z[f"c{k_:04d}_dom_c_abs"], float), nni=list((x.get("norms") or {}).get("nni") or []))
    got = [x for x in new if x is not None]
    R_L = (-float(sum(float(x["c_sum"].sum()) for x in got)) / LITRE) if got else None
    state = l_state(R_L if R_L is not None else float("nan"), R0, valid)
    hist_ok = [x for x in ch if (x.get("norms") or {}).get("history_ok")]
    unequal = [int(x["k"]) for x in hist_ok if x.get("tables_equal") is False]
    nni = [int(n_) for x in hist_ok for n_ in ((x.get("norms") or {}).get("nni") or [])]
    one_read = len(hist_ok) == N_CHUNKS
    one_new = sum(1 for n_ in nni if n_ == 1)
    sh_one = None
    if got and all(len(x["nni"]) == x["c_sum"].size for x in got):
        on = sum(-float(x["c_sum"][np.asarray(x["nni"]) == 1].sum()) for x in got) / LITRE
        sh_one = (on / R_L) if R_L else None
    return dict(valid=valid, why=why, state=state, R_L=R_L, R0=R0, ratio=(abs(R_L) / abs(R0) if R_L is not None else None),
                resid_ss_meter_L=(sum(float(x.get("resid_ss_meter") or 0.0) for x in ch if not x.get("stalled")) / LITRE),
                sub_bnd_out_L=(sum(float((x.get("totals") or {}).get("sub_bnd_out") or 0.0) for x in ch if not x.get("stalled")) / LITRE),
                tables=dict(read=len(hist_ok), unequal=unequal), one=dict(read=one_read, n_one=one_new, n_steps=len(nni),
                                                                           share=(one_new / len(nni) if (one_read and nni) else None)),
                R_L_share_on_new_one_iteration_steps=sh_one, nni_counts=dict(Counter(str(n_) for n_ in nni)),
                fail_blocks=int(sum(int((x.get("norms") or {}).get("n_fail_blocks") or 0) for x in ch)), norms=S.get("norms"), coverage=S.get("coverage"),
                note="R_L: the aggregate local balance, the sum of 80 local balances from their own archived starts (§9-3)"), new


def stage_EL(out, log=print):
    """§3.3 as amended §9-1, §9-3: V and L's state for L32 and L16; the localisation on the x0.01 cohort; P4's facts; the stopping rule."""
    j._refuse(out, STAGE_JSON["EL"])
    L = j._need(out, STAGE_JSON["L"], "L has not run: no reading of L (§1)")
    t0 = time.perf_counter()
    rv = json.load(open(os.path.join(SRC_H, "W4b2h_review.json")))
    sd = stage_deadline_of(L)
    sets = {}
    for label, twin in REPLAYS.items():
        S = (L.get("sets") or {}).get(label) or {}
        R0 = r0_of(rv, twin)
        src, rows = _source(twin)
        rd, new = _set_reading(S, label, R0, out, names=[x["name"] for x in rows[:N_CHUNKS]], stage_deadline=sd)
        times = _ledger(src)[0]
        rd["endpoints"] = dict(new=endpoint_balances(times, [None if x is None else -float(np.sum(x["c_sum"])) for x in new]))
        try:
            old = _old_cohort(twin)
            rd["localisation"] = localise(old, new, rd["valid"] and rd["state"] == "local recovery")
            if all(o is not None for o in old) and len(old) == N_CHUNKS:       # §3.3: the x0.01 meters reproduce R0 (reported)
                rd["R0_meter_L"] = -sum(float(o["c_sum"].sum()) for o in old) / LITRE
            rd["endpoints"]["old"] = endpoint_balances(times, [None if o is None else -float(np.sum(o["c_sum"])) for o in old])
        except Exception as err:                                   # noqa: BLE001 -- a reported reading; recorded
            rd["localisation"] = dict(state="not read", why=[repr(err)])
        sets[label] = rd
        log(f"  EL {label}: V {rd['valid']} ({rd['why'][:2]}); R_L {rd['R_L']} L against R0 {R0} L; {rd['state']}; localisation "
            f"{rd['localisation']['state']}")
    L32 = sets["L32"]
    launch = bool(L32["valid"] and L32["state"] in LAUNCH)
    stop = stop_text(L32)
    lines = dict(L32=L32["state"], L16=sets["L16"]["state"], L32_localisation=L32["localisation"]["state"],
                 stop=(stop if stop else "the coupled runs launch (L32 reads 'local recovery' or 'partial' with V)"))
    rec = dict(prereg=PREREG, L_state=L.get("state"), sets=sets, launch=launch, stop=stop, package=dict(lines=lines), wall_s=time.perf_counter() - t0)
    _save(out, STAGE_JSON["EL"], rec)
    log(f"  EL: {lines}")


# ---- the coupled runs and their meters --------------------------------------------------------------------------------------------------
def stage_run(out, arm, log=print, deviation=None):
    """§1, §3.6: H16', H32' and J2' after B and only if EL reads L32 as 'local recovery' or 'partial' with V; one run each (write-once)."""
    if arm not in RUNS:
        raise SystemExit(f"{arm}: not a W4b-2k run")
    j._refuse(out, STAGE_JSON[arm])
    _b_passed(out)
    EL = fl._load_json(out, STAGE_JSON["EL"])
    if EL is None:
        raise SystemExit("EL has not run: no coupled run before L's reading (§1)")
    if not EL.get("launch"):
        L32 = (EL.get("sets") or {}).get("L32") or {}
        raise SystemExit(f"the stopping rule (§3.6): EL reads L32 as {L32.get('state')!r} (V {L32.get('valid')}): {arm} is not run")
    pw = _power_gate(deviation, log)
    prov = provenance()
    rec, wd = _arm_run(out, arm, log)
    rec["power"], rec["power_end"], rec["provenance"] = pw, power(), prov
    _finish(rec, wd, log)
    _save(out, STAGE_JSON[arm], rec)
    log(f"  {arm}: saved ({(rec.get('reached') or [])[-1:]} reached; infeasible {rec.get('infeasible')}; {rec.get('wall_s', 0):.0f} s)")


def stage_M(out, arm, log=print, deviation=None):
    """§2, §9-2, §9-5: H1's meter on the run's booked chunks to the last endpoint it reached, under a 15-min deadline, M-I1 / M-I2 on, each
    replay's log reconciled with the booked chunk's, the norm gate per chunk."""
    key = _m_key(arm)
    j._refuse(out, key)
    _b_passed(out)
    if arm not in RUNS:
        raise SystemExit(f"{arm}: not a W4b-2k run")
    X = j._need(out, STAGE_JSON[arm], f"{arm} has not run")
    rec = dict(prereg=PREREG, arm=arm, power=_power_gate(deviation, log), provenance=provenance(), deadline_s=M_DEADLINE_S)
    wd = os.path.join(out, arm)
    if not X.get("reached"):
        rec["not_read"] = f"{arm} reached no endpoint"
        _save(out, key, rec)
        return
    try:
        t, rows = _ledger(wd)
    except (OSError, KeyError, ValueError) as err:
        rec["not_read"] = f"{arm}: no ledger ({err!r})"
        _save(out, key, rec)
        return
    t0 = time.perf_counter()
    deadline = _clock() + M_DEADLINE_S
    n = r._ix(t, max(X["reached"]))
    try:
        g, reg = _geom()
        recs, meters, info = replay_set(out, f"M_{arm}", wd, rows, n, 1.0, g, reg, True, deadline=deadline, clock=_clock, log=log, booked=True)
        q._save_meters(os.path.join(out, f"M_{arm}_meter.npz"), meters)
    except Exception as err:                                       # noqa: BLE001 -- recorded; the JSON is written
        recs, info = [], dict(deadline_hit=False, error=repr(err), n=n, n_done=0)
    pad = [None] * max(0, n - len(recs))
    per = [None if x.get("stalled") else x.get("resid_ss_meter") for x in recs] + pad
    cR = [None if x.get("stalled") else x.get("c_R") for x in recs] + pad
    stalled = [x["k"] for x in recs if x.get("stalled")] + list(range(len(recs), n))
    eq = [bool((x.get("logs") or {}).get("equal")) for x in recs if not x.get("stalled")]
    rec.update(chunks=recs, info=info, n=n, metered=sum(1 for x in recs if not x.get("stalled")), stalled=stalled,
               I1=q._gate_summary(recs, "I1"), I2=q._gate_summary(recs, "I2"), resid_ss_to=q._to_endpoints(t, per), c_R_to=q._to_endpoints(t, cR),
               steps=int(sum(int(x.get("steps") or 0) for x in recs)), norms=norm_gate([x.get("norms") for x in recs] + pad),
               logs=dict(all_equal=bool(recs and len(eq) == n and all(eq)), not_equal=[x["k"] for x in recs if not x.get("stalled") and not (x.get("logs") or {}).get("equal")]),
               replay_wall_s=info.get("wall_s"), wall_s=time.perf_counter() - t0, cost_limited=bool(info.get("deadline_hit")), power_end=power())
    _save(out, key, rec)
    log(f"  M {arm}: {rec['metered']} / {n} chunks; {rec['wall_s']:.0f} s; M-I1 {rec['I1']['pass_']}; M-I2 {rec['I2']['pass_']}; logs equal "
        f"{rec['logs']['all_equal']}; norms {rec['norms']['state']}; deadline hit {info.get('deadline_hit')}")


# ---- E ------------------------------------------------------------------------------------------------------------------------------------
@contextlib.contextmanager
def _as_h():
    """W4b-2h's run readers (acceptance, items, M43, events) on the W4b-2k runs: its stage JSON and meter names looked up under W4b-2k's."""
    saved_json, saved_m = dict(h.STAGE_JSON), h._m_key
    h.STAGE_JSON.update({a: STAGE_JSON[a] for a in RUNS})
    h._m_key = _m_key
    try:
        yield
    finally:
        h.STAGE_JSON.clear()
        h.STAGE_JSON.update(saved_json)
        h._m_key = saved_m


def _h32_balance(X, part, D, M, V):
    acc = part["acc"]
    complete, failed = h.run_complete(acc)
    rs = ((M or {}).get("resid_ss_to") or {}).get(str(T_B)) if M and not M.get("not_read") else None
    try:
        a6 = float(acc["A"]["A6"]["by_endpoint"][str(T_B)]["domain_resid"]) / LITRE
    except (KeyError, TypeError, ValueError):
        a6 = None
    return dict(valid=V["valid"], why=V["why"], reached_t_b=bool(X.get("reached_t_b")), complete=bool(complete and (D or {}).get("pass_")),
                R_H=(None if rs is None else float(rs) / LITRE), acceptance=acc.get("acceptance"), failed=list(failed) + ([] if (D or {}).get("pass_") else ["D"]),
                A6_domain_resid_t_b_L=a6)


def _one_share(M):
    """P12c: the one-iteration share over the metered booked steps, read only with full coverage to t_b and every history mapped."""
    if not M or M.get("not_read") or M.get("n") != N_CHUNKS or M.get("metered") != N_CHUNKS or not (M.get("logs") or {}).get("all_equal"):
        return None
    ns = [x.get("norms") or {} for x in M.get("chunks") or []]
    if len(ns) != N_CHUNKS or not all(x.get("history_ok") for x in ns):
        return None
    steps = sum(len(x.get("nni") or []) for x in ns)
    return (sum(int(x.get("one") or 0) for x in ns) / steps) if steps else None


def attribution_of(chunks, z, zt):
    """Reported (§9-3): H32''s per-step balance on its own one-iteration steps and the rest -- the totals of each sign, sum |r| and the
    cells' absolute closures of each part (Codex's landed review 2026-11-03 §8: they had been passed empty) -- and per chunk against H32's
    x0.01 totals (no step pairing: the trajectories differ)."""
    parts = {k_: [] for k_ in ("one_c", "one_a", "oth_c", "oth_a", "all_c", "all_a")}
    per = []
    for x in chunks or []:
        k_ = int(x["k"])
        key, keya = f"c{k_:04d}_dom_c_sum", f"c{k_:04d}_dom_c_abs"
        if x.get("stalled") or z is None or key not in z:
            continue
        c, a = np.asarray(z[key], float), np.asarray(z[keya], float)
        nni = np.asarray((x.get("norms") or {}).get("nni") or [], int)
        if nni.size == c.size:
            parts["one_c"].append(c[nni == 1]); parts["one_a"].append(a[nni == 1])
            parts["oth_c"].append(c[nni != 1]); parts["oth_a"].append(a[nni != 1])
        parts["all_c"].append(c); parts["all_a"].append(a)
        old = (-float(np.sum(zt[key])) / LITRE) if (zt is not None and key in zt) else None
        per.append(dict(k=k_, new_L=-float(c.sum()) / LITRE, old_L=old))
    cat = lambda xs: np.concatenate(xs) if xs else np.zeros(0)
    return dict(read=True, all=_stats(cat(parts["all_c"]), cat(parts["all_a"])), one_iteration=_stats(cat(parts["one_c"]), cat(parts["one_a"])),
                other=_stats(cat(parts["oth_c"]), cat(parts["oth_a"])), per_chunk=per, note="reported, gating nothing; H32' - H32 per chunk, no step pairing")


def _attribution(out, M, twin_meter):
    z, zt = _npz(os.path.join(out, "M_H32p_meter.npz")), _npz(twin_meter)
    if z is None or not M or M.get("not_read"):
        return dict(read=False)
    return attribution_of(M.get("chunks"), z, zt)


def _run_facts(X, part, D, M, V, Hb):
    acc = part["acc"]
    m40 = i.m40_check(X.get("M40"), i.M40_PER_CHUNK * N_CHUNKS)
    m43, est = part["m43"] or {}, part["event_status"] or {}
    return dict(reached_t_b=bool(acc.get("reached_t_b")), acceptance=acc.get("acceptance"), flagged=acc.get("flagged"), rung2=acc.get("rung2_chunks"),
                M40=bool(m40["pass_"]), M43=bool(m43.get("pass_")), M43_chunks=m43.get("chunks"), D=bool((D or {}).get("pass_")),
                steps=(X.get("accepted_steps") or {}).get("steps"), nni=(X.get("accepted_steps") or {}).get("nni"),
                dump_retries=list((X.get("dump_retries") or {}).get("accepted") or []), one_share=_one_share(M), valid=V["valid"], R_H_L=Hb.get("R_H"),
                events=dict((k_, est.get(k_)) for k_ in ("status", "complete", "all_ok", "n_bad", "n_not_read")))


def _events_b3(P, R, A, E1h):
    """§3.7: the four comparisons' event pairs at b/3, the resolution check on (descriptive); a pair read only when strict M43 passes on both
    members and both are accepted."""
    thr, Eq = R["thr"], R["Eq"]
    m16 = h.m43_dir(os.path.join(SRC_H, "H16"), h.SETTINGS["H16"][2])
    loc16, r16 = h._located(SRC_H, "H16", thr, m16), E1h["parts"]["H16"]["acc"]["reads"].get(str(T_B))
    mJ2 = h.m43_dir(os.path.join(SRC_J, "J2"), h.ARCHIVED["J2"])
    locJ2, rJ2 = h._located(SRC_J, "J2", thr, mJ2), A["J2"]["acc"]["reads"].get(str(T_B))
    pair = lambda lb, ob, rb, arm: h.events_desc(h.events_between(lb, ob, P[arm]["loc"], P[arm]["m43"].get("pass_"), Eq, P[arm]["read_tb"], arm,
                                                                  scale=h.SETTLED_FRAC, resolution=True, read_base=rb))
    p16 = (P["H16p"]["loc"], P["H16p"]["m43"].get("pass_"), P["H16p"]["read_tb"])
    return dict(host=pair(*p16, "H32p"), rn=pair(*p16, "J2p"), tol16=pair(loc16, m16.get("pass_"), r16, "H16p"), tolJ2=pair(locJ2, mJ2.get("pass_"), rJ2, "J2p"))


def stage_E(out, log=print):
    """§3.2-§3.8 as amended §9: per run D, acceptance (W4b-2h's readers), V; the four screens; the balance reading; the candidate and its
    tolerance status; the events; the package reading. With the stopping rule, L's readings only."""
    j._refuse(out, STAGE_JSON["E"])
    EL = j._need(out, STAGE_JSON["EL"], "EL has not run")
    L32 = (EL.get("sets") or {}).get("L32") or {}
    lines = dict((EL.get("package") or {}).get("lines") or {})
    if not EL.get("launch"):
        bal = balance_reading(L32, None)
        rec = dict(prereg=PREREG, launched=False, runs={}, comparisons={}, balance=bal, candidate=dict(reading="not run (the stopping rule)", C=None),
                   package=dict(lines=dict(lines, runs="not run (the stopping rule)", balance=bal["state"], stop=stop_text(L32))))
        _save(out, STAGE_JSON["E"], rec)
        log(f"  E: the stopping rule; {rec['package']['lines']}")
        return
    X = {a: j._need(out, STAGE_JSON[a], f"{a} has not run") for a in RUNS}
    for a, x in X.items():
        if x.get("reached") and fl._load_json(out, _m_key(a)) is None:
            raise SystemExit(f"{a} reached an endpoint but its meter has not run")
    t0 = time.perf_counter()
    A = h._archived()
    keys = A["keys"]
    R = h._readers()
    E1h = json.load(open(os.path.join(SRC_H, "W4b2h_E1.json")))
    H16 = E1h["parts"]["H16"]
    with _as_h():
        P = {a: h._run_part(out, a, R["base"], R["clo"], R["taus"], R["Cn"], R["t62"], R["Eq"], R["loc3"], R["m3"].get("pass_"), R["thr"], keys)
             for a in RUNS}
    D = {a: deck_gate_dir(os.path.join(out, a), TWIN_DIR[a]) for a in RUNS}
    M = {a: fl._load_json(out, _m_key(a)) for a in RUNS}
    V = {a: dict(zip(("valid", "why"), coupled_valid(D[a], X[a], M[a]))) for a in RUNS}
    host = screen(P["H32p"]["items"], P["H32p"]["acc"], "H32p", D["H32p"], P["H16p"]["items"], P["H16p"]["acc"], "H16p", D["H16p"], keys)
    rn = screen(P["J2p"]["items"], P["J2p"]["acc"], "J2p", D["J2p"], P["H16p"]["items"], P["H16p"]["acc"], "H16p", D["H16p"], keys)
    tol16 = screen(P["H16p"]["items"], P["H16p"]["acc"], "H16p", D["H16p"], H16["items"], H16["acc"], "H16", None, keys)
    tolJ2 = screen(P["J2p"]["items"], P["J2p"]["acc"], "J2p", D["J2p"], A["J2"]["items"], A["J2"]["acc"], "J2", None, keys)
    desc = h.signed(P["H32p"]["items"], "H32p", E1h["parts"]["H32"]["items"], "H32", keys)
    cand = candidate_p(host["state"], rn["state"], {a: V[a]["valid"] for a in RUNS}, tol16["state"], tolJ2["state"])
    Hb = {a: _h32_balance(X[a], P[a], D[a], M[a], V[a]) for a in RUNS}
    bal = balance_reading(L32, Hb["H32p"])
    facts = {a: _run_facts(X[a], P[a], D[a], M[a], V[a], Hb[a]) for a in RUNS}
    att = _attribution(out, M["H32p"], os.path.join(SRC_H, "M_H32_meter.npz"))
    evd = _events_b3(P, R, A, E1h)
    lines = dict(lines, **{a: P[a]["line"] + ("" if V[a]["valid"] else f"; V fails ({'; '.join(V[a]['why'][:3])})") for a in RUNS},
                 host=f"host settled at /16 at x0.001: {host['state']}", rn=f"radial and network small at /16 at x0.001: {rn['state']}",
                 tol16=f"the tolerance small at H16's settings: {tol16['state']}", tolJ2=f"the tolerance small at J2's settings: {tolJ2['state']}",
                 balance=f"the balance reading (claim 1): {bal['state']}",
                 candidate=cand["reading"] + (f"; its tolerance status {cand['tolerance']}" if cand["C"] else ""))
    rec = dict(prereg=PREREG, launched=True,
               runs={a: dict(h._part_rec(P[a]), facts=facts[a], D=D[a], V=V[a], balance=Hb[a]) for a in RUNS},
               comparisons=dict(host=host, rn=rn, tol16=tol16, tolJ2=tolJ2), H32p_H32=dict(desc, note="descriptive: H32 is not accepted (§3.4)"),
               candidate=cand, balance=bal, attribution=att, events_b3=evd, package=dict(lines=lines), wall_s=time.perf_counter() - t0)
    _save(out, STAGE_JSON["E"], rec)
    log(f"  E: {lines}; host' max {host['max_over_b']} b; rn' max {rn['max_over_b']} b; tol16 max {tol16['max_over_b']} b; tolJ2 max "
        f"{tolJ2['max_over_b']} b; {rec['wall_s']:.0f} s")


def stage_summary(out, log=print):
    """§9-6: the predictions clause by clause, written with or without E (an early stop does not suppress L's reading or the scores)."""
    j._refuse(out, STAGE_JSON["summary"])
    B, EL, E = (fl._load_json(out, STAGE_JSON[k_]) for k_ in ("B", "EL", "E"))
    P = score_predictions(B, EL, E)
    rec = dict(prereg=PREREG, predictions=P, hits=[p for p in ORDER if P[p]["hit"] is True], misses=[p for p in ORDER if P[p]["hit"] is False],
               not_scoreable=[p for p in ORDER if P[p]["hit"] is None], package=((E or {}).get("package") or (EL or {}).get("package") or {}))
    _save(out, STAGE_JSON["summary"], rec)
    log(f"  summary: {rec['package']}; hits {rec['hits']}; misses {rec['misses']}; not scoreable {rec['not_scoreable']}")


# ==== Codex's landed review (2026-11-03): post hoc, archive only, gating nothing ==========================================================
def _histories(paths):
    """The solver histories of a set of KINSOL logs under U12's rules: the blocks, those that do not parse (a missing final statistics block
    among them), the failure blocks, the nonfinite or negative printed norms."""
    n_logs = blocks = bad = fails = nonfinite = 0
    for p_ in paths:
        hh = history(_read(p_))
        n_logs += 1
        blocks += len(hh["blocks"])
        bad += len(hh["bad"])
        fails += sum(1 for b in hh["blocks"] if b["kind"] == "failure")
        nonfinite += sum(1 for b in hh["blocks"] for x in (b.get("norms") or []) if not (np.isfinite(x) and x >= 0.0))
    return dict(logs=n_logs, blocks=blocks, bad=bad, failure_blocks=fails, nonfinite_norms=nonfinite)


def stage_review(out, log=print):
    """Codex's landed review 2026-11-03 §3, §8-§10: the corrected readers on the landed archive -- V on L32 and L16 (distinct expected chunks,
    consistent summaries, the meter arrays, the whole-L deadline) and on the three runs (their chunk records), every history under U12's
    rules -- against the landed readings; the per-step localisation counts; the endpoint balances, old and new; H32''s attribution with
    its cell closures."""
    key = "W4b2k_review"
    j._refuse(out, key)
    t0 = time.perf_counter()
    L, EL, E = (j._need(out, STAGE_JSON[k_]) for k_ in ("L", "EL", "E"))
    rv = json.load(open(os.path.join(SRC_H, "W4b2h_review.json")))
    sd = stage_deadline_of(L)
    sets = {}
    for label, twin in REPLAYS.items():
        S = L["sets"][label]
        src, rows = _source(twin)
        rd, new = _set_reading(S, label, r0_of(rv, twin), out, names=[x["name"] for x in rows[:N_CHUNKS]], stage_deadline=sd)
        times = _ledger(src)[0]
        old = _old_cohort(twin)
        loc = localise(old, new, rd["valid"] and rd["state"] == "local recovery")
        landed = EL["sets"][label]
        sets[label] = dict(valid=rd["valid"], why=rd["why"], state=rd["state"], R_L=rd["R_L"], landed=dict(valid=landed["valid"], state=landed["state"],
                           localisation=landed["localisation"]["state"]), localisation=dict((k_, loc[k_]) for k_ in ("state", "why", "coverage", "share_of_change",
                           "steps", "missing_old", "cohort")),
                           endpoints=dict(new=endpoint_balances(times, [None if x is None else -float(np.sum(x["c_sum"])) for x in new]),
                                          old=endpoint_balances(times, [None if o is None else -float(np.sum(o["c_sum"])) for o in old])),
                           histories=_histories([os.path.join(out, label, f"c{x['k']:04d}", f"{x['name']}.out.kinsol.log") for x in S["chunks"]]))
        log(f"  review {label}: V {rd['valid']} ({rd['why'][:2]}); {rd['state']} (landed {landed['state']}); localisation {loc['state']}; steps "
            f"{loc['steps']}; histories {sets[label]['histories']}")
    runs = {}
    for a_ in RUNS:
        X, M = j._need(out, STAGE_JSON[a_]), j._need(out, _m_key(a_))
        ok, why = coupled_valid(E["runs"][a_]["D"], X, M)
        logs = ([os.path.join(out, f"M_{a_}", f"c{x['k']:04d}", f"{x['name']}.out.kinsol.log") for x in M["chunks"]]
                + [os.path.join(out, a_, f"{x['name']}.out.kinsol.log") for x in M["chunks"]])
        runs[a_] = dict(valid=ok, why=why, landed_valid=E["runs"][a_]["V"]["valid"], histories=_histories(logs))
        log(f"  review {a_}: V {ok} ({why[:2]}; landed {runs[a_]['landed_valid']}); histories {runs[a_]['histories']}")
    att = _attribution(out, j._need(out, _m_key("H32p")), os.path.join(SRC_H, "M_H32_meter.npz"))
    launch = bool(sets["L32"]["valid"] and sets["L32"]["state"] in LAUNCH)
    unchanged = bool(all(x["valid"] == x["landed"]["valid"] and x["state"] == x["landed"]["state"] and x["localisation"]["state"] == x["landed"]["localisation"]
                         for x in sets.values()) and all(x["valid"] == x["landed_valid"] for x in runs.values()) and launch == bool(EL.get("launch")))
    rec = dict(prereg=PREREG, review="validation/sanity/W4b-2k_critical_review__2026-11-03.md (untracked)", stage_deadline=sd, sets=sets, runs=runs,
               attribution_H32p=att, launch=launch, landed_readings_unchanged=unchanged,
               note="post hoc, archive only, gating nothing; the landed stage JSONs are not rewritten", wall_s=time.perf_counter() - t0)
    _save(out, key, rec)
    log(f"  review: launch {launch}; landed readings unchanged {unchanged}; H32' one-iteration c_abs {att.get('one_iteration', {}).get('c_abs')} L, "
        f"other {att.get('other', {}).get('c_abs')} L; {rec['wall_s']:.0f} s")


def stage_window(out, log=print):
    """Codex's landed review 2026-11-03 §4, §12 (1): chunks 72-76 around the host screen's 37 exceedances at 0.29165 d, at /16 against /32
    -- the ledger rows of H16', H32' and J2' and of the x0.01 H16, H32 and J2 (H32 descriptive: not accepted), and the dense M43 trench
    volume through chunks 73-75, H32' - H16' normalised by the V_F b at 0.29165 d. Post hoc, archive only, gating nothing."""
    key = "W4b2k_window"
    j._refuse(out, key)
    t0 = time.perf_counter()
    E = j._need(out, STAGE_JSON["E"])
    dirs = dict(H16p=os.path.join(out, "H16p"), H32p=os.path.join(out, "H32p"), J2p=os.path.join(out, "J2p"), H16=TWIN_DIR["H16p"], H32=TWIN_DIR["H32p"],
                J2=TWIN_DIR["J2p"])
    win, dens = {}, {}
    for a_, wd in dirs.items():
        z = np.load(os.path.join(wd, "coupled.npz"), allow_pickle=True)
        win[a_] = window_rows(json.loads(str(z["rows"])), z, WINDOW)
        dens[a_] = j.dense_of(wd)
    e29 = "0.29164999999999996"
    bmap = {tuple(j._key(x)): float(x["b"]) for x in E["runs"]["H16p"]["items"] if x.get("comparable")}
    times = dens["H16p"]["times"]
    lo, hi = float(times[WINDOW[1]]), float(times[WINDOW[-1]])
    dense = {}
    for x_, y_ in (("H32p", "H16p"), ("J2p", "H16p"), ("H32", "H16")):
        tx, ty = np.asarray(dens[x_]["t"]), np.asarray(dens[y_]["t"])
        same = bool(tx.shape == ty.shape and np.array_equal(tx, ty))
        if not same:
            dense[f"{x_}-{y_}"] = dict(read=False, why="the dense times differ")
            continue
        sel = (tx >= lo - 1e-12) & (tx <= hi + 1e-12)
        dV = np.asarray(dens[x_]["V"], float)[sel] - np.asarray(dens[y_]["V"], float)[sel]
        b8, bt = bmap.get(("V_F", "row", 8, e29)), bmap.get(("V_F", "total", None, e29))
        dense[f"{x_}-{y_}"] = dict(read=True, t=tx[sel].tolist(), row8_over_b=(dV[:, 8] / b8).tolist() if b8 else None,
                                   total_over_b=(dV.sum(axis=1) / bt).tolist() if bt else None, b_row8=b8, b_total=bt)
    pick = lambda a_, k_, f_: next(r_[f_] for r_ in win[a_] if r_["chunk"] == k_)
    summary = {a_: dict(pond_sump_end_73_L=pick(a_, 73, "pond_sump_end_L"), deviation_in_74_L=pick(a_, 74, "deviation_in_L"), dry_out_74=pick(a_, 74, "dry_out"),
                        V_seg_end_74_L=pick(a_, 74, "V_seg_end_L"), V_seg_end_75_L=pick(a_, 75, "V_seg_end_L"), source_in_75_L=pick(a_, 75, "source_in_L"))
               for a_ in dirs}
    rec = dict(prereg=PREREG, review="validation/sanity/W4b-2k_critical_review__2026-11-03.md (untracked) §4, §12 (1)", window=list(WINDOW), rows=win,
               summary=summary, dense=dense, note="post hoc, archive only, gating nothing; H32 (x0.01) is not accepted: its values are descriptive",
               wall_s=time.perf_counter() - t0)
    _save(out, key, rec)
    for a_, x in summary.items():
        log(f"  window {a_}: " + "; ".join(f"{k_} {v_:.6g}" for k_, v_ in x.items()))


STAGES = dict(EL=stage_EL, E=stage_E, summary=stage_summary, review=stage_review, window=stage_window)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stage", required=True, choices=sorted(list(STAGES) + list(RUNS) + ["B", "L", "M"]))
    ap.add_argument("--arm", choices=RUNS, help="M only: the run to meter")
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--battery-deviation", default=None, help="the W4b-2k prereg §8 deviation that permits a launch on battery (§1)")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    tag = args.stage + (f"_{args.arm}" if args.stage == "M" else "")
    log_path = os.path.join(args.out, f"stage_{tag}.log")

    def log(msg):
        print(msg, flush=True)
        with open(log_path, "a") as f_:
            f_.write(msg + "\n")
    log(f"== W4b-2k stage {tag} {time.strftime('%Y-%m-%dT%H:%M:%S')}")
    if args.stage == "M":
        if not args.arm:
            raise SystemExit("--stage M needs --arm")
        stage_M(args.out, args.arm, log, deviation=args.battery_deviation)
    elif args.stage in RUNS:
        stage_run(args.out, args.stage, log, deviation=args.battery_deviation)
    elif args.stage == "B":
        stage_B(args.out, log, deviation=args.battery_deviation)
    elif args.stage == "L":
        stage_L(args.out, log, deviation=args.battery_deviation)
    else:
        STAGES[args.stage](args.out, log)


if __name__ == "__main__":
    main()
