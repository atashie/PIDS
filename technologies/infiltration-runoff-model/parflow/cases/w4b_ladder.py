#!/usr/bin/env python3
"""W4b-1 gates (docs/plans/2026-09-28-W4b-coupled-ladder-prereg.md, FINAL 2026-09-28): the coupled ladder on the
reference boxes at host DX 0.25 m -- B0a (builder equivalence at the references' own 0.0625 m), B0b (the boxes at
0.25 m, monolithic; chunked = the V2/V3 matched controls), V2 (clay amputated trench), V2b (loam amputated trench,
the entry gate), V3 (fo6 toe drop, clay). Serial, native ParFlow. Each run in its own directory under --out;
<gate>.json holds the registered numbers, <gate>[_<variant>].npz the series and final fields.

    PARFLOW_DIR=~/parflow/install ../../.venv/bin/python w4b_ladder.py --gates B0a,B0b,V2,V2b,V3
"""
import argparse
import json
import os
import shutil
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "network")))
import pf_logs                                                    # noqa: E402
import feature_analysis as fa                                     # noqa: E402  (the references' own meters, B0a)
import g0_profiles                                                # noqa: E402
import pad_geometry                                               # noqa: E402
from pids_network.sidecar import parflow_host as ph               # noqa: E402
from pids_network.sidecar.coupler import Coupler, stop_rule as Coupler_stop_rule   # noqa: E402
from pids_network.sidecar.interface_stability import oscillation_metrics   # noqa: E402  (W4b-1d D1)
from pids_network import Segment, Network, Blocked, FreeOutfall  # noqa: E402

# ---- the registered construction (prereg §2) ---------------------------------------------------------------
RATE, STORM, REC = 0.5, 0.6, 0.3                                  # the references' storm: 0.5 m/d x 0.6 d + 0.3 d
T_END = STORM + REC
Z_WT = 0.35                                                       # hydrostatic water table above z_lower (every reference here)
DT_STORM, DT_REC = ph.rnd(1 / 288), ph.rnd(1 / 48)                # nominal chunk: 5 min raining, 30 min dry
POLICY = dict(p_trip=-10.0, scales=(1.0, 0.5, 0.0))               # the W4a rejection ladder
D_S = 0.05                                                        # the pit rim while the drain takes the pond; 0 once capped
K_F = 864.0                                                       # the fill
N_SUB, R_OUT = 96, 0.5                                            # sub-model nodes (first cell <= 2 mm), the ring distance
PAD = dict(pad_len=0.6, berm_sy=0.05, pad_sy=0.1, gap_side="left")   # the A2/B' construction (_pad_ps0.1)
SUMP_COL = 6                                                      # the apex column at DX 0.25 (x 1.5-1.75; D3)
SUMP_ROWS = tuple(range(19))                                      # the catchment rows (prereg §0.1-3)
EXIT = (19, SUMP_COL)                                             # the exit cell beyond the line (diversion / toe)
KERNEL_COLS, RING_COLS, RING_1M_COLS = (5, 6, 7), (4, 8), (2, 10)
# W4b-2 §2.4: the RC box's fill -- the channel's 5 cells (0.3125 m), the drywell's 43 (2.6875 m) under row 19, its junction,
# its slices' kernel / weights / ring and the soil-contact share of the equal-area cylinder's wall (the y = W face is closed)
RC_D, RC_DW_D, RC_LV, RC_AV = 0.3125, 2.6875, 1.5, 0.25 * 0.2
RC_DW_KERNEL, RC_DW_WEIGHTS = ((19, 5), (19, 7), (18, 6)), (0.2, 0.2, 0.25)
RC_DW_RING = ((19, 4), (19, 8), (18, 5), (18, 7), (17, 5), (17, 6), (17, 7))
RC_F_WALL = (0.2 + 0.2 + 0.25) / (2 * np.pi * np.sqrt(RC_AV / np.pi))
# W4b-1f §2.3: the contour plane's sump line (column 5 = x 1.25-1.50), kernel, ring, the receiving column, the fill depth
CONTOUR_SUMP_COL, CONTOUR_KERNEL_COLS, CONTOUR_RING_COLS, CONTOUR_EXIT_COL, CONTOUR_D = 5, (4, 5, 6), (3, 7), 6, 0.6225
REF = dict(                                                       # banked targets (validation/sanity/reference_series; prereg §4)
    b0a_q_gap_banked=3.708, b0a_q_gap_series=3.7045, b0a_q_edge_banked=3.456, b0a_q_edge_series=3.4563,
    v2_s_drain=0.210, v2_dq_ref=(0.2170, 0.2234), v2_band=(0.189, 0.231),
    v2b_s_drain=0.210, v2b_arrest_ref=0.16, v2b_band=(0.157, 0.167),
    v3_s_drain=0.114, v3_cq=2.838, v3_band=(2.27, 3.40), v3_plateau=(0.59, 0.89))


def rain_of(t):
    return RATE if t < STORM - 1e-9 else 0.0


# ---- W4b-2 B1 (prereg 2026-10-05 §4): a rain schedule of disjoint pulses ((t0, t1, rate), ...) ------------------------
SINGLE = ((0.0, STORM, RATE),)                                    # the references' storm as a schedule


def rain_fn(schedule):
    """t -> the rain rate [m/d]: pulse (t0, t1, r) is on for t0 - 1e-9 <= t < t1 - 1e-9 (SINGLE equals `rain_of` for t >= 0)."""
    sched = tuple((float(a), float(b), float(r)) for a, b, r in schedule)
    for (a0, b0, _r0), (a1, _b1, _r1) in zip(sched, sched[1:]):
        if a1 < b0 - 1e-12:
            raise ValueError("rain pulses must be sorted and disjoint")

    def f(t):
        for a, b, r in sched:
            if a - 1e-9 <= t < b - 1e-9:
                return r
        return 0.0
    return f


def schedule_switches(schedule, extra=()):
    """Every pulse edge after t = 0 and the `extra` registered boundaries, sorted and unique (the coupler's switch_times)."""
    return sorted({float(x) for a, b, _r in schedule for x in (a, b) if x > 1e-12} | {float(x) for x in extra})


def schedule_depth(schedule):
    """The rain depth [m] of a schedule."""
    return float(sum((float(b) - float(a)) * float(r) for a, b, r in schedule))


def schedule_end(schedule):
    """The last raining instant (the storm/recession split of the diagnostics)."""
    return float(max(float(b) for _a, b, r in schedule if float(r) > 0))


def top_storage(cfg, press, satur, cells):
    """W4b-2 B4: ParFlow's storage terms (phi S + Ss S p) V summed over the TOP-layer cells `cells` (j, i) [m^3]; satur None
    = van Genuchten of `press` (the initial state)."""
    satur = ph.saturation_of_pressure(cfg, press) if satur is None else satur
    phi, k, vol = ph.vg_of(cfg).theta_s, cfg.nz - 1, cfg.dx * cfg.dy * float(cfg.thick[0])
    return float(sum((satur[k, j, i] * phi + ph.SS * satur[k, j, i] * press[k, j, i]) * vol for (j, i) in cells))


def a3_profile():
    """The A3-like skin at H = 1 m (D2 sensitivity): 2 mm top, growth 1.5, capped, NZ 16."""
    return g0_profiles.dz_profile(t_top=0.002, g=1.5, dz_max=0.3, H=1.0, NZ=16)


def box(kind, soil, dx, sumps=False, liner=True, skin=False, velocities=False):
    """The reference box as a HostConfig: kind 'pad' (3 x 4.8 m, the A0 strips, closed faces) or 'fo' (3 x 4 m,
    SeepageFace toe face, 0.35 m toe drop); uniform 62.5 mm layers (D2) or the A3-like skin."""
    nx = int(round(3.0 / dx))
    thick = a3_profile() if skin else [0.0625] * 16
    if kind == "contour":                                         # W4b-1f §2.3: the contour plane (3 x 2 m, the trench across it)
        if sumps and abs(dx - 0.25) > 1e-12:
            raise ValueError("the contour sump line is defined at DX 0.25")
        cells = tuple((j, CONTOUR_SUMP_COL) for j in range(10)) if sumps else ()
        return ph.HostConfig(soil=soil, nx=nx, ny=10, nz=16, L=3.0, W=2.0, H=1.0, thick=thick, tfg=True, sump_cells=cells,
                             liner=liner, band_depth=(thick[0], CONTOUR_D), velocities=velocities, contour=0.02)
    if kind in ("rc", "rc_fo"):                                     # W4b-2 §2.4: the RC box (3 m deep, NZ 48) and its free-outlet control
        if sumps and abs(dx - 0.25) > 1e-12:
            raise ValueError("the sump line is defined at DX 0.25")
        cells = tuple((j, SUMP_COL) for j in SUMP_ROWS) if sumps else ()
        kw = dict(tfg=False, y_upper="flux0") if kind == "rc" else dict(tfg=True, y_upper="seepage", toe_drop=0.35)
        return ph.HostConfig(soil=soil, nx=nx, ny=20, nz=48, L=3.0, W=4.0, H=3.0, thick=[0.0625] * 48, sump_cells=cells, liner=liner,
                             band_depth=(0.0625, RC_D), velocities=velocities, **kw)
    if kind in ("pad", "pad_open"):                                 # W4b-2 B2: the open trench is on the same host
        ny, W, kw = 24, 4.8, dict(pad=dict(PAD), y_upper="flux0")
    else:
        ny, W, kw = 20, 4.0, dict(y_upper="seepage", toe_drop=0.35)
    if sumps and abs(dx - 0.25) > 1e-12:
        raise ValueError("the sump line is defined at DX 0.25")
    cells = tuple((j, SUMP_COL) for j in SUMP_ROWS) if sumps else ()
    depth = 0.65 if kind in ("pad", "pad_open") else 0.30
    return ph.HostConfig(soil=soil, nx=nx, ny=ny, nz=16, L=3.0, W=W, H=1.0, thick=thick, tfg=True, sump_cells=cells,
                         liner=liner, band_depth=(thick[0], depth), velocities=velocities, **kw)


def lanes(cfg, kind):
    """Edge-row lanes by column: the spillway gap (pad), the trench lane, the rest; the whole row for FO; the contour
    plane's x = L edge by row (one lane)."""
    if kind == "contour":
        return dict(all=list(range(cfg.ny)))
    if kind in ("pad", "pad_open"):
        gap = [int(i) for i in cfg.geo["gap_cols"]]
        trench = [int(i) for i in pad_geometry.cols_in(1.35, 1.65, cfg.nx, cfg.dx)] if cfg.nx == 48 else [SUMP_COL]
        rest = [i for i in range(cfg.nx) if i not in gap and i not in trench]
        return dict(gap=gap, trench=trench, monitor=rest, all=list(range(cfg.nx)))
    return dict(all=list(range(cfg.nx)), trench=[SUMP_COL])


def fresh(d):
    shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    return d


def dump(out, gate, data):
    with open(os.path.join(out, f"{gate}.json"), "w") as f:
        json.dump(data, f, indent=1, default=float)
    flat = {k: v for k, v in data.items() if not isinstance(v, (list, dict))}
    print(f"[{gate}] " + json.dumps(flat, default=float), flush=True)


def load(out, gate):
    p = os.path.join(out, f"{gate}.json")
    return json.load(open(p)) if os.path.exists(p) else None


# ---- W4b-1b (prereg 2026-09-29 §2.2, §3 C1–C3): the convergence set under the layer mapping ------------------
LEVELS_1B = (("L1", 1.0, 1.0 / 64), ("L2", 0.5, 1.0 / 64), ("L4", 0.25, 1.0 / 64), ("L1s128", 1.0, 1.0 / 128))
RUNGS_1B = {"V2": ("pad", "clay", 0.210), "V2b": ("pad", "loam", 0.210), "V3": ("fo", "clay", 0.114)}
C1_KEYS = ("V_storm_end_m3", "dS_network_m3", "exchange_wet_m3", "exchange_dry_m3", "pending_m3", "runoff_m3")


def gate_W4b1b(out, rungs=("V2", "V2b", "V3"), levels=None):
    """One json per rung (`W4b1b_<rung>.json`): parallel rung processes must not overwrite each other (they did on
    2026-09-29 with a shared file; the archives were complete and the summaries were rebuilt with `summarize_w4b1b`)."""
    log = lambda m: print(m, flush=True)
    levels = levels or [l[0] for l in LEVELS_1B]
    for rung in rungs:
        kind, soil, S = RUNGS_1B[rung]
        res = load(out, f"W4b1b_{rung}") or {}
        for tag, refine, frac in LEVELS_1B:
            if tag not in levels or tag in res:
                continue
            res[tag] = pair(out, f"{rung}_{tag}", box(kind, soil, 0.25, sumps=True, velocities=True), kind, S, log,
                            refine=refine, submodel_dt_frac=frac, mapping="layers")
            dump(out, f"W4b1b_{rung}", res)
        if rung == "V2" and "L1_unlined" in levels and "L1_unlined" not in res:
            res["L1_unlined"] = pair(out, "V2_L1_unlined", box(kind, soil, 0.25, sumps=True, liner=False, velocities=True), kind, S, log,
                                     refine=1.0, submodel_dt_frac=1.0 / 64, mapping="layers")
            dump(out, f"W4b1b_{rung}", res)
        res["C1"] = evaluate_c1(res)
        dump(out, f"W4b1b_{rung}", res)
    return {r: load(out, f"W4b1b_{r}") for r in rungs}


