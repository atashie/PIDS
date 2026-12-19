"""Readers of the chain package (registration 48e5bd2 §3, §4): the per-unit totals of a ParFlow archive (unitcell_read.read_run's
arrays) and of in-house runs (unitrun units, strip9 strips) in one form; the outlet's readings; H1's comparison; the transfer
check. Volumes in L/m; heads in m; times in d.

Per unit, at every reading time (the phases' ends; the event's end is named "end"): F (C + gross X in), CI (C + I), passed_on
(the surface water passed downslope, cumulative), Xout (gross X out), and, reported, C, I, Xnet, Xin. Over the event: Sf_max,
psi_b_max, t95 (the trial's rule, unitmesh_marks.first_time on S_f with the start; "not reached" is None). At the strip's
or chain's end: the outflow at every reading time, its peak (the largest mean rate over an accepted step, L/d per m), and
t10, t50, t90 (the first crossings of 10, 50, 90 % of the comparator's final outflow, linear between step ends of the
cumulative volume; None if not reached).
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "parflow", "cases"))
from unitmesh_marks import first_time  # noqa: E402,F401  (read, not changed)

L = 1000.0
S_TARGET = 28.57
GATED = ("F", "CI", "passed_on", "Xout")
REPORTED = ("C", "I", "Xnet", "Xin")
TIMES = ("t95", "t10", "t50", "t90")
HEADS = ("psi_b_max",)


def tag(phase):
    return "end" if phase == "rec" else phase


# ---- ParFlow archives -------------------------------------------------------------------------------------------------
def archive_units(R, kind):
    """Per-unit quantities of a read_run() archive. kind 'strip': unit u passes on through plane u + 1 (M_surf); kind
    'unit': a single unit, which passes on its outflow Q."""
    n = R["n_units"]
    out = []
    for u in range(n):
        q = {}
        for name, _t, i in R["phase_end"]:
            c = lambda key: L * float(np.sum(R[key][:i, u]))      # noqa: E731
            C, I = c("C"), c("I")
            xin = c("X_wall_in") + c("X_base_in")
            q.update({f"C@{tag(name)}": C, f"I@{tag(name)}": I, f"CI@{tag(name)}": C + I, f"Xin@{tag(name)}": xin,
                      f"F@{tag(name)}": C + xin, f"Xout@{tag(name)}": c("X_wall_out") + c("X_base_out"),
                      f"Xnet@{tag(name)}": c("X_net")})
            passed = R["M_surf"][:i, u + 1] if kind == "strip" else R["Q"][:i]
            q[f"passed_on@{tag(name)}"] = L * float(np.sum(passed))
        sf = L * R["S_f"][:, u]
        q.update(Sf_max=float(sf.max()), psi_b_max=float(R["psi_b"][:, u].max()), t95=first_time(R["t"], sf, S_TARGET))
        out.append(q)
    return out


def archive_end(R, ref_final_L=None, kind="strip"):
    """The outlet of a strip archive (its Q) or of a chain's last unit archive (its Q)."""
    pe = {tag(name): float(R["t"][i]) for name, _t, i in R["phase_end"]}
    return end_quantities(R["t"][1:], R["Q"], R["dt"], pe, ref_final_L)


# ---- in-house runs ------------------------------------------------------------------------------------------------------
def unit_quantities(run_dir):
    """One unitrun / case unit: the same quantities from its summary (readings, maxima)."""
    s = json.load(open(os.path.join(run_dir, "summary.json")))
    q = {}
    for name, r in s["readings"].items():
        k = tag(name)
        q.update({f"C@{k}": r["C"], f"I@{k}": r["I"], f"CI@{k}": r["C"] + r["I"], f"Xin@{k}": r["Xin"],
                  f"F@{k}": r["C"] + r["Xin"], f"Xout@{k}": r["Xout"], f"Xnet@{k}": r["Xnet"], f"passed_on@{k}": r["Q"]})
    for k in ("Sf_max", "psi_b_max", "t95"):                         # an absent field stays absent (a missing reading, which
        if k in s:                                                   # fails); only an explicit null t95 is "not reached"
            q[k] = s[k]
    return q


def unit_end(run_dir, ref_final_L=None):
    s = np.load(os.path.join(run_dir, "series.npz"))
    summ = json.load(open(os.path.join(run_dir, "summary.json")))
    pe = {tag(name): r["t"] for name, r in summ["readings"].items()}
    return end_quantities(s["t"], s["Q"], s["dt"], pe, ref_final_L)


