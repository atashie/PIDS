#!/usr/bin/env python3
"""W4b-2i (docs/plans/2026-10-29-W4b-2i-inner-integrators-prereg.md, as amended §9): the inner time integrators at a fixed schedule,
and the host tolerance on the fine schedule. Each arm changes one numerical setting of its base, a W4b-2v archive:
    R   W' with the sub-models' step cap submodel_dt_frac 1/128 (from 1/64)
    N   W' with the host's native step capped at rnd(chunk / 8), the start clamped (M41', §9-2)
    Q   W' with the network's substeps 40 (from 20) (M42, §9-1)
    H2  S2 with the host tolerance x 0.001 (from x 0.01), on S2's schedule
W'' (W' with M40 on, M41' None and M42 20 explicitly) is the identity gate and the baseline's sub-model step record (M40, §9-3).

    B        tests/test_w4b2i.py, the network and cases suites                                     -> W4b2i_B.json
    Wpp      W'': the run, the identity against W4b-2v's W' (§3.2 as amended §9-4), M40 reconciled  -> W4b2i_Wpp.json
    R N Q H2 the arms (§2.3), concurrently after W'' passes                                         -> W4b2i_<arm>.json
    M        --arm <arm>: H1's meter on the arm's accepted chunks; M-I1, M-I2 (§2.4)                -> W4b2i_M_<arm>.json (+ M_<arm>_meter.npz)
    E        each arm's A1-A10 with the rung rule (§9-2), its items and events against its own base (§3.4), the package
             reading (§3.6), the attribution (§3.5, §9-5), M40, the step tables and the clock (§9-2) -> W4b2i_E.json
    summary  the predictions (§3.7 as amended §9-7)                                                  -> W4b2i_gates.json
    review   Codex's landed review (2026-10-30): archive only, post hoc, gating nothing               -> W4b2i_review.json

W'''s gate is `wpp_gate` (the identity, M40 present and reconciled with W'''s and W''s checkpoints on all 3,040 entries); the launches,
E and P2 read it (Codex's landed review §1). Each arm's own reconciliation is reported in its A record, not an acceptance condition.

W4b-2v's readers are reused by import and none of them is changed; W4b-2i's own (pure) readers are the identity on equal checkpoint
sets, the per-arm items, the attribution, M40's reconciliation and summary, the clock and the rung list. Read only: ~/parflow-runs/w4b2v/
(Wp/, S2/, their JSONs, W4b2v_M_S2.json, M_S2_meter.npz, W4b2v_E.json), W4b-2s's W meter and W4b-2q's tau (through W4b-2v's readers).
Every run directory is fresh; a JSON once written is not rewritten. `pmset -g batt` is read before B and every native launch, and a
launch on battery is refused unless --battery-deviation names its prereg §8 entry (§9-7).

    PARFLOW_DIR=~/parflow/install caffeinate -s -i .venv/bin/python parflow/cases/w4b2i.py --stage Wpp --out ~/parflow-runs/w4b2i
"""
import argparse
import contextlib
import json
import os
import subprocess
import sys
import time
from collections import Counter

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "network")))

import w4b_ladder as w                                             # noqa: E402
import w4b2 as w2                                                  # noqa: E402
import w4b2c as c                                                  # noqa: E402
import w4b2n as n2                                                 # noqa: E402
import w4b2q as q                                                  # noqa: E402
import w4b2r as r                                                  # noqa: E402
import w4b2s as s                                                  # noqa: E402
import w4b2v as v                                                  # noqa: E402
import w4b1f_loam as fl                                            # noqa: E402
import pf_logs                                                     # noqa: E402
from pids_network.sidecar import parflow_host as ph               # noqa: E402
from pids_network.exchange.radial import M40_FIELDS, M40_ROLES   # noqa: E402
from pids_network.sidecar.coupler import M40_OTHER                # noqa: E402

PREREG = "docs/plans/2026-10-29-W4b-2i-inner-integrators-prereg.md"
OUT = os.path.expanduser("~/parflow-runs/w4b2i")
SRC_V = v.OUT
ENDPOINTS, T_B = v.ENDPOINTS, v.T_B
LITRE = 1e-3
# §2.3 as amended §9-1, §9-2: the arms, their bases, their one change and their (soft) wall caps
ARMS = ("Wpp", "R", "N", "Q", "H2")
RUN_ARMS = ("R", "N", "Q", "H2")
BASE_OF = dict(Wpp="Wp", R="Wp", N="Wp", Q="Wp", H2="S2")
CHANGE = dict(Wpp="none (M40 on, M41' None, M42 20 explicitly)", R="submodel_dt_frac 1/128", N="host_max_step_frac 1/8 (M41')",
              Q="network_substeps 40 (M42)", H2="host_tol_factor 0.001 on S2's schedule")
CHANGE_KEYS = dict(Wpp=(), R=("submodel_dt_frac",), N=(), Q=(), H2=("host_tol_factor",))
CAP_MIN = dict(Wpp=60, R=120, N=180, Q=120, H2=240)
R_FRAC, N_FRAC, Q_SUBSTEPS, H2_FACTOR = 1.0 / 128, 1.0 / 8, 40, 0.001
M40_KEYS = ("m40_booked", "m40_names", "m40_other", "m40_proposal")
M40_PER_CHUNK = 2 * v.NROW                                         # §9-3: the (segment, wet | dry) entries of one chunk on K_fo
TOL_H = 1e-9                                                       # §9-3: |h_sum - the chunk| (d)
P12_MAX = 1.0 * LITRE
STAGE_JSON = dict(B="W4b2i_B", Wpp="W4b2i_Wpp", R="W4b2i_R", N="W4b2i_N", Q="W4b2i_Q", H2="W4b2i_H2", E="W4b2i_E", summary="W4b2i_gates")


def _m_key(arm):
    return f"W4b2i_M_{arm}"


# ==== §9-2 the failure-free host clock (pure) =========================================================================================
def clock(dts, max_step_frac=None, growth=1.3):
    """The host's native steps per chunk with no nonlinear failure and no dump retry, rung 0 (parflow_host.run_chunk, build_host_run;
    ParFlow's Growth: the step grown before the first step too, clamped to [MinStep, MaxStep], truncated at the stop). The carry is
    the last printed step (pf_logs.last_dt: %e), then min with the chunk. With max_step_frac, M41': MaxStep = rnd(dt f), the start
    clamped to it. Returns [[(t, h), ...] per chunk], t from the chunk's start."""
    carry, out = None, []
    for dt in dts:
        dt = float(dt)
        dt0 = min(carry if carry is not None else dt / 5.0, dt)
        mx = dt
        if max_step_frac is not None:
            mx = ph.rnd(dt * float(max_step_frac))
            dt0 = min(dt0, mx)
        init = ph.rnd(max(ph.rnd(ph.ladder_settings(0, dt0, 1.0, 1)[0]), ph.BASE))
        mx, stop = ph.rnd(mx), ph.rnd(dt)
        mn = ph.rnd(init * 1e-3)
        t, h, st = 0.0, init, []
        while t < stop - 1e-15:
            h = min(max(h * growth, mn), mx)
            if t + h >= stop:
                h = stop - t
            t += h
            st.append((t, h))
        out.append(st)
        carry = min(float(f"{st[-1][1]:e}"), dt)
    return out


