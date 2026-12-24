"""The strip tool's driver (registration d4df945 §3, §5 K1, §7 rules 4-6, §8), written before the driver: the 22 runs of §3
with their order, caps and table projections; the commands; the refitted projections; rule 4's three launch conditions;
rule 6's dependencies; rule 5's stop on K0; the budgets; the K1 verification jobs; one attempt per run."""
import json
import os

import pytest

import strip_runs as sr


def _arg(cmd, flag):
    return cmd[cmd.index(flag) + 1]


TABLE = [("A1", "A", "loam", "F1", 9, 0.10, "", 130), ("A3", "A", "loam", "F2", 9, 0.10, "dt0.5", 1230),
         ("D1", "D", "loam", "F2", 9, 0.10, "control", 620), ("D2", "D", "clay", "F1", 9, 0.10, "control", 1870),
         ("D3", "D", "loam", "F2", 9, 0.02, "control", 620), ("D4", "D", "clay", "F1", 9, 0.02, "control", 1770),
         ("E1", "E", "loam", "F2", 9, 0.10, "low", 620), ("E2", "E", "clay", "F1", 9, 0.10, "low", 1870),
         ("E3", "E", "loam", "F2", 9, 0.10, "low_control", 620), ("E4", "E", "clay", "F1", 9, 0.10, "low_control", 1870),
         ("C1", "C", "loam", "F2", 9, 0.10, "open", 620), ("C2", "C", "clay", "F1", 9, 0.10, "open", 1870),
         ("B1", "B", "loam", "F2", 18, 0.10, "", 1740), ("B2", "B", "clay", "F1", 18, 0.10, "", 5290),
         ("A4", "A", "clay", "F1", 9, 0.10, "dt0.5", 3740), ("A2", "A", "clay", "F2", 9, 0.10, "", 7500),
         ("B3", "B", "loam", "F2", 36, 0.10, "", 4930), ("B5", "B", "loam", "F2", 36, 0.02, "", 4970),
         ("B4", "B", "clay", "F1", 36, 0.10, "", 14960), ("B6", "B", "clay", "F1", 36, 0.02, "", 14120),
         ("C3", "C", "loam", "F2", 36, 0.10, "open", 4930), ("C4", "C", "clay", "F1", 36, 0.10, "open", 14960)]


def test_the_run_table_of_section_3():
    assert sr.ORDER == [r[0] for r in TABLE]
    assert sum(r[7] for r in TABLE) == 90850 and sum(sr.RUNS[c]["proj"] for c in sr.ORDER) == 90850.0
    for code, part, soil, mesh, n, S, var, proj in TABLE:
        r = sr.RUNS[code]
        assert (r["part"], r["soil"], r["mesh"], r["n"], r["S"], r["variant"], r["proj"]) == (part, soil, mesh, n, S, var, float(proj))
        cap = 21600.0 if code == "A2" else {9: 10800.0, 18: 14400.0, 36: 28800.0}[n]
        assert sr.cap_of(code) == cap


@pytest.mark.parametrize("code", [r[0] for r in TABLE])
def test_each_command(code):
    j = sr.run_job(code)
    r = sr.RUNS[code]
    cmd = j["cmd"]
    assert cmd[1].endswith("strip9.py") and j["out"] == os.path.join(sr.ROOT, j["name"]) and j["name"].startswith(code + "_")
    assert (_arg(cmd, "--soil"), _arg(cmd, "--storm"), _arg(cmd, "--unit-mesh")) == (r["soil"], "long", r["mesh"])
    assert int(_arg(cmd, "--n-units")) == r["n"] and _arg(cmd, "--anchor") == "last_nine" and _arg(cmd, "--kind") == "read"
    assert float(_arg(cmd, "--slope")) == r["S"] and float(_arg(cmd, "--sheet-slope")) == r["S"]
    v = r["variant"]
    assert ("--dt-max" in cmd) == (v == "dt0.5") and (v != "dt0.5" or float(_arg(cmd, "--dt-max")) == 0.00125)
    assert ("--no-features" in cmd) == v.endswith("control")
    assert ("--z-table" in cmd) == v.startswith("low") and (not v.startswith("low") or float(_arg(cmd, "--z-table")) == 0.15)
    assert ("--open-end" in cmd) == (v == "open") and "--open-end-H" not in cmd
    assert j["cap"] == sr.cap_of(code) and j["kind"] == "run" and j["code"] == code


