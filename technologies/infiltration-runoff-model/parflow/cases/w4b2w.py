#!/usr/bin/env python3
"""W4b-2w (docs/plans/2026-10-13-W4b-2w-water-limited-contact-prereg.md, as amended §8): the water-limited contact (M32, M33).

    B        the mock gates T and the build's tests (network/tests/test_w4b2w.py), their outcome archived   -> W4b2w_B.json
    I        each k* window replayed with WL OFF: W4b-2e's gate I                                    -> W4b2w_I_fo.json, W4b2w_I_rc.json
    R        each dry window (chunks 10-12, no supply) replayed with WL ON: gate I's clauses on D's rows  -> W4b2w_R_fo.json, W4b2w_R_rc.json
    M        the map at k* with WL on: the local ray and the coupled map at s in {0, 1e-6}            -> W4b2w_M.json
    N        each k* chunk with WL on, plus the re-evaluation of the retained iterate               -> W4b2w_N_fo.json, W4b2w_N_rc.json
    A        each window from chunk 14's checkpoint to D's window end, WL on                          -> W4b2w_A_fo.json, W4b2w_A_rc.json
    summary  the gates, readings and predictions                                                   -> W4b2w_gates.json

The windows, checkpoints and D's records are W4b-2n's (read only); C's retained iterate and M's probe records are W4b-2e's (read
only). Every run directory is fresh (an existing one is moved aside, never overwritten); a JSON once written is not rewritten, and a
stage refuses to run over one. Order and stops (prereg §1): any T fails -> nothing native; I fails -> stop; R fails -> stop.

    PARFLOW_DIR=~/parflow/install caffeinate -s -i .venv/bin/python parflow/cases/w4b2w.py --stage I --out ~/parflow-runs/w4b2w
"""
import argparse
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
import w4b2n as n2                                                 # noqa: E402
import w4b2e as e                                                  # noqa: E402

PREREG = "docs/plans/2026-10-13-W4b-2w-water-limited-contact-prereg.md"
OUT = os.path.expanduser("~/parflow-runs/w4b2w")
SRC = e.SRC                                                        # W4b-2n's archive (read only)
SRC_E = e.OUT                                                      # W4b-2e's archive (read only)
TOL_P = w.FEEDBACK_1D["tol_p"]
WINDOWS = e.WINDOWS
S_L = e.S_L                                                        # §3.4: W4b-2e's local ray
S_C = (0, 1e-6)                                                    # §3.4: the coupled map at zero and its neighbour
CAP_MIN = dict(I=30, R=10, M=10, N=15, A=20)                       # §5, per window
M0_LOCAL, M0_COUPLED = e.M0_LOCAL, e.M0_COUPLED
fields_identical = e.fields_identical
TOL_V = 1e-12                                                      # m^3: the balance, ownership, transfer and N3 volume scale
TOL_PSI = 2e-5                                                     # m: 0.1 tol_p (N3, A3)
A3_REL = 1e-6                                                      # §3.6
R_CHUNKS = (10, 12)                                                # §3.3: c0011 (chunk 10's start) to chunk 12's end
A_START = 14                                                       # §3.6: c0015 (chunk 14's start)
A_MATCHED = dict(fo=(14, 15, 16), rc=(14, 15))                     # §3.6: the chunks before D's first halving
STAGE_JSON = dict(I=["W4b2w_I_fo", "W4b2w_I_rc"], R=["W4b2w_R_fo", "W4b2w_R_rc"], M=["W4b2w_M"], N=["W4b2w_N_fo", "W4b2w_N_rc"],
                  A=["W4b2w_A_fo", "W4b2w_A_rc"], summary=["W4b2w_gates"], B=["W4b2w_B"], B2=["W4b2w_B2"])


# ---- the readings (prereg §3, as amended §8) -------------------------------------------------------------------------------
def wl_clauses(rec, tol=TOL_V):
    """N2's clauses (a)-(e) and (g) on one retained record with its `wl` block (§3.5 as amended §8-1, §8-2, §8-4, §8-5). (f), the
    re-evaluation, and M28's closure are the caller's. §7 deviation 2 (a): the end-of-chunk volume clauses at the balance scale
    `tol` (1e-12 m^3), not exact zero -- the network solver closes each substep to its Newton tolerance; the trial's V+ = 0 in (d)
    and (g) stays exact. Returns {clauses, failing, admissible, detail}."""
    wl = rec["wl"]
    b, pr = wl["books"], wl["pressure"]
    n = len(rec["V_mid_in"])
    Vp = [max(float(v), 0.0) for v in rec["V_mid_in"]]
    a = float(rec["resid_max"]) <= 1.0
    bb = min(float(v) for v in rec["V_mid_in"]) >= 0.0 and min(b["V_min"]) >= 0.0
    c_bal = [k for k in range(n) if abs(b["resid"][k]) > tol]
    c_tr = [k for k in range(n) if wl["transfer_gap_m3"][k] > tol]
    d_bad = []
    for k in range(n):
        br = wl["branch"][k]
        if br is None:
            continue
        fed = b["L_in"][k] > 0.0 or b["R_in"][k] > 0.0
        if br == "wl":
            Ep = float(rec["E_proposal"][k])
            ok = (Vp[k] == 0.0
                  and b["V_end"][k] <= (b["transfer_in_last"][k] * (1.0 + 1e-12) if fed else 0.0) + tol
                  and float(rec["accepted"][k]) <= Ep + 1e-12 * abs(Ep) + 1e-18
                  and pr["ok"][k] is True)
        elif br == "head":
            ok = Vp[k] > 0.0 and (not wl["corrected"][k] or pr["ok"][k] is True)
        else:
            ok = wl["sigma"][k] == 0 and abs(b["A_dt"][k]) <= tol and b["V_end"][k] <= tol
        if not ok:
            d_bad.append(k)
    e_bad = [k for k in range(n) if b["A_dt"][k] > b["V0"][k] + b["I_dt"][k] + b["L_in"][k] + b["R_in"][k] + tol]
    Z = [k for k in range(n) if wl["kind"][k] == "channel" and b["V0"][k] == 0.0 and float(rec["inflow"][k]) > 0.0 and b["L_in"][k] == 0.0
         and b["R_in"][k] == 0.0 and float(rec["E_proposal"][k]) >= float(rec["inflow"][k])]
    g_bad = [k for k in Z if not (wl["branch"][k] == "wl" and Vp[k] == 0.0)]
    cl = dict(a=bool(a), b=bool(bb), c=not c_bal and not c_tr, d=not d_bad, e=not e_bad, g=not g_bad)
    failing = [k for k, v in cl.items() if not v]
    return dict(clauses=cl, failing=failing, admissible=not failing,
                detail=dict(c_balance=c_bal, c_transfer=c_tr, d=d_bad, e=e_bad, g=g_bad, Z=Z))


