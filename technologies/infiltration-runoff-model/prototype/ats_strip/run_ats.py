#!/usr/bin/env python3
"""One ATS strip run: gates, the case (generated inside the container), the launch under a cap, the records, into
~/parflow-runs/ats_strip/NAME. A run is never written over.

  run_ats.py NAME --soil loam --level 1 --n-units 9 [--control] [--nltol X] [--kr K] [--max-dt S] --kind smoke|read
             --cap SECONDS [--ranks 4] [--concurrent 1]

Refused: on battery; if the run is there; if the container is not the pinned image with these mounts; if an ATS run is
already going in any container; a read run unless every manifest file is tracked and unchanged and the tree is clean.
--concurrent N (at most 4, with --ranks 1) lets this run go beside others of this runner that asked for N > 1 too: at most
the smallest N any of them stated, and no ATS process that none of them holds.
Writes spec_in.json, gen.log, settings.json (spec, cap, manifest, the runs going at launch), run.log and done.json (wall,
exit code, capped, leftover processes, the runs going at the end, hashes)."""
import argparse
import contextlib
import fcntl
import hashlib
import json
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.realpath(__file__))
PROTO = os.path.dirname(HERE)
UNIT2D = os.path.join(PROTO, "unit2d")
sys.path[:0] = [HERE, UNIT2D]
import case  # noqa: E402
import spec as sp  # noqa: E402

WORK = os.path.expanduser("~/parflow-runs/ats_strip")
CONTAINER = "ats_strip"
IMAGE = "metsi/ats:ats-1.6-latest"
IMAGE_ID = "sha256:aa4894fa5393c24931f8b097024d410759ab3e22f04330cb4be2e10f7d52e222"
IN_PROTO, IN_WORK = "/home/amanzi_user/proto", "/home/amanzi_user/work"
MAX_CONCURRENT = 4                                               # runs of one rank that may go at the same time
FOLDERS = "for p in $(pgrep -x ats); do readlink /proc/$p/cwd || echo unknown; done"
FILES = [os.path.join(HERE, n) for n in ("spec.py", "ats_xml.py", "make_case.py", "read_case.py", "run_ats.py",
                                         "vendor/meshing_ats.py", "vendor/ref_hillslope_inf.xml")] \
    + [os.path.join(UNIT2D, n) for n in ("case.py", "chain_read.py", "curves.py", "mesh.py", "meters.py", "model.py",
                                         "series_runon.py", "solver.py", "strip9.py")] \
    + [os.path.join(PROTO, "..", "parflow", "cases", "unitmesh_marks.py")]


def manifest():
    """case.manifest's form, over the files a run and its reading use."""
    root = case.git("rev-parse", "--show-toplevel").strip()
    rel = sorted(os.path.relpath(os.path.realpath(f), os.path.realpath(root)) for f in FILES)
    tracked = set(case.git("-C", root, "ls-files", "--", *rel).split())
    dirty = {line[3:] for line in case.git("-C", root, "status", "--porcelain", "--", *rel).splitlines()}
    blobs = case.git("-C", root, "hash-object", "--", *rel).split()
    status = case.git("-C", root, "status", "--porcelain").splitlines()
    return dict(head=case.git("rev-parse", "HEAD").strip(), tree_clean=(status == []), tree_status=status,
                files=[dict(path=r, tracked=r in tracked, dirty=(r in dirty or r not in tracked), blob=b)
                       for r, b in zip(rel, blobs, strict=True)])


def binds(work):
    return [f"{PROTO}:{IN_PROTO}:ro", f"{work}:{IN_WORK}"]


def _out(sh, cmd):
    r = sh(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f"{' '.join(cmd[:3])} failed ({r.returncode}): {r.stderr.strip()}")
    return r.stdout


def on_mains(sh):
    return "AC Power" in _out(sh, ["pmset", "-g", "batt"]).split("\n")[0]


def ensure_container(sh, work):
    look = lambda: sh(["docker", "inspect", CONTAINER], capture_output=True, text=True)      # noqa: E731
    r = look()
    if r.returncode != 0:
        mounts = [x for b in binds(work) for x in ("-v", b)]
        _out(sh, ["docker", "run", "-d", "--name", CONTAINER, *mounts, IMAGE, "sleep", "infinity"])
        r = look()
    info = json.loads(r.stdout)[0]
    if not info["State"]["Running"]:
        _out(sh, ["docker", "start", CONTAINER])
    if info["Image"] != IMAGE_ID or sorted(info["HostConfig"]["Binds"]) != sorted(binds(work)):
        raise SystemExit(f"container {CONTAINER} is not the pinned one: {info['Image']} {info['HostConfig']['Binds']}")


