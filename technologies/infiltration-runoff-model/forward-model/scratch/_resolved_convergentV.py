"""Resolved feature in the CONVERGENT-V coupling (Arik 2026-06-29 PM5): does a LOCALLY-REFINED resolved
tunnel survive the operator-split overland coupling that dt-COLLAPSED the material-zone at 0.15 m? Three
modes on the SAME locally-refined convergent-V mesh (x,y warped toward the feature at (XC,YC) -> ~4 cells
across the 0.15 m tunnel; coarse far-field), clay (the stiff case), large storm, closed:
  baseline  = no feature;
  pinned    = the tunnel as a near-saturated HEAD boundary (Dirichlet psi=PIN on the 0.15 m column) -- the
              ladder-validated stable representation (feature interior leaves the solve). NON-CONSERVATIVE
              (a Dirichlet source); |bal| reports the net injection (the intake the head model must later
              supply), so the partition is qualitative until the head is physically driven.
  material  = the tunnel as a high-K COARSE_SAND material column OPEN TO THE SURFACE (conservative intake;
              what dt-collapsed before at 1-2 cells across) -- tests whether LOCAL REFINEMENT alone rescues
              it (then the partition is trustworthy + conservative).
Primary question: STABILITY (collapse?). Secondary: runoff vs baseline + soil wetting.

  python -u scratch/_resolved_convergentV.py <baseline|pinned|material> [NXY] [p]
"""
import sys
import time

import numpy as np
import ufl
from mpi4py import MPI
from petsc4py import PETSc
from dolfinx import fem, mesh as dmesh

sys.path.insert(0, "scratch")
from seq_feature_matrix import (SOILS, STORMS, RECESS, XC, LY, LZ, LX, W, SX, SY, PSI_FC,  # noqa: E402
                                COARSE_SAND_KS, _zb, _outlet)
from pids_forward.physics.constitutive import VanGenuchten  # noqa: E402
from pids_forward.physics.sequential_coupling import SequentialCoupledProblem  # noqa: E402

COMM = MPI.COMM_WORLD
YC = LY / 2.0
HW = 0.075                          # 0.15 m tunnel half-width
PIN = 0.02                          # near-saturated pinned head [m]
SOIL = "clay"
STORM = "large"
DT0F, GROWTH, CAPF = 1 / 80.0, 1.3, 1 / 50.0


def coarse_sand(kcap_mult):
    """Coarse-sand fill with Ks CAPPED at kcap_mult x the host clay Ks. Dispersal into clay is
    clay-LIMITED, so above ~100x clay the cap doesn't change the dispersal -- but a smaller contrast
    relieves the dynamic-stiffness that dt-collapsed the full 5840x material zone. kcap_mult=None -> full."""
    ks_clay = SOILS[SOIL].Ks
    ks = COARSE_SAND_KS if kcap_mult is None else min(COARSE_SAND_KS, kcap_mult * ks_clay)
    return VanGenuchten(theta_r=0.045, theta_s=0.43, alpha=14.5, n=2.68, Ks=ks)


class ZonedSoil:
    """Base soil except inside a feature zone (UFL predicate), where it is the feature soil. Resolved Darcy
    exchange across the zone face (no closure). Duck-types VanGenuchten for the sequential Richards path."""

    def __init__(self, base, feature, in_zone, weight=None):
        self.base, self.feature, self._in, self._w = base, feature, in_zone, weight
        self.Ks, self.theta_r, self.theta_s = base.Ks, base.theta_r, base.theta_s

    def _blend(self, inner, outer):
        if self._w is None:
            return ufl.conditional(self._in, inner, outer)
        return self._w * inner + (1.0 - self._w) * outer

    def theta_ufl(self, psi):
        return self._blend(self.feature.theta_ufl(psi), self.base.theta_ufl(psi))

    def K_ufl(self, psi):
        return self._blend(self.feature.K_ufl(psi), self.base.K_ufl(psi))

    def theta(self, psi):
        return self.base.theta(psi)


def make_mesh(nxy, nz, p):
    """Convergent-V box with x,y warped toward the feature point (XC,YC) -> local refinement tube."""
    msh = dmesh.create_box(COMM, [[0., 0., 0.], [LX, LY, LZ]], [nxy, nxy, nz],
                           cell_type=dmesh.CellType.tetrahedron)
    g = msh.geometry.x
    for ax, c, L in [(0, XC, LX), (1, YC, LY)]:
        u = g[:, ax].copy()
        denom = np.where(u <= c, c, L - c)
        s = (u - c) / denom
        g[:, ax] = c + denom * np.sign(s) * np.abs(s) ** p
    return msh


def feature_cells_across(msh):
    xs = np.unique(np.round(msh.geometry.x[:, 0], 6))
    return int(((xs >= XC - HW - 1e-9) & (xs <= XC + HW + 1e-9)).sum()) - 1


