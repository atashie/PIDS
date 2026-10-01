#!/usr/bin/env python3
"""W4b-1d-tol (docs/plans/2026-10-01-W4b-1d-tol-host-tolerance-prereg.md): the host-tolerance diagnostic from identical
chunk-start states -- the Codex W4b-1d-diag review's practical step 2.

    Y0   rows 17 / 21 / 254 from X0's checkpoints, ONE forced chunk of the archived retained dt, factor 1, dt and dt'   -> B0, B1 (f = 1), H2 (f = 1)
    Y1   factors 0.1 / 0.01 / 0.001 on the host's ResidualTol, p = dt                                                 -> B1, H1
    Y2   the same factors, p = dt' (X0's timestamp difference: the X4 perturbation)                                    -> H2
    W4b1dt_summary   the gates, the readings and the decision reading -> W4b1dt_gates.json

Every replay is one chunk in its own fresh directory (`_fresh_dir`: an existing directory is moved aside); the X0 archive
and checkpoints in ~/parflow-runs/w4b1dd/ are read, never written.

    PARFLOW_DIR=~/parflow/install .venv/bin/python parflow/cases/w4b1dt_diag.py --gates Y0 --out ~/parflow-runs/w4b1dt
"""
import argparse
import glob
import json
import os
import re
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "network")))
import pf_logs                                                    # noqa: E402
import w4b_ladder as w                                            # noqa: E402
import w4b1dd_diag as dg                                          # noqa: E402
from pids_network.sidecar import parflow_host as ph               # noqa: E402

OUT_DD = os.path.expanduser("~/parflow-runs/w4b1dd")              # X0's archive and checkpoints (read only)
ROWS = (17, 21, 254)
FACTORS = (1.0, 0.1, 0.01, 0.001)
PERTURB = ("dt", "dtp")
PSI_IN_TOL, V_IN_TOL, PSI_OUT_DIV = 1e-10, 1e-12, 1e-9            # prereg §2.3: the same-input divergence thresholds
R_TOL, R_FLOOR = 1e-10, 1e-12
X4_ROW17 = dict(divergence_it=4, spread_mm=0.086791)              # prereg §3 H2: the f = 1 row-17 consistency check
NAME_RUNG = re.compile(r"a(\d+)(?:d\d+)?$")                       # c<k>[r<n>]a<a>[d<m>] -> the ladder rung


def ftag(f):
    return f"f{f:g}"


def tag(row, f, p):
    return f"r{row}_{ftag(f)}_{p}"


# ---- pure readers and rules (tested without ParFlow) -----------------------------------------------------------------
def rung_of(run_name):
    m = NAME_RUNG.search(str(run_name))
    return int(m.group(1)) if m else None


def expected_tol(rung, cfg_tol, factor):
    """The ResidualTol a rung writes: the rung's own value (rung 2: 1e-5) or cfg.tol, times the factor (M19)."""
    return ph.ladder_settings(int(rung), 1.0, cfg_tol, 3, factor)[1]


def pair_spread(rec_a, rec_b, psi_in_tol=PSI_IN_TOL, v_in_tol=V_IN_TOL, out_div=PSI_OUT_DIV):
    """Prereg §2.3 H2: the (dt, dt') pair iterate by iterate -- the input agreement (far pressures, V_mid, accepted
    exchange) and the output difference (far pressures) -- and the SAME-INPUT DIVERGENCE: the first iterate whose output
    differs by more than `out_div` while its inputs agree within the thresholds. Iterates after the first input
    disagreement are not readings (the pair has already separated). no_reading when the pair never diverges."""
    per, first, inputs_differ = [], None, None
    for j in range(min(len(rec_a), len(rec_b))):
        x, y = rec_a[j], rec_b[j]
        dpsi_in = max((abs(u - v) for s in x["Psi_in"] for u, v in zip(x["Psi_in"][s], y["Psi_in"][s])), default=0.0)
        dpsi_out = max((abs(u - v) for s in x["Psi_out"] for u, v in zip(x["Psi_out"][s], y["Psi_out"][s])), default=0.0)
        dv_in = max((abs(u - v) for u, v in zip(x["V_mid_in"], y["V_mid_in"])), default=0.0)
        dacc = max((abs(u - v) for u, v in zip(x["accepted"], y["accepted"])), default=0.0)
        same = bool(dpsi_in <= psi_in_tol and dv_in <= v_in_tol)
        div = bool(dpsi_out > out_div)
        per.append(dict(it=j, dpsi_in_m=float(dpsi_in), dv_in_m3=float(dv_in), daccepted_m3_per_d=float(dacc), dpsi_out_mm=float(dpsi_out * 1e3),
                        same_input=same, diverged=div, resid_a=float(x["resid_max"]), resid_b=float(y["resid_max"])))
        if not same:
            inputs_differ = j if inputs_differ is None else inputs_differ
            break
        if div and first is None:
            first = j
            break
    spread = per[first]["dpsi_out_mm"] if first is not None else 0.0
    return dict(divergence_it=first, spread_mm=float(spread), no_reading=bool(first is None), inputs_differ_first=inputs_differ,
                compared=len(per), per_it=per, len_a=len(rec_a), len_b=len(rec_b))


