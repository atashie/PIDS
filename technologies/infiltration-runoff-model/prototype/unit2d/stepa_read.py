"""Package 1 step A, the reader (registration docs/plans/2026-12-29-package1-step-a-registration.md §4 to §6).

stepa_read.py checks ROOT OUT.json              the check runs K1 to K5m in ROOT/<id>
stepa_read.py strip ROOT CHECKS.json OUT.json   the strip runs HA1 to HA4, their differences, gates and the outcome word
stepa_read.py project ROOT                      HA3's projected wall time; exit 0 if 3,600 s at most, 3 if more

OUT.json is never written over. The references of K2, K3 and K4 are computed here from the registration's formulas; the
reader imports none of the solver's flux code (headflow, model).
"""
import hashlib
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import chain_read  # noqa: E402

RUNS_DIR = os.path.expanduser("~/parflow-runs")
L = 1000.0                                  # litres per cubic metre
MANNING = 0.05 / 86400.0                    # n [d/m^(1/3)]
G0, DELTA = 1e-4, 1e-5
LENGTH, RAIN = 9.0, 0.5
RAIN_L = 2700.0                             # the strip's long storm [L/m]
CHECK_CAP = 600.0
CHECK_IDS = ("K1", "K2", "K2h", "K3a", "K3ah", "K3b", "K3bh", "K3c", "K3ch", "K4", "K5", "K5m")
BALANCE_L = {c: (0.001 if c in ("K4", "K5", "K5m") else 0.05) for c in CHECK_IDS}
K3 = {"K3a": (0.002, 0.030), "K3b": (0.0, 0.005), "K3c": (0.1, 0.050)}
QIN = 4.5
K5_TIMES = (0.0003, 0.001, 0.003, 0.01, 0.1)


# ---- the references -----------------------------------------------------------------------------------------------------
def pond(p, delta=DELTA):
    p = np.asarray(p, float)
    return np.where(p <= 0.0, 0.0, np.where(p <= delta, p * p / (2.0 * delta), p - 0.5 * delta))


def tc_exact(slope=0.1):
    a = math.sqrt(slope) / MANNING
    return (RAIN * LENGTH / a) ** 0.6 / RAIN


def outflow_exact(t, slope=0.1):
    """The kinematic plane's total outflow up to t [m^2]."""
    a, tc = math.sqrt(slope) / MANNING, tc_exact(slope)
    return 0.375 * a * RAIN ** (5.0 / 3.0) * t ** (8.0 / 3.0) if t <= tc else RAIN * LENGTH * (t - 0.625 * tc)


def depth_exact(x, slope=0.1):
    return (RAIN * np.asarray(x, float) / (math.sqrt(slope) / MANNING)) ** 0.6


def gradient_of_depth(h, qin=QIN, g0=G0):
    """The exact inverse of the face law: the G that carries qin at depth h."""
    y = qin * MANNING / h ** (5.0 / 3.0)
    y2 = y * y
    return math.copysign(math.sqrt((y2 * y2 + y2 * math.sqrt(y2 * y2 + 4.0 * g0 * g0)) / 2.0), y)


def backwater(xc, slope, h_end, length=LENGTH, step=1e-4):
    """dh/dx = S - G(h) by fourth-order Runge-Kutta, from the end depth up the slope; the depth at the points xc."""
    def f(h):                                      # dh/du, u the distance up the slope from the end
        return gradient_of_depth(h) - slope

    u, h, out = 0.0, float(h_end), np.empty(len(xc))
    for i in range(len(xc) - 1, -1, -1):
        target = length - xc[i]
        m = max(1, int(math.ceil((target - u) / step)))
        d = (target - u) / m
        for _ in range(m):
            k1 = f(h)
            k2 = f(h + 0.5 * d * k1)
            k3 = f(h + 0.5 * d * k2)
            k4 = f(h + d * k3)
            h += d * (k1 + 2.0 * k2 + 2.0 * k3 + k4) / 6.0
        u, out[i] = target, h
    return out


def level_pool(xc, dx, slope=0.1, volume=RAIN * 0.01 * LENGTH):
    """The depths of a level pool at the closed end holding `volume` [m^2]: p_s = S (x - x0) where x > x0."""
    lo, hi = 0.0, float(xc[-1])                    # volume decreases with x0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if float((pond(slope * (xc - mid)) * dx).sum()) > volume:
            lo = mid
        else:
            hi = mid
    x0 = 0.5 * (lo + hi)
    return pond(slope * (xc - x0)), x0


