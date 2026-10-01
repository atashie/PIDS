#!/usr/bin/env python3
"""W4b-1d-diag (docs/plans/2026-09-30-W4b-1d-diag-iterate-archive-replay-prereg.md): the per-iterate archive (M17), the
chunk-start checkpoint and its replay (M18), the clay pad's flagged windows replayed and read.

    X0   the clay V2 L1 re-run, coupled only, the registered algorithm (FEEDBACK_1D), iterates.json + checkpoints/  -> A1, R0
    X1   A_replay / B_replay from c0017 / c0252, the algorithm unchanged                                            -> R1
    X2   the readings of X0's iterates over rows 17-25 and 252-255 (no ParFlow)                                    -> P-a, P-b, P-c
    X3   F19 / F21 / F22 / F254 from the flagged rows' checkpoints with halving="hold_rate" (labelled)              -> F1
    X4   A_tight / B_tight on X0's accepted schedule, tol_p 2e-5, max_iter 32, no halving                          -> T1
    W4b1dd_summary   the readings + the gates -> W4b1dd_gates.json

Indices: a series ROW i (1-based; row 0 = the initial state) is the host's chunk k = i - 1 and the archive record's k;
checkpoints/c<row>.npz holds the state at the START of that row's chunk. Every X1 / X3 / X4 run is launched in its own
process (`--gates X1` etc.) from X0's checkpoints; nothing here touches ~/parflow-runs/w4b1d/.

    PARFLOW_DIR=~/parflow/install .venv/bin/python parflow/cases/w4b1dd_diag.py --gates X0 --out ~/parflow-runs/w4b1dd
"""
import argparse
import json
import os
import shutil
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "network")))
import w4b_ladder as w                                            # noqa: E402
from pids_network.sidecar import parflow_host as ph               # noqa: E402

OUT_1D = os.path.expanduser("~/parflow-runs/w4b1d")               # the W4b-1d archives: R0's reference
SRC_TAG = "V2_L1"
WINDOWS = {"A": (17, 25), "B": (252, 255)}                        # series rows, inclusive (prereg §0, §2.3)
FLAGGED = (19, 21, 22, 254)                                       # the flagged rows of the W4b-1d clay run
TIGHT = dict(tol_p=2e-5, max_iter=32, on_limit="flag")            # X4 (prereg §2.3)
T1_LIMIT_M3 = 1e-4                                                # 0.1 L (prereg §3 T1)
R_TOL, R_FLOOR = 1e-10, 1e-12                                     # R0 / R1: relative, absolute floor
SERIES_KEYS = ("V_seg", "exchange_wet", "network_inflow", "fb_resid")
EXACT_KEYS = ("fb_iters", "fb_halvings", "fb_host_restores", "fb_flag")
OMEGA_FLOOR, OMEGA_CEIL = 0.05, 1.5
ARCHIVED_HISTORIES = {                                            # prereg §0: the retained attempts' histories (feedback_log)
    19: [110.48444638780852, 56.06256696444618, 3.2529511561981055, 4.591702894377109, 1.8933603524431486, 3.6383484227321072, 1.5848354488338239, 1.0607991393895035],
    21: [401.40168570177343, 180.36572900039474, 88.84719966074, 15.34461154500944, 87.85169140901499, 12.725354745905248, 11.190553077325363, 88.21599692916051],
    22: [813.8569936625781, 298.7330061177312, 94.45311627879884, 115.54854996393858, 176.34231543933544, 68.7591532619845, 108.25125913041552, 62.02921163426029],
    254: [111.91859327297715, 17.897017424530205, 18.97788793559507, 15.078342299096326, 11.012580114310513, 3.8957435324442344, 3.305523410872743, 14.915662463999764]}


# ---- pure readers and rules (tested without ParFlow) -----------------------------------------------------------------
def classify(hist):
    """Prereg §2.4, by precedence: converging (the last residual is the history's minimum and <= 0.5 x the first);
    chattering (the successive differences change sign >= 3 times); stalled (the last three within a factor 2 of each
    other and > 1); otherwise irregular."""
    h = [float(x) for x in hist]
    if not h:
        return "empty"
    if h[-1] <= min(h) and h[-1] <= 0.5 * h[0]:
        return "converging"
    if sign_changes(h) >= 3:
        return "chattering"
    if len(h) >= 3 and max(h[-3:]) <= 2.0 * min(h[-3:]) and min(h[-3:]) > 1.0:
        return "stalled"
    return "irregular"


def sign_changes(hist):
    d = np.diff(np.asarray(hist, float))
    s = np.sign(d[d != 0])
    return int(np.sum(s[1:] * s[:-1] < 0)) if s.size > 1 else 0


def load_ck(path):
    return np.load(path, allow_pickle=True)["ck"].item()


