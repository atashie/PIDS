#!/usr/bin/env python3
"""ParFlow PIDS feature workflow (v1) -- a PARAMETERIZED conveyance TRENCH on a convergent tilted-V.

This promotes the single-feature *probe* (``feature_probe_tiltedv.py``, W0b) into a parameterized
feature deck for the ParFlow-PRIMARY endeavor (2026-07-01 pivot). PIDS features = resolved high-K
zones in ParFlow. The feature here is a **continuous conveyance trench** running the full down-valley
length ALONG the convergence line of a tilted-V catchment -- a "properly-sized" feature (not the
0.15 m point tunnel that was too small to signal in W0b's attempt-1 head-to-head).

Design + review record: ``docs/plans/2026-07-01-parflow-feature-trench-workflow-design.md`` (rev. 2,
post-Codex). This deck's ONLY job is to RUN + SAVE raw fields; ALL partition / edge-flux / delta /
gate analysis is done host-side in ``feature_analysis.py`` (tested), NOT here -- so the load-bearing
math is unit-tested and the deck stays a thin, validated ParFlow configuration.

Reused VERBATIM from ``feature_probe_tiltedv.py`` (do not re-derive): the CONVERGENT tilted-V
topography (both cross-slope planes route to the central channel line x=XC, then down-valley to the
y=W outlet), the storm+recession two-phase driver, the van-Genuchten soil setup, and -- critically --
the SOLVER BLOCK: the ANALYTIC Jacobian (``UseJacobian=True``) + ``ResidualTol=1e-6``. W0b finding:
the clay+coarse-sand (~5838x) contrast STALLS with the finite-difference Jacobian AND with the strict
1e-8 tol; both settings are required (numerical settings, not tuned physical/exchange parameters).

WHAT CHANGED vs. the probe:
  * TRENCH geometry (env knobs): PF_TRENCH_W [m] width straddling the channel; PF_TRENCH_DEPTH [m]
    depth from the surface (default = full column H); PF_TRENCH_SETBACK [cells] pulls the DOWN-VALLEY
    end back from the y=W outlet face (the Codex BC-artifact control -- a full-depth high-K trench
    touching the DirEquil constant-head face is a near-infinite-conductance outlet; setback tests
    whether the delta is a BC artifact). PF_FEAT_KS the fill conductivity (default 864 coarse sand).
  * BASELINE toggle PF_FEATURE=0 -> the feature zone is omitted ENTIRELY (identical uniform mesh,
    zone-K == matrix) -> the cleanest feature-vs-baseline delta. PF_FEATURE=1 (default) -> trench on.
  * npz metadata extended: trench_w, trench_depth, feat_ks, setback_cells, feature_on.
  * PROBE knobs (2026-07-02, E1/E2): PF_PRECOND (PFMG default | SMG | MGSemi) and PF_ETA (EtaConstant
    default | Walker1 | Walker2); non-default values are TAGGED, as is non-default PF_FEAT_KS (_ks<v>).
  * POROSITY CORRECTION (2026-07-02): theta is saved with PER-CELL porosity (fill theta_s inside the
    trench box; theta_percell=True + feat_porosity metadata). v1 npzs used the matrix theta_s
    everywhere -> feature_analysis.corrected_theta rescales those legacy npzs on load.

Metric variants (as in the probe): PF_NOGW=1 closes the y=W subsurface drain -> overland-only outflow
(the analysis validates a direct Manning edge-flux against this). PF_SCENARIOS selects the matrix soil.

Run (inside the ParFlow Docker container, from a copy of this file in the mounted dir):
    # feature, width 0.30 m, full run (lateral-GW drain open):
    docker run --rm -e PF_TRENCH_W=0.30 -v /root/parflow-runs/trench:/data \
        parflow/parflow:latest feature_trench_tiltedv.py 1 1 1
    # baseline (no trench zone):     -e PF_FEATURE=0
    # no-GW (overland-only) control:  -e PF_NOGW=1
    # BC-artifact setback control:    -e PF_TRENCH_SETBACK=2

See ``feature_probe_tiltedv.py`` and ``tilted_v_catchment.py`` for the full source formulations.
"""
import glob
import os

import numpy as np
from parflow import Run
from parflow.tools.fs import mkdir, get_absolute_path

import pad_geometry

try:
    from parflow.tools.io import read_pfb
except ImportError:
    from parflow import read_pfb

# --- domain: MODEST convergent-V box; grid COARSE (= feature_probe_tiltedv.py) ----------------
# H (column depth) is a knob for the coupled-recharge phase (default 1.0 = all validated runs;
# 3.0 for recharge so the drywell has depth + the dry profile is not box-limited -- Arik caveat)
L = float(os.environ.get("PF_L", "3.0"))      # cross-slope extent [m] (reach experiment: 20)
W = float(os.environ.get("PF_W", "4.0"))      # down-valley extent [m] (reach experiment: 30)
H = float(os.environ.get("PF_DOMAIN_H", "1.0"))
NX = int(os.environ.get("PF_NX", "48"))       # cross-slope (channel) direction; even -> channel on a face
NY = int(os.environ.get("PF_NY", "20"))       # down-valley (outlet) direction
NZ = int(os.environ.get("PF_NZ", "16"))

# --- A0 conveyance construction (PF_OUTLET_PAD=1; spike doc 2026-07-02 §2) --------------------
# Terrain-following grid + a down-valley outlet pad: diversion strip routes the channel stream to a
# spillway gap; a kinematic berm blocks the main span; the trench runs THROUGH the berm and
# daylights on the pad (its pad reach IS the outlet buffer). Default OFF -> v1 flat-box byte-identical.
PAD_ON = os.environ.get("PF_OUTLET_PAD", "").strip() == "1"
PAD_LEN = float(os.environ.get("PF_PAD_LEN", "0.6"))
BERM_SY = float(os.environ.get("PF_BERM_SY", "0.05"))
PAD_SY = float(os.environ.get("PF_PAD_SY", "0.02"))         # iteration 2: downhill-bank daylight grade
GAP_SIDE = os.environ.get("PF_GAP_SIDE", "left").strip()
STORM_DUR = float(os.environ.get("PF_STORM_DUR", "0.30"))   # forcing knob (tagged when non-default)

# --- FO spike (docs/plans/2026-07-07-free-outlet-shallow-trench-spike.md): the v1 tilted-V +
# TFG + a SeepageFace FREE OUTLET on the downhill subsurface face (the trench's open toe).
# PF_FO_CLOSED=1 = the same construction with the face closed (the spike's negative control).
FREE_OUTLET = os.environ.get("PF_FREE_OUTLET", "").strip() == "1"
FO_CLOSED = os.environ.get("PF_FO_CLOSED", "").strip() == "1"
if FREE_OUTLET and PAD_ON:
    raise SystemExit("PF_FREE_OUTLET=1 is its own construction; do not combine with PF_OUTLET_PAD")
if FO_CLOSED and not FREE_OUTLET:
    raise SystemExit("PF_FO_CLOSED=1 modifies the FO construction; set PF_FREE_OUTLET=1 too")
if FREE_OUTLET and os.environ.get("PF_NOGW", "").strip() == "1":
    raise SystemExit("PF_FREE_OUTLET defines the y=W face itself; do not also set PF_NOGW")
# FO §7 (Arik-commissioned): the OUTFALL TOE DROP -- the last row's terrain is lowered by more
# than the trench depth, so the vessel daylights onto ground BELOW its whole cross-section (the
# geometric "pipe end over empty space"; the BC route is closed -- lateral SeepageFace is inert)
TOE_DROP = float(os.environ.get("PF_TOE_DROP", "0"))
TOE_ROWS = int(os.environ.get("PF_TOE_ROWS", "1"))   # spread the TOTAL drop over the last N rows
if TOE_DROP > 0 and not FREE_OUTLET:
    raise SystemExit("PF_TOE_DROP belongs to the FO construction; set PF_FREE_OUTLET=1 too")
if TOE_ROWS < 1:
    raise SystemExit("PF_TOE_ROWS must be >= 1")

# coupled-recharge phase (doc 2026-07-08): a VERTICAL DRYWELL at the channel toe -- a high-K prism
# (same fill as the channel) from the channel bottom DOWN to the base, receiving channel water and
# recharging the deep soil. Connected to the channel (both high-K, touching at z = H - trench_depth).
WELL_W = float(os.environ.get("PF_WELL_W", "0"))     # drywell footprint in x [m]; 0 = off
# uniform matric-potential IC (dry = wilting / wet = field capacity); no water table when set
IC_PSI = os.environ.get("PF_IC_PSI", "")
IC_PSI = float(IC_PSI) if IC_PSI.strip() != "" else None
# W4b-1c (prereg 2026-09-29 §2.4): the FIRST phase's pressure read from a PFB file (the controlled-head drain-downs
# T2a/T2b); tagged _ic<label>; PF_IC_PFB and PF_IC_LABEL go together, absent = the deck unchanged
IC_PFB = os.environ.get("PF_IC_PFB", "").strip()
IC_LABEL = os.environ.get("PF_IC_LABEL", "").strip()
if bool(IC_PFB) != bool(IC_LABEL):
    raise SystemExit("PF_IC_PFB and PF_IC_LABEL go together")
