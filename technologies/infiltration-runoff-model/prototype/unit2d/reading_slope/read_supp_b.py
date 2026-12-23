#!/usr/bin/env python3
"""Part B of the supplements (registration 2026-12-23-slope-supplements §3): the water table and the potential along the
clay strips SS4, SS5, SS6 (and SS2, loam 10 %, for comparison) and their chains, from the saved states only. A description:
no gate and no outcome word. Reads only; writes a JSON and one SVG figure per strip into OUT_DIR (never over files that
exist).

Conventions (§3.1): x along the base (a chain unit's x is its local x plus its saved offset x0); z from the domain's base,
normal to it; a column is every cell at one x, fill included (fill columns are marked); Phi = p + z sqrt(1 - S^2) - x S at a
cell centre, from the mesh's coordinates and the saved slope (never the model's gravity term). Per column: saturated zones
(maximal runs of p >= 0) with their bounds (linear interpolation of p = 0 between centres; "base"; "reaches the top cell");
the base table (the upper bound of the zone holding the lowest cell, "resolved"; "column saturated" if that zone reaches the
top cell; with a dry lowest cell, z_ex = z1 + p1 / sqrt(1 - S^2), "extrapolated" if z_ex >= 0, else "below the base"); upper
zones; Phi_wt, Phi_low, Phi_mid (the centre nearest z = 1.5 m), Phi_top. Per plane and interval between saved states: the
gross flows and the net from the strip's cumulative series, and Phi_low and Phi_wt beside the plane at both ends with their
drop (upslope minus downslope); B2 per end in three classes (downslope higher, upslope higher, no drop). Per unit: width-weighted mean base tables (resolved; resolved or extrapolated) with what is
left out, and the change of soil water (pore and specific storage, without ponded water). Counts B1-B3 (§3.3) with the
thresholds 1e-3 L/m (no net flow) and 1e-6 m (no drop).
Usage: read_supp_b.py OUT_DIR"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import case  # noqa: E402
import slope_runs  # noqa: E402
import strip9  # noqa: E402
from model import Model  # noqa: E402

L = 1000.0
ROOT = slope_runs.ROOT
NET_MIN_L, DROP_MIN_M = 1e-3, 1e-6
PAIRS = (("SS4", "SC4"), ("SS5", "SC5"), ("SS6", "SC6"), ("SS2", "SC2"))
Z_MID, Z_TOP_M = 1.5, 3.0


def _cross(za, pa, zb, pb):
    """z where p = 0 between two centres, by linear interpolation."""
    return za + (0.0 - pa) * (zb - za) / (pb - pa)


def column(p, zc, S, x):
    c = np.sqrt(1.0 - S * S)
    n = len(p)
    wet = p >= 0.0
    zones, j = [], 0
    while j < n:
        if wet[j]:
            k = j
            while k + 1 < n and wet[k + 1]:
                k += 1
            lower = "base" if j == 0 else _cross(zc[j - 1], p[j - 1], zc[j], p[j])
            upper = "reaches the top cell" if k == n - 1 else _cross(zc[k], p[k], zc[k + 1], p[k + 1])
            zones.append(dict(cells=[int(j), int(k)], lower=lower, upper=upper))
            j = k + 1
        else:
            j += 1
    base = [z for z in zones if z["cells"][0] == 0]
    if base:
        z_wt, flag = (None, "column saturated") if base[0]["upper"] == "reaches the top cell" else (base[0]["upper"], "resolved")
    else:
        z_ex = zc[0] + p[0] / c
        z_wt, flag = (z_ex, "extrapolated") if z_ex >= 0.0 else (None, "below the base")
    phi = lambda i: float(p[i] + zc[i] * c - x * S)                          # noqa: E731
    mid = int(np.argmin(np.abs(np.asarray(zc) - Z_MID)))
    return dict(x=float(x), zones=zones, upper_zones=[z for z in zones if z["cells"][0] != 0], flag=flag,
                z_wt=None if z_wt is None else float(z_wt), phi_wt=None if z_wt is None else float(z_wt * c - x * S),
                phi_low=phi(0), phi_mid=phi(mid), phi_top=phi(n - 1))


def columns(p_cells, mesh, S, x0=0.0):
    """Every column of a mesh (unit or strip) from its cells' pressures, x = the mesh's x plus x0."""
    P = np.asarray(p_cells, float).reshape(mesh.nz, mesh.nx)
    return [column(P[:, i], mesh.zc, S, mesh.xc[i] + x0) for i in range(mesh.nx)]


def unit_mean(cols, dx):
    out = {}
    for name, ok in (("resolved", ("resolved",)), ("with_extrapolated", ("resolved", "extrapolated"))):
        w = [(float(d), c["z_wt"]) for c, d in zip(cols, dx) if c["flag"] in ok]
        left = {}
        for c, d in zip(cols, dx):
            if c["flag"] not in ok:
                left.setdefault(c["flag"], [0, 0.0])
                left[c["flag"]][0] += 1
                left[c["flag"]][1] += float(d)
        out[name] = dict(mean=(sum(a * b for a, b in w) / sum(a for a, _ in w)) if w else None, n=len(w),
                         width=sum(a for a, _ in w), left_out=left)
    return out


def b1_class(net_L, drop_m):
    if drop_m is None:
        return "unavailable"
    if abs(net_L) < NET_MIN_L or abs(drop_m) < DROP_MIN_M:
        return "neutral"
    return "agrees" if (net_L > 0) == (drop_m > 0) else "disagrees"


def b2_class(drop_m):
    """B2 per end, with the registered threshold (a drop under 1e-6 m in size is "no drop"); the drop is upslope minus
    downslope."""
    if abs(drop_m) < DROP_MIN_M:
        return "no drop"
    return "downslope higher" if drop_m < 0 else "upslope higher"


def b2_row(net_L, drop_start, drop_end):
    return dict(start=b2_class(drop_start), end=b2_class(drop_end))


def b3(start_mean, state_means):
    if start_mean is None:
        return "unavailable"
    return dict(depth_at_start_m=Z_TOP_M - start_mean,
                rise_m={k: (None if v is None else v - start_mean) for k, v in state_means.items()})


def _states(d, names, u0):
    out = [("start", 0.0, u0)]
    for n in names:
        z = np.load(os.path.join(d, f"state_{n}.npz"))
        out.append((n, float(z["t"]), z["u"]))
    return out


def _storage_by(model, u, owner, n):
    pore, ss = model.storage(u[:model.nc])
    return np.bincount(owner, weights=pore + ss, minlength=n)


def read_strip(code):
    d = os.path.join(ROOT, slope_runs.read_name(code))
    st = json.load(open(os.path.join(d, "settings.json")))
    sm = strip9.StripMesh(case.make_mesh(st["unit_mesh"]), st["n_units"])
    S = float(st["slope"])
    model = Model(sm, st["soil"], True, st["mode"], st["eps"], slope=S, sheet_slope=st["sheet_slope"])
    names = [ph[0] for ph in st["phases"]]
    states = _states(d, names, case.initial_state(model))
    nxu, n = sm.nxu, sm.n_units
    owner = np.tile(np.arange(sm.nx), sm.nz) // nxu
    fill_cols = set(int(i) for k in range(n) for i in sm.fill_cols(k))
    ser = np.load(os.path.join(d, "series.npz"))
    stor0 = _storage_by(model, states[0][2], owner, n)
    per_state = []
    for name, t, u in states:
        cols = columns(u[:sm.ncell], sm, S)
        for i in fill_cols:
            cols[i]["fill"] = True
        if name == "start":
            pos = neg = np.zeros(n + 1)
        else:
            i = int(np.argmin(np.abs(ser["t"] - t)))
            if abs(ser["t"][i] - t) > 1e-9:
                raise ValueError(f"{code}: no series row at the state {name} (t = {t})")
            pos, neg = ser["plane_sub_pos"][i], ser["plane_sub_neg"][i]
        units = [dict(unit=k + 1, **unit_mean(cols[k * nxu:(k + 1) * nxu], sm.dx[k * nxu:(k + 1) * nxu]),
                      soil_water_change_L=float(L * (_storage_by(model, u, owner, n)[k] - stor0[k]))) for k in range(n)]
        per_state.append(dict(name=name, t=t, columns=cols, units=units, pos=np.asarray(pos), neg=np.asarray(neg)))
    return dict(code=code, dir=d, slope=S, soil=st["soil"], nxu=nxu, n=n, xc=list(map(float, sm.xc)), states=per_state)


def read_chain(code, n=9):
    d = os.path.join(ROOT, slope_runs.read_name(code))
    units = []
    for k in range(1, n + 1):
        ud = os.path.join(d, f"u{k}")
        st = json.load(open(os.path.join(ud, "settings.json")))
        m = case.make_mesh(st["mesh"])
        S, x0 = float(st["slope"]), float(st["x0"])
        model = Model(m, st["soil"], True, st["mode"], st["eps"], slope=S, sheet_slope=st["sheet_slope"])
        names = [ph[0] for ph in st["phases"]]
        states = _states(ud, names, case.initial_state(model, x0))
        owner = np.zeros(m.ncell, int)
        stor0 = _storage_by(model, states[0][2], owner, 1)[0]
        per = []
        fill_cols = set(int(i) for i in m.fill_cols())
        for name, t, u in states:
            cols = columns(u[:m.ncell], m, S, x0)
            for i in fill_cols:                                       # marked as the strip's are (§3.1)
                cols[i]["fill"] = True
            per.append(dict(name=name, t=t, columns=cols, mean=unit_mean(cols, m.dx),
                            soil_water_change_L=float(L * (_storage_by(model, u, owner, 1)[0] - stor0))))
        units.append(dict(unit=k, x0=x0, states=per))
    return dict(code=code, dir=d, units=units)


def planes(strip):
    """Per plane (x = 1 .. 8 m) and interval between consecutive saved states, and the whole event: gross flows and net
    [L/m]; at each end Phi_low and Phi_wt beside the plane and their drop; B1's classes and B2's rows."""
    nxu, states = strip["nxu"], strip["states"]
    pairs = [(states[i], states[i + 1]) for i in range(len(states) - 1)] + [(states[0], states[-1])]
    rows = []
    for a, b in pairs:
        whole = a is states[0] and b is states[-1] and len(states) > 2
        for k in range(1, strip["n"]):
            gp, gn = L * (b["pos"][k] - a["pos"][k]), L * (b["neg"][k] - a["neg"][k])
            net = gp - gn
            ends = {}
            for tag, s in (("start", a), ("end", b)):
                up, down = s["columns"][k * nxu - 1], s["columns"][k * nxu]
                d_low = up["phi_low"] - down["phi_low"]
                both = up["flag"] in ("resolved", "extrapolated") and down["flag"] in ("resolved", "extrapolated")
                d_wt = (up["phi_wt"] - down["phi_wt"]) if both else None
                ext = both and "extrapolated" in (up["flag"], down["flag"])
                ends[tag] = dict(phi_low_up=up["phi_low"], phi_low_down=down["phi_low"], drop_low=d_low,
                                 phi_wt_up=up["phi_wt"], flag_up=up["flag"], phi_wt_down=down["phi_wt"], flag_down=down["flag"],
                                 drop_wt=d_wt, wt_extrapolated=bool(ext), b1_low=b1_class(net, d_low), b1_wt=b1_class(net, d_wt))
            row = dict(plane=k, interval=f"{a['name']} -> {b['name']}", whole_event=bool(whole), gross_pos_L=gp, gross_neg_L=gn,
                       net_L=net, ends=ends)
            if net < -NET_MIN_L:
                row["b2"] = b2_row(net, ends["start"]["drop_low"], ends["end"]["drop_low"])
            rows.append(row)
    return rows


def counts(rows):
    b1 = dict(low={}, wt_resolved={}, wt_with_extrapolated={}, wt_unavailable={})
    both_low, both_wt = [], []
    for r in rows:
        if r["whole_event"]:
            continue
        for tag in ("start", "end"):
            e = r["ends"][tag]
            b1["low"][e["b1_low"]] = b1["low"].get(e["b1_low"], 0) + 1
            box = ("wt_unavailable" if e["b1_wt"] == "unavailable" else
                   "wt_with_extrapolated" if e["wt_extrapolated"] else "wt_resolved")    # resolved: both sides resolved
            b1[box][e["b1_wt"]] = b1[box].get(e["b1_wt"], 0) + 1
        if all(r["ends"][t]["b1_low"] == "disagrees" for t in ("start", "end")):
            both_low.append(dict(plane=r["plane"], interval=r["interval"], net_L=r["net_L"]))
        if all(r["ends"][t]["b1_wt"] == "disagrees" for t in ("start", "end")):
            both_wt.append(dict(plane=r["plane"], interval=r["interval"], net_L=r["net_L"]))
    whole = {r["plane"]: r["net_L"] for r in rows if r["whole_event"]}
    b2 = [dict(plane=r["plane"], interval=r["interval"], net_L=r["net_L"], whole_event_net_L=whole.get(r["plane"]), **r["b2"])
          for r in rows if "b2" in r and not r["whole_event"]]
    return dict(b1=b1, b1_disagree_both_ends_low=both_low, b1_disagree_both_ends_wt=both_wt, b2=b2)


def b3_all(strip, chain):
    out = dict(strip=[], chain=[])
    for k in range(strip["n"]):
        rec = {}
        for name in ("resolved", "with_extrapolated"):
            s0 = strip["states"][0]["units"][k][name]["mean"]
            rec[name] = b3(s0, {s["name"]: s["units"][k][name]["mean"] for s in strip["states"][1:]})
        out["strip"].append(dict(unit=k + 1, **rec))
    for u in chain["units"]:
        rec = {}
        for name in ("resolved", "with_extrapolated"):
            s0 = u["states"][0]["mean"][name]["mean"]
            rec[name] = b3(s0, {s["name"]: s["mean"][name]["mean"] for s in u["states"][1:]})
        out["chain"].append(dict(unit=u["unit"], **rec))
    return out


COLORS = ("#1b4f72", "#b03a2e", "#1e8449", "#7d3c98", "#b9770e", "#566573")


def figure(strip, chain, path):
    """Phi_low (lines; the chain's dashed) and Phi_wt (the strip's circles, the chain's squares; filled resolved, hollow
    extrapolated) against x at each state."""
    W, H, ml, mr, mt, mb = 900, 520, 70, 170, 40, 50
    pts = []
    for s in strip["states"]:
        pts += [c["phi_low"] for c in s["columns"]] + [c["phi_wt"] for c in s["columns"] if c["phi_wt"] is not None]
    for u in chain["units"]:
        for s in u["states"]:
            pts += [c["phi_low"] for c in s["columns"]]
    lo, hi = min(pts), max(pts)
    pad = 0.05 * (hi - lo or 1.0)
    lo, hi = lo - pad, hi + pad
    X = lambda x: ml + (W - ml - mr) * x / 9.0                                     # noqa: E731
    Y = lambda y: mt + (H - mt - mb) * (hi - y) / (hi - lo)                        # noqa: E731
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" font-family="sans-serif" font-size="12">',
           f'<rect x="0" y="0" width="{W}" height="{H}" fill="white"/>',
           f'<text x="{ml}" y="22" font-size="14">{strip["code"]} ({strip["soil"]}, S = {strip["slope"]:g}): Φ_low (lines; chain '
           f'dashed) and Φ_wt (circles strip, squares chain; hollow = extrapolated) against x</text>',
           f'<line x1="{ml}" y1="{H - mb}" x2="{W - mr}" y2="{H - mb}" stroke="black"/>',
           f'<line x1="{ml}" y1="{mt}" x2="{ml}" y2="{H - mb}" stroke="black"/>']
    for xv in range(10):
        out.append(f'<line x1="{X(xv):.1f}" y1="{H - mb}" x2="{X(xv):.1f}" y2="{H - mb + 5}" stroke="black"/>'
                   f'<text x="{X(xv):.1f}" y="{H - mb + 18}" text-anchor="middle">{xv}</text>')
    for i in range(6):
        yv = lo + (hi - lo) * i / 5
        out.append(f'<line x1="{ml - 5}" y1="{Y(yv):.1f}" x2="{ml}" y2="{Y(yv):.1f}" stroke="black"/>'
                   f'<text x="{ml - 8}" y="{Y(yv) + 4:.1f}" text-anchor="end">{yv:.3f}</text>')
    out.append(f'<text x="{(ml + W - mr) / 2:.0f}" y="{H - 12}" text-anchor="middle">x along the base [m]</text>'
               f'<text x="16" y="{(mt + H - mb) / 2:.0f}" transform="rotate(-90 16 {(mt + H - mb) / 2:.0f})" text-anchor="middle">Φ [m]</text>')
    for si, s in enumerate(strip["states"]):
        col = COLORS[si % len(COLORS)]
        line = " ".join(f"{X(c['x']):.1f},{Y(c['phi_low']):.1f}" for c in s["columns"])
        out.append(f'<polyline points="{line}" fill="none" stroke="{col}" stroke-width="1.5"/>')
        for c in s["columns"]:
            if c["phi_wt"] is not None:
                fill = col if c["flag"] == "resolved" else "white"
                out.append(f'<circle class="strip-wt" cx="{X(c["x"]):.1f}" cy="{Y(c["phi_wt"]):.1f}" r="1.8" fill="{fill}" '
                           f'stroke="{col}" stroke-width="0.8"/>')
        for u in chain["units"]:
            cs = [st for st in u["states"] if st["name"] == s["name"]]
            if cs:
                line = " ".join(f"{X(c['x']):.1f},{Y(c['phi_low']):.1f}" for c in cs[0]["columns"])
                out.append(f'<polyline points="{line}" fill="none" stroke="{col}" stroke-width="1" stroke-dasharray="4 3"/>')
                for c in cs[0]["columns"]:                              # the chain's Phi_wt: squares (hollow: extrapolated)
                    if c["phi_wt"] is not None:
                        fill = col if c["flag"] == "resolved" else "white"
                        out.append(f'<rect class="chain-wt" x="{X(c["x"]) - 1.6:.1f}" y="{Y(c["phi_wt"]) - 1.6:.1f}" width="3.2" '
                                   f'height="3.2" fill="{fill}" stroke="{col}" stroke-width="0.8"/>')
        out.append(f'<line x1="{W - mr + 15}" y1="{mt + 18 * si}" x2="{W - mr + 40}" y2="{mt + 18 * si}" stroke="{col}" stroke-width="2"/>'
                   f'<text x="{W - mr + 45}" y="{mt + 18 * si + 4}">{s["name"]} (t = {s["t"]:g} d)</text>')
    out.append("</svg>")
    open(path, "w").write("\n".join(out))


def _strip_json(strip):
    return dict({k: v for k, v in strip.items() if k != "states"},
                states=[dict(name=s["name"], t=s["t"], units=s["units"], columns=s["columns"]) for s in strip["states"]])


def main(out_dir):
    out = os.path.join(out_dir, "read_supp_b.json")
    if os.path.exists(out):
        raise SystemExit(f"{out} exists: a written result is not rewritten")
    os.makedirs(out_dir, exist_ok=True)
    res = {}
    for s_code, c_code in PAIRS:
        strip, chain = read_strip(s_code), read_chain(c_code)
        rows = planes(strip)
        fig = os.path.join(out_dir, f"fig_{s_code}.svg")
        if os.path.exists(fig):
            raise SystemExit(f"{fig} exists")
        figure(strip, chain, fig)
        res[s_code] = dict(strip=_strip_json(strip), chain=chain, planes=rows, counts=counts(rows), b3=b3_all(strip, chain),
                           figure=os.path.basename(fig))
    json.dump(res, open(out, "w"), default=float)
    for k, v in res.items():
        print(k, "B1 (Phi_low):", v["counts"]["b1"]["low"], "| B2 rows:", len(v["counts"]["b2"]))
    return res


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(sys.argv[1])
