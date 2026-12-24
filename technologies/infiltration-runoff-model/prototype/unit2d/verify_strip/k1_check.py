#!/usr/bin/env python3
"""K1's checker for the strip tool (registration d4df945 §5 K1; build addendum §9): each verification run of strip_runs.py's
verify step against §5 and §9's tolerances, fixed here before any of them runs. Writes a JSON (never over one that exists)
with every item and K1_passes; exits non-zero if K1 fails.

  k1_check.py OUT_JSON

(a) regression at the defaults: SS2 and SS5 in full, S1 and the 3-unit rest strips of 68de303, each identical to its archive
    by 68de303 §9.3 (a)'s contract (verify_chain/compare.identity), and K0 (reading_strip/strip_gates.k0); the unit test of
    the built model.py against fa1e52a's is in the suite (b). For SS2 and SS5 also the reviewer's addition (b): the
    summary's site totals against those computed from the files with the start rebuilt, at most 1e-9 L/m apart.
(b) the suite and V1-V7: verify/verify_all.sh completed with exit 0 ("verify done"); the suite carries (a)'s unit test,
    (c) (tests/test_strip_tool_build.py) and (f) (tests/test_strip_open_end.py, test_strip_tool_build.py's meters test),
    and (h)'s material test.
(d) rest, closed, 18 units; (e) the same with the open end; (h) the control, 3 units: each at S = 0.10 with the anchor
    last_nine, the table 0.35 m, no rain, 0.9 d (verify_strip/strip_k1.REST); completed under its cap (K4); the largest
    change of any unknown (cells and surface stores) over every accepted step at most 1e-6 m (series dp_step_max); K0 read
    absolutely; with the open end B_out and B_in each under 1e-3 L/m and the outside potential the start's own, H_N.
(g) drain-down, 3 units: the outside potential H_N and the start's potential H_N + 0.30 m, both computed here from §2.2's
    formula (H_N = 0.35 c - 4.5 S - (N - 9) S), the start's from the saved start and the mesh's coordinates to 1e-12 m; the
    net flow through the open end outward at every accepted step (B_out_step - B_in_step > 0); B = B_out - B_in over 1 L/m
    by the end; K4; K0 read absolutely, with B."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "verify_chain"))
sys.path.insert(0, os.path.join(HERE, "reading_strip"))
sys.path.insert(0, os.path.join(HERE, "verify_strip"))
import case  # noqa: E402
import compare  # noqa: E402
import strip9  # noqa: E402
import strip_gates as sg  # noqa: E402
import read_strip as rs  # noqa: E402
import strip_k1 as k1  # noqa: E402
import strip_runs as sr  # noqa: E402

TOL = dict(rest_dp_step_m=1e-6, open_B_L=1e-3, drain_B_min_L=1.0, start_phi_m=1e-12, site_files_L=1e-9)
SLOPE_ROOT = os.path.expanduser("~/parflow-runs/unit2d_slope")
CHAIN_ARCHIVE = os.path.expanduser("~/parflow-runs/unit2d_chain")
Z_WT = 0.35                                                            # §2.2: the registered table height [m]
S = 0.10
PAIRS = (("loam", "F2"), ("clay", "F1"))
SUITE_ITEMS = {"a unit test": "tests/test_strip_open_end.py::test_with_the_end_closed_the_model_is_fa1e52a_s_bit_for_bit",
               "c": "tests/test_strip_tool_build.py::test_k1c_the_last_nine_units_start_as_the_nine_unit_strip",
               "f": "tests/test_strip_open_end.py; tests/test_strip_tool_build.py::"
                    "test_k1f_the_meters_keep_outward_and_inward_apart_and_the_balances_take_b",
               "h material test": "tests/test_strip_tool_build.py::test_k1h_the_control_has_no_fill_and_no_fill_readings"}


def h_n(n):
    """§2.2: H_N = Phi0 - (N - 9) S with Phi0 = 0.35 c - 4.5 S; the checker's own expression."""
    c = np.sqrt(1.0 - S * S)
    return Z_WT * c - 4.5 * S - (n - 9) * S