def n2_reading(cl, closure_ok=True, reeval_ok=True):
    """N2 (§3.5): "admissible" or "not admissible (<clauses>)"; (c) includes M28's closure, (f) the re-evaluation."""
    fails = list(cl["failing"]) + (["c"] if not closure_ok else []) + (["f"] if not reeval_ok else [])
    return "admissible" if not fails else f"not admissible ({', '.join(sorted(set(fails)))})"


def m1p_reading(rec, n_ch):
    """M1' (§3.4, label §8-5) on the local map's record at s = 0."""
    fails = []
    ch = range(n_ch)
    inf, acc = [float(x) for x in rec["inflow"]], [float(x) for x in rec["accepted"]]
    if any(inf[k] > 0.0 and rec["wl"]["branch"][k] != "wl" for k in ch):
        fails.append("branch")
    if any(abs(float(rec["V_mid_out"][k])) > TOL_V for k in ch):                 # §7 deviation 2 (a)
        fails.append("V_out")
    if any(abs(acc[k] - inf[k]) > 1e-12 * inf[k] for k in ch):
        fails.append("A")
    n_seg = len(rec["V_mid_in"])
    r_fill = float(np.abs(np.asarray(rec["resid_scaled"], float)[:n_seg]).max())
    if r_fill > 1.0:
        fails.append("r_fill")
    return dict(reading=("locally consistent at zero" if not fails else "jump at zero"), failing=fails, r_fill=r_fill,
                branch=list(rec["wl"]["branch"]), A_minus_I=[acc[k] - inf[k] for k in ch])


def _psi_vec(rec):
    return np.concatenate([np.asarray(rec["Psi_out"][k], float) for k in sorted(rec["Psi_out"], key=lambda x: int(x))])


def m2p_reading(rec0, rec1, tol_p=TOL_P):
    """M2' (§3.4, labels §8-5): J' = max_j |Psi_out,j(0) - Psi_out,j(1e-6)| on this ray's two points."""
    d = np.abs(_psi_vec(rec0) - _psi_vec(rec1))
    J = float(d.max())
    return dict(reading=("no jump on this ray" if J <= tol_p else "jump on this ray"), J=J, J_scaled=J / tol_p, J_at=int(np.argmax(d)))


def n1_reading(flagged, halvings, infeasible=None, cost_limited=False):
    if infeasible:
        return "infeasible"
    if cost_limited:
        return "cost-limited"
    return f"converts at attempt {int(halvings)}" if not flagged else "flagged"


def n3_reading(ret, ref):
    """N3 (§3.5 as amended §8-5): against C's retained iterate, only at attempt 0 with C's dt."""
    if int(ret["attempt"]) != 0:
        return dict(reading=f"unmatched (attempt {int(ret['attempt'])})")
    if float(ret["dt"]) != float(ref["dt"]) or float(ret["t"]) != float(ref["t"]):
        return dict(reading="unmatched (start or dt)")
    dA = [abs(float(a) * float(ret["dt"]) - float(c) * float(ref["dt"])) for a, c in zip(ret["accepted"], ref["accepted"])]
    dP = np.abs(_psi_vec(ret) - _psi_vec(ref))
    ok = max(dA) <= TOL_V and float(dP.max()) <= TOL_PSI
    return dict(reading=("agrees with the reference" if ok else "differs"), max_dA_m3=max(dA), dA_m3=dA, max_dPsi=float(dP.max()),
                dPsi_at=int(np.argmax(dP)))


