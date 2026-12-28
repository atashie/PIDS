"""Tests of the design tool (step 2 plan, draft 2, §6). The made-up run folders are copies of archived runs."""
import json
import os
import shutil
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.dirname(HERE)
UNIT2D = os.path.join(TOOL, "..", "unit2d")
for p in (TOOL, UNIT2D, os.path.join(UNIT2D, "reading_strip")):
    sys.path.insert(0, p)
import case  # noqa: E402
import chain_gates as cg  # noqa: E402
import design  # noqa: E402
import design_case as dc  # noqa: E402
import design_report as dr  # noqa: E402
import design_run  # noqa: E402
import read_control as rc  # noqa: E402
import read_strip as rs  # noqa: E402
import strip_gates as sg  # noqa: E402

CASE = dict(soil="loam", slope_percent=10, length_m=9, storm="long")


@pytest.fixture(autouse=True)
def own_ledger(tmp_path, monkeypatch):
    monkeypatch.setattr(design, "LEDGER", str(tmp_path / "ledger.jsonl"))


def custom(blocks=((1.0, 30.0), (0.5, 0.0), (2.0, 20.0)), after=3.0, name="shower"):
    return dict(name=name, blocks=[dict(hours=h, rain_mm=r) for h, r in blocks], after_hours=after)


# ---- §6 item 1: the case file -------------------------------------------------------------------------------------------
@pytest.mark.parametrize("change,word", [
    (dict(soil="sand"), "loam or clay"),
    (dict(slope_percent=1.9), "2 to 10"),
    (dict(slope_percent=10.1), "2 to 10"),
    (dict(slope_percent=True), "number"),
    (dict(slope_percent=float("nan")), "number"),
    (dict(length_m=8), "9 to 36"),
    (dict(length_m=37), "9 to 36"),
    (dict(length_m=9.5), "whole"),
    (dict(storm="two"), "object"),
    (dict(storm=custom(blocks=((1.0, -1.0),))), "negative"),
    (dict(storm=custom(blocks=((1.0, 0.0),))), "no rain"),
    (dict(storm=custom(blocks=((0.0166, 5.0),))), "1 minute"),
    (dict(storm=custom(blocks=((0.1, 1.0),) * 301)), "300"),
    (dict(storm=custom(blocks=())), "list of blocks"),
    (dict(storm=custom(after=0.0)), "1 minute"),
    (dict(storm=custom(name="long")), "name"),
    (dict(storm=custom(name=" ")), "name"),
])
def test_case_refusals(change, word):
    with pytest.raises(dc.Refused, match=word):
        dc.parse(dict(CASE, **change))


def test_case_keys_are_exact():
    for bad in ({k: v for k, v in CASE.items() if k != "slope_percent"}, dict(CASE, slope=10), [CASE]):
        with pytest.raises(dc.Refused):
            dc.parse(bad)


@pytest.mark.parametrize("length,slope,storm,level,n_why", [
    (9, 10, "long", "A", 0), (18, 10, "long", "B", 0), (36, 10, "long", "B", 0), (36, 2, "long", "B", 0),
    (9, 2, "long", "C", 1), (18, 2, "long", "C", 1), (12, 10, "long", "C", 1), (36, 6, "long", "C", 1),
    (9, 10, custom(), "C", 1), (12, 5, custom(), "C", 2),
])
def test_levels(length, slope, storm, level, n_why):
    got, why = dc.level(dc.parse(dict(CASE, length_m=length, slope_percent=slope, storm=storm)))
    assert (got, len(why)) == (level, n_why)


def test_a_custom_table_equal_to_the_long_storm_is_still_level_c():
    s = custom(blocks=((14.4, 300.0),), after=7.2)
    assert dc.level(dc.parse(dict(CASE, storm=s)))[0] == "C"


# ---- §6 item 2: the storm -----------------------------------------------------------------------------------------------
def test_long_is_the_stored_storm_exactly():
    c = dc.parse(CASE)
    assert c["phases"] == case.STORMS["long"] and c["preset"] and c["storm_name"] == "long"
    assert (c["S"], c["length_m"]) == (0.1, 9)
    assert dc.parse(dict(CASE, slope_percent=2))["S"] == 0.02