# ---- the check runs -----------------------------------------------------------------------------------------------------
def registered_setup(cid):
    """(the settings that a registered check run records, its end time [d]): the registration's §4 table."""
    s = dict(slope=0.1, surface_end="closed", sealed=True, nx=756 if cid.endswith("h") else 378)
    n, end = 1, 0.1
    if cid == "K1":
        s["sealed"] = False
    elif cid.startswith("K2"):
        s["surface_end"], n, end = "normal", 3, 4.0 * tc_exact()
    elif cid.startswith("K3"):
        slope, h_end = K3[cid[:3]]
        s["slope"], s["surface_end"], end = slope, ["depth", h_end], 0.2
    elif cid == "K4":
        n, end = 2, 1.0
    else:
        s["slope"], n = 0.0, 5 if cid == "K5" else None            # K5m's phases are K5's accepted steps
    if n is not None:
        s["n_phases"] = n
    return s, end


def clean_tree(settings):
    g = settings["git"]
    return bool(g["tree_clean"] and all(f["tracked"] and not f["dirty"] for f in g["files"]))


def load_check(root, cid, registered=True):
    """(None, data) for a completed run, else (why not, None)."""
    d = os.path.join(root, cid)
    cap_file = d + ".cap.json"
    if not os.path.isdir(d) and not os.path.exists(cap_file):
        return "not run", None
    if registered:
        if not os.path.exists(cap_file):
            return "not read: no cap record", None
        cap = json.load(open(cap_file))
        if cap["capped"]:
            return "not read: capped", None
        if cap["returncode"] != 0 or cap["cap_s"] != CHECK_CAP:
            return f"not read: exit {cap['returncode']}, cap {cap['cap_s']}", None
    if not os.path.exists(os.path.join(d, "summary.json")):
        return "not read: no summary", None
    s = json.load(open(os.path.join(d, "summary.json")))
    st = json.load(open(os.path.join(d, "settings.json")))
    if s["outcome"] != "completed":
        return f"not read: {s['outcome']}", None
    if registered:
        setup, end = registered_setup(cid)
        want = dict(setup, check=cid, level=1, time_scale=1.0, g0=G0, delta=DELTA, kind="read", surface="head")
        wrong = {k: st.get(k) for k, v in want.items() if st.get(k) != v}
        if wrong:
            return f"not read: settings {wrong}", None
        if not clean_tree(st):
            return "not read: the tree was not clean", None
        if abs(s["t_end"] - end) > 1e-9:
            return f"not read: ended at t = {s['t_end']}, registered {end}", None
    r = dict(np.load(os.path.join(d, "run.npz")))
    return None, dict(summary=s, settings=st, run=r)


def at_time(run, key, t):
    i = int(np.argmin(np.abs(run["t"] - t)))
    if abs(run["t"][i] - t) > 1e-9:
        raise ValueError(f"no accepted step at t = {t}")
    return float(run[key][i])


def mark(value, limit):
    return dict(value=float(value), mark=limit, ok=bool(value <= limit))


def balance_mark(cid, run):
    return dict(mark(abs(L * float(run["imb"][-1])), BALANCE_L[cid]), worst_over_steps=float(L * np.abs(run["imb"]).max()))


def eval_K1(run):
    return dict(largest_change_m=mark(run["dp_max"].max(), 1e-6)), {}


def eval_K2(run):
    marks, info = {}, {}
    tc = tc_exact()
    for name, t in (("tc", tc), ("2tc", 2 * tc), ("4tc", 4 * tc)):
        t_run = float(run[f"t_{name}"])
        got, exact = at_time(run, "outflow_cum", t_run), outflow_exact(t_run)
        marks[f"outflow_{name}_rel"] = mark(abs(got - exact) / exact, 0.02)
        marks[f"time_{name}_off"] = mark(abs(t_run - t), 1e-9)
        info[f"outflow_{name}_L"] = dict(computed=L * got, exact=L * exact)
    face = np.cumsum(run["dx"])
    sel = face >= 0.1
    exact = depth_exact(face[sel])
    err = np.abs(run["h_4tc"][sel] - exact)
    marks["depth_4tc_rel"] = mark((err / exact).max(), 0.02)
    marks["depth_4tc_m"] = mark(err.max(), 0.005)
    info["columns_compared"] = int(sel.sum())
    return marks, info


