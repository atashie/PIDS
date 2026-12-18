"""The reading rule for the trial (registration 5df0baf §4): the record's rule (parflow/cases/unitmesh_marks.py, read and
not changed) with one addition: differences between levels that are all under 1 % of the mark count as equal, and the
"not growing" condition is then met. Also the working mesh's "qualifies" (§2.4)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "parflow", "cases"))
import unitmesh_marks as mm  # noqa: E402

mark_L, MARK_HEAD, MARK_TIME, estimate, num_floor, first_time = mm.mark_L, mm.MARK_HEAD, mm.MARK_TIME, mm.estimate, mm.num_floor, mm.first_time


def _diffs_from(levels, i):
    done = [v for v in levels[i:] if v is not None]
    return [abs(done[n] - done[n + 1]) for n in range(len(done) - 1)]


def settled(levels, mark):
    """mm.settled with the addition: from a level L whose finer differences are all under 1 % of the mark, 'not growing'
    holds."""
    done = [(i, v) for i, v in enumerate(levels) if v is not None]
    for j, (i, v) in enumerate(done):
        finer = done[j + 1:]
        if len(finer) < 2:
            return None
        if any(abs(v - w) > mark for _k, w in finer):
            continue
        d = _diffs_from(levels, i)
        if all(x < 0.01 * mark for x in d) or all(d[n + 1] <= d[n] for n in range(len(d) - 1)):
            return i
    return None


def addition_applies(levels, mark):
    """True when the addition can change mm.settled's answer for this series."""
    return settled(levels, mark) != mm.settled(levels, mark)


def statement(levels, mark, floor):
    """As mm.statement, with this module's settled()."""
    if floor is not None and floor > 0.25 * mark:
        return dict(reading="step- or tolerance-dependent", level=None, floor=floor, mark=mark)
    s = settled(levels, mark)
    if s is not None:
        return dict(reading="settled", level=s, floor=floor, mark=mark)
    e = estimate(levels, mark)
    if e["inside_from"] is not None:
        return dict(reading="inside the mark by estimate" + (" (provisional)" if e["provisional"] else ""),
                    level=e["inside_from"], floor=floor, mark=mark, estimate=e)
    return dict(reading="not established", level=None, floor=floor, mark=mark, estimate=e)


def qualifies_from(levels, mark, floor=None):
    """The coarsest level that qualifies (§2.4): settled there or coarser, or inside the mark by estimate there or coarser.
    So every level from the returned one on qualifies; None if no level does."""
    st = statement(levels, mark, floor)
    return st["level"] if st["reading"].startswith(("settled", "inside")) else None
