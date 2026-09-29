# W4b-1b — exchange mapping and storage contract (a DIAGNOSTIC package, not a validation) — PRE-REGISTRATION (2026-09-29)

**Parent:** W4b-1 record `validation/sanity/W4b_coupled_ladder__2026-09-28.md` §10 (Codex review 2026-09-29, six
findings accepted) and §11 (the proposal Arik approved 2026-09-29: "approved, pre-register W4b-1b and proceed").
**Status:** FINAL, committed before any run. **Runs on:** this Mac, native ParFlow v3.15.0, serial.
**Record:** `validation/sanity/W4b-1b_exchange_mapping__2026-09-29.md`. **Reviewer:** Codex on the record.
**What it is not:** no banked target is re-scored, no recorded W4b-1 rung is re-run as validation, no empirical
choice (R_out, ring, N, d_s, the chunk rule) is retuned. Its output is (1) a wall mapping that preserves
hydrostatic equilibrium, with tests; (2) converged chunk budgets and per-contact accounts on V2, V2b, V3 under
that mapping; (3) the resolved fill's storage observable through a long recession, and a decided storage contract
— the three things the review names before the ladder's next gate can be a validation (W4b-1c).

## 1. Questions

1. Does a wall mapping that compares the fill and the host over the SAME layers with the SAME weights (a) exchange
   nothing in hydrostatic equilibrium, at any fill level, (b) drive a flux of the right sign for a level difference,
   (c) reproduce the analytic radial conductance at steady state — by construction, before any coupled run?
2. Under that mapping, are the coupled budgets (network storage, submerged/dry exchange, pending capture, edge
   runoff) first-order convergent in the chunk length and insensitive to the sub-model's own step cap; how much of
   W4b-1's storm-phase loam leak and recession clay leak survives; and what do the per-contact accounts and the
   sump column's face-flux balance say about the pathway (drain provenance, re-emergence, local drying)?
3. In the resolved fo6, what is the fill's retained water through a 1.5 d recession — where in the fill, at what
   pressure, saturated or not, and fed by the matrix or not — so the vessel's storage contract (drainable-only vs
   drainable + retained) can be decided from fields, not from a mean?

## 2. Construction

### 2.1 The mapping (candidate A, the consistent reduction; plan §3.3 amendment if it passes §3)

Per segment (channel: fill depth D, width w, bed at depth z_b below the local surface; the host's band layers
K_b = layers whose centres c_k lie in (t_top, z_b], thickness t_k), with fill water depth d = V / (n_f w L) and the
fill's free surface at depth z_f = z_b − d:

- submerged thickness of layer k: s_k = clip((c_k + t_k/2) − z_f, 0, t_k); dry thickness u_k = t_k − s_k;
- fill pressure at the layer centre: p_k = c_k − z_f (hydrostatic in the fill; negative for a layer whose centre
  is above z_f but whose lower part is submerged — its weight s_k is then small);
- host ring pressure at the layer centre: ψ_k = the mean over the segment's ring cells of the host's pressure in
  layer k (the ring = the columns one cell beyond the kernel, as in W4b-1; the far-field OPTION table is unchanged);
- **submerged contact:** wall `head` h_w = Σ s_k p_k / Σ s_k; far field ψ_far,wet = Σ s_k ψ_k / Σ s_k; wall area
  (2 d + w) L as in W4b-1 (the bed included); `noflow` when Σ s_k = 0;
- **dry contact:** far field ψ_far,dry = Σ u_k ψ_k / Σ u_k; wall `seepage` at h_ae,f = −0.069 m; area 2 (D − d) L;
  `noflow` when Σ u_k = 0;
- **placement in the host:** the submerged contact's exchange enters the kernel columns' layers with weights s_k,
  the dry contact's with weights u_k (a per-layer source field; W4b-1 spread the sum uniformly over the band).

