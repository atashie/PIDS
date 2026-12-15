#!/usr/bin/env python3
"""Arm B, registration §6.1 (reviewer's accept 2026-12-15): the tight-tolerance featureless dry-clay RC control to 0.9 d.

The W4b-3e control construction (`W4b3e_A3.json` call.kw), called read-only through `w4b_ladder.run_control`, on the
coupler's nominal chunk grid (no coupled run to copy): DT_STORM to the 0.6 d rain switch, then DT_REC to 0.9 d.

    PARFLOW_DIR=~/parflow/install caffeinate -s -i ../../.venv/bin/python clay_control.py run --out ~/parflow-runs/armB/clay_ctl_09
    ../../.venv/bin/python clay_control.py report --out ~/parflow-runs/armB/clay_ctl_09
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
for _p in (os.path.join(ROOT, "network"), os.path.join(ROOT, "parflow", "cases")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import w4b_ladder as w                                            # noqa: E402
from pids_network.sidecar import parflow_host as ph               # noqa: E402

T_SWITCH, T_END = w.STORM, w.T_END                                # 0.6 d, 0.9 d
IC = ("const", -150.0)                                            # V4 dry (w4b2.V4_PSI["dry"])
CONTROL_KW = dict(host_tol_factor=1e-3, host_max_step_frac=0.03125, host_restart_split=2, host_abort_rung=True)
A3_CTL = os.path.expanduser("~/parflow-runs/w4b3e/A3_ctl/control.npz")
A3_CTL_SHA = "1b058f6732e99f23554d7aac608b0a27e8ab78491e10d509599051d0e47a4a09"
WALL_LIMIT_S = 1800.0                                             # the reviewer's condition 1


def clay_box():
    return w.box("rc", "clay", 0.25, sumps=False, liner=True)


def nominal_times(t_switch=T_SWITCH, t_end=T_END):
    """Chunk ends from 0: DT_STORM while raining, a short chunk onto the switch, DT_REC to t_end (a short last chunk)."""
    t, out = 0.0, [0.0]
    while t < t_end - 1e-12:
        nominal = w.DT_STORM if t < t_switch - 1e-12 else w.DT_REC
        limit = t_switch if t < t_switch - 1e-12 else t_end
        t = ph.rnd(min(t + nominal, limit))
        out.append(t)
    return np.array(out)


def check_fresh(d):
    if os.path.exists(d):
        raise FileExistsError(f"{d} exists; every run directory is fresh")


def on_ac():
    out = subprocess.run(["pmset", "-g", "batt"], capture_output=True, text=True).stdout.splitlines()
    return bool(out) and "AC Power" in out[0]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def git_state():
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=HERE, capture_output=True, text=True).stdout.strip()
    dirty = subprocess.run(["git", "status", "--porcelain", "."], cwd=HERE, capture_output=True, text=True).stdout.strip()
    return dict(head=head, prototype_dirty=bool(dirty))


def run(out):
    check_fresh(out)
    if not on_ac():
        raise SystemExit("on battery: not launched")
    os.makedirs(out)
    times = nominal_times()
    meta = dict(kind="rc", soil="clay", dx=0.25, sumps=False, liner=True, ic=list(IC), rain="SINGLE (0.5 m/d on [0, 0.6) d)",
                control_kw=CONTROL_KW, times=times.tolist(), git=git_state(), started=time.strftime("%Y-%m-%d %H:%M:%S"))
    with open(os.path.join(out, "clay_ctl_09_launch.json"), "w") as f:
        json.dump(meta, f, indent=1)
    res = w.run_control(clay_box(), "rc", os.path.join(out, "ctl"), times, log=print, ic=IC, **CONTROL_KW)
    res = {k: v for k, v in res.items() if not isinstance(v, np.ndarray)}
    with open(os.path.join(out, "clay_ctl_09_run.json"), "w") as f:
        json.dump(dict(meta, finished=time.strftime("%Y-%m-%d %H:%M:%S"), result=res), f, indent=1, default=float)


def control_series(path):
    """(times, cumulative rain, lane_all, soil dS, resid, resid_ss) at the archived chunk ends, from t = 0 (0 at t = 0).
    lane_all is the archive's own `lane_all` (ph.lane_series over the rows' `edge_out`); dS, rain and the residuals are the
    cumulative sums of the rows' `dS`, `net_top_in`, `resid`, `resid_ss` (parflow_host.ledger_row and _run_native)."""
    z = np.load(path, allow_pickle=True)
    rows = json.loads(str(z["rows"]))
    t = np.concatenate([[0.0], [r["t0"] + r["dt"] for r in rows]])
    cum = {k: np.concatenate([[0.0], np.cumsum([r[k] for r in rows])]) for k in ("net_top_in", "dS", "resid", "resid_ss")}
    la = np.asarray(z["lane_all"])
    if la.shape != (2, t.size) or not np.allclose(la[0], t, atol=1e-9):
        raise ValueError("lane_all times differ from the rows' chunk ends")
    return dict(t=t, rain=cum["net_top_in"], lane_all=la[1], dS=cum["dS"], resid=cum["resid"], resid_ss=cum["resid_ss"])


