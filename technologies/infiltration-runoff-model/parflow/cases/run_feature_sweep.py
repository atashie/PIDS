#!/usr/bin/env python3
"""ParFlow PIDS feature-trench SWEEP driver (v1) -- reproducible orchestration + analysis.

Decision (Arik, 2026-07-01): BANK the CLOSED-BASE (NOGW) reading as the v1 headline -- the clean,
cross-validated infiltration-trench number (the drain-open scenario is BC-artifact-dominated: the
full-depth high-K trench short-circuits the DirEquil constant-head face). So the sweep is the
closed-base width sweep + a grid-convergence rung, plus a couple of drain-open + setback runs to
BOUND the artifact (not as a headline).

Runs Docker-in-WSL (USAGE.md conventions: native /root fs, explicit mount path). Skips completed
runs (idempotent/resumable). Analysis reuses the tested feature_analysis functions.

    (inside WSL)  python run_feature_sweep.py --run       # execute pending docker runs (skip done)
                  python run_feature_sweep.py --analyze    # load npzs -> deltas/gates/table -> .csv
                  python run_feature_sweep.py              # both

Long run phase -> launch --run detached in the background (the W0 lesson).
"""
import argparse
import os
import shutil
import subprocess

import numpy as np

import feature_analysis as fa

RUN_DIR = "/root/parflow-runs/trench_v1"
SUMDIR = os.path.join(RUN_DIR, "summaries")
DECK = "feature_trench_tiltedv.py"
IMAGE = "parflow/parflow:latest"

COARSE = (48, 20, 16)
FINE = (72, 30, 16)
FINE2 = (96, 40, 16)     # 9.6 cells across a 0.30 m trench
FINE3 = (128, 54, 16)    # 12.8 cells across (held in reserve pending the 96 rung)


def _spec(label, env, grid=COARSE):
    return dict(label=label, env=env, grid=grid)


# v1 matrix. base_* + feat_w0.3_* (coarse) already exist from the smoke slice -> auto-skipped.
MATRIX = [
    _spec("base_full", {"PF_FEATURE": "0"}),                                  # artifact context
    _spec("base_nogw", {"PF_FEATURE": "0", "PF_NOGW": "1"}),                  # headline baseline
    # w=0.15 (2.4 cells across) STALLS at tol 1e-6: KINSOL_KRYLOV_FAILURE, residual plateau 7.64e-6
    # (the stiff-convergent near-miss W0b documented). Relax to 1e-5 (residual 7.6e-6 < 1e-5) -- the
    # documented numerical lever; tol-insensitivity spot-checked at w=0.30 (feat_w0.3_nogw_tol1e5).
    _spec("feat_w0.15_nogw", {"PF_TRENCH_W": "0.15", "PF_NOGW": "1", "PF_TOL": "1e-5"}),   # headline sweep
    _spec("feat_w0.3_nogw", {"PF_TRENCH_W": "0.30", "PF_NOGW": "1"}),
    _spec("feat_w0.6_nogw", {"PF_TRENCH_W": "0.60", "PF_NOGW": "1"}),
    # tol-insensitivity spot-check: w=0.30 at 1e-5 vs the 1e-6 headline (must agree -> mixed-tol sweep OK)
    _spec("feat_w0.3_nogw_tol1e5", {"PF_TRENCH_W": "0.30", "PF_NOGW": "1", "PF_TOL": "1e-5"}),
    _spec("feat_w0.3_full", {"PF_TRENCH_W": "0.30"}),                        # artifact context (touching)
    _spec("feat_w0.3_full_sb2", {"PF_TRENCH_W": "0.30", "PF_TRENCH_SETBACK": "2"}),  # artifact bound
    # near-surface VERTICAL convergence (Arik's chosen direction): closed-base, top cell 62.5->18mm at
    # CONSTANT NZ. Thin top cell is stiffer -> needs SUBSTEPS=20 (thin-cell CFL; the general stall fix).
    _spec("base_nogw_zg1.15", {"PF_FEATURE": "0", "PF_NOGW": "1", "PF_ZGROWTH": "1.15", "PF_SUBSTEPS": "20"}),
    _spec("feat_w0.3_nogw_zg1.15", {"PF_TRENCH_W": "0.30", "PF_NOGW": "1", "PF_ZGROWTH": "1.15", "PF_SUBSTEPS": "20"}),
    # HORIZONTAL (feature-resolution) convergence ladder -- the feature effect is not converged at 72
    # (-11 -> -14.7 pp); refine NX. Near-surface walls for the feature, so this is the viable direction.
    _spec("base_nogw_fine", {"PF_FEATURE": "0", "PF_NOGW": "1", "PF_SUBSTEPS": "20"}, FINE),
    _spec("feat_w0.3_nogw_fine", {"PF_TRENCH_W": "0.30", "PF_NOGW": "1", "PF_SUBSTEPS": "20"}, FINE),
    _spec("base_nogw_96", {"PF_FEATURE": "0", "PF_NOGW": "1", "PF_SUBSTEPS": "20"}, FINE2),
    _spec("feat_w0.3_nogw_96", {"PF_TRENCH_W": "0.30", "PF_NOGW": "1", "PF_SUBSTEPS": "20"}, FINE2),
    _spec("base_nogw_128", {"PF_FEATURE": "0", "PF_NOGW": "1", "PF_SUBSTEPS": "20"}, FINE3),
    _spec("feat_w0.3_nogw_128", {"PF_TRENCH_W": "0.30", "PF_NOGW": "1", "PF_SUBSTEPS": "20"}, FINE3),
]


