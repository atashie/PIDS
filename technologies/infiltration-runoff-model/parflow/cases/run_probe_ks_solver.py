#!/usr/bin/env python3
"""E1 (Ks-saturation) + E2 (solver-envelope) probe driver -- the 2026-07-02 reassessment probes.

PRE-REGISTERED classification rules live in docs/plans/2026-07-02-feature-representation-
reassessment.md S5 (post-Codex rev. 2) and are implemented here as tested pure functions
(test_probe_gates.py, written RED before this module existed):

  * ks_star / saturates -- E1: K* = the smallest Ks such that every rung >= K* is VALID and within
    1 pp of the banked 864 reference, INCLUDING the 8640 top rung (upward insensitivity -- without
    it, NOT saturated). "Saturates" iff K* <= 86.4. Classification is FINAL only after a 96x40x16
    confirm at K* passes |delta_96(K*) - D96_REF_PP| <= 1 pp (D96_REF_PP = -12.85, the porosity-
    corrected 96-rung value; amended from the v1 record's biased -13.78 before the confirm was
    unblinded -- see the probe record S0). NOTE post-review: the 96 rungs share effective width
    0.3125 m (10 columns), so the confirm is internally consistent; the per-width headline is
    -41.1 pp/m (probe record S6).
  * wall_opened -- E2: 41/41 frames + storm phase complete (no partial-storm artifact).
  * control_gate -- E2 answer-invariance: variant frac vs the banked PFMG frac on the VALID case;
    <= 0.1 pp pass, <= 0.5 pp flag (usable with caution), else REJECT (the variant moves the
    answer, not just convergence).

E1b (contrast x wall interaction: the zg1.15 wall re-run at K*) and the E1 fine confirm are
CONDITIONAL on the ladder outcome and deliberately NOT in the static matrix.

    (inside WSL)  python run_probe_ks_solver.py --run       # pending docker runs (skip done)
                  python run_probe_ks_solver.py --analyze   # tables + pre-registered gates
"""
import argparse
import os
import shutil

import numpy as np

import feature_analysis as fa
import run_feature_sweep as rs

KS_REF = 864.0        # the banked v1 fill Ks (clay_feat_w0.3_nogw_g48x20x16)
KS_SAT_MAX = 86.4     # "saturates" iff K* <= this (>= 10x contrast relief below the banked fill)
TOL_PP = 1.0
D96_REF_PP = -12.85   # the grid-converged w=0.30 delta (NX=96) under the POROSITY CORRECTION
                      # (amended from the v1 record's -13.78 BEFORE the confirm run was unblinded:
                      # the fill-porosity accounting bug shifted every feature delta ~+0.7..1.9 pp)

FEAT = {"PF_TRENCH_W": "0.30", "PF_NOGW": "1"}
BASE = {"PF_FEATURE": "0", "PF_NOGW": "1"}

PROBES = [
    # E2 answer-invariance CONTROLS first (cheap; variants are only trustworthy if these pass)
    rs._spec("e2C_ctrl_walker2", {**FEAT, "PF_ETA": "Walker2"}),
    rs._spec("e2C_ctrl_smg", {**FEAT, "PF_PRECOND": "SMG"}),
    # E1 Ks ladder (closed-base, same coarse grid; the 864 rung = the BANKED run, loaded not re-run)
    rs._spec("e1_ks0.864", {**FEAT, "PF_FEAT_KS": "0.864"}),
    rs._spec("e1_ks8.64", {**FEAT, "PF_FEAT_KS": "8.64"}),
    rs._spec("e1_ks86.4", {**FEAT, "PF_FEAT_KS": "86.4"}),
    rs._spec("e1_ks8640", {**FEAT, "PF_FEAT_KS": "8640"}),
    # E2 wall A: feature x thin-top-cell (zg1.15; stalled PFMG @ SUBSTEPS 20 AND 40) -- one factor each
    rs._spec("e2A_walker2", {**FEAT, "PF_ZGROWTH": "1.15", "PF_SUBSTEPS": "20", "PF_ETA": "Walker2"}),
    rs._spec("e2A_smg", {**FEAT, "PF_ZGROWTH": "1.15", "PF_SUBSTEPS": "20", "PF_PRECOND": "SMG"}),
    # E2 wall B: narrow width at strict tol (w=0.15 @ 1e-6 default; stalled PFMG) -- one factor each
    rs._spec("e2B_walker2", {"PF_TRENCH_W": "0.15", "PF_NOGW": "1", "PF_ETA": "Walker2"}),
    rs._spec("e2B_smg", {"PF_TRENCH_W": "0.15", "PF_NOGW": "1", "PF_PRECOND": "SMG"}),
]


