#!/usr/bin/env python3
"""W4b-2e (docs/plans/2026-10-11-W4b-2e-empty-transition-prereg.md): the empty transition at the dry-loam first limit chunks.

    I        each window replayed from its checkpoint, unchanged physics, the event stream on -> W4b2e_I_fo.json, W4b2e_I_rc.json
    M        the map probe (M31): the local and coupled maps on the registered ray        -> W4b2e_M.json
    C        each window replayed with the Aitken clamp (0.05, 0.95) (M30)                  -> W4b2e_C_fo.json, W4b2e_C_rc.json
    summary  the gates, readings and predictions                                          -> W4b2e_gates.json
    review   read only (Codex review 2026-10-12): complete decks, the comparator's update trace, the books -> W4b2e_review.json

The windows are W4b-2n's: D_rc_fo's chunk 18 and D_rc's chunk 19 (prereg F2), from W4b-2n's archive, read only. Every run
directory is fresh (an existing one is moved aside, never overwritten); a JSON once written is not rewritten. M and C need
gate I passed on both windows (prereg §1).

    PARFLOW_DIR=~/parflow/install .venv/bin/python parflow/cases/w4b2e.py --stage I --out ~/parflow-runs/w4b2e
"""
import argparse
import json
import os
import re
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "network")))

import w4b_ladder as w                                             # noqa: E402
import w4b2n as n2                                                 # noqa: E402

PREREG = "docs/plans/2026-10-11-W4b-2e-empty-transition-prereg.md"
OUT = os.path.expanduser("~/parflow-runs/w4b2e")
SRC = os.path.expanduser("~/parflow-runs/w4b2n")                    # W4b-2n's archive (read only)
TOL_P = w.FEEDBACK_1D["tol_p"]
WINDOWS = dict(fo=dict(src="D_rc_fo", kind="rc_fo"), rc=dict(src="D_rc", kind="rc"))   # prereg F2
CLAMP_C = (0.05, 0.95)                                             # §2.1: the comparator's clamp
S_L = (0, 1e-6, 1e-5, 1e-4, 1e-3, 1e-2, 0.1, 0.3, 1, 3, 10, 30)     # §2.3: the local map's ray
S_C = (0, 1e-6, 1e-4, 1e-2, 1)                                     # §2.3: the coupled map's ray
CAP_MIN = dict(I=30, M=20, C=45)                                   # §5, per window
M0_LOCAL = ("inflow", "V_mid_in", "V_mid_out", "E", "Ew", "Ed", "F", "E_proposal", "Ew_proposal", "Ed_proposal", "F_proposal",
            "accepted", "gap_m3", "wet_frac", "contact")           # §3.2
M0_COUPLED = M0_LOCAL + ("Psi_in", "Psi_out", "resid_raw_m", "resid_scaled", "resid_max", "capture_diag_m3")
END_FIELDS = ("press", "satur", "pond")
NOT_SERIES = ("times", "part_names") + END_FIELDS
_DECK = re.compile(r"^c(\d{4})(?:r(\d+))?a(\d+)(?:d(\d+))?\.out\.pftcl$")


# ---- the pure comparators and readings (prereg §3) -----------------------------------------------------------------------
def _js(x):
    return json.dumps(x, default=float, sort_keys=True)


def fields_identical(a, b, keys):
    """Every named field equal in its JSON form (floats round-trip exactly); a field missing on either side fails."""
    missing = [k for k in keys if k not in a or k not in b]
    bad = [k for k in keys if k not in missing and _js(a[k]) != _js(b[k])]
    return dict(pass_=not bad and not missing, bad=bad, missing=missing, compared=len(keys))


def _same(a, b):
    """Bit identity of two arrays (dtype, shape, bytes; NaN payloads included); object arrays by their lists."""
    a, b = np.asarray(a), np.asarray(b)
    if a.dtype == object or b.dtype == object:
        return a.shape == b.shape and a.tolist() == b.tolist()
    return a.dtype == b.dtype and a.shape == b.shape and np.ascontiguousarray(a).tobytes() == np.ascontiguousarray(b).tobytes()


def _series_keys(z, n):
    """The per-chunk series of a coupled.npz with n rows: arrays whose leading axis is the series' (the lane arrays: their
    columns), the times, labels and end fields apart."""
    out = []
    for k in z.files:
        if k in NOT_SERIES:
            continue
        a = np.asarray(z[k])
        if k.startswith("lane_") and a.ndim == 2 and a.shape[1] == n:
            out.append(k)
        elif a.ndim >= 1 and a.dtype != object and a.shape[0] == n:
            out.append(k)
    return out


def _deck_names(d, chunk_min=0):
    return {f[:-len(".out.pftcl")] for f in os.listdir(d) if _DECK.match(f) and int(_DECK.match(f).group(1)) >= chunk_min}