Why it preserves equilibrium: with a common water table (z_f = the host's) the host is hydrostatic, ψ_k = c_k − z_f
= p_k for every layer, so the two weighted means coincide for any weights and the submerged head boundary sees no
gradient; the dry contact sees the mean of the layers above the table, which lies below h_ae,f unless the dry
band is thinner than ≈ 7 cm (then the fringe drips, which is the entry gate's registered physics). What W4b-1 did
instead: h_w = D/2 (a side-wall mean over the whole fill) against the host's mean over the fixed band 0.094–0.594 m
(0.344 m), and both sub-models read that fixed band whatever the fill level — the two means differ by 1.9 cm at
full and by tens of cm at half full (§10 finding 1).

Candidate B (fallback, registered but not built unless A fails §3): one radial sub-model per band layer with the
layer's own p_k / ψ_k (depth-resolved contacts).

Everything else as W4b-1: the chain, N 96, R_out 0.5, the ring, the entry gate's h_ae,f, the exchange correction,
the rim/spill/return rules of prereg §7-1/§7-4, the pond-only drain, the adaptive chunk with the 5 % margin.

### 2.2 The convergence set (question 2)

V2 (pad clay), V2b (pad loam), V3 (fo6 clay), each as coupled + matched control (`drive_schedule` on the coupled
run's boundaries): chunk level 1 = W4b-1's nominal (5 min raining / 30 min dry, adaptive ratio 0.3), level ½ (both
halved), level ¼ (both quartered); plus one run per rung at level 1 with the sub-model's step cap at 1/128 of the
chunk instead of 1/64. 12 coupled + 12 controls. The host writes `Solver.PrintVelocities` every chunk; the driver
builds the finite-volume balance of each sump top cell and of the column beneath it from the face velocities at the
chunk ends (trapezoid over chunk ends — an approximation of the same kind as the references' Manning meter; its
residual against the storage change + the known sink + the known source is reported, not assumed zero).

### 2.3 The resolved fo6 with a long recession (question 3)

The original deck `parflow/cases/feature_trench_tiltedv.py`, natively on this Mac, the fo6 construction verbatim
(`PF_SCENARIOS=clay PF_TRENCH_W=0.3 PF_TRENCH_DEPTH=0.3 PF_FREE_OUTLET=1 PF_TOE_DROP=0.35 PF_STORM_DUR=0.6`, ss5)
with ONE new tagged knob `PF_REC_DUR=1.5` (the recession length; default absent = the deck's registered 0.30 d, so
every banked tag is byte-identical; tagged `_rd1.5`). The summary npz keeps the per-frame pressure and theta fields
(the deck already does). Analysis per frame over the fill cells: the fraction of fill cells at ψ ≥ 0, the θ-rise
split into the part in cells at ψ ≥ 0 (saturated) and ψ < 0 (retained under suction), the mean and the profile of ψ
along the fill and by row, the toe row's fill separately, and the matrix supply = ΔW_fill − (the toe delivery) per
interval. B0a's builder equivalence (−0.02 %) is the check that this deck on this Mac is the banked one: the first
0.9 d of the long run must reproduce fo6's banked CQ 2.838 within 0.5 % and its vessel series within 2 %.

## 3. Gates (criteria fixed here; every number reported)

| Gate | Test / run | Criterion | Prediction |
|---|---|---|---|
| **E1 equilibrium** (no ParFlow; the xfail-strict test of W4b-1 §10 plus new cases) | a flat hydrostatic loam host, the pad chain: (i) full under a surface water table; (ii) half full, table at the fill's level; (iii) quarter full, table at its level; (iv) the FO chain (D 0.3) half full | Σ\|E_wet\| and Σ\|E_dry\| ≤ 1e-3 m³/d on the chain in each case (W4b-1's mapping: 0.175 / 0.78 / 0.52) | passes by construction |
| **E2 sign** | half full, table 5 cm below the fill's level; 5 cm above | E_wet > 0 (loss) / E_wet < 0 (gain), \|E_wet\| within a factor 2 of 2πK Δψ/ln(R/r_eq) × L over the submerged layers after 20 chunks of fixed boundary | as stated |
| **E3 magnitude** | full fill, table 5 cm below the surface, boundaries held 200 chunks | the steady wall flux within 5 % of the analytic annulus conductance 2πK_s Δψ/ln(R_out/r_eq) per metre (loam K_s 0.25) | within 5 % (the sub-model is a Kirchhoff-exact radial scheme) |
| **E4 placement** | the per-layer source field | Σ over layers = the contact's rate to 1e-12; a submerged contact puts nothing above z_f, a dry contact nothing below | passes by construction |
| **C1 convergence** (per rung, per quantity q ∈ {network storage at 0.6 and 0.9 d, cumulative submerged exchange, cumulative dry exchange, pending at 0.9 d, edge runoff at 0.9 d}) | levels 1, ½, ¼ | \|q_¼ − q_½\| ≤ 0.6 \|q_½ − q_1\| for every q (first order; the 0.6 allows the W3 halving test's 0.25–0.65 band), and the sub-model-cap run moves every q by less than \|q_½ − q_1\| | first order on all; V2b's exchange the slowest |
| **C2 what survives** (informative) | level ¼ vs W4b-1's primaries | reported: the storm-phase net wall exchange (W4b-1: V2 +0.015, V2b +0.078 m³), the recession net (V2 +0.052, V2b +0.044), the arrest at rain-off and at 0.9 d, the end fill | V2b's storm leak reverses to a net gain of 0.02–0.05 m³ (the dry-wall leg without the built-in offset), its arrest at rain-off 0.80–0.95 S_drain; V2's recession leak halves (0.02–0.03) and does not vanish if the local drying is real; the end fills ≥ 0.93 |
| **C3 face-flux balance** (per sump column, lined and unlined, level 1) | top cell: rain − sink − pond change vs the liner face; column: liner face + four lateral faces + the kernel source vs the storage change | residual ≤ 5 % of the column's gross throughput on the trapezoid meter; the liner face's cumulative flux reported (drain provenance) | the liner passes < 1 % of the drain; the lateral faces carry the injected wall water outward and upward; the unlined column's top face carries < 0.01 m³ |
| **F1 fo6 long recession** | §2.3 | the first 0.9 d reproduces the banked fo6 (CQ within 0.5 %, vessel within 2 %); the run completes 2.1 d; the split of the fill's retained θ-rise into ψ ≥ 0 and ψ < 0 parts at 0.9, 1.2, 1.5, 2.1 d reported with the matrix supply | the retained 74 % at 0.9 d splits ≈ 20 % saturated (the toe row and the fill's lowest cells) / 80 % under suction with mean ψ ≈ −0.06 m, and decays to 40–55 % by 2.1 d as the matrix drains toward the toe — capillary retention with a slow matrix supply; if instead the retained part stays ≥ 70 % at ψ ≥ 0, the plateau is a saturated pocket held by the mound and the vessel needs a different contract |

**Package PASS** = E1–E4 pass (else candidate B is built and the package re-registered), C1 first-order on every
quantity, C3 residual ≤ 5 %, F1 complete and reproduced. C2 is informative. A C1 miss is a construction finding
(the coupling, not the physics) and stops the package for a registered fix; F1's reading decides the storage
contract, written into the record as one of the two registered readings before W4b-1c is drafted.

## 4. What is built (TDD; mock tests without ParFlow)

- **M6 mapping:** `Coupler(mapping="layers")` (default stays W4b-1's `"band"` so the recorded runs remain
  reproducible): per-contact heads, far fields and weights per §2.1; `host.psi_layers(cells)` (the ring's pressure
  per band layer); a per-layer source field to the host (`ParFlowHost.run_chunk` accepts (nz, ny, nx) m³/d);
  archived per segment and chunk: the two far fields, s_k / u_k sums, the heads. Tests E1–E4.
- **M7 diagnostics:** `HostConfig(velocities=True)` → `Solver.PrintVelocities`, `read_frame` returns the face
  velocities, `column_balance(rows)` builds C3; `Coupler(submodel_dt_frac=...)`.
- **M8 deck knob:** `PF_REC_DUR` in `feature_trench_tiltedv.py` (tagged `_rd<v>`), a test in `test_sweep_tags.py`.
- **Driver:** `w4b_ladder.py --gates W4b1b` runs the 24 runs into `~/parflow-runs/w4b1b/` and the F1 analysis
  reads the deck's summary npz.

## 5. Order, cost, stop rules

M6 + E1–E4 → commit → M7/M8 → commit → the convergence set (≈ 24 runs: 6 at level 1 ≈ 2 min each, 6 at level ½ ≈
4 min, 6 at level ¼ ≈ 8 min, 6 at the sub-model cap ≈ 3 min ≈ 1.7 h serial, run three rungs in parallel) → F1
(the deck at 48 × 20 × 16 for 2.1 d ≈ 5 min) → record → Codex → Arik → W4b-1c (the validation re-registration with
the unchanged targets). Stop rules: a run beyond 3× its prediction is a cost finding; a sub-model collapse or a
stalled chunk stops the rung (the crash dump is the evidence); an E-gate failure stops the package before any
coupled run.

## 6. Deviations (logged as they happen, before the affected gate is evaluated)

1. **2026-09-29, at E1 before any coupled run: the dry contact and the fill's own capillary fringe.** §2.1 put every
   band layer above the fill's free surface under the dry contact (seepage at h_ae,f). E1's half-full pad case then
   gave −0.147 m³/d on the dry contact in a hydrostatic host: the layers within 6.9 cm above the fill's level have
   host pressures above h_ae,f, so the seepage gate opened — but the FILL there is not dry: it is the sand's own
   capillary fringe (S ≥ 0.8 within 1/α_f of its water table), saturated fill at hydrostatic pressure p_k > h_ae,f
   and in pressure continuity with the soil. Construction as built: the wet (head) contact covers the layers with
   p_k ≥ h_ae,f (the submerged part plus the fringe, with the same s_k weights measured from z_f + h_ae,f), the dry
   (seepage) contact the layers above it, and the wet wall area follows (2 (d − h_ae,f) + w) L capped at the full
   wall. In equilibrium every dry layer then has ψ_k = p_k < h_ae,f, so the gate is closed by construction; the
   submerged+fringe contact has ψ_k = p_k, so its head boundary sees no gradient. For a layer that the fringe's top
   cuts, each part is read at its own midpoint with the hydrostatic offset from the layer centre on both sides
   (the layer-centre value alone left −0.006 m³/d on the FO chain's dry sliver, whose centre lies inside the
   fringe): exact in equilibrium, a within-layer hydrostatic approximation in transients. E1 is read after 60 chunks of
   fixed boundaries: the test fills the trench instantly while the sub-models start from the whole band's mean (a
   coupled run starts with an empty fill, where the two coincide), and the dry model's relaxation from that state
   is the transient E1 must not count (measured: the dry contact's drip decays from −0.12 m³/d to exactly 0 by
   chunk 39 in loam, from −0.042 to 0 by chunk 29 in clay; the wet contact is 0 from the first chunk).
2. **2026-09-29, at F1's evaluation (logged with it, not before it): the lever and the CQ check's cadence.** §2.3 said
   "ss5": the recession at ss5 stalled at 0.0024 d on three consecutive code-8 failures (the decks' first lever fails
   on this box, as B0b found for every 0.25 m storm), so F1 ran at ss20 — the banked fo6 realization's own lever (FO
   record: the summary npz holds the ss20 rerun). §2.3's "CQ 2.838 within 0.5 %" was written without noticing that
   the deck keeps 40 recession frames whatever the recession's length: at 1.5 d the frames are 0.0375 d apart against
   the banked 0.0075 d, and the CQ meter (a trapezoid of `vely` over frames) integrates the 7.5 → 0.5 m³/d drain-down
   on one coarse interval (+3.0 % at 0.9 d; the storm-phase value on the banked cadence is +0.85 %). The CQ criterion
   is reported as FAILED on that account; the vessel criterion (the observable the plateau target is made of) passes
   at ≤ 0.7 pp, and the field observables F1 exists for do not depend on the CQ meter. A cleaner F1 would set
   `PF_STORM_FROM` to reuse the banked storm and run the recession with 200 frames; not repeated here (it changes no
   reading of the fields).
