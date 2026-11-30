"""W4b-3 (prereg docs/plans/2026-11-23-W4b-3-transfer-rungs-prereg.md, amended §11 and §12): the transfer rungs V8 and V4 on the adopted
coarse configuration (G2, W4b-2g record §13) in rule form (G2r), a screen first.

G2r (§2.1, §11-1) is G2's call with the archived schedule and its M44 controls replaced by the ladder's adaptive rule and the M41' form of
the same controls (host step cap 1/32 of each chunk, sub-model step 1/128, 40 network steps); `elevation` follows the construction (True on
the pad and FO, False on RC). Every other setting is G2's (G2R below, checked against G2's captured call by T1c).

Stage A (§3, §11-2, §11-7): A0a (the controls' identity on C_id's schedule), A0b (the adaptive rule on the FO window), A4 (FO loam dry), A2
(RC loam dry), A3 (RC clay dry), A1 (V8 open), the reference chains A-R, then SA. Stage B (§4) where SA allows it.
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
    sat = zz["satur"] if "satur" in zz.files and zz["satur"].dtype != object else None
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
        if not np.all(np.asarray(Z[k_], float)[:, dw] == 0.0):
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


def c_sub(Z, expected):
    """§11-4: C_sub (closure.py) once per run over the complete part inventory -- the archived part names equal the constructed ones, in order;
    E = sum |e| <= 1e-6 m^3 + 1e-8 G; a missing or nonfinite term fails."""
    import numpy as np
    from pids_network.exchange.closure import closure_meter
    names = [str(x) for x in np.asarray(Z.get("part_names", []), dtype=object)]
    if names != list(expected):
        return dict(pass_=False, why=f"{len(names)} archived parts against {len(expected)} constructed (or not in order)")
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


def a0a_identity(dn, dr, Mn, Mr, npz_n, npz_r):
    """§11-2, §12-1: A0a against G2 on the frozen schema -- the iterates, coupled.npz, the checkpoints, every native deck and press output, every
    step table, the stream, and the M2 meter (W4b-2g §11-3's normalization). A part that raises is unread (the identity fails)."""
    parts = {}
    for nm, fn in (("records", lambda: a0a_records(dn, dr)), ("series", lambda: a0a_series(dn, dr)),
                   ("checkpoints", lambda: i_._id_checkpoints_same(dn, dr)), ("natives", lambda: v._id_natives(dn, dr)),
                   ("logs", lambda: u._id_logs(dn, dr)), ("stream", lambda: a0a_stream(dn, dr)),
                   ("meter", lambda: g.meter_identity_g(Mn, Mr, npz_n, npz_r))):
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
