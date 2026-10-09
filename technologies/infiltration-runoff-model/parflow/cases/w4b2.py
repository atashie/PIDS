#!/usr/bin/env python3
"""W4b-2 (docs/plans/2026-10-05-W4b-2-transfer-V8-V4-N-prereg.md): the transfer rungs on the scoped baseline.

    V8      the clay two-storm pad, open (sb1) and amputated (sb3), at L1 / L2 -> W4b2_V8_<run>.json
    Nref    the non-filling event's resolved references (loam sb3 amp864 + base, 0.08 d storm, 10x frames) -> W4b2_Nref.json
    N       the represented non-filling event (the scoped baseline exactly) at L1 / L2 / L4 -> W4b2_N_<lv>.json
    V4      the RC drywell (M5) and its free-outlet control, {clay, loam} x {dry, wet}, L1 / L2 -> W4b2_V4_<run>.json
    V4long  the long storm, coupled, L1 (informative) -> W4b2_V4long_<run>.json
    summary the gates and readings -> W4b2_gates.json
    posthoc V4 under the RC record's own books standard (labelled post hoc) -> W4b2_posthoc.json
    review  the Codex review's numbers (2026-10-06) from the archives, no simulation -> W4b2_review.json

Every run directory is fresh (an existing one is moved aside, never overwritten); a JSON once written is not rewritten.
Earlier packages' archives are read only.

    PARFLOW_DIR=~/parflow/install .venv/bin/python parflow/cases/w4b2.py --stage V8 --only open_L1 --out ~/parflow-runs/w4b2
"""
import argparse
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "network")))

import w4b_ladder as w                                             # noqa: E402
import w4b1h as h                                                  # noqa: E402  (M26, the scoped baseline's pieces)

PREREG = "docs/plans/2026-10-05-W4b-2-transfer-V8-V4-N-prereg.md"
OUT = os.path.expanduser("~/parflow-runs/w4b2")
SERIES = os.path.normpath(os.path.join(HERE, "..", "..", "validation", "sanity", "reference_series"))
L = 1e-3
LEVELS = {"L1": 1.0, "L2": 0.5, "L4": 0.25}

# ---- V8 (prereg §2.2) -----------------------------------------------------------------------------------------------
V8_SCHEDULE = ((0.0, 0.3, w.RATE), (0.5, 0.8, w.RATE))
V8_EXTRA = (1.0,)                                                  # the CQ windows' end: a schedule boundary
V8_T_END = 1.1
V8_REF = dict(open="bp1_2s_open", amp="bp1_2s_amp")
V8_ROWS = dict(open=23, amp=21)                                    # the fill's rows: 0-22 (sb1), 0-20 (sb3)
PHI_F = 0.43
P_BOX = dict(open=PHI_F * 0.25 * 4.6 * 1.0, amp=PHI_F * 0.25 * 4.2 * 1.0)   # the reference fill boxes' pore volume [m^3]
V8_CRIT = dict(ratio=(1.07, 1.37), s_eq_min=0.98, gain_max=0.05, gap_max=0.01)
V8_PRED = dict(ratio=(1.15, 1.35), s_eq=(0.97, 1.0), gain=(0.01, 0.03))


def _npz(name):
    return np.load(os.path.join(SERIES, f"{name}.npz"), allow_pickle=True)


def _exact_index(times, t, tol=1e-9):
    idx = np.flatnonzero(np.abs(np.asarray(times, float) - t) <= tol)
    if idx.size != 1:
        raise ValueError(f"t = {t} is not a boundary of the series")
    return int(idx[0])


def cq_windows(times, cq_cum):
    """The B' windows: storm 1 owns (0, 0.50), storm 2 owns (0.50, 1.00); both ends must be series boundaries."""
    i5, i10 = _exact_index(times, 0.5), _exact_index(times, 1.0)
    cq = np.asarray(cq_cum, float)
    s1, s2 = float(cq[i5] - cq[0]), float(cq[i10] - cq[i5])
    return dict(storm1=s1, storm2=s2, ratio=(s2 / s1 if s1 > 0 else float("nan")))


def s_eq(Vt, S_drain, P_box):
    """The reference's mean-saturation observable rebuilt from the vessel's deficit (prereg §2.2)."""
    return 1.0 - (S_drain - Vt) / P_box


def storm2_gain(times, Vt, S_drain):
    """The blocked trench's storm-2 gain: the reference's formula (S_drain - V(0.50)) / max V[0, 0.50] and the literal
    (max V[0.50, end] - V(0.50)) / max V[0, 0.50]."""
    i5 = _exact_index(times, 0.5)
    Vt = np.asarray(Vt, float)
    m1 = float(Vt[:i5 + 1].max())
    return dict(formula=(S_drain - Vt[i5]) / m1, literal=(float(Vt[i5:].max()) - Vt[i5]) / m1, V_0p5=float(Vt[i5]), max_s1=m1)


def ref_v8():
    """The V8 references' readings recomputed from the archived series (prereg §0.2)."""
    out = {}
    for which, name in V8_REF.items():
        z = _npz(name)
        t, V, S = np.asarray(z["times"], float), np.asarray(z["vessel_V"], float), np.asarray(z["vessel_S"], float)
        sd = float(z["s_drain"])
        i5 = _exact_index(t, 0.5)
        r = dict(s_drain=sd, vessel_S_0p5=float(S[i5]), V_over_S_0p5=float(V[i5] / sd), P_box_check=sd / (1.0 - float(S[0])))
        r.update(cq_windows(t, z["cq_cum"]))
        g = storm2_gain(t, V, sd)
        r.update(gain_formula=g["formula"], gain_literal=g["literal"])
        out[which] = r
    return out


def top_storage(cfg, press, satur, cells):
    return w.top_storage(cfg, press, satur, cells)


def v8_cfg(which):
    """The clay pad under M23 + M26 (a): the tail seal through the fill's last row (sb1: pad rows 21-22 too)."""
    from dataclasses import replace
    cfg = w.box("pad", "clay", 0.25, sumps=True, velocities=True)
    tail = tuple((j, w.SUMP_COL) for j in range(len(w.SUMP_ROWS), V8_ROWS[which]))
    return replace(cfg, seal_footprint=True, seal_extra=tail)


def v8_top_cells(which):
    return tuple((j, w.SUMP_COL) for j in range(V8_ROWS[which]))


def v8_drain(which):
    """(S_eff, C_top): the reference's own S_drain less the open top cells' clay capacity from the hydrostatic IC."""
    cfg = v8_cfg(which)
    S = float(_npz(V8_REF[which])["s_drain"])
    C = h.m26_capacity(cfg, ("hydrostatic", w.Z_WT), v8_top_cells(which))
    return S - C, C


V8_LINK = 18                                                       # the link [18, 19, 20] -> [21]: the y = 4.2 meter plane (sb1)