# ---------------- pre-registered gate logic (tested in test_probe_gates.py) ----------------

def ks_star(deltas, tol_pp=TOL_PP):
    """K* per the E1 rule. deltas: {Ks: (delta_pp, valid)}. Returns (K* or None, reason)."""
    if KS_REF not in deltas or not deltas[KS_REF][1]:
        return None, "ref rung (864) missing/invalid"
    d_ref = deltas[KS_REF][0]
    top = max(deltas)
    if top <= KS_REF:
        return None, "no rung above ref -- upward insensitivity unestablished"
    d_top, ok_top = deltas[top]
    if not ok_top:
        return None, f"top rung ({top:g}) invalid -- upward insensitivity unestablished"
    if abs(d_top - d_ref) > tol_pp:
        return None, f"no upward insensitivity (top rung departs ref by {abs(d_top - d_ref):.2f} pp)"
    star = KS_REF
    for ks in sorted(deltas, reverse=True):
        if ks >= star:
            continue
        d, ok = deltas[ks]
        if ok and abs(d - d_ref) <= tol_pp:
            star = ks
        else:
            break  # the first departing/invalid rung below stops downward certification
    return star, f"all valid rungs >= {star:g} within {tol_pp:g} pp of the 864 ref"


def saturates(ks):
    return ks is not None and ks <= KS_SAT_MAX


def wall_opened(times, storm_dur, t_end, expected_frames=41):
    """E2 'wall opened': the full 41-frame storm+recession completed (no partial-storm artifact)."""
    t = np.asarray(times, float)
    if t.size != expected_frames:
        return False
    in_storm = t[t <= storm_dur + 1e-9]
    if in_storm.size == 0 or float(in_storm.max()) < 0.999 * storm_dur:
        return False
    return bool(float(t.max()) >= 0.999 * t_end)


def control_gate(frac_variant, frac_banked):
    """Answer-invariance bands on the banked VALID case: pass / flag / reject."""
    dpp = abs(frac_variant - frac_banked) * 100.0
    if dpp <= 0.1:
        return "pass"
    if dpp <= 0.5:
        return "flag"
    return "reject"


# ---------------- run / analyze ----------------

def _load(env, grid=rs.COARSE):
    p = rs.npz_path(env, grid)
    return fa.load(p) if os.path.exists(p) else None


def _summ(env, grid=rs.COARSE):
    z = _load(env, grid)
    return fa.analyze_run(z) if z is not None else None


def do_run():
    src = os.path.join(os.path.dirname(os.path.abspath(__file__)), rs.DECK)
    os.makedirs(rs.RUN_DIR, exist_ok=True)
    shutil.copy(src, os.path.join(rs.RUN_DIR, rs.DECK))
    print(f"=== probes --run : {len(PROBES)} specs (skipping completed); deck refreshed ===", flush=True)
    for spec in PROBES:
        rs.run_one(spec)
    print("=== probes --run DONE ===", flush=True)


