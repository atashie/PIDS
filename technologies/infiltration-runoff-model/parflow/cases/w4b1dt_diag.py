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
import collections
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
NAME_PARTS = re.compile(r"^c(\d+)(?:r(\d+))?a(\d+)(?:d(\d+))?$")    # (chunk, restores, rung, dump retry)


def ftag(f):
    return f"f{f:g}"


def tag(row, f, p):
    return f"r{row}_{ftag(f)}_{p}"


# ---- pure readers and rules (tested without ParFlow) -----------------------------------------------------------------
def rung_of(run_name):
    m = NAME_RUNG.search(str(run_name))
    return int(m.group(1)) if m else None


def name_parts(run_name):
    m = NAME_PARTS.match(str(run_name))
    return None if not m else dict(k=int(m.group(1)), r=int(m.group(2) or 0), a=int(m.group(3)), d=int(m.group(4) or 0))


def names_repeat(names_ref, names_new):
    """Prereg §7 deviation 3: a checkpoint replay restarts the host's restore counter at the chunk start, so the retained
    attempt's run names repeat X0's UP TO A CONSTANT OFFSET of the restore index (the discarded attempts' restores):
    c0020a0 ... c0020r7a0 against X0's c0020r16a0 ... c0020r23a0. Equal when the chunk, rung and dump-retry parts agree
    position by position and the restore offset is the same at every position. Returns (equal, offset)."""
    if len(names_ref) != len(names_new) or not names_ref:
        return False, None
    if names_ref == names_new:
        return True, 0
    pa, pb = [name_parts(n) for n in names_ref], [name_parts(n) for n in names_new]
    if any(x is None for x in pa) or any(x is None for x in pb):
        return False, None
    off = pa[0]["r"] - pb[0]["r"]
    ok = all(x["k"] == y["k"] and x["a"] == y["a"] and x["d"] == y["d"] and x["r"] - y["r"] == off for x, y in zip(pa, pb))
    return bool(ok), (int(off) if ok else None)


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


def b0_clauses(rec0, z0, row, rec1, z1, native0=None, native1=None, tol=R_TOL, floor=R_FLOOR, require_native=True):
    """Prereg §3 B0 on in-memory inputs: X0's retained attempt (records of `row`, series z0) against the one-chunk
    replay (records of its row 1, series z1): the iterate count and flag, every iterate's scaled residual, the row's end
    V_seg / exchange_wet / network_inflow, the host run names, and every host run's native step table
    (t, nni, ret per step; LISTS of step tables in run order on both sides -- prereg §7 deviation 3: paired by position,
    not by name -- None = no native record, equal when both are None). `require_native` (Codex W4b-1d-tol review
    finding 4, prereg §7 deviation 11): every retained host run on BOTH sides must carry a non-empty step table for the
    clause to pass (`native.complete`); the mock tests, whose host writes no KINSOL log, pass False explicitly."""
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
    eq, off = names_repeat(names_a, names_b)
    out["names"] = dict(ref=names_a, new=names_b, equal=eq, restore_offset=off, identical=bool(names_a == names_b))
    nat_bad, n_cmp = [], 0
    key = lambda st: [(s["t"], s["nni"], s["ret"]) for s in (st or [])]
    for i, n in enumerate(names_a):                              # positional: the i-th host run of the retained attempt on both sides
        s0 = (native0 or [None] * len(names_a))[i] if i < len(native0 or []) else None
        s1 = (native1 or [None] * len(names_b))[i] if i < len(native1 or []) else None
        if s0 is None and s1 is None:
            continue
        n_cmp += 1
        if key(s0) != key(s1):
            nat_bad.append(dict(run=n, new_run=(names_b[i] if i < len(names_b) else None), ref=key(s0), new=key(s1)))
    complete = bool(names_a and len(native0 or []) == len(names_a) == len(native1 or []) == len(names_b)
                    and all(s for s in native0) and all(s for s in native1))
    out["native"] = dict(compared=n_cmp, runs=len(names_a), bad=nat_bad[:10], n_bad=len(nat_bad), equal=bool(not nat_bad), complete=complete,
                         steps=(int(sum(len(s or []) for s in (native0 or []))), int(sum(len(s or []) for s in (native1 or [])))))
    out["pass_"] = bool(out["iters_equal"] and out["flag_equal"] and out["resid_equal"] and all(v["pass_"] for v in ser.values())
                        and out["names"]["equal"] and out["native"]["equal"] and (complete or not require_native))
    return out