def v8_readings(which, times, V_net, top, link_vol, S_drain):
    """The V8 readings of one represented run from its archived series: the vessel V_tot = V_net + dS_top at every chunk
    boundary (the M26 contract), S_eq(0.50), and the open run's CQ windows through the meter plane's link or the blocked
    run's storm-2 gain (prereg §2.2)."""
    t = np.asarray(times, float)
    top = np.asarray(top, float).reshape(-1, 2)
    if top.shape[0] != t.size or np.abs(top[:, 0] - t).max() > 1e-9:
        raise ValueError("the top-storage probe is not on the chunk boundaries")
    dS_top = top[:, 1] - top[0, 1]
    Vt = np.asarray(V_net, float) + dS_top
    i5 = _exact_index(t, 0.5)
    r = dict(V_tot_0p5=float(Vt[i5]), V_tot_over_S_0p5=float(Vt[i5] / S_drain), dS_top_0p5=float(dS_top[i5]),
             V_net_0p5=float(np.asarray(V_net, float)[i5]), s_eq_0p5=float(s_eq(Vt[i5], S_drain, P_BOX[which])),
             V_tot_max=float(Vt.max()), V_tot_end=float(Vt[-1]))
    if which == "open":
        cq = np.concatenate([[0.0], np.cumsum(np.asarray(link_vol, float)[1:, V8_LINK])])
        r.update(cq_windows(t, cq))
        r["cq_tail"] = float(cq[-1] - cq[_exact_index(t, 1.0)])
        r["cq_total"] = float(cq[-1])
    else:
        g = storm2_gain(t, Vt, S_drain)
        r.update(gain_formula=float(g["formula"]), gain_literal=float(g["literal"]), max_s1=g["max_s1"])
    return r


def v8_runs():
    return [(f"{which}_{lv}", which, lv) for which in ("open", "amp") for lv in ("L1", "L2")]


def _scoped_kw(lv):
    """The scoped baseline's coupler settings (w4b1h.stage_D) at one level."""
    return dict(refine=LEVELS[lv], submodel_dt_frac=1.0 / 64, mapping="layers", elevation=True, profile="discrete",
                feedback=dict(w.FEEDBACK_1D), capacity_law="axial", min_chunk_frac=0.5, contact="lumped")


def g_run(cpl, ctl, z, led):
    """G-run (prereg §3.1): the host's books, the network's closure, the control's schedule identity, the sub-models' closure."""
    import w4b1e_timing as tm
    vals = dict(host_resid_over_rain=float(cpl["resid_over_rain"]), network_closure_m3=float(tm.network_closure(z, led)),
                schedule_identity=bool(ctl["schedule_identity"]) if ctl is not None else None,
                submodel_closure=float(cpl["submodel_closure_max_over_chunks"]))
    ok = (abs(vals["host_resid_over_rain"]) <= 1e-3 and abs(vals["network_closure_m3"]) <= 1e-8
          and (vals["schedule_identity"] is not False) and vals["submodel_closure"] <= 1e-8)
    return dict(values=vals, passes=bool(ok))


def stage_V8(out, only=None, log=print):
    """V8 (prereg §2.2): open (sb1) and amputated (sb3), clay, the two storms, at L1 / L2, each with its matched control."""
    import w4b1dd_diag as dd
    import w4b1f_loam as fl
    import w4b1g as g
    ref = ref_v8()
    for name, which, lv in v8_runs():
        if only and name not in only.split(","):
            continue
        if fl._load_json(out, f"W4b2_V8_{name}") is not None:
            continue
        cfg = v8_cfg(which)
        S_eff, C = v8_drain(which)
        S_drain = S_eff + C
        kind = "pad_open" if which == "open" else "pad"
        tag = f"V8_{name}"
        for t_ in (tag, tag + "_ctl"):
            dd._fresh_dir(out, t_)
        t0 = time.perf_counter()
        d = w.pair(out, tag, cfg, kind, S_eff, log, rain_schedule=V8_SCHEDULE, extra_switches=V8_EXTRA, t_end=V8_T_END,
                   top_cells=v8_top_cells(which), **_scoped_kw(lv))
        z = fl._npz(os.path.join(out, tag, "coupled.npz"))
        led = fl._json(z, "coupler_ledger")
        cpl, ctl = d["coupled"], d["control"]
        rd = v8_readings(which, z["times"], np.asarray(z["V_seg"], float).sum(axis=1), z["top_storage"], z["link_vol"], S_drain)
        gap = float(cpl["exchange_gap_after_over_exchange"])
        res = dict(run=name, which=which, level=lv, prereg=PREREG, S_drain=S_drain, S_eff=S_eff, C_top=C, wall_s=time.perf_counter() - t0,
                   readings=rd, reference=ref[which], exchange_gap_after_over_exchange=gap, G_gap=bool(gap <= V8_CRIT["gap_max"]),
                   G_run=g_run(cpl, ctl, z, led),
                   G_M26=dict(C_top=C, V_max_total=float(cpl["V_max_total_m3"]), sum_ok=bool(abs(cpl["V_max_total_m3"] - S_eff) <= 1e-9)),
                   flags=g.flag_table(z), ledger=led, dQ_gap_m3=d.get("dQ_gap_m3"), dQ_all_m3=d.get("dQ_all_m3"),
                   coupled={k: v for k, v in cpl.items() if not isinstance(v, (list, dict))},
                   control={k: v for k, v in ctl.items() if not isinstance(v, (list, dict))})
        if which == "open":
            res["criteria"] = dict(ratio=bool(V8_CRIT["ratio"][0] <= rd["ratio"] <= V8_CRIT["ratio"][1]), s_eq=bool(rd["s_eq_0p5"] >= V8_CRIT["s_eq_min"]))
            res["predictions"] = dict(ratio=bool(V8_PRED["ratio"][0] <= rd["ratio"] <= V8_PRED["ratio"][1]),
                                      s_eq=bool(V8_PRED["s_eq"][0] <= rd["s_eq_0p5"] <= V8_PRED["s_eq"][1]))
        else:
            res["criteria"] = dict(gain=bool(rd["gain_formula"] <= V8_CRIT["gain_max"]))
            res["predictions"] = dict(gain=bool(V8_PRED["gain"][0] <= rd["gain_formula"] <= V8_PRED["gain"][1]))
        fl._save_json(out, f"W4b2_V8_{name}", res)
        msg = (f"ratio {rd['ratio']:.4f} (ref {ref['open']['ratio']:.4f}) S_eq {rd['s_eq_0p5']:.4f}" if which == "open"
               else f"gain {rd['gain_formula']:.4f} (ref {ref['amp']['gain_formula']:.4f})")
        log(f"  V8 {name}: {msg}; gap {gap:.2e}; flags {res['flags']['count']}; G-run {res['G_run']['passes']}; {res['wall_s']:.0f} s")



# ---- N: the non-filling event's references (prereg §2.3) -----------------------------------------------------------
N_STORM, N_T_END = 0.08, 0.38
N_REF = dict(amp864="loam_feat_w0.3_sb3_pad_ps0.1_sd0.08_g48x24x16", base="loam_base_pad_ps0.1_sd0.08_g48x24x16")
N_REF2 = {k: v.replace("_sd0.08_", "_sd0.08_tol1e-7_") for k, v in N_REF.items()}   # §7 deviation 3: N', ResidualTol 1e-7
N_DENSE = 10
N_FILL = (slice(0, 21), slice(22, 26))                            # the sb3 fill's rows 0-20 x trench columns 22-25 (centre-in-box)
N_VALID = dict(vessel_frac_max=0.90, top_sat_max=0.99)
N_PRED = (-20e-3, -3e-3)                                           # represented - reference arrest [m^3]: below by 3-20 L