def summarize_pair_from_archive(out, tag, kind, S_drain):
    """Rebuild a coupled/control pair's summary from its archives alone (`<tag>/coupled.npz`, `<tag>_ctl/control.npz`):
    every number the record cites, derived from the rows and the coupler series -- the C1 quantities, the deltas, the
    wall splits, the standing diagnostics and the C3 column balance."""
    z = np.load(os.path.join(out, tag, "coupled.npz"), allow_pickle=True)
    zc = np.load(os.path.join(out, tag + "_ctl", "control.npz"), allow_pickle=True)
    rows, rc = json.loads(str(z["rows"])), json.loads(str(zc["rows"]))
    L = json.loads(str(z["coupler_ledger"])); H = json.loads(str(z["ledger"])); Hc = json.loads(str(zc["ledger"]))
    t = z["times"]; dts = np.diff(t); m_s = t[1:] <= STORM + 1e-9
    V = z["V_seg"]; Vtot = V.sum(axis=1); i6 = int(np.argmin(np.abs(t - STORM)))
    Vmax = float(L["dS_network"]) if False else None
    cfg = box(kind, "clay", 0.25, sumps=True)                  # geometry only (lanes, area, sump cells)
    ln = lanes(cfg, kind)
    n_seg = V.shape[1]
    V_max_total = S_drain
    c = dict(chunks=len(rows), chunk_min_d=float(dts.min()), chunk_max_d=float(dts.max()), retried=H["retried"], rejected=L["rejected"],
             trips_accepted=L["trips_accepted"], over_pond_on_trip_m3=L["over_pond_on_trip"], p_top_min_sump=H["p_top_min_sump"],
             dry_out=H["dry_out"], pond_peak_m=float(max(max(r["pond_sump"]) for r in rows)), pond_sump_end_m3=float(z["pond_sump"][-1]),
             resid_over_rain=L["resid"] / L["rain"], host_resid_over_rain=H["resid"] / L["rain"], host_resid_ss_over_rain=H["resid_ss"] / L["rain"],
             host_dump_retries=int(H.get("dump_retries", 0)),
             ledger_gap_m3=abs(L["resid"] - H["resid"]), rain_err_m3=L["rain"] - RATE * STORM * cfg.L * cfg.W, rain_m3=L["rain"],
             dS_network_m3=L["dS_network"], V_max_total_m3=V_max_total, network_fill=L["dS_network"] / V_max_total,
             V_storm_end_m3=float(Vtot[i6]), V_max_frac_peak=float(Vtot.max() / V_max_total),
             Q_outlet_m3=L["Q_outlet"], spill_m3=L["spill"], return_m3=L["return"], pending_m3=L["pending"],
             exchange_m3=L["exchange"], exchange_wet_m3=L["exchange_wet"], exchange_dry_m3=L["exchange_dry"], far_field_m3=L["far_field"],
             exchange_wet_storm_m3=float((z["exchange_wet"][1:] * dts)[m_s].sum()), exchange_dry_storm_m3=float((z["exchange_dry"][1:] * dts)[m_s].sum()),
             exchange_wet_rec_m3=float((z["exchange_wet"][1:] * dts)[~m_s].sum()), exchange_dry_rec_m3=float((z["exchange_dry"][1:] * dts)[~m_s].sum()),
             exchange_proposed_m3=L["exchange_proposed"], exchange_gap_m3=L["exchange_gap"], exchange_gap_after_m3=L["exchange_gap_after"],
             exchange_gap_over_exchange=L["exchange_gap"] / max(abs(L["exchange"]), 1e-30), exchange_gap_after_over_exchange=L["exchange_gap_after"] / max(abs(L["exchange"]), 1e-30),
             submodel_closure_max_over_chunks=float(np.nanmax(z["seg_closure"])) if "seg_closure" in z.files else float("nan"),
             dS_sump_soil_m3=H["dS_sump_soil"], dS_host_m3=L["dS_host"], runoff_m3=L["runoff_out"], wall_s=H["wall_s"],
             t_end_host=float(rows[-1]["t0"] + rows[-1]["dt"]), t_end_coupler=float(t[-1]))
    for lane, cols in ln.items():
        c[f"{lane}_m3"] = ph.lane_sum(rows, cols)
    if kind == "fo":
        c["vessel_fill_end"] = float(Vtot[-1] / V_max_total); c["vessel_fill_storm_end"] = float(Vtot[i6] / V_max_total)
        c.update(fo_quantities(t, V, z["outlet_vol"], S_drain))
    if "picard_iters" in z.files and z["picard_iters"].size > 1:
        c.update(picard_iters_mean=float(z["picard_iters"][1:].mean()), picard_change_max=float(z["picard_change"][1:].max()),
                 picard_shift_max=float(z["picard_shift"][1:].max()),
                 picard_unconverged=int((z["picard_change"][1:] > 0.02).sum()), picard_at_limit=int((z["picard_iters"][1:] >= 3).sum()))
    # the wall exchange's gross sign split and chunk-to-chunk sign flips in the recession (Codex W4b-1c review finding 3)
    wv = z["exchange_wet"][1:] * dts; rec = ~m_s
    c.update(wet_rec_gross_loss_m3=float(wv[rec & (wv > 0)].sum()), wet_rec_gross_gain_m3=float(-wv[rec & (wv < 0)].sum()),
             wet_rec_sign_flips=int((np.diff(np.sign(wv[rec])) != 0).sum()), wet_rec_chunks=int(rec.sum()))
    c["recession_oscillation"] = osc_metrics(t, z["exchange_wet"])                      # W4b-1d D1 metrics (prereg §2.1, §2.6)
    # Codex W4b-1d review (2026-09-30) findings 2 and 3, reported without a claim: the registered dS_network_m3 is the
    # coupler's whole-run ledger (= the end inventory on an initially empty chain) and gap_m3 the whole-run runoff -- the
    # recession's OWN storage change (V at the end minus V at rain-off), the storm's, and the captured (the volumes
    # handed to the network plus the final pending), returned and spilled volumes are reported beside them
    infl = z["network_inflow"][1:]
    c.update(V_rec_end_m3=float(Vtot[-1]), dV_storm_m3=float(Vtot[i6] - Vtot[0]), dV_rec_m3=float(Vtot[-1] - Vtot[i6]),
             capture_m3=float(infl.sum() + L["pending"]), capture_storm_m3=float(infl[m_s].sum()), capture_rec_m3=float(infl[~m_s].sum()))
    if "fb_iters" in z.files and z["fb_iters"].size > 1 and z["fb_iters"][1:].max() > 0:
        n_ch, n_rest, n_halv = len(t) - 1, int(z["fb_host_restores"][1:].sum()), int(z["fb_halvings"][1:].sum())
        c.update(feedback_iters_mean=float(z["fb_iters"][1:].mean()), feedback_iters_max=int(z["fb_iters"][1:].max()),
                 feedback_flagged=int(z["fb_flag"][1:].sum()), feedback_flagged_rec=int(z["fb_flag"][1:][~m_s].sum()),
                 feedback_halvings=n_halv, feedback_host_restores=n_rest,
                 feedback_resid_max=float(z["fb_resid"][1:].max()))
        # finding 7: fb_iters counts the RETAINED attempt only; the interface evaluations actually run are the chunks plus
        # the host restores on a host-loop run (every iterate past the first, and every discarded attempt, restores the
        # host); without the host loop and without halvings they are the retained iterates
        if n_rest > 0:
            c.update(feedback_evaluations=n_ch + n_rest, feedback_evaluations_mean=(n_ch + n_rest) / n_ch)
        elif n_halv == 0:
            c.update(feedback_evaluations=int(z["fb_iters"][1:].sum()), feedback_evaluations_mean=float(z["fb_iters"][1:].mean()))
    if "faces_top" in rows[-1]:
        bal = {}
        for idx, cell in enumerate(cfg.sump_cells):
            b = ph.column_balance(rows, cell, sump_index=idx, area=cfg.area)
            bal[f"{cell[0]},{cell[1]}"] = {part: dict(dS=float(b[part]["dS"][-1]), faces=float(b[part]["faces"][-1]), source=float(b[part]["source"][-1]),
                                                     surface=float(b[part]["surface"][-1]), residual=float(b[part]["residual"][-1]), gross=float(b[part]["gross"][-1]),
                                                     liner=float(b[part]["z_lo" if part == "top" else "z_hi"][-1]), x=float(b[part]["x_lo"][-1] + b[part]["x_hi"][-1]),
                                                     y=float(b[part]["y_lo"][-1] + b[part]["y_hi"][-1]))
                                           for part in ("top", "col")}
        c["column_balance"] = bal
        # the column below the liner is fully measured (faces + the kernel source + storage): its residual is C3's criterion;
        # the top cell's residual is its overland inflow from the flanks, which ParFlow does not write per face -- reported
        # as the inferred intake (prereg §6 deviation 3), consistent with the sink - the cell's own rain when the liner holds
        c["c3_col_residual_over_gross_max"] = float(max(abs(v["col"]["residual"]) / max(v["col"]["gross"], 1e-30) for v in bal.values()))
        c["c3_col_residual_total_m3"] = float(sum(v["col"]["residual"] for v in bal.values()))
        c["c3_col_gross_total_m3"] = float(sum(v["col"]["gross"] for v in bal.values()))
        c["c3_top_overland_inferred_m3"] = float(sum(v["top"]["residual"] for v in bal.values()))
        c["c3_top_dS_total_m3"] = float(sum(v["top"]["dS"] for v in bal.values()))
        c["c3_liner_flux_total_m3"] = float(sum(v["top"]["liner"] for v in bal.values()))
        c["c3_top_source_total_m3"] = float(sum(v["top"]["source"] for v in bal.values()))
        c["c3_top_surface_total_m3"] = float(sum(v["top"]["surface"] for v in bal.values()))
        c["c3_col_lateral_total_m3"] = float(sum(v["col"]["x"] + v["col"]["y"] for v in bal.values()))
        c["c3_col_source_total_m3"] = float(sum(v["col"]["source"] for v in bal.values()))
        c["c3_col_dS_total_m3"] = float(sum(v["col"]["dS"] for v in bal.values()))
    tc = np.asarray(zc["times"], float)
    ctl = dict(chunks=len(rc), retried=Hc["retried"], resid_over_rain=Hc["resid"] / c["rain_m3"], rain_m3=c["rain_m3"],
               schedule_identity=bool(np.allclose([r["t0"] + r["dt"] for r in rc], tc[1:], atol=1e-9)), runoff_m3=float(sum(r["overland_out"] for r in rc)), wall_s=Hc["wall_s"])
    for lane, cols in ln.items():
        ctl[f"{lane}_m3"] = ph.lane_sum(rc, cols)
    d = dict(coupled=c, control=ctl)
    if kind == "pad":
        d["dQ_gap_m3"] = ctl["gap_m3"] - c["gap_m3"]; d["dQ_all_m3"] = ctl["all_m3"] - c["all_m3"]; d["dQ_gap_over_S_drain"] = d["dQ_gap_m3"] / S_drain
    else:
        d["dQ_edge_m3"] = ctl["all_m3"] - c["all_m3"]
    lg, lgc = z["lane_gap"], zc["lane_gap"]; dd = np.interp(lg[0], lgc[0], lgc[1]) - lg[1]
    d["dQ_at"] = {str(tt): float(np.interp(tt, lg[0], dd)) for tt in (0.1, 0.3, 0.6, 0.65, 0.75, 0.9)}
    return d


def fo_quantities(t, V_seg, outlet_vol, S_drain):
    """W4b-1c C1' (prereg §2.6): the delivery at rain-off, the recession delivery (the outlet volumes integrated) and the
    plateau V/S_drain at 0.9 d."""
    t = np.asarray(t, float); cq = np.concatenate([[0.0], np.cumsum(np.asarray(outlet_vol, float)[1:])])
    Vt = np.asarray(V_seg, float).sum(axis=1)
    at = float(np.interp(STORM, t, cq))
    return dict(delivery_rainoff_m3=at, delivery_rec_m3=float(cq[-1] - at), delivery_total_m3=float(cq[-1]),
                plateau_0p9=float(np.interp(0.9, t, Vt)) / S_drain if t[-1] >= 0.9 - 1e-9 else float("nan"))


# ---- W4b-1c (prereg 2026-09-29 §2.6, §3 C1'): the convergence set with the elevation transfer, the discrete lip and the
# Picard feedback; L2p = the schedule-sensitivity probe, L1x = no Picard (attribution) -------------------------------
LEVELS_1C = (("L1", 1.0, 1.0 / 64, True), ("L2", 0.5, 1.0 / 64, True), ("L4", 0.25, 1.0 / 64, True), ("L2p", 0.45, 1.0 / 64, True),
             ("L1s128", 1.0, 1.0 / 128, True), ("L1x", 1.0, 1.0 / 64, False))
PICARD_1C = dict(max_iter=3, tol=0.02)
REF_CQ_STORM, REF_CQ_REC = 2.838 - 0.054, 0.054                   # the banked fo6 delivery by phase (W4b-1 record §6)
TOL_1C = {"V2": dict(storage=0.01 * 0.210, runoff=0.1 * (0.231 - 0.189)),
          "V2b": dict(storage=0.01 * 0.210, runoff=0.1 * (0.167 - 0.157)),
          "V3": dict(storage=0.01 * 0.114, runoff=0.1 * REF_CQ_STORM, delivery_rainoff=0.1 * REF_CQ_STORM, delivery_rec=0.1 * REF_CQ_REC, plateau=0.01)}
C1C_CAT = {"V_storm_end_m3": "storage", "dS_network_m3": "storage", "exchange_wet_storm_m3": "storage", "exchange_wet_rec_m3": "storage",
           "exchange_dry_m3": "storage", "pending_m3": "storage", "runoff_m3": "runoff", "gap_m3": "runoff",
           "delivery_rainoff_m3": "delivery_rainoff", "delivery_rec_m3": "delivery_rec", "plateau_0p9": "plateau"}


def c1c_keys(kind):
    base = ["V_storm_end_m3", "dS_network_m3", "exchange_wet_storm_m3", "exchange_wet_rec_m3", "exchange_dry_m3", "pending_m3", "runoff_m3"]
    return base + (["gap_m3"] if kind == "pad" else ["delivery_rainoff_m3", "delivery_rec_m3", "plateau_0p9"])


def evaluate_c1c(r, rung):
    """C1' (prereg §3): per quantity d1 = |L1 - L2|, d2 = |L2 - L4|, noise = |L2 - L2p|, cap = |L1s128 - L1|; tol_eff =
    max(tol_sci, 2 noise); PASS iff d2 <= tol_eff and (d2 <= 0.6 d1 or d1 <= tol_eff) and cap <= tol_eff."""
    kind = RUNGS_1B[rung][0]
    need = ("L1", "L2", "L4", "L2p", "L1s128")
    if not all(k in r for k in need):
        return dict(complete=False, have=[k for k in need if k in r])
    tol = TOL_1C[rung]
    out = {}
    for q in c1c_keys(kind):
        q1, q2, q4, qp, qs = (float(r[l]["coupled"][q]) for l in need)
        d1, d2, noise, cap = abs(q2 - q1), abs(q4 - q2), abs(q2 - qp), abs(qs - q1)
        tol_sci = tol[C1C_CAT[q]]
        tol_eff = max(tol_sci, 2.0 * noise)
        ok = (d2 <= tol_eff) and (d2 <= 0.6 * d1 or d1 <= tol_eff) and (cap <= tol_eff)
        out[q] = dict(L1=q1, L2=q2, L4=q4, L2p=qp, L1s128=qs, d1=d1, d2=d2, noise=noise, cap=cap, tol_sci=tol_sci, tol_eff=tol_eff,
                      ratio=(d2 / d1 if d1 > 0 else (float("inf") if d2 > 0 else 0.0)), pass_=bool(ok),
                      L1x=(float(r["L1x"]["coupled"][q]) if "L1x" in r else None))
    for key in ("dQ_gap_m3", "dQ_edge_m3"):
        if key in r["L1"]:
            out[key] = {l: float(r[l][key]) for l in need + (("L1x",) if "L1x" in r else ())}
    rows_ = [v for v in out.values() if isinstance(v, dict) and "pass_" in v]
    out["pass_"] = bool(all(v["pass_"] for v in rows_))
    out["complete"] = True
    return out


def gate_W4b1c(out, rungs=("V2", "V2b", "V3"), levels=None):
    """One json per rung (`W4b1c_<rung>.json`); every run: the layer mapping with the elevation transfer, the discrete
    profile and lip, the Picard feedback (except L1x), velocities on."""
    log = lambda m: print(m, flush=True)
    levels = levels or [l[0] for l in LEVELS_1C]
    for rung in rungs:
        kind, soil, S = RUNGS_1B[rung]
        res = load(out, f"W4b1c_{rung}") or {}
        for tag, refine, frac, pic in LEVELS_1C:
            if tag not in levels or tag in res:
                continue
            res[tag] = pair(out, f"{rung}_{tag}", box(kind, soil, 0.25, sumps=True, velocities=True), kind, S, log,
                            refine=refine, submodel_dt_frac=frac, mapping="layers", elevation=True, profile="discrete",
                            picard=(PICARD_1C if pic else None))
            dump(out, f"W4b1c_{rung}", res)
        res["C1c"] = evaluate_c1c(res, rung)
        dump(out, f"W4b1c_{rung}", res)
    return {r: load(out, f"W4b1c_{r}") for r in rungs}


def summarize_w4b1c(out, rungs=("V2", "V2b", "V3")):
    res = {}
    for rung in rungs:
        kind, soil, S = RUNGS_1B[rung]
        r = {}
        for tag in [l[0] for l in LEVELS_1C]:
            if os.path.exists(os.path.join(out, f"{rung}_{tag}", "coupled.npz")) and os.path.exists(os.path.join(out, f"{rung}_{tag}_ctl", "control.npz")):
                r[tag] = summarize_pair_from_archive(out, f"{rung}_{tag}", kind, S)
        r["C1c"] = evaluate_c1c(r, rung)
        dump(out, f"W4b1c_{rung}", r)
        res[rung] = r
    return res


# ---- W4b-1d (prereg 2026-09-29): D1 the oscillation read from the W4b-1c archives; the run set with the interface loop;
# C1'' on the recession set ------------------------------------------------------------------------------------------
OUT_1C = os.path.expanduser("~/parflow-runs/w4b1c")
FEEDBACK_1D = dict(max_iter=8, tol_p=2e-4, relax="aitken", omega0=0.5, on_limit="halve", max_halvings=2, host=True)   # §2.3 + §7 deviation 3
RUNS_1D = (("V2b", "L1f", 1.0, False), ("V2b", "L1", 1.0, True), ("V2b", "L2", 0.5, True), ("V2b", "L4", 0.25, True),
           ("V2", "L1", 1.0, True), ("V3", "L1", 1.0, True))                                                            # (rung, level, refine, host)
D1_LEVELS = {"V2": ("L1", "L2", "L4", "L2p", "L1s128", "L1x"), "V2b": ("L1", "L2", "L4", "L2p", "L1s128", "L1x"), "V3": ("L1", "L2", "L4")}
C1D_REC = ("exchange_wet_rec_m3", "dS_network_m3", "pending_m3", "gap_m3")
C1D_STORM = ("V_storm_end_m3", "exchange_wet_storm_m3", "exchange_dry_m3", "runoff_m3")


def osc_metrics(times, exchange_wet, storm=STORM):
    """The D1 readings on a run's recession: the chain-summed wet exchange per chunk as volumes with the chunk lengths."""
    t = np.asarray(times, float); dts = np.diff(t); rec = t[1:] > storm + 1e-9
    w = np.asarray(exchange_wet, float)[1:] * dts
    if rec.sum() < 3:
        return dict(chunks=int(rec.sum()))
    return oscillation_metrics(w[rec], dts=dts[rec])


def d1_segments(z, storm=STORM, dh_min=2e-3):
    """Per segment over the growing phase: the empirical wall conductance g_k = E_k / (head_k - far_k) [m^2/d], the host
    response r_k = dfar_k / dE_k [d/m^2] (conductive reading) and r'_k = dfar_k / (E_k dt) [1/m^2] (capacitive reading);
    G_emp = median_k g_k r_k (prereg §2.1)."""
    t = z["times"]; dts = np.diff(t); rec = np.flatnonzero(t[1:] > storm + 1e-9)
    E, head, far = z["seg_wet"][1:], z["seg_head"][1:], z["seg_psi_far"][1:]
    w = (z["exchange_wet"][1:] * dts)[rec]
    m = oscillation_metrics(w, dts=dts[rec])
    n0, npk = m["growing_from"], m["growing_to"]
    if n0 < 0 or npk - n0 < 2:
        return dict(defined=False, **m)
    idx = rec[max(n0 - 1, 0):npk + 1]                       # chunk indices of the growing phase (one before, for the differences)
    g, r, rp = [], [], []
    for k in range(E.shape[1]):
        dh = head[idx, k] - far[idx, k]
        ok = np.isfinite(dh) & (np.abs(dh) > dh_min) & np.isfinite(E[idx, k])
        gk = float(np.median(E[idx, k][ok] / dh[ok])) if ok.sum() >= 2 else float("nan")
        dfar = np.diff(far[idx, k]); dE = np.diff(E[idx, k]); Edt = (E[idx, k] * dts[idx])[:-1]
        okr = np.isfinite(dfar) & (np.abs(dE) > 1e-6)
        rk = float(np.median(dfar[okr] / dE[okr])) if okr.sum() >= 2 else float("nan")
        okp = np.isfinite(dfar) & (np.abs(Edt) > 1e-9)
        rpk = float(np.median(dfar[okp] / Edt[okp])) if okp.sum() >= 2 else float("nan")
        g.append(gk); r.append(rk); rp.append(rpk)
    g, r, rp = np.array(g), np.array(r), np.array(rp)
    G = g * r
    okG = np.isfinite(G)
    return dict(defined=True, g_median=float(np.nanmedian(g)), r_median=float(np.nanmedian(r)), rp_median=float(np.nanmedian(rp)),
                G_emp=float(np.median(G[okG])) if okG.sum() else float("nan"), G_q25=float(np.percentile(G[okG], 25)) if okG.sum() else float("nan"),
                G_q75=float(np.percentile(G[okG], 75)) if okG.sum() else float("nan"), G_defined=int(okG.sum()),
                g=[float(x) for x in g], r=[float(x) for x in r], rp=[float(x) for x in rp], **m)


