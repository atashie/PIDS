#!/usr/bin/env python3
"""G0 host-skin gate — registered evaluation (docs/plans/2026-09-23-G0-host-skin-gate-prereg.md §4 as
reconciled by §7.17 after the Codex review of 2026-09-25).

Cells: clay_ref, loam_ref, loam_int (runoff-producing) and sand_int (the NULL CONTROL: cannot run off by
construction, §7.8); uniform psi_i = -150 m, H = 3 m, 26 x 40 m tilted-V, no features, kinematic
`OverlandFlow` routing. Rungs A1/A2/A3/A4 = 18/6/2/1 mm top cell (g0_profiles.py). Registered sets (§2):
DX = 1 m -> A1/A2/A3 in every cell; DX = 0.25 m -> A2/A3 in the runoff-producing cells, A3 alone for
sand_int. A4 is the §7.12 extension: run when the registered set's finest increment exceeds 1 pp (at 1 m
also only while the increments decrease), and then the three-rung rule moves to the A2-A4 window.

Verdict per cell x DX x meter (edge = ParFlow's `overlandsum`; identity = rain - dW_soil - dPond):
  CONVERGED      three-rung rule on the window (c2 increments decreasing, c3 finest increment <= 1 pp;
                 §7.1: both <= 1 pp also passes), or the two-rung registered set at 0.25 m (c3 only; c2
                 NOT_EVALUABLE by registration, §7.17)
  NULL_CONTROL   sand_int: edge fraction exactly zero on every registered rung; identity within the books
                 tripwire (1 % of rain, its water-content noise) -- reported apart from convergence
  NOT_CONVERGED  a criterion failed
  NOT_EVALUABLE  a registered rung is missing (not run, stalled, or inadmissible)
Admission per realization: every phase complete (own step table + successful final solve), books <= 1 %,
the overlandsum meter present. Selection among admissible realizations of one rung (frozen §7.17): the
FEWEST non-default levers, then the lowest books; every alternative is printed with its spread.

Run: python g0_report.py --root ~/parflow-runs/g0/summaries [--runtime --logs ~/parflow-runs/g0/logs]
"""
import argparse
import os
import re
from collections import namedtuple

import numpy as np

import feature_analysis as fa
import run_feature_sweep as rs

H, NZ = 3.0, 24
CELLS = {
    # key: (soil, PF_STORM_DUR, PF_RAIN_RATE)
    "clay_ref": ("clay", "0.6", "0.5"),
    "loam_ref": ("loam", "0.6", "0.5"),
    "sand_int": ("sand", "0.15", "1.0"),      # cannot run off (Ks 7.13 > 1.0 m/d, no water table): the null control
    "loam_int": ("loam", "0.15", "1.0"),      # review G0-5: an intense cell that CAN run off (Ks 0.25 < 1.0 m/d)
}
NULL_CELLS = ("sand_int",)
GRIDS = {1.0: (26, 40, NZ), 0.25: (104, 160, NZ)}
RUNGS = ("A1", "A2", "A3", "A4")
REGISTERED = {1.0: ("A1", "A2", "A3"), 0.25: ("A2", "A3")}      # prereg §2 (stage 1 / stage 2 matrix)
REGISTERED_NULL = {("sand_int", 0.25): ("A3",)}                  # §2: sand_int x A3 only at 0.25 m
NULL_EDGE_TOL = 1e-9        # the edge meter of a null cell must be exactly zero
NULL_IDENT_TOL = 0.01       # its identity meter carries the water-content books: judged at the tripwire
BOOKS_TOL = 0.01            # original criterion 4


def registered_rungs(cell, dx):
    return REGISTERED_NULL.get((cell, dx), REGISTERED[dx])


