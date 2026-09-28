# W4b — the coupled validation ladder (V2, V2b, V3, V5, V8, V4) on the reference boxes — PRE-REGISTRATION (2026-09-28, FINAL for W4b-1)

**Parent:** represented-network plan rev. 3.2 (§5 ladder, §3.3–3.6, §9.1) after the W4a gate (CLOSED 2026-09-28 as a
scoped host/sump mechanics gate; record §6/§9 list what carries here). **Status:** FINAL for W4b-1 (Arik, 2026-09-28: "Finalize the file, build the extensions with tests, and run
W4b-1" — the four decisions of §0 taken as recommended; §0.1 lists the construction corrections made at
finalization, before any run). **Runs on:** this Mac, native ParFlow v3.15.0, serial. **Vehicle:** `ParFlowHost` + `Coupler`
(W4a) extended per §3. **Record:** `validation/sanity/W4b_coupled_ladder__<date>.md`. **Reviewer:** Codex on the
record (and on this file if Arik wants it reviewed before the runs).

## 0. Decisions (taken by Arik 2026-09-28 as recommended; the recommendation text is kept as written)

- **D1 — the liner in dense mode.** Plan §3.4/§9.1 (rev. 3.1) drop the liner at DX ≈ w ("the column is mostly
  soil and its bottom exchange is the network's wall exchange"). For the pad trenches (V2, V2b, V8) the column
  is full-depth FILL, not soil, and the sump line's footprint is 0.25 × 4.2 m = 1.05 m²: an unlined column
  would infiltrate pond water directly at the soil's rate — up to 0.09 m³ over a storm in clay and 0.15 in loam,
  40–70 % of S_drain (0.21 m³) — a second exchange path the references do not have, because in the reference
  the fill's bottom exchange IS part of its wall exchange, which the radial sub-model already books over the
  full wetted perimeter 2D + w. **Recommendation: keep the liner in both modes**; the trench footprint's
  surface intake is the drain, its subsurface exchange is the sub-model; register ONE unlined counterfactual
  (V2 clay) with the local top-cell flux balance Codex asked for, informative. If you prefer §9.1 as written,
  the prereg's V2/V2b predictions change and the local flux balance becomes a criterion.
- **D2 — the host's vertical grid.** The references use a uniform 0.0625 m grid with NO skin. G0 showed the
  partition moves 3 pp with the skin at 1 m. **Recommendation: the host uses the reference's own vertical grid**
  (NZ 16 × 0.0625 m at H = 1; NZ 48 for the RC columns) so that the coupled-vs-resolved comparison isolates
  the feature representation, not the skin; the A3-like profile (2 mm top, growth 1.5 to 62.5 mm) is run as ONE
  registered sensitivity (B0 and V2 clay), informative. The alternative (A3 everywhere) confounds every rung
  with the skin effect the references do not contain.
- **D3 — the trench column at DX 0.25.** NX 12 puts the reference's valley line x = 1.5 m on a cell FACE, so the
  0.25 m-wide trench cannot be one column centred on it; two columns would double its direct rain (0.3 m³ over a
  storm — more than S_drain). **Recommendation: one column, i = 6 (x 1.5–1.75 m), as the tilted-V apex** (zero
  cross-slope; the left plane 1.5 m, the right 1.25 m; the contributing area 2.75 × 4 m as in the reference,
  f_c = 1). The 0.125 m offset of the valley line is stated as a construction difference.
- **D4 — package split.** W4b runs as two sub-packages with review between: **W4b-1** = the builder/coupler
  extensions (§3 M1–M4), the box host check B0, then V2 → V2b → V3; **W4b-2** = V5 (segmented daylighting),
  V8 (two storms) and V4 (the drywell, which needs a new segment kind, M5). The plan's W4 row budgets 6–10 d for
  the whole ladder; the split keeps each review under a week of work.

### 0.1 Finalization corrections (2026-09-28, before any run; each checked against the code and the reference metadata)

1. **Kernel footprint at DX 0.25.** The draft's "five columns" for the pad channels was wrong: 2 r_eq = 2 × (2 × 0.65 +
   0.25)/2π = 0.493 m < 0.5 m, so the kernel (centres within ρ) is the sump column and its two neighbours (i = 5, 6, 7)
   for EVERY channel here (D 0.3: ρ = max(0.25, 0.27) = 0.27 → the same three columns). The far-field ring one cell
   beyond ρ is the two flanking columns (i = 4, 8) at 0.5 m from the axis → **R_out = 0.5 m for every sub-model**, and
   N = 96 gives a first cell of 1.82 mm (r_eq 0.247) / 1.86 mm (r_eq 0.135) ≤ 2 mm. Sensitivity (c) "R_out doubled" =
   the far field sampled at the columns 1.0 m from the axis (i = 2, 10) with R_out = 1.0 m.
