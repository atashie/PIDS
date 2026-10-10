#!/usr/bin/env python3
"""W4b-2n (docs/plans/2026-10-09-W4b-2n-numerical-probes-prereg.md): the numerical probes.

    A        M28 at segment resolution on every completed W4b-2 coupled run (archives only) -> W4b2n_A.json
    T1       FO loam wet L1 + featureless at host factor 1, the identity with W4b-2      -> W4b2n_T_fo_f1.json
    D        FO / RC loam dry L1, coupled only, from t = 0 to the stop rule               -> W4b2n_D_rc_fo.json, W4b2n_D_rc.json
    R        D_fo's first limit chunk window replayed at host factor 1 / 0.1               -> W4b2n_R_f1.json, W4b2n_R_f0.1.json
    T2       FO and RC loam wet L1 + featureless at host factor 0.1                         -> W4b2n_T_fo_f01.json, W4b2n_T_rc_f01.json
    summary  the gates, readings and predictions                                          -> W4b2n_gates.json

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
    e = dict(E=m["E"], E_net=m["E_net"], G=m["G"], max_abs=m["max_abs"], max_rel=m["max_rel"], bound=m["bound"], passes=m["passes"],
             eps_abs=m["eps_abs"], eps_rel=m["eps_rel"])
    if names is not None:
        e["per_part"] = {str(n): dict(E=float(a), G=float(b)) for n, a, b in zip(names, m["per_part_E"], m["per_part_G"])}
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
    ck = dd.load_ck(os.path.join(dwd, "checkpoints", f"c{kstar + 1:04d}.npz"))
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
                                           wall_cap_s=CAP_MIN["R"] * 60.0, **kw)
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
def stage_summary(out, log=print):
    fl = _fl()
    if fl._load_json(out, "W4b2n_gates") is not None:
        raise SystemExit("W4b2n_gates.json exists (immutable)")
    get = lambda n: fl._load_json(out, n)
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
        g["R1"] = dict(reading=r1_reading(R0.get("flagged"), R1.get("flagged"), R0.get("final_resid"), R1.get("final_resid"), infeasible=inf),
                       flagged_r0=R0.get("flagged"), flagged_r1=R1.get("flagged"), final_r0=R0.get("final_resid"), final_r1=R1.get("final_resid"),
                       cost=dict(wall=(R1["wall_s"] / R0["wall_s"]) if R0["wall_s"] else None, steps=(R1["native"]["steps"] / max(R0["native"]["steps"], 1)),
                                 nni=(R1["native"]["nni_total"] / max(R0["native"]["nni_total"], 1))))
    if T1 and Tfo and Trc:
        rd = lambda r: r["stopped"] is None
        books = {f"{t}_{p}": dict(L=r["books_L"][p], passes=bool(abs(r["books_L"][p]) <= BOOKS_L)) for t, r in (("T_fo_f01", Tfo), ("T_rc_f01", Trc))
                 for p in ("coupled", "featureless")}
        g["T2_books"] = dict(threshold_L=BOOKS_L, threshold_mm=BOOKS_L * L / AREA * 1e3, runs=books, factor1=dict(T_fo_f1=T1["books_L"]),
                             reading=("books resolved at x0.1" if all(v["passes"] for v in books.values()) else "not resolved"))
        g["T2_sub"] = dict(T_fo_f1=T1["M28"]["passes"], T_fo_f01=Tfo["M28"]["passes"], T_rc_f01=Trc["M28"]["passes"])
        if rd(Tfo) and rd(Trc):
            dR = float(Tfo["R"]) - float(T1["R"])
            f = dR / (R_REF_FO - float(T1["R"]))
            ref_rc = fl._load_json(SRC, "W4b2_V4_rc_loam_wet_L1")
            g["T2_R"] = dict(dR_fo_L=dR / L, f=f, reading=t2_reading(f), dR_rc_L=(float(Trc["R"]) - float(ref_rc["R"])) / L,
                             increment_bias_f01=(float(Trc["R"]) - float(Tfo["R"])) / INC_REF - 1.0, increment_bias_f1=INC_BIAS_F1,
                             d_overflow_L=(Tfo["overflow_edge_m3"] - T1["overflow_edge_m3"]) / L, d_outlet_L=(Tfo["Q_outlet_m3"] - T1["Q_outlet_m3"]) / L,
                             d_exchange_L=(Tfo["exchange_m3"] - T1["exchange_m3"]) / L, flags=dict(T_fo_f01=Tfo["flags"]["count"], T_rc_f01=Trc["flags"]["count"]))
        else:
            g["T2_R"] = dict(reading="not readable (stopped)", stopped=dict(T_fo_f01=Tfo["stopped"], T_rc_f01=Trc["stopped"]))
        g["T2_cost"] = dict(fo_wall=Tfo["coupled"]["wall_s"] / T1["coupled"]["wall_s"],
                            fo_steps=Tfo["native"]["coupled"]["steps"] / max(T1["native"]["coupled"]["steps"], 1),
                            fo_nni=Tfo["native"]["coupled"]["nni_total"] / max(T1["native"]["coupled"]["nni_total"], 1),
                            rc_wall=Trc["coupled"]["wall_s"] / fl._load_json(SRC, "W4b2_V4_rc_loam_wet_L1")["coupled"]["wall_s"],
                            rc_native_f1=native_totals(os.path.join(SRC, "V4_rc_loam_wet_L1")), rc_native_f01=Trc["native"]["coupled"],
                            fo_native_f1=T1["native"]["coupled"], fo_native_f01=Tfo["native"]["coupled"],
                            note="W4b-2's factor-1 walls ran beside other runs (T1's identical run: 600 s total vs W4b-2's 1020 s coupled); "
                                 "the RC wall ratio is confounded, its native counts are not")
        g["T2_cost"]["rc_steps"] = g["T2_cost"]["rc_native_f01"]["steps"] / max(g["T2_cost"]["rc_native_f1"]["steps"], 1)
        g["T2_cost"]["rc_nni"] = g["T2_cost"]["rc_native_f01"]["nni_total"] / max(g["T2_cost"]["rc_native_f1"]["nni_total"], 1)
    fl._save_json(out, "W4b2n_gates", g)
    log(json.dumps(g, indent=1, default=float)[:4000])


STAGES = {"A": stage_A, "T1": stage_T1, "D": stage_D, "R": stage_R, "T2": stage_T2, "summary": stage_summary}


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
