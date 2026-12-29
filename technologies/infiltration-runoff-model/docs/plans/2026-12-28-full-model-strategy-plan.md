# One coupled model for all PIDS features: plan, revision 7 (2026-12-28)

**Status:** draft. Arik has not approved it. No run was made for it.

**Review:** both outside reviewers read revision 6 (sha256 891f9a8d). The strategy is **confirmed** by Codex, by
Gemini and by the reviewer (pids-5d). The tactics are **confirmed with one change** by Codex and **confirmed** by
Gemini, with the three choices of §9 left to Arik. Revision 7 makes the change. It changes text only. No outside
reviewer read it. The reviewer checks it against revision 6. The confirmation is of the plan as a plan. It is no
evidence that ATS passes the speed test, or that any feature is accurate. Records in
`~/parflow-runs/full_model_plan_review/`: `review_record.md`, `review_record_round2.md`, `review_record_round3.md`,
`review_record_round5.md`, `review_record_round6.md`, `codex_plan_review6.log` and `agy_plan_review6_raw.txt` (Gemini,
run by Antigravity).

## 1. Summary

- **Target:** one model that solves surface, unsaturated and saturated flow with all PIDS features in one system.
- **Today:** our 2-D slice model. Sand trenches that store water. No flow along the channel, tunnels, clay base,
  outlet or soil layers. It is not a ParFlow module.
- **Engine:** not decided. ATS gets a bounded speed test with fixed marks and limits. It is not adopted.
- **Main risk:** on the same case ATS is 100 times slower than our code in loam and 34 times slower in clay.
  Both reviewers expect the speed test to be hard to pass.
- **Order:** Arik's decisions, then the speed test if the decisions call for 3-D, then one 3-D proof case, then
  the features.
- **The proof work is long.** At the speed marks, stage 4 alone is about 290 hours of run time.
- **The speed test reopens** the 2026-12-17 decision (no move to ATS now). Only Arik can reopen it.

## 2. Decisions for Arik (they come first)

| # | Decision | Why it matters |
|---|---|---|
| 1 | Channel direction: down the slope, level on contour, or graded across the slope to an outlet | Sets the model domain |
| 2 | Channel ends: closed or an outlet | Sets whether water leaves along the channel |
| 3 | Tunnel interior: open bore, gravel or sand. The application gives sand fill as one embodiment. | An open bore does not obey the soil-water equation |
| 4 | Tunnel spacing and placement, also under sealed areas. The application gives size and depth, not spacing. | Separate tunnels need 3-D or a reduced element |
| 5 | One channel geometry: width, depth, shape, spacing | The sections below use more than one |
| 6 | Fill: conductivity, anisotropy, porosity, retention | Sets how fast and how much the channel holds |
| 7 | Clay base (claim 1 as amended) or all-sand channel | Two configurations need two sets of tests |
| 8 | Soil layers and depth to saprolite, from a site or as ranges | Controls deep drainage |
| 9 | Target size: one slice, a few channels, or a site area | Sets the cell count and the speed marks |
| 10 | Do the 36 hours cover the run with channels **and** the run without? The plan assumes yes. | Sets the speed marks |
| 11 | The list of exclusions in §8 | "All PIDS features" needs a boundary |
| 12 | One-unit ATS pair on mesh F2 (Arik skipped it on 2026-12-27) | A finer-mesh check of the gap in §3.5 |
| 13 | Approve the speed test (§7.2, package 1) | Reopens the 2026-12-17 decision |
| 14 | How a difference between our strip and ATS is judged: a mark that Arik sets before stage 3, or a difference that is reported without pass or fail (§3.5) | The two codes differ by more than the §7.1 marks today |

### 2.1 What the answers do to the route