def clock_steps(tabs):
    return [len(x) for x in tabs]


def clock_vs_logs(tabs, wd, rows):
    """Each accepted run's printed step table against the clock's, as printed (%e): the chunks equal, the first unequal."""
    eq, bad = 0, []
    for k, (st, x) in enumerate(zip(tabs, rows)):
        tab = q.log_rows(os.path.join(wd, f"{x['name']}.out.log"))
        mine = [(f"{t:e}", f"{h:e}") for t, h in st]
        if mine == tab:
            eq += 1
        else:
            bad.append(dict(k=k, name=x["name"], clock=len(mine), log=len(tab)))
    return dict(chunks=len(rows), equal=eq, unequal=bad[:20], n_unequal=len(bad), all_equal=bool(rows and eq == len(rows) == len(tabs)))


# ==== §9-4 the identity (pure on two directories) =====================================================================================
def _id_series_same(dn, dr):
    """coupled.npz: the new key set is the reference's plus exactly M40's four keys (the reference has none); every other key
    bit-equal (W4b-2v's comparison, the host ledger's wall_s exempt)."""
    zn = np.load(os.path.join(dn, "coupled.npz"), allow_pickle=True)
    zr = np.load(os.path.join(dr, "coupled.npz"), allow_pickle=True)
    kn, kr, mk = set(zn.files), set(zr.files), set(M40_KEYS)
    bad = sorted((kn - mk) ^ kr) + [f"missing {k}" for k in sorted(mk - kn)] + [f"reference has {k}" for k in sorted(mk & kr)]
    for k in sorted((kn & kr) - mk):
        if k in v._TIMING:
            jn, jr = json.loads(str(zn[k])), json.loads(str(zr[k]))
            for f in v._TIMING[k]:
                jn.pop(f, None)
                jr.pop(f, None)
            ok = json.dumps(jn, sort_keys=True) == json.dumps(jr, sort_keys=True)
        else:
            ok = v._arr_eq(zn[k], zr[k])
        if not ok:
            bad.append(k)
    return dict(pass_=not bad, compared=len(kr - mk), unequal=bad, exempt=sorted(mk), timing_excluded={k: list(x) for k, x in v._TIMING.items()})


def _id_checkpoints_same(dn, dr):
    """§9-4: exactly the same checkpoint set on both sides (W'' and W' both carry M39's terminal one), each equal in content."""
    import w4b1dd_diag as dd
    nn, nr = v._ck_names(dn), v._ck_names(dr)
    bad = [f for f in sorted(set(nn) & set(nr))
           if not s._deep_eq(dd.load_ck(os.path.join(dn, "checkpoints", f)), dd.load_ck(os.path.join(dr, "checkpoints", f)))]
    return dict(pass_=bool(nr and nn == nr and not bad), compared=len(nr), only_new=sorted(set(nn) - set(nr)), only_ref=sorted(set(nr) - set(nn)),
                unequal=bad[:20])


def same_identity(dn, dr):
    """§3.2 as amended §9-4: every iterate record and iterates.json's header (W4b-2v's), coupled.npz with M40's exact exemption, the
    equal checkpoint sets, every native evaluation's deck and press.00001 (W4b-2v's). iterates.jsonl is not compared: its header carries
    the caller's log header, which differs by design."""
    g = dict(records=v._id_records(dn, dr), series=_id_series_same(dn, dr), checkpoints=_id_checkpoints_same(dn, dr), natives=v._id_natives(dn, dr))
    g["pass_"] = bool(all(x["pass_"] for x in g.values()))
    return g


# ==== §9-3 M40's reconciliation and summary (pure) =====================================================================================
def _fields(names):
    names = [str(x) for x in names]
    return ({nm.split(":", 1)[1]: i for i, nm in enumerate(names) if nm.startswith("march:")},
            [nm.split(":", 1)[1] for nm in names if nm.startswith("other:")])


def m40_reconcile(booked, names, sids, cks, dts, tol_h=TOL_H):
    """Every accepted chunk k, segment j and model: booked n_acc and n_fail = the checkpoint differences c_{k+1} - c_k, dt_out = c_{k+1}'s
    carried dt, |h_sum - dt_k| <= tol_h. cks = the n + 1 states (the chunk starts and the end), each with `subs` and `dry` by sid."""
    F, _o = _fields(names)
    booked = np.asarray(booked, float)
    n = int(booked.shape[0])
    if len(cks) != n + 1 or len(dts) < n:
        return dict(pass_=False, checked=0, bad=[], why=f"{len(cks)} states for {n} chunks")
    bad, checked = [], 0
    for k in range(n):
        for j, sid in enumerate(sids):
            for mi, part, lab in ((0, "subs", "wet"), (1, "dry", "dry")):
                a, b = (cks[k].get(part) or {}).get(sid), (cks[k + 1].get(part) or {}).get(sid)
                row = booked[k, j, mi]
                if a is None or b is None:
                    if np.isfinite(row[F["n_acc"]]):
                        bad.append([k, j, lab, "present", float(row[F["n_acc"]]), None])
                    continue
                checked += 1
                if not np.isfinite(row[F["n_acc"]]):
                    bad.append([k, j, lab, "missing", None, None])
                    continue
                for f, want in (("n_acc", int(b["n_steps"]) - int(a["n_steps"])), ("n_fail", int(b["n_fail"]) - int(a["n_fail"])), ("dt_out", float(b["dt"]))):
                    if float(row[F[f]]) != float(want):
                        bad.append([k, j, lab, f, float(row[F[f]]), want])
                if not abs(float(row[F["h_sum"]]) - float(dts[k])) <= tol_h:
                    bad.append([k, j, lab, "h_sum", float(row[F["h_sum"]]), float(dts[k])])
    return dict(pass_=bool(checked and not bad), checked=checked, bad=bad[:50], n_bad=len(bad))


