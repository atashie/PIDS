#!/usr/bin/env python3
"""The sloped test's verification and read runs (registration 68de303 §2.4, §2.5, §6, §7; build addendum §9), each under
capped_any.py with its cap, into ~/parflow-runs/unit2d_slope/, with a ledger of process wall times (ledger.jsonl).

Steps: verify (J1: the regression on N1, N5, N6, C1 and S1 at the defaults; V1-V7 and the suite; rest, mirror, relaxation;
T1 at S = 0.10), then the read steps in the registered order: 2 (SS1, SC1), 3 (SS4, SC4, SS2, SC2, SS5, SC5), 4 (SS3, SC3,
SS6, SC6), 5 (SC7-SC10). One step per call; the reviewer is told after verify (with verify_slope/check.py's verdict) and
after each read step.

Every run is alone on the machine (no other unit2d run, no parflow process), on mains power, from a clean tree, one at a time.
Caps: 7,200 s per read run (passed to a chain's own deadline too), 1,800 s per verification run. Budgets (§7): 36,000 s of
summed process wall for the read runs, 7,200 s for verification; a launch whose cap does not fit what is left stops the
driver (the reviewer asks Arik). Projections (§6 rule 3), from the process wall times of earlier runs: a read run whose
projection is over 3,600 s stops the driver before it (the reviewer asks Arik); a projection resting on a run that was capped
or not run is 7,200 s. If SS1 is capped, the loam cells are Incomplete: no further loam run is launched (each is entered in
the ledger as withheld) and the clay runs proceed.
One attempt per run: a step entered again (after a stop) skips every run the ledger already has. A run Arik approved over
3,600 s by projection (through the reviewer) is named with --approved CODE; it alone passes that stop, and its ledger line
says so (SS6, Arik's approval of 2026-12-23).
Usage: slope_runs.py STEP [--approved CODE ...]"""
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.expanduser("~/parflow-runs/unit2d_slope")
LEDGER = os.path.join(ROOT, "ledger.jsonl")
PY = sys.executable
READ_BUDGET_S, VERIFY_BUDGET_S = 36000.0, 7200.0
READ_CAP_S, VERIFY_CAP_S = 7200.0, 1800.0
STOP_OVER_S = 3600.0

# (soil, storm, mesh, S, dt_max) per run; the sheet slope equals S (§2.1)
READS = dict(SS1=("loam", "long", "F2", 0.02, None), SC1=("loam", "long", "F2", 0.02, None),
             SS2=("loam", "long", "F2", 0.10, None), SC2=("loam", "long", "F2", 0.10, None),
             SS3=("loam", "two", "F2", 0.02, None), SC3=("loam", "two", "F2", 0.02, None),
             SS4=("clay", "long", "F1", 0.02, None), SC4=("clay", "long", "F1", 0.02, None),
             SS5=("clay", "long", "F1", 0.10, None), SC5=("clay", "long", "F1", 0.10, None),
             SS6=("clay", "two", "F1", 0.02, None), SC6=("clay", "two", "F1", 0.02, None),
             SC7=("loam", "long", "F1", 0.10, None), SC8=("clay", "long", "F2", 0.10, None),
             SC9=("loam", "long", "F2", 0.10, 0.00125), SC10=("clay", "long", "F1", 0.10, 0.00125))
ORDER = {"2": ["SS1", "SC1"], "3": ["SS4", "SC4", "SS2", "SC2", "SS5", "SC5"], "4": ["SS3", "SC3", "SS6", "SC6"],
         "5": ["SC7", "SC8", "SC9", "SC10"]}
# §6 rule 3: (base run, factor) or a fixed number of seconds; SS1 has none
PROJ = dict(SS2=("SS1", 1.0), SS3=("SS1", 1.5), SS4=1540.0, SS5=("SS4", 1.0), SS6=("SS4", 2.2), SC1=450.0, SC2=("SC1", 1.0),
            SC3=("SC1", 1.45), SC4=456.0, SC5=("SC4", 1.0), SC6=("SC4", 1.95), SC7=("SC2", 0.2), SC8=("SC5", 4.0),
            SC9=("SC2", 2.0), SC10=("SC5", 2.0))


def read_name(code):
    soil, storm, mesh, S, dt = READS[code]
    kind = "strip" if code.startswith("SS") else "chain"
    return f"{code}_{kind}_{soil}_{storm}_{mesh}_S{S:g}" + ("_dt0.5" if dt else "")


