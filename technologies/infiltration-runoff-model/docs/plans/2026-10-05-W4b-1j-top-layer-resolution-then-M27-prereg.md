# W4b-1j — the top-layer pathway at the reference's resolution, then M27 (conditional) — PRE-REGISTRATION (2026-10-05)

**Authority.** Arik, 2026-10-05: "proceed", on the W4b-1i review's revised (b): one bounded M27 development-and-
confirmation package (W4b-1i record §9.6).

**Committed before any build or run.** Stage R's grids, runs, readings, predictions and decision table are fixed here.
M27's construction is registered later, in §8, only if R reads outcome (i) (§1.6), and before any M27 code. M27's
development and confirmation criteria are fixed now (§2).

**Units and signs.** Volumes in L (1e-3 m³). Lateral flow is + out of the fill box (fill → soil). Intake is + into the
box. "C1-on" / "C1-off" are W4b-1f's contour references (`W4b1f_C_C1r.json`). G0 is their archived grid.

## 0. Why this package starts with the reference's resolution, and the facts read at registration

Every number below is read from a named archive. "C1-on frames" means `resolved_series` on
`W4b1f_C_C1r.json → on.wd` (`~/parflow-runs/w4b1f/C1_on`): storm frames every 0.015 d, the trench = columns 20–23,
rows 0–9.

- **F1 — frozen for the package (W4b-1i record §9.6 step 1):**
  - the baseline: `docs/plans/2026-10-04-scoped-baseline-M23-M26.md` (`0bd82ab`);
  - T′ = [142.8, 155.1] L;
  - V2b's early budget: `~/parflow-runs/w4b1i/W4b1i_E.json` and `W4b1i_review.json`;
  - C1's top-layer meter: `~/parflow-runs/w4b1g/W4b1g_review.json` → `contact`. Rain-on filling: top −20.8153 L,
    below the top +10.7631 L.
- **F2 — where C1-on's top-layer inflow enters (rows summed; L/d; frames 4 / 6 / 8 = 0.06 / 0.09 / 0.12 d).**
  - **Upslope side** (soil columns ≤ 19, ponded):
    - the wall face (column 19 | 20) carries 147.22 / 139.23 / 136.48 L/d into the fill;
    - the next face out (18 | 19) carries 0.65 / 0.65 / 0.64 L/d.
    - The near-wall soil cell (column 19) takes 205.7 / 191.9 / 187.1 L/d through its land surface, against
      40.8 / 33.3 / 31.5 L/d at column 14.
  - **Downslope side** (columns ≥ 24, not ponded at the wall):
    - the wall face (23 | 24): −54.79 / −58.58 / −58.83 L/d;
    - the next face out: −17.95 / −18.81 / −18.07 L/d;
    - the third: −0.24 / +0.61 / +0.61 L/d.
- **F3 — the upslope inflow is one discretized face flux.** At each of those frames the near-wall soil cell is
  saturated (S = 1.0, mean ψ +0.00017 / +0.00023 / +0.00024 m) and the fill's first column sits at
  −0.1459 / −0.1378 / −0.1351 m.
  - ParFlow's face law gives K_harm(0.25, 864 m/d) × ΔH / Δx × A = 147.25 / 139.26 / 136.50 L/d, matching F2 to
    0.03 L/d. Here Δx = 0.0625 m is the reference's cell width and A = 10 × 0.2 × 0.0625 m².
  - So the inflow is set by the reference's own Δx while the near-wall cell is kept saturated by edge run-on.
