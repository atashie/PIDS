#!/usr/bin/env python3
"""W4b-1j (docs/plans/2026-10-05-W4b-1j-top-layer-resolution-then-M27-prereg.md): stage R -- C1 at four grids.

    R        C1-on feature / base and C1-off feature on G0, G1, G2, Gz, each in a fresh directory
             -> ~/parflow-runs/w4b1j/R/<grid>_<case>/, W4b1j_R_run_<grid>_<case>.json
    R_read   the gates, the quantities T / B / I_T / O by grid, the readings and the decision -> W4b1j_R.json

The archived C1 runs (~/parflow-runs/w4b1f/C1_on, C1_off, C3_res_base) and W4b-1g's contact meter are read only. A JSON
once written is not rewritten.

    PARFLOW_DIR=~/parflow/install .venv/bin/python parflow/cases/w4b1j.py --stage R,R_read --out ~/parflow-runs/w4b1j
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

import contour_box as cb                                            # noqa: E402  (the resolved contour deck)
import w4b1f_loam as fl                                            # noqa: E402  (the C1 phases, A2's meter, the frames)

PREREG = "docs/plans/2026-10-05-W4b-1j-top-layer-resolution-then-M27-prereg.md"
OUT = os.path.expanduser("~/parflow-runs/w4b1j")
OUT_1F = os.path.expanduser("~/parflow-runs/w4b1f")
OUT_1G = os.path.expanduser("~/parflow-runs/w4b1g")
L = fl.L
GRIDS = dict(G0=dict(nx=48, dx=0.0625, nz=16, dz=0.0625), G1=dict(nx=96, dx=0.03125, nz=16, dz=0.0625),
             G2=dict(nx=192, dx=0.015625, nz=16, dz=0.0625), Gz=dict(nx=96, dx=0.03125, nz=32, dz=0.03125))   # prereg §1.1
TOP_DEPTH = 0.0625                                                 # "the top 0.0625 m"
TAU = dict(pathway=0.10, outcome=0.05)                             # prereg §1.4
WIN_ON = {"filling": (0.0, 0.15), "full": (0.15, 0.66), "drain-down": (0.66, 0.9)}   # the archived G0 phases (§1.3)
WIN_OFF = {"filling": (0.0, 0.3), "drain-down": (0.3, 0.9)}
O_TIMES = (0.15, 0.6, 0.9)
PROFILE_TIMES = (0.06, 0.09, 0.12)
CASES = {"on": (fl.C_STORM, True), "base": (fl.C_STORM, False), "off": (fl.C_SUPPLY, True)}
ARCH = dict(on=("C1_on", fl.C_STORM), base=("C3_res_base", fl.C_STORM), off=("C1_off", fl.C_SUPPLY))
AT, ABOVE, NO = "converged at the reference resolution", "converged above the reference resolution", "not converged"
# prereg §7 deviation 1: the refined grids' linear block -- the first of the ladder whose G2 C1-on storm phase completes;
# G0L = G0 with that block (G-lin bounds its effect)
LINEAR_LADDER = (dict(krylov=60, restart=6), dict(krylov=100, restart=10), dict(krylov=100, restart=10, pcmatrix="FullJacobian"))
REFINED = ("G1", "G2", "Gz")
G_LIN_FRAC = 0.1


def _save_json(out, name, entry):
    return fl._save_json(out, name, entry)


def _load_json(out, name):
    return fl._load_json(out, name)


# ======================================================================================================================
# The grids and the quantities (prereg §1.1, §1.3)
# ======================================================================================================================
def grid_box(gd):
    """The fill box (r0, r1, c0, c1) on a grid: every row, the trench's columns."""
    cols = cb.trench_cols(gd["nx"], gd["dx"])
    return (0, cb.RES["ny"] - 1, cols[0], cols[-1])


def top_layers(nz, dz, depth=TOP_DEPTH):
    """The layers whose centres lie in the top `depth` (ParFlow's layer nz - 1 is the top)."""
    return [k for k in range(nz) if (nz - k - 0.5) * dz < depth]


def split_top(per_layer, nz, dz):
    tl = top_layers(nz, dz)
    v = np.asarray(per_layer, float)
    return float(v[tl].sum()), float(np.delete(v, tl).sum())


