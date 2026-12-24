"""K1's checker (registration d4df945 §5 K1; build addendum §9), written before the checker: each item's verdict on small
constructed runs (F0, short phases), the settings it requires of each run, and where check_all reads each item."""
import json
import os
import shutil
import sys

import numpy as np
import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "verify_strip"))
import k1_check as kc  # noqa: E402
import strip_k1 as k1  # noqa: E402

SHORT = [("r1", 0.0, 0.01), ("r2", 0.0, 0.01)]


def _cap(d, capped=False):
    json.dump(dict(cap_s=1800.0, wall_s=1.0, capped=capped, returncode=0), open(d + ".cap.json", "w"))
    return d


@pytest.fixture(scope="module")
def runs(tmp_path_factory):
    root = tmp_path_factory.mktemp("k1")
    mp = pytest.MonkeyPatch()
    mp.setattr(k1, "REST", SHORT)
    out = {}
    for name, fn in (("closed", lambda d: k1.rest(d, "loam", "F0", 3, kind="test")),
                     ("open", lambda d: k1.rest(d, "loam", "F0", 3, open_end=True, kind="test")),
                     ("control", lambda d: k1.rest(d, "clay", "F0", 3, features=False, kind="test")),
                     ("drain", lambda d: k1.drain(d, "clay", "F0", kind="test"))):
        d = str(root / name)
        fn(d)
        out[name] = _cap(d)
    mp.undo()
    return out


@pytest.fixture
def short(monkeypatch):
    monkeypatch.setattr(kc.k1, "REST", SHORT)


def _copy(src, dst):
    shutil.copytree(src, dst)
    shutil.copy(src + ".cap.json", dst + ".cap.json")
    return dst


def test_the_tolerances():
    assert kc.TOL == dict(rest_dp_step_m=1e-6, open_B_L=1e-3, drain_B_min_L=1.0, start_phi_m=1e-12, site_files_L=1e-9)


def test_the_site_check_of_a_missing_run_is_a_failure_not_a_crash(tmp_path):
    r = kc.check_site_files(str(tmp_path / "absent"))
    assert not r["ok"] and "why" in r


def test_rest_closed_open_and_control_pass(runs, short):
    assert kc.check_rest(runs["closed"], n=3, open_end=False, features=True)["ok"]
    assert kc.check_rest(runs["open"], n=3, open_end=True, features=True)["ok"]
    assert kc.check_rest(runs["control"], n=3, open_end=False, features=False)["ok"]


def test_rest_fails_on_the_wrong_construction(runs, short):
    assert not kc.check_rest(runs["closed"], n=3, open_end=True, features=True)["ok"]
    assert not kc.check_rest(runs["closed"], n=3, open_end=False, features=False)["ok"]
    assert not kc.check_rest(runs["closed"], n=18, open_end=False, features=True)["ok"]
    assert not kc.check_rest(runs["drain"], n=3, open_end=True, features=True)["ok"]       # not the start's own outside state


def test_rest_fails_on_a_step_change_over_1e_6_m(runs, short, tmp_path):
    d = _copy(runs["closed"], str(tmp_path / "dp"))
    z = dict(np.load(os.path.join(d, "series.npz")))
    z["dp_step_max"] = z["dp_step_max"].copy()
    z["dp_step_max"][1] = 1.01e-6
    np.savez_compressed(os.path.join(d, "series.npz"), **z)
    r = kc.check_rest(d, n=3, open_end=False, features=True)
    assert not r["ok"] and r["dp_step_max_m"] == pytest.approx(1.01e-6)


def test_rest_open_fails_on_b_at_1e_3(runs, short, tmp_path):
    d = _copy(runs["open"], str(tmp_path / "b"))
    s = json.load(open(os.path.join(d, "summary.json")))
    s["B_in_L"] = 1e-3
    json.dump(s, open(os.path.join(d, "summary.json"), "w"))
    assert not kc.check_rest(d, n=3, open_end=True, features=True)["ok"]


