# FO spike — shallow trench + free-flow outlet at the hillslope toe (Arik changes, 2026-07-07)

**Status:** registered BEFORE implementation/runs (standing rule 1).
**Arik's three changes (verbatim intent):** (1) the PIDS channel is 0.3 m deep, not full-column;
(2) water can flow freely OUT of the conveyance channel at the bottom of the hillslope (a real
drainage outlet, not a wall); (3) test whether that removes the need for the unrealistic 10 %
outlet grade — "water can flow laterally even along an ungraded pipe if one end of that pipe is
open to drainage and the other end is receiving influx."

**Framing (A2 standing rule):** this does NOT retract the pad results — the pad is one outlet
DESIGN; this spike registers a second, more realistic one (an open toe). Conveyance numbers are
always quoted FOR a declared outlet design. If the free outlet works at catchment grade, it
becomes the preferred Phase-B/C construction (Arik's call on adoption).

## 1. Construction

The plain v1 convergent tilted-V hillslope (3.0 × 4.0 × 1.0 m, 48×20×16, dy 0.2) — no pad, no
berm, no diversion — with:

- **Terrain-following grid ON** (D1: a real bed gradient needs TFG; the v1 flat box has none).
  Slopes: cross-slope ±0.05 into the channel line; down-valley slope `PF_SLOPE_Y` (default 0.02).
- **Shallow trench:** `PF_TRENCH_DEPTH=0.3` → the gravel prism occupies z ∈ [0.7, 1.0] (surface
  down 0.3 m). Grid quantization (center-in-box, dz 0.0625): 5 layers = 0.3125 m effective
  depth × 4 columns = 0.25 m effective width × 4.0 m length. The trench sits ENTIRELY above the
  water table (z_wt 0.35) → its whole pore volume is drainable air ≈ 0.25 × 0.3125 × 4.0 × 0.43
  ≈ **0.134 m³ nominal S_drain** (θ-measured per run, as always). Setback 0: the trench touches
  the downhill face.
- **Free outlet = `PF_FREE_OUTLET=1`: the downhill subsurface face (y_upper) becomes a ParFlow
  `SeepageFace` BC** — outflow at atmospheric pressure wherever the face is saturated; no-flow
  where it is not. This is the physically honest "pipe end open to drainage": it can only REMOVE
  water, so the documented DirEquil constant-head artifact (which could inject or fix heads) is
  structurally excluded. ⚠ RISK, registered: SeepageFace is normally used on the TOP patch;
  support on a LATERAL patch in ParFlow 3.15 is unverified — the first smoke run decides. If the
  container rejects it, STOP and escalate the BC design to Arik (fallbacks all have artifact
  histories; none is adopted silently).
- The face BC is whole-face (ParFlow patches are whole box faces), so the clay MATRIX below the
  water table can also seep at the toe. Registered control: the baseline (no-trench) run
  measures that matrix-only leakage; clay's Ks (0.005 m/d) bounds it near ~1e-3 m³ per storm —
  if it exceeds 5 % of the trench run's delivery, the attribution is contaminated and we stop.
- Overland: the catchment's own runoff still exits over the downhill EDGE (kinematic outflow at
  y = W, edge slope = the 2 % down-valley grade — v1 machinery). Surface and subsurface exits
  are DIFFERENT PLANES, so catchment runoff vs trench delivery separate by construction (no
  berm/lane bookkeeping needed).

## 2. Metering + books

- **Delivery (CQ):** ParFlow-native `vely` at the DOMAIN BOUNDARY face (PrintVelocities on, as
  in pad mode; the seepage outflow is the y-face Darcy flux at the last plane), integrated over
  the trench columns; the whole-face integral additionally captures matrix seepage (fo3 control
  separates them).
- **Books (registered gate):** rain − ΔW_soil − Δpond = overland-edge outflow + face outflow,
  end-closure ≤ 1 % of rain + the flat-late-drift leak discriminator (books v2). The identity
  residual doubles as the independent cross-check on the vely meter (G-meter analog ≤ 10 %).
- S_drain, vessel saturation, fill time: the existing TDD'd helpers on the shallow feat_box.

## 3. Registered runs (5) + storm choices

