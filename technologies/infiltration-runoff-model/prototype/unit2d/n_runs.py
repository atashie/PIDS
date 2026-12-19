#!/usr/bin/env python3
"""The read runs (registration 5df0baf §2.4 N, §6, §7; build addendum §9): each through capped.py with its cap and
`--kind read` (case.py refuses a dirty tree), at most two at once (§9.15, accepted by the reviewer for N1-N10), on mains
power and a clean tree, into ~/parflow-runs/unit2d/N/, with a ledger of wall times (ledger.jsonl).

Caps: 30 min; 55 min for N5's floor runs at F3 (ruling 4), for N8 at F3 (ruling 6), and for N5 at F3 at eps/2 and eps/4
(the reviewer's go ruling on caps, 2026-12-18). A run already in the ledger is never launched again, whatever its outcome:
it is listed as reused in reused.jsonl (the reviewer's go ruling on order), so that separate calls can share runs.
Budget (§7, the reviewer's reading): run time is the sum of the runs' process wall times. Before a launch, the full caps of
the running jobs are reserved; the new job's cap is the smaller of its own and what is left, and with under 60 s left it
does not start. N1-N8 stop at 5.5 h, all read runs at 8 h.
Ledger outcomes: completed or stalled (case.py), capped (the registered cap: not complete under G3), stopped by the budget
(a cap the budget cut: missing for its row), not run (budget).

Usage: n_runs.py first                 # N1 to N8 in the table's order
       n_runs.py floors W [W_tot]      # N9 at W, and N1, N5 at F3
       n_runs.py regularisation W [W_tot]   # N10
       n_runs.py cost W [W_tot]        # N11: alone on the machine, three times (once if the first takes over 300 s)
A second level (the reviewer's supplement S3: W_tot where it differs) runs after the registered level's runs, from the same
budget; a run named at both runs once."""
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.expanduser("~/parflow-runs/unit2d/N")
LEDGER = os.path.join(ROOT, "ledger.jsonl")
REUSED = os.path.join(ROOT, "reused.jsonl")
PY = sys.executable
CAP, CAP_LONG = 1800.0, 3300.0
AT_ONCE = 2
MIN_CAP = 60.0
FIRST_PASS_N1_N8 = 5.5 * 3600
READ_BUDGET = 8 * 3600
F, G = ["F0", "F1", "F2", "F3"], ["G0", "G1", "G2"]

CASES = {"N1": ("loam", "unit", "long", True), "N2": ("loam", "unit", "long", False), "N3": ("loam", "unit0", "long", False),
         "N5": ("clay", "unit", "long", True), "N6": ("clay", "unit", "long", False), "N7": ("clay", "unit0", "long", False),
         "N4": ("loam", "unit", "two", True), "N8": ("clay", "unit", "two", True)}
LEVELS = {"N1": F + G, "N2": F + G, "N3": F, "N5": F + G, "N6": F + G, "N7": F, "N4": F[1:], "N8": F[1:]}
ROWS = {r: [CASES[r] + (m,) for m in LEVELS[r]] for r in CASES}
ORDER = ["N1", "N2", "N3", "N5", "N6", "N7", "N4", "N8"]


def tag(row, soil, cons, storm, fed, mesh, extra=""):
    return f"{row}_{soil}_{cons}_{storm}_{'fed' if fed else 'unfed'}_{mesh}{extra}"


def args(soil, cons, storm, fed, mesh):
    a = ["--soil", soil, "--construction", cons, "--storm", storm, "--mesh", mesh]
    return a + (["--fed"] if fed else []) + ["--kind", "read"]


def cap_for(row, mesh, floor=False, reg=False):
    """Ruling 4: N5's floor runs at F3 have 55 min; ruling 6: N8 at F3 has 55 min; the go ruling on caps: N5's N10 runs at F3
    have 55 min; every other run 30 min."""
    if mesh == "F3" and ((row == "N5" and (floor or reg)) or row == "N8"):
        return CAP_LONG
    return CAP


def job(row, c, extra="", more=(), floor=False, reg=False):
    a = args(*c)
    return (tag(row, *c, extra), cap_for(row, c[4], floor, reg), a[:-2] + list(more) + a[-2:])


