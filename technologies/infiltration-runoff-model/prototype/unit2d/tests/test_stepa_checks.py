"""Package 1 step A: the check runner (stepa_checks.py), the reader (stepa_read.py) and the launcher, on small meshes."""
import hashlib
import json
import os
import re
import shutil

import numpy as np
import pytest
from scipy.integrate import solve_ivp

import curves as cv
import headflow as hf
import mesh as ms
import stepa_checks as sc
import stepa_read as sr
import strip9
from solver import Settings

SMALL = 0.02                                                         # the share of each phase the small runs take


def columns(level):
    dx = np.concatenate([ms.family("F", level).dx] * 9)
    return np.cumsum(dx) - 0.5 * dx, dx


# ---- the cases ----------------------------------------------------------------------------------------------------------
def test_registered_meshes():
    nx = {c: 756 if c.endswith("h") else 378 for c in sc.CHECKS}
    for cid, spec in sc.CHECKS.items():
        u = sc.unit_mesh(spec, 1)
        assert 9 * len(u.dx) == nx[cid] and abs(9 * u.dx.sum() - 9.0) < 1e-12
        assert len(u.dz) == (66 if cid == "K1" else 33)


def test_case_set_ups_and_starts():
    assert set(sc.CHECKS) == set(sr.CHECK_IDS)
    for cid, (S, h_end) in (("K3a", (0.002, 0.030)), ("K3b", (0.0, 0.005)), ("K3c", (0.1, 0.050))):
        assert sr.K3[cid] == (S, h_end)
        for c in (cid, cid + "h"):
            assert sc.CHECKS[c]["slope"] == S and sc.CHECKS[c]["end"] == ("depth", h_end)
    m, sm, u0 = sc.build("K1", level=0)
    H0 = 3.0 * m.cos - 6.0 * 0.1
    assert m.channels and m.end == "closed"
    np.testing.assert_allclose(u0[:m.nc] + m.elev, H0, atol=1e-12)
    np.testing.assert_allclose(u0[m.nc:] + m.elev_s, H0, atol=1e-12)
    assert np.array_equal(m.pond_depth(u0) > 0, sm.xc > 6.0)
    a, sma, ua = sc.build("K5", level=0)
    b, smb, ub = sc.build("K5m", level=0)
    np.testing.assert_array_equal(smb.dx, sma.dx[::-1])
    np.testing.assert_allclose(b.pond_depth(ub), a.pond_depth(ua)[::-1], atol=1e-15)
    np.testing.assert_allclose(a.pond_depth(ua), np.where(sma.xc > 4.5, 0.02, 0.0), atol=1e-15)
    k2, _sm, u2 = sc.build("K2", level=0)
    assert not k2.channels and k2.end == "normal" and k2.pond_depth(u2).max() == 0.0
    np.testing.assert_array_equal(k2.T_top / k2.dxc, k2.T_top[0] / k2.dxc[0])
    assert k2.T_top.max() < 1e-9                                     # sealed
    assert [p[0] for p in sc.CHECKS["K2"]["phases"]] == ["tc", "2tc", "4tc"]
    assert abs(sc.t_c() - 1.780e-3) < 1e-6 and abs(sc.t_c() - sr.tc_exact()) < 1e-15


# ---- the references -----------------------------------------------------------------------------------------------------
def test_gradient_of_depth_inverts_the_face_law():
    assert sr.MANNING == cv.N_MANNING and sr.G0 == 1e-4
    for h in (1e-3, 5e-3, 0.03, 0.05):
        G = sr.gradient_of_depth(h)
        np.testing.assert_allclose(hf.A * h ** (5 / 3) * hf.phi(G, sr.G0), sr.QIN, rtol=1e-12)


def test_backwater_reference():
    xc, _dx = columns(0)
    hn = (sr.QIN * sr.MANNING / np.sqrt(0.002)) ** 0.6              # phi(G) is sqrt(G) for G far above g0 (0.2 % here)
    G = sr.gradient_of_depth(hn)
    assert abs(G - 0.002) < 0.002 * 0.01
    for S, he in sr.K3.values():
        ref = sr.backwater(xc, S, he)
        sol = solve_ivp(lambda u, h: [sr.gradient_of_depth(h[0]) - S], (0.0, 9.0), [he], method="Radau",
                        t_eval=9.0 - xc[::-1], rtol=1e-11, atol=1e-13)
        np.testing.assert_allclose(ref, sol.y[0][::-1], rtol=1e-6)


