# Registration: the repeat-unit test at patent spacing (2026-12-17)

**Authority:** Arik, 2026-12-17, on the final comparison record (`validation/sanity/architecture_comparison__2026-12-17.md` §5 and §7):
"1 Yes" (register this test as the next step). **Written by:** the reviewer (pids-5d). **Built and run by:** the
executing session (pids-03). **Gate:** the reviewer accepts the build addendum (§9) before any run that is read, and the record after.
**Source of the idea:** `docs/strategy/2026-12-14-arm-D-upscaled-dense-network.md` §5, test 2.
**Revised before any build** on an independent Codex read (§10), which refused the first draft.

This is a bounded investigation. It does not choose an architecture and it builds no closure.

## 1. Question

At patent spacing, do the units of a contour-channel field behave alike, and can one unit be described by laws that a
host cell of 1 m could carry? In four parts:

- **Q1 (repetition).** In a sloping strip of channels, do the interior units take in, infiltrate and exchange the same
  volumes, apart from the surface water they pass along?
- **Q2 (storage).** Is the water held in the fill a single function of the pressure at the fill's base, and which function?
- **Q3 (exchange).** Does the fill-to-soil exchange depend on more than the fill's state, and does it follow a constant transfer coefficient?
- **Q4 (soil between channels).** Does the soil between channels infiltrate as the same strip does with no channels?

Rung advanced: none on the validation ladder. Stated reason: it is the only test of the arm D terms 2, 3 and 5 at
patent spacing, and it gives the first resolved runs at that spacing (arm D study §4, last bullet).

**No single closed unit is run.** Equal spacing gives a field that repeats by translation, not by reflection (arm D
study §2). A unit with closed sides is an end unit: it has no run-on from upslope and no flow across its sides. The
first draft's two single units are withdrawn for that reason; the unit is read inside the strip.

## 2. Constructions (ParFlow 3.15.0, resolved, 2-D down the slope, one cell along the channels)

Geometry from the W5-i design (`docs/plans/2026-10-05-W5-i-dense-vs-sparse-prereg.md` lines 62 to 68): channel 0.25 m wide,
0.3125 m deep, spacing 1.0 m, one uniform slope of 0.02. Cells 0.0625 m in x and z; depth 3 m (48 layers).

| Name | What | Cells |
|---|---|---|
| **STRIP** | Nine units down the slope, 9 m. Each unit: soil 0.375 m, channel 0.25 m, soil 0.375 m. Upslope edge closed; downslope edge a surface outlet; subsurface sides and base closed | 144 x 48 |
| **STRIP-0** | The same with no channels | 144 x 48 |

Units are numbered 1 (top) to 9. Units 3 to 7 are the interior; units 1, 2, 8 and 9 are reported and not read.
The surface is one plane, so the overland routing needs no pond-depth gradient; the deck's `OverlandFlow` is kept.

Soils and fill, verbatim from `parflow/cases/feature_trench_tiltedv.py` lines 192 to 197: clay (0.098, 0.459, 1.50, 1.25,
0.148 m/d), loam (0.078, 0.43, 3.6, 1.56, 0.25 m/d), fill of sand shape (0.045, 0.43, 14.5, 2.68) at 864 m/d.
Initial state: hydrostatic above a water table 0.35 m above the base. Solver: the reference decks' settings (analytic
Jacobian, tolerance 1e-6) and their ladder (5 substeps, then 20, then SMG).

