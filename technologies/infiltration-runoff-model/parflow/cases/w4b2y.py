#!/usr/bin/env python3
"""W4b-2y (docs/plans/2026-11-06-W4b-2y-seed-rule-prereg.md; where its §13 and §0-§12 differ, §13 governs): the frozen seed-rule
comparison at chunks 73 and 74.
    Five carry rules for the host's starting step (InitialStep): R0 the carried remainder (M41', as implemented), R1 the last full step,
    R2 the cap start, R3 cap/8, R4 the base unit. Stage A models ParFlow's Growth clock and the host's ladder and dump acceptance as
    arithmetic (§13-1) and runs each rule's 80-chunk chain at /16, /32, /64 and /128. X replays chunks 73 and 74 frozen from each twin's
    own booked inputs (H16' and H32'), only the seed and the cap changed: 104 cells (§2.1, §13-8). EX reads the offsets from the smallest
    registered seed, the screen with Phi, the decision (§13-6) and chunk 74's descriptive responses (§13-3).

    B        tests/test_w4b2y.py, test_w4b2x.py, test_w4b2m.py, test_w4b2k.py, test_w4b2h.py, test_w4b2j.py (+ the network and cases
             suites if shared code changed)                                                               -> W4b2y_B.json
    A        archive only: the caps, A-I (the twins' booked chains under R0), the rule chains, A-II (§13-1's table), admissibility
             (§13-2), A-III (the far reader and the sump-column soil water against the archive, §13-3)  -> W4b2y_A.json
    X        the 104 cells in §13-8's order under one 30-min launch deadline: each staged from its twin, its manifest, hashes and deck
             gated before its launch, the executable checked against W4b-2x's, W4b-2k's bounded launcher, W4b-2k's meter (gates only
             on the four controls), the post-run gates, the per-step pond and R water                    -> W4b2y_X.json
    EX       archive only: completeness fail closed, the identity controls, the premise (the clock, the equivalences), the derived
             quantities, the reading, chunk 74 descriptive (the far-pressure vector, the sump soil)      -> W4b2y_EX.json
    summary  the predictions, clause by clause (§7, §13-10)                                              -> W4b2y_gates.json

`replay_db` and `write_db` (W4b-2q), W4b-2k's bounded launcher and meter, W4b-2x's post-run gate, launcher facts and drying record,
and the coupled run's own constructor (`w4b_ladder.coupler_for`, for the far reader) are reused by import, unchanged. Read only:
~/parflow-runs/w4b2k/ (H16''s and H32''s run directories, ledgers, iterates.json and decks) and ~/parflow-runs/w4b2x/ (W4b2x_X.json and
two cells). Every cell directory is fresh; a JSON once written is not rewritten. `pmset -g batt` is read before B and X, and before and
after every launch; a battery launch needs --battery-deviation naming a W4b-2y §12 entry. A and X refuse unless git HEAD and the run
path's status equal B's record (X: A's too).

    PARFLOW_DIR=~/parflow/install caffeinate -s -i .venv/bin/python parflow/cases/w4b2y.py --stage X --out ~/parflow-runs/w4b2y
"""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "network")))

import pf_logs                                                     # noqa: E402
import w4b2q as q                                                  # noqa: E402
import w4b2i as i                                                  # noqa: E402
import w4b2j as j                                                  # noqa: E402
import w4b2h as h                                                  # noqa: E402
import w4b2k as k                                                  # noqa: E402
import w4b2m as wm                                                 # noqa: E402
import w4b2x as x                                                  # noqa: E402
import w4b1f_loam as fl                                            # noqa: E402
from pids_network.sidecar import parflow_host as ph                # noqa: E402

PREREG = "docs/plans/2026-11-06-W4b-2y-seed-rule-prereg.md"
OUT = os.path.expanduser("~/parflow-runs/w4b2y")
SRC_K = k.OUT
SRC_X = x.OUT
TWINS = ("H32p", "H16p")                                           # §2.3, §13-8: H32' before H16'
CHUNKS = (73, 74)
NAMES = {73: "c0073r2a0", 74: "c0074r3a0"}                         # §13-7: the booked names, the same in both twins
FRACS = (32, 64)                                                   # the screen caps
BASE_FRACS = (32, 64, 128, 256, 512)                               # the base-unit sequence
CAP_UNITS = {73: {16: 254, 32: 127, 64: 64, 128: 32, 256: 16, 512: 8},          # F6: rnd(dt / N) in base units
             74: {16: 1302, 32: 651, 64: 326, 128: 163, 256: 81, 512: 41}}
CURVES = {(73, 32): (1, 2, 4, 8, 16, 17, 32, 64, 108, 127), (73, 64): (1, 2, 4, 8, 16, 32, 54, 64),             # §2.1
          (74, 32): (1, 2, 4, 8, 16, 32, 64, 81, 121, 127, 128, 256, 417, 651), (74, 64): (1, 2, 4, 8, 16, 32, 38, 41, 64, 128, 326)}
RULES = ("R0", "R1", "R2", "R3", "R4")
RULE_SEED = {"R0": {(73, 32): 17, (73, 64): 16, (74, 32): 121, (74, 64): 38},                                  # §13-1's table
             "R1": {(73, 32): 108, (73, 64): 54, (74, 32): 127, (74, 64): 64},
             "R2": {(73, 32): 127, (73, 64): 64, (74, 32): 417, (74, 64): 326},
             "R3": {(73, 32): 16, (73, 64): 8, (74, 32): 81, (74, 64): 41},
             "R4": {(73, 32): 1, (73, 64): 1, (74, 32): 1, (74, 64): 1}}
A2_EXPECT = {("R0", 32): dict(booked=2723, attempted=2756, retries=1, first_at_cap=9, stall=None),             # §13-1's table
             ("R0", 64): dict(booked=5251, attempted=5251, retries=0, first_at_cap=37, stall=None),
             ("R0", 128): dict(stall=63),
             ("R1", 32): dict(booked=2641, attempted=2872, retries=7, first_at_cap=73, stall=None),
             ("R1", 64): dict(booked=5196, attempted=5196, retries=0, first_at_cap=77, stall=None),
             ("R1", 128): dict(booked=10310, attempted=10570, retries=2, stall=None),
             ("R2", 32): dict(booked=2639, attempted=2969, retries=10, first_at_cap=75, stall=None),
             ("R2", 64): dict(booked=5193, attempted=5193, retries=0, first_at_cap=80, stall=None),
             ("R2", 128): dict(booked=10305, attempted=10305, retries=0, stall=None),
             ("R3", 32): dict(booked=2960, attempted=2960, retries=0, first_at_cap=0, stall=None),
             ("R3", 64): dict(booked=5519, attempted=5519, retries=0, first_at_cap=0, stall=None),
             ("R3", 128): dict(booked=10700, attempted=11365, retries=5, stall=None),
             ("R4", 32): dict(booked=3718, attempted=3718, retries=0, first_at_cap=0, stall=None),
             ("R4", 64): dict(booked=6109, attempted=6109, retries=0, first_at_cap=0, stall=None),
             ("R4", 128): dict(stall=0)}
DECISION = {(73, 32): (1, 16, 17, 108, 127), (73, 64): (1, 8, 16, 54, 64),                                     # §13-8
            (74, 32): (1, 81, 121, 127, 417, 651), (74, 64): (1, 38, 41, 64, 326)}
CONTROLS = {"I73-32": (73, "H32p", 32, 17), "I74-32": (74, "H32p", 32, 121),                                   # §2.1: the booked chunks
            "I73-16": (73, "H16p", 16, 205), "I74-16": (74, "H16p", 16, 2)}
EQUIV_PAIRS = [((73, tw, fr, a), (73, tw, fr, b)) for tw in TWINS for fr, a, b in ((32, 108, 127), (64, 54, 64))]   # §4.3
EQUIV_X = ((73, "H16p", 32, 127), ("C32", "S16F16I16"))           # §4.3: against W4b-2x's cell (seed 0.0001025, the same first step)
ID_X = ("I73-32", ("C32", "S32F32I32"))                           # §4.3: I73-32 against W4b-2x's C32 S32F32I32
A1_TWINS = (("H16p", 16), ("H32p", 32))                            # §3: A-I, each twin's booked chain at its own cap
CHAIN_FRACS = (16, 32, 64, 128)                                    # §3: the chains reported
ADM_FRACS = (32, 64, 128)                                          # §1, §13-2: admissibility
TIME_EPSILON = 1.1920928955078125e-06                              # §13-1 (a): 10 x FLT_EPSILON (general.h:257), exactly
GROWTH = 1.3                                                       # the decks' TimeStep.GrowthFactor
ACCEPT_TOL_D = 1e-9                                                # §13-1 (b): pf_logs.dump_at on the printed dump time
REL_EQ = x.REL_EQ                                                  # the logs print 7 significant digits
SEED_TOL_D = 1e-12                                                 # §3 A-I: the written seed
THETA_L = 0.032                                                    # F10: the chosen screen
FAR_TOL_M = 1e-12                                                  # §13-3: A-III
SUMP_TOL_M3 = 1e-12                                                # §12-1 (a): A-III's sump-soil identity
ID_TOL_L = 1e-9                                                    # §4.3: I73-32 against W4b-2x's C32 S32F32I32
X_DEADLINE_S = 30 * 60.0                                           # §8: a launch deadline
CHILD_CAP_S = 600.0                                                # §8: each child <= min(600 s, the time left)
NROW = x.NROW
LITRE = k.LITRE
FAR_SHAPE = (19, 4)                                                # §13-3: 19 segments x 4 band layers
START_KEY, SOURCE_KEY = x.START_KEY, x.SOURCE_KEY
FIXED = x.FIXED
TOLK = k.TOLK
INSPECTION_BASE = "4fac9dd"                                        # F1, §13: the registration's inspection base
STAGE_JSON = dict(B="W4b2y_B", A="W4b2y_A", X="W4b2y_X", EX="W4b2y_EX", summary="W4b2y_gates", review="W4b2y_review", review2="W4b2y_review2")
RUN_PATH = x.RUN_PATH + ("parflow/cases/w4b2.py", "parflow/cases/w4b2c.py", "parflow/cases/w4b2y.py")
TESTS = ("tests/test_w4b2y.py", "tests/test_w4b2x.py", "tests/test_w4b2m.py", "tests/test_w4b2k.py", "tests/test_w4b2h.py", "tests/test_w4b2j.py")
QUAL_UNIFORM, QUAL_PREDICTED = "within θ over the sampled seed curve", "at the rule's predicted seeds"


def _clock():
    return time.perf_counter()


def _sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def _pr(v):
    """A value as the log prints it (`%e`, 7 significant digits; solver_richards.c:4998), read back."""
    return float("%e" % float(v))


def units(v):
    return int(round(float(v) / ph.BASE))


def litres(m3):
    return float(m3) / LITRE


def _sub(a, b):
    return None if a is None or b is None else float(a) - float(b)


def _k(d, key):
    """A dict entry by key, or by its string form (a JSON round trip turns int keys into strings)."""
    d = d or {}
    return d[key] if key in d else d.get(str(key))


# ==== §13-1: the clock, the acceptance test and the carries (pure) ==================================================================================
class ClockError(RuntimeError):
    """ParFlow's 'Time increment is too small; solver has failed' (solver_richards.c:3001-3016)."""


