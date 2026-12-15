# Arm B: monolithic prototype

Arm B of the architecture comparison (`docs/plans/2026-12-14-architecture-comparison-registration.md`, revision 3 with
the §6.1 addendum; binding from 2026-12-15). The goal: one Newton system for the host's Richards and overland equations,
the network storage, the radial wall sub-models and the exchange. The prototype reads the existing code (`pids_network`,
`parflow/cases`) and edits none of it. Everything new is in this directory.

**State on 2026-12-15:** the host only (featureless). The network, the wall sub-models and the exchange come after the
day-5 check. `DIFFERENCES.md` lists every difference from arm A's host and closures. Its network part is written and
committed before the first coupled run (registration §4.2).

## Layout

| Path | What |
|---|---|
| `pmono/soil.py` | ParFlow's van Genuchten saturation and relative permeability, with derivatives |
| `pmono/box.py` | The box (grid, soil, slopes, Manning, flow barriers) from a `parflow_host.HostConfig` |
| `pmono/host.py` | The host residual and its analytic Jacobian (ParFlow's discretization, terrain-following grid off) |
| `pmono/stepper.py` | Backward Euler, Newton with a line search, the step rule, the stall |
| `pmono/control.py` | Reads a featureless ParFlow control archive for D5 |
| `d5.py` | The day-5 check (registration §6, §6.1) |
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
- Coupled runs have no control chunks. Their step rule is written here before the first C1 run.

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
