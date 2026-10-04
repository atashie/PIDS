#!/usr/bin/env python3
"""W4b-1h (docs/plans/2026-10-04-W4b-1h-footprint-interface-contact-location-prereg.md): the footprint's complete
accounting, the trench interface, and where the contact errs.

    I1    archives only: the contour's storage over matched volumes (C3' vs W4b-1f's resolved pair) -> W4b1h_I1.json
    I2    archives only: the pad's interface by face group on both sides (the dense amp864 reference vs D full L4)
          -> W4b1h_I2.json
    L     the C1 harness: K1 per column and the replay wall (the resolved fill's head) -> W4b1h_L.json
    C3pp  the contour box with {M23, M24, M25, M26} at L1 / L2 / L4 -> W4b1h_C3pp_<level>.json
    D     V2b with {M23, M24, M25, M26} at L1 / L2 / L4 + the tail-only attribution at L4 -> W4b1h_D_<run>.json
    I2m   I-2 on D full L4 with M26 -> W4b1h_I2_M26.json
    W4b1h_summary   the gates and readings -> W4b1h_gates.json
    review  archives only: the Codex review's numbers recomputed (record §10) -> W4b1h_review.json

Every run directory is fresh (an existing one is moved aside, never overwritten); a JSON once written is not rewritten.
W4b-1g's archives (~/parflow-runs/w4b1g) are read only.

    PARFLOW_DIR=~/parflow/install .venv/bin/python parflow/cases/w4b1h.py --stage I1,I2,L --out ~/parflow-runs/w4b1h
"""
import argparse
import glob
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "network")))

import w4b1f_loam as fl                                            # noqa: E402  (the W4b-1f meters, harness, readings)
import w4b1g as g                                                  # noqa: E402  (the W4b-1g decomposition, readings, drivers)

PREREG = "docs/plans/2026-10-04-W4b-1h-footprint-interface-contact-location-prereg.md"
OUT = os.path.expanduser("~/parflow-runs/w4b1h")
OUT_1G, OUT_1F = g.OUT, g.OUT_1F
L = fl.L
STORM = fl.STORM
LEVELS = {"L1": 1.0, "L2": 0.5, "L4": 0.25}
PAD_FOOT_ROWS = 21                                                # the fill box's rows 0-20 = the chain's rows
F4 = dict(pad=9.6248e-3, contour=4.4679e-3)                       # prereg F4: C_top [m^3], to its precision
F4_TOL = 1e-6
SEAL_REL = g.SEAL_REL
AGREE = fl.C_RULE["agree"]                                        # C1's tolerance: |E - W| <= 0.25 max(|W|, 2U)
L_LOCATE = (0.25, 0.75)                                           # L: share <= 0.25 'soil column'; >= 0.75 'wall pressure'


def _save_json(out, name, entry):
    return g._save_json(out, name, entry)


def _load_json(out, name):
    return g._load_json(out, name)


# ======================================================================================================================
# M26 -- the footprint completed (prereg §2.3)
# ======================================================================================================================
def _w():
    import w4b_ladder as w
    return w


def tail_cells():
    w = _w()
    return tuple((j, w.SUMP_COL) for j in range(len(w.SUMP_ROWS), PAD_FOOT_ROWS))          # (19, 6), (20, 6)


def top_cells(kind):
    """The footprint's open top cells: the sump column over every segment's rows (pad rows 0-20; contour rows 0-9)."""
    w = _w()
    if kind == "pad":
        return tuple((j, w.SUMP_COL) for j in range(PAD_FOOT_ROWS))
    return tuple((j, w.CONTOUR_SUMP_COL) for j in range(10))


def m26_cfg(kind, tail=True):
    """The represented host under M23 + M26 (a): the pad's tail columns sealed below the top cell (`seal_extra`); the
    contour has no tail."""
    from dataclasses import replace
    w = _w()
    if kind == "contour":
        return replace(fl._rep_cfg(), seal_footprint=True)
    cfg = w.box("pad", "loam", 0.25, sumps=True, velocities=True)
    return replace(cfg, seal_footprint=True, seal_extra=(tail_cells() if tail else ()))


def ic_of(kind):
    w = _w()
    return (lambda cfg: ("hydrostatic", w.Z_WT)) if kind == "pad" else (lambda cfg: ("field", fl.rep_ic(cfg)))


def open_top_capacity(p0, s0, por, ss, vol, cells):
    """M26 (b): the top cells' storage to saturation, sum over `cells` (j, i) in the top layer of (storage at p = 0, S = 1)
    - (storage at p0, s0), ParFlow's storage terms (fl.storage) [m^3]."""
    nz = np.asarray(p0).shape[0]
    m = np.zeros(np.asarray(p0).shape, bool)
    for (j, i) in cells:
        m[nz - 1, j, i] = True
    return fl.storage(np.zeros_like(p0), np.ones_like(s0), por, ss, vol, m) - fl.storage(p0, s0, por, ss, vol, m)


def m26_capacity(cfg, ic, cells):
    """C_top from the construction: the host's initial pressure for `ic`, ParFlow's van Genuchten saturation, porosity
    theta_s, Ss = the deck's."""
    from pids_network.sidecar import parflow_host as ph
    p0 = ph.initial_pressure_field(cfg, ic)
    s0 = ph.saturation_of_pressure(cfg, p0)
    shape = p0.shape
    vol = cfg.dx * cfg.dy * np.asarray(cfg.thick_k(), float)[:, None, None] * np.ones(shape)
    return open_top_capacity(p0, s0, np.full(shape, ph.vg_of(cfg).theta_s), np.full(shape, ph.SS), vol, cells)


def m26_drain(kind, cfg, S_drain, capacity=True):
    """(S_drain the chain is built with, C_top): S_drain - C_top under M26 (b), S_drain without it."""
    C = m26_capacity(cfg, ic_of(kind)(cfg), top_cells(kind))
    return (S_drain - C if capacity else S_drain), C


# ======================================================================================================================
# I -- control volumes by face group (prereg §2.1)
# ======================================================================================================================
def cv_rates(velx, vely, velz, box, k0, k1, dx, dy, dz, dzs):
    """`fl.face_rates` on the layers k0..k1 of `box`: the walls per layer (+ = out), `bottom` through the z-faces below
    layer k0 (+ = out, downward), `top_in` through those above layer k1 (+ = in)."""
    r = fl.face_rates(velx, vely, velz, box, dx, dy, dz, dzs)
    r0, r1, c0, c1 = box
    rs, cs = slice(r0, r1 + 1), slice(c0, c1 + 1)
    out = {w: r[w][k0:k1 + 1] for w in fl.WALLS}
    out["bottom"] = -velz[k0, rs, cs] * dx * dy
    out["top_in"] = -velz[k1 + 1, rs, cs] * dx * dy
    return out


def _sub_mask(shape, box, k0, k1):
    m = fl.box_mask(shape, box)
    m[:k0] = False
    m[k1 + 1:] = False
    return m


def cv_meter(frames, box, k0, k1, geom, head_box=None, h_ae=g.H_AE_FILL, bands=None, rel=fl.METER_REL, sources=None):
    """One control volume (the layers k0..k1 of `box`) over a phase's frames: A2's face rates, initial zero-velocity rule
    and trapezoid. Returns [m^3]: walls (+ = out) per layer and in total, sides / ends, bottom (+ = out downward; the
    'cut' below the volume), top_in (+ = in), dS, closure = top_in - bottom - walls + source - dS, the gross intake
    (sum |top_in| + |source|) and A2's 5 % validation. With `head_box`, the walls split by that box's fill head (wet:
    zc < head; above the fringe: zc > head - h_ae, every face when it holds no saturated cell). `sources` = per-frame
    in-volume source rates [m^3/d] (trapezoid), e.g. a represented column's placed exchange."""
    walls = fl.wall_cells(box)
    t = np.array([f["t"] for f in frames], float)
    rates = []
    for f in frames:
        ok = bool(np.any(f["velx"]) or np.any(f["vely"]) or np.any(f["velz"]))
        rates.append(cv_rates(f["velx"], f["vely"], f["velz"], box, k0, k1, geom["dx"], geom["dy"], geom["dz"], geom["dzs"]) if ok else None)
    for i in reversed(range(len(rates))):
        if rates[i] is None:
            if i + 1 >= len(rates) or rates[i + 1] is None:
                raise ValueError(f"frame {i}: no velocity field and no later frame to take it from")
            rates[i] = rates[i + 1]
    nl = k1 - k0 + 1
    n = len(frames)
    lay, side, end, wet, above = (np.zeros((n, nl)) for _ in range(5))
    bot, top, top_abs = np.zeros(n), np.zeros(n), np.zeros(n)
    for q, (f, r) in enumerate(zip(frames, rates)):
        h = fl.fill_head(f["press"], geom["zc"], head_box) if head_box is not None else None
        for part in fl.WALLS:
            v = r[part]
            jj, ii = walls[part]
            zc = geom["zc"][k0:k1 + 1][:, jj, ii]
            s = v.sum(axis=1)
            lay[q] += s
            (side if part.startswith("side") else end)[q] += s
            if head_box is not None:
                m_wet = (zc < h) if h is not None else np.zeros_like(zc, bool)
                m_ab = (zc > h - h_ae) if h is not None else np.ones_like(zc, bool)
                wet[q] += np.where(m_wet, v, 0.0).sum(axis=1)
                above[q] += np.where(m_ab, v, 0.0).sum(axis=1)
        bot[q], top[q], top_abs[q] = r["bottom"].sum(), r["top_in"].sum(), np.abs(r["top_in"]).sum()
    w = 0.5 * np.diff(t)
    integ = lambda y: (w[:, None] * (y[1:] + y[:-1])).sum(axis=0) if y.ndim == 2 else float((w * (y[1:] + y[:-1])).sum())
    L_, S_, E_ = integ(lay), integ(side), integ(end)
    mask = _sub_mask(frames[0]["press"].shape, box, k0, k1)
    st = [fl.storage(f["press"], f["satur"], geom["por"], geom["ss"], geom["vol"], mask) for f in frames]
    src = integ(np.asarray(sources, float)) if sources is not None else 0.0
    out = dict(k0=k0, k1=k1, box=list(box), walls=float(L_.sum()), per_layer=L_.tolist(), sides=float(S_.sum()), ends=float(E_.sum()),
               bottom=integ(bot), cut=integ(bot), top_in=integ(top), source=float(src), dS=float(st[-1] - st[0]),
               t0=float(t[0]), t1=float(t[-1]), frames=n)
    out["closure"] = out["top_in"] - out["bottom"] - out["walls"] + out["source"] - out["dS"]
    out["gross_intake"] = integ(top_abs) + abs(out["source"])
    out["validated"] = bool(abs(out["closure"]) <= rel * out["gross_intake"]) if out["gross_intake"] > 0 else None
    if head_box is not None:
        W_, A_ = integ(wet), integ(above)
        out.update(walls_wet=float(W_.sum()), walls_dry=float((L_ - W_).sum()), walls_above_fringe=float(A_.sum()),
                   walls_fringe_or_wet=float((L_ - A_).sum()))
    if bands:
        out["bands"] = {k: float(L_[[kk - k0 for kk in idx]].sum()) for k, idx in bands.items()}
    return out