def clock(seed, cap, stop, min_step=None, dump=None, fails=(), growth=GROWTH):
    """§13-1 (a): ParFlow's Growth clock on one chunk from StartTime 0. dt = InitialStep before the loop; after each accepted step (the
    first pass too) dt x growth, then max(dt, MinStep), then min(dt, MaxStep); after a failed solve t - dt and dt / 2 (an error when
    (t + dt/2) - t <= TIME_EPSILON). With a positive `dump` interval the dump test: print_dt = dump_index x dump - t; if dt +
    TIME_EPSILON > print_dt, dt = print_dt unless |dt - print_dt| <= TIME_EPSILON, and the dump follows this step (the index advances).
    The stop clip: if t + dt >= stop, dt = stop - t (also below MinStep). The loop ends at t >= stop. `fails`: the solve attempts (0-based)
    that fail. Returns the accepted times and steps (unprinted), the first dump's time, the dumps written, whether the first dump was
    written with a kept step short of its time ('dump_early'), the failures and the attempts."""
    seed, cap, stop = float(seed), float(cap), float(stop)
    min_step = ph.BASE if min_step is None else float(min_step)
    fails = set(fails or ())
    t, dt, converged = 0.0, seed, True
    T, D = [], []
    dump_t, n_dumps, early, failures, attempt, dump_index = None, 0, False, 0, 0, 1.0
    while True:
        if converged:
            dt = dt * growth
            if dt < min_step:
                dt = min_step
            if dt > cap:
                dt = cap
        else:
            t = t - dt
            new_dt = 0.5 * dt
            if (t + new_dt) - t > TIME_EPSILON:
                dt = new_dt
            else:
                raise ClockError("Time increment is too small; solver has failed")
        dumping, kept = False, False
        if dump is not None and float(dump) > 0.0:
            print_dt = 0.0 + dump_index * float(dump) - t
            if dt + TIME_EPSILON > print_dt:
                if abs(dt - print_dt) > TIME_EPSILON:
                    dt = print_dt
                else:
                    kept = dt < print_dt
                dumping = True
        if t + dt >= stop:
            dt = stop - t
        t += dt
        if attempt in fails:
            attempt, failures, converged = attempt + 1, failures + 1, False
            continue
        attempt, converged = attempt + 1, True
        T.append(t)
        D.append(dt)
        if dumping:
            n_dumps += 1
            if dump_t is None:
                dump_t, early = t, bool(kept)
            dump_index += 1.0
        if t >= stop:
            break
    return dict(t=T, dt=D, dump_t=dump_t, n_dumps=n_dumps, dump_early=early, failures=failures, attempts=attempt)


def accepted(ck, duration):
    """§13-1 (b): the host accepts an attempt when its printed step table reaches the chunk's length (pf_logs.phase_complete) and its
    printed dump time is within 1e-9 d of it (pf_logs.dump_at)."""
    t = (ck or {}).get("t") or []
    if not t or ck.get("dump_t") is None:
        return False
    return bool(_pr(t[-1]) >= float(duration) - ACCEPT_TOL_D and abs(_pr(ck["dump_t"]) - float(duration)) <= ACCEPT_TOL_D)


def rule_carry(rule, prev, dt, cap):
    """§1, §13-1 (c), (e): rule's carry c for a chunk of length dt at cap `cap`. prev: None (the first chunk) or the previous booked
    chunk's printed clock dict(n, last, last_full, cap). R0: the printed last step (the first chunk dt / 5). R1: the printed step before
    the last when n >= 2 and the last < min(1.3 x it, the previous cap) x (1 - 1e-6), else the last (the first chunk dt / 5). R2: the cap.
    R3: the cap / 8. R4: the base unit."""
    if rule == "R2":
        return float(cap)
    if rule == "R3":
        return float(cap) / 8.0
    if rule == "R4":
        return ph.BASE
    if rule not in ("R0", "R1"):
        raise ValueError(f"not a registered rule: {rule!r}")
    if prev is None:
        return float(dt) / 5.0
    last = float(prev["last"])
    if rule == "R0":
        return last
    full = prev.get("last_full")
    if int(prev["n"]) >= 2 and full is not None and last < min(float(full) * GROWTH, float(prev["cap"])) * (1.0 - REL_EQ):
        return float(full)
    return last


def seed_of(c, dt, cap, rung=0, m=0):
    """§1: the written InitialStep from carry c (parflow_host run_chunk, ladder_settings, build_host_run): clamped to the chunk, then to
    the cap; divided by the rung's step divisor (rung 1 only) and rounded; x 0.8 per dump retry, rounded, never below the base unit."""
    c = min(float(c), float(dt))
    c = min(c, float(cap))
    d0 = ph.rnd(c / ph.LADDER[int(rung)].get("dt_div", 1.0))
    return max(ph.rnd(d0 * 0.8 ** int(m)), ph.BASE)


def chain(dts, frac, rule, floor=None):
    """§1, §13-1: the chain of `rule` over the chunk lengths `dts` at cap fraction 1/frac, no failed solve: per chunk the cap
    rnd(dt / frac), the carry, every attempt (rung, dump attempt, seed, steps, printed dump time, accepted) and the booked attempt's
    printed clock. The chain ends at a stall (every rung and dump attempt rejected). `floor` (review 2026-11-09 §10, an arithmetic
    diagnostic only, not a registered rule): the carry raised to at least `floor` before the clamps, the rung division and the retries."""
    chunks, prev, stall = [], None, None
    for kk, dt in enumerate(dts):
        dt = float(dt)
        cap = ph.rnd(dt * (1.0 / float(frac)))
        c = rule_carry(rule, prev, dt, cap)
        if floor is not None:
            c = max(c, float(floor))
        atts, done = [], None
        for a in range(len(ph.LADDER)):
            for mm in range(ph.DUMP_RETRIES + 1):
                s = seed_of(c, dt, cap, a, mm)
                ck = clock(s, cap, dt, min_step=ph.rnd(s * 1e-3), dump=dt)
                ok = accepted(ck, dt)
                atts.append(dict(rung=a, m=mm, seed=s, n=len(ck["dt"]), dump_print=(None if ck["dump_t"] is None else _pr(ck["dump_t"])), accepted=ok))
                if ok:
                    done = (a, mm, s, ck)
                    break
            if done is not None:
                break
        rec = dict(chunk=kk, dt=dt, cap=cap, carry=c, attempts=atts)
        if done is None:
            rec["stall"] = True
            chunks.append(rec)
            stall = kk
            break
        a, mm, s, ck = done
        steps = [_pr(v) for v in ck["dt"]]
        rec.update(stall=False, rung=a, m=mm, seed=s, n=len(steps), first=steps[0], first_raw=float(ck["dt"][0]), last=steps[-1],
                   last_full=(steps[-2] if len(steps) >= 2 else None), steps=steps)
        chunks.append(rec)
        prev = dict(n=len(steps), last=steps[-1], last_full=rec["last_full"], cap=cap)
    return dict(rule=rule, frac=int(frac), chunks=chunks, stall=stall)


def chain_summary(ch):
    """§13-1's columns for one chain: the written seeds at chunks 73 and 74 (base units), the booked and attempted steps, the dump
    retries, the first steps and seeds at the cap, the rung escalations, the stall."""
    cs = [c for c in ch["chunks"] if not c["stall"]]
    return dict(seeds={c["chunk"]: units(c["seed"]) for c in cs if c["chunk"] in CHUNKS}, booked=int(sum(c["n"] for c in cs)),
                attempted=int(sum(a["n"] for c in ch["chunks"] for a in c["attempts"])), retries=int(sum(len(c["attempts"]) - 1 for c in cs)),
                first_at_cap=int(sum(1 for c in cs if c["first_raw"] == c["cap"])), seed_at_cap=int(sum(1 for c in cs if c["seed"] == c["cap"])),
                rungs=int(sum(1 for c in cs if c["rung"])), stall=ch["stall"], chunks=len(ch["chunks"]))


def gate_A2(summ):
    """§3, §13-1: the five rules' chains at /32, /64 and /128 against the registered table, exactly."""
    diffs = []
    for (rule, frac), exp in A2_EXPECT.items():
        got = (summ or {}).get((rule, frac))
        if got is None:
            diffs.append(f"{rule} /{frac}: not computed")
            continue
        for key, v in exp.items():
            if got.get(key) != v:
                diffs.append(f"{rule} /{frac} {key}: {got.get(key)!r}, registered {v!r}")
        if frac in FRACS and exp.get("stall") is None:
            for ch in CHUNKS:
                if _k(got.get("seeds"), ch) != RULE_SEED[rule][(ch, frac)]:
                    diffs.append(f"{rule} /{frac} chunk {ch} seed: {_k(got.get('seeds'), ch)!r}, registered {RULE_SEED[rule][(ch, frac)]!r}")
    return dict(pass_=not diffs, diffs=diffs)


def admissible(summ):
    """§1, §13-2: a rule is admissible when its chains at /32, /64 and /128 complete without a stall; the same test for every rule."""
    return {r: all(((summ or {}).get((r, f)) or {}).get("stall", "absent") is None for f in ADM_FRACS) for r in RULES}


def gate_A1(model, booked):
    """§3 A-I: the model's R0 chain against a twin's booked chunks: every written seed (1e-12 d) and the deck's float strings (InitialStep,
    MaxStep, MinStep as the host writes them), the dump retry, the rung, the step count and every accepted step (1e-06 relative)."""
    why = []
    mc = list(model["chunks"])
    if len(booked) != len(mc):
        why.append(f"{len(booked)} booked chunks against {len(mc)} modelled")
    for c, b in zip(mc, booked):
        kk = c["chunk"]
        if c["stall"]:
            why.append(f"chunk {kk}: the model stalls")
            continue
        if abs(float(b["seed"]) - c["seed"]) > SEED_TOL_D:
            why.append(f"chunk {kk}: seed {b['seed']!r} against {c['seed']!r}")
        if b.get("m") != c["m"] or b.get("rung") != c["rung"]:
            why.append(f"chunk {kk}: rung / dump retry {b.get('rung')}/{b.get('m')} against {c['rung']}/{c['m']}")
        if (b.get("seed_str") != repr(c["seed"]) or b.get("cap_str") != repr(c["cap"]) or b.get("min_str") != repr(ph.rnd(c["seed"] * 1e-3))):
            why.append(f"chunk {kk}: the deck's floats {b.get('seed_str')}, {b.get('cap_str')}, {b.get('min_str')}")
        st = [float(v) for v in b.get("steps") or []]
        if len(st) != c["n"]:
            why.append(f"chunk {kk}: {len(st)} steps against {c['n']}")
        elif any(abs(a_ - b_) > REL_EQ * max(abs(a_), abs(b_)) for a_, b_ in zip(st, c["steps"])):
            why.append(f"chunk {kk}: an accepted step differs beyond 1e-06 relative")
    return dict(pass_=not why, why=why, chunks=len(booked))


def durations(wd):
    """The chunk lengths of a coupled run directory's ledger (read only)."""
    _z, rows = q._ledger_rows(wd)
    return [float(r_["dt"]) for r_ in rows]


def booked_chain(wd):
    """Each booked chunk of a coupled run directory (read only): its name, written seed, rung, dump retry, printed steps and the deck's float
    strings."""
    _z, rows = q._ledger_rows(wd)
    out = []
    for kk, r_ in enumerate(rows):
        nm = r_["name"]
        db = pf_logs.read_pfidb(os.path.join(wd, f"{nm}.pfidb"))
        a_, m_ = x.retry_of(nm)
        out.append(dict(chunk=kk, name=nm, seed=float(db["TimeStep.InitialStep"]), rung=a_, m=m_, seed_str=db["TimeStep.InitialStep"],
                        cap_str=db["TimeStep.MaxStep"], min_str=db["TimeStep.MinStep"],
                        steps=[float(b) for _a, b in q.log_rows(os.path.join(wd, f"{nm}.out.log"))]))
    return out


# ==== §2.1, §13-8: the cells (pure) =====================================================================================================
def label(chunk, twin, frac, units_):
    return f"c{chunk}_{twin}_f{frac}_s{units_}"


def _cell(chunk, twin, frac, units_, group, control=None):
    cu = CAP_UNITS[chunk][frac]
    return dict(key=(chunk, twin, frac, units_), label=label(chunk, twin, frac, units_), chunk=chunk, twin=twin, frac=frac, units=units_,
                cap_units=cu, seed=ph.rnd(units_ * ph.BASE), cap=ph.rnd(cu * ph.BASE), group=group, control=control)


def cells():
    """The 104 cells in §13-8's launch order: the four controls; then chunk 73: its decision cells (the base unit, the cap and each rule's
    seed), its references (the base unit at /128, /256, /512 and the cap start at /512), the rest of its curves; then chunk 74 likewise.
    H32' before H16' in each group, /32 before /64, the seeds ascending. A cell already listed is not repeated."""
    out, seen = [], set()

    def add(c):
        if c["key"] not in seen:
            seen.add(c["key"])
            out.append(c)
    for lab, (ch, tw, fr, s) in CONTROLS.items():
        add(_cell(ch, tw, fr, s, "control", lab))
    for ch in CHUNKS:
        for tw in TWINS:
            for fr in FRACS:
                for s in DECISION[(ch, fr)]:
                    add(_cell(ch, tw, fr, s, "decision"))
        for tw in TWINS:
            for fr, s in ((128, 1), (256, 1), (512, 1), (512, CAP_UNITS[ch][512])):
                add(_cell(ch, tw, fr, s, "reference"))
        for tw in TWINS:
            for fr in FRACS:
                for s in CURVES[(ch, fr)]:
                    add(_cell(ch, tw, fr, s, "curve"))
    return out


def _key(r_):
    k_ = (r_ or {}).get("key")
    return None if k_ is None else tuple(k_)


