#!/usr/bin/env python3
"""W4b-2v (docs/plans/2026-10-21-W4b-2v-numerical-qualification-prereg.md): the numerical qualification of the area candidate.
The baseline is W4b-2s's W ('area', host tolerance x 0.01, tol_p 2e-4 m with max_iter 8, K_fo's forced schedule, t = 0 to t_b);
three comparisons each change one numerical setting of it: T the host tolerance x 0.001, I the interface's tol_p 2e-5 m with
max_iter 24, S1 every chunk split in two; S2 (S1 split again) runs only on §3.5's trigger. M39, the terminal checkpoint
(Coupler.run / run_coupled `final_checkpoint`), is the one new construction; W' (the baseline with it on) is the identity gate.

    B        tests/test_w4b2v.py, the network and cases suites                                      -> W4b2v_B.json
    Wp       W': the baseline with final_checkpoint; the full-archive identity against W (§3.2)      -> W4b2v_Wp.json
    T, I, S1 the arms (§2.2), concurrently after W' passes                                            -> W4b2v_<arm>.json
    S2       S2's trigger (§3.5) on W' and S1; the run only when it fires                            -> W4b2v_S2.json
    M        --arm <arm>: H1's meter on the arm's accepted chunks; M-I1, M-I2 (§2.3; W' uses W's)     -> W4b2v_M_<arm>.json (+ M_<arm>_meter.npz)
    E        each arm's A1-A10 (§3.3), the contributions and categories (§3.4), S2's reading (§3.5), the
             package reading (§3.6), the review's readers on every arm (reported)                    -> W4b2v_E.json
    summary  the predictions P1-P13 (§3.7)                                                            -> W4b2v_gates.json

The readers' conventions are §8 deviation 1. Read only: W4b-2s's W/, W4b2s_W.json, W4b2s_M.json, W4b2s_E.json, M_W_meter.npz;
W4b-2q's W4b2q_E.json (tau); K_fo's coupled.npz (the schedule). Every run directory is fresh (an existing one is moved aside);
a JSON once written is not rewritten. Stops (prereg §1): B fails -> nothing runs; W' fails its identity -> nothing else runs or
is read; an arm that stops early is not re-run and no fallback setting runs.

    PARFLOW_DIR=~/parflow/install caffeinate -s -i .venv/bin/python parflow/cases/w4b2v.py --stage Wp --out ~/parflow-runs/w4b2v
"""
import argparse
import json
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
import w4b2n as n2                                                 # noqa: E402
import w4b2q as q                                                  # noqa: E402
import w4b2r as r                                                  # noqa: E402
import w4b2s as s                                                  # noqa: E402
import w4b1f_loam as fl                                            # noqa: E402
import pf_logs                                                     # noqa: E402
from pids_network.sidecar import parflow_host as ph               # noqa: E402

PREREG = "docs/plans/2026-10-21-W4b-2v-numerical-qualification-prereg.md"
OUT = os.path.expanduser("~/parflow-runs/w4b2v")
SRC_S = s.OUT
SRC_W = os.path.join(SRC_S, "W")
RULE = s.RULE
ENDPOINTS, T_A, T_B, NROW = q.ENDPOINTS, q.T_A, q.T_B, q.NROW
LITRE = 1e-3
# §2.2: the arms, their one change and their (soft) wall caps
ARMS = ("Wp", "T", "I", "S1", "S2")
CONTRIB = ("T", "I", "S1")                                         # e_T, e_I, e_S
CHANGE = dict(Wp="none", T="host_tol_factor 0.001", I="feedback tol_p 2e-5 m, max_iter 24", S1="schedule halve(K_fo)",
              S2="schedule halve(halve(K_fo))")
CAP_MIN = dict(Wp=120, T=240, I=180, S1=120, S2=240)
CAP_M_MIN = 15
T_FACTOR = 0.001
I_TOL_P, I_MAX_ITER = 2e-5, 24
TOL_ID = 1e-12                                                     # M38's identity (A9, P2)
TOL_METERED = s.TOL_METERED
NAMED_E = str(ENDPOINTS[2])                                        # §3.4: V_F and depth at 0.167 d
IV_FROM = ENDPOINTS[3]                                             # §3.4: (iv) out from 0.208 d
P13_MAX = 1.0 * LITRE
STAGE_JSON = dict(B="W4b2v_B", Wp="W4b2v_Wp", T="W4b2v_T", I="W4b2v_I", S1="W4b2v_S1", S2="W4b2v_S2", E="W4b2v_E", summary="W4b2v_gates", review="W4b2v_review")


def _m_key(arm):
    return f"W4b2v_M_{arm}"


# ==== §2.2 the schedule and the arms (pure) =======================================================================================
def halve(sched):
    """Each chunk of n host-clock units (BASE) becomes floor(n / 2) then n - floor(n / 2): every original boundary is kept."""
    out = []
    for x in sched:
        n = int(round(float(x) / ph.BASE))
        if n < 2 or abs(n * ph.BASE - float(x)) > 1e-12:
            raise ValueError(f"a chunk of {x!r} d is not >= 2 host-clock units")
        h = n // 2
        out += [ph.rnd(h * ph.BASE), ph.rnd((n - h) * ph.BASE)]
    return out


def arm_schedule(arm, base):
    return halve(base) if arm == "S1" else (halve(halve(base)) if arm == "S2" else list(base))


def arm_feedback(arm):
    fb = q.c_feedback()
    if arm == "I":
        fb.update(tol_p=I_TOL_P, max_iter=I_MAX_ITER)
    return fb


def arm_host_tol(arm):
    return T_FACTOR if arm == "T" else q.C_ARMS["C2"]["host_tol_factor"]


def own_schedule_equal(times, sched):
    """The run's chunk lengths are `sched` (same count, each within 1e-9 d)."""
    d = np.diff(np.asarray(times, float))
    return bool(d.size == len(sched) and (d.size == 0 or np.abs(d - np.asarray(sched, float)).max() <= 1e-9))


def _arm_record(arm):
    """The arm's run record before the run: W's (W4b-2s _w_record) with the arm's tag, its one change, its cap, M39 on."""
    rec = s._w_record()
    rec.update(prereg=PREREG, tag=arm, arm=arm, change=CHANGE[arm], feedback=arm_feedback(arm), schedule=arm_schedule(arm, rec["schedule"]),
               host_tol_factor=arm_host_tol(arm), cap_min=CAP_MIN[arm], final_checkpoint=True, baseline=dict(prereg=s.PREREG, run="W"))
    return rec


def _arm_run(out, arm, log=print):
    """§2.2: exactly W4b-2s's _w_run with final_checkpoint=True, the arm's wall cap and its one change."""
    import w4b1dd_diag as dd
    moved = dd._fresh_dir(out, arm)
    if moved:
        log(f"  {arm}: an existing directory moved aside to {moved}")
    wd = w.fresh(os.path.join(out, arm))
    rec = _arm_record(arm)
    rec["moved_aside"] = moved
    win = c._win("fo")
    psi, cfg, S_eff, kw = w2.v4_kw("loam", "dry", win["kind"], "L1")
    kw["feedback"] = rec["feedback"]
    t0 = time.perf_counter()
    try:
        cpl, _res, _host = w.run_coupled(cfg, win["kind"], S_eff, wd, log=log, ic=("const", psi), rain_schedule=c.SCHEDULE, extra_switches=c.EXTRA,
                                         t_end=T_B, schedule=rec["schedule"], host_tol_factor=rec["host_tol_factor"], archive_iterates=True,
                                         incremental=True, checkpoints=True, stop_flagged=q.STOP_FLAGGED, wall_cap_s=rec["cap_min"] * 60.0,
                                         water_limited=True, correction_wall="capped", wet_gain_diag=True,
                                         log_header=dict(prereg=PREREG, arm=arm, window="fo", contact_override=RULE, change=CHANGE[arm]),
                                         contact_override=RULE, final_checkpoint=True, **kw)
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


# ==== §3.2 the full-archive identity (pure on two directories) ===================================================================
_TIMING = {"ledger": ("wall_s",)}                                  # the host ledger's wall time is a clock reading, not a result


