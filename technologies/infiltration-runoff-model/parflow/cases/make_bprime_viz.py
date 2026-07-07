#!/usr/bin/env python3
"""B0'/B1' visual review HTML (Arik request 2026-07-07): per-run water-component time series +
scrollable/playable cross-section animations (top-down pond routing; vertical x-z slices at
mid-hillslope and at the bottom of the hillslope, both perpendicular to the downslope direction).

Pure viz glue over the TESTED feature_analysis functions -- no gate math lives here. The HTML is
self-contained (base64 PNG frames + a tiny JS scrubber) and lands in validation/sanity/viz/
(gitignored, like the other Tier-3 review pages); regenerate with:

    (WSL)  python make_bprime_viz.py [--root /root/parflow-runs/trench_v1/summaries]
"""
import argparse
import base64
import io
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageDraw

import feature_analysis as fa
import spike_a0_analyze as sa

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   "..", "..", "validation", "sanity", "viz", "bprime_viz__2026-07-07.html")

# (label, npz filename, plain-language caption: what to look for)
RUNS = [
    ("clay baseline (reference storm)", "trench_clay_base_pad_ps0.1_sd0.6_g48x24x16.npz",
     "No trench. Rain converges along the V's channel line (center), the diversion strip routes "
     "the stream sideways to the spillway gap (left edge), and everything exits over the pad's "
     "left lane. The soil column saturates completely by storm end (finding D1) — watch the "
     "slices turn uniformly wet — yet the surface exit keeps working."),
    ("clay + open-outlet trench (Ks 864)", "trench_clay_feat_w0.3_sb1_pad_ps0.1_sd0.6_g48x24x16.npz",
     "The validated conveyance reference (delivered 1.65 m³ = 7.2× its storage). Watch the "
     "saturated trench column (red outline) in both slices, the halved spillway stream, and the "
     "delivery plume daylighting on the pad (bottom of the top-down view, center)."),
    ("clay + outlet-BLOCKED trench (Ks 864)", "trench_clay_feat_w0.3_sb3_pad_ps0.1_sd0.6_g48x24x16.npz",
     "The storage leg: same trench but ending under the berm (no daylight). It fills ONCE — "
     "arrest 0.223 m³ ≈ its air volume 0.210 m³ (identity 6.5%) — and no pad plume appears."),
    ("loam baseline (reference storm)", "trench_loam_base_pad_ps0.1_sd0.6_g48x24x16.npz",
     "Loam absorbs much more of the early storm (watch the wetting front descend in the slices "
     "before the surface stream forms). Its spillway total (3.19 m³) is below clay's (3.71)."),
    ("loam + outlet-BLOCKED trench (Ks 864)", "trench_loam_feat_w0.3_sb3_pad_ps0.1_sd0.6_g48x24x16.npz",
     "Finding R1: the trench gains its full air volume (0.21 m³) but arrests only 0.16 m³ of "
     "surface water — watch the slice: the wet loam matrix feeds the vessel SIDEWAYS, so part "
     "of its fill never was surface runoff. The storage rule over-credits by ~25% here."),
    ("loam + open-outlet trench (Ks 864)", "trench_loam_feat_w0.3_sb1_pad_ps0.1_sd0.6_g48x24x16.npz",
     "Soil competition (B1'-ii): the thirstier loam catchment leaves less for the trench — "
     "delivery 1.46 m³ vs clay's 1.65."),
    ("rain-capped storm (0.06 d, open trench)", "trench_clay_feat_w0.3_sb1_pad_ps0.1_sd0.06_g48x24x16.npz",
     "A storm shorter than the trench's fill time (B1'-i): the vessel never fills, delivery is "
     "essentially zero (0.018 m³). The animation is short and quiet — that IS the result."),
    ("cloudburst 2.0 m/d × 0.075 d (open trench)", "trench_clay_feat_w0.3_sb1_pad_ps0.1_sd0.075_rr2_g48x24x16.npz",
     "The intensity boundary (B1'-iii): the vessel is full within 20 minutes and delivers at its "
     "fixed plateau rate, but the burst outruns it — the spillway stream stays large (arrest "
     "24% vs the normal 50%). Watch how deep the surface sheet gets (this run's color scale "
     "reaches much deeper ponding than the others)."),
    ("long storm 1.2 d (open trench)", "trench_clay_feat_w0.3_sb1_pad_ps0.1_sd1.2_g48x24x16.npz",
     "Delivery persistence (B1'-iv): fill at t≈0.09 d, then a steady plateau for over a day — "
     "the delivered total (3.46 m³) tracks plateau-rate × time to 2%."),
    ("long storm 1.2 d (BLOCKED trench)", "trench_clay_feat_w0.3_sb3_pad_ps0.1_sd1.2_g48x24x16.npz",
     "The blocked twin on the long storm: it fills once, then slowly pushes water out through "
     "its clay walls (the +13.5% soakaway excess) — the vessel storage curve stays flat while "
     "the arrest keeps creeping."),
    ("two storms, open trench (0.3 + gap 0.2 + 0.3)", "trench_clay_feat_w0.3_sb1_pad_ps0.1_2storm_g48x24x16.npz",
     "Finding R2, the headline: watch the vessel storage curve — it NEVER drains during the gap "
     "(the saturated soil keeps re-feeding the conduit) and delivery never stops. Storm 2 "
     "delivers 22% MORE than storm 1 (0.911 vs 0.745 m³): its supply starts instantly on wet "
     "ground while storm 1 paid the fill/onset delay."),
    ("two storms, BLOCKED trench", "trench_clay_feat_w0.3_sb3_pad_ps0.1_2storm_g48x24x16.npz",
     "The one-shot control: the blocked vessel regains only 1.7% of its capacity for storm 2 — "
     "a bucket that fills once. Compare its flat storage curve through the gap with the open "
     "twin's flat-but-DELIVERING curve above."),
]