def b0_clauses(rec0, z0, row, rec1, z1, native0=None, native1=None, tol=R_TOL, floor=R_FLOOR):
    """Prereg §3 B0 on in-memory inputs: X0's retained attempt (records of `row`, series z0) against the one-chunk
    replay (records of its row 1, series z1): the iterate count and flag, every iterate's scaled residual, the row's end
    V_seg / exchange_wet / network_inflow, the host run names, and every host run's native step table
    (t, nni, ret per step; {run_name: steps} on both sides, None = no native record, equal when both are None)."""
    a = dg.records_by_row(rec0).get(row, {})
    ra = a[max(a)] if a else []
    b = dg.records_by_row(rec1).get(1, {})
    rb = b[max(b)] if b else []
    out = dict(iters=(len(ra), len(rb)), iters_equal=bool(len(ra) == len(rb) and ra),
               flag=(bool(z0["fb_flag"][row]), bool(z1["fb_flag"][1])))
    out["flag_equal"] = out["flag"][0] == out["flag"][1]
    res_bad = [j for j, (x, y) in enumerate(zip(ra, rb)) if abs(x["resid_max"] - y["resid_max"]) > max(tol * abs(x["resid_max"]), floor)]
    out["resid_max_abs_diff"] = float(max((abs(x["resid_max"] - y["resid_max"]) for x, y in zip(ra, rb)), default=0.0))
    out["resid_equal"] = bool(not res_bad and out["iters_equal"])
    ser = {}
    for k in ("V_seg", "exchange_wet", "network_inflow"):
        x, y = np.asarray(z0[k], float)[row], np.asarray(z1[k], float)[1]
        d = np.abs(x - y)
        ser[k] = dict(max_abs_diff=float(np.max(d)), pass_=bool(np.all(d <= np.maximum(tol * np.abs(x), floor))))
    out["series"] = ser
    names_a = [(r.get("host") or {}).get("run_name") for r in ra]
    names_b = [(r.get("host") or {}).get("run_name") for r in rb]
    out["names"] = dict(ref=names_a, new=names_b, equal=bool(names_a == names_b))
    nat_bad = []
    for n in names_a:
        s0 = (native0 or {}).get(n)
        s1 = (native1 or {}).get(n)
        if s0 is None and s1 is None:
            continue
        key = lambda st: [(s["t"], s["nni"], s["ret"]) for s in (st or [])]
        if key(s0) != key(s1):
            nat_bad.append(dict(run=n, ref=key(s0), new=key(s1)))
    out["native"] = dict(compared=len(names_a), bad=nat_bad[:10], n_bad=len(nat_bad), equal=bool(not nat_bad))
    out["pass_"] = bool(out["iters_equal"] and out["flag_equal"] and out["resid_equal"] and all(v["pass_"] for v in ser.values())
                        and out["names"]["equal"] and out["native"]["equal"])
    return out


