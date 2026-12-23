"""Part A of the supplements (registration 2026-12-23-slope-supplements §2), written before the code: the --tol option and
the added output of the constructed runs (output only: the states and the archived summary values do not change), the
launcher's eighteen runs in twelve launches, and the reader's gates A0-A3 with the outcome table."""
import json
import os
import sys

import numpy as np
import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "verify_slope"))
import read_supp_a as ra  # noqa: E402
import slope_verify as sv  # noqa: E402
import supp_runs as su  # noqa: E402

SHORT_M = [("m1", 0.0, 0.01), ("m2", 0.0, 0.01)]
SHORT_R = [("t0.01", 0.0, 0.01), ("t0.03", 0.0, 0.02)]


def _same_states(a, b):
    for f in sorted(x for x in os.listdir(a) if x.endswith(".npz")):
        za, zb = np.load(os.path.join(a, f)), np.load(os.path.join(b, f))
        assert sorted(za.files) == sorted(zb.files) and all(np.array_equal(za[k], zb[k]) for k in za.files), f


def test_tol_reaches_the_solver_and_the_output_does_not_change_a_state(tmp_path):
    """The default (no tol given) and tol = 1e-8 give byte-equal states and equal archived summary values; the settings
    record tol; the new output exists: one row per accepted step, every failed attempt, the smallest step after one."""
    for run, ph in ((sv.relax_run, SHORT_R), (sv.mirror_run, SHORT_M)):
        a, b = str(tmp_path / f"{run.__name__}_default"), str(tmp_path / f"{run.__name__}_1e-8")
        run(a, "loam", "F0", kind="test", phases=ph)
        run(b, "loam", "F0", kind="test", phases=ph, tol=1e-8)
        sides = [""] if run is sv.relax_run else ["plus", "minus"]
        for side in sides:
            da, db = os.path.join(a, side), os.path.join(b, side)
            _same_states(da, db)
            sa, sb = (json.load(open(os.path.join(d, "summary.json"))) for d in (da, db))
            assert ra.summary_differences(sa, sb) == []
            assert json.load(open(os.path.join(db, "settings.json")))["solver"]["tol"] == 1e-8
            rows = open(os.path.join(db, "steps.csv")).read().splitlines()
            assert rows[0] == "t,dt,iters,fallback" and len(rows) - 1 == sb["steps"]
            assert sb["failed_attempts"] == [] and sb["smallest_step_after_failure"] is None and sb["fallback_uses"] == 0
    c = str(tmp_path / "strict")
    s = sv.relax_run(c, "loam", "F0", kind="test", phases=SHORT_R, tol=1e-10)
    assert json.load(open(os.path.join(c, "settings.json")))["solver"]["tol"] == 1e-10 and s["outcome"] == "completed"


def test_the_command_line_takes_tol(tmp_path, monkeypatch):
    seen = []
    monkeypatch.setattr(sv, "relax_run", lambda out, soil, mesh, kind, tol=None, **k: seen.append(("relax", tol)))
    monkeypatch.setattr(sv, "mirror_run", lambda out, soil, mesh, kind, tol=None, **k: seen.append(("mirror", tol)))
    sv.main(["relax", str(tmp_path / "o"), "--soil", "loam", "--mesh", "F0", "--tol", "1e-9"])
    sv.main(["mirror", str(tmp_path / "m"), "--soil", "clay", "--mesh", "F1", "--tol", "1e-10"])
    sv.main(["relax", str(tmp_path / "d"), "--soil", "loam", "--mesh", "F0"])
    assert seen == [("relax", 1e-9), ("mirror", 1e-10), ("relax", None)]                  # no --tol: the default


def test_the_launcher_s_eighteen_runs_in_order():
    js = su.jobs()
    assert len(js) == 12 and all(j["cap"] == 1800.0 and j["alone"] for j in js)
    levels = [float(j["cmd"][j["cmd"].index("--tol") + 1]) for j in js]
    assert levels == [1e-8] * 4 + [1e-9] * 4 + [1e-10] * 4
    names = [j["name"] for j in js]
    assert names[:4] == ["A_tol1e-08_mirror_loam_F2", "A_tol1e-08_mirror_clay_F1", "A_tol1e-08_relax_loam_F2",
                         "A_tol1e-08_relax_clay_F1"]
    assert all(j["out"].startswith(su.ROOT + os.sep) and "unit2d_slope" + os.sep not in j["out"] for j in js)
    assert su.BUDGET_S == 3600.0
    assert su.fits([dict(name="A_x", wall_s=1700.0)], 1800.0) and not su.fits([dict(name="A_x", wall_s=1900.0)], 1800.0)