def n_dense_name(name, mult=N_DENSE):
    return f"{name[:name.rfind('_g')]}_fm{mult}{name[name.rfind('_g'):]}"


def _n_run(tag, root, name, storm):
    """A resolved pad run whose storm lasts `storm` days: `ResolvedRun` with the recession's frame clock moved (its own is
    the 0.6 d storm's)."""
    import w4b1f_loam as fl

    class _Run(fl.ResolvedRun):
        def frame(self, ph, i, velocities=True):
            d = super().frame(ph, i, velocities)
            d["t"] = (0.0 if ph == "storm" else storm) + i * self.dump[ph]
            return d
    return _Run(tag, root, name=name)


def vessel_series(theta, mask, vol):
    """The reference vessel's storage rise from t = 0 over the fill mask (feature_analysis.vessel_drainable_storage)."""
    import feature_analysis as fa
    vol = np.asarray(vol, float)
    layer_vol = vol[:, 0, 0] if vol.ndim == 3 else vol
    return fa.vessel_drainable_storage(theta, mask, layer_vol)[0]


def top_saturation(satur, mask_top):
    """Per frame, the mean saturation of the fill's TOP-layer cells (mask_top over (ny, nx) of the top layer)."""
    satur = np.asarray(satur, float)
    return np.array([float(satur[t, -1][np.asarray(mask_top, bool)].mean()) for t in range(satur.shape[0])])


def n_ref_meter(tag, root, name, storm=N_STORM, history=True):
    """W4b-1g T's pad meter for a storm of `storm` days: the overlandsum lanes, the storage at t0 / rain-off / end, the
    closure; for the trench run also the fill's vessel series and its top layer's saturation per frame."""
    import w4b1f_loam as fl
    import w4b1g as g
    run = _n_run(tag, root, name, storm)
    edges, O = g.overland_intervals(run.dir, [(f"{run.name}_storm", 0.0, run.dump["storm"]), (f"{run.name}_rec", storm, run.dump["rec"])])
    meta = fl._npz(os.path.join(SERIES, "bp0_loam_amp864.npz"))
    gap, trench = np.asarray(meta["meta_gap_cols"], int), np.asarray(meta["meta_trench_cols"], int)
    allc = np.arange(run.nx)
    monitor = np.array([c for c in allc if c not in set(gap) | set(trench)], int)
    row = run.ny - 1
    lanes = dict(gap=g.lane_cumulative(O, gap, row), trench=g.lane_cumulative(O, trench, row), monitor=g.lane_cumulative(O, monitor, row),
                 all=g.lane_cumulative(O, None, row))
    total = np.concatenate([[0.0], np.cumsum(O.sum(axis=(1, 2)))])
    fr = [run.frame("storm", i, False) for i in range(run.nframes["storm"])] + [run.frame("rec", i, False) for i in range(1, run.nframes["rec"])]
    t = np.array([f["t"] for f in fr])
    if t.size != edges.size or np.abs(t - edges).max() > 1e-9:
        raise ValueError(f"{tag}: frame times disagree with the overlandsum intervals")
    S = np.array([fl.storage(f["press"], f["satur"], run.por, run.ss, run.vol) for f in fr])
    Pd = np.array([fl.pond_volume(f["press"], run.dx, run.dy) for f in fr])
    area = run.nx * run.dx * run.ny * run.dy
    rain = w.RATE * np.minimum(t, storm) * area
    c = rain - (S - S[0]) - (Pd - Pd[0]) - total
    i6 = _exact_index(t, storm)
    out = dict(tag=tag, name=run.name, area=area, n_intervals=int(O.shape[0]), edges=edges.tolist(), rain=float(rain[-1]),
               lanes_end={k: float(v[-1]) for k, v in lanes.items()}, lanes_rain_off={k: float(v[i6]) for k, v in lanes.items()},
               total_end=float(total[-1]), off_row=float(total[-1] - lanes["all"][-1]),
               closure_end=float(c[-1]), closure_rain_off=float(c[i6]), closure_max_abs=float(np.abs(c).max()),
               lanes_cum={k: v.tolist() for k, v in lanes.items()})
    if tag != "base":
        mask = np.zeros(fr[0]["satur"].shape, bool)
        mask[:, N_FILL[0], N_FILL[1]] = True
        theta = np.array([f["satur"] * run.por for f in fr])
        V = vessel_series(theta, mask, run.vol)
        top = top_saturation(np.array([f["satur"] for f in fr]), mask[-1])
        out.update(vessel_V=V.tolist(), vessel_peak=float(V.max()), vessel_end=float(V[-1]), t_vessel_peak=float(t[int(np.argmax(V))]),
                   top_sat=top.tolist(), top_sat_max=float(top.max()), fill_cells=int(mask.sum()))
    return out


def n_validity(meter_f, S_ref):
    """The §5 case's validity on the reference: the vessel's peak <= 0.90 S_drain and the fill's top layer never saturates."""
    v = dict(vessel_frac_peak=meter_f["vessel_peak"] / S_ref, top_sat_max=meter_f["top_sat_max"])
    v["vessel_ok"] = bool(v["vessel_frac_peak"] <= N_VALID["vessel_frac_max"])
    v["top_ok"] = bool(v["top_sat_max"] <= N_VALID["top_sat_max"])
    v["valid"] = bool(v["vessel_ok"] and v["top_ok"])
    return v


def stage_Nref(out, log=print, names=None, json_name="W4b2_Nref", tag="N_ref"):
    """N's resolved references (prereg §2.3): the loam sb3 amp864 trench and the base at the 0.08 d storm, 10x frames, in a
    fresh N_ref/; T's meter and G-T; arrest_N, the band, the validity -> W4b2_Nref.json. §7 deviation 3: `names` = N_REF2
    (ResidualTol 1e-7) -> W4b2_Nref2.json in N_ref2/."""
    import concurrent.futures as cf
    import w4b1dd_diag as dd
    import w4b1f_loam as fl
    import w4b1g as g
    names = N_REF if names is None else names
    if fl._load_json(out, json_name) is not None:
        raise SystemExit(f"{json_name}.json exists (immutable)")
    dd._fresh_dir(out, tag)
    wd = os.path.join(out, tag)
    os.makedirs(os.path.join(wd, "runs")); os.makedirs(os.path.join(wd, "summaries"))
    dense = {k: n_dense_name(v) for k, v in names.items()}
    t0 = time.perf_counter()
    with cf.ThreadPoolExecutor(max_workers=2) as ex:
        futs = {k: ex.submit(g._run_reference_deck, names[k], wd, N_DENSE) for k in names}
        rcs = {k: f.result() for k, f in futs.items()}
    for k, (rc, wl) in rcs.items():
        log(f"  {tag} {k}: deck rc {rc}, {wl:.0f} s -> runs/{dense[k]}")
        if rc != 0 or not os.path.isdir(os.path.join(wd, "runs", dense[k])):
            raise RuntimeError(f"{tag} {k}: the deck failed (rc {rc}); see {wd}/{names[k]}.deck.log")
    runs = {k: n_ref_meter(k, os.path.join(wd, "runs"), dense[k]) for k in names}
    gate = g.gate_T({"amp864": runs["amp864"]["closure_end"], "base": runs["base"]["closure_end"]},
                    {"amp864": runs["amp864"]["rain"], "base": runs["base"]["rain"]})
    S_ref = float(fl._npz(os.path.join(SERIES, "bp0_loam_amp864.npz"))["s_drain"])
    arrest = runs["base"]["lanes_end"]["gap"] - runs["amp864"]["lanes_end"]["gap"]
    res = dict(prereg=PREREG, names=names, storm=N_STORM, t_end=N_T_END, mult=N_DENSE, runs=runs, gate=gate, wall_s=time.perf_counter() - t0,
               deck_wall_s={k: wl for k, (rc, wl) in rcs.items()}, arrest=arrest, c=arrest / g.S_DRAIN, band=list(g.band_of(arrest)),
               all_lanes_reduction=runs["base"]["lanes_end"]["all"] - runs["amp864"]["lanes_end"]["all"],
               S_ref=S_ref, validity=n_validity(runs["amp864"], S_ref))
    res["reading"] = ("no target" if not gate["passes"] else ("filled" if not res["validity"]["valid"] else "target"))
    fl._save_json(out, json_name, res)
    log(f"  {tag}: {res['reading']}; arrest {arrest / L:.3f} L, band [{res['band'][0] / L:.1f}, {res['band'][1] / L:.1f}] L; "
        f"vessel peak {res['validity']['vessel_frac_peak']:.3f} S; top sat max {res['validity']['top_sat_max']:.3f}; "
        f"G-T {gate['passes']} (paired {gate['paired'] / L:.3f} L)")
    return res