| Row | Answer | Route | Run the speed test? |
|---|---|---|---|
| A | Level channels, closed ends, no separate tunnels, uniform slope | The 2-D cross-section holds the geometry. Add layers, the trapezoid and the clay base to our strip. No 3-D model is needed. | No |
| B | Level channels with separate tunnels | 3-D, a slice or a few channels | Yes |
| C | Level channels with an outlet at an end | 3-D, a few channels by the channel length. The marks of §7.2 fit only about 30 m² of plan area (for example 3 channels by 10 m). For a larger area they are computed again. | Yes |
| D | Channels down the slope | 3-D, half a spacing by the slope length | Yes |
| E | Channels graded across the slope to an outlet | The whole site is the smallest domain. At 4 times today's ATS speed, a clay quarter acre is still about 480 core-hours for the run with channels, and about 760 for the pair. Meshed ATS on this laptop is out. The choice is reduced elements or a larger computer. | No |
| F | Open-bore tunnels | Neither code has this element. A formulation comes first. | No |
| G | Gravel fill | The Darcy law is not assured. A check of the flow law comes first on every route, also row A, before any speed test or stage 3. If the law fails, gravel joins row F. | Only after that check, and if no row says No |
| H | The route needs 3-D, and the target is a site area or 90 m² of plan area or more (3 slices of 30 m) | At the marks of §7.2 one slice takes up to 18 h for the pair, and three take more than the 36 h budget. Meshed ATS on this laptop is out. The choice is reduced elements or a larger computer. | No |
| I | Point inflow from roofs, network junctions, or tunnels off the symmetry planes | 3-D, a few channels. It replaces rows A, B and D. | Yes |

- If more than one row applies, a No overrides a Yes. If two Yes rows apply, the larger domain is used.
- Rows A, B and D do not apply with any input of row I.
- The marks of §7.2 are for one slice of 1 m × 30 m. For another plan area they are computed again.
- Level channels with closed ends, no separate tunnels, a uniform slope and no input of row I stay 2-D at any site area.

## 3. Facts that shape the plan

### 3.1 Run time on the same case

Nine units, mesh F1 (24,948 cells), 10 % slope, long storm, with channels, this laptop, one process. ATS ran in a
Linux container with other runs beside it. This is an observation, not a controlled benchmark.

| Soil | Our strip: wall / steps | ATS: wall / steps | Wall ratio | Step ratio | Ratio of time per cell and step |
|---|---|---|---|---|---|
| Loam | 105 s / 477 | 10,543 s / 8,836 | 100 | 18.5 | 5.4 |
| Clay | 1,870 s / 3,515 | 63,782 s / 51,704 | 34 | 14.7 | 2.3 |

Without channels, ATS took 11,761 s in loam and 34,130 s in clay.

### 3.2 Why ATS takes many steps

- The ATS step controller grows the step only if a step needs fewer than 7 iterations.
- Loam needed 8.8 on average. 8,184 solves needed 7 to 18 iterations, where the controller holds the step.
  8,495 consecutive steps were equal in size. The median step was 6.35 s. The largest allowed step (43 s) limited
  only 4 % of the steps.
- Clay needed 10.4 on average. No step reached 43 s.
- **One remedy was tried and failed** (one loam unit): threshold 7 to 13 gave 4,150 steps for 4,818. Failure lines
  went from 86 to 658 (656 failed solves and 2 rejected iterates). Wall time went from 329 s to 535 s.
- The runs use GMRES with a direct factorization as preconditioner. Block ILU completed one loam unit (11,540
  steps, 1,672 s, against 762 s), but 92 % of its inner solves hit their limit. boomerAMG was not tried.
- Four processes were slower than one on two loam units (1,506 s against 1,016 s).
- Clay needed a small smoothing of relative permeability near saturation. Without it the run stalls at the start
  of ponding.

Thus no single setting is known to make ATS fast. A change of linear solver does not lower the iteration count that
holds the step.

### 3.3 Size of a 3-D case

Channels 1 m apart, 1 m cells along the channel. Scaled from the nine-unit F1 runs with channels in ATS: 4.8e-5 s
per cell and step, with their step counts. Tunnel refinement and extra 3-D steps are not included. F1 and F2 are
the meshes that our strip qualified for clay and loam.

| Domain | Cells | Loam [core-hours] | Clay [core-hours] | Memory, rough |
|---|---|---|---|---|
| One slice 1 m × 30 m, F1 | 83,000 | 10 | **57** | 1.6 GB |
| One slice, F2 (our loam mesh) | 333,000 | **39 or more** | not needed | 6.3 GB |
| Quarter acre, F1 | 2,800,000 | 330 | 1,900 | 53 GB |
| Quarter acre, F2 | 11,200,000 | 1,300 or more | not needed | 210 GB |

**These are low estimates.** From one clay unit to nine, the steps rose from 23,289 to 51,704. The time per cell
and step rose from 2.9e-5 to 4.9e-5 s. The nine-unit run had the control run beside it for about 54 % of its time.
The slowdown from that was not measured.

The run without channels takes about half as long in clay and 1.1 times as long in loam. The coarse mesh F0 is
cheaper, but its loam channel effect in ATS is 45 L from our F2 value (§3.5).