3. **2026-09-29, at C3's first evaluation (V3 level 1): the sump top cell's overland inflow is not a face flux ParFlow
   writes.** §2.2 balanced the top cell as rain − sink − pond change against the liner face. The pit's intake is
   overwhelmingly the SHEET FLOW arriving from the flanking cells over the surface (V3 level 1: 2.487 m³ of the
   2.768 m³ the sinks removed; the cells' own rain is 0.285), and ParFlow's velocity files carry only subsurface
   faces. So the top cell's residual IS that overland intake (inferred, to the µL, when the liner passes nothing);
   it is reported as such, not as a closure. C3's criterion (residual ≤ 5 % of gross) applies to the COLUMN below the
   liner, whose every term is measured (four lateral faces, the liner face, the bottom, the kernel source, the
   storage): V3 level 1 closes at −0.0001 m³ on 0.0106 of storage change and 0.045 of lateral throughput. The drain
   provenance question is answered by the liner face directly (its cumulative flux) and by the column's balance.
4. **2026-09-29, from the Codex review of the record (`W4b-1b_critical_review__2026-09-29.md`, eight findings, all
   reproduced and accepted — record §8):** (i) the E-gates flattened the terrain (`sx = sy = 0`); under the
   terrain-following grid the ring columns stand 0.019–0.031 m above the axis column, and the mapping compares
   LOCAL-depth layers, so a common water-table elevation reads as a drier ring: +0.156 m³/d on the half-full loam
   chain — the elevation transfer was never in §2.1 and is a mapping defect (a sloping-host equilibrium test is now in
   the suite, xfail-strict, as the "band" test was); (ii) the dry contact's far field, the s/u sums and the archived
   summaries' `seg_psi_far_dry` were never written by the driver (fixed; the 13 runs' dry far fields are not
   recoverable); (iii) `evaluate_c1` applied an unregistered 1e-4 relative floor and ignored the sub-model-cap
   check in `pass_` (both fixed; the record's C1 table re-read without the floor); (iv) §3's F1 acceptance said
   "CQ within 0.5 %" of a series whose recession cadence is 5× the run's, and the CQ meter is an internal face
   (§2.3's control volume for the toe delivery is not the whole fill's boundary). None of these changes the
   package's FAIL; they change what §7 of the record may conclude from it.
 The fringe water is not in the vessel's V (a drainable store) — the
   storage-contract question of §2.3 in another guise; noted, not changed here.