def gate_D1(out, src=OUT_1C):
    """D1 (prereg §2.1, §3 D1-a/b/c): the W4b-1c archives read for the recession alternation -- rho, its level scaling,
    the amplitudes, the empirical loop gain. No ParFlow. -> D1.json."""
    res = {}
    for rung, levels in D1_LEVELS.items():
        res[rung] = {}
        for lv in levels:
            p = os.path.join(src, f"{rung}_{lv}", "coupled.npz")
            if not os.path.exists(p):
                res[rung][lv] = dict(missing=True); continue
            z = np.load(p, allow_pickle=True)
            res[rung][lv] = d1_segments(z)
    for rung in ("V2", "V2b"):
        r1, r4 = res[rung].get("L1", {}).get("rho"), res[rung].get("L4", {}).get("rho")
        ratio = (r4 / r1) if (r1 and r4 and np.isfinite(r1) and np.isfinite(r4) and r1 > 0) else float("nan")
        res[rung]["D1b_rho_L4_over_L1"] = float(ratio)
        res[rung]["D1b_reading"] = ("conductive" if ratio >= 0.7 else "capacitive" if ratio <= 0.5 else "mixed") if np.isfinite(ratio) else "undefined"
        res[rung]["D1a_pass"] = bool(all(np.isfinite(res[rung][lv].get("rho", float("nan"))) and res[rung][lv]["rho"] >= 1.3 for lv in ("L1", "L2", "L4")))
    res["V3"]["D1a_no_growing_phase"] = bool(all(res["V3"][lv].get("flips", 99) <= 2 for lv in ("L1", "L2", "L4")))
    dump(out, "D1", res)
    return res


def evaluate_c1d(r):
    """C1'' (prereg §2.6): over L1, L2, L4 (the interface loop on): d1 = |L1 - L2|, d2 = |L2 - L4|; PASS(q) iff d2 <= tol_sci
    and (d2 <= 0.6 d1 or d1 <= tol_sci); tol_sci alone (no noise, no cap term). The recession set carries the claim; the
    storm set is reported under the same rule without one."""
    need = ("L1", "L2", "L4")
    if not all(k in r for k in need):
        return dict(complete=False, have=[k for k in need if k in r])
    tol = TOL_1C["V2b"]
    out = dict(recession={}, storm={})
    for group, keys in (("recession", C1D_REC), ("storm", C1D_STORM)):
        for q in keys:
            q1, q2, q4 = (float(r[l]["coupled"][q]) for l in need)
            d1, d2 = abs(q2 - q1), abs(q4 - q2)
            tol_sci = tol[C1C_CAT[q]]
            ok = (d2 <= tol_sci) and (d2 <= 0.6 * d1 or d1 <= tol_sci)
            out[group][q] = dict(L1=q1, L2=q2, L4=q4, d1=d1, d2=d2, tol_sci=tol_sci, ratio=(d2 / d1 if d1 > 0 else (float("inf") if d2 > 0 else 0.0)), pass_=bool(ok))
    out["pass_recession"] = bool(all(v["pass_"] for v in out["recession"].values()))
    out["storm_all_pass_no_claim"] = bool(all(v["pass_"] for v in out["storm"].values()))
    out["complete"] = True
    return out


def gate_W4b1d(out, runs=None):
    """The run set of prereg §2.5 (`W4b1d_<rung>.json`, levels L1f | L1 | L2 | L4): the W4b-1c construction with the
    interface loop (FEEDBACK_1D; host=False on L1f). Launched under prereg §7 deviation 6 (the M-mock clause
    re-registered); the per-rung JSON is re-loaded right before each write (parallel processes on one rung)."""
    log = lambda m: print(m, flush=True)
    runs = runs or [f"{r}_{l}" for r, l, _f, _h in RUNS_1D]
    for rung, lv, refine, host_on in RUNS_1D:
        tag = f"{rung}_{lv}"
        if tag not in runs:
            continue
        kind, soil, S = RUNGS_1B[rung]
        res = load(out, f"W4b1d_{rung}") or {}
        if lv in res:
            continue
        fb = dict(FEEDBACK_1D, host=host_on)
        one = pair(out, tag, box(kind, soil, 0.25, sumps=True, velocities=True), kind, S, log,
                   refine=refine, submodel_dt_frac=1.0 / 64, mapping="layers", elevation=True, profile="discrete", feedback=fb)
        res = load(out, f"W4b1d_{rung}") or {}                      # re-loaded: parallel processes share the rung's file
        res[lv] = one
        dump(out, f"W4b1d_{rung}", res)
    for rung in ("V2b",):
        res = load(out, f"W4b1d_{rung}") or {}
        res["C1d"] = evaluate_c1d(res)
        dump(out, f"W4b1d_{rung}", res)
    return {r: load(out, f"W4b1d_{r}") for r in ("V2", "V2b", "V3")}


def summarize_w4b1d(out):
    res = {}
    for rung in ("V2", "V2b", "V3"):
        kind, soil, S = RUNGS_1B[rung]
        r = {}
        for lv in ("L1f", "L1", "L2", "L4"):
            tag = f"{rung}_{lv}"
            if os.path.exists(os.path.join(out, tag, "coupled.npz")) and os.path.exists(os.path.join(out, tag + "_ctl", "control.npz")):
                r[lv] = summarize_pair_from_archive(out, tag, kind, S)
        if rung == "V2b":
            r["C1d"] = evaluate_c1d(r)
        dump(out, f"W4b1d_{rung}", r)
        res[rung] = r
    ref = (load(OUT_1C, "W4b1c_V3") or {}).get("L1", {}).get("coupled")
    gates = evaluate_w4b1d_runs(res, ref, sensitive=sensitive_chunks_1d(out, "V2b_L1f") if "L1f" in res.get("V2b", {}) else None)
    dump(out, "W4b1d_gates", gates)
    return res


# ---- the run-set gates of prereg §3 (R-A, R-B, R-E, R-F, the diagnostic readings) --------------------------------------
SENSITIVE_1C = (0.679, 0.888)                                   # R-A: the six archived-sensitive chunk ends of the W4b-1c review (finding 3)
RB_LIMITS = dict(flip_fraction=0.25, alt_amplitude=0.05, resid_over_rain=1e-3, ledger_gap_m3=1e-3)
RF_TOL = dict(exchange_wet_rec_m3=0.00114, dS_network_m3=0.00114, plateau_0p9=0.005, iters_mean=2.5)
DIAG_BANDS_1D = dict(V2b=(0.157, 0.167), V2=(0.189, 0.231))


def _stability_reading(c, limits=RB_LIMITS):
    """R-B / R-E (prereg §3): PASS iff the recession flip fraction <= 0.25, the alternating amplitude in the last third of the
    recession <= 0.05 m^3/d, flagged chunks in the recession = 0, |resid| <= 1e-3 of the rain, the ledger gap to the host
    <= 1e-3 m^3. The counts, halvings, restores and the wall time reported."""
    o = c.get("recession_oscillation", {})
    ff, a = float(o.get("flip_fraction", float("nan"))), float(o.get("alt_amplitude_last_third", float("nan")))
    d = dict(flip_fraction=ff, alt_amplitude_last_third=a, alt_amplitude_thirds=o.get("alt_amplitude_thirds"), flips=o.get("flips"),
             rec_chunks=o.get("chunks"), rho=o.get("rho"), amplitude_max=o.get("amplitude_max"),
             flagged_rec=int(c.get("feedback_flagged_rec", 0)), flagged=int(c.get("feedback_flagged", 0)),
             resid_over_rain=abs(float(c["resid_over_rain"])), ledger_gap_m3=float(c["ledger_gap_m3"]),
             iters_mean=float(c.get("feedback_iters_mean", 0.0)), iters_max=int(c.get("feedback_iters_max", 0)),
             halvings=int(c.get("feedback_halvings", 0)), host_restores=int(c.get("feedback_host_restores", 0)),
             resid_max=float(c.get("feedback_resid_max", 0.0)), wall_s=float(c["wall_s"]), chunks=int(c["chunks"]),
             exchange_wet_rec_m3=float(c["exchange_wet_rec_m3"]), wet_rec_gross_loss_m3=c.get("wet_rec_gross_loss_m3"),
             wet_rec_gross_gain_m3=c.get("wet_rec_gross_gain_m3"))
    d["clauses"] = dict(flip_fraction=bool(ff <= limits["flip_fraction"]), alt_amplitude=bool(a <= limits["alt_amplitude"]),
                        flagged_rec=bool(d["flagged_rec"] == 0), books=bool(d["resid_over_rain"] <= limits["resid_over_rain"]),
                        ledger_gap=bool(d["ledger_gap_m3"] <= limits["ledger_gap_m3"]))
    d["pass_"] = bool(all(d["clauses"].values()))
    return d


def sensitive_chunks_1d(out, tag, window=SENSITIVE_1C):
    """R-A: the chunks whose ends fall in the archived-sensitive window, with what the archive holds per chunk (iterates,
    the accepted residual, the last Aitken weight, the exchange shift from iterate 0) and, for flagged chunks only, the
    residual sequence (prereg §7 deviation 7: histories are archived for flagged chunks only)."""
    p = os.path.join(out, tag, "coupled.npz")
    if not os.path.exists(p):
        return None
    z = np.load(p, allow_pickle=True)
    if "fb_iters" not in z.files:
        return None
    t = z["times"]; log = {}
    for e in json.loads(str(z["feedback_log"])):
        log[round(e["t"] + e["dt"], 6)] = e
    rows = []
    for i in np.flatnonzero((t[1:] >= window[0] - 1e-9) & (t[1:] <= window[1] + 1e-9)) + 1:
        e = log.get(round(float(t[i]), 6))
        hist = e["resid"] if e else None
        if hist and len(hist) >= 3:
            dif = np.diff(hist)
            cls = "converging" if np.all(dif < 0) else ("chattering" if np.mean(np.sign(dif[1:]) != np.sign(dif[:-1])) >= 0.6 else "slow")
        elif hist:
            cls = "slow"
        else:
            cls = f"converged in {int(z['fb_iters'][i])} (history not archived)"
        rows.append(dict(t_end=float(t[i]), dt=float(t[i] - t[i - 1]), iters=int(z["fb_iters"][i]), resid=float(z["fb_resid"][i]),
                         flagged=bool(z["fb_flag"][i]), halvings=int(z["fb_halvings"][i]), omega=float(z["fb_omega"][i]),
                         shift_m3_per_d=float(z["fb_shift"][i]), exchange_wet_m3_per_d=float(z["exchange_wet"][i]), history=hist, cls=cls))
    return rows


def evaluate_w4b1d_runs(res, ref_v3_l1=None, sensitive=None):
    """The run-set gates of prereg §3 on the summaries (`res[rung][level]`): R-A (prediction: the flip fraction >= 0.7 with
    the policy alone), R-B / R-E (the stability criterion), R-F (V3 L1 against W4b-1c's V3 L1: |d exchange_wet_rec| and
    |d dS_network| <= 1.14 L, |d plateau| <= 0.005, iterations mean <= 2.5; the delivery split reported), C1'' as
    computed by evaluate_c1d, the diagnostic readings (no claim) and, after the Codex W4b-1d review, the reported phase
    storage changes, capture budgets and iteration counts (no claim)."""
    g = {}
    v2b, v2, v3 = res.get("V2b", {}), res.get("V2", {}), res.get("V3", {})
    if "L1f" in v2b:
        c = v2b["L1f"]["coupled"]; o = c.get("recession_oscillation", {})
        g["R-A"] = dict(flip_fraction=float(o.get("flip_fraction", float("nan"))), alt_amplitude_thirds=o.get("alt_amplitude_thirds"), rho=o.get("rho"),
                        amplitude_max=o.get("amplitude_max"), flagged=int(c.get("feedback_flagged", 0)), flagged_rec=int(c.get("feedback_flagged_rec", 0)),
                        halvings=int(c.get("feedback_halvings", 0)), iters_mean=float(c.get("feedback_iters_mean", 0.0)), iters_max=int(c.get("feedback_iters_max", 0)),
                        exchange_wet_rec_m3=float(c["exchange_wet_rec_m3"]), wall_s=float(c["wall_s"]), sensitive=sensitive,
                        prediction_persists=bool(float(o.get("flip_fraction", 0.0)) >= 0.7))
    if "L1" in v2b:
        g["R-B"] = _stability_reading(v2b["L1"]["coupled"])
    if "L1" in v2:
        g["R-E"] = _stability_reading(v2["L1"]["coupled"])
    if "L1" in v3 and ref_v3_l1:
        c = v3["L1"]["coupled"]; d = {}
        for q in ("exchange_wet_rec_m3", "dS_network_m3", "plateau_0p9"):
            d[q] = dict(now=float(c[q]), ref=float(ref_v3_l1[q]), delta=float(c[q]) - float(ref_v3_l1[q]), tol=RF_TOL[q],
                        pass_=bool(abs(float(c[q]) - float(ref_v3_l1[q])) <= RF_TOL[q]))
        d["iters_mean"] = dict(now=float(c.get("feedback_iters_mean", 0.0)), tol=RF_TOL["iters_mean"], pass_=bool(float(c.get("feedback_iters_mean", 0.0)) <= RF_TOL["iters_mean"]))
        d["delivery"] = {q: dict(now=float(c[q]), ref=float(ref_v3_l1[q]), delta=float(c[q]) - float(ref_v3_l1[q])) for q in ("delivery_rainoff_m3", "delivery_rec_m3", "delivery_total_m3") if q in c and q in ref_v3_l1}
        d["stability"] = _stability_reading(c)
        d["pass_"] = bool(all(d[q]["pass_"] for q in ("exchange_wet_rec_m3", "dS_network_m3", "plateau_0p9", "iters_mean")))
        g["R-F"] = d
    if "C1d" in v2b:
        g["C1''"] = v2b["C1d"]
    diag = {}                                                   # the bands are on dQ_gap_m3 (m^3), as W4b-1c's readings 0.178 / 0.184 were
    finest = next((lv for lv in ("L4", "L2", "L1") if lv in v2b), None)
    if finest:
        x = float(v2b[finest]["dQ_gap_m3"]); lo, hi = DIAG_BANDS_1D["V2b"]
        diag["V2b_arrest"] = dict(level=finest, value=x, band=[lo, hi], inside=bool(lo <= x <= hi),
                                  by_level={lv: float(v2b[lv]["dQ_gap_m3"]) for lv in ("L1f", "L1", "L2", "L4") if lv in v2b})
    if "L1" in v2:
        x = float(v2["L1"]["dQ_gap_m3"]); lo, hi = DIAG_BANDS_1D["V2"]
        diag["V2_dQ_gap"] = dict(level="L1", value=x, band=[lo, hi], inside=bool(lo <= x <= hi))
    g["diagnostic_no_claim"] = diag
    # Codex W4b-1d review (2026-09-30) findings 2, 3 and 7, reported without a claim beside the registered gates: the
    # recession's own storage change, the captured / returned / spilled volumes and both iteration counts per run
    rep = {}
    for rung, lv in (("V2b", "L1f"), ("V2b", "L1"), ("V2b", "L2"), ("V2b", "L4"), ("V2", "L1"), ("V3", "L1")):
        c = res.get(rung, {}).get(lv, {}).get("coupled")
        if c:
            rep[f"{rung}_{lv}"] = {k: c[k] for k in ("dV_storm_m3", "dV_rec_m3", "V_storm_end_m3", "V_rec_end_m3", "capture_m3", "capture_storm_m3", "capture_rec_m3",
                                                    "return_m3", "spill_m3", "feedback_iters_mean", "feedback_evaluations", "feedback_evaluations_mean") if k in c}
    if all(lv in v2b and "dV_rec_m3" in v2b[lv]["coupled"] for lv in ("L1", "L2", "L4")):
        x = [float(v2b[lv]["coupled"]["dV_rec_m3"]) for lv in ("L1", "L2", "L4")]
        rep["dV_rec_m3_by_level"] = dict(L1=x[0], L2=x[1], L4=x[2], d1=abs(x[0] - x[1]), d2=abs(x[1] - x[2]), spread=max(x) - min(x))
    g["reported_no_claim"] = rep
    return g


# ---- W4b-1c M11: the storage observation operator on a resolved summary (prereg §2.3) -----------------------------
S_DRAIN_FO6 = 0.11406633527664217


def fill_free_water(z, S_drain=S_DRAIN_FO6, chain_rows=19):
    """Per frame: the fill's FREE water (sub-cell water table per column: p = 0 interpolated between layer centres, a
    saturated top cell extrapolated hydrostatically; free = n_f,ref A (z_bot - wt)+), the total theta-rise from the run's
    own t = 0 field, and their difference (the fringe), over the chain's rows 0..chain_rows-1 and the rows beyond (the
    toe); all as fractions of S_drain. Also the water table's row-mean elevation relative to the last chain row's surface
    (the face-rule profile of the rows' slopes)."""
    t, P, TH, fb = np.asarray(z["times"], float), np.asarray(z["press"], float), np.asarray(z["theta"], float), np.asarray(z["feat_box"], float)
    xx, yy, zz = np.asarray(z["x"], float), np.asarray(z["y"], float), np.asarray(z["z"], float)
    dx, dy, dz = float(z["dx"]), float(z["dy"]), float(z["dz"])
    H = float(z["H"]) if "H" in z else float(z["domain_h"])
    ix = np.flatnonzero((xx >= fb[0]) & (xx <= fb[1])); iy = np.flatnonzero((yy >= fb[2]) & (yy <= fb[3])); iz = np.flatnonzero((zz >= fb[4]) & (zz <= fb[5]))
    dep = H - zz[iz]                                             # local depth of the fill layers' centres (deepest first)
    z_bot = float(dep[0] + 0.5 * dz)
    vol = dx * dy * dz
    n_f = S_drain / (vol * ix.size * iy.size * iz.size)
    sy = float(z["slope_y"]); toe = float(z["toe_drop"]) if "toe_drop" in z else 0.0
    trows = int(z["toe_rows"]) if "toe_rows" in z else 1
    slopes = np.full(iy.size, -sy)
    if toe > 0:
        slopes[iy.size - trows:] = -toe / (trows * dy)
    zrow = np.zeros(iy.size)
    for j in range(1, iy.size):
        zrow[j] = zrow[j - 1] + ph.face_jump(slopes[j - 1], slopes[j], dy)
    def wt_of(p):
        for m in range(len(p) - 1):
            if p[m] >= 0.0 > p[m + 1]:
                return dep[m] - p[m] * (dep[m] - dep[m + 1]) / (p[m] - p[m + 1])
        if p[-1] >= 0.0:
            return max(dep[-1] - p[-1], 0.0)
        if p[0] < 0.0:                                          # Codex W4b-1c review finding 7: a table inside the deepest cell,
            wt = dep[0] - p[0]                                  # below its centre -- hydrostatic continuation; None below the bottom
            return wt if wt < z_bot else None
        return None
    free = np.zeros((t.size, iy.size)); tot = np.zeros((t.size, iy.size)); absth = np.zeros((t.size, iy.size)); wt_rows = np.full((t.size, iy.size), np.nan)
    for k in range(t.size):
        for jj, j in enumerate(iy):
            ws = []
            for i in ix:
                wt = wt_of(P[k][iz, j, i])
                if wt is not None:
                    free[k, jj] += n_f * dx * dy * max(z_bot - wt, 0.0); ws.append(wt)
                tot[k, jj] += float(((TH[k][iz, j, i] - TH[0][iz, j, i]) * vol).sum())
                absth[k, jj] += float((TH[k][iz, j, i] * vol).sum())
            if ws:
                wt_rows[k, jj] = float(np.mean(ws))
    c = slice(0, chain_rows)
    wt_elev = zrow[None, :] - wt_rows                           # relative to row 0's surface
    fr = free[:, c].sum(axis=1) / S_drain
    with np.errstate(all="ignore"):
        wt_mean = np.array([np.nanmean(r) if np.isfinite(r).any() else np.nan for r in wt_elev[:, c]])
    # three readings kept apart (Codex W4b-1c review finding 7): the absolute free-water PROXY, its change from t = 0,
    # and the MEASURED theta-storage change from the run's own t = 0 field; "fringe" = rise - proxy is a physical
    # inventory only when the run starts from the antecedent field (the F1 reading), not for an initialized wet fill
    return dict(times=t, free_rows=fr, free_rows_change=fr - fr[0], free_toe=free[:, chain_rows:].sum(axis=1) / S_drain,
                total_rows=tot[:, c].sum(axis=1) / S_drain, total_toe=tot[:, chain_rows:].sum(axis=1) / S_drain,
                theta_rows_abs=absth[:, c].sum(axis=1) / S_drain, theta_rows_change=(absth[:, c].sum(axis=1) - absth[0, c].sum()) / S_drain,
                fringe_rows=(tot[:, c].sum(axis=1) - free[:, c].sum(axis=1)) / S_drain,
                wt_elev_rel_last_chain_row=wt_mean - zrow[chain_rows - 1],
                wt_depth_rows=wt_rows, n_f_ref=n_f, z_bot=z_bot, zrow=zrow)