def load_iterates(wd):
    with open(os.path.join(wd, "iterates.json")) as f:
        return json.load(f)


def records_by_row(records, offset=0):
    """{row: {attempt: [records]}} with row = k + 1 + offset (offset = a replay's first row - 1 in X0's numbering)."""
    out = {}
    for r in records:
        out.setdefault(int(r["k"]) + 1 + offset, {}).setdefault(int(r["attempt"]), []).append(r)
    return out


def gate_A1(records, fb_iters, fb_resid, fb_host_restores, fb_halvings, fb_flag, feedback_log, max_iter=8, tol=1e-12):
    """Prereg §3 A1: records = sum_k (1 + host restores_k); per chunk the retained attempt's records = fb_iters, its last
    scaled residual = fb_resid, its attempt index = fb_halvings; the flagged chunks' retained history = feedback_log's;
    every discarded attempt has exactly max_iter records."""
    n_ch = len(fb_iters) - 1
    by = records_by_row(records)
    expected = int(sum(1 + int(fb_host_restores[i]) for i in range(1, n_ch + 1)))
    bad = dict(count=[], resid=[], attempt=[], discarded=[], history=[])
    logs = {round(float(e["t"]), 9): e for e in feedback_log}
    for i in range(1, n_ch + 1):
        atts = by.get(i, {})
        if not atts:
            bad["count"].append(i)
            continue
        last_a = max(atts)
        ret = atts[last_a]
        if len(ret) != int(fb_iters[i]):
            bad["count"].append(i)
        if abs(ret[-1]["resid_max"] - float(fb_resid[i])) > tol * max(1.0, abs(float(fb_resid[i]))):
            bad["resid"].append(i)
        if int(fb_halvings[i]) != last_a:
            bad["attempt"].append(i)
        for a in range(last_a):
            if len(atts.get(a, [])) != int(max_iter):
                bad["discarded"].append([i, a])
        if bool(fb_flag[i]):
            e = logs.get(round(float(ret[0]["t"]), 9))
            if e is None or len(e["resid"]) != len(ret) or any(abs(x - r["resid_max"]) > tol * max(1.0, abs(x)) for x, r in zip(e["resid"], ret)):
                bad["history"].append(i)
    ok = len(records) == expected and not any(bad.values())
    return dict(pass_=bool(ok), records=len(records), expected=expected, chunks=n_ch, host_restores=int(expected - n_ch), bad=bad)


def series_match(z_ref, z_new, rows_ref, rows_new, keys=SERIES_KEYS, exact=EXACT_KEYS):
    """R0 / R1's clauses on parallel row arrays: times equal exactly; the series to R_TOL relative (floor R_FLOOR); the
    count keys equal."""
    rr, rn = np.asarray(rows_ref), np.asarray(rows_new)
    tr, tn = np.asarray(z_ref["times"])[rr], np.asarray(z_new["times"])[rn]
    out = dict(times_equal=bool(np.array_equal(tr, tn)), times_max_abs_diff=float(np.abs(tr - tn).max()))
    ok = out["times_equal"]
    for k in keys:
        a, b = np.asarray(z_ref[k], float)[rr], np.asarray(z_new[k], float)[rn]
        diff = np.abs(a - b)
        allowed = np.maximum(R_TOL * np.abs(a), R_FLOOR)
        out[k] = dict(max_abs_diff=float(diff.max()), pass_=bool(np.all(diff <= allowed)))
        ok = ok and out[k]["pass_"]
    for k in exact:
        eq = bool(np.array_equal(np.asarray(z_ref[k])[rr], np.asarray(z_new[k])[rn]))
        out[k] = dict(equal=eq)
        ok = ok and eq
    out["pass_"] = bool(ok)
    return out


def iterates_match(rec_ref, rec_new, rows, offset_new, tol=R_TOL, names=True):
    """R1's iterate clause: over the given X0 rows every attempt's iterate sequence (attempt, it, resid_max) equals the
    replay's, and the host run names repeat."""
    a, b = records_by_row(rec_ref), records_by_row(rec_new, offset=offset_new)
    bad, n = [], 0
    for i in rows:
        ra, rb = a.get(i, {}), b.get(i, {})
        if sorted(ra) != sorted(rb):
            bad.append(dict(row=i, why="attempts", ref=sorted(ra), new=sorted(rb)))
            continue
        for att in sorted(ra):
            if len(ra[att]) != len(rb[att]):
                bad.append(dict(row=i, attempt=att, why="iterates", ref=len(ra[att]), new=len(rb[att])))
                continue
            for x, y in zip(ra[att], rb[att]):
                n += 1
                if abs(x["resid_max"] - y["resid_max"]) > tol * max(1.0, abs(x["resid_max"])):
                    bad.append(dict(row=i, attempt=att, it=x["it"], why="resid", ref=x["resid_max"], new=y["resid_max"]))
                if names and (x.get("host") or {}).get("run_name") != (y.get("host") or {}).get("run_name"):
                    bad.append(dict(row=i, attempt=att, it=x["it"], why="run_name", ref=(x.get("host") or {}).get("run_name"), new=(y.get("host") or {}).get("run_name")))
    return dict(pass_=not bad, compared=n, bad=bad[:50], n_bad=len(bad))