def ats_folders(sh):
    """The working folder of every ATS process in this runner's container."""
    return [x for x in _out(sh, ["docker", "exec", CONTAINER, "sh", "-c", FOLDERS]).split("\n") if x]


def check_idle(sh, others=()):
    """No ATS in any container, but for the runs of this runner (others, by name) that this run goes beside."""
    for name in _out(sh, ["docker", "ps", "--format", "{{.Names}}"]).split():
        if others and name == CONTAINER:
            continue
        for line in _out(sh, ["docker", "top", name]).splitlines()[1:]:
            if re.search(r"(^|[\s/])(ats|mpiexec|orted|hydra_pmi_proxy)(\s|$)", line):
                raise SystemExit(f"an ATS run is going in container {name}: {line.strip()}")
    if others:
        held = {f"{IN_WORK}/{n}" for n in others}
        stray = [f for f in ats_folders(sh) if f not in held]
        if stray:
            raise SystemExit(f"an ATS run is going in container {CONTAINER} that no runner holds: {stray}")


def _lock(path, how):
    f = open(path, "a+")
    try:
        fcntl.flock(f, how | fcntl.LOCK_NB)
    except BlockingIOError:
        f.close()
        return None
    return f


@contextlib.contextmanager
def gate(work):
    """One runner at a time looks at the places or takes one."""
    os.makedirs(os.path.join(work, ".locks"), exist_ok=True)
    with open(os.path.join(work, ".locks", "gate"), "a+") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        yield


def going(work):
    """Run name -> stated maximum, for every place a runner holds. Call it under gate()."""
    out = {}
    for k in range(MAX_CONCURRENT):
        path = os.path.join(work, ".locks", f"place{k}")
        free = _lock(path, fcntl.LOCK_SH)
        if free:
            free.close()
        else:
            with open(path) as f:
                held = json.load(f)
            out[held["name"]] = held["concurrent"]
    return out


class Claim:
    def __init__(self, place, others):
        self.place, self.others = place, others

    def release(self):
        self.place.close()


def claim(work, name, concurrent):
    """This run's place: one place file, locked until release() or the end of the process. A run that goes alone states the
    maximum 1, so it joins nothing and nothing joins it. The caller holds gate()."""
    os.makedirs(os.path.join(work, ".locks"), exist_ok=True)
    others = going(work)
    most = min([concurrent, *others.values()])
    if len(others) >= most:
        raise SystemExit(f"runs of this runner going: {sorted(others)}; with this one more than {most} would go together")
    paths = (os.path.join(work, ".locks", f"place{k}") for k in range(MAX_CONCURRENT))
    place = next(f for f in (_lock(p, fcntl.LOCK_EX) for p in paths) if f)
    place.truncate(0)
    json.dump(dict(name=name, concurrent=concurrent), place)
    place.flush()
    return Claim(place, others)


def _names(work):
    with gate(work):
        return sorted(going(work))


def _write(path, obj):
    with open(path, "x") as f:
        json.dump(obj, f, indent=1)