# ---- A2 conveyance battery (A0 doc §11 re-registration; record a0_conveyance_spike__2026-07-05) --
# construction = _pad_ps0.1 sb1 sd0.6; S1b/S2b/S3b/S4b (already banked) carry base/864/86.4/duration.
PADGRID = (48, 24, 16)
_PS = {"PF_OUTLET_PAD": "1", "PF_PAD_SY": "0.10", "PF_TRENCH_SETBACK": "1",
       "PF_STORM_DUR": "0.6", "PF_TRENCH_W": "0.30"}
A2_MATRIX = [
    _spec("a2_ks8.64", {**_PS, "PF_FEAT_KS": "8.64"}, PADGRID),      # ladder bottom rung
    _spec("a2_ks8640", {**_PS, "PF_FEAT_KS": "8640"}, PADGRID),      # ladder top rung
    _spec("a2_pl1.2", {**_PS, "PF_PAD_LEN": "1.2"}, (48, 27, 16)),   # G-BC: pad length (W=5.4)
    _spec("a2_bs0.10", {**_PS, "PF_BERM_SY": "0.10"}, PADGRID),      # G-BC: berm crest x2
    _spec("a2_ps0.06", {**_PS, "PF_PAD_SY": "0.06"}, PADGRID),       # G-BC: outlet grade
    _spec("a2_gapr", {**_PS, "PF_GAP_SIDE": "right"}, PADGRID),      # G-BC: spillway side mirror
    _spec("a2_sb3", {**_PS, "PF_TRENCH_SETBACK": "3"}, PADGRID),     # outlet-amputation negative control
]

# ---- A3 artifact-exclusion addendum (A0 doc §12; Codex reclassification-review discharge) -------
A3_MATRIX = [
    _spec("a3_r96a", {**_PS, "PF_SUBSTEPS": "20"}, (96, 48, 16)),            # refinement ref (ps0.1)
    _spec("a3_r96b", {**_PS, "PF_PAD_SY": "0.06", "PF_SUBSTEPS": "20"}, (96, 48, 16)),  # refinement grade
    _spec("a3_crest", {**_PS, "PF_BERM_SY": "0.025"}, PADGRID),              # crest-softening control
    _spec("a3_drop", {**_PS, "PF_PAD_LEN": "1.2", "PF_PAD_SY": "0.05"}, (48, 27, 16)),  # same-total-drop
]

# ---- B0 storage-dominance classifier (A0 doc §6 + amendments; v1 FLAT-BOX closed-base deck) -----
_CI = {"PF_NOGW": "1", "PF_RAIN_RATE": "1.0", "PF_STORM_DUR": "0.15"}          # clay short-intense
_LG = {"PF_NOGW": "1", "PF_SCENARIOS": "loam", "PF_RAIN_RATE": "0.125", "PF_STORM_DUR": "1.2"}
B0_MATRIX = [
    _spec("b0_ci_base", {**_CI, "PF_FEATURE": "0"}),
    _spec("b0_ci_ks0.864", {**_CI, "PF_TRENCH_W": "0.30", "PF_FEAT_KS": "0.864"}),
    _spec("b0_ci_ks8.64", {**_CI, "PF_TRENCH_W": "0.30", "PF_FEAT_KS": "8.64"}),
    _spec("b0_ci_ks864", {**_CI, "PF_TRENCH_W": "0.30", "PF_FEAT_KS": "864"}),
    _spec("b0_lg_base", {**_LG, "PF_FEATURE": "0"}),
    _spec("b0_lg_ks0.864", {**_LG, "PF_TRENCH_W": "0.30", "PF_FEAT_KS": "0.864"}),
    _spec("b0_lg_ks8.64", {**_LG, "PF_TRENCH_W": "0.30", "PF_FEAT_KS": "8.64"}),
    _spec("b0_lg_ks864", {**_LG, "PF_TRENCH_W": "0.30", "PF_FEAT_KS": "864"}),
]


