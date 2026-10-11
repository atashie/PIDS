#!/usr/bin/env python3
"""W4b-2n (docs/plans/2026-10-09-W4b-2n-numerical-probes-prereg.md): the numerical probes.

    A        M28 at segment resolution on every completed W4b-2 coupled run (archives only) -> W4b2n_A.json
    T1       FO loam wet L1 + featureless at host factor 1, the identity with W4b-2      -> W4b2n_T_fo_f1.json
    D        FO / RC loam dry L1, coupled only, from t = 0 to the stop rule               -> W4b2n_D_rc_fo.json, W4b2n_D_rc.json
    R        D_fo's first limit chunk window replayed at host factor 1 / 0.1               -> W4b2n_R_f1.json, W4b2n_R_f0.1.json
    T2       FO and RC loam wet L1 + featureless at host factor 0.1                         -> W4b2n_T_fo_f01.json, W4b2n_T_rc_f01.json
    summary  the gates, readings and predictions                                          -> W4b2n_gates.json
    review   the Codex review's (2026-10-10) numbers from the archives (read only)          -> W4b2n_review.json

Every run directory is fresh (an existing one is moved aside, never overwritten); a JSON once written is not rewritten.
W4b-2's archive (~/parflow-runs/w4b2) is read only.

    PARFLOW_DIR=~/parflow/install .venv/bin/python parflow/cases/w4b2n.py --stage A --out ~/parflow-runs/w4b2n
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
from pids_network.exchange.closure import closure_meter, segment_terms   # noqa: E402

PREREG = "docs/plans/2026-10-09-W4b-2n-numerical-probes-prereg.md"
REVIEW = "validation/sanity/W4b-2n_critical_review__2026-10-10.md"
OUT = os.path.expanduser("~/parflow-runs/w4b2n")
SRC = os.path.expanduser("~/parflow-runs/w4b2")
L = 1e-3
AREA = 12.0                                                        # the 3 m box's plan area [m^2] (F6)
LOAM_DIFF_L = 36.1                                                 # the reference's loam dry - wet RC recharge [L] (F7)
BOOKS_L = 0.1 * LOAM_DIFF_L                                        # T2-books: |host books| <= 3.61 L (0.30 mm over 12 m^2)
R_REF_FO = 2.4740                                                  # loam wet free-outlet reference R [m^3]
INC_REF = 3.3921 - 2.4740                                          # the reference RC - FO increment, loam wet [m^3]
INC_BIAS_F1 = 1.06125 / 0.91810 - 1.0                              # +15.59 % at factor 1 (W4b2_review.json)
OLD_CLAUSE = 1e-8                                                  # W4b-2's relative sub-model clause
TOL_P = w.FEEDBACK_1D["tol_p"]                                     # the interface loop's pressure scale [m]
S_STOP = 3                                                         # M29 (b) (i)
CAP_MIN = dict(T_fo_f1=45, T_fo_f01=60, T_rc_f01=150, D=60, R=45)  # §5
A_RUNS = ([f"V8_{a}_{lv}" for a in ("open", "amp") for lv in ("L1", "L2")] + [f"N_{lv}" for lv in ("L1", "L2", "L4")]
          + [f"V4_{k}_{s}_{ic}_{lv}" for k, s, ic, lv in (("rc", "clay", "dry", "L1"), ("rc", "clay", "wet", "L1"), ("rc_fo", "clay", "dry", "L1"),
                                                         ("rc_fo", "clay", "wet", "L1"), ("rc_fo", "loam", "wet", "L1"), ("rc_fo", "loam", "wet", "L2"),
                                                         ("rc", "loam", "wet", "L1"), ("rc", "loam", "wet", "L2"))]
          + [f"V4_rc_{s}_{ic}_long_L1" for s, ic in (("clay", "dry"), ("clay", "wet"), ("loam", "wet"))])
T1_KEYS = ("times", "V_seg", "exchange_rate", "exchange_wet", "exchange_dry", "far_rate", "exchange_gap", "seg_wet", "seg_dry", "seg_far",
           "seg_dS_sub", "seg_psi_far", "outlet_vol", "return_seg", "pond_sump", "network_inflow", "spill", "fb_resid", "fb_flag", "fb_iters",
           "fb_halvings", "fb_host_restores", "press", "satur")
T1_CTL_KEYS = ("times", "lane_gap", "lane_all", "press", "satur")
R0_FIELDS = ("attempt", "it", "t", "dt", "retained", "inflow", "V_mid_in", "V_mid_out", "Psi_in", "Psi_out", "resid_raw_m", "resid_scaled",
             "resid_max", "limiting", "omega_in", "omega_out", "E", "Ew", "Ed", "F", "accepted", "gap_m3", "E_proposal", "Ew_proposal",
             "Ed_proposal", "F_proposal", "wet_frac", "capture_diag_m3")
_DECK = re.compile(r"^c(\d{4})(?:r(\d+))?a(\d+)(?:d(\d+))?\.out\.pftcl$")


# ---- the pure readers (prereg §3) ------------------------------------------------------------------------------------
def contraction(resids):
    """D2c: rho = (r_8 / r_4)^(1/4) on an attempt's scaled maxima (None for an attempt of fewer than 8 iterates)."""
    r = [float(x) for x in resids]
    if len(r) < 8 or r[3] <= 0.0:
        return None
    return (r[7] / r[3]) ** 0.25


def contraction_class(rho):
    if rho is None:
        return None
    return "slow contraction" if rho <= 0.9 else ("stagnation" if rho <= 1.1 else "growth")


def oscillating(raw):
    """The limiting component's raw residual changes sign on >= 5 of its last 7 iterate pairs."""
    x = np.sign(np.asarray(raw, float)[-8:])
    return bool(int(np.sum(x[1:] * x[:-1] < 0)) >= 5)


def limiting_class(name, drywells=()):
    if name is None:
        return None
    if name.startswith("fill:"):
        return "fill head"
    sid = name.split(":")[1]
    return "drywell slice" if sid in {str(d) for d in drywells} else "far band"


def majority_class(names, drywells=()):
    """The retained attempt's class: the majority over its last four iterates; ties to far band, then drywell slice."""
    cls = [limiting_class(n, drywells) for n in list(names)[-4:]]
    order = ["far band", "drywell slice", "fill head"]
    counts = {c: cls.count(c) for c in order}
    best = max(counts.values())
    return next(c for c in order if counts[c] == best)


def a2_reading(old_fails, csub_passes):
    if not csub_passes:
        return "real closure error"
    return "normalization" if old_fails else "both pass"


def r1_reading(flagged_r0, flagged_r1, final_r0, final_r1, infeasible=False):
    if infeasible:
        return "infeasible"
    if flagged_r1 == 0:
        return "converts"
    if flagged_r1 < flagged_r0 or final_r1 <= 0.5 * final_r0:
        return "partly"
    return "does not convert"


