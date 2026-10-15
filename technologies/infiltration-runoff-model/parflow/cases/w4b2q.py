#!/usr/bin/env python3
"""W4b-2q (docs/plans/2026-10-15-W4b-2q-reference-qualification-prereg.md): the reference qualification -- the resolved reference's
step halved at the tight tolerance (R4), the represented host qualified at fixed forcing (H: K_fo's accepted chunks replayed
alone) and on a common prescribed schedule (C1 / C2: K's construction on K_fo's own chunk lengths, host tolerance x 1 / x 0.01),
the represented fill system's host boundaries metered by sign at every native step (H1, and M on C1 / C2), and the comparison's
success criteria declared before any run.

    B        tests/test_w4b2q.py, the network and cases suites                                      -> W4b2q_B.json
    R        R4 (the banked FO deck, PF_TOL 1e-8, PF_FRAME_MULT 18); R-I1; R4's contract observables;
             the resolved partition classes on R1 - R4                                              -> W4b2q_R.json
    H        H1 / H2 / H3 on K_fo's 80 accepted chunks; H-I1, H-I2; the meters                       -> W4b2q_H.json (+ H<n>_meter.npz)
    C1, C2   K on K_fo's 80 chunk lengths, on_limit 'flag', host tol x 1 / x 0.01; C-I1 (C1)          -> W4b2q_C1.json, W4b2q_C2.json
    M        H1's construction on C1's and C2's accepted chunks; M-I1, M-I2                           -> W4b2q_M.json (+ M_<arm>_meter.npz)
    E        the readings: the qualification, the metered decomposition, the common partition, the baseline -> W4b2q_E.json
    summary  the predictions                                                                         -> W4b2q_gates.json
    review   record §10 (Codex's review): the archive-only supplement, no native run                 -> W4b2q_review.json

Read only: W4b-2c's K_fo, W4b-2r's R1 - R3, W4b-2a's archive. Every run directory is fresh; a JSON once written is not rewritten,
and a stage refuses to run over one. Stops (prereg §1): B fails -> nothing native; R-I1 fails -> the resolved qualification is
'not read'; H-I1 or H-I2 fails -> H's metered readings and M are not read; C1 short of t_b -> C2 is not run.

    PARFLOW_DIR=~/parflow/install caffeinate -s -i .venv/bin/python parflow/cases/w4b2q.py --stage H --out ~/parflow-runs/w4b2q
"""
import argparse
import json
import math
import os
import shutil
import subprocess
import sys
import time
from collections import Counter

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "network")))

import pf_logs                                                     # noqa: E402
import w4b_ladder as w                                             # noqa: E402
import w4b2 as w2                                                  # noqa: E402
import w4b2a as a                                                  # noqa: E402
import w4b2c as c                                                  # noqa: E402
import w4b2n as n2                                                 # noqa: E402
import w4b2r as r                                                  # noqa: E402
import w4b1f_loam as fl                                            # noqa: E402
from pids_network.sidecar import parflow_host as ph                # noqa: E402

PREREG = "docs/plans/2026-10-15-W4b-2q-reference-qualification-prereg.md"
OUT = os.path.expanduser("~/parflow-runs/w4b2q")
SRC_K, K_JSON, SRC_R, SRC_A = r.SRC_K, r.K_JSON, r.OUT, a.OUT
ENDPOINTS, T_A, T_B, NROW = r.ENDPOINTS, r.T_A, r.T_B, r.NROW
LITRE = 1e-3

# §2: the arms
R4 = dict(fm=18, tol="1e-8")
H_ARMS = dict(H1=dict(tol_mult=1.0, step_div=1.0), H2=dict(tol_mult=0.01, step_div=1.0), H3=dict(tol_mult=0.01, step_div=2.0))
C_ARMS = dict(C1=dict(host_tol_factor=1.0, cap_min=45), C2=dict(host_tol_factor=0.01, cap_min=120))
STOP_FLAGGED = 3
PRINTS = ("Solver.PrintVelocities", "Solver.PrintQxOverland", "Solver.PrintQyOverland")
REPLAY_CAP_S = 600                                                 # one replayed chunk (a hang guard; K_fo's took < 1 s each)
# F1: K_fo's chunk lengths to t_b
F1_COUNTS = {ph.rnd(x): n for x, n in ((0.003472, 71), (0.020833, 5), (0.001736, 2), (0.004066, 1), (0.016767, 1))}   # on the host clock
N_K = 80
C_I1_LAST = 61                                                     # §5.2: C1 equals K_fo on chunks 0-61
# §5.2: the identity gates' tolerances
TOL_DP, TOL_SUMS, TOL_I2, TOL_C = 1e-12, 1e-12, 1e-9, 1e-12
M_GATES = ("H-I1", "H-I2")                                         # M-I1, M-I2 are H's gates on C1's / C2's archives


# ---- the replay (prereg §2.2) ------------------------------------------------------------------------------------------------
def replay_db(db, tol_mult=1.0, step_div=1.0):
    """The archived key database with only §2.2's keys changed: DumpInterval -1 (a dump at every native step), the velocities and
    the surface-edge fluxes printed; with tol_mult != 1 the ResidualTol times it; with step_div != 1 InitialStep and MaxStep over it.
    Returns (new, {key: (old or None, new)})."""
    new = dict(db)
    ch = {}

    def put(k, v):
        if new.get(k) != v:
            ch[k] = (db.get(k), v)
            new[k] = v
    put("TimingInfo.DumpInterval", "-1")
    for k in PRINTS:
        put(k, "True")
    if tol_mult != 1.0:
        put("Solver.Nonlinear.ResidualTol", repr(float(db["Solver.Nonlinear.ResidualTol"]) * float(tol_mult)))
    if step_div != 1.0:
        for k in ("TimeStep.InitialStep", "TimeStep.MaxStep"):
            put(k, repr(float(db[k]) / float(step_div)))
    return new, ch


def staged_inputs(db):
    """The files a run reads: every FileName key's value (the IC's among them), sorted."""
    return sorted({v for k, v in db.items() if k.endswith(".FileName")})


def write_db(path, db):
    """ParFlow's key database layout (a count, then key length, key, value length, value), keys sorted."""
    with open(path, "w") as f:
        f.write(f"{len(db)}\n")
        for k in sorted(db):
            v = str(db[k])
            f.write(f"{len(k)}\n{k}\n{len(v)}\n{v}\n")


def stage_replay(src_dir, name, dst_dir, tol_mult=1.0, step_div=1.0):
    """A fresh directory with the replay's key database (named as the archived run) and the archived inputs (with their .dist)."""
    if os.path.exists(dst_dir):
        raise FileExistsError(f"{dst_dir} exists: a replay directory is fresh")
    db = pf_logs.read_pfidb(os.path.join(src_dir, f"{name}.pfidb"))
    files = staged_inputs(db)
    missing = [f for f in files if not os.path.exists(os.path.join(src_dir, f))]
    if missing:
        raise FileNotFoundError(f"{name}: inputs missing in {src_dir}: {missing}")
    new, ch = replay_db(db, tol_mult, step_div)
    os.makedirs(dst_dir)
    staged = []
    for f in files:
        for suf in ("", ".dist"):
            s = os.path.join(src_dir, f + suf)
            if os.path.exists(s):
                shutil.copy2(s, os.path.join(dst_dir, f + suf))
                staged.append(f + suf)
    write_db(os.path.join(dst_dir, f"{name}.pfidb"), new)
    return dict(name=name, changed=ch, staged=staged, db=new)


def run_replay(dst_dir, name, cap_s=REPLAY_CAP_S):
    """ParFlow on one rank in dst_dir (`$PARFLOW_DIR/bin/run <name> 1`, as pftools runs it); complete = the run's step table
    reached its stop time and its final nonlinear solve succeeded."""
    env = dict(os.environ)
    env["PARFLOW_DIR"] = os.path.expanduser(os.environ.get("PARFLOW_DIR", "~/parflow/install"))
    env["OMP_NUM_THREADS"] = "1"
    t0 = time.perf_counter()
    with open(os.path.join(dst_dir, "run.stdout"), "w") as fh:
        p = subprocess.Popen(["sh", os.path.join(env["PARFLOW_DIR"], "bin", "run"), name, "1"], cwd=dst_dir, env=env, stdout=fh,
                             stderr=subprocess.STDOUT)
        try:
            rc, capped = p.wait(timeout=cap_s), False
        except subprocess.TimeoutExpired:
            p.kill()
            rc, capped = p.wait(), True
    db = pf_logs.read_pfidb(os.path.join(dst_dir, f"{name}.pfidb"))
    log = os.path.join(dst_dir, f"{name}.out.log")
    stop = float(db["TimingInfo.StopTime"])
    return dict(rc=rc, capped=capped, wall_s=time.perf_counter() - t0, complete=bool(rc == 0 and not capped and pf_logs.phase_complete(log, stop)))


# ---- the exact native step sequence -----------------------------------------------------------------------------------------
def log_rows(log_path):
    """The step table's accepted rows after t = 0 as printed: [(time string, dt string)]."""
    out, on = [], False
    for line in open(log_path):
        if line.startswith("Sequence #"):
            on = True
            continue
        if not on or line.startswith("---"):
            continue
        p = line.split()
        if len(p) >= 3 and p[0].isdigit():
            if int(p[0]) > 0:
                out.append((p[1], p[2]))
        elif out:
            break
    return out


def step_sequence(initial, max_step, min_step, stop, rows, growth=1.3, max_halvings=12):
    """The native steps as ParFlow took them (solver_richards.c sets dt = InitialStep before the loop and selects again at every
    converged step, so the first step is already grown -- §10 deviation 3; select_time_step.c Growth: dt * growth clamped to [min, max];
    solver_richards.c: a failed solve sets t -= dt, dt *= 0.5; the stop truncation dt = stop - t; t += dt), in double precision.
    The number of failures before each accepted step is the one whose dt prints as the table does (%e). ok = every step's time and
    dt print as the table's; otherwise the table's own (7-digit) values are returned with ok False."""
    t, dt, ts, dts, fails, bad = 0.0, float(initial), [], [], [], []
    for s, (ts_str, dt_str) in enumerate(rows):
        base = min(max(dt * growth, min_step), max_step)
        hit = None
        for m in range(max_halvings + 1):
            tt, d = t, base
            for a_ in range(m + 1):
                if tt + d >= stop:
                    d = stop - tt
                tt += d
                if a_ < m:
                    tt -= d
                    d = 0.5 * d
            if f"{d:e}" == dt_str and f"{tt:e}" == ts_str:
                hit = (tt, d, m)
                break
        if hit is None:
            bad.append(s)
            t, dt = float(ts_str), float(dt_str)
            ts.append(t)
            dts.append(dt)
            fails.append(None)
            continue
        t, dt, m = hit
        ts.append(t)
        dts.append(dt)
        fails.append(m)
    return dict(ok=not bad, t=ts, dt=dts, failures=fails, unmatched=bad)


# ---- the represented host meter (prereg §3.1; pure) -------------------------------------------------------------------------
def host_geom(dx, dy, thick, por, ss, dz_nom, shape):
    """The host's storage geometry: cell volumes from the true layer thicknesses; dz_nom = the nominal DZ that ParFlow's
    evaptranssum file is scaled by (parflow_host.applied_source_volume)."""
    thick = np.asarray(thick, float)
    return dict(dx=float(dx), dy=float(dy), thick=thick, por=float(por), ss=float(ss), dz_nom=float(dz_nom), shape=tuple(shape),
                vol=float(dx) * float(dy) * thick[:, None, None] * np.ones(tuple(shape)))


def cell_closure(g, st0, st1, vel, qx, qy, osum, esum, bc, dt):
    """One native step's per-cell balance (volumes [m^3]). Storage phi S V and Ss V p S; the pond max(p_top, 0) dx dy; the
    subsurface faces' net inflow from velx / vely / velz x the face area x dt (the top face excluded: the surface terms replace it,
    as in ParFlow's residual); the surface: the rain -bc dx dy dt, the interior edges' net inflow from ke (qx) dy dt and kn (qy) dx dt,
    the domain-edge outflow overlandsum; the sources evaptranssum x thick / dz_nom. c = dS + dSs + dPond - (in - out) - src (the
    fill closure's sign); it is ParFlow's nonlinear residual at the step's solution. infil = the top face's inflow (-velz top),
    sub_bnd_out = the subsurface domain-boundary outflow (the ledger books none)."""
    dx, dy, th = g["dx"], g["dy"], g["thick"]
    V = g["vol"]
    p0, s0, p1, s1 = (np.asarray(x, float) for x in (st0["press"], st0["satur"], st1["press"], st1["satur"]))
    dS = g["por"] * (s1 - s0) * V
    dSs = g["ss"] * V * (p1 * s1 - p0 * s0)
    dPond = (np.maximum(p1[-1], 0.0) - np.maximum(p0[-1], 0.0)) * dx * dy
    vx, vy, vz = (np.asarray(v, float) for v in vel)
    fx = vx * (dy * th)[:, None, None] * dt
    fy = vy * (dx * th)[:, None, None] * dt
    fz = vz * (dx * dy * dt)
    faces_in = (fx[:, :, :-1] - fx[:, :, 1:]) + (fy[:, :-1, :] - fy[:, 1:, :]) + (fz[:-1] - fz[1:])
    faces_in[-1] += fz[-1]                                                        # the top face is not a subsurface face here
    ke, kn = np.asarray(qx, float) * dy * dt, np.asarray(qy, float) * dx * dt
    edges_in = np.zeros_like(ke)
    edges_in[:, 1:] += ke[:, :-1]
    edges_in[:, :-1] -= ke[:, :-1]
    edges_in[1:, :] += kn[:-1, :]
    edges_in[:-1, :] -= kn[:-1, :]
    rain = np.full(dPond.shape, -float(bc) * dx * dy * dt)
    bnd_out = np.asarray(osum, float).copy()
    src = np.asarray(esum, float) * (th / g["dz_nom"])[:, None, None]
    c_ = dS + dSs - faces_in - src
    c_[-1] += dPond - rain - edges_in + bnd_out
    sub = float(fx[:, :, -1].sum() - fx[:, :, 0].sum() + fy[:, -1, :].sum() - fy[:, 0, :].sum() - fz[0].sum())
    return dict(c=c_, dS=dS, dSs=dSs, dPond=dPond, rain=rain, src=src, edges_in=edges_in, bnd_out=bnd_out, infil=-fz[-1],
                faces_in=faces_in, sub_bnd_out=sub)


