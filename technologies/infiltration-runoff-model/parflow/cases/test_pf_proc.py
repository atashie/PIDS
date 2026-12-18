"""Tests of pf_proc: the cap must leave no process of a run behind (single-unit mesh and stall registration, part T)."""
import os
import subprocess
import sys
import time

import pf_proc

MARK = "pf_proc_test_marker_7f3a"


def _alive(mark):
    out = subprocess.run(["pgrep", "-f", mark], capture_output=True, text=True).stdout.split()
    return [int(p) for p in out if int(p) != os.getpid()]


def test_kill_tree_reaches_a_grandchild_in_its_own_session():
    # sh -> python child -> grandchild that calls setsid (as Open MPI's launcher does with the application)
    code = ("import os, subprocess, sys, time; "
            f"subprocess.Popen([sys.executable, '-c', 'import os, time; os.setsid(); time.sleep(120)  # {MARK}']); "
            f"time.sleep(120)  # {MARK}")
    p = subprocess.Popen(["sh", "-c", f'"{sys.executable}" -c "{code}"; sleep 120'], start_new_session=True)
    t0 = time.time()
    while len(_alive(MARK)) < 2 and time.time() - t0 < 10:
        time.sleep(0.1)
    assert len(_alive(MARK)) >= 2
    killed = pf_proc.kill_tree(p.pid)
    p.wait(timeout=10)
    time.sleep(0.3)
    assert _alive(MARK) == [] and len(killed) >= 3


def test_run_capped_returns_timed_out_and_leaves_nothing():
    wall, timed_out, left = pf_proc.run_capped(["sh", "-c", f"sleep 120 # {MARK}"], cwd=".", timeout_s=1.0)
    assert timed_out and wall < 10 and left == [] and _alive(MARK) == []


def test_run_capped_normal_exit():
    wall, timed_out, left = pf_proc.run_capped(["sh", "-c", "exit 0"], cwd=".", timeout_s=10.0)
    assert not timed_out and left == []


def test_the_old_group_kill_leaves_the_setsid_grandchild():
    """The fault itself: os.killpg on the shell's group (the drivers' old cap) does not reach a grandchild in its own session."""
    import signal
    mark = MARK + "_old"
    code = ("import os, subprocess, sys, time; "
            f"subprocess.Popen([sys.executable, '-c', 'import os, time; os.setsid(); time.sleep(60)  # {mark}']); "
            f"time.sleep(60)  # {mark}")
    p = subprocess.Popen(["sh", "-c", f'"{sys.executable}" -c "{code}"; sleep 60'], start_new_session=True)
    t0 = time.time()
    while len(_alive(mark)) < 2 and time.time() - t0 < 10:
        time.sleep(0.1)
    time.sleep(1.0)                                        # let the grandchild reach its setsid()
    os.killpg(p.pid, signal.SIGKILL)
    p.wait(timeout=10)
    time.sleep(0.3)
    left = _alive(mark)
    assert len(left) == 1                                  # the orphan survives the old cap
    for q in left:
        os.kill(q, signal.SIGKILL)


def test_run_capped_finds_a_process_of_the_watched_name_outside_the_tree(tmp_path):
    """Reviewer's condition 1 (2026-12-18): a process re-parented to pid 1 is outside the tree walk; after a capped run the
    driver also looks for any process of the watched name (ParFlow's) on the machine, since runs go one at a time."""
    import signal
    name = "pfwatch_7f3a"
    exe = tmp_path / name                                       # a sleeper of its own name (a copied system binary is
    src = tmp_path / "s.c"                                      # killed by code signing on macOS)
    src.write_text("#include <unistd.h>\nint main(void){sleep(60);return 0;}\n")
    subprocess.run(["cc", "-o", str(exe), str(src)], check=True)
    cmd = ["sh", "-c", f"( '{exe}' 60 & ) ; sleep 120"]        # the subshell exits, so its child is re-parented to pid 1
    wall, timed_out, left = pf_proc.run_capped(cmd, cwd=".", timeout_s=2.0, watch=name)
    try:
        orphans = pf_proc.named(name)
        assert timed_out and orphans and set(orphans) <= set(left)
        assert all(int(subprocess.run(["ps", "-o", "ppid=", "-p", str(p)], capture_output=True, text=True).stdout.strip()
                       or 0) == 1 for p in orphans)
    finally:
        for p in pf_proc.named(name):
            os.kill(p, signal.SIGKILL)
    assert pf_proc.named(name) == [] or time.sleep(0.3) or pf_proc.named(name) == []


def test_named_matches_the_executable_name_only():
    assert pf_proc.named("no_such_program_7f3a") == []
    assert os.getpid() not in pf_proc.named("parflow")
