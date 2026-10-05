#!/usr/bin/env python3
"""W4b-1i (docs/plans/2026-10-04-W4b-1i-early-storm-deficit-prereg.md): the early-storm deficit by region and pathway.

    ctl   the represented controls re-run with velocity output on their archived schedules (prereg §7 deviation 1; G-ctl)
          -> ~/parflow-runs/w4b1i/ctl_<level>/, W4b1i_ctl_<level>.json
    E     each run's net surface intake by region (the footprint FP, the rest OUT), one owner per face, at the common
          times; the paired represented - resolved split; the readings -> W4b1i_E.json
    W4b1i_summary   the gates, readings and registered predictions -> W4b1i_gates.json

The resolved side is the dense amp864 / base reference (~/parflow-runs/w4b1g/T_dense, read only); the represented side
is W4b-1h's D m26 runs (~/parflow-runs/w4b1h/D_m26_<lv>{,_ctl}, read only) and the control reruns' faces. A JSON once
written is not rewritten; a rerun directory is fresh (an existing one is moved aside).

    PARFLOW_DIR=~/parflow/install .venv/bin/python parflow/cases/w4b1i.py --stage ctl,E,W4b1i_summary --out ~/parflow-runs/w4b1i
"""
import argparse
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "network")))

import w4b1f_loam as fl                                            # noqa: E402  (the W4b-1f meters)
import w4b1g as g                                                  # noqa: E402  (the dense reference, the paired parts)
import w4b1h as h                                                  # noqa: E402  (M26, the represented frames, the lanes split)

PREREG = "docs/plans/2026-10-04-W4b-1i-early-storm-deficit-prereg.md"
OUT = os.path.expanduser("~/parflow-runs/w4b1i")
OUT_1H, OUT_1G = h.OUT, h.OUT_1G
L = fl.L
LEVELS = tuple(h.LEVELS)
T_COMMON = (0.0495, 0.1005, 0.129, 0.1995, 0.6)                   # prereg §2: dense frames 33, 67, 86, 133, 400
DENSE_FRAMES = (33, 67, 86, 133, 400)
T_STAR = 0.129
SHARE = 0.75                                                       # the readings' share threshold
G_CLOSE_REL = 0.1                                                  # G-close: |dI_FP + dI_OUT - D_all| <= 0.1 |D_all|
MIN_D, MIN_OUT, MIN_STORE = 10 * L, 5 * L, 10 * L                  # the readings' readability floors
BANDS = {"6-14": list(range(6, 15)), "0-5": list(range(0, 6))}     # below the top layer (16 layers on both sides)


def _save_json(out, name, entry):
    return g._save_json(out, name, entry)


def _load_json(out, name):
    return g._load_json(out, name)


# ======================================================================================================================
# The regions and their faces (prereg §1, §2)
# ======================================================================================================================
def rep_fp_box():
    """The represented footprint: the sump column over the fill's rows 0-20, every layer."""
    w = h._w()
    return (0, h.PAD_FOOT_ROWS - 1, w.SUMP_COL, w.SUMP_COL)


RES_FP_BOX = fl.FILL_BOX                                           # rows 0-20, columns 22-25, every layer


def region_masks(shape, box):
    fp = fl.box_mask(shape, box)
    return dict(FP=fp, OUT=~fp)


def region_faces(velx, vely, velz, box, dx, dy, dz, dzs):
    """One frame's rates [m^3/d] by owner. L_FP: out of the box (FP -> OUT) through its interior faces, per layer and split
    side / end (a face on the domain boundary is not interior). B_FP / B_OUT: out of the domain through its outer faces
    (the sides and the bottom; not the land surface), owned by the region of the cell inside. surf_FP / surf_dom: the
    printed land-surface intake (+ = in). cut_FP: down through the face below FP's top layer."""
    nz, ny, nx = velz.shape[0] - 1, velz.shape[1], velz.shape[2]
    r0, r1, c0, c1 = box
    fr = fl.face_rates(velx, vely, velz, box, dx, dy, dz, dzs)
    on_bnd = dict(side_lo=(c0 == 0), side_hi=(c1 + 1 == nx), end_lo=(r0 == 0), end_hi=(r1 + 1 == ny))
    lay = {p: fr[p].sum(axis=1) for p in fl.WALLS}
    zero = np.zeros(nz)
    side = sum((lay[p] for p in ("side_lo", "side_hi") if not on_bnd[p]), zero)
    end = sum((lay[p] for p in ("end_lo", "end_hi") if not on_bnd[p]), zero)
    b_fp = float(sum(lay[p].sum() for p in fl.WALLS if on_bnd[p]) + fr["bottom"].sum())
    dom = fl.face_rates(velx, vely, velz, (0, ny - 1, 0, nx - 1), dx, dy, dz, dzs)
    b_dom = float(sum(dom[p].sum() for p in fl.WALLS) + dom["bottom"].sum())
    return dict(L_FP=float((side + end).sum()), L_FP_layers=side + end, L_FP_side_layers=side, L_FP_end_layers=end,
                B_FP=b_fp, B_OUT=b_dom - b_fp, surf_FP=float(fr["top_in"].sum()), surf_dom=float(dom["top_in"].sum()),
                cut_FP=float((-velz[nz - 1, r0:r1 + 1, c0:c1 + 1] * dx * dy).sum()))


def cumulate(t, rates):
    """The trapezoid's running integral of per-frame rates (scalars or arrays); a frame with no velocity (None) takes the
    next frame's rates (A2's initial rule)."""
    rates = list(rates)
    for i in reversed(range(len(rates))):
        if rates[i] is None:
            if i + 1 >= len(rates) or rates[i + 1] is None:
                raise ValueError(f"frame {i}: no velocity field and no later frame to take it from")
            rates[i] = rates[i + 1]
    y = np.asarray(rates, float)
    w = 0.5 * np.diff(np.asarray(t, float))
    inc = (w.reshape((-1,) + (1,) * (y.ndim - 1)) * (y[1:] + y[:-1]))
    return np.concatenate([np.zeros((1,) + y.shape[1:]), np.cumsum(inc, axis=0)])


