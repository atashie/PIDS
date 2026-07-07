#!/usr/bin/env python3
"""FO-spike visual review HTML: per-run water-component time series + play/scrub animations
(top-down ponding/routing; vertical cross-slope slices at mid-hillslope y=1.9 m and at the TOE
row y=3.9 m). Same page format as make_bprime_viz.py (helpers imported from there); geometry and
budget lines follow the FO construction (no pad -- the trench daylights naturally at its toe;
delivery = solver-native vely at the last interior face, record fo_shallow_trench_spike).

    (WSL)  python make_fo_viz.py [--root /root/parflow-runs/trench_v1/summaries]
"""
import argparse
import base64
import io
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import feature_analysis as fa
import make_bprime_viz as mbv

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   "..", "..", "validation", "sanity", "viz", "fo_viz__2026-07-07.html")

RUNS = [
    ("fo1 — shallow trench, 2% hillslope (THE result)",
     "trench_clay_feat_w0.3_td0.3_fo_sd0.6_g48x20x16.npz",
     "The headline: a 0.3 m-deep trench on an ordinary 2% slope delivers 0.515 m³ through its "
     "toe = 4.5× its storage. Watch the orange vessel line fill by t≈0.045 d and the red "
     "delivered-at-toe line keep climbing — and in the top-down view, the ponding stripe over "
     "the trench near the toe (bottom): that is the delivered water RESURFACING (natural "
     "daylighting) and rejoining overland flow. No engineered outlet exists in this run."),
    ("fo4 — identical twin with the boundary CLOSED",
     "trench_clay_feat_w0.3_td0.3_foc_sd0.6_g48x20x16.npz",
     "The proof that no boundary trickery is involved: this run closes the downhill subsurface "
     "face entirely — and every number and every frame is identical to fo1. The toe daylighting "
     "carries the whole delivery either way."),
    ("fo2 — dead-flat valley axis (no working outlet)",
     "trench_clay_feat_w0.3_td0.3_fo_sy0_g48x20x16.npz",
     "The valley grade is zero, so surface water cannot leave over the edge, and the 'free-flow' "
     "boundary turned out to be inert in ParFlow — this configuration has NO exit at all. "
     "Everything stores and ponds (watch the blue pond line only rise); axial delivery ≈ 0. "
     "This does NOT test the ungraded-pipe idea — there was no open end — it PROVES the "
     "boundary's inertness (registered finding)."),
    ("fo3 — baseline (no trench), 2% hillslope",
     "trench_clay_base_fo_sd0.6_g48x20x16.npz",
     "Reference behavior without the feature: the V concentrates flow to the channel line and "
     "everything exits overland at the downhill edge; the clay column saturates by storm end."),
    ("fo5 — low-permeability fill (Ks 86.4, 10× less)",
     "trench_clay_feat_w0.3_ks86.4_td0.3_fo_sd0.6_g48x20x16.npz",
     "The regime rung: a 10× less conductive fill delivers 8× less through the toe (0.062 vs "
     "0.515 m³) — delivery scales with the fill's conductivity, the conveyance-limited "
     "signature, reproduced on the natural-daylight construction. (This leg needed the standard "
     "solver remedy, SUBSTEPS 20.)"),
]

J_MID, J_TOE = 9, 19          # slice rows: y-centers 1.9 m (mid-hillslope) and 3.9 m (toe row)


def _topdown_frames_fo(z, idx, raining):
    """Plan view: ponding depth [mm]; hilltop at the image top, the toe (daylight end) at the
    bottom; red = trench footprint, green = the delivery meter face (last interior y-face)."""
    dx, dy = fa._f(z, "dx"), fa._f(z, "dy")
    d_top = np.maximum(np.asarray(z["press"], float)[:, -1, :, :], 0.0) * 1000.0
    vmax = max(float(np.percentile(d_top[d_top > 0], 98)) if (d_top > 0).any() else 1.0, 1.0)
    cmap = matplotlib.colormaps["Blues"]
    fb = np.asarray(z["feat_box"], float)
    feat = bool(np.asarray(z["feature_on"]))

    def overlay(d, size):
        w, h = size
        py = 3.8 / dy * mbv.SCALE                      # meter face between rows 18 and 19
        d.line([(0, py), (w, py)], fill=(0, 150, 0), width=2)
        if feat:
            for xx in (fb[0], fb[1]):
                d.line([(xx / dx * mbv.SCALE, fb[2] / dy * mbv.SCALE),
                        (xx / dx * mbv.SCALE, fb[3] / dy * mbv.SCALE)], fill=(220, 30, 30), width=2)

    frames = []
    for i in idx:
        rgb = (cmap(np.clip(d_top[i] / vmax, 0, 1))[:, :, :3] * 255).astype(np.uint8)
        lab = f"t={float(z['times'][i]):.3f} d" + ("  RAIN" if raining[i] else "")
        frames.append(mbv._b64png(mbv._frame_img(rgb, mbv.SCALE, overlay, lab)))
    return frames, vmax


