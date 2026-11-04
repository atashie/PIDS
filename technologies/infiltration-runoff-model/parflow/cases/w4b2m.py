#!/usr/bin/env python3
"""W4b-2m (docs/plans/2026-11-03-W4b-2m-candidate-tolerance-prereg.md): the tolerance at the candidate, and the rain-off pond at finer
host steps.
    W32, W16   H32''s and H16''s booked chunk 73 (the first chunk after rain-off) replayed from their archived starts with step_div 1, 2,
               4, 8 (host MaxStep /32../256 and /16../128), tol_mult 1, metered: the sump pond at the chunk's end
    H32pp      H32'': W4b-2k's run record for H32' with host_tol_factor 0.0001 (ResidualTol 1e-10), nothing else

    B        tests/test_w4b2m.py, test_w4b2k.py, test_w4b2h.py, test_w4b2j.py (+ the network and cases suites if shared code changed) -> W4b2m_B.json
    W        W32 and W16 under one 10-min deadline: the replays, their meters, the norm gate                     -> W4b2m_W.json
    EW       W's reading (§3.4): settling / not settling / mixed / incomplete; the local check; the projection for K'  -> W4b2m_EW.json
    H32pp    the coupled run (after B; W gates nothing)                                                              -> W4b2m_H32pp.json
    M        H1's meter on H32'''s booked chunks under a 15-min deadline (W4b-2k's replay loop)                      -> W4b2m_M_H32pp.json
    E        D, acceptance and V; tol32 = H32'' - H32' (§3.3) and C''s tolerance status; the reported and descriptive parts -> W4b2m_E.json
    summary  the predictions, clause by clause (§3.6)                                                               -> W4b2m_gates.json

W4b-2k's construction, gates, readers, bounded launcher and meter loop are reused by import, unchanged (`parflow/cases/w4b2k.py` at
`6c41a6f`). Read only: ~/parflow-runs/w4b2k/ (H16', H32', their JSONs, W4b2k_E.json, W4b2k_window.json) and through the readers
~/parflow-runs/w4b2h/, w4b2j/, w4b2i/, w4b2v/, w4b2q/, w4b2s/. Every run directory is fresh; a JSON once written is not rewritten.
`pmset -g batt` is read before every launch (B, W, H32'', its meter); a battery launch needs --battery-deviation naming a W4b-2m §8 entry.

    PARFLOW_DIR=~/parflow/install caffeinate -s -i .venv/bin/python parflow/cases/w4b2m.py --stage W --out ~/parflow-runs/w4b2m
"""
import argparse
import contextlib
import copy
import glob
import json
import os
import subprocess
import sys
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
import w4b1f_loam as fl                                            # noqa: E402

PREREG = "docs/plans/2026-11-03-W4b-2m-candidate-tolerance-prereg.md"
OUT = os.path.expanduser("~/parflow-runs/w4b2m")
SRC_K = k.OUT
T_B = k.T_B
RUN, TWIN = "H32pp", "H32p"
TOL_FACTOR, TWIN_TOL_FACTOR = 0.0001, 0.001
CAP_MIN = 180
CHANGE = "H32' with host_tol_factor 0.0001 (ResidualTol 1e-10) in place of 0.001"
W_CHUNK = 73
W_SETS = dict(W32="H32p", W16="H16p")
STEP_DIVS = (1, 2, 4, 8)
W_DEADLINE_S = 10 * 60.0
M_DEADLINE_S = k.M_DEADLINE_S
ID_TOL_L = 1e-9                                                    # §3.4: the identity of the step_div-1 replays
LITRE = k.LITRE
N_CHUNKS = k.N_CHUNKS
TOLK = k.TOLK
STAGE_JSON = dict(B="W4b2m_B", W="W4b2m_W", EW="W4b2m_EW", H32pp="W4b2m_H32pp", E="W4b2m_E", summary="W4b2m_gates")
RUN_PATH = k.RUN_PATH + ("parflow/cases/w4b2m.py",)


def _m_key(arm=RUN):
    return f"W4b2m_M_{arm}"


def _clock():
    return time.perf_counter()


# ==== the run (§2: H32''s record with host_tol_factor 0.0001, nothing else) ==============================================================
def _arm_record(arm=RUN):
    rec = k._arm_record(TWIN)
    base = dict(prereg=k.PREREG, run=TWIN, host_tol_factor=rec["host_tol_factor"])
    rec.update(prereg=PREREG, tag=arm, arm=arm, change=CHANGE, cap_min=CAP_MIN, base=base, host_tol_factor=TOL_FACTOR)
    return rec


@contextlib.contextmanager
def _as_j(arm, rec):
    saved = (j._arm_record, j.PREREG, j.CHANGE)
    j._arm_record = lambda _a: copy.deepcopy(rec)
    j.PREREG = PREREG
    j.CHANGE = dict(saved[2], **{arm: CHANGE})
    try:
        yield
    finally:
        j._arm_record, j.PREREG, j.CHANGE = saved


def _arm_run(out, arm=RUN, log=print):
    """§2: exactly W4b-2j's _arm_run with H32''s record and host_tol_factor 0.0001."""
    rec = _arm_record(arm)
    with _as_j(arm, rec):
        return j._arm_run(out, arm, log)


# ==== §3.1 the deck gates (pure) ===========================================================================================================
def expected(rung):
    return k.expected_tol(rung, TOL_FACTOR)


def deck_gate_H(first, first_twin, decks):
    """H32''s first deck equals H32''s except ResidualTol (1e-10 against 1e-9); every deck at its rung with factor 0.0001."""
    return k.deck_gate_coupled(first, first_twin, decks, factor=TOL_FACTOR, twin_factor=TWIN_TOL_FACTOR)


def deck_gate_dir_H(wd, twin_dir):
    try:
        first = pf_logs.read_pfidb(os.path.join(wd, "c0000a0.pfidb"))
        twin = pf_logs.read_pfidb(os.path.join(twin_dir, "c0000a0.pfidb"))
        decks = {os.path.basename(p)[:-len(".pfidb")]: pf_logs.read_pfidb(p) for p in sorted(glob.glob(os.path.join(wd, "c*.pfidb")))}
    except (OSError, ValueError, IndexError) as err:
        return dict(pass_=False, why=[f"the decks are not read: {err!r}"], differ=None, n_decks=0, bad=[])
    return deck_gate_H(first, twin, decks)


