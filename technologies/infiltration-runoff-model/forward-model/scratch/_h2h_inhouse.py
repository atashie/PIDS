"""HEAD-TO-HEAD (delta-accuracy): in-house INSTANT-SATURATION feature vs ParFlow RESOLVED feature.

Aligned to ParFlow `parflow/cases/feature_probe_tiltedv.py`: convergent tilted-V 3x4x1 m, clay, SHARP V
(SX=0.05 to the channel at x=1.5, SY=0.02 down-valley), storm rate=0.5 m/day x 0.30 d + 0.20 d recession,
one 0.15 m vertical tunnel on the convergence line, HYDROSTATIC water-table IC at z=0.35 m.

Reports the feature-vs-baseline DELTA in routed/R (baseline + feature on the SAME warped mesh + IDENTICAL
fixed dt). The DELTA is the head-to-head metric vs ParFlow's delta -- absolutes are NOT comparable across the
operator-split gap. Imports ONLY the geometry-agnostic `IntakeHeadFeature` class (its module-level 8x10
geometry is unused here).

  python -u scratch/_h2h_inhouse.py [NXY] [p] [mode]      # mode: both|baseline|feature (default both)
"""
import sys
import time

import numpy as np
from mpi4py import MPI
from dolfinx import mesh as dmesh

from pids_forward.physics.constitutive import VanGenuchten
from pids_forward.physics.sequential_coupling import SequentialCoupledProblem

sys.path.insert(0, "scratch")
from _intake_head_feature import IntakeHeadFeature  # noqa: E402  (geometry-agnostic class only)

COMM = MPI.COMM_WORLD

# --- spec ALIGNED to ParFlow feature_probe_tiltedv.py ---------------------------------------------
LX, LY, LZ = 3.0, 4.0, 1.0          # ParFlow L (cross-slope x), W (down-valley y), H (depth z)
XC = LX / 2.0                       # channel / convergence line = 1.5
YC = LY / 2.0                       # feature down-valley position = 2.0
SX, SY = 0.05, 0.02                 # cross-slope to channel; down-valley to y=LY outlet
HW = 0.075                          # 0.15 m feature half-width
Z_WT = 0.35                         # hydrostatic water-table IC elevation [m] (match ParFlow)
CLAY = VanGenuchten(theta_r=0.098, theta_s=0.459, alpha=1.50, n=1.25, Ks=0.148)
RAIN, DUR, TEND = 0.5, 0.30, 0.50   # ParFlow storm (rate m/day, storm_dur day, t_end day)
POROSITY = 0.4


def make_mesh(nxy, nz, p):
    """Box warped in x,y toward the feature (XC,YC) -> local refinement across the 0.15 m tunnel."""
    msh = dmesh.create_box(COMM, [[0., 0., 0.], [LX, LY, LZ]], [nxy, nxy, nz],
                           cell_type=dmesh.CellType.tetrahedron)
    g = msh.geometry.x
    for ax, c, Lax in [(0, XC, LX), (1, YC, LY)]:
        u = g[:, ax].copy()
        denom = np.where(u <= c, c, Lax - c)
        s = (u - c) / denom
        g[:, ax] = c + denom * np.sign(s) * np.abs(s) ** p
    return msh


def _zb(x):
    """SHARP convergent V (no flat channel) -> matches ParFlow's left/right +/-SX planes to the channel."""
    return SY * (LY - x[1]) + SX * np.abs(x[0] - XC)


def _outlet(x):
    return np.isclose(x[1], LY)


def build(mode, nxy, nz, p):
    msh = make_mesh(nxy, nz, p)
    cls = IntakeHeadFeature if mode == "feature" else SequentialCoupledProblem
    prob = cls(msh, CLAY, n_man=0.05, route_substeps=4)
    prob.set_initial_condition(lambda x: Z_WT - x[2])       # hydrostatic WT at z=0.35 (match ParFlow)
    prob.set_topography(_zb)
    prob.add_rain(0.0)
    prob.add_outflow_bc(_outlet, slope=SY)
    if mode == "feature":
        prob._ensure_built()
        vcap = POROSITY * (2.0 * HW) * (2.0 * HW) * (0.90 * LZ)     # porosity * feature volume
        prob.add_head_feature(
            footprint=lambda q: (np.abs(q[0] - XC) < HW + 0.05) & (np.abs(q[1] - YC) < HW + 0.05),
            column=lambda q: ((np.abs(q[0] - XC) <= HW + 1e-9) & (np.abs(q[1] - YC) <= HW + 1e-9)
                              & (q[2] > 0.05) & (q[2] < 0.95 * LZ)),
            vcap=vcap)
    return prob, msh


def run(mode, sched, nxy, nz, p, label):
    prob, msh = build(mode, nxy, nz, p)
    prob._ensure_built()
    R = RAIN * prob._top_area * DUR
    rain_c = prob._rain_c
    t, collapse = 0.0, False
    t0 = time.perf_counter()
    for h in sched:
        rain_c.value = RAIN if t < DUR - 1e-12 else 0.0
        conv, it = prob.step(h)
        if not conv:                                    # fixed schedule: sub-divide a hard step
            ok = False
            for _ in range(6):
                conv2, _ = prob.step(h / 6)
                if not conv2:
                    ok = False
                    break
                t += h / 6
                ok = True
            if not ok:
                collapse = True
                break
            continue
        t += h
    routed = prob.cum_outflow / R
    intake = getattr(prob, "cum_intake", 0.0) / R
    ndof = msh.geometry.x.shape[0]
    print(f"  {label:16s}: routed/R={routed:.4f} intake/R={intake:+.4f} |bal|/R={abs(prob.balance())/R:.4f} "
          f"ndof={ndof} {'COLLAPSE' if collapse else 'ok'} [{time.perf_counter()-t0:.0f}s]", flush=True)
    return routed, collapse


if __name__ == "__main__":
    nxy = int(sys.argv[1]) if len(sys.argv) > 1 else 24
    p = float(sys.argv[2]) if len(sys.argv) > 2 else 2.0
    mode = sys.argv[3] if len(sys.argv) > 3 else "both"
    sched = [DUR / 40] * 40 + [(TEND - DUR) / 40] * 40      # IDENTICAL fixed dt for baseline + feature
    print(f"H2H IN-HOUSE -- convergent-V 3x4x1 clay, ParFlow-aligned (storm 0.5/0.3d, WT IC 0.35), "
          f"NXY={nxy} p={p} mode={mode}", flush=True)
    rb = rf = None
    if mode in ("both", "baseline"):
        rb, _ = run("baseline", sched, nxy, 8, p, "baseline")
    if mode in ("both", "feature"):
        rf, _ = run("feature", sched, nxy, 8, p, "feature")
    if rb is not None and rf is not None:
        print(f"  -> DELTA(feature-baseline) routed/R = {rf - rb:+.4f}  "
              f"({'REDUCES' if rf < rb - 1e-3 else 'no change / INCREASES'})", flush=True)