N_SCHEDULE = ((0.0, N_STORM, w.RATE),)
N_BINS = np.round(np.linspace(0.0, N_T_END, 39), 10)               # 0.01 d bins over the event (the binned hydrograph)


def n_readings(z, zc, ref):
    """N's readings of one represented level against W4b2_Nref.json: the end arrest and the band, the all-lane reduction,
    the reduction curve on the reference's frames, the vessel V_tot = V_net + dS_top against the reference vessel."""
    import w4b1g as g
    t = np.asarray(z["times"], float)
    gf, gc = np.asarray(z["lane_gap"], float), np.asarray(zc["lane_gap"], float)
    af, ac = np.asarray(z["lane_all"], float), np.asarray(zc["lane_all"], float)
    arrest = float(gc[1][-1] - gf[1][-1])
    red_all = float(ac[1][-1] - af[1][-1])
    re = np.asarray(ref["runs"]["base"]["edges"], float)
    red_ref = np.asarray(ref["runs"]["base"]["lanes_cum"]["gap"], float) - np.asarray(ref["runs"]["amp864"]["lanes_cum"]["gap"], float)
    red_rep = np.interp(re, gc[0], gc[1]) - np.interp(re, gf[0], gf[1])
    top = np.asarray(z["top_storage"], float).reshape(-1, 2)
    if top.shape[0] != t.size or np.abs(top[:, 0] - t).max() > 1e-9:
        raise ValueError("the top-storage probe is not on the chunk boundaries")
    Vt = np.asarray(z["V_seg"], float).sum(axis=1) + (top[:, 1] - top[0, 1])
    rV = np.asarray(ref["runs"]["amp864"]["vessel_V"], float)
    band = ref["band"]
    i_off = _exact_index(t, N_STORM)
    return dict(arrest=arrest, arrest_ref=float(ref["arrest"]), d_arrest=arrest - float(ref["arrest"]), band=list(band),
                inside_band=bool(band[0] <= arrest <= band[1]), all_lanes_reduction=red_all,
                d_all_lanes=red_all - float(ref["all_lanes_reduction"]),
                reduction_rain_off=float(np.interp(N_STORM, re, red_rep)), reduction_rain_off_ref=float(np.interp(N_STORM, re, red_ref)),
                reduction_curve_max_abs_gap=float(np.abs(red_rep - red_ref).max()),
                reduction_curve_t_max_gap=float(re[int(np.argmax(np.abs(red_rep - red_ref)))]),
                V_tot_peak=float(Vt.max()), V_tot_end=float(Vt[-1]), V_tot_rain_off=float(Vt[i_off]),
                vessel_ref_peak=float(rV.max()), vessel_ref_end=float(rV[-1]), vessel_ref_rain_off=float(np.interp(N_STORM, re, rV)),
                hydro_gap=g.hydro_metrics(gf[0], gf[1], gc[0], gc[1], bins=N_BINS),
                hydro_all=g.hydro_metrics(af[0], af[1], ac[0], ac[1], bins=N_BINS))


def stage_N(out, only=None, log=print):
    """N (prereg §2.3): the scoped baseline exactly (m26_cfg('pad'), loam, S_drain - C_top) on the 0.08 d storm at L1 / L2 /
    L4, each with its matched control -> W4b2_N_<lv>.json."""
    import w4b1dd_diag as dd
    import w4b1f_loam as fl
    import w4b1g as g
    ref = fl._load_json(out, N_TARGET_JSON)                       # §7 deviation 3: N' (N's own reading is 'no target')
    if ref is None:
        raise SystemExit(f"N needs {N_TARGET_JSON}.json (stage Nref2 first)")
    if not ref["gate"]["passes"]:
        raise SystemExit("N: no target -- G-T failed on the references (prereg §3.2)")
    for lv in LEVELS:
        if only and lv not in only.split(","):
            continue
        if fl._load_json(out, f"W4b2_N_{lv}") is not None:
            continue
        cfg = h.m26_cfg("pad")
        S_drain = float(w.REF["v2b_s_drain"])
        S_eff, C = h.m26_drain("pad", cfg, S_drain)
        tag = f"N_{lv}"
        for t_ in (tag, tag + "_ctl"):
            dd._fresh_dir(out, t_)
        t0 = time.perf_counter()
        d = w.pair(out, tag, cfg, "pad", S_eff, log, rain_schedule=N_SCHEDULE, t_end=N_T_END, top_cells=h.top_cells("pad"), **_scoped_kw(lv))
        z = fl._npz(os.path.join(out, tag, "coupled.npz"))
        zc = fl._npz(os.path.join(out, tag + "_ctl", "control.npz"))
        led = fl._json(z, "coupler_ledger")
        cpl, ctl = d["coupled"], d["control"]
        rd = n_readings(z, zc, ref)
        gap = float(cpl["exchange_gap_after_over_exchange"])
        res = dict(run=lv, prereg=PREREG, reference=N_TARGET_JSON, S_drain=S_drain, S_eff=S_eff, C_top=C, wall_s=time.perf_counter() - t0, readings=rd,
                   reference_reading=ref["reading"], validity=ref["validity"], exchange_gap_after_over_exchange=gap,
                   G_gap=bool(gap <= 0.01), G_run=g_run(cpl, ctl, z, led),
                   G_M26=dict(C_top=C, C_registered=h.F4["pad"], C_ok=bool(abs(C - h.F4["pad"]) <= 1e-6),
                              sum_ok=bool(abs(cpl["V_max_total_m3"] - S_eff) <= 1e-9)),
                   prediction=dict(range=list(N_PRED), held=bool(N_PRED[0] <= rd["d_arrest"] <= N_PRED[1]),
                                   vessel_below=bool(rd["V_tot_peak"] < rd["vessel_ref_peak"])),
                   flags=g.flag_table(z), ledger=led,
                   coupled={k: v for k, v in cpl.items() if not isinstance(v, (list, dict))},
                   control={k: v for k, v in ctl.items() if not isinstance(v, (list, dict))})
        fl._save_json(out, f"W4b2_N_{lv}", res)
        log(f"  N {lv}: arrest {rd['arrest'] / L:.3f} L (ref {rd['arrest_ref'] / L:.3f}, d {rd['d_arrest'] / L:+.3f}; band {[round(b / L, 1) for b in rd['band']]}: "
            f"{rd['inside_band']}); all lanes {rd['all_lanes_reduction'] / L:.3f} L; V_tot peak {rd['V_tot_peak'] / L:.2f} L (ref {rd['vessel_ref_peak'] / L:.2f}); "
            f"gap {gap:.2e}; G-run {res['G_run']['passes']}; {res['wall_s']:.0f} s")