def _timeseries_png_fo(z, label):
    """Budget lines: rain, soil gain, pond, vessel storage, delivered-at-toe (vely), overland edge."""
    t = np.asarray(z["times"], float)
    dx, dy, dz = (fa._f(z, k) for k in ("dx", "dy", "dz"))
    dzs = np.asarray(z["dz_scale"], float)
    nx, ny = np.asarray(z["x"]).size, np.asarray(z["y"]).size
    sy = fa._f(z, "slope_y")
    sched = mbv._sched(z)
    rain = fa.cum_rain_series(t, nx * dx * ny * dy, fa._f(z, "rate"), fa._f(z, "storm_dur"),
                              sched if len(sched) > 1 else None)
    th = fa.corrected_theta(z)
    W = (th.sum(axis=(2, 3)) * dzs[None, :]).sum(axis=1) * (dx * dy * dz)
    pond = np.maximum(np.asarray(z["press"], float)[:, -1, :, :], 0.0).sum(axis=(1, 2)) * (dx * dy)

    fig, ax = plt.subplots(figsize=(7.2, 3.4), dpi=100)
    for t0, t1, r in sched:
        if r > 0:
            ax.axvspan(t0, t1, color="#cfe4f7", alpha=0.6, lw=0)
    ax.plot(t, rain, "k--", lw=1.4, label="rain fallen")
    ax.plot(t, W - W[0], color="#2c8a2c", lw=1.6, label="soil water gained")
    ax.plot(t, pond, color="#1f77b4", lw=1.4, label="surface pond")
    if sy > 0:
        edge = fa.overland_edge_flux(t, z["press"], sy, fa._f(z, "n_man"), dx)
        ax.plot(t, edge, color="#9467bd", lw=1.6, label="left the site overland (cum)")
    if bool(np.asarray(z["feature_on"])):
        mask, lv = None, None
        fb = np.asarray(z["feat_box"], float)
        x, y, zc = (np.asarray(z[k], float) for k in ("x", "y", "z"))
        mask = np.zeros((zc.size, y.size, x.size), bool)
        ix = np.flatnonzero((x >= fb[0] - 1e-12) & (x <= fb[1] + 1e-12))
        iy = np.flatnonzero((y >= fb[2] - 1e-12) & (y <= fb[3] + 1e-12))
        iz = np.flatnonzero((zc >= fb[4] - 1e-12) & (zc <= fb[5] + 1e-12))
        mask[np.ix_(iz, iy, ix)] = True
        lv = dx * dy * dz * dzs
        V, _ = fa.vessel_drainable_storage(z["theta"], mask, lv)
        ax.plot(t, V, color="#ff7f0e", lw=1.8, label="trench vessel storage")
        if str(np.asarray(z["vely_mode"])) in ("faces", "cells"):
            tr = np.asarray(z["trench_cols"], int)
            vp = np.asarray(z["vely_plane"], float)[:, :, tr]
            cq = fa.plane_flux_from_vely(t, vp, dx, dz, dzs)
            ax.plot(t, cq, color="#d62728", lw=1.8, label="delivered at the toe (cum)")
    ax.set_xlabel("time [days]  (shaded = raining)")
    ax.set_ylabel("volume [m³]")
    ax.set_title(label, fontsize=10)
    ax.legend(fontsize=7, ncol=2, loc="upper left")
    ax.grid(alpha=0.25)
    fig.tight_layout()
    buf = io.BytesIO()
    fig.savefig(buf, format="png")
    plt.close(fig)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="/root/parflow-runs/trench_v1/summaries")
    a = ap.parse_args()
    blocks = []
    for k, (label, fn, caption) in enumerate(RUNS):
        p = os.path.join(a.root, fn)
        if not os.path.exists(p):
            print(f"[skip] {label}: {fn} missing")
            continue
        z = fa.load(p)
        t = np.asarray(z["times"], float)
        idx = np.arange(0, t.size, mbv.FRAME_STEP)
        sched = mbv._sched(z)
        raining = np.zeros(t.size, bool)
        for t0, t1, r in sched:
            if r > 0:
                raining |= (t >= t0 - 1e-9) & (t <= t1 + 1e-9)
        por = mbv._porosity_field(z)
        ts_png = _timeseries_png_fo(z, label)
        top, vmax = _topdown_frames_fo(z, idx, raining)
        mid = mbv._slice_frames(z, idx, raining, J_MID, por)
        toe = mbv._slice_frames(z, idx, raining, J_TOE, por)
        times_js = ",".join(f"{float(t[i]):.4f}" for i in idx)
        print(f"[ok] {label}: {len(idx)} frames, pond scale 0..{vmax:.0f} mm")
        blocks.append(f"""
<section class="run">
<h2>{k + 1}. {label}</h2>
<p class="cap">{caption}</p>
<img class="ts" src="{ts_png}">
<div class="anim">
  <div class="views">
    <figure><img id="im{k}t" src="{top[0]}"><figcaption>top-down: ponding depth (white→dark blue
      = 0→{vmax:.0f} mm; hilltop at TOP, the toe at BOTTOM; red = trench footprint; green = the
      delivery meter face, one row in from the toe)</figcaption></figure>
    <figure><img id="im{k}m" src="{mid[0]}"><figcaption>vertical slice, MID-hillslope (y = 1.9 m)
      — saturation, dark (dry gravel) → yellow (saturated), stretched near saturation; surface at
      top; red = the 0.3 m-deep trench (note it no longer reaches the base)</figcaption></figure>
    <figure><img id="im{k}b" src="{toe[0]}"><figcaption>vertical slice at the TOE row (y = 3.9 m,
      the last row) — where the delivered water resurfaces through the trench top</figcaption></figure>
  </div>
  <div class="ctrl">
    <button id="pl{k}">▶ play</button>
    <input type="range" id="sl{k}" min="0" max="{len(idx) - 1}" value="0" step="1">
    <span id="tl{k}">t=0.000 d</span>
  </div>
</div>
<script>
(function() {{
  const T = [{times_js}];
  const F = {{t: [{",".join(f'"{s}"' for s in top)}],
             m: [{",".join(f'"{s}"' for s in mid)}],
             b: [{",".join(f'"{s}"' for s in toe)}]}};
  const sl = document.getElementById("sl{k}"), pl = document.getElementById("pl{k}");
  const show = i => {{
    for (const v of ["t", "m", "b"]) document.getElementById("im{k}" + v).src = F[v][i];
    document.getElementById("tl{k}").textContent = "t=" + T[i].toFixed(3) + " d";
  }};
  sl.oninput = () => show(+sl.value);
  let tm = null;
  pl.onclick = () => {{
    if (tm) {{ clearInterval(tm); tm = null; pl.textContent = "▶ play"; return; }}
    pl.textContent = "⏸ pause";
    tm = setInterval(() => {{ sl.value = (+sl.value + 1) % F.t.length; show(+sl.value); }}, 140);
  }};
}})();
</script>
</section>""")

    html = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>FO spike — shallow trench + natural toe daylight (2026-07-07)</title>