def test_kinematic_plane_reference():
    tc = sr.tc_exact()
    np.testing.assert_allclose(sr.outflow_exact(tc * (1 - 1e-9)), sr.outflow_exact(tc * (1 + 1e-9)), rtol=1e-7)
    d = 1e-7
    rate = lambda t: (sr.outflow_exact(t + d) - sr.outflow_exact(t - d)) / (2 * d)           # noqa: E731
    np.testing.assert_allclose(rate(2 * tc), 4.5, rtol=1e-6)         # rain times length
    np.testing.assert_allclose(sr.depth_exact(9.0) ** (5 / 3) * np.sqrt(0.1) / sr.MANNING, 4.5, rtol=1e-12)


def test_level_pool_reference_is_at_rest_and_holds_the_rain():
    xc, dx = columns(1)
    h, x0 = sr.level_pool(xc, dx)
    np.testing.assert_allclose((h * dx).sum(), 0.045, rtol=1e-10)
    assert 0.90 < 9.0 - x0 < 1.0 and 0.09 < h[-1] < 0.10
    ps = hf.surface_pressure(h, sr.DELTA)
    q = hf.face_flows(ps, dx, 0.1, sr.DELTA, sr.G0, "closed")[0]
    assert np.abs(q).max() < 1e-6


# ---- the runner and the reader together ---------------------------------------------------------------------------------
@pytest.fixture(scope="module")
def small_root(tmp_path_factory):
    root = tmp_path_factory.mktemp("stepA")
    for cid in sc.CHECKS:
        ref = str(root / "K5") if cid == "K5m" else None
        sc.run(cid, str(root / cid), ref=ref, kind="test", level=0, time_scale=SMALL)
    return str(root)


def test_small_checks_run_and_are_read(small_root):
    rep = sr.checks_report(small_root, registered=False)
    assert set(rep) == set(sr.CHECK_IDS) | {"head"}
    for cid in sr.CHECK_IDS:
        r = rep[cid]
        assert r["verdict"] in ("pass", "miss"), (cid, r)
        assert r["marks"]["balance_L"]["ok"], (cid, r["marks"]["balance_L"])
        c = r["surface_solve"]                                        # every run reports how its surface solves ended
        assert c["at_aim"] + c["by_round_off"] + c["at_floor"] >= r["steps"] and c["largest_accepted_m"] <= 1e-8, (cid, c)
    assert rep["K1"]["verdict"] == "pass"                            # a level pool on soil stays at rest
    assert rep["K5m"]["info"]["takes_K5_steps"] and rep["K5m"]["verdict"] == "pass"
    assert "not_larger_than_K3a" in rep["K3ah"]["marks"]


def test_registered_reading_refuses_small_runs(small_root):
    rep = sr.checks_report(small_root)                              # no cap record beside these folders
    assert all(rep[c]["verdict"] == "not read" for c in sr.CHECK_IDS)
    assert sr.checks_report(small_root + "_none")["K1"]["verdict"] == "not run"


def test_marks_miss(small_root):
    _why, k5 = sr.load_check(small_root, "K5", registered=False)
    level = dict(dx=k5["run"]["dx"], **{"h_t0.1": np.full(len(k5["run"]["dx"]), 0.05)})
    assert sr.eval_K5(level)[0]["depth_from_mean_m"]["ok"]
    level["h_t0.1"][3] += 2e-6
    assert not sr.eval_K5(level)[0]["depth_from_mean_m"]["ok"]
    _why, k5m = sr.load_check(small_root, "K5m", registered=False)
    bad = dict(k5m["run"])
    bad["h_t0.001"] = bad["h_t0.001"] + 2e-6
    marks = sr.eval_K5m(bad, k5["run"])[0]
    assert not marks["mirror_t0.001_m"]["ok"] and marks["mirror_t0.003_m"]["ok"]
    assert sr.eval_K5m(dict(bad, dt=k5["run"]["dt"] + 1e-15), k5["run"])[1]["takes_K5_steps"]           # round-off only
    assert not sr.eval_K5m(dict(bad, dt=k5["run"]["dt"] * 1.001), k5["run"])[1]["takes_K5_steps"]
    _why, k1 = sr.load_check(small_root, "K1", registered=False)
    bad = dict(k1["run"], dp_max=np.array([2e-6]))
    assert not sr.eval_K1(bad)[0]["largest_change_m"]["ok"]
    bad = dict(k1["run"], imb=np.array([6e-5]))
    assert not sr.balance_mark("K1", bad)["ok"] and sr.balance_mark("K1", dict(bad, imb=np.array([4e-5])))["ok"]