The budget is 36 hours per storm and site, on a laptop with 4 fast cores and 16 GB. **At present speed a slice does
not fit** in clay, or in loam on F2.

**The memory figures are rough.** They use 19 kB per cell. That figure is from 2-D ATS runs with a direct solve,
counted over the cells of both ATS meshes (ground and surface). The projections count ground cells only. A direct
solve uses more per cell in 3-D. An iterative solver, which package 1 requires, can use less. Neither is measured.

### 3.4 Flow along a channel: an estimate, not a bound

Q = K × A × S, with A = 0.30 m × 0.45 m, spacing 1.2 m and rain 20.8 mm/h (0.60 m³/d per metre of channel).
§3.3 uses 1 m spacing. Decision 5 fixes one geometry.

| Fill K [m/d] | Source | Channel length whose own rain Q can carry, 2 % / 10 % slope |
|---|---|---|
| 19 to 194 | patent rate at about 2 degrees, read as a Darcy flux (not verified) | 0.1 to 0.9 m / 0.4 to 4.4 m |
| 864 | our fill | 3.9 m / 19 m |

The gradient that drives Q is that of total head, not the terrain grade. A closed end sets zero flow through the
end. It does not make the gradient zero along the channel behind it. The gradient is steep near an open end or a
tunnel. In our ParFlow cases a dead-flat channel with an open end carried 12.6 times its drainable storage
(`validation/sanity/fo_shallow_trench_spike__2026-07-07.md`). Water also flows on the surface above a full channel.
**This estimate does not settle how much the channel conveys.** The model must compute it.

### 3.5 No code is the reference

Outflow of the nine-unit strip, 10 %, long storm, 2,700 L of rain per metre of width. ATS ran on mesh F1. Our strip
ran on its design meshes: loam F2, clay F1.

| Outflow [L per m] | ATS | Our strip | Difference |
|---|---|---|---|
| Loam with channels | 369 | 397 | −29 |
| Loam without | 1,199 | 1,250 | −51 |
| Loam channel effect | −830 | −852 | +22 |
| Clay with channels | 1,223 | 1,244 | −21 |
| Clay without | 1,845 | 1,871 | −27 |
| Clay channel effect | −622 | −627 | +6 |

The cause is not found. 9 of 14 loam readings and 7 of 14 clay readings are over their marks. On the same mesh F1
the loam channel effect differs by 16 L. From F0 to F1, ATS moved by 23 L in the loam channel effect and by 45 L in
the outflow without channels. ATS was not run on a third mesh. Clay has no ATS mesh check.

**Rule:** neither code is truth. The gap above is an observed difference. It is not an error bound, and it does not
transfer to new geometries.

**References for new features.**

- An exact solution or limit is used where one exists. A separate code is also used where one exists (the 1-D
  column, the axisymmetric tunnel solution).
- A cross-section case also has the other 2-D code as an independent check. That is our code if ATS is the engine,
  and ATS if our code is the engine. Our code lacks the trapezoid, layers, the clay base and anisotropy today. It
  needs each one before it can check that feature. That work is inside the stage limit.
- **Decision 14 says how a difference between the two codes is judged.** They already differ by more than the §7.1
  marks on the nine-unit strip. Stage 3 does not open before this decision. My recommendation is a mark that Arik
  sets. It is set after a look at the present difference, and the registration says so.
  - With a mark, a difference over it fails the test. Stage 3 then opens with the nine-unit comparison under that
    mark. If it fails, no new 2-D code is written for these checks, and the matter goes to Arik.
  - Without a mark, the difference is reported and is not pass or fail. A feature with no exact limit and no other
    separate code is then judged as a 3-D-only feature is (next bullet).
- A feature that exists only in 3-D, with no exact limit and no separate code, has as its reference the same code on
  a finer mesh. This is self-convergence. It is not an independent check, and the report says so.

## 4. Strategy

### 4.1 Candidates