def interp_at(t, y, tq):
    return float(np.interp(tq, np.asarray(t, float), np.asarray(y, float)))


def region_intake(ser, net=None):
    """Prereg §1's identity on cumulative series (index 0 = t0) [m^3]: I_FP = d(S + pond)_FP [+ dV + d(pending)] + L + B_FP
    [+ exchange + outlet]; I_OUT = d(S + pond)_OUT - L + B_OUT [- the sources placed in OUT]; supply_OUT = L [+ the
    sources placed in OUT] (what OUT receives across the interior)."""
    d = lambda y: np.asarray(y, float) - np.asarray(y, float)[0]
    dS_FP = d(ser["S_FP"]) + d(ser["pond_FP"])
    dS_OUT = d(ser["S_OUT"]) + d(ser["pond_OUT"])
    X_FP = np.zeros_like(dS_FP)
    src_OUT = np.zeros_like(dS_FP)
    if net is not None:
        dS_FP = dS_FP + d(net["V"]) + d(net["pending"])
        X_FP = np.asarray(net["exchange"], float) + np.asarray(net["outlet"], float)
        src_OUT = np.asarray(net["src_OUT"], float)
    Lc = np.asarray(ser["L_cum"], float)
    return dict(I_FP=dS_FP + Lc + np.asarray(ser["B_FP_cum"], float) + X_FP, I_OUT=dS_OUT - Lc + np.asarray(ser["B_OUT_cum"], float) - src_OUT,
                dS_FP=dS_FP, dS_OUT=dS_OUT, supply_OUT=Lc + src_OUT)


def cum_books(z, ledger):
    """The network's books cumulated to every chunk end (index 0 = t0) [m^3], as w4b1e_timing.books defines them: the
    chunk's capture = the next chunk's delivery (the ledger's pending for the last); pending after the chunk = its capture."""
    times = np.asarray(z["times"], float)
    dts = np.diff(times)
    deliv = np.asarray(z["network_inflow"], float)[1:]
    cap = np.append(deliv[1:], float(ledger["pending"]))
    ex = np.asarray(z["exchange_rate"], float)[1:] * dts
    ew = np.asarray(z["exchange_wet"], float)[1:] * dts
    ed = np.asarray(z["exchange_dry"], float)[1:] * dts
    ret = (np.asarray(z["return_seg"], float)[1:] * dts[:, None]).sum(axis=1)
    c0 = lambda y: np.concatenate([[0.0], np.cumsum(y)])
    return dict(t=times, captured=c0(cap), delivered=c0(deliv), pending=np.concatenate([[float(ledger.get("pending0", 0.0))], cap]),
                exchange=c0(ex), exchange_wet=c0(ew), exchange_dry=c0(ed), return_=c0(ret), outlet=c0(np.asarray(z["outlet_vol"], float)[1:]),
                spill=c0(np.asarray(z["spill"], float)[1:]), V=np.asarray(z["V_seg"], float).sum(axis=1), V_seg=np.asarray(z["V_seg"], float))


# ======================================================================================================================
# The readings' rules (prereg §1)
# ======================================================================================================================
def _ratio(a, b):
    return None if b == 0 else a / b


def where_reading(dI_fp, dI_out, share=SHARE):
    tot = dI_fp + dI_out
    s_fp, s_out = _ratio(dI_fp, tot), _ratio(dI_out, tot)
    v = "not readable" if s_out is None else ("outside" if s_out >= share else ("footprint" if s_fp >= share else "shared"))
    return dict(dI_FP=dI_fp, dI_OUT=dI_out, s_FP=s_fp, s_OUT=s_out, verdict=v)


def out_reading(dI_out, dS_out, dSup, share=SHARE):
    """dI_OUT = dS_OUT - dSup (+ the boundary): 'displacement' iff -dSup / dI_OUT >= share, 'outside storage' iff
    dS_OUT / dI_OUT >= share, 'mixed' otherwise."""
    lat, st = _ratio(-dSup, dI_out), _ratio(dS_out, dI_out)
    v = "not readable" if lat is None else ("displacement" if lat >= share else ("outside storage" if st >= share else "mixed"))
    return dict(dI_OUT=dI_out, dS_OUT=dS_out, dSupply_OUT=dSup, lateral_share=lat, storage_share=st, verdict=v)


def store_reading(dS_fp, dS_out, share=SHARE):
    s = _ratio(dS_fp, dS_fp + dS_out)
    v = "not readable" if s is None else ("footprint storage" if s >= share else ("outside storage" if s <= 1.0 - share else "shared"))
    return dict(dS_FP=dS_fp, dS_OUT=dS_out, s_store=s, verdict=v)


STOP_GATES = ("G_ctl", "G_parts", "G_books", "G_src", "G_walls")      # prereg §3 'the stage stops'; §7 deviation 1 (G-ctl)


def stop_gates(gates):
    """The failed stop gates, named gate:key (review 2026-10-05 §6: enforced before any reading)."""
    bad = []
    for k in STOP_GATES:
        v = gates.get(k)
        if v is None:
            continue
        if k == "G_walls":
            bad += [] if v["passes"] else [k]
            continue
        bad += [f"{k}:{sub}" for sub, x in v.items() if not (x["passes"] if isinstance(x, dict) else x)]
    return bad


# ======================================================================================================================
# The represented controls' reruns (prereg §7 deviation 1)
# ======================================================================================================================
def _ctl_cfg():
    from dataclasses import replace
    w = h._w()
    cfg = h.m26_cfg("pad")
    return replace(w.box("pad", cfg.soil, cfg.dx, sumps=False, liner=True, skin=(cfg.thick[0] < 0.01)), velocities=True)


