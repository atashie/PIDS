# PIDS model in three levels: plan, draft 4 (2026-12-29)

**Status:** draft. Codex, Gemini and the reviewer read draft 3 (`reviewer/review_record_draft3.md`, sha256 dfb01568).
All three confirmed the strategy, and confirmed the tactics with changes. Codex found no plan-level blocker. Draft 4
makes the eight text changes. The reviewer checks it by a diff read, with no further outside read.
**This confirms the plan as a plan. It is no evidence that the link works, that it is cheap, or that any feature is
accurate.** Arik has not approved the plan. No run was made for it. Revision 7 (513973c) stays as the record of the
plan that was reviewed before.

## 0. Summary

- Three levels: a full 3-D check model, a cheaper model for the many runs, and a watershed model.
- The cheaper model joins 2-D cross-sections by a "link". Package 1 tests the link.
- **Package 1 tests channels only. It has no tunnels.** A tunnel test comes next. The cheaper model is not used for
  Arik's system before that test.
- The link must pass two tests. Its results are close to full 3-D, and it is fast enough for the planned number of
  runs.
- Package 1 is about 42 to 52 run hours if the coarser mesh passes. It is about 53 to 69 run hours if loam needs the
  finer mesh. The limit is 80. None of these figures is an upper bound.
- The questions for Arik are in §10.

## 1. What Arik decided (2026-12-29)

- Storm events first. Long-term totals are a later benefit, computed from storm results as needed.
- The first use is the comparison of layouts.
- A simpler model does the many runs. A full 3-D model checks it. **The link is tested first.**
- "Ideally the 3d model would follow richards eq; if not possible then we can assess alternatives". I read this for
  the 3-D check model and for the watershed model.
- Channels across or down the slope, **level first**. Across the slope, they mainly infiltrate and feed tunnels. Down
  the slope, they mainly drain the hillslope. Ends usually open.
- Fill of coarse, well-sorted, rounded sand. Spacing and size come from optimization against cost. Rectangular
  channels. A clay base on some lengths only.
- Artificial hillslopes first, then full 3-D, then a real hillslope and watershed. Target scale 1 km. Basic hardware
  must be possible. Other processes later.

## 2. The three levels

| Level | What it is | Code | Runs | Checked against |
|---|---|---|---|---|
| 1. Check model | Full 3-D Richards with surface flow and resolved fill, small cases | Our solver with faces in three directions (new). ATS as a separate code. | Few | Exact cases, mesh and step rules, ATS |
| 2. Middle model | 2-D cross-sections joined by the link | Our solver | Many | Level 1 |
| 3. Watershed model | Richards on cells of about 10 m, PIDS as a fitted exchange | Not chosen | Watershed | Level 2 on patches |

**Fallback.** If level 2 still fails after the repair and the speed measure that §6.4 allows, it goes. The
alternative has two levels. One is
an established iterative 3-D code with coarse spacing along the channel. The other is a watershed model with a routed
1-D network. Antigravity proposes this alternative. Codex and the reviewer keep three levels.

## 3. Tunnels, and what the link leaves out

**Tunnels in the patent application** (`patents/PIDS/AT-NPV-Application-1.pdf`): auger holes drilled through the
channels. They are 3 inches in radius (7.6 cm). They go about 6 ft (1.8 m) deep from ground level, or to bedrock or
saprolite if that is less. The fill is coarse, well-sorted, rounded sand. The application also names tunnels under
sealed surfaces, and tunnels "drilled gradually upslope" near structures. It gives no spacing.

I read the holes through a channel as vertical. The text does not say that for all tunnels. Draft 1 wrongly described
tunnels as sand bodies parallel to the channels.

- Around a vertical hole, water in the soil moves in all directions. The link removes the part along the channel.
  Thus the link as built in package 1 cannot represent a tunnel.
- The expected form keeps all soil faces in a block around each tunnel and links the rest. It is not tested.
- Level channels feed tunnels. Thus **package 1 does not test the main function of level channels.**
- Two more cases are outside the link until each has its own test: soil layers, and a groundwater gradient along the
  channel.

## 4. The link

- Each cross-section is the 2-D model (across the channel and in depth).
- Neighbor sections exchange water in two places only: between their fill cells (the same Richards flux as inside a
  section), and on the surface.
- Soil faces along the channel are removed. No coefficient is fitted.
- Thus the middle model is the full 3-D discretization with some faces removed. On one mesh, their difference is the
  error of the link. It contains no difference between codes.
