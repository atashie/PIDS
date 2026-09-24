"""ParFlow `.out.log` readers (pure Python; shared by the deck, the drivers and the W3 toys).

The step table in a run's `<name>.out.log` lists every accepted step as
`Sequence #  Time  \\Delta t  Dumpfile #  Recompute?`. Its last row is the run's own proof of how far
it got -- the dump files in a directory are not (a rerun in the same directory inherits stale dumps).
"""
import os
import re


def step_table(log_path):
    """(times, dts) of the accepted steps, in order; empty lists if the table is missing."""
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
    """Last simulated time the run reached (0.0 if no table)."""
    t, _ = step_table(log_path)
    return t[-1] if t else 0.0


def last_dt(log_path, default=None):
    """Last accepted time step (for TimeStep.InitialStep carry-over across a restart)."""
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


_REC_LEVER = re.compile(r"_recss\d+|_rectol[0-9.e+-]+|_recmf\d+|_rec[A-Z][A-Za-z]*")


def strip_rec_levers(tag):
    """The tag with every recession-only lever suffix removed (`_rec<PC>`, `_recss<n>`, `_rectol<v>`):
    the realization whose COMPLETED storm a recession-only rerun may reuse (deck `PF_STORM_FROM`;
    G0 prereg §7.15). Same construction, same storm, a different recession lever, all tagged."""
    return _REC_LEVER.sub("", tag)


def phase_complete(log_path, duration):
    """True when the run's own step table reached the phase's full duration."""
    return reached(log_path) >= duration - 1e-9
