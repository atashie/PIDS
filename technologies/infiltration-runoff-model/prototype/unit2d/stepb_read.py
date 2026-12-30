"""Package 1 step B, the reader and the start rules (registration docs/plans/2026-12-29-package1-step-b-registration.md).
Addition 1: heads are reported and do not decide, and the level clay branch is stopped.

stepb_read.py report ROOT OUT.json   gates, comparisons and each branch's outcome, from the run folders in ROOT/<id>
stepb_read.py may ROOT ID            exit 0 if run ID can start under §4's group order, skip rules and projections; 3 if not
                                     (ARIK_OK=ID in the environment passes the projection only, after Arik's approval)
stepb_read.py project ROOT           the projected wall time of each run that is not started, and the ledger

ID is {loam|clay}_{s10|s0}_{ch|no}_{F1|H1|F2}. OUT.json is never written over. The reader imports none of the solver's flux
code (headflow, model).
"""
import csv
import hashlib
import json
import math
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import curves as cv  # noqa: E402  (the screen and the water content only)
import mesh as ms  # noqa: E402
from stepa_read import balance_gate, write_new  # noqa: E402

SAND = dict(theta_r=0.017, theta_s=0.34, alpha=18.0, n=5.38, Ks=414.72)     # §2
EPS = 5e-4
STORM = [["storm", 0.5, 0.6], ["rec", 0.0, 0.3]]
SOLVER = dict(tol=1e-8, max_newton=20, ls_min=2.0 ** -10, armijo=1e-4, dt_max=0.0025, dt_start=1e-4, dt_min=1e-7, grow=1.5,
              shrink=0.7, ptc=True, ptc_tau0=1.0, ptc_max=60, ptc_switch=1e6)
HALF_STEP = 0.00125                                  # H1's first and largest step [d]
SAME_TIME = 1e-9                                     # [d]
L = 1000.0                                           # litres per cubic metre
BRANCHES = ("loam_s10", "loam_s0", "clay_s10", "clay_s0")
STOPPED = dict(clay_s0="Fails at F1 in round 1 (registration §7): the branch is not run again. Only Arik can reopen it")
PROBES = dict(P1=(22, 50), P2=(22, 44), P3=(12, 57), P4=(31, 57), P5=(22, 9), P6=(40, 57))     # F1 cells (§5)
STATES = (("storm", 0.6, "0.6"), ("rec", 0.9, "0.9"))        # the state files: phase, time [d], label in a reading name
HEAD_NAMES = [f"{p}@{label}" for p in PROBES for _name, _at, label in STATES]
FILES = ("settings.json", "summary.json", "series.npz", "steps.csv", "start.npz", "state_storm.npz", "state_rec.npz")
FACTOR = dict(H1=2.0, F2=6.0)                        # projected wall time over the F1 run's (§4)
RE_LIMIT, SCREEN_M = 10.0, 0.00125
MARKS = dict(F2=dict(volume=(0.02, 0.5), rate=(0.05, 5.0), head=(0.0, 0.005), time=(0.0, 0.005)),      # (of |f|, floor)
             H1=dict(volume=(0.005, 0.125), rate=(0.0125, 1.25), head=(0.0, 0.00125), time=(0.0, 0.00125)))
SMALL = dict(volume=2.0, rate=20.0)                  # not decided under these in both runs [L, L/d]
TIMES = dict(t10=0.1, t50=0.5, t90=0.9)
INTERIM = ("interim: the final word for a branch with a run not done is \"Not established\" once Arik declines it or the "
           "step is closed")


def _table():
    runs, order = {}, []
    for soil in ("loam", "clay"):
        for kind in ("F1", "H1", "F2"):
            for section in ("s10", "s0"):
                for ch in ("ch", "no"):
                    rid = f"{soil}_{section}_{ch}_{kind}"
                    cap = 3600 if kind == "F2" else 1800
                    if (soil, section, kind) == ("clay", "s0", "F1"):        # the cost stop (§4, §7)
                        cap = 600
                    runs[rid] = dict(soil=soil, section=section, ch=ch, kind=kind, branch=f"{soil}_{section}", cap=cap)
                    order.append(rid)
    return runs, order