def deck_gate_w(arch, rep, step_div):
    """A W replay's deck: exactly replay_db(., 1, step_div)'s keys changed (DumpInterval, the print keys, and for step_div > 1 InitialStep
    and MaxStep), ResidualTol unchanged."""
    exp, ch = q.replay_db(dict(arch or {}), 1.0, float(step_div))
    rep = dict(rep or {})
    why = []
    if rep != exp:
        why.append(f"the replayed deck differs from replay_db's in {sorted(x for x in set(rep) | set(exp) if rep.get(x) != exp.get(x))[:10]}")
    if TOLK in ch:
        why.append("ResidualTol changed")
    if step_div != 1 and not {"TimeStep.InitialStep", "TimeStep.MaxStep"} <= set(ch):
        why.append("InitialStep or MaxStep not divided")
    return dict(pass_=not why, why=why, changed=sorted(ch))


def _w_deck(src_dir, name, d, step_div):
    try:
        return deck_gate_w(pf_logs.read_pfidb(os.path.join(src_dir, f"{name}.pfidb")), pf_logs.read_pfidb(os.path.join(d, f"{name}.pfidb")), step_div)
    except (OSError, ValueError, IndexError) as err:
        return dict(pass_=False, why=[f"the decks are not read: {err!r}"], changed=None)


# ==== W: the replays of chunk 73 (§2, §3.4) ==================================================================================================
def _w_meter(d, name, g, reg, src_dir, rows, s_):
    """W4b-2k's meter on one W replay (M-I1 / M-I2 against the archive at step_div 1 only), the norm gate, and the sump pond at the end."""
    fields, _m = k._meter_chunk(d, name, g, reg, src_dir, rows, W_CHUNK, s_ == 1, False)
    end = fields.get("end") or {}
    rp = end.get("R_pond")
    tot = float(np.sum(rp)) if rp is not None and len(rp) else None              # Codex's landed review 2026-11-04 §10: no rows, no pond
    fields["pond_L"] = (tot / LITRE) if tot is not None and np.isfinite(tot) else None
    fields["pond_domain_L"] = (float(end["pond"]) / LITRE) if end.get("pond") is not None else None
    fields.pop("rows", None)
    return fields


def w_set(out, label, src_dir, name, rows, divs, g, reg, deadline, clock=None, log=print):
    """One W set: the booked chunk `name` of src_dir replayed at each step_div, tol_mult 1, through W4b-2k's bounded launcher; the clock read
    just before each launch and after each meter (W4b-2k §9-5 as hardened)."""
    clock = clock or _clock
    base = os.path.join(out, label)
    if os.path.exists(base):
        raise SystemExit(f"{base} exists: a W directory is fresh")
    os.makedirs(base)
    recs = []
    info = dict(deadline_hit=False, error=None, staged_not_launched=None, deadline=float(deadline))
    t0 = time.perf_counter()
    for s_ in divs:
        d = os.path.join(base, f"s{s_}")
        try:
            q.stage_replay(src_dir, name, d, 1.0, float(s_))
            deck = _w_deck(src_dir, name, d, s_)
        except Exception as err:                                   # noqa: BLE001 -- recorded; the set ends
            info["error"] = f"s={s_} staging: {err!r}"
            recs.append(dict(s=s_, name=name, stalled=True, complete=False, why="error"))
            break
        rem = float(deadline) - float(clock())
        if rem <= 0.0:
            info["deadline_hit"], info["staged_not_launched"] = True, s_
            log(f"    {label}: the deadline reached before s={s_}'s launch")
            break
        limit = min(k.CHILD_CAP_S, rem)
        try:
            rr = k.run_replay_bounded(d, name, limit)
        except Exception as err:                                   # noqa: BLE001 -- recorded; the set ends
            info["error"] = f"s={s_}: {err!r}"
            recs.append(dict(s=s_, name=name, stalled=True, complete=False, why="error", limit_s=limit))
            break
        rec = dict(s=s_, name=name, deck=deck)
        rec.update(rr)
        rec["limit_s"] = limit
        if not rr["complete"]:
            at_deadline = bool(rr.get("capped") and limit < k.CHILD_CAP_S)
            rec.update(stalled=True, why=("deadline" if at_deadline else "not complete"))
            recs.append(rec)
            log(f"    {label} s={s_}: not complete (rc {rr.get('rc')}, capped {rr.get('capped')})")
            if at_deadline:
                info["deadline_hit"] = True
                break
            continue
        try:
            rec.update(_w_meter(d, name, g, reg, src_dir, rows, s_))
        except Exception as err:                                   # noqa: BLE001 -- recorded; the replay is not read
            rec.update(stalled=True, why=f"meter: {err!r}")
            recs.append(rec)
            info["error"] = f"s={s_} meter: {err!r}"
            continue
        recs.append(rec)
        log(f"    {label} s={s_}: pond {rec.get('pond_L')} L, {rec.get('steps')} steps, norms {(rec.get('norms') or {}).get('state')}, {rr['wall_s']:.1f} s")
        over = float(clock()) - float(deadline)
        if over > 0.0:
            rec["over_deadline_s"] = over
            info["deadline_hit"] = True
            break
    info["wall_s"] = time.perf_counter() - t0
    return recs, info


def w_state(d):
    """§3.4: 'settling' (each change at most half the last), 'not settling' (a change at least the last), 'mixed' otherwise. At exactly
    half the rule reads 'settling' (<=); at exactly equal 'not settling' (>=). With all three changes zero both rows hold, and 'settling'
    is read because it is the first row (the registered order); no tolerance is added to the frozen rule."""
    d2, d3, d4 = (abs(float(x)) for x in d)
    if d3 <= d2 / 2.0 and d4 <= d3 / 2.0:
        return "settling"
    if d3 >= d2 or d4 >= d3:
        return "not settling"
    return "mixed"


