#!/usr/bin/env python3
"""W4b-2j (docs/plans/2026-10-30-W4b-2j-joint-inner-arm-prereg.md): the joint inner arm, and event times located inside the chunk.
Every run is W4b-2i's W'' construction (W' with M40 on, M41' None, M42 20 explicitly) with M43 on (the network's within-chunk
storage record):
    W3  W'' + M43: the identity gate against W4b-2i's W'' (exactly M43's three keys exempt), M40 reconciled, M43's checks
    J   W3 with submodel_dt_frac 1/128, host_max_step_frac 1/8 (M41'), network_substeps 40 (M42), together
    J2  W3 with 1/256, 1/16, 80 together -- only on J's trigger (§3.5)

    B        tests/test_w4b2j.py, the network and cases suites                                        -> W4b2j_B.json
    W3       the run, its identity, M40 and M43 (§3.1)                                                  -> W4b2j_W3.json
    W3g      §8-2: W'''s gate re-read with M40's n_cap_att exempt within [0, n_trunc + n_fail]         -> W4b2j_W3_dev2.json
    J, J2    the runs (§2.2); J2 only when W4b2j_EJ.json's trigger fires                                -> W4b2j_<run>.json
    M        --arm J|J2: H1's meter on the run's accepted chunks (§2.3)                                 -> W4b2j_M_<run>.json (+ M_<run>_meter.npz)
    EJ       J against W3: items, closures, located events, the interaction, J2's trigger (§3.2-§3.5)  -> W4b2j_EJ.json
    E        J2 against W3 and 'settled at J' (§3.5), the package reading (§3.6)                       -> W4b2j_E.json
    summary  the predictions (§3.7)                                                                    -> W4b2j_gates.json
    review   Codex's landed review (2026-10-30): archive only, post hoc, gating nothing                -> W4b2j_review.json

W3's gate is `w3_gate`; the launches, the meters, EJ, E and the predictions read it. W4b-2i's and W4b-2v's readers are reused by
import and none of them is changed. J's OBS values are read against W''s archive values (W' = W'' = W3 bit for bit on every series;
W'' and W3 are not metered, W4b-2s's M_W serves). Read only: ~/parflow-runs/w4b2i/ (Wpp/, W4b2i_Wpp.json, W4b2i_E.json),
~/parflow-runs/w4b2v/ (Wp/, its JSONs), W4b-2q's tau and events (through the readers). Every run directory is fresh; a JSON once written
is not rewritten. `pmset -g batt` is read before every launch, the meters and B included; a battery launch needs --battery-deviation.

    PARFLOW_DIR=~/parflow/install caffeinate -s -i .venv/bin/python parflow/cases/w4b2j.py --stage W3 --out ~/parflow-runs/w4b2j
"""
import argparse
import contextlib
import json
import os
import subprocess
import sys
import time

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
import w4b2v as v                                                  # noqa: E402
import w4b2i as i                                                  # noqa: E402
import w4b1f_loam as fl                                            # noqa: E402

PREREG = "docs/plans/2026-10-30-W4b-2j-joint-inner-arm-prereg.md"
OUT = os.path.expanduser("~/parflow-runs/w4b2j")
SRC_I, SRC_V = i.OUT, v.OUT
ENDPOINTS, T_B = v.ENDPOINTS, v.T_B
RUNS = ("W3", "J", "J2")
SETTINGS = dict(J=(1.0 / 128, 1.0 / 8, 40), J2=(1.0 / 256, 1.0 / 16, 80))   # (submodel_dt_frac, host_max_step_frac, network_substeps)
CHANGE = dict(W3="none (W'' + M43)", J="1/128, rnd(chunk/8), 40 network substeps, together", J2="1/256, rnd(chunk/16), 80 network substeps, together")
CAP_MIN = dict(W3=60, J=120, J2=240)
M43_KEYS = ("m43_V", "m43_off", "m43_t")
TOL_T = 1e-12                                                      # §2.1: the last sample's time against the chunk end (d)
RES_FRAC = 0.25                                                    # §3.4: a located pair decides only if its width <= b/4
TRIGGER_FRAC, SETTLED_FRAC, IOTA_FRAC, RATIO_FLOOR = 0.5, 1.0 / 3.0, 1.0 / 3.0, 0.1   # §3.5, §3.3
NAMED_15 = [("E1_depletion", k) for k in range(3)] + [("E2_depletion", k) for k in range(12)]   # F6
STAGE_JSON = dict(B="W4b2j_B", W3="W4b2j_W3", W3g="W4b2j_W3_dev2", J="W4b2j_J", J2="W4b2j_J2", EJ="W4b2j_EJ", E="W4b2j_E",
                  summary="W4b2j_gates")
M40_FREE = ("n_cap_att",)                                          # §8-2: redefined by a3546f7 after W''s archive
M40_ARRAYS = ("m40_booked", "m40_proposal")
W_IN = "within the bracket-based budget"


def _m_key(arm):
    return f"W4b2j_M_{arm}"


# ==== §2.1 M43's checks and the dense series (pure) ====================================================================================
TOL_STEP = 1e-9                                                    # review §5: the substeps' relative evenness


def m43_check(z, substeps):
    """§2.1 on an archive (a mapping with times, V_seg and M43's arrays): per booked chunk the first sample = the booked V at its start
    and the last = at its end, bit for bit; the last time = the chunk end within TOL_T; substeps + 1 samples (+ 2: a truncated last
    substep, reported). Codex's landed review §5: the whole path -- the columns, every sample finite, the times increasing, every step
    but the last equal to chunk / substeps within TOL_STEP, the last in (0, chunk / substeps]."""
    if not all(k in z for k in M43_KEYS):
        return dict(present=False, pass_=False, chunks=0, n_extra=0, bad=["absent"])
    t, Vb = np.asarray(z["times"], float), np.asarray(z["V_seg"], float)
    mt, mV, off = np.asarray(z["m43_t"], float), np.asarray(z["m43_V"], float), np.asarray(z["m43_off"], np.int64)
    n = int(t.size - 1)
    bad, extra = [], []
    if off.size != n + 1 or off[0] != 0 or off[-1] != mt.size or mV.ndim != 2 or mV.shape[0] != mt.size or mV.shape[1] != Vb.shape[1]:
        return dict(present=True, pass_=False, chunks=0, n_extra=0, bad=[f"shape: offsets {off.size} for {n} chunks, V {mV.shape}"])
    for k in range(n):
        s0, e0 = int(off[k]), int(off[k + 1])
        m = e0 - s0
        if m == substeps + 2:
            extra.append(k)
        elif m != substeps + 1:
            bad.append([k, "samples", m])
            continue
        tt, VV = mt[s0:e0], mV[s0:e0]
        if not (np.all(np.isfinite(tt)) and np.all(np.isfinite(VV))):
            bad.append([k, "nonfinite"])
            continue
        if VV[0].tobytes() != Vb[k].tobytes():
            bad.append([k, "first V"])
        if VV[-1].tobytes() != Vb[k + 1].tobytes():
            bad.append([k, "last V"])
        if tt[0] != t[k] or not abs(tt[-1] - t[k + 1]) <= TOL_T:
            bad.append([k, "times", float(tt[0] - t[k]), float(tt[-1] - t[k + 1])])
        st, h = np.diff(tt), (t[k + 1] - t[k]) / substeps
        if np.any(st <= 0.0):
            bad.append([k, "order"])
        elif np.any(np.abs(st[:-1] - h) > TOL_STEP * h) or st[-1] > h * (1.0 + TOL_STEP):
            bad.append([k, "steps", float(np.max(np.abs(st[:-1] - h)) / h) if st.size > 1 else None, float(st[-1] / h)])
    return dict(present=True, pass_=bool(n and not bad), chunks=n, n_extra=len(extra), extra=extra[:20], bad=bad[:50], n_bad=len(bad))


