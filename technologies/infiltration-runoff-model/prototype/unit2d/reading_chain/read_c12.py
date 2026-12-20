#!/usr/bin/env python3
"""The loam chain on a fourth mesh (registration 0aebcd9, 2026-12-19): the 105 gated readings of H3 for loam long at F0, F1,
F2 (C5, C1, C6, archived) and F3 (C12), with F3 the comparator; gates M0-M3 (§4); the outcome by the first row that applies;
the readings by class and the 88 known (units 1-8, seen through C11) apart from the 17 unseen (unit 9 and the end); C12
against C11 at 1e-9 relative (§3). Reads only.

For a reading with values v0..v3: d21 = |v2 - v1|, d32 = |v3 - v2|, D = |v3 - v1|; the mark is the chain test's (48e5bd2 §3,
chain_gates.mark) with F3 as comparator. M1: D <= mark. M2: d32 <= d21 or d32 <= mark / 4. M3: if d32 <= mark / 10, r = 0
(the page's tolerance convention); else rho = d32 / d21 must be under 1 (rho >= 1 or d21 = 0 fails) and r = d32 rho / (1 - rho);
D + r <= mark. t95's "not reached" (null) is a value (two differ by zero; one against a time fails); a null in any other
reading, an absent reading or a non-finite one fails every gate.

Usage: read_c12.py F3_CHAIN_DIR OUT_JSON [--dry]     (--dry: C11, the capped F3 chain; M0 is not read)"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "verify_chain"))
import chain9  # noqa: E402
import chain_gates as cg  # noqa: E402
import chain_read as cr  # noqa: E402

R = os.path.expanduser("~/parflow-runs/unit2d_chain")
LOWER = (("F0", "C5_chain_loam_long_F0"), ("F1", "C1_chain_loam_long_F1"), ("F2", "C6_chain_loam_long_F2"))
READINGS = ("storm", "end")
END = [f"outlet@{t}" for t in READINGS] + ["peak", "t10", "t50", "t90"]
OUTCOMES = ("Incomplete", "F1 not within the mark of F3", "Change not shrinking", "Estimate unavailable or leaves the mark",
            "F1 inside the mark by estimate (loam, long storm)")


def labels():
    return [f"u{k} {key}" for k in range(1, 10) for key in cg.required_unit_keys(READINGS)] + [f"end {key}" for key in END]


def known(label):
    """Units 1-8, whose F3 readings C11 showed (§2); unit 9 and the end are the 17 unseen."""
    return label.split()[0] in {f"u{k}" for k in range(1, 9)}


def cls(key):
    if key in ("Sf_max", "psi_b_max"):
        return "fill state"
    if key in ("t95", "t10", "t50", "t90"):
        return "times"
    if key == "peak":
        return "peak"
    return "volumes"


def _bad(v):
    return v == "missing" or (isinstance(v, float) and not math.isfinite(v))


def _diff(key, a, b):
    if _bad(a) or _bad(b):
        return math.inf
    if a is None or b is None:
        return 0.0 if (key == "t95" and a is None and b is None) else math.inf
    return abs(a - b)


def gates(key, v):
    """M1-M3 for one reading with values v = [v0, v1, v2, v3] (v3 the comparator)."""
    d10, d21, d32, D = _diff(key, v[1], v[0]), _diff(key, v[2], v[1]), _diff(key, v[3], v[2]), _diff(key, v[3], v[1])
    out = dict(values=list(v), d10=d10, d21=d21, d32=d32, D=D, rho=None, r=None, D_r_over_mark=None)
    finite = all(math.isfinite(x) for x in (d21, d32, D))
    if not finite or (v[3] is None and key != "t95"):
        out.update(mark=None, M1=False, M2=False, M3=False)
        return out
    m = cg.mark(key, v[3] if v[3] is not None else 0.0)
    out["mark"] = m
    if m <= 0:
        out.update(M1=False, M2=False, M3=False)
        return out
    out["M1"] = bool(D <= m)
    out["M2"] = bool(d32 <= d21 or d32 <= 0.25 * m)
    if d32 <= 0.1 * m:
        r = 0.0
    elif d21 == 0.0 or d32 / d21 >= 1.0:
        out.update(rho=(None if d21 == 0.0 else d32 / d21), M3=False)
        return out
    else:
        rho = d32 / d21
        out["rho"] = rho
        r = d32 * rho / (1.0 - rho)
    out.update(r=r, D_r_over_mark=(D + r) / m, M3=bool(D + r <= m))
    return out


def outcome(m0, rows):
    if not m0:
        return OUTCOMES[0]
    if not all(r["M1"] for r in rows):
        return OUTCOMES[1]
    if not all(r["M2"] for r in rows):
        return OUTCOMES[2]
    if not all(r["M3"] for r in rows):
        return OUTCOMES[3]
    return OUTCOMES[4]


def reproduces(a_units, b_units, rel=1e-9):
    """C12's units against C11's: every reading both have, relative difference at most rel; a null against a value differs."""
    worst, bad = 0.0, []
    for k, (a, b) in enumerate(zip(a_units, b_units)):
        for key in sorted(set(a) | set(b)):
            x, y = a.get(key, "missing"), b.get(key, "missing")
            if x is None or y is None or x == "missing" or y == "missing":
                if x != y:
                    bad.append(f"u{k + 1} {key}")
                continue
            d = abs(x - y) / max(abs(y), 1e-300)
            worst = max(worst, d)
            if d > rel:
                bad.append(f"u{k + 1} {key}")
    return dict(identical_within=not bad, largest_rel=worst, differ=bad)


def values(f3_dir):
    """{label: [v0, v1, v2, v3]}; a unit that did not complete gives "missing"; the end's crossings against F3's final."""
    dirs = [os.path.join(R, d) for _lv, d in LOWER] + [f3_dir]

    def unit(d, k):
        p = os.path.join(d, f"u{k}")
        return cr.unit_quantities(p) if os.path.exists(os.path.join(p, "summary.json")) else {}
    units = [[unit(d, k) for k in range(1, 10)] for d in dirs]
    f3_end = os.path.join(f3_dir, "u9", "summary.json")
    final = cr.unit_end(os.path.join(f3_dir, "u9"))["final_L"] if os.path.exists(f3_end) else None
    ends = [cr.unit_end(os.path.join(d, "u9"), ref_final_L=final) if final is not None and
            os.path.exists(os.path.join(d, "u9", "summary.json")) else {} for d in dirs]
    out = {}
    for lab in labels():
        where, key = lab.split(" ", 1)
        if where == "end":
            out[lab] = [e.get(key, "missing") for e in ends]
        else:
            out[lab] = [u[int(where[1:]) - 1].get(key, "missing") for u in units]
    return out, units


def m0(f3_dir):
    ch = os.path.join(f3_dir, "chain.json")
    cap = json.load(open(f3_dir + ".cap.json")) if os.path.exists(f3_dir + ".cap.json") else {}
    if not os.path.exists(ch):
        return dict(ok=False, why="no chain.json", capped=cap.get("capped"))
    c = json.load(open(ch))
    h0 = chain9.h0_chain(f3_dir)
    units = [json.load(open(os.path.join(f3_dir, f"u{k}", "summary.json"))) for k in range(1, 10)]
    h5 = all(cg.h5_one(u["outcome"], u["smallest_step_after_failure"]) for u in units)
    ok = c["outcome"] == "completed" and not cap.get("capped") and h0["ok"] and h5
    return dict(ok=bool(ok), outcome=c["outcome"], capped=cap.get("capped"), wall_s=cap.get("wall_s"), h0=h0, h5=bool(h5),
                units=[dict(unit=k + 1, wall_s=u["wall_s"], steps=u["accepted"], failed=u["failed"],
                            failed_by_reason=u["failed_by_reason"], fallback=u["fallback_uses"],
                            smallest_after_fail=u["smallest_step_after_failure"],
                            landing_share=u["landing_steps"] / max(u["accepted"], 1)) for k, u in enumerate(units)])


def main(f3_dir, out, dry=False):
    if os.path.exists(out):
        raise SystemExit(f"{out} exists: a written JSON is not rewritten")
    vals, units = values(f3_dir)
    rows = {lab: dict(gates(lab.split(" ", 1)[1], v), cls=cls(lab.split(" ", 1)[1]), known=known(lab)) for lab, v in vals.items()}
    res = dict(f3=f3_dir, dry=dry, rows=rows)
    sets = {"all 105": list(rows), "88 known": [k for k in rows if rows[k]["known"]], "17 unseen": [k for k in rows if not rows[k]["known"]]}
    res["failing"] = {name: {g: [k for k in ks if not rows[k][g]] for g in ("M1", "M2", "M3")} for name, ks in sets.items()}
    res["by_class"] = {c: {g: dict(n=sum(1 for k in rows if rows[k]["cls"] == c),
                                   fail=sum(1 for k in rows if rows[k]["cls"] == c and not rows[k][g])) for g in ("M1", "M2", "M3")}
                       for c in ("volumes", "fill state", "times", "peak")}
    res["increments_passed_on_end"] = [[None if (u[k].get("passed_on@end") is None or (k and u[k - 1].get("passed_on@end") is None))
                                        else u[k]["passed_on@end"] - (u[k - 1]["passed_on@end"] if k else 0.0) for k in range(9)]
                                       for u in units]
    c11 = [cr.unit_quantities(os.path.join(R, "C11_chain_loam_long_F3", f"u{k}")) for k in range(1, 9)]
    res["c12_vs_c11_units_1_8"] = None if dry else reproduces(units[3][:8], c11)
    if not dry:
        res["m0"] = m0(f3_dir)
        res["outcome"] = outcome(res["m0"]["ok"], list(rows.values()))
        res["outcome_17_unseen"] = outcome(res["m0"]["ok"], [rows[k] for k in sets["17 unseen"]])
        res["outcome_88_known"] = outcome(res["m0"]["ok"], [rows[k] for k in sets["88 known"]])
    else:
        res["outcome_88_known_if_complete"] = outcome(True, [rows[k] for k in sets["88 known"]])
    json.dump(res, open(out, "w"), indent=1, default=float)
    for name in sets:
        print(name, {g: len(v) for g, v in res["failing"][name].items()})
    return res


if __name__ == "__main__":
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    main(sys.argv[1], sys.argv[2], dry="--dry" in sys.argv[3:])