| Candidate | For | Against | Position |
|---|---|---|---|
| ATS, features meshed | Coupled surface and Richards flow on free-form meshes. Outlet, seepage face and evapotranspiration are in its source. | Speed (§3.1). No thin barrier, periodic sides, wells or pipes. Parallel gain not shown. | **Bounded test** |
| Our code in 3-D, features meshed | Much faster in 2-D. Exact Jacobian. | New 3-D solver, meshes, terrain and layers. A direct solve will not scale. Not measured. | Open |
| Our cross-sections, coupled to a 1-D channel and a tunnel element | Cheapest. Uses the fast code. | Reduced elements need a meshed reference first. A 1-D network route was retired here. | Open |
| ParFlow module | Fast on featureless ground | One horizontal cell size. New C code. | Not recommended |
| DuMux, OpenGeoSys, PFLOTRAN, others | DuMux has 1-D elements in 3-D | No coupled surface flow found. Checked from search snippets only. | No better open engine is known |

### 4.2 Channel direction and domain

| Channel direction | Smallest domain without tunnels | With separate tunnels |
|---|---|---|
| Down the slope | Half a spacing × slope length | The same, with tunnels on its symmetry planes |
| Level, on contour, closed ends | Today's 2-D cross-section | 3-D |
| Graded across the slope, to an outlet | The site | The site |

A single slice assumes identical, symmetric neighbors. Junctions, uneven terrain and uneven tunnels break this.
A multi-channel case tests the reduction before its results are used for a site.

### 4.3 What the earlier work showed

- Some clay runs with meshed features stall in ParFlow. Other meshed ParFlow cases passed.
- The June 1-D embedded line with a tuned exchange coefficient failed.
- The 1-D network coupled to ParFlow passed no coupled step as registered. Arik retired it on 2026-12-17.
- The one-system prototype did not finish its first case. Its record draws no general conclusion about coupling.
- ATS with a meshed trench gave 4.7 % more than the ParFlow reference, 0.4 L outside the mark. It used four processes
  against one and took about 80 times the wall time.
- Our 2-D strip is qualified for one storm, one start and one geometry.

### 4.4 First test of each alternative (no work before Arik chooses)

- **Our code in 3-D.** The nine-unit clay case, extruded a few cells along the channel, with an iterative solver.
  Pass: it matches the 2-D strip within the marks, and the measured time per cell fits the target size.
- **Cross-sections with a 1-D channel and a tunnel element.** One channel of finite length with an open end against
  a fine 3-D reference. The reference runs once, so it can be slow. Pass: outflow and channel volume within marks.
- **ParFlow module.** Not recommended. No test is planned.
- **Other engines.** First show the coupled surface and Richards problem on a plane. No shipped case was found.

## 5. Tactics: each process

Each test passes if its readings are within the §7.1 marks of the named reference. §3.5 says which references
are independent.

| Process: how it is modeled, and today | Main risk | Test and reference |
|---|---|---|
| **Rain.** Time series. Today one steady storm. | Wrong volume or timing | A short intense storm. Volume and change times against an independent integration over the projected area. |
| **Surface flow.** Diffusion wave on the 3-D surface. Today down-slope only. | Thin sheets, steep ground | Analytic plane hydrograph. Still water stays still. Wet and dry front. A backwater case with a fixed tailwater against a computed profile. |
| **Infiltration.** Implicit surface and soil coupling. Today yes. | Top mesh too coarse | Ponding start and total intake against a fine 1-D solution from a separate code |
| **Unsaturated flow.** Richards. Today loam and clay. | Wrong front | Profiles and front position against the same 1-D code, also through redistribution |
| **Water table.** Same equation. Today closed sides and base. | Boundaries set the answer | A transient rise under known recharge against a fine solution: heads and boundary volumes |
| **Return flow.** Coupled surface. | Wrong place or time | Start, place and volume of exfiltration, and its run on the surface, against a fine 2-D case on three meshes |
| **Deep drainage and receiving ground.** Material layers. Today none. | A boundary creates the recharge result | Doubling the distance to each side and base boundary changes no reading by more than half its mark |
| **3-D terrain.** Extruded mesh. Today a plane. | Bad cells | Elevation, slope and area against the data. A rotated analytic plane gives the same result. |
| **Antecedent moisture.** Start state. Today level water table. | Start state sets the answer | A hydrostatic start with no rain stays at rest. Two storms in one run equal two runs with the state passed on. |
| **Evapotranspiration.** Deferred. | None for one storm | Not tested. No seasonal or vegetation claims. |
| **Numerics.** Gates on each run. | A balance can close on a wrong answer | Balance, mesh and time-step rules of §7.1. A solver tolerance 10 times tighter stays within 1/4 mark. |

## 6. Tactics: each PIDS feature