def window_books(z, rows, pending_start, pending_end):
    """The window's own books over the given rows: the accepted exchange, the capture (delivered + the pending change),
    the spill, the runoff (host), the wet exchange and the flags."""
    r = np.asarray(rows)
    dt = np.diff(np.asarray(z["times"]))[r - 1]
    return dict(exchange_m3=float((np.asarray(z["exchange_rate"])[r] * dt).sum()),
                exchange_wet_m3=float((np.asarray(z["exchange_wet"])[r] * dt).sum()),
                capture_m3=float(np.asarray(z["network_inflow"])[r].sum() + pending_end - pending_start),
                delivered_m3=float(np.asarray(z["network_inflow"])[r].sum()), pending_start_m3=float(pending_start), pending_end_m3=float(pending_end),
                spill_m3=float(np.asarray(z["spill"])[r].sum()), runoff_m3=float((np.asarray(z["runoff_rate"])[r] * dt).sum()),
                n_chunks=int(r.size), flagged=int(np.asarray(z["fb_flag"])[r].sum()), halvings=int(np.asarray(z["fb_halvings"])[r].sum()),
                iters=int(np.asarray(z["fb_iters"])[r].sum()), host_restores=int(np.asarray(z["fb_host_restores"])[r].sum()),
                t_start=float(np.asarray(z["times"])[r[0] - 1]), t_end=float(np.asarray(z["times"])[r[-1]]))


def gate_T1(books_ref, books_tight, all_converged, limit=T1_LIMIT_M3):
    """Prereg §3 T1: PASS iff every window difference (exchange, capture, spill, runoff) is within `limit` AND every
    tight-tolerance chunk converged; FAIL-INCOMPLETE when a chunk did not converge (the bound is not established)."""
    d = {q: float(books_tight[q] - books_ref[q]) for q in ("exchange_m3", "capture_m3", "spill_m3", "runoff_m3")}
    within = {q: bool(abs(v) <= limit) for q, v in d.items()}
    if not all_converged:
        status = "FAIL-INCOMPLETE"
    else:
        status = "PASS" if all(within.values()) else "FAIL"
    return dict(status=status, pass_=status == "PASS", diff_m3=d, within=within, limit_m3=limit, all_converged=bool(all_converged))


def min_resid_iterate(recs, tol_p):
    """Codex W4b-1d-diag review (2026-10-01) finding 1: prereg §3 T1 registered an UNCONVERGED tight chunk's reference as
    its minimum-residual iterate; the implementation books the LAST iterate (the coupler retains the last one run).
    This reads both from an attempt's records: the minimum's index and raw residual [mm], the last's, and the net /
    absolute difference of the accepted exchange between them [m^3] -- a reading, not a reconstructed trajectory."""
    raw = [float(r["resid_max"]) * float(tol_p) * 1e3 for r in recs]
    j = int(np.argmin(raw))
    a_last, a_min = np.asarray(recs[-1]["accepted"], float), np.asarray(recs[j]["accepted"], float)
    dt = float(recs[-1]["dt"])
    return dict(it_min=j, resid_min_mm=raw[j], it_last=len(recs) - 1, resid_last_mm=raw[-1], same=bool(j == len(recs) - 1),
                dE_net_last_vs_min_m3=float((a_last - a_min).sum() * dt), dE_abs_last_vs_min_m3=float(np.abs(a_last - a_min).sum() * dt))


def replay_ledger(Lz, Hz, hk):
    """The replay's coupler ledger residual against its host's (prereg §7 deviation 6). Codex review (2026-10-01) finding 2:
    a schema-1 ledger (no `runoff0`: the W4b-1d-diag replays, run before the coupler's start-relative fix) booked the host's
    CUMULATIVE meters, so its residual is migrated by the checkpoint's pre-window runoff + subsurface outflow; a schema-2
    ledger (`runoff0` present) is start-relative already and is read as it is -- never migrated twice."""
    legacy = "runoff0" not in Lz
    base = float(hk["runoff_out"]) + float(hk["subsurf_out"])
    resid = float(Lz["resid"]) + (base if legacy else 0.0)
    return dict(resid_m3=resid, rain_m3=float(Lz["rain"]), pending0_m3=float(Lz["pending0"]), pending_m3=float(Lz["pending"]),
                resid_over_rain=(resid / float(Lz["rain"]) if float(Lz["rain"]) > 0 else None),
                host_resid_m3=float(Hz["resid"]), gap_m3=float(abs(resid - float(Hz["resid"]))),
                ledger_version=int(Lz.get("ledger_version", 1)), migrated=bool(legacy), archived_resid_m3=float(Lz["resid"]),
                runoff_before_window_m3=float(hk["runoff_out"]), subsurf_before_window_m3=float(hk["subsurf_out"]))


