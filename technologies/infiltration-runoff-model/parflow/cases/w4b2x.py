#!/usr/bin/env python3
"""W4b-2x (docs/plans/2026-11-04-W4b-2x-crossed-chunk73-prereg.md; where its §9 and §0-§7 differ, §9 governs): the crossed chunk-73 test.
    Chunk 73 (the first chunk after rain-off) replayed frozen, metered, with three archived inputs crossed at H16''s and H32''s levels:
    S the start pressure (c0072r2a0.out.press.00001.pfb), F the source field (src0073r2.pfb), I the seed (InitialStep) scaled with the
    cap; at MaxStep 0.000127 d (C32) and 6.35e-05 d (C64, half the archived C32 cap; not K''s cap). 16 cells; the four native corners are
    W4b-2m replays (the identity controls).

    B        tests/test_w4b2x.py, test_w4b2m.py, test_w4b2k.py, test_w4b2h.py, test_w4b2j.py (+ the network and cases suites if shared code
             changed)                                                                                      -> W4b2x_B.json
    X        the 16 cells, C32 then C64, under one 10-min launch deadline (§9-8): each staged from its twins, its manifest, hashes and deck
             gated before its launch (§9-4), W4b-2k's bounded launcher, W4b-2k's meter (gates only at C32 S32F32I32, against H32''s
             archive, §9-5), the post-run gates, the per-step sump pond                                       -> W4b2x_X.json
    EX       archive only: completeness fail closed (§9-8), the identity controls by each W reference's final dump, the effects, the
             reading (§3.4, §9-6), the conditional effects, the drain-down, the rowwise contrasts, the ratios across caps (§9-7) -> W4b2x_EX.json
    summary  the predictions, clause by clause (§9-9)                                                      -> W4b2x_gates.json
    review   (Codex's landed review, 2026-11-05; post hoc, archive only, gating nothing) the landed readings re-read; the raw early
             histories and the first capped step; the balance residuals' contrasts; the C32 I32 decks against H32''s booked deck; the
             carry audit of every booked chunk of both twins                                              -> W4b2x_review.json

`replay_db` and `write_db` (W4b-2q), W4b-2k's bounded launcher and meter, and W4b-2m's sources and startup reader are reused by import,
unchanged; `stage_replay`, `w_set` and `_w_meter` are not (§9-5). Read only: ~/parflow-runs/w4b2k/ (H16''s and H32''s run directories and
ledgers) and ~/parflow-runs/w4b2m/ (the W replays and W4b2m_W.json). Every cell directory is fresh; a JSON once written is not rewritten.
`pmset -g batt` is read before B and X, and before and after every replay launch; a battery launch needs --battery-deviation naming a
W4b-2x §8 entry. X refuses unless git HEAD and the run path's status equal B's record (§9-12).

    PARFLOW_DIR=~/parflow/install caffeinate -s -i .venv/bin/python parflow/cases/w4b2x.py --stage X --out ~/parflow-runs/w4b2x
"""
import argparse
import hashlib
import os
import re
import shutil
import subprocess
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "network")))

import pf_logs                                                     # noqa: E402
import w4b2q as q                                                  # noqa: E402
import w4b2i as i                                                  # noqa: E402
import w4b2j as j                                                  # noqa: E402
import w4b2h as h                                                  # noqa: E402
import w4b2k as k                                                  # noqa: E402
import w4b2m as m                                                  # noqa: E402
import w4b1f_loam as fl                                            # noqa: E402

PREREG = "docs/plans/2026-11-04-W4b-2x-crossed-chunk73-prereg.md"
OUT = os.path.expanduser("~/parflow-runs/w4b2x")
SRC_K = k.OUT
SRC_M = m.OUT
CHUNK = 73
LEVELS = (16, 32)
TWINS = {16: "H16p", 32: "H32p"}
CAP_ORDER = ("C32", "C64")
CAPS = dict(C32=0.000127, C64=6.35e-05)                            # §0, §9-2: MaxStep (d); C64 is half the archived C32 cap
SD = {("C32", 16): 2, ("C32", 32): 1, ("C64", 16): 4, ("C64", 32): 2}       # §2: replay_db's step_div for the seed twin's deck
SEED = {("C32", 16): 0.0001025, ("C32", 32): 1.7e-05, ("C64", 16): 5.125e-05, ("C64", 32): 8.5e-06}   # §0's table (d)
CORNERS = {("C32", "S32F32I32"): ("W32", 1), ("C32", "S16F16I16"): ("W16", 2),      # F6: each native corner and its W4b-2m replay
           ("C64", "S32F32I32"): ("W32", 2), ("C64", "S16F16I16"): ("W16", 4)}
GATED = ("C32", "S32F32I32")                                       # §9-5: M-I1 and M-I2 against H32''s archive, this cell only
START_KEY, SOURCE_KEY = "Geom.domain.ICPressure.FileName", "Solver.EvapTrans.FileName"
FIXED = ("fbx.pfb", "fby.pfb", "fbz.pfb", "manning.pfb", "slope_x.pfb", "slope_y.pfb")   # F2: byte-identical in both twins
TOLK = k.TOLK
NROW = 19                                                          # §9-4: the meter region's rows
STOP_D = 0.004066
DRAIN_T = (0.0005, 0.001, 0.002, 0.003, 0.004066)                  # §3.5: elapsed times (d)
X_DEADLINE_S = 10 * 60.0                                           # §9-8: a launch deadline
ID_TOL_L = 1e-9                                                    # §3.2: the identity's end sump pond
G_TOL_L = 1e-12                                                    # §3.3: G = E_S + E_F + E_I + E_SFI
NO_GAP_L = 1e-6                                                    # §3.4, §9-6: 'no diagonal gap'
RATIO_MIN_L = 1e-9                                                 # §9-7, §9-9: a ratio's denominator
SRC_REL = 1e-12                                                    # §8-1: the source reconciliation (dt_vs_evaptranssum)
CLOCK_TOL_D = 1e-9                                                 # §8-1: the clock reaches the stop time (as pf_logs.phase_complete)
TWO_THIRDS, ONE_THIRD = 2.0 / 3.0, 1.0 / 3.0
LITRE = k.LITRE
STAGE_JSON = dict(B="W4b2x_B", X="W4b2x_X", EX="W4b2x_EX", summary="W4b2x_gates", review="W4b2x_review")
RUN_PATH = m.RUN_PATH + ("parflow/cases/w4b2x.py",)
TESTS = ("tests/test_w4b2x.py", "tests/test_w4b2m.py", "tests/test_w4b2k.py", "tests/test_w4b2h.py", "tests/test_w4b2j.py")
EFFECTS = ("E_S", "E_F", "E_I", "E_SF", "E_SI", "E_FI", "E_SFI")
MAINS, INTERACTIONS = ("E_S", "E_F", "E_I"), ("E_SF", "E_SI", "E_FI", "E_SFI")
LEAD = dict(E_S="start-led", E_F="forcing-led", E_I="seed-led")
KEYS8 = tuple((s, f, i_) for s in LEVELS for f in LEVELS for i_ in LEVELS)
FLAGS = ("start_equal", "shapes_ok", "rows_ok", "source_ok", "clock_ok", "dumps_ok")
CHECKS = ("deck", "inputs", "steps", "end_pressure", "pond")


def _clock():
    return time.perf_counter()


def _x(lvl):
    return 1.0 if lvl == 32 else -1.0


_COEF = dict(E_S=lambda s, f, i_: _x(s), E_F=lambda s, f, i_: _x(f), E_I=lambda s, f, i_: _x(i_),
             E_SF=lambda s, f, i_: _x(s) * _x(f), E_SI=lambda s, f, i_: _x(s) * _x(i_), E_FI=lambda s, f, i_: _x(f) * _x(i_),
             E_SFI=lambda s, f, i_: _x(s) * _x(f) * _x(i_))


def _sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


# ==== §0, §2: the cells (pure) ===========================================================================================================
def label(S, F, I_):
    return f"S{S}F{F}I{I_}"


def cells():
    """The 16 cells, C32's eight then C64's (§9-8), each with its registered step divisor, seed and cap."""
    return [dict(cap=cap, S=S, F=F, I=I_, label=label(S, F, I_), sd=SD[(cap, I_)], seed=SEED[(cap, I_)], max_step=CAPS[cap])
            for cap in CAP_ORDER for S in LEVELS for F in LEVELS for I_ in LEVELS]


def input_names(db):
    """The eight PFB inputs a chunk-73 deck names: the start file, the source file and the six fixed inputs."""
    return sorted(set(FIXED) | {db[START_KEY], db[SOURCE_KEY]})


