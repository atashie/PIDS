"""The mesh and step screen of the no-fill control (registration 2026-12-27-control-screen), written before the reader and
the launcher. It reads the archived runs of record f6dcf7a (D1, D2, A1, A3, SS2); made-up runs are copies of D1 and D2."""
import json
import os
import shutil
import sys

import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "reading_strip"))
import control_runs as crun  # noqa: E402
import read_control as rc  # noqa: E402
import read_strip as rs  # noqa: E402

ARCHIVES = [rs.run_dir(c) for c in ("D1", "D2", "A1", "A3", "SS2")]
needs_archives = pytest.mark.skipif(not all(os.path.isdir(d) for d in ARCHIVES), reason="the archived runs are not here")


@needs_archives
def test_a_control_against_itself_gives_78_readings_all_zero():
    for code in ("D1", "D2"):
        e = rc.pair_e(rs.run_dir(code), rs.run_dir(code))
        assert len(e) == 78 == rc.N_READINGS and set(e.values()) == {0.0}
        assert not any(k.endswith(("Sf_max", "psi_b_max", "t95")) for k in e)
        assert sum(k.startswith("end ") for k in e) == 6


@needs_archives
def test_on_a_pair_with_fills_the_78_readings_are_read_strip_s():
    a, b = rs.run_dir("A1"), rs.run_dir("SS2")
    full, e = rs.pair_e(a, b), rc.pair_e(a, b)
    assert len(full) == 105 and len(e) == 78 and any(v > 0 for v in e.values())
    assert all(e[k] == full[k] for k in e)
    assert {k.split(" ", 1)[1] for k in set(full) - set(e)} == {"Sf_max", "psi_b_max", "t95"}


@needs_archives
def test_two_archived_mesh_levels_differ_in_nothing_the_screen_does_not_allow():
    # A1 (loam F1) and A3 (loam F2, half step) have fills, so only those two things are against the K2 pair.
    assert rc.not_registered(rs.run_dir("A1"), rs.run_dir("A3"), "loam", "K2") == ["dt_max", "features"]


def test_each_run_is_its_part_d_control_with_one_change():
    want = dict(G1=("D1", "F1", None, 10800.0), G2=("D1", "F2", "0.00125", 10800.0),
                G3=("D2", "F2", None, 21600.0), G4=("D2", "F1", "0.00125", 10800.0))
    assert list(crun.RUNS) == list(want)
    for code, (base, mesh, dt, cap) in want.items():
        j, d = crun.job(code), crun.sr.run_job(base)
        expect = list(d["cmd"])
        expect[2] = j["out"]
        expect[expect.index("--unit-mesh") + 1] = mesh
        if dt:
            expect += ["--dt-max", dt]
        assert j["cmd"] == expect and j["cap"] == cap and "--no-features" in j["cmd"]
        assert os.path.dirname(j["out"]) == crun.ROOT
    assert os.path.basename(crun.job("G2")["out"]) == "G2_loam_F2_N9_S0.1_control_dt0.5"
    assert os.path.basename(crun.job("G3")["out"]) == "G3_clay_F2_N9_S0.1_control"


def test_the_launcher_stops_before_a_run_it_cannot_make(tmp_path, monkeypatch):
    calls = []
    monkeypatch.setattr(crun, "ROOT", str(tmp_path))
    monkeypatch.setattr(crun.subprocess, "run", lambda *a, **k: calls.append(a))
    monkeypatch.setattr(crun.sr, "_ready", lambda name: (_ for _ in ()).throw(SystemExit("on battery")))
    with pytest.raises(SystemExit, match="on battery"):
        crun.run("G1")
    monkeypatch.setattr(crun.sr, "_ready", lambda name: None)
    os.makedirs(crun.job("G1")["out"])
    with pytest.raises(SystemExit, match="exists"):
        crun.run("G1")
    assert calls == []
    crun.run("G2")
    cmd = calls[0][0]
    assert cmd[1].endswith("capped_any.py") and cmd[2] == "10800.0" and cmd[3] == crun.job("G2")["out"]
    assert cmd[5:] == crun.job("G2")["cmd"]


def _made_up(code, base, root, mesh=None, dt=None):
    """A copy of the archived control `base`, with the settings that run `code` saves."""
    src, d = rs.run_dir(base), str(root / code)
    os.makedirs(d)
    for f in ("summary.json", "settings.json", "series.npz", "steps.csv"):
        shutil.copy(os.path.join(src, f), os.path.join(d, f))
    shutil.copy(src + ".cap.json", d + ".cap.json")

    def change(st):
        if mesh:
            st.update(unit_mesh=mesh, mesh=f"STRIP9x{mesh}", nx=st["nx"] + 1, nz=st["nz"] + 1, cells=st["cells"] + 1,
                      unknowns=st["unknowns"] + 1)
        if dt:
            st["solver"]["dt_max"] = dt
        st["started"], st["pid"] = "later", 1
        st["git"]["head"] = "a later commit"
    _edit(d, "settings.json", change)
    return d