def t2_reading(f):
    """As registered: a DIRECTIONAL recovery reading. Codex W4b-2n review (2026-10-10) §3: every f < 0.1 -- a movement of
    any size away from the reference included -- reads 'not the host tolerance'; it measures recovery, not tolerance
    independence. Later registrations read the signed recovery and the absolute observable sensitivity apart."""
    if f < 0.1:
        return "the free-outlet deficit is not the host tolerance"
    if f >= 0.5:
        return "the deficit is mostly the host tolerance"
    return "partly"


def arrays_identical(a, b, keys):
    bad, missing = [], []
    for k in keys:
        if k not in a or k not in b:
            missing.append(k)
            continue
        if not np.array_equal(np.asarray(a[k]), np.asarray(b[k])):
            bad.append(k)
    return dict(pass_=not bad and not missing, bad=bad, missing=missing, compared=len(keys) - len(missing))


def records_identical(ra, rb, fields=R0_FIELDS):
    """R0: the records in order, every registered field equal (the chunk index k and the run names / native labels excluded)."""
    if len(ra) != len(rb):
        return dict(pass_=False, why="count", n_ref=len(ra), n_new=len(rb), bad=[])
    bad = []
    for i, (x, y) in enumerate(zip(ra, rb)):
        for f in fields:
            if json.dumps(x.get(f), default=float) != json.dumps(y.get(f), default=float):
                bad.append(dict(i=i, field=f))
    return dict(pass_=not bad, compared=len(ra), bad=bad[:50], n_bad=len(bad))


def _deck_keys(path):
    txt = open(path).read()
    stop = re.search(r'TimingInfo\.StopTime "([^"]+)"', txt)
    ic = re.search(r'ICPressure\.FileName "([^"]+)"', txt)
    return (stop.group(1) if stop else None, ic.group(1) if ic else None)


def deck_identity(new_dir, ref_dir):
    """D1: every native evaluation of `new_dir` against the same-named one of `ref_dir`: StopTime, ICPressure and the
    press.00001.pfb bytes."""
    bad, missing, n = [], [], 0
    for f in sorted(os.listdir(new_dir)):
        if not _DECK.match(f):
            continue
        name = f[:-len(".out.pftcl")]
        if not os.path.exists(os.path.join(ref_dir, f)):
            missing.append(name)
            continue
        n += 1
        if _deck_keys(os.path.join(new_dir, f)) != _deck_keys(os.path.join(ref_dir, f)):
            bad.append(dict(name=name, why="deck"))
            continue
        pa, pb = (os.path.join(d, f"{name}.out.press.00001.pfb") for d in (new_dir, ref_dir))
        if not (os.path.exists(pa) and os.path.exists(pb)) or open(pa, "rb").read() != open(pb, "rb").read():
            bad.append(dict(name=name, why="press"))
    return dict(pass_=not bad and not missing and n > 0, compared=n, bad=bad[:50], n_bad=len(bad), missing_in_ref=missing)


# ---- helpers ---------------------------------------------------------------------------------------------------------
def _fl():
    import w4b1f_loam as fl
    return fl


def _fresh(out, tag):
    import w4b1dd_diag as dd
    return dd._fresh_dir(out, tag)


def old_meter(z, clause=OLD_CLAUSE):
    cl = np.asarray(z["seg_closure"], float)
    t = np.asarray(z["times"], float)
    badm = cl > clause
    rows = np.flatnonzero(badm.any(axis=1))
    return dict(max=float(np.nanmax(cl)) if cl.size else float("nan"), end_max=float(np.nanmax(cl[-1])) if cl.size else float("nan"),
                fails=bool(rows.size), rows=([int(rows.min()), int(rows.max())] if rows.size else None),
                t_range=([float(t[rows.min()]), float(t[rows.max()])] if rows.size else None), n_rows=int(rows.size),
                segments=[int(s) for s in np.flatnonzero(badm.any(axis=0))])


def meter_entry(m, names=None):
    """M28's JSON entry. Codex W4b-2n review (2026-10-10) §5: also the (chunk, part) locations of max |e| and max |e| / g,
    and per part max |e| and max |e| / g over g > 0 (prereg §2.1 registered them; the landed entry kept only E and G)."""
    loc = lambda a: (None if a is None else [int(i) for i in a])
    e = dict(E=m["E"], E_net=m["E_net"], G=m["G"], max_abs=m["max_abs"], max_rel=m["max_rel"], bound=m["bound"], passes=m["passes"],
             eps_abs=m["eps_abs"], eps_rel=m["eps_rel"], max_abs_at=loc(m.get("max_abs_at")), max_rel_at=loc(m.get("max_rel_at")))
    if names is not None:
        e["per_part"] = {str(n): dict(E=float(a), G=float(b), max_abs=float(c), max_rel=float(d))
                         for n, a, b, c, d in zip(names, m["per_part_E"], m["per_part_G"], m["per_part_max_abs"], m["per_part_max_rel"])}
    return e


def part_meter(z):
    """M28 per part from a run's M29 (d) series, and the per-part / segment consistency (§2.2 (d))."""
    names = [str(x) for x in np.asarray(z["part_names"], dtype=object)]
    pdS, pQ, pF, ps = (np.asarray(z[k], float)[1:] for k in ("part_dS", "part_Q", "part_F", "part_src"))
    m = closure_meter(pdS, pQ, pF, ps)
    dS, Q, F = segment_terms(z)
    sids = [n.split(":")[1] for n in names]
    order = list(dict.fromkeys(sids))
    diff = 0.0
    for k, sid in enumerate(order):
        cols = [i for i, s in enumerate(sids) if s == sid]
        diff = max(diff, float(np.abs(pdS[:, cols].sum(axis=1) - dS[:, k]).max()), float(np.abs(pQ[:, cols].sum(axis=1) - Q[:, k]).max()),
                   float(np.abs(pF[:, cols].sum(axis=1) - F[:, k]).max()))
    return meter_entry(m, names), dict(max_abs_diff_m3=diff, passes=bool(diff <= 1e-14))


def _sha256(path):
    import hashlib
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def native_totals(wd):
    import w4b1dt_diag as dt
    nat = dt.natives_in_dir(wd)
    vals = [v for v in nat.values() if v]
    return dict(runs=len(nat), steps=int(sum(v["steps"] for v in vals)), nni_total=int(sum(v["nni_total"] for v in vals)),
                step_tol_stops=int(sum(v["step_tol_stops"] for v in vals)), failures=int(sum(v["failures"] for v in vals)))


