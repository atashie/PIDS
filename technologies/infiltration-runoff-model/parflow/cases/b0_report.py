#!/usr/bin/env python3
"""B0 storage-dominance classifier — registered evaluation (A0 doc §6 + amendments).

Per case (clay/short-intense, loam/long-gentle): rung-agreement across Ks {0.864, 8.64, 864},
vessel saturation at storm end, benefit-vs-OWN-S_drain (per-run rule), baseline overfill audit.
Pass => the case may run the B2 matrix at mild contrast (Ks 8.64).
"""
import argparse
import os

import numpy as np

import feature_analysis as fa

CASES = {
    "clay/short-intense": {
        "base": "trench_clay_base_nogw_sd0.15_rr1_g48x20x16.npz",
        0.864: "trench_clay_feat_w0.3_ks0.864_nogw_sd0.15_rr1_g48x20x16.npz",
        8.64: "trench_clay_feat_w0.3_ks8.64_nogw_sd0.15_rr1_g48x20x16.npz",
        864.0: "trench_clay_feat_w0.3_nogw_sd0.15_rr1_g48x20x16.npz",
    },
    "loam/long-gentle": {
        "base": "trench_loam_base_nogw_sd1.2_rr0.125_g48x20x16.npz",
        0.864: "trench_loam_feat_w0.3_ks0.864_nogw_sd1.2_rr0.125_g48x20x16.npz",
        8.64: "trench_loam_feat_w0.3_ks8.64_nogw_sd1.2_rr0.125_g48x20x16.npz",
        864.0: "trench_loam_feat_w0.3_nogw_sd1.2_rr0.125_g48x20x16.npz",
    },
}


def _vessel_mask_v1(npz):
    """Vessel mask + per-layer volumes for a v1 flat-box npz (uniform z, full-depth trench)."""
    fb = np.asarray(npz["feat_box"], float)
    x, y, z = (np.asarray(npz[k], float) for k in ("x", "y", "z"))
    mask = np.zeros((z.size, y.size, x.size), bool)
    ix = np.flatnonzero((x >= fb[0] - 1e-12) & (x <= fb[1] + 1e-12))
    iy = np.flatnonzero((y >= fb[2] - 1e-12) & (y <= fb[3] + 1e-12))
    iz = np.flatnonzero((z >= fb[4] - 1e-12) & (z <= fb[5] + 1e-12))
    mask[np.ix_(iz, iy, ix)] = True
    dzs = (np.asarray(npz["dz_scale"], float) if "dz_scale" in npz else np.ones(z.size))
    layer_vol = fa._f(npz, "dx") * fa._f(npz, "dy") * fa._f(npz, "dz") * dzs
    return mask, layer_vol


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="/root/parflow-runs/trench_v1/summaries")
    a = ap.parse_args()
    for case, files in CASES.items():
        print(f"\n=== B0 case: {case} ===")
        S = {}
        missing = False
        for k, fn in files.items():
            p = os.path.join(a.root, fn)
            if not os.path.exists(p):
                print(f"  [pending] {k}: {fn}")
                missing = True
                continue
            S[k] = fa.load(p)
        if missing:
            continue

        base = fa.analyze_run(S["base"])
        i_se = int(np.argmin(np.abs(np.asarray(S["base"]["times"], float)
                                    - fa._f(S["base"], "storm_dur"))))
        theta_b = fa.corrected_theta(S["base"])[i_se]
        base_mean_s = float(theta_b.mean() / fa._f(S["base"], "porosity"))
        d_end = np.maximum(np.asarray(S["base"]["press"], float)[i_se, -1, :, :], 0.0)
        pond_frac = float((d_end > 1e-4).mean())
        boxlim, aud = fa.gate_box_limited(base_mean_s, pond_frac)
        print(f"  baseline: frac={base['frac']:.4f} stalled={base['stalled']}  "
              f"overfill audit: mean_S={base_mean_s:.3f} pond_area={pond_frac:.2f} "
              f"-> {'BOX-LIMITED (excluded)' if boxlim else 'ok'}")

        fracs, rows = {}, {}
        for ks in (0.864, 8.64, 864.0):
            s = fa.analyze_run(S[ks])
            mask, lv = _vessel_mask_v1(S[ks])
            _, s_drain = fa.vessel_drainable_storage(fa.corrected_theta(S[ks]), mask, lv)
            th = fa.corrected_theta(S[ks])
            i_se_k = int(np.argmin(np.abs(np.asarray(S[ks]["times"], float)
                                          - fa._f(S[ks], "storm_dur"))))
            mean_s = fa.vessel_mean_saturation(th[i_se_k], mask, fa._f(S[ks], "feat_porosity"))
            dvol = (base["frac"] - s["frac"]) * s["cum_rain"]
            fracs[ks] = s["frac"]
            rows[ks] = dict(s=s, s_drain=s_drain, mean_s=mean_s, dvol=dvol)
            print(f"  ks={ks:7g}: frac={s['frac']:.4f} (d={100*(s['frac']-base['frac']):+.2f} pp) "
                  f"stalled={s['stalled']}  S_drain={s_drain:.4f}  dvol={dvol:.4f}  "
                  f"vessel_S(storm end)={mean_s:.3f}")

        mild = rows[8.64]
        cls = fa.gate_classifier(fracs, mild["mean_s"], mild["dvol"], mild["s_drain"])
        print(f"  CLASSIFIER: rung spread={cls['rung_spread_pp']:.2f} pp  "
              f"saturated={cls['saturated']}  benefit err={100*cls['benefit_err_frac']:.1f}%  "
              f"-> {'STORAGE-REGIME (B2 licensed at mild contrast)' if cls['passed'] and not boxlim else 'NOT LICENSED'}"
              f"{' [BOX-LIMITED]' if boxlim else ''}")


if __name__ == "__main__":
    main()