def test_storm_rates_depth_and_names():
    c = dc.parse(dict(CASE, storm=custom()))
    names, rates, durs = zip(*c["phases"])
    assert names == ("b001", "b002", "b003", "rec") and len(set(names)) == 4 and not c["preset"]
    assert durs == (1.0 / 24, 0.5 / 24, 2.0 / 24, 3.0 / 24)
    assert rates[0] == pytest.approx(0.030 * 24) and rates[1] == 0.0 and rates[3] == 0.0
    assert sum(r * d for r, d in zip(rates, durs)) * 1000 == pytest.approx(50.0)
    assert dc.describe_storm(c) == "shower: 3 blocks, 50 mm in 3.5 h, largest rate 30.0 mm/h, then 3 h dry"
    assert dc.describe_storm(dc.parse(CASE)) == "long: 300 mm in 14.4 h, largest rate 20.8 mm/h, then 7.2 h dry"


# ---- runs, caps, wall times ---------------------------------------------------------------------------------------------
def test_runs_and_caps():
    r = dc.runs(dc.parse(CASE), screen=False)
    assert [(x["key"], x["mesh"], x["features"], x["cap"]) for x in r] == [("features", "F2", True, 10800),
                                                                          ("control", "F2", False, 10800)]
    for n, cap in ((10, 14400), (18, 14400), (19, 28800), (36, 28800)):
        assert {x["cap"] for x in dc.runs(dc.parse(dict(CASE, length_m=n)), screen=False)} == {cap}
    loam = dc.runs(dc.parse(CASE), screen=True)
    assert [x["key"] for x in loam[2:]] == ["screen/mesh_features", "screen/mesh_control", "screen/half_features",
                                           "screen/half_control"]
    assert sum(x["cap"] for x in loam[2:]) == 12 * 3600
    clay = dc.runs(dc.parse(dict(CASE, soil="clay")), screen=True)
    assert sum(x["cap"] for x in clay[2:]) == 18 * 3600
    assert {(x["mesh"], x["cap"]) for x in clay if x["key"].startswith("screen/mesh")} == {("F2", 21600)}
    other = dc.runs(dc.parse(dict(CASE, length_m=18)), screen=True)
    assert len(other) == 8 and sum(x["cap"] for x in other[2:]) == 18 * 3600
    base = [x for x in other if x["key"].startswith("screen/")]
    assert all((x["n_units"], x["S"]) == (9, 0.1) for x in base)
    assert [(x["mesh"], x["dt_max"]) for x in base] == [("F2", 0.0025)] * 2 + [("F1", 0.0025)] * 2 + [("F2", 0.00125)] * 2
    cl = dc.runs(dc.parse(dict(CASE, soil="clay", length_m=36)), screen=True)
    assert sum(x["cap"] for x in cl) == 40 * 3600


def test_wall_figures():
    long9 = dc.parse(CASE)
    assert dc.wall_figure(long9, []) == ("measured", 616.0)
    assert dc.wall_figure(dc.parse(dict(CASE, soil="clay", length_m=36)), []) == ("measured", 25376.0)
    how, s = dc.wall_figure(dc.parse(dict(CASE, length_m=27)), [])
    assert how == "projection" and 1439 < s < 4350
    storm = dc.parse(dict(CASE, storm=custom()))
    assert dc.wall_figure(storm, []) == ("none", None)
    past = [dict(soil="loam", phases=storm["phases"], length_m=9, wall_s=1000.0),
            dict(soil="clay", phases=storm["phases"], length_m=18, wall_s=5.0)]
    assert dc.wall_figure(storm, past) == ("measured", 1000.0)
    how, s = dc.wall_figure(dc.parse(dict(CASE, storm=custom(), length_m=18)), past)
    assert how == "projection" and s == pytest.approx(1000.0 * 1439 / 616)


