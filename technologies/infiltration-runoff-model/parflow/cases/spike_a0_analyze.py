#!/usr/bin/env python3
"""A0 spike analysis + report (spike doc §4/§9). Pure glue over the TESTED feature_analysis
functions -- no math lives here. Run host-side (WSL pids-fem python):

    python spike_a0_analyze.py [--root /root/parflow-runs/trench_v1/summaries]

Prints per-run observables, the registered gate table, the t=0 IC head check, and kink diagnostics.
"""
import argparse
import os

import numpy as np

import feature_analysis as fa
import pad_geometry as pg

SPIKES = [
    # iteration 1 (pad at catchment grade -- outlet-pinned; kept for the record)
    ("S1 feat 864 sd0.6", "trench_clay_feat_w0.3_sb1_pad_sd0.6_g48x24x16.npz"),
    ("S2 base     sd0.6", "trench_clay_base_pad_sd0.6_g48x24x16.npz"),
    ("S3 feat 86.4 sd0.6", "trench_clay_feat_w0.3_sb1_ks86.4_pad_sd0.6_g48x24x16.npz"),
    ("S4 feat 864 sd0.3", "trench_clay_feat_w0.3_sb1_pad_g48x24x16.npz"),
    # iteration 2 (PF_PAD_SY=0.10 downhill-bank daylight; rec densified -> 81-frame audit)
    ("S1b feat 864 ps0.1", "trench_clay_feat_w0.3_sb1_pad_ps0.1_sd0.6_g48x24x16.npz"),
    ("S2b base     ps0.1", "trench_clay_base_pad_ps0.1_sd0.6_g48x24x16.npz"),
    ("S3b feat 86.4 ps0.1", "trench_clay_feat_w0.3_sb1_ks86.4_pad_ps0.1_sd0.6_g48x24x16.npz"),
    ("S4b feat 864 ps0.1 sd0.3", "trench_clay_feat_w0.3_sb1_pad_ps0.1_g48x24x16.npz"),
]


def vessel_masks(npz):
    """(full vessel mask, pad-reach vessel mask, layer volumes) from npz metadata alone."""
    fb = np.asarray(npz["feat_box"], float)
    x, y = np.asarray(npz["x"], float), np.asarray(npz["y"], float)
    dzs = np.asarray(npz["dz_scale"], float)
    dz = float(np.asarray(npz["dz"]))
    zc = np.cumsum(dzs * dz) - dzs * dz / 2.0
    nz, ny, nx = dzs.size, y.size, x.size
    mask = np.zeros((nz, ny, nx), bool)
    ix = np.flatnonzero((x >= fb[0] - 1e-12) & (x <= fb[1] + 1e-12))
    iy = np.flatnonzero((y >= fb[2] - 1e-12) & (y <= fb[3] + 1e-12))
    iz = np.flatnonzero((zc >= fb[4] - 1e-12) & (zc <= fb[5] + 1e-12))
    mask[np.ix_(iz, iy, ix)] = True
    pad_y0 = float(np.asarray(npz["strips_y1"])[-2])          # pad strip start (berm end)
    pad_mask = mask & (y >= pad_y0 - 1e-12)[None, :, None]
    layer_vol = float(np.asarray(npz["dx"])) * float(np.asarray(npz["dy"])) * dz * dzs
    return mask, pad_mask, layer_vol


