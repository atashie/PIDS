#!/usr/bin/env python3
"""W0 reference-series extraction (represented-network plan rev. 3, §6 W0).

The banked unit-cell numbers in validation/sanity/ (FO, A2, B', RC records) were computed from the
4-D ParFlow summary npz files (``trench_<tag>.npz``: press/theta/vely_plane over every frame) that
live ONLY in the gitignored WSL run directories. The validation ladder (plan §5) needs the
TIME SERIES behind those numbers, not the fields. This script turns each summary into ONE small
npz of 1-D series + metadata, committed under ``validation/sanity/reference_series/``.

Rule (plan §1, last row): every series is produced by the SAME meter the binding record used --
``feature_analysis`` / ``fo_report`` / ``spike_a0_analyze`` functions are called, never
re-derived -- and the extracted end-values are checked against the banked scalars (``RUNS``) so a
drifted or wrong-file extraction is caught at extraction time.

Series (per run; all on the run's own frame axis ``times`` [d], volumes [m^3]):
  cum_rain      schedule-aware cumulative rain on the whole top surface
  W_soil        total subsurface water (corrected theta, dz-weighted)
  pond          surface store (max(psi_top, 0) summed)
  pond_trench   the same, over the trench columns only (the sump footprint, plan §3.4)
  edge_cum      cumulative overland exit over the downhill edge (fo: edge_sy; pad: all-column lane)
  vessel_V      trench drainable-storage RISE from t=0 (feature runs)          [fa.vessel_drainable_storage]
  vessel_S      trench mean saturation (feature runs)                           [fa.vessel_mean_saturation]
  cq_cum        cumulative metered delivery through the meter plane (metered runs) [fa.plane_flux_from_vely]
  intake_cum    vessel_V + cq_cum = net inflow into the vessel = the V1 standalone forcing
  edge_gap_cum / edge_trenchlane_cum / edge_monitor_cum   pad lanes (pad family)  [fa.lane_edge_flux]
  recharge      soil-moisture gain outside channel + drywell (rc family)         [fa.soil_recharge]

Run (WSL, from parflow/cases):
    python extract_reference_series.py --root /root/parflow-runs/trench_v1/summaries \
        [--root <another summaries dir>] --out ../../validation/sanity/reference_series
Then commit the npz files + MANIFEST.md it writes.
"""
import argparse
import datetime as _dt
import os

import numpy as np

import feature_analysis as fa
import fo_report as fr
import pad_geometry as pg
import spike_a0_analyze as sa

EXTRACTOR_VERSION = "1.0 (2026-09-23)"

SERIES_KEYS_COMMON = ("times", "cum_rain", "W_soil", "pond", "pond_trench", "edge_cum")

META_KEYS = (
    "x", "y", "z", "dx", "dy", "dz", "dz_scale", "L", "W", "H", "domain_h", "slope_x", "slope_y",
    "edge_sy", "n_man", "z_wt", "h_ext", "Ks", "porosity", "feat_Ks", "feat_porosity", "feat_box",
    "well_box", "feature_on", "trench_w", "trench_depth", "setback_cells", "eff_width",
    "trench_cols", "rate", "storm_dur", "t_end", "rain_schedule", "two_storm", "ic_psi",
    "toe_drop", "toe_rows", "pad_on", "pad_len", "berm_sy", "pad_sy", "gap_side", "gap_cols",
    "meter_jpair", "meter_delev", "fo_mode", "fo_closed", "well_on", "nogw", "precond",
    "zgrowth", "vely_mode", "substeps", "rec_precond", "phases_reached", "phases_complete",   # provenance (review W0-3)
)