def m40_summary(booked, proposal, other, names):
    """Per model (wet, dry): the booked roles, the steps, the cap's activity on the contact march (the booked march when it is one,
    else the proposal: P5's reading, §9-7), the replays' subdivisions; the other marches' totals by role. `restored_contact`: the
    entries whose booked march is a contact march and whose proposal is finite -- a model the correction restored and re-advanced
    under its own contact wall (the dry models; Codex's landed review §2)."""
    F, onames = _fields(names)
    b, p, o = np.asarray(booked, float), np.asarray(proposal, float), np.asarray(other, float)
    st = lambda a: (dict(min=float(np.min(a)), median=float(np.median(a)), max=float(np.max(a))) if np.size(a) else None)
    out = {}
    for mi, lab in ((0, "wet"), (1, "dry")):
        bb, pp = b[:, :, mi, :], p[:, :, mi, :]
        have = np.isfinite(bb[..., F["n_acc"]])
        role = bb[..., F["role"]]
        is_c = have & (role == 0)
        use_p = have & ~is_c & np.isfinite(pp[..., F["n_acc"]])
        ncap = np.where(is_c, bb[..., F["n_cap"]], np.where(use_p, pp[..., F["n_cap"]], np.nan))
        out[lab] = dict(segment_chunks=int(have.sum()), roles=dict(Counter(M40_ROLES[int(x)] for x in role[have])),
                        n_acc=int(np.nansum(bb[..., F["n_acc"]])), n_fail=int(np.nansum(bb[..., F["n_fail"]])), n_trunc=int(np.nansum(bb[..., F["n_trunc"]])),
                        n_sub=int(np.nansum(bb[..., F["n_sub"]])), cap_bound=int(np.sum(np.nan_to_num(ncap, nan=0.0) >= 1.0)),
                        contact_read=dict(booked=int(is_c.sum()), proposal=int(use_p.sum()), missing=int((have & ~is_c & ~use_p).sum())),
                        restored_contact=int((is_c & np.isfinite(pp[..., F["n_acc"]])).sum()),
                        steps_per_march=st(bb[..., F["n_acc"]][have]), h_min=(float(np.nanmin(bb[..., F["h_min"]])) if have.any() else None),
                        h_max=(float(np.nanmax(bb[..., F["h_max"]])) if have.any() else None))
    out["other"] = {nm: float(o[:, i].sum()) for i, nm in enumerate(onames)} if o.size else {nm: 0.0 for nm in onames}
    return out


def _ck_states(wd):
    """The checkpoints' sub-model counters only (c0001.., in order): [{subs: {sid: {n_steps, n_fail, dt}}, dry: {...}}]."""
    import w4b1dd_diag as dd
    out = []
    for f in v._ck_names(wd):
        ck = dd.load_ck(os.path.join(wd, "checkpoints", f))
        out.append({part: {sid: dict(n_steps=x["n_steps"], n_fail=x["n_fail"], dt=x["dt"]) for sid, x in (ck.get(part) or {}).items()}
                    for part in ("subs", "dry")})
    return out


def m40_of(wd, ref_wd=None):
    """An archive's M40 record: the summary and the reconciliation with its own checkpoints (and with `ref_wd`'s, W'' against W')."""
    z = np.load(os.path.join(wd, "coupled.npz"), allow_pickle=True)
    if not set(M40_KEYS) <= set(z.files):
        return dict(present=False)
    names = list(z["m40_names"])
    sids = n2._records(wd)["sids"]
    dts = list(np.diff(np.asarray(z["times"], float)))
    out = dict(present=True, summary=m40_summary(z["m40_booked"], z["m40_proposal"], z["m40_other"], names),
               reconcile=m40_reconcile(z["m40_booked"], names, sids, _ck_states(wd), dts))
    if ref_wd is not None:
        out["reconcile_ref"] = m40_reconcile(z["m40_booked"], names, sids, _ck_states(ref_wd), dts)
    return out


def m40_check(m, expected, key="reconcile"):
    """§9-3 as a check: M40 present and its reconciliation (`key`) passing on exactly the expected entries (every accepted chunk x
    every segment x {wet, dry})."""
    m = m or {}
    rc = m.get(key) or {}
    present = bool(m.get("present"))
    return dict(pass_=bool(present and rc.get("pass_") is True and rc.get("checked") == expected), present=present, checked=rc.get("checked"),
                expected=expected, n_bad=rc.get("n_bad"))


def wpp_gate(X):
    """§3.2 as amended §9-3 and §9-4 (Codex's landed review §1): W'''s complete gate -- the identity, M40 present, and M40 reconciled with
    W'''s own checkpoints and with W''s on all 3,040 entries. The launches, E and P2 read this, and nothing else."""
    X = X or {}
    m, exp = X.get("M40") or {}, M40_PER_CHUNK * q.N_K
    g = dict(identity=bool((X.get("identity") or {}).get("pass_")), m40_present=bool(m.get("present")),
             reconcile=m40_check(m, exp), reconcile_ref=m40_check(m, exp, "reconcile_ref"))
    g["pass_"] = bool(g["identity"] and g["m40_present"] and g["reconcile"]["pass_"] and g["reconcile_ref"]["pass_"])
    return g


# ==== §3.4 the per-arm items (pure) ======================================================================================================
def arm_items(base_obs, arm_obs, arm, taus, reads_arm, closure, endpoints=ENDPOINTS):
    """W4b-2v's items_of for one arm against its own base: e = |arm - base| where the arm is read (reads_arm[se] None), b = tau / 9, the
    base's closure term c, W4b-2v's categorize. The field W is the base's value."""
    items = []
    for e_ in endpoints:
        se = str(e_)
        if se not in base_obs:
            continue
        for qid, level, _kind, _ck, comparable in q.OBS:
            for j in (range(v.NROW) if level == "row" else [None]):
                tau_ = (taus.get((qid, level, j, se)) or {}).get("tau")
                vW = q._val(base_obs[se], qid, level, j)
                why = (reads_arm or {}).get(se, "not run")
                ox = (arm_obs or {}).get(se)
                v_ = None if (why is not None or ox is None) else q._val(ox, qid, level, j)
                if why is None and (v_ is None or vW is None):
                    why = "no value"
                con = {arm: dict(e=(None if why is not None else abs(float(v_) - float(vW))), why=why)}
                c_ = closure.get((qid, level, j, se))
                b = None if tau_ is None else tau_ / 9.0
                items.append(dict(id=qid, level=level, row=j, e=se, tau=tau_, b=b, comparable=comparable, W=vW, values={arm: v_}, contrib=con, c=c_,
                                  named=v.named(qid, se), **v.categorize(con, c_, tau_, comparable, b)))
    return items


# ==== §3.5 as amended §9-5: the attribution (pure; descriptive, gating nothing) ===========================================================
def _q(xs):
    xs = [x for x in xs if x is not None]
    if not xs:
        return dict(median=None, q25=None, q75=None, n=0)
    return dict(median=float(np.median(xs)), q25=float(np.percentile(xs, 25)), q75=float(np.percentile(xs, 75)), n=len(xs))