Storms, all at 0.5 m/d: **long** 0.6 d and 0.3 d recession (300 mm); **short** 0.05 d and 0.3 d recession (25 mm,
below the fill's nominal store of 30.08 mm per unit, W5-i line 70); **two-storm** 0.30 d, 0.20 d gap, 0.30 d, 0.30 d
recession (the registered pad sequence, same deck, line 220).

**The closed box is finite.** The pore space free at the start is 187 mm in clay and 490 mm in loam without channels
(the retention curves summed on this mesh; about 208 and 501 mm with the fill, Codex's figures). A case in which the
water taken in by the end exceeds 80 % of that is marked **storage-limited** and is not read for Q3 or Q4.

Read runs: 2 constructions x 2 soils x 3 storms = 12. Verification runs, STRIP only (§4, gate rows): the long storm in
each soil at half the cell size in x and z (288 x 96) and at half the largest time step, and one run per soil with no
rain for 0.9 d: 6. Each run is capped at 1 h of wall time.

## 3. Observables

Per unit, in litres per metre along the channel (a unit's rain in the long storm is 300 L/m), as series and at the
**reading times**: the end of each rain period and the end of the event.

- **C** water entering the channel's top, with direct rain and routed water listed apart.
- **I** infiltration through the soil surface between channels.
- **X** flow between fill and soil: outward and inward listed apart (gross), walls and base listed apart, and the net.
- **S_f** water in the fill's pores, without water ponded above it. **psi_b** pressure head at the centre of the fill's base.
- **M** flow across each unit's side planes, surface and subsurface listed apart.
- **Q** surface outflow at the lower edge of the strip.
- The water balance of each run, and of each unit as a region (rain, M, change in storage).

**Floor:** a difference smaller than 3 L/m (1 % of a unit's long-storm rain) counts as agreement whatever its percentage.

## 4. Marks and decision rules (fixed now; not changed after a run)

| Part | Reading | Mark | What each outcome means |
|---|---|---|---|
| Gate | Water balance of each run; of each unit as a region | within 0.1 % of rain; within 1 % of the unit's rain | A run outside is not read |
| Gate | No-rain run: change in any unit's storage over 0.9 d | under 3 L/m | Otherwise the initial state is not at rest and the build is corrected first |
| Gate | Half cell size and half step, long storm: C, I, gross X of units 3 to 7 at the end | each within 5 % (or the floor) of the registered mesh | Otherwise the runs are reported as mesh-dependent and Q1 to Q4 are read as indications only |
| Q1 | C, I, gross outward X and net X of units 3 to 7 at every reading time | each within 5 % (or the floor) of their mean | Inside for a case: the units repeat, and that case's laws are read from their mean. Outside: the trend with position is reported with M beside it; no single law per unit is claimed for that case |
| Q2a | S_f against psi_b: the largest gap between the filling and the draining branch at equal psi_b | 5 % of the full store (30.08 L/m) | Inside: one function. Outside: the storage law needs a second state |
| Q2b | The equilibrium-profile law (the fill's retention curve integrated above psi_b) and the linear law (drainable porosity 0.385 times the water depth) against S_f, on each branch | largest error 10 % of the full store | Reported per law and branch. Arm A's rule is the linear one. Not read for a run in which psi_b ranges over less than 0.1 m |
| Q3a | Outward exchange rate at equal psi_b in storm 1 and in storm 2 of the two-storm run, compared at psi_b = 0.1, 0.2 and 0.3 m on the filling branch | differ by more than 10 % at two of the three | If so, a law in the fill's state alone is ruled out for that soil. This says nothing about laws that carry a soil state |
| Q3b | The ratio of outward exchange rate to (fill total head at the base minus the mean total head on the mid-spacing planes over the channel's depth), over the long storm, at times when that difference exceeds 0.05 m and the rate exceeds 1 % of its peak | 90th over 10th percentile above 2 | If so, a constant transfer coefficient on that driving head is ruled out for that soil |
| Q4 | I per metre of soil surface, units 3 to 7 of STRIP against the same positions of STRIP-0, at every reading time | within 5 % (or the floor) | Outside: the channels change the infiltration beside them. The two strips carry different surface water, so an "inside" is the stronger reading |
| Cost | Wall time, time steps and ladder rung of every run | none | Reported. A stall or a run that reaches the cap is a result (the arm D study's limit on resolved runs), not a tooling failure |

## 5. What this test cannot show

It covers dense repeating fields only; a lone drywell or trench is outside it. It is 2-D: nothing along the channel
(outlets, blocks, the daylight return, conveyance). The base is closed and one antecedent state is run. The subsurface is level (§8a item 2). Four cells
across the fill and five down it are checked by one halving only, so these runs are not references in the sense of
the banked ones. It builds and tests no closure; a "not ruled out" is not a validation. Any law it supports must still
be carried inside one implicit system with the host, which the monolithic prototype did not achieve on C1.

## 6. Stop rules

1. If more than 4 of the 12 read runs stall or reach the cap, stop, record what completed, and report. No new solver levers.
2. No run is extended past its cap and no construction is added without the reviewer; anything over 1 h goes to Arik.
3. Marks, observables and constructions are not changed after a read run. A tooling failure is fixed, logged in one line and rerun.

## 7. Cost budget

Build and smoke: one day. Runs: not known in advance; no resolved run at this spacing exists, and the cap bounds the
18 runs at 18 h. Record: half a day. Arik's run-time budget for the design tool (36 h per storm and site, 2026-12-17)
is not a mark here; the wall times are reported so that a later estimate at field scale has a measured point.

## 8. Conduct

No tracked file is edited or committed while a run is going. Launches on mains power only. Runs go to `~/parflow-runs/unitcell/`.
The driver and the reader are committed with the record, and the reader is rerun before the commit.

## 8a. Amendments by the reviewer on the build draft (2026-12-17, before any read run)

The executing session's smoke runs (disclosed in §9) showed three things. The reviewer fixed the following before any read run.

1. **Tolerance 1e-8, not 1e-6.** At 1e-6 the run balance missed the 0.1 % gate in loam (0.19 % after 0.15 d, one sign,
   growing with the step count); at 1e-8 it was 0.0005 % with the same steps and wall time. All runs use 1e-8. A run that
   stalls through the ladder at 1e-8 is a stall for §6; it is rerun once at 1e-6, reported beside it, and read only if
   it passes the balance gate. The gate is not changed.
2. **The subsurface is level; the slope of 0.02 is in the surface routing only** (terrain-following grid off, the W5-i
   convention). Reason: in a closed box only a level water table is at rest, and under sloping layers it would lie 2 cm
   deeper under each next unit, so the units would not start alike. Cost, added to §5: the slope-driven subsurface flow
   between units is absent. Its size is at most K x 0.02 per unit of saturated section (0.003 m/d in clay, 0.005 m/d in
   loam), so Q1 tests repetition under passed-on surface water, not under a subsurface slope.
3. **A third mesh level, and a rule fixed in advance.** A shortened smoke run at half cell size gave C about 16 % higher
   and I about 13 % lower at 0.1 d than the registered mesh, so the mesh gate may fail. Added: the long storm on STRIP in
   each soil at a quarter of the cell size (576 x 192), 2 runs, capped at 1 h each. If the gate fails between the
   registered and the half mesh, and holds between the half and the quarter mesh, the 12 read runs are repeated at half
   cell size and those are read against §4; the registered-mesh runs are reported beside them. If it fails at both
   levels, §4's gate row applies as written (indications only) and no further mesh is run.
4. **The cap** of 1 h covers all ladder rungs of one run together.

## 9. Build addendum (the executing session writes it here; the reviewer accepts it before any read run)

To be fixed in it:
- the slope and outlet keys, the terrain-following setting and the initial-head convention, and that the slopes describe the one plane of §2;
- how C, I, X and M are metered (face fluxes from the pressure fields, or budgets by region), how fluxes are summed in
  time between dumps, and the meter's closure against the regional balances of §3;
- how direct rain and routed water are told apart in C;
- the formula of the equilibrium-profile law and the datum of the total heads in Q3b;
- how the largest time step is set and halved (the decks' "substeps" set only the first step: deck line 577);
- the smoke runs and what was looked at in them.

## 10. Independent read (Codex, 2026-12-17, read-only, on the first draft)

Codex would not accept the draft. Each point was checked by the reviewer before the page was changed.

| Codex finding | Action |
|---|---|
| A 30 mm short storm equals the fill's store (30.08 mm) and loses the non-filling case | Short storm set to 25 mm, as the study said |
| A single unit with closed sides is an end unit, not an interior one; its difference from the strip is not "the missing neighbour term" | Both single units withdrawn; the unit is read inside a nine-unit strip (§1, §2) |
| A V-shaped unit reverses half the slope, adds drainage along the channel, and needs backwater that the kinematic routing does not have | Withdrawn with it; the strip is one plane |
| The closed box holds about 208 mm (clay) and 501 mm (loam); the clay long storm may be set by the box | Figures checked (187 and 490 mm without channels); storage-limited rule added to §2; limit stated in §5. Depth and base sensitivities not added (kept small) |
| A 1 m featureless column does not match an interior unit's run-on | Replaced by STRIP-0, a featureless strip; the remaining confound stated in Q4 |
| Q2 on one gap's drained volume does not test a single-valued law; the fill may have no water level | Q2 redefined on psi_b, by branch, with a least range (Q2a, Q2b) |
| Q3 can reject falsely: an h_f-only reading, a whole-unit mean head, a denominator through zero | Q3a scoped to laws in the fill's state alone; Q3b's head, floors and percentile rule defined |
| "At the end" undefined; net X can cancel; percentages fail near zero; a longer strip need not repeat in runoff | Reading times, gross and net X, and a 3 L/m floor defined; Q is not part of the repetition mark |
| Missing: regional budgets, surface and subsurface M apart, direct and routed capture apart, time summation, mesh and step convergence, a no-rain check, the step convention | Added to §3, §4 (three gate rows) and §9 |
| The 70 s figure is C3's, not a scale for these runs | §7 reworded: cost not known in advance |
