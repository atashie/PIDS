"""The record's reading and table scripts (registration c671c95), on made-up ATS outputs in a temporary folder. The
in-house comparators are the real ones, read only. No ATS run is read."""
import hashlib
import json
import math
import os
import shlex
import shutil
import sys

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
PROTO = "/Users/arik/github/PIDS/technologies/infiltration-runoff-model/prototype"
sys.path[:0] = [HERE, PROTO + "/ats_strip", PROTO + "/ats_strip/tests", PROTO + "/unit2d"]
import made_up  # noqa: E402
import read_case  # noqa: E402
import read_all as ra  # noqa: E402
import record_tables as rt  # noqa: E402
import spec as sp  # noqa: E402

WITHIN, RAIN2, DIS, NONE = ("Agrees within the mark", "Agrees within 2 % of rain", "Disagrees", "No comparison")
# made-up outflow of each made-up run [L]
Q = dict(L1=400.0, L2=1252.0, L3=420.0, L4=1250.0, L5=421.0, L6=1250.0, L7=480.0, L8=1327.0, C1=1200.0, C2=1870.0)


def test_marks():
    assert rt.e_value("Q", 1020.0, 1000.0) == pytest.approx(1.0)
    assert rt.e_value("dSurf", 0.75, 0.0) == pytest.approx(1.5)                     # the 0.5 L floor
    assert rt.e_value("dW", -102.0, -100.0) == pytest.approx(1.0)                   # 2 % of the absolute value
    assert rt.e_value("peak", 2100.0, 2000.0) == pytest.approx(1.0)
    assert rt.e_value("t50", 0.31, 0.30) == pytest.approx(2.0)
    assert rt.e_value("t90", None, None) == 0.0
    assert rt.e_value("t90", None, 0.5) == math.inf and rt.e_value("t90", 0.5, None) == math.inf


@pytest.mark.parametrize("d,word", [(0.0, WITHIN), (17.05, WITHIN), (-17.05, WITHIN), (17.06, RAIN2), (54.0, RAIN2),
                                    (-54.0, RAIN2), (54.01, DIS), (-54.01, DIS), (None, NONE)])
def test_outcome_words(d, word):
    assert rt.outcome_word(d, 17.05) == word


def test_the_fourteen_readings_are_the_registered_ones():
    assert len(ra.READS) == len(set(ra.READS)) == 14
    of = {c: sorted(k for x, k in ra.READS if x == c) for c in ra.RUNS}
    assert of == dict(L1=["A1", "SS2"], L2=["D1", "ctlF1"], L3=["SS2"], L4=["D1"], L5=["SS2"], L6=["D1"],
                      L7=["A1", "SS2"], L8=["D1", "ctlF1"], C1=["SS5"], C2=["D2"])


def test_the_launch_lines():
    lines = rt.launch_lines()
    assert set(lines) == set(ra.RUNS.values())
    a = lines["L8_loam_F1_N9_S0.1_am_control"]
    assert a["spec"]["features"] is False and a["spec"]["kr"] == "arithmetic mean" and a["cap_s"] == 21600
    assert lines["L5_loam_F0_N9_S0.1_tol7"]["spec"]["nltol"] == 1e-7


def _sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def _made(base, code, start, q_L=None, rc=0, capped=False, edit=None, drop=None, cut=False):
    name = ra.RUNS[code]
    line = rt.launch_lines()[name]
    s = sp.Spec(**line["spec"])
    key = (s.soil, s.level, s.features)
    if key not in start:
        start[key] = read_case.inhouse_start_water_m3(s)
    q = (Q[code] if q_L is None else q_L) / 1000.0 * sp.NM
    cols = made_up.closed_books(s, start[key], q_mol=(0.0, 0.5 * q, 0.3 * q, 0.2 * q))
    if edit:
        edit(cols)
    if drop:
        del cols[drop]
    times = made_up.TIMES
    if cut:
        cols, times = {k: v[:2] for k, v in cols.items()}, times[:2]
    d = os.path.join(base, name)
    made_up.write_run(d, s, cols, times=times, rc=rc, capped=capped)
    json.dump(dict(spec=s.to_dict(), kind=line["kind"], cap_s=line["cap_s"], ranks=line["ranks"],
                   concurrent=line["concurrent"], manifest=dict(head=rt.HEAD, tree_clean=True)),
              open(os.path.join(d, "settings.json"), "w"))
    json.dump(dict(kind="read", wall_s=12.0, rc=rc, capped=capped, leftover_ats=False, stage="run",
                   on_mains_after=True, manifest_unchanged=True,
                   outputs={n: _sha(os.path.join(d, n)) for n in ("obs.dat", "spec.json", "run.log")}),
              open(os.path.join(d, "done.json"), "w"))
    return d