# key -> (summary filename, meter family, banked end-values {name: (value, rel_tol)})
# Banked values are copied from the BINDING RECORDS (validation/sanity/*.md); the extraction must
# reproduce them or the manifest flags the run. Tolerances reflect the record's own print precision.
RUNS = {
    # ---- FO spike (fo_shallow_trench_spike__2026-07-07.md; §2 + §5) ----
    "fo1": ("trench_clay_feat_w0.3_td0.3_fo_sd0.6_g48x20x16.npz", "fo",
            {"cq": (0.515, 0.01), "s_drain": (0.116, 0.02)}),
    "fo6": ("trench_clay_feat_w0.3_td0.3_fo_toe0.35_sd0.6_g48x20x16.npz", "fo",
            {"cq": (2.838, 0.01)}),
    "fo7": ("trench_clay_feat_w0.3_td0.3_fo_sy0_toe0.35_g48x20x16.npz", "fo",
            {"cq": (1.450, 0.01), "cq_over_s_drain": (12.64, 0.01)}),
    "fo8": ("trench_clay_base_fo_toe0.35_sd0.6_g48x20x16.npz", "fo", {"q_edge": (3.456, 0.005)}),
    "fo9": ("trench_clay_feat_w0.3_sb1_td0.3_fo_toe0.35_sd0.6_g48x20x16.npz", "fo",
            {"cq": (0.0063, 0.10)}),
    # ---- FO-SS soil/storm battery (fo_soil_storm_battery__2026-07-08.md) -- series for W5/V2b ----
    "ss_clay_burst": ("trench_clay_feat_w0.3_td0.3_fo_toe0.35_sd0.15_rr2_g48x20x16.npz", "fo", {"cq": (2.6850, 0.005)}),
    "ss_clay_long": ("trench_clay_feat_w0.3_td0.3_fo_toe0.35_sd1.2_g48x20x16.npz", "fo", {"cq": (5.8667, 0.005)}),
    "ss_loam_ref": ("trench_loam_feat_w0.3_td0.3_fo_toe0.35_sd0.6_g48x20x16.npz", "fo", {"cq": (2.4828, 0.005)}),
    "ss_loam_burst": ("trench_loam_feat_w0.3_td0.3_fo_toe0.35_sd0.15_rr2_g48x20x16.npz", "fo", {"cq": (2.4641, 0.005)}),
    "ss_loam_long": ("trench_loam_feat_w0.3_td0.3_fo_toe0.35_sd1.2_pcSMG_g48x20x16.npz", "fo", {"cq": (5.5114, 0.005)}),
    "ss_loam_base": ("trench_loam_base_fo_toe0.35_sd0.6_g48x20x16.npz", "fo", {"q_edge": (2.983, 0.005)}),
    "ss_sand_ref": ("trench_sand_feat_w0.3_td0.3_fo_toe0.35_sd0.6_g48x20x16.npz", "fo", {"cq": (1.261, 0.005)}),
    "ss_sand_base": ("trench_sand_base_fo_toe0.35_sd0.6_g48x20x16.npz", "fo", {"q_edge": (1.406, 0.005)}),
    # ---- A2 conveyance battery (a2_conveyance_battery__2026-07-05.md §1) ----
    "a2_base": ("trench_clay_base_pad_ps0.1_sd0.6_g48x24x16.npz", "pad",
                {"q_gap": (3.708, 0.005)}),
    "a2_ks8.64": ("trench_clay_feat_w0.3_sb1_ks8.64_pad_ps0.1_sd0.6_g48x24x16.npz", "pad",
                  {"cq": (0.038, 0.03)}),
    "a2_ks86.4": ("trench_clay_feat_w0.3_sb1_ks86.4_pad_ps0.1_sd0.6_g48x24x16.npz", "pad",
                  {"cq": (0.208, 0.01)}),
    "a2_ks864": ("trench_clay_feat_w0.3_sb1_pad_ps0.1_sd0.6_g48x24x16.npz", "pad",
                 {"cq": (1.654, 0.005), "s_drain": (0.230, 0.02), "q_gap": (1.850, 0.005)}),
    "a2_ks8640": ("trench_clay_feat_w0.3_sb1_ks8640_pad_ps0.1_sd0.6_g48x24x16.npz", "pad",
                  {"cq": (3.087, 0.005), "q_gap": (0.417, 0.02)}),
    "a2_sb3_amp864": ("trench_clay_feat_w0.3_sb3_pad_ps0.1_sd0.6_g48x24x16.npz", "pad",
                      {"cq": (0.0028, 0.20), "q_gap": (3.485, 0.005), "s_drain": (0.210, 0.02)}),
    # ---- B0'/B1' pad batteries (bprime_pad_batteries__2026-07-07.md §2) ----
    "bp0_clay_amp8.64": ("trench_clay_feat_w0.3_sb3_ks8.64_pad_ps0.1_sd0.6_g48x24x16.npz", "pad",
                         {"q_gap": (3.491, 0.005), "s_drain": (0.210, 0.02)}),
    "bp0_loam_base": ("trench_loam_base_pad_ps0.1_sd0.6_g48x24x16.npz", "pad",
                      {"q_gap": (3.190, 0.005)}),
    "bp0_loam_amp86.4": ("trench_loam_feat_w0.3_sb3_ks86.4_pad_ps0.1_sd0.6_g48x24x16.npz", "pad",
                         {"q_gap": (3.027, 0.005), "s_drain": (0.210, 0.02)}),
    "bp0_loam_amp864": ("trench_loam_feat_w0.3_sb3_pad_ps0.1_sd0.6_g48x24x16.npz", "pad",
                        {"q_gap": (3.029, 0.005), "s_drain": (0.210, 0.02)}),
    "bp1_loam_open": ("trench_loam_feat_w0.3_sb1_pad_ps0.1_sd0.6_g48x24x16.npz", "pad",
                      {"cq": (1.4611, 0.005), "q_gap": (1.582, 0.005), "s_drain": (0.230, 0.02)}),
    "bp1_cap_feat": ("trench_clay_feat_w0.3_sb1_pad_ps0.1_sd0.06_g48x24x16.npz", "pad",
                     {"cq": (0.0181, 0.05)}),
    "bp1_cap_base": ("trench_clay_base_pad_ps0.1_sd0.06_g48x24x16.npz", "pad",
                     {"q_gap": (0.226, 0.02)}),
    "bp1_burst_feat": ("trench_clay_feat_w0.3_sb1_pad_ps0.1_sd0.075_rr2_g48x24x16.npz", "pad",
                       {"cq": (0.2576, 0.005), "q_gap": (1.374, 0.005)}),
    "bp1_burst_base": ("trench_clay_base_pad_ps0.1_sd0.075_rr2_g48x24x16.npz", "pad",
                       {"q_gap": (1.812, 0.005)}),
    "bp1_wt_open": ("trench_clay_feat_w0.3_sb1_pad_ps0.1_sd1.2_g48x24x16.npz", "pad",
                    {"cq": (3.4578, 0.005), "q_gap": (3.874, 0.005)}),
    "bp1_wt_amp": ("trench_clay_feat_w0.3_sb3_pad_ps0.1_sd1.2_g48x24x16.npz", "pad",
                   {"cq": (0.0040, 0.20), "q_gap": (7.305, 0.005)}),
    "bp1_wt_base": ("trench_clay_base_pad_ps0.1_sd1.2_g48x24x16.npz", "pad",
                    {"q_gap": (7.543, 0.005)}),
    "bp1_2s_open": ("trench_clay_feat_w0.3_sb1_pad_ps0.1_2storm_g48x24x16.npz", "pad",
                    {"cq": (1.6572, 0.005), "q_gap": (1.849, 0.005)}),
    "bp1_2s_amp": ("trench_clay_feat_w0.3_sb3_pad_ps0.1_2storm_g48x24x16.npz", "pad",
                   {"cq": (0.0032, 0.20), "q_gap": (3.481, 0.005)}),
    # books-REJECTED in the record (§4: 9.4 % closure); extracted for reference only, never a target
    "bp1_2s_base_REJECTED": ("trench_clay_base_pad_ps0.1_2storm_tol1e-5_g48x24x16.npz", "pad", {}),
    # ---- RC coupled recharge (coupled_recharge_dry_wet__2026-07-08.md §2) ----
    "rc_clay_dry_ref": (fr.RC_RUNS["clay_dry_ref"], "rc", {"recharge_end": (2.7702, 0.005), "q_edge": (0.805, 0.01)}),
    "rc_clay_dry_long": (fr.RC_RUNS["clay_dry_long"], "rc", {"recharge_end": (4.6180, 0.005), "q_edge": (2.545, 0.01)}),
    "rc_clay_wet_ref": (fr.RC_RUNS["clay_wet_ref"], "rc", {"recharge_end": (2.2541, 0.005), "q_edge": (1.321, 0.01)}),
    "rc_clay_wet_long": (fr.RC_RUNS["clay_wet_long"], "rc", {"recharge_end": (3.7057, 0.005), "q_edge": (3.446, 0.01)}),
    "rc_loam_dry_ref": (fr.RC_RUNS["loam_dry_ref"], "rc", {"recharge_end": (3.4282, 0.005), "q_edge": (0.131, 0.02)}),
    "rc_loam_dry_long": (fr.RC_RUNS["loam_dry_long"], "rc", {"recharge_end": (6.5057, 0.005), "q_edge": (0.647, 0.01)}),
    "rc_loam_wet_ref": (fr.RC_RUNS["loam_wet_ref"], "rc", {"recharge_end": (3.3921, 0.005), "q_edge": (0.169, 0.02)}),
    "rc_loam_wet_long": (fr.RC_RUNS["loam_wet_long"], "rc", {"recharge_end": (6.2267, 0.005), "q_edge": (0.927, 0.01)}),
    "rc_clay_dry_ctl": (fr.RC_RUNS["clay_dry_ctl"], "rc", {"recharge_end": (1.8730, 0.005), "q_edge": (1.694, 0.01)}),
    "rc_clay_wet_ctl": (fr.RC_RUNS["clay_wet_ctl"], "rc", {"recharge_end": (1.4765, 0.005), "q_edge": (2.088, 0.01)}),
    "rc_loam_dry_ctl": (fr.RC_RUNS["loam_dry_ctl"], "rc", {"recharge_end": (2.6410, 0.005), "q_edge": (0.948, 0.01)}),
    "rc_loam_wet_ctl": (fr.RC_RUNS["loam_wet_ctl"], "rc", {"recharge_end": (2.4740, 0.005), "q_edge": (1.111, 0.01)}),
}


