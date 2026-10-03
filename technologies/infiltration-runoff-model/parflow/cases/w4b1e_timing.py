#!/usr/bin/env python3
"""W4b-1e (docs/plans/2026-10-02-W4b-1e-capture-timing-prereg.md, amended §8 before the build): the capture-timing
experiment, stage A -- the isolated handoff test on prescribed histories.

    A0   the loam V2b re-runs at L1 / L2 / L4 with the iterate archive (ParFlow; the registered path, coupled only)
         -> A0-a (the identity against ~/parflow-runs/w4b1d/V2b_<level>), A0-b (the archive's capture identity)
    A1   the fixed-history ablations (M21 `Coupler(prescribed=)`, no ParFlow): H<h>_S<s>_<handoff> for h in {L1, L4},
         s in {L1, L2, L4}, handoff in {lag, same}; HL4_SL1_lag_mid (the midpoint-psi sensitivity); the crossed histories
         CL1_PL4_SL4_lag, CL4_PL1_SL4_lag (§8-1); the conditional companions of §8-5 (<tag>_it16 for a flagged storm set;
         <tag>_mid for the six decision runs when delta_mid > eps)
         -> A1-a (construction; the floor eps), A1-b (the books), A1-c (the decision reading), the attribution
    W4b1e_summary   the readings + the gates -> W4b1e_gates.json
    partition       the storm partition of A0's coupled runs (the Codex review of stage A, finding 2) -> W4b1e_partition.json

Every run directory is fresh (an existing one is moved aside, never overwritten). The histories are read from A0's
archives (the W4b-1d archives lack the per-segment capture and the per-layer far pressures, prereg §0).

    PARFLOW_DIR=~/parflow/install .venv/bin/python parflow/cases/w4b1e_timing.py --gates A0 --levels L1 --out ~/parflow-runs/w4b1e
    .venv/bin/python parflow/cases/w4b1e_timing.py --gates A1 --tags HL1_SL1_lag,HL4_SL4_lag --out ~/parflow-runs/w4b1e
    .venv/bin/python parflow/cases/w4b1e_timing.py --gates W4b1e_summary --out ~/parflow-runs/w4b1e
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
import w4b_ladder as w                                            # noqa: E402
import w4b1dd_diag as dd                                          # noqa: E402  (_fresh_dir: a run directory is never overwritten)
from pids_network.sidecar import parflow_host as ph               # noqa: E402

PREREG = "docs/plans/2026-10-02-W4b-1e-capture-timing-prereg.md"
OUT_1D = os.path.expanduser("~/parflow-runs/w4b1d")               # the W4b-1d archives: A0-a's reference
RUNG = "V2b"
LEVELS = {"L1": 1.0, "L2": 0.5, "L4": 0.25}                       # the refine of each level (W4b-1d RUNS_1D)
STORM_EDGE = w.STORM + 1e-9                                       # §8-4: the rain-off boundary t_end <= 0.6 + 1e-9
DRIFT_C = dict(d1=13.144, d2=8.373, span=21.517)                  # §0 / §3: the coupled storm drift [L] (the C1'' table)
A1A_REL = 0.02                                                    # A1-a: E_s within 2 % of the coupled run's
TOL_OVERLAP = 1e-12                                               # §8-4: the overlap path's conservation per segment [m^3]
TOL_BOOKS = 1e-9                                                  # A1-b: the books [m^3]
TOL_A0B = 1e-12                                                   # A0-b [m^3]
L = 1e-3                                                          # 1 L = 1e-3 m^3

# ---- A0-a's identity contract (§8-4; §7 deviation 1 for the host-side keys added after the W4b-1d L1 / L2 runs) ----
COUPLER_KEYS = ("rain", "dS_host", "dS_pond", "dS_network", "V_end", "V0", "runoff_out", "subsurf_out", "Q_outlet", "pending",
                "exchange", "spill", "return", "over_pond_on_trip", "rejected", "trips_accepted", "t_end", "exchange_proposed",
                "exchange_accepted", "exchange_gap", "exchange_gap_after", "exchange_wet", "exchange_dry", "far_field",
                "feedback_flagged", "feedback_halvings", "feedback_host_restores", "feedback_iters_total", "resid")
COUPLER_REQUIRED_NEW = dict(pending0=0.0, runoff0=0.0, subsurf0=0.0, ledger_version=2)
ARRAY_KEYS = ("times", "pond_sump", "network_full", "runoff_rate", "outlet_rate", "outlet_vol", "exchange_rate", "exchange_wet",
              "exchange_dry", "far_rate", "exchange_gap", "network_inflow", "spill", "V_seg", "return_seg", "seg_closure", "seg_dS_sub",
              "seg_dry", "seg_far", "seg_head", "seg_psi_far", "seg_psi_far_dry", "seg_s_sum", "seg_u_sum", "seg_wet", "seg_wet_frac",
              "picard_iters", "picard_change", "picard_shift", "fb_iters", "fb_resid", "fb_flag", "fb_halvings", "fb_omega", "fb_shift",
              "fb_host_restores", "lane_gap", "lane_all", "press", "satur", "pond")
JSON_KEYS = ("rows", "attempts", "rejected_rows", "rejected_reasons", "feedback_log", "dump_near_misses")
ROW_REQUIRED_NEW = ("name", "native", "tol_used")                 # the host's row keys since W4b-1d (M17 / M19): present, not compared
HOST_ADDED = dict(dump_retries=0)                                 # §7 deviation 1: absent on W4b-1d L1 / L2 -> required, = no near-miss
JSON_ADDED = dict(dump_near_misses=[])                            # §7 deviation 1: likewise


# ---- pure readers and rules (tested without ParFlow) -----------------------------------------------------------------
def _same(a, b):
    """Exact structural equality, NaN equal to NaN (a bit-identical re-run reproduces its NaNs)."""
    if isinstance(a, float) and isinstance(b, float):
        return a == b or (np.isnan(a) and np.isnan(b))
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        return len(a) == len(b) and all(_same(x, y) for x, y in zip(a, b))
    if isinstance(a, dict) and isinstance(b, dict):
        return sorted(a) == sorted(b) and all(_same(a[k], b[k]) for k in a)
    return type(a) == type(b) and a == b


def _json(z, k):
    return json.loads(str(z[k]))


def _rows_match(ref_rows, new_rows, label, bad, reported):
    """The rows compared on the reference's keys (exact); the keys added since W4b-1d required present on the re-run."""
    if len(ref_rows) != len(new_rows):
        bad.append(dict(field=label, why="length", ref=len(ref_rows), new=len(new_rows)))
        return
    for i, (a, b) in enumerate(zip(ref_rows, new_rows)):
        if label == "rejected_rows":
            if a[0] != b[0]:
                bad.append(dict(field=label, row=i, why="chunk", ref=a[0], new=b[0]))
            a, b = a[1], b[1]
        for k in a:
            if k not in b:
                bad.append(dict(field=label, row=i, key=k, why="missing on the re-run"))
            elif not _same(a[k], b[k]):
                bad.append(dict(field=label, row=i, key=k, why="value", ref=a[k], new=b[k]))
        for k in ROW_REQUIRED_NEW:
            if k not in b:
                bad.append(dict(field=label, row=i, key=k, why="required on the re-run"))
        extra = sorted(set(b) - set(a) - set(ROW_REQUIRED_NEW))
        if extra:
            reported.setdefault(f"{label}_extra_keys", sorted(set(reported.get(f"{label}_extra_keys", [])) | set(extra)))


