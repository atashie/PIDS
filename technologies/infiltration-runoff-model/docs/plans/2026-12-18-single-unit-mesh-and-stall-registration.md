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

**Written by the executing session (2026-12-18); accepted by the reviewer (pids-5d) on 2026-12-18 with four conditions and one changed choice, all applied here.**

**Code** (committed with this section, before any read run, with nothing running):
- `parflow/cases/pf_proc.py` (new): the cap's process-tree kill and the check for any `parflow` left on the machine.
  `test_pf_proc.py`: 6 tests.
- `parflow/cases/unitcell.py`: the cap fix; a `hook` for S4 (d) (a solver setting on the nine-unit strip; without it
  the deck is unchanged); an unused import removed.
- `parflow/cases/unitcascade.py`: the cap fix.
- `parflow/cases/unitcell_read.py`: the reader at levels (rx, rz) and graded layers; the bins, regions and the fill's
  top pressure. 9 new tests in `test_unitcell_read.py`.
- `parflow/cases/unitmesh.py` (new): the deck, the settings, the forcing and the driver. `test_unitmesh.py`: 9 tests.
- `parflow/cases/pf_logs.py`: `kinsol_solves` and `RETURN_PATH` (each solve's return path and counts). 1 new test.
- The repeat-unit record gets the dated correction of part T (9.2).
- Tests: 253 passed (all of `parflow/cases/`).
- The marks code for parts S and M follows with the S report and with the record, as in the earlier tests.

### 9.1 Part T: the cap fix and its proof

- **Cause.** `$PARFLOW_DIR/bin/run` starts `mpiexec` (Open MPI 5, `prterun`), which starts `parflow` in a session of
  its own. The old cap killed the shell's process group, so it missed `parflow`.
- **Fix.** `pf_proc.run_capped`: at the cap it collects the whole process tree by parent id (before it kills anything),
  sends SIGKILL to every process in it, children first, and returns any process still alive. A process re-parented to
  pid 1 is outside that tree, so after a capped run it also returns any process named `parflow` on the machine (runs go
  one at a time; reviewer's condition 1). The drivers stop with an error if any process is returned. Tests show that the
  old group kill leaves a grandchild that started its own session, that the new kill reaches it, and that an orphan of
  pid 1 with the watched name is found.
- **Proof.** Smoke run `strip_loam_long_r4_capproof`, capped at 30 s: no ParFlow process was left, and no file in its
  folder changed in the 60 s after the cap. Its log has no timing line, so ParFlow did not finish. After condition 1,
  `unit_loam_long_fed_l8x8_B1_capproof` (the new driver, capped at 20 s): no `parflow` on the machine, and no file in
  its folder newer than its manifest a minute later.
- **Audit of all earlier runs** (144 run folders: the repeat-unit, the cascade and their smoke runs). Only two runs
  left ParFlow behind:
  - strip_loam_long_r4: capped at 00:30:51; ParFlow ran until 01:23:41 (6,769 s) and completed the storm.
  - strip_clay_long_r4, rung 2: capped at 23:30:51; ParFlow ran until 23:38:28 and stopped on its own at 0.108 d.
  - Every other run's last ParFlow file is within 1.0 s of its manifest's end. No cascade run reached a cap.
- **Runs that overlapped them:** 19 runs from 23:30:51 to 01:25:09 (the table is in the correction).

### 9.2 The correction to the repeat-unit record

Drafted as a new §9 of `validation/sanity/unitcell_test__2026-12-18.md` (text attached). It corrects the two r4 rows
and §5's sentence on the quarter size, lists the 19 overlapped runs with their wall times, states the restart key, and
shows the found data. By the reviewer's conditions 2 and 3 it also gives the machine's cores (Apple M5, 10: 4
performance, 6 efficiency), names the quoted cost figures that the overlap affects (the 35 s of the registered loam strip
in the cascade record and the cascade registration, the 609 s of strip_clay_long in the record's §5, and the cascade
record's other strip times; `STATUS.md` quotes none), and lists every older deck with the misspelt restart key. One line in
the cascade record's cost section points to the correction. The found data, units 3 to 7, loam, storm end (0.6 d), L/m:

| | Registered | Half size | Quarter size (found data) |
|---|---|---|---|
| C | 134.46–134.66 | 141.53–141.71 | 145.61–145.78 |
| I | 126.09–126.24 | 118.90–119.05 | 114.56–114.70 |
| gross X out | 131.32–131.43 | 140.53–140.62 | 145.31–145.39 |
| C + I | 260.70–260.75 | 260.58–260.62 | 260.31–260.34 |

The quarter-size balance holds to 0.003 %. The correction states that one triple of found data supports no claim
about a limit. All 84 of its iteration-limit exits (code 4) are at exactly 200 iterations, as Codex counted.

### 9.3 The settings as written (all keys checked in the 3.15.0 source; each candidate ran in a smoke run)

- **B0:** the deck as run. It writes `Solver.Linear.MaxRestart 2`, which ParFlow does not read. The same misspelt key is in
  every older deck in the repository (`parflow/cases/` coupled_column, coupled_hillslope_3d, contour_box,
  feature_probe_3d, feature_probe_tiltedv, feature_trench_tiltedv, overland_hillslope, tilted_v_catchment, w3_keys_toy,
  and the sidecar host `network/pids_network/sidecar/parflow_host.py`), so all earlier ParFlow work in this repository
  ran without Krylov restarts. Those decks are not changed; this is a fact for Arik.
- **B1:** B0 plus `Solver.Linear.MaxRestarts 2` (`kinsol_nonlin_solver.c` 792). The misspelt key stays, unread, so B1
  is B0 plus one key.
- **Every run of this package** also writes `Solver.Nonlinear.PrintFlag NormalVerbosity`. It only prints: at this
  level KINSOL prints the max norm it tests at each iteration (`kinsol.c` 1531–1533). Proof: smoke 2 below.

| # | Change from B1 | Key and value as written | Source |
|---|---|---|---|
| 1 | Newton limit | `Solver.Nonlinear.MaxIter` 600 | kinsol_nonlin_solver.c 788 |
| 2 | Krylov | `Solver.Linear.KrylovDimension` 50, `Solver.Linear.MaxRestarts` 5 | same file, 790, 792 |
| 3 | Preconditioner matrix | `Solver.Linear.Preconditioner.PCMatrixType` `FullJacobian` | kinsol_pc.c 215 |
| 4 | Forcing term | `Solver.Nonlinear.EtaValue` 1e-5 (EtaChoice stays EtaConstant) | same file, 818 |
| 5 | Forcing term | `Solver.Nonlinear.EtaChoice` `Walker1` (EtaValue then unused) | same file, 805–835 |
| 6 | Largest step | `TimeStep.MaxStep` 0.000625 d; first step 0.000125 d; BaseUnit the same | select_time_step.c 230–233 |
| 7 | First step | `TimeStep.InitialStep` = `TimingInfo.BaseUnit` = 0.0025 / 320 = 7.8125e-6 d | same |
| 8 | Failures | `Solver.MaxConvergenceFailures` 6; `TimeStep.MinStep` divided by 8 | solver_richards.c 3388–3406 |
| 9 | Tolerance | `Solver.Nonlinear.ResidualTol` 1e-7 | kinsol_nonlin_solver.c 783 |
| 10 | Finite differences | `Solver.Nonlinear.UseJacobian` False; `DerivativeEpsilon` stays 1e-12 | same file, 860–885 |
| 11 | Globalization | `Solver.Nonlinear.Globalization` `InexactNewton` | same file, 888 |
| 12 | Rel. perm. table | `Geom.{domain,fill0}.RelPerm.NumSamplePoints` 20000, `.MinPressureHead` −10, `.InterpolationMethod` `Spline` | problem_phase_rel_perm.c 1894–1908 |
| 13 | Surface (diagnostic) | `Patch.z_upper.BCPressure.Type` `OverlandKinematic`; `Solver.OverlandKinematic.Epsilon` default 1e-5 | bc_pressure_package.c 409 |
| 14 | Storage (diagnostic) | `Geom.domain.SpecificStorage.Value` 1e-4 | problem_spec_storage.c |

Notes on single candidates:
- **8.** `MinStep` only sets a floor for the next step after growth (`select_time_step.c` 109–113). It does not stop a
  run, and the halving after a failed solve does not use it (`solver_richards.c` 3005–3014). With 6 failures a step is
  tried at dt, dt/2, …, dt/32 (with 3: down to dt/4), so `MinStep` is lowered by the same factor of 8.
- **10.** With `UseJacobian` False, KINSOL forms J·v by a difference quotient. Its increment scales with the square
  root of `DerivativeEpsilon` (KINSOL's RELFUNC, `kinsol.c` 529; `kinspgmr.c` 505): 1e-6 with the deck's 1e-12. The
  key is named and kept at the deck's value, so the candidate is one change. The preconditioner still uses ParFlow's
  Jacobian.
- **12.** The table covers suction from 0 to 10 m in 20,000 points (spacing 0.5 mm). Beyond 10 m it gives zero; the
  lowest head in these runs is about −2.65 m. For n < 2 the table sets the derivative at saturation to 0
  (`problem_phase_rel_perm.c` 181–185), which is the point of the candidate. The pftools schema takes
  `MinPressureHead` only as an integer; ParFlow reads it as a double, so −10 is the same value. Smoke: C12 stopped in a
  short loam run on line-search failures; C12d (40,000) completed (smoke 5). So the table's own resolution affects
  convergence. If C12 passes S4 (a), its eligibility check compares C12 with C12d **and** C12d with C12e (80,000 points)
  (reviewer's condition 4), both by S4 (b)'s mark.
- **13.** On this uniform slope its face flows equal OverlandFlow's (both upwind on the slope sign,
  `overlandflow_eval_Kin.c`), so the reader's meters apply; the meter closure will show it. It takes no flux file,
  so it runs on the two unfed S1 cases only, and the driver refuses a fed case.
- **14.** The reader takes the specific storage from the run's manifest.
- **No candidate is dropped.**

### 9.4 Bundled KINSOL's return paths as executed (`kinsol.c`, `kinspgmr.c`; SUNDIALS off)

| Code | Printed label | Path in the executed code | ParFlow |
|---|---|---|---|
| 1 | SUCCESS | max norm of the residual ≤ ResidualTol (KINStop) | accepted |
| 2 | INITIAL_GUESS_OK | scaled step ≤ StepTol (1e-16) with the preconditioner current (KINStop); or, before the loop, the start already meets 0.01 × ResidualTol (no return line printed) | **accepted** |
| 3 | STEP_LT_STPTOL | the line search found no acceptable step, with the preconditioner current | failed |
| 4 | LNSRCH_NONCONV | Newton iterations ≥ MaxIter | failed |
| 5 | MAXITER_REACHED | five consecutive steps at the maximum step length | failed |
| 7 | (no label printed) | more than 10 beta-condition failures in the line search | failed |
| 8 | KRYLOV_FAILURE | SPGMR neither converged nor reduced the residual; or a recoverable preconditioner-solve failure with the preconditioner current | failed |
| 9 | PRECONDSET_FAILURE | the preconditioner setup failed | failed |
| 10 | PRECONDSOLVE_FAILURE | an unrecoverable preconditioner-solve failure | failed |

- A Krylov solve that only reduced the residual is accepted, and it is counted in the solve's `Lin. Conv. Fails`. So
  "the Krylov cycle used up" is read from that count, not from code 8.
- Code 6 is labelled but never returned by this build.
- ParFlow stops a run when one step fails `MaxConvergenceFailures` times in a row (3: tried at dt, dt/2, dt/4).
- The logged `fnorm` is an L2 norm; the stop test is a max norm. The max norm is in the log only at NormalVerbosity,
  so S2 has it for S1's runs and not for the earlier strips.
- `pf_logs.kinsol_solves` reads per solve: the time, the code and its path, the label, the Newton and linear
  iterations, `Lin. Conv. Fails`, beta-condition failures, backtracks, the last L2 norm, and the last and smallest max
  norm.

### 9.5 The constant run-on

- A fed run is one ParFlow run per phase, chained by the pressure restart, as the strip's phases were. A rain phase's
  top boundary is `OverlandFlowPFB`: a full-grid file with −rain on every top cell and −(rain + Q / (dx dy)) on the
  first cell, Q = 0.25 m³/d per m. A dry phase is the plain `OverlandFlow` boundary, as in an unfed run.
- So the volume is Q × the phase length on every level. The reader counts the run-on as the inflow through the upslope
  surface face (the cascade's reader) and recovers what ParFlow took in from the first cell's soil side.
- **The run-on gate** (§4): |run-on taken − run-on given| ≤ 0.01 L/m over the event.
- **Smoke (5 levels, 0.05 d of storm):** given 12.5000 L/m, taken 12.5000 L/m; the gap is at most 6e-6 L/m.

### 9.6 The reader at (rx, rz) and at graded layers; regression

- `Layout(n_units=1, rx, rz)`, or `dz_layers` (physical thicknesses, bottom to top) for the graded deck. The layout comes
  from the run's manifest (`layout_of`). It checks that the layers sum to 3 m and that the channel's base lies on a face.
- With variable dz, each use takes the layer's own thickness:
  - cell volume dx dy dz_k (ParFlow's `vol × z_mult`, `nl_function_eval.c` 404);
  - x-face area dy dz_k (`velx = u / (ffx z_mult)`, line 846); z-face area dx dy;
  - ψ_b = the mean pressure of the two centre cells of the fill's base layer + half of **that** layer's thickness.
- On a uniform level, every expression is the one used before, bit for bit.
- **Regression:**
  - `unitcell_record.py` regenerates the repeat-unit `record.json` byte for byte (sha256 ba379f52…3d7a63), and
    `unitcascade_marks.py` regenerates `cascade_record.json` byte for byte (sha256 18045f6f…7327c2), both written to
    the scratchpad.
  - The registered level reproduces the cascade's unit 1: UNIT unfed loam long at (1, 1) under B0 (smoke 2) gives all
    1,472 dumps (pressure, saturation, velx, velz) bit-identical to `B_loam_long_u1`. Its deck differs only by the
    PrintFlag key. The reader gives identical arrays (31 compared).
  - The fill's own balance (C − net X − change of the fill's water) closes to 3e-5 L/m at four levels and at the
    graded level (smoke 3, 4). This checks the wall areas at variable dz.

### 9.7 Bins and regions

- **Bins:** the exchange through the soil surface of each top cell (I on soil cells, C on the channel's cells), summed
  into 16 bins of 0.0625 m (rx cells each). Bins 7 to 10 are the channel's top. Also the first cell alone (0.0625 / rx
  m wide), where the run-on enters.
- **Regions** (fixed x and z limits that every level resolves): "up" (soil, x < 0.375 m, above the channel's base
  level z = 2.6875 m), "channel" (the cells above that level for 0.375 ≤ x < 0.625 m: the fill in UNIT, soil in UNIT-0),
  "down" (x ≥ 0.625 m, above that level) and "below" (everything below that level). They partition the unit; the
  change of water in each is reported. The registration's three soil regions are "up", "down" and "below".
- Smoke: the four regions sum to the unit's storage change, and the bins to C + I.

### 9.8 The graded deck (§2 row 7)

- **Layers**, bottom to top: 47 of 0.0625 m, then 0.03125, 0.015625, 0.0078125 and 0.0078125 m. Only the registered top
  cell is split. The top layer is the (8, 8) cell's depth, 0.0625 / 8 = 0.0078125 m. The registration's "no thicker
  than 0.0078 m" is that value rounded, as §5's "7.8 mm" is (the reviewer's decision, 9.12).
- **Deck:** `Solver.Nonlinear.VariableDz` True, `dzScale.Type` nzList with 51 values (1.0 × 47, 0.5, 0.25, 0.125,
  0.125), DZ 0.0625. ParFlow places geometry by the nominal coordinate k × DZ, so the domain box ends at 3.1875 m and
  the fill box is 2.6875 to 3.1875 m. Layers 0 to 46 are full, so the fill's base is the same in both coordinates.
- **Start:** ParFlow's `HydroStaticPatch` uses the nominal centres (`problem_ic_phase_pressure.c` has no `z_mult`), so
  the graded deck starts from a file: ψ = 0.35 − z at the physical centres. ParFlow's vertical flux uses
  (p_k − p_k+1) / sep − 1 with sep the distance between the centres (`nl_function_eval.c` 817–829), so this start
  has zero flux.
- **Checks shown** (smoke 4; repeated on the read runs' own dumps):
  - the physical depth 3.0 m and the fill's depth 0.3125 m (8 layers);
  - the material of every cell: ParFlow's dumped `perm_x` is the fill's K on exactly the layout's fill cells;
  - the layers: ParFlow's dumped `dz_mult` × DZ equals the layer list;
  - the volumes and face areas as 9.6 (tested), and the fill's balance closes;
  - the start: ParFlow's dumped pressure at step 0 equals ψ = 0.35 − z exactly;
  - no rain for 0.05 d: the storage change is 0 to round-off (the read run is 0.9 d, §4's gate);
  - the base-head rule uses the base layer's own thickness (0.0625 m here).

### 9.9 How part S is run

- **S1:** 8 runs, B0 then B1: UNIT clay long unfed, UNIT clay long fed, UNIT-0 clay long unfed, UNIT clay two-storm
  fed, all at (1, 1). The full ladder, 10 min each over all rungs.
- **S2** reads S1's files and the stalled strips with `pf_logs.kinsol_solves` and the dumps. The last accepted step is
  the last solve that returned 1 or 2, matched to its dump by time; a dump written after it is not used. For each stall:
  its time, the last steps' sizes, each failed solve (path, iterations, linear iterations, `Lin. Conv. Fails`,
  beta-condition failures, backtracks, norms), and at the last accepted step: the pond depth on each surface cell, the
  saturated cells (p ≥ 0), and the unsaturated cells nearest saturation. The failed iterate is not in the files, so a
  sign that needs it (cells crossing saturation inside the failing step) is judged from the last accepted states only,
  and said so.
- **S3 and S4 (a)** (the reviewer's order, replacing the executing session's proposal): every candidate in list order, 1 to 12, on each S1
  case that stalled under B1, rung 0 only, each run capped at 3 min (`--rungs 0 --cap-s 180`). B1 counts as the first
  candidate if it completes all four S1 cases. A candidate passes (a) if it completes all four on rung 0 inside the
  balance gate; one that completes a case that stalled under B1, or reaches a later time on it than B1's rung 0, has
  "helped". Then the diagnostics 13 (the two unfed cases only) and 14. Then at most two combinations of candidates that
  each helped, named to the reviewer in one line before they run; they come after 1 to 12 in the list.
- **S4 (b) to (d)** then for the earliest candidate that passed (a): (b) the three B0 reference runs and the same three
  with the setting; (c) clay long UNIT fed at half the largest step and at 1e-9; (d) the nine-unit clay long strip
  (`unitmesh.py S strip clay long <setting>`, 1 h cap). If it fails any of them, the next candidate that passed (a) goes
  through (b) to (d). For C12, (b) also covers its eligibility check (C12 against C12d, C12d against C12e).
- If the 3 h of part S run out, the candidates not reached are reported as not run.
- **Budget:** `~/parflow-runs/unitmesh/ledger.jsonl` keeps each read run's wall time. A run's cap is the smaller of its
  own cap and the time left to part S (3 h) and to the package (16 h). Smoke runs are not counted.
- **Report:** to the reviewer after S, before M's first read run, with the setting M will use.

### 9.10 How part M is run and read

- **The setting:** the one part S accepts, else B1; the same on every level. Rows in the registered order, each run
  capped at 1 h. Rows 1 and 2 go first, so their 10 h are not taken by later rows.
- **Row 2:** (2, 2) and (4, 4), fed, with the largest step halved (0.00125 d) and with tolerance 1e-9.
- **Row 7:** the graded deck fed, and its no-rain run of 0.9 d.
- **Reading times:** the end of each rain phase and of the event.
- **Quantities:** C, I, gross X out, net X, C + I, cumulative outflow; the largest S_f; the first time S_f reaches
  28.57 L/m (linear between dumps; "not reached" if never); the largest ψ_b; the fill's top pressure; the 16 bins and the
  first cell; the four regions; balance, run-on, steps, failed solves by path, rung, wall time.
- **Marks as computed:**
  - mark = max(2 % of the finest completed level's value, 0.5 L/m); 0.005 m for heads; 0.005 d for times.
  - Numerical floor, per quantity: the larger of |q(4,4, half step) − q(4,4)| and |q(4,4, 1e-9) − q(4,4)|. Above a
    quarter of the mark, the quantity gets no spatial statement.
  - Settled at L: |q_L − q_M| ≤ mark for every finer completed level M, at least two of them, and the differences between
    consecutive levels from L on do not grow.
  - Estimate: p = log2((q1 − q2) / (q2 − q4)) from (1, 2, 4), and the same from (2, 4, 8), each only when the two
    differences have the same sign and the second is smaller. If the two p are within 0.5 of each other and both above
    0.3: q* = q8 + (q8 − q4) / (2^p − 1) with the finer p; its uncertainty is the distance to the coarser triple's
    estimate q4 + (q4 − q2) / (2^p' − 1). "Inside the mark by estimate" at L if |q_L − q*| + uncertainty ≤ mark. With
    three levels: one triple, provisional, no uncertainty.
  - Otherwise "not established".

### 9.11 Smoke runs (all in `~/parflow-runs/unitmesh/smoke/`; none is read for any mark)

| # | Run | What was looked at |
|---|---|---|
| 1 | strip_loam_long_r4_capproof (cap 30 s) | the kill: no process left, no file changed after the cap |
| 2 | unit_loam_long_unfed_l1x1_B0 (whole event) | the regression of 9.6 against the cascade's unit 1 |
| 3 | unit_loam_long_fed_l{1x1, 2x2, 1x4, 4x1}_B1 (0.05 + 0.05 d) | ParFlow's fill cells, the start, balance (≤ 0.001 %), run-on gap (≤ 6e-6 L/m), meter closure (≤ 8e-9 m³), fill balance (≤ 3e-5 L/m) |
| 4 | unit_loam_norain_unfed_graded_B1 (0.05 d), unit_loam_long_fed_graded_B1 (0.05 + 0.05 d) | the checks of 9.8 |
| 5 | unit_loam_long_fed_l1x1_C1 … C14, C12d, C12e (0.02 + 0.01 d; C13 unfed) | each setting passes pftools' check and runs |
| 6 | strip_loam_long_C7 (0.02 + 0.01 d) | the strip hook writes the setting's keys |
| 7 | unit_loam_long_fed_l{4x4, 8x8}_B1 (0.05 + 0.01 d) | wall time only: 6 s and 63 s |
| 8 | unit_loam_long_fed_l8x8_B1_capproof (cap 20 s) | condition 1 through the new driver: no `parflow` left, no later file |

- **Failures and reruns:** C12 and C12d first failed pftools' check (`MinPressureHead` −10.0, a float); fixed to −10
  and rerun as `_rerun1`. C13 fed was refused by the driver, as intended.
- **C12 (20,000 points) stopped through the ladder** in its 0.02 d loam smoke run: 0.0065 d on rung 0, 0.016 d on
  rungs 1 and 2, every failed solve a line-search failure (code 3). C12d (40,000 points) completed. Not read; reported
  because it bears on candidate 12.
- **What was looked at beyond the gates:** for the fill balance check (smoke 3, 4), C and net X of those 0.05 d runs were
  printed. They were not compared between levels or with any reference. No smoke run was compared with any reference
  except smoke 2.
- **Cost:** a whole loam event at (1, 1) takes 2 s. At (8, 8) the first 0.05 d of storm took 59 s; with the recession
  and harder steps later, an (8, 8) event can reach the 1 h cap.

### 9.12 The reviewer's decisions (2026-12-18)

1. The graded top layer is 0.0078125 m; the registration's 0.0078 was that value rounded.
2. S3 runs on rung 0 only, each capped at 3 min.
3. Part S does not stop at the first accepted setting: every candidate is run through S4 (a), then the diagnostics, then
   S4 (b) to (d) for the earliest that passed (a), going down the list if it fails (9.9).
4. Conditions 1 to 4 (the cap's name check, the correction's cores and quoted figures, the older decks' restart key,
   C12e) are applied above.

### 9.13 Part S's outcome and the reviewer's amendment to part M (2026-12-18, before M's first read run)

- **Candidates alone:** only candidate 8 passed S4 (a); it passed (b) and failed (c) (it stalls at tolerance 1e-9).
- **Combinations** (§6 rule 2, named by the reviewer as evidence on the cause): K1 = C8 + C4 + C6 and K2 = C8 + C12d
  (code 74b3e39). K1 passed (a) and (b) and failed (c) at 1e-9. K2 passed (a) to (d): the nine-unit clay long strip
  completed on rung 0, balance 0.00005 % of rain. Before (d), a fix put the table on all nine fills of the strip
  (3e6fa29); no earlier run used a table on the strip.
- **K2's table check** (chosen by the reviewer; code 0751a9d): K2e = K2 with the 80,000-point table, run on all nine runs K2
  made in S4 (a) to (c). Each agrees with K2 by S4 (b)'s mark (worst 0.076 L/m; S_f series 0.057 L/m). **K2 is accepted.**
- Part S used 3,820 s of its 3 h. The part S report goes into the record as written, with these additions.
- **Part M runs with K2 on every level.** The reviewer's amendment, fixed before M's first read run and applying because
  K2 is accepted:
  - **row 2b**, after row 2: the loam diagonal fed under B1 at (1, 1), (2, 2) and (4, 4), compared with K2's by S4 (b)'s
    mark. S4 (b) showed the table changes nothing on loam at the two coarse levels only; this checks it where M's claims
    are made. If the (4, 4) comparison is outside the mark, the record says that M's fine levels depend on the table, and
    the spatial statements carry that.
  - **row 9** (clay, UNIT fed and unfed at (1, 1), (2, 2), (4, 4)) runs with K2.

### 9.14 The reviewer's addition after the K2 stall at (8, 8) (2026-12-18; named before it runs, §6 rule 2)

- **A limit of the accepted setting.** K2 is accepted on the S4 cases. In part M it stalls at the storm's start (0.0007 d,
  all three rungs, line-search failures) on loam long UNIT fed at (8, 8), where B1's smoke run completed the first
  0.05 d without a failed solve. Row 9's clay long UNIT fed at (4, 4) stalls under K2 at the storm's start in the same way.
- **Added run:** loam long UNIT fed at (8, 8) under B1, capped at 1 h, labelled "added after the K2 stall", after the
  registered rows. It is read as the fourth level of the diagonal only if row 2b's B1-against-K2 comparison holds at (4, 4)
  by S4 (b)'s mark. That comparison holds (worst 0.028 L/m; S_f series 0.062 L/m), so a completed run is read as the fourth
  level. Otherwise it is reported beside the series and not used in §4's rows.
- **The unfed (8, 8) run under B1** was to run only if row 3's K2 run at (8, 8) also stalled. That run was capped at 1 h,
  not stalled, so the condition was not met. The reviewer then decided: the unfed B1 run at (8, 8) runs, capped at 1 h,
  only if the fed B1 run at (8, 8) completes in under 40 min of wall time; otherwise the unfed diagonal has three levels.
  The fed B1 run completed on rung 0 in 374 s, so the unfed B1 run at (8, 8) runs, labelled "added after the K2 stall",
  and is read as the unfed diagonal's fourth level if it completes. The capped K2 unfed run's values at the storm's end
  (0.6 d) are reported beside the unfed diagonal, labelled as from a capped run whose storm phase completed, and are not
  used in §4's rows.
- If the package's 16 h would be reached, these runs go last and are dropped first. The package had used 9,625 s when
  the registered rows ended (12:48).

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
