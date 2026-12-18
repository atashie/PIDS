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

**Written by the executing session (2026-12-18); accepted by the reviewer as drafted.**

Code, committed with this section before the first read run (`parflow/cases/`):
- `unitcascade.py`: the unit deck and the driver for Test A and Test B.
- The reader change in `unitcell_read.py`, with 4 new tests in `test_unitcell_read.py`.
- An optional output path in `unitcell_record.py`.
The cascade's marks code follows with the record.

### 9.1 From the reference archives, before any run: gross subsurface exchange across the planes between units

Planes x = 1 … 8 m (plane m lies between units m and m + 1). In L/m over the whole event: the sum over steps and layers of
|face flow| × dt, split into the parts toward +x and toward −x.

| Reference | Plane 1 | Plane 2 | Planes 3–7 | Plane 8 | Toward +x, every plane |
|---|---|---|---|---|---|
| strip_loam_long | 1.917 | 0.181 | 0.081–0.088 | 0.077 | 0.000 |
| strip_loam_short | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| strip_loam_two | 2.537 | 0.291 | 0.118–0.131 | 0.113 | 0.000 |
| strip_clay_short | 0.007 | 0.006 | 0.006 | 0.006 | 0.000 |
| strip_loam_long_r2 | 2.641 | 0.184 | 0.069–0.080 | 0.066 | 0.000 |

- **The gross exchange equals |net| on every plane.** Every face flow across every plane, at every layer and step, runs
  toward −x (upslope). So the net of 0.13 L/m hides no two-way exchange.
- **Plane 1 carries 1.9 to 2.6 L/m.** This is the end effect of unit 1, which has no run-on. Its effect on units 1 and 2 is
  of the order of the 2 % mark in the long storms (2 % of I is about 2.5 L/m in loam long).
- **Interior planes carry 0.07 to 0.13 L/m,** under the 0.5 L/m floor.

### 9.2 The reader's change (tested)

- `Layout(refine, n_units)`: 9 for the strip, 1 for a unit (16 × 48 cells; 32 × 96 at half size).
- `overland_faces(p_top, lay, inflow)`: the upslope surface face carries `inflow`. That is 0 for the strip, and the run-on
  rate for a fed unit. It enters cell 0's surface balance, so C, I and M count it, and plane 0's surface flow is the run-on.
