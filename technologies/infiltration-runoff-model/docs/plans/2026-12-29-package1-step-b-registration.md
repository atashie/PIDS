# Package 1, step B: the new sand in one 2-D unit (registration, draft 3e, 2026-12-29)

**Status.** Draft 3e with two additions: this paragraph and the answers at the end of §10. The reviewer accepted draft 3e
(sha256 62a17b54bb51c78c...) and code draft 2b (sha256 38b1b83597bff8f6...). Arik then answered both questions of §10.
No named run is started at this commit.

**Changes from draft 3c.** Three additions, all from the code review.
- §4: how the program keeps the group order.
- §7: "open" is an interim word of the reader.
- §8: the added tests.

**Authority.** Arik approved package 1 on 2026-12-29 (words in the step A registration). The plan asked "Is the sand
12/20 grade? Can you send Schroth et al. 1996?" Arik's words:

> "5) yes often but we need to allow for small variations in sand characteristics on a per case basis"

**Scope.** This registration sets step B and the items of plan §11 that step B uses. Step B has no open end and says
nothing about one. Step D gets its own registration for the boundary laws. Steps C and E get their own checks.

## 1. Question

For the new sand in one 2-D unit, do mesh level F1 and a largest step of 0.0025 d change the readings by no more than
the marks of plan §6.4?

Each section stands for one channel orientation of plan §6.2.

| Section | Orientation of plan §6.2 |
|---|---|
| 10 % | Level channels (across the slope) |
| Level | Channels down the slope |

There are four branches: loam and clay, each with the two sections. Each branch has its own outcome.

## 2. The sand

The usual case is one measured set from one laboratory: PNNL-23586, Table 2.4, 12/20-mesh sand.

| Value | Used in step B (PNNL) | Paper of 1996, as repeated by two theses | Old fill (`FILL`) |
|---|---|---|---|
| K [m/d] | 414.72 (0.48 cm/s) | 434.6 (0.503 cm/s) | 864 |
| Porosity | 0.34 | 0.348 | 0.43 |
| Residual water content | 0.017 (0.05 x porosity) | 0.012 | 0.045 |
| alpha [1/m] | 18 (0.18 1/cm) | not found | 14.5 |
| n | 5.38 | not found (Brooks-Corey lambda 3.94) | 2.68 |

I read the PNNL column from Table 2.4 (PDF page 25). The reviewer read it too.

**Nobody here read the paper** (Schroth et al. 1996, SSSAJ 60:1331-1339). The publisher page returned HTTP 403. The
middle column comes from theses that quote it.

Plan §6.7 gives porosity about 0.35 and K about 435 m/d, from that paper. Step B uses the PNNL set instead, because it
is one complete set with a stated method.

**Sources.** Page numbers are PDF pages.
- PNNL-23586 (Oostrom and Wietsma, 2014): https://www.pnnl.gov/main/publications/external/technical_reports/PNNL-23586.pdf
  Table 2.4, page 25. Method in section 2.1.3.
- Uesugi 2000: https://ir.library.oregonstate.edu/downloads/b2773x95t
  Grain size 1.105 mm, particle density 2.665, porosity 0.348: page 20.
- McGinnis 2001: https://ir.library.oregonstate.edu/downloads/zk51vk866
  Porosity and grain size: page 45. K 0.476 and 0.503 cm/s: page 69. Residual content 0.012 and lambda 3.94: page 93,
  which takes both from the paper of 1996.
- Moradi et al. 2016: https://www.pc-progress.com/Images/Personal/NLu/Publications/NLJ102201610.pdf
  Values on page 4.

**Source quality.**
- PNNL is a government laboratory report with a stated method. K: constant head on cores 15 cm long and 9.5 cm wide,
  packed in 1 cm lifts. Porosity: from a grain density of 2.65. Retention: drainage by air pressure, fitted by the
  procedure of the 1996 paper.
- McGinnis measured K with a falling head: 0.476 cm/s (411 m/d). The 0.503 of the paper is from a constant head.
  McGinnis packed to a porosity 1 to 2 % lower than the paper and gives this as the reason for the lower K.