# ---- B0'/B1' pad batteries (Phase-B re-registration 2026-07-06, post-Codex; 15 runs) -----------
# Construction fixed at the declared outlet design (_pad_ps0.1); feature legs sb1 (open outlet)
# or sb3 (amputated = storage leg); reference storm 0.5 x 0.6 unless the boundary says otherwise.
# Burst + two-storm legs PRE-ARM SUBSTEPS 20 (the validated answer-invariant stall lever -- gapr
# in-battery control; B0-ci lesson: intense rain / wet-antecedent states = stiffness pockets).
_PB = {"PF_OUTLET_PAD": "1", "PF_PAD_SY": "0.10"}
_PBF1 = {**_PB, "PF_TRENCH_W": "0.30", "PF_TRENCH_SETBACK": "1"}   # feature, open outlet
_PBF3 = {**_PB, "PF_TRENCH_W": "0.30", "PF_TRENCH_SETBACK": "3"}   # feature, amputated
_PBB = {**_PB, "PF_FEATURE": "0"}                                   # baseline (no trench)
BPRIME_MATRIX = [
    # B0' storage-identity classifier (amputated legs; mild-contrast license for storage only)
    _spec("bp0_clay_amp8.64", {**_PBF3, "PF_FEAT_KS": "8.64", "PF_STORM_DUR": "0.6"}, PADGRID),
    _spec("bp0_loam_base", {**_PBB, "PF_SCENARIOS": "loam", "PF_STORM_DUR": "0.6"}, PADGRID),
    _spec("bp0_loam_amp8.64", {**_PBF3, "PF_SCENARIOS": "loam", "PF_FEAT_KS": "8.64",
                               "PF_STORM_DUR": "0.6"}, PADGRID),
    _spec("bp0_loam_amp864", {**_PBF3, "PF_SCENARIOS": "loam", "PF_STORM_DUR": "0.6"}, PADGRID),
    # B1' (i) rain-capped: storm shorter than the fill time
    _spec("bp1_cap_feat", {**_PBF1, "PF_STORM_DUR": "0.06"}, PADGRID),
    _spec("bp1_cap_base", {**_PBB, "PF_STORM_DUR": "0.06"}, PADGRID),
    # B1' (ii) soil competition: loam catchment, open outlet (base shared with bp0_loam_base)
    _spec("bp1_loam_feat", {**_PBF1, "PF_SCENARIOS": "loam", "PF_STORM_DUR": "0.6"}, PADGRID),
    # B1' (iii) intake-limited burst (same 0.15 m depth as (i), 4x the rate)
    _spec("bp1_burst_feat", {**_PBF1, "PF_RAIN_RATE": "2.0", "PF_STORM_DUR": "0.075",
                             "PF_SUBSTEPS": "20"}, PADGRID),
    _spec("bp1_burst_base", {**_PBB, "PF_RAIN_RATE": "2.0", "PF_STORM_DUR": "0.075",
                             "PF_SUBSTEPS": "20"}, PADGRID),
    # B1' (iv) WT-rise / antecedent consumption (long storm)
    _spec("bp1_wt_open", {**_PBF1, "PF_STORM_DUR": "1.2"}, PADGRID),
    _spec("bp1_wt_amp", {**_PBF3, "PF_STORM_DUR": "1.2"}, PADGRID),
    _spec("bp1_wt_base", {**_PBB, "PF_STORM_DUR": "1.2"}, PADGRID),
    # B1' (v) two-storm regeneration (PF_STORM_DUR unset -- the deck guard enforces the sequence)
    _spec("bp1_2s_open", {**_PBF1, "PF_TWO_STORM": "1", "PF_SUBSTEPS": "20"}, PADGRID),
    _spec("bp1_2s_amp", {**_PBF3, "PF_TWO_STORM": "1", "PF_SUBSTEPS": "20"}, PADGRID),
    _spec("bp1_2s_base", {**_PBB, "PF_TWO_STORM": "1", "PF_SUBSTEPS": "20"}, PADGRID),
]


# ---- FO spike (docs/plans/2026-07-07-free-outlet-shallow-trench-spike.md §3) -------------------
# Shallow (0.3 m) trench + SeepageFace free outlet at the hillslope toe, v1 domain + TFG.
FOGRID = (48, 20, 16)
_FO = {"PF_FREE_OUTLET": "1", "PF_TRENCH_W": "0.30", "PF_TRENCH_DEPTH": "0.3"}
FO_MATRIX = [
    _spec("fo1", {**_FO, "PF_STORM_DUR": "0.6"}, FOGRID),                        # the target
    _spec("fo2", {**_FO, "PF_SLOPE_Y": "0"}, FOGRID),                            # ungraded pipe (sd 0.3)
    _spec("fo3", {"PF_FREE_OUTLET": "1", "PF_FEATURE": "0", "PF_STORM_DUR": "0.6"}, FOGRID),
    _spec("fo4", {**_FO, "PF_FO_CLOSED": "1", "PF_STORM_DUR": "0.6"}, FOGRID),   # negative control
    _spec("fo5", {**_FO, "PF_FEAT_KS": "86.4", "PF_STORM_DUR": "0.6"}, FOGRID),  # regime rung
]

# ---- FO toe-drop follow-up (spike doc §7, Arik-commissioned): the outfall drop --------------
_FOT = {**_FO, "PF_TOE_DROP": "0.35"}
FO_TOE_MATRIX = [
    _spec("fo6", {**_FOT, "PF_STORM_DUR": "0.6"}, FOGRID),                       # free drainage, graded
    _spec("fo7", {**_FOT, "PF_SLOPE_Y": "0"}, FOGRID),                           # THE ungraded-pipe test
    _spec("fo8", {"PF_FREE_OUTLET": "1", "PF_TOE_DROP": "0.35", "PF_FEATURE": "0",
                  "PF_STORM_DUR": "0.6"}, FOGRID),                               # baseline + drop
    _spec("fo9", {**_FOT, "PF_TRENCH_SETBACK": "1", "PF_STORM_DUR": "0.6"}, FOGRID),  # unconnected
    # Codex-review corroboration: the SAME total drop spread over 2 rows (gentler 0.875 step) --
    # if CQ_toe matches fo6, the face metering + mechanism are robust to the step profile
    _spec("fo6b", {**_FOT, "PF_TOE_ROWS": "2", "PF_STORM_DUR": "0.6", "PF_SUBSTEPS": "20"}, FOGRID),
]