# ---- A ---------------------------------------------------------------------------------------------------------------
def stage_A(out, log=print):
    fl = _fl()
    if fl._load_json(out, "W4b2n_A") is not None:
        raise SystemExit("W4b2n_A.json exists (immutable)")
    t0 = time.perf_counter()
    runs = {}
    for name in A_RUNS:
        z = fl._npz(os.path.join(SRC, name, "coupled.npz"))
        m = closure_meter(*segment_terms(z))
        om = old_meter(z)
        runs[name] = dict(source=f"{name}/coupled.npz", segment=meter_entry(m), old=om, reading=a2_reading(om["fails"], m["passes"]))
        log(f"  A {name}: E {m['E']:.3e} m^3 (G {m['G']:.3f}; bound {m['bound']:.2e}) C_sub {m['passes']}; old max {om['max']:.2e} "
            f"rows {om['rows']} -> {runs[name]['reading']}")
    res = dict(prereg=PREREG, stage="A", archive=SRC, resolution="segment (the parts of a segment summed; prereg §2.1)", runs=runs,
               readings={k: v["reading"] for k, v in runs.items()}, csub_all=bool(all(v["segment"]["passes"] for v in runs.values())),
               E_max=float(max(v["segment"]["E"] for v in runs.values())), wall_s=time.perf_counter() - t0,
               note="W5-i's dense S2 L1 archive lacks seg_dS_sub / seg_wet / seg_dry / seg_far (prereg F3); not metered")
    fl._save_json(out, "W4b2n_A", res)


# ---- T (T1 and T2) ---------------------------------------------------------------------------------------------------
T_RUNS = dict(T_fo_f1=("rc_fo_loam_wet_L1", "rc_fo", 1.0), T_fo_f01=("rc_fo_loam_wet_L1", "rc_fo", 0.1), T_rc_f01=("rc_loam_wet_L1", "rc", 0.1))


def _t_run(out, tag, log=print):
    import w4b2
    fl = _fl()
    name, kind, f = T_RUNS[tag]
    extra = dict(host_tol_factor=f, archive_iterates=True, incremental=True, stop_flagged=S_STOP, wall_cap_s=CAP_MIN[tag] * 60.0)
    t0 = time.perf_counter()
    res = w4b2._v4_one(out, name, "loam", "wet", kind, "L1", log=log, tag=tag, extra=extra)
    res["construction_prereg"] = res.pop("prereg")
    res.update(prereg=PREREG, tag=tag, host_tol_factor=f, wall_total_s=time.perf_counter() - t0, extra={k: v for k, v in extra.items()})
    z = fl._npz(os.path.join(out, tag, "coupled.npz"))
    res["M28"], res["parts_consistency"] = part_meter(z)
    res["old_meter"] = old_meter(z)
    rain = float(res["coupled"]["rain_m3"])
    res["books_L"] = dict(coupled=float(res["coupled"]["host_resid_over_rain"]) * rain / L, featureless=float(res["control"]["resid_over_rain"]) * rain / L)
    res["native"] = dict(coupled=native_totals(os.path.join(out, tag)), featureless=native_totals(os.path.join(out, tag + "_ctl")))
    return res


def stage_T1(out, log=print):
    fl = _fl()
    tag = "T_fo_f1"
    if fl._load_json(out, f"W4b2n_{tag}") is not None:
        raise SystemExit(f"W4b2n_{tag}.json exists (immutable)")
    res = _t_run(out, tag, log)
    ref = fl._load_json(SRC, "W4b2_V4_rc_fo_loam_wet_L1")
    z, zr = fl._npz(os.path.join(out, tag, "coupled.npz")), fl._npz(os.path.join(SRC, "V4_rc_fo_loam_wet_L1", "coupled.npz"))
    zc, zcr = fl._npz(os.path.join(out, tag + "_ctl", "control.npz")), fl._npz(os.path.join(SRC, "V4_rc_fo_loam_wet_L1_ctl", "control.npz"))
    a = arrays_identical(z, zr, T1_KEYS)
    led = fl._json(z, "coupler_ledger") == fl._json(zr, "coupler_ledger")
    c = arrays_identical(zc, zcr, T1_CTL_KEYS)
    books_ctl = float(res["control"]["resid_over_rain"]) == float(ref["control"]["resid_over_rain"])
    R_eq = float(res["R"]) == float(ref["R"])
    res["T1"] = dict(coupled=a, ledger_equal=bool(led), control=c, control_books_equal=bool(books_ctl), R_equal=bool(R_eq),
                     R=float(res["R"]), R_ref=float(ref["R"]), passes=bool(a["pass_"] and led and c["pass_"] and books_ctl and R_eq))
    fl._save_json(out, f"W4b2n_{tag}", res)
    log(f"  T1: identity {res['T1']['passes']} (coupled bad {a['bad']} missing {a['missing']}; ledger {led}; control bad {c['bad']}; R {R_eq}); "
        f"M28 E {res['M28']['E']:.2e} pass {res['M28']['passes']}; parts {res['parts_consistency']}; books {res['books_L']}; {res['wall_total_s']:.0f} s")


def stage_T2(out, only=None, log=print):
    fl = _fl()
    for tag in ("T_fo_f01", "T_rc_f01"):
        if only and tag not in only.split(","):
            continue
        if fl._load_json(out, f"W4b2n_{tag}") is not None:
            continue
        res = _t_run(out, tag, log)
        fl._save_json(out, f"W4b2n_{tag}", res)
        log(f"  T2 {tag}: R {res['R']:.6f}; books {res['books_L']}; M28 E {res['M28']['E']:.2e} pass {res['M28']['passes']}; "
            f"flags {res['flags']['count']}; stopped {res['stopped']}; {res['wall_total_s']:.0f} s")


# ---- D ---------------------------------------------------------------------------------------------------------------
D_RUNS = dict(rc_fo="V4_rc_fo_loam_dry_L1", rc="V4_rc_loam_dry_L1")


def _records(wd):
    with open(os.path.join(wd, "iterates.json")) as f:
        return json.load(f)


def by_chunk(records):
    out = {}
    for r in records:
        out.setdefault(int(r["k"]), {}).setdefault(int(r["attempt"]), []).append(r)
    return out


def first_limit_chunk(byk, max_iter, attempts):
    for k in sorted(byk):
        a = byk[k]
        if len(a) == attempts and all(len(a[i]) == max_iter for i in a):
            return k
    return None


