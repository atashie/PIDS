#!/usr/bin/env python3
"""W4b-2t (docs/plans/2026-10-15-W4b-2t-contact-transition-prereg.md): the contact transition -- a frozen-state sweep across
U = 0 and bounded replays of the five unconverged attempts (K_fo's chunks 62 and 68 at host tolerance x 1; C2's 64, 66 and 71
at x 0.01).

    B        tests/test_w4b2t.py, the network and cases suites                                   -> W4b2t_B.json
    R        each attempt replayed from its checkpoint, the registered contact, max_iter 24; gate I -> W4b2t_R_<attempt>.json
    S        the probe (M31 + M37) at each attempt's chunk start: M0, S0, the local and coupled sweeps across V_thr -> W4b2t_S.json
    X        each attempt replayed as R with M36 'area' (the comparator)                         -> W4b2t_X_<attempt>.json
    summary  the combined and overall readings (§3.4, §7 deviation 1), the predictions (§3.5)    -> W4b2t_gates.json
    review   record §8 (Codex's review): the archive-only supplement, no native run                 -> W4b2t_review.json

Read only: W4b-2c's K_fo and W4b-2q's C2 (checkpoints, iterates.json, native files). Every run directory is fresh (an existing
one is moved aside); a JSON once written is not rewritten. Stops (prereg §1): B fails -> nothing native; gate I fails on an
attempt -> its S and X readings are not read; M0 / S0 fail -> its S readings are not read; X0 fails -> X is not read.

    PARFLOW_DIR=~/parflow/install caffeinate -s -i .venv/bin/python parflow/cases/w4b2t.py --stage R --out ~/parflow-runs/w4b2t
"""
import argparse
import json
import os
import re
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "network")))

import w4b_ladder as w                                             # noqa: E402
import w4b2 as w2                                                  # noqa: E402
import w4b2a as a                                                  # noqa: E402
import w4b2c as c                                                  # noqa: E402
import w4b2e as e                                                  # noqa: E402
import w4b2n as n2                                                 # noqa: E402
import w4b2q as q                                                  # noqa: E402
import w4b1f_loam as fl                                            # noqa: E402
from pids_network.sidecar import parflow_host as ph                # noqa: E402
from pids_network.exchange.gate import H_AE_SAND                   # noqa: E402

PREREG = "docs/plans/2026-10-15-W4b-2t-contact-transition-prereg.md"
OUT = os.path.expanduser("~/parflow-runs/w4b2t")
SRC = dict(K=os.path.expanduser("~/parflow-runs/w4b2c/K_fo"), C=os.path.expanduser("~/parflow-runs/w4b2q/C2"))
ATTEMPTS = dict(K62=dict(src="K", k=62, host_tol_factor=1.0), K68=dict(src="K", k=68, host_tol_factor=1.0),
                C64=dict(src="C", k=64, host_tol_factor=0.01), C66=dict(src="C", k=66, host_tol_factor=0.01),
                C71=dict(src="C", k=71, host_tol_factor=0.01))                 # §0
KIND = "rc_fo"
TOL_P = w.FEEDBACK_1D["tol_p"]
MAX_ITER = 24                                                      # §2.3: three times the registered 8
ARCH_ITERS = 8
DELTAS = (1e-10, 1e-9, 1e-8, 1e-7, 1e-6, 1e-5)                     # §2.3 [m^3]
D1, D2, D3 = 1e-10, 1e-9, 1e-6
BISECT_TOL, S0_EPS = 1e-16, 1e-10                                  # §2.3
WET_TOL, STORE_TOL = 1e-15, 1e-12                                  # §3.2 X0
WET_LO = 6.0 / 7.0
CAP_MIN = dict(R=15, X=15, S=30)                                   # §5 (soft)
M0_LOCAL, M0_COUPLED = e.M0_LOCAL, e.M0_COUPLED                    # §3.2: W4b-2e's field lists
GATE_I_FIELDS = tuple(f for f in n2.R0_FIELDS if f not in ("retained", "omega_out"))   # §3.1: omega_out on 0-6 apart
NOT_CONV = f"not converged in {MAX_ITER}"
SEG_FIELDS = ("E_proposal", "Ew_proposal", "Ed_proposal", "F_proposal", "wet_frac", "contact", "contact_dry", "s_sum", "u_sum")   # §7 dev 2
STAGE_JSON = dict(B="W4b2t_B", S="W4b2t_S", summary="W4b2t_gates", review="W4b2t_review")
REVIEW = "validation/sanity/W4b-2t_critical_review__2026-10-16.md"


# ---- the pure pieces (prereg §2.3, §3; tested in network/tests/test_w4b2t.py) ------------------------------------------------
def v_thr(U_of, j, V_max, tol=BISECT_TOL, eps=S0_EPS):
    """§2.3: V_thr,j by bisection on the code's own U_of(j, V) between V_max / 2 (U > 0) and V_max (U = 0), to an interval <= tol;
    V_thr is the upper end (the smallest sampled V with U = 0). Check S0: U(V_thr - eps) > 0 and U(V_thr + eps) = 0."""
    lo, hi = 0.5 * float(V_max), float(V_max)
    U_lo, U_hi = float(U_of(j, lo)), float(U_of(j, hi))
    out = dict(j=int(j), V_max=float(V_max), bracket=[lo, hi], U_bracket=[U_lo, U_hi], bracket_ok=bool(U_lo > 0.0 and U_hi <= 0.0))
    if not out["bracket_ok"]:
        return dict(out, V_thr=None, lo=None, hi=None, steps=0, S0=dict(U_left=None, U_right=None, pass_=False))
    n = 0
    while hi - lo > tol:
        m = 0.5 * (lo + hi)
        if m <= lo or m >= hi:
            break
        if float(U_of(j, m)) <= 0.0:
            hi = m
        else:
            lo = m
        n += 1
    UL, UR = float(U_of(j, hi - eps)), float(U_of(j, hi + eps))
    return dict(out, V_thr=hi, lo=lo, hi=hi, steps=n, S0=dict(U_left=UL, U_right=UR, pass_=bool(UL > 0.0 and UR == 0.0)))


def physical_wet(seg, V, h_ae_f=H_AE_SAND):
    """The lumped contact's physical wet fraction (coupler.py `contacts`): free surface + fringe over 2D + w (a channel), capped at 1."""
    d = seg.h_of_V(V) - seg.z_bed if V > 0.0 else 0.0
    if seg.kind == "channel":
        return min((2 * min(d - h_ae_f, seg.D) + seg.w) / (2 * seg.D + seg.w), 1.0)
    return min((d - h_ae_f) / seg.D, 1.0)


def seg_equal(ra, rr, j):
    """§7 deviation 2 (X0 clause 1): segment j's own quantities in two probe records -- its `detail` entry and SEG_FIELDS at j --
    bit for bit (the JSON forms)."""
    bad = [f for f in SEG_FIELDS if e._js(ra[f][j]) != e._js(rr[f][j])]
    det = e._js(ra["detail"]["seg"][j]) == e._js(rr["detail"]["seg"][j])
    return dict(equal=bool(not bad and det), bad=bad, detail=bool(det))