# (precond, eta, recession precond, tol, recession substeps, recession tol, maxfail, recession maxfail,
# storm substeps) realizations the report looks for: tol 1e-5 is the B' record's rung, 1e-7 the §7.18 probe;
# the recession-only levers are the §7.15 retry ladder; ss20 the registered ladder's step (tagged since §7.17)
Lever = namedtuple("Lever", "pc eta rpc tol rss rtol mf rmf ss")
LEVERS = tuple(Lever(pc, eta, rpc, tol, rss, rtol, mf, rmf, ss) for tol in ("1e-6", "1e-5", "1e-7")
               for pc, eta, rpc in (("PFMG", "EtaConstant", ""), ("SMG", "EtaConstant", ""), ("PFMG", "Walker2", ""),
                                    ("SMG", "EtaConstant", "PFMG"), ("PFMG", "EtaConstant", "SMG"))
               for rss, rtol in ((0, ""), (20, ""), (0, "1e-5"), (20, "1e-5"))
               for mf, rmf in ((3, 0), (9, 0), (3, 9))
               for ss in (5, 20)
               if rtol != tol)


def lever_count(lv):
    """Number of non-default levers: the frozen selection rule prefers the registered default (§7.17)."""
    return int(lv.pc != "PFMG") + int(lv.eta != "EtaConstant") + int(bool(lv.rpc)) + int(lv.tol != "1e-6") \
        + int(bool(lv.rss)) + int(bool(lv.rtol)) + int(lv.mf != 3) + int(bool(lv.rmf)) + int(lv.ss != 5)


def lever_label(lv):
    return ((lv.pc if lv.eta == "EtaConstant" else f"{lv.pc}+{lv.eta[:3]}") + (f"/rec{lv.rpc}" if lv.rpc else "")
            + (f"/recss{lv.rss}" if lv.rss else "") + ("/rectol5" if lv.rtol == "1e-5" else "")
            + (f" mf{lv.mf}" if lv.mf != 3 else "") + (f"/recmf{lv.rmf}" if lv.rmf else "")
            + (f" ss{lv.ss}" if lv.ss != 5 else "") + (" tol5" if lv.tol == "1e-5" else "")
            + (" tol7" if lv.tol == "1e-7" else ""))


def env_for(cell, rung, dx, precond="PFMG", profile="x", eta="EtaConstant", rec_precond="", tol="1e-6",
            rec_substeps=0, rec_tol="", maxfail=3, rec_maxfail=0, substeps=None, tag_substeps=True):
    """The deck environment for one G0 run (profile string only matters for the deck, not the tag).
    PF_NOGW=1 closes the subsurface (FluxConst 0 on every face): the deck's default DirEquilRefPatch
    toe face at 0.2 m head injected 1-2 % of the rain into the dry columns (review G0-1; RC precedent).
    PF_TAG_SUBSTEPS=1: G0 names ss20 realizations `_ss20` (§7.17); `tag_substeps=False` = the legacy name."""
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
        env["PF_SUBSTEPS"] = str(substeps)              # tagged _ss<n> (n != 5) under PF_TAG_SUBSTEPS; suppresses _recss<n> when equal
    if tag_substeps:
        env["PF_TAG_SUBSTEPS"] = "1"
    return env


def tag_for(cell, rung, dx, precond="PFMG", eta="EtaConstant", rec_precond="", tol="1e-6", rec_substeps=0, rec_tol="",
            maxfail=3, rec_maxfail=0, substeps=None, tag_substeps=True):
    """The deck's tag for this realization (`tag_substeps=False`: the pre-§7.17 name with the storm substeps
    untagged, which the report still reads for the legacy summaries)."""
    return rs.tag_for(env_for(cell, rung, dx, precond, eta=eta, rec_precond=rec_precond, tol=tol,
                              rec_substeps=rec_substeps, rec_tol=rec_tol, maxfail=maxfail, rec_maxfail=rec_maxfail,
                              substeps=substeps, tag_substeps=tag_substeps), GRIDS[dx])


