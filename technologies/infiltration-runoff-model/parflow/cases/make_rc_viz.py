#!/usr/bin/env python3
"""Coupled capture-and-recharge visual review HTML (Arik request 2026-07-08): per-run water-budget
time series + play/scrub cross-sections showing the channel -> drywell -> soil recharge. Two
vertical sections tell the story: a LONGITUDINAL slice along the valley line (channel on top feeds
the drywell at the toe, plume spreads down) and a CROSS slice through the drywell (lateral spread).

Self-contained (base64 PNG frames + JS scrubber); lands in validation/sanity/viz/ (gitignored).
Regenerate: (WSL) python make_rc_viz.py [--root .../summaries]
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
import fo_report as fr
import make_bprime_viz as mbv

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   "..", "..", "validation", "sanity", "viz", "rc_viz__2026-07-08.html")

# (label, npz filename, caption). Coupled first (the phase), then the free-outlet controls.
def _rc(fn):
    return os.path.join("", fn)

RUNS = [
    ("clay · DRY · ref (coupled)", "trench_clay_feat_w0.3_td0.3_well0.25_nogw_ic-150_sd0.6_h3_g48x20x48.npz",
     "Dry clay, reference storm. Watch the recharge plume descend the drywell (red column at the "
     "toe) into the thirsty soil. Recharge 2.77 m³ — more than the wet case, and more than the "
     "free-outlet control drains off-site (1.69 m³)."),
    ("clay · WET · ref (coupled)", "trench_clay_feat_w0.3_td0.3_well0.25_nogw_ic-3.3_sd0.6_h3_g48x20x48.npz",
     "Wet clay, reference storm. The near-field-capacity soil accepts less (R 2.25 vs dry 2.77) "
     "and more backs up (overflow 1.32 vs 0.80) — the moisture-contingency the phase tests."),
    ("clay · DRY · long (coupled)", "trench_clay_feat_w0.3_td0.3_well0.25_nogw_ic-150_sd1.2_pcSMG_h3_g48x20x48.npz",
     "Dry clay, long storm (2× volume). The stiffest case — needed the SMG solver rung. The deep "
     "dry profile keeps taking water down the drywell."),
    ("clay · WET · long (coupled)", "trench_clay_feat_w0.3_td0.3_well0.25_nogw_ic-3.3_sd1.2_h3_g48x20x48.npz",
     "Wet clay, long storm — the capacity-exceeded case: the 7.2 m³ storm overwhelms the wet "
     "clay's air space, so 3.45 m³ BACKS UP to the surface (watch the pond build). The system "
     "stalls when the soil can't accept more."),
    ("loam · DRY · ref (coupled)", "trench_loam_feat_w0.3_td0.3_well0.25_nogw_ic-150_sd0.6_h3_g48x20x48.npz",
     "Dry loam, reference storm. Permeable loam soaks almost everything (R 3.43, overflow 0.13). "),
    ("loam · WET · ref (coupled)", "trench_loam_feat_w0.3_td0.3_well0.25_nogw_ic-3.3_sd0.6_h3_g48x20x48.npz",
     "Wet loam, reference storm. Barely different from dry (R 3.39 vs 3.43) — a 3 m loam column "
     "has ample capacity even at field capacity, so wetness hardly binds. Loam is NOT "
     "moisture-contingent here (the contrast is a clay phenomenon)."),
    ("loam · DRY · long (coupled)", "trench_loam_feat_w0.3_td0.3_well0.25_nogw_ic-150_sd1.2_h3_g48x20x48.npz",
     "Dry loam, long storm. Recharge 6.51 m³ — the drywell keeps delivering deep for the whole "
     "storm."),
    ("loam · WET · long (coupled)", "trench_loam_feat_w0.3_td0.3_well0.25_nogw_ic-3.3_sd1.2_h3_g48x20x48.npz",
     "Wet loam, long storm. R 6.23, still near the dry value — loam's capacity dominates."),
    ("clay · DRY · ref (CONTROL: free outlet, no drywell)", "trench_clay_feat_w0.3_td0.3_fo_toe0.35_ic-150_sd0.6_h3_g48x20x48.npz",
     "The control: same channel, but a free-drainage outlet instead of a drywell. Water DRAINS "
     "OFF-SITE (1.69 m³ overland) instead of recharging — compare with the coupled dry-clay run "
     "above (R 2.77): the drywell keeps ~1.6× more water on the land."),
    ("clay · WET · ref (CONTROL)", "trench_clay_feat_w0.3_td0.3_fo_toe0.35_ic-3.3_sd0.6_h3_g48x20x48.npz",
     "Wet-clay control — drains 2.09 m³ off-site vs the drywell's 2.25 m³ recharged."),
    ("loam · DRY · ref (CONTROL)", "trench_loam_feat_w0.3_td0.3_fo_toe0.35_ic-150_sd0.6_h3_g48x20x48.npz",
     "Loam-dry control — drains 0.95 m³ off-site vs the drywell's 3.43 m³ recharged (3.6×)."),
    ("loam · WET · ref (CONTROL)", "trench_loam_feat_w0.3_td0.3_fo_toe0.35_ic-3.3_sd0.6_h3_g48x20x48.npz",
     "Loam-wet control — drains 1.11 m³ off-site vs the drywell's 3.39 m³ recharged."),
]


def _porfield(npz):
    """Per-cell porosity incl. the drywell (make_bprime_viz._porosity_field only knows feat_box)."""
    por = mbv._porosity_field(npz)
    if "well_box" in npz and bool(np.asarray(npz.get("well_on", False))):
        wb = np.asarray(npz["well_box"], float)
        x, y, z = (np.asarray(npz[k], float) for k in ("x", "y", "z"))
        ix = np.flatnonzero((x >= wb[0] - 1e-12) & (x <= wb[1] + 1e-12))
        iy = np.flatnonzero((y >= wb[2] - 1e-12) & (y <= wb[3] + 1e-12))
        iz = np.flatnonzero((z >= wb[4] - 1e-12) & (z <= wb[5] + 1e-12))
        por[np.ix_(iz, iy, ix)] = fa._f(npz, "feat_porosity")
    return por


def _long_slice(npz, idx, raining, por):
    """LONGITUDINAL vertical slice at x=XC (valley line): saturation over (z up, y across).
    Surface at top; hilltop left, toe right. Overlays the channel (top strip) + drywell (toe col)."""
    x = np.asarray(npz["x"], float)
    ix = int(np.argmin(np.abs(x - fa._f(npz, "xc"))))
    sat = np.asarray(npz["theta"], float)[:, :, :, ix] / por[None, :, :, ix]   # (nt, nz, ny)
    cmap = matplotlib.colormaps["viridis"]
    dy = fa._f(npz, "dy")
    H = fa._f(npz, "domain_h") if "domain_h" in npz else 1.0
    dz = H / np.asarray(npz["z"]).size
    fb = np.asarray(npz["feat_box"], float)
    wb = np.asarray(npz["well_box"], float) if "well_box" in npz else np.array([np.nan]*6)

    def overlay(d, size):
        w, h = size
        sc = mbv.SCALE
        # channel: z in [fb4,fb5] over all y; drywell: z in [wb4,wb5] over y in [wb2,wb3]
        def zrow(zc):  # image row (0 at top = surface)
            return (1 - zc / H) * h
        d.rectangle([0, zrow(fb[5]), w, zrow(fb[4])], outline=(220, 30, 30), width=1)
        if np.all(np.isfinite(wb)):
            x0 = wb[2] / (dy * np.asarray(npz["y"]).size) * w
            x1 = wb[3] / (dy * np.asarray(npz["y"]).size) * w
            d.rectangle([x0, zrow(wb[5]), x1, zrow(wb[4])], outline=(220, 30, 30), width=2)

    frames = []
    for i in idx:
        arr = np.clip(sat[i, ::-1, :], 0, 1)         # z flipped: surface at top
        rgb = (cmap(arr)[:, :, :3] * 255).astype(np.uint8)
        lab = f"t={float(npz['times'][i]):.3f} d" + ("  RAIN" if raining[i] else "")
        frames.append(mbv._b64png(mbv._frame_img(rgb, mbv.SCALE, overlay, lab)))
    return frames


def _cross_slice(npz, idx, raining, por):
    """CROSS vertical slice at the drywell y-row: saturation over (z up, x across). Lateral spread."""
    wb = np.asarray(npz["well_box"], float) if "well_box" in npz else None
    y = np.asarray(npz["y"], float)
    jy = int(np.argmin(np.abs(y - (0.5 * (wb[2] + wb[3]) if wb is not None and np.all(np.isfinite(wb))
                                   else y[-1]))))
    sat = np.asarray(npz["theta"], float)[:, :, jy, :] / por[None, :, jy, :]   # (nt, nz, nx)
    cmap = matplotlib.colormaps["viridis"]
    H = fa._f(npz, "domain_h") if "domain_h" in npz else 1.0
    dx = fa._f(npz, "dx")
    nx = np.asarray(npz["x"]).size

    def overlay(d, size):
        w, h = size
        if wb is not None and np.all(np.isfinite(wb)):
            x0 = wb[0] / (dx * nx) * w
            x1 = wb[1] / (dx * nx) * w
            d.rectangle([x0, (1 - wb[5] / H) * h, x1, (1 - wb[4] / H) * h],
                        outline=(220, 30, 30), width=2)

    frames = []
    for i in idx:
        arr = np.clip(sat[i, ::-1, :], 0, 1)
        rgb = (cmap(arr)[:, :, :3] * 255).astype(np.uint8)
        lab = f"t={float(npz['times'][i]):.3f} d" + ("  RAIN" if raining[i] else "")
        frames.append(mbv._b64png(mbv._frame_img(rgb, mbv.SCALE, overlay, lab)))
    return frames


def _ts_png(npz, label):
    """Budget: rain, recharge R (soil gain excl. features), overflow (pond+edge), all cumulative m³."""
    t = np.asarray(npz["times"], float)
    dx, dy, dz = (fa._f(npz, k) for k in ("dx", "dy", "dz"))
    dzs = np.asarray(npz["dz_scale"], float)
    nx, ny = np.asarray(npz["x"]).size, np.asarray(npz["y"]).size
    layer_vol = dx * dy * dz * dzs
    x, y, z = (np.asarray(npz[k], float) for k in ("x", "y", "z"))
    boxes = [np.asarray(npz["feat_box"], float)]
    if "well_box" in npz and bool(np.asarray(npz.get("well_on", False))):
        boxes.append(np.asarray(npz["well_box"], float))
    th = fa.corrected_theta(npz)
    R, _ = fa.soil_recharge(th, x, y, z, layer_vol, boxes)
    sched = mbv._sched(npz)
    rain = fa.cum_rain_series(t, nx * dx * ny * dy, fa._f(npz, "rate"), fa._f(npz, "storm_dur"),
                              sched if len(sched) > 1 else None)
    edge = fa.overland_edge_flux(t, npz["press"], fa._f(npz, "edge_sy") if "edge_sy" in npz
                                 else fa._f(npz, "slope_y"), fa._f(npz, "n_man"), dx)
    pond = np.maximum(np.asarray(npz["press"], float)[:, -1, :, :], 0.0).sum(axis=(1, 2)) * (dx * dy)

    fig, ax = plt.subplots(figsize=(7.2, 3.2), dpi=100)
    for t0, t1, r in sched:
        if r > 0:
            ax.axvspan(t0, t1, color="#cfe4f7", alpha=0.6, lw=0)
    ax.plot(t, rain, "k--", lw=1.4, label="rain fallen")
    ax.plot(t, R, color="#2c8a2c", lw=1.9, label="soil RECHARGE (excl. features)")
    ax.plot(t, edge + pond, color="#d62728", lw=1.6, label="overflow (backup: pond + overland)")
    ax.set_xlabel("time [days]  (shaded = raining)")
    ax.set_ylabel("volume [m³]")
    ax.set_title(label, fontsize=9)
    ax.legend(fontsize=7, loc="upper left")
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
        npz = fa.load(p)
        t = np.asarray(npz["times"], float)
        idx = np.arange(0, t.size, mbv.FRAME_STEP)
        sched = mbv._sched(npz)
        raining = np.zeros(t.size, bool)
        for t0, t1, r in sched:
            if r > 0:
                raining |= (t >= t0 - 1e-9) & (t <= t1 + 1e-9)
        por = _porfield(npz)
        ts = _ts_png(npz, label)
        lon = _long_slice(npz, idx, raining, por)
        cro = _cross_slice(npz, idx, raining, por)
        times_js = ",".join(f"{float(t[i]):.4f}" for i in idx)
        print(f"[ok] {label}: {len(idx)} frames")
        blocks.append(f"""