def window_identity(d_dir, i_dir, kstar, host_k0, lanes=None):
    """Gate I (prereg §3.1): the replay `i_dir` against D's window from chunk `kstar` (host chunk `host_k0`), clauses 1-6.
    `lanes` = {lane key: the lane's columns} (prereg §7 deviation 2): the lane arrays are cumulative over the host's OWN rows
    (`lane_series`), so a replay's start at zero while D's carry its outflow before the window; each is compared bit for bit with
    lane_series of D's window rows. None: column-wise from k* + 1 (the registered form; exact only where D's lanes are zero at k*)."""
    from pids_network.sidecar import parflow_host as ph
    zD, zI = (np.load(os.path.join(d, "coupled.npz"), allow_pickle=True) for d in (d_dir, i_dir))
    tD, tI = np.asarray(zD["times"], float), np.asarray(zI["times"], float)
    nI = len(tI) - 1
    itI = n2._records(i_dir)
    recD = [r for r in n2._records(d_dir)["records"] if int(r["k"]) >= kstar]
    cl = {}
    rec = n2.records_identical(recD, itI["records"])
    cl["1_records"] = dict(pass_=bool(rec["pass_"]), records=rec)
    fwd = n2.deck_identity(i_dir, d_dir)
    missing = sorted(_deck_names(d_dir, host_k0) - _deck_names(i_dir))
    cl["2_native"] = dict(pass_=bool(fwd["pass_"] and not missing), compared=fwd["compared"], bad=fwd["bad"], n_bad=fwd["n_bad"],
                          missing_in_ref=fwd["missing_in_ref"], missing_in_replay=missing)
    cl["3_window"] = dict(pass_=bool(len(tD) - kstar == len(tI) and _same(tD[kstar:], tI)), t_start=float(tI[0]), t_end=float(tI[-1]), chunks=nI)
    rowsD, rowsI = json.loads(str(zD["rows"]))[kstar:], json.loads(str(zI["rows"]))
    bad = [dict(row=i, field=f) for i, (a, b) in enumerate(zip(rowsD, rowsI)) for f in sorted(set(a) | set(b)) if _js(a.get(f)) != _js(b.get(f))]
    cl["4_rows"] = dict(pass_=bool(len(rowsD) == len(rowsI) and not bad), compared=len(rowsI), n_ref=len(rowsD), bad=bad[:50])
    kD, kI = _series_keys(zD, len(tD)), _series_keys(zI, len(tI))
    def lane_ok(k):
        if lanes is not None and k in lanes:
            return _same(np.array(ph.lane_series(rowsD, lanes[k])), np.asarray(zI[k]))
        return _same(np.asarray(zD[k])[:, kstar + 1:], np.asarray(zI[k])[:, 1:])
    sbad = [k for k in kI if not (lane_ok(k) if k.startswith("lane_") else _same(np.asarray(zD[k])[kstar + 1:], np.asarray(zI[k])[1:]))]
    end = {k: bool(_same(zD[k], zI[k])) for k in END_FIELDS}
    labels = bool(_same(zD["part_names"], zI["part_names"])) if "part_names" in zD.files and "part_names" in zI.files else None
    cl["5_series"] = dict(pass_=bool(sorted(kD) == sorted(kI) and not sbad and all(end.values()) and labels is not False),
                          series=sorted(kI), compared=len(kI), bad=sbad, keys_only_in_ref=sorted(set(kD) - set(kI)),
                          keys_only_in_replay=sorted(set(kI) - set(kD)), end_fields=end, part_names=labels,
                          lanes=("lane_series of D's window rows (deviation 2)" if lanes else "column-wise"))
    try:
        st = w.read_iterates_jsonl(os.path.join(i_dir, "iterates.jsonl"))
    except (OSError, ValueError, KeyError) as err:
        cl["6_stream"] = dict(pass_=False, why=f"{type(err).__name__}: {err}")
    else:
        ks = list(range(nI))
        end_ev = st["end"] or {}
        c6 = dict(accepts=[a["k"] for a in st["accepts"]] == ks, commits=[c["k"] for c in st["commits"]] == ks,
                  end=bool(end_ev.get("status") == "stopped" and (end_ev.get("stopped") or {}).get("reason") == "window"),
                  records=_js(st["records"]) == _js(itI["records"]), partial=st["partial"] == [], not_truncated=not st["truncated"])
        cl["6_stream"] = dict(c6, pass_=bool(all(c6.values())), n_records=len(st["records"]), end_event=end_ev)
    return dict(passes=bool(all(c["pass_"] for c in cl.values())), clauses=cl)