if IC_PFB and IC_PSI is not None:
    raise SystemExit("PF_IC_PFB and PF_IC_PSI are exclusive")
if IC_PFB and not os.path.isabs(IC_PFB):
    raise SystemExit("PF_IC_PFB must be an absolute path")
# pad-mode dy derives from the grid: w_total = 4.2 + pad_len (catchment 3.8 + diversion 0.2 +
# berm 0.2 + pad). Strips must tile exactly at this dy — pad_geometry raises loudly otherwise
# (e.g. NY=36 -> dy=0.133: rejected; the A3 refinement rung NY=48 -> dy=0.1: 2 rows per strip).
_dy_pad = ((4.2 + PAD_LEN) / NY) if PAD_ON else 0.2
GEO = pad_geometry.build(nx=NX, dy=_dy_pad, l=L, sx=0.05, sy=0.02, pad_on=PAD_ON,
                         pad_len=PAD_LEN, berm_sy=BERM_SY, pad_sy=PAD_SY, gap_side=GAP_SIDE)
if PAD_ON:
    if NY != GEO["ny_total"]:
        raise SystemExit(f"PF_OUTLET_PAD=1: PF_NY={NY} inconsistent with w_total={GEO['w_total']}")
    W = GEO["w_total"]
DX, DY, DZ = L / NX, W / NY, H / NZ
XC = L / 2.0                                  # central convergence (channel) line
SX = float(os.environ.get("PF_SLOPE_X", "0.05"))   # cross-slope toward the channel (reach: 0.10)
# down-valley grade toward y=W; FO-spike knob (PF_SLOPE_Y=0 = the ungraded-pipe test, tagged _sy0)
SY = float(os.environ.get("PF_SLOPE_Y", "0.02"))
Z_WT = float(os.environ.get("PF_Z_WT", "0.35"))    # antecedent hydrostatic WT elevation (m); reach: 3.0 (7 m below a 10 m surface)
H_EXT = float(os.environ.get("PF_H_EXT", "0.20"))  # down-valley head the gradient-outflow GHB drains toward (m); reach: ~Z_WT
N_SI = 0.05
N_PF = N_SI / 86400.0                          # SI Manning (s) -> ParFlow day-units (~5.79e-7)

# --- feature: a CONTINUOUS conveyance TRENCH straddling the convergence line -------------------
FEATURE_ON = os.environ.get("PF_FEATURE", "1").strip() != "0"   # PF_FEATURE=0 -> baseline (no zone)
TRENCH_W = float(os.environ.get("PF_TRENCH_W", "0.30"))        # trench width in x [m] (straddles XC)
TRENCH_DEPTH = float(os.environ.get("PF_TRENCH_DEPTH", str(H)))  # depth from surface [m] (default full column)
SETBACK = int(os.environ.get("PF_TRENCH_SETBACK", "0"))        # cells the down-valley end is pulled back from y=W
FEAT_KS = float(os.environ.get("PF_FEAT_KS", "864.0"))         # trench fill conductivity [m/day]
TOL = os.environ.get("PF_TOL", "1e-6").strip()                 # nonlinear ResidualTol (1e-6 default; tagged if not)
ZGROWTH = float(os.environ.get("PF_ZGROWTH", "1.0"))          # near-surface vertical refinement (1=uniform; >1 thins top)
DZ_PROFILE = os.environ.get("PF_DZ_PROFILE", "").strip()      # G0 (plan 2026-09-23): explicit layer thicknesses [m], TOP->BOTTOM, comma list (len NZ, sum H)
DZ_LABEL = os.environ.get("PF_DZ_LABEL", "").strip()          # short label for the profile (REQUIRED with PF_DZ_PROFILE; tagged _dz<label>)
if DZ_PROFILE and not DZ_LABEL:
    raise SystemExit("PF_DZ_PROFILE needs PF_DZ_LABEL (the run tag must name the package)")
PRECOND = os.environ.get("PF_PRECOND", "PFMG").strip()        # E2 probe: linear preconditioner (tagged if not PFMG)
ETA = os.environ.get("PF_ETA", "EtaConstant").strip()         # E2 probe: KINSOL forcing EtaConstant|Walker1|Walker2 (tagged)


def dz_scale_list():
    """Per-layer dz multipliers (ParFlow Cell k: 0=bottom .. NZ-1=top) for a geometric NEAR-SURFACE
    package at CONSTANT NZ (same DOF -> avoids the horizontal cell-count stall). ZGROWTH=1 -> uniform;
    ZGROWTH>1 -> thin top cell, each cell downward g x thicker; thicknesses sum to H (so Σ dzScale == NZ).
    This refines the partition's documented convergence knob (near-surface z; pids-overland-partition-bug)."""
    if DZ_PROFILE:
        thick_topdown = [float(v) for v in DZ_PROFILE.split(",")]
        if len(thick_topdown) != NZ:
            raise SystemExit(f"PF_DZ_PROFILE has {len(thick_topdown)} layers, NZ={NZ}")
        if abs(sum(thick_topdown) - H) > 1e-4 * H:
            raise SystemExit(f"PF_DZ_PROFILE sums to {sum(thick_topdown)} m, H={H} m")
        thick_topdown = [t * H / sum(thick_topdown) for t in thick_topdown]   # exact closure to H
        base = H / NZ
        return [thick_topdown[NZ - 1 - k] / base for k in range(NZ)]   # Cell k (0=bottom)
    if ZGROWTH == 1.0:
        return [1.0] * NZ
    g = ZGROWTH
    t_top = H * (g - 1.0) / (g ** NZ - 1.0)                     # top-cell thickness [m]
    thick_topdown = [t_top * g ** i for i in range(NZ)]        # i=0 top .. NZ-1 bottom
    base = H / NZ
    return [thick_topdown[NZ - 1 - k] / base for k in range(NZ)]  # Cell k (0=bottom)

FX0, FX1 = XC - TRENCH_W / 2.0, XC + TRENCH_W / 2.0            # x straddles the channel line XC
FY0, FY1 = 0.0, W - SETBACK * DY                              # continuous down-valley; SETBACK cells short of y=W
FZ0, FZ1 = max(H - TRENCH_DEPTH, 0.0), H                      # z from (H-depth) to the surface

# vertical drywell (coupled-recharge phase): high-K prism under the channel toe, base -> channel bottom
WELL_ON = WELL_W > 0 and FEATURE_ON
WX0, WX1 = XC - WELL_W / 2.0, XC + WELL_W / 2.0               # x straddles XC (under the channel)
WY0, WY1 = W - DY, W                                          # the toe row (channel's downhill end)
WZ0, WZ1 = 0.0, FZ0                                           # base up to the channel bottom (connects)

# --- soils (SI m/day) -- VERBATIM from feature_probe_tiltedv.py -------------------------------
CLAY = dict(theta_r=0.098, theta_s=0.459, alpha=1.50, n=1.25, Ks=0.148)
LOAM = dict(theta_r=0.078, theta_s=0.43, alpha=3.6, n=1.56, Ks=0.25)
SAND = dict(theta_r=0.045, theta_s=0.43, alpha=14.5, n=2.68, Ks=7.128)  # Carsel-Parrish sand
SOILS = {"clay": CLAY, "loam": LOAM, "sand": SAND}
# the trench fill = COARSE SAND shape (deck's SAND vG shape), Ks overridable via PF_FEAT_KS
FEATURE = dict(theta_r=0.045, theta_s=0.43, alpha=14.5, n=2.68, Ks=FEAT_KS)

# --- convergence-reach experiment (doc 2026-07-09-nested-convergence-reach): a high-K BASAL layer
# (approximates the enhanced-conductivity saprolite/bedrock boundary) + an injected upslope RUNON
# (the contributing area above the cut). Both OFF by default -> existing runs byte-identical. -------
BASAL_KS = float(os.environ.get("PF_BASAL_KS", "0"))          # 0 = off; >0 = basal-layer Ks [m/day] (~loam)
BASAL_ON = BASAL_KS > 0
BASAL_THICK = float(os.environ.get("PF_BASAL_THICK", "0.10"))  # basal high-K layer thickness at the base [m]
BASAL = dict(theta_r=LOAM["theta_r"], theta_s=LOAM["theta_s"], alpha=LOAM["alpha"], n=LOAM["n"], Ks=BASAL_KS)
BX0, BX1, BY0, BY1, BZ0, BZ1 = 0.0, L, 0.0, W, 0.0, BASAL_THICK   # full-footprint slab at the column base
# upslope runon: a PhaseSources water source in the top band of the upslope-most (y=0) rows, ON during
# the storm phase only. PF_RUNON = source magnitude [1/day] on those cells (the ACTUAL injected volume
# is measured host-side by the H1 ledger; the deck just applies the source).
RUNON = float(os.environ.get("PF_RUNON", "0"))
RUNON_ON = RUNON > 0
INLET_ROWS = int(os.environ.get("PF_INLET_ROWS", "1"))        # upslope rows (y=0 side) receiving runon
INLET_DEPTH = float(os.environ.get("PF_INLET_DEPTH", "1.0"))  # top-band depth the runon source enters [m]
IX0, IX1, IY0, IY1 = 0.0, L, 0.0, INLET_ROWS * DY
IZ0, IZ1 = max(H - INLET_DEPTH, 0.0), H