<section class="run">
<h2>{k + 1}. {label}</h2>
<p class="cap">{caption}</p>
<img class="ts" src="{ts}">
<div class="anim">
  <div class="views">
    <figure><img id="im{k}l" src="{lon[0]}"><figcaption>LONGITUDINAL section along the valley line
      (x = channel axis): soil saturation (dark = dry → yellow = saturated); surface at TOP,
      hilltop LEFT, toe RIGHT. Red = the channel (top strip) + the vertical drywell (toe column,
      full 3 m). Watch the recharge plume descend the drywell and spread into the soil.</figcaption></figure>
    <figure><img id="im{k}c" src="{cro[0]}"><figcaption>CROSS section through the drywell row
      (perpendicular to the valley): the drywell (red) and the LATERAL spread of recharge into the
      surrounding soil; surface at top.</figcaption></figure>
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
  const F = {{l: [{",".join(f'"{s}"' for s in lon)}], c: [{",".join(f'"{s}"' for s in cro)}]}};
  const sl = document.getElementById("sl{k}"), pl = document.getElementById("pl{k}");
  const show = i => {{
    for (const v of ["l", "c"]) document.getElementById("im{k}" + v).src = F[v][i];
    document.getElementById("tl{k}").textContent = "t=" + T[i].toFixed(3) + " d";
  }};
  sl.oninput = () => show(+sl.value);
  let tm = null;
  pl.onclick = () => {{
    if (tm) {{ clearInterval(tm); tm = null; pl.textContent = "▶ play"; return; }}
    pl.textContent = "⏸ pause";
    tm = setInterval(() => {{ sl.value = (+sl.value + 1) % F.l.length; show(+sl.value); }}, 160);
  }};
}})();
</script>
</section>""")

    html = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>Coupled capture-and-recharge — visual review (2026-07-08)</title>
<style>
body {{ font-family: Georgia, serif; max-width: 1080px; margin: 24px auto; padding: 0 16px;
       color: #1c1c1c; line-height: 1.45; }}
h1 {{ font-size: 1.5em; }} h2 {{ font-size: 1.12em; margin: 8px 0 4px; }}
.cap {{ background: #f6f4ec; border-left: 4px solid #b8a24a; padding: 8px 12px; font-size: 0.95em; }}
.ts {{ width: 100%; max-width: 740px; display: block; margin: 8px 0; border: 1px solid #ddd; }}
.views {{ display: flex; flex-wrap: wrap; gap: 12px; }}
.views figure {{ margin: 0; }}
.views img {{ display: block; border: 1px solid #bbb; max-width: 520px; }}
figcaption {{ font-size: 0.78em; color: #555; max-width: 520px; }}
.ctrl {{ margin: 8px 0 4px; display: flex; align-items: center; gap: 10px; }}
.ctrl input {{ flex: 1; max-width: 500px; }}
section.run {{ border-top: 2px solid #ccc; margin-top: 28px; padding-top: 8px; }}
.how {{ background: #eef3f8; padding: 10px 14px; border-radius: 6px; font-size: 0.95em; }}
</style></head><body>
<h1>Coupled capture-and-recharge — channel → vertical drywell, dry vs wet soil</h1>
<p>Companion to <code>validation/sanity/coupled_recharge_dry_wet__2026-07-08.md</code>
(registration <code>docs/plans/2026-07-08-coupled-recharge-dry-wet-phase.md</code>). Regenerate:
<code>parflow/cases/make_rc_viz.py</code>.</p>
<div class="how"><b>How to read.</b> The system: a conveyance channel (top 0.3 m) intercepts
convergent runoff, routes it to a vertical drywell at the toe (a 3 m high-K shaft), which pushes
the water down into the soil. The domain is 3 m deep (Arik caveat, so the drywell has depth and
the profile is not capacity-limited). The line chart is each run's water budget in m³: rain
(dashed), soil RECHARGE (green — the water kept in the ground, excluding the feature fill), and
overflow/backup (red — pond + overland, the "soil can't accept it" signal). The two animations
share a slider: a LONGITUDINAL section along the valley (channel + drywell + descending plume) and
a CROSS section through the drywell (lateral spread). Dry runs start very dark (near wilting) so
the plume is high-contrast; wet runs start greener. Coupled runs come first, then the free-outlet
CONTROLS (same channel draining off-site instead of recharging — the capture-vs-drain comparison).
<b>Note:</b> the sections are VERTICALLY EXAGGERATED (~3×, the hydro-cross-section convention) so
the 3 m depth and the drywell descent read clearly — the domain is really wider (4 m) than deep
(3 m).</div>
{"".join(blocks)}
<p style="margin-top:24px;color:#666;font-size:0.85em">Generated from
<code>/root/parflow-runs/trench_v1/summaries</code>; stalled/superseded npzs excluded.</p>
</body></html>"""
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        f.write(html)
    print(f"-> wrote {os.path.abspath(OUT)}  ({os.path.getsize(OUT) / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