# ---- Free-drainage soil/storm battery (doc 2026-07-08): 2 soils x 3 storms + competition base -
# Construction = fo6 free-drainage outfall (toe drop 0.35); ss20 pre-armed on all (stall-prone
# loam + intense storms; answer-invariant). clay/ref (fo6) + clay/base (fo8) reused from FO-toe.
_SSF = {**_FOT, "PF_SUBSTEPS": "20"}                       # feature, free-drainage, ss20
_SSB = {"PF_FREE_OUTLET": "1", "PF_TOE_DROP": "0.35", "PF_FEATURE": "0", "PF_SUBSTEPS": "20"}
FO_SS_MATRIX = [
    _spec("ss_clay_burst", {**_SSF, "PF_RAIN_RATE": "2.0", "PF_STORM_DUR": "0.15"}, FOGRID),
    _spec("ss_clay_long", {**_SSF, "PF_STORM_DUR": "1.2"}, FOGRID),
    _spec("ss_loam_ref", {**_SSF, "PF_SCENARIOS": "loam", "PF_STORM_DUR": "0.6"}, FOGRID),
    _spec("ss_loam_burst", {**_SSF, "PF_SCENARIOS": "loam", "PF_RAIN_RATE": "2.0",
                            "PF_STORM_DUR": "0.15"}, FOGRID),
    _spec("ss_loam_long", {**_SSF, "PF_SCENARIOS": "loam", "PF_STORM_DUR": "1.2"}, FOGRID),
    _spec("ss_loam_base", {**_SSB, "PF_SCENARIOS": "loam", "PF_STORM_DUR": "0.6"}, FOGRID),
    # loam_long stalls at ss20 -> the SMG rung is the BANKED cell (the ss20 spec above is the
    # stall-of-record; this reproduces the evaluated npz). Codex review finding 5: reproducibility.
    _spec("ss_loam_long_smg", {**_SSF, "PF_SCENARIOS": "loam", "PF_STORM_DUR": "1.2",
                               "PF_PRECOND": "SMG"}, FOGRID),
    # solver answer-invariance anchors (Codex Q5/Q7): clay_long ss20-vs-SMG twin (0.030%) and
    # clay_ref ss5-vs-ss20 (0.13%) -- documented in the record; specs kept for reproducibility
    _spec("ss_clay_long_smg", {**_SSF, "PF_STORM_DUR": "1.2", "PF_PRECOND": "SMG"}, FOGRID),
    # sand extension (Arik 2026-07-08): the registered NULL (sand infiltrates everything; no
    # surface supply reaches the trench -> no conveyance). 3 storms + baseline.
    _spec("ss_sand_ref", {**_SSF, "PF_SCENARIOS": "sand", "PF_STORM_DUR": "0.6"}, FOGRID),
    _spec("ss_sand_burst", {**_SSF, "PF_SCENARIOS": "sand", "PF_RAIN_RATE": "2.0",
                            "PF_STORM_DUR": "0.15"}, FOGRID),
    _spec("ss_sand_long", {**_SSF, "PF_SCENARIOS": "sand", "PF_STORM_DUR": "1.2"}, FOGRID),
    _spec("ss_sand_base", {**_SSB, "PF_SCENARIOS": "sand", "PF_STORM_DUR": "0.6"}, FOGRID),
]

# ---- Coupled capture-and-recharge phase (doc 2026-07-08): channel -> vertical drywell -> -------
# recharge into dry/wet soil. Deep column (H 3m, NZ 48), closed subsurface, ss20 pre-armed (stiff).
RCGRID = (48, 20, 48)
_RC = {"PF_TRENCH_W": "0.30", "PF_TRENCH_DEPTH": "0.3", "PF_WELL_W": "0.25", "PF_NOGW": "1",
       "PF_DOMAIN_H": "3.0", "PF_SUBSTEPS": "20"}                       # coupled channel+drywell
_RCC = {"PF_TRENCH_W": "0.30", "PF_TRENCH_DEPTH": "0.3", "PF_FREE_OUTLET": "1", "PF_TOE_DROP": "0.35",
        "PF_DOMAIN_H": "3.0", "PF_SUBSTEPS": "20"}                      # free-outlet channel control
_DRY, _WET = "-150", "-3.3"
RC_MATRIX = [
    _spec("rc_clay_dry_ref", {**_RC, "PF_IC_PSI": _DRY, "PF_STORM_DUR": "0.6"}, RCGRID),
    _spec("rc_clay_dry_long", {**_RC, "PF_IC_PSI": _DRY, "PF_STORM_DUR": "1.2"}, RCGRID),
    _spec("rc_clay_wet_ref", {**_RC, "PF_IC_PSI": _WET, "PF_STORM_DUR": "0.6"}, RCGRID),
    _spec("rc_clay_wet_long", {**_RC, "PF_IC_PSI": _WET, "PF_STORM_DUR": "1.2"}, RCGRID),
    _spec("rc_loam_dry_ref", {**_RC, "PF_SCENARIOS": "loam", "PF_IC_PSI": _DRY, "PF_STORM_DUR": "0.6"}, RCGRID),
    _spec("rc_loam_dry_long", {**_RC, "PF_SCENARIOS": "loam", "PF_IC_PSI": _DRY, "PF_STORM_DUR": "1.2"}, RCGRID),
    _spec("rc_loam_wet_ref", {**_RC, "PF_SCENARIOS": "loam", "PF_IC_PSI": _WET, "PF_STORM_DUR": "0.6"}, RCGRID),
    _spec("rc_loam_wet_long", {**_RC, "PF_SCENARIOS": "loam", "PF_IC_PSI": _WET, "PF_STORM_DUR": "1.2"}, RCGRID),
    _spec("rc_clay_dry_ctl", {**_RCC, "PF_IC_PSI": _DRY, "PF_STORM_DUR": "0.6"}, RCGRID),
    _spec("rc_clay_wet_ctl", {**_RCC, "PF_IC_PSI": _WET, "PF_STORM_DUR": "0.6"}, RCGRID),
    _spec("rc_loam_dry_ctl", {**_RCC, "PF_SCENARIOS": "loam", "PF_IC_PSI": _DRY, "PF_STORM_DUR": "0.6"}, RCGRID),
    _spec("rc_loam_wet_ctl", {**_RCC, "PF_SCENARIOS": "loam", "PF_IC_PSI": _WET, "PF_STORM_DUR": "0.6"}, RCGRID),
]

