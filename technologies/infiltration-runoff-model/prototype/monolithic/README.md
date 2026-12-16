# Arm B: monolithic prototype

Arm B of the architecture comparison (`docs/plans/2026-12-14-architecture-comparison-registration.md`, revision 3 with
the §6.1 addendum; binding from 2026-12-15). The goal: one Newton system for the host's Richards and overland equations,
the network storage, the radial wall sub-models and the exchange. The prototype reads the existing code (`pids_network`,
`parflow/cases`) and edits none of it. Everything new is in this directory.

**State on 2026-12-15:** the host passed the day-5 check (D5a, D5b; record
`validation/sanity/armB_D5__2026-12-15.md`). The C1 system (host, network, wall columns, sump capture in one Newton system) is
`pmono/c1.py` with its driver `c1run.py`. `DIFFERENCES.md` lists every difference from arm A: part A the host, part B the network,
the wall columns and the exchange (committed before the first coupled run, registration §4.2).

## Layout

| Path | What |
|---|---|
| `pmono/soil.py` | ParFlow's van Genuchten saturation and relative permeability, with derivatives |
| `pmono/box.py` | The box (grid, soil, slopes, Manning, flow barriers) from a `parflow_host.HostConfig` |
| `pmono/host.py` | The host residual and its analytic Jacobian (ParFlow's discretization, terrain-following grid off) |
| `pmono/stepper.py` | Backward Euler, Newton with a line search, the step rule, the stall |
| `pmono/control.py` | Reads a featureless ParFlow control archive for D5 |
| `pmono/contacts.py` | Arm A's lumped channel contact and the drywell slice walls, as functions of the state |
| `pmono/radial_block.py` | One radial wall column as a block: `RadialRichards._residual_jac` unchanged, plus the coupling derivatives |
| `pmono/c1.py` | The C1 system: construction from arm A's code, the residual and Jacobian, the meters |
| `d5.py` | The day-5 check (registration §6, §6.1) |
| `c1run.py` | The C1 run (registration §3, §5, §7) |
| `clay_control.py` | The 0.9 d tight-tolerance clay control (ParFlow; registration §6.1) |
| `tests/` | The prototype's tests |

Tests: `../../.venv/bin/python -m pytest -q -p no:cacheprovider tests/` (from this directory).

## The solver (registration §5, fixed before any run)

- Backward Euler. The unknown is the pressure head of every cell. The pond is the top cell's positive pressure, as in
  ParFlow; there is no separate surface unknown.
- Newton with a backtracking line search on ‖F‖₂ (Armijo factor 1e-4, at most 10 halvings), at most 25 iterations.
  Converged when max |F| ≤ 1e-9 m³: the residual is in volume units, as ParFlow's, and 1e-9 is the controls'
  ResidualTol (1e-6 × factor 1e-3).
- Every linear solve is a direct sparse LU (SciPy SuperLU, MMD_AT_PLUS_A ordering). So the ladder's last rung (a direct
  solve) is always on. It is not counted as an escalation (the reviewer, 2026-12-15).
