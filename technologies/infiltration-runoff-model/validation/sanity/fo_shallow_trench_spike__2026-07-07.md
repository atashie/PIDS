# FO spike — BINDING RECORD (2026-07-07): shallow trench + free outlet at the hillslope toe

**What was asked (Arik):** (1) make the PIDS channel 0.3 m deep instead of full-column; (2) let
water flow freely out of the channel at the bottom of the hillslope; (3) test whether that
removes the pad construction's unrealistic 10 % outlet grade — "water can flow laterally even
along an ungraded pipe if one end is open to drainage and the other end is receiving influx."

**Registration + iteration log:** `docs/plans/2026-07-07-free-outlet-shallow-trench-spike.md`
(expectations + gates registered pre-run; two in-flight amendments logged pre-evaluation).
**Visual review page:** `validation/sanity/viz/fo_viz__2026-07-07.html` (gitignored; regenerate
with `parflow/cases/make_fo_viz.py`) — all 5 runs, water-budget time series + synchronized
top-down / mid-hillslope / toe-row animations.
Construction: the plain 3.0 × 4.0 m convergent tilted-V at 2 % down-valley grade,
terrain-following grid, trench 0.30 m wide × 0.30 m deep (grid-effective 0.25 × 0.3125 m)
along the full valley line, fill Ks 864 m/d, θ-measured drainable storage **S_drain = 0.116 m³**
(the shallow vessel sits entirely above the water table).

## 1. Verdict, in plain language

1. **Yes — the 10 % grade requirement is GONE.** On an ordinary 2 % hillslope, the shallow
   trench delivered **0.515 m³ through its last interior face = 4.46 × its own storage** (gate
   ≥ 2×). The water flows along the gravel axis as saturated Darcy flow and RESURFACES through
   the trench's own top **over the lower reach approaching the toe** (Codex-review refinement:
   the raw axial-flux profile in §5 shows intake over the upper ~2.8 m and distributed
   exfiltration over roughly the last meter — a gaining-then-daylighting conveyor, not a
   single-point outfall). The 4.46× figure is CONSERVATIVE: mid-slope conveyance peaks ~40 %
   higher (1.29 m³/d) than the toe-face reading, because exfiltration begins upstream of the
   meter. The pad's steep bank was a property of THAT outlet design (a buried daylight bank
   must sit below the vessel's water level), not of PIDS conveyance physics.
2. **No boundary-condition trickery is needed — or possible.** The closed-face twin (fo4) is
   IDENTICAL to the open-face run (fo1) to every printed digit — and the two runs genuinely
   used different boundary types (the generated run databases record `SeepageFace` vs
   `FluxConst`, quoted in §5): the exfiltration outlet carries the entire delivery either way.
   The "free-flow" SeepageFace boundary we registered is INERT **as configured here — on a
   lateral (y-face) patch of a terrain-following box in our ParFlow 3.15 container** (scope
   narrowed per Codex review; no claim about top-patch or other uses): in the dead-flat run,
   where it was the only conceivable exit, it exported exactly nothing (the books close at
   0.22 % with zero outflow — all rain sits in storage and pond).
3. **The ungraded-pipe hypothesis remains UNTESTED, not refuted** *(superseded same-day: §5's
   outfall toe drop supplies the real open end, and the hypothesis is CONFIRMED at 12.6 ×
   storage on a dead-flat channel).* The dead-flat run (fo2)
   delivered ~0 — but with the boundary inert and no terrain fall, that configuration has NO
   open end at all, so it cannot speak to "one end open to drainage." A genuine test needs a
   real outlet element at the toe (a locally lowered toe step — a one-row daylight drop — or a
   head-dependent sink). Registered as the natural follow-up if wanted.
4. **Delivery numbers in this construction come from the solver's own face fluxes only.** The
   two-point Darcy reconstruction — validated on the pad (≤ 0.6 %) — is unusable here: the
   axial pressure drop is ~1 mm while the fill conducts 864 m/d, so millimeter-level choices in
   the elevation term swing the reconstructed flux from +1.0 to −2.7 m³ (probe in the log).
   The pad's meter face had a large head drop; this one does not. vely is the meter.

## 2. Results (gates as registered/amended)