def first_jobs():
    return [job(r, c) for r in ORDER for c in ROWS[r]]


def _levels(W):
    """One level, or several in order: the registered level first, then the reviewer's supplement S3 level (W_tot)."""
    return [W] if isinstance(W, str) else list(W)


def _unique(jobs):
    """Each run once, in order (a run named at two levels keeps its first place and its cap)."""
    out, seen = [], set()
    for j in jobs:
        if j[0] not in seen:
            seen.add(j[0])
            out.append(j)
    return out


def floor_jobs(W):
    """N9: N1, N2, N3, N5, N6, N7 at W, and N1, N5 at F3; each at half the largest step and at a ten times tighter stop.
    A case named twice (W = F3, or two levels) runs once."""
    jobs = []
    for w in _levels(W):
        cases = [(r, CASES[r] + (w,)) for r in ("N1", "N2", "N3", "N5", "N6", "N7")] + \
                [(r, CASES[r] + ("F3",)) for r in ("N1", "N5")]
        for r, c in cases:
            for extra, more in (("_dt0.5", ["--dt-max", "0.00125"]), ("_tol1e-9", ["--tol", "1e-9"])):
                jobs.append(job(r, c, extra, more, floor=True))
    return _unique(jobs)


def regularisation_jobs(W):
    """N10: N1, N2, N5, N6 at W with eps/2 and eps/4 (delta scales with eps); N1 and N5 also at the level after W."""
    jobs = []
    for w in _levels(W):
        nxt = {"F0": "F1", "F1": "F2", "F2": "F3"}.get(w)
        cases = [(r, CASES[r] + (w,)) for r in ("N1", "N2", "N5", "N6")]
        if nxt:
            cases += [(r, CASES[r] + (nxt,)) for r in ("N1", "N5")]
        jobs += [job(r, c, f"_eps{e}", ["--eps", e], reg=True) for r, c in cases for e in ("2.5e-4", "1.25e-4")]
    return _unique(jobs)


def cost_cases(W):
    """N11: N1-N8 at W, from the rows' cases (not from the spatial table: N4 and N8 at F0 too)."""
    return [(r, CASES[r] + (w,)) for w in _levels(W) for r in ORDER]


def git(*a):
    r = subprocess.run(["git", *a], capture_output=True, text=True, cwd=HERE)
    if r.returncode != 0:
        raise RuntimeError(f"git {' '.join(a)} failed ({r.returncode}): {r.stderr.strip()}")
    return r.stdout


def clean():
    return git("status", "--porcelain").strip() == ""


def on_ac():
    return subprocess.run('pmset -g batt | head -1 | grep -q "AC Power"', shell=True).returncode == 0


def ledger():
    return [json.loads(l) for l in open(LEDGER)] if os.path.exists(LEDGER) else []


def ledger_names():
    """{name: outcome} of every run in the ledger, whatever its outcome."""
    return {r["name"]: r.get("outcome") for r in ledger()}


def used():
    return sum(r.get("wall_s", 0.0) for r in ledger())


def plan_cap(cap, used_s, running_caps, budget):
    """(the cap to launch with, whether the budget cut it), or (None, False) when under MIN_CAP is left."""
    left = budget - used_s - sum(running_caps)
    if left < MIN_CAP:
        return None, False
    return (cap, False) if cap <= left else (left, True)


def outcome_label(cap_rec, summary_outcome, cut):
    if cap_rec.get("capped"):
        return "stopped by the budget" if cut else "capped"
    return summary_outcome or "no summary"


def others_running():
    """Other unit2d runs and any parflow process on the machine (pgrep lines)."""
    found = []
    for pat in (["-fl", "prototype/unit2d/case.py"], ["-fl", "prototype/unit2d/capped.py"], ["-l", "parflow"]):
        out = subprocess.run(["pgrep", *pat], capture_output=True, text=True).stdout.splitlines()
        found += [l for l in out if l.strip()]
    return found


def check_alone(found):
    if found:
        raise SystemExit(f"N11 not started: the machine is not alone: {found[:5]}")