# ---- V4: the RC drywell (prereg §2.4) -------------------------------------------------------------------------------
V4_PSI = dict(dry=-150.0, wet=-3.3)
V4_REF_R = {("clay", "dry"): 2.7702, ("clay", "wet"): 2.2541, ("loam", "dry"): 3.4282, ("loam", "wet"): 3.3921}
V4_REF_R_CTL = {("clay", "dry"): 1.8730, ("clay", "wet"): 1.4765, ("loam", "dry"): 2.6410, ("loam", "wet"): 2.4740}
V4_REF_R_LONG = {("clay", "dry"): 4.6180, ("clay", "wet"): 3.7057, ("loam", "dry"): 6.5057, ("loam", "wet"): 6.2267}
V4_LOAM_TOL = 0.05
V4_PRED = dict(coupled_over_control=(0.20, 0.60), clay_dry_over_wet=(0.15, 0.35), loam_abs=0.08)
V4_LONG = ((0.0, 1.2, w.RATE),)
FILL_VG = dict(theta_r=0.045, theta_s=0.43, alpha=14.5, n=2.68, Ks=864.0)


def v4_capacities(psi):
    """The fill's drainable porosity from the IC (theta_s - theta(psi_i)) and the vessels' capacities [m^3] (prereg §0.3)."""
    from pids_network.exchange.vg import VanGenuchten
    f = VanGenuchten(**FILL_VG)
    nf = FILL_VG["theta_s"] - float(f.theta(np.array([float(psi)]))[0])
    return dict(n_f=nf, S_ch=nf * 0.25 * 4.0 * w.RC_D, S_fo=nf * 0.25 * 3.8 * w.RC_D, S_dw=nf * 0.25 * 0.2 * w.RC_DW_D)


def v4_cfg(soil, kind):
    """The RC host (kind 'rc': the channel's 4 layers sealed below the top cell (depth-limited M23), the drywell column
    (19, 6) sealed below its top cell) or the free-outlet control ('rc_fo': the channel's layers only)."""
    from dataclasses import replace
    cfg = w.box(kind, soil, 0.25, sumps=True)
    extra = ((19, w.SUMP_COL),) if kind == "rc" else ()
    return replace(cfg, seal_footprint=True, seal_depth=w.RC_D, seal_extra=extra)


def v4_top_cells(kind):
    """The open top cells over the fill: column 6, rows 0-19 (RC) or 0-18 (the control's fill)."""
    return tuple((j, w.SUMP_COL) for j in range(20 if kind == "rc" else 19))


def v4_c_top(soil, psi, kind):
    cfg = v4_cfg(soil, kind)
    return h.m26_capacity(cfg, ("const", float(psi)), v4_top_cells(kind))


def v4_soil_mask(cfg, kind):
    """R's soil cells: every cell except the ones the reference's fill occupies (the sealed cells and the open top cells
    over the fill)."""
    m = ~cfg.sealed_mask()
    for (j, i) in v4_top_cells(kind):
        m[cfg.nz - 1, j, i] = False
    return m


def recharge(cfg, p0, s0, p1, s1, mask):
    """R [m^3]: ParFlow's storage terms, final minus initial, over `mask`."""
    import w4b1f_loam as fl
    from pids_network.sidecar import parflow_host as ph
    shape = np.asarray(p0).shape
    vol = cfg.dx * cfg.dy * np.asarray(cfg.thick_k(), float)[:, None, None] * np.ones(shape)
    por, ss = np.full(shape, ph.vg_of(cfg).theta_s), np.full(shape, ph.SS)
    return fl.storage(p1, s1, por, ss, vol, mask) - fl.storage(p0, s0, por, ss, vol, mask)


def v4_runs(long=False):
    if long:
        return [(f"rc_{soil}_{ic}_long_L1", soil, ic, "rc", "L1") for soil in ("clay", "loam") for ic in ("dry", "wet")]
    return [(f"{kind}_{soil}_{ic}_{lv}", soil, ic, kind, lv) for lv in ("L1", "L2") for soil in ("clay", "loam") for ic in ("dry", "wet")
            for kind in ("rc", "rc_fo")]


def v4_kw(soil, ic, kind, lv, long=False):
    """V4's run construction (prereg §2.4): (psi_i, the host cfg, S_eff, run_coupled's keywords). W4b-2n reuses it."""
    psi = V4_PSI[ic]
    cap = v4_capacities(psi)
    cfg = v4_cfg(soil, kind)
    C = v4_c_top(soil, psi, kind)
    S = cap["S_ch"] if kind == "rc" else cap["S_fo"]
    kw = dict(refine=LEVELS[lv], submodel_dt_frac=1.0 / 64, mapping="layers", elevation=(kind == "rc_fo"), profile="discrete",
              feedback=dict(w.FEEDBACK_1D), capacity_law="axial", min_chunk_frac=0.5, contact="lumped")
    if kind == "rc":
        kw["chain_kw"] = dict(dw_nf=cap["n_f"])
    if long:
        kw.update(rain_schedule=V4_LONG, t_end=1.5)
    return psi, cfg, S - C, kw