def a3_reading(pairs):
    """A3 (§3.6 as amended §8-5): [(the candidate's retained record, D's)] in chunk order; matched start and end times first."""
    rows, reading, broken = [], None, False
    for cand, ref in pairs:
        t0c, t0d = float(cand["t"]), float(ref["t"])
        matched = (not broken and abs(t0c - t0d) <= 1e-12 and abs(t0c + float(cand["dt"]) - t0d - float(ref["dt"])) <= 1e-12)
        row = dict(t=t0c, t_D=t0d, dt=float(cand["dt"]), dt_D=float(ref["dt"]), matched=bool(matched))
        if matched:
            A = float(np.sum(cand["accepted"])) * float(cand["dt"])
            AD = float(np.sum(ref["accepted"])) * float(ref["dt"])
            dP = float(np.abs(_psi_vec(cand) - _psi_vec(ref)).max())
            row.update(A_m3=A, A_D_m3=AD, rel=(abs(A - AD) / AD if AD else (0.0 if A == 0 else float("inf"))), dPsi=dP,
                       inflow_m3=float(np.sum(cand["inflow"])) * float(cand["dt"]), inflow_D_m3=float(np.sum(ref["inflow"])) * float(ref["dt"]),
                       capture_m3=cand.get("capture_diag_m3"), capture_D_m3=ref.get("capture_diag_m3"))
            row["agrees"] = bool(abs(A - AD) <= A3_REL * AD and dP <= TOL_PSI)
        else:
            broken = True
        rows.append(row)
    if any(not r["matched"] for r in rows):
        reading = "unmatched (schedule)"
    elif all(r["agrees"] for r in rows):
        reading = "agrees with D"
    else:
        reading = "differs"
    return dict(reading=reading, rows=rows)


def combined_reading(I, R, M0, M1, M2, N1, N2, A):
    """§3.7 (labels §8-5): "admissible candidate", or "not admissible (<first failing piece>)" in the order I, R, M, N, A (T is B's)."""
    if not I:
        return "not admissible (I)"
    if not R:
        return "not admissible (R)"
    if not M0 or M1 != "locally consistent at zero" or M2 != "no jump on this ray":
        return f"not admissible (M: M0 {M0}, M1 {M1}, M2 {M2})"
    if N1 != "converts at attempt 0" or N2 != "admissible":
        return f"not admissible (N: N1 {N1}, N2 {N2})"
    bad = [i for i, x in enumerate(A) if not (str(x["N1"]).startswith("converts") and x["A2"] == "admissible")]
    if not A or bad:
        return f"not admissible (A: chunks {bad if A else 'none'})"
    return "admissible candidate"


def score_predictions(B, win):
    """P1-P8 (§3.8) on the B record and {fo, rc: the window's readings}. A miss stays a miss."""
    W = [win["fo"], win["rc"]]
    p = dict(P1=dict(hit=bool(B is not None and B.get("t_pass")), t=(None if B is None else B.get("t_outcomes"))),
             P2=dict(hit=all(x["I"] is True for x in W)), P3=dict(hit=all(x["R"] is True for x in W)),
             P4=dict(hit=all(x["M0"] is True and x["M1"] == "locally consistent at zero" and x["M2"] == "no jump on this ray"
                             and x["J"] is not None and x["J"] < 1e-6 for x in W), J={k: v["J"] for k, v in win.items()}),
             P5=dict(hit=all(x["N1"] == "converts at attempt 0" and x["k_star_evals"] == 3 and x["fill_resid_zero"] for x in W),
                     evals={k: v["k_star_evals"] for k, v in win.items()},
                     sub_hit=all(x["dPsi_iterates"] is not None and x["dPsi_iterates"] < 1e-9 for x in W),
                     dPsi_iterates={k: v["dPsi_iterates"] for k, v in win.items()}),
             P6=dict(hit=all(x["N2"] == "admissible" for x in W), N2={k: v["N2"] for k, v in win.items()}),
             P7=dict(hit=all(x["N3"] == "agrees with the reference" for x in W),
                     sub_hit=all(x["N3_dPsi"] is not None and x["N3_dPsi"] < 1e-6 for x in W), N3_dPsi={k: v["N3_dPsi"] for k, v in win.items()}),
             P8=dict(hit=all(x["A_all_attempt0_admissible"] and x["A_supplied_wl"] and x["A_matched_evals3"] and x["A3"] == "agrees with D"
                             for x in W), detail={k: dict(a0=v["A_all_attempt0_admissible"], wl=v["A_supplied_wl"], e3=v["A_matched_evals3"],
                                                          A3=v["A3"]) for k, v in win.items()}))
    return p


# ---- the runs -------------------------------------------------------------------------------------------------------------
def _refuse(out, names, only=None):
    fl = n2._fl()
    for nm in names:
        if only and not any(nm.endswith(f"_{o}") for o in only.split(",")):
            continue
        if fl._load_json(out, nm) is not None:
            raise SystemExit(f"{nm}.json exists (immutable)")


def _load_ck(path):
    import w4b1dd_diag as dd
    return dd.load_ck(path)


