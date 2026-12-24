#!/usr/bin/env python3
"""The strip tool's reader (registration d4df945 §4, §5, parts A-E; build addendum §9). Reads only; writes a JSON (never
over one that exists).

  read_strip.py OUT_JSON K1_JSON

- Validity of every run (K0, K4, K5: strip_gates); a run of fa1e52a (SS1, SS4) has no site totals in its summary, and K5
  reads the ones computed here from its files.
- The comparison contract (§4): for a pair, a the run under test and b the comparator, e = |a - b| / mark(b) for every gated
  reading of every unit (1 to N) and of the end (chain_gates' marks, required readings and null rules); crossings against
  b's final outflow. K2: A1 against SS2 (loam), SS5 against A2 (clay), every e <= 1. K3: A3 against SS2, A4 against SS5,
  every e <= 0.25, and the run under test saved with the largest step 0.00125 d (the comparator 0.0025 d).
- SS2 and SS5 are read from K1 (a)'s reruns through the built code (identical to the archive in every archived value, and
  with the site totals); SS1 and SS4 from the sloped test's archive.
- The outcome per soil (§5): Verification failed (K1); Incomplete (a run of A or B of the soil missing, capped, stalled or
  failing K0, K4 or K5, or a K2 or K3 comparison that cannot be made); Mesh or step dependence not excluded (K2 or K3
  fails); Qualified for the first version.
- Parts C, D, E (descriptive), each only on two valid runs, else the reason and no number. C: e of the open run against
  the closed one, the reach (units counted from the downslope end up to the most upslope unit with any gated e over 1; the
  end apart), the site totals of both, B. D: site totals of the strip with features and of the control, their differences
  in L/m and as shares of the rain, the outlets' peak, t10, t50, t90 (own final), per unit the change of subsurface water.
  E: the lowered table's site totals beside the registered table's, and the features' effect at both.
- Reported for every run: the site totals and shares of the rain, per plane the net and gross subsurface flow by the end,
  per unit the change of subsurface water, the costs, the saved data of §4 (an archived run of fa1e52a lacks the new
  settings and start.npz: reported as missing); for part B, log2 of the wall ratios."""
import csv
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "reading_strip"))
import case  # noqa: E402
import chain_gates as cg  # noqa: E402
import chain_read as cr  # noqa: E402
import strip9  # noqa: E402
import strip_gates as sg  # noqa: E402
import strip_runs as sr  # noqa: E402
from model import Model  # noqa: E402

L = 1000.0
READINGS = ("storm", "end")
HALF_STEP, REGISTERED_STEP = 0.00125, 0.0025
SLOPE_ROOT = os.path.expanduser("~/parflow-runs/unit2d_slope")
ARCHIVED = dict(SS1="SS1_strip_loam_long_F2_S0.02", SS4="SS4_strip_clay_long_F1_S0.02")
SOIL_RUNS = dict(loam=["A1", "A3", "B1", "B3", "B5"], clay=["A2", "A4", "B2", "B4", "B6"])
K2_PAIRS = dict(loam=("A1", "SS2"), clay=("SS5", "A2"))
K3_PAIRS = dict(loam=("A3", "SS2"), clay=("A4", "SS5"))
C_PAIRS = dict(loam_9=("C1", "SS2"), clay_9=("C2", "SS5"), loam_36=("C3", "B3"), clay_36=("C4", "B4"))
D_PAIRS = dict(loam_10=("SS2", "D1"), clay_10=("SS5", "D2"), loam_2=("SS1", "D3"), clay_2=("SS4", "D4"))
E_SETS = dict(loam=("E1", "SS2", "E3", "D1"), clay=("E2", "SS5", "E4", "D2"))
SHARE_KEYS = ("Q_L", "dW_L", "dSurf_L", "B_out_L", "B_in_L", "B_L")
DIFF_KEYS = ("Q_L", "dW_L", "dSurf_L", "B_L")


