"""The sloped test's driver (registration 68de303 §2.4, §2.5, §6 rules 3 and 7, §7; build addendum §9), written before the
driver: the sixteen read runs as registered, their order, caps and budgets, the projections and the stop over 3,600 s, the
loam cells after a capped SS1, and the verification runs."""
import json
import os

import pytest

import slope_runs as sr


def _arg(cmd, flag):
    return cmd[cmd.index(flag) + 1]


def test_the_sixteen_read_runs_as_registered():
    js = {j["name"].split("_")[0]: j for step in ("2", "3", "4", "5") for j in sr.jobs(step)}
    assert sorted(js) == sorted([f"SS{k}" for k in range(1, 7)] + [f"SC{k}" for k in range(1, 11)])
    want = dict(SS1=("strip", "loam", "long", "F2", 0.02), SC1=("chain", "loam", "long", "F2", 0.02),
                SS2=("strip", "loam", "long", "F2", 0.10), SC2=("chain", "loam", "long", "F2", 0.10),
                SS3=("strip", "loam", "two", "F2", 0.02), SC3=("chain", "loam", "two", "F2", 0.02),
                SS4=("strip", "clay", "long", "F1", 0.02), SC4=("chain", "clay", "long", "F1", 0.02),
                SS5=("strip", "clay", "long", "F1", 0.10), SC5=("chain", "clay", "long", "F1", 0.10),
                SS6=("strip", "clay", "two", "F1", 0.02), SC6=("chain", "clay", "two", "F1", 0.02),
                SC7=("chain", "loam", "long", "F1", 0.10), SC8=("chain", "clay", "long", "F2", 0.10),
                SC9=("chain", "loam", "long", "F2", 0.10), SC10=("chain", "clay", "long", "F1", 0.10))
    for name, (kind, soil, storm, mesh, S) in want.items():
        j = js[name]
        cmd = j["cmd"]
        assert cmd[1].endswith("strip9.py" if kind == "strip" else "chain9.py")
        assert (_arg(cmd, "--soil"), _arg(cmd, "--storm")) == (soil, storm)
        assert _arg(cmd, "--unit-mesh" if kind == "strip" else "--mesh") == mesh
        assert float(_arg(cmd, "--slope")) == S and float(_arg(cmd, "--sheet-slope")) == S        # the sheet slope = S
        assert _arg(cmd, "--kind") == "read" and j["cap"] == 7200.0 and j["alone"] and j["kind"] == "read"
        if kind == "chain":
            assert float(_arg(cmd, "--cap-s")) == 7200.0                                     # the chain's own deadline
        if name in ("SC9", "SC10"):
            assert float(_arg(cmd, "--dt-max")) == 0.00125
        else:
            assert "--dt-max" not in cmd


def test_the_order_of_section_2_5():
    order = [j["name"].split("_")[0] for step in ("2", "3", "4", "5") for j in sr.jobs(step)]
    assert order == ["SS1", "SC1", "SS4", "SC4", "SS2", "SC2", "SS5", "SC5", "SS3", "SC3", "SS6", "SC6", "SC7", "SC8", "SC9", "SC10"]


def _led(**w):
    return [dict(name=n, wall_s=v[0], capped=v[1]) for n, v in w.items()]


def test_the_projections_of_rule_3():
    led = _led(SS1=(800.0, False), SC1=(500.0, False), SS4=(1500.0, False), SC4=(460.0, False), SC2=(520.0, False),
               SC5=(470.0, False))
    p = lambda n: sr.projection(n, led)                                 # noqa: E731
    assert p("SS1") is None
    assert (p("SS2"), p("SS3"), p("SS4"), p("SS5"), p("SS6")) == (800.0, 1200.0, 1540.0, 1500.0, 2.2 * 1500.0)
    assert (p("SC1"), p("SC2"), p("SC3"), p("SC4"), p("SC5"), p("SC6")) == (450.0, 500.0, 1.45 * 500.0, 456.0, 460.0, 1.95 * 460.0)
    assert (p("SC7"), p("SC8"), p("SC9"), p("SC10")) == (0.2 * 520.0, 4 * 470.0, 2 * 520.0, 2 * 470.0)
    capped = _led(SS1=(7200.0, True))
    assert sr.projection("SS2", capped) == 7200.0 and sr.projection("SS3", capped) == 7200.0
    assert sr.projection("SS2", []) == 7200.0                            # a projection resting on a run not run


