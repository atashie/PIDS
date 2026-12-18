"""ParFlow `.out.log` / `.out.kinsol.log` readers (pure Python; shared by the deck, the drivers and the W3 toys).

The step table in a run's `<name>.out.log` lists every step ParFlow LOGGED, accepted or not: the Richards
driver retries a failed step with dt halved while the step's failure count stays below
`Solver.MaxConvergenceFailures`, and when that budget is exhausted it still logs one row for the attempt
before shutting down (solver_richards.c: the do/while failure loop, then "Log this step"). So the last
row proves how far the run ATTEMPTED; whether the final solve was accepted is in the KINSOL log
(`KINSol return value`: 1 = KINSOL_SUCCESS, 2 = KINSOL_INITIAL_GUESS_OK; kinsol_nonlin_solver.c maps
both to 0). Codex review G0-S2-05 (2026-09-25): the 0.25 m loam A2 recession had one table row and
return codes 8, 8, 4 -- zero accepted steps. The dump files in a directory prove nothing (a rerun in
the same directory inherits stale dumps).
"""
import os
import re
from collections import Counter

KINSOL_OK = (1, 2)


def step_table(log_path):
    """(times, dts) of the logged steps, in order; empty lists if the table is missing."""
    times, dts, in_table = [], [], False
    if not os.path.exists(log_path):
        return times, dts
    for line in open(log_path):
        if line.startswith("Sequence #"):
            in_table = True
            continue
        if in_table:
            parts = line.split()
            if len(parts) >= 3 and parts[0].isdigit():
                times.append(float(parts[1])); dts.append(float(parts[2]))
            elif times:
                break
    return times, dts


def dump_time(log_path, index=1):
    """The simulated time at which ParFlow wrote dump `index` (the `Dumpfile #` column of the step table), or None.
    ParFlow's Richards driver writes a dump when the step's time is within its own tolerance of the dump time and may
    then take one more (tiny) step to the stop time: W4b-1d R-D chunk 192 dumped at 5.892850e-4 of a 5.9e-4 chunk and
    stepped 7.15e-7 afterwards, so every dumped field was 0.12 % of the chunk early (prereg §7 deviation 8)."""
    if not os.path.exists(log_path):
        return None
    in_table = False
    for line in open(log_path):
        if line.startswith("Sequence #"):
            in_table = True
            continue
        if in_table:
            parts = line.split()
            if len(parts) >= 6 and parts[0].isdigit() and parts[4].isdigit():
                if int(parts[4]) == index:
                    return float(parts[1])
            elif len(parts) < 3 and in_table and parts == []:
                continue
            elif not (parts and parts[0].isdigit()) and line.strip() and not line.startswith("-"):
                break
    return None


def dump_at(log_path, duration, index=1, tol=1e-9):
    """True when dump `index` was written AT `duration` (within `tol` days); False when it was written earlier (the
    near miss above) or is missing from the table."""
    t = dump_time(log_path, index)
    return t is not None and abs(t - duration) <= tol


def reached(log_path):
    """Last simulated time the run ATTEMPTED (0.0 if no table). See `accepted` for the accepted time."""
    t, _ = step_table(log_path)
    return t[-1] if t else 0.0


def last_dt(log_path, default=None):
    """Last logged time step (for TimeStep.InitialStep carry-over across a restart)."""
    _, d = step_table(log_path)
    if not d:
        if default is None:
            raise RuntimeError(f"no step table in {log_path}")
        return default
    return d[-1]


def own_dumps(paths, stamp_path):
    """Filter dump-file paths to those written no earlier than the run's own database file
    (rejects stale dumps left by an earlier attempt in the same directory)."""
    if not os.path.exists(stamp_path):
        return list(paths)
    t0 = os.path.getmtime(stamp_path) - 1.0            # 1 s slack for filesystem timestamp granularity
    return [p for p in paths if os.path.getmtime(p) >= t0]


# ---- KINSOL log: the nonlinear solver's own verdict on every attempt -------------------------------

def kinsol_log_for(log_path):
    """`<name>.out.kinsol.log` beside `<name>.out.log`."""
    return re.sub(r"\.out\.log$", ".out.kinsol.log", log_path)