def _replay(out, tag, win, ck_path, stop_t, wl, cap_min, log=print):
    """One window replay from a checkpoint of D, to the first chunk end at or past stop_t, with the event stream on."""
    import w4b2
    n2._fresh(out, tag)
    wd = w.fresh(os.path.join(out, tag))
    psi, cfg, S_eff, kw = w4b2.v4_kw("loam", "dry", win["kind"], "L1")
    ck = _load_ck(ck_path)
    ck_id = dict(checkpoint=ck_path, checkpoint_sha256=n2._sha256(ck_path))
    t0 = time.perf_counter()
    r = dict(prereg=PREREG, tag=tag, window=win["name"], source=win["src"], t_start=float(ck["t"]), stop_t=float(stop_t),
             water_limited=bool(wl), feedback=kw["feedback"], start=ck_id)
    try:
        cpl, _res, _host = w.run_coupled(cfg, win["kind"], S_eff, wd, log=log, ic=("const", psi), start=ck, src_dir=win["dwd"], stop_t=stop_t,
                                         host_tol_factor=1.0, archive_iterates=True, incremental=True, wall_cap_s=cap_min * 60.0,
                                         log_header=ck_id, water_limited=wl, **kw)
        r["infeasible"] = None
    except RuntimeError as err:
        cpl, r["infeasible"] = None, f"stalled: {err}"
    except SystemExit as err:
        cpl, r["infeasible"] = None, f"ParFlow aborted (pftools sys.exit {err.code})"
    r["wall_s"] = time.perf_counter() - t0
    r["native"] = n2.native_totals(wd)
    if cpl is not None:
        r.update(stopped=cpl.get("stopped"), t_end_coupler=cpl["t_end_coupler"], t_end_host=cpl["t_end_host"],
                 coupled={k: v for k, v in cpl.items() if not isinstance(v, (list, dict))})
    return r, wd


def _probe_at(out, tag, win, ck_path, plan, wl=True, attempt=0, log=print):
    """The probe (M31) from a checkpoint with WL on or off, at the first chunk's `attempt`; the probe's records are saved."""
    import w4b2
    n2._fresh(out, tag)
    wd = w.fresh(os.path.join(out, tag))
    psi, cfg, S_eff, kw = w4b2.v4_kw("loam", "dry", win["kind"], "L1")
    ck = _load_ck(ck_path)
    got, _none, _host = w.run_coupled(cfg, win["kind"], S_eff, wd, log=log, ic=("const", psi), start=ck, src_dir=win["dwd"], host_tol_factor=1.0,
                                      probe=plan, water_limited=wl, probe_attempt=attempt, **kw)
    got = json.loads(json.dumps(got["probe"], default=float))
    with open(os.path.join(wd, "probe_records.json"), "x") as f:
        json.dump(got, f)
    return got, wd


def _ck_path(win, k):
    return os.path.join(win["dwd"], "checkpoints", f"c{k + 1:04d}.npz")


def stage_B(out, log=print, tag="B"):
    """The build's tests (the mock gates T among them) run once; their outcome archived (P1's evidence). tag "B2": the re-run
    under §7 deviation 2 (the registered B reading stands)."""
    _refuse(out, STAGE_JSON[tag])
    os.makedirs(out, exist_ok=True)
    xml = os.path.join(out, f"{tag}_junit.xml")
    if os.path.exists(xml):
        raise SystemExit(f"{xml} exists (immutable)")
    net_dir = os.path.normpath(os.path.join(HERE, "..", "..", "network"))
    t0 = time.perf_counter()
    p = subprocess.run([sys.executable, "-m", "pytest", "-q", "tests/test_w4b2w.py", f"--junitxml={xml}", "-p", "no:cacheprovider"],
                       cwd=net_dir, capture_output=True, text=True)
    import xml.etree.ElementTree as ET
    cases = {}
    for tc in ET.parse(xml).getroot().iter("testcase"):
        st = "failed" if tc.find("failure") is not None or tc.find("error") is not None else ("skipped" if tc.find("skipped") is not None else "passed")
        cases[tc.get("name")] = dict(status=st, time_s=float(tc.get("time") or 0.0))
    t_cases = {k: v["status"] for k, v in cases.items() if k.startswith("test_T")}
    r = dict(prereg=PREREG, tag=tag, deviation=(2 if tag == "B2" else None), returncode=p.returncode, wall_s=time.perf_counter() - t0, cases=cases, t_outcomes=t_cases,
             t_pass=bool(t_cases and all(v == "passed" for v in t_cases.values())), all_pass=bool(p.returncode == 0),
             tail=p.stdout.splitlines()[-5:])
    n2._fl()._save_json(out, f"W4b2w_{tag}", r)
    log(f"  {tag}: {sum(v['status'] == 'passed' for v in cases.values())} passed of {len(cases)}; T pass {r['t_pass']}; {r['wall_s']:.0f} s")
    if not r["t_pass"]:
        raise SystemExit("a T gate failed: no native stage runs (prereg §1)")


def stage_B2(out, log=print):
    return stage_B(out, log=log, tag="B2")


def _b_passed(out):
    """The T gates passed as registered (B) or under §7 deviation 2 (B2)."""
    fl = n2._fl()
    for tag in ("B", "B2"):
        B = fl._load_json(out, f"W4b2w_{tag}")
        if B is not None and B["t_pass"]:
            return B
    raise SystemExit("the T gates have not passed (W4b2w_B.json, W4b2w_B2.json): no native stage runs (prereg §1)")


