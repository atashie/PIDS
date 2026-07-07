#!/usr/bin/env python3
"""B0'/B1' pad batteries — registered evaluation (Phase-B re-registration doc, post-Codex §6).

Pure glue over the TESTED feature_analysis functions + analyze_spike (schedule-aware). Sections:
  B0'  storage-identity classifier per soil (amputated legs; Δvol := ΔQ_gap; license verdict)
  B1'  five failure boundaries: (i) rain-capped (ii) loam competition (iii) intake-limited burst
       (iv) WT-rise (v) two-storm regeneration (equal-length attribution windows via windowed_cum)

Run host-side: python bprime_report.py [--root .../summaries]
"""
import argparse
import os

import numpy as np

import feature_analysis as fa
import spike_a0_analyze as sa

CATCH_AREA = 3.0 * 3.8                      # catchment strip [m^2]
PLATEAU = 3.05                              # m^3/d -- HEURISTIC from the banked S1b/S4b pair (doc §3)
REF_ARREST = (3.708 - 1.850) / 3.708        # banked reference-case gap-lane arrest fraction (~50%)

RUNS = {
    # banked references (Phase A)
    "clay_base": "trench_clay_base_pad_ps0.1_sd0.6_g48x24x16.npz",
    "clay_amp864": "trench_clay_feat_w0.3_sb3_pad_ps0.1_sd0.6_g48x24x16.npz",
    "clay_open864": "trench_clay_feat_w0.3_sb1_pad_ps0.1_sd0.6_g48x24x16.npz",
    # B0'
    "bp0_clay_amp8.64": "trench_clay_feat_w0.3_sb3_ks8.64_pad_ps0.1_sd0.6_g48x24x16.npz",
    "bp0_loam_base": "trench_loam_base_pad_ps0.1_sd0.6_g48x24x16.npz",
    # amp8.64 = the ENVELOPE HOLE (doc §7 D2): stalls at ss5/ss20/SMG; the SMG npz is kept as the
    # stalled-row evidence; the loam mild rung is the registered 86.4 amendment
    "bp0_loam_amp8.64": "trench_loam_feat_w0.3_sb3_ks8.64_pad_ps0.1_sd0.6_pcSMG_g48x24x16.npz",
    "bp0_loam_amp86.4": "trench_loam_feat_w0.3_sb3_ks86.4_pad_ps0.1_sd0.6_g48x24x16.npz",
    "bp0_loam_amp864": "trench_loam_feat_w0.3_sb3_pad_ps0.1_sd0.6_g48x24x16.npz",
    # B1'
    "bp1_cap_feat": "trench_clay_feat_w0.3_sb1_pad_ps0.1_sd0.06_g48x24x16.npz",
    "bp1_cap_base": "trench_clay_base_pad_ps0.1_sd0.06_g48x24x16.npz",
    "bp1_loam_feat": "trench_loam_feat_w0.3_sb1_pad_ps0.1_sd0.6_g48x24x16.npz",
    "bp1_burst_feat": "trench_clay_feat_w0.3_sb1_pad_ps0.1_sd0.075_rr2_g48x24x16.npz",
    "bp1_burst_base": "trench_clay_base_pad_ps0.1_sd0.075_rr2_g48x24x16.npz",
    "bp1_wt_open": "trench_clay_feat_w0.3_sb1_pad_ps0.1_sd1.2_g48x24x16.npz",
    "bp1_wt_amp": "trench_clay_feat_w0.3_sb3_pad_ps0.1_sd1.2_g48x24x16.npz",
    "bp1_wt_base": "trench_clay_base_pad_ps0.1_sd1.2_g48x24x16.npz",
    "bp1_2s_open": "trench_clay_feat_w0.3_sb1_pad_ps0.1_2storm_g48x24x16.npz",
    "bp1_2s_amp": "trench_clay_feat_w0.3_sb3_pad_ps0.1_2storm_g48x24x16.npz",
    # D4: the two-storm baseline lost storm 2 at ss20 AND SMG (descending-residual class) ->
    # the documented tol-1e-5 rung (doc §7); if this one is stalled too, (v) falls back to the
    # registered vessel-gain observable
    "bp1_2s_base": "trench_clay_base_pad_ps0.1_2storm_tol1e-5_g48x24x16.npz",
}