def build(mode, nxy, nz, p, kcap=None, grade=None):
    msh = make_mesh(nxy, nz, p)
    base = SOILS[SOIL]
    if mode == "material":
        xc = ufl.SpatialCoordinate(msh)
        in_zone = ufl.And(ufl.And(ufl.ge(xc[0], XC - HW), ufl.le(xc[0], XC + HW)),
                          ufl.And(ufl.ge(xc[1], YC - HW), ufl.le(xc[1], YC + HW)))   # full-depth, to surface
        weight = None
        if grade is not None and grade > 0.0:
            # smooth ramp: 1 inside the box, linearly to 0 over a band of width `grade` outside it
            dx = ufl.max_value(abs(xc[0] - XC) - HW, 0.0)
            dy = ufl.max_value(abs(xc[1] - YC) - HW, 0.0)
            dist = ufl.max_value(dx, dy)
            weight = ufl.max_value(0.0, 1.0 - dist / grade)
        soil = ZonedSoil(base, coarse_sand(kcap), in_zone, weight)
    else:
        soil = base
    prob = SequentialCoupledProblem(msh, soil, n_man=0.05, route_substeps=4)
    prob.set_initial_condition(lambda x: PSI_FC + 0.0 * x[0])
    prob.set_topography(_zb)
    prob.add_rain(0.0)
    prob.add_outflow_bc(_outlet, slope=SY)
    if mode == "pinned":
        col = lambda pt: ((np.abs(pt[0] - XC) <= HW + 1e-9) & (np.abs(pt[1] - YC) <= HW + 1e-9)
                          & (pt[2] > 0.1) & (pt[2] < 1.4))
        prob._rp.add_dirichlet(col, PIN)        # near-saturated head column (NON-conservative source)
    return prob, msh


def run(mode, nxy=24, nz=8, p=2.0, kcap=None, grade=None):
    storm = STORMS[STORM]; rain, dur = storm["rain"], storm["dur"]; t_end = dur + RECESS
    prob, msh = build(mode, nxy, nz, p, kcap, grade); prob._ensure_built()
    nac = feature_cells_across(msh); ndof = msh.geometry.x.shape[0]
    R = rain * prob._top_area * dur; rain_c = prob._rain_c
    w0 = prob.soil_water()
    V = prob._rp.V; pc = V.tabulate_dof_coordinates()
    col = np.where((np.abs(pc[:, 0] - XC) < HW + 1e-3) & (np.abs(pc[:, 1] - YC) < HW + 1e-3))[0]
    # vertical profile just OUTSIDE the feature (to see dispersal into the soil), at ~0.2 m offset
    near = np.where((np.abs(pc[:, 0] - (XC + 0.2)) < 0.05) & (np.abs(pc[:, 1] - YC) < 0.05))[0]
    order = near[np.argsort(-pc[near, 2])] if near.size else np.array([], dtype=int)
    t, dt, ns, collapse, psi_max, mindt = 0.0, dur * DT0F, 0, False, -1e9, 1.0
    t0 = time.perf_counter()
    while t < t_end - 1e-12 and ns < 2000:
        h = min(dt, t_end - t)
        if t < dur - 1e-12 and t + h > dur:
            h = dur - t
        rain_c.value = rain if t < dur - 1e-12 else 0.0
        conv, it = prob.step(h)
        if not conv:
            dt *= 0.5; mindt = min(mindt, dt)
            if dt < 1e-7:
                collapse = True; break
            continue
        t += h; ns += 1
        psi_max = max(psi_max, float(prob.psi.x.array.max()))
        dt = min(dt * GROWTH, t_end * CAPF) if it <= 4 else (dt * 0.7 if it >= 12 else dt)
    routed = prob.cum_outflow / R
    soil_gain = (prob.soil_water() - w0) / R
    bal = prob.balance()        # for pinned this ~= the non-conservative tunnel injection
    s = SOILS[SOIL]
    Snear = (s.theta(prob.psi.x.array[order]) / s.theta_s) if order.size else np.array([])
    ks = prob.soil.feature.Ks if mode == "material" else 0.0
    tag = f"{mode}" + (f"(K={ks:.1f}={ks/SOILS[SOIL].Ks:.0f}x)" if mode == "material" else "")
    print(f"  {tag:18s}: across={nac}cell ndof={ndof} {'!!COLLAPSE' if collapse else 'ok'} "
          f"routed/R={routed:.4f} soilGain/R={soil_gain:.4f} psi_max={psi_max:+.2f} "
          f"|bal|/R={abs(bal)/R:+.3f} steps={ns} mindt={mindt:.1e} [{time.perf_counter()-t0:.0f}s]", flush=True)
    if order.size:
        depth = (LZ - pc[order, 2]) * 1000.0
        print(f"     S at x=XC+0.2 (dispersal): " +
              " ".join(f"{d:.0f}:{v:.2f}" for d, v in zip(depth[::2], Snear[::2])), flush=True)
    return routed


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "baseline"
    nxy = int(sys.argv[2]) if len(sys.argv) > 2 else 24
    p = float(sys.argv[3]) if len(sys.argv) > 3 else 2.0
    kcap = (None if (len(sys.argv) > 4 and sys.argv[4] == "full")
            else float(sys.argv[4]) if len(sys.argv) > 4 else None)
    grade = float(sys.argv[5]) if len(sys.argv) > 5 else None
    print(f"RESOLVED CONVERGENT-V -- {SOIL}/{STORM}/closed, mode={mode}, NXY={nxy} p={p} kcap={kcap} grade={grade}", flush=True)
    run(mode, nxy=nxy, p=p, kcap=kcap, grade=grade)