def m1_reading(ray, u, channels):
    """M1 (prereg §3.2) on the local map's records [(s, record)] along V_mid = s u.

    Review 2026-10-12 §3: the registered third label, "ponded root", is renamed "aggregate non-depletion". Its test -- the
    channel sum V_out(s) >= s U at some sampled s -- does not establish a fixed point of a vector map (u = (1, 1),
    T(s u) = (2, 0) passes it with no root). A root needs the full fill residual (local) and the far residual too (coupled).
    (c) excludes a root at the sampled points only. Neither window took this branch."""
    u = np.asarray(u, float)
    ch = [k for k in channels if u[k] > 0.0]
    U = float(u[ch].sum())
    code = dict(head="H", noflow="N", seepage="S")
    pts = []
    for s, rec in ray:
        rf = np.asarray(rec["resid_scaled"], float)[:u.size]
        i = int(np.argmax(np.abs(rf)))
        head = [k for k, c in enumerate(rec["contact"]) if c == "head"]
        gaps = [float(rec["E_proposal"][k]) - float(rec["accepted"][k]) for k in head]
        pts.append(dict(s=s, branch="".join(code.get(c, "-") for c in rec["contact"]), n_head=len(head),
                        V_out=float(np.asarray(rec["V_mid_out"], float)[ch].sum()), sU=float(s * U), r_fill=float(rf[i]), r_fill_seg=i,
                        min_E_minus_A=(min(gaps) if gaps else None), E_head=float(sum(float(rec["E_proposal"][k]) for k in head)),
                        A_head=float(sum(float(rec["accepted"][k]) for k in head))))
    at = {p["s"]: p for p in pts}
    a = bool(abs(at[0]["r_fill"]) > 1.0 and abs(at[1e-6]["r_fill"]) <= 1.0)
    b = bool(all(p["min_E_minus_A"] is None or p["min_E_minus_A"] > 0.0 for p in pts if p["s"] > 0))
    c = bool(all(p["V_out"] < p["sU"] for p in pts if p["s"] > 0))
    reading = "aggregate non-depletion" if not c else ("inadmissible corner" if a and b else "neither")
    return dict(reading=reading, a=a, b=b, c=c, U=U, channels=ch, points=pts)


def m2_reading(points, tol_p):
    """M2 (prereg §3.2) on the coupled map's records [(s, record)]: J, the far jump at zero; K, the far variation above it."""
    P = {s: np.concatenate([np.asarray(v, float) for v in rec["Psi_out"].values()]) for s, rec in points}
    dJ = np.abs(P[0] - P[1e-6])
    J = float(dJ.max())
    K = max(float(np.abs(P[1e-4] - P[1e-6]).max()), float(np.abs(P[1e-2] - P[1e-4]).max()))
    reading = "continuous" if J <= tol_p else ("discontinuous at zero" if J >= 10.0 * K else "not separable")
    pts = []
    for s, rec in points:
        rv = np.asarray(rec["resid_scaled"], float)
        n_seg = len(rec["V_mid_out"]) if "V_mid_out" in rec else None
        pts.append(dict(s=s, resid_max=float(rec["resid_max"]), limiting=rec.get("limiting"),
                        fill_max=(float(np.abs(rv[:n_seg]).max()) if n_seg else None), far_max=(float(np.abs(rv[n_seg:]).max()) if n_seg else None)))
    return dict(reading=reading, J=J, J_scaled=J / tol_p, J_at=int(np.argmax(dJ)), K=K, K_scaled=K / tol_p, points=pts)


def c1_reading(atts, flagged, halvings, infeasible=None, cost_limited=False):
    """C1 (prereg §3.3) on the first limit chunk's records by attempt."""
    if infeasible:
        return "infeasible"
    if cost_limited:
        return "cost-limited"
    if not flagged:
        return f"converts at attempt {int(halvings)}"
    r = [float(x["resid_max"]) for x in atts[max(atts)]][-4:]
    return "flagged (contracting)" if len(r) == 4 and all(b < a for a, b in zip(r, r[1:])) else "flagged (not contracting)"


def combined_reading(identity_pass, c1, returns):
    """The combined reading per window (prereg §3.3)."""
    if not identity_pass:
        return "not readable (identity)"
    if returns:
        return "not readable (construction)"
    if c1 in ("infeasible", "cost-limited"):
        return f"not readable ({c1})"
    return "the extrapolation path" if c1.startswith("converts") else "the far contraction"


