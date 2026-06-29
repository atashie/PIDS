"""Stage 1 PILOT (plan docs/plans/2026-06-28-pids-feature-overland-coupling.md): the PIDS feature effect
on the runoff/infiltration partition, on the convergent tilted-V, for the four feature configs
(none / channel / tunnel / both). Pilot scope = loam x {small,large storm} x CLOSED domain; the harness is
general (soil/storm/domain/config args) for the full matrix.

  * channel = near-surface horizontal conveyance channel along the valley + a surface feed (captures floor
    runoff) + a DISCHARGE end-BC at the outlet (y=Ly): conveyance carries captured runoff to a managed
    outfall (cum_feature_discharge).
  * tunnel  = vertical infiltration tunnel under the convergence zone + a local surface feed: disperses
    captured runoff DEEP into the soil (more infiltration).
  * both    = channel + tunnel in one block.

Linear sign-paired sigma exchange -> magnitude is RELATIVE/uncalibrated (direction + trend are real).
Captures the partition time series + a y-z saturation cross-section per run -> _featmat_{soil}_{storm}_{config}.npz.
The HTML is built by make_feature_viz_html.py.

Run (WSL pids-fem) -- one (soil, storm, config) per process:
  python -u scratch/seq_feature_matrix.py <loam|sand|clay> <small|large> <none|channel|tunnel|both>
"""
from __future__ import annotations

import os
import sys
import time

import numpy as np
from mpi4py import MPI
from dolfinx import mesh as dmesh

from pids_forward.physics.constitutive import VanGenuchten
from pids_forward.physics.sequential_coupling import SequentialCoupledProblem
from pids_forward.physics.feature import EmbeddedFeature
from scratch.seq_feature_coupled import FeatureSequentialCoupled

COMM = MPI.COMM_WORLD
SOILS = {
    "loam": VanGenuchten(theta_r=0.078, theta_s=0.43, alpha=3.6,  n=1.56, Ks=0.25),
    "sand": VanGenuchten(theta_r=0.045, theta_s=0.43, alpha=14.5, n=2.68, Ks=1.5),
    "clay": VanGenuchten(theta_r=0.068, theta_s=0.38, alpha=0.8,  n=1.09, Ks=0.048),
}
LX, LY, LZ, W, SX, SY = 8.0, 10.0, 1.5, 2.0, 0.05, 0.02
XC = LX / 2.0
NX, NY, NZ = 12, 16, 8
Z_CH = LZ - LZ / 8                                   # channel depth-level (interior node level)
STORMS = {"small": dict(rain=0.5, dur=0.08), "large": dict(rain=1.5, dur=0.06)}
RECESS = 0.45                                          # recession after the storm [day] (settle the partition)
DIAM = 0.15                                            # 150 mm = min auger-drilled/dug diameter (Arik)
AREA = np.pi * (DIAM / 2.0) ** 2                       # ~0.01767 m^2 circular cross-section
CH = dict(sigma=1.0, K_feat=20.0, area=AREA, porosity=0.4)    # sigma = wall efficiency in [0,1]
TN = dict(sigma=1.0, K_feat=1.0, area=AREA, porosity=0.35)
FEED_COEFF = 10.0
OUT = os.path.join(os.path.dirname(__file__), "_featmat_{}_{}_{}.npz")


def _mesh():
    return dmesh.create_box(COMM, [[0.0, 0.0, 0.0], [LX, LY, LZ]], [NX, NY, NZ])


def _zb(x):
    return SY * (LY - x[1]) + SX * np.maximum(np.abs(x[0] - XC) - 0.5 * W, 0.0)


def _outlet(x):
    return np.isclose(x[1], LY) & (np.abs(x[0] - XC) <= 0.5 * W + 1e-6)


def _channel(msh):
    return EmbeddedFeature(msh, lambda x: np.isclose(x[0], XC) & np.isclose(x[2], Z_CH),
                           tangent=(0.0, 1.0, 0.0), **CH)


def _tunnel(msh):
    return EmbeddedFeature(msh, lambda x: np.isclose(x[0], XC) & np.isclose(x[1], LY / 2)
                           & (x[2] > 0.1) & (x[2] < 1.4), tangent=(0.0, 0.0, 1.0), **TN)


def build(soil_name, config):
    """Return (prob, feats) for a feature config on the convergent V (closed domain)."""
    msh = _mesh()
    soil = SOILS[soil_name]
    feats = {}
    if config == "none":
        prob = SequentialCoupledProblem(msh, soil, n_man=0.05, route_substeps=4)
    else:
        prob = FeatureSequentialCoupled(msh, soil, n_man=0.05, route_substeps=4)
    prob.set_initial_condition(lambda x: 0.8 - x[2])
    prob.set_topography(_zb)
    prob.add_rain(0.0)
    prob.add_outflow_bc(_outlet, slope=SY)
    if config in ("channel", "both"):
        ch = _channel(msh)
        end = lambda x: np.isclose(x[0], XC) & np.isclose(x[2], Z_CH) & np.isclose(x[1], LY)
        prob.add_embedded_feature(ch, end_bc=[(end, 0.0)])         # discharge at the outlet end
        prob.add_feature_feed(lambda x: np.abs(x[0] - XC) <= 0.5 * W, FEED_COEFF, feat=ch)
        feats["channel"] = ch
    if config in ("tunnel", "both"):
        tn = _tunnel(msh)
        prob.add_embedded_feature(tn)
        prob.add_feature_feed(lambda x: (np.abs(x[0] - XC) <= 0.5 * W) & (np.abs(x[1] - LY / 2) <= LY / 8),
                              FEED_COEFF, feat=tn)
        feats["tunnel"] = tn
    return prob, msh, feats