LADDER_KEYS = ("Solver.Nonlinear.ResidualTol", "TimeStep.InitialStep", "TimeStep.MinStep", "Solver.MaxConvergenceFailures")   # the keys the ladder / a dump retry set
SOURCE_KEY = "Solver.EvapTrans.FileName"                                                                                     # carries the restore index (deviation 4)


def native_totals(steps_by_run):
    """The native work over {run_name: [kinsol_steps records] | None}: runs, runs with a parsed step, steps, Newton total /
    max per step, step-tolerance stops (return 3), failures (returns other than 1 / 2), the return-code counts, the rung
    maximum over the runs with steps. Codex W4b-1d-tol review finding 3 (prereg §7 deviation 9): computed over an
    EXPLICIT scope -- the retained runs or every log of the replay directory -- never mixed."""
    st = {n: list(v or []) for n, v in steps_by_run.items()}
    allsteps = [x for v in st.values() for x in v]
    return dict(runs=len(st), runs_with_steps=int(sum(1 for v in st.values() if v)), steps=len(allsteps),
                nni_total=int(sum(x["nni"] for x in allsteps)), nni_max=int(max((x["nni"] for x in allsteps), default=0)),
                step_tol_stops=int(sum(1 for x in allsteps if x["ret"] == 3)), failures=int(sum(1 for x in allsteps if x["ret"] not in pf_logs.KINSOL_OK)),
                rung_max=int(max((rung_of(n) or 0 for n, v in st.items() if v), default=0)),
                returns={str(c): k for c, k in sorted(collections.Counter(x["ret"] for x in allsteps).items())})


def ladder_expectations(A, rung, dump, cfg_tol, factor, ref_rung=(0, 0)):
    """The ladder keys' expected values for a replay run on (rung, dump retry) given its reference pfidb `A` (the paired
    X0 run), read from the host's own rule (`ph.ladder_settings`, `build_host_run`, the dump retry's x 0.8): the
    residual tolerance, the first step rnd(step / div) x 0.8^m, the minimum step rnd(first step x 1e-3), the failure
    budget. The first / minimum step need the reference on rung 0 without a dump retry (its InitialStep = rnd(dt0));
    otherwise they are None (not checked, reported)."""
    s0 = float(A["TimeStep.InitialStep"])
    mf0 = int(float(A.get("Solver.MaxConvergenceFailures", 3)))
    d0, tol_a, mf = ph.ladder_settings(int(rung), s0, cfg_tol, mf0, factor)
    exp = {"Solver.Nonlinear.ResidualTol": float(tol_a), "Solver.MaxConvergenceFailures": int(mf)}
    if tuple(ref_rung) == (0, 0):
        step = ph.rnd(d0 * 0.8 ** int(dump))
        exp["TimeStep.InitialStep"] = float(step)
        exp["TimeStep.MinStep"] = float(ph.rnd(step * 1e-3))
    else:
        exp["TimeStep.InitialStep"] = exp["TimeStep.MinStep"] = None
    return exp


