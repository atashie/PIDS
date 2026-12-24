#!/usr/bin/env python3
"""The strip tool's runs (registration d4df945 §3, §5 K1, §7, §8; build addendum §9), each under capped_any.py with its
cap, into ~/parflow-runs/unit2d_strip_tool/, with a ledger of process wall times and gates (ledger.jsonl).

  strip_runs.py verify                         K1's verification runs (verify/), in order; then verify_strip/k1_check.py
  strip_runs.py runs [--through CODE] [--approved CODE ...] [--withheld CODE ...] [--k1 JSON]
                                               the 22 runs of §3 in the registered order, up to CODE

Every run is alone on the machine (no other unit2d run, no parflow process), on mains power, from a clean tree, one attempt
(a run the ledger has is not run again). Caps (§3): nine units 10,800 s (A2 21,600 s), 18 units 14,400 s, 36 units 28,800 s;
verification 1,800 s, the regressions of SS2 and SS5 3,600 s. Budgets (§8): 144,000 s of summed process wall for the runs,
14,400 s for verification; a verification job whose cap does not fit stops the driver.
- No run of §3 launches unless K1's verdict (verify_strip/k1_check.py's JSON) says K1 passes.
- Rule 4: before each launch the driver states the run's projection (the table's, or §3's refit); the run launches only if
  the projection is at most 1.5 times the table's, under the cap, and the budget used plus the cap fits. Otherwise the
  driver stops before it; the reviewer asks Arik, whose decision is entered by name: --approved CODE launches it, --withheld
  CODE enters it as missing.
- Rule 6: a run whose needed run is missing, capped, stalled or fails K0, K4 or K5 is entered as not launched and the
  driver goes on.
- Rule 5: a completed run that fails K0 stops the package.
Refits (§3) take w(SS1), w(SS2), w(SS4), w(SS5) from the sloped test's ledger (the archived strips' process walls)."""
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "reading_strip"))
import strip_gates as sg  # noqa: E402

ROOT = os.path.expanduser("~/parflow-runs/unit2d_strip_tool")
LEDGER = os.path.join(ROOT, "ledger.jsonl")
SLOPE_LEDGER = os.path.expanduser("~/parflow-runs/unit2d_slope/ledger.jsonl")
PY = sys.executable
RUN_BUDGET_S, VERIFY_BUDGET_S = 144000.0, 14400.0
VERIFY_CAP_S, REGRESSION_CAP_S = 1800.0, 3600.0
CAPS = {9: 10800.0, 18: 14400.0, 36: 28800.0}
HALF_STEP = 0.00125
Z_LOW = 0.15

_T = [("A1", "A", "loam", "F1", 9, 0.10, "", 130), ("A3", "A", "loam", "F2", 9, 0.10, "dt0.5", 1230),
      ("D1", "D", "loam", "F2", 9, 0.10, "control", 620), ("D2", "D", "clay", "F1", 9, 0.10, "control", 1870),
      ("D3", "D", "loam", "F2", 9, 0.02, "control", 620), ("D4", "D", "clay", "F1", 9, 0.02, "control", 1770),
      ("E1", "E", "loam", "F2", 9, 0.10, "low", 620), ("E2", "E", "clay", "F1", 9, 0.10, "low", 1870),
      ("E3", "E", "loam", "F2", 9, 0.10, "low_control", 620), ("E4", "E", "clay", "F1", 9, 0.10, "low_control", 1870),
      ("C1", "C", "loam", "F2", 9, 0.10, "open", 620), ("C2", "C", "clay", "F1", 9, 0.10, "open", 1870),
      ("B1", "B", "loam", "F2", 18, 0.10, "", 1740), ("B2", "B", "clay", "F1", 18, 0.10, "", 5290),
      ("A4", "A", "clay", "F1", 9, 0.10, "dt0.5", 3740), ("A2", "A", "clay", "F2", 9, 0.10, "", 7500),
      ("B3", "B", "loam", "F2", 36, 0.10, "", 4930), ("B5", "B", "loam", "F2", 36, 0.02, "", 4970),
      ("B4", "B", "clay", "F1", 36, 0.10, "", 14960), ("B6", "B", "clay", "F1", 36, 0.02, "", 14120),
      ("C3", "C", "loam", "F2", 36, 0.10, "open", 4930), ("C4", "C", "clay", "F1", 36, 0.10, "open", 14960)]