def eval_K3(cid, run):
    slope, h_end = K3[cid[:3]]
    ref = backwater(run["xc"], slope, h_end)
    err = np.abs(run["h_end"] - ref)
    rel = err / ref
    q = float(run["q_out"][-1])
    marks = dict(outflow_rel=mark(abs(q - QIN) / QIN, 1e-3), depth_m=mark(err.max(), 0.005))
    if not cid.startswith("K3c"):
        marks["depth_rel"] = mark(rel.max(), 0.02)
    info = dict(largest_rel=float(rel.max()), largest_m=float(err.max()), at_x_m=float(run["xc"][int(np.argmax(rel))]),
                outflow_m2_d=q)
    return marks, info


def eval_K4(run):
    ref, x0 = level_pool(run["xc"], run["dx"])
    h = run["h_end"]
    marks = dict(depth_m=mark(np.abs(h - ref).max(), 0.001), negative_depth_m=mark(max(0.0, -float(run["h_min"].min())), 0.0))
    info = dict(x0_m=float(x0), pool_length_m=float(LENGTH - x0), last_column_computed_m=float(h[-1]),
                last_column_reference_m=float(ref[-1]))
    return marks, info


def eval_K5(run):
    h = run["h_t0.1"]
    mean = float((h * run["dx"]).sum() / run["dx"].sum())
    return dict(depth_from_mean_m=mark(np.abs(h - mean).max(), 1e-6)), dict(mean_depth_m=mean)


def eval_K5m(run, ref):
    same = bool(len(run["dt"]) == len(ref["dt"]) and np.all(np.abs(run["dt"] - ref["dt"]) <= 1e-12))       # round-off
    marks = {}
    for t in K5_TIMES:
        marks[f"mirror_t{t:g}_m"] = mark(np.abs(run[f"h_t{t:g}"] - ref[f"h_t{t:g}"][::-1]).max(), 1e-6)
    return marks, dict(takes_K5_steps=same, steps=int(len(run["dt"])), K5_steps=int(len(ref["dt"])))


def checks_report(root, registered=True):
    out, data = {}, {}
    for cid in CHECK_IDS:
        why, d = load_check(root, cid, registered)
        if why:
            out[cid] = dict(verdict="not run" if why == "not run" else "not read", why=why)
            continue
        data[cid] = d
        run = d["run"]
        if cid == "K5m":
            if "K5" not in data:
                out[cid] = dict(verdict="not read", why="K5 is not read")
                continue
            marks, info = eval_K5m(run, data["K5"]["run"])
        elif cid.startswith("K3"):
            marks, info = eval_K3(cid, run)
        else:
            marks, info = {"K1": eval_K1, "K2": eval_K2, "K2h": eval_K2, "K4": eval_K4, "K5": eval_K5}[cid](run)
        marks["balance_L"] = balance_mark(cid, run)
        verdict = "pass" if all(m["ok"] for m in marks.values()) else "miss"
        why = {}
        if cid == "K5m" and not info["takes_K5_steps"]:            # before the marks: they compare other times
            verdict, why = "not read", dict(why="K5m did not take K5's accepted steps")
        out[cid] = dict(why, verdict=verdict, marks=marks, info=info, wall_s=d["summary"]["wall_s"],
                        steps=d["summary"]["accepted"], failed_steps=d["summary"]["failed"],
                        surface_solve=d["summary"]["surface_solve"], head=d["settings"]["git"]["head"])
    halved_rule(out)
    heads = {d["settings"]["git"]["head"] for d in data.values()}
    out["head"] = heads.pop() if len(heads) == 1 else None
    if len(data) and out["head"] is None:                          # the runs of one report are of one code
        for cid in data:
            out[cid] = dict(out[cid], verdict="not read", why="the check runs are not of one code")
    return out


def halved_rule(out):
    """K3a and K3b: the largest depth error [m] with halved widths is not larger. The relative one is reported."""
    for coarse, fine in (("K3a", "K3ah"), ("K3b", "K3bh")):
        if "info" in out.get(coarse, {}) and "info" in out.get(fine, {}):
            a, b = out[coarse]["info"], out[fine]["info"]
            ok = bool(b["largest_m"] <= a["largest_m"])
            out[fine]["marks"]["not_larger_than_" + coarse] = dict(value=b["largest_m"], mark=a["largest_m"], ok=ok)
            b["relative_not_larger_than_" + coarse] = bool(b["largest_rel"] <= a["largest_rel"])
            if not ok:
                out[fine]["verdict"] = "miss"