- **Channel down the slope:** the removed faces are the soil faces that point down the slope. The linked model has no
  downslope flow in soil, also without channels. Without channels it is a row of separate sections that pass
  surface water on. The channel effect is read inside each model. I expect this case to decide the link.
- **Surface flow needs work.** Today it is kinematic, and each column is solved in order down the slope. The link
  needs head-driven flow in two directions, solved together with the soil.
- A clay base is a set of low-conductivity cells under the fill, in the sections that have it.
- **Hardware** (pipes, one-way devices, pumps) is a face between two unknowns with its own flow law. A junction is an
  unknown. The sand law is built first. A one-way law shows that the interface takes a second law.

The June 1-D line used a tuned exchange coefficient and failed. The 1-D network coupled to ParFlow passed no coupled
step. This link has no exchange coefficient and no second code. That is a reason to test it, not a proof.

## 5. Facts that shape the plan

### 5.1 Flow along a sand channel (estimate)

K × S × A is the flow of a full, saturated section at a given gradient. It is not a capacity limit of the system.
S is the sine of the slope angle, as in our code. A = 0.078 m² (0.25 m × 0.3125 m). K = 435 m/d (12/20 sand, Schroth
et al. 1996, table 4). Nobody here has read the paper. Codex read a reproduction of that table (434.7 m/d).

| S | Flow [m³/d] |
|---|---|
| 0.10 | 3.4 |
| 0.02 | 0.68 |

- For a 30 m channel at 1 m spacing, 25 mm of rain in one hour puts 0.75 m³ on its 30 m². At S = 0.10 the channel
  moves about 0.14 m³ along itself in that hour.
- Its pore volume is about 0.8 m³ (porosity 0.35), or about 27 mm of rain on its ground. The free storage is less,
  because the sand holds some water.
- If the fill overflows, flow on the surface along the channel is far larger than flow in the sand.
- Near an open end the gradient is steeper than the grade. In an earlier ParFlow case (old fill, K 864 m/d), a flat
  channel with a 0.35 m drop at its end passed 12.6 times its drainable storage
  (`validation/sanity/fo_shallow_trench_spike__2026-07-07.md`).
- The Reynolds number is q × d / ν (Darcy flux, grain size 1.1 mm, water viscosity). It is about 0.6 at S = 0.10.
  Each run reports the largest value. Above 10, the case is not valid for Darcy flow.

### 5.2 No code is the reference

On the nine-unit strip (10 %, long storm, 2,700 L of rain per metre of channel length), ATS outflow is 21 to 51 L
less than ours (0.8 to 1.9 % of rain). The channel effect differs by 22 L in loam (2.6 % of the effect) and 6 L in
clay (0.9 %). The cause is not found.

## 6. Package 1: the link test, channels only

Tests come before code. The reviewer accepts each driver before its first run.

### 6.1 Steps, one change at a time

A step starts only when the step before it passes. Steps B to E use the new sand (§6.7).

| Step | The one change | Exact checks and runs | Pass |
|---|---|---|---|
| A | Head-driven surface flow, 2-D, old fill | Still water and a horizontal pool stay still. A steep plane approaches the kinematic solution. A steady backwater profile against a separate 1-D solution. Wetting and drying. Then the nine-unit strip, loam and clay. | Checks: within 2 % (volumes) and 5 mm (depth). The strip difference against the kinematic law is reported, not passed. |
| B | New sand, 2-D | One unit, loam and clay, section slope 10 % and level, with and without channels. Mesh levels F1 and F2, and half the largest step. | F1 to F2 within the marks of §6.4. Half step within a quarter of them. |
| C | 3-D faces, closed ends | Identical sections against the 2-D model of step B. The plane and still-water checks of step A, turned into the second horizontal direction, then with the slope reversed. A saturated box with the same pressure profile on its two end faces and no flow on the other faces. | Equal to solver tolerance. The turned checks give the results of step A. Box flow equals K × S × A within 0.5 %, in fill and in soil, in each horizontal direction. |
| D | Open end, full 3-D | Steady inflow to a sealed graded channel. Seepage face on, off, and with no inflow. Clay base edge. One-way law forward, reverse and at the switch. | Outflow equals inflow. Depth within 5 mm of a fine 1-D solution. The face laws act as stated. |
| E | The link | §6.2 | §6.4 and §6.5 |