def cell_check(recs):
    """§4.2 (1): the records against the 104 registered cells: each key registered, recorded once, its label, seed, cap and control
    consistent. A duplicated, mislabelled or unregistered record is not read."""
    exp = {c["key"]: c for c in cells()}
    count = {}
    for r_ in recs or []:
        count[_key(r_)] = count.get(_key(r_), 0) + 1
    by, why = {}, []
    for r_ in recs or []:
        kk = _key(r_)
        c = exp.get(kk)
        if c is None:
            why.append(f"{kk}: not one of the 104 registered cells")
            continue
        if count[kk] > 1:
            continue
        bad = [f for f in ("label", "chunk", "twin", "frac", "units", "seed", "cap", "control") if r_.get(f) != c[f]]
        if bad:
            why.append(f"{c['label']}: mislabelled ({bad})")
            continue
        by[kk] = r_
    why += [f"{exp[kk]['label']}: recorded {n} times" for kk, n in count.items() if n > 1 and kk in exp]
    why += [f"{c['label']}: missing" for kk, c in exp.items() if count.get(kk, 0) == 0]
    return dict(by_key=by, why=why)


# ==== §4.1: the construction and the gates =======================================================================================================
def input_names(db):
    return x.input_names(db)


def cell_deck(D, cell):
    """§3 X: the twin's booked chunk deck through replay_db(D, 1, 1)[0], with exactly InitialStep and MaxStep set to the cell's floats as
    the host writes them (repr); the identity controls change no step key."""
    new = dict(q.replay_db(D, 1.0, 1.0)[0])
    if cell.get("control") is None:
        new["TimeStep.InitialStep"] = repr(float(cell["seed"]))
        new["TimeStep.MaxStep"] = repr(float(cell["cap"]))
    return new


def stage_cell(cell, src, d):
    """A fresh cell directory: the deck (cell_deck of the twin's booked chunk deck) written with write_db, and the eight inputs (and their
    .dist) from the twin's own run directory; nothing else."""
    if os.path.exists(d):
        raise FileExistsError(f"{d} exists: a cell directory is fresh")
    name, sd = NAMES[cell["chunk"]], src[cell["twin"]]
    D = pf_logs.read_pfidb(os.path.join(sd, f"{name}.pfidb"))
    new = cell_deck(D, cell)
    names = input_names(D)
    missing = [os.path.join(sd, f + suf) for f in names for suf in ("", ".dist") if not os.path.isfile(os.path.join(sd, f + suf))]
    if missing:
        raise FileNotFoundError(f"{cell['label']}: inputs missing: {missing}")
    os.makedirs(d)
    staged = []
    for f in names:
        for suf in ("", ".dist"):
            shutil.copy2(os.path.join(sd, f + suf), os.path.join(d, f + suf))
            staged.append(f + suf)
    q.write_db(os.path.join(d, f"{name}.pfidb"), new)
    return dict(db=new, staged=staged)


def deck_gate(rep, D, cell):
    """§4.1: the cell's deck equals cell_deck(D) as a key set; InitialStep and MaxStep are the registered floats (a control's booked deck
    must carry them); MinStep and ResidualTol unchanged; the deck names exactly the eight inputs."""
    rep, D = dict(rep or {}), dict(D or {})
    try:
        exp = cell_deck(D, cell)
    except (KeyError, ValueError, TypeError) as err:
        return dict(pass_=False, why=[f"replay_db: {err!r}"])
    why = []
    if rep != exp:
        why.append(f"the deck differs from the registered construction in {sorted(kk for kk in set(rep) | set(exp) if rep.get(kk) != exp.get(kk))[:10]}")
    if rep.get("TimeStep.InitialStep") != repr(float(cell["seed"])):
        why.append(f"InitialStep {rep.get('TimeStep.InitialStep')!r} is not the registered seed {repr(float(cell['seed']))}")
    if rep.get("TimeStep.MaxStep") != repr(float(cell["cap"])):
        why.append(f"MaxStep {rep.get('TimeStep.MaxStep')!r} is not the registered cap {repr(float(cell['cap']))}")
    if rep.get("TimeStep.MinStep") != D.get("TimeStep.MinStep") or rep.get(TOLK) != D.get(TOLK):
        why.append("MinStep or ResidualTol changed")
    if rep.get(START_KEY) is None or rep.get(SOURCE_KEY) is None or sorted(q.staged_inputs(rep)) != input_names(rep):
        why.append(f"the deck names {sorted(q.staged_inputs(rep))}, not the eight inputs")
    return dict(pass_=not why, why=why)


def references(src):
    """§4.1: each twin's archived sha256 for every input (and .dist) its chunk-73 and chunk-74 decks name."""
    out = {}
    for tw in TWINS:
        out[tw] = {}
        for ch in CHUNKS:
            db = pf_logs.read_pfidb(os.path.join(src[tw], f"{NAMES[ch]}.pfidb"))
            for f in input_names(db):
                for suf in ("", ".dist"):
                    p = os.path.join(src[tw], f + suf)
                    out[tw][f + suf] = _sha(p) if os.path.isfile(p) else None
    return out


def input_gate(cell, d, refs):
    """§4.1 before the launch: the staged files are exactly the deck and the eight inputs with their .dist; each input's sha256 equals the
    twin's archived file; the six fixed inputs equal both twins' files."""
    name = NAMES[cell["chunk"]]
    try:
        db = pf_logs.read_pfidb(os.path.join(d, f"{name}.pfidb"))
        start, source = db[START_KEY], db[SOURCE_KEY]
    except (OSError, ValueError, KeyError, IndexError) as err:
        return dict(pass_=False, why=[f"the deck is not read: {err!r}"], manifest=None)
    names = input_names(db)
    why = []
    if sorted(q.staged_inputs(db)) != names:
        why.append(f"the deck names {sorted(q.staged_inputs(db))}")
    expect = {f"{name}.pfidb"} | {f + suf for f in names for suf in ("", ".dist")}
    listing = set(os.listdir(d))
    if listing != expect:
        why.append(f"the staged files: extra {sorted(listing - expect)}, missing {sorted(expect - listing)}")
    man = {}
    for f in names:
        role, tws = ("start", [cell["twin"]]) if f == start else (("source", [cell["twin"]]) if f == source else ("fixed", list(TWINS)))
        for suf in ("", ".dist"):
            fn = f + suf
            p = os.path.join(d, fn)
            sha = _sha(p) if os.path.isfile(p) else None
            ref = [((refs or {}).get(tw) or {}).get(fn) for tw in tws]
            man[fn] = dict(role=role, sha256=sha, twins=tws)
            if sha is None or any(r_ != sha for r_ in ref):
                why.append(f"{fn} ({role}): not the sha256 of {'/'.join(tws)}")
    return dict(pass_=not why, why=why, manifest=man)


def cell_gates(c, src, d, refs):
    D = pf_logs.read_pfidb(os.path.join(src[c["twin"]], f"{NAMES[c['chunk']]}.pfidb"))
    rep = pf_logs.read_pfidb(os.path.join(d, f"{NAMES[c['chunk']]}.pfidb"))
    return deck_gate(rep, D, c), input_gate(c, d, refs)


def post_gate(d, name, fields, mm, s_array, g, reg):
    """§4.2 (4), (5), (6), (8): W4b-2x's post-run gate (press.00000 exactly the twin's start array, the shapes, the row quantities, the
    source reconciliation, the clock reaching the stop time, the dumps 0..N)."""
    return x.post_gate(d, name, fields, mm, s_array, g, reg)


# ==== §13-7: the meter ===================================================================================================================
class NoLedger:
    """§4.3, §13-7: the ledger an ungated cell's meter receives. Any access raises: no coupled-ledger gate applies to these cells."""

    def _no(self, *_a, **_kw):
        raise RuntimeError("no coupled-ledger gate applies to this cell (§4.3, §13-7): the ledger is not read")

    __getitem__ = __iter__ = __len__ = __contains__ = _no


def meter_cell(d, cell, src, ledgers, g, reg):
    """§13-7: W4b-2k's meter with gates=True, booked=True on the four controls, against the twin's archive, its full ledger and the
    chunk's own index; every other cell gates=False, booked=False and a ledger that raises on access."""
    name = NAMES[cell["chunk"]]
    if cell.get("control"):
        return k._meter_chunk(d, name, g, reg, src[cell["twin"]], ledgers[cell["twin"]], int(cell["chunk"]), True, True)
    return k._meter_chunk(d, name, g, reg, src[cell["twin"]], NoLedger(), None, False, False)


def trajectory(d, name, g, reg, n):
    """§5.2: after every accepted step (frame 0 the start), the sump pond Σ R_pond and R's water Σ R_storage + Σ R_pond (L), from the per-step
    dumps as the meter's end quantities; the drying record (W4b-2x's); the lowest sump top pressure at the end (m)."""
    b = os.path.join(d, f"{name}.out")
    pond, water, rows, P = [], [], [], None
    for s_ in range(int(n) + 1):
        P = q._pfb(f"{b}.press.{s_:05d}.pfb")
        e = q._end_quantities(g, reg, P, q._pfb(f"{b}.satur.{s_:05d}.pfb"))
        rp = np.asarray(e["R_pond"], float)
        pond.append(litres(rp.sum()))
        water.append(litres(float(np.sum(e["R_storage"])) + float(rp.sum())))
        rows.append([litres(v) for v in rp])
    top = reg["top"]
    ptop = None if P is None else float(min(P[top, j_, i_] for j_, i_ in reg["tops"]))
    return dict(pond_L=pond, water_L=water, drying=x.drying(rows), p_top_min_sump=ptop)


def _cell_fields(fields):
    rec = x._cell_fields(fields)
    end = (fields or {}).get("end") or {}
    rp, rs = end.get("R_pond"), end.get("R_storage")
    tot = None if rp is None or rs is None else float(np.sum(rs)) + float(np.sum(rp))
    rec["water_L"] = litres(tot) if tot is not None and np.isfinite(tot) else None
    for f in ("logs", "stalled"):
        if f in (fields or {}):
            rec[f] = fields[f]
    return rec


def _deck_of(d, name):
    return pf_logs.read_pfidb(os.path.join(d, f"{name}.pfidb"))


# ==== X: the loop (§8, §13-8, §13-12) ===================================================================================================
def launcher_facts(name):
    return x.launcher_facts(name)


def exe_check(facts, ref):
    """§13-12: the launcher's run script and the parflow binary have W4b-2x's X record's sha256."""
    e = (facts or {}).get("exe") or {}
    why = [kk for kk in ("run_sha256", "parflow_sha256") if not e.get(kk) or e.get(kk) != (ref or {}).get(kk)]
    return dict(pass_=not why, why=why, ref=dict(ref or {}))


def _head():
    return h._git("rev-parse", "HEAD").strip()


def _now():
    return time.strftime("%Y-%m-%dT%H:%M:%S")