def w_reading(W, resp_b=None):
    """§3.4 on W's record: complete = all eight replays to their stop time and metered, every W deck gate and norm gate passing, no deadline,
    and the identity (p1 and q1 equal the ledger's pond within 1e-9 L, M-I1 exact); then the state of d2, d3, d4. Reported: the
    q-sequence, the local /16 -> /32 check |q2 - p1|, the first-order extrapolation when settling (labelled), the projection for K'."""
    W = W or {}
    why, vals, ident, refs = [], {}, [], {}
    if W.get("deadline_expired"):
        why.append("W past its deadline")
    for label in W_SETS:
        S = (W.get("sets") or {}).get(label) or {}
        info = S.get("info") or {}
        if info.get("deadline_hit"):
            why.append(f"{label}: the deadline stopped it")
        if info.get("error"):
            why.append(f"{label}: error {info['error']}")
        recs = S.get("recs") or []
        by = {}
        for x in recs:                                             # Codex's landed review 2026-11-04 §10: each replay once, named
            s_ = int(x["s"])
            if s_ in by:
                why.append(f"{label} s={s_}: replayed more than once")
            by[s_] = x
            if S.get("name") is None or x.get("name") != S.get("name"):
                why.append(f"{label} s={s_}: the chunk is {x.get('name')!r}, the set's {S.get('name')!r}")
        v = {}
        for s_ in STEP_DIVS:
            x = by.get(s_)
            if x is None:
                why.append(f"{label} s={s_}: not replayed")
                continue
            if x.get("stalled") or not x.get("complete"):
                why.append(f"{label} s={s_}: not complete ({x.get('why')})")
                continue
            if not (x.get("deck") or {}).get("pass_"):
                why.append(f"{label} s={s_}: the deck gate fails")
            if (x.get("norms") or {}).get("state") != "pass":
                why.append(f"{label} s={s_}: the norm gate {(x.get('norms') or {}).get('state')}")
            if x.get("pond_L") is not None and np.isfinite(float(x["pond_L"])):
                v[s_] = float(x["pond_L"])
            else:
                why.append(f"{label} s={s_}: no pond")
        vals[label] = v
        ref = S.get("ref_L")
        refs[label] = ref
        x1 = by.get(1)
        if x1 is not None and 1 in v and ref is not None:
            i1 = x1.get("I1") or {}
            ok = bool(abs(v[1] - float(ref)) <= ID_TOL_L and i1.get("exact") and i1.get("pass_"))     # M-I1 whole, the pressure exact
            ident.append(ok)
            if not ok:
                why.append(f"{label}: the identity fails (pond {v[1]!r} against the ledger's {ref!r}; M-I1 exact {i1.get('exact')}, "
                           f"pass {i1.get('pass_')})")
        else:
            ident.append(None)
            why.append(f"{label}: the identity is not read")
    identity = False if False in ident else (None if None in ident else True)
    P = [vals.get("W32", {}).get(s_) for s_ in STEP_DIVS]
    Q = [vals.get("W16", {}).get(s_) for s_ in STEP_DIVS]
    d = [None if (a is None or b is None) else b - a for a, b in zip(P[:-1], P[1:])]
    complete = not why
    state = w_state(d) if (complete and None not in d) else "incomplete"
    local = abs(Q[1] - P[0]) if (Q[1] is not None and P[0] is not None) else None
    base = (P[0] - Q[0]) if (P[0] is not None and Q[0] is not None) else None
    proj = (d[0] / base * float(resp_b)) if (d[0] is not None and base and resp_b is not None) else None
    extra = None
    if state == "settling":                                        # §3.4's first-order extrapolation: halving a first-order error halves
        extra = P[3] + d[2]                                        # the change, so the remainder past p8 is d4 (Codex's review §10)
    return dict(state=state, complete=complete, identity=identity, why=why[:30], p=P, q=Q, d=d, refs=refs, local_check_L=local, projection_b=proj,
                resp_b=resp_b, extrapolation_L=extra,
                note="p: H32''s chunk 73 at MaxStep /32, /64, /128, /256; q: H16''s at /16, /32, /64, /128 (its own InitialStep); "
                     "step_div divides InitialStep and MaxStep together; the first-order extrapolation (settling only) and the projection "
                     "are inputs, not readings")


# ==== §3.3 T: tol32 and the tolerance status (pure) =======================================================================================
def tol32(items_x, acc_x, D_x, items_y, acc_y, keys):
    """tol32 = H32'' - H32' by W4b-2k's screen: three states at b/3 on the frozen keys, incomplete also when D fails on H32''."""
    return k.screen(items_x, acc_x, RUN, D_x, items_y, acc_y, TWIN, None, keys)


def tol_gate(t32, valid_x, valid_y):
    """§3.3 as registered: tol32 reads only when both members are complete, V included (Codex's landed review 2026-11-04 §9). A failed
    or unread V on either makes the gate 'incomplete'; the screen's own state is kept beside it."""
    screen = (t32 or {}).get("state")
    why = [f"{arm}: V {'fails' if v is False else 'not read'}" for arm, v in ((RUN, valid_x), (TWIN, valid_y)) if v is not True]
    return dict(state=("incomplete" if why or screen is None else screen), screen=screen, why=why)


def _twin_valid(Ek):
    """H32''s V: W4b-2k's review re-reading (its corrected readers) when it reads it, else the landed E's; None when neither does."""
    R = fl._load_json(SRC_K, "W4b2k_review")
    v = (((R or {}).get("runs") or {}).get(TWIN) or {}).get("valid")
    if v is None:
        v = ((((Ek or {}).get("runs") or {}).get(TWIN) or {}).get("V") or {}).get("valid")
    return v


def tol_status(state):
    return {"pass": "pass (x0.001 against x0.0001 at /32)", "exceeds": "exceeds"}.get(state, "untested (incomplete)")


def beyond(items, arm):
    return sorted(list(j._key(x)) for x in items if x.get("comparable") and j._read(x, arm)
                  and h._num(((x.get("contrib") or {}).get(arm) or {}).get("e")) > h._num(x.get("b")))