def ctl_identity(arch_wd, new_wd):
    """G-ctl: the rerun against the archived control -- states at every chunk end, the lanes, the chunk count."""
    a, b = fl.RepresentedRun(arch_wd, "control.npz"), fl.RepresentedRun(new_wd, "control.npz")
    if a.times.size != b.times.size or not np.array_equal(a.times, b.times):
        return dict(passes=False, reason="times differ")
    dp = ds = 0.0
    for i in range(a.times.size):
        pa, sa = a.state(i)
        pb, sb = b.state(i)
        dp, ds = max(dp, float(np.abs(pa - pb).max())), max(ds, float(np.abs(sa - sb).max()))
    dl = max(float(np.abs(np.asarray(a.z[k]) - np.asarray(b.z[k])).max()) for k in ("lane_gap", "lane_all"))
    return dict(max_dp=dp, max_ds=ds, max_dlane=dl, passes=bool(dp <= 1e-10 and ds <= 1e-12 and dl <= 1e-12))


def stage_ctl(out, levels=LEVELS, log=print):
    import w4b1dd_diag as dd
    w = h._w()
    for lv in levels:
        name = f"W4b1i_ctl_{lv}"
        if _load_json(out, name) is not None:
            continue
        arch = os.path.join(OUT_1H, f"D_m26_{lv}_ctl")
        times = np.asarray(fl._npz(os.path.join(arch, "control.npz"))["times"], float)
        tag = f"ctl_{lv}"
        dd._fresh_dir(out, tag)
        t0 = time.perf_counter()
        r = w.run_control(_ctl_cfg(), "pad", w.fresh(os.path.join(out, tag)), times, log=log)
        ident = ctl_identity(arch, os.path.join(out, tag))
        G = dict(chunks=bool(r["chunks"] == times.size - 1), no_retries=bool(r["retried"] == 0), schedule=bool(r["schedule_identity"]), **ident)
        G["passes"] = bool(G["chunks"] and G["no_retries"] and G["schedule"] and ident["passes"])
        res = dict(prereg=PREREG, level=lv, archived=arch, wall_s=time.perf_counter() - t0, run={k: v for k, v in r.items() if not isinstance(v, (list, dict))},
                   G_ctl=G)
        _save_json(out, name, res)
        log(f"  ctl {lv}: {r['chunks']} chunks, retried {r['retried']}, max |dp| {ident.get('max_dp')}, max |dS| {ident.get('max_ds')}, "
            f"max |dlane| {ident.get('max_dlane')}; G-ctl {G['passes']}; {res['wall_s']:.0f} s")
        if not G["passes"]:
            raise SystemExit(f"G-ctl fails at {lv}: stop (prereg §7 deviation 1)")


# ======================================================================================================================
# The per-frame series
# ======================================================================================================================
def _frame_terms(f, box, geom, masks, nz):
    """Storage parts and, when the frame carries velocities, the face rates."""
    st = {k: fl.storage(f["press"], f["satur"], geom["por"], geom["ss"], geom["vol"], m) for k, m in masks.items()}
    top = masks["FP"].copy()
    top[:nz - 1] = False
    st["S_FP_top"] = fl.storage(f["press"], f["satur"], geom["por"], geom["ss"], geom["vol"], top)
    st["pond_FP"] = fl.pond_volume(f["press"], geom["dx"], geom["dy"], masks["FP"][nz - 1])
    st["pond_OUT"] = fl.pond_volume(f["press"], geom["dx"], geom["dy"], masks["OUT"][nz - 1])
    ok = bool(np.any(f["velx"]) or np.any(f["vely"]) or np.any(f["velz"]))
    rf = region_faces(f["velx"], f["vely"], f["velz"], box, geom["dx"], geom["dy"], geom["dz"], geom["dzs"]) if ok else None
    return st, rf


def build_series(frames, box, geom, src_masks=None):
    """Cumulative series over a run's frames (index 0 = t0): storages (absolute), the face integrals (trapezoid, A2's
    initial rule) and, for a coupled run, the source integrals (piecewise constant per chunk; frame i + 1 carries chunk i's)."""
    t, sts, rfs, srcs = [], [], [], []
    masks = shape = nz = None
    for f in frames:
        if masks is None:
            shape = f["press"].shape
            nz = shape[0]
            masks = region_masks(shape, box)
        st, rf = _frame_terms(f, box, geom, masks, nz)
        t.append(float(f["t"]))
        sts.append(st)
        rfs.append(rf)
        if src_masks is not None:
            s = f.get("src")
            srcs.append({k: (float((s * geom["vol"])[m].sum()) if s is not None else 0.0) for k, m in src_masks.items()})
    t = np.array(t)
    ser = dict(t=t, S_FP=np.array([s["FP"] for s in sts]), S_OUT=np.array([s["OUT"] for s in sts]), S_FP_top=np.array([s["S_FP_top"] for s in sts]),
               pond_FP=np.array([s["pond_FP"] for s in sts]), pond_OUT=np.array([s["pond_OUT"] for s in sts]))
    for k in ("L_FP", "B_FP", "B_OUT", "surf_FP", "surf_dom", "cut_FP"):
        ser[{"L_FP": "L_cum", "B_FP": "B_FP_cum", "B_OUT": "B_OUT_cum"}.get(k, k + "_cum")] = cumulate(t, [None if r is None else r[k] for r in rfs])
    for k in ("L_FP_layers", "L_FP_side_layers", "L_FP_end_layers"):
        ser[k + "_cum"] = cumulate(t, [None if r is None else r[k] for r in rfs])
    if src_masks is not None:
        dts = np.diff(t)
        for k in src_masks:
            r = np.array([s[k] for s in srcs[1:]])
            ser[f"src_{k}_cum"] = np.concatenate([[0.0], np.cumsum(r * dts)])
    return ser


def resolved_frames(tag):
    run = fl.ResolvedRun(tag, os.path.join(OUT_1G, "T_dense", "runs"), name=g._dense_name(tag))
    f0 = run.frame("storm", 0, False)
    return run, run.geom(f0["press"]), (run.frame("storm", i) for i in range(run.nframes["storm"]))