def b1_clauses(steps, factor, cfg_tol, pfidb_ref=None, pfidb_new=None, rel=1e-12, expected_runs=None, ref_names=None, require_evidence=True):
    """Prereg §3 B1 on in-memory inputs, as corrected for the Codex W4b-1d-tol review's finding 4 (prereg §7 deviation
    10 -- the landed clause counted each run's DISTINCT fnormtol values, accepted empty evidence, exempted the rung keys
    instead of validating them and compared the retained runs' pfidbs only).
    `steps` = {run_name: [kinsol_steps records] | None} for EVERY native log of the replay directory (the retained runs,
    the failed ladder rungs, the dump retries): every step must carry `fnormtol used` = the run's rung tol x factor
    (rung 2's own 1e-5 included); `steps_checked` counts REAL steps; `expected_runs` (the host runs the iterate records
    name) must each have a non-empty table. A run without a parsed step that is not expected (an aborted rung's
    truncated log) is reported in `empty_logs`, not a failure.
    `pfidb_ref` = X0's retained runs' pfidbs IN ORDER (a list of dicts; `ref_names` their run names, rung 0 assumed
    without them), `pfidb_new` = {run_name: dict} for EVERY pfidb of the replay directory. A replay run
    c<k>[r<n>]a<a>[d<m>] pairs with the reference run at restore index n (X0's restores of a chunk differ on
    `Solver.EvapTrans.FileName` only; a run beyond the reference's count pairs with the reference's last, reported).
    The pair must agree on every key but the source file's name (deviation 4, reported) and the LADDER_KEYS, which are
    validated against the host's own ladder rule (`ladder_expectations`): the tolerance to `rel`, the first and minimum
    step within one BASE unit (the carried step is known to rnd), the failure budget exactly. `require_evidence`: an
    empty step set, or empty pfidb sets when given, fails (the mock tests pass False explicitly)."""
    steps = {n: v for n, v in (steps or {}).items()}
    for n in (expected_runs or []):
        steps.setdefault(n, None)
    bad_tol, missing_fnormtol, missing_logs, empty_logs, checked, runs_checked = [], [], [], [], 0, 0
    for name, st in steps.items():
        if not st:
            (missing_logs if name in (expected_runs or []) else empty_logs).append(name)
            continue
        runs_checked += 1
        rung = rung_of(name)
        exp = expected_tol(rung if rung is not None else 0, cfg_tol, factor)
        for j, x in enumerate(st):
            checked += 1
            if x.get("fnormtol") is None:
                missing_fnormtol.append(dict(run=name, step=j, t=x.get("t")))
            elif abs(x["fnormtol"] - exp) > rel * exp:
                bad_tol.append(dict(run=name, step=j, rung=rung, fnormtol=x["fnormtol"], expected=exp))
    out = dict(steps_checked=int(checked), runs_checked=int(runs_checked), runs=len(steps), bad_tol=bad_tol[:10], n_bad_tol=len(bad_tol),
               missing_fnormtol=missing_fnormtol[:10], n_missing_fnormtol=len(missing_fnormtol), missing_logs=missing_logs, empty_logs=empty_logs)
    out["tol_pass"] = bool(not bad_tol and not missing_fnormtol and not missing_logs and (checked > 0 or not require_evidence))
    bad_keys, source_names, rung_changes, missing_pfidbs, beyond = [], [], [], [], []
    if pfidb_ref is not None and pfidb_new is not None:
        ref = list(pfidb_ref)
        new = dict(pfidb_new)
        missing_pfidbs = [n for n in (expected_runs or []) if n not in new]
        if require_evidence and (not ref or not new):
            bad_keys.append(dict(why="no pfidbs", ref=len(ref), new=len(new)))
        for name in sorted(new, key=lambda n: tuple((name_parts(n) or {}).get(k, -1) for k in ("r", "a", "d"))):
            B = new[name]
            parts = name_parts(name)
            if parts is None or not ref:
                bad_keys.append(dict(run=name, why="unparsed run name" if parts is None else "no reference"))
                continue
            i = parts["r"]
            if i >= len(ref):
                beyond.append(name)
            A = ref[min(i, len(ref) - 1)]
            rp = name_parts(ref_names[min(i, len(ref) - 1)]) if ref_names else None
            ref_rung = ((rp or {}).get("a", 0), (rp or {}).get("d", 0))
            exp = ladder_expectations(A, parts["a"], parts["d"], cfg_tol, factor, ref_rung)
            diff = sorted(k for k in set(A) | set(B) if A.get(k) != B.get(k))
            other = [k for k in diff if k not in LADDER_KEYS and k != SOURCE_KEY]
            if other:
                bad_keys.append(dict(run=name, other_diff=other[:10], values={k: (A.get(k), B.get(k)) for k in other[:10]}))
            if SOURCE_KEY in diff:
                source_names.append(dict(run=name, ref=A.get(SOURCE_KEY), new=B.get(SOURCE_KEY)))
            vals, ok = {}, True
            for k in LADDER_KEYS:
                e = exp.get(k)
                got = B.get(k)
                if e is None:
                    vals[k] = dict(ref=A.get(k), new=got, expected=None, ok=None)
                    continue
                if got is None:
                    good = False
                elif k == "Solver.MaxConvergenceFailures":
                    good = int(float(got)) == int(e)
                elif k == "Solver.Nonlinear.ResidualTol":
                    good = abs(float(got) - e) <= rel * e
                else:
                    good = abs(float(got) - e) <= ph.BASE * (1 + 1e-9)
                vals[k] = dict(ref=A.get(k), new=got, expected=e, ok=bool(good))
                ok = ok and good
            if not ok:
                bad_keys.append(dict(run=name, rung=parts["a"], dump_retry=parts["d"], ladder_values={k: v for k, v in vals.items() if v["ok"] is False}))
            changed = {k: v for k, v in vals.items() if k in diff}
            if changed:
                rung_changes.append(dict(run=name, rung=parts["a"], dump_retry=parts["d"], paired_with=min(i, len(ref) - 1), values=changed))
        out["pfidb_pass"] = bool(not bad_keys and not missing_pfidbs)
    else:
        out["pfidb_pass"] = None
    out["bad_keys"] = bad_keys[:10]
    out["n_bad_keys"] = len(bad_keys)
    out["missing_pfidbs"] = missing_pfidbs
    out["beyond_reference"] = beyond
    out["source_file_names"] = source_names[:10]
    out["n_source_file_names"] = len(source_names)
    out["rung_changes"] = rung_changes[:20]
    out["n_rung_changes"] = len(rung_changes)
    out["pfidbs_compared"] = len(pfidb_new or {}) if pfidb_new is not None else 0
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


