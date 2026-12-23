# Registration: two supplements to the sloped test (2026-12-23)

- Written by the reviewer (pids-5d). They follow the sloped test (registration 68de303 with amendment 1, 902b349; record
  `validation/sanity/unitchain_slope__2026-12-23.md`, 30f3421).
- **Approval.** Arik, 2026-12-23, to the builder (pids-03), as the builder relayed it: "agreed" to the two checks below,
  as the builder laid them out to him. The reviewer had recommended the same two checks to Arik (option 1 of three). The
  reviewer did not hear this answer directly and has asked Arik to confirm it; no run of part A starts before he does.
- **Neither supplement changes any outcome of 30f3421.** That record's outcomes stand as written, whatever is found here.
- The rules below are fixed before any code. The builder builds nothing before this page is committed, and runs nothing
  before the reviewer accepts the code.

## 1. Questions

- **A.** Amendment 1 rests on a reading that was not tested: that the balance errors of J1's mirror and relaxation runs,
  and the relaxation range that stops falling, are what Newton's stopping rule allows. Do they fall when the stop is made
  stricter?
- **B.** In the clay strips at 10 % (long storm, SS5) and at 2 % (two-storm, SS6), the net subsurface flow through part of
  the planes is upslope. What do the saved states show of the water table and of the potential along the strip?

## 2. Part A: the stopping tolerance

### 2.1 Runs

- The stop is `Settings.tol` (default 1e-8), a run setting that `solver.py` reads at every convergence exit (Newton, the
  fallback, and Newton resumed from it). The implementation stays frozen at fa1e52a: `model.py`, `solver.py`, `case.py`,
  `meters.py`, `readrule.py`, `curves.py`, `unitrun.py`, `strip9.py` and `chain9.py` do not change.
- Code changes allowed, all tooling: on `verify_slope/slope_verify.py`, an option that passes `tol` to the `Settings` of
  the mirror and relaxation runs, and added output only (per accepted step: time, step, Newton iterations, whether the
  fallback was used; every failed attempt, not the first 20; the smallest step after a failed attempt); a launcher entry;
  and a reader. The added output must not change a state: A0 guards that.
- The six runs of J1 (f) and (g), as §9 of 68de303 fixes them: the same meshes, starts, durations, samples and
  **step-control settings** (the mirror's `dt_start = dt_max = 0.0025 d`; the relaxation's defaults). The accepted time
  grid is not forced: the solver may shorten a step after many iterations or a failed attempt, so a stricter stop can
  change the grid. Any change of grid against 1e-8 is reported.
- Three levels of `tol`: **1e-8** (through the new option), **1e-9** and **1e-10**. Eighteen runs, into new folders.
- Order: all at 1e-8, then at 1e-9, then at 1e-10. Each launch alone (a mirror pair is one launch, as in J1), on mains
  power, from a clean tree, capped at 1,800 s per launch. The package's budget is 3,600 s. At 1e-8 the six took 32 s
  together. A run not launched because the budget ran out is not complete.

### 2.2 Gates

