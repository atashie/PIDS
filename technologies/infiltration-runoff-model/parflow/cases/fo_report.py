#!/usr/bin/env python3
"""FO spike — registered evaluation (docs/plans/2026-07-07-free-outlet-shallow-trench-spike.md §4).

Shallow (0.3 m) trench + free outlet at the hillslope toe, plain tilted-V + TFG. AMENDED per
doc §6 iter 1: ParFlow's vely leaves boundary planes zero, and the actual outlet is NATURAL TOE
EXFILTRATION (the delivered water resurfaces at the toe and rejoins overland flow). Metering:
delivery CQ = vely at the LAST INTERIOR face (rows 18->19, trench cols; PRIMARY) cross-checked
by the TDD'd Darcy-plane reconstruction at the same face (G-meter analog <= 10%). Books:
identity (rain - dW - dPond) vs the overland edge ALONE -- a books FAIL is the tripwire for any
material (invisible-to-vely) seepage-BC outflow.

Run host-side: python fo_report.py [--root .../summaries]
"""
import argparse
import os

import numpy as np

import feature_analysis as fa

RUNS = {
    "fo1": "trench_clay_feat_w0.3_td0.3_fo_sd0.6_g48x20x16.npz",
    "fo2": "trench_clay_feat_w0.3_td0.3_fo_sy0_g48x20x16.npz",
    "fo3": "trench_clay_base_fo_sd0.6_g48x20x16.npz",
    "fo4": "trench_clay_feat_w0.3_td0.3_foc_sd0.6_g48x20x16.npz",
    "fo5": "trench_clay_feat_w0.3_ks86.4_td0.3_fo_sd0.6_g48x20x16.npz",
    # FO §7: the outfall toe drop (true free drainage at the channel end)
    "fo6": "trench_clay_feat_w0.3_td0.3_fo_toe0.35_sd0.6_g48x20x16.npz",
    "fo7": "trench_clay_feat_w0.3_td0.3_fo_sy0_toe0.35_g48x20x16.npz",
    "fo8": "trench_clay_base_fo_toe0.35_sd0.6_g48x20x16.npz",
    "fo9": "trench_clay_feat_w0.3_sb1_td0.3_fo_toe0.35_sd0.6_g48x20x16.npz",
    "fo6b": "trench_clay_feat_w0.3_td0.3_fo_toe0.35_tr2_sd0.6_g48x20x16.npz",
}

# Free-drainage soil/storm battery (doc 2026-07-08): 2 soils x 3 storms + competition baselines
SS_RUNS = {
    "clay_ref":   "trench_clay_feat_w0.3_td0.3_fo_toe0.35_sd0.6_g48x20x16.npz",       # fo6
    "clay_burst": "trench_clay_feat_w0.3_td0.3_fo_toe0.35_sd0.15_rr2_g48x20x16.npz",
    "clay_long":  "trench_clay_feat_w0.3_td0.3_fo_toe0.35_sd1.2_g48x20x16.npz",
    "loam_ref":   "trench_loam_feat_w0.3_td0.3_fo_toe0.35_sd0.6_g48x20x16.npz",
    "loam_burst": "trench_loam_feat_w0.3_td0.3_fo_toe0.35_sd0.15_rr2_g48x20x16.npz",
    # loam_long stalled at ss20 -> SMG ladder rung (answer-invariant precond; E2 precedent)
    "loam_long":  "trench_loam_feat_w0.3_td0.3_fo_toe0.35_sd1.2_pcSMG_g48x20x16.npz",
    "clay_base":  "trench_clay_base_fo_toe0.35_sd0.6_g48x20x16.npz",                   # fo8
    "loam_base":  "trench_loam_base_fo_toe0.35_sd0.6_g48x20x16.npz",
    # sand extension (registered null)
    "sand_ref":   "trench_sand_feat_w0.3_td0.3_fo_toe0.35_sd0.6_g48x20x16.npz",
    "sand_burst": "trench_sand_feat_w0.3_td0.3_fo_toe0.35_sd0.15_rr2_g48x20x16.npz",
    "sand_long":  "trench_sand_feat_w0.3_td0.3_fo_toe0.35_sd1.2_g48x20x16.npz",
    "sand_base":  "trench_sand_base_fo_toe0.35_sd0.6_g48x20x16.npz",
}