def _press_equal(new_dir, ref_dir, name):
    pa, pb = (os.path.join(d, f"{name}.out.press.00001.pfb") for d in (new_dir, ref_dir))
    if not (os.path.exists(pa) and os.path.exists(pb)):
        return False
    with open(pa, "rb") as fa, open(pb, "rb") as fb:
        return fa.read() == fb.read()


def gate_I(arch, new, arch_dir, new_dir, start):
    """§3.1 gate I: (1) the replay's iterates 0-7 equal the archived attempt's on R0_FIELDS without `retained`, omega_out on 0-6;
    (2) for the archived evaluations' run names, the complete deck and press.00001 byte-equal, none missing; (3) the start: the
    restored clock equals the checkpoint's t and the stream header carries the checkpoint's path and SHA-256.
    start = dict(ck_t, t0, header, ck_path, ck_sha256)."""
    cl, n = {}, len(arch)
    if len(new) < n:
        cl["1_records"] = dict(pass_=False, why=f"{len(new)} replay iterates < {n}")
    else:
        r1 = n2.records_identical(arch, new[:n], fields=GATE_I_FIELDS)
        r2 = n2.records_identical(arch[:n - 1], new[:n - 1], fields=("omega_out",))
        cl["1_records"] = dict(pass_=bool(r1["pass_"] and r2["pass_"]), fields=r1, omega_out_0_to_6=r2)
    names = [x["host"]["run_name"] for x in arch]
    dk = e.full_decks_equal(new_dir, arch_dir, names)
    bad_p = [nm for nm in names if not _press_equal(new_dir, arch_dir, nm)]
    cl["2_native"] = dict(pass_=bool(dk["pass_"] and not bad_p and len(set(names)) == n), decks=dk, press_unequal_or_missing=bad_p, names=names)
    h = start.get("header") or {}
    c3 = dict(clock=bool(start["t0"] == start["ck_t"]), path=bool(h.get("checkpoint") == start["ck_path"]),
              sha=bool(h.get("checkpoint_sha256") == start["ck_sha256"]))
    cl["3_start"] = dict(c3, pass_=bool(all(c3.values())), t0=start["t0"], ck_t=start["ck_t"])
    return dict(passes=bool(all(v["pass_"] for v in cl.values())), clauses=cl)


def r1_reading(resid, max_iter=MAX_ITER):
    """§3.1 R1 / §3.3 X1: the first iterate with resid_max <= 1, or not converged in max_iter; fewer iterates without converging
    is 'not readable (short)' (§7 deviation 1 (b))."""
    resid = [float(x) for x in resid]
    for i, x in enumerate(resid):
        if x <= 1.0:
            return dict(reading=f"converges at it {i}", it=i)
    if len(resid) >= max_iter:
        return dict(reading=f"not converged in {max_iter}", it=None)
    return dict(reading="not readable (short)", it=None)


def _across(x, y):
    return x != y and "U = 0" in (x, y)


def switch_counts(series, last=ARCH_ITERS):
    """§7 deviation 1: switches across U = 0 between consecutive iterates (a branch change into or out of 'U = 0'); `from_it2` the
    pairs (i, i + 1) with i >= 2 (record §10.1's count), `last8` the pairs among the last `last` iterates."""
    s = list(series)
    pairs = [(i, s[i], s[i + 1]) for i in range(len(s) - 1)]
    lo = max(len(s) - last, 0)
    at = [i for i, x, y in pairs if _across(x, y)]
    return dict(all=len(at), from_it2=sum(1 for i in at if i >= 2), last8=sum(1 for i in at if i >= lo), at=at)


def s1_reading(E, wet_m1):
    """§3.2 S1 on segment j's proposals E = dict(m1, p1, m2, p2) at V_thr -+ delta1, -+ delta2 (registered, local)."""
    J = abs(E["p1"] - E["m1"])
    K = max(abs(E["p2"] - E["p1"]), abs(E["m2"] - E["m1"]))
    if J > 10.0 * K and J >= 0.01 * abs(E["m1"]):
        lab = "discontinuous at U = 0"
    elif J <= 10.0 * K:
        lab = "continuous at U = 0"
    else:
        lab = "not separable"
    ratio = E["p1"] / E["m1"] if E["m1"] != 0.0 else None
    return dict(reading=lab, J_E=J, K_E=K, ratio=ratio, ratio_minus_1=(None if ratio is None else ratio - 1.0),
                inv_wet=(1.0 / wet_m1 if wet_m1 else None), E=dict(E))


def s2_reading(points, d1=D1):
    """§3.2 S2: points = [(signed offset, f_j)]; 'crossing' (f(-d1) > 0 > f(+d1)), 'branch root (left|right)' (a sign change between
    consecutive sampled points on that side), both possible, else 'neither'."""
    pts = sorted((float(o), float(f)) for o, f in points)
    fm = next(f for o, f in pts if o == -d1)
    fp = next(f for o, f in pts if o == d1)
    labels, roots = [], {}
    if fm > 0.0 and fp < 0.0:
        labels.append("crossing")
    for side, sel in (("left", lambda o: o < 0.0), ("right", lambda o: o > 0.0)):
        sp = [(o, f) for o, f in pts if sel(o)]
        rr = [[sp[i][0], sp[i + 1][0]] for i in range(len(sp) - 1) if np.sign(sp[i][1]) != np.sign(sp[i + 1][1])]
        if rr:
            labels.append(f"branch root ({side})")
            roots[side] = rr
    return dict(labels=labels or ["neither"], reading=(" + ".join(labels) if labels else "neither"), roots=roots, f=pts)


def s3_reading(psi, tol_p=TOL_P):
    """§3.2 S3 on the limiting far component's Psi_out at V_thr -+ delta1, -+ delta3 (registered, coupled)."""
    J = abs(psi["p1"] - psi["m1"])
    K = max(abs(psi["p3"] - psi["p1"]), abs(psi["m3"] - psi["m1"]))
    if J > tol_p and J >= 10.0 * K:
        lab = "far discontinuous"
    elif J <= tol_p:
        lab = "far continuous"
    else:
        lab = "not separable"
    return dict(reading=lab, J_psi=J, K_psi=K, J_over_tol=J / tol_p, psi=dict(psi))


def s4_reading(J_E, E_A_p1, E_m1, psi_A_p1, psi_m1, tol_p=TOL_P):
    """§3.2 S4: 'area continuous' when |E^A(+d1) - E(-d1)| <= 0.01 J_E and |Psi^A(+d1) - Psi(-d1)| <= 0.1 tol_p."""
    JEA, JPA = abs(E_A_p1 - E_m1), abs(psi_A_p1 - psi_m1)
    ok = bool(JEA <= 0.01 * J_E and JPA <= 0.1 * tol_p)
    return dict(reading=("area continuous" if ok else "area not continuous"), J_E_area=JEA, J_psi_area=JPA,
                E_clause=bool(JEA <= 0.01 * J_E), psi_clause=bool(JPA <= 0.1 * tol_p))


def _conv_it(lab):
    m = re.match(r"converges at it (\d+)$", str(lab or ""))
    return int(m.group(1)) if m else None


