#!/usr/bin/env python3
"""Regenerate the reference summary set LOCALLY (native ParFlow on this Mac; plan rev. 3 W0 restated
2026-09-23: no WSL box). For every run in extract_reference_series.RUNS the deck environment is
recovered from its tag (the inverse of run_feature_sweep.tag_for), the deck is run in a local run
directory with the native parflow binary, completed summaries are skipped (resumable), and the series
are extracted at the end.

    python run_reference_set.py --list                 # show every run + env (dry)
    python run_reference_set.py --run [--jobs 3] [--only fo7,fo9]
    python run_reference_set.py --extract              # -> validation/sanity/reference_series/

Solver lever: PF_SUBSTEPS=20 for EVERY run (the registered answer-invariant lever the records used
where ss5 stalled; fo6 ss20 vs ss5 = 0.13 %). Preconditioner per tag (_pcSMG where the record needed it).
"""
import argparse
import concurrent.futures as cf
import os
import re
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import extract_reference_series as ers          # noqa: E402
import run_feature_sweep as rs                   # noqa: E402

RUN_DIR = os.path.expanduser(os.environ.get("PF_LOCAL_RUN_DIR", "~/parflow-runs/trench_v1"))
PARFLOW_DIR = os.path.expanduser(os.environ.get("PARFLOW_DIR", "~/parflow/install"))
DECK = "feature_trench_tiltedv.py"
DECK_DEPS = ("pad_geometry.py", "pf_logs.py")
OUT_SERIES = os.path.normpath(os.path.join(HERE, "..", "..", "validation", "sanity", "reference_series"))


def env_from_tag(tag):
    """Invert the deck's tag into the environment that reproduces it (checked against tag_for)."""
    m = re.match(r"^(?P<soil>clay|loam|sand)_(?P<rest>.+)_g(?P<nx>\d+)x(?P<ny>\d+)x(?P<nz>\d+)$", tag)
    if not m:
        raise ValueError(f"unparsable tag {tag!r}")
    env = {"PF_SCENARIOS": m["soil"], "PF_NX": m["nx"], "PF_NY": m["ny"], "PF_NZ": m["nz"]}
    rest = m["rest"]
    if rest.startswith("base"):
        env["PF_FEATURE"] = "0"
        rest = rest[len("base"):]
    else:
        mm = re.match(r"^feat_w(?P<w>[0-9.]+)", rest)
        env["PF_FEATURE"] = "1"
        env["PF_TRENCH_W"] = mm["w"]
        rest = rest[mm.end():]
    simple = [("_sb", "PF_TRENCH_SETBACK"), ("_ks", "PF_FEAT_KS"), ("_td", "PF_TRENCH_DEPTH"), ("_well", "PF_WELL_W"),
              ("_pl", "PF_PAD_LEN"), ("_bs", "PF_BERM_SY"), ("_ps", "PF_PAD_SY"), ("_sy", "PF_SLOPE_Y"),
              ("_toe", "PF_TOE_DROP"), ("_tr", "PF_TOE_ROWS"), ("_ic", "PF_IC_PSI"), ("_sd", "PF_STORM_DUR"),
              ("_rr", "PF_RAIN_RATE"), ("_tol", "PF_TOL"), ("_zg", "PF_ZGROWTH"), ("_pc", "PF_PRECOND"),
              ("_eta", "PF_ETA"), ("_h", "PF_DOMAIN_H"), ("_bas", "PF_BASAL_KS"), ("_ro", "PF_RUNON")]
    flags = [("_nogw", {"PF_NOGW": "1"}), ("_pad", {"PF_OUTLET_PAD": "1"}), ("_gapr", {"PF_GAP_SIDE": "right"}),
             ("_foc", {"PF_FREE_OUTLET": "1", "PF_FO_CLOSED": "1"}), ("_fo", {"PF_FREE_OUTLET": "1"}),
             ("_2storm", {"PF_TWO_STORM": "1"})]
    while rest:
        hit = False
        for tok, upd in flags:
            if rest.startswith(tok) and not re.match(r"^[0-9.]", rest[len(tok):len(tok) + 1] or "x"):
                env.update(upd); rest = rest[len(tok):]; hit = True; break
        if hit:
            continue
        # longest-prefix match among value tokens (e.g. _tr vs _tol, _pc vs _pl)
        best = None
        for tok, key in simple:
            if rest.startswith(tok):
                mm = re.match(r"^" + re.escape(tok) + r"(?P<v>-?[0-9.]+(?:e-?\d+)?|[A-Za-z0-9]+)", rest)
                if mm and (best is None or len(tok) > len(best[0])):
                    best = (tok, key, mm)
        if best is None:
            raise ValueError(f"cannot parse {rest!r} in {tag!r}")
        tok, key, mm = best
        env[key] = mm["v"]
        rest = rest[mm.end():]
    if env.get("PF_OUTLET_PAD") == "1":
        env.setdefault("PF_STORM_DUR", "0.30")
    grid = (int(env["PF_NX"]), int(env["PF_NY"]), int(env["PF_NZ"]))
    back = rs.tag_for(env, grid)
    if back != tag:
        raise ValueError(f"tag inversion mismatch: {tag} -> env -> {back}")
    return env