def _v4_one(out, name, soil, ic, kind, lv, long=False, log=print, tag=None, extra=None):
    """One V4 run and its matched featureless control. W4b-2n: `tag` names the run directory (default V4_<name>), `extra`
    adds diagnostics to run_coupled's keywords (none changes the march)."""
    import w4b1dd_diag as dd
    import w4b1f_loam as fl
    import w4b1g as g
    from pids_network.sidecar import parflow_host as ph
    psi, cfg, S_eff, kw = v4_kw(soil, ic, kind, lv, long=long)
    cap = v4_capacities(psi)
    C = v4_c_top(soil, psi, kind)
    S = cap["S_ch"] if kind == "rc" else cap["S_fo"]
    tag = f"V4_{name}" if tag is None else tag
    for t_ in (tag, tag + "_ctl"):
        dd._fresh_dir(out, t_)
    kw.update(extra or {})
    t0 = time.perf_counter()
    d = w.pair(out, tag, cfg, kind, S_eff, log, ic_of=lambda c: ("const", psi), **kw)
    z = fl._npz(os.path.join(out, tag, "coupled.npz"))
    zc = fl._npz(os.path.join(out, tag + "_ctl", "control.npz"))
    led = fl._json(z, "coupler_ledger")
    p0 = ph.initial_pressure_field(cfg, ("const", psi))
    s0 = ph.saturation_of_pressure(cfg, p0)
    R = recharge(cfg, p0, s0, np.asarray(z["press"]), np.asarray(z["satur"]), v4_soil_mask(cfg, kind))
    cfg_c = w.box(kind, soil, 0.25, sumps=False)
    p0c = ph.initial_pressure_field(cfg_c, ("const", psi))
    s0c = ph.saturation_of_pressure(cfg_c, p0c)
    R_feat_all = recharge(cfg_c, p0c, s0c, np.asarray(zc["press"]), np.asarray(zc["satur"]), np.ones(p0c.shape, bool))
    R_feat_mask = recharge(cfg_c, p0c, s0c, np.asarray(zc["press"]), np.asarray(zc["satur"]), v4_soil_mask(cfg, kind))
    cpl, ctl = d["coupled"], d["control"]
    Vs = np.asarray(z["V_seg"], float)
    n_ch = 20 if kind == "rc" else 19
    gap = float(cpl["exchange_gap_after_over_exchange"])
    res = dict(run=name, soil=soil, ic=ic, kind=kind, level=lv, long=long, prereg=PREREG, psi=psi, capacities=cap, C_top=C, S=S, S_eff=S_eff,
               wall_s=time.perf_counter() - t0, R=R, R_featureless_all=R_feat_all, R_featureless_mask=R_feat_mask,
               overflow_edge_m3=float(cpl["all_m3"]), runoff_m3=float(cpl["runoff_m3"]), Q_outlet_m3=float(cpl["Q_outlet_m3"]),
               V_channel_peak=float(Vs[:, :n_ch].sum(axis=1).max()), V_channel_end=float(Vs[-1, :n_ch].sum()),
               V_drywell_peak=(float(Vs[:, n_ch].max()) if kind == "rc" else None), V_drywell_end=(float(Vs[-1, n_ch]) if kind == "rc" else None),
               V_max_channel=float(S_eff), V_max_drywell=(cap["S_dw"] if kind == "rc" else None),
               exchange_m3=float(led["exchange"]), exchange_wet_m3=float(led["exchange_wet"]), exchange_dry_m3=float(led["exchange_dry"]),
               exchange_gap_after_over_exchange=gap, G_gap=bool(gap <= 0.01), G_run=g_run(cpl, ctl, z, led),
               G_M26=dict(C_top=C, sum_ok=bool(abs(float(Vs[0].sum()) + 0.0) <= 1e-12 and abs(cpl["V_max_total_m3"] - (S_eff + (cap["S_dw"] if kind == "rc" else 0.0))) <= 1e-9)),
               pond_peak_m=float(cpl["pond_peak_m"]), flags=g.flag_table(z), ledger=led, stopped=cpl.get("stopped"),
               reference=dict(R=(V4_REF_R_LONG if long else (V4_REF_R if kind == "rc" else V4_REF_R_CTL)).get((soil, ic))),
               coupled={k: v for k, v in cpl.items() if not isinstance(v, (list, dict))},
               control={k: v for k, v in ctl.items() if not isinstance(v, (list, dict))})
    return res


def stage_V4(out, only=None, log=print, long=False):
    """V4 (prereg §2.4): the RC coupled (channel + drywell, M5) and the free-outlet control, {clay, loam} x {dry, wet}, at L1 /
    L2, each with its matched featureless control -> W4b2_V4_<run>.json (V4long: the long storm, coupled, L1)."""
    import w4b1f_loam as fl
    prefix = "W4b2_V4long_" if long else "W4b2_V4_"
    for name, soil, ic, kind, lv in v4_runs(long):
        if only and name not in only.split(","):
            continue
        if fl._load_json(out, prefix + name) is not None:
            continue
        res = _v4_one(out, name, soil, ic, kind, lv, long=long, log=log)
        fl._save_json(out, prefix + name, res)
        log(f"  V4{' long' if long else ''} {name}: R {res['R']:.4f} m^3 (ref {res['reference']['R']}); overflow {res['overflow_edge_m3']:.4f}; "
            f"outlet {res['Q_outlet_m3']:.4f}; gap {res['exchange_gap_after_over_exchange']:.2e}; flags {res['flags']['count']}; "
            f"G-run {res['G_run']['passes']}; {res['wall_s']:.0f} s")


def stage_V4long(out, only=None, log=print):
    return stage_V4(out, only=only, log=log, long=True)



# ---- the summary (prereg §3) ----------------------------------------------------------------------------------------
V4_PROBE_LIMIT_S = 45 * 60


def _readable(r):
    return bool(r is not None and r["G_run"]["passes"] and r["G_gap"])


def v8_summary(get):
    out, ok = {}, True
    for lv in ("L1", "L2"):
        o, a = get(f"W4b2_V8_open_{lv}"), get(f"W4b2_V8_amp_{lv}")
        e = dict(open_readable=_readable(o), amp_readable=_readable(a))
        if o is not None:
            e.update(ratio=o["readings"]["ratio"], s_eq=o["readings"]["s_eq_0p5"], ratio_ok=o["criteria"]["ratio"], s_eq_ok=o["criteria"]["s_eq"])
        if a is not None:
            e.update(gain=a["readings"]["gain_formula"], gain_ok=a["criteria"]["gain"])
        crit = [e.get("ratio_ok"), e.get("s_eq_ok"), e.get("gain_ok")]
        e["passes"] = bool(e["open_readable"] and e["amp_readable"] and all(c is True for c in crit))
        ok = ok and e["passes"]
        out[lv] = e
    out["passes"] = bool(ok)
    out["criteria_both_levels"] = {k: bool(all(out[lv].get(f"{k}_ok") is True for lv in ("L1", "L2"))) for k in ("ratio", "s_eq", "gain")}
    return out


def n_summary(get):
    ref, ref2 = get("W4b2_Nref"), get("W4b2_Nref2")
    out = dict(N_reading=(ref or {}).get("reading"), N_prime_reading=(ref2 or {}).get("reading"), levels={})
    for lv in LEVELS:
        r = get(f"W4b2_N_{lv}")
        if r is None:
            out["levels"][lv] = None
            continue
        out["levels"][lv] = dict(readable=_readable(r), inside_band=r["readings"]["inside_band"], arrest=r["readings"]["arrest"],
                                 d_arrest=r["readings"]["d_arrest"], prediction_held=r["prediction"]["held"],
                                 G_run_values=r["G_run"]["values"])
    lv_ok = [v for v in out["levels"].values() if v is not None]
    unread = [lv for lv, v in out["levels"].items() if v is not None and not v["readable"]]
    if out["N_prime_reading"] != "target":
        out["reading"] = out["N_prime_reading"] or "missing"
    elif len(lv_ok) < len(LEVELS):
        out["reading"] = "incomplete"
    elif unread:
        out["reading"] = f"construction failure at {','.join(unread)}"
    else:
        out["reading"] = "PASS" if all(v["inside_band"] for v in lv_ok) else "FAIL"
    return out


