#!/usr/bin/env python3
"""G0 host-skin gate — registered evaluation (docs/plans/2026-09-23-G0-host-skin-gate-prereg.md).

Cells: clay_ref, loam_ref, sand_int (uniform psi_i = -150 m, H = 3 m, 26 x 40 m tilted-V, no
features). Rungs: A1/A2/A3 (18/6/2 mm top cell; g0_profiles.py) at DX = 1 m and DX = 0.25 m; B
(50 mm top) only if A fails. Metric: runoff fraction f = overland edge / rain over the run (the
record's partition + edge meters in feature_analysis; books v2 closure as the validity tripwire).

PASS per cell x DX: three A rungs, |A2-A1| > |A3-A2|, |A3-A2| <= 1 pp, books <= 1 %, no stall.

Run host-side (WSL): python g0_report.py --root /root/parflow-runs/g0/summaries
"""
import argparse
import os

import numpy as np

import feature_analysis as fa
import run_feature_sweep as rs

H, NZ = 3.0, 24
CELLS = {
    # key: (soil, PF_STORM_DUR, PF_RAIN_RATE)
    "clay_ref": ("clay", "0.6", "0.5"),
    "loam_ref": ("loam", "0.6", "0.5"),
    "sand_int": ("sand", "0.15", "1.0"),      # cannot run off (Ks 7.13 > 1.0 m/d, no water table): the no-spurious-runoff null
    "loam_int": ("loam", "0.15", "1.0"),      # review G0-5: an intense cell that CAN run off (Ks 0.25 < 1.0 m/d)
}
GRIDS = {1.0: (26, 40, NZ), 0.25: (104, 160, NZ)}
RUNGS = ("A1", "A2", "A3")


# (precond, eta, recession precond) realizations the report looks for
LEVERS = (("PFMG", "EtaConstant", ""), ("SMG", "EtaConstant", ""), ("PFMG", "Walker2", ""), ("SMG", "EtaConstant", "PFMG"))


def env_for(cell, rung, dx, precond="PFMG", profile="x", eta="EtaConstant", rec_precond=""):
    """The deck environment for one G0 run (profile string only matters for the deck, not the tag).
    PF_NOGW=1 closes the subsurface (FluxConst 0 on every face): the deck's default DirEquilRefPatch
    toe face at 0.2 m head injected 1-2 % of the rain into the dry columns (review G0-1; RC precedent)."""
    soil, sd, rr = CELLS[cell]
    env = {"PF_FEATURE": "0", "PF_NOGW": "1", "PF_SCENARIOS": soil, "PF_STORM_DUR": sd, "PF_RAIN_RATE": rr,
           "PF_IC_PSI": "-150", "PF_DOMAIN_H": f"{H:g}", "PF_DZ_PROFILE": profile, "PF_DZ_LABEL": rung,
           "PF_L": "26", "PF_W": "40", "PF_NX": str(GRIDS[dx][0]), "PF_NY": str(GRIDS[dx][1]),
           "PF_NZ": str(NZ), "PF_SLOPE_X": "0.05", "PF_SLOPE_Y": "0.02"}
    if precond != "PFMG":
        env["PF_PRECOND"] = precond
    if eta != "EtaConstant":
        env["PF_ETA"] = eta
    if rec_precond:
        env["PF_REC_PRECOND"] = rec_precond
    return env


def tag_for(cell, rung, dx, precond="PFMG", eta="EtaConstant", rec_precond=""):
    return rs.tag_for(env_for(cell, rung, dx, precond, eta=eta, rec_precond=rec_precond), GRIDS[dx])


def runoff_fraction(npz):
    """(f_edge, f_identity, books_end_err, stalled, max_step_loss): edge-metered runoff fraction, the
    identity fraction, the books-v2 closure between them (record meters), and the largest single-interval
    unexplained water loss as a fraction of rain -- the 'diverged solve accepted' class seen on the G0
    clay A3 rung (47 m^3 vanished in one interval at rain-off with all frames present)."""
    s = fa.analyze_run(npz)
    times = np.asarray(npz["times"], float)
    dx, dy, dz = fa._f(npz, "dx"), fa._f(npz, "dy"), fa._f(npz, "dz")
    nx, ny = np.asarray(npz["x"]).size, np.asarray(npz["y"]).size
    sy = fa._f(npz, "edge_sy") if "edge_sy" in npz else fa._f(npz, "slope_y")
    edge = fa.overland_edge_flux(times, npz["press"], sy, fa._f(npz, "n_man"), dx)
    sched = (np.asarray(npz["rain_schedule"], float)
             if "rain_schedule" in npz and np.asarray(npz["rain_schedule"]).size else None)
    rain = fa.cum_rain_series(times, nx * dx * ny * dy, fa._f(npz, "rate"), fa._f(npz, "storm_dur"), sched)
    f_edge = float(edge[-1] / rain[-1]) if rain[-1] > 0 else float("nan")
    books_err = abs(float(edge[-1]) - s["total_out"]) / rain[-1] if rain[-1] > 0 else float("nan")
    dzs = np.asarray(npz["dz_scale"], float) if "dz_scale" in npz else np.ones(np.asarray(npz["press"]).shape[1])
    W, pond = fa._storage_series(np.asarray(npz["press"], float), fa.corrected_theta(npz), dx, dy, dz, dzs)
    stored = W + pond
    unexplained = -(np.diff(stored)) - np.diff(edge) + np.diff(rain)      # + = water left unmetered, - = water appeared
    k = int(np.argmax(np.abs(unexplained)))
    max_step_loss = float(unexplained[k] / rain[-1]) if rain[-1] > 0 else float("nan")   # SIGNED, two-sided (review G0-10)
    i_se = int(np.argmin(np.abs(times - fa._f(npz, "storm_dur"))))
    f_edge_storm_end = float(edge[i_se] / rain[i_se]) if rain[i_se] > 0 else float("nan")
    return f_edge, float(s["frac"]), float(books_err), bool(s["stalled"]), max_step_loss, f_edge_storm_end