def attribution(ex, obs, reads, arms=("R", "N", "Q")):
    """On W4b-2v's S1 exceptions `ex` (its E items): d_S = S1 - W' (signed), d_a = a - W' and s_a = d_a / d_S per arm (signed, unclipped),
    rho = 1 - s_R - s_N (as registered) and rho3 = rho - s_Q. obs[a][(id, level, row, e)] = the arm's value; reads[a][e] None where read.
    An unread entry carries its cause and leaves the medians; the coverage is reported; rows and aggregates apart."""
    rows = []
    for x in ex:
        key = (x["id"], x["level"], x["row"], x["e"])
        dS = float(x["values"]["S1"]) - float(x["W"])
        y = dict(id=x["id"], level=x["level"], row=x["row"], e=x["e"], b=x.get("b"), tau=x.get("tau"), d_S=dS, why={})
        for a in arms:
            why = (reads.get(a) or {}).get(x["e"], "not run")
            val = (obs.get(a) or {}).get(key)
            if why is None and val is None:
                why = "no value"
            if why is not None:
                y[f"d_{a}"], y[f"s_{a}"] = None, None
                y["why"][a] = why
            else:
                d = float(val) - float(x["W"])
                y[f"d_{a}"], y[f"s_{a}"] = d, d / dS
        y["rho"] = None if (y.get("s_R") is None or y.get("s_N") is None) else 1.0 - y["s_R"] - y["s_N"]
        y["rho3"] = None if (y["rho"] is None or y.get("s_Q") is None) else y["rho"] - y["s_Q"]
        rows.append(y)
    n = len(rows)
    cov = dict(n=n, complete_rho=sum(1 for y in rows if y["rho"] is not None), complete_rho3=sum(1 for y in rows if y["rho3"] is not None))
    cov["partial"] = bool(cov["complete_rho"] < n or cov["complete_rho3"] < n)
    keys = ("rho", "rho3") + tuple(f"s_{a}" for a in arms)
    med = {k: _q([y[k] for y in rows])["median"] for k in keys}
    iqr = {k: _q([y[k] for y in rows]) for k in keys}
    by = {}
    for y in rows:
        g = f"{'row' if y['level'] == 'row' else 'total'}|{y['id']}|{y['e']}"
        by.setdefault(g, []).append(y)
    by = {g: dict(n=len(ys), **{k: _q([y[k] for y in ys]) for k in keys}) for g, ys in sorted(by.items())}
    return dict(items=rows, coverage=cov, median=med, iqr=iqr, by=by, note="descriptive, not causal (§9-5); gating nothing")


def additive_surrogate(items, arms=("R", "N", "Q")):
    """Codex's landed review §8 (a review diagnostic, gating nothing): on the items that every arm reads and that are comparable, the sum
    of the separate signed responses d_a = a - W' and the sum of their magnitudes, against tau and b = tau / 9. Neither predicts a
    combined arm; they show what separate passes do not bound."""
    by = {}
    for a in arms:
        for x in items.get(a) or []:
            by.setdefault((x["id"], x["level"], x["row"], x["e"]), {})[a] = x
    rows, left = [], 0
    for key, xs in by.items():
        if not (len(xs) == len(arms) and all(y["comparable"] and y["tau"] and y["W"] is not None and y["values"].get(a) is not None
                                             for a, y in xs.items())):
            left += 1
            continue
        tau = float(xs[arms[0]]["tau"])
        d = {a: float(xs[a]["values"][a]) - float(xs[a]["W"]) for a in arms}
        rows.append(dict(id=key[0], level=key[1], row=key[2], e=key[3], tau=tau, d=d, signed_tau=sum(d.values()) / tau,
                         abs_tau=sum(abs(z) for z in d.values()) / tau))
    if not rows:
        return dict(n=0, left_out=left)
    ts = max(rows, key=lambda y: abs(y["signed_tau"]))
    ta = max(rows, key=lambda y: y["abs_tau"])
    return dict(n=len(rows), left_out=left, max_signed_tau=abs(ts["signed_tau"]), at_signed=ts, max_abs_tau=ta["abs_tau"], at_abs=ta,
                n_signed_over_b=sum(1 for y in rows if abs(y["signed_tau"]) > 1.0 / 9.0), n_abs_over_b=sum(1 for y in rows if y["abs_tau"] > 1.0 / 9.0),
                note="a review diagnostic: not a prediction of a combined arm, not a decomposition")


# ==== §9-2 the rung rule (every arm) ===================================================================================================
def rung2_of(X):
    """The accepted rung-2 chunks of an arm's stage record (W4b-2v's rung reader on coupled.npz's `attempts`: booked chunks only)."""
    return [int(k) for k in ((X.get("rungs") or {}).get("rung2_chunks") or [])]


@contextlib.contextmanager
def _as_v(out, arm):
    """W4b-2v's arm_acceptance on a W4b-2i arm: its stage JSON and meter looked up under W4b-2i's names (the reader unchanged)."""
    had, prev = arm in v.STAGE_JSON, v.STAGE_JSON.get(arm)
    meter_of = v._meter_of
    v.STAGE_JSON[arm] = STAGE_JSON[arm]
    v._meter_of = lambda o, a: (fl._load_json(o, _m_key(a)), os.path.join(o, f"M_{a}_meter.npz"))
    try:
        yield
    finally:
        v._meter_of = meter_of
        if had:
            v.STAGE_JSON[arm] = prev
        else:
            v.STAGE_JSON.pop(arm, None)


def arm_acceptance(out, arm, taus, Cn, t62):
    """W4b-2v's arm_acceptance (A1-A10, the read rule, the OBS values) on a W4b-2i arm, then the rung rule of §9-2 for every arm: the
    read conditions recomputed with the arm's accepted rung-2 chunks; the arm's own M40 reconciliation reported in its A record (§9-3)."""
    with _as_v(out, arm):
        x = v.arm_acceptance(out, arm, taus, Cn, t62)
    X = _need(out, STAGE_JSON[arm])
    rung2 = rung2_of(X)
    if x.get("times") is not None:
        z = np.load(os.path.join(out, arm, "coupled.npz"), allow_pickle=True)
        info = v.arm_info(x["times"], np.asarray(z["fb_flag"], bool), rung2, X.get("stopped"), X.get("infeasible"), x["accepted"])
        x.update(info=info, reads={str(e): v.read_status(info, e) for e in ENDPOINTS}, rung2_chunks=rung2)
    if x.get("A") is not None:                                     # §9-3: in every arm's A record; reported, not an acceptance condition
        x["A"]["M40"] = dict(m40_check(X.get("M40"), M40_PER_CHUNK * int(X.get("chunks") or 0)), gates=False)
    return x


# ==== the stages =========================================================================================================================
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


def power():
    """`pmset -g batt` at this moment (§9-7): the source and the text."""
    try:
        txt = subprocess.run(["pmset", "-g", "batt"], capture_output=True, text=True, timeout=20).stdout
    except Exception as err:                                       # noqa: BLE001 -- recorded, not hidden
        txt = f"pmset failed: {err!r}"
    src = "AC" if "AC Power" in txt else ("battery" if "Battery Power" in txt else "unknown")
    return dict(source=src, text=txt.strip(), at=time.strftime("%Y-%m-%dT%H:%M:%S"))