# ---- §6 item 3: the report ----------------------------------------------------------------------------------------------
def copy_run(src, dst):
    shutil.copytree(src, dst)
    shutil.copy(src.rstrip("/") + ".cap.json", dst + ".cap.json")


def edit(d, name, fn):
    p = os.path.join(d, name)
    j = json.load(open(p))
    fn(j)
    json.dump(j, open(p, "w"))


def made_up(tmp_path, case_dict=CASE):
    out = str(tmp_path / "out")
    os.makedirs(out)
    copy_run(rs.run_dir("SS2"), os.path.join(out, "features"))
    copy_run(rs.run_dir("D1"), os.path.join(out, "control"))
    return out, dc.parse(case_dict)


def md_row(text, label):
    return [x.strip() for x in next(l for l in text.splitlines() if l.startswith(f"| {label} |")).strip("|").split("|")]


def test_report_totals_and_reduction(tmp_path):
    out, c = made_up(tmp_path)
    rep = dr.build(out, c)
    f = json.load(open(os.path.join(out, "features", "summary.json")))["site"]
    k = json.load(open(os.path.join(out, "control", "summary.json")))["site"]
    assert rep["valid"] and rep["reduction_L"] == k["Q_L"] - f["Q_L"] and rep["level"] == "A"
    text = dr.markdown(rep)
    assert text.splitlines()[0].startswith("**Level A: screened.**")
    red = k["Q_L"] - f["Q_L"]
    assert md_row(text, "Rain") == ["Rain", "2700", "300.0", "100"]
    assert md_row(text, "Outflow with fills") == ["Outflow with fills", str(round(f["Q_L"])), f"{f['Q_L'] / 9:.1f}",
                                                 str(round(100 * f["Q_L"] / 2700))]
    assert md_row(text, "Reduction (control minus fills)")[1:] == [str(round(red)), f"{red / 9:.1f}",
                                                                 str(round(100 * red / 2700))]
    peak = rep["runs"]["features"]["outlet"]["peak_mm_h"]
    assert 0 < peak < 20.84 and md_row(text, "Peak outflow rate [mm/h]")[1] == f"{peak:.1f}"
    outlet = rep["runs"]["control"]["outlet"]
    assert md_row(text, "10 % of the outflow reached [h]")[2] == f"{outlet['t10_h']:.1f}"
    assert md_row(text, "Outflow rate at the end of the window [mm/h]")[2] == f"{outlet['end_rate_mm_h']:.1f}"
    for line in ("**Level A: screened.** The run with fills passed one mesh screen and one step screen.",
                 "The control is outside the K0-K5 statement.", "These are not error bounds.",
                 "by 0.8 to 1.9 % of the rain", "In the ATS check, t10, t50 and t90 missed their mark of 0.005 d"):
        assert line in text
    assert "None of these figures" not in text and "-0 " not in text


def test_one_decimal():
    assert [dr._one(v) for v in (None, 0.4, 7.36, -0.02, -0.26)] == ["-", "0.4", "7.4", "0.0", "-0.3"]


def test_report_control_screened_line(tmp_path, monkeypatch):
    assert dr.CONTROL_SCREENED == dict(loam=True, clay=True)           # strip_control_screen__2026-12-28
    out, c = made_up(tmp_path)
    line = "The control is outside the K0-K5 statement. Control screened at nine units (long storm, 10 %)."
    assert line in dr.markdown(dr.build(out, c))
    monkeypatch.setitem(dr.CONTROL_SCREENED, "loam", False)
    assert "Control screened" not in dr.markdown(dr.build(out, c))


def test_report_new_storm_says_none_was_measured(tmp_path):
    out, c = made_up(tmp_path, dict(CASE, storm=custom()))
    text = dr.markdown(dr.build(out, c))
    assert "None of these figures was measured for this storm." in text
    assert "**Level C: OUTSIDE the qualified range.**" in text and 'The storm is not the preset "long".' in text


def _fail_balance(d):
    edit(d, "summary.json", lambda s: s["worst_imbalance_L"].__setitem__("domain", 1e9))


def _capped(d):
    edit(os.path.dirname(d), os.path.basename(d) + ".cap.json",
         lambda s: s.update(capped=True, returncode=-9))
    os.remove(os.path.join(d, "summary.json"))