def attempt_reading(recs, index, drywells=()):
    """D2b-D2d / D2f on one attempt's records; `index` maps a component name to its position in the residual vector."""
    r = [float(x["resid_max"]) for x in recs]
    lim = [x["limiting"] for x in recs]
    last = lim[-1]
    raw = [float(x["resid_raw_m"][index[last]]) for x in recs] if last is not None else None
    rho = contraction(r)
    return dict(resid=r, limiting=lim, omega_in=[x["omega_in"] for x in recs], omega_out=[x["omega_out"] for x in recs],
                rho=rho, contraction=contraction_class(rho), oscillating=(oscillating(raw) if raw is not None and len(raw) >= 8 else None),
                limiting_last=last, class_majority=majority_class(lim, drywells), floor_scaled=float(min(r)),
                floor_raw_mm=float(min(r)) * float(TOL_P) * 1e3, limiting_raw_m=raw,
                correction_applied=[x.get("correction_applied") for x in recs], wet_frac=recs[-1].get("wet_frac"),
                contact=recs[-1].get("contact"), network_full=recs[-1].get("network_full"),
                E_proposal=recs[-1].get("E_proposal"), accepted=recs[-1].get("accepted"))


def native_of(rec):
    h = rec.get("host") or {}
    nat = h.get("native") or {}
    return dict(run=h.get("run_name"), rung=h.get("rung"), steps=nat.get("steps"), nni_total=nat.get("nni_total"), nni_max=nat.get("nni_max"),
                step_tol_stops=nat.get("step_tol_stops"), failures=nat.get("failures"))


def d_readings(wd, drywells=()):
    it = _records(wd)
    index = {n: i for i, n in enumerate(it["names"])}
    fb = it["feedback"]
    byk = by_chunk(it["records"])
    kstar = first_limit_chunk(byk, int(fb["max_iter"]), int(fb["max_halvings"]) + 1)
    z = np.load(os.path.join(wd, "coupled.npz"), allow_pickle=True)
    flag = np.asarray(z["fb_flag"], bool)
    out = dict(k_star=kstar, chunks=len(byk), flagged_chunks=[int(k) for k in sorted(byk) if bool(flag[k + 1])],
               evaluations={str(k): int(sum(len(v) for v in byk[k].values())) for k in sorted(byk)})
    if kstar is None:
        return out
    out["status"] = {str(k): ("flagged" if bool(flag[k + 1]) else "converged") for k in sorted(byk) if k >= kstar}
    out["k_star_attempts"] = {str(a): attempt_reading(byk[kstar][a], index, drywells) for a in sorted(byk[kstar])}
    ret = out["k_star_attempts"][str(max(byk[kstar]))]
    out["cell"] = dict(cls=ret["class_majority"], contraction=ret["contraction"], oscillating=ret["oscillating"])
    out["later_flagged"] = {str(k): dict(retained=attempt_reading(byk[k][max(byk[k])], index, drywells)) for k in out["flagged_chunks"] if k > kstar}
    before = [k for k in sorted(byk) if k < kstar and not bool(flag[k + 1])][-3:]
    out["native"] = dict(k_star=[native_of(r) for a in sorted(byk[kstar]) for r in byk[kstar][a]],
                         before={str(k): [native_of(r) for a in sorted(byk[k]) for r in byk[k][a]] for k in before})
    return out


def stage_D(out, only=None, log=print):
    import w4b2
    fl = _fl()
    for kind, ref in D_RUNS.items():
        tag = f"D_{kind}"
        if only and tag not in only.split(","):
            continue
        if fl._load_json(out, f"W4b2n_{tag}") is not None:
            continue
        psi, cfg, S_eff, kw = w4b2.v4_kw("loam", "dry", kind, "L1")
        _fresh(out, tag)
        wd = w.fresh(os.path.join(out, tag))
        t0 = time.perf_counter()
        cpl, res, host = w.run_coupled(cfg, kind, S_eff, wd, log=log, ic=("const", psi), archive_iterates=True, incremental=True, checkpoints=True,
                                       stop_flagged=S_STOP, wall_cap_s=CAP_MIN["D"] * 60.0, **kw)
        z = fl._npz(os.path.join(wd, "coupled.npz"))
        dws = [str(s) for s in (cpl["construction"].get("drywells") or {})] if isinstance(cpl["construction"].get("drywells"), dict) else []
        r = dict(prereg=PREREG, tag=tag, kind=kind, reference_dir=ref, psi=psi, S_eff=S_eff, construction_kw={k: v for k, v in kw.items()},
                 wall_s=time.perf_counter() - t0, stopped=cpl.get("stopped"), t_end_coupler=cpl["t_end_coupler"], chunks=cpl["chunks"],
                 D1=deck_identity(wd, os.path.join(SRC, ref)), D2=d_readings(wd, dws), coupled={k: v for k, v in cpl.items() if not isinstance(v, (list, dict))})
        r["M28"], r["parts_consistency"] = part_meter(z)
        r["old_meter"] = old_meter(z)
        r["books_L"] = float(cpl["host_resid_over_rain"]) * float(cpl["rain_m3"]) / L
        fl._save_json(out, f"W4b2n_{tag}", r)
        log(f"  D {tag}: stopped {r['stopped']}; k* {r['D2']['k_star']}; cell {r['D2'].get('cell')}; D1 {r['D1']['pass_']} "
            f"({r['D1']['compared']} compared, {r['D1']['n_bad']} bad, {len(r['D1']['missing_in_ref'])} missing); {r['wall_s']:.0f} s")