def _read_job(code):
    soil, storm, mesh, S, dt = READS[code]
    name = read_name(code)
    out = os.path.join(ROOT, name)
    if code.startswith("SS"):
        cmd = [PY, os.path.join(HERE, "strip9.py"), out, "--soil", soil, "--storm", storm, "--unit-mesh", mesh]
    else:
        cmd = [PY, os.path.join(HERE, "chain9.py"), out, "--soil", soil, "--storm", storm, "--mesh", mesh, "--cap-s",
               str(READ_CAP_S)] + (["--dt-max", str(dt)] if dt else [])
    cmd += ["--slope", str(S), "--sheet-slope", str(S), "--kind", "read"]
    return dict(name=name, code=code, soil=soil, cap=READ_CAP_S, kind="read", out=out, cmd=cmd, alone=True)


def _verify_jobs():
    V = os.path.join(ROOT, "verify")
    out = []

    def job(name, o, cmd, env=None):
        j = dict(name=name, cap=VERIFY_CAP_S, kind="verify", out=o, cmd=cmd, alone=True)
        if env:
            j["env"] = env
        out.append(j)
    for row, soil, fed in (("N1", "loam", True), ("N5", "clay", True), ("N6", "clay", False)):
        n = f"{row}_{soil}_unit_long_{'fed' if fed else 'unfed'}_F1"
        o = os.path.join(V, "regression", n)
        job(f"V_R_{n}", o, [PY, os.path.join(HERE, "case.py"), o, "--soil", soil, "--mesh", "F1", "--kind", "verify"]
            + (["--fed"] if fed else []))
    o = os.path.join(V, "regression", "C1_chain_loam_long_F1")
    job("V_R_C1_chain_loam_long_F1", o, [PY, os.path.join(HERE, "chain9.py"), o, "--soil", "loam", "--storm", "long", "--mesh",
                                         "F1", "--kind", "verify", "--cap-s", str(VERIFY_CAP_S)])
    o = os.path.join(V, "regression", "S1_strip_loam_long_F1")
    job("V_R_S1_strip_loam_long_F1", o, [PY, os.path.join(HERE, "strip9.py"), o, "--soil", "loam", "--storm", "long",
                                         "--unit-mesh", "F1", "--kind", "verify"])
    o = os.path.join(V, "v1_v7")
    job("V_V1_V7", o, ["zsh", os.path.join(HERE, "verify", "verify_all.sh")], env=dict(VDIR=o))
    sv = os.path.join(HERE, "verify_slope", "slope_verify.py")
    for what, soil, mesh, x0 in (("unit", "loam", "F2", 0.0), ("unit", "loam", "F2", 8.0), ("unit", "clay", "F1", 0.0),
                                 ("unit", "clay", "F1", 8.0), ("strip3", "loam", "F2", 0.0), ("strip3", "clay", "F1", 0.0)):
        n = f"{what}_{soil}_{mesh}" + (f"_x{x0:g}" if what == "unit" else "")
        o = os.path.join(V, "rest", n)
        job(f"V_rest_{n}", o, [PY, sv, "rest", o, "--unit", what, "--soil", soil, "--mesh", mesh, "--x0", str(x0), "--kind",
                               "verify"])
    for test in ("mirror", "relax"):
        for soil, mesh in (("loam", "F2"), ("clay", "F1")):
            o = os.path.join(V, test, f"{soil}_{mesh}")
            job(f"V_{test}_{soil}_{mesh}", o, [PY, sv, test, o, "--soil", soil, "--mesh", mesh, "--kind", "verify"])
    for soil, mesh in (("loam", "F2"), ("clay", "F1")):
        o = os.path.join(V, "t1", f"T1_{soil}_{mesh}")
        job(f"V_T1_{soil}_{mesh}", o, [PY, os.path.join(HERE, "unitrun.py"), o, "--soil", soil, "--storm", "long", "--mesh", mesh,
                                       "--feed", "0.25", "--slope", "0.1", "--sheet-slope", "0.1", "--x0", "1", "--kind", "verify"])
    return out


def jobs(step):
    if step == "verify":
        return _verify_jobs()
    if step in ORDER:
        return [_read_job(c) for c in ORDER[step]]
    raise SystemExit(__doc__)


def ledger():
    return [json.loads(l) for l in open(LEDGER)] if os.path.exists(LEDGER) else []


def _code(name):
    return name.split("_")[0]


def used(led, kind):
    """Summed process wall of the read runs (names SS*, SC*) or of the verification runs (names V_*)."""
    sel = (lambda n: n.startswith("V_")) if kind == "verify" else (lambda n: _code(n) in READS)
    return sum(r.get("wall_s", 0.0) for r in led if sel(r["name"]))


