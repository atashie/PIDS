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

**Written by the executing session (2026-12-17); accepted by the reviewer with the amendments of §8a, which take precedence.**

Code, committed with this section before the first read run (`parflow/cases/`): `unitcell.py` (the deck and the driver), `unitcell_read.py` (every meter), `test_unitcell_read.py` (8 tests of the reader's arithmetic). Each run's `manifest.json` records the git head and whether the unit-cell code differs from it.

### 9.1 Grid, slope, outlet, terrain-following setting, initial head

- **Grid.**
  - x runs down the slope: 144 cells of 0.0625 m (9 m).
  - y is one cell of 1 m, so every volume is per metre along the channel.
  - z: 48 cells of 0.0625 m (3 m).
  - Half cell size: 288 × 96, y unchanged.
- **Terrain-following grid off** (the W5-i convention, `2026-10-05-W5-i-dense-vs-sparse-prereg.md` §2.1).
  - The soil layers are flat. The one plane of §2 exists in the overland routing.
  - `TopoSlopesX` = −0.02 on the whole domain (flow toward +x). `TopoSlopesY` = 0.
  - Manning 0.05 s m^-1/3 (5.787e-7 d m^-1/3, the decks' value).
- **Faces.** `x_lower`, `x_upper`, `y_lower`, `y_upper` and `z_lower` are `FluxConst` 0 (closed). `z_upper` is
  `OverlandFlow`, value −0.5 m/d in rain phases and 0 otherwise.
- **The outlet** at x = 9 m is ParFlow's kinematic edge (`overlandflow_eval.c` 138–154): the last cell's q leaves the
  domain. The upslope edge has no inflow.
- **Fill.** Nine boxes, x ∈ [k + 0.375, k + 0.625] m and z ∈ [2.6875, 3.0] m: 4 × 5 cells, 8 × 10 at half size. Soils,
  fill and Ss 1e-6 are as §2.
- **Initial head.** `HydroStaticPatch` on `z_lower` with value 0.35, so ψ = 0.35 − z, with z measured from the flat base.
  - This is a level water table, and it is at rest in the closed box. Smoke 4: the storage change over 0.1 d with no rain
    is 0.0 L/m in every unit, in both soils.
- **Why the terrain-following grid is off.**
  - With layers that follow the plane, a level water table lies 0.02 m deeper under each next unit, so the units would
    not start alike. A water table parallel to the base would not be at rest.
  - With the grid off, the subsurface is the same from unit to unit. Any difference between units then comes from the
    surface water they pass along. So Q1 tests repetition under passed-on surface water, not under a subsurface slope
    (§8a item 2).
  - The cost: there is no gravity component along the layers. That component would be about K × 0.02, i.e. 0.003 to
    0.005 m/d per m² of saturated section.
- **Phases.** Each phase of a storm is one ParFlow run, started from the previous phase's final pressure as a `PFBFile`
  IC (the reference decks' idiom). The reading times are the phase ends, and those are step ends.

### 9.2 Time steps and the ladder

- **Growth stepping:**
  - `InitialStep` = dt_max / substeps;
  - `GrowthFactor` 1.3;
  - `MaxStep` = dt_max;
  - `MinStep` = `InitialStep` × 1e-3;
  - `MaxConvergenceFailures` 3 (ParFlow halves the step after a failed solve).
- **The largest step:** dt_max = 0.0025 d in every phase of the registered runs. In the two half-step runs it is
  0.00125 d, and the first step is halved with it. As in the decks, the substeps set only the first step of each phase.
- **The ladder:** rung 0 is 5 substeps with PFMG; rung 1 is 20 substeps with PFMG; rung 2 is 20 substeps with SMG.
  - A phase that does not complete is a stall: ParFlow stopped before `StopTime`, or its last solve failed
    (`pf_logs.phase_complete`).
  - After a stall the run restarts from t = 0 at the next rung, in a fresh subdirectory.
- **The cap:** 1 h covers all rungs of one run together (§8a item 4). At 1 h the driver kills ParFlow's process group
  and records the run as capped.
- **Solver block:** verbatim from the decks (`feature_trench_tiltedv.py` 546–568), with the terrain-following grid off
  and ResidualTol 1e-8 (§8a item 1). A run that stalls through the ladder at 1e-8 is rerun once at 1e-6 (`--tol 1e-6`,
  its own tag) and reported beside it.

### 9.3 Output and time summation

- `TimingInfo.DumpInterval` = −1: ParFlow writes pressure, saturation, `velx`, `vely`, `velz` and `overlandsum` after
  every accepted step (`solver_richards.c` 3165–3171). A dump's time is taken from the step table's dump column.
- ParFlow's Richards step is backward Euler: every flux in a step's residual is evaluated at the step's end state. The
  volume through a face over step n is therefore exactly (flux in dump n) × dt_n. Nothing is interpolated between dumps.
- Size, from smoke 6 and 7: about 0.4 MB per step on the registered mesh and 1.5 MB on the half-size mesh. That is about
  160 to 200 MB per registered run and 600 MB per half-size run, about 4 GB for all 18 runs; 151 GB are free.

### 9.4 The meters (`unitcell_read.py`), all in m³ per metre, reported in L/m

- **Storage per cell:** (φS + Ss S p)V, ParFlow's storage terms. **Pond per top cell:** max(p_top, 0) dx dy.
- **Subsurface face fluxes:** ParFlow's printed `velx` (NX + 1 faces) and `velz` (NZ + 1 faces), times the face area.
  - These are the residual's own face fluxes divided by the face area (`nl_function_eval.c` 844–848).
  - The top-face `velz` holds the rain value, not the exchange, and is not used.
- **Surface face fluxes:** rebuilt from the dumped top pressure with ParFlow's kinematic formula,
  q = √0.02 / n · max(p_top, 0)^(5/3) per metre, upwinded as ParFlow does: each face carries its upslope cell's q.
  - **Check:** the outlet face equals ParFlow's own `overlandsum` (smoke 2: ratio 1.000000 over the run).
- **Exchange through the soil surface of each top cell** (+ into the soil): rain on the cell + surface in − surface out
  − change of pond.
  - **Check:** the same volume from the subsurface side is the top cell's storage change plus its outflow through its x
    faces and bottom face. The two agree to the solver tolerance: largest difference 3e-7 m³ per cell per step at
    ResidualTol 1e-6, 6e-11 at 1e-10.
- **C (unit k):** the exchange summed over the channel's 4 top cells. Its parts are listed apart:
  - direct rain = 0.5 m/d × 0.25 m × 1 m over the rain phases;
  - routed in = the surface flux through the channel's upslope edge;
  - passed on = the surface flux through its downslope edge;
  - the change of pond over the channel.
  - C = direct rain + routed in − passed on − Δpond, exactly.
- **I (unit k):** the exchange summed over the unit's 12 soil top cells (6 + 6). Per metre of soil surface: I / 0.75 m.
  STRIP-0 uses the same 12 cells, so Q4 compares the same positions. STRIP-0's channel positions are reported apart.
- **X (unit k):** the face fluxes between fill and soil, outward = fill → soil.
  - The walls are the x faces at the fill's first and last columns, over the 5 fill layers. The base is the z faces under
    the fill's lowest layer, over its 4 columns.
  - Gross outward and gross inward are summed face by face and step by step, so opposite flows do not cancel.
  - Walls and base are listed apart. Net = out − in.
- **M (the planes x = 0 … 9 m, the unit sides):** subsurface = the sum over the 48 layers of the x-face flux on the plane;
  surface = the surface flux on the same face. Plane 0 is closed. Plane 9 is the outlet (subsurface 0, surface Q).
- **Q:** the surface flux through x = 9 m.
- **S_f:** Σ θV over the fill's 20 cells, with θ = φS. The Ss part is reported apart.
- **ψ_b:** the mean of the two central fill columns' lowest-layer pressures, plus half a layer: the hydrostatic
  extrapolation to the base face at z = 2.6875 m.
- **Balances:**
  - Each unit as a region: rain on its 1 m + net M in (surface and subsurface, both planes) − the change of its storage
    (all its cells and layers, plus its pond).
  - The run: rain − Q − the change of total storage and pond.
  - Both are sums of ParFlow's own per-cell residuals, so they measure the solver's closure, not the meters'.
- **Free pore space at t = 0** (for the storage-limited rule): Σ(1 − S)φV / 9 m².
  - Values: 186.9 mm in clay STRIP-0, 208.3 mm in clay STRIP, 500.9 mm in loam STRIP. These match §2's figures.
  - "Water taken in by the end" = the change of subsurface storage over the strip.

### 9.5 Laws, branches and heads

- **Equilibrium-profile law:** S_eq(ψ_b) = w × 1 m × ∫_0^D θ_fill(ψ_b − z′) dz′.
  - w 0.25 and D 0.3125; θ_fill is the fill's van Genuchten curve (θs 0.43, θr 0.045, α 14.5, n 2.68).
  - The integral uses Simpson's rule on 4001 points.
  - It is the fill's water at hydrostatic equilibrium with ψ_b at the base. At t = 0 it equals S_f, because the IC is
    hydrostatic.
- **Linear law:** S_lin = S_f(0) + 0.385 × w × 1 m × min(max(ψ_b, 0), D).
- **Branches:** a step is on the filling branch when S_f rises over it, and on the draining branch when S_f falls.
- **Q2a:**
  - On each branch, S_f is taken as a function of ψ_b by linear interpolation between the branch's steps in time order,
    one storm period at a time.
  - The gap is the largest |S_f,filling − S_f,draining| on a 0.005 m grid of ψ_b over the range that both branches cover.
- **Q2b:** each law against S_f at every step of each branch; the largest error. It is not read when ψ_b spans less than
  0.1 m.
- **Q3a:** on the filling branch of storm 1 and of storm 2, the outward rate (gross outward X of the step / dt) is
  interpolated linearly in ψ_b at 0.1, 0.2 and 0.3 m. A level that a storm's filling branch does not reach is not compared.
- **Q3b:**
  - Total head H = ψ + z. The datum is the flat base (z = 0); z is the cell-centre height (the terrain-following grid is
    off).
  - The fill's head at the base = ψ_b + 2.6875 m.
  - Unit k's mid-spacing planes are x = k and x = k + 1 m. The head on each plane is the mean H of the two cell columns
    beside it, over the 5 layers of the channel's depth. The unit's mid-spacing head is the mean of its two planes.
  - Steps are selected by §4's floors: head difference > 0.05 m, and rate > 1 % of the run's peak outward rate.

### 9.6 Tolerance against the balance gate (closed; §8a item 1)

The smoke runs showed that the registered ResidualTol of 1e-6 misses the 0.1 % balance gate in loam: 0.19 % of rain after
0.15 d, with one sign and growing with the step count. The run balance is the sum of ParFlow's own per-cell residuals,
because the meters close to 3e-7 m³ per cell per step. At 1e-8 the miss was 0.0005 % on the same steps and in the same
wall time. The reviewer set 1e-8 for all runs (§8a item 1). The gate is unchanged.

### 9.7 Smoke runs (all in `~/parflow-runs/unitcell/smoke/`; none is read for any mark)

| Run | What | Looked at |
|---|---|---|
| smoke1 | STRIP clay, 0.01 d rain, 0.01 d dry, dt_max 0.005 | the deck runs; file kinds and shapes; the step table |
| smoke2 | STRIP clay and loam, 0.1 d rain, 0.05 d dry | the meter closure; the balances (the 9.6 finding); the outlet against `overlandsum` |
| smoke3 | STRIP loam as smoke2, ResidualTol 1e-8 and 1e-10 | the balances (the 9.6 finding); steps and wall time |
| smoke4 | STRIP clay and loam, no rain, 0.1 d | the storage change per unit (0.0 L/m) |
| smoke5 | STRIP-0 clay as smoke2 | it runs; I is metered at the same positions |
| smoke6 | STRIP clay at half cell size as smoke2 | cost: 13 s for 0.15 d |
| smoke7 | STRIP loam, two-storm order with 0.1, 0.05, 0.1, 0.05 d, dt_max 0.0025 | four phases chained; balance 0.13 % |

**Disclosure of values that were seen:** the reader's printed summary of each smoke run shows the meters per unit.
- In smoke 2, units 2 to 9 had equal C, I and X, and unit 1 differed.
- At 0.1 d into smoke 6 (half size), C was about 16 % higher and I about 13 % lower than in smoke 2 (registered mesh).
- These are partial-time smoke values on shortened storms. They are not readings. I report them because they bear on
  the mesh gate.

All smoke runs used ResidualTol 1e-6 unless stated, and dt_max 0.005 d except smoke 7.

### 9.8 Order of the runs and the mesh rule (§8a item 3)

All runs at ResidualTol 1e-8, one at a time, on mains power, under the 1 h cap, to `~/parflow-runs/unitcell/`.

1. **The verification runs (6):** STRIP long storm, clay and loam, at half cell size (288 × 96); the same at half the
   largest step (0.00125 d); and STRIP with no rain for 0.9 d, clay and loam.
2. **The quarter-size runs (2):** STRIP long storm, clay and loam, at 576 × 192.
3. **The registered-mesh STRIP long storm, clay and loam (2 of the 12).** The mesh gate needs them. Only the gate's
   quantities are computed from them at this stage: C, I and gross X of units 3 to 7, at each reading time.
4. **The mesh rule, read from these 10 runs alone:**
   - If the gate fails between the registered and the half mesh, and holds between the half and the quarter mesh, the
     12 read runs are repeated at half cell size and those are read against §4; the registered-mesh runs are reported
     beside them.
   - If the gate fails at both levels, §4's gate row applies as written (indications only), and no further mesh is run.
   - If a quarter-size run reaches the cap, the rule cannot hold, and the gate row applies as written.
5. **The other 10 registered-mesh read runs**, then, when the rule calls for them, the 12 at half cell size.
6. **The record (sent to the reviewer as a draft first)** gives the wall time, the step count and the rung of every run.
   For the mesh levels it gives C, I and gross X of units 3 to 7 at each reading time on each mesh.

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
