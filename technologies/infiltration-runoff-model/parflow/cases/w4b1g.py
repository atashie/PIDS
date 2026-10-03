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
def _pad_run_meter(tag, root=fl.REF_RUNS, series_dir=fl.REF_SERIES):
    """One pad reference: its overlandsum lanes, its storage at t0 / rain-off / end, its closure."""
    run = fl.ResolvedRun(tag, root)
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
    return out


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


STAGES = {"T": stage_T, "A1p": stage_A1p}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stage", required=True)
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    for s in a.stage.split(","):
        print(f"[W4b-1g {s}]", flush=True)
        STAGES[s](a.out)


if __name__ == "__main__":
    main()