def _accepted_prefix(wd, k, p_end):
    """The booked host run of chunk k: the attempt whose end pressure equals the state the next chunk started from."""
    cands = sorted(glob.glob(os.path.join(wd, f"c{k:04d}*.out.press.00001.pfb")))
    hit = [c for c in cands if np.array_equal(fl._read_pfb(c), p_end)]
    if not hit:
        raise RuntimeError(f"{wd}: chunk {k}: no attempt ends at the booked state ({len(cands)} candidates)")
    return hit[-1][: -len(".press.00001.pfb")]


def _src_of(prefix):
    """The EvapTrans source input [1/d] the booked attempt ran with (None: no source field)."""
    b = os.path.basename(prefix)                                   # c<k>[r<n>]a<m>.out
    k = b[1:5]
    rej = b[5:b.index("a")]
    f = os.path.join(os.path.dirname(prefix), f"src{k}{rej}.pfb")
    return fl._read_pfb(f) if os.path.exists(f) else None


def represented_frames(wd, npz_name, with_src=False):
    """A coupled (or control) run's chunk-end frames: t, press, satur and the booked attempt's end velocities (frame 0: the
    IC, no velocity); with `with_src`, each chunk's source field [1/d] (frame i+1 carries chunk i's)."""
    rr = fl.RepresentedRun(wd, npz_name)
    nz, ny, nx = rr.nz, rr.ny, rr.nx
    frames = []
    for i in range(rr.times.size):
        p, s = rr.state(i)
        f = dict(t=float(rr.times[i]), press=p, satur=s)
        if i == 0:
            f.update(velx=np.zeros((nz, ny, nx + 1)), vely=np.zeros((nz, ny + 1, nx)), velz=np.zeros((nz + 1, ny, nx)))
        else:
            pre = _accepted_prefix(wd, i - 1, p)
            f.update(velx=fl._read_pfb(f"{pre}.velx.00001.pfb"), vely=fl._read_pfb(f"{pre}.vely.00001.pfb"), velz=fl._read_pfb(f"{pre}.velz.00001.pfb"))
            if with_src:
                f["src"] = _src_of(pre)
        frames.append(f)
    return frames, rr


def _rep_geom(rr):
    zc = np.zeros((rr.nz, rr.ny, rr.nx))                            # unused (no head split on the represented side)
    return dict(dx=rr.dx, dy=rr.dy, dz=rr.dz, dzs=rr.vol[:, 0, 0] / (rr.dx * rr.dy * rr.dz), por=rr.por, ss=rr.ss, vol=rr.vol, zc=zc)


def contour_rep_parts(shape, col=None, rows=10):
    """I-1: the represented contour twin's footprint parts (sealed below the top cell, the top cells, no tail, the rest)."""
    w = _w()
    return g._rep_parts(shape, col=w.CONTOUR_SUMP_COL if col is None else col, rows=range(rows), fill_rows=rows)


def contour_res_parts(shape):
    """I-1: the resolved contour fill box (RES_BOX_C, every layer) split the same way."""
    return g._res_parts(shape, box=fl.RES_BOX_C, line_rows=fl.RES_BOX_C[1] - fl.RES_BOX_C[0] + 1)


def _parts_storage(p, s, por, ss, vol, parts):
    return {q: fl.storage(p, s, por, ss, vol, m) for q, m in parts.items()}


def stage_I1(out, levels=tuple(LEVELS), log=print):
    """I-1: the contour's paired storage over matched volumes, C3' L1 / L2 / L4 (W4b-1g) against W4b-1f's resolved pair, at
    rain-off and the end -> W4b1h_I1.json."""
    if _load_json(out, "W4b1h_I1") is not None:
        raise SystemExit("W4b1h_I1.json exists (immutable)")
    c1 = _load_json(OUT_1F, "W4b1f_C_C1r")
    c3 = _load_json(OUT_1F, "W4b1f_C_C3")
    res_side = {}
    base_wd = os.path.join(OUT_1F, "C3_res_base")                  # W4b-1f stage_C3's resolved control: C1-on's phases, no fill
    base_names = [dict(n, name=n["name"].replace("C1_on", "C3_res_base"), evap=None) for n in c1["on"]["run"]]
    for lab, (wd, names) in (("f", (c1["on"]["wd"], c1["on"]["run"])), ("c", (base_wd, base_names))):
        frames = fl.resolved_series(wd, names)
        geo = fl.resolved_geom(wd, names)
        parts = contour_res_parts(frames[0]["press"].shape)
        if lab == "f":
            K = fl._read_pfb(os.path.join(wd, f"{names[0]['name']}.out.perm_x.pfb"))
            if not np.array_equal(K > K.min(), parts["fill"]):
                raise ValueError("RES_BOX_C is not the fill (by permeability)")
        t = np.array([f["t"] for f in frames])
        i_ro = int(np.argmin(np.abs(t - STORM)))
        s0 = _parts_storage(frames[0]["press"], frames[0]["satur"], geo["por"], geo["ss"], geo["vol"], parts)
        res_side[lab] = {}
        for k, i in (("rain_off", i_ro), ("end", len(frames) - 1)):
            f = frames[i]
            d = {q: v - s0[q] for q, v in _parts_storage(f["press"], f["satur"], geo["por"], geo["ss"], geo["vol"], parts).items()}
            d["pond"] = fl.pond_volume(f["press"], geo["dx"], geo["dy"]) - fl.pond_volume(frames[0]["press"], geo["dx"], geo["dy"])
            d["t"] = float(t[i])
            res_side[lab][k] = d
        del frames
    out_d = dict(prereg=PREREG, resolved=res_side, runs={}, C_top=F4["contour"])
    for lv in levels:
        tag = f"C3p_{lv}"
        rc = fl.RepresentedRun(os.path.join(OUT_1G, tag), "coupled.npz")
        rk = fl.RepresentedRun(os.path.join(OUT_1G, tag + "_ctl"), "control.npz")
        parts = contour_rep_parts((rc.nz, rc.ny, rc.nx))
        V, pend = fl._network_terms(rc.z)
        sides = {}
        for lab, rr in (("f", rc), ("c", rk)):
            p0, s0 = rr.state(0)
            b0 = _parts_storage(p0, s0, rr.por, rr.ss, rr.vol, parts)
            sides[lab] = {}
            for k in ("rain_off", "end"):
                i = rr.index_rain_off() if k == "rain_off" else rr.times.size - 1
                p, s = rr.state(i)
                d = {q: v - b0[q] for q, v in _parts_storage(p, s, rr.por, rr.ss, rr.vol, parts).items()}
                d["pond"] = fl.pond_volume(p, rr.dx, rr.dy) - fl.pond_volume(p0, rr.dx, rr.dy)
                d["t"] = float(rr.times[i])
                if lab == "f":
                    d["network"] = float(V[i] - V[0] + pend[i])
                sides[lab][k] = d
        dec = {}
        for k in ("rain_off", "end"):
            rf = {q: sides["f"][k][q] for q in ("sealed", "sump_top", "tail", "outside", "pond", "network")}
            rcc = {q: sides["c"][k][q] for q in ("sealed", "sump_top", "tail", "outside", "pond")}
            sf = {q: res_side["f"][k][q] for q in ("fill", "outside", "pond")}
            sc = {q: res_side["c"][k][q] for q in ("fill_sealed", "fill_top", "fill_tail", "outside", "pond")}
            dec[k] = g.paired_decomposition(dict(f=rf, c=rcc), dict(f=sf, c=sc))
            dec[k]["parts_close"] = bool(abs(sum(dec[k][q] for q in ("network_vs_fill", "footprint_sealed", "footprint_top", "footprint_tail", "outside", "pond"))
                                             - dec[k]["excess"]) <= 1e-12)
            log(f"  I-1 {tag} {k}: P_rep {dec[k]['P_rep'] / L:.3f} P_res {dec[k]['P_res'] / L:.3f} excess {dec[k]['excess'] / L:+.3f} L = "
                + ", ".join(f"{q} {dec[k][q] / L:+.3f}" for q in ("network_vs_fill", "footprint_sealed", "footprint_top", "footprint_tail", "outside", "pond")))
        C3 = _load_json(OUT_1G, f"W4b1g_C3p_{lv}")
        for k in ("rain_off", "end"):                               # the resolved side is W4b-1f C3's P, the represented C3''s
            dec[k]["P_res_matches_C3"] = bool(abs(dec[k]["P_res"] - float(c3["resolved"][k]["P"])) <= 1e-9)
            dec[k]["P_rep_matches_C3p"] = bool(abs(dec[k]["P_rep"] - float(C3["states"][k]["P"])) <= 1e-9)
        top = dec["end"]["footprint_top"]
        excess = float(C3["Ex"]["storage"])
        out_d["runs"][tag] = dict(sides=sides, decomposition=dec, C3p_excess_storage=excess,
                                  reading=dict(top_end=top, in_range=bool(3.5 * L <= top <= 4.6 * L),
                                               share_of_excess=(top / excess if excess else None),
                                               holds=bool(3.5 * L <= top <= 4.6 * L and excess > 0 and top >= 0.75 * excess)))
    out_d["prediction_holds"] = all(r["reading"]["holds"] for r in out_d["runs"].values())
    out_d["G_I1"] = all(r["decomposition"][k][q] for r in out_d["runs"].values() for k in ("rain_off", "end")
                        for q in ("parts_close", "P_res_matches_C3", "P_rep_matches_C3p"))
    out_d["units"] = "m^3 (storage change from t = 0); + = the represented side holds more"
    _save_json(out, "W4b1h_I1", out_d)
    return out_d


PAD_FT = (15, 15)                                                  # the fill's top layer
PAD_FB = (0, 14)                                                   # below it
PAD_BANDS_FB = {"6-14": list(range(6, 15)), "0-5": list(range(0, 6))}
ROW_SPLIT = ((0, 18), (19, 20))


def _resolved_pad_cvs(frames, geom):
    """The dense pad reference's fill control volumes on one phase: FT and FB, each whole and split rows 0-18 / 19-20."""
    r0, r1, c0, c1 = fl.FILL_BOX
    out = {}
    for name, (k0, k1) in (("FT", PAD_FT), ("FB", PAD_FB)):
        out[name] = cv_meter(frames, fl.FILL_BOX, k0, k1, geom, head_box=fl.FILL_BOX, bands=(PAD_BANDS_FB if name == "FB" else None))
        for a, b in ROW_SPLIT:
            out[f"{name}_rows{a}-{b}"] = cv_meter(frames, (a, b, c0, c1), k0, k1, geom, head_box=fl.FILL_BOX,
                                                  bands=(PAD_BANDS_FB if name == "FB" else None))
    return out