def _led(**w):
    """Ledger lines: code -> (wall, valid)."""
    return [dict(name=sr.run_name(c), code=c, kind="run", wall_s=v[0], capped=not v[1], outcome="completed" if v[1] else "capped",
                 k4_ok=v[1], valid=v[1]) for c, v in w.items()]


BASE = dict(SS1=622.4, SS2=616.2, SS4=1765.3, SS5=1870.1)


def test_the_table_projection_without_a_refit(monkeypatch):
    monkeypatch.setattr(sr, "base_walls", lambda: BASE)
    for code, *_rest, proj in TABLE:
        if code not in ("B3", "B5", "C3", "B4", "B6", "C4"):
            assert sr.projection(code, []) == float(proj)


def test_the_refits_of_section_3(monkeypatch):
    monkeypatch.setattr(sr, "base_walls", lambda: BASE)
    led = _led(B1=(2000.0, True), B2=(6000.0, True))
    assert sr.projection("B3", led) == pytest.approx(2000.0 ** 2 / 616.2)
    assert sr.projection("B5", led) == pytest.approx(622.4 * (2000.0 / 616.2) ** 2)
    assert sr.projection("B4", led) == pytest.approx(6000.0 ** 2 / 1870.1)
    assert sr.projection("B6", led) == pytest.approx(1765.3 * (6000.0 / 1870.1) ** 2)
    assert sr.projection("C3", led) == pytest.approx(2000.0 ** 2 / 616.2)
    led += _led(C1=(700.0, True), C2=(1500.0, True))
    assert sr.projection("C3", led) == pytest.approx(2000.0 ** 2 / 616.2 * 700.0 / 616.2)
    assert sr.projection("C4", led) == pytest.approx(6000.0 ** 2 / 1870.1 * 1500.0 / 1870.1)
    capped_c1 = _led(B1=(2000.0, True), C1=(10800.0, False))
    assert sr.projection("C3", capped_c1) == pytest.approx(2000.0 ** 2 / 616.2)          # a capped C1 is no measure
    assert sr.projection("B3", _led(B1=(14400.0, False))) is None                         # nor a capped B1


def test_rule_4_three_conditions(monkeypatch):
    monkeypatch.setattr(sr, "base_walls", lambda: BASE)
    ok = sr.launch_check("A1", [])
    assert not ok["stop"] and ok["within_1_5"] and ok["under_cap"] and ok["budget_fits"] and ok["projection_s"] == 130.0
    assert not sr.launch_check("B3", _led(B1=(2000.0, True)))["stop"]                     # 6,491 s <= 1.5 x 4,930
    big = sr.launch_check("B3", _led(B1=(2200.0, True)))                                  # 7,855 s > 7,395 s
    assert big["stop"] and not big["within_1_5"] and big["under_cap"]
    assert not sr.launch_check("B3", _led(B1=(2200.0, True)), approved={"B3"})["stop"]
    assert sr.launch_check("B3", _led(B1=(2200.0, True)), approved={"B3"})["approved"]
    over = sr.launch_check("B4", _led(B2=(8000.0, True)))                                 # 34,223 s: over its cap too
    assert over["stop"] and not over["under_cap"]
    led = [dict(name="X", code="D1", kind="run", wall_s=sr.RUN_BUDGET_S - 10000.0)]
    tight = sr.launch_check("A1", led)                                                    # 134,000 + 10,800 > 144,000
    assert tight["stop"] and not tight["budget_fits"] and tight["within_1_5"]