def summarize_w4b1b(out, rungs=("V2", "V2b", "V3")):
    """Rebuild `W4b1b_<rung>.json` for every archived pair, then evaluate C1."""
    res = {}
    for rung in rungs:
        kind, soil, S = RUNGS_1B[rung]
        r = {}
        for tag in [l[0] for l in LEVELS_1B] + (["L1_unlined"] if rung == "V2" else []):
            if os.path.exists(os.path.join(out, f"{rung}_{tag}", "coupled.npz")) and os.path.exists(os.path.join(out, f"{rung}_{tag}_ctl", "control.npz")):
                r[tag] = summarize_pair_from_archive(out, f"{rung}_{tag}", kind, S)
        r["C1"] = evaluate_c1(r)
        dump(out, f"W4b1b_{rung}", r)
        res[rung] = r
    return res


def evaluate_c1(r):
    """C1 (prereg §3): |q_L4 - q_L2| <= 0.6 |q_L2 - q_L1| per quantity, and the sub-model cap moves q by less than |q_L2 - q_L1|."""
    if not all(k in r for k in ("L1", "L2", "L4")):
        return dict(complete=False)
    out = {}
    for q in C1_KEYS:
        q1, q2, q4 = (r[l]["coupled"][q] for l in ("L1", "L2", "L4"))
        d1, d2 = abs(q2 - q1), abs(q4 - q2)
        ok = d2 <= 0.6 * d1                                   # the registered rule, no floor (Codex W4b-1b review finding 4)
        row = dict(L1=q1, L2=q2, L4=q4, d1=d1, d2=d2, ratio=(d2 / d1 if d1 > 0 else float("inf") if d2 > 0 else 0.0), first_order=bool(ok))
        if "L1s128" in r:
            qs = r["L1s128"]["coupled"][q]
            row.update(L1s128=qs, sub_cap_move=abs(qs - q1), sub_cap_ok=bool(abs(qs - q1) <= d1))
        out[q] = row
    for q, key in (("dQ_gap_m3", "dQ_gap_m3"), ("dQ_edge_m3", "dQ_edge_m3")):
        if key in r["L1"]:
            out[q] = dict(L1=r["L1"][key], L2=r["L2"][key], L4=r["L4"][key], L1s128=r.get("L1s128", {}).get(key))
    rows_ = [v for v in out.values() if isinstance(v, dict) and "first_order" in v]
    out["pass_"] = bool(all(v["first_order"] for v in rows_) and all(v.get("sub_cap_ok", True) for v in rows_))
    out["complete"] = True
    return out


# ---- monolithic runs (B0a, B0b): the references' two phases through the builder ---------------------------------
MONO_LADDER = ((5, None), (20, None), (20, "SMG"))          # the reference decks' realization ladder: ss5 -> ss20 -> ss20 + SMG
MONO_NAMES = ("ss5", "ss20", "ss20_smg")


def _run_phase(cfg, wd, base, ic, stop, dump, top, script):
    """One phase down the decks' ladder; each attempt is its own run name (no splice, G0-2); returns the name
    that completed and the lever index (raise if none)."""
    for lever, (ss, pc) in enumerate(MONO_LADDER):
        name = base if lever == 0 else f"{base}_{MONO_NAMES[lever]}"
        c = cfg if pc is None else _with_precond(cfg, pc)
        r = ph.build_host_run(name, c, wd, ic=ic, stop=stop, dump=dump, dt0=dump / ss, max_step=dump, top=top, script=script)
        with ph._clean_argv(script):
            r.run(working_directory=wd)
        if pf_logs.phase_complete(os.path.join(wd, f"{name}.out.log"), stop):
            return name, lever
        print(f"    {wd}: {name} stalled at {pf_logs.reached(os.path.join(wd, name + '.out.log')):.4f} of {stop:.4f} d "
              f"-> next lever", flush=True)
    raise RuntimeError(f"{wd}: {base} incomplete on every ladder lever")


def _with_precond(cfg, pc):
    import dataclasses
    return dataclasses.replace(cfg, precond=pc)


def run_monolithic(cfg, kind, wd, nframes=40, script=__file__):
    """Storm (40 dumps) + recession (40 dumps) as two ParFlow runs restarted from the storm's last frame, exactly
    the reference decks' phase loop and realization ladder (ss5 -> ss20 -> SMG; a stalled attempt stays on disk under
    its own name); returns the lane meters on BOTH meters (overlandsum lane sums; the references' Manning
    reconstruction on the saved frames), the books, the solver summary and the lever each phase completed on."""
    ln = lanes(cfg, kind)
    t0 = time.perf_counter()
    storm_name, lever_s = _run_phase(cfg, wd, "storm", ("hydrostatic", Z_WT), STORM, STORM / nframes, ("const", -RATE), script)
    rec_name, lever_r = _run_phase(cfg, wd, "rec", ("pfb", f"{storm_name}.out.press.{nframes:05d}.pfb"), REC, REC / nframes,
                                   ("const", 0.0), script)
    names = dict(storm=storm_name, rec=rec_name)
    levers = dict(storm=MONO_NAMES[lever_s], rec=MONO_NAMES[lever_r])
    wall = time.perf_counter() - t0
    times, press, osum = [], [], []
    for phase, t_off, dur in (("storm", 0.0, STORM), ("rec", STORM, REC)):
        name = names[phase]
        for i in range(0, nframes + 1):
            if phase == "rec" and i == 0:
                continue
            P, S, O, _ = ph.read_frame(wd, name, i, require_overland=(i > 0))
            times.append(t_off + i * dur / nframes); press.append(P)
            osum.append(np.zeros((cfg.ny, cfg.nx)) if O is None else O[0])
            if phase == "storm" and i == 0:
                S0, P0 = ph.storage_of(cfg, S), float(ph.pond_of(P).sum() * cfg.area)
            if phase == "rec" and i == nframes:
                S1, P1 = ph.storage_of(cfg, S), float(ph.pond_of(P).sum() * cfg.area)
    times, press, osum = np.array(times), np.array(press), np.array(osum)
    rain = RATE * STORM * cfg.L * cfg.W
    over_total = float(osum.sum())
    edge_rows = osum[:, -1, :]                                          # the y = W edge row per frame
    other = over_total - float(edge_rows.sum())                          # outflow through any other boundary cell (must be ~0)
    res = dict(rain_m3=rain, wall_s=wall, over_total_m3=over_total, over_not_edge_m3=other,
               books_resid_m3=rain - (S1 - S0) - (P1 - P0) - over_total, storm_end_out_m3=float(osum[: nframes + 1].sum()),
               dS_m3=S1 - S0, dPond_m3=P1 - P0, pond_peak_m=float(np.maximum(press[:, -1], 0).max()))
    res["books_over_rain"] = res["books_resid_m3"] / rain
    n_man_si = cfg.n_man * 86400.0
    if kind == "pad":
        sy = PAD["pad_sy"]
        for lane, cols in ln.items():
            res[f"{lane}_osum_m3"] = float(edge_rows[:, cols].sum())
            res[f"{lane}_manning_m3"] = float(fa.lane_edge_flux(times, press, cols, sy, n_man_si, cfg.dx)[-1])
        res["q_gap_m3"], res["q_gap_manning_m3"] = res["gap_osum_m3"], res["gap_manning_m3"]
    else:
        edge_sy = cfg.toe_drop / (cfg.toe_rows * cfg.dy)
        res["all_osum_m3"] = float(edge_rows.sum())
        res["all_manning_m3"] = float(fa.overland_edge_flux(times, press, edge_sy, n_man_si, cfg.dx)[-1])
        res["q_edge_m3"], res["q_edge_manning_m3"] = res["all_osum_m3"], res["all_manning_m3"]
    kin = {}
    for phase, name in names.items():
        ks = pf_logs.kinsol_summary(pf_logs.kinsol_log_for(os.path.join(wd, f"{name}.out.log")))
        kin[phase] = dict(solves=ks["n"], failed=ks["failed"], longest_failed=ks["longest_failed"], last=ks["last"], run=name)
    res["kinsol"], res["levers"] = kin, levers
    np.savez(os.path.join(wd, "series.npz"), times=times, edge_rows=edge_rows, press_top_end=press[-1, -1],
             pond_top=np.maximum(press[:, -1], 0.0))
    return res


# ---- the network chain (prereg §0.1-2) ------------------------------------------------------------------------
def chain(cfg, kind, S_drain, r_out=R_OUT, far="ring", profile="continuous", dw_nf=None):
    """The V1a chain on the sump line: one segment per sump row (the pad's last segment covers the diversion/berm
    fill rows 18-20); Σ V_max = S_drain; beds from the host's surface profile; the kernel/ring cells per segment.
    profile="discrete" (W4b-1c §2.2): the beds from the face-rule profile and the FO outfall's lip at the toe row's
    TOP-CELL CENTRE (z_toe - dz_top/2, ParFlow's ponding datum) instead of the toe bed."""
    if profile not in ("continuous", "discrete"):
        raise ValueError("profile must be continuous|discrete")
    if kind == "contour":
        return chain_contour(cfg, S_drain, r_out=r_out, far=far, profile=profile)
    if kind == "rc":
        return chain_rc(cfg, S_drain, dw_nf, r_out=r_out)
    z = cfg.surface_profile() if profile == "continuous" else cfg.discrete_surface_profile()
    if kind == "pad":
        rows_seg = [[j] for j in range(18)] + [[18, 19, 20]]
        D, L_tot = 0.65, 4.2
    elif kind == "pad_open":                                      # W4b-2 §2.2: sb1, the fill on through pad rows 21-22
        rows_seg = [[j] for j in range(18)] + [[18, 19, 20], [21], [22]]
        D, L_tot = 0.65, 4.6
    else:
        rows_seg = [[j] for j in range(19)]
        D, L_tot = (RC_D if kind == "rc_fo" else 0.30), 3.8          # W4b-2 §2.4: the RC fill's 5 cells
    w = cfg.dx
    n_f = S_drain / (w * D * L_tot)
    segs, seg_sump, seg_kernel, seg_ring, z_rim = [], {}, {}, {}, {}
    ring_cols = RING_1M_COLS if far == "ring_1m" else RING_COLS
    for k, rows in enumerate(rows_seg):
        L = len(rows) * cfg.dy
        zs = float(np.mean(z[rows]))
        segs.append(Segment(sid=k, kind="channel", L=L, w=w, D=D, z_bed=zs - D, n_f=n_f, K_f=K_F))
        seg_sump[k] = [(j, SUMP_COL) for j in rows if j in SUMP_ROWS]
        seg_kernel[k] = [(j, i) for j in rows for i in KERNEL_COLS]
        seg_ring[k] = [(j, i) for j in rows for i in ring_cols]
        z_rim[k] = zs
    net = Network(segs)
    for a, b in zip(range(len(segs) - 1), range(1, len(segs))):
        net.connect(a, b)
    if kind == "pad":
        net.add_outlet(len(segs) - 1, Blocked())
        outlet = dict(kind="Blocked")
    elif kind == "pad_open":                                      # the daylight: the lip at the pad surface at the trench's END
        z_out = float(z[rows_seg[-1][0]]) - float(cfg.pad["pad_sy"]) * cfg.dy / 2
        net.add_outlet(len(segs) - 1, FreeOutfall(z_out=z_out, L_end=cfg.dy, K=K_F))
        outlet = dict(kind="FreeOutfall", z_out=z_out, L_end=cfg.dy, K=K_F, lip_below_row22=float(z[rows_seg[-1][0]]) - z_out)
    else:
        z_out = float(z[cfg.ny - 1]) - (D if profile == "continuous" else 0.5 * float(cfg.thick[0]))
        net.add_outlet(len(segs) - 1, FreeOutfall(z_out=z_out, L_end=cfg.dy))
        outlet = dict(kind="FreeOutfall", z_out=z_out, L_end=cfg.dy, K=K_F, lip_below_row18=float(z[cfg.ny - 2]) - z_out)
    spill_to = {c: EXIT for cs in seg_sump.values() for c in cs}
    return_to = {k: EXIT for k in range(len(segs))}                  # prereg §7-4: a full segment's overflow runs to the exit
    if kind == "pad_open":                                           # W4b-2 §2.2: a pad segment's overflow daylights on its own top cell
        for k, rows in enumerate(rows_seg):
            if rows[0] > EXIT[0] + 1:
                return_to[k] = (rows[0], SUMP_COL)
    far_field = None if far == "kernel" else dict(cells=seg_ring, weights="uniform" if far == "ring_uniform" else "thickness")
    info = dict(n_segments=len(segs), n_f_eff=n_f, D=D, L_total=L_tot, V_max_total=float(net.V_max().sum()), outlet=outlet,
                far=far, r_out=r_out, ring_cols=list(ring_cols), kernel_cols=list(KERNEL_COLS), profile=profile,
                z_surf=[float(v) for v in z])
    return net, seg_sump, seg_kernel, z_rim, spill_to, far_field, info, return_to


def chain_contour(cfg, S_drain, r_out=R_OUT, far="ring", profile="discrete"):
    """W4b-1f §2.3: the contour twin's chain -- one channel segment per row along the trench (y), the bed at the flat
    water table (D = CONTOUR_D, level along y: no axial gradient), n_f from the resolved twin's S_drain, a Blocked end;
    sump column 5, kernel 4-6, ring 3 and 7; each sump cell's spill and each segment's return to its row's downslope
    neighbour (column 6), the 'independent receiving boundary'."""
    z = cfg.surface_profile() if profile == "continuous" else cfg.discrete_surface_profile()
    D, L_tot = CONTOUR_D, cfg.W
    w = cfg.dx
    n_f = S_drain / (w * D * L_tot)
    segs, seg_sump, seg_kernel, seg_ring, z_rim = [], {}, {}, {}, {}
    for k in range(cfg.ny):
        zs = float(z[k])
        segs.append(Segment(sid=k, kind="channel", L=cfg.dy, w=w, D=D, z_bed=zs - D, n_f=n_f, K_f=K_F))
        seg_sump[k] = [(k, CONTOUR_SUMP_COL)]
        seg_kernel[k] = [(k, i) for i in CONTOUR_KERNEL_COLS]
        seg_ring[k] = [(k, i) for i in CONTOUR_RING_COLS]
        z_rim[k] = zs
    net = Network(segs)
    for a, b in zip(range(len(segs) - 1), range(1, len(segs))):
        net.connect(a, b)
    net.add_outlet(len(segs) - 1, Blocked())
    spill_to = {(k, CONTOUR_SUMP_COL): (k, CONTOUR_EXIT_COL) for k in range(cfg.ny)}
    return_to = {k: (k, CONTOUR_EXIT_COL) for k in range(cfg.ny)}
    far_field = None if far == "kernel" else dict(cells=seg_ring, weights="uniform" if far == "ring_uniform" else "thickness")
    info = dict(n_segments=len(segs), n_f_eff=n_f, D=D, L_total=L_tot, V_max_total=float(net.V_max().sum()), outlet=dict(kind="Blocked"),
                far=far, r_out=r_out, ring_cols=list(CONTOUR_RING_COLS), kernel_cols=list(CONTOUR_KERNEL_COLS), profile=profile,
                z_surf=[float(v) for v in z], exit_col=CONTOUR_EXIT_COL)
    return net, seg_sump, seg_kernel, z_rim, spill_to, far_field, info, return_to