def b1_clauses(natives, factor, cfg_tol, pfidb_ref=None, pfidb_new=None, rel=1e-12):
    """Prereg §3 B1 on in-memory inputs: `natives` = {run_name: the kinsol_native summary}; every native step's fnormtol
    = the rung's tol x factor; the pfidbs ({name: {key: value}} on both sides, by run name) equal on every Solver.* key at
    factor 1, and differ on Solver.Nonlinear.ResidualTol only at factor < 1 (by the factor)."""
    bad_tol, checked = [], 0
    for name, nat in natives.items():
        if not nat:
            bad_tol.append(dict(run=name, why="no native record"))
            continue
        rung = rung_of(name)
        exp = expected_tol(rung if rung is not None else 0, cfg_tol, factor)
        for ft in nat["fnormtol"]:
            checked += 1
            if abs(ft - exp) > rel * exp:
                bad_tol.append(dict(run=name, rung=rung, fnormtol=ft, expected=exp))
    out = dict(steps_checked=checked, bad_tol=bad_tol[:10], n_bad_tol=len(bad_tol), tol_pass=bool(not bad_tol and checked > 0))
    bad_keys = []
    if pfidb_ref is not None and pfidb_new is not None:
        for name in pfidb_new:
            if name not in pfidb_ref:
                bad_keys.append(dict(run=name, why="no reference pfidb"))
                continue
            A, B = pfidb_ref[name], pfidb_new[name]
            diff = sorted(k for k in set(A) | set(B) if A.get(k) != B.get(k))
            solver_diff = [k for k in diff if k.startswith("Solver.")]
            if factor == 1.0:
                if solver_diff:
                    bad_keys.append(dict(run=name, solver_diff=solver_diff))
            else:
                if solver_diff != ["Solver.Nonlinear.ResidualTol"]:
                    bad_keys.append(dict(run=name, solver_diff=solver_diff))
                else:
                    r = float(B["Solver.Nonlinear.ResidualTol"]) / float(A["Solver.Nonlinear.ResidualTol"])
                    if abs(r - factor) > rel * factor:
                        bad_keys.append(dict(run=name, ratio=r))
            other = [k for k in diff if not k.startswith("Solver.")]
            if other:
                bad_keys.append(dict(run=name, other_diff=other))
        out["pfidb_pass"] = bool(not bad_keys)
    else:
        out["pfidb_pass"] = None
    out["bad_keys"] = bad_keys[:10]
    out["pass_"] = bool(out["tol_pass"] and out["pfidb_pass"] is not False)
    return out


def decision(h2, h1):
    """Prereg §3, the decision reading. Precedence (fixed before Y0 is read, prereg §7 deviation 2): 'infeasible' first
    (a spread at a tolerance the host did not meet is not a reading of that tolerance), then 'host-tolerance-sensitive'
    / 'not resolved by the host tolerance' on the rows whose f = 1 pair diverges, else 'no reading'.
    h2 = {row: dict(divergent_f1, held)}; h1 = {row: dict(infeasible_at_le_001=bool)}."""
    rows = sorted(h2)
    if rows and all(h1.get(r, {}).get("infeasible_at_le_001") for r in rows):
        return dict(reading="infeasible", divergent_rows=[r for r in rows if h2[r]["divergent_f1"]], held_rows=[])
    div = [r for r in rows if h2[r]["divergent_f1"]]
    held = [r for r in div if h2[r]["held"]]
    not_held = [r for r in div if not h2[r]["held"]]
    if len(div) < 2:
        return dict(reading="no reading", divergent_rows=div, held_rows=held)
    if len(held) >= 2:
        return dict(reading="host-tolerance-sensitive", divergent_rows=div, held_rows=held)
    if len(not_held) >= 2:
        return dict(reading="not resolved by the host tolerance", divergent_rows=div, held_rows=held)
    return dict(reading="no reading", divergent_rows=div, held_rows=held)


# ---- the runs -------------------------------------------------------------------------------------------------------
def _save(out, tg, entry):
    res = w.load(out, "W4b1dt") or {}
    res[tg] = entry
    w.dump(out, "W4b1dt", res)


def row_steps(out_dd, row):
    """(t_start, dt = the archived retained dt, dt' = X0's timestamp difference, or the next double if equal)."""
    t = dg._x0_times(out_dd)
    rec0 = dg.load_iterates(os.path.join(out_dd, dg.SRC_TAG))["records"]
    dt = dg.schedule_from_records(rec0, [row])[0]
    dtp = float(t[row] - t[row - 1])
    if dtp == dt:
        dtp = float(np.nextafter(dt, np.inf))
    return float(t[row - 1]), float(dt), dtp


def natives_in_dir(wd):
    return {os.path.basename(p).replace(".out.kinsol.log", ""): pf_logs.kinsol_native(p) for p in sorted(glob.glob(os.path.join(wd, "*.out.kinsol.log")))}


