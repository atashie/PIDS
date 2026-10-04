#!/usr/bin/env python3
"""W4b-1g (docs/plans/2026-10-03-W4b-1g-target-footprint-partition-contact-prereg.md): V2b's target, the footprint,
the capture partition and the contact model.

    T    archives only: ParFlow's own `overlandsum` on the three loam pad references (and W4b-1f's resolved contour pair),
         validated against storage; V2b's band re-derived with its own rule -> W4b1g_T.json
    A1p  archives only: W4b-1f's A re-read with that meter in the paired identity -> W4b1g_A1p.json
    K    the contact model: K0 construction, K-dev on C1's histories, K-hold on held-out histories -> W4b1g_K_*.json
    C3p  the contour box with the frozen set -> W4b1g_C3p_<level>.json
    D    V2b with the frozen set (L1 / L2 / L4 + attribution at L4) -> W4b1g_D_<run>.json
    W4b1g_summary   the gates and readings -> W4b1g_gates.json
    review          the Codex review's diagnostics from the archives (record §11) -> W4b1g_review.json, W4b1g_D_A1_v2.json
    review_storage  the paired storage over matched control volumes (record §11.6) -> W4b1g_review_storage.json

Every run directory is fresh (an existing one is moved aside, never overwritten); a JSON once written is not rewritten.

    .venv/bin/python parflow/cases/w4b1g.py --stage T,A1p --out ~/parflow-runs/w4b1g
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

PREREG = "docs/plans/2026-10-03-W4b-1g-target-footprint-partition-contact-prereg.md"
OUT = os.path.expanduser("~/parflow-runs/w4b1g")
OUT_1F = os.path.expanduser("~/parflow-runs/w4b1f")
L = fl.L
STORM, T_END = fl.STORM, fl.T_END
RATE = 0.5                                                        # the references' storm [m/d]
S_DRAIN = 0.210                                                   # V2b's registered S_drain [m^3] (unchanged)
BAND_ORIG = (0.157, 0.167)                                        # V2b's banked band (plan §5)
DEFICIT_TOL = 0.10                                                # the band's rule: +/- 10 % of the deficit
T_RESID_REL = 1e-3                                                # G-T: |closure| <= 1e-3 x rain per run
T_PAIRED = 1.25 * L                                               # G-T: the paired residual <= A1's arrest budget
IDENTITY_REL = 0.05                                               # G-A': as W4b-1f's A3
T_PRED = (0.145, 0.155)                                           # the registered T prediction [m^3]
HORIZONS = (0.1, 0.2, 0.6, 0.9)


def _save_json(out, name, entry):
    fl._save_json(out, name, entry)


def _load_json(out, name):
    return fl._load_json(out, name)


# ======================================================================================================================
# T -- the solver's own outflow meter (pure helpers)
# ======================================================================================================================
def overland_intervals(run_dir, phases):
    """ParFlow's `overlandsum` per dump interval over a run's phases [(name, t0, dump)]: (edges (n+1,), O (n, ny, nx)
    [m^3 per cell over the interval]). The files are numbered 1..N per phase (each reset after its write), contiguous."""
    edges, O = [], []
    for name, t0, dump in phases:
        files = glob.glob(os.path.join(run_dir, f"{name}.out.overlandsum.*.pfb"))
        idx = sorted(int(f.split(".")[-2]) for f in files)
        if idx != list(range(1, len(idx) + 1)) or not idx:
            raise ValueError(f"{name}: overlandsum files not numbered 1..N ({idx[:3]}...{idx[-3:] if idx else []})")
        if not edges:
            edges.append(float(t0))
        elif abs(edges[-1] - t0) > 1e-9:
            raise ValueError(f"{name}: phase starts at {t0}, previous ends at {edges[-1]}")
        for i in idx:
            a = fl._read_pfb(os.path.join(run_dir, f"{name}.out.overlandsum.{i:05d}.pfb"))
            O.append(np.asarray(a, float)[0])
            edges.append(float(t0) + i * float(dump))
    return np.array(edges), np.array(O)


def lane_cumulative(O, cols=None, row=None, axis="y"):
    """The cumulative outflow (n+1,) [m^3] of a lane: the edge row `row` (axis 'y': O[:, row, cols]) or the edge column
    (axis 'x': O[:, cols, row] with `cols` = rows); None = every cell of that edge."""
    O = np.asarray(O, float)
    if axis == "y":
        v = O[:, row, :] if cols is None else O[:, row, :][:, np.asarray(cols, int)]
    else:
        v = O[:, :, row] if cols is None else O[:, :, row][:, np.asarray(cols, int)]
    return np.concatenate([[0.0], np.cumsum(v.sum(axis=1))])


def cum_at(t, edges, cum):
    """A cumulative series at time t: linear inside an interval (the interval's outflow at a uniform rate)."""
    return float(np.interp(t, np.asarray(edges, float), np.asarray(cum, float)))


def band_of(arrest, S_drain=S_DRAIN, tol=DEFICIT_TOL):
    """V2b's band rule (plan §5): the arrest fraction c +/- tol x (1 - c), times S_drain; rounded outward to 0.1 L."""
    c = arrest / S_drain
    lo, hi = (c - tol * (1.0 - c)) * S_drain, (c + tol * (1.0 - c)) * S_drain
    return (float(np.floor(lo * 1e4 + 1e-9) / 1e4), float(np.ceil(hi * 1e4 - 1e-9) / 1e4))


def closure(rain, dS, dPond, out_total):
    """rain - dS - dPond - outflow [m^3] (+ = water unaccounted for)."""
    return float(rain - dS - dPond - out_total)


def gate_T(closures, rains, paired_pair=("amp864", "base"), rel=T_RESID_REL, paired=T_PAIRED):
    """G-T: |c| <= rel x rain on every run, and |c(feature) - c(control)| <= paired."""
    per = {k: dict(closure=c, rain=rains[k], rel=abs(c) / rains[k], ok=bool(abs(c) <= rel * rains[k])) for k, c in closures.items()}
    a, b = paired_pair
    pr = abs(closures[a] - closures[b])
    return dict(per_run=per, paired=pr, paired_limit=paired, paired_ok=bool(pr <= paired),
                passes=bool(all(v["ok"] for v in per.values()) and pr <= paired))


# ======================================================================================================================
# T -- the stage
# ======================================================================================================================
def _pad_run_meter(tag, root=fl.REF_RUNS, series_dir=fl.REF_SERIES, name=None, history=False):
    """One pad reference (or, with `name`, a rerun of its deck): its overlandsum lanes, its storage at t0 / rain-off /
    end, its closure; with `history` also the Manning lanes recomputed on its own frames and the closure at every frame
    (§7 deviation 1)."""
    run = fl.ResolvedRun(tag, root, name=name)
    edges, O = overland_intervals(run.dir, [(f"{run.name}_storm", 0.0, run.dump["storm"]), (f"{run.name}_rec", STORM, run.dump["rec"])])
    s = fl._npz(os.path.join(series_dir, f"bp0_loam_{tag}.npz"))
    gap, trench = np.asarray(s["meta_gap_cols"], int), np.asarray(s["meta_trench_cols"], int)
    allc = np.arange(run.nx)
    monitor = np.array([c for c in allc if c not in set(gap) | set(trench)], int)
    row = run.ny - 1
    lanes = dict(gap=lane_cumulative(O, gap, row), trench=lane_cumulative(O, trench, row), monitor=lane_cumulative(O, monitor, row),
                 all=lane_cumulative(O, None, row))
    total = np.concatenate([[0.0], np.cumsum(O.sum(axis=(1, 2)))])
    states = {}
    for k, (ph, i) in dict(t0=("storm", 0), rain_off=("storm", run.nframes["storm"] - 1), end=("rec", run.nframes["rec"] - 1)).items():
        f = run.frame(ph, i, velocities=False)
        states[k] = dict(t=f["t"], S=fl.storage(f["press"], f["satur"], run.por, run.ss, run.vol), pond=fl.pond_volume(f["press"], run.dx, run.dy))
    if abs(states["end"]["t"] - edges[-1]) > 1e-9 or abs(states["rain_off"]["t"] - STORM) > 1e-9:
        raise ValueError(f"{tag}: frame times disagree with the overlandsum intervals")
    area = run.nx * run.dx * run.ny * run.dy
    i6 = int(np.argmin(np.abs(edges - STORM)))
    rain_end = RATE * STORM * area
    out = dict(tag=tag, name=run.name, area=area, n_intervals=int(O.shape[0]), edges=edges.tolist(),
               lanes_end={k: float(v[-1]) for k, v in lanes.items()}, total_end=float(total[-1]),
               off_row=float(total[-1] - lanes["all"][-1]),
               storage=states, rain=rain_end,
               closure_end=closure(rain_end, states["end"]["S"] - states["t0"]["S"], states["end"]["pond"] - states["t0"]["pond"], float(total[-1])),
               closure_rain_off=closure(rain_end, states["rain_off"]["S"] - states["t0"]["S"], states["rain_off"]["pond"] - states["t0"]["pond"], float(total[i6])),
               lanes_cum={k: v.tolist() for k, v in lanes.items()},
               manning_series=dict(gap=float(np.asarray(s["edge_gap_cum"])[-1]), all=float(np.asarray(s["edge_cum"])[-1])))
    out["outflow_from_storage"] = float(rain_end - (states["end"]["S"] - states["t0"]["S"]) - (states["end"]["pond"] - states["t0"]["pond"]))
    if history:
        out.update(_frame_history(run, edges, total, lanes, s, gap, row))
    return out


def _frame_history(run, edges, total, lanes, s, gap, row):
    """Per frame: the storage closure (rain - dS - dPond - overlandsum to date) and the Manning reconstruction of the gap /
    all lanes on the run's own frames (feature_analysis.lane_edge_flux, the reference series' meter)."""
    import feature_analysis as fa
    fr = [run.frame("storm", i, False) for i in range(run.nframes["storm"])] + [run.frame("rec", i, False) for i in range(1, run.nframes["rec"])]
    t = np.array([f["t"] for f in fr])
    if t.size != edges.size or np.abs(t - edges).max() > 1e-9:
        raise ValueError("frame times disagree with the overlandsum intervals")
    S = np.array([fl.storage(f["press"], f["satur"], run.por, run.ss, run.vol) for f in fr])
    Pd = np.array([fl.pond_volume(f["press"], run.dx, run.dy) for f in fr])
    area = run.nx * run.dx * run.ny * run.dy
    rain = RATE * np.minimum(t, STORM) * area
    c = rain - (S - S[0]) - (Pd - Pd[0]) - total
    press = np.array([f["press"] for f in fr])
    sy, nman = float(s["meta_pad_sy"]), float(s["meta_n_man"])
    man_gap = fa.lane_edge_flux(t, press, gap, sy, nman, run.dx)
    man_all = fa.lane_edge_flux(t, press, np.arange(run.nx), sy, nman, run.dx)
    return dict(closure_history=dict(t=t.tolist(), c=c.tolist()), manning_frames=dict(gap=float(man_gap[-1]), all=float(man_all[-1]),
                gap_cum=man_gap.tolist(), all_cum=man_all.tolist()))


def _contour_run_meter(wd, names):
    """W4b-1f's resolved contour run: overlandsum on the x = L edge, storage, closure (rain from the phase list)."""
    cb = fl._cb()
    phases, t0 = [], 0.0
    for n in names:
        phases.append((n["name"], t0, n["dump"]))
        t0 += n["duration"]
    edges, O = overland_intervals(wd, phases)
    frames = fl.resolved_series(wd, names)
    g = fl.resolved_geom(wd, names)
    nx = cb.RES["nx"]
    lane = lane_cumulative(O, None, nx - 1, axis="x")
    total = np.concatenate([[0.0], np.cumsum(O.sum(axis=(1, 2)))])
    area = cb.RES["nx"] * cb.RES["dx"] * cb.RES["ny"] * cb.DY
    rain = sum(n["rain"] * n["duration"] for n in names) * area
    supply = sum(n["supply"] * n["duration"] for n in names)
    st = lambda f: (fl.storage(f["press"], f["satur"], g["por"], g["ss"], g["vol"]), fl.pond_volume(f["press"], g["dx"], g["dy"]))
    S0, P0 = st(frames[0]); S1, P1 = st(frames[-1])
    i6 = int(np.argmin(np.abs(np.array([f["t"] for f in frames]) - STORM)))
    S6, P6 = st(frames[i6])
    j6 = int(np.argmin(np.abs(edges - STORM)))
    return dict(edges=edges.tolist(), edge_end=float(lane[-1]), edge_rain_off=float(lane[j6]), total_end=float(total[-1]),
                off_edge=float(total[-1] - lane[-1]), rain=rain, supply=supply,
                dS_end=S1 - S0, dPond_end=P1 - P0, dS_rain_off=S6 - S0, dPond_rain_off=P6 - P0,
                closure_end=closure(rain + supply, S1 - S0, P1 - P0, float(total[-1])), edge_cum=lane.tolist())


def stage_T(out, root=fl.REF_RUNS, series_dir=fl.REF_SERIES, out_1f=OUT_1F, log=print):
    """T (§2.1): the solver's own outflow on the three pad references and W4b-1f's resolved contour pair -> W4b1g_T.json."""
    if _load_json(out, "W4b1g_T") is not None:
        raise SystemExit("W4b1g_T.json exists (immutable)")
    t0 = time.perf_counter()
    runs = {tag: _pad_run_meter(tag, root, series_dir) for tag in ("amp864", "amp86.4", "base")}
    for tag, r in runs.items():
        log(f"  T {tag}: overlandsum all {r['lanes_end']['all'] / L:.3f} L (off-row {r['off_row'] / L:+.4f} L), gap {r['lanes_end']['gap'] / L:.3f} L; "
            f"closure end {r['closure_end'] / L:+.4f} L of rain {r['rain'] / L:.1f} L")
    gate = gate_T({k: r["closure_end"] for k, r in runs.items()}, {k: r["rain"] for k, r in runs.items()})
    b, f, f2 = runs["base"], runs["amp864"], runs["amp86.4"]
    edges = np.asarray(b["edges"])
    arrest = b["lanes_end"]["gap"] - f["lanes_end"]["gap"]
    arrest_86 = b["lanes_end"]["gap"] - f2["lanes_end"]["gap"]
    horizons = {f"{h:g}": dict(gap=cum_at(h, edges, b["lanes_cum"]["gap"]) - cum_at(h, edges, f["lanes_cum"]["gap"]),
                               all=cum_at(h, edges, b["lanes_cum"]["all"]) - cum_at(h, edges, f["lanes_cum"]["all"])) for h in HORIZONS}
    manning_arrest = b["manning_series"]["gap"] - f["manning_series"]["gap"]
    res = dict(prereg=PREREG, runs=runs, gate=gate,
               arrest_ref=arrest, arrest_ref_amp86_4=arrest_86, c=arrest / S_DRAIN,
               band=list(band_of(arrest)), band_manning_rule=list(band_of(manning_arrest)), arrest_manning=manning_arrest,
               band_original=list(BAND_ORIG), S_drain=S_DRAIN,
               all_lanes_reduction=b["lanes_end"]["all"] - f["lanes_end"]["all"],
               all_lanes_reduction_amp86_4=b["lanes_end"]["all"] - f2["lanes_end"]["all"],
               all_lanes_reduction_manning=b["manning_series"]["all"] - f["manning_series"]["all"],
               horizons=horizons,
               prediction=dict(range=list(T_PRED), held=bool(T_PRED[0] <= arrest <= T_PRED[1]),
                               closure_le_2e4=bool(all(abs(r["closure_end"]) <= 2e-4 * r["rain"] for r in runs.values()))))
    res["reading"] = "target re-derived" if gate["passes"] else "meter not validated"
    # the contour pair (W4b-1f's resolved C3 sides)
    c1 = _load_json(out_1f, "W4b1f_C_C1r")
    on = _contour_run_meter(c1["on"]["wd"], c1["on"]["run"])
    names_b = [dict(n, name=n["name"].replace("C1_on", "C3_res_base")) for n in c1["on"]["run"]]
    base = _contour_run_meter(os.path.join(out_1f, "C3_res_base"), names_b)
    res["contour"] = dict(feature=on, control=base, reduction_end=base["edge_end"] - on["edge_end"],
                          reduction_rain_off=base["edge_rain_off"] - on["edge_rain_off"],
                          P_storage_end=(on["dS_end"] + on["dPond_end"]) - (base["dS_end"] + base["dPond_end"]))
    res["wall_s"] = time.perf_counter() - t0
    _save_json(out, "W4b1g_T", res)
    log(f"  T: {res['reading']} (G-T per run {[round(v['rel'], 6) for v in gate['per_run'].values()]}, paired {gate['paired'] / L:.4f} L); "
        f"arrest_ref' {arrest / L:.3f} L (Manning {manning_arrest / L:.3f}); T' = [{res['band'][0] / L:.1f}, {res['band'][1] / L:.1f}] L; "
        f"contour reduction {res['contour']['reduction_end'] / L:.3f} L (storage P {res['contour']['P_storage_end'] / L:.3f})")
    return res


# ======================================================================================================================
# A' -- A re-read on the solver's meter
# ======================================================================================================================
def stage_A1p(out, out_1f=OUT_1F, log=print):
    """A' (§2.2): G-A' = |P(storage) - M(overlandsum)| <= 5 % on the resolved side, the represented side and A2's storm
    meter as archived; the reading = W4b-1f's rule on the archived clause values -> W4b1g_A1p.json."""
    if _load_json(out, "W4b1g_A1p") is not None:
        raise SystemExit("W4b1g_A1p.json exists (immutable)")
    T = _load_json(out, "W4b1g_T")
    if T is None:
        raise SystemExit("A' needs T")
    A = _load_json(out_1f, "W4b1f_A")
    A3 = A["A3"]
    P_res = float(A3["resolved"]["amp864"]["end"]["P"])
    M = float(T["all_lanes_reduction"])
    ident_res = fl.identity_check(P_res, M, rel=IDENTITY_REL)
    P_86 = float(A3["resolved"]["amp86.4"]["end"]["P"])
    ident_86 = fl.identity_check(P_86, float(T["all_lanes_reduction_amp86_4"]), rel=IDENTITY_REL)
    rep_ok = bool(all(A3["represented"][lv]["identity"]["closes"] for lv in fl.LEVELS))
    meter_ok = bool(A["A2"]["amp864"]["storm"]["validated"])
    col = {lv: (A3["represented"][lv]["end"]["zones"]["sump_col"]["coupled"], A3["represented"][lv]["end"]["zones"]["sump_col"]["control"])
           for lv in fl.LEVELS}
    ident_ok = bool(rep_ok and ident_res["closes"])
    reading = fl.reading_A(col, float(A3["Ex"]), float(A3["dS_strip_base"]), float(A["A2"]["amp864"]["storm"]["W"]), meter_ok, ident_ok)
    res = dict(prereg=PREREG, P_resolved=P_res, M_overlandsum=M, identity_resolved=ident_res, identity_amp86_4=ident_86,
               identity_represented={lv: A3["represented"][lv]["identity"] for lv in fl.LEVELS}, meter_validated_storm=meter_ok,
               gate_passes=bool(ident_ok and meter_ok), reading=reading,
               M23_triggered=bool(reading["reading"] in ("footprint", "both")),
               prediction=dict(reading="both", identity_within=0.005,
                               held=bool(reading["reading"] == "both" and abs(ident_res["rel_err"]) <= 0.005)))
    _save_json(out, "W4b1g_A1p", res)
    log(f"  A': G-A' {'PASS' if res['gate_passes'] else 'FAIL'} (P {P_res / L:.3f} L vs overlandsum {M / L:.3f} L, {100 * ident_res['rel_err']:+.3f} %); "
        f"reading '{reading['reading']}' -> M23 {'triggered' if res['M23_triggered'] else 'not triggered'}")
    return res


# ======================================================================================================================
# T's registered fallback (§2.1; §7 deviation 1): the three references rerun at 10x frames (time-refined), read again
# ======================================================================================================================
DENSE_MULT = 10


def _run_reference_deck(name, cwd, mult=DENSE_MULT, log=print):
    """The reference deck for one archived tag, with the reference set's environment and PF_FRAME_MULT, in `cwd`."""
    import subprocess
    import run_reference_set as rrs
    env = dict(os.environ)
    env.update(rrs.env_from_tag(name))
    env.update(PF_FRAME_MULT=str(mult), PF_SUBSTEPS="20", OMP_NUM_THREADS="1",
               PARFLOW_DIR=os.path.expanduser(os.environ.get("PARFLOW_DIR", "~/parflow/install")))
    t0 = time.perf_counter()
    with open(os.path.join(cwd, f"{name}.deck.log"), "w") as fh:
        rc = subprocess.call([sys.executable, os.path.join(HERE, "feature_trench_tiltedv.py")], cwd=cwd, env=env, stdout=fh, stderr=subprocess.STDOUT)
    return rc, time.perf_counter() - t0


def stage_Tdense(out, log=print):
    """§7 deviation 1: the densified (time-refined) reruns of the three pad references in a fresh T_dense/, read with T's
    meter, closure and gate; the archived runs' closure history and frame-recomputed Manning beside them -> W4b1g_Tdense.json."""
    import concurrent.futures as cf
    import w4b1dd_diag as dd
    if _load_json(out, "W4b1g_Tdense") is not None:
        raise SystemExit("W4b1g_Tdense.json exists (immutable)")
    tag = "T_dense"
    dd._fresh_dir(out, tag)
    wd = os.path.join(out, tag)
    os.makedirs(os.path.join(wd, "runs")); os.makedirs(os.path.join(wd, "summaries"))
    names = {k: fl.RES_RUNS[k] for k in ("amp864", "amp86.4", "base")}
    dense = {k: f"{v[:v.rfind('_g')]}_fm{DENSE_MULT}{v[v.rfind('_g'):]}" for k, v in names.items()}
    t0 = time.perf_counter()
    with cf.ThreadPoolExecutor(max_workers=3) as ex:
        futs = {k: ex.submit(_run_reference_deck, names[k], wd) for k in names}
        rcs = {k: f.result() for k, f in futs.items()}
    for k, (rc, w) in rcs.items():
        log(f"  T_dense {k}: deck rc {rc}, {w:.0f} s -> runs/{dense[k]}")
        if rc != 0 or not os.path.isdir(os.path.join(wd, "runs", dense[k])):
            raise RuntimeError(f"T_dense {k}: the deck failed (rc {rc}); see {wd}/{names[k]}.deck.log")
    runs = {k: _pad_run_meter(k, os.path.join(wd, "runs"), name=dense[k], history=True) for k in names}
    archived = {k: _pad_run_meter(k, history=True) for k in names}
    gate = gate_T({k: r["closure_end"] for k, r in runs.items()}, {k: r["rain"] for k, r in runs.items()})
    b, f, f2 = runs["base"], runs["amp864"], runs["amp86.4"]
    arrest = b["lanes_end"]["gap"] - f["lanes_end"]["gap"]
    man = b["manning_frames"]["gap"] - f["manning_frames"]["gap"]
    edges = np.asarray(b["edges"])
    res = dict(prereg=PREREG, deviation=1, mult=DENSE_MULT, runs=runs, archived=archived, wall_s=time.perf_counter() - t0,
               deck_wall_s={k: w for k, (rc, w) in rcs.items()}, gate=gate,
               arrest_ref=arrest, arrest_ref_amp86_4=b["lanes_end"]["gap"] - f2["lanes_end"]["gap"], c=arrest / S_DRAIN,
               band=list(band_of(arrest)), arrest_manning_dense=man, band_manning_dense=list(band_of(man)),
               all_lanes_reduction=b["lanes_end"]["all"] - f["lanes_end"]["all"],
               all_lanes_reduction_manning_dense=b["manning_frames"]["all"] - f["manning_frames"]["all"],
               P_storage=(f["storage"]["end"]["S"] - f["storage"]["t0"]["S"] + f["storage"]["end"]["pond"] - f["storage"]["t0"]["pond"])
               - (b["storage"]["end"]["S"] - b["storage"]["t0"]["S"] + b["storage"]["end"]["pond"] - b["storage"]["t0"]["pond"]),
               archived_arrest=dict(overlandsum=archived["base"]["lanes_end"]["gap"] - archived["amp864"]["lanes_end"]["gap"],
                                    manning_frames=archived["base"]["manning_frames"]["gap"] - archived["amp864"]["manning_frames"]["gap"]),
               horizons={f"{h:g}": dict(gap=cum_at(h, edges, b["lanes_cum"]["gap"]) - cum_at(h, edges, f["lanes_cum"]["gap"]),
                                        all=cum_at(h, edges, b["lanes_cum"]["all"]) - cum_at(h, edges, f["lanes_cum"]["all"])) for h in HORIZONS},
               prediction=dict(range=list(T_PRED), held=bool(T_PRED[0] <= arrest <= T_PRED[1])))
    res["reading"] = "target re-derived" if gate["passes"] else "no storage-validated target"
    _save_json(out, "W4b1g_Tdense", res)
    for k, r in runs.items():
        log(f"  T_dense {k}: closure end {r['closure_end'] / L:+.4f} L ({abs(r['closure_end']) / r['rain']:.2e} of rain); gap {r['lanes_end']['gap'] / L:.3f} L "
            f"(archived {archived[k]['lanes_end']['gap'] / L:.3f}); Manning on frames gap {r['manning_frames']['gap'] / L:.3f} L")
    log(f"  T_dense: {res['reading']} (paired {gate['paired'] / L:.3f} L); arrest_ref' {arrest / L:.3f} L (dense Manning {man / L:.3f}; archived "
        f"overlandsum {res['archived_arrest']['overlandsum'] / L:.3f}, Manning {res['archived_arrest']['manning_frames'] / L:.3f}); "
        f"T' = [{res['band'][0] / L:.1f}, {res['band'][1] / L:.1f}] L")
    return res


# ======================================================================================================================
# K -- the contact model (§2.4; §7 deviation 2)
# ======================================================================================================================
K_TOL = dict(zero_head=1e-3, ledger=1e-6, equiv=1e-12, baseline=1e-12)
H1_SPEC = [("storm", 0.3, 0.0075, 1.0, 0.0), ("rec", 0.6, 0.015, 0.0, 0.0)]       # C1-on's depth at twice its intensity
H2_SPEC = [("supply", 0.6, 0.015, 0.0, 0.25), ("rest", 0.3, 0.0075, 0.0, 0.0)]    # C1-off's volume at half its rate
PAD_PHASES = {"amp864": ("storm",), "amp86.4": ("storm", "recession")}          # A2's validated phases
PAD_WT_DEPTH = 0.65                                                               # the pad's terrain-parallel table


def _zero_head(cfg, kind, press, contact="K1", chunks=60, S_drain=0.21):
    """|E| per segment over `chunks` storm chunks at V = 0 on a fixed field (W4b-1f c0_zero_head with the contact model)."""
    import w4b_ladder as w
    host = fl.FieldHost(cfg, press)
    c, net, info, _r, _d = w.coupler_for(cfg, kind, S_drain, host, mapping="layers", elevation=True, profile="discrete", contact=contact)
    V = np.zeros(net.n)
    Es = []
    for _ in range(chunks):
        E, *_ = c._advance_submodels(w.DT_STORM, V, c.contacts(V))
        Es.append(E.copy())
    Es = np.array(Es)
    closure = float(c.k1.ledger_closure().max()) if contact != "lumped" else float("nan")
    return dict(E_last=Es[-1].tolist(), E_last_max=float(np.abs(Es[-1]).max()), E_max_any=float(np.abs(Es).max()),
                passes=bool(np.abs(Es[-1]).max() <= K_TOL["zero_head"]), ledger_closure_max=closure)


def stage_K0(out, log=print):
    """K0 (§2.4; §7 deviation 2): (i) zero head on the contour IC and on the flattened pad (the pad IC reported), (ii) the
    batched column against RadialRichards(planar), (iii) the ledger -> W4b1g_K0.json."""
    import w4b_ladder as w
    from dataclasses import replace
    from pids_network.exchange.planar_stack import PlanarStack, HEAD, SEEPAGE
    from pids_network.exchange.radial import RadialRichards
    from pids_network.sidecar import parflow_host as ph
    if _load_json(out, "W4b1g_K0") is not None:
        raise SystemExit("W4b1g_K0.json exists (immutable)")
    t0 = time.perf_counter()
    cfg_c = fl._rep_cfg()
    contour = _zero_head(cfg_c, "contour", fl.rep_ic(cfg_c))
    cfg_f = replace(w.box("pad", "loam", 0.25, sumps=True), sx=0.0, sy=0.0, pad=None)
    flat = np.broadcast_to((cfg_f.centre_depth_k() - PAD_WT_DEPTH)[:, None, None], (cfg_f.nz, cfg_f.ny, cfg_f.nx)).copy()
    pad_flat = _zero_head(cfg_f, "pad", flat)
    cfg_p = w.box("pad", "loam", 0.25, sumps=True)
    pad_ic = _zero_head(cfg_p, "pad", ph.initial_pressure_field(cfg_p, ("hydrostatic", w.Z_WT)))
    # (ii) one column, four chunks of mixed walls, the controller included
    soil = ph.vg_of(cfg_c)
    ref = RadialRichards(soil, 0.125, 0.5, n=96, geometry="planar"); ref.set_initial(-0.3)
    st = PlanarStack(soil, 0.125, 0.5, m=1, n=96); st.set_initial(-0.3)
    rels = []
    for wall, far in ((("head", 0.05), -0.3), (("head", 0.12), -0.25), (("seepage", -1 / 14.5), -0.2), (("head", -0.01), -0.4)):
        ref.advance_to(ref.t + w.DT_STORM, wall=wall, far=("dirichlet", far))
        st.advance([0], w.DT_STORM, [HEAD if wall[0] == "head" else SEEPAGE], [wall[1]], [far])
        rels.append(float(np.abs(st.psi[0] - ref.psi).max() / np.abs(ref.psi).max()))
    res = dict(prereg=PREREG, deviation=2, contour=contour, pad_flat=pad_flat, pad_ic_reported=pad_ic,
               equivalence=dict(rel_max=max(rels), per_chunk=rels, passes=bool(max(rels) <= K_TOL["equiv"])),
               ledger=dict(contour=contour["ledger_closure_max"], pad_flat=pad_flat["ledger_closure_max"],
                           passes=bool(max(contour["ledger_closure_max"], pad_flat["ledger_closure_max"]) <= K_TOL["ledger"])),
               wall_s=time.perf_counter() - t0)
    res["passes"] = bool(contour["passes"] and pad_flat["passes"] and res["equivalence"]["passes"] and res["ledger"]["passes"])
    _save_json(out, "W4b1g_K0", res)
    log(f"  K0: {'PASS' if res['passes'] else 'FAIL'} -- zero head contour {contour['E_last_max']:.2e}, flat pad {pad_flat['E_last_max']:.2e} m^3/d "
        f"(pad IC, reported: {pad_ic['E_last_max']:.2e}); equivalence {max(rels):.1e}; ledger {res['ledger']['contour']:.1e} / {res['ledger']['pad_flat']:.1e}")
    return res


def _phase_E(times, E_tot, phases):
    t = np.asarray(times, float)
    dts = np.diff(t)
    return {k: float((E_tot[a:b] * dts[a:b]).sum()) for k, (a, b) in phases.items()}


def pad_harness(tag, contact, root=fl.REF_RUNS, log=print):
    """H3-H5 (§2.4; §7 deviation 2): the contact on a pad reference's resolved histories through the V2b represented
    configuration; E by A2's phases (storm 0-0.6, recession 0.6-0.9) against A2's archived W and U, with C1's rule."""
    import w4b_ladder as w
    A = _load_json(OUT_1F, "W4b1f_A")
    run = fl.ResolvedRun(tag, root)
    vel = contact == "K2"                                         # K2's source needs the resolved velz
    fr = run.frames("storm", velocities=vel) + run.frames("rec", velocities=vel)[1:]
    times = np.array([f["t"] for f in fr])
    cfg = w.box("pad", "loam", 0.25, sumps=True, velocities=True)
    host = fl.FieldHost(cfg, fl.represent_field(fr[0]["press"], run.dx, cfg.nx, cfg.dx))
    c, net, info, _r, _d = w.coupler_for(cfg, "pad", w.REF["v2b_s_drain"], host, mapping="layers", elevation=True, profile="discrete", contact=contact)
    r0, r1, c0, c1 = fl.FILL_BOX
    top = run.zc[-1, r0:r1 + 1, c0:c1 + 1] + 0.5 * run.dz * run.dzs[-1]
    wt_rows = top.mean(axis=1) - PAD_WT_DEPTH                       # the table under each fill row
    rows_seg = [[j] for j in range(18)] + [[18, 19, 20]]
    Vs = []
    for f in fr:
        h = fl.fill_heads(f["press"], run.zc, fl.FILL_BOX)
        d = np.where(np.isfinite(h), h - wt_rows, 0.0)
        Vs.append(np.array([s.n_f * s.w * s.L * min(max(float(np.mean(d[rs])), 0.0), s.D) for s, rs in zip(net.segments, rows_seg)]))
    fields = [fl.represent_field(f["press"], run.dx, cfg.nx, cfg.dx) for f in fr]
    hz = fl.contact_harness(c, host, times, fields, Vs, vconv=(fl.resolved_vconv(fr, cfg, run.dx) if vel else None))
    E_tot = hz["E"].sum(axis=1)
    i6 = int(np.argmin(np.abs(times - STORM)))
    ph_idx = {"storm": (0, i6), "recession": (i6, times.size - 1)}
    E_ph = _phase_E(times, E_tot, ph_idx)
    Ew_ph = _phase_E(times, hz["Ew"].sum(axis=1), ph_idx)
    Ed_ph = _phase_E(times, hz["Ed"].sum(axis=1), ph_idx)
    keep = PAD_PHASES[tag]
    W = {k: float(A["A2"][tag][k]["W"]) for k in keep}
    U = {k: float(A["A2"][tag][k]["U"]) for k in keep}
    rule = fl.c1_rule({k: E_ph[k] for k in keep}, W, U)
    out = dict(tag=tag, contact=contact, E_by_phase=E_ph, Ew_by_phase=Ew_ph, Ed_by_phase=Ed_ph, W=W, U=U, phases_read=list(keep), rule=rule,
               V_max_series=float(np.max([v.sum() for v in Vs])), validated={k: bool(A["A2"][tag][k]["validated"]) for k in keep})
    log(f"  pad harness {tag} [{contact}]: E {({k: round(v / L, 3) for k, v in E_ph.items()})} L vs W {({k: round(v / L, 3) for k, v in W.items()})} -> {rule['verdict']}")
    return out


def stage_Kdev(out, log=print):
    """K-dev (§2.4): the lumped baseline reproduced on C1's histories, then K1 on C1-on and C1-off -> W4b1g_Kdev.json."""
    if _load_json(out, "W4b1g_Kdev") is not None:
        raise SystemExit("W4b1g_Kdev.json exists (immutable)")
    K0 = _load_json(out, "W4b1g_K0")
    if K0 is None or not K0["passes"]:
        raise SystemExit("K-dev needs G-K0")
    t0 = time.perf_counter()
    c1 = _load_json(OUT_1F, "W4b1f_C_C1r")
    S = float(c1["S_drain"])
    runs = dict(on=(c1["on"], fl.C_STORM), off=(c1["off"], fl.C_SUPPLY))
    res = dict(prereg=PREREG, S_drain=S, baseline={}, K1={})
    for lab, (r, spec) in runs.items():
        b = fl.c1_analyze(r["wd"], r["run"], lab, spec, S_drain=S, walls=r["wall_s"], log=log, contact="lumped")
        diff = max(abs(b["E_by_phase"][k] - r["E_by_phase"][k]) for k in r["E_by_phase"])
        res["baseline"][lab] = dict(E_by_phase=b["E_by_phase"], archived=r["E_by_phase"], max_abs_diff=diff, reproduces=bool(diff <= K_TOL["baseline"]))
        if not res["baseline"][lab]["reproduces"]:
            _save_json(out, "W4b1g_Kdev", res)
            raise SystemExit(f"K-dev: the lumped harness does not reproduce W4b1f_C_C1r on C1-{lab} ({diff!r} m^3)")
        k1 = fl.c1_analyze(r["wd"], r["run"], lab, spec, S_drain=S, walls=r["wall_s"], log=log, contact="K1")
        res["K1"][lab] = {q: k1[q] for q in ("phases", "E_by_phase", "Ew_by_phase", "Ed_by_phase", "rule", "meter", "Ew_total", "Ed_total", "E_series")}
    on, off = res["K1"]["on"]["rule"]["verdict"], res["K1"]["off"]["rule"]["verdict"]
    if on == "contact holds" and off == "contact holds":
        reading = "K1 holds"
    elif off == "contact holds":
        reading = "vertical wetting under K1"
    else:
        reading = "no contact candidate"
    res.update(reading=reading, wall_s=time.perf_counter() - t0,
               prediction=dict(K1_off="contact holds", K1_on="partial or fails", held=bool(off == "contact holds" and on != "contact holds")))
    _save_json(out, "W4b1g_Kdev", res)
    log(f"  K-dev: C1-on {on}, C1-off {off} -> '{reading}'")
    return res


def stage_K2dev(out, log=print):
    """K2 on C1's histories (§2.4: built on K-dev's 'vertical wetting under K1'; §7 deviation 3) -> W4b1g_K2dev.json; the
    final dev reading 'K2 holds' iff C1-on and C1-off both hold."""
    if _load_json(out, "W4b1g_K2dev") is not None:
        raise SystemExit("W4b1g_K2dev.json exists (immutable)")
    dev = _load_json(out, "W4b1g_Kdev")
    if dev is None or dev["reading"] != "vertical wetting under K1":
        raise SystemExit("K2 runs only on K-dev's 'vertical wetting under K1'")
    t0 = time.perf_counter()
    c1 = _load_json(OUT_1F, "W4b1f_C_C1r")
    S = float(c1["S_drain"])
    res = dict(prereg=PREREG, deviation=3, K2={})
    for lab, (r, spec) in dict(on=(c1["on"], fl.C_STORM), off=(c1["off"], fl.C_SUPPLY)).items():
        k2 = fl.c1_analyze(r["wd"], r["run"], lab, spec, S_drain=S, walls=r["wall_s"], log=log, contact="K2")
        res["K2"][lab] = {q: k2[q] for q in ("phases", "E_by_phase", "Ew_by_phase", "Ed_by_phase", "rule", "meter", "Ew_total", "Ed_total", "E_series")}
    on, off = res["K2"]["on"]["rule"]["verdict"], res["K2"]["off"]["rule"]["verdict"]
    res.update(reading=("K2 holds" if (on == off == "contact holds") else "no contact candidate"), wall_s=time.perf_counter() - t0,
               prediction=dict(K2="holds on both", held=bool(on == off == "contact holds")))
    _save_json(out, "W4b1g_K2dev", res)
    log(f"  K2-dev: C1-on {on}, C1-off {off} -> '{res['reading']}'")
    return res


def stage_Khold(out, contact=None, log=print):
    """K-hold (§2.4): H1 / H2 (new resolved contour runs, fresh) and H3-H5 (the pad references) with the dev-selected
    candidate; the lumped contact beside it for comparison -> W4b1g_Khold.json."""
    import w4b1dd_diag as dd
    if _load_json(out, "W4b1g_Khold") is not None:
        raise SystemExit("W4b1g_Khold.json exists (immutable)")
    dev = _load_json(out, "W4b1g_Kdev")
    k2 = _load_json(out, "W4b1g_K2dev")
    final = k2["reading"] if (dev["reading"] == "vertical wetting under K1" and k2 is not None) else dev["reading"]
    sel = contact or {"K1 holds": "K1", "K2 holds": "K2"}.get(final)
    if sel is None:
        raise SystemExit(f"K-hold: no candidate held on dev ({dev['reading']})")
    t0 = time.perf_counter()
    cb = fl._cb()
    S = float(dev["S_drain"])
    res = dict(prereg=PREREG, candidate=sel, contour={}, pad={})
    for lab, spec in (("H1_on2", H1_SPEC), ("H2_off2", H2_SPEC)):
        dd._fresh_dir(out, lab)
        wd = os.path.join(out, lab)
        names, walls = cb.run_resolved(wd, lab, True, spec, log=log)
        for con in (sel, "lumped"):
            a = fl.c1_analyze(wd, names, lab, spec, S_drain=S, walls=walls, log=log, contact=con)
            res["contour"].setdefault(lab, {})[con] = {q: a[q] for q in ("phases", "E_by_phase", "Ew_by_phase", "Ed_by_phase", "rule", "meter", "meter_whole")}
    for tag in PAD_PHASES:
        for con in (sel, "lumped"):
            res["pad"].setdefault(tag, {})[con] = pad_harness(tag, con, log=log)
    meters_ok = all(all(m["validated"] for m in v[sel]["meter"].values()) for v in res["contour"].values())
    verd = {f"{lab}": v[sel]["rule"]["verdict"] for lab, v in res["contour"].items()}
    verd.update({f"{tag}": v[sel]["rule"]["verdict"] for tag, v in res["pad"].items()})
    confirmed = bool(verd["H1_on2"] == "contact holds" and verd["H2_off2"] == "contact holds"
                     and all(v != "contact fails" for k, v in verd.items() if k in PAD_PHASES))
    res.update(G_K=bool(meters_ok), verdicts=verd, reading=("confirmed" if (confirmed and meters_ok) else "not confirmed"), wall_s=time.perf_counter() - t0)
    _save_json(out, "W4b1g_Khold", res)
    log(f"  K-hold [{sel}]: {verd} -> '{res['reading']}' (G-K {'PASS' if meters_ok else 'FAIL'})")
    return res


# ======================================================================================================================
# P -- the binned hydrograph and the sliver readings (§2.3)
# ======================================================================================================================
REF_BINS = np.concatenate([np.arange(41) * 0.015, STORM + np.arange(1, 41) * 0.0075])     # the references' frame grid
BINS_001 = np.round(np.arange(91) * 0.01, 10)                                              # W4b-1f's 0.01-d bins
SLIVER = dict(min_ratio=0.5, spill_ratio=1.5)


def binned(edges, cum, bins):
    """Volumes per bin [m^3] from a cumulative series at chunk ends, each chunk at a uniform rate (linear in the cumulative)."""
    return np.diff(np.interp(np.asarray(bins, float), np.asarray(edges, float), np.asarray(cum, float)))


def hydro_metrics(t_f, cum_f, t_c, cum_c, bins=REF_BINS):
    """The binned feature hydrograph against its control: the peak rate and its bin, the control's peak, the largest
    feature - control excess and its bin [m^3/d]."""
    w = np.diff(bins)
    rf, rc = binned(t_f, cum_f, bins) / w, binned(t_c, cum_c, bins) / w
    i, j = int(np.argmax(rf)), int(np.argmax(rf - rc))
    return dict(peak=float(rf[i]), peak_bin=[float(bins[i]), float(bins[i + 1])], control_peak=float(rc.max()),
                max_excess=float(rf[j] - rc[j]), max_excess_bin=[float(bins[j]), float(bins[j + 1])])


def per_chunk_peak(t, cum):
    t, cum = np.asarray(t, float), np.asarray(cum, float)
    r = np.diff(cum) / np.diff(t)
    i = int(np.argmax(r))
    return dict(peak=float(r[i]), t0=float(t[i]), dt=float(t[i + 1] - t[i]))


def sliver_readings(times, spill, t_switch=STORM):
    """P (i) the chunks ending at the rain switch and at the end against their predecessors (no chunk < 0.5 x its
    neighbours' nominal), (ii) the rain-off chunk's spill rate against the mean of the three preceding storm chunks."""
    t = np.asarray(times, float)
    sp = np.asarray(spill, float)
    dt = np.concatenate([[0.0], np.diff(t)])
    j = int(np.flatnonzero(np.abs(t - t_switch) < 1e-9)[0])
    r_sw = float(min(dt[j], dt[j - 1]) / max(dt[j - 3], dt[j - 2]))
    r_end = float(min(dt[-1], dt[-2]) / max(dt[-4], dt[-3]))
    rate = sp / np.where(dt > 0, dt, np.nan)
    prev = float(np.mean(rate[j - 3:j]))
    return dict(dt_last4_switch=dt[j - 3:j + 1].tolist(), ratio_switch=r_sw, ratio_end=r_end,
                i_holds=bool(r_sw >= SLIVER["min_ratio"] - 1e-9 and r_end >= SLIVER["min_ratio"] - 1e-9),
                spill_rate_switch=float(rate[j]), spill_rate_prev_mean=prev,
                ii_holds=bool(rate[j] <= SLIVER["spill_ratio"] * prev + 1e-15) if prev > 0 else bool(rate[j] <= 1e-12))


# ======================================================================================================================
# The frozen set (§2.5; logged in §7 before C3' / D), C3' and D
# ======================================================================================================================
FROZEN = dict(M23=True, contact="lumped")   # §7 deviation 4 (before C3' / D): A' 'both' -> M23; P -> M24 + M25 (always); K 'no contact candidate'
C3P_LEVELS = {"L1": 1.0, "L2": 0.5, "L4": 0.25}
SEAL_REL = 1e-3                                                   # G-M23


def _frozen():
    if FROZEN is None:
        raise SystemExit("the candidate set is frozen in §7 (and in w4b1g.FROZEN) before C3' / D")
    return FROZEN


def _cfg(kind, seal):
    import w4b_ladder as w
    from dataclasses import replace
    cfg = fl._rep_cfg() if kind == "contour" else w.box("pad", "loam", 0.25, sumps=True, velocities=True)
    return replace(cfg, seal_footprint=True) if seal else cfg


def _seal_check(rc, rk, zones):
    """G-M23: the sealed column's (the sump cells below the top cell) storage change, coupled vs control, at the end."""
    a = rc.st["end"]["zones"]["sump_col_below_top"] - rc.st["t0"]["zones"]["sump_col_below_top"]
    b = rk.st["end"]["zones"]["sump_col_below_top"] - rk.st["t0"]["zones"]["sump_col_below_top"]
    return dict(coupled=float(a), control=float(b), ratio=float(abs(a) / abs(b)) if b else float("inf"),
                passes=bool(abs(a) <= SEAL_REL * abs(b)))


def stage_C3p(out, levels=tuple(C3P_LEVELS), log=print):
    """C3' (§2.5): the contour box's represented twin coupled with the frozen set at L1 / L2 / L4, fresh controls; the
    resolved side = W4b-1f's archived pair (storage) and T's overlandsum -> W4b1g_C3p_<level>.json."""
    import w4b1dd_diag as dd
    import w4b_ladder as w
    F = _frozen()
    cb = fl._cb()
    c1 = _load_json(OUT_1F, "W4b1f_C_C1r")
    c3 = _load_json(OUT_1F, "W4b1f_C_C3")
    T = _load_json(out, "W4b1g_T")
    on = c1["on"]
    S_drain = float(c1["S_drain"])
    res_P, res_O = float(c3["resolved"]["end"]["P"]), float(T["contour"]["reduction_end"])
    strip = float(c3["resolved"]["strip_control_end"])
    tf, tb = T["contour"]["feature"], T["contour"]["control"]
    for lv in levels:
        name = f"W4b1g_C3p_{lv}"
        if _load_json(out, name) is not None:
            continue
        tag = f"C3p_{lv}"
        for t_ in (tag, tag + "_ctl"):
            dd._fresh_dir(out, t_)
        t0 = time.perf_counter()
        d = w.pair(out, tag, _cfg("contour", F["M23"]), "contour", S_drain, log, ic_of=lambda cfg: ("field", fl.rep_ic(cfg)),
                   refine=C3P_LEVELS[lv], submodel_dt_frac=1.0 / 64, mapping="layers", elevation=True, profile="discrete",
                   feedback=dict(w.FEEDBACK_1D), capacity_law="axial", min_chunk_frac=0.5, contact=F["contact"])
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
                           lane_reduction=float(np.interp(times[i], *np.asarray(rk.z["lane_all"])) - np.interp(times[i], *np.asarray(rc.z["lane_all"]))),
                           zones={z: dict(coupled=rc.st[k]["zones"][z] - rc.st["t0"]["zones"][z], control=rk.st[k]["zones"][z] - rk.st["t0"]["zones"][z])
                                  for z in zones})
        ex = np.asarray(rc.z["exchange_rate"], float)[1:]
        E_ph = {k: fl._phase_volume(times, ex, tuple(on["phases"][k])) for k in on["phases"]}
        rule = fl.c1_rule(E_ph, {k: m["W"] for k, m in on["meter"].items()}, {k: m["U"] for k, m in on["meter"].items()})
        within = dict(storage=bool(abs(rows["end"]["P"] - res_P) <= 0.10 * abs(res_P)),
                      overlandsum=bool(abs(rows["end"]["lane_reduction"] - res_O) <= 0.10 * abs(res_O)))
        led = fl._json(rc.z, "coupler_ledger")
        import w4b1e_timing as tm
        lane_f, lane_c = np.asarray(rc.z["lane_all"]), np.asarray(rk.z["lane_all"])
        r = dict(level=lv, frozen=F, wall_s=time.perf_counter() - t0, states=rows, E_by_phase=E_ph, rule=rule, within_10pct=within,
                 reading_i=bool(within["storage"] and within["overlandsum"]),
                 Ex=dict(storage=rows["end"]["P"] - res_P, overlandsum=rows["end"]["lane_reduction"] - res_O, strip=strip),
                 resolved=dict(P=res_P, overlandsum=res_O),
                 G_C=dict(host_resid_over_rain=float(d["coupled"]["resid_over_rain"]), network_closure=tm.network_closure(rc.z, led),
                          passes=bool(abs(float(d["coupled"]["resid_over_rain"])) <= 1e-3 and abs(tm.network_closure(rc.z, led)) <= 1e-8)),
                 seal=_seal_check(rc, rk, zones) if F["M23"] else None,
                 sliver=sliver_readings(times, np.asarray(rc.z["spill"], float)),
                 hydro=dict(represented=hydro_metrics(lane_f[0], lane_f[1], lane_c[0], lane_c[1]),
                            resolved=hydro_metrics(tf["edges"], tf["edge_cum"], tb["edges"], tb["edge_cum"]),
                            per_chunk=per_chunk_peak(lane_f[0], lane_f[1])),
                 V_rain_off=float(V[rc.st["rain_off"]["index"]]), V_end=float(V[-1]),
                 coupled={k: v for k, v in d["coupled"].items() if not isinstance(v, (list, dict))},
                 control={k: v for k, v in d["control"].items() if not isinstance(v, (list, dict))})
        _save_json(out, name, r)
        log(f"  C3' {lv}: P {rows['end']['P'] / L:.2f} L vs {res_P / L:.2f}; overlandsum {rows['end']['lane_reduction'] / L:.2f} vs {res_O / L:.2f} "
            f"(within 10 %: {within}); E {({k: round(v / L, 2) for k, v in E_ph.items()})} -> {rule['verdict']}; "
            f"G-C {r['G_C']['passes']}; seal {r['seal']}; {r['wall_s']:.0f} s")


