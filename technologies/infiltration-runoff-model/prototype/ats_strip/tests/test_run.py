"""The runner (run_ats.py) with a stand-in for pmset, docker and caffeinate: the gates before a launch, the command, the
records. Nothing is launched."""
import json
import os
import subprocess
import sys

import pytest

import run_ats as ra
import spec as sp

CLEAN = dict(head="abc", tree_clean=True, tree_status=[], files=[dict(path="x.py", tracked=True, dirty=False, blob="1")])
DIRTY = dict(head="abc", tree_clean=False, tree_status=[" M x.py"],
             files=[dict(path="x.py", tracked=True, dirty=True, blob="2")])


class Fake:
    def __init__(self, work, power="AC Power", image=ra.IMAGE_ID, exists=True, binds=None, busy=False, gen_rc=0,
                 run_rc=0, left=False, folders=(), folders_after=None):
        self.work, self.power, self.image, self.exists, self.busy = str(work), power, image, exists, busy
        self.folders = list(folders)                                  # run folders of the ATS processes in ats_strip
        self.folders_after = list(folders if folders_after is None else folders_after)
        self.binds = binds if binds is not None else ra.binds(self.work)
        self.gen_rc, self.run_rc, self.left, self.calls = gen_rc, run_rc, left, []

    def __call__(self, cmd, stdout=None, **kw):
        self.calls.append(list(cmd))
        rc, out = 0, ""
        if cmd[0] == "pmset":
            out = f"Now drawing from '{self.power}'\n -InternalBattery-0\n"
        elif cmd[:2] == ["docker", "inspect"]:
            if self.exists:
                out = json.dumps([dict(Image=self.image, State=dict(Running=True), HostConfig=dict(Binds=self.binds))])
            else:
                rc = 1
        elif cmd[:2] == ["docker", "run"]:
            self.exists = True
        elif cmd[:2] == ["docker", "ps"]:
            out = "ats\nats_strip\n"
        elif cmd[:2] == ["docker", "top"]:
            busy = self.busy is True or (bool(self.busy) and cmd[2] in self.busy)
            out = "UID PID CMD\namanzi 1 sleep infinity\n" + ("amanzi 2 mpiexec -n 4 ats x.xml\n" if busy else "")
        elif cmd[:2] == ["docker", "exec"] and cmd[3:5] == ["sh", "-c"]:
            names = self.folders_after if self.launched() else self.folders
            out = "".join(f"{ra.IN_WORK}/{n}\n" if n != "unknown" else "unknown\n" for n in names)
        elif cmd[:2] == ["docker", "exec"] and "pgrep" in cmd:
            rc = 0 if self.left else 1
        elif cmd[:2] == ["docker", "exec"]:                                  # the generator
            rc = self.gen_rc
            run_dir = os.path.join(self.work, os.path.basename(cmd[-2]))
            if not rc:
                for n in ("case.exo", "case.xml", "spec.json"):
                    open(os.path.join(run_dir, n), "w").write("made up")
        elif cmd[0] == "caffeinate":
            rc = self.run_rc
            stdout.write("made-up log\n")
            run_dir = os.path.join(self.work, os.path.basename(cmd[cmd.index("-w") + 1]))
            open(os.path.join(run_dir, "obs.dat"), "w").write("made up")
        else:
            raise AssertionError(cmd)
        return subprocess.CompletedProcess(cmd, rc, stdout=out, stderr="")

    def launched(self):
        return [c for c in self.calls if c[0] == "caffeinate"]


@pytest.fixture
def clean(monkeypatch):
    monkeypatch.setattr(ra, "manifest", lambda: CLEAN)


ARGS = ["n1", "--soil", "loam", "--level", "0", "--n-units", "1", "--kind", "smoke", "--cap", "600"]


def go(tmp_path, fake, args=ARGS):
    return ra.main(args, sh=fake, work=str(tmp_path))


def _js(tmp_path, *p):
    return json.load(open(os.path.join(tmp_path, *p)))