def score_predictions(win, tol_p):
    """P1-P6 (prereg §3.4) on {fo, rc: dict(I, M0, M1, M2, J, C1, combined, k_star_evals)}. A miss stays a miss."""
    W = [win["fo"], win["rc"]]
    conv = lambda c1: isinstance(c1, str) and c1.startswith("converts at attempt")
    p = dict(P1=dict(hit=all(x["I"] is True for x in W), I={k: v["I"] for k, v in win.items()}),
             P2=dict(hit=all(x["M0"] is True for x in W), M0={k: v["M0"] for k, v in win.items()}),
             P3=dict(hit=all(x["M1"] == "inadmissible corner" for x in W), M1={k: v["M1"] for k, v in win.items()}),
             P4=dict(hit=all(x["M2"] == "discontinuous at zero" and x["J"] is not None and x["J"] >= 10.0 * tol_p for x in W),
                     M2={k: v["M2"] for k, v in win.items()}, J_scaled={k: (None if v["J"] is None else v["J"] / tol_p) for k, v in win.items()}),
             P5=dict(hit=bool(win["rc"]["C1"] == "converts at attempt 0" and conv(win["fo"]["C1"])
                              and all(x["combined"] == "the extrapolation path" for x in W)),
                     C1={k: v["C1"] for k, v in win.items()}, combined={k: v["combined"] for k, v in win.items()}),
             P6=dict(hit=bool(conv(win["rc"]["C1"]) and win["rc"]["k_star_evals"] is not None and win["rc"]["k_star_evals"] <= 8),
                     rc_k_star_evals=win["rc"]["k_star_evals"], D_k_star_evals=24))
    return p


# ---- the windows (prereg F2, F3) -------------------------------------------------------------------------------------------
def window(name, src=SRC):
    """D's window: k*, its checkpoint, D's records at k*'s attempt 0, the ray direction u and Psi_ref (F3), the channel count."""
    import w4b1dd_diag as dd
    fl = n2._fl()
    s = WINDOWS[name]
    J = fl._load_json(src, f"W4b2n_{s['src']}")
    kstar = int(J["D2"]["k_star"])
    dwd = os.path.join(src, s["src"])
    it = n2._records(dwd)
    n_seg = len(it["records"][0]["contact"])
    n_ch = n_seg - 1 if name == "rc" else n_seg                     # RC: 20 channels + the drywell (index 20)
    a0 = [r for r in it["records"] if int(r["k"]) == kstar and int(r["attempt"]) == 0]
    wet = [r for r in a0 if n2.branch(r, n_ch) == "W"]
    ref = min(wet, key=lambda r: float(r["resid_max"]))
    ck_path = os.path.join(dwd, "checkpoints", f"c{kstar + 1:04d}.npz")
    ck = dd.load_ck(ck_path)
    tD = np.asarray(fl._npz(os.path.join(dwd, "coupled.npz"))["times"], float)
    import w4b2
    ln = w.lanes(w4b2.v4_kw("loam", "dry", s["kind"], "L1")[1], s["kind"])            # run_coupled's lane columns
    lanes = dict(lane_all=[int(c) for c in ln["all"]], lane_gap=[int(c) for c in ln.get("gap", ln["all"])])
    return dict(name=name, lanes=lanes, kind=s["kind"], src=s["src"], dwd=dwd, kstar=kstar, ck=ck, ck_path=ck_path, host_k0=int(ck["host"]["k"]),
                t_end=float(tD[-1]), tD=tD, n_seg=n_seg, n_ch=n_ch, dw=(n_seg - 1 if name == "rc" else None), a0=a0,
                u=np.asarray(a0[0]["V_mid_out"], float), Psi_ref={int(k): v for k, v in ref["Psi_in"].items()}, psi_ref_it=int(ref["it"]),
                psi_ref_resid=float(ref["resid_max"]))


def _replay(out, tag, win, feedback=None, cap_min=None, log=print):
    """One window replay from its checkpoint, to D's window end, with the event stream on; (run JSON pieces, wd)."""
    import w4b2
    n2._fresh(out, tag)
    wd = w.fresh(os.path.join(out, tag))
    psi, cfg, S_eff, kw = w4b2.v4_kw("loam", "dry", win["kind"], "L1")
    if feedback is not None:
        kw["feedback"] = dict(kw["feedback"], **feedback)
    ck_id = dict(checkpoint=win["ck_path"], checkpoint_sha256=n2._sha256(win["ck_path"]))
    t0 = time.perf_counter()
    r = dict(prereg=PREREG, tag=tag, window=win["name"], source=win["src"], k_star=win["kstar"], t_start=float(win["tD"][win["kstar"]]),
             t_end=win["t_end"], feedback=kw["feedback"], start=ck_id)
    try:
        cpl, _res, _host = w.run_coupled(cfg, win["kind"], S_eff, wd, log=log, ic=("const", psi), start=win["ck"], src_dir=win["dwd"],
                                         stop_t=win["t_end"], host_tol_factor=1.0, archive_iterates=True, incremental=True,
                                         wall_cap_s=cap_min * 60.0, log_header=ck_id, **kw)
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


def _native_equal(new_dir, ref_dir, name):
    """One native evaluation's deck (StopTime, ICPressure) and press.00001 bytes against the same-named one of `ref_dir`."""
    f = f"{name}.out.pftcl"
    if not all(os.path.exists(os.path.join(d, f)) for d in (new_dir, ref_dir)):
        return dict(equal=False, why="missing")
    if n2._deck_keys(os.path.join(new_dir, f)) != n2._deck_keys(os.path.join(ref_dir, f)):
        return dict(equal=False, why="deck")
    pa, pb = (os.path.join(d, f"{name}.out.press.00001.pfb") for d in (new_dir, ref_dir))
    return dict(equal=bool(os.path.exists(pa) and os.path.exists(pb) and open(pa, "rb").read() == open(pb, "rb").read()))