def identity_A0a(ref, new):
    """A0-a (§3, §8-4, §7 deviation 1): the re-run against the W4b-1d archive -- exact equality on the explicit field
    contract; a missing expected field = FAIL (never a silent intersection). `ref` / `new`: the coupled.npz mappings."""
    bad, reported = [], {}
    Lr, Ln = _json(ref, "coupler_ledger"), _json(new, "coupler_ledger")
    for k in COUPLER_KEYS:
        if k not in Lr or k not in Ln:
            bad.append(dict(field="coupler_ledger", key=k, why="missing", ref=k in Lr, new=k in Ln))
        elif not _same(Lr[k], Ln[k]):
            bad.append(dict(field="coupler_ledger", key=k, why="value", ref=Lr[k], new=Ln[k], diff=float(Ln[k]) - float(Lr[k])))
    for k, v in COUPLER_REQUIRED_NEW.items():
        if k not in Ln or not _same(Ln[k], v):
            bad.append(dict(field="coupler_ledger", key=k, why="required on the re-run", new=Ln.get(k), want=v))
    reported["coupler_ledger_other_keys"] = dict(ref=sorted(set(Lr) - set(COUPLER_KEYS)), new=sorted(set(Ln) - set(COUPLER_KEYS) - set(COUPLER_REQUIRED_NEW)))
    Hr, Hn = _json(ref, "ledger"), _json(new, "ledger")
    for k in Hr:
        if k == "wall_s":
            continue
        if k not in Hn:
            bad.append(dict(field="ledger", key=k, why="missing on the re-run"))
        elif not _same(Hr[k], Hn[k]):
            bad.append(dict(field="ledger", key=k, why="value", ref=Hr[k], new=Hn[k]))
    for k in Hn:
        if k in Hr or k == "wall_s":
            continue
        if k in HOST_ADDED and _same(Hn[k], HOST_ADDED[k]):
            reported.setdefault("host_added_keys", {})[k] = Hn[k]
        else:
            bad.append(dict(field="ledger", key=k, why="not in the reference and not a registered addition at its no-event value", new=Hn[k]))
    reported["wall_s"] = dict(ref=Hr.get("wall_s"), new=Hn.get("wall_s"))
    arrays = {}
    for k in ARRAY_KEYS:
        if k not in ref.files or k not in new.files:
            bad.append(dict(field=k, why="missing", ref=k in ref.files, new=k in new.files))
            continue
        a, b = np.asarray(ref[k]), np.asarray(new[k])
        eq = a.shape == b.shape and a.dtype == b.dtype and bool(np.array_equal(a, b, equal_nan=a.dtype.kind == "f"))
        diff = float(np.nanmax(np.abs(a.astype(float) - b.astype(float)))) if (a.shape == b.shape and a.size) else (0.0 if a.shape == b.shape else float("inf"))
        arrays[k] = dict(equal=eq, max_abs_diff=diff)
        if not eq:
            bad.append(dict(field=k, why="array", shape_ref=list(a.shape), shape_new=list(b.shape), max_abs_diff=diff))
    for k in JSON_KEYS:
        if k not in new.files:
            bad.append(dict(field=k, why="missing on the re-run"))
            continue
        vn = _json(new, k)
        if k not in ref.files:
            if k in JSON_ADDED and _same(vn, JSON_ADDED[k]):
                reported.setdefault("json_added_keys", {})[k] = vn
            else:
                bad.append(dict(field=k, why="not in the reference and not at its no-event value", new=vn if not isinstance(vn, list) else vn[:5]))
            continue
        vr = _json(ref, k)
        if k in ("rows", "rejected_rows"):
            _rows_match(vr, vn, k, bad, reported)
        elif not _same(vr, vn):
            bad.append(dict(field=k, why="value"))
    reported["new_npz_keys"] = sorted(set(new.files) - set(ref.files))
    return dict(pass_=not bad, n_bad=len(bad), bad=bad[:50], arrays=arrays, reported=reported)


def _seg(d, sid):
    """A per-segment dict entry: the archive's JSON keys are strings, an in-memory record's are the sids."""
    return d[str(sid)] if str(sid) in d else d[sid]


def retained(records):
    """The booked iterate of every chunk, in chunk order (one per chunk; schema of the M17 archive)."""
    recs = sorted((r for r in records if r["retained"]), key=lambda r: r["k"])
    if [r["k"] for r in recs] != list(range(len(recs))):
        raise ValueError("the retained records are not one per chunk")
    return recs


def identity_A0b(recs, ledger, sids, tol=TOL_A0B):
    """A0-b (§3, §8-4): per retained record k and segment, capture_diag_m3[k] = pending_delivered_m3[k + 1]; the last
    chunk's capture = the ledger's pending. Also reported: where the next record's delivered RATE is not the capture over
    its dt to the bit (the self-history path delivers the records' own rates)."""
    worst, n_bad, n_rate = 0.0, 0, 0
    for k in range(len(recs) - 1):
        cap, nxt = recs[k]["capture_diag_m3"], recs[k + 1]
        for j, sid in enumerate(sids):
            d = abs(float(_seg(cap, sid)) - float(nxt["pending_delivered_m3"][j]))
            worst = max(worst, d)
            n_bad += int(not (d <= tol))
            n_rate += int(float(nxt["inflow"][j]) != float(_seg(cap, sid)) / float(nxt["dt"]))
    last = float(sum(float(_seg(recs[-1]["capture_diag_m3"], s)) for s in sids))
    d_last = abs(last - float(ledger["pending"]))
    ok = n_bad == 0 and d_last <= tol and np.isfinite(worst)
    return dict(pass_=bool(ok), max_abs_m3=worst, n_bad=n_bad, last_capture_m3=last, ledger_pending_m3=float(ledger["pending"]),
                last_abs_m3=d_last, rate_not_bitwise=n_rate, chunks=len(recs))