def _phase_windows(times):
    i_ro = int(np.flatnonzero(np.asarray(times) <= STORM + 1e-9)[-1])
    return dict(storm=(0, i_ro), recession=(i_ro, len(times) - 1))


def represented_pad_interface(out_run, log=print):
    """I-2's represented side on one D run: the network's books by phase, the 21 open top cells (RT), the tail column below
    the top cell and the sealed column, from the booked attempts' chunk-end faces and source fields."""
    import w4b1e_timing as tm
    w = _w()
    frames, rr = represented_frames(out_run, "coupled.npz", with_src=True)
    geo = _rep_geom(rr)
    z = rr.z
    led = fl._json(z, "coupler_ledger")
    b = tm.books(z, led)
    col = w.SUMP_COL
    nz = rr.nz
    res = dict(books={ph: {k: v for k, v in b[ph].items() if not isinstance(v, list)} for ph in ("storm", "recession")})
    win = _phase_windows(rr.times)
    vol = rr.vol
    for ph, (a, bb) in win.items():
        fr = frames[a:bb + 1]
        # RT: the 21 top cells; the EvapTrans (capture sink, spill / return sources) from the booked source fields
        ev = np.array([0.0] + [float((f["src"][nz - 1, :PAD_FOOT_ROWS, col] * vol[nz - 1, :PAD_FOOT_ROWS, col]).sum()) if f.get("src") is not None else 0.0
                               for f in fr[1:]])
        ev[0] = ev[1] if ev.size > 1 else 0.0
        # the source field is piecewise constant over each chunk: integrate as rectangles (frame i+1 carries chunk i's)
        dts = np.diff([f["t"] for f in fr])
        ev_int = float((ev[1:] * dts).sum())
        RT = cv_meter(fr, (0, PAD_FOOT_ROWS - 1, col, col), nz - 1, nz - 1, geo)
        RT["evaptrans"] = ev_int
        RT["pond"] = float(sum(max(float(fr[-1]["press"][nz - 1, j, col]), 0.0) - max(float(fr[0]["press"][nz - 1, j, col]), 0.0)
                               for j in range(PAD_FOOT_ROWS)) * rr.dx * rr.dy)
        RT["surface_residual"] = RT["dS"] + RT["walls"] + RT["bottom"] - RT["top_in"] - ev_int     # what the printed faces do not carry
        TL = cv_meter(fr, (len(w.SUMP_ROWS), PAD_FOOT_ROWS - 1, col, col), 0, nz - 2, geo)
        pl = np.array([0.0] + [float((f["src"][:nz - 1, len(w.SUMP_ROWS):PAD_FOOT_ROWS, col] * vol[:nz - 1, len(w.SUMP_ROWS):PAD_FOOT_ROWS, col]).sum())
                               if f.get("src") is not None else 0.0 for f in fr[1:]])
        TL["placed"] = float((pl[1:] * dts).sum())
        TL["closure_with_placed"] = TL["top_in"] - TL["bottom"] - TL["walls"] + TL["placed"] - TL["dS"]
        SC = cv_meter(fr, (0, len(w.SUMP_ROWS) - 1, col, col), 0, nz - 2, geo)
        res[ph] = dict(RT=RT, tail=TL, sealed=SC, t0=float(fr[0]["t"]), t1=float(fr[-1]["t"]))
        log(f"  I-2 represented {os.path.basename(out_run)} {ph}: capture {b[ph]['captured'] / L:.2f}, E {b[ph]['exchange'] / L:+.2f} "
            f"(wet {b[ph]['exchange_wet'] / L:+.2f}), spill {b[ph]['spill'] / L:.2f}, return {b[ph]['return_'] / L:.2f}, dV {b[ph]['dS'] / L:+.2f} L; "
            f"RT walls {RT['walls'] / L:+.2f} below {RT['bottom'] / L:+.2f} evaptrans {ev_int / L:+.2f} surface {RT['surface_residual'] / L:+.2f} dS {RT['dS'] / L:+.2f}; "
            f"tail walls {TL['walls'] / L:+.2f} placed {TL['placed'] / L:+.2f} dS {TL['dS'] / L:+.2f}")
    del frames
    return res


def resolved_pad_interface(log=print):
    """I-2's resolved side: the dense amp864 reference's FT / FB by phase."""
    dense = os.path.join(OUT_1G, "T_dense", "runs")
    run = fl.ResolvedRun("amp864", dense, name=g._dense_name("amp864"))
    res = {}
    for ph, key in (("storm", "storm"), ("recession", "rec")):
        fr = run.frames(key)
        geom = run.geom(fr[0]["press"])
        res[ph] = _resolved_pad_cvs(fr, geom)
        ft, fb = res[ph]["FT"], res[ph]["FB"]
        log(f"  I-2 resolved {ph}: FT top_in {ft['top_in'] / L:+.2f} walls {ft['walls'] / L:+.2f} cut {ft['cut'] / L:+.2f} dS {ft['dS'] / L:+.2f} "
            f"closure {ft['closure'] / L:+.3f}; FB walls {fb['walls'] / L:+.2f} {({k: round(v / L, 2) for k, v in fb['bands'].items()})} "
            f"ends {fb['ends'] / L:+.2f} dS {fb['dS'] / L:+.2f} closure {fb['closure'] / L:+.3f}")
        del fr
    return res


def matched_table(res, rep):
    """The matched pathways (prereg §2.1's table) by phase [m^3]."""
    out = {}
    for ph in ("storm", "recession"):
        ft, fb = res[ph]["FT"], res[ph]["FB"]
        bk, RT, TL = rep["books"][ph], rep[ph]["RT"], rep[ph]["tail"]
        capture_net = bk["captured"] - bk["return_"]              # §7 deviation 1: the spill is a host move inside RT, not a network flux
        out[ph] = dict(
            surface_intake=dict(resolved=ft["top_in"], represented=RT["top_in"] + RT["surface_residual"],
                                represented_capture_net=capture_net),
            top_layer_lateral=dict(resolved=ft["walls"], represented=RT["walls"]),
            cut=dict(resolved=ft["cut"], represented=capture_net, represented_gross_capture=bk["captured"], represented_return=bk["return_"],
                     represented_spill_host_move=bk["spill"]),
            contact_range=dict(resolved=fb["bands"]["6-14"], resolved_above_fringe=None, represented=bk["exchange"],
                               represented_wet=bk["exchange_wet"], represented_dry=bk["exchange_dry"]),
            deeper=dict(resolved=fb["bands"]["0-5"], represented=0.0),
            trench_end=dict(resolved=fb["ends"], represented_tail_walls=TL["walls"], represented_tail_placed=TL["placed"]),
            storage=dict(resolved_FT=ft["dS"], resolved_FB=fb["dS"], represented_RT=RT["dS"], represented_network=bk["dS"],
                         represented_tail=TL["dS"], represented_sealed=rep[ph]["sealed"]["dS"]),
            contact_all_walls_below_top=dict(resolved=fb["walls"], resolved_wet=fb["walls_wet"], resolved_fringe_or_wet=fb["walls_fringe_or_wet"],
                                             resolved_above_fringe=fb["walls_above_fringe"]))
    return out


def stage_I2(out, run_dir=None, name="W4b1h_I2", log=print):
    """I-2 (prereg §2.1): the pad's interface by face group, the dense amp864 reference vs a D run (W4b-1g's D full L4 by
    default) -> W4b1h_I2.json; the registered expectations read on it."""
    if _load_json(out, name) is not None:
        raise SystemExit(f"{name}.json exists (immutable)")
    run_dir = run_dir or os.path.join(OUT_1G, "D_full_L4")
    t0 = time.perf_counter()
    res = resolved_pad_interface(log=log)
    rep = represented_pad_interface(run_dir, log=log)
    tab = matched_table(res, rep)
    G = dict(resolved={ph: {cv: bool(res[ph][cv]["validated"]) for cv in ("FT", "FB")} for ph in res},
             network={ph: float(rep["books"][ph]["balance_resid"]) for ph in ("storm", "recession")})
    G["passes"] = bool(all(all(v.values()) for v in G["resolved"].values()) and all(abs(v) <= 1e-8 for v in G["network"].values()))
    st = tab["storm"]
    pred = dict(deeper_loss=st["deeper"]["resolved"], deeper_holds=bool(st["deeper"]["resolved"] >= 15 * L),
                intake_gap=st["surface_intake"]["represented_capture_net"] - st["surface_intake"]["resolved"],
                intake_gap_holds=bool(st["surface_intake"]["represented_capture_net"] - st["surface_intake"]["resolved"] >= 120 * L),
                definition="captured - return (§7 deviation 1)")
    r = dict(prereg=PREREG, run=run_dir, resolved=res, represented=rep, matched=tab, G_I2=G, predictions=pred,
             units="m^3; walls + = out of the volume (fill -> soil); bottom / cut + = downward out; top_in + = in",
             wall_s=time.perf_counter() - t0)
    _save_json(out, name, r)
    log(f"  I-2: G {G['passes']}; deeper {pred['deeper_loss'] / L:+.2f} L ({pred['deeper_holds']}); intake gap {pred['intake_gap'] / L:+.2f} L "
        f"({pred['intake_gap_holds']}); {r['wall_s']:.0f} s")
    return r


# ======================================================================================================================
# L -- where K1 errs on C1 (prereg §2.2)
# ======================================================================================================================
def wall_pressure_at_column(p_res, z_res, z_col):
    """The resolved fill's pressure moved to the K1 column's own elevation, head conserved: p_res + z_res - z_col."""
    return np.asarray(p_res, float) + np.asarray(z_res, float) - np.asarray(z_col, float)


def advance_replay(c, dt, V, walls):
    """L-replay on a K1 coupler: every column's wall a head at walls[k] (per segment the -x wall's layers then the +x
    wall's), whatever K1's mask; the far boundary, the state and the step controls are K1's. Returns E, Ew, Ed (split by
    K1's own mask) and the per-column exchange [m^3/d]."""
    from pids_network.exchange.planar_stack import HEAD
    cts = c.contacts(V)
    for k in cts:
        info = cts[k][4]
        info["kind"] = np.full(info["kind"].shape, HEAD, dtype=np.asarray(info["kind"]).dtype)
        info["val"] = np.asarray(walls[k], float).copy()
    E, Ew, Ed, _F, _st, _w2 = c._advance_k1(dt, V, cts)
    return E, Ew, Ed, {k: c._k1_E[k].copy() for k in cts}