- Moradi et al. give porosity 0.35, residual content 0.017, K 325 m/d and n 12.69. The printed alpha (0.00816 per
  kPa) is not possible for a coarse sand, because it means an entry head of about 12 m. I do not use their set.
- The usual rough conversion n = lambda + 1 gives 4.9 from the paper's lambda. This is near 5.38. It is not a fit.

**Limits of these values.**
- The curve is a drainage curve. Rain wets the fill. The model has no hysteresis.
- A wetting curve of the same sand typically has about twice the alpha of the drainage curve (Kool and Parker 1987,
  WRR 23:105-114). I read this only in a web search summary. Nobody here read the paper. Step B does not test it.
  It is a named, untested sensitivity.
- alpha and n are the least certain values. The two published n for this grade are 5.38 and 12.69.
- The packing is a laboratory packing. A field channel can pack differently.

**Per case.** The code takes the five sand values as an input of each run. Step B uses the usual case only. No result
of step B applies to other sand values.

**The curve join.** `curves.py` joins S and kr to 1 with a cubic on [-eps, 0], eps = 5e-4 m. Its monotone rule needs a
slope ratio under 3. For n = 5.38 the ratio is over 3. I computed the result: S exceeds 1 by about 1.3e-12 and kr by
about 1.5e-10. The curve code does not change. A test holds both excesses under 1e-9.

## 3. Model and settings

One unit: 1 m wide in x, 3 m deep. The channel is fill at x from 0.375 to 0.625 m, with its base 0.3125 m under the
top. Our 2-D solver, in-house mode, arithmetic mean of kr, eps 5e-4 m, delta 1e-5 m, specific storage 1e-6 1/m,
head-driven surface with g0 = 1e-4, Manning n = 0.05. Loam and clay are unchanged.

| Item | Section at 10 % | Level section |
|---|---|---|
| Slope of the section | 0.1 | 0 |
| Surface ends | Upslope closed. Downslope normal depth. | Both closed (symmetry of equal units) |
| Surface outflow | Yes | None |

- **Boundaries.** No flow through both sides and the base. The channel walls are 0.375 m from the sides. The channel
  base is 2.69 m above the base of the domain.
- **Datum.** x grows downslope. z is measured from the base of the domain.
- **Start.** Water at rest. The water table is 0.35 m above the base at x = 0.5 m. At 10 % it goes from 0.30 to
  0.40 m across the unit. This is the start of the middle unit of the nine-unit strip.
- **Storm.** 0.5 m/d for 0.6 d (phase "storm"), then 0.3 d with no rain (phase "rec"). The rain is 300 L per metre of
  channel.
- **Meshes.** F1: 2,772 cells, 192 of them fill. F2 halves every cell: 11,088 and 768. The channel walls and base are
  mesh lines in both.

**Solver.**
- A step is accepted when the largest scaled residual is at most 1e-8. The scaled residual of a cell is its balance
  error divided by its volume, so it is a water content. For a surface unknown the divisor is the column width.
- At most 20 Newton iterations, then the fallback solver (on).
- Each phase starts at a step of 1e-4 d. The largest step is 0.0025 d. The smallest is 1e-7 d.
- A failed try is tried again at half its length. If that half is under 1e-7 d, the run stalls.
- After an accepted step with 4 iterations or fewer, the next step is 1.5 times longer. With 5 to 8 it is the same.
  With more than 8 it is 0.7 times. It never passes the largest step.
- A step that is cut short to land on a phase end does not change the next step.

**Half step (H1).** H1 uses the accepted steps of its parent F1 run.
1. The targets are the end times of the accepted F1 steps. End times closer than 1e-9 d are one target. The ends at
   0.6 and 0.9 d stay exact.
2. H1 cuts each interval between two targets at its midpoint. Each half is one phase, with the rain of the parent.
3. The first step and the largest step of H1 are 0.00125 d. So H1 first tries each half as one step.
4. A failed try is halved as in every run. The steps stay inside the same half.
5. Readings and states are written at 0.6 and 0.9 d only.
6. An interval of F1 can be shorter than the smallest step, for example before a phase end. H1 cuts it in two and tries
   each half as one step. A half under 2e-7 d that fails stalls the run.

