"""Codex A10: the verification gate cannot pass with a missing observable or a t95 that one side reached and the other did
not, and every verification script exits non-zero on a false verdict."""
import json
import os
import subprocess
import sys

import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "verify"))
import v3_compare as v3  # noqa: E402


def _write(tmp, runs_ours, runs_pf):
    d = tmp / "v3"
    for run, s in runs_ours.items():
        (d / run).mkdir(parents=True)
        (d / run / "summary.json").write_text(json.dumps(s))
    rec = tmp / "m_record.json"
    rec.write_text(json.dumps({"runs": {t: {"q": q} for t, q in runs_pf.items()}}))
    return str(d), str(rec)


def _unit_pair(t95_ours=0.3, t95_pf=0.3):
    readings = {w: {k: 100.0 for k in ("C", "I", "Xout", "Xnet", "CI", "Q")} for w in ("storm", "rec")}
    ours = dict(outcome="completed", wall_s=1.0, readings=readings, Sf_max=33.0, psi_b_max=0.31, t95=t95_ours)
    pf = {f"{k}@{w}": 100.0 for k in ("C", "I", "Xout", "Xnet", "CI", "Q") for w in ("storm", "end")}
    pf.update(Sf_max=33.0, psi_b_max=0.31, **{"t_Sf_28.57": t95_pf})
    return ours, pf


def _case(tmp, ours, pf):
    runs = [("loam_unit_fed_PF1x1", "unit_loam_long_fed_l1x1_K2", True)]
    d, rec = _write(tmp, {"loam_unit_fed_PF1x1": ours}, {"unit_loam_long_fed_l1x1_K2": pf})
    return v3.compare(runs, d, rec)


def test_full_agreement_passes(tmp_path):
    res = _case(tmp_path, *_unit_pair())
    assert res["V3 passes"] and len(res["loam_unit_fed_PF1x1"]["rows"]) == 15


def test_both_not_reached_is_agreement(tmp_path):
    assert _case(tmp_path, *_unit_pair(None, None))["V3 passes"]


@pytest.mark.parametrize("ours,pf", [(None, 0.3), (0.3, None)])
def test_t95_reached_on_one_side_only_fails(tmp_path, ours, pf):
    res = _case(tmp_path, *_unit_pair(ours, pf))
    assert not res["V3 passes"] and not res["loam_unit_fed_PF1x1"]["rows"]["t_Sf_28.57"]["ok"]


@pytest.mark.parametrize("side", ["ours", "parflow"])
def test_a_missing_metric_fails(tmp_path, side):
    ours, pf = _unit_pair()
    if side == "ours":
        del ours["readings"]["rec"]["Xnet"]
    else:
        del pf["Xnet@end"]
    res = _case(tmp_path, ours, pf)
    assert not res["V3 passes"] and res["loam_unit_fed_PF1x1"]["rows"]["Xnet@end"]["missing"]


@pytest.mark.parametrize("script", ["v2_rest.py", "v3_compare.py", "v4_sheet.py", "v5_column.py", "v6_saturated.py"])
def test_each_verification_script_exits_on_its_verdict(script):
    """Read from the code: each script ends with sys.exit on its verdict (a run of V2-V6 takes minutes)."""
    src = open(os.path.join(HERE, "verify", script)).read()
    assert "sys.exit(0 if" in src


def test_verify_all_stops_on_a_failure():
    src = open(os.path.join(HERE, "verify", "verify_all.sh")).read()
    assert "set -e" in src and "setopt pipefail" in src


def test_identity_check_sees_equal_and_different_runs(tmp_path):
    """verify/identity.py: two runs of one case on one code are identical; a changed state is a difference."""
    import numpy as np
    import case
    from solver import Settings
    import identity
    ph = [("storm", 0.5, 0.01), ("rec", 0.0, 0.005)]
    a, b = str(tmp_path / "a"), str(tmp_path / "b")
    for d in (a, b):
        case.run(d, "loam", "unit", "long", True, "F0", "inhouse", 5e-4, Settings(), phases_override=ph, kind="test")
    assert identity.compare(a, b)["identical"]
    z = np.load(os.path.join(b, "state_rec.npz"))
    case.save_atomic(os.path.join(b, "state_rec.npz"), u=z["u"] + 1e-15 * (np.arange(len(z["u"])) == 0), t=z["t"])
    r = identity.compare(a, b)
    assert not r["identical"] and not r["state_rec.npz"]