def analyze_spike(path):
    npz = fa.load(path)
    s = fa.analyze_run(npz)
    times = np.asarray(npz["times"], float)
    dx, dy, dz = (float(np.asarray(npz[k])) for k in ("dx", "dy", "dz"))
    dzs = np.asarray(npz["dz_scale"], float)
    rate, sd = float(np.asarray(npz["rate"])), float(np.asarray(npz["storm_dur"]))
    nman = float(np.asarray(npz["n_man"]))
    # the exit-row LOCAL slope: pad runs exit on the pad strip (pad_sy), not the catchment grade --
    # feeding slope_y here undercounts Manning flux by sqrt(pad_sy/sy) (caught by G-books, iter-2)
    sy = (float(np.asarray(npz["pad_sy"])) if ("pad_sy" in npz and bool(np.asarray(npz["pad_on"])))
          else float(np.asarray(npz["slope_y"])))
    nx = np.asarray(npz["x"]).size
    feature_on = bool(np.asarray(npz["feature_on"]))
    gap = np.asarray(npz["gap_cols"], int)
    trench = np.asarray(npz["trench_cols"], int)
    monitor = pg.monitor_cols(nx, gap, trench if trench.size else np.array([], int))
    pad_len = float(np.asarray(npz["pad_len"]))

    # per-lane Manning edge fluxes at the pad exit row
    s["q_gap"] = float(fa.lane_edge_flux(times, npz["press"], gap, sy, nman, dx)[-1])
    s["q_trenchlane"] = (float(fa.lane_edge_flux(times, npz["press"], trench, sy, nman, dx)[-1])
                         if trench.size else 0.0)
    s["q_monitor"] = float(fa.lane_edge_flux(times, npz["press"], monitor, sy, nman, dx)[-1])
    s["lane_sum"] = s["q_gap"] + s["q_trenchlane"] + s["q_monitor"]

    # storm schedule (two-storm npzs): lane rain + books rain must integrate the ACTUAL sequence;
    # sd_eff = the LAST rain-off time (books v2's late-drift window must start after all rain)
    sched = None
    if "rain_schedule" in npz and np.asarray(npz["rain_schedule"]).size:
        sched = np.asarray(npz["rain_schedule"], float)
    sd_eff = sd if sched is None else float(max(t1 for t0, t1, r in sched if r > 0))

    # lane rain shares (pad rows own their columns; diversion/berm rain routes to the gap)
    s["monitor_rain"] = float(fa.lane_pad_rain(times, rate, sd, monitor.size, dx, pad_len, sched)[-1])
    s["trenchlane_rain"] = float(fa.lane_pad_rain(times, rate, sd, trench.size, dx, pad_len, sched)[-1])

    if feature_on:
        mask, pad_mask, layer_vol = vessel_masks(npz)
        _, s["s_drain"] = fa.vessel_drainable_storage(npz["theta"], mask, layer_vol)
        ds_pad_series, _ = fa.vessel_drainable_storage(npz["theta"], pad_mask, layer_vol)
        s["ds_vessel_pad"] = float(ds_pad_series[-1])
        jp = tuple(np.asarray(npz["meter_jpair"], int))
        delev = float(np.asarray(npz["meter_delev"]))
        kf = float(np.asarray(npz["feat_Ks"]))
        # downstream side of the meter face: fill only if the trench extends past it (sb3 negative
        # control ends AT the berm/pad boundary -> clay downstream; registered in doc §11)
        fy1 = float(np.asarray(npz["feat_box"], float)[3])
        y_jb = float(np.asarray(npz["y"], float)[jp[1]])
        kb = kf if fy1 >= y_jb - 1e-12 else float(np.asarray(npz["Ks"]))
        s["cq_recon"] = float(fa.darcy_plane_flux_y(times, npz["press"], jp, trench, kf, kb,
                                                    dx, dy, dz, dzs, delev)[-1])
        vmode = str(np.asarray(npz["vely_mode"]))
        s["vely_mode"] = vmode
        s["vely_missing"] = int(np.asarray(npz["vely_missing"]))
        if vmode in ("faces", "cells"):
            vp = np.asarray(npz["vely_plane"], float)[:, :, trench]
            s["cq_pf"] = float(fa.plane_flux_from_vely(times, vp, dx, dz, dzs)[-1])
            a_face = dx * dz * dzs[None, :, None]
            s["gate_sampling"] = fa.gate_sampling(times, (vp * a_face).sum(axis=(1, 2)))
        else:
            s["cq_pf"] = float("nan")
            s["gate_sampling"] = (None, float("nan"))
        cq = s["cq_pf"] if np.isfinite(s["cq_pf"]) else s["cq_recon"]
        s["cq"] = cq
        s["gate_meter"] = fa.gate_meter(cq, s["ds_vessel_pad"], s["q_trenchlane"],
                                        s["trenchlane_rain"], s["s_drain"])
        s["gate_reach"] = fa.gate_reach(cq, s["s_drain"])
    s["gate_books"] = fa.gate_books_pad(s["total_out"], s["lane_sum"], s["cum_rain"])
    s["gate_lane"] = fa.gate_lane(s["q_monitor"], s["monitor_rain"], s["cum_rain"])

    # books v2 (iteration 2): closure SERIES -> end-error + late-recession drift (leak discriminator)
    edge_series = fa.lane_edge_flux(times, npz["press"], np.arange(nx), sy, nman, dx)
    theta_c = fa.corrected_theta(npz)
    W = (theta_c.sum(axis=(2, 3)) * dzs[None, :]).sum(axis=1) * (dx * dy * dz)
    d_top = np.maximum(np.asarray(npz["press"], float)[:, -1, :, :], 0.0)
    pond = d_top.sum(axis=(1, 2)) * (dx * dy)
    ny = np.asarray(npz["y"]).size
    rain_t = fa.cum_rain_series(times, nx * dx * ny * dy, rate, sd, sched)
    ident = rain_t - (W - W[0]) - (pond - pond[0])
    err_t = (edge_series - ident) / rain_t[-1]
    s["gate_books_v2"] = fa.gate_books_drift(times, err_t, sd_eff)

    # construction sanity (A1 #5/#6): t=0 bottom-psi along the trench axis + kink ponding rows
    press0 = np.asarray(npz["press"], float)[0]
    cols = trench if trench.size else pg.cols_in(1.35, 1.65, nx, dx)
    s["ic_psi_bottom"] = press0[0, :, cols].mean(axis=0)      # (ny,) mean over trench cols
    tmid = int(np.argmin(np.abs(times - 0.5 * sd)))
    d = np.maximum(np.asarray(npz["press"], float)[tmid, -1, :, :], 0.0)
    s["d_mid_rows"] = {int(j): d[j, :] for j in
                       range(np.asarray(npz["y"]).size - 6, np.asarray(npz["y"]).size)}
    s["d_mid_time"] = float(times[tmid])
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="/root/parflow-runs/trench_v1/summaries")
    a = ap.parse_args()
    S = {}
    for label, fn in SPIKES:
        p = os.path.join(a.root, fn)
        if not os.path.exists(p):
            print(f"[pending] {label}: {fn}")
            continue
        S[label] = analyze_spike(p)

    for label, s in S.items():
        print(f"\n=== {label} ===  frames={s['n_frames']}  stalled={s['stalled']}")
        print(f"  rain={s['cum_rain']:.4f} m3  dSoil={s['soil_storage_change']:+.4f}  "
              f"dPond={s['pond_change']:+.4f}  total_out={s['total_out']:.4f}  frac={s['frac']:.4f}")
        print(f"  lanes: gap={s['q_gap']:.4f}  trench={s['q_trenchlane']:.4f} "
              f"(own rain {s['trenchlane_rain']:.4f})  monitor={s['q_monitor']:.4f} "
              f"(own rain {s['monitor_rain']:.4f})  sum={s['lane_sum']:.4f}")
        gb, ge = s["gate_books"]
        gl, gle = s["gate_lane"]
        gb2, ge2, gd2 = s["gate_books_v2"]
        print(f"  G-books-pad: {'PASS' if gb else 'FAIL'} (err {100*ge:.3f}% of rain)   "
              f"v2[end+drift]: {'PASS' if gb2 else 'FAIL'} (end {100*ge2:.3f}%, late drift "
              f"{100*gd2:.4f}%)   G-lane: {'PASS' if gl else 'FAIL'} (err {100*gle:.3f}% of rain)")
        if "cq" in s:
            gm, gme = s["gate_meter"]
            gr, grr = s["gate_reach"]
            gs, gse = s["gate_sampling"]
            print(f"  S_drain(measured)={s['s_drain']:.4f} m3   dS_vessel_pad={s['ds_vessel_pad']:+.4f}")
            print(f"  CQ_plane: pf={s['cq_pf']:.4f} (mode={s['vely_mode']}, missing={s['vely_missing']})"
                  f"  recon={s['cq_recon']:.4f}  -> using {s['cq']:.4f} m3")
            print(f"  G-meter: {'PASS' if gm else 'FAIL'} (err {gme:.4f})   "
                  f"G-reach: {'PASS' if gr else 'FAIL'} (CQ/S_drain={grr:.2f})   "
                  f"G-sampling: {gs} (err {100*gse:.2f}%)")
        prof = s["ic_psi_bottom"]
        print(f"  IC check t=0 bottom-psi along trench axis: min={prof.min():.4f} max={prof.max():.4f} "
              f"(constant ~0.35 => terrain-parallel WT as designed)")
        print(f"  kink rows d(x) [mm] at t={s['d_mid_time']:.3f}:")
        for j, row in s["d_mid_rows"].items():
            print(f"    row {j:2d}: max={1000*row.max():7.2f}  "
                  f"gap-side mean={1000*row[:8].mean():7.2f}  "
                  f"channel cols mean={1000*row[22:26].mean():7.2f}")

    for a, b, lbl in (("S1 feat 864 sd0.6", "S3 feat 86.4 sd0.6", "iter1"),
                      ("S1b feat 864 ps0.1", "S3b feat 86.4 ps0.1", "iter2")):
        if a in S and b in S:
            r = S[a]["cq"] / max(S[b]["cq"], 1e-12)
            print(f"\nG-regime-preview [{lbl}]: CQ(864)/CQ(86.4) = {r:.2f}  "
                  f"({'PASS >=3' if r >= 3 else 'FAIL'})")


if __name__ == "__main__":
    main()