def combined_reading(x):
    """§3.4 per attempt, with §7 deviation 1's coverage and order. x: I, M0, S0, X0 (bools), S1, S3, S4, R1, X1 (labels), R_last8."""
    if not x["I"]:
        return "not readable (identity)"
    if not (x["M0"] and x["S0"]):
        return "not readable (probe identity)"
    if not x["X0"]:
        return "not readable (construction)"
    if x["S1"] != "discontinuous at U = 0" or x["S3"] != "far discontinuous" or x["S4"] != "area continuous":
        return "not the transition"
    if x["X1"] == NOT_CONV:
        return "not the transition"
    ri, xi = _conv_it(x["R1"]), _conv_it(x["X1"])
    if xi is None or (ri is None and x["R1"] != NOT_CONV):
        return "not readable (run)"
    if ri is None and int(x["R_last8"]) < 2:
        return "unlabelled (R stalled without switching)"
    if xi >= ARCH_ITERS:
        return "partly the transition"
    return "the transition" if ri is None else "the transition (slow)"


READER_VERSION = 2                                                 # record §8.5: combined_reading_v2 beside the registered reader
EARLY_R = "unlabelled (R converges within the registered budget)"


def combined_reading_v2(x):
    """Record §8.5 (the W4b-2t review's finding 5): `combined_reading` with §3.4's iteration ranges enforced. An R that converges
    at it <= 7 is no failure the comparator can cure: it reads EARLY_R (neither 'the transition' nor 'not the transition', so the
    overall reading is 'partial'). A convergence at it >= MAX_ITER is not a run of MAX_ITER iterates: 'not readable (run)'. Every
    other label is the registered reader's; the five landed attempts read the same under both (W4b2t_review.json)."""
    lab = combined_reading(x)
    if lab.startswith("not readable") or lab == "not the transition":
        return lab
    ri, xi = _conv_it(x["R1"]), _conv_it(x["X1"])
    if (ri is not None and ri >= MAX_ITER) or (xi is not None and xi >= MAX_ITER):
        return "not readable (run)"
    if ri is not None and ri < ARCH_ITERS:
        return EARLY_R
    return lab


def dry_wall_activity(recs):
    """Record §8.1: over iterate records (Ed, Ed_proposal, contact_dry per segment), the segment-iterates with a dry model, how many
    had a seepage or a no-flow dry wall, and how many carried any dry exchange (Ed or Ed_proposal != 0)."""
    n = seep = nof = act = act_s = 0
    mx = mxp = 0.0
    for x in recs:
        for k, cd in enumerate(x["contact_dry"]):
            if cd is None:
                continue
            n += 1
            seep += cd == "seepage"
            nof += cd == "noflow"
            ed, edp = float(x["Ed"][k] or 0.0), float(x["Ed_proposal"][k] or 0.0)
            mx, mxp = max(mx, abs(ed)), max(mxp, abs(edp))
            if ed != 0.0 or edp != 0.0:
                act += 1
                act_s += cd == "seepage"
    return dict(segment_iterates=n, seepage=seep, noflow=nof, active=act, active_seepage=act_s, max_abs_Ed=mx, max_abs_Ed_proposal=mxp)


def probe_dry_activity(obj):
    """Record §8.1: the same over every probe record's `detail` (M37) found anywhere in `obj` (W4b-2t's probe_records.json), with the
    counts by the evaluation's rule."""
    out = dict(segment_points=0, seepage=0, noflow=0, active=0, active_seepage=0, max_abs_Ed=0.0, by_override={})

    def walk(o):
        if isinstance(o, dict):
            d = o.get("detail")
            if isinstance(d, dict) and isinstance(d.get("seg"), list):
                b = out["by_override"].setdefault(d.get("override"), dict(segment_points=0, active=0))
                for g in d["seg"]:
                    if g is None or g.get("dry_wall") is None:
                        continue
                    ed = float(g["Ed"] or 0.0)
                    out["segment_points"] += 1
                    b["segment_points"] += 1
                    out["seepage"] += g["dry_wall"] == "seepage"
                    out["noflow"] += g["dry_wall"] == "noflow"
                    out["max_abs_Ed"] = max(out["max_abs_Ed"], abs(ed))
                    if ed != 0.0:
                        out["active"] += 1
                        b["active"] += 1
                        out["active_seepage"] += g["dry_wall"] == "seepage"
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(obj)
    return out


def overall_reading(labels):
    labels = list(labels)
    if labels and all(x in ("the transition", "the transition (slow)") for x in labels):
        return "supports a continuity correction"
    if any(x == "not the transition" for x in labels):
        return "cause unresolved"
    return "partial"


def score_predictions(att, overall, tol_p=TOL_P):
    """§3.5 P1-P9 from the per-attempt readings (att[name]: I, M0, S0, X0, S1, ratio_minus_1, S2_labels, S3, J_psi, S4, R1, X1,
    combined). A miss stays a miss; an attempt not read counts as a miss."""
    v = list(att.values())
    allx = lambda f: bool(v and all(f(x) for x in v))
    rng = lambda x: x.get("ratio_minus_1") is not None and 0.165 <= float(x["ratio_minus_1"]) <= 0.170
    P = dict(P1=("gate I passes on all five", allx(lambda x: x["I"])),
             P2=("M0 and S0 pass on all five", allx(lambda x: x["M0"] and x["S0"])),
             P3=("S1 discontinuous, ratio - 1 in [0.165, 0.170], on all five", allx(lambda x: x["S1"] == "discontinuous at U = 0" and rng(x))),
             P4=("S2 crossing on all five", allx(lambda x: "crossing" in (x.get("S2_labels") or []))),
             P5=("S3 far discontinuous with J_psi >= 2 tol_p on all five",
                 allx(lambda x: x["S3"] == "far discontinuous" and x.get("J_psi") is not None and float(x["J_psi"]) >= 2.0 * tol_p)),
             P6=("X0 passes and S4 area continuous on all five", allx(lambda x: x["X0"] and x["S4"] == "area continuous")),
             P7=("R1 not converged in 24 on all five", allx(lambda x: x["R1"] == NOT_CONV)),
             P8=("X1 converges at it <= 7 on all five", allx(lambda x: _conv_it(x["X1"]) is not None and _conv_it(x["X1"]) < ARCH_ITERS)),
             P9=("'the transition' on all five and overall 'supports a continuity correction'",
                 bool(allx(lambda x: x["combined"] == "the transition") and overall == "supports a continuity correction")))
    return {k: dict(claim=cl, hit=bool(h)) for k, (cl, h) in P.items()}


# ---- the archive and the construction (read only) --------------------------------------------------------------------------------
_ARCH = {}


def _iterates(d):
    if d not in _ARCH:
        _ARCH[d] = n2._records(d)
    return _ARCH[d]