TWO_STORM_WINDOWS = [(0.0, 0.5), (0.5, 1.0)]   # registered equal-length attribution (doc §3.5)


def _frame(times, t):
    i = np.flatnonzero(np.abs(np.asarray(times, float) - t) < 1e-9)
    if i.size == 0:
        raise ValueError(f"t={t} not on a saved frame")
    return int(i[0])


def _extras(npz):
    """Series-level quantities the boundary gates need (beyond analyze_spike's finals)."""
    times = np.asarray(npz["times"], float)
    dx, dz = fa._f(npz, "dx"), fa._f(npz, "dz")
    dzs = np.asarray(npz["dz_scale"], float)
    sy = fa._f(npz, "pad_sy")
    nman = fa._f(npz, "n_man")
    gap = np.asarray(npz["gap_cols"], int)
    e = dict(times=times,
             gap_series=fa.lane_edge_flux(times, npz["press"], gap, sy, nman, dx))
    if bool(np.asarray(npz["feature_on"])):
        mask, _, lv = sa.vessel_masks(npz)
        e["V"], e["V_max"] = fa.vessel_drainable_storage(npz["theta"], mask, lv)
        e["t_fill"] = fa.fill_time(times, e["V"])
        th = fa.corrected_theta(npz)
        por_f = fa._f(npz, "feat_porosity")
        e["mean_s_at"] = lambda t: fa.vessel_mean_saturation(th[_frame(times, t)], mask, por_f)
        trench = np.asarray(npz["trench_cols"], int)
        vmode = str(np.asarray(npz["vely_mode"]))
        if vmode in ("faces", "cells"):
            vp = np.asarray(npz["vely_plane"], float)[:, :, trench]
            e["cq_series"] = fa.plane_flux_from_vely(times, vp, dx, dz, dzs)
    return e