# ==== §3.6 the predictions (pure) ===========================================================================================================
ORDER = ["P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8", "P9", "P10"]
CLAIMS = dict(P1="B passes on its first reading",
              P2="W's identity: p1 and q1 reproduce the ledger's pond within 1e-9 L, M-I1 exact",
              P3="the local /16 -> /32 check: |q2 - 0.436900| <= 0.0108 L",
              P4="W reads 'settling', with d2 in [+0.03, +0.08] L",
              P5="H32'' complete: accepted, t_b, no flag, no rung-2 chunk, M40, strict M43, D, V; no native solver failure",
              P6="H32'''s accepted host steps 2,723, with one dump retry at chunk 76",
              P7="H32'''s accepted Newton iterations in 6,300-9,000",
              P8="tol32 passes, with largest |d| <= 0.02 b",
              P9="|H32'''s full residual at t_b| <= 0.003 L",
              P10="H32'' against W''': within budget except H32''s 35 items by key, and every event record within")
_STATE = {"settling": True, "not settling": False, "mixed": False}
P3_REF_L = 0.436900                                                # §3.6 P3 as registered: |q2 - 0.436900| <= 0.0108 L


def _b(f, key):
    v = f.get(key)
    return None if v is None else bool(v)


def _eq(f, key, val):
    v = f.get(key)
    return None if v is None else v == val


def score_predictions(B, EW, E):
    """Clause by clause (W4b-2k §9-6): a miss if any clause is a readable miss, a hit if every clause is a readable hit, else not scoreable."""
    C = {p: {} for p in ORDER}
    C["P1"]["B"] = bool((B or {}).get("all_pass")) if B is not None else None
    rd = (EW or {}).get("reading") or {}
    C["P2"]["identity"] = rd.get("identity")
    qq = rd.get("q") or [None, None]
    C["P3"]["|q2 - 0.436900| <= 0.0108 L"] = (abs(float(qq[1]) - P3_REF_L) <= 0.0108) if len(qq) > 1 and qq[1] is not None else None
    C["P4"]["settling"] = _STATE.get(rd.get("state"))
    dd = rd.get("d") or [None]
    C["P4"]["d2 in [0.03, 0.08]"] = (0.03 <= float(dd[0]) <= 0.08) if dd and dd[0] is not None else None
    f = (E or {}).get("facts") or {}
    if f:
        m43 = None if f.get("M43") is None or f.get("M43_chunks") is None else bool(f["M43"] and f["M43_chunks"] == N_CHUNKS)
        C["P5"].update({"t_b": _b(f, "reached_t_b"), "accepted": _eq(f, "acceptance", "accepted"), "no flag": _eq(f, "flagged", []),
                        "no rung 2": _eq(f, "rung2", []), "M40": _b(f, "M40"), "M43": m43, "D": _b(f, "D"), "V": _b(f, "valid"),
                        "no native failure": _eq(f, "native_failures", 0)})          # a missing fact unread (Codex's review §10)
        if f.get("reached_t_b"):
            C["P6"]["steps"] = _eq(f, "steps", 2723)
            C["P6"]["one dump retry at chunk 76"] = None if f.get("dump_retries") is None else k._retry76(f["dump_retries"])
            C["P7"]["Newton"] = None if f.get("nni") is None else bool(6300 <= int(f["nni"]) <= 9000)
        else:
            C["P6"]["t_b"] = C["P7"]["t_b"] = None
        t32 = (E or {}).get("tol32") or {}
        C["P8"]["tol32"] = k._ST.get(((E or {}).get("tol_gate") or t32).get("state"))     # the gated state when recorded (§9 of the review)
        C["P8"]["<= 0.02 b"] = k._bound(t32, 0.02)
        C["P9"]["<= 0.003 L"] = (abs(float(f["R_L"])) <= 0.003) if (f.get("valid") and f.get("reached_t_b") and f.get("R_L") is not None) else None
        C["P10"]["35 items"] = _eq(f, "n_beyond", 35)
        C["P10"]["H32''s by key"] = _b(f, "beyond_equal")
        C["P10"]["events"] = k._p13(f)
    return {p: dict(claim=CLAIMS[p], hit=k._all(C[p]), clauses=C[p]) for p in ORDER}


# ==== the review diagnostics (Codex's landed review 2026-11-04; post hoc, archive only, gating nothing) ===================================
def ladder_diag(rd, resp_b):
    """From W's reading: the gaps at equal MaxStep (p_s - q_2s), the same projection formula on W16's equal-cap /32 -> /64 change, the
    apparent orders log2|d_i / d_i+1| (descriptive, not asymptotic orders), and the share of p1 - q1 that halving from H16''s start leaves."""
    p, q_, d = list(rd.get("p") or [None] * 4), list(rd.get("q") or [None] * 4), list(rd.get("d") or [None] * 3)
    ok = lambda *xs: all(x is not None for x in xs)
    base = (p[0] - q_[0]) if ok(p[0], q_[0]) else None
    return dict(equal_cap_gaps_L=[(p[x] - q_[x + 1]) if ok(p[x], q_[x + 1]) else None for x in range(3)],
                projection_W16_b=((q_[2] - q_[1]) / base * float(resp_b)) if (ok(q_[1], q_[2], resp_b) and base) else None,
                apparent_orders=[float(np.log2(abs(d[x] / d[x + 1]))) if (ok(d[x], d[x + 1]) and d[x] and d[x + 1]) else None for x in range(2)],
                left_fraction=((p[0] - q_[1]) / base) if (ok(p[0], q_[1]) and base) else None,
                note="post hoc; the gaps combine start state, startup step and forcing; the W16 projection shows the formula's sensitivity "
                     "to the replay family, not a prediction for K'")


def start_storage_L(rec):
    """A replay's start storage (phi S V + Ss V p S over the domain, L): the end state's less the metered changes dS and dSs."""
    end, tot = (rec or {}).get("end") or {}, (rec or {}).get("totals") or {}
    if end.get("storage") is None or tot.get("dS") is None or tot.get("dSs") is None:
        return None
    return (float(end["storage"]) - float(tot["dS"]) - float(tot["dSs"])) / LITRE


