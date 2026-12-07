"""W4b-3 (prereg docs/plans/2026-11-23-W4b-3-transfer-rungs-prereg.md, amended §11 and §12): the transfer rungs V8 and V4 on the adopted
coarse configuration (G2, W4b-2g record §13) in rule form (G2r), a screen first.

G2r (§2.1, §11-1) is G2's call with the archived schedule and its M44 controls replaced by the ladder's adaptive rule and the M41' form of
the same controls (host step cap 1/32 of each chunk, sub-model step 1/128, 40 network steps); `elevation` follows the construction (True on
the pad and FO, False on RC). Every other setting is G2's (G2R below, checked against G2's captured call by T1c).

Stage A (§3, §11-2, §11-7): A0a (the controls' identity on C_id's schedule), A0b (the adaptive rule on the FO window), A4 (FO loam dry), A2
(RC loam dry), A3 (RC clay dry), A1 (V8 open), the reference chains A-R, then SA. Stage B (§4) where SA allows it. Every stage writes its JSON
once; every launch is gated on AC in its command:

    cd parflow/cases; pmset -g batt | head -1 | grep -q "AC Power" || exit 1
    PARFLOW_DIR=~/parflow/install caffeinate -s -i ../../.venv/bin/python w4b3.py --stage B
    ... --stage run --run A0a ; --stage M --run A0a ; --stage run --run A0b ; --stage M --run A0b ; --stage run --run A4 ; --stage M --run A4
    ... --stage run --run A2 ; --stage run --run A3 ; --stage run --run A1 ; --stage AR --ref <each of AR_REFS, in order> ; --stage SA
    ... --stage B2 ; --stage run --run <each of B_ORDER that SA lets proceed> (--stage M for each FO run) ; --stage E ; --stage S
"""
import copy
import inspect
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import w4b2g as g                                                  # noqa: E402  (G2's call, the carry-aware readers)
import w4b2 as w2                                                  # noqa: E402  (the V8 and V4 constructions)
import w4b2c as c2                                                 # noqa: E402  (the FO window's storm)

w, z, k = w2.w, g.z, g.k
ph = w.ph

PREREG = "docs/plans/2026-11-23-W4b-3-transfer-rungs-prereg.md"
REPO = g.REPO
OUT = os.path.expanduser("~/parflow-runs/w4b3")
G2_DIR = os.path.join(g.OUT, "G2")

# ---- §2.1, §11-1: G2r -----------------------------------------------------------------------------------------------------------------
G2R = dict(profile="discrete", mapping="layers", capacity_law="axial", min_chunk_frac=0.5, contact="lumped", water_limited=True,
           correction_wall="capped", contact_override="area", wet_gain_diag=True,
           feedback=dict(max_iter=8, tol_p=2e-4, relax="aitken", omega0=0.5, on_limit="flag", max_halvings=2, host=True),
           host_tol_factor=0.001, host_max_step_frac=1 / 32, submodel_dt_frac=1 / 128, network_substeps=40,
           native_handoff="same", drain_pieces=2, drain_mode="refresh", host_restart_split=2,
           checkpoints=True, final_checkpoint=True, archive_iterates=True, incremental=True, stop_flagged=3,
           substep_record=True, network_record=True)
G2_EXCLUDED = ("schedule", "chunk_controls", "log_header", "wall_cap_s")   # the archived schedule, its M44 controls, the header, the soft cap
CASE_KEYS = ("rain_schedule", "extra_switches", "t_end", "ic", "elevation", "refine", "chain_kw")   # set by the construction and the level
LEVELS = w2.LEVELS

# ---- §3.1, §4.1, §11-2: the arms and the runs ---------------------------------------------------------------------------------------------
V4_CASES = tuple(f"{kd}_{s}_{i}" for kd in ("rc", "rc_fo") for s in ("clay", "loam") for i in ("dry", "wet"))
V8_CASES = ("v8_open", "v8_amp")
ARM_RUN = dict(A0a=("FOw", "L1"), A0b=("FOw", "L1"), A4=("rc_fo_loam_dry", "L1"), A2=("rc_loam_dry", "L1"), A3=("rc_clay_dry", "L1"),
               A1=("v8_open", "L1"))
ORDER_A = ("A0a", "A0b", "A4", "A2", "A3", "A1")
CONTROLLED = {"A4", "A2", "A3", "A1"}                              # the screen arms with a matched featureless control (§2.2)
_A_L1 = {ARM_RUN[a_] for a_ in ("A4", "A2", "A3", "A1")}
B_RUNS = dict(V4=tuple((c_, lv) for lv in ("L1", "L2") for c_ in V4_CASES if (c_, lv) not in _A_L1),
              V8=tuple((c_, lv) for lv in ("L1", "L2") for c_ in V8_CASES if (c_, lv) not in _A_L1))


def parse_v4(case):
    """'rc_loam_dry' -> ('rc', 'loam', 'dry'); 'rc_fo_clay_wet' -> ('rc_fo', 'clay', 'wet')."""
    if case not in V4_CASES:
        raise ValueError(f"not a V4 case: {case!r}")
    kind, soil, ic = case.rsplit("_", 2)
    return kind, soil, ic


def case_spec(case):
    """The construction of one case (§2.3, §2.4, §11-1): W4b-2's host, network capacity, IC, storm, end and reading times, with `elevation`
    by construction. The FO window (A0's) is W4b-2's FO loam dry construction under W4b-2c's window storm, to t_b."""
    if case == "FOw":
        psi, cfg, S_eff, _kw = w2.v4_kw("loam", "dry", "rc_fo", "L1")
        return dict(case=case, rung="A0", kind="rc_fo", cfg=cfg, S_eff=S_eff, ic=("const", psi), rain_schedule=c2.SCHEDULE,
                    extra_switches=c2.EXTRA, t_end=k.T_B, elevation=True, chain_kw=None, readings=tuple(k.ENDPOINTS))
    if case in V8_CASES:
        which = case[3:]
        S_eff, C = w2.v8_drain(which)
        return dict(case=case, rung="V8", which=which, kind=("pad_open" if which == "open" else "pad"), cfg=w2.v8_cfg(which), S_eff=S_eff,
                    C_top=C, S_drain=S_eff + C, ic=None, rain_schedule=w2.V8_SCHEDULE, extra_switches=w2.V8_EXTRA, t_end=w2.V8_T_END,
                    elevation=True, chain_kw=None, readings=(0.3, 0.5, 0.8, 1.0), top_cells=w2.v8_top_cells(which))
    kind, soil, ic = parse_v4(case)
    psi, cfg, S_eff, kw = w2.v4_kw(soil, ic, kind, "L1")
    cap = w2.v4_capacities(psi)
    return dict(case=case, rung="V4", kind=kind, soil=soil, ic_name=ic, psi=psi, cfg=cfg, S_eff=S_eff, C_top=w2.v4_c_top(soil, psi, kind),
                S=(cap["S_ch"] if kind == "rc" else cap["S_fo"]), capacities=cap, ic=("const", psi), rain_schedule=None, extra_switches=(),
                t_end=w.T_END, elevation=bool(kw["elevation"]), chain_kw=(dict(kw["chain_kw"]) if "chain_kw" in kw else None),
                readings=(w.T_END,), top_cells=w2.v4_top_cells(kind))


def g2r_kw(case, lv="L1"):
    """run_coupled's keywords for one case at one level under G2r (the IC goes through `pair`'s ic_of, the header is the launch's)."""
    sp = case_spec(case)
    kw = copy.deepcopy(G2R)
    kw.update(refine=LEVELS[lv], rain_schedule=sp["rain_schedule"], extra_switches=sp["extra_switches"], t_end=sp["t_end"],
              elevation=sp["elevation"])
    if sp["chain_kw"] is not None:
        kw["chain_kw"] = dict(sp["chain_kw"])
    return kw


def cid_schedule():
    """C_id's 80 chunk lengths as G2 ran them (W4b-2g's captured call)."""
    return list(g.capture_call("G2")["kw"]["schedule"])


def a0a_kw():
    """§11-2, §12-1: A0a = the FO window under G2r with schedule= C_id's 80 chunks (the M41' controls, no M44)."""
    kw = g2r_kw("FOw", "L1")
    kw["schedule"] = cid_schedule()
    return kw


def m41_controls(sched, f_host=G2R["host_max_step_frac"], f_sub=G2R["submodel_dt_frac"], nsub=G2R["network_substeps"]):
    """T1: the M41' form's realized controls per chunk -- the host cap as ParFlowHost computes it (rnd(dt x f)), the sub-model fraction, the
    network steps."""
    return [dict(radial_frac=float(f_sub), host_cap=ph.rnd(float(dt) * float(f_host)), substeps=int(nsub)) for dt in sched]


def coupler_kw(kw):
    """run_coupled's keywords that coupler_for takes (network_substeps -> substeps): the mock runs of T2."""
    names = set(inspect.signature(w.coupler_for).parameters)
    out = {k_: copy.deepcopy(v_) for k_, v_ in kw.items() if k_ in names}
    if "network_substeps" in kw:
        out["substeps"] = kw["network_substeps"]
    return out


# ---- §2.3, §11-9 (T4): V8's top storage from the chunk-boundary checkpoints -----------------------------------------------------------
def _ck_files(wd):
    """The run's checkpoints c0001 ... c<n+1> (c<row> = the state at the start of row `row`; with M39 the last is the end state), contiguous."""
    d_ = os.path.join(wd, "checkpoints")
    names = sorted(f for f in os.listdir(d_) if f.startswith("c") and f.endswith(".npz")) if os.path.isdir(d_) else []
    rows = [int(f[1:-4]) for f in names]
    if not rows or rows != list(range(1, len(rows) + 1)):
        raise ValueError(f"{d_}: the checkpoints are not c0001 ... c{len(rows):04d} without a gap")
    return [os.path.join(d_, f) for f in names]


def _ck_load(path):
    import numpy as np
    return np.load(path, allow_pickle=True)["ck"].item()


def top_series(cfg, wd, cells, times=None):
    """§2.3: [(t, S_top)] at every chunk boundary from the run's checkpoints (w.top_storage over the top-layer `cells`), each boundary once,
    in time order. With `times` (the run's) the samples must sit on them one for one (to 1e-9 d)."""
    import numpy as np
    rows = []
    for p_ in _ck_files(wd):
        ck = _ck_load(p_)
        h_ = ck["host"]
        rows.append((float(ck["t"]), w.top_storage(cfg, h_["press"], h_.get("satur"), cells)))
    out = np.array(rows, float)
    if out.shape[0] > 1 and not np.all(np.diff(out[:, 0]) > 0):
        raise ValueError("the checkpoints' times do not increase")
    if times is not None:
        t_ = np.asarray(times, float)
        if t_.size != out.shape[0] or np.abs(t_ - out[:, 0]).max() > 1e-9:
            raise ValueError(f"{out.shape[0]} checkpoint samples are not on the run's {t_.size} chunk boundaries")
    return out


def top_end_check(cfg, wd, cells):
    """§11-9: the end value from the final checkpoint against the one from coupled.npz's end fields (press; satur when archived)."""
    import numpy as np
    last = _ck_load(_ck_files(wd)[-1])
    zz = np.load(os.path.join(wd, "coupled.npz"), allow_pickle=True)
    sat = zz["satur"] if ("satur" in zz.files and zz["satur"].dtype != object and zz["satur"].size) else None   # host.save: zeros(0) for None
    a_ = w.top_storage(cfg, last["host"]["press"], last["host"].get("satur"), cells)
    b_ = w.top_storage(cfg, np.asarray(zz["press"], float), sat, cells)
    t_end = float(np.asarray(zz["times"], float)[-1])
    return dict(pass_=bool(a_ == b_ and abs(float(last["t"]) - t_end) <= 1e-9), from_checkpoint=a_, from_end_fields=b_,
                t_checkpoint=float(last["t"]), t_end=t_end)


# ---- §11-5 (T5, T6): the M47 / M49 audit bound to the constructed network ----------------------------------------------------------------
d = g.d                                                            # W4b-2d: m47_books (the carry recurrence, the clipped residual, the debt)


def _close(a_, b_, rel=1e-12, abs_=1e-15):
    return abs(float(a_) - float(b_)) <= rel * max(1.0, abs(float(a_)), abs(float(b_))) + abs_


def m49_link(recs, R, seg_sump, sids, area):
    """§11-5: the per-piece books of every chunk against the constructed network -- one record per chunk with the exported cap and every
    piece's read-back (removed_m3, capture_m3); the record's cells are the constructed sump cells (each once); each segment's booked capture
    R[k + 1] is the sum of its cells' piece captures (a segment without sump cells captures nothing); each piece's removal is within its
    request max(-top, 0) d area."""
    import numpy as np
    R = np.asarray(R, float)
    why = []
    n = R.shape[0] - 1
    if len(recs) != n:
        why.append(f"{len(recs)} per-piece records for {n} chunks")
    want = sorted({tuple(int(a_) for a_ in c_) for k_ in sids for c_ in (seg_sump.get(k_) or [])})
    for kc, rec in enumerate(recs[:n]):
        if not rec or rec.get("cap_m_d") is None:
            why.append(f"chunk {kc}: no exported cap")
            continue
        cells = [tuple(int(a_) for a_ in c_) for c_ in rec.get("cells") or []]
        if sorted(cells) != want or len(set(cells)) != len(cells):
            why.append(f"chunk {kc}: the record's cells are not the constructed sump cells")
            continue
        pos = {c_: i_ for i_, c_ in enumerate(cells)}
        pcs = rec.get("pieces") or []
        if any(len(pc.get(kk) or []) != len(cells) for pc in pcs for kk in ("removed_m3", "capture_m3", "top_m_d")):
            why.append(f"chunk {kc}: a piece without its read-back")
            continue
        for q, pc in enumerate(pcs):
            for i_, c_ in enumerate(cells):
                req = max(-float(pc["top_m_d"][i_]), 0.0) * float(pc["d"]) * float(area)
                if not float(pc["removed_m3"][i_]) <= req * (1 + 1e-12) + 1e-15:
                    why.append(f"chunk {kc} piece {q}: removed {pc['removed_m3'][i_]!r} above the request {req!r} at {c_}")
        for col, sid in enumerate(sids):
            own = [tuple(int(a_) for a_ in c_) for c_ in (seg_sump.get(sid) or [])]
            tot = sum(float(pc["capture_m3"][pos[c_]]) for pc in pcs for c_ in own)
            if not (np.isfinite(R[kc + 1, col]) and (_close(R[kc + 1, col], tot) if own else R[kc + 1, col] == 0.0)):
                why.append(f"chunk {kc} segment {sid}: booked capture {R[kc + 1, col]!r} against the pieces' {tot!r}")
    return dict(pass_=not why, why=why[:20], n_why=len(why), cells=len(want), chunks=n)


def drywell_report(Z, dw, link, part_slice, V_max, tol=1e-12):
    """§11-5: the drywell's books apart -- no capture, delivery or carry (no sump cells); per chunk its storage change against the junction's
    transfer less its wall exchange, exact (<= tol) on every chunk that ends below V_max, the excess routed back to the channel by difference
    (>= -tol) on a chunk that ends full; the junction, wall and far-face totals."""
    import numpy as np
    why = []
    for k_ in ("seg_capture", "seg_delivered", "seg_carry"):
        if k_ not in Z:
            why.append(f"the drywell's {k_} is missing (no M47 record)")
        elif not np.all(np.asarray(Z[k_], float)[:, dw] == 0.0):
            why.append(f"the drywell's {k_} is not zero")
    V = np.asarray(Z["V_seg"], float)[:, dw]
    J = np.asarray(Z["link_vol"], float)[1:, link]
    Q = np.asarray(Z["part_Q"], float)[1:, part_slice].sum(axis=1)
    F = np.asarray(Z["part_F"], float)[1:, part_slice].sum(axis=1)
    res = (J - Q) - np.diff(V)
    full = V[1:] >= float(V_max) * (1 - 1e-12)
    if not (np.all(np.isfinite(res)) and np.all(np.isfinite(V))):
        why.append("a nonfinite drywell book")
    else:
        if np.any(np.abs(res[~full]) > tol):
            why.append(f"the drywell's books off by {float(np.abs(res[~full]).max()):.3g} m3 below V_max")
        if np.any(res[full] < -tol):
            why.append("a negative routed excess on a full chunk")
    return dict(pass_=not why, why=why, junction_m3=float(J.sum()), wall_m3=float(Q.sum()), far_m3=float(F.sum()),
                routed_m3=float(res[full].sum()), n_full=int(full.sum()), resid_max_m3=(float(np.abs(res[~full]).max()) if (~full).any() else 0.0),
                V_end_m3=float(V[-1]), V_peak_m3=float(V.max()))


# ---- §3.3, §11-3, §11-4, §12-2 (T6): the screen gates ----------------------------------------------------------------------------------
TOL_BOOKS = dict(V8=0.0070 * 0.49450 / 10, V4=(0.05 * 3.3921 - 0.0361) / 10)   # §11-3: 3.4615e-4 and 1.33505e-2 m^3
WINDOWS = dict(V8=((0.0, 0.5), (0.5, 1.0), (0.0, 1.1)), V4=((0.0, w.T_END),))   # §11-3: the decision windows (V8 blocked adds (0, t_max))
TOL_NET = 1e-8                                                     # the network closure [m^3] (W4b-2's G-run)
GAP_MAX = 0.01                                                     # S5: the exchange gap after the correction / the exchange
C_TOP_REG = {"v8_open": 3.1522e-3, "v8_amp": 2.8781e-3,            # W4b-2 prereg §2.2 (clay, 23 / 21 top cells) and §2.4 [m^3]
             "rc_clay_dry": 16.742e-3, "rc_loam_dry": 21.353e-3, "rc_clay_wet": 7.816e-3, "rc_loam_wet": 16.539e-3,
             "rc_fo_clay_dry": 15.905e-3, "rc_fo_clay_wet": 7.425e-3, "rc_fo_loam_dry": 20.285e-3, "rc_fo_loam_wet": 15.712e-3}


def _fin(x):
    import math
    return x is not None and not isinstance(x, bool) and isinstance(x, (int, float)) and math.isfinite(float(x))


def _wkey(a_, b_):
    return f"{a_:g}-{b_:g}"


def books_windows(rows, windows, tol):
    """§11-3: |sum resid_ss| over each decision window's chunks (ParFlow's specific-storage-consistent residual, the host rows) <= tol. A window
    must start and end on chunk boundaries and its chunks tile it; a missing, off-boundary or nonfinite window fails."""
    out, ok = {}, bool(rows)
    for a_, b_ in windows:
        inside = [r_ for r_ in rows if float(r_["t0"]) >= a_ - 1e-9 and float(r_["t0"]) + float(r_["dt"]) <= b_ + 1e-9]
        tiles = bool(inside) and abs(float(inside[0]["t0"]) - a_) <= 1e-9 and \
            abs(float(inside[-1]["t0"]) + float(inside[-1]["dt"]) - b_) <= 1e-9 and \
            all(abs(float(x["t0"]) + float(x["dt"]) - float(y_["t0"])) <= 1e-9 for x, y_ in zip(inside, inside[1:]))
        vals = [r_.get("resid_ss") for r_ in inside]
        v_ = float(sum(vals)) if tiles and all(_fin(x) for x in vals) else None
        p_ = v_ is not None and abs(v_) <= tol
        out[_wkey(a_, b_)] = dict(value=v_, abs=(None if v_ is None else abs(v_)), chunks=len(inside), pass_=bool(p_))
        ok = ok and p_
    return dict(pass_=bool(ok), tol=float(tol), windows=out)


def gap_gate(gap_after, exchange, gap_max=GAP_MAX):
    """S5: the cumulative exchange gap after the correction <= 1 % of the cumulative exchange; zero over zero passes; nonfinite fails."""
    if not (_fin(gap_after) and _fin(exchange)):
        return dict(pass_=False, ratio=None, why="a missing or nonfinite gap or exchange")
    if exchange == 0.0:
        return dict(pass_=bool(gap_after == 0.0), ratio=(0.0 if gap_after == 0.0 else None), gap_m3=float(gap_after), exchange_m3=0.0)
    r_ = abs(float(gap_after)) / abs(float(exchange))
    return dict(pass_=bool(r_ <= gap_max), ratio=r_, gap_m3=float(gap_after), exchange_m3=float(exchange))


def _chain_of(case):
    sp = case_spec(case)
    net, _ss, _sk, _zr, _sp, _ff, info, _rt = w.chain(sp["cfg"], sp["kind"], sp["S_eff"], profile=G2R["profile"], **(sp["chain_kw"] or {}))
    return sp, net, info


def expected_parts(case):
    """§11-4: the sub-model parts in the coupler's order from the constructed network -- a drywell's slices (dw:<sid>:<j>), every other
    segment's wet and dry models (the lumped contact with the entry gate)."""
    _sp, net, info = _chain_of(case)
    dws = info.get("drywells") or {}
    names = []
    for s_ in net.segments:
        if s_.sid in dws:
            names += [f"dw:{s_.sid}:{j_}" for j_ in range(len(dws[s_.sid]["layers"]))]
        else:
            names += [f"wet:{s_.sid}", f"dry:{s_.sid}"]
    return names


