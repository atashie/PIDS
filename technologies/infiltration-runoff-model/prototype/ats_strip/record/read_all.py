#!/usr/bin/env python3
"""The 14 full-mode readings of registration c671c95 §4, each into a new file, by the registered reader itself. It reads
nothing before every launched run has ended (done.json), or on a tree that is not clean, or over an older output.
If the reader stops with an error, the error text goes into NAME.error.txt (§5: that run fails its gates).

  read_all.py OUTDIR [--missing CODE ...]     CODE (L1 ... C2): a run with a recorded disposition and no output"""
import argparse
import os
import subprocess
import sys

REPO = "/Users/arik/github/PIDS"
READER = REPO + "/technologies/infiltration-runoff-model/prototype/ats_strip/read_case.py"
WORK = os.path.expanduser("~/parflow-runs/ats_strip")
TOOL = os.path.expanduser("~/parflow-runs/unit2d_strip_tool")
RUNS = dict(L1="L1_loam_F1_N9_S0.1", L2="L2_loam_F1_N9_S0.1_control", L3="L3_loam_F0_N9_S0.1",
            L4="L4_loam_F0_N9_S0.1_control", L5="L5_loam_F0_N9_S0.1_tol7", L6="L6_loam_F0_N9_S0.1_tol7_control",
            L7="L7_loam_F1_N9_S0.1_am", L8="L8_loam_F1_N9_S0.1_am_control", C1="C1_clay_F1_N9_S0.1",
            C2="C2_clay_F1_N9_S0.1_control")
COMPARATORS = dict(SS2=TOOL + "/verify/a/SS2_strip_loam_long_F2_S0.1", D1=TOOL + "/D1_loam_F2_N9_S0.1_control",
                   SS5=TOOL + "/verify/a/SS5_strip_clay_long_F1_S0.1", D2=TOOL + "/D2_clay_F1_N9_S0.1_control",
                   A1=TOOL + "/A1_loam_F1_N9_S0.1", ctlF1=WORK + "/inhouse_loam_F1_N9_S0.1_control")
READS = [("L1", "SS2"), ("L2", "D1"), ("L3", "SS2"), ("L4", "D1"), ("L5", "SS2"), ("L6", "D1"), ("L7", "SS2"),
         ("L8", "D1"), ("C1", "SS5"), ("C2", "D2"), ("L1", "A1"), ("L7", "A1"), ("L2", "ctlF1"), ("L8", "ctlF1")]


def out_name(code, comp):
    return f"{RUNS[code]}.vs_{comp}.json"


def error_name(code, comp):
    return f"{RUNS[code]}.vs_{comp}.error.txt"


def run(runs_dir, out_dir, missing=(), check_tree=True):
    """Returns the error files written."""
    unknown = [c for c in missing if c not in RUNS]
    if unknown:
        raise SystemExit(f"no such run: {', '.join(unknown)}")
    unended = [c for c, n in RUNS.items() if c not in missing and not os.path.exists(os.path.join(runs_dir, n, "done.json"))]
    if unended:
        raise SystemExit(f"not ended (no done.json): {', '.join(unended)}. Nothing was read.")
    if check_tree:
        dirty = subprocess.run(["git", "-C", REPO, "status", "--porcelain"], capture_output=True, text=True, check=True)
        if dirty.stdout.strip():
            raise SystemExit(f"the tree is not clean. Nothing was read.\n{dirty.stdout}")
    reads = [(c, k) for c, k in READS if c not in missing]
    there = [p for c, k in reads for p in (out_name(c, k), error_name(c, k))
             if os.path.exists(os.path.join(out_dir, p))]
    if there:
        raise SystemExit(f"{out_dir} has output already: {', '.join(there)}. Nothing was read.")
    os.makedirs(out_dir, exist_ok=True)
    errors = []
    for c, k in reads:
        r = subprocess.run([sys.executable, READER, os.path.join(runs_dir, RUNS[c]), os.path.join(out_dir, out_name(c, k)),
                            "--comparator", COMPARATORS[k]], capture_output=True, text=True,
                           env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
        if r.returncode:
            path = os.path.join(out_dir, error_name(c, k))
            with open(path, "x") as f:
                f.write(r.stderr or f"exit {r.returncode}")
            errors.append(path)
            print(f"READER ERROR: {path}")
        else:
            print(r.stdout.strip())
    return errors


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out")
    ap.add_argument("--missing", nargs="*", default=[])
    a = ap.parse_args(argv)
    if run(WORK, a.out, tuple(a.missing)):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