def represented_frames(wd, npz_name, vel_wd=None, with_src=False):
    """A represented run's chunk-end frames streamed: states from `wd`, the booked attempt's chunk-end faces from `vel_wd`
    (the control reruns; default `wd`), the source fields with `with_src`."""
    rr = fl.RepresentedRun(wd, npz_name)
    rv = fl.RepresentedRun(vel_wd, npz_name) if vel_wd else rr

    def gen():
        for i in range(rr.times.size):
            p, s = rr.state(i)
            f = dict(t=float(rr.times[i]), press=p, satur=s)
            if i == 0:
                f.update(velx=np.zeros((rr.nz, rr.ny, rr.nx + 1)), vely=np.zeros((rr.nz, rr.ny + 1, rr.nx)), velz=np.zeros((rr.nz + 1, rr.ny, rr.nx)))
            else:
                pv = rv.state(i)[0] if vel_wd else p
                pre = h._accepted_prefix(rv.wd, i - 1, pv)
                f.update(velx=fl._read_pfb(f"{pre}.velx.00001.pfb"), vely=fl._read_pfb(f"{pre}.vely.00001.pfb"), velz=fl._read_pfb(f"{pre}.velz.00001.pfb"))
                if with_src:
                    f["src"] = h._src_of(pre)
            yield f
    return rr, h._rep_geom(rr), gen()


# ======================================================================================================================
# Stage E
# ======================================================================================================================
def _at(ser, tq, keys):
    return {k: (interp_at(ser["t"], ser[k], tq) if np.ndim(ser[k]) == 1 else np.array([interp_at(ser["t"], ser[k][:, j], tq) for j in range(ser[k].shape[1])]).tolist())
            for k in keys}


def _bands(layers_cum_at, nz):
    lay = np.asarray(layers_cum_at, float)
    return dict(top=float(lay[nz - 1]), **{b: float(lay[idx].sum()) for b, idx in BANDS.items()})


def _side(ser, I, tq, nz, net=None):
    """One run's values at tq [m^3]."""
    d = _at(ser, tq, ("S_FP", "S_OUT", "S_FP_top", "pond_FP", "pond_OUT", "L_cum", "B_FP_cum", "B_OUT_cum", "surf_FP_cum", "surf_dom_cum", "cut_FP_cum"))
    for k in ("I_FP", "I_OUT", "dS_FP", "dS_OUT", "supply_OUT"):
        d[k] = interp_at(ser["t"], I[k], tq)
    for k in ("L_FP_side_layers_cum", "L_FP_end_layers_cum"):
        d[k.replace("_layers_cum", "")] = _bands(_at(ser, tq, (k,))[k], nz)
    for k in [q for q in ser if q.startswith("src_")]:
        d[k] = interp_at(ser["t"], ser[k], tq)
    for k in ("S_FP", "S_OUT", "S_FP_top", "pond_FP", "pond_OUT"):
        d[k] -= float(ser[k][0])
    if net is not None:
        for k in ("captured", "delivered", "pending", "exchange", "exchange_wet", "exchange_dry", "return_", "outlet", "spill"):
            d[k] = interp_at(net["t"], net[k], tq)
        d["V"] = interp_at(net["t"], net["V"], tq) - float(net["V"][0])
    i = int(np.searchsorted(ser["t"], tq))
    d["nearest_offset_d"] = float(min(abs(ser["t"][max(i - 1, 0)] - tq), abs(ser["t"][min(i, ser["t"].size - 1)] - tq)))
    return d


def _paired(rep, res, key):
    return (rep["f"][key] - rep["c"][key]) - (res["f"][key] - res["c"][key])


def _readings(rep, res, lanes):
    dI_fp, dI_out = _paired(rep, res, "I_FP"), _paired(rep, res, "I_OUT")
    dS_fp, dS_out, dSup = _paired(rep, res, "dS_FP"), _paired(rep, res, "dS_OUT"), _paired(rep, res, "supply_OUT")
    dB_out = _paired(rep, res, "B_OUT_cum")
    D = lanes["all"]["discrepancy"]
    close = dict(sum=dI_fp + dI_out, D_all=D, diff=dI_fp + dI_out - D, passes=bool(abs(dI_fp + dI_out - D) <= G_CLOSE_REL * abs(D)))
    r = dict(G_close=close, dB_OUT=dB_out)
    readable = dict(where=bool(close["passes"] and abs(D) >= MIN_D), out=bool(abs(dI_out) >= MIN_OUT), store=bool(abs(dS_fp + dS_out) >= MIN_STORE))
    r["where"] = dict(where_reading(dI_fp, dI_out), readable=readable["where"])            # the rules guard their own ratios;
    r["out"] = dict(out_reading(dI_out, dS_out, dSup), readable=readable["out"])          # below a floor a ratio is report-only
    r["store"] = dict(store_reading(dS_fp, dS_out), readable=readable["store"])
    for k in ("where", "out", "store"):
        if not r[k]["readable"]:
            r[k]["verdict"] = "not readable"
    return r


def _event_times(ser, net=None):
    """Report-only: the represented network's first capture / spill / return / exchange (the chunk end), and when the
    footprint's storage (and the vessel's) first holds 50 % / 90 % of its rain-off value."""
    t = ser["t"]
    i6 = int(np.argmin(np.abs(t - fl.STORM)))
    fp = (ser["S_FP"] - ser["S_FP"][0]) + (ser["pond_FP"] - ser["pond_FP"][0])
    out = {}
    if net is not None:
        fp = fp + (net["V"] - net["V"][0]) + net["pending"]
        for k in ("captured", "spill", "return_", "exchange"):
            idx = np.flatnonzero(np.abs(net[k]) > 1e-12)
            out[f"first_{k}"] = float(net["t"][idx[0]]) if idx.size else None
        V = net["V"] - net["V"][0]
        for q in (0.5, 0.9):
            out[f"vessel_{int(q * 100)}pct"] = float(t[np.flatnonzero(V >= q * V[i6])[0]])
    for q in (0.5, 0.9):
        out[f"footprint_{int(q * 100)}pct"] = float(t[np.flatnonzero(fp >= q * fp[i6])[0]])
    return out