def chain_rc(cfg, S_drain, dw_nf, r_out=R_OUT):
    """W4b-2 §2.4: the RC box's network -- 20 channel segments of DY over rows 0-19 (D 0.3125, a FLAT bed at H - D: the grid
    is flat with the terrain-following grid off, as the reference's fill box is level), n_f from S_drain (the channel's,
    less C_top), sumps on rows 0-18, the exit (19, 6); the drywell segment (plan 0.25 x 0.2, D 2.6875, bed 0, n_f = dw_nf)
    under row 19, linked at L_v 1.5 m with the interface area 0.05 m^2 (§7 deviation 1: capped), backing up into segment 19;
    no outlet (the closed box). info['drywells'] = the coupler's slice spec."""
    if dw_nf is None or dw_nf <= 0:
        raise ValueError("the RC chain needs the drywell's drainable porosity dw_nf")
    w, D, n_ch = cfg.dx, RC_D, cfg.ny
    n_f = S_drain / (w * D * cfg.W)
    z_bed = cfg.H - D
    segs, seg_sump, seg_kernel, seg_ring, z_rim = [], {}, {}, {}, {}
    for j in range(n_ch):
        segs.append(Segment(sid=j, kind="channel", L=cfg.dy, w=w, D=D, z_bed=z_bed, n_f=n_f, K_f=K_F))
        seg_sump[j] = [(j, SUMP_COL)] if j in SUMP_ROWS else []
        seg_kernel[j] = [(j, i) for i in KERNEL_COLS]
        seg_ring[j] = [(j, i) for i in RING_COLS]
        z_rim[j] = cfg.H
    dw_sid = n_ch
    segs.append(Segment(sid=dw_sid, kind="drywell", L=cfg.dy, w=w, D=RC_DW_D, z_bed=0.0, n_f=dw_nf, K_f=K_F))
    seg_kernel[dw_sid] = [tuple(c) for c in RC_DW_KERNEL]
    seg_ring[dw_sid] = [tuple(c) for c in RC_DW_RING]
    net = Network(segs)
    for a in range(n_ch - 1):
        net.connect(a, a + 1)
    net.connect(n_ch - 1, dw_sid, L=RC_LV, area=RC_AV)
    net.overflow_to = {net.index[dw_sid]: net.index[n_ch - 1]}
    spill_to = {c: EXIT for cs in seg_sump.values() for c in cs}
    return_to = {k: EXIT for k in range(len(segs))}
    far_field = dict(cells=seg_ring, weights="thickness")
    d = cfg.centre_depth_k()
    layers = np.flatnonzero((d >= D - 1e-12) & (d <= cfg.H + 1e-12))
    drywells = {dw_sid: dict(layers=[int(k) for k in layers], kernel=[tuple(c) for c in RC_DW_KERNEL], weights=list(RC_DW_WEIGHTS),
                             ring=[tuple(c) for c in RC_DW_RING], f_wall=RC_F_WALL, sink=n_ch - 1, r_out=r_out)}
    info = dict(n_segments=len(segs), n_f_eff=n_f, D=D, L_total=cfg.W, V_max_total=float(net.V_max().sum()),
                V_max_channel=float(net.V_max()[:n_ch].sum()), V_max_drywell=float(net.V_max()[n_ch]), outlet=dict(kind="none"),
                far="ring", r_out=r_out, ring_cols=list(RING_COLS), kernel_cols=list(KERNEL_COLS), profile="flat",
                z_surf=[float(cfg.H)] * n_ch, drywells=drywells, dw_nf=float(dw_nf), junction=dict(L=RC_LV, area=RC_AV, rule="cap"))
    return net, seg_sump, seg_kernel, z_rim, spill_to, far_field, info, return_to


T_DD = 1.05                                                       # W4b-1c T2': the drain-downs' length [d]


ITERATES_SCHEMA = dict(                                           # iterates.json (M17); schema 2 after the Codex W4b-1d-diag review (2026-10-01, finding 3); 3 = W4b-1d-tol M19
    version=3,
    host_native="host.native = the host run's KINSOL record (steps, Newton total / max, step-tolerance stops, failures, fnormtol, per-step t / nni / ret / fnorm0 / fnorm; pf_logs.kinsol_native); host.rung = the ladder rung used; host.tol_used = the ResidualTol written (cfg.tol x the rung x the host's tol_factor)",
    E="the sub-models' exchange per segment [m^3/d] AFTER the availability correction (Ew / Ed / F likewise)",
    E_proposal="the exchange per segment BEFORE the availability correction (Ew_proposal / Ed_proposal / F_proposal likewise); absent (None) in schema-1 archives",
    accepted="the exchange the network actually gave up [m^3/d]; gap_m3 = sum|E_proposal - accepted| dt",
    correction_applied="True where the availability correction changed E on any segment",
    contact="the WET side's wall kind per segment (head | noflow); contact_dry = the dry part's (seepage where wet_frac < 1, else noflow; None without a dry model) -- the radial model's internal per-step seepage -> noflow re-solve is not archived",
    s_sum="the submerged layer-weight SUM per segment (the vectors follow from V_mid_in and the band geometry: Coupler.layer_weights)", u_sum="the dry layer-weight sum per segment",
    network_full="chain-wide: any segment at V_max at the chunk's end", full_seg="per segment: at V_max at the chunk's end")


ITERATES_JSONL_SCHEMA = "iterates-events-2"                       # Codex W4b-2n review (2026-10-10) §4; W4b-2n's own archives: schema 1
ITERATES_JSONL_SUPERSEDED = ("iterates-events-1",)                 # 9ea6bb6: its 'commit' was the interface's acceptance (follow-up §3); never archived


class IterateLog:
    """The iterate event stream, iterates.jsonl (W4b-2n M29 (a); Codex W4b-2n review 2026-10-10 §4). One JSON event per
    line, each flushed and fsynced as written: a 'header' (schema, settings, the start checkpoint's identity), 'names' (the
    residual's component names), 'iterate' (an M17 record, written when the coupler appends it -- after its native solve,
    before the next), 'update' (fields set later: omega_out, ...), 'accept' (the chunk's interface loop ended: its selected,
    retained iterate), 'chunk_commit' (the chunk booked: after the host step, the read-back and the chunk's bookkeeping;
    Codex W4b-2n follow-up review 2026-10-11 §3) and 'end' (run_logged: ok | stopped | exception). A killed run leaves
    every written evaluation and no 'end'; `read_iterates_jsonl` keeps the records of a chunk without a chunk commit apart
    (an accepted one included). The file must not exist (a stream has one run)."""

    def __init__(self, path, header=None):
        self.path, self.n = path, 0
        self._f = open(path, "x")
        self.write(dict(dict(header or {}), event="header", schema=ITERATES_JSONL_SCHEMA, created=time.strftime("%Y-%m-%dT%H:%M:%S")))

    def write(self, ev):
        self._f.write(json.dumps(ev, default=float) + "\n")
        self._f.flush()
        os.fsync(self._f.fileno())
        self.n += 1

    __call__ = write

    def close(self):
        if not self._f.closed:
            self._f.close()


def run_logged(c, ilog, **run_kw):
    """`c.run(**run_kw)` with `ilog` (an IterateLog, or None for the plain run) as the coupler's iterate sink, ending the
    stream with an 'end' event: 'ok' or 'stopped' on return, 'exception' (the error's text) on any exception, which is
    re-raised. The sink only writes: the run is bit-identical with and without it (test_w4b2n)."""
    if ilog is None:
        return c.run(**run_kw)
    c.iterate_sink = ilog
    end = dict(status="exception", error="interrupted before the run returned")
    try:
        res = c.run(**run_kw)
        end = dict(status=("stopped" if c.stopped else "ok"), stopped=c.stopped)
        return res
    except BaseException as err:
        end = dict(status="exception", error=f"{type(err).__name__}: {err}"[:2000])
        raise
    finally:
        c.iterate_sink = None
        ilog.write(dict(end, event="end", n_records=len(c.fb_iterates)))
        ilog.close()


def read_iterates_jsonl(path):
    """An iterate stream, as written. Schema 1 (W4b-2n's archives: one final record per line, written at chunk starts)
    returns its records as they are. The event schema returns the booked chunks' records (updates applied, `retained` from
    the acceptance) apart from `partial` (the records of a chunk without a chunk commit: a failed or killed chunk, its
    accepted iterate included -- never a booked one), the acceptances (`accepts`), the chunk commits (`commits`), the 'end'
    event (None: killed), `complete` and `truncated` (a last line cut by a kill). A superseded event schema raises."""
    with open(path) as f:
        lines = [ln for ln in f.read().split("\n") if ln.strip()]
    evs, truncated = [], False
    for i, ln in enumerate(lines):
        try:
            evs.append(json.loads(ln))
        except json.JSONDecodeError:
            if i != len(lines) - 1:
                raise
            truncated = True
    if not evs or "event" not in evs[0]:
        return dict(schema=1, header=None, names=None, records=evs, partial=[], accepts=None, commits=None, end=None, complete=None, truncated=truncated)
    header, names, recs, idx, accepts, commits, end = None, None, [], {}, {}, {}, None
    discards = set()                                              # W4b-3b §11-6: (k, attempt) of the attempts discarded by a refinement
    for ev in evs:
        kind = ev["event"]
        if kind == "header":
            if ev.get("schema") != ITERATES_JSONL_SCHEMA:
                raise ValueError(f"{path}: iterate stream schema {ev.get('schema')!r} is not {ITERATES_JSONL_SCHEMA!r}"
                                 + (" (superseded: its 'commit' did not mean a booked chunk)" if ev.get("schema") in ITERATES_JSONL_SUPERSEDED else ""))
            header = ev
        elif kind == "names":
            names = ev["names"]
        elif kind == "iterate":
            r = ev["rec"]
            idx[(r["k"], r["attempt"], r["it"])] = len(recs)
            recs.append(r)
        elif kind == "update":
            recs[idx[(ev["k"], ev["attempt"], ev["it"])]].update(ev["fields"])
        elif kind == "accept":
            accepts[ev["k"]] = ev
            recs[idx[(ev["k"], ev["attempt"], ev["it"])]]["retained"] = True
        elif kind == "chunk_commit":
            commits[ev["k"]] = ev
        elif kind == "attempt_discard":                          # W4b-3b M50
            discards.add((ev["k"], ev["attempt"]))
        elif kind == "end":
            end = ev
        else:
            raise ValueError(f"{path}: unknown event {kind!r}")
    lineage = bool(discards) or any("attempt_id" in r for r in recs)   # W4b-3b §11-6: a G3 stream; a legacy stream is returned as before
    disc = [r for r in recs if (r["k"], r["attempt"]) in discards]
    kept = [r for r in recs if (r["k"], r["attempt"]) not in discards]
    out_rec = [r for r in kept if r["k"] in commits]
    out_par = [r for r in kept if r["k"] not in commits]
    if lineage:
        for rr, lab in ((out_rec, "committed"), (out_par, "partial"), (disc, "discarded")):
            for r in rr:
                r["disposition"] = lab
    return dict(schema=header["schema"] if header else None, header=header, names=names,
                records=out_rec, partial=out_par, **({} if not lineage else dict(discarded=disc)),
                accepts=[accepts[k] for k in sorted(accepts)], commits=[commits[k] for k in sorted(commits)], end=end,
                complete=bool(end is not None and end.get("status") in ("ok", "stopped")), truncated=truncated)


def coupler_for(cfg, kind, S_drain, host, far="ring", r_out=R_OUT, refine=1.0, entry_gate=True, mapping="band", submodel_dt_frac=1.0 / 64,
                elevation=False, profile="continuous", picard=None, drain_down=None, feedback=None, archive_iterates=False, prescribed=None,
                capacity_law="registered", min_chunk_frac=None, contact="lumped", rain_schedule=None, extra_switches=(), chain_kw=None,
                water_limited=False, correction_wall="mean", wet_gain_diag=False, contact_override="registered", substeps=None,
                substep_record=False, network_record=False, native_handoff="lag", drain_pieces=1, drain_mode="refresh"):
    """The coupled run's Coupler on `host` (run_coupled's construction; W4b-1e M21 builds its fixed-history coupler here with
    `prescribed`, so the two cannot drift apart). Returns (coupler, net, chain info, rain, drain_down?). W4b-2 B1:
    `rain_schedule` ((t0, t1, rate), ...) replaces the single storm (None: `rain_of`, switch [STORM], bit-identical);
    `extra_switches` are registered schedule boundaries without a rain change. W4b-2i (prereg 2026-10-29 §9-1, §9-3): `substeps`
    (M42) = the network's backward-Euler substeps per chunk, handed to the Coupler only when given (None: its default 20, bit for
    bit); `substep_record` (M40) is handed to the Coupler. W4b-2j: `network_record` (M43) is handed to the Coupler. W4b-2d:
    `native_handoff` (M47) is handed to the Coupler only when it is not "lag" (the default: no keyword, bit for bit). W4b-2g:
    `drain_pieces` and `drain_mode` (M49) are handed to the Coupler only when drain_pieces > 1."""
    if substeps is not None and (isinstance(substeps, bool) or not isinstance(substeps, (int, np.integer)) or int(substeps) < 1):
        raise ValueError(f"network_substeps must be None or an integer >= 1, not {substeps!r}")
    net, seg_sump, seg_kernel, z_rim, spill_to, far_field, info, return_to = chain(cfg, kind, S_drain, r_out=r_out, far=far, profile=profile,
                                                                                  **(chain_kw or {}))
    sub = dict(soil=ph.vg_of(cfg), n=N_SUB, r_out=r_out)
    dd = drain_down is not None                                   # W4b-1c T2': no rain, the chain filled at t = 0
    if dd:
        rain, switches = (lambda t: 0.0), []
    elif rain_schedule is None and not extra_switches:
        rain, switches = rain_of, [STORM]
    else:
        sched = SINGLE if rain_schedule is None else rain_schedule
        rain, switches = rain_fn(sched), schedule_switches(sched, extra_switches)
    c = Coupler(host, net, seg_sump, seg_kernel, z_rim, submodel=sub, dt_h=ph.rnd((DT_REC if dd else DT_STORM) * refine), spill_to=spill_to, return_to=return_to,
                d_s=D_S, dt_h_fn=lambda t: ph.rnd((DT_STORM if rain(t) > 0 else DT_REC) * refine),
                adaptive_ratio=0.3 * refine, switch_times=switches, drain_q_hat_weight=0.0, drain_policy=POLICY,
                chunk_rule_extrapolate=True, chunk_rule_margin=0.05, d_s_full=0.0, far_field=far_field,
                entry_gate=entry_gate, exchange_correction=True, mapping=mapping, submodel_dt_frac=submodel_dt_frac,
                elevation=elevation, picard=picard, feedback=feedback, archive_iterates=archive_iterates, prescribed=prescribed,
                capacity_law=capacity_law,                                # W4b-1f M24 ('registered' = the recorded runs)
                min_chunk_frac=min_chunk_frac, footprint_sealed=bool(getattr(cfg, "seal_footprint", False)),   # W4b-1g M25, M23
                contact=contact,                                          # W4b-1g K1 ('lumped' = the recorded runs)
                drywells=info.get("drywells"),                            # W4b-2 M5 (None = no drywell)
                water_limited=water_limited,                              # W4b-2w M32 (False = the registered contact)
                correction_wall=correction_wall, wet_gain_diag=wet_gain_diag,   # W4b-2c M34 / M35 ("mean" / False = before them)
                contact_override=contact_override,                        # W4b-2t M36 ("registered" = the recorded runs)
                substep_record=substep_record,                            # W4b-2i M40 (False = no record)
                network_record=network_record,                            # W4b-2j M43 (False = no record)
                **({} if substeps is None else dict(substeps=int(substeps))),   # W4b-2i M42 (None = the default 20)
                **({} if native_handoff == "lag" else dict(native_handoff=native_handoff)),   # W4b-2d M47 ("lag" = the recorded runs)
                **({} if _pieces(drain_pieces) == 1 else dict(drain_pieces=_pieces(drain_pieces), drain_mode=drain_mode)))   # W4b-2g M49
    return c, net, info, rain, dd


def _pieces(drain_pieces):
    """W4b-2g M49 (Codex's landed review, finding 4): the piece count checked as an integer before any conversion."""
    if isinstance(drain_pieces, bool) or not isinstance(drain_pieces, (int, np.integer)):
        raise ValueError(f"drain_pieces must be an integer 1, 2 or 4, not {drain_pieces!r} (W4b-2g M49)")
    return int(drain_pieces)