def rowmap_of(sealed, top, col, nrow, shape):
    """The region R (F6): the top cells (top, j, col) and the sealed cells of column col, rows 0..nrow-1, as a row index per cell
    (-1 outside). The sealed mask must lie in (layers < top, rows < nrow, column col) and cover each row the same way."""
    sealed = np.asarray(sealed, bool)
    idx = np.argwhere(sealed)
    if idx.size and ((idx[:, 2] != col).any() or (idx[:, 1] >= nrow).any() or (idx[:, 0] >= top).any()):
        raise ValueError("the sealed cells are not in the trench column below the top layer, rows 0..nrow-1")
    ks = [tuple(sorted(np.flatnonzero(sealed[:, j, col]))) for j in range(nrow)]
    if len(set(ks)) != 1:
        raise ValueError("the sealed cells differ between rows")
    rm = np.full(tuple(shape), -1, int)
    for j in range(nrow):
        rm[top, j, col] = j
        rm[list(ks[0]), j, col] = j
    return rm


def region_of(rowmap, top):
    """R's boundary faces and its top cells' surface edges, classified (§3.1, §10 deviation 1 (a)). Each face: (class, row, axis,
    index into the face array, sign: + when a + flux enters R). Classes: 'ii' the top cells' x-faces; 'iii' the other x-faces and
    the bottoms; 'iv' the y-faces into the row after the last; 'v' between rows (internal); 'y0' / 'yN' the domain's y-boundary;
    'infil' the top face. Surface edges: 'sx' (x), 'sy' (y; 'down' marks the last row's downstream edge); the domain edges' outflow
    comes from overlandsum."""
    rm = np.asarray(rowmap, int)
    nz, ny, nx = rm.shape
    nrow = int(rm.max()) + 1
    faces, edges, vface = [], [], []
    inR = lambda k, j, i: 0 <= k < nz and 0 <= j < ny and 0 <= i < nx and rm[k, j, i] >= 0
    for k, j, i in np.argwhere(rm >= 0):
        k, j, i = int(k), int(j), int(i)
        row = int(rm[k, j, i])
        for ii, sgn in ((i, +1), (i + 1, -1)):                                    # x-faces: plane ii of velx
            nb = i - 1 if sgn > 0 else i + 1
            if not inR(k, j, nb):
                faces.append(("ii" if k == top else "iii", row, 0, (k, j, ii), sgn))
        for jj, sgn in ((j, +1), (j + 1, -1)):                                    # y-faces: plane jj of vely
            nb = j - 1 if sgn > 0 else j + 1
            if nb < 0:
                faces.append(("y0", row, 1, (k, j, i), sgn))
            elif nb >= ny:
                faces.append(("yN", row, 1, (k, jj, i), sgn))
            elif inR(k, nb, i):
                faces.append(("v", row, 1, (k, jj, i), sgn))
                if sgn < 0:
                    vface.append((row, (k, jj, i)))
            elif row == nrow - 1 and sgn < 0:
                faces.append(("iv", row, 1, (k, jj, i), sgn))
            else:
                raise ValueError(f"an unexpected y-face of R at {(k, j, i)}")
        for kk, sgn in ((k, +1), (k + 1, -1)):                                    # z-faces: plane kk of velz
            nb = k - 1 if sgn > 0 else k + 1
            if sgn < 0 and k == top:
                faces.append(("infil", row, 2, (kk, j, i), sgn))
            elif not inR(nb, j, i):
                if sgn < 0:
                    raise ValueError(f"an R cell below the top with an open top face at {(k, j, i)}")
                faces.append(("iii", row, 2, (kk, j, i), sgn))
        if k == top:
            if i > 0:
                edges.append(("sx", row, 0, (j, i - 1), +1))
            if i < nx - 1:
                edges.append(("sx", row, 0, (j, i), -1))
            if j > 0:
                edges.append(("sy", row, 1, (j - 1, i), +1))
            if j < ny - 1:
                edges.append(("sy" if row < nrow - 1 else "down", row, 1, (j, i), -1))
    tops = [(int(j), int(i)) for _, j, i in np.argwhere(rm[top:top + 1] >= 0)]
    return dict(rowmap=rm, top=top, nrow=nrow, faces=faces, edges=edges, vface=sorted(vface), tops=tops,
                masks=[rm == j for j in range(nrow)])


CLASS_TERMS = ("rain", "sx_in", "sx_out", "sy_in", "sy_out", "s_down_in", "s_down_out", "sbnd_out", "infil", "ii_in", "ii_out",
               "iii_in", "iii_out", "iv_in", "iv_out", "v_in", "v_out", "y0_in", "y0_out", "yN_in", "yN_out",
               "c_R", "dS_R", "dSs_R", "dPond_R", "src_R")


def region_step(reg, g, cc, vel, qx, qy, osum, bc, dt):
    """One native step's per-row class volumes of R [m^3], each face's transfer split by sign before it is summed (§3.1): the
    rain on the top cells; the surface x- and y-edges (all of a top cell's edges: §10 deviation 1 (a); 'down' = the last row's
    downstream edge, also counted in sy); the domain-edge outflow; the infiltration (reported); (ii), (iii), (iv), (v), the
    y-boundaries; the closure c_R and the storage, Ss, pond and source terms of R per row. v_face = the net + y transfer across
    each internal face j | j+1."""
    nrow = reg["nrow"]
    dx, dy, th = g["dx"], g["dy"], g["thick"]
    out = {k: np.zeros(nrow) for k in CLASS_TERMS}
    vx, vy, vz = (np.asarray(v, float) for v in vel)
    area = (lambda k: dy * th[k] * dt, lambda k: dx * th[k] * dt, lambda k: dx * dy * dt)
    arr = (vx, vy, vz)
    for cls, row, ax, ix, sgn in reg["faces"]:
        v = sgn * float(arr[ax][ix]) * area[ax](ix[0])
        if cls == "infil":
            out["infil"][row] += v
            continue
        out[f"{cls}_in"][row] += max(v, 0.0)
        out[f"{cls}_out"][row] += max(-v, 0.0)
    ke, kn = np.asarray(qx, float) * dy * dt, np.asarray(qy, float) * dx * dt
    for cls, row, ax, ix, sgn in reg["edges"]:
        v = sgn * float((ke if ax == 0 else kn)[ix])
        key = "sx" if cls == "sx" else "sy"
        out[f"{key}_in"][row] += max(v, 0.0)
        out[f"{key}_out"][row] += max(-v, 0.0)
        if cls == "down":
            out["s_down_in"][row] += max(v, 0.0)
            out["s_down_out"][row] += max(-v, 0.0)
    top = reg["top"]
    for j, i in reg["tops"]:
        row = int(reg["rowmap"][top, j, i])
        out["rain"][row] += float(cc["rain"][j, i])
        out["sbnd_out"][row] += float(np.asarray(osum, float)[j, i])
        out["dPond_R"][row] += float(cc["dPond"][j, i])
    for row, m in enumerate(reg["masks"]):
        out["c_R"][row] = float(cc["c"][m].sum())
        out["dS_R"][row] = float(cc["dS"][m].sum())
        out["dSs_R"][row] = float(cc["dSs"][m].sum())
        out["src_R"][row] = float(cc["src"][m].sum())
    out["v_face"] = np.array([sum(float(vy[ix]) * area[1](ix[0]) for rr, ix in reg["vface"] if rr == j) for j in range(nrow - 1)])
    return out


def class_i_net(rs):
    """Class (i)'s net per row: the rain plus every surface edge's net inflow less the domain-edge outflow (§10 deviation 1 (a))."""
    return rs["rain"] + rs["sx_in"] - rs["sx_out"] + rs["sy_in"] - rs["sy_out"] - rs["sbnd_out"]


# ---- one replayed chunk's meter (from its per-step dumps) -----------------------------------------------------------------------
def _pfb(path):
    from parflow.tools.io import read_pfb
    if not os.path.exists(path):
        raise RuntimeError(f"required meter missing: {path}")
    return np.asarray(read_pfb(path), float)


def rep_geom():
    """The represented host's meter geometry and region (F6), from the construction (w4b2.v4_cfg('loam', 'rc_fo'))."""
    cfg = w2.v4_cfg("loam", "rc_fo")
    if getattr(cfg, "frac_soil", None) is not None:
        raise ValueError("a porosity field: the meter's storage assumes a uniform phi")
    shape = (cfg.nz, cfg.ny, cfg.nx)
    g = host_geom(cfg.dx, cfg.dy, cfg.thick_k(), ph.vg_of(cfg).theta_s, ph.SS, cfg.H / cfg.nz, shape)
    rm = rowmap_of(cfg.sealed_mask(), top=cfg.nz - 1, col=r.REP_COL, nrow=NROW, shape=shape)
    return cfg, g, region_of(rm, top=cfg.nz - 1)


def chunk_meter(d, name, g, reg):
    """§3.1 on one replayed chunk (DumpInterval -1): every native step's cell closures and R's classes per row, integrated as the
    step's end flux x its exact dt (step_sequence). Returns the per-step domain terms, the per-step classes (steps, rows), the
    internal faces, the cell-closure map (sum over the steps), the dumps' overlandsum / evaptranssum sums and the end state."""
    db = pf_logs.read_pfidb(os.path.join(d, f"{name}.pfidb"))
    rows = log_rows(os.path.join(d, f"{name}.out.log"))
    seq = step_sequence(float(db["TimeStep.InitialStep"]), float(db["TimeStep.MaxStep"]), float(db["TimeStep.MinStep"]),
                        float(db["TimingInfo.StopTime"]), rows)
    n = len(rows)
    bc = float(db["Patch.z_upper.BCPressure.alltime.Value"])
    has_evap = db.get("Solver.EvapTransFile", "False") == "True"
    b = os.path.join(d, f"{name}.out")
    et = _pfb(os.path.join(d, db["Solver.EvapTrans.FileName"])) if has_evap else None
    p0, s0 = _pfb(f"{b}.press.00000.pfb"), _pfb(f"{b}.satur.00000.pfb")
    dom = {k: np.zeros(n) for k in ("dS", "dSs", "dPond", "rain", "src", "osum", "sub_bnd_out", "c_sum", "c_abs")}
    cls = {k: np.zeros((n, reg["nrow"])) for k in CLASS_TERMS}
    vface = np.zeros((n, reg["nrow"] - 1))
    cmap = np.zeros(g["shape"])
    osum_sum, esum_sum = np.zeros(g["shape"][1:]), (np.zeros(g["shape"]) if has_evap else None)
    dt_dev = 0.0
    for s in range(1, n + 1):
        dt = seq["dt"][s - 1]
        p1, s1 = _pfb(f"{b}.press.{s:05d}.pfb"), _pfb(f"{b}.satur.{s:05d}.pfb")
        vel = tuple(_pfb(f"{b}.{v}.{s:05d}.pfb") for v in ("velx", "vely", "velz"))
        qx = _pfb(f"{b}.qx_overland.{s:05d}.pfb").reshape(g["shape"][1:])
        qy = _pfb(f"{b}.qy_overland.{s:05d}.pfb").reshape(g["shape"][1:])
        osum = _pfb(f"{b}.overlandsum.{s:05d}.pfb").reshape(g["shape"][1:])
        esum = _pfb(f"{b}.evaptranssum.{s:05d}.pfb") if has_evap else np.zeros(g["shape"])
        if has_evap:                                                       # the rebuilt dt against ParFlow's own sum: dt et V_nominal
            m = np.abs(et) > 0
            if m.any():
                ratio = esum[m] / (et[m] * g["dx"] * g["dy"] * g["dz_nom"])
                dt_dev = max(dt_dev, float(np.abs(ratio / dt - 1.0).max()))
        cc = cell_closure(g, dict(press=p0, satur=s0), dict(press=p1, satur=s1), vel, qx, qy, osum, esum, bc, dt)
        rs = region_step(reg, g, cc, vel, qx, qy, osum, bc, dt)
        for k in ("dS", "dSs", "dPond", "rain", "src"):
            dom[k][s - 1] = float(cc[k].sum())
        dom["osum"][s - 1] = float(osum.sum())
        dom["sub_bnd_out"][s - 1] = cc["sub_bnd_out"]
        dom["c_sum"][s - 1] = float(cc["c"].sum())
        dom["c_abs"][s - 1] = float(np.abs(cc["c"]).sum())
        for k in CLASS_TERMS:
            cls[k][s - 1] = rs[k]
        vface[s - 1] = rs["v_face"]
        cmap += cc["c"]
        osum_sum += osum
        if has_evap:
            esum_sum += esum
        p0, s0 = p1, s1
    steps_log = pf_logs.step_table(os.path.join(d, f"{name}.out.log"))
    return dict(n=n, t=np.array(seq["t"]), dt=np.array(seq["dt"]), seq_ok=seq["ok"], failures=seq["failures"], dt_vs_evaptranssum=dt_dev,
                dom=dom, cls=cls, vface=vface, cmap=cmap, osum_sum=osum_sum, esum_sum=esum_sum, end_press=p0, end_satur=s0, bc=bc,
                has_evap=has_evap, steps_log=steps_log)


# ---- the identity gates (prereg §5.2; pure) -------------------------------------------------------------------------------------
def _sum_ok(steps, ref, rel=TOL_SUMS):
    if ref is None:
        return dict(pass_=steps is None or len(steps) == 0, max_abs=0.0)
    tot = np.sum(np.asarray(steps, float), axis=0)
    ref = np.asarray(ref, float)
    d = float(np.abs(tot - ref).max())
    return dict(pass_=bool(d <= rel * float(np.abs(ref).max()) + 1e-300), max_abs=d, scale=float(np.abs(ref).max()))


def h_i1(p_end, p_arch, osum_steps, osum_arch, esum_steps, esum_arch, steps_rep, steps_arch):
    """H-I1 on one chunk: the replay's final pressure against the archived end state (max |dp| <= 1e-12 m; exactly 0 reported),
    its per-step overlandsum / evaptranssum summed against the archived chunk's single dump (<= 1e-12 relative), its step table
    against the archived log's."""
    dp = float(np.abs(np.asarray(p_end, float) - np.asarray(p_arch, float)).max())
    so, se = _sum_ok(osum_steps, osum_arch), _sum_ok(esum_steps, esum_arch)
    st = bool(list(steps_rep[0]) == list(steps_arch[0]) and list(steps_rep[1]) == list(steps_arch[1]))
    return dict(pass_=bool(dp <= TOL_DP and so["pass_"] and se["pass_"] and st), max_dp=dp, exact=bool(dp == 0.0), overlandsum=so,
                evaptranssum=se, steps_equal=st)