def stage_I(out, only=None, log=print):
    _refuse(out, STAGE_JSON["I"], only)
    _b_passed(out)
    fl = n2._fl()
    for name in WINDOWS:
        if only and name not in only.split(","):
            continue
        tag = f"I_{name}"
        win = e.window(name)
        r, wd = _replay(out, tag, win, win["ck_path"], win["t_end"], False, CAP_MIN["I"], log=log)
        if r["infeasible"] is None:
            r["I"] = e.window_identity(win["dwd"], wd, win["kstar"], win["host_k0"], lanes=win["lanes"])
            r["decks_reported"] = e.full_decks_equal(wd, win["dwd"], sorted(e._deck_names(wd)))
        else:
            r["I"] = dict(passes=False, why=r["infeasible"])
        fl._save_json(out, f"W4b2w_{tag}", r)
        log(f"  I {name}: passes {r['I']['passes']}; " + "; ".join(f"{k} {v['pass_']}" for k, v in r["I"].get("clauses", {}).items())
            + f"; {r['wall_s']:.0f} s")


def _gate(out, stage):
    fl = n2._fl()
    got = {name: fl._load_json(out, f"W4b2w_{stage}_{name}") for name in WINDOWS}
    bad = [name for name, r in got.items() if r is None or not r[stage]["passes"]]
    if bad:
        raise SystemExit(f"gate {stage} has not passed on {bad}: the later stages are not run (prereg §1)")
    return got


def range_identity(d_dir, i_dir, k0, k1, host_k0, end_ck, lanes):
    """Gate I's clauses 1-6 (W4b-2e §3.1, deviation 2) on D's chunks k0..k1 (§3.3): the records on R0_FIELDS (the `wl` block
    excluded), the native decks, the window's times, the host rows, the series and lanes, the end fields against D's checkpoint at
    chunk k1 + 1's start, and the stream."""
    from pids_network.sidecar import parflow_host as ph
    zD, zI = (np.load(os.path.join(d, "coupled.npz"), allow_pickle=True) for d in (d_dir, i_dir))
    tD, tI = np.asarray(zD["times"], float), np.asarray(zI["times"], float)
    nI = len(tI) - 1
    itI = n2._records(i_dir)
    recD = [r for r in n2._records(d_dir)["records"] if k0 <= int(r["k"]) <= k1]
    cl = {}
    rec = n2.records_identical(recD, itI["records"])
    cl["1_records"] = dict(pass_=bool(rec["pass_"]), records=rec)
    fwd = n2.deck_identity(i_dir, d_dir)
    want = {nm for nm in e._deck_names(d_dir, host_k0) if int(e._DECK.match(nm + ".out.pftcl").group(1)) <= host_k0 + (k1 - k0)}
    missing = sorted(want - e._deck_names(i_dir))
    cl["2_native"] = dict(pass_=bool(fwd["pass_"] and not missing), compared=fwd["compared"], bad=fwd["bad"], n_bad=fwd["n_bad"],
                          missing_in_ref=fwd["missing_in_ref"], missing_in_replay=missing)
    cl["3_window"] = dict(pass_=bool(nI == k1 - k0 + 1 and e._same(tD[k0:k1 + 2], tI)), t_start=float(tI[0]), t_end=float(tI[-1]), chunks=nI)
    rowsD, rowsI = json.loads(str(zD["rows"]))[k0:k1 + 1], json.loads(str(zI["rows"]))
    bad = [dict(row=i, field=f) for i, (a, b) in enumerate(zip(rowsD, rowsI)) for f in sorted(set(a) | set(b)) if e._js(a.get(f)) != e._js(b.get(f))]
    cl["4_rows"] = dict(pass_=bool(len(rowsD) == len(rowsI) and not bad), compared=len(rowsI), n_ref=len(rowsD), bad=bad[:50])
    kD, kI = e._series_keys(zD, len(tD)), e._series_keys(zI, len(tI))
    def ok(k):
        if k.startswith("lane_") and k in lanes:
            return e._same(np.array(ph.lane_series(rowsD, lanes[k])), np.asarray(zI[k]))
        if k.startswith("lane_"):
            return e._same(np.asarray(zD[k])[:, k0 + 1:k1 + 2], np.asarray(zI[k])[:, 1:])
        return e._same(np.asarray(zD[k])[k0 + 1:k1 + 2], np.asarray(zI[k])[1:])
    sbad = [k for k in kI if not ok(k)]
    hk = end_ck["host"]
    end = {k: bool(e._same(hk[k], zI[k])) for k in e.END_FIELDS}
    labels = bool(e._same(zD["part_names"], zI["part_names"])) if "part_names" in zD.files and "part_names" in zI.files else None
    cl["5_series"] = dict(pass_=bool(sorted(kD) == sorted(kI) and not sbad and all(end.values()) and labels is not False), compared=len(kI),
                          bad=sbad, keys_only_in_ref=sorted(set(kD) - set(kI)), keys_only_in_replay=sorted(set(kI) - set(kD)), end_fields=end,
                          end_against=f"D's checkpoint at chunk {k1 + 1}'s start", part_names=labels)
    try:
        st = w.read_iterates_jsonl(os.path.join(i_dir, "iterates.jsonl"))
    except (OSError, ValueError, KeyError) as err:
        cl["6_stream"] = dict(pass_=False, why=f"{type(err).__name__}: {err}")
    else:
        ks = list(range(nI))
        end_ev = st["end"] or {}
        c6 = dict(accepts=[a["k"] for a in st["accepts"]] == ks, commits=[c["k"] for c in st["commits"]] == ks,
                  end=bool(end_ev.get("status") == "stopped" and (end_ev.get("stopped") or {}).get("reason") == "window"),
                  records=e._js(st["records"]) == e._js(itI["records"]), partial=st["partial"] == [], not_truncated=not st["truncated"])
        cl["6_stream"] = dict(c6, pass_=bool(all(c6.values())), n_records=len(st["records"]), end_event=end_ev)
    return dict(passes=bool(all(c["pass_"] for c in cl.values())), clauses=cl)


