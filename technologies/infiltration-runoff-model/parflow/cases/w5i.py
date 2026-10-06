#!/usr/bin/env python3
"""W5-i (docs/plans/2026-10-05-W5-i-dense-vs-sparse-prereg.md): the fractional-coverage sparse closure and the quarter-acre
dense-vs-sparse comparison. The planar quarter acre (26 x 40 m, slope 0.02 down y, 39 contour channels at 1 m spacing) is
x-invariant: it is computed as its 1 m wide strip (totals = 26 x the strip's).

    run      one coupled run + its matched featureless control: --only <mode>_<storm>_<lv> (dense|sparse, S1|S2, L1|L2)
             -> W5i_<run>.json
    summary  the eight comparisons, the gates -> W5i_gates.json
    review   the Codex review's numbers (2026-10-06) from the construction and the archives, no simulation -> W5i_review.json

Every run directory is fresh (an existing one is moved aside); a JSON once written is not rewritten.

    PARFLOW_DIR=~/parflow/install .venv/bin/python parflow/cases/w5i.py --stage run --only sparse_S1_L1 --out ~/parflow-runs/w5i
"""
import argparse
import os
import re
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "network")))

import w4b_ladder as w                                             # noqa: E402
from pids_network import Segment, Network                         # noqa: E402
from pids_network.sidecar import parflow_host as ph               # noqa: E402
from pids_network.sidecar.coupler import Coupler                  # noqa: E402

PREREG = "docs/plans/2026-10-05-W5-i-dense-vs-sparse-prereg.md"
OUT = os.path.expanduser("~/parflow-runs/w5i")
L = 1e-3
PSI0 = -150.0
N_CH, W_CH, D_CH, SPACING, K_F = 39, 0.25, 0.3125, 1.0, 864.0
STRIP = dict(L=1.0, W=40.0, H=3.0, nz=48, sy=0.02)
WIDTH_QA = 26.0                                                    # the quarter acre's width: totals = 26 x the strip's
STORMS = dict(S1=((0.0, 0.6, w.RATE),), S2=((0.0, 0.05, w.RATE),))
T_END = dict(S1=0.9, S2=0.35)
LEVELS = {"L1": 1.0, "L2": 0.5}
CRIT = dict(dP=0.02, dN=0.10)
PRED = dict(S1=dict(dP=0.02, dN=0.10), S2=dict(dP=0.01, dN=0.10))
G_RUN = dict(rel=1e-3, abs=2e-3, closure=1e-8, sub=1e-7)


def f_c(mode):
    return W_CH / (0.25 if mode == "dense" else 1.0)


def channel_rows(mode):
    """The channels' rows: y in [k + 0.5, k + 0.75], k = 0..38 -- dense row 4k + 2, sparse row k."""
    return [4 * k + 2 for k in range(N_CH)] if mode == "dense" else list(range(N_CH))


def strip_cfg(mode, channels=True):
    """The 1 m strip's host: dense 4 x 160 (DX 0.25) with the depth-limited M23 seal; sparse 1 x 40 (DX 1) with every channel
    cell a pit, no liner, no seal, and the fractional soil (prereg §2.3 (a)-(b)); without channels, the featureless field."""
    nx, ny = (4, 160) if mode == "dense" else (1, 40)
    sumps = tuple((r, i) for r in channel_rows(mode) for i in range(nx)) if channels else ()
    kw = dict(soil="loam", nx=nx, ny=ny, nz=STRIP["nz"], L=STRIP["L"], W=STRIP["W"], H=STRIP["H"], thick=[0.0625] * STRIP["nz"], tfg=False,
              sx=0.0, sy=STRIP["sy"], sump_cells=sumps, band_depth=(0.0625, D_CH), y_upper="flux0")
    if channels and mode == "dense":
        kw.update(liner=True, seal_footprint=True, seal_depth=D_CH)
    elif channels:
        kw.update(liner=False, frac_soil=dict(f=f_c(mode), depth=D_CH, cells=sumps))
    else:
        kw.update(liner=False)
    return ph.HostConfig(**kw)


def fill_nf():
    import w4b2
    return w4b2.v4_capacities(PSI0)["n_f"]


def dense_c_top(cfg):
    """M26 (b) per dense segment: the 4 sump top cells' loam capacity from the IC (every segment's the same)."""
    import w4b1h as h
    vals = [h.m26_capacity(cfg, ("const", PSI0), tuple((r, i) for i in range(cfg.nx))) for r in channel_rows("dense")]
    if max(vals) - min(vals) > 1e-15:
        raise ValueError("the dense segments' C_top differ")
    return vals[0]