class History:
    """An archived coupled run as a prescribed history (§2.1, §8-4): per retained record k the span [times[k], times[k+1]],
    the capture per segment C_k (`capture_diag_m3`), the far band pressures Psi_k (`Psi_in`, what the sub-models saw), the
    delivered rate (`inflow`); the schedule = the host rows' archived dt, validated against the clock."""
    def __init__(self, wd):
        z = np.load(os.path.join(wd, "coupled.npz"), allow_pickle=True)
        it = json.load(open(os.path.join(wd, "iterates.json")))
        self.wd, self.sids, self.band = wd, [int(s) for s in it["sids"]], it["band"]
        recs = retained(it["records"])
        self.times = np.asarray(z["times"], float)
        if len(recs) != len(self.times) - 1:
            raise ValueError("records vs times")
        self.dt = np.array([float(r["dt"]) for r in _json(z, "rows")])
        self.rec_dt = np.array([float(r["dt"]) for r in recs])
        self.C = np.array([[float(r["capture_diag_m3"][str(s)]) for s in self.sids] for r in recs])
        self.inflow = np.array([[float(x) for x in r["inflow"]] for r in recs])
        self.psi = {s: np.array([[float(x) for x in r["Psi_in"][str(s)]] for r in recs]) for s in self.sids}
        self.psi_first = {s: np.array(r0, float) for s, r0 in ((int(k), v) for k, v in
                          next(r for r in it["records"] if r["k"] == 0 and r["attempt"] == 0 and r["it"] == 0)["Psi_in"].items())}
        self.ledger = _json(z, "coupler_ledger")
        self.t_end = float(self.times[-1])
        self.recs = recs

    def schedule_check(self):
        """§8-4: the archived dt tiles the run (sum within 1e-9 d of t_end, every cumulative sum within 1e-9 d of times);
        the rows' dt = the records' dt; diff(times) vs dt reported."""
        cs = np.concatenate([[0.0], np.cumsum(self.dt)])
        dtt = np.diff(self.times)
        return dict(pass_=bool(len(self.dt) == len(self.times) - 1 and abs(cs[-1] - self.t_end) <= 1e-9 and np.all(np.abs(cs - self.times) <= 1e-9)
                               and np.array_equal(self.dt, self.rec_dt)),
                    chunks=int(len(self.dt)), sum_minus_t_end=float(cs[-1] - self.t_end), cum_max_abs=float(np.abs(cs - self.times).max()),
                    rows_equal_records=bool(np.array_equal(self.dt, self.rec_dt)),
                    diff_times_unequal=int((dtt != self.dt).sum()), diff_times_max_abs=float(np.abs(dtt - self.dt).max()))


def overlap(src_edges, tgt_edges):
    """W[j, k] = the length of target span j inside source span k [d] (the spans [e_i, e_i+1])."""
    s0, s1 = np.asarray(src_edges[:-1], float), np.asarray(src_edges[1:], float)
    t0, t1 = np.asarray(tgt_edges[:-1], float), np.asarray(tgt_edges[1:], float)
    return np.clip(np.minimum(t1[:, None], s1[None, :]) - np.maximum(t0[:, None], s0[None, :]), 0.0, None)


def represent_capture(C, src_edges, tgt_edges):
    """§2.1: the capture as a piecewise-constant RATE C_k / len_k on source span k, integrated exactly over each target
    span (water-conserving on any tiling of the run). (target chunks, n) [m^3]."""
    W = overlap(src_edges, tgt_edges)
    return (W / np.diff(np.asarray(src_edges, float))[None, :]) @ np.asarray(C, float)


def represent_psi(psi, src_edges, tgt_edges, rep="mean"):
    """§2.1: Psi piecewise constant on the source spans; the target chunk's value = its dt-weighted mean over the span
    ('mean', registered) or the value at its midpoint ('mid', the sensitivity). {sid: (target chunks, layers)}."""
    tgt = np.asarray(tgt_edges, float)
    if rep == "mean":
        W = overlap(src_edges, tgt_edges)
        Wn = W / W.sum(axis=1, keepdims=True)
        return {s: Wn @ np.asarray(v, float) for s, v in psi.items()}
    if rep == "mid":
        mid = 0.5 * (tgt[:-1] + tgt[1:])
        idx = np.clip(np.searchsorted(np.asarray(src_edges, float), mid, side="right") - 1, 0, len(src_edges) - 2)
        return {s: np.asarray(v, float)[idx] for s, v in psi.items()}
    raise ValueError("rep must be mean|mid")


def representation_checks(C_src, C_tgt, psi_src, psi_tgt, psi_edges, tgt_edges):
    """§8-4's registered tolerance for the overlap path: |sum C_tgt - sum C_src| <= 1e-12 m^3 per segment, every C_tgt >= 0,
    every target Psi within the min / max of the source values it covers (per layer; `psi_edges` = the PRESSURE history's
    clock, which differs from the capture history's in the crossed cases)."""
    cons = np.abs(np.asarray(C_tgt).sum(axis=0) - np.asarray(C_src).sum(axis=0))
    W = overlap(psi_edges, tgt_edges)
    out_of = 0
    for s, v in psi_tgt.items():
        src = np.asarray(psi_src[s], float)
        for j in range(v.shape[0]):
            cov = W[j] > 0
            if not cov.any():
                out_of += 1
                continue
            lo, hi = src[cov].min(axis=0), src[cov].max(axis=0)
            out_of += int(np.any(v[j] < lo - 1e-12) or np.any(v[j] > hi + 1e-12))
    return dict(pass_=bool(np.all(cons <= TOL_OVERLAP) and np.all(np.asarray(C_tgt) >= 0.0) and out_of == 0),
                conservation_max_m3=float(cons.max()) if cons.size else 0.0, negative=int((np.asarray(C_tgt) < 0).sum()), psi_out_of_range=int(out_of))


def ablation_specs():
    """The registered run set A1 (§2.2, §8-1): C = the capture history, P = the pressure history, S = the schedule."""
    sp = {}
    for h in ("L1", "L4"):
        for s in ("L1", "L2", "L4"):
            for ho in ("lag", "same"):
                sp[f"H{h}_S{s}_{ho}"] = dict(C=h, P=h, S=s, handoff=ho, psi_rep="mean", max_iter=8)
    sp["HL4_SL1_lag_mid"] = dict(C="L4", P="L4", S="L1", handoff="lag", psi_rep="mid", max_iter=8)
    sp["CL1_PL4_SL4_lag"] = dict(C="L1", P="L4", S="L4", handoff="lag", psi_rep="mean", max_iter=8)
    sp["CL4_PL1_SL4_lag"] = dict(C="L4", P="L1", S="L4", handoff="lag", psi_rep="mean", max_iter=8)
    return sp


DECISION_TAGS = tuple(f"HL4_S{s}_{ho}" for s in ("L1", "L2", "L4") for ho in ("lag", "same"))


def spec_of(tag):
    """A registered tag or a §8-5 companion: <tag>_it16 (max_iter 16) | <decision tag>_mid (the midpoint psi)."""
    sp = ablation_specs()
    if tag in sp:
        return dict(sp[tag])
    if tag.endswith("_it16"):
        return dict(spec_of(tag[:-5]), max_iter=16)                 # any ablation's companion, the midpoint runs' included
    if tag.endswith("_mid") and tag[:-4] in DECISION_TAGS:
        return dict(sp[tag[:-4]], psi_rep="mid")
    raise KeyError(tag)


def prescribed_for(spec, hists):
    """The prescribed history on the target schedule (§2.1, §8-4): the SELF path (the part's history = the schedule's
    level) takes the records' own values -- the capture, Psi and, under lag, the delivered rates -- with no arithmetic;
    the overlap path represents the part on the target's clock."""
    S, hc, hp = hists[spec["S"]], hists[spec["C"]], hists[spec["P"]]
    info = dict(C_path="self" if spec["C"] == spec["S"] else "overlap", P_path="self" if spec["P"] == spec["S"] else "overlap")
    if info["C_path"] == "self":
        C = hc.C.copy()
        inflow = hc.inflow.copy() if spec["handoff"] == "lag" else None
    else:
        C = represent_capture(hc.C, hc.times, S.times)
        inflow = None
    if info["P_path"] == "self":
        psi = {s: v.copy() for s, v in hp.psi.items()}
    else:
        psi = represent_psi(hp.psi, hp.times, S.times, spec["psi_rep"])
    info["checks"] = representation_checks(hc.C, C, hp.psi, psi, hp.times, S.times) if "overlap" in (info["C_path"], info["P_path"]) else \
        dict(pass_=True, conservation_max_m3=float(np.abs(C.sum(axis=0) - hc.C.sum(axis=0)).max()), negative=int((C < 0).sum()), psi_out_of_range=0)
    info["C_source_total_m3"] = float(hc.C.sum())
    info["C_target_total_m3"] = float(C.sum())
    return dict(capture=C, psi=psi, handoff=spec["handoff"], inflow=inflow, pending0=np.zeros(C.shape[1])), info


