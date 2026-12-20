#!/usr/bin/env python3
"""The chain package's verification and read runs (registration 48e5bd2 §2.5, §6, §7, §8), each under capped_any.py with its
cap, into ~/parflow-runs/unit2d_chain/, with a ledger of process wall times (ledger.jsonl).

Steps, in the registered order: verify (the regression on N1, N5, N6 at F1; V1-V7; T1; T2; T3), 5 (clay long: S3, C3),
6 (loam long: S1, C1), 7 (two-storm: S2, C2, S4, C4), 8 (C5-C8: chains at F0 and F2, long), 9 (C9, C10: half the largest
step), 10 (cost: C1-C4, each alone, three times, once if the first takes over 20 min). The driver runs one step per call;
the reviewer is told after verify and after step 5 (§6 rule 5), before the next step is called. A run the reviewer holds
(§6 rule 3: a run expected over 1 h goes to Arik first) is left out with --skip NAME; the others keep their order.

Caps: 55 min for a strip, a whole chain and the T2 replay; 30 min for a single unit and for V1-V7 (§6 rule 3).
Budget (§7): 5 h of summed process wall time; before a launch, the caps of the running runs and of the run about to launch are
reserved; 90 min are withheld for steps 8 and 9 until step 8 starts; a run that does not fit is not launched (its soil is
Incomplete). Two runs at once; the cost runs alone (no other unit2d run, no parflow process on the machine). Mains power and a
clean tree are checked at each launch; the read and verification runs run as kind read or verify.
Arik's raise of 2026-12-19 ("Raise the budget"): the budget is 7 h; step S4 runs S4 alone with a 2 h cap; step C11 runs the
one diagnosis round (the loam long chain at F3) alone with 55 min.
The loam mesh study (registration 0aebcd9): step C12 runs the loam long chain at F3 alone, cap 7,200 s (passed to the chain's
own deadline too), one attempt, with its own 7,200 s budget apart from the chain test's ledger.
Usage: chain_runs.py STEP [--skip NAME ...]"""
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.expanduser("~/parflow-runs/unit2d_chain")
LEDGER = os.path.join(ROOT, "ledger.jsonl")
PY = sys.executable
BUDGET_S, WITHHELD_S = 7 * 3600.0, 90 * 60.0     # 5 h registered (§7); 7 h by Arik's "Raise the budget", 2026-12-19
CAP_LONG, CAP_UNIT = 3300.0, 1800.0
AT_ONCE = 2
STORMS = {"long": "long", "two": "two"}


def _strip(name, soil, storm, mesh="F1", mode="inhouse", kind="read"):
    out = os.path.join(ROOT, name)
    return dict(name=name, cap=CAP_LONG, kind=kind, out=out,
                cmd=[PY, os.path.join(HERE, "strip9.py"), out, "--soil", soil, "--storm", storm, "--unit-mesh", mesh,
                     "--mode", mode, "--kind", kind])


def _chain(name, soil, storm, mesh="F1", dt_max=None, kind="read", alone=False):
    out = os.path.join(ROOT, name)
    cmd = [PY, os.path.join(HERE, "chain9.py"), out, "--soil", soil, "--storm", storm, "--mesh", mesh, "--kind", kind]
    if dt_max is not None:
        cmd += ["--dt-max", str(dt_max)]
    return dict(name=name, cap=CAP_LONG, kind=kind, out=out, cmd=cmd, alone=alone)


CAP_S4 = 7200.0                                      # Arik, 2026-12-19: S4 alone with a 2 h cap (§6 rule 3)
CAP_C12 = 7200.0                                     # the loam mesh study (registration 0aebcd9 §3): C12 alone, 7,200 s
STEP_BUDGETS = {"C12": 7200.0}                       # a step with its own budget, apart from the chain test's ledger