def attempt(name):
    """An attempt (§0): its archived iterates 0-7 (attempt 0), the limiting component and segment, its checkpoint (loaded afresh)."""
    import w4b1dd_diag as dd
    sp = ATTEMPTS[name]
    d = SRC[sp["src"]]
    J = _iterates(d)
    recs = sorted((x for x in J["records"] if int(x["k"]) == sp["k"] and int(x["attempt"]) == 0), key=lambda x: int(x["it"]))
    if [int(x["it"]) for x in recs] != list(range(ARCH_ITERS)):
        raise SystemExit(f"{name}: the archived attempt has iterates {[x['it'] for x in recs]}, not 0-7")
    lim = recs[-1]["limiting"]
    _f, sid, layer = lim.split(":")
    sids = list(J["sids"])
    ck_path = os.path.join(d, "checkpoints", f"c{sp['k'] + 1:04d}.npz")
    ck = dd.load_ck(ck_path)
    return dict(name=name, **sp, dir=d, recs=recs, sids=sids, sid=int(sid), j=sids.index(int(sid)), layer=int(layer), limiting=lim,
                t=float(recs[0]["t"]), dt=float(recs[0]["dt"]), ck=ck, ck_path=ck_path, ck_sha256=n2._sha256(ck_path),
                ck_t=float(ck["t"]), ck_host_t=float(ck["host"]["t"]), host_k0=int(ck["host"]["k"]))


def construction():
    """§2.3: K's construction as W4b-2c ran it (w4b2q._c_run's), with c_feedback() at max_iter 24."""
    psi, cfg, S_eff, kw = w2.v4_kw("loam", "dry", KIND, "L1")
    fb = q.c_feedback()
    fb["max_iter"] = MAX_ITER
    kw["feedback"] = fb
    return psi, cfg, S_eff, kw


def geometry():
    """The FO chain's segments as run_coupled builds them (coupler_for's `chain` call)."""
    psi, cfg, S_eff, kw = construction()
    return w.chain(cfg, KIND, S_eff, profile=kw["profile"], **(kw.get("chain_kw") or {}))[0]


def _run_kw(att, psi):
    return dict(ic=("const", psi), rain_schedule=c.SCHEDULE, extra_switches=c.EXTRA, t_end=ph.rnd(att["t"] + att["dt"]), schedule=[att["dt"]],
                host_tol_factor=att["host_tol_factor"], start=att["ck"], src_dir=att["dir"], water_limited=True, correction_wall="capped",
                wet_gain_diag=True)


# ---- R and X: the replays (§2.3, §3.1, §3.3) ---------------------------------------------------------------------------------------
def _replay(out, tag, att, rule, cap_min, log=print):
    import w4b1dd_diag as dd
    moved = dd._fresh_dir(out, tag)
    wd = w.fresh(os.path.join(out, tag))
    psi, cfg, S_eff, kw = construction()
    rk = _run_kw(att, psi)
    hdr = dict(prereg=PREREG, tag=tag, attempt=att["name"], contact_override=rule, checkpoint=att["ck_path"], checkpoint_sha256=att["ck_sha256"])
    rec = dict(prereg=PREREG, deviation=1, tag=tag, attempt=att["name"], contact_override=rule, moved_aside=moved, source=att["dir"], k=att["k"],
               t=att["t"], dt=att["dt"], t_end=rk["t_end"], host_tol_factor=att["host_tol_factor"], feedback=kw["feedback"],
               start=dict(checkpoint=att["ck_path"], checkpoint_sha256=att["ck_sha256"], ck_t=att["ck_t"], ck_host_t=att["ck_host_t"], host_k0=att["host_k0"]),
               limiting=att["limiting"], j=att["j"], cap_min=cap_min)
    t0 = time.perf_counter()
    try:
        cpl, _res, _host = w.run_coupled(cfg, KIND, S_eff, wd, log=log, archive_iterates=True, incremental=True, checkpoints=True,
                                         wall_cap_s=cap_min * 60.0, log_header=hdr, contact_override=rule, **rk, **kw)
        rec["infeasible"] = None
    except RuntimeError as err:
        cpl, rec["infeasible"] = None, f"stalled: {err}"
    except SystemExit as err:
        cpl, rec["infeasible"] = None, f"ParFlow aborted (pftools sys.exit {err.code})"
    rec["wall_s"] = time.perf_counter() - t0
    rec["cost_limited"] = bool(rec["wall_s"] > cap_min * 60.0)
    rec["native"] = n2.native_totals(wd)
    if cpl is not None:
        rec.update(stopped=cpl.get("stopped"), t_end_coupler=cpl["t_end_coupler"], t_end_host=cpl["t_end_host"],
                   coupled={k: v for k, v in cpl.items() if not isinstance(v, (list, dict))})
    return rec, wd


def _replay_records(wd):
    """The replay's attempt-0 records (iterates.json; the stream's records + partial when the run did not complete) and the stream."""
    st = w.read_iterates_jsonl(os.path.join(wd, "iterates.jsonl"))
    if os.path.exists(os.path.join(wd, "iterates.json")):
        recs = n2._records(wd)["records"]
    else:
        recs = st["records"] + st["partial"]
    return sorted((x for x in recs if int(x["attempt"]) == 0), key=lambda x: int(x["it"])), st


def run_report(recs, j, infeasible=None, V_thr=None):
    """R1 / X1 and what §3.1 reports: every iterate's resid_max, limiting component and omegas; the limiting segment's branch and
    its switches across U = 0 (from it 2, the last 8); every segment's switches from it 2; the last V_mid,j (- V_thr); the costs."""
    resid = [float(x["resid_max"]) for x in recs]
    reading = r1_reading(resid) if infeasible is None else dict(reading="not readable (run)", it=None, why=infeasible)
    n = len(recs[0]["V_mid_in"]) if recs else 0
    br = lambda k: [q.wet_branch(float(x["u_sum"][k]), float(x["s_sum"][k])) for x in recs]
    nat = [n2.native_of(x) for x in recs]
    last = recs[-1] if recs else None
    return dict(reading=reading["reading"], it=reading["it"], iterates=len(recs), resid_max=resid, limiting=[x["limiting"] for x in recs],
                omega_in=[x["omega_in"] for x in recs], omega_out=[x["omega_out"] for x in recs], branch_j=br(j) if recs else [],
                switches_j=switch_counts(br(j)) if recs else None,
                switches_from_it2_by_segment={str(k): switch_counts(br(k))["from_it2"] for k in range(n)},
                last=(None if last is None else dict(it=int(last["it"]), V_mid_j=float(last["V_mid_in"][j]),
                                                     V_minus_V_thr=(None if V_thr is None else float(last["V_mid_in"][j]) - V_thr),
                                                     wet_j=float(last["wet_frac"][j]), u_j=float(last["u_sum"][j]), branch_j=br(j)[-1],
                                                     E_j=float(last["E"][j]), E_proposal_j=float(last["E_proposal"][j]),
                                                     accepted_j=float(last["accepted"][j]), contact_dry_j=last["contact_dry"][j])),
                costs=dict(evaluations=len(recs), steps=int(sum(x["steps"] or 0 for x in nat)), nni_total=int(sum(x["nni_total"] or 0 for x in nat))))