def h_i2(m, row):
    """H-I2 on one chunk: the meter's storage, Ss, pond, source and rain against the ledger row (each within 1e-9 m^3), and the sum
    of the cell closures against -resid_ss plus the metered subsurface boundary outflow (within 1e-9 m^3 + 1e-9 x the rain volume)."""
    rain_row = float(row["net_top_in"]) - float(row["deviation_in"])
    terms = dict(dS=(m["dS"], row["dS"]), dSs=(m["dSs"], row["dS_ss"]), dPond=(m["dPond"], row["dPond"]), src=(m["src"], row["source_booked"]),
                 rain=(m["rain"], rain_row))
    diffs = {k: float(x) - float(y) for k, (x, y) in terms.items()}
    ref = -float(row["resid_ss"]) + float(m["sub_bnd_out"])
    dc = float(m["c_sum"]) - ref
    tol_c = TOL_I2 + TOL_I2 * abs(rain_row)
    ok = all(abs(v) <= TOL_I2 for v in diffs.values()) and abs(dc) <= tol_c
    return dict(pass_=bool(ok), diffs=diffs, closure_diff=dc, closure_tol=tol_c, minus_resid_ss=-float(row["resid_ss"]),
                sub_bnd_out=float(m["sub_bnd_out"]))


def c_i1(A, B):
    """C-I1: two runs' V_seg at the boundaries, exchange per chunk and host pressure at the chunk ends -- max |d| <= 1e-12."""
    d = dict(V=float(np.abs(np.asarray(A["V"], float) - np.asarray(B["V"], float)).max()),
             E=float(np.abs(np.asarray(A["E"], float) - np.asarray(B["E"], float)).max()),
             press=float(max(np.abs(np.asarray(x, float) - np.asarray(y, float)).max() for x, y in zip(A["press"], B["press"]))))
    mx = max(d.values())
    return dict(pass_=bool(mx <= TOL_C), exact=bool(mx == 0.0), max_abs=d)


# ---- the contact's allocation, the metered T_rep, the common partition (prereg §3.3, §3.1, §3.4; pure) ---------------------------
def contact_alloc(w_in, w_out, G, wet_frac):
    """§3.3: the contact's booked directional volumes per chunk and segment (out of the fill = the wet model's gross into the soil
    w_in; into it = w_out + G, w_4b2r.directional_books' magnitudes) split by the layer-47 side area's share of its wet area
    (W4b-2a's wet_share_L47) into (ii) and the remainder (iii), per chunk, before any sum."""
    sh = np.vectorize(a.wet_share_L47)(np.asarray(wet_frac, float))
    out, inn = np.asarray(w_in, float), np.asarray(w_out, float) + np.asarray(G, float)
    return dict(share=sh, ii_out=sh * out, iii_out=(1.0 - sh) * out, ii_in=sh * inn, iii_in=(1.0 - sh) * inn,
                label="allocated by area under the lumped law's single flux density (not metered on a face)",
                negative_components=int((out < 0).sum() + (inn < 0).sum()))


def t_rep_metered(cls, c_R, nb, cap_src):
    """§3.1: W4b-2a's T_rep = dP + A + link, metered -- per row (i) + (ii) + (iii) + (iv) + (v) (host faces; internal) + c_R + the
    network books' residual + (the capture + the sink ParFlow applied in R; 0 when they agree); in total (v) cancels."""
    t5 = cls["i"] + cls["ii"] + cls["iii"] + cls["iv"]
    rows = t5 + cls["v"] + c_R + nb + cap_src
    total = (t5 + c_R + nb + cap_src).sum(axis=-1)
    return dict(rows=rows, total=total, total_terms=("i", "ii", "iii", "iv", "c_R", "nb", "cap_src"), v_total=np.asarray(cls["v"]).sum(axis=-1))


def common_rep(rs, contact, Qrow, Orow):
    """§3.4 on the represented side at one endpoint (cumulative per row): (i) net; (ii) = the top cells' x-faces + the contact's
    layer-47 share; (iii) = the liners + the contact's remainder; (iv) = the 18 | 19 host faces + the network's outlet and overflow
    (out); T_c = (i) + the gross in of (ii) - (iv); X_c = their gross out. Gross terms are split by sign per face per step (host)
    and per chunk (contact) before they were summed."""
    i_ = class_i_net(rs)
    ii_in, ii_out = rs["ii_in"] + contact["ii_in"], rs["ii_out"] + contact["ii_out"]
    iii_in, iii_out = rs["iii_in"] + contact["iii_in"], rs["iii_out"] + contact["iii_out"]
    iv_in, iv_out = rs["iv_in"], rs["iv_out"] + np.asarray(Qrow, float) + np.asarray(Orow, float)
    return _partition(i_, ii_in, ii_out, iii_in, iii_out, iv_in, iv_out, rs["v_in"], rs["v_out"])


def _partition(i_, ii_in, ii_out, iii_in, iii_out, iv_in, iv_out, v_in, v_out):
    T_rows = i_ + ii_in + iii_in + iv_in
    X_rows = ii_out + iii_out + iv_out
    tot = lambda x: float(np.sum(x))
    cl = dict(i=dict(net=i_), ii=dict(gross_in=ii_in, gross_out=ii_out, net=ii_in - ii_out), iii=dict(gross_in=iii_in, gross_out=iii_out, net=iii_in - iii_out),
              iv=dict(gross_in=iv_in, gross_out=iv_out, net=iv_in - iv_out), v=dict(gross_in=v_in, gross_out=v_out, net=v_in - v_out))
    total = {k: {q: tot(x) for q, x in d.items()} for k, d in cl.items()}
    return dict(rows=cl, total=total, T_c=tot(T_rows), X_c=tot(X_rows), net=tot(T_rows) - tot(X_rows), T_c_rows=T_rows, X_c_rows=X_rows)


def res_class_frame(f, m, g):
    """§3.2 on one resolved frame (rates [m^3/d]; + = out of the fill for the faces): (i)'s s = W4b-2r's top_in; (ii) bin L47 and
    (iii) bins L46 - L43 + the bottom, by sign per face cell (frame_meter's q_pos / q_neg); the y-faces of the fill layers by sign per
    face cell: (v) the faces j | j+1 (j = 0-17) and (iv) the face 18 | 19; y0 = the fill's y = 0 face (frame_meter's y0_fill)."""
    nr = NROW
    cs, ks = slice(r.FILL_C0, r.FILL_C1 + 1), slice(r.FILL_K0, r.FILL_K1 + 1)
    yf = (np.asarray(f["vely"], float)[:, :, cs] * (float(g["dx"]) * float(g["dz"]) * np.asarray(g["dzs"], float))[:, None, None])[ks]
    pos = np.maximum(yf, 0.0).sum(axis=(0, 2))
    neg = np.minimum(yf, 0.0).sum(axis=(0, 2))
    return dict(s=m["top_in"][:nr], ii_pos=m["q_pos"][:nr, 0], ii_neg=m["q_neg"][:nr, 0], iii_pos=m["q_pos"][:nr, 1:].sum(axis=1),
                iii_neg=m["q_neg"][:nr, 1:].sum(axis=1), v_pos=pos[1:nr], v_neg=neg[1:nr], iv_pos=float(pos[nr]), iv_neg=float(neg[nr]),
                y0=m["y0_fill"])


def res_partition(t, cl, W, pond, rule="right"):
    """§3.2: the resolved classes per frame, cumulated under one rule (w4b2r.cumulate; 'trap' with ParFlow's missing frame-0 flux,
    w4b2r.frame0), in the common partition's terms per row: (i) = s + the strip pond's change; (ii), (iii) gross in / out; (iv) gross
    in / out (the last row); (v) per row from each row's side (in from and out to its neighbours); y0 into row 0."""
    cum = lambda x: r.cumulate(t, r._rate(np.asarray(x, float), rule), rule)
    W, pond = np.asarray(W, float), np.asarray(pond, float)
    vp, vn = cum(cl["v_pos"]), cum(cl["v_neg"])
    nf, nr = W.shape
    v_out, v_in = np.zeros((nf, nr)), np.zeros((nf, nr))
    v_out[:, :-1] += vp
    v_out[:, 1:] += -vn
    v_in[:, :-1] += -vn
    v_in[:, 1:] += vp
    i_ = cum(cl["s"]) + (pond - pond[0])
    return dict(i=i_, ii_in=-cum(cl["ii_neg"]), ii_out=cum(cl["ii_pos"]), iii_in=-cum(cl["iii_neg"]), iii_out=cum(cl["iii_pos"]),
                iv_in=-cum(cl["iv_neg"]), iv_out=cum(cl["iv_pos"]), v_in=v_in, v_out=v_out, y0=cum(cl["y0"]), dW=W - W[0], dpond=pond - pond[0])


def common_res(P, n):
    """§3.4 on the resolved side at frame n of res_partition's series."""
    nr = P["i"].shape[1]
    iv_in, iv_out = np.zeros(nr), np.zeros(nr)
    iv_in[-1], iv_out[-1] = P["iv_in"][n], P["iv_out"][n]
    return _partition(P["i"][n], P["ii_in"][n], P["ii_out"][n], P["iii_in"][n], P["iii_out"][n], iv_in, iv_out, P["v_in"][n], P["v_out"][n])


# ---- the prescribed schedule (prereg §2.3; F1, F5) ------------------------------------------------------------------------------
def k_schedule(t, t_b=T_B):
    """K_fo's chunk lengths to t_b, each ph.rnd of the archived difference (the host clock)."""
    t = np.asarray(t, float)
    iB = r._ix(t, t_b)
    return [ph.rnd(float(t[k + 1] - t[k])) for k in range(iB)]


def c_feedback():
    """K's feedback (W4b-2c's feedback_of('K')) with on_limit 'flag', the only change a forced schedule needs (coupler.py: a forced
    chunk cannot be halved)."""
    fb = dict(c.feedback_of("K"))
    fb["on_limit"] = "flag"
    return fb


# ---- the tolerances and the qualification (prereg §4; pure) -------------------------------------------------------------------
def tau(kind, res=None, t=None):
    """§4.1's tau from the resolved value: 'total' max(0.10 |res|, 2 L); 'row' max(0.10 |res|, 0.1 L) [m^3]; 'depth' max(0.10 d, 5 mm)
    [mm]; 'onset' 0.10 t + 0.003472 d; 'depletion' 0.10 (t - t_a) + 0.020833 d (t = res)."""
    x = res if t is None else t
    f = dict(total=lambda v: max(0.10 * abs(v), 2.0 * LITRE), row=lambda v: max(0.10 * abs(v), 0.1 * LITRE),
             depth=lambda v: max(0.10 * abs(v), 5.0), onset=lambda v: 0.10 * v + 0.003472, depletion=lambda v: 0.10 * (v - T_A) + 0.020833)
    return float(f[kind](float(x)))


def category(terms, tau_, event=False):
    """§4.2: 'qualified' when every term <= tau / 3 (events: the error alone); 'not qualified on <terms>' naming each above;
    'not comparable' without a tau; 'not read' when a term is missing."""
    if tau_ is None:
        return "not comparable"
    if any(v is None for v in terms.values()):
        return "not read"
    over = [k for k, v in terms.items() if (k != "closure" or not event) and float(v) > tau_ / 3.0]
    return "qualified" if not over else "not qualified on " + " | ".join(over)


def rep_outcome(d_tol, d_sched, c_x1, c_x001, tau):
    """§4.2's represented outcomes, as registered: 'qualified at x 1' when max(|C2 - C1|, |C1 - K_fo|) and K_fo's own closure are
    <= tau / 3; 'qualified at x 0.01 only' when |C2 - C1| > tau / 3 but |C1 - K_fo| and C2's closure are <= tau / 3; 'not qualified'
    otherwise; 'not read' when a term is missing."""
    if d_tol is None or d_sched is None or c_x1 is None:
        return "not read"
    t3 = tau / 3.0
    if max(d_tol, d_sched) <= t3 and c_x1 <= t3:
        return "qualified at x 1"
    if d_tol > t3 and d_sched <= t3 and c_x001 is not None and c_x001 <= t3:
        return "qualified at x 0.01 only"
    return "not qualified"


def event_error(t1, t2):
    """An event's difference in time: 0 when neither side has it, inf when only one has."""
    if t1 is None and t2 is None:
        return 0.0
    if t1 is None or t2 is None or (isinstance(t1, float) and math.isinf(t1)) or (isinstance(t2, float) and math.isinf(t2)):
        return float("inf")
    return abs(float(t1) - float(t2))


# ---- the stop rules (prereg §1) ----------------------------------------------------------------------------------------------------
def c2_may_run(C1):
    return bool(C1 is not None and C1.get("reached_t_b"))


def metered_readable(H):
    h = (H or {}).get("H1") or {}
    return bool(h.get("I1", {}).get("pass_") and h.get("I2", {}).get("pass_"))


def resolved_read(R):
    return bool((R or {}).get("R_I1", {}).get("pass_"))


def reached_endpoints(times, endpoints=ENDPOINTS):
    t = np.asarray(times, float)
    return [e for e in endpoints if np.any(np.abs(t - e) <= r.EPS_T)]


# ---- the review supplement (record §10; Codex's review 2026-10-15; pure) -----------------------------------------------------
REP_CANDIDATE = "x 1 fails the sensitivity screen; x 0.01 is the candidate, not qualified"
_DEP_STATE = {"depleted": "observed", "ponded at t_b": "right-censored", "dry at t_a": "dry at rain-off"}


def event_state(kind, t, label, read=True):
    """Review §3: one run's state for one event. A depletion from its bracket label (w4b2r.events): 'depleted' -> 'observed',
    'ponded at t_b' -> 'right-censored' (above the threshold at the run's last boundary), 'dry at t_a' -> 'dry at rain-off'; an
    onset is 'observed' or 'right-censored' (none by t_a). 'not read' without the run's bracket. A time that contradicts the label
    raises."""
    if not read:
        return "not read"
    if kind == "onset":
        return "observed" if t is not None else "right-censored"
    st = _DEP_STATE[label]
    if (st == "observed") != (t is not None):
        raise ValueError(f"a depletion time {t!r} with the label {label!r}")
    return st