def c_sub(Z, expected, n_chunks=None):
    """§11-4: C_sub (closure.py) once per run over the complete part inventory -- the archived part names equal the constructed ones, in order;
    E = sum |e| <= 1e-6 m^3 + 1e-8 G; a missing or nonfinite term fails. `n_chunks` (landed review, finding 5): every part array holds the
    run's n_chunks + 1 rows and one column per part."""
    import numpy as np
    from pids_network.exchange.closure import closure_meter
    names = [str(x) for x in np.asarray(Z.get("part_names", []), dtype=object)]
    if names != list(expected):
        return dict(pass_=False, why=f"{len(names)} archived parts against {len(expected)} constructed (or not in order)")
    if n_chunks is not None:
        shp = {k_: tuple(np.shape(Z[k_])) if k_ in Z else None for k_ in ("part_dS", "part_Q", "part_F", "part_src")}
        if any(x != (int(n_chunks) + 1, len(names)) for x in shp.values()):
            return dict(pass_=False, why=f"the part arrays do not cover the run's {n_chunks} chunks: {shp}")
    try:
        m_ = closure_meter(*(np.asarray(Z[k_], float)[1:] for k_ in ("part_dS", "part_Q", "part_F")), src=np.asarray(Z["part_src"], float)[1:])
    except (KeyError, ValueError) as err:
        return dict(pass_=False, why=repr(err))
    return dict(pass_=bool(m_["passes"]), E=m_["E"], G=m_["G"], bound=m_["bound"], max_abs=m_["max_abs"], parts=len(names),
                parts_active=int(np.sum(m_["per_part_G"] > 0)))


def gm26(case):
    """§11-4, §12-2: C_top as built against W4b-2's registered value (1e-6 m^3); the network's capacities (1e-9 m^3): on RC the channel's sum
    = S_eff, the drywell's = S_dw and the total their sum; elsewhere the total = S_eff."""
    import numpy as np
    sp, net, info = _chain_of(case)
    key = "rc_fo_loam_dry" if case == "FOw" else case
    C = float(sp["C_top"]) if "C_top" in sp else float(w2.v4_c_top("loam", -150.0, "rc_fo"))
    Vm = np.asarray(net.V_max(), float)
    chk = dict(C_top=dict(built=C, registered=C_TOP_REG[key], ok=bool(abs(C - C_TOP_REG[key]) <= 1e-6)))
    if sp["kind"] == "rc":
        dw = [k_ for k_, s_ in enumerate(net.segments) if s_.kind == "drywell"]
        S_dw = float(sp["capacities"]["S_dw"])
        ch = float(Vm[[k_ for k_ in range(len(Vm)) if k_ not in dw]].sum())
        chk.update(channel=dict(value=ch, want=float(sp["S_eff"]), ok=bool(abs(ch - sp["S_eff"]) <= 1e-9)),
                   drywell=dict(value=float(Vm[dw].sum()), want=S_dw, ok=bool(len(dw) == 1 and abs(float(Vm[dw].sum()) - S_dw) <= 1e-9)),
                   total=dict(value=float(Vm.sum()), want=float(sp["S_eff"]) + S_dw, ok=bool(abs(float(Vm.sum()) - (sp["S_eff"] + S_dw)) <= 1e-9)))
    else:
        chk["total"] = dict(value=float(Vm.sum()), want=float(sp["S_eff"]), ok=bool(abs(float(Vm.sum()) - sp["S_eff"]) <= 1e-9))
    why = [k_ for k_, v_ in chk.items() if not v_["ok"]]
    return dict(pass_=not why, why=why, checks=chk)


def _p(x):
    return bool(isinstance(x, dict) and x.get("pass_") is True)


def screen(ev, rc=None):
    """§3.3 with §11-4 and §11-5: S1 (the run reached t_end; no stop, termination or error), S2 (no flagged chunk), S3 (the books per decision
    window, the network closure, C_sub, G-M26, the matched control's books, schedule identity and completeness), S4 (M47's books, the M49 audit,
    on RC the drywell's books), S5 (the exchange gap). A missing or nonfinite value fails its gate."""
    rc = (ev.get("drywell") is not None) if rc is None else bool(rc)
    out = {}
    s1 = []
    if not (_fin(ev.get("reached")) and _fin(ev.get("t_end")) and abs(float(ev["reached"]) - float(ev["t_end"])) <= 1e-9):
        s1.append("t_end not reached")
    for k_, bad in (("stopped", lambda v: v is not None), ("terminated", lambda v: v is not False), ("error", lambda v: v is not None)):
        if bad(ev.get(k_, "missing")):
            s1.append(f"{k_}: {ev.get(k_, 'missing')!r}")
    out["S1"] = dict(pass_=not s1, why=s1)
    nf = ev.get("n_flagged")
    out["S2"] = dict(pass_=bool(isinstance(nf, int) and not isinstance(nf, bool) and nf == 0), n_flagged=nf, flagged=ev.get("flagged"),
                     iters_mean=ev.get("iters_mean"), iters_max=ev.get("iters_max"), host_restores=ev.get("host_restores"))
    s3 = []
    if not _p(ev.get("books")):
        s3.append("the books per decision window")
    if not (_fin(ev.get("network_closure_m3")) and abs(float(ev["network_closure_m3"])) <= TOL_NET):
        s3.append("the network closure")
    if not _p(ev.get("c_sub")):
        s3.append("C_sub")
    if not _p(ev.get("m26")):
        s3.append("G-M26")
    ctl = ev.get("control")
    if not (isinstance(ctl, dict) and _p(ctl.get("books")) and ctl.get("schedule_identity") is True and ctl.get("complete") is True):
        s3.append("the matched control (books, schedule identity, completeness)")
    out["S3"] = dict(pass_=not s3, why=s3)
    s4 = [nm for nm in ("m47", "m49") if not _p(ev.get(nm))]
    if rc and not _p(ev.get("drywell")):
        s4.append("the drywell's books")
    out["S4"] = dict(pass_=not s4, why=s4)
    out["S5"] = dict(pass_=_p(ev.get("gap")), gap=ev.get("gap"))
    out["pass_"] = all(out[k_]["pass_"] for k_ in ("S1", "S2", "S3", "S4", "S5"))
    return out


# ---- §3.2, §11-2, §12-1 (T7): A0's readings -------------------------------------------------------------------------------------------
import contextlib                                                  # noqa: E402
import hashlib                                                     # noqa: E402
import json                                                        # noqa: E402
import math                                                        # noqa: E402

import numpy as np                                                 # noqa: E402

import pf_logs                                                     # noqa: E402

u, h, v, i_, fl = g.u, g.h, g.v, g.i, g.fl
A0B_MAX = 2.606604330443991                                        # §11-2: G2 - D160's OBS maximum [b] (W4b-2g E2, exact)
A0B_COUNT = 109                                                    # §11-2: its items above b
A0B_N = 1640                                                       # §11-2: the frozen comparable OBS keys
A0A_EXEMPT = dict(arrays_ref_only="m44_*", m49=("cap_m_d", "removed_m3", "capture_m3"), timing={kk: list(x) for kk, x in v._TIMING.items()},
                  stream_caller=list(u._STREAM_FREE), stream_header=list(u._STREAM_HDR_FREE), stream_stop=["wall_cap_s"])


def obs_key(x):
    return (x["id"], x["level"], x["row"], str(x["e"]))


def _finite_num(x):
    return x is not None and not isinstance(x, bool) and isinstance(x, (int, float, np.floating, np.integer)) and math.isfinite(float(x))


def obs_population(items_x, x, items_y, y_):
    """§11-2: the comparable OBS keys both arms read, each with its budget b (W4b-2q's tau / 9) -- frozen from G2 - D160."""
    iy = {obs_key(o_): o_ for o_ in items_y}
    pop = {}
    for o_ in items_x:
        k_ = obs_key(o_)
        p_ = iy.get(k_)
        if p_ is None or not (o_.get("comparable") and p_.get("comparable")):
            continue
        if _finite_num((o_.get("values") or {}).get(x)) and _finite_num((p_.get("values") or {}).get(y_)) and _finite_num(o_.get("b")) and o_["b"] > 0:
            pop[k_] = float(o_["b"])
    return pop


def pop_sha(pop):
    return hashlib.sha256(json.dumps(sorted([list(k_), b_] for k_, b_ in pop.items()), sort_keys=True).encode()).hexdigest()


def obs_distance(items_a, a_, items_r, r_, pop):
    """max |a - r| / b over the frozen population, the item where it is, the count above b; a key either side does not read is missing
    (complete only with none missing)."""
    ia, ir = {obs_key(o_): o_ for o_ in items_a}, {obs_key(o_): o_ for o_ in items_r}
    best, at, n_exc, missing = -1.0, None, 0, []
    for k_, b_ in pop.items():
        va = ((ia.get(k_) or {}).get("values") or {}).get(a_)
        vr = ((ir.get(k_) or {}).get("values") or {}).get(r_)
        if not (_finite_num(va) and _finite_num(vr)):
            missing.append(list(k_))
            continue
        ov = abs(float(va) - float(vr)) / b_
        n_exc += int(ov > 1.0)
        if ov > best:
            best, at = ov, list(k_)
    return dict(n=len(pop), n_read=len(pop) - len(missing), n_missing=len(missing), missing=missing[:20], complete=not missing and bool(pop),
                max_over_b=(best if at is not None else None), at=at, n_exceed=n_exc)


def a0b_reading(dG, dD):
    """§11-2: (i) the departure from G2 and (ii) no deterioration against D160, each max <= 2.606604330443991 b with <= 109 items above b,
    complete. The dense kinds are not read on A0b."""
    def clause(x):
        return bool(x.get("complete") and x["max_over_b"] is not None and x["max_over_b"] <= A0B_MAX and x["n_exceed"] <= A0B_COUNT)
    i_ok, ii_ok = clause(dG), clause(dD)
    return dict(pass_=bool(i_ok and ii_ok), departure=dict(dG, pass_=i_ok), no_deterioration=dict(dD, pass_=ii_ok),
                thresholds=dict(max_over_b=A0B_MAX, n_exceed=A0B_COUNT), dense="not read (schedule-bound reader)")


def schedule_diff(times, sched_ref):
    """§3.2: A0b's schedule against C_id's -- the chunk counts, the first chunk whose length differs, every position-wise difference, the
    boundaries only one side has (to 1e-9 d)."""
    t = np.asarray(times, float)
    d_, ref = np.diff(t), np.asarray(sched_ref, float)
    tr = np.concatenate([[t[0]], t[0] + np.cumsum(ref)])
    diff = [[k_, round(float(a_), 9), round(float(b_), 9)] for k_, (a_, b_) in enumerate(zip(d_, ref)) if abs(a_ - b_) > 1e-9]
    first = diff[0][0] if diff else (None if d_.size == ref.size else int(min(d_.size, ref.size)))
    bn, br = {round(float(x), 9) for x in t}, {round(float(x), 9) for x in tr}
    return dict(chunks=int(d_.size), chunks_ref=int(ref.size), first_diff=first, differing=diff, n_differing=len(diff),
                only_new=sorted(bn - br), only_ref=sorted(br - bn))


@contextlib.contextmanager
def reader_as(arm, rec_key, meter_key, meter_npz):
    """§11-2: W4b-2h's acceptance (W4b-2v's own-schedule readers) under this package's names -- `arm`'s record `rec_key`, its meter record
    `meter_key` and npz (W4b-2u's _as_h with the names given). Restored on exit."""
    saved_json, saved_m, saved_as_v = dict(h.STAGE_JSON), h._m_key, h._as_v
    h.STAGE_JSON[arm] = rec_key
    h._m_key = lambda a_: meter_key

    @contextlib.contextmanager
    def as_v(a_):
        had, prev, mo = a_ in v.STAGE_JSON, v.STAGE_JSON.get(a_), v._meter_of
        v.STAGE_JSON[a_] = rec_key
        v._meter_of = lambda o_, b_: (fl._load_json(o_, meter_key), meter_npz)
        try:
            yield
        finally:
            v._meter_of = mo
            if had:
                v.STAGE_JSON[a_] = prev
            else:
                v.STAGE_JSON.pop(a_, None)
    h._as_v = as_v
    try:
        yield
    finally:
        h.STAGE_JSON.clear()
        h.STAGE_JSON.update(saved_json)
        h._m_key = saved_m
        h._as_v = saved_as_v


def obs_items(out, arm, rec_key, meter_key, meter_npz):
    """§11-2: one FO-window run's acceptance and OBS items on its own schedule -- W4b-2h's arm_acceptance with A5' (carry-aware), then W4b-2i's
    arm_items against W4b-2u's archived twin side (the base, the taus, the closure terms), as W4b-2u's _part_u reads them."""
    R = u._twin_side()["R"]
    with reader_as(arm, rec_key, meter_key, meter_npz), g.carry_aware():
        Xa = h.arm_acceptance(out, arm, R["taus"], R["Cn"], R["t62"])
    items = i_.arm_items(R["base"]["obs"], Xa["obs"], arm, R["taus"], Xa["reads"], R["clo"])
    return Xa, items


def _strip_m49(m):
    if not isinstance(m, dict):
        return m
    out = {k_: x for k_, x in m.items() if k_ != "cap_m_d"}
    if isinstance(out.get("pieces"), list):
        out["pieces"] = [({k_: x for k_, x in pc.items() if k_ not in ("removed_m3", "capture_m3")} if isinstance(pc, dict) else pc)
                         for pc in out["pieces"]]
    return out


def _strip(x):
    """§12-1: the M49 exports dropped wherever an M49 record sits (the key 'm49'); M47's own capture_m3 is kept."""
    if isinstance(x, dict):
        return {k_: (_strip_m49(_strip(y_)) if k_ == "m49" else _strip(y_)) for k_, y_ in x.items()}
    if isinstance(x, list):
        return [_strip(y_) for y_ in x]
    return x


def _cj(x):
    return json.dumps(x, sort_keys=True)


def a0a_series(dn, dr):
    """§12-1: coupled.npz key for key -- the reference's m44_* arrays excluded (the new run must have none), m49_pieces compared without the M49
    exports, the ledger's wall time exempt (W4b-2v), every other array equal in dtype, shape and bytes."""
    zn = np.load(os.path.join(dn, "coupled.npz"), allow_pickle=True)
    zr = np.load(os.path.join(dr, "coupled.npz"), allow_pickle=True)
    fn, fr = set(zn.files), {f_ for f_ in zr.files if not f_.startswith("m44_")}
    bad = [f"{f_} (an m44 array in the new run)" for f_ in sorted(zn.files) if f_.startswith("m44_")]
    bad += sorted(fn ^ fr)
    for kk in sorted(fn & fr):
        if kk == "m49_pieces":
            ok = _cj([_strip_m49(x) for x in json.loads(str(zn[kk]))]) == _cj([_strip_m49(x) for x in json.loads(str(zr[kk]))])
        elif kk in v._TIMING:
            jn, jr = json.loads(str(zn[kk])), json.loads(str(zr[kk]))
            for f_ in v._TIMING[kk]:
                jn.pop(f_, None)
                jr.pop(f_, None)
            ok = _cj(jn) == _cj(jr)
        else:
            ok = v._arr_eq(zn[kk], zr[kk])
        if not ok:
            bad.append(kk)
    return dict(pass_=not bad, compared=len(fr), unequal=bad[:20], excluded=sorted(f_ for f_ in zr.files if f_.startswith("m44_")))


def a0a_records(dn, dr):
    """§12-1: iterates.json -- the header equal; every record equal without the M49 exports; the same count, at least one."""
    Jn, Jr = json.load(open(os.path.join(dn, "iterates.json"))), json.load(open(os.path.join(dr, "iterates.json")))
    hdr = [k_ for k_ in sorted(set(Jn) | set(Jr)) if k_ != "records" and _cj(Jn.get(k_, "<missing>")) != _cj(Jr.get(k_, "<missing>"))]
    rn, rr = Jn.get("records") or [], Jr.get("records") or []
    bad = [n_ for n_, (x, y_) in enumerate(zip(rn, rr)) if _cj(_strip(x)) != _cj(_strip(y_))]
    return dict(pass_=bool(rr and len(rn) == len(rr) and not hdr and not bad), compared=len(rr), n_new=len(rn), header_unequal=hdr, bad=bad[:20],
                n_bad=len(bad))


def a0a_stream(dn, dr):
    """§12-1: iterates.jsonl line by line -- the header without the caller's prereg, arm and change, its creation time and the soft wall cap
    (G2 ran with one; A0a's deadline is the process group's); every event without the M49 exports."""
    pn, pr_ = os.path.join(dn, "iterates.jsonl"), os.path.join(dr, "iterates.jsonl")
    if not (os.path.exists(pn) and os.path.exists(pr_)):
        return dict(pass_=False, why="iterates.jsonl missing", compared=0)
    ln, lr = open(pn).read().splitlines(), open(pr_).read().splitlines()
    if len(ln) != len(lr) or not lr:
        return dict(pass_=False, why=f"{len(ln)} lines against {len(lr)}", compared=len(lr))
    hs_ = []
    for line in (ln[0], lr[0]):
        hh = json.loads(line)
        for f_ in u._STREAM_FREE:
            (hh.get("caller") or {}).pop(f_, None)
        for f_ in u._STREAM_HDR_FREE:
            hh.pop(f_, None)
        ((hh.get("settings") or {}).get("stop") or {}).pop("wall_cap_s", None)
        hs_.append(hh)
    bad = [0] if _cj(hs_[0]) != _cj(hs_[1]) else []
    bad += [n_ for n_ in range(1, len(lr)) if _cj(_strip(json.loads(ln[n_]))) != _cj(_strip(json.loads(lr[n_])))]
    return dict(pass_=not bad, compared=len(lr), unequal=bad[:20], n_unequal=len(bad))


import re                                                          # noqa: E402

_DECK_P = re.compile(r"^c(\d{4})(?:r(\d+))?(?:p(\d+))?a(\d+)(?:d(\d+))?\.out\.pftcl$")   # §14-2 (1): the deck names with M49's piece label


def _deck_names_p(d_):
    return sorted(f[:-len(".out.pftcl")] for f in os.listdir(d_) if _DECK_P.match(f))


def a0a_natives(dn, dr, n_expected=None, n_failed=0):
    """§14-2 (1): W4b-2v's `_id_natives` on the deck names with M49's piece label -- the same set of decks, each deck and press.00001 byte-equal
    (a missing press on one side only fails); an empty set does not pass. Landed review, finding 3: with `n_expected` (the runs' recorded
    native count) the set must hold exactly that many decks, and a press missing on both sides counts against the recorded failures."""
    nr, nn = _deck_names_p(dr), _deck_names_p(dn)
    bad, none = [], []
    for nm in sorted(set(nr) & set(nn)):
        for suf in (".out.pftcl", ".out.press.00001.pfb"):
            pa, pb = os.path.join(dn, nm + suf), os.path.join(dr, nm + suf)
            ea, eb = os.path.exists(pa), os.path.exists(pb)
            if ea != eb or (ea and open(pa, "rb").read() != open(pb, "rb").read()):
                bad.append(nm + suf)
            elif not ea:
                none.append(nm + suf)
    inv = n_expected is None or len(nr) == int(n_expected)
    return dict(pass_=bool(nr and nr == nn and not bad and inv and len(none) <= int(n_failed)), compared=len(nr), n_expected=n_expected,
                only_ref=sorted(set(nr) - set(nn))[:20], only_new=sorted(set(nn) - set(nr))[:20], unequal=bad[:20], n_unequal=len(bad),
                absent_both=none[:20], n_absent_both=len(none), n_failed=n_failed)


def a0a_logs(dn, dr, n_expected=None):
    """§14-2 (1): W4b-2u's `_id_logs` on the deck names with M49's piece label -- every native run's printed step table equal. Finding 3: with
    `n_expected`, exactly that many runs."""
    names = _deck_names_p(dr)
    bad = [nm for nm in names if pf_logs.step_table(os.path.join(dn, f"{nm}.out.log")) != pf_logs.step_table(os.path.join(dr, f"{nm}.out.log"))
           or not pf_logs.step_table(os.path.join(dr, f"{nm}.out.log"))[0]]
    inv = n_expected is None or len(names) == int(n_expected)
    return dict(pass_=bool(names and names == _deck_names_p(dn) and not bad and inv), compared=len(names), n_expected=n_expected, unequal=bad[:20],
                n_unequal=len(bad))


def _zero_use(ns):
    return isinstance(ns, dict) and ns.get("n") == 0 and ns.get("all_ok") is True


def a0a_meter(Mn, Mr, npz_n, npz_r):
    """§14-2 (2): W4b-2g §11-3 on both sides -- the new record's no-solve check zero-use, the reference's too when it has the field; then
    no_solve exempt on both and every other record field and meter array equal (W4b-2d's id_meter, its exemptions)."""
    why = []
    if not _zero_use((Mn or {}).get("no_solve")):
        why.append(f"the new no-solve record is not zero-use: {(Mn or {}).get('no_solve')!r}"[:200])
    if "no_solve" in (Mr or {}) and not _zero_use(Mr.get("no_solve")):
        why.append(f"the reference's no-solve record is not zero-use: {Mr.get('no_solve')!r}"[:200])
    if why:
        return dict(pass_=False, why=why)
    r_ = d.id_meter({k_: x for k_, x in (Mn or {}).items() if k_ != "no_solve"}, {k_: x for k_, x in (Mr or {}).items() if k_ != "no_solve"},
                    npz_n, npz_r)
    return dict(r_, no_solve=dict(new=(Mn or {}).get("no_solve"), ref=(Mr or {}).get("no_solve")))