SCALE = 10                     # nearest-neighbor upscale of the raw grids
FRAME_STEP = 2                 # every 2nd saved frame
J_MID, J_BOT = 9, 18           # slice rows: y-centers 1.9 m (mid) and 3.7 m (hillslope bottom)


def _b64png(img):
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def _sched(z):
    if "rain_schedule" in z and np.asarray(z["rain_schedule"]).size:
        return np.asarray(z["rain_schedule"], float)
    return np.array([[0.0, fa._f(z, "storm_dur"), fa._f(z, "rate")]])


def _porosity_field(z):
    por = np.full((np.asarray(z["z"]).size, np.asarray(z["y"]).size, np.asarray(z["x"]).size),
                  fa._f(z, "porosity"))
    if bool(np.asarray(z["feature_on"])):
        fb = np.asarray(z["feat_box"], float)
        x, y, zc = (np.asarray(z[k], float) for k in ("x", "y", "z"))
        ix = np.flatnonzero((x >= fb[0] - 1e-12) & (x <= fb[1] + 1e-12))
        iy = np.flatnonzero((y >= fb[2] - 1e-12) & (y <= fb[3] + 1e-12))
        iz = np.flatnonzero((zc >= fb[4] - 1e-12) & (zc <= fb[5] + 1e-12))
        por[np.ix_(iz, iy, ix)] = fa._f(z, "feat_porosity")
    return por


def _frame_img(rgb, scale, draw_fn, label):
    img = Image.fromarray(rgb, "RGB").resize((rgb.shape[1] * scale, rgb.shape[0] * scale),
                                             Image.NEAREST)
    d = ImageDraw.Draw(img)
    draw_fn(d, img.size)
    d.rectangle([2, 2, 96, 16], fill=(255, 255, 255))
    d.text((5, 4), label, fill=(0, 0, 0))
    return img


