#!/usr/bin/env python3
"""G0 host-skin gate, LOCAL driver (native ParFlow on this Mac; replaces canonical/run_g0.sh's Docker
idiom). Same registered matrix and order as docs/plans/2026-09-23-G0-host-skin-gate-prereg.md §2:

    python run_g0_local.py stage1 [--jobs 2]     # DX = 1 m: 4 cells x A1/A2/A3
    python run_g0_local.py stage2 [--jobs 2]     # DX = 0.25 m: clay_ref/loam_ref/loam_int x A2/A3, sand_int x A3
    python run_g0_local.py B                     # package B (only if A fails)
    python run_g0_local.py report [--runtime]    # g0_report.py on the local summaries
    --precond SMG / --substeps 20 apply the registered solver ladder to reruns (ss20 is tagged _ss20, §7.17).
    --storm-from --rec-precond SMG (or --rec-substeps 20 / --rec-tol 1e-5): rerun ONLY the recession of a
      realization whose storm completed, reusing that storm (prereg §7.15; tagged _rec*, provenance saved).

Wall-clock per run and the core count are written to the log (a gate output). Resume rule (Codex review
G0-S2-03, 2026-09-25): an existing summary is skipped ONLY when it is complete AND records this
configuration; a stalled attempt of the same configuration is archived to attempts/<tag>/<stamp>/ and
retried; a different configuration under the same name is refused; a run directory whose storm a
completed recession summary reuses is never cleaned or overwritten.
"""
import argparse
import concurrent.futures as cf
import glob
import os
import shutil
import subprocess
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import g0_profiles as gp                         # noqa: E402
import g0_report as g0                           # noqa: E402
import pf_logs                                   # noqa: E402

RUN_DIR = os.path.expanduser(os.environ.get("PF_G0_RUN_DIR", "~/parflow-runs/g0"))
PARFLOW_DIR = os.path.expanduser(os.environ.get("PARFLOW_DIR", "~/parflow/install"))
DECK, DEPS = "feature_trench_tiltedv.py", ("pad_geometry.py", "pf_logs.py")

STAGES = {
    "stage1": [(c, r, 1.0) for c in ("clay_ref", "loam_ref", "sand_int", "loam_int") for r in ("A1", "A2", "A3")],
    "stage2": [(c, r, 0.25) for c in ("clay_ref", "loam_ref", "loam_int") for r in ("A2", "A3")] + [("sand_int", "A3", 0.25)],
    "B": [(c, "B", 1.0) for c in ("clay_ref", "loam_ref", "sand_int", "loam_int")],
}


def clean_run_dir(tag):
    """Remove runs/<tag> before a (re)run: the deck globs every dump present and restarts its recession
    from the highest-numbered one, so a rerun in a used directory splices realizations (review G0-2)."""
    d = os.path.join(RUN_DIR, "runs", tag)
    if os.path.isdir(d):
        shutil.rmtree(d)
    return d


def env_for(cell, rung, dx, precond, substeps, eta="EtaConstant", rec_precond="", tol="1e-6", rec_substeps=0, rec_tol="",
            maxfail=3, rec_maxfail=0):
    prof = gp.profile_string(gp.dz_profile(**gp.G0_RUNGS[rung]))
    return g0.env_for(cell, rung, dx, precond=precond, profile=prof, eta=eta, rec_precond=rec_precond, tol=tol,
                      rec_substeps=rec_substeps, rec_tol=rec_tol, maxfail=maxfail, rec_maxfail=rec_maxfail,
                      substeps=substeps)                  # PF_TAG_SUBSTEPS=1: ss20 realizations are named _ss20


def summary_state(summary, env, substeps):
    """'done' (every phase complete, the meter complete, and the file records THIS configuration), 'stalled'
    (this configuration, incomplete) or 'mismatch' (another configuration under this name: a legacy file
    whose untagged storm substeps differ, or an edited environment). Existence alone is not completion."""
    with np.load(summary, allow_pickle=False) as z:
        keys = set(z.files)
        complete = bool(np.all(z["phases_complete"])) if "phases_complete" in keys else False
        if "overlandsum_missing" in keys and int(z["overlandsum_missing"]) > 0:
            complete = False
        if "config" in keys:
            same = str(z["config"]) == pf_logs.config_string(env)
        else:                                            # legacy summary: everything but the substeps is in the tag
            same = ("substeps" in keys) and int(z["substeps"]) == int(substeps)
    if not same:
        return "mismatch"
    return "done" if complete else "stalled"