def a0a_identity(dn, dr, Mn, Mr, npz_n, npz_r, repaired=False, n_expected=None, n_failed=0):
    """§11-2, §12-1: A0a against G2 on the frozen schema -- the iterates, coupled.npz, the checkpoints, every native deck and press output, every
    step table, the stream, and the M2 meter (W4b-2g §11-3's normalization). A part that raises is unread (the identity fails). `repaired`
    (§14-2, the post hoc reading only): the natives, the logs and the meter by the repaired readers."""
    nat = (lambda: a0a_natives(dn, dr, n_expected=n_expected, n_failed=n_failed)) if repaired else (lambda: v._id_natives(dn, dr))
    lgs = (lambda: a0a_logs(dn, dr, n_expected=n_expected)) if repaired else (lambda: u._id_logs(dn, dr))
    mtr = (lambda: a0a_meter(Mn, Mr, npz_n, npz_r)) if repaired else (lambda: g.meter_identity_g(Mn, Mr, npz_n, npz_r))
    parts = {}
    for nm, fn in (("records", lambda: a0a_records(dn, dr)), ("series", lambda: a0a_series(dn, dr)),
                   ("checkpoints", lambda: i_._id_checkpoints_same(dn, dr)), ("natives", nat),
                   ("logs", lgs), ("stream", lambda: a0a_stream(dn, dr)),
                   ("meter", mtr)):
        try:
            parts[nm] = fn()
        except Exception as err:                                   # noqa: BLE001 -- recorded: the part is unread
            parts[nm] = dict(pass_=False, error=repr(err))
    read = all("error" not in x for x in parts.values())
    why = [k_ for k_, x in parts.items() if not x.get("pass_")]
    return dict(state=("pass" if not why else ("fail" if read else "unread")), pass_=not why, parts=parts, failing=why, exempt=A0A_EXEMPT)


def controls_audit(wd, f_host=G2R["host_max_step_frac"], f_sub=G2R["submodel_dt_frac"], nsub=G2R["network_substeps"]):
    """§12-1: the realized controls from the run's own evidence -- every booked native deck (each piece) MaxStep = rnd(chunk x 1/32) of its
    whole chunk; every booked sub-model march (M40) capped at chunk x 1/128 with its steps within the cap; M43's samples at 40 substeps a chunk."""
    zz = np.load(os.path.join(wd, "coupled.npz"), allow_pickle=True)
    t = np.asarray(zz["times"], float)
    n = int(t.size - 1)
    dts = [ph.rnd(float(x)) for x in np.diff(t)]
    rows = json.loads(str(zz["piece_rows"] if "piece_rows" in zz.files else zz["rows"]))
    why = []
    for x in rows:
        c_ = int(x["chunk"])
        p_ = os.path.join(wd, f"{x['name']}.pfidb")
        if not (0 <= c_ < n and os.path.exists(p_)):
            why.append(f"{x['name']}: no deck or a chunk off the run")
            continue
        ms = float(pf_logs.read_pfidb(p_)["TimeStep.MaxStep"])
        want = ph.rnd(dts[c_] * float(f_host))
        if abs(ms - want) > 1e-12:
            why.append(f"{x['name']}: MaxStep {ms!r} against rnd(chunk / 32) {want!r}")
    if not set(i_.M40_KEYS) <= set(zz.files):
        why.append("no M40 record")
        m40 = None
    else:
        names = list(zz["m40_names"])
        F_ = {nm.split(":")[1]: q_ for q_, nm in enumerate(names) if nm.startswith("march:")}
        B = np.asarray(zz["m40_booked"], float)
        cap, hmax = B[..., F_["cap"]], B[..., F_["h_max"]]
        want = np.asarray(np.diff(t), float)[:, None, None] * float(f_sub)
        fin = np.isfinite(cap)
        off = float(np.max(np.abs(cap[fin] - np.broadcast_to(want, cap.shape)[fin]) / np.broadcast_to(want, cap.shape)[fin])) if fin.any() else None
        over = bool(np.any(hmax[fin] > cap[fin] * (1 + 1e-12)))
        if B.shape[0] != n or not fin.any() or off is None or off > 1e-12 or over:
            why.append(f"the sub-model caps: chunks {B.shape[0]} / {n}, max relative offset {off!r}, a step above its cap {over}")
        m40 = dict(marches=int(fin.sum()), max_rel_offset=off, step_above_cap=over)
    m43 = u.m43_check_u(zz, [int(nsub)] * n)
    if not m43.get("pass_"):
        why.append("M43 at 40 substeps a chunk")
    return dict(pass_=not why, why=why[:20], n_why=len(why), decks=len(rows), chunks=n, m40=m40, m43=dict(pass_=m43.get("pass_"), chunks=m43.get("chunks")))


def cap_check(recs, accepted, V_seg, times, net, seg_sump, area):
    """§12-1: each chunk's exported cap against the coarse cap recomputed from the chunk's state (the axial law, M24): ((V_max - V) / dt + the
    segment's outlet flow + max(links' net outflow, 0) + max(E_accepted, 0)) / (its sump cells x area), floored at 0; V the booked end volumes,
    E the retained iterate's accepted exchange (relative 1e-12)."""
    V_seg, t = np.asarray(V_seg, float), np.asarray(times, float)
    why = []
    if len(recs) != t.size - 1 or len(accepted) != len(recs):
        why.append(f"{len(recs)} records and {len(accepted)} exchanges for {t.size - 1} chunks")
    for k_, (rec, ex) in enumerate(zip(recs, accepted)):
        if not rec or rec.get("cap_m_d") is None:
            why.append(f"chunk {k_}: no exported cap")
            continue
        dt = float(t[k_ + 1] - t[k_])
        V = V_seg[k_ + 1]
        h_now = net.h_of_V(V)
        q_out, _ = net.outlet_flows(h_now)
        q_link = net.net_link_inflow(h_now)
        want = {}
        for kk, s_ in enumerate(net.segments):
            cs = seg_sump.get(s_.sid, [])
            if not cs:
                continue
            q_seg = float(sum(q_out[m_] for m_, (idx, _o) in enumerate(net.outlets) if idx == kk))
            q_extra = max(-float(q_link[kk]), 0.0) + max(float(ex[kk]), 0.0)
            cap = ((s_.V_max - V[kk]) / dt + q_seg + q_extra) / (len(cs) * area)
            for c_ in cs:
                want[tuple(c_)] = max(cap, 0.0)
        for c_, got in zip(rec["cells"], rec["cap_m_d"]):
            w_ = want.get(tuple(c_))
            if w_ is None or not _close(got, w_, rel=1e-12, abs_=1e-18):
                why.append(f"chunk {k_} cell {tuple(c_)}: exported {got!r} against recomputed {w_!r}")
    return dict(pass_=not why, why=why[:20], n_why=len(why), chunks=len(recs))


# ---- §11-5, §12-3: the M2 meters on the FO runs ---------------------------------------------------------------------------------------
def meter_geom(case):
    """W4b-2q's meter geometry and region R (rep_geom) for an FO case's own host (its soil's porosity); FO only -- the reader is FO-fixed."""
    q = u.q
    sp = case_spec(case)
    if sp["kind"] != "rc_fo":
        raise ValueError(f"{case}: the M2 meter reader is fixed to the FO network (§12-3)")
    cfg = sp["cfg"]
    if getattr(cfg, "frac_soil", None) is not None:
        raise ValueError("a porosity field: the meter's storage assumes a uniform phi")
    shape = (cfg.nz, cfg.ny, cfg.nx)
    g_ = q.host_geom(cfg.dx, cfg.dy, cfg.thick_k(), ph.vg_of(cfg).theta_s, ph.SS, cfg.H / cfg.nz, shape)
    rm = q.rowmap_of(cfg.sealed_mask(), top=cfg.nz - 1, col=q.r.REP_COL, nrow=q.NROW, shape=shape)
    return g_, q.region_of(rm, top=cfg.nz - 1)


def source_mapping(wd, cfg):
    """§12-3: every native source field (src*.pfb) of the run -- nothing in the sealed trench cells (R's lower cells), and in the top layer
    only the sump top cells (the M49 sink), so that the meter's src_R is the sump sink."""
    from parflow.tools.io import read_pfb
    sealed = cfg.sealed_mask()
    sump = {tuple(c_) for c_ in cfg.sump_cells}
    files = sorted(f_ for f_ in os.listdir(wd) if f_.startswith("src") and f_.endswith(".pfb"))
    n_sealed, outside = 0, set()
    for f_ in files:
        fld = np.asarray(read_pfb(os.path.join(wd, f_)))
        for k_, j_, i2 in np.argwhere(fld != 0.0):
            n_sealed += int(sealed[k_, j_, i2])
            if k_ == cfg.nz - 1 and (int(j_), int(i2)) not in sump:
                outside.add((int(j_), int(i2)))
    return dict(pass_=bool(files and n_sealed == 0 and not outside), files=len(files), sealed_nonzero=n_sealed, top_outside=sorted(outside))


def piece_meter_link(recs, piece_rows, pieces_npz, R, tol=1e-12):
    """§12-3: per piece and per region row (one sump cell per row on FO), the piece's booked capture (the M49 read-back) plus its metered source
    (the piece meter's src_R summed over its steps) within 1e-12 m^3; every piece row metered, every row present. The chunk-level identity
    (the booked capture R plus the pieces' sources, per row) is reported beside it."""
    z_ = np.load(pieces_npz) if os.path.exists(pieces_npz) else None
    R = np.asarray(R, float)
    why, worst, by_chunk, nrow = [], 0.0, {}, None
    if z_ is None:
        return dict(pass_=False, why=["no piece meter"])
    want = sorted((c_, p_) for c_, rec in enumerate(recs or []) for p_ in range(len((rec or {}).get("pieces") or [])))   # finding 5
    got = [(int(x["chunk"]), int(x["piece"])) for x in piece_rows]
    if not want or sorted(got) != want or len(set(got)) != len(got):
        why.append(f"the piece rows ({len(got)}, {len(set(got))} unique) are not the M49 records' {len(want)} (chunk, piece) pairs")
    nkey = sum(1 for kk in z_.files if kk.endswith("_cls_src_R"))
    if nkey != len(want):
        why.append(f"the piece meter holds {nkey} pieces against {len(want)}")
    for q_, x in enumerate(piece_rows):
        c_, p_ = int(x["chunk"]), int(x["piece"])
        key = f"c{q_:04d}_cls_src_R"
        if key not in z_.files:
            why.append(f"piece {q_} (chunk {c_}, piece {p_}): not metered")
            continue
        src = np.asarray(z_[key], float).sum(axis=0)
        nrow = src.size if nrow is None else nrow
        rec = recs[c_] if 0 <= c_ < len(recs) else None
        pc = ((rec or {}).get("pieces") or [None] * (p_ + 1))[p_] if rec else None
        cap = (pc or {}).get("capture_m3")
        cells = (rec or {}).get("cells") or []
        if cap is None or len(cap) != len(cells) or sorted(int(cc[0]) for cc in cells) != list(range(src.size)):
            why.append(f"piece {q_}: no read-back for every row")
            continue
        for cc, cv in zip(cells, cap):
            d_ = abs(float(cv) + float(src[int(cc[0])]))
            worst = max(worst, d_)
            if not d_ <= tol:
                why.append(f"piece {q_} row {int(cc[0])}: capture {cv!r} + src_R {float(src[int(cc[0])])!r} = {d_:.3g} m3")
        by_chunk[c_] = by_chunk.get(c_, 0.0) + src
    ch = [float(np.abs(R[c_ + 1, :s_.size] + s_).max()) for c_, s_ in by_chunk.items() if c_ + 1 < R.shape[0]]
    return dict(pass_=not why, why=why[:20], n_why=len(why), pieces=len(piece_rows), rows=(nrow or 0), max_abs_m3=worst,
                chunk_level_max_m3=(max(ch) if ch else None), tol_m3=tol)


def sink_report(pieces_npz, n):
    """§12-3: 'sink against infiltration' -- per region row and native step, the sump sink (-cls_src_R) against the infiltration out of the pond
    (cls_infil); totals per row, the steps where the sink exceeds the infiltration, the largest excess, the total ratio. Not a cell balance."""
    z_ = np.load(pieces_npz)
    S_, I_ = [], []
    for q_ in range(int(n)):
        if f"c{q_:04d}_cls_src_R" in z_.files:
            S_.append(-np.asarray(z_[f"c{q_:04d}_cls_src_R"], float))
            I_.append(np.asarray(z_[f"c{q_:04d}_cls_infil"], float))
    if not S_:
        return dict(label="sink against infiltration (not a cell balance)", n_pieces=0)
    S, I = np.vstack(S_), np.vstack(I_)
    ex = S - I
    return dict(label="sink against infiltration (not a cell balance)", n_pieces=len(S_), n_steps_rows=int(S.size),
                sink_by_row_m3=[float(x) for x in S.sum(axis=0)], infil_by_row_m3=[float(x) for x in I.sum(axis=0)],
                n_sink_above_infil=int(np.sum(ex > 1e-15)), max_sink_minus_infil_m3=float(ex.max()),
                ratio_total=(float(S.sum() / I.sum()) if I.sum() != 0 else None))


# ---- §3.4, §11-6, §12-7 (T8): A-R, the references' tolerance pair ----------------------------------------------------------------------
import time                                                        # noqa: E402

import extract_reference_series as er                             # noqa: E402  (the references' own meters)
import feature_analysis as fa                                      # noqa: E402

AR_RUNS = os.path.expanduser("~/parflow-runs/trench_v1/runs")
AR_SUMS = os.path.expanduser("~/parflow-runs/trench_v1/summaries")
AR_DEADLINE_S = 3 * 3600.0                                         # §7, §11-10: each chain
TOLK = "Solver.Nonlinear.ResidualTol"
_V8P, _V4P = ("s1", "gap", "s2", "rec"), ("storm", "rec")


def _v4tag(kind, soil, ic):
    mid = "well0.25_nogw" if kind == "rc" else "fo_toe0.35"
    return f"{soil}_feat_w0.3_td0.3_{mid}_ic{dict(dry='-150', wet='-3.3')[ic]}_sd0.6_h3_g48x20x48"


AR_REFS = ([dict(ref="v8_open", tag="clay_feat_w0.3_sb1_pad_ps0.1_2storm_g48x24x16", family="pad", phases=_V8P, series="bp1_2s_open"),
            dict(ref="v8_amp", tag="clay_feat_w0.3_sb3_pad_ps0.1_2storm_g48x24x16", family="pad", phases=_V8P, series="bp1_2s_amp")]
           + [dict(ref=f"{kd}_{s}_{i}", tag=_v4tag(kd, s, i), family="rc", phases=_V4P, series=f"rc_{s}_{i}_{'ref' if kd == 'rc' else 'ctl'}")
              for kd in ("rc", "rc_fo") for s in ("loam", "clay") for i in ("dry", "wet")])   # §12-7's order
AR_Q = {r_["ref"]: (("ratio", "s_eq") if r_["ref"] == "v8_open" else ("gain",) if r_["ref"] == "v8_amp" else ("R",)) for r_ in AR_REFS}
_RR, _RC = w2.V4_REF_R, w2.V4_REF_R_CTL
AR_TOL = {("v8_open", "ratio"): min(1.2225 - 1.07, 1.37 - 1.2225) / 3, ("v8_open", "s_eq"): (0.9870 - 0.98) / 3,   # §3.4: the registered
          ("v8_amp", "gain"): (0.05 - 0.0166) / 3}                                                               # values, unrounded / 3
for _s in ("clay", "loam"):
    for _i in ("dry", "wet"):
        AR_TOL[(f"rc_{_s}_{_i}", "R")] = ((_RR[(_s, "dry")] - _RR[(_s, "wet")]) / 3 if _s == "clay"
                                          else (w2.V4_LOAM_TOL * _RR[("loam", "wet")] - (_RR[("loam", "dry")] - _RR[("loam", "wet")])) / 3)
        AR_TOL[(f"rc_fo_{_s}_{_i}", "R")] = (_RR[(_s, _i)] - _RC[(_s, _i)]) / 3
AR_REBUILT = ("times", "press", "theta", "overlandsum", "vely_plane", "vely_mode", "vely_missing")
AR_SERIES_KEYS = ("times", "s_drain", "vessel_V", "vessel_S", "cq_cum", "recharge", "recharge_end")


def ar_by_ref(ref):
    return next(dict(r_) for r_ in AR_REFS if r_["ref"] == ref)


def ar_registry(runs=AR_RUNS):
    """§11-6: every reference's phase decks in the archive -- each at its archived ResidualTol; the first phase reads no file; each later phase
    reads only its predecessor's final press (a restart dependency)."""
    why, decks, deps, tols = [], 0, 0, set()
    for r_ in AR_REFS:
        d_ = os.path.join(runs, r_["tag"])
        for n_, p_ in enumerate(r_["phases"]):
            pdb = os.path.join(d_, f"{r_['tag']}_{p_}.pfidb")
            if not os.path.exists(pdb):
                why.append(f"{r_['ref']} {p_}: no deck")
                continue
            db = pf_logs.read_pfidb(pdb)
            decks += 1
            tols.add(db.get(TOLK))
            files = [x for k_, x in db.items() if k_.endswith(".FileName")]
            if n_ == 0:
                if files:
                    why.append(f"{r_['ref']} {p_}: the first phase reads {files}")
            else:
                pre = f"{r_['tag']}_{r_['phases'][n_ - 1]}.out.press."
                if not (len(files) == 1 and files[0].startswith(pre) and db.get("ICPressure.Type") == "PFBFile" and os.path.exists(os.path.join(d_, files[0]))):
                    why.append(f"{r_['ref']} {p_}: not a restart from its predecessor's press ({files})")
                else:
                    deps += 1
    return dict(pass_=not why and decks == 24 and deps == 14, why=why, decks=decks, restart_dependent=deps, tolerances=sorted(tols))


def ar_deck(db, factor=10.0):
    """§3.4: the archived deck with ResidualTol `factor` times tighter (read from the deck); nothing else changed."""
    new = dict(db)
    new[TOLK] = repr(float(db[TOLK]) / float(factor))
    return new, {TOLK: (db[TOLK], new[TOLK])}


def ar_deck_check(arch, new, factor=10.0):
    """T8: the written deck differs from the archived one in ResidualTol only, which is the archived value / factor."""
    arch, new = dict(arch), dict(new)
    other = sorted(k_ for k_ in set(arch) | set(new) if k_ != TOLK and arch.get(k_) != new.get(k_))
    tol_ok = TOLK in arch and TOLK in new and new[TOLK] == repr(float(arch[TOLK]) / float(factor)) and new[TOLK] != arch[TOLK]
    return dict(pass_=bool(not other and tol_ok), other_keys=other[:10], tol=(arch.get(TOLK), new.get(TOLK)))


def ar_archived_summary(tag, sums=AR_SUMS):
    return fa.load(os.path.join(sums, f"trench_{tag}.npz"))


def rebuild_summary(run_dir, tag, phases, Z):
    """The deck script's summary (its _read_series and phase concatenation) rebuilt from a chain's outputs: per phase the press, theta = the
    phase's porosity output x satur, the overland sums and the meter plane's vely (pad: the face meter_jpair[1]; FO: the last interior face);
    each later phase's shared t = 0 frame dropped; the times t_off + i x DumpInterval, t_off the earlier phases' StopTime. Every other entry
    is the archived construction `Z`."""
    from parflow.tools.io import read_pfb
    NX, NY, NZ = (np.asarray(Z[k_]).size for k_ in ("x", "y", "z"))
    pad_on, fo_on = bool(np.asarray(Z["pad_on"])), bool(np.asarray(Z["fo_mode"]))
    vely_on = pad_on or fo_on
    ja, jb = ((int(np.asarray(Z["meter_jpair"])[0]), int(np.asarray(Z["meter_jpair"])[1])) if pad_on else (NY - 2, NY - 1))
    all_t, all_p, all_th, all_os, all_v = [], [], [], [], []
    vmode, vmiss, t_off = ("off" if not vely_on else "absent"), 0, 0.0
    for pn in phases:
        run = f"{tag}_{pn}"
        db = pf_logs.read_pfidb(os.path.join(run_dir, f"{run}.pfidb"))
        dump, stop = float(db["TimingInfo.DumpInterval"]), float(db["TimingInfo.StopTime"])
        files = sorted((f_ for f_ in os.listdir(run_dir) if f_.startswith(f"{run}.out.press.") and f_.endswith(".pfb")),
                       key=lambda p_: int(p_.split(".")[-2]))
        if not files:
            raise ValueError(f"{run}: no pressure output")
        por = np.asarray(read_pfb(os.path.join(run_dir, f"{run}.out.porosity.pfb")))
        ts, ps, ths, oss, vs = [], [], [], [], []
        for pf in files:
            i2 = int(pf.split(".")[-2])
            P = np.asarray(read_pfb(os.path.join(run_dir, pf)))
            S_ = np.asarray(read_pfb(os.path.join(run_dir, f"{run}.out.satur.{i2:05d}.pfb")))
            ts.append(i2 * dump)
            ps.append(P.copy())
            ths.append(por * S_)
            of = os.path.join(run_dir, f"{run}.out.overlandsum.{i2:05d}.pfb")
            oss.append(np.asarray(read_pfb(of)) if os.path.exists(of) else np.zeros((1, NY, NX)))
            if vely_on:
                vf = os.path.join(run_dir, f"{run}.out.vely.{i2:05d}.pfb")
                if os.path.exists(vf):
                    V = np.asarray(read_pfb(vf))
                    if V.shape[1] == NY + 1:
                        vmode = "faces"
                        vs.append(V[:, jb, :].copy())
                    else:
                        vmode = "cells"
                        vs.append(0.5 * (V[:, ja, :] + V[:, jb, :]))
                else:
                    vmiss += 1
                    vs.append(np.zeros((NZ, NX)))
        k0 = 0 if not all_t else 1
        all_t.append(t_off + np.array(ts, float)[k0:])
        all_p.append(np.array(ps, float)[k0:])
        all_th.append(np.array(ths, float)[k0:])
        all_os.append(np.array(oss, float)[k0:])
        if vely_on:
            all_v.append(np.array(vs, float)[k0:])
        t_off += stop
    S = dict(Z)
    S.update(times=np.concatenate(all_t), press=np.concatenate(all_p, axis=0), theta=np.concatenate(all_th, axis=0),
             overlandsum=np.concatenate(all_os, axis=0),
             vely_plane=(np.concatenate(all_v, axis=0) if vely_on else np.zeros((0, NZ, NX))), vely_mode=np.asarray(vmode), vely_missing=np.asarray(vmiss))
    return S


