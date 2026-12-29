# Package 1, step A: head-driven surface flow in our 2-D solver (registration, draft 2, 2026-12-29)

**Status.** Draft 2, for the reviewer's diff check against draft 1 (sha256 9788579e808a0ebb...). The reviewer accepted
draft 1 with eight changes. No code is written and no run is started for it. After acceptance of this draft, the plan
and this registration go into the repo in one commit. Then tests come first, then code.

**Authority.** Arik approved package 1 on 2026-12-29. These are Arik's words to the questions of plan draft 4 §10,
typed in the pids-03 session (e4a3e4a7):

> "1) yes auger holes, though the sp cific dimensions may vary
> 2) that sounds reasonable
> 3) yes
> 4) yes
> 5) yes often but we need to allow for small variations in sand characteristics on a per case basis
> 6-11) agreed as recommended"

The plan is `plan_draft4.md` (sha256 34f0c7591cc669587b9e7afb8f4486287aa5ed82813a0e82abc5132d1c1117b9). It goes into
`docs/plans/` in the same commit as this registration.

**Scope.** This registration sets step A only. The other items of plan §11 get an addition before steps B, C, D and E.
Each addition comes to the reviewer before its code is run.

## 1. Questions

1. Does the new surface flow solve its own equations on cases with a known answer?
2. On the nine-unit strip, how far is its result from our kinematic result and from ATS?

Question 1 has pass marks. Question 2 is a report only.

## 2. The surface law

Each column has one surface unknown p_s, as now. The stored depth h comes from p_s with the same smoothed pond as now.
x runs down the slope and S = sin(angle), as now.

- Gradient between neighbor columns i and i+1: `G = S - (m(i+1) - m(i)) / d`, with `m = max(p_s, 0)` and d the
  distance between the column centers.
- Flow per metre of width: `q = h_up^(5/3) / n × phi(G)`, with n = 0.05 s/m^(1/3).
- `phi(G) = G / (G^2 + g0^2)^(1/4)`, with g0 = 1e-4. It is `sign(G) sqrt|G|` for |G| much larger than g0.
- `h_up` is the depth of the column that the water leaves (column i if G is positive, column i+1 if not).
- A dry column thus gives no water. A dry column above a pool gets no flow.
- Flow can go down the slope or up it.

**Depth and head.** The stored depth is `h = 0` for `p_s <= 0`, `h = p_s^2 / (2 delta)` up to delta, and
`h = p_s - delta/2` above delta, with delta = eps/50 = 1e-5 m, as now. The gradient uses m, not h. Thus
`m = h + delta/2` where h is more than delta/2, and `m = sqrt(2 delta h)` where h is less. A dry column has m = 0.

**A level pool is at rest on unequal column widths.** For a flat water surface, m increases by S d from one wet
column to the next column down the slope. Thus G = 0 at each of these faces. At the shoreline, the column up the
slope is dry and G is zero or positive. Then h_up = 0, and no water moves.

**Kinks.** There are two. m has a kink at p_s = 0. The face flow has a kink in its derivative at G = 0, where the
upwind column changes. The flow itself is continuous there.

**Ends of the surface.**

| End | Condition | Used by |
|---|---|---|
| Upslope | Given inflow. Zero in strip runs. | All |
| Downslope, normal depth | G = S at the end face. | Steep plane, strip runs |
| Downslope, closed | No flow. | Still water, wetting and drying |
| Downslope, given depth | G from the given depth, half a column away. | Backwater |

**What does not change.** The soil equations, the exchange between surface and soil, the fill (old sand, `FILL` in
`curves.py`), the meshes, the start state, the storm, the time step settings and the solver tolerance (1e-8 m).

**Kinematic stays.** It stays the default. With the default, the code gives the same numbers bit for bit.

**The surface unknowns are now solved together with the soil.** How the code finds its start values is a build matter.
It does not change the equations or the tolerance.