def d_runs():
    """The D matrix from the frozen set: the full set at L1 / L2 / L4; at L4 the base {M24, M25} and each candidate alone."""
    F = _frozen()
    full = dict(M23=F["M23"], contact=F["contact"])
    runs = [(f"full_{lv}", lv, full) for lv in ("L1", "L2", "L4")]
    att = [("base_L4", "L4", dict(M23=False, contact="lumped"))]
    if F["M23"] and F["contact"] != "lumped":
        att += [("M23_L4", "L4", dict(M23=True, contact="lumped")), ("K_L4", "L4", dict(M23=False, contact=F["contact"]))]
    return runs + [a for a in att if a[2] != full]


D_REFINE = {"L1": 1.0, "L2": 0.5, "L4": 0.25}


def stage_D(out, only=None, log=print):
    """D (§2.6): V2b with the frozen set; each run with a fresh matched control -> W4b1g_D_<run>.json."""
    import w4b1dd_diag as dd
    import w4b_ladder as w
    import w4b1e_timing as tm
    Td = _load_json(out, "W4b1g_Tdense")
    band = tuple(Td["band"]) if Td and Td["reading"] == "target re-derived" else None
    for name, lv, spec in d_runs():
        if only and name not in only.split(","):
            continue
        if _load_json(out, f"W4b1g_D_{name}") is not None:
            continue
        tag = f"D_{name}"
        for t_ in (tag, tag + "_ctl"):
            dd._fresh_dir(out, t_)
        t0 = time.perf_counter()
        d = w.pair(out, tag, _cfg("pad", spec["M23"]), "pad", w.REF["v2b_s_drain"], log, refine=D_REFINE[lv], submodel_dt_frac=1.0 / 64,
                   mapping="layers", elevation=True, profile="discrete", feedback=dict(w.FEEDBACK_1D), capacity_law="axial",
                   min_chunk_frac=0.5, contact=spec["contact"])
        z = fl._npz(os.path.join(out, tag, "coupled.npz"))
        zc = fl._npz(os.path.join(out, tag + "_ctl", "control.npz"))
        led = fl._json(z, "coupler_ledger")
        b = tm.books(z, led)
        lf, lc = np.asarray(z["lane_all"]), np.asarray(zc["lane_all"])
        gf, gc = np.asarray(z["lane_gap"]), np.asarray(zc["lane_gap"])
        res = dict(run=name, level=lv, spec=spec, wall_s=time.perf_counter() - t0, dQ_gap_m3=d["dQ_gap_m3"], dQ_all_m3=d["dQ_all_m3"],
                   band=list(band) if band else None, inside_band=(bool(band[0] <= d["dQ_gap_m3"] <= band[1]) if band else None),
                   band_original=list(BAND_ORIG), inside_band_original=bool(BAND_ORIG[0] <= d["dQ_gap_m3"] <= BAND_ORIG[1]),
                   gap_reduction_0p2=float(np.interp(0.2, *gc) - np.interp(0.2, *gf)),
                   host_resid_over_rain=float(d["coupled"]["resid_over_rain"]), control_resid_over_rain=float(d["control"]["resid_over_rain"]),
                   network_closure=tm.network_closure(z, led), schedule_identity=bool(d["control"]["schedule_identity"]),
                   storm_exchange=float(b["storm"]["exchange"]), storm_exchange_wet=float(b["storm"]["exchange_wet"]),
                   recession_exchange=float(b["recession"]["exchange"]), partition=tm.storm_partition(z, led), ledger=led,
                   sliver=sliver_readings(np.asarray(z["times"], float), np.asarray(z["spill"], float)),
                   hydro=dict(all=hydro_metrics(lf[0], lf[1], lc[0], lc[1]), gap=hydro_metrics(gf[0], gf[1], gc[0], gc[1]),
                              all_001=hydro_metrics(lf[0], lf[1], lc[0], lc[1], BINS_001), per_chunk=per_chunk_peak(lf[0], lf[1])),
                   coupled={k: v for k, v in d["coupled"].items() if not isinstance(v, (list, dict))},
                   control={k: v for k, v in d["control"].items() if not isinstance(v, (list, dict))})
        res["G_D"] = bool(abs(res["host_resid_over_rain"]) <= 1e-3 and abs(res["network_closure"]) <= 1e-8 and res["schedule_identity"])
        if spec["M23"]:
            rc = fl.RepresentedRun(os.path.join(out, tag), "coupled.npz")
            rk = fl.RepresentedRun(os.path.join(out, tag + "_ctl"), "control.npz")
            zones = fl.zone_masks_represented((rc.nz, rc.ny, rc.nx))
            rc.st, rk.st = rc.storages(zones), rk.storages(zones)
            res["seal"] = _seal_check(rc, rk, zones)
        _save_json(out, f"W4b1g_D_{name}", res)
        log(f"  D {name}: arrest {d['dQ_gap_m3'] / L:.3f} L (T' {band}: {res['inside_band']}; [157, 167]: {res['inside_band_original']}); "
            f"all lanes {d['dQ_all_m3'] / L:.3f} L; storm exchange {res['storm_exchange'] / L:+.3f} L; G-D {res['G_D']}; {res['wall_s']:.0f} s")