The reader makes the targets again from the parent's accepted steps. It makes sure that each midpoint and each target
is the end of an accepted H1 step, within 1e-9 d. H1's settings name the parent folder and the sha256 of the parent's
step file. H1 halves the largest step, as the plan says, and also each accepted step. Reason: a smaller largest step alone
leaves most of a run unchanged. In two old clay F1 runs of one unit with no run-on, only 0.15 d and 0.24 d of the 0.9 d
ran at the largest step (61 of 990 steps, and 96 of 839).

## 4. Runs

For each branch, with and without the channel: F1, H1 and F2. That is 24 runs.

| Order | Runs | Cap per run [s] |
|---|---|---|
| 1 | loam F1: 10 % with, 10 % without, level with, level without | 1,800 |
| 2 | loam H1, the same four | 1,800 |
| 3 | loam F2, the same four | 3,600 |
| 4 | clay F1: 10 % with, 10 % without | 1,800 |
| 4 | clay F1: level with, level without | 600 (cost stop, §7) |
| 5 | clay H1, the same four | 1,800 |
| 6 | clay F2, the same four | 3,600 |

The sum of the caps is 15.3 h. It is not a projection.

**H1 comes before F2.** If the step is not sufficient, the branch cannot pass, and its F2 runs are saved.

**Skip rules.** "A branch runs only while it can pass" (plan §6.8).
- If a run misses a gate, the later runs of its branch do not start.
- An H1 run starts only after its F1 run passed its gates.
- If the F1 to H1 comparison of a branch has a miss, or a required reading in it is not decided, its F2 runs do not
  start.
- A loam branch does not stop a clay branch. One section does not stop the other.

**Group order.** The program that permits each start keeps the order of the table. Inside a branch, the run with the
channel starts first. Inside a group, the two sections can start in any order. A run that a skip rule stops does not hold back the later groups. A run that waits for Arik, because it is projected
over its cap, does not hold them back.

**Projections.** After each F1 run, I project its H1 run as 2 times and its F2 run as 6 times its wall time. After each
group, I project the runs not started again. If a measured ratio of that group is larger, I use the larger ratio. A
run projected over its cap does not start. It goes to Arik. No cap is over 3,600 s. I update the launch and run-hour
ledgers after each group.

The 600 s cost stop is on the level clay F1 runs only. Their H1 and F2 runs are projected from the measured F1 time, like
every other run. The caps of 1,800 s and 3,600 s are not expected run times for a ponded case.

**Old wall times.** The wall time with the new sand and the head-driven surface is not measured. These are selected old
runs of one unit with the old fill, the kinematic surface and no run-on. They are not a range over all runs. For
example, `unit2d/N/N2_loam_unit_long_unfed_F2` took 45.29 s and is outside the loam F2 values.

| Soil | Run folder under `~/parflow-runs/` | Channel | F1 [s] | F2 [s] |
|---|---|---|---|---|
| Loam, 10 % | `ats_strip/rung2/inhouse_loam_F{1,2}_N1_S0.1_control` | no | 5.96 | 28.91 |
| Loam, 10 % | `ats_strip/rung2/inhouse_loam_F{1,2}_N1_S0.1` | yes | 7.78 | 40.48 |
| Loam, 10 % | `unit2d_slope/SC7` (F1), `SC2` (F2), unit 1 | yes | 7.99 | 42.58 |
| Clay, level | `unit2d_chain/C3` (F1), `C8` (F2), unit 1 | yes | 28.77 | 158.90 |
| Clay, 10 % | `unit2d_slope/SC5` (F1), `SC8` (F2), unit 1 | yes | 37.48 | 168.03 |

In these five pairs, F2 took 4.5 to 5.5 times F1.

## 5. Readings

A separate reader computes them from the files of each run. Volumes and rates are per metre of channel.