def _vessel_depth(net, S_eff):
    """Report-only (prereg §7 deviation 2): the vessel's L-weighted mean depth from each segment's own law h_of_V."""
    w = h._w()
    chain = w.chain(h.m26_cfg("pad"), "pad", S_eff, profile="discrete")[0]
    Ls = np.array([s.L for s in chain.segments])
    d = np.array([[s.h_of_V(v) for s, v in zip(chain.segments, row)] for row in net["V_seg"]])
    return (d * Ls).sum(axis=1) / Ls.sum()


def _fill_depth(frames_at, geom, box=RES_FP_BOX):
    """Report-only: the resolved fill's head (mean z + psi over its saturated cells) above the box's bottom."""
    r0, r1, c0, c1 = box
    bottom = float(np.mean(geom["zc"][0, r0:r1 + 1, c0:c1 + 1] - 0.5 * geom["dz"] * geom["dzs"][0]))
    out = {}
    for tq, f in frames_at.items():
        hd = fl.fill_head(f["press"], geom["zc"], box)
        out[tq] = None if hd is None else float(hd - bottom)
    return out


def stage_E(out, levels=LEVELS, log=print):
    """Stage E (prereg §2) -> W4b1i_E.json (written once)."""
    import w4b1e_timing as tm
    if _load_json(out, "W4b1i_E") is not None:
        raise SystemExit("W4b1i_E.json exists (immutable)")
    for lv in levels:
        c = _load_json(out, f"W4b1i_ctl_{lv}")
        if c is None or not c["G_ctl"]["passes"]:
            raise SystemExit(f"stage E needs G-ctl at {lv} (prereg §7 deviation 1)")
    t0 = time.perf_counter()
    res = dict(prereg=PREREG, T_COMMON=list(T_COMMON), T_STAR=T_STAR, resolved={}, represented={}, gates={})
    # ---- the resolved side: the dense amp864 (feature) and base (control)
    rs, geo_res = {}, None
    fill_frames = {}
    for lab, tag in (("f", "amp864"), ("c", "base")):
        run, geo, gen = resolved_frames(tag)
        geo_res = geo if lab == "f" else geo_res

        def keep(gen=gen, lab=lab):
            for f in gen:
                if lab == "f" and any(abs(f["t"] - tq) < 1e-9 for tq in T_COMMON):
                    fill_frames[round(f["t"], 6)] = dict(press=f["press"])
                yield f
        ser = build_series(keep(), RES_FP_BOX, geo)
        rs[lab] = (ser, region_intake(ser), run.nz)
        log(f"  E resolved {tag}: {ser['t'].size} frames to {ser['t'][-1]:.4f} d")
    res["resolved"] = {lab: {f"{tq:g}": _side(ser, I, tq, nz) for tq in T_COMMON} for lab, (ser, I, nz) in rs.items()}
    res["resolved"]["fill_depth"] = {f"{k:g}": v for k, v in _fill_depth(fill_frames, geo_res).items()}
    res["resolved"]["events"] = _event_times(rs["f"][0])
    # ---- G-parts / G-walls (resolved)
    RS = _load_json(OUT_1G, "W4b1g_review_storage")["resolved"]
    I2 = _load_json(OUT_1H, "W4b1h_I2")["resolved"]["storm"]
    gp = {}
    for lab, tag in (("f", "amp864"), ("c", "base")):
        v = res["resolved"][lab]["0.6"]
        ref = RS[tag]["rain_off"]
        gp[f"res_{tag}"] = bool(abs(v["S_FP"] - ref["fill"]) <= 1e-9 and abs(v["S_OUT"] - ref["outside"]) <= 1e-9
                                and abs(v["pond_FP"] + v["pond_OUT"] - ref["pond"]) <= 1e-9)
    ser_f = rs["f"][0]
    walls_I2 = I2["FT"]["walls"] + I2["FB"]["walls"]
    i6 = int(np.argmin(np.abs(ser_f["t"] - fl.STORM)))
    G_walls = dict(L_FP=float(ser_f["L_cum"][i6]), I2=walls_I2,
                   passes=bool(abs(float(ser_f["L_cum"][i6]) - walls_I2) <= 1e-9))
    res["gates"]["G_walls"] = G_walls
    bad = stop_gates(dict(G_parts=gp, G_walls=G_walls))
    if bad:
        raise SystemExit(f"stage E stops before any reading: {bad} (prereg §3)")
    # ---- the dense lanes
    Td = _load_json(OUT_1G, "W4b1g_Tdense")
    b, f = Td["runs"]["base"], Td["runs"]["amp864"]
    res_lanes = {k: ((b["edges"], b["lanes_cum"][k]), (f["edges"], f["lanes_cum"][k])) for k in ("gap", "all")}
    rain = lambda tq: g.RATE * min(tq, fl.STORM) * float(b["area"])
    res["resolved"]["closure"] = {lab: {f"{tq:g}": rain(tq) - interp_at(*((b if lab == "c" else f)["edges"], (b if lab == "c" else f)["lanes_cum"]["all"]), tq)
                                        - (res["resolved"][lab][f"{tq:g}"]["I_FP"] + res["resolved"][lab][f"{tq:g}"]["I_OUT"]) for tq in T_COMMON}
                                  for lab in ("f", "c")}
    # ---- the represented side, per level
    gb, gs = {}, {}
    DS = _load_json(OUT_1H, "W4b1h_D_storage")["runs"]
    for lv in levels:
        wd_f = os.path.join(OUT_1H, f"D_m26_{lv}")
        wd_c = os.path.join(OUT_1H, f"D_m26_{lv}_ctl")
        rr, geo, gen = represented_frames(wd_f, "coupled.npz", with_src=True)
        box = rep_fp_box()
        shape = (rr.nz, rr.ny, rr.nx)
        m = region_masks(shape, box)
        top = m["FP"].copy()
        top[:rr.nz - 1] = False
        src_masks = dict(OUT=m["OUT"], FP_top=top, FP_below=m["FP"] & ~top)
        ser_f = build_series(gen, box, geo, src_masks=src_masks)
        led = fl._json(rr.z, "coupler_ledger")
        net = cum_books(rr.z, led)
        net_I = dict(V=net["V"], pending=net["pending"], exchange=net["exchange"], outlet=net["outlet"], src_OUT=ser_f["src_OUT_cum"])
        I_f = region_intake(ser_f, net_I)
        rk, geo_c, gen_c = represented_frames(wd_c, "control.npz", vel_wd=os.path.join(out, f"ctl_{lv}"))
        ser_c = build_series(gen_c, box, geo_c)
        I_c = region_intake(ser_c)
        sides = dict(f={f"{tq:g}": _side(ser_f, I_f, tq, rr.nz, net) for tq in T_COMMON}, c={f"{tq:g}": _side(ser_c, I_c, tq, rk.nz) for tq in T_COMMON})
        # G-books, G-src, G-parts (represented)
        bk = tm.books(rr.z, led)["storm"]
        k6 = int(np.argmin(np.abs(net["t"] - fl.STORM)))
        gb[lv] = bool(all(abs(net[q][k6] - bk[q]) <= 1e-9 for q in ("captured", "delivered", "exchange", "return_", "spill"))
                      and abs(net["V"][k6] - net["V"][0] - bk["dS"]) <= 1e-9)
        src_fp = ser_f["src_FP_top_cum"][k6] + ser_f["src_FP_below_cum"][k6]
        gs[lv] = dict(src_OUT=float(ser_f["src_OUT_cum"][k6]), exchange=float(net["exchange"][k6]), src_FP=float(src_fp),
                      capture_net=float(-(net["captured"][k6] - net["return_"][k6])),
                      passes=bool(abs(ser_f["src_OUT_cum"][k6] - net["exchange"][k6]) <= 1e-8 and abs(src_fp + (net["captured"][k6] - net["return_"][k6])) <= 1e-8))
        ds = DS[f"m26_{lv}"]["sides"]
        okp = True
        for lab, I_ in (("f", I_f), ("c", I_c)):
            v, ref = sides[lab]["0.6"], ds[lab]["rain_off"]
            okp &= abs(v["S_FP"] - (ref["sealed"] + ref["sump_top"] + ref["tail"])) <= 1e-9 and abs(v["S_OUT"] - ref["outside"]) <= 1e-9
            okp &= abs(v["pond_FP"] + v["pond_OUT"] - ref["pond"]) <= 1e-9
            if lab == "f":
                okp &= abs(v["V"] + v["pending"] - ref["network"]) <= 1e-9
        gp[f"rep_{lv}"] = bool(okp)
        bad = stop_gates(dict(G_parts={f"rep_{lv}": gp[f"rep_{lv}"]}, G_books={lv: gb[lv]}, G_src={lv: gs[lv]}))
        if bad:
            raise SystemExit(f"stage E stops before {lv}'s readings: {bad} (prereg §3)")
        # lanes and the readings at every common time
        z, zc = rr.z, rk.z
        rep_lanes = {k: ((np.asarray(zc[f"lane_{k}"])[0], np.asarray(zc[f"lane_{k}"])[1]), (np.asarray(z[f"lane_{k}"])[0], np.asarray(z[f"lane_{k}"])[1]))
                     for k in ("gap", "all")}
        per_t = {}
        for tq in T_COMMON:
            key = f"{tq:g}"
            lanes = {k: h.paired_components(rep_lanes[k], res_lanes[k], tq) for k in ("gap", "all")}
            rd = _readings(dict(f=sides["f"][key], c=sides["c"][key]), dict(f=res["resolved"]["f"][key], c=res["resolved"]["c"][key]), lanes)
            per_t[key] = dict(lanes=lanes, readings=rd)
        closure = {lab: {f"{tq:g}": rain(tq) - interp_at(*(np.asarray((zc if lab == "c" else z)["lane_all"])[0:2]), tq)
                         - (sides[lab][f"{tq:g}"]["I_FP"] + sides[lab][f"{tq:g}"]["I_OUT"]) for tq in T_COMMON} for lab in ("f", "c")}
        S_eff = _load_json(OUT_1H, f"W4b1h_D_m26_{lv}")["M26"]["S_eff"]
        depth = _vessel_depth(net, S_eff)
        res["represented"][lv] = dict(sides=sides, per_time=per_t, closure=closure, events=_event_times(ser_f, net),
                                      vessel_depth={f"{tq:g}": interp_at(net["t"], depth, tq) for tq in T_COMMON})
        st = per_t[f"{T_STAR:g}"]
        log(f"  E {lv} @ {T_STAR} d: D_all {st['lanes']['all']['discrepancy'] / L:+.3f} L; dI_FP {st['readings']['where']['dI_FP'] / L:+.3f}, "
            f"dI_OUT {st['readings']['where']['dI_OUT'] / L:+.3f} (G-close {st['readings']['G_close']['passes']}); where {st['readings']['where']['verdict']}, "
            f"out {st['readings']['out']['verdict']}, store {st['readings']['store']['verdict']}; G-books {gb[lv]}, G-src {gs[lv]['passes']}, G-parts {gp[f'rep_{lv}']}")
        del ser_f, ser_c
    res["gates"].update(G_parts=gp, G_books=gb, G_src=gs, G_ctl={lv: _load_json(out, f"W4b1i_ctl_{lv}")["G_ctl"]["passes"] for lv in levels})
    res["gates"]["passes"] = bool(all(gp.values()) and all(gb.values()) and all(v["passes"] for v in gs.values()) and G_walls["passes"]
                                  and all(res["gates"]["G_ctl"].values()))
    res["units"] = "m^3, cumulative from t = 0; storages as changes; walls + = out of the footprint; I + = into the region from the land surface"
    res["wall_s"] = time.perf_counter() - t0
    _save_json(out, "W4b1i_E", res)
    log(f"  E: gates {res['gates']['passes']} (G-parts {gp}, G-walls {G_walls['passes']}); {res['wall_s']:.0f} s")
    return res