def strip_network(cfg, mode):
    """39 independent channel segments (no links, no outlets: closed, and no flow across any x-plane), with their sump,
    kernel and far cells, spill targets, rims; dense n_f from S - C_top (M26 (b)), sparse the fill's own."""
    nf = fill_nf()
    S = nf * W_CH * D_CH * cfg.L
    C = dense_c_top(cfg) if mode == "dense" else 0.0
    n_f = (S - C) / (W_CH * D_CH * cfg.L)
    segs, sump, kern, ring, rim, spill = [], {}, {}, {}, {}, {}
    for k, r in enumerate(channel_rows(mode)):
        segs.append(Segment(sid=k, kind="channel", L=cfg.L, w=W_CH, D=D_CH, z_bed=cfg.H - D_CH, n_f=n_f, K_f=K_F))
        cols = range(cfg.nx)
        sump[k] = [(r, i) for i in cols]
        if mode == "dense":
            kern[k] = [(rr, i) for rr in (r - 1, r, r + 1) for i in cols]
            ring[k] = [(rr, i) for rr in (r - 2, r + 2) if 0 <= rr < cfg.ny for i in cols]
        else:
            kern[k] = [(r, 0)]
        for i in cols:
            spill[(r, i)] = (r + 1, i)
        rim[k] = cfg.H
    net = Network(segs)
    far = dict(cells=ring, weights="thickness") if mode == "dense" else None
    info = dict(n_segments=len(segs), S_per_segment=S, C_top_per_segment=C, n_f=n_f, V_max_total=float(net.V_max().sum()), f_c=f_c(mode))
    return net, sump, kern, rim, spill, far, info


def supply_fn(mode, cfg, rain):
    """The sparse closure's direct rain (§2.3 (c)): f_c of the rain on each channel cell, straight into its segment."""
    if mode != "sparse":
        return None
    a = f_c(mode) * cfg.area
    return lambda t0, t1: np.full(N_CH, a * float(rain(t0)) * (t1 - t0))


def coupler(mode, cfg, host, storm, lv):
    rain = w.rain_fn(STORMS[storm])
    net, sump, kern, rim, spill, far, info = strip_network(cfg, mode)
    refine = LEVELS[lv]
    c = Coupler(host, net, sump, kern, rim, submodel=dict(soil=ph.vg_of(cfg), n=w.N_SUB, r_out=w.R_OUT), dt_h=ph.rnd(w.DT_STORM * refine),
                spill_to=spill, d_s=w.D_S, dt_h_fn=lambda t: ph.rnd((w.DT_STORM if rain(t) > 0 else w.DT_REC) * refine),
                adaptive_ratio=0.3 * refine, switch_times=w.schedule_switches(STORMS[storm]), drain_q_hat_weight=0.0, drain_policy=w.POLICY,
                chunk_rule_extrapolate=True, chunk_rule_margin=0.05, d_s_full=0.0, far_field=far, entry_gate=True, exchange_correction=True,
                mapping="layers", submodel_dt_frac=1.0 / 64, elevation=False, feedback=dict(w.FEEDBACK_1D), capacity_law="axial",
                min_chunk_frac=0.5, footprint_sealed=(mode == "dense"), contact="lumped",
                sump_rain_frac=(1.0 - f_c(mode) if mode == "sparse" else None), supply=supply_fn(mode, cfg, rain), spill_chain=(mode == "sparse"))
    return c, net, info, rain


def readings(led, rain_total, network_inflow_sum):
    """P = the edge runoff / the field's rain; N_d = what entered the network and stayed: captured + supplied - returned
    (= the delivered + pending - return), with its identity dS_network + exchange + pending."""
    N_d = network_inflow_sum + led["pending"] - led["pending0"] - led["return"]
    ident = led["dS_network"] + led["exchange"] + led["Q_outlet"] + led["pending"] - led["pending0"]
    return dict(P=led["runoff_out"] / rain_total, N_d=N_d, N_d_identity=ident, runoff=led["runoff_out"], rain_total=rain_total,
                dS_host=led["dS_host"], dS_pond=led["dS_pond"], dS_network=led["dS_network"], exchange=led["exchange"],
                spill=led["spill"], ret=led["return"], supplied=led.get("supplied", 0.0))


