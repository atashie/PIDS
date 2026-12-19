"""The read-run driver builds the registered rows (5df0baf §2.4 N, §6, §7; §9 ruling 4) and no others."""
import importlib.util
import os

import pytest

import case

_spec = importlib.util.spec_from_file_location("n_runs", os.path.join(os.path.dirname(__file__), "..", "n_runs.py"))
n_runs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(n_runs)

F, G = ["F0", "F1", "F2", "F3"], ["G0", "G1", "G2"]


def _parse(a):
    """The case.py arguments as the case's parser reads them (the storm and construction names must exist)."""
    b = [x for x in a if x != "--fed"]
    d = dict(zip(b[0::2], b[1::2]))
    assert d["--storm"] in case.STORMS
    assert d["--construction"] in ("unit", "unit0")
    return d, "--fed" in a


def test_first_pass_rows_order_and_caps():
    jobs = n_runs.first_jobs()
    names = [j[0] for j in jobs]
    assert len(jobs) == 7 + 7 + 4 + 7 + 7 + 4 + 3 + 3 == 42
    assert len(set(names)) == len(names)
    rows = [n.split("_")[0] for n in names]
    assert rows == sorted(rows, key=["N1", "N2", "N3", "N5", "N6", "N7", "N4", "N8"].index)   # the table's order
    for n, cap, a in jobs:                                           # ruling 6: N8 at F3 has 55 min; every other 30 min
        assert cap == (3300.0 if n.startswith("N8") and n.endswith("_F3") else 1800.0)
        assert a[-2:] == ["--kind", "read"]
    want = {"N1": ("loam", "unit", "long", True, F + G), "N2": ("loam", "unit", "long", False, F + G),
            "N3": ("loam", "unit0", "long", False, F), "N5": ("clay", "unit", "long", True, F + G),
            "N6": ("clay", "unit", "long", False, F + G), "N7": ("clay", "unit0", "long", False, F),
            "N4": ("loam", "unit", "two", True, F[1:]), "N8": ("clay", "unit", "two", True, F[1:])}
    for row, (soil, cons, storm, fed, meshes) in want.items():
        got = [(_parse(a), n) for n, _c, a in jobs if n.split("_")[0] == row]
        assert [d["--mesh"] for (d, _f), _n in got] == meshes
        for (d, f), _n in got:
            assert (d["--soil"], d["--construction"], d["--storm"], f) == (soil, cons, storm, fed)
            assert "--tol" not in d and "--dt-max" not in d and "--eps" not in d   # the one setting


def test_floor_rows_at_W_and_F3():
    jobs = n_runs.floor_jobs("F2")
    assert len(jobs) == 6 * 2 + 2 * 2
    for n, cap, a in jobs:
        d, _f = _parse(a)
        assert ("--dt-max" in d) != ("--tol" in d)
        assert d.get("--dt-max", "0.00125") == "0.00125" and d.get("--tol", "1e-9") == "1e-9"   # half of 0.0025 d; ten times tighter
        assert cap == (3300.0 if n.startswith("N5") and d["--mesh"] == "F3" else 1800.0)   # ruling 4: 55 min
        assert d["--kind"] == "read"
    assert {(n.split("_")[0], _parse(a)[0]["--mesh"]) for n, _c, a in jobs} == \
        {(r, "F2") for r in ("N1", "N2", "N3", "N5", "N6", "N7")} | {("N1", "F3"), ("N5", "F3")}


def test_regularisation_rows():
    jobs = n_runs.regularisation_jobs("F1")
    got = {(n.split("_")[0], _parse(a)[0]["--mesh"], _parse(a)[0]["--eps"]) for n, _c, a in jobs}
    assert got == {(r, "F1", e) for r in ("N1", "N2", "N5", "N6") for e in ("2.5e-4", "1.25e-4")} | \
        {(r, "F2", e) for r in ("N1", "N5") for e in ("2.5e-4", "1.25e-4")}
    assert len(n_runs.regularisation_jobs("F3")) == 8                    # no level after F3


def test_cost_cases_are_N1_to_N8_at_W_whatever_W_is():
    """Codex A5: N11 times N1-N8 at W, generated from the rows' cases, not from the spatial table (N4, N8 at F0 too)."""
    for W in ("F0", "F1", "F2", "F3"):
        cc = n_runs.cost_cases(W)
        assert [r for r, _c in cc] == ["N1", "N2", "N3", "N5", "N6", "N7", "N4", "N8"]
        assert all(c[4] == W for _r, c in cc)
    assert n_runs.cost_cases("F0")[-1][1] == ("clay", "unit", "two", True, "F0")


def test_floors_at_F3_have_no_duplicates_and_N5_gets_55_min():
    """Codex A4: with W = F3 the floor runs of N1 and N5 at F3 appear once, and N5's have the 55 min cap (ruling 4)."""
    jobs = n_runs.floor_jobs("F3")
    names = [n for n, _c, _a in jobs]
    assert len(names) == len(set(names)) == 12
    for n, cap, a in jobs:
        assert cap == (3300.0 if n.startswith("N5") else 1800.0)