def test_a0_compares_what_the_archive_holds(tmp_path):
    sa = {"outcome": "completed", "steps": 10, "readings": {"m1": {"C": 0.0}}, "wall_s": 3.0, "fails": [], "kind": "verify"}
    sb = dict(sa, wall_s=9.0, failed_attempts=[], smallest_step_after_failure=None, fallback_uses=0, accepted_steps=10,
              newton_total=30, tol=1e-8)
    assert ra.summary_differences(sa, sb) == []
    assert ra.summary_differences(sa, dict(sb, steps=11)) == ["steps"]
    assert ra.summary_differences(sa, {k: v for k, v in sb.items() if k != "readings"}) == ["readings"]


def test_a2_and_a3():
    assert ra.a2(1e-4, 3e-5, 3e-6)["ok"] and not ra.a2(1e-4, 4e-5, 3e-6)["ok"]          # b9 > b8 / 3
    assert not ra.a2(1e-4, 3e-5, 4e-6)["ok"] and not ra.a2(1e-4, 1e-6, 2e-6)["ok"]       # b10 > b8/30; b10 > b9
    ranges10 = [0.1, 0.05, 0.01, 1e-4, 3e-8, 3e-8, 3e-8]
    assert ra.a3(2e-6, 6e-7, 3e-8, ranges10)["ok"]                                       # floor f = R10 = 3e-8
    assert not ra.a3(2e-6, 6e-7, 3e-8, [0.1, 0.05, 0.06, 1e-4, 3e-8, 3e-8, 3e-8])["ok"]
    assert not ra.a3(2e-6, 6e-7, 3e-8, [0.1, 0.05, 0.01, 2e-8, 5e-8, 3e-8, 3e-8])["ok"]  # back over the floor
    assert not ra.a3(2e-6, 7e-7, 3e-8, ranges10)["ok"]                                   # R9 > R8 / 3


def test_the_outcome_by_the_first_row_that_applies():
    ok = dict(a0=True, complete=True, a2_all=True, a3_all=True, worst_b=dict(ratio=0.01), worst_r=dict(ratio=0.01))
    assert ra.outcome(dict(ok, a0=False)) == "No outcome"
    assert ra.outcome(dict(ok, complete=False)) == "Incomplete"
    assert ra.outcome(ok) == "Reading supported"
    assert ra.outcome(dict(ok, a2_all=False, worst_b=dict(ratio=0.5))) == "Reading not supported"      # b10 > b8 / 3
    assert ra.outcome(dict(ok, a3_all=False, worst_r=dict(ratio=0.4))) == "Reading not supported"      # R10 > R8 / 3
    assert ra.outcome(dict(ok, a2_all=False, worst_b=dict(ratio=0.2))) == "Partly supported"


def test_the_balance_of_a_run():
    assert ra.b_of({"worst_imbalance_L": {"unit": 1.45e-5, "fill": 7.7e-12}}) == 1.45e-5
    assert ra.b_of({"worst_imbalance_L": {"unit": 8.0e-7, "fill": 1.47e-4}}) == 1.47e-4


def test_the_reader_end_to_end_on_short_runs(tmp_path, monkeypatch):
    """Short runs (F0) at the three levels in a stand-in root, the 1e-8 ones copied as the stand-in archive: A0 holds, A1
    reads every run, A2 and A3 are computed for six and two runs, and an outcome word results."""
    import shutil
    monkeypatch.setattr(su, "ROOT", str(tmp_path / "supp"))
    monkeypatch.setattr(ra, "ARCHIVE", str(tmp_path / "archive"))
    for tol in su.LEVELS:
        for test, soil, mesh in su.CASES:
            d = su.folder(tol, test, soil, "F0").replace("_F0", f"_{mesh}")
            run = sv.mirror_run if test == "mirror" else sv.relax_run
            os.makedirs(os.path.dirname(d), exist_ok=True)
            run(d, soil, "F0", kind="test", phases=SHORT_M if test == "mirror" else SHORT_R, tol=tol)
            json.dump(dict(cap_s=1800.0, wall_s=1.0, capped=False, returncode=0), open(d + ".cap.json", "w"))
            if tol == 1e-8:
                shutil.copytree(d, os.path.join(ra.ARCHIVE, test, f"{soil}_{mesh}"))
    r = ra.main(str(tmp_path / "a.json"))
    assert all(v["ok"] for v in r["a0"].values()) and len(r["a0"]) == 6
    assert len(r["a2"]) == 6 and len(r["a3"]) == 2 and r["outcome"] in ("Reading supported", "Reading not supported",
                                                                         "Partly supported")
    assert set(r["j1_reread"]) == {"1e-08", "1e-09", "1e-10"}
    with pytest.raises(SystemExit):
        ra.main(str(tmp_path / "a.json"))