def evaluate(out, log=print):
    """The gates, the registered readings at t* and the predictions -> W4b1i_gates.json (written once)."""
    if _load_json(out, "W4b1i_gates") is not None:
        raise SystemExit("W4b1i_gates.json exists (immutable)")
    E = _load_json(out, "W4b1i_E")
    bad = stop_gates(E["gates"]) or ([] if E["gates"].get("passes") else ["passes"])
    if bad:
        res = dict(prereg=PREREG, gates=E["gates"], invalid=bad, predictions=None, note="a stop gate failed (prereg §3): no reading is evaluated")
        _save_json(out, "W4b1i_gates", res)
        log(f"  invalid: {bad}")
        return res
    key = f"{T_STAR:g}"
    rd = {lv: E["represented"][lv]["per_time"][key]["readings"] for lv in E["represented"]}
    v = lambda lv, k: rd[lv][k]["verdict"]
    pred = dict(P1=bool(all(v(lv, "where") == "outside" for lv in rd)), P1_L4=bool(v("L4", "where") == "outside"),
                P2=bool(v("L4", "out") == "displacement"), P3=bool(v("L4", "store") == "footprint storage"),
                verdicts={lv: {k: v(lv, k) for k in ("where", "out", "store")} for lv in rd})
    res = dict(prereg=PREREG, gates=E["gates"], G_close={lv: rd[lv]["G_close"] for lv in rd}, readings=rd, predictions=pred)
    _save_json(out, "W4b1i_gates", res)
    log(json.dumps(dict(gates=E["gates"]["passes"], predictions=pred), indent=1, default=float))
    return res


