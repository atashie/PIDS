# The strip as the design tool: first qualification, record (2026-12-25)

**Codex read drafts 1 and 2. The reviewer (pids-5d) accepted draft 3, which holds the five changes asked on draft 2. Codex did not read draft 3.**

- **Registration:** `docs/plans/2026-12-24-strip-tool-qualification-registration.md` (d4df945). The build and its addendum §9: f9dc404.
- **Code:** every run used f9dc404 with a clean tree, as each run's `settings.json` states.
  - `solver.py`, `meters.py`, `readrule.py` and `curves.py` are byte-identical to fa1e52a.
  - `model.py` changes only for the open end.
- **Runs:** `~/parflow-runs/unit2d_strip_tool/`. The ledger is `ledger.jsonl`. The verification runs are in `verify/`.
- **Readings:**
  - `read_strip.json`, from one run of the reader after the last run. Every number comes from this file unless this record names another.
  - `part_d_2pct.json`, for part D at 2 % only, from reruns of SS1 and SS4 (§7).
  - `k1_check.json`, for K1.
  - `reviewer/`, the evidence of pids-5d: notes, two recomputations and a scan of the series.
- **Tables:** `reading_strip/strip_record_tables.py` made every table. The tables in the text are parts of the appendix or summaries of it. The appendix names the file of each table, and A1 gives each file's sha256.
- **Independent check:** pids-5d reports agreement on these, without the reader:
  - From `series.npz` only (`reviewer/series_recompute.py`): K2 in loam, part C in clay at nine units with its reach, and part D's Q in loam at 10 % (§7 (g)).
  - A second, weaker check takes most values from `summary.json` (`reviewer/my_strip_check.py`). It covers K2 and K3 in both soils, the four part C pairs and the reach.
  - From the summary outlets: the Q differences of parts D and E.
  - It did not recompute K0, K4, K5, the planes or ΔW per unit.

## 1. Outcomes

**Loam (mesh F2): Qualified for the first version. Clay (mesh F1): Qualified for the first version.**

The words mean this, and no more (registration §5). The statement holds for each soil with the long storm, this start recipe and this geometry.

- The strip completes with its balances and readings at 9 and 18 units at 10 %, and at 36 units at 2 % and 10 %.
- Each 36-unit run takes less than 8 hours.
- At nine units and 10 %, the gated readings are within the marks across one mesh level.
- At nine units and 10 %, they are within a quarter of the marks when the largest step is halved.

It is not a statement about other storms, other lengths, other starts or other slopes.

The long storm is 0.6 d of rain at 0.5 m/d, then 0.3 d without rain. One unit is 1 m long.

| Gate | loam (runs A1, A3, B1, B3, B5, SS2) | clay (runs A2, A4, B2, B4, B6, SS5) |
|---|---|---|
| K1 verification | passes | passes |
| K0 balances | 6 of 6 runs pass | 6 of 6 runs pass |
| K2 mesh screen | A1 against SS2: 0 of 105 readings over 1 mark; largest e 0.784 (u2 t95) | SS5 against A2: 0 of 105 readings over 1 mark; largest e 0.305 (u2 t95) |
| K3 largest step halved | A3 against SS2: 0 of 105 readings over 0.25 mark; largest e 0.0796 (u1 t95) | A4 against SS5: 0 of 105 readings over 0.25 mark; largest e 0.00468 (u9 t95) |
| K4 completion | 6 of 6 runs pass | 6 of 6 runs pass |
| K5 readings | 6 of 6 runs pass | 6 of 6 runs pass |
| Outcome | **Qualified for the first version** | **Qualified for the first version** |

Each K2 and K3 cell names the run under test first, then its comparator. In clay, the comparator of K2 is A2, with SS5 under test. The comparator of K3 is SS5.

For a compared pair, e = |a − b| / mark(b), where a is the run under test and b is the comparator. The marks are:

- volumes: the larger of 2 % of the comparator's absolute value and 0.5 L/m
- times: 0.005 d
- heads: 0.005 m
- the peak: 5 % of the comparator's value.

The outlet readings of a pair are not read if the comparator's final outflow is under 0.5 L/m. Two t95 values that are both "not reached" differ by zero. A t95 that only one run reaches fails. A t10, t50 or t90 that a run does not reach fails.

## Terms

- **Q** is the surface outflow at the outlet, at x = N m. With a closed end, Q is the only export.
- **B** is B_out − B_in, the net water through the open end. With the open end, the total export is Q + B.
- **ΔW** is the change of the soil water, the fill water and the specific storage. It is taken from the run's own start, at 0.9 d. More storage at 0.9 d is not shown to be permanent retention.
- **C** is the surface water that enters over the columns of the fill's footprint. **I** is the surface intake over the rest of the unit. **C + I** is the total surface intake of the unit.
- **F** is C plus the gross flow from the soil into the fill. **X out** is the gross flow from the fill to the soil, through the walls and the base.
- F and C + I are exchange totals. They are not parts of the rain.
- **S_f** is the pore water in the fill. **ψ_b** is the mean pressure head of the two base-center cells plus half the thickness of their layer. It is a proxy.
- **Peak** is the largest mean outflow rate of one accepted step.
- **t10, t50, t90** are the times at which the cumulative outflow reaches 10 %, 50 % and 90 % of a final outflow. In a gated pair and in part C, that is the comparator's final outflow. In parts B, D and E, it is the run's own.
- **t95** is the first time at which S_f reaches 28.57 L/m, which is 95 % of the fill's nominal store of 30.08 L/m. A run that does not reach it has t95 "not reached".

## 2. Gates

### K1, verification (A2)

K1 passes, with 14 verification runs and 3,346 s of the 14,400 s budget.

- SS2, SS5, S1 and the two three-unit rest strips are identical to their archives under the registered comparison contract (§9.3 (a) of 68de303).
  - The contract compares exactly every saved state array, step column, series array and summary value of the archive.
  - It excludes `wall_s`, `cost`, `ended`, `kind`, `checkpoints` and `source`. It allows fields that only the new run has.
- For SS2 and SS5, the site totals of the summary and of the files differ by 0.
- The suite and V1–V7 pass.
- The rest runs (items d, e and h) took 423 accepted steps each, with 0 Newton iterations. Newton accepted the start with no update. Thus these items show that the start's residual is under the stopping tolerance, and no more.
- For the open end at rest, the direct evidence is the water through the end. B_out and B_in are at most 1.18e−12 L/m.
- In the drain-down (item g), the flow is outward at every accepted step. B is 45.39 L/m in loam and 21.88 L/m in clay. The clay run had 1 failed attempt and then completed. Its smallest step after that failure was 0.000177 d.

### K0, K4 and K5 (A3)

All 22 runs pass, and so do SS2, SS5 and the reruns of SS1 and SS4.

- The largest domain imbalance is 0.000121 L/m (SS5), against a limit of 2.7 L/m.
- No unit region and no fill uses more than 3.57e−05 of its limit.
- No run has a step under 1e−7 d after a failed attempt.
- The archived SS1 and SS4 fail K5, because they lack five series that K5 requires (§7).

**What K5 checks.**

- At every phase end, each reading array of the units and planes has the expected length and finite values. With the open end, B_out and B_in are present and finite.
- With fills, S_f max, ψ_b max and t95 of each unit are present.
- For the end, the outflow at the reading times, the peak, t10, t50 and t90 are present.
- The site totals and ΔW per unit are present and finite.
- In the series, a listed set of arrays exists, with one row per accepted step. The set is `t`, `dt`, `outlet_step`, `stor`, `pond`, the four B series, `dp_step_max`, `domain_imb`, `unit_imb` and, with fills, `S_f`.

**What K5 does not check.** It does not check that the values of a series are finite, or the number of columns of a series. It does not look for the series of ψ_b, of the meters or of the planes. §9.2 (6) says "the series arrays present with one row per accepted step", and K5 does this for the listed set only.

Codex read this as a gap against the data contract of registration §§4, 9.2 (6) and 9.5. pids-5d ruled that it is not a gate defect. §5 defines K5 as "the run holds every required reading (§4)", and K5 checks the readings. The series are the saved data of §4, which §9.2 (7) makes a report. Thus the reader did not change.

Two scans after the results examined the 26 runs (the 22 runs, SS2, SS5 and the two reruns):

- Codex examined 858 series arrays. All are finite and have the expected shape.
- pids-5d examined 1,040 arrays, the state files included (`reviewer/series_scan.py`). All are finite, and every series has one row per accepted step. The script also lists `S_f0`, which is a per-unit constant and not a series.

### K2, the mesh screen (A4)

Each soil has 105 readings, and no reading is over 1 mark.

- The largest e is on t95 of unit 2 in both soils: 0.784 in loam and 0.305 in clay.
- In clay, A2 took no step over 0.00125 d, although its largest step was set to 0.0025 d. SS5 took 0.60 % of its steps over 0.00125 d (A6). Thus the clay mesh screen also changes the step sizes, not only the mesh.

### K3, the largest step halved (A5)

Each soil has 105 readings, and no reading is over 0.25 mark.

- The largest e is 0.0796 in loam (unit 1, t95) and 0.00468 in clay (unit 9, t95).
- The clay screen is weak. In SS5, only 0.60 % of the accepted steps are over 0.00125 d, with 4.22 % of the event time. The solver's convergence sets the other steps.
- In loam, SS2 has 59.64 % of its steps over 0.00125 d, with 84.81 % of the event time.

### The per-unit maxima

S_f max and t95 include the start state. ψ_b max does not. These are the definitions of `strip9.py` at fa1e52a, which §4 of the registration keeps.

## 3. Part B: length and cost (A6, A7)

B1 to B6 completed and are valid. Every 36-unit run is under its cap of 8 hours. Arik's budget is 36 h per storm and site.