@pytest.mark.parametrize("which,spoil,word", [("features", _fail_balance, "K0"), ("control", _fail_balance, "K0"),
                                             ("features", _capped, "capped")])
def test_report_not_valid_shows_no_totals(tmp_path, which, spoil, word):
    out, c = made_up(tmp_path)
    spoil(os.path.join(out, which))
    rep = dr.build(out, c)
    text = dr.markdown(rep)
    assert not rep["valid"] and "reduction_L" not in rep
    assert "NOT VALID" in text.splitlines()[0] and word in text
    assert "Outflow" not in text and "Reduction" not in text and "Level" not in text
    if word == "capped":
        assert "Time reached: 21.6 h of 21.6 h" in text


def test_report_missing_run_is_not_valid(tmp_path):
    out, c = made_up(tmp_path)
    shutil.rmtree(os.path.join(out, "control"))
    rep = dr.build(out, c, not_launched=dict(control="not launched: the run with fills failed"))
    assert not rep["valid"] and "not launched" in dr.markdown(rep)


# ---- §6 item 4 and the screen -------------------------------------------------------------------------------------------
def test_pair_keys_with_fills_and_without():
    a1, ss2, d1 = rs.run_dir("A1"), rs.run_dir("SS2"), rs.run_dir("D1")
    with_fills = dr.pair_e(a1, ss2, control=False)
    assert with_fills == rs.pair_e(a1, ss2) and len(with_fills) == 105
    d2 = rs.run_dir("D2")
    ctrl = dr.pair_e(d2, d1, control=True)
    assert ctrl == rc.pair_e(d2, d1) and len(ctrl) == 78 and max(ctrl.values()) > 1.0
    assert set(rs.pair_e(d2, d1)) - set(ctrl) == {f"u{k} {x}" for k in range(1, 10) for x in cg.UNIT_SCALARS}


def screen_folders(tmp_path):
    out, c = made_up(tmp_path)
    for key, f, k in (("mesh", "SS2", "D1"), ("half", "SS2", "D1")):
        copy_run(rs.run_dir(f), os.path.join(out, "screen", f"{key}_features"))
        copy_run(rs.run_dir(k), os.path.join(out, "screen", f"{key}_control"))
    return out, c


def test_screen_pass_and_line(tmp_path):
    out, c = screen_folders(tmp_path)
    rep = dr.build(out, c, screen=True)
    assert rep["screen"]["result"] == "pass" and rep["screen"]["n_outlet"] == 24 and rep["level"] == "A"
    text = dr.markdown(rep)
    assert "Storm screened at nine units, 10 %: pass\n" in text
    for name, limit in (("mesh, with fills", "1"), ("step, with fills", "0.25"), ("mesh, without fills", "1"),
                        ("step, without fills", "0.25")):
        line = next(x for x in text.splitlines() if x.startswith(f"- {name}: "))
        assert line.startswith(f"- {name}: 6 outlet readings compared, largest e 0 at ")
        assert line.endswith(f"(limit {limit} mark)")


def test_screen_not_passed_names_the_reading(tmp_path):
    out, c = screen_folders(tmp_path)

    def bump(s):
        s["readings"]["storm"]["passed_on"][3] += 1000.0
    edit(os.path.join(out, "screen", "half_control"), "summary.json", bump)
    rep = dr.build(out, c, screen=True)
    assert rep["screen"]["result"] == "not passed"
    assert rep["screen"]["pairs"]["step, without fills"]["worst"][0] == "u4 passed_on@storm"
    line = next(x for x in dr.markdown(rep).splitlines() if x.startswith("- step, without fills: "))
    assert "u4 passed_on@storm" in line and line.endswith("(limit 0.25 mark), 1 reading over it")