def run_coupled(cfg, kind, S_drain, wd, far="ring", r_out=R_OUT, refine=1.0, entry_gate=True, log=None, mapping="band",
                submodel_dt_frac=1.0 / 64, elevation=False, profile="continuous", picard=None, drain_down=None, feedback=None,
                archive_iterates=False, checkpoints=False, start=None, src_dir=None, schedule=None, t_end=None, host_tol_factor=1.0,
                ic=None, capacity_law="registered", min_chunk_frac=None, contact="lumped", rain_schedule=None, extra_switches=(),
                top_cells=None, chain_kw=None, incremental=False, stop_flagged=None, wall_cap_s=None, stop_t=None, log_header=None, probe=None,
                water_limited=False, probe_attempt=0, correction_wall="mean", wet_gain_diag=False, contact_override="registered",
                final_checkpoint=False, substep_record=False, host_max_step_frac=None, network_substeps=None, network_record=False,
                chunk_controls=None, host_restart_split=1, native_handoff="lag", drain_pieces=1, drain_mode="refresh", host_abort_rung=False):
    """One coupled run (prereg §2): the pond-only drain with the ladder, the adaptive chunk on the extrapolated
    inflow with the 5 % margin, snapped to the rain switch, one clock; the chain with the two-part wall and the
    exchange correction; the far-field option `far` (ring | kernel | ring_uniform | ring_1m). `refine` scales the
    nominal chunks AND the adaptive ratio (the rain-off refinement check, §2.4). W4b-1d-diag (prereg 2026-09-30):
    `archive_iterates` writes iterates.json (M17), `checkpoints` writes checkpoints/c<row>.npz per chunk start (M18;
    row = the chunk's index in the archived series, 1-based), `start` / `src_dir` / `schedule` / `t_end` replay from a
    checkpoint (the host restored through restore_from before any chunk). W4b-1d-tol M19: `host_tol_factor` scales the
    host's residual tolerance on every ladder rung (a labelled diagnostic; 1.0 = the registered deck). W4b-2 B1 / B4:
    `rain_schedule` / `extra_switches` (coupler_for; a schedule needs `t_end`); `top_cells` records `top_storage` over those
    top-layer cells at every chunk boundary (the chunk-start snapshot; the end state). W4b-2n M29: `incremental` appends the
    iterate records to iterates.jsonl (needs `archive_iterates`); `stop_flagged` / `wall_cap_s` end the run after that many
    consecutive flagged chunks / that wall time, `stop_t` at the first chunk end >= stop_t (`out['stopped']`). The wall cap
    is SOFT: it is checked at chunk ends, so a chunk in progress runs to its end. Codex W4b-2n review (2026-10-10) §4:
    iterates.jsonl is the IterateLog event stream (every evaluation written as it completes; `log_header` adds the
    caller's identity, e.g. a start checkpoint's path and digest); W4b-2n's own runs wrote schema 1 at chunk starts.
    W4b-2e M31: `probe` = fn(evaluate, info) is handed to Coupler.run (the map probe at the first chunk's attempt 0); the run
    books nothing and run_coupled returns (dict(probe=fn's value, wall_s), None, host) with no archive written.
    W4b-2w: `water_limited` (M32) is handed to the Coupler; `probe_attempt` to Coupler.run (the probe at that attempt).
    W4b-2c: `correction_wall` (M34) and `wet_gain_diag` (M35) are handed to the Coupler. W4b-2t: `contact_override` (M36).
    W4b-2v M39: `final_checkpoint` writes one more checkpoint, c<n+1>.npz, with the end state (a stopped run's at its stop); it
    needs `checkpoints` and no `top_cells` (prereg 2026-10-21 §8 deviation 1 (h)); default False, bit-identical.
    W4b-2i (prereg 2026-10-29 §9): `substep_record` (M40) writes the sub-models' step record to coupled.npz (`m40_booked`,
    `m40_proposal`, `m40_other`, `m40_names`); `host_max_step_frac` (M41') caps the host's native step at rnd(chunk * f), the
    start clamped (ParFlowHost max_step_frac); `network_substeps` (M42) sets the network's substeps. Each default is bit-identical.
    W4b-2j (prereg 2026-10-30 §2.1): `network_record` (M43) writes the booked network solves' within-chunk path to coupled.npz
    (`m43_t`, `m43_V`, `m43_off`); off, no key.
    W4b-2u (prereg 2026-11-12 §2.1-§2.2, §8-1): `chunk_controls` (M44) passes one dict per scheduled chunk to Coupler.run (needs
    `schedule`) and writes `m44_radial_frac`, `m44_host_cap`, `m44_substeps`; `host_restart_split` 2 (M45) runs each chunk as two native
    runs (ParFlowHost restart_split) and writes the host's `piece_rows`. Each default is bit-identical (no key, no keyword passed).
    W4b-2d (prereg 2026-11-17 §1, §10-2, §10-4): `native_handoff` "same" (M47) delivers each chunk's capture in the same chunk and writes
    `seg_capture`, `seg_delivered` and `seg_carry` to coupled.npz; "lag" (the default) passes no keyword and writes no key.
    W4b-2g (prereg 2026-11-19 §10-3, §10-4): `drain_pieces` (M49; equal to `host_restart_split`, 1, 2 or 4) and `drain_mode` go to
    coupler_for; with several pieces coupled.npz gets `m49_pieces` (every retained iterate's per-piece books)."""
    if network_substeps is not None and (isinstance(network_substeps, bool) or not isinstance(network_substeps, (int, np.integer))
                                         or int(network_substeps) < 1):
        raise ValueError(f"network_substeps must be None or an integer >= 1, not {network_substeps!r}")
    if isinstance(host_restart_split, bool) or host_restart_split not in (1, 2, 4):
        raise ValueError(f"host_restart_split must be 1, 2 or 4, not {host_restart_split!r}")
    if _pieces(drain_pieces) > 1 and int(drain_pieces) != int(host_restart_split):
        raise ValueError(f"drain_pieces={drain_pieces!r} needs host_restart_split={drain_pieces!r} (W4b-2g M49), not {host_restart_split!r}")
    if chunk_controls is not None and schedule is None:
        raise ValueError("chunk_controls (W4b-2u M44) needs schedule=")
    if final_checkpoint and (not checkpoints or top_cells is not None):
        raise ValueError("final_checkpoint needs checkpoints=True and no top_cells")
    if probe is not None and (incremental or checkpoints or top_cells is not None):
        raise ValueError("probe= books nothing: no incremental stream, checkpoints or top-cell series")
    if incremental and not archive_iterates:
        raise ValueError("incremental needs archive_iterates")
    if rain_schedule is not None and t_end is None:
        raise ValueError("a rain schedule needs t_end")
    host = ph.ParFlowHost(cfg, wd, ic=(("hydrostatic", Z_WT) if ic is None else ic), tol_factor=host_tol_factor,   # W4b-1f: `ic` for the contour twin
                          **({} if host_max_step_frac is None else dict(max_step_frac=host_max_step_frac)),   # W4b-2i M41'
                          **({} if host_restart_split == 1 else dict(restart_split=int(host_restart_split))),   # W4b-2u M45
                          **({} if not host_abort_rung else dict(abort_rung=True)))   # W4b-3b M51 (off: no keyword)
    c, net, info, rain, dd = coupler_for(cfg, kind, S_drain, host, far=far, r_out=r_out, refine=refine, entry_gate=entry_gate, mapping=mapping,
                                         submodel_dt_frac=submodel_dt_frac, elevation=elevation, profile=profile, picard=picard,
                                         drain_down=drain_down, feedback=feedback, archive_iterates=archive_iterates, capacity_law=capacity_law,
                                         min_chunk_frac=min_chunk_frac, contact=contact, rain_schedule=rain_schedule,
                                         extra_switches=extra_switches, chain_kw=chain_kw, water_limited=water_limited,
                                         correction_wall=correction_wall, wet_gain_diag=wet_gain_diag, contact_override=contact_override,
                                         substeps=network_substeps, substep_record=substep_record, network_record=network_record,
                                         native_handoff=native_handoff, drain_pieces=drain_pieces, drain_mode=drain_mode)
    t_end = (T_DD if dd else T_END) if t_end is None else float(t_end)
    storm_end = STORM if rain_schedule is None else schedule_end(rain_schedule)
    on_start = None
    hooks, top_series = [], []
    if checkpoints:
        ckdir = os.path.join(wd, "checkpoints")
        os.makedirs(ckdir, exist_ok=True)
        def _ck(k, ck):                                           # c<row>: the state at the START of series row k + 1
            np.savez(os.path.join(ckdir, f"c{k + 1:04d}.npz"), ck=np.array(ck, dtype=object))
        hooks.append(_ck)
    if top_cells is not None:
        hooks.append(lambda k, ck: top_series.append((float(ck["t"]), top_storage(cfg, ck["host"]["press"], ck["host"]["satur"], top_cells))))
    ilog = None
    if incremental:
        ilog = IterateLog(os.path.join(wd, "iterates.jsonl"), header=dict(
            settings=dict(kind=kind, far=far, r_out=r_out, refine=refine, mapping=mapping, submodel_dt_frac=submodel_dt_frac, elevation=bool(elevation),
                          profile=profile, feedback=(dict(feedback) if feedback else None), host_tol_factor=float(host_tol_factor),
                          capacity_law=capacity_law, min_chunk_frac=min_chunk_frac, contact=contact, t_end=t_end, chain_kw=chain_kw,
                          stop=dict(stop_flagged=stop_flagged, wall_cap_s=wall_cap_s, stop_t=stop_t, wall_cap="soft (chunk ends)"),
                          **({} if not host_abort_rung else dict(host_abort_rung=True))),   # W4b-3c (d): the M51 option, only when on
            start=(None if start is None else dict(t=float(start["t"]), src_dir=src_dir)), sids=[s.sid for s in net.segments],
            band=[int(b) for b in host.band], caller=log_header))
    if hooks:
        def on_start(k, ck):
            for f in hooks:
                f(k, ck)
    t0 = time.perf_counter()
    stop_when = (None if (stop_flagged is None and wall_cap_s is None and stop_t is None)
                 else Coupler_stop_rule(consecutive=stop_flagged, wall_cap_s=wall_cap_s, t_stop=stop_t))
    if probe is not None:
        got = c.run(t_end=t_end, rain=rain, V0=(net.V_max() * float(drain_down) if (dd and start is None) else None), start=start,
                    src_dir=src_dir, schedule=schedule, probe=probe, probe_attempt=probe_attempt)
        return dict(probe=got, wall_s=time.perf_counter() - t0), None, host
    res = run_logged(c, ilog, t_end=t_end, rain=rain, V0=(net.V_max() * float(drain_down) if (dd and start is None) else None),
                     start=start, src_dir=src_dir, schedule=schedule, on_chunk_start=on_start, stop_when=stop_when,
                     final_checkpoint=final_checkpoint, **({} if chunk_controls is None else dict(chunk_controls=chunk_controls)))   # W4b-2u M44
    wall = time.perf_counter() - t0
    L, H = res.ledger, host.ledger()
    ln = lanes(cfg, kind)
    rows = host.rows
    scale = L["rain"] if L["rain"] > 0 else max(float(L.get("V0", 0.0)), 1e-30)   # a drain-down has no rain: the books against V0
    if top_cells is not None:
        top_series.append((float(host.t), top_storage(cfg, host.press, host.satur, top_cells)))
    i6 = int(np.argmin(np.abs(res.times - storm_end)))
    m_s = (res.times[1:] <= STORM + 1e-9) if rain_schedule is None else np.array([rain(t) > 0 for t in res.times[:-1]], bool)
    dts = np.diff(res.times)
    out = dict(construction=info, mapping=mapping, submodel_dt_frac=submodel_dt_frac, refine=refine, elevation=bool(elevation), host_tol_factor=float(host_tol_factor),
               capacity_law=capacity_law, min_chunk_frac=min_chunk_frac, contact=contact, seal_footprint=bool(getattr(cfg, "seal_footprint", False)),
               profile=profile, picard=(dict(picard) if picard else None), drain_down=drain_down, t_end=t_end,
               feedback=(dict(feedback) if feedback else None),
               feedback_iters_mean=float(res.fb_iters[1:].mean()) if feedback else 0.0, feedback_iters_max=int(res.fb_iters[1:].max()) if feedback else 0,
               feedback_flagged=int(L.get("feedback_flagged", 0)), feedback_halvings=int(L.get("feedback_halvings", 0)),
               feedback_host_restores=int(L.get("feedback_host_restores", 0)), feedback_resid_max=float(res.fb_resid[1:].max()) if feedback else 0.0,
               feedback_flagged_rec=int(res.fb_flag[1:][res.times[1:] > storm_end + 1e-9].sum()) if feedback else 0,
               picard_iters_mean=float(res.picard_iters[1:].mean()) if res.picard_iters.size > 1 else 0.0,
               picard_change_max=float(res.picard_change[1:].max()) if res.picard_change.size > 1 else 0.0,
               picard_shift_max=float(res.picard_shift[1:].max()) if res.picard_shift.size > 1 else 0.0,
               picard_unconverged=int((res.picard_change[1:] > (picard or {}).get("tol", 0.02)).sum()) if picard else 0,   # Codex W4b-1c review finding 3
               picard_at_limit=int((res.picard_iters[1:] >= (picard or {}).get("max_iter", 3)).sum()) if picard else 0,
               V_storm_end_m3=float(res.V_seg[i6].sum()), V_max_frac_peak=float(res.V_seg.sum(axis=1).max() / info["V_max_total"]),
               exchange_wet_storm_m3=float((res.exchange_wet[1:] * dts)[m_s].sum()), exchange_dry_storm_m3=float((res.exchange_dry[1:] * dts)[m_s].sum()),
               exchange_wet_rec_m3=float((res.exchange_wet[1:] * dts)[~m_s].sum()), exchange_dry_rec_m3=float((res.exchange_dry[1:] * dts)[~m_s].sum()),
               timing={k: float(v) for k, v in c.timing.items()},
               rain_m3=L["rain"], rain_err_m3=L["rain"] - (0.0 if dd else (RATE * STORM if rain_schedule is None else schedule_depth(rain_schedule)) * cfg.L * cfg.W), wall_s=wall,
               chunks=len(rows), chunk_min_d=float(min(r["dt"] for r in rows)), chunk_max_d=float(max(r["dt"] for r in rows)),
               retried=H["retried"], retried_frac=H["retried"] / len(rows), rejected=L["rejected"], trips_accepted=L["trips_accepted"],
               over_pond_on_trip_m3=L["over_pond_on_trip"], p_top_min_sump=H["p_top_min_sump"], dry_out=host.dry_out,
               pond_peak_m=float(max(max(r["pond_sump"]) for r in rows)), pond_sump_end_m3=float(res.pond_sump[-1]),
               resid_over_rain=L["resid"] / scale, host_resid_over_rain=H["resid"] / scale, host_dump_retries=int(H.get("dump_retries", 0)),
               host_resid_ss_over_rain=H["resid_ss"] / scale, ledger_gap_m3=abs(L["resid"] - H["resid"]),
               t_end_host=host.t, t_end_coupler=float(res.times[-1]),
               dS_network_m3=L["dS_network"], V_max_total_m3=info["V_max_total"], network_fill=L["dS_network"] / info["V_max_total"],
               Q_outlet_m3=L["Q_outlet"], spill_m3=L["spill"], return_m3=L["return"], pending_m3=L["pending"],
               exchange_m3=L["exchange"], exchange_wet_m3=L["exchange_wet"], exchange_dry_m3=L["exchange_dry"],
               exchange_proposed_m3=L["exchange_proposed"], exchange_gap_m3=L["exchange_gap"], exchange_gap_after_m3=L["exchange_gap_after"],
               exchange_gap_over_exchange=L["exchange_gap"] / max(abs(L["exchange"]), 1e-30),
               exchange_gap_after_over_exchange=L["exchange_gap_after"] / max(abs(L["exchange"]), 1e-30),
               far_field_m3=L["far_field"], far_over_wall=L["far_field"] / max(abs(L["exchange_wet"] + L["exchange_dry"]), 1e-30),
               submodel_closure=res.submodel_closure, submodel_closure_max_over_chunks=float(np.nanmax(res.seg_closure)) if res.seg_closure.size else float("nan"),
               dS_sump_soil_m3=H["dS_sump_soil"], dS_host_m3=L["dS_host"],
               runoff_m3=L["runoff_out"], ic_check=host.ic_check, first_cell_mm=1000 * 2 * (c.subs[0].r_c[0] - c.subs[0].r_w),
               V_end_by_segment=[float(v) for v in res.V_seg[-1]], t_full_first=res.first_time(res.network_full),
               network_full_end=bool(res.network_full[-1]))
    out.update(substep_record=bool(substep_record), host_max_step_frac=host_max_step_frac, network_substeps=network_substeps,
               network_substeps_used=int(c.substeps), network_record=bool(network_record))   # W4b-2i: M40 / M41' / M42; W4b-2j M43 (provenance)
    if chunk_controls is not None:                                # W4b-2u M44 (provenance; off: no key)
        out["m44_chunks"] = len(chunk_controls)
    if int(drain_pieces) > 1:                                     # W4b-2g M49 (provenance; off: no key)
        out.update(drain_pieces=int(drain_pieces), drain_mode=drain_mode)
    if native_handoff != "lag":                                   # W4b-2d M47 (provenance; off: no key)
        out.update(native_handoff=native_handoff, m47_carry_end_m3=[float(x) for x in res.seg_carry[-1]],
                   m47_tol_cap_m3=float(c.m47_tol_cap))
    if host_restart_split != 1:                                   # W4b-2u M45 (provenance; off: no key)
        out.update(m45_restart_split=int(host_restart_split), native_runs=len(host.piece_rows))
    for lane, cols in ln.items():
        out[f"{lane}_m3"] = ph.lane_sum(rows, cols)
    out["over_not_edge_m3"] = float(sum(r["over_total"] for r in rows)) - out["all_m3"]
    if cfg.velocities:
        bal = {}
        for idx, cell in enumerate(cfg.sump_cells):
            b = ph.column_balance(rows, cell, sump_index=idx, area=cfg.area)
            bal[f"{cell[0]},{cell[1]}"] = {part: dict(dS=float(b[part]["dS"][-1]), faces=float(b[part]["faces"][-1]), source=float(b[part]["source"][-1]),
                                                     residual=float(b[part]["residual"][-1]), gross=float(b[part]["gross"][-1]),
                                                     liner=float(b[part]["z_lo" if part == "top" else "z_hi"][-1]), x=float(b[part]["x_lo"][-1] + b[part]["x_hi"][-1]),
                                                     y=float(b[part]["y_lo"][-1] + b[part]["y_hi"][-1]), bottom=float(b[part]["z_lo"][-1]) if part == "col" else 0.0)
                                           for part in ("top", "col")}
        out["column_balance"] = bal
        out["c3_residual_over_gross_max"] = float(max(abs(v[part]["residual"]) / max(v[part]["gross"], 1e-30) for v in bal.values() for part in ("top", "col")))
        out["c3_liner_flux_total_m3"] = float(sum(v["top"]["liner"] for v in bal.values()))
        out["c3_top_source_total_m3"] = float(sum(v["top"]["source"] for v in bal.values()))
        out["c3_col_lateral_total_m3"] = float(sum(v["col"]["x"] + v["col"]["y"] for v in bal.values()))
        out["c3_col_source_total_m3"] = float(sum(v["col"]["source"] for v in bal.values()))
    out.update(recession_oscillation=osc_metrics(res.times, res.exchange_wet))
    if kind == "fo":
        idx = int(np.argmin(np.abs(res.times - t_end)))
        out["vessel_fill_end"] = float(res.V_seg[idx].sum() / info["V_max_total"])
        out["vessel_fill_storm_end"] = float(res.V_seg[int(np.argmin(np.abs(res.times - storm_end)))].sum() / info["V_max_total"])
        rec = res.V_seg[res.times >= storm_end - 1e-9]
        out["vessel_fill_min_recession"] = float(rec.sum(axis=1).min() / info["V_max_total"]) if rec.size else float("nan")
        out.update(fo_quantities(res.times, res.V_seg, res.outlet_vol, S_drain))
    if dd:
        Vt = res.V_seg.sum(axis=1)
        out["V_over_S_at"] = {str(tt): float(np.interp(tt, res.times, Vt)) / S_drain for tt in (0.0, 0.05, 0.15, 0.5, 1.05)}
        out["V0_over_S"] = float(L["V0"]) / S_drain
    host.save(os.path.join(wd, "coupled.npz"), times=res.times, pond_sump=res.pond_sump, runoff_rate=res.runoff_rate,
              outlet_rate=res.outlet_rate, exchange_rate=res.exchange_rate, exchange_wet=res.exchange_wet, exchange_dry=res.exchange_dry,
              far_rate=res.far_rate, exchange_gap=res.exchange_gap, V_seg=res.V_seg, spill=res.spill, return_seg=res.return_seg,
              outlet_vol=res.outlet_vol, seg_wet=res.seg_wet, seg_dry=res.seg_dry, seg_far=res.seg_far, seg_psi_far=res.seg_psi_far,
              seg_wet_frac=res.seg_wet_frac, seg_head=res.seg_head, seg_dS_sub=res.seg_dS_sub, seg_closure=res.seg_closure,
              seg_psi_far_dry=res.seg_psi_far_dry, seg_s_sum=res.seg_s_sum, seg_u_sum=res.seg_u_sum,
              picard_iters=res.picard_iters, picard_change=res.picard_change, picard_shift=res.picard_shift,
              fb_iters=res.fb_iters, fb_resid=res.fb_resid, fb_flag=res.fb_flag, fb_halvings=res.fb_halvings, fb_omega=res.fb_omega,
              fb_shift=res.fb_shift, fb_host_restores=res.fb_host_restores, feedback_log=json.dumps(c.fb_log),
              network_inflow=res.network_inflow, network_full=res.network_full, coupler_ledger=json.dumps(L),
              link_vol=res.link_vol, top_storage=np.array(top_series, float).reshape(-1, 2),
              lane_gap=np.array(ph.lane_series(rows, ln.get("gap", ln["all"]))), lane_all=np.array(ph.lane_series(rows, ln["all"])),
              part_dS=res.part_dS, part_Q=res.part_Q, part_F=res.part_F, part_src=res.part_src, part_names=np.array(c.part_names, dtype=object),
              **(c.m40_arrays() if substep_record else {}),                    # W4b-2i M40 (off: no key)
              **(c.m43_arrays() if network_record else {}),                    # W4b-2j M43 (off: no key)
              **((c.m44_arrays() or {}) if chunk_controls is not None else {}),   # W4b-2u M44 (off: no key)
              **(dict(seg_capture=res.seg_capture, seg_delivered=res.seg_delivered, seg_carry=res.seg_carry)
                 if native_handoff != "lag" else {}),                          # W4b-2d M47 (off: no key)
              **(dict(m49_pieces=json.dumps([r_.get("m49") for r_ in c.fb_iterates if r_.get("retained")]))
                 if int(drain_pieces) > 1 else {}),                            # W4b-2g M49 (off: no key)
              **extra_archive(c, host))                                        # W4b-3b M50 / M51 (off: no key)
    out["stopped"] = c.stopped
    if top_cells is not None:
        out["top_storage"] = [[float(a), float(b)] for a, b in top_series]
    if archive_iterates:
        with open(os.path.join(wd, "iterates.json"), "w") as f:
            json.dump(dict(names=c.fb_iterates_names, band=[int(b) for b in host.band], sids=[s.sid for s in net.segments],
                           t_start=float(res.times[0]), feedback=(dict(feedback) if feedback else None), schema=ITERATES_SCHEMA, records=c.fb_iterates), f)
        out["iterates_archived"] = len(c.fb_iterates)
    if log is not None:
        log(f"    coupled {os.path.basename(wd)}: {len(rows)} chunks, {wall:.0f} s, fill {out['network_fill']:.4f}, pond {out['pond_peak_m']:.4f}, "
            f"rej {L['rejected']}, trips {L['trips_accepted']}, gap {out['exchange_gap_over_exchange']:.4f} -> {out['exchange_gap_after_over_exchange']:.2e}")
    return out, res, host