def ar_quantities(ser, ref):
    """The registered quantities from a reference's series (W4b-2's ref_v8 meters; R = the soil recharge at t_end)."""
    t = np.asarray(ser["times"], float)
    if ref == "v8_open":
        return dict(ratio=float(w2.cq_windows(t, ser["cq_cum"])["ratio"]), s_eq=float(np.asarray(ser["vessel_S"], float)[w2._exact_index(t, 0.5)]))
    if ref == "v8_amp":
        return dict(gain=float(w2.storm2_gain(t, np.asarray(ser["vessel_V"], float), float(ser["s_drain"]))["formula"]))
    return dict(R=float(ser["recharge_end"]))


def ar_baseline(ref):
    """§11-6: the meter on the archived local output -- the summary rebuilt from the archived outputs equals the archived summary, and the
    series extracted from it equals the banked local series (validation/sanity/reference_series) array for array."""
    r_ = ar_by_ref(ref)
    Z = ar_archived_summary(r_["tag"])
    S = rebuild_summary(os.path.join(AR_RUNS, r_["tag"]), r_["tag"], r_["phases"], Z)
    why = [f"rebuilt {k_} differs from the archived summary" for k_ in AR_REBUILT if k_ in Z and not v._arr_eq(S[k_], Z[k_])]
    ser = er.extract(S, r_["family"])
    bank = np.load(os.path.join(w2.SERIES, r_["series"] + ".npz"), allow_pickle=True)
    for k_ in AR_SERIES_KEYS:
        if k_ in bank.files and (k_ not in ser or not v._arr_eq(np.asarray(ser[k_], float), np.asarray(bank[k_], float))):
            why.append(f"series {k_} differs from the banked local series")
    return dict(pass_=not why, why=why, q=ar_quantities(ser, ref), series=r_["series"])


def ar_reading(ref, q_local, q_tight):
    """§3.4, §11-6: a reference stands when each registered quantity it supplies changes (tightened - local archive) by at most one third of
    the smallest margin of a criterion that uses it (unrounded, from the registered constants); a missing value does not stand."""
    by = {}
    for q_ in AR_Q[ref]:
        a_, b_ = (q_local or {}).get(q_), (q_tight or {}).get(q_)
        tol = AR_TOL[(ref, q_)]
        d_ = abs(float(b_) - float(a_)) if (_finite_num(a_) and _finite_num(b_)) else None
        by[q_] = dict(local=a_, tightened=b_, change=d_, tol=tol, stands=bool(d_ is not None and d_ <= tol))
    return dict(ref=ref, stands=bool(by and all(x["stands"] for x in by.values())), by_q=by)


def ar_runner(name, d_, limit_s):
    """One phase deck: `$PARFLOW_DIR/bin/run <name> 1` in its own process group, bounded (W4b-2k's run_replay_bounded); complete = rc 0, not
    capped, the step table at the deck's StopTime."""
    return k.run_replay_bounded(d_, name, limit_s)


def ar_chain(out, key, arch_root, tag, phases, runner=ar_runner, deadline_s=AR_DEADLINE_S):
    """§11-6: one reference's chain in a fresh directory -- each phase's deck the archived one with ResidualTol / 10 (checked), run in order;
    a later phase's restart is its tightened predecessor's final press, read in the chain directory (never the archive's; hashed); the chain
    is complete only when every phase is. The deadline covers the whole chain."""
    import hashlib as _h
    cd = os.path.join(out, f"AR_{key}")
    if os.path.exists(cd):
        raise SystemExit(f"{cd} exists: a chain directory is fresh")
    os.makedirs(cd)
    t0 = time.perf_counter()
    recs, why = [], []
    for p_ in phases:
        name = f"{tag}_{p_}"
        arch_db = pf_logs.read_pfidb(os.path.join(arch_root, tag, f"{name}.pfidb"))
        new, ch = ar_deck(arch_db)
        u.q.write_db(os.path.join(cd, f"{name}.pfidb"), new)
        chk = ar_deck_check(arch_db, pf_logs.read_pfidb(os.path.join(cd, f"{name}.pfidb")))
        ics = [x for k_, x in new.items() if k_.endswith(".FileName")]
        missing = [f_ for f_ in ics if not os.path.exists(os.path.join(cd, f_))]
        rsha = (_h.sha256(open(os.path.join(cd, ics[0]), "rb").read()).hexdigest() if (len(ics) == 1 and not missing) else None)
        rec = dict(phase=p_, name=name, deck=chk, changed={k_: list(x) for k_, x in ch.items()}, restart=ics, restart_sha256=rsha)
        recs.append(rec)
        if not chk["pass_"] or missing:
            why.append(f"{name}: " + ("the deck check fails" if not chk["pass_"] else f"its restart is missing in the chain ({missing})"))
            break
        rem = float(deadline_s) - (time.perf_counter() - t0)
        if rem <= 0.0:
            why.append(f"{name}: the chain's deadline passed before its launch")
            break
        rr = runner(name, cd, rem)
        rec["run"] = rr
        if not rr.get("complete"):
            why.append(f"{name}: not complete (rc {rr.get('rc')}, capped {rr.get('capped')})")
            break
    complete = bool(not why and len(recs) == len(phases) and all((x.get("run") or {}).get("complete") for x in recs))
    return dict(ref=key, tag=tag, dir=cd, complete=complete, why=why, phases=recs, wall_s=time.perf_counter() - t0, deadline_s=float(deadline_s))


# ---- §3.5, §4.2, §7, §11-3, §11-8, §11-10, §12-4, §12-6 (T10a): the driver's decisions ---------------------------------------------------------
ALLOW_S = dict(A=30 * 3600.0, B=50 * 3600.0)                       # §11-10: the native allowances (the meters are outside them)
CAP_S = dict(A0a=75 * 60.0, A0b=75 * 60.0, A4=3 * 3600.0, A2=6 * 3600.0, A3=6 * 3600.0, A1=2 * 3600.0)   # §11-10: run + its control
_L1_CAP = dict(rc_fo=3 * 3600.0, rc=6 * 3600.0, v8=2 * 3600.0)     # §7: an L1 run's deadline by family
_L1_PRED = dict(rc_fo=3600.0, rc=2 * 3600.0, v8=40 * 60.0)         # §7: an L1 run's predicted wall
M_DEADLINE_S = dict(L1=30 * 60.0, L2=60 * 60.0)                    # §12-7: an M2 meter's deadline
T_FILL = dict(A1=0.075, A3=0.27)                                   # §11-8: P4's first wetting (V8; RC clay dry)
OUTCOME_ORDER = ("not readable", "chunk-sensitive", "numerically unresolved", "fail", "pass")


def _family(case):
    return "v8" if case.startswith("v8") else ("rc_fo" if case.startswith("rc_fo") or case == "FOw" else "rc")


def cap_of(run):
    """§7: a stage B run's hard deadline -- an L1 run its family's (FO 3 h, RC 6 h, V8 2 h); an L2 run 3 x its prediction, 2 x L1's."""
    case, lv = run
    fam = _family(case)
    return _L1_CAP[fam] if lv == "L1" else 3.0 * 2.0 * _L1_PRED[fam]


def deadline_for(cap_s, stage, used_s):
    """§11-10: min(the launch's cap, the stage's allowance left), never negative."""
    return max(0.0, min(float(cap_s), ALLOW_S[stage] - float(used_s)))


def _screen_ok(s_):
    return bool(isinstance(s_, dict) and s_.get("pass_") is True and all((s_.get(k_) or {}).get("pass_") is True for k_ in ("S1", "S2", "S3", "S4", "S5")))


def sa_table(A0, screens, refs):
    """§3.5 with §11-7 and §12-6: per rung, 'proceeds' when A0 passes, its screen arms pass S1-S5 and its references stand; otherwise
    'not run (screen)' (A0 or an arm read and failing), 'not run (allowance)' (a member not attempted), 'not run (reference)' (a reference that
    does not stand or whose chain is incomplete), in that precedence. Whole-rung: one failure blocks the rung."""
    out = {}
    for rung, arms, rr in (("V8", ("A1",), ("v8_open", "v8_amp")), ("V4", ("A2", "A3", "A4"), tuple(r_["ref"] for r_ in AR_REFS if not r_["ref"].startswith("v8")))):
        failing, missing, badref = [], [], []
        if A0 is None:
            missing.append("A0")
        elif not A0.get("pass_"):
            failing.append("A0")
        for a_ in arms:
            s_ = (screens or {}).get(a_)
            if s_ is None:
                missing.append(a_)
            elif not _screen_ok(s_):
                failing.append(a_)
        for r_ in rr:
            x = (refs or {}).get(r_) or {}
            if not (x.get("complete") and x.get("stands") is True):
                badref.append(r_)
        oc = ("not run (screen)" if failing else "not run (allowance)" if missing else "not run (reference)" if badref else "proceeds")
        out[rung] = dict(proceeds=oc == "proceeds", outcome=oc, failing=failing, not_attempted=missing, references_not_standing=badref)
    return out


CRITERIA = dict(
    v8_ratio=dict(passes=lambda q: w2.V8_CRIT["ratio"][0] <= q <= w2.V8_CRIT["ratio"][1],
                  d=lambda q: min(abs(q - w2.V8_CRIT["ratio"][0]), abs(q - w2.V8_CRIT["ratio"][1]))),
    v8_s_eq=dict(passes=lambda q: q >= w2.V8_CRIT["s_eq_min"], d=lambda q: abs(q - w2.V8_CRIT["s_eq_min"])),
    v8_gain=dict(passes=lambda q: q <= w2.V8_CRIT["gain_max"], d=lambda q: abs(q - w2.V8_CRIT["gain_max"])),
    v4_rc_gt_fo=dict(passes=lambda q: q > 0.0, d=lambda q: abs(q)),
    v4_clay=dict(passes=lambda q: q > 0.0, d=lambda q: abs(q)),
    v4_loam=dict(passes=lambda q: q < w2.V4_LOAM_TOL, d=lambda q: abs(q - w2.V4_LOAM_TOL)))


def criterion_outcome(name, q1, q2, readable):
    """§12-4: 1 not readable (a contributing run or its books fail, or a q is missing); 2 chunk-sensitive (the predicate differs between L1 and
    L2); 3 numerically unresolved (|q1 - q2| > min(d(q1), d(q2)) / 3, any nonzero change when that minimum is 0); 4 pass or fail."""
    C = CRITERIA[name.split(":")[0]]
    base = dict(q1=q1, q2=q2)
    if not readable or not (_finite_num(q1) and _finite_num(q2)):
        return dict(base, outcome="not readable")
    p1, p2 = bool(C["passes"](q1)), bool(C["passes"](q2))
    if p1 != p2:
        return dict(base, outcome="chunk-sensitive", passes=[p1, p2])
    m_ = min(C["d"](q1), C["d"](q2))
    diff = abs(float(q1) - float(q2))
    if (m_ == 0.0 and diff > 0.0) or diff > m_ / 3.0:
        return dict(base, outcome="numerically unresolved", change=diff, d_min=m_)
    return dict(base, outcome=("pass" if p1 else "fail"), change=diff, d_min=m_)


def _combine(outcomes):
    """A conjunction's outcome (V4's R_RC > R_FO in all four cases): the first of OUTCOME_ORDER among its components'."""
    for o_ in OUTCOME_ORDER:
        if o_ in outcomes:
            return o_
    return "not readable"


def v4_q(R):
    """§12-4's q per V4 criterion from the eight runs' R at one level (None where a run is missing or a denominator is not positive)."""
    out = {}
    g_ = lambda c_: (R or {}).get(c_)                                # noqa: E731
    for s_ in ("clay", "loam"):
        for i2 in ("dry", "wet"):
            a_, b_ = g_(f"rc_{s_}_{i2}"), g_(f"rc_fo_{s_}_{i2}")
            out[f"v4_rc_gt_fo:{s_}_{i2}"] = (float(a_) - float(b_)) if (_finite_num(a_) and _finite_num(b_)) else None
    a_, b_ = g_("rc_clay_dry"), g_("rc_clay_wet")
    out["v4_clay"] = (float(a_) - float(b_)) if (_finite_num(a_) and _finite_num(b_)) else None
    a_, b_ = g_("rc_loam_dry"), g_("rc_loam_wet")
    out["v4_loam"] = (abs(float(a_) - float(b_)) / float(b_)) if (_finite_num(a_) and _finite_num(b_) and float(b_) > 0.0) else None
    return out


def _run_readable(x, keys, tol):
    """A contributing run: present, S1-S5 passed, each of its decision windows' books within tol."""
    if not x or not _screen_ok(x.get("screen")):
        return False
    bk = x.get("books") or {}
    return all(_finite_num(bk.get(k_)) and abs(float(bk[k_])) <= tol for k_ in keys)


def v4_criteria(runs):
    """§4.2, §11-3, §12-4 for V4: each criterion's runs at L1 and L2 (S1-S5, the window (0, 0.9) d within 1.33505e-2 m^3 each and jointly);
    q from v4_q; the outcome in §12-4's order; R_RC > R_FO combined over its four cases."""
    tol, wk = TOL_BOOKS["V4"], _wkey(0.0, w.T_END)
    comps = {f"v4_rc_gt_fo:{s_}_{i2}": (f"rc_{s_}_{i2}", f"rc_fo_{s_}_{i2}") for s_ in ("clay", "loam") for i2 in ("dry", "wet")}
    comps.update(v4_clay=("rc_clay_dry", "rc_clay_wet"), v4_loam=("rc_loam_dry", "rc_loam_wet"))
    q = {lv: v4_q({c_: ((runs or {}).get((c_, lv)) or {}).get("R") for c_ in V4_CASES}) for lv in ("L1", "L2")}
    res = {}
    for nm, members in comps.items():
        ok = True
        for lv in ("L1", "L2"):
            xs = [(runs or {}).get((c_, lv)) for c_ in members]
            if not all(_run_readable(x, (wk,), tol) for x in xs):
                ok = False
            elif sum(abs(float(x["books"][wk])) for x in xs) > tol:
                ok = False
        res[nm] = dict(criterion_outcome(nm, q["L1"][nm], q["L2"][nm], ok), runs=list(members))
    four = {k_: x for k_, x in res.items() if k_.startswith("v4_rc_gt_fo:")}
    out = {k_: x for k_, x in res.items() if not k_.startswith("v4_rc_gt_fo:")}
    out["v4_rc_gt_fo"] = dict(outcome=_combine([x["outcome"] for x in four.values()]), components=four)
    return out


def v8_criteria(runs):
    """§4.2, §11-3, §12-4 for V8: the open run's ratio (CQ_1 finite and positive) and S_eq(0.50), the blocked run's gain; each run's decision
    windows (0, 0.5), (0.5, 1.0), (0, 1.1) d within 3.4615e-4 m^3, the blocked run's (0, t_max) too; §12-4's order on L1 and L2."""
    tol = TOL_BOOKS["V8"]
    wins = tuple(_wkey(a_, b_) for a_, b_ in WINDOWS["V8"])
    out = {}
    for nm, case, key, extra in (("v8_ratio", "v8_open", "ratio", ()), ("v8_s_eq", "v8_open", "s_eq_0p5", ()), ("v8_gain", "v8_amp", "gain_formula", ("0-t_max",))):
        xs = {lv: (runs or {}).get((case, lv)) for lv in ("L1", "L2")}
        ok = all(_run_readable(xs[lv], wins + extra, tol) for lv in ("L1", "L2"))
        if nm == "v8_ratio":
            ok = ok and all(_finite_num(((xs[lv] or {}).get("read") or {}).get("cq_1")) and float(xs[lv]["read"]["cq_1"]) > 0.0 for lv in ("L1", "L2"))
        qq = [((xs[lv] or {}).get("read") or {}).get(key) for lv in ("L1", "L2")]
        out[nm] = dict(criterion_outcome(nm, qq[0], qq[1], ok), run=case)
    return out


_UNSCORED = ("not readable", "numerically unresolved")


def _unscored_outcome(o_):
    return o_ is None or o_ in _UNSCORED or str(o_).startswith("not run") or str(o_).startswith("not attempted")


def score(name, inp):
    """§12-6's table: 'hit', 'miss' or 'unscored' for P1-P8 from the readings `inp`."""
    if name == "P1":
        r_ = [inp.get("A0a"), inp.get("A0b")]
        return "miss" if "fail" in r_ else ("unscored" if None in r_ else "hit")
    if name in ("P2", "P3"):
        x = inp.get("A4" if name == "P2" else "A2")
        if not x or not x.get("read"):
            return "unscored"
        ok = bool(x.get("screen")) and (name == "P2" or (_finite_num(x.get("wall_per_chunk")) and float(x["wall_per_chunk"]) <= 40.0))
        return "hit" if ok else "miss"
    if name == "P4":
        a_, c_ = inp.get("A1"), inp.get("A3")
        if not (a_ and a_.get("read") and c_ and c_.get("read")):
            return "unscored"
        return "hit" if (a_.get("early_flag") and c_.get("early_flag")) else "miss"
    if name in ("P5", "P6"):
        rs = list(inp.get("refs") or [])
        if any(x.get("complete") and x.get("stands") is False for x in rs):
            return "miss"
        if not rs or any(not x.get("complete") for x in rs):
            return "unscored"
        return "hit" if all(x.get("stands") is True for x in rs) else "miss"
    if name == "P7":
        r_, s_ = inp.get("v8_ratio"), inp.get("v8_s_eq")
        if _unscored_outcome(r_) or _unscored_outcome(s_):
            return "unscored"
        return "hit" if (r_ == "pass" and s_ == "fail") else "miss"
    if name == "P8":
        os_ = [inp.get(k_) for k_ in ("v4_rc_gt_fo", "v4_clay", "v4_loam")]
        if any(_unscored_outcome(o_) for o_ in os_):
            return "unscored"
        return "hit" if all(o_ == "pass" for o_ in os_) else "miss"
    raise ValueError(f"not a prediction: {name!r}")


def early_flag(times, fb_flag, t_fill):
    """§11-8, §12-6: a flagged chunk that starts before t_fill (a chunk straddling t_fill counts); fb_flag row k + 1 is chunk k's."""
    t, f_ = np.asarray(times, float), np.asarray(fb_flag, bool)
    return bool(any(f_[k_ + 1] and t[k_] < float(t_fill) - 1e-12 for k_ in range(min(t.size - 1, f_.size - 1))))


def stream_flags(wd):
    """Landed review, finding 1: the committed chunks of a run's stream (iterates.jsonl, `chunk_commit` events, their top-level `flagged`) --
    the reading for a run that ended without coupled.npz; None when there is no stream (unknown, not 'no flag')."""
    p_ = os.path.join(wd, "iterates.jsonl")
    if not os.path.exists(p_):
        return None
    com = {}
    for line in open(p_):
        try:
            r_ = json.loads(line)
        except ValueError:
            continue
        if r_.get("event") == "chunk_commit":
            com[int(r_["k"])] = r_
    ks = sorted(com)
    return dict(read=True, chunks=len(ks), flagged=[k_ for k_ in ks if com[k_].get("flagged") is True],
                starts={k_: float(com[k_]["t"]) for k_ in ks}, t_end=(float(com[ks[-1]]["t_end"]) if ks else None))


def early_flag_of(wd, t_fill):
    """§12-6 with finding 1: coupled.npz's flags when the run has it, else the committed stream's; None when neither can be read."""
    p_ = os.path.join(wd, "coupled.npz")
    if os.path.exists(p_):
        zz = np.load(p_, allow_pickle=True)
        return early_flag(zz["times"], zz["fb_flag"], t_fill)
    sf = stream_flags(wd)
    if sf is None:
        return None
    return bool(any(sf["starts"][k_] < float(t_fill) - 1e-12 for k_ in sf["flagged"]))


# ---- §3.3, §11-3, §11-4, §11-5 (T10b): the evidence from a run's archive -----------------------------------------------------------------
EVENTS = dict(V8=(("storm 1", 0.0, 0.3), ("gap", 0.3, 0.5), ("storm 2", 0.5, 0.8), ("recession", 0.8, 1.1)),
              V4=(("storm", 0.0, w.STORM), ("recession", w.STORM, w.T_END)), A0=(("storm", 0.0, c2.T_A), ("recession", c2.T_A, k.T_B)))


def _constructed(case):
    """The case's constructed network: (spec, net, seg_sump, info)."""
    sp = case_spec(case)
    net, ss, _sk, _zr, _sp, _ff, info, _rt = w.chain(sp["cfg"], sp["kind"], sp["S_eff"], profile=G2R["profile"], **(sp["chain_kw"] or {}))
    return sp, net, ss, info


def _rows_of(z_, key="rows"):
    return json.loads(str(z_[key])) if key in z_.files else []


def _books_map(rows, windows, tol, rename=None):
    bw = books_windows(rows, windows, tol)
    out = {(rename or {}).get(k_, k_): x["value"] for k_, x in bw["windows"].items()}
    return out, bw


