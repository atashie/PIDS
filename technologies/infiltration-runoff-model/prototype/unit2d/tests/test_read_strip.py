"""The strip tool's reader (registration d4df945 §4, §5, parts A-E; build addendum §9), written before the reader: the site
totals (from the summary, or from the files for an archived run), the comparison contract (e = |a - b| / mark(b) over every
unit and the end, the comparator's final for crossings), K2 and K3 with K3's saved step, the reach, parts C, D and E only
on two valid runs, the costs, log2 wall ratios, the outcome per soil, and where read_all reads each run."""
import csv
import json
import math
import os
import shutil
import sys

import numpy as np
import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "reading_strip"))
import read_strip as rs  # noqa: E402
import strip_gates as sg  # noqa: E402

import chain_gates as cg  # noqa: E402
from solver import Settings  # noqa: E402
import strip9  # noqa: E402

PH = [("storm", 0.5, 0.02), ("rec", 0.0, 0.01)]


def _run(root, name, n=3, dt=None, cap=600.0, anchor="last_nine", **kw):
    d = str(root / name)
    st = Settings() if dt is None else Settings(dt_max=dt)
    strip9.run(d, "loam", PH, "F0", "inhouse", 5e-4, st, n_units=n, kind="test", slope=0.1, sheet_slope=0.1,
               anchor=anchor, **kw)
    json.dump(dict(cap_s=cap, wall_s=2.0, capped=False, returncode=0, maxrss_bytes=1000), open(d + ".cap.json", "w"))
    return d


@pytest.fixture(scope="module")
def runs(tmp_path_factory):
    root = tmp_path_factory.mktemp("rs")
    return dict(base=_run(root, "base"), half=_run(root, "half", dt=0.00125), open=_run(root, "open", open_end=True),
                control=_run(root, "control", features=False), low=_run(root, "low", z_table=0.15),
                low_control=_run(root, "low_control", z_table=0.15, features=False), five=_run(root, "five", n=5),
                today=_run(root, "today", anchor="today"))


def _copy(src, dst):
    shutil.copytree(src, dst)
    shutil.copy(src + ".cap.json", dst + ".cap.json")
    return dst


def _edit(d, fn):
    p = os.path.join(d, "summary.json")
    s = json.load(open(p))
    fn(s)
    json.dump(s, open(p, "w"))


def test_site_totals_from_the_summary_and_from_the_files_agree(runs, tmp_path):
    for name in ("today", "open", "control"):
        a = rs.site_totals(runs[name])
        d = _copy(runs[name], str(tmp_path / name))
        _edit(d, lambda s: s.pop("site"))
        os.remove(os.path.join(d, "start.npz"))
        st = json.load(open(os.path.join(d, "settings.json")))
        for k in ("anchor", "x0", "z_table", "open_end_H", "features"):     # an archived run's settings (fa1e52a)
            st.pop(k)
        if name == "today":                                                 # fa1e52a's start: x0 = 0, the table 0.35 m
            json.dump(st, open(os.path.join(d, "settings.json"), "w"))
            b = rs.site_totals(d)
            for k in ("rain_L", "Q_L", "dW_L", "dSurf_L", "B_L", "F_sum_L", "CI_sum_L"):
                assert b[k] == pytest.approx(a[k], rel=1e-12, abs=1e-12), k
            assert np.allclose(b["dW_unit_L"], a["dW_unit_L"], rtol=1e-12, atol=1e-12) and b["source"] == "files"
        assert a["source"] == "summary"
        for k in ("Q_L", "dW_L", "dSurf_L", "B_L"):
            assert a[f"{k}_share"] == pytest.approx(a[k] / a["rain_L"])


def test_an_archived_run_is_valid_through_k5_with_its_computed_site_totals(runs, tmp_path):
    d = _copy(runs["base"], str(tmp_path / "arch"))
    _edit(d, lambda s: s.pop("site"))
    assert not sg.k5(d)["ok"]
    assert rs.run_valid(d)["ok"]