- If loam fails at F1 in step B, it moves to F2, and F3 is its next level. §6.8 gives that cost.
- If clay fails at F1 in step B, only the clay branches stop. Loam goes on. A ten-section clay run at F3 projects to
  about 5.4 h, over the limit per run. That is a projection at 4 times the cost per mesh level, not a measurement. The
  stop limits spending. It is not evidence about the link. Arik gets a new table for clay.
- All runs close their water balance within 0.05 L per metre of channel length, per section and per feature. Earlier
  runs of our 2-D code closed to about 0.0001 L per metre.

### 6.2 Link cases

One channel unit (1 m wide, 3 m deep), 5 m long, 10 sections, one end open. A clay base on half of the length. The
long storm of the strip qualification (0.5 m/d for 0.6 d), then a drainage period. The mesh level is the one that
passed step B. Level channels run first.

There are **four outcomes**, one for each orientation (level, down the slope) and soil (loam, clay).

| Cases | Level channels | Down the slope |
|---|---|---|
| Base: linked and full, with channels, both soils | 4 | 4 |
| Base: without channels, both soils | see below | 4 |
| Refinements: 20 sections, 2 times the time steps, next mesh level | 12 | 24 |
| Held out | none | 6 |

- **Level, without channels:** this holds only if the whole control is uniform along the channel. That includes the
  end boundaries, the start state and the materials. Then all sections are the same, nothing flows between them, and
  linked, full and 2-D are the same. One full 3-D run per soil confirms it. If it does not, the case is priced again.
  Six 2-D runs give this control at the base, finer-step and finer-mesh levels.
- **Held out:** a 15 m channel down the slope in loam (30 sections), with a clay base on all the length, and on none.
  Also the case without channels. Each linked and full. The code is frozen before these runs.
- The held-out reading is the difference between the two layouts, linked against full. If the two layouts differ by
  less than 4 times the mark in both models, this reading is not established.
- The held-out runs also test a longer channel, down the slope in loam only. All other results apply to 5 m. No
  result applies to 30 m.

### 6.3 What is read

Surface outflow, outflow through the open end, stored water, the channel effect (with channels minus without, same
storm and mesh), peak rate, t10, t50, t90, and heads at named probes. In every full 3-D case, also the gross flow
through the faces that the link removes, in both directions.

**"Per metre"** always means per metre of channel length, in both orientations. One unit is 1 m wide, so 1 m of
channel has 1 m² of ground. In the long storm it gets 300 L of rain.

**Paths.** The link claim needs four paths:

- the open end
- flow along the fill
- flow through the walls and base
- flow from the surface into the channel

A path is active in a case if at least 1 L per metre goes through it in the full model. Each path must be active in at
least one case of an outcome. If one is not, that outcome is **not established** for that path, and uses that need the
path stay closed.

Activity is a screen. It is not an accuracy pass. A path can be active while both models give less than 2 L per metre.
Its reading is then small (§6.4). Such a reading is not decided, and a required reading that is not decided cannot
pass.

Flow on the surface along the channel is a fifth path. The report says if it was active. If it was not, no claim
covers overflow along a channel.

The channel effect must be above 4 times its mark in at least one case of the outcome. If not, the outcome says
nothing about the channel effect, and layout comparisons stay closed for it.

### 6.4 Accuracy test

The linked model is compared with the full model on the same mesh.

| Reading | Mark (percent of the full-model value, and a floor) |
|---|---|
| Volumes | 2 %, at least 0.5 L per metre |
| Channel effect | 2 %, at least 0.5 L per metre |
| Volume through the open end | 5 %, at least 0.5 L per metre |
| Peak rate | 5 %, at least 5 L/d per metre (1 % of the rain rate) |
| Heads | 5 mm |
| Times | 0.005 d (7.2 min) |

- **Small readings.** A volume or rate is reported and not passed only if **both** models give less than 4 times its
  floor. If one model gives more, the reading is tested. Thus 1 L in the full model against 100 L in the linked model
  fails.
- For a signed value, such as the channel effect, this rule uses the size without the sign. Heads and times have no
  such rule.
- Near that limit, a floor of 0.5 L is 25 % of the reading. The report gives the percent difference of each reading.
- **A required reading that is missing or not decided cannot pass.**

**Change of 2026-12-30 (Arik).** Pressure heads are reported and are not required. Water volumes, rates and times stay
required. This applies to step B and to the link test (step E). The words of Arik and the reasons are in addition 1 of
the step B registration.

The numbers must be good enough before the link is judged. Each full-model reading, and each linked-minus-full
difference, changes by at most half of its mark with 20 sections and with the next mesh level. With 2 times the steps,
it changes by at most a quarter.