def _chunk_costs(recs):
    nat = [n2.native_of(x) for x in recs]
    return dict(evaluations=len(recs), steps=int(sum(x["steps"] or 0 for x in nat)), nni_total=int(sum(x["nni_total"] or 0 for x in nat)))


# ---- I -------------------------------------------------------------------------------------------------------------------
def stage_I(out, only=None, log=print):
    fl = n2._fl()
    for name in WINDOWS:
        if only and name not in only.split(","):
            continue
        tag = f"I_{name}"
        if fl._load_json(out, f"W4b2e_{tag}") is not None:
            continue
        win = window(name)
        r, wd = _replay(out, tag, win, cap_min=CAP_MIN["I"], log=log)
        if r["infeasible"] is None:
            r["I"] = window_identity(win["dwd"], wd, win["kstar"], win["host_k0"], lanes=win["lanes"])
            recs = n2._records(wd)["records"]
            byk = n2.by_chunk(recs)
            z = fl._npz(os.path.join(wd, "coupled.npz"))
            r.update(chunks=int(len(z["times"]) - 1), flagged=int(np.asarray(z["fb_flag"], bool)[1:].sum()),
                     evaluations={str(k): int(sum(len(v) for v in byk[k].values())) for k in sorted(byk)},
                     k_star_costs=_chunk_costs([x for x in recs if int(x["k"]) == 0]), coupler_ledger=fl._json(z, "coupler_ledger"))
        else:
            r["I"] = dict(passes=False, why=r["infeasible"])
        fl._save_json(out, f"W4b2e_{tag}", r)
        log(f"  I {name}: passes {r['I']['passes']}; " + "; ".join(f"{k} {v['pass_']}" for k, v in r["I"].get("clauses", {}).items())
            + f"; stopped {r.get('stopped')}; {r['wall_s']:.0f} s")


def _identity_passed(out):
    fl = n2._fl()
    got = {name: fl._load_json(out, f"W4b2e_I_{name}") for name in WINDOWS}
    bad = [name for name, r in got.items() if r is None or not r["I"]["passes"]]
    if bad:
        raise SystemExit(f"gate I has not passed on {bad}: M and C are not run (prereg §1)")
    return got


# ---- M -------------------------------------------------------------------------------------------------------------------
def _probe_plan(win):
    a0 = win["a0"]
    u, Psi_ref = win["u"], win["Psi_ref"]

    def fn(evaluate, info):
        res = dict(info=dict(k=info["k"], t=info["t"], dt=info["dt"], rain=info["rain"], V=[float(x) for x in info["V"]],
                             inflow=[float(x) for x in info["inflow"]], Psi0={str(k): [float(x) for x in v] for k, v in info["Psi0"].items()},
                             names=info["names"]), identity=[], local=[], coupled=[])
        for rec in (a0[0], a0[1]):                                  # M0: D's attempt-0 iterates 0 and 1, local then coupled
            for host in (False, True):
                res["identity"].append(dict(it=int(rec["it"]), host=host,
                                            rec=evaluate(rec["V_mid_in"], {int(k): v for k, v in rec["Psi_in"].items()}, host=host)))
        for s in S_L:
            res["local"].append(dict(s=s, rec=evaluate(s * u, Psi_ref, host=False)))
        for s in S_C:
            res["coupled"].append(dict(s=s, rec=evaluate(s * u, Psi_ref, host=True)))
        return res
    return fn


def m_readings(win, got, tol_p=TOL_P):
    a0 = win["a0"]
    ids = []
    for e in got["identity"]:
        ref = a0[e["it"]]
        ids.append(dict(it=e["it"], host=e["host"], **fields_identical(ref, e["rec"], M0_COUPLED if e["host"] else M0_LOCAL)))
    info = got["info"]
    psi0 = _js(info["Psi0"]) == _js(a0[0]["Psi_in"])
    start = dict(Psi0=psi0, dt=info["dt"] == a0[0]["dt"], inflow=_js(info["inflow"]) == _js(a0[0]["inflow"]), V=_js(info["V"]) == _js(a0[0]["V_mid_in"]))
    m0 = bool(all(x["pass_"] for x in ids) and psi0)
    r = dict(M0=dict(passes=m0, identity=ids, start=start), ray=dict(u=[float(x) for x in win["u"]], psi_ref_it=win["psi_ref_it"],
                                                                      psi_ref_resid=win["psi_ref_resid"]))
    if not m0:
        r["M1"] = r["M2"] = dict(reading="not readable (probe identity)")
        return r
    r["M1"] = m1_reading([(e["s"], e["rec"]) for e in got["local"]], win["u"], channels=list(range(win["n_ch"])))
    r["M2"] = m2_reading([(e["s"], e["rec"]) for e in got["coupled"]], tol_p)
    return r