def l_reading(phases, agree=AGREE, locate=L_LOCATE):
    """L's reading on one run: per phase W (the resolved walls below the top cell), U, E1 (K1), E2 (replay). A phase votes
    iff K1 does not agree (|E1 - W| > agree max(|W|, 2U)); share = (|e1| - |e2|) / |e1|. 'wall pressure' iff every vote
    >= 0.75, 'soil column' iff every vote <= 0.25, 'mixed' otherwise, 'nothing to locate' without a vote."""
    rows = {}
    for k, p in phases.items():
        W, U, E1, E2 = (float(p[q]) for q in ("W", "U", "E1", "E2"))
        scale = max(abs(W), 2 * U)
        e1, e2 = E1 - W, E2 - W
        votes = bool(abs(e1) > agree * scale)
        rows[k] = dict(W=W, U=U, E1=E1, E2=E2, e1=e1, e2=e2, scale=scale, votes=votes,
                       share=((abs(e1) - abs(e2)) / abs(e1) if votes else None))
    sh = [r["share"] for r in rows.values() if r["votes"]]
    if not sh:
        verdict = "nothing to locate"
    elif all(s >= locate[1] for s in sh):
        verdict = "wall pressure"
    elif all(s <= locate[0] for s in sh):
        verdict = "soil column"
    else:
        verdict = "mixed"
    return dict(phases=rows, verdict=verdict)


def _l_setup(lab):
    """W4b-1g K-dev's harness construction on C1-<lab> (fl.c1_analyze's), contact K1."""
    w = _w()
    cb = fl._cb()
    c1 = _load_json(OUT_1F, "W4b1f_C_C1r")
    r = c1[lab]
    frames = fl.resolved_series(r["wd"], r["run"])
    geo = fl.resolved_geom(r["wd"], r["run"])
    cfg = fl._rep_cfg()
    host = fl.FieldHost(cfg, fl.rep_ic(cfg))
    c, net, info, _r, _d = w.coupler_for(cfg, "contour", float(c1["S_drain"]), host, mapping="layers", elevation=True, profile="discrete", contact="K1")
    fields = [fl.represent_field(f["press"], cb.RES["dx"], cfg.nx, cfg.dx) for f in frames]
    heads = [fl.fill_heads(f["press"], geo["zc"], fl.RES_BOX_C) for f in frames]
    Vs = [fl.volumes_of_heads(hh, net, cb.Z_WT) for hh in heads]
    return dict(c1=c1, r=r, frames=frames, geo=geo, cfg=cfg, host=host, c=c, net=net, fields=fields, Vs=Vs, cb=cb)


def _replay_walls(S, frame, c):
    """Per segment (one resolved row each) the resolved fill's outermost column on each side (-x: RES_BOX_C's c0, +x: c1),
    layers 0..nz-2, at the K1 column's elevation (the harness's bed at the table: z_col = Z_WT + D - depth_k)."""
    r0, r1, c0, c1_ = fl.RES_BOX_C
    nK = c._kK.size
    out = {}
    for k, seg in enumerate(S["net"].segments):
        j = r0 + k
        z_col = S["cb"].Z_WT + seg.D - c._cK
        sides = []
        for cc in (c0, c1_):
            sides.append(wall_pressure_at_column(frame["press"][:nK, j, cc], S["geo"]["zc"][:nK, j, cc], z_col))
        out[k] = np.concatenate(sides)
    return out


def _res_masks(S, frame, c, h_ae=g.H_AE_FILL):
    """Per segment and column: the resolved mask at the wall cell (above the fill's fringe: zc > head - h_ae, every
    face when the box holds no saturated cell), as wall_layer_partition."""
    r0, r1, c0, c1_ = fl.RES_BOX_C
    nK = c._kK.size
    h = fl.fill_head(frame["press"], S["geo"]["zc"], fl.RES_BOX_C)
    out = {}
    for k in range(S["net"].n):
        j = r0 + k
        zc = np.concatenate([S["geo"]["zc"][:nK, j, cc] for cc in (c0, c1_)])
        out[k] = (zc > h - h_ae) if h is not None else np.ones(zc.size, bool)
    return out


def l_run(lab, replay, log=print):
    """One L harness run on C1-<lab>: per interval the frame-i field and V (the chunk-start convention) -> per column E
    [m^3/d], K1's mask, the resolved mask; K1 = W4b-1g's K-dev path to the bit."""
    S = _l_setup(lab)
    c, net, host = S["c"], S["net"], S["host"]
    times = np.array([f["t"] for f in S["frames"]])
    dts = np.diff(times)
    n = times.size - 1
    E = np.zeros((n, net.n)); cols, k1m, resm = [], [], []
    for i in range(n):
        host.press = np.asarray(S["fields"][i], float)
        V = np.asarray(S["Vs"][i], float)
        cts = c.contacts(V)
        mask = {k: cts[k][4]["wet"].copy() for k in cts}
        if replay:
            e, _ew, _ed, col = advance_replay(c, float(dts[i]), V, _replay_walls(S, S["frames"][i], c))
        else:
            e, _ew, _ed, _F, _st, _w2 = c._advance_submodels(float(dts[i]), V, cts)
            col = {k: c._k1_E[k].copy() for k in cts}
        E[i] = e
        cols.append(np.array([col[k] for k in range(net.n)]))
        k1m.append(np.array([mask[k] for k in range(net.n)]))
        resm.append(np.array([v for _k, v in sorted(_res_masks(S, S["frames"][i], c).items())]))
    led = max(float(c.k1.ledger_closure().max()), 0.0)
    return dict(S=S, times=times, dts=dts, E=E, cols=np.array(cols), k1_head=np.array(k1m), res_above=np.array(resm), ledger=led)


def _phase_split(run, a, b):
    """Integrals over the intervals [a, b) [m^3]: total, by K1's mask, by the resolved mask, per layer."""
    dts = run["dts"][a:b]
    cols = run["cols"][a:b] * dts[:, None, None]                    # (intervals, segments, 2 nK)
    hm, am = run["k1_head"][a:b], run["res_above"][a:b]
    nK = cols.shape[2] // 2
    per_layer = (cols[:, :, :nK] + cols[:, :, nK:]).sum(axis=(0, 1))
    return dict(total=float(cols.sum()), k1_head=float(cols[hm].sum()), k1_seepage=float(cols[~hm].sum()),
                res_fringe_or_wet=float(cols[~am].sum()), res_above_fringe=float(cols[am].sum()), per_layer=per_layer.tolist(),
                E_series_total=float((run["E"][a:b].sum(axis=1) * dts).sum()))


def _profiles(S, run, a, b):
    """Per layer 0..nz-2, the phase mean and the phase end over the frames [a, b]: the resolved wall-adjacent soil (columns
    c0 - 1, c1 + 1), the fill side (c0, c1), the represented ring field, K1's imposed pressure, the wall-adjacent soil's
    vertical flux convergence [1/d]; each the mean over rows and both sides."""
    r0, r1, c0, c1_ = fl.RES_BOX_C
    nK = S["c"]._kK.size
    rows = list(range(r0, r1 + 1))
    w = _w()
    dz = S["cb"].DZ
    out = {}
    for lab, idx in (("mean", list(range(a, b + 1))), ("end", [b])):
        acc = dict(soil=[], fill=[], ring=[], vconv=[])
        for i in idx:
            f = S["frames"][i]
            acc["soil"].append(np.mean([f["press"][:nK, rows, cc] for cc in (c0 - 1, c1_ + 1)], axis=(0, 2)))
            acc["fill"].append(np.mean([f["press"][:nK, rows, cc] for cc in (c0, c1_)], axis=(0, 2)))
            acc["ring"].append(np.mean([S["fields"][i][:nK, :, cc] for cc in w.CONTOUR_RING_COLS], axis=(0, 2)))
            vz = f["velz"]
            acc["vconv"].append(np.mean([(vz[:nK, rows, cc] - vz[1:nK + 1, rows, cc]) / dz for cc in (c0 - 1, c1_ + 1)], axis=(0, 2)))
        out[lab] = {k: np.mean(v, axis=0).tolist() for k, v in acc.items()}
    return out


def stage_L(out, log=print):
    """L (prereg §2.2): K1 per column and the replay on C1-on / C1-off -> W4b1h_L.json."""
    if _load_json(out, "W4b1h_L") is not None:
        raise SystemExit("W4b1h_L.json exists (immutable)")
    t0 = time.perf_counter()
    Kd = _load_json(OUT_1G, "W4b1g_Kdev")
    rv = _load_json(OUT_1G, "W4b1g_review")
    res = dict(prereg=PREREG, runs={})
    for lab in ("on", "off"):
        k1 = l_run(lab, replay=False, log=log)
        rp = l_run(lab, replay=True, log=log)
        S = k1["S"]
        ph_idx = S["r"]["phase_index"]
        ph = {}
        for name, (a, b) in ph_idx.items():
            p = g.wall_layer_partition(S["frames"][a:b + 1], fl.RES_BOX_C, S["geo"])
            ph[name] = dict(W_below_top=p["below_top"], W_above_fringe=p["above_fringe_below_top"], W_fringe_or_wet=p["fringe_or_wet_below_top"],
                            W_matches_review=bool(abs(p["below_top"] - rv["contact"][lab][name]["below_top"]) <= 1e-12),
                            U=float(S["r"]["meter"][name]["U"]), K1=_phase_split(k1, a, b), replay=_phase_split(rp, a, b),
                            K1_matches_Kdev=bool(abs(float((k1["E"][a:b].sum(axis=1) * k1["dts"][a:b]).sum()) - Kd["K1"][lab]["E_by_phase"][name]) <= 1e-9),
                            profiles=_profiles(S, k1, a, b))
            log(f"  L C1-{lab} {name}: W_b {ph[name]['W_below_top'] / L:+.3f} (U {ph[name]['U'] / L:.3f}); K1 {ph[name]['K1']['total'] / L:+.3f} "
                f"(head {ph[name]['K1']['k1_head'] / L:+.3f}, seep {ph[name]['K1']['k1_seepage'] / L:+.3f}); replay {ph[name]['replay']['total'] / L:+.3f} "
                f"(res fringe/wet {ph[name]['replay']['res_fringe_or_wet'] / L:+.3f}, above {ph[name]['replay']['res_above_fringe'] / L:+.3f}) L")
        rd = l_reading({k: dict(W=v["W_below_top"], U=v["U"], E1=v["K1"]["total"], E2=v["replay"]["total"]) for k, v in ph.items()})
        res["runs"][lab] = dict(phases=ph, reading=rd, ledger_K1=k1["ledger"], ledger_replay=rp["ledger"],
                                G_L=bool(all(v["K1_matches_Kdev"] for v in ph.values()) and k1["ledger"] <= 1e-6 and rp["ledger"] <= 1e-6))
        log(f"  L C1-{lab}: {rd['verdict']} (shares { {k: (None if r['share'] is None else round(r['share'], 3)) for k, r in rd['phases'].items()} }); "
            f"G-L {res['runs'][lab]['G_L']}")
        del k1, rp, S
    res["G_L"] = all(r["G_L"] for r in res["runs"].values())
    on, off = res["runs"]["on"]["reading"], res["runs"]["off"]["reading"]
    res["prediction"] = dict(on_soil_column=bool(on["verdict"] == "soil column"),
                             off_unchanged=None)                    # filled by the evaluator from C1's rule on both
    res["wall_s"] = time.perf_counter() - t0
    res["units"] = "m^3 over each phase (E + = fill -> soil); profiles m (pressure) and 1/d (convergence)"
    _save_json(out, "W4b1h_L", res)
    return res