def _id_records(dn, dr):
    Jn, Jr = n2._records(dn), n2._records(dr)
    hdr = [k for k in sorted(set(Jn) | set(Jr)) if k != "records" and json.dumps(Jn.get(k, s._MISSING), sort_keys=True) != json.dumps(Jr.get(k, s._MISSING), sort_keys=True)]
    rn, rr = Jn.get("records") or [], Jr.get("records") or []
    bad = [i for i, (x, y) in enumerate(zip(rn, rr)) if json.dumps(x, sort_keys=True) != json.dumps(y, sort_keys=True)]
    return dict(pass_=bool(not hdr and not bad and len(rn) == len(rr) and rr), compared=len(rr), n_new=len(rn), header_unequal=hdr, n_bad=len(bad), bad=bad[:20])


def _arr_eq(x, y):
    x, y = np.asarray(x), np.asarray(y)
    if x.dtype == object or y.dtype == object:
        return x.dtype == y.dtype and x.shape == y.shape and s._deep_eq(x.tolist(), y.tolist())
    return x.shape == y.shape and x.dtype == y.dtype and x.tobytes() == y.tobytes()


def _id_series(dn, dr):
    zn = np.load(os.path.join(dn, "coupled.npz"), allow_pickle=True)
    zr = np.load(os.path.join(dr, "coupled.npz"), allow_pickle=True)
    kn, kr = set(zn.files), set(zr.files)
    bad = sorted(kn ^ kr)
    for k in sorted(kn & kr):
        if k in _TIMING:
            jn, jr = json.loads(str(zn[k])), json.loads(str(zr[k]))
            for f in _TIMING[k]:
                jn.pop(f, None)
                jr.pop(f, None)
            ok = json.dumps(jn, sort_keys=True) == json.dumps(jr, sort_keys=True)
        else:
            ok = _arr_eq(zn[k], zr[k])
        if not ok:
            bad.append(k)
    return dict(pass_=not bad, compared=len(kr), unequal=bad, timing_excluded={k: list(v) for k, v in _TIMING.items()})


def _ck_names(d):
    p = os.path.join(d, "checkpoints")
    return sorted(f for f in os.listdir(p) if f.startswith("c") and f.endswith(".npz")) if os.path.isdir(p) else []


def _id_checkpoints(dn, dr):
    """c0001..c<n> equal in content (W's are the starts of its chunks), and exactly one more in the new archive: c<n+1>."""
    import w4b1dd_diag as dd
    nr, nn = _ck_names(dr), _ck_names(dn)
    want = [f"c{k:04d}.npz" for k in range(1, len(nr) + 1)]
    term = f"c{len(nr) + 1:04d}"
    bad = [f for f in nr if f not in nn or not s._deep_eq(dd.load_ck(os.path.join(dn, "checkpoints", f)), dd.load_ck(os.path.join(dr, "checkpoints", f)))]
    ok_names = bool(nr == want and nn == want + [term + ".npz"])
    return dict(pass_=bool(nr and ok_names and not bad), compared=len(nr), terminal=(term if term + ".npz" in nn else None),
                unequal_or_missing=bad[:20], names_ok=ok_names, n_new=len(nn))


def _deck_names(d):
    return sorted(f[:-len(".out.pftcl")] for f in os.listdir(d) if n2._DECK.match(f))


def _id_natives(dn, dr):
    """Every native evaluation: the same set of decks; each deck and press.00001 byte-equal (a missing press on one side only fails)."""
    nr, nn = _deck_names(dr), _deck_names(dn)
    bad = []
    for nm in sorted(set(nr) & set(nn)):
        for suf in (".out.pftcl", ".out.press.00001.pfb"):
            pa, pb = os.path.join(dn, nm + suf), os.path.join(dr, nm + suf)
            ea, eb = os.path.exists(pa), os.path.exists(pb)
            if ea != eb or (ea and open(pa, "rb").read() != open(pb, "rb").read()):
                bad.append(nm + suf)
    return dict(pass_=bool(nr and nr == nn and not bad), compared=len(nr), only_ref=sorted(set(nr) - set(nn))[:20], only_new=sorted(set(nn) - set(nr))[:20],
                unequal=bad[:20], n_unequal=len(bad))


def full_identity(dn, dr):
    """§3.2: W' against W, bit for bit -- every iterate record and the archive header, every series of coupled.npz with the host's
    ledger rows and attempts (the ledger's wall time excluded), checkpoints c0001..c<n> with exactly one more (c<n+1>), every native
    evaluation's deck and press.00001."""
    g = dict(records=_id_records(dn, dr), series=_id_series(dn, dr), checkpoints=_id_checkpoints(dn, dr), natives=_id_natives(dn, dr))
    g["pass_"] = bool(all(v["pass_"] for v in g.values()))
    return g


# ==== §8-1 (i) the rung reader ========================================================================================================
def _close(x, y):
    return abs(float(x) - float(y)) <= 1e-12 * abs(float(y))


def rungs(wd, host_tol_factor, base_tol=None):
    """The ladder rung of every accepted host run (coupled.npz's `attempts`, one per booked chunk), with the run name, tol_used
    (the ledger rows) and the deck's Solver.Nonlinear.ResidualTol, each against ladder_settings at host_tol_factor."""
    z = np.load(os.path.join(wd, "coupled.npz"), allow_pickle=True)
    rows, att = json.loads(str(z["rows"])), json.loads(str(z["attempts"]))
    base_tol = ph.HostConfig.tol if base_tol is None else float(base_tol)
    out, bad = [], []
    for k, (row, at) in enumerate(zip(rows, att)):
        rung = int(at[1])
        exp = float(ph.ladder_settings(rung, 1.0, base_tol, 1, host_tol_factor)[1])
        pdb = os.path.join(wd, f"{row['name']}.pfidb")
        dtol = float(pf_logs.read_pfidb(pdb)["Solver.Nonlinear.ResidualTol"]) if os.path.exists(pdb) else None
        ok = bool(int(at[0]) == int(row["chunk"]) and rung == int(row["attempt"]) and at[2] == ph.LADDER_NAMES[rung] and dtol is not None
                  and _close(dtol, exp) and _close(row["tol_used"], exp))
        out.append(dict(k=k, rung=rung, name=row["name"], tol_used=float(row["tol_used"]), deck_tol=dtol, expected=exp, ok=ok))
        if not ok:
            bad.append(k)
    return dict(pass_=bool(rows and len(rows) == len(att) and not bad), chunks=out, bad=bad[:20], rung2_chunks=[x["k"] for x in out if x["rung"] == 2],
                counts=dict(Counter(str(x["rung"]) for x in out)), host_tol_factor=float(host_tol_factor))


# ==== §3.4 when an arm's value is read (§8-1 (a); pure) ==============================================================================
def arm_info(times, fb_flag, rung2_chunks, stopped, infeasible, accepted, endpoints=ENDPOINTS):
    """The arm's read conditions from its series: the endpoints reached, the ends of its flagged and rung-2 chunks, why it ended
    before the last endpoint ('flag' for stop_flagged, 'cap' for the wall cap, 'stop' for an infeasibility)."""
    t = np.asarray(times, float)
    reached = [float(e) for e in endpoints if np.any(np.abs(t - e) <= r.EPS_T)]
    flags = [int(k) for k in np.flatnonzero(np.asarray(fb_flag, bool)[1:])]
    ended = None
    if not reached or abs(reached[-1] - float(endpoints[-1])) > r.EPS_T:
        why = (stopped or {}).get("reason")
        ended = "stop" if infeasible else {"flagged": "flag", "wall_cap": "cap"}.get(why, "stop")
    return dict(accepted=bool(accepted), reached=reached, flag_ends=[float(t[k + 1]) for k in flags],
                rung2_ends=[float(t[k + 1]) for k in rung2_chunks if k + 1 < t.size], ended=ended, flagged=flags)


def read_status(info, e, eps=r.EPS_T):
    """None (read) or why not, in this order: 'not accepted', 'flag' (a flagged chunk ending at or before e), 'rung' (an accepted
    rung-2 host run ending at or before e; T only), then why the arm ended before e."""
    if not info["accepted"]:
        return "not accepted"
    if any(x <= e + eps for x in info["flag_ends"]):
        return "flag"
    if any(x <= e + eps for x in info["rung2_ends"]):
        return "rung"
    if not any(abs(x - e) <= eps for x in info["reached"]):
        return info["ended"] or "stop"
    return None