def stage_M(out, log=print):
    import w4b2
    fl = n2._fl()
    if fl._load_json(out, "W4b2e_M") is not None:
        raise SystemExit("W4b2e_M.json exists (immutable)")
    _identity_passed(out)
    res = dict(prereg=PREREG, S_L=list(S_L), S_C=list(S_C), tol_p=TOL_P, windows={})
    for name in WINDOWS:
        win = window(name)
        tag = f"M_{name}"
        n2._fresh(out, tag)
        wd = w.fresh(os.path.join(out, tag))
        psi, cfg, S_eff, kw = w4b2.v4_kw("loam", "dry", win["kind"], "L1")
        t0 = time.perf_counter()
        e = dict(source=win["src"], k_star=win["kstar"], checkpoint=win["ck_path"], checkpoint_sha256=n2._sha256(win["ck_path"]))
        try:
            got, _none, _host = w.run_coupled(cfg, win["kind"], S_eff, wd, log=log, ic=("const", psi), start=win["ck"], src_dir=win["dwd"],
                                              host_tol_factor=1.0, probe=_probe_plan(win), **kw)
            got = json.loads(json.dumps(got["probe"], default=float))
            with open(os.path.join(wd, "probe_records.json"), "x") as f:
                json.dump(got, f)
            e.update(m_readings(win, got), infeasible=None)
            # reported, not gated: the identity points' host runs take D's own run names (iterates 0 and 1), so their decks and
            # pressure outputs are compared too
            names = [x["rec"]["host"]["run_name"] for x in got["identity"] if x["host"]]
            e["M0"]["natives"] = {nm: _native_equal(wd, win["dwd"], nm) for nm in names}
        except RuntimeError as err:
            e["infeasible"] = f"stalled: {err}"
        except SystemExit as err:
            e["infeasible"] = f"ParFlow aborted (pftools sys.exit {err.code})"
        e["wall_s"] = time.perf_counter() - t0
        e["cost_limited"] = bool(e["wall_s"] > CAP_MIN["M"] * 60.0)
        e["native"] = n2.native_totals(wd)
        res["windows"][name] = e
        log(f"  M {name}: M0 {e.get('M0', {}).get('passes')}; M1 {e.get('M1', {}).get('reading')}; M2 {e.get('M2', {}).get('reading')} "
            f"(J {e.get('M2', {}).get('J_scaled')}, K {e.get('M2', {}).get('K_scaled')}); {e['wall_s']:.0f} s; infeasible {e['infeasible']}")
    fl._save_json(out, "W4b2e_M", res)


# ---- C -------------------------------------------------------------------------------------------------------------------
def stage_C(out, only=None, log=print):
    fl = n2._fl()
    Ix = _identity_passed(out)
    for name in WINDOWS:
        if only and name not in only.split(","):
            continue
        tag = f"C_{name}"
        if fl._load_json(out, f"W4b2e_{tag}") is not None:
            continue
        win = window(name)
        r, wd = _replay(out, tag, win, feedback=dict(clamp=CLAMP_C), cap_min=CAP_MIN["C"], log=log)
        if r["infeasible"] is None:
            recs = n2._records(wd)["records"]
            z = fl._npz(os.path.join(wd, "coupled.npz"))
            flag = np.asarray(z["fb_flag"], bool)
        else:                                                         # the stream keeps what ran
            st = w.read_iterates_jsonl(os.path.join(wd, "iterates.jsonl"))
            recs, z, flag = st["records"] + st["partial"], None, None
        byk = n2.by_chunk(recs)
        k0 = [x for x in recs if int(x["k"]) == 0]
        stopped = r.get("stopped") or {}
        c1 = c1_reading(byk.get(0), flagged=(None if flag is None else bool(flag[1])),
                        halvings=(None if z is None else int(z["fb_halvings"][1])), infeasible=r["infeasible"],
                        cost_limited=bool(stopped.get("reason") == "wall_cap" and stopped.get("chunk") == 0))
        ei = n2.empty_iterates(recs, win["n_ch"])
        index = {nm: i for i, nm in enumerate(n2._records(wd)["names"])} if z is not None else None
        r["C1"] = dict(reading=c1, attempts=({str(a): n2.attempt_reading(byk[0][a], index) for a in sorted(byk.get(0, {}))} if z is not None else None))
        r["C2"] = dict(flagged=(None if flag is None else int(flag[1:].sum())), chunks=(None if z is None else int(len(z["times"]) - 1)),
                       final_resid=(None if z is None else [float(x) for x in np.asarray(z["fb_resid"], float)[1:]]),
                       returns=int(ei["by_update"]), mixed=int(ei["M_iterates"]), empty_iterates=ei, D_flagged=3)
        DI = Ix[name]
        dk = _chunk_costs([x for x in win["a0"]] + [x for x in n2._records(win["dwd"])["records"] if int(x["k"]) == win["kstar"] and int(x["attempt"]) > 0])
        r["C3"] = dict(k_star=_chunk_costs(k0), k_star_D=dk, window=r["native"], window_I=DI["native"], wall_s=r["wall_s"], wall_I_s=DI["wall_s"])
        if z is not None:
            ret = [x for x in k0 if x["retained"]][-1]
            ch = slice(0, win["n_ch"])
            L = fl._json(z, "coupler_ledger")
            r["C4"] = dict(min_channel_V_mid_in=float(min(min(x["V_mid_in"][ch]) for x in recs)),
                           k_star=dict(accepted_sum=float(np.sum(ret["accepted"][ch])), inflow_sum=float(np.sum(ret["inflow"][ch])),
                                       V_end=float(np.asarray(z["V_seg"], float)[1][ch].sum()), resid_max=float(ret["resid_max"])),
                           M28=n2.part_meter(z)[0], ledger_resid=float(L["resid"]), ledger_resid_I=float(DI["coupler_ledger"]["resid"]))
        r["combined"] = combined_reading(DI["I"]["passes"], c1, int(ei["by_update"]))
        fl._save_json(out, f"W4b2e_{tag}", r)
        log(f"  C {name}: C1 {c1}; flagged {r['C2']['flagged']} of {r['C2']['chunks']}; returns {r['C2']['returns']}; "
            f"k* evals {r['C3']['k_star']['evaluations']}; combined {r['combined']}; {r['wall_s']:.0f} s")