def schedule_from_records(records, rows, offset=0):
    """X4's schedule = the archived chunk lengths of the retained attempts over the given X0 rows, read as the coupler used
    them (Codex review finding 4: subtracting timestamps gave 0.003271000000000003 d for row 17 against the archived
    0.003271; a forced-schedule baseline uses the archived `dt` exactly)."""
    by = records_by_row(records, offset)
    out = []
    for i in rows:
        atts = by[int(i)]
        ret = atts[max(atts)]
        if not ret[-1].get("retained", True):
            raise ValueError(f"row {i}: the last attempt's last record is not the retained one")
        out.append(float(ret[-1]["dt"]))
    return out


def window_limiting(records, rows):
    """The limiting component's kind over the rows' iterates (every attempt): fill / far counts and the fill-limited list."""
    by = records_by_row(records)
    recs = [r for i in rows for a in sorted(by.get(int(i), {})) for r in by[int(i)][a]]
    fill = [(r["k"] + 1, r["attempt"], r["it"], r["limiting"]) for r in recs if str(r["limiting"]).startswith("fill")]
    return dict(iterates=len(recs), far=int(sum(1 for r in recs if str(r["limiting"]).startswith("far"))), fill=len(fill), fill_list=fill)


def _seg_of(name, sids):
    """The segment index of a residual component name ('fill:<sid>' | 'far:<sid>:<j>')."""
    if name is None:
        return None
    sid = name.split(":")[1]
    for k, s in enumerate(sids):
        if str(s) == sid:
            return k
    return None


def switches(prev, cur, k):
    """The switch indicators between consecutive iterates of an attempt, on segment k (prereg §2.4)."""
    hp, hc = prev.get("host") or {}, cur.get("host") or {}
    return dict(wet_frac=bool(abs(cur["wet_frac"][k] - prev["wet_frac"][k]) > 1e-9), contact=bool(cur["contact"][k] != prev["contact"][k]),
                network_full=bool(cur["network_full"] != prev["network_full"]),
                cap_bound=bool((hc.get("cap_bound") or [False] * (k + 1))[k] != (hp.get("cap_bound") or [False] * (k + 1))[k]),
                scale_index=bool(hc.get("scale_index") != hp.get("scale_index")))


