#!/usr/bin/env python3
"""S4 (b), (c), (d) for a setting (registration 4d34358 §2 S4). (b) regression against B0 on runs that complete without
it: C, I, gross outward X, net X and outflow at every reading time within 0.5 % or 0.1 L/m, and the S_f series within
0.1 L/m throughout. (c) on clay long UNIT fed with the setting, half the largest step and tolerance 1e-9 each change
those quantities by no more than 2 % or 0.5 L/m. (d) the nine-unit clay long strip completes inside the balance gate
(0.1 % of rain for the run, 1 % for each unit). Reading times: the end of each phase. L/m throughout."""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unitcell_marks as mk  # noqa: E402
import unitcell_read as ur  # noqa: E402

OUT = os.path.expanduser("~/parflow-runs/unitmesh")
L = 1000.0
KEYS = ("C", "I", "Xout", "Xnet", "Q")


def readings(R):
    s = {"I": R["I"][:, 0], "Q": R["Q"]}
    if "C" in R:                                                  # UNIT-0 has no channel quantities
        s.update(C=R["C"][:, 0], Xout=R["X_wall_out"][:, 0] + R["X_base_out"][:, 0], Xnet=R["X_net"][:, 0])
    return {name: {k: float(L * np.sum(v[:i])) for k, v in s.items()} for name, _t, i in R["phase_end"]}


def compare(ref_tag, test_tag, frac, floor, sf_mark):
    Ra, Rb = ur.read_run(os.path.join(OUT, ref_tag)), ur.read_run(os.path.join(OUT, test_tag))
    a, b = readings(Ra), readings(Rb)
    rows, ok = {}, True
    for name in a:
        rows[name] = {}
        for k in [k for k in KEYS if k in a[name]]:
            d = b[name][k] - a[name][k]
            good = abs(d) <= max(frac * abs(a[name][k]), floor)
            rows[name][k] = dict(ref=round(a[name][k], 4), test=round(b[name][k], 4), diff=round(d, 4), ok=bool(good))
            ok = ok and good
    if "S_f" not in Ra:
        return dict(ref=ref_tag, test=test_tag, readings=rows, Sf_max_diff=None, Sf_mark=None, Sf_ok=None, ok=bool(ok))
    sf = np.interp(Ra["t"], Rb["t"], L * Rb["S_f"][:, 0]) - L * Ra["S_f"][:, 0]
    sf_max = float(np.abs(sf).max())
    mark = sf_mark if sf_mark is not None else max(frac * float(L * Ra["S_f"][:, 0].max()), floor)
    return dict(ref=ref_tag, test=test_tag, readings=rows, Sf_max_diff=round(sf_max, 4), Sf_mark=mark,
                Sf_ok=bool(sf_max <= mark), ok=bool(ok and sf_max <= mark))


def main(s):
    out = dict(setting=s, b=[], c=[], d=None)
    for stem in ("unit_loam_long_fed_l1x1", "unit_loam_long_fed_l2x2", "unit_clay_short_unfed_l1x1"):
        if os.path.exists(os.path.join(OUT, f"{stem}_{s}", "manifest.json")):
            out["b"].append(compare(f"{stem}_B0", f"{stem}_{s}", 0.005, 0.1, 0.1))
    for extra in ("_dt0.5", "_tol1e-09"):
        t = f"unit_clay_long_fed_l1x1_{s}{extra}"
        if os.path.exists(os.path.join(OUT, t, "manifest.json")):
            m = json.load(open(os.path.join(OUT, t, "manifest.json")))
            out["c"].append(dict(compare(f"unit_clay_long_fed_l1x1_{s}", t, 0.02, 0.5, None), outcome=m["outcome"],
                                 rung=m["rungs"][-1]["rung"]) if m["outcome"] == "completed"
                            else dict(test=t, outcome=m["outcome"], ok=False))
    st = os.path.join(OUT, f"strip_clay_long_{s}")
    if os.path.exists(os.path.join(st, "manifest.json")):
        m = json.load(open(os.path.join(st, "manifest.json")))
        d = dict(tag=os.path.basename(st), outcome=m["outcome"], rung=m["rungs"][-1].get("rung", len(m["rungs"]) - 1),
                 wall_s=round(m["wall_s"], 1))
        if m["outcome"] == "completed":
            g = mk.gate_balance(ur.read_run(st))
            d.update(run_pct=100 * g["run_frac"], unit_pct=100 * g["unit_frac"], ok=bool(g["run_ok"] and g["unit_ok"]))
        else:
            d["ok"] = False
        out["d"] = d
    out["b_ok"] = bool(out["b"]) and all(x["ok"] for x in out["b"]) and len(out["b"]) == 3
    out["c_ok"] = bool(out["c"]) and all(x["ok"] for x in out["c"]) and len(out["c"]) == 2
    out["d_ok"] = bool(out["d"] and out["d"]["ok"])
    return out


if __name__ == "__main__":
    s = sys.argv[1]
    res = main(s)
    json.dump(res, open(os.path.join(OUT, f"s4_{s}.json"), "w"), indent=1)
    for part in ("b", "c"):
        for x in res[part]:
            if "readings" not in x:
                print(part, x["test"], x["outcome"])
                continue
            worst = max(((n, k, v["diff"], v["ok"]) for n, r in x["readings"].items() for k, v in r.items()),
                        key=lambda z: abs(z[2]))
            bad = [(n, k, v["diff"]) for n, r in x["readings"].items() for k, v in r.items() if not v["ok"]]
            print(f"{part} {x['test']}: ok {x['ok']}; worst diff {worst[2]:+.4f} L/m ({worst[1]} at {worst[0]}); "
                  f"S_f max diff {x['Sf_max_diff']} (mark {x['Sf_mark']:.3f}); outside: {bad}")
    print("d", res["d"])
    print("S4 (b)", res["b_ok"], "(c)", res["c_ok"], "(d)", res["d_ok"])