# ==== §3.1, §9-4: the construction and the gates ================================================================================================
def stage_cell(cell, src, name, d):
    """A fresh cell directory: the deck replay_db(D_I, 1, sd)[0] written with write_db (D_I the seed twin's booked deck), the start file
    (and its .dist) from S's twin, the source file from F's twin, the six fixed inputs from I's twin; nothing else (§2, §9-4, §9-5)."""
    if os.path.exists(d):
        raise FileExistsError(f"{d} exists: a cell directory is fresh")
    D_I = pf_logs.read_pfidb(os.path.join(src[cell["I"]], f"{name}.pfidb"))
    new = q.replay_db(D_I, 1.0, float(cell["sd"]))[0]
    plan = [(D_I[START_KEY], cell["S"]), (D_I[SOURCE_KEY], cell["F"])] + [(f, cell["I"]) for f in FIXED]
    missing = [os.path.join(src[lvl], f + suf) for f, lvl in plan for suf in ("", ".dist") if not os.path.isfile(os.path.join(src[lvl], f + suf))]
    if missing:
        raise FileNotFoundError(f"{cell['cap']} {cell['label']}: inputs missing: {missing}")
    os.makedirs(d)
    staged, origin = [], {}
    for f, lvl in plan:
        for suf in ("", ".dist"):
            shutil.copy2(os.path.join(src[lvl], f + suf), os.path.join(d, f + suf))
            staged.append(f + suf)
            origin[f + suf] = lvl
    q.write_db(os.path.join(d, f"{name}.pfidb"), new)
    return dict(db=new, staged=staged, origin=origin)


def deck_gate(rep, D_I, cell):
    """§3.1: the cell's deck equals replay_db(D_I, 1, sd)'s as a key set; its MaxStep is the registered cap and its InitialStep the
    registered seed; ResidualTol unchanged; it names exactly the eight inputs."""
    rep, D_I = dict(rep or {}), dict(D_I or {})
    try:
        exp, ch = q.replay_db(D_I, 1.0, float(cell["sd"]))
    except (KeyError, ValueError, TypeError) as err:
        return dict(pass_=False, why=[f"replay_db: {err!r}"], changed=None)
    why = []
    if rep != exp:
        why.append(f"the deck differs from replay_db(D_I, 1, {cell['sd']})'s in {sorted(x for x in set(rep) | set(exp) if rep.get(x) != exp.get(x))[:10]}")
    if k._f(rep.get("TimeStep.MaxStep")) != CAPS[cell["cap"]]:
        why.append(f"MaxStep {rep.get('TimeStep.MaxStep')!r} is not the cap {CAPS[cell['cap']]!r}")
    if k._f(rep.get("TimeStep.InitialStep")) != SEED[(cell["cap"], cell["I"])]:
        why.append(f"InitialStep {rep.get('TimeStep.InitialStep')!r} is not the registered seed {SEED[(cell['cap'], cell['I'])]!r}")
    if TOLK in ch or rep.get(TOLK) != D_I.get(TOLK):
        why.append("ResidualTol changed")
    if rep.get(START_KEY) is None or rep.get(SOURCE_KEY) is None or sorted(q.staged_inputs(rep)) != input_names(rep):
        why.append(f"the deck names {sorted(q.staged_inputs(rep))}, not the eight inputs")
    return dict(pass_=not why, why=why, changed=sorted(ch))


def references(src, names):
    """§9-4: each twin's archived sha256 for every input and its .dist (the independently selected references)."""
    out = {}
    for lvl in LEVELS:
        out[lvl] = {}
        for f in names:
            for suf in ("", ".dist"):
                p = os.path.join(src[lvl], f + suf)
                out[lvl][f + suf] = _sha(p) if os.path.isfile(p) else None
    return out


def input_gate(cell, d, name, refs):
    """§9-4 before the launch: the staged files are exactly the deck and the eight inputs with their .dist; the start file's sha256 equals
    S's twin's, the source file's F's, each fixed input's both twins'."""
    try:
        db = pf_logs.read_pfidb(os.path.join(d, f"{name}.pfidb"))
        start, source = db[START_KEY], db[SOURCE_KEY]
    except (OSError, ValueError, KeyError, IndexError) as err:
        return dict(pass_=False, why=[f"the deck is not read: {err!r}"], manifest=None)
    names = input_names(db)
    why = []
    if sorted(q.staged_inputs(db)) != names:
        why.append(f"the deck names {sorted(q.staged_inputs(db))}")
    expect = {f"{name}.pfidb"} | {f + suf for f in names for suf in ("", ".dist")}
    listing = set(os.listdir(d))
    if listing != expect:
        why.append(f"the staged files: extra {sorted(listing - expect)}, missing {sorted(expect - listing)}")
    man = {}
    for f in names:
        role, lvls = (("S", [cell["S"]]) if f == start else (("F", [cell["F"]]) if f == source else ("fixed", list(LEVELS))))
        for suf in ("", ".dist"):
            fn = f + suf
            p = os.path.join(d, fn)
            sha = _sha(p) if os.path.isfile(p) else None
            ref = [((refs or {}).get(lvl) or {}).get(fn) for lvl in lvls]
            man[fn] = dict(role=role, sha256=sha, twins=lvls)
            if sha is None or any(x != sha for x in ref):
                why.append(f"{fn} ({role}): not the sha256 of the {'/'.join(str(x) for x in lvls)} twin")
    return dict(pass_=not why, why=why, manifest=man)


def cell_gates(c, src, name, d, refs):
    D_I = pf_logs.read_pfidb(os.path.join(src[c["I"]], f"{name}.pfidb"))
    rep = pf_logs.read_pfidb(os.path.join(d, f"{name}.pfidb"))
    return deck_gate(rep, D_I, c), input_gate(c, d, name, refs)


def dumps(d, name, n):
    """§9-8 (4): the pressure and saturation dumps 0 to n, every one present."""
    miss = [f"{kind}.{s_:05d}" for s_ in range(int(n) + 1) for kind in ("press", "satur")
            if not os.path.isfile(os.path.join(d, f"{name}.out.{kind}.{s_:05d}.pfb"))]
    return dict(ok=not miss, missing=miss[:20], n=int(n))


def post_gate(d, name, fields, mm, s_array, g, reg):
    """§9-4 after the run: press.00000 equals the selected S array exactly; the start and end arrays have the domain's shape and are
    finite; the end row quantities present and finite; the applied source reconciled with the staged field and the step durations
    (dt_vs_evaptranssum <= 1e-12, §8-1); and (§9-8 (4)) the reconstructed clock reaches the stop time and the dumps cover 0..N."""
    fields, mm = dict(fields or {}), dict(mm or {})
    shape = tuple(int(x) for x in g["shape"])
    out, why = {x: False for x in FLAGS}, []
    p0 = None
    try:
        p0 = q._pfb(os.path.join(d, f"{name}.out.press.00000.pfb"))
        out["start_equal"] = bool(s_array is not None and p0.shape == np.shape(s_array) and np.array_equal(p0, np.asarray(s_array, float)))
    except Exception as err:                                       # noqa: BLE001 -- recorded; the gate fails closed
        why.append(f"press.00000: {err!r}")
    arrs = (p0, mm.get("end_press"), mm.get("end_satur"))
    out["shapes_ok"] = all(a is not None and tuple(np.shape(a)) == shape and bool(np.isfinite(np.asarray(a, float)).all()) for a in arrs)
    end = fields.get("end") or {}
    out["rows_ok"] = all(r_ is not None and len(r_) == int(reg["nrow"]) and bool(np.isfinite(np.asarray(r_, float)).all())
                         for r_ in (end.get("R_pond"), end.get("R_storage")))
    dv = fields.get("dt_vs_evaptranssum")
    out["source_ok"] = bool(dv is not None and np.isfinite(float(dv)) and float(dv) <= SRC_REL)
    t = mm.get("t")
    t = [] if t is None else [float(x) for x in t]
    out["t_end_d"] = t[-1] if t else None
    try:
        stop = float(pf_logs.read_pfidb(os.path.join(d, f"{name}.pfidb"))["TimingInfo.StopTime"])
        out["clock_ok"] = bool(fields.get("seq_ok") and t and t[-1] >= stop - CLOCK_TOL_D)
    except Exception as err:                                       # noqa: BLE001 -- recorded; the gate fails closed
        why.append(f"the stop time: {err!r}")
    dm = dumps(d, name, mm.get("n") or 0)
    out["dumps_ok"], out["dumps_missing"] = dm["ok"], dm["missing"]
    out["why"] = why + [f"{x} fails" for x in FLAGS if not out[x]]
    out["pass_"] = all(out[x] for x in FLAGS)
    return out


# ==== the meter and the per-step pond (§9-5, §9-7) ==============================================================================================
def meter_cell(d, name, c, src, rows, g, reg):
    """§9-5: W4b-2k's meter with gates (M-I1, M-I2) only at C32's S32F32I32, against H32''s archive; every other cell gates=False,
    booked=False. tables_equal (against the deck's twin) is descriptive only."""
    gated = (c["cap"], c["label"]) == GATED
    lvl = 32 if gated else c["I"]
    return k._meter_chunk(d, name, g, reg, src[lvl], rows[lvl], CHUNK, gated, False)


def trajectory(d, name, g, reg, n):
    """§3.5, §9-7: the sump pond per row after every accepted step from the per-step dumps (frame 0 the start), as the meter's end
    quantities (W4b-2q's _end_quantities); the rowwise storage at the start."""
    b = os.path.join(d, f"{name}.out")
    tot, rows, st0 = [], [], None
    for s_ in range(int(n) + 1):
        e = q._end_quantities(g, reg, q._pfb(f"{b}.press.{s_:05d}.pfb"), q._pfb(f"{b}.satur.{s_:05d}.pfb"))
        rp = np.asarray(e["R_pond"], float) / LITRE
        rows.append([float(x) for x in rp])
        tot.append(float(rp.sum()))
        if s_ == 0:
            st0 = [float(x) / LITRE for x in e["R_storage"]]
    return dict(pond_L=tot, rows_L=rows, pond0_rows_L=(rows[0] if rows else None), storage0_rows_L=st0)