def _edit(d, name, fn):
    p = os.path.join(d, name)
    x = json.load(open(p))
    fn(x)
    json.dump(x, open(p, "w"))


@pytest.fixture
def made(tmp_path):
    return dict(D1=rs.run_dir("D1"), D2=rs.run_dir("D2"), G1=_made_up("G1", "D1", tmp_path, mesh="F1"),
                G2=_made_up("G2", "D1", tmp_path, dt=0.00125), G3=_made_up("G3", "D2", tmp_path, mesh="F2"),
                G4=_made_up("G4", "D2", tmp_path, dt=0.00125))


def _bump(d, unit, amount):
    def fn(s):
        s["readings"]["rec"]["F"][unit] += amount
    _edit(d, "summary.json", fn)


@needs_archives
def test_both_screens_pass_and_the_largest_e_is_given(made):
    r = rc.screen(made)
    for soil in ("loam", "clay"):
        assert r[soil]["outcome"] == "Control screened at nine units"
        for k in ("K2", "K3"):
            p = r[soil][k]
            assert p["ok"] and p["n_readings"] == 78 and p["over"] == {} and p["worst"][1] == 0.0
    assert r["loam"]["K2"]["pair"] == ["G1", "D1"] and r["clay"]["K2"]["pair"] == ["D2", "G3"]
    assert r["clay"]["K3"]["pair"] == ["G4", "D2"]


@needs_archives
def test_k3_has_its_own_mark(made):
    F = json.load(open(os.path.join(made["D1"], "summary.json")))["readings"]["rec"]["F"][4]
    mark = max(0.02 * abs(F), 0.5)
    _bump(made["G1"], 4, 0.5 * mark)                              # under 1 mark: K2 passes
    _bump(made["G2"], 4, 0.5 * mark)                              # over 0.25 mark: K3 does not
    r = rc.screen(made)["loam"]
    assert r["K2"]["ok"] and not r["K3"]["ok"] and list(r["K3"]["over"]) == ["u5 F@end"]
    assert r["K2"]["worst"][0] == "u5 F@end" and r["K2"]["worst"][1] == pytest.approx(0.5)
    assert r["outcome"] == "Control screen not passed"
    assert rc.screen(made)["clay"]["outcome"] == "Control screened at nine units"


@needs_archives
def test_a_capped_run_gives_no_reading_for_its_pair(made):
    _edit(os.path.dirname(made["G3"]), "G3.cap.json", lambda c: c.update(capped=True, returncode=-9))
    r = rc.screen(made)["clay"]
    assert not r["K2"]["ok"] and "capped" in r["K2"]["why"] and "e" not in r["K2"]
    assert r["outcome"] == "Control screen not passed" and r["K3"]["ok"]


@needs_archives
def test_a_run_that_is_not_the_registered_one_is_not_read(made):
    _edit(made["G1"], "settings.json", lambda st: st.update(z_table=0.15))
    _edit(made["G2"], "settings.json", lambda st: st["solver"].update(dt_max=0.0025))
    _edit(made["G3"], "settings.json", lambda st: st.update(unit_mesh="F1"))
    _edit(made["G4"], "settings.json", lambda st: st["git"]["files"][-1].update(blob="another"))
    r = rc.screen(made)
    for soil, k, word in (("loam", "K2", "z_table"), ("loam", "K3", "dt_max"), ("clay", "K2", "unit_mesh"),
                          ("clay", "K3", "code")):
        assert not r[soil][k]["ok"] and word in r[soil][k]["why"] and "e" not in r[soil][k], (soil, k)


@needs_archives
def test_the_json_is_written_once(made, tmp_path):
    out = str(tmp_path / "r.json")
    rc.read_all(out, made)
    assert json.load(open(out))["loam"]["outcome"] == "Control screened at nine units"
    with pytest.raises(SystemExit, match="not rewritten"):
        rc.read_all(out, made)


@needs_archives
def test_a_reading_with_no_value_fails(made):
    _edit(made["G1"], "summary.json", lambda s: s["readings"]["rec"]["F"].__setitem__(0, None))
    r = rc.screen(made)["loam"]
    assert not r["K2"]["ok"] and r["outcome"] == "Control screen not passed"
    assert "K5" in r["K2"]["why"] and "e" not in r["K2"]