def books(z, ledger):
    """The readings of §2.3 and the phase books of §8-3 from a run's series (a coupled run's coupled.npz or an M21 run's):
    the chunk's capture = the M21 series `capture`, or for a coupled run the next chunk's delivery and the ledger's pending
    for the last (§8-3). Storm = the chunks ending at or before 0.6 + 1e-9 d (§8-4). Volumes in m^3."""
    times = np.asarray(z["times"], float)
    dts = np.diff(times)
    m_s = times[1:] <= STORM_EDGE
    i_rf = int(np.flatnonzero(times <= STORM_EDGE)[-1])
    deliv = np.asarray(z["network_inflow"], float)[1:]
    if "capture" in getattr(z, "files", z):
        cap = np.asarray(z["capture"], float)[1:]
        lagged = ledger.get("handoff", "lag") == "lag"
    else:
        cap = np.append(deliv[1:], float(ledger["pending"]))
        lagged = True
    pend_after = cap.copy() if lagged else np.zeros_like(cap)
    P0 = float(ledger.get("pending0", 0.0))
    Vt = np.asarray(z["V_seg"], float).sum(axis=1)
    ew = np.asarray(z["exchange_wet"], float)[1:] * dts
    ed = np.asarray(z["exchange_dry"], float)[1:] * dts
    ex = np.asarray(z["exchange_rate"], float)[1:] * dts
    ret_seg = np.asarray(z["return_seg"], float)[1:] * dts[:, None]
    outv = np.asarray(z["outlet_vol"], float)[1:]
    flags = np.asarray(z["fb_flag"], bool)[1:]
    iters = np.asarray(z["fb_iters"], float)[1:]
    out = {}
    for ph_name, m, v0, v1, p_start in (("storm", m_s, Vt[0], Vt[i_rf], P0), ("recession", ~m_s, Vt[i_rf], Vt[-1], float(pend_after[i_rf - 1]) if i_rf > 0 else P0)):
        idx = np.flatnonzero(m)
        p_end = float(pend_after[idx[-1]]) if idx.size else p_start
        b = dict(chunks=int(m.sum()), captured=float(cap[m].sum()), delivered=float(deliv[m].sum()), pending_start=p_start, pending_end=p_end,
                 dS=float(v1 - v0), exchange_wet=float(ew[m].sum()), exchange_dry=float(ed[m].sum()), exchange=float(ex[m].sum()),
                 return_=float(ret_seg[m].sum()), outlet=float(outv[m].sum()), spill=float(np.asarray(z["spill"], float)[1:][m].sum()),
                 flagged=int(flags[m].sum()), iters_mean=float(iters[m].mean()) if m.any() else 0.0)
        b["identity"] = b["delivered"] - (b["captured"] + b["pending_start"] - b["pending_end"])
        b["balance_resid"] = b["delivered"] - b["dS"] - b["outlet"] - b["return_"] - b["exchange"]
        b["return_by_segment"] = [float(x) for x in ret_seg[m].sum(axis=0)]
        out[ph_name] = b
    i6 = int(np.argmin(np.abs(times - w.STORM)))
    st = out["storm"]
    out.update(E_s=st["exchange_wet"], E_rec=out["recession"]["exchange_wet"], V_storm_end=float(Vt[i6]), V_end=float(Vt[-1]),
               drawdown_rec=float(Vt[i_rf] - Vt[-1]), delivered_total=float(deliv.sum()), pending_tail=float(ledger["pending"]),
               throughput=st["exchange_wet"] / st["delivered"] if st["delivered"] > 0 else float("nan"),
               flagged=int(flags.sum()), flagged_storm=st["flagged"], iters_mean=float(iters.mean()), chunks=int(len(dts)),
               return_segments=[int(k) for k in np.flatnonzero(np.asarray(st["return_by_segment"]) > 1e-9)], i_rain_off=i_rf)
    return out


def storm_partition(z, ledger):
    """The storm partition of a coupled run (the Codex review of stage A, 2026-10-03, finding 2; prereg §7 deviation 5 --
    a reading added after the landing, no gate): the gross capture, the network overflow returned to the host, captured
    minus returned, the network inventory and pending at rain-off, the net wall exchange, the spill; the storm balance
    captured - returned = dS_network + exchange + (pending_end - pending_start) + outlet + residual; the whole-run ledger
    terms. INTERNAL diagnostics: captured - returned includes pending and inventory and is not recharge or a runoff
    reduction (no matched control here). Volumes in m^3."""
    b = books(z, ledger)
    st = b["storm"]
    Vt = np.asarray(z["V_seg"], float).sum(axis=1)
    cmr = st["captured"] - st["return_"]
    resid = cmr - (st["dS"] + st["exchange"] + st["pending_end"] - st["pending_start"] + st["outlet"])
    times = np.asarray(z["times"], float)
    runoff = float((np.asarray(z["runoff_rate"], float)[1:] * np.diff(times)).sum())
    storm = dict(captured=st["captured"], returned=st["return_"], captured_minus_returned=cmr, V_rain_off=float(Vt[b["i_rain_off"]]),
                 exchange_net=st["exchange"], exchange_wet=st["exchange_wet"], exchange_dry=st["exchange_dry"], pending_rain_off=st["pending_end"],
                 pending_start=st["pending_start"], outlet=st["outlet"], spill=st["spill"], captured_plus_spill=st["captured"] + st["spill"],
                 balance_resid=resid)
    whole = {k: ledger.get(k) for k in ("rain", "dS_host", "dS_pond", "dS_network", "runoff_out", "subsurf_out", "Q_outlet", "pending",
                                        "exchange", "spill", "return", "resid")}
    whole["runoff_series"] = runoff
    return dict(storm=storm, whole_run=whole)


def partition_reading(out, levels=tuple(LEVELS), name="W4b1e_partition"):
    """The storm partition of A0's coupled runs and its increments between levels -> <out>/<name>.json (a new file; an
    existing one is never overwritten)."""
    path = os.path.join(out, f"{name}.json")
    if os.path.exists(path):
        raise SystemExit(f"{path} exists; archives are not overwritten")
    rows = {}
    for lv in levels:
        z = _npz(os.path.join(out, f"{RUNG}_{lv}", "coupled.npz"))
        rows[lv] = storm_partition(z, _json(z, "coupler_ledger"))
    inc = {}
    pairs = [(a, b_) for i, a in enumerate(levels) for b_ in levels[i + 1:]]
    for a, b_ in pairs:
        sa, sb = rows[a]["storm"], rows[b_]["storm"]
        d = {k: sb[k] - sa[k] for k in sa}
        d["returned_share_of_capture_increment"] = d["returned"] / d["captured"] if d["captured"] else float("nan")
        inc[f"{a}->{b_}"] = d
    ro = [rows[lv]["whole_run"]["runoff_out"] for lv in levels]
    ex = [rows[lv]["storm"]["exchange_net"] for lv in levels]
    g = dict(source="A0 coupled runs (<out>/V2b_<level>/coupled.npz)", review="validation/sanity/W4b-1e_stage_A_critical_review__2026-10-03.md",
             storm_edge_d=STORM_EDGE, levels=rows, increments=inc, runoff_out_spread=max(ro) - min(ro), storm_exchange_span=max(ex) - min(ex))
    _save_json(out, name, g)
    return g