def fits(led, kind, cap):
    return used(led, kind) + cap <= (VERIFY_BUDGET_S if kind == "verify" else READ_BUDGET_S)


def _wall(code, led):
    for r in led:
        if _code(r["name"]) == code and r.get("outcome") != "withheld":
            return None if r.get("capped") else r["wall_s"]
    return None


def projection(code, led):
    """§6 rule 3's projection of a read run [s]: None for SS1; 7,200 s if its base run was capped or not run."""
    rule = PROJ.get(code)
    if rule is None:
        return None
    if isinstance(rule, float):
        return rule
    w = _wall(rule[0], led)
    return READ_CAP_S if w is None else rule[1] * w


def launch_check(code, led, approved=()):
    """The stop over 3,600 s by projection, unless Arik approved this run by name (through the reviewer)."""
    p = projection(code, led)
    over = bool(p is not None and p > STOP_OVER_S)
    return dict(projection_s=p, over=over, approved=bool(over and code in approved), stop=bool(over and code not in approved))


def loam_withheld(led):
    return any(_code(r["name"]) == "SS1" and r.get("capped") for r in led)


def withheld(job, led):
    return job["kind"] == "read" and job["soil"] == "loam" and job["code"] != "SS1" and loam_withheld(led)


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
                "prototype/unit2d/chain9.py", "prototype/unit2d/unitrun.py", "prototype/unit2d/verify_slope/"):
        found += [l for l in subprocess.run(["pgrep", "-fl", pat], capture_output=True, text=True).stdout.splitlines() if l]
    found += [l for l in subprocess.run(["pgrep", "-l", "parflow"], capture_output=True, text=True).stdout.splitlines() if l]
    return found


def _record(rec):
    with open(LEDGER, "a") as f:
        f.write(json.dumps(rec) + "\n")


def _outcome(job):
    for f in ("chain.json", "summary.json"):
        p = os.path.join(job["out"], f)
        if os.path.exists(p):
            return json.load(open(p)).get("outcome")
    return "see its log"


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
               capped=cap.get("capped"), returncode=cap.get("returncode", p.returncode),
               outcome=("capped" if cap.get("capped") else _outcome(job)), ended=time.strftime("%Y-%m-%d %H:%M:%S"))
    if job.get("approved_over_3600"):
        rec["approved_over_3600"] = job["approved_over_3600"]
    _record(rec)
    print(f"{rec['ended']} {rec['name']}: {rec['outcome']} after {rec['wall_s']:.0f} s "
          f"({job['kind']} used {used(ledger(), job['kind']):.0f} s)", flush=True)
    return rec


def run_step(step, approved=()):
    os.makedirs(ROOT, exist_ok=True)
    for job in jobs(step):
        led = ledger()
        if any(r["name"] == job["name"] for r in led):
            print(f"already in the ledger, not run again: {job['name']}", flush=True)
            continue
        if withheld(job, led):
            _record(dict(name=job["name"], kind="read", wall_s=0.0, outcome="withheld", why="SS1 capped: loam cells Incomplete"))
            print(f"withheld (SS1 capped): {job['name']}", flush=True)
            continue
        if not on_ac():
            raise SystemExit(f"on battery: stopped before {job['name']}")
        if not git_clean():
            raise SystemExit(f"the tree is not clean: stopped before {job['name']}")
        if others_running():
            raise SystemExit(f"{job['name']}: the machine is not alone: {others_running()[:3]}")
        if not fits(led, job["kind"], job["cap"]):
            raise SystemExit(f"budget: {job['name']} does not fit ({job['kind']} used {used(led, job['kind']):.0f} s); "
                             "the reviewer asks Arik")
        if job["kind"] == "read":
            c = launch_check(job["code"], led, approved)
            if c["stop"]:
                raise SystemExit(f"{job['name']}: projection {c['projection_s']:.0f} s is over 3,600 s; the reviewer asks "
                                 "Arik before this run")
            if c["approved"]:
                job = dict(job, approved_over_3600=f"projection {c['projection_s']:.0f} s; approved by Arik (--approved)")
        print(f"{time.strftime('%H:%M:%S')} launch {job['name']} (cap {job['cap']:.0f} s)", flush=True)
        run_one(job)


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args or (len(args) > 1 and args[1] != "--approved") or len(args) == 2:
        raise SystemExit(__doc__)
    run_step(args[0], set(args[2:]))