def test_rule_6_dependencies(monkeypatch):
    assert sr.NEEDS == dict(B3=["B1"], B5=["B1"], C3=["B1", "B3"], B4=["B2"], B6=["B2"], C4=["B2", "B4"], E3=["E1"], E4=["E2"])
    valid = {}
    monkeypatch.setattr(sr, "run_valid", lambda code: valid.get(code, False))
    assert sr.blocked("B3") == ["B1"] and sr.blocked("A1") == []
    valid.update(B1=True)
    assert sr.blocked("B3") == [] and sr.blocked("C3") == ["B3"]
    valid.update(B3=True)
    assert sr.blocked("C3") == []


def test_the_budgets_and_caps():
    assert (sr.RUN_BUDGET_S, sr.VERIFY_BUDGET_S, sr.VERIFY_CAP_S, sr.REGRESSION_CAP_S) == (144000.0, 14400.0, 1800.0, 3600.0)
    led = [dict(name="A1_x", code="A1", kind="run", wall_s=100.0), dict(name="V_x", kind="verify", wall_s=50.0),
           dict(name="D1_x", code="D1", kind="run", wall_s=0.0, outcome="not launched")]
    assert sr.used(led, "run") == 100.0 and sr.used(led, "verify") == 50.0


def test_the_base_walls_are_the_registration_s(monkeypatch):
    if not os.path.exists(sr.SLOPE_LEDGER):
        pytest.skip("the sloped test's ledger is not on this machine")
    b = sr.base_walls()
    assert {k: round(v) for k, v in b.items()} == dict(SS1=622, SS2=616, SS4=1765, SS5=1870)


def test_the_k1_jobs():
    js = sr.jobs("verify")
    names = [j["name"] for j in js]
    assert len(names) == len(set(names)) and all(j["kind"] == "verify" for j in js)
    want = {"V_a_SS2", "V_a_SS5", "V_a_S1", "V_a_rest_strip3_loam_F2", "V_a_rest_strip3_clay_F1", "V_b_v1_v7",
            "V_d_rest_closed_loam_F2_N18", "V_d_rest_closed_clay_F1_N18", "V_e_rest_open_loam_F2_N18",
            "V_e_rest_open_clay_F1_N18", "V_g_drain_loam_F2_N3", "V_g_drain_clay_F1_N3", "V_h_control_rest_loam_F2_N3",
            "V_h_control_rest_clay_F1_N3"}
    assert set(names) == want
    for j in js:
        assert j["cap"] == (3600.0 if j["name"] in ("V_a_SS2", "V_a_SS5") else 1800.0)
        assert j["out"].startswith(os.path.join(sr.ROOT, "verify") + os.sep)
    by = {j["name"]: j["cmd"] for j in js}
    ss2, ss5, s1 = by["V_a_SS2"], by["V_a_SS5"], by["V_a_S1"]
    for c, soil, mesh in ((ss2, "loam", "F2"), (ss5, "clay", "F1")):        # the defaults: anchor today, table, closed, features
        assert (_arg(c, "--soil"), _arg(c, "--unit-mesh"), float(_arg(c, "--slope")), float(_arg(c, "--sheet-slope"))) == \
            (soil, mesh, 0.1, 0.1)
        assert not ({"--anchor", "--z-table", "--open-end", "--no-features", "--dt-max", "--n-units"} & set(c))
    assert (_arg(s1, "--soil"), _arg(s1, "--unit-mesh")) == ("loam", "F1") and "--slope" not in s1
    d = by["V_d_rest_closed_loam_F2_N18"]
    assert d[1].endswith(os.path.join("verify_strip", "strip_k1.py")) and d[2] == "rest" and int(_arg(d, "--n-units")) == 18
    assert "--open-end" not in d and "--open-end" in by["V_e_rest_open_clay_F1_N18"]
    assert "--no-features" in by["V_h_control_rest_loam_F2_N3"] and int(_arg(by["V_h_control_rest_loam_F2_N3"], "--n-units")) == 3
    assert by["V_g_drain_loam_F2_N3"][2] == "drain"
    a = by["V_a_rest_strip3_loam_F2"]
    assert a[1].endswith(os.path.join("verify_slope", "slope_verify.py")) and a[2] == "rest" and _arg(a, "--unit") == "strip3"