def gate_A1a(z_self, z_cpl, b_self, b_cpl, rel=A1A_REL):
    """A1-a (§3): the self-ablation against its coupled run -- the delivered inflow series equal to the bit; E_s within 2 %.
    The measured |dE_s| is the numerical floor's input (§8-5)."""
    a, c = np.asarray(z_self["network_inflow"]), np.asarray(z_cpl["network_inflow"])
    inflow_eq = bool(a.shape == c.shape and np.array_equal(a, c))
    times_eq = bool(np.array_equal(np.asarray(z_self["times"]), np.asarray(z_cpl["times"])))
    dE = b_self["E_s"] - b_cpl["E_s"]
    rel_d = abs(dE) / abs(b_cpl["E_s"]) if b_cpl["E_s"] else float("inf")
    return dict(pass_=bool(inflow_eq and times_eq and rel_d <= rel and np.isfinite(dE)), inflow_bitwise=inflow_eq, times_bitwise=times_eq,
                E_s_self=b_self["E_s"], E_s_coupled=b_cpl["E_s"], dE_s=dE, abs_dE_s=abs(dE), rel=rel_d, limit=rel)


def network_closure(z, ledger):
    """The network's own books on a run: delivered - dS_network - Q_outlet - return - exchange [m^3] (§7 deviation 4: the
    solver closes each substep to its Newton tolerance; on the registered coupled runs 6.5e-10 / 1.5e-9 / 3.0e-9 m^3)."""
    return float(np.asarray(z["network_inflow"], float).sum()) - ledger["dS_network"] - ledger["Q_outlet"] - ledger["return"] - ledger["exchange"]


def gate_A1b(b, ledger, info, seg_inflow, tol=TOL_BOOKS, closure_ref=None):
    """A1-b (§3 amended, §8-3, §8-6): |the network ledger's residual| <= 1e-9 m^3; CONSERVATION of the prescribed capture
    (lag: sum delivered + pending_end = sum C; same: sum delivered = sum C) against the history's own capture; 0 negative
    inflows; the phase identities delivered = captured + pending_start - pending_end; missing or non-finite = FAIL."""
    vals = dict(resid_network=ledger.get("resid_network"), capture_identity=ledger.get("capture_identity"))
    src = info.get("C_source_total_m3")
    vals["conservation"] = (None if src is None or ledger.get("delivered") is None else
                            ledger["delivered"] + ledger["pending"] - ledger["pending0"] - src)
    vals["storm_identity"] = b["storm"]["identity"]
    vals["recession_identity"] = b["recession"]["identity"]
    finite = all(v is not None and np.isfinite(v) for v in vals.values())
    neg = int((np.asarray(seg_inflow, float) < 0).sum()) if seg_inflow is not None else None
    others = {k: v for k, v in vals.items() if k != "resid_network"}
    other_ok = (finite and neg == 0 and all(abs(v) <= tol for v in others.values()) and info.get("checks", {}).get("pass_", False)
                and not (ledger.get("handoff") == "same" and abs(float(ledger.get("pending", 0.0))) > 0.0))
    resid = vals["resid_network"]
    resid_ok = resid is not None and np.isfinite(resid) and abs(resid) <= tol
    # §7 deviation 4 (b): the residual against the registered path's own closure on the same schedule
    if resid_ok:
        label = "within the registered tolerance"
    elif resid is not None and np.isfinite(resid) and closure_ref is not None and abs(resid) <= 2.0 * abs(closure_ref):
        label = "the solver's closure, as on the registered path"
    else:
        label = "unexplained - diagnose"
    return dict(pass_=bool(other_ok and resid_ok), other_clauses_pass=bool(other_ok), resid_clause_pass=bool(resid_ok), resid_label=label,
                closure_ref_m3=closure_ref, values=vals, negative_inflows=neg, tol=tol, representation=info.get("checks"))


def clause(value, op, threshold, eps):
    """§8-5: a '>=' clause holds iff value - eps >= x and fails iff value + eps < x; a '<=' clause holds iff value + eps <= y
    and fails iff value - eps > y; otherwise the clause lies within eps of its threshold ('within')."""
    if not np.isfinite(value):
        return dict(value=value, op=op, threshold=threshold, eps=eps, state="within", margin=float("nan"))
    if op == ">=":
        state = "holds" if value - eps >= threshold else ("fails" if value + eps < threshold else "within")
        margin = value - threshold
    else:
        state = "holds" if value + eps <= threshold else ("fails" if value - eps > threshold else "within")
        margin = threshold - value
    return dict(value=float(value), op=op, threshold=float(threshold), eps=float(eps), margin=float(margin), state=state)


def _and(states):
    """Three-valued AND (the determinative reading beside the registered one, §7 deviation 2)."""
    if any(s == "fails" for s in states):
        return "fails"
    return "holds" if all(s == "holds" for s in states) else "within"


