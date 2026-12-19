#!/usr/bin/env python3
"""Reading of the read runs N1-N8 (registration 5df0baf §2.4, §4; build addendum §9.19): G0 per run; the registered
rule (readrule.py: the record's rule with the 1 % addition) on F0-F3 for every G1 quantity; W_loam, W_clay, W; the totals
set (S1) and W_tot; the corner reading (S2); G1b's path comparison (preliminary until N9 gives the floors); G3's
completion. Reads only. Usage: read_n.py OUT_JSON"""
import json
import os
import sys

UNIT2D = "/Users/arik/github/PIDS/technologies/infiltration-runoff-model/prototype/unit2d"
sys.path.insert(0, UNIT2D)
import readrule as rr  # noqa: E402

N = os.path.expanduser("~/parflow-runs/unit2d/N")
F, G = ["F0", "F1", "F2", "F3"], ["G0", "G1", "G2"]
CASES = {"N1": ("loam", "unit", "long", True), "N2": ("loam", "unit", "long", False), "N3": ("loam", "unit0", "long", False),
         "N5": ("clay", "unit", "long", True), "N6": ("clay", "unit", "long", False), "N7": ("clay", "unit0", "long", False),
         "N4": ("loam", "unit", "two", True), "N8": ("clay", "unit", "two", True)}
VOL = ("C", "I", "Xout", "Xnet", "CI", "Q", "F")
TIMES = (("storm", "storm"), ("rec", "end"))


def tag(row, mesh):
    soil, cons, storm, fed = CASES[row]
    return f"{row}_{soil}_{cons}_{storm}_{'fed' if fed else 'unfed'}_{mesh}"


def ledger():
    p = os.path.join(N, "ledger.jsonl")
    return {r["name"]: r for r in map(json.loads, open(p))} if os.path.exists(p) else {}


def g0(s, cons="unit"):
    """G0: the unit's and the fill's largest cumulative imbalance within 0.1 % of rain plus run-on; the run-on within
    0.01 L/m (its largest gap). Where the construction has a fill, a missing fill imbalance fails (Codex's record read)."""
    lim = 0.001 * (s["rain_L"] + s["runon_L"])
    w = s["worst_imbalance_L"]
    fill = w.get("fill")
    fill_ok = (fill is not None and fill <= lim) if cons == "unit" else True
    ok = w.get("unit") is not None and w["unit"] <= lim and fill_ok and s["worst_runon_gap_L"] <= 0.01
    return dict(ok=bool(ok), unit=w.get("unit"), fill=fill, limit=lim, runon_gap=s["worst_runon_gap_L"])


def load(row, mesh, led):
    name = tag(row, mesh)
    p = os.path.join(N, name, "summary.json")
    rec = dict(name=name, ledger=led.get(name, {}).get("outcome"), summary=None, g0=None, readable=False)
    if os.path.exists(p):
        s = json.load(open(p))
        rec.update(summary=s, outcome=s["outcome"], wall_s=s["wall_s"], g0=g0(s, CASES[row][1]),
                   smallest_after_fail=s["smallest_step_after_failure"])
        rec["readable"] = s["outcome"] == "completed" and rec["g0"]["ok"]
    return rec


def quantities(s, cons):
    q = {}
    for ph, key in TIMES:
        r = s["readings"][ph]
        if cons == "unit":
            for k in ("C", "I", "Xout", "Xnet", "CI", "Q"):
                q[f"{k}@{key}"] = r[k]
            q[f"F@{key}"] = r["C"] + r["Xin"]
        else:
            q[f"I@{key}"] = r["I"]
            q[f"Q@{key}"] = r["Q"]
    if cons == "unit":
        q["t95"] = s.get("t95")
        q["psi_b_max"] = s["psi_b_max"]
        q["Sf_max"] = s["Sf_max"]
    return q


def g1_names(cons):
    if cons == "unit":
        return [f"{k}@{t}" for t in ("storm", "end") for k in VOL] + ["t95", "psi_b_max", "Sf_max"]
    return [f"{k}@{t}" for t in ("storm", "end") for k in ("I", "Q")]


