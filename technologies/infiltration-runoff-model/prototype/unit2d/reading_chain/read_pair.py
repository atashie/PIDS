#!/usr/bin/env python3
"""A strip and a chain of one case (chain registration 48e5bd2 §4): completion and costs, H0 in full, H5, and H2 (only when both
runs complete and pass H0). The reading times come from the registration (§2.1) by storm; H5 takes the cap's flag. Reads only.
Usage: read_pair.py STRIP_DIR CHAIN_DIR OUT_JSON STORM (long | two)"""
import json
import os
import sys

import numpy as np

U2 = "/Users/arik/github/PIDS/technologies/infiltration-runoff-model/prototype/unit2d"
sys.path.insert(0, U2)
sys.path.insert(0, os.path.join(U2, "verify_chain"))
import chain9  # noqa: E402
import chain_gates as cg  # noqa: E402
import chain_read as cr  # noqa: E402
import compare as vc  # noqa: E402


def run_info(d):
    s = json.load(open(os.path.join(d, "summary.json"))) if os.path.exists(os.path.join(d, "summary.json")) else None
    cap = json.load(open(d + ".cap.json")) if os.path.exists(d + ".cap.json") else {}
    return s, cap


READINGS = {"long": ("storm", "end"), "two": ("s1", "gap", "s2", "end")}


def main(strip_dir, chain_dir, out, storm):
    readings = READINGS[storm]
    if os.path.exists(out):
        raise SystemExit(f"{out} exists")
    res = {}
    s, cap = run_info(strip_dir)
    res["strip"] = dict(outcome=(s or {}).get("outcome", "no summary"), wall_s=cap.get("wall_s"), capped=cap.get("capped"),
                        steps=(s or {}).get("accepted"), failed=(s or {}).get("failed"), failed_by_reason=(s or {}).get("failed_by_reason"),
                        fallback=(s or {}).get("fallback_uses"), smallest_after_fail=(s or {}).get("smallest_step_after_failure"))
    res["strip"]["h0"] = vc.h0_strip(strip_dir) if s else dict(ok=False)
    res["strip"]["h5"] = bool(s and cg.h5_one(s["outcome"], s["smallest_step_after_failure"], capped=bool(res["strip"]["capped"])))
    ch = json.load(open(os.path.join(chain_dir, "chain.json"))) if os.path.exists(os.path.join(chain_dir, "chain.json")) else None
    cap = json.load(open(chain_dir + ".cap.json")) if os.path.exists(chain_dir + ".cap.json") else {}
    units = []
    for k in range(1, 10):
        p = os.path.join(chain_dir, f"u{k}", "summary.json")
        if os.path.exists(p):
            u = json.load(open(p))
            units.append(dict(unit=k, outcome=u["outcome"], wall_s=u["wall_s"], steps=u["accepted"], failed=u["failed"],
                              failed_by_reason=u["failed_by_reason"], fallback=u["fallback_uses"],
                              smallest_after_fail=u["smallest_step_after_failure"], landing_share=u["landing_steps"] / max(u["accepted"], 1)))
    res["chain"] = dict(outcome=(ch or {}).get("outcome", "no chain.json"), wall_s=cap.get("wall_s"), capped=cap.get("capped"), units=units)
    res["chain"]["h0"] = chain9.h0_chain(chain_dir) if ch else dict(ok=False)
    res["chain"]["h5"] = bool(ch and ch["outcome"] == "completed" and not cap.get("capped") and len(units) == 9
                              and all(cg.h5_one(u["outcome"], u["smallest_after_fail"]) for u in units))
    both = res["strip"]["outcome"] == "completed" and res["chain"]["outcome"] == "completed" and res["strip"]["h0"]["ok"] and res["chain"]["h0"]["ok"]
    res["h2_read"] = both
    if both:
        su = cr.strip_quantities(strip_dir)
        se = cr.strip_end(strip_dir)
        cu = [cr.unit_quantities(os.path.join(chain_dir, f"u{k}")) for k in range(1, 10)]
        ce = cr.unit_end(os.path.join(chain_dir, "u9"), ref_final_L=se["final_L"])
        res["h2"] = cg.h2(cu, ce, su, se, readings=readings)
        res["reported"] = {f"u{k + 1}": {key: (cu[k].get(key), su[k].get(key)) for key in su[k] if key.startswith(("C@", "I@", "Xnet@", "Xin@"))}
                           for k in range(9)}
    json.dump(res, open(out, "w"), indent=1, default=float)
    print(json.dumps({k: (v if k != "h2" else dict(ok=v["ok"], within=v["within_marks"])) for k, v in res.items() if k in ("h2_read", "h2")}, default=float))
    return res


if __name__ == "__main__":
    main(*sys.argv[1:5])
