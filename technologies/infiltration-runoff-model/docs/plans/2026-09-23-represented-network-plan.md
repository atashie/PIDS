# Represented PIDS Network on a Coarse Richards Host — PLAN (2026-09-23, rev. 3)

**Status:** rev. 3 ACCEPTED by Arik for execution (2026-09-23, "proceed"): one work package at a time
with review between packages (§12). Codex adversarial review is still owed, at the G0 gate at the
latest. Nothing here has run except W0's host-side extraction/profile tests. Supersedes the
convergence-reach plan (`2026-07-09-nested-convergence-reach-pids-features.md`) as the forward path
and executes Phase D of the two-tier roadmap (`2026-07-02-two-tier-feature-roadmap.md`), which was
planned but never built.

**Authors:** Claude (Fable 5.1) with Arik Tashie. Rev. 1 was reviewed by an independent Opus 5.5
session (six ranked findings + smaller items); dispositions in §10. Rev. 2 was reviewed by the same
session (§11; all items accepted into rev. 3), which executes the plan from W0 on.

**Rev. 2 changelog:** (1) surface intake is no longer a pre-declared boundary sink; the channel
footprint is carved into the host terrain as an intake sump drained by the sidecar, so capture happens
inside the host's own routing (Opus #1). (2) The graded surface skin on ParFlow at acre scale is an
UNTESTED assumption and becomes gate G0, run before any network code, with a surface-skin closure
registered as the alternative (Opus #2). (3) The soil→feature leg gets a capillary-barrier entry gate
(Opus #3). (4) The invented clock-relaxation rule is dropped; a 1-D radial Richards sub-model per
segment is the primary exchange engine candidate, the validated clock the cross-check; a two-storm
rung is added (Opus #4). (5) W0 regenerates and archives the reference time series on the WSL machine;
standalone tolerances tightened to ±10 % (Opus #5). (6) The "~24 pp operator-split gap" is dropped from
the host argument (Opus #6). Smaller items (W3 at the acre grid, unverified ParFlow keys, effort floor,
§9 answers) folded in.

**Rev. 3 changelog (2026-09-23; §11 dispositioned, all ACCEPTED):** (1) host DX is set by network
density — 1 m only for sparse networks, DX ≈ trench width at patent spacing; G0 gets a 0.25 m rung and
W5 is restated in dense mode (R3-1). (2) Sump capacity vs chunk length gets a criterion and an
inflow-aware drain rule (R3-2). (3) The two wall-exchange legs below the water level are separated:
fill→soil is the clock/sub-model, soil→fill the gated conductance (R3-3). (4) G0 = three vertical rungs
with monotone-decreasing increments, explicit dz profiles (`g0_profiles.py`, deck knob `PF_DZ_PROFILE`),
and a sand-intense cell. (5) W5's runtime target is a multiple of G0's measurement. (6) V8 is trench-only
by construction. (7) Restart dt carried across chunks. (8) Sub-model ΔS diagnostic. (9) §9 answered.
(10) W0 restated: the reference summaries already hold the fields; W0 EXTRACTS the series with the
record's own meters (`extract_reference_series.py`) and reruns a deck only where a summary is missing.
(11) §12 execution log added.

---

## 0. TL;DR

Every solver failure in the record, in both engines, came from one modeling choice: putting the
coarse-sand fill inside the 3-D Richards grid as a van Genuchten porous medium and resolving it. The
July 2 reassessment already concluded "represent, don't resolve" and that the feature interior needs
about three numbers (storage, interface conductance, conveyance capacity), not a PDE. This plan builds
that representation:

1. A **1-D feature network** (channels, tunnels, outlets) carried as explicit stored-volume state,
   with head-driven saturated Darcy flow along the fill. No fill material in the 3-D grid.
2. **Wall exchange** through a per-segment 1-D radial Richards sub-model (primary candidate) or the
   validated a-priori sorptive clock (cross-check), with a capillary-barrier entry gate on soil→fill flow.
3. A **two-way surface link** built from topography: each channel footprint is a shallow lined sump in
   the host terrain; the host's own overland routing fills it, the sidecar drains it into the network,
   and a full or outlet-limited network returns water to the sump, which overtops.
4. A **coarse ParFlow host** (DX = 1 m for sparse networks, DX ≈ trench width at patent spacing —
   §3.1; vertical skin per gate G0) coupled sequentially through
   chunked restarts and per-cell forcing files. Barriers as native flow-barrier faces.
5. A **blind validation ladder** against numbers already banked in `validation/sanity/`, preceded by
   regeneration of the reference time series that live only on the WSL machine.

The first thing that runs is G0: can ParFlow carry a converged Hortonian partition on dry clay, loam
and sand at a quarter acre, at 1 m and 0.25 m cells, across three vertical rungs? Everything else
waits on that answer.

---

## 1. What the record established (binding inputs to this plan)

| Finding | Record | Consequence here |
|---|---|---|
| In-house resolved fill collapses (dt ≈ 5e-8 d) at 2 and 6 cells across, graded edge, capped K | `W0_derisk__2026-06-30.md` | No resolved features in any grid except calibration cells |
| ParFlow resolves 5,838× contrast only with analytic Jacobian + tol 1e-6 + a per-case substep/SMG ladder; some cells stall at every rung | E1/E2, B′, FO-SS, RC records | Resolved runs are references, not a production vehicle |
| Unit-cell delta is Ks-independent 5.8×→58,000× in a closed box (storage identity −41.1 pp/m) | `feature_probes_E1E2_porosity__2026-07-02.md` | Storage is a volume; fill conductivity does not enter that regime |
| Conveyance regime is outlet-controlled and Ks-dependent (CQ 0.038→3.087 m³ over 8.64→8640 m/d) | `a2_conveyance_battery__2026-07-05.md` | Along-fill flow must be Darcy in fill Ks with an explicit outlet |
| Dead-flat channel with an open end delivers 12.6× storage (mound-driven); one row of clay kills delivery 500× | `fo_shallow_trench_spike__2026-07-07.md` §5 | Head-driven, not kinematic; connectivity is binary |
| Natural daylighting: intake over the upper 2.8 m, exfiltration to the surface over the last metre | same, §4 | Network needs a feature→surface return path |
| Drywell keeps +30–53 % more water than a free outlet; clay dry vs wet +23–25 %; loam near-null | `coupled_recharge_dry_wet__2026-07-08.md` | Exfiltration is soil-capacity-controlled; the soil side must see host suction |
| Storage rule breaks in loam by −23 % (matrix wicks into the fill sideways); storm 2 delivers +22 % vs storm 1 on an open trench; blocked trench refills 1.7 % | `bprime_pad_batteries__2026-07-07.md` R1, R2 | Soil→fill leg is load-bearing; a two-storm rung is required |
| A-priori sorptive intake closure matches resolved references 0.14–4.1 % from gravel to tight clay at ψᵢ = −1 m, single wetting; drain leg semi-empirical (≤ 13–15 %); clay excluded at ψᵢ = −1 m | `pids_features_phase3__2026-06-10.md` | Clock is a validated cross-check, not a multi-storm production law |
| Hortonian partition converged only with a graded vertical skin (2 mm top, several coarsening cells) — **in the in-house FEM engine, on a unit cell** | `overland_partition_bug_investigation__2026-06-24.md` §26 | Not evidence for ParFlow; see G0 |
| ParFlow thin-cell record: 18 mm top cell stalls at PFMG ss5/ss20 in a 3×4 m box; all-SMG baseline stalls at 26 frames; the reach at 1 m / 18 mm top was still climbing (runoff 0.44→0.59) | E2 record §6; `reach_first_matrix_diagnosis__2026-07-10.md` | The ParFlow skin is untested; gate G0 |
| ParFlow horizontal grid is uniform; local refinement impossible | `_feature_gridcost.md` | Irrelevant once fill leaves the grid |
| Reference outputs (4-D summary npz per run) live only in the gitignored WSL run directories | reach diagnosis "SESSION STATE" | W0 extracts the 1-D series from those summaries with the record's own meters and archives them; a deck is rerun only where a summary is missing |

---

## 2. Decisions this plan asks Arik to make

1. **Host engine = ParFlow with a restart-based sidecar**, gated by G0 (§5) and the W3 mechanics
   spike. Alternatives and why they are not first:
   - *In-house DOLFINx engine.* Serial direct-solve only; no specific storage; no relative-permeability
     upwinding; 3-D outlet integral serial-only; its June 28 "channel intercept" sat inside the blocked
     `[ψ, H_f]` Newton that the July 2 reassessment retired. Its closures are reused as Python; the
     engine is not.
   - *MODFLOW 6 + FloPy.* Multi-aquifer well, drain, water-mover, and horizontal-flow-barrier packages
     plus an in-process API map cleanly onto this architecture; 6.5+ adds channel/overland models
     (maturity to verify). Its unsaturated package is kinematic (no capillary gradient), a third pivot has
     a real cost, and no reference case lives there. Documented fallback if G0 or W3 fails.
2. **Carve channel footprints into the host terrain** as shallow lined sumps (§3.4). This changes the
   host DEM per design; baselines run on the uncarved DEM.
3. **Retire the convergence-reach resolved-feature experiment** as a forward path; its deck and ledger
   stay as tooling.
4. **Adopt the network + closures as engine-agnostic Python** (numpy/scipy) so the host decision is
   reversible.
5. **Register the surface-skin closure alternative now** (Green-Ampt with redistribution, or fine 1-D
   columns feeding the top cell) so a G0 failure has a pre-declared exit.

---

## 3. Architecture

### 3.1 Host (ParFlow, coarse)

- Domain: terrain-following grid, NZ = 24. **DX = DY is set by network density (rev. 3, R3-1):** 1 m
  where channel spacing ≥ ~3 DX (sparse networks); DX ≈ trench width (0.25–0.3 m) at patent spacing
  (0.3 m channels every 0.9–1.5 m), where nearly every 1 m column would contain a channel and the sump
  scheme would line and roughen most of the surface, erasing the host partition. Dense mode is
  ~16.6 k columns per quarter acre, ~65 k per acre, ~1.6 M cells at NZ = 24 — still no fill in the
  grid. Validation cells (V2–V5, V8) run at DX = w = 0.25 m; if a coarser host is ever used there, a
  fractional-coverage correction f_c = w/DX on direct rain into the sump must be stated.
  Vertical package per G0: candidate A = graded skin (~2 mm top cell, geometric growth); candidate B =
  coarse top (~50 mm) + sidecar surface-skin closure.
- Physics: mixed-form Richards + **kinematic** overland (`OverlandFlow`, cell-centred slopes — the routing
  G0 validated and every record metered with `overlandsum`; sumps are kinematic pits and overtopping is the
  sidecar's spill rule, §3.4 — **rev. 3.1, 2026-09-25, Arik's decision on the W3 keys finding**; `OverlandDiffusive`
  + a perimeter berm + a reconstructed perimeter meter is the registered fallback if the spill lag shows in V5),
  van Genuchten soils, `SpecificStorage` 1e-6, analytic Jacobian,
  `ResidualTol` 1e-6, PFMG with SMG as the registered lever. Spatially variable Manning roughness
  (PFB) with a high value on sump cells (§3.4). Bentonite barriers as `FBz`/`FBx` face multipliers.
- The host carries: surface partition, redistribution, mounding under tunnels, lateral saturated flow,
  deep recharge, gradient outflow.

### 3.2 Feature network (1-D, explicit state)

Segments i = 1..N (channel reaches of length L, width w, depth D, fill porosity n_f, fill Ks K_f;
tunnels of radius r_t, depth D_t). State = stored volume V_i, equivalently the free-surface level
h_i = z_bed,i + V_i / (n_f · A_plan,i), capped at V_max,i.

Along-network flow, head-driven and saturated in the fill:

    Q_ij = K_f · A_w,ij · (h_i − h_j) / L_ij,   A_w,ij = w · min(h_up − z_bed,up, D)   (upwind wetted area)

Outlets: (a) free outfall at an open end, Q_out = K_f · A_w · (h_end − z_outfall)/L_end when
h_end > z_outfall; (b) return to the surface sump (§3.4); (c) basal permeable layer as host exchange.
Kinematic (bed-slope) flow is not used: fo7 delivered 12.6× storage on a dead-flat channel.

Small graph ODE, backward Euler, Newton on h, sub-cycled inside each host chunk. The stiff fill
dynamics live entirely here.

### 3.3 Wall exchange (per segment)

Two candidate engines, decided in W2 (Opus #4; both kept until the two-storm rung discriminates):

**Primary candidate — 1-D radial Richards sub-model per segment.** A fine radial (or planar for a
wide trench wall) Richards column from the wall at r_w to R_out = the kernel radius, with its far-field
boundary slaved to the host pressure in the kernel cells and its wall boundary set by the segment
state. The host owns all storage: only the wall flux is booked into the host (as a kernel-distributed
source/sink), never the far-field flux. This handles intake into dry clay, the drain leg, re-drying and
multi-storm behaviour with no added rules, and V7 becomes its own reference. It is not the retracted M4
dual-scale construction (a fixed shell with a hidden accumulator); here no water is stored outside the
host. Cost: ~3,400 segments per acre × a 30–60-node tridiagonal Newton per chunk — negligible.
Per-chunk diagnostic (rev. 3): sub-model ΔS = wall flux − far-field flux, printed next to the ledger;
the far field is Dirichlet-slaved (§9.3) and the sub-model remains a flux evaluator outside the ledger.

**Cross-check — the Phase-3 sorptive clock** (feature→soil, single wetting, validated 0.14–4.1 %):

    dI/dt = (S² / 2I) · F(ζ),   ζ = I / (Δθ · r_w),   F = 2ζ / ln(1 + 2ζ)

with S = Parlange sorptivity and Δθ from the host far-field suction, gravity limb K_s,soil at large I.
No relaxation rule is proposed; the clock is scored on single-wetting rungs only.

**Capillary-barrier entry gate on soil→fill flow (both engines; Opus #3).** A coarse fill is a
capillary barrier: soil water enters only where the soil-side pressure at the wall reaches the fill's
air-entry head h_ae,f (≈ 0 for gravel; ≈ −1/α_f ≈ −0.07 m for the Carsel-Parrish sand curve). Wall
partition:
- below the fill water level h_i, **fill→soil** (H_soil < h_i): in the sub-model this is the wall
  head boundary condition; in the cross-check it is the sorptive clock above — never a
  constant-conductance form (the Phase-3 gate rejected planar constant conductance by −29…−56 %;
  rev. 3, R3-3);
- below h_i, **soil→fill** (H_soil > h_i): gated conductance q = C_d · k_r(ψ_wall) · (H_soil − h_i),
  H_soil = ψ_wall + z, active only where ψ_wall ≥ h_ae,f;
- above h_i: soil→fill seepage only, q = C_d · k_r(ψ_wall) · (ψ_wall − h_ae,f)⁺; no fill→soil flow
  (the fill is dry there).
With C_d = K_s,soil · Ω_geom / ℓ (Vimoke–Taylor geometry factor, ℓ = kernel radius). In the radial
sub-model this is the wall boundary condition (seepage-face type); in the conductance form it is the law
itself. This is the extended-pressure condition the July 2 sweep cited (van Duijn–de Neef), reduced to a
near-zero-entry-pressure barrier.

### 3.4 Surface link (two-way, built from topography; Opus #1)

A boundary-flux sink fixed per chunk cannot capture sheet flow that crosses a 1 m footprint in seconds,
and a sink larger than the pond pulls soil water. So:

- **Sump:** every channel footprint cell is lowered in the host DEM by a small sump depth d_s (design
  default 0.05 m; a modeling setting, not the channel depth — the sump is an intake basin, the network
  is the storage). The top host layer of sump columns gets a low-K liner (the patent's lined-channel
  embodiment; the unlined variant is registered as a sensitivity) so pond water in the sump reaches the
  soil only through the network's wall exchange, never twice. In dense mode (DX ≈ w) the liner is
  dropped: the sump column IS the channel footprint and its bottom exchange belongs to the network's
  wall exchange (§9.1).
- **Roughness:** sump cells carry a high Manning n (registered setting, e.g. 1–10) so water landing
  in the sump is not swept to the sump's low end within a chunk; the network, not the host, conveys
  along the axis. The baseline (no feature) DEM has no sump and standard roughness.
- **Drain:** at each chunk boundary the sidecar reads the sump pond, moves it into the network (booked
  at the segment under each cell), and sets that cell's top flux for the next chunk to
  drain = pond/Δt_h + Q̂_in, where Q̂_in is the previous chunk's measured net inflow rate to that cell,
  zeroed when the previous chunk ended with the sump dry — the pond that is present plus the inflow the
  chunk is about to receive (rev. 3, R3-2; replaces the 0.8 × pond/Δt_h margin, which leaves a steady
  pond of 5× the per-chunk inflow). A dry-out counter and the ledger residual are the tripwires; W3
  tests the round trip on a two-cell toy before the acre grid. **[rev. 3.2, 2026-09-27 — W4a review
  finding 4, prereg §8 C3:** on ParFlow an EvapTrans sink is unconditional (H5: a drain beyond the pond
  present drives the 2 mm top cell to −1e6 m and takes soil and compressibility water, booked as capture,
  with no solver warning). The registered production drain is therefore **pond/Δt_h alone** (β = 0; the
  W3 rule β = 1 stays available), Q̂_in serving the CHUNK-LENGTH rule only, extrapolated from the last
  two chunks (Q̂ + max(Q̂ − Q̂_prev, 0), never below the last, times a 1.05 margin — prereg §8.4: without it
  the first-order predictor holds 0.3 d_s only to ±0.7 %, H3c/H3d; the margin is an empirical reserve validated
  at 1 m, not an enforcement — no rejection on a pond-bound violation, chunk-average rates of unequal duration
  in the predictor, a minimum-duration floor — so every case keeps the literal pond diagnostic and its
  adequacy at 0.25 m is a prediction); the spill is what the drain leaves above
  the rim; and a chunk whose drained sump top cell ends below −10 m is rejected and rerun with the drain
  scaled 0.5 then 0 (host state restored), a surviving trip booking its possible soil extraction in its own
  ledger term. Cost: capture lags one chunk and a standing pond ≤ 0.3 d_s sits in the sump, below the rim.
  One clock: the host quantizes the chunk length and every side uses it; no chunk crosses a forcing switch.**]
- **Sump capacity vs chunk length (rev. 3, R3-2):** Δt_h · q_in,max / d_s ≲ 0.3, enforced by adaptive
  chunk length during storms. Otherwise a sump cell fed by 10 m² at 50 mm/h receives ~0.08 m per
  10-min chunk against d_s = 0.05 m, overtops, and its overflow runs along the trough and bypasses.
- **Return (rev. 3.1, 2026-09-25):** where the network is full and outlet-limited (h_i > z_sump,i), the drain
  is capped at the network's remaining capacity (W3), the sump fills to the rim d_s, and the **sidecar spills**:
  at each chunk boundary the pond above the rim is moved to the sump cell's down-valley neighbour as a positive
  top flux over the next chunk (and removed from the sump by an equal negative flux), one chunk late — the lag
  the chunk rule below bounds. Under kinematic routing a pit never overtops by itself (W3 keys record §3), so the
  rule, not topography, produces the fo1 resurfacing and the RC overflow. Registered checks: W4a prereg H2/H3.

Capture therefore happens inside ParFlow's own routing with no chunk lag; the chunk length is set by
the network's response time, not by the intercept.

### 3.5 Distribution kernel

Each segment's net subsurface exchange is distributed over host cells within radius
ρ = max(DX, 2 r_w) of the segment centreline with normalized weights, so the result is mesh-independent
by construction. Drain sinks in a cell are limited to that cell's drainable water over the chunk.
**Vertical placement (rev. 3.1, 2026-09-25):** within a kernel column the exchange is spread uniformly over the
layers whose centres lie in the segment's wetted depth range (thickness-weighted, i.e. one volumetric source
rate for the band), delivered as `EvapTransFile` values per chunk; the wall sub-model's first cell is ≤ 2 mm for
every wall geometry (G0's skin finding applied to the wall: N ≈ 160 at a channel's r_eq, 48 at a tunnel's r_w).

### 3.6 Coupling loop (per host chunk Δt_h)

1. Host chunk with the top-flux and subsurface source fields from step k.
2. Read host pressure at kernel cells and sump ponds.
3. Move sump ponds into the network; integrate network + wall exchange over Δt_h (sub-cycled) with
   host state frozen.
4. Write top-flux (rain − sump drain + return) and source fields for step k+1.
5. Ledger: `rain + runon = ΔS_host + ΔS_pond + ΔS_network + runoff_out + subsurf_out + Q_outlet + resid`.

Optionally one Picard correction. Lag error measured by Δt_h-halving (W3, at the acre grid).

### 3.7 ParFlow mechanics for the sidecar (W3; only the restart key has been exercised in this repo)

Chunked runs restarted from the previous chunk's pressure (`ICPressure.Type = PFBFile`, exercised);
per-cell transient top flux (`BCPressure.Type = OverlandFlowPFB` or equivalent, UNVERIFIED); per-cell
transient subsurface sources (`Solver.EvapTransFileTransient`, UNVERIFIED); spatially variable
roughness (`Mannings.Type = PFBFile`, UNVERIFIED); diffusive overland (`OverlandDiffusive`, UNVERIFIED);
barriers via `Solver.Nonlinear.FlowBarrierZ` with a PFB field (UNVERIFIED). [All verified by W3 on 2026-09-23,
`W3_parflow_keys__2026-09-23.md`; diffusive routing verified and NOT used (rev. 3.1).] [W4a, 2026-09-25: `OverlandFlowPFB` leaves `overlandsum` unfilled — per-cell surface fluxes go through top-cell EvapTrans instead; `evaptranssum` is nominal-DZ scaled under variable dz and is not a meter.] Note that ParFlow restarts
its timestep from `TimeStep.InitialStep` every chunk; with a thin skin that cost is real and is why W3
runs at the acre grid with the G0 skin, not on a toy. Carry the step over (rev. 3): set each chunk's
`TimeStep.InitialStep` from the previous chunk's last accepted step.

---

## 4. Parameters and provenance (per the §7 discipline of the 2026-06-30 reset)

| Bucket | Parameters |
|---|---|
| Design / measured | Feature geometry (w, D, L, r_t, D_t, spacing, connectivity, outlet type/elevation); fill porosity and K_f from grain size; fill air-entry head h_ae,f; soil van Genuchten sets; barrier thickness/K; liner presence |
| Numerical | DX, vertical package (per G0), Δt_h, network sub-step, kernel radius ρ, radial sub-model nodes and R_out, ParFlow solver settings, sump-drain margin |
| Modeling settings (frozen before outcomes, sensitivity-swept) | sump depth d_s, sump Manning n, Ω_geom, drain-sink cell limit |

No fitted exchange coefficient. Every modeling setting gets a pre-declared range and a pass criterion
(delta moves < 2 pp across the range) before the ladder runs.

---

## 5. Gates and validation ladder (blind, pre-registered, against banked numbers)

**G0 — host surface partition at scale (FIRST; before any network code).** ParFlow, ≥ 0.25 acre
(26 × 40 m convergent tilted-V, H = 3 m), no features, uniform dry antecedent ψᵢ = −150 m, three
soil × storm cells: clay-reference, loam-reference, sand-intense (partition record §28: sand-intense
+6.4 pp is the second most mesh-sensitive case). Vertical packages A1/A2/A3 = explicit graded profiles
with 18 / 6 / 2 mm top cells, NZ = 24, geometric growth 1.5 capped at 0.3 m
(`parflow/cases/g0_profiles.py`; deck knob `PF_DZ_PROFILE`/`PF_DZ_LABEL`), and B = 50 mm top + the
registered skin closure (§2.5). Horizontal rungs DX = 1 m (sparse mode) and DX = 0.25 m (dense mode).
PASS per cell = THREE rungs with monotone-decreasing increments |A2−A1| > |A3−A2| and |A3−A2| ≤ 1 pp of
the runoff fraction (the reach went 0.44→0.59 between successive packages; two nearby rungs can both
be unconverged), books closure ≤ 1 %, no stall at the registered ladder (ss5 → ss20 → SMG), wall-clock
per storm-day and core count recorded. FAIL on A → package B becomes the host skin (B must sit within
1 pp of converged A on a unit cell). FAIL on both → host decision reopens (§2). The dry antecedent is
mandatory: shallow-water-table unit cells were box-controlled (B0) and cannot discriminate.
Pre-registration: `docs/plans/2026-09-23-G0-host-skin-gate-prereg.md`.

Targets below already exist in `validation/sanity/`; the time series behind them are extracted and
archived by W0 (`validation/sanity/reference_series/`). Tolerances are proposed and are committed before the first run.

| Rung | Case | Target (banked) | Tolerance | Tests |
|---|---|---|---|---|
| V1a | Network standalone, fo7 (flat, open toe, intake series prescribed from the reference) | CQ/S_drain = 12.6 | ± 10 % | head-driven conveyance |
| V1b | Network standalone, fo9 (one clay row before outfall) | CQ ≈ 0.002 × fo6 | < 0.05 × | binary connectivity |
| V1c | Network standalone, A2 Ks ladder | CQ = 0.038 / 0.208 / 1.654 / 3.087 m³ | monotone, each ± 10 % | conveyance ∝ K_f |
| V2 | Coupled, B′ clay amputated trench | ΔQ_gap ≈ S_drain (3–7 %) | ± 10 % | storage identity + sump capture |
| V2b | Coupled, B′ loam amputated trench | arrest = 0.77 × S_drain | ± 10 % of the deficit | soil→fill leg with entry gate |
| V3 | Coupled, fo6 toe drop, clay | CQ = 2.83 m³ (24.8 × S_drain); vessel plateau ~74 % in recession | ± 20 %; plateau within 15 pp | intake + conveyance + re-feed |
| V4 | Coupled, RC drywell, clay & loam, dry & wet | coupled R vs free-outlet R: +30–53 %; clay dry vs wet +23–25 %; loam < 5 % | ordering + signs gate; magnitudes reported (the RC numbers came from a closed 3 m box) | exfiltration vs host capacity, dry clay |
| V5 | Coupled, fo1 natural daylight | CQ_toe = 4.46 × S_drain; intake over the upper ~2.8 m, exfiltration over the last ~1 m | ± 20 %; profile shape | return path via sump overtopping |
| V7 | New resolved 1-D radial reference, clay at ψᵢ = −150 m | clock relL2 vs reference; sub-model self-consistency | ≤ 10 % | dry-clay intake (excluded in Phase 3) |
| V8 | Coupled, B′ two-storm (trench-only ratios by construction: the bare-clay two-storm baseline stalled at every lever, B′ §4) | open trench: storm 2 / storm 1 delivery = 1.22, vessel ≥ 0.98 full in the gap; blocked trench: storm-2 gain ≤ 0.02 × storm-1 | ± 0.15 on the ratio; ≤ 0.05 | re-wetting / multi-storm exchange |

Pass = G0, V1–V4, V7, V8 within tolerance. V5 failing is informative, not blocking: it means the return
path needs a seepage-face treatment rather than sump overtopping. Coupled rungs run on the 3 × 4 m
reference boxes at host DX = 0.25 m (the trench's grid-effective width; the references' own 0.0625 m
grids are the resolved truth).

---

## 6. Work packages

| WP | Content | Gate | Effort (floor) |
|---|---|---|---|
| W0 | Decisions §2; retire the reach; **regenerate the reference summaries locally on the Mac (native ParFlow v3.15.0, `parflow/cases/run_reference_set.py`, `PF_SUBSTEPS=20`) and run `extract_reference_series.py` over them** (fo1/6/7/8/9 + FO-SS, A2 ladder, B′ incl. two-storm, RC) → one small npz per run (intake, vessel storage, outfall, pond, edge, recharge series + metadata) and a MANIFEST with banked-vs-extracted checks, committed to `validation/sanity/reference_series/`; rerun a deck only where a summary is MISSING or MISMATCHED | series committed; manifest OK on every ladder target | 1 d (+ compute only for reruns) |
| G0 | Host surface partition at scale (§5) on ParFlow: 3 cells × 3 rungs at DX = 1 m, then A2/A3 at DX = 0.25 m (pre-registered order and stop rule); local driver `parflow/cases/run_g0_local.py` | G0 PASS | 3–5 d + compute (≈ 14 runs) |
| W1 | Network module (numpy/scipy), TDD: graph, head-driven Darcy, outlets, sump in/out, ledger | V1a–V1c | 3–5 d |
| W2 | Radial sub-model + clock port from `sorptive_closure.py`/`kirchhoff_ufl`; entry gate; dry-clay reference (V7); freeze modeling settings | V7; settings frozen | 4–6 d |
| W3 | Sidecar mechanics on ParFlow **at the acre grid with the G0 skin**: verify each §3.7 key in the container; restart overhead; Δt_h-halving convergence of exchange error; sump drain/return round-trip on a two-cell toy then at scale | exchange error converges; overhead < 3× monolithic | 3–4 d |
| W4 | Coupled ladder V2–V5, V8 | §5 pass | 6–10 d |
| W5 | Acre-scale demonstration in DENSE mode (DX ≈ w): suburban lot to a daylight outlet first (the FO conveyance regime), then closed-base sports field; patent-spacing network; ρ, Δt_h, d_s, n sensitivity | runtime ≤ a stated multiple of G0's measured storm-day at 0.25 acre / DX 0.25 m (≈ 4× the columns; chunked restarts ≤ 3× overhead), cores recorded; deltas stable within 2 pp | 3–5 d + compute |
| W5 (rev. 3.1, 2026-09-25, Arik) | **By mode:** (i) FIRST a pre-registered dense-vs-sparse comparison — one patent-spacing design, one storm, a quarter acre, run at DX 0.25 m and at DX 1 m with the fractional-coverage capture closure (§3.1) — which decides whether sparse mode carries the design sweeps; (ii) the acre-scale demonstrations, seasons and sweeps in SPARSE mode (1 m) unless (i) fails; dense mode for the registered validation cells and single-storm design checks | (i) deltas between modes within 2 pp on the partition and 10 % on network delivery; W5 budget set from a quiet-machine benchmark of the chosen A3 / routing / chunk configuration at 1 m (G0 record §7: 0.25 m quarter-acre = 0.8–7.1 h per event on 4 ranks; acre scaling unmeasured) | 3–5 d + compute |
| W6 | Records, viz pages, README/decision-log entries, Codex reviews at each gate | — | 1–2 d |

W1 can start in parallel with G0 (it needs only the archived series). Sequential focused work ≈ 6 weeks
**as a floor**: every June–July phase ran 2–3× over its estimate.

---

## 7. Risks and falsifiers

- **G0 fails on ParFlow (thin skin stalls or does not converge at 500:1 aspect):** package B (skin
  closure) is pre-registered; if B also fails, the host reopens to MODFLOW 6 or the in-house engine
  with storage + upwinding added.
- **Sump capture artifacts:** high roughness or the liner could distort the baseline-vs-feature
  delta; the amputated-outlet rungs (V2, V2b) and the fo9 control are the falsifiers, and d_s/n are
  swept in W5.
- **Chunk-fixed sump drain over-draws:** margin registered; ledger residual must stay < 0.5 % of rain
  and the drift flat in recession.
- **Exchange lag error:** Δt_h-halving at the acre grid (W3, W4); Picard correction if needed.
- **Radial sub-model far-field slaving:** R_out relative to ρ is a numerical setting; the item-C record
  showed R_out × h interactions for the WI scheme; sweep R_out in W2 against V7.
- **Dry-clay intake unvalidated:** V7 first.
- **Drain leg / entry gate:** V2b and V3's plateau are its falsifiers.
- **Kernel mesh-dependence:** sweep ρ and DX in W5; deltas stable within 2 pp.
- **Restart overhead:** if chunked ParFlow exceeds 3× monolithic at Δt_h = 10 min, coarsen Δt_h (the
  network tolerates lag once capture is topographic) or move the host.
- **fo1 return path:** sump overtopping may not reproduce distributed daylighting; V5 tests it.
- **Spill lag (rev. 3.1):** the sidecar spill delivers a full sump's excess one chunk late; bounded by the
  chunk rule (Δt_h · q_in,max / d_s ≲ 0.3); W4a H3 measures it on the quarter-acre; V5 is the falsifier at scale.
  **Measured (W4a §8, 2026-09-27):** during the storm the represented case tracks the featureless cumulative
  runoff to within 0.02 m³ across three chunk schedules (H3, H3c, H3d), never more than 0.25 m³ below it (the
  sump filling) and back through zero by 0.5 d; the schedule-to-schedule spread (0.08–0.24 m³, ±0.05 pp of a
  312 m³ storm) develops around rain-off and is not monotone in the chunk length. Codex's confirmation review
  (2026-09-28) showed most of it is the host's own discretization/restart schedule (H3c − H3d: 0.119 m³ less
  soil water spread over the whole domain, half of it opposite the sump), not only the spill lag. The figure is
  a DESCRIPTIVE scale for that realization set, not a transferable bound: before W4b/W5 read a feature effect
  of that size, register matched featureless controls driven with each represented run's exact chunk schedule
  plus a refinement check around rain-off.

---

## 8. Explicitly not doing

- No resolved fill cells in any grid beyond the banked reference cases and V7.
- No mm-scale surface cells combined with resolved features (the reach configuration).
- No instant-saturation abstraction; no blocked monolithic feature Newton; no fitted exchange coefficient.
- No invented clock-relaxation rule; multi-storm behaviour comes from the sub-model or is not claimed.
- No revival of the in-house host in this plan (closures reused as Python; engine not).
- No compiled ParFlow hook until restart overhead at scale is measured and found limiting.
- No optimizer; design sweeps only after W5.

---

## 9. Questions raised for review — answered

Answered in rev. 3 (Arik, 2026-09-23; Codex may reopen at the G0 gate):
1. Sump: d_s = 0.05 m with the liner in sparse mode; no liner in dense mode (the column is mostly soil
   and its bottom exchange is the network's wall exchange).
2. Yes — sand with the intense storm is a G0 cell.
3. Dirichlet far field, with the per-chunk ΔS = wall flux − far-field flux diagnostic (§3.3).
4. V4 gates on ordering and signs; magnitudes are reported.

Answered in rev. 2 (from the Opus review): a restart sidecar is acceptable once overhead is measured at
scale, no compiled hook yet; both exchange legs are kept until V8 discriminates; W5 starts with the
suburban lot to a daylight outlet.

---

## 10. Disposition of the Opus 5.5 review of rev. 1

| # | Finding | Disposition |
|---|---|---|
| 1 | Chunk-fixed boundary sink cannot capture sheet flow; oversized sink pulls soil water | ACCEPTED with refinements: sump carved into the DEM (§3.4), but shallow (d_s, an intake basin) rather than the channel depth, since the network is the storage and a 1 m cell is 3× the trench width; sump cells lined in the top host layer so pond water is not booked twice (bottom exfiltration belongs to the wall exchange); high roughness on sump cells so intake is booked where it landed. Diffusive overland adopted. |
| 2 | 2 mm skin on ParFlow at acre scale is untested; ParFlow's thin-cell record points the other way | ACCEPTED: G0 first, dry clay + loam, ≥ 0.25 acre, runtime recorded; skin closure registered as package B. The "about 4 points" mesh-insensitivity for shallow-WT clay could not be located in the record; the B0 box-limit finding supports the same conclusion (shallow-WT cells cannot discriminate). |
| 3 | Drain leg lacks an entry-pressure gate | ACCEPTED: capillary-barrier gate with wall partition above/below the fill water level (§3.3). |
| 4 | Clock relaxation rule invented; no multi-storm rung; radial sub-model as primary | ACCEPTED: rule dropped; V8 two-storm added from the B′ record; radial sub-model is the primary candidate with host-owned storage; clock kept as the single-wetting cross-check (it is the only knob-free validated law and guards the sub-model's far-field choice). |
| 5 | Reference series live only on the WSL machine; standalone tolerance too loose | ACCEPTED: W0 regenerates and archives; ±10 % standalone, ±20 % coupled. |
| 6 | "~24 pp operator-split gap" is stale | ACCEPTED as a matter of argument: dropped from §2. The record is internally inconsistent on it (the 06-24 partition work reports ±1 pp after the graded package; the 06-30/07-01 reset and H2H still cite the gap), and this plan does not adjudicate it. The host decision rests on storage, upwinding, serial solve, and the retired intercept. |
| s1 | W3 at the acre grid with the skin | ACCEPTED (§3.7, W3). |
| s2 | Only the restart key is exercised | ACCEPTED: each key marked UNVERIFIED in §3.7. |
| s3 | Effort ran 2–3× over in every prior phase | ACCEPTED: six weeks stated as a floor. |
| s4 | §9 answers | ACCEPTED and recorded. |

---

## 11. Rev. 3 review notes (2026-09-23) — DISPOSITIONED: all items ACCEPTED (Arik "proceed", 2026-09-23) and folded into §§0, 1, 3, 5, 6, 9; Codex review outstanding

Second-pass review of rev. 2. Verified against the record: the V8 targets are real
(`bprime_pad_batteries__2026-07-07.md` §3: storm 2 / storm 1 = 0.911/0.745 = 1.223; vessel S = 0.987
at t = 0.50; blocked-trench storm-2 gain 1.7 %), and the shallow-WT clay mesh-insensitivity rev. 2 could
not locate is `overland_partition_bug_investigation__2026-06-24.md` line 984 (§26 table: clay 0.909
coarse vs 0.872 converged, "only −3.7 pp"). Findings, ranked:

**R3-1 (major) — the 1 m host cell does not survive patent spacing.** Channels are 0.3 m wide at
0.9–1.5 m spacing, so at DX = 1 m nearly every treated column contains a channel: the sump scheme lines
and roughens most of the surface and the host partition disappears. §3.4 is a SPARSE-network scheme
(spacing ≥ ~3 DX). For dense networks set DX ≈ trench width (0.25–0.3 m): ~65k columns/acre, ~1.3 M
cells at 20 layers — still no fill in the grid, but 16× the cell count implied in §0/§6. Consequences:
(a) G0 must include the DX ≈ 0.3 m rung; (b) W5 "patent-spacing network at 1 m" and its runtime target
must be restated; (c) the coupled ladder (V2–V5) runs on 3×4 m reference boxes where a 0.5 m sump
strip over a 0.3 m trench over-captures direct rain 1.7× — the ladder's host DX is unspecified and
should be DX = w (or a fractional-coverage correction f_c = w/DX on direct rain must be stated).

**R3-2 (major) — sump capacity vs chunk length is unconstrained.** Draining 0.8 × pond leaves a steady
pond of 5× the per-chunk inflow. With d_s = 0.05 m and Δt_h = 10 min, a sump cell fed by 10 m² at
50 mm/h receives ~0.08 m per chunk and overtops; overflow runs along the trough and eventually bypasses.
Add the criterion Δt_h · q_in,max / d_s ≲ 0.3 and enforce it with adaptive chunk length during storms;
alternative: drain = pond/Δt_h + previous chunk's measured inflow, capped by the pond.

**R3-3 (major, one sentence) — §3.3 conflates the two legs below the water level.** "Either direction
with the k_r-weighted conductance" would make fill→soil the planar constant-conductance form the
Phase-3 gate rejected (−29 … −56 %). In the cross-check, fill→soil = the clock; soil→fill = the gated
conductance. In the sub-model the wall BC is a head, so it is unaffected.

**Smaller:**
- G0 convergence needs THREE rungs with monotone-decreasing increments (the reach went 0.44→0.59
  between successive packages; two nearby rungs can both be unconverged) — per the 06-30 reset W1 gate.
- Runtime budgets disagree: G0 allows 1 h/storm-day on 0.25 acre; W5 wants < 1 h/storm on 1 acre through
  chunked restarts at ≤ 3× overhead (≈ 12 h by G0's bar). State W5 as a multiple of G0's measurement;
  record cores.
- V8 cannot carry a baseline-referenced delta: the bare-clay two-storm baseline stalled at every lever
  (§4 of the B′ record). Trench-only ratios (as written) are fine; say so.
- Carry the restart dt over: set each chunk's `TimeStep.InitialStep` from the previous chunk's last
  accepted step — removes most of the skin restart penalty.
- Dirichlet far field is right for the sub-model provided it stays a flux evaluator outside the ledger
  (§3.3 already states this). Add one per-chunk diagnostic: sub-model ΔS = wall flux − far-field flux.

**§9 answers:** (1) lined sump for sparse networks; drop the liner in the dense mode (column is mostly
soil). (2) Yes, include sand with the intense storm (partition record §28: sand-intense +6.4 pp is the
second most mesh-sensitive case). (3) Dirichlet, with the diagnostic above. (4) Gate V4 on ordering and
signs; report magnitudes (the RC numbers came from a closed 3 m box a different host will not reproduce).

**Execution constraints noted 2026-09-23:** the review machine (Mac) has `uv` but no Docker/ParFlow and
no route to the WSL box; W0 and G0 can only run on the WSL/ParFlow machine. W1 (numpy/scipy network
module) can run on the Mac once a `uv` env exists.

---

## 12. Execution log (one work package at a time; review between packages)

| Date | WP | Built / ran | Where | Outcome |
|---|---|---|---|---|
| 2026-09-23 | W0 | Plan rev. 3 (this file); reach retired (banners in the reach plan, its diagnosis record, `parflow/README.md`, pillar README); `parflow/cases/extract_reference_series.py` (+15 tests: same meters as the records, banked-value self-check, small-npz round trip); `parflow/cases/g0_profiles.py` (+11 tests) and deck knob `PF_DZ_PROFILE`/`PF_DZ_LABEL` with driver mirror + tag test; G0 pre-registration (`docs/plans/2026-09-23-G0-host-skin-gate-prereg.md`); WSL handoff (`scratch/NEXT-SESSION-PROMPT.md`) | Mac, `uv` venv (numpy/scipy/pytest); ParFlow-cases suite 125/125 | Series NOT yet extracted and G0 NOT run — both need the WSL/Docker box. **W0 gate OPEN** until the manifest is committed. |
| 2026-09-23 | W1 | `network/pids_network` (geometry, graph with analytic Jacobian, free-outfall/blocked outlets, backward-Euler + Newton + active-set solver with overflow and availability-capped wall exchange, ledger, §3.4 sump rules, V1 reference harness); record `validation/sanity/W1_network_module__2026-09-23.md` | Mac, `uv` venv; 36 tests green + 3 skipped (analytic: conservation, drain-down, equalisation rate, steady states, discrete Dupuit, capping, plug connectivity, K_f regime) | **V1a–V1c SKIPPED** (need the W0 series). Registered expectation: V1b with a saturated plug may fail — the 0.002× needs the plug's k_r (W2). **W1 gate OPEN** pending the series. |
| 2026-09-23 | W2 | `network/pids_network/exchange` (vG port with optional air-entry cap + tabulated Kirchhoff potential; clock port; 1-D radial/planar Richards sub-model with Kirchhoff-mean inter-cell K, exact tridiagonal Jacobian, adaptive BE; entry gate; conductance cross-check); `scripts/w2_report.py`; record `validation/sanity/W2_wall_exchange_V7__2026-09-23.md` | Mac; 36 new tests, network suite 72 pass + 3 skip | **W2 PASS, V7 PASS.** Sub-model vs independent resolved refs: disperse 0.04–1.04 % (extremes 0.01/1.18 %), drain 2.4–3.1 %; N48 within 1.5 % of N400; dry clay mesh-consistent ≤ 0.4 %; clock ≤ 1.1 % at 1 d but 13.6 % at 10 d (n = 1.09 clay) → clock = storm-scale cross-check only. Settings frozen (prereg §4). |
| 2026-09-23 | W3 (Mac part) | `network/pids_network/sidecar` (pfb I/O, kernel, chunk rule, Host interface + MockHost, Coupler = the §3.6 loop with ledger); record `validation/sanity/W3_sidecar_core__2026-09-23.md` | Mac; 9 gates, network suite 81 pass + 3 skip | Round trip closes (resid ≤ 1e-10 of rain); Δt_h-halving first order (0.54, 0.50); exchange booked host-side to 1e-13. Two mechanics changed and logged: capture = removed + min(rain + return, drain)·Δt (net top flux), and the drain is capped at the network's remaining capacity + outlet rate (kills the capture→return circulation). ParFlow-side W3 (keys, pfb vs pftools, restart overhead, acre grid) → WSL list. |
| 2026-09-23 | infra | **Execution moved to this Mac** (Arik): ParFlow v3.15.0 built natively (Homebrew cmake/Open MPI 5.0.11/HYPRE 3.2.0; `parflow/LOCAL-MAC.md`), pftools in the venv; the June B2 column reproduces the container to the digit (IC S 0.5631, 0.100000 m, MB 2.1e-9). `run_reference_set.py` (tag→env inversion, 47 tests) regenerates the 46 reference summaries locally; `run_g0_local.py` replaces the Docker G0 script. The WSL handoff is superseded. | Mac | W0 regeneration launched 2026-09-23 (background, 3 jobs, ss20). |
| 2026-09-23 | W3 (ParFlow side) | `parflow/cases/w3_keys_toy.py` on native ParFlow; record `validation/sanity/W3_parflow_keys__2026-09-23.md` | Mac | Every §3.7 key verified (conventions: Mannings/slopes are 2-D files; `Geom.<g>.FBz.FileName`; FBz in cell k scales the k\|k+1 face; EvapTrans in 1/T per cell volume; restart + carried `InitialStep` reproduces monolithic to 5e-6; BaseUnit must divide every time value). **Finding for Arik's decision:** kinematic routing traps a pit sump (captures all, releases nothing); `OverlandDiffusive` empties the pit but leaks 99.5 % through the domain perimeter with no `overlandsum` meter. Proposal: `OverlandFlow` + pit sumps + a sidecar spill rule; diffusive + perimeter berm as fallback (record §3.3). |
| 2026-09-23 | G0 (stage 1, pre-review) | `run_g0_local.py` on native ParFlow; record `validation/sanity/G0_host_skin_gate__2026-09-23.md` | Mac; 2–14 min per 1 m run | **SUPERSEDED** — these realizations ran with the deck's open toe face and lever reruns in shared directories (review G0-1/G0-2); void as evidence, kept in the record's appendix A. As written at the time: **Loam PASS** (0.362→0.386→0.394; increments 2.4→0.8 pp, both meters). **Sand PASS as a null** (zero runoff by construction). **Dry clay FAILS package A**: A2 (6 mm) stalls at ss5/ss20/ss80/SMG; A3 at ss20 dumped every frame while losing 15 % of the rain at rain-off (diverged solve accepted — new per-interval loss diagnostic); clean realizations carry 2 % books; runoff rises 0.52→0.58→0.63 with refinement (dry clay is sorptivity-limited). Package B runs clean but needs its never-built skin closure → proposal: fine 1-D columns from the W2 engine feeding the top cell (record §4). Stage 2 (0.25 m, loam/sand) running. Codex review owed. |
| 2026-09-23 | W0 (series) | 46 reference decks rerun natively (`run_reference_set.py`), series extracted and archived in `validation/sanity/reference_series/` (46 npz + MANIFEST); record `validation/sanity/W0_reference_series__2026-09-23.md` | Mac; ~1 h wall-clock | **45/46 reproduce the banked numbers** (ladder targets ≤ 0.4 %; fo7 12.64, A2 0.0386/0.208/1.655/3.086, RC 2.771); bp1_wt_base (series-only) dies at 0.06 d natively at ss5/ss20/SMG (flagged STALLED). Adversarial review 2026-09-23 (`W0_G0_adversarial_review__2026-09-23.md`) integrated: wording, provenance fields, run-dir hygiene, FO-SS checks. **W0 gate CLOSED for every ladder target.** |
| 2026-09-23 | W1 (V1 rungs) | `network/tests/test_v1_rungs.py` on the archived series; W1 record §6 | Mac | **V1a PASS** (fo7 ratio 13.40 vs 12.64, +6 %), **V1b PASS** (fo9/fo6 0.0095 < 0.05; plug over-delivers 4× as predicted), **V1c 3/4 PASS** (86.4/864/8640 within 1 %), weakest rung K_f = 8.64 **FAIL −21 %** (lumped pad outfall; pad-reach chain with distributed daylight is the registered refinement, xfail-strict in the suite). |
| 2026-09-23 | review (W0 + G0) | Adversarial review `validation/sanity/W0_G0_adversarial_review__2026-09-23.md` integrated: outlet face closed (`PF_NOGW=1`), run-dir hygiene (`clean_run_dir`, own-dump filter, phase stamps, `pf_logs.py`), provenance fields (substeps, rec_precond, phases), original criteria restored (books ≤ 1 %), signed loss diagnostic, runoff metered with `overlandsum`, tol 1e-5 lever, A4 (1 mm) extension, `loam_int` cell, `PF_P`/`PF_Q` topology knob (prereg §7.5–13); W0 record wording corrected | Mac; `c9b5ca3`, `85282ec`, `7bce912`; parflow/cases suite 184 green | Pre-review stage-1 realizations VOID; pre-review stage 2 killed; corrected 1 m matrix rerun from empty directories. |
| 2026-09-24 | G0 (stage 1, corrected) | Corrected 1 m matrix: 4 cells × A1–A3 plus A4 on clay and loam_int (17 realizations incl. 3 stalled set-asides and 1 lever duplicate — corrected 2026-09-25: 18 = 14 counted + 3 + 1); record rewritten (provenance table, storm-end ladder, predictions vs outcomes) | Mac; 9 s (sand) to 8 min (clay) per 0.9 d at ≤ 6 concurrent runs, 22 min under 4 runs + MPI | **Stage 1 PASS in all four cells** on both meters, books ≤ 0.04 %: loam 0.3627→0.3854→0.3931 (2.27, 0.77 pp); sand null; loam_int 0.4561→0.5098→0.5295→0.5346 (5.37, 1.97, 0.51 pp; PASS on A2–A4); clay 0.5822→0.6140→0.6257→0.6286 (3.18, 1.17, 0.29 pp; PASS on A2–A4, misses the A1–A3 window by 0.17 pp). Lever effects ≤ 0.003 pp. Registered directions wrong in clay and loam (runoff RISES with refinement). Host skin for W3/W4 at 1 m = A3 (2 mm top). Package B and the 1-D column closure proposal withdrawn. **G0 gate OPEN** pending stage 2 (0.25 m, relaunched on the corrected construction) and the Codex review. Solver finding for W3/W4: per-chunk retry ladder (tol 1e-6 ↔ 1e-5). |
| 2026-09-25 | G0 (stage 2, 0.25 m) | 12 realizations at 104 × 160 × 24 on 2 × 2 ranks (loam A2/A3, loam_int A2/A3/A4, clay A2/A3/A4, sand A3, plus three stalled recessions and one SMG retry); deck `PF_STORM_FROM` (recession-only rerun reusing a completed storm, prereg §7.15), recession-only levers `_recss<n>`/`_rectol<v>`, failure-budget levers `_mf<n>`/`_recmf<n>` (§7.16: ParFlow aborts a step after 3 failed attempts — the mechanism behind every "stall" in this repo) [corrected 2026-09-25: the mechanism of THESE stalls, a run of 3 consecutive failures; no completed run used the `_mf9` budget; §7.16 correction]; driver `--storm-from/--rec-substeps/--rec-tol/--maxfail/--rec-maxfail`; evaluator: registered two-rung stage-2 set, single-rung null, DX-effect line; record §5–§7; review handoff `validation/sanity/G0_stage2_review_handoff__2026-09-24.md` | Mac; 33 s (sand) to 10.5 h (clay A2) per run; suite 192 green | **Stage 2 PASS in all four cells**: loam 0.3859→0.3942 (0.83 pp); loam_int 0.5116→0.5317→0.5367 (2.01, 0.50 pp, A2–A4); clay 0.6116→0.6268→0.6264 edge / 0.6141→0.6263→0.6294 identity (1.22, 0.31 pp on the identity, A2–A4); sand null. **DX effect at converged A3: +0.10/+0.06 (clay), +0.11/−0.07 (loam), +0.22/+0.09 (loam_int) pp** vs the registered < 2 pp. **G0 PASS by the registered criteria (§4 with §7.1/§7.12); gate call deferred to the Codex review** (Arik) [review landed 2026-09-25 → next row]. Cost: 0.25 m is 50–170× the 1 m cost; dense mode = design checks, not seasons (decision for Arik). Host skin for W3/W4 = A3 at either DX. |
| 2026-09-25 | review (G0 stage 2) | Codex review landed (handoff §10: nine findings, all upheld) and integrated (`8a13bdb` + records): evaluator takes the cell/DX context, null-control verdict, A4 trigger enforced, per-criterion statuses, frozen selection rule; realization identity (`_ss<n>` tag, configuration string, inherited storm substeps, archive/refuse resume rule, referenced-storm guard); KINSOL-aware completion guard (`phase_complete` = table time + successful final solve); meter presence counted; runtime table; prereg §7.15/§7.16 corrections, §7.17 reconciliation (§2 vs §4; scope = kinematic partition), §7.18 sand books probe; record §8 | Mac; suite 201; probe 2 runs × ~35 s | **G0 PASS on the reconciled criteria (§7.17), scoped to the kinematic featureless partition; the gate call is Arik's.** Probe: tol 1e-7 cuts the 0.25 m sand books 0.46 → 0.02 % (21×), ss20 leaves 0.44 % → the fine-grid books are the solver's mass-balance error at a fixed absolute tolerance (a tolerance-dependent meter uncertainty, not a leak; sub-books differences not interpreted). Solver claims narrowed: no completed run used the `_mf9` budget; `_recss20` (the phase-start step) is the rescue lever. Transfer of the A3 skin to the host waits on Arik's routing decision (W3 keys §3.3) plus a partition check on that routing (loam + clay A3 at 1 m, minutes). Runtime, per event on 4 ranks: 0.25 m quarter-acre A3 = 0.8–7.1 h (5–12 h per storm-day); acre scaling unmeasured. Next: Arik's decisions (routing model; dense vs sparse), then W4 pre-registration incl. the dry-clay kernel-source gate and the sub-model→host handoff. |
| 2026-09-25 | decisions (Arik) | After the Codex review and the expounded options: (1) **G0 gate CLOSED — PASS** on the reconciled criteria, scoped to the kinematic featureless partition; host skin = A3 (2 mm top, growth 1.5, NZ 24) at either DX; no further G0 runs. (2) **Routing = kinematic `OverlandFlow` + kinematic pit sumps + sidecar spill rule** (W3 keys record §3.3 proposal), diffusive + berm as the fallback; plan §3.1/§3.4/§3.5/§3.7 amended (rev. 3.1); the two 1 m checks (capture, spill) pre-registered in W4a. (3) **Dense vs sparse by role**: validation cells and single-storm design checks dense; seasons, sweeps and acre runs sparse; a pre-registered dense-vs-sparse comparison opens W5 (§6 W5 row amended). | — | The G0 result transfers to the host without a new run under (2) (same routing). Next package: W4a (`docs/plans/2026-09-25-W4a-parflow-host-prereg.md`): ParFlow host adapter + H0 builder equivalence, H1 chunk equivalence/overhead, H2 capture, H3 spill, H4 dry-clay kernel handoff, H5 over-draw probe. |
| 2026-09-25 | W4a (pre-registered) | `docs/plans/2026-09-25-W4a-parflow-host-prereg.md` committed before any run: construction (G0 quarter-acre, A3, 1 m), the three-cell on-contour sump (zero-slope pit, FBz liner, Manning 1.0), spill rule, blocked-outlet segment, the H4 channel + `RadialRichards` N = 160 kernel source with vertical band placement, per-chunk retry ladder, gates H0–H5 with criteria and predictions | Mac | Running next; record `validation/sanity/W4a_parflow_host_gates__2026-09-25.md`. |
| 2026-09-25 | W4a (landed) | ParFlow host adapter (`network/pids_network/sidecar/parflow_host.py`) + coupler spill / adaptive chunk; gates H0–H5 + H3b run serially (each ≤ 2 min); two deviations logged before the affected gates (1: `OverlandFlowPFB` leaves `overlandsum` empty → rain as the constant BC, drain/spill as top-cell EvapTrans; `evaptranssum` nominal-DZ scaled under variable dz; 2: adaptive chunk rule for H3b); record `validation/sanity/W4a_parflow_host_gates__2026-09-25.md` | Mac, serial; suite network 95 + cases 201 | **W4a PASS on substance:** H0 builder = G0 to 0.001 pp; H1 chunked = monolithic to 0.005 pp at 1.08× (43 restarts); H2 pit captures 84 % of the edge loss, books 0.002 %; H3/H3b spill delivers the featureless hydrograph to 0.05/0.19 pp, ledger 3e-5, network at V_max; literal misses recorded (pond bound by 0.2 mm before the adaptive rule; 48 mL return after it); H4 dry-clay kernel handoff: 96 chunks, 0 retries, 20 s, books 0.05 %, kernel −150 → −0.73 m, **far-field share −20 % by day 2 with a dry ring at 0.88 m between the wall-fed and host-fed wetting** — the state-consistency risk measured, remedies to pre-register in W4b (far field one kernel radius beyond ρ; R_out > ρ); H5: EvapTrans sinks are unconditional (top cell to −1e6 m), the W3 cap + dry-out rule contain it. Codex review owed; then the W4b pre-registration (V2–V5, V8 on the reference boxes at 0.25 m). [corrected 2026-09-27 after the Codex review: **H3 and H3b FAIL as registered** — §4's pond bound is 0.065 m and H3 missed it by 3.7 mm (the 0.0685 m the record used was never registered); H3b's 48 mL "return" was an artefact of two clocks and its storm ran 0.93 % long; "captures 84 %" → the pit holds 1.19× the edge loss (the rest is infiltration the intercepted sheet flow would have fed); H5's booking of requested removal as capture is unsafe. W4a OPEN → next row.] |
| 2026-09-27 | review (W4a) | Codex review `validation/sanity/W4a_critical_review__2026-09-26.md` (seven findings, every one reproduced from the archived outputs without a new run: H3b's return replayed to the last digit and removed by one clock; the storm-crossing chunk; the H2 balance; the H4 sampling means; the H5 pressure range; the Ss term in `nl_function_eval.c`). Response: record §1–§7 corrected in place; coupler C1 (one clock: the host quantizes the chunk, interface assertions), C2 (schedule snapped to forcing switches; chunk rule on the extrapolated inflow), C3 (pond-only drain β = 0, spill after the drain, rejection ladder with host restore, soil extraction booked), C4 (Ss V Δ(pS) column, per-layer corrected EvapTrans checked every chunk, required meters raise, H1 requires H0); §3.4 rev. 3.2. Prereg §8: H3c (the spill gate on §4's literal criteria + exact forcing + cumulative runoff vs H1 ≤ 0.5 m³ + host/coupler agreement + no trip) and H5b (the production drain through two pulses and two rain-offs on a free-outfall segment) registered before running | Mac; suite network 103 (+1 xfail) + cases 201; 9 new tests incl. the collapsing mock and the ParFlow toy ladder | **W4a OPEN** pending H3c/H5b (rows below) and Arik's call. W4b unchanged in scope; its pre-registration gains the far-field sampling rule, the proposed-vs-accepted exchange gap and N for ≤ 2 mm. |
| 2026-09-27 | W4a confirmation runs (H3c, H3d, H5b) | Prereg §8.2–8.4 committed before each run (`4b93732`, `ccbc576`); record §8. H3c = the spill gate with C1–C4 on §4's literal criteria; H3d = H3c with a 5 % margin on the extrapolated chunk rule (C2′, registered after H3c missed the literal bound by 25 µm: the first-order predictor holds 0.3 d_s to ±0.7 %); H5b = the pond-only drain with the rejection ladder through two 0.3 d pulses and two rain-offs on a free-outfall segment | Mac, serial; 55 s / 55 s / 64 s for 116 / 120 / 127 chunks | **H3d PASS on all nine criteria** (pond 0.0643 m under the 0.065 bound; return exactly 0; rain 312.000; network at V_max; ledgers agree to 1e-14 m³; f_edge +0.065 pp vs H1; cumulative runoff never more than 0.25 m³ from the featureless curve; 0 rejections). **H5b PASS on all five** (no trip, no rejection, no soil-water booking; 3.0 m³ through the outfall; the only dry-outs are exact consumptions at −2 cm). H3c: eight of nine, the pond bound by 25 µm. Finding for the §7 spill-lag risk row: the three spill runs agree within 0.02 m³ through the storm and differ by 0.08–0.24 m³ in the first chunk after rain-off (schedule-sensitive, not monotone in the chunk length) — ±0.05 pp of noise on the featureless comparison, to be stated in W5. Codex review of record §8 owed; the gate call is Arik's; W4b not started. |
| 2026-09-28 | review (W4a confirmation) + gate call | Codex `validation/sanity/W4a_confirmation_review__2026-09-28.md`: recommends accepting W4a as a scoped host/sump mechanics gate (H3d 9/9, H5b 5/5, H3c's 25 µm miss preserved; 363 chunk logs, restart continuity, meters and interface gaps independently verified); five findings, every number reproduced here and all accepted (record §9): the "soil extraction" term is a policy diagnostic (25 mL of top-cell soil water moved at H5b's dry-outs while it read zero) → renamed `over_pond_on_trip`, H5b's conclusion narrowed to "no severe collapse"; the schedule spread has a domain-wide storage component (H3c − H3d: −0.119 m³ soil water, −0.060 in the half opposite the sump) → host discretization added as a cause, the ±0.05 pp labelled descriptive, matched featureless controls a W4b/W5 prerequisite; the 5 % margin validated at 1 m only; rejected runs kept overwriting `src<k>.pfb` → per-rejection inputs + `source_file` per row; switch times must lie on the host quantum → the coupler refuses others | Mac; suites network 104 + 1 xfail, cases 201 | **W4a CLOSED (Arik, 2026-09-28) as a scoped host/sump mechanics gate.** Carried into W4b as prerequisites: far-field sampling rule + state feedback; finite-volume exchange consistency after the network caps the sub-model flux; a local flux balance for drain provenance before the liner is dropped; matched featureless controls on the represented run's chunk schedule + a rain-off refinement check; the literal pond diagnostic (the margin's adequacy at 0.25 m is a prediction). Next: the W4b pre-registration. |
| 2026-09-28 | W4b (pre-registration DRAFT) | `docs/plans/2026-09-28-W4b-coupled-ladder-prereg.md`: the coupled ladder V2, V2b, V3, V5, V8, V4 on the reference boxes at DX 0.25 (DY 0.2 for the pad), the references' own vertical grid, matched featureless controls on each coupled run's chunk schedule, the far-field ring rule frozen with registered sensitivities on V2b only and V3/V8 held out, the two-part wall (entry gate) for V2b, the proposed-vs-accepted exchange correction, N for a first cell ≤ 2 mm, a box host check B0; criteria = §5's tolerances verbatim. Four construction decisions for Arik (§0): D1 keep the liner in dense mode (the pad columns are full-depth fill; an unlined sump line would infiltrate 40–70 % of S_drain directly), D2 the references' uniform 62.5 mm grid rather than the A3 skin, D3 the trench as the apex column i = 6 (the valley line is a cell face at DX 0.25), D4 split into W4b-1 (M1–M4, B0, V2, V2b, V3) and W4b-2 (V5, V8, V4 with a drywell segment) | — | DRAFT: nothing runs before D1–D4 are decided and the file is committed as final. Construction problems found while drafting: pad strips do not tile at DY 0.25; the host builder lacks TFG, hydrostatic IC, toe drop and pad strips; the entry gate is not wired into the coupler; no drywell segment kind exists. |
| 2026-09-28 | W4b (pre-registration FINAL for W4b-1) | Arik took D1–D4 as recommended ("Finalize the file, build the extensions with tests, and run W4b-1"). Prereg §0.1 records nine pre-run construction corrections found while checking the draft against the code and the reference metadata: the kernel at DX 0.25 is three columns for every channel (2 r_eq = 0.493 < 0.5) with the ring at 0.5 m → R_out 0.5, N 96; the network is the V1a chain (one segment per sump row; V2's last segment 0.6 m covers the diversion/berm fill); sumps on the catchment rows only, every sump spilling to the one exit cell beyond the line (the trough conveys within a chunk; a hop chain would hold ≈ 0.2 m³ at rain-off); a dense-mode rim rule (rim 0 once the segment is full — the W4a rim would retain 0.0475 m³ = 23 % of S_drain); the band starts below the top cell; `overlandsum` lanes as the host meter with B0a cross-checking the references' Manning meter; B0b chunked = the matched controls; the unlined flux balance = the sump columns' soil-water gain | — | Committed before any run; next: M1–M4 with tests, then B0a → B0b → V2 → V2b → V3 with matched controls, record `validation/sanity/W4b_coupled_ladder__2026-09-28.md`. |
| 2026-09-28 | W4b-1 (landed) | M1–M4 built with tests (`e6f39b6`); driver `parflow/cases/w4b_ladder.py`; B0a, B0b, V2 (+ unlined, refinement, A3), V2b (+ far-field sensitivities a/b/c), V3, each coupled run with a matched featureless control on its own chunk boundaries; record `validation/sanity/W4b_coupled_ladder__2026-09-28.md`; six deviations found by running and logged before evaluation (prereg §7-1…6: the rim trigger; the seepage-wall step controller; KINSOL's silent `INITIAL_GUESS_OK` on a steady state read as a stall; the full chain's return to the exit cell; the sub-model step controller's runaway; every booked overflow returns) | Mac, serial; ≈ 2 min per coupled pair after the fixes (26 coupled + control runs, 5 monolithic); suites network 116 + 1 xfail, cases 202 | **B0a PASS** (the builder reproduces the references' own meter to −0.02 % / −0.0004 %); **B0b** DX effect +0.07 % / +0.03 % on `overlandsum`, A3 skin +0.006 pp; **V3 delivery PASS** (CQ 2.862 vs 2.838, +0.8 %) but **plateau FAIL** (0.6 % vs 74 %: the reference's plateau is the sand fill's capillary retention in a near-saturated host, not drainable water); **V2 FAIL** by 0.002 m³ (0.187 vs [0.189, 0.231]; 0.2186 vs the twin's 0.2222 at rain-off, −0.032 in the recession); **V2b FAIL** high (arrest 0.89 S_drain vs 0.77). One mechanism: the submerged wall's head boundary against a Dirichlet ring leaks K_s × wall area × a 2 cm pressure mismatch into a saturated host, where the resolved fill has pressure continuity; the far-field rule moves V2b's deficit by −12 … +23 pp (rule stands, the finding). Every construction criterion passes on every run (books ≤ 1e-3, no trips, pond ≤ 0.016 m, exchange gap corrected to 1e-15, chunked = monolithic to 0.01 pp). **W4b-1 = FAIL on the ladder's banked targets V2/V2b, PASS on V3's delivery; open for Codex's review and Arik's call.** The plan-level lever is §3.3's submerged-wall boundary in the saturated regime, before V8/V4. |
| 2026-09-29 | review (W4b-1) | Codex `validation/sanity/W4b_critical_review__2026-09-29.md`: 5,180 chunks audited against raw files (no failed completion or broken restart), every meter and delta recomputed, six findings — all reproduced here and accepted (record §10): (1) the registered wall mapping generates exchange in hydrostatic equilibrium (−0.175 m³/d on a full loam trench, +0.78/−0.52 on a half-full one: the fill's D/2 head vs a fixed host band mean) → the §5.1 attribution to the host withdrawn, xfail-strict equilibrium tests added; (2) V3's recession delivery was an endpoint-rate rectangle (0.077) — the identity gives 0.107 vs the reference's 0.054 (97 % above), CQ 2.7545 at rain-off → §6 corrected, `outlet_vol` archived; (3) halving the chunks cuts the recession wet-wall loss 0.083 → 0.050 and lifts the end fill 85 → 94 % while ΔQ_gap moves 3 L, and the chain peaks at 98.0 % V_max → "not the chunking/liner/grid" withdrawn, V_max already missed in the storm; (4) capillary retention re-labelled a hypothesis (S(−0.05) = 0.82, the host's −0.02 gives 0.97–0.99); (5) the column storage change is not a flux balance; (6) variant (c) changes inventory too, "conductor not a store" withdrawn, per-segment diagnostics now archived. Corrections: 9 pairs not 13, deviation rows 5–6, dry-out counts, V2b storm loss 37 % not 8 % | Mac; suites network 117 + 2 xfail, cases 202 | **W4b-1 FAIL retained; B0a, B0b, V3's delivery unchanged.** Proposal (record §11): W4b-1b, a diagnostic package — an equilibrium-preserving wall mapping (both sides averaged over the same layers, or depth-resolved contacts) registered with its tests first; convergence in the chunk on storage / exchange / pending / runoff and per-contact budgets + the sump column's face-flux balance (`PrintVelocities`) on V2, V2b, V3; the resolved fo6 rerun with a 1.5 d recession to decide the storage contract before V8; then V2/V2b/V3 re-registered as validation with unchanged targets; W4b-2 after. Arik's call. |
| 2026-09-29 | W4b-1b (pre-registered) | Arik approved the §11 proposal ("approved, pre-register W4b-1b and proceed"); `docs/plans/2026-09-29-W4b-1b-exchange-mapping-prereg.md` committed before any run: the consistent-reduction wall mapping (both sides of each contact averaged over the same host layers with submerged/dry thickness weights; per-layer source placement) with equilibrium/sign/magnitude/placement gates E1–E4 before any coupled run; the convergence set (V2, V2b, V3 × chunk levels 1, ½, ¼ + a sub-model step-cap run, each with its matched control; first-order acceptance on storage, submerged/dry exchange, pending, runoff) with the sump column's face-flux balance from `PrintVelocities`; the resolved fo6 rerun with a 1.5 d recession (deck knob `PF_REC_DUR`, tagged) to split the fill's retained water into saturated and under-suction parts and decide the storage contract before V8 | — | A diagnostic package (no target re-scored, no retuning); record `validation/sanity/W4b-1b_exchange_mapping__2026-09-29.md`; W4b-1c (validation re-registration with unchanged targets) after it. |
| 2026-09-29 | W4b-1b (landed) | Record `validation/sanity/W4b-1b_exchange_mapping__2026-09-29.md`. M6 the layer-consistent wall mapping (same host layers and weights on both sides of each contact, the wet contact through the fill's own capillary fringe, per-layer placement) + E1–E4; M7 face velocities and the sump column balance; M8 deck knob `PF_REC_DUR`; the convergence set (V2, V2b, V3 × chunk levels 1, ½, ¼ + the sub-model cap; V2 unlined), every summary rebuilt from the archives; the resolved fo6 with a 1.5 d recession at ss20; three deviations logged (the fringe contact; F1's lever and CQ cadence; the top cell's overland inflow) | Mac; 13 coupled + 13 control pairs ≈ 25 min on three rungs; fo6 5 min; suites network 125 + 2 xfail, cases 203 | **E1–E4 PASS** (zero exchange in five hydrostatic states where the W4b-1 mapping gave −0.18 … +2.19 m³/d; ±0.313 m³/d per 5 cm vs analytic 0.271; the annulus conductance to −0.00 %). **C1 FAIL** on the pads (the submerged-wall exchange and end storage: d2/d1 = 3–10, the recession leak halving per refinement, V2 +0.059 → +0.030, V2b +0.080 → +0.027 m³) while V3 converges within the schedule noise (CQ to 0.01 %; the criterion lacked a floor); the sub-model cap moves nothing. **C2:** V2 enters its band at every level (0.190–0.198 vs [0.189, 0.231]); V2b's storm leak persists (+0.107 … +0.128) with its sign still opposite to the reference's gain — the vessel is pinned at the rim by capture while the ring sits 6–10 mm below its hydrostatic head (the box drains toward the pad), whereas the resolved fill's level follows the pressure field and its surroundings feed it (F1 fields: soil +0.1135 at the wall, +0.1203 at 0.5 m, fill +0.1015, its top −0.021). **C3:** the liner passes 0.000 m³ on every lined run (drain provenance settled), unlined 0.0125 m³ = 6 % of S_drain (D1's fear of 40–70 % refuted); the column closes on V3 (0.2 %), not on the pads (the trapezoid meter cannot resolve 0.03 m³ through 0.05 m² faces). **F1:** the resolved fill freezes from 0.9 d at 0.739 S_drain = 0.425 free water below the box's water table (0.16 m deep in the fill; the toe seep sheds 1 L per 0.6 d) + 0.313 in the sand's capillary fringe + 0.051 saturated toe fill, no matrix supply — neither registered prediction; the network outfall's lip at the toe bed (0.4–0.5 m below that table) is half of V3's plateau miss. **Package: mapping PASS, convergence FAIL (a coupling finding), contract decided in substance; stops for W4b-1c's registration** — a within-chunk feedback of the wall exchange on the vessel level, the outfall lip tied to the toe water table, V3's plateau target as the drainable-above-table fraction (reading i), a C1 floor, the C3 meter; then V2/V2b/V3 with unchanged targets. Open for Codex and Arik. |
| 2026-09-29 | review (W4b-1b) | Codex `validation/sanity/W4b-1b_critical_review__2026-09-29.md`: all 12,818 accepted chunks audited against native logs and raw PFBs (every restart exact, meters to 4e-9 m³), 518 chunks' face dictionaries checked against the raw velocities, the phase exchanges / outlet integrals / contact differences / F1's partition and late velocities rebuilt; eight findings — all reproduced here and accepted (record §8): (1) the E-gates flattened the terrain; under the terrain-following grid the ring columns stand 0.019–0.031 m above the axis and the mapping compares local-depth layers, so a common water-table elevation reads as a drier ring, +0.156 m³/d on the half-full loam chain → "not a mapping error" withdrawn, a sloping-host equilibrium test added xfail-strict; (2) the 0.476 plateau target double-counted the toe (0.425 + 0.313 + 0.051 = 0.789); the disjoint partition is 0.380 / 0.308 / 0.051 = 0.7385, the water table 0.1875 m not 0.16, no observation operator → the target and the lip rule withdrawn; (3) the unlined "liner flux" +0.0125 m³ is net UPWARD over the run (storm net −0.0063 down, gross down 0.0104 = 5 % S_drain; the column ΔS 0.0118 not 0.032; the lined face ~1e-7, not 0.000) → "6 % direct infiltration" withdrawn; (4) V3's C1 misses are litres (3.3 L, 2.1 L = 2.9 / 1.9 pp of capacity), not mL/µL, the recession delivery moves 15 % L1 → L4 under a stable final CQ, `evaluate_c1` had an unregistered 1e-4 floor and `pass_` omitted the sub-cap check (fixed) → C1 FAIL on all three rungs, "converged except noise" withdrawn, "halving" → ratios 0.80/0.64, 0.80/0.42; (5) the 6–10 mm late-storm offset is a minority of V2b's leak: head − far 0.197 / 0.212 m at 0.1 d, 71 / 65 % of the storm loss by 0.15 d, the dry contact never opens (the radial sub-model has no rain-fed vertical input) → §4 rewritten, the recirculation account a hypothesis; (6) the water-table lip is not derived from the resolved outlet: the TFG face rule gives a 0.11875 m zero-flux jump across the toe face, seen exactly in F1 at every fill layer, while the network drops the toe 0.354 m; (7) F1 is almost stationary, not frozen (0.22 L lost 0.9 → 2.1 d), a decaying matrix supply persists (0.0155 → 0.0006 m³/d), F1 stays partial reproduction / failed flow criterion; (8) the pad column balance kept (residuals 0.022 m³, not removed by right-endpoint quadrature). Prereg §6 deviation 4; the dry far field and s/u sums now archived by the driver | Mac; suites network 126 + 3 xfail, cases 203 | **W4b-1b: mapping PASS on the flat host only, C1 FAIL on all rungs, the storage contract characterized but not decided — retained as a failed diagnostic.** Way forward in Codex's order (record §8, Arik's call before anything is registered): the elevation transfer in the contact mapping gated by a sloping hydrostatic test, and the represented toe reconciled with the discrete reference face (the sub-model's missing vertical input as a third candidate); the storage observation operator and the receiving-boundary law before any plateau target; within-chunk feedback tested on its own, the capture cap registered separately; convergence with absolute per-quantity tolerances, then validation with changed observables labelled. |
| 2026-09-29 | W4b-1c (landed) | Prereg `docs/plans/2026-09-29-W4b-1c-contact-elevation-toe-feedback-prereg.md` (committed before any run; §7 deviations 1–7); record `validation/sanity/W4b-1c_contact_elevation_toe_feedback__2026-09-29.md`. M9 the elevation transfer in the contact mapping (the terrain-following face rule dℓ(sin a + sin b)/(cos a + cos b) along the fill's row; `elevation=True`); M10 the toe reconciled (the discrete profile: 0.11875 at the toe; the outfall lip at the toe row's top-cell centre, 0.150 below row 18; a chain at rest holds 0.380 S_drain); M11 the storage observation operator (sub-cell water table, free water vs fringe; the reference's free water 0.382, fringe 0.308 at 0.9 d); M12 the controlled-head drain-downs (deck knob `PF_IC_PFB`/`PF_IC_LABEL`, `_ic<label>`); M13 the conservative Picard feedback; M14 the convergence set with absolute tolerances and a measured schedule probe (L2p); the W4b-1b dry-contact defect fixed (no dry band layer → no dry contact) | Mac; 18 pairs ≈ 1.3 h wall on three rungs, 4 E5 runs, 2 + 2 drain-downs; suites network 141 + 2 xfail, cases 204 | **As registered: E5a FAIL (both hosts) — but E5a′ exact on the featureless FO host (velocities 1e-17): the rule is ParFlow's; what fails is the flattened sump line's missing along-line gravity (3e-3 m/d up-valley) and the pad's non-integrable diversion row (85 mm in 0.05 d); E5b FO PASS / pad FAIL; T1 PASS; P1 ratio clause FAIL (step noise); T2a FAIL (the antecedent clay takes the full fill in 0.1–0.3 d, no lip plateau; both toes pass 0.04 m³; the represented wall half as fast as the resolved); T2b PASS (trivial); C1′ FAIL on all three rungs — V3 by 0.5 L on its delivery's phase split (nine of ten quantities converge: end storage 3 µL, plateau 3e-5), V2/V2b on the arrest (0.184 → 0.191 → 0.197; 0.178 → 0.195 → 0.202) and the storm leak; every validation reading diagnostic (V2 in band at L2/L4, V2b above at every level, V3 CQ −1 % of the reference, V3's plateau 0.3829 vs the resolved free water 0.3821 inside the changed band [0.332, 0.432]).** The pads' chunk dependence located: the one-chunk capture lag holds the vessel's storm level a chunk's wall loss below the rim (6.7 mm of head L1 → L4) and the wall converts millimetres into litres; the feedback removed the wall's own lag (V2b's recession leak 67 → 10 L) and cannot reach the inflow's. Proposal (record §7): the capture handed to the network within its chunk (the drain's request, reconciled after the host chunk; the intake law unchanged), then the set again; W4b-1d for the sub-model's vertical input and its dry-soil wetting rate; the host boxes' discrete gravity decided before W5. Open for Codex and Arik. |
| 2026-09-29 | review (W4b-1c) | Codex `validation/sanity/W4b-1c_critical_review__2026-09-29.md`: 17,220 chunks audited against native logs and raw PFBs, all four E5 fields and both T2 runs rebuilt, the Picard and phase-split series and the column balances recomputed; eight findings — all reproduced here and accepted (record §8): (1) T2b was scored on the whole-domain surface exit; on the registered toe-face meter the `low` fill passes 0.0062 m³ = 5.4 × the limit → **T2b FAIL, the lip law reported as falsified**; the `full` toe passes 0.018 (surface exit 0.040) vs the represented 0.042 → "both toes release the same volume" withdrawn; (2) the T2 twins unmatched (a 31 L initial pond on the resolved side; conventions 0.95 vs 1.0; θ change −0.41 vs the proxy −0.19) → "half the wall rate" withdrawn; (3) the feedback accepted 8 chunks above its 2 % tolerance on V2b L1 (six recession chunks at 4–6 %, 5–34 L each) and the net recession exchange hides ±100–140 L of alternating gross — the sign flips in 14/16, 27/31, 56/60 recession chunks and in 18/19 WITHOUT the feedback, amplitude growing to ±25 L per chunk → "the feedback removed the wall's lag" withdrawn, the sequential wall coupling's recession oscillation a stability problem to address first; (4) the capacity deficit (4.6 L at L1) is the chain's axial conveyance of the captured through-flow to the overflowing end segments, not "a chunk's wall loss" (0.06 L) → the capture-lag mechanism demoted to a hypothesis; (5) the same-chunk intake proposal underspecified (the request is coupled to the solve it would feed; an empty vessel would take V_max/2 under the post-solve cap) → replaced by a bounded diagnostic design; (6) the continuation past E5a's and P1's stop rules did not satisfy the registration (deviation 10; everything after E5a exploratory); the loop circulations 0 / 0.0089 / 0.025 m (featureless FO / sumped FO / pad) put the defect inside the modelled system; (7) the plateau match is consistency (the lip and the target from the same F1 archive), the operator's corner case (a table inside the deepest cell) fixed; (8) units (3.4 mL not 3 µL; 0.10 / 0.16 L not mL), the recession delivery misses the trend clause too, "nine of ten" and the runoff tolerance overstate, P1 ran 10/288 d not 0.05 (deviation 8), the pad column balances unresolved (43/50 %, 33/31 %) | Mac; suites network 141 + 2 xfail, cases 204 (+ the corner-case test) | **W4b-1c FAIL retained; T2b corrected to FAIL; the exploratory status of everything after E5a stated.** Way forward in Codex's order (record §7): the feedback's convergence policy and the recession oscillation's stability; capture timing alone on fixed histories with a joint intake/network solve; a consistent host geometry and an independent receiving-boundary test on matched twins before physical validation; only then the wall's vertical input / dry-soil law. Arik's call. |
| 2026-09-29 | W4b-1d (pre-registered, built, mock-gated; STOPPED at its registered stop rule) | Prereg `docs/plans/2026-09-29-W4b-1d-feedback-acceptance-wall-stability-prereg.md` (`d53c00b`, before any build; §7 deviations 1–5); record `validation/sanity/W4b-1d_feedback_acceptance_wall_stability__2026-09-29.md`. Item 2 of the W4b-1c review's order: (M15) the feedback's acceptance policy with the interface state (V_mid, the far band pressures) as the iterate — iterate 0 = the sequential scheme, the booked iterate's residual fresh from its own outputs, one PRESSURE scale on both sides of the wall (0.2 mm; the registered volume scales admitted a 0.42 mm head error per chunk and missed P1′ at 1/1152 — deviation 3, re-registered), Aitken relaxation, the chunk halved at the limit then flagged; (M16) the same loop through the host (the far boundary at the host's END pressure, the host restored between iterates with tagged provenance); (D2) a linear two-node model: the sequential differences alternate with ratio −(g·r_c + g·dt/C) exactly, the conductive part chunk-independent, the plain interface iteration diverges for G > 1 and Aitken converges (3, 3, 3, 6 iterations at G = 0.5, 2, 5, 20 — the 6 a registered miss, deviation 1: the clamp floor), END damps a stiff ring (0.0000) where MID rings (−0.909), both schemes first order (ratios 0.50 / 0.49); (M-mock) on a responding mock with gain 2 the sequential coupler flips sign at 100 % of transitions with a growing envelope and the loop makes a smooth decay (0 flips after chunk 2, 0 flagged, the ledger closed) at 3.35 iterates per chunk — but ONE chunk takes 7 against the registered ≤ 6 (the clamp floor again, deviation 4): **M-mock FAILS on one clause of six and the §5 stop rule ("no ParFlow") is applied as written; the run set is built (`--gates W4b1d`, `evaluate_c1d`) and NOT run**; (D1, archives only) the pads' recession alternation grows at every chunk level (ρ 1.32 / 1.17 / 1.08 loam, 1.32 / 1.19 / 1.08 clay; the ≥ 1.3 clause misses at L2/L4), saturating at 1.1–1.8 m³/d; ρ(L4)/ρ(L1) = 0.81 / 0.82 → CONDUCTIVE as registered (refinement is not a remedy, R3 closed; the fit ρ ≈ 1.0 + 15·dt shows a conductive part at the threshold plus a capacitive part); the loop-gain estimator VOID (−1.00 everywhere: an identity of the wall's law on an alternating series, deviation 5); V3 0 flips. Resume needs Arik's re-registration: (a) the M-mock clause → "flagged 0, counts reported" (recommended), or (b) the Aitken guard. Suites: network 138 + 19, cases 204. |
| 2026-09-29 | W4b-1d (re-registered on Arik's call, run set landed) | Prereg §7 deviations 6–8 (the M-mock count clause → "flagged 0, counts reported"; R-A's iterate histories archived for flagged chunks only; the host's dump near-miss retry: ParFlow dumped 7.15e-7 d before its last step at one L4 chunk, the meter caught it, the rung is re-run with a shorter first step). Record §8 (`validation/sanity/W4b-1d_feedback_acceptance_wall_stability__2026-09-29.md`): **R-A** the policy alone keeps the loam pad's recession alternation (flip fraction 0.933, ρ 1.32, ±1.7 m³/d — the prediction); **R-B PASS** — the interface loop through the host gives a smooth recession (1 flip in 17, the physical sign change; alternating amplitude 0.0000 m³/d; 0 flagged; books 1.2e-4); R-C/R-D clean at L2/L4 (0 flagged, 1.6–1.7 iterates per chunk); **R-E FAIL on one clause of five** — the clay pad's recession is smooth too (2 flips, 0.0000) but 1 of 270 chunks is flagged in the recession and 3 at the dry clay's first wetting (residuals 15–88 × the 0.2 mm scale after 8 iterates and two halvings: the loop does not converge where the host's within-chunk response is largest; which component is not archived — a build item); **R-F PASS** (V3 L1 vs W4b-1c: 0.81 L / 0.05 L / 0.00046 on the gated quantities, the recession delivery −1.7 L reported); **C1″ FAIL on gap_m3 alone** (the 1 L trend clause at the runoff noise floor, excluded from the tolerance by registration) with exchange_wet_rec / dS_network / pending converged across L1–L4 to 0.2 / 0.2 / 0.1 L (W4b-1c's recession exchange spanned 15 L and changed sign); the storm leak's growth with refinement untouched (65 → 78 → 87 L; W4b-1c 69 → 81 → 88): the storm-side chunk dependence is the capture timing, W4b-1e. Diagnostic, no claim: the loam pad's arrest converged across L1–L4 (0.2049 / 0.2053 / 0.2052 m³, above its band; W4b-1c 0.1775 → 0.1947 → 0.2022), the clay pad's 0.2011 inside its band. Built: `evaluate_w4b1d_runs`, `sensitive_chunks_1d`, `pf_logs.dump_time/dump_at`, `DUMP_RETRIES`, `host_dump_retries`. Suites: network 158 + 3 skipped + 2 xfailed, cases 205, host with ParFlow 12. Commits f00ac20, 1109ed6 and the landing commit. |
| 2026-09-30 | review (W4b-1d) | Codex `validation/sanity/W4b-1d_critical_review__2026-09-30.md`: the six pair summaries rebuilt from the archives, 5,056 accepted native chunks audited (complete final solves, dumps at the chunk end, bit-identical restarts, exact paired schedules; source discrepancy 1.4e-17 m³), the phase storage changes, gross exchange, capture / return budgets and iteration costs recomputed; the call — R-B and R-F PASS, R-E and C1″ FAIL kept; a substantial numerical improvement (the loam recession's alternation gone in the GROSS exchange: chain-net split 4.77 L loss / 0.53 L gain; the column balances −0.28 / −0.10 / −0.06 L) that does not establish capture timing as the storm drift's cause, the clay failure's mechanism, or readiness for physical validation — adopted. Seven findings, all reproduced from the archives and accepted (record §9): (2) HIGH `dS_network_m3` is the whole-run ledger = the END INVENTORY; the recession's own storage change is −9.25 / −9.99 / −11.92 L (spread 2.67 L, differences growing 0.74 → 1.93 L) — reported beside the gate, `gap_m3` is whole-run runoff; (3) HIGH capture timing is a hypothesis, not the established cause (the host feedback changes the actual capture / return / spill fluxes: capture 1023 → 1227 → 1377 L, returns 756 → 948 → 1090 L across the levels while the arrest is constant within 0.44 L) — W4b-1e to discriminate by fixed-history ablations; (4) HIGH the clay flags read as "the tolerance not met within the algorithm and budget" (final residuals 1.06 / 88.2 / 62.0 / 14.9), the host-response attribution withdrawn; the halving confound (the previous chunk's pending volume enters the halved chunk at ×2 the rate per halving: 11.94 L in 8.0e-4 d = 14.9 m³/d) logged; per-iterate archives + a reproducible chunk-start state + a replay of the flagged windows made the prerequisite before any solver change; (5) MEDIUM the §0 formula −(g·r_c + g·dt/C) is the pure conductive case only (capacitive: 1 − g·dt/C_h — +0.75 at g·dt/C_h = 0.25, −0.2 at 1.2; both: a second-order recurrence, `sequential_roots`) — docstring corrected, test added; deviation 1's stop-rule reading recorded as a departure from the literal §5; (6) MEDIUM the C1″ runoff trend clause is missed by 0.182 L (d1 1.237 L, d2 0.924 L), "the noise floor" withdrawn (W4b-1c's L2p 1.265 L was under the old coupling), the tolerance untouched; (7) MEDIUM units in §8.7 (0.4368 L and 0.0878 L, not mL; W4b-1c's spread 24.7 L), L4 38.2 L (23 %) above the band's upper edge; interface evaluations 510 / 855 / 1591, 643, 470 (2.02 / 1.71 / 1.60, 2.38, 1.81 per chunk) beside the retained-attempt means. Prereg §7 deviation 9; `reported_no_claim` in `W4b1d_gates.json` (`dV_rec_m3`, `capture_m3`, `feedback_evaluations`); the record's originals kept with dated corrections at §0, §2, §8.1, §8.4, §8.6, §8.7. Pathway adopted (record §9.3): (1) the bounded diagnostic prerequisite, (2) W4b-1e as a capture-timing experiment (fixed-history ablations, analytical capacity cases, a coupled loam confirmation), (3) W4b-1f geometry / boundary before physical inference, (4) then the discrepancy measurement. |
| 2026-09-30 | W4b-1d-diag (landed) | Prereg `docs/plans/2026-09-30-W4b-1d-diag-iterate-archive-replay-prereg.md` (`572ff53`, before any build; §7 deviations 1–6); record `validation/sanity/W4b-1d-diag_iterate_archive_replay__2026-09-30.md`; runs `~/parflow-runs/w4b1dd/`. The bounded diagnostic prerequisite of the W4b-1d review's pathway (item 1): M17 the per-iterate archive of every attempt incl. discarded ones (190-component interface vectors, residuals, the limiting component, ω, proposal / accepted exchange, wet / dry weights, contact kinds, drain scaling, capture / pending, return / spill, the host run name); M18 a chunk-start checkpoint (coupler, sub-models, host incl. the carried native step) with `run(start=, schedule=)` and a fresh-host `restore_from`; the clay pad's flagged windows replayed. | Mac, ParFlow 12; X0 the clay V2 L1 re-run (270 chunks, 456 s, 643 iterates archived), X1 the two window replays, X3 four `hold_rate` spans, X4 two tight-tolerance replays; network 165 + 3 skipped + 2 xfailed, cases 205 | **A1 PASS** (643 = 270 + 373), **R0 PASS** (bit-identical to the W4b-1d archive), **R1 FAIL as registered → PASS on the one re-run** (the replay's end time clipped the last chunks' first attempts, deviation 5; the checkpoint is sufficient: 224 iterate records equal), **F1 held 3 of 4** (the pending's delivery rate held under halving converts rows 19 and 21 into convergence, improves 254, worsens 22), **T1 FAIL-INCOMPLETE** (every window book within 0.1 L — exchange ≤ 40 mL — but four chunks do not converge at 0.02 mm in 32 iterates: a floor of 0.05–0.4 mm; no bound claimed). Readings: the flags are limited by the far band-layer pressures at 0.41–0.47 m (first wetting) and on segment 0 (rain-off), never a fill head; no discrete switch inside any attempt (the wet-fraction indicator is continuous, deviation 4); the clamp does not bind (P-c not held, 5.7 % at the floor); the halving is non-monotone (the attempt before the last halving better at 3 of 4 flags). Candidates for a separate registration, none applied: a host-solver tolerance check, the halving's delivery rule, keeping the best attempt. Nothing physical changed; R-E's FAIL stands. |
| 2026-10-01 | review (W4b-1d-diag) | Codex `validation/sanity/W4b-1d-diag_critical_review__2026-09-30.md` (untracked): A1, R0 and the corrected R1 confirmed independently (the gate summary recomputed; 41 common arrays identical; 1,386 archived evaluations over nine runs and 316 accepted chunks audited against the native solves, source totals within 5.82e-17 m³); six findings, every number reproduced from the archives (record §10; prereg §7 deviations 7–11; the record's originals kept with dated corrections at §0, §1, §4.2, §5, §6, §7). (1) T1 compared the BOOKED LAST iterates, not the registered minimum-residual reference for an unconverged chunk (rows 17 / 18 / 25 / 254: minima 0.222 / 0.042 / 0.109 / 0.077 mm at iterates 4 / 26 / 31 / 29 against 0.314 / 0.376 / 0.109 / 0.083 booked) — relabelled, T1 FAIL-INCOMPLETE kept, no trajectory reconstructed. (2) `replay_ledger` migrated unconditionally (a double count on a fresh ledger: A_tight 0.0620 m³ for 0.000218) — the ledger carries `ledger_version` / `runoff0` / `subsurf0`, migration only without them, tested. (3) the archive's E / Ew / Ed / F are post-correction (X0 row 4 a0 it1: gap 399.8 mL with E = accepted; 8 such records) — schema 2 keeps the proposal, the dry contact kind and the per-segment full state; X0's archive immutable. (4) narrower wording: the clamp binds on 11 of 141 window-A relaxations and 9 / 3 / 13 / 9 of 31 updates in the unconverged tight attempts (0 on the retained flagged attempts); the partly-wet band layer changes within attempts of rows 19, 21, 22 (a kink the indicators do not monitor); 'a floor' → observed residual behaviour over 32 iterates; X4's schedule subtracted timestamps (0.003271000000000003 vs 0.003271; now the archived dt, X4 kept as run); row 17 iterate 4: inputs within 3.1e-14 m, the host's outputs 0.0868 mm apart — sensitivity. (5) the replays show sensitivity, not a bound (window A's end inventory −35 mL, pending +3 mL, row 25's delivered pending +4.2 mL); F1's 3 of 4 overlaps. (6) best-attempt acceptance withdrawn as a candidate (different discrete problems). A replay never overwrites a run directory from here. | no ParFlow run; `test_w4b1dd_diag.py` 6 → 10; suites network 169 passed + 3 skipped + 2 xfailed, cases 205 | **Adopted:** A1 / R0 / R1 PASS, F1 held as sensitivity evidence, T1 FAIL-INCOMPLETE, R-E and C1″ FAIL in force; the flagged chunks examinable and reproducible, their cause not identified, their effect not bounded. Next in the review's order: one bounded host-tolerance diagnostic from the checkpoints of rows 17, 21, 254 (the archived dt, pending, host restart, carried step, network and radial states fixed; only the host's nonlinear tolerance tightened by pre-declared factors; native step histories archived), and W4b-1e's isolated capture-timing experiment (not gated on the clay's R-E) — Arik's call which first; W4b-1f / W4b-1g before physical inference. |
| 2026-10-01 | W4b-1d-tol (landed) | Prereg `docs/plans/2026-10-01-W4b-1d-tol-host-tolerance-prereg.md` (`01e4331`, before any build; §7 deviations 1–8); record `validation/sanity/W4b-1d-tol_host_tolerance_diagnostic__2026-10-01.md`; runs `~/parflow-runs/w4b1dt/`. The Codex W4b-1d-diag review's practical step 2, approved by Arik ('proceed with codex's order'): from X0's ORIGINAL chunk-start checkpoints of rows 17, 21, 254 the retained attempt replayed as ONE forced chunk (the archived dt, the pending, the host restart incl. the carried step, the network and radial states, the interface settings held fixed), at the registered host tolerance and with ONLY the host's nonlinear residual tolerance tightened ×0.1 / ×0.01 / ×0.001, each also under an ulp perturbation of the chunk length (X0's timestamp difference); M19 `ParFlowHost(tol_factor=)` (every ladder rung scaled; 1.0 bit-identical) and the host row's native KINSOL record (`pf_logs.kinsol_steps`; archive schema 3). | Mac, ParFlow 12; 24 one-chunk replays (22 completed, 2 infeasible: row 21 at ×0.001, ParFlow aborting on every rung); `test_w4b1dt_diag.py` 5, `test_pf_logs.py` +2; suites network 174 passed + 3 skipped + 2 xfailed, cases 207 | **B0 PASS** (FAIL as registered on its names clause — a checkpoint replay restarts the host's restore counter, names repeat up to the offset 16, deviation 3 — PASS on the one re-run, bit-identical to the first; every iterate's residual, the end inventories and every host run's native step table equal to X0's with difference 0.0), **B1 PASS** 24/24 (every native step at f × the rung's tol; pfidbs differ on ResidualTol and the rung's own keys only, deviation 8). **Decision reading: 'no reading'** as registered (the ulp pair diverges at the registered tolerance on row 17 only — iterate 4, 1.025 mm; rows 21 / 254 reproduce to < 1e-9 m). Readings beyond the rule: (1) P-1 held — tightening ×100–1000 is infeasible at first wetting with the present inner solver (row 17: Newton at its cap of 200, 46–131 step-length stops, ladder rungs 1–3, wall 8 → 199 s; row 21: rung 3 at ×0.01, ParFlow aborts at ×0.001), free at rain-off (row 254: 24 native steps, Newton max 5 → 18); (2) P-2 held at row 254 — flagged (14.9) at the registered tolerance, CONVERGES at ×0.1 (0.257) with a stable history at ×0.01 / ×0.001: the inexact solve is the rain-off flag's cause — and NOT held at row 21 (chattering 51 / 82 at ×0.1 / ×0.01): the tolerance is not that chatter's cause; (3) H2's prediction not held — under the tightened tolerance the stressed solves diverge from IDENTICAL inputs at iterate 0 (row 17: 0.19 / 0.40 / 0.10 mm; row 21: 42.8 / 0.004 mm), the rain-off solves stay reproducible; the dt′ run at row 17 does not converge at the registered tolerance (3.14 flagged vs X0's 0.677): the registered convergence there is one path; (4) the chunk's books move ≤ 1 mL (17), ≈ 5 mL (21), ≈ 3 mL (254). Deviation 7: ParFlow's abort kills the driver through pftools' sys.exit (recorded as infeasible; a completion pass ran the missing replays). Candidates for a separate registration, none applied: a recession-only ×0.1 host tolerance on the clay ladder; a solver-CONFIGURATION diagnostic for the first-wetting solves (Jacobian / preconditioner / line search / step control); the relaxation / sub-model accuracy experiment for row 21; the abort robustness. Nothing physical changed; no gate, target or tolerance changed; R-E's FAIL stands. Next: W4b-1e (the pathway's step 3) or one of the candidates — Arik's call; Codex review first. |
| 2026-10-02 | review (W4b-1d-tol) | Codex `validation/sanity/W4b-1d-tol_critical_review__2026-10-01.md` (untracked): the diagnostic evidence accepted (the gate JSON recomputed identically; the 21 baseline interface evaluations' raw fields equal to X0's; 155 evaluations of the 22 completed replays audited; 225 native logs / 3,276 steps read); five findings, every number reproduced from the archive (record §9; prereg §7 deviations 9–13; the record's originals kept with dated corrections at §0, §1, §2, §3, §4, §5, §6). (1) 'the tolerance is excluded as row 21's cause' / 'as a remedy contradicted' / 'gets WORSE' turned a failed intervention into a causal exclusion — narrowed: tightening alone did not resolve row 21 within the registered budget (mechanism unresolved, the host not excluded); row 17 'unresolved sensitivity at substantial cost' (both perturbations converge at every tightened factor; the sampled spreads 0.19 / 0.40 / 0.10 mm against 1.03 are not matched-state estimates; the H2 miss stands on its ×0.01 clause); row 254 kept as local intervention evidence with its limits. (2) 'IDENTICAL inputs' not literal: the interface vectors bit-equal, the source field at roundoff (7.1e-14 / 2.0e-13), the restart identical, and three of the five divergent pairs differ by a RETRY PATH (r21 ×0.1: the dt′ rung-1 attempt dumped at 0.0007850036 d before 0.000786 d, rejected rightly, the dump retry's first step 2.9e-5 d retained; the end pressure fields 75.677 mm apart, 42.8 in the sampled far pressures) — H2 measures the complete host driver's sensitivity; the evaluator now records each pair's native inputs. (3) H1's native totals omitted the discarded rungs and dump retries (r17 ×0.01 207 → 233 steps, ×0.001 592 → 943 / 13,427 → 24,448 Newton; r21 ×0.1 128 → 140, ×0.01 160 → 229 / 43 → 101 stops) — both scopes reported; 'infeasible at ×100–1000' → EXPENSIVE (every row-17 replay completes, wall 8 → 199 s, no threshold registered), infeasible at row 21 ×0.001 only. (4) B1 counted distinct tolerance values not steps (r17_f1_dt: 5 runs, 28 steps), accepted missing evidence, exempted the rung keys, paired the retained pfidbs only; B0 permitted absent tables — the clauses rewritten (every log's every step, the evidence required, the ladder keys validated against the host's own rule, every pfidb paired by restore index, B0 completeness): 225 logs / 3,276 steps / 225 pfidbs, 0 bad, both gates PASS unchanged (B1 on the amended rung-aware rule). (5) the H1 'capture' column was the end pending, not the delivered input (11.933928 vs 11.932547 L at row 17; at row 254 ×0.1 the new capture −0.106 mL, return +1.146, spill +0.106) — the books as distinct quantities. Pushback: none on the facts; two wordings kept with their limits (row 254 'the cause of THIS chunk's flag' as intervention evidence; row 17 neither 'improved' nor 'worse'). | no ParFlow run; `W4b1dt_gates.json` regenerated (gate values identical; the landing's kept as `W4b1dt_gates__landing_2026-10-01.json`); `test_w4b1dt_diag.py` 5 → 7; suites network 176 passed + 3 skipped + 2 xfailed, cases 207 | **Adopted:** B0 / B1 PASS, 'no reading' as registered, P-1 held as the signature, P-2 held at 254 / not at 21, H2 a registered miss; R-E, C1″, T1 keep their failures. Next in the review's order: W4b-1e's isolated capture-timing registration (prescribed common host-pressure and capture histories, equal total admission, explicit pending accounting, only the handoff timing varied; the end-capacity safeguard kept); the recession ×0.1 host tolerance an optional, separately registered candidate to be tested over a matched recession; any first-wetting solver work to start with the controlled host-only comparison (frozen forcing and restart fields, a matched native schedule), not a configuration ladder. Arik's call. |
| 2026-10-02 | review (W4b-1e prereg) | Codex `validation/sanity/W4b-1e_prereg_critical_review__2026-10-02.md` (untracked) reviewed the registration `a7d9b80` before any build: six findings, every number reproduced from the W4b-1d archives and on the network solver (record `validation/sanity/W4b-1e_prereg_review_integration__2026-10-02.md`; prereg §8 amendments 8-1…8-8, the originals kept with markers). (1) The history is JOINT (C, Ψ): two crossed-history cases added at S = L4 (a 2 × 2), the attribution Δ_C / Δ_Ψ / interaction reported; outcome 2 renamed "history dependence; small direct handoff effect on these prescribed histories" — it does not justify M20 and does NOT show the lag irrelevant in the coupled system (the feedback paths are removed by prescribing the histories); the prediction stands. (2) The one-sided network re-solve of M20's reconciliation is NOT conservative — the review's 7 L / 10 L / 3.5 L case reproduced on `NetworkSolver` (V_end 7.000, overflow 3.000, the re-solve 3.500 / 0, the host −0.5 L: a 3.000 L spurious gain; `_host_step` applies the provisional overflow and exchange before the read-back): a TWO-SIDED pass registered (the network under D, the host restored and re-run under D with the re-solve's O′ / E′; consistent iff D′ = D to 1e-9 m³; else halve; at the limit flagged with `reconcile_gap_m3` booked and counted in CC-0), B6a–c with joint host / network meters, C ≈ 15 min. (3) The storm delivery ≠ the storm capture: captured 1015.148 / 1220.939 / 1373.118 L vs delivered 1011.819 / 1218.629 / 1372.536 L, pending at rain-off 3.329 / 2.310 / 0.582 L; §0's "capture + spill" was delivered + spill (2481.9 / 2499.1 / 2512.7 → captured + spill 2485.201 / 2501.446 / 2513.295 L), corrected in place; the phase books with delivered = captured + pending_start − pending_end registered; "equal total admission" withdrawn (conservation of the prescribed capture instead; the handoffs' storm admissions differ by the rain-off pending, reported); M20's restart with P0 written. (4) A0-a's identity contract made explicit (the W4b-1d ledgers lack `pending0` / `runoff0` / `subsurf0` / `ledger_version`, required on the re-run; `wall_s` excluded; no silent intersection); the schedules = the archived retained dt (`diff(times)` unequal on 250 / 497 / 995 chunks, ≤ 5.3e-17 d); the self-history path bit-exact, the overlap path with a 1e-12 m³ tolerance; the boundary `0.6 + 1e-9` (L1's 0.6000000000000008 drops a −0.021 L chunk under `≤ 0.6`); A0-b read before A1 with a stop. (5) The numerical floor ε = A1-a's measured discrepancy (its 2 % = 1.31 / 1.74 L vs the 2.093 L threshold); every clause read with its margin; "inconclusive" registered with precedence; flag companions (`max_iter` 16); the midpoint-Ψ decision set if δ_mid > ε. (6) M20 labelled a joint timing-and-capacity-treatment change; B5 with the clamp and the accepted exchange (a full vessel with net gain, an availability-limited loss — the solver accepts 1 L of 2 L requested from an empty vessel); B7 per segment; the capture residual archived in m³ (`_archive_iterate` scales every component by tol_p); |·| and non-finite = FAIL; CC-2 keeps C1″ for comparability and adds the recession's own drawdown (9.248 / 9.990 / 11.918 L), the phase balances and the same-level change from A0 with the criterion |ΔE_rec| ≤ 0.161 L, |Δ drawdown| ≤ 2.670 L (the coupled spreads). Pushback: none on the facts; the throughput ratio stays a reported prediction, not a decision clause. 15 ablations ≈ 30 min in four lanes (+ ≤ 25 min conditional). Nothing built or run; no threshold, prediction or physical setting changed. |
