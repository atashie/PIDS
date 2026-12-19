#!/usr/bin/env python3
"""G2 (registration 5df0baf §4, amended by the reviewer in §9.12): the in-house limit (the F family's estimate where the rule
gives one, else its value at F3 when the series is settled) against ParFlow's reference (the record's estimate, or its
(8, 8) value where the record reads it settled), within the table's mark; also the in-house value at W_tot (§9.19 S3).
Reads only. Usage: read_g2.py READ_FIRST_JSON OUT_JSON"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import read_n as rn  # noqa: E402

REC = os.path.expanduser("~/parflow-runs/unitmesh/M/m_record.json")
# (case, record series, in-house row, quantity in the record, quantity in-house, mark in the table)
ROWS = [("loam fed", "1 diagonal fed", "N1", "Xout@end", "Xout@end", 4.02),
        ("loam fed", "1 diagonal fed", "N1", "CI@end", "CI@end", 5.63),
        ("loam fed", "1 diagonal fed", "N1", "Q@end", "Q@end", 3.37),
        ("loam fed", "1 diagonal fed", "N1", "psi_b_max", "psi_b_max", 0.005),
        ("loam unfed", "3 diagonal unfed", "N2", "psi_b_max", "psi_b_max", 0.005),
        ("loam fed", "1 diagonal fed", "N1", "Sf_max", "Sf_max", 0.67),
        ("loam unfed", "3 diagonal unfed", "N2", "Sf_max", "Sf_max", 0.67),
        ("loam unfed", "3 diagonal unfed", "N2", "CI@end", "CI@end", 4.88),
        ("loam unfed", "3 diagonal unfed", "N2", "Xout@end", "Xout@end", 3.01),
        ("loam unfed", "3 diagonal unfed", "N2", "t_Sf_28.57", "t95", 0.005),
        ("loam fed", "1 diagonal fed", "N1", "F@end", "F@end", 4.1316),
        ("loam unfed", "3 diagonal unfed", "N2", "F@end", "F@end", 3.1255)]


def parflow_ref(series, q):
    if q == "F@end":
        c, xo, xn = (series[k]["values"] for k in ("C@end", "Xout@end", "Xnet@end"))
        v = [a + b - d for a, b, d in zip(c, xo, xn)]
        mk = rn.rr.mark_L(v[-1])
        st = rn.rr.mm.statement(v, mk, None)
        e = rn.rr.mm.estimate(v, mk)
        # §9.12 item 2: F's reference is the estimate the rule gives from the series, settled or not; none: not established
        if e["q_star"] is None:
            return dict(values=v, reading=st["reading"] + "; reference not established", ref=None, uncertainty=None)
        return dict(values=v, reading=st["reading"] + "; reference = the rule's estimate", ref=e["q_star"],
                    uncertainty=e["uncertainty"])
    s = series[q]
    est = (s.get("estimate") or {}).get("q_star")
    ref = est if ("estimate" in s["reading"] and est is not None) else [x for x in s["values"] if x is not None][-1]
    return dict(values=s["values"], reading=s["reading"], ref=ref, uncertainty=(s.get("estimate") or {}).get("uncertainty"))


def main(first_path, out_path):
    if os.path.exists(out_path):
        raise SystemExit(f"{out_path} exists: a written JSON is not rewritten")
    first = json.load(open(first_path))
    rec = json.load(open(REC))["series"]
    wt = {"F0": 0, "F1": 1, "F2": 2, "F3": 3}[first["W"]["tot"]]
    out = []
    for case, ser, row, qp, qi, mark in ROWS:
        pf = parflow_ref(rec[ser], qp)
        g = first["rows"][row]["g1"][qi]
        lv = g["levels"]
        if g.get("estimate") is not None and g["reading"].startswith("inside"):
            lim, how = g["estimate"], "F estimate"
        elif g["reading"] == "settled":
            lim, how = lv[3], "F3 (settled)"                     # as the record reads ParFlow's settled series: the finest value
        else:
            lim, how = None, g["reading"]
        if pf["ref"] is None:                                        # no gate on this row
            out.append(dict(case=case, quantity=qi, parflow=None, parflow_reading=pf["reading"], inhouse=lim, inhouse_how=how,
                            inhouse_levels=lv, diff=None, mark=mark, ok=None, at_Wtot=lv[wt], diff_at_Wtot=None, ok_at_Wtot=None))
            continue
        d = None if lim is None else lim - pf["ref"]
        dw = lv[wt] - pf["ref"]
        out.append(dict(case=case, quantity=qi, inhouse_estimate=g.get("estimate"), parflow=pf["ref"], parflow_reading=pf["reading"], inhouse=lim, inhouse_how=how,
                        inhouse_levels=lv, diff=d, mark=mark, ok=(d is not None and abs(d) <= mark),
                        at_Wtot=lv[wt], diff_at_Wtot=dw, ok_at_Wtot=abs(dw) <= mark))
    json.dump(out, open(out_path, "w"), indent=1, default=float)
    for r in (x for x in out if x["parflow"] is not None):
        print(f"{r['case']:10s} {r['quantity']:10s} ParFlow {r['parflow']:.4f} ({r['parflow_reading'][:22]}) | in-house "
              f"{'-' if r['inhouse'] is None else round(r['inhouse'], 4)} ({r['inhouse_how']}) diff "
              f"{'-' if r['diff'] is None else round(r['diff'], 4)} mark {r['mark']} ok {r['ok']} | at W_tot {r['at_Wtot']:.4f} "
              f"diff {r['diff_at_Wtot']:+.4f} ok {r['ok_at_Wtot']}")
    print("G2 passes (limit):", all(r["ok"] for r in out if r["ok"] is not None), "; at W_tot:",
          all(r["ok_at_Wtot"] for r in out if r["ok_at_Wtot"] is not None), "; rows without a reference:",
          [r["quantity"] for r in out if r["ok"] is None])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