# v1 banked default VERBATIM (0.5 m/d x 0.30 d / t_end 0.50); non-default PF_STORM_DUR (the A0
# forcing knob) gets the REGISTERED 0.30 d recession (spike doc §2); PF_RAIN_RATE = the B0
# classifier's intensity knob (short-intense / long-gentle storms; tagged _rr when non-default);
# PF_TWO_STORM=1 = the registered B1 sequence (0.30 storm + 0.20 gap + 0.30 storm + 0.30 rec)
RAIN_RATE = float(os.environ.get("PF_RAIN_RATE", "0.5"))
TWO_STORM = os.environ.get("PF_TWO_STORM", "").strip() == "1"
if TWO_STORM and STORM_DUR != 0.30:
    raise SystemExit("PF_TWO_STORM=1 fixes the registered sequence; do not also set PF_STORM_DUR")
# W4b-1b (prereg 2026-09-29 §2.3): the recession length as a TAGGED knob (_rd<v>); absent = the registered 0.30 d,
# so every banked tag is byte-identical. The long-recession fo6 rerun uses PF_REC_DUR=1.5.
REC_DUR = os.environ.get("PF_REC_DUR", "").strip()
REC_DUR = float(REC_DUR) if REC_DUR else None
if REC_DUR is not None and TWO_STORM:
    raise SystemExit("PF_REC_DUR belongs to the single-storm sequence; do not combine with PF_TWO_STORM")
if REC_DUR is not None and REC_DUR <= 0:
    raise SystemExit("PF_REC_DUR must be positive")
STORM = dict(rate=RAIN_RATE, storm_dur=STORM_DUR,
             t_end=(1.10 if TWO_STORM else (STORM_DUR + REC_DUR if REC_DUR is not None
                                            else (0.50 if STORM_DUR == 0.30 else STORM_DUR + 0.30))))

FRAME_MULT = int(os.environ.get("PF_FRAME_MULT", "1") or 1)  # W4b-1g §7-1: frames per phase x k (tagged _fm<k>); the deck's
                                                              # MaxStep = dump and InitialStep = dump / SUBSTEPS, so k > 1 also refines time
if FRAME_MULT < 1:
    raise SystemExit("PF_FRAME_MULT must be a positive integer")
N_STORM_FRAMES = (40 if (PAD_ON or FREE_OUTLET) else 20) * FRAME_MULT   # metered modes storm-densified (A1 #8)
N_REC_FRAMES = (40 if (PAD_ON or FREE_OUTLET) else 20) * FRAME_MULT     # + rec-densified (iter-2 #4: books trapezoid)
SUBSTEPS = int(os.environ.get("PF_SUBSTEPS", "5"))    # internal Growth substeps/dump; raise -> smaller dt (thin-cell CFL)
TAG_SUBSTEPS = os.environ.get("PF_TAG_SUBSTEPS", "").strip() == "1"   # tag the storm substeps (_ss<n>, n != 5): G0 realizations at
                                                                   # ss5 and ss20 are distinct files (Codex review G0-S2-03); the
                                                                   # banked reference set keeps its untagged names (opt-in)
REC_PRECOND = os.environ.get("PF_REC_PRECOND", "").strip()   # G0 (review G0-3): preconditioner for the RECESSION phase only
REC_SUBSTEPS = int(os.environ.get("PF_REC_SUBSTEPS", "0") or 0)   # recession-only substeps (0 = SUBSTEPS); tagged _recss<n> (G0 §7.15)
REC_TOL = os.environ.get("PF_REC_TOL", "").strip()                 # recession-only ResidualTol; tagged _rectol<v> (G0 §7.15)
MAXFAIL = int(os.environ.get("PF_MAXFAIL", "3"))                   # Solver.MaxConvergenceFailures: failed attempts per STEP before ParFlow
                                                                   # aborts (source: solver_richards.c, dt halved per failure); tagged _mf<n> (G0 §7.16)
REC_MAXFAIL = int(os.environ.get("PF_REC_MAXFAIL", "0") or 0)      # the same for the recession only; tagged _recmf<n> (G0 §7.16)
STORM_FROM = os.environ.get("PF_STORM_FROM", "").strip()           # reuse the COMPLETED storm of the same construction (recession-only
                                                                   # rerun; provenance saved as storm_source; G0 §7.15)
PF_P = int(os.environ.get("PF_P", "1"))                       # process topology (MPI ranks = P*Q); not a physics setting, untagged
PF_Q = int(os.environ.get("PF_Q", "1"))
import pf_logs                                        # the run's own progress proof (review G0-2 / W0-7)
import shutil
import hashlib