# ======================================================================================================================
# The evaluator -> W4b1g_gates.json
# ======================================================================================================================
def evaluate(out, log=print):
    """Every gate, reading and registered prediction of the package from its archives -> W4b1g_gates.json (written once)."""
    if _load_json(out, "W4b1g_gates") is not None:
        raise SystemExit("W4b1g_gates.json exists (immutable)")
    T, Td, A1p = _load_json(out, "W4b1g_T"), _load_json(out, "W4b1g_Tdense"), _load_json(out, "W4b1g_A1p")
    K0, Kd, K2 = _load_json(out, "W4b1g_K0"), _load_json(out, "W4b1g_Kdev"), _load_json(out, "W4b1g_K2dev")
    C = {lv: _load_json(out, f"W4b1g_C3p_{lv}") for lv in C3P_LEVELS}
    D = {n: _load_json(out, f"W4b1g_D_{n}") for n, _lv, _s in d_runs()}
    D1f = {lv: _load_json(OUT_1F, f"W4b1f_D_{lv}") for lv in ("L1", "L2", "L4")}
    band = Td["band"] if Td["reading"] == "target re-derived" else None
    g = dict(prereg=PREREG, frozen=FROZEN)
    g["T"] = dict(first_pass=dict(gate=T["gate"]["passes"], paired_L=T["gate"]["paired"] / L, arrest_ref_L=T["arrest_ref"] / L),
                  fallback=dict(gate=Td["gate"]["passes"], paired_L=Td["gate"]["paired"] / L, per_run_rel={k: v["rel"] for k, v in Td["gate"]["per_run"].items()},
                                arrest_ref_L=Td["arrest_ref"] / L, arrest_manning_dense_L=Td["arrest_manning_dense"] / L, band_L=[x / L for x in Td["band"]],
                                band_manning_rule_L=[x / L for x in T["band_manning_rule"]], arrest_ref_amp86_4_L=Td["arrest_ref_amp86_4"] / L),
                  reading=Td["reading"], prediction=dict(range_L=[145, 155], held=bool(Td["prediction"]["held"])))
    g["A1p"] = dict(gate=A1p["gate_passes"], identity_rel=A1p["identity_resolved"]["rel_err"], reading=A1p["reading"]["reading"],
                    M23_triggered=A1p["M23_triggered"], prediction=A1p["prediction"])
    g["K"] = dict(G_K0=K0["passes"], K0=dict(contour=K0["contour"]["E_last_max"], pad_flat=K0["pad_flat"]["E_last_max"], pad_ic=K0["pad_ic_reported"]["E_last_max"],
                                             equivalence=K0["equivalence"]["rel_max"], ledger=K0["ledger"]),
                  baseline_reproduces=all(v["reproduces"] for v in Kd["baseline"].values()),
                  K1={lab: dict(E_L={k: v / L for k, v in r["E_by_phase"].items()}, verdict=r["rule"]["verdict"]) for lab, r in Kd["K1"].items()},
                  K2=({lab: dict(E_L={k: v / L for k, v in r["E_by_phase"].items()}, verdict=r["rule"]["verdict"]) for lab, r in K2["K2"].items()} if K2 else None),
                  dev_reading=Kd["reading"], final_reading=(K2["reading"] if K2 else Kd["reading"]), hold="not run (no candidate held on dev)",
                  predictions=dict(K1=Kd["prediction"], K2=(K2["prediction"] if K2 else None), held_out="not tested"))
    gc = {lv: (c["G_C"] if c else None) for lv, c in C.items()}
    g["C3p"] = {lv: (dict(P_L=c["states"]["end"]["P"] / L, overlandsum_L=c["states"]["end"]["lane_reduction"] / L, resolved_P_L=c["resolved"]["P"] / L,
                          resolved_overlandsum_L=c["resolved"]["overlandsum"] / L, within_10pct=c["within_10pct"], reading_i=c["reading_i"],
                          rule=c["rule"]["verdict"], E_L={k: v / L for k, v in c["E_by_phase"].items()}, Ex_L={k: v / L for k, v in c["Ex"].items()},
                          G_C=c["G_C"], seal=c["seal"], sliver=c["sliver"], hydro=c["hydro"], wall_s=c["wall_s"]) if c else None) for lv, c in C.items()}
    g["C3p_prediction"] = dict(reading_i_every_level=bool(all(c and c["reading_i"] for c in C.values())),
                               rule_contact_fails=bool(all(c and c["rule"]["verdict"] == "contact fails" for c in C.values())))
    g["D"] = {n: (dict(arrest_L=d["dQ_gap_m3"] / L, all_lanes_L=d["dQ_all_m3"] / L, inside_T=d["inside_band"], inside_original=d["inside_band_original"],
                       gap_reduction_0p2_L=d["gap_reduction_0p2"] / L, storm_exchange_L=d["storm_exchange"] / L, recession_exchange_L=d["recession_exchange"] / L,
                       capture_L=d["partition"].get("captured", float("nan")) / L if isinstance(d["partition"].get("captured"), (int, float)) else None,
                       G_D=d["G_D"], host_resid_over_rain=d["host_resid_over_rain"], network_closure=d["network_closure"], schedule_identity=d["schedule_identity"],
                       seal=d.get("seal"), sliver=d["sliver"], hydro=d["hydro"], wall_s=d["wall_s"]) if d else None) for n, d in D.items()}
    full = {lv: D.get(f"full_{lv}") for lv in ("L1", "L2", "L4")}
    arrests = [full[lv]["dQ_gap_m3"] for lv in full if full[lv]]
    g["D_reading"] = dict(band_T_L=[x / L for x in band] if band else None, spread_full_L=(max(arrests) - min(arrests)) / L if arrests else None,
                          full_inside_T={lv: (full[lv]["inside_band"] if full[lv] else None) for lv in full},
                          full_inside_original={lv: (full[lv]["inside_band_original"] if full[lv] else None) for lv in full})
    base, f4 = D.get("base_L4"), full["L4"]
    g["P"] = dict(sliver_i_all=bool(all(d["sliver"]["i_holds"] for d in D.values() if d) and all(c["sliver"]["i_holds"] for c in C.values() if c)),
                  sliver_ii_all=bool(all(d["sliver"]["ii_holds"] for d in D.values() if d) and all(c["sliver"]["ii_holds"] for c in C.values() if c)),
                  base_vs_W4b1f_D_L4=(dict(d_arrest_L=(base["dQ_gap_m3"] - D1f["L4"]["dQ_gap_m3"]) / L,
                                           d_storm_exchange_L=(base["storm_exchange"] - D1f["L4"]["storm_exchange"]) / L,
                                           within_1p25L=bool(abs(base["dQ_gap_m3"] - D1f["L4"]["dQ_gap_m3"]) <= 1.25 * L)) if base else None))
    g["D_prediction"] = dict(M23_lowers_L4_by_40_55L=(dict(value_L=(base["dQ_gap_m3"] - f4["dQ_gap_m3"]) / L,
                                                          held=bool(40 * L <= base["dQ_gap_m3"] - f4["dQ_gap_m3"] <= 55 * L)) if (base and f4) else None),
                             full_L4_inside_T=(bool(f4["inside_band"]) if f4 else None), contact_gain="not testable (no contact candidate)")
    g["gates"] = dict(G_T=bool(Td["gate"]["passes"]), G_A1p=bool(A1p["gate_passes"]), G_K0=bool(K0["passes"]), G_K="not applicable",
                      G_M23=bool(all(x["seal"]["passes"] for x in list(C.values()) + list(D.values()) if x and x.get("seal"))),
                      G_C=bool(all(v and v["passes"] for v in gc.values())), G_D=bool(all(d and d["G_D"] for d in D.values())))
    _save_json(out, "W4b1g_gates", g)
    log(json.dumps(dict(gates=g["gates"], D_reading=g["D_reading"], D_prediction=g["D_prediction"], P=g["P"]), indent=1, default=float))
    return g


