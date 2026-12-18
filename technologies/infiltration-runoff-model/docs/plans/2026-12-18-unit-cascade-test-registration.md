# Registration: the unit-cascade test (2026-12-18)

**Authority:** Arik, 2026-12-18: "Yes proceed as suggested", on the reviewer's proposal after the repeat-unit record
(`validation/sanity/unitcell_test__2026-12-18.md`, 4554a70). **Written by:** the reviewer (pids-5d).
**Built and run by:** the executing session (pids-03). **Gate:** the reviewer accepts the build addendum (§9) before
any run that is read, and the record after. **Revised before any build** on an independent Codex read (§10), which
did not approve the first draft.

A bounded test. It builds no closure for a coarse host and chooses no architecture.

## 1. Question

Can a strip of channels be computed as a chain of single closed units, each solved alone and joined only by the surface
water it passes downslope?

Why it is asked: in the repeat-unit test the interior units agreed within 0.3 %, and the subsurface flow across the
planes between units was 0.13 L/m or less (record §4, Q1). Those runs are indications only (their mesh gate failed).

**Prediction, stated now:** inside every mark. The surface part is sound: the routing is kinematic, so water passed on
has no effect upslope, and run-on added to a unit's first cell is the same term as the strip's plane flow. The
subsurface part is not established: 0.13 L/m is a net, signed flow summed over layers and time, so it does not bound
the gross exchange across a plane or its effect on the observables, and pressure-driven flow between units remains
possible with level layers. The test is a check of that, of how errors add up down the chain, and of the cost per unit.

Rung advanced: none. Stated reason: it tests the cheapest form in which the repeat-unit result could be used.

## 2. Constructions (ParFlow 3.15.0, the repeat-unit build of 9b6d13b unless said)

- **Reference:** the STRIP runs already in `~/parflow-runs/unitcell/` (nine units, 144 x 48, tolerance 1e-8), not rerun:
  `strip_loam_long`, `strip_loam_short`, `strip_loam_two`, `strip_clay_short`, and `strip_loam_long_r2` (half cell size).
- **UNIT:** one unit of the strip alone: 1 m, soil 0.375 m, channel 0.25 m, soil 0.375 m; 16 x 48 cells (32 x 96 at half
  size); all subsurface faces closed; the same soils, fill, level subsurface, initial state, rain, routing slope,
  solver, tolerance 1e-8, largest step and ladder as the strip. Its downslope edge is the kinematic outlet.
  Its upslope edge receives **run-on**: a given volume rate in time, added to the surface of its first cell.
- **Test A (replay):** UNIT for position 5, with the run-on taken from the reference: the surface flow through the
  plane above unit 5. It isolates the effect of closing the unit's sides.