def run_dir(code):
    if code in ("SS2", "SS5"):
        return {j["name"]: j["out"] for j in sr.jobs("verify")}[f"V_a_{code}"]
    if code in ARCHIVED:
        return os.path.join(SLOPE_ROOT, ARCHIVED[code])
    return os.path.join(sr.ROOT, sr.run_name(code))


def _json(d, name):
    return json.load(open(os.path.join(d, name)))


def _site_from_files(d, s, st, rebuild_start=False):
    """The site totals from the run's files. The start is start.npz, or, without it (an archived run of fa1e52a) or with
    rebuild_start, rebuilt from the settings' recipe (defaults: x0 = 0, the table 0.35 m: fa1e52a's start)."""
    sm = strip9.StripMesh(case.make_mesh(st["unit_mesh"]), st["n_units"])
    features = st.get("features", True)
    model = Model(sm, st["soil"], features, st["mode"], st["eps"], slope=st.get("slope", 0.0),
                  sheet_slope=st.get("sheet_slope", 0.02), open_end_H=st.get("open_end_H"))
    p = os.path.join(d, "start.npz")
    u0 = np.load(p)["u"] if os.path.exists(p) and not rebuild_start else \
        case.initial_state(model, st.get("x0", 0.0), st.get("z_table", case.Z_WT))
    st0 = strip9.StripMeters(model, sm, u0).st0
    z = np.load(os.path.join(d, "series.npz"))
    dw = L * (np.asarray(z["stor"][-1]) - st0["stor"])
    bo, bi = s.get("B_out_L", 0.0), s.get("B_in_L", 0.0)
    t = dict(rain_L=s["rain_L"], Q_L=s["outlet_L"], dW_L=float(dw.sum()), dSurf_L=float(L * (np.asarray(z["pond"][-1])
             - st0["pond"]).sum()), B_out_L=bo, B_in_L=bi, B_L=bo - bi, dW_unit_L=dw.tolist())
    if features and s.get("readings"):
        last = list(s["readings"].values())[-1]
        t.update(F_sum_L=float(sum(last["F"])), CI_sum_L=float(sum(last["CI"])))
    return t


def site_totals(d):
    """§4's site totals [L/m] and their shares of the rain (F and C + I sums are exchange totals: no share)."""
    s, st = _json(d, "summary.json"), _json(d, "settings.json")
    if "site" in s:
        t = dict(s["site"], source="summary")
    else:
        t = dict(_site_from_files(d, s, st), source="files")
    for k in SHARE_KEYS:
        t[f"{k}_share"] = (t[k] / t["rain_L"]) if t["rain_L"] else None
    return t


def run_valid(d):
    if not os.path.isdir(d) or not os.path.exists(os.path.join(d, "summary.json")):
        return dict(ok=False, why="missing")
    s = _json(d, "summary.json")
    site = None
    if "site" not in s and s.get("outcome") == "completed" and os.path.exists(os.path.join(d, "series.npz")):
        site = _site_from_files(d, s, _json(d, "settings.json"))
    r = dict(k0=sg.k0(d), k4=sg.k4(d), k5=sg.k5(d, site=site))
    r["ok"] = bool(r["k0"]["ok"] and r["k4"]["ok"] and r["k5"]["ok"])
    return r


def how_it_ended(d, v):
    if v.get("why") == "missing":
        return "missing"
    cap = json.load(open(d.rstrip("/") + ".cap.json")) if os.path.exists(d.rstrip("/") + ".cap.json") else {}
    if cap.get("capped"):
        return "capped"
    out = _json(d, "summary.json").get("outcome")
    if out != "completed":
        return f"stalled ({out})"
    return "fails " + ", ".join(k.upper() for k in ("k0", "k4", "k5") if not v[k]["ok"])


def _n(d):
    return _json(d, "settings.json")["n_units"]