def readings(records, sids, rows, flagged=FLAGGED, window_a=None):
    """X2 (prereg §2.4): per row and attempt the history, its class and sign changes, the limiting component per iterate,
    the omegas, the switches on the limiting segment and the coincidence count; the predictions P-a, P-b, P-c."""
    by = records_by_row(records)
    table = {}
    for i in rows:
        atts = by.get(i, {})
        row = dict(attempts={})
        for a in sorted(atts):
            rs = atts[a]
            hist = [r["resid_max"] for r in rs]
            trans = []
            coinc = 0
            for j in range(1, len(rs)):
                k = _seg_of(rs[j]["limiting"], sids)
                sw = switches(rs[j - 1], rs[j], k) if k is not None else {}
                rose = rs[j]["resid_max"] > rs[j - 1]["resid_max"]
                any_sw = any(sw.values())
                coinc += int(rose and any_sw)
                trans.append(dict(it=j, rose=bool(rose), switches=sw, any_switch=bool(any_sw), limiting_segment=k))
            row["attempts"][a] = dict(dt=rs[0]["dt"], history=hist, cls=classify(hist), sign_changes=sign_changes(hist), iters=len(rs),
                                      retained=bool(rs[-1].get("retained")),
                                      limiting=[r["limiting"] for r in rs], limiting_raw_mm=[1e3 * r["limiting_raw_m"] for r in rs],
                                      omega_in=[r["omega_in"] for r in rs], omega_out=[r["omega_out"] for r in rs],
                                      omega_at_floor=int(sum(1 for r in rs if r["omega_out"] is not None and abs(r["omega_out"] - OMEGA_FLOOR) <= 1e-12)),
                                      omega_at_ceiling=int(sum(1 for r in rs if r["omega_out"] is not None and abs(r["omega_out"] - OMEGA_CEIL) <= 1e-12)),
                                      relaxing=int(sum(1 for r in rs if r["omega_out"] is not None)),
                                      transitions=trans, coincidences=coinc,
                                      any_switch_on_limiting=bool(any(t["any_switch"] for t in trans)),
                                      run_names=[(r.get("host") or {}).get("run_name") for r in rs],
                                      wet_frac_last=rs[-1]["wet_frac"], contact_last=rs[-1]["contact"], network_full_last=rs[-1]["network_full"],
                                      cap_bound_last=(rs[-1].get("host") or {}).get("cap_bound"),
                                      accepted_last=rs[-1]["accepted"], capture_diag_last=rs[-1].get("capture_diag_m3"))
        table[i] = row
    # the predictions
    pa = {}
    for i in (21, 22):
        atts = table.get(i, {}).get("attempts", {})
        last = atts[max(atts)] if atts else None
        pa[i] = bool(last and str(last["limiting"][-1]).startswith("far:"))
    pb = {i: bool(table.get(i, {}).get("attempts", {}) and table[i]["attempts"][max(table[i]["attempts"])]["any_switch_on_limiting"]) for i in flagged if i in table}
    wa = window_a or []
    relaxing = sum(att["relaxing"] for i in wa for att in table.get(i, {}).get("attempts", {}).values())
    floor = sum(att["omega_at_floor"] for i in wa for att in table.get(i, {}).get("attempts", {}).values())
    pc = dict(relaxing=int(relaxing), at_floor=int(floor), fraction=(floor / relaxing if relaxing else float("nan")), held=bool(relaxing and floor / relaxing >= 0.2),
              # Codex review (2026-10-01) finding 4: the window percentage is the registered reading; the stronger local observation is
              # the count on the flagged rows' RETAINED attempts (and on their discarded ones), reported beside it
              retained_flagged_at_floor={str(i): int(table[i]["attempts"][max(table[i]["attempts"])]["omega_at_floor"]) for i in flagged if i in table},
              discarded_flagged_at_floor={str(i): {str(a): int(att["omega_at_floor"]) for a, att in table[i]["attempts"].items() if a != max(table[i]["attempts"])} for i in flagged if i in table})
    preds = dict(P_a=dict(per_row=pa, held=bool(all(pa.values())) if pa else None),
                 P_b=dict(per_row=pb, count=int(sum(pb.values())), held=bool(sum(pb.values()) >= 2)),
                 P_c=pc)
    return dict(rows={str(i): v for i, v in table.items()}, predictions=preds)


# ---- the runs -------------------------------------------------------------------------------------------------------
def _cfg():
    kind, soil, S = w.RUNGS_1B["V2"]
    return w.box(kind, soil, 0.25, sumps=True, velocities=True), kind, S


def _save(out, tag, entry):
    res = w.load(out, "W4b1dd") or {}
    res[tag] = entry
    w.dump(out, "W4b1dd", res)


def _x0_times(out):
    return np.load(os.path.join(out, SRC_TAG, "coupled.npz"), allow_pickle=True)["times"]


def _ck(out, row):
    return load_ck(os.path.join(out, SRC_TAG, "checkpoints", f"c{row:04d}.npz"))


def _fresh_dir(out, tag):
    """Codex review (2026-10-01), practical step 1: a replay never overwrites an existing run directory -- the first X1's native
    directories were replaced by its re-run (only the JSON readings were kept). An existing directory is moved aside as
    `<tag>__superseded_<stamp>` and the new run gets a fresh one. Returns the moved-aside path or None."""
    wd = os.path.join(out, tag)
    if not os.path.exists(wd):
        return None
    dst = os.path.join(out, f"{tag}__superseded_{time.strftime('%Y%m%d-%H%M%S')}")
    k = 0
    while os.path.exists(dst):
        k += 1
        dst = os.path.join(out, f"{tag}__superseded_{time.strftime('%Y%m%d-%H%M%S')}_{k}")
    shutil.move(wd, dst)
    return dst


def _replay(out, tag, row_start, t_end, feedback, schedule=None, log=print):
    cfg, kind, S = _cfg()
    ck = _ck(out, row_start)
    moved = _fresh_dir(out, tag)
    if moved is not None:
        log(f"    {tag}: the existing run directory kept as {os.path.basename(moved)}")
    one = w.pair(out, tag, cfg, kind, S, log, control=False, refine=1.0, submodel_dt_frac=1.0 / 64, mapping="layers", elevation=True,
                 profile="discrete", feedback=feedback, archive_iterates=True, start=ck, src_dir=os.path.join(out, SRC_TAG),
                 schedule=schedule, t_end=float(t_end))
    one["replay"] = dict(row_start=int(row_start), t_start=float(ck["t"]), t_end=float(t_end), host_k=ck.get("host_k"), feedback=dict(feedback),
                         schedule=(None if schedule is None else [float(x) for x in schedule]), superseded_dir=(None if moved is None else os.path.basename(moved)))
    _save(out, tag, one)
    return one