def _power_gate(deviation, log):
    p = power()
    log(f"  power: {p['source']} ({p['text'].splitlines()[-1].strip() if p['text'] else ''})")
    if p["source"] != "AC" and not deviation:
        raise SystemExit("not on AC power: a launch on battery needs a prereg §8 deviation first (--battery-deviation, §9-7)")
    return dict(p, deviation=deviation)


def _b_passed(out):
    B = fl._load_json(out, STAGE_JSON["B"])
    if B is None or not B.get("all_pass"):
        raise SystemExit("B has not passed: nothing runs (prereg §1)")
    return B


def _wpp_passed(out):
    X = _need(out, STAGE_JSON["Wpp"], "W'' has not run")
    if not wpp_gate(X)["pass_"]:
        raise SystemExit("W'' failed its gate (§3.2 as amended §9-3, §9-4: the identity and M40's reconciliations): nothing else runs or is "
                         "read (prereg §1)")
    return X


# ---- B ------------------------------------------------------------------------------------------------------------------------------------
def stage_B(out, log=print, deviation=None):
    """§2.5: tests/test_w4b2i.py, the network suite and the cases suite (M40, M41' and M42 change shared code)."""
    import concurrent.futures as cf
    import xml.etree.ElementTree as ET
    _refuse(out, STAGE_JSON["B"])
    os.makedirs(out, exist_ok=True)
    pw = _power_gate(deviation, log)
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
        counts = {k: sum(1 for x in cases.values() if x == k) for k in ("passed", "failed", "skipped")}
        return key, dict(returncode=p.returncode, counts=counts, failed=[k for k, x in cases.items() if x == "failed"],
                         tail=p.stdout.splitlines()[-3:], cases=(cases if key == "U" else None), wall_s=time.perf_counter() - t0)

    jobs = (("U", net_dir, ["tests/test_w4b2i.py"]), ("network", net_dir, ["tests"]), ("cases", HERE, ["."]))
    with cf.ThreadPoolExecutor(max_workers=3) as ex:
        res = dict(f.result() for f in [ex.submit(suite, *jb) for jb in jobs])
    for k, x in res.items():
        log(f"  B {k}: {x['counts']}; rc {x['returncode']}; {x['wall_s']:.0f} s")
    u = res["U"]
    rec = dict(prereg=PREREG, power=pw, power_end=power(), wall_s=time.perf_counter() - t0, results=res,
               u_pass=bool(u["returncode"] == 0 and u["counts"]["failed"] == 0 and u["counts"]["skipped"] == 0 and u["cases"]),
               all_pass=bool(all(x["returncode"] == 0 for x in res.values()) and u["counts"]["skipped"] == 0))
    _save(out, STAGE_JSON["B"], rec)
    log(f"  B: U pass {rec['u_pass']}; all pass {rec['all_pass']}; {rec['wall_s']:.0f} s")
    if not rec["all_pass"]:
        raise SystemExit("B failed: nothing runs (prereg §1)")


# ---- the runs ----------------------------------------------------------------------------------------------------------------------------
def _arm_record(arm):
    """The arm's run record before the run: its base's (W4b-2v _arm_record) with the arm's tag, its one change, its cap and M40 on."""
    rec = v._arm_record(BASE_OF[arm])
    rec.update(prereg=PREREG, tag=arm, arm=arm, change=CHANGE[arm], cap_min=CAP_MIN[arm], final_checkpoint=True, substep_record=True,
               base=dict(prereg=v.PREREG, run=BASE_OF[arm]), host_max_step_frac=(N_FRAC if arm == "N" else None),
               network_substeps=(Q_SUBSTEPS if arm == "Q" else (20 if arm == "Wpp" else None)),
               submodel_dt_frac=(R_FRAC if arm == "R" else None))
    if arm == "H2":
        rec["host_tol_factor"] = H2_FACTOR
    return rec


def _arm_run(out, arm, log=print):
    """§2.3: exactly W4b-2v's _arm_run for the arm's base, with M40 on, the arm's wall cap and its one change."""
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
    if rec["submodel_dt_frac"] is not None:
        kw["submodel_dt_frac"] = rec["submodel_dt_frac"]
    t0 = time.perf_counter()
    try:
        cpl, _res, _host = w.run_coupled(cfg, win["kind"], S_eff, wd, log=log, ic=("const", psi), rain_schedule=c.SCHEDULE, extra_switches=c.EXTRA,
                                         t_end=T_B, schedule=rec["schedule"], host_tol_factor=rec["host_tol_factor"], archive_iterates=True,
                                         incremental=True, checkpoints=True, stop_flagged=q.STOP_FLAGGED, wall_cap_s=rec["cap_min"] * 60.0,
                                         water_limited=True, correction_wall="capped", wet_gain_diag=True,
                                         log_header=dict(prereg=PREREG, arm=arm, window="fo", contact_override=v.RULE, change=CHANGE[arm]),
                                         contact_override=v.RULE, final_checkpoint=True, substep_record=True,
                                         host_max_step_frac=rec["host_max_step_frac"], network_substeps=rec["network_substeps"], **kw)
        rec["infeasible"] = None
    except RuntimeError as err:
        cpl, rec["infeasible"] = None, f"stalled: {err}"
    except SystemExit as err:
        cpl, rec["infeasible"] = None, f"ParFlow aborted (pftools sys.exit {err.code})"
    rec["wall_s"] = time.perf_counter() - t0
    rec["native"] = n2.native_totals(wd)
    if cpl is not None:
        rec.update(stopped=cpl.get("stopped"), t_end_coupler=cpl["t_end_coupler"], t_end_host=cpl["t_end_host"],
                   coupled={k: x for k, x in cpl.items() if not isinstance(x, (list, dict))})
    return rec, wd


def _finish(rec, wd, log=print, ref_wd=None):
    """W4b-2v's _finish (readings, rungs, native failures, costs), then M40, the accepted steps and the dump retries (§9-2)."""
    v._finish(rec, wd, log)
    if os.path.exists(os.path.join(wd, "coupled.npz")):
        z, rows = q._ledger_rows(wd)
        rec["M40"] = m40_of(wd, ref_wd=ref_wd)
        rec["accepted_steps"] = v.accepted_steps(rows)
        rec["dump_retries"] = dict(accepted=[x["name"] for x in rows if "d" in x["name"].split("a")[-1]],
                                   all=int(len(json.loads(str(z["dump_near_misses"]))) if "dump_near_misses" in z.files else -1))
        rec["carries"] = [float(pf_logs.last_dt(os.path.join(wd, f"{x['name']}.out.log"), default=float("nan"))) for x in rows]
        if rec["arm"] == "N":
            tabs = clock([float(x["dt"]) for x in rows], max_step_frac=N_FRAC)
            rec["clock"] = dict(steps=int(sum(clock_steps(tabs))), per_chunk=clock_steps(tabs), vs_logs=clock_vs_logs(tabs, wd, rows))
        m = rec["M40"]
        log(f"  {rec['arm']}: M40 reconcile {(m.get('reconcile') or {}).get('pass_')} ({(m.get('reconcile') or {}).get('checked')}); accepted steps "
            f"{rec['accepted_steps']['steps']}; accepted dump retries {len(rec['dump_retries']['accepted'])}"
            + (f"; clock {rec['clock']['steps']} steps, logs equal {rec['clock']['vs_logs']['equal']} / {rec['clock']['vs_logs']['chunks']}" if "clock" in rec else ""))


