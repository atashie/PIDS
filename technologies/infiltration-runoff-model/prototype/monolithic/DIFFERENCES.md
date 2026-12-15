# Arm B: differences from arm A

Registration §4.2: "The coupling was the cause" can be concluded only if arm B keeps arm A's closures and host
discretization. This file lists every difference. Each item says whether it is **matched by reading** (the ParFlow
source or the case's keys, cited), **tested** (a test here), or **changed** (with the reason). An item matched by reading
only is unverified until D5 checks it in aggregate. A difference found later that is not on this list voids the
attribution for the runs it touched.

## A. The host against ParFlow (featureless, terrain-following grid off)

| # | Item | ParFlow (arm A) | Prototype | Status |
|---|---|---|---|---|
| A1 | Storage | φ V (S − S_old) + Ss V (pS − p_old S_old), `nl_function_eval.c` lines 404, 471 | the same | matched by reading; the conservation identity is tested (`test_conservation_identity`) |
| A2 | Saturation and kr | van Genuchten, SRes = θr/θs; kr = (1 − (ah)^(n−1)(1+(ah)^n)^−m)² / (1+(ah)^n)^(m/2), no table (`problem_phase_rel_perm.c` 786–789, 1896) | the same functions; the bracket evaluated as −expm1(−m log1p((ah)^−n)), equal up to rounding | tested against the C expressions and `pids_network.exchange.vg` (`test_soil.py`) |
| A3 | Horizontal faces | harmonic-mean Ks, (p_a − p_b)/dx, kr upstream by the sign of (p_a − p_b), area dy dz_k, × FB (`nl_function_eval.c` 760–853) | the same | matched by reading; tested against hand formulas from that reading (`test_horizontal_and_vertical_flux_by_hand`) |
| A4 | Vertical faces | HarmonicMeanDZ Ks, (p_a − p_b)/sep − 1 with sep the mean thickness, kr from the lower cell when ≥ 0, × FBz (same lines) | the same | as A3 |
| A5 | Subsurface slopes with the terrain-following grid off | not copied from the topographic slopes (`solver_richards.c` 562), so zero | zero | matched by reading; that the vector starts at zero is not checked in the source |
| A6 | Side and bottom faces | `FluxConst` 0 (`parflow_host.build_host_run`) | closed | matched by reading |
| A7 | Top face: rain | −dt × area × rain, the `OverlandFlow` value −rain (`nl_function_eval.c` 1680–1683; `_run_native` passes `("const", -base)`) | the same | matched by reading; tested (`test_overland_and_rain_by_hand`) |
| A8 | Pond and overland | area (max(p,0) − max(p_old,0)) + dt [dy (ke − kw) + dx (kn − ks)] on the top cell (`nl_function_eval.c` 1659–1674); ke … from `overlandflow_eval.c` (OverlandFlowEval: cell q = −sign(S) √|S|/n max(p,0)^(5/3) per axis; face max(q_left,0) − max(−q_right,0); q = 0 outside); spin-up damping off (P2 = 0, line 2477) | the same | matched by reading; tested against that reading |
| A9 | Runoff meter | `overlandsum.c`: the edge cell's outward √|S|/n p^(5/3) dx dt, after the step with the new pressure (`solver_richards.c` 3691) | the same, summed over steps | matched by reading; tested that it is the boundary part of the residual |
| A10 | Nonlinear solver | KINSOL inexact Newton–Krylov (GMRES, Krylov dimension 20, PFMG preconditioner, η 1e-3), line-search globalization, ResidualTol on the max norm of F (1e-9 in the controls); the host ladder relaxes the tolerance (rung 2, 1e-8 at factor 1e-3) | Newton with a direct LU and a backtracking line search on ‖F‖₂; max \|F\| ≤ 1e-9 m³; a stalled interval is redone once with the line search on max \|F\| (§6.2), never with a looser tolerance | changed: a different linear solver and line search. Same stopping test, by reading of KINSOL's scaled max norm with unit scaling. **D5c's stall on dry clay at rain-off (0.600481 d) was partly this solver's: a line search on the 2-norm against a max-norm stop.** A max-norm Armijo passes the same chunk at 1e-9. The point is hard for both codes: ParFlow needed 2,073 Newton iterations and its tolerance rung there |
| A11 | Time steps | per chunk: native steps, growth 1.3, capped at chunk/32; each chunk run as two restarts (two pieces), so the step sequence also lands on each half-chunk; failures go up the host ladder (carried step, step/4, tol 1e-5, mf9, tol × 100) | one continuous sequence: growth 1.3, cap interval/32, lands on each archived time but not on the half-chunks; failure halves the step | changed. The halving measure (interval/64) bounds the effect |
| A12 | First step | the host's carried step; A3_ctl's first native step was 1e-5 d | 1e-5 d | matched by reading the archive |
| A13 | Density, viscosity, gravity | 1, 1, 1 (`build_host_run`) | omitted (all 1) | matched by reading |
| A14 | The terrain-following grid (pad and FO boxes) | `TerrainFollowingGrid` on, `tfgupwind` 0 | not built; `Box.from_config` refuses it | not yet; needed before C3 and C2 |
| A15 | Flow barriers FBx, FBy, FBz | from the config (`fbx_field` …) | read and applied the same way | matched by reading; not exercised by D5 (all 1 on the featureless box) |

## B. The network, the wall sub-models and the exchange

Written and committed before the first coupled run (registration §4.2: the four necessary changes, each with any
smoothing width).
