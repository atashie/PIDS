#!/usr/bin/env python3
"""W4b-2u (docs/plans/2026-11-12-W4b-2u-coupling-interval-prereg.md, amended §9, deviations §8): the coupling interval at C' = H32', with
C''s inner steps held in physical time.
    Cid  C' through M44 at m = 1 (gate I: bit for bit H32'), then the base C                         cap 180 min (§8-2)
    H    halve(K_fo), 160 chunks, each fine chunk with its parent's radial cap, host cap and network step  cap 240 min
    Rh   K_fo's 80 exchange updates, 160 host restarts (M45, restart_split 2)                          cap 240 min
    Q    halve(halve(K_fo)), 320 chunks, the parent controls                                           cap 360 min
    QK   Q with K''s refinement (radial dK_p/256, host rnd(dK_p/64), network dK_p/80)                cap 480 min
    QT   Q at host_tol_factor 0.0001                                                                   cap 360 min

    B        the test files and the network and cases suites (shared code changed); the manifest          -> W4b2u_B.json
    A        archive only: the schedules, the controls, the failure-free chains with the parents' caps     -> W4b2u_A.json
    N        M45's native equivalence on chunks 0 and 74 (§9-3)                                           -> W4b2u_N.json
    Cid      after A                                                                                     -> W4b2u_Cid.json
    M        H1's meter on a run's booked native runs (--arm), 15 or 30 min                                 -> W4b2u_M_<arm>.json
    I        gate I: C_id and its meter against H32' (§3.1, §9-4)                                       -> W4b2u_I.json
    H Q QK QT  after I; Rh after I and N                                                                -> W4b2u_<arm>.json
    E        every run's D, acceptance, V and clock; the six comparisons (OBS + dense); the envelope, the dominance, the trend;
             the boundary diagnostic; the events; the decision (§3, §9)                                  -> W4b2u_E.json
    summary  the predictions clause by clause (§9-14), the decision, the binding re-read                -> W4b2u_gates.json

W4b-2z's call machinery, deck rules, clock readers, manifest and scorer patterns, W4b-2k's screen and V, W4b-2h's compare and events,
W4b-2y's clock model, W4b-2v's halve and identity comparators, W4b-2a's rep_depth are reused by import. Read only: ~/parflow-runs/w4b2k/
(H32'), w4b2z/ (K', K''), w4b2y/W4b2y_A.json and, through the readers, w4b2h/, w4b2j/, w4b2i/, w4b2v/, w4b2q/, w4b2s/. Every run and meter
directory is fresh; a JSON once written is not rewritten. `pmset -g batt` is read at the start and end of every launching stage; a
battery launch needs --battery-deviation naming a W4b-2u §8 entry.

    PARFLOW_DIR=~/parflow/install caffeinate -s -i .venv/bin/python parflow/cases/w4b2u.py --stage H --out ~/parflow-runs/w4b2u
"""
import argparse
import contextlib
import copy
import glob
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
import time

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
import w4b2v as v                                                  # noqa: E402
import w4b2y as y                                                  # noqa: E402
import w4b2z as z                                                  # noqa: E402
import w4b1f_loam as fl                                            # noqa: E402
from pids_network.sidecar import parflow_host as ph                # noqa: E402

PREREG = "docs/plans/2026-11-12-W4b-2u-coupling-interval-prereg.md"
OUT = os.path.expanduser("~/parflow-runs/w4b2u")
SRC_K, SRC_Z, SRC_Y = k.OUT, z.OUT, y.OUT
A_PATH = os.path.join(SRC_Y, "W4b2y_A.json")
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
TWIN = "H32p"
ARMS = ("Cid", "H", "Rh", "Q", "QK", "QT")
FINE = ("H", "Rh", "Q", "QK", "QT")
T_B = k.T_B
ENDPOINTS = [str(e) for e in k.ENDPOINTS]
SPLIT = dict(Cid=1, H=2, Rh=1, Q=4, QK=4, QT=4)                    # schedule pieces per K_fo parent
RESTART = dict(Rh=2)                                               # M45: host restarts per coupled chunk
FR = dict(Cid=1.0 / 128, H=1.0 / 128, Rh=1.0 / 128, Q=1.0 / 128, QK=1.0 / 256, QT=1.0 / 128)    # the radial fraction of the parent
FH = dict(Cid=1.0 / 32, H=1.0 / 32, Rh=1.0 / 32, Q=1.0 / 32, QK=1.0 / 64, QT=1.0 / 32)    # the host cap rnd(dK_p x FH)
NSUB = dict(Cid=40, H=40, Rh=40, Q=40, QK=80, QT=40)               # network steps per parent
TOL = dict(Cid=0.001, H=0.001, Rh=0.001, Q=0.001, QK=0.001, QT=0.0001)
CAP_MIN = dict(Cid=180, H=240, Rh=240, Q=360, QK=480, QT=360)       # §4, §8-2
M_DEADLINE_S = dict(Cid=900.0, H=900.0, Rh=900.0, Q=1800.0, QK=1800.0, QT=1800.0)
DISK_MIN_GB = 60.0                                                 # §9-17
CHANGE = dict(Cid="H32' through M44 at m = 1 (chunk_controls equal to H32''s own)",
              H="halve(K_fo) (160 chunks), each fine chunk with its parent's controls (M44)",
              Rh="K_fo's 80 exchange updates with 160 host restarts (M45, restart_split 2)",
              Q="halve(halve(K_fo)) (320 chunks), each fine chunk with its parent's controls (M44)",
              QK="Q with radial dK_p/256, host rnd(dK_p/64) and dK_p/80 network steps (K''s refinement at Q)",
              QT="Q with host_tol_factor 0.0001")
H32P_CALL_SHA = z.H32P_CALL_SHA
STAGE_JSON = dict(B="W4b2u_B", A="W4b2u_A", N="W4b2u_N", I="W4b2u_I", E="W4b2u_E", summary="W4b2u_gates", B2="W4b2u_B2", I2="W4b2u_I2",
                  B3="W4b2u_B3", B4="W4b2u_B4", B5="W4b2u_B5", review="W4b2u_review", **{a_: f"W4b2u_{a_}" for a_ in ARMS})
B_KEY, I_KEY = "B5", "I2"                                          # §8-9: the landed-review integration binds to B5 (B4 rerun); the fine arms followed I2
POST_HOC_9 = "the landed-review integration; §8-9: B4 rerun unchanged from a clean tree (B4 failed its manifest on my edit of the prereg)"
REVIEW_LABEL = "after the post-failure amendments §8-5 and §8-7, and the landed-review supplement (bound to B5 after §8-9)"
POST_HOC_7 = ("§8-7: the KINSOL parser's no-solve terminal-step rule and R_h's float aggregation, after the fine arms' meters (a post hoc "
              "reading after a post-failure amendment, Arik's call)")
POST_HOC = ("§8-5: gate I's stream rule corrected after I (the stream header's 'created' timestamp exempt); a post hoc reading beside the "
            "registered I, after a post-failure amendment (Arik's call)")
TESTS = ("tests/test_w4b2u.py", "tests/test_w4b2z.py", "tests/test_w4b2y.py", "tests/test_w4b2m.py", "tests/test_w4b2k.py", "tests/test_w4b2h.py",
         "tests/test_w4b2j.py", "tests/test_w4b2i.py", "tests/test_w4b2v.py")
RUN_PATH = z.RUN_PATH + ("parflow/cases/w4b2u.py",)
TIME_TOL_D = 1e-6                                                  # §9-8: the canonical map's time validation
N_ROWS = 19
# F2-F4 (the registration's tables, literals)
KFO_UNITS = [3472] * 62 + [1736] + [3472] * 5 + [1736] + [3472] * 4 + [4066, 20833, 16767, 20833, 20833, 20833, 20833]
UNEQUAL = {2: [74, 75, 76, 77, 78, 79], 4: [73, 74, 75, 76, 77, 78, 79]}
CAPS_F3 = {1736: (54, 27), 3472: (108, 54), 4066: (127, 64), 16767: (524, 262), 20833: (651, 326)}
STEPS_F4 = dict(Cid=2723, H=3090, Rh=3090, Q=3485, QK=6126, QT=3485)
RETRIES_F4 = dict(Cid=[(76, 76, 1)], H=[(130, 65, 1), (142, 71, 1), (144, 72, 1), (153, 76, 2)],
                  Rh=[(130, 65, 1), (142, 71, 1), (144, 72, 1), (153, 76, 2)],
                  Q=[(276, 69, 2), (299, 74, 2), (307, 76, 2), (315, 78, 2)], QK=[(274, 68, 1), (277, 69, 1)],
                  QT=[(276, 69, 2), (299, 74, 2), (307, 76, 2), (315, 78, 2)])
SMALL_F4 = dict(Cid=[], H=[], Rh=[], Q=[(249, 62), (276, 69), (295, 73)], QK=[(249, 62), (251, 62), (277, 69)], QT=[(249, 62), (276, 69), (295, 73)])
PIECES_F4 = dict(Cid=[(73, 17, 127, 36), (74, 121, 651, 35)],
                 H=[(146, 20, 127, 20), (147, 52, 127, 17), (148, 112, 651, 20), (149, 96, 651, 20)],
                 Rh=[(146, 20, 127, 20), (147, 52, 127, 17), (148, 112, 651, 20), (149, 96, 651, 20)],
                 Q=[(292, 21, 127, 12), (293, 33, 127, 10), (294, 121, 127, 9), (295, 1, 127, 23),
                    (296, 26, 651, 17), (297, 92, 651, 12), (298, 501, 651, 8), (299, 417, 651, 9)],
                 QK=[(292, 13, 64, 19), (293, 32, 64, 17), (294, 25, 64, 17), (295, 54, 64, 16),
                     (296, 57, 326, 20), (297, 25, 326, 22), (298, 256, 326, 16), (299, 318, 326, 16)],
                 QT=[(292, 21, 127, 12), (293, 33, 127, 10), (294, 121, 127, 9), (295, 1, 127, 23),
                     (296, 26, 651, 17), (297, 92, 651, 12), (298, 501, 651, 8), (299, 417, 651, 9)])


def _m_key(arm):
    return f"W4b2u_M_{arm}"


def _m2_key(arm):
    return f"W4b2u_M2_{arm}"


def _meter_rec(out, arm):
    """§8-7: the repaired meter M2 where it exists, else the registered meter."""
    M2 = fl._load_json(out, _m2_key(arm))
    return M2 if M2 is not None else fl._load_json(out, _m_key(arm))


def _meter_npz(out, arm):
    return os.path.join(out, f"M2_{arm}_meter.npz" if fl._load_json(out, _m2_key(arm)) is not None else f"M_{arm}_meter.npz")


def _clock():
    return time.perf_counter()


def _finite(x):
    try:
        return x is not None and bool(np.isfinite(float(x)))
    except (TypeError, ValueError):
        return False


# ==== §0 F2-F3, §2.1: the schedules and the parent-based controls (pure) =======================================================================
def fine_schedule(durs, m):
    """Each K_fo parent split into m pieces by W4b-2v's halve (m = 1, 2 or 4): every parent boundary kept. One dict per fine chunk:
    dt, parent, i (its index within the parent)."""
    if m not in (1, 2, 4):
        raise ValueError(f"a parent splits into 1, 2 or 4 pieces, not {m!r}")
    out = []
    for p, d in enumerate(durs):
        s = [float(d)]
        for _ in range({1: 0, 2: 1, 4: 2}[m]):
            s = v.halve(s)
        out += [dict(dt=float(x), parent=p, i=n) for n, x in enumerate(s)]
    return out