# ======================================================================================================================
# The Codex review (validation/sanity/W4b-1g_critical_review__2026-10-04.md; record §11): diagnostics from the archives
# only -- no gate, reading, target or cited archive changes
# ======================================================================================================================
H_AE_FILL = -1.0 / 14.5                                          # the fill's air entry [m]: K1's fringe threshold (h_ae,f)
PAD_BANDS = {"0-5": list(range(0, 6)), "6-14": list(range(6, 15)), "15": [15]}     # below the band / the lumped band / the top cell


def wall_layer_partition(frames, box, geom, h_ae=H_AE_FILL, bands=None):
    """A2's wall meter on one phase's frames split by layer: the same face rates, initial zero-velocity replacement, signs
    (+ = fill -> soil) and trapezoid as `fl.phase_meter`. Totals over all layers, the top layer and the layers below it; per
    wall; by the meter's water level (wet: zc < the fill head); by K1's fringe threshold (above the fringe: zc > the fill
    head - h_ae, every face when the fill holds no saturated cell); per layer band."""
    walls = fl.wall_cells(box)
    t = np.array([f["t"] for f in frames], float)
    rates = []
    for f in frames:
        ok = bool(np.any(f["velx"]) or np.any(f["vely"]) or np.any(f["velz"]))
        rates.append(fl.face_rates(f["velx"], f["vely"], f["velz"], box, geom["dx"], geom["dy"], geom["dz"], geom["dzs"]) if ok else None)
    for i in reversed(range(len(rates))):
        if rates[i] is None:
            if i + 1 >= len(rates) or rates[i + 1] is None:
                raise ValueError(f"frame {i}: no velocity field and no later frame to take it from")
            rates[i] = rates[i + 1]
    nz = frames[0]["press"].shape[0]
    lay, wet, above = (np.zeros((len(frames), nz)) for _ in range(3))
    by_wall = {w: np.zeros((len(frames), nz)) for w in fl.WALLS}
    for n, (f, r) in enumerate(zip(frames, rates)):
        h = fl.fill_head(f["press"], geom["zc"], box)
        for part in fl.WALLS:
            q = r[part]
            jj, ii = walls[part]
            zc = geom["zc"][:, jj, ii]
            m_wet = (zc < h) if h is not None else np.zeros_like(zc, bool)
            m_above = (zc > h - h_ae) if h is not None else np.ones_like(zc, bool)
            by_wall[part][n] = q.sum(axis=1)
            lay[n] += q.sum(axis=1)
            wet[n] += np.where(m_wet, q, 0.0).sum(axis=1)
            above[n] += np.where(m_above, q, 0.0).sum(axis=1)
    w = 0.5 * np.diff(t)
    integ = lambda y: (w[:, None] * (y[1:] + y[:-1])).sum(axis=0)          # per layer [m^3]
    L_, W_, A_ = integ(lay), integ(wet), integ(above)
    out = dict(all=float(L_.sum()), top=float(L_[-1]), below_top=float(L_[:-1].sum()), per_layer=L_.tolist(),
               wet=float(W_.sum()), dry=float((L_ - W_).sum()), wet_top=float(W_[-1]), dry_top=float(L_[-1] - W_[-1]),
               wet_below_top=float(W_[:-1].sum()), dry_below_top=float((L_ - W_)[:-1].sum()),
               above_fringe_below_top=float(A_[:-1].sum()), fringe_or_wet_below_top=float((L_ - A_)[:-1].sum()),
               by_wall={k: dict(all=float(integ(v).sum()), top=float(integ(v)[-1]), below_top=float(integ(v)[:-1].sum())) for k, v in by_wall.items()},
               t0=float(t[0]), t1=float(t[-1]), frames=len(frames), h_ae=h_ae)
    if bands:
        out["bands"] = {k: float(L_[list(idx)].sum()) for k, idx in bands.items()}
    return out