def x_run(out, cells_, src, ledgers, g, reg, refs, s_arrays, exe_ref, deadline, clock=None, deviation=None, log=print):
    """§8, §13-8: the cells in order under one launch deadline. Each is staged and gated before its launch (a failed gate: not launched,
    'incomplete (D)'); the clock is read before the power read, again just before the launch (after the power, provenance and executable
    reads), and after each meter; the power before and after each launch; the executable checked against W4b-2x's. No cell launches after
    the deadline, a battery reading without a deviation, a mismatched executable, or a child capped by the deadline; every cell keeps a
    record and its reason."""
    clock = clock or _clock
    recs = []
    info = dict(deadline=float(deadline), deadline_hit=False, power_stop=False, exe_stop=False, errors=[], n_launched=0)
    stop = None
    t0 = time.perf_counter()
    for c in cells_:
        name = NAMES[c["chunk"]]
        d = os.path.join(out, "X", c["label"])
        rec = dict(c, name=name, dir=d, launched=False)
        recs.append(rec)
        if stop is not None:
            rec["why"] = f"not launched ({stop})"
            continue
        try:
            stage_cell(c, src, d)
            rec["deck_gate"], rec["input_gate"] = cell_gates(c, src, d, refs)
        except Exception as err:                                   # noqa: BLE001 -- recorded; the next cell is tried
            rec["why"] = f"staging: {err!r}"
            info["errors"].append(f"{c['label']} staging: {err!r}")
            continue
        if not ((rec["deck_gate"] or {}).get("pass_") and (rec["input_gate"] or {}).get("pass_")):
            rec["why"] = "incomplete (D)"
            log(f"    {c['label']}: not launched, incomplete (D): {(rec['deck_gate'].get('why') or []) + (rec['input_gate'].get('why') or [])}")
            continue
        rem = float(deadline) - float(clock())
        if rem <= 0.0:
            rec["why"] = "not launched (deadline)"
            info["deadline_hit"], stop = True, "deadline"
            continue
        pw = power()
        if pw.get("source") != "AC" and not deviation:
            rec["why"], rec["launch"] = "not launched (power: not on AC and no §12 deviation)", dict(power_before=pw)
            info["power_stop"], stop = True, "power"
            continue
        facts, head = launcher_facts(name), _head()
        chk = exe_check(facts, exe_ref)
        if not chk["pass_"]:
            rec["why"], rec["launch"] = f"not launched (executable: {chk['why']} differ from W4b-2x's)", dict(facts, power_before=pw, exe_check=chk)
            info["exe_stop"], stop = True, "executable"
            continue
        rem = float(deadline) - float(clock())                     # read again after the power, provenance and executable reads
        if rem <= 0.0:
            rec["why"], rec["launch"] = "not launched (deadline)", dict(power_before=dict(pw, deviation=deviation))
            info["deadline_hit"], stop = True, "deadline"
            continue
        limit = min(CHILD_CAP_S, rem)
        launch = dict(facts, power_before=dict(pw, deviation=deviation), git_head=head, exe_check=chk, started_at=_now(), limit_s=limit,
                      deadline_left_s=rem, before_deadline=bool(rem > 0.0))
        rec.update(launched=True, launch=launch)
        info["n_launched"] += 1
        t1 = time.perf_counter()
        try:
            rr = k.run_replay_bounded(d, name, limit)
        except Exception as err:                                   # noqa: BLE001 -- recorded; the next cell is tried
            launch.update(power_after=power(), ended_at=_now(), duration_s=time.perf_counter() - t1)
            rec["why"] = f"launch: {err!r}"
            info["errors"].append(f"{c['label']} launch: {err!r}")
            continue
        launch.update(power_after=power(), ended_at=_now(), duration_s=time.perf_counter() - t1)
        rec.update(rc=rr.get("rc"), capped=rr.get("capped"), run_complete=rr.get("complete"), wall_s=rr.get("wall_s"), limit_s=limit)
        if not rr.get("complete"):
            at_deadline = bool(rr.get("capped") and limit < CHILD_CAP_S)
            rec["why"] = "deadline" if at_deadline else "not complete"
            log(f"    {c['label']}: not complete (rc {rr.get('rc')}, capped {rr.get('capped')})")
            if at_deadline:
                info["deadline_hit"], stop = True, "deadline"
            continue
        try:
            fields, mm = meter_cell(d, c, src, ledgers, g, reg)
            rec.update(_cell_fields(fields))
            rec["post"] = post_gate(d, name, fields, mm, (s_arrays or {}).get((c["twin"], c["chunk"])), g, reg)
            tr = trajectory(d, name, g, reg, int(mm["n"]))
            rec["traj"] = dict(t=[0.0] + [float(v) for v in mm["t"]], pond_L=tr["pond_L"], water_L=tr["water_L"])
            rec.update(drying=tr["drying"], p_top_min_sump=tr["p_top_min_sump"], startup=wm.startup(rec.get("rows") or [], _deck_of(d, name)))
            rec["meter_error"] = None
        except Exception as err:                                   # noqa: BLE001 -- recorded; the cell is incomplete
            rec["meter_error"] = repr(err)
            rec["why"] = f"meter: {err!r}"
            info["errors"].append(f"{c['label']} meter: {err!r}")
        log(f"    {c['label']}: pond {rec.get('pond_L')} L, R water {rec.get('water_L')} L, {rec.get('steps')} steps, norms "
            f"{(rec.get('norms') or {}).get('state')}, post {(rec.get('post') or {}).get('pass_')}, meter error {rec.get('meter_error')}, "
            f"{float(rr.get('wall_s') or 0.0):.1f} s")
        over = float(clock()) - float(deadline)
        if over > 0.0:
            rec["over_deadline_s"] = over
            info["deadline_hit"], stop = True, "deadline"
    info["wall_s"] = time.perf_counter() - t0
    return recs, info