**Why not the ATS form.** ATS divides by the square root of the bed slope:
`q = h^(5/3) / (n sqrt(S_bed)) × G` (`manning_conductivity_model.cc`, tag ats-1.6.0). Our ATS cases set the slope
floor to 0. On a level bed that form is not defined. Our form and the ATS form are equal where G equals S_bed. This
is one more declared difference between the codes.

**A known simplification.** In a resting pool the pressure head at the bed is cos(angle) × depth. The code takes them
as equal, as the present surface does. At 10 % the difference is 0.5 %.

## 3. Tests before code

These are pytest tests on small meshes.

1. Default surface law: stored results of a small run, written before any code change, are equal bit for bit.
2. Face flow: zero at G = 0. No flow out of a dry column. Equal to the kinematic law within 1e-6 where the depth is
   uniform. Mirrored input gives mirrored flow.
3. Jacobian against finite differences, with a face that flows up the slope, a dry neighbor and a pool. It takes
   states on both sides of p_s = 0 and on both sides of G = 0.
4. Balance meters: signed flow through the unit boundaries closes each unit's balance.

## 4. Check runs (pass or fail)

All use the column widths of the nine-unit strip at F1 (378 columns over 9 m) and our solver. "Halved" means each
column is split in two. "Sealed" means the ground conductivity is 1e-12 m/d, so the run tests the surface alone
through the same solver.

| Id | Case | Set-up | Pass |
|---|---|---|---|
| K1 | Still water and a level pool on soil | Loam strip with fills, 10 %, closed end, no rain, 0.1 d. Start: `p + elevation = H0` in all cells and on the surface, with H0 the surface elevation at x = 6 m. The lower 3 m has a pool. The rest is dry. | No p or p_s changes by more than 1e-6 m. |
| K2, K2h | Steep plane against the kinematic solution | Sealed, 10 %, rain 0.5 m/d from dry, normal-depth end, to 4 t_c, t_c = 1.780e-3 d. Largest step 1e-5 d. K2h halved. | Total outflow at t_c, 2 t_c and 4 t_c within 2 % of the exact value. At 4 t_c, for x >= 0.1 m, depth within 2 % and within 5 mm. |
| K3a, K3ah | Backwater, mild slope | Sealed, S = 0.002, inflow 4.5 m²/d, given end depth 30 mm, 0.2 d from dry, largest step 1e-3 d | See below. |
| K3b, K3bh | Backwater, level bed | Sealed, S = 0, inflow 4.5 m²/d, given end depth 5 mm, 0.2 d from dry, largest step 1e-3 d | See below. |
| K3c, K3ch | Backwater, pool at the foot of the 10 % slope | Sealed, S = 0.1, inflow 4.5 m²/d, given end depth 50 mm, 0.2 d from dry, largest step 1e-3 d | See below. |
| K4 | Wetting and drying | Sealed, 10 %, closed end, rain 0.5 m/d for 0.01 d, then dry to 1 d | At 1 d the depth of every column is within 1 mm of the reference. No depth below zero. |
| K5, K5m | A pool that levels, with flow toward the upslope end | Sealed, S = 0, both ends closed. Start: 20 mm of water on the columns with x > 4.5 m, the rest dry. No rain, 0.1 d, first and largest step 1e-4 d. K5m is the mirror image: column widths in reverse order and water on x < 4.5 m. K5m takes the accepted steps of K5. | At 0.1 d every column depth of K5 is within 1e-6 m of the mean depth. At 0.0003, 0.001, 0.003, 0.01 and 0.1 d the depth of K5m at x is within 1e-6 m of the depth of K5 at 9 m - x. |

**Water balance of every check run.** Water at the start, plus rain, plus inflow, minus outflow, minus water at the
end. Water is the surface water and the ground water. The difference is at most 0.05 L per metre of channel length
for K1 to K3, and at most 0.001 L per metre for K4, K5 and K5m. A miss of this mark is a miss of the check.