Each outcome is **passes**, **fails**, or **not established**. A failed prerequisite or an unresolved numerical
difference is "not established". It is not a link failure and it does not start a repair.

**What each result opens:**

| Result for one orientation and soil | What follows |
|---|---|
| Passes accuracy and cost | Level 2 is open for this orientation and soil, after the tunnel test |
| Fails accuracy | One band repair: soil faces stay in a band around the channel. Own run table. Arik decides. |
| Fails cost only | One speed measure (§6.5). Own run table. Arik decides. |
| Fails accuracy and cost | The band repair first, because the speed measure does not change results. Arik decides. |
| Not established | Nothing opens. No repair. Arik decides about a new table. |

- Level 2 is open only for what passed. Example: the level channel passes and the down-slope channel fails. Then
  level 2 is open for level channels only. Down-slope layouts wait for a repair, or use the full model if it is fast
  enough.
- A claim can be not established, stopped by a limit, or changed by a repair. It then does not go to later use. The
  other outcomes can go on inside the limits.
- A numerical problem is never renamed as a link failure or as a pass.
- The band repair and the speed measure are separate. Each is allowed one time in package 1. After each, the accuracy
  test and the cost test run again. For the band repair, the band width also varies. If the held-out case was seen, a
  new one is named before the repair runs.
- A band repair that passes accuracy and misses cost can be followed by the speed measure, if it is not yet used.
  Arik decides.
- If a test still misses and no allowed step can correct it, §2 (fallback) applies to that orientation and soil.
- **A layout comparison runs both layouts in the same model, code and mesh level.**

A pass applies to these materials, this unit width, this storm, and channels without tunnels, layers or a groundwater
gradient along them.

### 6.5 Cost test

The linked and full models have the same unknowns and one global direct solve. Linear solves are most of the wall time
in our runs. Removed faces do not make the model cheap by themselves. Thus the cost is measured, not assumed.

**The target comes from the workload.** Arik gives the number of runs and the calendar time. One run is one layout,
one storm and one soil. Controls add runs. The table gives the time per run that fits, with one run at a time, day and
night.

| Runs | In 14 days | In 30 days |
|---|---|---|
| 100 | 3.36 h | 7.20 h |
| 300 | 1.12 h | 2.40 h |

- Measured for linked and full: wall time, peak memory, time steps, solve time. At 10 and 20 sections in both soils,
  and at 30 sections in loam.
- The target is for one 30 m channel (60 sections) and one storm. The linked model must meet it. It must also take at
  most half the time of the full model, at the largest size measured.
- **30 m is projected, not measured.** 20 sections make the 5 m channel finer, not longer. Only the 15 m held-out
  runs make it longer. The report fits wall time against the number of sections and shows the fit. Clay has no run
  beyond 20 sections. Its projection uses the steeper of two growths: its own from 10 to 20 sections, and that of the
  2-D clay strip. It never uses the loam growth alone.
- **The growth can be steep.** We have 2-D strips that differ 4 times in length. The longer one took 7 times the wall
  time in loam and 14 times in clay (saved runs, one at a time). From cell counts, 30 m in clay takes about 3.5 h.
  With the growth in the strip, it takes about 18 h. The strip is long down a slope with run-on. A channel down the slope is like that. A
  level channel can differ.
- If the full model also meets the target, Arik decides if the middle level is still worth it. A much faster model can
  still matter for a large batch.
- If the linked model misses, one speed measure is tried. Each section eliminates its own unknowns first. Then the
  shared fill and surface unknowns are solved. This solves the same linear system in another order. The results must be
  equal within solver tolerance, and an exact check shows it. Every coupling term stays, also the terms of a soil band.
  Its speed is not measured. If a later form changes the results, §6.4 applies again. It is not built.

### 6.6 Second code: ATS

- ATS runs the full 3-D cases in **loam only**: both orientations, with and without channels. Three are 3-D runs. The
  level control is a one-unit 2-D run.
- Scaled from our real nine-unit ATS runs, one 3-D run takes about 3.3 to 3.6 h.
- One clay run takes about 19.7 h, over the limit. **Clay has no second-code check.**
- If loam needs F2, ATS on F1 cannot tell a code difference from ATS mesh error (§8). In 2-D, one finer mesh level
  took ATS about 10 times longer. The registration can instead run ATS on F2 on a shorter channel, with our model on
  the same channel, inside the 8 h limit. The length that fits is not projected. These runs count in the limits of
  §6.8.
