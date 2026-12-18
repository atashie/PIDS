#!/usr/bin/env python3
"""Part M's reading rules (registration 4d34358 §4, §9.10): the mark, the numerical floor, "settled", the estimate from two
triples of levels, and the statement per quantity. Levels are passed coarse to fine as values (None for a level that did
not complete); for the diagonal, index 0, 1, 2, 3 = (1, 1), (2, 2), (4, 4), (8, 8)."""
import math

MARK_HEAD, MARK_TIME = 0.005, 0.005


def mark_L(v_finest):
    """2 % of the value on the finest completed level, or 0.5 L/m, whichever is larger."""
    return max(0.02 * abs(v_finest), 0.5)


def num_floor(q, q_dt, q_tol):
    """The larger of the changes at half step and at tolerance 1e-9 on (4, 4); None if neither ran."""
    d = [abs(x - q) for x in (q_dt, q_tol) if x is not None]
    return max(d) if d else None


def settled(levels, mark):
    """The coarsest level L whose difference from every finer completed level is inside the mark, with at least two finer
    completed levels, and whose consecutive differences from L on (over completed levels) do not grow; None if none."""
    done = [(i, v) for i, v in enumerate(levels) if v is not None]
    for j, (i, v) in enumerate(done):
        finer = done[j + 1:]
        if len(finer) < 2:
            return None
        if any(abs(v - w) > mark for _k, w in finer):
            continue
        seq = [v] + [w for _k, w in finer]
        diffs = [abs(seq[n] - seq[n + 1]) for n in range(len(seq) - 1)]
        if all(diffs[n + 1] <= diffs[n] for n in range(len(diffs) - 1)):
            return i
    return None


def _order(a, b, c):
    d1, d2 = a - b, b - c
    if d1 == 0 or d2 == 0 or (d1 > 0) != (d2 > 0) or abs(d2) >= abs(d1):
        return None
    return math.log2(d1 / d2)


def estimate(levels, mark):
    """Orders p from (1, 2, 4) and (2, 4, 8); with both valid, within 0.5 of each other and above 0.3, the Richardson estimate
    from the finer triple and its distance from the coarser triple's as the uncertainty. With three levels: one triple,
    provisional, no uncertainty. 'inside_from' = the coarsest level L with |q_L - q*| + uncertainty <= mark (and every finer
    level too)."""
    q = list(levels) + [None] * (4 - len(levels))
    pc = _order(*q[:3]) if None not in q[:3] else None
    pf = _order(*q[1:4]) if None not in q[1:4] else None
    out = dict(p_coarse=pc, p_fine=pf, q_star=None, uncertainty=None, provisional=False, inside_from=None)
    if q[3] is None:
        if pc is not None and pc > 0.3:
            out.update(q_star=q[2] + (q[2] - q[1]) / (2 ** pc - 1), provisional=True)
    elif pc is not None and pf is not None and abs(pc - pf) <= 0.5 and pc > 0.3 and pf > 0.3:
        qs = q[3] + (q[3] - q[2]) / (2 ** pf - 1)
        qc = q[2] + (q[2] - q[1]) / (2 ** pc - 1)
        out.update(q_star=qs, uncertainty=abs(qs - qc))
    if out["q_star"] is not None:
        u = out["uncertainty"] or 0.0
        inside = [abs(v - out["q_star"]) + u <= mark if v is not None else False for v in q]
        for i in range(4):
            if q[i] is not None and all(inside[k] for k in range(i, 4) if q[k] is not None):
                out["inside_from"] = i
                break
    return out


def statement(levels, mark, floor):
    """One of: step- or tolerance-dependent (floor above a quarter of the mark); settled at L; inside the mark by estimate
    at L; not established."""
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


def first_time(t, v, level):
    """The first time a series reaches `level`, linear between samples; None if never."""
    for n in range(len(v)):
        if v[n] >= level:
            if n == 0:
                return float(t[0])
            return float(t[n - 1] + (level - v[n - 1]) / (v[n] - v[n - 1]) * (t[n] - t[n - 1]))
    return None
