"""The chain package's gates (registration 48e5bd2 §3, §4), on quantities in chain_read's form (one dict per unit; one dict for
the strip's or chain's end).

Marks: volumes 2 % of the comparator's value or 0.5 L/m, the larger; heads 0.005 m; times 0.005 d; the peak rate 5 % of the
comparator's. The gated readings: per unit, F, C + I, the water passed on and gross X out at every reading time, and S_f max,
psi_b max and t95; at the end, the outflow at every reading time, its peak and t10, t50, t90, which are not read when the
comparator's final outflow is under 0.5 L/m. t95 and the crossing times: "not reached" (None) is a value: two of them differ by
zero; reached against not reached fails. A missing reading fails.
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


def gated_unit_keys(q):
    return [k for k in q if k.startswith(GATED_PREFIX)] + [k for k in UNIT_SCALARS if k in q]


def gated_end_keys(end_comp):
    """The end's readings, unless the comparator passes on under 0.5 L/m by the event's end."""
    if end_comp.get("outlet@end") is None or end_comp["outlet@end"] < 0.5:
        return []
    return [k for k in end_comp if k.startswith("outlet@")] + list(END_KEYS)


def _diff(a, b):
    """|a - b|, with None (not reached) a value; inf when one side is missing or only one is None."""
    if a == "missing" or b == "missing":
        return math.inf
    if a is None or b is None:
        return 0.0 if (a is None and b is None) else math.inf
    return abs(a - b)


def _e(key, test, comp):
    d = _diff(test, comp)
    if d == 0.0:
        return 0.0
    m = mark(key, comp if comp not in (None, "missing") else 0.0)
    return d / m if m > 0 else math.inf


def h2(chain_units, chain_end, strip_units, strip_end):
    """H2: every gated reading within its mark (the strip the comparator), and the tail screen per observable and reading."""
    rows, e_by_key = {}, {}
    for k, (c, s) in enumerate(zip(chain_units, strip_units)):
        for key in gated_unit_keys(s):
            e = _e(key, c.get(key, "missing"), s[key])
            rows[f"u{k + 1} {key}"] = e
            e_by_key.setdefault(key, []).append(e)
    for key in gated_end_keys(strip_end):
        rows[f"end {key}"] = _e(key, chain_end.get(key, "missing"), strip_end.get(key, "missing"))
    within = all(e <= 1.0 for e in rows.values())
    tail = {}
    for key, es in e_by_key.items():
        far, near, mid = max(es[6:9]), max(es[2:5]), max(es[2:9])
        tail[key] = dict(ok=bool(math.isfinite(far) and (far <= 2 * near or mid <= 0.25)), e7_9=far, e3_5=near)
    return dict(ok=bool(within and all(t["ok"] for t in tail.values())), within_marks=bool(within), e=rows, tail=tail,
                worst=max(rows.items(), key=lambda kv: kv[1]) if rows else None)


def h3(lev0, lev1, lev2):
    """H3 (long storms; levels (units, end) at F0, F1, F2; the comparator F2): |F2 - F1| within the mark, and |F2 - F1| <=
    |F1 - F0| or both under a quarter of the mark."""
    (u0, e0), (u1, e1), (u2, e2) = lev0, lev1, lev2
    rows = {}

    def one(label, key, a0, a1, a2):
        d21, d10 = _diff(a2, a1), _diff(a1, a0)
        m = mark(key, a2 if a2 not in (None, "missing") else 0.0)
        ok = math.isfinite(d21) and math.isfinite(d10) and d21 <= m and (d21 <= d10 or (d21 < 0.25 * m and d10 < 0.25 * m))
        rows[label] = dict(ok=bool(ok), d21=d21, d10=d10, mark=m)
    for k in range(len(u2)):
        for key in gated_unit_keys(u2[k]):
            one(f"u{k + 1} {key}", key, u0[k].get(key, "missing"), u1[k].get(key, "missing"), u2[k][key])
    for key in gated_end_keys(e2):
        one(f"end {key}", key, e0.get(key, "missing"), e1.get(key, "missing"), e2.get(key, "missing"))
    return dict(ok=all(r["ok"] for r in rows.values()), rows=rows)


def h4(test, comp):
    """H4 (long storms): every gated reading of the half-step chain within a quarter of its mark (the comparator: the F1 chain
    at the registered step)."""
    (ut, et), (uc, ec) = test, comp
    rows = {}
    for k in range(len(uc)):
        for key in gated_unit_keys(uc[k]):
            rows[f"u{k + 1} {key}"] = _e(key, ut[k].get(key, "missing"), uc[k][key])
    for key in gated_end_keys(ec):
        rows[f"end {key}"] = _e(key, et.get(key, "missing"), ec.get(key, "missing"))
    return dict(ok=all(e <= 0.25 for e in rows.values()), e=rows)


def h5_one(outcome, smallest_after_fail, dt_min=1e-7):
    return outcome == "completed" and (smallest_after_fail is None or smallest_after_fail >= dt_min)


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