def phase_windows(t, windows, tol=1e-9):
    """{phase: (frame a, frame b)} for windows given in days; every endpoint must be a frame time."""
    t = np.asarray(t, float)
    out = {}
    for k, (a, b) in windows.items():
        ia, ib = np.flatnonzero(np.abs(t - a) <= tol), np.flatnonzero(np.abs(t - b) <= tol)
        if ia.size != 1 or ib.size != 1:
            raise ValueError(f"phase {k}: [{a}, {b}] is not on the frame times")
        out[k] = (int(ia[0]), int(ib[0]))
    return out


def paired_outcome(S_f, P_f, S_b, P_b):
    """O(t) = [dS + dpond]_feature - [dS + dpond]_base from t0 (prereg §1.3)."""
    d = lambda y: np.asarray(y, float) - float(np.asarray(y, float)[0])
    return (d(S_f) + d(P_f)) - (d(S_b) + d(P_b))


def wall_layers(frames, box, geom):
    """A2's wall meter per wall and layer [m^3] over the frames (`fl.face_rates`, + = out of the box; a frame without
    velocities takes the next frame's; the trapezoid), plus 'all' (the walls' sum per layer), the land-surface intake
    'top_in' and the bottom."""
    rates = []
    for f in frames:
        ok = bool(np.any(f["velx"]) or np.any(f["vely"]) or np.any(f["velz"]))
        rates.append(fl.face_rates(f["velx"], f["vely"], f["velz"], box, geom["dx"], geom["dy"], geom["dz"], geom["dzs"]) if ok else None)
    for i in reversed(range(len(rates))):
        if rates[i] is None:
            if i + 1 >= len(rates) or rates[i + 1] is None:
                raise ValueError(f"frame {i}: no velocity field and no later frame to take it from")
            rates[i] = rates[i + 1]
    t = np.array([f["t"] for f in frames], float)
    w = 0.5 * np.diff(t)

    def integ(ys):
        y = np.asarray(ys, float)
        return (w.reshape((-1,) + (1,) * (y.ndim - 1)) * (y[1:] + y[:-1])).sum(axis=0)
    out = {p: integ([r[p].sum(axis=1) for r in rates]) for p in fl.WALLS}
    out["all"] = sum(out[p] for p in fl.WALLS)
    out["top_in"] = float(integ([float(r["top_in"].sum()) for r in rates]))
    out["bottom"] = float(integ([float(r["bottom"].sum()) for r in rates]))
    return out


def grid_geom(wd, names, gd):
    """fl.resolved_geom on any grid: porosity from the run, the true elevations on the grid's own layers."""
    por = fl._read_pfb(os.path.join(wd, f"{names[0]['name']}.out.porosity.pfb"))
    sx = cb.slope_fields(gd["nx"], cb.RES["ny"])[0]
    zc = cb.true_elevation(sx, gd["dx"], gd["nz"], gd["dz"])
    vol = np.full(por.shape, gd["dx"] * cb.DY * gd["dz"])
    return dict(dx=gd["dx"], dy=cb.DY, dz=gd["dz"], dzs=np.ones(gd["nz"]), por=por, ss=np.full(por.shape, cb.SS), vol=vol, zc=zc)


def near_wall(frame, box, gd):
    """Report-only: the top 0.0625 m's lateral face flux [m^3/d, + = +x] at the wall face and the next two faces out on each
    side, rows summed."""
    r0, r1, c0, c1 = box
    tl = top_layers(gd["nz"], gd["dz"])
    a = cb.DY * gd["dz"]
    q = lambda xf: float(frame["velx"][tl, r0:r1 + 1, xf].sum() * a)
    return dict(upslope=[q(c0 - n) for n in range(3)], downslope=[q(c1 + 1 + n) for n in range(3)])


# ======================================================================================================================
# The readings and the decision (prereg §1.4, §1.6)
# ======================================================================================================================
def label(q, tau):
    """r2 = |G2 - G1| / |G2|, r0 = |G0 - G2| / |G2|, rz = |Gz - G1| / |G1| and the label."""
    rel = lambda a, b: abs(a - b) / abs(b) if b != 0 else float("inf")
    r2, r0, rz = rel(q["G1"], q["G2"]), rel(q["G0"], q["G2"]), rel(q["Gz"], q["G1"])
    if r2 <= tau and rz <= tau:
        lab = AT if r0 <= tau else ABOVE
    else:
        lab = NO
    return dict(values=dict(q), r2=r2, r0=r0, rz=rz, tau=tau, label=lab)