def dense_series(times, off, mt, mV):
    """§3.4: the samples in time order, each chunk's first dropped after the first chunk (it repeats the previous end), each chunk's
    last placed at the chunk end (so t_a and t_b are on the grid)."""
    times, off, mt, mV = np.asarray(times, float), np.asarray(off, np.int64), np.asarray(mt, float), np.asarray(mV, float)
    ts, Vs = [], []
    for k in range(times.size - 1):
        s0, e0 = int(off[k]), int(off[k + 1])
        tt, VV = mt[s0:e0].copy(), mV[s0:e0]
        tt[-1] = times[k + 1]
        if k > 0:
            tt, VV = tt[1:], VV[1:]
        ts.append(tt)
        Vs.append(VV)
    return np.concatenate(ts), np.concatenate(Vs)


def dense_of(wd):
    z = np.load(os.path.join(wd, "coupled.npz"), allow_pickle=True)
    t, V = dense_series(z["times"], z["m43_off"], z["m43_t"], z["m43_V"])
    return dict(t=t, V=V, times=np.asarray(z["times"], float), V_seg=np.asarray(z["V_seg"], float))


def located_bracket(t, V, thr):
    """W4b-2a's bracket on a dense series, or None when the series does not reach t_a and t_b (a stopped run; review §5)."""
    t = np.asarray(t, float)
    if not (np.any(np.abs(t - a.T_A) <= r.EPS_T) and np.any(np.abs(t - a.T_B) <= r.EPS_T)):
        return None
    return a.bracket(t, V, thr)


def transitions(t, V, thr, times, names=("E1", "E2"), eps=r.EPS_T):
    """Review §5: every chunk whose sampled path crosses a threshold more than once -- an excursion inside the chunk, which the
    first-event check (`excursions`) cannot see after the first event. Reported; gating nothing."""
    t, V, times = np.asarray(t, float), np.asarray(V, float), np.asarray(times, float)
    idx = [int(np.flatnonzero(np.abs(t - x) <= eps)[0]) for x in times]
    out = []
    for nm, th in zip(names, thr):
        above = V >= th
        for k in range(times.size - 1):
            seg = above[idx[k]:idx[k + 1] + 1]
            ch = (seg[1:] != seg[:-1]).sum(axis=0)
            for j_ in np.flatnonzero(ch >= 2):
                out.append(dict(threshold=nm, row=int(j_), chunk=k, n=int(ch[j_])))
    return out


def thresholds():
    C = r.rep_coefficient()
    return tuple(a.thr_volume(mm, C["n_f"]) for mm in a.THR_MM)


def excursions(bd, bc, times, eps=r.EPS_T):
    """§3.4: the located FIRST events the chunk ends do not show: a dense first crossing without a chunk-end one, or one before the
    chunk that holds the chunk-end crossing. A later excursion is `transitions`'s (review §5)."""
    times = np.asarray(times, float)
    out = []
    for ev in ("E1", "E2"):
        for kind in ("onset", "depletion"):
            for j, (td, tc) in enumerate(zip(bd[ev][kind], bc[ev][kind])):
                if td is None and tc is None:
                    continue
                if td is None or tc is None:
                    out.append(dict(event=ev, kind=kind, row=j, t_dense=td, t_coarse=tc))
                    continue
                k = int(np.flatnonzero(np.abs(times - tc) <= eps)[0])
                if not (k > 0 and times[k - 1] + eps < td <= tc + eps) and not (k == 0 and abs(td - tc) <= eps):
                    out.append(dict(event=ev, kind=kind, row=j, t_dense=td, t_coarse=tc))
    return out


# ==== §3.4 the located paired bracket and events (pure) =================================================================================
def located_pair(t_arm, dt_arm, t_base, dt_base, b, resolution=True):
    """W4b-2v's paired_bracket on the located times, with the resolution check: a pair whose width dt_arm + dt_base exceeds b/4 reads
    'unresolved (localization)' (resolution=False: the bracket's own reading)."""
    pb = v.paired_bracket(t_arm, dt_arm, t_base, dt_base, b)
    if pb["reading"] is None:
        return dict(pb, width=None)
    width = float(dt_arm) + float(dt_base)
    rd = pb["reading"]
    if resolution and b is not None and width > RES_FRAC * b + r.EPS_T:   # §3.4: no pair wider than b/4 decides (review §5)
        rd = "unresolved (localization)"
    return dict(pb, width=width, reading=rd)


def _dt_before(t, x):
    """The dense step that ends at x, or None at the first sample (no preceding interval; review §5)."""
    t = np.asarray(t, float)
    i_ = r._ix(t, x)
    return None if i_ == 0 else float(t[i_] - t[i_ - 1])