- We have not run ATS with an open end. The registration first shows that its boundary condition matches ours. If it
  cannot, ATS and our full model both run closed ends (4 more runs). Then the open-end results have no second-code
  check, and the report does not give them that status.

### 6.7 The sand

12/20 grade: porosity about 0.35, K about 435 m/d. The retention curve comes from Schroth et al. 1996 (SSSAJ
60:1331-1339). Nobody here has read the paper. If it cannot be had, I find secondary values, label them, and ask Arik
before step B.

The patent application gives 26.7 to 266.7 inches of water per day at about 2 degrees. If these are Darcy fluxes, they
imply K of about 19 to 194 m/d. If they are pore velocities, K is about 7 to 68 m/d. Both are below the value for
12/20 sand. The sand grade is Arik's decision.

All earlier strip records stay valid for the old fill only.

### 6.8 Cost and limits

Run hours. Each total is the sum of its rounded rows.

| Part | F1 passes, low | F1 passes, high | Loam on F2, low | Loam on F2, high |
|---|---|---|---|---|
| Steps A to D (an allowance, not a projection) | 3 | 3 | 3 | 3 |
| Link cases, level channels | 10 | 13 | 13 | 17 |
| Link cases, down the slope | 18 | 24 | 24 | 32 |
| Held out | 1 | 1 | 3 | 6 |
| ATS | 10 | 11 | 10 | 11 |
| Total | 42 | 52 | 53 | 69 |

- **Low:** time in proportion to cells. Loam F3 takes 4 times F2.
- **High:** time grows with the number of sections as it grew with the number of units in the 2-D strip. The powers
  are 1.41 in loam and 1.88 in clay, counted from the saved nine-unit runs. Loam F3 takes 5.8 times F2, as F2 did
  over F1.
- Neither figure is an upper bound. A 3-D direct solve can grow faster than both.
- Controls are priced as runs with channels, which is high.

- **Named launches:** 66. Level: 24 (16 with channels, 2 checks, 6 2-D controls). Down the slope: 32. Held out: 6.
  ATS: 4. Closed ends for ATS add 4. The rest of the 120 is for steps A to D, reruns and checks.
- **Limits:** 80 run hours in total, and this limit governs. 4 h per run of our solver, 8 h per ATS run. 120 launches.
  Every start of a solver counts, reruns and checks included.
- The band repair and the speed measure are not inside the 80 hours. Each gets its own table and limit.
- **Go or stop:** all remaining work is projected again from measured times. This occurs after the first timed 3-D
  run of each soil, and after each group of runs. If it does not fit the limits, the work stops and Arik gets a new
  table.
- **A branch runs only while it can pass.** A branch is one orientation and soil. If a base case misses a mark, only
  the refinements that decide between "fails" and "not established" run.
- Two code repairs after a failed exact check, inside these limits.

## 7. After package 1 (outline, no approval asked)

- **Package 2, tunnel test.** A vertical tunnel through a channel, soil faces kept in a block around it, linked
  elsewhere, against full 3-D. It needs its own exact check (radial flow to a hole). It does the accuracy test and the
  cost test again. A 15 cm hole needs cells of a few cm around it, and these can set the cost. It comes before the
  middle model is used for Arik's system. Layers and a groundwater gradient get the same kind of test before use.
- **Package 3, range of shapes.** Depth, width, spacing, grade from zero to 10 %, clay base fraction and length, and
  tunnels. Figures from the application: depth 0.3 to 0.6 m, width about 0.3 m, spacing 0.9 to 1.5 m. The last
  qualification took about 30 run hours in 2-D. This package takes more.
- **Package 4, the fitted exchange.** Its form is open. One store per 10 m cell cannot route water along a 30 m
  channel. Thus the form needs channel stores that pass water from cell to cell. Its inputs must be states that a 10 m
  cell has. A case outside the tested range is flagged, and the report gives the flagged share. The run continues.
- **Package 5, the watershed code.** Richards. ParFlow is the first candidate and is not chosen. First, a short
  diagnosis of why the earlier coupling to ParFlow passed no coupled step. Then one cell, an artificial hillslope, and
  a hillslope and a watershed from the literature.
- **Long-term totals.** Each run saves its end state and water balance. Totals over many storms also need a model of
  drainage and evapotranspiration between storms. It is not built, and no long-term number is claimed until it is.

## 8. Error budget

Within one step, both models run the same case: same layouts, storm, boundary conditions and size. From step to step
the domain grows. A volume difference is then carried up per metre of channel. That is an assumption, and the report
says so.