**Reference for K4.** A level pool on the same columns with the same smoothed pond: `p_s = S (x - x0)` at each
column center where x is more than x0, and dry up the slope from x0. x0 is set so that the sum of depth times width
equals the rain, 0.045 m² per metre. The pool is about 0.95 m long and 95 mm deep at the closed end. The report
gives the depth at the center of the last column, computed and reference. The reference keeps the code's convention,
pressure head = depth. The true value differs by the factor cos(angle). That is 0.5 % of 95 mm, half of the mark.

**The K5 mark and the law.** If the level difference is less than about 1 mm, the law is a linear diffusion. At
10 mm depth the slowest mode then decays at about 1e4 per day (estimate). The run time of 0.1 d is thus sufficient
for a mark of 1e-6 m.

**Exact values for K2.** With `a = sqrt(S)/n` and rain r: total outflow is `(3/8) a r^(5/3) t^(8/3)` up to t_c, and
`r L (t - (5/8) t_c)` after it. Steady depth at x is `(r x / a)^(3/5)`. A column's depth is compared at its downslope
face.

**What a miss of K2 means.** The code solves a diffusion wave and the exact value is kinematic. At a steady state the
two differ in depth by about `0.3 (dh/dx) / S`. The estimate is 0.11 % at x = 0.1 m and 0.02 % at 9 m, where the
depth is 0.89 mm. The stored volume differs by less than 0.1 %. These are estimates from the steady form. They are
far less than the marks of 2 % and 5 mm. A miss of a K2 mark is thus a failure of the code (columns and time steps
included), not of the law.

**Reference for K3.** A separate integration in the test file (fourth-order Runge-Kutta) of `dh/dx = S - G(h)`, from
the end depth up the slope. G(h) is the exact inverse of the face law for the given inflow. It does not use the
solver's flux code.

**K3 pass.** Outflow equals inflow within 0.1 %. K3a and K3b: depth at every column within 2 % of the reference and
within 5 mm, and the largest error with halved widths is not larger than at F1. K3c: depth at every column within
5 mm. Its largest relative error is reported, because the front is sharp.

The plan's marks are 2 % for volumes and 5 mm for depth. Sheet depth on the strip is about 1 mm, so a 5 mm mark alone
tests little. The relative marks above are tighter. They are not looser than the plan's.

## 5. Strip runs (report only)

Nine units, F1, 10 %, long storm, head-driven, normal-depth end. All other settings are those of the partner run,
the time step settings included.

| Order | Id | Soil | Fills | g0 | Partner, kinematic (wall, accepted steps) | Partner, ATS | Cap [s] |
|---|---|---|---|---|---|---|---|
| 1 | HA2 | loam | no | 1e-4 | `ats_strip/inhouse_loam_F1_N9_S0.1_control` (81 s, 461) | L2 | 1,800 |
| 2 | HA2a | loam | no | 1e-3 | as HA2 | as HA2 | 1,800 |
| 3 | HA2b | loam | no | 1e-5 | as HA2 | as HA2 | 1,800 |
| 4 | HA1 | loam | yes | 1e-4 | `unit2d_strip_tool/A1_loam_F1_N9_S0.1` (105 s, 477) | L1 | 1,800 |
| 5 | HA4 | clay | no | 1e-4 | `unit2d_strip_tool/D2_clay_F1_N9_S0.1_control` (408 s, 1,649) | C2 | 3,600 |
| 6 | HA3 | clay | yes | 1e-4 | `unit2d_strip_tool/verify/a/SS5_strip_clay_long_F1_S0.1` (1,870 s, 3,515) | C1 | 7,200 |

The partner folders are under `~/parflow-runs/`.

**HA2a and HA2b.** K3 cannot see g0, because its reference uses the same law. These two runs show what g0 changes.
Their readings are reported with the difference from HA2. They have the gates of strip runs, and they do not set the
outcome. A capped or stalled one is reported as not read. They show g0 on a 10 % strip without fills only, where I
expect G near S. They say nothing about level parts.

**Stored comparisons.** Folder `~/parflow-runs/ats_strip/record/`. The readers are in
`prototype/ats_strip/record/`. Each file holds the ATS values under `ats` and the kinematic partner's values under
`comparator`. No ATS run is made.