def jobs(step):
    if step == "verify":
        out = []
        for row, soil, fed in (("N1", "loam", True), ("N5", "clay", True), ("N6", "clay", False)):
            name = f"{row}_{soil}_unit_long_{'fed' if fed else 'unfed'}_F1"
            o = os.path.join(ROOT, "verify", "regression", name)
            out.append(dict(name=f"R_{name}", cap=CAP_UNIT, kind="verify", out=o,
                            cmd=[PY, os.path.join(HERE, "case.py"), o, "--soil", soil, "--mesh", "F1", "--kind", "verify"]
                            + (["--fed"] if fed else [])))
        out.append(dict(name="V1_V7", cap=CAP_UNIT, kind="verify", out=os.path.join(ROOT, "verify", "v1_v7"),
                        cmd=["zsh", os.path.join(HERE, "verify", "verify_all.sh")], env=dict(VDIR=os.path.join(ROOT, "verify", "v1_v7"))))
        for soil in ("loam", "clay"):
            o = os.path.join(ROOT, "verify", "t1", f"T1_{soil}_F1")
            out.append(dict(name=f"T1_{soil}_F1", cap=CAP_UNIT, kind="verify", out=o,
                            cmd=[PY, os.path.join(HERE, "unitrun.py"), o, "--soil", soil, "--storm", "long", "--mesh", "F1",
                                 "--feed", "0.25", "--kind", "verify"]))
        o = os.path.join(ROOT, "verify", "t2")
        out.append(dict(name="T2_replay_B_loam_long", cap=CAP_LONG, kind="verify", out=o,
                        cmd=[PY, os.path.join(HERE, "verify_chain", "t2_replay.py"), o, "--kind", "verify"]))
        out.append(_strip("T3_strip_PF1x1_loam_long", "loam", "long", mesh="PF1x1", mode="parflow", kind="verify"))
        out[-1]["out"] = os.path.join(ROOT, "verify", "t3")
        out[-1]["cmd"][2] = out[-1]["out"]
        return out
    if step == "5":
        return [_strip("S3_strip_clay_long_F1", "clay", "long"), _chain("C3_chain_clay_long_F1", "clay", "long")]
    if step == "6":
        return [_strip("S1_strip_loam_long_F1", "loam", "long"), _chain("C1_chain_loam_long_F1", "loam", "long")]
    if step == "7":
        return [_strip("S2_strip_loam_two_F1", "loam", "two"), _chain("C2_chain_loam_two_F1", "loam", "two"),
                _strip("S4_strip_clay_two_F1", "clay", "two"), _chain("C4_chain_clay_two_F1", "clay", "two")]
    if step == "8":
        return [_chain("C5_chain_loam_long_F0", "loam", "long", "F0"), _chain("C6_chain_loam_long_F2", "loam", "long", "F2"),
                _chain("C7_chain_clay_long_F0", "clay", "long", "F0"), _chain("C8_chain_clay_long_F2", "clay", "long", "F2")]
    if step == "9":
        return [_chain("C9_chain_loam_long_F1_dt0.5", "loam", "long", dt_max=0.00125),
                _chain("C10_chain_clay_long_F1_dt0.5", "clay", "long", dt_max=0.00125)]
    if step == "S4":                                 # held under §6 rule 3; run last, alone, with Arik's cap
        j = _strip("S4_strip_clay_two_F1", "clay", "two")
        return [dict(j, cap=CAP_S4, alone=True)]
    if step == "C11":                                # the one diagnosis round (§6 rule 4), named by the reviewer; no outcome
        return [_chain("C11_chain_loam_long_F3", "loam", "long", "F3", alone=True)]
    if step == "C12":                                # the loam chain on a fourth mesh, to completion; one attempt
        j = _chain("C12_chain_loam_long_F3", "loam", "long", "F3", alone=True)
        return [dict(j, cap=CAP_C12, cmd=j["cmd"] + ["--cap-s", str(CAP_C12)])]
    if step == "10":
        return [_chain(f"{c}_chain_{s}_{st}_F1_cost1", s, st, alone=True)
                for c, s, st in (("C1", "loam", "long"), ("C2", "loam", "two"), ("C3", "clay", "long"), ("C4", "clay", "two"))]
    raise SystemExit(__doc__)


def selected(step, skip=()):
    """The step's runs without the ones held (each held name must be one of the step's runs)."""
    js = jobs(step)
    unknown = set(skip) - {j["name"] for j in js}
    if unknown:
        raise SystemExit(f"not runs of step {step}: {sorted(unknown)}")
    return [j for j in js if j["name"] not in set(skip)]


def fits(used, running_caps, cap, step, budget=None):
    """The budget rule of §7: the caps of the running runs and of this run reserved; 90 min withheld before step 8. The
    budget is BUDGET_S unless given (the registered 5 h is 18,000 s)."""
    held = 0.0 if step in ("8", "9", "10", "S4", "C11", "C12") else WITHHELD_S
    return used + sum(running_caps) + cap <= (BUDGET_S if budget is None else budget) - held


def ledger():
    return [json.loads(l) for l in open(LEDGER)] if os.path.exists(LEDGER) else []


def used():
    return sum(r.get("wall_s", 0.0) for r in ledger())


def step_budget(step):
    return STEP_BUDGETS.get(step, BUDGET_S)


def step_used(step):
    """Run time charged to a step's budget: its own runs for a step with its own budget, else every run in the ledger."""
    if step not in STEP_BUDGETS:
        return used()
    names = {j["name"] for j in jobs(step)}
    return sum(r.get("wall_s", 0.0) for r in ledger() if r["name"] in names)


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
                "prototype/unit2d/chain9.py", "prototype/unit2d/unitrun.py"):
        found += [l for l in subprocess.run(["pgrep", "-fl", pat], capture_output=True, text=True).stdout.splitlines() if l]
    found += [l for l in subprocess.run(["pgrep", "-l", "parflow"], capture_output=True, text=True).stdout.splitlines() if l]
    return found