def located_events(br_base, br_arm, Eq, read_arm, t_base, t_arm, arm, scale=1.0, resolution=True):
    """§3.4: W4b-2v's events_of on the located brackets (the base in W's role, its dense times for its detection step), then each
    both-observed pair's located paired bracket at b x scale, each run's own dense step before its event. An event at a run's first
    sample reads 'initial sample' (no bracket); an unread run (br_arm None) reads nothing (review §5)."""
    ev = v.events_of({"W": br_base, arm: br_arm}, Eq, {arm: read_arm}, t_base, arms=(arm,))
    out = []
    for y in ev:
        x = y["arms"].get(arm) or {}
        rd = x.get("reading") or {}
        row = dict(id=y["id"], row=y["row"], category=y["category"], kind=rd.get("kind"), state_differs=bool(x.get("state_differs")),
                   read=bool(x.get("read")), b=(None if y.get("b") is None else y["b"] * scale), located=None, t_base=None, t_arm=None, diff=None)
        if rd.get("kind") == "both observed":
            tb = float(y["base"]["t"])
            ta = tb + float(rd["diff"])
            da, db = _dt_before(t_arm, ta), _dt_before(t_base, tb)
            row.update(t_base=tb, t_arm=ta, diff=float(rd["diff"]), dt_arm=da, dt_base=db)
            if da is None or db is None:
                row.update(located="initial sample", width=None)
            else:
                pb = located_pair(ta, da, tb, db, row["b"], resolution=resolution)
                row.update(lo=pb["lo"], hi=pb["hi"], width=pb["width"], located=pb["reading"])
        out.append(row)
    return out


# ==== §3.2, §3.3, §3.5 the readings (pure) ===============================================================================================
def run_reading(items, located):
    """§3.2: 'within budget' when every comparable item is within b, every both-observed located pair within its bracket-based budget, no
    censoring state differs and nothing is unread; else W4b-2v's categories with the exceptions listed."""
    obs = v.package_reading(items, [], identity=True)
    nr = [y for y in located if not y["read"]]
    bad = [dict(id=y["id"], row=y["row"], located=y["located"], state_differs=y["state_differs"]) for y in located
           if (y["kind"] == "both observed" and y["located"] != W_IN) or y["state_differs"]]
    if obs["reading"].startswith("incomplete") or nr:
        rd = obs["reading"] if obs["reading"].startswith("incomplete") else "incomplete (events)"
    elif obs["exceptions"] or bad:
        rd = f"within budget except {len(obs['exceptions']) + len(bad)} items"
    else:
        rd = "within budget"
    return dict(reading=rd, obs=obs, event_exceptions=bad, n_events_not_read=len(nr))


def _key(x):
    return (x["id"], x["level"], x["row"], x["e"])


def _read(x, arm):
    return bool(x.get("comparable") and x.get("tau") and x.get("W") is not None and (x.get("values") or {}).get(arm) is not None
                and ((x.get("contrib") or {}).get(arm) or {}).get("why") is None)


def interaction(items_J, sep, arms=("R", "N", "Q"), arm="J"):
    """§3.3 (reported; gating nothing): iota = d_J - (d_R + d_N + d_Q) on every comparable item that all of them read, d_a = a - W'."""
    by = {a_: {_key(x): x for x in (sep.get(a_) or [])} for a_ in arms}
    rows, left = [], 0
    for x in items_J:
        k = _key(x)
        ys = [by[a_].get(k) for a_ in arms]
        if not _read(x, arm) or any(y is None or not _read(y, a_) for y, a_ in zip(ys, arms)):
            left += 1
            continue
        dJ = float(x["values"][arm]) - float(x["W"])
        ds = {a_: float(y["values"][a_]) - float(y["W"]) for y, a_ in zip(ys, arms)}
        io = dJ - sum(ds.values())
        rows.append(dict(id=x["id"], level=x["level"], row=x["row"], e=x["e"], tau=float(x["tau"]), b=float(x["tau"]) / 9.0, d_J=dJ, d=ds,
                         surrogate=sum(ds.values()), iota=io))
    if not rows:
        return dict(n=0, left_out=left, items=[])
    top = max(rows, key=lambda y: abs(y["iota"]) / y["tau"])
    return dict(n=len(rows), left_out=left, items=rows, max_abs_tau=abs(top["iota"]) / top["tau"], max_over_b=abs(top["iota"]) / top["b"],
                at=dict((k, top[k]) for k in ("id", "level", "row", "e", "d_J", "surrogate", "iota")),
                n_over_third_b=sum(1 for y in rows if abs(y["iota"]) > IOTA_FRAC * y["b"]),
                note="a finite interaction diagnostic: not a decomposition, no ratio a fraction of error")


def successive_signs(items_J, items_J2, a1="J", a2="J2"):
    """Review §2 (reported): the signs of the successive increments J - W' and J2 - J on every comparable item both read; 'reversed'
    where both are nonzero and differ; the same on the items with |J - W'| > b/10 (the ratio's selection)."""
    by = {_key(x): x for x in items_J2}
    rows = []
    for x in items_J:
        y = by.get(_key(x))
        if y is None or not _read(x, a1) or not _read(y, a2):
            continue
        d1 = float(x["values"][a1]) - float(x["W"])
        d2 = float(y["values"][a2]) - float(x["values"][a1])
        rows.append(dict(id=x["id"], level=x["level"], row=x["row"], e=x["e"], b=float(x["b"]), d1=d1, d2=d2,
                         reversed=bool(d1 != 0.0 and d2 != 0.0 and np.sign(d1) != np.sign(d2)), selected=bool(abs(d1) > RATIO_FLOOR * float(x["b"]))))
    signed = [y for y in rows if y["d1"] != 0.0 and y["d2"] != 0.0]
    sel = [y for y in signed if y["selected"]]
    return dict(n_all=len(rows), n=len(signed), reversed=sum(1 for y in signed if y["reversed"]), items=rows,
                selected=dict(n=len(sel), reversed=sum(1 for y in sel if y["reversed"])))


def j2_trigger(items_J, reading, arm="J"):
    """§3.5: J's largest comparable e/b above 1/2, or J reads other than 'within budget'."""
    r_ = [(float(x["contrib"][arm]["e"]) / float(x["b"]), x) for x in items_J if _read(x, arm) and x.get("b")]
    top = max(r_, key=lambda y: y[0]) if r_ else (None, None)
    fires = bool((top[0] is not None and top[0] > TRIGGER_FRAC) or reading != "within budget")
    return dict(fires=fires, max_e_over_b=top[0], at=(None if top[1] is None else dict((k, top[1][k]) for k in ("id", "level", "row", "e"))),
                reading=reading)


