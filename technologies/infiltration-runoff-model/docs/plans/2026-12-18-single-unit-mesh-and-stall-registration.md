# Registration: one unit, its mesh and its stalls (2026-12-18)

**Authority:** Arik, 2026-12-18: "Mesh convergence and clay stall first", on the reviewer's recommendation after the
unit-cascade record (`validation/sanity/unitcascade_test__2026-12-18.md`, e7a05e4). **Written by:** the reviewer
(pids-5d). **Built and run by:** the executing session (pids-03). **Gate:** the reviewer accepts the build addendum (§9)
before any run that is read, and the record after. **Revised before any build** on an independent Codex read (§10),
which did not approve the first draft.

A bounded test of the reference computation for one unit. It builds no closure and chooses no architecture.

## 1. Questions

The cascade record showed that a strip can be computed unit by unit. Two defects of the unit's own computation remain
from the repeat-unit record (`validation/sanity/unitcell_test__2026-12-18.md`):

- **S (stalls).** Why does ParFlow stop in clay (long and two-storm events, with and without channels)? Does any
  setting of ParFlow 3.15.0 complete these runs with the water balance intact and the answers unchanged?
- **M (mesh).** At what mesh do the unit's quantities stop moving? At half cell size, channel intake C rose 5 %, soil
  infiltration I fell 6 to 11 %, and the exchange X from fill to soil rose 6 %, while the total C + I moved 0.05 %.

**Three facts found while this page was reviewed (§10), each checked by the reviewer in the files:**

1. **The deck never had Krylov restarts.** It writes `Solver.Linear.MaxRestart = 2`; ParFlow reads
   `Solver.Linear.MaxRestarts` (`kinsol_nonlin_solver.c` 792) and defaults to none. Every run of the repeat-unit and
   cascade records, and the decks they copied, ran with one Krylov cycle of 20. No recorded number changes; the
   solver was weaker than the deck's author meant.
2. **The 1 h cap did not stop ParFlow.** `strip_loam_long_r4` was recorded as capped at 00:30 with no logged step
   (the log was not yet flushed), but its ParFlow went on to 01:23, 6,769 s, and finished the storm phase (0.6 d, 446
   accepted solves). So the quarter-size loam strip is slow, not stuck; stop rule 2 of the repeat-unit registration
   was broken without anyone knowing; and runs launched after 00:30 shared the machine with it.