# ======================================================================================================================
# F -- C3'' and D with M26 (prereg §2.4)
# ======================================================================================================================
def _pfb_fields_ok(wd, cfg):
    """G-M26 (i): the written FB fields equal the configuration's."""
    ok = {}
    for k, f in (("fbx", cfg.fbx_field()), ("fby", cfg.fby_field()), ("fbz", cfg.fbz_field())):
        p = os.path.join(wd, f"{k}.pfb")
        ok[k] = bool(f is not None and os.path.exists(p) and np.array_equal(fl._read_pfb(p), f))
    return ok


def _sealed_mask(shape, cfg):
    m = np.zeros(shape, bool)
    for (j, i) in tuple(cfg.sump_cells) + tuple(cfg.seal_extra):
        m[:shape[0] - 1, j, i] = True
    return m


def _src_zero_in_sealed(wd, cfg, shape):
    """G-M26 (iv): every source input (every attempt) is zero in the sealed cells."""
    m = _sealed_mask(shape, cfg)
    files = sorted(glob.glob(os.path.join(wd, "src*.pfb")))
    bad = [os.path.basename(f) for f in files if np.any(fl._read_pfb(f)[m] != 0.0)]
    return dict(files=len(files), nonzero=bad, passes=bool(files and not bad))


def m26_checks(kind, tag_dir, ctl_dir, cfg, S_drain, S_eff, C_built, capacity=True):
    """G-M26 (i)-(iv) on one coupled run."""
    rc = fl.RepresentedRun(tag_dir, "coupled.npz")
    rk = fl.RepresentedRun(ctl_dir, "control.npz")
    p0, s0 = rc.state(0)
    C_run = open_top_capacity(p0, s0, rc.por, rc.ss, rc.vol, top_cells(kind))
    m = _sealed_mask((rc.nz, rc.ny, rc.nx), cfg)
    st = lambda rr, i: fl.storage(*rr.state(i), rr.por, rr.ss, rr.vol, m)
    a = st(rc, rc.times.size - 1) - st(rc, 0)
    b = st(rk, rk.times.size - 1) - st(rk, 0)
    w = _w()
    V_max = float(w.chain(cfg, kind, S_eff, profile="discrete")[6]["V_max_total"])     # the run's construction (coupler_for -> chain)
    chk = dict(fields=_pfb_fields_ok(tag_dir, cfg),
               C_top=dict(built=C_built, from_run=C_run, F4=F4[kind], run_equal=bool(abs(C_built - C_run) <= 1e-12),
                          F4_equal=bool(abs(C_built - F4[kind]) <= F4_TOL)),
               S_drain=S_drain, S_drain_built=S_eff, capacity=capacity,
               V_max=dict(total=V_max, passes=bool(abs(V_max - S_eff) <= 1e-12)),
               seal=dict(coupled=float(a), control=float(b), ratio=float(abs(a) / abs(b)) if b else float("inf"), passes=bool(abs(a) <= SEAL_REL * abs(b))),
               placement=_src_zero_in_sealed(tag_dir, cfg, (rc.nz, rc.ny, rc.nx)))
    chk["passes"] = bool(all(chk["fields"].values()) and chk["C_top"]["run_equal"] and chk["C_top"]["F4_equal"] and chk["V_max"]["passes"]
                         and chk["seal"]["passes"] and chk["placement"]["passes"])
    return chk


def stage_C3pp(out, levels=tuple(LEVELS), log=print):
    """C3'' (prereg §2.4): the contour twin with {M23, M24, M25, M26}, the lumped contact, L1 / L2 / L4, fresh controls ->
    W4b1h_C3pp_<level>.json. C3''s construction and readings otherwise (W4b-1g stage_C3p)."""
    import w4b1dd_diag as dd
    import w4b_ladder as w
    import w4b1e_timing as tm
    c1 = _load_json(OUT_1F, "W4b1f_C_C1r")
    c3 = _load_json(OUT_1F, "W4b1f_C_C3")
    T = _load_json(OUT_1G, "W4b1g_T")
    on = c1["on"]
    S_drain = float(c1["S_drain"])
    res_P, res_O = float(c3["resolved"]["end"]["P"]), float(T["contour"]["reduction_end"])
    cfg = m26_cfg("contour")
    S_eff, C = m26_drain("contour", cfg, S_drain)
    tf, tb = T["contour"]["feature"], T["contour"]["control"]
    for lv in levels:
        name = f"W4b1h_C3pp_{lv}"
        if _load_json(out, name) is not None:
            continue
        tag = f"C3pp_{lv}"
        for t_ in (tag, tag + "_ctl"):
            dd._fresh_dir(out, t_)
        t0 = time.perf_counter()
        d = w.pair(out, tag, cfg, "contour", S_eff, log, ic_of=ic_of("contour"), refine=LEVELS[lv], submodel_dt_frac=1.0 / 64,
                   mapping="layers", elevation=True, profile="discrete", feedback=dict(w.FEEDBACK_1D), capacity_law="axial",
                   min_chunk_frac=0.5, contact="lumped")
        rc = fl.RepresentedRun(os.path.join(out, tag), "coupled.npz")
        rk = fl.RepresentedRun(os.path.join(out, tag + "_ctl"), "control.npz")
        zones = fl.zone_masks_represented((rc.nz, rc.ny, rc.nx), sump_col=5, rows=tuple(range(10)), kernel=(4, 6), ring=(3, 7))
        rc.st, rk.st = rc.storages(zones), rk.storages(zones)
        V, pend = fl._network_terms(rc.z)
        times = rc.times
        rows = {}
        for k in ("rain_off", "end"):
            i = rc.st[k]["index"]
            feat = dict(dS_host=rc.st[k]["total"] - rc.st["t0"]["total"], dV_network=float(V[i] - V[0]), pending=float(pend[i]),
                        dPond=rc.st[k]["pond"] - rc.st["t0"]["pond"])
            ctl = dict(dS_host=rk.st[k]["total"] - rk.st["t0"]["total"], dPond=rk.st[k]["pond"] - rk.st["t0"]["pond"])
            rows[k] = dict(t=float(times[i]), P=fl.paired_P(feat, ctl), feature=feat, control=ctl,
                           lane_reduction=float(np.interp(times[i], *np.asarray(rk.z["lane_all"])) - np.interp(times[i], *np.asarray(rc.z["lane_all"]))))
        ex = np.asarray(rc.z["exchange_rate"], float)[1:]
        E_ph = {k: fl._phase_volume(times, ex, tuple(on["phases"][k])) for k in on["phases"]}
        rule = fl.c1_rule(E_ph, {k: m["W"] for k, m in on["meter"].items()}, {k: m["U"] for k, m in on["meter"].items()})
        prev = _load_json(OUT_1G, f"W4b1g_C3p_{lv}")
        dP = rows["end"]["P"] - float(prev["states"]["end"]["P"])
        within = dict(storage=bool(abs(rows["end"]["P"] - res_P) <= 0.03 * abs(res_P)),
                      overlandsum=bool(abs(rows["end"]["lane_reduction"] - res_O) <= 0.03 * abs(res_O)))
        led = fl._json(rc.z, "coupler_ledger")
        lane_f, lane_c = np.asarray(rc.z["lane_all"]), np.asarray(rk.z["lane_all"])
        r = dict(level=lv, M26=dict(S_drain=S_drain, S_eff=S_eff, C_top=C), wall_s=time.perf_counter() - t0, states=rows, E_by_phase=E_ph, rule=rule,
                 dP_end_vs_C3p=dP, dP_in_range=bool(-5.5 * L <= dP <= -3.4 * L), within_3pct=within,
                 prediction_holds=bool(-5.5 * L <= dP <= -3.4 * L and within["storage"] and within["overlandsum"] and rule["verdict"] == "contact fails"),
                 Ex=dict(storage=rows["end"]["P"] - res_P, overlandsum=rows["end"]["lane_reduction"] - res_O), resolved=dict(P=res_P, overlandsum=res_O),
                 G_C=dict(host_resid_over_rain=float(d["coupled"]["resid_over_rain"]), network_closure=tm.network_closure(rc.z, led),
                          passes=bool(abs(float(d["coupled"]["resid_over_rain"])) <= 1e-3 and abs(tm.network_closure(rc.z, led)) <= 1e-8)),
                 G_M26=m26_checks("contour", os.path.join(out, tag), os.path.join(out, tag + "_ctl"), cfg, S_drain, S_eff, C),
                 flags=g.flag_table(rc.z), sliver=g.sliver_readings(times, np.asarray(rc.z["spill"], float)),
                 hydro=dict(represented=g.hydro_metrics(lane_f[0], lane_f[1], lane_c[0], lane_c[1]),
                            resolved=g.hydro_metrics(tf["edges"], tf["edge_cum"], tb["edges"], tb["edge_cum"])),
                 coupled={k: v for k, v in d["coupled"].items() if not isinstance(v, (list, dict))},
                 control={k: v for k, v in d["control"].items() if not isinstance(v, (list, dict))})
        _save_json(out, name, r)
        log(f"  C3'' {lv}: P {rows['end']['P'] / L:.3f} L vs {res_P / L:.3f} (dP {dP / L:+.3f} vs C3'); overlandsum {rows['end']['lane_reduction'] / L:.3f} vs "
            f"{res_O / L:.3f}; within 3 %: {within}; {rule['verdict']}; G-C {r['G_C']['passes']}; G-M26 {r['G_M26']['passes']}; {r['wall_s']:.0f} s")


def d_runs():
    """D (prereg §2.4): M26 at L1 / L2 / L4; the tail seal alone at L4."""
    return [(f"m26_{lv}", lv, dict(tail=True, capacity=True)) for lv in LEVELS] + [("tail_L4", "L4", dict(tail=True, capacity=False))]