- **F4 — the far top cells are in vertical steady state.** At columns 14–17 the surface intake equals the flux through
  the top layer's bottom face (40.8 / 40.8 L/d at 0.06 d). K2's source (the ring cell's vertical convergence) is
  therefore close to 0 there, and cannot feed a near-wall column.
- **F5 — C1's deck refines cleanly and cheaply.**
  - The trench x ∈ [1.25, 1.50] falls on cell faces at every Δx = 0.0625 / 2^k: columns 20–23, 40–47 and 80–95 at
    nx = 48, 96 and 192 (`contour_box.trench_cols`).
  - A G0 phase runs in 1.4 s (`W4b1f_C_C1r.json → on.wall_s`).
- **F6 — the pad deck does not refine cleanly.** `pad_geometry.cols_in(1.35, 1.65, nx, dx)` gives 4 columns (0.25 m) at
  nx = 48 but 10 columns (0.3125 m) at nx = 96. A pad refinement would change the trench. It is out of scope here (§6).
- **F7 — the scale of V2b's early deficit.** At 0.129 d (L4) the resolved paired reduction is 207.26 L and the deficit
  −32.39 L, 15.6 % of it (`W4b1i_E.json` → `represented.L4.per_time.0.129.lanes.all`).
  - A reference whose early outcome moved by more than about 5 % with resolution would move by a third of the deficit.

**What F2–F4 imply.** The 51 L "missing top-layer inflow" (W4b-1i) is, on C1's matched dev history, mostly edge run-on
entering the fill through the single resolved soil cell beside it, at a rate set by the reference's cell width.
- If halving Δx raises it, M27's registered development target (the top-layer meter) is a resolution property of the
  reference. A "predictive" rule could then only match it by importing the reference's Δx, which is a tuned length.
- The water may still reach the trench either way, through the corner or over the fill's surface. Then the trench's
  total intake and the outcome may be converged while the pathway split is not.
- Stage R measures both before anything is built. It costs minutes. It is the "matched development metrics" step of
  the review (W4b-1i review §4, practical step 2), applied to the metric itself.

## 1. Stage R — C1 at four grids

### 1.1 Grids

| grid | Δx, m | nx | Δz, m | nz | trench columns |
|---|---|---|---|---|---|
| G0 | 0.0625 | 48 | 0.0625 | 16 | 20–23 (the archived deck) |
| G1 | 0.03125 | 96 | 0.0625 | 16 | 40–47 |
| G2 | 0.015625 | 192 | 0.0625 | 16 | 80–95 |
| Gz | 0.03125 | 96 | 0.03125 | 32 | 40–47 |

- **Everything else is the archived deck** (`contour_box.build_resolved_run`): ny = 10, Δy = 0.2 m, the loam and the
  fill, the plane, Manning, the IC on the flat water table, the solver block, and the phases and dump intervals.
  - On Gz the IC is evaluated on its own layer centres.
  - On Gz C1-off's supply goes into the fill's top layer, the top 0.03125 m, at the same volume rate.
- **The top 0.0625 m** is layer 15 on G0–G2 and layers 30–31 on Gz. "Below the top" is the rest.

### 1.2 Runs (fresh directories under `~/parflow-runs/w4b1j/R/`)

Per grid:
- **C1-on feature:** storm 0.5 m/d × 0.6 d (dumps 0.015 d), then 0.3 d dry (dumps 0.0075 d).
- **C1-on base:** the same with no trench.
- **C1-off feature:** supply 0.5 m³/d into the fill's top × 0.3 d (dumps 0.0075 d), then 0.6 d rest (dumps 0.015 d).

That is 12 runs. G0's three reruns are the identity check G-id.

### 1.3 Quantities (one fixed set of phase windows: the archived G0 phases)

C1-on: filling [0, 0.15] d, full [0.15, 0.66] d, drain-down [0.66, 0.9] d. C1-off: filling [0, 0.3] d, drain-down
[0.3, 0.9] d. Every grid reads the same windows. Its frames are taken at those times, within 1e-9 d.

- **T — the top 0.0625 m's lateral flow by phase.** This is A2's wall meter (`w4b1g.wall_layer_partition`) on the fill
  box, its per-layer integrals summed over the top 0.0625 m. It is split by wall: upslope (side_lo) and downslope
  (side_hi). The box spans every row, so the y faces lie on the no-flow domain boundary.
- **B — the lateral flow below the top 0.0625 m by phase,** on C1-on and C1-off.
- **I_T — the trench's total intake by C1-on phase:** the box's land-surface intake (the meter's `top`) plus the
  corner intake −T.
- **O — C1-on's paired runoff reduction at 0.15, 0.6 and 0.9 d.**
  - O = [ΔS + Δpond]_feature − [ΔS + Δpond]_base over the whole domain, from t = 0.
  - The only exit is the surface sheet flow over the x = 3 m edge: every subsurface face is no-flow, and S_y = 0 on
    the y edges. So with equal rain, the outflow difference equals the storage difference.
- **Report only:**
  - the near-wall profile: the top layer's face flux at the wall face and the next two faces out, each side, at 0.06,
    0.09 and 0.12 d;
  - the fill's drainable volume S_drain;
  - the fill-head timing (the first frame within 5 mm of the maximum head);
  - A2's closure per phase.

### 1.4 Readings

For a quantity Q:
- r2 = |Q_G2 − Q_G1| / |Q_G2| (x refinement at the finest step);
- r0 = |Q_G0 − Q_G2| / |Q_G2| (the reference grid against the finest);
- rz = |Q_Gz − Q_G1| / |Q_G1| (z refinement at G1's Δx).

The labels, with tolerance τ:
- **"converged at the reference resolution"** iff r2 ≤ τ, rz ≤ τ and r0 ≤ τ;
- **"converged above the reference resolution"** iff r2 ≤ τ and rz ≤ τ, but r0 > τ;
- **"not converged"** otherwise.

τ = 0.10 for the pathways (T, I_T, B) and 0.05 for the outcome O (F7).

The registered readings:
- **R-T:** T, C1-on filling, both walls together.
- **R-I:** I_T, C1-on filling.
- **R-O:** O at 0.15 d. Also read at 0.6 and 0.9 d, which do not enter the decision.
- **R-B:** B on C1-on filling and C1-off filling (reading only; it informs the below-top contact's limitation).

### 1.5 Predictions (registered)

- **P-T: "not converged".** F3 predicts that T grows with each halving of Δx while edge run-on keeps the near-wall
  cell saturated.
- **P-I: "converged at the reference resolution".** The edge water reaches the trench by the corner or over the fill.
- **P-O: "converged at the reference resolution"** at 0.15 d.

### 1.6 Decision (registered; read on R-T, R-I and R-O at 0.15 d)

- **(i) M27 continues as §9.6** iff R-T and R-O are both "converged at the reference resolution".
  - M27's construction is registered in §8 before any M27 code, against the G0 top-layer meter.
  - It is developed on C1 and confirmed on V2b under §2.
- **(ii) Stop for Arik's call** iff R-T is not "converged at the reference resolution" while R-I and R-O are.
  - The top-layer pathway is then a resolution-dependent split of a resolved total. M27's development metric would
    have to change from the top-layer meter to the trench's total intake and the outcome. That changes what was
    approved.
- **(iii) Stop for Arik's call** iff R-O is not "converged at the reference resolution", or in any combination not
  covered above.
  - The early outcome the deficit is measured against is then itself resolution-dependent on C1. M27 is not built,
    and the pad reference's resolution becomes the open question.

## 2. M27's criteria (fixed now; used only under (i))

**C1 development, on the G0 meters:**
- **Top layer:** C1's rule (`w4b1f_loam.c1_rule`: per phase |E − W| ≤ 0.25 max(|W|, 2U), signs agree where
  |W| > 2U) on T for C1-on and C1-off. "Develops" iff both read "contact holds".
- **Below the top (non-regression):** each phase's below-top error is no larger than the lumped baseline's.
- **Hydrostatic zero:** |E| ≤ 1e-3 m³/d per segment over 60 chunks at V = 0 (the K0 (i) procedure).

**V2b L1 / L2 / L4, once, after the freeze commit.** It passes iff all of these hold:
- |D_all(0.129 d)| falls by at least 50 % at every level against the baseline (`W4b1i_E.json`);
- the end arrest stays inside T′ at every level;
- the largest |paired curve gap| on [0, 0.6] d is no larger than the baseline's (`w4b1g.curve_gap`);
- the L2 → L4 change at 0.129 d of captured, exchange, top transfer and vessel is no larger than the baseline's L2 → L4
  change of the same quantity, where the baseline has one;
- the network closure and the host residual stay at the baseline's order (≤ 10× the baseline's per run);
- there are no more flagged chunks than the baseline's at each level.

**Archived with it:** the separate top intake, below-top exchange, capture, pending, vessel head and storage, and pond
histories. No conductance or length is fitted to C1 or V2b.

## 3. Gates (correctness)

| gate | test | on failure |
|---|---|---|
| G-id | G0's reruns reproduce the archived C1-on and C1-off frames bit for bit (max \|Δp\| = 0 over every frame) and the archived contact meter (`W4b1g_review.json → contact`: all / top / below_top per phase) to 1e-12 m³ | R stops |
| G-grid | on every grid the trench box's x faces are 1.25 and 1.50 m to 1e-12; the IC is hydrostatic on the flat water table (max \|p − p_IC\| at frame 0 = 0) | R stops |
| G-runs | every phase completes (`pf_logs.phase_complete`) | R stops |
| G-A2 | each grid's C1-on filling and C1-off filling meters close within A2's 5 % | that grid's readings are "not readable"; a reading that needs it is "not converged" |

## 4. What is built (tests first; no ParFlow in the tests)

- **`parflow/cases/contour_box.py`:** the resolved deck and `run_resolved` take an optional grid (nx, dx, nz, dz).
  The defaults are the archived grid, so a call without one builds the archived deck unchanged.
- **`parflow/cases/w4b1j.py`:**
  - the grids;
  - each grid's box and geometry;
  - the depth grouping (the top 0.0625 m);
  - T, B, I_T and O on one run's frames;
  - the near-wall profile;
  - the readings' labels and the decision;
  - the stages `R` (runs) and `R_read` → `W4b1j_R.json`.
- **`network/tests/test_w4b1j.py`:**
  - trench columns and faces on every grid;
  - the IC on Gz's layers;
  - the depth grouping;
  - O's identity on synthetic storage fields;
  - the labels at their boundaries;
  - the decision table.

## 5. Order, cost, stop rules

1. Build R (tests first) and commit.
2. Run R: 12 runs.
3. Read R into `W4b1j_R.json` (written once).
4. Write the record.
5. Under (i), register §8 and continue. Under (ii) / (iii), stop.

Cost ceiling for R: 30 min awake compute. The runs are seconds to minutes each.

## 6. Out of scope, stated

- **A pad refinement.** F6: the pad deck's trench changes with the grid. Under (iii) the record says what a clean one
  needs.
- Any represented run, and any M27 code, before (i).
- A third x-refinement or a G2z grid. Two halvings and one z check are the registered set.

## 7. Deviations (logged as they happen, before the affected reading is evaluated)

**Deviation 1 (2026-10-05, during stage R's runs, before any reading): the archived linear-solver block fails on G1.**
- **What happened.** G0's three runs completed. G1's C1-on storm phase stopped at 0.1509 d, as the fill reached full:
  `KINSOL_KRYLOV_FAILURE`, return 8 (`~/parflow-runs/w4b1j/R/G1_on/R_G1_on_storm.out.kinsol.log`). The linear solve
  had already failed in 243 of the run's 269 Newton iterations. G-runs failed, so R stopped as registered. No quantity
  has been read.
- **The change: the linear block only, on the refined grids.**
  - The archived block is KrylovDimension 20, MaxRestart 2, PFMG on ParFlow's default preconditioner matrix.
  - The refined grids (G1, G2, Gz) take the first block of this ladder whose G2 C1-on storm phase completes:
    1. KrylovDimension 60, MaxRestart 6;
    2. KrylovDimension 100, MaxRestart 10;
    3. (2) with `Solver.Linear.Preconditioner.PCMatrixType = FullJacobian`.
  - The probe runs in `~/parflow-runs/w4b1j/R_probe/` → `W4b1j_R_probe.json`. It reads no quantity, only whether the
    phase completes.
- **Unchanged:** the nonlinear block (ResidualTol 1e-6, EtaConstant 1e-3, LineSearch, the analytic Jacobian), the time
  stepping, the physics, the phases and the dumps.
- **G0 keeps the archived block,** so G-id stays bit for bit.
- **One extra grid, G0L:** G0 with the chosen block, all three cases. It measures the block's own effect.
- **New gate G-lin.** For every quantity a registered reading uses, |Q_G0L − Q_G0| ≤ 0.1 τ |Q_G0|: 1 % for the pathways,
  0.5 % for the outcome. If it fails, the readings that use that quantity are "not readable" (→ "not converged"),
  because the solver change matters at the tolerance's scale.
- **The readings still use G0's archived-block values.**

## 8. M27's construction (registered only under (i), before any M27 code)

**Not registered.** Stage R read decision (iii) on 2026-10-05 (`W4b1j_R.json`; record
`validation/sanity/W4b-1j_top_layer_resolution__2026-10-05.md`). No M27 code was written. The package stops for Arik's call.

**Review status (2026-10-05).** The reviewer's continuation note on the W4b-1i review read the stage R record. It
holds M27 pending assessment of reference resolution and suitable aggregate targets, and is not an audit of this
package (record §9). Nothing registered here changed.