def _vessel_mask(npz):
    """Vessel mask + per-layer volumes (uniform z; shallow feat_box via center-in-box)."""
    fb = np.asarray(npz["feat_box"], float)
    x, y, z = (np.asarray(npz[k], float) for k in ("x", "y", "z"))
    mask = np.zeros((z.size, y.size, x.size), bool)
    ix = np.flatnonzero((x >= fb[0] - 1e-12) & (x <= fb[1] + 1e-12))
    iy = np.flatnonzero((y >= fb[2] - 1e-12) & (y <= fb[3] + 1e-12))
    iz = np.flatnonzero((z >= fb[4] - 1e-12) & (z <= fb[5] + 1e-12))
    mask[np.ix_(iz, iy, ix)] = True
    dzs = np.asarray(npz["dz_scale"], float)
    layer_vol = fa._f(npz, "dx") * fa._f(npz, "dy") * fa._f(npz, "dz") * dzs
    return mask, layer_vol


def analyze_fo(path):
    npz = fa.load(path)
    s = fa.analyze_run(npz)
    times = np.asarray(npz["times"], float)
    dx, dy, dz = (fa._f(npz, k) for k in ("dx", "dy", "dz"))
    dzs = np.asarray(npz["dz_scale"], float)
    sy = fa._f(npz, "slope_y")
    # the EDGE row's LOCAL Manning slope (toe-drop runs exit on the steep outfall row -- the
    # pad exit-row lesson); older npzs lack edge_sy -> fall back to the uniform grade
    edge_sy = fa._f(npz, "edge_sy") if "edge_sy" in npz else sy
    toe = fa._f(npz, "toe_drop") if "toe_drop" in npz else 0.0
    nman = fa._f(npz, "n_man")
    nx, ny = np.asarray(npz["x"]).size, np.asarray(npz["y"]).size
    trench = np.asarray(npz["trench_cols"], int)

    # overland exit over the downhill EDGE (edge_sy=0 -> structurally zero) + the
    # trench-column lane share (where the toe exfiltration re-enters the overland books)
    s["q_edge"] = (float(fa.overland_edge_flux(times, npz["press"], edge_sy, nman, dx)[-1])
                   if edge_sy > 0 else 0.0)
    s["q_edge_trenchlane"] = (float(fa.lane_edge_flux(times, npz["press"], trench, edge_sy, nman, dx)[-1])
                              if edge_sy > 0 and trench.size else 0.0)

    # delivery CQ at the last INTERIOR face (rows 18->19): vely PRIMARY + Darcy recon cross-check
    vmode = str(np.asarray(npz["vely_mode"]))
    s["vely_mode"] = vmode
    ny_ = np.asarray(npz["y"]).size
    if trench.size:
        kf = fa._f(npz, "feat_Ks")
        # center-to-center elevation step across the meter face: half of each row's fall
        # (uniform: sy*dy; toe runs: 0.5*(sy*dy + TOE_DROP)). Recon is DEMOTED (Codex C4) --
        # printed as a diagnostic %, never the meter.
        delev = -(0.5 * (sy * dy + toe) if toe > 0 else sy * dy)
        s["cq_recon"] = float(fa.darcy_plane_flux_y(times, npz["press"], (ny_ - 2, ny_ - 1),
                                                    trench, kf, kf, dx, dy, dz, dzs,
                                                    delev=delev)[-1])
        if vmode in ("faces", "cells") and np.asarray(npz["vely_plane"]).size:
            vp = np.asarray(npz["vely_plane"], float)[:, :, trench]
            s["cq_pf"] = float(fa.plane_flux_from_vely(times, vp, dx, dz, dzs)[-1])
        else:
            s["cq_pf"] = float("nan")
        s["cq"] = s["cq_pf"] if np.isfinite(s["cq_pf"]) and abs(s["cq_pf"]) > 0 else s["cq_recon"]
        denom = max(abs(s["cq"]), 1e-12)
        s["meter_err"] = (abs(s["cq_pf"] - s["cq_recon"]) / denom
                          if np.isfinite(s["cq_pf"]) else float("nan"))

    if bool(np.asarray(npz["feature_on"])):
        mask, lv = _vessel_mask(npz)
        V, s["s_drain"] = fa.vessel_drainable_storage(npz["theta"], mask, lv)
        s["t_fill"] = fa.fill_time(times, V)
        s["v_end_frac"] = float(V[-1]) / max(s["s_drain"], 1e-12)   # FO §7 drain-down signature
        # storm-end vessel saturation (the intensity-gate attribution: did the burst fill it?)
        sd0 = fa._f(npz, "storm_dur")
        i_se = int(np.argmin(np.abs(times - min(sd0, times[-1]))))
        th_i = fa.corrected_theta(npz)[i_se]
        s["vessel_s_end"] = fa.vessel_mean_saturation(th_i, mask, fa._f(npz, "feat_porosity"))

    # books v2: identity (rain - dW - dPond) vs the OVERLAND EDGE ALONE, schedule-aware. The
    # trench delivery is an INTERNAL transfer that re-enters the same edge (it resurfaces at the
    # toe / leaves down the drop), so it is NOT added here -- a books FAIL is the tripwire for an
    # UNMETERED path (e.g. a live seepage-BC outflow), which is exactly the discriminator we want.
    sched = (np.asarray(npz["rain_schedule"], float)
             if "rain_schedule" in npz and np.asarray(npz["rain_schedule"]).size else None)
    rate, sd = fa._f(npz, "rate"), fa._f(npz, "storm_dur")
    sd_eff = sd if sched is None else float(max(t1 for t0, t1, r in sched if r > 0))
    th = fa.corrected_theta(npz)
    W = (th.sum(axis=(2, 3)) * dzs[None, :]).sum(axis=1) * (dx * dy * dz)
    pond = np.maximum(np.asarray(npz["press"], float)[:, -1, :, :], 0.0).sum(axis=(1, 2)) * (dx * dy)
    rain_t = fa.cum_rain_series(times, nx * dx * ny * dy, rate, sd, sched)
    edge_t = (fa.overland_edge_flux(times, npz["press"], edge_sy, nman, dx) if edge_sy > 0
              else np.zeros_like(times))
    ident = rain_t - (W - W[0]) - (pond - pond[0])
    err_t = (edge_t - ident) / rain_t[-1]
    s["gate_books_v2"] = fa.gate_books_drift(times, err_t, sd_eff)

    # overfill context (fo2's registered risk): domain drainable-air consumption at rain-off
    i = int(np.argmin(np.abs(times - min(sd_eff, times[-1]))))
    por = fa._f(npz, "porosity")
    vol = dx * dy * dz * dzs[:, None, None]
    air0 = float(((por - th[0]) * vol).sum())
    s["consumed"] = float(((th[i] - th[0]) * vol).sum()) / air0 if air0 > 0 else float("inf")
    return s