def configure_static(r, soil, feature, feature_on):
    """Grid, soil (+ optional embedded trench), phases, CONVERGENT V slopes/Manning, BCs, ANALYTIC-Jac solver."""
    r.FileVersion = 4
    r.Process.Topology.P = PF_P
    r.Process.Topology.Q = PF_Q
    r.Process.Topology.R = 1

    r.ComputationalGrid.Lower.X = 0.0
    r.ComputationalGrid.Lower.Y = 0.0
    r.ComputationalGrid.Lower.Z = 0.0
    r.ComputationalGrid.DX = DX
    r.ComputationalGrid.DY = DY
    r.ComputationalGrid.DZ = DZ
    r.ComputationalGrid.NX = NX
    r.ComputationalGrid.NY = NY
    r.ComputationalGrid.NZ = NZ

    # near-surface VERTICAL refinement (variable dz at constant NZ) -- Arik's chosen convergence direction
    if ZGROWTH != 1.0 or DZ_PROFILE:
        dzs = dz_scale_list()
        r.Solver.Nonlinear.VariableDz = True
        r.dzScale.GeomNames = "domain"
        r.dzScale.Type = "nzList"
        r.dzScale.nzListNumber = NZ
        for k, v in enumerate(dzs):
            r.Cell[str(k)].dzScale.Value = v      # Cell 0 = bottom .. NZ-1 = top (per parflow io.py)

    # geoms: full domain (matrix) + slope geoms [+ the trench Box]. v1: left/right half-planes (the
    # V cross-slopes). PAD mode: the pad_geometry strip boxes (catch_left/right, div_main, berm_main).
    feat_geom = ((" basal_input" if BASAL_ON else "") + (" feature_input" if feature_on else "")
                 + (" well_input" if WELL_ON else "") + (" inlet_input" if RUNON_ON else ""))
    if PAD_ON:
        _slope_boxes = {b[0]: b for b in GEO["slope_x_boxes"] + GEO["slope_y_boxes"]}
        r.GeomInput.Names = ("domain_input "
                             + " ".join(n + "_input" for n in _slope_boxes) + feat_geom)
    else:
        toe_geom = " toe_input" if TOE_DROP > 0 else ""
        r.GeomInput.Names = "domain_input left_input right_input" + toe_geom + feat_geom
    r.GeomInput.domain_input.InputType = "Box"
    r.GeomInput.domain_input.GeomName = "domain"
    r.Geom.domain.Lower.X = 0.0
    r.Geom.domain.Lower.Y = 0.0
    r.Geom.domain.Lower.Z = 0.0
    r.Geom.domain.Upper.X = L
    r.Geom.domain.Upper.Y = W
    r.Geom.domain.Upper.Z = H
    r.Geom.domain.Patches = "x_lower x_upper y_lower y_upper z_lower z_upper"

    if PAD_ON:
        # pad_geometry strip boxes (full depth; slopes assigned below, geometry here)
        for name, x0, x1, y0, y1, _v in _slope_boxes.values():
            r.GeomInput[name + "_input"].InputType = "Box"
            r.GeomInput[name + "_input"].GeomName = name
            r.Geom[name].Lower.X = x0
            r.Geom[name].Upper.X = x1
            r.Geom[name].Lower.Y = y0
            r.Geom[name].Upper.Y = y1
            r.Geom[name].Lower.Z = 0.0
            r.Geom[name].Upper.Z = H
    else:
        # left/right half-planes about the channel line XC (for the split cross-slope; tilted_v idiom)
        r.GeomInput.left_input.InputType = "Box"
        r.GeomInput.left_input.GeomName = "left"
        r.Geom.left.Lower.X = 0.0
        r.Geom.left.Upper.X = XC
        r.Geom.left.Lower.Y = 0.0
        r.Geom.left.Upper.Y = W
        r.Geom.left.Lower.Z = 0.0
        r.Geom.left.Upper.Z = H
        r.GeomInput.right_input.InputType = "Box"
        r.GeomInput.right_input.GeomName = "right"
        r.Geom.right.Lower.X = XC
        r.Geom.right.Upper.X = L
        r.Geom.right.Lower.Y = 0.0
        r.Geom.right.Upper.Y = W
        r.Geom.right.Lower.Z = 0.0
        r.Geom.right.Upper.Z = H
        if TOE_DROP > 0:
            # the outfall row (FO §7): full-width last row, slope override assigned below
            r.GeomInput.toe_input.InputType = "Box"
            r.GeomInput.toe_input.GeomName = "toe"
            r.Geom.toe.Lower.X = 0.0
            r.Geom.toe.Upper.X = L
            r.Geom.toe.Lower.Y = W - TOE_ROWS * DY    # last N rows carry the total drop
            r.Geom.toe.Upper.Y = W
            r.Geom.toe.Lower.Z = 0.0
            r.Geom.toe.Upper.Z = H

    if feature_on:
        r.GeomInput.feature_input.InputType = "Box"
        r.GeomInput.feature_input.GeomName = "feature"
        r.Geom.feature.Lower.X = FX0
        r.Geom.feature.Lower.Y = FY0
        r.Geom.feature.Lower.Z = FZ0
        r.Geom.feature.Upper.X = FX1
        r.Geom.feature.Upper.Y = FY1
        r.Geom.feature.Upper.Z = FZ1
    if WELL_ON:
        r.GeomInput.well_input.InputType = "Box"
        r.GeomInput.well_input.GeomName = "well"
        r.Geom.well.Lower.X = WX0
        r.Geom.well.Lower.Y = WY0
        r.Geom.well.Lower.Z = WZ0
        r.Geom.well.Upper.X = WX1
        r.Geom.well.Upper.Y = WY1
        r.Geom.well.Upper.Z = WZ1
    if BASAL_ON:                                   # high-K slab at the column base (saprolite/bedrock)
        r.GeomInput.basal_input.InputType = "Box"
        r.GeomInput.basal_input.GeomName = "basal"
        r.Geom.basal.Lower.X, r.Geom.basal.Upper.X = BX0, BX1
        r.Geom.basal.Lower.Y, r.Geom.basal.Upper.Y = BY0, BY1
        r.Geom.basal.Lower.Z, r.Geom.basal.Upper.Z = BZ0, BZ1
    if RUNON_ON:                                   # top-band inlet at the upslope (y=0) rows (PhaseSources)
        r.GeomInput.inlet_input.InputType = "Box"
        r.GeomInput.inlet_input.GeomName = "inlet"
        r.Geom.inlet.Lower.X, r.Geom.inlet.Upper.X = IX0, IX1
        r.Geom.inlet.Lower.Y, r.Geom.inlet.Upper.Y = IY0, IY1
        r.Geom.inlet.Lower.Z, r.Geom.inlet.Upper.Z = IZ0, IZ1

    # permeability: matrix on "domain" [overridden by "basal"/"feature"/"well" -- order: later wins]
    zone = ((" basal" if BASAL_ON else "") + (" feature" if feature_on else "")
            + (" well" if WELL_ON else ""))
    r.Geom.Perm.Names = "domain" + zone
    r.Geom.domain.Perm.Type = "Constant"
    r.Geom.domain.Perm.Value = soil["Ks"]      # rho=mu=g=1 -> K == Perm
    if feature_on:
        r.Geom.feature.Perm.Type = "Constant"
        r.Geom.feature.Perm.Value = feature["Ks"]
    if WELL_ON:
        r.Geom.well.Perm.Type = "Constant"
        r.Geom.well.Perm.Value = feature["Ks"]      # drywell = same fill as the channel
    if BASAL_ON:
        r.Geom.basal.Perm.Type = "Constant"
        r.Geom.basal.Perm.Value = BASAL["Ks"]
    r.Perm.TensorType = "TensorByGeom"
    r.Geom.Perm.TensorByGeom.Names = "domain"
    r.Geom.domain.Perm.TensorValX = 1.0
    r.Geom.domain.Perm.TensorValY = 1.0
    r.Geom.domain.Perm.TensorValZ = 1.0

    r.SpecificStorage.Type = "Constant"
    r.SpecificStorage.GeomNames = "domain"
    r.Geom.domain.SpecificStorage.Value = 1.0e-6

    r.Phase.Names = "water"
    r.Phase.water.Density.Type = "Constant"
    r.Phase.water.Density.Value = 1.0
    r.Phase.water.Viscosity.Type = "Constant"
    r.Phase.water.Viscosity.Value = 1.0
    r.Contaminants.Names = ""
    r.Geom.Retardation.GeomNames = ""
    r.Gravity = 1.0

    # porosity: matrix [+ feature]
    r.Geom.Porosity.GeomNames = "domain" + zone
    r.Geom.domain.Porosity.Type = "Constant"
    r.Geom.domain.Porosity.Value = soil["theta_s"]
    if feature_on:
        r.Geom.feature.Porosity.Type = "Constant"
        r.Geom.feature.Porosity.Value = feature["theta_s"]
    if WELL_ON:
        r.Geom.well.Porosity.Type = "Constant"
        r.Geom.well.Porosity.Value = feature["theta_s"]
    if BASAL_ON:
        r.Geom.basal.Porosity.Type = "Constant"
        r.Geom.basal.Porosity.Value = BASAL["theta_s"]
    r.Domain.GeomName = "domain"

    # relative permeability + saturation: matrix [+ feature] van-Genuchten
    r.Phase.RelPerm.Type = "VanGenuchten"
    r.Phase.RelPerm.GeomNames = "domain" + zone
    r.Geom.domain.RelPerm.Alpha = soil["alpha"]
    r.Geom.domain.RelPerm.N = soil["n"]
    if feature_on:
        r.Geom.feature.RelPerm.Alpha = feature["alpha"]
        r.Geom.feature.RelPerm.N = feature["n"]
    if WELL_ON:
        r.Geom.well.RelPerm.Alpha = feature["alpha"]
        r.Geom.well.RelPerm.N = feature["n"]
    if BASAL_ON:
        r.Geom.basal.RelPerm.Alpha = BASAL["alpha"]
        r.Geom.basal.RelPerm.N = BASAL["n"]
    r.Phase.Saturation.Type = "VanGenuchten"
    r.Phase.Saturation.GeomNames = "domain" + zone
    r.Geom.domain.Saturation.Alpha = soil["alpha"]
    r.Geom.domain.Saturation.N = soil["n"]
    r.Geom.domain.Saturation.SRes = soil["theta_r"] / soil["theta_s"]
    r.Geom.domain.Saturation.SSat = 1.0
    if feature_on:
        r.Geom.feature.Saturation.Alpha = feature["alpha"]
        r.Geom.feature.Saturation.N = feature["n"]
        r.Geom.feature.Saturation.SRes = feature["theta_r"] / feature["theta_s"]
        r.Geom.feature.Saturation.SSat = 1.0
    if WELL_ON:
        r.Geom.well.Saturation.Alpha = feature["alpha"]
        r.Geom.well.Saturation.N = feature["n"]
        r.Geom.well.Saturation.SRes = feature["theta_r"] / feature["theta_s"]
        r.Geom.well.Saturation.SSat = 1.0
    if BASAL_ON:
        r.Geom.basal.Saturation.Alpha = BASAL["alpha"]
        r.Geom.basal.Saturation.N = BASAL["n"]
        r.Geom.basal.Saturation.SRes = BASAL["theta_r"] / BASAL["theta_s"]
        r.Geom.basal.Saturation.SSat = 1.0

    r.Wells.Names = ""

    r.Cycle.Names = "constant"
    r.Cycle.constant.Names = "alltime"
    r.Cycle.constant.alltime.Length = 1
    r.Cycle.constant.Repeat = -1

    r.BCPressure.PatchNames = "x_lower x_upper y_lower y_upper z_lower z_upper"
    # no-flow on: both cross-slope side faces (x_lower/x_upper), the up-valley face (y_lower), base (z_lower)
    for p in ("x_lower", "x_upper", "y_lower", "z_lower"):
        r.Patch[p].BCPressure.Type = "FluxConst"
        r.Patch[p].BCPressure.Cycle = "constant"
        r.Patch[p].BCPressure.alltime.Value = 0.0
    # down-valley y=W outlet FACE: lateral-GW outlet as a constant-head (DirEquil) BC -> water table z=H_ext.
    # PF_NOGW=1 -> no-flow wall = the OVERLAND-only control (analysis validates the edge-flux against it).
    # PAD mode: ALWAYS closed (the DirEquil face was the BC artifact the pad construction replaces;
    # the only exits are the two metered overland lanes at the pad edge row).
    if FREE_OUTLET and not FO_CLOSED:
        # FO spike: free-flow toe outlet = SEEPAGE FACE (outflow at atmospheric pressure where
        # the face is saturated, no-flow where it is not). Outflow-ONLY by construction -- the
        # injection/fixed-head pathologies of the retired DirEquil face are structurally excluded.
        r.Patch.y_upper.BCPressure.Type = "SeepageFace"
        r.Patch.y_upper.BCPressure.Cycle = "constant"
        r.Patch.y_upper.BCPressure.alltime.Value = 0.0
    elif PAD_ON or FO_CLOSED or os.environ.get("PF_NOGW", "").strip() == "1":
        r.Patch.y_upper.BCPressure.Type = "FluxConst"
        r.Patch.y_upper.BCPressure.Cycle = "constant"
        r.Patch.y_upper.BCPressure.alltime.Value = 0.0
    else:
        r.Patch.y_upper.BCPressure.Type = "DirEquilRefPatch"
        r.Patch.y_upper.BCPressure.Cycle = "constant"
        r.Patch.y_upper.BCPressure.RefGeom = "domain"
        r.Patch.y_upper.BCPressure.RefPatch = "z_lower"      # ref at the base (z=0)
        r.Patch.y_upper.BCPressure.alltime.Value = H_EXT     # psi at z=0 -> head = H_EXT everywhere on the face
    # top surface: OverlandFlow ponding store + convergent routing (rain value set per phase)
    r.Patch.z_upper.BCPressure.Type = "OverlandFlow"
    r.Patch.z_upper.BCPressure.Cycle = "constant"

    # CONVERGENT tilted-V topography (tilted_v idiom): both planes route overland toward the channel line,
    # then down-valley to the y=W outlet. PAD mode: the pad_geometry strip slope map (V restricted to
    # the catchment; diversion routes the channel stream to the spillway gap; kinematic berm; pad lanes).
    if PAD_ON:
        r.TopoSlopesX.Type = "Constant"
        r.TopoSlopesX.GeomNames = "domain " + " ".join(b[0] for b in GEO["slope_x_boxes"])
        r.TopoSlopesX.Geom.domain.Value = GEO["default_sx"]     # 0.0 (later geoms override)
        for name, _x0, _x1, _y0, _y1, v in GEO["slope_x_boxes"]:
            r.TopoSlopesX.Geom[name].Value = v
        r.TopoSlopesY.Type = "Constant"
        r.TopoSlopesY.GeomNames = "domain " + " ".join(b[0] for b in GEO["slope_y_boxes"])
        r.TopoSlopesY.Geom.domain.Value = GEO["default_sy"]     # -SY down-valley default
        for name, _x0, _x1, _y0, _y1, v in GEO["slope_y_boxes"]:
            r.TopoSlopesY.Geom[name].Value = v
    else:
        r.TopoSlopesX.Type = "Constant"
        r.TopoSlopesX.GeomNames = "left right"
        r.TopoSlopesX.Geom.left.Value = -SX          # x<XC: surface decreases in +x -> routes toward the channel
        r.TopoSlopesX.Geom.right.Value = SX          # x>XC: surface decreases in -x -> routes toward the channel
        r.TopoSlopesY.Type = "Constant"
        if TOE_DROP > 0:
            # the toe row falls TOE_DROP over one dy (FO §7) -- under TFG this drops the whole
            # last-row column, exposing the upstream trench cross-section above the toe ground
            r.TopoSlopesY.GeomNames = "domain toe"
            r.TopoSlopesY.Geom.domain.Value = -SY
            r.TopoSlopesY.Geom.toe.Value = -(TOE_DROP / (TOE_ROWS * DY))   # per-row fall
        else:
            r.TopoSlopesY.GeomNames = "domain"
            r.TopoSlopesY.Geom.domain.Value = -SY    # routes toward +y (the outlet at y=W)
    r.Mannings.Type = "Constant"
    r.Mannings.GeomNames = "domain"
    r.Mannings.Geom.domain.Value = N_PF

    r.PhaseSources.water.Type = "Constant"
    r.PhaseSources.water.GeomNames = "domain" + (" inlet" if RUNON_ON else "")
    r.PhaseSources.water.Geom.domain.Value = 0.0
    if RUNON_ON:
        r.PhaseSources.water.Geom.inlet.Value = 0.0    # per-phase value set in the run loop (storm only)
    r.KnownSolution = "NoKnownSolution"

    # robust nonlinear/overland solver block -- VERBATIM from feature_probe_tiltedv.py, INCLUDING the
    # ANALYTIC Jacobian + ResidualTol=1e-6 (W0b: both required or clay+feature stalls). PF_JAC=0 / PF_TOL override.
    r.Solver = "Richards"
    if PAD_ON or FREE_OUTLET:
        # design decision D1 (spike doc §1): the conveyance archetype needs a REAL bed gradient
        # along the trench axis -- the flat-box idiom has none in a closed domain
        r.Solver.TerrainFollowingGrid = True
        # A1 #4: dump ParFlow's OWN face fluxes -- the PRIMARY CQ_plane meter (vely at the
        # berm->pad metering face; FO mode: at the seepage BOUNDARY face)
        r.Solver.PrintVelocities = True
    r.Solver.MaxIter = 25000
    r.Solver.MaxConvergenceFailures = MAXFAIL        # default 3 = at most two step halvings per step (G0 §7.16)
    r.Solver.Nonlinear.MaxIter = 200
    r.Solver.Nonlinear.ResidualTol = float(TOL)
    r.Solver.Nonlinear.EtaChoice = ETA               # E2 knob; W0b-validated default = EtaConstant 1e-3
    if ETA == "EtaConstant":
        r.Solver.Nonlinear.EtaValue = 1e-3
    r.Solver.Nonlinear.UseJacobian = os.environ.get("PF_JAC", "1").strip() != "0"
    r.Solver.Nonlinear.DerivativeEpsilon = 1e-12
    r.Solver.Nonlinear.StepTol = 1e-16
    r.Solver.Nonlinear.Globalization = "LineSearch"
    r.Solver.Linear.KrylovDimension = 20
    r.Solver.Linear.MaxRestart = 2
    r.Solver.Linear.Preconditioner = PRECOND         # E2 knob; PFMG = the v1-banked default
    r.Solver.PrintOverlandSum = True


