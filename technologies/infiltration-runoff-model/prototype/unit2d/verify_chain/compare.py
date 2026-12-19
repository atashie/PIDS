#!/usr/bin/env python3
"""The chain package's verification readers (registration 48e5bd2 §2.2, §2.5, §4 H0, H1). Each writes a JSON (never over
one that exists) and exits non-zero on a failed verdict.

  compare.py regression NEW_ROOT OUT_JSON   N1, N5, N6 at F1 against the trial's archive: identical, nothing excluded but
                                            the run's wall time, costs, timestamps and kind; and H0
  compare.py t1 NEW_ROOT OUT_JSON           unitrun with the trial's feed against N1 and N5 at F1: identical; and H0
  compare.py t2 NEW_ROOT OUT_JSON           the nine replayed units against B_loam_long (H1), and H0 per unit
  compare.py t3 STRIP_DIR OUT_JSON          the ParFlow-like strip against strip_loam_long (H1), and the strip's H0
"""
import csv
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "parflow", "cases"))
import chain_read as cr  # noqa: E402

TRIAL = os.path.expanduser("~/parflow-runs/unit2d/N")
CASCADE = os.path.expanduser("~/parflow-runs/unitcascade/B_loam_long")
STRIP_PF = os.path.expanduser("~/parflow-runs/unitcell/strip_loam_long")
ENV_KEYS = {"wall_s", "cost", "ended", "kind", "checkpoints", "source"}
REGRESSION = ("N1_loam_unit_long_fed_F1", "N5_clay_unit_long_fed_F1", "N6_clay_unit_long_unfed_F1")


def align_to_phase_ends(edges, rates, phase_ends, tol=1e-12):
    """Set every source step end within tol of a phase end to that phase end; rescale the rates of the two steps that share
    it so that every step keeps its volume. An end further off than tol but within 1e-6 d is refused (not rounding); an end
    further off still is a source step that spans the phase end, which the transfer allows (the receiver splits it)."""
    e = [float(x) for x in edges]
    vol = list(np.array(rates, float) * np.diff(np.concatenate([[0.0], e])))
    moved = 0
    for pe in phase_ends:
        j = int(np.argmin(np.abs(np.array(e) - pe)))
        d = abs(e[j] - pe)
        if 0.0 < d <= tol:
            e[j] = pe
            moved += 1
        elif tol < d <= 1e-6:                                         # rounding beyond any float sum: refused
            raise ValueError(f"source end {e[j]!r} is {d:.3g} d from the phase end {pe!r}")
    dur = np.diff(np.concatenate([[0.0], e]))
    if np.any(dur <= 0):
        raise ValueError("alignment made a step of no length")
    return e, list(np.array(vol) / dur), moved


def _npz_equal(a, b):
    za, zb = np.load(a), np.load(b)
    if set(za.files) - set(zb.files):
        return False, sorted(set(za.files) - set(zb.files))
    bad = [k for k in za.files if not np.array_equal(za[k], zb[k])]
    return not bad, bad


def identity(new, ref):
    """Every saved state array (the failed iterate too, where either run has one), every step (all columns), every series
    array and every reading and summary value of the archived run `ref`, compared exactly with `new`; extra fields in `new`
    are allowed (unitrun adds q_out, qin)."""
    res = {}
    for f in sorted(x for x in os.listdir(ref) if x.startswith("state_")) + ["last_accepted.npz", "series.npz"]:
        ok, bad = _npz_equal(os.path.join(ref, f), os.path.join(new, f))
        res[f] = dict(equal=ok, differ=bad)
    fa, fb = (os.path.join(d, "failed_iterate.npz") for d in (ref, new))    # the reviewer's addition c
    if os.path.exists(fa) or os.path.exists(fb):
        if os.path.exists(fa) and os.path.exists(fb):
            ok, bad = _npz_equal(fa, fb)
            res["failed_iterate.npz"] = dict(equal=ok, differ=bad)
        else:
            res["failed_iterate.npz"] = dict(equal=False, differ=["present in one run only"])
    sa = list(csv.DictReader(open(os.path.join(ref, "steps.csv"))))
    sb = list(csv.DictReader(open(os.path.join(new, "steps.csv"))))
    cols = list(sa[0]) if sa else []
    res["steps.csv"] = dict(equal=len(sa) == len(sb) and all(x[c] == y[c] for x, y in zip(sa, sb) for c in cols),
                            rows=len(sa), columns=cols)
    ja, jb = (json.load(open(os.path.join(d, "summary.json"))) for d in (ref, new))
    keys = [k for k in ja if k not in ENV_KEYS]
    diff = [k for k in keys if ja[k] != jb.get(k)]
    res["summary.json"] = dict(equal=not diff, compared=keys, differ=diff, excluded=sorted(ENV_KEYS & set(ja)))
    res["identical"] = all(v["equal"] for k, v in res.items() if isinstance(v, dict))
    return res