| Feature: how it is modeled, and today | Main risk | Test and reference |
|---|---|---|
| **Channel storage and capture.** Meshed sand, trapezoid as in FIG. 3. Today a rectangle. | Capacity that water cannot reach | Volume into the channel against time, rejected runoff and soil intake against a fine 2-D case on three meshes |
| **Flow along the channel.** Same sand, long cells. Today none. | Cell length, fill K | Saturated constant gradient against the Darcy value. Flat mound-driven flow against a fine case. Open and blocked ends. |
| **Fast run-on across a channel.** Coupled surface. | Water passes over the fill | Steep run-on over a channel: captured and bypass volumes against a fine case |
| **Exchange through walls and base.** Meshed. Today 2-D. | The sand under fine soil holds water back | Capillary barrier with a stated face rule: time and volume of breakthrough against a fine 1-D column. Both directions. |
| **Anisotropy of fill and soil.** Tensor conductivity. Today none. | Wrong orientation | A case with a known rotated-flow solution |
| **Clay base and barriers.** Thin cells of 2.5 cm (ATS has no face barrier). Today none. | Skewed thin cells on a slope give wrong leakage | On a 10 % skewed mesh: known leakage (K times gradient), and a no-rain hydrostatic case that stays at rest |
| **Tunnels.** Meshed, sand fill, polygon section. Today none. | An equal-area square has 13 % more wall than the round bore (radius 7.6 cm) | One tunnel against a verified axisymmetric solution (new code). The channel connection and two tunnels against a separate fine 3-D case. Wall area and volume checked. |
| **Outlet.** ATS boundary conditions. Today none. | Wrong switching | Seepage face against a fine case. Outlet height. Tailwater at the outlet level. No inflow. |
| **Network junctions.** Meshed. | A wrong split conserves mass | No exact solution exists. A fine 3-D case on three meshes: branch volumes and heads, blocked and reversed branches. |
| **Soil layers and saprolite.** Material layers. Today one soil. | Unverified K contrasts | Layered steady flow against the analytic value. Perched water against a fine column. Then ranges. |
| **Roofs and pavement.** No-infiltration cells, delivery point. | Water delivered to the wrong place | Delivered volume and time at the stated cells against the input. A tunnel under sealed ground gets no direct rain. |
| **Connected against disconnected.** Same storage and footprint. | Storage mistaken for conveyance | A case with a known connection effect (outlet channel against the same storage sealed): path volumes and hydrographs against a fine case. No benefit is assumed. |
| **Clogging.** A thin wall resistance (skin). | It is an assumption | Flux against the series-resistance value. Results are labeled as a scenario. No service-life claim. |
| **Slice reduction.** Symmetry. | Neighbors are not identical | Three channels and two tunnels on a uniform slope, at the length of the short piece (§7.1), against the slice: every reading, also groundwater and tunnel interference |
| **Layout inputs.** Width, depth, side slope, grade, direction, base, tunnel radius, depth, spacing, placement, outlet, layers. | A mesh that runs but is wrong | Volumes and connections checked by a separate script. Limit cases. Bad input rejected. |

## 7. Marks, stages and limits

### 7.1 Marks (set in each registration before its first run)

The marks are ceilings. A registration can set a tighter mark before its first run. It must do so where a volume
floor is more than 1/10 of the expected value, for example at a tight clay base.

| Quantity | Mark |
|---|---|
| Volume of the whole case (outflow, storage change) | the larger of 2 % of the reference's absolute value and 0.5 L per metre of domain width |
| Channel effect (with minus without) | the larger of 2 % of the effect's absolute value and 0.5 L per metre of width |
| Volume through one feature (into a channel, through a base, into a tunnel, out of an outlet) | the larger of 5 % of that volume and 0.5 L for that feature, not per metre |
| Water balance | the domain closes within 1e-3 of the largest of rain, boundary volume and storage change, and at most 1 L. The bound is never tighter than 0.01 L. Each feature closes within 0.5 L. |
| Peak rate | 5 % |
| Heads in the ground / times | 5 mm / 0.005 d |
| Surface water depth | the larger of 5 % of the reference depth and 0.1 mm |
| A state that must stay at rest | heads and surface depth change by at most 0.1 mm |
| Time step | a second run with at least 2 times as many accepted steps over the whole event, and also in each of its parts (rain, after rain): within 1/4 of each mark |
| Mesh | three levels, each at least 2 times finer than the one before in all refined directions together. The difference between the two finest levels is at most half the difference between the two coarsest, and at most half of the mark. The first condition does not apply if both differences are under 1/10 of the mark. |
| Missing or non-finite reading | fails. A time that neither case reaches is not read. A time that only one reaches fails. |

