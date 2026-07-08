# Free-drainage soil/storm battery — does conveyance generalize? (Arik-commissioned, 2026-07-08)

**Status:** registered BEFORE runs (standing rule 1). **Construction:** the review-hardened
free-drainage outfall (FO spike record §5 / plan §7): shallow trench (0.30 m deep) along the
valley line of the convergent tilted-V, terrain-following grid, 2 % down-valley grade, fill
Ks 864 m/d, and the outfall TOE DROP (`PF_TOE_DROP=0.35` — the last row falls below the trench
depth so the vessel daylights into empty space). This is the setup Arik flagged as most
representative of real installations. **Question:** the conveyance regime (delivery ≫ storage)
was established for ONE soil (clay) under ONE storm (0.5 m/d × 0.6 d). Does it hold across soils
and storm patterns, and where does it change character?

## 1. The matrix — 2 soils × 3 storms (+ competition baselines)

Storms (all on the fo6 construction): **ref** 0.5 m/d × 0.6 d (0.30 m depth), **burst**
2.0 m/d × 0.15 d (**same 0.30 m depth, 4× intensity** — isolates rate from volume), **long**
0.5 m/d × 1.2 d (0.60 m depth, 2× volume). Soils: **clay** (matrix Ks 0.148) and **loam**
(matrix Ks 0.25 = 1.7× more permeable). Fill Ks fixed at 864.

| cell | tag basis | status |
|---|---|---|
| clay · ref | `clay_feat…_fo_toe0.35_sd0.6` | BANKED (fo6: CQ 2.834, S_drain 0.114, 24.8×) |
| clay · burst | `…sd0.15_rr2` | new |
| clay · long | `…sd1.2` | new |
| loam · ref | `loam_feat…_fo_toe0.35_sd0.6` | new |
| loam · burst | `…sd0.15_rr2` | new |
| loam · long | `…sd1.2` | new |
| clay · ref BASE | `clay_base…_fo_toe0.35_sd0.6` | BANKED (fo8) — competition proxy |
| loam · ref BASE | `loam_base…_fo_toe0.35_sd0.6` | new — competition proxy |

**New runs: 6** (5 feature + 1 baseline). All new runs pre-arm SUBSTEPS 20 (the validated
answer-invariant lever; loam + intense storms are the stall-prone class — pre-arming avoids the
stall→rerun churn; fo6/fo8 stay at their banked ss5). Delivery CQ = solver-native `vely` at the
last interior (outfall) face over the trench columns (the review-established meter; the Darcy
reconstruction is demoted here). S_drain θ-measured per run. Books v2 (edge-only identity, the
unmetered-path tripwire) + overfill + stalled/phase-boundary audits armed on every run.

## 2. Registered expectations + gates

Physical picture: the trench intercepts convergent surface flow, conveys it along the saturated
gravel to the open toe, at a rate ≈ min(supply reaching the trench, gravel conveyance capacity
Ks·A·gradient). Delivery is thus SUPPLY-limited (how much stream the catchment delivers to the
trench line) OR CAPACITY-limited (how fast the gravel can move it out), whichever binds.

- **G-ss-regime (PRIMARY, per cell):** CQ ≥ 2 × the cell's OWN θ-measured S_drain. PASS ⇒ the
  conveyance regime is REACHED for that soil/storm — the venture-relevant generalization. Failure
  in any cell is the finding (that soil/storm is storage- or supply-starved, not conveyance).
- **G-ss-competition (loam vs clay, reference storm):** predict CQ(loam·ref) < CQ(clay·ref) —
  the more permeable loam matrix absorbs more of the storm before it reaches the trench line, so
  less supply. Supply proxy: the baseline toe-edge outflow, predict loam-base < clay-base.
  Register the ORDERING, not a number (loam also re-feeds the vessel from its wetter matrix — the
  net magnitude is genuinely uncertain).
- **G-ss-intensity (burst vs ref, per soil, SAME depth):** predict CQ(burst) < CQ(ref) — the 4×
  rate exceeds the trench's conveyance rate for part of the burst, so a larger share sheets
  straight overland (the Phase-B throughput-cap analog; the free toe raises the capacity but does
  not make it infinite). Attribution audit: vessel fill time (a burst fills faster) + whether the
  vessel saturates before the storm ends.
- **G-ss-duration (long vs ref, per soil, 2× volume):** predict CQ(long) > CQ(ref) — once the
  vessel fills, delivery runs at its plateau rate for the full storm; a 2× storm ≈ ref delivery +
  plateau × the extra 0.6 d. Register CQ(long) > CQ(ref) AND fill-then-plateau persistence.

