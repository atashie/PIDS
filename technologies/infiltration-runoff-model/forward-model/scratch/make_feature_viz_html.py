"""Build a self-contained HTML from the _featmat_{soil}_{storm}_{config}.npz produced by
seq_feature_matrix.py: the PIDS feature effect on the runoff/infiltration partition (none / channel /
tunnel / both), on the convergent tilted-V. Per storm: a partition stacked-bar comparison + a y-z
saturation cross-section per config (feature footprint overlaid) + the partition time series.

Linear-sigma exchange -> the feature MAGNITUDE is RELATIVE/uncalibrated (direction + trend real); the
HTML says so. Run in WSL pids-fem (reconstructs VanGenuchten for exact saturation):
  python -u scratch/make_feature_viz_html.py <date>
Output: scratch/feature_viz_<soil>__<date>.html
"""
from __future__ import annotations

import base64
import io
import os
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.tri import Triangulation

from pids_forward.physics.constitutive import VanGenuchten

HERE = os.path.dirname(__file__)
CONFIGS = ["none", "channel", "tunnel", "both"]
CONFIG_LABEL = {"none": "baseline", "channel": "conveyance channel", "tunnel": "infiltration tunnel",
                "both": "channel + tunnel"}
STORMS = ["small", "large"]
COL = {"runoff": "#3366cc", "infil": "#22cc77", "feat_disch": "#ee9933", "held": "#bbbbbb"}


def _b64(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=108, bbox_inches="tight")
    plt.close(fig)
    return base64.b64encode(buf.getvalue()).decode("ascii")


def _load(soil):
    data = {}
    for st in STORMS:
        for cf in CONFIGS:
            p = os.path.join(HERE, f"_featmat_{soil}_{st}_{cf}.npz")
            if os.path.exists(p):
                data[(st, cf)] = np.load(p, allow_pickle=True)
    return data


def _parts(z):
    """runoff/R, infil/R, feat-discharge/R, held/R (feature storage + pond remaining) -- sum ~ 1."""
    R = float(z["R_in"])
    runoff = float(z["routed_R"]); infil = float(z["infil_R"]); disch = float(z["feat_discharge_R"])
    held = max(0.0, 1.0 - runoff - infil - disch)
    return runoff, infil, disch, held


def fig_partition_bars(data, st):
    fig, ax = plt.subplots(figsize=(4.6, 3.2))
    xs = np.arange(len(CONFIGS))
    for i, cf in enumerate(CONFIGS):
        z = data.get((st, cf))
        if z is None:
            continue
        ro, inf, di, hd = _parts(z)
        b = 0.0
        for val, key, lab in ((ro, "runoff", "runoff"), (inf, "infil", "infiltration"),
                              (di, "feat_disch", "channel discharge"), (hd, "held", "held (feature+pond)")):
            ax.bar(i, val, bottom=b, color=COL[key], label=lab if i == 0 else None, width=0.7)
            b += val
    ax.set_xticks(xs); ax.set_xticklabels([CONFIG_LABEL[c] for c in CONFIGS], rotation=20, ha="right", fontsize=7)
    ax.set_ylabel("fraction of storm input"); ax.set_ylim(0, 1.0)
    ax.set_title(f"{st} storm — partition by config", fontsize=9)
    ax.legend(fontsize=6, loc="upper right", ncol=1)
    return _b64(fig)


def fig_xsection(z):
    """y-z saturation S=theta/theta_s at storm end (top 300 mm) with the feature footprint overlaid."""
    soil = VanGenuchten(theta_r=float(z["theta_r"]), theta_s=float(z["theta_s"]),
                        alpha=float(z["alpha"]), n=float(z["vg_n"]), Ks=float(z["Ks"]))
    ths = float(z["theta_s"]); Lz = float(z["Lz"]); Xc = float(z["Xc"])
    py, pz = z["plane_y"], z["plane_z"]; snap_t = z["snap_t"]
    k = int(np.argmin(np.abs(snap_t - float(z["storm"]))))         # storm-end snapshot
    depth = (Lz - pz) * 1000.0
    zoom = depth <= 350.0
    tri = Triangulation(py[zoom], depth[zoom])
    S = soil.theta(z["snap_psi"][k][zoom]) / ths
    fig, ax = plt.subplots(figsize=(3.1, 2.9))
    tcf = ax.tricontourf(tri, S, levels=np.linspace(float(S.min()), float(S.max()) + 1e-9, 14), cmap="YlGnBu")
    fig.colorbar(tcf, ax=ax, shrink=0.85, label="S=θ/θs")
    cfg = str(z["config"])
    if cfg in ("channel", "both"):                                # channel = horizontal line at z_ch depth
        ax.axhline((Lz - float(z["z_ch"])) * 1000.0, color="#cc2222", lw=1.6, ls="-")
    if cfg in ("tunnel", "both"):                                 # tunnel = vertical line at y=Ly/2
        ax.axvline(float(z["Ly"]) / 2.0, color="#9922cc", lw=1.6, ls="--")
    ax.set_ylim(300.0, 0.0)
    ax.set_xlabel("y (downslope) [m]"); ax.set_ylabel("depth [mm]")
    ax.set_title(f"{CONFIG_LABEL[cfg]} @ storm end", fontsize=8)
    return _b64(fig)