def field_diff(a, b):
    dd = np.abs(np.asarray(b, dtype=float) - np.asarray(a, dtype=float))
    return dict(n_differ=int((dd > 0).sum()), max_abs=float(dd.max()) if dd.size else 0.0, n_cells=int(dd.size))


def startup(rows, db):
    """The seed (the deck's InitialStep: ParFlow grows and clamps it before the first step) and the first three accepted steps."""
    first = [float(x[1]) for x in list(rows)[:3]]
    return dict(seed_d=float(db["TimeStep.InitialStep"]), max_step_d=(float(db["TimeStep.MaxStep"]) if "TimeStep.MaxStep" in db else None),
                first_steps_d=first, first_steps_s=[x * 86400.0 for x in first])


def _sha(path):
    import hashlib
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def stage_review(out, log=print):
    """Codex's landed review (2026-11-04): the corrected readers on the landed archive (W's reading, the tolerance gate with V on both
    members, the clause scores) against the landed readings, and the review's diagnostics read from the archive: chunk 73's two start
    states and source fields, the seeds and first accepted steps, the carried step into chunk 73, the equal-cap gaps, the W16-based
    projection, tol32 at the 37 items. Archive only, gating nothing; the landed stage JSONs are not rewritten."""
    from pids_network.sidecar.pfb import read_pfb
    j._refuse(out, "W4b2m_review")
    t0 = time.perf_counter()
    B, W, EW, E, G = (j._need(out, STAGE_JSON[x], f"{x} has not run") for x in ("B", "W", "EW", "E", "summary"))
    Ek = json.load(open(os.path.join(SRC_K, "W4b2k_E.json")))
    win = fl._load_json(SRC_K, "W4b2k_window") or {}
    resp = _resp_b()
    rd = w_reading(W, resp)
    old = EW["reading"]
    w_same = all(rd[x] == old.get(x) for x in ("state", "complete", "identity", "p", "q", "d", "local_check_L", "projection_b", "extrapolation_L"))
    tg = tol_gate(E.get("tol32"), (E.get("V") or {}).get("valid"), _twin_valid(Ek))
    status = tol_status(tg["state"])
    P = score_predictions(B, dict(reading=rd), E)
    hits, misses = [x for x in ORDER if P[x]["hit"] is True], [x for x in ORDER if P[x]["hit"] is False]
    scores_same = hits == G.get("hits") and misses == G.get("misses")
    starts, startups = {}, {}
    for label, S in W["sets"].items():
        by = {int(x["s"]): x for x in S["recs"]}
        r1 = by[1]
        d1 = os.path.join(out, label, "s1")
        db1 = pf_logs.read_pfidb(os.path.join(d1, f"{S['name']}.pfidb"))
        ic, src_f = db1["Geom.domain.ICPressure.FileName"], db1["Solver.EvapTrans.FileName"]
        z = np.load(os.path.join(S["src"], "coupled.npz"), allow_pickle=True)
        rows = json.loads(str(z["rows"]))
        prev = rows[W_CHUNK - 1]["name"]
        carried = q.log_rows(os.path.join(S["src"], f"{prev}.out.log"))[-1]
        wrow = next((x for x in (win.get("rows") or {}).get(S["twin"], []) if x.get("chunk") == W_CHUNK), {})
        starts[label] = dict(twin=S["twin"], start_file=ic, source_file=src_f,
                             start_staged_equals_archive=_sha(os.path.join(d1, ic)) == _sha(os.path.join(S["src"], ic)),
                             source_staged_equals_archive=_sha(os.path.join(d1, src_f)) == _sha(os.path.join(S["src"], src_f)),
                             pond_sump_start_L=wrow.get("pond_sump_start_L"), storage_start_L=start_storage_L(r1),
                             source_booked_L=(float(r1["totals"]["src"]) / LITRE) if (r1.get("totals") or {}).get("src") is not None else None,
                             carried_from=prev, carried_step_d=float(carried[1]))
        startups[label] = {str(s_): startup(q.log_rows(os.path.join(out, label, f"s{s_}", f"{S['name']}.out.log")),
                                            pf_logs.read_pfidb(os.path.join(out, label, f"s{s_}", f"{S['name']}.pfidb"))) for s_ in STEP_DIVS}
    pa = read_pfb(os.path.join(out, "W16", "s1", starts["W16"]["start_file"]))[0]
    pb = read_pfb(os.path.join(out, "W32", "s1", starts["W32"]["start_file"]))[0]
    sa = read_pfb(os.path.join(out, "W16", "s1", starts["W16"]["source_file"]))[0]
    sb = read_pfb(os.path.join(out, "W32", "s1", starts["W32"]["source_file"]))[0]
    t29 = E.get("at_0_29165") or []
    rec = dict(prereg=PREREG, review="validation/sanity/W4b-2m_critical_review__2026-11-04.md (untracked)",
               note="post hoc, archive only, gating nothing; the landed stage JSONs are not rewritten",
               W=dict(reading=rd, landed_unchanged=w_same), tol=dict(gate=tg, status=status, landed_status=E.get("status"),
                                                                    landed_unchanged=status == E.get("status")),
               scores=dict(hits=hits, misses=misses, landed_unchanged=scores_same, predictions=P),
               landed_readings_unchanged=bool(w_same and status == E.get("status") and scores_same),
               ladder=ladder_diag(rd, resp), starts=starts, start_pressure_W32_minus_W16=field_diff(pa, pb), source_W32_minus_W16=field_diff(sa, sb),
               storage_start_W32_minus_W16_L=(starts["W32"]["storage_start_L"] - starts["W16"]["storage_start_L"]),
               pond_sump_start_W32_minus_W16_L=((starts["W32"]["pond_sump_start_L"] - starts["W16"]["pond_sump_start_L"])
                                                if None not in (starts["W32"]["pond_sump_start_L"], starts["W16"]["pond_sump_start_L"]) else None),
               source_booked_W32_minus_W16_L=(starts["W32"]["source_booked_L"] - starts["W16"]["source_booked_L"]), startup=startups,
               tol32_at_0_29165=dict(n=len(t29), max_abs_over_b=max((abs(x["d_over_b"]) for x in t29), default=None)),
               provenance=provenance(), wall_s=time.perf_counter() - t0)
    _save(out, "W4b2m_review", rec)
    log(f"  review: landed readings unchanged {rec['landed_readings_unchanged']} (W {w_same}, status {status}, scores {hits}/{misses}); "
        f"ladder {rec['ladder']}; start p {rec['start_pressure_W32_minus_W16']}; storage {rec['storage_start_W32_minus_W16_L']} L; "
        f"carried {[(x, starts[x]['carried_step_d']) for x in starts]}; {rec['wall_s']:.1f} s")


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
        raise SystemExit("not on AC power: a launch on battery needs a W4b-2m §8 deviation first (--battery-deviation, §1)")
    return dict(p, deviation=deviation)