def evaluate(fracs, tol_pp=1.0):
    """Three-rung criterion on {rung: f}. Returns (passed, d21_pp, d32_pp, reason)."""
    if any(k not in fracs or not np.isfinite(fracs[k]) for k in RUNGS):
        return (False, float("nan"), float("nan"), "missing rung")
    d21 = 100.0 * abs(fracs["A2"] - fracs["A1"])
    d32 = 100.0 * abs(fracs["A3"] - fracs["A2"])
    if d32 > tol_pp:
        return (False, d21, d32, f"|A3-A2| = {d32:.2f} pp > {tol_pp} pp")
    if d21 <= tol_pp:
        return (True, d21, d32, "converged (both increments <= tol; degenerate/insensitive cell)")
    if not d21 > d32:
        return (False, d21, d32, "increments not decreasing")
    return (True, d21, d32, "converged")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="/root/parflow-runs/g0/summaries")
    args = ap.parse_args()
    print(f"{'cell':>9s} {'dx':>5s} {'rung':>4s} {'lever':>12s} {'frames':>6s} {'stall':>5s} {'f_edge':>7s} "
          f"{'f_ident':>7s} {'books%':>7s} {'loss%':>6s} {'f@storm':>7s}")
    table = {}
    for cell in CELLS:
        for dx in GRIDS:
            fr, fi = {}, {}
            for rung in RUNGS:
                best = None                                   # (books, f_e, f_i) of the cleanest non-stalled realization
                n_found = 0
                for pc, eta, rpc in LEVERS:
                    p = os.path.join(args.root, f"trench_{tag_for(cell, rung, dx, pc, eta, rpc)}.npz")
                    if not os.path.exists(p):
                        continue
                    n_found += 1
                    npz = fa.load(p)
                    f_e, f_i, books, stalled, loss, f_se = runoff_fraction(npz)
                    ss = int(np.asarray(npz["substeps"])) if "substeps" in npz else 0
                    lever = (pc if eta == "EtaConstant" else f"{pc}+{eta[:3]}") + (f"/rec{rpc}" if rpc else "") + (f" ss{ss}" if ss else "")
                    print(f"{cell:>9s} {dx:>5.2f} {rung:>4s} {lever:>12s} {np.asarray(npz['times']).size:>6d} "
                          f"{str(stalled):>5s} {f_e:>7.4f} {f_i:>7.4f} {100*books:>7.2f} {100*loss:>6.2f} {f_se:>7.4f}")
                    if not stalled and books <= 0.01 and (best is None or books < best[0]):
                        best = (books, f_e, f_i)              # ORIGINAL criterion 4: books <= 1 % (deviation 3 retired)
                if n_found == 0:
                    print(f"{cell:>9s} {dx:>5.2f} {rung:>4s} {'—':>5s}  [pending] trench_{tag_for(cell, rung, dx)}.npz")
                    continue
                if best is not None:
                    fr[rung], fi[rung] = best[1], best[2]
            pe, d21, d32, why = evaluate(fr)
            pi, e21, e32, why_i = evaluate(fi)
            table[(cell, dx)] = (pe and pi, d21, d32, why, e21, e32, why_i)
    print("\n-- G0 three-rung criterion: |A3-A2| <= 1 pp on BOTH the edge and the identity runoff fraction "
          "(stalled rungs and books > 1 % excluded; prereg §4) --")
    for (cell, dx), (passed, d21, d32, why, e21, e32, why_i) in table.items():
        print(f"   {cell:>9s} @ DX {dx:.2f} m: edge d21 {d21:6.2f} d32 {d32:6.2f} pp ({why}); "
              f"identity d21 {e21:6.2f} d32 {e32:6.2f} pp ({why_i}) -> {'PASS' if passed else 'FAIL'}")


if __name__ == "__main__":
    main()