| Reading | Definition | Section |
|---|---|---|
| Surface outflow | Total at 0.9 d | 10 % |
| Change of stored water | Ground water (pores and specific storage, fill included) at 0.9 d minus at the start | both |
| Surface water | Water on the surface at 0.6 d and at 0.9 d | both |
| Peak rate | Largest outflow rate of an accepted step | 10 % |
| t10, t50, t90 | First time the total outflow reaches 10, 50, 90 % of the finer run's total at 0.9 d. Linear between steps. | 10 % |
| Heads | Mean pressure head of a probe cell at 0.6 d and at 0.9 d | both |
| Channel effect | Value with the channel minus value without, same soil, section and run type (F1, H1 or F2). For outflow, change of stored water, surface water at 0.6 d and peak rate. | both (no outflow or rate on the level section) |

Each reading of this table is tested by §6. **Reported only, not tested:** fill intake through the surface, flow
through the channel walls and base, the water content at each probe, the Reynolds number, the surface solve counts,
failed steps, step sizes, the largest surface depth and the convergence screen.

`t95`, `Sf_max` and `psi_b_max` of `strip9.py` are not readings of step B. The old `t95` target of 28.57 L is above the
fill pore volume of 26.56 L, so it is empty by construction.

**Probes.** i counts cells from x = 0 and j from the base, both from zero. x and z in metres, rounded.

| Probe | Place | F1 cell (i, j) | x | z | F2 cells |
|---|---|---|---|---|---|
| P1 | Fill, bottom row of the channel | (22, 50) | 0.500 to 0.531 | 2.688 to 2.695 | i 44-45, j 100-101 |
| P2 | Soil under the channel | (22, 44) | 0.500 to 0.531 | 2.594 to 2.617 | i 44-45, j 88-89 |
| P3 | Soil beside the wall at low x | (12, 57) | 0.313 to 0.336 | 2.813 to 2.844 | i 24-25, j 114-115 |
| P4 | Soil beside the wall at high x | (31, 57) | 0.664 to 0.688 | 2.813 to 2.844 | i 62-63, j 114-115 |
| P5 | Deep | (22, 9) | 0.500 to 0.531 | 1.500 to 1.531 | i 44-45, j 18-19 |
| P6 | Near the side at high x | (40, 57) | 0.938 to 0.969 | 2.813 to 2.844 | i 80-81, j 114-115 |

In F2 the head is the volume mean of the four cells. In a run without a channel, P1 is in soil. P1 of draft 2 was two
rows above the channel base. It is moved to the bottom fill row.

**Reynolds number** (plan §5.1). Re = q x d / v, with d = 1.1 mm and v = 1e-6 m2/s. q is the Darcy flux through each
face that touches a fill cell, the top faces included. The run reports the largest value over all accepted steps.
Re = 10 is a flux of about 785 m/d. The plan expects about 0.6 at 10 %.

**Convergence screen for heads.** In drained sand, little water changes the head much. At -1 m in this sand, 5 mm of
head is about 2e-8 in water content. The solver accepts 1e-8 per cell and step. So a head difference can come from the
solver.
- The driver adds up the signed balance error of each cell, divided by its volume, over all accepted steps. It saves
  this sum with each state.
- At a probe cell under -eps, the reader divides the sum by the slope of water content against head. The result is a
  screen value in metres. A saturated cell has no screen value.
- If a head misses a mark and the screen value of one of the two runs is over 1.25 mm, the report adds "convergence
  not excluded".
- The label changes no outcome. A head miss stays a miss. A tighter tolerance needs a registration addition and Arik.
- The screen ignores flow between cells. It is not a bound.

## 6. Marks, gates and the pass rule

A comparison of a value c of F1 with a value f of the finer run (H1 or F2) holds if the size of c - f is at most the
mark. The F1 to F2 marks are those of plan §6.4. The F1 to H1 marks are a quarter of them.

| Reading | F1 to F2 | F1 to H1 |
|---|---|---|
| Volumes, and channel effect on a volume | 2 % of the size of f, at least 0.5 L | 0.5 %, at least 0.125 L |
| Peak rate, and channel effect on it | 5 % of the size of f, at least 5 L/d | 1.25 %, at least 1.25 L/d |
| Heads | 5 mm | 1.25 mm |
| Times | 0.005 d | 0.00125 d |

No mark divides by f, so a zero value needs no rule.