| Run | Wall [s] | Wall [h] | Wall / cap | Peak memory [MB] |
|---|---|---|---|---|
| SS2 rerun (K1) | 607 | 0.17 | – | 350 |
| B1 | 1,439 | 0.40 | 0.10 | 648 |
| B3 | 4,350 | 1.21 | 0.15 | 1,279 |
| SS1 rerun (part D) | 623 | 0.17 | – | 355 |
| B5 | 3,956 | 1.10 | 0.14 | 1,302 |
| SS5 rerun (K1) | 1,871 | 0.52 | – | 172 |
| B2 | 6,569 | 1.82 | 0.46 | 292 |
| B4 | 25,376 | 7.05 | 0.88 | 542 |
| SS4 rerun (part D) | 1,769 | 0.49 | – | 173 |
| B6 | 22,704 | 6.31 | 0.79 | 554 |

| Run | Cells | Accepted | Failed |
|---|---|---|---|
| SS2 rerun (K1) | 99,792 | 555 | 0 |
| B1 | 199,584 | 617 | 0 |
| B3 | 399,168 | 811 | 8 |
| SS1 rerun (part D) | 99,792 | 555 | 2 |
| B5 | 399,168 | 812 | 3 |
| SS5 rerun (K1) | 24,948 | 3,515 | 404 |
| B2 | 49,896 | 4,673 | 853 |
| B4 | 99,792 | 6,961 | 1,869 |
| SS4 rerun (part D) | 24,948 | 3,081 | 424 |
| B6 | 99,792 | 6,547 | 1,684 |

| log2 of the wall ratio | loam | clay |
|---|---|---|
| 9 to 18 | 1.23 | 1.81 |
| 18 to 36 | 1.60 | 1.95 |
| 9 to 36 (two doublings, at 2 %) | 2.67 | 3.69 |

Each ratio is log2 of the wall of the longer strip over the wall of the shorter one. The 2 % ratio covers two doublings, from 9 to 36 units. The reader takes every nine-unit wall from the ledger of the sloped test, as the refit of registration §3 does. It does not use the reruns that the cost table shows.

| Ratio | loam: walls [s] | clay: walls [s] |
|---|---|---|
| 9 to 18 | SS2 616, B1 1,439 | SS5 1,870, B2 6,569 |
| 18 to 36 | B1 1,439, B3 4,350 | B2 6,569, B4 25,376 |
| 9 to 36 (two doublings, at 2 %) | SS1 622, B5 3,956 | SS4 1,765, B6 22,704 |

Registration §1 guessed that 36 units cost 8 times 9 units: about 4,900 s in loam and 15,000 s in clay.

- At 10 %, loam took 4,350 s, which is less than the guess. Clay took 25,376 s, which is more.
- The step count grows with length. At 10 %, loam took 555, 617 and 811 accepted steps at 9, 18 and 36 units. Clay took 3,515, 4,673 and 6,961.
- In clay, the failed attempts also grow: 404, 853 and 1,869.
- The memory of 16 GB was sufficient. The largest peak is 1,492 MB (C3).

| Soil | Slope [%] | Units | Run | Rain [L/m] | Q [L/m] | Q [% of rain] | ΔW [L/m] | ΔW [% of rain] |
|---|---|---|---|---|---|---|---|---|
| loam | 10 | 9 | SS2 | 2,700 | 397.48 | 14.72 | 2,302.52 | 85.28 |
| loam | 10 | 18 | B1 | 5,400 | 736.61 | 13.64 | 4,663.39 | 86.36 |
| loam | 10 | 36 | B3 | 10,800 | 1,348.21 | 12.48 | 9,451.79 | 87.52 |
| loam | 2 | 9 | SS1 rerun (supplemental) | 2,700 | 378.18 | 14.01 | 2,321.82 | 85.99 |
| loam | 2 | 36 | B5 | 10,800 | 1,389.24 | 12.86 | 9,410.76 | 87.14 |
| clay | 10 | 9 | SS5 | 2,700 | 1,243.94 | 46.07 | 1,456.06 | 53.93 |
| clay | 10 | 18 | B2 | 5,400 | 2,418.32 | 44.78 | 2,981.68 | 55.22 |
| clay | 10 | 36 | B4 | 10,800 | 4,649.44 | 43.05 | 6,150.56 | 56.95 |
| clay | 2 | 9 | SS4 rerun (supplemental) | 2,700 | 1,229.04 | 45.52 | 1,470.96 | 54.48 |
| clay | 2 | 36 | B6 | 10,800 | 4,799.10 | 44.44 | 6,000.90 | 55.56 |

At 10 %, the share of the rain that leaves at the outlet falls with length: from 14.72 % to 12.48 % in loam, and from 46.07 % to 43.05 % in clay. This is not an effect of length alone. Thus the nine-unit result does not scale to 36 units by multiplication (12.48 % against 14.72 % in loam, 43.05 % against 46.07 % in clay).

The start differs with the length. A longer strip keeps the start of its last nine units, not the same upslope profile. With c = sqrt(1 − S²), the height of the table above the base is 0.35 + (x − (N − 4.5))·S/c meters (registration §2.2). Thus the upslope soil of a longer strip starts drier. A unit of one length is not comparable with the same unit of another length.

At nine units and 2 %, Q and ΔW come from the reruns and are supplemental (§7 (a)). The walls there come from the ledger of the sloped test.

## 4. Part C: the downslope end (A8)

The open end is a fixed-pressure reservoir at the start's table just outside the end. It is not a seepage face and not a drain.

| Pair | Reach [units] | Unit readings | Over 1 | Units with a reading over 1 | End readings | End over 1 |
|---|---|---|---|---|---|---|
| loam, 9 units | 1 | 99 | 8 | u9 | 6 | 6 |
| clay, 9 units | 2 | 99 | 9 | u8, u9 | 6 | 4 |
| loam, 36 units | 1 | 396 | 8 | u36 | 6 | 5 |
| clay, 36 units | 2 | 396 | 7 | u35, u36 | 6 | 0 |

- The choice of the end condition changes the last unit (loam) or the last two units (clay) by more than a mark. The reach is the same at 9 and at 36 units.
- This reach is a result for this storm, this start, a 10 % slope, this end idealization and these marks.
- In part C, t10, t50 and t90 of both runs are against the closed run's final outflow.
- The largest changes are on C + I of the last unit: e is 14.4 to 14.5 in loam and 13.5 to 13.8 in clay.
- Registration §1 expected a change of more than a mark in the last units of clay, and less change in loam. The reach of loam is shorter. But its last unit also changes by more than a mark. On C + I and on the water passed on, the e of loam is larger than that of clay. On F and X out, the e of clay is larger.
- The outlet readings change too. At 9 units, 6 of the 6 end readings of loam are over 1 mark, and 4 of those of clay. At 36 units, the counts are 5 in loam and 0 in clay.
- In loam at 9 units, the end's t90 is "not reached": the open run never reaches 90 % of the final outflow of the closed run.

| Pair | B_out [L/m] | B_in [L/m] | B [L/m] | B [% of rain] |
|---|---|---|---|---|
| loam 9 | 106.79 | 1.2e−13 | 106.79 | 3.96 |
| clay 9 | 91.55 | 6.66e−14 | 91.55 | 3.39 |
| loam 36 | 107.69 | 3.9e−13 | 107.69 | 1.00 |
| clay 36 | 94.20 | 7.61e−14 | 94.20 | 0.87 |

| Pair | End | Q [L/m] | Q [% of rain] | ΔW [L/m] |
|---|---|---|---|---|
| loam 9 | open − closed | −72.56 | −2.69 | −34.23 |
| clay 9 | open − closed | −42.38 | −1.57 | −49.16 |
| loam 36 | open − closed | −73.36 | −0.68 | −34.34 |
| clay 36 | open − closed | −43.42 | −0.40 | −50.78 |

| Pair | Q, open [L/m] | B, open [L/m] | Q + B, open [L/m] | Q + B, closed [L/m] | Open − closed [L/m] |
|---|---|---|---|---|---|
| loam 9 | 324.92 | 106.79 | 431.71 | 397.48 | 34.23 |
| clay 9 | 1,201.55 | 91.55 | 1,293.10 | 1,243.94 | 49.16 |
| loam 36 | 1,274.85 | 107.69 | 1,382.55 | 1,348.21 | 34.34 |
| clay 36 | 4,606.01 | 94.20 | 4,700.21 | 4,649.44 | 50.78 |

- The water moves outward only: B_in is at most 3.9e−13 L/m.
- B is between 91.55 and 107.69 L/m and does not grow much with length. Thus its share of the rain falls: from 3.96 % to 1.00 % in loam, and from 3.39 % to 0.87 % in clay.
- With the open end, Q and ΔW are lower in all four pairs.
- But the total export Q + B is higher than with the closed end: by 34.23, 49.16, 34.34 and 50.78 L/m (loam 9, clay 9, loam 36, clay 36). Thus the open end lowers the outlet outflow and raises the total export.

## 5. Part D: the features' effect (A9)

Each strip with fills is compared with the same strip without them: nine units, the same mesh, start pressure, slope and storm. In the control, the fill cells hold the surrounding soil. Thus the start pressure is equal, but the start water is not.

The 10 % columns come from `read_strip.json`. **The 2 % columns are supplemental.** They come from `part_d_2pct.json`, from reruns of SS1 and SS4 chosen after the results were seen (§7 (a)). The registered reader gives no comparison at 2 %. pids-5d ruled on the reruns on 2026-12-25 between 22:25 and 22:28 EST, before the first rerun's launch (`reviewer/reviewer_notes.json`).