def totals_names(cons):
    if cons == "unit":
        return [f"{k}@{t}" for t in ("storm", "end") for k in ("CI", "Q", "F", "Xout")] + ["t95", "psi_b_max", "Sf_max"]
    return [f"{k}@{t}" for t in ("storm", "end") for k in ("I", "Q")]


def mark_of(name, levels):
    if name == "psi_b_max":
        return rr.MARK_HEAD
    if name == "t95":
        return rr.MARK_TIME
    done = [v for v in levels if v is not None]
    return rr.mark_L(done[-1]) if done else None


def series(row, fam, led):
    recs = [load(row, m, led) for m in fam]
    cons = CASES[row][1]
    vals = {}
    for n in g1_names(cons):
        vals[n] = [quantities(r["summary"], cons)[n] if r["readable"] else None for r in recs]
    return recs, vals


def read_family(vals, names):
    out = {}
    for n in names:
        lv = vals[n]
        mk = mark_of(n, lv)
        if mk is None:
            out[n] = dict(levels=lv, reading="no level", qualifies_from=None)
            continue
        st = rr.statement(lv, mk, None)
        e = rr.estimate(lv, mk)                                      # the rule's estimate, whether or not it was needed
        out[n] = dict(levels=lv, mark=mk, reading=st["reading"], level=st["level"], qualifies_from=rr.qualifies_from(lv, mk),
                      estimate=e["q_star"], uncertainty=e["uncertainty"], provisional=e["provisional"],
                      addition_applies=rr.addition_applies(lv, mk))
    return out


def coarsest_all(reads):
    """The coarsest F level that qualifies for every quantity (index), or None if one never qualifies."""
    lv = [r["qualifies_from"] for r in reads]
    return None if any(x is None for x in lv) else max(lv)


def corner(vals_f, vals_g, recs_f, recs_g):
    out = {}
    for fam, recs in (("F", recs_f), ("G", recs_g)):
        for key, ph in (("end", "rec"), ("storm", "storm")):
            got = {}
            for qn, fn in (("bin6", lambda r: r["bins"][5]), ("Xin", lambda r: r["Xin"]), ("C", lambda r: r["C"]),
                           ("Xnet", lambda r: r["Xnet"])):
                v = [fn(r["summary"]["readings"][ph]) if r["readable"] else None for r in recs]
                d = [None if (a is None or b is None) else b - a for a, b in zip(v[:-1], v[1:])]
                ratios = [None if (a in (None, 0.0) or b is None) else b / a for a, b in zip(d[:-1], d[1:])]
                cls = [None if x is None else ("shrink" if abs(x) < 0.7 else "hold" if abs(x) <= 1.3 else "grow") for x in ratios]
                got[qn] = dict(levels=v, changes=d, ratios=ratios, behaviour=cls)
            out[f"{fam}@{key}"] = got
    return out


def g1b(read_f, vals_g, W):
    """Per quantity: G's value (its provisional estimate where the rule gives one with differences of one sign that shrink,
    else its G2 value if settled at G0), against F's (its estimate where the rule gives one, else its value at W)."""
    out = {}
    for n, rf in read_f.items():
        lg = vals_g[n]
        mk = rf.get("mark")                                          # the comparison's mark: F's
        if mk is None or None in lg:
            out[n] = dict(ok=False, why="G incomplete")
            continue
        mg = mark_of(n, lg)                                          # G's self-reading uses G's own mark (Codex's record read)
        e = rr.estimate(lg, mg)
        gv, how = None, None
        d1, d2 = lg[1] - lg[0], lg[2] - lg[1]
        if e["q_star"] is not None and (d1 > 0) == (d2 > 0) and abs(d2) < abs(d1):
            gv, how = e["q_star"], "G provisional estimate"
        elif rr.settled(lg, mg) == 0:
            gv, how = lg[2], "G settled at G0: G2's value"
        fv = rf.get("estimate")
        fhow = "F estimate"
        if fv is None:
            fv = rf["levels"][W] if W is not None else None
            fhow = f"F at W"
        if gv is None or fv is None:
            out[n] = dict(ok=False, why="no G value" if gv is None else "no F value", g_levels=lg)
            continue
        out[n] = dict(ok=bool(abs(gv - fv) <= mk), g=gv, g_how=how, f=fv, f_how=fhow, diff=gv - fv, mark=mk)
    return out