def decision(E, eps_of, drift_c=DRIFT_C):
    """A1-c (§3, §8-1, §8-5): E = {tag: E_s [L]} for the L4-history runs at every schedule under both handoffs and HL1_SL4_lag;
    eps_of(tag) [L]. A clause comparing two runs carries the larger of their eps (§7 deviation 2). Registered reading:
    'inconclusive' if ANY clause lies within eps of its threshold, else 'delivery timing' > 'history dependence' (the
    renamed 'throughput') > 'other'. The determinative reading (three-valued, an outcome undecided only where its own
    clauses leave it so) is reported beside it, not substituted."""
    g = {}
    for ho in ("lag", "same"):
        e1, e2, e4 = E[f"HL4_SL1_{ho}"], E[f"HL4_SL2_{ho}"], E[f"HL4_SL4_{ho}"]
        g[f"d1_{ho}"] = dict(value=abs(e1 - e2), eps=max(eps_of(f"HL4_SL1_{ho}"), eps_of(f"HL4_SL2_{ho}")), signed=e2 - e1)
        g[f"d2_{ho}"] = dict(value=abs(e2 - e4), eps=max(eps_of(f"HL4_SL2_{ho}"), eps_of(f"HL4_SL4_{ho}")), signed=e4 - e2)
    dH = E["HL4_SL4_lag"] - E["HL1_SL4_lag"]
    eH = max(eps_of("HL4_SL4_lag"), eps_of("HL1_SL4_lag"))
    c = dict(
        lag_d1_ge=clause(g["d1_lag"]["value"], ">=", 0.5 * drift_c["d1"], g["d1_lag"]["eps"]),
        lag_d2_ge=clause(g["d2_lag"]["value"], ">=", 0.5 * drift_c["d2"], g["d2_lag"]["eps"]),
        lag_finer_larger_12=clause(g["d1_lag"]["signed"], ">=", 0.0, g["d1_lag"]["eps"]),
        lag_finer_larger_24=clause(g["d2_lag"]["signed"], ">=", 0.0, g["d2_lag"]["eps"]),
        same_d1_le=clause(g["d1_same"]["value"], "<=", 0.25 * drift_c["d1"], g["d1_same"]["eps"]),
        same_d2_le=clause(g["d2_same"]["value"], "<=", 0.25 * drift_c["d2"], g["d2_same"]["eps"]),
        lag_d1_le=clause(g["d1_lag"]["value"], "<=", 0.25 * drift_c["d1"], g["d1_lag"]["eps"]),
        lag_d2_le=clause(g["d2_lag"]["value"], "<=", 0.25 * drift_c["d2"], g["d2_lag"]["eps"]),
        history_ge=clause(dH, ">=", 0.5 * drift_c["span"], eH))
    o1 = ("lag_d1_ge", "lag_d2_ge", "lag_finer_larger_12", "lag_finer_larger_24", "same_d1_le", "same_d2_le")
    o2 = ("lag_d1_le", "lag_d2_le", "same_d1_le", "same_d2_le", "history_ge")
    s1, s2 = _and([c[k]["state"] for k in o1]), _and([c[k]["state"] for k in o2])
    within = sorted(k for k, v in c.items() if v["state"] == "within")
    if within:
        registered = "inconclusive"
    elif s1 == "holds":
        registered = "delivery timing"
    elif s2 == "holds":
        registered = "history dependence; small direct handoff effect on these prescribed histories"
    else:
        registered = "other"
    if s1 == "holds":
        determinative = "delivery timing"
    elif s1 == "within":
        determinative = "inconclusive"
    elif s2 == "holds":
        determinative = "history dependence; small direct handoff effect on these prescribed histories"
    elif s2 == "within":
        determinative = "inconclusive"
    else:
        determinative = "other"
    return dict(reading=registered, determinative=determinative, within=within, outcome1=s1, outcome2=s2, clauses=c, drifts=g,
                delta_H_S4_lag=dH, delta_H_eps=eH, coupled=dict(drift_c))


def attribution(E, eps, dH):
    """§8-1: the 2 x 2 at S = L4 under lag -- Delta_C = E(C4, P4) - E(C1, P4), Delta_Psi = E(C4, P4) - E(C4, P1), the interaction;
    'capture-history dominated' iff |Delta_C| >= 0.5 |Delta_H| and |Delta_Psi| <= 0.25 |Delta_H|, 'pressure-history dominated'
    the converse, 'mixed' otherwise; read with the floor (a clause within eps -> 'inconclusive')."""
    e44, e11, e14, e41 = E["HL4_SL4_lag"], E["HL1_SL4_lag"], E["CL1_PL4_SL4_lag"], E["CL4_PL1_SL4_lag"]
    dC, dP = e44 - e14, e44 - e41
    I = e44 - e14 - e41 + e11
    aH = abs(dH)
    cc = dict(C_ge=clause(abs(dC), ">=", 0.5 * aH, eps), P_le=clause(abs(dP), "<=", 0.25 * aH, eps),
              P_ge=clause(abs(dP), ">=", 0.5 * aH, eps), C_le=clause(abs(dC), "<=", 0.25 * aH, eps))
    cap = _and([cc["C_ge"]["state"], cc["P_le"]["state"]])
    prs = _and([cc["P_ge"]["state"], cc["C_le"]["state"]])
    if cap == "holds":
        label = "capture-history dominated"
    elif prs == "holds":
        label = "pressure-history dominated"
    elif "within" in (cap, prs):
        label = "inconclusive"
    else:
        label = "mixed"
    return dict(label=label, delta_C=dC, delta_Psi=dP, interaction=I, delta_H=dH, eps=eps, clauses=cc)


# ---- the runs -------------------------------------------------------------------------------------------------------
def _cfg():
    kind, soil, S = w.RUNGS_1B[RUNG]
    return w.box(kind, soil, 0.25, sumps=True, velocities=True), kind, S


def _save_json(out, name, entry):
    with open(os.path.join(out, f"{name}.json"), "w") as f:
        json.dump(entry, f, indent=1, default=float)


def _load_json(out, name):
    p = os.path.join(out, f"{name}.json")
    return json.load(open(p)) if os.path.exists(p) else None


def gate_A0(out, levels, log=print):
    """A0 (§2.2): the registered W4b-1d construction (FEEDBACK_1D, layers, elevation, the discrete profile, 1/64) with the
    iterate archive; coupled only."""
    cfg, kind, S = _cfg()
    for lv in levels:
        tag = f"{RUNG}_{lv}"
        moved = dd._fresh_dir(out, tag)
        if moved is not None:
            log(f"    {tag}: the existing run directory kept as {os.path.basename(moved)}")
        one = w.pair(out, tag, cfg, kind, S, log, control=False, refine=LEVELS[lv], submodel_dt_frac=1.0 / 64, mapping="layers",
                     elevation=True, profile="discrete", feedback=dict(w.FEEDBACK_1D), archive_iterates=True)
        one["superseded_dir"] = None if moved is None else os.path.basename(moved)
        _save_json(out, f"A0_{lv}", one)