def controls(durs, m, fr, fh, nsub):
    """§2.1, §9-2: each fine chunk's radial fraction fr x dK_p / dt (its parent's radial ceiling dK_p x fr), host cap rnd(dK_p x fh)
    (M41''s float path) and network substeps nsub / m."""
    if int(nsub) % int(m):
        raise ValueError(f"{nsub} network steps per parent do not divide into {m} pieces")
    return [dict(radial_frac=float(fr) * float(durs[x["parent"]]) / float(x["dt"]), host_cap=ph.rnd(float(durs[x["parent"]]) * float(fh)),
                 substeps=int(nsub) // int(m)) for x in fine_schedule(durs, m)]


def arm_schedule(arm, durs):
    return [x["dt"] for x in fine_schedule(durs, SPLIT[arm])]


def arm_controls(arm, durs):
    """The arm's chunk_controls (R_h has none: it keeps C's coarse controls and splits only the host)."""
    if arm == "Rh":
        return None
    return controls(durs, SPLIT[arm], FR[arm], FH[arm], NSUB[arm])


def arm_fine(arm, durs):
    """The fine chunks whose booked native runs the clock, D and the dense reader read: R_h's are its host pieces."""
    return fine_schedule(durs, 2 if arm == "Rh" else SPLIT[arm])


# ==== §1 A, F4: the failure-free chains with the parents' caps (pure) ============================================================================
def chain_parent(fine, durs, frac, rule="R0"):
    """W4b-2y's chain (`y.chain`: the carry, the written seed, the ladder and dump retries, the clock and the printed acceptance) over the
    fine chunks, each at its parent's cap rnd(dK_p / frac). At m = 1 it is y.chain(durs, frac, rule)."""
    chunks, prev, stall = [], None, None
    for kk, x in enumerate(fine):
        dt, p = float(x["dt"]), int(x["parent"])
        cap = ph.rnd(float(durs[p]) * (1.0 / float(frac)))
        c = y.rule_carry(rule, prev, dt, cap)
        atts, done = [], None
        for a_ in range(len(ph.LADDER)):
            for mm in range(ph.DUMP_RETRIES + 1):
                s_ = y.seed_of(c, dt, cap, a_, mm)
                ck = y.clock(s_, cap, dt, min_step=ph.rnd(s_ * 1e-3), dump=dt)
                ok = y.accepted(ck, dt)
                atts.append(dict(rung=a_, m=mm, seed=s_, n=len(ck["dt"]), accepted=ok))
                if ok:
                    done = (a_, mm, s_, ck)
                    break
            if done is not None:
                break
        rec = dict(chunk=kk, parent=p, piece=int(x.get("i", 0)), dt=dt, cap=cap, carry=c, attempts=atts)
        if done is None:
            rec["stall"] = True
            chunks.append(rec)
            stall = kk
            break
        a_, mm, s_, ck = done
        steps = [y._pr(w_) for w_ in ck["dt"]]
        rec.update(stall=False, rung=a_, m=mm, seed=s_, n=len(steps), first=steps[0], last=steps[-1],
                   last_full=(steps[-2] if len(steps) >= 2 else None), steps=steps)
        chunks.append(rec)
        prev = dict(n=len(steps), last=steps[-1], last_full=rec["last_full"], cap=cap)
    return dict(rule=rule, frac=int(frac), chunks=chunks, stall=stall)


def chain_summary(ch):
    cs = [c for c in ch["chunks"] if not c.get("stall")]
    return dict(stall=ch["stall"], steps=int(sum(c["n"] for c in cs)), retries=[(c["chunk"], c["parent"], c["m"]) for c in cs if c["m"]],
                small=[(c["chunk"], c["parent"]) for c in cs if y.units(c["seed"]) <= 2], rungs=sorted({c["rung"] for c in cs}),
                seeds=[y.units(c["seed"]) for c in cs],
                pieces_73_74=[(c["chunk"], y.units(c["seed"]), y.units(c["cap"]), c["n"]) for c in cs if c["parent"] in (73, 74)])


def arm_chain(arm, durs):
    return chain_parent(arm_fine(arm, durs), durs, int(round(1.0 / FH[arm])))


_KEEP = ("chunk", "dt", "cap", "carry", "seed", "rung", "m", "n", "first", "last", "last_full", "stall")


def stage_A_compute(A):
    """§1 A: F2 (the K_fo lengths and the unequal pieces), F3 (the parents' caps), A-I (at m = 1 the parent-cap chains are W4b2y_A's "R0 /32"
    and "R0 /64", chunk for chunk) and F4 (every arm's chain against the registration's literals)."""
    why = []
    try:
        durs = [float(x) for x in A["durations"]]
    except (KeyError, TypeError, ValueError) as err:
        return dict(pass_=False, why=[f"stage A's input is not read: {err!r}"])
    if [y.units(x) for x in durs] != KFO_UNITS:
        why.append("F2: the K_fo chunk lengths differ from the registration's")
    for m_, want in UNEQUAL.items():
        f_ = fine_schedule(durs, m_)
        got = sorted({x["parent"] for x in f_ if len({y.units(g["dt"]) for g in f_ if g["parent"] == x["parent"]}) > 1})
        if got != want:
            why.append(f"F2: the parents with unequal pieces at m = {m_} are {got}, not {want}")
    for n_, (c32, c64) in CAPS_F3.items():
        if (y.units(ph.rnd(n_ * 1e-6 * (1.0 / 32))), y.units(ph.rnd(n_ * 1e-6 * (1.0 / 64)))) != (c32, c64):
            why.append(f"F3: the caps of a {n_}-unit parent differ")
    A_I = {}
    for frac in (32, 64):
        mine = chain_parent(fine_schedule(durs, 1), durs, frac)
        stored = (A.get("chains") or {}).get(f"R0 /{frac}") or {}
        sc = list(stored.get("chunks") or [])
        ok = bool(sc) and len(sc) == len(mine["chunks"]) and all(
            json.loads(json.dumps({kk: c_.get(kk) for kk in _KEEP})) == {kk: s_.get(kk) for kk in _KEEP} for c_, s_ in zip(mine["chunks"], sc))
        A_I[f"r{frac}"] = bool(ok)
        if not ok:
            why.append(f"A-I: the parent-cap chain at m = 1, /{frac} is not W4b2y_A's R0 /{frac}")
    chains = {}
    for arm in ARMS:
        s_ = chain_summary(arm_chain(arm, durs))
        chains[arm] = s_
        if s_["stall"] is not None:
            why.append(f"{arm}: the chain stalls at fine chunk {s_['stall']}")
        for key, want in (("steps", STEPS_F4[arm]), ("retries", RETRIES_F4[arm]), ("small", SMALL_F4[arm]), ("pieces_73_74", PIECES_F4[arm])):
            got = s_[key] if key == "steps" else [tuple(x_) for x_ in s_[key]]
            if got != want:
                why.append(f"F4: {arm}'s {key} {got} differ from the registration's {want}")
        if s_["rungs"] != [0]:
            why.append(f"F4: {arm} uses rungs {s_['rungs']}")
    if chains["Rh"]["seeds"] != chains["H"]["seeds"] or chains["QT"]["seeds"] != chains["Q"]["seeds"]:
        why.append("F4: R_h's chain is not H's or Q_T's is not Q's")
    return dict(pass_=not why, why=why, A_I=A_I, chains=chains, durations=durs)


# ==== §2.3 the records, the call and the call gate ================================================================================================
ALLOWED_REC = {a_: {"prereg", "tag", "arm", "change", "base", "cap_min", "chunk_controls"} for a_ in ARMS}
for a_ in ("H", "Q", "QK", "QT"):
    ALLOWED_REC[a_] |= {"schedule"}
ALLOWED_REC["Rh"] = {"prereg", "tag", "arm", "change", "base", "cap_min", "restart_split"}
ALLOWED_REC["QK"] |= {"submodel_dt_frac", "host_max_step_frac", "network_substeps"}
ALLOWED_REC["QT"] |= {"host_tol_factor"}
_CALL_COMMON = {"args.3", "kw.wall_cap_s", "kw.log_header.prereg", "kw.log_header.arm", "kw.log_header.change"}
ALLOWED_CALL = dict(Cid=_CALL_COMMON | {"kw.chunk_controls"}, H=_CALL_COMMON | {"kw.chunk_controls", "kw.schedule"},
                    Rh=_CALL_COMMON | {"kw.host_restart_split"}, Q=_CALL_COMMON | {"kw.chunk_controls", "kw.schedule"},
                    QK=_CALL_COMMON | {"kw.chunk_controls", "kw.schedule", "kw.submodel_dt_frac", "kw.host_max_step_frac", "kw.network_substeps"},
                    QT=_CALL_COMMON | {"kw.chunk_controls", "kw.schedule", "kw.host_tol_factor"})
canon, call_record, call_sha, call_diff, record_vs_archive, record_diff = z.canon, z.call_record, z.call_sha, z.call_diff, z.record_vs_archive, z.record_diff
Captured, CallRefused = z.Captured, z.CallRefused


def _durs_of_twin():
    return [float(x) for x in k._arm_record(TWIN)["schedule"]]


def _arm_record(arm):
    """§2.3: H32''s record with this arm's fields only (its names, cap, schedule and controls, R_h's split, Q_K's fractions, Q_T's
    tolerance). C_id keeps H32''s schedule and cap (§8-2)."""
    rec = k._arm_record(TWIN)
    durs = [float(x) for x in rec["schedule"]]
    base = dict(prereg=k.PREREG, run=TWIN, host_tol_factor=rec["host_tol_factor"])
    rec.update(prereg=PREREG, tag=arm, arm=arm, change=CHANGE[arm], cap_min=CAP_MIN[arm], base=base)
    if arm != "Rh":
        rec["chunk_controls"] = arm_controls(arm, durs)
    if SPLIT[arm] > 1:
        rec["schedule"] = arm_schedule(arm, durs)
    if arm in RESTART:
        rec["restart_split"] = RESTART[arm]
    if arm == "QK":
        rec.update(submodel_dt_frac=FR["QK"], host_max_step_frac=FH["QK"], network_substeps=NSUB["QK"])
    if arm == "QT":
        rec["host_tol_factor"] = TOL["QT"]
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


def _extra_kw(rec):
    """§2.3, §9-6: the two keywords W4b-2j's _arm_run does not forward (it is not changed): M44's chunk_controls, M45's split."""
    ex = {}
    if rec.get("chunk_controls") is not None:
        ex["chunk_controls"] = copy.deepcopy(rec["chunk_controls"])
    if int(rec.get("restart_split") or 1) != 1:
        ex["host_restart_split"] = int(rec["restart_split"])
    return ex


def _arm_run(out, arm, log=print):
    """W4b-2j's _arm_run, unchanged, with the arm's record; run_coupled receives the arm's extra keywords (never overriding one W4b-2j
    passes)."""
    rec = _arm_record(arm)
    extra = _extra_kw(rec)
    inner = j.w.run_coupled

    def inject(*a, **kw):
        clash = sorted(set(extra) & set(kw))
        if clash:
            raise ValueError(f"W4b-2j already passes {clash}")
        return inner(*a, **dict(kw, **copy.deepcopy(extra)))
    j.w.run_coupled = inject
    try:
        with _as_j(arm, rec):
            return j._arm_run(out, arm, log)
    finally:
        j.w.run_coupled = inner


def capture_call(arm):
    """§2.3: the run_coupled call that a launch of `arm` makes, recorded in a temporary directory; nothing runs."""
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


def call_gate(arm, calls, recs, arch):
    """§2.3: H32''s record equals its archive and its call its frozen sha; the arm's record and call differ from H32''s only on the
    allowlist, and there with the registered values."""
    why = []
    ra = record_vs_archive(recs[TWIN], arch)
    if not ra["pass_"]:
        why.append(f"H32''s record differs from its archived record in {ra['differ'] + ra['missing']}")
    sha = call_sha(calls[TWIN])
    if sha != H32P_CALL_SHA:
        why.append(f"H32''s call differs from its frozen baseline (sha {sha[:12]})")
    durs = [float(x) for x in recs[TWIN]["schedule"]]
    rd = record_diff(recs[arm], recs[TWIN])
    bad = [x for x in rd if x not in ALLOWED_REC[arm]]
    if bad:
        why.append(f"{arm}'s record differs from H32''s outside the allowlist: {bad}")
    want = dict(cap_min=CAP_MIN[arm], schedule=arm_schedule(arm, durs), host_tol_factor=TOL[arm], submodel_dt_frac=FR[arm],
                host_max_step_frac=FH[arm], network_substeps=NSUB[arm])
    if arm != "Rh":
        want["chunk_controls"] = arm_controls(arm, durs)
    else:
        want["restart_split"] = RESTART["Rh"]
    for kk, w_ in want.items():
        if z._cj(recs[arm].get(kk)) != z._cj(w_):
            why.append(f"{arm}'s record has {kk} other than the registered value")
    cd = call_diff(calls[TWIN], calls[arm])
    badc = [p_ for p_ in cd if p_ not in ALLOWED_CALL[arm]]
    if badc:
        why.append(f"{arm}'s call differs from H32''s outside the allowlist: {badc}")
    fl_ = z._flat_call(calls[arm])
    exp = {"args.3": arm, "kw.log_header.prereg": PREREG, "kw.log_header.arm": arm, "kw.log_header.change": CHANGE[arm],
           "kw.wall_cap_s": CAP_MIN[arm] * 60.0, "kw.schedule": want["schedule"], "kw.host_tol_factor": TOL[arm]}
    if arm != "Rh":
        exp["kw.chunk_controls"] = want["chunk_controls"]
    else:
        exp["kw.host_restart_split"] = RESTART["Rh"]
    if arm == "QK":
        exp.update({"kw.submodel_dt_frac": FR["QK"], "kw.host_max_step_frac": FH["QK"], "kw.network_substeps": NSUB["QK"]})
    for p_, v_ in exp.items():
        if fl_.get(p_) != json.dumps(canon(v_), sort_keys=True):
            why.append(f"{arm}'s {p_} is not the registered value")
    return dict(pass_=not why, why=why, sha=sha, diff=cd, rec_diff=rd, archive=ra)


def _call_gate_now(arm):
    calls = {a_: capture_call(a_) for a_ in (TWIN, arm)}
    recs = {TWIN: k._arm_record(TWIN), arm: _arm_record(arm)}
    arch = json.load(open(os.path.join(SRC_K, "W4b2k_H32p.json")))
    g = call_gate(arm, calls, recs, arch)
    g["expected"] = calls[arm]
    return g


def _guarded_arm_run(out, arm, expected, log=print):
    """The launch, with the actual run_coupled call compared to the checked one before it runs (§2.3)."""
    saved = j.w.run_coupled

    def guard(*a, **kw):
        d = call_diff(expected, call_record(a, kw))
        if d:
            raise CallRefused(f"{arm}'s actual call differs from the checked call in {d} (§2.3)")
        return saved(*a, **kw)
    j.w.run_coupled = guard
    try:
        return _arm_run(out, arm, log)
    finally:
        j.w.run_coupled = saved


# ==== §9-6 the identities; §3.2, §9-5 D; §3.1, §9-4 gate I (pure, except the readers) ================================================================
_NNAME = re.compile(r"^c(\d{4})(?:r(\d+))?(?:p(\d))?a(\d+)(?:d(\d+))?$")
IS, MS, MN, TOLK = z.IS, z.MS, z.MN, z.TOLK
STOP, DUMP = "TimingInfo.StopTime", "TimingInfo.DumpInterval"
IC_V, IC_F, IC_R, IC_T = "Geom.domain.ICPressure.Value", "Geom.domain.ICPressure.FileName", "Geom.domain.ICPressure.RefPatch", "ICPressure.Type"
IC_ALL = (IC_V, IC_F, IC_R, IC_T)
EVAP, MAXFAIL = z.EVAP, z.MAXFAIL
DYN_U = (IS, MS, MN, TOLK, STOP, DUMP, MAXFAIL) + IC_ALL + EVAP


def native_name(name):
    """(chunk, rejections, piece, rung, dump retry) of c<k>[r<rej>][p<i>]a<rung>[d<m>], or None."""
    mt = _NNAME.match(str(name))
    if mt is None:
        return None
    return dict(chunk=int(mt.group(1)), rej=int(mt.group(2) or 0), piece=(None if mt.group(3) is None else int(mt.group(3))),
                rung=int(mt.group(4)), m=int(mt.group(5) or 0))


def _run_len(fine, split, c, piece):
    """The native run's length: the coupled chunk's (split 1) or its piece's under M45."""
    dt = float(fine[c]["dt"])
    if split == 1:
        return dt
    n_ = y.units(dt)
    return ph.rnd((n_ // 2) * ph.BASE) if piece == 0 else ph.rnd((n_ - n_ // 2) * ph.BASE)


def _src_name(c, rej, piece):
    return f"src{c:04d}" + (f"r{rej}" if rej else "") + ("" if piece is None else f"p{piece}") + ".pfb"


def deck_gate_u(decks, *, fine, durs, ref_decks, booked, last, srcs, factor, fh, split):
    """§3.2 as amended §9-5: every deck the run wrote against H32''s booked deck of its parent. The dynamic keys by their rules (StopTime
    and DumpInterval the run's length; MaxStep the parent cap rnd(dK_p x fh); InitialStep M41''s seed from the predecessor's carry; MinStep
    rnd(seed x 1e-3); the rung's tolerance at `factor`; the rung's maxfail); the start schema (the first native run of the run from the
    constant pressure with H32''s chunk-0 IC keys, every other from its predecessor's press output with the chunk-1 IC keys); the source
    keys exactly when the evaluation's source file exists; every other key equal to the parent deck's. The predecessor: the previous
    booked native run (`booked`, chronological), except a piece 1, whose predecessor is its own evaluation's accepted piece 0."""
    why, bad = [], []
    decks, booked = dict(decks or {}), list(booked or [])
    ref0, ref1 = (ref_decks or {}).get(0), (ref_decks or {}).get(1)
    if ref0 is None or ref1 is None:
        return dict(pass_=False, why=["H32''s chunk-0 and chunk-1 decks are needed for the start schema"], bad=[], n_bad=0, n_decks=len(decks))
    idx = {}
    for n_, nm in enumerate(booked):
        p_ = native_name(nm)
        if p_ is None:
            return dict(pass_=False, why=[f"the booked name {nm!r} does not parse"], bad=[], n_bad=0, n_decks=len(decks))
        idx[(p_["chunk"], 0 if p_["piece"] is None else p_["piece"])] = n_
    acc0 = {}                                                       # (chunk, rej) -> its accepted piece-0 run (the last attempt written)
    for nm in decks:
        p_ = native_name(nm)
        if p_ is not None and p_["piece"] == 0:
            key, rank = (p_["chunk"], p_["rej"]), (p_["rung"], p_["m"])
            if key not in acc0 or rank > acc0[key][0]:
                acc0[key] = (rank, nm)
    for nm, db in sorted(decks.items()):
        p_ = native_name(nm)
        if p_ is None or (split == 1) != (p_["piece"] is None) or p_["chunk"] >= len(fine):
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
        dt = _run_len(fine, split, c, pc)
        cap = ph.rnd(float(durs[par]) * float(fh))
        pred, pred_dt = None, None
        if pc == 1:                                                 # §9-5: piece 1 from its own evaluation's accepted piece 0
            pred = (acc0.get((c, rej)) or (None, None))[1]
            pred_dt = _run_len(fine, split, c, 0)
        elif c >= 1:                                                # any evaluation of chunk c: from the booked end of chunk c - 1
            n_prev = idx.get((c - 1, 1 if split == 2 else 0))
            if n_prev is not None:
                pred = booked[n_prev]
                pp = native_name(pred)
                pred_dt = _run_len(fine, split, pp["chunk"], pp["piece"])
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
        src = _src_name(c, rej, pc)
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


M44_KEYS = ("m44_radial_frac", "m44_host_cap", "m44_substeps")


def _id_series_m44(dn, dr, expected):
    """§9-4: coupled.npz's key set is the reference's plus exactly M44's three; every shared array equal in dtype, shape and value bytes (JSON
    records decoded; the host ledger's wall_s exempt, W4b-2v's _TIMING); the three arrays equal to the expected controls."""
    zn = np.load(os.path.join(dn, "coupled.npz"), allow_pickle=True)
    zr = np.load(os.path.join(dr, "coupled.npz"), allow_pickle=True)
    kn, kr, mk = set(zn.files), set(zr.files), set(M44_KEYS)
    bad = sorted((kn - mk) ^ kr) + [f"missing {kk}" for kk in sorted(mk - kn)] + [f"reference has {kk}" for kk in sorted(mk & kr)]
    for kk in sorted((kn & kr) - mk):
        if kk in v._TIMING:
            jn, jr = json.loads(str(zn[kk])), json.loads(str(zr[kk]))
            for f in v._TIMING[kk]:
                jn.pop(f, None)
                jr.pop(f, None)
            ok = json.dumps(jn, sort_keys=True) == json.dumps(jr, sort_keys=True)
        else:
            ok = v._arr_eq(zn[kk], zr[kk])
        if not ok:
            bad.append(kk)
    if mk <= kn:
        want = dict(m44_radial_frac=np.array([x["radial_frac"] for x in expected], float), m44_host_cap=np.array([x["host_cap"] for x in expected], float),
                    m44_substeps=np.array([x["substeps"] for x in expected], int))
        bad += [f"{kk} against the expected controls" for kk in M44_KEYS if not v._arr_eq(zn[kk], want[kk])]
    return dict(pass_=not bad, compared=len(kr), unequal=bad, exempt=list(M44_KEYS), timing_excluded={kk: list(x) for kk, x in v._TIMING.items()})


def _id_logs(dn, dr):
    """§9-4: every native run's printed step table (the times and the steps), equal."""
    names = v._deck_names(dr)
    bad = [nm for nm in names if pf_logs.step_table(os.path.join(dn, f"{nm}.out.log")) != pf_logs.step_table(os.path.join(dr, f"{nm}.out.log"))
           or not pf_logs.step_table(os.path.join(dr, f"{nm}.out.log"))[0]]
    return dict(pass_=bool(names and names == v._deck_names(dn) and not bad), compared=len(names), unequal=bad[:20], n_unequal=len(bad))


_STREAM_FREE = ("prereg", "arm", "change")
_STREAM_HDR_FREE = ("created",)                                    # §8-5: the stream's creation timestamp (a clock reading)


def _id_stream(dn, dr):
    """§9-4: iterates.jsonl record by record; its header equal apart from the caller's prereg, arm and change."""
    pn, pr_ = os.path.join(dn, "iterates.jsonl"), os.path.join(dr, "iterates.jsonl")
    if not (os.path.exists(pn) and os.path.exists(pr_)):
        return dict(pass_=False, why="iterates.jsonl missing", compared=0)
    ln, lr = open(pn).read().splitlines(), open(pr_).read().splitlines()
    if len(ln) != len(lr) or not lr:
        return dict(pass_=False, why=f"{len(ln)} lines against {len(lr)}", compared=len(lr))
    hn, hr = json.loads(ln[0]), json.loads(lr[0])
    for hh in (hn, hr):
        for f in _STREAM_FREE:
            (hh.get("caller") or {}).pop(f, None)
        for f in _STREAM_HDR_FREE:
            hh.pop(f, None)
    bad = ([0] if json.dumps(hn, sort_keys=True) != json.dumps(hr, sort_keys=True) else [])
    bad += [n_ for n_ in range(1, len(lr)) if json.dumps(json.loads(ln[n_]), sort_keys=True) != json.dumps(json.loads(lr[n_]), sort_keys=True)]
    return dict(pass_=not bad, compared=len(lr), unequal=bad[:20], n_unequal=len(bad))


def identity_gate(dn, dr, expected):
    """§3.1 as amended §9-4: C_id against H32' -- iterates.json (W4b-2v's records and header), coupled.npz with exactly M44's three arrays,
    the equal checkpoint sets (W4b-2i's), every deck and press.00001 byte-equal (W4b-2v's natives), every step table, the stream."""
    g = dict(records=v._id_records(dn, dr), series=_id_series_m44(dn, dr, expected), checkpoints=i._id_checkpoints_same(dn, dr),
             natives=v._id_natives(dn, dr), logs=_id_logs(dn, dr), stream=_id_stream(dn, dr))
    g["why"] = [kk for kk, x in g.items() if not x.get("pass_")]
    g["pass_"] = not g["why"]
    return g


# ==== §3.4, §9-1, §9-6 the booked native runs and the clock per arm =======================================================================
def booked_native(wd, arm, durs):
    """Each booked native run of a run directory, in order (R_h: its pieces, §8-1): its identities, the deck's floats, the printed steps,
    the printed last step, the log's completeness, the KINSOL blocks, its length and its expected parent cap."""
    zz = np.load(os.path.join(wd, "coupled.npz"), allow_pickle=True)
    rows = json.loads(str(zz["piece_rows"] if arm == "Rh" else zz["rows"]))
    fine = fine_schedule(durs, SPLIT[arm])
    out = []
    for n_, r_ in enumerate(rows):
        rec = dict(idx=n_, unread=None)
        try:
            nm = str(r_["name"])
            p_ = native_name(nm)
            if p_ is None:
                raise ValueError(f"the booked name {nm!r} does not parse")
            c = int(r_["chunk"])
            par = int(fine[c]["parent"])
            db = pf_logs.read_pfidb(os.path.join(wd, f"{nm}.pfidb"))
            log = os.path.join(wd, f"{nm}.out.log")
            dt = float(r_["dt"])
            steps = [float(b_) for _a, b_ in q.log_rows(log)]
            with open(pf_logs.kinsol_log_for(log)) as fh:
                hist = history_u(fh.read(), last_dt=(steps[-1] if steps else None))      # §8-7: the no-solve terminal step
            rec.update(name=nm, chunk=c, piece=_piece_of(p_, fine, c), parent=par, row_chunk=c, dt=dt,
                       cap=ph.rnd(float(durs[par]) * float(FH[arm])), r=p_["rej"], rung=p_["rung"], m=p_["m"], seed=float(db[IS]),
                       seed_str=db[IS], cap_str=db[MS], min_str=db[MN], steps=[float(b_) for _a, b_ in q.log_rows(log)],
                       last=float(pf_logs.last_dt(log)), complete=bool(pf_logs.phase_complete(log, dt)), blocks=[b_["kind"] for b_ in hist["blocks"]])
        except Exception as err:                                   # noqa: BLE001 -- recorded: the native run is unread
            rec["unread"] = repr(err)
        out.append(rec)
    return out


def _piece_of(p_, fine, c):
    """§8-8: a native run's physical piece: M45's piece, else the fine chunk's index within its parent."""
    return int(p_["piece"]) if p_.get("piece") is not None else int(fine[c]["i"])


def evaluations_u(wd, booked_names):
    """Review 2026-11-12 §6: every native evaluation the run wrote, with this package's identities (native_name) and the no-solve rule
    (history_u, the step table's last step): its chunk, rejections, piece, rung and dump retry, whether booked, its failed and bad blocks."""
    booked = set(booked_names or [])
    out = []
    for p_ in sorted(glob.glob(os.path.join(wd, "c*.pfidb"))):
        nm = os.path.basename(p_)[:-len(".pfidb")]
        dn = native_name(nm) or {}
        rec = dict(name=nm, k=dn.get("chunk"), r=dn.get("rej"), piece=dn.get("piece"), a=dn.get("rung"), m=dn.get("m"), booked=nm in booked,
                   n_fail=None, n_bad=None)
        if not dn:
            rec["unread"] = "the name does not parse"
            out.append(rec)
            continue
        try:
            log = os.path.join(wd, f"{nm}.out.log")
            st = [float(b_) for _a, b_ in q.log_rows(log)]
            with open(pf_logs.kinsol_log_for(log)) as fh:
                hh = history_u(fh.read(), last_dt=(st[-1] if st else None))
            if hh["blocks"]:
                rec.update(n_fail=sum(1 for b_ in hh["blocks"] if b_["kind"] == "failure"), n_bad=len(hh["bad"]), n_blocks=len(hh["blocks"]),
                           no_solve=len(hh.get("no_solve") or []))
            else:
                rec["unread"] = "no solve block (an empty history)"
        except OSError as err:
            rec["unread"] = repr(err)
        out.append(rec)
    return out


def _readable_u(rec, n_):
    ok = bool(isinstance(rec, dict) and rec.get("unread") is None and rec.get("idx") == n_ and rec.get("complete") is True and _finite(rec.get("seed"))
              and _finite(rec.get("dt")) and _finite(rec.get("last")) and _finite(rec.get("cap")) and rec.get("steps")
              and all(_finite(w_) and float(w_) > 0.0 for w_ in rec["steps"]) and isinstance(rec.get("blocks"), list))
    return ok and abs(float(rec["last"]) - float(rec["steps"][-1])) <= y.REL_EQ * max(abs(float(rec["last"])), abs(float(rec["steps"][-1])))


def chain_part_u(model, recs):
    """§3.4 (a): each booked native run against the arm's stage-A chain (W4b-2y's gate_A1) and its length against the chain's (1e-12 d)."""
    mc = list((model or {}).get("chunks") or [])
    recs = list(recs or [])
    n = len(mc)
    per = []
    for n_ in range(n):
        r_ = recs[n_] if n_ < len(recs) else None
        c = mc[n_]
        if r_ is None or not _readable_u(r_, n_):
            per.append(dict(idx=n_, state="unread", why=[str((r_ or {}).get("unread") or "no valid booked native run")]))
            continue
        if c.get("stall") or "steps" not in c:
            per.append(dict(idx=n_, state="unread", why=["the model has no accepted steps here"]))
            continue
        g = y.gate_A1(dict(chunks=[c]), [r_])
        dur_ok = abs(float(r_["dt"]) - float(c["dt"])) <= 1e-12
        why = list(g["why"]) + ([] if dur_ok else [f"length {r_['dt']!r} against the chain's {c['dt']!r}"])
        per.append(dict(idx=n_, state=("agree" if g["pass_"] and dur_ok else "depart"), why=why, length_differs=not dur_ok, carry_model=c.get("carry")))
    dep = [p_["idx"] for p_ in per if p_["state"] == "depart"]
    unread = [p_["idx"] for p_ in per if p_["state"] == "unread"]
    state = f"departs at native run {dep[0]}" if dep else ("unread" if unread else "agrees")
    extra = max(0, len(recs) - n)
    if extra and state == "agrees":
        state = "unread"
    return dict(state=state, first_departure=(dep[0] if dep else None), per=per, unread=unread, n=n, extra=extra)


def arith_part_u(recs, n):
    """§3.4 (b): each booked native run against the clock model given its own carry (the previous booked native run's printed last step,
    clamped to that run's length; the first run its own length / 5), its parent cap, stop, rung, dump retry and failed solves."""
    recs = list(recs or [])
    per = []
    for n_ in range(n):
        r_ = recs[n_] if n_ < len(recs) else None
        if r_ is None or not _readable_u(r_, n_):
            per.append(dict(idx=n_, state="unread", why=["no valid booked native run"]))
            continue
        if n_ == 0:
            carry = float(r_["dt"]) / 5.0
        elif _readable_u(recs[n_ - 1], n_ - 1):
            carry = min(float(recs[n_ - 1]["last"]), float(recs[n_ - 1]["dt"]))
        else:
            per.append(dict(idx=n_, state="unread", why=["the carry is not read"]))
            continue
        if any(b_ not in ("success", "failure") for b_ in r_["blocks"]):
            per.append(dict(idx=n_, state="unread", why=["a solver block does not parse"]))
            continue
        fails = [x for x, b_ in enumerate(r_["blocks"]) if b_ == "failure"]
        dt, a_, m_, cap = float(r_["dt"]), int(r_["rung"]), int(r_["m"]), float(r_["cap"])
        seed_exp, seed = y.seed_of(carry, dt, cap, a_, m_), float(r_["seed"])
        why = []
        if abs(seed - seed_exp) > y.SEED_TOL_D:
            why.append(f"the seed {seed!r} against M41''s {seed_exp!r}")
        if r_.get("cap_str") != repr(cap):
            why.append(f"MaxStep {r_.get('cap_str')} against {cap!r}")
        if r_.get("min_str") != repr(ph.rnd(seed * 1e-3)):
            why.append(f"MinStep {r_.get('min_str')}")
        st = [float(w_) for w_ in r_["steps"]]
        try:
            ck = y.clock(seed, cap, dt, min_step=ph.rnd(seed * 1e-3), dump=dt, fails=fails)
            exp = [y._pr(w_) for w_ in ck["dt"]]
            if len(st) != len(exp):
                why.append(f"{len(st)} steps against the clock's {len(exp)}")
            elif any(abs(a__ - b__) > y.REL_EQ * max(abs(a__), abs(b__)) for a__, b__ in zip(st, exp)):
                why.append("an accepted step differs from the clock's beyond 1e-06 relative")
            if len(r_["blocks"]) != int(ck["attempts"]):
                why.append(f"{len(r_['blocks'])} solver blocks against the clock's {ck['attempts']} solve attempts")
        except y.ClockError:
            why.append("the clock stops: the time increment is too small")
        per.append(dict(idx=n_, state=("mismatch" if why else "holds"), why=why, carry=carry, seed=seed, seed_expected=seed_exp, cap=cap,
                        rung=a_, m=m_, name=r_.get("name"), fails=fails, n=len(st)))
    mis = [p_["idx"] for p_ in per if p_["state"] == "mismatch"]
    unread = [p_["idx"] for p_ in per if p_["state"] == "unread"]
    state = f"mismatch at native run {mis[0]}, needs diagnosis" if mis else ("unread" if unread else "holds")
    if len(recs) > n and state == "holds":
        state = "unread"
    return dict(state=state, first_mismatch=(mis[0] if mis else None), per=per, unread=unread, n=n, extra=max(0, len(recs) - n))


def clock_reading_u(model, recs, evals, acceptance):
    """§3.4: the four parts per arm; "as predicted" = (a) agrees and (b) holds. A departure with the arithmetic holding is a host-step-
    sequence departure (§9-1), not a change of the coupling schedule."""
    a_ = chain_part_u(model, recs)
    b_ = arith_part_u(recs, a_["n"])
    c_ = z.failures_part(evals)
    n0 = a_["first_departure"]
    if a_["state"] == "agrees" and b_["state"] == "holds":
        label = "as predicted"
    elif b_["state"].startswith("mismatch"):
        label = f"an arithmetic mismatch at native run {b_['first_mismatch']}, needs diagnosis (the chain {a_['state']})"
    elif n0 is not None and b_["state"] == "holds":
        label = f"a realized host-step sequence departure at native run {n0}"
    elif n0 is not None:
        label = f"departs at native run {n0} (the arithmetic unread)"
    else:
        label = "unread"
    steps = int(sum(len(x["steps"]) for x in recs if isinstance(x, dict) and x.get("steps"))) if recs else None
    return dict(a=a_, b=b_, c=c_, d=acceptance, state=label, label=label, steps=steps,
                note="(b) holding shows consistency with the supplied carry, cap, rung, retry and failures; it names no cause (§9-1).")


def clock_vs(recs_x, recs_y, fine):
    """§3.4, §9-6: two arms' booked native runs compared by physical identity (parent, piece) and full step vectors, not by names."""
    out = []
    for n_ in range(max(len(recs_x or []), len(recs_y or []))):
        a_ = (recs_x or [])[n_] if n_ < len(recs_x or []) else None
        b_ = (recs_y or [])[n_] if n_ < len(recs_y or []) else None
        if not (_readable_u(a_, n_) and _readable_u(b_, n_)):
            out.append(dict(idx=n_, read=False))
            continue
        ida = (a_.get("parent"), a_.get("piece"))
        idb = (b_.get("parent"), b_.get("piece"))
        if ida != idb or [float(w_) for w_ in a_["steps"]] != [float(w_) for w_ in b_["steps"]] or a_["seed"] != b_["seed"]:
            out.append(dict(idx=n_, read=True, identity=[ida, idb], steps=[len(a_["steps"]), len(b_["steps"])], seeds=[a_["seed"], b_["seed"]]))
    return dict(differ=[x for x in out if x.get("read")], unread=[x["idx"] for x in out if not x.get("read")],
                read=sum(1 for n_ in range(min(len(recs_x or []), len(recs_y or []))) if _readable_u(recs_x[n_], n_) and _readable_u(recs_y[n_], n_)))


def m43_check_u(zz, substeps):
    """W4b-2j's strict M43 check with each booked chunk's own substeps (M44), the rules unchanged."""
    if not all(kk in zz for kk in j.M43_KEYS):
        return dict(present=False, pass_=False, chunks=0, n_extra=0, bad=["absent"])
    t, Vb = np.asarray(zz["times"], float), np.asarray(zz["V_seg"], float)
    mt, mV, off = np.asarray(zz["m43_t"], float), np.asarray(zz["m43_V"], float), np.asarray(zz["m43_off"], np.int64)
    n = int(t.size - 1)
    if len(substeps) < n:                                             # a stopped run's booked chunks are the schedule's first n
        return dict(present=True, pass_=False, chunks=0, n_extra=0, bad=[f"{len(substeps)} substep counts for {n} chunks"])
    bad, extra = [], []
    if off.size != n + 1 or off[0] != 0 or off[-1] != mt.size or mV.ndim != 2 or mV.shape[0] != mt.size or mV.shape[1] != Vb.shape[1]:
        return dict(present=True, pass_=False, chunks=0, n_extra=0, bad=[f"shape: offsets {off.size} for {n} chunks, V {mV.shape}"])
    for kk in range(n):
        sub = int(substeps[kk])
        s0, e0 = int(off[kk]), int(off[kk + 1])
        m_ = e0 - s0
        if m_ == sub + 2:
            extra.append(kk)
        elif m_ != sub + 1:
            bad.append([kk, "samples", m_])
            continue
        tt, VV = mt[s0:e0], mV[s0:e0]
        if not (np.all(np.isfinite(tt)) and np.all(np.isfinite(VV))):
            bad.append([kk, "nonfinite"])
            continue
        if VV[0].tobytes() != Vb[kk].tobytes():
            bad.append([kk, "first V"])
        if VV[-1].tobytes() != Vb[kk + 1].tobytes():
            bad.append([kk, "last V"])
        if tt[0] != t[kk] or not abs(tt[-1] - t[kk + 1]) <= j.TOL_T:
            bad.append([kk, "times", float(tt[0] - t[kk]), float(tt[-1] - t[kk + 1])])
        st, hh = np.diff(tt), (t[kk + 1] - t[kk]) / sub
        if np.any(st <= 0.0):
            bad.append([kk, "order"])
        elif np.any(np.abs(st[:-1] - hh) > j.TOL_STEP * hh) or st[-1] > hh * (1.0 + j.TOL_STEP):
            bad.append([kk, "steps"])
    return dict(present=True, pass_=bool(n and not bad), chunks=n, n_extra=len(extra), extra=extra[:20], bad=bad[:50], n_bad=len(bad))


# ==== §3.6, §9-8 the dense part (pure) =============================================================================================================
def dense_samples(m43_t, m43_V, m43_off, fine, substeps, N):
    """§9-8: each booked chunk's M43 samples by canonical ID (p, j): parent p, j = i x n + l for the chunk's local sample l = 1..n (i its
    index in the parent, n its substeps), plus (0, 0) at t = 0. N = n x (pieces per parent) is checked. An extra terminal sample is
    excluded and counted; a chunk with fewer samples has its missing IDs listed."""
    mt, mV, off = np.asarray(m43_t, float), np.asarray(m43_V, float), np.asarray(m43_off, np.int64)
    per_parent = {}
    for x in fine:
        per_parent[x["parent"]] = per_parent.get(x["parent"], 0) + 1
    ids, extra, missing, why = {}, 0, [], []
    for kk, x in enumerate(fine):
        n_, p_, i_ = int(substeps[kk]), int(x["parent"]), int(x["i"])
        if n_ * per_parent[p_] != int(N):
            why.append(f"chunk {kk}: {n_} substeps x {per_parent[p_]} pieces is not {N}")
            continue
        if kk + 1 >= off.size:
            missing += [(p_, i_ * n_ + l_) for l_ in range(1, n_ + 1)]
            continue
        s0, e0 = int(off[kk]), int(off[kk + 1])
        got = e0 - s0
        if got > n_ + 1:
            extra += got - (n_ + 1)
        loc = list(range(min(got, n_ + 1)))
        for l_ in loc:
            if l_ == 0 and kk > 0:
                continue
            key = (0, 0) if (l_ == 0 and kk == 0) else (p_, i_ * n_ + l_)
            ids[key] = (float(mt[s0 + l_]), np.asarray(mV[s0 + l_], float))
        if got < n_ + 1:
            missing += [(p_, i_ * n_ + l_) for l_ in range(got, n_ + 1)]
    return dict(ids=ids, extra=int(extra), missing=missing, why=why, N=int(N))


def canonical_time(durs, p, jj, N):
    return float(sum(float(x) for x in durs[:p])) + float(jj) * float(durs[p]) / float(N)


def dense_budget(series, t):
    """§3.6, §9-8: at an endpoint (within 1e-06 d) that endpoint's b; strictly between two, the smaller; before the first, the first's;
    after the last, the last's."""
    s_ = sorted((float(a_), float(b_)) for a_, b_ in series)
    for te, b_ in s_:
        if abs(t - te) <= TIME_TOL_D:
            return b_
    if t < s_[0][0]:
        return s_[0][1]
    for (t0, b0), (t1, b1) in zip(s_[:-1], s_[1:]):
        if t0 < t < t1:
            return min(b0, b1)
    return s_[-1][1]


def _dense_obs(Vrow, n_f):
    """V_F on each row and the total (m^3); depth on each row (mm, W4b-2a's rep_depth in m x 1e3) and its mean."""
    V19 = np.asarray(Vrow, float)[:N_ROWS]
    d = r_depth(V19, n_f) * 1e3
    out = {("V_F", rr): float(V19[rr]) for rr in range(N_ROWS)}
    out[("V_F", "total")] = float(V19.sum())
    out.update({("depth_mm", rr): float(d[rr]) for rr in range(N_ROWS)})
    out[("depth_mm", "mean")] = float(np.mean(d))
    return out


def r_depth(V, n_f):
    import w4b2a as a_
    return a_.rep_depth(V, n_f)


def dense_part(sx, sy, durs, bmap, frac, n_f, endpoints, pair="same", m43_ok=(True, True), N=40, values=False):
    """§3.6 as amended §9-8: X - Y on Y's canonical samples (Q_K against Q: Q's (p, j) with Q_K's (p, 2j)); the pair's times within 1e-06
    d; each observable against frac x b at the sample's canonical time (dense_budget over the endpoints' frozen b); 'pass', 'exceeds' or
    'incomplete' (strict M43 failing on a member, a time beyond 1e-06 d, a missing or unmatched sample)."""
    why = []
    if not (m43_ok[0] and m43_ok[1]):
        why.append(f"strict M43 fails or is unread on {'X' if not m43_ok[0] else 'Y'}")
    for nm, s_ in (("X", sx), ("Y", sy)):
        if s_.get("why"):
            why.append(f"{nm}: {s_['why'][:2]}")
        if s_.get("missing"):
            why.append(f"{nm}: {len(s_['missing'])} canonical samples missing")
    if why:
        return dict(state="incomplete", why=why, n_read=0, exceed=[], n_exceed=0, max_over_b=None)
    series = {}
    for (obs, rk, e), b_ in (bmap or {}).items():
        series.setdefault((obs, rk), []).append((float(e), float(b_)))
    exceed, n_read, best, at, align, off_max = [], 0, 0.0, None, 0, 0.0
    maxima, dvals = {}, {}
    ys = sorted(sy["ids"])
    prev = None
    for key in ys:
        xk = key if pair == "same" else (key[0], 2 * key[1])
        if xk not in sx["ids"]:
            why.append(f"no X sample for {key}")
            continue
        tx, Vx = sx["ids"][xk]
        ty, Vy = sy["ids"][key]
        off = abs(tx - ty)
        off_max = max(off_max, off)
        if off > TIME_TOL_D:
            why.append(f"the times at {key} differ by {off:.3e} d")
            continue
        tc = 0.0 if key == (0, 0) else canonical_time(durs, key[0], key[1], N)
        ox, oy = _dense_obs(Vx, n_f), _dense_obs(Vy, n_f)
        po = None if prev is None else _dense_obs(sy["ids"][prev][1], n_f)
        dt_prev = None if prev is None else abs(ty - sy["ids"][prev][0])
        for ok_, xv in ox.items():
            if ok_ not in series:
                continue
            b_ = dense_budget(series[ok_], tc)
            d = xv - oy[ok_]
            ob = abs(d) / b_
            n_read += 1
            if ok_ not in maxima or ob > maxima[ok_][0]:
                maxima[ok_] = (ob, tc)
            if values:
                dvals[(ok_[0], ok_[1], key)] = (d, b_)
            if ob > best:
                best, at = ob, [ok_[0], ok_[1], list(key), tc]
            if po is not None and dt_prev:
                est = abs(oy[ok_] - po[ok_]) * off / dt_prev
                if abs(abs(d) - frac * b_) <= est:
                    align += 1
            if abs(d) > frac * b_:
                exceed.append(dict(obs=ok_[0], row=ok_[1], id=list(key), t=tc, d=d, b=b_, over_b=ob))
        prev = key
    if why:
        return dict(state="incomplete", why=why[:10], n_read=n_read, exceed=exceed[:50], n_exceed=len(exceed), max_over_b=best, at=at)
    out = dict(state=("exceeds" if exceed else "pass"), why=[], n_read=len(ys), n_values=n_read, exceed=exceed, n_exceed=len(exceed),
               max_over_b=best, at=at, alignment_sensitive=align, offset_max_d=off_max, extra=(sx.get("extra"), sy.get("extra")), frac=frac,
               maxima=[[o_, r_, t_, ob] for (o_, r_), (ob, t_) in sorted(maxima.items(), key=lambda x: str(x[0]))])
    if values:
        out["values"] = dvals
    return out


def bmap_of(items, arm):
    """The frozen V_F and depth budgets by (observable, row or total/mean, endpoint) from the reference member's comparable items."""
    out = {}
    for x in items or []:
        if not x.get("comparable") or x.get("id") not in ("V_F", "depth_mm") or not x.get("b"):
            continue
        rk = x["row"] if x["level"] == "row" else x["level"]
        out[(x["id"], rk, str(x["e"]))] = float(x["b"])
    return out


# ==== §3.5, §9-7, §9-9, §9-10 the comparisons, the envelope, the dominance and the trend (pure) ========================================
def screen_frac(items_x, acc_x, x, D_x, items_y, acc_y, y_, D_y, keys, frac):
    """W4b-2k's screen with the comparison's frac passed to W4b-2h's compare; 'incomplete' when D fails on a member."""
    g = h.compare(items_x, acc_x, x, items_y, acc_y, y_, keys, frac=frac)
    bad = [nm for nm, D in ((x, D_x), (y_, D_y)) if D is not None and not D.get("pass_")]
    if bad:
        g = dict(g, state="incomplete", why=list(g["why"]) + [f"{nm}: D fails" for nm in bad])
    return g


def combine(obs, dense):
    if "incomplete" in (obs, dense) or obs is None or dense is None:
        return "incomplete"
    return "exceeds" if "exceeds" in (obs, dense) else "pass"


def margin_map(sources, required=None):
    """§9-9: m(o, r) = the largest |d|/b on observable o and row r over all times among the four checks; its contributor and time. With
    `required` (review 2026-11-12 §2): a key on which a required contributor has no finite value has m None and lists it as missing."""
    out, have = {}, {}
    for nm, rows in (sources or {}).items():
        for obs, rk, t, ob in rows or []:
            if not _finite(ob):
                continue
            key = (obs, rk)
            have.setdefault(key, set()).add(nm)
            if key not in out or float(ob) > out[key]["m"]:
                out[key] = dict(m=float(ob), by=nm, t=t)
    if required:
        for key in list(out):
            miss = [nm for nm in required if nm not in have.get(key, set())]
            if miss:
                out[key] = dict(m=None, by=None, t=None, missing=miss, partial=out[key])
    return out


def envelope(exceed, mm):
    """§9-9: each exceedance 'beyond the envelope' when |d|/b > 1 + m(o, r), else 'not separable under this screen' (also when m is not
    readable); the reading 'pass', 'beyond the envelope' or 'within the envelope'."""
    beyond, within = [], []
    for x in exceed or []:
        m_ = (mm or {}).get((x["obs"], x["row"]))
        if m_ is not None and m_.get("m") is not None and float(x["over_b"]) > 1.0 + m_["m"]:
            beyond.append(dict(x, m=m_["m"], m_by=m_["by"], m_t=m_["t"]))
        else:
            within.append(dict(x, m=(None if m_ is None else m_.get("m")), m_by=(None if m_ is None else m_.get("by")), m_t=(None if m_ is None else m_.get("t"))))
    reading = "pass" if not (beyond or within) else ("beyond the envelope" if beyond else "within the envelope")
    return dict(reading=reading, beyond=beyond, within=within, n_beyond=len(beyond), n_within=len(within))


def local_margin(sources, required=("Kp", "Kpp", "IQ", "TQ")):
    """Review 2026-11-12 §1 (§9-9's time-local envelope): per (observable, row, window), the largest |d|/b among the four checks in that
    window; None when a required contributor has no value there."""
    have, best = {}, {}
    for nm, rows in (sources or {}).items():
        for obs, rk, t, ob in rows or []:
            if not _finite(ob):
                continue
            key = (obs, rk, t)
            have.setdefault(key, set()).add(nm)
            best[key] = max(best.get(key, float("-inf")), float(ob))
    return {kk: (w_ if all(nm in have[kk] for nm in required) else None) for kk, w_ in best.items()}


def ratios_by_obs(members):
    """Review 2026-11-12 §11: |Q - H| / |H - C| by observable (members: (obs, row, hc, qh)): n, minimum, median, maximum."""
    by = {}
    for obs, _rk, hc, qh in members or []:
        if hc:
            by.setdefault(obs, []).append(abs(float(qh)) / abs(float(hc)))
    return {o_: dict(n=len(v_), min=float(min(v_)), median=float(np.median(v_)), max=float(max(v_))) for o_, v_ in by.items()}


def dense_split_check(hc_vals, rc_vals, hr_vals, vals):
    """Review 2026-11-12 §1, §9-10: on every dense quantity and sample, |(R_RC + R_HR) - S_HC| <= 1e-12 x max(|C|, |H|, |R_h|) + 1e-15 x b."""
    bad, worst, n = [], 0.0, 0
    for key, (d_hc, b_) in (hc_vals or {}).items():
        if key not in rc_vals or key not in hr_vals or key not in (vals or {}):
            bad.append(dict(key=str(key), why="missing"))
            continue
        c_, h_, rh_ = vals[key]
        err = abs((rc_vals[key][0] + hr_vals[key][0]) - d_hc)
        worst, n = max(worst, err), n + 1
        if err > 1e-12 * max(abs(c_), abs(h_), abs(rh_)) + 1e-15 * abs(b_):
            bad.append(dict(key=str(key), err=err))
    return dict(pass_=bool(n and not bad), n=n, max_abs=worst, bad=bad[:20], n_bad=len(bad))


def first_nonzero(values, scale):
    """Review 2026-11-12 §1 (§9-11): the first index whose |value| exceeds 1e-12 of its scale (relative), or None."""
    for n_, (w_, sc) in enumerate(zip(values, scale)):
        if _finite(w_) and abs(float(w_)) > 1e-12 * max(abs(float(sc)), 1e-300):
            return n_
    return None


def dominance(pairs):
    """§9-10: the descriptive dominance convention over (s_r, s_c) pairs."""
    n = len(pairs or [])
    if n == 0:
        return "not read (empty)"
    nc = sum(1 for sr, sc in pairs if abs(sc) >= 2.0 * abs(sr))
    nr = sum(1 for sr, sc in pairs if abs(sr) >= 2.0 * abs(sc))
    if 3 * nc >= 2 * n and 3 * nr < 2 * n:
        return "coupling-led"
    if 3 * nr >= 2 * n and 3 * nc < 2 * n:
        return "restart-led"
    return "mixed"


def package_label(a_, b_):
    empty = ("not read (empty)",)
    if a_ in empty and b_ in empty:
        return "not read (empty)"
    if a_ in empty:
        return b_
    if b_ in empty:
        return a_
    return a_ if a_ == b_ else "mixed"


def trend_member(hc, qh, b_):
    sg = lambda w_: (w_ > 0) - (w_ < 0)                                     # noqa: E731
    if sg(qh) == -sg(hc) and sg(qh) != 0 and abs(qh) > b_ / 3.0:
        return "reversing"
    if abs(qh) < abs(hc) and (sg(qh) == sg(hc) or abs(qh) <= b_ / 3.0):
        return "decreasing"
    return "not decreasing"


def trend_pop(labels):
    n = len(labels or [])
    if n == 0:
        return "not read (empty)"
    nd = sum(1 for x in labels if x == "decreasing")
    nrev = sum(1 for x in labels if x == "reversing")
    if 20 * nd >= 19 * n and nrev == 0:
        return "decreasing"
    return f"not decreasing ({n - nd} of {n}; {nrev} reversing)"


def split_ok(c, h, rh, b, s_hc=None):
    s_hc = (h - c) if s_hc is None else s_hc
    return abs(((rh - c) + (h - rh)) - s_hc) <= 1e-12 * max(abs(c), abs(h), abs(rh)) + 1e-15 * abs(b)


# ==== §3.9, §9-11 the boundary diagnostic; §3.3 R_h's piece identities (pure) =================================================================
def boundary_diag(ckx, cky, sump, area):
    """§9-11 at one coarse boundary, X - Y: the largest |dpsi| over the domain and the sump columns (m); the sump pond (L); the pending
    delivery and its largest segment (L); the host source totals and runoff (L)."""
    if abs(float(ckx["t"]) - float(cky["t"])) > 1e-9:
        raise ValueError(f"the checkpoints are not at the same boundary: {ckx['t']!r}, {cky['t']!r}")
    hx, hy = ckx["host"], cky["host"]
    dp = np.asarray(hx["press"], float) - np.asarray(hy["press"], float)
    sp = max((float(np.max(np.abs(dp[:, jj, ii]))) for jj, ii in sump), default=0.0)
    pend = {s_: 1000.0 * (float(ckx["removed_prev"].get(s_, 0.0)) - float(cky["removed_prev"].get(s_, 0.0))) for s_ in set(ckx["removed_prev"]) | set(cky["removed_prev"])}
    pond = 1000.0 * float(area) * float(sum(float(np.asarray(hx["pond"], float)[c_]) - float(np.asarray(hy["pond"], float)[c_]) for c_ in sump))
    return dict(t=float(ckx["t"]), press_max_m=float(np.max(np.abs(dp))), sump_press_max_m=sp, pond_L=pond, pending_L=float(sum(pend.values())),
                pending_seg_max_L=float(max((abs(w_) for w_ in pend.values()), default=0.0)),
                source_total_L=1000.0 * (float(hx["source_total"]) - float(hy["source_total"])),
                source_booked_L=1000.0 * (float(hx["source_booked"]) - float(hy["source_booked"])),
                runoff_L=1000.0 * (float(hx["runoff_out"]) - float(hy["runoff_out"])))


def piece_identities(evs):
    """§3.3: R_h's two pieces of every evaluation have byte-identical source fields (or neither has one) and tile the chunk in base units."""
    bad = []
    for e in evs or []:
        if e.get("f0") is None or e.get("f1") is None:
            if not (e.get("f0") is None and e.get("f1") is None and e.get("no_source")):
                bad.append(dict(ev=e.get("ev"), why="a piece's source field is missing"))
                continue
        elif e["f0"] != e["f1"]:
            bad.append(dict(ev=e.get("ev"), why="the pieces' source fields differ"))
            continue
        if int(e["d0"]) + int(e["d1"]) != int(e["dt"]) or int(e["d0"]) != int(e["dt"]) // 2:
            bad.append(dict(ev=e.get("ev"), why="the pieces do not tile the chunk as halve() does"))
    return dict(pass_=bool(evs) and not bad, n=len(evs or []), bad=bad[:20], n_bad=len(bad))


# ==== §9-13 the decision: layers and precedence (pure) =====================================================================================
def decision_u(st):
    """§9-13: validity, the raw screens, the limits, the next-step hypothesis (the first matching row). The package is complete when every
    registered piece is complete and no audit is open."""
    va = st.get("validity") or {}
    audits = list(st.get("audits") or [])
    q_ = dict(S_HC=st.get("S_HC"), S_QH=st.get("S_QH"), I_Q=st.get("I_Q"), T_Q=st.get("T_Q"), R_RC=st.get("R_RC"), R_HR=st.get("R_HR"))
    env = st.get("env") or {}

    def row(rw, reading, nxt):
        complete = bool(all(x == True for x in va.values()) and all((st.get("complete") or {}).values())   # noqa: E712
                        and all(x in ("pass", "exceeds") for x in q_.values()) and not audits)
        return dict(row=rw, reading=reading, next=nxt, complete=complete, audits=audits, raw=q_, env=env,
                    trend=st.get("trend"), dominance=st.get("dominance"))
    if va.get("binding") is False:
        return row("not current", "the binding fails: no current decision; the earlier readings stay historical", "resolve the binding")
    if va.get("I") is False:
        return row("incomplete (I)", "gate I fails: no fine-arm evidence", "resolve gate I")
    miss = [x_ for x_ in ("B", "A", "I") if va.get(x_) is not True]           # review 2026-11-12 §2: missing validity is not validity
    if va.get("binding") is not None and va.get("binding") is not True:
        miss.append("binding")
    if miss:
        return row(f"incomplete (validity: {', '.join(miss)})", "a validity stage fails or is unread", "resolve it")
    if "incomplete" in (q_["S_HC"], q_["S_QH"]) or None in (q_["S_HC"], q_["S_QH"]):
        return row("incomplete", "no schedule reading", "resolve the run, acceptance, meter or reader problem")
    ehc, eqh = env.get("S_HC"), env.get("S_QH")
    inner = [nm for nm in ("I_Q", "T_Q") if q_[nm] == "exceeds"]
    unread = [nm for nm in ("I_Q", "T_Q") if q_[nm] not in ("pass", "exceeds")]
    if q_["S_HC"] == "pass" and q_["S_QH"] == "pass":
        if unread:
            return row("pass, inner steps or tolerance unread", f"the schedule screens pass; {', '.join(unread)} unread: the fine-schedule checks "
                       "are not established", "resolve the unread check first")
        if not inner:
            return row("pass", "the 80-chunk interval passes the coupling screen at C'; C''s inner steps and tolerance pass at Q (a screened "
                       "working configuration, not a qualified one)",
                       "an adequacy review of the named storage and exit decisions (W4b-2v record §15.5) before any physical construction change")
        if inner == ["T_Q"]:
            return row("pass, tolerance unresolved", "the schedule screens pass; the tolerance is unresolved at b/3 on Q", "a tolerance registration on the fine schedule")
        if inner == ["I_Q"]:
            return row("pass, inner steps unresolved", "the schedule screens pass; the inner steps are unresolved at b/3 on Q", "an inner-step registration on the fine schedule")
        return row("pass, inner steps and tolerance unresolved", "the schedule screens pass; the inner steps and the tolerance are unresolved at b/3 on Q",
                   "an inner-step and a tolerance registration on the fine schedule")
    if q_["S_HC"] == "exceeds" and ehc == "beyond the envelope":
        tr, dm = str(st.get("trend") or "not read"), str(st.get("dominance") or "not read")
        if tr == "decreasing":
            if dm == "restart-led":
                nxt = "a registered carry-rule package (R3 or a floor, with its own admissibility) on the fine schedule"
            elif dm == "coupling-led":
                nxt = "a coupling-method package, or a finer schedule at the listed windows only"
            else:
                nxt = "both a carry-rule and a coupling-method package named; no selection"
            return row("too coarse, decreasing", "the 80-chunk interval is too coarse for the listed items; the change decreases", nxt)
        return row("too coarse, no trend", "no trend claim at the quarter", "localize with the boundary diagnostic first; no schedule chosen")
    if q_["S_HC"] == "exceeds":
        return row("not separable", "raw exceedances within the registered empirical sensitivity envelope: not separable under this screen",
                   "the check whose margin contributes is registered first (inner steps or tolerance)")
    if q_["S_HC"] == "pass" and q_["S_QH"] == "exceeds":
        if eqh == "beyond the envelope":
            return row("later sensitivity", "the coarse-to-half screen did not reveal the later sensitivity; this alone is no evidence of a "
                       "reversal (same-sign differences can grow)", "localize; no schedule chosen")
        return row("not separable", "S_QH's raw exceedances are within the envelope", "the check whose margin contributes is registered first")
    return row("unread", "no row matches", "an audit")


# ==== §1, §9-16, §9-17 the binding, the power, the disk ==============================================================================================
EXE_KEYS = z.EXE_KEYS
RUNS_ROOT = os.path.realpath(os.path.expanduser("~/parflow-runs"))


def inventory(paths):
    """§9-16, review 2026-11-12 §2: the expected files with their sha256; a file absent when the inventory is made is recorded (None),
    never skipped, so verification fails on it."""
    ps = [os.path.realpath(p_) for p_ in paths]
    have = z.hash_files([p_ for p_ in ps if os.path.isfile(p_)])
    return dict(files={p_: have.get(p_) for p_ in ps}, at=time.strftime("%Y-%m-%dT%H:%M:%S"))


def inventory_verify(inv):
    fs = dict((inv or {}).get("files") or {})
    missing = sorted(p_ for p_ in fs if fs[p_] is None or not os.path.isfile(p_))
    now = z.hash_files([p_ for p_ in fs if p_ not in missing])
    changed = sorted(p_ for p_, s_ in now.items() if s_ != fs[p_])
    why = (["the inventory is empty"] if not fs else []) + ([f"{len(changed)} changed (first {changed[0]})"] if changed else []) + \
          ([f"{len(missing)} missing (first {missing[0]})"] if missing else [])
    return dict(pass_=not why, why=why, changed=changed, missing=missing, n=len(fs))


def reconcile_decision(dec, elig):
    """Review 2026-11-12 §2: a decision is current only when every eligibility record it depends on reads True (B3, A, I2, N, E); else 'not
    current', with the decision kept as historical."""
    bad = sorted(kk for kk, w_ in (elig or {}).items() if w_ is not True)
    if bad or not elig:
        return dict(row="not current", reading=f"an eligibility record is not current: {bad}", complete=False, historical=dec, why=bad)
    return dict(dec or {})


def _disk_free_gb(path):
    p_ = path
    while not os.path.exists(p_):
        p_ = os.path.dirname(p_) or "/"
    return shutil.disk_usage(p_).free / 1e9


def _disk_ok(out):
    gb = _disk_free_gb(out)
    return dict(pass_=bool(gb >= DISK_MIN_GB), free_gb=gb, min_gb=DISK_MIN_GB)


def power():
    return i.power()


def _power_gate(deviation, log):
    p_ = power()
    log(f"  power: {p_['source']} ({p_['text'].splitlines()[-1].strip() if p_['text'] else ''})")
    if p_["source"] != "AC" and not deviation:
        raise SystemExit("not on AC power: a launch on battery needs a W4b-2u §8 deviation first (--battery-deviation, §1)")
    return dict(p_, deviation=deviation)


def provenance():
    p_ = h.provenance()
    p_["run_path_status"] = [x for x in h._git("status", "--porcelain", "--", *RUN_PATH).splitlines() if x.strip()]
    p_["driver_sha256"] = z._sha_file(os.path.abspath(__file__))
    p_["threads"] = {kk: os.environ.get(kk) for kk in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS")}
    p_["argv"] = list(sys.argv)
    p_["caffeinate"] = _caffeinated()
    return p_


_ASSERT = re.compile(r"on behalf of '[^']*' \(pid (\d+)\)")


def _assertion_for(pid, text):
    """§8-8: macOS caffeinate runs as a child of the command and asserts "on behalf of" its pid (`pmset -g assertions`)."""
    pids = [int(x) for x in _ASSERT.findall(text or "")]
    return dict(asserted=bool(int(pid) in pids), pids=pids[:10])


def _caffeinated():
    """§1, §8-8: the sleep assertion made on behalf of this process (pmset -g assertions), and the parent process chain."""
    try:
        import subprocess
        pa = _assertion_for(os.getpid(), subprocess.run(["pmset", "-g", "assertions"], capture_output=True, text=True).stdout)
        pid, chain = os.getpid(), []
        for _ in range(6):
            o_ = subprocess.run(["ps", "-o", "ppid=,command=", "-p", str(pid)], capture_output=True, text=True).stdout.strip()
            if not o_:
                break
            ppid, cmd = o_.split(None, 1)
            chain.append(cmd)
            pid = int(ppid)
            if pid <= 1:
                break
        return dict(asserted=pa["asserted"], assertion_pids=pa["pids"], chain=chain[:6], numpy_config=_numpy_threads(), cpu_count=os.cpu_count())
    except Exception as err:                                       # noqa: BLE001 -- recorded
        return dict(asserted=None, error=repr(err))


def _numpy_threads():
    """Review 2026-11-12 §13: numpy's BLAS build (its thread settings are not otherwise controlled here)."""
    try:
        cfg = np.show_config(mode="dicts")
        return {kk: cfg.get("Build Dependencies", {}).get(kk, {}).get("name") for kk in ("blas", "lapack")}
    except Exception as err:                                       # noqa: BLE001 -- recorded
        return dict(error=repr(err))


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


def comparator_files(extra=()):
    """§1, §9-16: every regular file of H32''s and K''s and K'''s run and meter directories and the top-level records, and the files the
    readers opened in the dry read (outside this package's archive)."""
    dirs = [os.path.join(SRC_K, x) for x in ("H32p", "M_H32p")] + [os.path.join(SRC_Z, x) for x in ("Kp", "Kpp", "M_Kp", "M_Kpp")]
    fs = set()
    for d_ in dirs:
        for dp, _dn, fn in os.walk(d_):
            fs |= {os.path.join(dp, f_) for f_ in fn if os.path.isfile(os.path.join(dp, f_)) and not os.path.islink(os.path.join(dp, f_))}
    for pat in (os.path.join(SRC_K, "W4b2k_*.json"), os.path.join(SRC_K, "*_meter.npz"), os.path.join(SRC_Z, "W4b2z_*.json"), os.path.join(SRC_Z, "*_meter.npz")):
        fs |= set(glob.glob(pat))
    out_root = os.path.realpath(OUT) + os.sep
    fs |= {p_ for p_ in extra if os.path.isfile(p_) and not os.path.realpath(p_).startswith(out_root) and os.path.realpath(p_) != os.path.realpath(A_PATH)}
    return sorted(os.path.realpath(p_) for p_ in fs)


def dry_read_paths():
    """The files under ~/parflow-runs the twin-side readers open (an `open` hook around _twin_side)."""
    import builtins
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


def generated_inputs(out, arms):
    """§9-16: every generated input a reader consumes (relative to `out`): the stage records, the coupled archives, iterates, the meters,
    every checkpoint and every deck, log, KINSOL log, press output and source file."""
    rel = [f"{STAGE_JSON[x]}.json" for x in ("A", "N", "I") if os.path.exists(os.path.join(out, f"{STAGE_JSON[x]}.json"))]
    for a_ in arms:
        rel += [f"{STAGE_JSON[a_]}.json", f"{_m_key(a_)}.json", f"M_{a_}_meter.npz", f"{_m2_key(a_)}.json", f"M2_{a_}_meter.npz",
                f"{a_}/coupled.npz", f"{a_}/iterates.json"]
        rel += sorted(os.path.relpath(p_, out) for pat in ("c*.pfidb", "c*.out.log", "c*.out.kinsol.log", "c*.out.press.00001.pfb", "src*.pfb",
                                                           "checkpoints/c*.npz") for p_ in glob.glob(os.path.join(out, a_, pat)))
    return {os.path.relpath(p_, out): s_ for p_, s_ in z.hash_files([os.path.join(out, p_) for p_ in rel if os.path.isfile(os.path.join(out, p_))]).items()}


def _require_manifest(out, stage):
    """§1, §9-16, §8-5: B2's manifest verifies, and git HEAD, the run path's status and the driver's sha256 equal B2's; otherwise the stage
    refuses."""
    B = fl._load_json(out, STAGE_JSON[B_KEY]) or {}
    Mf = B.get("manifest")
    if not Mf:
        raise SystemExit(f"{stage} refuses: B recorded no manifest (§1)")
    v_ = z.manifest_verify(Mf)
    if not v_["pass_"]:
        raise SystemExit(f"{stage} refuses: the manifest frozen at B does not verify (§1): {v_['why'][:3]}")
    b_, p_ = B.get("provenance") or {}, provenance()
    for kk in ("git_head", "run_path_status", "driver_sha256"):
        if b_.get(kk) != p_.get(kk):
            raise SystemExit(f"{stage} refuses: {kk} differs from B's record (§1): B {b_.get(kk)}, now {p_.get(kk)}")
    return dict(pass_=True, n=v_["n"], at=v_["at"])


def _save(out, key, rec):
    j._save(out, key, rec)


def _b_passed(out):
    B = fl._load_json(out, STAGE_JSON[B_KEY])
    if B is None or not B.get("all_pass"):
        raise SystemExit(f"{B_KEY} has not passed: nothing runs (prereg §1, §8-5)")
    return B


def _shared_since(rev):
    """§8-5: the shared run-path files changed since `rev` (this driver aside)."""
    return [x for x in h._git("diff", "--name-only", str(rev), "--", *RUN_PATH).splitlines() if x.strip() and not x.endswith("w4b2u.py")]


def _need_pass(out, key, label):
    R_ = fl._load_json(out, STAGE_JSON[key])
    if R_ is None or R_.get("pass_") is not True:
        raise SystemExit(f"{label} has not passed: this stage does not run (prereg §1, §9-18)")
    return R_


# ==== the stages ==========================================================================================================================
def _b_jobs(key):
    """B, B4 (the shared host changed in the landed-review integration) and B5 (§8-9) run every suite; B2 and B3 the test files only."""
    net_dir = os.path.join(REPO, "network")
    jobs = [("U", net_dir, list(TESTS))]
    if key in ("B", "B4", "B5"):
        jobs += [("network", net_dir, ["tests", "--ignore=tests/test_w4b2u.py"] + [f"--ignore={t_}" for t_ in TESTS[1:]]), ("cases", HERE, ["."])]
    return jobs


def stage_B(out, log=print, deviation=None, key="B"):
    """§2.6: the test files and the network and cases suites (shared code changed: coupler, host, w4b_ladder); then the manifest.
    §8-5: B2 runs the test files only, after checking that the shared run path is unchanged since B (B's suite results stand)."""
    import subprocess
    import xml.etree.ElementTree as ET
    import concurrent.futures as cf
    pw = _power_gate(deviation, log)
    j._refuse(out, STAGE_JSON[key])
    os.makedirs(out, exist_ok=True)
    shared = None
    if key in ("B2", "B3"):
        B0 = fl._load_json(out, STAGE_JSON["B"])
        if B0 is None or not B0.get("all_pass"):
            raise SystemExit(f"B has not passed: {key} needs the registered B (§8-5, §8-7)")
        shared = _shared_since((B0.get("provenance") or {}).get("git_head"))
        if shared:
            raise SystemExit(f"{key} refuses: shared code changed since B ({shared[:3]}): the network and cases suites must run again (§8-5)")
    prov = provenance()
    net_dir = os.path.join(REPO, "network")
    t0 = time.perf_counter()

    bkey = key

    def suite(key_, cwd, args):
        xml = os.path.join(out, f"{bkey}_{key_}_junit.xml")
        if os.path.exists(xml):
            raise SystemExit(f"{xml} exists (immutable)")
        p_ = subprocess.run([sys.executable, "-m", "pytest", "-p", "no:cacheprovider", f"--junitxml={xml}"] + args, cwd=cwd, capture_output=True, text=True)
        cases = {}
        for tc in ET.parse(xml).getroot().iter("testcase"):
            st = ("failed" if tc.find("failure") is not None or tc.find("error") is not None else ("skipped" if tc.find("skipped") is not None else "passed"))
            cases[f"{tc.get('classname')}::{tc.get('name')}"] = st
        counts = {x: sum(1 for w_ in cases.values() if w_ == x) for x in ("passed", "failed", "skipped")}
        return key_, dict(returncode=p_.returncode, counts=counts, failed=[x for x, w_ in cases.items() if w_ == "failed"], tail=p_.stdout.splitlines()[-3:],
                          cases=(cases if key_ == "U" else None), wall_s=time.perf_counter() - t0)
    jobs = _b_jobs(key)
    with cf.ThreadPoolExecutor(max_workers=len(jobs)) as ex:
        res = dict(f_.result() for f_ in [ex.submit(suite, *jb) for jb in jobs])
    for x, w_ in res.items():
        log(f"  B {x}: {w_['counts']}; rc {w_['returncode']}; {w_['wall_s']:.0f} s")
    u_ = res["U"]
    tests_pass = bool(all(w_["returncode"] == 0 and w_["counts"]["failed"] == 0 for w_ in res.values()) and u_["counts"]["skipped"] == 0 and u_["cases"])
    mf, err = None, None
    try:
        for a_ in (TWIN,) + ARMS:                                  # every lazily imported module of the launch path is loaded
            capture_call(a_)
        dry = dry_read_paths()
        src = source_files()
        rel = [os.path.relpath(p_, REPO) for p_ in src]
        dirty = [x for x in h._git("status", "--porcelain", "--", *rel).splitlines() if x.strip()]
        A = json.load(open(A_PATH))
        arch = json.load(open(os.path.join(SRC_K, "W4b2k_H32p.json")))
        mf = z.build_manifest(src, comparator_files(dry), A_PATH, {kk: (arch.get("provenance") or {}).get(kk) for kk in EXE_KEYS}, y.input_binding(A))
        mf.update(dirty=dirty, dry_read=dry)
        if dirty:
            mf["pass_"] = False
            mf["why"].append(f"the source closure is not clean in git: {dirty[:5]}")
    except Exception as e_:                                        # noqa: BLE001 -- recorded: B fails
        err = repr(e_)
    rec = dict(prereg=PREREG, power=pw, power_end=power(), provenance=prov, wall_s=time.perf_counter() - t0, results=res, tests_pass=tests_pass,
               manifest=mf, manifest_error=err, all_pass=bool(tests_pass and mf and mf.get("pass_")), stage=key, shared_since_B=shared,
               post_hoc=(POST_HOC if key == "B2" else (POST_HOC_7 if key == "B3" else ("the landed-review integration" if key == "B4" else (POST_HOC_9 if key == "B5" else None)))))
    _save(out, STAGE_JSON[key], rec)
    log(f"  {key}: tests {tests_pass}; manifest {(mf or {}).get('pass_')} ({(mf or {}).get('n_source')} source, {(mf or {}).get('n_comparators')} "
        f"comparator files; {(mf or {}).get('why')}; {err}); all pass {rec['all_pass']}; {rec['wall_s']:.0f} s")
    if not rec["all_pass"]:
        raise SystemExit(f"{key} failed: nothing runs (prereg §1)")


def stage_A(out, log=print):
    """§1 A: archive only."""
    j._refuse(out, STAGE_JSON["A"])
    _b_passed(out)
    mv = _require_manifest(out, "A")
    t0 = time.perf_counter()
    A = json.load(open(A_PATH))
    S = stage_A_compute(A)
    twin = [float(x) for x in k._arm_record(TWIN)["schedule"]]
    if [y.units(x) for x in twin] != [y.units(x) for x in S.get("durations") or []]:
        S["pass_"] = False
        S.setdefault("why", []).append("H32''s record schedule differs from W4b2y_A's durations")
    rec = dict(prereg=PREREG, manifest_check=mv, A_sha256=z._sha_file(A_PATH), wall_s=time.perf_counter() - t0, **S)
    _save(out, STAGE_JSON["A"], rec)
    log(f"  A: pass {rec['pass_']}; A-I {rec.get('A_I')}; steps {[(a_, (rec.get('chains') or {}).get(a_, {}).get('steps')) for a_ in ARMS]}; {rec.get('why')}")


# ==== §9-3 stage N: M45's native equivalence ==========================================================================================================
def n_compare(a, b):
    """§9-3: the same press outputs (bytes), the same step tables, and M45's removed, inflow, source_total and source_booked equal to the
    two native runs' sums (relative 1e-12)."""
    why = []
    if len(a["press"]) != len(b["press"]) or any(x != y_ for x, y_ in zip(a["press"], b["press"])):
        why.append("a press output differs")
    if json.dumps(a["steps"]) != json.dumps(b["steps"]):
        why.append("a step table differs")
    for f in ("removed", "inflow"):
        xa, xb = np.asarray(a[f], float), np.asarray(b[f], float)
        if xa.shape != xb.shape or not np.allclose(xa, xb, rtol=1e-12, atol=0.0):
            why.append(f"{f} differs")
    for f in ("source_total", "source_booked"):
        if abs(float(a[f]) - float(b[f])) > 1e-12 * max(abs(float(a[f])), abs(float(b[f])), 1e-300):
            why.append(f"{f} differs")
    return dict(pass_=not why, why=why)


def _n_fields(cfg, case):
    """§9-3: the prescribed fields (stated literals): N0 rain on (0.5 m/d), N74 rain off; a drain deviation on the sump cells; a nonzero
    subsurface source in the band at three sump cells, zero elsewhere."""
    top = np.full((cfg.ny, cfg.nx), 0.5 if case == "N0" else 0.0)
    for c_ in cfg.sump_cells:
        top[c_] -= 0.05 if case == "N0" else 0.02
    src = np.zeros((cfg.nz, cfg.ny, cfg.nx))
    band = cfg.band_layers()
    for (jj, ii) in cfg.sump_cells[:3]:
        src[band, jj, ii] = 1e-3
    return top, src


def _n_case(nd, case, log=print):
    import w4b2 as w2
    import w4b2c as c2
    import w4b1dd_diag as dd
    win = c2._win("fo")
    psi, cfg, _S, _kw = w2.v4_kw("loam", "dry", win["kind"], "L1")
    sched = [float(x) for x in k._arm_record(TWIN)["schedule"]]
    ch = 0 if case == "N0" else 74
    dt = sched[ch]
    da, db = os.path.join(nd, case, "M45"), os.path.join(nd, case, "two")
    for d_ in (da, db):
        os.makedirs(d_)
    mk = lambda d_, sp: ph.ParFlowHost(cfg, d_, ic=("const", psi), tol_factor=TOL["Cid"], max_step_frac=FH["Cid"],   # noqa: E731
                                        **({} if sp == 1 else dict(restart_split=sp)))
    ha, hb = mk(da, 2), mk(db, 1)
    if case == "N74":
        ck = dd.load_ck(os.path.join(SRC_K, TWIN, "checkpoints", f"c{ch + 1:04d}.npz"))
        for hh in (ha, hb):
            hh.restore_from(ck["host"], os.path.join(SRC_K, TWIN))
    top, src = _n_fields(cfg, case)
    s0a, b0a, s0b, b0b = ha.source_total, ha.source_booked, hb.source_total, hb.source_booked
    t0 = time.perf_counter()
    ha.run_chunk(dt, top, src)
    n_ = y.units(dt)
    pieces = [ph.rnd((n_ // 2) * ph.BASE), ph.rnd((n_ - n_ // 2) * ph.BASE)]
    hb.max_step_abs = ph.rnd(dt * FH["Cid"])
    rem, inf_, names_b = np.zeros_like(hb.removed), np.zeros_like(hb.inflow), []
    for d_ in pieces:
        hb.run_chunk(d_, top, src)
        rem += hb.removed
        inf_ += hb.inflow
        names_b.append(hb.rows[-1]["name"])
    names_a = [x["name"] for x in ha.piece_rows]
    rd = lambda d_, nm: open(os.path.join(d_, f"{nm}.out.press.00001.pfb"), "rb").read()        # noqa: E731
    st = lambda d_, nm: pf_logs.step_table(os.path.join(d_, f"{nm}.out.log"))[1]              # noqa: E731
    a = dict(press=[rd(da, nm) for nm in names_a], steps=[st(da, nm) for nm in names_a], removed=ha.removed, inflow=ha.inflow,
             source_total=ha.source_total - s0a, source_booked=ha.source_booked - b0a)
    b = dict(press=[rd(db, nm) for nm in names_b], steps=[st(db, nm) for nm in names_b], removed=rem, inflow=inf_,
             source_total=hb.source_total - s0b, source_booked=hb.source_booked - b0b)
    g = n_compare(a, b)
    log(f"  N {case}: {g['pass_']} {g['why']}; pieces {[y.units(x) for x in pieces]}; names {names_a} / {names_b}; {time.perf_counter() - t0:.0f} s")
    return dict(compare=g, dt=dt, pieces=pieces, names_a=names_a, names_b=names_b, cap=ph.rnd(dt * FH["Cid"]),
                steps=[len(x) for x in a["steps"]], wall_s=time.perf_counter() - t0)


def stage_N(out, log=print, deviation=None):
    """§9-3 stage N: on chunks 0 and 74, M45's two-piece path against two independently staged native runs."""
    j._refuse(out, STAGE_JSON["N"])
    nd = os.path.join(out, "N")
    if os.path.exists(nd):
        raise SystemExit(f"{nd} exists: N's directory is fresh")
    _b_passed(out)
    _need_pass(out, "A", "A")
    mv = _require_manifest(out, "N")
    pw = _power_gate(deviation, log)
    rec = dict(prereg=PREREG, power=pw, provenance=provenance(), manifest_check=mv)
    try:
        rec["cases"] = {c_: _n_case(nd, c_, log) for c_ in ("N0", "N74")}
        rec["pass_"] = all(x["compare"]["pass_"] for x in rec["cases"].values())
        rec["outcome"] = "ran"
    except BaseException as err:                                   # noqa: BLE001 -- recorded, then raised
        rec.update(pass_=False, outcome=f"error: {err!r}", power_end=power())
        _save(out, STAGE_JSON["N"], rec)
        raise
    rec["power_end"] = power()
    _save(out, STAGE_JSON["N"], rec)
    log(f"  N: pass {rec['pass_']}")


# ==== §1 the runs, their finish, the meters =============================================================================================================
def arm_substeps(arm, durs):
    ctl = arm_controls(arm, durs)
    return [NSUB[arm]] * len(durs) if ctl is None else [int(x["substeps"]) for x in ctl]


def _finish_u(rec, wd, arm, log=print):
    """W4b-2i's finish (W4b-2v's readings, rungs, native failures, costs, M40, the accepted steps, the dump retries, the carries), then
    strict M43 with each chunk's substeps; R_h's accepted steps, dump retries and carries read on its pieces (§8-1)."""
    i._finish(rec, wd, log)
    p_ = os.path.join(wd, "coupled.npz")
    if not os.path.exists(p_):
        return
    zz = np.load(p_, allow_pickle=True)
    durs = _durs_of_twin()
    rec["M43"] = m43_check_u(zz, arm_substeps(arm, durs))
    if arm == "Rh" and "piece_rows" in zz.files:
        pr = json.loads(str(zz["piece_rows"]))
        rec["accepted_steps"] = v.accepted_steps(pr)
        rec["dump_retries"] = dict(rec.get("dump_retries") or {}, accepted=[x["name"] for x in pr if "d" in x["name"].split("a")[-1]])
        rec["carries"] = [float(pf_logs.last_dt(os.path.join(wd, f"{x['name']}.out.log"), default=float("nan"))) for x in pr]
        rec["native_runs"] = len(pr)
    log(f"  {arm}: M43 {rec['M43']['pass_']} ({rec['M43']['chunks']} chunks, {rec['M43']['n_extra']} with a truncated substep); accepted steps "
        f"{(rec.get('accepted_steps') or {}).get('steps')}")


def stage_run(out, arm, log=print, deviation=None):
    """§1, §9-18: C_id after A; H, Q, Q_K, Q_T after gate I; R_h after gate I and N. A fresh directory; the manifest, the power, the disk;
    the call checked before the launch and on the real call; the outcome, the stop and the end power written on every return."""
    if arm not in ARMS:
        raise SystemExit(f"not an arm: {arm!r}")
    j._refuse(out, STAGE_JSON[arm])
    wd = os.path.join(out, arm)
    if os.path.exists(wd):
        raise SystemExit(f"{wd} exists: a run directory is fresh (§1)")
    _b_passed(out)
    _need_pass(out, "A", "A")
    if arm != "Cid":
        _need_pass(out, I_KEY, "gate I2 (post hoc, §8-5)")
    if arm == "Rh":
        _need_pass(out, "N", "N")
    mv = _require_manifest(out, arm)
    pw = _power_gate(deviation, log)
    dk = _disk_ok(out)
    if not dk["pass_"]:
        raise SystemExit(f"{arm} refuses: {dk['free_gb']:.0f} GB of disk free, fewer than {DISK_MIN_GB:.0f} GB (§9-17)")
    g = _call_gate_now(arm)
    if not g.get("pass_"):
        raise SystemExit(f"{arm} refuses: the call check fails (§2.3): {list(g.get('why') or [])[:3]}")
    prov = provenance()
    gs = {kk: w_ for kk, w_ in g.items() if kk != "expected"}
    rec = None
    try:
        rec, wd_ = _guarded_arm_run(out, arm, g.get("expected"), log)
        rec.update(power=pw, provenance=prov, call_gate=gs, manifest_check=mv, disk=dk)
        _finish_u(rec, wd_, arm, log)
        rec["outcome"] = "ran"
    except BaseException as err:                                   # noqa: BLE001 -- recorded, then raised
        rec = dict(rec or {}, prereg=PREREG, arm=arm, power=pw, provenance=prov, call_gate=gs, manifest_check=mv, disk=dk, outcome=f"error: {err!r}")
        rec["power_end"] = power()
        _save(out, STAGE_JSON[arm], rec)
        raise
    rec["power_end"] = power()
    _save(out, STAGE_JSON[arm], rec)
    log(f"  {arm}: saved ({(rec.get('reached') or [])[-1:]} reached; stopped {rec.get('stopped')}; infeasible {rec.get('infeasible')}; "
        f"{rec.get('wall_s', 0):.0f} s)")


def _geom():
    return k._geom()


def _aggregate_meters(rows, meters):
    """§8-1, review 2026-11-12 §5: each coupled chunk's two piece meters as one, by (chunk, piece) identity: the per-step arrays
    concatenated (piece 1's times offset by piece 0's length), the closure maps summed. A chunk with a missing piece meter stays in place as
    None. A duplicate, out-of-order or missing piece row is refused."""
    if len(rows) != len(meters):
        raise ValueError(f"{len(rows)} piece rows against {len(meters)} piece meters")
    by, dt0, order = {}, {}, []
    for r_, m_ in zip(rows, meters):
        c, p = int(r_["chunk"]), int(r_.get("piece", 0))
        if (c, p) in by:
            raise ValueError(f"a duplicate piece ({c}, {p})")
        if order and (c, p) <= order[-1]:
            raise ValueError(f"piece ({c}, {p}) out of order")
        by[(c, p)], order = m_, order + [(c, p)]
        if p == 0:
            dt0[c] = float(r_["dt"])
    chunks = sorted({c for c, _p in by})
    out = []
    for c in chunks:
        if (c, 0) not in by or (c, 1) not in by:
            raise ValueError(f"chunk {c}: a missing piece row")
        m0, m1 = by[(c, 0)], by[(c, 1)]
        if m0 is None or m1 is None:
            out.append(None)
            continue
        out.append(dict(dt=np.concatenate([np.asarray(m0["dt"], float), np.asarray(m1["dt"], float)]),
                        t=np.concatenate([np.asarray(m0["t"], float), np.asarray(m1["t"], float) + dt0[c]]),
                        cmap=np.asarray(m0["cmap"], float) + np.asarray(m1["cmap"], float),
                        vface=np.concatenate([np.asarray(m0["vface"], float), np.asarray(m1["vface"], float)]),
                        dom={kk: np.concatenate([np.asarray(w_, float), np.asarray(m1["dom"][kk], float)]) for kk, w_ in m0["dom"].items()},
                        cls={kk: np.concatenate([np.asarray(w_, float), np.asarray(m1["cls"][kk], float)]) for kk, w_ in m0["cls"].items()}))
    if chunks != list(range(chunks[0], chunks[0] + len(chunks))) if chunks else False:
        raise ValueError("a missing piece row: the chunks are not contiguous")
    return out


def stage_M(out, arm, log=print, deviation=None, key="M"):
    """§2.4: H1's meter on the run's booked native runs to its last endpoint (R_h: every piece, then each coupled chunk's two aggregated);
    15 or 30 min; a fresh meter directory; the JSON written in every case. §8-7: M2 is the same meter under the no-solve terminal-step
    rule, beside the registered meter."""
    pre = "M2" if key == "M2" else "M"
    jkey = _m2_key(arm) if key == "M2" else _m_key(arm)
    j._refuse(out, jkey)
    md = os.path.join(out, f"{pre}_{arm}")
    if os.path.exists(md):
        raise SystemExit(f"{md} exists: a meter directory is fresh (§1)")
    _b_passed(out)
    X = j._need(out, STAGE_JSON[arm], f"{arm} has not run")
    if key == "M2" and fl._load_json(out, _m_key(arm)) is None:
        raise SystemExit(f"{arm}'s registered meter has not run: M2 is written beside it (§8-7)")
    mv = _require_manifest(out, f"{pre}_{arm}")
    rec = dict(prereg=PREREG, arm=arm, power=_power_gate(deviation, log), provenance=provenance(), deadline_s=M_DEADLINE_S[arm], manifest_check=mv,
               stage=key, post_hoc=(POST_HOC_7 if key == "M2" else None))
    wd = os.path.join(out, arm)
    try:
        if not X.get("reached"):
            rec["not_read"] = f"{arm} reached no endpoint"
            return
        try:
            zz = np.load(os.path.join(wd, "coupled.npz"), allow_pickle=True)
            t = np.asarray(zz["times"], float)
            rows = json.loads(str(zz["piece_rows"] if arm == "Rh" else zz["rows"]))
        except (OSError, KeyError, ValueError) as err:
            rec["not_read"] = f"{arm}: no ledger ({err!r})"
            return
        reach = max(float(e) for e in X["reached"])
        n = sum(1 for r_ in rows if float(r_["t0"]) + float(r_["dt"]) <= reach + 1e-9)
        t0 = time.perf_counter()
        deadline = _clock() + M_DEADLINE_S[arm]
        try:
            g, reg = _geom()
            with (_no_solve_patch() if key == "M2" else contextlib.nullcontext()):
                recs, meters, info = k.replay_set(out, f"{pre}_{arm}", wd, rows, n, 1.0, g, reg, True, deadline=deadline, clock=_clock, log=log, booked=True)
        except Exception as err:                                   # noqa: BLE001 -- recorded; the JSON is written
            recs, meters, info = [], [], dict(deadline_hit=False, error=repr(err), n=n, n_done=0)
        if key == "M2":
            rec["no_solve"] = _no_solve_check(wd, os.path.join(out, f"{pre}_{arm}"), recs)
        pad = [None] * max(0, n - len(recs))
        per = [None if x.get("stalled") else x.get("resid_ss_meter") for x in recs] + pad
        cR = [None if x.get("stalled") else x.get("c_R") for x in recs] + pad
        if arm == "Rh":
            q._save_meters(os.path.join(out, f"{pre}_Rh_pieces_meter.npz"), list(meters) + [None] * max(0, n - len(meters)))
            q._save_meters(os.path.join(out, f"{pre}_Rh_meter.npz"), _aggregate_meters(rows[:n], list(meters) + [None] * max(0, n - len(meters))))
            by, byc = {}, {}
            for r_, a_, c_ in zip(rows[:n], per, cR):
                cc = int(r_["chunk"])
                by.setdefault(cc, []).append(a_)
                byc.setdefault(cc, []).append(c_)
            per = [None if any(x is None for x in by[cc]) else float(sum(by[cc])) for cc in sorted(by)]
            cR = [None if any(x is None for x in byc[cc]) else float(sum(byc[cc])) for cc in sorted(byc)]   # §8-7: c_R is a float per record
            rec.update(n_coupled=len(by), resid_ss_coupled=per, c_R_coupled=cR)
        else:
            q._save_meters(os.path.join(out, f"{pre}_{arm}_meter.npz"), meters)
        eq = [bool((x.get("logs") or {}).get("equal")) for x in recs if not x.get("stalled")]
        rec.update(chunks=recs, info=info, n=n, metered=sum(1 for x in recs if not x.get("stalled")),
                   stalled=[x["k"] for x in recs if x.get("stalled")] + list(range(len(recs), n)), I1=q._gate_summary(recs, "I1"),
                   I2=q._gate_summary(recs, "I2"), resid_ss_to=q._to_endpoints(t, per), c_R_to=q._to_endpoints(t, cR),
                   steps=int(sum(int(x.get("steps") or 0) for x in recs)), norms=k.norm_gate([x.get("norms") for x in recs] + pad),
                   logs=dict(all_equal=bool(recs and len(eq) == n and all(eq)),
                             not_equal=[x["k"] for x in recs if not x.get("stalled") and not (x.get("logs") or {}).get("equal")]),
                   replay_wall_s=info.get("wall_s"), wall_s=time.perf_counter() - t0, cost_limited=bool(info.get("deadline_hit")))
        log(f"  M {arm}: {rec['metered']} / {n} native runs; {rec['wall_s']:.0f} s; M-I1 {rec['I1']['pass_']}; M-I2 {rec['I2']['pass_']}; logs equal "
            f"{rec['logs']['all_equal']}; norms {rec['norms']['state']}; deadline hit {info.get('deadline_hit')}")
    finally:
        rec["power_end"] = power()
        _save(out, jkey, rec)


# ==== §8-7 the no-solve terminal step (wrappers around W4b-2k's readers; W4b-2k's code unchanged) ===================================================
_TIME = re.compile(r"KINSOL starting step for time\s+(\S+)")
_FEV = re.compile(r"Func\. Evals\.:\s+(\d+)")
_ERR = re.compile(r"\berror\b", re.I)
_K_HISTORY, _K_NORMS_CORE = k.history, k._norms_core


def history_u(text, last_dt=None):
    """§8-7: W4b-2k's history, with the last block read as a no-solve terminal step when it prints no norm, its Iteration column shows
    Nonlin. Its. 0 and Func. Evals 0, it prints its fnormtol, it is the last block, and the run's last step is below ParFlow's time epsilon
    (`last_dt`; without it, the block's printed time equals the previous block's, and the caller checks the step table)."""
    hh = _K_HISTORY(text)
    parts = (text or "").split("KINSOL starting step")[1:]
    last = len(parts) - 1
    if last < 0 or last not in hh["bad"]:
        return hh
    blk = parts[last]
    its, fev, tm = k._ITS.search(blk), _FEV.search(blk), k._FTOL.search(blk)
    tol = k._f(tm.group(1)) if tm is not None else None
    ok = bool(not k._NORM.findall(blk) and its is not None and int(its.group(1)) == 0 and fev is not None and int(fev.group(1)) == 0
              and tm is not None and _finite(tol) and float(tol) > 0.0
              and not k._RET.search(blk) and "---KINSOL_" not in blk and not _ERR.search(blk))      # review 2026-11-12 §3: no failure evidence
    if ok and last_dt is not None:
        ok = bool(_finite(last_dt) and 0.0 < float(last_dt) < y.TIME_EPSILON)
    elif ok:
        t1 = _TIME.search("KINSOL starting step" + blk)
        t0 = _TIME.search("KINSOL starting step" + parts[last - 1]) if last >= 1 else None
        ok = bool(t1 is not None and t0 is not None and t1.group(1) == t0.group(1))
    if not ok:
        return hh
    blocks = list(hh["blocks"])
    blocks[last] = dict(kind="success", code="no solve", nni=0, initial=None, final=None, tol=k._f(tm.group(1)), tol_printed=True, norms=[],
                        no_solve=True)
    return dict(blocks=blocks, bad=[x for x in hh["bad"] if x != last], no_solve=[last])


def norms_core_u(text, n_rows, seq, deck_tol, closures, shape):
    """§8-7: W4b-2k's _norms_core with the history read by history_u; on a no-solve step the L2-against-print check does not apply (no
    print), the max-norm check does. Without a no-solve block, the inherited reading itself."""
    hu = history_u(text)
    if not hu.get("no_solve"):
        return _K_NORMS_CORE(text, n_rows, seq, deck_tol, closures, shape)
    saved = k.history
    k.history = lambda t_: history_u(t_)
    try:
        n_rows = int(n_rows)
        mp = k.map_history(hu, (seq or {}).get("failures"), n_rows)
        succ = mp["successes"]
        base = dict(n=0, n_rows=n_rows, history_ok=mp["ok"], n_fail_blocks=mp["n_fail"], nni=[b["nni"] for b in succ],
                    one=sum(1 for b in succ if b["nni"] == 1), n_blocks=len(hu["blocks"]), no_solve=len(hu["no_solve"]))
        if not mp["ok"]:
            return dict(base, state="incomplete (history)", why=mp["why"])
        want = k._f(f"{float(deck_tol):g}")
        tols = [b["tol"] for b in hu["blocks"]]
        if any(not b["tol_printed"] for b in hu["blocks"]) or want is None or any(not (t_ is not None and t_ == want) for t_ in tols):
            return dict(base, state="incomplete (tolerance)", why=["fnormtol"])
        if not (seq or {}).get("ok"):
            return dict(base, state="incomplete (clock)", why=["the clock falls back to the printed times (seq_ok False)"])
        shape = tuple(int(x) for x in shape)
        if n_rows < 1 or len(closures) != n_rows or len(succ) != n_rows or any(tuple(np.shape(c)) != shape for c in closures):
            return dict(base, state="incomplete (coverage)", why=[f"{len(closures)} closures, {len(succ)} successes, {n_rows} rows"])
        C = [np.asarray(c, float) for c in closures]
        alln = [x for b in hu["blocks"] for x in (b.get("norms") or [])]
        if not all(bool(np.isfinite(c).all()) for c in C) or not all(np.isfinite(p_) and p_ >= 0.0 for p_ in alln):
            return dict(base, state="incomplete (nonfinite)", why=["a nonfinite closure or printed norm"])
        rels, infs, bad_l2, bad_inf, bad_zero = [], [], [], [], []
        for s_, (c, b) in enumerate(zip(C, succ)):
            l2, inf = float(np.sqrt((c ** 2).sum())), float(np.abs(c).max())
            p_, t_ = b["final"], b["tol"]
            if p_ is None:                                          # a no-solve step: no print to compare
                pass
            elif p_ > 0.0:
                rel = abs(l2 / p_ - 1.0)
                rels.append(rel)
                if rel > k.L2_REL:
                    bad_l2.append(s_)
            elif l2 != 0.0:
                bad_zero.append(s_)
            infs.append(inf / t_)
            if inf > t_:
                bad_inf.append(s_)
        why = ([f"{len(bad_zero)} zero prints"] if bad_zero else []) + ([f"{len(bad_l2)} L2"] if bad_l2 else []) + \
              ([f"{len(bad_inf)} steps with max |F| > fnormtol (first {bad_inf[0]})"] if bad_inf else [])
        return dict(base, state=("fails" if why else "pass"), why=why, n=n_rows, max_rel_l2=(max(rels) if rels else None),
                    max_inf_over_tol=(max(infs) if infs else None), n_l2_bad=len(bad_l2), n_inf_bad=len(bad_inf), n_zero_print=len(bad_zero),
                    failed_steps=sorted(set(bad_l2) | set(bad_inf) | set(bad_zero))[:20], sum_c=float(sum(float(c.sum()) for c in C)))
    finally:
        k.history = saved


@contextlib.contextmanager
def _no_solve_patch():
    """§8-7: W4b-2k's history and _norms_core wrapped inside the repaired meter (the module's functions restored after)."""
    saved = (k.history, k._norms_core)
    k.history = lambda t_: history_u(t_)
    k._norms_core = norms_core_u
    try:
        yield
    finally:
        k.history, k._norms_core = saved


def _no_solve_check(wd, md, recs):
    """§8-7: every booked native run whose log the rule converted, checked against the booked and the replay step tables (the last step
    below ParFlow's time epsilon); a failure makes that record's logs unequal and its norms incomplete."""
    uses = []
    for x in recs:
        nm, kk = x.get("name"), x.get("k")
        if not nm:
            continue
        try:
            txt = open(os.path.join(wd, f"{nm}.out.kinsol.log")).read()
        except OSError:
            continue
        if not history_u(txt).get("no_solve"):
            continue
        lb = (pf_logs.step_table(os.path.join(wd, f"{nm}.out.log"))[1] or [None])[-1]
        lr = (pf_logs.step_table(os.path.join(md, f"c{int(kk):04d}", f"{nm}.out.log"))[1] or [None])[-1]
        ok = bool(_finite(lb) and _finite(lr) and 0.0 < float(lb) < y.TIME_EPSILON and 0.0 < float(lr) < y.TIME_EPSILON)
        uses.append(dict(k=kk, name=nm, last_dt_booked=lb, last_dt_replay=lr, ok=ok))
        if not ok:
            x["logs"] = dict(x.get("logs") or {}, equal=False, why=["the no-solve rule's step is not below the epsilon"])
            x["norms"] = dict(x.get("norms") or {}, state="incomplete (no-solve rule: the step is not below the epsilon)")
    return dict(n=len(uses), all_ok=all(u_["ok"] for u_ in uses), uses=uses)


# ==== §3 the readings: each run's evidence, gate I, the comparisons ===================================================================================
import functools                                                    # noqa: E402

COMPARISONS = dict(S_HC=("H", "Cid", 1.0, "same"), S_QH=("Q", "H", 1.0, "same"), R_RC=("Rh", "Cid", 1.0, "same"), R_HR=("H", "Rh", 1.0, "same"),
                   I_Q=("QK", "Q", 1.0 / 3, "QK"), T_Q=("QT", "Q", 1.0 / 3, "same"))
SCHEDULE_CMP = ("S_HC", "S_QH", "R_RC", "R_HR")


@contextlib.contextmanager
def _as_h(arm):
    """W4b-2h's readers under this package's names; v.arm_acceptance reads the selected meter (§8-7: M2 where it exists)."""
    saved_json, saved_m, saved_as_v = dict(h.STAGE_JSON), h._m_key, h._as_v
    h.STAGE_JSON[arm] = STAGE_JSON[arm]
    h._m_key = lambda a_: _m_key(a_)

    @contextlib.contextmanager
    def as_v(a_):
        had, prev, mo = a_ in v.STAGE_JSON, v.STAGE_JSON.get(a_), v._meter_of
        v.STAGE_JSON[a_] = STAGE_JSON[a_]
        v._meter_of = lambda o_, b_: (_meter_rec(o_, b_), _meter_npz(o_, b_))
        try:
            yield
        finally:
            v._meter_of = mo
            if had:
                v.STAGE_JSON[a_] = prev
            else:
                v.STAGE_JSON.pop(a_, None)
    h._as_v = as_v
    try:
        yield
    finally:
        h.STAGE_JSON.clear()
        h.STAGE_JSON.update(saved_json)
        h._m_key = saved_m
        h._as_v = saved_as_v


def _rowkey(key):
    return key[2] if key[1] == "row" else key[1]


def _obs_rows(rows):
    return [(r_["key"][0], _rowkey(r_["key"]), str(r_["key"][3]), abs(float(r_["d"])) / float(r_["b"])) for r_ in rows or [] if r_.get("b")]


@functools.lru_cache(maxsize=1)
def _twin_side():
    """The archived side (read only): the frozen keys and readers, H32''s items (the frozen b), n_f, and §9-9's C-schedule checks: K' - H32'
    (W4b-2z's E2 screen and the dense K' against H32') and K'' - K' (EK's tolK screen and the dense K'' against K')."""
    S = z._shared()
    Ek = json.load(open(os.path.join(SRC_K, "W4b2k_E.json")))
    tw = Ek["runs"][TWIN]
    E2 = json.load(open(os.path.join(SRC_Z, "W4b2z_E2.json")))
    EK = json.load(open(os.path.join(SRC_Z, "W4b2z_EK.json")))
    durs = _durs_of_twin()
    n_f = float(S["R"]["Cn"]["n_f"])
    bmap = bmap_of(tw["items"], TWIN)
    f1 = fine_schedule(durs, 1)
    ld = lambda p_: np.load(os.path.join(p_, "coupled.npz"), allow_pickle=True)       # noqa: E731
    zH, zK, zKK = ld(os.path.join(SRC_K, TWIN)), ld(os.path.join(SRC_Z, "Kp")), ld(os.path.join(SRC_Z, "Kpp"))
    sH = dense_samples(zH["m43_t"], zH["m43_V"], zH["m43_off"], f1, [40] * 80, 40)
    sK = dense_samples(zK["m43_t"], zK["m43_V"], zK["m43_off"], f1, [80] * 80, 80)
    sKK = dense_samples(zKK["m43_t"], zKK["m43_V"], zKK["m43_off"], f1, [80] * 80, 80)
    dKp = dense_part(sK, sH, durs, bmap, 1.0 / 3, n_f, ENDPOINTS, pair="QK", N=40)
    dKK = dense_part(sKK, sK, durs, bmap, 1.0 / 3, n_f, ENDPOINTS, pair="same", N=80)
    m_kp = _obs_rows(E2["screen"]["rows"]) + [tuple(x) for x in dKp.get("maxima") or []]
    m_kpp = _obs_rows(EK["screen"]["rows"]) + [tuple(x) for x in dKK.get("maxima") or []]
    slim = lambda d_: {kk: d_.get(kk) for kk in ("state", "max_over_b", "at", "n_exceed", "n_read", "why")}        # noqa: E731
    return dict(keys=S["keys"], R=S["R"], items=tw["items"], bmap=bmap, n_f=n_f, durs=durs, m_kp=m_kp, m_kpp=m_kpp,
                dense_kp=slim(dKp), dense_kpp=slim(dKK), E2_state=E2["screen"]["state"], EK_state=EK["screen"]["state"])


def coupled_valid_u(D, X, M, n):
    """W4b-2k's V with the run's booked native-run count `n` (R_h: its pieces) in place of 80."""
    why = []
    if not (D or {}).get("pass_"):
        why.append("D fails")
    rung2 = i.rung2_of(X or {})
    if rung2:
        why.append(f"rung-2 chunks {rung2}")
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
    if M.get("n") != n or M.get("metered") != n:
        why.append(f"{M.get('metered')} of {n} booked native runs metered (n {M.get('n')})")
    ch = M.get("chunks")
    if not isinstance(ch, list) or [x.get("k") for x in ch] != list(range(n)):
        why.append(f"the meter's records are not native runs 0..{n - 1}, each once")
    else:
        bad = [x["k"] for x in ch if x.get("stalled") or not (x.get("logs") or {}).get("equal") or (x.get("norms") or {}).get("state") != "pass"
               or not (x.get("I1") or {}).get("pass_") or not (x.get("I2") or {}).get("pass_")]
        if bad:
            why.append(f"{len(bad)} meter records fail (first {bad[0]})")
    for g_ in ("I1", "I2"):
        if not (M.get(g_) or {}).get("pass_"):
            why.append(f"M-{g_} fails")
    if not (M.get("logs") or {}).get("all_equal"):
        why.append("a meter-replay log differs from the booked log")
    if (M.get("norms") or {}).get("state") != "pass":
        why.append(f"the norm gate: {(M.get('norms') or {}).get('state')}")
    return (not why), why


def _decks_of(d_):
    return {os.path.basename(p_)[:-len(".pfidb")]: pf_logs.read_pfidb(p_) for p_ in sorted(glob.glob(os.path.join(d_, "c*.pfidb")))}


def _deck_part(out, arm, recs, durs):
    """§3.2: C_id's decks equal to H32''s of the same name, key for key; every other arm's by deck_gate_u against H32''s parent decks."""
    wd, ref_dir = os.path.join(out, arm), os.path.join(SRC_K, TWIN)
    try:
        decks = _decks_of(wd)
        _zr, rrows = q._ledger_rows(ref_dir)
        refs = {int(r_["chunk"]): pf_logs.read_pfidb(os.path.join(ref_dir, f"{r_['name']}.pfidb")) for r_ in rrows}
        if arm == "Cid":
            rd = _decks_of(ref_dir)
            bad = sorted(set(decks) ^ set(rd)) + [nm for nm in sorted(set(decks) & set(rd)) if decks[nm] != rd[nm]]
            return dict(pass_=bool(decks and not bad), n_decks=len(decks), bad=bad[:20], n_bad=len(bad), why=([f"{len(bad)} decks differ"] if bad else []))
        last = {nm: pf_logs.last_dt(os.path.join(wd, f"{nm}.out.log"), default=float("nan")) for nm in decks}
        srcs = {f_ for f_ in os.listdir(wd) if f_.startswith("src") and f_.endswith(".pfb")}
        return deck_gate_u(decks, fine=fine_schedule(durs, SPLIT[arm]), durs=durs, ref_decks=refs, booked=[r_.get("name") for r_ in recs],
                           last=last, srcs=srcs, factor=TOL[arm], fh=FH[arm], split=RESTART.get(arm, 1))
    except (OSError, ValueError, IndexError, KeyError) as err:
        return dict(pass_=False, why=[f"the decks are not read: {err!r}"], n_decks=0, bad=[], n_bad=0)


def _part_u(out, arm):
    """One run's evidence: acceptance and the OBS items (W4b-2h's run part under this package's names, strict M43 with per-chunk substeps),
    the located events against W''', D, the meter, V, the clock, the dense samples."""
    tw = _twin_side()
    R, durs = tw["R"], tw["durs"]
    X = j._need(out, STAGE_JSON[arm])
    wd = os.path.join(out, arm)
    zp = os.path.join(wd, "coupled.npz")
    if not os.path.exists(zp):
        P = dict(items=[], acc=dict(ran=False, acceptance="incomplete (run)"), m43=dict(pass_=False), events=dict(status="not read"))
        return dict(arm=arm, X=X, P=P, D=dict(pass_=False, why=["no run"]), M=None, V=(False, ["no run"]), recs=[], clock=None, dense=None, complete=False)
    zz = np.load(zp, allow_pickle=True)
    try:
        with _as_h(arm):
            Xa = h.arm_acceptance(out, arm, R["taus"], R["Cn"], R["t62"])
        items = i.arm_items(R["base"]["obs"], Xa["obs"], arm, R["taus"], Xa["reads"], R["clo"])
        m43 = m43_check_u(zz, arm_substeps(arm, durs))
        loc = h._located(out, arm, R["thr"], m43) if Xa.get("ran") else None
        read = Xa["reads"].get(str(T_B), "not run")
        ev = h.events_between(R["loc3"], R["m3"].get("pass_"), loc, m43.get("pass_"), R["Eq"], read, arm)
        P = dict(acc=j._slim_acc(Xa), items=items, m43=m43, loc=loc, events=ev, event_status=h.event_status(ev), read_tb=read,
                 obs=v.package_reading(items, [], identity=True))
    except Exception as err:                                       # noqa: BLE001 -- recorded: nothing of this run is read
        P = dict(items=[], acc=dict(ran=True, acceptance=f"not read ({err!r})"), m43=dict(pass_=False), events=dict(status="not read"), error=repr(err))
    recs = booked_native(wd, arm, durs)
    D = _deck_part(out, arm, recs, durs)
    M = _meter_rec(out, arm)                                        # §8-7: M2 where it exists
    V = coupled_valid_u(D, X, M, len(recs))
    clock = clock_reading_u(arm_chain(arm, durs), recs, evaluations_u(wd, [r_.get("name") for r_ in recs if r_.get("name")]),
                            (P.get("acc") or {}).get("acceptance"))
    dense = None
    if all(kk in zz.files for kk in j.M43_KEYS):
        dense = dense_samples(zz["m43_t"], zz["m43_V"], zz["m43_off"], fine_schedule(durs, SPLIT[arm]), arm_substeps(arm, durs), NSUB[arm])
    rc = h.run_complete(P.get("acc") or {})                         # §3.3: W4b-2h's definition, then D and V
    complete = bool(rc[0] and D.get("pass_") and V[0])
    return dict(arm=arm, X=X, P=P, D=D, M=M, V=V, recs=recs, clock=clock, dense=dense, complete=complete, complete_why=list(rc[1]))


def stage_I(out, log=print, key="I"):
    """§3.1, §9-4: gate I -- C_id against H32' bit for bit, and C_id's own acceptance, D, V, M40 and strict M43. §8-5: I2 is the same
    reading with the stream header's 'created' exempt, written beside the registered I."""
    j._refuse(out, STAGE_JSON[key])
    _b_passed(out)
    if key == "I2" and fl._load_json(out, STAGE_JSON["I"]) is None:
        raise SystemExit("the registered I has not run: I2 is written beside it (§8-5)")
    X = j._need(out, STAGE_JSON["Cid"], "Cid has not run")
    if X.get("reached") and fl._load_json(out, _m_key("Cid")) is None:
        raise SystemExit("Cid reached an endpoint but its meter has not run")
    mv = _require_manifest(out, "I")
    t0 = time.perf_counter()
    wd = os.path.join(out, "Cid")
    ident = identity_gate(wd, os.path.join(SRC_K, TWIN), arm_controls("Cid", _durs_of_twin())) if os.path.exists(os.path.join(wd, "coupled.npz")) \
        else dict(pass_=False, why=["no coupled.npz"])
    pt = _part_u(out, "Cid")
    m40 = i.m40_check(X.get("M40"), i.M40_PER_CHUNK * 80)
    own = dict(acceptance=(pt["P"].get("acc") or {}).get("acceptance"), D=bool(pt["D"].get("pass_")), V=bool(pt["V"][0]), V_why=pt["V"][1],
               M40=bool(m40.get("pass_")), M43=bool((pt["P"].get("m43") or {}).get("pass_")), complete=pt["complete"])
    ok = bool(ident.get("pass_") and own["acceptance"] == "accepted" and own["D"] and own["V"] and own["M40"] and own["M43"] and own["complete"])
    rec = dict(prereg=PREREG, identity=ident, own=own, M40=m40, pass_=ok, manifest_check=mv, inputs=generated_inputs(out, ["Cid"]),
               wall_s=time.perf_counter() - t0, stage=key, post_hoc=(POST_HOC if key == "I2" else None), stream_header_free=list(_STREAM_HDR_FREE))
    _save(out, STAGE_JSON[key], rec)
    log(f"  {key}: pass {ok}; identity {ident.get('pass_')} {ident.get('why')}; own {own}")


def _compare(parts, x, y_, frac, pair):
    tw = _twin_side()
    px, py = parts.get(x), parts.get(y_)
    if px is None or py is None:
        return dict(state="incomplete", obs=dict(state="incomplete"), dense=dict(state="incomplete"), why=[f"{x if px is None else y_} not run"])
    Dx, Dy = px["D"], py["D"]
    scr = screen_frac(px["P"]["items"], px["P"]["acc"], x, Dx, py["P"]["items"], py["P"]["acc"], y_, Dy, tw["keys"], frac)
    og = z.v_gate(scr, px["V"][0], py["V"][0], x, y_)
    if px["dense"] is None or py["dense"] is None:
        dn = dict(state="incomplete", why=["no M43 record"], exceed=[], maxima=[], values={})
    else:
        dn = dense_part(px["dense"], py["dense"], tw["durs"], tw["bmap"], frac, tw["n_f"], ENDPOINTS, pair=pair,
                        m43_ok=(bool((px["P"].get("m43") or {}).get("pass_")), bool((py["P"].get("m43") or {}).get("pass_"))), N=40, values=True)
        if not (px["V"][0] and py["V"][0]) and dn["state"] != "incomplete":
            dn = dict(dn, state="incomplete", why=list(dn.get("why") or []) + ["V fails or is unread on a member"])
    st = combine(og["state"], dn["state"])
    rows = list(scr.get("rows") or [])
    obs_exc = [dict(obs=r_["key"][0], row=_rowkey(r_["key"]), t=str(r_["key"][3]), over_b=abs(float(r_["d"])) / float(r_["b"]), part="obs", key=r_["key"],
                    d=float(r_["d"]), b=float(r_["b"])) for r_ in rows if r_.get("b") and abs(float(r_["d"])) > frac * float(r_["b"])]
    dn_exc = [dict(obs=e_["obs"], row=e_["row"], t=e_["t"], over_b=e_["over_b"], part="dense", id=e_["id"], d=e_["d"], b=e_["b"]) for e_ in dn.get("exceed") or []]
    try:
        evd = h.events_desc(h.events_between(py["P"].get("loc"), (py["P"].get("m43") or {}).get("pass_"), px["P"].get("loc"),
                                              (px["P"].get("m43") or {}).get("pass_"), tw["R"]["Eq"], px["P"].get("read_tb"), x, scale=frac,
                                              resolution=True, read_base=py["P"].get("read_tb")))
    except Exception as err:                                       # noqa: BLE001 -- reported as not read
        evd = dict(status=f"not read ({err!r})")
    return dict(x=x, y=y_, frac=frac, state=st, obs=dict(state=og["state"], screen=scr.get("state"), why=og["why"] + list(scr.get("why") or []),
                max_over_b=scr.get("max_over_b"), at=scr.get("at"), n_exceed=len(obs_exc), settle8=scr.get("settle8")),
                dense={kk: dn.get(kk) for kk in ("state", "why", "max_over_b", "at", "n_exceed", "n_read", "alignment_sensitive", "offset_max_d", "extra")},
                exceed=obs_exc + dn_exc, rows=rows, dense_values=dn.get("values") or {}, dense_maxima=dn.get("maxima") or [], events=evd)


def _populations(C):
    """§9-10: the OBS and dense populations of S_HC's exceedances beyond the envelope, with the dominance and trend labels."""
    env = C["S_HC"].get("envelope") or {}
    by = {nm: {tuple(r_["key"]): r_ for r_ in C[nm].get("rows") or []} for nm in ("S_HC", "S_QH", "R_RC", "R_HR")}
    pop_o = [tuple(x["key"]) for x in env.get("beyond") or [] if x["part"] == "obs"]
    pop_d = [(x["obs"], x["row"], tuple(x["id"])) for x in env.get("beyond") or [] if x["part"] == "dense"]
    out = {}
    for nm, pop, get in (("obs", pop_o, lambda c_, kk: (by[c_].get(kk) or {}).get("d")),
                         ("dense", pop_d, lambda c_, kk: (C[c_].get("dense_values") or {}).get(kk, (None, None))[0])):
        pairs, lab, ratios, signs = [], [], [], 0
        okr = C["R_RC"]["state"] != "incomplete" and C["R_HR"]["state"] != "incomplete"
        okq = C["S_QH"]["state"] != "incomplete"
        for kk in pop:
            hc, sr, sc, qh = get("S_HC", kk), get("R_RC", kk), get("R_HR", kk), get("S_QH", kk)
            b_ = (by["S_HC"].get(kk) or {}).get("b") if nm == "obs" else (C["S_HC"].get("dense_values") or {}).get(kk, (None, None))[1]
            if okr and sr is not None and sc is not None:
                pairs.append((float(sr), float(sc)))
                signs += int((sr > 0) != (sc > 0) and sr != 0 and sc != 0)
            if okq and hc is not None and qh is not None and b_:
                lab.append(trend_member(float(hc), float(qh), float(b_)))
                if hc:
                    ratios.append(abs(float(qh)) / abs(float(hc)))
        out[nm] = dict(n=len(pop), dominance=(dominance(pairs) if okr else ("not read (empty)" if not pop else "not read")),
                       trend=(trend_pop(lab) if okq else ("not read (empty)" if not pop else "not read")), n_pairs=len(pairs),
                       cancellation=signs, ratio=(dict(min=min(ratios), median=float(np.median(ratios)), max=max(ratios)) if ratios else None))
    tr = [out[x]["trend"] for x in ("obs", "dense") if out[x]["n"]]
    out["package_trend"] = ("not read (empty)" if not tr else ("decreasing" if all(x == "decreasing" for x in tr) else
                                                              ("not read" if any(x == "not read" for x in tr) else "not decreasing")))
    out["package_dominance"] = package_label(out["obs"]["dominance"], out["dense"]["dominance"])
    return out


def _ck_path(out, arm, p_):
    m_ = SPLIT[arm]
    return os.path.join(out, arm, "checkpoints", f"c{p_ * m_ + 1:04d}.npz")


def _boundary(out, parts):
    """§9-11: the coarse-boundary diagnostic for H - C, R_h - C, H - R_h, Q - H, Q - C; H's half boundaries against R_h's piece-0 outputs."""
    import w4b1dd_diag as dd
    import w4b2 as w2
    import w4b2c as c2
    _psi, cfg, _S, _kw = w2.v4_kw("loam", "dry", c2._win("fo")["kind"], "L1")
    sump, area = list(cfg.sump_cells), float(cfg.area)
    out_ = {}
    for x, y_ in (("H", "Cid"), ("Rh", "Cid"), ("H", "Rh"), ("Q", "H"), ("Q", "Cid")):
        if x not in parts or y_ not in parts:
            out_[f"{x}-{y_}"] = dict(read=False)
            continue
        per, why = [], []
        for p_ in range(81):
            try:
                per.append(boundary_diag(dd.load_ck(_ck_path(out, x, p_)), dd.load_ck(_ck_path(out, y_, p_)), sump, area))
            except Exception as err:                               # noqa: BLE001 -- recorded
                why.append(f"boundary {p_}: {err!r}")
                break
        qs = ("press_max_m", "sump_press_max_m", "pond_L", "pending_L", "source_total_L", "source_booked_L", "runoff_L")
        summ = {qq: dict(max_abs=float(max((abs(d_[qq]) for d_ in per), default=0.0)),
                         at=(None if not per else int(np.argmax([abs(d_[qq]) for d_ in per]))),
                         first_nonzero=next((n_ for n_, d_ in enumerate(per) if abs(d_[qq]) > 1e-12), None)) for qq in qs}
        out_[f"{x}-{y_}"] = dict(read=not why, why=why, summary=summ, rain_off=[d_ for n_, d_ in enumerate(per) if 72 <= n_ <= 77])
    half = []
    if "H" in parts and "Rh" in parts:
        try:
            from parflow.tools.io import read_pfb
            pr = json.loads(str(np.load(os.path.join(out, "Rh", "coupled.npz"), allow_pickle=True)["piece_rows"]))
            p0 = {int(x["chunk"]): x["name"] for x in pr if int(x["piece"]) == 0}
            for p_ in range(80):
                ckh = dd.load_ck(os.path.join(out, "H", "checkpoints", f"c{2 * p_ + 2:04d}.npz"))
                pa = read_pfb(os.path.join(out, "Rh", f"{p0[p_]}.out.press.00001.pfb"))
                half.append(dict(parent=p_, press_max_m=float(np.max(np.abs(np.asarray(ckh["host"]["press"], float) - np.asarray(pa, float))))))
        except Exception as err:                                   # noqa: BLE001 -- recorded
            half.append(dict(error=repr(err)))
    out_["half_H-Rh"] = dict(n=len(half), max_press_m=float(max((x.get("press_max_m", 0.0) for x in half), default=0.0)), rows=half[:80])
    return out_


def stage_E(out, log=print):
    """§3 as amended §9: every run's evidence; the six comparisons (OBS + dense, V on both); the envelope; the populations; the boundary
    diagnostic; the clocks; the decision layers."""
    j._refuse(out, STAGE_JSON["E"])
    _b_passed(out)
    ran = []
    for a_ in ARMS:
        X = fl._load_json(out, STAGE_JSON[a_])
        if X is None:
            continue
        if X.get("reached") and _meter_rec(out, a_) is None:
            raise SystemExit(f"{a_} reached an endpoint but its meter has not run")
        ran.append(a_)
    mv = _require_manifest(out, "E")
    t0 = time.perf_counter()
    tw = _twin_side()
    parts = {a_: _part_u(out, a_) for a_ in ran}
    C = {nm: _compare(parts, *spec) for nm, spec in COMPARISONS.items()}
    mm = margin_map(dict(Kp=tw["m_kp"], Kpp=tw["m_kpp"], IQ=_obs_rows(C["I_Q"].get("rows")) + [tuple(x) for x in C["I_Q"].get("dense_maxima") or []],
                         TQ=_obs_rows(C["T_Q"].get("rows")) + [tuple(x) for x in C["T_Q"].get("dense_maxima") or []]))
    for nm in SCHEDULE_CMP:
        C[nm]["envelope"] = (envelope(C[nm]["exceed"], mm) if C[nm]["state"] != "incomplete" else dict(reading="incomplete"))
    pops = _populations(C)
    split_bad, n_split = [], 0                                       # §9-10: the split identity on the item values (a reader check)
    if all(a_ in parts for a_ in ("Cid", "H", "Rh")):
        val = {a_: {j._key(x): ((x.get("values") or {}).get(a_), x.get("b")) for x in parts[a_]["P"].get("items") or [] if x.get("comparable")}
               for a_ in ("Cid", "H", "Rh")}
        by_d = {tuple(r_["key"]): float(r_["d"]) for r_ in C["S_HC"].get("rows") or []}
        for kk, d_ in by_d.items():
            c_, h_, rh_ = (val[a_].get(kk, (None, None))[0] for a_ in ("Cid", "H", "Rh"))
            b_ = val["Cid"].get(kk, (None, None))[1]
            if None in (c_, h_, rh_, b_):
                continue
            n_split += 1
            if not split_ok(float(c_), float(h_), float(rh_), float(b_), s_hc=d_):
                split_bad.append(list(kk))
    rung0 = {a_: bool(p_["recs"] and all(r_.get("rung") == 0 for r_ in p_["recs"])) for a_, p_ in parts.items()}
    vf167 = next((float(r_["d"]) * 1000.0 for r_ in C["S_HC"].get("rows") or [] if list(r_["key"]) == ["V_F", "total", None, "0.166656"]), None)
    evs = list(((C["S_HC"].get("events") or {}).get("events")) or [])
    e1 = {int(x["row"]): x for x in evs if x.get("id") == "E1_onset" and isinstance(x.get("row"), int) and 4 <= int(x["row"]) <= 16}
    cov = bool(len(e1) == 13 and all(x.get("read") and x.get("kind") == "both observed" and _finite(x.get("lo")) and _finite(x.get("hi")) for x in e1.values()))
    p13 = dict(covered=cov, brackets=({rw: (float(x["lo"]), float(x["hi"])) for rw, x in e1.items()} if cov else None))
    bd = _boundary(out, parts)
    clocks = {a_: (p_["clock"] or {}).get("label") for a_, p_ in parts.items()}
    hv = clock_vs(parts["H"]["recs"], parts["Rh"]["recs"], fine_schedule(tw["durs"], 2)) if "H" in parts and "Rh" in parts else None
    audits = [f"{a_}: the clock {lb}" for a_, lb in clocks.items() if lb and (lb.startswith("an arithmetic") or lb == "unread")]
    for a_, p_ in parts.items():
        m40 = i.m40_check(p_["X"].get("M40"), i.M40_PER_CHUNK * len(arm_schedule(a_, tw["durs"])))
        if not m40.get("pass_"):
            audits.append(f"{a_}: M40 {m40.get('why') or m40}")
    for kk, b_ in bd.items():
        if isinstance(b_, dict) and b_.get("read") is False and b_.get("why"):
            audits.append(f"the boundary diagnostic {kk} unread")
    I_ = fl._load_json(out, STAGE_JSON[I_KEY]) or {}                  # §8-5: the post hoc I2 governs; the registered I is reported
    I0 = fl._load_json(out, STAGE_JSON["I"]) or {}
    N_ = fl._load_json(out, STAGE_JSON["N"]) or {}
    A_ = fl._load_json(out, STAGE_JSON["A"]) or {}
    st = dict(validity=dict(B=True, A=A_.get("pass_") is True, N=(N_.get("pass_") if N_ else None), I=(I_.get("pass_") if I_ else None)),
              complete={a_: bool(parts[a_]["complete"]) if a_ in parts else False for a_ in ARMS},
              **{nm: C[nm]["state"] for nm in COMPARISONS}, env={nm: (C[nm].get("envelope") or {}).get("reading") for nm in ("S_HC", "S_QH")},
              trend=pops["package_trend"], dominance=pops["package_dominance"], audits=audits)
    dec = decision_u(st)
    dec["label"] = "after the post-failure amendments §8-5 (gate I's stream rule) and §8-7 (the no-solve terminal step; R_h's meter)"
    dec["meters"] = {a_: ("M2" if fl._load_json(out, _m2_key(a_)) is not None else "M") for a_ in ran}
    dec["registered_I"] = I0.get("pass_")
    slim_c = {nm: {kk: w_ for kk, w_ in c_.items() if kk not in ("rows", "dense_values", "exceed")} | dict(exceed=c_.get("exceed", [])[:300],
              n_exceed_total=len(c_.get("exceed") or [])) for nm, c_ in C.items()}
    for nm in SCHEDULE_CMP:
        e_ = slim_c[nm].get("envelope") or {}
        slim_c[nm]["envelope"] = {kk: (w_[:200] if isinstance(w_, list) else w_) for kk, w_ in e_.items()}
    runs = {a_: dict(complete=p_["complete"], acceptance=(p_["P"].get("acc") or {}).get("acceptance"), D={kk: p_["D"].get(kk) for kk in ("pass_", "why", "n_decks", "n_bad", "bad")},
                     V=p_["V"], M43=p_["P"].get("m43"), clock={kk: (p_["clock"] or {}).get(kk) for kk in ("label", "steps")},
                     clock_parts={kk: {x: ((p_["clock"] or {}).get(kk) or {}).get(x) for x in ("state", "first_departure", "first_mismatch", "unread", "n", "extra")}
                                  for kk in ("a", "b")}, failures=(p_["clock"] or {}).get("c"), events_W3=(p_["P"].get("event_status")),
                     items=p_["P"].get("items"), acc=p_["P"].get("acc"), read_tb=p_["P"].get("read_tb"), dense_ids=(len((p_["dense"] or {}).get("ids") or {})))
            for a_, p_ in parts.items()}
    rec = dict(prereg=PREREG, ran=ran, runs=runs, comparisons=slim_c, margin={f"{kk[0]}|{kk[1]}": w_ for kk, w_ in mm.items()}, populations=pops,
               split_identity=dict(pass_=bool(n_split and not split_bad), n=n_split, bad=split_bad[:20]), boundary=bd, rung0_native=rung0,
               p6_vf_L=vf167, p13=p13, clocks=clocks, clock_H_vs_Rh=hv, decision=dec, state=st,
               twin=dict(dense_kp=tw["dense_kp"], dense_kpp=tw["dense_kpp"]), manifest_check=mv, inputs=generated_inputs(out, ran),
               wall_s=time.perf_counter() - t0)
    _save(out, STAGE_JSON["E"], rec)
    log(f"  E: {{{', '.join(f'{nm}: {C[nm]['state']}' for nm in COMPARISONS)}}}; envelope {st['env']}; trend {st['trend']}; dominance {st['dominance']}; "
        f"decision {dec['row']} ({'complete' if dec['complete'] else 'not complete'}); {rec['wall_s']:.0f} s")


# ==== §3.12, §9-14 the predictions ==============================================================================================================
PREDICTIONS = dict(P1="B passes on its first reading", P2="A reproduces F4", P3="gate I passes",
                   P4="H, R_h, Q, Q_K and Q_T complete: D, acceptance, V, M40, strict M43, rung 0 on every native run",
                   P5="each fine arm's booked chain as predicted with 3,090 / 3,090 / 3,485 / 6,126 / 3,485 booked steps",
                   P6="S_HC exceeds; H - C on V_F total at 0.166656 d in [+1.5, +6.0] L",
                   P7="the package trend decreasing; the OBS population's median ratio in [0.35, 0.70]", P8="R_RC passes",
                   P9="the package dominance coupling-led", P10="I_Q's OBS part passes; its dense part exceeds b/3 on rows 0-8 in chunk 74",
                   P11="T_Q's largest |d|/b over both parts <= 0.05", P12="every fine arm's residual at t_b within 0.05 L; A6 at every endpoint",
                   P13="on S_HC, every both-observed E1 onset on rows 4-16 at the same time or earlier in H")
_T = {True: True, False: False}


def _all(cl):
    vs = list(cl.values())
    if any(x is False for x in vs):
        return False
    return True if vs and all(x is True for x in vs) else None


def score_P(pid, ev):
    """§9-14: the clauses of one prediction on its evidence (a readable gate failure is a miss; missing evidence unread)."""
    ev = ev or {}
    cl = {}
    if pid in ("P1", "P2", "P3"):
        key = dict(P1="B_pass", P2="A_pass", P3="I_pass")[pid]
        cl["pass"] = _T.get(ev.get(key))
    elif pid == "P4":
        for a_, x in (ev.get("arms") or {}).items():
            for c_ in ("D", "acceptance", "V", "M40", "M43", "rung0"):
                cl[f"{a_} {c_}"] = _T.get((x or {}).get(c_))
    elif pid == "P5":
        for a_, x in (ev.get("arms") or {}).items():
            stt, steps = (x or {}).get("state"), (x or {}).get("steps")
            cl[a_] = None if stt in (None, "unread") else bool(stt == "as predicted" and steps == STEPS_F4[a_])
    elif pid == "P6":
        stt, vf = ev.get("state"), ev.get("vf_total_167_L")
        cl["exceeds"] = None if stt in (None, "incomplete") else stt == "exceeds"
        cl["V_F"] = None if stt in (None, "incomplete") or not _finite(vf) else bool(1.5 <= float(vf) <= 6.0)
    elif pid == "P7":
        if not ev.get("n_pop") or ev.get("trend") in (None, "not read", "not read (empty)"):
            cl["trend"] = cl["median"] = None
        else:
            cl["trend"] = ev["trend"] == "decreasing"
            cl["median"] = None if not _finite(ev.get("median")) else bool(0.35 <= float(ev["median"]) <= 0.70)
    elif pid == "P8":
        cl["pass"] = None if ev.get("state") in (None, "incomplete") else ev["state"] == "pass"
    elif pid == "P9":
        cl["label"] = None if ev.get("label") in (None, "not read", "not read (empty)") else ev["label"] == "coupling-led"
    elif pid == "P10":
        if not ev.get("complete"):
            cl["obs"] = cl["dense"] = None
        else:
            cl["obs"] = ev.get("obs_state") == "pass"
            cl["dense"] = bool(ev.get("dense_rows_in_window"))
    elif pid == "P11":
        mx = ev.get("max_over_b")
        cl["max"] = None if not ev.get("complete") or not _finite(mx) else bool(float(mx) <= 0.05)
    elif pid == "P12":
        for a_, x in (ev.get("arms") or {}).items():
            r_ = (x or {}).get("resid_L")
            cl[f"{a_} residual"] = None if not _finite(r_) else bool(abs(float(r_)) <= 0.05)
            cl[f"{a_} A6"] = _T.get((x or {}).get("a6"))
    elif pid == "P13":
        br = ev.get("brackets")
        if not ev.get("covered") or not br:
            cl["rows"] = None
        else:
            if any(float(lo) > 1e-6 for lo, _hi in br.values()):
                cl["rows"] = False
            elif all(float(hi) <= 1e-6 for _lo, hi in br.values()):
                cl["rows"] = True
            else:
                cl["rows"] = None
    else:
        raise KeyError(pid)
    return dict(claim=PREDICTIONS[pid], clauses=cl, hit=_all(cl))


def _evidence(out):
    """Each prediction's evidence from the stage records."""
    B, A, I_, E = (fl._load_json(out, STAGE_JSON[x]) or {} for x in ("B", "A", "I", "E"))
    runs = E.get("runs") or {}
    C = E.get("comparisons") or {}
    ev = dict(P1=dict(B_pass=B.get("all_pass") if B else None), P2=dict(A_pass=A.get("pass_") if A else None), P3=dict(I_pass=I_.get("pass_") if I_ else None))
    I2_ = fl._load_json(out, STAGE_JSON["I2"]) or {}
    ev["P3_post_hoc"] = dict(I_pass=I2_.get("pass_") if I2_ else None)
    arms4, arms5, arms12 = {}, {}, {}
    for a_ in FINE:
        x = runs.get(a_)
        if x is None:
            arms4[a_] = dict(D=None, acceptance=None, V=None, M40=None, M43=None, rung0=None)
            arms5[a_] = dict(state=None, steps=None)
            arms12[a_] = dict(resid_L=None, a6=None)
            continue
        X = fl._load_json(out, STAGE_JSON[a_]) or {}
        A6 = (((x.get("acc") or {}).get("A") or {}).get("A6") or {})
        arms4[a_] = dict(D=(x.get("D") or {}).get("pass_"), acceptance=(x.get("acceptance") == "accepted"), V=bool((x.get("V") or [False])[0]),
                         M40=bool(i.m40_check(X.get("M40"), i.M40_PER_CHUNK * len(arm_schedule(a_, _durs_of_twin()))).get("pass_")),
                         M43=bool((x.get("M43") or {}).get("pass_")), rung0=(E.get("rung0_native") or {}).get(a_))
        arms5[a_] = dict(state=(x.get("clock") or {}).get("label"), steps=(x.get("clock") or {}).get("steps"))
        rtb = (X.get("resid_ss_to") or {}).get(str(T_B))
        arms12[a_] = dict(resid_L=(None if not _finite(rtb) else float(rtb) * 1000.0), a6=A6.get("pass_"))
    ev.update(P4=dict(arms=arms4), P5=dict(arms=arms5), P12=dict(arms=arms12))
    shc = C.get("S_HC") or {}
    ev["P6"] = dict(state=shc.get("state"), vf_total_167_L=E.get("p6_vf_L"))
    pops = E.get("populations") or {}
    ev["P7"] = dict(trend=pops.get("package_trend"), median=((pops.get("obs") or {}).get("ratio") or {}).get("median"), n_pop=(pops.get("obs") or {}).get("n"))
    ev["P8"] = dict(state=(C.get("R_RC") or {}).get("state"))
    ev["P9"] = dict(label=pops.get("package_dominance"))
    iq = C.get("I_Q") or {}
    rows_w = sorted({x["row"] for x in (iq.get("exceed") or []) if x.get("part") == "dense" and isinstance(x.get("row"), int) and x["row"] <= 8
                     and 0.25405 - 1e-6 <= float(x["t"]) <= 0.274883 + 1e-6})
    ev["P10"] = dict(complete=iq.get("state") in ("pass", "exceeds"), obs_state=(iq.get("obs") or {}).get("state"), dense_rows_in_window=rows_w)
    tq = C.get("T_Q") or {}
    mx = [v_ for v_ in ((tq.get("obs") or {}).get("max_over_b"), (tq.get("dense") or {}).get("max_over_b")) if _finite(v_)]
    ev["P11"] = dict(complete=tq.get("state") in ("pass", "exceeds"), max_over_b=(max(mx) if len(mx) == 2 else None))
    ev["P13"] = E.get("p13") or dict(covered=False, brackets=None)
    return ev


def stage_summary(out, log=print):
    """§9-14, §9-16: the predictions clause by clause; the decision; the binding re-read (the manifest, B's provenance, every generated
    input E and I recorded). A failed binding makes the decision 'not current' (the readings kept as historical)."""
    j._refuse(out, STAGE_JSON["summary"])
    B = _b_passed(out)
    t0 = time.perf_counter()
    ev = _evidence(out)
    P = {pid: score_P(pid, ev.get(pid)) for pid in PREDICTIONS}
    P_post = dict(P3=score_P("P3", ev.get("P3_post_hoc")), note=POST_HOC)
    E = fl._load_json(out, STAGE_JSON["E"]) or {}
    why = []
    Mf = B.get("manifest")
    mv = z.manifest_verify(Mf) if Mf else dict(pass_=False, why=["B recorded no manifest"])
    if not mv.get("pass_"):
        why.append(f"the manifest: {mv.get('why')[:2]}")
    bp, pp = B.get("provenance") or {}, provenance()
    why += [f"{kk} differs from B's" for kk in ("git_head", "run_path_status", "driver_sha256") if bp.get(kk) != pp.get(kk)]
    for nm in ("I", "I2", "E"):
        R_ = fl._load_json(out, STAGE_JSON[nm]) or {}
        ch = [x for x, s_ in (R_.get("inputs") or {}).items() if not os.path.isfile(os.path.join(out, x)) or z._sha_file(os.path.join(out, x)) != s_]
        if ch:
            why.append(f"{nm}'s generated inputs changed or missing: {ch[:3]}")
    dec = dict(E.get("decision") or {})
    if why:
        dec = dict(row="not current", reading="the binding fails", historical=E.get("decision"), why=why)
    rec = dict(prereg=PREREG, predictions=P, predictions_post_hoc=P_post, evidence=ev, decision=dec, binding=dict(pass_=not why, why=why, manifest=mv),
               wall_s=time.perf_counter() - t0)
    _save(out, STAGE_JSON["summary"], rec)
    log(f"  summary: {', '.join(f'{pid} {x['hit']}' for pid, x in P.items())}; decision {dec.get('row')}")



# ==== the landed review (validation/sanity/W4b-2u_critical_review__2026-11-12.md): the archive-reading supplement ==========================
def dir_digest(d):
    """Review 2026-11-12 §2: a directory's file count, bytes and combined sha256 (every regular file, by relative path and content)."""
    fs = sorted(os.path.join(dp, f_) for dp, _dn, fn in os.walk(d) for f_ in fn
                if os.path.isfile(os.path.join(dp, f_)) and not os.path.islink(os.path.join(dp, f_)))
    hs = z.hash_files(fs)
    hh = hashlib.sha256()
    for f_ in fs:
        hh.update(f"{os.path.relpath(f_, d)} {hs[f_]}\n".encode())
    return dict(n=len(fs), bytes=int(sum(os.path.getsize(f_) for f_ in fs)), sha256=hh.hexdigest())


def _rh_piece_evs(wd, durs):
    """§3.3: R_h's evaluations (booked and discarded), each with its two accepted pieces' source data, lengths and the chunk's length."""
    decks = {os.path.basename(p_)[:-len(".pfidb")]: p_ for p_ in glob.glob(os.path.join(wd, "c*p*.pfidb"))}
    acc = {}
    for nm in decks:
        p_ = native_name(nm)
        if p_ is None or p_["piece"] is None:
            continue
        key = (p_["chunk"], p_["rej"], p_["piece"])
        if key not in acc or (p_["rung"], p_["m"]) > acc[key][0]:
            acc[key] = ((p_["rung"], p_["m"]), nm)
    evs = []
    for (c, rej) in sorted({(c, r_) for c, r_, _p in acc}):
        n0, n1 = (acc.get((c, rej, 0)) or (None, None))[1], (acc.get((c, rej, 1)) or (None, None))[1]
        if n0 is None or n1 is None:
            continue                                             # a stalled piece 0 has no piece 1 (atomic): not an evaluation pair
        d0, d1 = (pf_logs.read_pfidb(decks[n_]) for n_ in (n0, n1))
        f_ = lambda db: (open(os.path.join(wd, db[EVAP[0]]), "rb").read()                # noqa: E731
                         if EVAP[0] in db and os.path.exists(os.path.join(wd, db[EVAP[0]])) else None)
        evs.append(dict(ev=(c, rej), f0=f_(d0), f1=f_(d1), d0=y.units(float(d0[STOP])), d1=y.units(float(d1[STOP])), dt=y.units(durs[c]),
                        no_source=(EVAP[0] not in d0 and EVAP[0] not in d1), ic1_ok=(d1.get(IC_F) == f"{n0}.out.press.00001.pfb")))
    return evs


def _diag_values(ck, zz, rows, i, cfg):
    """§9-11 at one coarse boundary of one run: the checkpoint's host state and totals, the pending, and the cumulative books from the
    coupled series and the ledger rows up to coupled chunk i."""
    hs = ck["host"]
    S = np.asarray(hs["satur"], float) if hs.get("satur") is not None else None
    t = np.asarray(zz["times"], float)
    dt = np.diff(t)[:i]
    return dict(press=np.asarray(hs["press"], float), satur=S, storage_L=(None if S is None else 1000.0 * float(ph.storage_of(cfg, S))),
                pond_L=1000.0 * float(cfg.area) * float(sum(float(np.asarray(hs["pond"], float)[c_]) for c_ in cfg.sump_cells)),
                pending_L=1000.0 * float(sum(ck["removed_prev"].values())), source_total_L=1000.0 * float(hs["source_total"]),
                source_booked_L=1000.0 * float(hs["source_booked"]), runoff_L=1000.0 * float(hs["runoff_out"]),
                resid_ss_cum_L=1000.0 * float(sum(float(r_["resid_ss"]) for r_ in rows[:i])),
                outlet_cum_L=1000.0 * float(np.asarray(zz["outlet_vol"], float)[1:i + 1].sum()),
                spill_cum_L=1000.0 * float(np.asarray(zz["spill"], float)[1:i + 1].sum()),
                inflow_cum_L=1000.0 * float(np.asarray(zz["network_inflow"], float)[1:i + 1].sum()),
                exchange_cum_L=1000.0 * float((np.asarray(zz["exchange_rate"], float)[1:i + 1] * dt).sum()),
                return_cum_L=1000.0 * float((np.asarray(zz["return_seg"], float)[1:i + 1].sum(axis=1) * dt).sum()))


_DQ = ("storage_L", "pond_L", "pending_L", "source_total_L", "source_booked_L", "runoff_L", "resid_ss_cum_L", "outlet_cum_L", "spill_cum_L",
       "inflow_cum_L", "exchange_cum_L", "return_cum_L")


def _boundary_ext(out, arms, cfg):
    """Review 2026-11-12 §1, §12: every §9-11 quantity at the 81 coarse boundaries for the five pairs, with the relative first-nonzero;
    H's half boundaries against R_h's booked piece-0 outputs (pressure, saturation, sump pond, the host totals)."""
    import w4b1dd_diag as dd
    from parflow.tools.io import read_pfb
    Z = {a_: np.load(os.path.join(out, a_, "coupled.npz"), allow_pickle=True) for a_ in arms}
    RW = {a_: json.loads(str(Z[a_]["rows"])) for a_ in arms}
    res = {}
    for x, y_ in (("H", "Cid"), ("Rh", "Cid"), ("H", "Rh"), ("Q", "H"), ("Q", "Cid")):
        if x not in arms or y_ not in arms:
            res[f"{x}-{y_}"] = dict(read=False, why="an arm did not run")
            continue
        per = []
        try:
            for p_ in range(81):
                vx = _diag_values(dd.load_ck(_ck_path(out, x, p_)), Z[x], RW[x], p_ * SPLIT[x], cfg)
                vy = _diag_values(dd.load_ck(_ck_path(out, y_, p_)), Z[y_], RW[y_], p_ * SPLIT[y_], cfg)
                d_ = {qq: vx[qq] - vy[qq] for qq in _DQ if vx[qq] is not None and vy[qq] is not None}
                d_["press_max_m"] = float(np.max(np.abs(vx["press"] - vy["press"])))
                d_["sump_press_max_m"] = float(max(np.max(np.abs(vx["press"][:, jj, ii] - vy["press"][:, jj, ii])) for jj, ii in cfg.sump_cells))
                d_["satur_max"] = (None if vx["satur"] is None or vy["satur"] is None else float(np.max(np.abs(vx["satur"] - vy["satur"]))))
                d_["_scale"] = {qq: max(abs(vx[qq]), abs(vy[qq])) for qq in _DQ if vx[qq] is not None and vy[qq] is not None}
                per.append(d_)
        except Exception as err:                                   # noqa: BLE001 -- recorded: unread
            res[f"{x}-{y_}"] = dict(read=False, why=repr(err), n=len(per))
            continue
        summ = {}
        for qq in list(_DQ) + ["press_max_m", "sump_press_max_m", "satur_max"]:
            vals = [d_.get(qq) for d_ in per]
            ok = [(n_, w_) for n_, w_ in enumerate(vals) if w_ is not None]
            if not ok:
                continue
            n_max = max(ok, key=lambda t_: abs(t_[1]))[0]
            sc = [(d_.get("_scale") or {}).get(qq, 1.0) for d_ in per] if qq in _DQ else [1.0] * len(per)
            summ[qq] = dict(max_abs=float(abs(vals[n_max])), at=n_max, signed_at_max=float(vals[n_max]),
                            first_nonzero=first_nonzero([w_ if w_ is not None else 0.0 for w_ in vals], sc))
        res[f"{x}-{y_}"] = dict(read=True, summary=summ,
                                rows_72_77=[{kk: w_ for kk, w_ in d_.items() if kk != "_scale"} for n_, d_ in enumerate(per) if 72 <= n_ <= 77])
    half = []
    if "H" in arms and "Rh" in arms:
        try:
            pr = json.loads(str(Z["Rh"]["piece_rows"]))
            for p_ in range(80):
                p0 = [x for x in pr if int(x["chunk"]) == p_ and int(x["piece"]) == 0][0]
                upto = [x for x in pr if (int(x["chunk"]), int(x["piece"])) <= (p_, 0)]
                ckh = dd.load_ck(os.path.join(out, "H", "checkpoints", f"c{2 * p_ + 2:04d}.npz"))
                P = np.asarray(read_pfb(os.path.join(out, "Rh", f"{p0['name']}.out.press.00001.pfb")), float)
                sp_ = os.path.join(out, "Rh", f"{p0['name']}.out.satur.00001.pfb")
                Sa = np.asarray(read_pfb(sp_), float) if os.path.exists(sp_) else None
                hh = ckh["host"]
                pond_h = 1000.0 * cfg.area * sum(float(np.asarray(hh["pond"], float)[c_]) for c_ in cfg.sump_cells)
                pond_r = 1000.0 * cfg.area * sum(max(float(P[-1][c_]), 0.0) for c_ in cfg.sump_cells)
                half.append(dict(parent=p_, press_max_m=float(np.max(np.abs(np.asarray(hh["press"], float) - P))),
                                 satur_max=(None if Sa is None or hh.get("satur") is None else float(np.max(np.abs(np.asarray(hh["satur"], float) - Sa)))),
                                 pond_L=pond_h - pond_r,
                                 source_total_L=1000.0 * (float(hh["source_total"]) - float(sum(float(x["source_in"]) for x in upto))),
                                 runoff_L=1000.0 * (float(hh["runoff_out"]) - float(sum(float(x["overland_out"]) for x in upto)))))
        except Exception as err:                                   # noqa: BLE001 -- recorded
            half.append(dict(error=repr(err)))
    ok_h = [x for x in half if "error" not in x]
    res["half_H-Rh"] = dict(n=len(ok_h), read=bool(len(ok_h) == 80), errors=[x for x in half if "error" in x][:3],
                            max={qq: float(max((abs(x[qq]) for x in ok_h if x.get(qq) is not None), default=0.0))
                                 for qq in ("press_max_m", "satur_max", "pond_L", "source_total_L", "runoff_L")},
                            rows=ok_h)
    return res


def _loc_sources(C, dkp, dkk):
    """§9-9's time-local envelope: the four checks' |d|/b by (observable, row, window): OBS windows are the endpoints, dense windows the
    K_fo parent chunks."""
    E2 = json.load(open(os.path.join(SRC_Z, "W4b2z_E2.json")))
    EK = json.load(open(os.path.join(SRC_Z, "W4b2z_EK.json")))
    dense = lambda vals: [(o_, r_, ("p", key[0]), abs(d_) / b_) for (o_, r_, key), (d_, b_) in (vals or {}).items() if b_]     # noqa: E731
    return dict(Kp=_obs_rows(E2["screen"]["rows"]) + dense(dkp), Kpp=_obs_rows(EK["screen"]["rows"]) + dense(dkk),
                IQ=_obs_rows(C["I_Q"].get("rows")) + dense(C["I_Q"].get("dense_values")),
                TQ=_obs_rows(C["T_Q"].get("rows")) + dense(C["T_Q"].get("dense_values")))


def _window(x):
    return ("p", int(x["id"][0])) if x["part"] == "dense" else str(x["t"])


def _exceed_summary(c_):
    """From the complete exceedance list: counts, extrema, parents and time ranges, rows by observable (review 2026-11-12 §7)."""
    ex = c_.get("exceed") or []
    out = dict(n=len(ex), obs=sum(1 for x in ex if x["part"] == "obs"), dense=sum(1 for x in ex if x["part"] == "dense"))
    dn = [x for x in ex if x["part"] == "dense"]
    if dn:
        byp = {}
        for x in dn:
            byp.setdefault(int(x["id"][0]), []).append(x)
        out["dense_by_parent"] = {str(p_): dict(n=len(v_), t=[min(x["t"] for x in v_), max(x["t"] for x in v_)]) for p_, v_ in sorted(byp.items())}
        out["dense_rows"] = {o_: sorted({x["row"] for x in dn if x["obs"] == o_}, key=str) for o_ in sorted({x["obs"] for x in dn})}
        mx = max(dn, key=lambda x: x["over_b"])
        out["dense_max"] = dict(over_b=mx["over_b"], obs=mx["obs"], row=mx["row"], t=mx["t"])
    return out


def stage_review(out, log=print):
    """The landed review's supplement (archive only, post hoc; E and the summary are not rewritten): the corrected clock inventories and
    H against R_h; R_h's piece contract in V; the full boundary diagnostic; the envelope with every contributor required and its time-local
    form; the populations frozen before Q - H, with ratios by observable and full counts; the dense split identity; the events against
    W‴ in full; the complete exceedance locations; two complete scorings; the binding (producer records and directory digests); the
    decision reconciled with its eligibility."""
    from collections import Counter
    j._refuse(out, STAGE_JSON["review"])
    _b_passed(out)
    E = fl._load_json(out, STAGE_JSON["E"])
    if E is None:
        raise SystemExit("E has not run: the review supplement reads beside it")
    mv = _require_manifest(out, "review")
    t0 = time.perf_counter()
    import w4b2 as w2
    import w4b2c as c2
    _psi, cfg, _S, _kw = w2.v4_kw("loam", "dry", c2._win("fo")["kind"], "L1")
    tw = _twin_side()
    durs = tw["durs"]
    arms = [a_ for a_ in ARMS if fl._load_json(out, STAGE_JSON[a_]) is not None]
    parts = {a_: _part_u(out, a_) for a_ in arms}
    audits = []
    clocks = {}
    for a_, p_ in parts.items():
        cl = p_["clock"] or {}
        fp = cl.get("c") or {}
        clocks[a_] = dict(label=cl.get("label"), steps=cl.get("steps"), failures=fp)
        if cl.get("label") != "as predicted":
            audits.append(f"{a_}: the clock {cl.get('label')}")
        for part in ("booked", "discarded"):
            if (fp.get(part) or {}).get("n_bad") or (fp.get(part) or {}).get("n_unread"):
                audits.append(f"{a_}: {part} evaluations with bad or unread blocks")
    hv = clock_vs(parts["H"]["recs"], parts["Rh"]["recs"], fine_schedule(durs, 2)) if "H" in parts and "Rh" in parts else None
    if hv is not None and (hv["differ"] or hv["unread"]):
        audits.append("H against R_h's clocks differ or are unread")
    evs = _rh_piece_evs(os.path.join(out, "Rh"), durs) if "Rh" in parts else []
    pid = piece_identities(evs) if evs else dict(pass_=False, n=0, why="no R_h evaluation pairs")
    ic1 = bool(evs) and all(e_.get("ic1_ok") for e_ in evs)
    if "Rh" in parts:
        V0 = parts["Rh"]["V"]
        parts["Rh"]["V"] = (bool(V0[0] and pid["pass_"] and ic1),
                            list(V0[1]) + ([] if pid["pass_"] else ["the piece identities fail"]) + ([] if ic1 else ["a piece-1 start"]))
    C = {nm: _compare(parts, *COMPARISONS[nm]) for nm in ("S_HC", "R_RC", "R_HR", "I_Q", "T_Q")}
    f1 = fine_schedule(durs, 1)
    ld = lambda p_: np.load(os.path.join(p_, "coupled.npz"), allow_pickle=True)       # noqa: E731
    zH, zK, zKK = ld(os.path.join(SRC_K, TWIN)), ld(os.path.join(SRC_Z, "Kp")), ld(os.path.join(SRC_Z, "Kpp"))
    m43 = dict(H32p=m43_check_u(zH, [40] * 80), Kp=m43_check_u(zK, [80] * 80), Kpp=m43_check_u(zKK, [80] * 80))
    sH = dense_samples(zH["m43_t"], zH["m43_V"], zH["m43_off"], f1, [40] * 80, 40)
    sK = dense_samples(zK["m43_t"], zK["m43_V"], zK["m43_off"], f1, [80] * 80, 80)
    sKK = dense_samples(zKK["m43_t"], zKK["m43_V"], zKK["m43_off"], f1, [80] * 80, 80)
    dkp = dense_part(sK, sH, durs, tw["bmap"], 1.0 / 3, tw["n_f"], ENDPOINTS, pair="QK", N=40, values=True,
                     m43_ok=(m43["Kp"]["pass_"], m43["H32p"]["pass_"]))
    dkk = dense_part(sKK, sK, durs, tw["bmap"], 1.0 / 3, tw["n_f"], ENDPOINTS, pair="same", N=80, values=True,
                     m43_ok=(m43["Kpp"]["pass_"], m43["Kp"]["pass_"]))
    E2 = json.load(open(os.path.join(SRC_Z, "W4b2z_E2.json")))
    EK = json.load(open(os.path.join(SRC_Z, "W4b2z_EK.json")))
    srcs = dict(Kp=_obs_rows(E2["screen"]["rows"]) + [tuple(x) for x in dkp.get("maxima") or []],
                Kpp=_obs_rows(EK["screen"]["rows"]) + [tuple(x) for x in dkk.get("maxima") or []],
                IQ=_obs_rows(C["I_Q"].get("rows")) + [tuple(x) for x in C["I_Q"].get("dense_maxima") or []],
                TQ=_obs_rows(C["T_Q"].get("rows")) + [tuple(x) for x in C["T_Q"].get("dense_maxima") or []])
    mm = margin_map(srcs, required=("Kp", "Kpp", "IQ", "TQ"))
    loc = local_margin(_loc_sources(C, dkp.get("values"), dkk.get("values")))
    env = {nm: (envelope(C[nm]["exceed"], mm) if C[nm]["state"] != "incomplete" else dict(reading="incomplete")) for nm in ("S_HC", "R_RC", "R_HR")}
    pop_o = [tuple(x["key"]) for x in (env["S_HC"].get("beyond") or []) if x["part"] == "obs"]
    pop_d = [(x["obs"], x["row"], tuple(x["id"])) for x in (env["S_HC"].get("beyond") or []) if x["part"] == "dense"]
    frozen = dict(obs=len(pop_o), dense=len(pop_d), at=time.strftime("%Y-%m-%dT%H:%M:%S"))
    C["S_QH"] = _compare(parts, *COMPARISONS["S_QH"])                 # computed only after the populations are frozen
    env["S_QH"] = envelope(C["S_QH"]["exceed"], mm) if C["S_QH"]["state"] != "incomplete" else dict(reading="incomplete")
    local = {}
    for nm in ("S_HC", "S_QH"):
        bl = wl = un = 0
        for x in C[nm]["exceed"]:
            m_ = loc.get((x["obs"], x["row"], _window(x)))
            if m_ is None:
                un += 1
            elif x["over_b"] > 1.0 + m_:
                bl += 1
            else:
                wl += 1
        local[nm] = dict(beyond=bl, within=wl, unreadable=un)
    by = {nm: {tuple(r_["key"]): r_ for r_ in C[nm].get("rows") or []} for nm in ("S_HC", "S_QH", "R_RC", "R_HR")}
    pops = {}
    for nm, pop, get, getb in (("obs", pop_o, lambda c_, kk: (by[c_].get(kk) or {}).get("d"), lambda kk: (by["S_HC"].get(kk) or {}).get("b")),
                               ("dense", pop_d, lambda c_, kk: (C[c_].get("dense_values") or {}).get(kk, (None, None))[0],
                                lambda kk: (C["S_HC"].get("dense_values") or {}).get(kk, (None, None))[1])):
        pairs, labs, mem, sgn = [], [], [], 0
        for kk in pop:
            hc, sr, sc, qh, b_ = get("S_HC", kk), get("R_RC", kk), get("R_HR", kk), get("S_QH", kk), getb(kk)
            if sr is not None and sc is not None:
                pairs.append((float(sr), float(sc)))
                sgn += int(sr != 0 and sc != 0 and (sr > 0) != (sc > 0))
            if hc is not None and qh is not None and b_:
                labs.append(trend_member(float(hc), float(qh), float(b_)))
                mem.append((kk[0], kk[1] if nm == "dense" else _rowkey(kk), float(hc), float(qh)))
        pops[nm] = dict(n=len(pop), dominance=dominance(pairs), trend=trend_pop(labs), counts=dict(Counter(labs)), cancellation=sgn,
                        coupling_inequality=sum(1 for sr, sc in pairs if abs(sc) >= 2.0 * abs(sr)), ratios_by_obs=ratios_by_obs(mem),
                        ratio_all=ratios_by_obs([("all", 0, h_, q_) for _o, _r, h_, q_ in mem]).get("all"))
    trs = [pops[x]["trend"] for x in ("obs", "dense") if pops[x]["n"]]
    pkg_trend = "not read (empty)" if not trs else ("decreasing" if all(x == "decreasing" for x in trs) else "not decreasing")
    pkg_dom = package_label(pops["obs"]["dominance"], pops["dense"]["dominance"])
    vals = {}
    if all(a_ in parts and parts[a_]["dense"] for a_ in ("Cid", "H", "Rh")):
        for key in parts["Cid"]["dense"]["ids"]:
            ob = [_dense_obs(parts[a_]["dense"]["ids"][key][1], tw["n_f"]) for a_ in ("Cid", "H", "Rh")]
            for ok_ in ob[0]:
                vals[(ok_[0], ok_[1], key)] = (ob[0][ok_], ob[1][ok_], ob[2][ok_])
    dsplit = dense_split_check(C["S_HC"].get("dense_values"), C["R_RC"].get("dense_values"), C["R_HR"].get("dense_values"), vals)
    if not dsplit["pass_"]:
        audits.append("the dense split identity fails")
    bd = _boundary_ext(out, arms, cfg)
    for kk, b_ in bd.items():
        if isinstance(b_, dict) and b_.get("read") is False:
            audits.append(f"the boundary diagnostic {kk} unread")
    ev3 = {a_: ((p_["P"].get("events") or {}).get("events")) for a_, p_ in parts.items()}
    for a_, p_ in parts.items():
        m40 = i.m40_check(p_["X"].get("M40"), i.M40_PER_CHUNK * len(arm_schedule(a_, durs)))
        if not m40.get("pass_"):
            audits.append(f"{a_}: M40")
    keys = ["B", "B2", "B3", "B4", "B5", "A", "N", "I", "I2", "E", "summary"] + list(ARMS)
    expected = [os.path.join(out, f"{STAGE_JSON[x]}.json") for x in keys]
    expected += [os.path.join(out, f"{_m_key(a_)}.json") for a_ in ARMS] + [os.path.join(out, f"{_m2_key(a_)}.json") for a_ in ("Q", "QT", "Rh")]
    expected += [os.path.join(out, f"M_{a_}_meter.npz") for a_ in ARMS] + [os.path.join(out, f"M2_{a_}_meter.npz") for a_ in ("Q", "QT", "Rh")]
    expected += [os.path.join(out, "M2_Rh_pieces_meter.npz")]
    for a_ in ARMS:
        expected += [os.path.join(out, a_, f_) for f_ in ("coupled.npz", "iterates.json", "iterates.jsonl")]
    inv = inventory(expected)
    ivv = inventory_verify(inv)
    digests = {d_: dir_digest(os.path.join(out, d_)) for d_ in (list(ARMS) + [f"M_{a_}" for a_ in ARMS] + [f"M2_{a_}" for a_ in ("Q", "QT", "Rh")] + ["N"])
               if os.path.isdir(os.path.join(out, d_))}
    if not ivv["pass_"]:
        audits.append(f"the binding: {ivv['why'][:2]}")
    rec_of = lambda x: fl._load_json(out, STAGE_JSON[x]) or {}                # noqa: E731
    elig = dict(B5=rec_of(B_KEY).get("all_pass") is True, A=rec_of("A").get("pass_") is True, I2=rec_of("I2").get("pass_") is True,
                N=rec_of("N").get("pass_") is True, E=bool(E), binding=bool(ivv["pass_"]))
    st = dict(validity=dict(binding=elig["binding"], B=elig["B5"], A=elig["A"], N=elig["N"], I=elig["I2"]),
              complete={a_: bool(parts[a_]["complete"]) if a_ in parts else False for a_ in ARMS},
              **{nm: C[nm]["state"] for nm in COMPARISONS}, env={nm: (env.get(nm) or {}).get("reading") for nm in ("S_HC", "S_QH")},
              trend=pkg_trend, dominance=pkg_dom, audits=audits)
    dec = reconcile_decision(decision_u(st), elig)
    dec["label"] = REVIEW_LABEL
    ev = _evidence(out)
    ev_reg = dict(P1=ev["P1"], P2=ev["P2"], P3=ev["P3"])
    reg = {pid_: (score_P(pid_, ev_reg[pid_]) if pid_ in ev_reg else dict(claim=PREDICTIONS[pid_], clauses={}, hit=None,
                                                                         why="no fine-arm evidence under the registered gate I"))
           for pid_ in PREDICTIONS}
    ev_post = dict(ev, P3=dict(I_pass=(rec_of("I2").get("pass_") if rec_of("I2") else None)))
    post = {pid_: score_P(pid_, ev_post.get(pid_)) for pid_ in PREDICTIONS}
    slim = lambda c_: {kk: c_.get(kk) for kk in ("state", "obs", "dense")}                            # noqa: E731
    rec = dict(prereg=PREREG, post_hoc="the landed review's supplement (archive only), after §8-5 and §8-7", manifest_check=mv,
               clocks=clocks, clock_H_vs_Rh=(None if hv is None else dict(differ=len(hv["differ"]), unread=len(hv["unread"]), read=hv["read"])),
               rh_pieces=dict(pid, ic1_ok=ic1), rh_V=parts.get("Rh", {}).get("V"), comparisons={nm: slim(c_) for nm, c_ in C.items()},
               exceed_summary={nm: _exceed_summary(c_) for nm, c_ in C.items()},
               envelope={nm: {kk: w_ for kk, w_ in (e_ or {}).items() if kk not in ("beyond", "within")} for nm, e_ in env.items()},
               envelope_missing=sorted(f"{kk[0]}|{kk[1]}" for kk, w_ in mm.items() if w_.get("m") is None)[:50],
               envelope_local=local,
               twin_dense=dict(Kp=dict(state=dkp["state"], max=dkp["max_over_b"], at=dkp.get("at"), m43=m43["Kp"]["pass_"]),
                               Kpp=dict(state=dkk["state"], max=dkk["max_over_b"], at=dkk.get("at"), m43=m43["Kpp"]["pass_"]),
                               H32p_m43=m43["H32p"]["pass_"]),
               populations=dict(frozen=frozen, **pops, package_trend=pkg_trend, package_dominance=pkg_dom), dense_split=dsplit,
               boundary=bd, events_W3=ev3, scores=dict(registered=reg, post_hoc=post), binding=dict(inventory=ivv, digests=digests, files=inv),
               eligibility=elig, audits=audits, decision=dec, wall_s=time.perf_counter() - t0)
    _save(out, STAGE_JSON["review"], rec)
    log(f"  review: decision {dec.get('row')} (complete {dec.get('complete')}); audits {audits[:4]}; H vs R_h {rec['clock_H_vs_Rh']}; R_h pieces "
        f"{pid.get('pass_')} ({pid.get('n')}); dense split {dsplit['pass_']} ({dsplit['n']}); trend {pkg_trend}; dominance {pkg_dom}; {rec['wall_s']:.0f} s")


# ==== the command line ===============================================================================================================================
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stage", required=True, choices=["B", "B2", "B3", "B4", "B5", "A", "N", "M", "M2", "I", "I2", "E", "summary", "review"] + list(ARMS))
    ap.add_argument("--arm", choices=list(ARMS))
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--battery-deviation", default=None)
    a = ap.parse_args()
    out = os.path.expanduser(a.out)
    dev = a.battery_deviation
    if a.stage in ("B", "B2", "B3", "B4", "B5"):
        stage_B(out, deviation=dev, key=a.stage)
    elif a.stage == "review":
        stage_review(out)
    elif a.stage == "A":
        stage_A(out)
    elif a.stage == "N":
        stage_N(out, deviation=dev)
    elif a.stage in ARMS:
        stage_run(out, a.stage, deviation=dev)
    elif a.stage in ("M", "M2"):
        if not a.arm:
            raise SystemExit(f"--stage {a.stage} needs --arm")
        stage_M(out, a.arm, deviation=dev, key=a.stage)
    elif a.stage in ("I", "I2"):
        stage_I(out, key=a.stage)
    elif a.stage == "E":
        stage_E(out)
    else:
        stage_summary(out)


if __name__ == "__main__":
    main()