def censored_reading(rep_state, t_rep, res_state, t_res, tau_, t_end):
    """Review §3: one event compared with censoring. Both observed: the signed difference rep - res, within / outside tau. One side
    right-censored at t_end and the other observed at t: the censored event is later than t_end, so the difference exceeds t_end - t
    strictly -- 'outside tau (lower bound)' when that bound >= tau, else 'unresolved at this horizon'. Both censored: 'jointly
    censored' (no finite time; not an agreement). A side dry at rain-off has no event."""
    out = lambda kind, reading, diff=None, bound=None: dict(kind=kind, diff=diff, bound=bound, reading=reading)
    if "not read" in (rep_state, res_state):
        return out("not read", "not read")
    if "dry at rain-off" in (rep_state, res_state):
        who = "either" if rep_state == res_state else ("rep" if rep_state == "dry at rain-off" else "res")
        return out(f"no event on {who}", f"no event on {who}")
    if rep_state == res_state == "right-censored":
        return out("jointly censored", "jointly censored")
    if rep_state == res_state == "observed":
        d = float(t_rep) - float(t_res)
        return out("both observed", "no tau" if tau_ is None else ("within tau" if abs(d) <= tau_ else "outside tau"), diff=d)
    kind, b = (("rep right-censored", float(t_end) - float(t_res)) if rep_state == "right-censored"
               else ("res right-censored", float(t_end) - float(t_rep)))
    rd = "no tau" if tau_ is None else ("outside tau (lower bound)" if b >= tau_ else "unresolved at this horizon")
    return out(kind, rd, bound=b)


def rep_status(outcome, rep_states=None):
    """Review §2 - §3: the prospective reading of a registered represented outcome (the outcome itself is kept beside it). 'qualified
    at x 0.01 only' -> REP_CANDIDATE: |C1 - K_fo| tests the replay of the accepted schedule and C2's closure its conservation,
    neither C2's accuracy. An event right-censored (or dry) on every represented run had event_error(None, None) = 0 read as
    agreement; it has no finite time."""
    if rep_states and all(x == "right-censored" for x in rep_states):
        return "right-censored on every represented run"
    if rep_states and all(x == "dry at rain-off" for x in rep_states):
        return "no event on any represented run"
    return REP_CANDIDATE if outcome == "qualified at x 0.01 only" else outcome


def event_state_table(items, labels):
    """Review §3 on E's event items: each run's state (R4, K_fo, C1, C2; labels = their 'reg' / contract brackets), the comparison
    with censoring of the represented side the baseline uses (K_fo; C2 where the registered outcome is 'x 0.01 only') against R4,
    the registered categories and baseline reading (baseline_reading's) kept beside it (None where the baseline skipped the item)."""
    runs = ("R4", "K_fo", "C1", "C2")
    base = {(b["id"], b["row"]): b["reading"] for b in baseline_reading(items) if b["e"] is None}       # the registered reader
    out = []
    for it in items:
        if it["e"] is not None:
            continue
        ev, kind = it["id"].split("_")[0], ("onset" if "onset" in it["id"] else "depletion")
        st = {}
        for k in runs:
            br = labels.get(k)
            lab = None if (br is None or it["row"] is None or kind == "onset") else br[ev]["label"][it["row"]]
            st[k] = event_state(kind, it[k], lab, read=br is not None)
        side = "C2" if it["rep"] == "qualified at x 0.01 only" else "K_fo"
        out.append(dict(id=it["id"], row=it["row"], kind=kind, tau=it["tau"], states=st, times={k: it[k] for k in runs}, rep_side=side,
                        reading=censored_reading(st[side], it[side], st["R4"], it["R4"], it["tau"], T_B),
                        registered=dict(res=it["res"], rep=it["rep"]), rep_status=rep_status(it["rep"], tuple(st[k] for k in ("K_fo", "C1", "C2"))),
                        registered_baseline=base.get((it["id"], it["row"]))))
    return out


def wet_branch(u_sum, s_sum):
    """Review §1: the branch of Coupler.contacts()' wet fraction: 'U = 0' (no dry band thickness: wet = 1 by W4b-1c deviation 6's
    override), 'S = 0' (wet = 0), else 'physical' (free surface + fringe over 2D + w; below 6/7 while the band has dry thickness)."""
    if u_sum <= 0.0:
        return "U = 0"
    if s_sum <= 0.0:
        return "S = 0"
    return "physical"


def attempt_series(records, k, attempt, j):
    """Review §1: one interface attempt's iterates on segment j, in order: the midpoint volume, the wet fraction and its branch, the
    wet and dry contacts, E (after the availability correction) and whether the correction acted on j, the limiting component."""
    rs = sorted((x for x in records if x["k"] == k and x["attempt"] == attempt), key=lambda x: x["it"])
    out = []
    for x in rs:
        ep = x.get("E_proposal")
        out.append(dict(it=x["it"], V_m3=float(x["V_mid_in"][j]), wet=float(x["wet_frac"][j]), u=float(x["u_sum"][j]), s=float(x["s_sum"][j]),
                        branch=wet_branch(float(x["u_sum"][j]), float(x["s_sum"][j])), contact=x["contact"][j], contact_dry=x["contact_dry"][j],
                        E_m3_d=float(x["E"][j]), correction_seg=bool(ep is not None and float(ep[j]) != float(x["E"][j])),
                        limiting=x["limiting"], limiting_raw_m=float(x["limiting_raw_m"]), resid_max=float(x["resid_max"]), retained=bool(x["retained"])))
    return out


def branch_transitions(series):
    """Review §1: the consecutive iterates whose branch differs, with the change in midpoint volume, wet fraction, E and dry contact."""
    return [dict(from_it=a_["it"], to_it=b_["it"], branch_from=a_["branch"], branch_to=b_["branch"], dV_m3=b_["V_m3"] - a_["V_m3"],
                 wet_from=a_["wet"], wet_to=b_["wet"], dE_m3_d=b_["E_m3_d"] - a_["E_m3_d"], dry_from=a_["contact_dry"], dry_to=b_["contact_dry"])
            for a_, b_ in zip(series, series[1:]) if a_["branch"] != b_["branch"]]


def stalled_attempts(records, max_iter):
    """Review §1: every interface attempt that ended at its iteration limit unconverged (last it = max_iter - 1, scaled residual > 1),
    with its final limiting component (far:<segment>:<band layer index>) and that segment's branch switches after the initial far
    adjustment (between iterates from it 2 on)."""
    att = {}
    for x in records:
        att.setdefault((x["k"], x["attempt"]), []).append(x)
    out = []
    for (k, at), rs in sorted(att.items()):
        last = max(rs, key=lambda x: x["it"])
        if last["it"] != max_iter - 1 or float(last["resid_max"]) <= 1.0:
            continue
        parts = last["limiting"].split(":")
        j = int(parts[1])
        ser = attempt_series(records, k, at, j)
        sw = [t for t in branch_transitions(ser) if t["from_it"] >= 2]
        out.append(dict(k=k, attempt=at, limiting=last["limiting"], seg=j, layer_index=(int(parts[2]) if len(parts) > 2 else None),
                        retained=bool(last["retained"]), final_resid_scaled=float(last["resid_max"]), switches_after_it2=len(sw)))
    return out


def path_differences(rep, res):
    """Review §5: rep - res of the common partition's totals by class, and their sums: the land surface (i) plus the subsurface gross
    in ((ii) - (iv)) close on T_c; the gross out of (ii) - (iv) on X_c. Arithmetic, not a calibration objective."""
    d = lambda c, q: float(rep["total"][c][q]) - float(res["total"][c][q])
    o = dict(land=d("i", "net"), ii_in=d("ii", "gross_in"), iii_in=d("iii", "gross_in"), iv_in=d("iv", "gross_in"),
             ii_out=d("ii", "gross_out"), iii_out=d("iii", "gross_out"), iv_out=d("iv", "gross_out"),
             T_c=float(rep["T_c"]) - float(res["T_c"]), X_c=float(rep["X_c"]) - float(res["X_c"]))
    o["subsurface_in"] = o["ii_in"] + o["iii_in"] + o["iv_in"]
    o["closure_T"] = o["land"] + o["subsurface_in"] - o["T_c"]
    o["closure_X"] = o["ii_out"] + o["iii_out"] + o["iv_out"] - o["X_c"]
    return o


# ---- the stages -------------------------------------------------------------------------------------------------------------------
STAGE_JSON = dict(B="W4b2q_B", R="W4b2q_R", H="W4b2q_H", C1="W4b2q_C1", C2="W4b2q_C2", M="W4b2q_M", E="W4b2q_E", summary="W4b2q_gates", review="W4b2q_review")


def _refuse(out, name):
    r._refuse(out, name)


def _b_passed(out):
    B = r._need(out, STAGE_JSON["B"], "B has not run")
    if not B.get("all_pass"):
        raise SystemExit("B did not pass: nothing native runs (prereg §1)")
    return B


def _save(out, key, rec):
    fl._save_json(out, STAGE_JSON[key], r._js(rec))


def stage_B(out, log=print):
    """§5.1: tests/test_w4b2q.py, the network suite and the cases suite (as W4b-2a's B)."""
    import concurrent.futures as cf
    import xml.etree.ElementTree as ET
    _refuse(out, STAGE_JSON["B"])
    os.makedirs(out, exist_ok=True)
    net_dir = os.path.normpath(os.path.join(HERE, "..", "..", "network"))
    t0 = time.perf_counter()

    def suite(key, cwd, args):
        xml = os.path.join(out, f"B_{key}_junit.xml")
        if os.path.exists(xml):
            raise SystemExit(f"{xml} exists (immutable)")
        p = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", f"--junitxml={xml}"] + args, cwd=cwd,
                           capture_output=True, text=True)
        cases = {}
        for tc in ET.parse(xml).getroot().iter("testcase"):
            st = ("failed" if tc.find("failure") is not None or tc.find("error") is not None else
                  ("skipped" if tc.find("skipped") is not None else "passed"))
            cases[f"{tc.get('classname')}::{tc.get('name')}"] = st
        counts = {s: sum(1 for v in cases.values() if v == s) for s in ("passed", "failed", "skipped")}
        return key, dict(returncode=p.returncode, counts=counts, failed=[k for k, v in cases.items() if v == "failed"],
                         tail=p.stdout.splitlines()[-3:], cases=(cases if key == "U" else None), wall_s=time.perf_counter() - t0)

    jobs = (("U", net_dir, ["tests/test_w4b2q.py"]), ("network", net_dir, ["tests"]), ("cases", HERE, ["."]))
    with cf.ThreadPoolExecutor(max_workers=3) as ex:
        res = dict(f.result() for f in [ex.submit(suite, *j) for j in jobs])
    for k, v in res.items():
        log(f"  B {k}: {v['counts']}; rc {v['returncode']}; {v['wall_s']:.0f} s")
    u = res["U"]
    rec = dict(prereg=PREREG, deviation=1, wall_s=time.perf_counter() - t0, results=res,
               u_pass=bool(u["returncode"] == 0 and u["counts"]["failed"] == 0 and u["counts"]["skipped"] == 0 and u["cases"]),
               all_pass=bool(all(v["returncode"] == 0 for v in res.values()) and u["counts"]["skipped"] == 0))
    _save(out, "B", rec)
    log(f"  B: U pass {rec['u_pass']}; all pass {rec['all_pass']}; {rec['wall_s']:.0f} s")
    if not rec["all_pass"]:
        raise SystemExit("B failed: nothing native runs (prereg §1)")


# ---- R ------------------------------------------------------------------------------------------------------------------------------
def r4_env():
    """§2.1: R2's environment (w4b2r.run_env: the banked tag, PF_SUBSTEPS 20, one thread, PF_FRAME_MULT 18) with PF_TOL 1e-8."""
    env = r.run_env("R2")
    env["PF_TOL"] = R4["tol"]
    if env.get("PF_FRAME_MULT") != str(R4["fm"]):
        raise ValueError("R2's environment is not PF_FRAME_MULT 18")
    return env


def r4_tag():
    i, j = r.BANKED.index("_sd0.6"), r.BANKED.index("_h3")
    return r.BANKED[:i] + f"_sd{T_A:g}_rd{r.REC_DUR:g}" + f"_tol{R4['tol']}" + f"_fm{R4['fm']}" + r.BANKED[j:]


def _run_deck(env_add, wd, cap_s, label):
    env = dict(os.environ)
    env.update(env_add)
    env["PARFLOW_DIR"] = os.path.expanduser(os.environ.get("PARFLOW_DIR", "~/parflow/install"))
    t0 = time.perf_counter()
    with open(os.path.join(wd, f"{label}.deck.log"), "w") as fh:
        p = subprocess.Popen([sys.executable, r.DECK], cwd=wd, env=env, stdout=fh, stderr=subprocess.STDOUT)
        try:
            rc, capped = p.wait(timeout=cap_s), False
        except subprocess.TimeoutExpired:
            p.kill()
            rc, capped = p.wait(), True
    return dict(rc=rc, wall_s=time.perf_counter() - t0, cost_limited=capped)


def res_classes_at(S, Rc):
    """§3.2 / §3.4 on one resolved run at every endpoint, both rules: the common partition (rows and totals), the strip's storage
    and pond change per row, W4b-2a's fill closure per row (res_rows), and the partition's own row balance against it."""
    t = S["t"]
    cl = S["extra"]
    W, pond = S["M"]["Wc"][:, :NROW], Rc["pond_row"][:, :NROW]
    out = {}
    for rule in ("right", "trap"):
        P = res_partition(t, cl, W, pond, rule)
        rows = a.res_rows(S, rule)
        at = {}
        for e in ENDPOINTS:
            n = r._ix(t, e)
            cp = common_res(P, n)
            store = P["dW"][n] + P["dpond"][n]
            net = np.array(cp["T_c_rows"]) - np.array(cp["X_c_rows"]) + cp["rows"]["v"]["net"]
            net[0] += P["y0"][n]
            clo = rows["closure"][n, :NROW]
            at[str(e)] = dict(partition=cp, store_rows=store, closure_rows=clo, y0=float(P["y0"][n]),
                              balance_resid_max=float(np.abs(store - net - clo).max()))
        out[rule] = at
    return out