# ---- R ---------------------------------------------------------------------------------------------------------------
def stage_R(out, only=None, log=print):
    import w4b2
    import w4b1dd_diag as dd
    fl = _fl()
    D = fl._load_json(out, "W4b2n_D_rc_fo")
    if D is None:
        raise SystemExit("R needs W4b2n_D_rc_fo.json")
    kstar = D["D2"]["k_star"]
    dwd = os.path.join(out, "D_rc_fo")
    zD = fl._npz(os.path.join(dwd, "coupled.npz"))
    tD = np.asarray(zD["times"], float)
    k_stop = len(tD) - 2                                                # D's last chunk (the stop)
    ck_path = os.path.join(dwd, "checkpoints", f"c{kstar + 1:04d}.npz")
    ck = dd.load_ck(ck_path)
    ck_id = dict(checkpoint=ck_path, checkpoint_sha256=_sha256(ck_path))      # the stream header's start identity (review §4)
    psi, cfg, S_eff, kw = w4b2.v4_kw("loam", "dry", "rc_fo", "L1")
    recD = [r for r in _records(dwd)["records"] if kstar <= int(r["k"]) <= k_stop]
    for f in (1.0, 0.1):
        tag = f"R_f{f:g}"
        if only and tag not in only.split(","):
            continue
        if fl._load_json(out, f"W4b2n_{tag}") is not None:
            continue
        _fresh(out, tag)
        wd = w.fresh(os.path.join(out, tag))
        t0 = time.perf_counter()
        r = dict(prereg=PREREG, tag=tag, factor=f, k_star=kstar, k_stop=k_stop, t_start=float(tD[kstar]), t_end=float(tD[-1]), source="D_rc_fo")
        try:
            cpl, res, host = w.run_coupled(cfg, "rc_fo", S_eff, wd, log=log, ic=("const", psi), start=ck, src_dir=dwd,   # t_end: D's own (§7-1)
                                           stop_t=float(tD[-1]), host_tol_factor=f, archive_iterates=True, incremental=True,
                                           wall_cap_s=CAP_MIN["R"] * 60.0, log_header=ck_id, **kw)
            r["infeasible"] = None
        except RuntimeError as err:
            cpl, r["infeasible"] = None, f"stalled: {err}"
        except SystemExit as err:
            cpl, r["infeasible"] = None, f"ParFlow aborted (pftools sys.exit {err.code})"
        r["wall_s"] = time.perf_counter() - t0
        r["native"] = native_totals(wd)
        if cpl is not None:
            z = fl._npz(os.path.join(wd, "coupled.npz"))
            itR = _records(wd)
            recR, indexR = itR["records"], {n: i for i, n in enumerate(itR["names"])}
            byk = by_chunk(recR)
            flag = np.asarray(z["fb_flag"], bool)
            r.update(stopped=cpl.get("stopped"), times=[float(x) for x in z["times"]], flagged=int(flag[1:].sum()), chunks=int(len(z["times"]) - 1),
                     first_chunk={str(a): attempt_reading(byk[0][a], indexR) for a in sorted(byk[0])} if 0 in byk else None,
                     final_resid=float(byk[0][max(byk[0])][-1]["resid_max"]) if 0 in byk else None,
                     coupled={k: v for k, v in cpl.items() if not isinstance(v, (list, dict))})
            if f == 1.0:
                r["R0"] = dict(records=records_identical(recD, recR), times_equal=bool(np.array_equal(np.asarray(z["times"], float), tD[kstar:])))
                r["R0"]["passes"] = bool(r["R0"]["records"]["pass_"] and r["R0"]["times_equal"])
        fl._save_json(out, f"W4b2n_{tag}", r)
        log(f"  R {tag}: infeasible {r['infeasible']}; flagged {r.get('flagged')} of {r.get('chunks')}; final {r.get('final_resid')}; "
            f"R0 {r.get('R0', {}).get('passes')}; {r['wall_s']:.0f} s")


# ---- the summary -----------------------------------------------------------------------------------------------------
CLOCK_TOL = 1e-9                                                      # [d] a clock at its endpoint
SHARED_KEYS = ("soil", "level", "ic", "long")                         # the construction every T operand shares
PAIR_KEYS = ("run", "kind")                                           # ... and each compared pair besides
NOT_READABLE = ("stopped", "the baseline identity failed", "not complete", "not comparable")   # a reading names the first


def run_problems(r, factor):
    """Codex W4b-2n follow-up review (2026-10-11) §2: positive completion evidence for a full run -- no stop, the coupler's
    and the host's clocks at the requested endpoint, the registered host tolerance factor. A list of (class, text); [] =
    complete. The absence of a stop reason alone is not enough."""
    c = r.get("coupled") or {}
    out = []
    st = r.get("stopped") or c.get("stopped")
    if st:
        out.append(("stopped", f"stopped {st}"))
    te = c.get("t_end")
    for key in ("t_end_coupler", "t_end_host"):
        v = c.get(key)
        if te is None or v is None or not abs(float(v) - float(te)) <= CLOCK_TOL:
            out.append(("not complete", f"{key} {v} is not the requested endpoint {te}"))
    f = float(r.get("host_tol_factor", 1.0))
    if f != factor:
        out.append(("not comparable", f"host_tol_factor {f} (registered {factor})"))
    return out


def cross_problems(runs, pairs):
    """The operands of one comparison: one requested endpoint, one construction (SHARED_KEYS), each pair the same run."""
    out = []
    ends = {nm: (r.get("coupled") or {}).get("t_end") for nm, r in runs.items()}
    if any(v is None for v in ends.values()) or max(ends.values()) - min(ends.values()) > CLOCK_TOL:
        out.append(("not comparable", f"requested endpoints {ends}"))
    for k in SHARED_KEYS:
        vs = {nm: r.get(k) for nm, r in runs.items()}
        if len({json.dumps(v) for v in vs.values()}) > 1:
            out.append(("not comparable", f"{k} {vs}"))
    for x, y in pairs:
        for k in PAIR_KEYS:
            if runs[x].get(k) != runs[y].get(k):
                out.append(("not comparable", f"{x} vs {y}: {k} {runs[x].get(k)!r} != {runs[y].get(k)!r}"))
    return out


def window_problems(R0, R1):
    """R1's operands: each covers its window [t_start, t_end] (the times, not only the stop reason), on the registered
    factor; both the same window from the same checkpoint."""
    out = []
    for nm, r, f in (("R_f1", R0, 1.0), ("R_f0.1", R1, 0.1)):
        st, tt, t0, t1 = r.get("stopped"), r.get("times"), r.get("t_start"), r.get("t_end")
        if st and st.get("reason") != "window":
            out.append(("stopped", f"{nm}: stopped {st}"))
        if not tt or t0 is None or t1 is None or abs(float(tt[0]) - float(t0)) > CLOCK_TOL or float(tt[-1]) < float(t1) - CLOCK_TOL:
            out.append(("not complete", f"{nm}: times {None if not tt else (tt[0], tt[-1])} do not cover [{t0}, {t1}]"))
        if r.get("factor") != f:
            out.append(("not comparable", f"{nm}: factor {r.get('factor')} (registered {f})"))
    for k in ("t_start", "t_end"):
        a, b = R0.get(k), R1.get(k)
        if a is None or b is None or abs(float(a) - float(b)) > CLOCK_TOL:
            out.append(("not comparable", f"{k}: {a!r} != {b!r}"))
    for k in ("k_star", "source"):
        if R0.get(k) != R1.get(k):
            out.append(("not comparable", f"{k}: {R0.get(k)!r} != {R1.get(k)!r}"))
    return out


def _not_readable(probs):
    cls = {c for c, _ in probs}
    return next(c for c in NOT_READABLE if c in cls)