# ---- what the reader requires before it judges ----------------------------------------------------------------------------
def copy_of(small_root, tmp_path):
    root = tmp_path / "copy"
    shutil.copytree(small_root, root)
    return root


def edit_json(path, change):
    obj = json.load(open(path))
    change(obj)
    json.dump(obj, open(path, "w"))


def edit_npz(path, change):
    arrays = dict(np.load(path))
    change(arrays)
    np.savez(path, **arrays)


def test_the_registered_set_up_is_the_runners(small_root):
    for cid, spec in sc.CHECKS.items():
        want, end = sr.registered_setup(cid)
        e = spec["end"]
        assert want["slope"] == spec["slope"] and want["surface_end"] == (list(e) if isinstance(e, tuple) else e), cid
        assert want["sealed"] == spec.get("sealed", True) and want["nx"] == 9 * len(sc.unit_mesh(spec, 1).dx), cid
        if cid != "K5m":
            assert want["n_phases"] == len(spec["phases"]) and abs(end - sum(p[2] for p in spec["phases"])) < 1e-12, cid
        st = json.load(open(os.path.join(small_root, cid, "settings.json")))
        for k in ("slope", "surface_end", "sealed"):                 # the form in which a run records them
            assert st[k] == want[k], (cid, k)
        t_end = json.load(open(os.path.join(small_root, cid, "summary.json")))["t_end"]
        assert abs(t_end - SMALL * end) < 1e-9, (cid, t_end)         # a completed run records its end time


def registered_folder(root, cid):
    """A folder that reads as a completed registered run of cid (no results)."""
    want, end = sr.registered_setup(cid)
    d = root / cid
    os.makedirs(d)
    st = dict(want, check=cid, level=1, time_scale=1.0, g0=sr.G0, delta=sr.DELTA, kind="read", surface="head",
              git=dict(head="a" * 40, tree_clean=True, files=[dict(path="x", tracked=True, dirty=False)]))
    json.dump(st, open(d / "settings.json", "w"))
    json.dump(dict(outcome="completed", t_end=end), open(d / "summary.json", "w"))
    json.dump(dict(capped=False, returncode=0, cap_s=sr.CHECK_CAP), open(root / (cid + ".cap.json"), "w"))
    np.savez(d / "run.npz", t=np.array([end]))


@pytest.mark.parametrize("cid, key, value", [
    ("K1", "slope", 0.05), ("K2", "surface_end", "closed"), ("K3b", "surface_end", ["depth", 0.01]), ("K4", "sealed", False),
    ("K3ah", "nx", 378), ("K5", "n_phases", 4), ("K1", "git", dict(head="a" * 40, tree_clean=False, files=[])),
    ("K2h", "git", dict(head="a" * 40, tree_clean=True, files=[dict(path="x", tracked=True, dirty=True)]))])
def test_a_check_run_with_another_set_up_is_not_read(tmp_path, cid, key, value):
    registered_folder(tmp_path, cid)
    assert sr.load_check(str(tmp_path), cid)[0] is None
    edit_json(tmp_path / cid / "settings.json", lambda s: s.__setitem__(key, value))
    assert sr.load_check(str(tmp_path), cid)[0].startswith("not read")


def test_a_check_run_that_ends_elsewhere_is_not_read(tmp_path):
    registered_folder(tmp_path, "K1")
    edit_json(tmp_path / "K1" / "summary.json", lambda s: s.__setitem__("t_end", 0.1 - 2e-9))
    assert sr.load_check(str(tmp_path), "K1")[0].startswith("not read: ended")


def test_checks_of_two_codes_are_not_read(small_root, tmp_path):
    one = sr.checks_report(small_root, registered=False)
    assert len(one["head"]) == 40
    root = copy_of(small_root, tmp_path)
    edit_json(root / "K3c" / "settings.json", lambda s: s["git"].__setitem__("head", "0" * 40))
    two = sr.checks_report(str(root), registered=False)
    assert two["head"] is None and all(two[c]["verdict"] == "not read" for c in sr.CHECK_IDS)


def test_k5m_on_other_steps_is_not_read_whatever_the_marks_say(small_root, tmp_path):
    root = copy_of(small_root, tmp_path)
    edit_npz(root / "K5m" / "run.npz",
             lambda a: a.update({"dt": a["dt"] * 1.001, "h_t0.001": a["h_t0.001"] + 2e-6}))
    r = sr.checks_report(str(root), registered=False)["K5m"]
    assert not r["marks"]["mirror_t0.001_m"]["ok"] and r["verdict"] == "not read" and "steps" in r["why"]