def _outcome(job):
    o = job["out"]
    for f in ("chain.json", "summary.json"):
        p = os.path.join(o, f)
        if os.path.exists(p):
            return json.load(open(p)).get("outcome")
    if job["name"] == "V1_V7":
        return "see verify4-like log"
    if job["name"].startswith("T2"):
        p = os.path.join(o, "replay.json")
        return f"replay done to unit {json.load(open(p))['done']}" if os.path.exists(p) else "no replay.json"
    return "no summary"


def launch(job):
    if os.path.exists(job["out"]):
        raise SystemExit(f"{job['out']} exists: every run folder is fresh")
    os.makedirs(os.path.dirname(job["out"]), exist_ok=True)
    env = dict(os.environ, PARFLOW_DIR=os.path.expanduser("~/parflow/install"), **job.get("env", {}))
    p = subprocess.Popen([PY, os.path.join(HERE, "capped_any.py"), str(job["cap"]), job["out"], "--"] + job["cmd"],
                         cwd=HERE, env=env, stdout=open(job["out"] + ".runner.log", "w"), stderr=subprocess.STDOUT)
    return dict(job=job, p=p, t0=time.time())


def _reap(live):
    keep = []
    for x in live:
        if x["p"].poll() is None:
            keep.append(x)
            continue
        j = x["job"]
        cj = j["out"] + ".cap.json"
        cap = json.load(open(cj)) if os.path.exists(cj) else {}
        rec = dict(name=j["name"], wall_s=cap.get("wall_s", time.time() - x["t0"]), cap_s=j["cap"], capped=cap.get("capped"),
                   returncode=cap.get("returncode"), outcome=("capped" if cap.get("capped") else _outcome(j)),
                   ended=time.strftime("%Y-%m-%d %H:%M:%S"))
        with open(LEDGER, "a") as f:
            f.write(json.dumps(rec) + "\n")
        print(f"{rec['ended']} {rec['name']}: {rec['outcome']} after {rec['wall_s']:.0f} s (used {used():.0f} s)", flush=True)
    return keep


def run_step(step, skip=()):
    os.makedirs(ROOT, exist_ok=True)
    live = []
    for name in skip:
        print(f"{time.strftime('%H:%M:%S')} held by the reviewer, not launched: {name}", flush=True)
    for job in selected(step, skip):
        alone = job.get("alone", False)
        while len(live) >= (1 if alone else AT_ONCE) or (alone and live):
            live = _reap(live)
            time.sleep(2)
        if not on_ac():
            raise SystemExit(f"on battery: stopped before {job['name']}")
        if job["kind"] in ("read", "verify") and not git_clean():
            raise SystemExit(f"the tree is not clean: stopped before {job['name']}")
        if alone and others_running():
            raise SystemExit(f"{job['name']}: the machine is not alone: {others_running()[:3]}")
        if not fits(step_used(step), [x["job"]["cap"] for x in live], job["cap"], step, budget=step_budget(step)):
            with open(LEDGER, "a") as f:
                f.write(json.dumps(dict(name=job["name"], wall_s=0.0, outcome="not run (budget)")) + "\n")
            print(f"budget: {job['name']} not run", flush=True)
            continue
        live.append(launch(job))
        print(f"{time.strftime('%H:%M:%S')} launch {job['name']} (cap {job['cap']:.0f} s)", flush=True)
        if alone:
            while live:
                live = _reap(live)
                time.sleep(2)
            if step == "10" and job["name"].endswith("_cost1"):
                w = ledger()[-1]["wall_s"]
                if w <= 1200.0:                                      # three times, once if the first takes over 20 min
                    for k in (2, 3):
                        j2 = dict(job, name=job["name"][:-1] + str(k), out=job["out"][:-1] + str(k))
                        j2["cmd"] = [c if c != job["out"] else j2["out"] for c in job["cmd"]]
                        if others_running():
                            raise SystemExit(f"{j2['name']}: the machine is not alone")
                        if not fits(used(), [], j2["cap"], step):
                            with open(LEDGER, "a") as f:
                                f.write(json.dumps(dict(name=j2["name"], wall_s=0.0, outcome="not run (budget)")) + "\n")
                            continue
                        live.append(launch(j2))
                        while live:
                            live = _reap(live)
                            time.sleep(2)
    while live:
        live = _reap(live)
        time.sleep(2)


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args or (len(args) > 1 and args[1] != "--skip"):
        raise SystemExit(__doc__)
    run_step(args[0], args[2:])