def _paired_at(t, ctl, feat):
    """The paired reduction control - feature at times t; each cumulative (times, values) linear inside its intervals."""
    return np.interp(t, *ctl) - np.interp(t, *feat)


def curve_gap(rep, res):
    """The largest |represented - resolved| paired reduction on the union of the four series' time axes (inside the common
    span); rep / res = (control (t, cum), feature (t, cum))."""
    axes = [np.asarray(a[0], float) for a in rep + res]
    t = np.unique(np.concatenate(axes))
    t = t[(t >= max(a[0] for a in axes)) & (t <= min(a[-1] for a in axes))]
    d = _paired_at(t, *rep) - _paired_at(t, *res)
    i = int(np.argmax(np.abs(d)))
    return dict(max_abs=float(abs(d[i])), signed=float(d[i]), t=float(t[i]), n=int(t.size))


def flag_table(z):
    """The interface loop's flagged booked chunks: index (chunk ending at times[index]), end time, scaled residual, the
    booked attempt's iterations and halvings."""
    f = np.asarray(z["fb_flag"], bool)
    idx = np.flatnonzero(f)
    return dict(count=int(idx.size), chunks=int(f.size - 1),
                flagged=[dict(index=int(i), t_end=float(z["times"][i]), resid=float(z["fb_resid"][i]), iters=int(z["fb_iters"][i]),
                              halvings=int(z["fb_halvings"][i])) for i in idx])


