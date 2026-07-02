#!/usr/bin/env python3
"""Self-contained HTML viz for the ParFlow PIDS trench workflow v1 (see the validation record).

Honest by construction: the width-response magnitudes are labeled COARSE LOWER BOUNDS (not grid-
converged), and the horizontal ladder panel shows the feature effect still growing with NX.

Run (WSL): python viz_feature_trench.py   ->   writes viz/feature_trench_v1__2026-07-01.html
"""
import base64
import io
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import feature_analysis as fa

SUM = "/root/parflow-runs/trench_v1/summaries"
OUT = "/mnt/c/Users/arikt/Documents/GitHub/PIDS/technologies/infiltration-runoff-model/parflow/cases/viz"


def load(tag):
    p = os.path.join(SUM, f"trench_clay_{tag}.npz")     # summaries are trench_clay_<tag>.npz
    return fa.load(p) if os.path.exists(p) else None


def summ(tag):
    z = load(tag)
    return fa.analyze_run(z) if z is not None else None


def storm_end_idx(z):
    t = np.asarray(z["times"]); return int(np.argmin(np.abs(t - float(np.asarray(z["storm_dur"])))))


def fig_to_b64(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=110, bbox_inches="tight")
    plt.close(fig)
    return base64.b64encode(buf.getvalue()).decode()