# ======================================================================================================================
# Review 2026-10-05 (validation/sanity/W4b-1i_critical_review__2026-10-05.md): the reviewed numbers from the archives
# ======================================================================================================================
REVIEW = "validation/sanity/W4b-1i_critical_review__2026-10-05.md"


def paired_supply_split(rep_f, rep_c, res_f, res_c):
    """Review §1: the paired supply difference into OUT split at FP's top layer and below it (the represented
    exchange counted below the top) [m^3]; top + below_top = supply."""
    top = lambda q: q["L_FP_side"]["top"] + q["L_FP_end"]["top"]
    below = lambda q: sum(q["L_FP_side"][b] + q["L_FP_end"][b] for b in BANDS) + q.get("src_OUT_cum", 0.0)
    p = lambda f: (f(rep_f) - f(rep_c)) - (f(res_f) - f(res_c))
    return dict(top=p(top), below_top=p(below), supply=p(lambda q: q["supply_OUT"]))


def neighbour_top_mask(shape, box):
    """The top-layer cells outside the box that share a lateral face with its top cells, inside the domain."""
    nz, ny, nx = shape
    r0, r1, c0, c1 = box
    m = np.zeros(shape, bool)
    if c0 > 0:
        m[nz - 1, r0:r1 + 1, c0 - 1] = True
    if c1 + 1 < nx:
        m[nz - 1, r0:r1 + 1, c1 + 1] = True
    if r0 > 0:
        m[nz - 1, r0 - 1, c0:c1 + 1] = True
    if r1 + 1 < ny:
        m[nz - 1, r1 + 1, c0:c1 + 1] = True
    return m


def top_layer_heads(press, satur, zc, box):
    """Review §3: the box's top-layer mean hydraulic head (z + psi over every top cell) against its saturated cells'
    (fl.fill_head), on one elevation datum [m]; the top cells' saturation range and median pressure; the neighbouring
    topsoil's median pressure."""
    nz = press.shape[0]
    r0, r1, c0, c1 = box
    top = (slice(nz - 1, nz), slice(r0, r1 + 1), slice(c0, c1 + 1))
    th = float((zc + press)[top].mean())
    sh = fl.fill_head(press, zc, box)
    nb = neighbour_top_mask(press.shape, box)
    return dict(top_head=th, sat_head=sh, top_minus_sat_mm=None if sh is None else (th - sh) * 1e3,
                top_S_min=float(satur[top].min()), top_S_max=float(satur[top].max()), top_p_median=float(np.median(press[top])),
                top_saturated_cells=int((press[top] >= 0.0).sum()), neighbour_p_median=float(np.median(press[nb])), neighbour_n=int(nb.sum()))


def vessel_head_shift(cfg, S_a, S_b, V_seg, kind="pad"):
    """Review §1: the chain's L-weighted mean level built on S_a minus that built on S_b, at the same segment
    inventories [m] -- an algebraic comparison of the two storage-head laws, not a counterfactual run."""
    w = h._w()

    def level(S):
        ch = w.chain(cfg, kind, S, profile="discrete")[0]
        Ls = np.array([q.L for q in ch.segments])
        return float((np.array([q.h_of_V(v) for q, v in zip(ch.segments, V_seg)]) * Ls).sum() / Ls.sum())
    return level(S_a) - level(S_b)