def _overfill(npz):
    """Baseline overfill audit at the LAST rain-off frame (registered: never fires on the pad).
    Adds ``consumed`` = dW/initial-drainable-air -- the substantive box-limit signature (the
    absolute mean-S threshold is retention-fragile on clay: initial mean_S is already ~0.97).
    Uses the nearest frame at/before the rain-off (stalled runs lack the exact frame)."""
    times = np.asarray(npz["times"], float)
    sched = (np.asarray(npz["rain_schedule"], float)
             if "rain_schedule" in npz and np.asarray(npz["rain_schedule"]).size else None)
    sd_eff = (fa._f(npz, "storm_dur") if sched is None
              else float(max(t1 for t0, t1, r in sched if r > 0)))
    i = int(np.argmin(np.abs(times - min(sd_eff, times[-1]))))
    th = fa.corrected_theta(npz)
    por = fa._f(npz, "porosity")
    dzs = np.asarray(npz["dz_scale"], float)
    vol = fa._f(npz, "dx") * fa._f(npz, "dy") * fa._f(npz, "dz") * dzs[:, None, None]
    mean_s = float(th[i].mean() / por)
    air0 = float(((por - th[0]) * vol).sum())
    consumed = float(((th[i] - th[0]) * vol).sum()) / air0 if air0 > 0 else float("inf")
    d = np.maximum(np.asarray(npz["press"], float)[i, -1, :, :], 0.0)
    lim, aud = fa.gate_box_limited(mean_s, float((d > 1e-4).mean()))
    aud["consumed"] = consumed
    return lim, aud


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="/root/parflow-runs/trench_v1/summaries")
    a = ap.parse_args()
    S, X, Z = {}, {}, {}
    for k, fn in RUNS.items():
        p = os.path.join(a.root, fn)
        if not os.path.exists(p):
            print(f"[pending] {k}: {fn}")
            continue
        S[k] = sa.analyze_spike(p)
        Z[k] = fa.load(p)
        X[k] = _extras(Z[k])

    # ---- per-run audit table ----
    print(f"\n{'run':>18s} {'frames':>6s} {'stall':>5s} {'CQ[m3]':>8s} {'Q_gap':>7s} "
          f"{'V_max':>6s} {'booksV2 end/drift%':>19s} {'lane%':>7s} {'overfill':>9s}")
    for k, s in S.items():
        gb2, ge2, gd2 = s["gate_books_v2"]
        cq = s.get("cq", float("nan"))
        vm = X[k].get("V_max", float("nan"))
        ofl = ""
        if not s["feature_on"]:
            if s["stalled"]:
                ofl = "STALLED"
            else:
                lim, aud = _overfill(Z[k])
                ofl = (f"FIRED {aud['consumed']:.2f}" if lim
                       else f"S={aud['base_mean_s_end']:.2f}/{aud['consumed']:.2f}")
        print(f"{k:>18s} {s['n_frames']:>6d} {str(s['stalled']):>5s} {cq:>8.4f} {s['q_gap']:>7.3f} "
              f"{vm:>6.3f} {('PASS' if gb2 else 'FAIL') + f' {100*ge2:.2f}/{100*gd2:.3f}':>19s} "
              f"{100*s['gate_lane'][1]:>+7.2f} {ofl:>9s}")

    # ---- B0' storage-identity classifier (Δvol := ΔQ_gap, per amended §2) ----
    print("\n== B0' storage identity (amputated legs; Δvol := ΔQ_gap = Q_gap,base - Q_gap,amp) ==")
    # loam mild rung = 86.4 (registered amendment, doc §7 D2: 8.64 is a solver-envelope hole)
    for soil, base_k, rungs in (("clay", "clay_base", {8.64: "bp0_clay_amp8.64", 864.0: "clay_amp864"}),
                                ("loam", "bp0_loam_base", {86.4: "bp0_loam_amp86.4", 864.0: "bp0_loam_amp864"})):
        if base_k not in S or any(v not in S for v in rungs.values()):
            print(f"  [{soil}] pending")
            continue
        stalled = [k for k in [base_k, *rungs.values()] if S[k]["stalled"]]
        if stalled:
            print(f"  [{soil}] STALLED (invalid; solver-ladder rerun pending): {', '.join(stalled)}")
            continue
        catch_rain = fa._f(Z[base_k], "rate") * CATCH_AREA * 0.6
        lim, _ = _overfill(Z[base_k])
        dqs = {}
        ok_all = True
        for ks, k in sorted(rungs.items()):
            dq = S[base_k]["q_gap"] - S[k]["q_gap"]
            vmax = X[k]["V_max"]
            err = abs(dq - vmax) / vmax
            dqs[ks] = dq
            ok = err <= 0.15
            ok_all &= ok
            print(f"  [{soil}] ks={ks:6g}: dQ_gap={dq:+.4f} m3  V_max={vmax:.4f}  "
                  f"identity err={100*err:.1f}% (<=15%)  -> {'PASS' if ok else 'FAIL'}")
        lo, hi = sorted(dqs)
        rung_pp = abs(dqs[lo] - dqs[hi]) / catch_rain * 100.0
        ok_rung = rung_pp <= 1.0
        verdict = ok_all and ok_rung and not lim
        print(f"  [{soil}] rung agreement: {rung_pp:.2f} pp of catchment rain (<=1)  "
              f"overfill={'FIRED' if lim else 'clear'}  => "
              f"{'STORAGE LICENSE GRANTED (mild contrast, storage quantities only)' if verdict else 'NOT LICENSED'}")

    bad = [k for k, s in S.items() if s["stalled"]]
    if bad:
        print(f"\n⚠ STALLED runs (excluded from boundary gates; solver ladder pending): {', '.join(bad)}")
    S = {k: v for k, v in S.items() if not v["stalled"]}

    # ---- B1' (i) rain-capped ----
    if "bp1_cap_feat" in S:
        cq = S["bp1_cap_feat"]["cq"]
        print(f"\n== B1'(i) rain-capped (0.5 x 0.06 d) ==\n  CQ={cq:.4f} m3 (gate <= 0.15)  "
              f"-> {'PASS' if cq <= 0.15 else 'FAIL'}")

    # ---- B1' (ii) loam competition ----
    if "bp1_loam_feat" in S and "bp0_loam_base" in S:
        cq_l = S["bp1_loam_feat"]["cq"]
        qg_l = S["bp0_loam_base"]["q_gap"]
        ok = (cq_l < 1.654) and (qg_l < 3.708)
        print(f"\n== B1'(ii) loam competition ==\n  CQ_loam={cq_l:.4f} (< clay 1.654: {cq_l < 1.654})  "
              f"Q_gap_base,loam={qg_l:.3f} (< clay 3.708: {qg_l < 3.708})  -> {'PASS' if ok else 'FAIL'}")

    # ---- B1' (iii) intake-limited burst ----
    if "bp1_burst_feat" in S and "bp1_burst_base" in S:
        qb, qf = S["bp1_burst_base"]["q_gap"], S["bp1_burst_feat"]["q_gap"]
        arrest = (qb - qf) / qb
        ms = X["bp1_burst_feat"]["mean_s_at"](0.075)
        tf = X["bp1_burst_feat"]["t_fill"]
        attributed = "INTAKE-LIMITED (vessel unfilled at storm end)" if ms < 0.95 else \
                     "vessel FULL at storm end -> supply/hydraulics, not intake (report as such)"
        print(f"\n== B1'(iii) intake-limited burst (2.0 x 0.075 d) ==\n"
              f"  arrest={100*arrest:.1f}% vs reference {100*REF_ARREST:.1f}% "
              f"(predict SMALLER: {arrest < REF_ARREST})\n"
              f"  attribution: vessel S(storm end)={ms:.3f}  t_fill={tf:.3f} d  -> {attributed}")

    # ---- B1' (iv) WT-rise ----
    if all(k in S for k in ("bp1_wt_open", "bp1_wt_amp", "bp1_wt_base")):
        tf = X["bp1_wt_open"]["t_fill"]
        pred = PLATEAU * (1.2 - tf)
        cq = S["bp1_wt_open"]["cq"]
        err = abs(cq - pred) / pred
        dq = S["bp1_wt_base"]["q_gap"] - S["bp1_wt_amp"]["q_gap"]
        vmax = X["bp1_wt_amp"]["V_max"]
        ratio = dq / vmax
        print(f"\n== B1'(iv) WT-rise (0.5 x 1.2 d) ==\n"
              f"  OPEN persistence: t_fill={tf:.3f}  pred={pred:.3f} (plateau {PLATEAU} heuristic)  "
              f"CQ={cq:.4f}  err={100*err:.1f}% (<=25%)  -> {'PASS' if err <= 0.25 else 'FAIL'}\n"
              f"  AMP consumption: dQ_gap={dq:.4f}  V_max={vmax:.4f}  ratio={ratio:.3f} "
              f"(< 0.95 = WT fills part of the vessel from below)  -> "
              f"{'AS PREDICTED' if ratio < 0.95 else 'NOT SEEN (vessel fills from arrested runoff alone)'}")

    # ---- B1' (v) two-storm regeneration ----
    if all(k in S for k in ("bp1_2s_open", "bp1_2s_amp")):
        xo, xa = X["bp1_2s_open"], X["bp1_2s_amp"]
        cqw = fa.windowed_cum(xo["times"], xo["cq_series"], TWO_STORM_WINDOWS)
        ratio = cqw[1] / cqw[0]
        s_open = xo["mean_s_at"](0.50)
        s_amp = xa["mean_s_at"](0.50)
        print(f"\n== B1'(v) two-storm regeneration (0.30 + 0.20 gap + 0.30 + 0.30 rec) ==\n"
              f"  OPEN delivery: storm1(0-0.5)={cqw[0]:.4f}  storm2(0.5-1.0)={cqw[1]:.4f}  "
              f"ratio={ratio:.3f} (gate |ratio-1|<=0.20)  -> {'PASS' if abs(ratio - 1) <= 0.20 else 'FAIL'}\n"
              f"  antecedent (t=0.50): open vessel S={s_open:.3f} (predict <0.6: {s_open < 0.6})  "
              f"amp S={s_amp:.3f} (expect >=0.9)")
        i50 = _frame(xa["times"], 0.50)
        vmax_s1 = float(np.asarray(xa["V"])[:i50 + 1].max())
        # the lane-arrest branch needs a MASS-SOUND baseline: the tol-1e-5 base completes but
        # fails books v2 (9.4% closure; its gap flux is depressed below the amputated run's,
        # yielding negative arrests) -> books-rejected bases fall through to the vessel fallback
        if "bp1_2s_base" in S and not S["bp1_2s_base"]["gate_books_v2"][0]:
            print(f"  (two-storm baseline REJECTED by books v2: end closure "
                  f"{100*S['bp1_2s_base']['gate_books_v2'][1]:.2f}% -> vessel-gain fallback)")
            del S["bp1_2s_base"]
        if "bp1_2s_base" in S:
            xb = X["bp1_2s_base"]
            gw_b = fa.windowed_cum(xb["times"], xb["gap_series"], TWO_STORM_WINDOWS)
            gw_a = fa.windowed_cum(xa["times"], xa["gap_series"], TWO_STORM_WINDOWS)
            dq1, dq2 = gw_b[0] - gw_a[0], gw_b[1] - gw_a[1]
            if s_amp >= 0.9:
                ok = dq2 <= 0.15 * dq1
                print(f"  AMP one-shot: dQ_gap storm1={dq1:.4f}  storm2={dq2:.4f}  "
                      f"(gate storm2 <= 0.15 x storm1)  -> {'PASS' if ok else 'FAIL'}")
            else:
                regained = vmax_s1 - float(np.asarray(xa["V"])[i50])
                err = abs(dq2 - regained) / max(regained, 1e-12)
                print(f"  AMP drained below 0.9 (seepage finding) -> fallback gate: storm2 dQ_gap={dq2:.4f} "
                      f"vs regained capacity {regained:.4f}  err={100*err:.1f}% (<=25%)  "
                      f"-> {'PASS' if err <= 0.25 else 'FAIL'}")
        else:
            # registered VESSEL-GAIN fallback (doc §7 D4: no in-envelope two-storm baseline)
            gain_s2 = xa["V_max"] - float(np.asarray(xa["V"])[i50])
            r = gain_s2 / vmax_s1
            print(f"  AMP one-shot (VESSEL-GAIN fallback; baseline outside the solver envelope): "
                  f"gain s1={vmax_s1:.4f}  s2={gain_s2:.4f}  ratio={r:.3f} (gate <= 0.15)  "
                  f"-> {'PASS' if r <= 0.15 else 'FAIL'}")
        # per-window books audit (registered: audit-only, never a delivery number)
        for k in ("bp1_2s_open", "bp1_2s_amp", "bp1_2s_base"):
            if k not in S:
                continue
            npz = Z[k]
            wp = fa.windowed_partition(npz["times"], npz["press"], fa.corrected_theta(npz),
                                       fa._f(npz, "dx"), fa._f(npz, "dy"), fa._f(npz, "dz"),
                                       np.asarray(npz["rain_schedule"], float), TWO_STORM_WINDOWS,
                                       dz_scale=np.asarray(npz["dz_scale"], float))
            print(f"  books audit {k}: " + "  ".join(
                f"w{i}: rain={w['rain']:.3f} out={w['total_out']:.3f}" for i, w in enumerate(wp)))


if __name__ == "__main__":
    main()
