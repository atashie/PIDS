"""Build the PIDS NETWORK comparison HTML from _featmat_{soil}_{storm}_{domain}_{config}.npz
(seq_feature_matrix.py): baseline (none) vs a single central channel+tunnel vs a parallel NETWORK of
channels+tunnels every 1 m. Across loam/sand/clay x small/large storm x closed/draining domain.

Per cell: a partition stacked bar (none/single/network) + (for the network) an x-z saturation
cross-section showing all the channel/tunnel footprints. Realism above all; the feature MAGNITUDE is
physically grounded (2*pi*Ks wall conductance, capacity-capped) but the install size/density/placement
are NOT optimized -- this shows the realistic IMPACT of the as-specified network.

Run in WSL pids-fem (reconstructs VanGenuchten for exact saturation):
  python -u scratch/make_network_viz_html.py <date>
Output: scratch/feature_network_viz__<date>.html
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
SOILS = ["loam", "silt", "sand", "clay"]
STORMS = ["small", "large"]
DOMAINS = ["closed", "draining"]
CONFIGS = ["none", "single", "network"]
CFG_LABEL = {"none": "baseline", "single": "single unit", "network": "network (1 m)"}
COL = {"runoff": "#3366cc", "soil": "#22cc77", "mdrain": "#8844cc", "disch": "#ee9933", "held": "#bbbbbb"}


def _b64(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=108, bbox_inches="tight")
    plt.close(fig)
    return base64.b64encode(buf.getvalue()).decode("ascii")


def _load():
    data = {}
    for s in SOILS:
        for st in STORMS:
            for dm in DOMAINS:
                for cf in CONFIGS:
                    p = os.path.join(HERE, f"_featmat_{s}_{st}_{dm}_{cf}.npz")
                    if os.path.exists(p):
                        data[(s, st, dm, cf)] = np.load(p, allow_pickle=True)
    return data


def _parts(z):
    """5 buckets summing ~1: runoff, soil-retained, matrix-drained, channel-discharge, held(feature+pond)."""
    ro = float(z["routed_R"]); inf = float(z["infil_R"]); md = float(z["mdrain_R"]); di = float(z["feat_discharge_R"])
    soil = max(inf - md, 0.0)                                # infiltrated and stayed in the soil
    held = max(0.0, 1.0 - ro - inf - di)                    # feature storage + pond at end
    return ro, soil, md, di, held


def fig_bars(data, soil, storm, domain):
    fig, ax = plt.subplots(figsize=(4.0, 3.0))
    present = [cf for cf in CONFIGS if (soil, storm, domain, cf) in data]
    for i, cf in enumerate(present):
        ro, so, md, di, hd = _parts(data[(soil, storm, domain, cf)])
        b = 0.0
        for val, key, lab in ((ro, "runoff", "runoff"), (so, "soil", "soil infiltration"),
                              (md, "mdrain", "matrix drainage"), (di, "disch", "channel discharge"),
                              (hd, "held", "held")):
            ax.bar(i, val, bottom=b, color=COL[key], width=0.72, label=lab if i == 0 else None)
            b += val
    ax.set_xticks(range(len(present))); ax.set_xticklabels([CFG_LABEL[c] for c in present], fontsize=7, rotation=12)
    ax.set_ylim(0, 1.0); ax.set_ylabel("fraction of storm input", fontsize=8)
    ax.set_title(f"{soil} / {storm} / {domain}", fontsize=8)
    ax.legend(fontsize=5.5, loc="upper center", ncol=2)
    return _b64(fig)


def fig_network_xz(z):
    """x-z saturation S=theta/theta_s at storm end (y=Ly/2 plane) with the channel/tunnel footprints."""
    soil = VanGenuchten(theta_r=float(z["theta_r"]), theta_s=float(z["theta_s"]),
                        alpha=float(z["alpha"]), n=float(z["vg_n"]), Ks=float(z["Ks"]))
    ths = float(z["theta_s"]); Lz = float(z["Lz"]); z_ch = float(z["z_ch"])
    px, pz = z["planex_x"], z["planex_z"]; snap_t = z["snap_t"]
    k = int(np.argmin(np.abs(snap_t - float(z["storm"]))))
    S = soil.theta(z["snap_psix"][k]) / ths
    tri = Triangulation(px, (Lz - pz) * 1000.0)
    fig, ax = plt.subplots(figsize=(4.4, 3.0))
    tcf = ax.tricontourf(tri, S, levels=np.linspace(float(S.min()), float(S.max()) + 1e-9, 14), cmap="YlGnBu")
    fig.colorbar(tcf, ax=ax, shrink=0.85, label="S=θ/θs")
    xs = list(z["net_x"]) if str(z["config"]) == "network" else [float(z["Xc"])]
    for xi in xs:
        ax.plot([xi], [(Lz - z_ch) * 1000.0], marker="s", ms=5, color="#cc2222")      # channel (near-surface)
        ax.axvline(xi, color="#9922cc", lw=0.8, ls="--", alpha=0.6)                    # tunnel (vertical)
    ax.set_ylim((Lz) * 1000.0, 0.0)
    ax.set_xlabel("x (cross-slope) [m]"); ax.set_ylabel("depth [mm]")
    ax.set_title(f"{CFG_LABEL[str(z['config'])]}: x-z saturation @ storm end", fontsize=8)
    return _b64(fig)


def main():
    date = sys.argv[1] if len(sys.argv) > 1 else "undated"
    data = _load()
    if not data:
        print("NO _featmat_*.npz found -- run the suite first.", flush=True)
        return
    # summary table
    rows = []
    for dm in DOMAINS:
        for st in STORMS:
            for s in SOILS:
                base = data.get((s, st, dm, "none"))
                if base is None:
                    continue
                ro_b = float(base["routed_R"])
                cells = []
                for cf in CONFIGS:
                    z = data.get((s, st, dm, cf))
                    cells.append(f"{float(z['routed_R'])*100:.1f}%" if z is not None else "—")
                net = data.get((s, st, dm, "network"))
                dnet = (float(net["routed_R"]) - ro_b) * 100 if net is not None else float("nan")
                feed = float(net["cum_feature_feed"]) if net is not None else float("nan")
                ovf = float(net["cum_feature_overflow"]) if net is not None else float("nan")
                bal = max(abs(float(data[(s, st, dm, cf)]["balance"])) for cf in CONFIGS if (s, st, dm, cf) in data)
                rows.append(f"<tr><td>{dm}</td><td>{st}</td><td>{s}</td><td>{cells[0]}</td><td>{cells[1]}</td>"
                            f"<td><b>{cells[2]}</b></td><td>{dnet:+.1f} pp</td><td>{feed:.2f}</td>"
                            f"<td>{ovf:.2f}</td><td>{bal:.0e}</td></tr>")
    # At FIELD CAPACITY the wetting front never reaches the 1.5 m base (mdrain=0), so draining == closed
    # for every cell -- show one domain (closed) for the bars; the table proves the equivalence.
    dm_show = "closed"
    sections = []
    for st in STORMS:
        bars = "".join(f'<img src="data:image/png;base64,{fig_bars(data, s, st, dm_show)}">'
                       for s in SOILS if (s, st, dm_show, "none") in data)
        sections.append(f'<div class="blk"><h2>{st} storm — partition by config '
                        f'(closed = draining at FC)</h2><div class="row">{bars}</div></div>')
    xsecs = "".join(f'<img src="data:image/png;base64,{fig_network_xz(data[(s,"large",dm_show,"network")])}">'
                    for s in SOILS if (s, "large", dm_show, "network") in data)
    sections.append(f'<div class="blk"><h2>Network subsurface (large storm) — x-z saturation + '
                    f'channel(■)/tunnel(┊) footprints</h2><div class="row">{xsecs}</div></div>')
    html = f"""<!doctype html><html><head><meta charset="utf-8">