- On a Newton failure the step is halved. Below 1e-7 d the step stalls (`Stall`). A stall is a result.
- **The redo rung (registration §6.2, added 2026-12-15 after D5c's stall; Arik's decision):** an interval that stalls is redone
  once from its start with an Armijo line search on max |F| instead of ‖F‖₂, at the same tolerance 1e-9 m³. There is no carry
  into the next interval. A stall in the redo is a stall. Each use is logged (`rung_log`: the interval, the stalled pass's work,
  the redo's steps, Newton iterations, failures and books). When no interval stalls, the path is bit-identical to the rung-less
  ladder (`test_rung_leaves_the_path_bit_identical_when_no_interval_stalls`), so D5a and D5b stand as run.

## The D5 step rule (fixed 2026-12-15, before the first D5 run)

- The intervals are the control's archived chunk ends. A step never crosses one, and no interval contains the 0.6 d
  rain switch.
- Inside an interval the step is at most interval / 32: the controls' native cap (W4b-3e `host_max_step_frac` 1/32).
- After an accepted step, the next step is 1.3 × the step as intended. A step shortened to land on an interval end does
  not shorten the next step. The first step of the run is 1e-5 d (the first native step of A3_ctl).
- The halving measure (registration §5 item 4) is the same run with interval / 64.
- Coupled runs have no control chunks. Their step rule follows.

## The coupled step rule and the norms (fixed 2026-12-15, before the first C1 run)

- **Intervals:** `clay_control.nominal_times()`: DT_STORM = 0.003472 d from 0 to the 0.6 d rain switch (a short interval onto it),
  then DT_REC = 0.020833 d to 0.9 d. These are clay_ctl_09's chunk times.
- **Step:** at most interval/32 (1.085e-4 d while it rains). The featureless reference for C1's counts per step is **D5c** (r3, on the same uniform chunks), not D5a, whose chunks the coupled A3 run had shortened (registration §7 as amended): 1,106 and 172 steps in [0.30, 0.42) and [0.42, 0.437] d, 0 and 8 failures, so the second window's limit is 9.3 %; growth
  1.3; the first step 1e-5 d; halving on a failed Newton attempt down to 1e-7 d; the §6.2 redo (max-norm Armijo) once per stalled
  interval. **A step whose remainder to the interval end would fall below 1e-7 d is stretched to land** (`StepRule.stretch`;
  registration §6.2), so no sliver below the floor occurs.
- **Measures:** the halving measure is cap = interval/64; measure 6 (the smoothing widths) is `--ramp 0.03125`, which halves the drywell slice ramp (B8) and the full-drywell head blend (B9, §6.3) together; it is also the sensitivity for the empty-drywell difference (DIFFERENCES B8). **The sharing sensitivity** (DIFFERENCES B7) is C1 with `--share cap`, arm A's capped replay; it is read as |R(cap sharing) - R(gate run)| against 0.067 m³. If either sensitivity (ramp halved, cap sharing) moves R by more than 0.067 m³, C1 is read in §7's second row at best, whatever the gate run shows (the reviewer, 2026-12-15, fixed before any R was read).
- **Norms and scaling (§6.2 item 6):** every residual row is in m³ over the step. Host and segment rows are natural volumes. The
  radial rows (per unit axial length) are multiplied by a constant length: L = 0.2 m for the channel columns, t f_wall for a drywell
  slice. The complementarity rows are in m³ as written. The stop is max |F| ≤ 1e-9 m³ over all rows. The line search is Armijo on
  the 2-norm of the scaled rows; the §6.2 redo uses the max norm.
- **Records (§7 as amended):** every accepted step (time, length, Newton iterations of the accepted attempt); every failed attempt
  (time, reason, iterations); each redo; at every interval end the stores, the exchange, capture, spill, overflow, the edge outflow,
  the books and R; Newton counts inside arm A's 39 flagged windows (`W4b3e_A3.json` decisive.flags, sha256 `88d03278…842c60`).

## The D5 reading (registration §6, §6.1; fixed before the first D5 run)

| Case | Control | Soil, IC | To | Role |
|---|---|---|---|---|
| D5a | `~/parflow-runs/w4b3e/A3_ctl/control.npz` (sha256 `1b058f67…2a4a09`) | clay, ψ −150 m | 0.437363 d | gate |
| D5b | `~/parflow-runs/w4b3e/A2_ctl/control.npz` (sha256 `8edad1eb…36a1`) | loam, ψ −150 m | 0.9 d | gate |
| D5c | `~/parflow-runs/armB/clay_ctl_09/ctl/control.npz` (sha256 `11970c89…ae337d`) | clay, ψ −150 m | 0.9 d | clay after rain; needed before C1, not a day-5 condition |

The box is `w4b_ladder.box("rc", soil, 0.25, sumps=False, liner=True)`: 12 × 20 × 48 cells, 0.25 × 0.2 × 0.0625 m,
closed sides and bottom, the tilted V (x slopes ∓0.05 about x = 1.5 m, y slope −0.02), Manning 0.05 s m^-1/3, rain
0.5 m/d on [0, 0.6) d.

At every archived time t > 0, with R(t) the cumulative rain:

- **Runoff:** (prototype − control) / R(t) for the cumulative outflow through the y = W edge. On the control it is the
  archive's `lane_all` (`parflow_host.lane_series`, line 1287: the rows' `edge_out`, ParFlow's `overlandsum` on the
  y = W row). On the prototype it is the sum over steps of the step length × the outward edge flux at the new pressure.
- **Storage:** (prototype − control) / R(t) for the complete storage change: φ S V plus Ss V p S. On the control it is
  the cumulative sum of the rows' `dS` + `dS_ss` (the reviewer's requirement of 2026-12-15: like with like). The change
  of φ S V alone (`dS`) is reported beside it, not gated.
- **Books:** the prototype's rain − storage change − pond change − outflow, over R(t). The gate is on the complete
  storage; ParFlow's ledger form (specific storage left out) is reported beside it.
- **Bar:** 0.5 % for each, at every time. The worst value is reported with its time. A miss is reported as a miss, with
  the halving measure. No host parameter is changed after a comparison.