| run | config | outcome |
|---|---|---|
| fo1 | shallow, open face, 2 % | **CQ_toe 0.515 m³ = 4.46 × S_drain → G-fo-reach PASS**; t_fill 0.045 d; books 0.38 % |
| fo2 | fo1, dead-flat valley | CQ ≈ 0; zero export via the BC ⇒ **BC inert; G-fo-pipe NOT EVALUABLE** (no open end existed) |
| fo3 | baseline, open face | edge outflow 3.455 m³; books 0.96 %; no trench meter |
| fo4 | fo1, face CLOSED | **≡ fo1 (ratio 1.000)** — the BC is immaterial; natural toe daylight carries it |
| fo5 | fo1 at Ks 86.4 | ss5 STALL (low-K-fill class) → ss20 rerun; outcome below |

**fo5 (regime rung): CLEAN at ss20 (81/81, books 0.49 %) — CQ_toe 0.0623 m³, ratio
CQ(86.4)/CQ(864) = 0.121 ≤ 0.5 → G-fo-regime PASS.** A 10× less conductive fill delivers ~8×
less through the toe: the delivery scales with the fill's conductivity — the conveyance-regime
signature, reproduced on the natural-daylight construction.

Context numbers: fo1's toe delivery resurfaces and rejoins the overland books (trench-column
edge lane 2.98 m³ of the 3.34 m³ total edge outflow); the soil column saturates by storm end
(consumed 0.97–1.00 — the D1 behavior, expected on this clay hillslope).

## 3. What this changes

- **Construction guidance:** PIDS conveyance needs only (a) a resolved trench that reaches the
  surface at its downhill end and (b) terrain-following topography. No engineered pad, berm,
  spillway, or steep bank — the A2/A3 pad results stand as the validated METERED-outfall
  design, and this spike adds the simpler natural-daylight design with the conveyance verdict
  unchanged in kind.
- **Depth matters less than expected:** the 0.3 m trench (1/3 the volume, ~1/3 the cross-
  section of the full-column pad trench) still moves 4.5× its storage in one reference storm.
- **Solver note:** the low-K fill rung stalls at default substeps in this construction too —
  same class as the Phase-B loam hole; the ladder applies.

## 4. Verification bundle (Codex-review disposition, 2026-07-07 — the committed evidence)

Codex's adversarial pass (verdict UPHELD WITH CAVEATS; dispositions in the plan doc §6 iter 3)
asked for the raw evidence behind the three load-bearing inferences. All three checks ran
(`_fo_verify.py`, `_fo_verify_pfb.py`); outputs:

- **BC types actually used (fo1 vs fo4)** — from the generated run databases
  (`*_storm.pfidb`): fo1 `y_upper.BCPressure.Type = SeepageFace`; fo4 `y_upper.BCPressure.Type
  = FluxConst`. The twins genuinely differed; their bit-identical results are physics
  (exfiltration outlet), not a broken flag.
- **vely plane convention** — raw storm-phase vely PFB: dims (48, 21, 16) = NY+1 y-planes;
  **planes 0 and 20 identically zero** (the two domain boundaries), interior planes nonzero ⇒
  plane 19 is the face between cell rows 18 and 19, as the deck assumes. The meter reads a real
  interior solver flux.
- **Axial-flux profile (the conveyor test + the local budget), t = 0.45 d, trench columns:**
  face y=0.4 m: +0.23 m³/d → 1.0 m: +0.92 → 1.6 m: +1.21 → 2.2 m: +1.27 → 2.8 m: +1.29 →
  3.4 m: +1.25 → 3.8 m: +0.90. Rising limb = distributed INTAKE along the upper reach; falling
  limb = distributed EXFILTRATION over ~the last meter (vessel storage is flat after t_fill, so
  the face-to-face decrease IS the resurfacing flux: ~0.39 m³/d between y 2.8 and 3.8). This is
  the local (segment-wise) conservation account Codex asked for, from the solver's own fluxes.