<style>
body {{ font-family: Georgia, serif; max-width: 1080px; margin: 24px auto; padding: 0 16px;
       color: #1c1c1c; line-height: 1.45; }}
h1 {{ font-size: 1.5em; }} h2 {{ font-size: 1.15em; margin: 8px 0 4px; }}
.cap {{ background: #f6f4ec; border-left: 4px solid #b8a24a; padding: 8px 12px; font-size: 0.95em; }}
.ts {{ width: 100%; max-width: 740px; display: block; margin: 8px 0; border: 1px solid #ddd; }}
.views {{ display: flex; flex-wrap: wrap; gap: 10px; }}
.views figure {{ margin: 0; }}
.views img {{ display: block; border: 1px solid #bbb; max-width: 480px; }}
figcaption {{ font-size: 0.78em; color: #555; max-width: 480px; }}
.ctrl {{ margin: 8px 0 4px; display: flex; align-items: center; gap: 10px; }}
.ctrl input {{ flex: 1; max-width: 500px; }}
section.run {{ border-top: 2px solid #ccc; margin-top: 28px; padding-top: 8px; }}
.how {{ background: #eef3f8; padding: 10px 14px; border-radius: 6px; font-size: 0.95em; }}
</style></head><body>
<h1>FO spike — a 0.3 m trench on an ordinary 2% hillslope, delivering through a natural daylight toe</h1>
<p>Companion to the binding record <code>validation/sanity/fo_shallow_trench_spike__2026-07-07.md</code>
(registration <code>docs/plans/2026-07-07-free-outlet-shallow-trench-spike.md</code>). Regenerate
with <code>parflow/cases/make_fo_viz.py</code>.</p>
<div class="how"><b>How to read.</b> The domain is the plain convergent hillslope (no pad, no
berm): 3 × 4 m at a 2% down-valley grade, the gravel trench 0.3 m wide × 0.3 m deep along the
valley line, ending at the toe. The line chart shows each run's water budget in cubic meters:
rain (dashed black), soil gain (green), surface pond (blue), water leaving overland (purple),
the trench vessel's storage (orange), and the volume delivered through the trench past the
green meter face at the toe (red — ParFlow's own face flux). The three animations share one
slider: plan view (ponding and routing), a mid-hillslope vertical slice, and the TOE-row slice
where the delivered water resurfaces. Clay starts near-saturated, so the soil matrix turns
uniformly yellow quickly — expected, not a rendering issue.</div>
{"".join(blocks)}
<p style="margin-top:24px;color:#666;font-size:0.85em">Generated from
<code>/root/parflow-runs/trench_v1/summaries</code>; solver-stalled and superseded
(pre-meter-fix) npzs excluded.</p>
</body></html>"""

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        f.write(html)
    print(f"-> wrote {os.path.abspath(OUT)}  ({os.path.getsize(OUT) / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