**Not decided.**
- A volume, or a channel effect on a volume, under 2 L in size in both runs of a comparison (plan §6.4).
- A rate, or a channel effect on it, under 20 L/d in size in both runs.
- The three times, if the finer run's total outflow at 0.9 d is under 2 L.

A reading that is not decided is reported. It never counts as a pass. If one run of a pair never reaches a time level,
that time misses its mark.

**Required readings** of each branch.
- 10 %: surface outflow, change of stored water, peak rate, t10, t50, t90, all heads, and the channel effect on outflow
  and on change of stored water.
- Level: change of stored water, all heads, surface water at 0.6 d in the run without a channel, and the channel effect
  on surface water at 0.6 d.

**Pass rule.** A branch passes when all three hold.
1. All six of its runs pass their gates.
2. Each required reading is present and decided, in both comparisons.
3. Each decided comparison of a tested reading holds, F1 to H1 and F1 to F2.

So a small required reading gives "Not established", also if the two runs agree well.

**Gates of each run.**
- It reaches 0.9 d under its cap, with no stall.
- Water balance: the largest size of the cumulative imbalance over all accepted steps is at most 0.05 L. The domain
  balance has the pore water, the specific storage, the surface water, the outflow and the rain. A run with a channel
  has the same limit for the fill. A run without a channel has no limit on the fill items (step A, addition 3).
- The largest Reynolds number is at most 10. Above 10, the case is not valid for Darcy flow (plan §5.1).
- Each required file exists and each required reading is finite.

**Reader checks.** The reader stops if one of these is wrong:
- the five sand values
- mesh name, cell count, fill cell numbers and material map
- slope, surface ends, and no flow on the sides and the base
- start anchor and table height
- storm phases and all solver settings
- one git head for all runs, and a clean tree
- states at 0.6 and 0.9 d, and end time 0.9 d
- for H1, the parent folder and the step schedule

## 7. Outcomes (for each branch) and known limits

| Outcome | When | Next |
|---|---|---|
| **Passes step B at F1** | The pass rule of §6 holds. | Step C can start for this soil and section. |
| **Not established** | A run misses a gate and Arik approves no rerun. Or a required reading is missing or not decided. Or an F1 to H1 comparison has a miss (the time step is not sufficient). | Arik decides. |
| **Fails at F1** | Not one of the cases above, and an F1 to F2 comparison has a miss. | Loam: F2 is next and F3 is its check, with a new run table and Arik. Clay: the branch stops. |

"Not established" comes first. The report lists each numerical miss under each outcome.

**Interim word.** The reader writes "open" for a branch with a run not done, unless the branch is already "Not
established". "open" is not an outcome. The final outcome of an open branch is "Not established" after Arik declines
the run, or after the step is closed.

**What a pass means.** For these sand values, this storm and one closed unit, F1 and the step settings change no tested
reading by more than the marks, in the branch that passed. F1, H1 and F2 show stability under refinement. They do not
show accuracy against the exact solution. A pass is no evidence that the sand values are right, and none about the
link.

**The closed level clay section must pond.** Without a channel, the pore space left at the start is 187 L, and the rain
is 300 L. So at least 113 mm of water stands on the unit at 0.6 d. The old clay control at 10 % took about 92 L into the
ground in the storm (`unit2d_strip_tool/D2_clay_F1_N9_S0.1_control`, unit 1). With that intake, about 208 mm stands.
With a channel the pore space left is about 203 L, so at least 97 mm stands.
- This is near the pool of step A's check K1, up to 0.30 m deep. In K1, 72 of 202 tries failed, because the surface
  solve gave up.
- So the two level clay F1 runs have a cost stop of 600 s (§4). If one is capped, the clay level branch stops.
- The reader reports the surface solve counts, the failed steps, the step sizes and the largest surface depth.

**Other known limits, from step A.**
- With a pool at the foot of a slope, the error at the shoreline did not fall with halved column widths (0.191 to
  0.206 mm, which is 11.5 % to 18.8 % of the local depth). A mesh difference near a pool edge can stay.
- Deep water at rest limits the step size. Depths up to 0.2 m passed at 0.0025 d. A depth of 0.5 m needed at least
  5,000 steps per day.