def test_the_halved_rule_gates_the_depth_error_in_metres():
    def rep(rel, m):
        return dict(K3a=dict(verdict="pass", marks={}, info=dict(largest_rel=0.010, largest_m=0.002)),
                    K3ah=dict(verdict="pass", marks={}, info=dict(largest_rel=rel, largest_m=m)))

    r = rep(0.015, 0.001)
    sr.halved_rule(r)
    assert r["K3ah"]["verdict"] == "pass" and r["K3ah"]["info"]["relative_not_larger_than_K3a"] is False
    r = rep(0.005, 0.003)
    sr.halved_rule(r)
    assert r["K3ah"]["verdict"] == "miss" and not r["K3ah"]["marks"]["not_larger_than_K3a"]["ok"]


def test_the_balance_gate_needs_every_value_finite():
    good = dict(domain=0.01, unit=[0.0] * 9, fill=[-0.04] * 9)
    assert sr.balance_gate(good, 9) == (True, 0.04)
    assert sr.balance_gate(dict(good, fill=[0.06] + [0.0] * 8), 9)[0] is False
    nan = float("nan")
    for bad in (dict(good, domain=nan), dict(good, unit=[0.0, nan] + [0.0] * 7), dict(good, fill=[0.0] * 8 + [nan]),
                dict(good, unit=[0.0] * 8), dict(good, fill=[]), dict(good, domain=None), None):
        assert sr.balance_gate(bad, 9) == (False, None), bad


def test_the_fill_limit_is_only_for_a_run_with_fills():
    """Without fills there is no fill cell, so the "fill" item is the intake at the fill's place (strip9), not a balance."""
    w = dict(domain=0.01, unit=[0.02] * 9, fill=[40.6] + [0.0] * 8)
    assert sr.balance_gate(w, 9, fills=False) == (True, 0.02)
    assert sr.balance_gate(w, 9, fills=True) == (False, 40.6)
    assert sr.balance_gate(w, 9) == (False, 40.6)
    assert sr.balance_gate(dict(w, domain=0.06), 9, fills=False)[0] is False
    assert sr.balance_gate(dict(w, unit=[0.06] + [0.0] * 8), 9, fills=False)[0] is False
    for bad in (dict(w, fill=[float("nan")] + [0.0] * 8), dict(w, fill=[])):
        assert sr.balance_gate(bad, 9, fills=False) == (False, None), bad


@pytest.mark.parametrize("features", [True, False])
def test_the_balance_gate_of_a_run_follows_its_settings(tmp_path, features):
    out = str(tmp_path / "run")
    strip9.run(out, "loam", [("storm", 0.5, 0.03)], "F0", "inhouse", 5e-4, Settings(), n_units=2, kind="test",
               slope=0.1, sheet_slope=0.1, anchor="last_nine", surface="head", features=features)
    pset = json.load(open(os.path.join(out, "settings.json")))
    fill = json.load(open(os.path.join(out, "summary.json")))["worst_imbalance_L"]["fill"]
    g, _ = sr.gates_of(out, dict(cap=1800, g0=1e-4), pset, registered=False)
    assert g["balance"], (g["worst_imbalance_L"], fill)
    assert (max(fill) > 0.05) is (not features)                 # the run without fills does record an intake there


# ---- the strip reader ---------------------------------------------------------------------------------------------------
def fake_base(base):
    """A small kinematic partner and a comparison file made from it (its ATS block is the partner's own values)."""
    phases = [("storm", 0.5, 0.03), ("rec", 0.0, 0.01)]
    pdir = os.path.join(base, "partner")
    strip9.run(pdir, "loam", phases, "F0", "inhouse", 5e-4, Settings(), n_units=2, kind="test", slope=0.1,
               sheet_slope=0.1, anchor="last_nine")
    s = json.load(open(os.path.join(pdir, "summary.json")))
    block = dict(site=s["site"], units=sr.chain_read.strip_quantities(pdir),
                 end=sr.chain_read.strip_end(pdir, s["site"]["Q_L"]))
    rec = os.path.join(base, "ats_strip", "record")
    os.makedirs(rec)
    raw = json.dumps(dict(ats=block, comparator=block)).encode()
    open(os.path.join(rec, "cmp.json"), "wb").write(raw)
    spec = dict(soil="loam", fills=True, g0=1e-4, partner="partner", cap=1800,
                cmp=("cmp.json", hashlib.sha256(raw).hexdigest()[:16]))
    return phases, spec