def empty_selected(records):
    """R's added clause (§3.3): every segment's branch "empty" with all four sigma terms exactly 0, on every iterate."""
    bad = []
    for r in records:
        wl = r.get("wl")
        if wl is None:
            bad.append(dict(k=r["k"], it=r["it"], why="no wl block"))
            continue
        el = wl["eligibility"]
        for k, br in enumerate(wl["branch"]):
            if br is None:
                continue
            ok = (br == "empty" and wl["sigma"][k] == 0 and el["V0"][k] == 0.0 and el["I_dt"][k] == 0.0 and el["link_in"][k] == 0.0
                  and not el["route"][k] and (el["Ed_prepass"][k] is None or el["Ed_prepass"][k] >= 0.0))
            if not ok:
                bad.append(dict(k=r["k"], it=r["it"], seg=k, branch=br))
    return dict(pass_=not bad, bad=bad[:50], n_bad=len(bad), n_records=len(records))


def stage_R(out, only=None, log=print):
    _refuse(out, STAGE_JSON["R"], only)
    _gate(out, "I")
    fl = n2._fl()
    k0, k1 = R_CHUNKS
    for name in WINDOWS:
        if only and name not in only.split(","):
            continue
        tag = f"R_{name}"
        win = e.window(name)
        ckp = _ck_path(win, k0)
        r, wd = _replay(out, tag, win, ckp, float(win["tD"][k1 + 1]), True, CAP_MIN["R"], log=log)
        if r["infeasible"] is None:
            end_ck = _load_ck(_ck_path(win, k1 + 1))
            ident = range_identity(win["dwd"], wd, k0, k1, int(_load_ck(ckp)["host"]["k"]), end_ck, win["lanes"])
            sel = empty_selected(n2._records(wd)["records"])
            ident["clauses"]["7_empty_selected"] = dict(sel, pass_=sel["pass_"])
            r["R"] = dict(passes=bool(ident["passes"] and sel["pass_"]), clauses=ident["clauses"])
        else:
            r["R"] = dict(passes=False, why=r["infeasible"])
        fl._save_json(out, f"W4b2w_{tag}", r)
        log(f"  R {name}: passes {r['R']['passes']}; " + "; ".join(f"{k} {v['pass_']}" for k, v in r["R"].get("clauses", {}).items())
            + f"; {r['wall_s']:.0f} s")


def stage_M(out, log=print):
    _refuse(out, STAGE_JSON["M"])
    _gate(out, "I"); _gate(out, "R")
    fl = n2._fl()
    res = dict(prereg=PREREG, S_L=list(S_L), S_C=list(S_C), tol_p=TOL_P, windows={})
    for name in WINDOWS:
        win = e.window(name)
        u, Psi_ref = win["u"], win["Psi_ref"]

        def plan(evaluate, info):
            got = dict(info=dict(k=info["k"], t=info["t"], dt=info["dt"], inflow=[float(x) for x in info["inflow"]]), local=[], coupled=[])
            for s in S_L:
                got["local"].append(dict(s=s, rec=evaluate(s * u, Psi_ref, host=False)))
            for s in S_C:
                got["coupled"].append(dict(s=s, rec=evaluate(s * u, Psi_ref, host=True)))
            return got
        t0 = time.perf_counter()
        ent = dict(source=win["src"], k_star=win["kstar"], checkpoint=win["ck_path"], checkpoint_sha256=n2._sha256(win["ck_path"]))
        try:
            got, wd = _probe_at(out, f"M_{name}", win, win["ck_path"], plan, wl=True, log=log)
            with open(os.path.join(SRC_E, f"M_{name}", "probe_records.json")) as f:
                ref = json.load(f)
            refL = {x["s"]: x["rec"] for x in ref["local"]}
            refC = {x["s"]: x["rec"] for x in ref["coupled"]}
            ids = [dict(s=x["s"], map="local", **fields_identical(refL[x["s"]], x["rec"], M0_LOCAL)) for x in got["local"] if x["s"] > 0]
            c1 = [x for x in got["coupled"] if x["s"] == 1e-6][0]
            ids.append(dict(s=1e-6, map="coupled", **fields_identical(refC[1e-6], c1["rec"], M0_COUPLED)))
            ent["M0"] = dict(passes=bool(all(x["pass_"] for x in ids)), identity=ids)
            if ent["M0"]["passes"]:
                L0 = [x for x in got["local"] if x["s"] == 0][0]["rec"]
                C0 = [x for x in got["coupled"] if x["s"] == 0][0]["rec"]
                ent["M1"] = m1p_reading(L0, win["n_ch"])
                ent["M2"] = m2p_reading(C0, c1["rec"])
            else:
                ent["M1"] = ent["M2"] = dict(reading="not readable (identity)")
            ent["infeasible"] = None
        except RuntimeError as err:
            ent["infeasible"] = f"stalled: {err}"
        except SystemExit as err:
            ent["infeasible"] = f"ParFlow aborted (pftools sys.exit {err.code})"
        ent["wall_s"] = time.perf_counter() - t0
        ent["cost_limited"] = bool(ent["wall_s"] > CAP_MIN["M"] * 60.0)
        res["windows"][name] = ent
        log(f"  M {name}: M0 {ent.get('M0', {}).get('passes')}; M1 {ent.get('M1', {}).get('reading')}; M2 {ent.get('M2', {}).get('reading')} "
            f"(J' {ent.get('M2', {}).get('J')}); {ent['wall_s']:.0f} s")
    fl._save_json(out, "W4b2w_M", res)