def g_lin(q_g0, q_g0l, tau, frac=G_LIN_FRAC):
    """G-lin (deviation 1): |Q_G0L - Q_G0| <= frac tau |Q_G0|."""
    rel = abs(q_g0l - q_g0) / abs(q_g0) if q_g0 != 0 else float("inf")
    return dict(G0=q_g0, G0L=q_g0l, rel=rel, limit=frac * tau, passes=bool(rel <= frac * tau))


def decision(RT, RI, RO):
    """(i) R-T and R-O at the reference resolution; (ii) R-T not, R-I and R-O at it; (iii) otherwise."""
    if RT == AT and RO == AT:
        return "(i)"
    if RT != AT and RI == AT and RO == AT:
        return "(ii)"
    return "(iii)"


# ======================================================================================================================
# Stage R -- the runs
# ======================================================================================================================
def stage_R_probe(out, log=print):
    """Deviation 1: the G2 C1-on storm phase under each linear block of the ladder, in order, until one completes ->
    W4b1j_R_probe.json (written once). Reads no quantity."""
    import w4b1dd_diag as dd
    if _load_json(out, "W4b1j_R_probe") is not None:
        raise SystemExit("W4b1j_R_probe.json exists (immutable)")
    root = os.path.join(out, "R_probe")
    os.makedirs(root, exist_ok=True)
    attempts, chosen = [], None
    for i, lin in enumerate(LINEAR_LADDER):
        tag = f"G2_on_storm_lin{i}"
        dd._fresh_dir(root, tag)
        t0 = time.perf_counter()
        try:
            cb.run_resolved(os.path.join(root, tag), f"P_{tag}", True, fl.C_STORM[:1], log=log, grid=GRIDS["G2"], linear=lin)
            ok, err = True, None
        except RuntimeError as e:
            ok, err = False, str(e)
        attempts.append(dict(index=i, linear=lin, completes=ok, error=err, wall_s=time.perf_counter() - t0))
        log(f"  R_probe linear {lin}: completes {ok} ({attempts[-1]['wall_s']:.0f} s)")
        if ok:
            chosen = i
            break
    _save_json(out, "W4b1j_R_probe", dict(prereg=PREREG, deviation=1, ladder=list(LINEAR_LADDER), attempts=attempts, chosen=chosen,
                                          linear=(None if chosen is None else LINEAR_LADDER[chosen])))
    if chosen is None:
        raise SystemExit("R stops: no linear block of the ladder completes G2's C1-on storm (deviation 1)")


def _linear(out, gname):
    """The run's linear block: the archived one on G0, the probed one on the refined grids and G0L."""
    if gname == "G0":
        return None
    p = _load_json(out, "W4b1j_R_probe")
    if p is None or p["linear"] is None:
        raise SystemExit("the refined grids need the probe's linear block (deviation 1): run --stage R_probe")
    return p["linear"]


def _grid_of(gname):
    return GRIDS["G0"] if gname == "G0L" else GRIDS[gname]


def stage_R(out, grids=tuple(GRIDS) + ("G0L",), log=print):
    import w4b1dd_diag as dd
    root = os.path.join(out, "R")
    os.makedirs(root, exist_ok=True)
    for gname in grids:
        lin = _linear(out, gname)
        for case, (phases, feature) in CASES.items():
            tag = f"{gname}_{case}"
            if _load_json(out, f"W4b1j_R_run_{tag}") is not None:
                continue
            dd._fresh_dir(root, tag)
            wd = os.path.join(root, tag)
            t0 = time.perf_counter()
            names, walls = cb.run_resolved(wd, f"R_{tag}", feature, phases, log=log, grid=_grid_of(gname), linear=lin)
            _save_json(out, f"W4b1j_R_run_{tag}", dict(prereg=PREREG, grid=gname, case=case, wd=wd, run=names, wall_s=walls,
                                                       linear=lin, total_s=time.perf_counter() - t0))
            log(f"  R {tag}: {sum(walls):.1f} s")


# ======================================================================================================================
# Stage R_read
# ======================================================================================================================
def _arch_names(case):
    tag, phases = ARCH[case]
    return [dict(name=f"{tag}_{lab}", label=lab, duration=dur, dump=dump, rain=rain, supply=sup, frames=int(round(dur / dump)) + 1)
            for lab, dur, dump, rain, sup in phases]