def stage_Wpp(out, log=print, deviation=None):
    """§3.2 as amended §9-4: W'' = W' with M40 on, M41' None and M42 20 explicitly; bit-identical to W4b-2v's W' apart from M40's four
    keys; its M40 record reconciled with its checkpoints and W''s."""
    _refuse(out, STAGE_JSON["Wpp"])
    _b_passed(out)
    pw = _power_gate(deviation, log)
    ref = os.path.join(SRC_V, "Wp")
    Wp = json.load(open(os.path.join(SRC_V, "W4b2v_Wp.json")))
    rec, wd = _arm_run(out, "Wpp", log)
    rec["power"], rec["power_end"] = pw, power()
    _finish(rec, wd, log, ref_wd=ref)
    rec["WC_post"] = s.wc_gate(rec, Wp, post=True)
    if os.path.exists(os.path.join(wd, "coupled.npz")):
        rec["identity"] = same_identity(wd, ref)
        rec["M38"] = v._m38(wd)
    else:
        rec["identity"] = dict(pass_=False, why="no coupled.npz")
    _save(out, STAGE_JSON["Wpp"], rec)
    g = rec["identity"]
    log(f"  W'' identity {g['pass_']}: " + "; ".join(f"{k} {x['pass_']}" for k, x in g.items() if isinstance(x, dict))
        + f"; M38 {rec.get('M38')}; WC {rec['WC_post']['fields_unequal']} {rec['WC_post']['header_unequal']}")


def stage_arm(out, arm, log=print, deviation=None):
    """§2.3: R, N, Q or H2, after W'' passes."""
    _refuse(out, STAGE_JSON[arm])
    _b_passed(out)
    _wpp_passed(out)
    pw = _power_gate(deviation, log)
    rec, wd = _arm_run(out, arm, log)
    rec["power"], rec["power_end"] = pw, power()
    _finish(rec, wd, log)
    _save(out, STAGE_JSON[arm], rec)


# ---- M ------------------------------------------------------------------------------------------------------------------------------------
def stage_M(out, arm, log=print, deviation=None):
    """§2.4: H1's construction on the arm's accepted chunks to the last endpoint it reached (W4b-2v's stage_M under W4b-2i's names)."""
    key = _m_key(arm)
    _refuse(out, key)
    _b_passed(out)
    if arm not in RUN_ARMS:
        raise SystemExit("W'' is not metered: W' (W4b-2s's M_W) serves (§2.4)")
    X = _need(out, STAGE_JSON[arm], f"{arm} has not run")
    rec = dict(prereg=PREREG, arm=arm, power=_power_gate(deviation, log))   # the meter launches native replays (Codex's landed review §7)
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
               wall_s=time.perf_counter() - t0, cost_limited=bool(time.perf_counter() - t0 > v.CAP_M_MIN * 60.0))
    rec["power_end"] = power()
    _save(out, key, rec)
    log(f"  M {arm}: {n} chunks; {rec['wall_s']:.0f} s; M-I1 {rec['I1']['pass_']}; M-I2 {rec['I2']['pass_']}")


# ---- E ------------------------------------------------------------------------------------------------------------------------------------
def _events_part(arm, x, base, Eq):
    """The arm's events against its base (W4b-2v's events_of, the arm in the 'rep' role) and the paired detection brackets (reported)."""
    br = {"W": base["bracket"], arm: x.get("bracket")}
    ev = v.events_of(br, Eq, {arm: x["reads"].get(str(T_B), "not run")}, base["times"], arms=(arm,))
    paired = []
    for y in ev:
        a = y["arms"].get(arm) or {}
        rd = a.get("reading") or {}
        if rd.get("kind") != "both observed":
            continue
        tb = float(y["base"]["t"])
        ta = tb + float(rd["diff"])
        pb = v.paired_bracket(ta, v.dt_before(x["times"], ta), tb, v.dt_before(base["times"], tb), y.get("b"))
        paired.append(dict(id=y["id"], row=y.get("row"), category=y["category"], t_base=tb, t_arm=ta, diff=float(rd["diff"]), b=y.get("b"), **pb))
    return ev, paired