# D2 reruns (re-registration doc §7): the loam legs that dt-collapsed at SUBSTEPS 5. Same tags
# (SUBSTEPS is a solver knob, untagged); the stalled npzs are set aside as STALLED_ss5_* first.
BPRIME_SS20 = [
    _spec("bp0_loam_base_ss20", {**_PBB, "PF_SCENARIOS": "loam", "PF_STORM_DUR": "0.6",
                                 "PF_SUBSTEPS": "20"}, PADGRID),
    _spec("bp0_loam_amp8.64_ss20", {**_PBF3, "PF_SCENARIOS": "loam", "PF_FEAT_KS": "8.64",
                                    "PF_STORM_DUR": "0.6", "PF_SUBSTEPS": "20"}, PADGRID),
    # amp8.64 STILL stalls at ss20 -> the SMG rung (tagged _pcSMG; ss20 retained; E2 precedent)
    _spec("bp0_loam_amp8.64_smg", {**_PBF3, "PF_SCENARIOS": "loam", "PF_FEAT_KS": "8.64",
                                   "PF_STORM_DUR": "0.6", "PF_SUBSTEPS": "20",
                                   "PF_PRECOND": "SMG"}, PADGRID),
    # SMG stalls too (residual plateau 5e-5 = envelope hole) -> registered amendment: the loam
    # mild rung moves to 86.4 (doc §7 D2); license scope becomes Ks >= 86.4 if it holds
    _spec("bp0_loam_amp86.4", {**_PBF3, "PF_SCENARIOS": "loam", "PF_FEAT_KS": "86.4",
                               "PF_STORM_DUR": "0.6", "PF_SUBSTEPS": "20"}, PADGRID),
]

# D4 baseline reruns (doc §7): separate list so it can launch while --bprime-ss20 is in flight
BPRIME_RERUN2 = [
    _spec("bp1_wt_base_ss20", {**_PBB, "PF_STORM_DUR": "1.2", "PF_SUBSTEPS": "20"}, PADGRID),
    # (bp1_2s_base_smg REMOVED from the list: it FAILED (storm-2 lost) and its npz is set aside
    # as STALLED_smg_* -- keeping the spec here makes the exists-check re-run it forever)
    # SMG loses storm 2 with a DESCENDING residual at the iteration cap -> the
    # documented v1 tol-1e-5 class (doc §7 D4); PFMG + ss20 + relaxed tol, tagged _tol1e-5
    _spec("bp1_2s_base_tol", {**_PBB, "PF_TWO_STORM": "1", "PF_SUBSTEPS": "20",
                              "PF_TOL": "1e-5"}, PADGRID),
]