def pair_e(a, b):
    """e = |a - b| / mark(b) over every gated reading of every unit and of the end; crossings against b's final outflow."""
    n = _n(b)
    if _n(a) != n:
        raise ValueError(f"{a} has {_n(a)} units, {b} has {n}")
    ua, ub = cr.strip_quantities(a), cr.strip_quantities(b)
    fb = cr.strip_end(b)["final_L"]
    ea, eb = cr.strip_end(a, ref_final_L=fb), cr.strip_end(b, ref_final_L=fb)
    e = {}
    for k in range(n):
        qa, qb = (ua[k] if k < len(ua) else {}), (ub[k] if k < len(ub) else {})
        for key in cg.required_unit_keys(READINGS):
            e[f"u{k + 1} {key}"] = cg._e(key, qa.get(key, "missing"), qb.get(key, "missing"))
    for key in cg.required_end_keys(eb, READINGS):
        e[f"end {key}"] = cg._e(key, ea.get(key, "missing"), eb.get(key, "missing"))
    return e


def k2(a, b):
    e = pair_e(a, b)
    over = {k: v for k, v in e.items() if v > 1.0}
    return dict(ok=bool(e and not over), over=over, worst=max(e.items(), key=lambda kv: kv[1]) if e else None, e=e)


def k3(a, b):
    ta = _json(a, "settings.json")["solver"]["dt_max"]
    tb = _json(b, "settings.json")["solver"]["dt_max"]
    e = pair_e(a, b)
    over = {k: v for k, v in e.items() if v > 0.25}
    step_ok = bool(ta == HALF_STEP and tb == REGISTERED_STEP)
    return dict(ok=bool(e and not over and step_ok), over=over, step_ok=step_ok, test_dt_max=ta, comp_dt_max=tb,
                worst=max(e.items(), key=lambda kv: kv[1]) if e else None, e=e)


def reach(e, n):
    units = [k for k in range(1, n + 1) if any(v > 1.0 for lab, v in e.items() if lab.startswith(f"u{k} "))]
    return n - min(units) + 1 if units else 0


def _pair_why(*dirs):
    for d in dirs:
        v = run_valid(d)
        if not v["ok"]:
            return f"{'missing' if v.get('why') == 'missing' else 'invalid'}: {os.path.basename(d)} ({how_it_ended(d, v)})"
    return None


def part_c(open_d, closed_d):
    why = _pair_why(open_d, closed_d)
    if why:
        return dict(compared=False, why=why)
    e = pair_e(open_d, closed_d)
    so, sc = site_totals(open_d), site_totals(closed_d)
    return dict(compared=True, e={k: v for k, v in e.items() if k.startswith("u")},
                end_e={k: v for k, v in e.items() if k.startswith("end")}, reach=reach(e, _n(closed_d)),
                over={k: v for k, v in e.items() if v > 1.0 and k.startswith("u")}, site_open=so, site_closed=sc,
                B_out_L=so["B_out_L"], B_in_L=so["B_in_L"], B_L=so["B_L"])


def _outlet(d):
    e = cr.strip_end(d)
    return {k: e.get(k) for k in ("outlet@storm", "outlet@end", "peak", "t10", "t50", "t90", "final_L")}


def _difference(f, c):
    out = {k: f[k] - c[k] for k in DIFF_KEYS}
    out.update({f"{k}_share": (out[k] / f["rain_L"]) if f["rain_L"] else None for k in DIFF_KEYS})
    return out


def part_d(feat_d, ctrl_d):
    why = _pair_why(feat_d, ctrl_d)
    if why:
        return dict(compared=False, why=why)
    f, c = site_totals(feat_d), site_totals(ctrl_d)
    return dict(compared=True, site=dict(features=f, control=c), difference=_difference(f, c),
                outlet=dict(features=_outlet(feat_d), control=_outlet(ctrl_d)),
                dW_unit_L=dict(features=f["dW_unit_L"], control=c["dW_unit_L"]))