def steps_in_dir(wd, names):
    return {n: (pf_logs.kinsol_steps(os.path.join(wd, f"{n}.out.kinsol.log")) or None) for n in names}


def pfidbs_in_dir(wd, names):
    return {n: pf_logs.read_pfidb(os.path.join(wd, f"{n}.pfidb")) for n in names if os.path.exists(os.path.join(wd, f"{n}.pfidb"))}


def _replay_one(out, out_dd, row, f, p, log=print):
    cfg, kind, S = dg._cfg()
    ck = dg._ck(out_dd, row)
    t0, dt, dtp = row_steps(out_dd, row)
    d = dt if p == "dt" else dtp
    tg = tag(row, f, p)
    moved = dg._fresh_dir(out, tg)
    rp = dict(row=int(row), factor=float(f), perturbation=p, dt=float(d), dt_archived=dt, dt_perturbed=dtp, t_start=t0, t_end=float(t0 + d),
              host_k=ck.get("host_k"), superseded_dir=(None if moved is None else os.path.basename(moved)), feedback=dict(w.FEEDBACK_1D, on_limit="flag"))
    t_wall = time.perf_counter()
    try:
        one = w.pair(out, tg, cfg, kind, S, log, control=False, refine=1.0, submodel_dt_frac=1.0 / 64, mapping="layers", elevation=True,
                     profile="discrete", feedback=dict(w.FEEDBACK_1D, on_limit="flag"), archive_iterates=True, start=ck,
                     src_dir=os.path.join(out_dd, dg.SRC_TAG), schedule=[d], t_end=float(t0 + d), host_tol_factor=f)
        one["infeasible"] = None
    except RuntimeError as err:                                   # prereg §2.2: a host stalled on every rung is a registered outcome
        one = dict(coupled=None, infeasible=str(err), natives=natives_in_dir(os.path.join(out, tg)))
        log(f"    {tg}: INFEASIBLE -- {err}")
    one["replay"] = rp
    one["wall_s"] = time.perf_counter() - t_wall
    _save(out, tg, one)
    return one


def gate_Y0(out, out_dd=OUT_DD):
    for row in ROWS:
        for p in PERTURB:
            _replay_one(out, out_dd, row, 1.0, p)


def gate_Y1(out, out_dd=OUT_DD):
    for row in ROWS:
        for f in FACTORS[1:]:
            _replay_one(out, out_dd, row, f, "dt")


def gate_Y2(out, out_dd=OUT_DD):
    for row in ROWS:
        for f in FACTORS[1:]:
            _replay_one(out, out_dd, row, f, "dtp")


# ---- the summary ----------------------------------------------------------------------------------------------------
def _records(out, tg):
    wd = os.path.join(out, tg)
    if not os.path.exists(os.path.join(wd, "iterates.json")):
        return None, None
    return dg.load_iterates(wd)["records"], np.load(os.path.join(wd, "coupled.npz"), allow_pickle=True)