def test_screen_with_no_outflow_never_passes(tmp_path, monkeypatch):
    out, c = screen_folders(tmp_path)
    monkeypatch.setattr(dr.cg, "required_end_keys", lambda end, tags: [])
    rep = dr.build(out, c, screen=True)
    assert rep["screen"]["result"] == "no outflow to compare" and rep["screen"]["n_outlet"] == 0
    text = dr.markdown(rep)
    assert "Storm screened at nine units, 10 %: no outflow to compare\n" in text
    assert text.count(": no outflow to compare, largest e ") == 4


@pytest.mark.parametrize("spoil,result", [
    (False, "pass on the readings compared; 2 of 4 pairs had no outflow to compare"), (True, "not passed")])
def test_screen_with_some_pairs_without_outflow(tmp_path, monkeypatch, spoil, result):
    out, c = screen_folders(tmp_path)
    keys = cg.required_end_keys
    monkeypatch.setattr(dr.cg, "required_end_keys",            # the runs with fills as if they gave no outflow
                        lambda end, tags: [] if end["final_L"] < 800.0 else keys(end, tags))
    if spoil:
        edit(os.path.join(out, "screen", "half_control"), "summary.json",
             lambda s: s["readings"]["storm"]["passed_on"].__setitem__(3, 1e6))
    rep = dr.build(out, c, screen=True)
    assert rep["screen"]["result"] == result and rep["screen"]["n_outlet"] == 12
    text = dr.markdown(rep)
    assert f"Storm screened at nine units, 10 %: {result}\n" in text
    assert "- mesh, with fills: no outflow to compare, largest e 0 at " in text
    assert "- mesh, without fills: 6 outlet readings compared, largest e 0 at " in text


def test_screen_with_a_failed_run_is_not_evaluated(tmp_path):
    out, c = screen_folders(tmp_path)
    _fail_balance(os.path.join(out, "screen", "mesh_features"))
    rep = dr.build(out, c, screen=True)
    assert rep["valid"] and rep["screen"]["result"].startswith("not evaluated: screen/mesh_features")


# ---- §6 item 5: many blocks in a real run -------------------------------------------------------------------------------
def test_many_block_storm_has_every_reading(tmp_path):
    blocks = [(7 / 60, 1.5), (0.1, 0.0), (1 / 60, 0.3)] * 13
    c = dc.parse(dict(CASE, storm=custom(blocks=blocks, after=20 / 60)))
    spec = dict(soil="loam", phases=c["phases"], mesh="F1", dt_max=0.0025, n_units=1, S=0.1, features=True, kind="smoke")
    json.dump(spec, open(tmp_path / "spec.json", "w"))
    out = str(tmp_path / "run")
    design_run.main(str(tmp_path / "spec.json"), out)
    s = json.load(open(os.path.join(out, "summary.json")))
    assert s["outcome"] == "completed" and list(s["readings"]) == [p[0] for p in c["phases"]] and len(s["readings"]) == 40
    assert sg.k0(out)["ok"], sg.k0(out)
    k5 = sg.k5(out)
    assert k5["ok"], (k5["missing"][:5], k5["nonfinite"][:5], k5["size"][:5])


# ---- §6 item 6: the launch ----------------------------------------------------------------------------------------------
def test_launch_command(tmp_path, monkeypatch):
    seen = []
    monkeypatch.setattr(design.subprocess, "run", lambda cmd, **kw: seen.append((cmd, kw)))
    run = dc.runs(dc.parse(CASE), screen=False)[0]
    design.launch(str(tmp_path), run, dc.parse(CASE))
    cmd = seen[0][0]
    folder = str(tmp_path / "features")
    assert cmd[1].endswith("unit2d/capped_any.py") and cmd[2:5] == ["10800", folder, "--"]
    assert cmd[6].endswith("design_tool/design_run.py") and cmd[7:] == [folder + ".spec.json", folder]
    spec = json.load(open(folder + ".spec.json"))
    assert spec == dict(soil="loam", phases=[list(p) for p in case.STORMS["long"]], mesh="F2", dt_max=0.0025, n_units=9,
                        S=0.1, features=True, kind="read")


def case_file(tmp_path, d=CASE):
    p = tmp_path / "case.json"
    p.write_text(json.dumps(d))
    return str(p)