def stage_R(out, log=print):
    """R4 in a fresh R4/ (§2.1); R-I1; R4's contract observables through W4b-2a's resolved readers; the classes on R1 - R4."""
    import w4b1dd_diag as dd
    _refuse(out, STAGE_JSON["R"])
    _b_passed(out)
    t0 = time.perf_counter()
    moved = dd._fresh_dir(out, "R4")
    if moved:
        log(f"  R4: an existing directory moved aside to {moved}")
    wd = os.path.join(out, "R4")
    os.makedirs(os.path.join(wd, "runs"))
    os.makedirs(os.path.join(wd, "summaries"))
    env = r4_env()
    g = _run_deck(env, wd, r.CAP_MIN["R"] * 60, "R4")
    tag = r4_tag()
    rdir = os.path.join(wd, "runs", tag)
    g.update(tag=tag, run_dir=rdir, exists=os.path.isdir(rdir))
    log(f"  R4: rc {g['rc']}, {g['wall_s']:.0f} s, exists {g['exists']}")
    rec = dict(prereg=PREREG, run=g, env=env)
    S = Rc = run = None
    if g["exists"]:
        run = r.ResRun(rdir, tag)
        g["phases"] = {p_: dict(reached=pf_logs.reached(run.log(p_)), duration=run.dur[p_], complete=bool(pf_logs.phase_complete(run.log(p_), run.dur[p_])),
                                frames=run.nframes[p_]) for p_ in r.PHASES}
        ep = r.endpoint_frames(run.index(), ENDPOINTS, strict=False)
        S, Rc = a.res_frames(run, log, extra=res_class_frame)
        I1 = dict(complete=bool(g["rc"] == 0 and all(v["complete"] for v in g["phases"].values())),
                  endpoints_are_frames=bool(all(v is not None for v in ep.values())), velocities=not S["vel_missing"], vel_missing=S["vel_missing"][:20])
    else:
        I1 = dict(complete=False, endpoints_are_frames=False, velocities=False)
    I1["pass_"] = bool(I1["complete"] and I1["endpoints_are_frames"] and I1["velocities"])
    rec["R_I1"] = I1
    log(f"  R-I1: {I1}")
    if I1["pass_"]:
        Eq = r._js(r._res_quantities(S))
        rb4 = r.res_budget(rdir, tag, Eq)
        base = a.res_baseline(run, S, Rc, rb4)
        rec["R4"] = dict(at=base["at"], bracket=base["bracket"], recon={k: v for k, v in base["recon"].items() if k != "dF_total"},
                         quanta=base["quanta"], frame_dt=base["frame_dt"], budget=rb4,
                         E_quantities={k: Eq[k] for k in ("onsets", "events", "GR2", "GR3") if k in Eq})
    Rj = r._need(SRC_R, "W4b2r_R", "W4b-2r's archive")
    classes = {}
    for key in r.RUNS:
        gk = Rj["runs"][key]
        Sk, Rck = a.res_frames(r.ResRun(gk["run_dir"], gk["tag"]), log, extra=res_class_frame)
        classes[key] = res_classes_at(Sk, Rck)
    if I1["pass_"]:
        classes["R4"] = res_classes_at(S, Rc)
    rec["classes"] = classes
    rec["wall_s"] = time.perf_counter() - t0
    _save(out, "R", rec)
    log(f"  R: R-I1 {I1['pass_']}; classes on {sorted(classes)}")


# ---- H and M: the replays ---------------------------------------------------------------------------------------------------------
def _ledger_rows(kdir):
    z = fl._npz(os.path.join(kdir, "coupled.npz"))
    return z, json.loads(str(z["rows"]))


def _end_quantities(g, reg, press, satur):
    """A chunk's end state reduced: R's storage (phi S V + Ss V p S) and pond per row, the domain's storage and pond."""
    st = g["por"] * satur * g["vol"] + g["ss"] * g["vol"] * press * satur
    pond = np.maximum(press[-1], 0.0) * g["dx"] * g["dy"]
    top = reg["top"]
    R_st = np.array([float(st[m].sum()) for m in reg["masks"]])
    R_pd = np.zeros(reg["nrow"])
    for j, i in reg["tops"]:
        R_pd[int(reg["rowmap"][top, j, i])] += float(pond[j, i])
    return dict(R_storage=R_st, R_pond=R_pd, storage=float(st.sum()), pond=float(pond.sum()))


def _replay_arm(out, label, src_dir, rows, n, tol_mult, step_div, g, reg, gates, log=print):
    """One replay arm: chunks 0..n-1 of src_dir's accepted runs, each alone from its archived start state (§2.2, §2.4); per chunk
    the run, the meter, the end-state reductions and, with `gates`, H-I1 / H-I2 against src_dir's archive and ledger rows."""
    import w4b1dd_diag as dd
    moved = dd._fresh_dir(out, label)
    if moved:
        log(f"  {label}: an existing directory moved aside to {moved}")
    base = os.path.join(out, label)
    os.makedirs(base)
    recs, meters = [], []
    t0 = time.perf_counter()
    for k in range(n):
        name = rows[k]["name"]
        d = os.path.join(base, f"c{k:04d}")
        st = stage_replay(src_dir, name, d, tol_mult, step_div)
        rr = run_replay(d, name)
        rec = dict(k=k, name=name, changed=st["changed"], **rr)
        nat = pf_logs.kinsol_native(pf_logs.kinsol_log_for(os.path.join(d, f"{name}.out.log")))
        rec["native"] = dict(steps=nat.get("steps"), nni_total=nat.get("nni_total"), failures=nat.get("failures")) if nat else None
        if not rr["complete"]:
            rec["stalled"] = True
            recs.append(rec)
            meters.append(None)
            log(f"    {label} chunk {k}: not complete (rc {rr['rc']}, capped {rr['capped']}): its terms are not read")
            continue
        m = chunk_meter(d, name, g, reg)
        tot = {q: float(m["dom"][q].sum()) for q in m["dom"]}
        rec.update(stalled=False, steps=m["n"], seq_ok=m["seq_ok"], failures=m["failures"], dt_vs_evaptranssum=m["dt_vs_evaptranssum"],
                   totals=tot, resid_ss_meter=-(tot["c_sum"] - tot["sub_bnd_out"]), c_R=float(m["cls"]["c_R"].sum()),
                   end=_end_quantities(g, reg, m["end_press"], m["end_satur"]))
        if gates:
            arch = os.path.join(src_dir, f"{name}.out")
            P_a, _S_a, O_a, E_a = ph.read_frame(src_dir, name, 1, require_overland=True, require_evap=m["has_evap"])
            I1 = h_i1(m["end_press"], P_a, [m["osum_sum"]], O_a.reshape(m["osum_sum"].shape), None if not m["has_evap"] else [m["esum_sum"]],
                      E_a if m["has_evap"] else None, m["steps_log"], pf_logs.step_table(arch + ".log"))
            I2 = h_i2(dict(tot, sub_bnd_out=tot["sub_bnd_out"]), rows[k])
            rec["I1"], rec["I2"] = I1, I2
        recs.append(rec)
        meters.append(m)
        if k % 10 == 9 or k == n - 1:
            log(f"    {label}: {k + 1} / {n} chunks ({time.perf_counter() - t0:.0f} s)")
    return recs, meters, time.perf_counter() - t0


def _save_meters(path, meters):
    """The per-chunk meters (classes per step and row, the domain terms per step, dt, the cell-closure maps) in one npz."""
    keep = {}
    for k, m in enumerate(meters):
        if m is None:
            continue
        keep[f"c{k:04d}_dt"] = m["dt"]
        keep[f"c{k:04d}_t"] = m["t"]
        keep[f"c{k:04d}_cmap"] = m["cmap"]
        keep[f"c{k:04d}_vface"] = m["vface"]
        for q, v in m["dom"].items():
            keep[f"c{k:04d}_dom_{q}"] = v
        for q, v in m["cls"].items():
            keep[f"c{k:04d}_cls_{q}"] = v
    np.savez_compressed(path, **keep)


def chunk_classes(meters):
    """Per chunk and row, each class term summed over the chunk's steps (None for a chunk not read)."""
    return [None if m is None else {q: m["cls"][q].sum(axis=0) for q in CLASS_TERMS} | dict(v_face=m["vface"].sum(axis=0)) for m in meters]


def _gate_summary(recs, key):
    got = [x.get(key) for x in recs]
    fails = [x["k"] for x, gk in zip(recs, got) if gk is None or not gk["pass_"]]
    out = dict(pass_=not fails and len(got) > 0, failing_chunks=fails, chunks=len(got))
    if key == "I1":
        vals = [gk for gk in got if gk is not None]
        out.update(exact_all=bool(vals and all(gk["exact"] for gk in vals) and len(vals) == len(got)),
                   max_dp=float(max((gk["max_dp"] for gk in vals), default=float("nan"))),
                   steps_equal_all=bool(all(gk["steps_equal"] for gk in vals)))
    else:
        vals = [gk for gk in got if gk is not None]
        out.update(max_abs_term=float(max((max(abs(v) for v in gk["diffs"].values()) for gk in vals), default=float("nan"))),
                   max_abs_closure=float(max((abs(gk["closure_diff"]) for gk in vals), default=float("nan"))),
                   sub_bnd_out_max_abs=float(max((abs(gk["sub_bnd_out"]) for gk in vals), default=float("nan"))))
    return out


def _to_endpoints(t, per_chunk):
    """Cumulative sums of a per-chunk series at each endpoint the chunk times reach (None for a chunk not read: the endpoints after
    it are not read)."""
    t = np.asarray(t, float)
    out = {}
    for e in ENDPOINTS:
        hit = np.flatnonzero(np.abs(t - e) <= r.EPS_T)
        if not hit.size:
            continue
        i = int(hit[0])
        xs = per_chunk[:i]
        out[str(e)] = None if any(x is None for x in xs) else (np.sum(np.asarray(xs, float), axis=0) if xs else 0.0)
    return out


def cmap_summary(cmaps, reg, upto):
    """§5.3 (H): where the residual is -- the cell closures summed over chunks 0..upto-1, by region: R, the band soil beside the
    trench (layers 43-47, columns 5 and 7), the rest of the top five layers, the deeper soil; and per layer."""
    if any(m is None for m in cmaps[:upto]):
        return None
    cm = np.sum(cmaps[:upto], axis=0)
    rm = reg["rowmap"]
    nz = rm.shape[0]
    R = rm >= 0
    band = np.zeros(rm.shape, bool)
    band[r.FILL_K0:, :NROW, [r.REP_COL - 1, r.REP_COL + 1]] = True
    top5 = np.zeros(rm.shape, bool)
    top5[nz - 5:] = True
    parts = dict(R=float(cm[R].sum()), band_beside=float(cm[band & ~R].sum()), top_layers_other=float(cm[top5 & ~band & ~R].sum()),
                 deeper=float(cm[~top5].sum()))
    return dict(total=float(cm.sum()), abs_total=float(np.abs(cm).sum()), parts=parts, per_layer=[float(x) for x in cm.sum(axis=(1, 2))],
                per_column=[float(x) for x in cm.sum(axis=(0, 1))])


def stage_H(out, log=print):
    """H1 / H2 / H3 on K_fo's 80 accepted chunks (§2.2), in parallel; H-I1 and H-I2 on H1 (§5.2); the readings of §5.3 (H)."""
    import concurrent.futures as cf
    _refuse(out, STAGE_JSON["H"])
    _b_passed(out)
    t0 = time.perf_counter()
    z, rows = _ledger_rows(SRC_K)
    t = np.asarray(z["times"], float)
    sch = k_schedule(t)
    if len(sch) != N_K:
        raise SystemExit(f"K_fo has {len(sch)} chunks to t_b, not {N_K}")
    cfg, g, reg = rep_geom()
    db0 = pf_logs.read_pfidb(os.path.join(SRC_K, f"{rows[0]['name']}.pfidb"))
    th = np.array([float(db0[f"Cell.{k}.dzScale.Value"]) for k in range(cfg.nz)]) * float(db0["ComputationalGrid.DZ"])
    if np.abs(th - g["thick"]).max() > 1e-12:
        raise SystemExit("the archived runs' layer thicknesses are not the construction's")
    with cf.ThreadPoolExecutor(max_workers=len(H_ARMS)) as ex:
        futs = {arm: ex.submit(_replay_arm, out, arm, SRC_K, rows, N_K, s_["tol_mult"], s_["step_div"], g, reg, arm == "H1", log)
                for arm, s_ in H_ARMS.items()}
        got = {arm: f.result() for arm, f in futs.items()}
    rec = dict(prereg=PREREG, deviation=1, schedule=sch, arms={})
    cmaps = {}
    for arm, (recs, meters, wall) in got.items():
        _save_meters(os.path.join(out, f"{arm}_meter.npz"), meters)
        cmaps[arm] = [None if m is None else m["cmap"] for m in meters]
        per = [None if x.get("stalled") else x["resid_ss_meter"] for x in recs]
        cR = [None if x.get("stalled") else x["c_R"] for x in recs]
        ar = dict(wall_s=wall, chunks=recs, stalled=[x["k"] for x in recs if x.get("stalled")],
                  steps=int(sum(x.get("steps", 0) for x in recs)), nni_total=int(sum((x.get("native") or {}).get("nni_total") or 0 for x in recs)),
                  seq_not_ok=[x["k"] for x in recs if not x.get("stalled") and not x["seq_ok"]],
                  halvings=int(sum(sum(f for f in x.get("failures", []) if f) for x in recs if not x.get("stalled"))),
                  dt_vs_evaptranssum_max=float(max((x.get("dt_vs_evaptranssum", 0.0) for x in recs), default=0.0)),
                  resid_ss_to=_to_endpoints(t, per), c_R_to=_to_endpoints(t, cR),
                  cmap_t_a=cmap_summary(cmaps[arm], reg, r._ix(t, T_A)), cmap_t_b=cmap_summary(cmaps[arm], reg, N_K))
        if arm == "H1":
            ar["I1"], ar["I2"] = _gate_summary(recs, "I1"), _gate_summary(recs, "I2")
            ar["archived_resid_ss_to"] = _to_endpoints(t, [float(rows[k]["resid_ss"]) for k in range(N_K)])
        rec["arms"][arm] = ar
        log(f"  {arm}: {wall:.0f} s; steps {ar['steps']}; stalled {ar['stalled']}; resid_ss to t_a {ar['resid_ss_to'].get(str(T_A))}")
    rec["H1"] = dict(I1=rec["arms"]["H1"]["I1"], I2=rec["arms"]["H1"]["I2"])
    log(f"  H-I1 {rec['H1']['I1']['pass_']} (exact {rec['H1']['I1']['exact_all']}, max dp {rec['H1']['I1']['max_dp']:.3e}); "
        f"H-I2 {rec['H1']['I2']['pass_']} (max closure diff {rec['H1']['I2']['max_abs_closure']:.3e})")
    diffs = {}
    for a_, b_ in (("H2", "H1"), ("H3", "H2")):
        A_, B_ = rec["arms"][a_]["chunks"], rec["arms"][b_]["chunks"]
        dd_ = []
        for x, y in zip(A_, B_):
            if x.get("stalled") or y.get("stalled"):
                dd_.append(None)
                continue
            dd_.append(dict(R_storage=(np.array(x["end"]["R_storage"]) - np.array(y["end"]["R_storage"])).tolist(),
                            R_pond=(np.array(x["end"]["R_pond"]) - np.array(y["end"]["R_pond"])).tolist(),
                            storage=x["end"]["storage"] - y["end"]["storage"], pond=x["end"]["pond"] - y["end"]["pond"]))
        ok = [d_ for d_ in dd_ if d_ is not None]
        diffs[f"{a_}-{b_}"] = dict(per_chunk=dd_, not_read=[k for k, d_ in enumerate(dd_) if d_ is None],
                                   R_abs_sum_to_t_b=float(sum(abs(sum(d_["R_storage"])) + abs(sum(d_["R_pond"])) for d_ in ok)),
                                   R_storage_abs_sum=float(sum(abs(sum(d_["R_storage"])) for d_ in ok)), R_pond_abs_sum=float(sum(abs(sum(d_["R_pond"])) for d_ in ok)),
                                   domain_storage_abs_sum=float(sum(abs(d_["storage"]) for d_ in ok)))
    rec["end_state_differences"] = diffs
    rec["wall_s"] = time.perf_counter() - t0
    _save(out, "H", rec)
    log(f"  H: {rec['wall_s']:.0f} s")