def replay_reading(out, tg, summ):
    """Prereg §2.3, per replay: the iterate history, the final residual, the flag, the chunk's books, the end inventories,
    every host run's native summary, the fnormtol seen, the rungs, the wall."""
    e = summ.get(tg) or {}
    rec, z = _records(out, tg)
    if rec is None:
        return dict(missing=True, infeasible=e.get("infeasible"), natives=e.get("natives"), replay=e.get("replay"), wall_s=e.get("wall_s"))
    by = dg.records_by_row(rec).get(1, {})
    rs = by[max(by)] if by else []
    L = json.loads(str(z["coupler_ledger"]))
    dt = float(np.diff(z["times"])[0])
    hosts = {(r.get("host") or {}).get("run_name"): (r.get("host") or {}) for r in rs}
    natives = {n: h.get("native") for n, h in hosts.items()}
    return dict(replay=e.get("replay"), infeasible=e.get("infeasible"), wall_s=e.get("wall_s"),
                history=[float(r["resid_max"]) for r in rs], final=float(rs[-1]["resid_max"]) if rs else None, iters=len(rs),
                flagged=bool(z["fb_flag"][1]), converged=bool(not z["fb_flag"][1]), limiting_last=(rs[-1]["limiting"] if rs else None),
                exchange_m3=float(z["exchange_rate"][1] * dt), exchange_wet_m3=float(z["exchange_wet"][1] * dt), capture_m3=float(L["pending"]),
                delivered_m3=float(z["network_inflow"][1]), return_m3=float(z["return_rate"][1] * dt), spill_m3=float(z["spill"][1]),
                runoff_m3=float(z["runoff_rate"][1] * dt), V_end_m3=float(z["V_seg"][1].sum()), pending_end_m3=float(L["pending"]), pending0_m3=float(L["pending0"]),
                natives=natives, rungs={n: h.get("rung") for n, h in hosts.items()}, tol_used={n: h.get("tol_used") for n, h in hosts.items()},
                fnormtol=sorted({ft for nat in natives.values() if nat for ft in nat["fnormtol"]}),
                native_totals=dict(steps=int(sum((nat or {}).get("steps", 0) for nat in natives.values())),
                                   nni_total=int(sum((nat or {}).get("nni_total", 0) for nat in natives.values())),
                                   nni_max=int(max(((nat or {}).get("nni_max", 0) for nat in natives.values()), default=0)),
                                   step_tol_stops=int(sum((nat or {}).get("step_tol_stops", 0) for nat in natives.values())),
                                   failures=int(sum((nat or {}).get("failures", 0) for nat in natives.values())),
                                   rung_max=int(max((v for v in (h.get("rung") for h in hosts.values()) if v is not None), default=0))),
                p1_signature=bool(any((h.get("rung") or 0) >= 1 for h in hosts.values())))