RUNS, ORDER = _table()


def load_json(path):
    with open(path) as f:
        return json.load(f)


def read_or_none(path):
    """The file's JSON object; None if the file is not there or was cut off."""
    try:
        doc = load_json(path)
    except (FileNotFoundError, ValueError):
        return None
    return doc if isinstance(doc, dict) else None


def finite(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def num(v):
    """v as a float, or None for a reading that is missing or not finite."""
    return float(v) if finite(v) else None


def clean(v):
    """The report without NaN and infinity: null in their place."""
    if isinstance(v, dict):
        return {k: clean(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [clean(x) for x in v]
    return None if isinstance(v, float) and not math.isfinite(v) else v


def increasing(t):
    return bool(np.isfinite(t).all() and (np.diff(t) > 0.0).all())


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def unit_mesh(kind):
    return ms.family("F", 2 if kind == "F2" else 1)


def probe_cells(name, level):
    """The probe's cells (i, j): its F1 cell, or at F2 the four cells that fill it."""
    i, j = PROBES[name]
    return [(i, j)] if level == 1 else [(2 * i + a, 2 * j + b) for a in (0, 1) for b in (0, 1)]


# ---- the registered settings and the H1 schedule ------------------------------------------------------------------------
def registered_settings(spec):
    mesh = unit_mesh(spec["kind"])
    level = 2 if spec["kind"] == "F2" else 1
    fill = np.where(mesh.fill_mask().ravel())[0].tolist() if spec["ch"] == "ch" else []
    slope = 0.1 if spec["section"] == "s10" else 0.0
    solver = dict(SOLVER)
    if spec["kind"] == "H1":
        solver.update(dt_max=HALF_STEP, dt_start=HALF_STEP)
    return dict(soil=spec["soil"], unit_mesh=f"F{level}", n_units=1, mesh=f"STRIP1xF{level}", nx=mesh.nx, nz=mesh.nz,
                cells=mesh.ncell, unknowns=mesh.ncell + mesh.nx, fill_sand=SAND, fill_cells=fill,
                features=spec["ch"] == "ch", slope=slope, sheet_slope=slope, surface="head", g0=1e-4,
                surface_end="normal" if spec["section"] == "s10" else "closed", open_end_H=None, mode="inhouse", eps=EPS,
                krmean="arithmetic", delta=EPS / 50.0, anchor="middle", x0=4.0, z_table=0.35, solver=solver, phases=STORM,
                kind="read")


def wrong_settings(settings, spec):
    """The names of the settings that differ from the registered ones, in the registered order."""
    return [k for k, v in registered_settings(spec).items() if k not in settings or settings[k] != v]


def ok_times(run_dir):
    """The ends of the accepted steps in the file's order. The reader stops if they are not finite and increasing."""
    with open(os.path.join(run_dir, "steps.csv"), newline="") as f:
        t = np.array([float(r["t"]) for r in csv.DictReader(f) if r["ok"] == "1"])
    if not increasing(t):
        raise SystemExit(f"{run_dir}: the accepted step times are not finite and increasing")
    return t


def targets_of(parent):
    """The parent's accepted step ends, those closer than SAME_TIME one target, its storm's phase ends exact."""
    ends = np.cumsum([d for _n, _r, d in load_json(os.path.join(parent, "settings.json"))["phases"]])
    targets = []
    for t in ok_times(parent):
        near = ends[np.abs(ends - t) < SAME_TIME]
        t = float(near[0]) if len(near) else float(t)
        if not targets or t - targets[-1] >= SAME_TIME:
            targets.append(t)
    return targets


def check_schedule(parent, h1):
    """Each target and each midpoint is the end of an accepted step of H1 (§3)."""
    got, prev = ok_times(h1), 0.0
    for t in targets_of(parent):
        for v in (0.5 * (prev + t), t):
            if not len(got) or np.abs(got - v).min() > SAME_TIME:
                raise SystemExit(f"{h1}: no accepted step ends at {v!r} d, the half-step schedule of {parent}")
        prev = t


# ---- one run -------------------------------------------------------------------------------------------------------------
def started(root, rid):
    """A run folder, a log or a cap record."""
    return any(os.path.exists(os.path.join(root, rid + end)) for end in ("", ".log", ".cap.json"))


def cap_record(root, rid):
    return read_or_none(os.path.join(root, rid) + ".cap.json")


def state(run_dir, name, at, settings):
    z = np.load(os.path.join(run_dir, f"state_{name}.npz"))
    u, bal, t = z["u"], z["bal"], float(z["t"])
    if not (math.isfinite(t) and abs(t - at) <= SAME_TIME):
        raise SystemExit(f"{run_dir}: state_{name} is at {t} d, not at the finite time {at} d")
    if len(u) != settings["unknowns"] or len(bal) != settings["cells"]:
        raise SystemExit(f"{run_dir}: state_{name} has {len(u)} unknowns, registered {settings['unknowns']}: probes missing")
    return u, bal


def probes(u, bal, spec):
    """Per probe at one state: the head (F2: the volume mean of four cells), the water content and the screen value [m]."""
    mesh, level = unit_mesh(spec["kind"]), 2 if spec["kind"] == "F2" else 1
    fill = mesh.fill_mask() if spec["ch"] == "ch" else np.zeros((mesh.nz, mesh.nx), bool)
    out = {}
    for name in PROBES:
        heads, theta, weight, screens = [], [], [], []
        for i, j in probe_cells(name, level):
            k = j * mesh.nx + i
            mat = SAND if fill[j, i] else cv.SOILS[spec["soil"]]
            p = float(u[k])
            S, dS = (float(v[0]) for v in cv.Curves(mat, EPS).S(np.array([p])))
            heads.append(p)
            theta.append(mat["theta_s"] * S)
            weight.append(mesh.dz[j] * mesh.dx[i])
            slope = mat["theta_s"] * dS                              # d(water content)/dp, as registered (§3)
            if p < -EPS and slope > 0.0:
                screens.append(abs(float(bal[k])) / slope)
        w = np.array(weight)
        out[name] = dict(head=float(w @ heads / w.sum()), theta=float(w @ theta / w.sum()),
                         screen=max(screens) if screens else None)
    return out


def completed_readings(run_dir, settings, summ, spec):
    """The readings of a completed run; None for a reading that is missing or not finite. The reader stops on a time that is
    not finite or not the registered one."""
    z = np.load(os.path.join(run_dir, "series.npz"))
    t, (outlet, pond, dt) = z["t"], (z[k] if k in z.files else None for k in ("outlet", "pond", "dt"))
    if not increasing(t):
        raise SystemExit(f"{run_dir}: the series times are not finite and increasing")
    end, ended = STATES[-1][1], summ.get("t_end")
    if not (finite(ended) and abs(ended - end) <= SAME_TIME):
        raise SystemExit(f"{run_dir}: t_end is {ended}, registered {end}")
    site, peak = summ.get("site") or {}, summ.get("outlet_peak_rate")
    values = dict(outflow=site.get("Q_L"), stored=site.get("dW_L"), peak=L * peak if finite(peak) else None)
    screen, theta = {}, {}
    for name, (_phase, at, _label) in zip(("surf06", "surf09"), STATES):
        row = np.where(np.abs(t - at) <= SAME_TIME)[0]
        if not len(row):
            raise SystemExit(f"{run_dir}: no step ends at {at} d")
        values[name] = None if pond is None else L * float(pond[row[0], 0])
    for name, at, label in STATES:
        u, bal = state(run_dir, name, at, settings)
        for p, r in probes(u, bal, spec).items():
            key = f"{p}@{label}"
            values[key], screen[key], theta[key] = r["head"], num(r["screen"]), num(r["theta"])
    values = {k: num(v) for k, v in values.items()}
    last = (summ.get("readings") or {}).get("rec") or {}

    def total(key):
        return None if last.get(key) is None else num(sum(last[key]))
    reported = dict(fill_intake_L=total("C"), wall_out_L=total("Xwall_out"), wall_in_L=total("Xwall_in"),
                    base_out_L=total("Xbase_out"), base_in_L=total("Xbase_in"), theta=theta,
                    re_max=num(summ.get("re_max")), surface_solve=summ.get("surface_solve"), failed=summ.get("failed"),
                    failed_by_reason=summ.get("failed_by_reason"), accepted=summ.get("accepted"),
                    step_d=None if dt is None or not len(dt) else dict(
                        smallest=float(np.min(dt)), median=float(np.median(dt)), largest=float(np.max(dt))),
                    h_surf_max_m=num(summ.get("h_surf_max")))
    whole = all(a is not None and np.isfinite(a).all() for a in (outlet, pond))
    series = None
    if outlet is not None and np.isfinite(outlet).all():
        series = (np.concatenate([[0.0], t]), np.concatenate([[0.0], L * outlet]))
    return values, screen, reported, series, whole


def load_run(root, rid):
    """None if the run was not started. Else its gates, and its readings when it completed; a start without a cap record is
    "started, incomplete". Stops on wrong settings, an incomplete folder, a dirty tree, a wrong time or a wrong H1 schedule."""
    spec, d = RUNS[rid], os.path.join(root, rid)
    if not started(root, rid):
        return None
    cap = cap_record(root, rid)
    rec = cap or {}
    summ, settings = read_or_none(os.path.join(d, "summary.json")), read_or_none(os.path.join(d, "settings.json"))
    wall = num(rec.get("wall_s"))
    completed = bool(rec.get("capped") is False and rec.get("returncode") == 0 and rec.get("cap_s") == spec["cap"]
                     and wall is not None and 0.0 <= wall <= spec["cap"]
                     and summ is not None and summ.get("outcome") == "completed")
    if completed:
        missing = [f for f in FILES if not os.path.exists(os.path.join(d, f))]
        if missing or settings is None:
            raise SystemExit(f"{d}: files missing: {missing or ['a readable settings.json']}")
    outcome = "started, incomplete" if cap is None else None if summ is None else summ.get("outcome")
    run = dict(id=rid, spec=spec, wall_s=wall, capped=rec.get("capped"), values=None, screen={}, reported={}, series=None,
               head=None, outcome=outcome)
    if settings is not None:
        wrong = wrong_settings(settings, spec)
        if wrong:
            raise SystemExit(f"{d}: settings differ from the registered ones: {wrong}")
        git = settings.get("git") or {}
        if not git.get("tree_clean"):
            raise SystemExit(f"{d}: the tree was not clean")
        run["head"] = git.get("head")
    gates = dict(completed=completed, balance=False, reynolds=False, finite=False)
    if completed:
        ok_times(d)
        if spec["kind"] == "H1":
            parent = os.path.join(root, rid[:-2] + "F1")
            made = settings.get("steps_from") or {}
            if made.get("folder") != os.path.realpath(parent) or made.get("sha256") != sha256(os.path.join(parent, "steps.csv")):
                raise SystemExit(f"{d}: the H1 parent is not {parent}, or its step file changed")
            check_schedule(parent, d)
        values, screen, reported, series, whole = completed_readings(d, settings, summ, spec)
        run.update(values=values, screen=screen, reported=reported, series=series)
        passes, largest = balance_gate(summ.get("worst_imbalance_L"), 1, fills=spec["ch"] == "ch")
        re_max = summ.get("re_max")
        gates.update(balance=passes, reynolds=bool(finite(re_max) and re_max <= RE_LIMIT),
                     finite=whole and all(v is not None for v in values.values()))
        reported["largest_imbalance_L"] = largest
    run.update(gates=gates, passes=all(gates.values()))
    return run


def load_all(root):
    runs = {rid: load_run(root, rid) for rid in ORDER}
    heads = {r["head"] for r in runs.values() if r is not None and r["head"] is not None}
    if len(heads) > 1:
        raise SystemExit(f"{root}: runs of more than one git head: {sorted(heads)}")
    return runs


# ---- the comparisons and the outcome -------------------------------------------------------------------------------------
def tested(section):
    names = ["stored", "surf06", "surf09"] + HEAD_NAMES
    effects = ["stored", "surf06"]
    if section == "s10":
        names = ["outflow"] + names + ["peak"] + list(TIMES)
        effects = ["outflow"] + effects + ["peak"]
    return names, effects


def required(section, variant, name):
    """Heads are not in this list: they are reported only (addition 1)."""
    if section == "s10":
        if variant == "effect":
            return name in ("outflow", "stored")
        return name in ("outflow", "stored", "peak") or name in TIMES
    if variant == "effect":
        return name == "surf06"
    return name == "stored" or (name == "surf06" and variant == "no")


def kind_of(name):
    return "head" if "@" in name else "time" if name in TIMES else "rate" if name == "peak" else "volume"


def first_time(series, level):
    """The first time the total outflow reaches level [L], linear between steps; None if it never does."""
    t, q = series
    hit = np.where(q >= level)[0]
    if not len(hit):
        return None
    k = int(hit[0])
    if k == 0:
        return float(t[0])
    return float(t[k - 1] + (t[k] - t[k - 1]) * (level - q[k - 1]) / (q[k] - q[k - 1]))


def row(pair, section, variant, name, c, f, finer_total, read=True):
    """One comparison. A missing reading is not decided. A time that is None with its readings there was never reached."""
    kind = kind_of(name)
    share, floor = MARKS[pair][kind]
    read = read and (kind == "time" or (c is not None and f is not None))
    mark, decided = floor, read
    if read and kind == "time":
        decided = finer_total >= SMALL["volume"]
    elif read and kind != "head":
        decided, mark = not (abs(c) < SMALL[kind] and abs(f) < SMALL[kind]), max(share * abs(f), floor)
    holds = None
    if decided:
        holds = bool(c is not None and f is not None and abs(c - f) <= mark)
    return dict(variant=variant, name=name, c=c, f=f, mark=mark, decided=bool(decided), holds=holds,
                tested=kind != "head", required=required(section, variant, name))


def minus(a, b):
    return None if a is None or b is None else a - b


def compare(runs, branch, pair):
    """F1 (c) against H1 or F2 (f): each variant whose two runs completed, and the channel effect when all four did."""
    section = branch.split("_")[1]
    names, effects = tested(section)
    got = {(ch, kind): runs[f"{branch}_{ch}_{kind}"] for ch in ("ch", "no") for kind in ("F1", pair)}
    done = {key for key, r in got.items() if r is not None and r["values"] is not None}
    rows = []
    for ch in ("ch", "no"):
        if not {(ch, "F1"), (ch, pair)} <= done:
            continue
        c, f = got[(ch, "F1")], got[(ch, pair)]
        total = f["values"]["outflow"]
        for name in names:
            read = True
            if name in TIMES:
                read = total is not None and c["series"] is not None and f["series"] is not None
                a, b = (first_time(r["series"], TIMES[name] * total) if read and total > 0.0 else None for r in (c, f))
            else:
                a, b = c["values"][name], f["values"][name]
            r = row(pair, section, ch, name, a, b, total, read)
            if "@" in name:
                r.update(screen_c=c["screen"][name], screen_f=f["screen"][name])
                if r["holds"] is False and max(r["screen_c"] or 0.0, r["screen_f"] or 0.0) > SCREEN_M:
                    r["note"] = "convergence not excluded"
            rows.append(r)
    if len(done) == 4:
        for name in effects:
            a, b = (minus(got[("ch", k)]["values"][name], got[("no", k)]["values"][name]) for k in ("F1", pair))
            rows.append(row(pair, section, "effect", name, a, b, None))
    return rows


def head_report(rows):
    """The head differences of a branch: each one over the mark of §6, and the largest per comparison [mm]."""
    over, largest = [], dict(H1=None, F2=None)
    for pair, r in rows:
        if r["tested"] or r["c"] is None or r["f"] is None:
            continue
        diff = 1000.0 * (r["f"] - r["c"])
        largest[pair] = max(abs(diff), largest[pair] or 0.0)
        if r["holds"] is False:
            h = dict(pair=pair, variant=r["variant"], name=r["name"], f_minus_c_mm=diff, mark_mm=1000.0 * r["mark"])
            if "note" in r:
                h["note"] = r["note"]
            over.append(h)
    return over, largest


def branch_result(runs, branch):
    ids = [rid for rid in ORDER if RUNS[rid]["branch"] == branch]
    out = dict(H1=compare(runs, branch, "H1"), F2=compare(runs, branch, "F2"))
    rows = [(pair, r) for pair in ("H1", "F2") for r in out[pair]]
    misses = [f"{pair} {r['variant']} {r['name']}" for pair, r in rows if r["tested"] and r["holds"] is False]
    not_decided = [f"{pair} {r['variant']} {r['name']}" for pair, r in rows if r["required"] and not r["decided"]]
    gate_misses = {rid: sorted(k for k, ok in runs[rid]["gates"].items() if not ok)
                   for rid in ids if runs[rid] is not None and not runs[rid]["passes"]}
    missing = [rid for rid in ids if runs[rid] is None]
    if branch in STOPPED:
        word = "stopped"
    elif gate_misses or not_decided or any(m.startswith("H1 ") for m in misses):
        word = "Not established"
    elif missing:
        word = "open: not every run of the branch is done"
    elif misses:
        word = "Fails at F1"
    else:
        word = "Passes step B at F1"
    over, largest = head_report(rows)
    out.update(outcome=word, misses=misses, not_decided=not_decided, gate_misses=gate_misses, not_run=missing,
               heads_over_mark=over, largest_head_difference_mm=largest)
    if word.startswith("open"):
        out["note"] = INTERIM
    if word == "stopped":
        out["note"] = STOPPED[branch]
    return out


def wall_of(root, rid):
    """The elapsed time of the run's cap record [s]; None without a finite positive one."""
    wall = num((cap_record(root, rid) or {}).get("wall_s"))
    return wall if wall is not None and wall > 0.0 else None


def ledger(root):
    """Every start in root: a run folder, a log or a cap record. A start without an elapsed time is listed."""
    walls = {rid: wall_of(root, rid) for rid in ORDER if started(root, rid)}
    return dict(starts=len(walls), run_hours=sum(w for w in walls.values() if w is not None) / 3600.0,
                without_record=[rid for rid, w in walls.items() if w is None])


def report(root):
    runs = load_all(root)
    kept = ("gates", "passes", "wall_s", "capped", "outcome", "head", "values", "screen", "reported")
    return clean(dict(registration="package 1 step B, addition 1", root=os.path.abspath(root),
                      runs={rid: {k: r[k] for k in kept} for rid, r in runs.items() if r is not None},
                      branches={b: branch_result(runs, b) for b in BRANCHES}, ledger=ledger(root)))


# ---- what may start -------------------------------------------------------------------------------------------------------
def projected(root, rid):
    """The projected wall time [s] of an H1 or F2 run: the factor times its F1 run's, the factor the registered one or the
    largest measured ratio of the same run type, if larger. None for F1, or without the F1 run's record."""
    spec = RUNS[rid]
    base = None if spec["kind"] == "F1" else wall_of(root, rid[:-2] + "F1")
    if base is None:
        return None
    factor = FACTOR[spec["kind"]]
    for other in ORDER:
        if RUNS[other]["kind"] != spec["kind"]:
            continue
        done, parent = wall_of(root, other), wall_of(root, other[:-2] + "F1")
        if done is not None and parent is not None:
            factor = max(factor, done / parent)
    return factor * base


def branch_before(rid):
    """The runs of rid's branch that come before it in the run table."""
    ids = [r for r in ORDER if RUNS[r]["branch"] == RUNS[rid]["branch"]]
    return ids[:ids.index(rid)]


def comparison_blocks(runs, rid):
    """§4: an F2 run does not start if the F1 to H1 comparison of its branch has a miss of a tested reading or a required
    reading not decided."""
    if RUNS[rid]["kind"] != "F2":
        return False
    return any((r["tested"] and r["holds"] is False) or (r["required"] and not r["decided"])
               for r in compare(runs, RUNS[rid]["branch"], "H1"))


def moved_past(root, runs, rid):
    """True if run rid, not started, does not hold the later groups: a registered skip, or it waits for Arik (§4)."""
    for earlier in branch_before(rid):
        if (moved_past(root, runs, earlier) if runs[earlier] is None else not runs[earlier]["passes"]):
            return True
    wall = projected(root, rid)
    return comparison_blocks(runs, rid) or (wall is not None and wall > RUNS[rid]["cap"])


def may(root, rid, head, ok_id=None):
    """(True, "") if run rid can start on the code `head`, else (False, the reason)."""
    spec = RUNS[rid]
    if spec["branch"] in STOPPED:
        return False, f"{rid}: the branch {spec['branch']} is stopped. {STOPPED[spec['branch']]}"
    if started(root, rid):
        return False, f"{rid} was started before"
    runs = load_all(root)
    other = {r["head"] for r in runs.values() if r is not None and r["head"] is not None} - {head}
    if other:
        return False, f"done runs have another git head ({sorted(other)}) than {head}"
    for earlier in branch_before(rid):
        if runs[earlier] is None:
            return False, f"{earlier} of the branch is not done"
        if not runs[earlier]["passes"]:
            return False, f"{earlier} of the branch missed a gate: the branch's later runs do not start"
    if comparison_blocks(runs, rid):
        return False, "the F1 to H1 comparison of the branch has a miss or a required reading not decided"
    group = (spec["soil"], spec["kind"])                        # §4's groups; no order inside a group
    first = next(i for i, r in enumerate(ORDER) if (RUNS[r]["soil"], RUNS[r]["kind"]) == group)
    for earlier in ORDER[:first]:
        if RUNS[earlier]["branch"] not in STOPPED and runs[earlier] is None and not moved_past(root, runs, earlier):
            return False, f"{earlier} is in an earlier group of the run table and is not done"
    wall = projected(root, rid)
    if wall is not None and wall > spec["cap"] and ok_id != rid:
        return False, f"projected {wall:.0f} s, over its cap of {spec['cap']} s: it goes to Arik"
    return True, ""


def git_head():
    return subprocess.run(["git", "rev-parse", "HEAD"], cwd=HERE, capture_output=True, text=True, check=True).stdout.strip()


def main(argv):
    if len(argv) == 3 and argv[0] == "report":
        if os.path.exists(argv[2]):
            raise SystemExit(f"{argv[2]} exists and is not rewritten")
        rep = report(argv[1])
        write_new(argv[2], rep)
        for b, r in rep["branches"].items():
            print(f"{b}: {r['outcome']}; misses {len(r['misses'])}, required not decided {len(r['not_decided'])}"
                  + (f" ({r['note']})" if "note" in r else ""))
            big = [v for v in r["largest_head_difference_mm"].values() if v is not None]
            print(f"  heads, reported only: {len(r['heads_over_mark'])} differences over the mark"
                  + (f", largest {max(big):.2f} mm" if big else ""))
        print(f"ledger: {rep['ledger']}")
    elif len(argv) == 3 and argv[0] == "may":
        ok, why = may(argv[1], argv[2], git_head(), ok_id=os.environ.get("ARIK_OK"))
        if not ok:
            print(why)
            raise SystemExit(3)
    elif len(argv) == 2 and argv[0] == "project":
        for rid in ORDER:
            wall = projected(argv[1], rid)
            if wall is not None and not started(argv[1], rid):
                print(f"{rid}: {wall:.0f} s projected, cap {RUNS[rid]['cap']} s")
        print(f"ledger: {ledger(argv[1])}")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