def gate_X0(out):
    cfg, kind, S = _cfg()
    log = lambda m: print(m, flush=True)
    one = w.pair(out, SRC_TAG, cfg, kind, S, log, control=False, refine=1.0, submodel_dt_frac=1.0 / 64, mapping="layers", elevation=True,
                 profile="discrete", feedback=dict(w.FEEDBACK_1D), archive_iterates=True, checkpoints=True)
    _save(out, SRC_TAG, one)
    return one


def replay_end(out, a, b):
    """The replay's end (prereg §7 deviation 5): the first X0 chunk boundary at or after the latest FIRST-ATTEMPT end of
    the window's rows, so that no compared row's first attempt is clipped by t_end (the registered end t[b] clipped the
    last rows: iterate 0 then differs). Returns (row of the boundary, its time)."""
    t = _x0_times(out)
    t_max = max(t[r - 1] + first_attempt_dt(out, r) for r in range(a, b + 1))
    j = int(np.argmax(t >= t_max - 1e-9))
    return j, float(t[j])


def gate_X1(out):
    for name, (a, b) in WINDOWS.items():
        j, t_end = replay_end(out, a, b)
        one = _replay(out, f"{name}_replay", a, t_end, dict(w.FEEDBACK_1D))
        one["replay"].update(window=[a, b], end_row_x0=j)
        _save(out, f"{name}_replay", one)


def first_attempt_dt(out, row):
    it = load_iterates(os.path.join(out, SRC_TAG))
    for r in it["records"]:
        if int(r["k"]) + 1 == row and int(r["attempt"]) == 0 and int(r["it"]) == 0:
            return float(r["dt"])
    raise KeyError(row)


def span_end(out, row):
    """X3's span end: the first X0 chunk boundary at or after t_start + dt_0 (prereg §7 deviation 2)."""
    t = _x0_times(out)
    t_target = t[row - 1] + first_attempt_dt(out, row)
    j = int(np.argmax(t >= t_target - 1e-9))
    return int(j), float(t[j]), float(t_target)


def gate_X3(out):
    for row in FLAGGED:
        b, t_end, t_target = span_end(out, row)
        one = _replay(out, f"F{row}", row, t_end, dict(w.FEEDBACK_1D, halving="hold_rate"))
        one["replay"].update(span_row_end=b, t_target=t_target, dt_first=first_attempt_dt(out, row))
        _save(out, f"F{row}", one)


def gate_X4(out):
    """X4: the windows on X0's accepted schedule. The schedule is the archived `dt` of each row's retained attempt (Codex
    review finding 4; the landed X4 of 2026-09-30 subtracted timestamps -- prereg §7 deviation 10 -- and is kept as run)."""
    t = _x0_times(out)
    rec0 = load_iterates(os.path.join(out, SRC_TAG))["records"]
    for name, (a, b) in WINDOWS.items():
        sched = schedule_from_records(rec0, range(a, b + 1))
        if abs(sum(sched) - (t[b] - t[a - 1])) > 1e-9:
            raise RuntimeError(f"window {name}: the archived dt do not tile the window ({sum(sched)!r} vs {t[b] - t[a - 1]!r})")
        _replay(out, f"{name}_tight", a, t[b], dict(w.FEEDBACK_1D, **TIGHT), schedule=sched)


# ---- the summary: the readings and the gates ----------------------------------------------------------------------
def _pending(ck):
    return float(sum(ck["removed_prev"].values()))