| [L/m] unless said | loam 10 % | clay 10 % | loam 2 % (supplemental) | clay 2 % (supplemental) |
|---|---|---|---|---|
| Q, features | 397.48 | 1,243.94 | 378.18 | 1,229.04 |
| Q, control | 1,249.76 | 1,871.36 | 1,238.24 | 1,863.06 |
| Q, features − control | −852.28 | −627.42 | −860.06 | −634.01 |
| Q, difference [% of rain] | −31.57 | −23.24 | −31.85 | −23.48 |
| ΔW, features − control | 852.28 | 627.42 | 860.06 | 634.01 |
| Peak rate [L/d per m], features | 1,590 | 2,952 | 1,555 | 2,929 |
| Peak rate [L/d per m], control | 2,266 | 3,213 | 2,249 | 3,213 |
| t10 [d], features | 0.315 | 0.188 | 0.320 | 0.191 |
| t10 [d], control | 0.102 | 0.073 | 0.103 | 0.074 |
| t50 [d], features | 0.466 | 0.384 | 0.470 | 0.386 |
| t50 [d], control | 0.324 | 0.307 | 0.325 | 0.308 |
| t90 [d], features | 0.575 | 0.558 | 0.576 | 0.559 |
| t90 [d], control | 0.545 | 0.542 | 0.546 | 0.542 |

In this table, t10, t50 and t90 are each against the run's own final outflow. The two runs of a comparison end with different volumes. Thus "later" compares crossings of different volumes.

- With the fills, the outlet outflow at 10 % is lower by 852.28 L/m (31.57 % of the rain) in loam and 627.42 L/m (23.24 %) in clay.
- Supplemental, at 2 %: it is lower by 860.06 L/m (31.85 %) in loam and 634.01 L/m (23.48 %) in clay.
- ΔW at 0.9 d is higher by the same amounts. The surface water does not differ.
- The peak rate is lower, and t10, t50 and t90 are later.
- Every unit of the strip with fills gains more water than the same unit of the control (A9, per unit).

This is the effect of the fills in this model, for one geometry, one storm and one start. It rests on the totals of a code whose split of the intake is not established, and on no field data.

## 6. Part E: the lowered start table (A10)

The start formula uses 0.15 m in place of 0.35 m, so the table is 0.20 m lower everywhere. The runs have nine units at 10 %.

| Soil | Row | Q [L/m] | Q [% of rain] | ΔW [L/m] |
|---|---|---|---|---|
| loam | lowered table, features | 387.88 | 14.37 | 2,312.12 |
| loam | registered table, features | 397.48 | 14.72 | 2,302.52 |
| loam | lowered − registered | −9.60 | −0.36 | 9.60 |
| loam | features' effect, lowered table | −859.85 | −31.85 | 859.85 |
| loam | features' effect, registered table | −852.28 | −31.57 | 852.28 |
| loam | features' effect, lowered − registered | −7.57 | −0.28 | 7.57 |
| clay | lowered table, features | 1,228.36 | 45.49 | 1,471.64 |
| clay | registered table, features | 1,243.94 | 46.07 | 1,456.06 |
| clay | lowered − registered | −15.58 | −0.58 | 15.58 |
| clay | features' effect, lowered table | −641.25 | −23.75 | 641.25 |
| clay | features' effect, registered table | −627.42 | −23.24 | 627.42 |
| clay | features' effect, lowered − registered | −13.83 | −0.51 | 13.83 |

- With the lowered table, the outlet outflow of the strip with fills falls by 9.60 L/m in loam and by 15.58 L/m in clay.
- The effect of the features on the outflow is −859.85 L/m in loam and −641.25 L/m in clay. At the registered table, it is −852.28 and −627.42 L/m.
- Part E tries one lower table only, at nine units and 10 %. It supports no general statement on antecedent wetness.

## 7. Deviations and approvals

**The run table.** Arik answered "Approved, please proceed" to the question "Do you approve the run table (22 runs, about 25 hours projected, 40-hour budget), to start with the verification now?". pids-5d relayed this on 2026-12-24 06:23 EST. `reviewer/reviewer_notes.json` holds this approval and Arik's two later answers to pids-5d.

### (a) Part D at 2 % comes from reruns, decided after the results were seen

- The registration names the archived SS1 and SS4 of the sloped test as the comparators of D3 and D4.
- These archives come from fa1e52a. They do not hold five series that K5 requires: `B_out`, `B_in`, `B_out_step`, `B_in_step` and `dp_step_max`. Thus they fail K5, and `read_strip.json` gives no part D number at 2 %.
- The saved-data check of §4 reports missing items. This check is a report, not a gate (§9.2 (7)). The items are:
  - the settings `anchor`, `x0`, `z_table`, `open_end_H` and `features`
  - the file `start.npz`
  - the series `B_out_step` and `B_in_step`.
- This is a fault of the registration, as its author pids-5d states: it named comparators that cannot meet the saved data of §4.
- After the results of the runs were seen, pids-5d decided to rerun SS1 and SS4 at f9dc404.
- pids-5d ruled on the reruns on 2026-12-25 between 22:25 and 22:28 EST, before the first rerun's launch.
- Both reruns are identical to their archives under the registered comparison contract (§2, K1), and pass K0, K4 and K5. They took 623 s and 1,769 s.
- The script that ran is `deviation_partD_2pct/part_d_2pct.py` in the run folder (sha256 `e30f61aa8f89fd123466d0513d92b0b43176145fc8fd10cb0f56bcec141c17ab`). It made `part_d_2pct.json`.
  - The commit of this record adds the same file as `reading_strip/part_d_2pct.py`.
  - The script holds the absolute path of the code folder.
- `read_strip.json` stays as the reader wrote it.

### (b) B4 and B6 ran over 1.5 times the table, on Arik's approval

- After B1 and B2, the refitted projections were 23,079 s (B4) and 21,786 s (B6), 1.54 times the table. Rule 4 of §7 of the registration stops such a launch.
- pids-5d relayed the question "Do you approve launching B4 and B6 at the new projections?" and the answer "Approve both (Recommended)". The answer came on 2026-12-24 between 12:05 and 19:15 EST.
- The approval covers these two runs only, with no higher cap.
- B4 took 1.70 times the table and B6 took 1.61 times. Both stayed under their cap.

### (c) C4: the registered rule allowed it, and the reviewer held it

**The registered rule.** The registered formula projects C4 at 21,664 s, 1.45 times the table. Rule 4 allows a launch at this value. Thus no rule-4 override was needed or recorded, and the launch did not depart from §9.2 (17).

**The reviewer's hold.** From the measured wall of B4, the projection is 23,819 s, 1.59 times the table. pids-5d held C4 on this value. This hold is stricter than the registered rule, and it is the reviewer's own.

**Arik's two answers.**

- The builder (pids-03) asked Arik for a yes or no on C4. Arik answered: "ok, report when they're done" (2026-12-25 16:32 EST). The builder read this as yes and started C4 at 16:33, while pids-5d held it. `approval_C4.json` holds this answer and the builder's reading.
- pids-5d asked "Do you approve launching C4?". Arik answered "Approve C4 (Recommended)", between 11:00 and 17:05 EST. pids-5d saw the answer at 17:05, after the start. `reviewer/reviewer_notes.json` holds it.

C4 took 21,039 s, 1.41 times the table.

| Run | Projection | Projected [s] | Table [s] | Projected / table | Rule 4 (1.5 × table) | Wall [s] | Wall / table | Wall / cap |
|---|---|---|---|---|---|---|---|---|
| B4 | refit | 23,079 | 14,960 | 1.54 | stops the launch | 25,376 | 1.70 | 0.88 |
| B6 | refit | 21,786 | 14,120 | 1.54 | stops the launch | 22,704 | 1.61 | 0.79 |
| C4 | registered formula | 21,664 | 14,960 | 1.45 | allows the launch | 21,039 | 1.41 | 0.73 |
| C4 | from B4's measured wall | 23,819 | 14,960 | 1.59 | not registered: the reviewer's hold | 21,039 | 1.41 | 0.73 |

### (d) Time without a run

- On 2026-12-24, nothing ran from 13:46 to 19:17 EST. pids-5d had a question open with Arik, on B4 and B6. It did not process the builder's message on group (iii), A4 and A2, until the answer came. The acceptance arrived at 19:16, with the approval for B4 and B6.
- On 2026-12-25, C4 waited for the approval from 12:10 to 16:33 EST.

### (e) Preliminary values before the reader

- Before the reader ran, pids-5d computed preliminary values of parts C, D and E from the `summary.json` files, for Arik. The numbers in this record come from the reader and the files named above.

### (f) One lapse in the order of the build

- In `strip_k1.py`, the tests and the code were written in the same step. The tests did not run before the code (registration §9.1).

### (g) The reviewer's recomputation and §8

§8 of the registration asks for a recomputation from the raw series, independent of the reader. It names K2 for one soil, the reach for one run and part D's differences for one pair.

After draft 2, pids-5d recomputed these from `series.npz` only (`reviewer/series_recompute.py` and `.out`):

- K2 in loam (A1 against SS2): all 105 e. The largest difference from the reader is 2.20e−14.
- Part C in clay at nine units (C2 against SS5): all 105 e. The largest difference is 1.75e−14, and the reach is 2.
- Part D in loam at 10 %: Q of both runs, the difference and the share, t10, t50, t90 and the peak. They are equal to the reader's values at the printed digits.

It did not recompute part D's ΔW, surface-water and B differences from the series. Thus §8 is met for K2 and the reach, and for part D's Q only.

The second, weaker check (`reviewer/my_strip_check.py`) takes the readings, the per-unit maxima and the peak from each `summary.json`. It takes only the crossing times from the series.

## 8. Limits