def _whole_storage(frames, geom):
    S = np.array([fl.storage(f["press"], f["satur"], geom["por"], geom["ss"], geom["vol"]) for f in frames])
    P = np.array([fl.pond_volume(f["press"], geom["dx"], geom["dy"]) for f in frames])
    return S, P


def _read_grid(out, gname, log=print):
    gd = _grid_of(gname)
    box = grid_box(gd)
    runs = {c: _load_json(out, f"W4b1j_R_run_{gname}_{c}") for c in CASES}
    fr = {c: fl.resolved_series(r["wd"], r["run"]) for c, r in runs.items()}
    geo = {c: grid_geom(r["wd"], r["run"], gd) for c, r in runs.items()}
    res = dict(grid=gd, box=list(box), wall_s={c: r["wall_s"] for c, r in runs.items()})
    # G-grid
    sx = cb.slope_fields(gd["nx"], cb.RES["ny"])[0]
    ic = cb.flat_wt_field(sx, gd["dx"], gd["nz"], gd["dz"])
    res["G_grid"] = dict(x_faces=[box[2] * gd["dx"], (box[3] + 1) * gd["dx"]], ic_max_dp={c: float(np.abs(fr[c][0]["press"] - ic).max()) for c in CASES})
    res["G_grid"]["passes"] = bool(abs(res["G_grid"]["x_faces"][0] - 1.25) <= 1e-12 and abs(res["G_grid"]["x_faces"][1] - 1.50) <= 1e-12
                                   and max(res["G_grid"]["ic_max_dp"].values()) == 0.0)
    nz, dz = gd["nz"], gd["dz"]
    # C1-on: the walls by phase, the meter, the total intake
    t_on = np.array([f["t"] for f in fr["on"]])
    ph_on = phase_windows(t_on, WIN_ON)
    g_on = dict(geo["on"], psi0=fr["on"][0]["press"])
    on = {}
    for k, (a, b) in ph_on.items():
        wl = wall_layers(fr["on"][a:b + 1], box, geo["on"])
        m = fl.phase_meter(fr["on"][a:b + 1], box, g_on)
        T, B = split_top(wl["all"], nz, dz)
        on[k] = dict(T=T, B=B, T_upslope=split_top(wl["side_lo"], nz, dz)[0], T_downslope=split_top(wl["side_hi"], nz, dz)[0],
                     all=float(wl["all"].sum()), top_in=wl["top_in"], I_T=wl["top_in"] - T, per_layer=wl["all"].tolist(),
                     meter=dict(W=m["W"], U=m["U"], resid=m["resid"], gross_intake=m["gross_intake"], validated=m["validated"]))
    res["on"] = on
    # C1-off
    t_off = np.array([f["t"] for f in fr["off"]])
    ph_off = phase_windows(t_off, WIN_OFF)
    g_off = dict(geo["off"], psi0=fr["off"][0]["press"])
    off = {}
    for k, (a, b) in ph_off.items():
        wl = wall_layers(fr["off"][a:b + 1], box, geo["off"])
        m = fl.phase_meter(fr["off"][a:b + 1], box, g_off, source=fl._source_volume(fl.C_SUPPLY, t_off[a], t_off[b]))
        T, B = split_top(wl["all"], nz, dz)
        off[k] = dict(T=T, B=B, all=float(wl["all"].sum()), per_layer=wl["all"].tolist(),
                      meter=dict(W=m["W"], U=m["U"], resid=m["resid"], gross_intake=m["gross_intake"], validated=m["validated"]))
    res["off"] = off
    # O: the paired outcome
    t_b = np.array([f["t"] for f in fr["base"]])
    if t_b.size != t_on.size or np.abs(t_b - t_on).max() > 1e-9:
        raise ValueError(f"{gname}: the base and feature frame times differ")
    Sf, Pf = _whole_storage(fr["on"], geo["on"])
    Sb, Pb = _whole_storage(fr["base"], geo["base"])
    O = paired_outcome(Sf, Pf, Sb, Pb)
    res["O"] = {f"{tq:g}": float(O[phase_windows(t_on, {"x": (tq, tq)})["x"][0]]) for tq in O_TIMES}
    # report only: the near-wall profile, the fill's storage rise and head timing
    res["near_wall"] = {f"{tq:g}": near_wall(fr["on"][phase_windows(t_on, {"x": (tq, tq)})["x"][0]], box, gd) for tq in PROFILE_TIMES}
    s_drain, S_rise = fl.s_drain_of(fr["on"], geo["on"], box=box)
    H = np.array([np.nanmean(h) if np.isfinite(h).any() else np.nan for h in (fl.fill_heads(f["press"], geo["on"]["zc"], box) for f in fr["on"])])
    i_full = int(np.flatnonzero(np.isfinite(H) & (H >= np.nanmax(H) - fl.C_HEAD_TOL))[0])
    res["fill"] = dict(S_drain=s_drain, S_rise_0p15=float(S_rise[ph_on["filling"][1]]), t_full=float(t_on[i_full]), H_max=float(np.nanmax(H)))
    res["G_A2"] = dict(on_filling=on["filling"]["meter"]["validated"], off_filling=off["filling"]["meter"]["validated"])
    res["G_A2"]["passes"] = bool(all(res["G_A2"].values()))
    log(f"  R_read {gname}: T fill {on['filling']['T'] / L:+.3f} (up {on['filling']['T_upslope'] / L:+.3f}, down {on['filling']['T_downslope'] / L:+.3f}) L, "
        f"I_T {on['filling']['I_T'] / L:+.3f} L, O(0.15) {res['O']['0.15'] / L:+.3f} L; B on {on['filling']['B'] / L:+.3f}, off {off['filling']['B'] / L:+.3f} L; "
        f"A2 {res['G_A2']['passes']}, grid {res['G_grid']['passes']}")
    return res, fr


