"""Apply the convergence_ledger to the a-e reach matrix and evaluate the pre-registered gates.
Run: /root/miniforge3/envs/pids-fem/bin/python reach_gates.py   (needs the ro* npzs in SUMM)."""
import glob
import numpy as np
import convergence_ledger as cl

SUMM = "/root/parflow-runs/reach/summaries/"
RO = "ro256"                       # calibrated hillslope-scale runon tag
RUNON_IN = 256.0 / 40.0 * 67.0     # ~429 m^3 estimate (RUNON=40 -> ~67 injected); deltas are runon-independent


def find(pat):
    m = glob.glob(SUMM + pat)
    return m[0] if m else None

CONFIGS = {
    "a_base":       f"trench_clay_base_sy0.05_h10_{RO}_g20x30x16.npz",
    "b_channel":    f"trench_clay_feat_w2_td0.3_sy0.05_h10_{RO}_g20x30x16.npz",
    "c_chan_tun":   f"trench_clay_feat_w2_td0.3_well2_sy0.05_h10_{RO}_g20x30x16.npz",
    "d_basal":      f"trench_clay_base_sy0.05_h10_bas0.25_{RO}_g20x30x16.npz",
    "e_basal_feat": f"trench_clay_feat_w2_td0.3_well2_sy0.05_h10_bas0.25_{RO}_g20x30x16.npz",
}

bal = {}
print(f"{'config':>14} {'runoff':>8} {'subsurf':>8} {'dS_feat':>8} {'dS_deep':>8} {'dS_rest':>8} {'dS_pond':>8} {'bkt_res':>8}")
for name, fn in CONFIGS.items():
    p = find(fn)
    if not p:
        print(f"{name:>14}  MISSING ({fn})"); continue
    z = dict(np.load(p, allow_pickle=True))
    b = cl.h2_balance(z, runon_in=RUNON_IN)
    bal[name] = b
    print(f"{name:>14} {b['runoff_out']:8.2f} {b['subsurf_out']:8.2f} {b['dS_feat']:8.2f} "
          f"{b['dS_deep']:8.2f} {b['dS_rest']:8.2f} {b['dS_pond']:8.2f} {b['bucket_resid']:8.1e}")

if len(bal) == 5:
    a, b, c, d, e = (bal[k] for k in ["a_base", "b_channel", "c_chan_tun", "d_basal", "e_basal_feat"])
    storm_in = a["rain"] + a["runon"]
    print(f"\nstorm input (rain+runon) ~ {storm_in:.1f} m^3")
    print("\n--- D_retained (retained IN GROUND vs baseline a) ---")
    for nm, cfg in [("b", b), ("c", c), ("e", e)]:
        print(f"  {nm}: D_retained = {cl.d_retained(cfg, a):+.2f} m^3  ({100*cl.d_retained(cfg,a)/storm_in:+.1f}% of input)")
    print(f"  d (basal): D_retained = {cl.d_retained(d, a):+.2f} m^3")

    print("\n--- delta-runoff decomposition (baseline a - feature) ---")
    for nm, cfg in [("b", b), ("c", c), ("e", e)]:
        dc = cl.runoff_decomposition(cfg, a)
        share = (dc["d_subsurf"] / dc["dRunoff"] * 100) if dc["dRunoff"] else float("nan")
        print(f"  {nm}: dRunoff={dc['dRunoff']:+.2f}  recharge={dc['d_recharge']:+.2f}  "
              f"featstore={dc['d_featstore']:+.2f}  subsurf(re-routed)={dc['d_subsurf']:+.2f} ({share:.0f}% of dRunoff)")

    print("\n--- pre-registered gates ---")
    # G-nofill: baseline books close (bucket_resid ~0) and no runaway (pond finite)
    print(f"  G-nofill(a): bucket_resid={a['bucket_resid']:.1e} (books), dS_pond={a['dS_pond']:.2f} m^3, "
          f"runoff={a['runoff_out']:.1f} -> {'PASS' if abs(a['bucket_resid'])<1e-3 else 'CHECK'}")
    # G-convey: b cuts runoff >=10% AND d_subsurf <30% of dRunoff
    dcb = cl.runoff_decomposition(b, a); cut = dcb["dRunoff"] / a["runoff_out"] * 100 if a["runoff_out"] else 0
    reroute = abs(dcb["d_subsurf"] / dcb["dRunoff"]) * 100 if dcb["dRunoff"] else 0
    print(f"  G-convey(b): runoff cut {cut:.1f}% (>=10?), re-routed {reroute:.0f}% (<30?) -> "
          f"{'PASS' if cut>=10 and reroute<30 else 'CHECK'}")
    # G-tunnel: D_retained(c)-D_retained(b) >= 5% storm input
    dtun = cl.d_retained(c, a) - cl.d_retained(b, a)
    print(f"  G-tunnel(c-b): +{dtun:.2f} m^3 = {100*dtun/storm_in:.1f}% of input (>=5%?) -> "
          f"{'PASS' if dtun >= 0.05*storm_in else 'CHECK'}")
    # G-basal: d shifts toward subsurf_out vs a
    print(f"  G-basal(d-a): d_subsurf {d['subsurf_out']-a['subsurf_out']:+.2f} m^3, "
          f"runoff {d['runoff_out']-a['runoff_out']:+.2f} -> {'PASS' if d['subsurf_out']>a['subsurf_out'] else 'CHECK'}")
    # G-interaction: e vs c
    print(f"  G-interaction(e-c): D_retained {cl.d_retained(e,a)-cl.d_retained(c,a):+.2f} m^3, "
          f"runoff {e['runoff_out']-c['runoff_out']:+.2f} m^3")