# ---------------------------------------------------------------------------
# extraction
# ---------------------------------------------------------------------------
def _sched(npz):
    if "rain_schedule" in npz and np.asarray(npz["rain_schedule"]).size:
        return np.asarray(npz["rain_schedule"], float)
    return None


def _has(npz, key):
    return key in npz and np.asarray(npz[key]).size > 0


def extract(npz, family):
    """One run's 1-D series + scalars from a summary npz dict (fa.load output or equivalent)."""
    if family not in ("fo", "pad", "rc"):
        raise ValueError(f"unknown family {family!r}")
    base = fa.analyze_run(npz)                       # partition + STALL flag (the record's rule)
    times = np.asarray(npz["times"], float)
    press = np.asarray(npz["press"], float)
    dx, dy, dz = (fa._f(npz, k) for k in ("dx", "dy", "dz"))
    dzs = np.asarray(npz["dz_scale"], float)
    nman = fa._f(npz, "n_man")
    nx, ny = np.asarray(npz["x"]).size, np.asarray(npz["y"]).size
    trench = np.asarray(npz["trench_cols"], int) if _has(npz, "trench_cols") else np.array([], int)
    feature_on = bool(np.asarray(npz["feature_on"]))
    sched = _sched(npz)
    rate, sd = fa._f(npz, "rate"), fa._f(npz, "storm_dur")

    s = {"family": family, "times": times, "n_frames": int(times.size), "stalled": bool(base["stalled"])}
    s["cum_rain"] = fa.cum_rain_series(times, nx * dx * ny * dy, rate, sd, sched)
    th = fa.corrected_theta(npz)
    s["W_soil"] = (th.sum(axis=(2, 3)) * dzs[None, :]).sum(axis=1) * (dx * dy * dz)
    d_top = np.maximum(press[:, -1, :, :], 0.0)
    s["pond"] = d_top.sum(axis=(1, 2)) * (dx * dy)
    s["pond_trench"] = (d_top[:, :, trench].sum(axis=(1, 2)) * (dx * dy) if trench.size
                        else np.zeros_like(times))

    # ---- the downhill overland exit, with the slope the record used for that construction ----
    if family == "pad":
        sy = (fa._f(npz, "pad_sy") if ("pad_sy" in npz and bool(np.asarray(npz["pad_on"])))
              else fa._f(npz, "slope_y"))
        gap = np.asarray(npz["gap_cols"], int)
        monitor = pg.monitor_cols(nx, gap, trench)
        s["edge_gap_cum"] = fa.lane_edge_flux(times, press, gap, sy, nman, dx)
        s["edge_trenchlane_cum"] = (fa.lane_edge_flux(times, press, trench, sy, nman, dx) if trench.size
                                    else np.zeros_like(times))
        s["edge_monitor_cum"] = fa.lane_edge_flux(times, press, monitor, sy, nman, dx)
        s["edge_cum"] = fa.lane_edge_flux(times, press, np.arange(nx), sy, nman, dx)
        s["q_gap"] = float(s["edge_gap_cum"][-1])
        s["meter"] = "pad_meter_jpair"
    else:
        sy = fa._f(npz, "slope_y")
        edge_sy = fa._f(npz, "edge_sy") if "edge_sy" in npz else sy
        s["edge_cum"] = (fa.overland_edge_flux(times, press, edge_sy, nman, dx) if edge_sy > 0
                         else np.zeros_like(times))
        s["meter"] = "fo_last_interior_face"
    s["q_edge"] = float(s["edge_cum"][-1])

    # ---- vessel storage / saturation (feature runs) ----
    if feature_on:
        if family == "pad":
            mask, _pad_mask, layer_vol = sa.vessel_masks(npz)
        else:
            mask, layer_vol = fr._vessel_mask(npz)
        V, s["s_drain"] = fa.vessel_drainable_storage(npz["theta"], mask, layer_vol)
        s["vessel_V"] = V
        s["t_fill"] = float(fa.fill_time(times, V))
        por_f = fa._f(npz, "feat_porosity") if "feat_porosity" in npz else fa.FEAT_POROSITY_LEGACY
        s["vessel_S"] = np.array([fa.vessel_mean_saturation(th[t], mask, por_f) for t in range(times.size)])

    # ---- metered delivery (ParFlow's own vely at the meter plane, trench columns) ----
    vmode = str(np.asarray(npz["vely_mode"])) if "vely_mode" in npz else "off"
    if feature_on and trench.size and vmode in ("faces", "cells") and _has(npz, "vely_plane"):
        vp = np.asarray(npz["vely_plane"], float)[:, :, trench]
        s["cq_cum"] = fa.plane_flux_from_vely(times, vp, dx, dz, dzs)
        s["cq"] = float(s["cq_cum"][-1])
        s["intake_cum"] = s["vessel_V"] + s["cq_cum"]
        if s.get("s_drain", 0.0) > 0:
            s["cq_over_s_drain"] = s["cq"] / s["s_drain"]

    # ---- soil recharge outside channel + drywell (rc family) ----
    if family == "rc":
        x, y, z = (np.asarray(npz[k], float) for k in ("x", "y", "z"))
        layer_vol = dx * dy * dz * dzs
        boxes = [np.asarray(npz["feat_box"], float)]
        if "well_box" in npz and bool(np.asarray(npz.get("well_on", False))):
            boxes.append(np.asarray(npz["well_box"], float))
        s["recharge"], _ = fa.soil_recharge(th, x, y, z, layer_vol, boxes)
        s["recharge_end"] = float(s["recharge"][-1])
    s["_meta"] = collect_meta(npz)
    return s