def _g_id(fr_g0, log=print):
    """G-id: G0's reruns against the archived runs, frame by frame, and the archived contact meter."""
    import w4b1g as g
    out = {}
    for case in CASES:
        names = _arch_names(case)
        arch = fl.resolved_series(os.path.join(OUT_1F, ARCH[case][0]), names)
        new = fr_g0[case]
        same_n = len(arch) == len(new)
        dp = max(float(np.abs(a["press"] - b["press"]).max()) for a, b in zip(arch, new)) if same_n else float("inf")
        dv = max(float(max(np.abs(a[v] - b[v]).max() for v in ("velx", "vely", "velz", "satur"))) for a, b in zip(arch, new)) if same_n else float("inf")
        out[case] = dict(frames=len(new), max_dp=dp, max_dother=dv, passes=bool(same_n and dp == 0.0 and dv == 0.0))
    con = g._load_json(OUT_1G, "W4b1g_review")["contact"]
    gm = {}
    for case, win, side in (("on", WIN_ON, "on"), ("off", WIN_OFF, "off")):
        t = np.array([f["t"] for f in fr_g0[case]])
        geo = grid_geom(os.path.join(OUT_1F, ARCH[case][0]), _arch_names(case), GRIDS["G0"])
        for k, (a, b) in phase_windows(t, win).items():
            wl = wall_layers(fr_g0[case][a:b + 1], grid_box(GRIDS["G0"]), geo)
            T, B = split_top(wl["all"], 16, 0.0625)
            ref = con[side][k]
            gm[f"{side}/{k}"] = dict(all=float(wl["all"].sum()) - ref["all"], top=T - ref["top"], below_top=B - ref["below_top"])
    out["meter"] = dict(diffs=gm, passes=bool(all(abs(v) <= 1e-12 for d in gm.values() for v in d.values())))
    out["passes"] = bool(all(out[c]["passes"] for c in CASES) and out["meter"]["passes"])
    log(f"  G-id: {out['passes']} ({ {c: out[c]['max_dp'] for c in CASES} }; meter {out['meter']['passes']})")
    return out


