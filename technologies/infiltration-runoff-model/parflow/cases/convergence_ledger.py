"""Convergence-reach mass-balance ledger (H1/H2/H3) for the nested-reach PIDS experiment.

Pre-registration: docs/plans/2026-07-09-nested-convergence-reach-pids-features.md (rev 4, Codex READY).
Load-bearing analysis kept OUT of the ParFlow deck and unit-tested here (test_convergence_ledger.py):
  - masks():   provably disjoint + exhaustive storage buckets M_feature / M_deepsoil / M_rest (H2).
  - (further H2/H3 functions added test-first below.)
Grid convention (matches feature_trench_tiltedv.py npz): arrays are (NZ, NY, NX), z index 0 = base,
NZ-1 = surface; x/y are cell-center coordinates; z centers derive from dz_scale * dz.
"""
import numpy as np

_EPS = 1e-9


def z_centers(dz_scale, dz):
    """Cell-center heights above the base for a variable-dz column (k=0 base .. NZ-1 surface)."""
    dzs = np.asarray(dz_scale, float) * float(dz)
    return np.cumsum(dzs) - dzs / 2.0


def masks(g, feat_box, well_box, d_deep=1.0):
    """Disjoint + exhaustive H2 storage masks over the (NZ,NY,NX) grid described by g.

    g: dict with x, y (cell centers), dz_scale, dz, H.
    Returns (M_feature, M_deepsoil, M_rest) boolean arrays.
      M_feature = cells whose center is in the feature (trench) OR well (tunnel) box;
      M_deepsoil = soil cells with z_center below (surface - d_deep), excluding feature;
      M_rest = the exact complement (near-surface non-feature).
    """
    xc = np.asarray(g["x"], float)
    yc = np.asarray(g["y"], float)
    zc = z_centers(g["dz_scale"], g["dz"])
    H = float(g["H"])
    X = xc[None, None, :]
    Y = yc[None, :, None]
    Z = zc[:, None, None]
    shape = (len(zc), len(yc), len(xc))

    def inbox(box):
        box = np.asarray(box, float)
        if box.size != 6 or np.any(np.isnan(box)):
            return np.zeros(shape, bool)
        x0, x1, y0, y1, z0, z1 = box
        return ((X >= x0 - _EPS) & (X <= x1 + _EPS)
                & (Y >= y0 - _EPS) & (Y <= y1 + _EPS)
                & (Z >= z0 - _EPS) & (Z <= z1 + _EPS)) & np.ones(shape, bool)

    m_feature = inbox(feat_box) | inbox(well_box)
    m_deepsoil = ((Z < H - d_deep) & np.ones(shape, bool)) & ~m_feature
    m_rest = ~(m_feature | m_deepsoil)
    return m_feature, m_deepsoil, m_rest


def soil_storage(theta, dz_scale, dz, dx, dy):
    """Total subsurface water volume per frame [m^3]. theta = (t, NZ, NY, NX), dz-weighted."""
    theta = np.asarray(theta, float)
    dz_layer = np.asarray(dz_scale, float) * float(dz)
    return (theta.sum(axis=(2, 3)) * dz_layer[None, :]).sum(axis=1) * (dx * dy)


def pond_storage(press, dx, dy):
    """Surface ponded-water volume per frame [m^3] = sum(max(psi_top, 0)) * cell area (ParFlow store)."""
    press = np.asarray(press, float)
    return np.clip(press[:, -1, :, :], 0.0, None).sum(axis=(1, 2)) * (dx * dy)


def bucket_delta(theta, mask, dz_scale, dz, dx, dy):
    """Change in subsurface water volume [m^3] over a run, restricted to a boolean cell mask."""
    theta = np.asarray(theta, float)
    dtheta = (theta[-1] - theta[0]) * np.asarray(mask, bool)
    dz_layer = np.asarray(dz_scale, float) * float(dz)
    return float((dtheta.sum(axis=(1, 2)) * dz_layer).sum() * (dx * dy))


def rain_volume(rain_schedule, top_area):
    """Total rain volume [m^3] delivered on the reach top over all storm windows."""
    v = 0.0
    for t0, t1, rr in np.asarray(rain_schedule, float).reshape(-1, 3):
        v += rr * top_area * (t1 - t0)
    return float(v)