def fig_timeseries(z):
    ts = z["ts"]; A = float(z["top_area"]); sw0 = float(z["sw0"]); storm = float(z["storm"])
    t = ts[:, 0]
    rain = ts[:, 1] / A * 1000.0
    runoff = ts[:, 2] / A * 1000.0
    infil = (ts[:, 4] - sw0 + ts[:, 3]) / A * 1000.0
    pond = ts[:, 5] / A * 1000.0
    feat = ts[:, 6] / A * 1000.0
    disch = ts[:, 7] / A * 1000.0
    fig, ax = plt.subplots(figsize=(3.4, 2.9))
    ax.plot(t, rain, "k--", lw=1.3, label="rain")
    ax.plot(t, infil, "-", c=COL["infil"], lw=2, label="infiltration")
    ax.plot(t, runoff, "-", c=COL["runoff"], lw=2, label="runoff")
    ax.plot(t, feat, "-", c="#cc2222", lw=1.3, label="feature storage")
    ax.plot(t, disch, "-", c=COL["feat_disch"], lw=1.3, label="channel discharge")
    ax.plot(t, pond, ":", c="#888", lw=1.0, label="ponding")
    ax.axvspan(0, storm, color="gray", alpha=0.10)
    ax.set_xlabel("time [day]"); ax.set_ylabel("depth [mm]")
    ax.set_title(f"{CONFIG_LABEL[str(z['config'])]}", fontsize=8)
    ax.legend(fontsize=5.5, loc="center right"); ax.grid(alpha=0.3)
    return _b64(fig)


def main():
    date = sys.argv[1] if len(sys.argv) > 1 else "undated"
    soil = sys.argv[2] if len(sys.argv) > 2 else "loam"
    data = _load(soil)
    if not data:
        print(f"NO _featmat_{soil}_*.npz found -- run seq_feature_matrix.py first.", flush=True)
        return
    # summary table
    rows = []
    for st in STORMS:
        base = data.get((st, "none"))
        ro_base = float(base["routed_R"]) if base is not None else float("nan")
        for cf in CONFIGS:
            z = data.get((st, cf))
            if z is None:
                continue
            ro, inf, di, hd = _parts(z)
            dro = ro - ro_base
            rows.append(f"<tr><td>{st}</td><td>{CONFIG_LABEL[cf]}</td><td>{ro*100:.1f}%</td>"
                        f"<td>{inf*100:.1f}%</td><td>{di*100:.1f}%</td><td>{hd*100:.1f}%</td>"
                        f"<td>{dro*100:+.1f} pp</td><td>{abs(float(z['balance'])):.1e}</td></tr>")
    blocks = []
    for st in STORMS:
        bars = fig_partition_bars(data, st)
        xsec = "".join(f'<img src="data:image/png;base64,{fig_xsection(data[(st,cf)])}">'
                       for cf in CONFIGS if (st, cf) in data)
        tser = "".join(f'<img src="data:image/png;base64,{fig_timeseries(data[(st,cf)])}">'
                       for cf in CONFIGS if (st, cf) in data)
        blocks.append(f"""
        <div class="storm"><h2>{st} storm</h2>
          <div class="row"><img src="data:image/png;base64,{bars}">
            <div class="xs">{xsec}</div></div>
          <div class="row">{tser}</div>
        </div>""")
    z0 = next(iter(data.values()))
    html = f"""<!doctype html><html><head><meta charset="utf-8">
<title>PIDS feature effect on the partition — {soil}, convergent V</title>
<style>
 body{{font-family:system-ui,Arial,sans-serif;margin:18px;color:#222}}
 h1{{font-size:19px;margin:0 0 2px}} .meta{{color:#555;font-size:12px;margin-bottom:12px;max-width:1200px;line-height:1.5}}
 .storm{{border:1px solid #ddd;border-radius:6px;padding:8px 10px;margin-bottom:18px}}
 h2{{font-size:15px;margin:2px 0 8px}}
 .row{{display:flex;flex-wrap:wrap;align-items:center;gap:6px;margin-bottom:6px}} .xs{{display:flex;flex-wrap:wrap;gap:4px}}
 img{{height:215px;border:1px solid #eee}}
 table{{border-collapse:collapse;margin:6px 0 14px}} td,th{{border:1px solid #ddd;padding:3px 7px;font-size:12px;text-align:center}}
 th{{background:#eef}} .note{{font-size:11px;color:#666;margin-top:6px;max-width:1200px;line-height:1.5}}
</style></head><body>
<h1>PIDS embedded-feature effect on the runoff/infiltration partition — {soil}, convergent tilted-V (closed)</h1>
<div class="meta">Convergent V {z0['Lx']:.0f}×{z0['Ly']:.0f}×{z0['Lz']:.1f} m (valley floor W={z0['W']:.0f} m,
 valley slope SY={float(z0['SY']):.2f}); genuine coupled EmbeddedFeature (conveyance + distributed soil
 exchange), <b>linear-σ exchange → feature magnitude is RELATIVE/uncalibrated</b> (direction + trend are
 real physics; σ sweep + sorptive closure to come). Generated {date}.</div>
<table><tr><th>storm</th><th>config</th><th>runoff/R</th><th>infil/R</th><th>channel disch/R</th>
 <th>held (feat+pond)/R</th><th>Δrunoff vs baseline</th><th>|balance|</th></tr>
 {''.join(rows)}</table>
{''.join(blocks)}
<div class="note"><b>Read.</b> Stacked bars: how each config splits the storm input (runoff / infiltration /
 channel discharge to the outfall / water still held in the feature+pond at end). Cross-sections: y-z
 saturation down the valley at storm end — the <span style="color:#cc2222">red line</span> = the conveyance
 channel, the <span style="color:#9922cc">purple dashed</span> = the infiltration tunnel; see the soil wet
 around them. The features INTERCEPT concentrated valley-floor runoff and route it to the subsurface (tunnel,
 infiltration↑) or a managed outfall (channel, discharge↑) — reducing surface runoff. Magnitudes are
 relative (linear-σ); the direction is the result.</div>
</body></html>"""
    out = os.path.join(HERE, f"feature_viz_{soil}__{date}.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"wrote {out}  ({len(data)} runs)", flush=True)


if __name__ == "__main__":
    main()