def summary_paths(root, cell, rung, dx, lv):
    """[(path, legacy?)] for one lever: the tagged name and, when the storm substeps would be tagged, the
    legacy untagged name too. A legacy file counts for this lever only if its own `substeps` matches."""
    kw = dict(precond=lv.pc, eta=lv.eta, rec_precond=lv.rpc, tol=lv.tol, rec_substeps=lv.rss, rec_tol=lv.rtol,
              maxfail=lv.mf, rec_maxfail=lv.rmf, substeps=lv.ss)
    tagged = os.path.join(root, f"trench_{tag_for(cell, rung, dx, **kw)}.npz")
    legacy = os.path.join(root, f"trench_{tag_for(cell, rung, dx, tag_substeps=False, **kw)}.npz")
    return [(tagged, False)] + ([(legacy, True)] if legacy != tagged else [])


Meters = namedtuple("Meters", "f_edge f_ident books stalled loss f_storm_end f_man meter")


def runoff_fraction(npz):
    """Meters(f_edge, f_identity, books_end_err, stalled, max_step_loss, f_edge_storm_end, f_man, meter).

    f_edge is metered with ParFlow's OWN overland outflow (`overlandsum`, the solver's boundary flux;
    prereg §7.10): it agrees with the water-content identity to 0.00-0.01 % on every 1 m G0 cell, while the
    Manning edge reconstruction the records used at mm-depth ponds over-counts by 0.2-4 % at the 10-19 mm
    ponds of the 1 m hillslope (kept as the cross-check column `f_man`). books = |overlandsum - identity|.
    max_step_loss is the largest single-interval unexplained volume, signed (+ = left unmetered).
    meter: 'overlandsum' (every dump after t=0 has its file), 'overlandsum (legacy: presence not counted)'
    (a pre-§7.17 summary; presence verified by hand for the 30 files of 2026-09-25), 'MISSING' (a dump
    after t=0 had no file: inadmissible, Codex G0-S2-06), or 'manning-fallback' (no overlandsum in the file)."""
    s = fa.analyze_run(npz)
    times = np.asarray(npz["times"], float)
    dx, dy, dz = fa._f(npz, "dx"), fa._f(npz, "dy"), fa._f(npz, "dz")
    nx, ny = np.asarray(npz["x"]).size, np.asarray(npz["y"]).size
    sy = fa._f(npz, "edge_sy") if "edge_sy" in npz else fa._f(npz, "slope_y")
    manning = fa.overland_edge_flux(times, npz["press"], sy, fa._f(npz, "n_man"), dx)
    if "overlandsum" in npz and np.asarray(npz["overlandsum"]).size:
        edge = np.cumsum(np.asarray(npz["overlandsum"], float).sum(axis=(1, 2, 3)))    # a genuine all-zero array is a valid meter
        missing = int(npz["overlandsum_missing"]) if "overlandsum_missing" in npz else -1
        meter = "MISSING" if missing > 0 else ("overlandsum" if missing == 0 else "overlandsum (legacy: presence not counted)")
    else:
        edge, meter = manning, "manning-fallback"       # synthetic / old files without the solver flux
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
    return Meters(f_edge, float(s["frac"]), float(books_err), bool(s["stalled"]), max_step_loss, f_edge_storm_end, f_man, meter)


Verdict = namedtuple("Verdict", "passed status window d21 d32 reason criteria")
NAN = float("nan")


