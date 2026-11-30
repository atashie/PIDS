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