- **Test B (cascade):** nine UNITs in order. Unit 1 has no run-on. Each next unit's run-on is the outflow of the unit
  solved before it. Nothing from the reference enters. It is compared with all nine units of the strip, the end units
  included (the strip's ends are closed in the same way).

Cases: loam long, loam short, loam two-storm, clay short (the four STRIP cases that completed at 1e-8), each for A and B;
loam long at half cell size for A and B, against `strip_loam_long_r2`; and loam long at half the largest step for B.
Clay long and clay two-storm are not run. That is 5 + 36 + 9 + 9 = 59 unit runs. Each cascade is capped at 1 h of wall time in total; each Test A run at 10 min.

## 3. Observables

Per unit and reading time (the end of each rain period and the end of the event), with the repeat-unit meters, extended
only to count run-on as an inflow (the change is listed in §9 and tested): C, I, gross outward X, net X, in L/m; the fill's water S_f as a series; the surface water passed on, as a
cumulative volume and as a rate series; each run's water balance. For the cascade also the outflow of unit 9.
From the reference archives, read before any run: the gross subsurface exchange across each plane between units
(the sum of absolute face flows over layers and steps), beside the net.

## 4. Marks and decision rules (fixed now)

A difference counts as agreement if it is within 2 % **or** under 0.5 L/m (the strip's own interior units differ by up
to 0.36 L/m). The 3 L/m floor of the repeat-unit test is not used: it would pass almost any error in the short storms.
Series are compared at the strip's dump times, the unit's series interpolated linearly to them.

| Part | Reading | Mark | What each outcome means |
|---|---|---|---|
| Gate | Each unit run's water balance, with the run-on counted as input | within 0.1 % of rain plus run-on | A run outside is not read |
| Gate | Transfer: the cumulative run-on a unit receives against the cumulative volume its source passed on, at every step of the source | within 0.5 L/m at every step, and within 0.1 % at every reading time | Otherwise the injection is corrected first (a tooling failure) |
| Gate | The whole cascade: rain on nine units, minus unit 9's outflow, minus the change of storage of all nine | within 0.1 % of rain | A cascade outside is not read |
| A | C, I, gross outward X, net X of the unit against the strip's unit 5, at every reading time | each within 2 % or 0.5 L/m | Outside: the closed unit under the strip's own run-on differs from the strip's unit, by the amount reported |
| A, B | S_f series of each unit against the strip's same unit | largest difference 1.5 L/m (5 % of the full store) | as above; per unit for B |
| B | The same four quantities, each of the nine units against the strip's same unit, at every reading time | each within 2 % or 0.5 L/m | Reported per unit. A difference that grows with position is reported as such |
| B | Outflow of unit 9 against the strip's: cumulative at every reading time; the peak rate; the times at which the cumulative outflow reaches 10, 50 and 90 % of the strip's final value | within 2 % or 0.5 L/m; within 5 %; within 0.005 d | The chain's error at the field edge. Not read for a case whose strip outflow is under 0.5 L/m |
| B, half step | Loam long: the cascade's nine units against the cascade at the registered step | the B marks | Whether the chain's answer depends on the step |
| A and B, half size | The same marks, against the half-size strip | the same | Whether the agreement depends on the mesh |
| Cost | Wall time and steps of each unit run and each cascade, beside the strip's | none | Reported |

**Reading.** "The chain reproduces the strip" is said for a case only if every A and B mark of that case holds. If B
fails, the cause is not assigned by this test: A covers one unit under the strip's forcing, and the unit and the strip
take different time steps. Loam short passes no surface water between units, so it tests the closed sides only.
Every statement carries the limits of §5.

## 5. What this test cannot show

- It compares two computations on the same mesh. The repeat-unit test's mesh dependence (the split between the soil
  surface and the channel's top) is shared by both and is not tested here.
- A level subsurface: no slope-driven subsurface flow between units. On a real slope that flow exists.
- A chain is as costly as the strip unless units can be reused; reuse of one unit's solution for many is not tested.
- 2-D: nothing along the channel. No lone drywell or trench. One antecedent state. Clay only in the short storm.
- A pass is largely expected from the construction (§1). It supports the chain as a way to compute this strip; it is
  not a validation of any field model.

## 6. Stop rules

1. A unit run that stalls through the ladder is a result; its cascade stops there and is reported to that unit.
2. No run past its cap, no added construction or case without the reviewer; anything over 1 h goes to Arik.
3. Marks are not changed after a read run. A tooling failure is fixed, logged in one line and rerun.

## 7. Cost budget

Build and smoke: half a day. Runs: minutes on the registered mesh by the strip's measured times (35 s for nine units);
the half-size cascade perhaps 10 min. Record: half a day.

## 8. Conduct

As in the repeat-unit registration §8. Runs go to `~/parflow-runs/unitcascade/`. The reference archives are read, not changed.

## 9. Build addendum (the executing session writes it here; the reviewer accepts it before any read run)

To be fixed in it: the reader's change to count run-on, and its tests; how the run-on is put into ParFlow as a series (the mechanism, its time resolution, and how a rate
series recorded on one run's steps is applied on another run's steps while keeping the volume of every source step); where it enters (the
first cell's surface) and why that is the same as the strip's plane flux under kinematic routing; how the reference's
plane flow above unit 5 is taken; the smoke runs and what was looked at in them.

## 10. Independent read (Codex, 2026-12-18, read-only, on the first draft)

Codex did not approve the draft. Each point was checked by the reviewer before the page was changed.

| Codex finding | Action |
|---|---|
| 0.13 L/m is a net signed flow; it does not bound gross exchange or pressure-driven coupling between units | §1's prediction reworded; gross exchange across the planes added to §3 |
| The surface equivalence holds; the whole-unit equivalence is not established | Said in §1 |
| The injection must keep the volume of each source step and its timing; the reader as built sets inflow to zero | Transfer gate tightened to every source step; the reader's change required in §3 and §9 |
| "A holds and B fails" does not clear the closed sides | Reading rule replaced: the cause is not assigned |
| The 3 L/m floor passes almost any error in the short storms; no storage mark for B; no A at half size; timing unmarked | Floor set to 0.5 L/m; storage mark for A and B; A at half size; three timing marks; alignment rule |
| Missing controls: step refinement, whole-cascade balance, transfer check | Half-step cascade, cascade balance gate and per-step transfer gate added. A matched-step comparison was not added; the confound is stated in the reading rule |
| Expected success does not make the test worthless, and it shows neither a reusable closure nor field validity | Already in §5 |