def barrier_counts(wd):
    """The reduced faces (< 1) in a run's FlowBarrier fields."""
    return {k: int((fl._read_pfb(os.path.join(wd, f"{k}.pfb")) < 1.0).sum()) for k in ("fbx", "fby", "fbz")}


def _dense_name(tag):
    v = fl.RES_RUNS[tag]
    return f"{v[:v.rfind('_g')]}_fm{DENSE_MULT}{v[v.rfind('_g'):]}"


def _review_contact(out_1f=OUT_1F, log=print):
    """§1 of the review: C1-on / C1-off's resolved walls by layer and fringe on W4b-1f's phase endpoints; K-dev beside."""
    c1 = _load_json(out_1f, "W4b1f_C_C1r")
    res = {}
    for lab in ("on", "off"):
        r = c1[lab]
        frames = fl.resolved_series(r["wd"], r["run"])
        g = fl.resolved_geom(r["wd"], r["run"])
        ph = {}
        for k, (a, b) in r["phase_index"].items():
            p = wall_layer_partition(frames[a:b + 1], fl.RES_BOX_C, g)
            p["reproduces_meter_W"] = bool(abs(p["all"] - r["meter"][k]["W"]) <= 1e-12)
            p["reproduces_meter_dry"] = bool(abs(p["dry"] - r["meter"][k]["W_dry"]) <= 1e-12)
            ph[k] = p
            log(f"  review C1-{lab} {k}: all {p['all'] / L:+.3f} top {p['top'] / L:+.3f} below {p['below_top'] / L:+.3f} L; dry {p['dry'] / L:+.3f} "
                f"(top {p['dry_top'] / L:+.3f}); above the fringe below the top {p['above_fringe_below_top'] / L:+.3f} L")
        res[lab] = ph
    Kd, K2 = _load_json(OUT, "W4b1g_Kdev"), _load_json(OUT, "W4b1g_K2dev")
    res["K"] = dict(K1={lab: dict(E=r["E_by_phase"], Ew=r.get("Ew_by_phase"), Ed=r.get("Ed_by_phase")) for lab, r in Kd["K1"].items()},
                    K2={lab: dict(E=r["E_by_phase"], Ew=r.get("Ew_by_phase"), Ed=r.get("Ed_by_phase")) for lab, r in K2["K2"].items()})
    return res