def summary_of(get, get_src, rc_native_f1):
    """The gates from the stage JSONs (`get(name)`), W4b-2's RC factor-1 JSON (`get_src(name)`) and its native totals
    (`rc_native_f1()`). Codex W4b-2n review (2026-10-10) §5: a stopped T run gets no T2-books / T2-sub reading (its measured
    values are kept under `partial`), and R1 is read only on a completed window with a passing R0 replay identity
    ('infeasible' first, as registered). Codex follow-up (2026-10-11) §2: every operand of a comparison -- the factor-1 FO
    baseline and W4b-2's RC run too -- needs positive completion evidence (`run_problems`, `window_problems`), one endpoint
    and one construction (`cross_problems`); T2-R also the baseline's T1 identity; else the reading is 'not readable (...)'
    with `ineligible` and `partial`, and the cost ratios are withheld (T2) or labelled `cost_partial` (R1). On complete runs
    the gates are those archived (test_w4b2n checks it)."""
    A, T1, Dfo, Drc, R0, R1, Tfo, Trc = (get(n) for n in ("W4b2n_A", "W4b2n_T_fo_f1", "W4b2n_D_rc_fo", "W4b2n_D_rc", "W4b2n_R_f1", "W4b2n_R_f0.1",
                                                           "W4b2n_T_fo_f01", "W4b2n_T_rc_f01"))
    g = dict(prereg=PREREG)
    if A:
        g["A"] = dict(readings=A["readings"], csub_all=A["csub_all"], E_max=A["E_max"])
    if T1:
        g["T1"] = T1["T1"]
    for nm, D in (("D_fo", Dfo), ("D_rc", Drc)):
        if D:
            g[nm] = dict(D1=D["D1"]["pass_"], k_star=D["D2"]["k_star"], cell=D["D2"].get("cell"), status=D["D2"].get("status"),
                         stopped=D["stopped"], M28=D["M28"]["passes"], wall_s=D["wall_s"])
    if R0:
        g["R0"] = R0.get("R0")
    if R0 and R1:
        inf = R1.get("infeasible") is not None
        wp = window_problems(R0, R1)
        if inf:
            reading = r1_reading(None, None, None, None, infeasible=True)
        elif not (R0.get("R0") or {}).get("passes"):
            reading = "not readable (the replay identity failed)"
        elif any(c in ("stopped", "not complete") for c, _ in wp):
            reading = "not readable (the window not completed)"
        elif wp:
            reading = "not readable (not comparable)"
        else:
            reading = r1_reading(R0.get("flagged"), R1.get("flagged"), R0.get("final_resid"), R1.get("final_resid"))
        cost = dict(wall=(R1["wall_s"] / R0["wall_s"]) if R0["wall_s"] else None, steps=(R1["native"]["steps"] / max(R0["native"]["steps"], 1)),
                    nni=(R1["native"]["nni_total"] / max(R0["native"]["nni_total"], 1)))
        g["R1"] = dict(reading=reading,
                       flagged_r0=R0.get("flagged"), flagged_r1=R1.get("flagged"), final_r0=R0.get("final_resid"), final_r1=R1.get("final_resid"))
        if inf or reading.startswith("not readable"):
            g["R1"]["cost_partial"] = cost                                # a partial or unreadable pair's cost, labelled
            if wp:
                g["R1"]["ineligible"] = [t for _, t in wp]
        else:
            g["R1"]["cost"] = cost
    if T1 and Tfo and Trc:
        ref_rc = get_src("W4b2_V4_rc_loam_wet_L1")
        T_all = (("T_fo_f1", T1, 1.0), ("T_fo_f01", Tfo, 0.1), ("T_rc_f01", Trc, 0.1))
        own = {t: run_problems(r, f) for t, r, f in T_all}
        own["W4b2_rc_f1"] = run_problems(ref_rc, 1.0)
        runs3 = {t: r for t, r, _ in T_all}
        runs4 = dict(runs3, W4b2_rc_f1=ref_rc)
        cross3 = cross_problems(runs3, [("T_fo_f1", "T_fo_f01")])
        cross4 = cross_problems(runs4, [("T_fo_f1", "T_fo_f01"), ("T_rc_f01", "W4b2_rc_f1")])
        ident = [] if (T1.get("T1") or {}).get("passes") else [("the baseline identity failed", "the T1 identity did not pass")]
        listed = lambda names, cross, extra=(): ([f"{nm}: {t}" for nm in names for _, t in own[nm]] + [f"cross: {t}" for _, t in cross]
                                                 + [f"T_fo_f1: {t}" for _, t in extra])
        flat = lambda names, cross, extra=(): [p for nm in names for p in own[nm]] + list(cross) + list(extra)
        stopped = {t: r["stopped"] for t, r, _ in T_all if r.get("stopped")}
        books = {f"{t}_{p}": dict(L=r["books_L"][p], passes=bool(abs(r["books_L"][p]) <= BOOKS_L)) for t, r in (("T_fo_f01", Tfo), ("T_rc_f01", Trc))
                 for p in ("coupled", "featureless")}
        pb = flat(runs3, cross3)
        if not pb:
            g["T2_books"] = dict(threshold_L=BOOKS_L, threshold_mm=BOOKS_L * L / AREA * 1e3, runs=books, factor1=dict(T_fo_f1=T1["books_L"]),
                                 reading=("books resolved at x0.1" if all(v["passes"] for v in books.values()) else "not resolved"))
        else:
            g["T2_books"] = dict(threshold_L=BOOKS_L, threshold_mm=BOOKS_L * L / AREA * 1e3, reading=f"not readable ({_not_readable(pb)})",
                                 stopped=stopped, ineligible=listed(runs3, cross3), partial=books, factor1=dict(T_fo_f1=T1["books_L"]))
        g["T2_sub"] = {t: (r["M28"]["passes"] if not own[t] else f"not readable ({_not_readable(own[t])})") for t, r, _ in T_all}
        if any(own[t] for t in runs3):
            g["T2_sub"]["partial"] = {t: r["M28"]["passes"] for t, r, _ in T_all if own[t]}
        pr = flat(runs4, cross4, ident)
        if not pr:
            dR = float(Tfo["R"]) - float(T1["R"])
            f = dR / (R_REF_FO - float(T1["R"]))
            g["T2_R"] = dict(dR_fo_L=dR / L, f=f, reading=t2_reading(f), dR_rc_L=(float(Trc["R"]) - float(ref_rc["R"])) / L,
                             increment_bias_f01=(float(Trc["R"]) - float(Tfo["R"])) / INC_REF - 1.0, increment_bias_f1=INC_BIAS_F1,
                             d_overflow_L=(Tfo["overflow_edge_m3"] - T1["overflow_edge_m3"]) / L, d_outlet_L=(Tfo["Q_outlet_m3"] - T1["Q_outlet_m3"]) / L,
                             d_exchange_L=(Tfo["exchange_m3"] - T1["exchange_m3"]) / L, flags=dict(T_fo_f01=Tfo["flags"]["count"], T_rc_f01=Trc["flags"]["count"]))
        else:
            g["T2_R"] = dict(reading=f"not readable ({_not_readable(pr)})", ineligible=listed(runs4, cross4, ident),
                             partial={nm: dict(R=r.get("R"), stopped=r.get("stopped"), t_end_coupler=(r.get("coupled") or {}).get("t_end_coupler"))
                                      for nm, r in runs4.items()})
        pc = flat(runs4, cross4)
        if not pc:
            g["T2_cost"] = dict(fo_wall=Tfo["coupled"]["wall_s"] / T1["coupled"]["wall_s"],
                                fo_steps=Tfo["native"]["coupled"]["steps"] / max(T1["native"]["coupled"]["steps"], 1),
                                fo_nni=Tfo["native"]["coupled"]["nni_total"] / max(T1["native"]["coupled"]["nni_total"], 1),
                                rc_wall=Trc["coupled"]["wall_s"] / ref_rc["coupled"]["wall_s"],
                                rc_native_f1=rc_native_f1(), rc_native_f01=Trc["native"]["coupled"],
                                fo_native_f1=T1["native"]["coupled"], fo_native_f01=Tfo["native"]["coupled"],
                                note="W4b-2's factor-1 walls ran beside other runs (T1's identical run: 600 s total vs W4b-2's 1020 s coupled); "
                                     "the RC wall ratio is confounded, its native counts are not")
            g["T2_cost"]["rc_steps"] = g["T2_cost"]["rc_native_f01"]["steps"] / max(g["T2_cost"]["rc_native_f1"]["steps"], 1)
            g["T2_cost"]["rc_nni"] = g["T2_cost"]["rc_native_f01"]["nni_total"] / max(g["T2_cost"]["rc_native_f1"]["nni_total"], 1)
        else:
            g["T2_cost"] = dict(reading=f"withheld ({_not_readable(pc)})", ineligible=listed(runs4, cross4),
                                partial=dict(fo_native_f1=T1["native"]["coupled"], fo_native_f01=Tfo["native"]["coupled"],
                                             rc_native_f01=Trc["native"]["coupled"], rc_native_f1=rc_native_f1(),
                                             wall_s={nm: (r.get("coupled") or {}).get("wall_s") for nm, r in runs4.items()}))
    return g