- No 36-unit run has a mesh or step comparator. At 36 units, the only checks are completion, the balances and the presence of the readings.
- K2 is a screen with two mesh levels, at nine units and 10 % only. It cannot show a trend. The loam screen compares F2 with the coarser F1.
- K3 halves the largest step only. It is weak for clay. It does not exclude time-step dependence, and it does not test the stopping tolerance.
- K4 is a completion safeguard. It is not an accuracy test.
- K5 does not catch a value that is not finite in a saved series, a wrong number of columns or a missing ψ_b series (§2).
- In K2 and K3, t95 is the reading closest to its limit in both soils. In loam K2, e is 0.784 of a mark.
- E2 (clay, lowered table) took 1.34 times the table, with 645 failed attempts against 404 in SS5.
- A closed 36-unit clay run takes 6.31 to 7.05 h, and the open-end run takes 5.84 h. The budget is 36 h per storm and site.
- The record covers one storm, one rain rate, one geometry and one start recipe. It covers slopes of 2 % and 10 %, and lengths of 9, 18 and 36 m, not the lengths between them.
- The choice of the end condition changes the last unit (loam) or the last two units (clay) by more than a mark. This is a result for this storm, this start, a 10 % slope, this end idealization and these marks.
- The start is a level table at rest. The upslope soil of a long strip starts unsaturated.
- Nothing is checked against another code. Only constructed checks verify the slope term, the open end and the control.
- The model is 2-D. The small-slope surface convention and the ψ_b proxy stay.
- This record repairs no earlier registered outcome.

## Appendix: tables, generated by `reading_strip/strip_record_tables.py`, not edited

### A1. Inputs

Paths from the run folder `~/parflow-runs/unit2d_strip_tool/`.

| File | sha256 |
|---|---|
| read_strip.json | 346af5ece06dc48f1c66c9aa38ce927f96355b732eba7cda7374db9b3a185b8d |
| deviation_partD_2pct/part_d_2pct.json | c44e1715a4bbe392dfcd13d2775c9966fe4a1267c982caf7532ff1b527ec0ea8 |
| k1_check.json | 7fd6a1786fcbcbe8ebb097bc7c85008d815a67e0d656a3bec7d182d16f96244d |
| ledger.jsonl | 1b267ff1cf11ba53ebcac8836ab008e561e6f5a6cf40faf7a650f52c3831903f |
| approval_B4_B6.json | 8098e1d6c27ebdb136c49219c435c0b92871095b9759c367fe13a5f18b12582a |
| approval_C4.json | 65788173dec36b15c8d6c17b0eac05d34837d44eabbeb284918e73ec2bc008c5 |
| deviation_partD_2pct/part_d_2pct.py | e30f61aa8f89fd123466d0513d92b0b43176145fc8fd10cb0f56bcec141c17ab |
| reviewer/reviewer_notes.json | 88dddb308e29ad155efadf7eda8199e0d18396d44a1e8bb4100e25380938d605 |
| reviewer/my_strip_check.py | d8d46c86b22b89d5e5c647b897e8dccccdf1e3e39ae7ec5bead7ec47a8f63731 |
| reviewer/my_strip_check.out | a1b8911b89e61a1f449be69756f2c72169ad178df9df7c132ee7efc3df5e565c |
| reviewer/series_scan.py | c9719a6904c75d6fb23f986b89ca28a83b658c2d0648ba0151cfbc76e4493602 |
| reviewer/series_scan.out | 70f693fb461a7792f5e6b1aeb4865b3bc4d00e102539aa0360cf21a45bbbf7e3 |
| reviewer/series_recompute.py | 225877d57c9f2174e57f00662f3b38aed02ac8a3e9ef433cb06e5d0a9e54f4c8 |
| reviewer/series_recompute.out | 07df88f8f803161f2b706c1f71c8d1f531091646f7200b77317848a644695ea3 |

### A2. K1, verification (k1_check.json; Newton iterations from each run's steps.csv)

(a) Regression through the built code, and the summary's site totals against the files' [L/m]:

| Run | Identical | K0 | Site totals, largest difference | Passes |
|---|---|---|---|---|
| SS2 | yes | yes | 0 | yes |
| SS5 | yes | yes | 0 | yes |
| S1 | yes | yes | – | yes |
| rest_strip3_loam_F2 | yes | yes | – | yes |
| rest_strip3_clay_F1 | yes | yes | – | yes |

(b) Suite and V1–V7, with (c), (f) and (h)'s material test in the suite: exit 0, capped: no, passes: yes.

(d), (e), (h) Rest runs:

| Item | Soil, mesh | Accepted steps | Newton iterations | Failed | Largest change per step [m] | B_out [L/m] | B_in [L/m] | Passes |
|---|---|---|---|---|---|---|---|---|
| d closed | loam_F2 | 423 | 0 | 0 | 0 | 0 | 0 | yes |
| d closed | clay_F1 | 423 | 0 | 0 | 0 | 0 | 0 | yes |
| e open | loam_F2 | 423 | 0 | 0 | 0 | 9.96e−13 | 1.18e−12 | yes |
| e open | clay_F1 | 423 | 0 | 0 | 0 | 5.01e−15 | 7.32e−13 | yes |
| h control | loam_F2 | 423 | 0 | 0 | 0 | 0 | 0 | yes |
| h control | clay_F1 | 423 | 0 | 0 | 0 | 0 | 0 | yes |

(g) Drain-down, three units:

| Soil, mesh | B [L/m] | B_in [L/m] | Accepted steps | Steps not outward | Start potential, error [m] | Failed attempts | Smallest step after a failure [d] | Passes |
|---|---|---|---|---|---|---|---|---|
| loam_F2 | 45.39 | 0 | 424 | 0 | 2.22e−16 | 0 | – | yes |
| clay_F1 | 21.88 | 0 | 438 | 0 | 2.22e−16 | 1 | 0.000177 | yes |

K1 passes: yes. 14 verification runs, 3,346 s of 14,400 s (ledger).

### A3. Every strip run: K0, K4, K5 (read_strip.json; SS1 and SS4 are the reruns, part_d_2pct.json)

K0: the domain's worst imbalance with its limit, and the worst unit region's and fill's imbalance as a share of its own limit.

| Run | Name | Domain [L/m] | Limit [L/m] | Unit, share of limit | Fill, share of limit | Wall [s] | Cap [s] | Smallest step after a failure [d] | Units read | Readings missing | Valid |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A1 | loam_F1_N9_S0.1 | 8.77e−07 | 2.7 | 4.45e−07 | 1.85e−07 | 106 | 10,800 | – | 9 | 0 | yes |
| A3 | loam_F2_N9_S0.1_dt0.5 | 7.32e−07 | 2.7 | 5.48e−07 | 1.58e−07 | 786 | 10,800 | – | 9 | 0 | yes |
| D1 | loam_F2_N9_S0.1_control | 1.45e−06 | 2.7 | 6.61e−07 | – | 358 | 10,800 | 0.000937 | 9 | 0 | yes |
| D2 | clay_F1_N9_S0.1_control | 9.28e−06 | 2.7 | 6.08e−06 | – | 409 | 10,800 | 1.84e−05 | 9 | 0 | yes |
| D3 | loam_F2_N9_S0.02_control | 4.26e−06 | 2.7 | 1.63e−06 | – | 325 | 10,800 | – | 9 | 0 | yes |
| D4 | clay_F1_N9_S0.02_control | 1.68e−05 | 2.7 | 6.83e−06 | – | 447 | 10,800 | 5.25e−05 | 9 | 0 | yes |
| E1 | loam_F2_N9_S0.1_low | 4e−07 | 2.7 | 2.78e−07 | 1.47e−07 | 608 | 10,800 | – | 9 | 0 | yes |
| E2 | clay_F1_N9_S0.1_low | 3.9e−05 | 2.7 | 2.87e−05 | 2.56e−07 | 2,506 | 10,800 | 4.09e−06 | 9 | 0 | yes |
| E3 | loam_F2_N9_S0.1_low_control | 1.87e−06 | 2.7 | 7.49e−07 | – | 357 | 10,800 | 0.000625 | 9 | 0 | yes |
| E4 | clay_F1_N9_S0.1_low_control | 1.35e−05 | 2.7 | 7.39e−06 | – | 415 | 10,800 | 3.08e−06 | 9 | 0 | yes |
| C1 | loam_F2_N9_S0.1_open | 5.69e−07 | 2.7 | 3.86e−07 | 1.74e−07 | 603 | 10,800 | – | 9 | 0 | yes |
| C2 | clay_F1_N9_S0.1_open | 1.09e−05 | 2.7 | 4.25e−06 | 2.4e−07 | 1,755 | 10,800 | 3.98e−06 | 9 | 0 | yes |
| B1 | loam_F2_N18_S0.1 | 8.57e−07 | 5.4 | 4.04e−07 | 1.26e−07 | 1,439 | 14,400 | – | 18 | 0 | yes |
| B2 | clay_F1_N18_S0.1 | 0.000101 | 5.4 | 1.69e−05 | 2.71e−07 | 6,569 | 14,400 | 3.81e−06 | 18 | 0 | yes |
| A4 | clay_F1_N9_S0.1_dt0.5 | 3.23e−05 | 2.7 | 7.41e−06 | 2.42e−07 | 1,866 | 10,800 | 4.06e−06 | 9 | 0 | yes |
| A2 | clay_F2_N9_S0.1 | 2.45e−07 | 2.7 | 1.18e−07 | 1.19e−07 | 4,362 | 21,600 | 1.57e−05 | 9 | 0 | yes |
| B3 | loam_F2_N36_S0.1 | 1.7e−06 | 10.8 | 3.92e−07 | 2.16e−07 | 4,350 | 28,800 | 0.000822 | 36 | 0 | yes |
| B5 | loam_F2_N36_S0.02 | 1.52e−06 | 10.8 | 2.99e−07 | 2.32e−07 | 3,956 | 28,800 | 0.000248 | 36 | 0 | yes |
| B4 | clay_F1_N36_S0.1 | 3.45e−05 | 10.8 | 4.1e−06 | 1.86e−07 | 25,376 | 28,800 | 3.68e−06 | 36 | 0 | yes |
| B6 | clay_F1_N36_S0.02 | 7.64e−06 | 10.8 | 1.25e−06 | 2.73e−07 | 22,704 | 28,800 | 3.78e−06 | 36 | 0 | yes |
| C3 | loam_F2_N36_S0.1_open | 1.74e−06 | 10.8 | 4.04e−07 | 2.31e−07 | 4,327 | 28,800 | 0.00069 | 36 | 0 | yes |
| C4 | clay_F1_N36_S0.1_open | 5.72e−05 | 10.8 | 5.12e−06 | 1.87e−07 | 21,039 | 28,800 | 3.64e−06 | 36 | 0 | yes |
| SS2 | strip_loam_long_F2_S0.1 | 4.13e−07 | 2.7 | 2.94e−07 | 1.57e−07 | 607 | 3,600 | – | 9 | 0 | yes |
| SS5 | strip_clay_long_F1_S0.1 | 0.000121 | 2.7 | 3.57e−05 | 2.41e−07 | 1,871 | 3,600 | 3.81e−06 | 9 | 0 | yes |
| SS1 rerun | strip_loam_long_F2_S0.02 | 6.8e−07 | 2.7 | 3.28e−07 | 2.76e−07 | 623 | 3,600 | 0.0003 | 9 | 0 | yes |
| SS4 rerun | strip_clay_long_F1_S0.02 | 1.54e−05 | 2.7 | 7.75e−06 | 1.95e−07 | 1,769 | 3,600 | 3.93e−06 | 9 | 0 | yes |