KINSOL_INITIAL_GUESS_OK = 2      # kinsol.h: KINSOL_SUCCESS = 1, KINSOL_INITIAL_GUESS_OK = 2


def kinsol_returns(kinsol_log_path):
    """Every solve's return code in order ([] if there is no log): the numeric `KINSol return value <n>` (not the
    `---KINSOL_*` label: return code 7 is logged without a label in this build, Codex G0-S2-04), and, for a
    `KINSOL starting step` block that has NO return line and a final-stats table with zero nonlinear
    iterations, the code 2 = KINSOL_INITIAL_GUESS_OK: the bundled KINSOL (kinsol.c, `KINSolInit` ->
    `KINInitialStop`) returns before its main loop -- and before the return-value print -- when the old
    pressure already satisfies the step's equations to 0.01 x fnormtol, and ParFlow's wrapper accepts the
    step (kinsol_nonlin_solver.c: `ret == KINSOL_SUCCESS || ret == KINSOL_INITIAL_GUESS_OK`). A steady
    state (W4b 2026-09-28: the fully saturated reference boxes from t ~ 0.1 d) is such a step on every
    substep; reading the silence as 'no proof' declared false stalls on every ladder rung."""
    if not os.path.exists(kinsol_log_path):
        return []
    text = open(kinsol_log_path, errors="ignore").read()
    codes = []
    blocks = re.split(r"KINSOL starting step for time", text)
    if len(blocks) == 1:                                  # no step headers (older / synthetic logs): the return lines only
        return [int(m) for m in re.findall(r"KINSol return value\s+(-?\d+)", text)]
    for blk in blocks[1:]:
        m = re.search(r"KINSol return value\s+(-?\d+)", blk)
        if m:
            codes.append(int(m.group(1)))
            continue
        its = re.search(r"Nonlin\. Its\.:\s+(\d+)", blk)
        if its and int(its.group(1)) == 0:
            codes.append(KINSOL_INITIAL_GUESS_OK)
    return codes


def kinsol_summary(kinsol_log_path):
    """{'n', 'failed', 'longest_failed', 'codes', 'last'} over the log's solves; longest_failed is the
    longest run of consecutive non-success returns (ParFlow aborts a step at Solver.MaxConvergenceFailures
    of them, so a completed phase with longest_failed < the budget never used the spare budget)."""
    codes = kinsol_returns(kinsol_log_path)
    longest = cur = 0
    for c in codes:
        cur = 0 if c in KINSOL_OK else cur + 1
        longest = max(longest, cur)
    return {"n": len(codes), "failed": sum(c not in KINSOL_OK for c in codes), "longest_failed": longest,
            "codes": dict(Counter(c for c in codes if c not in KINSOL_OK)), "last": codes[-1] if codes else None}


def kinsol_steps(kinsol_log_path):
    """W4b-1d-tol M19 (prereg 2026-10-01 §2.1): one record per `KINSOL starting step` block -- the step's time, its
    Newton iterations (`nni`), the printed initial and final residual norms (the L2 norm `fnorm`, NOT the max norm the
    stop test uses), the return code (as `kinsol_returns` reads it: 2 for an INITIAL_GUESS_OK block without a return
    line) and the `fnormtol used`. [] without a log."""
    if not os.path.exists(kinsol_log_path):
        return []
    text = open(kinsol_log_path, errors="ignore").read()
    out = []
    for blk in re.split(r"KINSOL starting step for time", text)[1:]:
        rec = dict(t=float(blk.split(None, 1)[0]), nni=0, fnorm0=None, fnorm=None, ret=None, fnormtol=None)
        m = re.search(r"fnormtol\s+used:\s+([0-9.eE+-]+)", blk)
        if m:
            rec["fnormtol"] = float(m.group(1))
        m = re.search(r"KINSolInit nni=\s*\d+\s+fnorm=\s*([0-9.eE+-]+)", blk)
        if m:
            rec["fnorm0"] = float(m.group(1))
        for m in re.finditer(r"KINSol nni=\s*(\d+)\s+fnorm=\s*([0-9.eE+-]+)", blk):
            rec["nni"], rec["fnorm"] = int(m.group(1)), float(m.group(2))
        m = re.search(r"KINSol return value\s+(-?\d+)", blk)
        if m:
            rec["ret"] = int(m.group(1))
        else:
            its = re.search(r"Nonlin\. Its\.:\s+(\d+)", blk)
            if its and int(its.group(1)) == 0:
                rec["ret"] = KINSOL_INITIAL_GUESS_OK
        if rec["ret"] is not None:
            out.append(rec)
    return out