def g3(completion, dt_min=1e-7):
    """G3: N5-N8 on every level complete, and no step under dt_min after a failed attempt."""
    worst, bad = None, []
    for row, levels in completion.items():
        for m, x in levels.items():
            if x["outcome"] != "completed":
                bad.append(f"{row} {m}: {x['outcome']}")
            v = x.get("smallest_after_fail")
            if v is not None and (worst is None or v < worst[2]):
                worst = (row, m, v)
    ok = not bad and (worst is None or worst[2] >= dt_min)
    return dict(ok=bool(ok), threshold_d=dt_min, smallest_after_fail=worst, not_complete=bad)


def main(out_path):
    if os.path.exists(out_path):
        raise SystemExit(f"{out_path} exists: a written JSON is not rewritten")
    led = ledger()
    res = dict(rows={}, completion={})
    for row in ("N1", "N2", "N3", "N5", "N6", "N7", "N4", "N8"):
        levels = {"N3": F, "N7": F, "N4": F[1:], "N8": F[1:]}.get(row, F + G)
        recs = [load(row, m, led) for m in levels]
        res["completion"][row] = {r["name"].split("_")[-1]: dict(outcome=r.get("outcome", r["ledger"] or "not run"),
                                                                  g0=r["g0"], wall_s=r.get("wall_s"),
                                                                  smallest_after_fail=r.get("smallest_after_fail"))
                                  for r in recs}
    res["G3"] = g3({r: res["completion"][r] for r in ("N5", "N6", "N7", "N8")})
    for row in ("N1", "N2", "N3", "N5", "N6", "N7"):
        cons = CASES[row][1]
        recs_f, vals_f = series(row, F, led)
        rd = dict(g1=read_family(vals_f, g1_names(cons)), totals=read_family(vals_f, totals_names(cons)))
        if row not in ("N3", "N7"):
            recs_g, vals_g = series(row, G, led)
            rd["g_family"] = read_family(vals_g, g1_names(cons))
            rd["corner"] = corner(vals_f, vals_g, recs_f, recs_g)
            rd["_vals_g"] = vals_g
        res["rows"][row] = rd
    W = {}
    for soil, rows in (("loam", ("N1", "N2", "N3")), ("clay", ("N5", "N6", "N7"))):
        W[soil] = coarsest_all([q for r in rows for q in res["rows"][r]["g1"].values()])
        W[f"tot_{soil}"] = coarsest_all([q for r in rows for q in res["rows"][r]["totals"].values()])
    if W["loam"] is None:
        w = None
    elif W["clay"] is None:
        w = W["loam"]
    else:
        w = max(W["loam"], W["clay"])
    W["W"] = w
    W["tot"] = None if (W["tot_loam"] is None or W["tot_clay"] is None) else max(W["tot_loam"], W["tot_clay"])
    res["W"] = {k: (F[v] if v is not None else None) for k, v in W.items()}
    for row in ("N1", "N2", "N5", "N6"):
        rd = res["rows"][row]
        rd["g1b_at_W"] = g1b(rd["g1"], rd["_vals_g"], W["W"])
        if W["tot"] is not None:
            rd["g1b_at_Wtot"] = g1b(rd["g1"], rd["_vals_g"], W["tot"])
        del rd["_vals_g"]
    json.dump(res, open(out_path, "w"), indent=1, default=float)
    # a short print
    print("W:", res["W"])
    for row, rd in res["rows"].items():
        bad = {n: (q["reading"], q["qualifies_from"]) for n, q in rd["g1"].items() if q["qualifies_from"] is None}
        lv = {n: q["qualifies_from"] for n, q in rd["g1"].items()}
        print(row, "G1 qualifies-from per quantity:", lv)
        if bad:
            print("   not qualifying:", bad)
    for row, c in res["completion"].items():
        print(row, {m: (x["outcome"], None if x["g0"] is None else x["g0"]["ok"], None if x["wall_s"] is None else round(x["wall_s"])) for m, x in c.items()})


if __name__ == "__main__":
    main(sys.argv[1])