def _feat_storage(prob):
    return sum(rec["feat"].stored_water() for rec in getattr(prob, "_feats", []))


def run(soil_name, storm_name, config):
    storm = STORMS[storm_name]
    rain, dur = storm["rain"], storm["dur"]
    t_end = dur + RECESS
    prob, msh, feats = build(soil_name, config)
    prob._ensure_built()                                          # build forms + routing graph + ledger baseline
    top_area = prob._top_area
    R_in = rain * top_area * dur

    # geometry for the views
    V = prob._rp.V
    vc = V.tabulate_dof_coordinates()
    top = prob._top_dofs_arr
    top_x, top_y = prob._coords[top, 0], prob._coords[top, 1]
    plane = np.where(np.abs(vc[:, 0] - XC) < 1e-6)[0]            # the x=Lx/2 y-z cross-section
    plane_y, plane_z = vc[plane, 1], vc[plane, 2]

    snap_targets = [0.5 * dur, dur, t_end]
    ts, snap_psi, snap_d, snap_done = [], [], [], []
    t, dt, nstep = 0.0, dur / 40.0, 0
    rain_c = prob._rain_c
    t0 = time.perf_counter()
    targets = list(snap_targets)
    collapsed = False
    while t < t_end - 1e-12 and nstep < 4000:
        h = min(dt, t_end - t)
        if t < dur - 1e-12 and t + h > dur:
            h = dur - t
        if targets and t + h > targets[0]:
            h = targets[0] - t
        rain_c.value = rain if t < dur - 1e-12 else 0.0
        conv, it = prob.step(h)
        if not conv:
            dt *= 0.5
            if dt < 1e-10:
                collapsed = True
                print(f"  !! collapse at t={t:.4f}", flush=True)
                break
            continue
        t += h
        nstep += 1
        cum_rain = rain * top_area * min(t, dur)
        ts.append([t, cum_rain, prob.cum_outflow, prob.cum_drainage, prob.soil_water(),
                   prob.surface_water(), _feat_storage(prob),
                   getattr(prob, "cum_feature_discharge", 0.0), getattr(prob, "cum_feature_feed", 0.0)])
        if targets and t >= targets[0] - 1e-12:
            snap_psi.append(prob.psi.x.array[plane].copy())
            snap_d.append(np.maximum(prob.psi.x.array[top], 0.0).copy())
            snap_done.append(t)
            targets.pop(0)
        dt = min(dt * 1.4, t_end / 30.0) if it <= 4 else (dt * 0.7 if it >= 12 else dt)

    ts = np.array(ts)
    sw0 = prob._w0
    bal = prob.balance()
    routed = prob.cum_outflow / R_in
    feat_disch = getattr(prob, "cum_feature_discharge", 0.0) / R_in
    infil = (prob.soil_water() - sw0 + prob.cum_drainage) / R_in
    out = OUT.format(soil_name, storm_name, config)
    np.savez(
        out, ts=ts, snap_t=np.array(snap_done),
        top_x=top_x, top_y=top_y, snap_d=np.array(snap_d),
        plane_y=plane_y, plane_z=plane_z, snap_psi=np.array(snap_psi),
        theta_r=SOILS[soil_name].theta_r, theta_s=SOILS[soil_name].theta_s,
        alpha=SOILS[soil_name].alpha, vg_n=SOILS[soil_name].n, Ks=SOILS[soil_name].Ks,
        top_area=top_area, R_in=R_in, sw0=sw0, Lx=LX, Ly=LY, Lz=LZ, W=W, Xc=XC, SY=SY, z_ch=Z_CH,
        rain=rain, storm=dur, soil=soil_name, storm_name=storm_name, config=config,
        routed_R=routed, infil_R=infil, feat_discharge_R=feat_disch,
        cum_feature_feed=getattr(prob, "cum_feature_feed", 0.0),
        feat_storage_end=_feat_storage(prob), balance=bal, collapsed=collapsed)
    print(f"  {soil_name}/{storm_name}/{config}: routed/R={routed:.3f} infil/R={infil:.3f} "
          f"feat_disch/R={feat_disch:.3f} feed={getattr(prob,'cum_feature_feed',0.0):.3f} "
          f"|bal|={abs(bal):.1e} [{nstep} steps {time.perf_counter()-t0:.0f}s] -> {os.path.basename(out)}",
          flush=True)


if __name__ == "__main__":
    soil = sys.argv[1] if len(sys.argv) > 1 else "loam"
    storm = sys.argv[2] if len(sys.argv) > 2 else "large"
    config = sys.argv[3] if len(sys.argv) > 3 else "both"
    print(f"FEATURE MATRIX -- {soil}/{storm}/{config} (convergent V, closed)", flush=True)
    run(soil, storm, config)