## 8. Code and tests before the runs

1. `curves.py` gets `SAND_1220`. Its note on the monotone cubic is corrected for n = 5.38. `Model` gets `fill=`. The
   default is `FILL`.
2. `strip9.py` gets four options: the fill sand, the start anchor "middle" (x0 = 4.5 - N/2), the downslope surface end
   and `--steps-from` for H1.
3. With the fill sand given, the driver also records the sand values and fill cell numbers, the Reynolds number, the
   largest surface depth and the summed balance error. It writes states only where the storm or the drainage ends.
4. New reader `stepb_read.py` and launcher `stepb_launch.sh`.
5. Tests come first. They show these points.
   - Default results are unchanged bit for bit.
   - The excess of the new curves over 1 is under 1e-9.
   - The fill input changes fill cells only.
   - The middle anchor puts the table 0.35 m above the base at the middle of the unit.
   - An H1 run of a small case has each midpoint and target. The case has unequal parent steps, one forced failed half
     step and the rain-off time.
   - The four F2 cells of each probe fill its F1 cell.
   - The reader gives known values on made-up files.
   - The reader stops on wrong settings, an incomplete folder, mixed code, a missing probe or a wrong H1 schedule.
   - The reader gives "Not established" for a small required reading.
   - The reader stops on a time that is not finite or not in order.
   - A missing reading is a failed gate. A start without a cap record is "started, incomplete".
   - The start check keeps the group order. The launcher holds one lock from its first check to its end.

The reviewer accepts the code, the reader and the launcher before the first run.

## 9. Ledger and rules

**Named starts of step B:** 24. Six of them (10 % section without a channel, both soils, F1, H1, F2) are the six 2-D
controls of plan §6.8. They count for step E only if step E uses this code with compatible settings and step schedules.
If not, they run again.

**Launch table.** Every solver start counts.

| Item | Starts |
|---|---|
| Used (step A, reruns included) | 35 |
| Step B | 24 |
| Named runs of plan §6.8 still to do, closed ends for ATS included | 64 |
| F3 check of loam, if loam fails at F1 (4 runs at F3 and 4 half-step runs at F2) | 8 |
| Checks of steps C and D (my estimate. Step A had 17 named runs.) | 30 |
| Reruns after repairs (my estimate. Step A had 18.) | 20 |
| **Total** | **181** |
| Limit today | 120 |

- After step B the count is 59. The named runs alone then give 123. Without closed ends for ATS they give 119, which
  leaves one start for all checks and reruns.
- So the remaining work does not fit the limit of 120. Plan §6.8 then stops the work, and Arik gets a new table.
  This table is it. The decision comes before step B.
- **Proposed limit: 190 starts.** The table gives 181. The margin of 9 is for one more small repair. The run-hour limit
  stays 80 h. 0.92 h are used.

**Run folders:** `~/parflow-runs/package1/stepB/<id>/`. Each keeps the start state, the states at 0.6 and 0.9 d, the
accepted steps, the settings and the step series, for the identical-section comparison of step C. None is deleted.

**Rules.**
- Launcher rules as in step A: one run at a time, clean tree, mains power as its own shell condition, `caffeinate`, no
  tracked file change during a run.
- A capped, stalled or failed run is not run again without Arik. A written result is not rewritten.
- After a code repair, all step B runs that are done run again, with Arik's approval. Each start counts.
- The record goes to the reviewer before its commit. No push without Arik.

## 10. Report and questions

The step B report to Arik gives: the sand and the limits of its sources, the outcome of each soil and section, skipped
and capped runs, run times and the ledger, what each outcome permits next, and the next run table.

**Questions to Arik before the first run.**
1. Are the PNNL values of §2 the usual sand, or do you have values from a supplier?
2. Do you raise the launch limit from 120 to 190 starts (§9)?

**Answers and approval (2026-12-29).** Arik typed these words in the pids-03 session (e4a3e4a7), as the answer to the two
questions:

> "1) use usual values
> 2) 190 is ok
> Please peoceed"