# ---- C1, C2: K on K_fo's schedule ------------------------------------------------------------------------------------------------
def _c_run(out, arm, log=print):
    """§2.3: K exactly as W4b-2c's K ran (WL + M34 'capped', wet_gain_diag, the controlled rain schedule, iterates and checkpoints),
    from t = 0 to t_b, with the chunk lengths forced to K_fo's (k_schedule), on_limit 'flag' and the arm's host tolerance factor."""
    import w4b1dd_diag as dd
    moved = dd._fresh_dir(out, arm)
    if moved:
        log(f"  {arm}: an existing directory moved aside to {moved}")
    wd = w.fresh(os.path.join(out, arm))
    zK, _ = _ledger_rows(SRC_K)
    sch = k_schedule(np.asarray(zK["times"], float))
    win = c._win("fo")
    psi, cfg, S_eff, kw = w2.v4_kw("loam", "dry", win["kind"], "L1")
    kw["feedback"] = c_feedback()
    s_ = C_ARMS[arm]
    rec = dict(prereg=PREREG, deviation=1, tag=arm, arm=arm, window="fo", correction_wall="capped", feedback=kw["feedback"], schedule=sch,
               rain_schedule=[list(x) for x in c.SCHEDULE], extra_switches=list(c.EXTRA), t_end=T_B, host_tol_factor=s_["host_tol_factor"],
               cap_min=s_["cap_min"], stop_flagged=STOP_FLAGGED)
    t0 = time.perf_counter()
    try:
        cpl, _res, _host = w.run_coupled(cfg, win["kind"], S_eff, wd, log=log, ic=("const", psi), rain_schedule=c.SCHEDULE, extra_switches=c.EXTRA,
                                         t_end=T_B, schedule=sch, host_tol_factor=s_["host_tol_factor"], archive_iterates=True, incremental=True,
                                         checkpoints=True, stop_flagged=STOP_FLAGGED, wall_cap_s=s_["cap_min"] * 60.0, water_limited=True,
                                         correction_wall="capped", wet_gain_diag=True, log_header=dict(prereg=PREREG, arm=arm, window="fo"), **kw)
        rec["infeasible"] = None
    except RuntimeError as err:
        cpl, rec["infeasible"] = None, f"stalled: {err}"
    except SystemExit as err:
        cpl, rec["infeasible"] = None, f"ParFlow aborted (pftools sys.exit {err.code})"
    rec["wall_s"] = time.perf_counter() - t0
    rec["native"] = n2.native_totals(wd)
    if cpl is not None:
        rec.update(stopped=cpl.get("stopped"), t_end_coupler=cpl["t_end_coupler"], t_end_host=cpl["t_end_host"],
                   coupled={k: v for k, v in cpl.items() if not isinstance(v, (list, dict))})
    return rec, wd


def _c_states(kdir, upto):
    """V_seg at boundaries 0..upto+1, the exchange of chunks 0..upto, the host pressure at the ends of chunks 0..upto."""
    z = fl._npz(os.path.join(kdir, "coupled.npz"))
    return dict(V=np.asarray(z["V_seg"], float)[:upto + 2], E=np.asarray(z["exchange_rate"], float)[1:upto + 2],
                press=[r.rep_state(kdir, i, z)["press"] for i in range(1, upto + 2)])


def c_read(wd, C):
    """The arm's readings (§5.3 C): the endpoints reached, the flagged and stalled chunks, the host residual, the contract's
    observables through W4b-2a's represented reader given the arm's directory (the events only when t_b is reached)."""
    z, rows = _ledger_rows(wd)
    t = np.asarray(z["times"], float)
    reached = reached_endpoints(t)
    out = dict(reached=reached, reached_t_b=bool(T_B in reached), chunks=int(t.size - 1),
               flagged=[int(k) for k in np.flatnonzero(np.asarray(z["fb_flag"], float)[1:])],
               halvings=int(np.asarray(z["fb_halvings"], float)[1:].sum()),
               resid_ss_to=_to_endpoints(t, [float(x["resid_ss"]) for x in rows]),
               schedule_equal=bool(np.abs(np.diff(t) - np.asarray(k_schedule(fl._npz(os.path.join(SRC_K, "coupled.npz"))["times"])[:t.size - 1])).max() <= 1e-9))
    if reached:
        rb = dict(represented=r.rep_budget(wd, endpoints=reached))
        rep = a.rep_baseline(C, rb, log=lambda *x: None, kdir=wd, endpoints=reached)
        out["contract"] = dict(at=rep["at"], bracket=(rep["bracket"] if out["reached_t_b"] else None),
                               quanta=(rep["quanta"] if out["reached_t_b"] else None), checks=rep["checks"])
    return out


def _stage_c(out, arm, log=print):
    _refuse(out, STAGE_JSON[arm])
    _b_passed(out)
    if arm == "C2":
        C1 = fl._load_json(out, STAGE_JSON["C1"])
        if not c2_may_run(C1):
            raise SystemExit("C1 did not reach t_b: C2 is not run (prereg §1)")
    rec, wd = _c_run(out, arm, log)
    if os.path.exists(os.path.join(wd, "coupled.npz")):
        rec.update(c_read(wd, r.rep_coefficient()))
        if arm == "C1":
            n = min(C_I1_LAST, rec["chunks"] - 2)
            rec["C_I1"] = dict(c_i1(_c_states(SRC_K, n), _c_states(wd, n)), chunks=f"0-{n}", complete=bool(n == C_I1_LAST))
            m = min(rec["chunks"], N_K)
            A_, B_ = _c_states(SRC_K, m - 1), _c_states(wd, m - 1)
            dV = np.abs(A_["V"] - B_["V"]).max(axis=1)
            dP = np.array([0.0] + [float(np.abs(x - y).max()) for x, y in zip(A_["press"], B_["press"])])
            rec["C_vs_K_fo_by_boundary"] = dict(dV_max=dV.tolist(), dpress_max=dP.tolist(),
                                                first_differing_boundary=(int(np.flatnonzero((dV > 0) | (dP[:dV.size] > 0))[0])
                                                                          if np.any((dV > 0) | (dP[:dV.size] > 0)) else None))
    else:
        rec.update(reached=[], reached_t_b=False)
    _save(out, arm, rec)
    log(f"  {arm}: {rec['wall_s']:.0f} s; reached t_b {rec.get('reached_t_b')}; flagged {rec.get('flagged')}; infeasible {rec.get('infeasible')}; "
        f"C-I1 {rec.get('C_I1', {}).get('pass_')}")


def stage_C1(out, log=print):
    _stage_c(out, "C1", log)


def stage_C2(out, log=print):
    _stage_c(out, "C2", log)


# ---- M: the meter on C1 and C2 -----------------------------------------------------------------------------------------------------
def stage_M(out, log=print):
    """§2.4: H1's construction on C1's and C2's accepted chunks to the last endpoint each reached, gated as H1 (M-I1, M-I2) against
    the arm's own archive. Not read when H-I1 or H-I2 failed (prereg §1)."""
    import concurrent.futures as cf
    _refuse(out, STAGE_JSON["M"])
    _b_passed(out)
    t0 = time.perf_counter()
    H = r._need(out, STAGE_JSON["H"], "H has not run")
    rec = dict(prereg=PREREG, deviation=1, arms={})
    if not metered_readable(H):
        rec["not_read"] = "H-I1 or H-I2 failed: M is not read (prereg §1)"
        _save(out, "M", rec)
        log("  M: not read (H-I1 / H-I2)")
        return
    cfg, g, reg = rep_geom()
    jobs = {}
    for arm in C_ARMS:
        Cj = fl._load_json(out, STAGE_JSON[arm])
        wd = os.path.join(out, arm)
        if Cj is None or not Cj.get("reached") or not os.path.exists(os.path.join(wd, "coupled.npz")):
            rec["arms"][arm] = dict(not_run="the arm did not run or reached no endpoint")
            continue
        z, rows = _ledger_rows(wd)
        n = r._ix(np.asarray(z["times"], float), max(Cj["reached"]))
        jobs[arm] = (wd, rows, n)
    with cf.ThreadPoolExecutor(max_workers=max(1, len(jobs))) as ex:
        futs = {arm: ex.submit(_replay_arm, out, f"M_{arm}", wd, rows, n, 1.0, 1.0, g, reg, True, log) for arm, (wd, rows, n) in jobs.items()}
        got = {arm: f.result() for arm, f in futs.items()}
    for arm, (recs, meters, wall) in got.items():
        _save_meters(os.path.join(out, f"M_{arm}_meter.npz"), meters)
        z, rows = _ledger_rows(jobs[arm][0])
        t = np.asarray(z["times"], float)
        per = [None if x.get("stalled") else x["resid_ss_meter"] for x in recs]
        cR = [None if x.get("stalled") else x["c_R"] for x in recs]
        rec["arms"][arm] = dict(wall_s=wall, chunks=recs, stalled=[x["k"] for x in recs if x.get("stalled")], I1=_gate_summary(recs, "I1"),
                                I2=_gate_summary(recs, "I2"), resid_ss_to=_to_endpoints(t, per), c_R_to=_to_endpoints(t, cR),
                                steps=int(sum(x.get("steps", 0) for x in recs)))
        log(f"  M {arm}: {wall:.0f} s; M-I1 {rec['arms'][arm]['I1']['pass_']}; M-I2 {rec['arms'][arm]['I2']['pass_']}")
    rec["wall_s"] = time.perf_counter() - t0
    _save(out, "M", rec)


# ---- E: the readings (prereg §4, §5.3) ---------------------------------------------------------------------------------------------
def meters_from_npz(path, n):
    """Per chunk 0..n-1: every class term and v_face summed over the chunk's steps (None for a chunk the arm did not read)."""
    if not os.path.exists(path):
        return [None] * n
    z = np.load(path)
    out = []
    for k in range(n):
        if f"c{k:04d}_cls_c_R" not in z.files:
            out.append(None)
            continue
        d = {q: z[f"c{k:04d}_cls_{q}"].sum(axis=0) for q in CLASS_TERMS}
        d["v_face"] = z[f"c{k:04d}_vface"].sum(axis=0)
        out.append(d)
    return out


def rep_books(kdir):
    """The represented run's per-chunk network and contact series (chunks, rows): the books' residual, the contact's allocation,
    the outlet and overflow per segment, the capture booked (the retained records' capture_diag_m3)."""
    X = r.rep_load(kdir)
    n = X["t"].size - 1
    B = a.books_of(X["ret"], n)
    al = contact_alloc(X["w_in"], X["w_out"], X["G"], np.asarray(X["z"]["seg_wet_frac"], float)[1:])
    cap = np.array([[float(X["ret"][k]["capture_diag_m3"][str(j)]) for j in range(NROW)] for k in range(n)])
    return dict(t=X["t"], nb=a.network_balance(X["V"], X["s"], X["a"], B)[:, :NROW], contact={q: al[q][:, :NROW] for q in ("ii_in", "ii_out", "iii_in", "iii_out")},
                share=al["share"][:, :NROW], negative_contact_components=al["negative_components"], Q=B["Q_out"][:, :NROW], O=B["O"][:, :NROW], cap=cap)


def rep_metered_at(bk, cc, i):
    """At boundary i: the metered decomposition (§3.1) and the common partition (§3.4) of a represented run from its books and its
    per-chunk meter; None when a chunk before i was not read."""
    if any(x is None for x in cc[:i]):
        return None
    cum = {q: np.sum([x[q] for x in cc[:i]], axis=0) if i else np.zeros(NROW) for q in CLASS_TERMS}
    con = {q: bk["contact"][q][:i].sum(axis=0) for q in bk["contact"]}
    nb, Q, O = bk["nb"][:i].sum(axis=0), bk["Q"][:i].sum(axis=0), bk["O"][:i].sum(axis=0)
    cap_src = bk["cap"][:i].sum(axis=0) + cum["src_R"]
    nets = dict(i=class_i_net(cum), ii=cum["ii_in"] - cum["ii_out"], iii=cum["iii_in"] - cum["iii_out"], iv=cum["iv_in"] - cum["iv_out"],
                v=cum["v_in"] - cum["v_out"])
    tm = t_rep_metered(nets, cum["c_R"], nb, cap_src)
    cp = common_rep(cum, con, Q, O)
    return dict(classes=cum, contact=con, nets=nets, T_rep_metered=tm["rows"], T_rep_metered_total=float(tm["total"]), c_R=cum["c_R"], nb=nb,
                cap_src=cap_src, Q=Q, O=O, partition=cp, run_on=float(np.sum(nets["i"] - cum["rain"])))


def _obs_rep(at, mt):
    """The observables of §4.1 on a represented run at one endpoint: the reader's inventories (W4b-2a), the metered classes."""
    o = dict(P=np.asarray(at["P"], float), V_F=np.asarray(at["V"], float), depth_mm=np.asarray(at["depth_mm"], float), A_net=np.asarray(at["A"], float))
    if mt is not None:
        cp = mt["partition"]["rows"]
        o.update(i_net=cp["i"]["net"], ii_in=cp["ii"]["gross_in"], ii_out=cp["ii"]["gross_out"], ii_net=cp["ii"]["net"],
                 iii_in=cp["iii"]["gross_in"], iii_out=cp["iii"]["gross_out"], iii_net=cp["iii"]["net"], iv_in=cp["iv"]["gross_in"],
                 iv_out=cp["iv"]["gross_out"], iv_net=cp["iv"]["net"], T_c=np.asarray(mt["partition"]["T_c_rows"]), X_c=np.asarray(mt["partition"]["X_c_rows"]))
    return o