def stage_R_read(out, log=print):
    if _load_json(out, "W4b1j_R") is not None:
        raise SystemExit("W4b1j_R.json exists (immutable)")
    t0 = time.perf_counter()
    res = dict(prereg=PREREG, grids=GRIDS, tau=TAU, windows=dict(on=WIN_ON, off=WIN_OFF), per_grid={}, gates={})
    all_grids = tuple(GRIDS) + ("G0L",)
    missing = [f"{gname}_{c}" for gname in all_grids for c in CASES if _load_json(out, f"W4b1j_R_run_{gname}_{c}") is None]
    res["gates"]["G_runs"] = dict(missing=missing, passes=not missing)
    if missing:
        raise SystemExit(f"R stops: runs missing {missing} (G-runs)")
    res["linear"] = {gname: _linear(out, gname) for gname in all_grids}
    for gname in all_grids:
        res["per_grid"][gname], fr = _read_grid(out, gname, log=log)
        if gname == "G0":
            res["gates"]["G_id"] = _g_id(fr, log=log)
        del fr
    res["gates"]["G_grid"] = {gname: res["per_grid"][gname]["G_grid"]["passes"] for gname in all_grids}
    res["gates"]["G_A2"] = {gname: res["per_grid"][gname]["G_A2"]["passes"] for gname in GRIDS}
    stop = (not res["gates"]["G_id"]["passes"]) or (not all(res["gates"]["G_grid"].values()))
    res["gates"]["stop"] = bool(stop)
    if stop:
        _save_json(out, "W4b1j_R", res)
        raise SystemExit("R stops: G-id or G-grid failed (prereg §3); no reading")
    pg = res["per_grid"]
    a2 = res["gates"]["G_A2"]

    def reading(fn, tau):
        q = {gname: fn(pg[gname]) for gname in GRIDS}
        r = label(q, tau)
        r["G_lin"] = g_lin(fn(pg["G0"]), fn(pg["G0L"]), tau)
        if not all(a2.values()):
            r["label"], r["note"] = NO, f"G-A2 fails on {[k for k, v in a2.items() if not v]}: not readable -> not converged"
        elif not r["G_lin"]["passes"]:
            r["label"], r["note"] = NO, "G-lin fails (deviation 1): not readable -> not converged"
        return r
    rd = dict(R_T=reading(lambda p: p["on"]["filling"]["T"], TAU["pathway"]),
              R_I=reading(lambda p: p["on"]["filling"]["I_T"], TAU["pathway"]),
              R_O=reading(lambda p: p["O"]["0.15"], TAU["outcome"]),
              R_O_0p6=reading(lambda p: p["O"]["0.6"], TAU["outcome"]),
              R_O_0p9=reading(lambda p: p["O"]["0.9"], TAU["outcome"]),
              R_B_on=reading(lambda p: p["on"]["filling"]["B"], TAU["pathway"]),
              R_B_off=reading(lambda p: p["off"]["filling"]["B"], TAU["pathway"]))
    res["readings"] = rd
    res["gates"]["G_lin"] = {k: v["G_lin"]["passes"] for k, v in rd.items()}
    res["decision"] = decision(rd["R_T"]["label"], rd["R_I"]["label"], rd["R_O"]["label"])
    res["predictions"] = dict(P_T=bool(rd["R_T"]["label"] == NO), P_I=bool(rd["R_I"]["label"] == AT), P_O=bool(rd["R_O"]["label"] == AT))
    res["units"] = "m^3; lateral + = out of the fill box; I_T, top_in + = into the box; O = feature - base storage change (whole domain)"
    res["wall_s"] = time.perf_counter() - t0
    _save_json(out, "W4b1j_R", res)
    log(json.dumps(dict(decision=res["decision"], predictions=res["predictions"],
                        labels={k: (v["label"], round(v["r2"], 4), round(v["r0"], 4), round(v["rz"], 4)) for k, v in rd.items()}), indent=1))
    return res


# ======================================================================================================================
# Post hoc (record §2-§3, labelled): the face law on every grid, the near-wall surface intake, the early runoff split
# ======================================================================================================================
def face_law(press, zc, box, gd, K_soil, K_fill, top):
    """ParFlow's face law at the upslope wall face over the `top` layers [m^3/d, + = +x into the fill]: the harmonic mean of
    the two cells' K (k_r = 1 upwind of a saturated soil cell) x (H_soil - H_fill) / dx x the face area, rows summed."""
    r0, r1, c0, _c1 = box
    K = 2.0 * K_soil * K_fill / (K_soil + K_fill)
    H = zc + press
    dH = H[top, r0:r1 + 1, c0 - 1] - H[top, r0:r1 + 1, c0]
    return float((K * dH / gd["dx"] * cb.DY * gd["dz"]).sum())


