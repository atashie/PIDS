# W5-i — the sparse-mode closure and the quarter-acre dense-vs-sparse comparison — PRE-REGISTRATION (2026-10-05)

**Decision.** Arik, 2026-10-05: "proceed with d" (W4b-1j record (d): "V4 / V8 and the sparse closure on the scoped
baseline, with the limitations restated"). It runs in parallel with W4b-2
(`docs/plans/2026-10-05-W4b-2-transfer-V8-V4-N-prereg.md`), per the approved 2026-10-02 re-prioritization.

**Parent:** plan §6, W5 row (rev. 3.1, Arik 2026-09-25): "(i) FIRST a pre-registered dense-vs-sparse comparison — one
patent-spacing design, one storm, a quarter acre, run at DX 0.25 m and at DX 1 m with the fractional-coverage capture
closure (§3.1) — which decides whether sparse mode carries the design sweeps". Its criteria: "deltas between modes within
2 pp on the partition and 10 % on network delivery".

Nothing is built or run before this file is committed.

## 0. Facts at registration

### 0.1 The design

- **Patent** (S-001, U.S. App. 18/632,186): channels "about three to five feet apart, to a depth of about one to two feet,
  with a width of about one foot"; "about" = ±10 %. That is 0.82–1.67 m apart, 0.27–0.67 m deep, 0.27–0.34 m wide.
- **No layout.** The patent gives no herringbone, collector or orientation. The repo's dense-mode convention is w = DX:
  W4b's "0.3 m trench" is w 0.25 at DX 0.25.

### 0.2 The closure

- **What exists:** plan §3.1 defines only "a fractional-coverage correction f_c = w/DX on direct rain into the sump".
  Where the (1 − f_c) share goes, and how pits, liners and seals apply when nearly every 1 m column holds a channel, are
  defined nowhere.
- **Plan §3.1's warning:** at patent spacing "nearly every 1 m column would contain a channel and the sump scheme would
  line and roughen most of the surface, erasing the host partition."
- **Code:** no f_c anywhere. The coupler gives a sump cell the whole cell's rain.

### 0.3 The dense quarter acre

- **Cost:** G0's 0.25 m quarter acre (26 × 40 m tilted-V, 16,640 columns) costs 0.8–7.1 h per FEATURELESS event on 4
  ranks. No 0.25 m coupled run exists.
- **Networks:** every network built so far is a chain of ≤ 19 segments. The dense Jacobian is "fine for the ladder's
  chains (≤ 30 segments)". The same design at DX 0.25 on the tilted-V would take on the order of days of compute.

### 0.4 The dense construction

The dense construction is the scoped baseline's {M23–M26} (W4b-2 §2.1). W4b-2 B7 built the depth-limited seal for a 3 m
box with a 0.3125 m fill.

### 0.5 Codex (W4b-1e stage A review)

"W5 must distinguish spatial approximation from communication timing: compare dense and sparse under a common
sufficiently accurate communication schedule first, then evaluate the proposed cheaper sparse schedule."

## 1. Question

**Q-W5i.** For one patent-spacing design on a quarter acre, does the 1 m host with the fractional-coverage closure (§2.3)
reproduce the 0.25 m host's (§2.2) partition within 2 pp and its network delivery within 10 %? The comparison is made
under a common nominal communication schedule, at two levels of it, for one storm that fills the channels and one that
does not.

## 2. Construction (fixed here; every value from the construction, none fitted)

### 2.1 The field, the design, the forcing

**The field: a planar quarter acre.**
- 26 m across (x) by 40 m down the slope (y), 1040 m² (0.257 acre, G0's extent).
- One uniform slope of 0.02 down y and no cross-slope: a sports field, the plan's original W5 "closed-base sports field".
- H 3 m, NZ 48 × 0.0625 m (W4b-2's RC grid), terrain-following grid off.
- Every subsurface face closed, top `OverlandFlow` with Manning 0.05 s m^-1/3. Runoff leaves at the y = W edge.
- Loam (θr 0.078, θs 0.43, α 3.6, n 1.56, Ks 0.25 m/d); uniform ψ −150 m (G0's dry antecedent); Ss 1e-6.

**The design: 39 contour channels**, one per metre down the slope, at y ∈ [k + 0.5, k + 0.75] m, k = 0…38.
- Each is w 0.25, D 0.3125 (5 cells of 0.0625; "about one foot"), spacing 1.0 m (3.3 ft), across the full width.
- Each is closed (no outlet; a sports field's closed base).
- Fill: Ks 864, sand van Genuchten (θr 0.045, θs 0.43, α 14.5, n 2.68). Drainable porosity from the IC 0.384999, so
  S = 0.384999 × 0.25 × 0.3125 × 1.0 = 0.0300781 m³ per metre of channel.

**The reduction.** The field is uniform across x, every channel spans it, and the x faces are closed. Every x-position is
therefore identical: no flow crosses any x-plane. The quarter acre is computed exactly as **its 1 m wide strip**
(x ∈ [0, 1]), and its totals are 26 × the strip's.

This is a design choice. The convergent tilted-V of G0, and the acre runs, are W5 (ii)'s (§6). The choice is flagged for
Arik's review.

**Storms** (0.3 d recession each):
- **S1:** 0.5 m/d × 0.6 d (300 mm), the references' storm; the channels fill.
- **S2:** 0.5 m/d × 0.05 d (25 mm), the scoped baseline §5's non-filling case. The channels' 29.4 mm of storage per m² of
  field exceeds the rain.

### 2.2 Dense mode (DX = DY = 0.25 m; the strip is 4 × 160 × 48)

The scoped baseline's construction, transferred as in W4b-2 §2.4:

**Host.**
- Sumps: the channel rows r_k = 4k + 2, all 4 columns (pits, sump Manning).
- **M23, depth-limited:** the sump cells sealed below the top cell in the channel's 4 layers (0.0625–0.3125 m).
- Band 0.0625–0.3125 m.

**Network.**
- One segment per channel: L 1.0 (x), w 0.25, D 0.3125, a flat bed at H − D.
- **M26 (b):** n_f,eff = (S − C_top,k) / (w D L), with C_top,k the 4 sump top cells' loam capacity from the IC.
- No links, no outlets.
- Kernel rows r_k − 1 … r_k + 1. M23 places the exchange in rows r_k ± 1.
- The M4 ring rows r_k ± 2 (the midlines between channels), R_out 0.5 m, N 96.
- Spill and return from (r_k, i) to (r_k + 1, i) / (r_k + 1, 0).

**Coupler:** `refine`, `submodel_dt_frac` 1/64, `mapping="layers"`, `elevation=False` (flat grid), `FEEDBACK_1D`,
`capacity_law="axial"`, `min_chunk_frac=0.5`, `contact="lumped"`, `entry_gate`, `exchange_correction`, d_s 0.05 / 0, the
pond-only drain, the adaptive chunk rule.

### 2.3 Sparse mode (DX = DY = 1 m; the strip is 1 × 40 × 48): the fractional-coverage closure, registered here

Each channel lies inside one cell (row k, k = 0…38); f_c = w/DX = 0.25. In each channel cell:
- **(a) Pit, not lined, not sealed.** A kinematic pit (zero slope, sump Manning), with **no liner and no seal**: 75 % of the
  column is soil.
- **(b) Fractional soil.** In the layers within the channel's depth (the top 5), the soil's porosity and saturated
  conductivity are scaled by (1 − f_c) = 0.75. These are the soil's volume and area shares, and the van Genuchten curve is
  unchanged (θ_r scales with φ through ParFlow's SRes).
- **(c) Direct rain.** f_c of the rain on the cell enters the segment directly (the coupler's `supply`), and the host's top
  flux there carries (1 − f_c) of the rain.
- **(d) The sump rules** as dense: the pond-only drain capped by capacity; d_s 0.05 / d_s_full 0; spill and return to
  (k + 1, 0). Row 39 is sloped soil, so the field's edge drains.
- **(e) The wall:** the lumped sub-model (r_eq = (2D + w)/2π, R_out 0.5 m, N 96). Its far field is the cell's **own** band
  layers (W4a's kernel-cell rule): the cells beside it hold the next channels, so no ring exists. Kernel = the cell;
  placement into its band layers; `FEEDBACK_1D` iterates the far pressures against the host.
- **(f) No C_top.** The top cell's soil is already only the soil fraction (b).

**Network:** 39 segments, L 1.0, w 0.25, D 0.3125, n_f 0.384999, S 0.0300781 m³ each; no links, no outlets.

**Coupler:** as dense (§2.2).

### 2.4 Schedules, controls, meters

**Schedules.** Both modes on the same nominal schedule (5 min raining, 30 min dry) × refine at **L1 (1) and L2 (0.5)**.
That is Codex's common schedule at two accuracies. The cheaper sparse schedule is not evaluated here (§6).

**Controls.** A matched featureless field in each mode (the same host without channels, on the coupled run's schedule).
It gives the host's own DX effect, reported.

**Meters, per run:**
- **The partition:** P = the field's edge runoff / the rain (the rain includes the direct supply).
- **The network delivery:** N_d = Σ captured + Σ supplied − Σ returned, which equals ΔV_net + the exchange (checked).
- **Reported:** the infiltration (rain − runoff − ΔV_net − ΔPond), the soil storage change, the exchange, the network's
  peak and end fill, the spill, the flags and the books.

## 3. Gates, criteria, predictions

### 3.1 Construction gates per run (a failure is a construction failure, reported; the run's reading is not interpreted)

- **G-run:** |host residual| ≤ 1e-3 × rain **or ≤ 2 L absolute**, the network's closure ≤ 1e-8 m³, the schedule identity
  of the control, sub-model closure ≤ 1e-7.
  - The absolute floor and the 1e-7 are set here, before any W5-i run.
  - W4b-2's N showed that a relative-only clause fails a 25 mm storm on a solver error of ≈ 1.5 L, and that sub-model
    closure reaches a few 1e-8 over a long, weak exchange.
- **G-gap:** the exchange gap after the correction ≤ 1 %.
- **G-split (sparse):** the rain split books: the host's rain + the supply = the field's rain, to 1e-9.
- **G-strip:** the dense and sparse strips' rain is the same, to 1e-9.

### 3.2 Criteria (plan §6 W5 (i))

For each storm (S1, S2) and level (L1, L2):
- |P_sparse − P_dense| ≤ **2 pp**;
- |N_d,sparse − N_d,dense| ≤ **10 %** of N_d,dense.

**W5-i PASS** = all eight readings pass: the sparse mode carries W5 (ii)'s sweeps (plan §6). A failure is recorded per
criterion. The plan then says W5 (ii) stays dense unless a new closure is registered.

### 3.3 Predictions

- **S1:** |ΔP| ≤ 2 pp, |ΔN_d| ≤ 10 %. Expected to pass.
- **S2:** |ΔP| ≤ 1 pp, |ΔN_d| ≤ 10 %. Expected to pass.
- **The named risks:**
  - the sparse far field (the cell's own, W4a's contaminated rule) against the dense ring;
  - the dense M26 against the sparse fractional top cell;
  - capture timing: a dense pit receives three soil rows' runoff, a sparse pit only its own cell's.
- **The featureless DX effect** ≤ 0.25 pp on P (G0: within ±0.25 pp at A3 on the tilted-V).

## 4. What is built (tests first; mock tests without ParFlow)

- **B1, the host's fractional soil:** `HostConfig.frac_soil = dict(f, depth, cells)` gives porosity and permeability PFB
  fields (nz, ny, nx), written as `PFBFile` properties. Storage (`storage_of`, the column storage, the initial storage) is
  taken with the porosity field. Tests: the fields; the storage on a synthetic state; the default (no `frac_soil`) writes
  the deck bit-identically (`Constant` keys).
- **B2, the coupler's rain split:** `sump_rain_frac` (the host's share of the rain on the sump cells). The rain booked in
  the ledger is what the host received; the supply is booked separately. Tests: the books close with the split; the
  default is unchanged.
- **B3, the strips:** `w5i.py` builds both hosts, both networks (39 independent segments), the sparse supply, the kernels,
  rings and far fields, and the meters P and N_d. Tests: the geometry (rows, capacities, C_top), the identical rain, the
  N_d identity on a synthetic run.
- **B4, the driver:** `parflow/cases/w5i.py --stage run,summary --only <mode>_<storm>_<lv>` writes
  `~/parflow-runs/w5i/W5i_<run>.json` and `W5i_gates.json`.

## 5. Order, cost, stop rules

**Order:** B1–B4 → 8 coupled runs + their matched featureless controls in parallel lanes → summary → record → plan §12
row → memory → commit → **stop** for Codex and Arik (with W4b-2).

**Predicted cost:** dense strip 30.7k cells ≤ 60 min per L1 run, ≤ 120 min at L2; sparse 1.9k cells ≤ 10 min. A run beyond
3× is a cost finding.

**Stop rules:**
- A chunk failing the whole retry ladder stops that run. No rerun without a §7 deviation.
- A construction-gate failure is reported. That run's criterion is not read.

## 6. Out of scope

- W5 (ii): the convergent tilted-V, acre runs, seasons, sweeps.
- The cheaper sparse schedule (Codex's second step).
- Conveyance, outlets, junctions.
- Clay and sand.
- The runtime budget (reported, not gated).
- Any change to {M23–M26}.
- Any tuning.

## 7. Deviations (logged before the affected reading)

**Deviation 1 (2026-10-05 18:00, during the first sparse runs, before any W5-i reading): S1's sparse runs are stopped on
cost.**

- **What was measured** (sparse S1 L1 and S2 L1):
  - every chunk ran the interface loop (`FEEDBACK_1D`, host=True) to its limit: 8 iterates at the nominal length, 8 at
    half, 8 at a quarter, i.e. **24 host runs per chunk in all of chunks 0–7**;
  - each chunk was then accepted flagged at a quarter of its nominal length;
  - wall cost ≈ 4 min per accepted chunk, with 7 other ParFlow lanes running.
- **What that means:** the registered sparse closure's far field is the cell's own band layers, the cell the exchange is
  placed into (§2.3 (e), the named risk). It does not converge to tol_p in any chunk at this schedule.
- **Projection at that rate:** S2 L1 ≈ 8 h, S1 L1 ≈ 50 h, and L2 about double. The registered prediction was ≤ 10 min.
- **Decision:**
  - S1's two sparse runs (L1, L2) are stopped (S1 L1 at chunk 8) and not rerun in this package;
  - S1's comparisons are recorded as **not run (cost)**;
  - S2 (the non-filling storm) runs as registered, dense and sparse at L1, then at L2 if its L1 pair finishes in a day;
  - W5-i cannot PASS as registered, which needs all eight readings;
  - the closure's non-convergence, with the flags and residuals from the S2 archives, is a reading in the record.
- **Unchanged:** every criterion, the closure and the construction.

**Deviation 2 (2026-10-05 18:30, before the summary): sparse S2 stopped; no L2 runs.**

- **The dense half:** dense S2 L1 failed G-run on its host books (−11.6 L on 1.0 m³ of rain, −1.16 %; its featureless
  control −1.59 %). So S2 L1's comparison is not readable whatever the sparse run gives.
- **The sparse run:** sparse S2 L1 was at chunk 15 after 65 min, with every chunk at the interface loop's limit (24 host
  runs), projected ≈ 8 h. It is stopped, and its partial directory is kept as the closure's non-convergence evidence.
- **L2:** the S2 L2 pair is not run. Its sparse half has the same non-convergence; its dense half the same 3 m host.
- **The reading:** W5-i is **not readable as registered** (S1 not run, S2 L1 unreadable, L2 not run). The record reports
  the dense S2 L1 numbers, the sparse closure's non-convergence and the host books as findings.

## 8. The scoped baseline's limitations (its §4), restated for this package

The dense mode is the scoped construction at a new geometry: a transfer, like W4b-2's. The comparison is mode against mode.
Neither mode is validated against a resolved reference here.

1. **Transient timing:** both modes inherit the capture lag. P and N_d are end-of-event.
2. **The contact pathways:** both use the lumped contact, with its wrong storm pathways. The sparse far field is W4a's
   kernel-cell rule.
3. **Storage beyond full capacity:** S1 fills, S2 does not.
4. **The reference:** none. Dense mode is the comparison standard, not the truth.
5. **The numerics:** M25 bounds the chunk peaks. Flags are reported.
6. **The soil:** loam only.

**Review status (2026-10-06).** Codex's review (`validation/sanity/W4b-2_W5-i_critical_review__2026-10-06.md`, untracked)
is integrated in the record's §4 (`W5i_review.json`, no simulation). Nothing registered here changed, and the verdict
stands: not readable. Three things in this registration are corrected there:
- **§2.4's N_d** measures different control volumes in the two modes. For S2, sparse would have needed ≥ 217.133 L of
  return (89 % of its fixed 243.75 L supply) to come within §3.2's 10 % of dense.
- **§2.1's 29.4 mm** is 29.33 mm.
- **Deviations 1 and 2's chunk counts**, read again from the native decks: completed chunks S1 0–8 and S2 0–15, each at 24
  evaluations and accepted at the quarter length; S1 chunk 9 and S2 chunk 16 started only. "Accepted flagged" is not
  archived. The own-cell far field (§2.3 (e)) is a plausible cause, not an isolated one.

§2.3's sparse surface routes 97.5 % of the field as pits, against a 24.375 % channel footprint.