ORDER = [r[0] for r in _T]
RUNS = {c: dict(part=p, soil=s, mesh=m, n=n, S=S, variant=v, proj=float(w)) for c, p, s, m, n, S, v, w in _T}
NEEDS = dict(B3=["B1"], B5=["B1"], C3=["B1", "B3"], B4=["B2"], B6=["B2"], C4=["B2", "B4"], E3=["E1"], E4=["E2"])


def cap_of(code):
    return 21600.0 if code == "A2" else CAPS[RUNS[code]["n"]]


def run_name(code):
    r = RUNS[code]
    return f"{code}_{r['soil']}_{r['mesh']}_N{r['n']}_S{r['S']:g}" + (f"_{r['variant']}" if r["variant"] else "")


def run_job(code):
    r = RUNS[code]
    out = os.path.join(ROOT, run_name(code))
    cmd = [PY, os.path.join(HERE, "strip9.py"), out, "--soil", r["soil"], "--storm", "long", "--unit-mesh", r["mesh"],
           "--n-units", str(r["n"]), "--slope", str(r["S"]), "--sheet-slope", str(r["S"]), "--anchor", "last_nine",
           "--kind", "read"]
    v = r["variant"]
    if v == "dt0.5":
        cmd += ["--dt-max", str(HALF_STEP)]
    if v.startswith("low"):
        cmd += ["--z-table", str(Z_LOW)]
    if v.endswith("control"):
        cmd += ["--no-features"]
    if v == "open":
        cmd += ["--open-end"]
    return dict(name=run_name(code), code=code, cap=cap_of(code), kind="run", out=out, cmd=cmd, alone=True)


def _verify_jobs():
    V = os.path.join(ROOT, "verify")
    out = []

    def job(name, sub, cmd, cap=VERIFY_CAP_S, env=None):
        o = os.path.join(V, sub)
        j = dict(name=name, cap=cap, kind="verify", out=o, cmd=cmd(o), alone=True)
        if env:
            j["env"] = env(o)
        out.append(j)
    strip = os.path.join(HERE, "strip9.py")
    k1 = os.path.join(HERE, "verify_strip", "strip_k1.py")
    sv = os.path.join(HERE, "verify_slope", "slope_verify.py")
    job("V_a_S1", "a/S1_strip_loam_long_F1", lambda o: [PY, strip, o, "--soil", "loam", "--storm", "long", "--unit-mesh", "F1",
                                                         "--kind", "verify"])
    for soil, mesh in (("loam", "F2"), ("clay", "F1")):
        job(f"V_a_rest_strip3_{soil}_{mesh}", f"a/rest_strip3_{soil}_{mesh}",
            lambda o, s=soil, m=mesh: [PY, sv, "rest", o, "--unit", "strip3", "--soil", s, "--mesh", m, "--x0", "0.0",
                                       "--kind", "verify"])
    for item, sub, flags, n in (("d", "rest_closed", [], 18), ("e", "rest_open", ["--open-end"], 18)):
        for soil, mesh in (("loam", "F2"), ("clay", "F1")):
            job(f"V_{item}_{sub}_{soil}_{mesh}_N{n}", f"{item}/{sub}_{soil}_{mesh}_N{n}",
                lambda o, s=soil, m=mesh, f=flags, k=n: [PY, k1, "rest", o, "--soil", s, "--mesh", m, "--n-units", str(k)] + f
                + ["--kind", "verify"])
    for soil, mesh in (("loam", "F2"), ("clay", "F1")):
        job(f"V_g_drain_{soil}_{mesh}_N3", f"g/drain_{soil}_{mesh}_N3",
            lambda o, s=soil, m=mesh: [PY, k1, "drain", o, "--soil", s, "--mesh", m, "--kind", "verify"])
    for soil, mesh in (("loam", "F2"), ("clay", "F1")):
        job(f"V_h_control_rest_{soil}_{mesh}_N3", f"h/control_rest_{soil}_{mesh}_N3",
            lambda o, s=soil, m=mesh: [PY, k1, "rest", o, "--soil", s, "--mesh", m, "--n-units", "3", "--no-features",
                                       "--kind", "verify"])
    job("V_b_v1_v7", "b/v1_v7", lambda o: ["zsh", os.path.join(HERE, "verify", "verify_all.sh")], env=lambda o: dict(VDIR=o))
    for code, soil, mesh in (("SS2", "loam", "F2"), ("SS5", "clay", "F1")):
        job(f"V_a_{code}", f"a/{code}_strip_{soil}_long_{mesh}_S0.1",
            lambda o, s=soil, m=mesh: [PY, strip, o, "--soil", s, "--storm", "long", "--unit-mesh", m, "--slope", "0.1",
                                       "--sheet-slope", "0.1", "--kind", "verify"], cap=REGRESSION_CAP_S)
    return out