| run | config | storm | purpose |
|---|---|---|---|
| fo1 | shallow trench, free outlet, sy 0.02, Ks 864 | 0.5 × 0.6 d | **THE target**: conveyance at catchment grade |
| fo2 | fo1 but `PF_SLOPE_Y=0` (dead-flat down-valley) | 0.5 × 0.3 d | Arik's pipe hypothesis: mound-driven axial flow, zero grade |
| fo3 | baseline (no trench), free outlet, sy 0.02 | 0.5 × 0.6 d | matrix-face leakage control + arrest baseline |
| fo4 | shallow trench, CLOSED face (no free outlet), sy 0.02 | 0.5 × 0.6 d | negative control: no outlet → storage-only re-emerges |
| fo5 | fo1 at Ks 86.4 | 0.5 × 0.6 d | conveyance-regime discrimination rung |

fo2 runs the SHORTER storm because with a dead-flat valley axis the surface water has NO
overland exit (the edge slope is zero) — everything must store or pass through the trench; at
0.6 d the box would overfill (0.3 d rain 1.8 m³ vs ~2 m³ of sinks). Overfill audit armed; if it
still fires, that is a finding, not a failure.

## 4. Registered expectations + gates

Physical model: saturated Darcy conveyance along the gravel axis, capacity ≈ Ks_eff × A_eff ×
gradient, A_eff = 0.078 m². At Ks 864: terrain gradient alone (0.02) gives ≈ 1.4 m³/d; upstream
mounding (up to the trench's 0.31 m depth over 4 m ≈ 0.08) can raise the drive several-fold, and
the system self-regulates at min(supply, capacity).

- **G-fo-reach (the question Arik asked):** fo1 CQ ≥ 2 × its own θ-measured S_drain (≈ 0.27 m³).
  Expected band ≈ 0.8–2.5 m³ over 0.9 d. PASS ⇒ **the conveyance regime does NOT need the 10 %
  outlet grade — an open toe at catchment grade suffices** (the pad's steep bank was a property
  of THAT outlet design, not of PIDS conveyance).
- **G-fo-pipe (the ungraded hypothesis):** fo2 CQ ≥ 2 × its own S_drain despite zero valley
  grade — mound-driven flow to the open end. The fo1-vs-fo2 ORDERING is NOT registered
  (genuinely uncertain: terrain drive vs a stronger mound).
- **G-fo-control:** fo4 (closed face) CQ ≤ 0.1 × fo1's, and its gap... its arrest ≈ its own
  S_drain ± 20 % (the storage identity re-emerges without an outlet — the sb3 analog).
- **G-fo-leak:** fo3 whole-face outflow ≤ 5 % of fo1 CQ (clay matrix seepage negligible).
- **G-fo-regime:** fo5 CQ < fo1 CQ with ratio ≤ 0.5 (capacity ∝ Ks when conveyance-limited;
  a weaker inequality than the pad ladder because supply-limiting may bind first).
- Books v2 + overfill audit + stalled audit (incl. the new phase-boundary check) armed on all.

**Falsification reading:** if fo1 FAILS G-fo-reach, the free outlet at catchment grade does NOT
resolve the conveyance question and the pad's steep-bank requirement reflects real physics of
daylight outlets (report as such). If SeepageFace misbehaves (injection, books blowout), stop +
escalate.

## 5. Deck/driver work (TDD; defaults byte-identical)

New knobs, all opt-in, default paths untouched: `PF_FREE_OUTLET=1` (SeepageFace y_upper + TFG +
PrintVelocities + densified frames; incompatible with PF_OUTLET_PAD — guard), `PF_SLOPE_Y`
(default 0.02; tagged `_sy{v}` when non-default), and TAGGING for the existing `PF_TRENCH_DEPTH`
(`_td{v}` when non-default — currently untagged = collision risk). Tags mirrored in
`run_feature_sweep.tag_for` + pinned tests. npz gains `fo_mode` + `fo_closed` (construction +
face state; naming corrected per Codex #9); vely_plane = the LAST-INTERIOR-face slice in fo
mode (amended, §6 iter 1). Solver ladder (ss20 → SMG) pre-armed NOT in advance but on stall, per
the standing sequence; analytic Jac + tol 1e-6 + PFMG defaults.

## 6. Iteration log (appended as it happens)

- **Iter 1 (fo1 smoke, 2026-07-07): SeepageFace ACCEPTED by ParFlow 3.15 on the lateral face;
  the run completes 81/81 in ~2 min — but the registered face meter reads ZERO, and the
  diagnosis reframes the whole outlet question.** Facts (`_fo_diag.py`): (a) ParFlow's vely
  output leaves DOMAIN-BOUNDARY planes identically zero — the registered boundary-face meter is
  structurally blind, regardless of the BC; (b) the books close on the overland edge ALONE
  (0.38 %), so face outflow really is ≈ 0; (c) BUT the interior axial Darcy flux through the
  trench one face in from the toe (rows 18→19) is **1.02 m³ — the trench conveys ~8.8× its
  drainable storage at the 2 % catchment grade**; (d) trench pressure is ~+0.25 m along the
  whole axis and the toe rows pond ~2.2 mm vs ~0.3 mm elsewhere. Mechanism: the delivered water
  EXFILTRATES UPWARD at the toe (the shallow trench's top is the land surface; +0.25 m of head
  easily pushes water out through its own gravel) and rejoins overland flow — **the trench
  daylights NATURALLY on the TFG hillslope; the seepage BC contributed ≈ nothing.**
  REGISTERED AMENDMENTS (pre-battery-evaluation): (1) the delivery meter moves to the LAST
  INTERIOR face (rows 18→19): primary = ParFlow-native vely at that plane (deck fix: fo mode
  saves plane NY−1, not the zero boundary plane; all 5 runs regenerated), cross-check = the
  TDD'd Darcy-plane reconstruction at the same face (A0-validated pair, G-meter analog ≤ 10 %);
  (2) delivery attribution: the toe exfiltration re-enters the overland books — reported via
  the trench-column edge-lane share; (3) fo4 (closed-face twin) now measures whether the
  seepage BC matters AT ALL — if fo4 ≈ fo1, the free-outlet BC is unnecessary and the finding
  strengthens: ANY terrain-following hillslope gives the shallow trench a natural daylight toe.
  Gates unchanged in meaning; the reach/pipe/control/regime ratios now read the interior-toe CQ.

- **Iter 2 (full battery, 2026-07-07): the spike's core question is ANSWERED — and both meters
  and the BC needed attribution.**
  - **G-fo-reach PASS: CQ_toe = 0.515 m³ = 4.46 × S_drain (0.116) at the plain 2 % catchment
    grade.** The 10 % bank is NOT required for lateral conveyance — it was a property of the
    PAD outlet design (a daylight bank needs to sit below the vessel head), not of PIDS
    conveyance physics. The shallow trench conveys along its axis and resurfaces at its toe.
  - **fo4 ≡ fo1 to every printed digit (ratio 1.000): the lateral SeepageFace is IMMATERIAL** —
    natural toe exfiltration carries the entire delivery whether the face is open or closed.
  - **fo2 (dead-flat valley) exported NOTHING through the face even as the only possible exit
    (books close at 0.22 % with zero edge outflow: all rain in storage+pond) ⇒ the lateral
    SeepageFace in ParFlow 3.15 is INERT, full stop.** Consequence: G-fo-pipe is NOT EVALUABLE
    as built — the ungraded run had no working drain, so Arik's pipe hypothesis is UNTESTED
    (not refuted). A genuine test needs a real outlet element at the toe (e.g., a locally
    lowered toe row = a small daylight step, or a head-dependent sink).
  - **Meter attribution (the 98 % vely-vs-recon gap):** the Darcy-plane reconstruction is
    FRAGILE in this regime — the axial pressure drop is ~1 mm while Ks is 864 m/d, so the
    reconstructed flux swings from +1.0 to −2.7 m³ across millimeter-level elevation-term
    conventions (probe in the log). The pad's meter face had a large head drop, which is why
    the same reconstruction validated there (≤ 0.6 %). REGISTERED: in the fo construction the
    solver-native vely IS the meter; the reconstruction is demoted (unusable at high-Ks /
    near-equilibrium axial flow). CQ numbers quoted from vely only.
  - fo5 (Ks 86.4) stalled at ss5 (the low-K-fill class again) → ss20 rerun per the ladder.
  - fo1/fo4 books close at 0.38 % (edge alone), fo3 baseline 0.96 % — no invisible outflow
    anywhere (consistent with the inert BC).

- **Iter 3 (Codex adversarial review, 2026-07-07): verdict UPHELD WITH CAVEATS (10 findings);
  every caveat dispositioned with committed evidence** (the verification bundle is record §4;
  each item below verified before acceptance, per receiving-review discipline):
  1. (major) CQ not independently closed → RESOLVED: the raw-PFB axial-flux profile is the
     local (segment-wise) conservation account (intake limb + exfiltration limb, from the
     solver's own fluxes); the lane cross-check is committed and honestly labeled
     non-discriminating.
  2. (major) "resurfaces at the toe" over-specific → CONFIRMED by the profile: exfiltration is
     distributed over ~the last meter → record §1.1 reworded ("over the lower reach").
  3. (major) plane indexing not airtight + a stale "fo: boundary" comment → RESOLVED: planes 0
     and 20 proven identically zero (record §4); the deck comment fixed.
  4. (major) BC-change evidence not committed → RESOLVED: the two pfidb `y_upper` lines
     (SeepageFace vs FluxConst) quoted in record §4.
  5. (major) "inert in ParFlow 3.15, full stop" too broad → ACCEPTED: scope narrowed to "as
     configured here — lateral y-face patch, TFG box, our 3.15 container" (record §1.2 +
     README).
  6. (minor) fo_report printed a bare FAIL for the non-evaluable pipe gate → fixed (prints NOT
     EVALUABLE with the reason).
  7. (major) vely as a single observable → same resolution as #1 (the profile).
  8. (minor) generality fence → added to record §4 (one geometry/soil/length/storm/grid).
  9. (minor) plan/npz key naming stale → fixed above (`fo_mode`/`fo_closed`).
  10. (minor) README stronger than the evidence → softened + pointed at the bundle.

## 7. Arik follow-up (2026-07-07, commissioned): TRUE free drainage at the channel end — the
## outfall TOE DROP ("imagine empty space beyond the trench end")

**Intent (Arik, verbatim gist):** the PIDS feature should drain FREELY where it intersects the
hillslope boundary — as if the channel end opens into empty space. This is the configuration
most natural installations will use. **Implementation decision:** the boundary-condition route
is closed (the lateral SeepageFace is inert, §6 iter 2 + record §4), so the free end is built
GEOMETRICALLY: **`PF_TOE_DROP` [m] lowers the terrain of the LAST ROW by more than the trench
depth (default 0.35 m vs the 0.30 m trench)**. Under the terrain-following grid the trench's
last-row segment drops with its ground, so the upstream vessel's ENTIRE cross-section sits
above the dropped row's surface — water crossing the last interior face daylights onto ground
below the whole vessel and leaves overland down the steep drop row. That IS the cut-bank /
pipe-over-a-drop picture. (The pad validated the same mechanism at 0.06 m of drop; this is the
minimal one-row version sized to clear the full trench depth.)

Registered runs (4, clay, grid 48×20×16):

| run | config | storm | purpose + registered gate |
|---|---|---|---|
| fo6 | fo1 + toe drop 0.35 | 0.5 × 0.6 d | free drainage on the graded hillslope: CQ ≥ fo1's 0.515 m³ (lower exit head ⇒ more drive; expected band 0.8–2.5) AND the **drain-down signature**: vessel storage at t_end ≤ 0.3 × its max (the vessel EMPTIES through the outfall after rain stops — fo1's stayed full) |
| fo7 | toe drop + DEAD-FLAT valley (sy 0) | 0.5 × 0.3 d | **THE ungraded-pipe test, now evaluable** (a real open end exists): G-fo-pipe = CQ ≥ 2 × own S_drain, mound-driven axial flow |
| fo8 | baseline (no trench) + toe drop | 0.5 × 0.6 d | books + matrix-drainage context at the drop |
| fo9 | fo6 with setback 1 (trench stops one row short of the drop) | 0.5 × 0.6 d | negative control: unconnected outfall ⇒ CQ ≤ 0.1 × fo6 |

Mechanics + risks, registered: the toe row gets its own slope geometry (value −TOE_DROP/dy =
−1.75 at dy 0.2 — steep); the EDGE Manning books must use the TOE slope (the pad exit-row
lesson; npz saves `edge_sy`); the meter stays the last INTERIOR face (now = the outfall face:
flow INTO the dropped row); the toe row's initial condition sits 0.35 m lower (terrain-parallel
WT) — a small t=0 disequilibrium the fo8 baseline controls; kinematic overland on a 175 % slope
+ the TFG elevation step = solver-stiffness risk → ladder armed (ss20 → SMG), fallback = spread
the drop over the last TWO rows (registered amendment path, not silent). Books v2 + overfill +
stalled audits armed. Tag: `_toe{v:g}` (mirrored + test-pinned).