def test_the_comparison_contract(runs, tmp_path):
    b = runs["base"]
    a = _copy(b, str(tmp_path / "a"))
    sb = json.load(open(os.path.join(b, "summary.json")))
    F = sb["readings"]["rec"]["F"][1]

    def bump(s):
        s["readings"]["rec"]["F"][1] = F + 1.0
        s["units"][2]["psi_b_max"] += 0.004
    _edit(a, bump)
    e = rs.pair_e(a, b)
    assert e["u2 F@end"] == pytest.approx(1.0 / max(0.02 * abs(F), 0.5))
    assert e["u3 psi_b_max"] == pytest.approx(0.8)
    n = 3
    assert len([k for k in e if k.startswith("u")]) == n * len(cg.required_unit_keys(rs.READINGS))
    assert all(f"u{k} t95" in e for k in range(1, n + 1))
    ends = [k for k in e if k.startswith("end")]
    assert set(ends) <= {"end outlet@storm", "end outlet@end", "end peak", "end t10", "end t50", "end t90"}


def test_crossings_are_read_against_the_comparator_s_final(runs):
    a, b = runs["half"], runs["base"]
    fb = rs.cr.strip_end(b)["final_L"]
    ea = rs.cr.strip_end(a, ref_final_L=fb)
    eb = rs.cr.strip_end(b, ref_final_L=fb)
    e = rs.pair_e(a, b)
    if "end t50" in e:
        assert e["end t50"] == pytest.approx(cg._e("t50", ea["t50"], eb["t50"]))


def test_k2_and_k3_thresholds_and_k3_s_saved_step(runs, tmp_path):
    b = runs["base"]
    a = _copy(b, str(tmp_path / "a"))
    _edit(a, lambda s: s["units"][0].update(psi_b_max=s["units"][0]["psi_b_max"] + 0.004))      # e = 0.8
    k2 = rs.k2(a, b)
    assert k2["ok"] and k2["over"] == {}
    k3 = rs.k3(a, b)
    assert not k3["ok"] and "u1 psi_b_max" in k3["over"] and not k3["step_ok"]            # saved step 0.0025, not 0.00125
    k3h = rs.k3(runs["half"], b)
    assert k3h["step_ok"] and k3h["test_dt_max"] == 0.00125
    _edit(a, lambda s: s["units"][0].update(psi_b_max=s["units"][0]["psi_b_max"] + 0.002))      # e = 1.2
    assert not rs.k2(a, b)["ok"] and "u1 psi_b_max" in rs.k2(a, b)["over"]


def test_a_missing_reading_fails_the_comparison(runs, tmp_path):
    b = runs["base"]
    a = _copy(b, str(tmp_path / "m"))
    _edit(a, lambda s: s["units"][1].pop("t95"))
    assert math.isinf(rs.pair_e(a, b)["u2 t95"]) and not rs.k2(a, b)["ok"]


@pytest.mark.parametrize("over,n,want", [([], 5, 0), ([5], 5, 1), ([3, 5], 5, 3), ([1], 5, 5), ([4], 9, 6), ([2, 9], 36, 35)])
def test_the_reach(over, n, want):
    e = {f"u{k} {key}": (1.5 if k in over and key == "F@end" else 0.5) for k in range(1, n + 1) for key in ("F@end", "t95")}
    e["end peak"] = 9.0                                                     # the end's readings are reported apart
    assert rs.reach(e, n) == want


def test_part_c_needs_two_valid_runs_and_gives_e_reach_totals_and_b(runs, tmp_path):
    r = rs.part_c(runs["open"], runs["base"])
    assert r["compared"] and set(r) >= {"e", "reach", "end_e", "site_open", "site_closed", "B_out_L", "B_in_L", "B_L"}
    assert 0 <= r["reach"] <= 3 and all(k.startswith("end") for k in r["end_e"])
    bad = _copy(runs["open"], str(tmp_path / "bad"))
    json.dump(dict(cap_s=600.0, wall_s=600.0, capped=True, returncode=-9), open(bad + ".cap.json", "w"))
    r = rs.part_c(bad, runs["base"])
    assert not r["compared"] and "invalid" in r["why"] and "e" not in r and "reach" not in r
    r = rs.part_c(str(tmp_path / "absent"), runs["base"])
    assert not r["compared"] and "missing" in r["why"]


