# W4b-2r pre-registration — the resolved first-wetting comparison on the free-outlet dry-loam window: the water-limited contact with the capped wall (WL + M34) against a resolved reference under the same forcing, with free water, fringe, exchange, its distribution and soil storage measured separately

**Date:** 2026-10-14, registered before any build or run.

**Parent:** the W4b-2c record (`validation/sanity/W4b-2c_continuation__2026-10-13.md`, §8): FO read "admissible, stable
continuation", and "step 6 (the resolved first-wetting comparison) can be registered on FO with WL + M34 as the
construction". This package is the pathway's step 6 (the Codex W4b-2e review, §6):
- "Physical check, then ladder: a small resolved first-wetting comparison before complete dry-loam FO/RC and temporal
  refinement. Evidence required to continue: the flux distribution and onset/depletion timing agree within prospective
  tolerances, not just fewer flags."
- The W4b-2w prereg §8 pathway: "the resolved first-wetting check, with free water, fringe inventory, soil storage and
  layer exchange measured separately".
- The W4b-2n review: "Include a small resolved first-wetting comparison to test infiltration amount and timing: zero flags
  alone cannot validate a contact law."

**Approved by Arik 2026-10-14:** "Plesae proceed with step 6", on the W4b-2c progress report that ended: "FO: go to step
6, built with the water-limited contact and the capped wall."

**Status:** FINAL when committed. Deviations go in §7 before the affected gate or reading is evaluated. §7 deviation 1
(2026-10-14, in B, before any test or reading); deviation 2 (conduct, before R). **Landed 2026-10-14**
(`validation/sanity/W4b-2r_resolved_first_wetting__2026-10-14.md`): B passed as registered; R1–R3 complete; the combined
reading is **"disagrees"** on T2, T3 (from t_a), T5, T6a and T6b; T1 is unreadable (G-R2 1.03 % at 0.083 d); T4 agrees.
P1, P4, P7 and P13 hit; P2, P3, P5, P6, P8, P9, P10, P11 and P12 miss (P3 and P5 in direction).

**Label.** W4b-2r ("the resolved comparison"). **FO only.** RC is not read here: W4b-2c's decision 2 has RC diagnosed
first (its tol_p / max_iter-16 arm is independent and registered separately). **W4b-2 does not pass and W5-i is not
readable; both stand.** No earlier gate or reading is re-read. The represented side is W4b-2c's K run on FO, read only:
**no coupled run is made here and no represented setting changes.**

**Archive:** `~/parflow-runs/w4b2r/` (fresh). The W4b-2c archive and the banked reference
(`~/parflow-runs/trench_v1/`) are read only. Units: m³ unless stated; 1 L = 1e-3 m³; 1 mL = 1e-6 m³; rates in m³/d;
pressures in m; times in d.

**Not in this package:** RC; the rewetting phase (t > t_b); the complete dry-loam runs to 0.9 d and their temporal
refinement (the ladder); a finer resolved grid; any change to the represented construction.

## 0. What this package is

No represented dry-loam run has been compared with a resolved one. W4b-2c carried WL + M34 on FO from dry soil through
ponding onset, rain-off and rewetting, admissibly and stably, but against no reference. Its record §9 lists what that
does not establish: physical accuracy, the onset and depletion times, the storages.

**This package compares, on the window [0, t_b]:**
- **the represented side:** W4b-2c's K run on FO (`~/parflow-runs/w4b2c/K_fo/`, `W4b2c_K_fo.json`): WL + M34, from
  t = 0, under the controlled schedule;
- **the resolved side:** the banked free-outlet reference's own deck and construction (`rc_loam_dry_ctl`,
  `feature_trench_tiltedv.py`, 48 × 20 × 48 at 0.0625 m), re-run under the same forcing with dense frames:
  - rain at 0.5 m/d to t_a = 0.249984 d;
  - dry to t_b = 0.374982 d.

The deck already has these knobs, tagged: `PF_STORM_DUR`, `PF_REC_DUR` and `PF_FRAME_MULT`. **No deck code changes.**
The window covers:
- the first wetting of the empty trench;
- ponding onset;
- the depletion after rain-off.

The rewetting phase [t_b, t_c] would need a third deck phase. It goes with the ladder.

**Both sides are measured on the same terms (§2):**
- per trench row j = 0–18, the free water, the fill's matrix water (the fringe), the fill-to-soil exchange and its
  depth placement;
- per row, the onset and depletion times;
- the supply into the trench, the outlet, and the soil storage, total and near the trench.

**The comparison reads gated quantities against prospective tolerances (§3).**
- The gated quantities: onset timing; exchange; free water; the exchange's distribution along the trench and in depth;
  depletion.
- The rest is measured and reported for localisation, not gated.

Two sensitivity runs bound the reference's own numerical error:
- R2: half the time step;
- R3: the nonlinear tolerance / 100.