def kinsol_native(kinsol_log_path):
    """The run's native summary over `kinsol_steps`: steps, Newton total / max, step-tolerance stops (return 3),
    failures (returns other than 1 and 2), the fnormtol values seen, the per-step lists. None without a log."""
    st = kinsol_steps(kinsol_log_path)
    if not st:
        return None
    return dict(steps=len(st), nni_total=int(sum(s["nni"] for s in st)), nni_max=int(max(s["nni"] for s in st)),
                step_tol_stops=int(sum(1 for s in st if s["ret"] == 3)), failures=int(sum(1 for s in st if s["ret"] not in KINSOL_OK)),
                fnormtol=sorted({s["fnormtol"] for s in st if s["fnormtol"] is not None}),
                t=[s["t"] for s in st], nni=[s["nni"] for s in st], ret=[s["ret"] for s in st],
                fnorm0=[s["fnorm0"] for s in st], fnorm=[s["fnorm"] for s in st])


def read_pfidb(path):
    """A ParFlow .pfidb as {key: value-string}: the file is a count, then (key length, key, value length, value)."""
    lines = open(path).read().split("\n")
    n = int(lines[0].strip())
    out, i = {}, 1
    for _ in range(n):
        out[lines[i + 1]] = lines[i + 3]
        i += 4
    return out


def last_solve_ok(kinsol_log_path):
    """True/False from the final KINSol return; None when there is no KINSOL log to judge from."""
    codes = kinsol_returns(kinsol_log_path)
    return None if not codes else (codes[-1] in KINSOL_OK)


def accepted(log_path, kinsol_log_path=None):
    """Last simulated time the run ACCEPTED: `reached` minus the final table row when the final nonlinear
    solve failed (that row is the attempt that exhausted the failure budget)."""
    t, _ = step_table(log_path)
    if not t:
        return 0.0
    if last_solve_ok(kinsol_log_path or kinsol_log_for(log_path)) is False:
        return t[-2] if len(t) > 1 else 0.0
    return t[-1]


def phase_complete(log_path, duration, kinsol_log_path=None):
    """True when the run's own step table reached the phase's full duration AND its final nonlinear solve
    succeeded. A run without a KINSOL log cannot prove the final solve and is NOT complete."""
    if reached(log_path) < duration - 1e-9:
        return False
    return last_solve_ok(kinsol_log_path or kinsol_log_for(log_path)) is True


# ---- realization identity ---------------------------------------------------------------------------

_REC_LEVER = re.compile(r"_recss\d+|_rectol[0-9.e+-]+|_recmf\d+|_rec[A-Z][A-Za-z]*")
_UNTAGGED_IDENTITY = ("PF_P", "PF_Q", "PF_G0_RUN_DIR", "PF_TAG_SUBSTEPS")   # topology, paths, naming: not the realization


def strip_rec_levers(tag):
    """The tag with every recession-only lever suffix removed (`_rec<PC>`, `_recss<n>`, `_rectol<v>`,
    `_recmf<n>`): the realization whose COMPLETED storm a recession-only rerun may reuse (deck
    `PF_STORM_FROM`; G0 prereg §7.15). Same construction, same storm, a different recession lever, all tagged."""
    return _REC_LEVER.sub("", tag)


def config_string(env):
    """Every `PF_*` setting that defines a realization, sorted, one line -- saved in the summary by the
    deck and compared by a driver before it treats an existing summary as this configuration's result
    (Codex G0-S2-03: a summary's existence is not completion, and storm substeps were untagged).
    Process topology, run-dir paths and the naming flag are excluded (answer-invariant, not the physics);
    `PF_STORM_FROM` is reduced to the source tag."""
    items = []
    for k in sorted(env):
        if not k.startswith("PF_") or k in _UNTAGGED_IDENTITY:
            continue
        v = str(env[k]).strip()
        if k == "PF_STORM_FROM":
            v = os.path.basename(os.path.normpath(v))
        items.append(f"{k}={v}")
    return " ".join(items)