def extra_archive(c, host):
    """W4b-3b (prereg 2026-12-02 §11-4, §12-5): under on_limit 'refine' the refinements and each committed chunk's depth; under the host's
    abort_rung its append-only work log and caught aborts. Off: no key (G2r's archives unchanged)."""
    out = {}
    if getattr(c, "_refine_on", False):
        out.update(refine_log=json.dumps(list(c.refine_log)), refine_depths=np.array(c.refine_depths, int))
    if getattr(host, "abort_rung", False):
        out.update(host_work_log=json.dumps(list(host.work_log), default=str), host_caught_aborts=json.dumps(list(host.caught_aborts), default=str))
    return out


def control_host(cfg_featureless, wd, ic=None, host_tol_factor=1.0, max_step_frac=None, restart_split=1, abort_rung=False):
    """The featureless control's host (W4b-2n M29 (e): at the coupled run's host tolerance factor; 1.0 = the registered deck).
    W4b-3 §2.2: the coupled run's host step cap (M41') and restart split (M45 / M49's pieces); off, no keyword (bit-identical)."""
    if isinstance(restart_split, bool) or restart_split not in (1, 2, 4):
        raise ValueError(f"restart_split must be 1, 2 or 4, not {restart_split!r}")
    return ph.ParFlowHost(cfg_featureless, wd, ic=(("hydrostatic", Z_WT) if ic is None else ic), tol_factor=host_tol_factor,
                          **({} if max_step_frac is None else dict(max_step_frac=max_step_frac)),
                          **({} if restart_split == 1 else dict(restart_split=int(restart_split))),
                          **({} if not abort_rung else dict(abort_rung=True)))   # W4b-3b M51, forwarded to the control (§11-4)


def run_control(cfg_featureless, kind, wd, times, log=None, ic=None, rain_schedule=None, host_tol_factor=1.0, host_max_step_frac=None,
                host_restart_split=1, host_abort_rung=False):
    """The matched featureless control: the same host without the sump line, replaying the coupled run's chunks (W4b-2 B1:
    under `rain_schedule` when given). W4b-3 §2.2: with the coupled run's host step cap and restart split."""
    host = control_host(cfg_featureless, wd, ic=ic, host_tol_factor=host_tol_factor, max_step_frac=host_max_step_frac,
                        restart_split=host_restart_split, **({} if not host_abort_rung else dict(abort_rung=True)))   # off: no keyword
    t0 = time.perf_counter()
    rows = ph.drive_schedule(host, times, rain_of if rain_schedule is None else rain_fn(rain_schedule))
    wall = time.perf_counter() - t0
    H = host.ledger()
    ln = lanes(cfg_featureless, kind)
    rain = (RATE * STORM if rain_schedule is None else schedule_depth(rain_schedule)) * cfg_featureless.L * cfg_featureless.W
    out = dict(wall_s=wall, chunks=len(rows), retried=H["retried"], resid_over_rain=H["resid"] / rain, rain_m3=rain,
               schedule_identity=bool(np.allclose([r["t0"] + r["dt"] for r in rows], np.asarray(times)[1:], atol=1e-9)),
               pond_peak_m=float(max(max(r["pond_sump"]) if r["pond_sump"] else 0.0 for r in rows)), ic_check=host.ic_check,
               runoff_m3=host.runoff_out)
    for lane, cols in ln.items():
        out[f"{lane}_m3"] = ph.lane_sum(rows, cols)
    host.save(os.path.join(wd, "control.npz"), times=np.asarray(times),
              lane_gap=np.array(ph.lane_series(rows, ln.get("gap", ln["all"]))), lane_all=np.array(ph.lane_series(rows, ln["all"])),
              **extra_archive(None, host))                                     # W4b-3b M51 (off: no key)
    if log is not None:
        log(f"    control {os.path.basename(wd)}: {len(rows)} chunks, {wall:.0f} s, identity {out['schedule_identity']}")
    return out


def pair(out, tag, cfg, kind, S_drain, log, control=True, ic_of=None, **kw):
    """A coupled run and its matched control, side by side; returns the merged dict with the deltas."""
    cpl, res, _host = run_coupled(cfg, kind, S_drain, fresh(os.path.join(out, tag)), log=log, ic=(ic_of(cfg) if ic_of else None), **kw)
    if not control:
        return dict(coupled=cpl)
    cfg_ctl = box(kind, cfg.soil, cfg.dx, sumps=False, liner=True, skin=(cfg.thick[0] < 0.01))
    ctl = run_control(cfg_ctl, kind, fresh(os.path.join(out, tag + "_ctl")), res.times, log=log, ic=(ic_of(cfg_ctl) if ic_of else None),
                      rain_schedule=kw.get("rain_schedule"), host_tol_factor=kw.get("host_tol_factor", 1.0),
                      host_max_step_frac=kw.get("host_max_step_frac"), host_restart_split=kw.get("host_restart_split", 1),   # W4b-3 §2.2
                      **({} if not kw.get("host_abort_rung") else dict(host_abort_rung=True)))   # W4b-3b M51
    d = dict(coupled=cpl, control=ctl)
    if kind in ("pad", "pad_open"):
        d["dQ_gap_m3"] = ctl["gap_m3"] - cpl["gap_m3"]
        d["dQ_all_m3"] = ctl["all_m3"] - cpl["all_m3"]
        d["dQ_gap_over_S_drain"] = d["dQ_gap_m3"] / S_drain
    else:
        d["dQ_edge_m3"] = ctl["all_m3"] - cpl["all_m3"]
    return d


# ---- gates -------------------------------------------------------------------------------------------------------
# ---- W4b-1c E5a/E5b (prereg §3): the sloping hydrostatic state under ParFlow's own convention ------------------
def _e5_still(cfg, wt0, wd):
    """One 0.05 d chunk of the host from the discrete sloping hydrostatic field with no rain; the stillness readings."""
    field, wt, dz = ph.sloping_hydrostatic_field(cfg, wt0)
    host = ph.ParFlowHost(cfg, wd, ic=("field", field))
    rows = ph.drive_schedule(host, [0.0, 0.05], lambda t: 0.0)
    k, a, _n = host.attempts[-1]
    vx, vy, vz = ph.read_velocities(wd, f"c{k:04d}a{a}", 1)
    band = cfg.band_layers()
    faces = list(range(min(RING_COLS), max(RING_COLS) + 2))
    line = list(SUMP_ROWS)
    core = list(range(4, 15))                                    # prereg §7 deviation 5: the rows the line's ends do not reach
    ring = [(j, i) for j in line for i in RING_COLS]
    dp = host.press - field
    reg = cfg.regular_column()
    d = dict(wt0=wt0, sumps=bool(cfg.sump_cells), dz_ring=[float(v) for v in dz[0, list(RING_COLS)]], chunks=len(rows), retried=host.ledger()["retried"],
             vx_max_band_line=float(np.abs(vx[np.ix_(band, line, faces)]).max()), vx_max_band_core=float(np.abs(vx[np.ix_(band, core, faces)]).max()),
             vx_max_band_all=float(np.abs(vx[band]).max()), vy_max_band_sump_col=float(np.abs(vy[np.ix_(band, list(range(cfg.ny + 1)), [SUMP_COL])]).max()),
             vy_max_band_regular_col=float(np.abs(vy[np.ix_(band, list(range(cfg.ny + 1)), [reg])]).max()), vy_max_band_all=float(np.abs(vy[band]).max()),
             vz_max_band=float(np.abs(vz[band]).max()),
             dp_ring_max=float(max(np.abs(dp[band, j, i]).max() for (j, i) in ring)), dp_ring_core_max=float(np.abs(dp[np.ix_(band, core, list(RING_COLS))]).max()),
             dp_all_max=float(np.abs(dp).max()), dp_all_max_kji=[int(v) for v in np.unravel_index(np.abs(dp).argmax(), dp.shape)],
             dp_sump_col_max=float(np.abs(dp[np.ix_(band, line, [SUMP_COL])]).max()),
             dp_sump_col_by_row=[float(v) for v in dp[np.ix_(band, list(range(cfg.ny)), [SUMP_COL])].mean(axis=(0, 2))],
             dp_ring_by_row=[float(v) for v in np.abs(dp[np.ix_(band, list(range(cfg.ny)), list(RING_COLS))]).max(axis=(0, 2))],
             vx_by_row=[float(v) for v in np.abs(vx[np.ix_(band, list(range(cfg.ny)), faces)]).max(axis=(0, 2))],
             pond_max=float(host.pond.max()),
             E5a_pass=bool(float(np.abs(vx[np.ix_(band, line, faces)]).max()) <= 1e-4 and float(max(np.abs(dp[band, j, i]).max() for (j, i) in ring)) <= 1e-3),
             E5a_core_pass=bool(float(np.abs(vx[np.ix_(band, core, faces)]).max()) <= 1e-4 and float(np.abs(dp[np.ix_(band, core, list(RING_COLS))]).max()) <= 1e-3))
    return d, host, field, wt


def gate_E5(out):
    res = {}
    # the FO table: 0.25 m down at row 0 so that the toe row (0.191 m lower) is not ponded (prereg §7 deviation 4)
    for kind, wt0 in (("pad", 0.325), ("fo", 0.25)):
        S = 0.210 if kind == "pad" else 0.114
        # E5a' (prereg §7 deviation 5): the featureless twin -- the face rule alone, without the flattened sump line
        d0, _h0, _f0, _w0 = _e5_still(box(kind, "clay", 0.25, sumps=False, velocities=True), wt0, fresh(os.path.join(out, f"E5_{kind}_nosump")))
        cfg = box(kind, "clay", 0.25, sumps=True, velocities=True)
        d, host, field, wt = _e5_still(cfg, wt0, fresh(os.path.join(out, f"E5_{kind}")))
        d["kind"] = kind
        d["featureless"] = d0
        # E5b: the mapping with the elevation transfer on the END state, the chain at the host's table in each row
        net, ss, sk, zr, sp, ff, info, rt = chain(cfg, kind, S, profile="discrete")
        c = Coupler(host, net, ss, sk, zr, submodel=dict(soil=ph.vg_of(cfg), n=N_SUB, r_out=R_OUT), far_field=ff, entry_gate=True,
                    mapping="layers", elevation=True)
        rows_seg = [[j] for j in range(18)] + [[18, 19, 20]] if kind == "pad" else [[j] for j in range(19)]
        V = np.array([seg.V_of_h(seg.z_bed + seg.D - float(np.mean(wt[rs]))) for seg, rs in zip(net.segments, rows_seg)])
        hist = []
        for _ in range(60):
            E, Ew, Ed, F, *_ = c._advance_submodels(0.003472, V, c.contacts(V))
            hist.append((float(Ew.sum()), float(Ed.sum())))
        d.update(E5b_Ew=hist[-1][0], E5b_Ed=hist[-1][1], E5b_first=hist[0], E5b_pass=bool(abs(hist[-1][0]) <= 1e-3 and abs(hist[-1][1]) <= 1e-3),
                 V_over_Vmax=float(V.sum() / net.V_max().sum()))
        res[kind] = d
        dump(out, f"E5_{kind}", d)
    res["pass_as_registered"] = bool(all(v["E5a_pass"] and v["E5b_pass"] for v in res.values() if isinstance(v, dict)))
    res["pass_E5a_prime"] = bool(all(v["featureless"]["E5a_pass"] and v["E5a_core_pass"] for v in res.values() if isinstance(v, dict)))
    dump(out, "E5", res)
    return res


# ---- W4b-1c T2 (prereg §2.4): the controlled-head drain-downs, resolved (the deck, natively) and represented ------------
F1_NPZ = os.path.expanduser("~/parflow-runs/fo6_long20/summaries/trench_clay_feat_w0.3_td0.3_fo_toe0.35_sd0.6_rd1.5_g48x20x16.npz")
DECK = os.path.join(HERE, "feature_trench_tiltedv.py")
T2_ENV = dict(PF_SCENARIOS="clay", PF_TRENCH_W="0.3", PF_TRENCH_DEPTH="0.3", PF_FREE_OUTLET="1", PF_TOE_DROP="0.35",
              PF_STORM_DUR="0.05", PF_RAIN_RATE="0", PF_REC_DUR="1", PF_SUBSTEPS="20")
T2_TAG = "clay_feat_w0.3_td0.3_fo_toe0.35_ic{label}_sd0.05_rr0_rd1_g48x20x16"
T2_CASES = dict(full=(0.0, 1.0), low=(0.25, 1.0 / 6.0))        # label: (the fill's water-table depth, the chain's initial fill fraction)


def t2_fields(f1=F1_NPZ):
    """The two initial fields from the F1 archive's t = 0 frame (the deck's own antecedent), the 400 fill cells overwritten:
    full = saturated to the fill's surface (p = local depth), low = the table 0.25 m down (p = depth - 0.25)."""
    z = np.load(f1, allow_pickle=True)
    P0 = np.array(z["press"][0], float)
    xx, yy, zz, fb = z["x"], z["y"], z["z"], z["feat_box"]
    ix = np.flatnonzero((xx >= fb[0]) & (xx <= fb[1])); iy = np.flatnonzero((yy >= fb[2]) & (yy <= fb[3])); iz = np.flatnonzero((zz >= fb[4]) & (zz <= fb[5]))
    dep = float(z["H"]) - zz[iz]
    out = {}
    for label, (wt, _frac) in T2_CASES.items():
        f = P0.copy()
        for m, k in enumerate(iz):
            f[k][np.ix_(iy, ix)] = dep[m] - wt
        out[label] = f
    return out, dict(dx=float(z["dx"]), dy=float(z["dy"]), dz=float(z["dz"]))


def gate_T2(out, launch=True, network=True):
    """Write the IC fields, launch the two resolved drain-downs in the background (the deck with PF_IC_PFB), run the two
    represented drain-downs; `T2_eval` reads the summaries once they exist."""
    import subprocess
    from parflow.tools.io import write_pfb
    fields, g = t2_fields()
    log = lambda m: print(m, flush=True)
    res = load(out, "T2") or {}
    for label, (wt, frac) in T2_CASES.items():
        wd = os.path.join(out, f"T2_{label}"); os.makedirs(wd, exist_ok=True)
        pfb = os.path.join(wd, f"ic_{label}.pfb")
        write_pfb(pfb, fields[label], dx=g["dx"], dy=g["dy"], dz=g["dz"])
        if launch and not os.path.exists(os.path.join(wd, "runs", T2_TAG.format(label=label))):      # launched once; the deck runs on
            env = {**os.environ, **T2_ENV, "PF_IC_PFB": pfb, "PF_IC_LABEL": label, "PARFLOW_DIR": os.path.expanduser("~/parflow/install")}
            lf = open(os.path.join(wd, "run.log"), "w")
            subprocess.Popen([sys.executable, DECK], cwd=wd, env=env, stdout=lf, stderr=subprocess.STDOUT)
            log(f"    launched the resolved T2 {label} in {wd}")
        if network and f"net_{label}" not in res:
            res[f"net_{label}"] = pair(out, f"T2net_{label}", box("fo", "clay", 0.25, sumps=True), "fo", 0.114, log, control=False,
                                       mapping="layers", elevation=True, profile="discrete", picard=PICARD_1C, drain_down=frac)["coupled"]
            dump(out, "T2", res)
    return res