def run_ablation(out, tag, hists, log=print):
    """One M21 run (§2.1-2.2): the coupled construction with `prescribed` (no host step; the host object is built for its
    geometry and t = 0 state only and never run), FEEDBACK_1D with host=False and on_limit 'flag', the target level's
    archived dt as the forced schedule, from an empty chain at t = 0 to the schedule's end."""
    spec = spec_of(tag)
    cfg, kind, S_drain = _cfg()
    tgt = hists[spec["S"]]
    pres, info = prescribed_for(spec, hists)
    moved = dd._fresh_dir(out, tag)
    wd = os.path.join(out, tag)
    os.makedirs(wd)
    host = ph.ParFlowHost(cfg, wd, ic=("hydrostatic", w.Z_WT))
    fb = dict(w.FEEDBACK_1D, host=False, on_limit="flag", max_iter=int(spec["max_iter"]))
    c, net, cinfo, _rain, _dd = w.coupler_for(cfg, kind, S_drain, host, refine=LEVELS[spec["S"]], mapping="layers", submodel_dt_frac=1.0 / 64,
                                              elevation=True, profile="discrete", feedback=fb, archive_iterates=True, prescribed=pres)
    psi0 = {s.sid: np.asarray(c._far_psi(s.sid), float) for s in net.segments}
    psi0_diff = max(float(np.abs(psi0[s] - tgt.psi_first[s]).max()) for s in psi0)     # the t = 0 state = the coupled run's
    t0 = time.perf_counter()
    res = c.run(t_end=tgt.t_end, rain=lambda t: 0.0, schedule=[float(x) for x in tgt.dt])
    wall = time.perf_counter() - t0
    Lg = res.ledger
    np.savez(os.path.join(wd, "coupled.npz"), times=res.times, pond_sump=res.pond_sump, runoff_rate=res.runoff_rate, outlet_rate=res.outlet_rate,
             exchange_rate=res.exchange_rate, exchange_wet=res.exchange_wet, exchange_dry=res.exchange_dry, far_rate=res.far_rate,
             exchange_gap=res.exchange_gap, V_seg=res.V_seg, spill=res.spill, return_seg=res.return_seg, return_rate=res.return_rate,
             outlet_vol=res.outlet_vol, seg_wet=res.seg_wet, seg_dry=res.seg_dry, seg_far=res.seg_far, seg_psi_far=res.seg_psi_far,
             seg_wet_frac=res.seg_wet_frac, seg_head=res.seg_head, seg_dS_sub=res.seg_dS_sub, seg_closure=res.seg_closure,
             seg_psi_far_dry=res.seg_psi_far_dry, seg_s_sum=res.seg_s_sum, seg_u_sum=res.seg_u_sum,
             fb_iters=res.fb_iters, fb_resid=res.fb_resid, fb_flag=res.fb_flag, fb_halvings=res.fb_halvings, fb_omega=res.fb_omega,
             fb_shift=res.fb_shift, fb_host_restores=res.fb_host_restores, network_inflow=res.network_inflow, network_full=res.network_full,
             capture=res.capture, seg_capture=res.seg_capture, seg_inflow=res.seg_inflow, schedule=np.asarray(tgt.dt),
             feedback_log=json.dumps(c.fb_log), coupler_ledger=json.dumps(Lg))
    with open(os.path.join(wd, "iterates.json"), "w") as f:
        json.dump(dict(names=c.fb_iterates_names, band=[int(b) for b in host.band], sids=[s.sid for s in net.segments], t_start=0.0,
                       feedback=fb, prescribed=dict(spec, tag=tag, **{k: v for k, v in info.items() if k != "checks"}), schema=w.ITERATES_SCHEMA,
                       records=c.fb_iterates), f)
    z = np.load(os.path.join(wd, "coupled.npz"), allow_pickle=True)
    b = books(z, Lg)
    entry = dict(tag=tag, spec=spec, info=info, ledger=Lg, books=b, wall_s=wall, timing={k: float(v) for k, v in c.timing.items()},
                 psi0_max_abs_diff=psi0_diff, history_dirs=dict(C=hists[spec["C"]].wd, P=hists[spec["P"]].wd, S=tgt.wd),
                 superseded_dir=None if moved is None else os.path.basename(moved), iterates=len(c.fb_iterates))
    _save_json(out, f"A1_{tag}", entry)
    log(f"    {tag}: {b['chunks']} chunks, {wall:.0f} s, E_s {b['E_s'] / L:.3f} L, flagged {b['flagged']} (storm {b['flagged_storm']}), "
        f"iters {b['iters_mean']:.2f}, resid_net {Lg['resid_network']:.2e}")
    return entry


def load_histories(out, levels=("L1", "L2", "L4")):
    return {lv: History(os.path.join(out, f"{RUNG}_{lv}")) for lv in levels}


# ---- the evaluator ----------------------------------------------------------------------------------------------------
def _npz(path):
    return np.load(path, allow_pickle=True)