# ---- the summary ---------------------------------------------------------------------------------------------------------
def stage_summary(out, log=print):
    fl = n2._fl()
    if fl._load_json(out, "W4b2e_gates") is not None:
        raise SystemExit("W4b2e_gates.json exists (immutable)")
    g = summary_of(out)
    fl._save_json(out, "W4b2e_gates", g)
    log(json.dumps(g, indent=1, default=float))


def summary_of(out):
    """The gates, readings and predictions from the stage JSONs (read only; review 2026-10-12: it reproduces W4b2e_gates.json)."""
    fl = n2._fl()
    get = lambda nm: fl._load_json(out, nm)
    M = get("W4b2e_M") or dict(windows={})
    win = {}
    for name in WINDOWS:
        I, C, m = get(f"W4b2e_I_{name}"), get(f"W4b2e_C_{name}"), M["windows"].get(name, {})
        win[name] = dict(I=(None if I is None else bool(I["I"]["passes"])), M0=(m.get("M0") or {}).get("passes"),
                         M1=(m.get("M1") or {}).get("reading"), M2=(m.get("M2") or {}).get("reading"), J=(m.get("M2") or {}).get("J"),
                         C1=(None if C is None else C["C1"]["reading"]), combined=(None if C is None else C["combined"]),
                         k_star_evals=(None if C is None else C["C3"]["k_star"]["evaluations"]))
    return dict(prereg=PREREG, windows=win, predictions=score_predictions(win, TOL_P))


# ---- the review (2026-10-12): read only; the values the record's §10 cites ---------------------------------------------------
def full_decks_equal(new_dir, ref_dir, names):
    """Review 2026-10-12 §1: each named native's complete deck (.out.pftcl), byte for byte, against the same-named one of
    `ref_dir`. (`_native_equal`, the registered comparator, reads two deck keys and press.00001 only.)"""
    r = dict(compared=0, equal=0, unequal=[], missing=[])
    for nm in sorted(names):
        pa, pb = (os.path.join(d, f"{nm}.out.pftcl") for d in (new_dir, ref_dir))
        if not (os.path.exists(pa) and os.path.exists(pb)):
            r["missing"].append(nm)
            continue
        r["compared"] += 1
        with open(pa, "rb") as fa, open(pb, "rb") as fb:
            if fa.read() == fb.read():
                r["equal"] += 1
            else:
                r["unequal"].append(nm)
    r["pass_"] = bool(r["compared"] > 0 and not r["unequal"] and not r["missing"])
    return r