def _obs_res(at, cl):
    o = dict(P=np.asarray(at["W"], float), V_F=np.asarray(at["F_reg"], float), depth_mm=np.asarray(at["d_reg_mm"], float), A_net=np.asarray(at["a"], float))
    if cl is not None:
        cp = cl["partition"]["rows"]
        o.update(i_net=np.asarray(cp["i"]["net"]), ii_in=np.asarray(cp["ii"]["gross_in"]), ii_out=np.asarray(cp["ii"]["gross_out"]),
                 ii_net=np.asarray(cp["ii"]["net"]), iii_in=np.asarray(cp["iii"]["gross_in"]), iii_out=np.asarray(cp["iii"]["gross_out"]),
                 iii_net=np.asarray(cp["iii"]["net"]), iv_in=np.asarray(cp["iv"]["gross_in"]), iv_out=np.asarray(cp["iv"]["gross_out"]),
                 iv_net=np.asarray(cp["iv"]["net"]), T_c=np.asarray(cl["partition"]["T_c_rows"]), X_c=np.asarray(cl["partition"]["X_c_rows"]))
    return o


# §4.1: the observables -- (id, level, tau kind, closure kind (res: 'fill'; rep: 'c_R' | 'nb'), comparable)
OBS = ([(q, "total", "total", "c_R", True) for q in ("P",)] + [("V_F", "total", "total", "nb", True), ("depth_mm", "mean", "depth", "nb", True),
        ("A_net", "total", "total", "nb", False)] +
       [(q, "total", "total", "c_R", True) for q in ("i_net", "ii_in", "ii_out", "ii_net", "iii_in", "iii_out", "iii_net", "iv_in", "iv_out",
                                                     "iv_net", "T_c", "X_c")] +
       [(q, "row", "row", "c_R", True) for q in ("P",)] + [("V_F", "row", "row", "nb", True), ("depth_mm", "row", "depth", "nb", True),
                                                           ("A_net", "row", "row", "nb", False)] +
       [(q, "row", "row", "c_R", True) for q in ("i_net", "ii_in", "ii_out", "ii_net", "iii_in", "iii_out", "iii_net")])


def _val(o, q, level, j=None):
    if q not in o:
        return None
    x = np.asarray(o[q], float)
    if level == "total":
        return float(x.sum())
    if level == "mean":
        return float(x.mean())
    return float(x[j])


def _to_mm(vol, n, rows):
    return abs(float(vol)) / (n * r.SEG_W * r.SEG_L * rows) * 1e3


def qualification(e, o3, o4, ok, oc1, oc2, clo):
    """§4.2 at one endpoint over OBS: the resolved error |R4 - R3| with R4's fill closure, the represented |C2 - C1| and |C1 - K_fo|
    with K_fo's (H1) and C2's (M) closures, tau from R4's value, the categories; A_net's error test with the matched-transfer tau
    (§10 deviation 1 (c)) while its comparison stays 'not comparable'."""
    items = []
    for q, level, kind, ck, comparable in OBS:
        rows = range(NROW) if level == "row" else [None]
        for j in rows:
            v3, v4 = _val(o3, q, level, j), _val(o4, q, level, j) if o4 is not None else None
            vk, v1, v2 = _val(ok, q, level, j), (_val(oc1, q, level, j) if oc1 is not None else None), (_val(oc2, q, level, j) if oc2 is not None else None)
            t_ = tau(kind, v4) if v4 is not None else None
            if kind == "depth":
                cr = None if clo["res"] is None else _to_mm(clo["res"]["fill"][j] if j is not None else clo["res"]["fill_total"], r.N_F, 1 if j is not None else NROW)
                cx1 = None if clo["x1"] is None else _to_mm(clo["x1"]["nb"][j] if j is not None else clo["x1"]["nb_total"], clo["n_f"], 1 if j is not None else NROW)
                cx2 = None if clo["x001"] is None else _to_mm(clo["x001"]["nb"][j] if j is not None else clo["x001"]["nb_total"], clo["n_f"], 1 if j is not None else NROW)
            else:
                pick = lambda d, nm: None if d is None else abs(float(d[nm][j] if j is not None else d[nm + "_total"]))
                cr = pick(clo["res"], "fill")
                cx1, cx2 = pick(clo["x1"], ck), pick(clo["x001"], ck)
            e_res = None if (v3 is None or v4 is None) else abs(v4 - v3)
            d_tol = None if (v1 is None or v2 is None) else abs(v2 - v1)
            d_sch = None if (v1 is None or vk is None) else abs(v1 - vk)
            res_cat = category(dict(step=e_res, closure=cr), t_)
            rep_cat = rep_outcome(d_tol, d_sch, cx1, cx2, t_) if t_ is not None else "not read"
            it = dict(id=q, e=str(e), row=j, level=level, R3=v3, R4=v4, K_fo=vk, C1=v1, C2=v2, tau=t_, e_res=e_res, closure_res=cr, d_tol=d_tol,
                      d_sched=d_sch, closure_x1=cx1, closure_x001=cx2, res=res_cat, rep=rep_cat, comparable=comparable)
            it["comparison"] = "not comparable" if not comparable else "comparable"
            items.append(it)
    return items


def event_items(br3, br4, brk, brc1, brc2):
    """§4.2 for the events (E1, E2 x onset, depletion per row; the first and median rows of the onsets): errors in time, no closure."""
    items = []
    get = lambda br, ev, kind, j: None if br is None else br[ev][kind][j]
    for ev in ("E1", "E2"):
        for kind in ("onset", "depletion"):
            for j in range(NROW):
                v3, v4, vk, v1, v2 = (get(b, ev, kind, j) for b in (br3, br4, brk, brc1, brc2))
                items.append(_ev_item(f"{ev}_{kind}", j, kind, v3, v4, vk, v1, v2, br4 is not None, brc1 is not None, brc2 is not None))
        for pos, nm in ((0, "first"), (1, "median")):
            on = lambda br: None if br is None else r.trench_onsets(br[ev]["onset"][:NROW])[pos]
            items.append(_ev_item(f"{ev}_onset_{nm}", None, "onset", on(br3), on(br4), on(brk), on(brc1), on(brc2), br4 is not None,
                                  brc1 is not None, brc2 is not None))
    return items


def _ev_item(q, j, kind, v3, v4, vk, v1, v2, has4, has1, has2):
    t_ = tau(kind, t=v4) if v4 is not None else None
    e_res = event_error(v4, v3) if has4 else None
    d_tol = event_error(v2, v1) if (has1 and has2) else None
    d_sch = event_error(v1, vk) if has1 else None
    if v4 is None:
        res_cat = rep_cat = "no resolved event" if has4 else "not read"
    else:
        res_cat = category(dict(step=e_res), t_, event=True)
        rep_cat = rep_outcome(d_tol, d_sch, 0.0, 0.0 if has2 else None, t_)
    return dict(id=q, e=None, row=j, R3=v3, R4=v4, K_fo=vk, C1=v1, C2=v2, tau=t_, e_res=e_res, d_tol=d_tol, d_sched=d_sch, res=res_cat, rep=rep_cat,
                comparable=True, comparison="comparable")


def baseline_reading(items):
    """§4.3: on every observable comparable and qualified on both sides -- K_fo against R4 (C2 where the represented side is qualified
    at x 0.01 only): within or outside tau. Reported, not gated."""
    out = []
    for it in items:
        if not it["comparable"] or it["res"] != "qualified" or it["rep"] not in ("qualified at x 1", "qualified at x 0.01 only"):
            continue
        rep = it["K_fo"] if it["rep"] == "qualified at x 1" else it["C2"]
        side = "K_fo" if it["rep"] == "qualified at x 1" else "C2"
        if rep is None or it["R4"] is None:
            continue
        d = event_error(rep, it["R4"]) if it["e"] is None else abs(rep - it["R4"])
        out.append(dict(id=it["id"], e=it["e"], row=it["row"], rep_side=side, rep=rep, R4=it["R4"], diff=d, tau=it["tau"],
                        reading="within tau" if d <= it["tau"] else "outside tau"))
    return out


def _closures(at_res, mt, at_rep):
    if at_res is None:
        res = None
    else:
        res = dict(fill=np.asarray(at_res["closure"], float), fill_total=float(at_res["cvs"]["fill_system"]["resid"]))
    rep = None
    if mt is not None and at_rep is not None:
        rep = dict(c_R=np.asarray(mt["c_R"], float), c_R_total=float(np.sum(mt["c_R"])), nb=np.asarray(at_rep["net_resid_rows"], float),
                   nb_total=float(at_rep["cvs"]["fill_system"]["resid"]))
    return res, rep


def stage_E(out, log=print):
    """The readings of §5.3 from the stages' archives: no native run."""
    _refuse(out, STAGE_JSON["E"])
    t0 = time.perf_counter()
    R = r._need(out, STAGE_JSON["R"], "R has not run")
    H = r._need(out, STAGE_JSON["H"], "H has not run")
    C1, C2, M = (fl._load_json(out, STAGE_JSON[k]) for k in ("C1", "C2", "M"))
    A = r._need(SRC_A, "W4b2a_A", "W4b-2a's archive")
    C = r.rep_coefficient()
    metered = metered_readable(H)
    res_ok = resolved_read(R)
    runs = dict(K_fo=dict(kdir=SRC_K, at=A["represented"]["at"], bracket=A["represented"]["bracket"], meter=os.path.join(out, "H1_meter.npz")))
    for arm, Cj in (("C1", C1), ("C2", C2)):
        if Cj is not None and Cj.get("contract"):
            runs[arm] = dict(kdir=os.path.join(out, arm), at=Cj["contract"]["at"], bracket=Cj["contract"]["bracket"],
                             meter=os.path.join(out, f"M_{arm}_meter.npz") if (M or {}).get("arms", {}).get(arm, {}).get("chunks") else None)
    dec = {}
    for nm, rr in runs.items():
        bk = rep_books(rr["kdir"])
        n = int(min(N_K, bk["t"].size - 1))
        cc = meters_from_npz(rr["meter"], n) if (metered and rr["meter"]) else [None] * n
        per = {}
        for e in ENDPOINTS:
            if str(e) not in rr["at"]:
                continue
            i = r._ix(bk["t"], e)
            mt = rep_metered_at(bk, cc, i)
            if mt is None:
                per[str(e)] = None
                continue
            at = rr["at"][str(e)]
            T_rep = np.asarray(at["T"], float)
            P_sum = float(np.sum(at["P"]))
            per[str(e)] = dict(metered=mt, T_rep=T_rep, identity_resid_rows=T_rep - mt["T_rep_metered"],
                               identity_resid_max=float(np.abs(T_rep - mt["T_rep_metered"]).max()),
                               partition_resid=P_sum - (mt["partition"]["net"] + float(np.sum(mt["c_R"])) + float(np.sum(mt["nb"])) + float(np.sum(mt["cap_src"]))),
                               L_rep=float(np.sum(at["L"])), domain_resid=at["cvs"]["domain"]["resid"])
        dec[nm] = dict(by_endpoint=per, share_max=float(bk["share"].max()), negative_contact_components=bk["negative_contact_components"],
                       O_total=float(bk["O"].sum()))
    qual, ev = [], []
    R4 = R.get("R4") if res_ok else None
    A3 = A["resolved"]["R3"]
    cl3 = R["classes"].get("R3", {}).get("right")
    cl4 = R["classes"].get("R4", {}).get("right") if res_ok else None
    for e in ENDPOINTS:
        se = str(e)
        o3 = _obs_res(A3["at"][se], cl3[se] if cl3 else None)
        o4 = _obs_res(R4["at"][se], cl4[se] if cl4 else None) if R4 else None
        mk = (dec.get("K_fo", {}).get("by_endpoint", {}) or {}).get(se)
        ok = _obs_rep(runs["K_fo"]["at"][se], mk["metered"] if mk else None)
        oc = {}
        for arm in ("C1", "C2"):
            m_ = (dec.get(arm, {}).get("by_endpoint", {}) or {}).get(se)
            oc[arm] = _obs_rep(runs[arm]["at"][se], m_["metered"] if m_ else None) if (arm in runs and se in runs[arm]["at"]) else None
        res_clo, x1 = _closures(R4["at"][se] if R4 else None, mk["metered"] if mk else None, runs["K_fo"]["at"][se])
        m2 = (dec.get("C2", {}).get("by_endpoint", {}) or {}).get(se)
        _, x2 = _closures(None, m2["metered"] if m2 else None, runs["C2"]["at"][se] if ("C2" in runs and se in runs["C2"]["at"]) else None)
        qual += qualification(e, o3, o4, ok, oc["C1"], oc["C2"], dict(res=res_clo, x1=x1, x001=x2, n_f=C["n_f"]))
    br4 = R4["bracket"]["reg"] if R4 else None
    brc = {arm: (runs[arm]["bracket"] if arm in runs else None) for arm in ("C1", "C2")}
    ev = event_items(A3["bracket"]["reg"], br4, runs["K_fo"]["bracket"], brc["C1"], brc["C2"])
    items = qual + ev
    cats = lambda side: dict(Counter(it[side] for it in items))
    common = {}
    for key in ("R1", "R2", "R3", "R4"):
        if key in R["classes"]:
            common[key] = {rule: {se: dict(partition=v["partition"], closure_rows=v["closure_rows"], y0=v["y0"], balance_resid_max=v["balance_resid_max"])
                                  for se, v in R["classes"][key][rule].items()} for rule in ("right", "trap")}
    for nm, d in dec.items():
        common[nm] = {se: (None if v is None else v["metered"]["partition"]) for se, v in d["by_endpoint"].items()}
    rec = dict(prereg=PREREG, deviation=1, metered=metered, resolved_read=res_ok, items=items, categories=dict(res=cats("res"), rep=cats("rep")),
               decomposition=dec, common_partition=common, baseline=baseline_reading(items), wall_s=time.perf_counter() - t0)
    _save(out, "E", rec)
    log(f"  E: {len(items)} items; res {rec['categories']['res']}; rep {rec['categories']['rep']}; {rec['wall_s']:.0f} s")