The archived SS1 (read_strip.json): fails K5; missing series B_out, series B_in, series B_out_step, series B_in_step, series dp_step_max.

The archived SS4 (read_strip.json): fails K5; missing series B_out, series B_in, series B_out_step, series B_in_step, series dp_step_max.

### A4. K2, the mesh screen: A1 against SS2 (loam), SS5 against A2 (clay) (read_strip.json)

- loam: 105 readings, 0 over 1, largest e 0.784 (u2 t95).
- clay: 105 readings, 0 over 1, largest e 0.305 (u2 t95).

Largest e per reading over the nine units (the unit that has it); the end's readings are the outlet's:

| Reading | loam | clay |
|---|---|---|
| F@storm | 0.32 (u1) | 0.105 (u9) |
| CI@storm | 0.0782 (u1) | 0.0481 (u2) |
| passed_on@storm | 0.34 (u1) | 0.0539 (u2) |
| Xout@storm | 0.399 (u1) | 0.14 (u9) |
| F@end | 0.334 (u1) | 0.108 (u8) |
| CI@end | 0.0785 (u1) | 0.0485 (u2) |
| passed_on@end | 0.34 (u1) | 0.054 (u2) |
| Xout@end | 0.358 (u1) | 0.189 (u9) |
| Sf_max | 0.000548 (u2) | 0.000588 (u1) |
| psi_b_max | 0.0423 (u9) | 0.0435 (u5) |
| t95 | 0.784 (u2) | 0.305 (u2) |
| end outlet@storm | 0.282 | 0.0345 |
| end outlet@end | 0.282 | 0.0345 |
| end peak | 0.0263 | 0.0156 |
| end t10 | 0.389 | 0.194 |
| end t50 | 0.281 | 0.0948 |
| end t90 | 0.281 | 0.0657 |

### A5. K3, the largest step halved: A3 against SS2 (loam), A4 against SS5 (clay) (read_strip.json)

- loam: 105 readings, 0 over 0.25, largest e 0.0796 (u1 t95).
- clay: 105 readings, 0 over 0.25, largest e 0.00468 (u9 t95).

Largest e per reading over the nine units (the unit that has it); the end's readings are the outlet's:

| Reading | loam | clay |
|---|---|---|
| F@storm | 0.00171 (u1) | 0.00182 (u2) |
| CI@storm | 0.000638 (u8) | 0.000833 (u8) |
| passed_on@storm | 0.0011 (u9) | 0.000452 (u8) |
| Xout@storm | 0.00213 (u1) | 0.0024 (u2) |
| F@end | 0.00162 (u3) | 0.0021 (u3) |
| CI@end | 0.000651 (u8) | 0.000986 (u8) |
| passed_on@end | 0.00119 (u9) | 0.000661 (u8) |
| Xout@end | 0.00676 (u3) | 0.00198 (u3) |
| Sf_max | 1.63e−05 (u1) | 8.12e−09 (u9) |
| psi_b_max | 0.00221 (u1) | 6.39e−06 (u9) |
| t95 | 0.0796 (u1) | 0.00468 (u9) |
| end outlet@storm | 0.0011 | 0.000431 |
| end outlet@end | 0.00119 | 0.000627 |
| end peak | 0.00841 | 0.000126 |
| end t10 | 0.0233 | 0.000962 |
| end t50 | 0.0038 | 0.000806 |
| end t90 | 0.00143 | 0.000738 |

### A6. Costs of the 22 runs (read_strip.json; table values from strip_runs.py; projections from the ledger)

| Run | Cells | Accepted | Failed | By reason | Fallback: accepted / all | Iterations: accepted / all | Steps over 0.00125 d [%] | Event time in them [%] | Smallest step after a failure [d] |
|---|---|---|---|---|---|---|---|---|---|
| A1 | 24,948 | 477 | 0 | – | 0 / 0 | 2,366 / 2,366 | 73.58 | 90.64 | – |
| A3 | 99,792 | 842 | 0 | – | 2 / 2 | 3,789 / 3,789 | 0.00 | 0.00 | – |
| D1 | 99,792 | 416 | 2 | iterations 2 | 0 / 0 | 1,663 / 1,703 | 85.10 | 97.25 | 0.000937 |
| D2 | 24,948 | 1,649 | 7 | iterations 7 | 6 / 6 | 9,272 / 9,412 | 7.94 | 35.70 | 1.84e−05 |
| D3 | 99,792 | 398 | 0 | – | 0 / 0 | 1,561 / 1,561 | 89.45 | 98.29 | – |
| D4 | 24,948 | 1,785 | 2 | iterations 2 | 9 / 9 | 10,240 / 10,280 | 9.58 | 43.39 | 5.25e−05 |
| E1 | 99,792 | 559 | 0 | – | 0 / 0 | 2,907 / 2,907 | 64.04 | 89.42 | – |
| E2 | 24,948 | 3,623 | 645 | iterations 7, ptc iterations 638 | 30 / 668 | 20,407 / 63,558 | 0.55 | 4.12 | 4.09e−06 |
| E3 | 99,792 | 413 | 2 | iterations 2 | 0 / 0 | 1,655 / 1,695 | 85.71 | 97.48 | 0.000625 |
| E4 | 24,948 | 1,626 | 5 | iterations 5 | 4 / 4 | 9,416 / 9,516 | 8.12 | 36.08 | 3.08e−06 |
| C1 | 99,792 | 553 | 0 | – | 1 / 1 | 2,879 / 2,879 | 63.29 | 88.02 | – |
| C2 | 24,948 | 3,167 | 393 | iterations 1, ptc iterations 392 | 20 / 412 | 18,247 / 44,692 | 0.92 | 6.33 | 3.98e−06 |
| B1 | 199,584 | 617 | 0 | – | 1 / 1 | 3,335 / 3,335 | 59.32 | 86.63 | – |
| B2 | 49,896 | 4,673 | 853 | iterations 11, ptc iterations 842 | 23 / 865 | 25,334 / 82,128 | 0.47 | 4.09 | 3.81e−06 |
| A4 | 24,948 | 3,500 | 405 | iterations 2, ptc iterations 403 | 17 / 420 | 20,277 / 47,474 | 0.00 | 0.00 | 4.06e−06 |
| A2 | 99,792 | 3,570 | 9 | iterations 9 | 0 / 0 | 21,831 / 22,011 | 0.00 | 0.00 | 1.57e−05 |
| B3 | 399,168 | 811 | 8 | iterations 8 | 1 / 1 | 4,758 / 4,918 | 43.28 | 75.70 | 0.000822 |
| B5 | 399,168 | 812 | 3 | iterations 3 | 0 / 0 | 4,500 / 4,560 | 46.80 | 82.85 | 0.000248 |
| B4 | 99,792 | 6,961 | 1,869 | iterations 18, ptc iterations 1851 | 34 / 1,885 | 33,354 / 157,876 | 0.20 | 2.97 | 3.68e−06 |
| B6 | 99,792 | 6,547 | 1,684 | iterations 16, ptc iterations 1668 | 33 / 1,701 | 30,591 / 142,789 | 0.55 | 9.47 | 3.78e−06 |
| C3 | 399,168 | 803 | 14 | iterations 14 | 1 / 1 | 4,607 / 4,887 | 43.09 | 75.03 | 0.00069 |
| C4 | 99,792 | 6,070 | 1,521 | iterations 13, ptc iterations 1508 | 29 / 1,537 | 29,605 / 130,957 | 0.40 | 5.54 | 3.64e−06 |
| SS2 rerun (K1) | 99,792 | 555 | 0 | – | 0 / 0 | 2,902 / 2,902 | 59.64 | 84.81 | – |
| SS5 rerun (K1) | 24,948 | 3,515 | 404 | iterations 7, ptc iterations 397 | 29 / 426 | 20,757 / 47,740 | 0.60 | 4.22 | 3.81e−06 |
| SS1 rerun (part D) | 99,792 | 555 | 2 | iterations 2 | 0 / 0 | 2,945 / 2,985 | 65.41 | 89.40 | 0.0003 |
| SS4 rerun (part D) | 24,948 | 3,081 | 424 | iterations 10, ptc iterations 414 | 16 / 430 | 17,459 / 45,728 | 1.40 | 10.87 | 3.93e−06 |
| SS1 archived (68de303) | 99,792 | 555 | 2 | iterations 2 | 0 / 0 | 2,945 / 2,985 | 65.41 | 89.40 | 0.0003 |
| SS4 archived (68de303) | 24,948 | 3,081 | 424 | iterations 10, ptc iterations 414 | 16 / 430 | 17,459 / 45,728 | 1.40 | 10.87 | 3.93e−06 |