def jobs(step):
    if step == "verify":
        return _verify_jobs()
    if step == "runs":
        return [run_job(c) for c in ORDER]
    raise SystemExit(__doc__)


def ledger():
    return [json.loads(x) for x in open(LEDGER)] if os.path.exists(LEDGER) else []


def _record(rec):
    with open(LEDGER, "a") as f:
        f.write(json.dumps(rec) + "\n")


def used(led, kind):
    return sum(r.get("wall_s", 0.0) for r in led if r.get("kind") == kind)


def base_walls():
    """The archived strips' process walls (the sloped test's ledger), on which §3's table and refits rest."""
    led = [json.loads(x) for x in open(SLOPE_LEDGER)]
    out = {}
    for r in led:
        c = r["name"].split("_")[0]
        if c in ("SS1", "SS2", "SS4", "SS5") and r.get("outcome") == "completed" and not r.get("capped"):
            out[c] = float(r["wall_s"])
    return out


def _wall(code, led):
    """The process wall of a completed run (K4: complete under its cap), or None."""
    for r in led:
        if r.get("code") == code and r.get("outcome") == "completed" and not r.get("capped") and r.get("k4_ok", True):
            return float(r["wall_s"])
    return None


def projection(code, led):
    """Rule 4's projection [s]: the table's, or §3's refit for the 36-unit runs (None if the 18-unit run gives no measure)."""
    if code not in ("B3", "B5", "C3", "B4", "B6", "C4"):
        return RUNS[code]["proj"]
    b = base_walls()
    loam = RUNS[code]["soil"] == "loam"
    w18 = _wall("B1" if loam else "B2", led)
    if w18 is None:
        return None
    ref10, ref2 = (b["SS2"], b["SS1"]) if loam else (b["SS5"], b["SS4"])
    p = ref2 * (w18 / ref10) ** 2 if RUNS[code]["S"] == 0.02 else w18 ** 2 / ref10
    if code in ("C3", "C4"):
        wc = _wall("C1" if loam else "C2", led)
        if wc is not None:
            p *= wc / ref10
    return p


def launch_check(code, led, approved=()):
    p, table, cap = projection(code, led), RUNS[code]["proj"], cap_of(code)
    c1 = p is not None and p <= 1.5 * table
    c2 = p is not None and p < cap
    c3 = used(led, "run") + cap <= RUN_BUDGET_S
    ok = bool(c1 and c2 and c3)
    return dict(projection_s=p, table_s=table, cap_s=cap, within_1_5=bool(c1), under_cap=bool(c2), budget_fits=bool(c3),
                stop=bool(not ok and code not in approved), approved=bool(not ok and code in approved))