def provenance():
    p = h.provenance()
    p["run_path_status"] = [x for x in h._git("status", "--porcelain", "--", *RUN_PATH).splitlines() if x.strip()]
    return p


def shared_changes():
    """F1: W4b-2k's shared run path, w4b2j.py and w4b2h.py as W4b-2k checks them, and w4b2k.py against the review integration 6c41a6f."""
    ch = k.shared_changes()
    ch["w4b2k"] = [x for x in h._git("diff", "--name-only", "6c41a6f", "--", "parflow/cases/w4b2k.py").splitlines() if x.strip()]
    return ch


def stage_B(out, log=print, deviation=None):
    """§2: tests/test_w4b2m.py, test_w4b2k.py, test_w4b2h.py and test_w4b2j.py; the network and cases suites too if shared code changed."""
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
        counts = {x: sum(1 for y in cases.values() if y == x) for x in ("passed", "failed", "skipped")}
        return key, dict(returncode=p.returncode, counts=counts, failed=[x for x, y in cases.items() if y == "failed"], tail=p.stdout.splitlines()[-3:],
                         cases=(cases if key == "U" else None), wall_s=time.perf_counter() - t0)

    jobs = [("U", net_dir, ["tests/test_w4b2m.py", "tests/test_w4b2k.py", "tests/test_w4b2h.py", "tests/test_w4b2j.py"])]
    if any(ch.values()):
        jobs += [("network", net_dir, ["tests"]), ("cases", HERE, ["."])]
    with cf.ThreadPoolExecutor(max_workers=len(jobs)) as ex:
        res = dict(f_.result() for f_ in [ex.submit(suite, *jb) for jb in jobs])
    for x, y in res.items():
        log(f"  B {x}: {y['counts']}; rc {y['returncode']}; {y['wall_s']:.0f} s")
    u = res["U"]
    rec = dict(prereg=PREREG, power=pw, power_end=power(), provenance=prov, shared_changes=ch, wall_s=time.perf_counter() - t0, results=res,
               u_pass=bool(u["returncode"] == 0 and u["counts"]["failed"] == 0 and u["counts"]["skipped"] == 0 and u["cases"]),
               all_pass=bool(all(y["returncode"] == 0 for y in res.values()) and u["counts"]["skipped"] == 0 and u["cases"]))
    _save(out, STAGE_JSON["B"], rec)
    log(f"  B: U pass {rec['u_pass']}; all pass {rec['all_pass']}; shared changes {ch}; {rec['wall_s']:.0f} s")
    if not rec["all_pass"]:
        raise SystemExit("B failed: nothing runs (prereg §1)")


def _geom():
    return k._geom()


def _w_source(twin):
    """The twin's W4b-2k run directory (read only), chunk 73's booked name, the ledger rows, and the ledger's sump pond at the chunk's end."""
    wd = os.path.join(SRC_K, twin)
    z = np.load(os.path.join(wd, "coupled.npz"), allow_pickle=True)
    rows = json.loads(str(z["rows"]))
    return wd, rows[W_CHUNK]["name"], rows, float(z["pond_sump"][W_CHUNK + 1]) / LITRE


def stage_W(out, log=print, deviation=None):
    """§1, §2: W32 then W16 under one 10-min deadline; the JSON written once in every case."""
    j._refuse(out, STAGE_JSON["W"])
    _b_passed(out)
    pw = _power_gate(deviation, log)
    prov = provenance()
    t0 = time.perf_counter()
    deadline = _clock() + W_DEADLINE_S
    g, reg = _geom()
    sets = {}
    for label, twin in W_SETS.items():
        src = name = ref = None
        try:
            src, name, rows, ref = _w_source(twin)
            recs, info = w_set(out, label, src, name, rows, STEP_DIVS, g, reg, deadline=deadline, clock=_clock, log=log)
        except Exception as err:                                   # noqa: BLE001 -- recorded; the JSON is written
            recs, info = [], dict(deadline_hit=False, error=repr(err))
        sets[label] = dict(twin=twin, src=src, name=name, ref_L=ref, recs=recs, info=info)
    expired = bool(_clock() > deadline)
    rec = dict(prereg=PREREG, power=pw, power_end=power(), provenance=prov, deadline_s=W_DEADLINE_S, sets=sets, deadline_expired=expired,
               wall_s=time.perf_counter() - t0, note="process durations (perf_counter); W32 then W16 in one process")
    _save(out, STAGE_JSON["W"], rec)
    log(f"  W: " + "; ".join(f"{x} {[(y.get('s'), y.get('pond_L')) for y in S['recs']]}" for x, S in sets.items()) + f"; {rec['wall_s']:.0f} s")


def _resp_b():
    """F5: the V_F-total response of H32' - H16' at 0.29165 d in b (W4b-2k's window diagnostic), or None."""
    Wk = fl._load_json(SRC_K, "W4b2k_window")
    try:
        return float(Wk["dense"]["H32p-H16p"]["total_over_b"][-1])
    except (TypeError, KeyError, IndexError, ValueError):
        return None


def stage_EW(out, log=print):
    """§3.4: W's reading (reported; it gates nothing)."""
    j._refuse(out, STAGE_JSON["EW"])
    W = j._need(out, STAGE_JSON["W"], "W has not run: no reading of W (§1)")
    rd = w_reading(W, _resp_b())
    lines = dict(W=rd["state"], W_local_check=(f"|q2 - p1| = {rd['local_check_L']:.6g} L" if rd["local_check_L"] is not None else "not read"),
                 W_projection=(f"K' at /64 adds about {rd['projection_b']:.3g} b on V_F total at 0.29165 d (an input, not a reading)"
                               if rd["projection_b"] is not None else "not read"))
    _save(out, STAGE_JSON["EW"], dict(prereg=PREREG, reading=rd, package=dict(lines=lines)))
    log(f"  EW: {rd['state']}; p {rd['p']}; q {rd['q']}; d {rd['d']}; {lines}")