# The path by which bundled KINSOL (pfsimulator/kinsol, SUNDIALS off) returns each code, read from the executed code, not
# from the label it prints (single-unit mesh and stall registration §1 fact 3, §9). KINStop (kinsol.c 1507-1580): 1 when
# the max norm of the scaled residual is <= fnormtol; 3 when the global strategy (line search) failed with the
# preconditioner current; 2 when the scaled step is <= scsteptol with the preconditioner current; 4 when nni >= mxiter;
# 5 after five consecutive steps of the maximum length. KINSol also returns 2 before its loop when the initial guess
# already meets 0.01 fnormtol (kinsol.c 731; no return line is printed then). The main loop (kinsol.c 787-852): 7 after
# more than 10 beta-condition failures; 9 when the preconditioner setup fails and 8 when the linear solve fails
# (KINLinSolDrv, kinsol.c 1425-1462; kinspgmr.c 405-415: SPGMR neither converged nor reduced the residual, or a recoverable
# preconditioner-solve failure with the preconditioner current); 10 for an unrecoverable preconditioner-solve failure.
# A linear solve that only reduced the residual is accepted, and counted in `Lin. Conv. Fails`. 6 is labelled but never
# returned by this build. ParFlow accepts 1 and 2 (kinsol_nonlin_solver.c 442).
RETURN_PATH = {1: "converged", 2: "step stagnation (accepted by ParFlow)", 3: "global strategy failed", 4: "iteration limit",
               5: "five maximum steps", 7: "beta-condition failures", 8: "Krylov failure", 9: "preconditioner setup failed",
               10: "preconditioner solve failed"}


def kinsol_solves(kinsol_log_path):
    """One record per `KINSOL starting step` block that returned: the step time, the return code and its path (RETURN_PATH),
    the printed label, the Newton and linear iterations, the linear convergence failures, beta-condition failures and
    backtracks of that solve, the last L2 norm `fnorm`, and the max norm KINSOL tests (`scaled f norm (for stopping)`,
    printed at NormalVerbosity only): its last and smallest value in the solve, None if not printed."""
    if not os.path.exists(kinsol_log_path):
        return []
    text = open(kinsol_log_path, errors="ignore").read()
    out = []
    for blk in re.split(r"KINSOL starting step for time", text)[1:]:
        m = re.search(r"KINSol return value\s+(-?\d+)", blk)
        its = re.search(r"Nonlin\. Its\.:\s+(\d+)", blk)
        if m:
            ret, path = int(m.group(1)), RETURN_PATH.get(int(m.group(1)), "other")
        elif its and int(its.group(1)) == 0:                      # the pre-loop return (kinsol.c 731)
            ret, path = KINSOL_INITIAL_GUESS_OK, "initial guess (accepted by ParFlow)"
        else:
            continue
        lab = re.search(r"---(KINSOL_\w+)", blk)
        fm = [float(v) for v in re.findall(r"(?<!KINInitialStop:)scaled f norm \(for stopping\):\s+([0-9.eE+-]+)", blk)]
        fl = re.findall(r"KINSol nni=\s*\d+\s+fnorm=\s*([0-9.eE+-]+)", blk)

        def stat(name):
            s = re.search(name + r":\s+(\d+)\s+\d+", blk)
            return int(s.group(1)) if s else None
        out.append(dict(t=float(blk.split(None, 1)[0]), ret=ret, path=path,
                        label=lab.group(1) if lab else None, nni=stat(r"Nonlin\. Its\."), lin_its=stat(r"Lin\. Its\."),
                        lin_conv_fails=stat(r"Lin\. Conv\. Fails"), beta_fails=stat(r"Beta Cond\. Fails"),
                        backtracks=stat("Backtracks"), fnorm_last=float(fl[-1]) if fl else None,
                        fmax_last=fm[-1] if fm else None, fmax_min=min(fm) if fm else None))
    return out