A gated quantity whose reference spread is not small against its tolerance is "unreadable", not passed.

**What a pass establishes:** on this window, at this host resolution, WL + M34 reproduce the resolved trench's
first-wetting amounts, distribution and timing within the stated tolerances. **What it does not:** the complete storm
and recession, the rewetting, RC, clay, the recharge, V4 / V8 / W5, or any other host or chunk setting.

### 0.1 Facts read at registration (NOT predictions)

**F1. The represented run** (W4b-2c K, FO; `W4b2c_K_fo.json`, `K_fo/coupled.npz`, `K_fo/iterates.json`,
`K_fo/checkpoints/`).
- **Construction** (W4b-2c F4; `w4b2.v4_kw("loam", "dry", "rc_fo", "L1")`).
  - The host is 12 × 20 × 48 (DX 0.25, DY 0.2, DZ 0.0625 m), with terrain following, a seepage toe and a 0.35 m toe drop.
  - 19 channels, one per row 0–18 (L = 0.2 m, w = 0.25 m, D = 0.3125 m), each with n_f = θ_s − θ_f(ψ_i) = 0.384999.
  - The free outfall is beyond row 18, its lip at the toe row's top-cell centre.
  - The sump column is column 6 (x 1.5–1.75; D3). Its four band layers (depths 0.0625–0.3125 m; layers 43–46) are
    sealed. Its top cell (layer 47) is open loam: M26's C_top = 20.29 L, so S_eff = S_fo − C_top = 114.30 − 20.29
    = 94.01 L.
  - The resolved fill sits at x 1.375–1.625, centred on the apex. The represented column is offset by 0.125 m (D3); that
    offset is part of the construction.
- **The exchange's placement.** Wall exchange enters the host only in the four band layers, split over them by the
  contact's wet and dry thickness weights (`Coupler._host_step`, "per-layer placement"). It is recorded per retained
  iterate as `wl.placement`. Nothing is placed in the top layer or below the fill.
- **Settings.**
  - WL (M32) with M34 ("capped").
  - FEEDBACK_1D: tol_p 2e-4 m, max_iter 8.
  - Chunks: 5 min raining and 30 min dry. The ten endpoints are chunk boundaries.
- **Archived values** (`integrated`, K3, read in W4b-2c). Cumulative from t = 0, in L:

  | t [d] | A (exchange) | I (network inflow) | Q (outlet) | Roff (edge runoff) | V_tot |
  |---|---|---|---|---|---|
  | 0.083328 | 13.20 | 13.20 | 0 | 0 | 0 |
  | 0.124992 | 31.39 | 32.48 | 0 | 0.14 | 1.09 |
  | 0.166656 | 52.38 | 81.74 | 0 | 8.71 | 29.37 |
  | 0.208320 | 94.14 | 175.20 | 29.98 | 24.80 | 51.08 |
  | 0.249984 | 139.47 | 289.91 | 96.26 | 43.81 | 54.18 |
  | 0.291650 | 168.29 | 310.05 | 111.15 | 43.81 | 30.60 |
  | 0.333316 | 182.47 | 310.05 | 111.15 | 43.81 | 16.42 |
  | 0.374982 | 191.36 | 310.05 | 111.15 | 43.81 | 7.53 |

  - **Census** (V > 1e-12): all 19 channels onset in chunk 31 (end 0.107632 d). Segments 0 and 1 deplete at 0.354149,
    segment 2 at 0.374982 (= t_b) and segment 3 at 0.378454 (> t_b). All 19 are ponded at t_a.
  - The dry exchange is 0, and K5 (the wet part's soil → fill) is 0.
  - The ledger's host residual over rain is −0.86 % to t_c (−17.3 L).
- **The network's first inflow** is booked in chunk 14 (0.048608–0.052080 d; `network_inflow` first nonzero at index
  15). Before that, the strip's rain falls on the open top cells over the sealed column, and these pond first.
- The checkpoints `c0001`–`c0106` carry the committed host state (press, satur, pond) at each chunk end.