def _set_timing(r, dt, dump, stop):
    r.TimingInfo.BaseUnit = dt
    r.TimingInfo.StartCount = 0
    r.TimingInfo.StartTime = 0.0
    r.TimingInfo.StopTime = stop
    r.TimingInfo.DumpInterval = dump
    r.TimeStep.Type = "Growth"
    r.TimeStep.InitialStep = dt
    r.TimeStep.GrowthFactor = 1.3
    r.TimeStep.MaxStep = dump
    r.TimeStep.MinStep = dt * 1e-3


def _own_press_files(out_dir, run_name):
    """This run's pressure dumps only: files older than the run's own .pfidb are stale leftovers of an
    earlier attempt in the same directory (review G0-2: reruns spliced realizations)."""
    files = sorted(pf_logs.own_dumps(glob.glob(os.path.join(out_dir, f"{run_name}.out.press.*.pfb")),
                                     os.path.join(out_dir, f"{run_name}.pfidb")),
                   key=lambda p: int(os.path.basename(p).split(".")[-2]))
    return files


def _storm_substeps(src_dir, src_tag, dump):
    """The substeps a SOURCE storm actually ran at, from its own key dump (TimeStep.InitialStep = dump /
    substeps): storm substeps are not in the tag, so a reused storm's provenance comes from the source,
    not from the request (Codex review G0-S2-03)."""
    p = os.path.join(src_dir, f"{src_tag}_storm.out.pftcl")
    for line in open(p):
        if line.startswith("pfset TimeStep.InitialStep"):
            return int(round(dump / float(line.split()[-1].strip('"'))))
    raise SystemExit(f"{p}: no TimeStep.InitialStep")


def _final_press(out_dir, run_name):
    files = _own_press_files(out_dir, run_name)
    if not files:
        raise SystemExit(f"{run_name}: no pressure output -- the ParFlow run failed")
    return files[-1]


def _read_series(out_dir, run_name, dump, por):
    """Read all (time, pressure(z,y,x), theta(z,y,x), overlandsum(y,x)[, vely meter-face slice])
    frames, sorted by step. ``por`` is the PER-CELL porosity field (NZ,NY,NX) -- fill porosity
    inside the trench box (the 2026-07-02 correction: a scalar matrix theta_s overstated in-fill
    water ~1 pp of delta). PAD mode also slices ParFlow's vely at the metering face (A1 #4):
    staggered (NZ,NY+1,NX) -> face index jb; cell-centered fallback -> two-row average (recorded)."""
    files = _own_press_files(out_dir, run_name)
    vely_on = PAD_ON or FREE_OUTLET
    times, press, theta, osum, vely, vmiss, omiss = [], [], [], [], [], 0, 0
    vmode = "off" if not vely_on else "absent"
    for pf in files:
        i = int(os.path.basename(pf).split(".")[-2])
        P = np.asarray(read_pfb(pf))                                  # (NZ, NY, NX)
        S = np.asarray(read_pfb(os.path.join(out_dir, f"{run_name}.out.satur.{i:05d}.pfb")))
        times.append(i * dump)
        press.append(P.copy())
        theta.append(por * S)
        of = os.path.join(out_dir, f"{run_name}.out.overlandsum.{i:05d}.pfb")
        if os.path.exists(of):
            osum.append(np.asarray(read_pfb(of)))
        else:
            # no interval sum exists before the first step (frame 0); any later gap is a MISSING meter,
            # counted and saved so the evaluator can tell a missing meter from a genuine zero (Codex G0-S2-06)
            osum.append(np.zeros((1, NY, NX)))
            omiss += int(i > 0)
        if vely_on:
            vf = os.path.join(out_dir, f"{run_name}.out.vely.{i:05d}.pfb")
            if os.path.exists(vf):
                V = np.asarray(read_pfb(vf))
                if PAD_ON:
                    ja, jb = GEO["meter_jpair"]
                else:
                    # FO: meter at the LAST INTERIOR face (rows NY-2 -> NY-1). ParFlow leaves
                    # DOMAIN-BOUNDARY planes zero in vely output (spike doc §6 iter 1) -- the
                    # toe delivery is read one face in, where the solver flux exists.
                    ja, jb = NY - 2, NY - 1
                if V.shape[1] == NY + 1:
                    vmode = "faces"
                    # face jb = between cells jb-1 and jb (both modes read an INTERIOR face;
                    # boundary planes 0 and NY are zero in ParFlow's vely -- raw-PFB-verified)
                    vely.append(V[:, jb, :].copy())
                else:
                    vmode = "cells"
                    vely.append(0.5 * (V[:, ja, :] + V[:, jb, :]))
            else:
                vmiss += 1
                vely.append(np.zeros((NZ, NX)))        # t=0 hydrostatic start: ~zero-flow; counted
    return (np.array(times, float), np.array(press, float), np.array(theta, float),
            np.array(osum, float), np.array(vely, float) if vely_on else None, vmode, vmiss, omiss)