def removal_rows(d, name, g, reg):
    """§9-3: the imposed removal on each row's sump top cell over the chunk (L): the staged source field there x the nominal cell volume
    (as the meter's evaptranssum check) x the chunk's duration. Read from the staged directory."""
    db = pf_logs.read_pfidb(os.path.join(d, f"{name}.pfidb"))
    et = q._pfb(os.path.join(d, db[SOURCE_KEY]))
    T = float(db["TimingInfo.StopTime"]) - float(db.get("TimingInfo.StartTime", 0.0))
    top, out = reg["top"], np.zeros(int(reg["nrow"]))
    for j_, i_ in reg["tops"]:
        out[int(reg["rowmap"][top, j_, i_])] += float(et[top, j_, i_]) * g["dx"] * g["dy"] * g["dz_nom"] * T
    return [float(x) / LITRE for x in out]


def drying(rows_L):
    """§9-3: each sump row whose pond is positive at the start and zero at some later frame, with the first such frame."""
    if not rows_L:
        return []
    out = []
    for r_ in range(len(rows_L[0])):
        if rows_L[0][r_] > 0.0:
            s_ = next((s for s in range(1, len(rows_L)) if rows_L[s][r_] == 0.0), None)
            if s_ is not None:
                out.append(dict(row=r_, frame=s_))
    return out


def _cell_fields(fields):
    f = dict(fields or {})
    end = f.get("end") or {}
    rp, rs = end.get("R_pond"), end.get("R_storage")
    rec = {x: f.get(x) for x in ("steps", "seq_ok", "failures", "dt_vs_evaptranssum", "totals", "resid_ss_meter", "c_R", "tables_equal", "norms",
                                 "I1", "I2", "rows", "closures_error")}
    rec["pond_rows_end_L"] = None if rp is None else [float(x) / LITRE for x in rp]
    rec["storage_rows_end_L"] = None if rs is None else [float(x) / LITRE for x in rs]
    tot = float(np.sum(rp)) if rp is not None and len(rp) else None
    rec["pond_L"] = (tot / LITRE) if tot is not None and np.isfinite(tot) else None             # Σ R_pond: the primary response
    rec["pond_domain_L"] = (float(end["pond"]) / LITRE) if end.get("pond") is not None else None
    rec["storage_L"] = (float(end["storage"]) / LITRE) if end.get("storage") is not None else None
    return rec


def _deck_of(d, name):
    return pf_logs.read_pfidb(os.path.join(d, f"{name}.pfidb"))


# ==== X: the loop (§9-8, §9-12) ==========================================================================================================
def launcher_facts(name):
    """§9-12: the command, PARFLOW_DIR, the executables and their sha256 as W4b-2k's launcher resolves them, the child's thread variables."""
    cmd, env = k._replay_cmd(name)
    pf = env["PARFLOW_DIR"]
    exe = {}
    for key, p in (("run", os.path.join(pf, "bin", "run")), ("parflow", os.path.join(pf, "bin", "parflow"))):
        exe[key], exe[f"{key}_sha256"] = p, (_sha(p) if os.path.isfile(p) else None)
    return dict(cmd=cmd, parflow_dir=pf, exe=exe, env={x: env.get(x) for x in h.THREAD_ENV})


def _head():
    return h._git("rev-parse", "HEAD").strip()


def _now():
    return time.strftime("%Y-%m-%dT%H:%M:%S")


def x_run(out, cells_, src, name, rows, g, reg, refs, s_arrays, deadline, clock=None, deviation=None, log=print):
    """§9-8: the cells in order under one launch deadline. Each is staged and gated before its launch (a failed gate: not launched,
    'incomplete (D)'); the clock is read before the power read, again just before each launch (after the power and provenance reads; review
    2026-11-05 §9), and after each meter; the power before and after each launch. No cell
    launches after the deadline, a battery reading without a deviation, or a child capped by the deadline; every cell keeps a record."""
    clock = clock or _clock
    recs, info = [], dict(deadline=float(deadline), deadline_hit=False, power_stop=False, errors=[], n_launched=0)
    stop = None
    t0 = time.perf_counter()
    for c in cells_:
        d = os.path.join(out, c["cap"], c["label"])
        rec = dict(c, name=name, dir=d, launched=False)
        recs.append(rec)
        if stop is not None:
            rec["why"] = f"not launched ({stop})"
            continue
        try:
            stage_cell(c, src, name, d)
            rec["deck_gate"], rec["input_gate"] = cell_gates(c, src, name, d, refs)
        except Exception as err:                                   # noqa: BLE001 -- recorded; the next cell is tried
            rec["why"] = f"staging: {err!r}"
            info["errors"].append(f"{c['cap']} {c['label']} staging: {err!r}")
            continue
        if not (rec["deck_gate"].get("pass_") and rec["input_gate"].get("pass_")):
            rec["why"] = "incomplete (D)"
            log(f"    {c['cap']} {c['label']}: not launched, incomplete (D): {(rec['deck_gate'].get('why') or []) + (rec['input_gate'].get('why') or [])}")
            continue
        rem = float(deadline) - float(clock())
        if rem <= 0.0:
            rec["why"] = "not launched (deadline)"
            info["deadline_hit"], stop = True, "deadline"
            continue
        pw = power()
        if pw.get("source") != "AC" and not deviation:
            rec["why"], rec["launch"] = "not launched (power: not on AC and no §8 deviation)", dict(power_before=pw)
            info["power_stop"], stop = True, "power"
            continue
        facts, head = launcher_facts(name), _head()
        rem = float(deadline) - float(clock())                     # review 2026-11-05 §9: read again after the power and provenance reads
        if rem <= 0.0:
            rec["why"], rec["launch"] = "not launched (deadline)", dict(power_before=dict(pw, deviation=deviation))
            info["deadline_hit"], stop = True, "deadline"
            continue
        limit = min(k.CHILD_CAP_S, rem)
        launch = dict(facts, power_before=dict(pw, deviation=deviation), git_head=head, started_at=_now(), limit_s=limit,
                      deadline_left_s=rem, before_deadline=bool(rem > 0.0))
        rec.update(launched=True, launch=launch)
        info["n_launched"] += 1
        t1 = time.perf_counter()
        try:
            rr = k.run_replay_bounded(d, name, limit)
        except Exception as err:                                   # noqa: BLE001 -- recorded; the next cell is tried
            launch.update(power_after=power(), ended_at=_now(), duration_s=time.perf_counter() - t1)
            rec["why"] = f"launch: {err!r}"
            info["errors"].append(f"{c['cap']} {c['label']} launch: {err!r}")
            continue
        launch.update(power_after=power(), ended_at=_now(), duration_s=time.perf_counter() - t1)
        rec.update(rc=rr.get("rc"), capped=rr.get("capped"), run_complete=rr.get("complete"), wall_s=rr.get("wall_s"), limit_s=limit)
        if not rr.get("complete"):
            at_deadline = bool(rr.get("capped") and limit < k.CHILD_CAP_S)
            rec["why"] = "deadline" if at_deadline else "not complete"
            log(f"    {c['cap']} {c['label']}: not complete (rc {rr.get('rc')}, capped {rr.get('capped')})")
            if at_deadline:
                info["deadline_hit"], stop = True, "deadline"
            continue
        try:
            fields, mm = meter_cell(d, name, c, src, rows, g, reg)
            rec.update(_cell_fields(fields))
            rec["post"] = post_gate(d, name, fields, mm, s_arrays[c["S"]], g, reg)
            tr = trajectory(d, name, g, reg, int(mm["n"]))
            rec["traj"] = dict(t=[0.0] + [float(x) for x in mm["t"]], pond_L=tr["pond_L"], rows_L=tr["rows_L"])
            rec.update(pond_rows_start_L=tr["pond0_rows_L"], storage_rows_start_L=tr["storage0_rows_L"], drying=drying(tr["rows_L"]))
            rm = removal_rows(d, name, g, reg)
            rec["removal_rows_L"] = rm
            rec["start_pond_plus_removal_L"] = [float(a) + float(b) for a, b in zip(tr["pond0_rows_L"], rm)]
            rec["startup"] = m.startup(rec.get("rows") or [], _deck_of(d, name))
            rec["meter_error"] = None
        except Exception as err:                                   # noqa: BLE001 -- recorded; the cell is incomplete
            rec["meter_error"] = repr(err)
            rec["why"] = f"meter: {err!r}"
            info["errors"].append(f"{c['cap']} {c['label']} meter: {err!r}")
        log(f"    {c['cap']} {c['label']}: pond {rec.get('pond_L')} L, {rec.get('steps')} steps, norms {(rec.get('norms') or {}).get('state')}, "
            f"post {(rec.get('post') or {}).get('pass_')}, meter error {rec.get('meter_error')}, {float(rr.get('wall_s') or 0.0):.1f} s")
        over = float(clock()) - float(deadline)
        if over > 0.0:
            rec["over_deadline_s"] = over
            info["deadline_hit"], stop = True, "deadline"
    info["wall_s"] = time.perf_counter() - t0
    return recs, info


