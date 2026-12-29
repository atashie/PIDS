"""Package 1 step A: the check runner (stepa_checks.py), the reader (stepa_read.py) and the launcher, on small meshes."""
import hashlib
import json
import os
import re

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
    assert set(rep) == set(sr.CHECK_IDS)
    for cid, r in rep.items():
        assert r["verdict"] in ("pass", "miss"), (cid, r)
        assert r["marks"]["balance_L"]["ok"], (cid, r["marks"]["balance_L"])
        c = r["surface_solve"]                                        # every run reports how its surface solves ended
        assert c["at_aim"] + c["by_round_off"] + c["at_floor"] >= r["steps"] and c["largest_accepted_m"] <= 1e-8, (cid, c)
    assert rep["K1"]["verdict"] == "pass"                            # a level pool on soil stays at rest
    assert rep["K5m"]["info"]["takes_K5_steps"] and rep["K5m"]["verdict"] == "pass"
    assert "not_larger_than_K3a" in rep["K3ah"]["marks"]


def test_registered_reading_refuses_small_runs(small_root):
    rep = sr.checks_report(small_root)                              # no cap record beside these folders
    assert all(r["verdict"] == "not read" for r in rep.values())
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