def g_run(led, rain_total, network_closure, sub_closure, identity):
    vals = dict(host_resid=led["resid"], host_resid_over_rain=led["resid"] / rain_total, network_closure=network_closure,
                sub_closure=sub_closure, schedule_identity=identity)
    ok = ((abs(led["resid"]) <= G_RUN["rel"] * rain_total or abs(led["resid"]) <= G_RUN["abs"]) and abs(network_closure) <= G_RUN["closure"]
          and sub_closure <= G_RUN["sub"] and identity is not False)
    return dict(values=vals, passes=bool(ok))


def runs():
    return [f"{m}_{s}_{lv}" for lv in LEVELS for s in STORMS for m in ("dense", "sparse")]


def stage_run(out, only=None, log=print):
    import w4b1dd_diag as dd
    import w4b1f_loam as fl
    import w4b1g as g
    for name in runs():
        if only and name not in only.split(","):
            continue
        if fl._load_json(out, f"W5i_{name}") is not None:
            continue
        mode, storm, lv = name.split("_")
        for t_ in (name, name + "_ctl"):
            dd._fresh_dir(out, t_)
        wd, wdc = os.path.join(out, name), os.path.join(out, name + "_ctl")
        os.makedirs(wd); os.makedirs(wdc)
        cfg = strip_cfg(mode)
        host = ph.ParFlowHost(cfg, wd, ic=("const", PSI0))
        c, net, info, rain = coupler(mode, cfg, host, storm, lv)
        t0 = time.perf_counter()
        res = c.run(t_end=T_END[storm], rain=rain)
        wall = time.perf_counter() - t0
        led = res.ledger
        rain_total = w.schedule_depth(STORMS[storm]) * cfg.L * cfg.W
        cfg_c = strip_cfg(mode, channels=False)
        hc = ph.ParFlowHost(cfg_c, wdc, ic=("const", PSI0))
        t1 = time.perf_counter()
        rows_c = ph.drive_schedule(hc, res.times, rain)
        wall_c = time.perf_counter() - t1
        ident = bool(np.allclose([r["t0"] + r["dt"] for r in rows_c], np.asarray(res.times)[1:], atol=1e-9))
        net_closure = float(np.asarray(res.network_inflow).sum()) - led["dS_network"] - led["Q_outlet"] - led["return"] - led["exchange"]
        rd = readings(led, rain_total, float(np.asarray(res.network_inflow).sum()))
        Hc = hc.ledger()
        z = dict(times=res.times, V_seg=res.V_seg, fb_flag=res.fb_flag, fb_resid=res.fb_resid, fb_iters=res.fb_iters, fb_halvings=res.fb_halvings)
        host.save(os.path.join(wd, "coupled.npz"), times=res.times, V_seg=res.V_seg, spill=res.spill, return_seg=res.return_seg,
                  network_inflow=res.network_inflow, exchange_rate=res.exchange_rate, runoff_rate=res.runoff_rate, fb_flag=res.fb_flag,
                  fb_resid=res.fb_resid, fb_iters=res.fb_iters, fb_halvings=res.fb_halvings, coupler_ledger=__import__("json").dumps(led))
        hc.save(os.path.join(wdc, "control.npz"), times=np.asarray(res.times))
        out_d = dict(run=name, mode=mode, storm=storm, level=lv, prereg=PREREG, construction=info, wall_s=wall, wall_control_s=wall_c,
                     chunks=len(host.rows), readings=rd, quarter_acre=dict(rain_m3=rd["rain_total"] * WIDTH_QA, runoff_m3=rd["runoff"] * WIDTH_QA,
                                                                          N_d_m3=rd["N_d"] * WIDTH_QA),
                     control=dict(P=hc.runoff_out / rain_total, runoff=hc.runoff_out, resid_over_rain=Hc["resid"] / rain_total, chunks=len(rows_c)),
                     G_run=g_run(led, rain_total, net_closure, float(res.submodel_closure), ident),
                     G_gap=bool(led["exchange_gap_after"] <= 0.01 * max(abs(led["exchange"]), 1e-30)),
                     exchange_gap_after_over_exchange=led["exchange_gap_after"] / max(abs(led["exchange"]), 1e-30),
                     G_split=bool(abs(led["rain"] + led.get("supplied", 0.0) - rain_total) <= 1e-9), flags=g.flag_table(z),
                     V_peak_frac=float(res.V_seg.sum(axis=1).max() / info["V_max_total"]), V_end_frac=float(res.V_seg[-1].sum() / info["V_max_total"]),
                     ledger=led, host=dict(retried=host.ledger()["retried"], rejected=led["rejected"], trips=led["trips_accepted"]),
                     timing={k: float(v) for k, v in c.timing.items()})
        fl._save_json(out, f"W5i_{name}", out_d)
        log(f"  W5i {name}: P {rd['P']:.4f} (featureless {out_d['control']['P']:.4f}); N_d {rd['N_d'] / L:.2f} L; fill peak {out_d['V_peak_frac']:.3f}; "
            f"G-run {out_d['G_run']['passes']}; gap {out_d['exchange_gap_after_over_exchange']:.1e}; flags {out_d['flags']['count']}; {wall:.0f} + {wall_c:.0f} s")