def v4_summary(get):
    probe = get("W4b2_V4_rc_clay_dry_L1")
    probe_s = float(probe["coupled"]["wall_s"]) if probe else None
    single = bool(probe_s is not None and probe_s > V4_PROBE_LIMIT_S)
    levels = {soil: (["L1"] if (single and soil == "clay") else ["L1", "L2"]) for soil in ("clay", "loam")}
    out = dict(probe_wall_s=probe_s, clay_single_level=single, levels=levels, readings={}, criteria={})
    allok = True
    for soil in ("clay", "loam"):
        for lv in levels[soil]:
            R, Rc, rd = {}, {}, True
            for ic in ("dry", "wet"):
                c, f = get(f"W4b2_V4_rc_{soil}_{ic}_{lv}"), get(f"W4b2_V4_rc_fo_{soil}_{ic}_{lv}")
                if c is None or f is None:
                    rd = None
                    break
                R[ic], Rc[ic] = c["R"], f["R"]
                rd = rd and _readable(c) and _readable(f)
            key = f"{soil}_{lv}"
            if rd is None:
                out["criteria"][key] = dict(status="missing")
                allok = False
                continue
            cc = {ic: R[ic] > Rc[ic] for ic in R}
            ratio = {ic: R[ic] / Rc[ic] - 1.0 for ic in R}
            dw = R["dry"] / R["wet"] - 1.0
            e = dict(readable=bool(rd), R=R, R_control=Rc, coupled_over_control=ratio, coupled_gt_control=cc, dry_over_wet=dw,
                     ref_coupled_over_control={ic: V4_REF_R[(soil, ic)] / V4_REF_R_CTL[(soil, ic)] - 1.0 for ic in R},
                     ref_dry_over_wet=V4_REF_R[(soil, "dry")] / V4_REF_R[(soil, "wet")] - 1.0)
            e["order_ok"] = bool(dw > 0) if soil == "clay" else bool(abs(dw) < V4_LOAM_TOL)
            e["passes"] = bool(rd and all(cc.values()) and e["order_ok"])
            e["prediction"] = dict(coupled_over_control=all(V4_PRED["coupled_over_control"][0] <= v <= V4_PRED["coupled_over_control"][1] for v in ratio.values()),
                                   order=(V4_PRED["clay_dry_over_wet"][0] <= dw <= V4_PRED["clay_dry_over_wet"][1]) if soil == "clay" else (abs(dw) < V4_PRED["loam_abs"]))
            out["criteria"][key] = e
            allok = allok and e["passes"]
    out["passes"] = bool(allok)
    return out


def stage_summary(out, log=print):
    """The W4b-2 gates and readings from the archived JSONs -> W4b2_gates.json (prereg §3)."""
    import w4b1f_loam as fl
    if fl._load_json(out, "W4b2_gates") is not None:
        raise SystemExit("W4b2_gates.json exists (immutable)")
    get = lambda name: fl._load_json(out, name)
    res = dict(prereg=PREREG, V8=v8_summary(get), N=n_summary(get), V4=v4_summary(get))
    res["W4b2_passes"] = bool(res["V8"]["passes"] and res["V4"]["passes"])
    fl._save_json(out, "W4b2_gates", res)
    log(f"  W4b-2: V8 {res['V8']['passes']} {res['V8']['criteria_both_levels']}; N {res['N']['reading']}; V4 {res['V4']['passes']} "
        f"(clay single level {res['V4']['clay_single_level']}); W4b-2 PASS {res['W4b2_passes']}")
    return res



# ---- post hoc (labelled; NOT a registered reading): the RC record's own books standard ---------------------------------
POSTHOC_BOOKS = 0.01                                               # the RC record's end-closure standard (<= 1 %, closed subsurface)


def v4_posthoc(get, books=POSTHOC_BOOKS):
    """V4's orderings read with the RC record's books standard (|host residual| <= 1 % of rain) in place of G-run's 1e-3, and
    without its relative sub-model closure clause (degenerate for an empty drywell's inactive slices) -- a labelled post hoc
    reading beside the registered one, never replacing it."""
    def ok(r):
        return bool(r is not None and abs(r["G_run"]["values"]["host_resid_over_rain"]) <= books and abs(r["G_run"]["values"]["network_closure_m3"]) <= 1e-8
                    and r["G_run"]["values"]["schedule_identity"] is not False and r["G_gap"])
    reg = v4_summary(get)
    out = dict(label="POST HOC: the RC record's books standard (<= 1 %), no relative sub-model closure clause; not a registered reading",
               books=books, levels=reg["levels"], criteria={})
    allok = True
    for key, e in reg["criteria"].items():
        if e.get("status") == "missing":
            out["criteria"][key] = e
            allok = False
            continue
        soil, lv = key.split("_")
        runs = [get(f"W4b2_V4_{k}_{soil}_{ic}_{lv}") for k in ("rc", "rc_fo") for ic in ("dry", "wet")]
        readable = all(ok(r) for r in runs)
        books_vals = {f"{k}_{ic}": r["G_run"]["values"]["host_resid_over_rain"] for (k, ic), r in zip([(k, ic) for k in ("rc", "rc_fo") for ic in ("dry", "wet")], runs)}
        f = dict(readable=readable, books=books_vals, coupled_over_control=e["coupled_over_control"], coupled_gt_control=e["coupled_gt_control"],
                 dry_over_wet=e["dry_over_wet"], order_ok=e["order_ok"], ref_coupled_over_control=e["ref_coupled_over_control"],
                 ref_dry_over_wet=e["ref_dry_over_wet"], R=e["R"], R_control=e["R_control"])
        f["passes"] = bool(readable and all(e["coupled_gt_control"].values()) and e["order_ok"])
        out["criteria"][key] = f
        allok = allok and f["passes"]
    out["passes"] = bool(allok)
    return out


def stage_posthoc(out, log=print):
    import w4b1f_loam as fl
    if fl._load_json(out, "W4b2_posthoc") is not None:
        raise SystemExit("W4b2_posthoc.json exists (immutable)")
    get = lambda name: fl._load_json(out, name)
    res = dict(prereg=PREREG, V4=v4_posthoc(get))
    fl._save_json(out, "W4b2_posthoc", res)
    for k, v in res["V4"]["criteria"].items():
        log(f"  POST HOC V4 {k}: readable {v.get('readable')}; coupled/control {v.get('coupled_over_control')}; dry/wet {v.get('dry_over_wet')}; passes {v.get('passes')}")
    return res


def stage_Nref2(out, log=print):
    """§7 deviation 3: N' -- N's references at ResidualTol 1e-7 -> W4b2_Nref2.json."""
    return stage_Nref(out, log=log, names=N_REF2, json_name="W4b2_Nref2", tag="N_ref2")


N_TARGET_JSON = "W4b2_Nref2"


# ---- the Codex review (2026-10-06): its numbers from the archives (no simulation) --------------------------------------
REVIEW = "validation/sanity/W4b-2_W5-i_critical_review__2026-10-06.md"


def gap_budget(times, V_seg, inflow, exchange_rate, outlet_vol, return_rate, t0, t1):
    """Review §5: the network's budget over [t0, t1] (both chunk boundaries) from a run's archived series [m^3] -- storage
    change, delivered inflow, wall exchange (+ into soil), outlet export, overflow returned, and the closure. Per-chunk
    entries sit at the chunk's end index; exchange and return are rates."""
    t = np.asarray(times, float)
    dt = np.diff(t)
    i0, i1 = _exact_index(t, t0), _exact_index(t, t1)
    sl, sd = slice(i0 + 1, i1 + 1), slice(i0, i1)
    V, ret = np.asarray(V_seg, float), np.asarray(return_rate, float)
    V = V.sum(axis=1) if V.ndim == 2 else V
    ret = ret.sum(axis=1) if ret.ndim == 2 else ret
    b = {"dV": float(V[i1] - V[i0]), "inflow": float(np.asarray(inflow, float)[sl].sum()),
         "exchange": float((np.asarray(exchange_rate, float)[sl] * dt[sd]).sum()), "outlet": float(np.asarray(outlet_vol, float)[sl].sum()),
         "return": float((ret[sl] * dt[sd]).sum())}
    b["closure"] = b["inflow"] - b["dV"] - b["exchange"] - b["outlet"] - b["return"]
    return b