def settled(items_J, items_J2):
    """§3.5: 'settled at J' when |J2 - J| <= b/3 on every comparable item both read (none both read: 'not settled'); the median of
    |J2 - J| / |J - W| where |J - W| > b/10, reported."""
    by = {_key(x): x for x in items_J2}
    rows = []
    for x in items_J:
        y = by.get(_key(x))
        if y is None or not _read(x, "J") or not _read(y, "J2"):
            continue
        d = abs(float(y["values"]["J2"]) - float(x["values"]["J"]))
        dJ = abs(float(x["values"]["J"]) - float(x["W"]))
        rows.append(dict(id=x["id"], level=x["level"], row=x["row"], e=x["e"], b=float(x["b"]), d=d, d_J=dJ))
    exceed = [y for y in rows if y["d"] > SETTLED_FRAC * y["b"]]
    ratios = [y["d"] / y["d_J"] for y in rows if y["d_J"] > RATIO_FLOOR * y["b"]]
    return dict(reading=("settled at J" if rows and not exceed else "not settled"), n=len(rows), exceed=exceed,
                max_over_b=(max(y["d"] / y["b"] for y in rows) if rows else None),
                ratio=dict(n=len(ratios), median=(float(np.median(ratios)) if ratios else None)))


# ==== §3.1 W3's identity and gate =======================================================================================================
def _m40_free_eq(xn, xr, names, free):
    """§8-2: an M40 array of W''' against W'''s with the `free` fields exempt only where W''' - W'' lies in [0, n_trunc + n_fail] of
    W'''s own entry, the NaN patterns equal; every other field bit-equal. Returns (equal, profile)."""
    F = {str(nm).split(":", 1)[1]: k for k, nm in enumerate(names) if str(nm).startswith("march:")}
    xn, xr = np.asarray(xn, float), np.asarray(xr, float)
    if xn.shape != xr.shape:
        return False, dict(why="shape")
    keep = [k for f, k in sorted(F.items(), key=lambda y: y[1]) if f not in free]
    if not v._arr_eq(np.ascontiguousarray(xn[..., keep]), np.ascontiguousarray(xr[..., keep])):
        return False, dict(why="another field")
    prof = {}
    for f in free:
        a_, b_ = xn[..., F[f]], xr[..., F[f]]
        if not np.array_equal(np.isnan(a_), np.isnan(b_)) or not np.array_equal(np.isfinite(a_), np.isfinite(b_)):
            return False, dict(why=f"{f}: NaN or finite pattern")
        m = np.isfinite(a_)
        d = a_[m] - b_[m]
        if np.any(a_[m] != np.round(a_[m])) or np.any(b_[m] != np.round(b_[m])):   # review §1: counts are whole numbers
            return False, dict(why=f"{f}: not whole counts")
        lim = (np.nan_to_num(xn[..., F["n_trunc"]]) + np.nan_to_num(xn[..., F["n_fail"]]))[m]
        prof[f] = dict(finite=int(m.sum()), differ=int((d != 0).sum()), min=(float(d.min()) if d.size else None),
                       max=(float(d.max()) if d.size else None), sum=float(d.sum()))
        if np.any(d < 0) or np.any(d > lim):
            return False, dict(prof, why=f"{f}: outside [0, n_trunc + n_fail]")
    return True, prof


def _id_series_same(dn, dr, m40_free=()):
    """coupled.npz: the new key set is W'''s plus exactly M43's three keys (W'' has none); every other key bit-equal (W4b-2v's comparison,
    the host ledger's wall_s exempt), M40's arrays included -- under §8-2 (`m40_free`), M40's two arrays with those fields exempt within
    their bound."""
    zn = np.load(os.path.join(dn, "coupled.npz"), allow_pickle=True)
    zr = np.load(os.path.join(dr, "coupled.npz"), allow_pickle=True)
    kn, kr, mk = set(zn.files), set(zr.files), set(M43_KEYS)
    bad = sorted((kn - mk) ^ kr) + [f"missing {k}" for k in sorted(mk - kn)] + [f"reference has {k}" for k in sorted(mk & kr)]
    free = {}
    for k in sorted((kn & kr) - mk):
        if k in v._TIMING:
            jn, jr = json.loads(str(zn[k])), json.loads(str(zr[k]))
            for f in v._TIMING[k]:
                jn.pop(f, None)
                jr.pop(f, None)
            ok = json.dumps(jn, sort_keys=True) == json.dumps(jr, sort_keys=True)
        elif m40_free and k in M40_ARRAYS and "m40_names" in zn.files:
            ok, free[k] = _m40_free_eq(zn[k], zr[k], list(zn["m40_names"]), tuple(m40_free))
        else:
            ok = v._arr_eq(zn[k], zr[k])
        if not ok:
            bad.append(k)
    return dict(pass_=not bad, compared=len(kr - mk), unequal=bad, exempt=sorted(mk), m40_free=list(m40_free), m40_free_profile=free)


def same_identity(dn, dr, m40_free=()):
    """§3.1: W4b-2i's comparator (records, equal checkpoint sets, natives) with M43's exemption in place of M40's; §8-2: `m40_free`."""
    g = dict(records=v._id_records(dn, dr), series=_id_series_same(dn, dr, m40_free=m40_free), checkpoints=i._id_checkpoints_same(dn, dr),
             natives=v._id_natives(dn, dr))
    g["pass_"] = bool(all(x["pass_"] for x in g.values()))
    return g


def w3_gate(X):
    """§3.1: W'''s complete gate -- the identity against W'', M40 reconciled with W'''s checkpoints on all 3,040 entries, M43's checks on
    all 80 chunks. The launches, the meters, EJ, E and the predictions read this, and nothing else."""
    X = X or {}
    m43 = X.get("M43") or {}
    g = dict(identity=bool((X.get("identity") or {}).get("pass_")), M40=i.m40_check(X.get("M40"), i.M40_PER_CHUNK * q.N_K),
             M43=dict(present=bool(m43.get("present")), pass_=bool(m43.get("present") and m43.get("pass_") is True and m43.get("chunks") == q.N_K),
                      chunks=m43.get("chunks")))
    g["pass_"] = bool(g["identity"] and g["M40"]["pass_"] and g["M43"]["pass_"])
    return g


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
    return i.power()


def _power_gate(deviation, log):
    p = power()
    log(f"  power: {p['source']} ({p['text'].splitlines()[-1].strip() if p['text'] else ''})")
    if p["source"] != "AC" and not deviation:
        raise SystemExit("not on AC power: a launch on battery needs a prereg §8 deviation first (--battery-deviation, §1)")
    return dict(p, deviation=deviation)


def _b_passed(out):
    B = fl._load_json(out, STAGE_JSON["B"])
    if B is None or not B.get("all_pass"):
        raise SystemExit("B has not passed: nothing runs (prereg §1)")
    return B