| Run | Wall [s] | Table [s] | Projection at launch [s] | Wall / table | Wall / projection | Wall / cap | Wall [h] | Peak memory [MB] |
|---|---|---|---|---|---|---|---|---|
| A1 | 106 | 130 | 130 | 0.81 | 0.81 | 0.01 | 0.03 | 131 |
| A3 | 786 | 1,230 | 1,230 | 0.64 | 0.64 | 0.07 | 0.22 | 365 |
| D1 | 358 | 620 | 620 | 0.58 | 0.58 | 0.03 | 0.10 | 344 |
| D2 | 409 | 1,870 | 1,870 | 0.22 | 0.22 | 0.04 | 0.11 | 149 |
| D3 | 325 | 620 | 620 | 0.52 | 0.52 | 0.03 | 0.09 | 344 |
| D4 | 447 | 1,770 | 1,770 | 0.25 | 0.25 | 0.04 | 0.12 | 145 |
| E1 | 608 | 620 | 620 | 0.98 | 0.98 | 0.06 | 0.17 | 348 |
| E2 | 2,506 | 1,870 | 1,870 | 1.34 | 1.34 | 0.23 | 0.70 | 172 |
| E3 | 357 | 620 | 620 | 0.58 | 0.58 | 0.03 | 0.10 | 350 |
| E4 | 415 | 1,870 | 1,870 | 0.22 | 0.22 | 0.04 | 0.12 | 147 |
| C1 | 603 | 620 | 620 | 0.97 | 0.97 | 0.06 | 0.17 | 352 |
| C2 | 1,755 | 1,870 | 1,870 | 0.94 | 0.94 | 0.16 | 0.49 | 187 |
| B1 | 1,439 | 1,740 | 1,740 | 0.83 | 0.83 | 0.10 | 0.40 | 648 |
| B2 | 6,569 | 5,290 | 5,290 | 1.24 | 1.24 | 0.46 | 1.82 | 292 |
| A4 | 1,866 | 3,740 | 3,740 | 0.50 | 0.50 | 0.17 | 0.52 | 182 |
| A2 | 4,362 | 7,500 | 7,500 | 0.58 | 0.58 | 0.20 | 1.21 | 366 |
| B3 | 4,350 | 4,930 | 3,366 | 0.88 | 1.29 | 0.15 | 1.21 | 1,279 |
| B5 | 3,956 | 4,970 | 3,399 | 0.80 | 1.16 | 0.14 | 1.10 | 1,302 |
| B4 | 25,376 | 14,960 | 23,079 | 1.70 | 1.10 | 0.88 | 7.05 | 542 |
| B6 | 22,704 | 14,120 | 21,786 | 1.61 | 1.04 | 0.79 | 6.31 | 554 |
| C3 | 4,327 | 4,930 | 3,297 | 0.88 | 1.31 | 0.15 | 1.20 | 1,492 |
| C4 | 21,039 | 14,960 | 21,664 | 1.41 | 0.97 | 0.73 | 5.84 | 557 |
| SS2 rerun (K1) | 607 | – | – | – | – | – | 0.17 | 350 |
| SS5 rerun (K1) | 1,871 | – | – | – | – | – | 0.52 | 172 |
| SS1 rerun (part D) | 623 | – | – | – | – | – | 0.17 | 355 |
| SS4 rerun (part D) | 1,769 | – | – | – | – | – | 0.49 | 173 |
| SS1 archived (68de303) | 622 | – | – | – | – | – | 0.17 | – |
| SS4 archived (68de303) | 1,765 | – | – | – | – | – | 0.49 | – |

The 22 runs: 104,664 s (29.1 h). The deviation's two reruns: 2,393 s (ledger). Together 107,057 s of 144,000 s.

### A7. Part B: cost growth and runoff share by length (read_strip.json; the 2 % nine-unit Q and ΔW are supplemental, from part_d_2pct.json)

| log2 of the wall ratio | loam | clay |
|---|---|---|
| 9 to 18 | 1.23 | 1.81 |
| 18 to 36 | 1.60 | 1.95 |
| 9 to 36 (two doublings, at 2 %) | 2.67 | 3.69 |

The walls behind the ratios; SS1, SS2, SS4 and SS5 are the sloped test's archived runs:

| Ratio | loam: walls [s] | clay: walls [s] |
|---|---|---|
| 9 to 18 | SS2 616, B1 1,439 | SS5 1,870, B2 6,569 |
| 18 to 36 | B1 1,439, B3 4,350 | B2 6,569, B4 25,376 |
| 9 to 36 (two doublings, at 2 %) | SS1 622, B5 3,956 | SS4 1,765, B6 22,704 |

| Soil | Slope [%] | Units | Run | Rain [L/m] | Q [L/m] | Q [% of rain] | ΔW [L/m] | ΔW [% of rain] |
|---|---|---|---|---|---|---|---|---|
| loam | 10 | 9 | SS2 | 2,700 | 397.48 | 14.72 | 2,302.52 | 85.28 |
| loam | 10 | 18 | B1 | 5,400 | 736.61 | 13.64 | 4,663.39 | 86.36 |
| loam | 10 | 36 | B3 | 10,800 | 1,348.21 | 12.48 | 9,451.79 | 87.52 |
| loam | 2 | 9 | SS1 rerun (supplemental) | 2,700 | 378.18 | 14.01 | 2,321.82 | 85.99 |
| loam | 2 | 36 | B5 | 10,800 | 1,389.24 | 12.86 | 9,410.76 | 87.14 |
| clay | 10 | 9 | SS5 | 2,700 | 1,243.94 | 46.07 | 1,456.06 | 53.93 |
| clay | 10 | 18 | B2 | 5,400 | 2,418.32 | 44.78 | 2,981.68 | 55.22 |
| clay | 10 | 36 | B4 | 10,800 | 4,649.44 | 43.05 | 6,150.56 | 56.95 |
| clay | 2 | 9 | SS4 rerun (supplemental) | 2,700 | 1,229.04 | 45.52 | 1,470.96 | 54.48 |
| clay | 2 | 36 | B6 | 10,800 | 4,799.10 | 44.44 | 6,000.90 | 55.56 |

### A8. Part C: open end against closed (read_strip.json)

In this part t10, t50 and t90 of both runs are against the closed run's final outflow.

| Pair | Reach [units] | Unit readings | Over 1 | Units with a reading over 1 | End readings | End over 1 |
|---|---|---|---|---|---|---|
| loam, 9 units | 1 | 99 | 8 | u9 | 6 | 6 |
| clay, 9 units | 2 | 99 | 9 | u8, u9 | 6 | 4 |
| loam, 36 units | 1 | 396 | 8 | u36 | 6 | 5 |
| clay, 36 units | 2 | 396 | 7 | u35, u36 | 6 | 0 |

Largest e per reading (the unit that has it):

| Reading | loam 9 | clay 9 | loam 36 | clay 36 |
|---|---|---|---|---|
| F@storm | 2.81 (u9) | 4.69 (u9) | 2.83 (u36) | 4.75 (u36) |
| CI@storm | 14.4 (u9) | 13.5 (u9) | 14.5 (u36) | 13.7 (u36) |
| passed_on@storm | 9.12 (u9) | 1.7 (u9) | 2.72 (u36) | 0.464 (u36) |
| Xout@storm | 3.39 (u9) | 6.26 (u9) | 3.42 (u36) | 6.32 (u36) |
| F@end | 2.77 (u9) | 4.75 (u9) | 2.8 (u36) | 4.84 (u36) |
| CI@end | 14.4 (u9) | 13.5 (u9) | 14.5 (u36) | 13.8 (u36) |
| passed_on@end | 9.13 (u9) | 1.7 (u9) | 2.72 (u36) | 0.467 (u36) |
| Xout@end | 2.91 (u9) | 8.65 (u9) | 2.95 (u36) | 9.15 (u36) |
| Sf_max | 5.7e−05 (u9) | 1.83e−05 (u9) | 3.35e−05 (u1) | 3.26e−08 (u4) |
| psi_b_max | 0.0254 (u9) | 0.0223 (u9) | 0.0158 (u36) | 0.0103 (u36) |
| t95 | 0.229 (u9) | 0.00495 (u9) | 0.225 (u36) | 0.00768 (u36) |
| end outlet@storm | 9.12 | 1.7 | 2.72 | 0.464 |
| end outlet@end | 9.13 | 1.7 | 2.72 | 0.467 |
| end peak | 2.31 | 0.727 | 0.614 | 0.192 |
| end t10 | 7.85 | 0.733 | 2.18 | 0.205 |
| end t50 | 8.04 | 1.6 | 2.08 | 0.427 |
| end t90 | not reached | 2.68 | 2.39 | 0.688 |

Every reading over 1 mark:

| Pair | Unit or end | Readings (e) |
|---|---|---|
| loam 9 | u9 | F@storm 2.81, CI@storm 14.4, passed_on@storm 9.12, Xout@storm 3.39, F@end 2.77, CI@end 14.4, passed_on@end 9.13, Xout@end 2.91 |
| loam 9 | end | outlet@storm 9.12, outlet@end 9.13, peak 2.31, t10 7.85, t50 8.04, t90 not reached |
| clay 9 | u8 | Xout@end 1.05 |
| clay 9 | u9 | F@storm 4.69, CI@storm 13.5, passed_on@storm 1.7, Xout@storm 6.26, F@end 4.75, CI@end 13.5, passed_on@end 1.7, Xout@end 8.65 |
| clay 9 | end | outlet@storm 1.7, outlet@end 1.7, t50 1.6, t90 2.68 |
| loam 36 | u36 | F@storm 2.83, CI@storm 14.5, passed_on@storm 2.72, Xout@storm 3.42, F@end 2.8, CI@end 14.5, passed_on@end 2.72, Xout@end 2.95 |
| loam 36 | end | outlet@storm 2.72, outlet@end 2.72, t10 2.18, t50 2.08, t90 2.39 |
| clay 36 | u35 | Xout@end 1.34 |
| clay 36 | u36 | F@storm 4.75, CI@storm 13.7, Xout@storm 6.32, F@end 4.84, CI@end 13.8, Xout@end 9.15 |