def evaluate(out, out_dd=OUT_DD):
    cfg, kind, S = dg._cfg()
    g = dict(prereg="docs/plans/2026-10-01-W4b-1d-tol-host-tolerance-prereg.md", out=out, x0=os.path.join(out_dd, dg.SRC_TAG), rows=list(ROWS), factors=list(FACTORS))
    summ = w.load(out, "W4b1dt") or {}
    x0_dir = os.path.join(out_dd, dg.SRC_TAG)
    rec0 = dg.load_iterates(x0_dir)["records"]
    z0 = np.load(os.path.join(x0_dir, "coupled.npz"), allow_pickle=True)
    # the readings of every replay
    g["readings"] = {tg: replay_reading(out, tg, summ) for row in ROWS for f in FACTORS for p in PERTURB for tg in [tag(row, f, p)]}
    g["steps"] = {str(row): dict(zip(("t_start", "dt", "dtp"), row_steps(out_dd, row))) for row in ROWS}
    # B0
    g["B0"] = {}
    for row in ROWS:
        tg = tag(row, 1.0, "dt")
        rec1, z1 = _records(out, tg)
        if rec1 is None:
            g["B0"][str(row)] = dict(pass_=False, missing=True)
            continue
        names = [(r.get("host") or {}).get("run_name") for r in rec1]
        g["B0"][str(row)] = b0_clauses(rec0, z0, row, rec1, z1, steps_in_dir(x0_dir, names), steps_in_dir(os.path.join(out, tg), names))
    g["B0"]["pass_"] = bool(all(v.get("pass_") for k, v in g["B0"].items() if k != "pass_"))
    # B1
    g["B1"] = {}
    for row in ROWS:
        for f in FACTORS:
            for p in PERTURB:
                tg = tag(row, f, p)
                wd = os.path.join(out, tg)
                if not os.path.exists(wd):
                    g["B1"][tg] = dict(pass_=False, missing=True)
                    continue
                nat = natives_in_dir(wd)
                g["B1"][tg] = b1_clauses(nat, f, cfg.tol, pfidbs_in_dir(x0_dir, list(nat)), pfidbs_in_dir(wd, list(nat)))
    g["B1"]["pass_"] = bool(all(v.get("pass_") for k, v in g["B1"].items() if k != "pass_"))
    # H1
    g["H1"] = {}
    for row in ROWS:
        base = g["readings"][tag(row, 1.0, "dt")]
        per_f = {}
        for f in FACTORS:
            r = g["readings"][tag(row, f, "dt")]
            per_f[ftag(f)] = dict(final=r.get("final"), iters=r.get("iters"), converged=r.get("converged"), flagged=r.get("flagged"), history=r.get("history"),
                                  native_totals=r.get("native_totals"), p1_signature=bool(r.get("p1_signature")) or bool(r.get("infeasible")), infeasible=r.get("infeasible"),
                                  wall_s=r.get("wall_s"), exchange_m3=r.get("exchange_m3"), capture_m3=r.get("capture_m3"), runoff_m3=r.get("runoff_m3"), V_end_m3=r.get("V_end_m3"))
        g["H1"][str(row)] = dict(per_factor=per_f, baseline_converged=base.get("converged"),
                                 p1_at_0001=bool(per_f["f0.001"]["p1_signature"]),
                                 infeasible_at_le_001=bool(per_f["f0.01"]["p1_signature"] and per_f["f0.001"]["p1_signature"]),
                                 p2_converges_at_le_001=bool(per_f["f0.01"]["converged"] or per_f["f0.001"]["converged"]))
    g["H1"]["P_1"] = dict(held=bool(any(v["p1_at_0001"] for k, v in g["H1"].items() if k.isdigit())), per_row={k: v["p1_at_0001"] for k, v in g["H1"].items() if k.isdigit()})
    g["H1"]["P_2"] = {str(r): g["H1"][str(r)]["p2_converges_at_le_001"] for r in (21, 254)}
    # H2
    g["H2"] = {}
    for row in ROWS:
        per_f = {}
        for f in FACTORS:
            ra, _ = _records(out, tag(row, f, "dt"))
            rb, _ = _records(out, tag(row, f, "dtp"))
            per_f[ftag(f)] = pair_spread(ra, rb) if (ra is not None and rb is not None) else dict(missing=True, no_reading=True, spread_mm=None, divergence_it=None)
        s1 = per_f["f1"]
        divergent = bool(not s1.get("no_reading"))
        held = bool(divergent and all(per_f[ftag(f)].get("spread_mm") is not None and per_f[ftag(f)]["spread_mm"] <= 0.1 * s1["spread_mm"] for f in (0.01, 0.001)))
        ent = dict(per_factor={k: {kk: vv for kk, vv in v.items() if kk != "per_it"} for k, v in per_f.items()}, per_it={k: v.get("per_it") for k, v in per_f.items()},
                   divergent_f1=divergent, held=held)
        if row == 17 and divergent:                               # the consistency check against X4 (A_tight's row 17, iterates 0-4)
            rb, _ = _records(out, tag(row, 1.0, "dtp"))
            at = dg.records_by_row(dg.load_iterates(os.path.join(out_dd, "A_tight"))["records"], 16).get(17, {})
            ra_t = at[max(at)] if at else []
            n = min(5, len(rb), len(ra_t))
            diff = max((abs(rb[j]["resid_max"] - ra_t[j]["resid_max"]) for j in range(n)), default=None)
            ent["x4_check"] = dict(compared=n, resid_max_abs_diff=diff, pass_=bool(n == 5 and diff is not None and diff <= R_TOL * max(1.0, ra_t[4]["resid_max"]) and
                                                                                   s1["divergence_it"] == X4_ROW17["divergence_it"] and abs(s1["spread_mm"] - X4_ROW17["spread_mm"]) <= 1e-5),
                                   divergence_it=s1["divergence_it"], spread_mm=s1["spread_mm"], expected=X4_ROW17)
        g["H2"][str(row)] = ent
    g["H2"]["prediction"] = dict(per_row={str(r): g["H2"][str(r)]["held"] for r in ROWS}, divergent_rows=[r for r in ROWS if g["H2"][str(r)]["divergent_f1"]])
    g["decision"] = decision({r: g["H2"][str(r)] for r in ROWS}, {r: g["H1"][str(r)] for r in ROWS})
    w.dump(out, "W4b1dt_gates", g)
    return g


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gates", default="Y0")
    ap.add_argument("--out", default=os.path.expanduser("~/parflow-runs/w4b1dt"))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    for g in a.gates.split(","):
        g = g.strip()
        print(f"=== {g} start {time.strftime('%H:%M:%S')} ===", flush=True)
        if g == "Y0":
            gate_Y0(a.out)
        elif g == "Y1":
            gate_Y1(a.out)
        elif g == "Y2":
            gate_Y2(a.out)
        elif g == "W4b1dt_summary":
            evaluate(a.out)
        else:
            raise SystemExit(f"unknown gate {g}")
        print(f"=== {g} done {time.strftime('%H:%M:%S')} ===", flush=True)


if __name__ == "__main__":
    main()
