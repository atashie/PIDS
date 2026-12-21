#!/usr/bin/env python3
"""J1's checker for the sloped test (registration 68de303 §4 J0, J1; build addendum §9): each verification run against §9's
tolerances, fixed here before any of them runs. Writes a JSON (never over one that exists); exits non-zero on a failed J1.

  check.py all ROOT OUT_JSON     every J1 item under ROOT (the driver's verify folder), under both tolerance sets

Items: (a) regression: N1, N5, N6 at F1 against the trial's archive, the chain C1 unit by unit and the strip S1 against the
chain test's archive, identical by compare.identity (48e5bd2 §9's contract), each with its H0; (b) V1-V7 and the suite
(verify_all.sh completed with exit 0); (d) rest; (f) mirror; (g) relaxation; (i) T1 at S = 0.10 with its transfer check.
(c), (e) and (h) are tests of the suite (tests/test_slope_*.py), run in (b). J0 of every constructed run with no input is
absolute: 1e-6 L/m per metre of domain length.

Amendment 1 (§11, 902b349; Arik's approval of 2026-12-21, set after J1's values were seen): J0 of the no-input runs with
flow, (f) and (g), is 1e-3 L/m, and (g)'s floor is 1e-5 m. Every check is read under both sets, the first-registered
(TOL_REGISTERED) and the amended (TOL_AMENDED); the output carries both verdicts; the exit code is the amended one."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "verify_chain"))
import case  # noqa: E402
import chain9  # noqa: E402
import compare  # noqa: E402

TOL_REGISTERED = dict(rest_dp_m=1e-9, rest_flow_L=1e-8, j0_abs_L_per_m=1e-6, j0_abs_flow_L=1e-6, mirror_dp_m=1e-6,
                      mirror_vol_L=1e-6, relax_floor_m=1e-6, relax_final_m=1e-3)
TOL_AMENDED = dict(TOL_REGISTERED, j0_abs_flow_L=1e-3, relax_floor_m=1e-5)          # §11, after the values were seen
CHAIN_ARCHIVE = os.path.expanduser("~/parflow-runs/unit2d_chain")
UNIT_FLOWS = ("Q", "C", "I", "I_ch", "Xout", "Xin", "Xnet", "runon_applied", "col0")
STRIP_FLOWS = ("C", "I", "Xwall_out", "Xwall_in", "Xbase_out", "Xbase_in", "Xnet", "passed_on", "plane_surf", "plane_sub_pos",
               "plane_sub_neg", "outlet")
MIRROR_VOLS = ("Q", "C", "I", "Xout", "Xin", "Xnet")


def flip_cells(u, nx, nz):
    return np.asarray(u).reshape(nz, nx)[:, ::-1].ravel()


def _absmax(v):
    a = np.abs(np.asarray(v, float))
    return float(a.max()) if a.size else 0.0


def _phases(d):
    return [p[0] for p in json.load(open(os.path.join(d, "settings.json")))["phases"]]


def phi_from_coordinates(p, mesh_name, S):
    """Phi = p + z sqrt(1 - S^2) - x S over the cells, from the mesh's coordinates with the checker's own expression (the
    reviewer's change B: not the model's gravity term)."""
    m = case.make_mesh(mesh_name)
    z, x = np.repeat(m.zc, m.nx), np.tile(m.xc, m.nz)
    return p + z * np.sqrt(1.0 - S * S) - x * S


def relax_verdict(ranges, tol=TOL_REGISTERED):
    """§9 (g): while the range of Phi is over the floor (1e-6 m; amended 1e-5 m) it falls at every sample; once at or under
    the floor it stays there (the solver's tolerance is of that order); and it ends at or under 1e-3 m."""
    fl, steps = tol["relax_floor_m"], []
    for a, b in zip(ranges[:-1], ranges[1:]):
        steps.append(bool(b < a) if a > fl else bool(b <= fl))
    return dict(ok=bool(all(steps) and ranges[-1] <= tol["relax_final_m"]), steps=steps, final_m=float(ranges[-1]))


def check_rest(d, tol=TOL_REGISTERED):
    st = json.load(open(os.path.join(d, "settings.json")))
    s = json.load(open(os.path.join(d, "summary.json")))
    strip = "n_units" in st
    u0 = np.load(os.path.join(d, "start.npz"))["u"]
    names = _phases(d)
    dps = [_absmax(np.load(os.path.join(d, f"state_{n}.npz"))["u"] - u0) for n in names]
    dps.append(_absmax(np.load(os.path.join(d, "last_accepted.npz"))["u"] - u0))
    keys = STRIP_FLOWS if strip else UNIT_FLOWS
    flows = {k: max(_absmax(s["readings"][n][k]) for n in names) for k in keys}
    if not strip:
        flows["bins"] = max(_absmax(s["readings"][n]["bins"]) for n in names)
    w, j0 = s["worst_imbalance_L"], tol["j0_abs_L_per_m"]
    if strip:
        n = st["n_units"]
        j0_ok = w["domain"] <= j0 * n and max(w["unit"]) <= j0 and max(w["fill"]) <= j0
    else:
        j0_ok = w["unit"] <= j0 and w["fill"] <= j0
    out = dict(outcome=s["outcome"], dp_max_m=max(dps), flow_max_L=max(flows.values()), flows_L=flows, worst_imbalance_L=w,
               j0_ok=bool(j0_ok))
    out["ok"] = bool(s["outcome"] == "completed" and out["dp_max_m"] <= tol["rest_dp_m"] and out["flow_max_L"] <= tol["rest_flow_L"]
                     and j0_ok)
    return out


def _j0_flow(s, tol):
    """J0 of a no-input run with flow ((f), (g)): the unit and fill balances within the absolute tolerance."""
    w = s["worst_imbalance_L"]
    return bool(w["unit"] <= tol["j0_abs_flow_L"] and w["fill"] <= tol["j0_abs_flow_L"])


def check_mirror(d, tol=TOL_REGISTERED):
    a_d, b_d = os.path.join(d, "plus"), os.path.join(d, "minus")
    sa, sb = (json.load(open(os.path.join(x, "summary.json"))) for x in (a_d, b_d))
    st = json.load(open(os.path.join(a_d, "settings.json")))
    m = case.make_mesh(st["mesh"])
    nx, nz, nc = m.nx, m.nz, m.ncell
    names = _phases(a_d)
    u0 = np.load(os.path.join(a_d, "start.npz"))["u"]
    dp, dps, moved = [], [], 0.0
    for n in names:
        ua, ub = np.load(os.path.join(a_d, f"state_{n}.npz"))["u"], np.load(os.path.join(b_d, f"state_{n}.npz"))["u"]
        dp.append(_absmax(ua[:nc] - flip_cells(ub[:nc], nx, nz)))
        dps.append(_absmax(ua[nc:] - ub[nc:][::-1]))
        moved = max(moved, _absmax(ua[:nc] - u0[:nc]))
    vols = {k: max(abs(sa["readings"][n][k] - sb["readings"][n][k]) for n in names) for k in MIRROR_VOLS}
    vols["storage"] = max(abs(sum(sa["readings"][n]["regions_change"].values()) - sum(sb["readings"][n]["regions_change"].values()))
                          for n in names)
    out = dict(outcome=[sa["outcome"], sb["outcome"]], steps=[sa["steps"], sb["steps"]], failed=[sa["failed"], sb["failed"]],
               dp_max_m=max(dp), dps_max_m=max(dps), vol_max_L=max(vols.values()), vols_L=vols, moved_m=moved,
               j0_ok=_j0_flow(sa, tol) and _j0_flow(sb, tol), worst_imbalance_L=[sa["worst_imbalance_L"], sb["worst_imbalance_L"]])
    out["ok"] = bool(sa["outcome"] == sb["outcome"] == "completed" and max(dp) <= tol["mirror_dp_m"]
                     and max(dps) <= tol["mirror_dp_m"] and out["vol_max_L"] <= tol["mirror_vol_L"] and out["j0_ok"])
    return out


def check_relax(d, tol=TOL_REGISTERED):
    st = json.load(open(os.path.join(d, "settings.json")))
    s = json.load(open(os.path.join(d, "summary.json")))
    nc = case.make_mesh(st["mesh"]).ncell

    def rng(u):
        phi = phi_from_coordinates(u[:nc], st["mesh"], st["slope"])
        return float(phi.max() - phi.min())
    ranges = [rng(np.load(os.path.join(d, "start.npz"))["u"])]
    ranges += [rng(np.load(os.path.join(d, f"state_{n}.npz"))["u"]) for n in _phases(d)]
    v = relax_verdict(ranges, tol)
    out = dict(outcome=s["outcome"], ranges_m=ranges, verdict=v, j0_ok=_j0_flow(s, tol), worst_imbalance_L=s["worst_imbalance_L"])
    out["ok"] = bool(s["outcome"] == "completed" and v["ok"] and out["j0_ok"])
    return out


def check_t1(d):
    h = compare.h0_with_own_source(d)
    return dict(h0=h, ok=bool(h["ok"]))


def check_regression(root):
    res = {}
    for name in compare.REGRESSION:
        res[name] = dict(identity=compare.identity(os.path.join(root, name), os.path.join(compare.TRIAL, name)),
                         h0=compare.h0_unit(os.path.join(root, name)))
    c1, ref = os.path.join(root, "C1_chain_loam_long_F1"), os.path.join(CHAIN_ARCHIVE, "C1_chain_loam_long_F1")
    res["C1"] = dict(units={f"u{k}": compare.identity(os.path.join(c1, f"u{k}"), os.path.join(ref, f"u{k}")) for k in range(1, 10)},
                     h0=chain9.h0_chain(c1))
    s1 = os.path.join(root, "S1_strip_loam_long_F1")
    res["S1"] = dict(identity=compare.identity(s1, os.path.join(CHAIN_ARCHIVE, "S1_strip_loam_long_F1")), h0=compare.h0_strip(s1))
    ok = all(res[n]["identity"]["identical"] and res[n]["h0"]["ok"] for n in compare.REGRESSION)
    ok = ok and all(v["identical"] for v in res["C1"]["units"].values()) and res["C1"]["h0"]["ok"]
    ok = ok and res["S1"]["identity"]["identical"] and res["S1"]["h0"]["ok"]
    res["ok"] = bool(ok)
    return res


def check_v1_v7(d):
    cap = json.load(open(d.rstrip("/") + ".cap.json"))
    log = open(d.rstrip("/") + ".log").read() if os.path.exists(d.rstrip("/") + ".log") else ""
    return dict(returncode=cap.get("returncode"), capped=cap.get("capped"), done="verify done" in log,
                ok=bool(cap.get("returncode") == 0 and not cap.get("capped") and "verify done" in log))


REST = [("unit", "loam", "F2", 0.0), ("unit", "loam", "F2", 8.0), ("unit", "clay", "F1", 0.0), ("unit", "clay", "F1", 8.0),
        ("strip3", "loam", "F2", 0.0), ("strip3", "clay", "F1", 0.0)]
PAIRS = (("loam", "F2"), ("clay", "F1"))


def rest_name(what, soil, mesh, x0):
    return f"{what}_{soil}_{mesh}" + (f"_x{x0:g}" if what == "unit" else "")


def check_all(root, out):
    """Both verdicts: (a), (b) and (i) have no tolerance that §11 changes; (d), (f) and (g) are read under each set."""
    if os.path.exists(out):
        raise SystemExit(f"{out} exists: a written JSON is not rewritten")
    res = dict(tolerances=dict(registered=TOL_REGISTERED, amended=TOL_AMENDED))
    res["a_regression"] = check_regression(os.path.join(root, "regression"))
    res["b_v1_v7"] = check_v1_v7(os.path.join(root, "v1_v7"))
    res["i_t1"] = {f"T1_{s}_{m}": check_t1(os.path.join(root, "t1", f"T1_{s}_{m}")) for s, m in PAIRS}
    common = [res["a_regression"]["ok"], res["b_v1_v7"]["ok"]] + [v["ok"] for v in res["i_t1"].values()]
    for name, tol in (("registered", TOL_REGISTERED), ("amended", TOL_AMENDED)):
        r = dict(d_rest={rest_name(*x): check_rest(os.path.join(root, "rest", rest_name(*x)), tol) for x in REST},
                 f_mirror={f"{s}_{m}": check_mirror(os.path.join(root, "mirror", f"{s}_{m}"), tol) for s, m in PAIRS},
                 g_relax={f"{s}_{m}": check_relax(os.path.join(root, "relax", f"{s}_{m}"), tol) for s, m in PAIRS})
        r["J1_passes"] = bool(all(common + [v["ok"] for k in ("d_rest", "f_mirror", "g_relax") for v in r[k].values()]))
        res[name] = r
    json.dump(res, open(out, "w"), indent=1, default=float)
    print(f"J1 as first registered: {'passes' if res['registered']['J1_passes'] else 'fails'}; "
          f"as amended (§11): {'passes' if res['amended']['J1_passes'] else 'fails'}")
    return res["amended"]["J1_passes"]


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[1] != "all":
        raise SystemExit(__doc__)
    sys.exit(0 if check_all(sys.argv[2], sys.argv[3]) else 1)
