"""The chain record's readers (prototype/unit2d/reading_chain/; written after the readers, which wrote the record's _v2 files
unchanged): the reading times come from the registration by storm; H5 fails a capped run; the version check sees any
difference; C11's reader marks a unit that did not complete as not reached."""
import json
import os
import sys

import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "reading_chain"))
import compare_chain_versions as ccv  # noqa: E402
import read_c11  # noqa: E402
import read_chains  # noqa: E402
import read_pair  # noqa: E402

import chain9  # noqa: E402
import strip9  # noqa: E402
from solver import Settings  # noqa: E402

PH = [("storm", 0.5, 0.01), ("rec", 0.0, 0.005)]


def test_reading_times_by_storm():
    assert read_pair.READINGS == {"long": ("storm", "end"), "two": ("s1", "gap", "s2", "end")}


@pytest.fixture(scope="module")
def pair(tmp_path_factory):
    root = tmp_path_factory.mktemp("pair")
    sd, cd = str(root / "S"), str(root / "C")
    strip9.run(sd, "loam", PH, "F0", "inhouse", 5e-4, Settings(), kind="test")
    chain9.run_chain(cd, "loam", PH, "F0", "inhouse", Settings(), kind="test")
    for d in (sd, cd):
        json.dump(dict(capped=False, wall_s=1.0), open(d + ".cap.json", "w"))
    return root, sd, cd


def test_a_pair_is_read_with_the_registered_list(pair):
    root, sd, cd = pair
    r = read_pair.main(sd, cd, str(root / "r1.json"), "long")
    assert r["strip"]["h5"] and r["chain"]["h5"] and r["h2_read"]
    assert {k.split(" ", 1)[1] for k in r["h2"]["e"] if k.startswith("u1 ")} == \
        {f"{q}@{t}" for q in ("F", "CI", "passed_on", "Xout") for t in ("storm", "end")} | {"Sf_max", "psi_b_max", "t95"}


def test_a_capped_run_fails_h5(pair, monkeypatch):
    root, sd, cd = pair
    json.dump(dict(capped=True, wall_s=1.0), open(sd + ".cap.json", "w"))
    json.dump(dict(capped=True, wall_s=1.0), open(cd + ".cap.json", "w"))
    r = read_pair.main(sd, cd, str(root / "r2.json"), "long")
    assert not r["strip"]["h5"] and not r["chain"]["h5"]
    monkeypatch.setattr(read_chains, "ROOT", str(root))
    assert not read_chains.h0h5("C")["h5"]
    for d in (sd, cd):
        json.dump(dict(capped=False, wall_s=1.0), open(d + ".cap.json", "w"))


def test_the_version_check_sees_a_difference(tmp_path, monkeypatch):
    monkeypatch.setattr(ccv, "R", str(tmp_path))
    monkeypatch.setattr(ccv, "PAIRS", ["x"])
    json.dump({"a": 1.0, "b": [1, 2]}, open(tmp_path / "x.json", "w"))
    json.dump({"a": 1.0, "b": [1, 2]}, open(tmp_path / "x_v2.json", "w"))
    ccv.main(str(tmp_path / "same.json"))
    assert json.load(open(tmp_path / "same.json"))["total_differ"] == 0
    json.dump({"a": 1.5, "b": [1, 2]}, open(tmp_path / "x_v2.json", "w"))
    ccv.main(str(tmp_path / "diff.json"))
    assert json.load(open(tmp_path / "diff.json"))["total_differ"] == 1


def test_c11_reader_marks_an_incomplete_unit_not_reached(pair, tmp_path, monkeypatch):
    """Four levels of a short chain, the finest with its last unit removed: that unit's readings and the outlet's are not
    reached; the others are read."""
    root, _sd, cd = pair
    import shutil
    levels = []
    for lv in ("F0", "F1", "F2", "F3"):
        d = tmp_path / f"c_{lv}"
        shutil.copytree(cd, d)
        levels.append((lv, d.name))
    shutil.rmtree(tmp_path / "c_F3" / "u9")
    os.makedirs(tmp_path / "c_F3" / "u9")
    monkeypatch.setattr(read_c11, "R", str(tmp_path))
    monkeypatch.setattr(read_c11, "LEVELS", tuple(levels))
    rows = {f"u{k} passed_on@end": dict(ok=False) for k in (1, 9)}
    rows["end t90"] = dict(ok=False)
    json.dump(dict(loam=dict(rows=rows)), open(tmp_path / "read_h3.json", "w"))
    read_c11.main(str(tmp_path / "c11.json"))
    out = json.load(open(tmp_path / "c11.json"))
    assert out["summary"]["read"] == 1 and set(out["summary"]["unread_capped"]) == {"u9 passed_on@end", "end t90"}