# ==== §9-8: completeness, fail closed (pure) ===========================================================================================================
def _finite(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and bool(np.isfinite(x))


def _finite_list(x, n):
    return isinstance(x, (list, tuple)) and len(x) == n and all(_finite(v) for v in x)


def cell_complete(rec):
    """Predicates 2-8 of §9-8 on one cell's record (predicate 1, the factor tuple, is cap_check's): (ok, why)."""
    r_ = rec or {}
    p = r_.get("post") or {}
    why = []
    if not ((r_.get("deck_gate") or {}).get("pass_") is True and (r_.get("input_gate") or {}).get("pass_") is True):
        why.append("2: the deck or input gate (D)")
    if not (p.get("start_equal") is True and p.get("shapes_ok") is True and p.get("source_ok") is True):
        why.append("2: the post-run gates (press.00000, the shapes, the source reconciliation)")
    if not (r_.get("rc") == 0 and r_.get("capped") is False and r_.get("run_complete") is True):
        why.append("3: the child (return code, cap, stop time)")
    if not (p.get("clock_ok") is True and p.get("dumps_ok") is True):
        why.append("4: the clock or the dumps")
    if "meter_error" not in r_ or r_["meter_error"] is not None:
        why.append(f"5: the meter ({r_.get('meter_error', 'not run')})")
    if (r_.get("norms") or {}).get("state") != "pass":
        why.append(f"6: the norm gate ({(r_.get('norms') or {}).get('state')})")
    if not (_finite(r_.get("pond_L")) and _finite_list(r_.get("pond_rows_end_L"), NROW) and _finite_list(r_.get("storage_rows_end_L"), NROW)
            and p.get("rows_ok") is True):
        why.append("7: the end sump pond or the 19 row quantities")
    if not (r_.get("launched") is True and (r_.get("launch") or {}).get("before_deadline") is True):
        why.append("8: launched before the deadline")
    return (not why), why


def cap_check(recs, cap):
    """§9-8 (1): the cap's records against its 8 expected cells: each tuple one of them, recorded once, its labels and registered values
    consistent. A duplicated, mislabelled or unexpected record is not read."""
    exp = {c["label"]: c for c in cells() if c["cap"] == cap}
    mine = [r_ for r_ in (recs or []) if (r_ or {}).get("cap") == cap]
    count = {}
    for r_ in mine:
        count[r_.get("label")] = count.get(r_.get("label"), 0) + 1
    by, why = {}, []
    for r_ in mine:
        lab = r_.get("label")
        c = exp.get(lab)
        if c is None:
            why.append(f"{cap} {lab}: not one of the 16 expected cells")
            continue
        if count[lab] > 1:
            continue
        bad = [x for x in ("S", "F", "I", "sd", "seed", "max_step") if r_.get(x) != c[x]]
        if bad:
            why.append(f"{cap} {lab}: mislabelled ({bad})")
            continue
        by[lab] = r_
    why += [f"{cap} {lab}: recorded {n} times" for lab, n in count.items() if n > 1 and lab in exp]
    why += [f"{cap} {lab}: missing" for lab in exp if count.get(lab, 0) == 0]
    return dict(by_label=by, why=why)


def cap_status(recs, cap, idents):
    """§9-8: a cap is complete when its 8 distinct cells are complete and its two identity controls hold."""
    chk = cap_check(recs, cap)
    why, comp = list(chk["why"]), {}
    for c in cells():
        if c["cap"] != cap:
            continue
        r_ = chk["by_label"].get(c["label"])
        comp[c["label"]] = cell_complete(r_) if r_ is not None else (False, ["not read"])
        if r_ is not None and not comp[c["label"]][0]:
            why.append(f"{cap} {c['label']}: incomplete ({'; '.join(comp[c['label']][1])})")
    for (cp, lab) in CORNERS:
        if cp == cap and ((idents or {}).get(f"{cp} {lab}") or {}).get("pass_") is not True:
            why.append(f"{cap} {lab}: the identity control does not hold")
    return dict(complete=not why, why=why, cells={lab: dict(complete=v[0], why=v[1]) for lab, v in comp.items()}, by_label=chk["by_label"])


# ==== §3.2, §9-5: the identity controls ==================================================================================================
def ref_facts(d, name):
    """A replay directory's deck, input hashes (each named input and its .dist), step table, and its final dump: index N = the number of
    accepted steps (not 00001; §9-5)."""
    db = pf_logs.read_pfidb(os.path.join(d, f"{name}.pfidb"))
    inputs = {}
    for f in q.staged_inputs(db):
        for suf in ("", ".dist"):
            p = os.path.join(d, f + suf)
            inputs[f + suf] = _sha(p) if os.path.isfile(p) else None
    rows = [list(x) for x in q.log_rows(os.path.join(d, f"{name}.out.log"))]
    n = len(rows)
    return dict(deck=db, inputs=inputs, rows=rows, n=n, end_press=q._pfb(os.path.join(d, f"{name}.out.press.{n:05d}.pfb")))


def identity(cf, rf, pond_c, pond_r, gated=False, I1=None, I2=None):
    """§3.2: a native corner against its W4b-2m replay: the same deck keys, input files, step table, end pressure (exactly), end sump
    pond within 1e-9 L; at C32's S32F32I32 also M-I1 and M-I2. One clause each (P2)."""
    cl = dict(deck=bool(cf["deck"] == rf["deck"]), inputs=bool(cf["inputs"] == rf["inputs"]),
              steps=bool([list(x) for x in cf["rows"]] == [list(x) for x in rf["rows"]]))
    a, b = cf.get("end_press"), rf.get("end_press")
    cl["end_pressure"] = None if a is None or b is None else bool(np.shape(a) == np.shape(b) and np.array_equal(np.asarray(a, float), np.asarray(b, float)))
    cl["pond"] = None if pond_c is None or pond_r is None else bool(abs(float(pond_c) - float(pond_r)) <= ID_TOL_L)
    if gated:
        cl["M-I1"] = None if I1 is None else bool(I1.get("pass_"))
        cl["M-I2"] = None if I2 is None else bool(I2.get("pass_"))
    return dict(clauses=cl, pass_=k._all(cl))


# ==== §3.3, §3.4, §9-6: the effects and the reading (pure) ===============================================================================================
def effects(y):
    """The seven ±1 contrasts E_X = (1/4) Σ x_X y over the cap's 8 cells; G = y(S32F32I32) - y(S16F16I16) and its check against
    E_S + E_F + E_I + E_SFI (1e-12 L); the four terms that sum to G, the signed shares; each factor's four conditional effects (its
    change at each fixed level of the other two) and any sign reversal against its average. None unless all eight are finite."""
    try:
        v = {kk: float(y[kk]) for kk in KEYS8}
    except (KeyError, TypeError, ValueError):
        return None
    if not all(np.isfinite(x) for x in v.values()):
        return None
    e = {x: 0.25 * sum(fn(*kk) * v[kk] for kk in KEYS8) for x, fn in _COEF.items()}
    G = v[(32, 32, 32)] - v[(16, 16, 16)]
    s4 = e["E_S"] + e["E_F"] + e["E_I"] + e["E_SFI"]
    cond = dict(E_S={f"F{f}I{i_}": v[(32, f, i_)] - v[(16, f, i_)] for f in LEVELS for i_ in LEVELS},
                E_F={f"S{s}I{i_}": v[(s, 32, i_)] - v[(s, 16, i_)] for s in LEVELS for i_ in LEVELS},
                E_I={f"S{s}F{f}": v[(s, f, 32)] - v[(s, f, 16)] for s in LEVELS for f in LEVELS})
    return dict(e, G=G, sum4=s4, g_ok=bool(abs(G - s4) <= G_TOL_L), terms={x: e[x] for x in ("E_S", "E_F", "E_I", "E_SFI")},
                shares={x: (e[x] / G if G != 0.0 else None) for x in EFFECTS}, conditional=cond,
                sign_reversal={x: any(cv * e[x] < 0.0 for cv in cond[x].values()) for x in MAINS})


def reading_of(eff):
    """§3.4 in its order on unrounded values: 'no diagonal gap' (g < 1e-6 L); X-led (E_X has G's sign and |E_X| >= (2/3) g, each other
    main effect and each interaction <= (1/3) g, inclusive); 'interacting' (an interaction > g/3); else 'shared'. X-led means average
    main-effect leadership under this screen (§9-6)."""
    G = float(eff["G"])
    g = abs(G)
    if g < NO_GAP_L:
        return "no diagonal gap"
    hi, lo = TWO_THIRDS * g, ONE_THIRD * g
    for X in MAINS:
        e = float(eff[X])
        if (e * G > 0.0 and abs(e) >= hi and all(abs(float(eff[o])) <= lo for o in MAINS if o != X)
                and all(abs(float(eff[x])) <= lo for x in INTERACTIONS)):
            return LEAD[X]
    if any(abs(float(eff[x])) > lo for x in INTERACTIONS):
        return "interacting"
    return "shared"


def cap_reading(complete, eff):
    if not complete or eff is None or not eff.get("g_ok"):
        return "incomplete"
    return reading_of(eff)


# ==== §3.5, §9-7: the reported quantities (pure) ===========================================================================================
def at_times(t, y, times):
    """A cell's pond interpolated linearly onto the common elapsed times: read only when its times start at the replay's zero (frame 0),
    increase strictly and bracket the time; never extrapolated."""
    t, y = [float(x) for x in t], [float(x) for x in y]
    ok = bool(len(t) >= 2 and len(t) == len(y) and t[0] == 0.0 and all(b > a for a, b in zip(t[:-1], t[1:])) and bool(np.isfinite(t + y).all()))
    return [float(np.interp(tau, t, y)) if (ok and t[0] <= tau <= t[-1]) else None for tau in times]


def drain_contrasts(traj, times=DRAIN_T):
    """For each main effect, the difference of its level means at each common time, after each cell is interpolated (§9-7); unread at a
    time any cell does not read."""
    at = {kk: (at_times(*traj[kk], times) if kk in traj else [None] * len(times)) for kk in KEYS8}
    out = dict(times_d=list(times))
    for X, ix in (("E_S", 0), ("E_F", 1), ("E_I", 2)):
        vals = []
        for n_ in range(len(times)):
            col = {kk: at[kk][n_] for kk in KEYS8}
            if any(v is None for v in col.values()):
                vals.append(None)
                continue
            vals.append(float(np.mean([v for kk, v in col.items() if kk[ix] == 32]) - np.mean([v for kk, v in col.items() if kk[ix] == 16])))
        out[X] = vals
    return out


def row_contrasts(rows):
    """§9-7: each contrast per row of the end sump pond, its total, and the rows whose contrast has the opposite sign to the total."""
    arr = {kk: np.asarray(rows[kk], float) for kk in KEYS8}
    out = {}
    for x, fn in _COEF.items():
        c = 0.25 * sum(fn(*kk) * arr[kk] for kk in KEYS8)
        tot = float(c.sum())
        out[x] = dict(rows=[float(v) for v in c], total=tot, opposite=[int(r_) for r_ in range(len(c)) if c[r_] * tot < 0.0])
    return out


def ratios(e32, e64):
    """§9-7: each effect (and G) at C64 over C32, signed; unread when the denominator is below 1e-9 L; a sign change reported."""
    out = {}
    for x in EFFECTS + ("G",):
        a, b = (e32 or {}).get(x), (e64 or {}).get(x)
        if a is None or b is None or abs(float(a)) < RATIO_MIN_L:
            out[x] = dict(ratio=None, read=False, sign_change=None)
            continue
        r_ = float(b) / float(a)
        out[x] = dict(ratio=r_, read=True, sign_change=bool(r_ < 0.0))
    return out


def p8_ratio(e32, e64):
    """P8's magnitude ratio |E_I at C64| / |E_I at C32|, or None when the denominator is below 1e-9 L."""
    a, b = (e32 or {}).get("E_I"), (e64 or {}).get("E_I")
    if a is None or b is None or abs(float(a)) < RATIO_MIN_L:
        return None
    return abs(float(b)) / abs(float(a))


# ==== §3.7, §9-9: the predictions (pure) ===============================================================================================
ORDER = ["P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8"]
CLAIMS = dict(P1="B passes on its first reading",
              P2="all four identity controls hold (deck, inputs, step table, end pressure, pond; M-I1 and M-I2 at C32's S32F32I32)",
              P3="C32 reads 'seed-led'",
              P4="E_I at C32 in [+0.020, +0.040] L",
              P5="at C32, |E_S| <= 0.008 L and |E_F| <= 0.002 L",
              P6="at C32, every interaction has magnitude <= 0.006 L",
              P7="C64 reads 'seed-led'",
              P8="|E_I at C64| / |E_I at C32| in [0.2, 0.6]")


def score_predictions(B, EX):
    """Clause by clause (W4b-2k §9-6, §9-9): a miss if any clause is a readable miss, a hit if every clause is a readable hit, else not
    scoreable. Missing or invalid evidence makes a clause unread."""
    C = {p: {} for p in ORDER}
    ap = (B or {}).get("all_pass")
    C["P1"]["B"] = ap if isinstance(ap, bool) else None            # review 2026-11-05 §10: no readable pass flag is unread, not a miss
    EX = EX or {}
    ids = EX.get("identity") or {}
    for (cap, lab) in CORNERS:
        cl = (ids.get(f"{cap} {lab}") or {}).get("clauses") or {}
        for x in CHECKS + (("M-I1", "M-I2") if (cap, lab) == GATED else ()):
            v = cl.get(x)
            C["P2"][f"{cap} {lab} {x}"] = None if v is None else bool(v)
    caps = EX.get("caps") or {}
    c32, c64 = caps.get("C32") or {}, caps.get("C64") or {}
    C["P3"]["seed-led at C32"] = (c32.get("state") == "seed-led") if c32.get("complete") is True else None
    C["P7"]["seed-led at C64"] = (c64.get("state") == "seed-led") if c64.get("complete") is True else None
    e32 = c32.get("effects") if c32.get("effects_valid") is True else None
    e64 = c64.get("effects") if c64.get("effects_valid") is True else None
    rd = lambda e, x: None if e is None or e.get(x) is None else float(e[x])
    v = rd(e32, "E_I")
    C["P4"]["E_I in [0.020, 0.040]"] = None if v is None else bool(0.020 <= v <= 0.040)
    for x, lim in (("E_S", 0.008), ("E_F", 0.002)):
        v = rd(e32, x)
        C["P5"][f"|{x}| <= {lim}"] = None if v is None else bool(abs(v) <= lim)
    for x in INTERACTIONS:
        v = rd(e32, x)
        C["P6"][f"|{x}| <= 0.006"] = None if v is None else bool(abs(v) <= 0.006)
    r_ = p8_ratio(e32, e64) if (e32 is not None and e64 is not None) else None
    C["P8"]["|E_I C64| / |E_I C32| in [0.2, 0.6]"] = None if r_ is None else bool(0.2 <= r_ <= 0.6)
    return {p: dict(claim=CLAIMS[p], hit=k._all(C[p]), clauses=C[p]) for p in ORDER}


# ==== the review diagnostics (Codex's landed review 2026-11-05; post hoc, archive only, gating nothing) ==================================
REVIEW = "validation/sanity/W4b-2x_critical_review__2026-11-05.md (untracked)"
EARLY_T_D = 0.001                     # review §4: the raw accepted states up to the drain-down's second time (and the first one after it)
REL_EQ = 1e-6                         # the logs print 7 significant digits: equal steps within this relative tolerance


def retry_of(name):
    """(ladder rung, dump retry) from a booked chunk's name: c<k>[r<rej>]a<rung>[d<m>]."""
    mt = re.search(r"a(\d+)(?:d(\d+))?$", name)
    return (int(mt.group(1)), int(mt.group(2) or 0)) if mt else (None, None)


def carry_seed(prev_last, dt, cap, attempt, dump_m):
    """The written InitialStep under the host's rules (`parflow_host.py` run_chunk, ladder_settings, build_host_run): the previous booked
    chunk's last accepted step (the first chunk: dt / 5), clamped to the chunk and to the cap (M41'), divided by the rung's step divisor,
    x 0.8 per dump retry, rounded to the base unit and never below it."""
    ph = k.ph
    c = float(dt) / 5.0 if prev_last is None else float(prev_last)
    c = min(c, float(dt), float(cap))
    d0 = ph.rnd(c / ph.LADDER[int(attempt)].get("dt_div", 1.0))
    return ph.rnd(max(ph.rnd(d0 * 0.8 ** int(dump_m)), ph.BASE))


def chunk_audit(steps, db, stop):
    """One chunk's clock from its accepted steps [(t, dt)] and deck: the seed and the cap, the first and last steps, the last step before
    the last ('last full'), whether the seed and the first step are at the cap, whether the last step is shorter than the controller's
    next proposal (min(previous x growth, cap)), whether the clock ends at the stop time (1e-9 d), and the first step at the cap."""
    seed, cap = float(db["TimeStep.InitialStep"]), float(db["TimeStep.MaxStep"])
    gf = float(db.get("TimeStep.GrowthFactor", 1.3))
    t, d = [float(x) for x, _ in steps], [float(y) for _, y in steps]
    eq = lambda a, b: abs(a - b) <= REL_EQ * max(abs(a), abs(b))
    n = len(d)
    prop = min((d[-2] if n >= 2 else seed) * gf, cap) if n else None
    fc = next((x for x in range(n) if eq(d[x], cap)), None)
    return dict(seed_d=seed, cap_d=cap, growth=gf, n=n, first_d=(d[0] if n else None), last_d=(d[-1] if n else None),
                last_full_d=(d[-2] if n >= 2 else None), seed_eq_cap=bool(eq(seed, cap)), first_eq_cap=bool(n and eq(d[0], cap)),
                proposal_last_d=prop, shortened=bool(n and d[-1] < prop * (1.0 - REL_EQ)),
                ends_at_stop=bool(n and abs(t[-1] - float(stop)) <= CLOCK_TOL_D),
                first_capped=(None if fc is None else dict(step=fc + 1, begin_d=(t[fc - 1] if fc else 0.0), end_d=t[fc])))


def carry_audit(wd):
    """Review §7: every booked chunk of a coupled run directory (read only): its clock (chunk_audit) and its written seed against the carry
    rule applied to the previous booked chunk's log."""
    _z, rows = q._ledger_rows(wd)
    out, prev = [], None
    for x, r_ in enumerate(rows):
        nm = r_["name"]
        steps = [(float(a), float(b)) for a, b in q.log_rows(os.path.join(wd, f"{nm}.out.log"))]
        au = chunk_audit(steps, pf_logs.read_pfidb(os.path.join(wd, f"{nm}.pfidb")), float(r_["dt"]))
        a_, m_ = retry_of(nm)
        carried = None if prev is None else float(pf_logs.last_dt(os.path.join(wd, f"{prev}.out.log")))
        pred = carry_seed(carried, float(r_["dt"]), au["cap_d"], a_, m_)
        au.update(chunk=int(r_.get("chunk", x)), name=nm, dt_d=float(r_["dt"]), attempt=a_, ledger_attempt=r_.get("attempt"), dump_retry=m_,
                  carried_from=prev, carried_d=carried, predicted_seed_d=pred, reconciled=bool(abs(pred - au["seed_d"]) <= 1e-12))
        out.append(au)
        prev = nm
    cnt = lambda key: int(sum(1 for y in out if y[key]))
    return dict(chunks=out, summary=dict(chunks=len(out), steps=int(sum(y["n"] for y in out)), seed_eq_cap=cnt("seed_eq_cap"),
                                         first_eq_cap=cnt("first_eq_cap"), shortened=cnt("shortened"), reconciled=cnt("reconciled"),
                                         dump_retries=int(sum(1 for y in out if y["dump_retry"]))))


def common_times(ta, tb, tol=1e-12):
    """The accepted times two clocks share (within tol)."""
    return [float(a) for a in ta if any(abs(float(a) - float(b)) <= tol for b in tb)]


def step_rates(t, y):
    """The mean loss rate over each accepted step, (y[i-1] - y[i]) / (t[i] - t[i-1]); the intervals are unequal and stay visible."""
    return [(float(y[x - 1]) - float(y[x])) / (float(t[x]) - float(t[x - 1])) for x in range(1, len(t))]


def level_mean(tr):
    """The mean history of cells that share one clock ({key: (t, y)}); None if the clocks differ or a value is not finite."""
    vs = list(tr.values())
    if not vs:
        return None
    t0 = [float(x) for x in vs[0][0]]
    for t, y in vs:
        if len(t) != len(t0) or len(y) != len(t0) or any(abs(float(a) - b) > 1e-12 for a, b in zip(t, t0)):
            return None
        if not all(_finite(float(v)) for v in y):
            return None
    return dict(t=t0, pond_L=[float(np.mean([float(y[x]) for _t, y in vs])) for x in range(len(t0))])


def contrasts(vals):
    """The seven ±1 contrasts of any per-cell number ({(S, F, I): value}) and each main factor's largest conditional difference."""
    e = effects(vals)
    if e is None:
        return None
    return dict({x: e[x] for x in EFFECTS}, max_conditional={x: float(max(abs(v) for v in e["conditional"][x].values())) for x in MAINS})


def deck_diff(a, b):
    """Two decks' keys: added in b, removed from a, changed (a's value, b's value), and whether every TimeStep key is equal."""
    ts = sorted(x for x in set(a) | set(b) if x.startswith("TimeStep."))
    return dict(n_a=len(a), n_b=len(b), added=sorted(set(b) - set(a)), removed=sorted(set(a) - set(b)),
                changed={x: [a[x], b[x]] for x in sorted(set(a) & set(b)) if a[x] != b[x]},
                timestep_equal=bool(all(a.get(x) == b.get(x) for x in ts)), timestep_keys=ts)


def _early(recs, cap, name):
    """Review §4: per seed level, the S/F-mean accepted-state pond up to EARLY_T_D (and the first time after it), its per-step mean loss
    rates, the first capped step's interval; the clocks' common accepted times; the S32F32 pair's first steps (no interpolation)."""
    by = {(r_["S"], r_["F"], r_["I"]): r_ for r_ in recs if r_.get("cap") == cap}
    out = {}
    for lvl in LEVELS:
        lm = level_mean({(s, f): (by[(s, f, lvl)]["traj"]["t"], by[(s, f, lvl)]["traj"]["pond_L"]) for s in LEVELS for f in LEVELS})
        r_ = by[(32, 32, lvl)]
        au = chunk_audit([(float(a), float(b)) for a, b in r_["rows"]], _deck_of(r_["dir"], name), STOP_D)
        if lm is None:
            out[str(lvl)] = dict(read=False, first_capped=au["first_capped"])
            continue
        n = next((x for x, t in enumerate(lm["t"]) if t > EARLY_T_D + 1e-12), len(lm["t"]) - 1) + 1
        out[str(lvl)] = dict(read=True, t_d=lm["t"][:n], pond_L=lm["pond_L"][:n], loss_rate_L_per_d=step_rates(lm["t"][:n], lm["pond_L"][:n]),
                             n_steps=len(lm["t"]) - 1, first_capped=au["first_capped"], seed_d=au["seed_d"], first_d=au["first_d"])
        tp, yp = r_["traj"]["t"][:5], r_["traj"]["pond_L"][:5]
        out[str(lvl)]["S32F32_first"] = dict(t_d=tp, pond_L=yp, loss_rate_L_per_d=step_rates(tp, yp))
    out["common_times_d"] = common_times(by[(32, 32, 16)]["traj"]["t"], by[(32, 32, 32)]["traj"]["t"])
    return out


def stage_review(out, log=print):
    """Codex's landed review (2026-11-05): the landed readings re-read with the integrated code, and the review's diagnostics read from
    the archive: the raw early histories and the first capped step (§4), the factorial contrasts of the meter's balance residuals (§5),
    the C32 I32 decks against H32''s booked deck (§2), and the carry audit of every booked chunk of both twins (§7). Archive only,
    gating nothing; nothing is launched and the landed stage JSONs are not rewritten."""
    j._refuse(out, STAGE_JSON["review"])
    t0 = time.perf_counter()
    B, X, EX, Gs = (j._need(out, STAGE_JSON[x], f"{x} has not run") for x in ("B", "X", "EX", "summary"))
    recs, name = X.get("cells") or [], X.get("name") or f"c{CHUNK:04d}r2a0"
    again = {}
    for cap in CAP_ORDER:
        st = cap_status(recs, cap, EX.get("identity"))
        eff = effects({(r_["S"], r_["F"], r_["I"]): r_.get("pond_L") for r_ in st["by_label"].values()}) if st["complete"] else None
        old = (EX.get("caps") or {}).get(cap) or {}
        again[cap] = dict(state=cap_reading(st["complete"], eff), landed_state=old.get("state"),
                          same=bool(cap_reading(st["complete"], eff) == old.get("state") and eff is not None and old.get("effects") is not None
                                    and all(eff[x] == old["effects"][x] for x in EFFECTS + ("G",))))
    P = score_predictions(B, EX)
    hits, misses = [x for x in ORDER if P[x]["hit"] is True], [x for x in ORDER if P[x]["hit"] is False]
    scores_same = bool(hits == Gs.get("hits") and misses == Gs.get("misses"))
    early = {cap: _early(recs, cap, name) for cap in CAP_ORDER}
    resid = {}
    for cap in CAP_ORDER:
        cs = [r_ for r_ in recs if r_.get("cap") == cap]
        val = lambda key: {(r_["S"], r_["F"], r_["I"]): (float(r_[key]) / LITRE if r_.get(key) is not None else None) for r_ in cs}
        resid[cap] = dict(resid_ss_meter_L=contrasts(val("resid_ss_meter")), c_R_L=contrasts(val("c_R")),
                          pond_L=contrasts({(r_["S"], r_["F"], r_["I"]): r_.get("pond_L") for r_ in cs}))
    booked = pf_logs.read_pfidb(os.path.join(SRC_K, TWINS[32], f"{name}.pfidb"))
    decks = {}
    for r_ in recs:
        if r_.get("cap") == "C32" and r_.get("I") == 32:
            dd = deck_diff(booked, _deck_of(r_["dir"], name))
            decks[r_["label"]] = dict(dd, tables_equal=r_.get("tables_equal"))
    carry = {}
    for lvl in LEVELS:
        au = carry_audit(os.path.join(SRC_K, TWINS[lvl]))
        carry[TWINS[lvl]] = dict(summary=au["summary"], chunks=au["chunks"],
                                 around_73={str(c["chunk"]): c for c in au["chunks"] if CHUNK - 1 <= c["chunk"] <= CHUNK + 2})
    rec = dict(prereg=PREREG, review=REVIEW, note="post hoc, archive only, gating nothing; nothing launched; the landed stage JSONs are not rewritten",
               landed=dict(caps=again, hits=hits, misses=misses, scores_same=scores_same,
                           unchanged=bool(all(v["same"] for v in again.values()) and scores_same)),
               early=early, residual_contrasts=resid, decks_C32_I32_vs_booked_H32p=decks, carry=carry, provenance=provenance(),
               wall_s=time.perf_counter() - t0)
    _save(out, STAGE_JSON["review"], rec)
    sm = {x: carry[x]["summary"] for x in carry}
    log(f"  review: landed unchanged {rec['landed']['unchanged']}; carry {sm}; common times "
        f"{ {cap: early[cap]['common_times_d'] for cap in CAP_ORDER} }; {rec['wall_s']:.1f} s")


# ==== the stages ==========================================================================================================================
def _save(out, key, rec):
    j._save(out, key, rec)


def _b_passed(out):
    B = fl._load_json(out, STAGE_JSON["B"])
    if B is None or not B.get("all_pass"):
        raise SystemExit("B has not passed: nothing runs (prereg §1)")
    return B


def power():
    return i.power()


def _power_gate(deviation, log):
    p = power()
    log(f"  power: {p['source']} ({p['text'].splitlines()[-1].strip() if p['text'] else ''})")
    if p["source"] != "AC" and not deviation:
        raise SystemExit("not on AC power: a launch on battery needs a W4b-2x §8 deviation first (--battery-deviation, §1)")
    return dict(p, deviation=deviation)


def provenance():
    p = h.provenance()
    p["run_path_status"] = [x for x in h._git("status", "--porcelain", "--", *RUN_PATH).splitlines() if x.strip()]
    return p


def shared_changes():
    """F1: W4b-2m's checks (the shared run path, w4b2j.py, w4b2h.py, w4b2k.py) and w4b2m.py against the review integration 6155096."""
    ch = m.shared_changes()
    ch["w4b2m"] = [x for x in h._git("diff", "--name-only", "6155096", "--", "parflow/cases/w4b2m.py").splitlines() if x.strip()]
    return ch


def _bound(B, prov):
    """§9-12: X launches only the code B tested: git HEAD and the run path's status equal B's record."""
    b = (B or {}).get("provenance") or {}
    if b.get("git_head") != prov.get("git_head") or list(b.get("run_path_status") or []) != list(prov.get("run_path_status") or []):
        raise SystemExit(f"X refuses: git HEAD or the run path's status differs from B's record (§9-12): B {b.get('git_head')} "
                         f"{b.get('run_path_status')}, now {prov.get('git_head')} {prov.get('run_path_status')}")


def stage_B(out, log=print, deviation=None):
    """§2: the five test files; the network and cases suites too if shared code changed."""
    import concurrent.futures as cf
    import xml.etree.ElementTree as ET
    j._refuse(out, STAGE_JSON["B"])
    os.makedirs(out, exist_ok=True)
    pw = _power_gate(deviation, log)
    prov, ch = provenance(), shared_changes()
    net_dir = os.path.normpath(os.path.join(HERE, "..", "..", "network"))
    t0 = time.perf_counter()

    def suite(key, cwd, args):
        xml = os.path.join(out, f"B_{key}_junit.xml")
        if os.path.exists(xml):
            raise SystemExit(f"{xml} exists (immutable)")
        p = subprocess.run([sys.executable, "-m", "pytest", "-p", "no:cacheprovider", f"--junitxml={xml}"] + args, cwd=cwd, capture_output=True, text=True)
        cases = {}
        for tc in ET.parse(xml).getroot().iter("testcase"):
            st = ("failed" if tc.find("failure") is not None or tc.find("error") is not None else ("skipped" if tc.find("skipped") is not None else "passed"))
            cases[f"{tc.get('classname')}::{tc.get('name')}"] = st
        counts = {x: sum(1 for y in cases.values() if y == x) for x in ("passed", "failed", "skipped")}
        return key, dict(returncode=p.returncode, counts=counts, failed=[x for x, y in cases.items() if y == "failed"], tail=p.stdout.splitlines()[-3:],
                         cases=(cases if key == "U" else None), wall_s=time.perf_counter() - t0)

    jobs = [("U", net_dir, list(TESTS))]
    if any(ch.values()):
        jobs += [("network", net_dir, ["tests"]), ("cases", HERE, ["."])]
    with cf.ThreadPoolExecutor(max_workers=len(jobs)) as ex:
        res = dict(f_.result() for f_ in [ex.submit(suite, *jb) for jb in jobs])
    for x, y in res.items():
        log(f"  B {x}: {y['counts']}; rc {y['returncode']}; {y['wall_s']:.0f} s")
    u = res["U"]
    rec = dict(prereg=PREREG, power=pw, power_end=power(), provenance=prov, shared_changes=ch, wall_s=time.perf_counter() - t0, results=res,
               u_pass=bool(u["returncode"] == 0 and u["counts"]["failed"] == 0 and u["counts"]["skipped"] == 0 and u["cases"]),
               all_pass=bool(all(y["returncode"] == 0 for y in res.values()) and u["counts"]["skipped"] == 0 and u["cases"]))
    _save(out, STAGE_JSON["B"], rec)
    log(f"  B: U pass {rec['u_pass']}; all pass {rec['all_pass']}; shared changes {ch}; {rec['wall_s']:.0f} s")
    if not rec["all_pass"]:
        raise SystemExit("B failed: nothing runs (prereg §1)")


def _geom():
    return k._geom()


def _sources():
    """Each twin's W4b-2k run directory (read only), chunk 73's booked name (the same in both, F2), the ledger rows, and the chunk's
    absolute start time (reported apart, §9-7)."""
    src, rows, names, t_abs = {}, {}, set(), {}
    for lvl in LEVELS:
        wd, nm, rws, _ref = m._w_source(TWINS[lvl])
        t, _r = k._ledger(wd)
        src[lvl], rows[lvl], t_abs[lvl] = wd, rws, float(t[CHUNK])
        names.add(nm)
    if len(names) != 1 or len(set(t_abs.values())) != 1:
        raise RuntimeError(f"the twins' chunk 73 differ in name {sorted(names)} or start {t_abs}")
    return src, names.pop(), rows, t_abs[32]


def _names(src, name):
    a, b = (input_names(pf_logs.read_pfidb(os.path.join(src[lvl], f"{name}.pfidb"))) for lvl in LEVELS)
    if a != b:
        raise RuntimeError(f"the twins' decks name different inputs: {a} against {b} (F2)")
    return a


def _s_arrays(src, name):
    """The S references for press.00000 (§9-4 (4)): each twin's archived start file, read from the twin's directory."""
    out = {}
    for lvl in LEVELS:
        db = pf_logs.read_pfidb(os.path.join(src[lvl], f"{name}.pfidb"))
        out[lvl] = q._pfb(os.path.join(src[lvl], db[START_KEY]))
    return out


def stage_X(out, log=print, deviation=None):
    """§1, §9-8, §9-12: the 16 cells under one launch deadline, after B and bound to B's code; the JSON written once in every case."""
    j._refuse(out, STAGE_JSON["X"])
    B = _b_passed(out)
    prov = provenance()
    _bound(B, prov)
    pw = _power_gate(deviation, log)
    t0 = time.perf_counter()
    deadline = _clock() + X_DEADLINE_S
    rec = dict(prereg=PREREG, power=pw, provenance=prov, deadline_s=X_DEADLINE_S, started_at=_now(),
               note="process durations (perf_counter) and calendar times apart; C32 then C64 in one process; the deadline limits launches")
    recs, info = [], dict(deadline_hit=False, errors=[])
    try:
        src, name, rows, t_abs = _sources()
        names = _names(src, name)
        refs = references(src, names)
        g, reg = _geom()
        s_arr = _s_arrays(src, name)
        rec.update(src={str(x): v for x, v in src.items()}, name=name, t_abs_start_d=t_abs, inputs=names, refs={str(x): v for x, v in refs.items()})
        recs, info = x_run(out, cells(), src, name, rows, g, reg, refs, s_arr, deadline, clock=_clock, deviation=deviation, log=log)
    except Exception as err:                                       # noqa: BLE001 -- recorded; the JSON is written
        info = dict(info, error=repr(err))
    rec.update(cells=recs, info=info, deadline_expired=bool(_clock() > deadline), power_end=power(), ended_at=_now(), wall_s=time.perf_counter() - t0)
    _save(out, STAGE_JSON["X"], rec)
    n_ok = sum(1 for r_ in recs if cell_complete(r_)[0])
    log(f"  X: {n_ok} of {len(recs)} cells complete; launched {info.get('n_launched')}; deadline hit {info.get('deadline_hit')}; "
        f"errors {info.get('errors') or info.get('error')}; {rec['wall_s']:.0f} s")


def _reported(r_):
    """§3.5, §9-3: one cell's reported quantities from its X record."""
    su = r_.get("startup") or {}
    sp = r_.get("start_pond_plus_removal_L")
    nm = r_.get("norms") or {}
    return dict(seed_d=su.get("seed_d"), max_step_d=su.get("max_step_d"), first_step_d=(su.get("first_steps_d") or [None])[0], steps=r_.get("steps"),
                pond_L=r_.get("pond_L"), pond_rows_end_L=r_.get("pond_rows_end_L"), storage_rows_end_L=r_.get("storage_rows_end_L"),
                resid_ss_meter_L=(float(r_["resid_ss_meter"]) / LITRE if r_.get("resid_ss_meter") is not None else None),
                c_R_L=(float(r_["c_R"]) / LITRE if r_.get("c_R") is not None else None),
                norms=dict(state=nm.get("state"), max_rel_l2=nm.get("max_rel_l2"), max_inf_over_tol=nm.get("max_inf_over_tol"),
                           n_fail_blocks=nm.get("n_fail_blocks")),
                tables_equal_descriptive=r_.get("tables_equal"), dt_vs_evaptranssum=r_.get("dt_vs_evaptranssum"), drying=r_.get("drying"),
                start_pond_plus_removal_L=(dict(min=min(sp), max=max(sp), total=float(sum(sp))) if sp else None), x_why=r_.get("why"))


def _corner(recs, cap, lab, wl, s_, W, fx):
    gated = (cap, lab) == GATED
    keys = CHECKS + (("M-I1", "M-I2") if gated else ())
    unread = lambda why: dict(clauses={x: None for x in keys}, pass_=None, read=False, why=why, ref=f"{wl} s={s_}")
    r_ = cap_check(recs, cap)["by_label"].get(lab)
    if r_ is None:
        return unread("the cell is not read (missing, duplicated or mislabelled)")
    ok, why = cell_complete(r_)
    if not ok:
        return unread(f"the cell is incomplete: {why}")
    S = ((W or {}).get("sets") or {}).get(wl) or {}
    wr = [x for x in (S.get("recs") or []) if x.get("s") == s_]
    if len(wr) != 1 or S.get("name") != r_.get("name"):
        return unread(f"W4b-2m's {wl} s={s_} is not read once under the chunk's name")
    cf, rf = fx(r_["dir"], r_["name"]), fx(os.path.join(SRC_M, wl, f"s{s_}"), r_["name"])
    if "error" in cf or "error" in rf:
        return unread(f"the facts are not read: {cf.get('error') or rf.get('error')}")
    idn = identity(cf, rf, r_.get("pond_L"), wr[0].get("pond_L"), gated=gated, I1=r_.get("I1"), I2=r_.get("I2"))
    idn.update(read=True, ref=f"{wl} s={s_}", ref_pond_L=wr[0].get("pond_L"), end_index=cf["n"], ref_end_index=rf["n"],
               I1_exact=((r_.get("I1") or {}).get("exact") if gated else None))
    return idn


def _cap_part(recs, cap, idents, fx):
    st = cap_status(recs, cap, idents)
    by = st["by_label"]
    complete = st["complete"]
    eff = effects({(r_["S"], r_["F"], r_["I"]): r_.get("pond_L") for r_ in by.values()}) if complete else None
    part = dict(complete=complete, why=st["why"], cells=st["cells"], y_L={lab: by[lab].get("pond_L") for lab in sorted(by)}, effects=eff,
                effects_valid=bool(complete and eff is not None and eff["g_ok"]), state=cap_reading(complete, eff))
    if complete:
        traj = {(r_["S"], r_["F"], r_["I"]): (r_["traj"]["t"], r_["traj"]["pond_L"]) for r_ in by.values() if r_.get("traj")}
        part["drain"] = drain_contrasts(traj, DRAIN_T)
        part["rows"] = row_contrasts({(r_["S"], r_["F"], r_["I"]): r_["pond_rows_end_L"] for r_ in by.values()})
        ref = fx(by["S32F32I32"]["dir"], by["S32F32I32"]["name"])
        part["pressure_vs_S32F32I32"] = {lab: (m.field_diff(ref["end_press"], fx(r_["dir"], r_["name"])["end_press"])
                                               if "error" not in ref and "error" not in fx(r_["dir"], r_["name"]) else None)
                                         for lab, r_ in sorted(by.items())}
    return part


def _starts(recs):
    """§3.5: the rowwise pond and storage at the start, per start state (from frame 0 of its complete cells, each the same)."""
    out = {}
    for lvl in LEVELS:
        got = [(r_["pond_rows_start_L"], r_["storage_rows_start_L"]) for r_ in recs
               if r_.get("S") == lvl and cell_complete(r_)[0] and r_.get("pond_rows_start_L") is not None and r_.get("storage_rows_start_L") is not None]
        if not got:
            out[str(lvl)] = dict(read=False)
            continue
        p0, s0 = got[0]
        out[str(lvl)] = dict(read=True, n=len(got), consistent=all(a == p0 and b == s0 for a, b in got), pond_rows_L=p0, storage_rows_L=s0,
                             pond_L=float(sum(p0)), storage_R_L=float(sum(s0)))
    if out["16"].get("read") and out["32"].get("read"):
        a, b = out["16"], out["32"]
        out["S32_minus_S16"] = dict(pond_L=b["pond_L"] - a["pond_L"], storage_R_L=b["storage_R_L"] - a["storage_R_L"],
                                    pond_rows_L=[y - x for x, y in zip(a["pond_rows_L"], b["pond_rows_L"])])
    return out


def _line(cap, part):
    e = part.get("effects")
    if not part.get("effects_valid") or e is None:
        return f"{part['state']} ({'; '.join(part['why'][:3])})"
    return f"{part['state']}; G {e['G']:.6g} L; E_S {e['E_S']:.6g}, E_F {e['E_F']:.6g}, E_I {e['E_I']:.6g} L"


def stage_EX(out, log=print):
    """§3.2-§3.6, §9-5-§9-8: the readings from X's archive (and W4b-2m's replays for the identity controls); nothing is launched."""
    j._refuse(out, STAGE_JSON["EX"])
    X = j._need(out, STAGE_JSON["X"], "X has not run: no reading (§1)")
    t0 = time.perf_counter()
    W = fl._load_json(SRC_M, "W4b2m_W") or {}
    recs = X.get("cells") or []
    cache = {}

    def fx(d, name):
        if d not in cache:
            try:
                cache[d] = ref_facts(d, name)
            except Exception as err:                               # noqa: BLE001 -- recorded; the reading fails closed
                cache[d] = dict(error=repr(err))
        return cache[d]
    rep = {}
    for r_ in recs:
        ok, why = cell_complete(r_)
        rep.setdefault(f"{r_.get('cap')} {r_.get('label')}", []).append(dict(complete=ok, why=why, **_reported(r_)))
    rep = {x: (v[0] if len(v) == 1 else dict(complete=False, why=[f"recorded {len(v)} times"], copies=v)) for x, v in rep.items()}
    idents = {f"{cap} {lab}": _corner(recs, cap, lab, wl, s_, W, fx) for (cap, lab), (wl, s_) in CORNERS.items()}
    caps = {cap: _cap_part(recs, cap, idents, fx) for cap in CAP_ORDER}
    ev = {cap: (caps[cap]["effects"] if caps[cap]["effects_valid"] else None) for cap in CAP_ORDER}
    both = ev["C32"] is not None and ev["C64"] is not None
    across = dict(ratios=(ratios(ev["C32"], ev["C64"]) if both else None), p8_ratio=(p8_ratio(ev["C32"], ev["C64"]) if both else None),
                  note="the C64 values describe the combined cap and seed scaling of this design, not a cap-only sensitivity (§9-7)")
    lines = {cap: _line(cap, caps[cap]) for cap in CAP_ORDER}
    rec = dict(prereg=PREREG, cells=rep, identity=idents, caps=caps, across=across, starts=_starts(recs), t_abs_start_d=X.get("t_abs_start_d"),
               drain_times_d=list(DRAIN_T), package=dict(lines=lines), wall_s=time.perf_counter() - t0,
               note="archive only; the meter and the norm gate establish the numerical consistency of these prescribed-input solves, not "
                    "coupled admissibility or solution accuracy (§9-8)")
    _save(out, STAGE_JSON["EX"], rec)
    log(f"  EX: {lines}; identity {[(x, v.get('pass_')) for x, v in idents.items()]}; {rec['wall_s']:.1f} s")


def stage_summary(out, log=print):
    """§3.7, §9-9: the predictions clause by clause, written with whatever exists."""
    j._refuse(out, STAGE_JSON["summary"])
    B, EX = (fl._load_json(out, STAGE_JSON[x]) for x in ("B", "EX"))
    P = score_predictions(B, EX)
    rec = dict(prereg=PREREG, predictions=P, hits=[p for p in ORDER if P[p]["hit"] is True], misses=[p for p in ORDER if P[p]["hit"] is False],
               not_scoreable=[p for p in ORDER if P[p]["hit"] is None], package=((EX or {}).get("package") or {}))
    _save(out, STAGE_JSON["summary"], rec)
    log(f"  summary: {rec['package']}; hits {rec['hits']}; misses {rec['misses']}; not scoreable {rec['not_scoreable']}")


STAGES = dict(EX=stage_EX, summary=stage_summary, review=stage_review)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stage", required=True, choices=sorted(list(STAGES) + ["B", "X"]))
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--battery-deviation", default=None, help="the W4b-2x prereg §8 deviation that permits a launch on battery (§1)")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    log_path = os.path.join(args.out, f"stage_{args.stage}.log")

    def log(msg):
        print(msg, flush=True)
        with open(log_path, "a") as f_:
            f_.write(msg + "\n")
    log(f"== W4b-2x stage {args.stage} {time.strftime('%Y-%m-%dT%H:%M:%S')}")
    if args.stage == "B":
        stage_B(args.out, log, deviation=args.battery_deviation)
    elif args.stage == "X":
        stage_X(args.out, log, deviation=args.battery_deviation)
    else:
        STAGES[args.stage](args.out, log)


if __name__ == "__main__":
    main()