def stage_D(out, only=None, log=print):
    """D (prereg §2.4): V2b with {M23, M24, M25, M26}, the lumped contact; fresh matched controls -> W4b1h_D_<run>.json."""
    import w4b1dd_diag as dd
    import w4b_ladder as w
    import w4b1e_timing as tm
    Td = _load_json(OUT_1G, "W4b1g_Tdense")
    band = tuple(Td["band"])
    S_drain = float(w.REF["v2b_s_drain"])
    for name, lv, spec in d_runs():
        if only and name not in only.split(","):
            continue
        if _load_json(out, f"W4b1h_D_{name}") is not None:
            continue
        cfg = m26_cfg("pad", tail=spec["tail"])
        S_eff, C = m26_drain("pad", cfg, S_drain, capacity=spec["capacity"])
        tag = f"D_{name}"
        for t_ in (tag, tag + "_ctl"):
            dd._fresh_dir(out, t_)
        t0 = time.perf_counter()
        d = w.pair(out, tag, cfg, "pad", S_eff, log, refine=g.D_REFINE[lv], submodel_dt_frac=1.0 / 64, mapping="layers", elevation=True,
                   profile="discrete", feedback=dict(w.FEEDBACK_1D), capacity_law="axial", min_chunk_frac=0.5, contact="lumped")
        z = fl._npz(os.path.join(out, tag, "coupled.npz"))
        zc = fl._npz(os.path.join(out, tag + "_ctl", "control.npz"))
        led = fl._json(z, "coupler_ledger")
        b = tm.books(z, led)
        lf, lc = np.asarray(z["lane_all"]), np.asarray(zc["lane_all"])
        gf, gc = np.asarray(z["lane_gap"]), np.asarray(zc["lane_gap"])
        prev = _load_json(OUT_1G, f"W4b1g_D_full_{lv}")
        res = dict(run=name, level=lv, spec=spec, M26=dict(S_drain=S_drain, S_eff=S_eff, C_top=C), wall_s=time.perf_counter() - t0,
                   dQ_gap_m3=d["dQ_gap_m3"], dQ_all_m3=d["dQ_all_m3"], band=list(band), inside_band=bool(band[0] <= d["dQ_gap_m3"] <= band[1]),
                   d_arrest_vs_W4b1g=d["dQ_gap_m3"] - prev["dQ_gap_m3"], d_all_vs_W4b1g=d["dQ_all_m3"] - prev["dQ_all_m3"],
                   gap_reduction_0p2=float(np.interp(0.2, *gc) - np.interp(0.2, *gf)),
                   host_resid_over_rain=float(d["coupled"]["resid_over_rain"]), control_resid_over_rain=float(d["control"]["resid_over_rain"]),
                   network_closure=tm.network_closure(z, led), schedule_identity=bool(d["control"]["schedule_identity"]),
                   storm_exchange=float(b["storm"]["exchange"]), storm_exchange_wet=float(b["storm"]["exchange_wet"]),
                   recession_exchange=float(b["recession"]["exchange"]), partition=tm.storm_partition(z, led), ledger=led,
                   flags=g.flag_table(z), sliver=g.sliver_readings(np.asarray(z["times"], float), np.asarray(z["spill"], float)),
                   hydro=dict(all=g.hydro_metrics(lf[0], lf[1], lc[0], lc[1]), gap=g.hydro_metrics(gf[0], gf[1], gc[0], gc[1]),
                              per_chunk=g.per_chunk_peak(lf[0], lf[1])),
                   coupled={k: v for k, v in d["coupled"].items() if not isinstance(v, (list, dict))},
                   control={k: v for k, v in d["control"].items() if not isinstance(v, (list, dict))})
        res["G_D"] = bool(abs(res["host_resid_over_rain"]) <= 1e-3 and abs(res["network_closure"]) <= 1e-8 and res["schedule_identity"])
        res["G_M26"] = m26_checks("pad", os.path.join(out, tag), os.path.join(out, tag + "_ctl"), cfg, S_drain, S_eff, C, capacity=spec["capacity"])
        if not spec["capacity"]:
            res["G_M26"]["C_top"]["note"] = "the tail-only attribution builds the chain on S_drain; C_top recorded, not deducted"
        _save_json(out, f"W4b1h_D_{name}", res)
        log(f"  D {name}: arrest {d['dQ_gap_m3'] / L:.3f} L ({res['d_arrest_vs_W4b1g'] / L:+.3f} vs W4b-1g; T' {band}: {res['inside_band']}); "
            f"all lanes {d['dQ_all_m3'] / L:.3f} L; storm exchange {res['storm_exchange'] / L:+.3f} L; G-D {res['G_D']}; G-M26 {res['G_M26']['passes']}; "
            f"{res['wall_s']:.0f} s")


# ======================================================================================================================
# D's storage over matched volumes and the evaluator
# ======================================================================================================================
def stage_Dstore(out, runs=None, log=print):
    """D's paired storage over matched volumes (record §11.6's parts, unchanged definitions, so M26 shows as the moved
    terms) at rain-off and the end, against the dense reference's archived parts (W4b1g_review_storage.json) ->
    W4b1h_D_storage.json."""
    if _load_json(out, "W4b1h_D_storage") is not None:
        raise SystemExit("W4b1h_D_storage.json exists (immutable)")
    rs = _load_json(OUT_1G, "W4b1g_review_storage")
    res_side = rs["resolved"]
    runs = runs or [n for n, _lv, _s in d_runs()]
    out_d = dict(prereg=PREREG, resolved="W4b1g_review_storage.json (the dense amp864 / base parts)", runs={})
    for name in runs:
        rc = fl.RepresentedRun(os.path.join(out, f"D_{name}"), "coupled.npz")
        rk = fl.RepresentedRun(os.path.join(out, f"D_{name}_ctl"), "control.npz")
        parts = g._rep_parts((rc.nz, rc.ny, rc.nx))
        V, pend = fl._network_terms(rc.z)
        sides = {}
        for lab, rr in (("f", rc), ("c", rk)):
            p0, s0 = rr.state(0)
            b0 = _parts_storage(p0, s0, rr.por, rr.ss, rr.vol, parts)
            sides[lab] = {}
            for k in ("rain_off", "end"):
                i = rr.index_rain_off() if k == "rain_off" else rr.times.size - 1
                p, s = rr.state(i)
                d = {q: v - b0[q] for q, v in _parts_storage(p, s, rr.por, rr.ss, rr.vol, parts).items()}
                d["pond"] = fl.pond_volume(p, rr.dx, rr.dy) - fl.pond_volume(p0, rr.dx, rr.dy)
                d["t"] = float(rr.times[i])
                if lab == "f":
                    d["network"] = float(V[i] - V[0] + pend[i])
                sides[lab][k] = d
        dec = {}
        for k in ("rain_off", "end"):
            rf = {q: sides["f"][k][q] for q in ("sealed", "sump_top", "tail", "outside", "pond", "network")}
            rcc = {q: sides["c"][k][q] for q in ("sealed", "sump_top", "tail", "outside", "pond")}
            sf = {q: res_side["amp864"][k][q] for q in ("fill", "outside", "pond")}
            sc = {q: res_side["base"][k][q] for q in ("fill_sealed", "fill_top", "fill_tail", "outside", "pond")}
            dec[k] = g.paired_decomposition(dict(f=rf, c=rcc), dict(f=sf, c=sc))
            log(f"  storage D_{name} {k}: excess {dec[k]['excess'] / L:+.3f} L = "
                + ", ".join(f"{q} {dec[k][q] / L:+.3f}" for q in ("network_vs_fill", "footprint_sealed", "footprint_top", "footprint_tail", "outside", "pond")))
        out_d["runs"][name] = dict(sides=sides, decomposition=dec)
    out_d["units"] = "m^3 (storage change from t = 0); + = the represented side holds more"
    _save_json(out, "W4b1h_D_storage", out_d)
    return out_d


def stage_A1(out, log=print):
    """The A1 v2 table on D's M26 runs against the dense reference (W4b-1g's table_A1_v2) -> W4b1h_D_A1.json."""
    if _load_json(out, "W4b1h_D_A1") is not None:
        raise SystemExit("W4b1h_D_A1.json exists (immutable)")
    Td = _load_json(OUT_1G, "W4b1g_Tdense")
    pad = _load_json(OUT_1G, "W4b1g_review")["pad"]
    t = g.table_A1_v2(out, Td, pad, prefix="D_m26_", json_prefix="W4b1h_")
    t["note"] = t["note"].replace("W4b-1g D_full_<lv>", "W4b-1h D_m26_<lv>")
    _save_json(out, "W4b1h_D_A1", t)
    return t


def phase_call(E, W, U, agree=AGREE, fail=fl.C_RULE["fail"]):
    """C1's per-phase call on the matched (below-top) meter: 'agrees' / 'partial' / 'fails' (C1's rule's thresholds)."""
    scale = max(abs(W), 2 * U)
    err = abs(E - W)
    sign_ok = (abs(W) <= 2 * U) or (np.sign(E) == np.sign(W))
    if (not sign_ok) or err > fail * scale:
        return "fails"
    return "agrees" if err <= agree * scale else "partial"