# ---- summary: the predictions (prereg §6) -------------------------------------------------------------------------------------
P_FROM = 0.166656                                                  # P3, P13: every endpoint from 0.167 d
P7_MAX, P8_MAX, P9_MAX, P12_MIN = 3.2 * LITRE, 4.0 * LITRE, 0.5 * LITRE, -3.2 * LITRE
P14_FRAC, P16_MIN = 0.75, dict(R=10, H=15, C1=30, C2=90, ME=20)


def score_predictions(B, R, H, C1, C2, M, E):
    """§6, as registered (a prediction whose inputs did not run is 'not scorable')."""
    P = {}
    P["P1"] = bool(B and B.get("all_pass"))
    P["P2"] = bool(R and resolved_read(R))
    it = (E or {}).get("items", [])
    later = [str(e) for e in ENDPOINTS if e >= P_FROM - 1e-9]

    def all_cat(ids, side, ok_vals):
        sel = [x for x in it if x["id"] in ids and x["e"] in later and x["level"] in ("total", "mean")]
        return (bool(sel) and all(x[side] in ok_vals for x in sel)) if sel else None
    P["P3"] = all_cat({"P", "V_F", "depth_mm", "A_net"}, "res", ("qualified",)) if E and E.get("resolved_read") else None
    ons = [x for x in it if x["id"] == "E1_onset" and x["row"] is not None]
    fdt = None
    if R and R.get("R4"):
        A = fl._load_json(SRC_A, "W4b2a_A")
        fdt = A["resolved"]["R3"]["frame_dt"] if A else None
    P["P4"] = (sum(1 for x in ons if x["e_res"] is not None and x["e_res"] <= 2 * fdt + 1e-12) >= 17) if (ons and fdt) else None
    h1 = (H or {}).get("H1", {})
    P["P5"] = bool(h1.get("I1", {}).get("pass_") and h1.get("I1", {}).get("exact_all")) if H else None
    P["P6"] = bool(h1.get("I2", {}).get("pass_")) if H else None
    h2 = (H or {}).get("arms", {}).get("H2", {}).get("resid_ss_to", {}).get(str(T_A))
    P["P7"] = (abs(float(h2)) <= P7_MAX) if h2 is not None else None
    cR = (H or {}).get("arms", {}).get("H1", {}).get("c_R_to", {}).get(str(T_A))
    P["P8"] = (abs(float(cR)) <= P8_MAX) if cR is not None else None
    d32 = (H or {}).get("end_state_differences", {}).get("H3-H2")
    P["P9"] = (d32["R_abs_sum_to_t_b"] <= P9_MAX and not d32["not_read"]) if d32 else None
    P["P10"] = bool(C1["C_I1"]["exact"] and C1["C_I1"]["complete"]) if (C1 and C1.get("C_I1")) else None
    P["P11"] = bool(C2["reached_t_b"] and C2.get("stopped") is None and len(C2["flagged"]) <= 2) if (C2 and "flagged" in C2) else (False if C2 else None)
    c2r = (C2 or {}).get("resid_ss_to", {}).get(str(T_A))
    P["P12"] = (float(c2r) >= P12_MIN) if c2r is not None else None
    P["P13"] = all_cat({"P", "V_F", "A_net"}, "rep", ("qualified at x 1",)) if E else None
    dk = ((E or {}).get("decomposition", {}).get("K_fo", {}).get("by_endpoint", {}) or {})
    ta = dk.get(str(T_A))
    P["P14"] = (ta["metered"]["run_on"] >= P14_FRAC * ta["L_rep"]) if ta else None
    p15 = []
    for e in (ENDPOINTS[0], ENDPOINTS[1]):
        x = dk.get(str(e))
        p15.append(None if x is None else float(np.sum(x["metered"]["nets"]["ii"])) < 0.0)
    P["P15"] = (all(p15)) if all(v is not None for v in p15) else None
    walls = dict(R=(R or {}).get("run", {}).get("wall_s"), H=(H or {}).get("wall_s"), C1=(C1 or {}).get("wall_s"), C2=(C2 or {}).get("wall_s"),
                 ME=((M or {}).get("wall_s") or 0.0) + ((E or {}).get("wall_s") or 0.0) if (M or E) else None)
    P["P16"] = all(v is not None and v <= P16_MIN[k] * 60 for k, v in walls.items()) if all(v is not None for v in walls.values()) else None
    return P, walls


def stage_summary(out, log=print):
    _refuse(out, STAGE_JSON["summary"])
    B, R, H, C1, C2, M, E = (fl._load_json(out, STAGE_JSON[k]) for k in ("B", "R", "H", "C1", "C2", "M", "E"))
    P, walls = score_predictions(B, R, H, C1, C2, M, E)
    rec = dict(prereg=PREREG, deviation=1, predictions=P, walls_s=walls,
               hits=sorted(k for k, v in P.items() if v is True), misses=sorted(k for k, v in P.items() if v is False),
               not_scorable=sorted(k for k, v in P.items() if v is None))
    _save(out, "summary", rec)
    log(f"  summary: hits {rec['hits']}; misses {rec['misses']}; not scorable {rec['not_scorable']}")


def stage_review(out, log=print):
    """Record §10 (Codex's review, 2026-10-15): the archive-only supplement. Reads the stage JSONs, W4b-2a's archive, K_fo's and
    C1's / C2's iterate archives; no native run; no stage JSON is rewritten. The registered categories, baseline and predictions
    reproduce; then the stalled interface attempts and their wet-branch transitions (§1), the 'x 0.01 only' items' prospective status
    (§2), the event states with censoring (§3), the forced schedule's halved chunks (§4), the path differences and the represented
    side's metered / allocated split (§5)."""
    _refuse(out, STAGE_JSON["review"])
    t0 = time.perf_counter()
    J = {k: r._need(out, STAGE_JSON[k], f"{k} has not run") for k in ("B", "R", "H", "C1", "C2", "M", "E", "summary")}
    A = r._need(SRC_A, "W4b2a_A", "W4b-2a's archive")
    E, items = J["E"], J["E"]["items"]
    rt = lambda x: json.loads(json.dumps(r._js(x)))
    # the registered readings reproduce
    cats = dict(res=dict(Counter(it["res"] for it in items)), rep=dict(Counter(it["rep"] for it in items)))
    P, _ = score_predictions(*(J[k] for k in ("B", "R", "H", "C1", "C2", "M", "E")))
    registered = dict(categories=cats, categories_equal=bool(cats == E["categories"]), baseline_equal=bool(rt(baseline_reading(items)) == E["baseline"]),
                      baseline_counts=dict(Counter(b["reading"] for b in E["baseline"])), predictions_equal=bool(P == J["summary"]["predictions"]))
    log(f"  registered: categories {registered['categories_equal']}, baseline {registered['baseline_equal']} {registered['baseline_counts']}, "
        f"predictions {registered['predictions_equal']}")
    # §1: the stalled attempts and the wet-branch transitions
    its = dict(K_fo=os.path.join(SRC_K, "iterates.json"), C1=os.path.join(out, "C1", "iterates.json"), C2=os.path.join(out, "C2", "iterates.json"))
    s1 = {}
    for nm, p in its.items():
        d = json.load(open(p))
        recs = d["records"]
        st = stalled_attempts(recs, d["feedback"]["max_iter"])
        for x in st:
            x["within_t_b"] = bool(x["k"] < N_K)
            x["series"] = attempt_series(recs, x["k"], x["attempt"], x["seg"])
            x["transitions"] = branch_transitions(x["series"])
            x["correction_on_seg"] = bool(any(y["correction_seg"] for y in x["series"]))
        sw = Counter()
        att = {}
        for x in recs:
            att.setdefault((x["k"], x["attempt"]), []).append(x)
        for (k, at), rs in att.items():
            rs = sorted(rs, key=lambda x: x["it"])
            for a_, b_ in zip(rs, rs[1:]):
                sw[k] += sum(1 for j in range(NROW) if (a_["u_sum"][j] <= 0.0) != (b_["u_sum"][j] <= 0.0))
        ret = [x for x in recs if x["retained"]]
        wets = [float(w_) for x in ret for w_ in x["wet_frac"][:NROW]]
        s1[nm] = dict(max_iter=d["feedback"]["max_iter"], stalled=st, switches_by_chunk={str(k): v for k, v in sorted(sw.items()) if v},
                      retained_wet_between_6_7_and_1=int(sum(1 for w_ in wets if 6.0 / 7.0 + 1e-12 < w_ < 1.0)),
                      retained_wet_eq_1=int(sum(1 for w_ in wets if w_ == 1.0)), retained_pairs=len(wets))
        log(f"  §1 {nm}: stalled {[(x['k'], x['attempt'], x['limiting'], x['switches_after_it2']) for x in st]}; switching chunks "
            f"{sorted(int(k) for k in s1[nm]['switches_by_chunk'])}; retained wet in (6/7, 1): {s1[nm]['retained_wet_between_6_7_and_1']}")
    bk = rep_books(SRC_K)
    sh = np.asarray(bk["share"], float)
    on = np.isclose(sh, 1.0 / 7.0)
    alloc = {}
    for e in ENDPOINTS:
        i = r._ix(bk["t"], e)
        ii_out = bk["contact"]["ii_out"][:i]
        alloc[str(e)] = dict(ii_out=float(ii_out.sum()), ii_out_on_override=float(ii_out[on[:i]].sum()), ii_in=float(bk["contact"]["ii_in"][:i].sum()))
    s1["K_fo_allocation"] = dict(share_values=sorted({round(float(v), 12) for v in sh.ravel()}), override_pairs=int(on.sum()), by_endpoint=alloc)
    # §2: the 'x 0.01 only' items
    x001 = [it for it in items if it["rep"] == "qualified at x 0.01 only"]
    comp = Counter(f"{it['id']} | {it['level']} | {it['e']}" for it in x001)
    s2 = dict(n=len(x001), composition=dict(comp), status=dict(Counter(rep_status(it["rep"]) for it in x001)),
              A_net_rows=sorted(it["row"] for it in x001 if it["id"] == "A_net"),
              ratio_tol_max=max(it["d_tol"] / it["tau"] for it in x001), counterexample=rep_outcome(100.0, 0.0, 0.0, 0.0, 0.003),
              counterexample_status=rep_status(rep_outcome(100.0, 0.0, 0.0, 0.0, 0.003)))
    log(f"  §2: {s2['n']} 'x 0.01 only' -> {s2['status']}; counterexample {s2['counterexample']!r}")
    # §3: the event states with censoring
    labels = dict(R4=J["R"]["R4"]["bracket"]["reg"], K_fo=A["represented"]["bracket"], C1=J["C1"]["contract"]["bracket"], C2=J["C2"]["contract"]["bracket"])
    tab = event_state_table(items, labels)
    cen = [x for x in tab if x["reading"]["kind"] == "rep right-censored"]
    beyond = [x for x in cen if x["reading"]["reading"] == "outside tau (lower bound)"]
    s3 = dict(table=tab, kinds=dict(Counter(x["reading"]["kind"] for x in tab)), readings=dict(Counter(x["reading"]["reading"] for x in tab)),
              rep_censored=len(cen), rep_censored_in_baseline=sum(1 for x in cen if x["registered_baseline"] is not None),
              beyond=len(beyond), unresolved=len(cen) - len(beyond), min_excess=(min(x["reading"]["bound"] - x["tau"] for x in beyond) if beyond else None),
              beyond_rows={q: sorted(x["row"] for x in beyond if x["id"] == q) for q in ("E1_depletion", "E2_depletion")},
              unresolved_rows={q: sorted(x["row"] for x in cen if x not in beyond and x["id"] == q) for q in ("E1_depletion", "E2_depletion")},
              joint=[(x["id"], x["row"]) for x in tab if x["reading"]["kind"] == "jointly censored"],
              status=dict(Counter(x["rep_status"] for x in tab)))
    log(f"  §3: {s3['kinds']}; rep censored {s3['rep_censored']} ({s3['rep_censored_in_baseline']} in the baseline), beyond {s3['beyond']}, "
        f"unresolved {s3['unresolved']}, min excess {s3['min_excess']}; joint {s3['joint']}")
    # §4: the forced schedule
    sch = np.asarray(J["C1"]["schedule"], float)
    s4 = dict(schedule_equal=J["C1"]["schedule_equal"], C1_halvings=J["C1"]["halvings"], halved_chunks=[int(k) for k in np.flatnonzero(np.isclose(sch, 0.001736))],
              lengths=sorted({float(x) for x in sch}))
    # §5: the path differences; the represented side's metered host faces and allocated contact
    cp = E["common_partition"]
    s5 = {}
    for nm in ("K_fo", "C2"):
        s5[nm] = {}
        for e in ENDPOINTS:
            se = str(e)
            rp, rs = cp[nm].get(se), cp["R4"]["right"].get(se)
            if rp is None or rs is None:
                continue
            m = E["decomposition"][nm]["by_endpoint"][se]["metered"]
            split = {q: dict(host=float(np.sum(m["classes"][q])), contact=float(np.sum(m["contact"][q]))) for q in ("ii_in", "ii_out", "iii_in", "iii_out")}
            s5[nm][se] = dict(diff=path_differences(rp, rs["partition"]), rep_split=split)
    ta = s5["K_fo"][str(T_A)]["diff"]
    log(f"  §5 t_a: land {ta['land'] / LITRE:+.2f}, subsurface in {ta['subsurface_in'] / LITRE:+.2f}, T_c {ta['T_c'] / LITRE:+.2f}; "
        f"out ii {ta['ii_out'] / LITRE:+.2f} iii {ta['iii_out'] / LITRE:+.2f} iv {ta['iv_out'] / LITRE:+.2f}, X_c {ta['X_c'] / LITRE:+.2f}")
    rec = dict(prereg=PREREG, review="validation/sanity/W4b-2q_critical_review__2026-10-15.md", reads=sorted(list(its.values()) + [SRC_A]),
               registered=registered, s1=s1, s2=s2, s3=s3, s4=s4, s5=s5, wall_s=time.perf_counter() - t0)
    _save(out, "review", rec)
    log(f"  review: {rec['wall_s']:.1f} s")


STAGES = {"B": stage_B, "R": stage_R, "H": stage_H, "C1": stage_C1, "C2": stage_C2, "M": stage_M, "E": stage_E, "summary": stage_summary, "review": stage_review}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stage", required=True, choices=sorted(STAGES))
    ap.add_argument("--out", default=OUT)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    STAGES[args.stage](args.out, log=lambda *x: print(*x, flush=True))


if __name__ == "__main__":
    main()
