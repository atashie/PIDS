#!/usr/bin/env python3
"""The repeat-unit test's marks (registration §4, with §8a and §9.5): gates, Q1-Q4, the storage-limited rule, the mesh rule.
Every value in L/m unless stated. Units are numbered 1-9 in the record; index u = unit - 1 here. Interior = units 3-7."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import unitcell_read as ur  # noqa: E402
from unitcell import CH_D, CH_W, DY, H, N_UNITS, UNIT_L  # noqa: E402

FLOOR = 3.0                                   # L/m (§3)
INTERIOR = [2, 3, 4, 5, 6]                    # units 3-7
L = 1000.0                                    # m^3 -> L


def within(v, ref, frac=0.05):
    return abs(v - ref) <= max(frac * abs(ref), FLOOR)


def cum_at_readings(R, key):
    """{phase name: cumulative per-unit value [L/m] at that phase's end}."""
    c = np.cumsum(R[key], axis=0)
    return {name: L * c[i - 1] for name, _t, i in R["phase_end"]}


def gross_out(R):
    return R["X_wall_out"] + R["X_base_out"]


def gross_in(R):
    return R["X_wall_in"] + R["X_base_in"]


def readings(R):
    """Cumulative C, I, gross out / in X and net X per unit at every reading time."""
    out = {}
    keys = {"I": R["I"]}
    if "C" in R:
        keys.update(C=R["C"], Xout=gross_out(R), Xin=gross_in(R), Xnet=R["X_net"],
                    C_direct=R["C_direct"], C_in=R["C_in"], C_out=R["C_out"], C_dpond=R["C_dpond"])
    for k, v in keys.items():
        c = np.cumsum(v, axis=0)
        out[k] = {name: (L * c[i - 1]).tolist() for name, _t, i in R["phase_end"]}
    return out


def gate_balance(R):
    rain = np.cumsum(R["rain_step_unit"])
    run = np.abs(np.cumsum(R["run_resid"])).max() / (rain[-1] * N_UNITS) if rain[-1] > 0 else None
    unit = np.abs(np.cumsum(R["unit_resid"], axis=0)).max() / rain[-1] if rain[-1] > 0 else None
    return dict(run_frac=run, unit_frac=unit, run_ok=(run is not None and run <= 1e-3),
                unit_ok=(unit is not None and unit <= 1e-2),
                run_abs_L=L * np.abs(np.cumsum(R["run_resid"])).max(),
                unit_abs_L=L * np.abs(np.cumsum(R["unit_resid"], axis=0)).max())


def gate_rest(R):
    d = L * ((R["stor_u"] + R["pond_u"]) - (R["stor_u"][0] + R["pond_u"][0]))
    m = float(np.abs(d).max())
    return dict(max_change_L=m, ok=m < FLOOR)


def compare(Ra, Rb, keys=("C", "I", "Xout", "Xin")):
    """Rb against Ra (the reference) for units 3-7 at every reading time: (values, ok per key and time)."""
    a, b = readings(Ra), readings(Rb)
    res = {}
    for k in keys:
        res[k] = {}
        for name in a[k]:
            va, vb = np.array(a[k][name])[INTERIOR], np.array(b[k][name])[INTERIOR]
            res[k][name] = dict(ref=va.round(2).tolist(), test=vb.round(2).tolist(),
                                ok=[bool(within(y, x)) for x, y in zip(va, vb)])
    return res


def gate_mesh(Rref, Rtest):
    """§4's gate row: C, I and gross X of units 3-7 at the END, each within 5 % or the floor of the registered mesh."""
    c = compare(Rref, Rtest)
    end = list(c["C"].keys())[-1]
    return dict(ok=all(all(c[k][end]["ok"]) for k in c), end=end, detail=c)


def q1(R):
    """Each of C, I, gross outward X and net X of units 3-7 within 5 % or the floor of their mean, at every reading time."""
    r = readings(R)
    out = {}
    for k in ("C", "I", "Xout", "Xnet"):
        out[k] = {}
        for name, v in r[k].items():
            v = np.array(v)[INTERIOR]
            m = v.mean()
            out[k][name] = dict(values=v.round(2).tolist(), mean=round(float(m), 2), ok=all(within(x, m) for x in v))
    return dict(ok=all(all(d["ok"] for d in out[k].values()) for k in out), detail=out)


def storage_limited(R, free_mm):
    taken = L * float(R["stor_u"][-1].sum() - R["stor_u"][0].sum()) / (N_UNITS * UNIT_L)   # mm over the strip
    return dict(taken_mm=taken, free_mm=free_mm, frac=taken / free_mm, limited=taken > 0.8 * free_mm)


def _branches(R, u, start, stop):
    """Steps of [start, stop) split into filling (S_f rises) and draining (falls): lists of (psi_b, S_f) in time order."""
    S, P = R["S_f"][:, u], R["psi_b"][:, u]
    fill, drain = [], []
    for s in range(start, stop):
        pair = ((P[s], S[s]), (P[s + 1], S[s + 1]))
        (fill if S[s + 1] > S[s] else drain).append(pair)
    return fill, drain


def _periods(R):
    """Storm periods as step ranges: a rain phase and the dry phase after it (long, short: one; two-storm: two)."""
    names = [p[0] for p in R["phase_end"]]
    ends = [i for _n, _t, i in R["phase_end"]]
    starts = [0] + ends[:-1]
    if names[:2] == ["s1", "gap"]:
        return [(starts[0], ends[1]), (starts[2], ends[3])]
    return [(0, ends[-1])]


def q2(R):
    """Q2a: per storm period, S_f as a function of psi_b on the filling and on the draining branch (each branch's steps in
    time order; sorted by psi_b where psi_b is not monotone, which is counted), the largest gap on a 0.005 m grid over the
    range both cover; the run's gap is the largest over its periods. Q2b: each law's largest error on each branch."""
    out = {}
    full = ur.FULL_STORE
    for u in INTERIOR:
        P, S = R["psi_b"][:, u], R["S_f"][:, u]
        s0 = float(S[0])
        gaps, nonmono, err = [], 0, {}
        for a, b in _periods(R):
            fill, drain = _branches(R, u, a, b)
            curves = []
            for pairs in (fill, drain):
                pts = [pairs[0][0]] + [p[1] for p in pairs] if pairs else []
                x = np.array([q[0] for q in pts]); y = np.array([q[1] for q in pts])
                if x.size >= 2 and np.any(np.diff(x) * np.sign(x[-1] - x[0]) < 0):
                    nonmono += 1
                o = np.argsort(x, kind="stable") if x.size else []
                curves.append((x[o], y[o]) if x.size >= 2 else None)
            cf, cd = curves
            if cf is not None and cd is not None:
                lo, hi = max(cf[0].min(), cd[0].min()), min(cf[0].max(), cd[0].max())
                if hi > lo:
                    grid = np.arange(lo, hi + 1e-12, 0.005)
                    gaps.append(float(np.abs(np.interp(grid, *cf) - np.interp(grid, *cd)).max()))
            for law in ("eq", "lin"):
                for br, pairs in (("filling", fill), ("draining", drain)):
                    pts = [q for p in pairs for q in p]
                    if not pts:
                        continue
                    e = max(abs((ur.eq_store(pp) if law == "eq" else ur.lin_store(pp, s0)) - ss) for pp, ss in pts)
                    k = f"{law}_{br}"
                    err[k] = max(err.get(k, 0.0), e)
        span = float(P.max() - P.min())
        gap = max(gaps) if gaps else None
        out[u + 1] = dict(psi_span=span, read=span >= 0.1, gap_L=(None if gap is None else L * gap),
                          gap_frac_full=(None if gap is None else gap / full), branches_not_monotone=nonmono,
                          q2a_one_function=(None if gap is None else gap <= 0.05 * full),
                          laws={k: dict(err_L=L * e, frac_full=e / full, ok=e <= 0.10 * full) for k, e in err.items()})
    return out


def q3a(R):
    """Two-storm run: outward rate on the filling branch at psi_b 0.1, 0.2, 0.3 m in storm 1 and storm 2."""
    ends = {name: i for name, _t, i in R["phase_end"]}
    names = [p[0] for p in R["phase_end"]]
    out = {}
    for u in INTERIOR:
        rate = (gross_out(R)[:, u]) / R["dt"]
        res = {}
        for storm in ("s1", "s2"):
            k = names.index(storm)
            start = 0 if k == 0 else ends[names[k - 1]]
            stop = ends[storm]
            S, P = R["S_f"][:, u], R["psi_b"][:, u]
            pts = [(P[s + 1], rate[s]) for s in range(start, stop) if S[s + 1] > S[s]]
            pts.sort()
            res[storm] = {lv: (float(np.interp(lv, [p[0] for p in pts], [p[1] for p in pts]))
                               if pts and pts[0][0] <= lv <= pts[-1][0] else None) for lv in (0.1, 0.2, 0.3)}
        diffs = [abs(res["s1"][lv] - res["s2"][lv]) / max(abs(res["s1"][lv]), 1e-30) for lv in (0.1, 0.2, 0.3)
                 if res["s1"][lv] is not None and res["s2"][lv] is not None]
        out[u + 1] = dict(rates=res, rel_diffs=diffs, n_compared=len(diffs),
                          state_alone_ruled_out=(sum(d > 0.10 for d in diffs) >= 2))
    return out


def q3b(R):
    """Long storm: the ratio of the outward rate to (fill head at the base - the mean head on the unit's two mid-spacing
    planes over the channel's depth), at steps with that difference > 0.05 m and the rate > 1 % of its peak; a 90th over
    10th percentile above 2 rules out a constant coefficient on that head for that soil."""
    out = {}
    for u in INTERIOR:
        rate = gross_out(R)[:, u] / R["dt"]
        peak = rate.max()
        Hf = R["psi_b"][1:, u] + (H - CH_D)
        Hm = 0.5 * (R["H_plane"][1:, u] + R["H_plane"][1:, u + 1])
        dH = Hf - Hm
        sel = (dH > 0.05) & (rate > 0.01 * peak)
        ratios = rate[sel] / dH[sel]
        if ratios.size >= 2:
            p90, p10 = np.percentile(ratios, 90), np.percentile(ratios, 10)
            out[u + 1] = dict(n=int(ratios.size), p90=float(p90), p10=float(p10), ratio=(float(p90 / p10) if p10 > 0 else None),
                              constant_ruled_out=bool(p10 > 0 and p90 / p10 > 2))
        else:
            out[u + 1] = dict(n=int(ratios.size), constant_ruled_out=None)
    return out


def q4(R_strip, R_strip0):
    """I per metre of soil surface, units 3-7, STRIP against the same positions of STRIP-0, at every reading time."""
    a, b = readings(R_strip0), readings(R_strip)
    out = {}
    for name in a["I"]:
        va = np.array(a["I"][name])[INTERIOR] / 0.75
        vb = np.array(b["I"][name])[INTERIOR] / 0.75
        out[name] = dict(strip0=va.round(2).tolist(), strip=vb.round(2).tolist(), ok=[bool(within(y, x)) for x, y in zip(va, vb)])
    return dict(ok=all(all(d["ok"]) for d in out.values()), detail=out)


def run_info(root):
    m = json.load(open(os.path.join(root, "manifest.json")))
    steps = sum(ph.get("logged_steps", 0) for r in m["rungs"] for ph in r["phases"])
    last = m["rungs"][-1]
    acc = sum(ph.get("logged_steps", 0) - 1 for ph in last["phases"] if "dur" in ph)
    return dict(tag=m["tag"], outcome=m["outcome"], wall_s=round(m["wall_s"], 1), rung=last["rung"], rungs_tried=len(m["rungs"]),
                logged_steps_all_rungs=steps, steps_last_rung=acc, tol=m.get("tol"), dt_max=m["dt_max"],
                git=m.get("git"), kinsol_failed=sum(ph.get("kinsol", {}).get("failed", 0) for ph in last["phases"] if "dur" in ph))