def steps_all_in_dir(wd):
    """{run_name: [kinsol_steps records]} for EVERY native log of a replay directory (the retained runs, the failed
    ladder rungs, the dump retries, an aborted rung's truncated log)."""
    return {os.path.basename(p).replace(".out.kinsol.log", ""): pf_logs.kinsol_steps(p) for p in sorted(glob.glob(os.path.join(wd, "*.out.kinsol.log")))}


def pfidbs_all_in_dir(wd):
    return {os.path.basename(p)[:-len(".pfidb")]: pf_logs.read_pfidb(p) for p in sorted(glob.glob(os.path.join(wd, "*.pfidb")))}


def pair_native_inputs(wa, ra, wb, rb, it):
    """Codex W4b-1d-tol review finding 2 (prereg §7 deviation 13): what the two replays' host runs at iterate `it` were
    actually given and did -- the retained run names (rung / dump retry), their first steps, the maximum absolute
    differences of the source field (`Solver.EvapTrans.FileName`), the restart pressure (`ICPressure.FileName`) and
    the end pressure (`press.00001`) in the fields' own units [m or m/d], and whether the native paths differ (the names,
    or the step tables' (t, return) sequences). The field differences are None without the PFB reader."""
    na, nb = (ra[it].get("host") or {}).get("run_name"), (rb[it].get("host") or {}).get("run_name")
    out = dict(it=int(it), runs=(na, nb), parts=(name_parts(na or ""), name_parts(nb or "")), same_run_name=bool(na == nb))
    try:
        da, db = pf_logs.read_pfidb(os.path.join(wa, f"{na}.pfidb")), pf_logs.read_pfidb(os.path.join(wb, f"{nb}.pfidb"))
    except (FileNotFoundError, TypeError):
        out.update(first_step=None, source_max_abs_diff=None, ic_max_abs_diff=None, end_pressure_max_abs_diff=None, path_equal=None)
        return out
    out["first_step"] = (da.get("TimeStep.InitialStep"), db.get("TimeStep.InitialStep"))
    sa, sb = pf_logs.kinsol_steps(os.path.join(wa, f"{na}.out.kinsol.log")), pf_logs.kinsol_steps(os.path.join(wb, f"{nb}.out.kinsol.log"))
    out["path_equal"] = bool([(x["t"], x["ret"]) for x in sa] == [(x["t"], x["ret"]) for x in sb])
    out["steps"] = (len(sa), len(sb))
    try:
        from parflow.tools.io import read_pfb
    except ImportError:
        out.update(source_max_abs_diff=None, ic_max_abs_diff=None, end_pressure_max_abs_diff=None)
        return out
    def mad(fa, fb):
        try:
            return float(np.max(np.abs(read_pfb(fa) - read_pfb(fb))))
        except Exception as err:                                     # a missing field: reported, not raised
            return f"unreadable: {err}"
    out["source_max_abs_diff"] = mad(os.path.join(wa, da[SOURCE_KEY]), os.path.join(wb, db[SOURCE_KEY])) if SOURCE_KEY in da and SOURCE_KEY in db else None
    out["ic_max_abs_diff"] = mad(os.path.join(wa, da["Geom.domain.ICPressure.FileName"]), os.path.join(wb, db["Geom.domain.ICPressure.FileName"]))
    out["end_pressure_max_abs_diff"] = mad(os.path.join(wa, f"{na}.out.press.00001.pfb"), os.path.join(wb, f"{nb}.out.press.00001.pfb"))
    return out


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
        one = dict(coupled=None, infeasible=str(err), infeasible_kind="stalled on every ladder rung", natives=natives_in_dir(os.path.join(out, tg)))
        log(f"    {tg}: INFEASIBLE -- {err}")
    except SystemExit as err:                                     # prereg §7 deviation 7: pftools exits the PROCESS when ParFlow itself aborts
        one = dict(coupled=None, infeasible=f"ParFlow aborted (pftools sys.exit {err.code}); rungs tried: {sorted(natives_in_dir(os.path.join(out, tg)))}",
                   infeasible_kind="ParFlow aborted", natives=natives_in_dir(os.path.join(out, tg)))
        log(f"    {tg}: INFEASIBLE -- ParFlow aborted (pftools sys.exit {err.code})")
    one["replay"] = rp
    one["wall_s"] = time.perf_counter() - t_wall
    _save(out, tg, one)
    return one