# ---- the strip runs -----------------------------------------------------------------------------------------------------
_CTL = "ats_strip/inhouse_loam_F1_N9_S0.1_control"
_L2 = ("L2_loam_F1_N9_S0.1_control.vs_ctlF1.json", "02be312249a474a2")
STRIP = {
    "HA2": dict(soil="loam", fills=False, g0=1e-4, partner=_CTL, cmp=_L2, cap=1800),
    "HA2a": dict(soil="loam", fills=False, g0=1e-3, partner=_CTL, cmp=_L2, cap=1800),
    "HA2b": dict(soil="loam", fills=False, g0=1e-5, partner=_CTL, cmp=_L2, cap=1800),
    "HA1": dict(soil="loam", fills=True, g0=1e-4, partner="unit2d_strip_tool/A1_loam_F1_N9_S0.1",
                cmp=("L1_loam_F1_N9_S0.1.vs_A1.json", "b42586987e1e250e"), cap=1800),
    "HA4": dict(soil="clay", fills=False, g0=1e-4, partner="unit2d_strip_tool/D2_clay_F1_N9_S0.1_control",
                cmp=("C2_clay_F1_N9_S0.1_control.vs_D2.json", "475441108d0d0a4a"), cap=3600),
    "HA3": dict(soil="clay", fills=True, g0=1e-4, partner="unit2d_strip_tool/verify/a/SS5_strip_clay_long_F1_S0.1",
                cmp=("C1_clay_F1_N9_S0.1.vs_SS5.json", "ae280eb2f8cfebfe"), cap=7200),
}
VOLUMES = ("outlet_end", "dW", "dSurf", "fill_intake")
OTHERS = ("peak", "t10", "t50", "t90")
NOT_COMPARED = ("git", "started", "pid", "kind")


def pick(site, units, end):
    """The registered readings from the three blocks of a stored comparison (§5's table)."""
    return dict(outlet_end=end["outlet@end"], dW=site["dW_L"], dSurf=site["dSurf_L"],
                fill_intake=sum(u["F@end"] for u in units), peak=end["peak"], t10=end["t10"], t50=end["t50"], t90=end["t90"])


def readings_of(run_dir, ref_final):
    s = json.load(open(os.path.join(run_dir, "summary.json")))
    return pick(s["site"], chain_read.strip_quantities(run_dir), chain_read.strip_end(run_dir, ref_final))


def minus(a, b):
    out = {k: None if a[k] is None or b[k] is None else a[k] - b[k] for k in VOLUMES + OTHERS}
    out.update({k + "_pct_rain": None if out[k] is None else 100.0 * out[k] / RAIN_L for k in VOLUMES})
    return out


def load_comparison(spec, base):
    path = os.path.join(base, "ats_strip", "record", spec["cmp"][0])
    raw = open(path, "rb").read()
    got = hashlib.sha256(raw).hexdigest()[:16]
    if got != spec["cmp"][1]:
        raise SystemExit(f"{path}: sha256 {got}, registered {spec['cmp'][1]}")
    return json.loads(raw)


def balance_gate(worst, n_units, fills=True):
    """(passes, the largest gated |imbalance| [L/m]): a finite domain value and n_units finite values each of units and
    fills, else (False, None). Without fills the "fill" items are the intake at the fill's place and take no limit."""
    worst = worst or {}
    unit, fill = list(worst.get("unit") or []), list(worst.get("fill") or [])
    values = [worst.get("domain")] + unit + fill
    if len(unit) != n_units or len(fill) != n_units or not all(
            isinstance(v, (int, float)) and math.isfinite(v) for v in values):
        return False, None
    largest = float(max(abs(v) for v in [worst["domain"]] + unit + (fill if fills else [])))
    return largest <= 0.05, largest