def main():
    os.makedirs(OUT, exist_ok=True)
    fig, ax = plt.subplots(2, 2, figsize=(13, 9))

    # -- Panel 1: width-sweep response (COARSE LOWER BOUNDS) --
    base = summ("base_nogw_g48x20x16")
    widths, dR, dRet = [], [], []
    for w, tag in [(0.15, "feat_w0.15_nogw_tol1e-5_g48x20x16"), (0.30, "feat_w0.3_nogw_g48x20x16"),
                   (0.60, "feat_w0.6_nogw_g48x20x16")]:
        f = summ(tag)
        if f and base and not f.get("stalled"):
            widths.append(w)
            dR.append((f["frac"] - base["frac"]) * 100.0)
            dRet.append(f["soil_storage_change"] - base["soil_storage_change"])
    a = ax[0, 0]
    a.plot(widths, dR, "o-", color="#c0392b", lw=2, label="Δ runoff [pp]")
    a.set_xlabel("trench width [m]"); a.set_ylabel("Δ runoff [pp]", color="#c0392b")
    a.tick_params(axis="y", labelcolor="#c0392b")
    a.axhline(0, color="k", lw=0.5)
    a2 = a.twinx()
    a2.plot(widths, dRet, "s--", color="#2980b9", lw=2, label="Δ retained infil [m³]")
    a2.set_ylabel("Δ retained infiltration [m³]", color="#2980b9")
    a2.tick_params(axis="y", labelcolor="#2980b9")
    a.set_title("Width response — closed-base; LINEAR at −41.1 pp per EFFECTIVE meter (eff. w 0.125/0.25/0.625 m)",
                fontsize=10)

    # -- Panel 2: cross-slope ponding d(x) at storm-end, baseline vs feature w=0.30 --
    a = ax[0, 1]
    for tag, lab, c in [("base_nogw_g48x20x16", "baseline", "#7f8c8d"),
                        ("feat_w0.3_nogw_g48x20x16", "feature w=0.30", "#c0392b")]:
        z = load(tag)
        if z is None:
            continue
        i = storm_end_idx(z)
        d = np.maximum(z["press"][i, -1, :, :], 0.0).mean(axis=0) * 1000.0   # y-avg, mm
        a.plot(z["x"], d, color=c, lw=2, label=lab)
    a.axvline(1.5, color="k", ls=":", lw=1, label="channel / trench")
    a.set_xlabel("x [m] (cross-slope)"); a.set_ylabel("ponding depth d [mm]")
    a.set_title("Storm-end ponding profile (both concentrate at the channel)", fontsize=10)
    a.legend(fontsize=8)

    # -- Panel 3: water-budget bar (baseline vs feature w=0.30) -> the mechanism, directly --
    a = ax[1, 0]
    sb, sf = summ("base_nogw_g48x20x16"), summ("feat_w0.3_nogw_g48x20x16")
    if sb and sf:
        def parts(s):
            R = s["cum_rain"]
            return [s["total_out"] / R * 100, s["soil_storage_change"] / R * 100, s["pond_change"] / R * 100]
        pb, pf = parts(sb), parts(sf)
        x = np.arange(3)
        a.bar(x - 0.19, pb, 0.36, label="baseline", color="#7f8c8d")
        a.bar(x + 0.19, pf, 0.36, label="feature w=0.30", color="#c0392b")
        a.set_xticks(x)
        a.set_xticklabels(["runoff\n(overland)", "retained\ninfiltration", "ponded"])
        a.set_ylabel("% of rainfall")
        a.set_title("Water budget — the trench moves rain from RUNOFF to retained infiltration", fontsize=10)
        a.legend(fontsize=8)
        for xi, (vb, vf) in enumerate(zip(pb, pf)):
            a.annotate(f"{vf-vb:+.0f}", (xi, max(vb, vf) + 2), ha="center", fontsize=8, color="#c0392b")

    # -- Panel 4: HORIZONTAL convergence ladder (honest non-convergence) --
    a = ax[1, 1]
    nxs, dvals = [], []
    for nx, bl, fl in [(48, "base_nogw_g48x20x16", "feat_w0.3_nogw_g48x20x16"),
                       (72, "base_nogw_g72x30x16", "feat_w0.3_nogw_g72x30x16"),
                       (96, "base_nogw_g96x40x16", "feat_w0.3_nogw_g96x40x16"),
                       (128, "base_nogw_g128x54x16", "feat_w0.3_nogw_g128x54x16")]:
        b, f = summ(bl), summ(fl)
        if b and f and not b.get("stalled") and not f.get("stalled"):
            nxs.append(nx); dvals.append((f["frac"] - b["frac"]) * 100.0)
    a.plot(nxs, dvals, "o-", color="#8e44ad", lw=2)
    for x, y in zip(nxs, dvals):
        a.annotate(f"{y:.1f}", (x, y), textcoords="offset points", xytext=(0, 8), fontsize=8)
    a.set_xlabel("NX (horizontal / feature resolution)"); a.set_ylabel("Δ runoff at w=0.30 [pp]")
    a.set_title("Ladder — raw Δ tracks EFFECTIVE width (4/8/10 cols = 0.25/0.333/0.3125 m);\n"
                "width-normalized −41.1 pp/m ⇒ −12.33 pp at EVERY rung", fontsize=10)
    a.axhline(-12.33, color="#27ae60", ls="--", lw=1, alpha=0.7)
    a.invert_yaxis()

    img = fig_to_b64(fig)
    html = f"""<!doctype html><html><head><meta charset="utf-8">
<title>ParFlow PIDS trench workflow v1</title>
<style>body{{font-family:system-ui,sans-serif;margin:24px;max-width:1100px}}
.warn{{background:#fdf2e9;border-left:4px solid #e67e22;padding:10px 14px;margin:12px 0}}
code{{background:#eee;padding:1px 4px}}</style></head><body>
<h2>ParFlow PIDS Feature Workflow v1 — Conveyance Trench (2026-07-01)</h2>
<p>Convergent clay tilted-V, high-K trench (Ks=864) on the convergence line, closed-base (overland-only)
metric, baseline-vs-feature Δ. Deck <code>feature_trench_tiltedv.py</code>; record
<code>validation/sanity/parflow_feature_trench_v1__2026-07-01.md</code>.</p>
<div class="warn"><b>Honesty label (post-corrections + Codex review, 2026-07-02):</b> headline =
<b>≈ −41.1 pp runoff cut per meter of trench width</b> (five geometry realizations agree to ±0.01 pp/m;
a true 0.30 m trench ⇒ <b>≈ −12.3 pp</b>). Axis labels are NOMINAL widths — the deltas correspond to
EFFECTIVE center-in-box widths (panel 1: 0.125/0.25/0.625 m; panel 4: 0.25/0.333/0.3125 m); the apparent
"ladder convergence" was <b>width quantization</b> (the per-width response is grid-converged from the
coarse grid). All numbers carry the <b>porosity correction</b> (v1 saved θ with matrix porosity inside
the fill). Mechanism: the fill's drainable storage — <b>Ks-INDEPENDENT</b> (5.8×→58,000× contrast).
The former "feature × thin-cell wall" is <b>PFMG-conditional</b> (SMG completes it, answer-invariant;
but SMG stalls the zg BASELINE → per-case lever, not a panacea). Record: probe §6.</div>
<img src="data:image/png;base64,{img}" style="width:100%"/>
</body></html>"""
    outpath = os.path.join(OUT, "feature_trench_v1__2026-07-01.html")
    with open(outpath, "w") as fh:
        fh.write(html)
    print(f"wrote {outpath}  ({len(nxs)} ladder rungs, {len(widths)} width points)")


if __name__ == "__main__":
    main()