**F2. The resolved construction** (the banked run `loam_feat_w0.3_td0.3_fo_toe0.35_ic-150_sd0.6_h3_g48x20x48`,
`~/parflow-runs/trench_v1/`; deck `parflow/cases/feature_trench_tiltedv.py`; environment from
`run_reference_set.env_from_tag` with `PF_SUBSTEPS` 20, as W4b-1g's T_dense).
- **Grid.** 48 × 20 × 48 at 0.0625 × 0.2 × 0.0625 m, terrain-following, with slopes 0.05 (cross) and 0.02 (down-valley).
  The y = W face is the seepage toe, with a 0.35 m toe drop.
- **Soils.** Loam: θ_r 0.078, θ_s 0.43, α 3.6, n 1.56, Ks 0.25 m/d. The fill: θ_r 0.045, θ_s 0.43, α 14.5, n 2.68,
  Ks 864 m/d (= `w4b2.FILL_VG`).
- **The fill** occupies columns 22–25, rows 0–19 and layers 43–47: x 1.375–1.625, the full 4 m and 0.3125 m deep.
  - Its top layer is the land surface, so rain on the strip enters the fill directly.
  - Row 19 is the outlet reach. No represented segment corresponds to it.
- **The solver.** ResidualTol 1e-6. Growth time-stepping: InitialStep = frame / SUBSTEPS, growth 1.3, MaxStep = the
  frame interval. MaxConvergenceFailures 3. The storm and the recession are two ParFlow runs, chained by the storm's
  final pressure.
- **Outputs.** PrintVelocities is on in free-outlet mode: face Darcy fluxes at each dump. Domain-boundary planes print as
  zero (the deck's note), so the seepage outflow at y = W is not in the output.
  - The fill's last interior y-face (rows 18 | 19) is the banked conveyance meter (`fo_last_interior_face`).
  - That face is where the represented outfall sits (beyond segment 18).
- **The banked run's cost and resolution.** 81 frames, 0.015 d apart in the storm. The storm took 193 steps in 29.0 s
  and the recession 180 steps in 9.9 s.
- **Seen at registration** (printed while locating the files; nothing else of the FO series was read):
  - **from the banked summary:**
    - t_fill = 0.255 d: the first frame where the fill's storage rise reaches 95 % of its maximum over 0.9 d;
    - s_drain = 0.10897 m³: that maximum;
    - recharge_end 2.6410 m³;
    - the frame times;
  - **from the log tail, over the 0.9 d:**
    - peak ponding 0.86 mm;
    - soil storage change +2.6698 m³;
    - total out 0.9302 m³ of 3.6 m³ rain.

  W4b-2c F6 quoted the RC reference's storage series. **These inform P4 (§3.7), and are declared.**

**F3. The unbooked fringe** (W4b-2w F6).
- In the represented construction, a channel's water is V = n_f·w·L·d.
- The fill's matrix water is held by no volume: the capillary fringe above the free surface, or the unsaturated fill's
  storage under through-flow.
- Saturated, the fringe over FO's 19 channels would be up to 20.7 L.

**F4. The existing meters, reused.**
- From `w4b1f_loam`: `face_rates` (signed face volumes by wall and layer), `storage` (ParFlow's terms φS + Ss·S·p),
  `pond_volume` and `_read_pfb`.
- `w4b1i.cumulate` (the trapezoid).
- From the reference extractor: `extract_reference_series.extract` (vessel_V, edge_cum, cq_cum).
- `ResolvedRun` assumes the pad box and a 0.6 d storm (its recession offset `STORM`). W4b-2r's reader takes the storm
  length from the run's own keys (§2.2).

**F5. Costs.**
- The banked run took 39 s.
- R1, at 1-min frames in the storm and 30-s frames in the dry period, takes ≥ 720 steps: est. 3–10 min. R2 takes ≥ 1440
  steps: est. 6–20 min. R3: est. 4–15 min.
- Raw output is about 1.9 MB a frame: R1 ≈ 1.4 GB, R2 ≈ 2.8 GB, R3 ≈ 1.4 GB. 389 GB are free.

## 1. Stages and order

**B → R → E → summary.**

| stage | what | cost (predicted) |
|---|---|---|
| B | the driver `parflow/cases/w4b2r.py`, tests first (§3.1): the resolved meters on synthetic fields, the represented readers against the archive, the comparison arithmetic | — |
| R | three resolved runs, in parallel, one rank each, fresh directories `R1/ R2/ R3/` (§2.1) | ≤ 20 min wall |
| E | the meters on R1–R3 and on K_fo, the identities, closures and readings → `W4b2r_E.json` | ≤ 30 min |
| summary | the combined reading and the predictions → `W4b2r_gates.json` | seconds |

**Native stages run under `caffeinate -s -i` on AC power, through the harness's background runner (not zsh `&`).**

**Stops:**
- **B fails:** stop before R. Any change is a §7 deviation, with Arik's approval.
- **R1 incomplete** (a phase short of its end, or frames missing at an endpoint): stop. It is reported, and the deck is
  not changed.
- **A represented identity (G-K) fails:** stop. The reader does not reproduce the archive.
- **R2 or R3 incomplete:** E runs, and every gated quantity is read as "unreadable (reference sensitivity missing)".

## 2. The runs, the meters and the common terms

### 2.1 R: the resolved runs

The environment is `run_reference_set.env_from_tag("loam_feat_w0.3_td0.3_fo_toe0.35_ic-150_sd0.6_h3_g48x20x48")`, with
`PF_SUBSTEPS` 20 and `OMP_NUM_THREADS` 1, plus:

| run | `PF_STORM_DUR` | `PF_REC_DUR` | `PF_FRAME_MULT` | `PF_TOL` | frames (storm / dry) |
|---|---|---|---|---|---|
| R1 | 0.249984 | 0.124998 | 9 | (1e-6) | 360 at 0.000694 d / 360 at 0.000347 d |
| R2 | 0.249984 | 0.124998 | 18 | (1e-6) | 720 / 720 |
| R3 | 0.249984 | 0.124998 | 9 | 1e-8 | 360 / 360 |

- **Every endpoint is a frame.** 0.083328, 0.124992, 0.166656, 0.208320 and 0.249984 are storm frames 120, 180, 240,
  300 and 360. 0.291650, 0.333316 and 0.374982 are recession frames 120, 240 and 360 (×2 in R2).
- **The deck's own tags name the runs** (`_sd0.249984_rd0.124998[_tol1e-8]…_fm<k>`). Run with cwd `R<n>/`, the deck
  writes `R<n>/runs/<tag>/` and `R<n>/summaries/trench_<tag>.npz` (its `RUN_ROOT` and `SUMMARY_DIR`).
- **R1 is the reference.** R2 halves MaxStep and the frame interval. R3 tightens the nonlinear tolerance 100×.

### 2.2 The resolved meters (per frame; rows j = 0–19)

Fill cells: columns 22–25, layers 43–47. The column's free surface comes from the fill's bottom cell.

- **W_j:** the fill's water gain, Σ over row j's fill cells of storage(t) − storage(0), with ParFlow's terms, porosity and
  specific storage read from the run's own output.
- **The free-water depth per fill column:** d_c = clip(p_b + dz/2, 0, D), where p_b is the pressure head at the centre of
  the column's bottom fill cell (layer 43).
  - This is hydrostatic within the fill: K_f = 864 m/d, so a through-flow of 1 m/d bends the profile by about 1e-3 of
    dz.
  - The fill perches at its base.
- **F_j = n_f·Σ_c dx·dy·d_c**, with the represented n_f (0.384999). It is the same functional the represented
  V = n_f·w·L·d is.
- **G_j = W_j − F_j:** the fill's matrix water, i.e. the fringe and the unsaturated fill storage. It is the volume F3
  says no represented volume holds.
- **a_j, the exchange (fill → soil, + out):** through the fill's two side walls (x-faces between columns 21 | 22 and
  25 | 26) on layers 43–47, and through its bottom (the z-face below layer 43, columns 22–25), at row j.
  - It is recorded by bin: the top layer's sides (layer 47), each band layer's sides (43–46) and the bottom.
  - Each bin is also split by sign: a⁺ out of the fill and a⁻ into it, per face cell per frame.
- **y_j:** the along-fill volume through the y-face between rows j and j + 1 (fill cells, + down-valley). The outlet
  meter is Q_res = y_18.
- **s_j:** the land-surface intake into row j's fill top cells (−velz at the top face, + in) (`face_rates`'s `top_in`).
- **Integration.** The primary rule is the **right-endpoint** sum, Σ v(t_n)·Δt_n: ParFlow's implicit step books the
  step's flux at its end, so the rule is exact when a frame is one step. The trapezoid (F4) is computed beside it.
- **Soil storage S_soil:**
  - over every cell outside the fill (all of rows 0–19);
  - also over the near strip, x 1.0–2.0 (columns 16–31, minus the fill), and the rest.
- **Pond:** `pond_volume`, over the fill strip (columns 22–25) and elsewhere.
- **The edge runoff** is the extractor's own `edge_cum`, applied to R1's summary.

### 2.3 The represented meters (K_fo; per segment k = row j, 0–18)

- **V_k:** `V_seg` at each chunk end (`coupled.npz`).
- **a_k = Σ_chunks (seg_wet + seg_dry)·dt.** A = Σ_k a_k.
- **The placement by band layer:** the retained iterate's `wl.placement` (m³/d per band layer), times dt.
  - Layer 43 ↔ the resolved band layer 43, and so on.
  - The represented top-layer and bottom bins are 0 by construction (F1).
  - a⁻ is the negative part (K5: 0).
- **s_k:** the retained iterate's `inflow` times dt, plus `pending_delivered_m3`. Its sum over k is I.
- **Q:** `outlet_vol`, cumulated.
- **The top cells over the fill:** the host storage gain in column 6, layer 47, rows 0–18, from the checkpoints. Their
  pond is reported separately.
- **S_soil:** the host storage over `w4b2.v4_soil_mask(cfg, "rc_fo")`, from the checkpoints. That is every cell except
  the sealed and open top cells over the fill.
  - The near strip is columns 4–7 (x 1.0–2.0).
  - Row 19 column 6 is soil here and fill in the resolved run. That 15.6 L of volume is a declared mask difference, and
    the resolved row-19 fill is reported separately.

### 2.4 Common terms

- **The endpoints** are the eight of W4b-2c to t_b: e ∈ {0.083328, 0.124992, 0.166656, 0.208320, 0.249984, 0.291650,
  0.333316, 0.374982}.
- **The rows** are j = 0–18 on both sides. The resolved row 19 is reported as "the outlet reach" and is not compared.
- **The free-water threshold** is V_thr = n_f·w·L·1 mm = 1.925e-5 m³ (19.25 mL) per row, on both sides.
  - **Onset of row j:** the first time with F_j (V_k) ≥ V_thr. Resolved times are frame times; represented times are
    chunk ends.
  - **Depletion of row j:** the first time after t_a at which F_j (V_k) < V_thr, given ≥ V_thr at t_a. Otherwise the row
    is "ponded at t_b" or "dry at t_a".
  - K3's V > 0 census is reported beside the threshold reading.
- **Trench onsets:**
  - the first-row onset, t_on¹ = min_j;
  - the median-row onset, t_on^½ = the median over the 19 rows, with a row without onset in [0, t_a) taken as +∞. It is
    defined when ≥ 10 rows onset on both sides.
- **The distribution along the trench at e:** D(e) = ½ Σ_j |a_rep,j / A_rep − a_res,j / A_res|.
- **The depth centroid at e:** z̄(e) = Σ_bins depth·a⁺ / Σ_bins a⁺, on the gross outward exchange.
  - The depths are the side bins' layer centres below the land surface (layer 47: 0.03125 … layer 43: 0.28125) and the
    bottom (0.3125).
  - It is always defined. The inward part a⁻ is reported by bin.

## 3. Gates and readings

### 3.1 B (tests first)

- **The resolved meters on synthetic fields with known answers:**
  - a uniform flux through a box, with face volumes by wall, layer and row exact;
  - the right-endpoint and trapezoid rules on a known step series;
  - the free-water depth on a hydrostatic column (exact d at p_b = −dz/2, 0 and above);
  - F, G and W on a synthetic fill, with G = 0 for a fully saturated fill and G > 0 for a capillary profile;
  - the sign split;
  - an interior-only closure that holds exactly for a conservative synthetic step.
- **The resolved reader:**
  - the storm length from the run's keys;
  - the recession offset;
  - the frame times on a fake run directory.
- **The represented readers against the archive (G-K, read-only; these are E's gates, also run in B):**
  - **G-K1:** A, I, Q, Roff and V_tot at the eight endpoints equal `W4b2c_K_fo.json`'s `integrated`, to 1e-12 m³.
  - **G-K2:** Σ_k a_k equals A, chunk by chunk, to 1e-9 relative.
  - **G-K3:** Σ_k s_k equals `network_inflow`, chunk by chunk, to 1e-9 relative.
  - **G-K4:** Σ_layers of the placement equals the retained iterate's E per segment, to 1e-9 relative.
  - **G-K5:** the last checkpoint's host state equals `coupled.npz`'s final press, satur and pond, bit for bit. The host
    storage change to t_c over all cells equals the ledger's dS_host, to 1e-9 relative.
  - **G-K6:** the V > 0 census reproduces K3's onset and depletion events.
- **The comparison arithmetic:** D, z̄, the threshold events, the median with +∞, the tolerances and the
  readability rule, on hand-built pairs.
- The existing suites pass unchanged: network and cases.

### 3.2 R and E gates (identities and closures)

- **G-R1 (complete):**
  - each phase of R1–R3 complete (`pf_logs.phase_complete`);
  - a frame at every endpoint (|t − e| ≤ 1e-9);
  - velocities on every frame after t = 0.
- **G-R2, the integration closure** (interior faces only): the fill's layers 43–46 over rows 0–18. Its faces are the
  z-face below layer 47 (in), the band layers' sides and the bottom (out), the y-face 18 | 19 (out) and y = 0 (no flow).
  - At every endpoint, |ΔW_43–46 − (in − out)| ≤ 1 % of the cumulative inflow through the face below layer 47
    (right-endpoint rule).
  - This tests the integration rule that A uses, on the frames that A uses.
- **G-R3, the surface meter** (reported, not a stop): the whole fill over rows 0–18, the top face included, closes to
  ≤ 1 % of Σ s_j. If it fails, s (the supply) is "unreadable". No gated quantity uses s.
- **The extractor cross-check** (reported): W summed over rows 0–19, from θ only, against the extractor's `vessel_V` on
  R1's summary.

### 3.3 The gated quantities and their tolerances (prospective)

The tolerances follow the plan's coupled-rung convention (§5: ±10 % on volumes, V2b's "± 10 % of the deficit").
- Timing tolerances add the represented quantization. K's events are chunk ends, so an event is located only within one
  chunk: 5 min raining, 30 min dry.
- The distribution is held to 10 % of the exchange misallocated among rows, and the depth to one host layer.
- None is tuned to a reading.

| id | quantity | at | tolerance |
|---|---|---|---|
| T1a | first-row onset t_on¹ | — | \|t_rep − t_res\| ≤ 0.10·t_res + 0.003472 d |
| T1b | median-row onset t_on^½ | — | the same |
| T2 | the exchange A | each e with A_res ≥ 10 L | \|A_rep − A_res\| ≤ 0.10·A_res |
| T3 | the free water ΣV vs ΣF | each e | \|ΣV − ΣF\| ≤ max(0.10·ΣF, 2 L) |
| T4 | the distribution D | t_a and t_b | D ≤ 0.10 |
| T5 | the depth centroid z̄ | t_a and t_b | \|z̄_rep − z̄_res\| ≤ 0.0625 m |
| T6a | the row state at t_b (ponded / not) | t_b | the same on ≥ 17 of 19 rows |
| T6b | the depletion time, on rows depleting on both sides in (t_a, t_b] | — | \|Δt\| ≤ 0.10·(t_res − t_a) + 0.020833 d; read when ≥ 3 such rows, else "not exercised" |

**Readability (per gated quantity and endpoint).** The reference spread σ_ref = max(|R2 − R1|, |R3 − R1|) must be at
most ⅓ of the tolerance there, and so must the difference between the two integration rules (T2, T4, T5). G-R2 must
hold at that endpoint.
- Otherwise that quantity is "unreadable" there. It is neither passed nor failed.
- For T1, T6 the spread is in time. For T6a it is the number of rows whose state differs between R1 and R2/R3, which
  must be ≤ 1.

### 3.4 The measured quantities (reported, not gated)

- **M-G, the fringe:** ΣG(e) and G at the represented onset time. Is the represented V closer to F or to W = F + G?
- **M-top, M26 at first wetting:** the represented V + the top cells' gain over the fill, against the resolved W
  (layers 43–47).
- **M-s, the supply:** Σs_res against I_rep. The resolved strip's rain, ≈ 0.475 m³/d on rows 0–18, enters the fill
  directly from t = 0.
- **M-Q, the outlet:** y_18 against Q_rep. **M-Roff:** the edge runoff against Roff_rep.
- **M-layer:** a⁺ and a⁻ by bin, and the shares of the top layer, the band and the bottom.
- **M-S, the soil storage:** ΔS_soil(e), total and near strip, both sides. ΔS_rep − ΔS_res is set against
  A_rep − A_res and against the ledger's host residual.
- **M-pond:** the pond on both sides, over the strip and elsewhere.
- **M-row19:** the resolved outlet reach's W, F, G and exchange.
- **M-banked, the banked reference's temporal error:** the archived banked run (MaxStep 0.015 d) against R1, interpolated
  to the banked frames ≤ 0.24 d, for ΣW, A and y_18.
- **M-K3:** the V > 0 onsets against the V_thr onsets on the represented side.

### 3.5 The combined reading

- **"agrees":** every gated quantity is readable and within tolerance everywhere it is read.
- **"disagrees on ⟨list⟩":** at least one readable gated quantity is outside its tolerance. The list names each one with
  its endpoints, and the measured quantities are given beside it.
- **"unreadable on ⟨list⟩":** no readable gated quantity fails, and at least one is unreadable.

### 3.6 What a reading establishes

**"agrees"** establishes the first-wetting amounts, distribution and timing of WL + M34 against the resolved trench on
this window, at DX 0.25 and the registered chunks. It does not establish the complete storm, the recession, RC, clay or
the recharge.

**"disagrees"** with the measured quantities localises the failure among:
1. the supply's timing: the strip's rain held by the open top cells, M26's C_top (M-s, M-top);
2. the unbooked matrix water (M-G);
3. the contact's area and placement (T4, T5, M-layer);
4. the host (M-S).

It does not choose a fix.

### 3.7 Predictions (registered; separate from the readings)

- **P1.** B passes as registered on its first reading, including G-K1–G-K6.
- **P2.** R1–R3 complete. G-R2 closes to ≤ 0.2 % at every endpoint, and every gated quantity is readable.
- **P3. The resolved trench onsets earlier than the represented one, outside T1a's tolerance:** t_on¹,res ≤ 0.094 d.
  - **Why:**
    - the resolved fill takes the strip's rain from t = 0;
    - the represented network's first inflow is booked in chunk 14 (0.048608 d), after the top cells pond (F1);
    - before then, the represented wall has had no supply from the trench (the soil beside it gets rain from above, as
      in the resolved run).
  - **The resolved onsets are spread along the trench:** latest − earliest ≥ 0.01 d over the rows that onset before
    t_a. The represented ones are not: all 19 rows in chunk 31 (F1).
- **P4. The free water at t_a is low on the represented side:** ΣV = 54.18 L < 0.9·ΣF_res.
  - **Why** (F2, seen): the resolved fill's storage rise reaches 95 % of 109 L by 0.255 d, about 100 L over rows 0–19 at
    t_a. Even 25 L of matrix water would leave ΣF_res ≥ 60 L on rows 0–18.
- **P5. The exchange is low on the represented side early:** A_rep < 0.9·A_res at 0.083328 and 0.124992 d, the
  strip-rain head start. From t_a on: no prediction of the sign; I put "within 10 %" at even odds.
- **P6. The matrix water:** 5 L ≤ ΣG_res ≤ 25 L at the represented onset time (0.107632 d) and at t_a.
- **P7. The distribution:** D ≤ 0.10 at t_a (low confidence).
- **P8. The depth:** z̄_res deeper than z̄_rep at t_a, with the bottom carrying ≥ 25 % of a⁺_res. |Δz̄| ≤ 0.0625 m (low
  confidence).
- **P9. The depletion:** T6a agrees (≥ 17 of 19 rows). T6b is "not exercised" (< 3 rows depleting on both sides by t_b).
- **P10. The soil storage:** |ΔS_rep − ΔS_res| ≤ 2 % of the rain on the box at every endpoint (rain to t_a: 1.4999 m³).
- **P11. The supply:** Σs_res(t_a) ≥ I_rep(t_a) = 289.91 L.
- **P12. The combined reading:** "disagrees", naming at least T1a, T2 (at the early endpoints) and T3 (at t_a).
- **P13. Cost:** R1 ≤ 10 min, R2 ≤ 20 min, R3 ≤ 15 min, E ≤ 30 min.

## 4. What comes out, and the decisions it feeds (each Arik's call)

1. **"agrees"** → the ladder, registered next: the complete dry-loam FO run on the registered storm (0.6 d + 0.3 d) with
   its temporal refinement and the rewetting. RC follows its diagnostic.
2. **"disagrees"** → one targeted package, registered next, chosen from the localisation (§3.6). Candidates are named,
   not chosen:
   - (a) routing the strip's rain to the network, i.e. M26's transient;
   - (b) booking the fill's matrix storage;
   - (c) the contact's placement.

   No ladder until a comparison agrees.
3. **"unreadable"** → the reference or the meter is fixed first: a finer step or tolerance, or a closure repair.

**What the readings will not establish:**
- the complete storm and recession, or the rewetting;
- RC, clay, any other host resolution or chunk setting;
- the recharge, given the ledger residual;
- any V4, V8 or W5 quantity;
- the resolved grid's own convergence: 0.0625 m is the plan's resolved truth, and is not refined here.

## 5. Costs, wall caps, conduct

**Wall caps** (soft): R1–R3 45 min each, E 60 min. A capped stage is "cost-limited". Predicted total ≈ 45 min (P13).

**Conduct** (as W4b-2c §5):
- This prereg is committed before any build or run, and the tests come before the code.
- A deviation is logged in §7 before the affected reading.
- Every number in the record is read from a named archive file.
- Run directories are fresh, and a JSON once written is not rewritten.
- Native stages run under `caffeinate -s -i` on AC power (`pmset -g batt` checked first).
- Nothing is pushed.
- A failed expectation about reused code is a finding. Reused code is not changed to pass a test, and the deck is not
  changed.
- **The resolved series beyond F2 are not read before B passes and this prereg is committed.**

**The record:** `validation/sanity/W4b-2r_resolved_first_wetting__<date>.md`.

## 6. Not done here

- No RC, no clay, no rewetting phase, no complete dry-loam run, no temporal refinement of the represented side (the
  ladder).
- No change to the represented construction: WL, M34, σ, the contact, the fringe, M26, the placement, the host, the chunk
  rule, the pending convention, the relaxation.
- No new coupled run.
- No change to the resolved deck; no finer resolved grid.
- No event budget, featureless tolerance pair or W5 work (independent).

## 7. Deviations

**Deviation 1 (2026-10-14, logged in B before any test, gate or reading is evaluated; no resolved series beyond F2
read).** Arik's instruction for the round: "proceed; when this round lands please write up recent results in a md that
I can pass to codex for another round of review". Two are my registration errors in the represented readers, found
while writing them against the K_fo archive; the rest are readings of registered text that it leaves open.

- **(a) G-K3 and §2.3's s_k: my registration error.** The registered s_k = `inflow`·dt + `pending_delivered_m3` books
  the delivered pending water twice: the retained iterate's `inflow` already includes it.
  - On the five chunks I checked while writing the reader (14, 15, 20, 40, 80), Σ_k `inflow`·dt equals
    `network_inflow` to ≤ 1.3e-18 m³, and the registered sum is twice `network_inflow` wherever it is nonzero.
  - **Corrected:** s_k = `inflow`·dt. G-K3 is unchanged otherwise (Σ_k s_k = `network_inflow`, chunk by chunk, to 1e-9
    relative), now on every chunk.
- **(b) G-K5 and F1's checkpoint wording: my registration error.**
  - `checkpoints/c<n>.npz` holds the host state at the **start** of chunk n − 1 (t = `times[n−1]`): c0001 is t = 0,
    and c0106 is t = 0.456574, the start of the last chunk. F1's "at each chunk end" is wrong.
  - The state at t_c is only in `coupled.npz`, so G-K5's first clause (the last checkpoint equals `coupled.npz`'s final
    state, bit for bit) cannot hold.
  - **Replaced, stricter:**
    - **G-K5a:** c<n>'s `t` and `host.t` equal `times[n−1]` to 1e-12, and `host.k` = n − 1, for n = 1–106.
    - **G-K5b:** for each chunk n = 0–105, three checks on consecutive states (c<n+1> → c<n+2>, the last chunk ending at
      `coupled.npz`'s final state), each to 1e-12 m³:
      - the host storage change (`parflow_host.storage_of`) equals the committed row's `dS` (`coupled.npz` `rows[n]`);
      - the pond change equals its `dPond`;
      - the specific-storage change (`specific_storage_change`) equals its `dS_ss`.
    - **G-K5c:** Σ_n `dS` equals the ledger's dS_host to 1e-9 relative. This is the registered second clause.
  - E reads each endpoint's host state from the checkpoint at the start of the next chunk (every endpoint ≤ t_b < t_c).
  - c0001 stores no saturation field: the host holds none before its first chunk. The reader takes the van Genuchten
    saturation of c0001's pressure, as the host's `_satur_now` does.
- **(c) Readability's "G-R2 must hold at that endpoint", for the event times (T1a, T1b, T6b), which have no endpoint.**
  Read as: G-R2 holds at every endpoint in the event's window ([0, t_a] for T1; (t_a, t_b] for T6b). The state readings
  T3 and T6a take G-R2 at their endpoint, as registered.
- **(d) P10's "2 % of the rain on the box at every endpoint".** Read as 2 % of the rain to date at that endpoint: the
  stricter reading, equal to 2 % of 1.4999 m³ from t_a on.
- **(e) The trapezoid beside the right-endpoint rule.**
  - ParFlow writes no flux at the initial frame, so frame 0 takes frame 1's rates, as `w4b1f_loam.phase_meter` does.
  - The recession's frame 0 is the storm's last state and is dropped, so the series runs over 0 … t_b on 721 frames
    (1441 in R2).
  - The right-endpoint rule never uses frame 0.
- **(f) Onset "in [0, t_a)".** A row's onset at a frame or chunk end ≤ t_a counts: the chunk and the frame ending at t_a
  belong to the storm. This matters only for an onset exactly at t_a.
- **(g) M-Q.** The banked meter `fo_last_interior_face` integrates the trench columns over all 48 layers. The registered
  Q_res = y_18 covers the fill's layers 43–47 only. Both are reported. M-Q is not gated.

**Deviation 2 (2026-10-14, conduct; logged after B passed (`W4b2r_B.json`), before R).**
- **The departure:** R runs on battery, not AC power. `pmset -g batt` before R: 78 %, discharging.
  - Arik was told during B that R would run under `caffeinate -i` on battery if the Mac was not plugged in.
  - `caffeinate -s` holds only on AC power. `-i` (no idle sleep) holds on battery.
- **The effect:** wall time only, which P13 scores. Results, gates and readings are unaffected.
- **The record** gives the battery level at R's start and end.

**Review integration (2026-10-14, after landing).** Codex's review
(`validation/sanity/W4b-2w-2c-2r_critical_review__2026-10-14.md`, untracked) is integrated in the record's §12. No gate,
reading or prediction changed: `W4b2r_review.json` re-scores the predictions from the stage JSONs, and they equal
`W4b2r_gates.json`. Notes against this prereg:
- **F1 and §2.2's coefficient are wrong (correction record, record §12.1).**
  - The represented channels' n_f is S_eff / (w·D·L_total) = 0.3166698204, not θ_s − θ_f(ψ_i) = 0.384999. F1 gives
    S_eff = S_fo − C_top itself.
  - So "F_j … with the represented n_f (0.384999). It is the same functional the represented V = n_f·w·L·d is" is false.
    F uses the fill's drainable porosity, which is right for the resolved fill's water.
  - V_thr "on both sides" is 1 mm of resolved depth and 1.216 mm of represented depth.
  - The registered readings stand as volume comparisons.
- **§2.2's hydrostatic justification** ("K_f = 864 m/d … about 1e-3 of dz") holds for saturated flow only. In the unsaturated
  fill the head spreads 112–195 mm over the five layers before onset (record §12.4).
- **§2.2's "G_j: the fill's matrix water … the volume F3 says no represented volume holds"** is narrowed. G is the non-free
  incremental fill storage under this functional, and M26's top cells and the pending hold part of it (record §12.4).
- **G-R2's purpose.** The record's correction ("it measures the tolerance, not the integration rule") is itself narrowed:
  flux sampling and time discretization are not isolated (record §12.7).
- **`rep_at`'s gross bins** summed before their sign split. They are now split per chunk, with the within-chunk books
  beside them. The K_fo values are unchanged: nothing reverses (record §12.6).