def gates_of(run_dir, spec, partner_settings, registered=True):
    """Completed under the cap, no tiny step after a failed one, the balances, finite readings, the partner's settings."""
    g = {}
    cap_file = run_dir + ".cap.json"
    cap = json.load(open(cap_file)) if os.path.exists(cap_file) else None
    summ_file = os.path.join(run_dir, "summary.json")
    s = json.load(open(summ_file)) if os.path.exists(summ_file) else None
    under = cap is not None and not cap["capped"] and cap["returncode"] == 0 and cap["cap_s"] == spec["cap"]
    g["completed_under_cap"] = bool((under or not registered) and s is not None and s["outcome"] == "completed")
    if s is None:
        return g, None
    st = json.load(open(os.path.join(run_dir, "settings.json")))
    want = {k: v for k, v in partner_settings.items() if k not in NOT_COMPARED}
    want.update(surface="head", g0=spec["g0"], surface_end="normal")
    have = {k: v for k, v in st.items() if k not in NOT_COMPARED}
    g["settings_of_partner"] = have == want and (st["kind"] == "read" or not registered)
    after = s["smallest_step_after_failure"]
    g["no_tiny_step"] = after is None or after >= 1e-7
    g["balance"], g["worst_imbalance_L"] = balance_gate(s.get("worst_imbalance_L"), partner_settings["n_units"],
                                                       st.get("features", True))
    return g, s


def strip_run(rid, spec, root, base, registered=True):
    cmp_ = load_comparison(spec, base)
    pdir = os.path.join(base, spec["partner"])
    pset = json.load(open(os.path.join(pdir, "settings.json")))
    psum = json.load(open(os.path.join(pdir, "summary.json")))
    ref_final = psum["site"]["Q_L"]
    stored = pick(cmp_["comparator"]["site"], cmp_["comparator"]["units"], cmp_["comparator"]["end"])
    again = readings_of(pdir, ref_final)
    drift = max(abs(stored[k] - again[k]) for k in VOLUMES + OTHERS if stored[k] is not None)
    ats = pick(cmp_["ats"]["site"], cmp_["ats"]["units"], cmp_["ats"]["end"])
    out = dict(partner=stored, ats=ats, partner_drift=float(drift), partner_wall_s=psum["wall_s"],
               partner_steps=psum["accepted"])
    run_dir = os.path.join(root, rid)
    if not os.path.isdir(run_dir) and not os.path.exists(run_dir + ".cap.json"):
        out["state"] = "not run"
        return out
    st_file = os.path.join(run_dir, "settings.json")
    if os.path.exists(st_file):                                    # the code of the run, capped or not
        st = json.load(open(st_file))
        out.update(head=st["git"]["head"], clean=clean_tree(st))
    g, s = gates_of(run_dir, spec, pset, registered)
    new = None
    if s is not None and s["outcome"] == "completed":
        new = readings_of(run_dir, ref_final)
    g["readings_finite"] = new is not None and all(v is not None and math.isfinite(v) for v in new.values())
    ok = all(v for k, v in g.items() if k != "worst_imbalance_L") and drift <= 1e-6
    out.update(state="run", gates=g, gates_pass=bool(ok))
    if s is not None:
        out.update(wall_s=s["wall_s"], steps=s["accepted"], failed_steps=s["failed"],
                   wall_ratio=s["wall_s"] / psum["wall_s"], step_ratio=s["accepted"] / psum["accepted"],
                   largest_up_slope_L_per_d=L * s["q_up_max"], surface_solve=s["surface_solve"])
    if new is None or not (g["completed_under_cap"]):
        out["readings"] = "not read"
        return out
    out.update(readings=new, minus_kinematic=minus(new, stored), minus_ats=minus(new, ats))
    return out


def channel_effect(fills, control):
    """Fills minus control, for ours, the kinematic partner and ATS, and ours minus each."""
    eff = {k: minus(fills[k], control[k]) for k in ("readings", "partner", "ats")}
    plain = lambda d: {k: d[k] for k in VOLUMES + OTHERS}                                     # noqa: E731
    return dict(head=eff["readings"], kinematic=eff["partner"], ats=eff["ats"],
                minus_kinematic=minus(plain(eff["readings"]), plain(eff["partner"])),
                minus_ats=minus(plain(eff["readings"]), plain(eff["ats"])))