def stage_summary(out, log=print):
    fl = _fl()
    if fl._load_json(out, "W4b2n_gates") is not None:
        raise SystemExit("W4b2n_gates.json exists (immutable)")
    g = summary_of(lambda n: fl._load_json(out, n), lambda n: fl._load_json(SRC, n), lambda: native_totals(os.path.join(SRC, "V4_rc_loam_wet_L1")))
    fl._save_json(out, "W4b2n_gates", g)
    log(json.dumps(g, indent=1, default=float)[:4000])


# ---- the Codex review (2026-10-10): its numbers from the archives ----------------------------------------------------
def branch(rec, n_ch):
    """An iterate's channel contact branch: E (every channel no-flow), W (every channel head), M (mixed)."""
    c = rec["contact"][:n_ch]
    return "E" if all(x == "noflow" for x in c) else ("W" if all(x == "head" for x in c) else "M")


def lag_distance(resids, lag):
    """max |r_i - r_{i-lag}| / max(|r_i|, |r_{i-lag}|) on the full scaled residual vectors (fixed component order), i >= lag."""
    R = [np.asarray(r, float) for r in resids]
    return [float(np.abs(R[i] - R[i - lag]).max() / max(np.abs(R[i]).max(), np.abs(R[i - lag]).max(), 1e-300)) for i in range(lag, len(R))]


def attempt_trace(recs, n_ch, dw=None):
    """The review's per-iterate table on one attempt: channel sums (the drywell, position `dw`, apart)."""
    ch = slice(0, n_ch)
    out = dict(branches="".join(branch(r, n_ch) for r in recs), resid_max=[float(r["resid_max"]) for r in recs],
               omega_in=[r["omega_in"] for r in recs], omega_out=[r["omega_out"] for r in recs],
               V_mid_in_sum=[float(np.sum(r["V_mid_in"][ch])) for r in recs], V_mid_in_min=[float(np.min(r["V_mid_in"][ch])) for r in recs],
               V_mid_out_sum=[float(np.sum(r["V_mid_out"][ch])) for r in recs], E_proposal_sum=[float(np.sum(r["E_proposal"][ch])) for r in recs],
               accepted_sum=[float(np.sum(r["accepted"][ch])) for r in recs], inflow_sum=[float(np.sum(r["inflow"][ch])) for r in recs],
               wet_frac_min=[float(np.min(r["wet_frac"][ch])) for r in recs],
               lag={str(L_): lag_distance([r["resid_scaled"] for r in recs], L_) for L_ in (1, 2, 3)})
    if dw is not None:
        out["drywell"] = dict(contact=[r["contact"][dw] for r in recs], E_proposal=[float(r["E_proposal"][dw]) for r in recs],
                              accepted=[float(r["accepted"][dw]) for r in recs], V_mid_in=[float(r["V_mid_in"][dw]) for r in recs])
    return out


def empty_iterates(records, n_ch):
    """On the chunks that deliver inflow to the channels: every E-branch iterate, at it 0 (the chunk-start state) or reached
    by the update (it > 0) -- the latter's channel V_mid_in strictly negative, and the omega that produced it. Iterates of
    chunks without inflow (empty throughout) are counted apart."""
    live = [r for r in records if float(np.sum(r["inflow"][:n_ch])) > 0.0]
    e0 = [r for r in live if branch(r, n_ch) == "E" and r["it"] == 0]
    eu = [r for r in live if branch(r, n_ch) == "E" and r["it"] > 0]
    return dict(no_inflow_iterates=len(records) - len(live),
                at_start=len(e0), at_start_exactly_zero=int(sum(all(float(v) == 0.0 for v in r["V_mid_in"][:n_ch]) for r in e0)),
                by_update=len(eu), by_update_negative=int(sum(min(r["V_mid_in"][:n_ch]) < 0.0 for r in eu)),
                by_update_omega_ge_1=int(sum((r["omega_in"] or 0.0) >= 1.0 for r in eu)),
                by_update_omega_min=(float(min(r["omega_in"] for r in eu)) if eu else None),
                W_iterates=int(sum(branch(r, n_ch) == "W" for r in live)), M_iterates=int(sum(branch(r, n_ch) == "M" for r in live)))


def wet_area_limit(w_, D_, h_ae_f):
    """The channel's wet fraction as d -> 0+ (coupler.contacts): the bottom w / (2D + w) plus the fringe's sidewalls."""
    per = 2.0 * D_ + w_
    fr = 2.0 * min(-float(h_ae_f), D_) / per
    return dict(w=float(w_), D=float(D_), h_ae_f=float(h_ae_f), bottom=float(w_ / per), fringe_sidewalls=float(fr), total=float(w_ / per + fr))