def _review_pad(out, log=print):
    """§1 and §4 of the review: the pad references' storm walls by layer and band (archived amp864 / amp86.4, dense amp864),
    and A2's meter on the dense amp864 storm and recession (W and the whole-fill closure)."""
    res = {}
    for key, tag, root, name in (("amp864_archived", "amp864", fl.REF_RUNS, None), ("amp86.4_archived", "amp86.4", fl.REF_RUNS, None),
                                 ("amp864_dense", "amp864", os.path.join(out, "T_dense", "runs"), _dense_name("amp864"))):
        run = fl.ResolvedRun(tag, root, name=name)
        fs = run.frames("storm")
        g = run.geom(fs[0]["press"])
        p = wall_layer_partition(fs, fl.FILL_BOX, g, bands=PAD_BANDS)
        m = fl.phase_meter(fs, fl.FILL_BOX, g)
        p["meter_storm"] = {k: m[k] for k in ("W", "W_wet", "W_dry", "dS", "top", "bottom", "resid", "gross_intake", "validated")}
        if key == "amp864_dense":
            fr = run.frames("rec")
            mr = fl.phase_meter(fr, fl.FILL_BOX, g)
            p["meter_recession"] = {k: mr[k] for k in ("W", "W_wet", "W_dry", "dS", "top", "bottom", "resid", "gross_intake", "validated")}
            p["recession"] = wall_layer_partition(fr, fl.FILL_BOX, g, bands=PAD_BANDS)
            del fr
        del fs
        res[key] = p
        log(f"  review pad {key} storm: all {p['all'] / L:+.3f} top {p['top'] / L:+.3f} below {p['below_top'] / L:+.3f} L; bands "
            f"{ {k: round(v / L, 3) for k, v in p['bands'].items()} }; meter W {p['meter_storm']['W'] / L:+.3f} resid {p['meter_storm']['resid'] / L:+.3f} L")
    A = _load_json(OUT_1F, "W4b1f_A")
    res["archived_A2"] = {tag: dict(W=A["A2"][tag]["storm"]["W"], resid=A["A2"][tag]["storm"]["resid"]) for tag in ("amp864", "amp86.4")}
    return res


def _review_runs(out):
    """§2 and §3 of the review: the seven coupled runs' end / 0.2-d reductions, storm exchange, flags; the barrier fields."""
    res = {}
    for tag in [f"D_{n}" for n, _lv, _s in d_runs()] + [f"C3p_{lv}" for lv in C3P_LEVELS]:
        z = fl._npz(os.path.join(out, tag, "coupled.npz"))
        res[tag] = dict(flags=flag_table(z))
        if tag.startswith("D_"):
            d = _load_json(out, f"W4b1g_{tag}")
            res[tag].update(arrest=d["dQ_gap_m3"], gap_reduction_0p2=d["gap_reduction_0p2"], storm_exchange=d["storm_exchange"],
                            per_chunk_peak=d["hydro"]["per_chunk"])
    res["barriers"] = {tag: barrier_counts(os.path.join(out, tag)) for tag in ("D_full_L4", "C3p_L4")}
    return res


def table_A1_v2(out, Td, pad, levels=("L1", "L2", "L4"), prefix="D_full_", json_prefix="W4b1g_"):
    """The D comparison against the corrected (dense, overlandsum) reference at every horizon, by phase increment and over
    the whole curve; the archived overlandsum and the superseded Manning series beside it; storage components from the
    dense references' fields (W4b1g_D_A1.json is kept as cited)."""
    b, f = Td["runs"]["base"], Td["runs"]["amp864"]
    ab, af = Td["archived"]["base"], Td["archived"]["amp864"]
    res_d = {k: ((b["edges"], b["lanes_cum"][k]), (f["edges"], f["lanes_cum"][k])) for k in ("gap", "all")}
    res_a = {k: ((ab["edges"], ab["lanes_cum"][k]), (af["edges"], af["lanes_cum"][k])) for k in ("gap", "all")}
    res_m = {k: ((ab["edges"], ab["manning_frames"][f"{k}_cum"]), (af["edges"], af["manning_frames"][f"{k}_cum"])) for k in ("gap", "all")}
    rep, rows = {}, []
    for lv in levels:
        z = fl._npz(os.path.join(out, f"{prefix}{lv}", "coupled.npz"))
        zc = fl._npz(os.path.join(out, f"{prefix}{lv}_ctl", "control.npz"))
        rc = fl.RepresentedRun(os.path.join(out, f"{prefix}{lv}"), "coupled.npz")
        rk = fl.RepresentedRun(os.path.join(out, f"{prefix}{lv}_ctl"), "control.npz")
        zones = fl.zone_masks_represented((rc.nz, rc.ny, rc.nx))
        rc.st, rk.st = rc.storages(zones), rk.storages(zones)
        rep[lv] = dict(lanes={k: ((np.asarray(zc[f"lane_{k}"])[0], np.asarray(zc[f"lane_{k}"])[1]), (np.asarray(z[f"lane_{k}"])[0], np.asarray(z[f"lane_{k}"])[1]))
                              for k in ("gap", "all")}, rc=rc, rk=rk)
    at = lambda pair, h: float(_paired_at(np.array([h]), *pair)[0])
    rain_to = lambda h: RATE * min(h, STORM) * 3.0 * 4.8

    def add(name, label, budget, vals, dense=None, archived=None, manning=None, scale=None, unit="m^3", **extra):
        spread, bud, ok = fl.adequacy(vals, budget, scale) if budget else (float(max(vals) - min(vals)), None, None)
        rows.append(dict(quantity=name, label=label, unit=unit, values=dict(zip(levels, map(float, vals))), spread=spread, budget_kind=budget,
                         budget=bud, adequate=ok, resolved_dense=dense, resolved_archived=archived, resolved_manning_superseded=manning,
                         discrepancy_dense=(None if dense is None else float(vals[-1] - dense)), **extra))

    for k, kind in (("gap", "arrest"), ("all", "pp")):
        for h in (0.1, 0.2, 0.3, 0.6, 0.9):
            add(f"dQ_{k} @{h:g}d", "OUTCOME", kind, [at(rep[lv]["lanes"][k], h) for lv in levels], at(res_d[k], h), at(res_a[k], h), at(res_m[k], h),
                scale=rain_to(h) if kind == "pp" else None)
        for ph, (h0, h1) in (("storm", (0.0, STORM)), ("recession", (STORM, T_END))):
            add(f"dQ_{k} increment, {ph}", "OUTCOME", kind, [at(rep[lv]["lanes"][k], h1) - at(rep[lv]["lanes"][k], h0) for lv in levels],
                at(res_d[k], h1) - at(res_d[k], h0), at(res_a[k], h1) - at(res_a[k], h0), at(res_m[k], h1) - at(res_m[k], h0),
                scale=rain_to(h1) if kind == "pp" else None)
        gaps = {lv: curve_gap(rep[lv]["lanes"][k], res_d[k]) for lv in levels}
        add(f"dQ_{k}: largest |represented - dense| on the union of times", "OUTCOME", None, [gaps[lv]["max_abs"] for lv in levels],
            None, None, None, at_time={lv: gaps[lv]["t"] for lv in levels}, signed={lv: gaps[lv]["signed"] for lv in levels})
    # paired storage and its components at rain-off and the end (represented: A3's convention; resolved: the dense fields)
    for kst, h in (("rain_off", STORM), ("end", T_END)):
        comps = {}
        for lv in levels:
            rc, rk = rep[lv]["rc"], rep[lv]["rk"]
            V, pend = fl._network_terms(rc.z)
            i = rc.st[kst]["index"]
            comps[lv] = dict(dS_host=rc.st[kst]["total"] - rc.st["t0"]["total"], dV_network=float(V[i] - V[0]), pending=float(pend[i]),
                             dPond=rc.st[kst]["pond"] - rc.st["t0"]["pond"], ctl_dS_host=rk.st[kst]["total"] - rk.st["t0"]["total"],
                             ctl_dPond=rk.st[kst]["pond"] - rk.st["t0"]["pond"])
        P = [fl.paired_P({q: comps[lv][q] for q in ("dS_host", "dV_network", "pending", "dPond")},
                         dict(dS_host=comps[lv]["ctl_dS_host"], dPond=comps[lv]["ctl_dPond"])) for lv in levels]
        dres = {}
        for which, R in (("dense", Td["runs"]), ("archived", Td["archived"])):
            s = lambda tag, q: R[tag]["storage"][kst][q] - R[tag]["storage"]["t0"][q]
            dres[which] = dict(feature_dS=s("amp864", "S"), feature_dPond=s("amp864", "pond"), control_dS=s("base", "S"), control_dPond=s("base", "pond"))
            dres[which]["P"] = (dres[which]["feature_dS"] + dres[which]["feature_dPond"]) - (dres[which]["control_dS"] + dres[which]["control_dPond"])
        add(f"paired storage P {kst}", "OUTCOME", "pp", P, dres["dense"]["P"], dres["archived"]["P"], None, scale=rain_to(h),
            components=comps, resolved_components=dres)
    # the storm / recession wall exchange (represented + = network -> host; resolved W + = fill -> soil), by layer on the reference
    for ph, mkey, pkey in (("storm", "meter_storm", None), ("recession", "meter_recession", "recession")):
        vals = []
        for lv in levels:
            d = _load_json(out, f"{json_prefix}{prefix}{lv}")                       # W4b-1h: its own JSON names
            vals.append(float(d["storm_exchange"] if ph == "storm" else d["recession_exchange"]))
        part = pad["amp864_dense"] if ph == "storm" else pad["amp864_dense"]["recession"]
        A = _load_json(OUT_1F, "W4b1f_A")
        add(f"wall exchange net, {ph}", "INTERNAL", None, vals, pad["amp864_dense"][mkey]["W"], A["A2"]["amp864"][ph]["W"], None,
            resolved_dense_by_layer=dict(top=part["top"], below_top=part["below_top"], bands=part.get("bands")))
    return dict(rows=rows, levels=list(levels),
                note=("represented = W4b-1g D_full_<lv> + _ctl (lane_gap / lane_all); resolved_dense = W4b1g_Tdense.json's overlandsum lanes and "
                      "storage on the 10x reruns (the target's meter); resolved_archived = the same meter on the archived 40 + 40 frames; "
                      "resolved_manning_superseded = the Manning series W4b1g_D_A1.json used; cumulative series linear inside their "
                      "intervals; discrepancy_dense = L4 - dense. Supersedes nothing: W4b1g_D_A1.json is kept as cited."))