def _sandbox(tmp_path, monkeypatch, k1=True):
    monkeypatch.setattr(sr, "ROOT", str(tmp_path))
    monkeypatch.setattr(sr, "LEDGER", str(tmp_path / "ledger.jsonl"))
    monkeypatch.setattr(sr, "base_walls", lambda: BASE)
    monkeypatch.setattr(sr, "on_ac", lambda: True)
    monkeypatch.setattr(sr, "git_clean", lambda: True)
    monkeypatch.setattr(sr, "others_running", lambda: [])
    if k1:
        json.dump(dict(K1_passes=True), open(tmp_path / "k1_check.json", "w"))
    launched = []

    def fake(job, wall=100.0, valid=True, k0=True):
        launched.append(job["code"])
        sr._record(dict(name=job["name"], code=job["code"], kind="run", wall_s=wall, capped=False, outcome="completed",
                        k0_ok=k0, k4_ok=True, k5_ok=True, valid=valid,
                        **{k: job[k] for k in ("approved", "projection_s") if k in job}))
    return launched, fake


def test_runs_need_k1_and_go_in_order_once(tmp_path, monkeypatch):
    launched, fake = _sandbox(tmp_path, monkeypatch, k1=False)
    monkeypatch.setattr(sr, "run_one", fake)
    with pytest.raises(SystemExit):
        sr.run_runs()                                                      # no K1 verdict: nothing launches
    assert launched == []
    json.dump(dict(K1_passes=False), open(tmp_path / "k1_check.json", "w"))
    with pytest.raises(SystemExit):
        sr.run_runs()
    json.dump(dict(K1_passes=True), open(tmp_path / "k1_check.json", "w"))
    monkeypatch.setattr(sr, "run_valid", lambda code: any(r.get("code") == code and r.get("valid") for r in sr.ledger()))
    sr.run_runs(through="C2")
    assert launched == sr.ORDER[:12]
    sr.run_runs(through="C2")                                              # entered again: nothing runs twice
    assert launched == sr.ORDER[:12]


def test_rule_6_enters_a_blocked_run_as_not_launched_and_goes_on(tmp_path, monkeypatch):
    launched, fake = _sandbox(tmp_path, monkeypatch)
    for c in sr.ORDER[:11]:
        sr._record(dict(name=sr.run_name(c), code=c, kind="run", wall_s=100.0, capped=False, outcome="completed", valid=True))
    sr._record(dict(name=sr.run_name("C2"), code="C2", kind="run", wall_s=100.0, capped=False, outcome="completed", valid=True))
    monkeypatch.setattr(sr, "run_valid", lambda code: any(r.get("code") == code and r.get("valid") for r in sr.ledger()))

    def b1_capped(job):
        if job["code"] == "B1":
            launched.append("B1")
            sr._record(dict(name=job["name"], code="B1", kind="run", wall_s=14400.0, capped=True, outcome="capped", valid=False))
        else:
            fake(job, wall=500.0)
    monkeypatch.setattr(sr, "run_one", b1_capped)
    sr.run_runs(approved={"B4", "B6", "C4"})
    assert launched == ["B1", "B2", "A4", "A2", "B4", "B6", "C4"]
    led = {r["code"]: r for r in sr.ledger()}
    for c in ("B3", "B5", "C3"):
        assert led[c]["outcome"] == "not launched" and "B1" in led[c]["why"] and led[c]["wall_s"] == 0.0