# ==== §3.4 the contributions, the budget, the categories (pure) ======================================================================
def named(qid, se):
    """§3.4's named items: V_F and depth (total and rows) at 0.167 d; (iv) out at 0.208 d and later."""
    return bool((qid in ("V_F", "depth_mm") and se == NAMED_E) or (qid == "iv_out" and float(se) >= IV_FROM - r.EPS_T))


def categorize(con, c_, tau, comparable, b):
    """§3.4 + §8-1 (c): the first of 'not comparable', 'sensitive (<sources>)', 'not within budget on closure', 'not read (<arms>)',
    'within budget'; every label that applies is reported with it. con = {arm: dict(e, why)}; c_ = the baseline's closure term."""
    read = {k: x["e"] for k, x in con.items() if x["why"] is None}
    not_read = {k: x["why"] for k, x in con.items() if x["why"] is not None}
    sources = [(k, float(e) / tau) for k, e in read.items() if tau and b is not None and e > b]
    over_c = bool(c_ is not None and tau is not None and c_ > tau / 3.0)
    sigma = float(sum(read.values())) if (read and not not_read) else None
    if not comparable or tau is None:
        cat = "not comparable"
    elif sources:
        cat = "sensitive (" + " | ".join(k for k, _ in sources) + ")"
    elif over_c:
        cat = "not within budget on closure"
    elif not_read:
        cat = "not read (" + " | ".join(sorted(not_read)) + ")"
    else:
        cat = "within budget"
    return dict(category=cat, sources=sources, closure_over=over_c, not_read=not_read, sigma=sigma,
                sigma_over=(None if (sigma is None or tau is None) else bool(sigma > tau / 3.0)))


def items_of(obs, taus, reads, closure, endpoints=ENDPOINTS):
    """§3.4 over every OBS item at every endpoint the baseline reached: the values, e_x = |x - W| where the arm is read (reads[arm][se]
    None), b = tau / 9, the baseline's closure term c, the screening total, the category. obs[arm][se] = the arm's OBS values."""
    items = []
    for e_ in endpoints:
        se = str(e_)
        if se not in obs["W"]:
            continue
        for qid, level, _kind, _ck, comparable in q.OBS:
            for j in (range(NROW) if level == "row" else [None]):
                tau_ = (taus.get((qid, level, j, se)) or {}).get("tau")
                vW = q._val(obs["W"][se], qid, level, j)
                vals, con = {}, {}
                for arm in CONTRIB:
                    why = (reads.get(arm) or {}).get(se, "not run")
                    ox = (obs.get(arm) or {}).get(se)
                    v_ = None if (why is not None or ox is None) else q._val(ox, qid, level, j)
                    if why is None and (v_ is None or vW is None):
                        why = "no value"
                    vals[arm] = v_
                    con[arm] = dict(e=(None if why is not None else abs(float(v_) - float(vW))), why=why)
                c_ = closure.get((qid, level, j, se))
                b = None if tau_ is None else tau_ / 9.0
                items.append(dict(id=qid, level=level, row=j, e=se, tau=tau_, b=b, comparable=comparable, W=vW, values=vals, contrib=con, c=c_,
                                  named=named(qid, se), **categorize(con, c_, tau_, comparable, b)))
    return items


# ==== §3.4 the events (pure) ===========================================================================================================
def dt_before(t, x):
    """The baseline's chunk length ending at its event time x."""
    t = np.asarray(t, float)
    i = r._ix(t, x)
    return float(t[i] - t[i - 1])


def event_item(kind, base, arms, tau, reads, dt_base=None, t_end=T_B):
    """§3.4 + §8-1 (d): one event; each read arm in censored_reading's 'rep' role, the baseline in its 'res' role; b = tau / 3; S1 and
    S2 carry the detection-bracket label ('within W's detection bracket': the arm's time in (t_W - dt_W, t_W]), gating nothing."""
    tb, lb = s._fin(base[0]), base[1]
    sb = q.event_state(kind, tb, lb)
    b = None if tau is None else tau / 3.0
    per, sources, not_read, kinds = {}, [], {}, set()
    for arm, (ta, la) in arms.items():
        why = reads.get(arm)
        if why is not None:
            per[arm] = dict(read=False, why=why)
            not_read[arm] = why
            continue
        ta = s._fin(ta)
        sa = q.event_state(kind, ta, la)
        rd = q.censored_reading(sa, ta, sb, tb, tau, t_end)
        e = abs(float(rd["diff"])) if rd["kind"] == "both observed" else None
        over = bool(e is not None and b is not None and e > b)
        br = None
        if arm in ("S1", "S2") and rd["kind"] == "both observed" and dt_base is not None:
            br = ("within W's detection bracket" if (tb - dt_base + r.EPS_T < ta <= tb + r.EPS_T) else "outside W's detection bracket")
        per[arm] = dict(read=True, state=sa, base_state=sb, reading=rd, e=e, over=over, state_differs=bool(sa != sb), bracket=br)
        kinds.add(rd["kind"])
        if over:
            sources.append(arm)
        elif sa != sb:
            sources.append(f"{arm}: state")
    if sources:
        cat = "sensitive (" + " | ".join(sources) + ")"
    elif not_read:
        cat = "not read (" + " | ".join(sorted(not_read)) + ")"
    elif tau is None and sb == "observed":
        cat = "no τ"
    elif kinds == {"both observed"}:
        cat = "within budget"
    else:
        cat = " | ".join(sorted(kinds))
    return dict(base=dict(t=tb, label=lb, state=sb), tau=tau, b=b, arms=per, category=cat, not_read=not_read, sources=sources)


def events_of(br, Eq, reads, t_base, arms=CONTRIB):
    """Every event item (E1, E2 onset and depletion per row; the first and median onsets), as W4b-2s's sens_events lists them.
    br[arm] = the arm's contract bracket ('W' the baseline's; None when not read); reads[arm] = the arm's status at t_b."""
    taus = {(it["id"], it["row"]): it for it in Eq["items"] if it["e"] is None}
    out = []

    def pair(arm, ev, kind, j):
        x = br.get(arm)
        if x is None:
            return (None, None)
        return (x[ev][kind][j], None if kind == "onset" else x[ev]["label"][j])

    def one(id_, row, kind, base, got):
        tau_ = (taus.get((id_, row)) or {}).get("tau")
        tb = s._fin(base[0])
        dtb = dt_before(t_base, tb) if tb is not None else None
        rd = {k: reads.get(k) for k in got}
        out.append(dict(id=id_, row=row, **event_item(kind, base, got, tau_, rd, dt_base=dtb)))

    for ev in ("E1", "E2"):
        for kind in ("onset", "depletion"):
            for j in range(NROW):
                one(f"{ev}_{kind}", j, kind, pair("W", ev, kind, j), {k: pair(k, ev, kind, j) for k in arms})
        for pos, nm in ((0, "first"), (1, "median")):
            fo = lambda x: (None if x is None else r.trench_onsets(x[ev]["onset"][:NROW])[pos])
            one(f"{ev}_onset_{nm}", None, "onset", (fo(br["W"]), None), {k: (fo(br.get(k)), None) for k in arms})
    return out


# ==== §3.5 S2's trigger and reading, §3.6 the package reading (pure) ===============================================================
def s2_trigger(items):
    """§3.5 + §8-1 (e): a comparable OBS item with e_S > b where S1 is read."""
    over = [x for x in items if x["comparable"] and x["tau"] is not None and x["contrib"]["S1"]["why"] is None
            and x["contrib"]["S1"]["e"] is not None and x["contrib"]["S1"]["e"] > x["b"]]
    return dict(triggered=bool(over), n=len(over),
                items=[dict(id=x["id"], level=x["level"], row=x["row"], e=x["e"], e_S=x["contrib"]["S1"]["e"], ratio=x["contrib"]["S1"]["e"] / x["tau"],
                            S1=x["values"]["S1"], W=x["W"], named=bool(x.get("named"))) for x in over])