def _closure_ok(z):
    m, cons = n2.part_meter(z)
    return bool(m["passes"] and cons["passes"]), m


def _reeval(out, tag, win, ck_path, ret, log=print):
    """N2(f) (§3.5 as amended §8-5): the probe at the retained iterate's (V_mid_in, Psi_in) and attempt, equal on M0_COUPLED + wl."""
    Psi = {int(k): v for k, v in ret["Psi_in"].items()}
    got, wd = _probe_at(out, tag, win, ck_path, lambda evaluate, info: evaluate(ret["V_mid_in"], Psi, host=True), wl=True,
                        attempt=int(ret["attempt"]), log=log)
    return fields_identical(ret, got, M0_COUPLED + ("wl",))


def _books_report(rec):
    wl = rec["wl"]
    b = wl["books"]
    return dict(branch=wl["branch"], sums={k: float(np.sum(v)) for k, v in b.items() if isinstance(v, list)}, pressure=wl["pressure"],
                corrected=wl["corrected"], correction_m3=[(float(p) - float(a)) * float(rec["dt"]) for p, a in zip(rec["E_proposal"], rec["accepted"])],
                placement=wl.get("placement"))


def _chunk_n1(z, j, r, stopped):
    fl_ = np.asarray(z["fb_flag"], bool)
    return n1_reading(bool(fl_[j + 1]), int(np.asarray(z["fb_halvings"])[j + 1]), infeasible=r.get("infeasible"),
                      cost_limited=bool((stopped or {}).get("reason") == "wall_cap" and (stopped or {}).get("chunk") == j))


def stage_N(out, only=None, log=print):
    _refuse(out, STAGE_JSON["N"], only)
    _gate(out, "I"); _gate(out, "R")
    fl = n2._fl()
    for name in WINDOWS:
        if only and name not in only.split(","):
            continue
        tag = f"N_{name}"
        win = e.window(name)
        r, wd = _replay(out, tag, win, win["ck_path"], win["t_end"], True, CAP_MIN["N"], log=log)
        if r["infeasible"] is None:
            recs = n2._records(wd)["records"]
            z = fl._npz(os.path.join(wd, "coupled.npz"))
            k0 = [x for x in recs if int(x["k"]) == 0]
            ret = [x for x in k0 if x["retained"]][-1]
            r["N1"] = dict(reading=_chunk_n1(z, 0, r, r.get("stopped")), costs=e._chunk_costs(k0),
                           per_iterate=[dict(attempt=x["attempt"], it=x["it"], branch=x["wl"]["branch"], omega_in=x["omega_in"],
                                             resid_max=x["resid_max"], fill_max=float(np.abs(np.asarray(x["resid_scaled"], float)[:win["n_seg"]]).max()),
                                             far_max=float(np.abs(np.asarray(x["resid_scaled"], float)[win["n_seg"]:]).max())) for x in k0])
            cl = wl_clauses(ret)
            closure_ok, m28 = _closure_ok(z)
            re_ = _reeval(out, f"N_{name}_reeval", win, win["ck_path"], ret, log=log)
            r["N2"] = dict(reading=n2_reading(cl, closure_ok, re_["pass_"]), clauses=cl, M28=m28, reeval=re_,
                           all_trials_nonneg=bool(min(min(x["V_mid_in"]) for x in recs) >= 0.0))
            with open(os.path.join(SRC_E, f"C_{name}", "iterates.json")) as f:
                C = json.load(f)
            Cret = [x for x in C["records"] if int(x["k"]) == 0 and x["retained"]][-1]
            r["N3"] = n3_reading(ret, Cret)
            L = fl._json(z, "coupler_ledger")
            r["N4"] = dict(books=_books_report(ret), ledger_resid=float(L["resid"]), C_accepted_sum=float(np.sum(Cret["accepted"])))
            r["fill_resid_zero"] = bool(all(float(np.abs(np.asarray(x["resid_scaled"], float)[:win["n_seg"]]).max()) == 0.0 for x in k0))
            P = [np.concatenate([np.asarray(v, float) for v in x["Psi_out"].values()]) for x in k0]
            r["dPsi_iterates"] = float(max(np.abs(a - b).max() for a in P for b in P)) if len(P) > 1 else 0.0
        fl._save_json(out, f"W4b2w_{tag}", r)
        log(f"  N {name}: N1 {r.get('N1', {}).get('reading')}; N2 {r.get('N2', {}).get('reading')}; N3 {r.get('N3', {}).get('reading')}; "
            f"evals {r.get('N1', {}).get('costs', {}).get('evaluations')}; {r['wall_s']:.0f} s")