| Step | Differences measured | Held out |
|---|---|---|
| Level 1 numerical | Sections, mesh, time step | None |
| Level 1 code | Our 3-D against ATS (loam only) | None |
| Level 1 to 2 | Linked against full 3-D, and the numerical changes of level 2 | The 15 m layout pair |
| Level 2 to 3 | Fitted exchange against level 2 on patches, and the numerical changes of level 3 | Whole layouts and whole storms. A check of several cells with routing along the channel and groundwater feedback. |

- To the watershed, a systematic volume error of the exchange is assumed to add over cells with no cancellation. For
  the peak and timing at the watershed outlet, no rule exists yet. The check of several cells measures them.
- **Report rule:** add the measured differences on a layout comparison at all steps below, as sizes without signs.
  Differences do not cancel. A difference between two layouts is "resolved against the tested differences" only if it
  is larger than this sum. If a required difference is missing or not established, the report says "not resolved".
- Both layouts of a comparison run in the same model, code and mesh level.
- If loam runs on F2 and ATS on F1, the loam code difference contains ATS mesh error. The two cannot be told apart,
  and the report says so.
- Clay has no second-code difference. Each clay statement says "no second-code check". The report does not claim that
  this difference is zero.
- The sum is not an error bound.

## 9. Old open questions

- **Speed test of revision 7:** ATS no longer does the many runs. I propose to hold it.
- **One-unit ATS pair on the finer mesh:** we have ATS runs of the nine-unit strip on two meshes. From the coarse to
  the middle mesh, the channel effect in loam moved 23 L toward ours. A one-unit pair shows how much the one-unit ATS result changes with a finer
  mesh. It cannot give the next value of the nine-unit series. Antigravity wants it required. The coarser runs took
  about 5 min each. Limit 1 h per run.
- **Tolerance between the two codes:** volumes within 2 % of rain, the difference between two layouts within 5 % of
  that difference. These numbers are a choice of tolerance, not evidence: I set them after the gap of §5.2 was seen,
  and that gap passes them. 2 % of rain is 54 L, which is 13.6 % of the loam outflow with channels. Timing gaps over
  0.005 d in the old records are not covered.

## 10. Questions for Arik

Nothing below is approved yet. The earlier "ok" approves none of it.

**Needed to start package 1**

1. Tunnels: are they vertical auger holes through the channel floor? Are they 6 inches (15 cm) across, and about 6 ft
   (1.8 m) deep from ground level, or to bedrock or saprolite? The application also has holes drilled upslope near
   structures. Are those part of your system?
2. Workload: about how many runs do you expect, and in how much calendar time?
3. Do you approve package 1 (channels only, at most 80 run hours), with the tunnel test next? I suggest yes.
4. Do you approve the pass marks of §6.4?
5. Is the sand 12/20 grade? Can you send Schroth et al. 1996?

**Choices that can come with it**

6. Do you accept the tolerance between the codes (§9), or do you want the differences reported only?
7. Do you want the finer one-unit ATS pair? I suggest yes.
8. Do you agree to hold the speed test? I suggest yes.
9. Do you want step A compared with the 2-D ATS strip runs that we have? It needs no new ATS run and can bear on the
   21 to 51 L gap. I suggest yes.
10. Do you want a small clay ATS case (3 to 4 sections, about 6 to 8 h for each run with channels)? It gives clay some
    second-code check.
11. Do you want one case on a graded contour (10 % across, 2 % along)? It can wait for package 3. I suggest that it
    waits.

## 11. Set by the registration, and not included

The registration of package 1 sets:

- readings, sampling and probe places, with probes across the clay base edge and near the open end
- the drainage period, datum and start state, and distances to boundaries
- the faces kept at material edges, and the place of the clay base against the sections
- sand parameters, packing and source quality
- the tolerances of step A and the 1-D reference of step D
- activity thresholds: 2 L per metre, the small-reading limit, or tighter (never looser than §6.3)
- the readings on the internal paths
- the peak rate, separately for surface outflow and for the open end
- the nonlinear solver tolerance, well under the balance mark of §6.1
- how the time steps are refined
- the numerical check of the 15 m case
- the launch ledger

Not included: the exclusions of revision 7 §8, except basic hardware, which now has a place in the face list. Pipe and
pump laws are not built in package 1. All limits and marks above are proposals. No run establishes them. The
repository holds no measured PIDS data. All results are model predictions.