def outcome_word(checks, runs):
    """§6's words. HA2a and HA2b do not count."""
    v = {c: checks[c]["verdict"] for c in CHECK_IDS}
    if "miss" in v.values():
        return "a check misses a mark: a code repair (at most two), then every run again"
    if "not run" in v.values():
        return "open: not every check run is done"
    if "not read" in v.values():
        return "Not established (a check run is not read), unless Arik approves a rerun"
    soils = {}
    for soil, ids in (("loam", ("HA2", "HA1")), ("clay", ("HA4", "HA3"))):
        ran = [runs[i] for i in ids]
        if any(r["state"] == "run" and not r["gates_pass"] for r in ran):
            soils[soil] = False
        elif all(r["state"] == "run" for r in ran):
            soils[soil] = True
        else:
            return "open: not every strip run is done"
    if all(soils.values()):
        return "Step A passed"
    if any(soils.values()):
        return f"Not established for one soil ({[s for s, ok in soils.items() if not ok][0]})"
    return "Not established"


def strip_report(root, checks, base=RUNS_DIR, table=STRIP, registered=True):
    runs = {rid: strip_run(rid, spec, root, base, registered) for rid, spec in table.items()}
    has = lambda i: isinstance(runs.get(i, {}).get("readings"), dict)                          # noqa: E731
    for rid in ("HA2a", "HA2b"):
        if has(rid) and has("HA2"):
            runs[rid]["minus_HA2"] = minus(runs[rid]["readings"], runs["HA2"]["readings"])
    out = dict(runs=runs, rain_L=RAIN_L, old_estimate="diffusion wave against kinematic: under 0.5 % of the rain "
               "(estimate of the ATS strip registration, not measured)")
    for soil, fills, control in (("loam", "HA1", "HA2"), ("clay", "HA3", "HA4")):
        if has(fills) and has(control):
            out[f"channel_effect_{soil}"] = channel_effect(runs[fills], runs[control])
    if checks is not None:
        mixed = other_code(checks, runs, registered)
        out["head"] = None if mixed else checks.get("head")
        out["outcome"] = f"not read: {mixed}" if mixed else outcome_word(checks, runs)
        if mixed:                                                  # no difference of two codes is reported
            for r in runs.values():
                if r["state"] == "run":
                    r["readings"] = "not read"
                    for k in ("minus_kinematic", "minus_ats", "minus_HA2"):
                        r.pop(k, None)
            for k in ("channel_effect_loam", "channel_effect_clay"):
                out.pop(k, None)
    return out


def other_code(checks, runs, registered=True):
    """None, or why the strip runs and the checks report are not of one code (git head, clean tree)."""
    head = checks.get("head")
    other = [f"{rid} ({str(r['head'])[:7]})" for rid, r in runs.items()
             if "head" in r and (r["head"] != head or (registered and not r["clean"]))]
    if not other:
        return None
    return f"strip runs of another code than the checks ({str(head)[:7]}) or of an unclean tree: {', '.join(other)}"


def projection(root, base=RUNS_DIR, table=STRIP):
    """1,870 s times the largest ratio of new to partner wall time in HA2, HA1 and HA4."""
    ratios = {}
    for rid in ("HA2", "HA1", "HA4"):
        s = json.load(open(os.path.join(root, rid, "summary.json")))
        p = json.load(open(os.path.join(base, table[rid]["partner"], "summary.json")))
        if s["outcome"] != "completed":
            raise ValueError(f"{rid}: {s['outcome']}")
        ratios[rid] = s["wall_s"] / p["wall_s"]
    return dict(ratios=ratios, projected_s=1870.0 * max(ratios.values()), limit_s=3600.0)


def write_new(path, obj):
    with open(path, "x") as f:
        json.dump(obj, f, indent=1)


def main(argv):
    if len(argv) == 3 and argv[0] == "checks":
        if os.path.exists(argv[2]):
            raise SystemExit(f"{argv[2]} is there already")
        r = checks_report(argv[1])
        write_new(argv[2], r)
        for c in CHECK_IDS:
            print(c, r[c]["verdict"], r[c].get("why", ""))
        print("head", r["head"])
    elif len(argv) == 4 and argv[0] == "strip":
        if os.path.exists(argv[3]):
            raise SystemExit(f"{argv[3]} is there already")
        r = strip_report(argv[1], json.load(open(argv[2])))
        write_new(argv[3], r)
        for k, v in r["runs"].items():
            print(k, v["state"], v.get("gates_pass", ""), v.get("wall_s", ""))
        print(r["outcome"])
    elif len(argv) == 2 and argv[0] == "project":
        try:
            r = projection(argv[1])
        except (OSError, ValueError) as e:
            print(f"no projection: {e}")
            raise SystemExit(2)
        print(json.dumps(r))
        raise SystemExit(0 if r["projected_s"] <= r["limit_s"] else 3)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