def stage_R_posthoc(out, log=print):
    """-> W4b1j_R_posthoc.json (written once): per grid at 0.06 / 0.09 / 0.12 d the upslope wall face's archived flux against
    the face law, the near-wall soil column's land-surface intake against the column at x = 0.875-0.9375 m; per grid the
    trench run's and the control's runoff (rain - dS - dpond) at 0.03-0.15 d and the control's ponded fraction of top cells."""
    if _load_json(out, "W4b1j_R_posthoc") is not None:
        raise SystemExit("W4b1j_R_posthoc.json exists (immutable)")
    area = cb.L * cb.W
    res = dict(prereg=PREREG, label="post hoc", grids={})
    for gname in GRIDS:
        gd = GRIDS[gname]
        box = grid_box(gd)
        tl = top_layers(gd["nz"], gd["dz"])
        i_far = int(round(0.875 / gd["dx"]))                       # the column whose west face is x = 0.875 m
        r = dict(face={}, runoff={}, pond_frac={})
        fr, geo = {}, {}
        for c in ("on", "base"):
            run = _load_json(out, f"W4b1j_R_run_{gname}_{c}")
            fr[c], geo[c] = fl.resolved_series(run["wd"], run["run"]), grid_geom(run["wd"], run["run"], gd)
        t = np.array([f["t"] for f in fr["on"]])
        for tq in PROFILE_TIMES:
            f = fr["on"][phase_windows(t, {"x": (tq, tq)})["x"][0]]
            a = float(f["velx"][tl, box[0]:box[1] + 1, box[2]].sum() * cb.DY * gd["dz"])
            law = face_law(f["press"], geo["on"]["zc"], box, gd, cb.LOAM["Ks"], cb.FILL["Ks"], tl)
            col = lambda i: float(-f["velz"][gd["nz"], box[0]:box[1] + 1, i].sum() * gd["dx"] * cb.DY)
            r["face"][f"{tq:g}"] = dict(archived=a, law=law, near_wall_intake=col(box[2] - 1), far_intake=col(i_far),
                                        near_wall_cell_S_min=float(f["satur"][tl][:, box[0]:box[1] + 1, box[2] - 1].min()))
        for c in ("on", "base"):
            S, P = _whole_storage(fr[c], geo[c])
            rain = fl.C_STORM[0][3]                                     # m/d, on the whole plane, to 0.6 d
            r["runoff"][c] = {f"{tq:g}": float(rain * tq * area - (S[i] - S[0]) - (P[i] - P[0]))
                              for tq in (0.03, 0.06, 0.09, 0.12, 0.15) for i in [phase_windows(t, {"x": (tq, tq)})["x"][0]]}
        tb = np.array([f["t"] for f in fr["base"]])
        r["pond_frac"] = {f"{tq:g}": float((fr["base"][phase_windows(tb, {"x": (tq, tq)})["x"][0]]["press"][-1] > 0.0).mean()) for tq in (0.03, 0.06)}
        res["grids"][gname] = r
        log(f"  R_posthoc {gname}: face 0.09 archived {r['face']['0.09']['archived'] / L:.2f} vs law {r['face']['0.09']['law'] / L:.2f} L/d; "
            f"runoff 0.15 on {r['runoff']['on']['0.15'] / L:.2f} base {r['runoff']['base']['0.15'] / L:.2f} L; ponded 0.03 {r['pond_frac']['0.03']:.3f}")
        del fr
    res["units"] = "m^3/d (face), m^3 (runoff); rain 0.5 m/d on 6 m^2 until 0.6 d"
    _save_json(out, "W4b1j_R_posthoc", res)
    return res


STAGES = {"R_probe": stage_R_probe, "R": stage_R, "R_read": stage_R_read, "R_posthoc": stage_R_posthoc}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stage", required=True, help="comma-separated: " + ", ".join(STAGES))
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--grids", default=None, help="R: comma-separated grids (default all)")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    for st in a.stage.split(","):
        t0 = time.perf_counter()
        logf = open(os.path.join(a.out, f"{st}.log"), "a")

        def log(msg, _f=logf):
            print(msg, flush=True)
            _f.write(msg + "\n")
            _f.flush()
        log(f"[W4b-1j {st}]")
        if st == "R":
            STAGES[st](a.out, grids=tuple(a.grids.split(",")) if a.grids else tuple(GRIDS) + ("G0L",), log=log)
        else:
            STAGES[st](a.out, log=log)
        log(f"  {st}: {time.perf_counter() - t0:.0f} s")
        logf.close()


if __name__ == "__main__":
    main()