# ==== §4.2, §4.3, §13-7: completeness, identity and the premise (pure) ========================================================================
def _finite(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and bool(np.isfinite(v))


def _finite_list(v, n):
    return isinstance(v, (list, tuple)) and len(v) == n and all(_finite(y) for y in v)


def cell_complete(rec):
    """§4.2's predicates 2-9 on one cell's record (predicate 1, the registered key, is cell_check's): (ok, why)."""
    r_ = rec or {}
    p = r_.get("post") or {}
    why = []
    if not ((r_.get("deck_gate") or {}).get("pass_") is True and (r_.get("input_gate") or {}).get("pass_") is True):
        why.append("2: the manifest, hash or deck gate")
    if not (r_.get("rc") == 0 and r_.get("capped") is False and r_.get("run_complete") is True):
        why.append("3: the child (return code, cap, stop time)")
    if not (p.get("clock_ok") is True and p.get("dumps_ok") is True):
        why.append("4: the clock or the dumps")
    if not (p.get("start_equal") is True and p.get("shapes_ok") is True):
        why.append("5: press.00000 or the array shapes")
    if "meter_error" not in r_ or r_["meter_error"] is not None or p.get("source_ok") is not True:
        why.append(f"6: the meter ({r_.get('meter_error', 'not run')}) or the source reconciliation")
    if (r_.get("norms") or {}).get("state") != "pass":
        why.append(f"7: the norm gate ({(r_.get('norms') or {}).get('state')})")
    if not (_finite(r_.get("pond_L")) and _finite(r_.get("water_L")) and _finite(r_.get("storage_L")) and p.get("rows_ok") is True
            and _finite_list(r_.get("pond_rows_end_L"), NROW) and _finite_list(r_.get("storage_rows_end_L"), NROW)):
        why.append("8: the end sump pond, R's 19 rows or the domain storage")
    if not (r_.get("launched") is True and (r_.get("launch") or {}).get("before_deadline") is True):
        why.append("9: launched before the deadline")
    return (not why), why


def control_identity(deck, inputs, steps, P, Pb, I1, I2, ref_pond=None):
    """§4.3: a control against its twin's booked chunk: the deck and the inputs (the gates), the step table (the meter's tables_equal), the
    end pressure equal to the archive's dump exactly, M-I1 and M-I2; I73-32 also its end pond against W4b-2x's C32 S32F32I32 (1e-9 L)."""
    b = lambda v: None if v is None else bool(v)
    cl = dict(deck=b(deck), inputs=b(inputs), steps=b(steps))
    cl["end_pressure"] = (None if P is None or Pb is None else
                          bool(np.shape(P) == np.shape(Pb) and np.array_equal(np.asarray(P, float), np.asarray(Pb, float))))
    cl["M-I1"] = None if I1 is None else bool(I1.get("pass_"))
    cl["M-I2"] = None if I2 is None else bool(I2.get("pass_"))
    if ref_pond is not None:
        a, c = ref_pond
        cl["w4b2x_pond"] = None if a is None or c is None else bool(abs(float(a) - float(c)) <= ID_TOL_L)
    return dict(clauses=cl, pass_=k._all(cl))


def clock_check(rec, stop):
    """§4.3, §13-7: a cell's accepted steps against stage A's clock for its seed, cap and stop (the printed values, 1e-06 relative). A cell
    with a failed solve is 'failed solve' (not compared); a cell without a step table is 'unread'."""
    rows = (rec or {}).get("rows")
    if rows is None:
        return dict(state="unread")
    if any(int(v) > 0 for v in (rec.get("failures") or [])):
        return dict(state="failed solve", failures=[int(v) for v in rec["failures"]])
    seed, cap = float(rec["seed"]), float(rec["cap"])
    ck = clock(seed, cap, float(stop), min_step=ph.rnd(seed * 1e-3))
    model = [(_pr(t), _pr(dt)) for t, dt in zip(ck["t"], ck["dt"])]
    got = [(float(a), float(c)) for a, c in rows]
    if len(got) != len(model):
        return dict(state="differs", n=len(got), n_model=len(model))
    bad = [n for n, (g_, m_) in enumerate(zip(got, model)) if any(abs(a - c) > REL_EQ * max(abs(a), abs(c)) for a, c in zip(g_, m_))]
    return dict(state=("differs" if bad else "equal"), n=len(got), first_diff=(bad[0] if bad else None))


def equivalent(rec_a, Pa, rec_b, Pb):
    """§4.3: two cells with the same first step give the same step table and the same end pressure exactly."""
    ra, rb = (rec_a or {}).get("rows"), (rec_b or {}).get("rows")
    if ra is None or rb is None or Pa is None or Pb is None:
        return None
    return bool([list(v) for v in ra] == [list(v) for v in rb] and np.shape(Pa) == np.shape(Pb)
                and np.array_equal(np.asarray(Pa, float), np.asarray(Pb, float)))


def premise(clocks, pairs):
    """§13-7: the premise holds (True) when every complete cell's clock is read and equals stage A's (a failed solve keeps the premise and
    sets 'chain conditional') and every required equivalence pair is read and identical. An explicit difference refutes it (False). Review
    2026-11-09 §6: an unread clock or pair, or no clock at all, leaves it unestablished (None), not holding."""
    clocks, pairs = clocks or {}, pairs or {}
    st = lambda v: (v or {}).get("state")
    differs = sorted(kk for kk, v in clocks.items() if st(v) == "differs")
    failed = sorted(kk for kk, v in clocks.items() if st(v) == "failed solve")
    unread = sorted(kk for kk, v in clocks.items() if st(v) not in ("equal", "differs", "failed solve"))
    bad = sorted(kk for kk, v in pairs.items() if v is False)
    p_unread = sorted(kk for kk, v in pairs.items() if v is not True and v is not False)
    holds = False if (differs or bad) else (None if (unread or p_unread or not clocks) else True)
    return dict(holds=holds, clock_differs=differs, failed_solve=failed, clock_unread=unread, pairs_differ=bad, pairs_unread=p_unread,
                chain_conditional=bool(failed))


def far_ok(f):
    return f is not None and np.shape(f) == FAR_SHAPE and bool(np.isfinite(np.asarray(f, float)).all())


def far_diff(a, b):
    """§13-3: the signed far-pressure differences b - a (m), their largest magnitude and where it is (segment, layer)."""
    if not (far_ok(a) and far_ok(b)):
        return None
    dd = np.asarray(b, float) - np.asarray(a, float)
    am = np.unravel_index(int(np.abs(dd).argmax()), dd.shape)
    return dict(signed_m=[[float(v) for v in row] for row in dd], max_abs_m=float(np.abs(dd).max()), argmax=[int(v) for v in am])


# ==== §5.3, §13-5: the derived quantities (pure) ================================================================================================
def derived(y, chunk):
    """One chunk and twin's quantities from y = {(frac, seed units): value}: per screen cap the sampled curve (complete, E, M, whether y is
    non-increasing in the seed); each rule's offset eps_R(h) = y(h, s_R) - y(h, 1), Phi_R = eps_R(/64) - eps_R(/32), the halving change
    Delta_R; the cap-only changes at the common seeds; the base-unit sequence /32 ... /512 and its changes; the reference y(/512, 1), its
    spread u and readability (u <= theta / 3); C_R(h) and the ordering check when the reference is readable. A missing value is unread."""
    yy = {}
    for kk, v in (y or {}).items():
        yy[(int(kk[0]), int(kk[1]))] = None if v is None or not _finite(float(v)) else float(v)
    get = lambda fr, s: yy.get((fr, s))
    curves = {}
    for fr in FRACS:
        seeds = CURVES[(chunk, fr)]
        vals = [get(fr, s) for s in seeds]
        comp = all(v is not None for v in vals)
        base = get(fr, 1)
        curves[fr] = dict(seeds=list(seeds), y=vals, complete=comp, E=(max(vals) - min(vals)) if comp else None,
                          M=(max(abs(v - base) for v in vals)) if comp else None,
                          nonincreasing=(all(vals[n + 1] <= vals[n] for n in range(len(vals) - 1))) if comp else None)
    eps = {r_: {fr: _sub(get(fr, RULE_SEED[r_][(chunk, fr)]), get(fr, 1)) for fr in FRACS} for r_ in RULES}
    phi = {r_: _sub(eps[r_][64], eps[r_][32]) for r_ in RULES}
    delta = {r_: _sub(get(64, RULE_SEED[r_][(chunk, 64)]), get(32, RULE_SEED[r_][(chunk, 32)])) for r_ in RULES}
    common = sorted(set(CURVES[(chunk, 32)]) & set(CURVES[(chunk, 64)]))
    cap_only = {s: _sub(get(64, s), get(32, s)) for s in common}
    base_seq = [get(fr, 1) for fr in BASE_FRACS]
    yr, y256, y512c = get(512, 1), get(256, 1), get(512, CAP_UNITS[chunk][512])
    rc = all(v is not None for v in (yr, y256, y512c))
    u = max(abs(yr - y256), abs(y512c - yr)) if rc else None
    readable = bool(u <= THETA_L / 3.0) if rc else None
    C = {r_: {fr: (abs(get(fr, RULE_SEED[r_][(chunk, fr)]) - yr) - abs(get(fr, 1) - yr)
                   if readable and get(fr, RULE_SEED[r_][(chunk, fr)]) is not None and get(fr, 1) is not None else None) for fr in FRACS} for r_ in RULES}
    ordering = {fr: (bool(all(abs(get(fr, 1) - yr) <= abs(v - yr) for v in curves[fr]["y"])) if readable and curves[fr]["complete"] else None)
                for fr in FRACS}
    return dict(curves=curves, eps=eps, phi=phi, delta=delta, cap_only=cap_only, base_seq=base_seq,
                base_changes=[_sub(b, a) for a, b in zip(base_seq, base_seq[1:])],
                ref=dict(complete=rc, y_ref=yr, y256=y256, y512_cap=y512c, u=u, readable=readable), C=C, ordering=ordering)


def screen_one(d, rule):
    """§13-5: one twin's screen of `rule` at chunk 73: |eps(/32)|, |eps(/64)| and |Phi| all <= theta (inclusive); None when one is unread."""
    e = _k(d.get("eps"), rule) or {}
    vals = [_k(e, 32), _k(e, 64), _k(d.get("phi"), rule)]
    if any(v is None for v in vals):
        return None
    return bool(all(abs(float(v)) <= THETA_L for v in vals))


# ==== §13-6: the reading (pure) ================================================================================================================
def reading(adm, d73, ok, cost, chain_conditional=False):
    """§13-6: the state from stage A's admissibility, the chunk-73 screens of both twins, the completeness flags `ok` (A, decision, controls,
    premise) and the /32 and /64 booked steps `cost` {rule: (n32, n64)} of stage A's chains; R0's admissibility and screen, the reason, the
    named rule, the seed qualifier (rule-independent), the reference label and 'chain conditional' beside it."""
    adm = adm or {}
    out = dict(state=None, named=None, reason=None, R0_admissible=bool(adm.get("R0")), R0_screen=None, screens={}, qualifier=None, label=None,
               chain_conditional=bool(chain_conditional), why=[])
    why = [f"{kk}: not established" for kk in ("A", "decision", "controls", "premise") if (ok or {}).get(kk) is not True]
    if set(d73 or {}) != set(TWINS):
        why.append("both twins' chunk-73 quantities are needed")
    scr = {}
    if not why:
        for r_ in RULES:
            v = [screen_one(d73[tw], r_) for tw in TWINS]
            scr[r_] = None if any(s is None for s in v) else bool(all(v))
        if any(scr[r_] is None for r_ in RULES):
            why.append("a decision offset is unread")
    out["screens"] = scr
    if set(d73 or {}) == set(TWINS):                              # review 2026-11-09 §7: read whenever both twins' curves are, the state aside
        Ms = [_k(_k(d73[tw].get("curves"), fr) or {}, "M") for tw in TWINS for fr in FRACS]
        out["qualifier"] = None if any(v is None for v in Ms) else (QUAL_UNIFORM if all(float(v) <= THETA_L for v in Ms) else QUAL_PREDICTED)
        if any((d73[tw].get("ref") or {}).get("readable") is not True for tw in TWINS):
            out["label"] = "provisional (reference)"
        else:
            ords = [_k(d73[tw].get("ordering"), fr) for tw in TWINS for fr in FRACS]
            out["label"] = "provisional (ordering)" if any(v is False for v in ords) else ("unread" if any(v is None for v in ords) else None)
    if why:
        out.update(state="incomplete", why=why)
        return out
    out["R0_screen"] = scr["R0"]
    if adm.get("R0") and scr["R0"]:
        out.update(state="keep the rule", named="R0")
        return out
    cand = [r_ for r_ in RULES if r_ != "R0" and adm.get(r_) and scr[r_]]
    if not cand:
        out["state"] = "no admissible rule within θ"
        return out
    inf = float("inf")
    named = min(cand, key=lambda r_: (((cost or {}).get(r_) or (inf, inf))[1] or inf, ((cost or {}).get(r_) or (inf, inf))[0] or inf, RULES.index(r_)))
    reasons = (["R0 fails the screen"] if not scr["R0"] else []) + (["R0 not admissible"] if not adm.get("R0") else [])
    out.update(state="change the rule", named=named, reason="; ".join(reasons))
    return out


# ==== §7, §13-10: the predictions (pure) ========================================================================================================
ORDER = ["P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8", "P9", "P10", "P11"]
CLAIMS = dict(P1="B passes on its first reading",
              P2="A-I and A-II pass (against §13-1's corrected table)",
              P3="all four identity controls hold",
              P4="every complete cell's step table equals the F2 model's, with no failed solve (104 clauses)",
              P5="at chunk 73, both caps and twins, y is non-increasing in the seed over the sampled curve (ties allowed)",
              P6="at chunk 73, both twins: E(/32) in [0.030, 0.080] L and E(/64) in [0.010, 0.040] L",
              P7="at chunk 74, both twins: E(/32) and E(/64) of R's end water <= theta/4 (0.008 L)",
              P8="the state is 'change the rule', naming R3, R0 passing the screen, the qualifier 'at the rule's predicted seeds'",
              P9="at chunk 73 /32, both twins: eps_R2 < -theta",
              P10="at chunk 73, both twins: the base-unit sequence rises at every halving from /32 to /512",
              P11="the reference is readable at both chunks for both twins")


def _bool(v):
    return v if isinstance(v, bool) else None


def _num(v):
    """A finite number, or None (unread): review 2026-11-09 §7, a NaN or infinite value is missing evidence, not a miss."""
    return float(v) if _finite(v) else None


def score_predictions(B, A, EX):
    """Clause by clause (W4b-2k §9-6, W4b-2x §9-9): a miss if any clause is a readable miss, a hit if every clause is a readable hit, else not
    scoreable. Missing or invalid evidence makes a clause unread: a nonfinite value, a missing curve, an unread state, and (second review
    §4.2, §13-10) a failed or unread identity control. A clause at (chunk, twin) needs that twin's control at that chunk; P8's screen and
    qualifier clauses need both chunk-73 controls. P3 and P4 (the controls and the clocks themselves) need none."""
    C = {p: {} for p in ORDER}
    C["P1"]["B"] = _bool((B or {}).get("all_pass"))
    gs = (A or {}).get("gates") or {}
    for kk in ("A1", "A2"):
        C["P2"][kk] = _bool((gs.get(kk) or {}).get("pass_"))
    EX = EX or {}
    ids = EX.get("identity") or {}
    for lab in CONTROLS:
        cl = (ids.get(lab) or {}).get("clauses") or {}
        for c_ in ("deck", "inputs", "steps", "end_pressure", "M-I1", "M-I2") + (("w4b2x_pond",) if lab == ID_X[0] else ()):
            C["P3"][f"{lab} {c_}"] = _bool(cl.get(c_))
    ctrl = {(ch, tw): (ids.get(lab) or {}).get("pass_") is True for lab, (ch, tw, _fr, _s) in CONTROLS.items()}
    dep = lambda v, *keys: v if all(ctrl.get(kk) for kk in keys) else None      # second review §4.2: a clause needs its controls
    ce = EX.get("cells") or {}
    for c in cells():
        r_ = ce.get(c["label"]) or {}
        st = (r_.get("clock") or {}).get("state") if r_.get("complete") is True else None
        C["P4"][c["label"]] = True if st == "equal" else (False if st in ("differs", "failed solve") else None)
    der = EX.get("derived") or {}
    for tw in TWINS:
        d = der.get(f"73 {tw}") or {}
        cv = {fr: _k(d.get("curves"), fr) or {} for fr in FRACS}
        for fr in FRACS:
            C["P5"][f"73 {tw} /{fr}"] = dep(_bool(cv[fr].get("nonincreasing")), (73, tw))
        for fr, lo, hi in ((32, 0.030, 0.080), (64, 0.010, 0.040)):
            E = _num(cv[fr].get("E"))
            C["P6"][f"73 {tw} E(/{fr}) in [{lo}, {hi}]"] = dep(None if E is None else bool(lo <= E <= hi), (73, tw))
        d74 = der.get(f"74 {tw}") or {}
        for fr in FRACS:
            E = _num((_k(d74.get("curves"), fr) or {}).get("E"))
            C["P7"][f"74 {tw} E(/{fr}) <= 0.008"] = dep(None if E is None else bool(E <= THETA_L / 4.0), (74, tw))
        e = _num(_k(_k(d.get("eps"), "R2"), 32))
        C["P9"][f"73 {tw} eps_R2(/32) < -theta"] = dep(None if e is None else bool(e < -THETA_L), (73, tw))
        bs = d.get("base_seq")
        C["P10"][f"73 {tw}"] = dep(None if not isinstance(bs, list) or len(bs) != len(BASE_FRACS) or any(_num(v) is None for v in bs)
                                   else bool(all(b > a for a, b in zip(bs, bs[1:]))), (73, tw))
        for ch in CHUNKS:
            C["P11"][f"{ch} {tw}"] = dep(_bool(((der.get(f"{ch} {tw}") or {}).get("ref") or {}).get("readable")), (ch, tw))
    rd = EX.get("reading") or {}
    st = rd.get("state")
    read = st is not None and st != "incomplete"
    C["P8"]["state"] = (st == "change the rule") if read else None
    C["P8"]["named R3"] = (rd.get("named") == "R3") if read else None
    c73 = [(73, tw) for tw in TWINS]
    C["P8"]["R0 passes the screen"] = dep(_bool(rd.get("R0_screen")), *c73)
    qv = rd.get("qualifier")
    C["P8"]["qualifier"] = dep(None if qv is None else bool(qv == QUAL_PREDICTED), *c73)
    return {p: dict(claim=CLAIMS[p], hit=k._all(C[p]), clauses=C[p]) for p in ORDER}


# ==== §13-3: the far reader (the coupled run's own) ====================================================================================
class FarReader:
    """§13-3: the far-field pressures the coupler reads (`Coupler._far_psi` on `w4b_ladder.coupler_for`'s coupler with the twins'
    construction: the FO window, loam, the ring far field, elevation interpolation, the lumped contact), and the host's sump-column soil
    water (`column_storage` over the host's sump cells); the host's pressure or saturation set to the state read. `wd` holds the host's
    geometry inputs only."""

    def __init__(self, wd):
        import w4b_ladder as w
        import w4b2 as w2
        import w4b2c as c
        import w4b2v as v
        os.makedirs(wd, exist_ok=True)
        win = c._win("fo")
        psi, cfg, S_eff, kw = w2.v4_kw("loam", "dry", win["kind"], "L1")
        self.host = ph.ParFlowHost(cfg, wd, ic=("const", psi))
        ck = {f: kw[f] for f in ("mapping", "elevation", "profile", "contact", "submodel_dt_frac", "refine", "feedback", "capacity_law",
                                 "min_chunk_frac")}
        self.cpl, self.net, _info, _rain, _dd = w.coupler_for(cfg, win["kind"], S_eff, self.host, rain_schedule=c.SCHEDULE, extra_switches=c.EXTRA,
                                                              water_limited=True, correction_wall="capped", contact_override=v.RULE, **ck)
        self.sids = [s.sid for s in self.net.segments]

    def far(self, press):
        self.host.press = np.asarray(press, float)
        return np.array([np.asarray(self.cpl._far_psi(sid), float) for sid in self.sids])

    def sump_soil_L(self, satur):
        return litres(ph.column_storage(self.host.cfg, np.asarray(satur, float), self.host.sump))


def gate_A3(reader, src):
    """§13-3 A-III: from each twin's booked end states of chunks 73 and 74 the reader gives the archived Psi_in (iterate 0, attempt 0) of
    chunks 74 and 75 within 1e-12 m; and (§12-1 (a)) the sump-column soil water equals the ledger's `sump_soil` of chunks 73 and 74."""
    far, ss = {}, {}
    for tw in ("H16p", "H32p"):
        with open(os.path.join(src[tw], "iterates.json")) as fh:
            it = json.load(fh)
        _z, rows = q._ledger_rows(src[tw])
        for kk in (74, 75):
            name = rows[kk - 1]["name"]
            P, S, _O, _E = ph.read_frame(src[tw], name, 1)
            got = [r_ for r_ in it["records"] if r_.get("k") == kk and r_.get("attempt") == 0 and r_.get("it") == 0]
            model = reader.far(P)
            if len(got) != 1:
                far[f"{tw} {kk}"] = dict(pass_=False, why=f"{len(got)} archived records", name=name)
            else:
                arch = np.array([got[0]["Psi_in"][str(sid)] for sid in reader.sids], float)
                dd = float(np.abs(arch - model).max()) if arch.shape == model.shape else float("inf")
                far[f"{tw} {kk}"] = dict(pass_=bool(far_ok(model) and dd <= FAR_TOL_M), max_abs_m=dd, name=name)
            mod, led = reader.sump_soil_L(S), litres(rows[kk - 1]["sump_soil"])
            ss[f"{tw} {kk - 1}"] = dict(model_L=mod, ledger_L=led, diff_L=mod - led, pass_=bool(abs(mod - led) * LITRE <= SUMP_TOL_M3), name=name)
    return dict(pass_=bool(len(far) == 4 and all(v["pass_"] for v in far.values())), far=far, sump_soil=ss,
                sump_soil_pass=bool(len(ss) == 4 and all(v["pass_"] for v in ss.values())))


# ==== the stages =========================================================================================================================
def _save(out, key, rec):
    j._save(out, key, rec)


def _b_passed(out):
    B = fl._load_json(out, STAGE_JSON["B"])
    if B is None or not B.get("all_pass"):
        raise SystemExit("B has not passed: nothing runs (prereg §3)")
    return B


def power():
    return i.power()


def _power_gate(deviation, log):
    p = power()
    log(f"  power: {p['source']} ({p['text'].splitlines()[-1].strip() if p['text'] else ''})")
    if p["source"] != "AC" and not deviation:
        raise SystemExit("not on AC power: a launch on battery needs a W4b-2y §12 deviation first (--battery-deviation, §3)")
    return dict(p, deviation=deviation)


def provenance():
    p = h.provenance()
    p["run_path_status"] = [v for v in h._git("status", "--porcelain", "--", *RUN_PATH).splitlines() if v.strip()]
    p["driver_sha256"] = _sha(os.path.abspath(__file__))
    return p


def shared_changes():
    """F1, §3: the run path (this driver excepted) against the registration's inspection base 4fac9dd, committed and uncommitted."""
    own = lambda f: f.strip().endswith("parflow/cases/w4b2y.py")
    return dict(since_base=[f for f in h._git("diff", "--name-only", INSPECTION_BASE, "--", *RUN_PATH).splitlines() if f.strip() and not own(f)],
                uncommitted=[f for f in h._git("status", "--porcelain", "--", *RUN_PATH).splitlines() if f.strip() and not own(f)])


def _bound(R, prov, stage, what):
    """§13-7: a stage launches only the code B tested (and A modelled): git HEAD, the run path's status and (second review §5) the
    driver's sha256 equal that record's. The status alone does not tell two uncommitted versions of a file apart."""
    b = (R or {}).get("provenance") or {}
    if b.get("git_head") != prov.get("git_head") or list(b.get("run_path_status") or []) != list(prov.get("run_path_status") or []):
        raise SystemExit(f"{stage} refuses: git HEAD or the run path's status differs from {what}'s record (§13-7): {what} {b.get('git_head')} "
                         f"{b.get('run_path_status')}, now {prov.get('git_head')} {prov.get('run_path_status')}")
    if b.get("driver_sha256") != prov.get("driver_sha256"):
        raise SystemExit(f"{stage} refuses: the driver differs from {what}'s record (§13-7, second review §5): {what} "
                         f"{b.get('driver_sha256')}, now {prov.get('driver_sha256')}")


def input_binding(A):
    """Second review §5, §13-7: every archive file that A read (its `inputs`, keyed relative to SRC_K) still has A's sha256. An A without
    input hashes binds nothing, so it fails."""
    inputs = (A or {}).get("inputs") or {}
    changed, missing = [], []
    for kk, sha in sorted(inputs.items()):
        path = os.path.join(SRC_K, kk)
        if not os.path.exists(path):
            missing.append(kk)
        elif _sha(path) != sha:
            changed.append(kk)
    return dict(pass_=bool(inputs and not changed and not missing), n=len(inputs), changed=changed, missing=missing)


def stage_B(out, log=print, deviation=None):
    """§3: the six test files; the network and cases suites too if shared code changed."""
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
        counts = {v: sum(1 for y in cases.values() if y == v) for v in ("passed", "failed", "skipped")}
        return key, dict(returncode=p.returncode, counts=counts, failed=[v for v, y in cases.items() if y == "failed"], tail=p.stdout.splitlines()[-3:],
                         cases=(cases if key == "U" else None), wall_s=time.perf_counter() - t0)

    jobs = [("U", net_dir, list(TESTS))]
    if any(ch.values()):
        jobs += [("network", net_dir, ["tests"]), ("cases", HERE, ["."])]
    with cf.ThreadPoolExecutor(max_workers=len(jobs)) as ex:
        res = dict(f_.result() for f_ in [ex.submit(suite, *jb) for jb in jobs])
    for kk, v in res.items():
        log(f"  B {kk}: {v['counts']}; rc {v['returncode']}; {v['wall_s']:.0f} s")
    u = res["U"]
    rec = dict(prereg=PREREG, power=pw, power_end=power(), provenance=prov, shared_changes=ch, wall_s=time.perf_counter() - t0, results=res,
               u_pass=bool(u["returncode"] == 0 and u["counts"]["failed"] == 0 and u["counts"]["skipped"] == 0 and u["cases"]),
               all_pass=bool(all(v["returncode"] == 0 for v in res.values()) and u["counts"]["skipped"] == 0 and u["cases"]))
    _save(out, STAGE_JSON["B"], rec)
    log(f"  B: U pass {rec['u_pass']}; all pass {rec['all_pass']}; shared changes {ch}; {rec['wall_s']:.0f} s")
    if not rec["all_pass"]:
        raise SystemExit("B failed: nothing runs (prereg §3)")


def _strip(ch):
    """A chain for the record: every chunk's carry, seed, cap, first and last steps, last full step, steps, retries, rung and stall."""
    keep = ("chunk", "dt", "cap", "carry", "seed", "rung", "m", "n", "first", "last", "last_full", "stall")
    return dict(rule=ch["rule"], frac=ch["frac"], stall=ch["stall"],
                chunks=[dict({f: c.get(f) for f in keep}, retries=len(c["attempts"]) - 1, attempts=[dict(a) for a in c["attempts"]] if len(c["attempts"]) > 1 else None)
                        for c in ch["chunks"]])


def a_compute(log=print):
    """§3 A, §13-1-§13-3 (archive only, no ParFlow): the durations of both twins (F5) and the caps (F6); A-I; every rule's chain at /16,
    /32, /64, /128 and its summary; A-II; admissibility; A-III with the reader on a temporary host; the sha256 of every archive file read."""
    src = {tw: os.path.join(SRC_K, tw) for tw in ("H16p", "H32p")}
    dts = {tw: durations(src[tw]) for tw in src}
    inputs = {}
    for tw, wd in src.items():
        _z, rows = q._ledger_rows(wd)
        inputs[f"{tw}/coupled.npz"] = _sha(os.path.join(wd, "coupled.npz"))
        inputs[f"{tw}/iterates.json"] = _sha(os.path.join(wd, "iterates.json"))
        for r_ in rows:
            for suf in (".pfidb", ".out.log"):
                inputs[f"{tw}/{r_['name']}{suf}"] = _sha(os.path.join(wd, r_["name"] + suf))
    f5 = bool(dts["H16p"] == dts["H32p"] and len(dts["H32p"]) == q.N_K)
    caps = {f"{ch} /{fr}": dict(units=units(ph.rnd(dts["H32p"][ch] * (1.0 / fr))), registered=CAP_UNITS[ch][fr]) for ch in CHUNKS for fr in CAP_UNITS[ch]}
    caps_ok = all(v["units"] == v["registered"] for v in caps.values())
    A1 = {}
    for tw, fr in A1_TWINS:
        A1[tw] = gate_A1(chain(dts[tw], fr, "R0"), booked_chain(src[tw]))
        log(f"  A-I {tw} /{fr}: pass {A1[tw]['pass_']} {A1[tw]['why'][:3]}")
    chains, summ = {}, {}
    for r_ in RULES:
        for fr in CHAIN_FRACS:
            ch = chain(dts["H32p"], fr, r_)
            summ[(r_, fr)] = chain_summary(ch)
            chains[f"{r_} /{fr}"] = _strip(ch)
    A2 = gate_A2(summ)
    adm = admissible(summ)
    log(f"  A-II: pass {A2['pass_']} {A2['diffs'][:5]}; admissible {adm}")
    with tempfile.TemporaryDirectory() as td:
        A3 = gate_A3(FarReader(td), src)
    log(f"  A-III: far pass {A3['pass_']}; sump soil pass {A3['sump_soil_pass']}")
    gate1 = dict(pass_=bool(f5 and caps_ok and all(v["pass_"] for v in A1.values())), twins=A1, f5=f5, caps_ok=caps_ok)
    return dict(A1=gate1, A2=A2, A3=A3, caps=caps, durations=dts["H32p"], admissible=adm, chains=chains,
                summaries={f"{r_} /{fr}": dict(v, seeds={str(kk): s for kk, s in v["seeds"].items()}) for (r_, fr), v in summ.items()},
                inputs=inputs)


def stage_A(out, log=print):
    """§3 A: after B, bound to B's code; archive only; the JSON written once."""
    j._refuse(out, STAGE_JSON["A"])
    B = _b_passed(out)
    prov = provenance()
    _bound(B, prov, "A", "B")
    t0, started = time.perf_counter(), _now()                     # review 2026-11-09 §8: the start before the computation
    res = a_compute(log=log)
    gates = {kk: res[kk] for kk in ("A1", "A2", "A3")}
    rec = dict(prereg=PREREG, provenance=prov, gates=gates, started_at=started, ended_at=_now(),
               **{kk: v for kk, v in res.items() if kk not in gates}, wall_s=time.perf_counter() - t0)
    _save(out, STAGE_JSON["A"], rec)
    log(f"  A: A-I {gates['A1'].get('pass_')}, A-II {gates['A2'].get('pass_')}, A-III {gates['A3'].get('pass_')}; {rec['wall_s']:.1f} s")


def _geom():
    return k._geom()


def _sources():
    """Each twin's W4b-2k run directory (read only) and its ledger rows; the booked names of chunks 73 and 74 checked."""
    src, ledgers = {}, {}
    for tw in TWINS:
        wd = os.path.join(SRC_K, tw)
        _z, rows = q._ledger_rows(wd)
        for ch in CHUNKS:
            if rows[ch]["name"] != NAMES[ch]:
                raise RuntimeError(f"{tw}: chunk {ch} is {rows[ch]['name']}, not {NAMES[ch]}")
        src[tw], ledgers[tw] = wd, rows
    return src, ledgers


def _s_arrays(src):
    """The start arrays for press.00000 (§4.2 (5)): each twin's archived start file of each chunk."""
    out = {}
    for tw in TWINS:
        for ch in CHUNKS:
            db = pf_logs.read_pfidb(os.path.join(src[tw], f"{NAMES[ch]}.pfidb"))
            out[(tw, ch)] = q._pfb(os.path.join(src[tw], db[START_KEY]))
    return out


def exe_reference():
    """§13-12: the run script's and the parflow binary's sha256 in W4b-2x's X record (every launched cell the same)."""
    X2 = fl._load_json(SRC_X, x.STAGE_JSON["X"])
    exes = [((c.get("launch") or {}).get("exe") or {}) for c in (X2 or {}).get("cells") or [] if c.get("launched")]
    if not exes or any(e != exes[0] for e in exes):
        raise RuntimeError("W4b-2x's X record does not give one executable")
    return dict(exes[0])


def stage_X(out, log=print, deviation=None):
    """§3, §8, §13-8, §13-12: the 104 cells under one launch deadline, after B and A's A-I and A-II, bound to B's and A's code; the JSON
    written once in every case."""
    j._refuse(out, STAGE_JSON["X"])
    B = _b_passed(out)
    A = fl._load_json(out, STAGE_JSON["A"])
    if A is None:
        raise SystemExit("A has not run: X does not launch (prereg §3)")
    ga = A.get("gates") or {}
    if (ga.get("A1") or {}).get("pass_") is not True or (ga.get("A2") or {}).get("pass_") is not True:
        raise SystemExit("A-I or A-II has not passed: X does not launch; the difference is diagnosed and logged in §12 first (§3, §13-1)")
    prov = provenance()
    _bound(B, prov, "X", "B")
    _bound(A, prov, "X", "A")
    ib = input_binding(A)
    if not ib["pass_"]:
        raise SystemExit(f"X refuses: A's archive inputs are not bound (§13-7, second review §5): {ib['n']} recorded, changed "
                         f"{ib['changed'][:5]}, missing {ib['missing'][:5]}")
    pw = _power_gate(deviation, log)
    t0 = time.perf_counter()
    deadline = _clock() + X_DEADLINE_S
    rec = dict(prereg=PREREG, power=pw, provenance=prov, input_binding=ib, deadline_s=X_DEADLINE_S, started_at=_now(),
               note="process durations (perf_counter) and calendar times apart; the cells in one process in §13-8's order; the deadline limits launches")
    recs, info = [], dict(deadline_hit=False, errors=[])
    try:
        src, ledgers = _sources()
        refs = references(src)
        g, reg = _geom()
        s_arr = _s_arrays(src)
        exe_ref = exe_reference()
        rec.update(src=src, refs=refs, exe_ref=exe_ref)
        recs, info = x_run(out, cells(), src, ledgers, g, reg, refs, s_arr, exe_ref, deadline, clock=_clock, deviation=deviation, log=log)
    except Exception as err:                                       # noqa: BLE001 -- recorded; the JSON is written
        info = dict(info, error=repr(err))
    rec.update(cells=recs, info=info, deadline_expired=bool(_clock() > deadline), power_end=power(), ended_at=_now(), wall_s=time.perf_counter() - t0)
    _save(out, STAGE_JSON["X"], rec)
    n_ok = sum(1 for r_ in recs if cell_complete(r_)[0])
    log(f"  X: {n_ok} of {len(recs)} cells complete; launched {info.get('n_launched')}; deadline hit {info.get('deadline_hit')}; "
        f"errors {info.get('errors') or info.get('error')}; {rec['wall_s']:.0f} s")


def _end_state(r_):
    """A complete cell's end pressure and saturation: its final dump N (N accepted steps)."""
    n = len(r_.get("rows") or [])
    b = os.path.join(r_["dir"], f"{r_['name']}.out")
    return q._pfb(f"{b}.press.{n:05d}.pfb"), q._pfb(f"{b}.satur.{n:05d}.pfb")


def _reported(r_):
    """§5.2: one cell's reported quantities from its X record."""
    su = r_.get("startup") or {}
    nm = r_.get("norms") or {}
    rows = r_.get("rows") or []
    return dict(seed_d=su.get("seed_d"), max_step_d=su.get("max_step_d"), first_step_d=(float(rows[0][1]) if rows else None),
                last_step_d=(float(rows[-1][1]) if rows else None), steps=r_.get("steps"), failures=r_.get("failures"), wall_s=r_.get("wall_s"),
                pond_L=r_.get("pond_L"), water_L=r_.get("water_L"), pond_rows_end_L=r_.get("pond_rows_end_L"), storage_rows_end_L=r_.get("storage_rows_end_L"),
                pond_domain_L=r_.get("pond_domain_L"), storage_L=r_.get("storage_L"),
                resid_ss_meter_L=(litres(r_["resid_ss_meter"]) if r_.get("resid_ss_meter") is not None else None),
                c_R_L=(litres(r_["c_R"]) if r_.get("c_R") is not None else None),
                norms=dict(state=nm.get("state"), max_rel_l2=nm.get("max_rel_l2"), max_inf_over_tol=nm.get("max_inf_over_tol"), n_fail_blocks=nm.get("n_fail_blocks")),
                tables_equal_descriptive=r_.get("tables_equal"), drying=r_.get("drying"), p_top_min_sump=r_.get("p_top_min_sump"), x_why=r_.get("why"))


def _w4b2x_cell(X2, cap, lab):
    got = [c for c in (X2 or {}).get("cells") or [] if c.get("cap") == cap and c.get("label") == lab]
    return got[0] if len(got) == 1 else None


def ex_compute(X, A):
    """§4-§6, §13-3-§13-7: the readings from X's archive (and the W4b-2k twins' and W4b-2x's records for the identity and the equivalence)
    and A's record, as one dict; nothing is launched or written."""
    t0 = time.perf_counter()
    recs = X.get("cells") or []
    chk = cell_check(recs)
    by = chk["by_key"]
    comp = {kk: cell_complete(r_) for kk, r_ in by.items()}
    ok_ = lambda kk: kk in by and comp[kk][0]
    cache = {}

    def end(kk):
        if kk not in cache:
            try:
                cache[kk] = _end_state(by[kk])
            except Exception as err:                               # noqa: BLE001 -- recorded; the quantity is unread
                cache[kk] = err
        return None if isinstance(cache[kk], Exception) else cache[kk]
    src = {tw: os.path.join(SRC_K, tw) for tw in TWINS}
    X2 = fl._load_json(SRC_X, x.STAGE_JSON["X"])
    # the identity controls (§4.3)
    idents = {}
    for lab, kk in CONTROLS.items():
        if not ok_(kk):
            idents[lab] = dict(clauses={}, pass_=None, read=False, why=(comp[kk][1] if kk in comp else ["not read"]))
            continue
        r_ = by[kk]
        Pb = None
        try:
            Pb = q._pfb(os.path.join(src[kk[1]], f"{NAMES[kk[0]]}.out.press.00001.pfb"))
        except Exception:                                          # noqa: BLE001 -- the clause is unread
            Pb = None
        e = end(kk)
        refp = None
        if lab == ID_X[0]:
            wx = _w4b2x_cell(X2, *ID_X[1])
            refp = (r_.get("pond_L"), (wx or {}).get("pond_L"))
        idents[lab] = dict(control_identity((r_.get("deck_gate") or {}).get("pass_"), (r_.get("input_gate") or {}).get("pass_"), r_.get("tables_equal"),
                                            None if e is None else e[0], Pb, r_.get("I1"), r_.get("I2"), ref_pond=refp),
                           read=True, logs_equal=(r_.get("logs") or {}).get("equal"))
    # the premise (§13-7)
    clocks = {}
    for kk, r_ in by.items():
        if comp[kk][0]:
            try:
                stop = float(_deck_of(r_["dir"], r_["name"])["TimingInfo.StopTime"])
                clocks[r_["label"]] = clock_check(r_, stop)
            except Exception as err:                               # noqa: BLE001 -- recorded; unread
                clocks[r_["label"]] = dict(state="unread", error=repr(err))
    pairs = {}
    for a, b in EQUIV_PAIRS:
        if ok_(a) and ok_(b) and end(a) is not None and end(b) is not None:
            pairs[f"{label(*a)} = {label(*b)}"] = equivalent(by[a], end(a)[0], by[b], end(b)[0])
        else:
            pairs[f"{label(*a)} = {label(*b)}"] = None
    kx, (capx, labx) = EQUIV_X
    wx = _w4b2x_cell(X2, capx, labx)
    px = None
    if ok_(kx) and end(kx) is not None and wx is not None:
        try:
            n = len(wx.get("rows") or [])
            Px = q._pfb(os.path.join(wx["dir"], f"{wx['name']}.out.press.{n:05d}.pfb"))
            px = equivalent(by[kx], end(kx)[0], wx, Px)
        except Exception:                                          # noqa: BLE001 -- the pair is unread
            px = None
    pairs[f"{label(*kx)} = W4b-2x {capx} {labx}"] = px
    prem = premise(clocks, pairs)
    # the derived quantities (§5.3, §13-5): chunk 73 on the end sump pond, chunk 74 on R's end water
    resp = {73: "pond_L", 74: "water_L"}
    der = {}
    for ch in CHUNKS:
        for tw in TWINS:
            y = {(kk[2], kk[3]): by[kk].get(resp[ch]) for kk in by if kk[0] == ch and kk[1] == tw and kk[2] in BASE_FRACS and comp[kk][0]}
            der[f"{ch} {tw}"] = derived(y, ch)
    twin_diff = {}
    for ch in CHUNKS:
        for fr in (*FRACS, 128, 256, 512):
            for s in sorted({kk[3] for kk in by if kk[0] == ch and kk[2] == fr}):
                a, b = (ch, "H32p", fr, s), (ch, "H16p", fr, s)
                if ok_(a) and ok_(b):
                    twin_diff[f"{ch} /{fr} s{s}"] = _sub(by[a].get(resp[ch]), by[b].get(resp[ch]))
    # chunk 74 descriptive (§13-3) and the far vectors of every complete cell
    a3 = (A.get("gates") or {}).get("A3") or {}
    far, ssoil, fdiff = {}, {}, {}
    try:
        with tempfile.TemporaryDirectory() as td:
            reader = FarReader(td)
            for kk, r_ in by.items():
                e = end(kk) if comp[kk][0] else None
                if e is None:
                    continue
                if a3.get("pass_") is True:
                    f = reader.far(e[0])
                    far[kk] = f if far_ok(f) else None
                if a3.get("sump_soil_pass") is True:
                    ssoil[r_["label"]] = reader.sump_soil_L(e[1])
    except Exception as err:                                       # noqa: BLE001 -- recorded; the far quantities are unread
        fdiff["error"] = repr(err)
    desc = {}
    for kk, r_ in by.items():
        if not comp[kk][0] or kk[2] not in BASE_FRACS:            # the two /16 controls enter no curve
            continue
        ch, tw, fr, s = kk
        base, refk = (ch, tw, fr, 1), (ch, tw, 512, 1)
        e, eb = end(kk), (end(base) if ok_(base) else None)
        desc[r_["label"]] = dict(
            far_vs_base=far_diff(far.get(base), far.get(kk)), far_vs_ref=far_diff(far.get(refk), far.get(kk)),
            sump_soil_L=ssoil.get(r_["label"]), water_L=r_.get("water_L"), pond_L=r_.get("pond_L"),
            p_vs_base=(None if e is None or eb is None else dict(domain=wm.field_diff(eb[0], e[0]))), drying=r_.get("drying"),
            p_top_min_sump=r_.get("p_top_min_sump"))
    # the reading (§13-6)
    ga = A.get("gates") or {}
    adm = A.get("admissible") or {}
    sm = A.get("summaries") or {}
    cost = {r_: ((sm.get(f"{r_} /32") or {}).get("booked"), (sm.get(f"{r_} /64") or {}).get("booked")) for r_ in RULES}
    dec = [(73, tw, fr, s) for tw in TWINS for fr in FRACS for s in DECISION[(73, fr)]]
    okd = dict(A=bool((ga.get("A1") or {}).get("pass_") is True and (ga.get("A2") or {}).get("pass_") is True),
               decision=bool(all(ok_(kk) for kk in dec)), controls=bool(all(v.get("pass_") is True for v in idents.values()) and len(idents) == 4),
               premise=bool(prem["holds"] is True))
    rd = reading(adm, {tw: der[f"73 {tw}"] for tw in TWINS}, okd, cost, chain_conditional=prem["chain_conditional"])
    rep = {}
    for r_ in recs:
        kk = _key(r_)
        ok, why = comp.get(kk, cell_complete(r_)) if kk in by else (False, ["not read (cell_check)"] + chk["why"][:3])
        rep[r_.get("label")] = dict(complete=ok, why=why, clock=clocks.get(r_.get("label")), **_reported(r_))
    line = (f"{rd['state']}" + (f" ({rd['named']}; {rd['reason']})" if rd.get("named") and rd["state"] == "change the rule" else "")
            + (f", {rd['qualifier']}" if rd.get("qualifier") else "") + (f", {rd['label']}" if rd.get("label") else "")
            + (", chain conditional" if rd.get("chain_conditional") else ""))
    rec = dict(prereg=PREREG, cells=rep, check=chk["why"], identity=idents, premise=prem, clocks=clocks, pairs=pairs, derived=der, twin_diff=twin_diff,
               ok=okd, reading=rd, admissible=adm, cost=cost, chunk74_note="descriptive (§13-3): no conclusion on chunk 74's effect on the coupled exchange",
               descriptive=desc, far_error=fdiff.get("error"), a3=dict(far=a3.get("pass_"), sump_soil=a3.get("sump_soil_pass")),
               n_registered=len(cells()), package=dict(line=line), wall_s=time.perf_counter() - t0,
               note="archive only; the meter and the norm gate establish the numerical consistency of these prescribed-input solves, not coupled "
                    "admissibility or solution accuracy (§4.3); every reading is local to chunks 73 and 74 and the two archived input contexts (§13-6)")
    return rec


def stage_EX(out, log=print):
    """§4-§6, §13-3-§13-7: EX's readings, written once."""
    j._refuse(out, STAGE_JSON["EX"])
    X = j._need(out, STAGE_JSON["X"], "X has not run: no reading (§3)")
    A = j._need(out, STAGE_JSON["A"], "A has not run: no reading (§3)")
    rec = ex_compute(X, A)
    _save(out, STAGE_JSON["EX"], rec)
    log(f"  EX: {rec['package']['line']}; ok {rec['ok']}; identity {[(lab, v.get('pass_')) for lab, v in rec['identity'].items()]}; "
        f"premise {rec['premise']['holds']}; {rec['wall_s']:.1f} s")


def stage_summary(out, log=print):
    """§7, §13-10: the predictions clause by clause, written with whatever exists."""
    j._refuse(out, STAGE_JSON["summary"])
    B, A, EX = (fl._load_json(out, STAGE_JSON[v]) for v in ("B", "A", "EX"))
    P = score_predictions(B, A, EX)
    rec = dict(prereg=PREREG, predictions=P, hits=[p for p in ORDER if P[p]["hit"] is True], misses=[p for p in ORDER if P[p]["hit"] is False],
               not_scoreable=[p for p in ORDER if P[p]["hit"] is None], package=((EX or {}).get("package") or {}))
    _save(out, STAGE_JSON["summary"], rec)
    log(f"  summary: {rec['package']}; hits {rec['hits']}; misses {rec['misses']}; not scoreable {rec['not_scoreable']}")


# ==== the review stage (Codex's landed review 2026-11-09; post hoc, archive only, gating nothing) ==================================
REVIEW = "validation/sanity/W4b-2y_critical_review__2026-11-09.md (untracked)"
FLOORS = (2e-06, 8e-06)                                            # review §10: carry floors, arithmetic only


def _floor_diag(dts):
    """Review §10: R0's chain with its carry raised to a floor before the clamps, at /32, /64 and /128, against the unfloored R0 chain:
    the stall, the summary, and the chunks whose written seed changes."""
    base = {fr: chain(dts, fr, "R0") for fr in ADM_FRACS}
    out = {}
    for fl_ in FLOORS:
        for fr in ADM_FRACS:
            ch = chain(dts, fr, "R0", floor=fl_)
            b = {c["chunk"]: c.get("seed") for c in base[fr]["chunks"] if not c["stall"]}
            changed = sorted(c["chunk"] for c in ch["chunks"] if not c["stall"] and c["chunk"] in b and c["seed"] != b[c["chunk"]])
            sm = chain_summary(ch)
            out[f"{units(fl_)} /{fr}"] = dict(sm, seeds={str(kk): v for kk, v in sm["seeds"].items()}, changed_chunks=changed, n_changed=len(changed),
                                              unfloored_stall=base[fr]["stall"])
    return out


def _review_quantities(X, EX):
    """Review §4-§5: the finite-reference differences at chunk 73; at chunk 74 the base-unit far-pressure cap differences against the
    largest same-cap seed difference, the adjacent seed changes of R's water at /32 and the failed-ordering improvements."""
    by = {tuple(c["key"]): c for c in X.get("cells") or []}
    q73 = {}
    for tw in TWINS:
        d = EX["derived"][f"73 {tw}"]
        bs = d["base_seq"]
        y64_r0 = by[(73, tw, 64, RULE_SEED["R0"][(73, 64)])]["pond_L"]
        q73[tw] = dict(base_32_to_512_L=bs[4] - bs[0], base_64_to_512_L=bs[4] - bs[1], r0_64_minus_ref_L=y64_r0 - bs[4],
                       phi_r3_minus_r0_L=d["phi"]["R3"] - d["phi"]["R0"])
    q74 = {}
    with tempfile.TemporaryDirectory() as td:
        reader = FarReader(td)
        for tw in TWINS:
            f = {fr: reader.far(_end_state(by[(74, tw, fr, 1)])[0]) for fr in (32, 64, 512)}
            cap = lambda a, b: float(np.abs(f[a] - f[b]).max())
            seed = {fr: max(v["far_vs_base"]["max_abs_m"] for lab, v in EX["descriptive"].items()
                            if lab.startswith(f"c74_{tw}_f{fr}_") and v.get("far_vs_base")) for fr in FRACS}
            d = EX["derived"][f"74 {tw}"]
            ys = d["curves"]["32"]["y"]
            adj = max(abs(b - a) for a, b in zip(ys, ys[1:]))
            yr = d["ref"]["y_ref"]
            impr = {}
            for fr in ("32", "64"):
                c = d["curves"][fr]
                if d["ordering"].get(fr) is False:
                    vals = [abs(c["y"][0] - yr) - abs(v - yr) for v in c["y"][1:]]
                    impr[fr] = [float(min(v for v in vals if v > 0)), float(max(vals))]
            q74[tw] = dict(far_cap_32_512_m=cap(32, 512), far_cap_64_512_m=cap(64, 512), far_cap_32_64_m=cap(32, 64), far_seed_max_m=seed,
                           ratio_32_512=cap(32, 512) / seed[32], ratio_64_512=cap(64, 512) / seed[64], ratio_32_64=cap(32, 64) / seed[32],
                           water_adjacent_32_max_L=float(adj), failed_ordering_improvement_L=impr)
    return dict(chunk73=q73, chunk74=q74)


def stage_review(out, log=print):
    """Codex's landed review (2026-11-09): the landed archive re-read with the integrated premise, reading and scoring (§6-§7); the
    review's diagnostics from the archive (§4, §5, §10). Archive only, gating nothing; nothing is launched and the landed stage JSONs are
    not rewritten."""
    j._refuse(out, STAGE_JSON["review"])
    t0 = time.perf_counter()
    B, A, X, EX, Gs = (j._need(out, STAGE_JSON[v], f"{v} has not run") for v in ("B", "A", "X", "EX", "summary"))
    again = ex_compute(X, A)
    P = score_predictions(B, A, again)
    hits, misses = [p for p in ORDER if P[p]["hit"] is True], [p for p in ORDER if P[p]["hit"] is False]
    keys = ("state", "named", "reason", "qualifier", "label", "chain_conditional", "R0_screen", "R0_admissible")
    same = {kk: bool(again["reading"].get(kk) == EX["reading"].get(kk)) for kk in keys}
    landed = dict(reading={kk: again["reading"].get(kk) for kk in keys}, reading_same=same, premise=again["premise"],
                  premise_landed=EX["premise"], ok=again["ok"], hits=hits, misses=misses,
                  scores_same=bool(hits == Gs.get("hits") and misses == Gs.get("misses")),
                  unchanged=bool(all(same.values()) and hits == Gs.get("hits") and misses == Gs.get("misses") and again["premise"]["holds"] is True))
    rec = dict(prereg=PREREG, review=REVIEW, note="post hoc, archive only, gating nothing; nothing launched; the landed stage JSONs are not rewritten",
               landed=landed, floors=_floor_diag(A.get("durations") or durations(os.path.join(SRC_K, "H32p"))),
               quantities=_review_quantities(X, EX), provenance=provenance(), wall_s=time.perf_counter() - t0)
    _save(out, STAGE_JSON["review"], rec)
    fl2 = rec["floors"]
    log(f"  review: landed unchanged {landed['unchanged']}; premise {again['premise']['holds']}; floors "
        f"{ {kk: (v['stall'], v['n_changed']) for kk, v in fl2.items()} }; {rec['wall_s']:.1f} s")


# ==== the second review stage (Codex's second landed review 2026-11-09; post hoc, archive only, gating nothing) =========================
REVIEW2 = "validation/sanity/W4b-2y_critical_review__2026-11-09.md (untracked; the second review, written 12:47)"


def _r0_r3(X, EX, A):
    """Second review §2: R0 against R3 at chunk 73 (each twin): the absolute offsets at /32 and /64, Phi, the halving change, and the /64
    end pond's distance below the /512 base-unit reference; and stage A's booked-step overhead of R3 over R0 at /32 and /64."""
    by = {tuple(c["key"]): c for c in X.get("cells") or []}
    out = {}
    for tw in TWINS:
        d = EX["derived"][f"73 {tw}"]
        ref = d["ref"]["y_ref"]
        row = {}
        for r_ in ("R0", "R3"):
            row[r_] = dict(abs_eps_32_L=abs(d["eps"][r_]["32"]), abs_eps_64_L=abs(d["eps"][r_]["64"]), phi_L=d["phi"][r_], delta_L=d["delta"][r_],
                           ref_minus_y64_L=ref - by[(73, tw, 64, RULE_SEED[r_][(73, 64)])]["pond_L"])
        row["base"] = dict(delta_L=d["base_seq"][1] - d["base_seq"][0], ref_minus_y64_L=ref - d["base_seq"][1])
        out[tw] = row
    sm = A.get("summaries") or {}
    out["steps"] = {f"/{fr}": dict(R0=sm[f"R0 /{fr}"]["booked"], R3=sm[f"R3 /{fr}"]["booked"],
                                   overhead=sm[f"R3 /{fr}"]["booked"] / sm[f"R0 /{fr}"]["booked"] - 1.0) for fr in FRACS}
    return out


def stage_review2(out, log=print):
    """Codex's second landed review (2026-11-09): the landed archive re-read with the dependency-aware scoring (§4.2); A's archive binding
    checked on the landed archive, and the driver identity of B, A and X compared (§5); the R0-R3 quantities (§2). Archive only, gating
    nothing; nothing is launched and no earlier JSON is rewritten."""
    j._refuse(out, STAGE_JSON["review2"])
    t0 = time.perf_counter()
    B, A, X, EX, Gs = (j._need(out, STAGE_JSON[v], f"{v} has not run") for v in ("B", "A", "X", "EX", "summary"))
    again = ex_compute(X, A)
    P = score_predictions(B, A, again)
    hits, misses = [p for p in ORDER if P[p]["hit"] is True], [p for p in ORDER if P[p]["hit"] is False]
    scores_same = bool(hits == Gs.get("hits") and misses == Gs.get("misses"))
    clauses_same = bool(all(P[p]["clauses"] == (Gs["predictions"][p]["clauses"]) for p in ORDER))
    drv = {kk: ((R or {}).get("provenance") or {}).get("driver_sha256") for kk, R in (("B", B), ("A", A), ("X", X))}
    rec = dict(prereg=PREREG, review=REVIEW2, note="post hoc, archive only, gating nothing; nothing launched; no earlier JSON rewritten",
               landed=dict(state=again["reading"].get("state"), named=again["reading"].get("named"), reason=again["reading"].get("reason"),
                           controls={lab: v.get("pass_") for lab, v in again["identity"].items()}, hits=hits, misses=misses,
                           scores_same=scores_same, clauses_same=clauses_same),
               input_binding=input_binding(A), driver=dict(drv, equal=bool(len(set(drv.values())) == 1 and None not in drv.values())),
               r0_r3=_r0_r3(X, EX, A), provenance=provenance(), wall_s=time.perf_counter() - t0)
    _save(out, STAGE_JSON["review2"], rec)
    log(f"  review2: scores same {scores_same}, clauses same {clauses_same}; inputs {rec['input_binding']['pass_']} "
        f"({rec['input_binding']['n']}); driver equal {rec['driver']['equal']}; {rec['wall_s']:.1f} s")


STAGES = dict(A=stage_A, EX=stage_EX, summary=stage_summary, review=stage_review, review2=stage_review2)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stage", required=True, choices=sorted(list(STAGES) + ["B", "X"]))
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--battery-deviation", default=None, help="the W4b-2y prereg §12 deviation that permits a launch on battery (§3)")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    log_path = os.path.join(args.out, f"stage_{args.stage}.log")

    def log(msg):
        print(msg, flush=True)
        with open(log_path, "a") as f_:
            f_.write(msg + "\n")
    log(f"== W4b-2y stage {args.stage} {time.strftime('%Y-%m-%dT%H:%M:%S')}")
    if args.stage == "B":
        stage_B(args.out, log, deviation=args.battery_deviation)
    elif args.stage == "X":
        stage_X(args.out, log, deviation=args.battery_deviation)
    else:
        STAGES[args.stage](args.out, log)


if __name__ == "__main__":
    main()