def s2_reading(e_S, s1, s2):
    """§3.5: 'decreasing' when |S2 - S1| < |S1 - W| (= e_S), else 'not decreasing'; the ratio |S2 - S1| / |S1 - W|."""
    if s1 is None or s2 is None:
        return dict(reading="not read", ratio=None, d21=None)
    d = abs(float(s2) - float(s1))
    return dict(reading=("decreasing" if d < e_S else "not decreasing"), ratio=(d / e_S if e_S else None), d21=d)


def package_reading(items, events, identity):
    """§3.6: 'not readable (identity)'; 'incomplete (<arms>)' when an item reads 'not read', or keeps an unread arm behind its
    sensitivity or closure label (Codex review 2026-10-29 §5; the exceptions stay listed); 'within budget except <n> items' when
    items read 'sensitive' or 'not within budget on closure'; else 'within budget'. Comparable OBS items and every event item."""
    if not identity:
        return dict(reading="not readable (identity)", exceptions=[], named_exceptions=[], n_not_read=0, not_read_arms=[])
    pool = [x for x in items if x.get("comparable")] + list(events)
    # Review 2026-10-29 (§5): an unread arm kept behind a sensitivity or a closure label (deviation 1 (c)) is incomplete too
    nr = [x for x in pool if x["category"].startswith("not read") or (x.get("not_read") or {})]
    exc = [x for x in pool if x["category"].startswith("sensitive") or x["category"] == "not within budget on closure"]
    exl = [dict(id=x.get("id"), level=x.get("level"), row=x.get("row"), e=x.get("e"), category=x["category"], named=bool(x.get("named")),
                sources=x.get("sources")) for x in exc]
    arms = sorted({k for x in nr for k in (x.get("not_read") or {})})
    if nr:
        rd = f"incomplete ({' | '.join(arms)})"
    elif exc:
        rd = f"within budget except {len(exc)} items"
    else:
        rd = "within budget"
    return dict(reading=rd, exceptions=exl, named_exceptions=[x for x in exl if x["named"]], n_not_read=len(nr), not_read_arms=arms)


# ==== Codex review 2026-10-29: the archive supplement's readers (pure; post hoc, gating nothing) ===================================
def paired_bracket(t_arm, dt_arm, t_base, dt_base, b):
    """Review §4: the arm's detection bracket (t_arm - dt_arm, t_arm] and the baseline's (t_base - dt_base, t_base] bound the
    signed difference of the two crossings to (lo, hi) = (t_arm - dt_arm - t_base, t_arm - t_base + dt_base), for the crossing
    those brackets hold. 'resolved beyond budget' when (lo, hi) lies outside [-b, b], 'within the bracket-based budget' when it
    lies inside, else 'unresolved'."""
    if t_arm is None or t_base is None or dt_arm is None or dt_base is None:
        return dict(lo=None, hi=None, reading=None)
    lo, hi = float(t_arm) - float(dt_arm) - float(t_base), float(t_arm) - float(t_base) + float(dt_base)
    if b is None:
        rd = "no budget"
    elif lo >= b - r.EPS_T or hi <= -b + r.EPS_T:
        rd = "resolved beyond budget"
    elif lo >= -b - r.EPS_T and hi <= b + r.EPS_T:
        rd = "within the bracket-based budget"
    else:
        rd = "unresolved"
    return dict(lo=lo, hi=hi, reading=rd)


def s2_all(items, oW, o1, o2):
    """Review §2: every comparable OBS item with a tau, W / S1 / S2 and the signed d1 = S1 - W, d21 = S2 - S1, d2 = S2 - W against
    the item's own b. The registered category is carried, never changed."""
    out = []
    for x in items:
        if not x.get("comparable") or x.get("tau") is None:
            continue
        se = x["e"]
        w, a, c = (q._val(o[se], x["id"], x["level"], x["row"]) for o in (oW, o1, o2))
        d1, d21, d2 = a - w, c - a, c - w
        b, tau = x["b"], x["tau"]
        out.append(dict(id=x["id"], level=x["level"], row=x["row"], e=se, tau=tau, b=b, category=x["category"], named=bool(x.get("named")),
                        W=w, S1=a, S2=c, d1=d1, d21=d21, d2=d2, r1=abs(d1) / tau, r21=abs(d21) / tau, r2=abs(d2) / tau,
                        over_W2=bool(abs(d2) > b), over_21=bool(abs(d21) > b), reversal=bool(d1 * d21 < 0.0)))
    passing = [y for y in out if y["category"] == "within budget"]
    sens = [y for y in out if y["category"].startswith("sensitive")]
    pw2 = [y for y in passing if y["over_W2"]]
    counts = dict(items=len(out), passing=len(passing), passing_over_W2=len(pw2), passing_over_W2_by_id=dict(Counter(y["id"] for y in pw2)),
                  passing_over_21=sum(1 for y in passing if y["over_21"]), sensitive=len(sens),
                  sensitive_over_21=sum(1 for y in sens if y["over_21"]), sensitive_reversals=sum(1 for y in sens if y["reversal"]))
    return dict(items=out, counts=counts)


def accepted_steps(rows):
    """Review §3: the native steps of the accepted host runs (the ledger rows; one per booked chunk), from the step times the log
    prints (6-7 digits) -- not the evaluation counts, which include the discarded interface iterates."""
    per, hs, first, last, nni, one = [], [], [], [], 0, 0
    for x in rows:
        nat, dt = x["native"], float(x["dt"])
        h = np.diff(np.concatenate([[0.0], np.asarray(nat["t"], float)]))
        per.append(int(nat["steps"]))
        hs.extend(h.tolist())
        first.append(float(h[0]) / dt)
        last.append(float(h[-1]) / dt)
        nni += int(np.sum(nat["nni"])) if "nni" in nat else int(nat.get("nni_total", 0))
        one += int(h.size == 1)
    st = lambda a: dict(min=float(np.min(a)), median=float(np.median(a)), max=float(np.max(a)))
    return dict(chunks=len(rows), steps=int(sum(per)), nni=nni, steps_per_chunk=dict(min=int(min(per)), median=float(np.median(per)), max=int(max(per))),
                h_min=float(min(hs)), h_median=float(np.median(hs)), h_max=float(max(hs)), first_over_dt=st(first), last_over_dt=st(last),
                one_step_chunks=one)


