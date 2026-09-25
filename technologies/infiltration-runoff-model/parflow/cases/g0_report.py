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
RUNGS = ("A1", "A2", "A3", "A4")      # A4 (1 mm) = the registered extension when |A3-A2| > 1 pp (prereg §7.12)


# (precond, eta, recession precond, tol, recession substeps, recession tol) realizations the report looks
# for; tol 1e-5 is the B' record's rung; the recession-only levers are the §7.15 retry ladder
LEVERS = tuple((pc, eta, rpc, tol, rss, rtol, mf, rmf) for tol in ("1e-6", "1e-5")
               for pc, eta, rpc in (("PFMG", "EtaConstant", ""), ("SMG", "EtaConstant", ""), ("PFMG", "Walker2", ""),
                                    ("SMG", "EtaConstant", "PFMG"), ("PFMG", "EtaConstant", "SMG"))
               for rss, rtol in ((0, ""), (20, ""), (0, "1e-5"), (20, "1e-5"))
               for mf, rmf in ((3, 0), (9, 0), (3, 9))
               if rtol != tol)


def env_for(cell, rung, dx, precond="PFMG", profile="x", eta="EtaConstant", rec_precond="", tol="1e-6",
            rec_substeps=0, rec_tol="", maxfail=3, rec_maxfail=0, substeps=None):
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
    if tol != "1e-6":
        env["PF_TOL"] = tol
    if rec_substeps:
        env["PF_REC_SUBSTEPS"] = str(rec_substeps)      # §7.15 recession-only levers
    if rec_tol:
        env["PF_REC_TOL"] = rec_tol
    if maxfail != 3:
        env["PF_MAXFAIL"] = str(maxfail)                # §7.16 failure budget (Solver.MaxConvergenceFailures)
    if rec_maxfail:
        env["PF_REC_MAXFAIL"] = str(rec_maxfail)
    if substeps is not None:
        env["PF_SUBSTEPS"] = str(substeps)              # untagged itself, but the deck suppresses _recss<n> when equal to it
    return env


def tag_for(cell, rung, dx, precond="PFMG", eta="EtaConstant", rec_precond="", tol="1e-6", rec_substeps=0, rec_tol="",
            maxfail=3, rec_maxfail=0, substeps=None):
    """The deck's tag for this realization. `substeps` matters only through the deck's rule that a recession
    substep count equal to the storm's is not tagged (found the hard way: the driver derived `_recss20_mf9`
    for a run the deck named `_mf9`, and reported a completed run as FAILED)."""
    return rs.tag_for(env_for(cell, rung, dx, precond, eta=eta, rec_precond=rec_precond, tol=tol,
                              rec_substeps=rec_substeps, rec_tol=rec_tol, maxfail=maxfail, rec_maxfail=rec_maxfail,
                              substeps=substeps), GRIDS[dx])


def runoff_fraction(npz):
    """(f_edge, f_identity, books_end_err, stalled, max_step_loss, f_edge_storm_end).

    f_edge is metered with ParFlow's OWN overland outflow (`overlandsum`, the solver's boundary flux;
    prereg §7.10): it agrees with the water-content identity to 0.00-0.01 % on every G0 cell, while the
    Manning edge reconstruction the records used at mm-depth ponds over-counts by 0.2-4 % at the 10-19 mm
    ponds of the 1 m hillslope (kept as the cross-check column `f_man`). books = |overlandsum - identity|.
    max_step_loss is the largest single-interval unexplained volume, signed (+ = left unmetered)."""
    s = fa.analyze_run(npz)
    times = np.asarray(npz["times"], float)
    dx, dy, dz = fa._f(npz, "dx"), fa._f(npz, "dy"), fa._f(npz, "dz")
    nx, ny = np.asarray(npz["x"]).size, np.asarray(npz["y"]).size
    sy = fa._f(npz, "edge_sy") if "edge_sy" in npz else fa._f(npz, "slope_y")
    manning = fa.overland_edge_flux(times, npz["press"], sy, fa._f(npz, "n_man"), dx)
    if "overlandsum" in npz and np.asarray(npz["overlandsum"]).size and np.abs(np.asarray(npz["overlandsum"])).sum() > 0:
        edge = np.cumsum(np.asarray(npz["overlandsum"], float).sum(axis=(1, 2, 3)))
    else:
        edge = manning                                  # synthetic / old files without the solver flux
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
    f_man = float(manning[-1] / rain[-1]) if rain[-1] > 0 else float("nan")
    return f_edge, float(s["frac"]), float(books_err), bool(s["stalled"]), max_step_loss, f_edge_storm_end, f_man