2. **The network is the V1a chain, not one segment.** One channel segment per sump row (DY 0.2), linked head-driven
   (K_f 864, link length DY), as W1 validated on fo7 (V1a +6 %). V2/V2b: 18 segments of 0.2 m (rows 0–17) plus one
   of 0.6 m (rows 18–20: the fill's diversion/berm reach, no sump) = the 4.2 m footprint; V_max per segment ∝ L with
   Σ V_max = S_drain (n_f,eff = 0.210/(0.25 × 0.65 × 4.2) = 0.308). V3: 19 segments of 0.2 m (rows 0–18) and the
   toe outfall over the dropped row (z_out = the toe row's bed, L_end = DY, K = K_f — V1a's outfall). A single
   segment cannot carry the along-fill conveyance limit that sets fo6's plateau.
3. **The sump line and its exit.** Sump cells = the apex column over the CATCHMENT rows (0–18) only. The two fill
   rows on the diversion/berm strips (19–20) stay ordinary host cells (their own rain, ≤ 0.03 m³ over the storm, of
   which the reference's fill captures only the pre-fill fraction ≈ 0.004 m³). **Every sump spills to the one exit
   cell beyond the line** — V2/V2b: the diversion cell (19, 6), which routes to the spillway gap as in the
   reference; V3: the toe cell (19, 6) — not to the next sump: the trough conveys a surface excess to its end in
   seconds (Manning at 2 %: 4 m in ≈ 40 s ≪ a chunk), and a hop-by-hop chain would hold ≈ 0.2 m³ in transit at
   rain-off. A segment without sump cells returns its overflow to the exit cell.
4. **Dense-mode rim rule (a registered change to the W4a spill contract, for this package).** The rim is d_s
   (0.05 m) while the segment under a sump cell has capacity, and **0 once that segment is full**: a full trench is
   not a pit — in the reference the full fill's top is the sloped surface and the excess runs off. Under the W4a
   rule the 19-cell line would retain 19 × 0.05 m × 0.05 m² = 0.0475 m³ at rain-off (23 % of S_drain, 2.3 × V2's
   tolerance) that the reference delivers to the gap. Prediction: the coupled runs end with ≤ 0.002 m³ in the sump
   ponds. The chunk rule keeps its d_s = 0.05 m (the pit's capture capacity within a chunk is unchanged).
5. **The exchange band starts below the host's top cell** (the pond/liner cell): layers with centres in
   (t_top, D_wet]; on the uniform grid 0.0625–0.65 m = 9 layers for the pad channels, 0.0625–0.30 m = 4 layers for
   D 0.3. A source into the lined top cell would pond and be re-captured.
6. **Meters.** The host's Q_gap / q_edge = ParFlow's `overlandsum` at the edge row summed over the lane's columns per
   chunk (exact interval sums; the gap lane = the 0.5 m spillway = columns 0–1 at DX 0.25, 0–7 at 0.0625). B0a
   also computes the references' own meter (the Manning reconstruction on the saved frames,
   `feature_analysis.lane_edge_flux` / `overland_edge_flux`) and reports both against the banked numbers.
7. **B0b chunked** = the matched featureless controls of V2 (pad clay) and V3 (fo8 box) — the same runs, no
   separate rung. B0b monolithic and the A3-skin sensitivity run on their own.
8. **The unlined counterfactual's flux balance** (D1) = the sump columns' soil-water gain per chunk (Σ over their
   layers) beside the drain, for the lined and the unlined run.
9. **Sensitivity (b)** (uniform layer weights) is a null on the uniform grid of D2; it is run once for the record.

## 1. Questions

1. Does the represented trench in a coarse host (DX = w = 0.25 m) reproduce the banked feature effects of the
   resolved 0.0625 m references — storage identity and capture (V2), the soil→fill entry leg (V2b), intake +
   conveyance + re-feed to a free toe (V3), the natural return path (V5, informative), two-storm re-wetting (V8),
   exfiltration against host capacity in dry and wet clay and loam (V4) — within the tolerances plan §5 fixed?
2. Which far-field rule for the wall sub-model (weights, location, R_out) is used, chosen how, and does a
   held-out rung confirm it? (W4a H4: the kernel-cell mean is contaminated by the kernel source itself.)
3. Is the coupling finite-volume consistent when the network caps the sub-model's flux (the proposed-vs-
   accepted gap), and does the host's chunk schedule leave the feature effects readable (matched controls)?

## 2. Construction (fixed before running; per the D1–D3 recommendations unless Arik decides otherwise)

### 2.1 The host (every case)

| Item | Value | Why |
|---|---|---|
| Domain | the reference box: L 3.0 m (x), W 4.0 m (FO, RC) or 4.8 m (pad), H 1.0 m (RC: 3.0 m) | plan §5: "on the 3 × 4 m reference boxes at host DX = 0.25 m" |
| Grid | NX 12 (DX 0.25); NY 20 (DY 0.2, FO/RC) or 24 (pad; the 0.2 m diversion and berm strips must tile); NZ 16 × 0.0625 m (RC: 48) per D2 | dense mode; the references' strips and vertical grid |
| Terrain | tilted-V, SX 0.05 toward the apex column i = 6 (D3), SY 0.02 down-valley; Manning 0.05 s m^-1/3; terrain-following grid ON for FO/pad, OFF for RC (as each reference); toe drop 0.35 m on the last row for fo6/fo1 cases; pad strips (catchment 3.8 + diversion 0.2 + berm 0.2 at +0.05 + pad 0.6 at grade 0.10, gap 0.5 m on the left) from `pad_geometry.py` at DY 0.2 | the reference constructions (`feature_trench_tiltedv.py`, `pad_geometry.py`) |
| Faces | x, y_lower, z_lower no-flow; y_upper SeepageFace (FO; inert per the FO record) / FluxConst (pad, RC); top `OverlandFlow` | as the references |
| Initial condition | hydrostatic, water table at z = 0.35 m (FO, pad); uniform ψ = −150 m (dry) / −3.3 m (wet) for RC | as the references (`HydroStaticPatch`) |
| Soils | clay θr 0.098 θs 0.459 α 1.5 n 1.25 Ks 0.148; loam 0.078 0.43 3.6 1.56 0.25 (m/d) | the references |
| Solver | Ss 1e-6, analytic Jacobian, tol 1e-6, EtaConstant 1e-3, PFMG, Krylov 20/2, NL MaxIter 200, Growth 1.3; W4a's per-chunk retry ladder; base unit 1e-6 d | the references + W4a |
| Storms | pad/FO: 0.5 m/d × 0.6 d + 0.3 d recession (rain 3.6 m³ FO, 4.32 pad); fo7-type 0.3 + 0.2 d; RC ref 0.6 + 0.3, long 1.2 + 0.3; two-storm 0.5 m/d on [0, 0.3) and [0.5, 0.8) d to 1.1 d; every switch on the 1e-6 d clock | the references |
| Sump | the trench column i = 6 over the CATCHMENT rows (0–18; §0.1-3), zero slope both ways, Manning 1.0 s m^-1/3, **liner FBz 1e-6 under the top cell (D1)**, d_s 0.05 m while the segment has capacity and 0 once it is full (§0.1-4); every sump spills to the exit cell (19, 6) (the diversion cell for the pad; the toe cell for FO) | plan §3.4; W4a; §0.1 |
| Chunking | nominal 5 min while raining, 30 min dry; adaptive Δt ≤ 0.3 d_s / (1.05 · q_rule) on the extrapolated inflow; snapped to every rain switch; one clock; rejection ladder armed (p_trip −10 m, 1 → 0.5 → 0); pond-only drain (β = 0) | W4a C1–C3, C2′; at DX 0.25 the sump cell's intake ≈ 0.5 × 1.5/0.25 + 0.5 ≈ 3.5 m/d → 5 min |

### 2.2 The network per case (storage is a VOLUME — plan §1: S_drain is taken from the reference's own vessel)

| Case | Segments | V_max per segment | Outlet | Rim |
|---|---|---|---|---|
| V2 clay / V2b loam (sb3 amputated) | the chain (§0.1-2): 18 × 0.2 m + 1 × 0.6 m = 4.2 m, w 0.25 (grid-effective), D_eff 0.65 m (above the water table; the fill below it is host saturated zone), n_f,eff = S_drain / (w D_eff L) = 0.210 / 0.6825 = 0.308, K_f 864 m/d, bed = local surface − 0.65 | Σ 0.210 m³ (bp0_clay_amp8.64: 0.2101; a2_sb3_amp864: 0.2098; loam: 0.2101 / 0.2098) | Blocked | local surface |
| V8 open (sb1) | the same, L 4.6 m, daylighting on the pad: FreeOutfall at the pad end (z_out = the pad surface at the trench end; L_end = DY) | 0.230 (scaled by L) | FreeOutfall | surface |
| V8 amputated | as V2 | 0.210 | Blocked | surface |
| V3 (fo6, clay, toe drop) | the chain: 19 × 0.2 m (rows 0–18), w 0.25, D 0.3, n_f,eff = S_drain / (w D L) = 0.114 / (0.25 × 0.3 × 3.8) = 0.400, K_f 864, bed = local surface − 0.3 | Σ 0.114 (fo6 S_drain) | FreeOutfall over the dropped row (z_out = the toe row's bed, L_end = DY, K = K_f — V1a) | local surface |
| V5 (fo1, clay, natural daylight) | **8 segments of 0.5 m** along y, linked head-driven (K_f 864), each with its own rim = the local surface (TFG) and its own sump cells (2 rows each); no outlet | 0.116 total (fo1) | none (return by overflow above each local rim) | local surface |
| V4 (RC) | channel L 4 m, w 0.25, D 0.3 at the top (z 2.7–3.0) + a **drywell** segment (M5: a vertical segment, plan area 0.25 × 0.2, depth 2.7 m, the same fill) at y 3.8–4.0, linked to the channel's end | channel from the RC vessel; drywell n_f 0.43 × 0.25 × 0.2 × 2.7 = 0.058 | none (closed box) | surface |

### 2.3 Wall exchange (plan §3.3, §3.5; W2 freeze; W4a H4 remedies)

- One cylindrical `RadialRichards` per segment at r_eq = (2D + w)/2π (channels); for the drywell a **stack of
  radial slices** by depth band (M5), each at r_eq of the plan section, wall head hydrostatic in the fill.
- **N for a first cell ≤ 2 mm** (plan §3.5): D 0.3 channels r_eq (2 × 0.3 + 0.25)/2π = 0.135, R_out 0.5 m →
  **N 96** (1.86 mm); the pad channels r_eq (2 × 0.65 + 0.25)/2π = 0.247 (D_eff), R_out 0.5 → **N 96** (1.82 mm);
  drywell slices r_eq = √(0.05/π) = 0.126, R_out 0.5 → N 96 (§0.1-1 corrects the draft's 0.75 m / N 128). Soil = the
  host's soil, h_s = 0 (as the host). Sub-model closure and ΔS = wall − far printed per chunk.
- **Kernel** ρ = max(DX, 2 r_eq): 0.27 m (D 0.3) and 0.493 m (pad) → in both cases the sump column and its two
  neighbours (§0.1-1). The exchange is spread uniformly over the layers whose centres lie in the segment's wetted
  depth band below the top cell (§0.1-5; V2: 0.0625–0.65 m; V3/V5: 0.0625–0.30 m).
- **Far-field rule, FROZEN (question 2):** Dirichlet at the **thickness-weighted mean pressure over the band in
  the RING of cells one cell beyond ρ** (centres between ρ and ρ + DX from the axis: columns 4 and 8 of the
  segment's rows), sampled at the chunk start; **R_out = the ring distance = 0.5 m** for every channel here
  (§0.1-1), which satisfies W2's "R_out ≥ 0.5 m". Registered sensitivities, run on V2b ONLY (the
  exchange-sensitive rung) after its primary result is recorded: (a) kernel-cell mean instead of the ring;
  (b) uniform layer weights instead of thickness (a null on the uniform grid, §0.1-9); (c) the far field at
  1.0 m (columns 2 and 10) with R_out = 1.0 m. Selection criterion: the primary rule stands unless a sensitivity moves V2b's deficit by
  > 2 pp of S_drain (plan §4: "delta moves < 2 pp across the range"); if it does, the rule is NOT switched — the
  sensitivity is a finding and the rung is scored on the primary rule. Held-out check: V3 and V8 are scored on
  the primary rule only, never used to choose it.
- **Entry gate (V2b; M2):** the wall is split into its submerged part (wall BC `head` = half the submergence,
  area × wetted fraction; fill → soil) and its dry part (wall BC `seepage` at h_ae,f = −0.069 m, area × (1 −
  wetted fraction); soil → fill only where ψ_wall ≥ h_ae,f), two sub-models per segment; the dry-wall inflow
  is booked into the network and its host-side sink distributed over the kernel band. Ω_geom = 2π/ln(ρ/r_w)
  is the cross-check's only; no fitted coefficient (plan §4).
- **Proposed vs accepted exchange (M3):** the coupler carries per segment the sub-model's proposed flux, the
  network's accepted flux (after the availability cap) and their cumulative gap; when the cap binds, the
  sub-model's chunk is re-advanced with the accepted flux as its wall boundary (a Neumann wall) so its state
  and the network agree. Criterion in every rung: cumulative |gap| ≤ 1 % of cumulative exchange AFTER the
  correction (the uncorrected gap reported).

### 2.4 Matched controls and the chunk schedule (W4a §8/§9 finding 2)

Every coupled run is paired with a **featureless control on the same host, driven through the same chunk
boundaries** (the coupled run's recorded `times` replayed: same rain, same restarts, no sump/network). The
ladder's deltas (ΔQ_gap, ratios, R differences) are formed against the MATCHED control at DX 0.25, and compared
with the reference's deltas at 0.0625. One **rain-off refinement check** (V2 clay): the coupled run and its
control with the nominal chunk halved (2.5 / 15 min); the change in ΔQ_gap is reported (prediction ≤ 0.02 m³).

## 3. What is built (TDD; mock tests without ParFlow; the toy integration test with `PARFLOW_DIR`)

- **M1 host builder:** `HostConfig` gains the reference-box options — terrain-following grid, hydrostatic IC
  (water table), y_upper face type, toe drop, pad strips (via `pad_geometry.py`), explicit uniform `thick`,
  `band_depth` from the segment; the initial storage from the actual IC field (checked against ParFlow's frame 0);
  per-chunk edge-row `overlandsum` and sump-column soil water in the rows. Test: the featureless box at DX
  0.0625 built by `build_host_run` reproduces the reference deck's baseline numbers (B0a below) — the builder
  equivalence check, as W4a H0 did for G0.
- **M2 entry gate in the coupler:** two-part wall (`_wall_bc` → wet + dry sub-models); mock tests: a dry fill in
  a wet loam host gains water through the dry wall only where ψ_wall ≥ h_ae,f; a full fill loses it; books close.
- **M3 exchange gap:** ledger terms `exchange_proposed`, `exchange_accepted`, `exchange_gap` (uncorrected) and
  `exchange_gap_after`; the flux-wall re-advance of the wet sub-model when the cap binds (`RadialRichards` gains a
  ('flux', q) wall condition and state save/restore); mock test with a nearly empty segment. **Coupler dense-mode
  options:** `d_s_full` (§0.1-4), `return_to` for sump-less segments (§0.1-3), the far-field option table (M4).
- **M4 far-field ring rule:** `Kernel.ring_cells(ρ, DX)`; thickness-weighted `psi_far`; an option table for the
  three sensitivities. Test: on a synthetic field the ring mean ignores the kernel cells.
- **M5 drywell segment** (W4b-2): kind `drywell` in `geometry.py` (V_max = n_f × plan area × depth; wetted wall
  by level; a stack of radial slices); mock tests for filling, the hydrostatic wall heads, and closure.
- **Matched-control driver:** `drive_schedule(host, times, rain)`; the rain-off refinement variant.
- **Driver** `parflow/cases/w4b_ladder.py --gates B0,V2,V2b,V3,V5,V8,V4` → `~/parflow-runs/w4b/<gate>/`,
  `<gate>.json`, `<gate>.npz` (chunk rows, coupler ledger, network series, sub-model diagnostics).

## 4. Gates (criteria fixed here; every number reported whether or not it passes)

| Gate | Run | Criteria | Registered prediction |
|---|---|---|---|
| **B0a builder equivalence** | the featureless pad (clay) and fo8 boxes at the references' own DX 0.0625 through `build_host_run`, monolithic | Q_gap = 3.708 and q_edge = 3.456 m³ within **0.5 %**; books ≤ 0.5 % | within 0.1 % (only the base unit and run names differ) |
| **B0b the host at DX 0.25** | the same two boxes at DX 0.25 (NZ 16 uniform), monolithic; chunked = the V2 / V3 matched controls (§0.1-7) | informative: Q_gap and q_edge vs 0.0625 reported; chunked = monolithic within 0.5 % of rain; books ≤ 0.5 % of rain (plan §7) | DX effect ≤ 5 % on Q_gap (the gap is two cells at 0.25) and ≤ 3 % on q_edge; A3-skin sensitivity (D2) +2–4 pp on the partition, informative |
| **V2** clay amputated trench | pad sb3, clay, the storm; coupled vs its matched control | **ΔQ_gap ≈ S_drain (3–7 %), ± 10 %** (plan §5): ΔQ_gap ∈ [0.189, 0.231] m³ against the reference's 0.217 / 0.223; the network holds V_max to 1 %; books ≤ 0.5 %; pond ≤ 0.065 m literal; no accepted trip; exchange gap ≤ 1 % | ΔQ_gap 0.21–0.225 m³ (the identity is built in; the clay wall takes 0–7 %); the unlined counterfactual (D1) +0.05–0.09 m³, informative |
| **V2b** loam amputated trench | pad sb3, loam; the entry gate live | **arrest = 0.77 × S_drain, ± 10 % of the deficit**: arrest ∈ [0.747, 0.793] × 0.210 = [0.157, 0.167] m³ against the reference's 0.16 (deficit 22.7–23.4 %) | deficit 15–30 %: the dry-wall leg is the first exercised soil→fill flux; a miss on the LOW side (deficit < 15 %) means the gate's C_d = K_s Ω/ℓ is too small; the three far-field sensitivities run here |
| **V3** fo6 toe drop, clay | FO box, toe drop, FreeOutfall; coupled vs control | **CQ = 2.83 m³ (24.8 × S_drain) ± 20 %**: [2.27, 3.40]; **vessel plateau ~74 % in recession, within 15 pp**: V/S_drain at 0.9 d ∈ [0.59, 0.89]; books; pond; gap | CQ 2.4–3.1 (V1a's conveyance +6 %); plateau 0.70–0.80 |
| **V5** fo1 natural daylight (informative, plan §5) | 8 linked segments, local rims; coupled vs control | **CQ_toe = 4.46 × S_drain ± 20 %**: [0.41, 0.62] m³; **profile shape**: net exchange sign by segment — intake over the upper ~2.8 m, exfiltration (overflow return) over the last ~1 m | CQ_toe 0.35–0.60; the return appearing in the last 2 segments; a miss means the return path needs a seepage-face treatment (plan §5) |
| **V8** two-storm, pad | sb1 open and sb3 amputated, clay, two pulses | **open: storm 2 / storm 1 delivery = 1.22 ± 0.15; vessel ≥ 0.98 full in the gap; blocked: storm-2 gain ≤ 0.02 × storm-1 (≤ 0.05)** (plan §5); interpreted only if the exchange gap ≤ 1 % (Codex 2026-09-28) | ratio 1.15–1.35 (the dry-wall leg re-wets faster than the reference's); vessel 0.97–1.0; blocked gain 0.01–0.03 |
| **V4** RC drywell (W4b-2) | clay & loam × dry & wet, ref storm (long storm informative); coupled (channel + drywell) vs the free-outlet control | **ordering + signs**: R_coupled > R_control (reference +30–53 %); clay dry > clay wet (+23–25 %); loam \|dry − wet\| < 5 %; magnitudes reported | coupled/control +20–60 %; clay dry vs wet +15–35 %; loam < 8 %; the drywell's exfiltration in dry clay is where the far-field rule matters most — the held-out check |

**W4b-1 PASS** = B0a, V2, V2b, V3 within their criteria (B0b informative). **W4b-2 PASS** = V8 and V4 within
theirs (V5 informative). A rung failing on books, pond or the exchange gap is a construction failure (fix,
re-register); failing on its banked target is a representation finding (no re-run without a registered change).

## 5. Standing diagnostics and tripwires (every run)

Books ≤ 0.5 % of rain (plan §7) with `resid_ss` beside it; the literal pond peak against 0.065 m; rejections,
accepted trips, `over_pond_on_trip` (a policy diagnostic, W4a §9); the sump top-cell pressure minimum; retries
per the ladder ≤ 5 % of chunks; far-field share I_far / I_wall per segment per chunk (W4a: −0.20 at 2 d was the
contaminated-kernel value; the ring rule is predicted to hold it within ±0.05 over a storm); sub-model closure
≤ 1e-8; exchange proposed / accepted / gap; the matched control's schedule identity (same `times`, same rain to
1e-9); every meter required (a missing file raises). Interface gaps (host vs coupler ledger ≤ 1e-9 of rain) are
reported as accounting checks, distinct from the physical residual.

## 6. Order, cost, stop rules

W4b-1: M1–M4 with tests → B0a → B0b → V2 (+ control, + unlined counterfactual, + refinement check, + A3
sensitivity) → V2b (+ control, + three far-field sensitivities) → V3 (+ control) → record → Codex → Arik.
W4b-2 after that review: M5 → V5 → V8 → V4. Predicted cost: a 12 × 24 × 16 box is 4.6k cells (1/90 of the
0.25 m quarter-acre), ≈ 0.5–1 s per chunk plus start-up → **≤ 5 min per box run**, ≤ 15 min per RC column;
W4b-1 ≈ 15 runs ≈ 1 h of ParFlow. A run beyond 3× its prediction is reported as a cost finding; a chunk failing
the whole retry ladder stops the rung (as W4a).

## 7. Deviations (logged as they happen, before the affected gate is evaluated)

1. **2026-09-28, before any run (M2–M4 mock tests): the rim rule's trigger.** §0.1-4 says the rim is 0 "once the
   segment is full". A segment with a live wall exchange is never exactly at V_max at the chunk boundary (it gains or
   loses within the chunk), so the binary test would leave the W4a rim in place on a nearly full trench. The rule as
   built: the rim is d_s where the (unscaled) drain takes the whole pond over the chunk, and d_s_full = 0 where the
   drain is capped by the segment's remaining capacity (`Coupler(d_s_full=0)`): the water the trench cannot take is
   surface excess that runs along the trough. When the drain takes the whole pond the rim is immaterial (nothing is
   left above it), so the two readings coincide except on the nearly-full trench, where the built rule is the
   intended physics. The chunk rule keeps d_s = 0.05 m. Registered here before B0a.
2. **2026-09-28, after B0a/B0b and 15 chunks of V2/V2b/V3 (killed, restarted from scratch): the seepage wall's step
   controller.** Profiling the coupled loop (prereg §6 predicted ≤ 5 min per box run; the first chunks ran at
   ≈ 14 s each, ≈ 1 h per run): 103 of 104 s over nine chunks were the sub-models, and the DRY (seepage-wall) models
   took 14,568 steps each against 593 for the submerged ones. Cause: `RadialRichards.step` re-solves a closed seepage
   face with a no-flow wall and returned the SUM of both solves' Newton counts, which `advance_to` reads as a hard
   step (≥ 8 → × 0.7) on every closed-face step, so the step never grows. Fix: the step control sees the accepted
   solve's count only. The converged physics is unchanged (both are backward-Euler steps of the same equations; the
   old controller merely took ≈ 25× more, smaller, steps); sub-model closure and the W2/W4b tests are unchanged. The
   three rungs in flight (15 chunks each, no result read) were killed and restarted so every coupled realization runs
   the same controller. Registered before any coupled result is evaluated.
3. **2026-09-28, after the restarted V2 / V2b / V3 died at chunks 64 / 76 / 33 ("stalled on every ladder rung"; no
   result read): the completion guard on a steady state.** Every attempt of those chunks reached the chunk's end, and
   every KINSOL block in them shows zero nonlinear iterations and zero function evaluations with NO `KINSol return
   value` line. Cause (ParFlow's bundled `kinsol.c`, `KINSol` → `KINSolInit` → `KINInitialStop`, line 640): when the
   old pressure already satisfies the step's equations to 0.01 × fnormtol, KINSOL returns `KINSOL_INITIAL_GUESS_OK`
   (= 2) BEFORE its main loop and before the return-value print, and ParFlow's wrapper accepts the step
   (`kinsol_nonlin_solver.c`: success or initial-guess-OK → 0). On these shallow-water-table boxes the whole domain
   is saturated by t ≈ 0.06–0.1 d (B0's box-limited regime) and the ponds, sinks and edge outflow are steady, so
   every substep of a chunk is such a step; the G0/W4a guard (`pf_logs.phase_complete` = table time AND a successful
   final return line) read the silence as "no proof" and the retry ladder exhausted itself on four identical,
   correct runs (isolated reruns of V3's chunk 33: halving the source, dropping its top or band part, or dropping the
   rain each yields an ordinary 2-iteration solve; the exact steady state yields the silent accept with the
   pressure unchanged). Fix: `pf_logs.kinsol_returns` books a header block with a zero-iteration stats table and no
   return line as code 2 (`KINSOL_INITIAL_GUESS_OK`, already in `KINSOL_OK`); header-less logs are parsed as before;
   the G0/W4a verdicts are unchanged (every completed phase there ended on a printed success). The three rungs
   restarted from scratch. Registered before any coupled result is evaluated.
4. **2026-09-28, from the archived chunk files of the V2 / V2b runs that died in the recession (no result read): a
   full segment's overflow goes to the exit cell, like the spill.** On the blocked pad chain the full segments'
   levels follow the 2 % bed, so the head-driven links convey ≈ 2.8 m³/d down the fill (K_f A_w Δh/L = 864 × 0.1625
   × 0.004/0.2 — the reference fill does the same under its ponded surface), the lowest two segments overflow at
   2.4 and 0.2 m³/d, and under the W4a rule that return lands in their sump pits: the chunk rule then reads it as
   intake (54 m/d at row 17 against ≈ 6 m/d of surface arrival), the chunks lock at 22.6 s (3,400 per storm
   instead of ≈ 240), and the same water is spilled to the exit one chunk later. Rule as built: `return_to` = the
   exit cell for every segment (`Coupler(return_to=...)`, previously only for sump-less segments) — the surface
   excess of a full trench runs along the trough within a chunk (the §0.1-3 argument). Mass-neutral (the
   return reaches the same exit cell, one chunk earlier); it changes the chunk schedule and removes the one-chunk
   pit residence. V3 is unaffected (its return was 0). Registered before any V2 / V2b result is evaluated.
5. **2026-09-28, from the crash dump of the V2b rerun under §7-4 (died at 0.86 d, chunk 247; no result read): the
   sub-model's step controller ran away.** The dumped dry-wall model of segment 17 had its far boundary drop 0.30 m
   between two 30-min recession chunks (the host's ring band draining after rain-off: 0.42 → 0.12 m). At the chunk's
   normal sub-step (dt/64) the Newton absorbs the jump in 5 updates; after two ordinary failed steps the controller's
   "×0.7 on ≥ 8 updates of an accepted step" rule fed on itself — at a tiny step the saturated cells' Jacobian
   entries (dt × conductance, no storage term) vanish, the banded solve degrades, the line search crawls at 6–8
   updates, the step shrinks by 0.7 per step — until the 1e-14 d collapse guard fired (two failures in 16,378
   steps; the other 90 shrinks were on accepted steps). Fix: the step shrinks only on a FAILED step (halving; the
   grow rules unchanged). The dumped state now marches its chunk in 78 steps with no failure. Every accepted step is
   the same backward-Euler step as before, so the converged physics is unchanged. The V2 / V2b runs restarted from
   scratch (the §7-4 reruns in `~/parflow-runs/w4b_r4/` are kept as the crash evidence only).
6. **2026-09-28, from the ledger of the completed §7-4 V2 rerun (`w4b_r4`, kept as evidence; no criterion read as
   a result): the overflow return's bookkeeping.** The coupler's and the host's residuals differed by 2.3e-5 m³
   (5e-6 of rain; the interface criterion is 1e-9): the network booked 0.894401 m³ of overflow but the host was
   handed 0.894378 — the coupler returned a segment's overflow only if the segment still stood at its rim at the
   END of the chunk, so overflow booked during a chunk whose segment then drained (the wet wall) was dropped. Fix:
   every booked overflow returns. Also, from the same post-mortems: (i) a sub-model step cut short to land on the
   chunk's end no longer sets the carried step (a rounding-level final step would start the next chunk at 1e-15 d,
   where the saturated cells' Jacobian is degenerate); the march stops within 1e-12 of its target and lands on it;
   (ii) the exchange correction's re-advance touches the flagged segments only (it re-advanced every segment's
   models a second time whenever any segment was flagged — inert so far, the cap never bound on any run); (iii)
   the sub-model keeps the last 400 steps of its march for the crash dump. The V2/V2b reruns under §7-5 collapsed
   again (0.776 / 0.862 d, one failure each, a 7e-15 d step 0.007 d into the chunk with no prior failure — the
   offline march from the dumped state succeeds from any start); the instrumented reruns will show the sequence.