def dry_closures(recs):
    """§3.3: on every closed (U = 0) segment and iterate, Ed = 0 and Ed_proposal = 0 exactly and contact_dry 'noflow'; and the
    iterates whose U = 0 segments carry a physical wet fraction (< 1, a state the registered rule never retains)."""
    checked, bad, phys = 0, [], 0
    for x in recs:
        for k, u in enumerate(x["u_sum"]):
            if float(u) <= 0.0 and x["contact_dry"][k] is not None:
                checked += 1
                if not (x["Ed"][k] == 0.0 and x["Ed_proposal"][k] == 0.0 and x["contact_dry"][k] == "noflow"):
                    bad.append(dict(it=int(x["it"]), seg=k))
                if float(x["wet_frac"][k]) < 1.0:
                    phys += 1
    return dict(checked=checked, failures=bad[:50], n_failures=len(bad), passes=bool(not bad), closed_physical_wet=phys)


def _v_thr_of(out):
    S = fl._load_json(out, STAGE_JSON["S"])
    return {} if S is None else {nm: (x.get("V_thr") or {}).get("V_thr") for nm, x in S["attempts"].items()}


def _stage_replay(out, stage, rule, only=None, log=print):
    _b_passed(out)
    if stage == "X":
        missing = [nm for nm in ATTEMPTS if fl._load_json(out, f"W4b2t_R_{nm}") is None]
        if missing or fl._load_json(out, STAGE_JSON["S"]) is None:
            raise SystemExit(f"X runs after R and S (prereg §1): missing R {missing} or S")
    vt = _v_thr_of(out)
    for name in ATTEMPTS:
        if only and name not in only.split(","):
            continue
        key = f"W4b2t_{stage}_{name}"
        if fl._load_json(out, key) is not None:
            continue
        att = attempt(name)
        rec, wd = _replay(out, f"{stage}_{name}", att, rule, CAP_MIN[stage], log=log)
        recs, st = _replay_records(wd)
        rec[f"{stage}1"] = run_report(recs, att["j"], infeasible=rec["infeasible"], V_thr=vt.get(name))
        if stage == "R":
            start = dict(ck_t=att["ck_t"], t0=(float(recs[0]["t"]) if recs else None), header=(st["header"] or {}).get("caller"),
                         ck_path=att["ck_path"], ck_sha256=att["ck_sha256"])
            rec["I"] = gate_I(att["recs"], recs, att["dir"], wd, start)
            rec["I"]["host_clock"] = dict(ck_t=att["ck_t"], ck_host_t=att["ck_host_t"], equal=bool(att["ck_t"] == att["ck_host_t"]))
        else:
            rec["dry_closures"] = dry_closures(recs)
        rec["stream"] = dict(complete=st["complete"], truncated=st["truncated"], end=st["end"], partial=len(st["partial"]))
        fl._save_json(out, key, q.r._js(rec))
        g = rec.get("I", {}).get("passes")
        log(f"  {stage} {name}: {rec[f'{stage}1']['reading']}; switches(last 8) {(rec[f'{stage}1']['switches_j'] or {}).get('last8')}; "
            f"I {g}; {rec['wall_s']:.0f} s; infeasible {rec['infeasible']}")


def stage_R(out, only=None, log=print):
    _stage_replay(out, "R", "registered", only=only, log=log)


def stage_X(out, only=None, log=print):
    _stage_replay(out, "X", "area", only=only, log=log)


# ---- S: the frozen-state sweep (§2.3, §3.2) ----------------------------------------------------------------------------------------
def _psi(rec):
    return {int(k): v for k, v in rec["Psi_in"].items()}


def _probe_plan(att, geo):
    j = att["j"]

    def fn(evaluate, info):
        vt = v_thr(info["U_of"], j, geo.segments[j].V_max)
        res = dict(info=dict(k=info["k"], t=info["t"], dt=info["dt"], rain=info["rain"], V=[float(x) for x in info["V"]],
                             inflow=[float(x) for x in info["inflow"]], Psi0={str(k): [float(x) for x in v] for k, v in info["Psi0"].items()},
                             names=info["names"]), V_thr=vt, identity=[], local=[], coupled=[])
        if not vt["bracket_ok"]:
            return res
        a0, a7 = att["recs"][0], att["recs"][-1]
        for rec in (a0, a7):                                            # M0: local then coupled, iterate 0 then 7
            for host in (False, True):
                res["identity"].append(dict(it=int(rec["it"]), host=host, rec=evaluate(rec["V_mid_in"], _psi(rec), host=host)))
        x, Psi = np.array(a7["V_mid_in"], float), _psi(a7)             # x_ref: the archived iterate 7

        def at(o):
            v = x.copy()
            v[j] = vt["V_thr"] + o
            return v
        for rule, sides in (("registered", (-1, 1)), ("area", (-1, 1)), ("off", (1,))):
            for sg in sides:
                for d in DELTAS:
                    res["local"].append(dict(rule=rule, off=sg * d, rec=evaluate(at(sg * d), Psi, host=False, override=rule)))
        for rule, offs in (("registered", (-D1, D1, -D3, D3)), ("area", (-D1, D1))):
            for o in offs:
                res["coupled"].append(dict(rule=rule, off=o, rec=evaluate(at(o), Psi, host=True, override=rule)))
        return res
    return fn


def _no(rec, *keys):
    return {k: v for k, v in rec.items() if k not in keys}