def run_valid(code):
    """Rule 6: the run is in the ledger as launched and its folder passes K0, K4 and K5 (strip_gates.valid)."""
    if not any(r.get("code") == code and r.get("outcome") not in ("not launched", "withheld") for r in ledger()):
        return False
    return bool(sg.valid(os.path.join(ROOT, run_name(code)))["ok"])


def blocked(code):
    return [c for c in NEEDS.get(code, []) if not run_valid(c)]


def git_clean():
    r = subprocess.run(["git", "status", "--porcelain"], capture_output=True, text=True, cwd=HERE)
    if r.returncode != 0:
        raise RuntimeError(f"git status failed: {r.stderr.strip()}")
    return r.stdout.strip() == ""


def on_ac():
    return subprocess.run('pmset -g batt | head -1 | grep -q "AC Power"', shell=True).returncode == 0


def others_running():
    found = []
    for pat in ("prototype/unit2d/capped_any.py", "prototype/unit2d/case.py", "prototype/unit2d/strip9.py",
                "prototype/unit2d/chain9.py", "prototype/unit2d/unitrun.py", "prototype/unit2d/verify_slope/",
                "prototype/unit2d/verify_strip/"):
        found += [x for x in subprocess.run(["pgrep", "-fl", pat], capture_output=True, text=True).stdout.splitlines() if x]
    found += [x for x in subprocess.run(["pgrep", "-l", "parflow"], capture_output=True, text=True).stdout.splitlines() if x]
    return found


def _outcome(out):
    p = os.path.join(out, "summary.json")
    return json.load(open(p)).get("outcome") if os.path.exists(p) else "see its log"


def run_one(job):
    if os.path.exists(job["out"]):
        raise SystemExit(f"{job['out']} exists: every run folder is fresh")
    os.makedirs(os.path.dirname(job["out"]), exist_ok=True)
    env = dict(os.environ, **job.get("env", {}))
    t0 = time.time()
    p = subprocess.run([PY, os.path.join(HERE, "capped_any.py"), str(job["cap"]), job["out"], "--"] + job["cmd"], cwd=HERE,
                       env=env, stdout=open(job["out"] + ".runner.log", "w"), stderr=subprocess.STDOUT)
    cj = job["out"] + ".cap.json"
    cap = json.load(open(cj)) if os.path.exists(cj) else {}
    rec = dict(name=job["name"], kind=job["kind"], wall_s=cap.get("wall_s", time.time() - t0), cap_s=job["cap"],
               capped=cap.get("capped"), returncode=cap.get("returncode", p.returncode), maxrss_bytes=cap.get("maxrss_bytes"),
               outcome=("capped" if cap.get("capped") else _outcome(job["out"])), ended=time.strftime("%Y-%m-%d %H:%M:%S"))
    for k in ("code", "projection_s", "approved"):
        if k in job:
            rec[k] = job[k]
    if job["kind"] == "run":
        g = dict(k0=sg.k0(job["out"]), k4=sg.k4(job["out"]), k5=sg.k5(job["out"]))
        rec.update(k0_ok=bool(g["k0"]["ok"]), k4_ok=bool(g["k4"]["ok"]), k5_ok=bool(g["k5"]["ok"]))
        rec["valid"] = bool(rec["k0_ok"] and rec["k4_ok"] and rec["k5_ok"])
    _record(rec)
    print(f"{rec['ended']} {rec['name']}: {rec['outcome']} after {rec['wall_s']:.0f} s "
          f"({job['kind']} used {used(ledger(), job['kind']):.0f} s)", flush=True)
    return rec


def _ready(name):
    if not on_ac():
        raise SystemExit(f"on battery: stopped before {name}")
    if not git_clean():
        raise SystemExit(f"the tree is not clean: stopped before {name}")
    if others_running():
        raise SystemExit(f"{name}: the machine is not alone: {others_running()[:3]}")