# ==== §3.7 the predictions (pure) =========================================================================================================
def score_predictions(B, Wp, E):
    """P1-P13 from the stage records; a miss stays a miss; a prediction whose inputs are missing is a miss; P11 'not applicable'
    (None) when S2 does not run (§8-1 (f))."""
    B, Wp, E = (x or {} for x in (B, Wp, E))
    arms, items, events = E.get("arms") or {}, E.get("items") or [], E.get("events") or []
    s2, trig = E.get("s2") or {}, E.get("trigger") or {}

    def clean(arm, rung=False):
        x = arms.get(arm) or {}
        return bool(x.get("ran") and x.get("acceptance") == "accepted" and x.get("reached_t_b") and x.get("flagged") == []
                    and (not rung or x.get("rung2_chunks") == []))

    def read_items(arm):
        return [x for x in items if x.get("tau") is not None and (x["contrib"].get(arm) or {}).get("why", "-") is None
                and x["contrib"][arm].get("e") is not None]

    def within(arm):
        rd = read_items(arm)
        return bool(rd) and all(x["contrib"][arm]["e"] <= x["tau"] / 9.0 for x in rd)
    over_S = [x for x in read_items("S1") if x["contrib"]["S1"]["e"] > x["tau"] / 9.0]
    onsets = [x for x in events if "onset" in x["id"] and ((x.get("arms") or {}).get("S1") or {}).get("read")
              and x["arms"]["S1"].get("state") == "observed" and x["arms"]["S1"].get("base_state") == "observed"]
    acc = [k for k, x in arms.items() if x.get("ran") and x.get("accepted")]
    full = lambda pair: bool(pair and pair[1] > 0 and pair[0] == pair[1])
    if not s2.get("ran"):
        p11 = None
    else:
        rds = s2.get("readings") or []
        p11 = bool(rds) and sum(1 for x in rds if x.get("reading") == "decreasing") >= len(rds) / 2.0
    m38 = Wp.get("M38") or {}
    P = dict(
        P1=("B passes on its first reading", bool(B.get("all_pass"))),
        P2=("W' passes §3.2, and M38's identity on W' covers chunks 0-79 within 1e-12 m^3",
            bool((Wp.get("identity") or {}).get("pass_") and m38.get("chunks") == q.N_K and m38.get("max_abs") is not None and m38["max_abs"] <= TOL_ID)),
        P3=("T reaches t_b, accepted, with no flag and no rung-2 chunk", clean("T", rung=True)),
        P4=("I reaches t_b, accepted, with no flag", clean("I")),
        P5=("S1 reaches t_b, accepted, with no flag", clean("S1")),
        P6=("every OBS item where T is read has e_T <= tau/9", within("T")),
        P7=("every OBS item where I is read has e_I <= tau/9", within("I")),
        P8=("S2 is triggered: at least one comparable item has e_S > tau/9", bool(trig.get("triggered"))),
        P9=("the items with e_S > tau/9 include a named item", any(x.get("named") for x in over_S)),
        P10=("every both-observed onset item has e_S <= tau/3", bool(onsets) and all(x["arms"]["S1"]["e"] <= x["b"] for x in onsets)),
        P11=("if S2 runs, at least half of the items with e_S > tau/9 read 'decreasing'", p11),
        P12=("on every accepted arm, Ed is exactly 0 and F_dry is nonzero on the open side of every closure and reopening",
             bool(acc) and all(arms[k].get("Ed_zero") and full(arms[k].get("far_closures")) and full(arms[k].get("far_reopenings")) for k in acc)),
        P13=("on every accepted arm, the subsurface intake ((ii) + (iii) gross in) stays below 1 L at every endpoint",
             bool(acc) and all(arms[k].get("intake") and all(v < P13_MAX for v in arms[k]["intake"].values()) for k in acc)))
    return {k: dict(claim=cl, hit=(None if h is None else bool(h))) for k, (cl, h) in P.items()}


# ==== the readers on an arm's archive ===================================================================================================
def obs_at(kdir, contract_at, meter_path, metered):
    """W4b-2s's rep_obs_at with the arm's own chunk count (§8-1 (j); rep_obs_at caps it at K_fo's 80)."""
    bk = q.rep_books(kdir)
    n = int(np.asarray(bk["t"]).size - 1)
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


def arm_read(wd, sched, C):
    """W4b-2q's c_read with the arm's own schedule (§8-1 (j)): the endpoints reached, the flagged chunks, the host residual, the
    contract's observables through W4b-2a's represented reader (the events only when t_b is reached)."""
    z, rows = q._ledger_rows(wd)
    t = np.asarray(z["times"], float)
    reached = q.reached_endpoints(t)
    out = dict(reached=reached, reached_t_b=bool(T_B in reached), chunks=int(t.size - 1),
               flagged=[int(k) for k in np.flatnonzero(np.asarray(z["fb_flag"], float)[1:])],
               halvings=int(np.asarray(z["fb_halvings"], float)[1:].sum()),
               resid_ss_to=q._to_endpoints(t, [float(x["resid_ss"]) for x in rows]),
               schedule_equal=own_schedule_equal(t, list(sched)[:t.size - 1]))
    if reached:
        rb = dict(represented=r.rep_budget(wd, endpoints=reached))
        rep = a.rep_baseline(C, rb, log=lambda *x: None, kdir=wd, endpoints=reached)
        out["contract"] = dict(at=rep["at"], bracket=(rep["bracket"] if out["reached_t_b"] else None),
                               quanta=(rep["quanta"] if out["reached_t_b"] else None), checks=rep["checks"])
    return out


def _native_failures(wd):
    import w4b1dt_diag as dt
    return [dict(name=k, failures=int(v["failures"])) for k, v in dt.natives_in_dir(wd).items() if v and v.get("failures")]


def _finish(rec, wd, log=print):
    """After an arm's run: its readings (arm_read), the rung reader, the native failures, the costs."""
    if os.path.exists(os.path.join(wd, "coupled.npz")):
        rec.update(arm_read(wd, rec["schedule"], r.rep_coefficient()))
        rec["rungs"] = rungs(wd, rec["host_tol_factor"])
        recs = n2._records(wd)["records"]
        rec["costs"] = dict(evaluations=len(recs), steps=rec["native"]["steps"], nni_total=rec["native"]["nni_total"], wall_s=rec["wall_s"])
    else:
        rec.update(reached=[], reached_t_b=False)
    rec["native_failures"] = _native_failures(wd)
    log(f"  {rec['arm']}: {rec['wall_s']:.0f} s; reached t_b {rec.get('reached_t_b')}; chunks {rec.get('chunks')}; flagged {rec.get('flagged')}; "
        f"stopped {rec.get('stopped')}; infeasible {rec.get('infeasible')}; rungs {(rec.get('rungs') or {}).get('counts')}; "
        f"native failures {len(rec['native_failures'])}")


# ==== the stages ===========================================================================================================================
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


def _wp_passed(out):
    Wp = _need(out, STAGE_JSON["Wp"], "W' has not run")
    if not (Wp.get("identity") or {}).get("pass_"):
        raise SystemExit("W' failed its identity (§3.2): nothing else runs or is read (prereg §1)")
    return Wp


# ---- B ---------------------------------------------------------------------------------------------------------------------------------
def stage_B(out, log=print):
    """§2.4: tests/test_w4b2v.py, the network suite and the cases suite (M39 changes shared coupler code)."""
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
        counts = {k: sum(1 for v in cases.values() if v == k) for k in ("passed", "failed", "skipped")}
        return key, dict(returncode=p.returncode, counts=counts, failed=[k for k, v in cases.items() if v == "failed"],
                         tail=p.stdout.splitlines()[-3:], cases=(cases if key == "U" else None), wall_s=time.perf_counter() - t0)

    jobs = (("U", net_dir, ["tests/test_w4b2v.py"]), ("network", net_dir, ["tests"]), ("cases", HERE, ["."]))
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


# ---- Wp, T, I, S1: the runs --------------------------------------------------------------------------------------------------------------
def _m38(wd):
    inp, _J, _z = s.archive_inputs(wd, s.fo_reader(RULE))
    idn = s.ledger(inp)["identity"]
    return dict(chunks=idn["chunks"], max_abs=idn["max_abs"], at=idn["at"], n_ck=int(len(inp["S_w"])))


def stage_Wp(out, log=print):
    """§3.2: W' = the baseline with M39 on; bit-identical to W on every record, series, checkpoint, deck and press.00001, plus c0081."""
    _refuse(out, STAGE_JSON["Wp"])
    _b_passed(out)
    W = json.load(open(os.path.join(SRC_S, "W4b2s_W.json")))
    pre = s.wc_gate(_arm_record("Wp"), W, post=False)
    log(f"  W' arguments against W's (W4b-2s WC_FIELDS): {pre['pass_']} {pre['fields_unequal']}")
    if not pre["pass_"]:
        _save(out, STAGE_JSON["Wp"], dict(prereg=PREREG, WC_pre=pre, not_run="W' arguments differ from W's"))
        raise SystemExit("W' arguments differ from W's: not run")
    rec, wd = _arm_run(out, "Wp", log)
    rec["WC_pre"] = pre
    _finish(rec, wd, log)
    if os.path.exists(os.path.join(wd, "coupled.npz")):
        rec["identity"] = full_identity(wd, SRC_W)
        rec["M38"] = _m38(wd)
    else:
        rec["identity"] = dict(pass_=False, why="no coupled.npz")
    _save(out, STAGE_JSON["Wp"], rec)
    g = rec["identity"]
    log(f"  W' identity {g['pass_']}: " + "; ".join(f"{k} {v['pass_']}" for k, v in g.items() if isinstance(v, dict))
        + f"; M38 {rec.get('M38')}")