def _topdown_frames(z, idx, raining):
    """Plan view: surface ponding depth [mm], hillslope top at the image top, pad at the bottom."""
    dx, dy = fa._f(z, "dx"), fa._f(z, "dy")
    d_top = np.maximum(np.asarray(z["press"], float)[:, -1, :, :], 0.0) * 1000.0   # mm
    vmax = max(float(np.percentile(d_top[d_top > 0], 98)) if (d_top > 0).any() else 1.0, 1.0)
    cmap = matplotlib.colormaps["Blues"]
    fb = np.asarray(z["feat_box"], float)
    feat = bool(np.asarray(z["feature_on"]))
    gapr = str(np.asarray(z["gap_side"])) == "right"

    def overlay(d, size):
        w, h = size
        for yy in (3.8, 4.0, 4.2):                       # strip boundaries: diversion/berm/pad
            py = yy / dy * SCALE
            d.line([(0, py), (w, py)], fill=(120, 120, 120), width=1)
        gx = (2.5 / dx * SCALE) if gapr else (0.5 / dx * SCALE)   # spillway-gap lane edge
        d.line([(gx, 3.8 / dy * SCALE), (gx, h)], fill=(0, 150, 0), width=2)
        if feat:                                          # trench outline
            for xx in (fb[0], fb[1]):
                d.line([(xx / dx * SCALE, fb[2] / dy * SCALE),
                        (xx / dx * SCALE, fb[3] / dy * SCALE)], fill=(220, 30, 30), width=2)

    frames = []
    for i in idx:
        rgb = (cmap(np.clip(d_top[i] / vmax, 0, 1))[:, :, :3] * 255).astype(np.uint8)
        lab = f"t={float(z['times'][i]):.3f} d" + ("  RAIN" if raining[i] else "")
        frames.append(_b64png(_frame_img(rgb, SCALE, overlay, lab)))
    return frames, vmax


def _slice_frames(z, idx, raining, j, por):
    """Vertical x-z slice at row j (perpendicular to the downslope direction), surface at top."""
    dx = fa._f(z, "dx")
    sat = np.asarray(z["theta"], float)[:, :, j, :] / por[None, :, j, :]
    cmap = matplotlib.colormaps["viridis"]
    fb = np.asarray(z["feat_box"], float)
    y_j = float(np.asarray(z["y"])[j])
    feat = bool(np.asarray(z["feature_on"])) and fb[2] - 1e-9 <= y_j <= fb[3] + 1e-9

    def overlay(d, size):
        if feat:
            for xx in (fb[0], fb[1]):
                d.line([(xx / dx * SCALE, 0), (xx / dx * SCALE, size[1])],
                       fill=(220, 30, 30), width=2)

    frames = []
    for i in idx:
        # z flipped: surface at top; squared to stretch contrast near saturation (clay's matrix
        # starts ~0.9 -- without this the wet-up is a flat yellow from frame 1)
        arr = np.clip((sat[i, ::-1, :] - 0.4) / 0.6, 0, 1) ** 2
        rgb = (cmap(arr)[:, :, :3] * 255).astype(np.uint8)
        lab = f"t={float(z['times'][i]):.3f} d" + ("  RAIN" if raining[i] else "")
        frames.append(_b64png(_frame_img(rgb, SCALE, overlay, lab)))
    return frames