def stage_E(out, log=print):
    """§3.3 - §3.6 as amended: each arm's acceptance with the rung rule, its items and events against its own base, the package reading,
    the attribution, M40, the step tables, H2's residuals beside S2's."""
    _refuse(out, STAGE_JSON["E"])
    t0 = time.perf_counter()
    Wpp = _need(out, STAGE_JSON["Wpp"], "W'' has not run")
    gate = wpp_gate(Wpp)
    if not gate["pass_"]:
        _save(out, STAGE_JSON["E"], dict(prereg=PREREG, gate=gate, package=dict(reading="not readable (W'' gate)"),
                                         not_read="W'' failed its gate (§3.2 as amended §9-3, §9-4)"))
        log("  E: not readable (W'' gate)")
        return
    for k in RUN_ARMS:
        X = _need(out, STAGE_JSON[k], f"{k} has not run")
        if X.get("reached") and fl._load_json(out, _m_key(k)) is None:
            raise SystemExit(f"{k} reached an endpoint but its meter has not run")
    Eq = json.load(open(os.path.join(s.SRC_Q, "W4b2q_E.json")))
    taus, Cn = s._tau_index(Eq), r.rep_coefficient()
    t62 = v._t62()
    bases = {b: v.arm_acceptance(SRC_V, b, taus, Cn, t62) for b in ("Wp", "S2")}
    R = {k: arm_acceptance(out, k, taus, Cn, t62) for k in RUN_ARMS}
    parts, items_all, events_all, paired_all, named_all = {}, {}, {}, {}, {}
    for k in RUN_ARMS:
        base = bases[BASE_OF[k]]
        clo = v._baseline_closure(base, taus, Cn)
        items = arm_items(base["obs"], R[k]["obs"], k, taus, R[k]["reads"], clo)
        ev, paired = _events_part(k, R[k], base, Eq)
        pk = v.package_reading(items, ev, identity=True)
        unresolved = [y for y in paired if y["reading"] == "unresolved"]
        pk["timing_unresolved"] = len(unresolved)
        parts[k] = pk
        items_all[k], events_all[k], paired_all[k] = items, ev, paired
        named_all[k] = [y for y in items if y["named"]]
    # the attribution on W4b-2v's 616 S1 exceptions (§3.5, §9-5)
    Ev = json.load(open(os.path.join(SRC_V, "W4b2v_E.json")))
    ex = [x for x in Ev["items"] if x["comparable"] and x["tau"] is not None and x["contrib"]["S1"]["why"] is None
          and x["contrib"]["S1"]["e"] is not None and x["contrib"]["S1"]["e"] > x["b"]]
    obs_a = {}
    for k in ("R", "N", "Q"):
        obs_a[k] = {(x["id"], x["level"], x["row"], x["e"]): (q._val(R[k]["obs"][x["e"]], x["id"], x["level"], x["row"]) if x["e"] in R[k]["obs"] else None)
                    for x in ex}
    att = attribution(ex, obs_a, {k: R[k]["reads"] for k in ("R", "N", "Q")})
    # the base's values from W4b-2v's archive against W4b2v_E.json (W' as W; reported)
    refW = {(x["id"], x["level"], x["row"], x["e"]): x["W"] for x in Ev["items"]}
    mism = [x for k_ in ("R",) for x in items_all[k_] if refW.get((x["id"], x["level"], x["row"], x["e"]), s._MISSING) != x["W"]]
    # H2's residuals beside S2's (§9-5; reported)
    S2 = json.load(open(os.path.join(SRC_V, "W4b2v_S2.json")))
    H2 = _need(out, STAGE_JSON["H2"])
    resid = dict(S2=dict(resid_ss_to=S2.get("resid_ss_to"), local=(bases["S2"]["A"] or {}).get("A6", {}).get("by_endpoint")),
                 H2=dict(resid_ss_to=H2.get("resid_ss_to"), local=((R["H2"].get("A") or {}).get("A6") or {}).get("by_endpoint")))
    stage = {k: _need(out, STAGE_JSON[k]) for k in ("Wpp",) + RUN_ARMS}
    arms_out = {}
    for k, x in R.items():
        y = v._slim(x)
        y["reads"] = x["reads"]
        arms_out[k] = y
    rec = dict(prereg=PREREG, gate=gate, arms=arms_out, bases={b: dict(acceptance=x["acceptance"], accepted=x["accepted"], reads=x["reads"]) for b, x in bases.items()},
               items=items_all, events=events_all, paired=paired_all, package=dict(identity="passes", parts={k: parts[k]["reading"] for k in RUN_ARMS},
                                                                                   detail=parts),
               named=named_all, attribution=att, baseline_vs_W=dict(compared=len(items_all["R"]), mismatches=len(mism)),
               residuals=resid, M40={k: stage[k].get("M40") for k in stage}, accepted_steps={k: stage[k].get("accepted_steps") for k in stage},
               rungs={k: (stage[k].get("rungs") or {}).get("counts") for k in stage}, dump_retries={k: stage[k].get("dump_retries") for k in stage},
               clock=stage["N"].get("clock"), costs={k: stage[k].get("costs") for k in stage}, wall_s=time.perf_counter() - t0)
    _save(out, STAGE_JSON["E"], rec)
    log("  E: " + "; ".join(f"{k} {parts[k]['reading']} (timing unresolved {parts[k]['timing_unresolved']})" for k in RUN_ARMS)
        + f"; attribution coverage {att['coverage']}, median rho {att['median']['rho']}, rho3 {att['median']['rho3']}; baseline vs W "
        f"{len(mism)} mismatches; " + "; ".join(f"{k} {x['acceptance']} (read rule {x['accepted']})" for k, x in R.items()) + f"; {rec['wall_s']:.0f} s")


# ---- summary ------------------------------------------------------------------------------------------------------------------------------
def score_predictions(B, Wpp, E, N=None):
    """P1-P14 (§3.7 as amended §9-7) from the stage records; a miss stays a miss; P10 is None ('not scoreable') without all 616 items
    complete for R and N; P9 and the original P5's confidence as amended."""
    B, Wpp, E, N = (x or {} for x in (B, Wpp, E, N))
    arms, parts = E.get("arms") or {}, ((E.get("package") or {}).get("parts") or {})

    def clean(arm, rung=False):
        x = arms.get(arm) or {}
        return bool(x.get("ran") and x.get("acceptance") == "accepted" and x.get("reached_t_b") and x.get("flagged") == []
                    and (not rung or x.get("rung2_chunks") == []))
    acc = [k for k in RUN_ARMS if (arms.get(k) or {}).get("ran") and (arms.get(k) or {}).get("accepted")]
    full = lambda pair: bool(pair and pair[1] > 0 and pair[0] == pair[1])
    m38 = Wpp.get("M38") or {}
    w40 = (((Wpp.get("M40") or {}).get("summary") or {}).get("wet") or {})
    att = E.get("attribution") or {}
    cov = att.get("coverage") or {}
    p10 = None if not (cov.get("n") and cov.get("complete_rho") == cov.get("n") == 616) else bool(att["median"]["rho"] >= 0.5)
    ck = (N.get("clock") or {}).get("vs_logs") or {}
    P = dict(
        P1=("B passes on its first reading", bool(B.get("all_pass"))),
        P2=("W'' passes §3.2 (as amended §9-3, §9-4: the identity and M40's reconciliations), and M38 on W'' covers chunks 0-79 within 1e-12 m^3",
            bool(wpp_gate(Wpp)["pass_"] and m38.get("chunks") == q.N_K and m38.get("max_abs") is not None and m38["max_abs"] <= v.TOL_ID)),
        P3=("R and N each reach t_b, accepted, with no flag", clean("R") and clean("N")),
        P4=("H2 reaches t_b, accepted, with no flag and no rung-2 chunk", clean("H2", rung=True)),
        P5=("W'''s M40 record shows the cap binding on at least one sub-step in more than half of the 1,520 wet segment-chunks (the contact march)",
            bool(w40.get("segment_chunks") == 1520 and w40.get("cap_bound", 0) > 760)),
        P6=("R reads 'within budget'", parts.get("R") == "within budget"),
        P7=("N reads 'within budget'", parts.get("N") == "within budget"),
        P8=("H2 reads 'within budget'", parts.get("H2") == "within budget"),
        P9=("N's accepted host step tables equal the failure-free clock's on every chunk (673 steps)",
            bool(ck.get("all_equal") and ck.get("chunks") == q.N_K and (N.get("clock") or {}).get("steps") == 673)),
        P10=("on the 616 S1 exceptions, the median remainder share rho is >= 0.5", p10),
        P11=("on every accepted arm of R, N, Q, H2: Ed exactly 0, F_dry nonzero on the open side of every closure and reopening, at least one of each",
             bool(acc) and all(arms[k].get("Ed_zero") and full(arms[k].get("far_closures")) and full(arms[k].get("far_reopenings")) for k in acc)),
        P12=("on every accepted arm of R, N, Q, H2 (a nonempty set), the subsurface intake stays below 1 L at every metered endpoint",
             bool(acc) and all(arms[k].get("intake") and all(x < P12_MAX for x in arms[k]["intake"].values()) for k in acc)),
        P13=("Q reaches t_b, accepted, with no flag and no rung-2 run", clean("Q", rung=True)),
        P14=("Q reads 'within budget'", parts.get("Q") == "within budget"))
    return {k: dict(claim=cl, hit=(None if h is None else bool(h))) for k, (cl, h) in P.items()}