def evaluate_T2(out):
    """T2a/T2b (prereg §3) once the resolved summaries exist."""
    res = load(out, "T2") or {}
    for label, (wt, frac) in T2_CASES.items():
        p = os.path.join(out, f"T2_{label}", "summaries", "trench_" + T2_TAG.format(label=label) + ".npz")   # the deck's summary prefix
        if not os.path.exists(p):
            res[f"ref_{label}"] = dict(pending=True); continue
        z = np.load(p, allow_pickle=True)
        op = fill_free_water(z)
        zn = np.load(os.path.join(out, f"T2net_{label}", "coupled.npz"), allow_pickle=True)
        Vn = zn["V_seg"].sum(axis=1) / 0.114; tn = zn["times"]
        Ln = json.loads(str(zn["coupler_ledger"]))
        osum = np.asarray(z["overlandsum"], float)                    # per dump interval, per cell: the total is the SUM
        per_frame = osum.reshape(osum.shape[0], -1).sum(axis=1) if osum.ndim >= 2 else osum
        surface_exit = float(per_frame.sum())
        # the REGISTERED meter (prereg §3 T2b): CQ across the 18 -> 19 face, the bank's all-depth trench-column plane
        # (Codex W4b-1c review finding 1: the first evaluator scored the whole-domain surface exit instead)
        import feature_analysis as fa
        vp = z["vely_plane"][:, :, z["trench_cols"]]
        cq_face = fa.plane_flux_from_vely(z["times"], vp, float(z["dx"]), float(z["dz"]), z["dz_scale"])
        cq = float(cq_face[-1])
        k5 = int(np.argmin(np.abs(np.asarray(z["times"]) - 0.5)))
        pond0 = float(np.maximum(np.asarray(z["press"])[0, -1], 0.0).sum() * float(z["dx"]) * float(z["dy"]))
        at = (0.0, 0.05, 0.15, 0.5, 1.05)
        d = dict(times=[float(v) for v in op["times"]], free_rows=[float(v) for v in op["free_rows"]], total_rows=[float(v) for v in op["total_rows"]],
                 fringe_rows=[float(v) for v in op["fringe_rows"]], free_toe=[float(v) for v in op["free_toe"]],
                 wt_elev_rel_row18=[float(v) for v in op["wt_elev_rel_last_chain_row"]],
                 free_at={str(a): float(np.interp(a, op["times"], op["free_rows"])) for a in at},
                 net_at={str(a): float(np.interp(a, tn, Vn)) for a in at},
                 wt_elev_at_end=float(op["wt_elev_rel_last_chain_row"][-1]),
                 cq_face_total_m3=cq, cq_over_S=cq / 0.114, cq_face_after_0p5_m3=float(cq_face[-1] - cq_face[k5]),
                 cq_face_series_m3=[float(v) for v in cq_face],
                 surface_exit_total_m3=surface_exit, surface_exit_per_frame_m3=[float(v) for v in per_frame],
                 initial_pond_m3=pond0, theta_rows_change_end=float(op["theta_rows_change"][-1]),
                 net_Q_outlet_m3=float(Ln["Q_outlet"]), net_exchange_m3=float(Ln["exchange"]),
                 phases_complete=[bool(v) for v in np.asarray(z["phases_complete"])], kinsol=np.asarray(z["kinsol"]).tolist())
        diff = {str(a): d["free_at"][str(a)] - d["net_at"][str(a)] for a in at}
        d["free_minus_net"] = diff
        if label == "full":
            d["T2a_pass"] = bool(all(abs(diff[str(a)]) <= 0.05 for a in (0.15, 0.5, 1.05)) and abs(d["wt_elev_at_end"] + 0.150) <= 0.02)
        else:
            dS_ref = d["free_at"]["1.05"] - d["free_at"]["0.0"]; dV_net = d["net_at"]["1.05"] - d["net_at"]["0.0"]
            d.update(dS_free_ref=dS_ref, dV_net=dV_net,
                     T2b_pass=bool(cq / 0.114 <= 0.01 and Ln["Q_outlet"] == 0.0 and abs(dS_ref - dV_net) <= 0.03))   # the registered meter
        res[f"ref_{label}"] = d
    dump(out, "T2", res)
    return res


def gate_B0a(out):
    res = {}
    for key, kind in (("pad_clay", "pad"), ("fo8", "fo")):
        cfg = box(kind, "clay", 0.0625)
        r = run_monolithic(cfg, kind, fresh(os.path.join(out, f"B0a_{key}")))
        res[key] = r
    pad, fo = res["pad_clay"], res["fo8"]
    res.update(q_gap_m3=pad["q_gap_m3"], q_gap_manning_m3=pad["q_gap_manning_m3"], q_edge_m3=fo["q_edge_m3"], q_edge_manning_m3=fo["q_edge_manning_m3"],
               q_gap_vs_banked_pct=100 * (pad["q_gap_manning_m3"] / REF["b0a_q_gap_banked"] - 1),
               q_gap_vs_series_pct=100 * (pad["q_gap_manning_m3"] / REF["b0a_q_gap_series"] - 1),
               q_gap_osum_vs_manning_pct=100 * (pad["q_gap_m3"] / pad["q_gap_manning_m3"] - 1),
               q_edge_vs_banked_pct=100 * (fo["q_edge_manning_m3"] / REF["b0a_q_edge_banked"] - 1),
               q_edge_vs_series_pct=100 * (fo["q_edge_manning_m3"] / REF["b0a_q_edge_series"] - 1),
               q_edge_osum_vs_manning_pct=100 * (fo["q_edge_m3"] / fo["q_edge_manning_m3"] - 1),
               books_pad=pad["books_over_rain"], books_fo=fo["books_over_rain"], wall_s=pad["wall_s"] + fo["wall_s"])
    crit = dict(q_gap=abs(res["q_gap_vs_banked_pct"]) <= 0.5, q_edge=abs(res["q_edge_vs_banked_pct"]) <= 0.5,
                books=abs(res["books_pad"]) <= 0.005 and abs(res["books_fo"]) <= 0.005)
    res["criteria"], res["pass_"] = crit, bool(all(crit.values()))
    dump(out, "B0a", res)
    return res


def gate_B0b(out):
    res = {}
    for key, kind, skin in (("pad_clay", "pad", False), ("fo8", "fo", False), ("pad_clay_A3", "pad", True)):
        cfg = box(kind, "clay", 0.25, skin=skin)
        res[key] = run_monolithic(cfg, kind, fresh(os.path.join(out, f"B0b_{key}")))
    pad, fo, a3 = res["pad_clay"], res["fo8"], res["pad_clay_A3"]
    b0a = load(out, "B0a")                                              # read after the runs (B0a may run concurrently)
    ref_gap = b0a["q_gap_m3"] if b0a else float("nan")
    ref_edge = b0a["q_edge_m3"] if b0a else float("nan")
    res.update(q_gap_m3=pad["q_gap_m3"], q_edge_m3=fo["q_edge_m3"], q_gap_A3_m3=a3["q_gap_m3"],
               q_gap_dx_effect_pct=100 * (pad["q_gap_m3"] / ref_gap - 1), q_edge_dx_effect_pct=100 * (fo["q_edge_m3"] / ref_edge - 1),
               q_gap_A3_vs_uniform_pp=100 * (a3["q_gap_m3"] - pad["q_gap_m3"]) / pad["rain_m3"],
               books_pad=pad["books_over_rain"], books_fo=fo["books_over_rain"], books_A3=a3["books_over_rain"],
               wall_s=pad["wall_s"] + fo["wall_s"] + a3["wall_s"], informative_only=True)
    crit = dict(books=max(abs(res["books_pad"]), abs(res["books_fo"]), abs(res["books_A3"])) <= 0.005)
    res["criteria"] = crit
    dump(out, "B0b", res)
    return res


def gate_B0b_chunked(out):
    """B0b's chunked part = the V2 / V3 matched controls against B0b's monolithic boxes (prereg §0.1-7)."""
    b0b, v2, v3 = load(out, "B0b"), load(out, "V2"), load(out, "V3")
    res = dict(informative_only=True)
    if b0b and v2:
        rain = v2["primary"]["control"]["rain_m3"]
        res["q_gap_chunked_m3"] = v2["primary"]["control"]["gap_m3"]
        res["q_gap_chunked_minus_monolithic_pp"] = 100 * (res["q_gap_chunked_m3"] - b0b["q_gap_m3"]) / rain
        res["pad_chunks"] = v2["primary"]["control"]["chunks"]
    if b0b and v3:
        rain = v3["primary"]["control"]["rain_m3"]
        res["q_edge_chunked_m3"] = v3["primary"]["control"]["all_m3"]
        res["q_edge_chunked_minus_monolithic_pp"] = 100 * (res["q_edge_chunked_m3"] - b0b["q_edge_m3"]) / rain
        res["fo_chunks"] = v3["primary"]["control"]["chunks"]
    res["criteria"] = dict(chunked_vs_monolithic=all(abs(res.get(k, 0.0)) <= 0.5 for k in
                                                     ("q_gap_chunked_minus_monolithic_pp", "q_edge_chunked_minus_monolithic_pp")))
    dump(out, "B0b_chunked", res)
    return res


def _coupled_criteria(d, band, key="dQ_gap_m3"):
    c = d["coupled"]
    return dict(target=band[0] <= d[key] <= band[1], v_max=abs(c["network_fill"] - 1) <= 0.01,
                books=abs(c["resid_over_rain"]) <= 0.005 and abs(c["host_resid_over_rain"]) <= 0.005,
                pond=c["pond_peak_m"] <= 0.065, no_trip=c["trips_accepted"] == 0,
                gap=c["exchange_gap_after_over_exchange"] <= 0.01, rain=abs(c["rain_err_m3"]) <= 1e-6,
                interface=c["ledger_gap_m3"] <= 1e-9 * c["rain_m3"] and abs(c["t_end_host"] - c["t_end_coupler"]) <= 1e-12,
                control_identity=d["control"]["schedule_identity"], control_books=abs(d["control"]["resid_over_rain"]) <= 0.005,
                closure=c["submodel_closure"] <= 1e-8)


def gate_V2(out, variants=("primary", "unlined", "refine", "A3")):
    S = REF["v2_s_drain"]
    log = lambda m: print(m, flush=True)
    res = load(out, "V2") or {}
    if "primary" in variants:
        res["primary"] = pair(out, "V2", box("pad", "clay", 0.25, sumps=True), "pad", S, log)
        res["primary"]["criteria"] = _coupled_criteria(res["primary"], REF["v2_band"])
        res["pass_"] = bool(all(res["primary"]["criteria"].values()))
        res["dQ_gap_m3"] = res["primary"]["dQ_gap_m3"]
        dump(out, "V2", res)
    if "unlined" in variants:
        res["unlined"] = pair(out, "V2_unlined", box("pad", "clay", 0.25, sumps=True, liner=False), "pad", S, log)
        res["unlined"]["dQ_gap_minus_primary_m3"] = res["unlined"]["dQ_gap_m3"] - res["primary"]["dQ_gap_m3"]
        res["unlined"]["sump_soil_gain_lined_m3"] = res["primary"]["coupled"]["dS_sump_soil_m3"]
        res["unlined"]["sump_soil_gain_unlined_m3"] = res["unlined"]["coupled"]["dS_sump_soil_m3"]
        dump(out, "V2", res)
    if "refine" in variants:
        res["refine"] = pair(out, "V2_refine", box("pad", "clay", 0.25, sumps=True), "pad", S, log, refine=0.5)
        res["refine"]["dQ_gap_minus_primary_m3"] = res["refine"]["dQ_gap_m3"] - res["primary"]["dQ_gap_m3"]
        res["refine"]["within_prediction_0.02"] = abs(res["refine"]["dQ_gap_minus_primary_m3"]) <= 0.02
        dump(out, "V2", res)
    if "A3" in variants:
        res["A3"] = pair(out, "V2_A3", box("pad", "clay", 0.25, sumps=True, skin=True), "pad", S, log)
        res["A3"]["dQ_gap_minus_primary_m3"] = res["A3"]["dQ_gap_m3"] - res["primary"]["dQ_gap_m3"]
        res["A3"]["control_gap_minus_uniform_pp"] = 100 * (res["A3"]["control"]["gap_m3"] - res["primary"]["control"]["gap_m3"]) / res["primary"]["control"]["rain_m3"]
        dump(out, "V2", res)
    return res


def gate_V2b(out, variants=("primary", "a_kernel", "b_uniform", "c_1m")):
    S = REF["v2b_s_drain"]
    log = lambda m: print(m, flush=True)
    res = load(out, "V2b") or {}
    cfgf = lambda: box("pad", "loam", 0.25, sumps=True)
    if "primary" in variants:
        res["primary"] = pair(out, "V2b", cfgf(), "pad", S, log)
        res["primary"]["criteria"] = _coupled_criteria(res["primary"], REF["v2b_band"])
        res["primary"]["arrest_over_S_drain"] = res["primary"]["dQ_gap_m3"] / S
        res["primary"]["deficit_pct"] = 100 * (1 - res["primary"]["dQ_gap_m3"] / S)
        res["pass_"] = bool(all(res["primary"]["criteria"].values()))
        res["dQ_gap_m3"] = res["primary"]["dQ_gap_m3"]
        dump(out, "V2b", res)
    for tag, far, r_out in (("a_kernel", "kernel", R_OUT), ("b_uniform", "ring_uniform", R_OUT), ("c_1m", "ring_1m", 1.0)):
        if tag in variants:
            res[tag] = pair(out, f"V2b_{tag}", cfgf(), "pad", S, log, far=far, r_out=r_out)
            res[tag]["deficit_pct"] = 100 * (1 - res[tag]["dQ_gap_m3"] / S)
            res[tag]["deficit_minus_primary_pp_of_S_drain"] = res[tag]["deficit_pct"] - res["primary"]["deficit_pct"]
            res[tag]["moves_more_than_2pp"] = abs(res[tag]["deficit_minus_primary_pp_of_S_drain"]) > 2.0
            dump(out, "V2b", res)
    return res


def gate_V3(out):
    S = REF["v3_s_drain"]
    log = lambda m: print(m, flush=True)
    res = load(out, "V3") or {}
    res["primary"] = pair(out, "V3", box("fo", "clay", 0.25, sumps=True), "fo", S, log)
    c = res["primary"]["coupled"]
    res["primary"]["CQ_m3"] = res["CQ_m3"] = c["Q_outlet_m3"]
    res["CQ_over_S_drain"] = c["Q_outlet_m3"] / S
    res["CQ_vs_ref_pct"] = 100 * (c["Q_outlet_m3"] / REF["v3_cq"] - 1)
    res["plateau_end"] = c["vessel_fill_end"]
    crit = _coupled_criteria(res["primary"], REF["v3_band"], key="CQ_m3")
    crit["plateau"] = REF["v3_plateau"][0] <= res["plateau_end"] <= REF["v3_plateau"][1]
    crit.pop("v_max", None)                                        # an open trench does not have to sit at V_max
    res["primary"]["criteria"] = crit
    res["pass_"] = bool(all(crit.values()))
    dump(out, "V3", res)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gates", default="B0a,B0b,V2,V2b,V3,B0b_chunked")
    ap.add_argument("--out", default=os.path.expanduser("~/parflow-runs/w4b"))
    ap.add_argument("--variants", default="", help="comma list restricting V2 / V2b variants (default: all registered)")
    ap.add_argument("--rungs", default="", help="W4b1b: comma list of rungs (V2,V2b,V3)")
    ap.add_argument("--levels", default="", help="W4b1b: comma list of levels (L1,L2,L4,L1s128,L1_unlined); W4b1c: L1,L2,L4,L2p,L1s128,L1x")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    variants = tuple(v for v in a.variants.split(",") if v)
    for g in a.gates.split(","):
        g = g.strip()
        print(f"=== {g} start {time.strftime('%H:%M:%S')} ===", flush=True)
        if g == "B0a":
            gate_B0a(a.out)
        elif g == "B0b":
            gate_B0b(a.out)
        elif g == "V2":
            gate_V2(a.out, variants or ("primary", "unlined", "refine", "A3"))
        elif g == "V2b":
            gate_V2b(a.out, variants or ("primary", "a_kernel", "b_uniform", "c_1m"))
        elif g == "V3":
            gate_V3(a.out)
        elif g == "B0b_chunked":
            gate_B0b_chunked(a.out)
        elif g == "W4b1b":
            gate_W4b1b(a.out, rungs=tuple(r for r in a.rungs.split(",") if r) or ("V2", "V2b", "V3"),
                       levels=[l for l in a.levels.split(",") if l] or None)
        elif g == "W4b1b_summary":
            summarize_w4b1b(a.out, rungs=tuple(r for r in a.rungs.split(",") if r) or ("V2", "V2b", "V3"))
        elif g == "E5":
            gate_E5(a.out)
        elif g == "T2":
            gate_T2(a.out)
        elif g == "T2_eval":
            evaluate_T2(a.out)
        elif g == "W4b1c":
            gate_W4b1c(a.out, rungs=tuple(r for r in a.rungs.split(",") if r) or ("V2", "V2b", "V3"),
                       levels=[l for l in a.levels.split(",") if l] or None)
        elif g == "W4b1c_summary":
            summarize_w4b1c(a.out, rungs=tuple(r for r in a.rungs.split(",") if r) or ("V2", "V2b", "V3"))
        elif g == "D1":
            gate_D1(a.out)
        elif g == "W4b1d":
            gate_W4b1d(a.out, runs=[l for l in a.levels.split(",") if l] or None)
        elif g == "W4b1d_summary":
            summarize_w4b1d(a.out)
        else:
            raise SystemExit(f"unknown gate {g}")
        print(f"=== {g} done {time.strftime('%H:%M:%S')} ===", flush=True)


if __name__ == "__main__":
    main()