def s_readings(att, got, geo, tol_p=TOL_P, h_ae_f=H_AE_SAND):
    """§3.2 on one attempt's probe output (JSON round-tripped): M0, S0, S1-S4 and X0, and what each reports."""
    j, sid, layer = att["j"], str(att["sid"]), att["layer"]
    seg = geo.segments[j]
    arch = {int(x["it"]): x for x in att["recs"]}
    a0 = arch[0]
    vt = got["V_thr"]
    ids = [dict(it=x["it"], host=x["host"], **e.fields_identical(arch[x["it"]], x["rec"], M0_COUPLED if x["host"] else M0_LOCAL)) for x in got["identity"]]
    info = got["info"]
    start = dict(Psi0=e._js(info["Psi0"]) == e._js(a0["Psi_in"]), dt=info["dt"] == a0["dt"], inflow=e._js(info["inflow"]) == e._js(a0["inflow"]),
                 V=e._js(info["V"]) == e._js(a0["V_mid_in"]), t=info["t"] == a0["t"])
    M0 = dict(passes=bool(len(ids) == 4 and all(x["pass_"] for x in ids) and start["Psi0"]), identity=ids, start=start)
    cf = seg.n_f * seg.plan_area * (seg.D - 0.0625 + h_ae_f)
    S0 = dict(vt["S0"], pass_=bool(vt["bracket_ok"] and vt["S0"]["pass_"]), V_thr=vt["V_thr"], closed_form=cf,
              minus_closed_form=(None if vt["V_thr"] is None else vt["V_thr"] - cf), steps=vt["steps"])
    r = dict(V_thr=vt, M0=M0, S0=S0, j=j, sid=int(sid), layer=layer, x_ref_it=7)
    if not (M0["passes"] and S0["pass_"]):
        for key in ("S1", "S2", "S3", "S4"):
            r[key] = dict(reading="not readable (probe identity)")
    loc = {(x["rule"], float(x["off"])): x["rec"] for x in got["local"]}
    cpl = {(x["rule"], float(x["off"])): x["rec"] for x in got["coupled"]}
    dj = lambda rec: rec["detail"]["seg"][j]
    E = lambda rule, o: float(loc[(rule, o)]["E_proposal"][j])
    side = lambda rec: dict(dj(rec), wet_share_L47=a.wet_share_L47(dj(rec)["wet"]), contact_dry=rec["contact_dry"][j])
    # S1
    s1 = s1_reading(dict(m1=E("registered", -D1), p1=E("registered", D1), m2=E("registered", -D2), p2=E("registered", D2)),
                    wet_m1=float(loc[("registered", -D1)]["wet_frac"][j]))
    s1.update(at_minus_d1=side(loc[("registered", -D1)]), at_plus_d1=side(loc[("registered", D1)]),
              J_split=dict(Ew=abs(dj(loc[("registered", D1)])["Ew"] - dj(loc[("registered", -D1)])["Ew"]),
                           Ed=abs(dj(loc[("registered", D1)])["Ed"] - dj(loc[("registered", -D1)])["Ed"])))
    # S2
    offs = sorted(o for (rule, o) in loc if rule == "registered")
    fj = lambda o: float(loc[("registered", o)]["V_mid_out"][j]) - float(loc[("registered", o)]["V_mid_in"][j])
    s2 = s2_reading([(o, fj(o)) for o in offs])
    s2["scaled"] = [[o, float(loc[("registered", o)]["resid_scaled"][j])] for o in offs]
    # S3
    P = lambda rule, o: float(cpl[(rule, o)]["Psi_out"][sid][layer])
    s3 = s3_reading(dict(m1=P("registered", -D1), p1=P("registered", D1), m3=P("registered", -D3), p3=P("registered", D3)), tol_p)
    comp = []
    for s_, v in cpl[("registered", D1)]["Psi_out"].items():
        for li in range(len(v)):
            g = lambda o: float(cpl[("registered", o)]["Psi_out"][s_][li])
            comp.append(dict(name=f"far:{s_}:{li}", J=abs(g(D1) - g(-D1)), K=max(abs(g(D3) - g(D1)), abs(g(-D3) - g(-D1)))))
    n = len(cpl[("registered", D1)]["V_mid_in"])
    s3.update(all_far=dict(max_J=max(comp, key=lambda x: x["J"]), max_K=max(comp, key=lambda x: x["K"])),
              resid_at=[dict(off=o, resid_max=float(cpl[("registered", o)]["resid_max"]), limiting=cpl[("registered", o)]["limiting"],
                             fill_max=float(np.abs(cpl[("registered", o)]["resid_scaled"][:n]).max()),
                             far_max=float(np.abs(cpl[("registered", o)]["resid_scaled"][n:]).max())) for o in (-D3, -D1, D1, D3)])
    # X0
    minus = [o for o in offs if o < 0.0]
    plus = [o for o in offs if o > 0.0]
    x1 = []
    for o in minus:                                                    # §7 deviation 2: segment j's own quantities
        ra, rr = loc[("area", o)], loc[("registered", o)]
        se = seg_equal(ra, rr, j)
        whole = bool(e._js(_no(ra, "probe", "detail")) == e._js(_no(rr, "probe", "detail")))
        x1.append(dict(off=o, equal=se["equal"], bad=se["bad"], detail=se["detail"], whole_record_equal=whole))

    def plus_check(rec, o, where):
        d = dj(rec)
        wp = physical_wet(seg, float(rec["V_mid_in"][j]), h_ae_f)
        dS = d["L"] * (1.0 - d["wet"]) * abs(d["S_d1"] - d["S_d0"])
        c2 = dict(dry_noflow=bool(d["dry_wall"] == "noflow" and d["dry_far"] == "noflow"),
                  Ed_zero=bool(d["Ed"] == 0.0 and d["F_dry"] == 0.0 and rec["Ed"][j] == 0.0 and rec["Ed_proposal"][j] == 0.0),
                  storage=bool(dS <= STORE_TOL))
        c3 = dict(physical=bool(abs(d["wet"] - wp) <= WET_TOL), range_=bool(WET_LO <= d["wet"] < 1.0))
        return dict(off=o, where=where, U=d["U"], wet=d["wet"], wet_physical=wp, dS_m3=dS, Ed=d["Ed"], F_dry=d["F_dry"],
                    c2=c2, c3=c3, pass_=bool(all(c2.values()) and all(c3.values())))
    x23 = [plus_check(loc[("area", o)], o, "local") for o in plus] + [plus_check(cpl[("area", D1)], D1, "coupled")]
    x_ref = att["recs"][-1]
    X0 = dict(passes=bool(x1 and all(z["equal"] for z in x1) and all(z["pass_"] for z in x23)), c1_minus=x1, c23_plus=x23,
              coupled_minus_seg_equal=seg_equal(cpl[("area", -D1)], cpl[("registered", -D1)], j)["equal"],
              other_U0_at_x_ref=[k for k, u in enumerate(x_ref["u_sum"]) if float(u) <= 0.0 and k != j])
    # S4 (§7 deviation 2: the 'area' map across V_thr,j)
    s4 = s4_reading(s1["J_E"], E("area", D1), E("area", -D1), P("area", D1), P("area", -D1), tol_p)
    s4["registered_form"] = dict(J_E=abs(E("area", D1) - E("registered", -D1)), J_psi=abs(P("area", D1) - P("registered", -D1)),
                                 psi_area_minus_registered_at_minus_d1=P("area", -D1) - P("registered", -D1))
    reg_plus = [dict(off=o, dry_wall=dj(loc[("registered", o)])["dry_wall"], dry_far=dj(loc[("registered", o)])["dry_far"],
                     Ed=dj(loc[("registered", o)])["Ed"], F_dry=dj(loc[("registered", o)])["F_dry"], wet=dj(loc[("registered", o)])["wet"],
                     L_dS_d=dj(loc[("registered", o)])["L"] * (dj(loc[("registered", o)])["S_d1"] - dj(loc[("registered", o)])["S_d0"]))
                for o in plus]
    off_plus = [dict(off=o, Ed=dj(loc[("off", o)])["Ed"], F_dry=dj(loc[("off", o)])["F_dry"], wet=dj(loc[("off", o)])["wet"],
                     dry_wall=dj(loc[("off", o)])["dry_wall"], dry_far=dj(loc[("off", o)])["dry_far"],
                     release_m3=dj(loc[("off", o)])["L"] * (1.0 - dj(loc[("off", o)])["wet"]) * (dj(loc[("off", o)])["S_d1"] - dj(loc[("off", o)])["S_d0"]))
                for o in plus]
    stor = {}
    for rule in ("registered", "area"):
        for o in (-D1, D1):
            d = dj(loc[(rule, o)])
            stor[f"{rule} {o:+g}"] = dict(wet=d["wet"], implied_m3=d["L"] * (d["wet"] * d["S_w0"] + (1.0 - d["wet"]) * d["S_d0"]))
    s4.update(registered_plus=reg_plus, off_plus=off_plus, implied_storage=stor,
              implied_jump_registered_m3=stor[f"registered {D1:+g}"]["implied_m3"] - stor[f"registered {-D1:+g}"]["implied_m3"],
              implied_jump_area_m3=stor[f"area {D1:+g}"]["implied_m3"] - stor[f"registered {-D1:+g}"]["implied_m3"])
    if M0["passes"] and S0["pass_"]:
        r.update(S1=s1, S2=s2, S3=s3, S4=s4)
    else:
        r.update(S1_unread=s1, S2_unread=s2, S3_unread=s3, S4_unread=s4)
    r["X0"] = X0
    return r


