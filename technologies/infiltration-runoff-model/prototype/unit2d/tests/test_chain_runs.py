"""The chain package's run driver (registration 48e5bd2 §2.5, §6 rule 3, §7): the steps in the registered order with their
runs and caps; the budget reserves the caps of the running runs and of the run about to launch, and withholds 90 min for
steps 8 and 9 until step 8 starts; nothing is launched beyond what is left."""
import importlib.util
import os

import pytest

_spec = importlib.util.spec_from_file_location("chain_runs", os.path.join(os.path.dirname(__file__), "..", "chain_runs.py"))
cr = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cr)


def names(step):
    return [j["name"] for j in cr.jobs(step)]


def test_the_registered_order_and_caps():
    assert names("verify") == ["R_N1_loam_unit_long_fed_F1", "R_N5_clay_unit_long_fed_F1", "R_N6_clay_unit_long_unfed_F1",
                               "V1_V7", "T1_loam_F1", "T1_clay_F1", "T2_replay_B_loam_long", "T3_strip_PF1x1_loam_long"]
    assert names("5") == ["S3_strip_clay_long_F1", "C3_chain_clay_long_F1"]
    assert names("6") == ["S1_strip_loam_long_F1", "C1_chain_loam_long_F1"]
    assert names("7") == ["S2_strip_loam_two_F1", "C2_chain_loam_two_F1", "S4_strip_clay_two_F1", "C4_chain_clay_two_F1"]
    assert names("8") == ["C5_chain_loam_long_F0", "C6_chain_loam_long_F2", "C7_chain_clay_long_F0", "C8_chain_clay_long_F2"]
    assert names("9") == ["C9_chain_loam_long_F1_dt0.5", "C10_chain_clay_long_F1_dt0.5"]
    for step in ("5", "6", "7", "8", "9"):
        assert all(j["cap"] == 3300.0 and j["kind"] == "read" for j in cr.jobs(step))
    assert all(j["cap"] == 3300.0 for j in cr.jobs("verify") if j["name"].startswith(("T2", "T3")))
    c9 = cr.jobs("9")[0]
    assert "--dt-max" in c9["cmd"] and "0.00125" in c9["cmd"]


def test_cost_runs():
    first = cr.jobs("10")
    assert [j["name"] for j in first] == ["C1_chain_loam_long_F1_cost1", "C2_chain_loam_two_F1_cost1",
                                          "C3_chain_clay_long_F1_cost1", "C4_chain_clay_two_F1_cost1"]
    assert all(j["alone"] for j in first)


@pytest.mark.parametrize("used,running,cap,step,want", [
    (0.0, [], 3300.0, "5", True),
    (18000 - 5400 - 3300, [], 3300.0, "5", True),                    # exactly fits under the withheld 90 min
    (18000 - 5400 - 3300 + 1, [], 3300.0, "5", False),
    (18000 - 5400 - 6600, [3300.0], 3300.0, "6", True),
    (18000 - 5400 - 6600 + 1, [3300.0], 3300.0, "6", False),         # the running run's cap is reserved
    (18000 - 3300, [], 3300.0, "8", True),                           # from step 8 the withheld time is free
    (18000 - 3300 + 1, [], 3300.0, "9", False)])
def test_budget(used, running, cap, step, want):
    assert cr.fits(used, running, cap, step, budget=18000.0) is want         # the registered 5 h


def test_a_run_held_by_the_reviewer_can_be_skipped():
    """The reviewer's ruling of 2026-12-19 (§6 rule 3 holds S4 for Arik): step 7 runs S2, C2 and C4, in the registered order,
    and leaves S4 out; a name that is not in the step is refused."""
    assert [j["name"] for j in cr.selected("7", ["S4_strip_clay_two_F1"])] == ["S2_strip_loam_two_F1", "C2_chain_loam_two_F1",
                                                                              "C4_chain_clay_two_F1"]
    assert [j["name"] for j in cr.selected("7", [])] == names("7")
    with pytest.raises(SystemExit):
        cr.selected("7", ["S9_not_a_run"])


def test_arik_s_raise_of_2026_12_19():
    """Arik, 2026-12-19 ("Raise the budget"): S4 alone with a 2 h cap; C11, the loam long chain at F3, alone with 55 min; the
    run budget 5 h -> 7 h. Each is its own step, run alone."""
    s4 = cr.jobs("S4")
    assert [j["name"] for j in s4] == ["S4_strip_clay_two_F1"] and s4[0]["cap"] == 7200.0 and s4[0]["alone"]
    assert s4[0]["cmd"][-2:] == ["--kind", "read"] and "--storm" in s4[0]["cmd"] and "two" in s4[0]["cmd"]
    c11 = cr.jobs("C11")
    assert [j["name"] for j in c11] == ["C11_chain_loam_long_F3"] and c11[0]["cap"] == 3300.0 and c11[0]["alone"]
    assert "F3" in c11[0]["cmd"] and "loam" in c11[0]["cmd"]
    assert cr.BUDGET_S == 25200.0
    assert cr.fits(11554.0, [], 7200.0, "S4") and cr.fits(11554.0 + 7200.0, [], 3300.0, "C11")
    assert not cr.fits(25200.0 - 3299.0, [], 3300.0, "C11")


def test_c12_the_loam_mesh_study(tmp_path, monkeypatch):
    """Registration 2026-12-19 (the loam chain on a fourth mesh, 0aebcd9 §3): C12 is the loam long chain at F3, alone, cap
    7,200 s passed to the chain as well, one attempt; its budget is its own 7,200 s, apart from the chain test's ledger."""
    import json
    c12 = cr.jobs("C12")
    assert [j["name"] for j in c12] == ["C12_chain_loam_long_F3"] and c12[0]["cap"] == 7200.0 and c12[0]["alone"]
    cmd = c12[0]["cmd"]
    assert cmd[cmd.index("--mesh") + 1] == "F3" and cmd[cmd.index("--soil") + 1] == "loam" and cmd[cmd.index("--storm") + 1] == "long"
    assert cmd[cmd.index("--cap-s") + 1] == "7200.0" and cmd[cmd.index("--kind") + 1] == "read"
    monkeypatch.setattr(cr, "LEDGER", str(tmp_path / "ledger.jsonl"))
    with open(tmp_path / "ledger.jsonl", "w") as f:                      # the chain test's closed ledger: 18,274 s used
        f.write(json.dumps(dict(name="S4_strip_clay_two_F1", wall_s=18274.0, outcome="completed")) + "\n")
    assert cr.step_used("C12") == 0.0 and cr.step_budget("C12") == 7200.0
    assert cr.fits(cr.step_used("C12"), [], 7200.0, "C12", budget=cr.step_budget("C12"))
    with open(tmp_path / "ledger.jsonl", "a") as f:
        f.write(json.dumps(dict(name="C12_chain_loam_long_F3", wall_s=10.0, outcome="capped")) + "\n")
    assert not cr.fits(cr.step_used("C12"), [], 7200.0, "C12", budget=cr.step_budget("C12"))     # no second attempt