def storm_referenced_by(tag):
    """Live summaries whose reused storm lives in runs/<tag> (their `storm_source`): that directory is
    evidence for them and is never cleaned, archived or overwritten."""
    refs = []
    for p in sorted(glob.glob(os.path.join(RUN_DIR, "summaries", "trench_*.npz"))):
        with np.load(p, allow_pickle=False) as z:
            if "storm_source" in z.files and str(z["storm_source"]) == tag:
                refs.append(os.path.basename(p))
    return refs


def archive_attempt(tag):
    """Move a stalled attempt (run dir, summary, driver log) to attempts/<tag>/<stamp>/ before the retry:
    the evidence is retained and nothing is overwritten in place. Returns the archive directory."""
    stamp = time.strftime("%Y%m%dT%H%M%S")
    dest = os.path.join(RUN_DIR, "attempts", tag, stamp)
    os.makedirs(dest, exist_ok=True)
    for src, name in ((os.path.join(RUN_DIR, "runs", tag), "run"),
                      (os.path.join(RUN_DIR, "summaries", f"trench_{tag}.npz"), f"trench_{tag}.npz"),
                      (os.path.join(RUN_DIR, "logs", f"{tag}.log"), f"{tag}.log")):
        if os.path.exists(src):
            shutil.move(src, os.path.join(dest, name))
    return dest


def storm_source(cell, rung, dx, precond, eta, tol, maxfail=3, substeps=5):
    """(source tag, its run dir, storm complete?) for a recession-only rerun (prereg §7.15): the same
    realization WITHOUT recession levers, whose own storm must be complete (step table at the full duration
    AND a successful final solve, pf_logs.phase_complete). The deck re-derives the storm substeps from the
    source's own keys and refuses a mismatch."""
    src = g0.tag_for(cell, rung, dx, precond, eta, "", tol, maxfail=maxfail, substeps=substeps)
    d = os.path.join(RUN_DIR, "runs", src)
    storm_dur = float(g0.CELLS[cell][1])
    return src, d, pf_logs.phase_complete(os.path.join(d, f"{src}_storm.out.log"), storm_dur)