def test_rest_fails_when_capped(runs, short, tmp_path):
    d = _copy(runs["closed"], str(tmp_path / "cap"))
    _cap(d, capped=True)
    assert not kc.check_rest(d, n=3, open_end=False, features=True)["ok"]


def test_drain_passes_and_its_start_is_checked_from_coordinates(runs, short):
    r = kc.check_drain(runs["drain"])
    assert r["ok"] and r["B_L"] > 1.0 and r["inward_steps"] == 0 and r["start_phi_err_m"] <= 1e-12


def test_drain_fails_on_an_inward_step_or_too_little_b(runs, short, tmp_path):
    d = _copy(runs["drain"], str(tmp_path / "in"))
    z = dict(np.load(os.path.join(d, "series.npz")))
    z["B_in_step"] = z["B_in_step"].copy()
    z["B_in_step"][3] = z["B_out_step"][3] + 1e-12
    np.savez_compressed(os.path.join(d, "series.npz"), **z)
    r = kc.check_drain(d)
    assert not r["ok"] and r["inward_steps"] == 1
    d = _copy(runs["drain"], str(tmp_path / "small"))
    s = json.load(open(os.path.join(d, "summary.json")))
    s["B_out_L"], s["B_in_L"] = 1.0, 0.0
    json.dump(s, open(os.path.join(d, "summary.json"), "w"))
    assert not kc.check_drain(d)["ok"]                                    # B must be over 1 L/m


def test_drain_fails_with_the_outside_at_the_start_s_own_level(runs, short):
    assert not kc.check_drain(runs["open"])["ok"]


def test_identity_and_k0(runs, tmp_path):
    d = _copy(runs["closed"], str(tmp_path / "same"))
    assert kc.check_identity(d, runs["closed"])["ok"]
    z = dict(np.load(os.path.join(d, "last_accepted.npz")))
    z["u"] = z["u"].copy()
    z["u"][0] += 1e-15
    np.savez(os.path.join(d, "last_accepted.npz"), **z)
    assert not kc.check_identity(d, runs["closed"])["ok"]


def test_v1_v7(tmp_path):
    d = str(tmp_path / "v")
    os.makedirs(d)
    json.dump(dict(returncode=0, capped=False), open(d + ".cap.json", "w"))
    open(d + ".log", "w").write("410 passed\nverify done: x\n")
    assert kc.check_b(d)["ok"]
    open(d + ".log", "w").write("1 failed\n")
    assert not kc.check_b(d)["ok"]


def test_check_all_reads_every_item_where_the_driver_writes_it(tmp_path, monkeypatch):
    import strip_runs as sr
    monkeypatch.setattr(sr, "ROOT", str(tmp_path))
    seen = []
    monkeypatch.setattr(kc, "check_identity", lambda new, ref: seen.append(("a", new, ref)) or dict(ok=True))
    monkeypatch.setattr(kc, "check_b", lambda d: seen.append(("b", d)) or dict(ok=True))
    monkeypatch.setattr(kc, "check_rest", lambda d, **kw: seen.append(("rest", d, kw)) or dict(ok=True))
    monkeypatch.setattr(kc, "check_drain", lambda d: seen.append(("g", d)) or dict(ok=False))
    monkeypatch.setattr(kc, "check_site_files", lambda d: dict(ok=True))
    out = str(tmp_path / "k1.json")
    assert kc.check_all(out) is False
    res = json.load(open(out))
    assert res["K1_passes"] is False and res["g_drain"]["loam_F2"]["ok"] is False
    outs = {j["name"]: j["out"] for j in sr.jobs("verify")}
    got = {x[1] for x in seen}
    assert got == set(outs.values())
    rests = {x[1]: x[2] for x in seen if x[0] == "rest"}
    assert rests[outs["V_d_rest_closed_clay_F1_N18"]] == dict(n=18, open_end=False, features=True)
    assert rests[outs["V_e_rest_open_loam_F2_N18"]] == dict(n=18, open_end=True, features=True)
    assert rests[outs["V_h_control_rest_clay_F1_N3"]] == dict(n=3, open_end=False, features=False)
    refs = {x[1]: x[2] for x in seen if x[0] == "a"}
    assert refs[outs["V_a_SS2"]] == os.path.join(kc.SLOPE_ROOT, "SS2_strip_loam_long_F2_S0.1")
    assert refs[outs["V_a_SS5"]] == os.path.join(kc.SLOPE_ROOT, "SS5_strip_clay_long_F1_S0.1")
    assert refs[outs["V_a_S1"]] == os.path.join(kc.CHAIN_ARCHIVE, "S1_strip_loam_long_F1")
    assert refs[outs["V_a_rest_strip3_clay_F1"]] == os.path.join(kc.SLOPE_ROOT, "verify", "rest", "strip3_clay_F1")
    with pytest.raises(SystemExit):
        kc.check_all(out)                                                  # a written JSON is not rewritten


