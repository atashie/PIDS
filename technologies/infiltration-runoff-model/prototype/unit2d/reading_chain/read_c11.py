#!/usr/bin/env python3
"""C11, the one diagnosis round (chain registration 48e5bd2 §6 rule 4; Arik, 2026-12-19): the loam long chain at F3, read only
for whether |F3 - F2| < |F2 - F1| on the readings that failed H3; every other H3 reading at F3 reported as fact. It changes no
outcome. Reads only. Usage: read_c11.py OUT_JSON"""
import json
import os
import sys

U2 = "/Users/arik/github/PIDS/technologies/infiltration-runoff-model/prototype/unit2d"
sys.path.insert(0, U2)
import chain_gates as cg  # noqa: E402
import chain_read as cr  # noqa: E402

R = os.path.expanduser("~/parflow-runs/unit2d_chain")
LEVELS = (("F0", "C5_chain_loam_long_F0"), ("F1", "C1_chain_loam_long_F1"), ("F2", "C6_chain_loam_long_F2"), ("F3", "C11_chain_loam_long_F3"))


def main(out):
    if os.path.exists(out):
        raise SystemExit(f"{out} exists")
    h3 = json.load(open(os.path.join(R, "read_h3.json")))["loam"]["rows"]
    failed = [k for k, v in h3.items() if not v["ok"]]
    def done(d, k):
        return os.path.exists(os.path.join(R, d, f"u{k}", "summary.json"))
    # a unit that did not complete (C11 reached its cap in unit 9) gives no reading: None, reported as not reached
    units = {lv: [cr.unit_quantities(os.path.join(R, d, f"u{k}")) if done(d, k) else {} for k in range(1, 10)] for lv, d in LEVELS}
    ref = cr.unit_end(os.path.join(R, LEVELS[2][1], "u9"))["final_L"]          # H3's comparator was F2; times against F2's final
    ends = {lv: (cr.unit_end(os.path.join(R, d, "u9"), ref_final_L=ref) if done(d, 9) else {}) for lv, d in LEVELS}
    rows = {}
    for label in h3:
        where, key = label.split(" ", 1)
        vals = [ends[lv].get(key) if where == "end" else units[lv][int(where[1:]) - 1].get(key) for lv, _d in LEVELS]
        d = [None if (a is None or b is None) else abs(b - a) for a, b in zip(vals[:-1], vals[1:])]
        rows[label] = dict(levels=vals, d10=d[0], d21=d[1], d32=d[2], failed_h3=label in failed,
                           shrinks=(d[2] is not None and d[1] is not None and d[2] < d[1]),
                           mark_F2=cg.mark(key, vals[2]) if vals[2] is not None else None)
    unread = [k for k in failed if rows[k]["d32"] is None]
    summ = dict(failed=len(failed), read=len(failed) - len(unread), unread_capped=unread,
                shrinks_on_failed=sum(rows[k]["shrinks"] for k in failed),
                grows_on_failed=[k for k in failed if rows[k]["d32"] is not None and not rows[k]["shrinks"]])
    json.dump(dict(summary=summ, rows=rows), open(out, "w"), indent=1, default=float)
    print(summ)
    for k in failed:
        r = rows[k]
        if r["d32"] is None:
            print(f"  {k:22s} F3 not reached (C11 capped in unit 9)")
            continue
        print(f"  {k:22s} {' / '.join(f'{v:.4f}' for v in r['levels'])}  d10 {r['d10']:.4f} d21 {r['d21']:.4f} d32 {r['d32']:.4f}  {'shrinks' if r['shrinks'] else 'GROWS'}")


if __name__ == "__main__":
    main(sys.argv[1])