def stage_A(out, only=None, log=print):
    _refuse(out, STAGE_JSON["A"], only)
    _gate(out, "I"); _gate(out, "R")
    fl = n2._fl()
    for name in WINDOWS:
        if only and name not in only.split(","):
            continue
        tag = f"A_{name}"
        win = e.window(name)
        r, wd = _replay(out, tag, win, _ck_path(win, A_START), win["t_end"], True, CAP_MIN["A"], log=log)
        if r["infeasible"] is None:
            recs = n2._records(wd)["records"]
            z = fl._npz(os.path.join(wd, "coupled.npz"))
            byk = n2.by_chunk(recs)
            rows = []
            for j in sorted(byk):
                ch = [x for a in sorted(byk[j]) for x in byk[j][a]]
                ret = [x for x in ch if x["retained"]][-1]
                cl = wl_clauses(ret)
                rows.append(dict(k=A_START + j, t=ret["t"], dt=ret["dt"], N1=_chunk_n1(z, j, r, r.get("stopped")), evaluations=len(ch),
                                 A2=n2_reading(cl), clauses=cl, books=_books_report(ret),
                                 supplied_wl=all(ret["wl"]["branch"][k] == "wl" for k in range(win["n_ch"]) if float(ret["inflow"][k]) > 0.0)))
            r["A1_A2"] = rows
            D = n2._records(win["dwd"])["records"]
            Dret = {int(x["k"]): x for x in D if x["retained"]}
            Aret = {A_START + int(x["k"]): x for x in recs if x["retained"]}
            r["A3"] = a3_reading([(Aret[k], Dret[k]) for k in A_MATCHED[name] if k in Aret])
            r["A_all_attempt0_admissible"] = bool(rows and all(x["N1"] == "converts at attempt 0" and x["A2"] == "admissible" for x in rows))
            r["A_supplied_wl"] = bool(rows and all(x["supplied_wl"] for x in rows))
            r["A_matched_evals3"] = bool(all(x["evaluations"] == 3 for x in rows if x["k"] in A_MATCHED[name]))
            closure_ok, m28 = _closure_ok(z)
            r["A4"] = dict(M28=m28, closure_ok=closure_ok, ledger_resid=float(fl._json(z, "coupler_ledger")["resid"]))
        fl._save_json(out, f"W4b2w_{tag}", r)
        log(f"  A {name}: chunks {len(r.get('A1_A2', []))}; A3 {r.get('A3', {}).get('reading')}; {r['wall_s']:.0f} s")


def summary_of(out):
    fl = n2._fl()
    get = lambda nm: fl._load_json(out, nm)
    B, B2, M = get("W4b2w_B"), get("W4b2w_B2"), get("W4b2w_M") or dict(windows={})
    win = {}
    for name in WINDOWS:
        I, R, N, A = (get(f"W4b2w_{s}_{name}") for s in ("I", "R", "N", "A"))
        m = M["windows"].get(name, {})
        Ar = (A or {}).get("A1_A2", [])
        win[name] = dict(I=(None if I is None else I["I"]["passes"]), R=(None if R is None else R["R"]["passes"]),
                         M0=m.get("M0", {}).get("passes"), M1=m.get("M1", {}).get("reading"), M2=m.get("M2", {}).get("reading"),
                         J=m.get("M2", {}).get("J"),
                         N1=(N or {}).get("N1", {}).get("reading"), N2=(N or {}).get("N2", {}).get("reading"),
                         N3=(N or {}).get("N3", {}).get("reading"), N3_dPsi=(N or {}).get("N3", {}).get("max_dPsi"),
                         k_star_evals=(N or {}).get("N1", {}).get("costs", {}).get("evaluations"),
                         fill_resid_zero=(N or {}).get("fill_resid_zero"), dPsi_iterates=(N or {}).get("dPsi_iterates"),
                         A3=(A or {}).get("A3", {}).get("reading"), A_all_attempt0_admissible=(A or {}).get("A_all_attempt0_admissible"),
                         A_supplied_wl=(A or {}).get("A_supplied_wl"), A_matched_evals3=(A or {}).get("A_matched_evals3"))
        win[name]["combined"] = combined_reading(win[name]["I"], win[name]["R"], win[name]["M0"], win[name]["M1"], win[name]["M2"],
                                                 win[name]["N1"], win[name]["N2"], [dict(N1=x["N1"], A2=x["A2"]) for x in Ar])
    return dict(prereg=PREREG, B=dict(t_pass=(None if B is None else B["t_pass"]), all_pass=(None if B is None else B["all_pass"])),
                B2=dict(t_pass=(None if B2 is None else B2["t_pass"]), all_pass=(None if B2 is None else B2["all_pass"]), deviation=2),
                windows=win, predictions=score_predictions(B, win))


def stage_summary(out, log=print):
    _refuse(out, STAGE_JSON["summary"])
    g = summary_of(out)
    n2._fl()._save_json(out, "W4b2w_gates", g)
    log(json.dumps(g, indent=1, default=float))


STAGES = {"B": stage_B, "B2": stage_B2, "I": stage_I, "R": stage_R, "M": stage_M, "N": stage_N, "A": stage_A, "summary": stage_summary}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True, choices=list(STAGES))
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--only", default=None)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    fn = STAGES[a.stage]
    if a.stage in ("I", "R", "N", "A"):
        fn(a.out, only=a.only)
    else:
        fn(a.out)


if __name__ == "__main__":
    main()
