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

## B. The network, the wall columns and the exchange (C1)

Written before the first coupled run (registration §4.2). The C1 system is `pmono/c1.py`. Its construction is arm A's, called read-only:
`w4b2.v4_kw("clay", "dry", "rc", "L1")` -> `w4b_ladder.chain(...)` -> `chain_rc`; the coupler's placement, ring and band rules
(coupler.py:358-360, 522-523, 552). Unknowns per step: host pressure (11,520); segment volumes (21); a valve cut per segment (21); a wet
and a dry radial column per channel segment (2 x 20 x 96); one radial column per drywell slice (43 x 96); capture and spill per sump cell
(2 x 19); overflow of the two segments without a sump. One backward-Euler Newton system, 19,570 unknowns.

| # | Item | Arm A | Arm B | Status |
|---|---|---|---|---|
| B1 | Segment geometry, h(V) | `geometry.Segment`, `h_of_V_ext` inside Newton | the same | kept |
| B2 | Links and the junction | `graph.Network.link_flows`: upwind wetted area; junction 19-20 rule "cap" min(A_up, 0.05 m²), L 1.5 m | `Network.rates` and `jacobian_dh`, called as they are | kept |
| B3 | M26 | channel n_f = S_eff/(w D W) = 0.3314, S_eff = S_ch - C_top = 0.10357 m³ | the same (`w4b2.v4_kw`) | kept |
| B4 | Radial wall columns | `RadialRichards` cylindrical, r_eq = (2D + w)/2π = 0.1393 m, r_out 0.5 m, N 96, Kirchhoff faces, no gravity; a wet and a dry column per channel segment; the drywell's 43 slices at r_w = √(0.05/π) | `RadialRichards._residual_jac` called unchanged, as blocks (`pmono/radial_block.py`); same grids and initial state (the ring layers' mean, ψ_i) | kept |
| B5 | Radial time step | own adaptive sub-steps ≤ chunk/128 from 1e-8 d, carried step | the global step | changed (§4.2 (4): one implicit system); the halving measure bounds it |
| B6 | Contacts, far field, layer weights | `layer_weights` / `contacts` at V_mid of the chunk and the far field at the chunk-end host (the fixed point) | the same formulas (`pmono/contacts.py`, tested equal to `Coupler.layer_weights`) at the new state; the far field from the current host iterate | changed: time level (§4.2 (4)) |
| B7 | Full and empty stores (§4.2 (1)) | active set on V_max with overflow; E capped explicitly at V_n/dt + I; the water-limited selector; the availability correction (capped replay); the final clip | complementarity by a semismooth Newton (the min-function, the derivative of the active branch): overflow min(O dt, V_max - V) = 0 (segments 19, 20); a valve cut r ≥ 0 per segment with min(V, r dt) = 0 that removes what an empty store cannot supply from the head-wall flux. Channel: the cut leaves the wet column's wall face (Q0 - r/(L wet)). Drywell: the cut is shared by the slices in proportion to their own head flux, as arm A's drywell correction does ("in proportion to their proposals", coupler.py:676-681); with no head flux, by wetted wall, as its fallback | changed |
| B8 | Wall switches (§4.2 (2)) | channel: wet fraction frozen per chunk; wet = 0 at V ≤ 0 unless water-limited (then the zero-depth 0.443); dry seepage re-solved closed when Q0 > 0; drywell slice HEAD where p ≥ h_ae, else SEEPAGE | channel: wet(V) = min((2 min(d - h_ae, D) + w)/(2D + w), 1) at the new V, the zero-depth 0.443 at V = 0 (the valve closes it when there is no supply); dry wall Q0 = -A max(φ(ψ0) - φ(h_ae), 0)/d_w, the branch taken at each iterate, no smoothing; dry column closed where U = 0, as arm A. Drywell: a linear ramp f = clip((h - h_ae - z_c)/w_r + 1/2, 0, 1), w_r = 0.0625 m (one slice), centred on arm A's switch point; the slice's one column takes f q_head + (1 - f) q_seep | changed; **the one smoothing width is w_r = 0.0625 m**; measure 6 is w_r = 0.03125 m |
| B9 | The full drywell's head | h = max(h(V_19), top) when V_20 ≥ V_max (deviation 2) | the same, at the new state | kept (a jump when the drywell fills under a channel above its bed) |
| B10 | Sump capture (§4.2 (3)) | per piece, drain = the pond at the piece start / piece length, capped by the room from the iterate's END volume (read from coupler.py:1298 with 1650-1652, not checked in a run: a binding cap would fill about half the remaining room per chunk); rain drained the next piece; spill beyond rim 0 (0.05 m on the policy rerun) to EXIT (19, 6) | instantaneous: no pond on a sump cell, min((c + s) dt, -p_top area) = 0; spill only when the segment is full, min(s dt, V_max - V) = 0; capture c may be negative at a full segment that links overfill, so that water returns through the sump cell and spills to EXIT -- the destination of arm A's overflow (return_to EXIT), by a different path with no storage in between | changed |
| B11 | Placement | lay_k = Ew s_k/S + Ed u_k/U into (j,5), (j,7), half each; drywell slices into (19,5), (19,7), (18,6) by 0.2, 0.2, 0.25 over 0.65 | the same weights, at the new state | kept (time level as B6) |
| B12 | Seals and liner | FB fields from `v4_cfg` (seal depth 0.3125 m, (19, 6) full depth) | the same fields (`Box.from_config`) | kept |
| B13 | Rain on sump cells and EXIT | the rain on every top cell (the OverlandFlow value) | the same | kept |
| B14 | Network substeps | 40 backward-Euler substeps per chunk, E frozen | one implicit step | coupling-only |
| B15 | Not ported | M47 carry, M49 refresh pieces, M50, M51, the feedback iteration, M25 / q̂ chunk rule, the capture tolerance, the policy ladder (p_trip), the water-limited selector, the availability correction | -- | not ported (§4.2) |
| B16 | R | `w4b2.recharge` with `v4_soil_mask` | called as is on the prototype's host state | kept |
| B17 | Jacobian of the radial faces | `_residual_jac` takes K(ψ) for the slope of the tabulated φ (a 0.1 % mismatch) | kept; the coupling entries (wall head, far pressure) follow the same convention | kept (quasi-Newton at that level; tested to 3e-3) |

**Norms and scaling (§6.2 item 6).** Every residual row is in m³ over the step. Host and segment rows are natural volumes. Radial rows
(per unit axial length) are multiplied by a constant length: L = 0.2 m (channel columns) and t f_wall = 0.0625 x 0.82 m (drywell slices).
Complementarity rows are in m³ as written. The stop is max |F| ≤ 1e-9 m³ over all rows; the line search is Armijo on the 2-norm of
the same scaled rows; the §6.2 redo uses the max norm.