def stage_arm(out, arm, log=print):
    """§2.2: T, I or S1, after W' passes."""
    _refuse(out, STAGE_JSON[arm])
    _b_passed(out)
    _wp_passed(out)
    rec, wd = _arm_run(out, arm, log)
    _finish(rec, wd, log)
    _save(out, STAGE_JSON[arm], rec)


# ---- M: the meter on an arm ---------------------------------------------------------------------------------------------------------------
def stage_M(out, arm, log=print):
    """§2.3: H1's construction (replay_db, tol_mult 1, step_div 1) on the arm's accepted chunks to the last endpoint it reached; M-I1 and
    M-I2 against the arm's own archive. W' is not metered: W's meter serves (§3.2)."""
    key = _m_key(arm)
    _refuse(out, key)
    _b_passed(out)
    if arm == "Wp":
        raise SystemExit("W' is not metered: W's M_W_meter.npz serves (prereg §2.3)")
    X = _need(out, STAGE_JSON[arm], f"{arm} has not run")
    rec = dict(prereg=PREREG, arm=arm)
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
               wall_s=time.perf_counter() - t0, cost_limited=bool(time.perf_counter() - t0 > CAP_M_MIN * 60.0))
    _save(out, key, rec)
    log(f"  M {arm}: {n} chunks; {rec['wall_s']:.0f} s; M-I1 {rec['I1']['pass_']}; M-I2 {rec['I2']['pass_']}")


# ---- the arm readings (in S2's trigger and in E) ----------------------------------------------------------------------------------------
def _meter_of(out, arm):
    """The arm's meter record and npz: W' uses W's (§2.3)."""
    if arm == "Wp":
        return json.load(open(os.path.join(SRC_S, "W4b2s_M.json"))), os.path.join(SRC_S, "M_W_meter.npz")
    return fl._load_json(out, _m_key(arm)), os.path.join(out, f"M_{arm}_meter.npz")


def arm_acceptance(out, arm, taus, Cn, t62):
    """§3.3 + §8-1 (a): the arm's A1-A10 on its own archive, its acceptance reading (W4b-2s's order), 'accepted' for the read rule
    (A4-A9 on the part it ran), the read status per endpoint, its OBS values; the review's readers (reported)."""
    X = _need(out, STAGE_JSON[arm])
    wd = os.path.join(out, arm)
    base = dict(arm=arm, ran=bool(os.path.exists(os.path.join(wd, "coupled.npz"))), stopped=X.get("stopped"), infeasible=X.get("infeasible"),
                native=X.get("native"), native_failures=X.get("native_failures"), costs=X.get("costs"), rungs=(X.get("rungs") or {}).get("counts"),
                reached=X.get("reached") or [], reached_t_b=bool(X.get("reached_t_b")), flagged=X.get("flagged"))
    if not base["ran"]:
        info = arm_info([0.0], [False], [], X.get("stopped"), X.get("infeasible") or "no series", False)
        return dict(base, accepted=False, acceptance="incomplete (run)", A=None, info=info, reads={str(e): read_status(info, e) for e in ENDPOINTS},
                    obs={}, bracket=None, times=None, rung2_chunks=[])
    reader = s.fo_reader(RULE)
    inp, J, z = s.archive_inputs(wd, reader)
    led, itl = s.ledger(inp), s.iterate_ledger(J["records"], J["sids"])
    n = int(inp["w"].shape[0])
    M, mpath = _meter_of(out, arm)
    M = M or {}
    metered = bool((M.get("I1") or {}).get("pass_") and (M.get("I2") or {}).get("pass_"))
    reached = [str(e) for e in X["reached"]]
    oX, _bk, _cc = obs_at(wd, X["contract"]["at"], mpath, metered)
    A = {}
    nf = (X.get("native") or {}).get("failures")
    A["A1"] = dict(pass_=bool(X.get("reached_t_b") and X.get("chunks") == len(X["schedule"]) and X.get("schedule_equal") and X.get("stopped") is None
                              and X.get("infeasible") is None and nf == 0),
                   chunks=X.get("chunks"), schedule_chunks=len(X["schedule"]), schedule_equal=X.get("schedule_equal"), stopped=X.get("stopped"),
                   infeasible=X.get("infeasible"), native_failures=nf)
    flags = list(X.get("flagged") or [])
    A["A2"] = dict(pass_=not flags, flags=len(flags), flagged=flags)
    ret = s.retained_by_chunk(J["records"], n)
    nseg = len(J["sids"])
    ch = [dict(k=k, resid_max=float(x["resid_max"]), fill_max=float(np.abs(x["resid_scaled"][:nseg]).max()),
               far_max=(float(np.abs(x["resid_scaled"][nseg:]).max()) if len(x["resid_scaled"]) > nseg else None), limiting=x["limiting"])
          for k, x in sorted(ret.items())]
    A["A3"] = dict(pass_=None, chunks=ch, max_resid=max(x["resid_max"] for x in ch))
    l2 = s.l2_reading(led, itl)
    A["A4"] = dict(l2, pass_=l2["pass_"])
    idents = {se: o["identity"] for se, o in oX.items()}
    A["A5"] = dict(pass_=bool(metered and sorted(oX) == sorted(reached) and all(v is not None and v <= TOL_METERED for v in idents.values())),
                   M_I1=(M.get("I1") or {}).get("pass_"), M_I2=(M.get("I2") or {}).get("pass_"), identity_by_endpoint=idents, endpoints=reached)
    a6 = {se: s.a6_check(dict(nb_total=o["clo"]["nb_total"], domain_resid=o["domain"], terms=s.a6_terms(o, taus, se, Cn["n_f"])), metered=A["A5"]["pass_"])
          for se, o in oX.items()}
    A["A6"] = dict(pass_=bool(sorted(a6) == sorted(reached) and all(x["pass_"] for x in a6.values())), c_R_read=A["A5"]["pass_"], by_endpoint=a6)
    A["A7"] = s.availability(J["records"], z)
    m28, parts = s.m28_of(z)
    A["A8"] = dict(pass_=bool(m28["passes"] and parts["max_abs_diff_m3"] <= s.TOL_PARTS), m28=m28, parts=parts)
    A["A9"] = dict(pass_=bool(led["identity"]["chunks"] == n and n > 0 and led["identity"]["max_abs"] <= TOL_ID), identity=led["identity"], chunks_run=n,
                   R=dict(total=led["R_total"], abs_total=led["R_abs_total"], by_segment=led["R_by_segment"], cum_to=led["R_cum_to"]))
    tr = led["transitions"]
    dts = np.diff(np.asarray(inp["t"], float))
    opens = [(x["Ed_open"], dts[x["k_open"]]) for x in tr["closures"] + tr["reopenings"]]
    A["A10"] = dict(pass_=None, n_closures=len(tr["closures"]), n_reopenings=len(tr["reopenings"]), n_crossings=itl["n_crossings"],
                    crossing_chunks=itl["crossing_chunks"], switch=dict(max_abs_Ed_open=max([abs(x) for x, _ in opens] + [abs(x["Ed_open"]) for x in itl["crossings"]], default=0.0),
                                                                        sum_abs_Ed_open_dt=float(sum(abs(x) * d for x, d in opens))),
                    activity=itl["activity"], closed_count=led["closed_count"])
    acceptance = s.acceptance_reading(A, wi1=True)
    accepted = bool(all(A[k]["pass_"] for k in ("A4", "A5", "A6", "A7", "A8", "A9")))
    rung2 = list((X.get("rungs") or {}).get("rung2_chunks") or []) if arm == "T" else []
    t = np.asarray(z["times"], float)
    info = arm_info(t, np.asarray(z["fb_flag"], bool), rung2, X.get("stopped"), X.get("infeasible"), accepted)
    reads = {str(e): read_status(info, e) for e in ENDPOINTS}
    hit = np.flatnonzero(np.abs(t - t62) <= r.EPS_T)
    k1 = int(hit[0]) if hit.size else None
    review = None
    if k1 is not None:
        sw = s.switch_parts(inp, led, k1)
        rw = s.reweighting_profile(led, inp["t"], k1, marks=ENDPOINTS)
        rw.pop("cum")
        mem, _prof = s.reopening_memory(inp, led)
        review = dict(k_first=k1, switch=sw, reweighting=rw,
                      memory=dict(n=len(mem), chunks=s._rng(mem, "chunks"), days=s._rng(mem, "days"), dpsi_max=s._rng(mem, "dpsi_max"),
                                  dpsi_wall=s._rng(mem, "dpsi_wall"), psi_wall_close=s._rng(mem, "psi_wall_close"),
                                  psi_wall_open=s._rng(mem, "psi_wall_open"), F_dry_reopen=s._rng(mem, "F_dry_reopen"),
                                  max_L_dS=max((x["L_dS"] for x in mem), default=None)))
    far = (review or {}).get("switch", {}).get("far") or {}
    intake = {se: q._val(o["obs"], "ii_in", "total") + q._val(o["obs"], "iii_in", "total") for se, o in oX.items() if o["mt"] is not None}
    return dict(base, accepted=accepted, acceptance=acceptance, A=A, info=info, reads=reads, obs={se: o["obs"] for se, o in oX.items()}, oX=oX,
                bracket=(X.get("contract") or {}).get("bracket"), times=t, rung2_chunks=rung2, review=review, metered=metered,
                Ed_zero=bool(np.all(np.asarray(inp["Ed"], float) == 0.0)),
                far_closures=((far.get("closures") or {}).get("nonzero"), (far.get("closures") or {}).get("n")),
                far_reopenings=((far.get("reopenings") or {}).get("nonzero"), (far.get("reopenings") or {}).get("n")), intake=intake)


