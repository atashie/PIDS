"""The strip tool's run gates (registration d4df945 §4, §5: K0, K4, K5; validity for rule 6), written before the code: N
units read in full (no nine-unit loop), the balances with B and the absolute tolerance for runs without rain, completion
under the cap, every required reading present and finite."""
import json
import os
import sys

import numpy as np
import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "reading_strip"))
import strip_gates as sg  # noqa: E402

import case  # noqa: E402
from solver import Settings  # noqa: E402
import strip9  # noqa: E402

PH = [("storm", 0.5, 0.02), ("rec", 0.0, 0.01)]
DRY = [("dry", 0.0, 0.02)]


def _run(root, name, n=4, phases=PH, cap=None, **kw):
    d = str(root / name)
    strip9.run(d, "loam", phases, "F0", "inhouse", 5e-4, Settings(), n_units=n, kind="test", slope=0.1, sheet_slope=0.1,
               anchor="last_nine", **kw)
    json.dump(dict(cap_s=600.0, wall_s=1.0, capped=False, returncode=0, maxrss_bytes=1) if cap is None else cap,
              open(d + ".cap.json", "w"))
    return d


@pytest.fixture(scope="module")
def runs(tmp_path_factory):
    root = tmp_path_factory.mktemp("strips")
    return dict(closed=_run(root, "closed"), open=_run(root, "open", open_end=True), control=_run(root, "control", features=False),
                dry=_run(root, "dry", n=3, phases=DRY), long=_run(root, "long", n=12))


def test_k0_reads_every_region_and_takes_b(runs):
    for name in ("closed", "open", "long"):
        r = sg.k0(runs[name])
        n = json.load(open(os.path.join(runs[name], "settings.json")))["n_units"]
        assert r["ok"] and len(r["units"]) == n and r["absolute"] is False
    s = json.load(open(os.path.join(runs["open"], "summary.json")))
    assert sg.k0(runs["open"])["B_L"] == pytest.approx(s["B_out_L"] - s["B_in_L"])


def test_k0_without_rain_is_absolute(runs):
    r = sg.k0(runs["dry"])
    assert r["absolute"] and r["ok"] and r["domain_limit_L"] == pytest.approx(3 * 1e-3) and r["region_limit_L"] == 1e-3


def test_k0_fails_on_an_imbalance(runs, tmp_path):
    import shutil
    d = str(tmp_path / "bad")
    shutil.copytree(runs["closed"], d)
    shutil.copy(runs["closed"] + ".cap.json", d + ".cap.json")
    s = json.load(open(os.path.join(d, "summary.json")))
    s["worst_imbalance_L"]["unit"][2] = 1.0                                   # a region over 0.1 % of its denominator
    json.dump(s, open(os.path.join(d, "summary.json"), "w"))
    assert not sg.k0(d)["ok"]


def test_k4_completion_and_the_step_floor(runs, tmp_path):
    assert sg.k4(runs["closed"])["ok"]
    import shutil
    d = str(tmp_path / "capped")
    shutil.copytree(runs["closed"], d)
    json.dump(dict(cap_s=1.0, wall_s=1.0, capped=True, returncode=-9), open(d + ".cap.json", "w"))
    assert not sg.k4(d)["ok"]
    s = json.load(open(os.path.join(d, "summary.json")))
    s["smallest_step_after_failure"] = 5e-8
    json.dump(s, open(os.path.join(d, "summary.json"), "w"))
    json.dump(dict(cap_s=600.0, wall_s=1.0, capped=False, returncode=0), open(d + ".cap.json", "w"))
    assert not sg.k4(d)["ok"]


def test_k5_reads_all_n_units_and_the_end(runs):
    for name in ("closed", "open", "long"):
        r = sg.k5(runs[name])
        n = json.load(open(os.path.join(runs[name], "settings.json")))["n_units"]
        assert r["ok"] and r["units_read"] == n and r["missing"] == [] and r["nonfinite"] == []
    r = sg.k5(runs["control"])                                                  # a control: the end and the site totals only
    assert r["ok"] and r["control"] and r["units_read"] == 4