Site totals:

| Pair | End | Q [L/m] | Q [% of rain] | ΔW [L/m] | ΔW [% of rain] | Surface change [L/m] | B [L/m] | Sum of F [L/m] | Sum of C + I [L/m] |
|---|---|---|---|---|---|---|---|---|---|
| loam 9 | open | 324.92 | 12.03 | 2,268.29 | 84.01 | 0.00 | 106.79 | 1,597.44 | 2,375.08 |
| loam 9 | closed | 397.48 | 14.72 | 2,302.52 | 85.28 | 0.00 | 0.00 | 1,587.54 | 2,302.52 |
| loam 9 | open − closed | −72.56 | −2.69 | −34.23 | −1.27 | 0.00 | 106.79 | 9.90 | 72.56 |
| clay 9 | open | 1,201.55 | 44.50 | 1,406.90 | 52.11 | 0.00 | 91.55 | 1,120.14 | 1,498.45 |
| clay 9 | closed | 1,243.94 | 46.07 | 1,456.06 | 53.93 | 0.00 | 0.00 | 1,108.27 | 1,456.06 |
| clay 9 | open − closed | −42.38 | −1.57 | −49.16 | −1.82 | 0.00 | 91.55 | 11.87 | 42.38 |
| loam 36 | open | 1,274.85 | 11.80 | 9,417.45 | 87.20 | 0.00 | 107.69 | 6,550.06 | 9,525.15 |
| loam 36 | closed | 1,348.21 | 12.48 | 9,451.79 | 87.52 | 0.00 | 0.00 | 6,539.94 | 9,451.79 |
| loam 36 | open − closed | −73.36 | −0.68 | −34.34 | −0.32 | 0.00 | 107.69 | 10.12 | 73.36 |
| clay 36 | open | 4,606.01 | 42.65 | 6,099.79 | 56.48 | 0.00 | 94.20 | 4,705.26 | 6,193.99 |
| clay 36 | closed | 4,649.44 | 43.05 | 6,150.56 | 56.95 | 0.00 | 0.00 | 4,692.94 | 6,150.56 |
| clay 36 | open − closed | −43.42 | −0.40 | −50.78 | −0.47 | 0.00 | 94.20 | 12.31 | 43.42 |

Water through the open end:

| Pair | B_out [L/m] | B_in [L/m] | B [L/m] | B [% of rain] |
|---|---|---|---|---|
| loam 9 | 106.79 | 1.2e−13 | 106.79 | 3.96 |
| clay 9 | 91.55 | 6.66e−14 | 91.55 | 3.39 |
| loam 36 | 107.69 | 3.9e−13 | 107.69 | 1.00 |
| clay 36 | 94.20 | 7.61e−14 | 94.20 | 0.87 |

Total export: the surface outflow Q at the outlet plus the net water B through the open end (0 when closed):

| Pair | Q, open [L/m] | B, open [L/m] | Q + B, open [L/m] | Q + B, closed [L/m] | Open − closed [L/m] |
|---|---|---|---|---|---|
| loam 9 | 324.92 | 106.79 | 431.71 | 397.48 | 34.23 |
| clay 9 | 1,201.55 | 91.55 | 1,293.10 | 1,243.94 | 49.16 |
| loam 36 | 1,274.85 | 107.69 | 1,382.55 | 1,348.21 | 34.34 |
| clay 36 | 4,606.01 | 94.20 | 4,700.21 | 4,649.44 | 50.78 |

### A9. Part D: features against the control (10 %: read_strip.json; 2 %: part_d_2pct.json)

The 2 % values are supplemental: they come from reruns of SS1 and SS4 chosen after the results were seen. pids-5d ruled on the reruns on 2026-12-25 between 22:25 and 22:28 EST, before the first rerun's launch (reviewer/reviewer_notes.json). The registered reader gives no comparison at 2 %.

In this part t10, t50 and t90 are each against the run's own final outflow.

In read_strip.json, loam 2 % has no comparison: invalid: SS1_strip_loam_long_F2_S0.02 (fails K5).

In read_strip.json, clay 2 % has no comparison: invalid: SS4_strip_clay_long_F1_S0.02 (fails K5).

| [L/m] unless said | loam 10 % | clay 10 % | loam 2 % (supplemental) | clay 2 % (supplemental) |
|---|---|---|---|---|
| Q, features | 397.48 | 1,243.94 | 378.18 | 1,229.04 |
| Q, control | 1,249.76 | 1,871.36 | 1,238.24 | 1,863.06 |
| Q, features [% of rain] | 14.72 | 46.07 | 14.01 | 45.52 |
| Q, control [% of rain] | 46.29 | 69.31 | 45.86 | 69.00 |
| Q, features − control | −852.28 | −627.42 | −860.06 | −634.01 |
| Q, difference [% of rain] | −31.57 | −23.24 | −31.85 | −23.48 |
| ΔW, features | 2,302.52 | 1,456.06 | 2,321.82 | 1,470.96 |
| ΔW, control | 1,450.24 | 828.64 | 1,461.76 | 836.94 |
| ΔW, features [% of rain] | 85.28 | 53.93 | 85.99 | 54.48 |
| ΔW, control [% of rain] | 53.71 | 30.69 | 54.14 | 31.00 |
| ΔW, features − control | 852.28 | 627.42 | 860.06 | 634.01 |
| ΔW, difference [% of rain] | 31.57 | 23.24 | 31.85 | 23.48 |
| Surface water, difference | 0.00 | 0.00 | 0.00 | 0.00 |
| Outflow at the storm's end, features | 397.04 | 1,242.54 | 377.37 | 1,226.24 |
| Outflow at the storm's end, control | 1,248.74 | 1,869.26 | 1,236.54 | 1,859.68 |
| Outflow at the event's end, features | 397.48 | 1,243.94 | 378.18 | 1,229.04 |
| Outflow at the event's end, control | 1,249.76 | 1,871.36 | 1,238.24 | 1,863.06 |
| Peak rate [L/d per m], features | 1,590 | 2,952 | 1,555 | 2,929 |
| Peak rate [L/d per m], control | 2,266 | 3,213 | 2,249 | 3,213 |
| t10 [d], features | 0.315 | 0.188 | 0.320 | 0.191 |
| t10 [d], control | 0.102 | 0.073 | 0.103 | 0.074 |
| t50 [d], features | 0.466 | 0.384 | 0.470 | 0.386 |
| t50 [d], control | 0.324 | 0.307 | 0.325 | 0.308 |
| t90 [d], features | 0.575 | 0.558 | 0.576 | 0.559 |
| t90 [d], control | 0.545 | 0.542 | 0.546 | 0.542 |
| Sum of F, features (exchange total) | 1,587.54 | 1,108.27 | 1,611.36 | 1,127.49 |
| Sum of C + I, features (exchange total) | 2,302.52 | 1,456.06 | 2,321.82 | 1,470.96 |

Change of subsurface water per unit [L/m], features then control:

| Unit | loam 10 %, features | loam 10 %, control | clay 10 %, features | clay 10 %, control | loam 2 % (supplemental), features | loam 2 % (supplemental), control | clay 2 % (supplemental), features | clay 2 % (supplemental), control |
|---|---|---|---|---|---|---|---|---|
| 1 | 236.9 | 156.4 | 155.2 | 88.9 | 243.5 | 160.7 | 158.5 | 91.9 |
| 2 | 256.3 | 161.2 | 163.3 | 92.2 | 257.5 | 162.0 | 163.2 | 92.7 |
| 3 | 258.9 | 161.3 | 164.4 | 92.2 | 260.0 | 162.2 | 164.3 | 92.8 |
| 4 | 258.6 | 161.3 | 166.2 | 92.2 | 260.0 | 162.4 | 164.3 | 93.0 |
| 5 | 258.1 | 161.3 | 176.0 | 92.2 | 260.0 | 162.5 | 164.1 | 93.1 |
| 6 | 257.6 | 161.3 | 169.8 | 92.2 | 260.0 | 162.6 | 164.0 | 93.2 |
| 7 | 257.0 | 161.3 | 160.5 | 92.1 | 259.9 | 162.8 | 163.9 | 93.2 |
| 8 | 256.4 | 161.2 | 152.8 | 92.1 | 259.9 | 162.9 | 163.9 | 93.3 |
| 9 | 262.8 | 164.8 | 148.0 | 94.5 | 261.2 | 163.7 | 164.7 | 93.8 |

### A10. Part E: the lowered start table (read_strip.json)

| Soil | Row | Q [L/m] | Q [% of rain] | ΔW [L/m] | ΔW [% of rain] | Surface change [L/m] | B [L/m] | Sum of F [L/m] | Sum of C + I [L/m] |
|---|---|---|---|---|---|---|---|---|---|
| loam | lowered table, features | 387.88 | 14.37 | 2,312.12 | 85.63 | 0.00 | 0.00 | 1,591.74 | 2,312.12 |
| loam | registered table, features | 397.48 | 14.72 | 2,302.52 | 85.28 | 0.00 | 0.00 | 1,587.54 | 2,302.52 |
| loam | lowered − registered | −9.60 | −0.36 | 9.60 | 0.36 | 0.00 | 0.00 | 4.20 | 9.60 |
| loam | features' effect, lowered table | −859.85 | −31.85 | 859.85 | 31.85 | 0.00 | 0.00 | – | – |
| loam | features' effect, registered table | −852.28 | −31.57 | 852.28 | 31.57 | 0.00 | 0.00 | – | – |
| loam | features' effect, lowered − registered | −7.57 | −0.28 | 7.57 | 0.28 | 0.00 | 0.00 | – | – |
| clay | lowered table, features | 1,228.36 | 45.49 | 1,471.64 | 54.51 | 0.00 | 0.00 | 1,118.95 | 1,471.64 |
| clay | registered table, features | 1,243.94 | 46.07 | 1,456.06 | 53.93 | 0.00 | 0.00 | 1,108.27 | 1,456.06 |
| clay | lowered − registered | −15.58 | −0.58 | 15.58 | 0.58 | 0.00 | 0.00 | 10.68 | 15.58 |
| clay | features' effect, lowered table | −641.25 | −23.75 | 641.25 | 23.75 | 0.00 | 0.00 | – | – |
| clay | features' effect, registered table | −627.42 | −23.24 | 627.42 | 23.24 | 0.00 | 0.00 | – | – |
| clay | features' effect, lowered − registered | −13.83 | −0.51 | 13.83 | 0.51 | 0.00 | 0.00 | – | – |