def run_scenario(soil_name, out_root):
    soil = SOILS[soil_name]
    theta_s = soil["theta_s"]
    # per-cell porosity: matrix everywhere, FILL inside the trench box (center-in-box, matching
    # ParFlow's geometry assignment; z centers respect the variable-dz skin)
    por = np.full((NZ, NY, NX), theta_s)
    if BASAL_ON:                                        # basal slab porosity first; feature/well override at overlaps
        _dzs = np.array(dz_scale_list()) * DZ
        _zc = np.cumsum(_dzs) - _dzs / 2.0
        _izb = np.flatnonzero((_zc >= BZ0 - 1e-12) & (_zc <= BZ1 + 1e-12))
        por[_izb, :, :] = BASAL["theta_s"]
    if FEATURE_ON:
        xcents = (np.arange(NX) + 0.5) * DX
        ycents = (np.arange(NY) + 0.5) * DY
        dzs_l = np.array(dz_scale_list()) * DZ
        zcents = np.cumsum(dzs_l) - dzs_l / 2.0
        ixf = np.flatnonzero((xcents >= FX0 - 1e-12) & (xcents <= FX1 + 1e-12))
        iyf = np.flatnonzero((ycents >= FY0 - 1e-12) & (ycents <= FY1 + 1e-12))
        izf = np.flatnonzero((zcents >= FZ0 - 1e-12) & (zcents <= FZ1 + 1e-12))
        por[np.ix_(izf, iyf, ixf)] = FEATURE["theta_s"]
        if WELL_ON:
            ixw = np.flatnonzero((xcents >= WX0 - 1e-12) & (xcents <= WX1 + 1e-12))
            iyw = np.flatnonzero((ycents >= WY0 - 1e-12) & (ycents <= WY1 + 1e-12))
            izw = np.flatnonzero((zcents >= WZ0 - 1e-12) & (zcents <= WZ1 + 1e-12))
            por[np.ix_(izw, iyw, ixw)] = FEATURE["theta_s"]
    rate, storm_dur, t_end = STORM["rate"], STORM["storm_dur"], STORM["t_end"]
    rec_dur = t_end - storm_dur

    nogw = os.environ.get("PF_NOGW", "").strip() == "1"
    gridsuf = f"_g{NX}x{NY}x{NZ}"
    tolsuf = "" if TOL == "1e-6" else f"_tol{TOL}"     # non-default tol tagged (honest filename; coexist)
    zsuf = "" if ZGROWTH == 1.0 else f"_zg{ZGROWTH:g}"  # near-surface-z package tagged (coexist w/ uniform)
    if DZ_PROFILE:
        zsuf = f"_dz{DZ_LABEL}"                              # G0 explicit package tagged by its label
    sssuf = f"_ss{SUBSTEPS}" if (TAG_SUBSTEPS and SUBSTEPS != 5) else ""   # G0: storm substeps tagged (opt-in; G0-S2-03)
    pcsuf = "" if PRECOND == "PFMG" else f"_pc{PRECOND}"    # E2: non-default preconditioner tagged
    if REC_PRECOND and REC_PRECOND != PRECOND:
        pcsuf += f"_rec{REC_PRECOND}"                           # recession-phase preconditioner (two-lever realization)
    if REC_SUBSTEPS and REC_SUBSTEPS != SUBSTEPS:
        pcsuf += f"_recss{REC_SUBSTEPS}"                        # recession-only substeps (G0 §7.15)
    if REC_TOL and REC_TOL != TOL:
        pcsuf += f"_rectol{REC_TOL}"                            # recession-only tolerance (G0 §7.15)
    if MAXFAIL != 3:
        pcsuf += f"_mf{MAXFAIL}"                                # convergence-failure budget per step (G0 §7.16)
    if REC_MAXFAIL and REC_MAXFAIL != MAXFAIL:
        pcsuf += f"_recmf{REC_MAXFAIL}"                         # recession-only budget (G0 §7.16)
    etasuf = "" if ETA == "EtaConstant" else f"_eta{ETA}"   # E2: non-default forcing tagged
    if FRAME_MULT != 1:
        etasuf += f"_fm{FRAME_MULT}"                            # W4b-1g §7-1: densified (and time-refined) frames
    padsuf = ""                                             # A0: pad construction + variants tagged
    if PAD_ON:
        padsuf = ("_pad" + ("" if PAD_LEN == 0.6 else f"_pl{PAD_LEN:g}")
                  + ("" if BERM_SY == 0.05 else f"_bs{BERM_SY:g}")
                  + ("" if PAD_SY == 0.02 else f"_ps{PAD_SY:g}")
                  + ("" if GAP_SIDE == "left" else "_gapr"))
    fosuf = ""                                              # FO spike: free toe outlet / closed twin
    if FREE_OUTLET:
        fosuf = "_foc" if FO_CLOSED else "_fo"
    sysuf = "" if SY == 0.02 else f"_sy{SY:g}"              # FO spike: non-default valley grade tagged
    toesuf = ("" if TOE_DROP == 0
              else f"_toe{TOE_DROP:g}" + ("" if TOE_ROWS == 1 else f"_tr{TOE_ROWS}"))  # FO §7
    wellsuf = "" if not WELL_ON else f"_well{WELL_W:g}"      # coupled-recharge: drywell tagged
    icsuf = (f"_ic{IC_PSI:g}" if IC_PSI is not None else (f"_ic{IC_LABEL}" if IC_LABEL else ""))   # uniform-psi IC (dry/wet) or a PFB IC (W4b-1c) tagged
    hsuf = "" if H == 1.0 else f"_h{H:g}"                    # deep column tagged
    basalsuf = "" if not BASAL_ON else f"_bas{BASAL_KS:g}"   # convergence-reach: high-K basal layer tagged
    runonsuf = "" if not RUNON_ON else f"_ro{RUNON:g}"       # convergence-reach: upslope runon tagged
    if TWO_STORM:                                              # B1 (v): the registered sequence
        sdsuf = "_2storm"
    else:
        sdsuf = "" if STORM_DUR == 0.30 else f"_sd{STORM_DUR:g}"   # A0: forcing duration tagged
    rrsuf = "" if RAIN_RATE == 0.5 else f"_rr{RAIN_RATE:g}"    # B0: rain intensity tagged
    rdsuf = "" if REC_DUR is None else f"_rd{REC_DUR:g}"        # W4b-1b: non-default recession length tagged
    if FEATURE_ON:
        sb = f"_sb{SETBACK}" if SETBACK else ""
        kssuf = "" if FEAT_KS == 864.0 else f"_ks{FEAT_KS:g}"  # E1: non-default fill Ks tagged
        tdsuf = "" if TRENCH_DEPTH == H else f"_td{TRENCH_DEPTH:g}"  # FO: shallow trench tagged
        tag = (f"{soil_name}_feat_w{TRENCH_W:g}{sb}{kssuf}{tdsuf}{wellsuf}{'_nogw' if nogw else ''}"
               f"{padsuf}{fosuf}{sysuf}{toesuf}{icsuf}{sdsuf}{rrsuf}{rdsuf}{tolsuf}{zsuf}{sssuf}{pcsuf}{etasuf}"
               f"{hsuf}{basalsuf}{runonsuf}{gridsuf}")
    else:
        tag = (f"{soil_name}_base{'_nogw' if nogw else ''}"
               f"{padsuf}{fosuf}{sysuf}{toesuf}{icsuf}{sdsuf}{rrsuf}{rdsuf}{tolsuf}{zsuf}{sssuf}{pcsuf}{etasuf}"
               f"{hsuf}{basalsuf}{runonsuf}{gridsuf}")
    out_dir = os.path.join(out_root, tag)
    mkdir(out_dir)

    # ---- PHASE LOOP (Phase-B re-registration §4): each phase = one ParFlow run chained by a
    # PFBFile restart. Default = [storm, recession] with the SAME names/dumps/keys as the
    # pre-refactor two-block code (regression-gated against a banked tag). PF_TWO_STORM=1 = the
    # registered storm-gap-storm-recession sequence (dumps land phase boundaries exactly).
    if TWO_STORM:
        # rec dumps every 0.010 d (30 frames) so the storm-2 ATTRIBUTION boundary t=1.0 lands on a
        # saved frame (Codex Phase-B #3: equal-length delivery windows (0,0.5)/(0.5,1.0))
        phases = [("s1", rate, 0.30, 20), ("gap", 0.0, 0.20, 20),
                  ("s2", rate, 0.30, 20), ("rec", 0.0, 0.30, 30)]
    else:
        phases = [("storm", rate, storm_dur, N_STORM_FRAMES), ("rec", 0.0, rec_dur, N_REC_FRAMES)]

    t_off, prev_final, sched = 0.0, None, []
    phases_reached, phases_complete = [], []
    src_tag, src_dir, storm_ss = "", "", SUBSTEPS
    if STORM_FROM:
        # G0 prereg §7.15: a recession-only rerun reuses the COMPLETED storm of the same construction
        # (same tag minus recession levers); the storm frames are read from the source directory and
        # its final pressure is copied here as the recession IC. Declared and tagged, not a splice.
        if TWO_STORM:
            raise SystemExit("PF_STORM_FROM: the two-storm sequence has no single storm phase to reuse")
        src_dir = STORM_FROM if os.path.isabs(STORM_FROM) else os.path.join(out_root, STORM_FROM)
        src_tag = os.path.basename(os.path.normpath(src_dir))
        if src_tag == tag or pf_logs.strip_rec_levers(src_tag) != pf_logs.strip_rec_levers(tag):
            raise SystemExit(f"PF_STORM_FROM={src_tag}: not this construction ({tag}) minus its recession levers")
        src_log = os.path.join(src_dir, f"{src_tag}_storm.out.log")
        if not pf_logs.phase_complete(src_log, storm_dur):
            raise SystemExit(f"PF_STORM_FROM={src_tag}: its storm is not complete "
                             f"(reached {pf_logs.reached(src_log):.4f} of {storm_dur:.4f} d)")
        storm_ss = _storm_substeps(src_dir, src_tag, storm_dur / N_STORM_FRAMES)
        if storm_ss != SUBSTEPS:
            raise SystemExit(f"PF_STORM_FROM={src_tag}: its storm ran at {storm_ss} substeps, this run requests "
                             f"{SUBSTEPS}; storm substeps are inherited from the source (set PF_SUBSTEPS={storm_ss})")
        print(f"  storm phase REUSED from {src_tag} (complete: reached {pf_logs.reached(src_log):.4f} d, "
              f"{storm_ss} substeps); only the recession runs here", flush=True)
    all_t, all_p, all_th, all_os, all_v = [], [], [], [], []
    vely_mode, vely_missing = ("absent" if (PAD_ON or FREE_OUTLET) else "off"), 0
    osum_missing, kin = 0, []                            # meter presence; per-phase KINSOL counts (G0-S2-04/06)
    for pname, prate, dur, nfr in phases:
        dump = dur / nfr
        dt = dump / SUBSTEPS
        run_name, run_dir = f"{tag}_{pname}", out_dir
        if STORM_FROM and pname == "storm":
            run_name, run_dir = f"{src_tag}_storm", src_dir       # §7.15: the completed storm, read in place
            reached = pf_logs.reached(os.path.join(src_dir, f"{run_name}.out.log"))
        else:
            if pname == "rec" and REC_SUBSTEPS:
                dt = dump / REC_SUBSTEPS                            # recession-only step floor (tagged _recss<n>)
            r = Run(run_name, __file__)
            configure_static(r, soil, FEATURE, FEATURE_ON)
            if RUNON_ON:
                r.PhaseSources.water.Geom.inlet.Value = RUNON if prate > 0 else 0.0   # runon ON during storm only
            r.ICPressure.GeomNames = "domain"
            r.Geom.domain.ICPressure.RefGeom = "domain"
            if prev_final is None and IC_PSI is not None:
                # coupled-recharge phase: UNIFORM matric potential (dry = wilting / wet = field
                # capacity); no water table -- a uniformly-unsaturated deep column to recharge into
                r.ICPressure.Type = "Constant"
                r.Geom.domain.ICPressure.Value = IC_PSI
            elif prev_final is None and IC_PFB:
                r.ICPressure.Type = "PFBFile"                     # W4b-1c T2: the controlled-head field, as given
                r.Geom.domain.ICPressure.RefPatch = "z_upper"
                r.Geom.domain.ICPressure.FileName = IC_PFB
            elif prev_final is None:
                r.ICPressure.Type = "HydroStaticPatch"
                r.Geom.domain.ICPressure.RefPatch = "z_lower"   # water table at z = Z_WT (psi = Z_WT - z)
                r.Geom.domain.ICPressure.Value = Z_WT
            else:
                r.ICPressure.Type = "PFBFile"
                r.Geom.domain.ICPressure.RefPatch = "z_upper"
                r.Geom.domain.ICPressure.FileName = prev_final  # in out_dir (the run cwd); carries the pond
                if PF_P * PF_Q > 1:
                    r.dist(os.path.join(out_dir, prev_final))   # parallel runs need distributed input pfbs
            r.Patch.z_upper.BCPressure.alltime.Value = -prate   # negative = into the domain; 0 = dry phase
            if pname == "rec" and REC_PRECOND:
                r.Solver.Linear.Preconditioner = REC_PRECOND      # declared two-lever realization (tagged _rec<pc>)
            if pname == "rec" and REC_TOL:
                r.Solver.Nonlinear.ResidualTol = float(REC_TOL)   # recession-only tolerance (tagged _rectol<v>)
            if pname == "rec" and REC_MAXFAIL:
                r.Solver.MaxConvergenceFailures = REC_MAXFAIL     # recession-only failure budget (tagged _recmf<n>)
            _set_timing(r, dt, dump, dur)
            r.run(working_directory=out_dir)
            reached = pf_logs.reached(os.path.join(out_dir, f"{run_name}.out.log"))
        log = os.path.join(run_dir, f"{run_name}.out.log")
        ks = pf_logs.kinsol_summary(pf_logs.kinsol_log_for(log))
        kin.append((ks["n"], ks["failed"], ks["longest_failed"], -1 if ks["last"] is None else ks["last"]))
        phases_reached.append(reached)
        phases_complete.append(pf_logs.phase_complete(log, dur))   # table time AND a successful final solve (G0-S2-05)
        print(f"  phase {pname}: reached {reached:.4f} of {dur:.4f} d; KINSOL solves {ks['n']}, failed {ks['failed']} "
              f"(longest run {ks['longest_failed']}, codes {ks['codes']}), final return {ks['last']}", flush=True)
        if not phases_complete[-1]:
            print(f"  !! phase {pname} INCOMPLETE: reached {reached:.4f} of {dur:.4f} d (stall) -- the summary is "
                  f"flagged; frames beyond this time do not exist for this run", flush=True)
        t_p, p_p, th_p, os_p, v_p, vm_p, vs_p, om_p = _read_series(run_dir, run_name, dump, por)
        osum_missing += om_p
        prev_final = os.path.basename(_final_press(run_dir, run_name))
        if run_dir != out_dir:
            shutil.copyfile(os.path.join(run_dir, prev_final), os.path.join(out_dir, prev_final))  # recession IC in the run cwd
        if prate > 0:
            sched.append((t_off, t_off + dur, prate))
        k = 0 if not all_t else 1                            # drop each later phase's shared t=0 frame
        all_t.append(t_off + t_p[k:])
        all_p.append(p_p[k:])
        all_th.append(th_p[k:])
        all_os.append(os_p[k:])
        if PAD_ON or FREE_OUTLET:
            all_v.append(v_p[k:])
            vely_mode = vm_p if vm_p != "absent" else vely_mode
            vely_missing += vs_p
        t_off += dur

    times = np.concatenate(all_t)
    press = np.concatenate(all_p, axis=0)
    theta = np.concatenate(all_th, axis=0)
    osum = np.concatenate(all_os, axis=0)
    vely_plane = np.concatenate(all_v, axis=0) if (PAD_ON or FREE_OUTLET) else np.zeros((0, NZ, NX))
    rain_schedule = np.array(sched, float)

    xc = (np.arange(NX) + 0.5) * DX
    yc = (np.arange(NY) + 0.5) * DY
    zc = (np.arange(NZ) + 0.5) * DZ
    feat_box = np.array([FX0, FX1, FY0, FY1, FZ0, FZ1]) if FEATURE_ON else np.array([np.nan] * 6)
    well_box = np.array([WX0, WX1, WY0, WY1, WZ0, WZ1]) if WELL_ON else np.array([np.nan] * 6)
    summary = os.path.join(SUMMARY_DIR, f"trench_{tag}.npz")
    np.savez(summary, x=xc, y=yc, z=zc, times=times, press=press, theta=theta,
             overlandsum=osum, porosity=theta_s, dx=DX, dy=DY, dz=DZ, L=L, W=W, H=H,
             slope_x=SX, slope_y=SY, xc=XC, n_man=N_SI, z_wt=Z_WT, h_ext=H_EXT, Ks=soil["Ks"],
             feat_Ks=(FEAT_KS if FEATURE_ON else np.nan), feat_box=feat_box,
             feature_on=FEATURE_ON, trench_w=(TRENCH_W if FEATURE_ON else np.nan),
             trench_depth=(TRENCH_DEPTH if FEATURE_ON else np.nan), setback_cells=SETBACK,
             dz_scale=np.array(dz_scale_list()), zgrowth=ZGROWTH,
             rate=rate, storm_dur=storm_dur, t_end=t_end, nogw=nogw, rec_dur=(REC_DUR if REC_DUR is not None else np.nan),
             ic_pfb=IC_PFB, ic_label=IC_LABEL,                                           # W4b-1c T2 provenance
             precond=PRECOND, eta_choice=ETA, substeps=SUBSTEPS, rec_precond=(REC_PRECOND or ""),
             rec_substeps=REC_SUBSTEPS, rec_tol=(REC_TOL or ""), storm_source=src_tag,   # G0 §7.15 provenance
             maxfail=MAXFAIL, rec_maxfail=REC_MAXFAIL,                                    # G0 §7.16 provenance
             overlandsum_missing=osum_missing,     # dumps after t=0 without an overlandsum file; 0 = meter complete (G0-S2-06)
             storm_substeps=storm_ss,              # the substeps the STORM ran at, inherited from a reused source (G0-S2-03)
             procs=PF_P * PF_Q, config=pf_logs.config_string(os.environ),
             deck_sha256=hashlib.sha256(open(__file__, "rb").read()).hexdigest(),
             kinsol=np.array(kin, int),            # per phase: solves, failed, longest failed run, final return (G0-S2-04)
             phases_reached=np.array(phases_reached, float), phases_complete=np.array(phases_complete, bool),
             feat_porosity=(FEATURE["theta_s"] if FEATURE_ON else np.nan), theta_percell=True,
             # A0 conveyance-construction metadata (standing rule 2 + spike doc §3, A1 #1: EVERY
             # meter input saved -- lanes/plane are npz-reproducible, no external geometry needed)
             eff_width=(pad_geometry.eff_width(FX0, FX1, NX, DX) if FEATURE_ON else np.nan),
             trench_cols=(pad_geometry.cols_in(FX0, FX1, NX, DX) if FEATURE_ON
                          else np.array([], int)),
             pad_on=PAD_ON, tfg=(PAD_ON or FREE_OUTLET), pad_len=PAD_LEN, berm_sy=BERM_SY,
             pad_sy=PAD_SY, gap_side=GAP_SIDE,
             fo_mode=FREE_OUTLET, fo_closed=FO_CLOSED,   # FO spike: construction + face state
             well_on=WELL_ON, well_box=well_box,         # coupled-recharge: drywell geometry
             ic_psi=(IC_PSI if IC_PSI is not None else np.nan), domain_h=H,
             # FO §7: the outfall drop + the EDGE row's LOCAL Manning slope (the pad exit-row
             # lesson: books must use the slope the water actually exits on)
             toe_drop=TOE_DROP, toe_rows=TOE_ROWS,
             edge_sy=(TOE_DROP / (TOE_ROWS * DY) if TOE_DROP > 0 else SY),
             gap_cols=(GEO["gap_cols"] if PAD_ON else np.array([], int)),
             strips_names=np.array([s[0] for s in GEO["strips"]]),
             strips_y0=np.array([s[1] for s in GEO["strips"]], float),
             strips_y1=np.array([s[2] for s in GEO["strips"]], float),
             meter_jpair=(np.array(GEO["meter_jpair"], int) if PAD_ON else np.array([-1, -1])),
             meter_sy_pair=(np.array(GEO["meter_sy_pair"], float) if PAD_ON
                            else np.array([np.nan, np.nan])),
             meter_delev=(GEO["meter_delev"] if PAD_ON else np.nan),
             vely_plane=vely_plane, vely_mode=vely_mode, vely_missing=vely_missing,
             rain_schedule=rain_schedule, two_storm=TWO_STORM,
             # convergence-reach experiment: basal high-K layer + upslope runon metadata
             basal_on=BASAL_ON, basal_ks=(BASAL_KS if BASAL_ON else np.nan),
             basal_thick=(BASAL_THICK if BASAL_ON else np.nan),
             basal_box=(np.array([BX0, BX1, BY0, BY1, BZ0, BZ1]) if BASAL_ON else np.array([np.nan] * 6)),
             runon_on=RUNON_ON, runon=(RUNON if RUNON_ON else np.nan),
             inlet_box=(np.array([IX0, IX1, IY0, IY1, IZ0, IZ1]) if RUNON_ON else np.array([np.nan] * 6)))

    # ---- physical-sanity readout (the AUTHORITATIVE analysis is feature_analysis.py; this is a smoke print) ----
    # ParFlow's mass-consistent OverlandFlow surface store is max(psi_top, 0) (B4 / README S5c).
    cell_area = DX * DY
    dzs = np.array(dz_scale_list())                     # per-layer dz multiplier (k=0 bottom .. top)
    p_top = press[:, -1, :, :]                          # (t, NY, NX) top-cell pressure
    d_map = np.maximum(p_top, 0.0)                      # surface ponding depth d(x,y)
    pond = d_map.sum(axis=(1, 2)) * cell_area           # surface store volume [m^3]
    W_soil = (theta.sum(axis=(2, 3)) * dzs[None, :]).sum(axis=1) * (DX * DY * DZ)  # dz-weighted [m^3]
    top_area = (NX * DX) * (NY * DY)
    cum_rain = np.zeros_like(times)                     # schedule-aware (two-storm safe; print-only)
    for _t0, _t1, _rr in rain_schedule:
        cum_rain += _rr * top_area * np.clip(times - _t0, 0.0, _t1 - _t0)
    # NOTE: this is the DEFINING IDENTITY (total_out := rain - dSoil - dPond), NOT an independent check
    # (Codex #5). The independent partition checks (edge-flux closure, setback sensitivity) live in the analysis.
    total_out = cum_rain - (W_soil - W_soil[0]) - (pond - pond[0])

    i_se = int(np.argmin(np.abs(times - storm_dur)))
    lbl = f"{'FEATURE w=' + format(TRENCH_W, 'g') + 'm' if FEATURE_ON else 'BASELINE'}"
    lbl += f"{' setback=' + str(SETBACK) + 'cell' if (FEATURE_ON and SETBACK) else ''}"
    bcs = ("[PAD: closed-face, two metered overland lanes]" if PAD_ON
           else ("[NO-GW: overland-only]" if nogw else "[FULL: overland+lateral-GW]"))
    print(f"  {tag}: {times.size} frames  [{lbl}]  soil={soil_name} Ks={soil['Ks']} "
          f"feat_Ks={FEAT_KS if FEATURE_ON else 'n/a'}  {bcs}")
    print(f"     peak ponding d   = {1000*d_map.max():.2f} mm; d storm-end max = {1000*d_map[i_se].max():.2f} mm")
    # CROSS-slope ponding profile (averaged along y) at storm end -- should PEAK at the channel line x=XC
    prof_x = d_map[i_se].mean(axis=0)
    print(f"     storm-end d(x) [mm], x=0..L (should PEAK at channel x=XC={XC:.2f}): "
          f"{np.array2string(1000*prof_x, precision=2, max_line_width=200)}")
    print(f"     soil_storage_change = {W_soil[-1]-W_soil[0]:+.4f} m^3   pond_change = {pond[-1]-pond[0]:+.4f} m^3")
    print(f"     cum_rain = {cum_rain[-1]:.4f} m^3   total_out(IDENTITY, not a check) = {total_out[-1]:.4f} m^3   "
          f"frac = {(total_out[-1]/cum_rain[-1] if cum_rain[-1] > 0 else float('nan')):.4f}")
    print(f"     -> WROTE {os.path.basename(summary)}  (analyze host-side via feature_analysis.py)", flush=True)