def compare(d, s):
    """One storm x level: the deltas and the criteria (prereg §3.2)."""
    dP = s["readings"]["P"] - d["readings"]["P"]
    dN = (s["readings"]["N_d"] - d["readings"]["N_d"]) / d["readings"]["N_d"]
    readable = d["G_run"]["passes"] and s["G_run"]["passes"] and d["G_gap"] and s["G_gap"] and s["G_split"] and d["G_split"]
    return dict(dP=dP, dN_rel=dN, P_ok=bool(abs(dP) <= CRIT["dP"]), N_ok=bool(abs(dN) <= CRIT["dN"]), readable=bool(readable),
                featureless_dP=s["control"]["P"] - d["control"]["P"],
                G_strip=bool(abs(s["readings"]["rain_total"] - d["readings"]["rain_total"]) <= 1e-9))


def stage_summary(out, log=print):
    import w4b1f_loam as fl
    if fl._load_json(out, "W5i_gates") is not None:
        raise SystemExit("W5i_gates.json exists (immutable)")
    cmp_, missing = {}, []
    for lv in LEVELS:
        for st in STORMS:
            d, s = fl._load_json(out, f"W5i_dense_{st}_{lv}"), fl._load_json(out, f"W5i_sparse_{st}_{lv}")
            if d is None or s is None:
                missing.append(f"{st}_{lv}")
                continue
            cmp_[f"{st}_{lv}"] = compare(d, s)
            cmp_[f"{st}_{lv}"]["prediction"] = dict(dP=bool(abs(cmp_[f"{st}_{lv}"]["dP"]) <= PRED[st]["dP"]),
                                                     dN=bool(abs(cmp_[f"{st}_{lv}"]["dN_rel"]) <= PRED[st]["dN"]))
    passes = (not missing) and all(v["readable"] and v["P_ok"] and v["N_ok"] and v["G_strip"] for v in cmp_.values())
    res = dict(prereg=PREREG, comparisons=cmp_, missing=missing, passes=bool(passes))
    fl._save_json(out, "W5i_gates", res)
    for k, v in cmp_.items():
        log(f"  W5i {k}: dP {v['dP'] * 100:+.2f} pp ({v['P_ok']}); dN {v['dN_rel'] * 100:+.2f} % ({v['N_ok']}); readable {v['readable']}; "
            f"featureless dP {v['featureless_dP'] * 100:+.2f} pp")
    log(f"  W5i: PASS {res['passes']} (missing {missing})")


# ---- the Codex review (2026-10-06): its numbers from the construction and the archives (no simulation) ----------------
REVIEW = "validation/sanity/W4b-2_W5-i_critical_review__2026-10-06.md"
FB_LIMIT = w.FEEDBACK_1D["max_iter"] * (w.FEEDBACK_1D["max_halvings"] + 1)   # 24 host evaluations: the loop's limit per chunk
_DECK = re.compile(r"^c(\d{4})(?:r(\d+))?a(\d+)(?:d(\d+))?\.out\.pftcl$")


def direct_supply(storm):
    """Review §1: the sparse closure's direct supply per strip [m^3] -- f_c of the rain on the 39 channel cells (supply_fn)."""
    return N_CH * f_c("sparse") * strip_cfg("sparse").area * w.schedule_depth(STORMS[storm])


def return_needed(supply, N_d_dense, rel=CRIT["dN"]):
    """Review §1: the return the sparse meter (capture + supply - return) needs, with zero capture, to come within the dense
    value's upper limit (1 + rel) N_d -- an accounting constraint, not a prediction."""
    return max(0.0, float(supply) - (1.0 + rel) * float(N_d_dense))