def _baseline_closure(base, taus, Cn):
    """The baseline's closure term c per OBS item (W4b-2s's a6_terms: |c_R| or nb, depth in mm)."""
    out = {}
    for se, o in base["oX"].items():
        for x in s.a6_terms(o, taus, se, Cn["n_f"]):
            out[(x["id"], x["level"], x["row"], se)] = x["val"]
    return out


def _t62():
    zW = np.load(os.path.join(SRC_W, "coupled.npz"), allow_pickle=True)
    return float(np.asarray(zW["times"], float)[s.C2_FIRST_U0[0]])


def _readings(out, arms_run, taus, Cn):
    t62 = _t62()
    R = {k: arm_acceptance(out, k, taus, Cn, t62) for k in arms_run}
    obs = {"W": R["Wp"]["obs"]}
    reads = {}
    for k in CONTRIB:
        if k in R:
            obs[k], reads[k] = R[k]["obs"], R[k]["reads"]
        else:
            reads[k] = {str(e): "not run" for e in ENDPOINTS}
    return R, obs, reads


# ---- S2: the trigger, then the run ------------------------------------------------------------------------------------------------------------
def stage_S2(out, log=print):
    """§3.5: S2 runs only when S1 is accepted and a comparable item has e_S > tau/9 where S1 is read."""
    _refuse(out, STAGE_JSON["S2"])
    _b_passed(out)
    _wp_passed(out)
    _need(out, STAGE_JSON["S1"], "S1 has not run")
    if fl._load_json(out, _m_key("S1")) is None:
        raise SystemExit("S1's meter has not run: S2's trigger needs it (A5, A6)")
    Eq = json.load(open(os.path.join(s.SRC_Q, "W4b2q_E.json")))
    taus, Cn = s._tau_index(Eq), r.rep_coefficient()
    R, obs, reads = _readings(out, ("Wp", "S1"), taus, Cn)
    items = items_of(obs, taus, reads, _baseline_closure(R["Wp"], taus, Cn))
    trig = s2_trigger(items)
    rec = dict(prereg=PREREG, trigger=trig, S1_accepted=R["S1"]["accepted"], S1_reads=R["S1"]["reads"])
    log(f"  S2 trigger: {trig['triggered']} ({trig['n']} items; S1 accepted {R['S1']['accepted']})")
    if not trig["triggered"]:
        rec["not_run"] = "not triggered (prereg §3.5)"
        _save(out, STAGE_JSON["S2"], rec)
        return
    run, wd = _arm_run(out, "S2", log)
    _finish(run, wd, log)
    run.update(rec)
    _save(out, STAGE_JSON["S2"], run)


# ---- E ----------------------------------------------------------------------------------------------------------------------------------------
def _slim(x):
    return {k: v for k, v in x.items() if k not in ("obs", "oX", "times", "bracket")}


def stage_E(out, log=print):
    """§3.3 - §3.6: every arm's acceptance, the contributions and categories, the events, S2's reading, the package reading."""
    _refuse(out, STAGE_JSON["E"])
    t0 = time.perf_counter()
    Wp = _need(out, STAGE_JSON["Wp"], "W' has not run")
    if not (Wp.get("identity") or {}).get("pass_"):
        _save(out, STAGE_JSON["E"], dict(prereg=PREREG, package=dict(reading="not readable (identity)"), not_read="W' failed its identity (§3.2)"))
        log("  E: not readable (identity)")
        return
    for k in CONTRIB:
        _need(out, STAGE_JSON[k], f"{k} has not run")
    S2 = _need(out, STAGE_JSON["S2"], "S2's stage (the trigger) has not run")
    s2_ran = "not_run" not in S2
    arms_run = ("Wp",) + CONTRIB + (("S2",) if s2_ran else ())
    for k in arms_run:
        if k != "Wp" and (_need(out, STAGE_JSON[k]).get("reached") and fl._load_json(out, _m_key(k)) is None):
            raise SystemExit(f"{k} reached an endpoint but its meter has not run")
    Eq = json.load(open(os.path.join(s.SRC_Q, "W4b2q_E.json")))
    taus, Cn = s._tau_index(Eq), r.rep_coefficient()
    R, obs, reads = _readings(out, arms_run, taus, Cn)
    clo = _baseline_closure(R["Wp"], taus, Cn)
    missing_c = [k for k, v in clo.items() if v is None and (taus.get(k) or {}).get("tau") is not None]
    items = items_of(obs, taus, reads, clo)
    sb = str(T_B)
    br = {"W": R["Wp"]["bracket"]}
    rd_tb = {}
    for k in CONTRIB:
        br[k] = R[k]["bracket"] if k in R else None
        rd_tb[k] = reads[k].get(sb, "not run")
    events = events_of(br, Eq, rd_tb, R["Wp"]["times"])
    trig = s2_trigger(items)
    s2 = dict(ran=s2_ran, trigger_stage=S2.get("trigger"), trigger_equal=bool(json.dumps(q.r._js(trig), sort_keys=True) == json.dumps(S2.get("trigger"), sort_keys=True)))
    if s2_ran:
        oS2, rS2 = R["S2"]["obs"], R["S2"]["reads"]
        rds = []
        for x in trig["items"]:
            se = x["e"]
            v2 = q._val(oS2[se], x["id"], x["level"], x["row"]) if (rS2.get(se) is None and se in oS2) else None
            rds.append(dict(x, S2=v2, S2_why=rS2.get(se), **s2_reading(x["e_S"], x["S1"], v2)))
        s2.update(readings=rds, counts=dict(Counter(y["reading"] for y in rds)), note="S2 changes no category; e_S stays |S1 - W| (§3.5)")
    ev_S = [dict(id=x["id"], row=x["row"], e_S=x["arms"]["S1"]["e"]) for x in events
            if (x["arms"].get("S1") or {}).get("read") and x["arms"]["S1"].get("over")]
    pk = package_reading(items, events, identity=True)
    # §8-1 (b): the baseline's values from W' against W4b2s_E.json's W values
    Es = json.load(open(os.path.join(SRC_S, "W4b2s_E.json")))
    ref = {(x["id"], x["level"], x["row"], x["e"]): x["W"] for x in Es["sensitivity"]["items"]}
    mism = [dict(id=x["id"], level=x["level"], row=x["row"], e=x["e"], Wp=x["W"], W=ref.get((x["id"], x["level"], x["row"], x["e"])))
            for x in items if ref.get((x["id"], x["level"], x["row"], x["e"]), s._MISSING) != x["W"]]
    arms_out = {}
    for k, x in R.items():
        y = _slim(x)
        y["reads"] = x["reads"]
        arms_out[k] = y
    cc = Counter(x["category"] for x in items if x["comparable"])
    rec = dict(prereg=PREREG, arms=arms_out, items=items, events=events, trigger=trig, s2=s2, events_e_S_over=ev_S, package=pk,
               counts=dict(items=dict(cc), items_all=dict(Counter(x["category"] for x in items)), events=dict(Counter(x["category"] for x in events)),
                           sigma_over=sum(1 for x in items if x["comparable"] and x.get("sigma_over"))),
               named=[x for x in items if x["named"]], baseline_vs_W=dict(compared=len(items), mismatches=len(mism), first=mism[:20]),
               closure_missing=missing_c[:20], wall_s=time.perf_counter() - t0)
    _save(out, STAGE_JSON["E"], rec)
    log(f"  E: {pk['reading']}; items {dict(cc)}; events {rec['counts']['events']}; trigger {trig['triggered']} ({trig['n']}); "
        f"baseline vs W {len(mism)} mismatches; " + "; ".join(f"{k} {x['acceptance']} (read rule {x['accepted']})" for k, x in R.items())
        + f"; {rec['wall_s']:.0f} s")