def plan():
    rows = []
    for key, (fn, fam, _b) in ers.RUNS.items():
        tag = fn[len("trench_"):-len(".npz")]
        rows.append((key, tag, env_from_tag(tag)))
    return rows


def _run_one(key, tag, env, log_dir):
    summary = os.path.join(RUN_DIR, "summaries", f"trench_{tag}.npz")
    if os.path.exists(summary):
        return key, "skip (done)", 0.0
    stale = os.path.join(RUN_DIR, "runs", tag)
    if os.path.isdir(stale):
        shutil.rmtree(stale)                    # review W0-7/G0-2: never rerun in a used directory
    full = dict(os.environ)
    full.update(env)
    full["PARFLOW_DIR"] = PARFLOW_DIR
    full.setdefault("PF_SUBSTEPS", "20")
    full["OMP_NUM_THREADS"] = "1"
    t0 = time.time()
    with open(os.path.join(log_dir, f"{key}.log"), "w") as log:
        log.write(" ".join(f"{k}={v}" for k, v in env.items()) + "\n")
        log.flush()
        rc = subprocess.call([sys.executable, DECK], cwd=RUN_DIR, env=full, stdout=log, stderr=subprocess.STDOUT)
    ok = rc == 0 and os.path.exists(summary)
    return key, ("ok" if ok else f"FAILED rc={rc}"), time.time() - t0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--run", action="store_true")
    ap.add_argument("--extract", action="store_true")
    ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--only", default="")
    args = ap.parse_args()
    rows = plan()
    if args.only:
        keep = set(args.only.split(","))
        rows = [r for r in rows if r[0] in keep]
    if args.list or not (args.run or args.extract):
        for key, tag, env in rows:
            print(f"{key:>22s}  {tag}\n{'':>24s}{' '.join(f'{k}={v}' for k, v in env.items())}")
        print(f"\n{len(rows)} runs; run dir {RUN_DIR}; parflow {PARFLOW_DIR}")
    if args.run:
        os.makedirs(os.path.join(RUN_DIR, "summaries"), exist_ok=True)
        log_dir = os.path.join(RUN_DIR, "logs"); os.makedirs(log_dir, exist_ok=True)
        for f in (DECK,) + DECK_DEPS:
            shutil.copy(os.path.join(HERE, f), RUN_DIR)
        print(f"running {len(rows)} decks with {args.jobs} jobs in {RUN_DIR}", flush=True)
        with cf.ThreadPoolExecutor(max_workers=args.jobs) as ex:
            futs = [ex.submit(_run_one, key, tag, env, log_dir) for key, tag, env in rows]
            for fut in cf.as_completed(futs):
                key, status, sec = fut.result()
                print(f"  [{status:>14s}] {key:>22s}  {sec/60:6.1f} min  {time.strftime('%H:%M:%S')}", flush=True)
    if args.extract:
        cmd = [sys.executable, os.path.join(HERE, "extract_reference_series.py"),
               "--root", os.path.join(RUN_DIR, "summaries"), "--out", OUT_SERIES]
        print(" ".join(cmd), flush=True)
        subprocess.call(cmd)


if __name__ == "__main__":
    main()