def stage_summary(out, log=print):
    _refuse(out, STAGE_JSON["summary"])
    B, Wpp, E, N = (fl._load_json(out, STAGE_JSON[k]) for k in ("B", "Wpp", "E", "N"))
    P = score_predictions(B, Wpp, E, N)
    order = lambda ks: sorted(ks, key=lambda k: int(k[1:]))
    rec = dict(prereg=PREREG, predictions=P, hits=order(k for k, x in P.items() if x["hit"] is True),
               misses=order(k for k, x in P.items() if x["hit"] is False), not_scoreable=order(k for k, x in P.items() if x["hit"] is None),
               package=((E or {}).get("package") or {}))
    _save(out, STAGE_JSON["summary"], rec)
    log(f"  summary: {rec['package'].get('parts') or rec['package'].get('reading')}; hits {rec['hits']}; misses {rec['misses']}; "
        f"not scoreable {rec['not_scoreable']}")


# ---- review -------------------------------------------------------------------------------------------------------------------------------
def stage_review(out, log=print):
    """Codex's landed review (validation/sanity/W4b-2i_critical_review__2026-10-30.md): archive only, post hoc, gating nothing. W'''s
    complete gate and the predictions re-read with it; each arm's M40 reconciliation as its A record carries it; the restored contact
    models; the landed n_cap_att's meaning; each arm's slack to b; the additive surrogate of R, N and Q; the unresolved timing items."""
    key = "W4b2i_review"
    _refuse(out, key)
    t0 = time.perf_counter()
    stage = {k: _need(out, STAGE_JSON[k]) for k in ("Wpp",) + RUN_ARMS}
    B, E, G = (_need(out, STAGE_JSON[k]) for k in ("B", "E", "summary"))
    gate = wpp_gate(stage["Wpp"])
    P = score_predictions(B, stage["Wpp"], E, stage["N"])
    arms_m40 = {k: m40_check(stage[k].get("M40"), M40_PER_CHUNK * int(stage[k].get("chunks") or 0)) for k in RUN_ARMS}
    restored = {}
    for k in ("Wpp",) + RUN_ARMS:
        z = np.load(os.path.join(out, k, "coupled.npz"), allow_pickle=True)
        sm = m40_summary(z["m40_booked"], z["m40_proposal"], z["m40_other"], list(z["m40_names"]))
        restored[k] = dict(wet=sm["wet"]["restored_contact"], dry=sm["dry"]["restored_contact"])
    slack = {}
    for k in RUN_ARMS:
        r_ = [(x["contrib"][k]["e"] / x["b"], x) for x in E["items"][k] if x["comparable"] and x["b"] and x["contrib"][k]["e"] is not None]
        top, x = max(r_, key=lambda y: y[0])
        slack[k] = dict(max_e_over_b=top, slack_b=1.0 - top, at=dict(id=x["id"], level=x["level"], row=x["row"], e=x["e"]), n=len(r_))
    sur = additive_surrogate({k: E["items"][k] for k in ("R", "N", "Q")})
    unresolved = {k: [dict(id=y["id"], row=y.get("row"), category=y["category"]) for y in E["paired"][k] if y["reading"] == "unresolved"]
                  for k in RUN_ARMS}
    rec = dict(prereg=PREREG, review="validation/sanity/W4b-2i_critical_review__2026-10-30.md",
               note="archive only, post hoc, gating nothing; the landed JSONs unchanged", wpp_gate=gate,
               predictions=dict(landed={k: x["hit"] for k, x in G["predictions"].items()}, with_the_gate={k: x["hit"] for k, x in P.items()}),
               arms_M40=arms_m40, restored_contact=restored,
               n_cap_att_landed="attempted cap-bound steps that were not truncated, failures included (march_fields before the review's fix); "
                                "§9-3's field also counts the truncated ones; the step events are not archived, so it is not recomputed",
               slack=slack, additive_surrogate=sur, timing_unresolved=unresolved, wall_s=time.perf_counter() - t0)
    _save(out, key, rec)
    log(f"  review: W'' gate {gate['pass_']} ({gate['reconcile']['checked']}, {gate['reconcile_ref']['checked']}); predictions equal "
        f"{rec['predictions']['landed'] == rec['predictions']['with_the_gate']}; arms M40 " + ", ".join(f"{k} {x['pass_']}" for k, x in arms_m40.items())
        + f"; restored contact {restored}; slack " + ", ".join(f"{k} {x['slack_b']:.4f} b" for k, x in slack.items())
        + f"; surrogate max signed {sur.get('max_signed_tau')}, max abs {sur.get('max_abs_tau')} tau; unresolved "
        + ", ".join(f"{k} {len(x)}" for k, x in unresolved.items()) + f"; {rec['wall_s']:.0f} s")


STAGES = dict(B=stage_B, Wpp=stage_Wpp, E=stage_E, summary=stage_summary, review=stage_review)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stage", required=True, choices=sorted(list(STAGES) + list(RUN_ARMS) + ["M"]))
    ap.add_argument("--arm", choices=RUN_ARMS, help="M only: the arm to meter")
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--battery-deviation", default=None, help="the prereg §8 deviation that permits a launch on battery (§9-7)")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    tag = args.stage + (f"_{args.arm}" if args.stage == "M" else "")
    log_path = os.path.join(args.out, f"stage_{tag}.log")

    def log(msg):
        print(msg, flush=True)
        with open(log_path, "a") as f:
            f.write(msg + "\n")
    log(f"== W4b-2i stage {tag} {time.strftime('%Y-%m-%dT%H:%M:%S')}")
    if args.stage == "M":
        if not args.arm:
            raise SystemExit("--stage M needs --arm")
        stage_M(args.out, args.arm, log, deviation=args.battery_deviation)
    elif args.stage in RUN_ARMS:
        stage_arm(args.out, args.stage, log, deviation=args.battery_deviation)
    elif args.stage in ("B", "Wpp"):
        STAGES[args.stage](args.out, log, deviation=args.battery_deviation)
    else:
        STAGES[args.stage](args.out, log)


if __name__ == "__main__":
    main()