def _w3_record(out):
    """The W''' record whose gate the consumers read: §8-2's re-read (W4b2j_W3_dev2.json) when it exists, else W4b2j_W3.json."""
    return fl._load_json(out, STAGE_JSON["W3g"]) or fl._load_json(out, STAGE_JSON["W3"])


def _w3_passed(out):
    X = _w3_record(out)
    if X is None:
        raise SystemExit("W''' has not run")
    if not w3_gate(X)["pass_"]:
        raise SystemExit("W''' failed its gate (§3.1: the identity, M40, M43): nothing else runs or is read")
    return X


def stage_W3g(out, log=print):
    """§8 deviation 8-2 (archive only): W'''s gate re-read with M40's n_cap_att exempt within [0, n_trunc + n_fail]; W4b2j_W3.json is not
    rewritten."""
    _refuse(out, STAGE_JSON["W3g"])
    X = _need(out, STAGE_JSON["W3"], "W''' has not run")
    ident = same_identity(os.path.join(out, "W3"), os.path.join(SRC_I, "Wpp"), m40_free=M40_FREE)
    rec = {k: X[k] for k in ("chunks", "network_substeps", "M40", "M43", "power", "power_end") if k in X}
    rec.update(prereg=PREREG, deviation="8-2", identity=ident, identity_registered=X.get("identity"), gate_registered=X.get("gate"))
    rec["gate"] = w3_gate(rec)
    _save(out, STAGE_JSON["W3g"], rec)
    log(f"  W3g (8-2): gate {rec['gate']['pass_']} (registered {(X.get('gate') or {}).get('pass_')}); series {ident['series']['pass_']} "
        f"{ident['series']['m40_free_profile']}; records {ident['records']['pass_']}; checkpoints {ident['checkpoints']['pass_']}; "
        f"natives {ident['natives']['pass_']}")


# ---- B ------------------------------------------------------------------------------------------------------------------------------------
def stage_B(out, log=print, deviation=None):
    """§2.4: tests/test_w4b2j.py, the network suite and the cases suite (M43 changes shared code)."""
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

    jobs = (("U", net_dir, ["tests/test_w4b2j.py"]), ("network", net_dir, ["tests"]), ("cases", HERE, ["."]))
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
    """§2.2: W4b-2i's W'' record (W' + M40, M41' None, M42 20) with M43 on, the run's tag, cap and registered changes."""
    rec = i._arm_record("Wpp")
    rec.update(prereg=PREREG, tag=arm, arm=arm, change=CHANGE[arm], cap_min=CAP_MIN[arm], network_record=True,
               base=dict(prereg=i.PREREG, run="Wpp"))
    if arm in SETTINGS:
        rec["submodel_dt_frac"], rec["host_max_step_frac"], rec["network_substeps"] = SETTINGS[arm]
    return rec


def _arm_run(out, arm, log=print):
    """§2.2: exactly W4b-2i's _arm_run for W'', with M43 on, the run's wall cap and its registered changes."""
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
                                         host_max_step_frac=rec["host_max_step_frac"], network_substeps=rec["network_substeps"],
                                         network_record=True, **kw)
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


def _finish(rec, wd, log=print):
    """W4b-2i's _finish (W4b-2v's readings, rungs, costs; M40, the accepted steps, the dump retries), then M43's checks."""
    i._finish(rec, wd, log)
    if os.path.exists(os.path.join(wd, "coupled.npz")):
        z = np.load(os.path.join(wd, "coupled.npz"), allow_pickle=True)
        rec["M43"] = m43_check(z, int(rec["network_substeps"]))
        log(f"  {rec['arm']}: M43 {rec['M43']['pass_']} ({rec['M43']['chunks']} chunks, {rec['M43']['n_extra']} with a truncated substep)")


def stage_run(out, arm, log=print, deviation=None):
    """§1: W3 after B; J after W3's gate; J2 after W3's gate and only when EJ's trigger fires."""
    _refuse(out, STAGE_JSON[arm])
    _b_passed(out)
    if arm != "W3":
        _w3_passed(out)
    if arm == "J2":
        EJ = _need(out, STAGE_JSON["EJ"], "J's reading (EJ) has not run")
        if not (EJ.get("trigger") or {}).get("fires"):
            raise SystemExit("J2's trigger did not fire (§3.5): J2 is not run")
    pw = _power_gate(deviation, log)
    rec, wd = _arm_run(out, arm, log)
    rec["power"], rec["power_end"] = pw, power()
    _finish(rec, wd, log)
    if arm == "W3" and os.path.exists(os.path.join(wd, "coupled.npz")):
        ref = os.path.join(SRC_I, "Wpp")
        rec["identity"] = same_identity(wd, ref)
        rec["gate"] = w3_gate(rec)
    _save(out, STAGE_JSON[arm], rec)
    if arm == "W3":
        g = rec.get("gate") or {}
        log(f"  W''' gate {g.get('pass_')}: identity " + "; ".join(f"{k} {x['pass_']}" for k, x in (rec.get("identity") or {}).items() if isinstance(x, dict))
            + f"; M40 {(g.get('M40') or {}).get('checked')}; M43 {(g.get('M43') or {}).get('chunks')}")


# ---- M ------------------------------------------------------------------------------------------------------------------------------------
def stage_M(out, arm, log=print, deviation=None):
    """§2.3: H1's meter on the run's accepted chunks to the last endpoint it reached (W4b-2i's stage_M under W4b-2j's names)."""
    key = _m_key(arm)
    _refuse(out, key)
    _b_passed(out)
    if arm not in ("J", "J2"):
        raise SystemExit("W''' is not metered: W' (W4b-2s's M_W) serves (§2.3)")
    _w3_passed(out)
    X = _need(out, STAGE_JSON[arm], f"{arm} has not run")
    rec = dict(prereg=PREREG, arm=arm, power=_power_gate(deviation, log))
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


# ---- the readings ---------------------------------------------------------------------------------------------------------------------------
@contextlib.contextmanager
def _as_v(arm):
    """W4b-2v's arm_acceptance on a W4b-2j run: its stage JSON and meter looked up under W4b-2j's names (the reader unchanged)."""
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
    """W4b-2i's acceptance wrapper on a W4b-2j run: A1-A10, the read rule with the rung rule, the OBS values; M40 and M43 reported in
    the A record (not acceptance conditions)."""
    with _as_v(arm):
        x = v.arm_acceptance(out, arm, taus, Cn, t62)
    X = _need(out, STAGE_JSON[arm])
    rung2 = i.rung2_of(X)
    if x.get("times") is not None:
        z = np.load(os.path.join(out, arm, "coupled.npz"), allow_pickle=True)
        info = v.arm_info(x["times"], np.asarray(z["fb_flag"], bool), rung2, X.get("stopped"), X.get("infeasible"), x["accepted"])
        x.update(info=info, reads={str(e): v.read_status(info, e) for e in ENDPOINTS}, rung2_chunks=rung2)
    if x.get("A") is not None:
        x["A"]["M40"] = dict(i.m40_check(X.get("M40"), i.M40_PER_CHUNK * int(X.get("chunks") or 0)), gates=False)
        x["A"]["M43"] = dict(X.get("M43") or dict(present=False), gates=False)
    return x