def h0_unit(run_dir, source=None):
    """H0 for one unit: the unit's and the fill's balance within 0.1 % of its rain plus run-on; the transfer when it has a
    source (edges, step volumes)."""
    s = json.load(open(os.path.join(run_dir, "summary.json")))
    den = s["rain_L"] + s["runon_L"]
    w = s["worst_imbalance_L"]
    out = dict(outcome=s["outcome"], unit_L=w.get("unit"), fill_L=w.get("fill"), denom_L=den,
               ok=bool(s["outcome"] == "completed" and w.get("unit") is not None and w.get("fill") is not None
                       and np.isfinite(w["unit"]) and np.isfinite(w["fill"]) and w["unit"] <= 1e-3 * den and w["fill"] <= 1e-3 * den))
    if source is not None:
        ser = np.load(os.path.join(run_dir, "series.npz"))
        t = cr.transfer_check(source[0], source[1], ser["t"], ser["runon_applied"])
        out["transfer"] = t
        out["ok"] = out["ok"] and t["ok"]
    return out


def h0_with_own_source(run_dir):
    """H0 for a unit fed by a series: its balances and the transfer against the source it was given (its source.npz)."""
    z = np.load(os.path.join(run_dir, "source.npz"))
    return h0_unit(run_dir, (z["edges"], z["rates"] * np.diff(np.concatenate([[0.0], z["edges"]]))))


def h0_strip(strip_dir):
    s = json.load(open(os.path.join(strip_dir, "summary.json")))
    w = s["worst_imbalance_L"]
    den_u = [a + b for a, b in zip(s["unit_rain_L"], s["unit_gross_in_L"])]
    units = [dict(unit=k + 1, unit_L=w["unit"][k], fill_L=w["fill"][k], denom_L=den_u[k],
                  ok=bool(w["unit"][k] <= 1e-3 * den_u[k] and w["fill"][k] <= 1e-3 * den_u[k])) for k in range(len(den_u))]
    dom_ok = w["domain"] <= 1e-3 * s["rain_L"]
    return dict(outcome=s["outcome"], domain_L=w["domain"], rain_L=s["rain_L"], domain_ok=bool(dom_ok), units=units,
                ok=bool(s["outcome"] == "completed" and dom_ok and all(u["ok"] for u in units)))


def _read_run(path):
    import unitcell_read as ur
    return ur.read_run(path)


def main(what, root, out):
    if os.path.exists(out):
        raise SystemExit(f"{out} exists: a written JSON is not rewritten")
    res = {}
    if what == "regression":
        for name in REGRESSION:
            res[name] = dict(identity=identity(os.path.join(root, name), os.path.join(TRIAL, name)),
                             h0=h0_unit(os.path.join(root, name)))
        ok = all(v["identity"]["identical"] and v["h0"]["ok"] for v in res.values())
    elif what == "t1":
        for soil, name in (("loam", "N1_loam_unit_long_fed_F1"), ("clay", "N5_clay_unit_long_fed_F1")):
            new = os.path.join(root, f"T1_{soil}_F1")
            # H0 with the transfer against the run's own source (Codex's read of the record draft, 2026-12-19)
            res[soil] = dict(identity=identity(new, os.path.join(TRIAL, name)), h0=h0_with_own_source(new))
        ok = all(v["identity"]["identical"] and v["h0"]["ok"] for v in res.values())
    elif what == "t2":
        ok = True
        for k in range(1, 10):
            d = os.path.join(root, f"u{k}")
            R = _read_run(os.path.join(CASCADE, f"B_loam_long_u{k}"))
            ref = cr.archive_units(R, kind="unit")[0]
            src = None
            if k > 1:
                z = np.load(os.path.join(d, "source.npz"))
                src = (z["edges"], z["rates"] * np.diff(np.concatenate([[0.0], z["edges"]])))
            h1 = cr.compare_h1(cr.unit_quantities(d), ref)
            h0 = h0_unit(d, src)
            res[f"u{k}"] = dict(h1=h1, h0=h0)
            ok = ok and h1["ok"] and h0["ok"]
        R9 = _read_run(os.path.join(CASCADE, "B_loam_long_u9"))
        ref_end = cr.archive_end(R9)
        mine = cr.unit_end(os.path.join(root, "u9"), ref_final_L=ref_end["final_L"])
        res["end"] = cr.compare_h1(mine, {k: v for k, v in ref_end.items() if k != "final_L"})
        ok = ok and res["end"]["ok"]
    elif what == "t3":
        R = _read_run(STRIP_PF)
        refs = cr.archive_units(R, kind="strip")
        mine = cr.strip_quantities(root)
        ok = True
        for k in range(9):
            res[f"u{k + 1}"] = dict(h1=cr.compare_h1(mine[k], refs[k]))
            ok = ok and res[f"u{k + 1}"]["h1"]["ok"]
        ref_end = cr.archive_end(R)
        res["end"] = cr.compare_h1(cr.strip_end(root, ref_final_L=ref_end["final_L"]), {k: v for k, v in ref_end.items() if k != "final_L"})
        res["h0"] = h0_strip(root)
        ok = ok and res["end"]["ok"] and res["h0"]["ok"]
    else:
        raise SystemExit(__doc__)
    res["passes"] = bool(ok)
    json.dump(res, open(out, "w"), indent=1, default=float)
    print(f"{what}: passes {ok}")
    return ok


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    sys.exit(0 if main(*sys.argv[1:]) else 1)