**Falsification reading:** if loam FAILS G-ss-regime, conveyance does NOT generalize to permeable
soils on this construction (the venture claim narrows to low-permeability hosts — a real result,
reported). If burst ≥ ref (no intensity cap), the free toe has effectively unbounded capacity at
these scales (also a real result). Every stall = solver ledger (ss20 pre-armed → SMG → envelope
finding, reported not hidden); every deviation logged in §3.

## 3b. Sand extension (Arik 2026-07-08) — the registered NULL prediction

Extend to a third, coarse soil (**sand**, Carsel-Parrish: θr 0.045, θs 0.43, α 14.5, n 2.68,
**Ks 7.128 m/d** — the fill's grain shape at realistic sand conductivity). Runs: sand ×
{ref, burst, long} + sand baseline (4 new). **Arik's pre-stated expectation: a NULL result —
the feature has no impact.** Registered mechanism + falsifiable prediction: sand's infiltration
capacity (Ks 7.13 m/d) is 14× the reference rain (0.5) and 3.5× the burst (2.0), so **no water
ponds and nothing routes overland to the trench line** — the trench cannot saturate, so it
cannot convey. **Predict G-ss-regime NOT REACHED in every sand cell (CQ < 2× storage, in
practice CQ ≈ 0);** the baseline runoff ≈ 0 (rain ≈ soil storage gain). **Falsification:** if any
sand cell reaches the regime, the null is wrong and the mechanism (surface supply) is
incomplete — reported. Same construction, ss20 pre-armed, all audits armed.

**RESULT (2026-07-08): NULL REFUTED, mechanism = a domain limitation (record §6b).** All 3 sand
cells REACHED the regime (11–35× storage; CQ 1.26 ref, −56 % vs clay) — sand is weaker but still
conveys. Reason: the shallow water table (0.35 m) makes the sand profile SATURATE during the
storm (mean S 0.535→1.000) and reject rain as SATURATION-excess (baseline 1.41 m³ runoff), which
the trench intercepts. The infiltration-excess null Arik expected needs a deep water table — not
testable in this unit cell (same B0 box-limit). Honest verdict: conveyance generalizes to sand
IN THIS DOMAIN; the field-scale sand null is domain-masked, a deeper-column follow-up.

**First pass (2026-07-08): the conveyance regime GENERALIZES across both soils and all storms;
every registered comparison holds.**

- **G-ss-regime REACHED in every completing cell** — CQ/S_drain: clay {ref 24.9, burst 23.2,
  long 51.4}, loam {ref 21.8, burst 21.3}. Delivery dwarfs storage everywhere; the conveyance
  regime is NOT a clay/reference peculiarity.
- **G-ss-competition PASS:** loam·ref CQ 2.483 < clay·ref 2.834, and the baseline supply proxy
  (toe-edge outflow) loam 2.983 < clay 3.456 — the more permeable loam soaks up more of the
  storm before it reaches the trench line, so less is delivered. Directionally exactly as
  registered; the effect is modest (~12 %), because the free toe keeps the trench draining.
- **G-ss-intensity PASS both soils:** the same-depth 4×-intensity burst delivers slightly LESS
  than the reference (clay 2.685 < 2.834; loam 2.464 < 2.483). Attribution as registered: the
  burst fills the vessel almost instantly (t_fill 0.011–0.019 d vs 0.06–0.15) and it saturates
  (vessel_s_end 1.00), so the excess rate sheets straight overland — the trench conveys at its
  rate, the burst outruns it. The effect is SMALL (≤ 5 %): the free-draining toe gives the
  trench enough conveyance rate that even a 4× burst is nearly fully intercepted.
- **G-ss-duration PASS (clay):** the 2×-volume long storm delivers 5.867 m³ ≈ 2.07 × the
  reference — delivery persists at plateau for the whole storm, so double the storm ≈ double the
  delivery. (loam·long below.)
- **Books:** both BURST runs show end-closure 1.71 %/1.75 % but the LEAK DISCRIMINATOR (late
  drift) is flat at 0.0025 %/0.0012 % — the documented one-time rain-off frozen-trapezoid jump,
  larger here because the burst's high edge rate makes a bigger single-dump jump (the Phase-B D3
  class). Benign; the binding books evidence is the flat drift.
- **loam·long STALLED at ss20** (46/81 frames, books 49.75 %) → **SMG rung CLEAN** (81/81,
  books 0.17 %): CQ 5.511 = 48.3 × storage = 2.22 × its reference — regime + duration PASS.
  The one cell needing the second solver rung. **Every cell now complete; all gates PASS.**
  Binding record: `validation/sanity/fo_soil_storm_battery__2026-07-08.md`.