def _run(cell, rung, dx, precond, substeps, eta="EtaConstant", rec_precond="", tol="1e-6", procs="1x1",
         rec_substeps=0, rec_tol="", storm_from=False, maxfail=3, rec_maxfail=0):
    tag = g0.tag_for(cell, rung, dx, precond, eta, rec_precond, tol, rec_substeps, rec_tol, maxfail, rec_maxfail,
                     substeps=substeps)                   # the deck's tag, incl. _ss<n> and its _recss suppression rule
    summary = os.path.join(RUN_DIR, "summaries", f"trench_{tag}.npz")
    env = dict(os.environ)
    env.update(env_for(cell, rung, dx, precond, substeps, eta, rec_precond, tol, rec_substeps, rec_tol, maxfail, rec_maxfail))
    if storm_from:
        src, src_dir, ok = storm_source(cell, rung, dx, precond, eta, tol, maxfail, substeps)
        if src == tag:
            return tag, "no rec lever", 0.0                  # nothing to rerun: the tag IS the source
        if not ok:
            return tag, "no complete storm", 0.0             # §7.15 needs a completed storm to reuse
        env["PF_STORM_FROM"] = src_dir
    pq = procs.lower().split("x"); env["PF_P"], env["PF_Q"] = pq[0], pq[1]
    env["PARFLOW_DIR"] = PARFLOW_DIR; env["OMP_NUM_THREADS"] = "1"
    if os.path.exists(summary):
        state = summary_state(summary, env, substeps)
        if state == "done":
            return tag, "skip (done)", 0.0
        if state == "mismatch":
            return tag, "REFUSED (other config)", 0.0        # never overwrite another realization's evidence
    refs = storm_referenced_by(tag)
    if refs:
        return tag, f"REFUSED (storm reused by {len(refs)})", 0.0
    if os.path.exists(summary):
        print(f"  stalled attempt archived: {archive_attempt(tag)}", flush=True)
    clean_run_dir(tag)
    t0 = time.time()
    with open(os.path.join(RUN_DIR, "logs", f"{tag}.log"), "w") as log:
        log.write(f"nproc={os.cpu_count()}  " + " ".join(f"{k}={v}" for k, v in env.items() if k.startswith("PF_")) + "\n")
        log.flush()
        rc = subprocess.call([sys.executable, DECK], cwd=RUN_DIR, env=env, stdout=log, stderr=subprocess.STDOUT)
        sec = time.time() - t0
        log.write(f"\nWALLCLOCK_SECONDS={sec:.1f} rc={rc}\n")
    return tag, ("ok" if rc == 0 and os.path.exists(summary) else f"FAILED rc={rc}"), sec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["stage1", "stage2", "B", "report", "list"])
    ap.add_argument("--jobs", type=int, default=2)
    ap.add_argument("--precond", default="PFMG")
    ap.add_argument("--substeps", type=int, default=5)
    ap.add_argument("--eta", default="EtaConstant", help="KINSOL forcing (EtaConstant | Walker1 | Walker2); tagged")
    ap.add_argument("--rec-precond", default="", help="preconditioner for the recession phase only (two-lever realization; tagged _rec<pc>)")
    ap.add_argument("--tol", default="1e-6", help="Solver.Nonlinear.ResidualTol (1e-5 = the B' record's rung; tagged _tol<v>)")
    ap.add_argument("--procs", default="1x1", help="MPI process topology PxQ (untagged; pftools launches mpiexec)")
    ap.add_argument("--only", default="", help="comma list of cell:rung[:dx], e.g. loam_ref:A3 or sand_int:A3:0.25")
    ap.add_argument("--rec-substeps", type=int, default=0, help="substeps for the recession phase only (tagged _recss<n>; §7.15)")
    ap.add_argument("--rec-tol", default="", help="ResidualTol for the recession phase only (tagged _rectol<v>; §7.15)")
    ap.add_argument("--maxfail", type=int, default=3, help="Solver.MaxConvergenceFailures per step (default 3; tagged _mf<n>; §7.16)")
    ap.add_argument("--rec-maxfail", type=int, default=0, help="the same for the recession only (tagged _recmf<n>; §7.16)")
    ap.add_argument("--storm-from", action="store_true",
                    help="rerun only the recession, reusing the completed storm of the same realization without recession levers (§7.15)")
    ap.add_argument("--runtime", action="store_true", help="report: add the runtime table")
    args = ap.parse_args()
    if args.stage == "report":
        subprocess.call([sys.executable, os.path.join(HERE, "g0_report.py"), "--root", os.path.join(RUN_DIR, "summaries"),
                         "--logs", os.path.join(RUN_DIR, "logs")] + (["--runtime"] if args.runtime else []))
        return
    runs = STAGES.get(args.stage, [])
    if args.only:
        keep = {tuple(x.split(":")[:2]) for x in args.only.split(",")}
        runs = [r for r in runs if (r[0], r[1]) in keep]
        # allow rungs outside the stage list (the A4 extension, the §7.18 probe): cell:rung[:dx]
        have = {(r[0], r[1], r[2]) for r in runs}
        for c, r, *dxs in (x.split(":") for x in args.only.split(",")):
            dx = float(dxs[0]) if dxs else 1.0
            if (c, r, dx) not in have and c in g0.CELLS and r in gp.G0_RUNGS:
                runs = [x for x in runs if (x[0], x[1]) != (c, r)] + [(c, r, dx)]
    if args.stage == "list":
        for st, rr in STAGES.items():
            for c, r, dx in rr:
                print(f"{st:>6s} {g0.tag_for(c, r, dx)}")
        return
    os.makedirs(os.path.join(RUN_DIR, "summaries"), exist_ok=True)
    os.makedirs(os.path.join(RUN_DIR, "logs"), exist_ok=True)
    for f in (DECK,) + DEPS:
        shutil.copy(os.path.join(HERE, f), RUN_DIR)
    print(f"G0 {args.stage}: {len(runs)} runs, {args.jobs} jobs, precond {args.precond}, substeps {args.substeps}, "
          f"cores {os.cpu_count()}, dir {RUN_DIR}"
          + (f"; RECESSION ONLY from the completed storm (rec levers: precond {args.rec_precond or '-'}, "
             f"substeps {args.rec_substeps or '-'}, tol {args.rec_tol or '-'}, maxfail {args.rec_maxfail or '-'})" if args.storm_from else "")
          + (f"; maxfail {args.maxfail}" if args.maxfail != 3 else ""), flush=True)
    with cf.ThreadPoolExecutor(max_workers=args.jobs) as ex:
        futs = [ex.submit(_run, c, r, dx, args.precond, args.substeps, args.eta, args.rec_precond, args.tol, args.procs,
                          args.rec_substeps, args.rec_tol, args.storm_from, args.maxfail, args.rec_maxfail) for c, r, dx in runs]
        for fut in cf.as_completed(futs):
            tag, status, sec = fut.result()
            print(f"  [{status:>28s}] {tag:<60s} {sec/60:7.1f} min  {time.strftime('%H:%M:%S')}", flush=True)


if __name__ == "__main__":
    main()