def part_e(low, reg, low_ctrl, reg_ctrl):
    out = {}
    why = _pair_why(low, reg)
    out["compared_totals"] = why is None
    if why:
        out["why_totals"] = why
    else:
        a, b = site_totals(low), site_totals(reg)
        out.update(site_low=a, site_registered=b, low_minus_registered=_difference(a, b))
    why = _pair_why(low, low_ctrl, reg, reg_ctrl)
    out["compared_effects"] = why is None
    if why:
        out["why_effects"] = why
    else:
        out["effect_low"] = _difference(site_totals(low), site_totals(low_ctrl))
        out["effect_registered"] = _difference(site_totals(reg), site_totals(reg_ctrl))
    return out


def costs(d):
    s, st = _json(d, "summary.json"), _json(d, "settings.json")
    cj = d.rstrip("/") + ".cap.json"
    cap = json.load(open(cj)) if os.path.exists(cj) else {}
    rows = list(csv.DictReader(open(os.path.join(d, "steps.csv"))))
    acc = [r for r in rows if r["ok"] == "1"]
    dts = np.array([float(r["dt"]) for r in acc])
    over = dts > HALF_STEP
    return dict(wall_s=cap.get("wall_s"), maxrss_bytes=cap.get("maxrss_bytes"), cells=st.get("cells"),
                accepted=s.get("accepted"), failed=s.get("failed"), failed_by_reason=s.get("failed_by_reason"),
                share_steps_over_half=float(over.mean()) if len(dts) else None,
                share_time_over_half=float(dts[over].sum() / dts.sum()) if len(dts) else None,
                fallback_accepted=sum(1 for r in acc if r.get("ptc_iters", "") != ""),
                fallback_all=sum(1 for r in rows if r.get("ptc_iters", "") != ""),
                iters_accepted=sum(int(r["iters"]) for r in acc), iters_all=sum(int(r["iters"]) for r in rows),
                smallest_step_after_failure=s.get("smallest_step_after_failure"))


SAVED_SETTINGS = ("anchor", "x0", "z_table", "open_end_H", "features", "solver", "phases", "n_units", "slope", "sheet_slope")


def saved(d):
    """§4's saved data, reported per run (not a gate): the settings, start.npz, every phase-end state, last_accepted.npz,
    steps.csv, series.npz with its per-step B_out and B_in."""
    st = _json(d, "settings.json") if os.path.exists(os.path.join(d, "settings.json")) else {}
    missing = [f"settings {k}" for k in SAVED_SETTINGS if k not in st]
    files = ["settings.json", "start.npz", "last_accepted.npz", "steps.csv", "series.npz", "summary.json"]
    files += [f"state_{p[0]}.npz" for p in st.get("phases", [])]
    missing += [f for f in files if not os.path.exists(os.path.join(d, f))]
    if os.path.exists(os.path.join(d, "series.npz")):
        z = np.load(os.path.join(d, "series.npz"))
        missing += [f"series {k}" for k in ("B_out_step", "B_in_step") if k not in z.files]
    return dict(ok=not missing, missing=missing)


def planes(d):
    s = _json(d, "summary.json")
    r = list(s["readings"].values())[-1]
    n = _n(d)
    return [dict(plane=k, gross_pos_L=r["plane_sub_pos"][k], gross_neg_L=r["plane_sub_neg"][k],
                 net_L=r["plane_sub_pos"][k] - r["plane_sub_neg"][k]) for k in range(1, n)]


def log2_ratios(w):
    def lr(a, b):
        return math.log2(w[a] / w[b]) if w.get(a) and w.get(b) else None
    two = "9_to_36_over_two_doublings_2pct"                        # the reviewer's ruling 13: not an 18-to-36 exponent
    return dict(loam={"9_to_18": lr("B1", "SS2"), "18_to_36": lr("B3", "B1"), two: lr("B5", "SS1")},
                clay={"9_to_18": lr("B2", "SS5"), "18_to_36": lr("B4", "B2"), two: lr("B6", "SS4")})