@pytest.fixture(scope="module")
def good(tmp_path_factory):
    base = tmp_path_factory.mktemp("good")
    runs, out, start = str(base / "runs"), str(base / "out"), {}
    for code in ra.RUNS:
        _made(runs, code, start)
    assert ra.run(runs, out, check_tree=False) == []
    return runs, out, rt.build(runs, out), start


def test_headline_and_words(good):
    r = good[2]
    p = r["pairs"]
    assert p["primary_loam"]["H_ref"] == pytest.approx(-852.28, abs=0.011)
    assert p["samemesh_loam"]["H_ref"] == pytest.approx(-846.48, abs=0.011)
    assert p["primary_clay"]["H_ref"] == pytest.approx(-627.42, abs=0.011)
    assert p["primary_loam"]["H_ats"] == pytest.approx(-852.0, abs=1e-6)
    assert p["primary_clay"]["H_ats"] == pytest.approx(-670.0, abs=1e-6)
    assert r["soils"]["loam"]["word"] == WITHIN and r["soils"]["clay"]["word"] == RAIN2
    assert p["primary_clay"]["mark"] == 12.55 and p["samemesh_loam"]["mark"] == 17.05


def test_fourteen_readings_per_pair_never_pooled(good):
    r = good[2]
    for name, p in r["pairs"].items():
        assert len(p["readings"]) == 14, name
        assert p["outside"] == [x["name"] for x in p["readings"] if x["e"] is None or x["e"] > 1]
    q = {x["name"]: x for x in r["pairs"]["primary_loam"]["readings"]}
    assert q["fills Q"]["ats"] == pytest.approx(400.0) and q["fills Q"]["ref"] == pytest.approx(397.48, abs=0.01)
    assert q["control Q"]["ats"] == pytest.approx(1252.0)


def test_screen_face_rule_and_statements(good):
    loam, clay = good[2]["soils"]["loam"], good[2]["soils"]["clay"]
    assert loam["screen"]["H_mesh"] == pytest.approx(-852.0 - (-830.0))
    assert loam["screen"]["H_tol"] == pytest.approx(-829.0 - (-830.0))
    assert loam["screen"]["Q"]["mesh fills"] == pytest.approx(-20.0) and loam["screen"]["Q"]["tol fills"] == pytest.approx(1.0)
    assert loam["flags"] == ["ATS result sensitive to mesh or tolerance"]
    assert loam["face_rule"]["H_ats"] == pytest.approx(-847.0)
    assert loam["face_rule"]["H_minus_upstream"] == pytest.approx(5.0)
    assert loam["face_rule"]["Q_minus_upstream"] == pytest.approx(dict(fills=80.0, control=75.0))
    assert loam["same_mesh_H_difference"] == pytest.approx(-852.0 - (-846.48), abs=0.011)
    assert clay["flags"] == ["no ATS mesh or tolerance check for clay",
                             "no ATS run with the in-house face rule for clay"]


def test_gates_settings_and_units(good):
    r = good[2]
    assert [g["status"] for g in r["runs"].values()] == ["all gates pass"] * 10
    assert all(g["settings_differ"] == [] for g in r["runs"].values())
    u = r["units"]["primary_loam"]
    assert len(u) == 9 and set(u[0]) == {"unit", "fill_balance_L", "flagged", "readings"}
    assert set(u[0]["readings"]) == {"C@end", "Xin@end", "Xout@end", "Sf_max", "t95", "psi_b_max"}


def test_markdown(good):
    md = rt.markdown(good[2])
    for s in (WITHIN, RAIN2, "ATS checked on two meshes (F0, F1) and, on F0 only, at a tighter nonlinear tolerance",
              "no ATS mesh or tolerance check for clay", "no ATS run with the in-house face rule for clay",
              "ATS result sensitive to mesh or tolerance", "-852.28", "-627.42"):
        assert s in md, s
    sample = os.environ.get("RECORD_SAMPLE")
    if sample:
        open(sample, "w").write(md)


def test_a_reading_against_another_comparator_stops(good, tmp_path):
    out = str(tmp_path / "out")
    shutil.copytree(good[1], out)
    a, b = (os.path.join(out, ra.out_name("L2", k)) for k in ("D1", "ctlF1"))
    shutil.copy(b, a)
    with pytest.raises(SystemExit, match="not D1"):
        rt.build(good[0], out)