def test_part_d_differences_and_outlets(runs):
    r = rs.part_d(runs["base"], runs["control"])
    f, c = rs.site_totals(runs["base"]), rs.site_totals(runs["control"])
    assert r["compared"]
    for k in ("Q_L", "dW_L", "dSurf_L"):
        assert r["difference"][k] == pytest.approx(f[k] - c[k]) and r["difference"][f"{k}_share"] == pytest.approx((f[k] - c[k]) / f["rain_L"])
    for side in ("features", "control"):
        assert set(r["outlet"][side]) >= {"peak", "t10", "t50", "t90"}
        assert len(r["dW_unit_L"][side]) == 3
    assert r["outlet"]["features"]["t50"] == pytest.approx(rs.cr.strip_end(runs["base"])["t50"])          # own final


def test_part_e(runs):
    r = rs.part_e(runs["low"], runs["base"], runs["low_control"], runs["control"])
    assert r["compared_totals"] and r["compared_effects"]
    assert r["effect_low"]["Q_L"] == pytest.approx(rs.site_totals(runs["low"])["Q_L"] - rs.site_totals(runs["low_control"])["Q_L"])
    assert r["effect_registered"]["Q_L"] == pytest.approx(rs.site_totals(runs["base"])["Q_L"] - rs.site_totals(runs["control"])["Q_L"])


def test_the_costs(tmp_path):
    d = str(tmp_path / "c")
    os.makedirs(d)
    rows = [dict(t=0.001, dt=0.001, ok=1, iters=3, reason="", ptc_iters=""),
            dict(t=0.001, dt=0.002, ok=0, iters=20, reason="newton: no convergence", ptc_iters="5"),
            dict(t=0.003, dt=0.002, ok=1, iters=6, reason="", ptc_iters="4"),
            dict(t=0.0055, dt=0.0025, ok=1, iters=2, reason="", ptc_iters="")]
    with open(os.path.join(d, "steps.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    json.dump(dict(accepted=3, failed=1, failed_by_reason={"newton": 1}, smallest_step_after_failure=0.002, fallback_uses=2,
                   outcome="completed"), open(os.path.join(d, "summary.json"), "w"))
    json.dump(dict(cells=500, n_units=3), open(os.path.join(d, "settings.json"), "w"))
    json.dump(dict(wall_s=12.5, maxrss_bytes=2 ** 30), open(d + ".cap.json", "w"))
    c = rs.costs(d)
    assert (c["wall_s"], c["cells"], c["accepted"], c["failed"], c["maxrss_bytes"]) == (12.5, 500, 3, 1, 2 ** 30)
    assert c["share_steps_over_half"] == pytest.approx(2 / 3) and c["share_time_over_half"] == pytest.approx(0.0045 / 0.0055)
    assert (c["fallback_accepted"], c["fallback_all"]) == (1, 2)
    assert (c["iters_accepted"], c["iters_all"]) == (11, 31) and c["smallest_step_after_failure"] == 0.002


def test_log2_wall_ratios():
    r = rs.log2_ratios(dict(SS2=600.0, B1=1700.0, B3=4800.0, SS5=None, B2=5000.0, B4=None, SS1=620.0, B5=5000.0))
    # the reviewer's ruling 13: at 2 % the figure is the ratio over two doublings (9 to 36), not an 18-to-36 exponent
    assert r["loam"]["9_to_36_over_two_doublings_2pct"] == pytest.approx(math.log2(5000 / 620))
    assert r["clay"]["9_to_36_over_two_doublings_2pct"] is None and "9_to_36_at_2pct" not in r["loam"]
    assert r["loam"]["9_to_18"] == pytest.approx(math.log2(1700 / 600)) and r["loam"]["18_to_36"] == pytest.approx(math.log2(4800 / 1700))
    assert r["clay"]["9_to_18"] is None and r["clay"]["18_to_36"] is None


@pytest.mark.parametrize("k1,valid,k2,k3,want", [
    (False, True, True, True, "Verification failed"),
    (True, False, True, True, "Incomplete"),
    (True, False, False, False, "Incomplete"),
    (True, True, False, True, "Mesh or step dependence not excluded"),
    (True, True, True, False, "Mesh or step dependence not excluded"),
    (True, True, None, True, "Incomplete"),
    (True, True, True, True, "Qualified for the first version")])