def paired_decomposition(rep, res):
    """The paired storage P (feature - control: host + network + pending + pond) of the represented and the resolved side,
    and P_rep - P_res split over matched control volumes (each term + = the represented side holds more):
    network_vs_fill = the network's content - the resolved fill's rise; footprint_<part> = the represented footprint part's
    feature - control + the resolved control's loam rise in the matching part of the fill (sealed <-> rows of the sump line
    below the top cell; top <-> their top cell; tail <-> the fill rows past the sump line); outside = the represented
    (feature - control) outside the footprint - the resolved one outside the fill; pond. rep: f(sealed, sump_top, tail,
    outside, pond, network), c(sealed, sump_top, tail, outside, pond); res: f(fill, outside, pond), c(fill_sealed, fill_top,
    fill_tail, outside, pond) -- storage changes from t = 0 [m^3]."""
    rf, rc, sf, sc = rep["f"], rep["c"], res["f"], res["c"]
    P_rep = sum(rf[k] for k in ("sealed", "sump_top", "tail", "outside", "pond", "network")) - sum(rc[k] for k in ("sealed", "sump_top", "tail", "outside", "pond"))
    P_res = sum(sf[k] for k in ("fill", "outside", "pond")) - sum(sc[k] for k in ("fill_sealed", "fill_top", "fill_tail", "outside", "pond"))
    return dict(P_rep=P_rep, P_res=P_res, excess=P_rep - P_res, network_vs_fill=rf["network"] - sf["fill"],
                footprint_sealed=(rf["sealed"] - rc["sealed"]) + sc["fill_sealed"], footprint_top=(rf["sump_top"] - rc["sump_top"]) + sc["fill_top"],
                footprint_tail=(rf["tail"] - rc["tail"]) + sc["fill_tail"],
                outside=(rf["outside"] - rc["outside"]) - (sf["outside"] - sc["outside"]), pond=(rf["pond"] - rc["pond"]) - (sf["pond"] - sc["pond"]))


def _rep_parts(shape, col=fl.SUMP_COL, rows=fl.SUMP_ROWS, fill_rows=21):
    """The represented pad's footprint parts: the sealed cells (the sump line below the top cell), the sump line's top
    cells, the tail (the sump column's rows past the sump line inside the fill's 4.2 m), the rest."""
    nz = shape[0]
    m = {k: np.zeros(shape, bool) for k in ("sealed", "sump_top", "tail")}
    rows = list(rows)
    m["sealed"][:nz - 1, rows, col] = True
    m["sump_top"][nz - 1, rows, col] = True
    m["tail"][:, rows[-1] + 1:fill_rows, col] = True
    m["outside"] = ~(m["sealed"] | m["sump_top"] | m["tail"])
    return m


def _res_parts(shape, box=fl.FILL_BOX, line_rows=len(fl.SUMP_ROWS)):
    """The resolved fill (FILL_BOX: rows 0-20, columns 22-25, every layer -- the fill cells by permeability) split as the
    represented footprint: rows of the sump line below the top cell, their top cells, the rows past the line; the rest."""
    r0, r1, c0, c1 = box
    nz = shape[0]
    fill = fl.box_mask(shape, box)
    m = {k: np.zeros(shape, bool) for k in ("fill_sealed", "fill_top", "fill_tail")}
    m["fill_sealed"][:nz - 1, r0:r0 + line_rows, c0:c1 + 1] = True
    m["fill_top"][nz - 1, r0:r0 + line_rows, c0:c1 + 1] = True
    m["fill_tail"][:, r0 + line_rows:r1 + 1, c0:c1 + 1] = True
    return dict(fill=fill, outside=~fill, **m)


def stage_review_storage(out, levels=("L1", "L2", "L4"), log=print):
    """Record §11.6: the paired storage at rain-off and the end over matched control volumes (D's full set against the dense
    reference; the base run beside it) -> W4b1g_review_storage.json (written once)."""
    if _load_json(out, "W4b1g_review_storage") is not None:
        raise SystemExit("W4b1g_review_storage.json exists (immutable)")
    dense = os.path.join(out, "T_dense", "runs")
    res_side = {}
    for tag in ("amp864", "base"):
        run = fl.ResolvedRun(tag, dense, name=_dense_name(tag))
        K = run._field("storm", "perm_x")
        parts = _res_parts((run.nz, run.ny, run.nx))
        if tag == "amp864" and not np.array_equal(K > K.min(), parts["fill"]):
            raise ValueError("FILL_BOX is not the fill (by permeability)")
        st = lambda f, m: fl.storage(f["press"], f["satur"], run.por, run.ss, run.vol, m)
        f0 = run.frame("storm", 0, False)
        res_side[tag] = {}
        for k, (ph, i) in (("rain_off", ("storm", run.nframes["storm"] - 1)), ("end", ("rec", run.nframes["rec"] - 1))):
            f = run.frame(ph, i, False)
            res_side[tag][k] = {q: st(f, m) - st(f0, m) for q, m in parts.items()}
            res_side[tag][k]["pond"] = fl.pond_volume(f["press"], run.dx, run.dy) - fl.pond_volume(f0["press"], run.dx, run.dy)
            res_side[tag][k]["t"] = f["t"]
            res_side[tag][k]["min_satur_outside"] = float(f["satur"][parts["outside"]].min())
    out_d = dict(prereg=PREREG, review="validation/sanity/W4b-1g_critical_review__2026-10-04.md", resolved=res_side, runs={})
    for name in [f"full_{lv}" for lv in levels] + ["base_L4"]:
        rc = fl.RepresentedRun(os.path.join(out, f"D_{name}"), "coupled.npz")
        rk = fl.RepresentedRun(os.path.join(out, f"D_{name}_ctl"), "control.npz")
        parts = _rep_parts((rc.nz, rc.ny, rc.nx))
        V, pend = fl._network_terms(rc.z)
        sides = {}
        for lab, rr in (("f", rc), ("c", rk)):
            p0, s0 = rr.state(0)
            sides[lab] = {}
            for k in ("rain_off", "end"):
                i = rr.index_rain_off() if k == "rain_off" else rr.times.size - 1
                p, s = rr.state(i)
                d = {q: fl.storage(p, s, rr.por, rr.ss, rr.vol, m) - fl.storage(p0, s0, rr.por, rr.ss, rr.vol, m) for q, m in parts.items()}
                d["pond"] = fl.pond_volume(p, rr.dx, rr.dy) - fl.pond_volume(p0, rr.dx, rr.dy)
                d["t"] = float(rr.times[i])
                d["min_satur_outside"] = float(s[parts["outside"]].min())
                if lab == "f":
                    d["network"] = float(V[i] - V[0] + pend[i])
                sides[lab][k] = d
        dec = {}
        for k in ("rain_off", "end"):
            rf = {q: sides["f"][k][q] for q in ("sealed", "sump_top", "tail", "outside", "pond", "network")}
            rcc = {q: sides["c"][k][q] for q in ("sealed", "sump_top", "tail", "outside", "pond")}
            sf = dict(fill=res_side["amp864"][k]["fill"], outside=res_side["amp864"][k]["outside"], pond=res_side["amp864"][k]["pond"])
            sc = {q: res_side["base"][k][q] for q in ("fill_sealed", "fill_top", "fill_tail", "outside", "pond")}
            dec[k] = paired_decomposition(dict(f=rf, c=rcc), dict(f=sf, c=sc))
            log(f"  storage {name} {k}: P_rep {dec[k]['P_rep'] / L:.3f} P_res {dec[k]['P_res'] / L:.3f} excess {dec[k]['excess'] / L:+.3f} L = "
                + ", ".join(f"{q} {dec[k][q] / L:+.3f}" for q in ("network_vs_fill", "footprint_sealed", "footprint_top", "footprint_tail", "outside", "pond")))
        out_d["runs"][name] = dict(sides=sides, decomposition=dec)
    out_d["units"] = "m^3 (storage change from t = 0); + = the represented side holds more"
    _save_json(out, "W4b1g_review_storage", out_d)
    return out_d


def stage_review(out, log=print):
    """The Codex review's diagnostics (record §11) -> W4b1g_review.json and W4b1g_D_A1_v2.json (each written once)."""
    if _load_json(out, "W4b1g_review") is not None:
        raise SystemExit("W4b1g_review.json exists (immutable)")
    t0 = time.perf_counter()
    Td = _load_json(out, "W4b1g_Tdense")
    contact = _review_contact(log=log)
    pad = _review_pad(out, log=log)
    runs = _review_runs(out)
    target = dict(closures_dense={k: r["closure_end"] for k, r in Td["runs"].items()},
                  closures_archived={k: r["closure_end"] for k, r in Td["archived"].items()}, paired_dense=Td["gate"]["paired"],
                  arrest_dense=Td["arrest_ref"], arrest_archived=Td["archived_arrest"]["overlandsum"],
                  arrest_change=Td["arrest_ref"] - Td["archived_arrest"]["overlandsum"])
    res = dict(prereg=PREREG, review="validation/sanity/W4b-1g_critical_review__2026-10-04.md", contact=contact, pad=pad, runs=runs,
               target=target, units="m^3; W + = fill -> soil; represented exchange + = network -> host")
    res["wall_s"] = time.perf_counter() - t0
    _save_json(out, "W4b1g_review", res)
    if _load_json(out, "W4b1g_D_A1_v2") is None:
        _save_json(out, "W4b1g_D_A1_v2", table_A1_v2(out, Td, pad))
    log(f"  review: {res['wall_s']:.0f} s")
    return res


STAGES = {"T": stage_T, "A1p": stage_A1p, "Tdense": stage_Tdense, "K0": stage_K0, "Kdev": stage_Kdev, "K2dev": stage_K2dev, "Khold": stage_Khold, "C3p": stage_C3p, "D": stage_D, "W4b1g_summary": evaluate, "review": stage_review, "review_storage": stage_review_storage}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stage", required=True)
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--levels", default=None, help="C3p: a comma list of levels")
    ap.add_argument("--only", default=None, help="D: a comma list of run names (d_runs())")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    for s in a.stage.split(","):
        print(f"[W4b-1g {s}]", flush=True)
        if s == "C3p" and a.levels:
            stage_C3p(a.out, levels=tuple(a.levels.split(",")))
        elif s == "D" and a.only:
            stage_D(a.out, only=a.only)
        else:
            STAGES[s](a.out)


if __name__ == "__main__":
    main()