def h2_balance(z, runon_in, d_deep=1.0):
    """H2 reach water balance with disjoint storage buckets.

    z: an npz-like dict from feature_trench_tiltedv.py. `runon_in` is the injected upslope-runon
    volume [m^3] (calibrated from PF_RUNON, since PhaseSources is a prescribed source). Returns the
    balance terms; `subsurf_out` is the gradient-BC outflow inferred from closure (runoff_out is
    metered from ParFlow overlandsum), and `bucket_resid` is the INDEPENDENT exhaustiveness check
    (dS_feat + dS_deep + dS_rest - dS_sub, exact -> 0).
    """
    theta = np.asarray(z["theta"], float)
    press = np.asarray(z["press"], float)
    dz_scale = np.asarray(z["dz_scale"], float)
    dz, dx, dy = float(z["dz"]), float(z["dx"]), float(z["dy"])
    L, W = float(z["L"]), float(z["W"])

    W_soil = soil_storage(theta, dz_scale, dz, dx, dy)
    pond = pond_storage(press, dx, dy)
    dS_sub = float(W_soil[-1] - W_soil[0])
    dS_pond = float(pond[-1] - pond[0])
    rain = rain_volume(z["rain_schedule"], L * W)
    runoff_out = float(np.asarray(z["overlandsum"])[-1].sum())         # cumulative overland outflow
    subsurf_out = rain + runon_in - runoff_out - dS_sub - dS_pond      # gradient-BC outflow (closure)

    g = dict(x=z["x"], y=z["y"], dz_scale=dz_scale, dz=dz, H=float(z["H"]))
    m_feat, m_deep, m_rest = masks(g, z["feat_box"], z["well_box"], d_deep)
    dS_feat = bucket_delta(theta, m_feat, dz_scale, dz, dx, dy)
    dS_deep = bucket_delta(theta, m_deep, dz_scale, dz, dx, dy)
    dS_rest = bucket_delta(theta, m_rest, dz_scale, dz, dx, dy)
    return dict(rain=rain, runon=float(runon_in), runoff_out=runoff_out, subsurf_out=subsurf_out,
                dS_sub=dS_sub, dS_pond=dS_pond, dS_feat=dS_feat, dS_deep=dS_deep, dS_rest=dS_rest,
                bucket_resid=(dS_feat + dS_deep + dS_rest - dS_sub))


def d_retained(bal_feature, bal_baseline):
    """H3 attributed retained diversion [m^3]: water genuinely retained IN THE GROUND (feature cells
    + deep soil) by the feature, vs the baseline. NOT delta-runoff (Codex crit-3) -- storage-measured."""
    return ((bal_feature["dS_feat"] + bal_feature["dS_deep"])
            - (bal_baseline["dS_feat"] + bal_baseline["dS_deep"]))


def runoff_decomposition(bal_feature, bal_baseline):
    """Attribute the surface-runoff REDUCTION (baseline - feature) to where the water went, so a
    runoff cut is not mistaken for capture (Codex crit-3). d_recharge + d_featstore are RETAINED;
    d_subsurf is RE-ROUTED (left laterally, not captured); d_pond/d_rest/timing are the remainder."""
    dRunoff = bal_baseline["runoff_out"] - bal_feature["runoff_out"]
    d_recharge = bal_feature["dS_deep"] - bal_baseline["dS_deep"]
    d_featstore = bal_feature["dS_feat"] - bal_baseline["dS_feat"]
    d_rest = bal_feature["dS_rest"] - bal_baseline["dS_rest"]
    d_pond = bal_feature["dS_pond"] - bal_baseline["dS_pond"]
    d_subsurf = bal_feature["subsurf_out"] - bal_baseline["subsurf_out"]
    timing_resid = dRunoff - (d_recharge + d_featstore + d_rest + d_pond + d_subsurf)
    return dict(dRunoff=dRunoff, d_recharge=d_recharge, d_featstore=d_featstore, d_rest=d_rest,
                d_pond=d_pond, d_subsurf=d_subsurf, timing_resid=timing_resid)