def _done(out):
    return set((w.load(out, "W4b1dt") or {}))


def gate_Y0(out, out_dd=OUT_DD, only_missing=False):
    for row in ROWS:
        for p in PERTURB:
            if not (only_missing and tag(row, 1.0, p) in _done(out)):
                _replay_one(out, out_dd, row, 1.0, p)


def gate_Y1(out, out_dd=OUT_DD, only_missing=False):
    """only_missing (prereg §7 deviation 7): the completion pass after a process death -- the replays with a summary entry
    are kept untouched, the missing ones run in their own fresh directories."""
    for row in ROWS:
        for f in FACTORS[1:]:
            if not (only_missing and tag(row, f, "dt") in _done(out)):
                _replay_one(out, out_dd, row, f, "dt")


def gate_Y2(out, out_dd=OUT_DD, only_missing=False):
    for row in ROWS:
        for f in FACTORS[1:]:
            if not (only_missing and tag(row, f, "dtp") in _done(out)):
                _replay_one(out, out_dd, row, f, "dtp")


# ---- the summary ----------------------------------------------------------------------------------------------------
def _records(out, tg):
    wd = os.path.join(out, tg)
    if not os.path.exists(os.path.join(wd, "iterates.json")):
        return None, None
    return dg.load_iterates(wd)["records"], np.load(os.path.join(wd, "coupled.npz"), allow_pickle=True)