def evaluate(out, log=print):
    """Every gate, reading and registered prediction of the package from its archives -> W4b1h_gates.json (written once)."""
    if _load_json(out, "W4b1h_gates") is not None:
        raise SystemExit("W4b1h_gates.json exists (immutable)")
    I1, I2, Lr = _load_json(out, "W4b1h_I1"), _load_json(out, "W4b1h_I2"), _load_json(out, "W4b1h_L")
    C = {lv: _load_json(out, f"W4b1h_C3pp_{lv}") for lv in LEVELS}
    D = {n: _load_json(out, f"W4b1h_D_{n}") for n, _lv, _s in d_runs()}
    ST = _load_json(out, "W4b1h_D_storage")
    Td = _load_json(OUT_1G, "W4b1g_Tdense")
    band = tuple(Td["band"])
    G = dict(G_I1=I1["G_I1"], G_I2=I2["G_I2"]["passes"], G_L=Lr["G_L"],
             G_M26={**{f"C3pp_{lv}": C[lv]["G_M26"]["passes"] for lv in LEVELS}, **{f"D_{n}": D[n]["G_M26"]["passes"] for n in D}},
             G_C={lv: C[lv]["G_C"]["passes"] for lv in LEVELS}, G_D={n: D[n]["G_D"] for n in D})
    # L: C1-off's calls unchanged by the replay
    off = Lr["runs"]["off"]["phases"]
    calls = {k: dict(K1=phase_call(v["K1"]["total"], v["W_below_top"], v["U"]), replay=phase_call(v["replay"]["total"], v["W_below_top"], v["U"]))
             for k, v in off.items()}
    arrests = {lv: D[f"m26_{lv}"]["dQ_gap_m3"] for lv in LEVELS}
    d_arr = {lv: D[f"m26_{lv}"]["d_arrest_vs_W4b1g"] for lv in LEVELS}
    tail = D["tail_L4"]["dQ_gap_m3"] - _load_json(OUT_1G, "W4b1g_D_full_L4")["dQ_gap_m3"]
    g02 = {lv: D[f"m26_{lv}"]["gap_reduction_0p2"] for lv in LEVELS}
    ro = ST["runs"]["m26_L4"]["decomposition"]["rain_off"]["excess"]
    bk, ft = I2["represented"]["books"]["storm"], I2["resolved"]["storm"]["FT"]
    gap_lit = bk["captured"] - bk["spill"] - bk["return_"] - ft["top_in"]
    gap_cor = bk["captured"] - bk["return_"] - ft["top_in"]                 # §7 deviation 1
    I2_tab = matched_table(I2["resolved"], I2["represented"])               # the corrected matched table from the archived books
    pred = dict(
        I1=I1["prediction_holds"],
        I2=dict(deeper=I2["predictions"]["deeper_holds"], intake_gap_as_written=gap_lit, intake_gap_as_written_holds=bool(gap_lit >= 120 * L),
                intake_gap_corrected=gap_cor, intake_gap_corrected_holds=bool(gap_cor >= 120 * L), matched_corrected=I2_tab),
        L=dict(on_soil_column=bool(Lr["runs"]["on"]["reading"]["verdict"] == "soil column"), on_verdict=Lr["runs"]["on"]["reading"]["verdict"],
               off_verdict=Lr["runs"]["off"]["reading"]["verdict"], off_calls=calls,
               off_unchanged=bool(all(c["K1"] == c["replay"] for c in calls.values()))),
        M26=bool(all(G["G_M26"].values())),
        C3pp={lv: C[lv]["prediction_holds"] for lv in LEVELS},
        D=dict(arrests=arrests, d_vs_W4b1g=d_arr,
               in_registered_range={lv: bool(146.7 * L <= arrests[lv] <= 152.7 * L) for lv in LEVELS},
               d_in_range={lv: bool(-17 * L <= d_arr[lv] <= -11 * L) for lv in LEVELS},
               inside_T={lv: bool(band[0] <= arrests[lv] <= band[1]) for lv in LEVELS},
               spread=float(max(arrests.values()) - min(arrests.values())), spread_holds=bool(max(arrests.values()) - min(arrests.values()) <= 1.25 * L),
               rain_off_excess_L4=ro, rain_off_holds=bool(abs(ro) <= 3 * L),
               tail_attribution=tail, tail_holds=bool(-6 * L <= tail <= -3 * L),
               capacity_attribution=D["m26_L4"]["dQ_gap_m3"] - D["tail_L4"]["dQ_gap_m3"],
               gap_0p2=g02, transient_unconverged=bool(abs(g02["L4"] - g02["L2"]) > 1.25 * L)))
    res = dict(prereg=PREREG, gates=G, predictions=pred, band=list(band),
               all_gates_pass=bool(G["G_I1"] and G["G_I2"] and G["G_L"] and all(G["G_M26"].values()) and all(G["G_C"].values()) and all(G["G_D"].values())))
    _save_json(out, "W4b1h_gates", res)
    log(json.dumps(dict(gates=G, predictions=pred), indent=1, default=float)[:6000])
    return res


# ======================================================================================================================
# The Codex review (validation/sanity/W4b-1h_critical_review__2026-10-04.md): read only, every number recomputed from the
# archives -> W4b1h_review.json (record §10). No native run; no gate, reading or cited archive changes.
# ======================================================================================================================
REVIEW = "validation/sanity/W4b-1h_critical_review__2026-10-04.md"
C1_GROUPS = {"0-5": list(range(0, 6)), "6-11": list(range(6, 12)), "12-14": list(range(12, 15))}
TOP_TIMES = (0.050344, 0.100688, 0.129766, 0.2005, 0.9)                 # the review's §2 states on D m26 L4 [d]


def depth_errors(model, resolved, groups=C1_GROUPS):
    """Per-layer model - resolved over the same layers [m^3]: the net error, the sum of |layer errors| (what the net hides)
    and the grouped-depth values and errors."""
    m, r = np.asarray(model, float), np.asarray(resolved, float)
    e = m - r
    grp = {k: dict(model=float(m[list(ix)].sum()), resolved=float(r[list(ix)].sum()), error=float(e[list(ix)].sum())) for k, ix in groups.items()}
    return dict(net=float(e.sum()), abs_sum=float(np.abs(e).sum()), groups=grp, grouped_abs_sum=float(sum(abs(v["error"]) for v in grp.values())))


def wall_parts_by_layer(frames, box, k0, k1, geom):
    """Per wall part (fl.WALLS) and layer k0..k1, the phase integral [m^3] (+ = out of the volume): cv_meter's face rates,
    initial zero-velocity rule and trapezoid, kept apart by part."""
    t = np.array([f["t"] for f in frames], float)
    rates = []
    for f in frames:
        ok = bool(np.any(f["velx"]) or np.any(f["vely"]) or np.any(f["velz"]))
        rates.append(cv_rates(f["velx"], f["vely"], f["velz"], box, k0, k1, geom["dx"], geom["dy"], geom["dz"], geom["dzs"]) if ok else None)
    for i in reversed(range(len(rates))):
        if rates[i] is None:
            if i + 1 >= len(rates) or rates[i + 1] is None:
                raise ValueError(f"frame {i}: no velocity field and no later frame to take it from")
            rates[i] = rates[i + 1]
    w = 0.5 * np.diff(t)
    out = {}
    for part in fl.WALLS:
        y = np.array([r[part].sum(axis=1) for r in rates])                 # (frames, layers)
        out[part] = (w[:, None] * (y[1:] + y[:-1])).sum(axis=0).tolist()
    return out


def bands_by_part(parts, bands, k0=0):
    """{band: sides, ends, end_lo, end_hi, all} from wall_parts_by_layer's per-layer integrals [m^3]."""
    out = {}
    for b, idx in bands.items():
        ix = [k - k0 for k in idx]
        v = {q: float(np.asarray(parts[q])[ix].sum()) for q in fl.WALLS}
        out[b] = dict(sides=v["side_lo"] + v["side_hi"], ends=v["end_lo"] + v["end_hi"], end_lo=v["end_lo"], end_hi=v["end_hi"])
        out[b]["all"] = out[b]["sides"] + out[b]["ends"]
    return out


def capacity_law_removed(C, S_drain, V):
    """M26 (b) in the vessel: at the heads where the M26 chain holds V, the chain on S_drain holds V S_drain / (S_drain - C);
    the storage removed = C V / (S_drain - C) [m^3]. It equals C only at full storage."""
    return C * V / (S_drain - C)


def uniform_depth_shift(V, S_drain, C, w, D, L_tot):
    """The depth difference at a uniform inventory V, the M26 vessel minus the vessel on S_drain [m]."""
    n0, nf = S_drain / (w * D * L_tot), (S_drain - C) / (w * D * L_tot)
    return V / (nf * w * L_tot) - V / (n0 * w * L_tot)


def paired_components(rep, res, t):
    """The paired reduction's discrepancy at t split by lane; rep / res = (control (t, cum), feature (t, cum)) [m^3]:
    discrepancy = rep reduction - res reduction = control (rep - res) - feature (rep - res)."""
    at = lambda s: float(np.interp(t, *s))
    c, f = at(rep[0]) - at(res[0]), at(rep[1]) - at(res[1])
    return dict(t=float(t), control=c, feature=f, discrepancy=c - f, rep_reduction=at(rep[0]) - at(rep[1]), res_reduction=at(res[0]) - at(res[1]))


def _review_contact(out):
    """Review §1: K1's and the replay's C1 exchange against the resolved walls by layer (0-14) and grouped depth; the
    moving-mask split beside it (L: interval-start masks; resolved: frame masks, trapezoid)."""
    rv, Lr = _load_json(OUT_1G, "W4b1g_review"), _load_json(out, "W4b1h_L")
    res = {}
    for lab in ("on", "off"):
        res[lab] = {}
        for name, ph in Lr["runs"][lab]["phases"].items():
            r = np.asarray(rv["contact"][lab][name]["per_layer"], float)[:len(ph["K1"]["per_layer"])]
            d = dict(resolved_per_layer=r.tolist(), reproduces_W=bool(abs(r.sum() - ph["W_below_top"]) <= 1e-12),
                     masks=dict(resolved_above_fringe=ph["W_above_fringe"], resolved_fringe_or_wet=ph["W_fringe_or_wet"],
                                K1_above_fringe=ph["K1"]["res_above_fringe"], K1_fringe_or_wet=ph["K1"]["res_fringe_or_wet"],
                                replay_above_fringe=ph["replay"]["res_above_fringe"], replay_fringe_or_wet=ph["replay"]["res_fringe_or_wet"]))
            for m in ("K1", "replay"):
                d[m] = dict(depth_errors(ph[m]["per_layer"], r), per_layer=ph[m]["per_layer"])
            res[lab][name] = d
    return res


def _review_top_storage(out):
    """Review §2: on D m26 L4, the 21 open top cells' storage rise against the storage M26 (b) removes from the vessel law at
    the same heads; the depth shift at a uniform 100 L."""
    w = _w()
    d = _load_json(out, "W4b1h_D_m26_L4")
    C, S = float(d["M26"]["C_top"]), float(d["M26"]["S_drain"])
    rr = fl.RepresentedRun(os.path.join(out, "D_m26_L4"), "coupled.npz")
    V, pend = fl._network_terms(rr.z)
    m = np.zeros((rr.nz, rr.ny, rr.nx), bool)
    for (j, i) in top_cells("pad"):
        m[rr.nz - 1, j, i] = True
    p0, s0 = rr.state(0)
    b0 = fl.storage(p0, s0, rr.por, rr.ss, rr.vol, m)
    rows = []
    for tq in TOP_TIMES:
        i = int(np.argmin(np.abs(rr.times - tq)))
        p, s = rr.state(i)
        inv = float(V[i] - V[0])
        rows.append(dict(t=float(rr.times[i]), index=i, vessel_inventory=inv, pending=float(pend[i]),
                         top_storage=fl.storage(p, s, rr.por, rr.ss, rr.vol, m) - b0, removed_from_vessel_law=capacity_law_removed(C, S, inv)))
    cfg = m26_cfg("pad")
    info = w.chain(cfg, "pad", S - C, profile="discrete")[6]
    return dict(run="D_m26_L4", C_top=C, S_drain=S, rows=rows, D=info["D"], L_total=info["L_total"], w=cfg.dx,
                depth_shift_at_100L=uniform_depth_shift(0.1, S, C, cfg.dx, info["D"], info["L_total"]),
                note="vessel_inventory = V(t) - V(0) without pending; top_storage = the 21 top cells' storage rise (fl.storage)")