def run_evidence(wd, case, rec, ctl_dir=None):
    """§3.3's evidence for screen() from one run's archive: the run's end and stops (S1), its flags (S2), the books per decision window, the
    network closure, C_sub over the constructed parts, G-M26 as built and as run, the matched control's books, schedule identity and completeness
    (S3), M47's books, the M49 audit bound to the constructed sump cells, on RC the drywell's books (S4), the exchange gap (S5); reported
    beside them: the iterates and restores, the pond peak against 0.065 m, the rejections and trips, the far share, the event budgets."""
    import w4b1e_timing as tm
    sp = case_spec(case)
    rung = sp["rung"]
    cpl = (rec or {}).get("coupled") or {}
    base = dict(case=case, rung=rung, t_end=float(sp["t_end"]), stopped=(rec or {}).get("stopped"), terminated=bool((rec or {}).get("terminated", False)),
                error=(rec or {}).get("error"))
    zp = os.path.join(wd, "coupled.npz")
    if not os.path.exists(zp):
        sf = stream_flags(wd)                                      # landed review, finding 1: the committed stream's flags
        if sf is None:
            return dict(base, reached=None, why="no coupled.npz")
        return dict(base, reached=None, why="no coupled.npz", chunks=sf["chunks"], n_flagged=len(sf["flagged"]), flagged=sf["flagged"],
                    flags_from="stream")
    z_ = np.load(zp, allow_pickle=True)
    t = np.asarray(z_["times"], float)
    L = json.loads(str(z_["coupler_ledger"]))
    rows = _rows_of(z_)
    fb = np.asarray(z_["fb_flag"], bool)
    wins = WINDOWS.get(rung, ((0.0, float(sp["t_end"])),))
    tol = TOL_BOOKS.get(rung, TOL_BOOKS["V4"])
    _sp, net, seg_sump, info = _constructed(case)
    sids = [s_.sid for s_ in net.segments]
    area = float(sp["cfg"].dx * sp["cfg"].dy)
    m49recs = json.loads(str(z_["m49_pieces"])) if "m49_pieces" in z_.files else []
    pc = g.piece_checks(rows, _rows_of(z_, "piece_rows"), G2R["drain_pieces"], G2R["drain_mode"], m49recs or None)
    lk = (m49_link(m49recs, np.asarray(z_["seg_capture"], float), seg_sump, sids, area) if "seg_capture" in z_.files
          else dict(pass_=False, why=["no M47 capture record"]))
    gm = gm26(case)
    want_V = float(sp["S_eff"]) + (float(sp["capacities"]["S_dw"]) if sp["kind"] == "rc" else 0.0)
    m26_run = _finite_num(cpl.get("V_max_total_m3")) and abs(float(cpl["V_max_total_m3"]) - want_V) <= 1e-9
    dry = None
    if sp["kind"] == "rc":
        dw = [k_ for k_, s_ in enumerate(net.segments) if s_.kind == "drywell"][0]
        lnk = [k_ for k_, ln in enumerate(net.links) if dw in (ln.i, ln.j)][0]
        names = [str(x) for x in z_["part_names"]]
        sl = [q_ for q_, nm in enumerate(names) if nm.startswith(f"dw:{sids[dw]}:")]
        dry = drywell_report(z_, dw, lnk, slice(sl[0], sl[-1] + 1), V_max=float(net.V_max()[dw]))
    control = None
    if ctl_dir is not None:
        cz = os.path.join(ctl_dir, "control.npz")
        crow = _rows_of(np.load(cz, allow_pickle=True)) if os.path.exists(cz) else []
        crec = (rec or {}).get("control") or {}
        control = dict(books=books_windows(crow, ((0.0, float(t[-1])),), tol), schedule_identity=crec.get("schedule_identity"),
                       complete=bool(crow and len(crow) == t.size - 1 and abs(float(crow[-1]["t0"]) + float(crow[-1]["dt"]) - float(t[-1])) <= 1e-9))
    ex_rate = np.asarray(z_["exchange_rate"], float)
    args = (t, z_["V_seg"], z_["network_inflow"], (ex_rate.sum(axis=1) if ex_rate.ndim == 2 else ex_rate), z_["outlet_vol"], z_["return_seg"])
    budgets = {}
    cover = lambda a_, b_: bool(t[0] <= a_ + 1e-9 and t[-1] >= b_ - 1e-9)   # noqa: E731 -- finding 7: the run covers the window
    for nm, a_, b_ in EVENTS.get(rung, ()):
        if not cover(a_, b_):
            budgets[nm] = dict(read=False, why="the run does not cover the window", covered=[float(t[0]), float(min(t[-1], b_))])
            continue
        try:
            budgets[nm] = w2.gap_budget(*args, a_, b_)
        except (ValueError, IndexError) as err:
            budgets[nm] = dict(error=repr(err))
    Vs = np.asarray(z_["V_seg"], float)
    gp = np.asarray(z_["exchange_gap"], float)
    gap_w, gap_c = {}, {}
    for a_, b_ in wins:                                            # §11-4: the gap per decision window [m^3] (row k + 1 = chunk k)
        sel = [k_ for k_ in range(t.size - 1) if t[k_] >= a_ - 1e-9 and t[k_ + 1] <= b_ + 1e-9]
        gap_c[_wkey(a_, b_)] = [float(max(t[0], a_)), float(min(t[-1], b_))]
        gap_w[_wkey(a_, b_)] = float(gp[[k_ + 1 for k_ in sel]].sum()) if (sel and cover(a_, b_)) else None   # finding 7: unreached = unread
    return dict(base, reached=float(t[-1]), chunks=int(t.size - 1), n_flagged=int(fb[1:].sum()), flagged=[int(k_) for k_ in np.flatnonzero(fb[1:])],
                iters_mean=cpl.get("feedback_iters_mean"), iters_max=cpl.get("feedback_iters_max"), host_restores=cpl.get("feedback_host_restores"),
                books=books_windows(rows, wins, tol), network_closure_m3=float(tm.network_closure(z_, L)), c_sub=c_sub(z_, expected_parts(case), n_chunks=int(t.size - 1)),
                m26=dict(pass_=bool(gm["pass_"] and m26_run), as_built=gm, as_run=dict(V_max_total_m3=cpl.get("V_max_total_m3"), want=want_V, ok=bool(m26_run))),
                control=control, m47=d.m47_books(z_, L), m49=dict(pass_=bool(pc["pass_"] and lk["pass_"]), piece_checks=pc, link=lk), drywell=dry,
                gap=gap_gate(L.get("exchange_gap_after"), L.get("exchange")),
                reported=dict(pond_peak_m=cpl.get("pond_peak_m"), pond_peak_over_0p065=(float(cpl["pond_peak_m"]) / 0.065 if _finite_num(cpl.get("pond_peak_m")) else None),
                              rejected=L.get("rejected"), trips_accepted=L.get("trips_accepted"), far_over_wall=cpl.get("far_over_wall"),
                              exchange_wet_m3=L.get("exchange_wet"), exchange_dry_m3=L.get("exchange_dry"), event_budgets=budgets,
                              gap_by_window_m3=gap_w, gap_by_window_covered=gap_c,
                              event_budget_terms="network terms only (dV, inflow, exchange, outlet, return, closure)",
                              gap_after_over_exchange=cpl.get("exchange_gap_after_over_exchange"),
                              sink_against_infiltration=("the M2 meter's record (§12-3)" if sp["kind"] == "rc_fo" else "not available (FO-fixed meter)"),
                              V_drywell_peak_m3=(float(Vs[:, -1].max()) if sp["kind"] == "rc" else None),
                              V_drywell_end_m3=(float(Vs[-1, -1]) if sp["kind"] == "rc" else None), wall_s=(rec or {}).get("wall_s")))


def v8_run_read(wd, case):
    """§2.3: one V8 run's readings -- W4b-2's v8_readings with V_tot = V_net + dS_top, the top storage from the checkpoints (T4); CQ_1 (storm 1's
    plane volume); the books per decision window and, for the blocked run, over (0, t_max) with t_max the sampled time of max V_tot on [0, 0.50];
    the end self-check (§11-9)."""
    sp = case_spec(case)
    z_ = np.load(os.path.join(wd, "coupled.npz"), allow_pickle=True)
    t = np.asarray(z_["times"], float)
    V_net = np.asarray(z_["V_seg"], float).sum(axis=1)
    top = top_series(sp["cfg"], wd, sp["top_cells"], t)
    rd = w2.v8_readings(sp["which"], t, V_net, top, np.asarray(z_["link_vol"], float), sp["S_drain"])
    rd = dict(rd, cq_1=(rd.get("storm1") if sp["which"] == "open" else None))
    rows = _rows_of(z_)
    books, _bw = _books_map(rows, WINDOWS["V8"], TOL_BOOKS["V8"])
    t_max = None
    if sp["which"] == "amp":
        Vt = V_net + (top[:, 1] - top[0, 1])
        i5 = w2._exact_index(t, 0.5)
        t_max = float(t[int(np.argmax(Vt[:i5 + 1]))])
        bm, _bw2 = _books_map(rows, ((0.0, t_max),), TOL_BOOKS["V8"], rename={_wkey(0.0, t_max): "0-t_max"})
        books.update(bm)
    try:
        endc = top_end_check(sp["cfg"], wd, sp["top_cells"])
    except Exception as err:                                       # noqa: BLE001 -- reported
        endc = dict(pass_=False, error=repr(err))
    return dict(read=rd, books=books, t_max=t_max, top_end_check=endc)


def v4_run_read(wd, case):
    """§2.4: one V4 run's R (W4b-2's recharge: ParFlow's storage terms over the soil cells, the end fields against the IC) and its books."""
    sp = case_spec(case)
    cfg = sp["cfg"]
    z_ = np.load(os.path.join(wd, "coupled.npz"), allow_pickle=True)
    p0 = ph.initial_pressure_field(cfg, sp["ic"])
    s0 = ph.saturation_of_pressure(cfg, p0)
    R = w2.recharge(cfg, p0, s0, np.asarray(z_["press"], float), np.asarray(z_["satur"], float), w2.v4_soil_mask(cfg, sp["kind"]))
    books, _bw = _books_map(_rows_of(z_), WINDOWS["V4"], TOL_BOOKS["V4"])
    return dict(R=float(R), books=books)


# ---- §6 T10, §7, §11-8, §11-9, §11-10, §12-6, §12-7: the stages ----------------------------------------------------------------------------
import argparse                                                    # noqa: E402
import glob                                                        # noqa: E402

LOCK = "W4b3_running.lock"
TESTS = ("tests/test_w4b3.py",)
RUN_PATH = g.RUN_PATH + ("parflow/cases/w4b3.py",)
B_ORDER = tuple("_".join(x) for x in B_RUNS["V4"] + B_RUNS["V8"])   # §7: V4 L1 (5), V4 L2 (8), V8 L1 blocked, V8 L2 (2)
A0_CHANGE = dict(A0a="G2r's M41' controls on C_id's 80 chunks (W4b-3 §11-2, §12-1: the controls' identity)",
                 A0b="G2r on the ladder's adaptive rule, the FO window to t_b (W4b-3 §11-2)")
_j, n2 = g.j, v.n2


def _key(x):
    return f"W4b3_{x}"


def _load(out, key):
    p_ = os.path.join(out, key + ".json")
    return json.load(open(p_)) if os.path.exists(p_) else None


def _refuse(out, key):
    if os.path.exists(os.path.join(out, key + ".json")):
        raise SystemExit(f"{key}.json exists (immutable): the stage is not re-run")


def _save(out, key, rec):
    _refuse(out, key)
    os.makedirs(out, exist_ok=True)
    _j._save(out, key, rec)


def _launch(cmd, deadline_s, env=None, cwd=None, log=print):
    """§11-10: the child under its hard deadline (W4b-2d's launch: the process group terminated at the deadline, recorded)."""
    return d.launch(cmd, deadline_s, env=env, cwd=cwd, log=log)


def provenance():
    p_ = d.provenance()
    p_["driver_sha256"] = z._sha_file(os.path.abspath(__file__))
    p_["run_path_status"] = [x for x in h._git("status", "--porcelain", "--", *RUN_PATH).splitlines() if x.strip()]
    return p_


def run_spec(name):
    """A run's name -> its case, level, stage, matched control, cap and FO flag: the A arms by name, stage B's runs as <case>_<level>."""
    if name in ARM_RUN:
        case, lv = ARM_RUN[name]
        return dict(name=name, case=case, lv=lv, stage="A", controlled=name in CONTROLLED, cap_s=CAP_S[name], fo=_family(case) == "rc_fo")
    for c_, lv in B_RUNS["V4"] + B_RUNS["V8"]:
        if name == f"{c_}_{lv}":
            return dict(name=name, case=c_, lv=lv, stage="B", controlled=True, cap_s=cap_of((c_, lv)), fo=_family(c_) == "rc_fo")
    raise SystemExit(f"not a W4b-3 run: {name!r}")


def _rung(case):
    return "V8" if case.startswith("v8") else "V4"


def _crashed(X):
    return str((X or {}).get("outcome", "")).startswith("error")


def b_passed(out):
    B = _load(out, _key("B"))
    if B is None or not B.get("all_pass"):
        raise SystemExit("B has not passed: nothing runs (§7)")
    return B


def manifest_verify(Mf):
    allp = dict(Mf.get("source") or {})
    allp.update(Mf.get("comparators") or {})
    missing = sorted(p_ for p_ in allp if not os.path.isfile(p_))
    now = z.hash_files([p_ for p_ in allp if p_ not in missing])
    changed = sorted(p_ for p_, s_ in now.items() if s_ != allp[p_])
    en = z.exe_now()
    ew = [kk for kk in z.EXE_KEYS if en.get(kk) != ((Mf.get("exe") or {}).get("ref") or {}).get(kk)]
    lw = [] if d.exe_libs() == Mf.get("exe_libs") else ["the executable's libraries differ"]
    cw = [] if _config_sha() == (Mf.get("config") or {}).get("sha256") else ["the configuration differs"]
    why = (["the manifest is empty"] if not allp else []) + ([f"{len(changed)} files changed (first {changed[0]})"] if changed else []) + \
        ([f"{len(missing)} files missing (first {missing[0]})"] if missing else []) + ([f"the executable differs: {ew}"] if ew else []) + lw + cw
    return dict(pass_=not why, why=why, changed=changed[:20], missing=missing[:20], n=len(allp), at=time.strftime("%Y-%m-%dT%H:%M:%S"))


def require_manifest(out, stage):
    """§11-9: the manifest frozen at B verified at every stage's entry; the driver, the run path and the git head as at B."""
    B = b_passed(out)
    Mf = B.get("manifest")
    if not Mf:
        raise SystemExit(f"{stage} refuses: B recorded no manifest")
    v_ = manifest_verify(Mf)
    if not v_["pass_"]:
        raise SystemExit(f"{stage} refuses: the manifest frozen at B does not verify: {v_['why'][:3]}")
    b_, p_ = B.get("provenance") or {}, provenance()
    for kk in ("git_head", "run_path_status", "driver_sha256"):
        if b_.get(kk) != p_.get(kk):
            raise SystemExit(f"{stage} refuses: {kk} differs from B's record: B {b_.get(kk)}, now {p_.get(kk)}")
    return dict(pass_=True, n=v_["n"], at=v_["at"])


def _end_check(out):
    try:
        return manifest_verify(b_passed(out)["manifest"])
    except SystemExit as err:
        return dict(pass_=False, why=[str(err)])


def _config_sha():
    cfg = dict(G2R=G2R, cases={c_: g2r_kw(c_, "L1") for c_ in ("FOw",) + V4_CASES + V8_CASES}, ARM_RUN=ARM_RUN, B_RUNS=B_RUNS, CAP_S=CAP_S,
               ALLOW_S=ALLOW_S, TOL_BOOKS=TOL_BOOKS, AR_TOL={f"{a_}:{b_}": x for (a_, b_), x in AR_TOL.items()}, A0B=[A0B_MAX, A0B_COUNT, A0B_N])
    return hashlib.sha256(json.dumps(z.canon(cfg), sort_keys=True).encode()).hexdigest()


def order_check(out, name):
    """§7, §11-8: stage A's arms in order (A0a, A0b, A4, A2, A3, A1), each after its predecessor's record (a stage crash stops the sequence);
    stage B's runs after B2, only in a rung SA lets proceed, each after its predecessor among those runs."""
    sp = run_spec(name)
    b_passed(out)
    if sp["stage"] == "A":
        seq = list(ORDER_A)
    else:
        if _load(out, _key("B2")) is None:
            raise SystemExit(f"{name} refuses: B2 has not run (§11-9)")
        SA = _load(out, _key("SA")) or {}
        tab = SA.get("table") or {}
        rg = tab.get(_rung(sp["case"])) or {}
        if not rg.get("proceeds"):
            raise SystemExit(f"{name} refuses: the {_rung(sp['case'])} rung is '{rg.get('outcome', 'not read')}' at SA -- not run (§3.5)")
        seq = [n_ for n_ in B_ORDER if (tab.get(_rung(run_spec(n_)["case"])) or {}).get("proceeds")]
    i2 = seq.index(name)
    prev = seq[i2 - 1] if i2 else None
    if prev is not None:
        X = _load(out, _key(prev))
        if X is None:
            raise SystemExit(f"{name} refuses: {prev} has not run (§7's order)")
        if _crashed(X):
            raise SystemExit(f"{name} refuses: {prev} ended in a stage crash ({X.get('outcome')}) -- the sequence stops, Arik's call (§11-8)")
    return dict(prev=prev, stage=sp["stage"])


def used_s(out, stage):
    """§11-10: the stage's native time used -- the launched runs' child walls (run and control together) and, in stage A, the reference chains."""
    names = ORDER_A if stage == "A" else B_ORDER
    tot = 0.0
    for n_ in names:
        L_ = _load(out, _key(f"launch_{n_}"))
        if L_ is not None:
            tot += float((L_.get("child") or {}).get("wall_s") or 0.0)
    if stage == "A":
        for r_ in AR_REFS:
            X = _load(out, _key(f"AR_{r_['ref']}"))
            if X is not None:
                tot += float(X.get("wall_s") or 0.0)
    return tot


def _gates(out, name, deviation, log, fresh_dirs=()):
    for p_ in fresh_dirs:
        if os.path.exists(p_):
            raise SystemExit(f"{p_} exists: a run directory is fresh")
    mv = require_manifest(out, name)
    pw = d.power_gate(deviation, log)
    gb = d.free_gb(out)
    if gb < d.DISK_MIN_GB:
        raise SystemExit(f"{name} refuses: {gb:.0f} GB free, fewer than {d.DISK_MIN_GB:.0f} GB (§11-10)")
    if os.path.exists(os.path.join(out, LOCK)):
        raise SystemExit(f"{os.path.join(out, LOCK)} exists: another native run is running (one at a time, §11-10)")
    return mv, pw, gb