- The run balance is rain + run-on − outflow − change of storage.
- `run_on_applied`: the run-on that ParFlow actually took in, step by step. It is computed from cell 0's soil-side intake
  (its storage change plus its subsurface outflow: ParFlow's own cell equation) minus what its surface balance supplies
  without run-on. The transfer gate uses this series, not the injected value.
- `read_run` reads a unit's ParFlow runs in order (§9.3) and takes the rain and run-on per step from them.
- **Regression:** with the change, `unitcell_record.py` regenerates the repeat-unit `record.json` byte for byte (sha256
  ba379f52…0c5e9a63, written to the scratchpad, not over the archive).

### 9.3 How the run-on enters ParFlow

- **Mechanism.** A fed unit is run as one ParFlow run per source step n, each started from the previous run's final
  pressure (the pond is carried in the top pressure).
  - Each run's top boundary is `OverlandFlowPFB`, a full-grid PFB whose top layer holds −rain on every cell and
    −(rain + Q_n / (dx dy)) on the first cell. Q_n is the source's volume rate over step n [m³/d per m], so Q_n dt_n is the
    volume the source passed on in that step.
  - `StopTime` = dt_n, and `InitialStep` = `MaxStep` = dt_n.
  - So the unit takes exactly the source's steps. Each source step's volume enters over exactly that step and at the same
    time level, because both are backward Euler with the flux at the step's end.
  - `BaseUnit` is 1e-9 d, because ParFlow requires `StopTime` and `DumpInterval` (−1) to be multiples of it to 1/20
    (`input_checks.c` 47–63).
- **Why not one run with a time-varying boundary.** ParFlow cannot follow a given step sequence: Growth stepping lands only
  on dump times and the stop time. A rate that changes inside a unit step would not keep each source step's volume.
- **Time resolution.** The source's own steps: the strip's steps for Test A; unit k's steps for unit k + 1 in Test B.
- **Where it enters, and why that is the strip's plane flux.**
  - In the strip, the surface water crossing the plane above unit k is the kinematic face flux into unit k's first cell.
    It equals the upslope cell's q at the step's end (ParFlow's upwinding, `overlandflow_eval.c` 138–154), and it enters
    that cell's surface balance as an inflow.
  - In the unit, the same volume enters the same cell's surface balance as an added top flux, at the same time level.
  - Under kinematic routing, the water passed on has no effect upslope. So closing the unit's upslope surface edge and
    adding the run-on reproduces the inflow exactly, given the same source series.
  - What is not reproduced is the subsurface exchange across the plane (§9.1), and the source's own state when the source
    is a closed unit (Test B).
- **The plane flow above unit 5 (Test A).** For every strip step n, Q_n dt_n = the strip's surface face flux at face
  x = 4 m at the end of step n, times dt_n. This is `M_surf[:, 4]` of the repeat-unit reader. The half-size Test A uses
  face 128 of `strip_loam_long_r2`.
- **Unit 9's outflow and every source in Test B:** the kinematic flux through the unit's downslope edge at each step's
  end, times dt. It equals ParFlow's `overlandsum` on the strip, where that was checked in the repeat-unit build.

### 9.4 Steps and ladder of a unit

- **Unit 1 of a cascade** (no run-on) is run as the strip was: one ParFlow run per phase, Growth stepping, dt_max 0.0025 d
  (0.00125 d in the half-step cascade), and the ladder 5 substeps PFMG, then 20 substeps PFMG, then 20 substeps SMG.
- **Fed units.** Rung 0 takes one step per source step, as in 9.3; ParFlow halves the step inside a run after a failed
  solve. Rung 1 starts each source step at dt_n / 20 and grows by 1.3 up to dt_n. Rung 2 is rung 1 with SMG.
- **On a stall:** a stalled rung restarts the unit from t = 0 at the next rung, in a fresh subdirectory. A unit that stalls
  through the ladder stops its cascade (§6 rule 1).
- **This differs from "the same ladder as the strip" for fed units:** their first rung uses the source's steps rather than
  5 substeps. That follows from the mechanism and needs your acceptance.
- **The largest step** of a fed unit is the source's, which is never above dt_max.
- **Consequence for the reading rule:** Test A's unit takes the strip's own steps, so the step confound of §4's reading
  rule is absent from A. B's fed units take unit 1's steps, which differ from the strip's.
- **Caps:** a cascade has 1 h in total, over all units and rungs. A Test A run has 10 min.

### 9.5 Gates and comparisons as computed

- **Unit balance:** rain + run-on − outflow − change of storage (all cells plus pond), cumulative at every step, within
  0.1 % of the cumulative rain + run-on.
- **Transfer:** per source step, the cumulative `run_on_applied` of the receiving unit against the cumulative volume of the
  source. It must be within 0.5 L/m at every source step and within 0.1 % at every reading time.
- **Cascade balance:** rain on the nine units − unit 9's outflow − the change of storage of all nine, within 0.1 % of rain.
- **Series:** compared at the strip's dump times, with the unit's series interpolated linearly. Test A's unit has the
  strip's times, so no interpolation is needed there.
- **Outflow timing:**
  - the peak rate = the largest step-mean outflow rate;
  - the times at 10, 50 and 90 % of the strip's final cumulative outflow, by linear interpolation of each cumulative series.
- **Everything else** uses the repeat-unit meters, with the 2 % / 0.5 L/m rule of §4.

### 9.6 Smoke runs (all in `~/parflow-runs/unitcascade/smoke/`; none read for any mark)

| Run | What | Looked at |
|---|---|---|
| smoke1_free | a loam unit, no run-on, 0.05 + 0.05 d | the one-unit deck runs |
| smoke2_fed | a fed unit, constant run-on | failed: the flux PFB needs its `.dist` (fixed) |
| smoke3_fed | a fed unit, Q 0.5 m³/d per m for 20 steps of 0.0025 d | one step per source step; 25.000 L in as injected; cell 0 closure 8e-9 m³; balance 0.00007 % |
| smoke4_A120 | Test A form, the first 120 strip steps | failed: `BaseUnit` against `DumpInterval` −1 (fixed: 1e-9) |
| smoke4b_A120 | the same, rerun | the strip's 120 steps taken exactly; transfer gap 3e-15 L/m; cell 0 closure 5e-9 m³; 13 s |
| smoke5_B2, smoke5b_B2 | unit 1 then unit 2, loam 0.3 + 0.05 d | failed (a name defined too late; then `BaseUnit`) |
| smoke5c_B2 | the same, rerun | unit 2 takes unit 1's 146 steps; run-on applied against injected within 3.6e-6 L/m; balance 0.0006 % |
| smoke6_A40_r2, smoke6b_A40_r2 | Test A form at half size, 40 steps | the first failed on `BaseUnit`; then 40 steps exactly, 5 s |
| smoke/B_loam_long | the committed cascade path (`unitcascade.py B`), loam, storm shortened to 0.15 + 0.05 d | nine units completed in 73 s; units 2–9 took 86 steps each |

- **Cost:** about 0.11 s per ParFlow restart on the registered mesh and 0.125 s at half size. A long-storm fed unit takes
  about 40 s, and a long-storm cascade about 6 min. Both are well inside the caps.
- **What was not looked at:** no smoke run was compared with any unit of the strip. The smoke outputs were checked only
  for steps, transfer, closure and balance.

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
