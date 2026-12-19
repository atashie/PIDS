#!/usr/bin/env python3
"""The two-storm rows N4 and N8 (registration 5df0baf §4, "reference not established" table): every volume at every reading
with the rule's reading over F1-F3, and the Q2a gap over the nominal store and the Q3a rates by the record's code
(parflow/cases/unitcell_marks.py, read and not changed; one unit as unitmesh_record.py does: INTERIOR = [0]). The record's
array form is built from each run's series (per-step volumes from the cumulative ones; the state at the start from the
model's start). Reads only. Usage: two_storm.py OUT_JSON"""
import json
import os
import sys

import numpy as np

UNIT2D = "/Users/arik/github/PIDS/technologies/infiltration-runoff-model/prototype/unit2d"
CASES_DIR = os.path.join(UNIT2D, "..", "..", "parflow", "cases")
sys.path.insert(0, UNIT2D)
sys.path.insert(0, CASES_DIR)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import case  # noqa: E402
import read_n as rn  # noqa: E402
import unitcell_marks as mk  # noqa: E402
import unitcell_read as ur  # noqa: E402
from model import Model  # noqa: E402

N = rn.N
PHASES = ("s1", "gap", "s2", "rec")


def record_form(row, mesh):
    """R in the record's form for one unit: S_f and psi_b at every step boundary (start included), per-step X parts and dt,
    and the phase ends as (name, t, number of steps)."""
    d = os.path.join(N, rn.tag(row, mesh))
    s = np.load(os.path.join(d, "series.npz"))
    summ = json.load(open(os.path.join(d, "summary.json")))
    soil = rn.CASES[row][0]
    mod = Model(case.make_mesh(mesh), soil, True, "inhouse", 5e-4)
    u0 = case.initial_state(mod)
    pore, _ss = mod.storage(u0[:mod.nc])
    sf0 = float(pore[mod.fill].sum())
    from meters import Meters
    met = Meters(mod, u0)
    p0 = u0[:mod.nc]
    psi0 = float(0.5 * (p0[met.psi_cells[0]] + p0[met.psi_cells[1]]) + met.psi_half)
    t = s["t"]
    R = dict(S_f=np.concatenate([[sf0], s["S_f"]])[:, None], psi_b=np.concatenate([[psi0], s["psi_b"]])[:, None],
             dt=s["dt"], t=np.concatenate([[0.0], t]))
    for k_out, k_in in (("X_wall_out", "Xwall_out"), ("X_base_out", "Xbase_out"), ("X_wall_in", "Xwall_in"), ("X_base_in", "Xbase_in")):
        R[k_out] = np.diff(np.concatenate([[0.0], s[k_in]]))[:, None]
    R["phase_end"] = [(name, summ["readings"][name]["t"], int(np.searchsorted(t, summ["readings"][name]["t"] - 1e-12) + 1))
                      for name in PHASES]
    return R, summ


def main(out_path):
    if os.path.exists(out_path):
        raise SystemExit(f"{out_path} exists: a written JSON is not rewritten")
    mk.INTERIOR = [0]
    res = {}
    for row in ("N4", "N8"):
        res[row] = dict(levels={}, readings={})
        vols = {}
        for mesh in ("F1", "F2", "F3"):
            R, summ = record_form(row, mesh)
            q2 = mk.q2(R)[1]
            q3 = mk.q3a(R)[1]
            res[row]["levels"][mesh] = dict(q2a_gap_L=q2["gap_L"], q2a_gap_frac_full=q2["gap_frac_full"], psi_span=q2["psi_span"],
                                            branches_not_monotone=q2["branches_not_monotone"], q3a_rates=q3["rates"],
                                            q3a_rel_diffs=q3["rel_diffs"], wall_s=summ["wall_s"])
            for ph in PHASES:
                for k in ("C", "I", "Xout", "Xin", "Xnet", "Q"):
                    vols.setdefault(f"{k}@{ph}", []).append(summ["readings"][ph][k])
                vols.setdefault(f"F@{ph}", []).append(summ["readings"][ph]["C"] + summ["readings"][ph]["Xin"])
        for k, lv in vols.items():
            mkv = rn.rr.mark_L(lv[-1])
            st = rn.rr.statement(lv, mkv, None)                    # three levels; level 0 is F1
            res[row]["readings"][k] = dict(levels=lv, mark=mkv, reading=st["reading"], level=st["level"], level_0_is="F1")
    res["nominal_store_L"] = 1000.0 * ur.FULL_STORE
    json.dump(res, open(out_path, "w"), indent=1, default=float)
    for row in ("N4", "N8"):
        for mesh, v in res[row]["levels"].items():
            r = v["q3a_rates"]
            print(f"{row} {mesh}: Q2a gap {v['q2a_gap_L']:.3f} L/m = {100 * v['q2a_gap_frac_full']:.2f} % of {res['nominal_store_L']:.3f}; "
                  f"Q3a rates s1 {r['s1']} s2 {r['s2']}; rel diffs {[round(x, 3) for x in v['q3a_rel_diffs']]}")


if __name__ == "__main__":
    main(sys.argv[1])