def stage_S(out, log=print):
    import w4b1dd_diag as dd
    _refuse(out, STAGE_JSON["S"])
    _b_passed(out)
    missing = [nm for nm in ATTEMPTS if fl._load_json(out, f"W4b2t_R_{nm}") is None]
    if missing:
        raise SystemExit(f"S runs after R (prereg §1): missing {missing}")
    geo = geometry()
    res = dict(prereg=PREREG, deviation=1, deltas=list(DELTAS), d1=D1, d2=D2, d3=D3, tol_p=TOL_P, attempts={}, cost_limited=False)
    t_stage = time.perf_counter()
    for name in ATTEMPTS:
        if time.perf_counter() - t_stage > CAP_MIN["S"] * 60.0:
            res["cost_limited"] = True
            res["attempts"][name] = dict(reading="not run (S wall cap)")
            continue
        att = attempt(name)
        tag = f"S_{name}"
        moved = dd._fresh_dir(out, tag)
        wd = w.fresh(os.path.join(out, tag))
        psi, cfg, S_eff, kw = construction()
        x = dict(source=att["dir"], k=att["k"], checkpoint=att["ck_path"], checkpoint_sha256=att["ck_sha256"], moved_aside=moved, limiting=att["limiting"])
        t0 = time.perf_counter()
        try:
            got, _n, _h = w.run_coupled(cfg, KIND, S_eff, wd, log=log, probe=_probe_plan(att, geo), **_run_kw(att, psi), **kw)
            got = json.loads(json.dumps(got["probe"], default=float))
            with open(os.path.join(wd, "probe_records.json"), "x") as f:
                json.dump(got, f)
            x.update(s_readings(att, got, geo), infeasible=None)
            nat = {}
            for idn in (z for z in got["identity"] if z["host"]):
                nm_new, nm_ref = idn["rec"]["host"]["run_name"], att["recs"][idn["it"]]["host"]["run_name"]
                pa, pb = os.path.join(wd, f"{nm_new}.out.press.00001.pfb"), os.path.join(att["dir"], f"{nm_ref}.out.press.00001.pfb")
                nat[str(idn["it"])] = dict(run=nm_new, ref=nm_ref, press_equal=bool(os.path.exists(pa) and os.path.exists(pb)
                                                                                     and open(pa, "rb").read() == open(pb, "rb").read()),
                                           full_deck_equal=(e.full_decks_equal(wd, att["dir"], [nm_new])["pass_"] if nm_new == nm_ref else None))
            x["M0"]["natives_reported"] = nat
        except RuntimeError as err:
            x["infeasible"] = f"stalled: {err}"
        except SystemExit as err:
            x["infeasible"] = f"ParFlow aborted (pftools sys.exit {err.code})"
        x["wall_s"] = time.perf_counter() - t0
        x["native"] = n2.native_totals(wd)
        res["attempts"][name] = x
        log(f"  S {name}: M0 {x.get('M0', {}).get('passes')}; S0 {x.get('S0', {}).get('pass_')}; S1 {x.get('S1', {}).get('reading')} "
            f"(ratio-1 {x.get('S1', {}).get('ratio_minus_1')}); S2 {x.get('S2', {}).get('reading')}; S3 {x.get('S3', {}).get('reading')} "
            f"(J/tol {x.get('S3', {}).get('J_over_tol')}); S4 {x.get('S4', {}).get('reading')}; X0 {x.get('X0', {}).get('passes')}; "
            f"{x['wall_s']:.0f} s; infeasible {x['infeasible']}")
    res["wall_s"] = time.perf_counter() - t_stage
    _save(out, "S", res)


# ---- the summary --------------------------------------------------------------------------------------------------------------------
def summary_of(out):
    S = fl._load_json(out, STAGE_JSON["S"]) or dict(attempts={})
    Sa = S["attempts"]
    X0_all = bool(len(Sa) == len(ATTEMPTS) and all((x.get("X0") or {}).get("passes") for x in Sa.values()))
    att, per = {}, {}
    for name in ATTEMPTS:
        R, X, s = fl._load_json(out, f"W4b2t_R_{name}"), fl._load_json(out, f"W4b2t_X_{name}"), Sa.get(name, {})
        rd = lambda d, key: ((d or {}).get(key) or {}).get("reading")
        x = dict(I=bool(R and R["I"]["passes"]), M0=bool((s.get("M0") or {}).get("passes")), S0=bool((s.get("S0") or {}).get("pass_")),
                 X0=X0_all, S1=rd(s, "S1"), ratio_minus_1=(s.get("S1") or {}).get("ratio_minus_1"), S2_labels=(s.get("S2") or {}).get("labels"),
                 S3=rd(s, "S3"), J_psi=(s.get("S3") or {}).get("J_psi"), S4=rd(s, "S4"),
                 R1=((R or {}).get("R1") or {}).get("reading", "not readable (run)"), R_last8=(((R or {}).get("R1") or {}).get("switches_j") or {}).get("last8", 0),
                 X1=((X or {}).get("X1") or {}).get("reading", "not readable (run)"))
        x["combined"] = combined_reading(x)
        att[name] = x
        per[name] = dict(x, X0_attempt=bool((s.get("X0") or {}).get("passes")), R_switches=(((R or {}).get("R1") or {}).get("switches_j")),
                         X_dry_closures=(X or {}).get("dry_closures"))
    ov = overall_reading([x["combined"] for x in att.values()])
    return dict(prereg=PREREG, deviation=1, attempts=per, X0_all=X0_all, overall=ov, predictions=score_predictions(att, ov))


def stage_summary(out, log=print):
    _refuse(out, STAGE_JSON["summary"])
    g = summary_of(out)
    _save(out, "summary", g)
    log(json.dumps(dict(overall=g["overall"], combined={k: v["combined"] for k, v in g["attempts"].items()},
                        predictions={k: v["hit"] for k, v in g["predictions"].items()}), indent=1))


# ---- B ------------------------------------------------------------------------------------------------------------------------------
def _refuse(out, name):
    if os.path.exists(os.path.join(out, name + ".json")):
        raise SystemExit(f"{name}.json exists (immutable): the stage is not re-run")


def _b_passed(out):
    B = fl._load_json(out, STAGE_JSON["B"])
    if B is None or not B.get("all_pass"):
        raise SystemExit("B has not passed: nothing native runs (prereg §1)")
    return B


def _save(out, key, rec):
    fl._save_json(out, STAGE_JSON[key], q.r._js(rec))