**The mesh and time-step rules in 3-D.** The full target domain is not run at three meshes, because each level has
about 8 times the cells of the one before. The rules run on a short piece of the target geometry. The piece has the
same cross-section, slope and feature types. It is 8 m in the long direction, with cells of 2, 1 and 0.5 m along it
at the three levels. A target shorter than 8 m is run whole, with at least 4 cells along it on the coarsest level.
All three directions are refined together. The large runs then use the middle or the finest level of a study that
passed.

For the slice of §3.3 the middle level has about 22,000 cells in clay and 89,000 in loam. The finest level has
about 177,000 and 710,000. On the rough figure of §3.3 the finest levels need about 3.4 and 13.5 GB. The loam level
is then over the 12 GB limit. Package 2 measures the memory per cell of its solver. If a level does not fit, the
study is not cut down, and the matter goes to Arik. A 3-D reference case of stage 3 is also small enough that its
finest level fits 12 GB.

**Full length needs its own evidence.** A pass on the short piece alone gives no qualified status at a greater
length. Stage 4 checks the full length against the full slice pair with two more pairs:

- One has cells 2 times longer along the channel. Each reading differs by at most half of its mark.
- One has at least 2 times as many accepted steps, as in the time-step rule. Each reading differs by at most 1/4 of
  its mark.

The coarser run is a check only where the readings converge with cell length. The registration shows that the case
is in that range, or it names another check that the reviewer accepts before the run. A coarser run also needs less
memory than a finer one. Without such a pass, qualified status stops at the length of the short piece.

### 7.2 Stages

Packages 1 and 2 are stages 1 and 2. If §2.1 calls for the 2-D route, it starts at stage 3. The other routes without
a speed test need a new plan. A **run hour** is one hour of wall time of one launch, for any process count.

**Package 1: ATS speed test on the existing 2-D cases.** Two complete solver settings, fixed in the registration
before the first launch. Neither uses a global direct factorization. The registration states what each changes, and
whether it aims at the step count or the time per step. At least one aims at the step count. Each setting keeps the
nonlinear tolerance and the relative-permeability smoothing of the present run of the same case. Speed is not bought
with a looser solve.

| Runs | Case | Processes |
|---|---|---|
| 1 to 4 | Clay, one unit, with channels, each setting, cap 470 s (now 1,881 s) | 1 and 4 |
| 5 | Clay, nine units, with channels, the winning setting | 1 |
| 6 | The same. Made only if run 5 was not made or failed. | 4 |
| 7 | Clay, nine units, without channels, the same setting | the count of run 5 or 6 that passed |
| 8 and 9 | Loam, nine units, with and without channels, the same setting | the same count |

The **winning setting** has the shortest wall among runs 1 to 4 that pass their gates and readings. A process
count whose run of that setting missed 470 s, a gate or a reading is not run at nine units.

Wall marks for nine units. Nothing else runs beside a timed run.

| | 1 process per run | 4 processes per run |
|---|---|---|
| Clay | runs 5 and 7: each 16,000 s (now 63,782 and 34,130 s). The pair can run side by side. | runs 6 and 7: together 19,300 s (now 97,912 s). One after the other. |
| Loam (runs 8 and 9) | the two runs together 4,800 s (now 22,304 s) | the two runs together 4,800 s |

On the rough figure of §3.3, a loam pair on F2 needs about 12.6 GB side by side, over the 12 GB limit. It is not
planned side by side. A clay pair on F1 needs about 3.2 GB.

- **Readings:** outflow, storage change, surface water at the end, peak rate, t10, t50 and t90 of every run, also
  runs 1 to 4, within the §7.1 marks of the present ATS run of the same case. The registered run gates also apply
  (complete, rain, start water, books, finite series). For runs 1 to 4 the present run is `smoke_clay_F1_N1_s2`
  (1,881 s, gates passed). This is a regression check, not an accuracy check.
- **Pass:** run 5 or run 6, and then run 7, meet the clay mark and their readings. Runs 8 and 9 meet 4,800 s together
  and their readings. Anything else is a failure of the package.
- **Stops:** each run stops at its mark. A combined mark is one cap for both of its runs. If no run of 1 to 4 passes,
  no nine-unit run is made. If neither run 5 nor run 6 passes,
  runs 7 to 9 are not made. If run 7 fails, runs 8 and 9 are not
  made. If run 8 fails, run 9 is not made.