SUMMARY_DIR = get_absolute_path("summaries")
mkdir(SUMMARY_DIR)
RUN_ROOT = get_absolute_path("runs")
mkdir(RUN_ROOT)

_soil = os.environ.get("PF_SCENARIOS", "clay").strip() or "clay"
if _soil not in SOILS:
    raise SystemExit(f"unknown soil {_soil!r}; choose from {list(SOILS)}")
_state = (f"FEATURE trench w={TRENCH_W:g}m depth={TRENCH_DEPTH:g}m setback={SETBACK}cell Ks={FEAT_KS:g} "
          f"x=[{FX0:.3f},{FX1:.3f}] y=[{FY0:.3f},{FY1:.3f}] z=[{FZ0:.3f},{FZ1:.3f}] "
          f"(cells across ~{TRENCH_W/DX:.2f})" if FEATURE_ON else "BASELINE (no trench zone)")
print(f"=== ParFlow PIDS feature workflow -- convergent tilted-V trench  soil={_soil}  "
      f"grid {NX}x{NY}x{NZ}  DX={DX:.4f} DY={DY:.4f} DZ={DZ:.4f}  domain {L}x{W}x{H} m  channel x=XC={XC:.2f} ===")
print(f"    {_state}   {'[NO-GW overland-only]' if os.environ.get('PF_NOGW','').strip()=='1' else '[FULL]'}")
run_scenario(_soil, RUN_ROOT)
print("DONE")