def relaxation_trace(recs, n_ch):
    """Review 2026-10-12 §2: one attempt's records, in order. Per iterate: the scaled residual maximum; from the second on, its
    ratio to the previous one against 1 - omega_in, and the channel update V_in[n+1] against the loop's
    V_in[n] + omega (V_out[n] - V_in[n]) (the largest relative deviation over the channels)."""
    out = []
    for i, rec in enumerate(recs):
        vi = np.asarray(rec["V_mid_in"], float)[:n_ch]
        e = dict(it=int(rec["it"]), omega_in=(None if rec["omega_in"] is None else float(rec["omega_in"])), resid_max=float(rec["resid_max"]),
                 V_in_min=float(vi.min()), V_in_max=float(vi.max()), V_in_sum=float(vi.sum()),
                 V_out_max=float(np.abs(np.asarray(rec["V_mid_out"], float)[:n_ch]).max()))
        if i > 0:
            prev = recs[i - 1]
            om = float(rec["omega_in"])
            e["ratio"] = e["resid_max"] / float(prev["resid_max"])
            e["ratio_minus_1_minus_omega"] = e["ratio"] - (1.0 - om)
            v0, vo = (np.asarray(prev[k], float)[:n_ch] for k in ("V_mid_in", "V_mid_out"))
            want = v0 + om * (vo - v0)
            den = np.maximum(np.abs(vi), np.abs(want))
            e["update_rel_dev"] = float(np.max(np.where(den > 0.0, np.abs(vi - want) / np.where(den > 0.0, den, 1.0), 0.0)))
        out.append(e)
    return out


def stage_review(out, log=print):
    """Read only: nothing is run and no earlier JSON is rewritten."""
    fl = n2._fl()
    if fl._load_json(out, "W4b2e_review") is not None:
        raise SystemExit("W4b2e_review.json exists (immutable)")
    t0 = time.perf_counter()
    M = fl._load_json(out, "W4b2e_M")
    rv = dict(prereg=PREREG, review="validation/sanity/W4b-2e_critical_review__2026-10-12.md", read_only=True, windows={})
    for name in WINDOWS:
        win = window(name)
        ch = slice(0, win["n_ch"])
        e = {}
        i_dir, m_dir, c_dir = (os.path.join(out, f"{x}_{name}") for x in ("I", "M", "C"))
        e["decks_I"] = full_decks_equal(i_dir, win["dwd"], _deck_names(i_dir))
        e["decks_M0"] = full_decks_equal(m_dir, win["dwd"], list(M["windows"][name]["M0"]["natives"]))
        recs = n2._records(c_dir)["records"]
        k0 = [r for r in recs if int(r["k"]) == 0 and int(r["attempt"]) == 0]
        e["trace"] = relaxation_trace(k0, win["n_ch"])
        ret = [r for r in k0 if r["retained"]][-1]
        vi = np.asarray(ret["V_mid_in"], float)
        e["retained"] = dict(it=int(ret["it"]), dt=float(ret["dt"]), channel_V_in_min=float(vi[ch].min()), channel_V_in_max=float(vi[ch].max()),
                             channel_V_in_sum=float(vi[ch].sum()), channel_V_out_max=float(np.abs(np.asarray(ret["V_mid_out"], float)[ch]).max()),
                             contacts=sorted(set(ret["contact"][ch])), inflow_sum=float(np.sum(ret["inflow"][ch])),
                             drywell_V_in=(None if win["dw"] is None else float(vi[win["dw"]])))
        dret = [r for r in n2._records(win["dwd"])["records"] if int(r["k"]) == win["kstar"] and r["retained"]][-1]
        e["D_retained"] = dict(attempt=int(dret["attempt"]), it=int(dret["it"]), dt=float(dret["dt"]), inflow_sum=float(np.sum(dret["inflow"][ch])))
        z = fl._npz(os.path.join(c_dir, "coupled.npz"))
        L = fl._json(z, "coupler_ledger")
        e["books"] = dict(rain=float(L["rain"]), pending0=float(L["pending0"]), accepted=float(L["exchange_accepted"]),
                          proposed=float(L["exchange_proposed"]), gap=float(L["exchange_gap"]), gap_after=float(L["exchange_gap_after"]),
                          resid=float(L["resid"]), resid_over_rain=float(L["resid"]) / float(L["rain"]),
                          abs_resid_over_accepted=abs(float(L["resid"])) / float(L["exchange_accepted"]),
                          chunk=[float(x) for x in np.asarray(z["times"], float)])
        rv["windows"][name] = e
        r = e["trace"]
        log(f"  review {name}: decks I {e['decks_I']['equal']}/{e['decks_I']['compared']} M0 {e['decks_M0']['equal']}/{e['decks_M0']['compared']}; "
            f"ratios {[round(x['ratio'], 6) for x in r[1:]]}; update dev max {max(x['update_rel_dev'] for x in r[1:]):.2e}; "
            f"retained channel V_in {e['retained']['channel_V_in_min']:.3e}..{e['retained']['channel_V_in_max']:.3e}; "
            f"accepted {e['books']['accepted']:.6e} resid {e['books']['resid']:.4e}")
    rv["wall_s"] = time.perf_counter() - t0
    fl._save_json(out, "W4b2e_review", rv)


STAGES = {"I": stage_I, "M": stage_M, "C": stage_C, "summary": stage_summary, "review": stage_review}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True, choices=list(STAGES))
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--only", default=None)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    fn = STAGES[a.stage]
    if a.stage in ("I", "C"):
        fn(a.out, only=a.only)
    else:
        fn(a.out)


if __name__ == "__main__":
    main()