- **Why these marks:** 36 h with a factor of 2 in hand is 18 h. A side-by-side clay pair needs 3.3 times today's speed.
  The mark of 16,000 s leaves room for the slowdown from the second run. A clay pair one after the other needs 5 times.
  The loam F2 pair needs 4.6 times.
- **What it does not show:** the marks assume a slice 30 m long and a cost per cell that holds from 25,000 to
  333,000 cells. §3.3 shows that it rose. The loam mark is measured on F1 and scaled to F2 by cell count, so it is a
  low estimate of the F2 time. Package 2 tests the growth with size.
- **Limits:** 5 working days, 48 core-hours, 12 launches. The 3 launches beyond the 9 runs are only for a rerun after
  a crash that the setting did not cause, with Arik's approval. There are no exploratory launches. At their caps the
  9 runs take at most about 33 core-hours.
- If decision 9 or 10 gives a different target, the marks are computed again before registration.

**Package 2: one 3-D proof case.** A channel, a clay base, tunnels at the spacing of decision 4, a layer contrast, and
an outlet if Arik chooses open ends. The registration names the limiting soil. The pair (with and without channels)
runs at two sizes:

- The smaller size is the short piece of §7.1, with one tunnel.
- The larger size has the target cross-section, at least half of the target cell count, the tunnels that its length
  gives, and the mesh level that passed on the short piece. The target cell count includes every tunnel of the target.

All of these pass:

- The balances of §7.1 close. (The finished nine-unit ATS runs closed within 0.14 L of 2,700 L.)
- In the larger run with channels, at least 5 L enters the channel, enters a tunnel and crosses the layer contrast.
  With an outlet, at least 5 L leaves through it. The volume through the clay base is at least half of its expected
  leakage. The registration states that value before the run.
- The liner test of §6 has passed on this mesh.
- On the short piece, the mesh and time-step rules of §7.1.
- Cost: each run of the pair is projected to the target cell count as a power of the cell count. The power comes from
  its two measured sizes and is not taken below 1. The target count is at most 2 times the larger measured count. Twice
  the projected wall of the pair is within 36 h. The wall of the pair is the longer run if the two run side by side,
  and the sum if not.
- Memory: the peak of all processes, with the container, measured and projected, is under 12 GB. No swapping. Runs
  side by side are summed.
- **Limits:** 10 working days, 144 run hours, 20 launches.

At the package 1 marks, these runs add up to about 80 run hours in clay or 62 in loam. With both clay runs of a
pair at 16,000 s per nine units, clay is about 105. The estimates assume: no growth in step count on finer meshes,
time in proportion to cells, the clay run without channels at 0.535 of the run with them, large runs on the middle
level, and a larger size of 16 m. Repairs and reference work are not counted. These are low estimates. If the
projection from package 1 is over the limit, package 2 does not start without Arik's decision.

**The cost pass can lapse.** A material change voids the cost pass of package 2. Material means: more cells, another
solver or solver setting, or a feature that package 2 did not have. Cost and memory are then measured again before
stage 4 opens. Stage 4 applies the limits once more to its final configuration. A later material change needs a new
measurement before the tool gives a qualified result with it.

Package 2 shows cost and numerical quality. It does not show accuracy. Stage 3 does.

| Stage | Work | Pass | Limit, in total with repair rounds |
|---|---|---|---|
| 3 | Features one by one (§5, §6) | Their tests | Each: two repair rounds, 10 days, 144 run hours. All: 40 days, 600 run hours. |
| 4 | In each soil: the mesh and time-step studies on the short piece, the full slice pair once, the two full-length checks of §7.1, and three channels at the length of the short piece | §7.1 marks. References as in §3.5. Three channels are compared with the slice of the same length. On the final configuration, the full pair takes at most 36 h of wall time and its memory peak is under 12 GB. | Two repair rounds, 30 days, 600 run hours |
| 5 | Layout inputs in the design tool | The input tests of §6 | Two repair rounds, 10 days, 144 run hours |
| 6 | A real site | Run time within budget and the stated accuracy. Needs a site from Arik. | The same as stage 5, for each site |

At the package 1 marks, stage 4 adds up to about 290 run hours. About 190 are the studies, the full pair and the
three channels. About 100 are the two full-length checks. The assumptions of package 2 apply. With both clay runs of
a pair at 16,000 s per nine units, the total is about 345. On the 2-D route, stage 4 runs the full strip with the
mesh and time-step rules in place of the short piece, and needs no other full-length check.