def _sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def main(argv=None, sh=subprocess.run, work=WORK):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("name")
    ap.add_argument("--soil", required=True, choices=list(sp.SOILS))
    ap.add_argument("--level", required=True, type=int)
    ap.add_argument("--n-units", required=True, type=int)
    ap.add_argument("--control", action="store_true")
    ap.add_argument("--nltol", type=float, default=1e-6)
    ap.add_argument("--kr", default=sp.KR[0], choices=list(sp.KR))
    ap.add_argument("--max-dt", type=float, default=43.2)
    ap.add_argument("--precon", default=sp.PRECON[0], choices=list(sp.PRECON))
    ap.add_argument("--min-its", type=int, default=7)
    ap.add_argument("--partitioner", default=sp.PARTITIONER[0], choices=list(sp.PARTITIONER))
    ap.add_argument("--kr-smooth", type=float, default=0.0)
    ap.add_argument("--kind", required=True, choices=["smoke", "read"])
    ap.add_argument("--cap", required=True, type=int)
    ap.add_argument("--ranks", type=int, default=4)
    ap.add_argument("--concurrent", type=int, default=1, choices=range(1, MAX_CONCURRENT + 1))
    a = ap.parse_args(argv)
    if a.concurrent > 1 and a.ranks != 1:
        raise SystemExit("runs that go together have one rank each: --ranks 1")
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", a.name):
        raise SystemExit(f"not a plain folder name: {a.name!r}")
    out = os.path.join(work, a.name)
    if os.path.exists(out):
        raise SystemExit(f"{out} is there already")
    spec = sp.Spec(a.soil, level=a.level, n_units=a.n_units, features=not a.control, nltol=a.nltol, kr=a.kr,
                   max_dt=a.max_dt, precon=a.precon, min_its=a.min_its, partitioner=a.partitioner,
                   kr_smooth=a.kr_smooth)
    if not on_mains(sh):
        raise SystemExit("on battery: not launched")
    man = manifest()
    if a.kind == "read":
        case.check_read(man)
    os.makedirs(work, exist_ok=True)
    place = None
    try:
        with gate(work):
            ensure_container(sh, work)
            place = claim(work, a.name, a.concurrent)
            check_idle(sh, place.others)
        return launch(a, spec, man, out, sh, work)
    finally:
        if place:
            place.release()


def launch(a, spec, man, out, sh, work):
    """The case and the run, once this runner holds its place."""
    os.mkdir(out)
    _write(os.path.join(out, "spec_in.json"), spec.to_dict())
    there = f"{IN_WORK}/{a.name}"
    gen = sh(["docker", "exec", "-e", "PYTHONDONTWRITEBYTECODE=1", CONTAINER, "python3",
              f"{IN_PROTO}/ats_strip/make_case.py", there, f"{there}/spec_in.json"], capture_output=True, text=True)
    with open(os.path.join(out, "gen.log"), "x") as f:
        f.write((gen.stdout or "") + (gen.stderr or ""))
    done = dict(kind=a.kind, wall_s=None, rc=gen.returncode, capped=False, leftover_ats=False)
    if gen.returncode != 0:
        _write(os.path.join(out, "done.json"), dict(done, stage="generate"))
        print(f"{out}: the generator failed, see gen.log")
        return 1
    _write(os.path.join(out, "settings.json"), dict(spec=spec.to_dict(), kind=a.kind, cap_s=a.cap, ranks=a.ranks,
                                                    image=IMAGE_ID, binds=binds(work), manifest=man,
                                                    concurrent=a.concurrent, going_at_launch=_names(work),
                                                    started=time.strftime("%Y-%m-%dT%H:%M:%S%z")))
    if not on_mains(sh):
        _write(os.path.join(out, "done.json"), dict(done, rc=None, stage="power"))
        raise SystemExit("on battery: not launched")
    cmd = ["caffeinate", "-s", "-i", "docker", "exec", "-w", there, CONTAINER, "timeout", "-k", "10", str(a.cap),
           "mpiexec", "-n", str(a.ranks), "ats", "case.xml"]
    t0 = time.monotonic()
    with open(os.path.join(out, "run.log"), "x") as log:
        r = sh(cmd, stdout=log, stderr=subprocess.STDOUT)
    wall = time.monotonic() - t0
    if a.concurrent == 1:
        left = sh(["docker", "exec", CONTAINER, "pgrep", "-x", "ats"], capture_output=True, text=True).returncode == 0
    else:
        left = there in ats_folders(sh)                                  # the others' processes are not this run's
    outputs = {n: _sha(os.path.join(out, n)) for n in ("case.exo", "case.xml", "spec.json", "mesh.json", "gen.log",
                                                        "obs.dat", "run.log") if os.path.exists(os.path.join(out, n))}
    _write(os.path.join(out, "done.json"), dict(done, stage="run", wall_s=wall, rc=r.returncode,
                                                capped=r.returncode in (124, 137), leftover_ats=left,
                                                on_mains_after=on_mains(sh), manifest_unchanged=manifest() == man,
                                                going_at_end=_names(work),
                                                outputs=outputs))
    print(f"{out}: exit {r.returncode}, {wall:.1f} s" + (", PROCESSES LEFT" if left else ""))
    return 0 if r.returncode == 0 and not left else 1


if __name__ == "__main__":
    sys.exit(main())