def test_a_smoke_run_is_launched_and_recorded(tmp_path, clean):
    fake = Fake(tmp_path)
    assert go(tmp_path, fake) == 0
    (cmd,) = fake.launched()
    assert cmd == ["caffeinate", "-s", "-i", "docker", "exec", "-w", "/home/amanzi_user/work/n1", "ats_strip", "timeout",
                   "-k", "10", "600", "mpiexec", "-n", "4", "ats", "case.xml"]
    done = _js(tmp_path, "n1", "done.json")
    assert done["rc"] == 0 and done["capped"] is False and done["kind"] == "smoke" and done["wall_s"] >= 0
    assert done["leftover_ats"] is False and set(done["outputs"]) >= {"case.xml", "case.exo", "obs.dat", "run.log"}
    st = _js(tmp_path, "n1", "settings.json")
    assert sp.Spec.from_dict(st["spec"]) == sp.Spec("loam", level=0, n_units=1)
    assert st["cap_s"] == 600 and st["ranks"] == 4 and st["manifest"] == CLEAN and st["image"] == ra.IMAGE_ID
    assert _js(tmp_path, "n1", "spec_in.json") == st["spec"]


def test_the_options_reach_the_spec(tmp_path, clean):
    fake = Fake(tmp_path)
    go(tmp_path, fake, ["c", "--soil", "clay", "--level", "1", "--n-units", "9", "--control", "--nltol", "1e-7", "--kr",
                        "arithmetic mean", "--max-dt", "21.6", "--precon", "amesos: klu", "--min-its", "13", "--partitioner",
                        "metis", "--kr-smooth", "2e-5", "--kind", "smoke", "--cap", "10", "--ranks", "2"])
    assert sp.Spec.from_dict(_js(tmp_path, "c", "spec_in.json")) == sp.Spec(
        "clay", level=1, n_units=9, features=False, nltol=1e-7, kr="arithmetic mean", max_dt=21.6, precon="amesos: klu",
        min_its=13, partitioner="metis", kr_smooth=2e-5)
    assert fake.launched()[0][-6:] == ["10", "mpiexec", "-n", "2", "ats", "case.xml"]


@pytest.mark.parametrize("rc", [124, 137])
def test_a_capped_run_says_so(tmp_path, clean, rc):
    assert go(tmp_path, Fake(tmp_path, run_rc=rc)) == 1
    done = _js(tmp_path, "n1", "done.json")
    assert done["capped"] is True and done["rc"] == rc


def test_an_existing_run_is_refused_before_anything(tmp_path, clean):
    os.makedirs(tmp_path / "n1")
    fake = Fake(tmp_path)
    with pytest.raises(SystemExit):
        go(tmp_path, fake)
    assert fake.calls == []


@pytest.mark.parametrize("name", ["../n", "a/b", "", "."])
def test_a_name_is_a_plain_folder_name(tmp_path, clean, name):
    fake = Fake(tmp_path)
    with pytest.raises(SystemExit):
        go(tmp_path, fake, [name] + ARGS[1:])
    assert fake.calls == []


@pytest.mark.parametrize("kw", [dict(power="Battery Power"), dict(image="sha256:other"), dict(busy=True),
                                dict(binds=["/elsewhere:/home/amanzi_user/work"])])
def test_no_launch(tmp_path, clean, kw):
    fake = Fake(tmp_path, **kw)
    with pytest.raises(SystemExit):
        go(tmp_path, fake)
    assert not fake.launched() and not os.path.exists(tmp_path / "n1")


def test_battery_is_seen_before_docker_is_touched(tmp_path, clean):
    fake = Fake(tmp_path, power="Battery Power")
    with pytest.raises(SystemExit):
        go(tmp_path, fake)
    assert [c[0] for c in fake.calls] == ["pmset"]


def test_a_read_run_needs_a_clean_tree(tmp_path, monkeypatch):
    monkeypatch.setattr(ra, "manifest", lambda: DIRTY)
    fake = Fake(tmp_path)
    args = [a if a != "smoke" else "read" for a in ARGS]
    with pytest.raises(SystemExit):
        go(tmp_path, fake, args)
    assert not fake.launched() and not os.path.exists(tmp_path / "n1")
    assert go(tmp_path, fake) == 0                                    # a smoke run goes, and its record says the tree is not clean
    assert _js(tmp_path, "n1", "settings.json")["manifest"]["tree_clean"] is False