def stage_run(out, log=print, deviation=None):
    """§1: H32'' after B, once (write-once); W gates nothing."""
    j._refuse(out, STAGE_JSON[RUN])
    _b_passed(out)
    pw = _power_gate(deviation, log)
    prov = provenance()
    rec, wd = _arm_run(out, RUN, log)
    rec["power"], rec["power_end"], rec["provenance"] = pw, power(), prov
    h._finish(rec, wd, log)
    _save(out, STAGE_JSON[RUN], rec)
    log(f"  {RUN}: saved ({(rec.get('reached') or [])[-1:]} reached; infeasible {rec.get('infeasible')}; {rec.get('wall_s', 0):.0f} s)")


def stage_M(out, log=print, deviation=None):
    """§2: H1's meter on H32'''s booked chunks to its last endpoint under a 15-min deadline (W4b-2k's replay loop: M-I1 / M-I2, each
    replay's log reconciled with the booked chunk's, the norm gate)."""
    key = _m_key()
    j._refuse(out, key)
    _b_passed(out)
    X = j._need(out, STAGE_JSON[RUN], f"{RUN} has not run")
    rec = dict(prereg=PREREG, arm=RUN, power=_power_gate(deviation, log), provenance=provenance(), deadline_s=M_DEADLINE_S)
    wd = os.path.join(out, RUN)
    if not X.get("reached"):
        rec["not_read"] = f"{RUN} reached no endpoint"
        _save(out, key, rec)
        return
    try:
        t, rows = k._ledger(wd)
    except (OSError, KeyError, ValueError) as err:
        rec["not_read"] = f"{RUN}: no ledger ({err!r})"
        _save(out, key, rec)
        return
    t0 = time.perf_counter()
    deadline = _clock() + M_DEADLINE_S
    n = r._ix(t, max(X["reached"]))
    try:
        g, reg = _geom()
        recs, meters, info = k.replay_set(out, f"M_{RUN}", wd, rows, n, 1.0, g, reg, True, deadline=deadline, clock=_clock, log=log, booked=True)
        q._save_meters(os.path.join(out, f"M_{RUN}_meter.npz"), meters)
    except Exception as err:                                       # noqa: BLE001 -- recorded; the JSON is written
        recs, info = [], dict(deadline_hit=False, error=repr(err), n=n, n_done=0)
    pad = [None] * max(0, n - len(recs))
    per = [None if x.get("stalled") else x.get("resid_ss_meter") for x in recs] + pad
    cR = [None if x.get("stalled") else x.get("c_R") for x in recs] + pad
    eq = [bool((x.get("logs") or {}).get("equal")) for x in recs if not x.get("stalled")]
    rec.update(chunks=recs, info=info, n=n, metered=sum(1 for x in recs if not x.get("stalled")),
               stalled=[x["k"] for x in recs if x.get("stalled")] + list(range(len(recs), n)), I1=q._gate_summary(recs, "I1"), I2=q._gate_summary(recs, "I2"),
               resid_ss_to=q._to_endpoints(t, per), c_R_to=q._to_endpoints(t, cR), steps=int(sum(int(x.get("steps") or 0) for x in recs)),
               norms=k.norm_gate([x.get("norms") for x in recs] + pad),
               logs=dict(all_equal=bool(recs and len(eq) == n and all(eq)), not_equal=[x["k"] for x in recs if not x.get("stalled") and not (x.get("logs") or {}).get("equal")]),
               replay_wall_s=info.get("wall_s"), wall_s=time.perf_counter() - t0, cost_limited=bool(info.get("deadline_hit")), power_end=power())
    _save(out, key, rec)
    log(f"  M {RUN}: {rec['metered']} / {n} chunks; {rec['wall_s']:.0f} s; M-I1 {rec['I1']['pass_']}; M-I2 {rec['I2']['pass_']}; logs equal "
        f"{rec['logs']['all_equal']}; norms {rec['norms']['state']}; deadline hit {info.get('deadline_hit')}")


@contextlib.contextmanager
def _as_h():
    saved_json, saved_m = dict(h.STAGE_JSON), h._m_key
    h.STAGE_JSON[RUN] = STAGE_JSON[RUN]
    h._m_key = lambda a_: _m_key(a_)
    try:
        yield
    finally:
        h.STAGE_JSON.clear()
        h.STAGE_JSON.update(saved_json)
        h._m_key = saved_m


def _minus_h32(t32_rows, Ek, diag):
    """Descriptive (§3.3): H32'' - H32 per key = tol32 + host' + tol16 - (H32 - H16), H32 read as if accepted (W4b-2h's diagnosis)."""
    host = {tuple(x["key"]): x["d"] for x in (Ek["comparisons"]["host"].get("rows") or [])}
    t16 = {tuple(x["key"]): x["d"] for x in (Ek["comparisons"]["tol16"].get("rows") or [])}
    old = {tuple(x["key"]): x["d"] for x in ((diag or {}).get("H32_unaccepted", {}).get("minus_H16", {}).get("rows") or [])}
    rows = [dict(key=x["key"], b=x["b"], d=x["d"] + host[tuple(x["key"])] + t16[tuple(x["key"])] - old[tuple(x["key"])]) for x in t32_rows
            if tuple(x["key"]) in host and tuple(x["key"]) in t16 and tuple(x["key"]) in old]
    return dict(n=len(rows), d=h._sum(rows, "d"), note="descriptive: H32 is not accepted; its values carry its balance error")