def stage_B(out, log=print):
    """§2.4: tests/test_w4b2t.py, the network suite and the cases suite (W4b-2q's B)."""
    import concurrent.futures as cf
    import subprocess
    import xml.etree.ElementTree as ET
    _refuse(out, STAGE_JSON["B"])
    os.makedirs(out, exist_ok=True)
    net_dir = os.path.normpath(os.path.join(HERE, "..", "..", "network"))
    t0 = time.perf_counter()

    def suite(key, cwd, args):
        xml = os.path.join(out, f"B_{key}_junit.xml")
        if os.path.exists(xml):
            raise SystemExit(f"{xml} exists (immutable)")
        p = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", f"--junitxml={xml}"] + args, cwd=cwd,
                           capture_output=True, text=True)
        cases = {}
        for tc in ET.parse(xml).getroot().iter("testcase"):
            st = ("failed" if tc.find("failure") is not None or tc.find("error") is not None else
                  ("skipped" if tc.find("skipped") is not None else "passed"))
            cases[f"{tc.get('classname')}::{tc.get('name')}"] = st
        counts = {s: sum(1 for v in cases.values() if v == s) for s in ("passed", "failed", "skipped")}
        return key, dict(returncode=p.returncode, counts=counts, failed=[k for k, v in cases.items() if v == "failed"],
                         tail=p.stdout.splitlines()[-3:], cases=(cases if key == "U" else None), wall_s=time.perf_counter() - t0)

    jobs = (("U", net_dir, ["tests/test_w4b2t.py"]), ("network", net_dir, ["tests"]), ("cases", HERE, ["."]))
    with cf.ThreadPoolExecutor(max_workers=3) as ex:
        res = dict(f.result() for f in [ex.submit(suite, *jb) for jb in jobs])
    for k, v in res.items():
        log(f"  B {k}: {v['counts']}; rc {v['returncode']}; {v['wall_s']:.0f} s")
    u = res["U"]
    rec = dict(prereg=PREREG, deviation=1, wall_s=time.perf_counter() - t0, results=res,
               u_pass=bool(u["returncode"] == 0 and u["counts"]["failed"] == 0 and u["counts"]["skipped"] == 0 and u["cases"]),
               all_pass=bool(all(v["returncode"] == 0 for v in res.values()) and u["counts"]["skipped"] == 0))
    _save(out, "B", rec)
    log(f"  B: U pass {rec['u_pass']}; all pass {rec['all_pass']}; {rec['wall_s']:.0f} s")
    if not rec["all_pass"]:
        raise SystemExit("B failed: nothing native runs (prereg §1)")


# ---- review (record §8) ---------------------------------------------------------------------------------------------------------------
def stage_review(out, log=print):
    """Record §8 (Codex's review, 2026-10-16): the archive-only supplement. Reads the stage JSONs, the replays' and the probes'
    records, and K_fo's and C2's iterate archives; no native run; no stage JSON is rewritten. The registered readings and the
    predictions reproduce; the v2 reader reads the same five labels (§8.5); the review's R / X table (§8.2); the dry walls' activity
    on every archived state (§8.1); the band layers that receive the exchange (§8.4)."""
    _refuse(out, STAGE_JSON["review"])
    t0 = time.perf_counter()
    rt = lambda x: json.loads(json.dumps(q.r._js(x)))
    G = fl._load_json(out, STAGE_JSON["summary"])
    if G is None:
        raise SystemExit("the summary has not run")
    g = rt(summary_of(out))
    labels = {k: v["combined"] for k, v in G["attempts"].items()}
    v2 = {k: combined_reading_v2(v) for k, v in G["attempts"].items()}
    registered = dict(overall_equal=bool(g["overall"] == G["overall"]), combined_equal=bool({k: v["combined"] for k, v in g["attempts"].items()} == labels),
                      predictions_equal=bool(g["predictions"] == G["predictions"]), overall=G["overall"], combined=labels,
                      v2=v2, v2_equal=bool(v2 == labels), v2_overall=overall_reading(v2.values()), reader_version=READER_VERSION)
    log(f"  registered: overall {registered['overall_equal']}, combined {registered['combined_equal']}, predictions "
        f"{registered['predictions_equal']}; v2 equal {registered['v2_equal']} ({registered['v2_overall']})")
    table, act, vt = {}, {}, _v_thr_of(out)
    for name in ATTEMPTS:
        row = {}
        for st in ("R", "X"):
            J = fl._load_json(out, f"W4b2t_{st}_{name}")
            r1 = J[f"{st}1"]
            row[st] = dict(reading=r1["reading"], evaluations=r1["costs"]["evaluations"], last_resid_max=r1["resid_max"][-1],
                           last_V_minus_V_thr=r1["last"]["V_mid_j"] - vt[name], last_wet_j=r1["last"]["wet_j"])
            recs, _st = _replay_records(os.path.join(out, f"{st}_{name}"))
            act[f"{st}_{name}"] = dry_wall_activity(recs)
        act[f"S_{name}"] = probe_dry_activity(json.load(open(os.path.join(out, f"S_{name}", "probe_records.json"))))
        table[name] = row
    band = {}
    for nm, d in SRC.items():
        J = _iterates(d)
        act[f"source_{nm}"] = dict(dry_wall_activity(J["records"]), records=len(J["records"]), chunks=len({int(x["k"]) for x in J["records"]}),
                                   t_max=max(float(x["t"]) for x in J["records"]))
        band[nm] = J["band"]
    band["R_K62"] = n2._records(os.path.join(out, "R_K62"))["band"]
    all_zero = bool(all(v["active"] == 0 for v in act.values()))
    log(f"  dry walls: any active {not all_zero}; " + "; ".join(f"{k} {v.get('segment_iterates', v.get('segment_points'))}/{v['seepage']}/{v['active']}"
                                                         for k, v in act.items()))
    rec = dict(prereg=PREREG, review=REVIEW, reads=sorted([os.path.join(out, f) for f in os.listdir(out) if f.endswith(".json")] +
                                                          [os.path.join(d, "iterates.json") for d in SRC.values()]),
               registered=registered, table=table, dry_wall_activity=act, dry_walls_all_inactive=all_zero, band=band,
               wall_s=time.perf_counter() - t0)
    _save(out, "review", rec)
    log(f"  review: {rec['wall_s']:.1f} s")


STAGES = {"B": stage_B, "R": stage_R, "S": stage_S, "X": stage_X, "summary": stage_summary, "review": stage_review}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stage", required=True, choices=sorted(STAGES))
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--only", default=None, help="R / X: a comma-separated subset of the attempts")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    log_path = os.path.join(args.out, f"stage_{args.stage}.log")

    def log(msg):
        print(msg, flush=True)
        with open(log_path, "a") as f:
            f.write(msg + "\n")
    log(f"== W4b-2t stage {args.stage} {time.strftime('%Y-%m-%dT%H:%M:%S')}")
    fn = STAGES[args.stage]
    if args.stage in ("R", "X"):
        fn(args.out, only=args.only, log=log)
    else:
        fn(args.out, log=log)


if __name__ == "__main__":
    main()