## Log (tooling failures and deviations, one line each)

- 2026-12-15 10:05. Tooling: the first D5 batch (`c4590eb`) wrote no record for D5c's stall, and it logged failures without their times. Fix in the next commit: the stepper logs each failed attempt (time, step, reason, last max |F|), and `d5.py` writes the record of a stalled run (the series to the last time reached, the failure log). The march is unchanged. The six runs are repeated with it.
- 2026-12-15 14:30. Deviation after a result: D5c stalled at 0.600481 d on the registered ladder (r2 record). The cause is partly the solver: a line search on ‖F‖₂ against a max-norm stop (DIFFERENCES A10). A max-norm Armijo passed the rain-off chunk at 1e-9 in a diagnostic. Arik chose that as the redo rung (registration §6.2). D5c is rerun with it.
- 2026-12-15 16:20. Before part B of DIFFERENCES.md was committed, the coupled code was exercised as a code check in the scratchpad:
  two smoke marches of the C1 system to 0.0104 d and 0.004 d, and the unit tests. No observable was read. The first smoke exposed a
  fault (the drywell's valve cut shared by wetted wall drove a slice's soil column dry without limit); the cut is now shared by head
  flux, as arm A's drywell correction does. The next coupled run is the C1 run after this commit.
- 2026-12-15 (after the three C1 runs, before any C1 observable was read). Tooling: c1run's transfer meters (E, capture, spill, overflow, cut) were not rolled back when a §6.2 redo discarded a pass (Codex). Fixed with snapshot and restore hooks in the stepper and a test that injects a redo. R and the books are state-based and unaffected; the first runs' transfer totals after a redo are not reported; the corrected totals come from the lone C1 rerun. The reviewer's registration commits during the runs touched no file a run imports; the runs' headers captured git b381e8e at launch.
- 2026-12-15 17:10-17:30. Diagnostic replays (scratchpad, no observable read beyond the reported state): (1) `diag_c1_stall.py`: one Newton attempt traced from each C1 run's saved state at its stall (the full-drywell head jump, DIFFERENCES B9); (2) `diag_c1_early.py`: C1 from t = 0 to 0.0972 d on code a0e9261, tracing every failed attempt (17 failures; the gate run on b381e8e had 51 by then: the path diverges after the first failure at 0.03472 d because a0e9261's refactor of the drywell sharing reorders floating-point operations).
- 2026-12-15 17:45. Change after a result (registration §6.3; Arik: "Build the blend and rerun"): all three C1 runs stalled at 0.2412 d on the full-drywell head jump (DIFFERENCES B9). The jump is now blended over the ramp width. Failed attempts now also log the block of the largest residual (`fail_block`). The four reruns follow: the gate run, cap/64, both widths halved, and arm A's drywell sharing.
- 2026-12-16 12:20-12:40. Diagnostic replays (scratchpad, read-only) from c1b's saved state at its stall (0.614946 d): `diag_c1b_stall.py`, `diag_c1b_dry.py` (both run before the reviewer's per-replay leave), `diag_c1b_cells.py` (under it). Observed: segment 19 at V/Vmax 0.579311 sits on the dry column's closure switch (U = 0 for V/Vmax >= 0.5793); a step of 1e-3 opens the column and its row jumps from 2.9e-10 to 1.1e-6.
- 2026-12-16 16:01. All three C1 reruns (733c307: gate, cap/64, both widths halved) stalled in the first post-rain interval, at 0.614946, 0.614943 and 0.614945 d. The cap-sharing rerun stalled at 0.096869 d. Tooling limitation: `c1run.py` writes its record only at the end, so the overnight crawl (0.451-0.48 d) could not be inspected from a saved state.
- 2026-12-16 16:20. Tooling failure (registration §6: fix, one log line, rerun): the cap-sharing rerun's stall at 0.096869 d was a bug in `dw_cut` "cap", not a property of arm A's rule. An unwetted slice (a = 0) with the largest positive head flux held the cap at r = 0, its weight sum was 0, and the derivative divided by zero (NaN in the Jacobian). Fixed: only wetted slices rank. The head-flux mode is unaffected (an unwetted slice carries zero weight there). Test `test_cap_ignores_unwetted_slices_with_the_largest_flux`. The rerun of the cap-sharing sensitivity is the reviewer's and Arik's call.
- 2026-12-16 16:35. Tooling (the reviewer's requests, nothing running): a non-finite Jacobian now raises `NonFiniteJacobian` at once with the row's block named, instead of halving to the floor; `c1run.py` keeps a periodic record (series.jsonl appended and state_####.npz written once per archived time).