def report_ss(root):
    """Free-drainage soil/storm battery (doc 2026-07-08) evaluation."""
    S = {}
    for k, fn in SS_RUNS.items():
        p = os.path.join(root, fn)
        if os.path.exists(p):
            S[k] = analyze_fo(p)
        else:
            print(f"[pending] {k}: {fn}")
    print(f"\n{'cell':>11s} {'frames':>6s} {'stall':>5s} {'CQ_toe':>7s} {'S_drain':>7s} "
          f"{'CQ/Sdr':>6s} {'t_fill':>6s} {'vS_end':>6s} {'q_edge':>7s} {'booksV2%':>9s}")
    for k, s in S.items():
        gb2, ge2, gd2 = s["gate_books_v2"]
        sd = s.get("s_drain", float("nan"))
        cq = s.get("cq", float("nan"))
        print(f"{k:>11s} {s['n_frames']:>6d} {str(s['stalled']):>5s} {cq:>7.4f} {sd:>7.4f} "
              f"{(cq/sd if sd==sd and sd>0 else float('nan')):>6.2f} "
              f"{s.get('t_fill', float('nan')):>6.3f} {s.get('vessel_s_end', float('nan')):>6.3f} "
              f"{s['q_edge']:>7.3f} {('P' if gb2 else 'F')+f' {100*ge2:.2f}':>9s}")

    S = {k: v for k, v in S.items() if not v["stalled"]}
    print("\n-- G-ss-regime (CQ >= 2x own S_drain): the conveyance-regime generalization --")
    for k in ("clay_ref", "clay_burst", "clay_long", "loam_ref", "loam_burst", "loam_long",
              "sand_ref", "sand_burst", "sand_long"):
        if k in S:
            r = S[k]["cq"] / S[k]["s_drain"]
            tag = "REACHED" if r >= 2 else "NOT reached"
            note = " (registered NULL)" if k.startswith("sand") else ""
            print(f"   {k:>11s}: {r:>6.2f}x  -> {tag}{note}")
    if "sand_base" in S:
        print(f"\n-- sand NULL context: baseline toe edge {S['sand_base']['q_edge']:.4f} m3 "
              f"(vs clay {S.get('clay_base', {}).get('q_edge', float('nan')):.3f}); "
              f"~0 => rain infiltrates, no surface supply to the trench")
    if "loam_ref" in S and "clay_ref" in S:
        print(f"\n-- G-ss-competition (loam < clay at ref): CQ loam {S['loam_ref']['cq']:.3f} vs "
              f"clay {S['clay_ref']['cq']:.3f} -> {'PASS' if S['loam_ref']['cq'] < S['clay_ref']['cq'] else 'FAIL'}")
        if "loam_base" in S and "clay_base" in S:
            print(f"   supply proxy (baseline toe edge): loam {S['loam_base']['q_edge']:.3f} vs "
                  f"clay {S['clay_base']['q_edge']:.3f} -> "
                  f"{'PASS' if S['loam_base']['q_edge'] < S['clay_base']['q_edge'] else 'FAIL'}")
    for soil in ("clay", "loam"):
        if f"{soil}_burst" in S and f"{soil}_ref" in S:
            b, r = S[f"{soil}_burst"], S[f"{soil}_ref"]
            print(f"\n-- G-ss-intensity {soil} (burst < ref, same depth): CQ {b['cq']:.3f} vs "
                  f"{r['cq']:.3f} -> {'PASS' if b['cq'] < r['cq'] else 'FAIL'}  "
                  f"[burst vessel_s_end {b.get('vessel_s_end', float('nan')):.2f}, "
                  f"t_fill {b.get('t_fill', float('nan')):.3f}]")
        if f"{soil}_long" in S and f"{soil}_ref" in S:
            lo, r = S[f"{soil}_long"], S[f"{soil}_ref"]
            print(f"-- G-ss-duration {soil} (long > ref, 2x volume): CQ {lo['cq']:.3f} vs "
                  f"{r['cq']:.3f} -> {'PASS' if lo['cq'] > r['cq'] else 'FAIL'}")