def soil_outcome(k1_ok, valid, k2_ok, k3_ok):
    if not k1_ok:
        return dict(outcome="Verification failed")
    bad = sorted(c for c, v in valid.items() if not v["ok"])
    if bad:
        return dict(outcome="Incomplete", runs=bad)
    if k2_ok is None or k3_ok is None:
        return dict(outcome="Incomplete", why="a K2 or K3 comparison could not be made")
    if not (k2_ok and k3_ok):
        return dict(outcome="Mesh or step dependence not excluded")
    return dict(outcome="Qualified for the first version")


def _gate(fn, pair, valid):
    a, b = pair
    if not (valid[a]["ok"] and valid[b]["ok"]):
        return None, dict(evaluated=False, why=f"needs {a} and {b} valid")
    r = fn(run_dir(a), run_dir(b))
    return r["ok"], dict(r, evaluated=True)


def read_all(out, k1_json):
    if os.path.exists(out):
        raise SystemExit(f"{out} exists: a written JSON is not rewritten")
    k1 = json.load(open(k1_json))
    k1_ok = k1.get("K1_passes") is True
    res = dict(k1_json=k1_json, k1_passes=k1_ok)
    if not k1_ok:
        res["outcomes"] = dict(loam="Verification failed", clay="Verification failed")
        json.dump(res, open(out, "w"), indent=1, default=float)
        return res
    codes = sr.ORDER + ["SS1", "SS2", "SS4", "SS5"]
    valid = {c: run_valid(run_dir(c)) for c in codes}
    runs = {}
    for c in codes:
        d = run_dir(c)
        info = dict(dir=d, valid=valid[c])
        if valid[c].get("why") != "missing":
            info["ended"] = "valid" if valid[c]["ok"] else how_it_ended(d, valid[c])
            info["costs"] = costs(d)
            info["saved"] = saved(d)
            if valid[c]["ok"]:
                info.update(site=site_totals(d), planes=planes(d))
        runs[c] = info
    res["runs"] = runs
    res["k2"], res["k3"], res["outcomes"], res["incomplete_runs"] = {}, {}, {}, {}
    for soil in ("loam", "clay"):
        ok2, res["k2"][soil] = _gate(k2, K2_PAIRS[soil], valid)
        ok3, res["k3"][soil] = _gate(k3, K3_PAIRS[soil], valid)
        o = soil_outcome(k1_ok, {c: valid[c] for c in SOIL_RUNS[soil]}, ok2, ok3)
        res["outcomes"][soil] = o["outcome"]
        res[f"outcome_{soil}"] = o
        res["incomplete_runs"][soil] = {c: how_it_ended(run_dir(c), valid[c]) for c in SOIL_RUNS[soil] if not valid[c]["ok"]}
    try:
        base = sr.base_walls()
    except OSError:
        base = {}
    walls = dict(base)
    walls.update({c: runs[c]["costs"]["wall_s"] for c in ("B1", "B2", "B3", "B4", "B5", "B6")
                  if valid[c]["ok"] and "costs" in runs[c]})
    res["part_b"] = dict(log2_wall_ratios=log2_ratios(walls), walls_s=walls)
    res["part_c"] = {k: part_c(run_dir(o), run_dir(c)) for k, (o, c) in C_PAIRS.items()}
    res["part_d"] = {k: part_d(run_dir(f), run_dir(c)) for k, (f, c) in D_PAIRS.items()}
    res["part_e"] = {k: part_e(*(run_dir(x) for x in v)) for k, v in E_SETS.items()}
    json.dump(res, open(out, "w"), indent=1, default=float)
    for soil in ("loam", "clay"):
        print(f"{soil}: {res['outcomes'][soil]}")
    return res


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    read_all(sys.argv[1], sys.argv[2])