def evaluate(fracs, tol_pp=1.0):
    """Three-rung criterion on the three FINEST consecutive rungs present in {rung: f} (A1-A3, or A2-A4
    when the A4 extension exists). Returns (passed, d21_pp, d32_pp, reason)."""
    have = {k for k in RUNGS if k in fracs and np.isfinite(fracs[k])}
    seq = ("A2", "A3", "A4") if {"A2", "A3", "A4"} <= have else ("A1", "A2", "A3")
    if any(k not in have for k in seq):
        if len(have) == 1 and abs(fracs[next(iter(have))]) <= 0.01:
            # the registered stage-2 set for the null cell is A3 alone (prereg §2, §7.8): no spurious runoff,
            # judged at the books tripwire (1 % of rain) so the identity meter's water-content noise passes too
            return (True, float("nan"), float("nan"), f"null cell: f({next(iter(have))}) = 0 on the single registered rung")
        if have == {"A2", "A3"}:
            # the registered stage-2 set at 0.25 m is A2/A3 only (prereg §2): criterion 3 applies, criterion 2
            # (monotone increments) needs a third rung and is reported as not evaluable, not as a failure
            d32 = 100.0 * abs(fracs["A3"] - fracs["A2"])
            ok = d32 <= tol_pp
            return (ok, float("nan"), d32, f"two-rung stage-2 set: |A3-A2| = {d32:.2f} pp " + ("<=" if ok else ">") + f" {tol_pp} pp")
        return (False, float("nan"), float("nan"), "missing rung")
    d21 = 100.0 * abs(fracs[seq[1]] - fracs[seq[0]])
    d32 = 100.0 * abs(fracs[seq[2]] - fracs[seq[1]])
    tag = "" if seq[0] == "A1" else " [A2-A4]"
    if d32 > tol_pp:
        return (False, d21, d32, f"|{seq[2]}-{seq[1]}| = {d32:.2f} pp > {tol_pp} pp" + tag)
    if d21 <= tol_pp:
        return (True, d21, d32, "converged (both increments <= tol; degenerate/insensitive cell)" + tag)
    if not d21 > d32:
        return (False, d21, d32, "increments not decreasing" + tag)
    return (True, d21, d32, "converged" + tag)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="/root/parflow-runs/g0/summaries")
    args = ap.parse_args()
    print(f"{'cell':>9s} {'dx':>5s} {'rung':>4s} {'lever':>18s} {'frames':>6s} {'stall':>5s} {'f_edge':>7s} "
          f"{'f_ident':>7s} {'books%':>7s} {'loss%':>6s} {'f@storm':>7s} {'f_man':>7s}")
    table, fracs = {}, {}
    for cell in CELLS:
        for dx in GRIDS:
            fr, fi = {}, {}
            fracs[(cell, dx)] = (fr, fi)
            for rung in RUNGS:
                best = None                                   # (books, f_e, f_i) of the cleanest non-stalled realization
                n_found, seen = 0, set()
                for pc, eta, rpc, tol, rss, rtol, mf, rmf in LEVERS:
                    p = os.path.join(args.root, f"trench_{tag_for(cell, rung, dx, pc, eta, rpc, tol, rss, rtol, mf, rmf)}.npz")
                    if not os.path.exists(p) or p in seen:    # a suppressed suffix maps two levers to one file
                        continue
                    seen.add(p)
                    n_found += 1
                    npz = fa.load(p)
                    f_e, f_i, books, stalled, loss, f_se, f_man = runoff_fraction(npz)
                    ss = int(np.asarray(npz["substeps"])) if "substeps" in npz else 0
                    lever = ((pc if eta == "EtaConstant" else f"{pc}+{eta[:3]}") + (f"/rec{rpc}" if rpc else "")
                             + (f"/recss{rss}" if rss else "") + ("/rectol5" if rtol == "1e-5" else "")
                             + (f" mf{mf}" if mf != 3 else "") + (f"/recmf{rmf}" if rmf else "")
                             + (f" ss{ss}" if ss else "") + (" tol5" if tol == "1e-5" else "")
                             + (" storm<-" if ("storm_source" in npz and str(npz["storm_source"])) else ""))
                    print(f"{cell:>9s} {dx:>5.2f} {rung:>4s} {lever:>18s} {np.asarray(npz['times']).size:>6d} "
                          f"{str(stalled):>5s} {f_e:>7.4f} {f_i:>7.4f} {100*books:>7.2f} {100*loss:>6.2f} {f_se:>7.4f} {f_man:>7.4f}")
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
    print("\n-- DX effect, f(0.25 m) - f(1 m) at matching rungs, pp (prereg §5 registered < 2 pp at converged A3) --")
    for cell in CELLS:
        (fr1, fi1), (fr4, fi4) = fracs[(cell, 1.0)], fracs[(cell, 0.25)]
        common = [r for r in RUNGS if r in fr1 and r in fr4]
        if common:
            print(f"   {cell:>9s}: " + "; ".join(f"{r} edge {100*(fr4[r]-fr1[r]):+.2f} identity {100*(fi4[r]-fi1[r]):+.2f}" for r in common))


if __name__ == "__main__":
    main()
