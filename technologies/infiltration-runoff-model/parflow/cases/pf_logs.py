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


def kinsol_returns(kinsol_log_path):
    """Every `KINSol return value <n>` in order ([] if there is no log). Read the numeric code, not the
    `---KINSOL_*` label: return code 7 is logged without a label in this build (Codex G0-S2-04)."""
    if not os.path.exists(kinsol_log_path):
        return []
    return [int(m) for m in re.findall(r"KINSol return value\s+(-?\d+)", open(kinsol_log_path, errors="ignore").read())]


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