def evaluate(out, ref_dir=OUT_1D):
    g = dict(prereg=PREREG, out=out, ref=ref_dir, stop=None)
    # §0 reproduced from the W4b-1d archives with the same readers (a check of the readers, not a gate)
    g["facts_W4b1d"] = {}
    for lv in LEVELS:
        zr = _npz(os.path.join(ref_dir, f"{RUNG}_{lv}", "coupled.npz"))
        br = books(zr, _json(zr, "coupler_ledger"))
        g["facts_W4b1d"][lv] = dict(E_s_L=br["E_s"] / L, delivered_storm_L=br["storm"]["delivered"] / L, captured_storm_L=br["storm"]["captured"] / L,
                                    pending_rain_off_L=br["storm"]["pending_end"] / L, drawdown_rec_L=br["drawdown_rec"] / L, E_rec_L=br["E_rec"] / L,
                                    throughput=br["throughput"])
    # A0-a, A0-b
    g["A0a"], g["A0b"], g["schedules"] = {}, {}, {}
    for lv in LEVELS:
        wd = os.path.join(out, f"{RUNG}_{lv}")
        if not os.path.exists(os.path.join(wd, "coupled.npz")):
            g["A0a"][lv] = dict(pass_=False, missing=True)
            continue
        g["A0a"][lv] = identity_A0a(_npz(os.path.join(ref_dir, f"{RUNG}_{lv}", "coupled.npz")), _npz(os.path.join(wd, "coupled.npz")))
        h = History(wd)
        g["A0b"][lv] = identity_A0b(h.recs, h.ledger, h.sids)
        g["schedules"][lv] = h.schedule_check()
    g["A0a"]["pass_"] = all(g["A0a"].get(lv, {}).get("pass_") for lv in LEVELS)
    g["A0b"]["pass_"] = all(g["A0b"].get(lv, {}).get("pass_") for lv in LEVELS)
    g["schedules"]["pass_"] = all(g["schedules"].get(lv, {}).get("pass_") for lv in LEVELS)
    if not g["A0a"]["pass_"]:
        g["stop"] = "A0-a FAIL: the registered path has drifted (prereg §3, §5)"
    elif not (g["A0b"]["pass_"] and g["schedules"]["pass_"]):
        g["stop"] = "A0-b FAIL (prereg §8-4)"
    # A1: what ran
    entries = {}
    for name in sorted(os.listdir(out)):
        if name.startswith("A1_") and name.endswith(".json"):
            e = json.load(open(os.path.join(out, name)))
            entries[e["tag"]] = e
    g["runs"] = {t: dict(E_s_L=e["books"]["E_s"] / L, E_rec_L=e["books"]["E_rec"] / L, throughput=e["books"]["throughput"],
                         V_storm_end_L=e["books"]["V_storm_end"] / L, V_end_L=e["books"]["V_end"] / L, drawdown_rec_L=e["books"]["drawdown_rec"] / L,
                         delivered_total_L=e["books"]["delivered_total"] / L, pending_tail_L=e["books"]["pending_tail"] / L,
                         storm=e["books"]["storm"], recession=e["books"]["recession"], return_segments=e["books"]["return_segments"],
                         flagged=e["books"]["flagged"], flagged_storm=e["books"]["flagged_storm"], iters_mean=e["books"]["iters_mean"],
                         chunks=e["books"]["chunks"], wall_s=e["wall_s"], psi0_max_abs_diff=e["psi0_max_abs_diff"], paths=dict(C=e["info"]["C_path"], P=e["info"]["P_path"]),
                         rain_off_pending_exchange_equiv_L=e["books"]["storm"]["pending_end"] * e["books"]["throughput"] / L)
                 for t, e in entries.items()}
    g["owed"] = sorted(set(ablation_specs()) - set(entries))
    # the coupled readings of A0 (the A1-a reference)
    cpl = {}
    for lv in LEVELS:
        wd = os.path.join(out, f"{RUNG}_{lv}")
        if os.path.exists(os.path.join(wd, "coupled.npz")):
            z = _npz(os.path.join(wd, "coupled.npz"))
            cpl[lv] = (z, books(z, _json(z, "coupler_ledger")))
    g["coupled_A0"] = {lv: dict(E_s_L=b["E_s"] / L, E_rec_L=b["E_rec"] / L, throughput=b["throughput"], drawdown_rec_L=b["drawdown_rec"] / L,
                                network_closure_m3=network_closure(z, _json(z, "coupler_ledger")), storm=b["storm"], recession=b["recession"])
                       for lv, (z, b) in cpl.items()}
    # A1-a and the floor
    g["A1a"] = {}
    for tag, lv in (("HL1_SL1_lag", "L1"), ("HL4_SL4_lag", "L4")):
        if tag in entries and lv in cpl:
            zs = _npz(os.path.join(out, tag, "coupled.npz"))
            g["A1a"][tag] = gate_A1a(zs, cpl[lv][0], entries[tag]["books"], cpl[lv][1])
        else:
            g["A1a"][tag] = dict(pass_=False, missing=True)
    g["A1a"]["pass_"] = all(g["A1a"][t].get("pass_") for t in ("HL1_SL1_lag", "HL4_SL4_lag"))
    eps0 = max((g["A1a"][t].get("abs_dE_s", float("nan")) for t in ("HL1_SL1_lag", "HL4_SL4_lag")), default=float("nan"))
    g["eps_m3"] = eps0
    if g["stop"] is None and not g["A1a"]["pass_"] and not any(g["A1a"][t].get("missing") for t in ("HL1_SL1_lag", "HL4_SL4_lag")):
        g["stop"] = "A1-a miss: stop and diagnose (prereg §5 step 4)"
    # A1-b
    g["A1b"] = {}
    for t, e in entries.items():
        zs = _npz(os.path.join(out, t, "coupled.npz"))
        g["A1b"][t] = gate_A1b(e["books"], e["ledger"], e["info"], zs["seg_inflow"],
                               closure_ref=g["coupled_A0"].get(e["spec"]["S"], {}).get("network_closure_m3"))
    runs_b = {k: v for k, v in g["A1b"].items() if k != "pass_"}
    g["A1b"]["pass_"] = bool(entries) and all(v["pass_"] for v in runs_b.values())
    # §7 deviation 4 (d): the decision reading is read only if every A1-b miss is a residual-clause miss at the solver's closure
    g["A1b_readable"] = bool(entries) and all(v["other_clauses_pass"] and (v["resid_clause_pass"] or v["resid_label"].startswith("the solver"))
                                              for v in runs_b.values())
    g["A1b_resid_misses"] = sorted(k for k, v in runs_b.items() if not v["resid_clause_pass"])
    # §8-5: the flag companions and the representation sensitivity
    need = []
    eps_tag = {}
    for t in sorted(entries):                                   # every ablation, the midpoint decision runs included
        if t.endswith("_it16"):
            continue
        e = entries[t]
        ep = eps0
        if e["books"]["flagged_storm"] > 0:
            comp = f"{t}_it16"
            if comp in entries:
                ep = max(ep, abs(entries[comp]["books"]["E_s"] - e["books"]["E_s"]))
            else:
                need.append(comp)
        eps_tag[t] = ep
    delta_mid = None
    if "HL4_SL1_lag_mid" in entries and "HL4_SL1_lag" in entries:
        delta_mid = abs(entries["HL4_SL1_lag_mid"]["books"]["E_s"] - entries["HL4_SL1_lag"]["books"]["E_s"])
        if np.isfinite(eps0) and delta_mid > eps0:
            for t in DECISION_TAGS:
                if spec_of(t)["S"] != "L4" and f"{t}_mid" not in entries and t != "HL4_SL1_lag":
                    need.append(f"{t}_mid")
    g["delta_mid_m3"] = delta_mid
    g["eps_by_tag_m3"] = eps_tag
    g["companions_owed"] = sorted(set(need))
    # A1-c and the attribution
    E = {t: e["books"]["E_s"] / L for t, e in entries.items()}
    if all(t in E for t in DECISION_TAGS + ("HL1_SL4_lag",)) and np.isfinite(eps0) and g["A1a"]["pass_"] and g["A1b_readable"]:
        g["A1c"] = decision(E, lambda t: eps_tag.get(t, eps0) / L)
        if not g["A1b"]["pass_"]:
            g["A1c"]["label"] = "A1-b missed on the network-closure clause at the solver's tolerance (§7 deviation 4)"
        if delta_mid is not None and delta_mid > eps0:
            Em = dict(E)
            eps_mid = dict(eps_tag)
            ok = True
            for t in DECISION_TAGS:
                if spec_of(t)["S"] == "L4":
                    continue                                    # the self path: the midpoint psi IS the record's own (identical run)
                src = "HL4_SL1_lag_mid" if t == "HL4_SL1_lag" else f"{t}_mid"
                if src in entries and src in eps_tag:
                    Em[t] = entries[src]["books"]["E_s"] / L
                    eps_mid[t] = eps_tag[src]                   # the midpoint run's own floor (its own flag companion)
                else:
                    ok = False
            if ok:
                dm = decision(Em, lambda t: eps_mid.get(t, eps0) / L)
                g["A1c_mid"] = dm
                if dm["reading"] != g["A1c"]["reading"]:
                    g["A1c"]["reading_registered_both"] = "inconclusive"
        if all(t in E for t in ("CL1_PL4_SL4_lag", "CL4_PL1_SL4_lag")):
            g["attribution"] = attribution(E, eps0 / L, g["A1c"]["delta_H_S4_lag"])
    # the throughput prediction (reported, §3): 0.063-0.065 at every schedule under the L4 history
    g["throughput_prediction"] = {t: g["runs"][t]["throughput"] for t in DECISION_TAGS if t in g["runs"]}
    g["mid_prediction"] = None if delta_mid is None else dict(rel=delta_mid / abs(entries["HL4_SL1_lag"]["books"]["E_s"]), held=bool(delta_mid <= 0.01 * abs(entries["HL4_SL1_lag"]["books"]["E_s"])))
    with open(os.path.join(out, "W4b1e_gates.json"), "w") as f:
        json.dump(g, f, indent=1, default=float)
    flat = dict(A0a=g["A0a"]["pass_"], A0b=g["A0b"]["pass_"], schedules=g["schedules"]["pass_"], A1a=g["A1a"]["pass_"], A1b=g["A1b"]["pass_"],
                eps_L=eps0 / L if np.isfinite(eps0) else None, reading=g.get("A1c", {}).get("reading"), determinative=g.get("A1c", {}).get("determinative"),
                attribution=g.get("attribution", {}).get("label"), owed=g["owed"], companions_owed=g["companions_owed"], stop=g["stop"])
    print("[W4b1e] " + json.dumps(flat, default=float), flush=True)
    return g


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gates", default="W4b1e_summary")
    ap.add_argument("--levels", default="L1,L2,L4")
    ap.add_argument("--tags", default="")
    ap.add_argument("--out", default=os.path.expanduser("~/parflow-runs/w4b1e"))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    log = lambda m: print(m, flush=True)
    for gate in a.gates.split(","):
        if gate == "A0":
            gate_A0(a.out, [x for x in a.levels.split(",") if x], log=log)
        elif gate == "A1":
            hists = load_histories(a.out)
            for t in [x for x in a.tags.split(",") if x]:
                run_ablation(a.out, t, hists, log=log)
        elif gate == "W4b1e_summary":
            evaluate(a.out)
        elif gate == "partition":
            partition_reading(a.out, tuple(x for x in a.levels.split(",") if x))
        else:
            raise SystemExit(f"unknown gate {gate}")


if __name__ == "__main__":
    main()