def _pits(cfg):
    sx, sy = (f[0] for f in cfg.slope_fields())
    m = np.zeros((cfg.ny, cfg.nx), bool)
    for (j, i) in cfg.sump_cells:
        m[j, i] = True
    if m.any() and (np.abs(sx[m]).max() > 0 or np.abs(sy[m]).max() > 0):
        raise ValueError("a sump cell has a slope")
    return m, sy


def pit_fraction(cfg):
    """Review §2: the share of the field's surface the host routes as pits (the zero-slope sump cells)."""
    m, _ = _pits(cfg)
    return float(m.sum() * cfg.dx * cfg.dy / (cfg.L * cfg.W))


def mean_slope_y(cfg):
    """Review §2: the prescribed y slope averaged over the surface (equal cells) -- a construction diagnostic."""
    return float(_pits(cfg)[1].mean())


def channel_capacity_mm():
    """The channels' storage per m^2 of field [mm] (prereg §2.1 printed 29.4)."""
    return N_CH * fill_nf() * W_CH * D_CH * STRIP["L"] / (STRIP["L"] * STRIP["W"]) * 1e3


def top_storage_gain(cfg, press, satur, cells, ic=("const", PSI0)):
    """Review §1: the storage gain [m^3] of the top-layer cells `cells` from the IC to (press, satur) -- ParFlow's storage terms
    with the host's porosity (the fractional field where set)."""
    import w4b1f_loam as fl
    p0 = ph.initial_pressure_field(cfg, ic)
    s0 = ph.saturation_of_pressure(cfg, p0)
    shape = p0.shape
    vol = cfg.dx * cfg.dy * np.asarray(cfg.thick_k(), float)[:, None, None] * np.ones(shape)
    por = cfg.porosity_field()
    por = np.full(shape, ph.vg_of(cfg).theta_s) if por is None else np.asarray(por, float)
    ss = np.full(shape, ph.SS)
    m = np.zeros(shape, bool)
    for (j, i) in cells:
        m[cfg.nz - 1, j, i] = True
    return fl.storage(press, satur, por, ss, vol, m) - fl.storage(p0, s0, por, ss, vol, m)


def chunk_ladder(run_dir, limit=FB_LIMIT, finished=False):
    """Review §3: the native evaluations per chunk from a run directory's decks (c<k>[r<n>]a<a>[d<m>].out.pftcl) -- their
    count, their lengths (StopTime), and the evaluation the next chunk started from (its ICPressure file). A chunk is
    'completed' when a later chunk started from one of its evaluations, or it is the last chunk of a run that `finished`
    (its own JSON written); otherwise only 'started'. Its acceptance status (converged or flagged) is not in the decks."""
    ev = {}
    for f in sorted(os.listdir(run_dir)):
        m = _DECK.match(f)
        if not m:
            continue
        txt = open(os.path.join(run_dir, f)).read()
        stop = re.search(r'TimingInfo\.StopTime "([^"]+)"', txt)
        ic = re.search(r'ICPressure\.FileName "([^"]+?)\.out\.press', txt)
        ev.setdefault(int(m.group(1)), []).append(dict(name=f[:-len(".out.pftcl")], iterate=int(m.group(2) or 0),
                                                       stop=stop.group(1) if stop else None, ic=ic.group(1) if ic else None))
    chunks, completed, started = {}, [], []
    for k in sorted(ev):
        lengths = {}
        for e in ev[k]:
            lengths[e["stop"]] = lengths.get(e["stop"], 0) + 1
        acc = sorted({e["ic"] for e in ev.get(k + 1, []) if e["ic"]})
        by_name = {e["name"]: e for e in ev[k]}
        on = acc[0] if len(acc) == 1 else (acc or None)
        chunks[str(k)] = dict(evaluations=len(ev[k]), iterates=len({e["iterate"] for e in ev[k]}), lengths=lengths, accepted_on=on,
                              accepted_length=(by_name[on]["stop"] if isinstance(on, str) and on in by_name else None))
        (completed if (on is not None or (finished and k == max(ev))) else started).append(k)
    return dict(chunks=chunks, completed=completed, started=started, limit=limit, finished=bool(finished),
                completed_at_limit=[k for k in completed if chunks[str(k)]["iterates"] >= limit])


