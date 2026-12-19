"""The chain package's gates (registration 48e5bd2 §3, §4), on quantities in chain_read's form (one dict per unit; one dict for
the strip's or chain's end). The comparison lists come from the registration (§3: every reading time of the case), never from
the fields a reader happens to have; a missing or null required reading fails (t95's "not reached" is a value), an unreached
required crossing fails, and a capped run fails H5 (Codex's read of the record draft, 2026-12-19).

Marks: volumes 2 % of the comparator's value or 0.5 L/m, the larger; heads 0.005 m; times 0.005 d; the peak rate 5 % of the
comparator's. The gated readings: per unit, F, C + I, the water passed on and gross X out at every reading time, and S_f max,
psi_b max and t95; at the end, the outflow at every reading time, its peak and t10, t50, t90, which are not read when the
comparator's final outflow is under 0.5 L/m. t95: "not reached" (None) is a value: two of them differ by zero; reached against
not reached fails. The crossing times t10, t50, t90: an unreached required crossing fails, on one side or both. A missing
reading fails.
"""
import math

GATED_PREFIX = ("F@", "CI@", "passed_on@", "Xout@")
UNIT_SCALARS = ("Sf_max", "psi_b_max", "t95")
TIME_KEYS = ("t95", "t10", "t50", "t90")
END_KEYS = ("peak", "t10", "t50", "t90")


def mark(key, comp):
    if key.startswith("psi_b"):
        return 0.005
    if key in TIME_KEYS:
        return 0.005
    if key == "peak":
        return 0.05 * abs(comp)
    return max(0.02 * abs(comp), 0.5)


def required_unit_keys(readings):
    """The registration's gated readings per unit (§3): F, C + I, the water passed on and gross X out at every reading time;
    S_f max, psi_b max, t95. The list comes from the registration, not from the fields a reader happens to have."""
    return [f"{k}@{t}" for t in readings for k in ("F", "CI", "passed_on", "Xout")] + list(UNIT_SCALARS)


def required_end_keys(end_comp, readings):
    """The end's readings (the outflow at every reading time, its peak, t10, t50, t90), unless the comparator's final outflow
    is under 0.5 L/m. If the comparator's final outflow is missing or null, the readings are required (and fail as missing)."""
    final = end_comp.get("outlet@end", "missing")
    if final not in (None, "missing") and final < 0.5:
        return []
    return [f"outlet@{t}" for t in readings] + list(END_KEYS)


def _diff(key, a, b):
    """|a - b|. A missing reading is infinite. A null reading is infinite too, except t95, whose "not reached" is a value: two
    of them differ by zero, one against a reached time is infinite. An unreached crossing (t10, t50, t90) fails."""
    if a == "missing" or b == "missing":
        return math.inf
    if a is None or b is None:
        return 0.0 if (key == "t95" and a is None and b is None) else math.inf
    return abs(a - b)


def _e(key, test, comp):
    d = _diff(key, test, comp)
    if d == 0.0:
        return 0.0
    if not math.isfinite(d):
        return math.inf
    m = mark(key, comp)
    return d / m if m > 0 else math.inf


def h2(chain_units, chain_end, strip_units, strip_end, readings):
    """H2: every required reading within its mark (the strip the comparator), and the tail screen per observable and reading."""
    rows, e_by_key = {}, {}
    for k in range(9):
        c = chain_units[k] if k < len(chain_units) else {}
        s = strip_units[k] if k < len(strip_units) else {}
        for key in required_unit_keys(readings):
            e = _e(key, c.get(key, "missing"), s.get(key, "missing"))
            rows[f"u{k + 1} {key}"] = e
            e_by_key.setdefault(key, []).append(e)
    for key in required_end_keys(strip_end, readings):
        rows[f"end {key}"] = _e(key, chain_end.get(key, "missing"), strip_end.get(key, "missing"))
    within = all(e <= 1.0 for e in rows.values())
    tail = {}
    for key, es in e_by_key.items():
        far, near, mid = max(es[6:9]), max(es[2:5]), max(es[2:9])
        tail[key] = dict(ok=bool(math.isfinite(far) and (far <= 2 * near or mid <= 0.25)), e7_9=far, e3_5=near)
    return dict(ok=bool(within and all(t["ok"] for t in tail.values())), within_marks=bool(within), e=rows, tail=tail,
                worst=max(rows.items(), key=lambda kv: kv[1]) if rows else None)