def test_a_launch_over_3600_s_by_projection_stops_for_the_reviewer():
    led = _led(SS4=(1700.0, False))
    assert sr.launch_check("SS6", led)["stop"]                           # 2.2 x 1,700 = 3,740 s
    assert not sr.launch_check("SS5", led)["stop"]
    assert not sr.launch_check("SS1", [])["stop"]                        # no projection: it runs under its cap


def test_after_a_capped_ss1_no_further_loam_run():
    led = _led(SS1=(7200.0, True))
    assert sr.loam_withheld(led)
    js = [j for step in ("2", "3", "4", "5") for j in sr.jobs(step)]
    held = [j["name"].split("_")[0] for j in js if sr.withheld(j, led)]
    assert held == ["SC1", "SS2", "SC2", "SS3", "SC3", "SC7", "SC9"]
    assert not any(sr.withheld(j, _led(SS1=(900.0, False))) for j in js)


def test_the_budgets():
    assert (sr.READ_BUDGET_S, sr.VERIFY_BUDGET_S, sr.READ_CAP_S, sr.VERIFY_CAP_S) == (36000.0, 7200.0, 7200.0, 1800.0)
    led = [dict(name="SS1_x", wall_s=30000.0, capped=False), dict(name="V_a", wall_s=5500.0, capped=False)]
    assert sr.used(led, "read") == 30000.0 and sr.used(led, "verify") == 5500.0
    assert not sr.fits(led, "read", 7200.0) and sr.fits(led[1:], "read", 7200.0)
    assert not sr.fits(led, "verify", 1800.0) and sr.fits([], "verify", 1800.0)


def test_the_verification_runs():
    js = sr.jobs("verify")
    names = [j["name"] for j in js]
    assert len(names) == len(set(names)) and all(j["cap"] == 1800.0 and j["kind"] == "verify" for j in js)
    assert {"V_R_N1_loam_unit_long_fed_F1", "V_R_N5_clay_unit_long_fed_F1", "V_R_N6_clay_unit_long_unfed_F1",
            "V_R_C1_chain_loam_long_F1", "V_R_S1_strip_loam_long_F1", "V_V1_V7"} <= set(names)
    rest = [n for n in names if n.startswith("V_rest_")]
    assert sorted(rest) == sorted(["V_rest_unit_loam_F2_x0", "V_rest_unit_loam_F2_x8", "V_rest_unit_clay_F1_x0",
                                   "V_rest_unit_clay_F1_x8", "V_rest_strip3_loam_F2", "V_rest_strip3_clay_F1"])
    assert {"V_mirror_loam_F2", "V_mirror_clay_F1", "V_relax_loam_F2", "V_relax_clay_F1", "V_T1_loam_F2", "V_T1_clay_F1"} <= set(names)
    c1 = next(j for j in js if j["name"] == "V_R_C1_chain_loam_long_F1")["cmd"]
    assert "--slope" not in c1 and float(_arg(c1, "--cap-s")) == 1800.0            # the regression runs on the defaults
    t1 = next(j for j in js if j["name"] == "V_T1_loam_F2")["cmd"]
    assert (_arg(t1, "--feed"), float(_arg(t1, "--slope")), float(_arg(t1, "--sheet-slope")), _arg(t1, "--mesh")) == \
        ("0.25", 0.1, 0.1, "F2")
    for j in js:                                                         # every folder under the verify root, as check.py reads
        assert j["out"].startswith(os.path.join(sr.ROOT, "verify") + os.sep)
