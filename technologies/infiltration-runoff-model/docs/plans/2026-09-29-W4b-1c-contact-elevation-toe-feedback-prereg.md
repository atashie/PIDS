# W4b-1c pre-registration — contact elevation, the toe's receiving boundary, the storage observable, within-chunk feedback, convergence with absolute tolerances

**Date:** 2026-09-29 (registered before any run; the Codex W4b-1b review of the same day, all eight findings
accepted, sets the order). **Parent:** the represented-network plan (`2026-09-23-represented-network-plan.md`),
W4b-1 (`2026-09-28-W4b-coupled-ladder-prereg.md`), W4b-1b (`2026-09-29-W4b-1b-exchange-mapping-prereg.md`, record
`validation/sanity/W4b-1b_exchange_mapping__2026-09-29.md` §8 for the review's order). **Status:** FINAL when
committed; deviations go in §7 before the affected gate is evaluated.

**Approved by Arik 2026-09-29:** "approved, pre-register W4b-1c and proceed".

## 0. What this package is

A construction-and-convergence package in the order the W4b-1b review set: (2) the contact elevation and the toe
geometry, gated on the sloping host under ParFlow's own discrete convention; (3) the storage observation operator
and the receiving-boundary law, defined and tested on controlled heads BEFORE a plateau target is registered;
(4) the within-chunk feedback of the wall exchange on the vessel level, tested on its own with the intake law
unchanged; (5) chunk convergence with absolute per-quantity tolerances and a measured schedule sensitivity, and
only then validation, with the changed observable labelled as changed. Item (1), the analysis fixes, is done
(record §8). No retuning of any constant; no change to the drain (intake) law; no capture cap (registered
separately if ever); no sub-model vertical input (W4b-1d); no fill retention curve (W5).

Facts from the archives this registration rests on, all read at registration time and so NOT predictions:

- **The terrain-following face rule.** ParFlow's `nl_function_eval.c` (v3.15.0, `tfgupwind = 0`): across a lateral
  face between cells a and b the gravity term is the MEAN of the two cells' sines and the pressure gradient is
  scaled by the mean of their cosines, so the zero-flux pressure jump is Δp = dℓ·(sin θ_a + sin θ_b)/(cos θ_a +
  cos θ_b) with θ = atan(slope); the vertical direction is unscaled (`z_dir_g = 1`). The F1 field (fo6, 1.5 d
  recession, `~/parflow-runs/fo6_long20/`) shows exactly this: 0.0040 m per row along the 0.02 slope and 0.11875 m
  across the 18 → 19 face (slopes 0.02 | 1.75, dy 0.2) in every fill layer at 0.9 and 2.1 d.
- **The resolved toe's exit.** At 0.9 and 2.1 d the fill's water table (per column, p = 0 interpolated between
  layer centres) stands at ONE elevation along the whole fill: 0.1505–0.1515 m below row 18's surface at every row
  0–18 (2.1 d: 0.1515 ± 0.0001), and 0.0328 m below the toe row's own surface. 0.11875 (the face rule) + 0.03125
  (half the top cell) = 0.15000. ParFlow's OverlandFlow condition ponds when the TOP CELL's pressure exceeds zero,
  i.e. the toe column sheds water once its water table reaches the top cell's CENTRE: the receiving boundary of
  the resolved fill is the toe row's top-cell centre at the face-rule elevation, z_18 − 0.150 m, and the fill drains
  by gravity to that level and no lower (the 1.5 mm residual is the seep's gradient). The represented outfall (W1's
  V1a construction, `reference.build_fo_network` / `w4b_ladder.chain`) puts the lip at the toe row's BED of the
  continuous profile: z_18 − 0.35 − 0.30 = z_18 − 0.65 m, half a metre below the resolved exit.
- **The storage observable.** The banked `S_drain = 0.114066 m³` is n_f,ref × the 400 fill cells' volume (n_f,ref
  = 0.36501; the fill is 5 layers = 0.3125 m deep in the discrete box, bottom at 0.3125 below its surface). With
  the sub-cell operator of §3 (per column: the water-table depth by linear interpolation of p = 0 between layer
  centres; free water = n_f,ref × plan area × (0.3125 − wt)+) the reference's FREE water in rows 0–18 is
  0.7847 S_drain at rain-off (0.6 d), 0.4141 at 0.637, 0.3851 at 0.75, **0.3821 at 0.9 d**, 0.3800 at 1.5, 0.3799 at
  2.1; the toe row holds 0.0448 free; the total θ-rise in rows 0–18 is 0.6898 at 0.9 d, so the water under suction
  ("fringe") is 0.3077. (Codex's whole-cell classification gave 0.380 at ψ ≥ 0: the two operators agree here
  because the mean water table lies on a layer boundary; the sub-cell operator is the registered one.)