**Failure rules.** A stage that reaches a limit without a pass has failed. "Incomplete" is the same as failed. A
stage opens only on a recorded pass of the stage before. All features that are active on a route pass stage 3 before
stage 4 opens. After a failure, more work needs a new decision by Arik. A feature that Arik's answers make mandatory,
and that fails after its repair rounds, stops the route. There is no renamed supplement and no automatic fallback.

**Design-tool status.** The tool refuses a case that has a feature without a stage 3 pass, or a route without a
stage 4 pass. It gives no result for a run that fails a run gate or the water balance of §7.1. The present tool
already shows no totals if one of its gates fails. For a case that it accepts, the report says "not qualified" if an
input is outside the tested ranges, or if the mesh or time-step rules fail. It takes layout inputs from the user only
after a stage 5 pass.

**Open for the registrations:**

- Geometry of the slice reduction, and position marks for fronts and exfiltration.
- A cap on the wall-area error of the tunnel polygon.
- A restart test near the solver tolerance, and the time mark for fast events.
- Package 2: the memory projection, with the container and the peaks of runs side by side. The named readings.
- Package 2: a pair side by side is timed while both runs go. Both sizes use one configuration.
- Package 2: at least two tunnels and a size ratio of 2 at the larger size. Which tunnels and paths must be active.
- Step refinement around the events that control the readings.
- An independent positive value for the expected leakage through the liner.
- Inflow from upslope on the short piece.
- Package 2 on clay: the memory of the loam level of about 710,000 cells, projected from the measured bytes per cell.
- A new cost measurement after a lapsed pass: the budget that it counts against, and whether the 18 h mark or the
  36 h limit governs.
- Stage 4: a failed full-length check at the target length fails the stage, unless Arik changes the target.

## 8. Not included (Arik to confirm)

- From the June architecture: French drains, catch drains, standard pipes, one-way devices, pumps, gutters.
- Open-bore tunnels and gravel fill, unless decision 3 or 6 selects them.
- Channel dimensions that vary along a network.
- Processes: evapotranspiration (deferred), erosion, frost, water quality, sediment filtering, clogging over time,
  air entrapment, macropores, hysteresis, non-Darcy flow in coarse fill, rill bypass on steep ground, and small
  surface storage.
- **Direction of the error (my judgment, not computed):** leaving out clogging, erosion, sediment filtering, rill
  bypass, air entrapment, non-Darcy flow and macropores likely makes the predicted runoff reduction too large. For
  evapotranspiration, frost, hysteresis and small surface storage the direction is not known. The design tool's report
  must list the exclusions with this statement.
- Validation: the repository holds no measured PIDS data. All results are model predictions. A tank test or a field
  plot is the only true validation.

## 9. Disagreements left open

- **Engine.** Antigravity expects ATS to fail package 1 and wants the alternatives scoped now. It proposes our
  cross-sections with a 1-D channel and a tunnel element as the main route. Codex accepts "open" for them. The
  reviewer: a first test for each (§4.4), and no work before Arik chooses.
- **Mesh type.** The two Antigravity reports disagree on whether ATS needs a column mesh for coupled runs. Neither
  claim is checked. Package 2 tests this.
- **Direction of the error.** Gemini disputes three items of §8. It says that the direction for macropores is not
  known, that small surface storage likely makes the reduction too large, and that non-Darcy flow can act either way.
  Neither side has a source.
- **Limits.** The limits are proposals from the reviews and from me. No run file establishes them.

**Choices for Arik.** The plan takes the first position in each. Codex agrees with the plan on all three.

- **Failed mesh or step rule.** The plan labels the result "not qualified". Gemini says that the design tool must
  refuse it. Codex says that a ban on clearly labeled output is not necessary. The reviewer accepts the label.
- **Loam on mesh F2.** The plan runs it first in stage 4, unless package 2 names loam. Gemini says that a loam F2
  pair must run before stage 3 if package 2 names clay. Codex says that a second proof soil is not necessary.
- **Package 1 settings.** The plan relies on the readings against the present runs. Gemini asks for limits on the
  largest step and the inner solver tolerance, or one check with 2 times the steps on the winning setting. Codex
  says that the regression check is meaningful for a preliminary screen.

## 10. What stays

The 2-D strip, its tests, the report wrapper and the rules for runs. The strip remains the only qualified tool,
inside its stated range.