def _timeseries_png(z, label):
    """Water-component budget vs time: rain in, soil gain, surface pond, vessel storage,
    delivered-at-outlet, spillway lane -- all cumulative m^3."""
    t = np.asarray(z["times"], float)
    dx, dy, dz = (fa._f(z, k) for k in ("dx", "dy", "dz"))
    dzs = np.asarray(z["dz_scale"], float)
    nx, ny = np.asarray(z["x"]).size, np.asarray(z["y"]).size
    sched = _sched(z)
    rain = fa.cum_rain_series(t, nx * dx * ny * dy, fa._f(z, "rate"), fa._f(z, "storm_dur"),
                              sched if len(sched) > 1 else None)
    th = fa.corrected_theta(z)
    W = (th.sum(axis=(2, 3)) * dzs[None, :]).sum(axis=1) * (dx * dy * dz)
    pond = np.maximum(np.asarray(z["press"], float)[:, -1, :, :], 0.0).sum(axis=(1, 2)) * (dx * dy)
    qgap = fa.lane_edge_flux(t, z["press"], np.asarray(z["gap_cols"], int),
                             fa._f(z, "pad_sy"), fa._f(z, "n_man"), dx)

    fig, ax = plt.subplots(figsize=(7.2, 3.4), dpi=100)
    for t0, t1, r in sched:
        if r > 0:
            ax.axvspan(t0, t1, color="#cfe4f7", alpha=0.6, lw=0)
    ax.plot(t, rain, "k--", lw=1.4, label="rain fallen")
    ax.plot(t, W - W[0], color="#2c8a2c", lw=1.6, label="soil water gained")
    ax.plot(t, pond, color="#1f77b4", lw=1.4, label="surface pond")
    ax.plot(t, qgap, color="#9467bd", lw=1.6, label="left the site via spillway (cum)")
    if bool(np.asarray(z["feature_on"])):
        mask, _, lv = sa.vessel_masks(z)
        V, _ = fa.vessel_drainable_storage(z["theta"], mask, lv)
        ax.plot(t, V, color="#ff7f0e", lw=1.8, label="trench vessel storage")
        if str(np.asarray(z["vely_mode"])) in ("faces", "cells"):
            vp = np.asarray(z["vely_plane"], float)[:, :, np.asarray(z["trench_cols"], int)]
            cq = fa.plane_flux_from_vely(t, vp, dx, dz, dzs)
            ax.plot(t, cq, color="#d62728", lw=1.8, label="delivered through trench (cum)")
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
        idx = np.arange(0, t.size, FRAME_STEP)
        sched = _sched(z)
        raining = np.zeros(t.size, bool)
        for t0, t1, r in sched:
            if r > 0:
                raining |= (t >= t0 - 1e-9) & (t <= t1 + 1e-9)
        por = _porosity_field(z)
        ts_png = _timeseries_png(z, label)
        top, vmax = _topdown_frames(z, idx, raining)
        mid = _slice_frames(z, idx, raining, J_MID, por)
        bot = _slice_frames(z, idx, raining, J_BOT, por)
        times_js = ",".join(f"{float(t[i]):.4f}" for i in idx)
        print(f"[ok] {label}: {len(idx)} frames, pond scale 0..{vmax:.0f} mm")
        blocks.append(f"""
<section class="run">
<h2>{k + 1}. {label}</h2>
<p class="cap">{caption}</p>
<img class="ts" src="{ts_png}">
<div class="anim">
  <div class="views">
    <figure><img id="im{k}t" src="{top[0]}"><figcaption>top-down: surface ponding depth
      (white→dark blue = 0→{vmax:.0f} mm; hillslope top at TOP, outlet pad at BOTTOM; gray lines =
      diversion / berm / pad strips; green = spillway-gap lane edge; red = trench footprint)</figcaption></figure>
    <figure><img id="im{k}m" src="{mid[0]}"><figcaption>vertical slice, MID-hillslope (y = 1.9 m),
      perpendicular to the slope — soil saturation, dark purple (dry gravel / drier soil) → yellow
      (fully saturated), scale stretched near saturation; surface at top; red = trench walls.
      Clay's matrix starts near-saturated, so it turns uniform yellow quickly — that is the
      soil-column-saturates finding (D1), not a rendering issue.</figcaption></figure>
    <figure><img id="im{k}b" src="{bot[0]}"><figcaption>vertical slice, BOTTOM of hillslope
      (y = 3.7 m, last row before the diversion) — same coloring</figcaption></figure>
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
             b: [{",".join(f'"{s}"' for s in bot)}]}};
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
<html><head><meta charset="utf-8"><title>B0'/B1' pad batteries — visual review (2026-07-07)</title>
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
<h1>Phase B on the outlet pad — visual review of the B0&prime;/B1&prime; batteries</h1>
<p>Companion to the binding record <code>validation/sanity/bprime_pad_batteries__2026-07-07.md</code>
(registration <code>docs/plans/2026-07-06-phaseB-pad-reregistration.md</code>). Regenerate with
<code>parflow/cases/make_bprime_viz.py</code>.</p>
<div class="how"><b>How to read each block.</b> The line chart shows the run's water budget over
time, all in cubic meters: rain fallen (dashed black), water gained by the soil column (green),
water sitting on the surface (blue), water that has left the site down the spillway (purple),
the trench vessel's stored water (orange), and — for open-outlet trenches — the cumulative
volume delivered through the trench to the pad (red). Blue shading marks when it is raining.
Below it, three synchronized animations (drag the slider or press play): the plan view shows
where water stands on the surface, and the two vertical slices show the soil wetting up, with
the gravel trench outlined in red. The domain: a tilted-V hillslope draining toward a berm;
the catchment's own runoff exits through a spillway gap (green line), while the trench passes
under the berm and daylights on the outlet pad.</div>
{"".join(blocks)}
<p style="margin-top:24px;color:#666;font-size:0.85em">Generated from the run archives in
<code>/root/parflow-runs/trench_v1/summaries</code>; solver-stalled runs are excluded
(see the record's ledger).</p>
</body></html>"""

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        f.write(html)
    print(f"-> wrote {os.path.abspath(OUT)}  ({os.path.getsize(OUT) / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