def evaluate(out, ref_dir=OUT_1D):
    g = dict(prereg="docs/plans/2026-09-30-W4b-1d-diag-iterate-archive-replay-prereg.md", out=out, ref=os.path.join(ref_dir, SRC_TAG))
    x0 = os.path.join(out, SRC_TAG)
    z0 = np.load(os.path.join(x0, "coupled.npz"), allow_pickle=True)
    it0 = load_iterates(x0)
    rec0, sids = it0["records"], it0["sids"]
    log0 = json.loads(str(z0["feedback_log"]))
    fb = it0["feedback"] or {}
    # A1
    g["A1"] = gate_A1(rec0, z0["fb_iters"], z0["fb_resid"], z0["fb_host_restores"], z0["fb_halvings"], z0["fb_flag"], log0, max_iter=int(fb.get("max_iter", 8)))
    # R0
    zr = np.load(os.path.join(ref_dir, SRC_TAG, "coupled.npz"), allow_pickle=True)
    n = min(len(zr["times"]), len(z0["times"]))
    rows = np.arange(1, n)
    g["R0"] = dict(rows=int(n - 1), same_length=bool(len(zr["times"]) == len(z0["times"])), **series_match(zr, z0, rows, rows))
    g["R0"]["pass_"] = bool(g["R0"]["pass_"] and g["R0"]["same_length"])
    # R1
    g["R1"] = {}
    for name, (a, b) in WINDOWS.items():
        wd = os.path.join(out, f"{name}_replay")
        if not os.path.exists(os.path.join(wd, "coupled.npz")):
            g["R1"][name] = dict(pass_=False, missing=True)
            continue
        z1 = np.load(os.path.join(wd, "coupled.npz"), allow_pickle=True)
        rows_ref, rows_new = np.arange(a, b + 1), np.arange(1, b - a + 2)
        sm = series_match(zr, z1, rows_ref, rows_new) if len(z1["times"]) >= b - a + 2 else dict(pass_=False, short=int(len(z1["times"])))
        sm["start_time_equal"] = bool(len(z1["times"]) and z1["times"][0] == zr["times"][a - 1])
        im = iterates_match(rec0, load_iterates(wd)["records"], list(rows_ref), a - 1)
        g["R1"][name] = dict(series=sm, iterates=im, pass_=bool(sm.get("pass_") and sm["start_time_equal"] and im["pass_"]))
    g["R1"]["pass_"] = bool(all(v.get("pass_") for k, v in g["R1"].items() if k != "pass_"))
    # X2
    rows_all = [i for (a, b) in WINDOWS.values() for i in range(a, b + 1)]
    g["X2"] = readings(rec0, sids, rows_all, window_a=list(range(WINDOWS["A"][0], WINDOWS["A"][1] + 1)))
    g["X2"]["archived_histories_classes"] = {str(k): dict(cls=classify(v), sign_changes=sign_changes(v)) for k, v in ARCHIVED_HISTORIES.items()}
    g["X2"]["limiting_kinds"] = {name: window_limiting(rec0, range(a, b + 1)) for name, (a, b) in WINDOWS.items()}   # Codex review finding 4: the fill-limited iterates listed
    # F1
    g["F1"] = {}
    held = 0
    for row in FLAGGED:
        wd = os.path.join(out, f"F{row}")
        if not os.path.exists(os.path.join(wd, "coupled.npz")):
            g["F1"][str(row)] = dict(missing=True)
            continue
        zf = np.load(os.path.join(wd, "coupled.npz"), allow_pickle=True)
        Lf = json.loads(str(zf["coupler_ledger"]))
        b_span, t_end, t_target = span_end(out, row)
        rows_ref = np.arange(row, b_span + 1)
        ck_a, ck_b = _ck(out, row), _ck(out, b_span + 1)
        books0 = window_books(z0, rows_ref, _pending(ck_a), _pending(ck_b))
        rows_f = np.arange(1, len(zf["times"]))
        booksf = window_books(zf, rows_f, Lf["pending0"], Lf["pending"])
        rf = readings(load_iterates(wd)["records"], sids, list(rows_f), flagged=(), window_a=None)["rows"]
        r0 = g["X2"]["rows"].get(str(row)) or readings(rec0, sids, [row], flagged=(), window_a=None)["rows"][str(row)]
        first_flag_f = next((i for i in rows_f if bool(zf["fb_flag"][i])), None)
        resid0 = float(z0["fb_resid"][row])                          # X0's first flagged chunk in the span is the row itself
        residf = None if first_flag_f is None else float(zf["fb_resid"][first_flag_f])
        h = bool(booksf["flagged"] < books0["flagged"] or (residf is not None and residf < resid0))
        held += int(h)
        g["F1"][str(row)] = dict(t_start=float(z0["times"][row - 1]), dt_first=first_attempt_dt(out, row), t_target=t_target, t_end=t_end, span_rows_x0=[int(row), int(b_span)],
                                 x0=dict(books=books0, flagged_final_resid=resid0, attempts=r0["attempts"]),
                                 hold_rate=dict(books=booksf, first_flagged_row=first_flag_f, flagged_final_resid=residf,
                                                rows={k: v["attempts"] for k, v in rf.items()}),
                                 held=h)
    g["F1"]["held_count"] = held
    g["F1"]["prediction_held"] = bool(held >= 2)
    # T1
    g["T1"] = {}
    for name, (a, b) in WINDOWS.items():
        wd = os.path.join(out, f"{name}_tight")
        if not os.path.exists(os.path.join(wd, "coupled.npz")):
            g["T1"][name] = dict(status="MISSING", pass_=False)
            continue
        zt = np.load(os.path.join(wd, "coupled.npz"), allow_pickle=True)
        Lt = json.loads(str(zt["coupler_ledger"]))
        rows_ref = np.arange(a, b + 1)
        books0 = window_books(z0, rows_ref, _pending(_ck(out, a)), _pending(_ck(out, b + 1)))
        rows_t = np.arange(1, len(zt["times"]))
        bookst = window_books(zt, rows_t, Lt["pending0"], Lt["pending"])
        conv = bool(zt["fb_flag"][1:].sum() == 0) and len(rows_t) == len(rows_ref)
        t1 = gate_T1(books0, bookst, conv)
        # Codex review (2026-10-01) finding 1: the books above are the BOOKED LAST-ITERATE trajectories; the registered reference for an
        # unconverged chunk (its minimum-residual iterate, prereg §3 T1) was not implemented -- deviation 7. Read per chunk, no reconstruction.
        t1["reference"] = "booked last iterate of every chunk (the coupler retains the last iterate run)"
        t1["registered_reference"] = "the minimum-residual iterate for an unconverged chunk (prereg §3 T1) -- NOT implemented (prereg §7 deviation 7)"
        t1["reference_matches_registration"] = bool(conv)
        # the linear factor per chunk and segment: |dE dt| / (g r tol_p dt), g = E/(head - far) from X0 where the wall is wet
        rt = records_by_row(load_iterates(wd)["records"], offset=a - 1)
        r0 = records_by_row(rec0)
        rho = {}
        for i in rows_ref:
            if i not in rt or i not in r0:
                continue
            ra, rb = r0[i][max(r0[i])][-1], rt[i][max(rt[i])][-1]
            dE = np.asarray(rb["accepted"]) - np.asarray(ra["accepted"])
            head, far, Ew = np.asarray(z0["seg_head"][i]), np.asarray(z0["seg_psi_far"][i]), np.asarray(z0["seg_wet"][i])
            with np.errstate(divide="ignore", invalid="ignore"):
                gseg = np.where(np.isfinite(head) & (np.abs(head - far) > 1e-12), Ew / (head - far), np.nan)
                denom = np.abs(gseg) * float(z0["fb_resid"][i]) * float(fb.get("tol_p", 2e-4))
                rho_i = np.where(denom > 0, np.abs(dE) / denom, np.nan)
            rho[str(int(i))] = dict(dE_dt_m3=[float(x * ra["dt"]) for x in dE], g=[None if not np.isfinite(x) else float(x) for x in gseg],
                                    rho=[None if not np.isfinite(x) else float(x) for x in rho_i], resid_reg=float(z0["fb_resid"][i]),
                                    resid_tight=float(zt["fb_resid"][i - a + 1]), iters_tight=int(zt["fb_iters"][i - a + 1]), flagged_tight=bool(zt["fb_flag"][i - a + 1]),
                                    dt_x0=float(ra["dt"]), dt_tight=float(rb["dt"]), dt_equal=bool(float(ra["dt"]) == float(rb["dt"])),
                                    min_resid=min_resid_iterate(rt[i][max(rt[i])], TIGHT["tol_p"]))
        unconv = {k: v["min_resid"] for k, v in rho.items() if v["flagged_tight"]}
        g["T1"][name] = dict(**t1, books_x0=books0, books_tight=bookst, per_chunk=rho, iters_tight_mean=float(zt["fb_iters"][1:].mean()), tight=TIGHT,
                             unconverged_min_resid=unconv, dt_from_timestamps=bool(any(not v["dt_equal"] for v in rho.values())))
    g["T1"]["pass_"] = bool(all(v.get("pass_") for k, v in g["T1"].items() if k != "pass_"))
    g["T1"]["status"] = {k: v.get("status") for k, v in g["T1"].items() if k not in ("pass_", "status")}
    # deviation 6: the replays' coupler ledger re-derived with the checkpoint's meters (the archived resid fields are void)
    g["replay_ledger"] = {}
    summ = w.load(out, "W4b1dd") or {}
    for tag, e in summ.items():
        rp = e.get("replay")
        wd = os.path.join(out, tag)
        if not rp or not os.path.exists(os.path.join(wd, "coupled.npz")):
            continue
        zz = np.load(os.path.join(wd, "coupled.npz"), allow_pickle=True)
        Lz, Hz = json.loads(str(zz["coupler_ledger"])), json.loads(str(zz["ledger"]))
        hk = _ck(out, int(rp["row_start"]))["host"]
        g["replay_ledger"][tag] = replay_ledger(Lz, Hz, hk)
    w.dump(out, "W4b1dd_gates", g)
    return g


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gates", default="X0")
    ap.add_argument("--out", default=os.path.expanduser("~/parflow-runs/w4b1dd"))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    for g in a.gates.split(","):
        g = g.strip()
        print(f"=== {g} start {time.strftime('%H:%M:%S')} ===", flush=True)
        if g == "X0":
            gate_X0(a.out)
        elif g == "X1":
            gate_X1(a.out)
        elif g == "X3":
            gate_X3(a.out)
        elif g == "X4":
            gate_X4(a.out)
        elif g in ("X2", "W4b1dd_summary"):
            evaluate(a.out)
        else:
            raise SystemExit(f"unknown gate {g}")
        print(f"=== {g} done {time.strftime('%H:%M:%S')} ===", flush=True)


if __name__ == "__main__":
    main()