def _loam_block(md):
    return md.split("## Headline H")[0].split("**Clay:")[0]


def test_the_screen_and_face_rule_are_stated_with_the_loam_word(good):
    loam = _loam_block(rt.markdown(good[2]))
    first = [x for x in loam.splitlines() if x.startswith("**Loam:")][0]
    assert rt.SCREEN in first and "ATS result sensitive to mesh or tolerance" in first
    assert "H(L1,L2) - H(L3,L4) = -22.00 L, H(L5,L6) - H(L3,L4) = 1.00 L." in loam
    assert "H(L7,L8) = -847.00 L, difference 5.28 L against in-house F2, e = 0.31. H(L7,L8) - H(L1,L2) = 5.00 L." in loam


def test_nothing_is_written_over(good):
    runs, out = good[0], good[1]
    with pytest.raises(SystemExit):
        ra.run(runs, out, check_tree=False)
    rt.write(good[2], out)
    with pytest.raises(FileExistsError):
        rt.write(good[2], out)


def test_nothing_is_read_before_every_run_has_ended(good, tmp_path):
    runs = str(tmp_path / "runs")
    shutil.copytree(good[0], runs)
    os.remove(os.path.join(runs, ra.RUNS["C1"], "done.json"))
    out = str(tmp_path / "out")
    with pytest.raises(SystemExit, match="C1"):
        ra.run(runs, out, check_tree=False)
    assert not os.path.exists(out)


def test_failed_capped_broken_and_altered_runs(good, tmp_path):
    runs, out, start = str(tmp_path / "runs"), str(tmp_path / "out"), good[3]
    shutil.copytree(good[0], runs)
    for code in ("L4", "L5", "L6", "C2"):
        shutil.rmtree(os.path.join(runs, ra.RUNS[code]))

    def leak(c):
        c["wc_total"][-1] += 100.0 * sp.NM / 1000.0                              # 100 L from nowhere: the books gate

    _made(runs, "L4", start, edit=leak)
    _made(runs, "L5", start, drop="wc_total")                                    # the reader stops with an error
    d = _made(runs, "L6", start)
    st = json.load(open(os.path.join(d, "settings.json")))
    st["spec"]["nltol"] = 1e-6
    json.dump(st, open(os.path.join(d, "settings.json"), "w"))
    _made(runs, "C2", start, rc=124, capped=True, cut=True)
    errors = ra.run(runs, out, check_tree=False)
    assert [os.path.basename(e) for e in errors] == [ra.RUNS["L5"] + ".vs_SS2.error.txt"]
    r = rt.build(runs, out)
    assert r["runs"]["L4"]["status"] == "fails: G4 books"
    assert r["runs"]["L5"]["status"].startswith("fails: reader error") and "wc_total" in r["runs"]["L5"]["status"]
    assert r["runs"]["C2"]["status"].startswith("capped")
    assert r["runs"]["L6"]["settings_differ"] == ["nltol: saved 1e-06, launch 1e-07"]
    assert r["soils"]["clay"]["word"] == NONE and r["soils"]["loam"]["word"] == WITHIN
    assert r["pairs"]["primary_clay"]["H_ats"] is None and r["pairs"]["primary_clay"]["readings"] == []
    assert r["soils"]["loam"]["screen"]["H_mesh"] is None and r["soils"]["loam"]["screen"]["H_tol"] is None
    assert r["soils"]["loam"]["flags"] == ["ATS screen incomplete: (L3, L4), (L5, L6)"]
    md = rt.markdown(r)
    assert NONE in md and "ATS screen incomplete: (L3, L4), (L5, L6)" in md
    loam = _loam_block(md)
    assert "H(L1,L2) - H(L3,L4) = no figure, H(L5,L6) - H(L3,L4) = no figure." in loam
    assert "H(L7,L8) = -847.00 L" in loam


def test_a_run_declared_missing(good, tmp_path):
    runs, out = str(tmp_path / "runs"), str(tmp_path / "out")
    shutil.copytree(good[0], runs)
    shutil.rmtree(os.path.join(runs, ra.RUNS["L7"]))
    assert ra.run(runs, out, missing=("L7",), check_tree=False) == []
    r = rt.build(runs, out, missing=("L7",))
    assert r["runs"]["L7"]["status"] == "missing" and r["soils"]["loam"]["face_rule"]["H_ats"] is None
    assert "ATS with the in-house face rule: no comparison (L7: missing)." in _loam_block(rt.markdown(r))
    with pytest.raises(SystemExit, match="L7"):                                  # not declared: stop, do not guess
        rt.build(runs, out)