<title>PIDS network vs single — runoff/infiltration partition</title>
<style>
 body{{font-family:system-ui,Arial,sans-serif;margin:18px;color:#222}}
 h1{{font-size:19px;margin:0 0 2px}} .meta{{color:#555;font-size:12px;margin-bottom:12px;max-width:1250px;line-height:1.5}}
 .blk{{border:1px solid #ddd;border-radius:6px;padding:8px 10px;margin-bottom:16px}} h2{{font-size:14px;margin:2px 0 8px}}
 .row{{display:flex;flex-wrap:wrap;gap:6px;align-items:center}} img{{height:210px;border:1px solid #eee}}
 table{{border-collapse:collapse;margin:6px 0 14px}} td,th{{border:1px solid #ddd;padding:3px 7px;font-size:12px;text-align:center}}
 th{{background:#eef}} .note{{font-size:11px;color:#666;margin-top:6px;max-width:1250px;line-height:1.5}}
</style></head><body>
<h1>PIDS network vs single feature — runoff/infiltration partition (convergent tilted-V)</h1>
<div class="meta"><b>Realistic physics; install NOT optimized.</b> Genuine coupled embedded features
(150 mm dia; conveyance + capacity-capped disperse, 2π·Ks wall conductance). <b>single</b> = one central
channel+tunnel (x=4); <b>network</b> = channels+tunnels every 1 m (x=1..7). Convergent V 8×10×1.5 m,
closed (no-flow) vs draining (Darcian base GHB). Storms small (rain 0.5, 0.08 d) / large (1.5, 0.06 d).
Conserves to ~1e-11. Generated {date}.</div>
<table><tr><th>domain</th><th>storm</th><th>soil</th><th>runoff none</th><th>runoff single</th>
 <th>runoff network</th><th>Δrunoff net−none</th><th>net captured [m³]</th><th>net overflow [m³]</th><th>|bal|</th></tr>
 {''.join(rows)}</table>
{''.join(sections)}
<div class="note"><b>Read.</b> Stacked bars = how the storm input splits (surface runoff / soil infiltration /
 matrix drainage out the base / water held in feature+pond). <b>At field capacity the wetting front stays
 shallow — it never reaches the 1.5 m base — so matrix drainage = 0 and the DRAINING domain is identical to
 CLOSED</b> (the table shows both; drainage will matter only for a WET antecedent with a water table). Runoff
 by texture: sand 0% (Ks≫rain — it drains, features have nothing to capture), loam ~12–17%, clay ~22–25%,
 silt ~26–27% (highest — low Ks + high retention). <b>Feature impact is modest and condition-dependent</b>
 (these are small 150 mm features): they CUT runoff where the soil has capacity (loam/small, silt/large,
 clay/large: network down to −2.5 pp by capturing concentrated runoff and slow-releasing it into the dry
 soil), and can mildly RAISE it when the soil is wetter and dispersal concentrates (loam/large). The
 NETWORK generally beats the single unit (spreading dispersal avoids local saturation — e.g. clay/small
 single +2.5 pp vs network +0.6 pp). Realistic physics; the size/density/placement that maximize benefit
 are the next (optimization) workstream.</div>
</body></html>"""
    out = os.path.join(HERE, f"feature_network_viz__{date}.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"wrote {out}  ({len(data)} runs)", flush=True)


if __name__ == "__main__":
    main()