def test_a_missing_container_is_made_with_the_code_read_only(tmp_path, clean):
    fake = Fake(tmp_path, exists=False)
    assert go(tmp_path, fake) == 0
    (make,) = [c for c in fake.calls if c[:2] == ["docker", "run"]]
    assert make[-3:] == [ra.IMAGE, "sleep", "infinity"] and "ats_strip" in make
    mounts = [make[i + 1] for i, a in enumerate(make) if a == "-v"]
    assert mounts == ra.binds(str(tmp_path)) and mounts[0].endswith(":/home/amanzi_user/proto:ro")


def test_a_failed_generator_launches_nothing(tmp_path, clean):
    fake = Fake(tmp_path, gen_rc=1)
    assert go(tmp_path, fake) == 1
    assert not fake.launched() and _js(tmp_path, "n1", "done.json")["stage"] == "generate"


def test_leftover_processes_are_recorded(tmp_path, clean):
    assert go(tmp_path, Fake(tmp_path, left=True)) == 1
    assert _js(tmp_path, "n1", "done.json")["leftover_ats"] is True


def test_every_repository_file_a_reading_imports_is_in_the_manifest():
    code = ("import sys; sys.path.insert(0, %r); import read_case as rc, spec as sp; "
            "rc.inhouse_start_water_m3(sp.Spec('loam', level=0, n_units=1)); "
            "print('\\n'.join(m.__file__ for m in list(sys.modules.values()) if getattr(m, '__file__', None)))" % ra.HERE)
    seen = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True).stdout.split("\n")
    root = os.path.realpath(os.path.join(ra.HERE, "..", ".."))
    used = {os.path.realpath(f) for f in seen if f and os.path.realpath(f).startswith(root + os.sep) and ".venv" not in f}
    assert used and not used - {os.path.realpath(f) for f in ra.FILES}


def test_the_manifest_lists_what_a_run_and_its_reading_use():
    man = ra.manifest()
    have = {os.path.basename(f["path"]) for f in man["files"]}
    assert have >= {"spec.py", "ats_xml.py", "make_case.py", "read_case.py", "run_ats.py", "meshing_ats.py",
                    "ref_hillslope_inf.xml", "mesh.py", "curves.py", "chain_read.py", "unitmesh_marks.py", "case.py",
                    "model.py", "strip9.py", "meters.py", "series_runon.py", "solver.py"}
    assert all(len(f["blob"]) == 40 for f in man["files"])


# ---- runs at the same time ------------------------------------------------------------------------------------------------
def pair(name, concurrent):
    return [name] + ARGS[1:] + ["--concurrent", str(concurrent), "--ranks", "1"]


@pytest.fixture
def other(tmp_path):
    """Another runner that holds its place, as main() holds it, until the test ends."""
    held = []

    def hold(name, concurrent):
        held.append(ra.claim(str(tmp_path), name, concurrent))

    yield hold
    for h in held:
        h.release()


def test_one_run_at_a_time_is_the_default_and_is_recorded(tmp_path, clean):
    assert go(tmp_path, Fake(tmp_path)) == 0
    st, done = _js(tmp_path, "n1", "settings.json"), _js(tmp_path, "n1", "done.json")
    assert st["concurrent"] == 1 and st["going_at_launch"] == ["n1"] and done["going_at_end"] == ["n1"]


@pytest.mark.parametrize("extra", [["--concurrent", "0", "--ranks", "1"], ["--concurrent", "5", "--ranks", "1"],
                                   ["--concurrent", "2"], ["--concurrent", "2", "--ranks", "2"]])
def test_runs_at_the_same_time_have_one_rank_and_a_maximum(tmp_path, clean, extra):
    fake = Fake(tmp_path)
    with pytest.raises(SystemExit):
        go(tmp_path, fake, ARGS + extra)
    assert fake.calls == [] and not os.path.exists(tmp_path / "n1")


