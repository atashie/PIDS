#!/usr/bin/env python3
"""Reading of N9-N11 (registration 5df0baf §2.4, §4; §9.19 S3): the floors (N9) at a level and at F3 (N1, N5) against a
quarter of each G1 quantity's mark (the mark from N1-N8's F series); G4 (N10) at a level and the level after it; G5 (N11)
medians of the process wall times. Each at F2 (registered, for the record) and F1 (W_tot). Reads only.
Usage: read_n9_n11.py READ_FIRST_JSON OUT_JSON"""
import json
import os
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import read_n as rn  # noqa: E402

N = rn.N
FLOOR_ROWS = ("N1", "N2", "N3", "N5", "N6", "N7")


def q_of(name, cons):
    p = os.path.join(N, name, "summary.json")
    if not os.path.exists(p):
        return None, "no summary"
    s = json.load(open(p))
    if s["outcome"] != "completed":
        return None, s["outcome"]
    g = rn.g0(s, cons)
    if not g["ok"]:
        return None, "fails G0"
    return rn.quantities(s, cons), "completed"


def floors(first, level):
    out = {}
    pairs = [(r, level) for r in FLOOR_ROWS] + [(r, "F3") for r in ("N1", "N5")]
    seen = set()
    for row, lv in pairs:
        if (row, lv) in seen:
            continue
        seen.add((row, lv))
        cons = rn.CASES[row][1]
        base, _ = q_of(rn.tag(row, lv), cons)
        dt, s_dt = q_of(rn.tag(row, lv) + "_dt0.5", cons)
        tol, s_tol = q_of(rn.tag(row, lv) + "_tol1e-9", cons)
        g1 = first["rows"][row]["g1"]
        rows = {}
        for n, rd in g1.items():
            mk = rd.get("mark")
            if base is None or mk is None:
                rows[n] = dict(floor=None, ok=False, why="no base value")
                continue
            if dt is None or tol is None:                            # the floor needs both registered runs (Codex's record read)
                rows[n] = dict(floor=None, ok=False, why=f"needs both the half-step and the tighter-stop run ({s_dt}, {s_tol})")
                continue
            if base[n] is None and dt[n] is None and tol[n] is None:     # not reached in all three (t95)
                rows[n] = dict(floor=None, ok=True, why="not reached in all three")
                continue
            fl = rn.rr.num_floor(base[n], dt[n], tol[n]) if None not in (base[n], dt[n], tol[n]) else None
            rows[n] = dict(value=base[n], dt_half=dt[n], tol_tight=tol[n], floor=fl, mark=mk,
                           quarter=0.25 * mk, ok=(fl is not None and fl < 0.25 * mk))   # strictly under a quarter
        out[f"{row}@{lv}"] = dict(dt_run=s_dt, tol_run=s_tol, quantities=rows, all_ok=all(v["ok"] for v in rows.values()))
    return out


def g4_mark(n, v):
    if n == "psi_b_max":
        return 0.001
    if n == "t95":
        return 0.001
    return max(0.005 * abs(v), 0.1)


def g4(first, level):
    nxt = {"F0": "F1", "F1": "F2", "F2": "F3"}.get(level)
    out = {}
    cases = [(r, level) for r in ("N1", "N2", "N5", "N6")] + ([(r, nxt) for r in ("N1", "N5")] if nxt else [])
    for row, lv in cases:
        cons = rn.CASES[row][1]
        a, sa = q_of(rn.tag(row, lv), cons)
        b, sb = q_of(rn.tag(row, lv) + "_eps2.5e-4", cons)
        c, sc = q_of(rn.tag(row, lv) + "_eps1.25e-4", cons)
        if a is None or b is None or c is None:
            out[f"{row}@{lv}"] = dict(ok=False, why=f"eps {sa}, eps/2 {sb}, eps/4 {sc}")
            continue
        rows = {}
        for n in first["rows"][row]["g1"]:
            if a[n] is None or b[n] is None or c[n] is None:
                rows[n] = dict(ok=(a[n] is None and b[n] is None and c[n] is None), why="not reached")
                continue
            d1, d2 = b[n] - a[n], c[n] - b[n]
            mk = g4_mark(n, a[n])
            rho = abs(d2 / d1) if d1 != 0 else (0.0 if d2 == 0 else float("inf"))
            small = abs(d1) < 0.1 * mk and abs(d2) < 0.1 * mk
            bound = abs(d1) + abs(d2) + (abs(d2) * rho / (1 - rho) if rho < 1 else float("inf"))
            ok = small or (rho <= 0.6 and bound <= mk)
            rows[n] = dict(eps=a[n], eps2=b[n], eps4=c[n], d1=d1, d2=d2, rho=rho, bound=bound, mark=mk, ok=bool(ok))
        out[f"{row}@{lv}"] = dict(quantities=rows, all_ok=all(v["ok"] for v in rows.values()))
    return out


def g5(level):
    """G5: the median of three process wall times (one if the first takes over 300 s); each run completed and passing G0."""
    out = {}
    for row in ("N1", "N2", "N3", "N5", "N6", "N7", "N4", "N8"):
        walls, outcomes = [], []
        cons = rn.CASES[row][1]
        for k in (1, 2, 3):
            p = os.path.join(N, rn.tag(row, level) + f"_cost{k}", "cap.json")
            s = os.path.join(N, rn.tag(row, level) + f"_cost{k}", "summary.json")
            if os.path.exists(p):
                walls.append(json.load(open(p))["wall_s"])
                if os.path.exists(s):
                    sj = json.load(open(s))
                    outcomes.append(sj["outcome"] if rn.g0(sj, cons)["ok"] else f"{sj['outcome']}, fails G0")
                else:
                    outcomes.append("no summary")
        lim = 240.0 if row in ("N4", "N8") else 120.0
        enough = len(walls) == 3 or (len(walls) >= 1 and walls[0] > 300.0)
        med = statistics.median(walls) if walls else None
        out[row] = dict(walls=walls, outcomes=outcomes, median=med, limit=lim, enough_timings=enough,
                        ok=bool(enough and med <= lim and all(o == "completed" for o in outcomes)))
    return out


def main(first_path, out_path):
    if os.path.exists(out_path):
        raise SystemExit(f"{out_path} exists: a written JSON is not rewritten")
    first = json.load(open(first_path))
    res = {}
    for level in ("F2", "F1"):
        res[level] = dict(floors=floors(first, level), g4=g4(first, level), g5=g5(level))
    json.dump(res, open(out_path, "w"), indent=1, default=float)
    for level, r in res.items():
        print(f"== {level}")
        for k, v in r["floors"].items():
            bad = {n: (None if q.get("floor") is None else round(q["floor"], 4), round(q.get("quarter") or 0, 4)) for n, q in v["quantities"].items() if not q["ok"]}
            print(f"  floor {k}: all under a quarter: {v['all_ok']}; outside {bad}")
        for k, v in r["g4"].items():
            if "quantities" not in v:
                print(f"  G4 {k}: {v}")
                continue
            bad = {n: (round(q.get('d1', 0), 4), round(q.get('d2', 0), 4), round(q.get('rho', 0), 2), round(q.get('mark', 0), 3)) for n, q in v["quantities"].items() if not q["ok"]}
            print(f"  G4 {k}: all pass {v['all_ok']}; failing (d1, d2, rho, mark) {bad}")
        for k, v in r["g5"].items():
            print(f"  G5 {k}: median {None if v['median'] is None else round(v['median'], 1)} s (limit {v['limit']:.0f}); walls {[round(w, 1) for w in v['walls']]}; ok {v['ok']}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