- Answer 1: I read "usual values" as the PNNL set of §2. Arik gave no values from a supplier.
- Answer 2: the launch limit is 190 starts. §9 shows the limit before this answer. The run-hour limit stays at 80.
- The same message did not answer the open question on step A, "passed by the corrected reader".

## Addition 1 (2026-12-30, after the round 1 results): heads are reported, and the six finer-mesh runs

**Arik's words.** I asked two questions. Are pressure heads at fixed points a required accuracy target, or are water
volumes, rates and timings the targets? Do you approve the six finer-mesh runs? Arik typed in the pids-03 session
(e4a3e4a7):

> "1) report any discrepencies in pressure heads, but for now the required accuracy targets can remain water volumes, rates, and timings. 2) the 6 finer mesh runs are approved"

**This change comes after the results.** Round 1 ran under draft 3e. Under that rule no branch passed. Three branches
were "Not established" and level clay was "Fails at F1". The record is
`validation/sanity/package1_step_b__2026-12-29.md`. That record and those outcomes stay.

**What changes in step B.**

| Item | Draft 3e | From this addition |
|---|---|---|
| Heads | Tested and required | Reported only |
| §6, pass rule, items 2 and 3 | Heads included | Volumes, rate and times only |
| §4, F2 skip rule | A head miss at F1 to H1 stops the F2 runs | A head miss stops nothing |

The marks for volumes, rates and times do not change. The gates do not change. A head that is missing or not finite is
still a failed gate, because such a run is broken.

**How heads are reported.**
- Each head comparison stays in the output of the reader, with its mark of §6.
- The reader lists each head difference over that mark, and the largest head difference of each branch.
- The report to Arik gives these for each branch. The marks of §6 only select what the list shows. They decide nothing.

**Level clay stays stopped.** Arik's answer did not speak about it. Draft 3e stops this branch, so its runs do not
start. The reader gives it the word "stopped". Under the new rule its round 1 runs have no miss in a volume, rate or
time. Only Arik can reopen it. That needs no new run.

**Runs of round 2.** The run root is `~/parflow-runs/package1/stepB_round2/`. The folder `stepB` stays as it is.

| Order | Runs | Cap per run [s] |
|---|---|---|
| 1 | loam F1: 10 % with, 10 % without, level with, level without | 1,800 |
| 2 | loam H1, the same four | 1,800 |
| 3 | loam F2, the same four | 3,600 |
| 4 | clay F1: 10 % with, 10 % without | 1,800 |
| 5 | clay H1, the same two | 1,800 |
| 6 | clay F2, the same two | 3,600 |

That is 18 runs. Six are the approved finer-mesh runs. Twelve are F1 and H1 runs again.

**Why F1 and H1 run again.** The reader accepts one git head in a run root. This commit changes the reader and the
launcher, so the head is new. My question to Arik said: "With the reruns they need, that is about 22 minutes of run
time." The solver files do not change. So I expect the twelve reruns to give the values of round 1 exactly. The report
compares them with round 1 and states each difference.

**Ledger.** 53 of 190 starts are used. Round 2 makes this 71. 1.11 of 80 run hours are used. Round 2 is projected at
0.36 h, from the wall times of round 1.

**The link test (step E).** Plan §6.3 and §6.4 read heads with a mark of 5 mm. The same rule applies there: heads are
reported, and volumes, rates and times are required. The registration of step E must follow this. A dated note in plan
§6.4 says so.

**What does not change.** The solver, its settings, the meshes, the sand and the storm do not change. The checks of the
code in steps A, C and D, where two solutions of one problem must agree, do not change. Arik's words are about accuracy
targets. This reading of them is mine.

**What a pass means now.** A pass says nothing about pressure heads at points. In round 1 the largest head difference
of a branch was 2.6 to 7.3 mm. A use that needs point pressures needs a new test. Examples are slope stability and a
comparison with sensors.

Arik wrote "for now". So the head requirement can return. Then the heads of these runs are read against the marks of §6
again.

**Code.** `stepb_read.py` no longer tests or requires heads, lists the head differences and holds level clay as
stopped. A stopped branch holds no later group back. `stepb_launch.sh` has the new run root. I changed the tests before
the code. Seven tests failed on the old code. The 63 step B tests pass on the new code.