def test_the_outcome_per_soil(k1, valid, k2, k3, want):
    v = {c: dict(ok=valid if c == "B5" else True) for c in rs.SOIL_RUNS["loam"]}
    assert rs.soil_outcome(k1, v, k2, k3)["outcome"] == want


def test_the_soil_runs():
    assert rs.SOIL_RUNS == dict(loam=["A1", "A3", "B1", "B3", "B5"], clay=["A2", "A4", "B2", "B4", "B6"])
    assert rs.K2_PAIRS == dict(loam=("A1", "SS2"), clay=("SS5", "A2")) and rs.K3_PAIRS == dict(loam=("A3", "SS2"), clay=("A4", "SS5"))
    assert rs.C_PAIRS == dict(loam_9=("C1", "SS2"), clay_9=("C2", "SS5"), loam_36=("C3", "B3"), clay_36=("C4", "B4"))
    assert rs.D_PAIRS == dict(loam_10=("SS2", "D1"), clay_10=("SS5", "D2"), loam_2=("SS1", "D3"), clay_2=("SS4", "D4"))
    assert rs.E_SETS == dict(loam=("E1", "SS2", "E3", "D1"), clay=("E2", "SS5", "E4", "D2"))


def test_where_each_run_is_read(monkeypatch, tmp_path):
    import strip_runs as sr
    monkeypatch.setattr(sr, "ROOT", str(tmp_path))
    v = {j["name"]: j["out"] for j in sr.jobs("verify")}
    assert rs.run_dir("SS2") == v["V_a_SS2"] and rs.run_dir("SS5") == v["V_a_SS5"]
    assert rs.run_dir("SS1") == os.path.join(rs.SLOPE_ROOT, "SS1_strip_loam_long_F2_S0.02")
    assert rs.run_dir("SS4") == os.path.join(rs.SLOPE_ROOT, "SS4_strip_clay_long_F1_S0.02")
    assert rs.run_dir("B3") == os.path.join(str(tmp_path), sr.run_name("B3"))


def test_read_all_needs_k1_s_regression_for_the_comparators_and_writes_once(monkeypatch, tmp_path):
    k1 = str(tmp_path / "k1.json")
    json.dump(dict(K1_passes=False, a_regression=dict(SS2=dict(ok=True), SS5=dict(ok=True))), open(k1, "w"))
    monkeypatch.setattr(rs, "run_dir", lambda code: str(tmp_path / code))
    out = str(tmp_path / "r.json")
    res = rs.read_all(out, k1)
    assert res["outcomes"] == dict(loam="Verification failed", clay="Verification failed")
    with pytest.raises(SystemExit):
        rs.read_all(out, k1)
    json.dump(dict(K1_passes=True, a_regression=dict(SS2=dict(ok=True), SS5=dict(ok=True))), open(k1, "w"))
    res = rs.read_all(str(tmp_path / "r2.json"), k1)
    assert res["outcomes"] == dict(loam="Incomplete", clay="Incomplete")
    assert set(res["incomplete_runs"]["loam"]) == {"A1", "A3", "B1", "B3", "B5"}
    assert all(not res["part_c"][k]["compared"] for k in rs.C_PAIRS)


def test_the_saved_data_contract_is_reported(runs, tmp_path):
    """§4: the settings (anchor, table height, open end, features, largest step), the start, every phase-end state, the step
    table, the series (with the open end its per-step B_out and B_in): reported per run, a missing item named."""
    r = rs.saved(runs["open"])
    assert r["ok"] and r["missing"] == []
    d = _copy(runs["open"], str(tmp_path / "s"))
    os.remove(os.path.join(d, "state_storm.npz"))
    st = json.load(open(os.path.join(d, "settings.json")))
    st.pop("z_table")
    json.dump(st, open(os.path.join(d, "settings.json"), "w"))
    r = rs.saved(d)
    assert not r["ok"] and set(r["missing"]) == {"state_storm.npz", "settings z_table"}