RC_RUNS = {
    "clay_dry_ref":  "trench_clay_feat_w0.3_td0.3_well0.25_nogw_ic-150_sd0.6_h3_g48x20x48.npz",
    # clay_dry_long (wilting + long storm = stiffest) stalled at ss20 -> SMG rung
    "clay_dry_long": "trench_clay_feat_w0.3_td0.3_well0.25_nogw_ic-150_sd1.2_pcSMG_h3_g48x20x48.npz",
    "clay_wet_ref":  "trench_clay_feat_w0.3_td0.3_well0.25_nogw_ic-3.3_sd0.6_h3_g48x20x48.npz",
    "clay_wet_long": "trench_clay_feat_w0.3_td0.3_well0.25_nogw_ic-3.3_sd1.2_h3_g48x20x48.npz",
    "loam_dry_ref":  "trench_loam_feat_w0.3_td0.3_well0.25_nogw_ic-150_sd0.6_h3_g48x20x48.npz",
    "loam_dry_long": "trench_loam_feat_w0.3_td0.3_well0.25_nogw_ic-150_sd1.2_h3_g48x20x48.npz",
    "loam_wet_ref":  "trench_loam_feat_w0.3_td0.3_well0.25_nogw_ic-3.3_sd0.6_h3_g48x20x48.npz",
    "loam_wet_long": "trench_loam_feat_w0.3_td0.3_well0.25_nogw_ic-3.3_sd1.2_h3_g48x20x48.npz",
    "clay_dry_ctl":  "trench_clay_feat_w0.3_td0.3_fo_toe0.35_ic-150_sd0.6_h3_g48x20x48.npz",
    "clay_wet_ctl":  "trench_clay_feat_w0.3_td0.3_fo_toe0.35_ic-3.3_sd0.6_h3_g48x20x48.npz",
    "loam_dry_ctl":  "trench_loam_feat_w0.3_td0.3_fo_toe0.35_ic-150_sd0.6_h3_g48x20x48.npz",
    "loam_wet_ctl":  "trench_loam_feat_w0.3_td0.3_fo_toe0.35_ic-3.3_sd0.6_h3_g48x20x48.npz",
}