@contextlib.contextmanager
def _locked(out, name):
    lk = os.path.join(out, LOCK)
    fd = os.open(lk, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    os.write(fd, f"{name} {os.getpid()}\n".encode())
    os.close(fd)
    try:
        yield
    finally:
        os.remove(lk)


def stage_run(out, name, deviation=None, log=print, child_cmd=None):
    """§7, §11-10: one run (with its matched control) in a child under caffeinate, its hard deadline min(cap, the stage's allowance left), the
    process group terminated at the deadline; AC, 50 GB, the lock and fresh directories first; the parent writes the run's record only when the
    child wrote none (a termination is a negative screen reading, S1); a run past the allowance is 'not attempted (allowance)'."""
    sp = run_spec(name)
    _refuse(out, _key(name))
    _refuse(out, _key(f"launch_{name}"))
    wd = os.path.join(out, name)
    fresh = (wd, wd + "_ctl") if sp["controlled"] else (wd,)
    for p_ in fresh:
        if os.path.exists(p_):
            raise SystemExit(f"{p_} exists: a run directory is fresh")
    oc = order_check(out, name)
    mv, pw, gb = _gates(out, f"run {name}", deviation, log)
    used = used_s(out, sp["stage"])
    dl = deadline_for(sp["cap_s"], sp["stage"], used)
    if dl <= 0.0:
        _save(out, _key(name), dict(prereg=PREREG, run=name, outcome="not attempted (allowance)", used_s=used, allowance_s=ALLOW_S[sp["stage"]],
                                    power=pw, terminated=False, error=None, stopped=None))
        log(f"  {name}: not attempted (the stage {sp['stage']} allowance is used: {used:.0f} s)")
        return
    cmd = child_cmd or (["caffeinate", "-s", "-i", sys.executable, os.path.abspath(__file__), "--stage", "child", "--run", name, "--out", out]
                        + (["--battery-deviation", deviation] if deviation else []))
    with _locked(out, name):
        res = _launch(cmd, dl, env=os.environ.copy(), cwd=HERE, log=log)
    if _load(out, _key(name)) is None:
        killed = bool(res.get("killed"))
        _save(out, _key(name), dict(prereg=PREREG, run=name, launch=res, terminated=killed, stopped=None,
                                    error=(None if killed else f"the child exited {res.get('rc')} without a record"),
                                    outcome=("terminated at the deadline (§11-10, §12-6): S1 fails" if killed
                                             else f"error: the child exited {res.get('rc')} without a record")))
    _save(out, _key(f"launch_{name}"), dict(prereg=PREREG, run=name, child=res, deadline_s=dl, used_before_s=used, order=oc, power=pw, power_end=d.power(),
                                             disk_before_gb=gb, disk_after_gb=d.free_gb(out), manifest_check=mv, deviation=deviation, cmd=cmd))
    log(f"  {name}: child rc {res.get('rc')}; killed {res.get('killed')}; {float(res.get('wall_s') or 0):.0f} s of a {dl:.0f} s deadline")


def _scalars(x):
    return {k_: y_ for k_, y_ in (x or {}).items() if not isinstance(y_, (list, dict))}


def rungs_by_piece(wd, host_tol_factor, base_tol=None, abort_rung=False):
    """W4b-3c (c): every booked native piece's ladder rung (`piece_rows`), checked against its deck's ResidualTol and its `tol_used` --
    rung 4 (M51's ResidualTol x 100 at the baseline step) only with the abort rung -- then per booked chunk, the host's `attempts` entry
    equals the pieces' maximum rung and its name. W4b-2v's `rungs` read four rungs and the last piece only."""
    import collections
    z = np.load(os.path.join(wd, "coupled.npz"), allow_pickle=True)
    rows, att = json.loads(str(z["rows"])), json.loads(str(z["attempts"]))
    prs = json.loads(str(z["piece_rows"])) if "piece_rows" in z.files else []
    base_tol = ph.HostConfig.tol if base_tol is None else float(base_tol)
    nl = len(ph.LADDER)

    def expected(a):
        if 0 <= a < nl:
            return float(ph.ladder_settings(a, 1.0, base_tol, 1, host_tol_factor)[1])
        return 100.0 * base_tol * float(host_tol_factor) if (a == nl and abort_rung) else None
    pieces, bad, groups, order = [], [], {}, []
    for i, pr in enumerate(prs):
        a, exp = int(pr["attempt"]), expected(int(pr["attempt"]))
        pdb = os.path.join(wd, f"{pr['name']}.pfidb")
        dtol = float(pf_logs.read_pfidb(pdb)["Solver.Nonlinear.ResidualTol"]) if os.path.exists(pdb) else None
        ok = bool(exp is not None and dtol is not None and v._close(dtol, exp) and v._close(pr["tol_used"], exp))
        x = dict(i=i, chunk=int(pr["chunk"]), piece=int(pr.get("piece", 0)), rung=a, name=pr["name"], deck_tol=dtol, expected=exp, ok=ok)
        pieces.append(x)
        if x["chunk"] not in groups:
            order.append(x["chunk"])
            groups[x["chunk"]] = []
        groups[x["chunk"]].append(x)
        if not ok:
            bad.append(f"piece {i} ({pr['name']})")
    if not (len(order) == len(rows) == len(att)):
        bad.append(f"{len(order)} piece groups, {len(rows)} rows, {len(att)} attempts")
    chunks = []
    for k, (ch, row, at) in enumerate(zip(order, rows, att)):
        mx = max(x["rung"] for x in groups[ch])
        ok = bool(int(at[0]) == int(ch) == int(row["chunk"]) and int(at[1]) == mx and at[2] == ph.rung_name(mx))
        chunks.append(dict(k=k, chunk=int(ch), rung=mx, ok=ok))
        if not ok:
            bad.append(f"chunk {k}")
    return dict(pass_=bool(prs and not bad), pieces=pieces, chunks=chunks, bad=bad[:20],
                counts=dict(collections.Counter(str(x["rung"]) for x in pieces)), host_tol_factor=float(host_tol_factor), abort_rung=bool(abort_rung))


MODEL_FAILURES = ("dt collapse", "step collapse", "stalled on every ladder rung")   # finding 6: the sub-models' and the host's own failures
NATIVE_FAILURES = ("Time step failed", "Time increment is too small", "solver has failed")   # ParFlow's printed solver failures


def classify_failure(err, wd):
    """Landed review, finding 6 (§13-3 item 7 narrowed): 'infeasible' only for an evidenced model failure -- a RuntimeError with a sub-model or
    host failure message, or pftools' integer abort (SystemExit) with a ParFlow solver failure line in the last chunk's native output; any other
    exception is a 'crash'."""
    if isinstance(err, RuntimeError):
        hit = [m_ for m_ in MODEL_FAILURES if m_ in str(err)]
        return dict(kind=("infeasible" if hit else "crash"), evidence=hit, message=str(err)[:200])
    if isinstance(err, SystemExit):
        m51 = getattr(err, "m51", None)
        if m51 is not None and not m51.get("eligible"):               # W4b-3c (b): an exit M51 found ineligible is never infeasible
            return dict(kind="crash", why="M51: an exit without the registered abort evidence", deck=getattr(err, "pf_deck", None), m51=m51)
        if not isinstance(err.code, int) or err.code == 0:
            return dict(kind="crash", why="not an integer abort code", message=str(err)[:200])
        deck = getattr(err, "pf_deck", None)
        if deck is not None:                                          # W4b-3c (b): only the deck that exited is read
            p_ = os.path.join(wd, f"{deck}.out.txt")
            lines = ([f"{deck}.out.txt: {ln.strip()}"[:200] for ln in open(p_, errors="replace") if any(m_ in ln for m_ in NATIVE_FAILURES)]
                     if os.path.exists(p_) else [])
            return dict(kind=("infeasible" if lines else "crash"), deck=deck, evidence=lines[:5],
                        **({} if os.path.exists(p_) else dict(why="the exiting deck left no .out.txt")))
        outs = [f for f in os.listdir(wd) if re.match(r"^c\d{4}.*\.out\.txt$", f)] if os.path.isdir(wd) else []
        if not outs:
            return dict(kind="crash", why="no native output")
        last = max(int(f[1:5]) for f in outs)
        lines = []
        for f in sorted(x for x in outs if int(x[1:5]) == last):
            for ln in open(os.path.join(wd, f), errors="replace"):
                if any(m_ in ln for m_ in NATIVE_FAILURES):
                    lines.append(f"{f}: {ln.strip()}"[:200])
        return dict(kind=("infeasible" if lines else "crash"), chunk=last, evidence=lines[:5])
    return dict(kind="crash", message=repr(err)[:200])


M40_COUNTERS = ("n_steps", "n_fail", "dt")                          # §14-1: the step counters a RadialRichards state carries


PLANAR_KEYS = ("idx", "psi", "I_wall", "I_far", "I_src", "carry")   # finding 4: a PlanarStack state (`planar_stack.py:70-73`)


def _ck_counters(wd):
    """§14-1: W4b-2i's `_ck_states`, except that a sub-model state without the step counters is absent -- the RC drywell's cylindrical
    PlanarStack (`coupler.py:560-581`) saves none (`planar_stack.py:70-73`). Landed review, finding 4: returns the states and a census --
    `uninstrumented` (a PlanarStack state without counters) and `malformed` (a partial counter set, a non-dict, any other counter-less state)."""
    import w4b1dd_diag as dd
    got, un, bad = [], set(), []
    for f in v._ck_names(wd):
        ck = dd.load_ck(os.path.join(wd, "checkpoints", f))
        st = {}
        for part in ("subs", "dry"):
            st[part] = {}
            for sid, x in (ck.get(part) or {}).items():
                keys = set(x) if isinstance(x, dict) else set()
                if isinstance(x, dict) and set(M40_COUNTERS) <= keys:
                    st[part][sid] = dict(n_steps=x["n_steps"], n_fail=x["n_fail"], dt=x["dt"])
                elif isinstance(x, dict) and set(PLANAR_KEYS) <= keys and not keys & set(M40_COUNTERS):
                    un.add(int(sid))
                else:
                    bad.append(f"{f}:{part}:{sid}")
        got.append(st)
    return got, dict(uninstrumented=sorted(un), malformed=bad[:20], n_malformed=len(bad))


def m40_of(wd):
    """§14-1: W4b-2i's `m40_of` without a reference archive, with `_ck_counters` as its checkpoint reader; the summary and the reconciliation
    are W4b-2i's (T11a-c). Finding 4: an uninstrumented state is admitted only for a drywell segment (the archive's `dw:<sid>:` parts) whose
    whole M40 row (booked and proposal, every field, both models) is NaN; a malformed state fails. `pass_` = the reconciliation and these."""
    zz = np.load(os.path.join(wd, "coupled.npz"), allow_pickle=True)
    if not set(i_.M40_KEYS) <= set(zz.files):
        return dict(present=False)
    names = list(zz["m40_names"])
    sids = list(n2._records(wd)["sids"])
    states, cen = _ck_counters(wd)
    B, P = np.asarray(zz["m40_booked"], float), np.asarray(zz["m40_proposal"], float)
    rec = i_.m40_reconcile(zz["m40_booked"], names, sids, states, list(np.diff(np.asarray(zz["times"], float))))
    dws = ({int(str(x).split(":")[1]) for x in zz["part_names"] if str(x).startswith("dw:")} if "part_names" in zz.files else set())
    why = [f"malformed sub-model states: {cen['malformed']}"] if cen["malformed"] else []
    if set(cen["uninstrumented"]) - dws:
        why.append(f"counter-less states outside the drywells: {sorted(set(cen['uninstrumented']) - dws)}")
    for sid in cen["uninstrumented"]:
        j = sids.index(sid) if sid in sids else None
        if j is None or np.isfinite(B[:, j]).any() or np.isfinite(P[:, j]).any():
            why.append(f"segment {sid}: an uninstrumented state with a booked or proposed M40 entry")
    return dict(present=True, pass_=bool(rec["pass_"] and not why), summary=i_.m40_summary(zz["m40_booked"], zz["m40_proposal"], zz["m40_other"], names),
                reconcile=rec, uninstrumented=cen["uninstrumented"], census_why=why)


def stage_child(out, name, deviation=None, log=print):
    """Inside the child: the run under G2r (A0a: on C_id's schedule) with its matched control where registered, the chunk-end disk stop; a
    RuntimeError or a ParFlow abort inside the run is a negative screen reading (S1, 'infeasible', as W4b-2j), any other exception a stage crash
    (recorded, raised); then the run's finish (FO window: W4b-2v's readings for A0's readers; every run: M40, M43, rungs, steps, failures)."""
    sp = run_spec(name)
    _refuse(out, _key(name))
    order_check(out, name)
    mv = require_manifest(out, name)
    pw = d.power_gate(deviation, log)
    gb = d.free_gb(out)
    if gb < d.DISK_MIN_GB:
        raise SystemExit(f"{name} refuses: {gb:.0f} GB free")
    case, lv = sp["case"], sp["lv"]
    cs = case_spec(case)
    kw = a0a_kw() if name == "A0a" else g2r_kw(case, lv)
    kw["log_header"] = (dict(prereg=PREREG, arm=name, window="fo", contact_override=G2R["contact_override"], change=A0_CHANGE[name])
                        if name in A0_CHANGE else dict(prereg=PREREG, run=name, case=case, level=lv))
    wd = os.path.join(out, name)
    rec = dict(prereg=PREREG, run=name, arm=name, case=case, level=lv, stage=sp["stage"], call=z.call_record((cs["cfg"], cs["kind"], cs["S_eff"], name), kw),
               ic=cs["ic"], power=pw, provenance=provenance(), manifest_check=mv, disk=dict(free_gb=gb, min_gb=d.DISK_MIN_GB, stop_gb=d.DISK_STOP_GB),
               terminated=False, error=None)
    saved_rule = w.Coupler_stop_rule
    w.Coupler_stop_rule = d.disk_rule(saved_rule, out)
    t0 = time.perf_counter()
    cpl = ctl = None
    try:
        if sp["controlled"]:
            dd_ = w.pair(out, name, cs["cfg"], cs["kind"], cs["S_eff"], log, ic_of=((lambda _c: cs["ic"]) if cs["ic"] is not None else None), **kw)
            cpl, ctl = dd_["coupled"], dd_["control"]
        else:
            cpl, _res, _host = w.run_coupled(cs["cfg"], cs["kind"], cs["S_eff"], w.fresh(wd), log=log, ic=cs["ic"], **kw)
        rec["infeasible"] = None
    except (RuntimeError, SystemExit) as err:                      # the model's own failures (W4b-2j): S1 fails, recorded
        cl = classify_failure(err, wd)                             # finding 6: only an evidenced model failure is 'infeasible'
        rec["failure_evidence"] = cl
        if cl["kind"] != "infeasible":
            rec.update(outcome=f"error: {err!r}", error=repr(err), wall_s=time.perf_counter() - t0, power_end=d.power())
            _save(out, _key(name), rec)
            raise
        rec["infeasible"] = f"{type(err).__name__}: {err}"
    except BaseException as err:                                   # noqa: BLE001 -- a stage crash: recorded, then raised
        rec.update(outcome=f"error: {err!r}", error=repr(err), wall_s=time.perf_counter() - t0, power_end=d.power())
        _save(out, _key(name), rec)
        raise
    finally:
        w.Coupler_stop_rule = saved_rule
    rec["wall_s"] = time.perf_counter() - t0
    rec["native"] = n2.native_totals(wd)
    rec["stopped"] = (cpl or {}).get("stopped")
    if cpl is not None:
        rec.update(t_end_coupler=cpl["t_end_coupler"], t_end_host=cpl["t_end_host"], coupled=_scalars(cpl))
    if ctl is not None:
        rec["control"] = _scalars(ctl)
    zp = os.path.join(wd, "coupled.npz")
    if os.path.exists(zp):
        zz = np.load(zp, allow_pickle=True)
        tt = np.asarray(zz["times"], float)
        n_ = int(tt.size - 1)
        rows = json.loads(str(zz["rows"]))
        if case == "FOw":                                          # §11-2: the record W4b-2v's own-schedule readers read
            rec.update(schedule=[ph.rnd(float(x)) for x in np.diff(tt)], host_tol_factor=G2R["host_tol_factor"])
            i_._finish(rec, wd, log)
        else:
            rec.update(rungs=v.rungs(wd, G2R["host_tol_factor"]), native_failures=v._native_failures(wd), M40=m40_of(wd),
                       accepted_steps=v.accepted_steps(rows))
        rec["M43"] = u.m43_check_u(zz, [int(G2R["network_substeps"])] * n_)
        rec["chunks"] = n_
    rec["outcome"] = "ran" if cpl is not None else "ran (infeasible)"
    rec["power_end"] = d.power()
    rec["manifest_end"] = _end_check(out)
    _save(out, _key(name), rec)
    log(f"  {name}: {rec['wall_s']:.0f} s; stopped {rec['stopped']}; infeasible {rec['infeasible']}; chunks {rec.get('chunks')}")


def stage_M(out, name, deviation=None, log=print):
    """§11-5, §12-3, §12-7: the M2 meter of an FO run (W4b-2u §8-7's no-solve rule on every booked piece, W4b-2q's geometry for the run's soil),
    its record in W4b-2g's format; then the per-piece, per-row link and the sink-against-infiltration report in a record of their own. The
    meter's deadline (30 / 60 min) is outside the native allowance; the lock holds it to one native run at a time."""
    sp = run_spec(name)
    if not sp["fo"]:
        raise SystemExit(f"{name}: the M2 meter reads the FO network only (§12-3)")
    jkey, lkey = _key(f"M2_{name}"), _key(f"link_{name}")
    _refuse(out, jkey)
    _refuse(out, lkey)
    md = os.path.join(out, f"M2_{name}")
    X = _load(out, _key(name))
    wd = os.path.join(out, name)
    if X is None or not os.path.exists(os.path.join(wd, "coupled.npz")):
        raise SystemExit(f"{name} has no archive to meter")
    mv, pw, _gb = _gates(out, f"M2 {name}", deviation, log, fresh_dirs=(md,))
    ds = float(M_DEADLINE_S[sp["lv"]])
    rec = dict(prereg=PREREG, arm=name, kind="M2", power=pw, provenance=provenance(), deadline_s=ds, manifest_check=mv,
               rule="W4b-2u §8-7's no-solve terminal-step rule on every booked piece; the pieces aggregated per coupled chunk (W4b-2g §10-5)")
    zz = np.load(os.path.join(wd, "coupled.npz"), allow_pickle=True)
    t = np.asarray(zz["times"], float)
    rows = json.loads(str(zz["piece_rows"]))
    n_ = len(rows)
    t0 = time.perf_counter()
    with _locked(out, f"M2_{name}"):
        try:
            g_, reg = meter_geom(sp["case"])
            with u._no_solve_patch():
                recs, meters, info = k.replay_set(out, f"M2_{name}", wd, rows, n_, 1.0, g_, reg, True, deadline=u._clock() + ds, clock=u._clock, log=log,
                                                  booked=True)
        except Exception as err:                                   # noqa: BLE001 -- recorded; the record is written
            recs, meters, info = [], [], dict(deadline_hit=False, error=repr(err), n=n_, n_done=0)
    rec["no_solve"] = u._no_solve_check(wd, md, recs)
    pad = [None] * max(0, n_ - len(recs))
    per = [None if x.get("stalled") else x.get("resid_ss_meter") for x in recs] + pad
    cR = [None if x.get("stalled") else x.get("c_R") for x in recs] + pad
    allm = list(meters) + [None] * max(0, n_ - len(meters))
    pnpz = os.path.join(out, f"M2_{name}_pieces_meter.npz")
    u.q._save_meters(pnpz, allm)
    u.q._save_meters(os.path.join(out, f"M2_{name}_meter.npz"), g.aggregate_meters_g(rows, allm, G2R["drain_pieces"]))
    by, byc = {}, {}
    for r_, a_, c_ in zip(rows, per, cR):
        by.setdefault(int(r_["chunk"]), []).append(a_)
        byc.setdefault(int(r_["chunk"]), []).append(c_)
    rec.update(n_coupled=len(by), resid_ss_coupled=[None if any(x is None for x in by[c_]) else float(sum(by[c_])) for c_ in sorted(by)],
               c_R_coupled=[None if any(x is None for x in byc[c_]) else float(sum(byc[c_])) for c_ in sorted(byc)])
    try:
        rec.update(resid_ss_to=u.q._to_endpoints(t, rec["resid_ss_coupled"]), c_R_to=u.q._to_endpoints(t, rec["c_R_coupled"]))
    except Exception as err:                                       # noqa: BLE001 -- the FO window's endpoints only (reported)
        rec.update(resid_ss_to=None, c_R_to=None, endpoints_error=repr(err))
    eq = [bool((x.get("logs") or {}).get("equal")) for x in recs if not x.get("stalled")]
    rec.update(chunks=recs, info=info, n=n_, metered=sum(1 for x in recs if not x.get("stalled")),
               stalled=[x["k"] for x in recs if x.get("stalled")] + list(range(len(recs), n_)), I1=u.q._gate_summary(recs, "I1"),
               I2=u.q._gate_summary(recs, "I2"), steps=int(sum(int(x.get("steps") or 0) for x in recs)), norms=k.norm_gate([x.get("norms") for x in recs] + pad),
               logs=dict(all_equal=bool(recs and len(eq) == n_ and all(eq)), not_equal=[x["k"] for x in recs if not x.get("stalled") and not (x.get("logs") or {}).get("equal")]),
               replay_wall_s=info.get("wall_s"), wall_s=time.perf_counter() - t0, cost_limited=bool(info.get("deadline_hit")))
    rec["power_end"] = d.power()
    rec["manifest_end"] = _end_check(out)
    _save(out, jkey, rec)
    m49recs = json.loads(str(zz["m49_pieces"])) if "m49_pieces" in zz.files else []
    _save(out, lkey, dict(prereg=PREREG, run=name, link=piece_meter_link(m49recs, rows, pnpz, np.asarray(zz["seg_capture"], float)),
                          sink=sink_report(pnpz, n_)))
    log(f"  M2 {name}: {rec['metered']} / {n_}; {rec['wall_s']:.0f} s; I1 {rec['I1']['pass_']}; I2 {rec['I2']['pass_']}")


def stage_AR(out, ref, deviation=None, log=print):
    """§3.4, §11-6, §12-7: one reference chain after A1, in the registered order, under stage A's allowance (its deadline min(3 h, the
    allowance left)); the tightened summary rebuilt and metered, the archived baseline reproduced, the one-third-margin reading; written once."""
    r_ = next((x for x in AR_REFS if x["ref"] == ref), None)
    if r_ is None:
        raise SystemExit(f"not a reference: {ref!r}")
    _refuse(out, _key(f"AR_{ref}"))
    b_passed(out)
    X1 = _load(out, _key("A1"))
    if X1 is None:
        raise SystemExit(f"AR {ref} refuses: A1 has not run (§7: A-R after A1)")
    if _crashed(X1):
        raise SystemExit(f"AR {ref} refuses: A1 ended in a stage crash -- Arik's call (§11-8)")
    i2 = [x["ref"] for x in AR_REFS].index(ref)
    if i2 and _load(out, _key(f"AR_{AR_REFS[i2 - 1]['ref']}")) is None:
        raise SystemExit(f"AR {ref} refuses: the {AR_REFS[i2 - 1]['ref']} chain has not run (§12-7's order)")
    mv, pw, _gb = _gates(out, f"AR {ref}", deviation, log, fresh_dirs=(os.path.join(out, f"AR_{ref}"),))
    used = used_s(out, "A")
    dl = deadline_for(AR_DEADLINE_S, "A", used)
    if dl <= 0.0:
        _save(out, _key(f"AR_{ref}"), dict(prereg=PREREG, ref=ref, outcome="not attempted (allowance)", stands=None, complete=False, wall_s=0.0,
                                           used_s=used, power=pw))
        log(f"  AR {ref}: not attempted (stage A's allowance is used)")
        return
    with _locked(out, f"AR_{ref}"):
        chain = ar_chain(out, ref, AR_RUNS, r_["tag"], r_["phases"], runner=ar_runner, deadline_s=dl)
    q_t, why = None, list(chain.get("why") or [])
    if chain["complete"]:
        try:
            S_ = rebuild_summary(chain["dir"], r_["tag"], r_["phases"], ar_archived_summary(r_["tag"]))
            q_t = ar_quantities(er.extract(S_, r_["family"]), ref)
        except Exception as err:                                   # noqa: BLE001 -- recorded: the chain is not read
            why.append(f"the tightened summary is not read: {err!r}")
    base = ar_baseline(ref)
    complete = bool(chain["complete"] and q_t is not None and base["pass_"])
    reading = ar_reading(ref, base["q"], q_t) if complete else None
    _save(out, _key(f"AR_{ref}"), dict(prereg=PREREG, ref=ref, tag=r_["tag"], outcome="ran", chain=chain, baseline=base, q_tightened=q_t, reading=reading,
                                       stands=(reading["stands"] if reading else None), complete=complete, why=why + list(base.get("why") or []),
                                       wall_s=float(chain["wall_s"]), deadline_s=dl, used_before_s=used, power=pw, power_end=d.power(), manifest_check=mv,
                                       exe=z.exe_now(), manifest_end=_end_check(out)))
    log(f"  AR {ref}: complete {complete}; stands {reading['stands'] if reading else None}; {chain['wall_s']:.0f} s")


L1_ARM = {ARM_RUN[a_]: a_ for a_ in ("A4", "A2", "A3", "A1")}       # §3.1: A1-A4 are stage B's L1 runs of their cases


def _name_of(case, lv):
    return L1_ARM.get((case, lv), f"{case}_{lv}")


def _attempted(X):
    return X is not None and X.get("outcome") != "not attempted (allowance)"


class _InputTrace:
    """Landed review, finding 2: the files a reading opens for reading (builtins.open and io.open, numpy's loads included), as real paths."""
    def __init__(self):
        self.seen = set()

    def __enter__(self):
        import builtins
        import io
        self._b, self._io = builtins.open, io.open
        real, seen = self._b, self.seen

        def op(file, mode="r", *a, **k):
            if isinstance(file, (str, bytes, os.PathLike)) and not any(c_ in str(mode) for c_ in "wax+"):
                try:
                    seen.add(os.path.realpath(os.fsdecode(file)))
                except (TypeError, ValueError):
                    pass
            return real(file, mode, *a, **k)
        builtins.open = op
        io.open = op
        return self.seen

    def __exit__(self, *exc):
        import builtins
        import io
        builtins.open, io.open = self._b, self._io
        return False


def traced_inputs():
    return _InputTrace()


def digests(paths):
    """Finding 2: sha256 of every traced input file (the binding of a reading to what it read)."""
    return {p_: z._sha_file(p_) for p_ in sorted(paths) if os.path.isfile(p_)}


def _sha_record(out, key):
    p_ = os.path.join(out, key + ".json")
    return z._sha_file(p_) if os.path.isfile(p_) else None


def _exit_or_refuse(name, me):
    """Finding 2: a reading is saved only when its exit binding check passes (fail closed)."""
    if not (me or {}).get("pass_"):
        raise SystemExit(f"{name}: the exit check failed, nothing saved: {(me or {}).get('why')}")


def _screen_of(out, name):
    """A run's screen (S1-S5) and evidence; an FO run's S4 also needs its meter's per-piece link (§12-3). (None, None) when not attempted."""
    X = _load(out, _key(name))
    if not _attempted(X):
        return None, None
    sp = run_spec(name)
    cs = case_spec(sp["case"])
    ev = run_evidence(os.path.join(out, name), sp["case"], X, ctl_dir=(os.path.join(out, name + "_ctl") if sp["controlled"] else None))
    if sp["fo"] and "m49" in ev:
        lk = (_load(out, _key(f"link_{name}")) or {}).get("link")
        ev["m49"] = dict(ev["m49"], meter_link=lk, pass_=bool(ev["m49"].get("pass_") and (lk or {}).get("pass_")))
    return screen(ev, rc=(cs["kind"] == "rc")), ev


def _native_inventory(Xn, Xr):
    """Finding 3: the native run count both records hold (n_expected; -1 when they differ, so the identity fails) and their recorded failures."""
    a_, b_ = (Xn or {}).get("native") or {}, (Xr or {}).get("native") or {}
    same = a_.get("runs") is not None and a_.get("runs") == b_.get("runs") and a_.get("failures") == b_.get("failures")
    return dict(n_expected=(int(a_["runs"]) if same else -1), n_failed=(int(a_.get("failures") or 0) if same else 0))


def a0a_reading(out, repaired=False):
    """§11-2, §12-1: A0a -- the identity with G2 on the frozen schema (with its meter), the new exports checked independently (the per-piece link
    to the booked capture, the exported cap against the recomputed coarse cap, the meter's per-piece link), the realized controls."""
    X = _load(out, _key("A0a"))
    if not _attempted(X):
        return None
    wd = os.path.join(out, "A0a")
    if not os.path.exists(os.path.join(wd, "coupled.npz")):
        return dict(pass_=False, state="not read", outcome=X.get("outcome"))
    ident = a0a_identity(wd, G2_DIR, _load(out, _key("M2_A0a")), json.load(open(os.path.join(g.OUT, "W4b2g_M2_G2.json"))),
                         os.path.join(out, "M2_A0a_meter.npz"), os.path.join(g.OUT, "M2_G2_meter.npz"), repaired=repaired,
                         **(_native_inventory(X, json.load(open(os.path.join(g.OUT, "W4b2g_G2.json")))) if repaired else {}))
    zz = np.load(os.path.join(wd, "coupled.npz"), allow_pickle=True)
    sp, net, ss, _info = _constructed("FOw")
    area = float(sp["cfg"].dx * sp["cfg"].dy)
    recs = json.loads(str(zz["m49_pieces"]))
    ret = sorted((r_ for r_ in json.load(open(os.path.join(wd, "iterates.json")))["records"] if r_.get("retained")), key=lambda r_: int(r_["k"]))
    link = m49_link(recs, np.asarray(zz["seg_capture"], float), ss, [s_.sid for s_ in net.segments], area)
    cap = cap_check(recs, [r_["accepted"] for r_ in ret], np.asarray(zz["V_seg"], float), np.asarray(zz["times"], float), net, ss, area)
    ctrl = controls_audit(wd)
    mlink = (_load(out, _key("link_A0a")) or {}).get("link") or dict(pass_=False, why=["no meter link record"])
    ok = bool(ident["pass_"] and link["pass_"] and cap["pass_"] and ctrl["pass_"] and mlink.get("pass_"))
    return dict(pass_=ok, state=("pass" if ok else "fail"), identity=ident, link=link, cap=cap, controls=ctrl, meter_link=mlink)


def a0b_full(out, B):
    """§11-2: A0b -- its acceptance on its own schedule (W4b-2v's readers, A5' carry-aware, the M2 meter), the M49 piece checks, link and meter
    link, then the departure from G2 and the no-deterioration against D160 on the frozen 1,640 keys (their sha256 as frozen at B); the schedule
    difference from C_id's reported; the dense kinds not read."""
    X = _load(out, _key("A0b"))
    if not _attempted(X):
        return None
    wd = os.path.join(out, "A0b")
    if not os.path.exists(os.path.join(wd, "coupled.npz")):
        return dict(pass_=False, state="not read", outcome=X.get("outcome"))
    Xa, items = obs_items(out, "A0b", _key("A0b"), _key("M2_A0b"), os.path.join(out, "M2_A0b_meter.npz"))
    PG, PD = g.part_g2(g.OUT, "G2")["P"]["items"], d.part_d(g.SRC_D, "D160")["P"]["items"]
    pop = obs_population(PG, "G2", PD, "D160")
    frozen = ((B.get("readings") or {}).get("a0b_reader") or {}).get("pop_sha")
    pop_ok = bool(len(pop) == A0B_N and pop_sha(pop) == frozen)
    rd = a0b_reading(obs_distance(items, "A0b", PG, "G2", pop), obs_distance(items, "A0b", PD, "D160", pop))
    zz = np.load(os.path.join(wd, "coupled.npz"), allow_pickle=True)
    sp, net, ss, _info = _constructed("FOw")
    recs = json.loads(str(zz["m49_pieces"]))
    pc = g.piece_checks(json.loads(str(zz["rows"])), json.loads(str(zz["piece_rows"])), G2R["drain_pieces"], G2R["drain_mode"], recs)
    link = m49_link(recs, np.asarray(zz["seg_capture"], float), ss, [s_.sid for s_ in net.segments], float(sp["cfg"].dx * sp["cfg"].dy))
    mlink = (_load(out, _key("link_A0b")) or {}).get("link") or dict(pass_=False, why=["no meter link record"])
    gates = dict(accepted=bool(Xa.get("accepted")), A5=bool(((Xa.get("A") or {}).get("A5") or {}).get("pass_")), piece_checks=pc["pass_"],
                 link=link["pass_"], meter_link=bool(mlink.get("pass_")), population=pop_ok)
    ok = bool(rd["pass_"] and all(gates.values()))
    return dict(pass_=ok, state=("pass" if ok else "fail"), reading=rd, gates=gates, acceptance=Xa.get("acceptance"), reads=Xa.get("reads"),
                piece_checks=pc, link=link, meter_link=mlink, schedule=schedule_diff(np.asarray(zz["times"], float), cid_schedule()))


def tightened_tuples(out):
    """§11-6: the complete tightened tuples evaluated against the criteria (reported)."""
    q_ = {r_["ref"]: (_load(out, _key(f"AR_{r_['ref']}")) or {}).get("q_tightened") for r_ in AR_REFS}
    v8 = dict(ratio=(q_.get("v8_open") or {}).get("ratio"), s_eq=(q_.get("v8_open") or {}).get("s_eq"), gain=(q_.get("v8_amp") or {}).get("gain"))
    v8p = {k_: (None if not _finite_num(x) else bool(CRITERIA[{"ratio": "v8_ratio", "s_eq": "v8_s_eq", "gain": "v8_gain"}[k_]]["passes"](x)))
           for k_, x in v8.items()}
    v4 = v4_q({c_: (q_.get(c_) or {}).get("R") for c_ in V4_CASES})
    v4p = {k_: (None if x is None else bool(CRITERIA[k_.split(":")[0]]["passes"](x))) for k_, x in v4.items()}
    return dict(V8=dict(q=v8, passes=v8p), V4=dict(q=v4, passes=v4p))


def stage_SA(out, log=print, post_hoc=False):
    """§3.5, §11-7, §12-6: stage A's reading, written once -- A0 (A0a and A0b), the screens of A1-A4, the references, the whole-rung proceed
    table, the tightened tuples, P1-P6. Every stage A record (and every FO meter of a run that ran) must exist; a stage crash stops here.
    `post_hoc` (§14-2): SA2 -- the same records, A0a's identity by the repaired readers, bound to PH; written once beside SA."""
    ksa = "SA2" if post_hoc else "SA"
    _refuse(out, _key(ksa))
    B = b_passed(out)
    missing = [a_ for a_ in ORDER_A if _load(out, _key(a_)) is None]
    crashed = [a_ for a_ in ORDER_A if _crashed(_load(out, _key(a_)))]
    if crashed:
        raise SystemExit(f"SA refuses: a stage crash in {crashed} -- Arik's call (§11-8)")
    for a_ in ("A0a", "A0b", "A4"):
        if os.path.exists(os.path.join(out, a_, "coupled.npz")):
            missing += [x for x in (f"M2_{a_}", f"link_{a_}") if _load(out, _key(x)) is None]
    missing += [f"AR_{r_['ref']}" for r_ in AR_REFS if _load(out, _key(f"AR_{r_['ref']}")) is None]
    if missing:
        raise SystemExit(f"SA refuses: missing {missing}")
    mv = require_ph(out, "SA2") if post_hoc else require_manifest(out, "SA")
    t0 = time.perf_counter()
    with traced_inputs() as seen:
        A0a, A0b = (a0a_reading(out, repaired=True) if post_hoc else a0a_reading(out)), a0b_full(out, B)
        screens, evs = {}, {}
        for a_ in ("A4", "A2", "A3", "A1"):
            screens[a_], evs[a_] = _screen_of(out, a_)
        refs = {r_["ref"]: dict(stands=(_load(out, _key(f"AR_{r_['ref']}")) or {}).get("stands"),
                                complete=bool((_load(out, _key(f"AR_{r_['ref']}")) or {}).get("complete")),
                                outcome=(_load(out, _key(f"AR_{r_['ref']}")) or {}).get("outcome")) for r_ in AR_REFS}
        A0 = None if (A0a is None or A0b is None) else dict(pass_=bool(A0a["pass_"] and A0b["pass_"]))
        table = sa_table(A0, screens, refs)
        early = {a_: early_flag_of(os.path.join(out, a_), T_FILL[a_]) for a_ in ("A1", "A3")}   # finding 1: None = unknown
        X2 = _load(out, _key("A2")) or {}
        c2_ = X2.get("coupled") or {}
        P = dict(P1=score("P1", dict(A0a=(None if A0a is None else ("pass" if A0a["pass_"] else "fail")),
                                     A0b=(None if A0b is None else ("pass" if A0b["pass_"] else "fail")))),
                 P2=score("P2", dict(A4=(None if screens["A4"] is None else dict(read=True, screen=_screen_ok(screens["A4"]))))),
                 P3=score("P3", dict(A2=(None if screens["A2"] is None else dict(read=True, screen=_screen_ok(screens["A2"]),
                                                                                wall_per_chunk=(float(c2_["wall_s"]) / float(c2_["chunks"]) if c2_.get("chunks") else None))))),
                 P4=score("P4", {a_: (None if screens[a_] is None else dict(read=early.get(a_) is not None, early_flag=early.get(a_))) for a_ in ("A1", "A3")}),
                 P5=score("P5", dict(refs=[refs[r_["ref"]] for r_ in AR_REFS if not r_["ref"].startswith("v8")])),
                 P6=score("P6", dict(refs=[refs[r_] for r_ in ("v8_open", "v8_amp")])))
        slim = {a_: (None if e_ is None else {k_: x for k_, x in e_.items() if k_ not in ("c_sub",)}) for a_, e_ in evs.items()}
        tt = tightened_tuples(out)
    me = _end_check_ph(out) if post_hoc else _end_check(out)
    _exit_or_refuse(ksa, me)
    rec = dict(prereg=PREREG, table=table, A0a=A0a, A0b=A0b, screens=screens, evidence=slim, references=refs, tightened_tuples=tt,
               early_flags=early, predictions=P, manifest_check=mv, manifest_end=me, inputs=digests(seen),
               wall_s=time.perf_counter() - t0, units={"*_m3": "m^3", "*_s": "s", "max_over_b": "multiples of each item's budget b"})
    if post_hoc:
        rec["post_hoc"] = dict(deviation="§14-2", registered="W4b3_SA", repairs=["A0a natives and logs: piece-named decks", "A0a meter: no_solve on both sides"])
    _save(out, _key(ksa), _skeys(rec))
    log(f"  {ksa}: A0 {A0}; V8 {table['V8']['outcome']}; V4 {table['V4']['outcome']}; " + "; ".join(f"{k_} {x}" for k_, x in P.items()))


def stage_B2(out, deviation=None, log=print):
    """§11-9: after SA, before any stage B run -- the closure re-hashed against B's manifest, the package's tests, the admitted stage A runs bound
    by their digests (A1-A4 reused as stage B's L1 runs; no amendment after SA, so they remain admissible, §11-7)."""
    import subprocess
    _refuse(out, _key("B2"))
    SA = _load(out, _key("SA"))
    if SA is None:
        raise SystemExit("B2 refuses: SA has not run")
    if not any(((SA.get("table") or {}).get(r_) or {}).get("proceeds") for r_ in ("V4", "V8")):
        raise SystemExit("B2 refuses: no rung proceeds at SA -- no stage B run (§3.5)")
    b_passed(out)
    mv = require_manifest(out, "B2")
    pw = d.power_gate(deviation, log)
    xml = os.path.join(out, "B2_tests_junit.xml")
    p_ = subprocess.run([sys.executable, "-m", "pytest", "-p", "no:cacheprovider", f"--junitxml={xml}"] + list(TESTS), cwd=os.path.join(REPO, "network"),
                        capture_output=True, text=True)
    dig = {}
    for a_ in ORDER_A:
        fs = [os.path.join(out, _key(a_) + ".json")] + [p2 for p2 in (os.path.join(out, a_, "coupled.npz"), os.path.join(out, a_ + "_ctl", "control.npz"))
                                                          if os.path.exists(p2)]
        dig[a_] = z.hash_files(fs)
    ok = bool(p_.returncode == 0 and mv.get("pass_"))
    _save(out, _key("B2"), dict(prereg=PREREG, pass_=ok, tests=dict(returncode=p_.returncode, tail=p_.stdout.splitlines()[-3:]), digests=dig,
                                admissible={a_: "no amendment after SA: construction, controls, meters and gates unchanged (§11-7)" for a_ in ("A1", "A2", "A3", "A4")},
                                manifest_check=mv, power=pw, provenance=provenance()))
    log(f"  B2: tests rc {p_.returncode}; manifest {mv.get('pass_')}")
    if not ok:
        raise SystemExit("B2 failed: no stage B run")


def stage_E(out, log=print, post_hoc=False):
    """§4.2, §11-3, §12-4: stage B's readings, written once -- per proceeding rung every run's screen and books (the L1 runs of A1-A4 reused),
    the criteria at L1 and L2 in §12-4's order; a rung blocked at SA reads its SA outcome; W4b-3 PASS = every criterion passes.
    `post_hoc` (§14-2): E2 from SA2, bound to PH, its keys written as strings; written once (the registered E crashed, not written)."""
    ke, ksa = ("E2", "SA2") if post_hoc else ("E", "SA")
    _refuse(out, _key(ke))
    SA = _load(out, _key(ksa))
    if SA is None:
        raise SystemExit(f"{ke} refuses: {ksa} has not run")
    tab = SA.get("table") or {}
    prog = [r_ for r_ in ("V4", "V8") if (tab.get(r_) or {}).get("proceeds")]
    if prog and _load(out, _key("B2")) is None:
        raise SystemExit("E refuses: B2 has not run")
    need = [n_ for n_ in B_ORDER if _rung(run_spec(n_)["case"]) in prog]
    missing = [n_ for n_ in need if _load(out, _key(n_)) is None]
    for n_ in need:
        if run_spec(n_)["fo"] and os.path.exists(os.path.join(out, n_, "coupled.npz")):
            missing += [x for x in (f"M2_{n_}", f"link_{n_}") if _load(out, _key(x)) is None]
    if missing:
        raise SystemExit(f"E refuses: missing {missing}")
    if any(_crashed(_load(out, _key(n_))) for n_ in need):
        raise SystemExit("E refuses: a stage crash in stage B -- Arik's call (§11-8)")
    b_passed(out)
    mv = require_ph(out, "E2") if post_hoc else require_manifest(out, "E")
    t0 = time.perf_counter()
    with traced_inputs() as seen:
        runs4, runs8, reads = {}, {}, {}
        for rg in prog:
            for c_ in (V4_CASES if rg == "V4" else V8_CASES):
                for lv in ("L1", "L2"):
                    nm = _name_of(c_, lv)
                    scr, _ev = _screen_of(out, nm)
                    wd = os.path.join(out, nm)
                    rd = {}
                    if os.path.exists(os.path.join(wd, "coupled.npz")):
                        try:
                            rd = v4_run_read(wd, c_) if rg == "V4" else v8_run_read(wd, c_)
                        except Exception as err:                       # noqa: BLE001 -- recorded: the run is not read
                            rd = dict(error=repr(err))
                    reads[nm] = rd
                    if rg == "V4":
                        runs4[(c_, lv)] = dict(screen=scr, books=rd.get("books"), R=rd.get("R"))
                    else:
                        runs8[(c_, lv)] = dict(screen=scr, books=rd.get("books"), read=rd.get("read"))
        crit = {}
        crit.update(v4_criteria(runs4) if "V4" in prog else {k_: dict(outcome=(tab.get("V4") or {}).get("outcome")) for k_ in ("v4_rc_gt_fo", "v4_clay", "v4_loam")})
        crit.update(v8_criteria(runs8) if "V8" in prog else {k_: dict(outcome=(tab.get("V8") or {}).get("outcome")) for k_ in ("v8_ratio", "v8_s_eq", "v8_gain")})
        package = "PASS" if all(x.get("outcome") == "pass" for x in crit.values()) else "not PASS"
    me = _end_check_ph(out) if post_hoc else _end_check(out)
    _exit_or_refuse(ke, me)
    rec = dict(prereg=PREREG, criteria=crit, package=package, rungs_run=prog, reads=reads,
               references=dict(V4_RC=w2.V4_REF_R, V4_FO=w2.V4_REF_R_CTL, V8=dict(ratio=1.2225, s_eq=0.9870, gain=0.0166)),
               bound={ksa: _sha_record(out, _key(ksa))}, inputs=digests(seen), manifest_check=mv, manifest_end=me, wall_s=time.perf_counter() - t0)
    if post_hoc:
        rec["post_hoc"] = dict(deviation="§14-2", registered="W4b3_E (crashed, not written)", read_from="W4b3_SA2")
    _save(out, _key(ke), _skeys(rec))                             # findings 2, 3 of §14-2: string keys on every path
    log(f"  {ke}: {package}; " + "; ".join(f"{k_} {x.get('outcome')}" for k_, x in crit.items()))


def stage_S(out, log=print, post_hoc=False):
    """§5, §12-6: the predictions P1-P8 scored and the package's reading, written once after E. `post_hoc` (§14-2): S2 from E2 and SA2."""
    ks, ke, ksa = ("S2", "E2", "SA2") if post_hoc else ("S", "E", "SA")
    _refuse(out, _key(ks))
    E_ = _load(out, _key(ke))
    if E_ is None:
        raise SystemExit(f"{ks} refuses: {ke} has not run")
    mv = require_ph(out, "S2") if post_hoc else require_manifest(out, "S")      # finding 2: S binds at entry, as E does
    sha_sa = _sha_record(out, _key(ksa))
    if ((E_.get("bound") or {}).get(ksa)) != sha_sa:
        raise SystemExit(f"{ks} refuses: {ksa} differs from the digest {ke} bound ({(E_.get('bound') or {}).get(ksa)} against {sha_sa})")
    SA = _load(out, _key(ksa)) or {}
    P = dict(SA.get("predictions") or {})
    oc = {k_: (x or {}).get("outcome") for k_, x in (E_.get("criteria") or {}).items()}
    P["P7"] = score("P7", dict(v8_ratio=oc.get("v8_ratio"), v8_s_eq=oc.get("v8_s_eq")))
    P["P8"] = score("P8", dict(v4_rc_gt_fo=oc.get("v4_rc_gt_fo"), v4_clay=oc.get("v4_clay"), v4_loam=oc.get("v4_loam")))
    me = _end_check_ph(out) if post_hoc else _end_check(out)
    _exit_or_refuse(ks, me)
    rec = dict(prereg=PREREG, predictions=P, package=E_.get("package"), criteria=oc, table=SA.get("table"),
               bound={ksa: sha_sa, ke: _sha_record(out, _key(ke))}, manifest_check=mv, manifest_end=me)
    if post_hoc:
        rec["post_hoc"] = dict(deviation="§14-2", registered="W4b3_S (not written: E crashed)", read_from=["W4b3_E2", "W4b3_SA2"])
    _save(out, _key(ks), rec)
    log(f"  {ks}: {E_.get('package')}; " + "; ".join(f"{k_} {x}" for k_, x in P.items()))


def _test_helpers():
    """The network/tests modules the package's test files import, transitively (W4b-2g's binding)."""
    import ast
    tdir = os.path.join(REPO, "network", "tests")
    out, todo = set(), [os.path.join(REPO, "network", t_) for t_ in TESTS]
    while todo:
        tree = ast.parse(open(todo.pop()).read())
        for node in ast.walk(tree):
            names = ([a_.name for a_ in node.names] if isinstance(node, ast.Import)
                     else ([node.module] if isinstance(node, ast.ImportFrom) and node.module else []))
            for nm in names:
                f_ = os.path.realpath(os.path.join(tdir, nm.split(".")[0] + ".py"))
                if os.path.isfile(f_) and f_ not in out:
                    out.add(f_)
                    todo.append(f_)
    return sorted(out)


def source_files():
    """§11-9: every repository module loaded (the readers traced, not assumed), the package's test files and their helpers, the fixture, the prereg."""
    root = os.path.realpath(REPO) + os.sep
    venv = os.path.join(os.path.realpath(REPO), ".venv") + os.sep
    fs = set()
    for mod in list(sys.modules.values()):
        f_ = getattr(mod, "__file__", None)
        if f_:
            f_ = os.path.realpath(f_)
            if f_.startswith(root) and not f_.startswith(venv) and f_.endswith(".py"):
                fs.add(f_)
    fs |= {os.path.realpath(os.path.join(REPO, "network", t_)) for t_ in TESTS}
    fs |= set(_test_helpers())
    fs |= {os.path.realpath(p_) for p_ in glob.glob(os.path.join(REPO, "network", "tests", "fixtures", "w4b3_T9_*"))}
    fs.add(os.path.realpath(os.path.join(REPO, "network", "tests", "gen_w4b3_t9_fixture.py")))
    fs.add(os.path.realpath(os.path.join(REPO, PREREG)))
    return sorted(fs)


def _files_under(p_):
    fs = set()
    for dp, _dn, fn in os.walk(p_):
        fs |= {os.path.join(dp, f_) for f_ in fn if os.path.isfile(os.path.join(dp, f_)) and not os.path.islink(os.path.join(dp, f_))}
    return fs


def comparator_files():
    """§11-9: the archives the readers open -- W4b-2g's comparators (W4b-2d's D80 / D160 / D320, W4b-2u's), G2's run, meter and records, the ten
    reference runs and summaries and their banked series, W4b-2v's 160-chunk S1 and its meter."""
    fs = set(g.comparator_files())
    for p_ in (G2_DIR, os.path.join(g.OUT, "M2_G2"), os.path.join(v.OUT, "S1"), os.path.join(v.OUT, "M_S1")):
        fs |= _files_under(p_)
    for pat in ("W4b2g_*.json", "M2_G2_meter.npz", "M2_G2_pieces_meter.npz"):
        fs |= set(glob.glob(os.path.join(g.OUT, pat)))
    fs |= set(glob.glob(os.path.join(v.OUT, "W4b2v_*.json"))) | {os.path.join(v.OUT, "M_S1_meter.npz")}
    for r_ in AR_REFS:
        fs |= _files_under(os.path.join(AR_RUNS, r_["tag"]))
        fs |= {os.path.join(AR_SUMS, f"trench_{r_['tag']}.npz"), os.path.join(w2.SERIES, r_["series"] + ".npz")}
    return sorted(os.path.realpath(p_) for p_ in fs if os.path.isfile(p_))


def build_manifest(source_hashes):
    cmp_ = comparator_files()
    en = z.exe_now()
    libs = d.exe_libs()
    why = []
    if libs.get("error") or any(x is None for x in (libs.get("libs") or {}).values()):
        why.append(f"the executable's libraries are not all hashed: {libs.get('error')}")
    return dict(pass_=not why, why=why, source=dict(source_hashes), comparators=z.hash_files(cmp_), exe=dict(ref=en, now=en), exe_libs=libs,
                config=dict(sha256=_config_sha()), n_source=len(source_hashes), n_comparators=len(cmp_))


def build_readings(log=print):
    """The build's archive readings (§11-6, §11-9, §12-1, §12-3), recorded at B: A-R's registry and the ten local-series baselines; the
    source-to-sump mapping and the controls audit on G2; G-M26 for every construction; A0b's reader reproducing W4b-2g's G2 items and the frozen
    G2 - D160 population (its sha256 frozen here); the M2 meter read on another chunk count (W4b-2v's 160-chunk S1); the part inventories."""
    R = {}
    R["ar_registry"] = ar_registry()
    R["ar_baselines"] = {r_["ref"]: ar_baseline(r_["ref"]) for r_ in AR_REFS}
    R["source_mapping_G2"] = source_mapping(G2_DIR, case_spec("FOw")["cfg"])
    R["controls_G2"] = controls_audit(G2_DIR)
    R["gm26"] = {c_: gm26(c_) for c_ in ("FOw",) + V4_CASES + V8_CASES}
    PG, PD = g.part_g2(g.OUT, "G2")["P"]["items"], d.part_d(g.SRC_D, "D160")["P"]["items"]
    _Xa, items = obs_items(g.OUT, "G2", g.STAGE_JSON["G2"], "W4b2g_M2_G2", os.path.join(g.OUT, "M2_G2_meter.npz"))
    want = {obs_key(x): (x["b"], x["comparable"], x["values"]) for x in PG}
    same = {obs_key(x): (x["b"], x["comparable"], x["values"]) for x in items} == want
    pop = obs_population(PG, "G2", PD, "D160")
    dist = obs_distance(PG, "G2", PD, "D160", pop)
    R["a0b_reader"] = dict(pass_=bool(same and len(pop) == A0B_N and dist["max_over_b"] == A0B_MAX and dist["n_exceed"] == A0B_COUNT),
                           reproduces_G2_items=same, n=len(pop), pop_sha=pop_sha(pop), max_over_b=dist["max_over_b"], at=dist["at"], n_exceed=dist["n_exceed"])
    Rt = u._twin_side()["R"]
    x1 = v.arm_acceptance(v.OUT, "S1", Rt["taus"], Rt["Cn"], Rt["t62"])
    X1 = json.load(open(os.path.join(v.OUT, v.STAGE_JSON["S1"] + ".json")))
    R["meter_160"] = dict(pass_=bool(((x1.get("A") or {}).get("A5") or {}).get("pass_") and len(x1.get("reached") or []) == 8 and X1.get("chunks") == 160),
                          chunks=X1.get("chunks"), A5=((x1.get("A") or {}).get("A5") or {}).get("pass_"), reached=len(x1.get("reached") or []))
    R["parts"] = {c_: len(expected_parts(c_)) for c_ in ("FOw", "rc_loam_dry", "v8_open", "v8_amp")}
    keys = ("ar_registry", "source_mapping_G2", "controls_G2", "a0b_reader", "meter_160")
    R["pass_"] = bool(all(R[k_]["pass_"] for k_ in keys) and all(x["pass_"] for x in R["ar_baselines"].values()) and all(x["pass_"] for x in R["gm26"].values()))
    log(f"  build readings: {R['pass_']} (" + "; ".join(f"{k_} {R[k_]['pass_']}" for k_ in keys) + ")")
    return R


def stage_B(out, deviation=None, log=print):
    """§7, §11-9: the build readings, the package's test file (none skipped), the network and cases suites in parallel; the source closure hashed
    before the suites and verified after; the manifest (the closure clean in git, the comparators, the executable and its libraries)."""
    import concurrent.futures as cf
    import subprocess
    import xml.etree.ElementTree as ET
    _refuse(out, _key("B"))
    pw = d.power_gate(deviation, log)
    os.makedirs(out, exist_ok=True)
    t0 = time.perf_counter()
    readings = build_readings(log)
    for c_ in ("FOw",) + V4_CASES + V8_CASES:                      # every lazily imported module of the launch path is loaded
        g2r_kw(c_, "L1")
    a0a_kw()
    src0 = z.hash_files(source_files())
    prov = provenance()
    net_dir = os.path.join(REPO, "network")

    def suite(key_, cwd, args):
        xml = os.path.join(out, f"B_{key_}_junit.xml")
        if os.path.exists(xml):
            raise SystemExit(f"{xml} exists (immutable)")
        p_ = subprocess.run([sys.executable, "-m", "pytest", "-p", "no:cacheprovider", f"--junitxml={xml}"] + args, cwd=cwd, capture_output=True, text=True)
        cases = {}
        for tc in ET.parse(xml).getroot().iter("testcase"):
            st = ("failed" if tc.find("failure") is not None or tc.find("error") is not None else ("skipped" if tc.find("skipped") is not None else "passed"))
            cases[f"{tc.get('classname')}::{tc.get('name')}"] = st
        counts = {x: sum(1 for w_ in cases.values() if w_ == x) for x in ("passed", "failed", "skipped")}
        return key_, dict(returncode=p_.returncode, counts=counts, failed=[x for x, w_ in cases.items() if w_ == "failed"], tail=p_.stdout.splitlines()[-3:],
                          cases=(cases if key_ == "P" else None), wall_s=time.perf_counter() - t0)
    jobs = [("P", net_dir, list(TESTS)), ("network", net_dir, ["tests"] + [f"--ignore={t_}" for t_ in TESTS]), ("cases", HERE, ["."])]
    with cf.ThreadPoolExecutor(max_workers=len(jobs)) as ex:
        res = dict(f_.result() for f_ in [ex.submit(suite, *jb) for jb in jobs])
    for x, w_ in res.items():
        log(f"  B {x}: {w_['counts']}; rc {w_['returncode']}; {w_['wall_s']:.0f} s")
    tests_pass = bool(all(w_["returncode"] == 0 and w_["counts"]["failed"] == 0 for w_ in res.values()) and res["P"]["counts"]["skipped"] == 0
                      and res["P"]["cases"])
    src1 = z.hash_files(list(src0))
    frozen = dict(pass_=src0 == src1, changed=sorted(p_ for p_ in src0 if src0[p_] != src1.get(p_))[:20], n=len(src0))
    mf, err = None, None
    try:
        mf = build_manifest(src0)
        rel = [os.path.relpath(p_, REPO) for p_ in mf["source"]]
        dirty = [x for x in h._git("status", "--porcelain", "--", *rel).splitlines() if x.strip()]
        mf["dirty"] = dirty
        if dirty:
            mf["pass_"] = False
            mf["why"].append(f"the source closure is not clean in git: {dirty[:5]}")
    except Exception as e_:                                        # noqa: BLE001 -- recorded: B fails
        err = repr(e_)
    rec = dict(prereg=PREREG, power=pw, power_end=d.power(), provenance=prov, wall_s=time.perf_counter() - t0, results=res, tests_pass=tests_pass,
               source_frozen=frozen, manifest=mf, manifest_error=err, readings=readings,
               all_pass=bool(tests_pass and frozen["pass_"] and mf and mf.get("pass_") and readings["pass_"]))
    _save(out, _key("B"), rec)
    log(f"  B: tests {tests_pass}; source frozen {frozen['pass_']}; manifest {(mf or {}).get('pass_')} ({(mf or {}).get('n_source')} source, "
        f"{(mf or {}).get('n_comparators')} comparators; {(mf or {}).get('why')}; {err}); readings {readings['pass_']}; all pass {rec['all_pass']}")
    if not rec["all_pass"]:
        raise SystemExit("B failed: nothing runs (§7)")


STAGES = dict(B=stage_B, run=stage_run, child=stage_child, M=stage_M, AR=stage_AR, SA=stage_SA, B2=stage_B2, E=stage_E, S=stage_S)


# ---- §14-2: the post hoc reading (PH, SA2, E2, S2) -------------------------------------------------------------------------------------------
PH_ALLOWED = frozenset(os.path.realpath(p_) for p_ in (os.path.abspath(__file__), os.path.join(REPO, "network", TESTS[0]), os.path.join(REPO, PREREG)))


def _skeys(x):
    """§14-2 (3): a record's tuple keys written as strings ('clay_dry'), at every depth."""
    if isinstance(x, dict):
        return {("_".join(str(q_) for q_ in k_) if isinstance(k_, tuple) else k_): _skeys(y_) for k_, y_ in x.items()}
    if isinstance(x, (list, tuple)):
        return [_skeys(y_) for y_ in x]
    return x


def ph_changes(src_B, src_now):
    """§14-2: the source closure against B's manifest -- a file changed, removed or added outside the driver, its tests and the prereg fails."""
    changed = sorted(p_ for p_ in src_B if p_ in src_now and src_now[p_] != src_B[p_])
    removed = sorted(p_ for p_ in src_B if p_ not in src_now)
    added = sorted(p_ for p_ in src_now if p_ not in src_B)
    outside = [p_ for p_ in changed + removed + added if p_ not in PH_ALLOWED]
    return dict(pass_=not outside, changed=changed, removed=removed, added=added, outside=outside[:20])


def require_ph(out, stage):
    """§14-2: PH's manifest verified at a post hoc stage's entry; the driver, the run path and the git head as at PH."""
    PH = _load(out, _key("PH"))
    if PH is None or not PH.get("all_pass"):
        raise SystemExit(f"{stage} refuses: PH has not passed (§14-2)")
    v_ = manifest_verify(PH["manifest"])
    if not v_["pass_"]:
        raise SystemExit(f"{stage} refuses: the manifest frozen at PH does not verify: {v_['why'][:3]}")
    a_, p_ = PH.get("provenance") or {}, provenance()
    for kk in ("git_head", "run_path_status", "driver_sha256"):
        if a_.get(kk) != p_.get(kk):
            raise SystemExit(f"{stage} refuses: {kk} differs from PH's record: PH {a_.get(kk)}, now {p_.get(kk)}")
    return dict(pass_=True, n=v_["n"], at=v_["at"])


def _end_check_ph(out):
    try:
        return manifest_verify((_load(out, _key("PH")) or {})["manifest"])
    except (SystemExit, KeyError, TypeError) as err:
        return dict(pass_=False, why=[str(err)])


def stage_PH(out, deviation=None, log=print):
    """§14-2: the post hoc binding, no model run -- after SA; the package tests and the cases suite; the source closure (B's listed files and the
    closure loaded now) hashed before and after them; against B's manifest only the driver, its tests and the prereg may differ; a new
    manifest, clean in git. The network suite is not re-run: its sources are B's (their hashes), so B's suite result applies."""
    import subprocess
    import xml.etree.ElementTree as ET
    _refuse(out, _key("PH"))
    if _load(out, _key("SA")) is None:
        raise SystemExit("PH refuses: SA has not run (§14-2)")
    B = b_passed(out)
    pw = d.power_gate(deviation, log)
    t0 = time.perf_counter()
    for c_ in ("FOw",) + V4_CASES + V8_CASES:                      # the launch path's modules loaded, as at B
        g2r_kw(c_, "L1")
    a0a_kw()
    srcB = dict((B.get("manifest") or {}).get("source") or {})
    paths = sorted(p_ for p_ in set(srcB) | set(source_files()) if os.path.isfile(p_))
    src0 = z.hash_files(paths)
    prov = provenance()
    res = {}
    for key_, cwd, args in (("P", os.path.join(REPO, "network"), list(TESTS)), ("cases", HERE, ["."])):
        xml = os.path.join(out, f"PH_{key_}_junit.xml")
        if os.path.exists(xml):
            raise SystemExit(f"{xml} exists (immutable)")
        p_ = subprocess.run([sys.executable, "-m", "pytest", "-p", "no:cacheprovider", f"--junitxml={xml}"] + args, cwd=cwd, capture_output=True, text=True)
        cases = {}
        for tc in ET.parse(xml).getroot().iter("testcase"):
            st = ("failed" if tc.find("failure") is not None or tc.find("error") is not None else ("skipped" if tc.find("skipped") is not None else "passed"))
            cases[f"{tc.get('classname')}::{tc.get('name')}"] = st
        counts = {x: sum(1 for w_ in cases.values() if w_ == x) for x in ("passed", "failed", "skipped")}
        res[key_] = dict(returncode=p_.returncode, counts=counts, failed=[x for x, w_ in cases.items() if w_ == "failed"], tail=p_.stdout.splitlines()[-3:],
                         wall_s=time.perf_counter() - t0)
        log(f"  PH {key_}: {counts}; rc {p_.returncode}")
    tests_pass = bool(all(w_["returncode"] == 0 and w_["counts"]["failed"] == 0 for w_ in res.values()) and res["P"]["counts"]["skipped"] == 0
                      and res["P"]["counts"]["passed"])
    src1 = z.hash_files(list(src0))
    frozen = dict(pass_=src0 == src1, changed=sorted(p_ for p_ in src0 if src0[p_] != src1.get(p_))[:20], n=len(src0))
    ch = ph_changes(srcB, src0)
    mf, err = None, None
    try:
        mf = build_manifest(src0)
        rel = [os.path.relpath(p_, REPO) for p_ in mf["source"]]
        dirty = [x for x in h._git("status", "--porcelain", "--", *rel).splitlines() if x.strip()]
        mf["dirty"] = dirty
        if dirty:
            mf["pass_"] = False
            mf["why"].append(f"the source closure is not clean in git: {dirty[:5]}")
    except Exception as e_:                                        # noqa: BLE001 -- recorded: PH fails
        err = repr(e_)
    rec = dict(prereg=PREREG, deviation="§14-2", power=pw, power_end=d.power(), provenance=prov, provenance_B=B.get("provenance"),
               wall_s=time.perf_counter() - t0, results=res, tests_pass=tests_pass, source_frozen=frozen, changes_since_B=ch, manifest=mf,
               manifest_error=err, all_pass=bool(tests_pass and frozen["pass_"] and ch["pass_"] and mf and mf.get("pass_")))
    _save(out, _key("PH"), rec)
    log(f"  PH: tests {tests_pass}; source frozen {frozen['pass_']}; since B: changed {[os.path.basename(x) for x in ch['changed']]}, "
        f"outside {ch['outside']}; manifest {(mf or {}).get('pass_')} ({(mf or {}).get('n_source')} source); all pass {rec['all_pass']}")
    if not rec["all_pass"]:
        raise SystemExit("PH failed: no post hoc reading (§14-2)")


POST_HOC_STAGES = dict(PH=stage_PH, SA2=lambda out, log=print: stage_SA(out, log=log, post_hoc=True),
                       E2=lambda out, log=print: stage_E(out, log=log, post_hoc=True), S2=lambda out, log=print: stage_S(out, log=log, post_hoc=True))


def main():
    ap = argparse.ArgumentParser(description="W4b-3: the transfer rungs V8 and V4 on G2r (prereg " + PREREG + ")")
    ap.add_argument("--stage", required=True, choices=sorted(set(STAGES) | set(POST_HOC_STAGES)))
    ap.add_argument("--run", default=None, help="a run: A0a, A0b, A4, A2, A3, A1 or a stage B run <case>_<level>")
    ap.add_argument("--ref", default=None, help="a reference chain (AR)")
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--battery-deviation", default=None)
    a_ = ap.parse_args()
    log = lambda m_: print(m_, flush=True)                          # noqa: E731
    if a_.stage in ("run", "child", "M"):
        if not a_.run:
            raise SystemExit(f"--stage {a_.stage} needs --run")
        return STAGES[a_.stage](a_.out, a_.run, deviation=a_.battery_deviation, log=log)
    if a_.stage == "AR":
        if not a_.ref:
            raise SystemExit("--stage AR needs --ref")
        return stage_AR(a_.out, a_.ref, deviation=a_.battery_deviation, log=log)
    if a_.stage in ("B", "B2"):
        return STAGES[a_.stage](a_.out, deviation=a_.battery_deviation, log=log)
    if a_.stage == "PH":
        return stage_PH(a_.out, deviation=a_.battery_deviation, log=log)
    if a_.stage in POST_HOC_STAGES:
        return POST_HOC_STAGES[a_.stage](a_.out, log=log)
    return STAGES[a_.stage](a_.out, log=log)


if __name__ == "__main__":
    main()