@pytest.mark.parametrize("used,running,want", [
    (0.0, [], (1800.0, False)),
    (19800.0 - 2000.0, [], (1800.0, False)),
    (19800.0 - 1000.0, [], (1000.0, True)),                          # the cap is cut to what is left
    (19800.0 - 2500.0, [1800.0], (700.0, True)),                     # a running job's whole cap is reserved
    (19800.0 - 1000.0, [1800.0], (None, False)),                     # nothing is left
    (19800.0 - 59.0, [], (None, False)),                             # under 60 s left: not launched
])
def test_budget_reserves_running_caps(used, running, want):
    """Codex A3: before a launch the full caps of the running jobs are reserved; the new job's cap is the smaller of its own
    and what is left; under 60 s left it does not start."""
    assert n_runs.plan_cap(1800.0, used, running, 19800.0) == want


@pytest.mark.parametrize("capped,cut,summary,want", [
    (False, False, "completed", "completed"), (False, False, "stalled", "stalled"),
    (True, False, None, "capped"),                                   # reached its registered cap: not complete (G3)
    (True, True, None, "stopped by the budget"),                     # reached a cap the budget cut: missing for its row
    (False, True, "completed", "completed")])
def test_ledger_labels(capped, cut, summary, want):
    """The reviewer's A3 distinction: a cap the budget shortened is not the registered cap."""
    assert n_runs.outcome_label(dict(capped=capped), summary, cut) == want


def test_cost_runs_refuse_a_busy_machine():
    """Codex A5: before each N11 run, no other unit2d run and no parflow process may be on the machine."""
    n_runs.check_alone([])
    with pytest.raises(SystemExit, match="not alone"):
        n_runs.check_alone(["123 parflow"])


def test_git_failure_stops_the_driver(monkeypatch):
    """Codex A9: a failed git command is an error, never a clean tree."""
    monkeypatch.setattr(n_runs, "HERE", "/")
    with pytest.raises(RuntimeError, match="git"):
        n_runs.clean()


def test_two_levels_run_each_case_once_registered_first():
    """The reviewer's supplement S3: N9-N11 may run at the registered level and at W_tot. The registered level's runs come
    first; a run named at both (the floors of N1 and N5 at F3) runs once, with its registered cap."""
    one, two = n_runs.floor_jobs("F2"), n_runs.floor_jobs(["F2", "F3"])
    names = [n for n, _c, _a in two]
    assert len(names) == len(set(names)) == 16 + 8                    # F3 adds N2, N3, N6, N7 at F3 (2 changes each)
    assert two[:len(one)] == one
    for n, cap, _a in two:
        assert cap == (3300.0 if n.startswith("N5") and "_F3_" in n else 1800.0)
    r = n_runs.regularisation_jobs(["F1", "F2"])
    rn = [n for n, _c, _a in r]
    assert len(rn) == len(set(rn)) and rn[:12] == [n for n, _c, _a in n_runs.regularisation_jobs("F1")]
    cc = n_runs.cost_cases(["F2", "F1"])
    assert [c[4] for _r, c in cc] == ["F2"] * 8 + ["F1"] * 8


def test_N10_gives_N5_at_F3_55_min():
    """The reviewer's go ruling (caps), 2026-12-18: N5 at F3 at eps/2 and eps/4 have 55 min; every other N10 run 30 min."""
    for W in ("F2", ["F2", "F1"]):
        for n, cap, _a in n_runs.regularisation_jobs(W):
            assert cap == (3300.0 if n.startswith("N5") and "_F3_" in n else 1800.0)
    assert sum(1 for n, cap, _a in n_runs.regularisation_jobs("F2") if cap == 3300.0) == 2


def test_a_run_in_the_ledger_is_reused_never_rerun(tmp_path, monkeypatch):
    """The reviewer's go ruling (order), 2026-12-18: a run already in the ledger is skipped whatever its outcome and listed
    as reused (reused.jsonl); it is never launched again."""
    import json
    monkeypatch.setattr(n_runs, "ROOT", str(tmp_path))
    monkeypatch.setattr(n_runs, "LEDGER", str(tmp_path / "ledger.jsonl"))
    monkeypatch.setattr(n_runs, "REUSED", str(tmp_path / "reused.jsonl"))
    monkeypatch.setattr(n_runs, "on_ac", lambda: True)
    monkeypatch.setattr(n_runs, "clean", lambda: True)
    launched = []

    class _P:
        def poll(self):
            return 0

    def fake_launch(name, cap, a):
        launched.append(name)
        os.makedirs(os.path.join(str(tmp_path), name))
        return _P(), os.path.join(str(tmp_path), name), 0.0
    monkeypatch.setattr(n_runs, "launch", fake_launch)
    with open(tmp_path / "ledger.jsonl", "w") as f:
        f.write(json.dumps(dict(name="a", wall_s=10.0, outcome="completed")) + "\n")
        f.write(json.dumps(dict(name="b", wall_s=1800.0, outcome="capped")) + "\n")
    n_runs.run_list([("a", 1800.0, []), ("b", 1800.0, []), ("c", 1800.0, [])], parallel=1)
    assert launched == ["c"]
    reused = [json.loads(l)["name"] for l in open(tmp_path / "reused.jsonl")]
    assert reused == ["a", "b"]
    names = [json.loads(l)["name"] for l in open(tmp_path / "ledger.jsonl")]
    assert names == ["a", "b", "c"]                                  # the ledger keeps one entry per run