**Results (2026-07-07, first pass):**
- **fo6: CQ_toe = 2.834 m³ = 5.5 × the natural-daylight run (0.515) = 24.8 × storage — the
  open end transforms delivery** (books 0.11 %; CQ gate PASS). **The drain-down gate FAILS as
  registered (vessel ends at 74 % of max vs ≤ 30 %), with a clean attribution:** the
  registered gate assumed drainage into empty space with no re-supply, but the SATURATED clay
  matrix keeps re-feeding the vessel through its walls during the 0.3 d recession (the
  matrix-desorption drain pathway) — the vessel drains and refills simultaneously. The
  signature is present directionally (74 % < fo1's staying full); the ≤ 30 % number was
  mis-calibrated for a saturated-matrix host. Reported as FAIL, not reinterpreted; a longer
  recession would discriminate (candidate follow-up).
- **fo9 control: PASS decisively** — the trench stopping ONE ROW short of the outfall: CQ
  0.0063 = 0.002 × fo6 (gate ≤ 0.1×).
- **fo8 baseline+drop: books 0.91 %**, edge 3.456 ≈ the no-drop baseline (the drop row itself
  changes the catchment exit little).
- **fo7 (THE ungraded-pipe test) STALLED at ss5 mid-storm** (41/81 frames; audit caught it) —
  ss20 rerun per the ladder (stalled npz set aside). **ss20: CLEAN (81/81, books 0.26 %) —
  G-fo-pipe PASS at CQ_toe/S_drain = 12.64 (1.450 m³): mound-driven flow along a ZERO-grade
  channel to the open end. Arik's pipe hypothesis CONFIRMED** — no terrain grade needed at all
  when one end is open to drainage and the channel receives influx along its length.
- The demoted Darcy recon prints garbage percentages in the toe configuration (expected — the
  elevation step dominates; diagnostic column only, vely is the meter).

**Codex adversarial review of the toe-drop findings (2026-07-08): UPHELD WITH CAVEATS (7
findings); its top action — an fo7 axial profile + a two-row-drop sensitivity — supplied.**
Each verified before disposition:
1. (minor Q1) fo6 84 % interception aggressive but not impossible + a stale books COMMENT
   ("edge + face") → comment fixed to state the edge-only, unmetered-path-tripwire design.
2. (major Q2) toe-face vely not independently validated under the 0.35 m step → RESOLVED with
   TWO committed checks (record §5.1): (a) the fo6 toe-row LOCAL budget closes — influx 2.780 =
   row-19 storage 0.006 + pond 0 + down-drop overland export 2.774 (the metered flux passes
   through, doesn't accumulate/vanish); (b) fo6b = the SAME total drop over TWO rows (gentler
   0.875 step): CQ 2.753 vs fo6 2.834 = within 2.9 %, so the meter/mechanism are not
   step-profile artifacts.
3. (major Q3) fo7 = connected export, not proven axial conveyance → RESOLVED: the fo7 axial-flux
   PROFILE grows monotonically 0.59→5.64 m³/d; the toe face carries 5.64 while the last segment
   adds only 0.57 ⇒ **90 % of toe delivery was CONVEYED from upstream** (fo6: 88 %). This is
   long-range mound-driven conveyance; the stronger wording now has its evidence.
4. (major Q4) drain-down FAIL attribution under-supported (re-feed vs persistent-mound
   re-equilibration) → NARROWED: the vessel drains 100 %→75 % in the first 0.1 d then PLATEAUS
   at 74 % — both candidate mechanisms (matrix re-feed; upstream-mound re-equilibration) hold
   the vessel up and are consistent with the plateau; the record no longer asserts one, and
   registers the longer-recession discriminator as the follow-up.
5. (major Q5) books don't validate the 175 % Manning-row → SCOPED: the headline CQ_toe is the
   SUBSURFACE vely flux, INDEPENDENT of the edge Manning (which only enters the cross-check +
   lane attribution); fo6b's gentler step is the registered corroboration.
6. (minor Q6) full-width toe side effects + the doc mismatch → comment fixed; fo8 (baseline +
   drop) is the registered control for the non-trench IC/routing effects (edge ≈ no-drop).
7. (minor Q7) supersession overstates the mechanism → now backed by the §3 profile; §1.3
   annotation retained.