def _load(d):
    st = json.load(open(os.path.join(d, "settings.json")))
    s = json.load(open(os.path.join(d, "summary.json")))
    z = np.load(os.path.join(d, "series.npz"))
    return st, s, z


def _construction(st, n, features, z_table, H):
    phases = [list(p) for p in k1.REST]
    bad = []
    for key, want in (("n_units", n), ("slope", S), ("sheet_slope", S), ("anchor", "last_nine"), ("features", features)):
        if st.get(key) != want:
            bad.append(f"{key} {st.get(key)!r} (wanted {want!r})")
    if [list(p) for p in st.get("phases", [])] != phases:
        bad.append("phases")
    if abs(st.get("z_table", np.nan) - z_table) > 1e-12:
        bad.append(f"z_table {st.get('z_table')!r}")
    oh = st.get("open_end_H")
    if (H is None) != (oh is None) or (H is not None and abs(oh - H) > 1e-12):
        bad.append(f"open_end_H {oh!r} (wanted {H!r})")
    return bad


def check_rest(d, n, open_end, features):
    try:
        st, s, z = _load(d)
    except (OSError, ValueError) as e:
        return dict(ok=False, why=str(e))
    bad = _construction(st, n, features, Z_WT, h_n(n) if open_end else None)
    g0, g4 = sg.k0(d), sg.k4(d)
    dp = float(np.max(z["dp_step_max"])) if len(z["dp_step_max"]) else float("nan")
    out = dict(construction=bad, k0=g0, k4=g4, dp_step_max_m=dp, dp_start_max_m=float(np.max(z["dp_start_max"])),
               B_out_L=s.get("B_out_L"), B_in_L=s.get("B_in_L"), steps=s.get("accepted"))
    ok = not bad and g0["ok"] and g0.get("absolute") is True and g4["ok"] and dp <= TOL["rest_dp_step_m"]
    if open_end:
        ok = ok and s["B_out_L"] < TOL["open_B_L"] and s["B_in_L"] < TOL["open_B_L"]
    out["ok"] = bool(ok)
    return out


def check_drain(d):
    try:
        st, s, z = _load(d)
    except (OSError, ValueError) as e:
        return dict(ok=False, why=str(e))
    n = 3
    c = np.sqrt(1.0 - S * S)
    H = h_n(n)
    bad = _construction(st, n, True, Z_WT + k1.DRAIN_RISE / c, H)
    sm = strip9.StripMesh(case.make_mesh(st["unit_mesh"]), st["n_units"])
    u0 = np.load(os.path.join(d, "start.npz"))["u"]
    phi = u0[:sm.ncell] + np.repeat(sm.zc, sm.nx) * c - np.tile(sm.xc, sm.nz) * S
    phis = u0[sm.ncell:] + 3.0 * c - sm.xc * S
    err = float(np.abs(np.concatenate([phi, phis]) - (H + k1.DRAIN_RISE)).max())
    net = z["B_out_step"] - z["B_in_step"]
    inward = int(np.sum(net <= 0.0))
    B = s["B_out_L"] - s["B_in_L"]
    g0, g4 = sg.k0(d), sg.k4(d)
    out = dict(construction=bad, start_phi_err_m=err, inward_steps=inward, steps=int(len(net)), B_L=B, B_out_L=s["B_out_L"],
               B_in_L=s["B_in_L"], k0=g0, k4=g4)
    out["ok"] = bool(not bad and err <= TOL["start_phi_m"] and inward == 0 and len(net) > 0 and B > TOL["drain_B_min_L"]
                     and g0["ok"] and g0.get("absolute") is True and g4["ok"])
    return out


def check_identity(new, ref):
    try:
        ident = compare.identity(new, ref)
    except (OSError, ValueError, KeyError) as e:
        return dict(ok=False, why=str(e))
    g0 = sg.k0(new)
    return dict(identity=ident, k0=g0, ok=bool(ident["identical"] and g0["ok"]))