def stage_review(out, log=print):
    """The review's numbers -> W5i_review.json (written once). Archives read only; no simulation."""
    import w4b1f_loam as fl
    if fl._load_json(out, "W5i_review") is not None:
        raise SystemExit("W5i_review.json exists (immutable)")
    t0 = time.perf_counter()
    d = fl._load_json(out, "W5i_dense_S2_L1")
    Nd, rain = float(d["readings"]["N_d"]), float(d["readings"]["rain_total"])
    sup = direct_supply("S2")
    cfg_d = strip_cfg("dense")
    z = fl._npz(os.path.join(out, "dense_S2_L1", "coupled.npz"))
    res = dict(prereg=PREREG, review=REVIEW, sources=["W5i_dense_S2_L1.json", "dense_S2_L1/coupled.npz (final press / satur)",
                                                       "sparse_S1_L1/, sparse_S2_L1/, dense_S2_L1/ (the native decks)", "w5i.strip_cfg"],
               units="m^3 per 1 m strip unless named")
    res["accounting"] = dict(direct_supply_S2=sup, dense_N_d=Nd, dense_N_d_upper=(1.0 + CRIT["dN"]) * Nd, return_needed=return_needed(sup, Nd),
                             return_needed_over_supply=return_needed(sup, Nd) / sup,
                             dense_top_cells_gain=top_storage_gain(cfg_d, np.asarray(z["press"]), np.asarray(z["satur"]), cfg_d.sump_cells),
                             dense_top_cells_capacity_M26=N_CH * float(d["construction"]["C_top_per_segment"]),
                             dense_rain_on_footprint=N_CH * W_CH * STRIP["L"] * w.schedule_depth(STORMS["S2"]))
    res["routing"] = {m: dict(pit_fraction=pit_fraction(strip_cfg(m)), mean_slope_y=mean_slope_y(strip_cfg(m))) for m in ("dense", "sparse")}
    res["routing"]["footprint_fraction"] = N_CH * W_CH * STRIP["L"] / (STRIP["L"] * STRIP["W"])
    res["storms"] = dict(channel_capacity_mm=channel_capacity_mm(), S2_mm=w.schedule_depth(STORMS["S2"]) * 1e3, candidate_1p0x0p05_mm=1.0 * 0.05 * 1e3)
    res["ladders"] = {name: chunk_ladder(os.path.join(out, name), finished=fl._load_json(out, f"W5i_{name}") is not None)
                      for name in ("sparse_S1_L1", "sparse_S2_L1", "dense_S2_L1")}
    res["dense_fb_flag_chunks"] = [int(i) for i in np.flatnonzero(np.asarray(z["fb_flag"], bool)[1:])]
    res["tolerances"] = dict(dN_scale=CRIT["dN"] * Nd, abs_floor=G_RUN["abs"], one_percent_of_rain=0.01 * rain, rain=rain,
                             dense_resid=float(d["G_run"]["values"]["host_resid"]))
    res["wall_s"] = time.perf_counter() - t0
    fl._save_json(out, "W5i_review", res)
    a = res["accounting"]
    log(f"  W5i review: supply {sup / L:.2f} L, dense N_d {Nd / L:.3f} L, return needed {a['return_needed'] / L:.3f} L; "
        f"footprint top cells +{a['dense_top_cells_gain'] / L:.3f} L of {a['dense_top_cells_capacity_M26'] / L:.3f} L; "
        f"pits {res['routing']['dense']['pit_fraction']:.5f} / {res['routing']['sparse']['pit_fraction']:.5f}")
    for name, lad in res["ladders"].items():
        log(f"  W5i review {name}: completed {lad['completed'][:1]}..{lad['completed'][-1:]} ({len(lad['completed'])}), at the limit "
            f"{len(lad['completed_at_limit'])}, started {lad['started']} ({[lad['chunks'][str(k)]['evaluations'] for k in lad['started']]} evaluations)")
    return res


STAGES = {"run": stage_run, "summary": stage_summary, "review": stage_review}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--stage", required=True)
    ap.add_argument("--only", default=None)
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    for st in a.stage.split(","):
        fn = STAGES[st]
        t0 = time.perf_counter()
        print(f"[{time.strftime('%H:%M:%S')}] stage {st}", flush=True)
        fn(a.out, only=a.only) if "only" in fn.__code__.co_varnames else fn(a.out)
        print(f"[{time.strftime('%H:%M:%S')}] stage {st} done in {time.perf_counter() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()