def analyze_rc(path):
    """Coupled-recharge summary: R = soil-moisture gain excluding the channel+drywell fill;
    backup = surface pond + overland edge; books + stall + saturation context."""
    npz = fa.load(path)
    s = analyze_fo(path)                         # q_edge (overland, backup), books, stall, consumed
    t = np.asarray(npz["times"], float)
    dzs = np.asarray(npz["dz_scale"], float)
    dx, dy, dz = (fa._f(npz, k) for k in ("dx", "dy", "dz"))
    x, y, z = (np.asarray(npz[k], float) for k in ("x", "y", "z"))
    layer_vol = dx * dy * dz * dzs
    boxes = [np.asarray(npz["feat_box"], float)]
    if "well_box" in npz and bool(np.asarray(npz.get("well_on", False))):
        boxes.append(np.asarray(npz["well_box"], float))
    th = fa.corrected_theta(npz)
    _, s["recharge"] = fa.soil_recharge(th, x, y, z, layer_vol, boxes)
    s["pond_end"] = float(np.maximum(np.asarray(npz["press"], float)[-1, -1, :, :], 0.0).sum() * dx * dy)
    s["overflow"] = s["pond_end"] + s["q_edge"]      # the "soil cannot accept it" signal
    return s


def report_rc(root):
    """Coupled capture-and-recharge (doc 2026-07-08): dry vs wet recharge + capture-vs-drain."""
    S = {}
    for k, fn in RC_RUNS.items():
        p = os.path.join(root, fn)
        if os.path.exists(p):
            S[k] = analyze_rc(p)
        else:
            print(f"[pending] {k}: {fn}")
    print(f"\n{'cell':>13s} {'frames':>6s} {'stall':>5s} {'recharge':>8s} {'overflow':>8s} "
          f"{'q_edge':>7s} {'pond_end':>8s} {'booksV2%':>9s}")
    for k, s in S.items():
        gb2, ge2, gd2 = s["gate_books_v2"]
        print(f"{k:>13s} {s['n_frames']:>6d} {str(s['stalled']):>5s} {s['recharge']:>8.4f} "
              f"{s['overflow']:>8.4f} {s['q_edge']:>7.3f} {s['pond_end']:>8.4f} "
              f"{('P' if gb2 else 'F')+f' {100*ge2:.2f}':>9s}")

    S = {k: v for k, v in S.items() if not v["stalled"]}
    print("\n-- G-recharge-dry-wet (PRIMARY: R_dry > R_wet per soil, coupled) --")
    for soil in ("clay", "loam"):
        for storm in ("ref", "long"):
            d, w = f"{soil}_dry_{storm}", f"{soil}_wet_{storm}"
            if d in S and w in S:
                ok = S[d]["recharge"] > S[w]["recharge"]
                print(f"   {soil} {storm}: R_dry {S[d]['recharge']:.4f} vs R_wet {S[w]['recharge']:.4f}"
                      f"  -> {'PASS' if ok else 'FAIL'}")
    print("\n-- G-backup (wet overflow > dry overflow) --")
    for soil in ("clay", "loam"):
        d, w = f"{soil}_dry_ref", f"{soil}_wet_ref"
        if d in S and w in S:
            ok = S[w]["overflow"] > S[d]["overflow"]
            print(f"   {soil}: overflow wet {S[w]['overflow']:.4f} vs dry {S[d]['overflow']:.4f}"
                  f"  -> {'PASS' if ok else 'FAIL'}")
    print("\n-- G-capture-vs-drain (coupled recharge > control off-site loss, per soil x wetness) --")
    for soil in ("clay", "loam"):
        for wet in ("dry", "wet"):
            cpl, ctl = f"{soil}_{wet}_ref", f"{soil}_{wet}_ctl"
            if cpl in S and ctl in S:
                # control off-site loss = its overland edge (drains off-site); its recharge for context
                drain = S[ctl]["q_edge"]
                print(f"   {soil} {wet}: coupled R {S[cpl]['recharge']:.4f} vs control off-site "
                      f"{drain:.4f}  -> {'PASS' if S[cpl]['recharge'] > drain else 'FAIL'}")
    print("\n-- G-soil (clay vs loam recharge, dry ref) --")
    if "clay_dry_ref" in S and "loam_dry_ref" in S:
        print(f"   R clay {S['clay_dry_ref']['recharge']:.4f} vs loam {S['loam_dry_ref']['recharge']:.4f}"
              f"  ({'clay accepts less' if S['clay_dry_ref']['recharge'] < S['loam_dry_ref']['recharge'] else 'comparable'})")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="/root/parflow-runs/trench_v1/summaries")
    ap.add_argument("--ss", action="store_true", help="the free-drainage soil/storm battery")
    ap.add_argument("--rc", action="store_true", help="the coupled capture-and-recharge phase")
    a = ap.parse_args()
    if a.ss:
        report_ss(a.root)
        return
    if a.rc:
        report_rc(a.root)
        return
    S = {}
    for k, fn in RUNS.items():
        p = os.path.join(a.root, fn)
        if os.path.exists(p):
            S[k] = analyze_fo(p)
        else:
            print(f"[pending] {k}: {fn}")

    print(f"\n{'run':>4s} {'frames':>6s} {'stall':>5s} {'CQ_toe[m3]':>10s} {'meter%':>6s} "
          f"{'q_edge':>7s} {'toe-lane':>8s} {'S_drain':>7s} {'t_fill':>6s} "
          f"{'booksV2 end/drift%':>19s} {'consumed':>8s}")
    for k, s in S.items():
        gb2, ge2, gd2 = s["gate_books_v2"]
        me = s.get("meter_err", float("nan"))
        print(f"{k:>4s} {s['n_frames']:>6d} {str(s['stalled']):>5s} {s.get('cq', float('nan')):>10.4f} "
              f"{100*me:>6.1f} {s['q_edge']:>7.3f} {s['q_edge_trenchlane']:>8.4f} "
              f"{s.get('s_drain', float('nan')):>7.4f} {s.get('t_fill', float('nan')):>6.3f} "
              f"{('PASS' if gb2 else 'FAIL') + f' {100*ge2:.2f}/{100*gd2:.3f}':>19s} "
              f"{s['consumed']:>8.2f}")

    S = {k: v for k, v in S.items() if not v["stalled"]}
    print()
    if "fo1" in S:
        r = S["fo1"]["cq"] / S["fo1"]["s_drain"]
        print(f"G-fo-reach: fo1 CQ_toe/S_drain = {r:.2f} (gate >= 2)  -> "
              f"{'PASS — conveyance at CATCHMENT grade (no 10% bank needed)' if r >= 2 else 'FAIL'}")
    if "fo2" in S:
        r2 = S["fo2"]["cq"] / S["fo2"]["s_drain"]
        # Codex #6: with the lateral SeepageFace inert and zero valley grade, fo2 has NO open
        # end -- the ungraded-pipe gate cannot bind (record: UNTESTED, not refuted)
        verdict = ("PASS — mound-driven flow to the open end" if r2 >= 2 else
                   "NOT EVALUABLE (no working outlet existed: inert lateral BC + zero-grade edge)")
        print(f"G-fo-pipe:  fo2 (ungraded valley) CQ_toe/S_drain = {r2:.2f} (gate >= 2)  -> {verdict}")
    if "fo4" in S and "fo1" in S:
        rc = S["fo4"]["cq"] / S["fo1"]["cq"]
        print(f"fo4 closed-face twin: CQ_toe = {S['fo4']['cq']:.4f} = {rc:.3f}x fo1 — "
              f"{'the seepage BC is IMMATERIAL (natural toe daylight carries it)' if rc >= 0.9 else 'the BC matters'}")
    if "fo5" in S and "fo1" in S:
        rk = S["fo5"]["cq"] / S["fo1"]["cq"]
        print(f"G-fo-regime: CQ(86.4)/CQ(864) = {rk:.3f} (gate <= 0.5)  -> "
              f"{'PASS' if rk <= 0.5 else 'FAIL'}")
    if "fo3" in S:
        print(f"fo3 baseline: q_edge = {S['fo3']['q_edge']:.3f} m3 (arrest context; no trench meter)")

    # ---- FO §7: the outfall toe drop (true free drainage at the channel end) ----
    if "fo6" in S:
        s6 = S["fo6"]
        ok_cq = s6["cq"] >= (S["fo1"]["cq"] if "fo1" in S else 0.515)
        ok_dd = s6["v_end_frac"] <= 0.3
        print(f"\nG-toe-free (fo6): CQ_toe = {s6['cq']:.4f} m3 (gate >= fo1 0.515: "
              f"{'PASS' if ok_cq else 'FAIL'})   drain-down: vessel ends at "
              f"{100*s6['v_end_frac']:.0f}% of its max (gate <= 30%: {'PASS' if ok_dd else 'FAIL'} "
              f"— fo1 stayed full)")
    if "fo7" in S:
        r7 = S["fo7"]["cq"] / S["fo7"]["s_drain"]
        print(f"G-fo-pipe (fo7, NOW EVALUABLE — a real open end exists): CQ_toe/S_drain = "
              f"{r7:.2f} (gate >= 2)  -> "
              f"{'PASS — mound-driven flow along a ZERO-grade channel to the open end' if r7 >= 2 else 'FAIL'}")
    if "fo9" in S and "fo6" in S:
        r9 = S["fo9"]["cq"] / S["fo6"]["cq"]
        print(f"G-toe-control (fo9, trench stops one row short): CQ = {S['fo9']['cq']:.4f} = "
              f"{r9:.3f}x fo6 (gate <= 0.1x)  -> {'PASS' if r9 <= 0.1 else 'FAIL'}")
    if "fo8" in S:
        print(f"fo8 baseline+drop: q_edge = {S['fo8']['q_edge']:.3f} m3, books context")


if __name__ == "__main__":
    main()