def evaluate(fracs, cell, dx, meter="edge", tol_pp=1.0):
    """The registered verdict for one cell x DX x meter from {rung: f} (admissible realizations only).
    Requires the cell's registered rung set (prereg §2 / §7.17); a null cell is judged as the null control;
    the A4 window is used only when the §7.12 trigger holds on the registered set."""
    reg = registered_rungs(cell, dx)
    have = {k for k in RUNGS if k in fracs and np.isfinite(fracs[k])}
    crit = {"c1_registered_rungs": "NOT_EVALUABLE", "c2_decreasing": "NOT_EVALUABLE", "c3_finest_le_1pp": "NOT_EVALUABLE"}
    missing = [r for r in reg if r not in have]
    if missing:
        crit["c1_registered_rungs"] = "FAIL"
        return Verdict(False, "NOT_EVALUABLE", reg, NAN, NAN,
                       f"missing registered rung(s) {','.join(missing)} of {'/'.join(reg)} at DX {dx:g} m", crit)
    crit["c1_registered_rungs"] = "PASS"
    if cell in NULL_CELLS:
        ntol = NULL_EDGE_TOL if meter == "edge" else NULL_IDENT_TOL
        ok = all(abs(fracs[r]) <= ntol for r in reg)
        crit["null_zero_runoff"] = "PASS" if ok else "FAIL"
        vals = ", ".join(f"f({r}) = {fracs[r]:+.4f}" for r in reg)
        return Verdict(ok, "NULL_CONTROL" if ok else "NOT_CONVERGED", reg, NAN, NAN,
                       f"null control, {meter} meter (|f| <= {ntol:g}): {vals}", crit)
    window, note = reg, ""
    if "A4" in have:
        d_fine = 100.0 * abs(fracs[reg[-1]] - fracs[reg[-2]])
        trigger = d_fine > tol_pp
        if dx == 1.0:                                   # §7.12: "exceeds 1 pp while decreasing"
            trigger = trigger and (100.0 * abs(fracs[reg[1]] - fracs[reg[0]]) > d_fine)
        if trigger:
            window, note = ("A2", "A3", "A4"), " [A4 extension: window A2-A4]"
        else:
            note = f" [A4 present but the §7.12 trigger is not met on {'/'.join(reg)}: A4 unused]"
    if len(window) == 2:
        d32 = 100.0 * abs(fracs[window[1]] - fracs[window[0]])
        ok = d32 <= tol_pp
        crit["c3_finest_le_1pp"] = "PASS" if ok else "FAIL"
        return Verdict(ok, "CONVERGED" if ok else "NOT_CONVERGED", window, NAN, d32,
                       f"two-rung registered set {window[0]}/{window[1]} (c2 not evaluable by registration, §7.17): "
                       f"|{window[1]}-{window[0]}| = {d32:.2f} pp {'<=' if ok else '>'} {tol_pp} pp" + note, crit)
    d21 = 100.0 * abs(fracs[window[1]] - fracs[window[0]])
    d32 = 100.0 * abs(fracs[window[2]] - fracs[window[1]])
    crit["c3_finest_le_1pp"] = "PASS" if d32 <= tol_pp else "FAIL"
    crit["c2_decreasing"] = "PASS" if d21 > d32 else ("PASS (both <= tol, §7.1)" if d21 <= tol_pp else "FAIL")
    if d32 > tol_pp:
        return Verdict(False, "NOT_CONVERGED", window, d21, d32, f"|{window[2]}-{window[1]}| = {d32:.2f} pp > {tol_pp} pp" + note, crit)
    if d21 <= tol_pp:
        return Verdict(True, "CONVERGED", window, d21, d32, "both increments <= tol (§7.1 insensitive cell)" + note, crit)
    if not d21 > d32:
        return Verdict(False, "NOT_CONVERGED", window, d21, d32, "increments not decreasing" + note, crit)
    return Verdict(True, "CONVERGED", window, d21, d32, f"{d21:.2f} then {d32:.2f} pp" + note, crit)


def _wallclock(log_path):
    """(seconds, ranks) from a driver log (`WALLCLOCK_SECONDS=` on the last line; PF_P/PF_Q on the first)."""
    if not os.path.exists(log_path):
        return NAN, 0
    txt = open(log_path, errors="ignore").read()
    m = re.findall(r"WALLCLOCK_SECONDS=([0-9.]+)", txt)
    p = re.search(r"PF_P=(\d+)", txt); q = re.search(r"PF_Q=(\d+)", txt)
    return (float(m[-1]) if m else NAN), (int(p.group(1)) * int(q.group(1)) if p and q else 1)