3. **Bundled KINSOL's labels and return paths differ.** Return 4 is labelled a line-search failure but is returned when
   the iteration limit is reached (`kinsol.c`, `KINStop`); the quarter-size loam run's code-4 exits are all at 200
   iterations (Codex's count, to be confirmed in S2).

**What is said in advance.**
- M: one mechanism is known, as a hypothesis and not a law. The surface water couples to the fill at the centre of the
  fill's top cell, so the fill's base head at which its top cell saturates is D − dz/2 (0.281, 0.297, 0.305, 0.309 m on
  the four levels, against D = 0.3125 m). This may add an error of first order in dz to C and X. It is not a ceiling
  (a pond adds head), and it does not by itself predict the size or the order of the change in C, I or X, which
  integrate a non-linear exchange over the event. The test measures the relation; it predicts none.
- S: no cause is claimed. Codex read the last accepted states: in the featureless clay strip 40 unsaturated layers
  still separate the wet top from the saturated base, and at the channel strip's recession stall no surface cell is
  ponded. So a saturated column under a pond is not the cause in those two states.

Rung advanced: none. Stated reason: a unit whose split is mesh-defined, or that cannot run in clay, is no reference
for a design tool.

## 2. Constructions (ParFlow 3.15.0; the unit of `parflow/cases/unitcascade.py` unless said)

- **UNIT:** one unit, 1 m: soil 0.375 m, channel 0.25 m wide and 0.3125 m deep, soil 0.375 m; 3 m deep; every
  subsurface face closed; level subsurface; slope 0.02 in the surface routing; downslope edge the kinematic outlet;
  water table 0.35 m above the base; the soils, fill, rain rate and storms of the repeat-unit registration.
- **UNIT-0:** the same without the channel. It is a no-channel baseline, not a strict 1-D problem (it has routing).
- **Forcing, two forms.** *Unfed:* rain only. *Fed:* rain plus a run-on of 0.25 m³/d per metre of channel during every
  rain period, zero otherwise. It is a given discharge through the upslope surface edge, put on the first cell as
  Q / (dx dy) so that its volume is the same on every mesh; the reader checks the volume taken in. The value is of the
  order of the surface flow that reached unit 5 of the loam long strip; it is not that series. Being constant within a
  phase, it goes in as one top-flux file per phase, one ParFlow run per phase.
- **Mesh levels (rx, rz):** cell size 0.0625 m / rx across and 0.0625 m / rz in depth. (1, 1) is the registered mesh
  (16 × 48 cells). Every level keeps the channel's walls and base on cell faces.
- **Baselines.** *B0:* the deck as run so far (no restarts). *B1:* the deck as meant (`MaxRestarts` 2). Otherwise the
  registered block: tolerance 1e-8, largest step 0.0025 d, the three-rung ladder.

### Part T: tooling, before anything else

The cap must stop ParFlow. The driver is fixed so that at the cap no ParFlow process of the run is left, with a test
and a smoke run that shows it. pids-03 lists which earlier runs overlapped the orphaned run (00:30 to 01:23 on
2026-12-18) and adds a dated correction to the repeat-unit record: the row of `strip_loam_long_r4`, the wall times
of the overlapped runs, and the restart key. The storm-phase output the orphaned run left is read as found data,
labelled as such, beside the mesh table of that record; it is not a registered run.

### Part S: the clay stalls (all at (1, 1), each run capped at 10 min; part S capped at 3 h in total)

- **S1, reproduce on one unit,** under B0 and under B1: clay long UNIT unfed, UNIT fed, UNIT-0 unfed; clay two-storm
  UNIT fed. A case that completes is reported as such. If B1 completes all four, B1 is the first accepted candidate
  and goes to S4.
- **S2, describe each stall,** from S1's files and the stalled strips in `~/parflow-runs/unitcell/` (no new run):
  the time; the step history; for the failed solves, the return path and the iteration count (from the executed code,
  not the label), the linear iterations, and the norm KINSOL tests (a scaled maximum norm with unit scales, so
  absolute; the logged `fnorm` is an L2 norm and is not the test); and the state at the last *accepted* step (taken
  from the solver's status; ParFlow can dump a failed iterate): pond depth per surface cell, saturated extent, the
  cells nearest saturation. Signs looked for, none assumed:
  - *the linear solve:* failed solves with the Krylov cycle exhausted and no restart;
  - *the relative-permeability derivative,* which is singular at saturation for van Genuchten n < 2 (clay 1.25,
    loam 1.56): failures while cells cross saturation;
  - *a switch at the surface* (the overland term at zero depth): failures where a pond comes or goes;
  - *the iteration limit:* exits at 200 iterations.
- **S3, candidates,** each one change from B1, from t = 0, on each S1 case that stalled under B1, in this order.
  pids-03 confirms each key and value against the 3.15.0 source in §9 and drops, by name, any that is invalid.
  1. `Solver.Nonlinear.MaxIter` 200 → 600.
  2. Krylov dimension 50 with `MaxRestarts` 5.
  3. `Solver.Linear.Preconditioner.PCMatrixType` `FullJacobian`.
  4. `EtaValue` 1e-5.
  5. `EtaChoice` Walker1.
  6. Largest step 0.000625 d.
  7. First step of each phase dt_max / 320.
  8. `MaxConvergenceFailures` 3 → 6 (10 draws ParFlow's own warning on time accuracy), `MinStep` lowered to match.
  9. Tolerance 1e-7 (the balance gate unchanged).
  10. `UseJacobian` False, with the finite-difference setting named in §9.
  11. Globalization `InexactNewton`.
  12. Relative permeability from a table (`NumSamplePoints`, `MinPressureHead`, `InterpolationMethod` Spline; values
      in §9). This is a constitutive approximation, not solver tuning: eligible only if doubling the sample points
      leaves the answers inside S4's mark.
  13. *Diagnostic only:* `OverlandKinematic` on the unfed cases (it takes no flux file).
  14. *Diagnostic only:* specific storage 1e-4 per m. It changes the problem and identifies no cause alone.
  Then at most two combinations of candidates that each helped, named in a one-line note before they run.
- **S4, acceptance.** A setting is accepted only if all hold:
  (a) it completes all four S1 cases on the first rung, each inside the balance gate;
  (b) regression on runs that complete without it, against B0: loam long UNIT fed at (1, 1) and (2, 2), and clay short
      UNIT unfed: C, I, gross outward X, net X and outflow at every reading time within 0.5 % or 0.1 L/m, and the
      S_f series within 0.1 L/m throughout;
  (c) on clay long UNIT fed with the setting, half the largest step and tolerance 1e-9 each change those quantities
      by no more than 2 % or 0.5 L/m;
  (d) the nine-unit clay long strip completes with it inside the balance gate (one run, 1 h cap). Without (d) the
      setting is reported as rescuing the single unit only.
  If several are accepted, the earliest in the list is used. If none is, that is the finding. No in-house solver and
  no ParFlow source change is started under this registration.

### Part M: the mesh (after part S is reported; with the accepted setting if there is one, else B1; the same on every level)

Loam, long storm, unless said. Run in this order; 10 h of the package's run time is kept for the first two rows.

| Order | Series | Construction | Levels (rx, rz) | Runs |
|---|---|---|---|---|
| 1 | Diagonal | UNIT fed | (1, 1), (2, 2), (4, 4), (8, 8) | 4 |
| 2 | Step and tolerance checks | UNIT fed at half the largest step; UNIT fed at tolerance 1e-9 | (2, 2) and (4, 4) | 4 |
| 3 | Diagonal, unfed | UNIT unfed | (1, 1), (2, 2), (4, 4), (8, 8) | 4 |
| 4 | Depth only | UNIT fed | (1, 2), (1, 4), (1, 8) | 3 |
| 5 | Across only | UNIT fed | (2, 1), (4, 1), (8, 1) | 3 |
| 6 | No channel | UNIT-0 unfed | (1, 1), (1, 2), (1, 4), (1, 8) | 4 |
| 7 | Graded | UNIT fed, and a no-rain run | (1, 1) with the top 0.0625 m in thin layers, the top one no thicker than 0.0078 m | 2 |
| 8 | Two-storm | UNIT fed | (1, 1), (2, 2), (4, 4) | 3 |
| 9 | Clay (only if part S accepts a setting) | UNIT fed and unfed, clay long | (1, 1), (2, 2), (4, 4) | 6 |

Variable dz works with the level grid in 3.15.0 (Codex, from the source and the bundled test
`richards_box_proctest_vardz.py`). §9 must show for the graded deck: the physical depth and the fill's depth, the
material of every cell (from ParFlow's own dumped fields), cell volumes and face areas as the reader uses them, the
hydrostatic start, and the reader's base-head rule with the local dz.

## 3. Observables

With the repeat-unit meters (`unitcell_read.py`, one unit), at the end of each rain period and the end of the event:

- C, I, gross outward X, net X, C + I, cumulative outflow, in L/m; S_f as a series and its largest value; the time at
  which S_f first reaches 28.57 L/m (95 % of the nominal store of 30.08 L/m that the earlier marks use; the fill's
  whole pore volume is 33.59 L/m); the largest ψ_b; the fill's top-cell pressure beside ψ_b as series.
- **Where the infiltration enters:** cumulative I in 16 bins of 0.0625 m across the unit (the registered cells), on
  every level, and the first cell alone.
- **Where the water is:** the change of soil water in three fixed regions that every level resolves: beside the
  channel above its base level (upslope side, downslope side), and below the base level.
- Each run's water balance, the run-on volume taken in against the volume given, steps, failed solves by return path,
  rung and wall time.
- Two-storm: the repeat-unit Q2a and Q3a quantities (the branch gap; the outward rate at equal ψ_b in storm 1 and
  storm 2), as numbers per level.

## 4. Marks and decision rules (fixed now)

The mark for a quantity in L/m is 2 % of its value on the finest completed level or 0.5 L/m, whichever is larger; for a
head 0.005 m; for a time 0.005 d. Differences are signed, finer minus coarser.

| Part | Reading | Mark | What each outcome means |
|---|---|---|---|
| Gate | Each run's water balance; the run-on volume | within 0.1 % of rain plus run-on; run-on within 0.01 L/m | A run outside is not read |
| Gate | Graded mesh: no rain, 0.9 d; and the geometry checks of §2 | storage change under 0.0001 L/m; all checks shown | Otherwise the graded level is not read |
| S | §2 S4 (a) to (d) | as written there | A setting is accepted, accepted for the single unit only, or not |
| M, numerical floor | Per quantity: the larger of its change at half step and at tolerance 1e-9, on (4, 4) | a quarter of the mark | Above it, no spatial statement is made for that quantity; the record says the fine levels are step- or tolerance-dependent |
| M, settled | A level L, per quantity: its difference from every finer completed level | each inside the mark, at least two finer levels, and the differences not growing | "L is settled on these levels" for that quantity |
| M, estimate | Per quantity with four levels: the orders p from the triples (1, 2, 4) and (2, 4, 8), where the differences keep their sign and shrink | the two p within 0.5 of each other and both above 0.3 | Then a Richardson estimate from the finer triple, reported with its distance from the coarser triple's estimate as its uncertainty. A level whose distance from the estimate plus that uncertainty is inside the mark is "inside the mark by estimate". With three levels only: one triple, called provisional, no uncertainty claimed |
| M, otherwise | | | "Not established on these levels." Nothing further is inferred: not that no limit exists, and not what a closure should use |
| M | Depth-only and across-only series | none | Reported beside the diagonal. They do not partition its change (the two directions interact) |
| M | UNIT-0's I along the depth series | none | Reported as the no-channel baseline |
| M | Graded level against (1, 8) and against the diagonal's finest level | the mark | Whether thin top layers reach the fine mesh's numbers at the coarse mesh's cost |
| M | Two-storm Q2a and Q3a quantities per level | none new | Reported with their changes between levels, beside the repeat-unit marks (Q2a 5 % of the nominal store; Q3a more than 10 % at two of three levels). A reading is called settled only by the row "M, settled" |
| Cost | Wall time, steps and failed solves of every run | none | Reported beside the level |

**Reading.** The record states, per quantity, one of: settled at level L; inside the mark by estimate at level L;
not established. Stable totals do not show that their split is right, and the record does not say so. A level that
stalls or is capped is a result, and the series is read on the levels that completed.

## 5. What this test cannot show

- It is the limit of ParFlow's discrete equations on this unit, not the truth. At (8, 8) a cell is 7.8 mm, smaller
  than the stones of a gravel fill; Richards' equation and the kinematic sheet are continuum idealisations there.
- A closed, level, 2-D unit: no flow along the channel, no subsurface slope, no deeper host. One geometry, one rain
  rate, one antecedent state. Loam, and clay only if part S succeeds.
- The fed forcing is a constant run-on, not a strip's series.
- An accepted solver setting is shown to work on these cases only. A rescued single unit does not show the strips cured,
  beyond the one strip run of S4 (d).
- Different exchange at equal ψ_b rejects a law in ψ_b alone, not every law in the fill's state.
- With one absolute tolerance, smaller cells are solved relatively less tightly; the tolerance check is at two levels only.

## 6. Stop rules

1. Each run is capped at 1 h over all its rungs (part S runs at 10 min), and the cap is shown to kill (part T).
   Nothing over 1 h without Arik.
2. The S3 list is not extended, and no more than two combinations are run, without the reviewer.
3. Part S is capped at 3 h of run time and the whole package at 16 h. At a cap, what completed is recorded.
4. Marks are not changed after a read run. A tooling failure is fixed, logged in one line and rerun.

## 7. Cost budget

Build and smoke: one day (the cap fix; a driver for constant run-on, mesh levels and solver settings; the reader at
unequal dx and dz and at variable dz; the bins and regions; the convergence table; the stall description).
Runs: part S up to 3 h; part M 27 to 33 runs, of which the (4, 4) and (8, 8) levels may reach the cap. Record: half a day.

## 8. Conduct

As in the repeat-unit registration §8. Runs go to `~/parflow-runs/unitmesh/`. Earlier archives are read, not changed.
Part S is recorded before part M starts, in a short note to the reviewer, so that the setting used in M is fixed
before M's first read run.

## 9. Build addendum (the executing session writes it here; the reviewer accepts it before any read run)

To be fixed in it: the cap fix and its proof; the correction to the repeat-unit record; which S3 keys exist in 3.15.0
and their exact values; KINSOL's return paths as executed; how the
constant run-on enters and how it was checked; the reader at unequal dx and dz and its regression (the registered
level reproduces the cascade's unit 1 numbers); the bins and regions;
the graded layer list, its checks (§2) and the reader's change; the smoke runs and what was looked at in them.

## 10. Independent read (Codex, 2026-12-18, read-only, on the first draft)

Codex did not approve the draft. The reviewer checked the three facts of §1 in the source and the run files, and
took the rest on Codex's citations.

| Codex finding | Action |
|---|---|
| The draft said the quarter-size loam strip accepted no step in an hour. False: ParFlow outlived the cap and finished the storm | §1 fact 2; part T; the loam start-up case removed from part S |
| The deck's restart key is misspelt, so no run had restarts | §1 fact 1; baselines B0 and B1 |
| KINSOL's labels differ from its return paths; code 4 is the iteration limit | §1 fact 3; S2 reads return paths; `MaxIter` added as the first candidate |
| D − dz/2 is the base head at which the top cell saturates, not a ceiling, and predicts no order or limit for C and X | §1 reworded as a hypothesis; the top-cell pressure added to §3 |
| The ratio window can certify a time-biased limit and reject true convergence; two ratios need four levels; 0.5 L/m is no mark for heads or times; "no limit" does not mean mesh-defined | §4 rewritten: a numerical floor that blocks, "settled", an estimate from two triples with an uncertainty, and "not established" with no inference; marks for heads and times |
| One half-step check at the 2 % mark is too weak; one absolute tolerance is looser on small cells | Step and tolerance checks at (2, 2) and (4, 4), at a quarter of the mark |
| The fed forcing is fair if read as a boundary discharge; direction-only series do not partition; UNIT-0 is not 1-D | §2 and §4 reworded; run-on volume gate |
| The saturated-column cause is absent from the last accepted states; the van Genuchten derivative for n < 2 is the stronger candidate; tables exist but approximate the soil | S2's signs replaced; candidate 12 with its own condition; no cause claimed |
| `MaxConvergenceFailures` 10 draws a warning; `OverlandKinematic` takes no flux file; `UseJacobian` False needs its epsilon named | Candidates 8, 13 and 10 changed |
| S4 lacked regression on runs that already complete, sensitivity on a rescued case, and a strip | S4 (b), (c), (d) |
| Variable dz works with the level grid; a no-rain check does not catch a wrong geometry | Graded row kept; geometry checks required in §9 |
| The Q3a mark was misquoted; equal classification on two meshes does not remove the mesh qualification; "95 % full" undefined | §4's two-storm row, §3 and §5 corrected |
| Twelve candidates on a quarter-size case could use the whole budget | Part S at (1, 1) only, capped at 3 h; part M ordered, with 10 h kept for the diagonal and its checks |