- **The represented plateau, derived.** With the outfall lip at z_18 − 0.150 and the segment beds falling 0.004 per
  row, a chain at rest holds Σ_j n_f,net·A·(0.30 − 0.150 − 0.004(18 − j)) = **0.380 S_drain** (n_f,net =
  S_drain/(0.25·0.30·3.8), A = 0.05 m²; the chain's D = 0.30 and its n_f absorb the reference's 0.3125). A lip at
  the toe SURFACE (z_18 − 0.11875) would hold 0.484: the top-cell-centre term matters and is not a fit.
- **The sloping-host defect.** The layer mapping reads the ring columns' pressure at the FILL's local depth; the
  ring cells two columns from the sump line stand higher than the sump cell by the row's x-face jumps. On the
  half-full loam chain with a common water-table ELEVATION (the review's manufactured field, 0.05·|x − xc|) it
  proposes +0.156 m³/d (xfail-strict test in the suite).

## 1. Questions

1. **Contact elevation.** With the discrete elevation transfer, does the mapping exchange nothing in a
   sloping hydrostatic state that PARFLOW ITSELF holds still (E5), while E1–E4 still pass?
2. **Receiving boundary.** Is the resolved fill's exit the toe row's top-cell centre at the face-rule elevation,
   on NEW controlled-head runs (T2), and does the represented chain with that lip hold the same free water?
3. **Storage observable.** Defined in §3 (the operator, the control volume, the baseline). What V3-plateau target
   follows, labelled as a changed observable, and what stays unrepresented (the fringe)?
4. **Within-chunk feedback.** Does a conservative Picard iteration of the wall exchange on the vessel level remove
   the first-order lag (P1), with the intake law unchanged?
5. **Convergence, then validation.** Under (1)+(2)+(4), do V2, V2b, V3 converge in the chunk to absolute
   tolerances tied to the scientific quantities, above a measured schedule sensitivity (C1′)? Where they do, the
   rungs are read against their bands — V2, V2b, V3-delivery unchanged; V3-plateau CHANGED (§3).

## 2. Construction

### 2.1 M9 — the elevation transfer in the contact mapping (`Coupler(mapping="layers", elevation=True)`)

`HostConfig.discrete_elevation(cells, ref)`: the elevation of each cell relative to the reference cell by the face
rule, summed along the path "down the reference COLUMN in y, then along the target ROW in x" (θ from
`slope_fields()`, the same fields the host's deck writes, sump cells zeroed as in the host). `host.psi_at(cells,
depths)`: each cell's pressure profile (all layers) linearly interpolated at the requested local depths, extrapolated
hydrostatically (slope 1 per metre of depth) beyond the outermost centres. `contacts()` then reads every far cell at
the fill layer's ELEVATION: local depth c_k + Δz_cell (+ the part's midpoint offset as in W4b-1b), and averages over
the far cells. With Δz = 0 the mapping is W4b-1b's, unchanged. The same transfer applies to the dry contact.

Why the row path: the ring cells are in the fill's row, so only that row's x-faces separate them from the sump
cell (0.01875 m for both ring cells at ±2 columns on the pad and FO hosts with the sump cell flat: 0.00625 across
the sump's own face + 0.0125 across the next); the y-direction enters only through the chain's own bed profile
(§2.2). The host's zeroed sump line makes its gravity field non-integrable around the line (the sump column is flat
along y in the subsurface while its neighbours fall 0.004 per row): E5a measures what that does, it does not hide
it.

### 2.2 M10 — the toe geometry and the receiving-boundary law (`chain(..., profile="discrete")`)

`HostConfig.discrete_surface_profile()`: the along-line surface elevations by the face rule down a REGULAR column
(the ring's y-slopes: catchment −0.02 …, toe −1.75 → 0.004 per row, 0.11875 at the toe; the pad strips' own
slopes), from z = H at row 0. The chain's segment beds: z_bed,j = z_j − D as before, now from the discrete profile
(identical to the continuous one to 1e-5 on the 0.02 rows; the toe row differs by 0.231). The FO outfall:
`FreeOutfall(z_out = z_toe − dz_top/2, L_end = dy)` — the toe row's top-cell centre, the ParFlow ponding datum;
K = K_f as before. The pad's Blocked end is unchanged. The continuous profile and the bed lip stay available as
`profile="continuous"` for the record's comparisons; no other outlet parameter changes.

### 2.3 M11 — the storage observation operator (driver, `fill_free_water(npz, rows)`)

Reference side, per fill column (x, y) and time: the water-table depth wt = the linear interpolation of p = 0
between the adjacent layer centres where the sign changes (deepest such pair); a saturated top cell extrapolates
hydrostatically (wt = depth_top − p_top, clipped at 0); an unsaturated column has no free water. Free water =
n_f,ref × dx·dy × (z_bot − wt)+ with z_bot = 0.3125, n_f,ref = S_drain/(N_cells·vol); summed over the CHAIN'S rows
0–18 and, separately, the toe row; the total θ-rise from the run's own t = 0 field over the same cells; fringe =
total − free. Network side: Σ_seg V_seg/S_drain (rows 0–18 by construction). Control volume: rows 0–18 on both
sides (the toe row is the outfall in the network; its free water is reported for the reference and not compared).
Baseline: the reference's own initial field; the network's empty chain.

### 2.4 M12 — controlled-head drain-downs (T2; the resolved deck natively + the coupled sidecar)

ONE new tagged deck knob, `PF_IC_PFB=<file>` with `PF_IC_LABEL=<label>` (tag `_ic<label>`, mirrored in
`run_feature_sweep.tag_for`, pinned in `test_sweep_tags`; both required together; absent = the deck unchanged): the
first phase's `ICPressure.Type = PFBFile` from the given field. Two fields, built from the F1 archive's t = 0 field
(the deck's own HydroStaticPatch, z_wt 0.35) with the 400 fill cells overwritten:

- **T2a "full":** the fill saturated to its surface: p_k = local depth of the layer centre (0.03125 … 0.28125) in
  rows 0–19 (label `full`).
- **T2b "low":** the fill's water table 0.25 m below its surface in every row: p_k = depth_k − 0.25 (only the bottom
  layer positive) (label `low`), i.e. 0.10–0.03 m BELOW the receiving level z_18 − 0.150 (row 0's lip depth is
  0.222; the toe row's own fill is at 0.25 too).

Forcing: rain rate 0 (`PF_RAIN_RATE=0`, `_rr0`), a 0.05 d null storm (`PF_STORM_DUR=0.05`, `_sd0.05`), a 1.0 d
recession (`PF_REC_DUR=1`, `_rd1`): 1.05 d of drain-down; fo6 geometry (`PF_TRENCH_W=0.3 PF_TRENCH_DEPTH=0.3
PF_FREE_OUTLET=1 PF_TOE_DROP=0.35`), clay, 48×20×16, ss20 (F1's lever), the summary npz with press/theta frames.
Matched network runs (`run_coupled(..., drain_down=V0)`): rain 0, t_end 1.05 d, recession chunks, the FO host at
its antecedent (`('hydrostatic', 0.35)`), the chain filled at t = 0 to V0 = V_max (T2a′) or to the level 0.25 m
below the surface, d = 0.05 → V0 = V_max/6 per segment (T2b′); Picard on; every diagnostic of §2.6.

### 2.5 M13 — the within-chunk feedback (`Coupler(picard=dict(max_iter=3, tol=0.02))`)

Per chunk, after the first sub-model advance and network solve (V_start → V_end under E⁽⁰⁾): for i = 1 … max_iter,
V_mid = ½(V_start + V_end⁽ⁱ⁻¹⁾); contacts at V_mid; ALL sub-models restored to their chunk-start states and
re-advanced; the network re-solved from V_start under E⁽ⁱ⁾; stop when max_k |E⁽ⁱ⁾ − E⁽ⁱ⁻¹⁾| ≤ tol · max(max_k |E⁽ⁱ⁾|,
10⁻⁶ m³/d). The LAST iterate's E is what the network used, what the host receives as sources and what the ledger
books, and the sub-models' states are the last advance's — conservative by construction. The availability
correction (flagged segments re-advanced under a flux wall) runs after the loop as in W4b-1. Diagnostics per chunk:
iterations, the final relative change, the change of E from the first iterate; `timing["picard"]`. The drain, the
rim, the spill, the return, the chunk rule: unchanged.

### 2.6 M14 — the convergence set and its reducer (`--gates W4b1c`)

Rungs V2, V2b, V3 (the W4b-1 boxes at DX 0.25, sumps, liner, velocities on), the layer mapping WITH the elevation
transfer, the discrete profile and lip, Picard on: levels **L1** (refine 1), **L2** (½), **L4** (¼), **L2p** (refine
0.45: the schedule-sensitivity probe at level 2), **L1s128** (the sub-model step cap halved), and **L1x** (L1
WITHOUT Picard: the mapping+lip change alone, for attribution). 18 coupled pairs, each with its matched featureless
control on the same schedule. Quantities (`Q`): V_storm_end, dS_network (end), exchange_wet storm / recession,
exchange_dry (total), pending, edge runoff (all lanes; the gap lane on the pad), and for V3 the delivery at rain-off,
the recession delivery (outlet_vol integrated) and the plateau (V/S_drain at 0.9 d). Everything archived per chunk as
in W4b-1b, plus the Picard diagnostics and the dry far field.

## 3. Gates (criteria fixed here; every number reported)

| Gate | Statement | Criterion |
|---|---|---|
| **E5a** (ParFlow, the sloping host's own convention) | The V2 host (pad, clay, sumps, liner; and the V3 FO host) initialized with p = c_k − wt_j − Δz_x(j, i), Δz_x the row's x-face-rule elevation from the sump column and wt_j the water-table depth that puts the REGULAR columns' y-faces at equilibrium (wt_0 = 0.325, + the y-face jumps down a regular column), run 0.05 d with no rain and `PrintVelocities` | max |v_x| over the band layers on the kernel/ring faces ≤ 1e-4 m/d; the ring cells' band pressures move ≤ 1 mm over 0.05 d. The sump COLUMN's y-face velocities are reported (the non-integrable line), not gated |
| **E5b** (the mapping on that state) | The coupler's contacts on the E5a end field (read from the pfb) with the half-full chain whose level equals the host's table at the sump column, 60 chunks of fixed boundaries | \|Ew\|, \|Ed\| ≤ 1e-3 m³/d summed over the chain (E1's standard); the synthetic sloping test (now with the discrete Δz) passes and the review's manufactured field passes (its two ring offsets average to the discrete value) |
| **E1–E4** | unchanged, must still pass with `elevation=True` (Δz = 0 on the flat host) | as registered in W4b-1b |
| **T1** (archive consistency, seen at registration) | The discrete profile's row-to-row drops equal the F1 field's hydrostatic pressure rises at 2.1 d in every fill layer | 0.0040 on rows 0–18 and 0.11875 at 18 → 19 to 1e-4 m — a consistency check of the construction, not a prediction |
| **T2a** (controlled heads: full fill) | Resolved: after the fast drain the fill's free water (rows 0–18, §2.3) settles at the level of the lip | free water at 0.15, 0.5, 1.05 d each within **0.380 ± 0.03 S_drain** minus the wall's loss, i.e. the registered comparison is against the matched T2a′ network run: \|free_ref(t) − V_net(t)/S_drain\| ≤ 0.05 S_drain at t = 0.15, 0.5, 1.05 d; and the resolved water table at 1.05 d within ± 0.02 m of z_18 − 0.150 (the row-mean elevation) |
| **T2b** (controlled heads: below the lip) | No toe delivery below the receiving level | resolved CQ across the 18 → 19 face ≤ 0.01 S_drain over 1.05 d; the network's Q_outlet = 0; \|ΔS_free,ref − ΔV_net\| ≤ 0.03 S_drain at 1.05 d (the wall on controlled heads, both sides losing to the antecedent clay) |
| **P1** (mechanics of the feedback) | On the synthetic hydrostatic host (no host dynamics), the chain at 0.8 V_max over a table 0.10 m below its level, 0.05 d at chunks 1/288, 1/576, 1/1152 | the ledger closes (\|resid\| ≤ 1e-9 of the volume moved); the fixed point holds at the accepted chunk (recomputing E at the final V_mid changes it by ≤ tol); Picard's d2/d1 on ΔV < the no-Picard d2/d1 AND Picard's d1 < the no-Picard d1 |
| **C1′** (convergence, absolute) | For each rung and quantity q: d1 = \|q(L1) − q(L2)\|, d2 = \|q(L2) − q(L4)\|, noise = \|q(L2) − q(L2p)\|, cap = \|q(L1s128) − q(L1)\|; tol_eff(q) = max(tol_sci(q), 2·noise) | PASS(q) ⇔ d2 ≤ tol_eff AND (d2 ≤ 0.6·d1 OR d1 ≤ tol_eff) AND cap ≤ tol_eff. tol_sci: storage-type quantities (V_storm_end, dS_network, pending, exchange wet/dry, plateau) 0.01·V_max,chain (V2/V2b 2.1 L, V3 1.08 L); edge runoff 0.1 × the rung's validation-band width (V2 4.2 L; V2b 1.0 L; V3: 0.1 × the reference's phase delivery: 0.278 m³ storm, 0.0054 m³ recession). A rung passes C1′ when every quantity passes. No floor other than tol_sci; noise is measured, not assumed |
| **V2 / V2b / V3-delivery** (validation, CONDITIONAL on that rung's C1′) | read at L4 with L2 beside it | the unchanged bands: ΔQ_gap ∈ [0.189, 0.231] m³; arrest ∈ [0.157, 0.167] m³; CQ ∈ [2.27, 3.40] m³ |
| **V3-plateau** (validation, CHANGED observable; conditional on V3's C1′ and on T2a) | the vessel's V/S_drain (rows 0–18) at 0.9 d against the reference's free water by the §2.3 operator | **[0.332, 0.432]** (0.382 ± 0.05). The W4b-1 band [0.59, 0.89] on the total θ-rise is reported as NOT APPLICABLE to a vessel without a fringe; the reference's total 0.690 and fringe 0.308 are shown beside the result as the known unrepresented store |
| **C3′** (optional diagnostic, if ≤ 1 h remains) | one recession chunk of V2 L1 rerun from its archived chunk-start pressure with dense dumps (every internal step), the column balance integrated over the dense faces | reported: the dense residual/gross of the lower column vs the chunk-end trapezoid's; no pass/fail |

## 4. What is built (TDD; the mock tests without ParFlow)

M9 `discrete_elevation`, `psi_at`, `elevation=True` (+ E5b synthetic tests, the manufactured field, Δz = 0
identity); M10 `discrete_surface_profile`, `profile=` in `chain()` and `reference.build_fo_network` (+ T1 test
against the face rule and a pinned 0.11875, the lip 0.150 below row 18); M11 `fill_free_water` (+ a test on a
synthetic hydrostatic column: interpolation exact, top saturated, unsaturated column); M12 the deck knob + mirror +
pin test, the IC builder, `drain_down=` in `run_coupled`; M13 `picard=` (+ P1); M14 `--gates W4b1c` with
`evaluate_c1c` (+ a synthetic test: a quantity within tol passes without a trend, one above tol with d2 > 0.6 d1
fails, the noise term widens tol_eff, the cap check binds), `W4b1c_<rung>.json` per rung, archive-rebuilt summaries.

## 5. Order, cost, stop rules

1. This file committed. 2. M9–M13 with their mock tests; E1–E4, P1, T1 in the suite. **Stop** if E5b's synthetic
tests or P1 fail: report, no ParFlow. 3. E5a (two short ParFlow runs, seconds); **stop** if it fails (the transfer
rule is then not the host's: report the measured residual, do not proceed to the set). 4. T2a/T2b resolved runs
(background, ≈ 10 min) and T2a′/T2b′ (≈ 5 min). If T2a fails, the V3-plateau target is NOT read as validation
(reported as diagnostic); if T2b fails, the lip law is reported as falsified and the set still runs (its C1′ stands on
its own). 5. The convergence set, three rungs in parallel (≈ 40 min wall), then `evaluate_c1c`. 6. Validation
readings where licensed; the rest reported as diagnostics. 7. C3′ if budget. 8. Record
`validation/sanity/W4b-1c_contact_elevation_toe_feedback__2026-09-29.md`, plan §12 row, memory, commit.

## 6. Out of scope, stated

The capture cap (an intake-law change; its own registration); the sub-model's rain-fed vertical input (W4b-1d);
the fill retention curve (W5; the fringe is reported, not represented); F1's CQ cadence rerun; the pad's interval face
accounting beyond C3′; any retuning.

## 7. Deviations (logged as they happen, before the affected gate is evaluated)

(none yet)