def _review_pad(out, log=print):
    """Review §3: the dense reference's below-top bands split side-only / ends (end_lo = row 0's face, end_hi = row 20 | 21);
    the like-position intake comparisons (surface; below the top layer) on the registered run and on M26."""
    I2, I2m = _load_json(out, "W4b1h_I2"), _load_json(out, "W4b1h_I2_M26")
    dense = os.path.join(OUT_1G, "T_dense", "runs")
    run = fl.ResolvedRun("amp864", dense, name=g._dense_name("amp864"))
    res = {}
    for ph, key in (("storm", "storm"), ("recession", "rec")):
        fr = run.frames(key)
        geom = run.geom(fr[0]["press"])
        lo = bands_by_part(wall_parts_by_layer(fr, fl.FILL_BOX, PAD_FB[0], PAD_FB[1], geom), dict(PAD_BANDS_FB, below_top=list(range(PAD_FB[0], PAD_FB[1] + 1))), k0=PAD_FB[0])
        top = bands_by_part(wall_parts_by_layer(fr, fl.FILL_BOX, PAD_FT[0], PAD_FT[1], geom), {"top": [PAD_FT[0]]}, k0=PAD_FT[0])["top"]
        fb, ft = I2["resolved"][ph]["FB"], I2["resolved"][ph]["FT"]
        ok = bool(all(abs(lo[k]["all"] - fb["bands"][k]) <= 1e-12 for k in PAD_BANDS_FB) and abs(lo["below_top"]["ends"] - fb["ends"]) <= 1e-12
                  and abs(lo["below_top"]["sides"] - fb["sides"]) <= 1e-12 and abs(top["all"] - ft["walls"]) <= 1e-12)
        res[ph] = dict(below_top=lo, top=top, reproduces_I2=ok)
        log(f"  review pad {ph}: " + "; ".join(f"{k} sides {v['sides'] / L:+.3f} ends {v['ends'] / L:+.3f} (row 0 {v['end_lo'] / L:+.3f}, "
                                               f"row 20|21 {v['end_hi'] / L:+.3f}) all {v['all'] / L:+.3f}" for k, v in lo.items())
            + f"; top layer sides {top['sides'] / L:+.3f} ends {top['ends'] / L:+.3f}; reproduces I-2 {ok}")
        del fr
    like = {}
    for k, t in (("W4b1g_full_L4", matched_table(I2["resolved"], I2["represented"])), ("m26_L4", I2m["matched"])):
        st = t["storm"]
        like[k] = dict(surface=dict(represented=st["surface_intake"]["represented"], resolved=st["surface_intake"]["resolved"]),
                       below_top=dict(represented=st["cut"]["represented"], resolved=st["cut"]["resolved"]),
                       mixed_registered=dict(represented=st["surface_intake"]["represented_capture_net"], resolved=st["surface_intake"]["resolved"]))
        for q in like[k].values():
            q["gap"] = q["represented"] - q["resolved"]
        log(f"  review like positions {k}: " + "; ".join(f"{q} {v['represented'] / L:.2f} vs {v['resolved'] / L:.2f} ({v['gap'] / L:+.2f})" for q, v in like[k].items()))
    res["like_positions"] = like
    return res


def _review_closures(out, log=print):
    """Review §4: every I-2 sub-volume's closure on the dense reference; the C1 below-top (layers 0-14) volumes' closure by
    phase on the new meter against C1's whole-fill U."""
    I2, Lr = _load_json(out, "W4b1h_I2"), _load_json(out, "W4b1h_L")
    i2 = {ph: {cv: dict(closure=v["closure"], gross_intake=v["gross_intake"], rel=(v["closure"] / v["gross_intake"] if v["gross_intake"] else None),
                        validated=v["validated"]) for cv, v in I2["resolved"][ph].items()} for ph in ("storm", "recession")}
    c1 = _load_json(OUT_1F, "W4b1f_C_C1r")
    cvs = {}
    for lab in ("on", "off"):
        r = c1[lab]
        frames = fl.resolved_series(r["wd"], r["run"])
        geo = fl.resolved_geom(r["wd"], r["run"])
        nz = frames[0]["press"].shape[0]
        cvs[lab] = {}
        for name, (a, b) in r["phase_index"].items():
            cv = cv_meter(frames[a:b + 1], fl.RES_BOX_C, 0, nz - 2, geo)
            cvs[lab][name] = dict(closure=cv["closure"], gross_intake=cv["gross_intake"], validated=cv["validated"], walls=cv["walls"], cut=cv["cut"],
                                  dS=cv["dS"], U_whole_fill=float(r["meter"][name]["U"]),
                                  walls_reproduce_W=bool(abs(cv["walls"] - Lr["runs"][lab]["phases"][name]["W_below_top"]) <= 1e-12))
            log(f"  review C1-{lab} {name} below-top CV: closure {cv['closure'] / L:+.3f} L on gross {cv['gross_intake'] / L:.3f} L "
                f"(whole-fill U {cvs[lab][name]['U_whole_fill'] / L:.3f}); walls = W_b {cvs[lab][name]['walls_reproduce_W']}")
        del frames
    return dict(I2=i2, C1_below_top=cvs)


def _review_early(out, log=print):
    """Review §5: the paired gap discrepancy at each level's largest-curve-gap time split control / feature; the all-lane
    discrepancy at the same time; the storm increments (rain-off) beside the dense reference."""
    Td = _load_json(OUT_1G, "W4b1g_Tdense")
    b, f = Td["runs"]["base"], Td["runs"]["amp864"]
    res_d = {k: ((b["edges"], b["lanes_cum"][k]), (f["edges"], f["lanes_cum"][k])) for k in ("gap", "all")}
    rows = {r["quantity"]: r for r in _load_json(out, "W4b1h_D_A1")["rows"]}
    cg = rows["dQ_gap: largest |represented - dense| on the union of times"]
    res = dict(levels={})
    for lv in LEVELS:
        z = fl._npz(os.path.join(out, f"D_m26_{lv}", "coupled.npz"))
        zc = fl._npz(os.path.join(out, f"D_m26_{lv}_ctl", "control.npz"))
        rep = {k: ((np.asarray(zc[f"lane_{k}"])[0], np.asarray(zc[f"lane_{k}"])[1]), (np.asarray(z[f"lane_{k}"])[0], np.asarray(z[f"lane_{k}"])[1]))
               for k in ("gap", "all")}
        t = float(cg["at_time"][lv])
        gp, al = paired_components(rep["gap"], res_d["gap"], t), paired_components(rep["all"], res_d["all"], t)
        res["levels"][lv] = dict(t=t, gap=gp, all=al, reproduces_curve_gap=bool(abs(gp["discrepancy"] - cg["signed"][lv]) <= 1e-12))
        log(f"  review early {lv} @ {t:.6f} d: gap {gp['discrepancy'] / L:+.3f} = control {gp['control'] / L:+.3f} - feature {gp['feature'] / L:+.3f} L; "
            f"all lanes {al['discrepancy'] / L:+.3f} L; reproduces {res['levels'][lv]['reproduces_curve_gap']}")
    inc = rows["dQ_gap increment, storm"]
    res["storm_increment"] = dict(values=inc["values"], dense=inc["resolved_dense"])
    return res


def stage_review(out, log=print):
    """The Codex review's numbers from the archives -> W4b1h_review.json (written once)."""
    if _load_json(out, "W4b1h_review") is not None:
        raise SystemExit("W4b1h_review.json exists (immutable)")
    t0 = time.perf_counter()
    r = dict(review=REVIEW, prereg=PREREG, contact=_review_contact(out), top_storage=_review_top_storage(out))
    for lab, ph in r["contact"].items():
        for name, d in ph.items():
            log(f"  review C1-{lab} {name}: " + "; ".join(f"{m} net {d[m]['net'] / L:+.3f} |layers| {d[m]['abs_sum'] / L:.3f} "
                                                        f"(12-14 {d[m]['groups']['12-14']['model'] / L:+.3f} vs {d[m]['groups']['12-14']['resolved'] / L:+.3f})"
                                                        for m in ("K1", "replay"))
                + f"; masks res above {d['masks']['resolved_above_fringe'] / L:+.3f} replay above {d['masks']['replay_above_fringe'] / L:+.3f}")
    for row in r["top_storage"]["rows"]:
        log(f"  review top storage @ {row['t']:.6f} d: vessel {row['vessel_inventory'] / L:.3f} L, top cells {row['top_storage'] / L:.3f} L, "
            f"removed from the vessel law {row['removed_from_vessel_law'] / L:.3f} L")
    log(f"  review depth shift at a uniform 100 L: {r['top_storage']['depth_shift_at_100L'] * 1e3:.2f} mm")
    r["pad"] = _review_pad(out, log=log)
    r["closures"] = _review_closures(out, log=log)
    r["early"] = _review_early(out, log=log)
    r["reproduced"] = dict(contact_W=all(d["reproduces_W"] for ph in r["contact"].values() for d in ph.values()),
                           pad_bands=all(r["pad"][ph]["reproduces_I2"] for ph in ("storm", "recession")),
                           C1_walls=all(d["walls_reproduce_W"] for ph in r["closures"]["C1_below_top"].values() for d in ph.values()),
                           curve_gap=all(v["reproduces_curve_gap"] for v in r["early"]["levels"].values()))
    r["units"] = "m^3; walls + = out of the volume (fill -> soil); the represented exchange + = network -> host"
    r["wall_s"] = time.perf_counter() - t0
    _save_json(out, "W4b1h_review", r)
    log(f"  review: reproduced {r['reproduced']}; {r['wall_s']:.0f} s")
    return r


STAGES = {"I1": stage_I1, "I2": stage_I2, "L": stage_L, "C3pp": stage_C3pp, "D": stage_D, "Dstore": stage_Dstore, "A1": stage_A1,
          "I2m": lambda out, log=print: stage_I2(out, run_dir=os.path.join(out, "D_m26_L4"), name="W4b1h_I2_M26", log=log),
          "W4b1h_summary": evaluate, "review": stage_review}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stage", required=True, help="comma-separated: " + ", ".join(STAGES))
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--levels", default=None, help="C3pp: comma-separated levels (default all)")
    ap.add_argument("--only", default=None, help="D: comma-separated run names (m26_L1, m26_L2, m26_L4, tail_L4)")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    for st in a.stage.split(","):
        t0 = time.perf_counter()
        logf = open(os.path.join(a.out, f"{st}.log" if not (a.levels or a.only) else f"{st}_{a.levels or a.only}.log"), "a")

        def log(msg, _f=logf):
            print(msg, flush=True)
            _f.write(msg + "\n")
            _f.flush()
        log(f"[W4b-1h {st}]")
        if st == "C3pp":
            STAGES[st](a.out, levels=tuple(a.levels.split(",")) if a.levels else tuple(LEVELS), log=log)
        elif st == "D":
            STAGES[st](a.out, only=a.only, log=log)
        else:
            STAGES[st](a.out, log=log)
        log(f"  {st}: {time.perf_counter() - t0:.0f} s")
        logf.close()


if __name__ == "__main__":
    main()