### A11. Per plane and per unit, in summary (read_strip.json holds every value, under runs.CODE.planes and runs.CODE.site.dW_unit_L)

Planes 1 to N − 1, by the event's end; positive is downslope.

| Run | Planes | Net, smallest [L/m] | Net, largest [L/m] | Upslope gross, largest [L/m] | ΔW per unit, smallest [L/m] | ΔW per unit, largest [L/m] |
|---|---|---|---|---|---|---|
| SS2 | 8 | 6.86 | 12.06 | 0.44 | 236.9 | 262.8 |
| SS5 | 8 | −14.01 | 9.49 | 23.22 | 148.0 | 176.0 |
| A1 | 8 | 6.76 | 11.97 | 0.44 | 237.4 | 263.0 |
| A3 | 8 | 6.87 | 12.06 | 0.44 | 236.9 | 262.8 |
| D1 | 8 | 5.06 | 5.56 | 0.00 | 156.4 | 164.8 |
| D2 | 8 | 3.49 | 4.25 | 0.06 | 88.9 | 94.5 |
| D3 | 8 | 1.03 | 1.08 | 0.00 | 160.7 | 163.7 |
| D4 | 8 | 0.74 | 0.79 | 0.01 | 91.9 | 93.8 |
| E1 | 8 | 6.69 | 11.73 | 0.43 | 237.5 | 264.1 |
| E2 | 8 | 1.95 | 9.77 | 8.08 | 156.6 | 167.2 |
| E3 | 8 | 4.97 | 5.41 | 0.00 | 156.6 | 165.0 |
| E4 | 8 | 3.36 | 3.99 | 0.04 | 89.2 | 94.6 |
| C1 | 8 | 6.87 | 12.57 | 0.44 | 229.0 | 258.9 |
| C2 | 8 | 4.78 | 20.95 | 5.84 | 125.5 | 165.6 |
| B1 | 17 | 6.22 | 12.08 | 0.42 | 239.1 | 263.2 |
| B2 | 17 | −14.27 | 9.62 | 23.44 | 148.4 | 177.0 |
| A4 | 8 | −14.01 | 9.49 | 23.22 | 148.0 | 176.0 |
| A2 | 8 | −13.92 | 9.56 | 23.21 | 148.0 | 175.6 |
| B3 | 35 | 5.56 | 12.10 | 0.41 | 241.4 | 266.0 |
| B5 | 35 | −1.50 | 2.32 | 2.36 | 245.0 | 262.6 |
| B4 | 35 | −14.47 | 9.68 | 23.62 | 149.0 | 177.9 |
| B6 | 35 | 0.02 | 2.06 | 1.08 | 162.2 | 168.4 |
| C3 | 35 | 5.56 | 12.63 | 0.41 | 229.7 | 266.0 |
| C4 | 35 | 4.26 | 22.02 | 6.41 | 125.7 | 177.0 |

### A12. Site totals of every run (read_strip.json; SS1 and SS4 are the reruns, part_d_2pct.json)

| Run | Rain [L/m] | Q [L/m] | Q [% of rain] | ΔW [L/m] | ΔW [% of rain] | Surface change [L/m] | B [L/m] | Sum of F [L/m] | Sum of C + I [L/m] | B_out [L/m] | B_in [L/m] |
|---|---|---|---|---|---|---|---|---|---|---|---|
| SS2 | 2,700 | 397.48 | 14.72 | 2,302.52 | 85.28 | 0.00 | 0.00 | 1,587.54 | 2,302.52 | 0.00 | 0 |
| SS5 | 2,700 | 1,243.94 | 46.07 | 1,456.06 | 53.93 | 0.00 | 0.00 | 1,108.27 | 1,456.06 | 0.00 | 0 |
| SS1 rerun (supplemental) | 2,700 | 378.18 | 14.01 | 2,321.82 | 85.99 | 0.00 | 0.00 | 1,611.36 | 2,321.82 | 0.00 | 0 |
| SS4 rerun (supplemental) | 2,700 | 1,229.04 | 45.52 | 1,470.96 | 54.48 | 0.00 | 0.00 | 1,127.49 | 1,470.96 | 0.00 | 0 |
| A1 | 2,700 | 395.24 | 14.64 | 2,304.76 | 85.36 | 0.00 | 0.00 | 1,578.27 | 2,304.76 | 0.00 | 0 |
| A3 | 2,700 | 397.49 | 14.72 | 2,302.51 | 85.28 | 0.00 | 0.00 | 1,587.57 | 2,302.51 | 0.00 | 0 |
| D1 | 2,700 | 1,249.76 | 46.29 | 1,450.24 | 53.71 | 0.00 | 0.00 | – | – | 0.00 | 0 |
| D2 | 2,700 | 1,871.36 | 69.31 | 828.64 | 30.69 | 0.00 | 0.00 | – | – | 0.00 | 0 |
| D3 | 2,700 | 1,238.24 | 45.86 | 1,461.76 | 54.14 | 0.00 | 0.00 | – | – | 0.00 | 0 |
| D4 | 2,700 | 1,863.06 | 69.00 | 836.94 | 31.00 | 0.00 | 0.00 | – | – | 0.00 | 0 |
| E1 | 2,700 | 387.88 | 14.37 | 2,312.12 | 85.63 | 0.00 | 0.00 | 1,591.74 | 2,312.12 | 0.00 | 0 |
| E2 | 2,700 | 1,228.36 | 45.49 | 1,471.64 | 54.51 | 0.00 | 0.00 | 1,118.95 | 1,471.64 | 0.00 | 0 |
| E3 | 2,700 | 1,247.73 | 46.21 | 1,452.27 | 53.79 | 0.00 | 0.00 | – | – | 0.00 | 0 |
| E4 | 2,700 | 1,869.61 | 69.24 | 830.39 | 30.76 | 0.00 | 0.00 | – | – | 0.00 | 0 |
| C1 | 2,700 | 324.92 | 12.03 | 2,268.29 | 84.01 | 0.00 | 106.79 | 1,597.44 | 2,375.08 | 106.79 | 1.2e−13 |
| C2 | 2,700 | 1,201.55 | 44.50 | 1,406.90 | 52.11 | 0.00 | 91.55 | 1,120.14 | 1,498.45 | 91.55 | 6.66e−14 |
| B1 | 5,400 | 736.61 | 13.64 | 4,663.39 | 86.36 | 0.00 | 0.00 | 3,225.16 | 4,663.39 | 0.00 | 0 |
| B2 | 5,400 | 2,418.32 | 44.78 | 2,981.68 | 55.22 | 0.00 | 0.00 | 2,274.09 | 2,981.68 | 0.00 | 0 |
| A4 | 2,700 | 1,243.95 | 46.07 | 1,456.05 | 53.93 | 0.00 | 0.00 | 1,108.24 | 1,456.05 | 0.00 | 0 |
| A2 | 2,700 | 1,244.80 | 46.10 | 1,455.20 | 53.90 | 0.00 | 0.00 | 1,110.45 | 1,455.20 | 0.00 | 0 |
| B3 | 10,800 | 1,348.21 | 12.48 | 9,451.79 | 87.52 | 0.00 | 0.00 | 6,539.94 | 9,451.79 | 0.00 | 0 |
| B5 | 10,800 | 1,389.24 | 12.86 | 9,410.76 | 87.14 | 0.00 | 0.00 | 6,570.00 | 9,410.76 | 0.00 | 0 |
| B4 | 10,800 | 4,649.44 | 43.05 | 6,150.56 | 56.95 | 0.00 | 0.00 | 4,692.94 | 6,150.56 | 0.00 | 0 |
| B6 | 10,800 | 4,799.10 | 44.44 | 6,000.90 | 55.56 | 0.00 | 0.00 | 4,607.47 | 6,000.90 | 0.00 | 0 |
| C3 | 10,800 | 1,274.85 | 11.80 | 9,417.45 | 87.20 | 0.00 | 107.69 | 6,550.06 | 9,525.15 | 107.69 | 3.9e−13 |
| C4 | 10,800 | 4,606.01 | 42.65 | 6,099.79 | 56.48 | 0.00 | 94.20 | 4,705.26 | 6,193.99 | 94.20 | 7.61e−14 |

### A13. The launches that waited for Arik's answer: B4 and B6 (rule 4), C4 (the reviewer's hold) (approval_B4_B6.json, approval_C4.json; walls from read_strip.json)

| Run | Projection | Projected [s] | Table [s] | Projected / table | Rule 4 (1.5 × table) | Wall [s] | Wall / table | Wall / cap |
|---|---|---|---|---|---|---|---|---|
| B4 | refit | 23,079 | 14,960 | 1.54 | stops the launch | 25,376 | 1.70 | 0.88 |
| B6 | refit | 21,786 | 14,120 | 1.54 | stops the launch | 22,704 | 1.61 | 0.79 |
| C4 | registered formula | 21,664 | 14,960 | 1.45 | allows the launch | 21,039 | 1.41 | 0.73 |
| C4 | from B4's measured wall | 23,819 | 14,960 | 1.59 | not registered: the reviewer's hold | 21,039 | 1.41 | 0.73 |