def h3(lev0, lev1, lev2, readings):
    """H3 (long storms; levels (units, end) at F0, F1, F2; the comparator F2): |F2 - F1| within the mark, and |F2 - F1| <=
    |F1 - F0| or both under a quarter of the mark. Every required reading must exist at all three levels."""
    (u0, e0), (u1, e1), (u2, e2) = lev0, lev1, lev2
    rows = {}

    def one(label, key, a0, a1, a2):
        d21, d10 = _diff(key, a2, a1), _diff(key, a1, a0)
        if key == "t95" and a0 is None and a1 is None and a2 is None:
            rows[label] = dict(ok=True, d21=0.0, d10=0.0, mark=0.005)
            return
        m = mark(key, a2) if a2 not in (None, "missing") else 0.0
        ok = m > 0 and math.isfinite(d21) and math.isfinite(d10) and d21 <= m and (d21 <= d10 or (d21 < 0.25 * m and d10 < 0.25 * m))
        rows[label] = dict(ok=bool(ok), d21=d21, d10=d10, mark=m)
    for k in range(9):
        q0, q1, q2 = (u[k] if k < len(u) else {} for u in (u0, u1, u2))
        for key in required_unit_keys(readings):
            one(f"u{k + 1} {key}", key, q0.get(key, "missing"), q1.get(key, "missing"), q2.get(key, "missing"))
    for key in required_end_keys(e2, readings):
        one(f"end {key}", key, e0.get(key, "missing"), e1.get(key, "missing"), e2.get(key, "missing"))
    return dict(ok=all(r["ok"] for r in rows.values()), rows=rows)


def h4(test, comp, readings):
    """H4 (long storms): every required reading of the half-step chain within a quarter of its mark (the comparator: the F1
    chain at the registered step)."""
    (ut, et), (uc, ec) = test, comp
    rows = {}
    for k in range(9):
        a, b = (ut[k] if k < len(ut) else {}), (uc[k] if k < len(uc) else {})
        for key in required_unit_keys(readings):
            rows[f"u{k + 1} {key}"] = _e(key, a.get(key, "missing"), b.get(key, "missing"))
    for key in required_end_keys(ec, readings):
        rows[f"end {key}"] = _e(key, et.get(key, "missing"), ec.get(key, "missing"))
    return dict(ok=all(e <= 0.25 for e in rows.values()), e=rows)


def h5_one(outcome, smallest_after_fail, dt_min=1e-7, capped=False):
    """Complete, not capped, and no step under dt_min after a failed attempt."""
    return (not capped) and outcome == "completed" and (smallest_after_fail is None or smallest_after_fail >= dt_min)


def h6(walls, storm):
    if not walls:
        return False
    w = sorted(walls)
    med = w[len(w) // 2] if len(w) % 2 else 0.5 * (w[len(w) // 2 - 1] + w[len(w) // 2])
    return bool(med <= (600.0 if storm == "long" else 1200.0))


def soil_outcome(complete, h0, h5, h2, h3, h4, h6):
    if not (complete and h0 and h5):
        return "Incomplete"
    if not h2:
        return "Chain fails"
    if not (h3 and h4):
        return "Mesh or step dependence not excluded"
    if not h6:
        return "Too slow"
    return "Pass"


def overall(loam, clay):
    if loam == "Pass" and clay == "Pass":
        return "Pass"
    if loam == "Pass":
        return "Loam only"
    if clay == "Pass":
        return "Clay only"
    return "Not established"