def v4_increments(get):
    """Review §4: per case and level, the RC - free-outlet recharge increment (represented and reference) and the
    represented's relative overestimate; the free-outlet control's deficit against its reference and its |host residual|;
    both runs' relative sub-model closure. Post hoc diagnostics of unreadable runs."""
    out = {}
    for lv in ("L1", "L2"):
        for soil in ("clay", "loam"):
            for ic in ("dry", "wet"):
                c, f = get(f"W4b2_V4_rc_{soil}_{ic}_{lv}"), get(f"W4b2_V4_rc_fo_{soil}_{ic}_{lv}")
                if c is None or f is None:
                    continue
                rep, ref = c["R"] - f["R"], V4_REF_R[(soil, ic)] - V4_REF_R_CTL[(soil, ic)]
                fc, cc = f["G_run"]["values"]["submodel_closure"], c["G_run"]["values"]["submodel_closure"]
                out[f"{soil}_{ic}_{lv}"] = dict(represented=rep, reference=ref, overestimate=rep / ref - 1.0, fo_R=f["R"], fo_R_ref=V4_REF_R_CTL[(soil, ic)],
                                                fo_deficit=V4_REF_R_CTL[(soil, ic)] - f["R"], fo_resid_abs=abs(f["ledger"]["resid"]),
                                                rc_resid_abs=abs(c["ledger"]["resid"]), fo_closure=fc, rc_closure=cc,
                                                fo_closure_clause_fails=bool(fc > 1e-8), rc_closure_clause_fails=bool(cc > 1e-8))
    return out


def m26_head_per_litre(V_seg, S_eff, S_drain):
    """Review §5: M26's mean level over the porosity law's at the same segment inventories, per litre of inventory [mm / L]
    (w4b1i.vessel_head_shift on the pad chain) -- algebraic, not a counterfactual."""
    import w4b1i as i_
    V = np.asarray(V_seg, float)
    return float(i_.vessel_head_shift(h.m26_cfg("pad"), S_eff, S_drain, V) / V.sum())          # m per m^3 = mm per L


def stage_review(out, log=print):
    """The review's numbers -> W4b2_review.json (written once). Archives read only; no simulation."""
    import w4b1f_loam as fl
    import w4b1i as i_
    if fl._load_json(out, "W4b2_review") is not None:
        raise SystemExit("W4b2_review.json exists (immutable)")
    t0 = time.perf_counter()
    get = lambda name: fl._load_json(out, name)
    res = dict(prereg=PREREG, review=REVIEW, units="m^3 unless named",
               sources=["W4b2_V4_*.json", "V8_<run>_<lv>/coupled.npz", "W4b2_V8_*.json", "W4b2_N_<lv>.json", "N_<lv>/coupled.npz"])
    res["V4_increments"] = v4_increments(get)
    res["V8"] = {}
    for which in ("open", "amp"):
        for lv in ("L1", "L2"):
            z = fl._npz(os.path.join(out, f"V8_{which}_{lv}", "coupled.npz"))
            led = fl._json(z, "coupler_ledger")
            args = (z["times"], z["V_seg"], z["network_inflow"], z["exchange_rate"], z["outlet_vol"], z["return_seg"])
            whole = gap_budget(*args, 0.0, float(np.asarray(z["times"])[-1]))
            r = get(f"W4b2_V8_{which}_{lv}")
            e = dict(gap=gap_budget(*args, 0.3, 0.5),
                     conventions_check=dict(dV=whole["dV"] - led["dS_network"], exchange=whole["exchange"] - led["exchange"],
                                            outlet=whole["outlet"] - led["Q_outlet"], ret=whole["return"] - led["return"]))
            if which == "open":
                ref = r["reference"]
                e["cq_over_ref"] = dict(storm1=r["readings"]["storm1"] / ref["storm1"] - 1.0, storm2=r["readings"]["storm2"] / ref["storm2"] - 1.0)
            res["V8"][f"{which}_{lv}"] = e
    res["N"] = {}
    for lv in LEVELS:
        r = get(f"W4b2_N_{lv}")
        z = fl._npz(os.path.join(out, f"N_{lv}", "coupled.npz"))
        Vs = np.asarray(z["V_seg"], float)
        k = int(np.argmax(Vs.sum(axis=1)))
        res["N"][lv] = dict(arrest=r["readings"]["arrest"], arrest_ref=r["readings"]["arrest_ref"], d_arrest=r["readings"]["d_arrest"],
                            d_arrest_rel=r["readings"]["d_arrest"] / r["readings"]["arrest_ref"], readable=_readable(r),
                            V_net_peak=float(Vs[k].sum()), t_V_net_peak=float(np.asarray(z["times"])[k]),
                            m26_mm_per_L=m26_head_per_litre(Vs[k], r["S_eff"], r["S_drain"]),
                            m26_shift_at_peak_mm=i_.vessel_head_shift(h.m26_cfg("pad"), r["S_eff"], r["S_drain"], Vs[k]) * 1e3)
    res["wall_s"] = time.perf_counter() - t0
    fl._save_json(out, "W4b2_review", res)
    for k, e in res["V4_increments"].items():
        log(f"  W4b2 review V4 {k}: increment {e['represented']:.5f} vs {e['reference']:.5f} ({e['overestimate'] * 100:+.2f} %); FO deficit "
            f"{e['fo_deficit'] / L:.1f} L, |resid| {e['fo_resid_abs'] / L:.2f} L; FO closure {e['fo_closure']:.1e}")
    for k, e in res["V8"].items():
        g = e["gap"]
        log(f"  W4b2 review V8 {k} gap: dV {g['dV'] / L:+.3f} in {g['inflow'] / L:.3f} ex {g['exchange'] / L:+.3f} out {g['outlet'] / L:.3f} "
            f"ret {g['return'] / L:.3f} closure {g['closure']:.1e}; conventions {max(abs(v) for v in e['conventions_check'].values()):.1e}")
    for lv, e in res["N"].items():
        log(f"  W4b2 review N {lv}: {e['d_arrest_rel'] * 100:+.2f} %; M26 {e['m26_mm_per_L']:.5f} mm/L, {e['m26_shift_at_peak_mm']:.2f} mm at the peak")
    return res


STAGES = {"V8": stage_V8, "Nref": stage_Nref, "Nref2": stage_Nref2, "N": stage_N, "V4": stage_V4, "V4long": stage_V4long, "summary": stage_summary, "posthoc": stage_posthoc,
          "review": stage_review}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--stage", required=True)
    ap.add_argument("--only", default=None)
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    for st in a.stage.split(","):
        fn = STAGES[st]
        t0 = time.perf_counter()
        print(f"[{time.strftime('%H:%M:%S')}] stage {st}", flush=True)
        fn(a.out, only=a.only) if "only" in fn.__code__.co_varnames else fn(a.out)
        print(f"[{time.strftime('%H:%M:%S')}] stage {st} done in {time.perf_counter() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()