def ready(monkeypatch, ac=True, clean=True):
    monkeypatch.setattr(design.sr, "on_ac", lambda: ac)
    monkeypatch.setattr(design.sr, "git_clean", lambda: clean)


@pytest.mark.parametrize("ac,clean,word", [(False, True, "battery"), (True, False, "not clean")])
def test_refuses_on_battery_or_dirty_tree(tmp_path, monkeypatch, ac, clean, word):
    ready(monkeypatch, ac, clean)
    out = tmp_path / "o"
    with pytest.raises(SystemExit, match=word):
        design.main([case_file(tmp_path), str(out)], launcher=None)
    assert not out.exists()


def test_refuses_an_existing_folder_and_a_folder_in_the_repository(tmp_path, monkeypatch):
    ready(monkeypatch)
    with pytest.raises(SystemExit, match="exists"):
        design.main([case_file(tmp_path), str(tmp_path)], launcher=None)
    with pytest.raises(SystemExit, match="inside the repository"):
        design.main([case_file(tmp_path), os.path.join(TOOL, "o")], launcher=None)
    with pytest.raises(SystemExit, match="9 to 36"):
        design.main([case_file(tmp_path, dict(CASE, length_m=5)), str(tmp_path / "o")], launcher=None)


def fake_launcher(done, spoil=None):
    def launch(outdir, run, c):
        done.append(run["key"])
        src = rs.run_dir("SS2" if run["features"] else "D1")
        copy_run(src, os.path.join(outdir, run["key"]))
        if spoil == run["key"]:
            _fail_balance(os.path.join(outdir, run["key"]))
    return launch


def test_main_writes_the_report(tmp_path, monkeypatch, capsys):
    ready(monkeypatch)
    done, out = [], tmp_path / "runs" / "o"
    assert design.main([case_file(tmp_path), str(out)], launcher=fake_launcher(done)) == 0
    assert done == ["features", "control"]
    assert (out / "case.json").read_text() == json.dumps(CASE)
    assert "**Level A" in (out / "report.md").read_text()
    rep = json.load(open(out / "report.json"))
    assert rep["valid"] and rep["reduction_L"] > 0 and rep["commit"]
    printed = capsys.readouterr().out
    assert "upper bound 6 h" in printed and "measured" in printed
    past = design.past()
    assert len(past) == 1 and past[0]["wall_s"] == rep["runs"]["features"]["wall_s"] and past[0]["length_m"] == 9


def test_main_stops_on_battery_between_runs(tmp_path, monkeypatch):
    ready(monkeypatch)
    answers = iter([True, True])
    monkeypatch.setattr(design.sr, "on_ac", lambda: next(answers, False))
    done, out = [], tmp_path / "o"
    assert design.main([case_file(tmp_path), str(out)], launcher=fake_launcher(done)) == 1
    assert done == ["features"] and "not launched: the machine went to battery power" in (out / "report.md").read_text()


def test_main_stops_after_a_failed_run_with_fills(tmp_path, monkeypatch):
    ready(monkeypatch)
    done, out = [], tmp_path / "o"
    assert design.main([case_file(tmp_path), str(out)], launcher=fake_launcher(done, spoil="features")) == 1
    assert done == ["features"] and "NOT VALID" in (out / "report.md").read_text()


def test_main_screen_runs_and_line(tmp_path, monkeypatch):
    ready(monkeypatch)
    done, out = [], tmp_path / "o"
    assert design.main([case_file(tmp_path), str(out), "--screen"], launcher=fake_launcher(done)) == 0
    assert len(done) == 6 and "Storm screened at nine units, 10 %: pass" in (out / "report.md").read_text()


def test_check_runs_nothing(tmp_path, monkeypatch, capsys):
    ready(monkeypatch, ac=False, clean=False)
    assert design.main([case_file(tmp_path, dict(CASE, storm=custom())), str(tmp_path / "o"), "--check"],
                       launcher=None) == 0
    printed = capsys.readouterr().out
    assert "no measured wall time" in printed and "over 3,600 s" in printed and "upper bound 6 h" in printed
    assert not (tmp_path / "o").exists()