def check_site_files(d):
    """The reviewer's addition (b): the summary's site totals against those computed from the files with the start rebuilt
    from the recipe (read_strip._site_from_files, as for SS1 and SS4), the largest difference at most 1e-9 L/m."""
    try:
        s, st = json.load(open(os.path.join(d, "summary.json"))), json.load(open(os.path.join(d, "settings.json")))
        a, f = s["site"], rs._site_from_files(d, s, st, rebuild_start=True)
    except (OSError, ValueError, KeyError) as e:
        return dict(ok=False, why=str(e))
    diffs = {k: abs(a[k] - f[k]) for k in f if k != "dW_unit_L"}
    diffs["dW_unit_L"] = float(np.max(np.abs(np.asarray(a["dW_unit_L"]) - np.asarray(f["dW_unit_L"]))))
    m = max(diffs.values())
    return dict(max_diff_L=m, diffs=diffs, start_rebuilt=True, ok=bool(m <= TOL["site_files_L"]))


def check_b(d):
    cap = json.load(open(d.rstrip("/") + ".cap.json")) if os.path.exists(d.rstrip("/") + ".cap.json") else {}
    log = open(d.rstrip("/") + ".log").read() if os.path.exists(d.rstrip("/") + ".log") else ""
    return dict(returncode=cap.get("returncode"), capped=cap.get("capped"), done="verify done" in log,
                ok=bool(cap.get("returncode") == 0 and cap.get("capped") is False and "verify done" in log))


def check_all(out):
    if os.path.exists(out):
        raise SystemExit(f"{out} exists: a written JSON is not rewritten")
    o = {j["name"]: j["out"] for j in sr.jobs("verify")}
    refs = dict(V_a_SS2=os.path.join(SLOPE_ROOT, "SS2_strip_loam_long_F2_S0.1"),
                V_a_SS5=os.path.join(SLOPE_ROOT, "SS5_strip_clay_long_F1_S0.1"),
                V_a_S1=os.path.join(CHAIN_ARCHIVE, "S1_strip_loam_long_F1"),
                **{f"V_a_rest_strip3_{s}_{m}": os.path.join(SLOPE_ROOT, "verify", "rest", f"strip3_{s}_{m}") for s, m in PAIRS})
    res = dict(tolerances=TOL, suite_items=SUITE_ITEMS)
    res["a_regression"] = {k[4:]: check_identity(o[k], ref) for k, ref in refs.items()}
    for code in ("SS2", "SS5"):                                         # the reviewer's addition (b)
        r = res["a_regression"][code]
        r["site_files"] = check_site_files(o[f"V_a_{code}"])
        r["ok"] = bool(r["ok"] and r["site_files"]["ok"])
    res["b_v1_v7"] = check_b(o["V_b_v1_v7"])
    res["d_rest_closed"] = {f"{s}_{m}": check_rest(o[f"V_d_rest_closed_{s}_{m}_N18"], n=18, open_end=False, features=True)
                            for s, m in PAIRS}
    res["e_rest_open"] = {f"{s}_{m}": check_rest(o[f"V_e_rest_open_{s}_{m}_N18"], n=18, open_end=True, features=True)
                          for s, m in PAIRS}
    res["g_drain"] = {f"{s}_{m}": check_drain(o[f"V_g_drain_{s}_{m}_N3"]) for s, m in PAIRS}
    res["h_control_rest"] = {f"{s}_{m}": check_rest(o[f"V_h_control_rest_{s}_{m}_N3"], n=3, open_end=False, features=False)
                             for s, m in PAIRS}
    items = [res["b_v1_v7"]["ok"]] + [v["ok"] for k in ("a_regression", "d_rest_closed", "e_rest_open", "g_drain",
                                                         "h_control_rest") for v in res[k].values()]
    res["K1_passes"] = bool(all(items))
    json.dump(res, open(out, "w"), indent=1, default=float)
    print(f"K1 {'passes' if res['K1_passes'] else 'fails'}")
    return res["K1_passes"]


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    sys.exit(0 if check_all(sys.argv[1]) else 1)