def tag_for(env, grid):
    """Replicate the deck's output tag exactly (soil=clay default)."""
    nx, ny, nz = grid
    gridsuf = f"_g{nx}x{ny}x{nz}"
    tol = env.get("PF_TOL", "1e-6")
    tolsuf = "" if tol == "1e-6" else f"_tol{tol}"
    zg = float(env.get("PF_ZGROWTH", "1.0"))
    zsuf = "" if zg == 1.0 else f"_zg{zg:g}"
    ss = int(env.get("PF_SUBSTEPS", "5"))
    # PF_SUBSTEPS is untagged in the banked reference set; G0 tags it (opt-in PF_TAG_SUBSTEPS=1, n != 5) so
    # ss5 and ss20 realizations are distinct files (Codex review G0-S2-03, 2026-09-25)
    sssuf = f"_ss{ss}" if (env.get("PF_TAG_SUBSTEPS", "") == "1" and ss != 5) else ""
    if env.get("PF_DZ_PROFILE", "").strip():
        zsuf = f"_dz{env.get('PF_DZ_LABEL', '').strip()}"   # G0 explicit vertical package (label, not the list)
    pc = env.get("PF_PRECOND", "PFMG")
    pcsuf = "" if pc == "PFMG" else f"_pc{pc}"    # E2: non-default preconditioner tagged
    rpc = env.get("PF_REC_PRECOND", "").strip()
    if rpc and rpc != pc:
        pcsuf += f"_rec{rpc}"                     # recession-phase preconditioner (two-lever realization)
    rss = int(env.get("PF_REC_SUBSTEPS", "0") or 0)
    if rss and rss != int(env.get("PF_SUBSTEPS", "5")):
        pcsuf += f"_recss{rss}"                   # recession-only substeps (G0 §7.15)
    rtol = env.get("PF_REC_TOL", "").strip()
    if rtol and rtol != tol:
        pcsuf += f"_rectol{rtol}"                 # recession-only tolerance (G0 §7.15)
    mf = int(env.get("PF_MAXFAIL", "3"))
    if mf != 3:
        pcsuf += f"_mf{mf}"                       # convergence-failure budget per step (G0 §7.16)
    rmf = int(env.get("PF_REC_MAXFAIL", "0") or 0)
    if rmf and rmf != mf:
        pcsuf += f"_recmf{rmf}"                   # recession-only budget (G0 §7.16)
    eta = env.get("PF_ETA", "EtaConstant")
    etasuf = "" if eta == "EtaConstant" else f"_eta{eta}"  # E2: non-default KINSOL forcing tagged
    # A0 conveyance construction (spike doc §2): pad geometry + storm-duration forcing, all tagged
    padsuf = ""
    if env.get("PF_OUTLET_PAD", "") == "1":
        pl = float(env.get("PF_PAD_LEN", "0.6"))
        bs = float(env.get("PF_BERM_SY", "0.05"))
        ps = float(env.get("PF_PAD_SY", "0.02"))
        padsuf = ("_pad" + ("" if pl == 0.6 else f"_pl{pl:g}") + ("" if bs == 0.05 else f"_bs{bs:g}")
                  + ("" if ps == 0.02 else f"_ps{ps:g}")
                  + ("" if env.get("PF_GAP_SIDE", "left") == "left" else "_gapr"))
    # FO spike construction (2026-07-07 doc §1): free toe outlet (_fo) or its closed-face twin (_foc)
    fosuf = ""
    if env.get("PF_FREE_OUTLET", "") == "1":
        fosuf = "_foc" if env.get("PF_FO_CLOSED", "") == "1" else "_fo"
    sy = float(env.get("PF_SLOPE_Y", "0.02"))
    sysuf = "" if sy == 0.02 else f"_sy{sy:g}"   # down-valley grade (fo2's ungraded leg)
    toe = float(env.get("PF_TOE_DROP", "0"))
    trows = int(env.get("PF_TOE_ROWS", "1"))
    toesuf = "" if toe == 0 else f"_toe{toe:g}" + ("" if trows == 1 else f"_tr{trows}")  # FO §7
    # coupled recharge phase (doc 2026-07-08): drywell, uniform-psi IC, deep column
    wellsuf = "" if float(env.get("PF_WELL_W", "0")) == 0 else f"_well{float(env['PF_WELL_W']):g}"
    icsuf = (f"_ic{float(env['PF_IC_PSI']):g}" if "PF_IC_PSI" in env
             else (f"_ic{env['PF_IC_LABEL'].strip()}" if env.get("PF_IC_LABEL", "").strip() else ""))   # W4b-1c: a PFB IC by label
    hsuf = "" if float(env.get("PF_DOMAIN_H", "1.0")) == 1.0 else f"_h{float(env['PF_DOMAIN_H']):g}"
    if env.get("PF_TWO_STORM", "") == "1":       # B1 (v): the registered two-storm sequence
        sdsuf = "_2storm"
    else:
        sd = float(env.get("PF_STORM_DUR", "0.30"))
        sdsuf = "" if sd == 0.30 else f"_sd{sd:g}"
    rr = float(env.get("PF_RAIN_RATE", "0.5"))
    rrsuf = "" if rr == 0.5 else f"_rr{rr:g}"    # B0: non-default rain rate tagged
    rdsuf = "" if not env.get("PF_REC_DUR", "").strip() else f"_rd{float(env['PF_REC_DUR']):g}"   # W4b-1b: recession length
    soil = env.get("PF_SCENARIOS", "clay").strip() or "clay"   # B0: loam cases
    feature_on = env.get("PF_FEATURE", "1") != "0"
    nogw = env.get("PF_NOGW", "") == "1"
    if feature_on:
        w = float(env.get("PF_TRENCH_W", "0.30"))
        sb = int(env.get("PF_TRENCH_SETBACK", "0"))
        sbs = f"_sb{sb}" if sb else ""
        ks = float(env.get("PF_FEAT_KS", "864"))
        kssuf = "" if ks == 864.0 else f"_ks{ks:g}"  # E1: non-default fill Ks tagged (collision guard)
        td = float(env.get("PF_TRENCH_DEPTH", "1.0"))
        tdsuf = "" if td == 1.0 else f"_td{td:g}"    # FO spike: shallow trench tagged
        return (f"{soil}_feat_w{w:g}{sbs}{kssuf}{tdsuf}{wellsuf}{'_nogw' if nogw else ''}{padsuf}{fosuf}"
                f"{sysuf}{toesuf}{icsuf}{sdsuf}{rrsuf}{rdsuf}{tolsuf}{zsuf}{sssuf}{pcsuf}{etasuf}{hsuf}{gridsuf}")
    return (f"{soil}_base{'_nogw' if nogw else ''}{padsuf}{fosuf}{sysuf}{toesuf}{icsuf}{sdsuf}{rrsuf}{rdsuf}"
            f"{tolsuf}{zsuf}{sssuf}{pcsuf}{etasuf}{hsuf}{gridsuf}")


def npz_path(env, grid):
    return os.path.join(SUMDIR, f"trench_{tag_for(env, grid)}.npz")


def run_one(spec):
    tag = tag_for(spec["env"], spec["grid"])
    npz = npz_path(spec["env"], spec["grid"])
    if os.path.exists(npz):
        print(f"[skip] {spec['label']:22s} ({tag}) -- npz exists", flush=True)
        return
    nx, ny, nz = spec["grid"]
    env = {**spec["env"], "PF_NX": str(nx), "PF_NY": str(ny), "PF_NZ": str(nz)}
    env_args = []
    for k, v in env.items():
        env_args += ["-e", f"{k}={v}"]
    cmd = ["docker", "run", "--rm"] + env_args + ["-v", f"{RUN_DIR}:/data", IMAGE, DECK, "1", "1", "1"]
    log = os.path.join(RUN_DIR, f"sweep_{spec['label']}.log")
    print(f"[run ] {spec['label']:22s} ({tag}) grid={nx}x{ny}x{nz} -> {os.path.basename(log)}", flush=True)
    with open(log, "w") as lf:
        subprocess.run(cmd, stdout=lf, stderr=subprocess.STDOUT, check=False)
    ok = os.path.exists(npz)
    print(f"[{'done' if ok else 'FAIL'}] {spec['label']:22s} -- {'npz written' if ok else 'NO NPZ (see log)'}",
          flush=True)