def test_k5_finds_a_missing_or_nonfinite_reading_in_any_unit(runs, tmp_path):
    import shutil
    d = str(tmp_path / "k5")
    shutil.copytree(runs["long"], d)
    shutil.copy(runs["long"] + ".cap.json", d + ".cap.json")
    s = json.load(open(os.path.join(d, "summary.json")))
    s["readings"]["rec"]["Xout"][10] = float("nan")                         # unit 11 of 12: past any nine-unit loop
    s["units"][11]["Sf_max"] = None
    json.dump(s, open(os.path.join(d, "summary.json"), "w"))
    r = sg.k5(d)
    assert not r["ok"] and "u11 Xout@end" in r["nonfinite"] and "u12 Sf_max" in r["missing"]
    s["readings"]["rec"]["C"] = s["readings"]["rec"]["C"][:11]                # a short array
    json.dump(s, open(os.path.join(d, "summary.json"), "w"))
    assert not sg.k5(d)["ok"]


def test_validity_is_k0_k4_and_k5(runs, tmp_path):
    assert sg.valid(runs["closed"])["ok"]
    assert not sg.valid(str(tmp_path / "absent"))["ok"]


def _copy(src, dst):
    import shutil
    shutil.copytree(src, dst)
    shutil.copy(src + ".cap.json", dst + ".cap.json")
    return dst


def _edit(d, fn, name="summary.json"):
    p = os.path.join(d, name)
    s = json.load(open(p))
    fn(s)
    json.dump(s, open(p, "w"))


@pytest.mark.parametrize("what,value,ok", [("unit", 0.9e-3, True), ("unit", 1.1e-3, False), ("fill", 1.1e-3, False),
                                           ("domain", 2.9e-3, True), ("domain", 3.1e-3, False)])
def test_k0_absolute_limits_at_their_edges(runs, tmp_path, what, value, ok):
    d = _copy(runs["dry"], str(tmp_path / "edge"))

    def put(s):
        if what == "domain":
            s["worst_imbalance_L"]["domain"] = value
        else:
            s["worst_imbalance_L"][what][1] = value
    _edit(d, put)
    assert sg.k0(d)["ok"] is ok


def test_k4_needs_exit_zero_and_a_wall_under_the_cap(runs, tmp_path):
    d = _copy(runs["closed"], str(tmp_path / "k4"))
    json.dump(dict(cap_s=600.0, wall_s=1.0, capped=False, returncode=1), open(d + ".cap.json", "w"))
    assert not sg.k4(d)["ok"]
    json.dump(dict(cap_s=600.0, wall_s=600.0, capped=False, returncode=0), open(d + ".cap.json", "w"))
    assert not sg.k4(d)["ok"]


def test_k5_a_control_with_a_fill_reading_or_a_missing_site_total_fails(runs, tmp_path):
    d = _copy(runs["control"], str(tmp_path / "c"))
    _edit(d, lambda s: s["units"][0].update(Sf_max=1.0))
    assert not sg.k5(d)["ok"]
    d = _copy(runs["closed"], str(tmp_path / "s"))
    _edit(d, lambda s: s["site"].pop("dW_L"))
    r = sg.k5(d)
    assert not r["ok"] and "site dW_L" in r["missing"]


def test_k5_reads_b_in_every_reading_of_an_open_end_only(runs, tmp_path):
    s = json.load(open(os.path.join(runs["closed"], "summary.json")))
    assert all("B_out" not in r for r in s["readings"].values())            # a closed end's readings as fa1e52a's
    d = _copy(runs["open"], str(tmp_path / "o"))
    _edit(d, lambda s: s["readings"]["storm"].pop("B_in"))
    r = sg.k5(d)
    assert not r["ok"] and "storm B_in" in r["missing"]


def test_k0_reads_no_fill_balance_for_a_control(runs):
    """§5 K0: "every fill (a control has none)". In a control the meters' C is the infiltration over the fill's footprint
    columns, with no fill storage or faces, so their "fill" balance is C itself: it is reported, not read."""
    r = sg.k0(runs["control"])
    s = json.load(open(os.path.join(runs["control"], "summary.json")))
    assert max(s["worst_imbalance_L"]["fill"]) > 1e-3 * min(s["unit_rain_L"])           # C over the footprint, not a balance
    assert r["ok"] and r["fills_read"] is False and all(u["fill_ok"] is None for u in r["units"])
    r = sg.k0(runs["closed"])
    assert r["fills_read"] is True and all(u["fill_ok"] is True for u in r["units"])