def strip_quantities(strip_dir):
    s = json.load(open(os.path.join(strip_dir, "summary.json")))
    out = []
    for u in range(len(s["units"])):
        q = {}
        for name, r in s["readings"].items():
            k = tag(name)
            for key in ("C", "I", "CI", "Xin", "F", "Xout", "Xnet", "passed_on"):
                q[f"{key}@{k}"] = r[key][u]
        q.update(s["units"][u])
        out.append(q)
    return out


def strip_end(strip_dir, ref_final_L=None):
    s = np.load(os.path.join(strip_dir, "series.npz"))
    summ = json.load(open(os.path.join(strip_dir, "summary.json")))
    pe = {tag(name): r["t"] for name, r in summ["readings"].items()}
    return end_quantities(s["t"], s["outlet_step"], s["dt"], pe, ref_final_L)


# ---- the outlet ---------------------------------------------------------------------------------------------------------
def end_quantities(t_end, step_vol, dt, phase_ends, ref_final_L=None):
    """Outflow at the reading times [L/m], its peak [L/d per m], and the 10/50/90 % crossings of the comparator's final value
    (this run's own if ref_final_L is None)."""
    t_end, step_vol, dt = (np.asarray(x, float) for x in (t_end, step_vol, dt))
    cum = np.concatenate([[0.0], L * np.cumsum(step_vol)])
    t = np.concatenate([[0.0], t_end])
    out = {}
    for k, tp in phase_ends.items():
        i = int(np.argmin(np.abs(t - tp)))
        out[f"outlet@{k}"] = float(cum[i])
    out["peak"] = float(np.max(L * step_vol / dt)) if len(dt) else None
    final = cum[-1] if ref_final_L is None else ref_final_L
    for f, key in ((0.1, "t10"), (0.5, "t50"), (0.9, "t90")):
        out[key] = first_time(t, cum, f * final)
    out["final_L"] = float(cum[-1])
    return out


# ---- H1 -----------------------------------------------------------------------------------------------------------------
def h1_tol(key, ref):
    if key in HEADS:
        return 0.001
    if key in TIMES:
        return 0.001
    return max(0.005 * abs(ref), 0.1)                                # volumes, and the peak rate (L/d per m) alike


def compare_h1(mine, ref, keys=None):
    """H1: every reference key must be present in `mine`; times: both None agree, one None fails."""
    rows, ok = {}, True
    for k in (keys or list(ref)):
        a, b = mine.get(k, "missing"), ref.get(k, "missing")
        if a == "missing" or b == "missing":
            rows[k] = dict(ok=False, missing=True)
        elif a is None or b is None:
            good = a is None and b is None and k in TIMES
            rows[k] = dict(ok=bool(good), mine=a, ref=b, missing=False, note="not reached" if good else "reached on one side only")
        else:
            d = a - b
            rows[k] = dict(ok=bool(abs(d) <= h1_tol(k, b)), mine=a, ref=b, diff=d, tol=h1_tol(k, b), missing=False)
        ok = ok and rows[k]["ok"]
    return dict(ok=bool(ok), rows=rows)


# ---- H0's transfer ------------------------------------------------------------------------------------------------------
def transfer_check(src_t, src_vol, rec_t, rec_applied_cum, limit_L=0.01, match=1e-12):
    """The source's cumulative outflow against the receiver's applied run-on at every source step end (matched within
    `match` d: the meters record a step's end as t0 + dt)."""
    src_t, rec_t = np.asarray(src_t, float), np.asarray(rec_t, float)
    cum = np.cumsum(np.asarray(src_vol, float))
    j = np.searchsorted(rec_t, src_t)
    jl, jr = np.clip(j - 1, 0, len(rec_t) - 1), np.clip(j, 0, len(rec_t) - 1)
    near = np.where(np.abs(rec_t[jl] - src_t) <= np.abs(rec_t[jr] - src_t), jl, jr)
    hit = np.abs(rec_t[near] - src_t) <= match
    diffs = np.abs(cum[hit] - np.asarray(rec_applied_cum, float)[near[hit]])
    worst = L * float(diffs.max()) if len(diffs) else float("inf")
    missing = int((~hit).sum())
    return dict(ok=bool(missing == 0 and np.isfinite(worst) and worst <= limit_L), worst_L=worst, missing_ends=missing,
                n_ends=len(src_t))