def _common():
    Eq = json.load(open(os.path.join(s.SRC_Q, "W4b2q_E.json")))
    taus, Cn = s._tau_index(Eq), r.rep_coefficient()
    return Eq, taus, Cn, v._t62()


def _located_run(out, arm, thr):
    d = dense_of(os.path.join(out, arm))
    bd, bc = located_bracket(d["t"], d["V"], thr), located_bracket(d["times"], d["V_seg"], thr)
    return dict(t=d["t"], times=d["times"], br=bd, br_coarse=bc, excursions=(excursions(bd, bc, d["times"]) if bd and bc else None),
                transitions=transitions(d["t"], d["V"], thr, d["times"]))


def _run_part(out, arm, base, clo, taus, Cn, t62, Eq, loc3, thr):
    """One run against W3 (§3.2): acceptance, items (W' values as the base's), located events and the reading."""
    X = arm_acceptance(out, arm, taus, Cn, t62)
    items = i.arm_items(base["obs"], X["obs"], arm, taus, X["reads"], clo)
    locA = _located_run(out, arm, thr)
    read = X["reads"].get(str(T_B), "not run")
    ev = located_events(loc3["br"], locA["br"], Eq, read, loc3["t"], locA["t"], arm)
    coarse = located_events(loc3["br_coarse"], locA["br_coarse"], Eq, read, loc3["times"], locA["times"], arm, resolution=False)   # §3.4: continuity
    rd = run_reading(items, ev)
    Xs = _need(out, STAGE_JSON[arm])
    contract = (Xs.get("contract") or {}).get("bracket")
    same = None if contract is None else bool(json.dumps(q.r._js(locA["br_coarse"]), sort_keys=True) == json.dumps(contract, sort_keys=True))
    named = [y for y in ev if (y["id"], y["row"]) in NAMED_15]
    return dict(acc=X, items=items, located=ev, chunk_end=coarse, reading=rd, loc=locA, coarse_equals_contract=same, named=named)


def _slim_acc(x):
    y = v._slim(x)
    y["reads"] = x["reads"]
    return y


def stage_EJ(out, log=print):
    """§3.2-§3.5: J against W3 -- acceptance, the 1,640 comparable items, the closures, the located events, the interaction, the
    trigger."""
    _refuse(out, STAGE_JSON["EJ"])
    t0 = time.perf_counter()
    W3 = _w3_record(out)
    if W3 is None:
        raise SystemExit("W''' has not run")
    gate = w3_gate(W3)
    if not gate["pass_"]:
        _save(out, STAGE_JSON["EJ"], dict(prereg=PREREG, gate=gate, package=dict(reading="not readable (W''' gate)"),
                                          not_read="W''' failed its gate (§3.1)"))
        log("  EJ: not readable (W''' gate)")
        return
    XJ = _need(out, STAGE_JSON["J"], "J has not run")
    if XJ.get("reached") and fl._load_json(out, _m_key("J")) is None:
        raise SystemExit("J reached an endpoint but its meter has not run")
    Eq, taus, Cn, t62 = _common()
    thr = thresholds()
    base = v.arm_acceptance(SRC_V, "Wp", taus, Cn, t62)
    clo = v._baseline_closure(base, taus, Cn)
    loc3 = _located_run(out, "W3", thr)
    P = _run_part(out, "J", base, clo, taus, Cn, t62, Eq, loc3, thr)
    Ei = json.load(open(os.path.join(SRC_I, "W4b2i_E.json")))
    iota = interaction(P["items"], {k: Ei["items"][k] for k in ("R", "N", "Q")})
    trig = j2_trigger(P["items"], P["reading"]["reading"])
    # W3's located events against its own chunk ends (continuity; reported)
    loc3_self = located_events(loc3["br_coarse"], loc3["br"], Eq, None, loc3["times"], loc3["t"], "W3", resolution=False)
    rec = dict(prereg=PREREG, gate=gate, base="W' archive values (W''' = W'' = W' bit for bit on every series)", thresholds=list(thr),
               arms=dict(J=_slim_acc(P["acc"])), items=dict(J=P["items"]), located=dict(J=P["located"]), chunk_end=dict(J=P["chunk_end"]),
               reading=dict(J=P["reading"]),
               named=dict(J=P["named"]), excursions=dict(W3=loc3["excursions"], J=P["loc"]["excursions"]),
               coarse_equals_contract=dict(J=P["coarse_equals_contract"]), dense_steps=dict(W3=int(loc3["t"].size - 1), J=int(P["loc"]["t"].size - 1)),
               interaction=iota, trigger=trig, W3_located_vs_chunk_ends=loc3_self,
               package=dict(W3="passes", J=P["reading"]["reading"]), wall_s=time.perf_counter() - t0)
    _save(out, STAGE_JSON["EJ"], rec)
    nb = lambda ev: {k: sum(1 for y in ev if y["located"] == k) for k in sorted({y["located"] for y in ev if y["located"]})}
    log(f"  EJ: J {P['reading']['reading']} (OBS {P['reading']['obs']['reading']}); located {nb(P['located'])}; named "
        f"{sum(1 for y in P['named'] if y['located'] == W_IN)} / {len(P['named'])} within; excursions W3 {len(loc3['excursions'])}, J "
        f"{len(P['loc']['excursions'])}; iota max {iota.get('max_over_b')} b ({iota.get('n_over_third_b')} > b/3); trigger {trig['fires']} "
        f"(max e/b {trig['max_e_over_b']}); {rec['wall_s']:.0f} s")


