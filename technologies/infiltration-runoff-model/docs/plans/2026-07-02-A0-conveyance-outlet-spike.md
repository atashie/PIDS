# A0 — conveyance regime-forcing + metered-outlet spike (design + pre-registrations)

**Date:** 2026-07-02 · **Status:** registered BEFORE any runs (standing rule 1) · **Parent:**
`2026-07-02-two-tier-feature-roadmap.md` Phase A (rev. 2, Arik-approved 2026-07-02) · **Sequence:**
this doc committed → TDD plumbing → A1 Codex review of this design → spike runs S1–S4 → A0 report →
A2 battery (§5, registered here).

## 1. The design finding that shapes everything (found while designing, pre-run)

**The flat-box idiom cannot express conveyance in a closed-base domain.** The v1 deck
(`feature_trench_tiltedv.py`) is the standard tilted-V idiom: a FLAT subsurface box, with topography
existing ONLY in the overland routing layer (TopoSlopes). Consequences, derivable from the deck
without running anything:

- The trench is a full-depth high-K vessel whose top face IS the land surface along its whole length.
  In NOGW (closed base + closed y=W wall), the only outlet is the surface. The vessel has **no
  along-axis elevation gradient** (subsurface z is box z; the terrain tilt does not exist down there).
  Its free surface rises to z=H and then the trench is inert — intake stops. That is EXACTLY the E1
  mechanism we measured ("fills by t≈0.075–0.15 then inert"): E1's Ks-independence is not just a
  regime observation, it is *structural* — the flat closed box offers **no terrain-grade conveyance
  gradient** (mm–cm pond-depth differences remain the only in-domain driver; A1 #10 wording).
- v1's FULL-variant "conveyance" signal was driven entirely by the DirEquil face holding head at
  H_EXT=0.20 below the vessel level — an engineered head drop at a BC face. That is the BC artifact
  Codex #2 flagged (touching-vs-setback flips the sign by 14.6 pp).
- The only in-domain driving force available in a flat closed box is pond-DEPTH differences (mm–cm),
  i.e., flood-sump forcing — fragile, and not the graded-bed drain function PIDS sells.

**Design decision D1: adopt ParFlow's terrain-following grid (TFG, `Solver.TerrainFollowingGrid =
True`) for the conveyance archetype.** With TFG the subsurface tilts with the terrain (Maxwell 2013;
the standard published configuration for ParFlow hillslopes, including the canonical tilted-V). The
trench bed then physically drops SY·L_y ≈ 0.02·4.8 ≈ 0.10 m along its axis: water enters high,
exits at the lowest daylighted point — a pipe with holes along a slope. Conveyance capacity gets a
real, registerable formula (§4). The storage archetype (Phase B) stays on the v1 flat-box deck — all
A0 changes are opt-in behind `PF_OUTLET_PAD=1` and default-off preserves v1 byte-identically.

## 2. The construction (geometry, all knobs; one new pure module `pad_geometry.py`)

Domain extended down-valley: W 4.0 → **4.8 m** (NY 20 → 24; DY=0.2 unchanged; DX, NZ, soils, storm
machinery, solver block all unchanged). Four y-strips, slopes by-geom boxes (the existing idiom):

| strip | y-range | rows | TopoSlopesX | TopoSlopesY | role |
|---|---|---|---|---|---|
| catchment | 0.0–3.8 | 19 | V (−SX left / +SX right) | −SY | the tilted-V, as today |
| diversion | 3.8–4.0 | 1 | +SX for x∈[0.5,3.0]; 0 in gap | 0 | routes the channel stream −x to the spillway gap |
| berm | 4.0–4.2 | 1 | 0 | **+0.05** for x∈[0.5,3.0]; −SY in gap | kinematic wall (flow cannot ascend a positive slope); the gap x∈[0,0.5] passes |
| pad | 4.2–4.8 | 3 | 0 | −SY | two isolated exit lanes to the y=4.8 edge |

- **Spillway gap** x∈[0, 0.5] (8 columns, face-aligned): the catchment's runoff exit. The V drives
  every rain parcel into the channel lane within ≤0.6 m of down-valley travel (dx/dy = SX/SY = 2.5),
  so the arriving stream is narrow; the diversion strip carries it across the trench line (a forced
  interception crossing — intake opportunity) to the gap, through the berm row, across the pad, out.
- **Trench** unchanged in x (straddles XC; 48-grid effective width 4 cols = 0.25 m, reported as
  `eff_width`), full depth, but now runs y∈[0, 4.8 − setback·DY], **through** the berm into the pad.
  Because terrain is real under TFG, the vessel discharges preferentially at its pad reach (lowest
  daylighted cells) — the pad reach IS the outlet buffer block; no separate geometry needed.
- **Lane isolation on the pad**: SX=0 and kinematic routing ⇒ no cross-column flow; the gap stream
  exits in columns 0–7, trench discharge exits in the trench columns (22–25 at NX=48). Columns
  between/outside carry pad rain only (predictable, monitored — §4 G-lane).
- **The berm is an overland-ONLY barrier (A1 #2 wording):** kinematic routing cannot ascend its
  positive slope, but the subsurface beneath it is continuous BY DESIGN — the trench passes under it
  (that is the interception function), and slow clay underflow is real physics, not an artifact.
  Any saturation-excess daylighting on the pad outside the trench columns lands in the G-lane
  monitor — the leak observable is gated, not assumed away.
- Rain stays a uniform z_upper BC over the whole (extended) surface; every strip's rain share is
  routed somewhere metered, and the budget is global.
- FULL/DirEquil is retired for this archetype: closed base + closed y=4.8 subsurface face
  (overland-only exits). `PF_NOGW` keeps meaning for the v1 storage deck only.
- IC unchanged (hydrostatic, WT z=0.35): under TFG this is a terrain-parallel water table (uniform
  depth-to-water) — a sensible hillslope antecedent, identical for baseline and feature.

**New/changed knobs** (all tagged when non-default; TDD on tags): `PF_OUTLET_PAD` (0 default = v1
ParFlow-config-identical, npz gains additive metadata keys only; 1 = TFG + pad construction, tag
`_pad`), `PF_STORM_DUR` (0.30 default untagged; else `_sd{v:g}`; recession fixed at 0.30 d after
storm end), `PF_PAD_LEN` (0.6), `PF_BERM_SY` (0.05), `PF_GAP_SIDE` (left|right). npz gains (A1 #1:
ALL of these actually saved, so every meter is reproducible from the npz alone): `eff_width`,
`pad_on`, `tfg`, `gap_cols`, `trench_cols`, `strips` (name/y0/y1 table), `meter_jpair`,
`meter_sy_pair`, `meter_delev`, `pad_len`, `berm_sy`, `gap_side`, and the ParFlow-native `vely_plane`
slice (§3). Pad-mode frame density doubled in the storm (40 storm + 20 recession = **61 frames**;
A1 #8) with the sampling self-check registered in §4.

## 3. Metering (Codex #2: independent observables, no residual attribution)

The budget becomes `rain = ΔW_soil + Δpond + Q_gap + Q_trenchlane + Q_monitor + resid`, every Q an
**independently reconstructed edge observable** (the validated Manning edge-flux pattern, per-column
masks at the y=4.8 row):

1. **Q_gap** — catchment runoff through the spillway (columns 0–7).
2. **Q_trenchlane** — trench discharge + that lane's own pad rain (columns 22–25).
3. **Q_monitor** — all other columns; must equal their pad-rain share (isolation check).
4. **CQ_plane** — the feature-throughput observable, at the berm→pad y-face within the trench
   cross-section. **PRIMARY (A1 #4): ParFlow's OWN face flux** — pad-mode runs set
   `Solver.PrintVelocities = True`; the deck saves the `vely` slice at the metering face
   (`vely_plane`, (nt, nz, ncols_x)); CQ_plane_pf = Σ vely·A_face, trapezoid in time. No
   reconstruction assumptions (upwinding, kr, TFG metric terms) — it IS the solver's flux.
   **Cross-check (was primary pre-A1): the two-point reconstruction** `q = K_face·(ψ_a − ψ_b −
   delev)/DY · A_face` (harmonic K, LOCAL piecewise-planar elevation step `meter_delev`,
   saturated-face gating ψ>0 both sides). Registered fallback: if PrintVelocities is unavailable
   or mis-shaped in the 3.15 Docker image (spike verifies; shape recorded), the reconstruction is
   primary as originally registered — a labeled deviation, not a silent one.
5. **Vessel sub-budget** (second cross-check): Δstorage(pad-reach vessel cells) vs CQ_plane minus
   Q_trenchlane-minus-its-rain — closure corroborates the meters.
6. **Sampling self-check (A1 #8):** CQ recomputed on every-2nd-frame subsampling must agree with
   the full-frame value within 3% — else the frame density is inadequate for the transient and the
   run is re-dumped denser (registered escalation, not a silent acceptance).

CQ_plane is primary for G-reachability/G-regime (it is the throughput); the lane edge fluxes are the
budget-closure + attribution observables. Every meter is reproducible from the npz alone (A1 #1).

## 4. Registered expectations + spike gates (numbers fixed BEFORE runs)

Conveyance capacity (registered formula, **CORRECTED per A1 #3 before any run**): the implemented
terrain nets a **0.078 m** drop along the 4.8 m trench axis (catchment −0.02×3.8 = 0.076, diversion
0, berm RISES +0.05×0.2 = 0.010, pad −0.02×0.6 = 0.012 — the original "0.02×4.8 ≈ 0.10 m" ignored
the flat diversion and the berm's uphill step). Effective S_axis ≈ 0.078/4.8 ≈ **0.0163**.
`Q_c ≈ Ks_f · A_wet · S_axis`, A_wet ≈ 0.25×0.5 = 0.125 m² ⇒ **Q_c(864) ≈ 1.75 m³/d; Q_c(86.4) ≈
0.18; Q_c(8640) ≈ 17.5**. Supply: rain 0.5 m/d × 14.4 m² = 7.2 m³/d, so 864 is conveyance-limited
(the regime we want). Drainable storage S_drain ≈ 0.26 m³ (E1's 0.22 scaled by trench length
4.8/4.0; MEASURED from θ fields per run as `max_t Σ(θ_t−θ_0)·V` over the vessel — the B1 rule).
Forcing: **PF_STORM_DUR = 0.60 d** (rain 4.32 m³): predicted throughput at 864 ≈ (0.6 −
t_fill≈0.1–0.15)·1.75 ≈ **0.8–0.9 m³ ≈ 3–3.5× S_drain** — still past the ≥2× reachability target
without the 1.5 d sledgehammer (which remains the registered escalation). The vessel also crosses a
~1 cm local uphill step under the berm — negligible for a full vessel (level ≫ 1 cm), but recorded
as part of the construction, and the berm-slope G-BC variant doubles it deliberately.

Spike runs (coarse 48×24×16, SUBSTEPS 5 with the 20 lever allowed per ledger; PFMG default, SMG
per-case lever, Walker2 banned):

- **S1** feature, Ks=864, storm 0.60 d — the reference construction proof.
- **S2** baseline (no trench), same construction — lane sanity: Q_trenchlane ≈ its pad rain only;
  Q_monitor ≈ its pad rain; Q_gap carries the catchment.
- **S3** feature, Ks=86.4, storm 0.60 d — conveyance-limited rung: CQ_plane should drop ~10×
  (G-regime preview; also the stream should visibly pass over the backed-up trench to the gap).
- **S4** feature, Ks=864, storm 0.30 d — duration sensitivity (informs whether A2 needs 0.6 d).

**Spike gates (pass/fail registered):**
- **G-books-pad:** |resid| ≤ 0.5 % of rain with all terms explicit (per §3).
- **G-lane:** |Q_monitor − its pad-rain share| ≤ 0.5 % of rain; between-lane columns carry no
  discharge signature.
- **G-meter (floor semantics per A1 #9):** MEANINGFUL only when CQ_plane ≥ 0.1×S_drain,measured;
  there, |CQ_plane − (ΔS_vessel,pad + Q_trenchlane − its rain)| ≤ 10 % of CQ_plane. Below the floor
  (e.g. S3's conveyance-limited rung) the check switches to an ABSOLUTE tolerance ≤ 0.02×S_drain —
  no divide-by-near-zero, no vacuous pass. Additionally CQ_plane_pf (ParFlow-native) vs the
  reconstruction must agree within the same tolerance where both exist.
- **G-meter-sampling:** the §3 subsample self-check ≤ 3 %.
- **G-reach (S1):** CQ_plane ≥ 2 × S_drain,measured.
- **G-regime-preview (S1 vs S3):** CQ_plane(864)/CQ_plane(86.4) ≥ 3 (direction + magnitude, not the
  full ladder — that is A2's G-regime).
- **Solver:** 61/61 frames per pad run (frame audit at the densified pad dump cadence; stall ⇒
  ledger + SMG retry ⇒ still stalling ⇒ report as an envelope finding, not silently dropped).
- **Construction sanity (A1 #5/#6, on S2 + S1):** (a) t=0 hydraulic-head profile along the trench
  axis from the saved first frame — establishes which IC interpretation TFG took (terrain-parallel
  WT as designed, vs flat-absolute WT ⇒ initial pad seepage = confound ⇒ IC amendment + escalate);
  (b) ponding/pressure maps at the strip kinks (V line, diversion, berm, gap edges) — no anomalous
  pooling/oscillation; quantitatively backstopped by G-books-pad + G-lane.

**Escalations (registered):** throughput short at 0.60 d → PF_STORM_DUR=1.5 (one retry) → still
short = *regime unreachable in this box* → escalate to Arik (bigger box vs Tier-P-first), per the
roadmap kill criterion (i). Lane leakage or meter disagreement → construction iteration is allowed
WITHIN the spike (that is what a spike is for), but every iteration is logged in the A0 report — no
silent geometry tuning carried into A2 without re-registration.

## 5. A2 battery pre-registration (runs AFTER A0 report + A1 review; committed now)

At the A0-proven construction (whatever geometry the spike report fixes, re-registered if it moved):
**13 runs** = baseline + Ks ladder {8.64, 86.4, 864, 8640} at storm 0.60 + G-BC family at 864
{pad 0.6→1.2 m, berm SY 0.05→0.10, setback 1→3 rows, gap left→right} + 864 at storm 0.30.

- **G-metered-outlet:** G-books-pad + G-meter hold on every completing run.
- **G-reachability:** CQ_plane ≥ 2× S_drain,measured at the 864 reference (else NO conveyance claim,
  positive or negative).
- **G-BC (normalization per A1 #7):** compared in ABSOLUTE m³ and as a fraction of CATCHMENT rain
  (the y<3.8 area × rate × storm — identical across variants; total-rain normalization is confounded
  because pad length changes the rain area). Spread across {pad 1.2, berm 0.10, gap right} ≤ 1 pp of
  catchment rain for CQ_plane AND Q_gap. The setback variant is a MECHANISM composite, not pure
  construction (it shortens the trench ~8 %): its registered expectation is |ΔCQ| ≤ (its S_drain
  scaling) + 1 pp. Berm/pad variants remain construction+mild-physics composites (pad storage, the
  1→2 cm crest) — that is what construction-robustness MEANS here, stated openly.
- **G-regime:** CQ_plane strictly increasing across the Ks ladder AND range(CQ_plane/rain) ≥ 5 pp —
  conveyance-limited behavior exists and is measurable. (Complement of E1's storage-regime
  Ks-independence.)
- **Kill criteria:** per roadmap rev. 2, two distinguished: (i) regime unreachable after forcing;
  (ii) BC-coupling irreducible (>1 pp across constructions at established reachability).

## 6. B0 pre-registration — storage-dominance classifier (runs after A0 reports; v1 flat-box deck)

Cases: **clay/short-intense** (1.0 m/d × 0.15 d) and **loam/long-gentle** (0.125 m/d × 1.2 d) — both
0.15 m depth like E1's storm. Rungs {0.864, 8.64, 864} (86.4 = known PFMG pocket, skip; SMG lever if
a rung stalls). Classifier passes iff: pairwise |Δfrac| ≤ 1 pp across rungs AND vessel mean S ≥ 0.95
by storm end AND |Δfrac·rain − S_drain,measured| ≤ 15 % of S_drain. Pass ⇒ the case may run the B2
matrix at mild contrast (Ks=8.64). Fail ⇒ NOT storage-regime ⇒ route to Phase-A-style treatment.

**Amendments (Codex Phase-B review 2026-07-05, findings #7/#9; registered before runs):**
(a) **S_drain is measured PER RUN from that run's own θ fields** (`max_t Σ(θ_t−θ_0)·V` over the
vessel) — never inherited across soils, storms, or rungs; the benefit test compares each feature
run's Δvol against ITS OWN S_drain (loam's retention gives a different drainable volume than clay's
— that difference is physics the classifier must see, not average away). The rung-agreement check
compares Δfrac across rungs as before. (b) **Global overfill audit on every B0/B1 long-storm run:**
if the BASELINE's domain-mean saturation ≥ 0.98 at storm end OR > 90 % of the surface is ponded,
the case is classified **"box-limited"** — reported as such and excluded from classifier/boundary
conclusions (the loam/long-gentle case's 1.8 m³ of rain approaches the closed box's remaining pore
volume; this is a foreseen confound, not a surprise to be discovered).

**★ B0 RESULT (2026-07-06): BOTH cases BOX-LIMITED — B0 is UNANSWERABLE in the closed unit cell;
Phase B escalated to Arik.** The overfill audit fired on both cases, and the measurement behind it
generalizes: the box holds only 0.1816 m³ (clay) / 0.6490 m³ (loam) of drainable air vs 1.8 m³ of
rain — **every closed-base baseline in the program (including E1's banked one) saturates the box
mid-storm** (ΔW = the initial air space to 4 decimals; domain saturation 1.0000). Clay/short-intense
is additionally SOLVER-INVALID (saturated-closed-box singularity: storm phase dt-collapsed at
t = 0.0675, stalled audit caught it; the rec restart mislabels its time axis). E1's headline stands
as the registered storage identity (the delta IS the trench's air volume) with an interpretive
addendum. B1's boundaries (ii)–(v) inherit the wall. Binding record + the domain-decision options
(deepen box / reopen GW face / move Phase B to the pad construction / hybrid):
`validation/sanity/b0_classifier_boxlimit__2026-07-06.md`.

## 7. B1 pre-registration — design rule + five failure boundaries (predictions fixed now)

Rule under test: **Δvol ≡ |Δfrac|·rain ≈ S_drain,measured** (per-storm benefit = drainable feature
volume), boundaries where it must break:

1. **Rain-capped** (0.5 m/d × 0.06 d = 0.03 m): predict Δvol ≈ min(S_drain, frac_base·rain) —
   rain-limited, NOT S_drain.
2. **Soil-intake competition** (loam, E1 storm): predict Δvol < S_drain because frac_base,loam <
   frac_base,clay (less capturable water reaches the trench); registered direction + the measured
   frac_base carries the quantitative comparison.
3. **Intake-limited entry** (2.0 m/d × 0.075 d): predict Δvol < S_drain when fill time exceeds storm
   duration; fill time from the θ series.
4. **WT-rise storage loss** (0.5 m/d × 1.2 d, closed base): the rising water table consumes drainable
   volume mid-event; predict Δvol ≈ S_drain evaluated at fill time, NOT at t=0 (θ-measured
   reconciliation required).
5. **Recession carryover** (two-storm: 0.30 storm + 0.20 gap + 0.30 storm + 0.30 recession,
   t_end=1.10): closed-base clay cannot drain the vessel between storms ⇒ **predict storm-2
   Δvol ≈ 0** (the one-shot property of closed-base storage). Antecedent audit = vessel mean S at
   storm-2 onset.

**Numeric gates + output-time registration (Codex Phase-B review 2026-07-05, findings #8/#10;
registered before runs):**
- **Windowed benefit:** Δvol_i per storm window i = (frac_base,i − frac_feat,i)·rain_i, computed
  from a rain-SCHEDULE-aware partition (cum rain integrates the actual schedule; storage deltas
  taken at window boundaries). The deck saves the schedule; the partition function takes it (TDD).
- **Two-storm (boundary v):** PASS the prediction iff storm-2 Δvol ≤ 0.15 × storm-1 Δvol AND the
  antecedent premise held (vessel mean S ≥ 0.90 at storm-2 onset). If the premise fails (vessel
  somehow drained), report WHY instead of claiming the boundary. Storm-1 consistency: |Δvol_1 −
  S_drain,1| ≤ 15 % (the B0-style rule). **Output times:** 4 phases × 20 frames each (81 frames
  incl. t=0); phase boundaries land exactly on dump boundaries (dumps 0.015/0.010/0.015/0.015 d);
  the antecedent audit reads the exact t=0.50 frame.
- **WT-rise (boundary iv):** fill time t_f = first t with vessel storage-rise ≥ 0.95 of its max.
  PASS iff Δvol < S_drain(t=0 antecedent) by > 5 % (directional) AND |Δvol − S_drain measured at
  t_f| ≤ 20 % (the reconciliation — drainable volume is what the WT had left at fill time).
- Overfill audit (§6 amendment b) applies to both long-storm boundaries.

B2's matrix (soils × storms × widths) runs only where B0 licenses mild contrast, AFTER A0 reports
(roadmap #9); B3 retention-shape axis unchanged.

## 8. TDD plumbing list (RED→GREEN each; no production code without a failing test first)

1. `pad_geometry.py` (pure, shared by deck + analysis — single source of truth): strip table from
   knobs; slope-box list for the deck; lane column masks; metering-plane row + local SY; W_total/NY.
   Tests: default-off returns v1 geometry exactly; strips tile [0, W_total] with no overlap/gap;
   masks disjoint; plane row inside the berm strip.
2. Tag logic: `_pad`, `_sd{v:g}` suffixes; committed defaults pinned byte-identical
   (test_sweep_tags.py extension).
3. Deck metadata: `eff_width` from the porosity mask (test vs hand-counted columns at NX=48/72/96),
   pad/storm metadata keys present.
4. `feature_analysis.py`: `lane_edge_flux(times, press, cols, ...)` (mask generalization; full-row
   mask reproduces `overland_edge_flux` exactly — regression test); `darcy_plane_flux_y(...)`
   (2-cell analytic fixture: known ψ/K/S_local ⇒ exact flux; harmonic-K case; mask case; zero at
   uniform head+level terrain); `vessel_drainable_storage(theta, mask, cell_vols)` (fixture);
   `gate_lane`, `gate_meter`, `gate_reach`, `gate_books_pad` (threshold fixtures both sides).
5. Runner: A2 run list is registered in §5; `run_feature_sweep.py` grows the new env passthroughs
   (tag tests cover).

## 9. What the A0 report must contain (feeds A2)

Measured S_drain; CQ_plane (ParFlow-native + reconstruction) and all lane fluxes per run; G-gate
pass/fail table incl. sampling self-check; the t=0 head profile + kink maps (§4 construction
sanity); PrintVelocities availability + `vely` shape as found; lane-leakage map; budget residuals;
solver ledger (dt floor, SMG uses, frame counts); any construction iteration with reason; the
re-registered A2 geometry if it moved; runtime per run (battery cost check). Optional escalation
run (registered): one refined-grid rung if S1/S2 pass but marginally (A1 #5).

## 10. A1 Codex adversarial review (2026-07-02) — 12 findings, verdict SHIP WITH FIXES

All dispositioned before any run; the registration edits above are marked "A1 #n". **#1 (critical,
ACCEPTED):** npz lacked `trench_cols`/`strips`/`meter_sy_pair` → all saved now; every meter
npz-reproducible. **#2 (critical, ACCEPTED as wording):** berm = overland-ONLY barrier; subsurface
continuity is the design (trench passes under); G-lane gates the leak observable. **#3 (major,
ACCEPTED):** registered capacity corrected — net drop 0.078 m (not 0.096), S_axis 0.0163, Q_c(864)
≈ 1.75 m³/d, throughput ≈ 0.8–0.9 m³ ≈ 3–3.5× S_drain (conclusion unchanged, numbers re-registered
pre-run). **#4 (major, ACCEPTED, strengthened):** ParFlow-native `vely` becomes the PRIMARY meter
(PrintVelocities); reconstruction demoted to cross-check; fallback registered. **#5 (major,
ACCEPTED):** kink maps on S2 + optional refined rung escalation. **#6 (major, ACCEPTED):** t=0
head-profile IC check with an explicit confound criterion. **#7 (major, ACCEPTED):** G-BC
re-normalized (absolute + catchment-rain; setback = mechanism composite with a storage-scaling
expectation). **#8 (major, ACCEPTED):** pad-mode frames 40+20=61 + the ≤3 % subsample self-check.
**#9 (major, ACCEPTED):** gate_meter floor semantics (≥0.1×S_drain relative, else absolute
0.02×S_drain). **#10 (minor, ACCEPTED):** §1 wording tightened to "no terrain-grade conveyance
gradient". **#11 (minor):** folded into #3. **#12 (minor, intended):** the sweep driver's A2 matrix
is deliberately pending until the A0 report fixes the geometry.

## 11. Spike iteration log (per the §4 escalation clause — every iteration logged, none silent)

### Iteration 1 (2026-07-03): S1–S4 run at the registered construction — WORKS, but outlet-pinned

**What works (gates PASS):** G-books-pad S1 0.053 % / S2 0.446 % / S3 0.032 %; G-lane S1–S3;
G-meter ALL RUNS (S1 err 0.24 % — ParFlow-native vely vs reconstruction vs sub-budget all agree;
`vely` mode=faces, 0 missing frames); G-sampling 1.2–2.4 %; **G-regime-preview PASS:
CQ(864)/CQ(86.4) = 5.09 ≥ 3** — Ks-dependent throughput demonstrated. IC check: t=0 bottom ψ =
0.3187 = 0.35 − z_center exactly, constant along the axis ⇒ terrain-parallel WT as designed (A1 #6
resolved, no confound). Kink maps clean: the diversion strips the channel stream (channel-col d
2.45 mm at row 18 → 0.04 mm on the berm row); gap lane carries ~1.3–1.5 mm; no anomalous pooling.
TFG + 5838× contrast + PFMG: storm phases complete at SUBSTEPS 5 (S1 41/41 storm frames).

**FAIL 1 — G-reach: CQ(S1) = 0.159 m³ = 0.69× S_drain (0.230 measured; need ≥ 2×).** Field
diagnosis (from the saved fields, `_spike_diag.py`): the vessel runs ~full along the whole axis;
head level declines 0.934 → 0.894 (realized outlet-reach gradient ≈ 0.003 vs terrain 0.0163); the
throughput plateaus at 0.269 m³/d ≈ 6.5× below the §4 capacity model. Mechanism: **the outlet
daylights AT pad grade** — the pad-reach vessel head pins at its daylight elevation (free surface
sits at the pad top-cell center), and since the pad terrain sits only ~2 cm below the catchment
end, the axis gradient collapses once the vessel fills. Plus a real berm return-cell (vely +2.5 m/d
at depth, −2.0 m/d in the top 4 layers — water ducks under the +1 cm crest). S4 confirms the
plateau story: CQ(0.3 d) = 0.080 ≈ half of CQ(0.6 d). The registered longer-storm escalation would
scale ~linearly (1.5 d ⇒ only ~1.9×, marginal) — the binding constraint is the outlet HEAD ROOM,
not the forcing.

**FAIL 2 — silent recession stall (S1/S2/S3 = 41 frames, storm only; S4 = 61 complete).** The rec
phase dumps its t=0 frame then dt-collapses ("ParFlow ran successfully"; KINSOL 115/115 linear
convergence failures) — a state-dependent PFMG pocket (S4, same construction, completes), the known
stall class. Audit gap exposed: the `stalled` flag checked only the storm phase.

**Gate-design findings (S4's smaller rain denominator):** G-books 0.741 % and G-lane 0.809 % breach
0.5 % — the books error is recession-transient trapezoid overcount (lane_sum > identity); the lane
"deficit" is monitor-lane pad rain INFILTRATING the clay (real physics — S2 shows the same −5 %;
the trench even dewaters its pad neighborhood), NOT contamination. The contamination direction is
one-sided: only a monitor SURPLUS over its rain share indicates leakage.

**Iteration-2 changes (registered BEFORE the reruns):**
1. **`PF_PAD_SY` knob** (tag `_ps<v>` when ≠ 0.02): steepen the pad so the trench daylights at a
   downhill bank — the physical way interceptor outlets terminate. Rerun construction at
   `PF_PAD_SY=0.10` (pad drop 6 cm; daylight ~3.5–6 cm below the catchment-end surface).
   Meter `delev` recomputed from the actual pair (berm_sy, −pad_sy) — pad_geometry owns it.
   **Pre-registered prediction:** sustained outlet gradient ~0.03–0.06 over the last metre ⇒
   CQ(S1b) ≈ 0.9–2 m³ ≈ **4–8× S_drain** ⇒ G-reach PASSES with margin; berm return-cell becomes
   negligible relative to net flux.
2. **Audit fix:** `stalled` now also flags t_end truncation (the silent-rec class); pad-run frame
   audit = 61/61 against the registered count.
3. **G-lane goes one-sided** (surplus-only ≤ 0.5 % of rain = contamination; deficit reported as
   pad infiltration, benign) — mechanism documented above.
4. **Pad-mode recession densified** N_REC 20 → 40 (books trapezoid on the rain-off transient);
   pad frame audit becomes 81/81 for the reruns.
5. Rec-stall lever if it recurs at PF_PAD_SY=0.10: SUBSTEPS 20, then SMG — per-case ledger.
6. Cosmetic: the deck's smoke-print label says [PAD closed-face] in pad mode (was "[FULL]").
G-BC family for A2 gains a `PF_PAD_SY` variant (0.10 → 0.06) since pad_sy is now construction.

### Iteration 2 results (2026-07-05): ALL GATES PASS — the spike SUCCEEDS ✅

Binding record: `validation/sanity/a0_conveyance_spike__2026-07-05.md`. Headlines: **G-reach PASS,
CQ(S1b) = 1.654 m³ = 7.20× S_drain** (inside the pre-registered 4–8× band); rec stall GONE (81/81
frames, whole b-series, PFMG + SUBSTEPS 5 even under TFG at 5838×); G-meter 0.11 % (vely ≡
reconstruction ≡ sub-budget); **G-regime-preview 7.96×**; S4b (0.3 d storm) reaches 3.21× — the
short storm suffices once the outlet has head room; S3b (86.4) at 0.90× = conveyance-limited, the
regime discriminator working. Two more honesty items, logged: (a) the exit-row Manning slope in the
analysis glue must be the PAD grade (the books gate caught a clean √5 undercount — glue fixed, pure
functions untouched, the wrong numbers never became a claim); (b) **G-books v2** (registered
amendment, TDD'd `gate_books_drift`): end-closure ≤ 1.0 % + late-recession drift ≤ 0.1 % — the
closure error is a one-time frozen trapezoid jump at rain-off (+0.47–0.60 pp, identical mechanism
all runs, late drift ≤ 0.005 %), which a genuine unmetered path could not produce.

**A2 re-registration (supersedes §5's construction line):** battery construction =
`_pad_ps0.1 sb1 sd0.6` (48×24×16, 81-frame audit, books v2). S1b/S2b/S3b/S4b carry the
base/864/86.4/duration legs; **7 new runs**: Ks {8.64, 8640} + G-BC family at 864 {pl 1.2, bs 0.10,
ps 0.06, gap right} + sb 3. G-BC compared in absolute m³ + catchment-rain (3.42 m³) normalization
per §5; ps 0.06 joins the family (outlet-grade sensitivity). G-regime = CQ strictly increasing on
{8.64, 86.4, 864, 8640} with range ≥ 5 pp of catchment rain.

**sb3 expectation CORRECTED (registered before it runs; supersedes the §5 "~8 % S_drain scaling"
line):** setback 3 pulls the trench end to y = 4.2 = the berm/pad boundary — it does not shorten
the trench marginally, it **removes the pad daylight entirely** (outlet amputation). sb3 is
therefore the **outlet-necessity NEGATIVE CONTROL**, not a G-BC member: expectation = CQ collapses
(≤ 0.1× S_drain, i.e. iteration-1-like or lower) and the feature delta reverts toward the E1
storage-only magnitude. Metering note: at sb3 the meter plane's downstream cells are CLAY — the
two-point reconstruction must use k_b = matrix Ks there (the ParFlow-native `vely` meter is
unaffected and stays primary).

### A2 results (2026-07-05) — battery COMPLETE; escalation per kill criterion (ii)

Binding record: `validation/sanity/a2_conveyance_battery__2026-07-05.md`. **G-metered-outlet PASS
(all 11 valid runs, 81/81, books v2 ≤ 0.98 %/0.007 % drift); G-reachability PASS 7.20×; G-regime
PASS** (CQ 0.038→0.208→1.654→3.087 m³ strictly increasing, 81× range; 8640 intercepts 89 % of the
catchment stream); **sb3 negative control AS REGISTERED** (CQ 0.01× S_drain; ΔQ_gap ≈ S_drain — the
E1 storage rule re-emerges when the outlet is amputated); **gapr mirror = 0.00 pp** (and, run at
SUBSTEPS 20 vs the ref's 5, doubles as an in-battery answer-invariance control for the stall lever
— gapr had a stall pocket at ss5, flagged by the new audit, rerun per the registered lever).
**G-BC as registered FAILS on the outlet variants** (pl1.2 +42.3, bs0.10 −18.2, ps0.06 −21.9 pp vs
the 1 pp tolerance) → kill criterion (ii) formally triggers → **escalated to Arik** with the
attribution: the sensitivity is the outlet-capacity control itself (CQ ∝ outlet grade ≈ 0.55 vs
0.6; daylight-length sublinear; +1 cm crest −38 %; no sign flips; regime + ordering preserved in
every variant 3.9–12×). Proposed disposition (§4 of the record): split G-BC into arbitrary-choice
invariance (PASS) + the outlet-design response surface (physics, reported); declare T-R2 validated;
proceed to Phase B on sign-off.

**★ DECISION + REVIEW (2026-07-05): Arik ACCEPTED option 1** (record §4); the Codex adversarial
pass on the reasoning returned **UPHELD WITH CAVEATS** (record §5) → the caveat is discharged by
the **A3 artifact-exclusion addendum, §12 below** (4 runs, registered before Phase B).

## 12. A3 — artifact-exclusion addendum (registered 2026-07-05, per the Codex reclassification
review findings #1–#4; runs BEFORE the Phase-B batteries)

Four runs that discriminate outlet-capacity PHYSICS from a slope/kink-tied numerical artifact —
the caveat on which "UPHELD WITH CAVEATS" rests:

1. **A3-r96a** = the ks864 reference construction at 96×48×16 (dy=0.1; strips tile at 2 rows each).
2. **A3-r96b** = same at PF_PAD_SY=0.06.
   **Gate G-conv:** the outlet-grade response RATIO CQ(ps0.06)/CQ(ps0.10) at 96-grid within ±0.10
   of the 48-grid value (0.548). Physics converges; a grid-kink artifact drifts with resolution.
   (Absolute CQ differs with eff_width 0.3125 vs 0.25 — the RATIO is the registered observable.)
3. **A3-crest** = bs0.025 at 48-grid (half the reference crest → 3-point crest axis with bs0.05,
   bs0.10). **Gate G-crest:** monotone, no discontinuity; the softened kink must not produce a
   qualitative change (registered expectation: CQ(bs0.025) ≥ CQ(bs0.05) = 1.654, continuing the
   observed trend; magnitude NOT pre-committed).
4. **A3-drop** = pl1.2 + ps0.05 at 48-grid: SAME 6 cm total outlet drop as the reference, delivered
   by a pad twice as long at half the grade. **Registered competing predictions:** physics (CQ
   tracks total drop + daylight length) ⇒ CQ between ~1.65 and ~3.1 (reference to pl1.2@ps0.10);
   a local-exit-slope artifact ⇒ CQ ≈ ½ × pl1.2@ps0.10 ≈ 1.55. The overlap at the low end is
   acknowledged; this run is judged TOGETHER with G-conv/G-crest, not alone.

**Standing-rule rider (finding #5):** downstream conveyance comparisons must PRE-DECLARE the outlet
design or report the band across the registered outlet family — quoting a single favorable point
is cherry-picking by construction.

**If A3 fails** (ratio drift > ±0.10, or a crest discontinuity): the outlet-response-surface claim
reopens (NOT the regime/reachability/negative-control results, which stand on their own gates) —
escalate to Arik with the refinement evidence.

### A3 results (2026-07-06) — ALL PASS; the artifact interpretation is EXCLUDED ✅

All four runs 81/81 frames, books v2 ≤ 0.59 %, meters agree (96-grid pair at the registered
SUBSTEPS-20 lever). **G-conv PASS:** 96-grid grade-response ratio **0.561** vs the 48-grid 0.548
(drift 0.013 ≪ ±0.10) — the outlet-grade response is grid-converged. **G-crest PASS:** crest axis
{0.025, 0.05, 0.10} → CQ {1.964, 1.654, 1.033} m³, smoothly monotone (softer kink ⇒ more delivery,
continuing the trend; no discontinuity). **A3-drop:** CQ = **2.038** — inside the registered
physics band (1.65–3.1: same 6 cm total drop + doubled daylight ⇒ modest gain over the 1.654
reference), far from the local-exit-slope artifact prediction (~1.55 would have required delivery
to track the HALVED exit grade). Honest nuance: absolute CQ at 96-grid (2.50) exceeds the coarse
1.65 partly because the snapped trench is physically WIDER there (eff 0.3125 vs 0.25 m; its
measured S_drain scales with width exactly, 0.293/0.230 = 1.275 ≈ 1.25) — absolute delivery is NOT
declared grid-converged; the registered observable (the response ratio) is. **The Codex caveat is
discharged: conveyance validation stands COMPLETE (regime + reachability + metering + negative
control + artifact exclusion). Phase A CLOSED → Phase B.**