def do_analyze():
    base = _summ(BASE)
    banked = _summ(FEAT)
    if not (base and banked):
        print("!! banked base/feature runs missing -- cannot analyze")
        return
    fb = banked["frac"]

    # ---- E1: Ks-saturation ladder (pre-registered K* rule) ----
    print("\n## E1 -- Ks-saturation ladder (closed-base, w=0.30, coarse 48x20x16; ref = banked 864)")
    print(f"   base frac = {base['frac']:.4f}   banked 864 delta = {(fb - base['frac'])*100.0:+.2f} pp")
    deltas = {KS_REF: ((fb - base["frac"]) * 100.0, not banked.get("stalled"))}
    for ks_s in ("0.864", "8.64", "86.4", "8640"):
        env = {**FEAT, "PF_FEAT_KS": ks_s}
        s, src = _summ(env), ""
        if s is None or s.get("stalled"):
            # PFMG rung invalid -> fall back to an SMG-sourced fill IF present (SMG passed the
            # answer-invariance control at 0.000 pp; the fill is labeled, never silent)
            s_smg = _summ({**env, "PF_PRECOND": "SMG"})
            if s_smg is not None and not s_smg.get("stalled"):
                s, src = s_smg, "  [SMG-sourced fill; control PASS]"
        if s is None:
            print(f"   Ks={ks_s:>7s}: (pending)")
            continue
        valid = not s.get("stalled")
        d = (s["frac"] - base["frac"]) * 100.0
        deltas[float(ks_s)] = (d, valid)
        print(f"   Ks={ks_s:>7s}: frac={s['frac']:.4f}  delta={d:+.2f} pp  contrast={float(ks_s)/0.148:8.0f}x"
              f"  {'VALID' if valid else 'STALLED (invalid)'}{src}")
    star, why = ks_star(deltas)
    print(f"   K* = {star if star is None else format(star, 'g')}  ({why})")
    if star is not None:
        print(f"   -> {'SATURATES (K* <= 86.4)' if saturates(star) else 'does NOT saturate (K* > 86.4)'}"
              f"  [pre-registered: classification FINAL only after the 96-rung confirm at K*]")
        conf = _summ({**FEAT, "PF_FEAT_KS": format(star, 'g')}, rs.FINE2) if star != KS_REF else None
        base96 = _summ(BASE, rs.FINE2)
        if conf is not None and base96 is not None and not conf.get("stalled"):
            d96 = (conf["frac"] - base96["frac"]) * 100.0
            print(f"   96-rung confirm at K*={star:g}: delta_96={d96:+.2f} pp vs {D96_REF_PP:+.2f} pp"
                  f"  -> {'CONFIRM PASS' if abs(d96 - D96_REF_PP) <= TOL_PP else 'CONFIRM FAIL'}")
        elif star != KS_REF:
            print(f"   96-rung confirm PENDING: run docker with PF_TRENCH_W=0.30 PF_NOGW=1 "
                  f"PF_FEAT_KS={star:g} PF_SUBSTEPS=20 PF_NX=96 PF_NY=40 PF_NZ=16")

    # ---- E2: solver-envelope (controls first, then walls) ----
    print("\n## E2 -- solver-envelope probe (walls established at PFMG+EtaConstant)")
    print(f"   answer-invariance controls (banked valid case, PFMG frac={fb:.4f}):")
    ctrl_status = {}
    for lab, env in (("walker2", {**FEAT, "PF_ETA": "Walker2"}), ("smg", {**FEAT, "PF_PRECOND": "SMG"})):
        s = _summ(env)
        if s is None:
            print(f"     {lab:8s}: (pending)")
            continue
        g = control_gate(s["frac"], fb) if not s.get("stalled") else "reject(STALLED)"
        ctrl_status[lab] = g
        print(f"     {lab:8s}: frac={s['frac']:.4f}  |d|={abs(s['frac']-fb)*100.0:.3f} pp  -> {g.upper()}"
              f"{'' if not s.get('stalled') else '  (control itself STALLED on the valid case!)'}")
    for wall, cases in (("A (feat zg1.15, SUBSTEPS=20; PFMG stalled @20 AND @40)",
                         (("walker2", {**FEAT, "PF_ZGROWTH": "1.15", "PF_SUBSTEPS": "20", "PF_ETA": "Walker2"}),
                          ("smg", {**FEAT, "PF_ZGROWTH": "1.15", "PF_SUBSTEPS": "20", "PF_PRECOND": "SMG"}))),
                        ("B (feat w=0.15 @ tol 1e-6; PFMG stalled)",
                         (("walker2", {"PF_TRENCH_W": "0.15", "PF_NOGW": "1", "PF_ETA": "Walker2"}),
                          ("smg", {"PF_TRENCH_W": "0.15", "PF_NOGW": "1", "PF_PRECOND": "SMG"})))):
        print(f"   wall {wall}:")
        for lab, env in cases:
            z = _load(env)
            if z is None:
                print(f"     {lab:8s}: (pending)")
                continue
            opened = wall_opened(z["times"], float(np.asarray(z["storm_dur"])), float(np.asarray(z["t_end"])))
            nfr = int(np.asarray(z["times"]).size)
            ctl = ctrl_status.get(lab, "?")
            verdict = "OPENED" if (opened and ctl == "pass") else \
                      ("opened-but-control-" + ctl.upper() if opened else "WALLED")
            s = fa.analyze_run(z)
            print(f"     {lab:8s}: frames={nfr}/41  frac={s['frac']:.4f}  -> {verdict}")

    print("\n(decision table: docs/plans/2026-07-02-feature-representation-reassessment.md S5)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", action="store_true")
    ap.add_argument("--analyze", action="store_true")
    a = ap.parse_args()
    if not (a.run or a.analyze):
        a.run = a.analyze = True
    if a.run:
        do_run()
    if a.analyze:
        do_analyze()


if __name__ == "__main__":
    main()