| Gate | Rule |
|---|---|
| A0 reproduction | each of the six runs at 1e-8 through the new option equals J1's archived run in everything the archive holds: `start.npz`, every sampled state (`state_*.npz`), and every summary value except wall times, costs, timestamps, paths and the new `tol` and output fields. The archive holds no step table, series or last-accepted state for these runs, so those cannot be compared; the record says so. If A0 fails, the reproduction failed (the cause is not thereby known): part A stops and has no outcome |
| A1 completion | a run completes under its cap, with no step under 1e-7 d after a failed attempt. Failed attempts and fallback uses are reported per run |
| A2 balance | per run, b = the larger of the worst unit imbalance and the worst fill imbalance [L/m]. With b8, b9, b10 at the three levels: b9 ≤ b8 / 3, b10 ≤ b8 / 30 and b10 ≤ b9 |
| A3 relaxation | per relaxation run, R = the range of Φ at 3 d (the checker's own Φ from coordinates). R9 ≤ R8 / 3, R10 ≤ R8 / 30 and R10 ≤ R9. And at 1e-10, for every pair of consecutive samples (a, then b), with the floor f = R10: if a > f then b < a; if a ≤ f then b ≤ f |

Known before the runs (J1, tol 1e-8): b8 = 1.47e-4 (loam relaxation, fill), 2.27e-4 (clay relaxation, fill), 1.45e-5
(loam mirror, unit), 9.5e-6 L/m (clay mirror, unit); R8 = 9.34e-7 m (loam), 2.01e-6 m (clay). In both relaxation runs
the range at 1 d equals the range at 3 d. These values do not decide any gate.

Why a third and a thirtieth: if the errors follow the stop, a tenfold stricter stop should cut them about tenfold. A factor
of 3 per decade leaves room for the residual norm not being the balance error. The factors are the reviewer's judgment,
set without a run. The gates do not test proportionality to `tol`, and the record does not claim it.

### 2.3 Outcome of part A, first row that applies

| Outcome | Condition |
|---|---|
| No outcome | A0 fails |
| Incomplete | any of the twelve stricter runs fails A1 or was not launched. Which run, at which level and how it ended is a result and is reported |
| Reading supported | A2 holds for all six runs and A3 for both relaxation runs |
| Reading not supported | for any run, b10 > b8 / 3; or for either relaxation run, R10 > R8 / 3 |
| Partly supported | anything else. The record names each run and measure that fell by less than the rule asks |

Reported with the outcome, not gated:

- each run's b and R at every level, and the unit and fill imbalances apart;
- J1 (f) and (g) read again at each level under the first-registered tolerances (1e-6 L/m, floor 1e-6 m) and under the
  amended ones. This is information: it changes neither J1's verdict nor the outcome of 30f3421;
- the mirror agreement (pressure and volumes) at each level;
- accepted steps, the time grid's difference from 1e-8, Newton iterations, failed attempts, fallback uses, the smallest
  step after a failed attempt and wall time, per run and level.

### 2.4 What part A cannot show

- "Reading supported" shows that these errors shrink with the stop in four constructed no-input cases. It does not show
  that the slope term is right; a slope-term error whose balance signature also shrinks with the stop is not excluded.
- It says nothing about the read runs' balances, which passed their relative tolerances at 1e-8.
- It does not test whether 1e-8 is tight enough for the read runs' readings. No read run is repeated.
- "Reading not supported" does not locate a cause.

## 3. Part B: the water table along the clay strips

### 3.1 What is read

No new run. From the saved states of the sloped test's strips and chains:

- strips SS4 (clay 2 % long), SS5 (clay 10 % long) and SS6 (clay 2 % two-storm), and for comparison SS2 (loam 10 % long),
  where the whole event's net flow is downslope at every plane;
- their chains SC4, SC5, SC6 and SC2, unit by unit;
- at every saved state: the start (rebuilt from the saved settings and the registered construction, as the reader of
  9ca9b36 does), `state_storm`, `state_rec`; for SS6 and SC6 `state_s1`, `state_gap`, `state_s2`, `state_rec`.

Conventions:

- x is the strip's coordinate along the base. For a chain unit, x = the unit's local x + its saved offset `x0`.
- z is the distance from the **domain's** base, normal to it (not vertical). "Height" and "depth" below are along z.
- A column is every cell of the mesh at one x, from the base to the top, whatever its material; the fill's cells (above
  z = 2.6875 m in the fill's columns) are part of their columns. Columns that hold fill are marked.
- Φ = p + z·sqrt(1 − S²) − x·S at a cell centre, from the mesh's coordinates and the saved slope.

Per column, at each state, from p at the cell centres:

1. **Saturated zones.** A zone is a maximal run of consecutive cells with p ≥ 0.
   - Lower bound: "the base" if the zone holds the lowest cell; otherwise the z at which p = 0 between the zone's lowest
     cell and the cell below it, by linear interpolation between the two centres.
   - Upper bound: the z at which p = 0 between the zone's highest cell and the cell above it, by the same interpolation;
     "reaches the top cell" if the zone holds the top cell (no height is given: p ≥ 0 in the top cell does not place
     p = 0 at the surface).
2. **The base table.** z_wt is the upper bound of the zone that holds the lowest cell, flagged "resolved". If that zone
   reaches the top cell, z_wt is "column saturated".
3. **A dry lowest cell** (p₁ < 0 at its centre z₁): no zone holds it. The reader extrapolates hydrostatically,
   z_ex = z₁ + p₁ / sqrt(1 − S²). If z_ex ≥ 0 the base table is z_ex, flagged "extrapolated below the lowest centre";
   if z_ex < 0 it is "below the base". An extrapolated value is never counted as resolved.
4. **Upper zones.** Every zone that does not hold the lowest cell is listed with both bounds as an upper (perched)
   saturated zone. It is not the base table.
5. Φ_wt = z_wt·sqrt(1 − S²) − x·S for a resolved or extrapolated base table.
6. Φ_low, Φ_mid, Φ_top: Φ at the centre of the lowest cell, of the cell whose centre is nearest z = 1.5 m, and of the
   top cell. No interpolation. The lowest cell's centre is at the same z in every column.

Per plane (x = 1 … 8 m) and per interval between consecutive saved states (long storm: start → storm, storm → rec;
two-storm: start → s1, s1 → gap, gap → s2, s2 → rec):

- the gross flow each way and the net, as the difference of the strip's cumulative series (`plane_sub_pos`,
  `plane_sub_neg`) between the rows at the two states' times; and the whole event's;
- at each end of the interval, Φ_low, and Φ_wt with its flag, in the column next to the plane on each side, and their
  drop across the plane (upslope side minus downslope side).

Per unit, strip and chain: the width-weighted mean (weights dx) of z_wt over the unit's columns that have a resolved
base table, and again over those with a resolved or extrapolated one, each with the number and total width of the columns
left out and why; and the change of soil water (pore and specific storage, without ponded water), as `read_slope.py`
reports it.