def test_a_run_joins_another_and_both_are_recorded(tmp_path, clean, other):
    other("o1", 4)
    fake = Fake(tmp_path, busy=("ats_strip",), folders=["o1"])
    assert go(tmp_path, fake, pair("n1", 4)) == 0
    assert fake.launched()[0][-6:] == ["600", "mpiexec", "-n", "1", "ats", "case.xml"]
    st, done = _js(tmp_path, "n1", "settings.json"), _js(tmp_path, "n1", "done.json")
    assert st["concurrent"] == 4 and st["going_at_launch"] == ["n1", "o1"] and done["going_at_end"] == ["n1", "o1"]


@pytest.mark.parametrize("kw", [dict(folders=["orphan"]), dict(folders=["o1", "orphan"]), dict(folders=["unknown"]),
                                dict(busy=("ats",))])
def test_a_run_does_not_join_an_ats_that_no_runner_holds(tmp_path, clean, other, kw):
    other("o1", 4)
    fake = Fake(tmp_path, **kw)
    with pytest.raises(SystemExit):
        go(tmp_path, fake, pair("n1", 4))
    assert not fake.launched() and not os.path.exists(tmp_path / "n1")


def test_the_default_waits_for_no_one_and_is_refused_beside_a_runner(tmp_path, clean, other):
    other("o1", 4)                                             # its case is being made: no ATS process yet
    fake = Fake(tmp_path)
    with pytest.raises(SystemExit):
        go(tmp_path, fake)
    assert not fake.launched() and not os.path.exists(tmp_path / "n1")


def test_no_run_joins_a_default_run(tmp_path, clean, other):
    other("o1", 1)
    fake = Fake(tmp_path, folders=["o1"])
    with pytest.raises(SystemExit):
        go(tmp_path, fake, pair("n1", 4))
    assert not fake.launched() and not os.path.exists(tmp_path / "n1")


@pytest.mark.parametrize("stated,asked", [(2, 2), (2, 4), (4, 2)])
def test_the_smallest_stated_maximum_holds(tmp_path, clean, other, stated, asked):
    other("o1", stated)
    other("o2", stated)
    fake = Fake(tmp_path, folders=["o1", "o2"])
    with pytest.raises(SystemExit):
        go(tmp_path, fake, pair("n1", asked))
    assert not fake.launched() and not os.path.exists(tmp_path / "n1")


def test_a_place_is_free_again_after_the_run_and_after_a_refusal(tmp_path, clean):
    with pytest.raises(SystemExit) as refused:        # its traceback keeps the refused frame: only release() frees the place
        go(tmp_path, Fake(tmp_path, busy=True))
    assert go(tmp_path, Fake(tmp_path)) == 0 and refused.traceback
    assert go(tmp_path, Fake(tmp_path), ["n2"] + ARGS[1:]) == 0
    assert go(tmp_path, Fake(tmp_path, run_rc=124), pair("n3", 2)) == 1
    assert go(tmp_path, Fake(tmp_path), ["n4"] + ARGS[1:]) == 0


@pytest.mark.parametrize("after,left", [(["o1"], False), (["o1", "n1"], True)])
def test_a_run_counts_only_its_own_leftover_processes(tmp_path, clean, other, after, left):
    other("o1", 2)
    fake = Fake(tmp_path, folders=["o1"], folders_after=after, left=True)     # the other run's ats is there at the end
    assert go(tmp_path, fake, pair("n1", 2)) == (1 if left else 0)
    assert _js(tmp_path, "n1", "done.json")["leftover_ats"] is left


def test_the_folder_listing_asks_the_container_for_each_ats_process(tmp_path, clean, other):
    other("o1", 2)
    fake = Fake(tmp_path, folders=["o1"], folders_after=[])
    assert go(tmp_path, fake, pair("n1", 2)) == 0
    asks = [c for c in fake.calls if c[3:5] == ["sh", "-c"]]
    assert asks and all(c[:3] == ["docker", "exec", "ats_strip"] and "pgrep -x ats" in c[5]
                        and "/proc/$p/cwd" in c[5] and "unknown" in c[5] for c in asks)