def stage_E(out, log=print):
    """§3.5, §3.6: J2 against W3 and 'settled at J' when the trigger fired; the package reading."""
    _refuse(out, STAGE_JSON["E"])
    t0 = time.perf_counter()
    EJ = _need(out, STAGE_JSON["EJ"], "EJ has not run")
    if not (EJ.get("gate") or {}).get("pass_"):
        _save(out, STAGE_JSON["E"], dict(prereg=PREREG, gate=EJ.get("gate"), package=dict(reading="not readable (W''' gate)")))
        return
    pk = dict(W3="passes", J=EJ["package"]["J"], located=EJ["located"], named=EJ["named"])
    rec = dict(prereg=PREREG, gate=EJ["gate"], J2=None, settled=None)
    if not EJ["trigger"]["fires"]:
        pk["J2"] = "not triggered"
    else:
        X2 = _need(out, STAGE_JSON["J2"], "J2's trigger fired but J2 has not run")
        if X2.get("reached") and fl._load_json(out, _m_key("J2")) is None:
            raise SystemExit("J2 reached an endpoint but its meter has not run")
        Eq, taus, Cn, t62 = _common()
        thr = tuple(EJ["thresholds"])
        base = v.arm_acceptance(SRC_V, "Wp", taus, Cn, t62)
        clo = v._baseline_closure(base, taus, Cn)
        loc3 = _located_run(out, "W3", thr)
        P2 = _run_part(out, "J2", base, clo, taus, Cn, t62, Eq, loc3, thr)
        st = settled(EJ["items"]["J"], P2["items"])
        locJ = _located_run(out, "J", thr)
        pairs = located_events(locJ["br"], P2["loc"]["br"], Eq, P2["acc"]["reads"].get(str(T_B), "not run"), locJ["t"], P2["loc"]["t"], "J2",
                               scale=SETTLED_FRAC, resolution=False)
        rec.update(J2=dict(arm=_slim_acc(P2["acc"]), items=P2["items"], located=P2["located"], chunk_end=P2["chunk_end"], reading=P2["reading"],
                           named=P2["named"],
                           excursions=P2["loc"]["excursions"], coarse_equals_contract=P2["coarse_equals_contract"]),
                   settled=st, J2_vs_J_located=pairs)
        pk["J2"] = P2["reading"]["reading"]
        pk["settled"] = st["reading"]
    rec["package"] = dict(lines={k: x for k, x in pk.items() if isinstance(x, str)})
    rec["wall_s"] = time.perf_counter() - t0
    _save(out, STAGE_JSON["E"], rec)
    log(f"  E: {rec['package']['lines']}; {rec['wall_s']:.0f} s")


# ---- summary ------------------------------------------------------------------------------------------------------------------------------
def score_predictions(B, W3, EJ, E):
    """P1-P10 (§3.7); a miss stays a miss; None ('not scoreable') where the reading does not exist (P7 without J2)."""
    B, W3, EJ, E = (x or {} for x in (B, W3, EJ, E))
    ok = bool((EJ.get("gate") or {}).get("pass_"))                 # the gate EJ read (§8-2's when it exists); P2 on the registered record
    aJ = (EJ.get("arms") or {}).get("J") or {}
    locJ = (EJ.get("located") or {}).get("J") or []
    both = [y for y in locJ if y.get("kind") == "both observed"]
    named = (EJ.get("named") or {}).get("J") or []
    iota = EJ.get("interaction") or {}
    st = (E.get("settled") or {}).get("reading")
    ex = EJ.get("excursions") or {}
    sc = lambda h: (bool(h) if ok else None)
    P = dict(
        P1=("B passes on its first reading", bool(B.get("all_pass"))),
        P2=("W''' passes §3.1", bool(w3_gate(W3)["pass_"])),
        P3=("J reaches t_b, accepted, with no flag and no rung-2 run",
            sc(aJ.get("ran") and aJ.get("acceptance") == "accepted" and aJ.get("reached_t_b") and aJ.get("flagged") == [] and aJ.get("rung2_chunks") == [])),
        P4=("J reads 'within budget' on the OBS items", sc((((EJ.get("reading") or {}).get("J") or {}).get("obs") or {}).get("reading") == "within budget")),
        P5=("max |iota| <= b/3", sc(iota.get("n") and iota.get("n_over_third_b") == 0)),
        P6=("J2's trigger fires", sc((EJ.get("trigger") or {}).get("fires"))),
        P7=("J2 reads 'not settled'", (None if (not ok or st is None) else st == "not settled")),
        P8=("every both-observed located event pair J-W''' decides", sc(both and all(y["located"] in (W_IN, "resolved beyond budget") for y in both))),
        P9=("the 15 items of F6 read 'within the bracket-based budget' for J-W'''", sc(len(named) == 15 and all(y["located"] == W_IN for y in named))),
        P10=("no excursion inside a chunk on W''' or J", sc("W3" in ex and "J" in ex and not ex["W3"] and not ex["J"])))
    return {k: dict(claim=cl, hit=(None if h is None else bool(h))) for k, (cl, h) in P.items()}


def stage_summary(out, log=print):
    _refuse(out, STAGE_JSON["summary"])
    B, W3, EJ, E = (fl._load_json(out, STAGE_JSON[k]) for k in ("B", "W3", "EJ", "E"))
    P = score_predictions(B, W3, EJ, E)
    order = lambda ks: sorted(ks, key=lambda k: int(k[1:]))
    rec = dict(prereg=PREREG, predictions=P, hits=order(k for k, x in P.items() if x["hit"] is True),
               misses=order(k for k, x in P.items() if x["hit"] is False), not_scoreable=order(k for k, x in P.items() if x["hit"] is None),
               package=((E or {}).get("package") or (EJ or {}).get("package") or {}),
               W3_gate=dict(registered=w3_gate(W3)["pass_"], read=((EJ or {}).get("gate") or {}).get("pass_"),
                            deviation_8_2=bool(fl._load_json(out, STAGE_JSON["W3g"]))))
    _save(out, STAGE_JSON["summary"], rec)
    log(f"  summary: {rec['package']}; hits {rec['hits']}; misses {rec['misses']}; not scoreable {rec['not_scoreable']}")


# ---- review -------------------------------------------------------------------------------------------------------------------------------
def _signature(dn, dr):
    """Review §1 (reported): on M40's two arrays, W''' - W'' in n_cap_att against W'''s n_trunc and n_fail, entry by entry."""
    zn, zr = (np.load(os.path.join(d_, "coupled.npz"), allow_pickle=True) for d_ in (dn, dr))
    F = {str(nm).split(":", 1)[1]: k for k, nm in enumerate(list(zn["m40_names"])) if str(nm).startswith("march:")}
    out = {}
    for key in M40_ARRAYS:
        xn, xr = np.asarray(zn[key], float), np.asarray(zr[key], float)
        m = np.isfinite(xn[..., F["n_cap_att"]])
        d = (xn[..., F["n_cap_att"]] - xr[..., F["n_cap_att"]])[m]
        tr, nf = xn[..., F["n_trunc"]][m], xn[..., F["n_fail"]][m]
        out[key] = dict(finite=int(m.sum()), changed=int((d != 0).sum()), equals_n_trunc=bool(np.array_equal(d, tr)),
                        n_fail_all_zero=bool(np.all(nf == 0)), values=sorted({float(x) for x in d}))
    return out