def part_maxima(z, t0=0.0):
    names = [str(x) for x in np.asarray(z["part_names"], dtype=object)]
    m = closure_meter(*(np.asarray(z[k], float)[1:] for k in ("part_dS", "part_Q", "part_F")), src=np.asarray(z["part_src"], float)[1:])
    t = np.asarray(z["times"], float)
    at = lambda loc: None if loc is None else dict(chunk=int(loc[0]), part=names[loc[1]], t_end=float(t[loc[0] + 1]),
                                                     e=float(m["e"][loc]), g=float(m["g"][loc]))
    top = np.argsort(m["per_part_max_abs"])[::-1][:3]
    return dict(E=m["E"], G=m["G"], passes=m["passes"], max_abs=m["max_abs"], max_abs_at=at(m["max_abs_at"]), max_rel=m["max_rel"],
                max_rel_at=at(m["max_rel_at"]), parts=len(names), parts_active=int(np.sum(m["per_part_G"] > 0)),
                top_parts_by_max_abs={names[i]: dict(max_abs=float(m["per_part_max_abs"][i]), max_rel=float(m["per_part_max_rel"][i])) for i in top})


def stage_review(out, log=print):
    """The review's numbers -> W4b2n_review.json (written once). Archives read only; no simulation."""
    fl = _fl()
    if fl._load_json(out, "W4b2n_review") is not None:
        raise SystemExit("W4b2n_review.json exists (immutable)")
    import w4b2
    from pids_network.sidecar.coupler import H_AE_SAND
    t0 = time.perf_counter()
    get = lambda n: fl._load_json(out, n)
    res = dict(prereg=PREREG, review=REVIEW, units="m^3 and m^3/d unless named; residuals scaled by tol_p", label="post hoc: archives read only")
    res["traces"], res["empty_iterates"] = {}, {}
    for tag, src in (("D_fo", "D_rc_fo"), ("D_rc", "D_rc"), ("R_f0.1", "R_f0.1")):
        it = _records(os.path.join(out, src))
        sids = it.get("sids") or []
        n_seg = len(it["records"][0]["contact"])
        J = get(f"W4b2n_{src}") if src.startswith("D") else get("W4b2n_D_rc_fo")
        kstar = J["D2"]["k_star"]
        k0 = 0 if src.startswith("R") else kstar
        dw = n_seg - 1 if src == "D_rc" else None
        n_ch = n_seg - 1 if src == "D_rc" else n_seg
        byk = by_chunk(it["records"])
        res["traces"][tag] = dict(chunk=k0, k_star=kstar, attempts={str(a): attempt_trace(byk[k0][a], n_ch, dw) for a in sorted(byk[k0])})
        res["empty_iterates"][tag] = empty_iterates(it["records"], n_ch)
    psi, cfg, S_eff, kw = w4b2.v4_kw("loam", "dry", "rc_fo", "L1")
    netw = w.chain(cfg, "rc_fo", S_eff, profile=kw.get("profile", "continuous"), **(kw.get("chain_kw") or {}))[0]
    s0 = netw.segments[0]
    res["wet_area_limit"] = wet_area_limit(s0.w, s0.D, H_AE_SAND)
    res["wet_area_limit"]["observed_min_on_W_at_k_star_fo"] = float(min(min(a["wet_frac_min"][i] for i, b in enumerate(a["branches"]) if b == "W")
                                                                      for a in res["traces"]["D_fo"]["attempts"].values()))
    res["M28_per_part"] = {}
    for d in ("T_fo_f1", "T_fo_f01", "T_rc_f01", "D_rc_fo", "D_rc", "R_f1", "R_f0.1"):
        z = fl._npz(os.path.join(out, d, "coupled.npz"))
        e = part_maxima(z)
        J = get(f"W4b2n_{d}")
        e["E_saved"] = (J or {}).get("M28", {}).get("E")
        res["M28_per_part"][d] = e
    T1, Tfo, Trc = get("W4b2n_T_fo_f1"), get("W4b2n_T_fo_f01"), get("W4b2n_T_rc_f01")
    ref_rc = fl._load_json(SRC, "W4b2_V4_rc_loam_wet_L1")
    chunks = lambda d: int(len(np.asarray(fl._npz(d)["times"])) - 1)
    dR_fo, dR_rc = float(Tfo["R"]) - float(T1["R"]), float(Trc["R"]) - float(ref_rc["R"])
    def1, def01 = R_REF_FO - float(T1["R"]), R_REF_FO - float(Tfo["R"])
    res["T2_R_split"] = dict(signed_recovery_f=dR_fo / def1, abs_sensitivity_over_deficit=abs(dR_fo) / def1,
                             dR_fo_L=dR_fo / L, dR_rc_L=dR_rc / L, deficit_f1_L=def1 / L, deficit_f01_L=def01 / L,
                             abs_dR_over_loam_diff=dict(fo=abs(dR_fo) / L / LOAM_DIFF_L, rc=abs(dR_rc) / L / LOAM_DIFF_L),
                             chunks=dict(fo_f1=chunks(os.path.join(out, "T_fo_f1", "coupled.npz")), fo_f01=chunks(os.path.join(out, "T_fo_f01", "coupled.npz")),
                                         rc_f1=chunks(os.path.join(SRC, "V4_rc_loam_wet_L1", "coupled.npz")), rc_f01=chunks(os.path.join(out, "T_rc_f01", "coupled.npz"))),
                             books_change_L=dict(fo=(Tfo["books_L"]["coupled"] - T1["books_L"]["coupled"])),
                             note="f < 0.1 is directional recovery (t2_reading); one tolerance pair through the full adaptive algorithm, not an error bound")
    R0, R1 = get("W4b2n_R_f1"), get("W4b2n_R_f0.1")
    res["R1_flags"] = dict(flagged_r0=R0["flagged"], flagged_r1=R1["flagged"], converted=int(R0["flagged"] - R1["flagged"]), chunks=R1["chunks"],
                           stopped=dict(R_f1=R0["stopped"], R_f01=R1["stopped"]))
    g = summary_of(get, lambda n: fl._load_json(SRC, n), lambda: native_totals(os.path.join(SRC, "V4_rc_loam_wet_L1")))
    res["gates_reproduced"] = bool(json.loads(json.dumps(g, default=float)) == get("W4b2n_gates"))
    res["wall_s"] = time.perf_counter() - t0
    fl._save_json(out, "W4b2n_review", res)
    log(json.dumps({k: v for k, v in res.items() if k not in ("traces",)}, indent=1, default=float)[:6000])


STAGES = {"A": stage_A, "T1": stage_T1, "D": stage_D, "R": stage_R, "T2": stage_T2, "summary": stage_summary, "review": stage_review}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True, choices=list(STAGES))
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--only", default=None)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    fn = STAGES[a.stage]
    if a.stage in ("D", "R", "T2"):
        fn(a.out, only=a.only)
    else:
        fn(a.out)


if __name__ == "__main__":
    main()
