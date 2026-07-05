#!/usr/bin/env python3
"""A2 conveyance battery — registered gate evaluation (A0 doc §11 re-registration + sb3 correction).

Evidence set = 4 banked spike b-runs + 7 battery runs. Gates:
  G-metered-outlet : books v2 (end <= 1%, late drift <= 0.1%) + G-meter on every completing run
  G-reachability   : CQ(864 ref) >= 2x S_drain(measured)
  G-BC             : {pl1.2, bs0.10, ps0.06, gapr} vs S1b -- |dCQ| and |dQ_gap| <= 1% of
                     CATCHMENT rain (3.42 m3; total-rain normalization is confounded by pad area)
  G-regime         : CQ strictly increasing on {8.64, 86.4, 864, 8640}, range >= 5 pp of catchment rain
  sb3              : NEGATIVE CONTROL -- expect CQ <= 0.1x S_drain (outlet amputated)

Run host-side: python a2_report.py [--root .../summaries]
"""
import argparse
import os

import numpy as np

import spike_a0_analyze as sa

CATCH_RAIN = 0.5 * (3.0 * 3.8) * 0.6          # rate * catchment area * storm [m3] = 3.42

RUNS = {
    "base":   "trench_clay_base_pad_ps0.1_sd0.6_g48x24x16.npz",
    "ks8.64": "trench_clay_feat_w0.3_sb1_ks8.64_pad_ps0.1_sd0.6_g48x24x16.npz",
    "ks86.4": "trench_clay_feat_w0.3_sb1_ks86.4_pad_ps0.1_sd0.6_g48x24x16.npz",
    "ks864":  "trench_clay_feat_w0.3_sb1_pad_ps0.1_sd0.6_g48x24x16.npz",
    "ks8640": "trench_clay_feat_w0.3_sb1_ks8640_pad_ps0.1_sd0.6_g48x24x16.npz",
    "pl1.2":  "trench_clay_feat_w0.3_sb1_pad_pl1.2_ps0.1_sd0.6_g48x27x16.npz",
    "bs0.10": "trench_clay_feat_w0.3_sb1_pad_bs0.1_ps0.1_sd0.6_g48x24x16.npz",
    "ps0.06": "trench_clay_feat_w0.3_sb1_pad_ps0.06_sd0.6_g48x24x16.npz",
    "gapr":   "trench_clay_feat_w0.3_sb1_pad_ps0.1_gapr_sd0.6_g48x24x16.npz",
    "sb3":    "trench_clay_feat_w0.3_sb3_pad_ps0.1_sd0.6_g48x24x16.npz",
    "sd0.3":  "trench_clay_feat_w0.3_sb1_pad_ps0.1_g48x24x16.npz",
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="/root/parflow-runs/trench_v1/summaries")
    a = ap.parse_args()
    S = {}
    for k, fn in RUNS.items():
        p = os.path.join(a.root, fn)
        if os.path.exists(p):
            S[k] = sa.analyze_spike(p)
        else:
            print(f"[pending] {k}: {fn}")

    print(f"\n{'run':>7s} {'frames':>6s} {'stall':>5s} {'CQ_pf[m3]':>10s} {'CQ/Sdrain':>9s} "
          f"{'Q_gap':>7s} {'booksV2 end/drift %':>20s} {'meter':>6s} {'lane%':>7s}")
    for k, s in S.items():
        gb2, ge2, gd2 = s["gate_books_v2"]
        cq = s.get("cq", float("nan"))
        sd = s.get("s_drain", float("nan"))
        gm = s.get("gate_meter", (None,))[0]
        print(f"{k:>7s} {s['n_frames']:>6d} {str(s['stalled']):>5s} {cq:>10.4f} "
              f"{(cq/sd if sd == sd and sd > 0 else float('nan')):>9.2f} {s['q_gap']:>7.3f} "
              f"{('PASS' if gb2 else 'FAIL') + f' {100*ge2:.2f}/{100*gd2:.3f}':>20s} "
              f"{str(gm):>6s} {100*s['gate_lane'][1]:>+7.2f}")

    # ---- G-regime: the full ladder ----
    ladder = [k for k in ("ks8.64", "ks86.4", "ks864", "ks8640") if k in S]
    if len(ladder) == 4:
        cqs = [S[k]["cq"] for k in ladder]
        mono = all(cqs[i] < cqs[i + 1] for i in range(3))
        rng_pp = (max(cqs) - min(cqs)) / CATCH_RAIN * 100.0
        print(f"\nG-regime: CQ ladder {['%.3f' % c for c in cqs]}  strictly-increasing={mono}  "
              f"range={rng_pp:.1f} pp of catchment rain  -> "
              f"{'PASS' if (mono and rng_pp >= 5.0) else 'FAIL'}")

    # ---- G-reachability at the 864 reference ----
    if "ks864" in S:
        r = S["ks864"]["cq"] / S["ks864"]["s_drain"]
        print(f"G-reachability (864 ref): CQ/S_drain = {r:.2f}  -> {'PASS' if r >= 2 else 'FAIL'}")

    # ---- G-BC family vs the S1b reference ----
    if "ks864" in S:
        ref = S["ks864"]
        print("\nG-BC vs ks864 reference (tolerance 1% of catchment rain = "
              f"{0.01 * CATCH_RAIN:.4f} m3):")
        worst = 0.0
        for k in ("pl1.2", "bs0.10", "ps0.06", "gapr"):
            if k not in S:
                continue
            dcq = S[k]["cq"] - ref["cq"]
            dgap = S[k]["q_gap"] - ref["q_gap"]
            ok = abs(dcq) <= 0.01 * CATCH_RAIN and abs(dgap) <= 0.01 * CATCH_RAIN
            worst = max(worst, abs(dcq) / CATCH_RAIN, abs(dgap) / CATCH_RAIN)
            print(f"  {k:>7s}: dCQ={dcq:+.4f} m3 ({100*dcq/CATCH_RAIN:+.2f} pp)  "
                  f"dQ_gap={dgap:+.4f} ({100*dgap/CATCH_RAIN:+.2f} pp)  -> {'PASS' if ok else 'FAIL'}")
        print(f"  worst spread: {100*worst:.2f} pp")

    # ---- sb3 negative control (registered expectation: outlet amputated) ----
    if "sb3" in S and "ks864" in S:
        r3 = S["sb3"]["cq"] / S["sb3"]["s_drain"]
        print(f"\nsb3 NEGATIVE CONTROL: CQ/S_drain = {r3:.2f} (expect <= 0.1x; outlet amputated)  "
              f"-> {'AS REGISTERED' if r3 <= 0.1 else 'UNEXPECTED (investigate)'}")
        print(f"  frac(sb3)={S['sb3']['frac']:.4f} vs frac(ks864)={S['ks864']['frac']:.4f} "
              f"vs base={S['base']['frac'] if 'base' in S else float('nan'):.4f}")


if __name__ == "__main__":
    main()