def do_run(matrix=None, label="sweep"):
    # copy the current deck (+ its pure geometry module) into the run dir (reproducibility: the
    # container runs the mounted copies; the deck imports pad_geometry)
    matrix = MATRIX if matrix is None else matrix
    here = os.path.dirname(os.path.abspath(__file__))
    os.makedirs(RUN_DIR, exist_ok=True)
    for f in (DECK, "pad_geometry.py"):
        shutil.copy(os.path.join(here, f), os.path.join(RUN_DIR, f))
    print(f"=== {label} --run : {len(matrix)} specs (skipping completed); deck refreshed ===", flush=True)
    for spec in matrix:
        run_one(spec)
    print(f"=== {label} --run DONE ===", flush=True)


def _summ(env, grid):
    p = npz_path(env, grid)
    return fa.analyze_run(fa.load(p)) if os.path.exists(p) else None


def do_analyze():
    # collect summaries by label
    S = {spec["label"]: _summ(spec["env"], spec["grid"]) for spec in MATRIX}
    have = {k: v for k, v in S.items() if v is not None}
    print(f"=== sweep --analyze : {len(have)}/{len(MATRIX)} runs available ===")
    print("labels:", ", ".join(sorted(have)))
    stalled = sorted(k for k, v in have.items() if v.get("stalled"))
    if stalled:
        print(f"⚠ STALLED (storm truncated -> partial-storm, INVALID partition): {', '.join(stalled)}")

    # ---- CLOSED-BASE width sweep (the v1 HEADLINE) ----
    print("\n## CLOSED-BASE (NOGW) width sweep -- the headline (infiltration trench)")
    print("   metric: runoff = overland-only total_out; Δ vs base_nogw; +soil = retained infiltration")
    base = S.get("base_nogw")
    rows = []
    hdr = f"{'width [m]':>9s} {'runoff frac':>11s} {'Δrunoff [pp]':>12s} {'Δoverland(edge)[pp]':>19s} {'Δretained[m^3]':>14s} {'Gedge[pp]':>10s}"
    print(hdr)
    print("-" * len(hdr))
    if base:
        ge_b = fa.gate_edgeflux(base, tol_pp=1.0)[1]
        print(f"{'0 (base)':>9s} {base['frac']:11.4f} {'--':>12s} {'--':>19s} {'--':>14s} {ge_b:10.2f}")
        for w, lab in (("0.15", "feat_w0.15_nogw"), ("0.30", "feat_w0.3_nogw"), ("0.60", "feat_w0.6_nogw")):
            f = S.get(lab)
            if not f:
                print(f"{w:>9s} {'(pending)':>11s}")
                continue
            d = fa.feature_delta(base, f)
            drun_pp = (f["frac"] - base["frac"]) * 100.0
            ge = fa.gate_edgeflux(f, tol_pp=1.0)[1]
            print(f"{w:>9s} {f['frac']:11.4f} {drun_pp:+12.2f} {d['d_overland_frac_pp']:+19.2f} "
                  f"{d['d_soil_storage']:+14.4f} {ge:10.2f}")
            rows.append((w, f["frac"], drun_pp, d["d_overland_frac_pp"], d["d_soil_storage"], ge))

    # ---- near-surface VERTICAL convergence (Arik's direction): uniform vs zg1.15 ----
    print("\n## NEAR-SURFACE VERTICAL CONVERGENCE (closed-base): uniform (top 62.5mm) vs zg1.15 (top 18mm)")
    bu, bz = S.get("base_nogw"), S.get("base_nogw_zg1.15")
    fu, fz = S.get("feat_w0.3_nogw"), S.get("feat_w0.3_nogw_zg1.15")
    if bu and bz and fu and fz:
        b_ins = abs(bu["frac"] - bz["frac"]) * 100.0
        print(f"   baseline frac: uniform={bu['frac']:.4f}  zg1.15={bz['frac']:.4f}  (|Δ|={b_ins:.2f} pp)"
              f"{'  [zg STALLED]' if bz.get('stalled') else '  -> near-surface-INSENSITIVE' if b_ins < 1 else ''}")
        if fz.get("stalled") or bz.get("stalled"):
            print("   feature zg1.15 STALLED (stiffness WALL @ SUBSTEPS 20 & 40) -> near-surface convergence of the "
                  "FEATURE effect NOT established (the viable direction is horizontal, above)")
        else:
            du, dz = (fu["frac"] - bu["frac"]) * 100.0, (fz["frac"] - bz["frac"]) * 100.0
            print(f"   Δrunoff: uniform={du:+.2f} pp  zg1.15={dz:+.2f} pp  |Δ|={abs(du - dz):.2f} pp  -> "
                  f"{'CONVERGED (<1pp)' if abs(du - dz) < 1.0 else 'NOT converged'}")
    else:
        print("   (near-surface rungs pending)")

    # ---- HORIZONTAL (feature-resolution) convergence ladder ----
    print("\n## HORIZONTAL LADDER (w=0.30 nogw): feature Δrunoff vs NX (near-surface walls -> horizontal is viable)")
    ladder = [(48, "base_nogw", "feat_w0.3_nogw"), (72, "base_nogw_fine", "feat_w0.3_nogw_fine"),
              (96, "base_nogw_96", "feat_w0.3_nogw_96"), (128, "base_nogw_128", "feat_w0.3_nogw_128")]
    prev = None
    for nx, bl, fl in ladder:
        b, f = S.get(bl), S.get(fl)
        across = 0.30 / (3.0 / nx)
        if not (b and f):
            print(f"   NX={nx:3d} ({across:4.1f} across): (pending)")
            continue
        if b.get("stalled") or f.get("stalled"):
            print(f"   NX={nx:3d} ({across:4.1f} across): STALLED (invalid)")
            continue
        d = (f["frac"] - b["frac"]) * 100.0
        step = f"   |Δ vs prev| = {abs(d - prev):.2f} pp" if prev is not None else ""
        print(f"   NX={nx:3d} ({across:4.1f} across): Δrunoff = {d:+.2f} pp{step}")
        prev = d

    # ---- tol-insensitivity spot-check (w=0.30 nogw: 1e-6 headline vs 1e-5) ----
    print("\n## TOL-INSENSITIVITY (w=0.30 nogw): 1e-6 vs 1e-5 (must agree -> the mixed-tol sweep is valid)")
    f6, f5 = S.get("feat_w0.3_nogw"), S.get("feat_w0.3_nogw_tol1e5")
    if f6 and f5:
        if f5.get("stalled"):
            print("   1e-5 check STALLED (INVALID) -- completion is tol-sensitive (part of the fragility finding)")
        else:
            dpp = abs(f6["frac"] - f5["frac"]) * 100.0
            print(f"   frac: 1e-6={f6['frac']:.4f}  1e-5={f5['frac']:.4f}  |Δ|={dpp:.3f} pp  -> "
                  f"{'INSENSITIVE (<0.5pp)' if dpp < 0.5 else 'SENSITIVE (!)'}")
    else:
        print("   (tol-check run pending)")

    # ---- artifact bound: drain-open FULL, trench touching vs 2-cell setback ----
    print("\n## BC-ARTIFACT BOUND (drain-open FULL, w=0.30): touching vs 2-cell setback")
    bfl, ftouch, fsb = S.get("base_full"), S.get("feat_w0.3_full"), S.get("feat_w0.3_full_sb2")
    if bfl and ftouch:
        dt = (ftouch["frac"] - bfl["frac"]) * 100.0
        print(f"   touching : Δlumped_frac = {dt:+.2f} pp  (feat frac {ftouch['frac']:.4f})")
    if bfl and fsb:
        ds = (fsb["frac"] - bfl["frac"]) * 100.0
        print(f"   setback=2: Δlumped_frac = {ds:+.2f} pp  (feat frac {fsb['frac']:.4f})")
        if ftouch:
            print(f"   |touching - setback| = {abs(dt - ds):.2f} pp  -> "
                  f"{'BC-insensitive (<1pp)' if abs(dt - ds) < 1.0 else 'BC-SENSITIVE (artifact confirmed)'}")
    else:
        print("   (setback run pending)")

    # ---- write CSV ----
    if rows:
        csv = os.path.join(RUN_DIR, "sweep_results_closedbase.csv")
        with open(csv, "w") as f:
            f.write("width_m,runoff_frac,d_runoff_pp,d_overland_frac_pp,d_retained_m3,gate_edgeflux_pp\n")
            for r in rows:
                f.write(",".join(f"{x}" for x in r) + "\n")
        print(f"\n-> wrote {csv}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", action="store_true")
    ap.add_argument("--analyze", action="store_true")
    ap.add_argument("--a2", action="store_true", help="run the A2 conveyance battery instead of the v1 matrix")
    ap.add_argument("--a3", action="store_true", help="run the A3 artifact-exclusion addendum")
    ap.add_argument("--b0", action="store_true", help="run the B0 storage-dominance classifier battery")
    ap.add_argument("--bprime", action="store_true", help="run the B0'/B1' pad batteries (15 runs)")
    ap.add_argument("--bprime-ss20", action="store_true", help="rerun the D2-stalled loam legs at SUBSTEPS 20")
    ap.add_argument("--bprime-rerun2", action="store_true", help="D4 baseline reruns (wt_base ss20; 2s_base SMG)")
    ap.add_argument("--fo", action="store_true", help="run the FO spike (shallow trench + free toe outlet, 5 runs)")
    ap.add_argument("--fo-toe", action="store_true", help="run the FO toe-drop follow-up (outfall drop, 4 runs)")
    ap.add_argument("--fo-ss", action="store_true", help="run the free-drainage soil/storm battery (6 runs)")
    ap.add_argument("--rc", action="store_true", help="run the coupled capture-and-recharge phase (12 runs)")
    a = ap.parse_args()
    if a.bprime:
        do_run(BPRIME_MATRIX, label="B'")
        return
    if a.bprime_ss20:
        do_run(BPRIME_SS20, label="B'-ss20")
        return
    if a.bprime_rerun2:
        do_run(BPRIME_RERUN2, label="B'-rerun2")
        return
    if a.fo:
        do_run(FO_MATRIX, label="FO")
        return
    if a.fo_toe:
        do_run(FO_TOE_MATRIX, label="FO-toe")
        return
    if a.fo_ss:
        do_run(FO_SS_MATRIX, label="FO-SS")
        return
    if a.rc:
        do_run(RC_MATRIX, label="RC")
        return
    if a.a2:
        do_run(A2_MATRIX, label="A2")
        return
    if a.a3:
        do_run(A3_MATRIX, label="A3")
        return
    if a.b0:
        do_run(B0_MATRIX, label="B0")
        return
    if not (a.run or a.analyze):
        a.run = a.analyze = True
    if a.run:
        do_run()
    if a.analyze:
        do_analyze()


if __name__ == "__main__":
    main()