| Run | File | sha256, first 16 |
|---|---|---|
| HA2 | `L2_loam_F1_N9_S0.1_control.vs_ctlF1.json` | 02be312249a474a2 |
| HA1 | `L1_loam_F1_N9_S0.1.vs_A1.json` | b42586987e1e250e |
| HA4 | `C2_clay_F1_N9_S0.1_control.vs_D2.json` | 475441108d0d0a4a |
| HA3 | `C1_clay_F1_N9_S0.1.vs_SS5.json` | ae280eb2f8cfebfe |

**Readings.** The new runs are read with the same keys.

| Reading | Key in the file | Unit of the difference |
|---|---|---|
| Outflow at 0.9 d | `end` > `outlet@end` | L per metre, and percent of the rain (2,700 L) |
| Change of stored water | `site` > `dW_L` | the same |
| Surface water at the end | `site` > `dSurf_L` | the same |
| Fill intake (in a control, the intake at the fill's place) | sum over the nine units of `units` > `F@end` | the same |
| Peak rate | `end` > `peak` | L/d per metre |
| t10, t50, t90 | `end` > `t10`, `t50`, `t90` | d |

t10, t50 and t90 are the first times that the outflow reaches 10, 50 and 90 % of the **kinematic partner's** final
outflow. This holds for all three codes, as in the stored files. Each reading is given as a difference from the
kinematic partner and from ATS. For each soil, the channel effect (fills minus control) is given in the same way.

**Also reported.** The largest flow up the slope at any face. The wall time. The accepted steps of each new run
beside those of its partner. A much smaller step count is itself a finding, and the report says so.

**The old estimate.** The ATS strip registration estimated that diffusion wave against kinematic gives under 0.5 % of
the rain (estimate, not measured). The report states the measured difference for our law beside it.

**Cost stop.** The wall time of the new law is not measured. After HA2, HA1 and HA4, project HA3 as 1,870 s x the
largest ratio of new wall to partner wall in these three runs. If the projection is over 3,600 s, HA3 goes to Arik
first.

**Gates per strip run.** Completed under the cap. No step under 1e-7 d after a failed attempt. Water balance within
0.05 L per metre of channel length for each unit region, each fill and the whole domain. Every reading exists and is
finite.

## 6. Outcome words

The plan says: "A step starts only when the step before it passes."

| Outcome | When | What steps B to E do |
|---|---|---|
| **Step A passed** | All check runs pass, and HA1 to HA4 pass their gates. | Step B starts after its addition is accepted and Arik has seen the sand values. |
| **Not established for one soil** | All check runs pass. A strip run of that soil (loam: HA2, HA1. Clay: HA4, HA3) misses a gate, or it is capped or stalls and Arik approves no rerun. | Step A passed for the other soil. Steps B to E go on for that soil only. The soil without a pass stops and goes to Arik, as the plan's branch rule does for clay. |
| **Not established** | A check run is capped or stalls and Arik approves no rerun. Or both soils are not established. | Step B does not start. |
| **Step A failed** | A check run misses a mark after two code repairs. | No step from B to E starts. Arik gets the finding. |

HA2a and HA2b do not set the outcome. After a code repair, all check runs run again in new folders. The strip runs
already done run again too. Each start counts.

**What a pass means.** The code solves the stated surface law on these cases. It is no evidence that this law is the
right one for thin flow on a real hillside. It is no mesh or step study of the strip with the new law. No result
applies to the new sand.

## 7. Cost, ledger and rules

- **Named launches:** 18 (12 check runs, 6 strip runs). Each start of one of these counts, reruns included. Each
  start of a case at a registered size counts too.
- **Accepted by the reviewer:** pytest runs on small meshes during the build are not launches. I tell Arik this
  reading.
- **Authority for these runs (the reviewer's reading):** Arik's "3) yes" covers them inside the 80 h. Arik gets the
  run table in the next report. HA3 needs Arik first if its projection is over 3,600 s.
- **Caps:** 600 s for each check run. The caps of §5 for strip runs. The sum of all caps is 7.0 h. It is not a
  projection. The plan's allowance for steps A to D is 3 h, and its limit of 80 h governs.
- Run folders: `~/parflow-runs/package1/stepA/<id>/`. Launcher: `capped_any.py`.
- The check runner, the reader and their tests are committed and accepted by the reviewer before the first run.
- One run at a time. Clean tree. Mains power as its own shell condition. No tracked file changes while a run goes.
- A capped, stalled or failed run is not run again without Arik. A written result is not rewritten.
- The record goes to the reviewer (Codex and Antigravity at the reviewer's choice) before its commit. No push without
  Arik.

## Addition 1 (before the first run): the stop rule of the inner surface solve

§2 says that the tolerance does not change. The outer test does not change: the largest |R| / weight is at most 1e-8 m. The inner surface solve has its own aim and stop rule. The build made this rule before any named run, because tests showed that deep water at rest cannot meet the inner aim.

**Rule.** The inner solve finds p_s for all columns together. The residual of column i is r_i = |F_i| / dx_i [m].

1. A column passes if r_i is at most max(1e-12, n_i) and at most 1e-8. Here n_i = 4 × eps × Σ_j |∂F_i/∂p_j × p_j| / dx_i, and eps = 2.22e-16. The solve passes if all columns pass.
2. If the line search finds no lower point and the largest r_i is at most 1e-10, the solve passes.
3. If the largest r_i does not halve in 10 iterations and is at most 1e-6, the solve gives up. It also gives up after 200 iterations, or on a non-finite value.
4. A solve that gives up fails the step. The registered step control then shortens the step.

**Record.** Each run writes these counts to `summary.json`: solves accepted at the aim (1e-12), accepted by rule 1 above the aim, accepted by rule 2, and given up. It also writes the largest accepted r_i. The reader reports them. The counts include the trial points of the outer solver. They set no mark.

**Measurements** (not registered cases): a level pool at rest on a 10 % slope, closed end, F1 column widths, F0 rows. The step sizes tried were 1e-7, 3e-7, 1e-6, 3e-6, 1e-5, 3e-5, 1e-4, 2e-4, 4e-4, 6e-4, 1e-3 and 2.5e-3 d.

| Greatest depth [m] | Largest step that passes [d], sealed | Largest step that passes [d], with soil |
|---|---|---|
| 0.2 | 2.5e-3 | 2.5e-3 |
| 0.3 | 2.5e-3 | 1e-3 |
| 0.5 | 2e-4 | 2e-4 |
| 0.9 | 3e-5 | 3e-5 |

With F1 rows and fills, the 0.3 m pool of K1 on a 3 m strip gives 3.4e-9 m at 1e-4 d (pass), 1.009e-8 m at 6e-4 d (fail) and 2.1e-8 m at 2.5e-3 d (fail). The limit is not a smooth function of the mesh, because rounding differs between meshes.

**What follows.**

- K1 takes short steps and has failed steps. Its marks do not change. If K1 misses its 1e-6 m mark for this reason, it is a miss.
- Deep water at rest costs many steps. At 0.5 m, one day needs at least 5,000 steps. At 0.9 m, one day needs more than 30,000 steps. At the largest step, one day needs 400 steps.
- All the depths above pass at steps far above the minimum step of 1e-7 d. Thus the limit is a cost limit. It applies to ponded channels and closed ends in steps C to E.

## Addition 2 (before the first run): what the review of the code at 882e613 changed

The reviewer's read of commit 882e613 (Codex, then the reviewer's check) asked for these changes. No named run exists yet. No mark changes.

**One code for all runs.** The reader judges only runs of one code. All 12 check runs and all 6 strip runs carry the same git head and a clean tree. Both reports state that head. A mixed set reads "not read", and the reports give no difference between two codes.

A commit of any file changes the head. Thus no commit goes in between the first named run and the last one. This also holds while HA3 waits for Arik.

**Rule 2 of addition 1.** The code also accepted a largest residual of 1e-10 after 10 iterations without halving, and after 200 iterations. Addition 1 did not state that. The code now gives up there. Rule 2 applies only where the line search finds no lower point. Here this means that no step length from 1 down to 1/1024 lowers the sum of |F| enough. "Enough" is the factor (1 - 1e-4 × step length) or less.

Probe runs on smaller meshes (12 checks and 4 strip runs, not registered cases) had no solve that gave up and none that rule 2 accepted.

**Rule 4 of addition 1 is corrected.** It said that a solve that gives up fails the step. That holds for the first inner solve of a step and for an inner solve in a pseudo-transient iteration. At a trial point of the outer line search, a solve that gives up rejects that trial point only. The step fails only if the outer solve then fails. An accepted step thus always has a converged inner solve.

**A non-finite derivative.** A non-finite value in the diagonal of the inner Jacobian makes the solve give up (rule 3). The code no longer replaces it.

**K5m.** If K5m did not take the accepted steps of K5, K5m is "not read". The reader tests this before the marks.

**Set-up of a check run.** The reader reads a check run only if its records agree with §4. These records are the slope, the downslope end, sealed or not, the number of columns, the number of phases (not for K5m), a clean tree, and the end time within 1e-9 d.

**K3 with halved widths.** The gate follows the text of §4: the largest depth error in metres with halved widths is not larger than at F1. The first code also gated the largest relative error. The reader now reports the relative error without a gate.

**Strip balance gate.** It needs a finite value for the domain, for each of the nine unit regions and for each of the nine fill places. If one is absent or not finite, the gate fails.

**"Step A failed".** The reader does not count repairs. Its word after a miss is interim. The record states the number of repairs and Arik's decision on each rerun.

## Addition 3 (after the first results): the balance gate of the reader

This addition comes after results. The first round ran at ee4df6a: all 12 check runs and the strip runs HA2, HA2a, HA2b, HA1 and HA4. HA3 did not run.

**The first reading.** The strip report of the first round says "Not established" (`strip_report_before_HA3.json`, sha256 8b865324...). All 12 check runs pass (`checks_report.json`, sha256 b508cbb8...).

**The defect.** The reader applied the limit of 0.05 L to the "fill" items of runs without fills. A run without fills has no fill cell. Its "fill" item is the intake of the surface at the place of the fill. It is not a balance. The value is 40.58 L in HA2, HA2a and HA2b, and 23.08 L in HA4. The kinematic partner runs record the same values.

**What each run shows.** HA2, HA2a, HA2b and HA4 miss the balance gate only, and only because of these items. Their largest balance item of the domain is 4.4e-5 L. Their largest item of a unit region is 6.4e-6 L. HA1 has fills and passes all gates.

**Who made the error.** The error is in the reader. The sentence "Strip balance gate" of addition 2 repeats it. Point 6 of the reviewer's read of the code asked for nine fill values and did not state the exception. §5 says "each fill", and a run without fills has no fill. An earlier reader in this repository has the correct rule (`reading_strip/strip_gates.py`).

**The corrected gate.** It needs a finite value for the domain, for each of the nine unit regions and for each of the nine fill places. If one is absent or not finite, the gate fails. The limit of 0.05 L applies to the domain and to the unit regions. It applies to the fill places only in a run with fills (setting `features` is true).

**What does not change.** No mark changes. No solver code changes. This repair is not one of the two solver repairs of §6.

**The second round.** §6 applies: all check runs and all strip runs already done run again in new folders (`~/parflow-runs/package1/stepA_round2`). The first folders and the first reports stay as they are. Each start counts. The first round used 17 starts. The second round uses up to 18.

**The record.** It gives both readings side by side: the reading of the reader as committed before the runs, and the reading of the corrected reader. It compares the values of the two rounds run by run. It states the outcome of step A "by the corrected reader" until Arik accepts the correction.

**Approval.** Arik approved on 2026-12-29, in the reviewer session. The question was: "Do you approve the corrected balance gate and the 18 reruns of the first step?" The typed answer was: "Approved, please proceed". The builder session read this message in the transcript of the reviewer session before the commit.