def stage_review(out, log=print):
    """The review's numbers from the archives -> W4b1i_review.json (written once). No simulation."""
    if _load_json(out, "W4b1i_review") is not None:
        raise SystemExit("W4b1i_review.json exists (immutable)")
    t0 = time.perf_counter()
    E = _load_json(out, "W4b1i_E")
    keys = [f"{tq:g}" for tq in T_COMMON]
    lvs = list(E["represented"])
    res = dict(prereg=PREREG, review=REVIEW, sources=["W4b1i_E.json", "w4b1h/W4b1h_D_m26_<lv>.json", "w4b1h/D_m26_<lv>/coupled.npz",
                                                       "w4b1g/T_dense (amp864)", "w4b1g/W4b1g_review.json"])
    # review §2: G-close and R-where at every common time and level
    res["G_close"] = {lv: {k: dict(diff=E["represented"][lv]["per_time"][k]["readings"]["G_close"]["diff"],
                                   allowed=G_CLOSE_REL * abs(E["represented"][lv]["per_time"][k]["readings"]["G_close"]["D_all"]),
                                   passes=E["represented"][lv]["per_time"][k]["readings"]["G_close"]["passes"],
                                   where=E["represented"][lv]["per_time"][k]["readings"]["where"]["verdict"]) for k in keys} for lv in lvs}
    # review §6: the guarded rules reproduce every archived reading
    ident = {}
    for lv in lvs:
        for k in keys:
            rep = dict(f=E["represented"][lv]["sides"]["f"][k], c=E["represented"][lv]["sides"]["c"][k])
            rd = _readings(rep, dict(f=E["resolved"]["f"][k], c=E["resolved"]["c"][k]), E["represented"][lv]["per_time"][k]["lanes"])
            ident[f"{lv}@{k}"] = bool(json.loads(json.dumps(rd, default=float)) == E["represented"][lv]["per_time"][k]["readings"])
    res["readings_identity"] = dict(cases=ident, passes=bool(all(ident.values())))
    # review §1, §5, §6: the paired split, the printed surface check, the outside pond, the components
    out_surf = lambda q: q["surf_dom_cum"] - q["surf_FP_cum"]
    res["paired"] = {}
    for lv in lvs:
        res["paired"][lv] = {}
        for k in keys:
            rf, rc = E["represented"][lv]["sides"]["f"][k], E["represented"][lv]["sides"]["c"][k]
            sf, sc = E["resolved"]["f"][k], E["resolved"]["c"][k]
            pr = lambda f: (f(rf) - f(rc)) - (f(sf) - f(sc))
            res["paired"][lv][k] = dict(supply_split=paired_supply_split(rf, rc, sf, sc), printed_surface_FP=pr(lambda q: q["surf_FP_cum"]),
                                        printed_surface_OUT=pr(out_surf), pond_OUT=pr(lambda q: q["pond_OUT"]), pond_FP=pr(lambda q: q["pond_FP"]),
                                        components={q: rf[q] for q in ("captured", "delivered", "exchange", "V", "pending", "pond_FP", "return_", "spill")})
    # review §1: M26's storage-head law against the porosity law at the archived segment inventories
    res["M26_head_shift"] = {}
    cfg = h.m26_cfg("pad")
    for lv in lvs:
        M = _load_json(OUT_1H, f"W4b1h_D_m26_{lv}")["M26"]
        rr = fl.RepresentedRun(os.path.join(OUT_1H, f"D_m26_{lv}"), "coupled.npz")
        net = cum_books(rr.z, fl._json(rr.z, "coupler_ledger"))
        res["M26_head_shift"][lv] = {}
        for tq in T_COMMON[:-1]:
            Vs = np.array([interp_at(net["t"], net["V_seg"][:, j], tq) for j in range(net["V_seg"].shape[1])])
            res["M26_head_shift"][lv][f"{tq:g}"] = dict(V=float(Vs.sum()), S_eff=M["S_eff"], S_drain=M["S_drain"],
                                                        shift_m=vessel_head_shift(cfg, M["S_eff"], M["S_drain"], Vs))
    # review §3: the resolved fill's top layer against its saturated cells (dense amp864)
    run = fl.ResolvedRun("amp864", os.path.join(OUT_1G, "T_dense", "runs"), name=g._dense_name("amp864"))
    geo = run.geom(run.frame("storm", 0, False)["press"])
    res["top_layer"] = {}
    for tq, i in list(zip(T_COMMON, DENSE_FRAMES))[:-1]:
        f = run.frame("storm", i, False)
        if abs(f["t"] - tq) > 1e-9:
            raise SystemExit(f"dense frame {i} is at {f['t']} d, not {tq} d")
        res["top_layer"][f"{tq:g}"] = dict(frame=i, **top_layer_heads(f["press"], f["satur"], geo["zc"], RES_FP_BOX))
    # review §4: C1's disjoint top-layer meter (W4b-1g review), quoted with its source
    c = _load_json(OUT_1G, "W4b1g_review")["contact"]
    res["C1_contact"] = {f"{side}/{ph}": {q: c[side][ph][q] for q in ("top", "below_top", "above_fringe_below_top", "wet_top", "dry_top")}
                         for side in ("on", "off") for ph in c[side]}
    res["units"] = "m^3 (volumes), m (heads, shift_m), mm (top_minus_sat_mm); paired = (rep f - c) - (res f - c)"
    res["wall_s"] = time.perf_counter() - t0
    _save_json(out, "W4b1i_review", res)
    L4 = res["paired"].get("L4", {}).get(f"{T_STAR:g}")
    if L4:
        sp = L4["supply_split"]
        log(f"  review L4 @ {T_STAR}: supply split top {sp['top'] / L:+.3f}, below {sp['below_top'] / L:+.3f} (= {sp['supply'] / L:+.3f}) L; "
            f"printed FP / OUT {L4['printed_surface_FP'] / L:+.2f} / {L4['printed_surface_OUT'] / L:+.2f} L")
    log(f"  review: readings identity {res['readings_identity']['passes']}; G-close at 0.1005 d "
        f"{ {lv: res['G_close'][lv]['0.1005']['passes'] for lv in lvs} }; {res['wall_s']:.0f} s")
    return res


STAGES = {"ctl": stage_ctl, "E": stage_E, "W4b1i_summary": evaluate, "review": stage_review}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stage", required=True, help="comma-separated: " + ", ".join(STAGES))
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--levels", default=None, help="ctl / E: comma-separated levels (default all)")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    for st in a.stage.split(","):
        t0 = time.perf_counter()
        logf = open(os.path.join(a.out, f"{st}.log" if not a.levels else f"{st}_{a.levels}.log"), "a")

        def log(msg, _f=logf):
            print(msg, flush=True)
            _f.write(msg + "\n")
            _f.flush()
        log(f"[W4b-1i {st}]")
        if st in ("ctl", "E"):
            STAGES[st](a.out, levels=tuple(a.levels.split(",")) if a.levels else LEVELS, log=log)
        else:
            STAGES[st](a.out, log=log)
        log(f"  {st}: {time.perf_counter() - t0:.0f} s")
        logf.close()


if __name__ == "__main__":
    main()