def test_rule_5_a_k0_failure_stops_the_package(tmp_path, monkeypatch):
    launched, fake = _sandbox(tmp_path, monkeypatch)
    monkeypatch.setattr(sr, "run_one", lambda job: fake(job, k0=(job["code"] != "A3"), valid=(job["code"] != "A3")))
    monkeypatch.setattr(sr, "run_valid", lambda code: True)
    with pytest.raises(SystemExit):
        sr.run_runs()
    assert launched == ["A1", "A3"]


def test_a_rule_4_stop_and_arik_s_decisions(tmp_path, monkeypatch):
    launched, fake = _sandbox(tmp_path, monkeypatch)
    monkeypatch.setattr(sr, "run_valid", lambda code: True)
    for c in sr.ORDER[:sr.ORDER.index("B1")]:
        sr._record(dict(name=sr.run_name(c), code=c, kind="run", wall_s=100.0, capped=False, outcome="completed", valid=True))
    monkeypatch.setattr(sr, "run_one", lambda job: fake(job, wall=3000.0))              # B1 3,000 s: B3 at 14,606 s
    with pytest.raises(SystemExit):
        sr.run_runs()
    assert launched == ["B1", "B2", "A4", "A2"]
    sr.run_runs(withheld={"B3"}, through="B3")
    led = {r["code"]: r for r in sr.ledger()}
    assert led["B3"]["outcome"] == "withheld" and "Arik" in led["B3"]["why"]
    sr.run_runs(approved={"B5"}, through="B5")
    assert launched[-1] == "B5" and "approved" in {r["code"]: r for r in sr.ledger()}["B5"]


def test_the_ledger_line_of_a_launch(tmp_path, monkeypatch):
    """run_one's ledger line: walls from the cap record, peak memory, K0, K4, K5 and validity, the projection stated."""
    import strip_gates as sg
    monkeypatch.setattr(sr, "ROOT", str(tmp_path))
    monkeypatch.setattr(sr, "LEDGER", str(tmp_path / "ledger.jsonl"))
    job = dict(sr.run_job("A1"), out=str(tmp_path / "A1_x"), name="A1_x", cmd=["true"], projection_s=130.0)

    def fake_run(cmd, **kw):
        os.makedirs(job["out"])
        json.dump(dict(wall_s=12.0, capped=False, returncode=0, maxrss_bytes=5, cap_s=10800.0), open(job["out"] + ".cap.json", "w"))
        json.dump(dict(outcome="completed"), open(os.path.join(job["out"], "summary.json"), "w"))

        class P:
            returncode = 0
        return P()
    monkeypatch.setattr(sr.subprocess, "run", fake_run)
    monkeypatch.setattr(sg, "k0", lambda d: dict(ok=True))
    monkeypatch.setattr(sg, "k4", lambda d: dict(ok=True))
    monkeypatch.setattr(sg, "k5", lambda d: dict(ok=False))
    rec = sr.run_one(job)
    assert (rec["wall_s"], rec["maxrss_bytes"], rec["projection_s"], rec["outcome"]) == (12.0, 5, 130.0, "completed")
    assert (rec["k0_ok"], rec["k4_ok"], rec["k5_ok"], rec["valid"]) == (True, True, False, False)
    assert sr.ledger()[-1] == rec


def test_the_command_line(monkeypatch):
    seen = []
    monkeypatch.setattr(sr, "run_runs", lambda **k: seen.append(k))
    monkeypatch.setattr(sr, "run_verify", lambda: seen.append("verify"))
    sr.main(["verify"])
    sr.main(["runs", "--through", "C2", "--approved", "B3", "B5", "--withheld", "C4", "--k1", "/x/k1.json"])
    assert seen == ["verify", dict(through="C2", approved={"B3", "B5"}, withheld={"C4"}, k1="/x/k1.json")]
    for bad in ([], ["go"], ["verify", "x"], ["runs", "--through", "Z9"], ["runs", "--approved", "SS6"], ["runs", "B3"]):
        with pytest.raises(SystemExit):
            sr.main(bad)