def _write_ledger(rec):
    with open(LEDGER, "a") as f:
        f.write(json.dumps(rec) + "\n")


def launch(name, cap, a):
    out = os.path.join(ROOT, name)
    if os.path.exists(out):
        raise SystemExit(f"{out} exists: every run folder is fresh")
    p = subprocess.Popen([PY, os.path.join(HERE, "capped.py"), str(cap), out] + a, cwd=HERE,
                         stdout=open(out + ".runner.log", "w"), stderr=subprocess.STDOUT)
    return p, out, time.time()


def run_list(jobs, parallel=AT_ONCE, budget=READ_BUDGET, alone=False):
    """jobs: [(name, cap, args)], in order, at most `parallel` at once, under the budget (running caps reserved)."""
    os.makedirs(ROOT, exist_ok=True)
    live = []
    for name, cap, a in jobs:
        done = ledger_names()
        if name in done:
            with open(REUSED, "a") as f:
                f.write(json.dumps(dict(name=name, outcome=done[name], at=time.strftime("%Y-%m-%d %H:%M:%S"))) + "\n")
            print(f"{time.strftime('%H:%M:%S')} reused {name} ({done[name]}): already in the ledger, not run again", flush=True)
            continue
        while len(live) >= parallel:
            live = _reap(live)
            time.sleep(2)
        if not on_ac():
            raise SystemExit(f"on battery: stopped before {name}")
        if not clean():
            raise SystemExit(f"the tree is not clean: stopped before {name}")
        if alone:
            check_alone(others_running())
        c, cut = plan_cap(cap, used(), [x[3] for x in live], budget)
        if c is None:
            _write_ledger(dict(name=name, wall_s=0.0, outcome="not run (budget)", registered_cap_s=cap))
            print(f"budget: {name} not run", flush=True)
            continue
        p, out, t0 = launch(name, c, a)
        live.append((p, out, t0, c, cap, cut))
        print(f"{time.strftime('%H:%M:%S')} launch {name} (cap {c:.0f} s{', cut by the budget' if cut else ''})", flush=True)
    while live:
        live = _reap(live)
        time.sleep(2)


def _reap(live):
    keep = []
    for item in live:
        p, out, t0, c, cap, cut = item
        if p.poll() is None:
            keep.append(item)
            continue
        cj = os.path.join(out, "cap.json")
        cap_rec = json.load(open(cj)) if os.path.exists(cj) else {}
        summ = os.path.join(out, "summary.json")
        s_out = json.load(open(summ))["outcome"] if os.path.exists(summ) else None
        rec = dict(name=os.path.basename(out), wall_s=cap_rec.get("wall_s", time.time() - t0),
                   outcome=outcome_label(cap_rec, s_out, cut), cap_s=c, registered_cap_s=cap, ended=time.strftime("%H:%M:%S"))
        _write_ledger(rec)
        print(f"{rec['ended']} {rec['name']}: {rec['outcome']} after {rec['wall_s']:.0f} s (run time used {used():.0f} s)", flush=True)
    return keep


def process_wall(name):
    """N11's wall time: process start to exit, output included (cap.json, measured outside case.py); None if missing."""
    p = os.path.join(ROOT, name, "cap.json")
    return json.load(open(p))["wall_s"] if os.path.exists(p) else None


def first():
    run_list(first_jobs(), budget=FIRST_PASS_N1_N8)


def floors(W):
    run_list(floor_jobs(W))


def regularisation(W):
    run_list(regularisation_jobs(W))


def cost(W):
    for r, c in cost_cases(W):
        j = job(r, c, "_cost1")
        run_list([j], parallel=1, alone=True)
        w1 = process_wall(j[0])
        if w1 is not None and w1 <= 300:
            run_list([job(r, c, f"_cost{k}") for k in (2, 3)], parallel=1, alone=True)


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else ""
    if what == "first":
        first()
    elif what in ("floors", "regularisation", "cost") and len(sys.argv) > 2:
        globals()[what](sys.argv[2:])
    else:
        raise SystemExit(__doc__)