# ---------------------------------------------------------------------------
# file I/O + banked check
# ---------------------------------------------------------------------------
def _np_meta(v):
    a = np.asarray(v)
    if a.dtype.kind in ("U", "S", "O"):
        return np.asarray(str(a) if a.ndim == 0 else [str(e) for e in a.ravel()])
    return a


def write_series(path, s, source):
    """Write one run's series/scalars/metadata as a compressed npz (no pickles)."""
    out = {}
    for k, v in s.items():
        if k == "_meta":
            continue
        if k in ("family", "meter"):
            out[k] = np.asarray(str(v))
        elif k == "stalled":
            out[k] = np.asarray(bool(v))
        else:
            out[k] = np.asarray(v, float)
    out["meta_source"] = np.asarray(str(source))
    out["meta_extracted_utc"] = np.asarray(_dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
    out["meta_extractor_version"] = np.asarray(EXTRACTOR_VERSION)
    npz_meta = s.get("_meta", {})
    for k, v in npz_meta.items():
        out[f"meta_{k}"] = _np_meta(v)
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    np.savez_compressed(path, **out)
    return path


def collect_meta(npz):
    return {k: npz[k] for k in META_KEYS if k in npz}


def compare_banked(extracted, banked, tol):
    rel = abs(extracted - banked) / max(abs(banked), 1e-12)
    return (rel <= tol, rel)


def find_summary(fn, roots):
    for r in roots:
        p = os.path.join(r, fn)
        if os.path.exists(p):
            return p
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", action="append", required=True, help="summaries dir (repeatable)")
    ap.add_argument("--out", required=True, help="output dir (validation/sanity/reference_series)")
    ap.add_argument("--only", default="", help="comma list of RUNS keys (default: all)")
    args = ap.parse_args()
    keys = [k for k in args.only.split(",") if k] or list(RUNS)
    os.makedirs(args.out, exist_ok=True)
    lines = ["# Reference series manifest (W0, represented-network plan rev. 3)", "",
             f"Extractor {EXTRACTOR_VERSION}; roots: {', '.join(args.root)}", "",
             "| key | source | frames | stalled | lever | extracted vs banked | status |", "|---|---|---|---|---|---|---|"]
    n_ok = n_bad = n_missing = 0
    for k in keys:
        fn, fam, banked = RUNS[k]
        p = find_summary(fn, args.root)
        if p is None:
            lines.append(f"| {k} | {fn} | — | — | — | — | MISSING (rerun deck) |")
            n_missing += 1
            print(f"[missing] {k}: {fn}")
            continue
        npz = fa.load(p)
        s = extract(npz, fam)
        write_series(os.path.join(args.out, f"{k}.npz"), s, source=fn)
        checks, ok_all = [], True
        for name, (val, tol) in banked.items():
            if name not in s:
                checks.append(f"{name}: n/a")
                ok_all = False
                continue
            ok, rel = compare_banked(float(s[name]), val, tol)
            ok_all &= ok
            checks.append(f"{name} {float(s[name]):.4g} vs {val:.4g} ({100*rel:.2f} %{'' if ok else ' !'})")
        status = ("STALLED" if s["stalled"] else ("OK" if ok_all else "MISMATCH"))
        n_ok += status == "OK"
        n_bad += status != "OK"
        meta = s.get("_meta", {})
        lever = (f"ss{int(np.asarray(meta['substeps']))}" if "substeps" in meta else "n/a (pre-2026-09-23 deck)")
        pc = str(np.asarray(meta["precond"])) if "precond" in meta else ""
        lever += f" {pc}" if pc and pc != "PFMG" else ""
        lines.append(f"| {k} | {fn} | {s['n_frames']} | {s['stalled']} | {lever} | {'; '.join(checks) or '—'} | {status} |")
        print(f"[{status:8s}] {k}: {'; '.join(checks) or 'series only'}")
    lines += ["", f"OK {n_ok} · not-OK {n_bad} · missing {n_missing}. A MISMATCH means the summary on disk is "
              "not the realization the record banked (e.g. a stalled or re-run twin) -- do not commit it "
              "silently; note it here."]
    with open(os.path.join(args.out, "MANIFEST.md"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print(f"\nwrote {args.out}/MANIFEST.md  (OK {n_ok}, not-OK {n_bad}, missing {n_missing})")


if __name__ == "__main__":
    main()