def runtime_rows(logs_dir, chosen):
    """One row per counted realization: event seconds, phase durations, ranks, storm reuse, and the two
    normalisations (h per simulated day, h per storm-day) DERIVED from them (Codex G0-S2-08). Machine load
    is not logged per run (concurrency in the record §6.6)."""
    rows = []
    for (cell, dx, rung), (base, npz) in sorted(chosen.items()):
        tag = base[len("trench_"):-len(".npz")]
        sec, ranks = _wallclock(os.path.join(logs_dir, f"{tag}.log"))
        if not np.isfinite(sec) and "_mf" in tag:
            # two 0.25 m clay runs were logged under the pre-85d9510 driver's name (`_recss20_mf9` where the deck
            # wrote `_mf9`; record §5 "driver defect"): the log is the same run's, found under that spelling
            sec, ranks = _wallclock(os.path.join(logs_dir, f"{tag.replace('_mf', '_recss20_mf')}.log"))
        sd, te = float(npz["storm_dur"]), float(npz["t_end"])
        src = str(npz["storm_source"]) if "storm_source" in npz else ""
        src_sec = _wallclock(os.path.join(logs_dir, f"{src}.log"))[0] if src else 0.0
        total = sec + (src_sec if src else 0.0)
        rows.append((cell, dx, rung, tag, ranks, sec, src, src_sec, sd, te - sd, total / 3600.0,
                     total / 3600.0 / te, total / 3600.0 / sd))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.expanduser("~/parflow-runs/g0/summaries"))
    ap.add_argument("--logs", default=os.path.expanduser("~/parflow-runs/g0/logs"))
    ap.add_argument("--runtime", action="store_true", help="print the runtime table of the counted realizations")
    args = ap.parse_args()
    print(f"{'cell':>9s} {'dx':>5s} {'rung':>4s} {'lever':>18s} {'frames':>6s} {'stall':>5s} {'f_edge':>7s} "
          f"{'f_ident':>7s} {'books%':>7s} {'loss%':>6s} {'f@storm':>7s} {'f_man':>7s}  meter / file")
    table, fracs, chosen = {}, {}, {}
    for cell in CELLS:
        for dx in GRIDS:
            fr, fi = {}, {}
            fracs[(cell, dx)] = (fr, fi)
            for rung in RUNGS:
                cands, seen, n_found = [], set(), 0
                for lv in LEVERS:
                    for p, legacy in summary_paths(args.root, cell, rung, dx, lv):
                        if not os.path.exists(p) or p in seen:      # a suppressed suffix maps two levers to one file
                            continue
                        npz = fa.load(p)
                        if (int(npz["substeps"]) if "substeps" in npz else 5) != lv.ss:
                            continue                                # another lever's file under this (legacy) name
                        seen.add(p)
                        n_found += 1
                        m = runoff_fraction(npz)
                        label = lever_label(lv) + (" storm<-" if ("storm_source" in npz and str(npz["storm_source"])) else "")
                        print(f"{cell:>9s} {dx:>5.2f} {rung:>4s} {label:>18s} {np.asarray(npz['times']).size:>6d} "
                              f"{str(m.stalled):>5s} {m.f_edge:>7.4f} {m.f_ident:>7.4f} {100*m.books:>7.2f} {100*m.loss:>6.2f} "
                              f"{m.f_storm_end:>7.4f} {m.f_man:>7.4f}  {m.meter} / {os.path.basename(p)}")
                        if not m.stalled and m.books <= BOOKS_TOL and m.meter != "MISSING":
                            cands.append((lever_count(lv), m.books, m.f_edge, m.f_ident, os.path.basename(p), npz))
                if n_found == 0:
                    print(f"{cell:>9s} {dx:>5.2f} {rung:>4s} {'—':>5s}  [pending] trench_{tag_for(cell, rung, dx)}.npz")
                    continue
                if cands:
                    cands.sort(key=lambda c: (c[0], c[1]))           # frozen rule: fewest levers, then lowest books
                    best = cands[0]
                    fr[rung], fi[rung] = best[2], best[3]
                    chosen[(cell, dx, rung)] = (best[4], best[5])
                    print(f"{'':>9s} {'':>5s} {rung:>4s}   selected: {best[4]} ({best[0]} lever(s), books {100*best[1]:.3f} %)")
                    for c in cands[1:]:
                        print(f"{'':>9s} {'':>5s} {'':>4s}   alternative: {c[4]} ({c[0]} lever(s)); spread edge "
                              f"{100*(c[2]-best[2]):+.4f} identity {100*(c[3]-best[3]):+.4f} pp")
            table[(cell, dx)] = (evaluate(fr, cell, dx, "edge"), evaluate(fi, cell, dx, "identity"))
    print("\n-- G0 verdicts (prereg §4 as reconciled by §7.17): a cell x DX passes when BOTH meters are CONVERGED, or "
          "both NULL_CONTROL for the null cell; admitted realizations only (complete, books <= 1 %, meter present) --")
    for (cell, dx), (ve, vi) in table.items():
        both = ve.passed and vi.passed
        print(f"   {cell:>9s} @ DX {dx:.2f} m: {'PASS' if both else 'FAIL'}")
        for name, v in (("edge", ve), ("identity", vi)):
            print(f"      {name:>8s}: {v.status:<13s} window {'/'.join(v.window)}; d21 {v.d21:6.2f} d32 {v.d32:6.2f} pp; {v.reason}")
            print(f"      {'':>8s}  criteria: " + "; ".join(f"{k} {s}" for k, s in v.criteria.items()))
        rungs = [r for r in RUNGS if (cell, dx, r) in chosen]
        print(f"      {'':>8s}  realizations: " + ", ".join(f"{r} = {chosen[(cell, dx, r)][0]}" for r in rungs))
    print("\n-- DX effect, f(0.25 m) - f(1 m) at matching rungs, pp (prereg §5 registered < 2 pp at converged A3) --")
    for cell in CELLS:
        (fr1, fi1), (fr4, fi4) = fracs[(cell, 1.0)], fracs[(cell, 0.25)]
        common = [r for r in RUNGS if r in fr1 and r in fr4]
        if common:
            print(f"   {cell:>9s}: " + "; ".join(f"{r} edge {100*(fr4[r]-fr1[r]):+.2f} identity {100*(fi4[r]-fi1[r]):+.2f}" for r in common))
    if args.runtime:
        print("\n-- runtime of the counted realizations (driver logs): event = the whole run as launched; a reused storm's "
              "source event is added in `total`; normalisations are derived, not measured (G0-S2-08) --")
        print(f"{'cell':>9s} {'dx':>5s} {'rung':>4s} {'ranks':>5s} {'event s':>9s} {'src s':>9s} {'storm d':>7s} {'rec d':>6s} "
              f"{'total h':>8s} {'h/sim-day':>9s} {'h/storm-day':>11s}  tag")
        for cell, dx, rung, tag, ranks, sec, src, src_sec, sd, rd, th, hpd, hps in runtime_rows(args.logs, chosen):
            print(f"{cell:>9s} {dx:>5.2f} {rung:>4s} {ranks:>5d} {sec:>9.1f} {(src_sec if src else 0.0):>9.1f} {sd:>7.2f} {rd:>6.2f} "
                  f"{th:>8.2f} {hpd:>9.2f} {hps:>11.2f}  {tag}" + (f"  (storm <- {src})" if src else ""))


if __name__ == "__main__":
    main()