### 3.2 Checks of the reader (tests, before it reads a run)

- On the registered start at S = 0.10 on F1 (constant Φ): every resolved or extrapolated Φ_wt equals the start's Φ to
  1e-9 m; the columns between the table's meeting with the base (x ≈ 1.02 m) and the first column with a wet lowest cell
  (x ≈ 2.49 m) read "extrapolated", with the analytic height to 1e-9 m; the columns upslope of x ≈ 1.02 m read "below the
  base".
- On a constructed table parallel to the base, z_wt is the constructed height to 1e-9 m in every column.
- On constructed columns: a dry lowest cell under an upper zone (the upper zone is listed, the base table is extrapolated
  or below the base); a wet top cell over a separate base zone (two zones, the upper one "reaches the top cell", the base
  table resolved); a fully saturated column ("column saturated").
- A chain unit with `x0 = 8` at S = 0.10 gives the same Φ as the strip's ninth metre for the same p.
- The reader takes sqrt(1 − S²) and the coordinates from the mesh and the settings, not from the model's gravity term.

### 3.3 What is reported; there is no gate and no outcome word

Part B is a description. The record gives the tables and one figure per strip (Φ_low and Φ_wt against x at each state,
the chain's units beside the strip's, extrapolated points marked), and these counts, which the reader computes.

Thresholds (the reviewer's judgment, set without a reading): a net flow under 1e-3 L/m in size is "no net flow"; a drop
under 1e-6 m in size is "no drop".

- **B1.** For every plane, interval and interval end (8 planes × the strip's intervals × 2): the net flow's direction
  against the drop of Φ_low across the plane. Classes: agrees (flow toward the lower Φ_low), disagrees, neutral (no net
  flow or no drop). The same count for Φ_wt, with a further class "unavailable" (a side without a resolved base table);
  extrapolated tables are counted apart. Every plane and interval that disagrees at both ends is listed.
- **B2.** For every plane and interval whose net flow is upslope (under −1e-3 L/m): is Φ_low higher on the downslope
  side at the interval's start, and at its end? Listed by plane and interval, with the whole event's net beside it.
- **B3.** Per unit, strip and chain: the rise of the mean z_wt from the start to each state, against the depth from the
  top (z = 3 m) to the start's mean z_wt, for the resolved columns, and apart with the extrapolated ones. A unit with no
  resolved or extrapolated table at the start reads "unavailable".

What the description may say and may not say:

- B1 and B2 compare an interval's summed flow through a whole plane with the potential at two instants and one height.
  They can show agreement or disagreement **with these endpoint diagnostics**. They cannot show that the flow followed
  that drop through the interval. Agreement is not an independent check of the model: Φ and the flows come from the same
  code.
- The record may say whether the table rose more where it started shallower (B3). It may not say why. One hypothesis (the
  reviewer's, not tested) is that the same rain raises a shallow table more than a deep one, because less pore space is
  left to fill above it; no run isolates this, and B3 alone does not establish it.
- A disagreement is not by itself an error: flow above the lowest cell and the change of the field within an interval
  are not in the endpoint values. It is listed and described.
- Upper saturated zones are reported as found (Codex's read of this page found them in SS4's storm state). They are a
  finding to describe, not to explain.

## 4. Stop rules and conduct

1. No tracked file is edited while a run is going. Every code change goes to the reviewer before the run it enables.
2. Part A's eighteen runs go into new folders; no folder of the sloped test is written to. Part B writes only its own
   output files.
3. A run projected over 3,600 s goes to Arik first. None is expected: the runs are of minutes.
4. If A0 fails, part A stops and the reviewer reports to Arik. Part B does not depend on part A.
5. The rules of this page are frozen at its commit. A change needs Arik, and the record then states both readings.

## 5. Record

One record, `validation/sanity/unitchain_slope_supplements__2026-12-23.md`: part A's outcome word first, then part B's
description; every table generated by committed code; deviations and what neither part can show. Codex reads the record
before the reviewer accepts it. The reviewer words the STATUS line.

## 6. Codex's read of this page

Codex read the first text before it was committed (log in the reviewer's scratchpad, `codex_supp_reg.log`): accept with
seven changes, all taken. (1) A0 named the chain test's comparison contract, but the archive of these six runs holds no
step table or series; A0 now lists what is compared, and the driver may add output. (2, 3) Part B's table rule
conflicted on states that exist (dry lowest cells under saturated zones in SS5; several crossings in every column of
SS4's storm state) and called an unresolved near-base table "none"; zones, the base table, the hydrostatic
extrapolation and "below the base" are now apart. (4) Coordinates, the chain's offset, columns with fill, weights and
the storage were not defined. (5) B1 and B2 had no neutral class or thresholds and claimed more than two instants can
show. (6) A3's rule allowed a rebound over the floor. (7) "Same steps" could not mean the same accepted grid; the cap's
scope and an unlaunched run were not defined. Codex confirmed that `tol` governs every convergence exit, that the named
state files and series fields exist, and that the known values decide no gate.