def replay_reading(out, tg, summ):
    """Prereg §2.3, per replay: the iterate history, the final residual, the flag, the chunk's books, the end inventories,
    the native work in TWO labelled scopes (Codex review finding 3, deviation 9: `native_retained` = the host runs the
    iterate records name, one per iterate; `native_all` = every native log of the replay directory incl. the failed
    ladder rungs and dump retries -- the wall covers the latter), the fnormtol seen, the rungs, the wall. The books
    (finding 5, deviation 12) are DISTINCT quantities: `delivered_m3` = the pending delivered to the network at the chunk
    start (the fixed input), `new_capture_m3` = the chunk's own capture (= delivered + pending_end - pending0, the
    W4b-1d-diag definition), `pending_end_m3`, `return_m3`, `spill_m3`, `exchange_m3`, `runoff_m3`, `V_end_m3`."""
    e = summ.get(tg) or {}
    wd = os.path.join(out, tg)
    rec, z = _records(out, tg)
    steps_all = steps_all_in_dir(wd) if os.path.isdir(wd) else {}
    nat_all = native_totals(steps_all)
    fn_all = sorted({x["fnormtol"] for v in steps_all.values() for x in (v or []) if x.get("fnormtol") is not None})
    if rec is None:
        nats = e.get("natives") or {}
        return dict(missing=True, infeasible=e.get("infeasible"), infeasible_kind=e.get("infeasible_kind"), natives=nats, replay=e.get("replay"), wall_s=e.get("wall_s"),
                    rungs={n: rung_of(n) for n in steps_all}, fnormtol=fn_all, native_retained=None, native_all=nat_all, p1_signature=True)
    by = dg.records_by_row(rec).get(1, {})
    rs = by[max(by)] if by else []
    L = json.loads(str(z["coupler_ledger"]))
    dt = float(np.diff(z["times"])[0])
    hosts = {(r.get("host") or {}).get("run_name"): (r.get("host") or {}) for r in rs}
    natives = {n: h.get("native") for n, h in hosts.items()}
    nat_ret = native_totals({n: steps_all.get(n) for n in hosts})
    delivered, pend0, pend1 = float(z["network_inflow"][1]), float(L["pending0"]), float(L["pending"])
    return dict(replay=e.get("replay"), infeasible=e.get("infeasible"), wall_s=e.get("wall_s"),
                history=[float(r["resid_max"]) for r in rs], final=float(rs[-1]["resid_max"]) if rs else None, iters=len(rs),
                flagged=bool(z["fb_flag"][1]), converged=bool(not z["fb_flag"][1]), limiting_last=(rs[-1]["limiting"] if rs else None),
                exchange_m3=float(z["exchange_rate"][1] * dt), exchange_wet_m3=float(z["exchange_wet"][1] * dt),
                delivered_m3=delivered, pending0_m3=pend0, pending_end_m3=pend1, new_capture_m3=float(delivered + pend1 - pend0),
                return_m3=float(np.asarray(z["return_seg"][1]).sum() * dt), spill_m3=float(z["spill"][1]),
                runoff_m3=float(z["runoff_rate"][1] * dt), V_end_m3=float(z["V_seg"][1].sum()),
                natives=natives, rungs={n: h.get("rung") for n, h in hosts.items()}, tol_used={n: h.get("tol_used") for n, h in hosts.items()},
                fnormtol=fn_all, native_retained=nat_ret, native_all=nat_all,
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
        names1 = [(r.get("host") or {}).get("run_name") for r in rec1]
        a0 = dg.records_by_row(rec0).get(row, {})
        names0 = [(r.get("host") or {}).get("run_name") for r in (a0[max(a0)] if a0 else [])]
        st0, st1 = steps_in_dir(x0_dir, names0), steps_in_dir(os.path.join(out, tg), names1)
        g["B0"][str(row)] = b0_clauses(rec0, z0, row, rec1, z1, [st0[n] for n in names0], [st1[n] for n in names1])
    g["B0"]["pass_"] = bool(all(v.get("pass_") for k, v in g["B0"].items() if k != "pass_"))
    # B1 (as corrected for the Codex review's finding 4, deviation 10: every native log's every step, every pfidb of the directory)
    g["B1"] = {}
    for row in ROWS:
        a0 = dg.records_by_row(rec0).get(row, {})
        names0 = [(r.get("host") or {}).get("run_name") for r in (a0[max(a0)] if a0 else [])]
        p0 = pfidbs_in_dir(x0_dir, names0)
        ref, ref_names = [p0[n] for n in names0 if n in p0], [n for n in names0 if n in p0]
        for f in FACTORS:
            for p in PERTURB:
                tg = tag(row, f, p)
                wd = os.path.join(out, tg)
                if not os.path.exists(wd):
                    g["B1"][tg] = dict(pass_=False, missing=True)
                    continue
                rec1, _z1 = _records(out, tg)
                names1 = [(r.get("host") or {}).get("run_name") for r in (rec1 or [])]
                g["B1"][tg] = b1_clauses(steps_all_in_dir(wd), f, cfg.tol, ref, pfidbs_all_in_dir(wd), expected_runs=names1, ref_names=ref_names)
    g["B1"]["pass_"] = bool(all(v.get("pass_") for k, v in g["B1"].items() if k != "pass_"))
    g["B1"]["totals"] = dict(logs=int(sum(v.get("runs", 0) for k, v in g["B1"].items() if k not in ("pass_", "totals"))),
                             steps_checked=int(sum(v.get("steps_checked", 0) for k, v in g["B1"].items() if k not in ("pass_", "totals"))),
                             pfidbs_compared=int(sum(v.get("pfidbs_compared", 0) for k, v in g["B1"].items() if k not in ("pass_", "totals"))))
    # H1
    g["H1"] = {}
    for row in ROWS:
        base = g["readings"][tag(row, 1.0, "dt")]
        per_f = {}
        for f in FACTORS:
            r = g["readings"][tag(row, f, "dt")]
            per_f[ftag(f)] = dict(final=r.get("final"), iters=r.get("iters"), converged=r.get("converged"), flagged=r.get("flagged"), history=r.get("history"),
                                  completed=bool(not r.get("infeasible") and not r.get("missing")),
                                  native_retained=r.get("native_retained"), native_all=r.get("native_all"),
                                  p1_signature=bool(r.get("p1_signature")) or bool(r.get("infeasible")), infeasible=r.get("infeasible"),
                                  wall_s=r.get("wall_s"), exchange_m3=r.get("exchange_m3"), delivered_m3=r.get("delivered_m3"), new_capture_m3=r.get("new_capture_m3"),
                                  pending_end_m3=r.get("pending_end_m3"), return_m3=r.get("return_m3"), spill_m3=r.get("spill_m3"), runoff_m3=r.get("runoff_m3"), V_end_m3=r.get("V_end_m3"))
        g["H1"][str(row)] = dict(per_factor=per_f, baseline_converged=base.get("converged"),
                                 completed_factors=[k for k, v in per_f.items() if v["completed"]], infeasible_factors=[k for k, v in per_f.items() if v["infeasible"]],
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
        ent["native_inputs"] = {}                                 # deviation 13: what the host runs of the pair were given at the divergence iterate
        for f in FACTORS:
            ra, _ = _records(out, tag(row, f, "dt"))
            rb, _ = _records(out, tag(row, f, "dtp"))
            if ra is None or rb is None:
                continue
            it = per_f[ftag(f)].get("divergence_it")
            ent["native_inputs"][ftag(f)] = pair_native_inputs(os.path.join(out, tag(row, f, "dt")), ra, os.path.join(out, tag(row, f, "dtp")), rb, 0 if it is None else int(it))
        if row == 17 and divergent:                               # the consistency check against X4 (A_tight's row 17, iterates 0-4)
            rb, _ = _records(out, tag(row, 1.0, "dtp"))
            at = dg.records_by_row(dg.load_iterates(os.path.join(out_dd, "A_tight"))["records"], 16).get(17, {})
            ra_t = at[max(at)] if at else []
            n = min(5, len(rb), len(ra_t))
            tol_b, tol_t = 2e-4, 2e-5                            # the replay's and A_tight's tol_p: compare the RAW residuals [mm]
            raw_b, raw_t = [rb[j]["resid_max"] * tol_b * 1e3 for j in range(n)], [ra_t[j]["resid_max"] * tol_t * 1e3 for j in range(n)]
            rel = [abs(x - y) / max(abs(y), 1e-12) for x, y in zip(raw_b, raw_t)]
            ent["x4_check"] = dict(compared=n, raw_mm_replay=raw_b, raw_mm_a_tight=raw_t, rel_diff=rel, rel_diff_0_3=(max(rel[:4]) if n >= 4 else None),
                                   pass_=bool(n == 5 and max(rel[:4]) <= R_TOL and s1["divergence_it"] == X4_ROW17["divergence_it"] and abs(s1["spread_mm"] - X4_ROW17["spread_mm"]) <= 1e-5),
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
        elif g in ("Y1_missing", "Y2_missing", "Y0_missing"):
            dict(Y0=gate_Y0, Y1=gate_Y1, Y2=gate_Y2)[g[:2]](a.out, only_missing=True)
        elif g == "W4b1dt_summary":
            evaluate(a.out)
        else:
            raise SystemExit(f"unknown gate {g}")
        print(f"=== {g} done {time.strftime('%H:%M:%S')} ===", flush=True)


if __name__ == "__main__":
    main()