- **Lane cross-check** — fo1's trench-column edge lane 2.978 m³ vs the baseline fo3's SAME
  columns 3.096 m³: deficit 0.118 ≈ the vessel's storage (0.116). Consistent with the
  conveyor+resurface account; NOT an independent constraint on the axial magnitude (surface
  and subsurface paths exit the same edge — stated honestly, per Codex #1).

**Generality fence (Codex #8):** everything above is one geometry (3×4 m, 48×20×16), one soil
(clay matrix), one trench length/width/depth, one storm (0.5 × 0.6 d), one grid. "2 % suffices"
is demonstrated HERE; grade/length/soil/storm scaling is unearned until swept.

## 5. Follow-up, same day (Arik-commissioned): the OUTFALL TOE DROP — true free drainage

Registration: plan doc §7. Implementation: `PF_TOE_DROP=0.35` lowers the last row's terrain by
more than the trench depth — under the terrain-following grid the upstream vessel's whole
cross-section stands above the dropped row's ground: the geometric "pipe end over empty space"
(the BC route being closed — record §1.2). Four runs, all books-clean, one ladder rerun:

| run | config | outcome |
|---|---|---|
| fo6 | free drainage, 2 % grade | **CQ_toe 2.834 m³ (ss5; re-run at ss20 during the FO-SS review = 2.838, 0.13 % — SUBSTEPS-invariant; the summary npz now holds the ss20 realization) = 5.5 × natural-daylight = 24.8 × storage** (books 0.11 %). Drain-down gate **FAIL as registered** (vessel ends at 74 % vs ≤ 30 %): the gate assumed drainage into empty space with no re-supply, but a saturated-matrix host holds the vessel up (matrix re-feed and/or persistent-upstream-mound re-equilibration — §5.1 does not separate them). Reported, not reinterpreted; longer recession = the discriminating follow-up |
| fo7 | free drainage, DEAD-FLAT valley (sy 0) | ss5 stall → **ss20 CLEAN: G-fo-pipe PASS, CQ_toe/S_drain = 12.64 (1.450 m³)** — mound-driven flow along a zero-grade channel to the open end. **The ungraded-pipe hypothesis is CONFIRMED** (this supersedes §1.3's "untested": with a real open end it is now tested and true) |
| fo8 | baseline + drop | books 0.91 %; catchment exit ≈ the no-drop baseline |
| fo9 | trench stops ONE ROW short of the outfall | **CQ 0.0063 = 0.002 × fo6 → control PASS** (one row of clay kills delivery ~500×) |

**What this adds to §1:** the free end is not just possible without the 10 % bank — it is the
strongest outlet tested (open toe ≫ natural daylight ≫ blocked), delivery needs NO terrain
grade at all when the end is open, and connectivity is binary (fo9). The demoted Darcy recon
prints meaningless percentages in the toe configuration (the elevation step dominates) —
diagnostic column only, vely is the meter, per §4. Fencing unchanged (§4): one geometry, one
soil, one storm.

### 5.1 Toe-drop verification bundle (Codex review 2026-07-08, UPHELD WITH CAVEATS — committed evidence)

- **Axial conveyance is real, not a near-toe hop (Codex Q3).** The raw solver-flux profile along
  the trench GROWS monotonically toward the open end: **fo7** (dead-flat) 0.59 → 1.49 → 2.38 →
  3.28 → 4.17 → 5.07 → 5.64 m³/d; **fo6** (2 %) 0.24 → 0.92 → 1.78 → 2.67 → 3.57 → 4.48 → 5.07.
  The toe face carries 5.64 (fo7) / 5.07 (fo6) while the LAST 0.6 m segment adds only ~0.57–0.59
  ⇒ **~90 % (fo7) / 88 % (fo6) of the toe delivery was conveyed from upstream** — long-range
  mound-driven pipe flow, exactly the ungraded-pipe mechanism.
- **The toe-face meter is locally conservative (Codex Q2).** fo6 row-19 budget over the storm:
  metered influx through the 18→19 face 2.780 m³ = row-19 vessel storage change 0.006 + row-19
  surface pond change 0.000 + down-drop overland export 2.774 (≥ 0). The metered flux passes
  through and leaves; it does not accumulate or vanish — an independent local check, not circular
  with the global books. The fo9 near-zero (0.002 ×) at the same face type is the false-positive
  anchor.
- **Metering is robust to the step profile (Codex Q2/Q5).** fo6b spreads the SAME 0.35 m total
  drop over TWO rows (gentler 0.875 slope vs the single-row 1.75) → **CQ_toe 2.753 m³ vs fo6's
  2.834 = within 2.9 %.** Halving the outfall slope barely moves delivery, so the result is not
  an artifact of the specific steep step; the face meter and the conveyance are geometry-robust.
- **Headline is Manning-independent (Codex Q5).** CQ_toe is the SUBSURFACE vely flux; the steep
  edge Manning (175 %) enters only the cross-check + lane attribution, never the delivery number.
- **Drain-down attribution narrowed (Codex Q4).** fo6's vessel falls 100 % → 75 % in the first
  0.1 d of recession then PLATEAUS at 74 %. Two mechanisms are consistent with that plateau —
  matrix re-feed through the walls, and re-equilibration with a persistent upstream mound — and
  the evidence does not separate them; a longer recession is the registered discriminator (§6).
  The gate FAIL stands as reported.

## 6. Open items
- The lateral-SeepageFace inertness is worth a note upstream (ParFlow issue/doc check) — not
  load-bearing for us now that natural daylighting is proven, but it cost an iteration.