def stage_E(out, log=print):
    """§3.2-§3.5: H32'''s D, acceptance (W4b-2h's readers) and V; tol32 and C''s tolerance status; the reported and descriptive parts."""
    j._refuse(out, STAGE_JSON["E"])
    X = j._need(out, STAGE_JSON[RUN], f"{RUN} has not run")
    if X.get("reached") and fl._load_json(out, _m_key()) is None:
        raise SystemExit(f"{RUN} reached an endpoint but its meter has not run")
    t0 = time.perf_counter()
    A = h._archived()
    keys = A["keys"]
    R = h._readers()
    Ek = json.load(open(os.path.join(SRC_K, "W4b2k_E.json")))
    twin = Ek["runs"][TWIN]
    with _as_h():
        P = h._run_part(out, RUN, R["base"], R["clo"], R["taus"], R["Cn"], R["t62"], R["Eq"], R["loc3"], R["m3"].get("pass_"), R["thr"], keys)
    D = deck_gate_dir_H(os.path.join(out, RUN), os.path.join(SRC_K, TWIN))
    M = fl._load_json(out, _m_key())
    ok, vwhy = k.coupled_valid(D, X, M)
    t32 = tol32(P["items"], P["acc"], D, twin["items"], twin["acc"], keys)
    tg = tol_gate(t32, ok, _twin_valid(Ek))
    status = tol_status(tg["state"])
    rs = ((M or {}).get("resid_ss_to") or {}).get(str(T_B)) if M and not M.get("not_read") else None
    acc = P["acc"]
    m40 = i.m40_check(X.get("M40"), i.M40_PER_CHUNK * N_CHUNKS)
    obs = h.obs_facts(P["items"], RUN, keys)
    mb, tb = beyond(P["items"], RUN), beyond(twin["items"], TWIN)
    est = P["event_status"] or {}
    facts = dict(reached_t_b=bool(acc.get("reached_t_b")), acceptance=acc.get("acceptance"), flagged=acc.get("flagged"), rung2=acc.get("rung2_chunks"),
                 M40=bool(m40["pass_"]), M43=bool((P["m43"] or {}).get("pass_")), M43_chunks=(P["m43"] or {}).get("chunks"), D=bool(D.get("pass_")),
                 valid=ok, native_failures=(X.get("native") or {}).get("failures"), steps=(X.get("accepted_steps") or {}).get("steps"),
                 nni=(X.get("accepted_steps") or {}).get("nni"), dump_retries=list((X.get("dump_retries") or {}).get("accepted") or []),
                 R_L=(None if rs is None else float(rs) / LITRE), one_share=k._one_share(M), obs_complete=obs["obs_complete"],
                 beyond_equal=(mb == tb) if obs["obs_complete"] else None, n_beyond=len(mb),
                 events=dict((x, est.get(x)) for x in ("status", "complete", "all_ok", "n_bad", "n_not_read")))
    at29 = {tuple(x["key"]) for x in Ek["comparisons"]["host"].get("exceed") or []}
    t29 = [dict(key=x["key"], d_over_b=x["d"] / x["b"]) for x in t32.get("rows") or [] if tuple(x["key"]) in at29]
    desc = dict(H32pp_H16p=h.signed(P["items"], RUN, Ek["runs"]["H16p"]["items"], "H16p", keys),
                H32pp_H32=_minus_h32(t32.get("rows") or [], Ek, fl._load_json(h.OUT, "W4b2h_diag")))
    EW = fl._load_json(out, STAGE_JSON["EW"]) or {}
    lines = dict((EW.get("package") or {}).get("lines") or {}, H32pp=P["line"] + ("" if ok else f"; V fails ({'; '.join(vwhy[:3])})"),
                 tol32=f"the tolerance small at the candidate: {tg['state']}" + (f" ({'; '.join(tg['why'])})" if tg["why"] else ""),
                 status=f"C''s tolerance status: {status}")
    rec = dict(prereg=PREREG, run=h._part_rec(P), facts=facts, D=D, V=dict(valid=ok, why=vwhy), tol32=t32, tol_gate=tg, status=status, at_0_29165=t29,
               descriptive=desc, package=dict(lines=lines), wall_s=time.perf_counter() - t0)
    _save(out, STAGE_JSON["E"], rec)
    log(f"  E: {lines}; tol32 max {t32['max_over_b']} b at {t32['at']}; R {facts['R_L']} L; V {ok}; {rec['wall_s']:.0f} s")


def stage_summary(out, log=print):
    """§3.6: the predictions clause by clause, written with whatever exists."""
    j._refuse(out, STAGE_JSON["summary"])
    B, EW, E = (fl._load_json(out, STAGE_JSON[x]) for x in ("B", "EW", "E"))
    P = score_predictions(B, EW, E)
    rec = dict(prereg=PREREG, predictions=P, hits=[p for p in ORDER if P[p]["hit"] is True], misses=[p for p in ORDER if P[p]["hit"] is False],
               not_scoreable=[p for p in ORDER if P[p]["hit"] is None], package=((E or {}).get("package") or (EW or {}).get("package") or {}))
    _save(out, STAGE_JSON["summary"], rec)
    log(f"  summary: {rec['package']}; hits {rec['hits']}; misses {rec['misses']}; not scoreable {rec['not_scoreable']}")


STAGES = dict(EW=stage_EW, E=stage_E, summary=stage_summary, review=stage_review)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stage", required=True, choices=sorted(list(STAGES) + [RUN, "B", "W", "M"]))
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--battery-deviation", default=None, help="the W4b-2m prereg §8 deviation that permits a launch on battery (§1)")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    log_path = os.path.join(args.out, f"stage_{args.stage}.log")

    def log(msg):
        print(msg, flush=True)
        with open(log_path, "a") as f_:
            f_.write(msg + "\n")
    log(f"== W4b-2m stage {args.stage} {time.strftime('%Y-%m-%dT%H:%M:%S')}")
    if args.stage == "M":
        stage_M(args.out, log, deviation=args.battery_deviation)
    elif args.stage == RUN:
        stage_run(args.out, log, deviation=args.battery_deviation)
    elif args.stage == "B":
        stage_B(args.out, log, deviation=args.battery_deviation)
    elif args.stage == "W":
        stage_W(args.out, log, deviation=args.battery_deviation)
    else:
        STAGES[args.stage](args.out, log)


if __name__ == "__main__":
    main()