def test_strip_reader(tmp_path):
    base, root = str(tmp_path / "base"), str(tmp_path / "root")
    os.makedirs(root)
    phases, spec = fake_base(base)
    strip9.run(os.path.join(root, "HA1"), "loam", phases, "F0", "inhouse", 5e-4, Settings(), n_units=2, kind="test",
               slope=0.1, sheet_slope=0.1, anchor="last_nine", surface="head")
    r = sr.strip_run("HA1", spec, root, base, registered=False)
    assert r["state"] == "run" and r["gates_pass"], r.get("gates")
    assert r["partner_drift"] == 0.0 and r["largest_up_slope_L_per_d"] >= 0.0
    assert r["surface_solve"]["at_aim"] > 0
    for k in sr.VOLUMES + sr.OTHERS:
        assert r["minus_kinematic"][k] == r["minus_ats"][k]
    assert abs(r["minus_kinematic"]["outlet_end_pct_rain"] - r["minus_kinematic"]["outlet_end"] / 27.0) < 1e-12
    assert not sr.strip_run("HA1", spec, root, base)["gates_pass"]   # no cap record: not completed under the cap
    assert not sr.strip_run("HA1", dict(spec, g0=1e-3), root, base, registered=False)["gates"]["settings_of_partner"]
    table = {rid: spec for rid in sr.STRIP}                          # only HA1 is run
    head = r["head"]
    checks = dict({c: dict(verdict="pass") for c in sr.CHECK_IDS}, head=head)
    same = sr.strip_report(root, checks, base, table, registered=False)
    assert same["head"] == head and same["outcome"].startswith("open") and "minus_ats" in same["runs"]["HA1"]
    other = sr.strip_report(root, dict(checks, head="0" * 40), base, table, registered=False)
    assert other["head"] is None and other["outcome"].startswith("not read") and "HA1" in other["outcome"]
    assert other["runs"]["HA1"]["readings"] == "not read" and "minus_ats" not in other["runs"]["HA1"]
    with pytest.raises(SystemExit):
        sr.load_comparison(dict(spec, cmp=("cmp.json", "0" * 16)), base)
    assert sr.strip_run("HA4", spec, root, base)["state"] == "not run"


def test_channel_effect():
    block = lambda v: {k: v for k in sr.VOLUMES + sr.OTHERS}                                  # noqa: E731
    e = sr.channel_effect(dict(readings=block(5.0), partner=block(4.0), ats=block(3.0)),
                          dict(readings=block(2.0), partner=block(2.0), ats=block(1.0)))
    assert e["head"]["peak"] == 3.0 and e["minus_kinematic"]["peak"] == 1.0 and e["minus_ats"]["peak"] == 1.0


def test_outcome_words():
    checks = {c: dict(verdict="pass") for c in sr.CHECK_IDS}
    good, bad = dict(state="run", gates_pass=True), dict(state="run", gates_pass=False)
    runs = dict(HA2=good, HA1=good, HA4=good, HA3=good, HA2a=bad, HA2b=bad)
    assert sr.outcome_word(checks, runs) == "Step A passed"
    assert sr.outcome_word(checks, dict(runs, HA3=bad)) == "Not established for one soil (clay)"
    assert sr.outcome_word(checks, dict(runs, HA3=bad, HA2=bad)) == "Not established"
    assert sr.outcome_word(checks, dict(runs, HA3=dict(state="not run"))).startswith("open")
    assert sr.outcome_word(dict(checks, K4=dict(verdict="miss")), runs).startswith("a check misses")
    assert sr.outcome_word(dict(checks, K4=dict(verdict="not read")), runs).startswith("Not established")


def test_projection(tmp_path):
    base, root = tmp_path / "base", tmp_path / "root"
    for i, rid in enumerate(("HA2", "HA1", "HA4")):
        for d, wall in ((root / rid, 100.0 * (i + 1)), (base / sr.STRIP[rid]["partner"], 100.0)):
            os.makedirs(d, exist_ok=True)
            json.dump(dict(outcome="completed", wall_s=wall), open(d / "summary.json", "w"))
    p = sr.projection(str(root), str(base))
    assert p["projected_s"] == 1870.0 * 3.0 and p["limit_s"] == 3600.0


def test_launcher_names_and_caps():
    text = open(os.path.join(os.path.dirname(sr.__file__), "stepa_launch.sh")).read()
    for rid, spec in sr.STRIP.items():
        assert re.search(rf"^\s*{rid}\)\s+CAP={spec['cap']};", text, re.M), rid
    line = re.search(r"^\s*(K1\|[^)]*)\)\s+CAP=(\d+);", text, re.M)
    assert float(line.group(2)) == sr.CHECK_CAP
    assert set(line.group(1).split("|")) | {"K5m"} == set(sr.CHECK_IDS)