@pytest.fixture(scope="module")
def rained(tmp_path_factory):
    """A run as the SS2 and SS5 reruns are made: the defaults (anchor today, the table 0.35 m, closed, features), with rain."""
    import strip9
    from solver import Settings
    d = str(tmp_path_factory.mktemp("site") / "r")
    strip9.run(d, "loam", [("storm", 0.5, 0.02), ("rec", 0.0, 0.01)], "F0", "inhouse", 5e-4, Settings(), n_units=3, kind="test",
               slope=0.1, sheet_slope=0.1)
    return _cap(d)


def test_k1a_site_totals_from_files_match_the_summary_with_the_start_rebuilt(rained, tmp_path):
    """The reviewer's addition (b) to §9: for the SS2 and SS5 reruns, the largest difference between the summary's site
    totals and those computed from the files, with the start rebuilt from fa1e52a's recipe (as for SS1 and SS4, which have
    no start.npz), at most 1e-9 L/m."""
    r = kc.check_site_files(rained)
    assert r["ok"] and r["max_diff_L"] <= 1e-9 and r["start_rebuilt"] is True
    assert {"Q_L", "dW_L", "dSurf_L", "F_sum_L", "CI_sum_L", "dW_unit_L"} <= set(r["diffs"])
    d = _copy(rained, str(tmp_path / "z"))
    u = np.load(os.path.join(d, "start.npz"))["u"]
    np.savez(os.path.join(d, "start.npz"), u=np.zeros_like(u))               # start.npz is not read: the start is rebuilt
    assert kc.check_site_files(d)["ok"]
    s = json.load(open(os.path.join(d, "summary.json")))
    s["site"]["dW_unit_L"][2] += 2e-9
    json.dump(s, open(os.path.join(d, "summary.json"), "w"))
    r = kc.check_site_files(d)
    assert not r["ok"] and r["max_diff_L"] == pytest.approx(2e-9, rel=1e-3)


def test_check_all_requires_the_site_check_for_ss2_and_ss5(tmp_path, monkeypatch):
    import strip_runs as sr
    monkeypatch.setattr(sr, "ROOT", str(tmp_path))
    seen = []
    monkeypatch.setattr(kc, "check_identity", lambda new, ref: dict(ok=True))
    monkeypatch.setattr(kc, "check_b", lambda d: dict(ok=True))
    monkeypatch.setattr(kc, "check_rest", lambda d, **kw: dict(ok=True))
    monkeypatch.setattr(kc, "check_drain", lambda d: dict(ok=True))
    monkeypatch.setattr(kc, "check_site_files", lambda d: seen.append(d) or dict(ok=d.endswith("S0.1") and "SS5" not in d))
    res = kc.check_all(str(tmp_path / "k1.json"))
    outs = {j["name"]: j["out"] for j in sr.jobs("verify")}
    assert sorted(seen) == sorted([outs["V_a_SS2"], outs["V_a_SS5"]])
    r = json.load(open(tmp_path / "k1.json"))
    assert r["a_regression"]["SS2"]["ok"] and not r["a_regression"]["SS5"]["ok"] and res is False