def run_verify():
    os.makedirs(ROOT, exist_ok=True)
    for job in _verify_jobs():
        led = ledger()
        if any(r["name"] == job["name"] for r in led):
            print(f"already in the ledger, not run again: {job['name']}", flush=True)
            continue
        _ready(job["name"])
        if used(led, "verify") + job["cap"] > VERIFY_BUDGET_S:
            raise SystemExit(f"verification budget: {job['name']} does not fit (used {used(led, 'verify'):.0f} s)")
        print(f"{time.strftime('%H:%M:%S')} launch {job['name']} (cap {job['cap']:.0f} s)", flush=True)
        run_one(job)


def run_runs(through=None, approved=(), withheld=(), k1=None):
    k1 = k1 or os.path.join(ROOT, "k1_check.json")
    if not (os.path.exists(k1) and json.load(open(k1)).get("K1_passes") is True):
        raise SystemExit(f"K1 has not passed ({k1}): no run of §3 starts")
    os.makedirs(ROOT, exist_ok=True)
    for code in ORDER:
        job = run_job(code)
        led = ledger()
        if any(r.get("code") == code for r in led):
            print(f"already in the ledger, not run again: {job['name']}", flush=True)
        elif code in withheld:
            _record(dict(name=job["name"], code=code, kind="run", wall_s=0.0, outcome="withheld",
                         why="rule 4: withheld by Arik's decision (through the reviewer)"))
            print(f"withheld by Arik's decision: {job['name']}", flush=True)
        elif blocked(code):
            b = blocked(code)
            _record(dict(name=job["name"], code=code, kind="run", wall_s=0.0, outcome="not launched",
                         why=f"rule 6: needs {', '.join(b)} (missing, capped, stalled or failing K0, K4 or K5)"))
            print(f"not launched (rule 6, needs {', '.join(b)}): {job['name']}", flush=True)
        else:
            _ready(job["name"])
            c = launch_check(code, led, approved)
            p = c["projection_s"]
            ptxt = "none" if p is None else f"{p:.0f} s"
            print(f"{code}: projection {ptxt} (table {c['table_s']:.0f} s, cap {c['cap_s']:.0f} s, runs used "
                  f"{used(led, 'run'):.0f} s)", flush=True)
            if c["stop"]:
                why = [w for w, ok in (("over 1.5 x the table", c["within_1_5"]), ("not under the cap", c["under_cap"]),
                                       ("the budget does not fit", c["budget_fits"])) if not ok]
                raise SystemExit(f"rule 4: {job['name']} stopped ({'; '.join(why)}); the reviewer asks Arik")
            job["projection_s"] = p
            if c["approved"]:
                job["approved"] = f"projection {ptxt}; launched by Arik's approval (--approved)"
            print(f"{time.strftime('%H:%M:%S')} launch {job['name']} (cap {job['cap']:.0f} s)", flush=True)
            run_one(job)
            rec = [r for r in ledger() if r.get("code") == code][-1]
            if rec.get("outcome") == "completed" and rec.get("k0_ok") is False:
                raise SystemExit(f"rule 5: {job['name']} completed and fails K0: the package stops; the reviewer reports to Arik")
        if code == through:
            return


def main(argv):
    if not argv or argv[0] not in ("verify", "runs"):
        raise SystemExit(__doc__)
    if argv[0] == "verify":
        if len(argv) != 1:
            raise SystemExit(__doc__)
        return run_verify()
    opts, key = dict(through=None, approved=set(), withheld=set(), k1=None), None
    for a in argv[1:]:
        if a in ("--through", "--approved", "--withheld", "--k1"):
            key = a[2:]
        elif key in ("approved", "withheld") and a in RUNS:
            opts[key].add(a)
        elif key in ("through", "k1") and opts[key] is None and (key == "k1" or a in RUNS):
            opts[key] = a
        else:
            raise SystemExit(__doc__)
    return run_runs(**opts)


if __name__ == "__main__":
    main(sys.argv[1:])