def stage_review(out, log=print):
    """Codex's landed review (validation/sanity/W4b-2j_critical_review__2026-10-30.md): archive only, post hoc, gating nothing. The strict
    M43 check and the transition scan on every run; the tightened 8-2 comparator and the n_cap_att signature; the located readings
    re-read with the strict b/4 rule; J2's chunk-end continuity; J2 - J at b/3 with the resolution check on; the successive signs."""
    key = "W4b2j_review"
    _refuse(out, key)
    t0 = time.perf_counter()
    thr = thresholds()
    Eq, _taus, _Cn, _t62 = _common()
    EJ, E, G = (_need(out, STAGE_JSON[k]) for k in ("EJ", "E", "summary"))
    sub = dict(W3=20, J=40, J2=80)
    m43, trans, loc = {}, {}, {}
    for k in RUNS:
        z = np.load(os.path.join(out, k, "coupled.npz"), allow_pickle=True)
        m43[k] = m43_check(z, sub[k])
        loc[k] = _located_run(out, k, thr)
        trans[k] = loc[k]["transitions"]
    dn, dr = os.path.join(out, "W3"), os.path.join(SRC_I, "Wpp")
    ident = same_identity(dn, dr, m40_free=M40_FREE)
    rJ, r2 = EJ["arms"]["J"]["reads"].get(str(T_B)), E["J2"]["arm"]["reads"].get(str(T_B))
    reJ = located_events(loc["W3"]["br"], loc["J"]["br"], Eq, rJ, loc["W3"]["t"], loc["J"]["t"], "J")
    re2 = located_events(loc["W3"]["br"], loc["J2"]["br"], Eq, r2, loc["W3"]["t"], loc["J2"]["t"], "J2")
    diff = lambda new, old: [dict(id=y["id"], row=y["row"], now=y["located"], landed=x["located"]) for y, x in zip(new, old) if y["located"] != x["located"]]
    cnt = lambda ev: {str(k): sum(1 for y in ev if y["located"] == k) for k in sorted({y["located"] for y in ev}, key=str)}
    ce2 = located_events(loc["W3"]["br_coarse"], loc["J2"]["br_coarse"], Eq, r2, loc["W3"]["times"], loc["J2"]["times"], "J2", resolution=False)
    b3 = located_events(loc["J"]["br"], loc["J2"]["br"], Eq, r2, loc["J"]["t"], loc["J2"]["t"], "J2", scale=SETTLED_FRAC, resolution=True)
    sg = successive_signs(EJ["items"]["J"], E["J2"]["items"])
    rev = [y for y in sg["items"] if y["reversed"]]
    rec = dict(prereg=PREREG, review="validation/sanity/W4b-2j_critical_review__2026-10-30.md",
               note="archive only, post hoc, gating nothing; the landed JSONs unchanged",
               m43_strict={k: dict((kk, x[kk]) for kk in ("pass_", "chunks", "n_extra", "n_bad", "bad")) for k, x in m43.items()},
               transitions={k: dict(n=len(x), items=x[:20]) for k, x in trans.items()},
               identity_8_2_tightened=dict(pass_=ident["pass_"], parts={k: x["pass_"] for k, x in ident.items() if isinstance(x, dict)},
                                           profile=ident["series"]["m40_free_profile"]),
               n_cap_att_signature=_signature(dn, dr),
               located_strict=dict(J=dict(counts=cnt(reJ), changed=diff(reJ, EJ["located"]["J"])),
                                   J2=dict(counts=cnt(re2), changed=diff(re2, E["J2"]["located"]))),
               J2_chunk_end=dict(counts=cnt(ce2), unresolved=[dict(id=y["id"], row=y["row"]) for y in ce2 if y["located"] == "unresolved"]),
               J2_vs_J_b3_with_resolution=dict(counts=cnt(b3), max_width_over_b3=max((y["width"] / y["b"] for y in b3 if y.get("width")), default=None)),
               successive_signs=dict(n_all=sg["n_all"], n=sg["n"], reversed=sg["reversed"], selected=sg["selected"],
                                     example=(max(rev, key=lambda y: abs(y["d1"]) / y["b"]) if rev else None)),
               predictions=dict(landed={k: x["hit"] for k, x in G["predictions"].items()}, conditional_on_8_2=[f"P{n}" for n in range(3, 11)],
                                P7_note="the numerical outcome only; its host-step explanation is untested (J2 changes three controls)"),
               wall_s=time.perf_counter() - t0)
    _save(out, key, rec)
    log(f"  review: M43 strict {({k: x['pass_'] for k, x in m43.items()})}; transitions {({k: len(x) for k, x in trans.items()})}; 8-2 tightened "
        f"{ident['pass_']}; signature {({k: (x['equals_n_trunc'], x['values']) for k, x in rec['n_cap_att_signature'].items()})}; located strict J "
        f"{rec['located_strict']['J']['counts']} (changed {len(rec['located_strict']['J']['changed'])}), J2 {rec['located_strict']['J2']['counts']} "
        f"(changed {len(rec['located_strict']['J2']['changed'])}); J2 chunk-end {rec['J2_chunk_end']['counts']}; J2-J at b/3 with resolution "
        f"{rec['J2_vs_J_b3_with_resolution']['counts']}; signs {sg['reversed']} / {sg['n']} (of {sg['n_all']}), selected {sg['selected']}; "
        f"{rec['wall_s']:.0f} s")


STAGES = dict(B=stage_B, W3g=stage_W3g, EJ=stage_EJ, E=stage_E, summary=stage_summary, review=stage_review)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stage", required=True, choices=sorted(list(STAGES) + list(RUNS) + ["M"]))
    ap.add_argument("--arm", choices=("J", "J2"), help="M only: the run to meter")
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--battery-deviation", default=None, help="the prereg §8 deviation that permits a launch on battery (§1)")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    tag = args.stage + (f"_{args.arm}" if args.stage == "M" else "")
    log_path = os.path.join(args.out, f"stage_{tag}.log")

    def log(msg):
        print(msg, flush=True)
        with open(log_path, "a") as f:
            f.write(msg + "\n")
    log(f"== W4b-2j stage {tag} {time.strftime('%Y-%m-%dT%H:%M:%S')}")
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