# ---- summary --------------------------------------------------------------------------------------------------------------------------------
def stage_summary(out, log=print):
    _refuse(out, STAGE_JSON["summary"])
    B, Wp, E = (fl._load_json(out, STAGE_JSON[k]) for k in ("B", "Wp", "E"))
    P = score_predictions(B, Wp, E)
    order = lambda ks: sorted(ks, key=lambda k: int(k[1:]))
    rec = dict(prereg=PREREG, predictions=P, hits=order(k for k, v in P.items() if v["hit"] is True),
               misses=order(k for k, v in P.items() if v["hit"] is False), not_applicable=order(k for k, v in P.items() if v["hit"] is None),
               package=((E or {}).get("package") or {}).get("reading"))
    _save(out, STAGE_JSON["summary"], rec)
    log(f"  summary: {rec['package']}; hits {rec['hits']}; misses {rec['misses']}; not applicable {rec['not_applicable']}")


# ---- the review supplement (Codex review 2026-10-29; archive only, post hoc, gating nothing) --------------------------------------
REVIEW = "validation/sanity/W4b-2v_critical_review__2026-10-29.md"


def stage_review(out, log=print):
    """The review's archive-only supplement: the repaired package reading on the landed items and events (§5); S2 on every
    comparable OBS item, signed (§2); S2's events with the detection-bracket labels §3.4 promised, and the S1 -> S2 category
    transitions; the paired detection brackets for S1 and S2 (§4); the accepted native steps and the host residual per arm (§3).
    No landed JSON is read differently or rewritten; nothing here changes a category, the package reading or a prediction."""
    _refuse(out, STAGE_JSON["review"])
    t0 = time.perf_counter()
    E, G = _need(out, STAGE_JSON["E"]), _need(out, STAGE_JSON["summary"])
    pk = package_reading(E["items"], E["events"], identity=True)
    Eq = json.load(open(os.path.join(s.SRC_Q, "W4b2q_E.json")))
    taus, Cn = s._tau_index(Eq), r.rep_coefficient()
    R, _obs, _reads = _readings(out, ARMS, taus, Cn)
    sa = s2_all(E["items"], R["Wp"]["obs"], R["S1"]["obs"], R["S2"]["obs"])
    intake = {}
    for qid, level in (("T_c", "total"), ("i_net", "total")):
        xs = [x for x in sa["items"] if x["id"] == qid and x["level"] == level]
        ab, rl = max(xs, key=lambda x: abs(x["d2"])), max(xs, key=lambda x: x["r2"])
        intake[qid] = dict(max_abs=dict(e=ab["e"], d2=ab["d2"], r2=ab["r2"]), max_ratio=dict(e=rl["e"], d2=rl["d2"], r2=rl["r2"]))
    sb = str(T_B)
    br = {"W": R["Wp"]["bracket"], "S2": R["S2"]["bracket"]}
    ev2 = events_of(br, Eq, {"S2": R["S2"]["reads"].get(sb)}, R["Wp"]["times"], arms=("S2",))
    assert [(x["id"], x.get("row")) for x in ev2] == [(x["id"], x.get("row")) for x in E["events"]]
    trans = Counter(f"{x1['category']} -> {x2['category']}" for x1, x2 in zip(E["events"], ev2))
    paired = []
    for x1, x2 in zip(E["events"], ev2):
        for arm, x in (("S1", x1), ("S2", x2)):
            a = x["arms"].get(arm) or {}
            rd = a.get("reading") or {}
            if rd.get("kind") != "both observed":
                continue
            tb = float(x["base"]["t"])
            ta = tb + float(rd["diff"])
            pb = paired_bracket(ta, dt_before(R[arm]["times"], ta), tb, dt_before(R["Wp"]["times"], tb), x.get("b"))
            paired.append(dict(id=x["id"], row=x.get("row"), arm=arm, category=x["category"], t_base=tb, t_arm=ta, diff=float(rd["diff"]),
                               b=x.get("b"), bracket=a.get("bracket"), **pb))
    pc = {arm: dict(Counter(f"{y['category']} | {y['reading']}" for y in paired if y["arm"] == arm)) for arm in ("S1", "S2")}
    states = [dict(id=x2["id"], row=x2.get("row"), S1=x1["category"], S2=x2["category"], reading=(x2["arms"]["S2"].get("reading") or {}))
              for x1, x2 in zip(E["events"], ev2) if x2["arms"]["S2"].get("state_differs")]
    steps = {k: accepted_steps(q._ledger_rows(os.path.join(out, k))[1]) for k in ARMS}
    resid = {k: _need(out, STAGE_JSON[k]).get("resid_ss_to") for k in ARMS}
    costs = {k: _need(out, STAGE_JSON[k]).get("costs") for k in ARMS}
    rec = dict(prereg=PREREG, review=REVIEW, post_hoc=True, note="archive only; gating nothing; no category, package reading or prediction changed",
               package=dict(landed=E["package"]["reading"], repaired=pk["reading"], equal=bool(pk["reading"] == E["package"]["reading"]),
                            n_not_read=pk["n_not_read"]),
               predictions=dict(hits=G["hits"], misses=G["misses"]), s2_all=sa, intake_W2=intake, events_S2=ev2,
               event_transitions=dict(trans), event_states_S2=states, paired=paired, paired_counts=pc, accepted_steps=steps,
               costs=costs, host_resid=resid, wall_s=time.perf_counter() - t0)
    _save(out, STAGE_JSON["review"], rec)
    c = sa["counts"]
    log(f"  review: package {pk['reading']} (landed {E['package']['reading']}); S2 all items: {c['passing_over_W2']} passing items over b "
        f"for W-S2 {c['passing_over_W2_by_id']}, {c['passing_over_21']} with S2-S1 over b, {c['sensitive_reversals']} reversals; events "
        f"{dict(trans)}; paired {pc}; steps " + ", ".join(f"{k} {v['steps']}" for k, v in steps.items()) + f"; {rec['wall_s']:.0f} s")


STAGES = {"B": stage_B, "Wp": stage_Wp, "T": lambda o, log=print: stage_arm(o, "T", log), "I": lambda o, log=print: stage_arm(o, "I", log),
          "S1": lambda o, log=print: stage_arm(o, "S1", log), "S2": stage_S2, "E": stage_E, "summary": stage_summary, "review": stage_review}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stage", required=True, choices=sorted(list(STAGES) + ["M"]))
    ap.add_argument("--arm", choices=ARMS, help="M only: the arm to meter")
    ap.add_argument("--out", default=OUT)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    tag = args.stage + (f"_{args.arm}" if args.stage == "M" else "")
    log_path = os.path.join(args.out, f"stage_{tag}.log")

    def log(msg):
        print(msg, flush=True)
        with open(log_path, "a") as f:
            f.write(msg + "\n")
    log(f"== W4b-2v stage {tag} {time.strftime('%Y-%m-%dT%H:%M:%S')}")
    if args.stage == "M":
        if not args.arm:
            raise SystemExit("--stage M needs --arm")
        stage_M(args.out, args.arm, log=log)
    else:
        STAGES[args.stage](args.out, log=log)


if __name__ == "__main__":
    main()