def interp_cross_check(new, ref):
    """The new control's cumulative lane_all and dS interpolated linearly to every archived time of `ref` (t > 0); the
    difference as % of `ref`'s cumulative rain. Includes the interpolation error over one chunk."""
    tr = ref["t"][1:]
    out = dict(n=int(tr.size))
    for k, key in (("lane_all", "lane"), ("dS", "dS")):
        d = 100.0 * (np.interp(tr, new["t"], new[k]) - ref[k][1:]) / ref["rain"][1:]
        i = int(np.argmax(np.abs(d)))
        out[f"worst_{key}_pct"], out[f"worst_{key}_t"], out[f"{key}_at_end_pct"] = float(d[i]), float(tr[i]), float(d[-1])
    return out


def books_split(rows):
    """The first chunks' books: ParFlow's ledger residual (`resid`, specific storage left out) and with it (`resid_ss`)."""
    r, rss, rain = (float(sum(x[k] for x in rows)) for k in ("resid", "dS_ss", "net_top_in"))
    return dict(resid_pct=100.0 * r / rain, resid_ss_pct=100.0 * (r - rss) / rain, dS_ss_m3=rss, rain_m3=rain)


def xcheck(out):
    """Addendum to the report: the interpolated cross-check against A3_ctl over 0-0.437 d and the first chunk's books split."""
    dst = os.path.join(out, "clay_ctl_09_xcheck.json")
    check_fresh(dst)
    if sha256(A3_CTL) != A3_CTL_SHA:
        raise RuntimeError("A3_ctl/control.npz does not match its registered sha256")
    npz = os.path.join(out, "ctl", "control.npz")
    s, a3 = control_series(npz), control_series(A3_CTL)
    z = np.load(npz, allow_pickle=True)
    rows = json.loads(str(z["rows"]))
    m = s["rain"] > 0
    b = 100.0 * s["resid"][m] / s["rain"][m]
    tm = s["t"][m]
    rep = dict(npz=npz, sha256=sha256(npz), interp_vs_a3=interp_cross_check(s, a3), first_chunk=books_split(rows[:1]),
               resid_over_0p1_pct_times=[float(x) for x in tm[np.abs(b) > 0.1]],
               resid_max_after_first_chunk_pct=float(np.max(np.abs(b[1:]))), resid_max_after_rain_pct=float(np.max(np.abs(b[tm >= T_SWITCH - 1e-9]))))
    with open(dst, "w") as f:
        json.dump(rep, f, indent=1)
    print(json.dumps(rep, indent=1))


def report(out):
    npz = os.path.join(out, "ctl", "control.npz")
    dst = os.path.join(out, "clay_ctl_09_report.json")
    check_fresh(dst)
    if sha256(A3_CTL) != A3_CTL_SHA:
        raise RuntimeError("A3_ctl/control.npz does not match its registered sha256")
    s = control_series(npz)
    run_meta = json.load(open(os.path.join(out, "clay_ctl_09_run.json")))
    m = s["rain"] > 0
    books = s["resid"][m] / s["rain"][m]
    books_ss = s["resid_ss"][m] / s["rain"][m]
    iw, iws = int(np.argmax(np.abs(books))), int(np.argmax(np.abs(books_ss)))
    a3 = control_series(A3_CTL)
    common = [(i, j) for i, ti in enumerate(s["t"]) for j in np.flatnonzero(np.abs(a3["t"] - ti) < 1e-9) if ti > 0]
    rows = []
    for i, j in common:
        r = s["rain"][i]
        rows.append(dict(t=float(s["t"][i]), rain=float(r), lane_new=float(s["lane_all"][i]), lane_a3=float(a3["lane_all"][j]),
                         dS_new=float(s["dS"][i]), dS_a3=float(a3["dS"][j]),
                         d_lane_pct=float(100 * (s["lane_all"][i] - a3["lane_all"][j]) / r),
                         d_dS_pct=float(100 * (s["dS"][i] - a3["dS"][j]) / r)))
    worst_lane = max(rows, key=lambda x: abs(x["d_lane_pct"])) if rows else None
    worst_dS = max(rows, key=lambda x: abs(x["d_dS_pct"])) if rows else None
    rep = dict(npz=npz, sha256=sha256(npz), a3_ctl_sha256=A3_CTL_SHA, wall_s=run_meta["result"]["wall_s"],
               control_kw=run_meta["control_kw"], ic=run_meta["ic"], n_chunks=int(s["t"].size - 1),
               t_end=float(s["t"][-1]), rain_m3=float(s["rain"][-1]), lane_all_m3=float(s["lane_all"][-1]), dS_m3=float(s["dS"][-1]),
               books_pct=dict(at_end=float(100 * books[-1]), worst=float(100 * books[iw]), worst_t=float(s["t"][m][iw])),
               books_ss_pct=dict(at_end=float(100 * books_ss[-1]), worst=float(100 * books_ss[iws]), worst_t=float(s["t"][m][iws])),
               books_series_pct=[[float(t), float(100 * b), float(100 * c)] for t, b, c in zip(s["t"][m], books, books_ss)],
               usable_post_rain=bool(np.max(np.abs(books)) <= 1e-3),
               cross_check_a3=dict(n_common=len(rows), worst_lane=worst_lane, worst_dS=worst_dS, rows=rows))
    with open(dst, "w") as f:
        json.dump(rep, f, indent=1)
    print(json.dumps({k: v for k, v in rep.items() if k not in ("books_series_pct", "cross_check_a3")}, indent=1))
    print("cross-check vs A3_ctl:", len(rows), "common times; worst lane", worst_lane, "; worst dS", worst_dS)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=("run", "report", "xcheck"))
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = os.path.expanduser(a.out)
    dict(run=run, report=report, xcheck=xcheck)[a.mode](out)


if __name__ == "__main__":
    main()
