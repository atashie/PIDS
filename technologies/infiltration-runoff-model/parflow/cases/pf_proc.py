"""Process control for capped ParFlow runs (single-unit mesh and stall registration, part T).

ParFlow is started as sh -> Open MPI's mpiexec -> parflow, and Open MPI 5 starts the application in a session of its
own. Killing the shell's process group therefore left parflow running as an orphan: strip_loam_long_r4 ran to 01:23:41
on 2026-12-18 after its cap at 00:30:51, and strip_clay_long_r4's rung 2 to 23:38:28 after its cap at 23:30:51. Here the
whole tree is collected (by parent id, before anything is killed) and every process in it is killed, children first, and
the caller is told what, if anything, is still alive afterwards. A process re-parented to pid 1 is outside that tree, so
after a capped run every process on the machine with the watched executable name (ParFlow's) is also reported: runs go
one at a time, so any such process is the run's (reviewer's condition 1, 2026-12-18)."""
import os
import signal
import subprocess
import time


def _children():
    out = subprocess.run(["ps", "-A", "-o", "pid=,ppid="], capture_output=True, text=True).stdout
    kids = {}
    for line in out.splitlines():
        parts = line.split()
        if len(parts) == 2:
            pid, ppid = int(parts[0]), int(parts[1])
            kids.setdefault(ppid, []).append(pid)
    return kids


def tree(pid):
    """pid and all its descendants, parents before children."""
    kids, out, todo = _children(), [], [pid]
    while todo:
        p = todo.pop(0)
        out.append(p)
        todo.extend(kids.get(p, []))
    return out


def alive(pids):
    left = []
    for p in pids:
        try:
            os.kill(p, 0)
            st = subprocess.run(["ps", "-o", "stat=", "-p", str(p)], capture_output=True, text=True).stdout.strip()
            if st and not st.startswith("Z"):
                left.append(p)
        except ProcessLookupError:
            pass
        except PermissionError:
            left.append(p)
    return left


def named(name):
    """Pids of live processes whose executable's base name is `name` (zombies excluded)."""
    out = subprocess.run(["ps", "-A", "-o", "pid=,stat=,comm="], capture_output=True, text=True).stdout
    pids = []
    for line in out.splitlines():
        parts = line.split(None, 2)
        if len(parts) == 3 and os.path.basename(parts[2].strip()) == name and not parts[1].startswith("Z"):
            pids.append(int(parts[0]))
    return pids


def kill_tree(pid, settle_s=0.5):
    """SIGKILL pid and every descendant (collected first), children first; returns the pids signalled."""
    pids = tree(pid)
    for p in reversed(pids):
        try:
            os.kill(p, signal.SIGKILL)
        except ProcessLookupError:
            pass
    time.sleep(settle_s)
    return pids


def run_capped(cmd, cwd, timeout_s, stdout=subprocess.DEVNULL, watch="parflow"):
    """Run cmd; at timeout_s kill its whole tree. Returns (wall_s, timed_out, pids still alive afterwards: the tree's, and
    after a cap any process on the machine named `watch`)."""
    t0 = time.time()
    p = subprocess.Popen(cmd, cwd=cwd, stdout=stdout, stderr=subprocess.STDOUT, start_new_session=True)
    try:
        p.wait(timeout=max(timeout_s, 0.1))
        return time.time() - t0, False, []
    except subprocess.TimeoutExpired:
        pids = kill_tree(p.pid)
        p.wait()
        left = alive(pids)
        left += [q for q in named(watch) if q not in left] if watch else []
        return time.time() - t0, True, left
