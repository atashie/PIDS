# W4b-2a pre-registration — the comparison and accounting repair (archive only): the represented coefficient read from the constructed model, depth / physical fill water / total inventory compared separately, the free-water reconstruction's uncertainty, both constructions' budgets closed on drawn control volumes, and the contact's face map

**Date:** 2026-10-14, registered before any build or run.

**Parent:** the W4b-2r record's §12.9, step 1. That section integrates Codex's review
(`validation/sanity/W4b-2w-2c-2r_critical_review__2026-10-14.md`, §9 step 1): "First, an archive-only comparison and
accounting repair. This should precede the proposed production contact change." The review's four items:
1. "Correct the represented coefficient metadata and publish separate head, incremental-water and total
   represented-inventory comparisons. Re-read event thresholds at actual 1 mm depths; retain original registered scores
   beside the diagnostic corrections."
2. "Validate the free-water reconstruction against the archived vertical profiles and identify the subcell uncertainty
   near onset/depletion."
3. "Close both constructions' budgets, including M26 top cells, sealed-cell changes, pending, toe storage/exchange,
   external outflow and specific storage. State which geometric volumes differ."
4. "Fix the gross-direction reader and specify an exclusive face-area/storage map for the candidate contact."

**Approved by Arik 2026-10-14:** "Please integrate codex's review before you proceed". The integration is committed first
(`42e6250`), and this registration is the next step of its §12.9 sequence. Nothing is built or run until Arik has reviewed
it.

**Status:** FINAL when committed. Deviations go in §7 before the affected gate or reading is evaluated. §7 deviation 1
(2026-10-15, before B's reading and before A). **Landed 2026-10-15**
(`validation/sanity/W4b-2a_comparison_accounting__2026-10-15.md`):
- B passed as registered, and A-I1–A-I4 pass.
- The contract reading as registered is **"incomplete"**, on "term 2.4 the reconstruction (res)". That is my reader's
  defect: an empty set ("no row differs") was counted as undefined. Post hoc, the reading is "complete".
- P1–P4, P6–P8 and P11 hit; P5 (in direction), P9 and P10 miss.
- Next: Arik's call (record §7).
- **Codex review integrated 2026-10-15** (record §10; the note at the end of this file). No gate, reading or prediction
  changed. The schema reading (v2) is "complete". Next: the reference qualification (record §10.7), Arik's call.

**Label.** W4b-2a ("the accounting repair"). **FO only. Archive only.**
- No native solve and no coupled run.
- No represented or resolved construction changes.
- No W4b-2r gate, reading or prediction is re-read or re-scored. Its registered readings stand ("disagrees"). This
  package registers a **new comparison contract** and reads the existing archives under it, as the baseline that the
  later packages are read against.
- W4b-2 does not pass and W5-i is not readable; both stand.

**Inputs, read only:**
- `~/parflow-runs/w4b2r/`: R1–R3, `W4b2r_{B,R,E,gates,review}.json`;
- `~/parflow-runs/w4b2c/K_fo/` and `W4b2c_K_fo.json`.

**Archive:** `~/parflow-runs/w4b2a/` (fresh; JSON and logs only). Units: m³ unless stated; 1 L = 1e-3 m³; times in d; depths in mm
where stated.

**Not in this package:**
- the reference qualification (R3 with its step halved; the next package);
- any contact, storage, intake or outlet change (the construction package after that);
- RC; the rewetting; the ladder.

## 0. What this package is

W4b-2r compared WL + M34 on FO with the resolved trench. It read "disagrees". Codex's review found the comparison's
contract defective in four ways:
- the represented coefficient (record §12.1);
- the localisation's contact geometry (§12.2);
- the budgets' boundaries (§12.3);
- the free-water functional's support (§12.4).

The review stage `w4b2r.py --stage review` reproduced each value as a **diagnostic**. Nothing was registered.

**This package registers the repaired contract and reads it once on the existing archives.** It has four parts:
1. **Coefficients and three inventories** (§2.2). The represented coefficient is read from the constructed model. Each
   side is measured per row in three separate terms:
   - (a) the geometric water depth;
   - (b) the physical incremental fill water;
   - (c) the stored free-water volume (W4b-2r's registered T3 quantity, kept beside the others).

   Plus the represented system's total inventory.
2. **Events with their bracket** (§2.4). Onset and depletion at 1 mm of each side's own depth, and at the bottom cell
   centre's saturation (no extrapolation). The interval between them is the event's subcell bracket.
3. **Budgets on drawn control volumes** (§2.1, §2.3).
   - Every inventory and every boundary transfer, both constructions, all eight endpoints.
   - The represented fill system's intake derived from its boundary balance, not only from the network's delivery.
   - The geometric differences stated.
4. **The face map** (§2.5). Every physical face of the trench, once, with its area and its owner in the current
   represented construction. It names the duplicated and misplaced areas a candidate contact must resolve.

**What it establishes:**
- a comparison contract whose terms are defined on both sides, or explicitly absent on one;
- the baseline under that contract;
- the uncertainty the free-water reconstruction adds to event times.

**What it does not:**
- whether the represented construction is right;
- the reference's numerical quality (the next package);
- any remedy.

### 0.1 Facts read at registration (NOT predictions)

All from `~/parflow-runs/w4b2r/W4b2r_review.json` and the W4b-2r record §12.

**F1. The represented coefficient** (`coefficient`).
- The represented n_f is S_eff / (w·D·L_total) = 0.3166698204. The fill's drainable porosity is 0.3849990482; the ratio
  is 0.8225210473.
- The chain's V_max_total equals the archived run's 0.09401135291931349 m³.
- 1 mm of represented depth in a row is 1.583e-5 m³; 1 mm of resolved depth is 1.925e-5 m³.

**F2. The domain budgets at t_a and t_b** (`budget`). The tables are the record's §12.3.
- Residuals at t_a: represented −16.075 L, R1 −14.190, R2 −6.212, R3 −1.720.
- At t_a: represented V + top cells + pending 84.38 L against the resolved fill (rows 0–18) 97.61 L.

**F3. The fill's head profiles** (`hydro`).
- Before onset, no fill cell centre is saturated. The head spreads 112–195 mm over the five layers.
- At t_a, 226 cells are saturated, with a maximum departure of 0.300 mm. The pressure-zero crossing gives F = 62.893
  against 62.751 L (R1).
- At 0.156240 d, F is 0.226 / 0.031 / 0.000 L in R1 / R2 / R3.

**F4. The directional reader.** K_fo has no negative placement and no gross soil → fill volume (`reader`).

**F5. The geometry** (`w4b2.v4_cfg`, the W4b-2r prereg's §2.2).
- **Represented:**
  - one host column 6 (x 1.5–1.75, DX 0.25), DY 0.2, layers of 0.0625 m;
  - the channel w 0.25, D 0.3125 (layers 43–47), L 0.2 per row;
  - band layers 43–46 sealed in column 6, rows 0–18. The top cell (layer 47) is open loam (M26).
  - The contact: r_eq = (2D + w)/(2π), wet = [2·min(d − h_ae, D) + w]/(2D + w), placed in the band layers 43–46 of the
    contact's soil cells.
- **Resolved:** the fill in columns 22–25 (x 1.375–1.625, DX 0.0625), rows 0–19, layers 43–47.
- The represented footprint is offset by 0.125 m. The rain-catching area over rows 0–18 is 0.95 m² on both sides.

**F6. An estimate, from archived totals (not the registered meter).** The represented fill system's total intake by t_a
is ≈ 330 L:
- its inventory change (V 54.2 + top cells 20.3 + the pond over them 10.0 + pending 9.9 + sealed 0.1 L);
- plus A 139.5 and Q 96.3 L.

The resolved total intake s + |a⁻| is 325.1 L (R1). The registered meter (§2.3) computes the represented one per row
and chunk. It is declared because P3 rests on it.

## 1. Stages and order

**B → A → summary.** The driver is `parflow/cases/w4b2a.py`. It reuses `w4b2r`'s readers and review functions; reused
code is not changed to pass a test.

| stage | what | cost (predicted) |
|---|---|---|
| B | tests first (§3.1); `test_w4b2a.py`, the network and cases suites | ≤ 45 min (the suites) |
| A | the contract on K_fo and R1–R3 → `W4b2a_A.json` | ≤ 10 min |
| summary | the contract reading and the predictions → `W4b2a_gates.json` | seconds |

**Stops:**
- **B fails:** stop.
- **An A identity fails (§3.2):** stop. The reader does not reproduce the archive.

## 2. The contract

### 2.1 Control volumes (per row j = 0–18 unless stated)

| CV | represented | resolved |
|---|---|---|
| **fill system** | the network segment j, the M26 top cell (47, j, 6), its pond, the sealed band cells (43–46, j, 6), the pending captured at (j, 6) and not yet delivered | the fill cells (43–47, j, 22–25), their pond |
| **outlet reach** | — (the outlet is external) | the toe fill (43–47, 19, 22–25) |
| **soil** | every other host cell (`v4_soil_mask`), including the toe row's column 6 | every other cell |
| **domain** | the host + the network + the pending | the whole grid |

**The geometric differences** are tabulated in the record from F5, not adjusted:
- the footprint offset;
- the represented top cell's 0.25 m width against the resolved 4 × 0.0625;
- the sealed cells, which the resolved side does not have;
- the toe row (soil on the represented side, fill on the resolved);
- the materials of the masks.

### 2.2 Inventories (per row and endpoint; incremental from t = 0; Ss included where a host or fill cell holds it)

- **(a) The geometric water depth d_j [mm].**
  - Resolved: the mean over the row's four columns of the reconstructed depth (§2.4; the bottom extrapolation primary,
    the pressure-zero crossing beside it).
  - Represented: V_j / (n_f,rep·w·L), with n_f,rep read from the constructed chain (`w4b2r.rep_coefficient`) and asserted
    against the archive (§3.2).
- **(b) The physical incremental fill water P_j [L].**
  - Resolved: W_j, the fill cells' storage gain.
  - Represented: V_j + the top cell's gain + its pond + the pending at (j, 6) + the sealed cells' gain.
  - Resolved F_j uses the fill's porosity; that is right for the resolved fill's water and is kept.
- **(c) The stored free-water volume** (W4b-2r's T3 terms, unchanged): V_j against F_j.
- **Totals over rows 0–18,** and the resolved outlet reach (row 19) separately.

### 2.3 Transfers and budgets (cumulative to each endpoint; per row and in total)

**Represented** (from the archived records and the checkpoints' host states):
- **Exchange into the soil:**
  - the net, A_j;
  - the gross out, split by sign per chunk;
  - the gross in, from the booked march's within-chunk books (`w4b2r.directional_place`, `directional_books`);
  - each by the band layer it is placed in.
- **The network's delivery** I_j (the sump → the network), and the outlet Q (external), with the network balance
  ΔV = I − A − Q per chunk (an identity, §3.2).
- **The fill system's total intake** T_j = Δ(its inventory) + A_j + the net transfer out of segment j (its link to the
  next segment, net of the link in; Q on the last segment).
  - T_j is derived from the system's boundary balance. Over rows 0–18 the link terms cancel.
  - The lateral intake L_j = T_j − the rain on its top cell. It is subsurface and overland together: the host's flux
    fields were not archived, so the two are not separated.
  - The host's own residual is reported beside it; it is not separable from L_j.
- **The domain:** rain = Δ(every inventory) + Q + the edge runoff + the residual (W4b-2r §12.3's table, at every
  endpoint).

**Resolved** (from R1–R3's frames, right-endpoint rule primary, the trapezoid beside it):
- the exchange through the fill's walls and bottom: the net, the gross out a⁺ and the gross in a⁻, split by sign per face
  cell and frame, by bin;
- the top intake s_j;
- the total intake s_j + |a⁻_j|;
- the along-fill transfers y_j, and the transfer into the outlet reach y_18 (internal);
- the fill system's balance ΔW = s + |a⁻| − a⁺ − (y_out − y_in), with its closure residual (W4b-2r's G-R3, per row and in
  total);
- the outlet reach's inventory and exchange;
- the domain budget with ParFlow's `overlandsum` as the external outflow.

**Compared, side by side (not gated):**
- the net, gross out, gross in;
- the top intake (the resolved s against the represented rain on the top cell + the overland part of L, which is not
  separable: reported as T and L);
- the total intake T;
- the inventories (a)–(c);
- the external outflow, and the downstream transfer. The represented Q is external; the resolved y_18 is internal.
  They are reported, and are not compared as an outfall law.
- the residuals.

### 2.4 Events and the reconstruction

**Thresholds, each at the side's own depth (§2.2 (a)):**
- **E1:** d ≥ 1 mm. On the resolved side this is the registered functional, extrapolated into the bottom half-cell.
- **E2:** d ≥ 31.25 mm (dz/2). On the resolved side this is the bottom cell centre saturated, p_b ≥ 0, with no
  extrapolation.

**Onset and depletion** per row, on both sides, at E1 and E2.
- Represented times are chunk ends; resolved times are frame times.
- **The bracket** of an event is [t(E1), t(E2)] for onset, and [t(E2), t(E1)] for depletion.

**The resolved reconstruction** on every frame of R1–R3, per column:
- the bottom extrapolation (registered);
- the pressure-zero crossing, linear between cell centres (`w4b2r.zero_crossing_depth`);
- the head spread over the five layers;
- the number of saturated cells (s > 0.999).

Reported:
- the maximum |ΔF| between the two reconstructions, per frame and in total;
- the frames where they differ;
- E1 and E2 under each.

**The R1–R3 spread of every event time.** It is reported with the bracket.

### 2.5 The face map (per row; the current represented construction)

**Every physical face of the trench row, once:**
- the two side walls by layer (43–46, and 47);
- the bottom;
- the top;
- the upstream and downstream faces.

For each face, the record gives:
- its area;
- its normal and gravity term;
- the resolved owner, and the meter that measures it there;
- the represented owner or owners: the radial contact's perimeter share, the band-layer placement and its recipient
  cells, the host's own faces (the M26 cell's lateral faces, the sealed cells' faces), the network links, the outlet;
- whether it is represented **once, twice, misplaced or not at all**.

**Specified in this package, not built.** The constraints any candidate contact must meet:
- each physical face is owned once;
- an area moved from the lumped contact to a new face is removed from the lumped contact;
- the M26 cells' existing lateral flow is either kept as the top layer's path or replaced, not added to.

The map is data in the driver (`FACE_MAP`), with tests:
- the side areas sum to 2·D·L;
- the bottom is w·L;
- the radial perimeter 2D + w equals their sum;
- no face has two owners in the candidate constraints.

### 2.6 The reference and readability (v2; reported, not gated here)

- **Reported:** R1, R2 and R3 everywhere. **R3 is the baseline's primary reference**; R1's values stand beside it, for
  continuity with W4b-2r. R3 is not qualified here.
- **Each compared quantity carries four readability terms:**
  - **state sensitivity:** max(|R2 − R1|, |R3 − R1|), and |R3 − R2|;
  - **reconstruction sensitivity:** for F, d and the events, the bottom extrapolation against the zero crossing;
  - **event bracketing:** the bracket's width (§2.4) and the frame / chunk quantization;
  - **conservation:** the domain residual of each run to that endpoint, and the fill system's closure residual, against
    the quantity.
- **Category:** "readable", or "sensitive on ⟨term⟩" where a term exceeds ⅓ of the quantity's representative difference.
  It is reported, not used to pass or fail anything.
  - For the construction package to use it, the next registration states tolerances. This package fixes only the
    terms.

## 3. Gates and readings

### 3.1 B (tests first)

- **The coefficient:** read from the constructed chain, equal on all 19 segments. The archive check passes. The tests
  fail if the registered fill porosity is used for the represented depth.
- **Inventories on synthetic states** with known answers:
  - (a) the depth from V and from a hydrostatic column;
  - (b) P on both sides, including a pending volume and a sealed-cell gain;
  - (c) V and F.
- **The represented fill system's balance on a synthetic chunk sequence:**
  - T recovers a known intake;
  - L = T − rain;
  - a reversal across and within chunks is kept in the gross terms.
- **The events at E1 and E2** on synthetic series: the bracket, depletion after t_a, rows that never reach E2.
- **The reconstruction** on synthetic columns: hydrostatic (the two agree), non-hydrostatic, unsaturated bottom, fully
  saturated.
- **The face map's area identities** (§2.5).
- **The domain budget** on a synthetic partition: the residual is rain − Σ.
- The existing suites pass unchanged: network and cases.

### 3.2 A's identities (gates; a failure stops A)

- **A-I1, the registered values reproduce:** from the archives through the reused readers, equal to `W4b2r_E.json`:
  - V, F, A, the bins, s, I, Q and Roff at every endpoint;
  - the events at the registered threshold;
  - `W4b2r_review.json`'s budgets.

  Tolerance 1e-12 m³, and the event times exactly.
- **A-I2, the coefficient:** `rep_coefficient()`'s check passes (Δ ≤ 1e-15 m³).
- **A-I3, the network balance:** per chunk and segment, V_end − V_start = (I − A − Q) over the chunk, to 1e-12 m³. Any
  link, spill or return terms the archive books are included.
- **A-I4, the directional books:** Σ (gross out + gross in) = A per chunk, to 1e-12 m³.

### 3.3 The baseline (measured; reported, not gated)

At the eight endpoints, R3 primary with R1 and R2 beside, per row and in total:
- the inventories (a)–(c);
- the transfers (§2.3);
- the events E1 / E2 with their brackets;
- the reconstruction's differences;
- the domain and fill-system budgets with their residuals;
- the readability terms (§2.6);
- the geometric differences and the face map.

### 3.4 The contract reading

- **"complete":** every term of §2.2–§2.5 is defined on both sides, or marked absent on one with its reason. Every
  control volume's budget is stated with its residual. Every compared quantity carries its four readability terms.
- **"incomplete on ⟨list⟩":** otherwise.

### 3.5 Predictions (registered; separate from the readings)

- **P1.** B passes as registered on its first reading.
- **P2.** A-I1–A-I4 pass.
- **P3. The represented fill system's total intake.** T at t_a over rows 0–18 is within 10 % of the resolved s + |a⁻|
  (R3).
  - This follows from F6 (≈ 330 against 325 L). It tests the meter, not the physics.
  - The network's intake I_rep at 0.89× (W4b-2r §5) understated it. The difference is the top cells, their pond and
    the pending.
- **P4. The resolved onset bracket is wide.** On R3, t(E2) − t(E1) ≥ 0.010 d on the median row: at 0.156240 d no fill
  cell centre is saturated in any run (F3).
- **P5. The represented onset bracket is narrower:** ≤ 0.0174 d (5 chunks) on the median row, and narrower than the
  resolved (P4).
  - From E1 to E2 a row's V rises by 0.479 L (30.25 mm × n_f,rep·w·L).
  - Between 0.125 and 0.167 d the archived I and A give a net fill rate of ≈ 36 L/d per row: ≈ 0.013 d.
- **P6. The reconstruction:** |F_cross − F_reg| ≤ 0.5 L over rows 0–18 on every frame of R1.
  - E1 is the same under both by construction: an unsaturated bottom cell takes the extrapolation in both. That is a B
    test, not a prediction.
- **P7. The physical fill water:** represented P_j < resolved W_j (R3) on ≥ 15 of 19 rows at t_a.
- **P8. The depth at t_a, per row:** the represented d_j is within 10 % of the resolved d_j (R3, bottom extrapolation) on
  ≥ 15 of 19 rows. In total it is +5 % (the review's re-expression, R1).
- **P9. The face map** finds exactly:
  - the layer-47 side walls available to two owners (the contact's perimeter and the M26 cell's host faces);
  - the bottom represented once, but placed laterally (band layers, not below the footprint);
  - row 18's downstream face represented once, as an external boundary;
  - no physical face represented not at all.
- **P10.** The contract reading is "complete".
- **P11. Cost:** A ≤ 10 min.

## 4. What comes out, and the decisions it feeds (each Arik's call)

- **"complete"** → the reference qualification is registered next (record §12.9, step 2).
  - R3 with its step halved.
  - Its error budget is stated against this contract's quantities and their representative differences.
  - The represented host residual is qualified on a common schedule.
- **Then** the construction package, read against this baseline under the same contract (§12.9, step 3).
- **"incomplete"** → the missing terms are registered and read first.

**This package chooses no remedy.** Its baseline does not pass or fail WL + M34; W4b-2r's "disagrees" stands.

## 5. Costs, conduct

- This prereg is committed before any build or run, and the tests come before the code.
- A deviation is logged in §7 before the affected reading.
- Every number in the record is read from a named archive file. The archive is fresh, and a JSON once written is not
  rewritten.
- No native run. No input archive is written.
- Nothing is pushed.
- Reused code is not changed to pass a test. A failed expectation about it is a finding.

**The record:** `validation/sanity/W4b-2a_comparison_accounting__<date>.md`.

## 6. Not done here

- No native run of either construction; no new resolved run (R4 is the next package).
- No change to WL, M34, the contact, the fringe, M26, the placement, the host, the chunk rule, the pending convention or
  the outlet.
- No tolerance for the construction package. This package fixes the terms; the next registration fixes the tolerances.
- No RC, clay, rewetting or ladder.

## 7. Deviations

### Deviation 1 (2026-10-15, before B's reading and before A): readings of open text, and construction facts the registration did not state

Logged while writing the tests and the code, before any stage ran. No gate, tolerance or prediction changes.

**(a) Construction facts read from the code** (`parflow_host.HostConfig._mask_faces`, `coupler.Coupler`, `w4b_ladder.chain`).
They decide the face map (§2.5) and the per-row transfers (§2.3). The registration's F5 did not state them.
- The seal is liner_mult = 1e-6 on every face between a sealed and an unsealed cell. **Faces between two sealed cells stay
  open** (FBy = 1): the sealed band cells (43–46, j, 6) form a strip along the trench, closed to the outside.
- The M26 top cells (47, j, 6) are open on all four lateral faces: to the kernel cells (47, j, 5) and (47, j, 7), to the
  next top cell along the trench, and at row 18 to the toe row's soil cell (47, 19, 6). The face below them (46 | 47) is
  sealed.
- The contact's exchange enters the band layers 43–46 of the kernel cells (j, 5) and (j, 7), **half each**. Column 6 is
  sealed there. The far field is the ring cells (j, 4) and (j, 8).
- The wet and dry perimeter together are 2D + w, with D = 0.3125 m = layers 43–47. The placement weights s_k and u_k cover
  the band layers 43–46 only.
- The spill and the overflow return go to (19, 6), outside the fill system. Both are zero in K_fo (checked in A, below).

**(b) Per-row represented transfers.**
- T_j's link term is the network books' L_out − L_in + R_out − R_in + Q_out + O for segment j. O is the overflow, which
  returns to (19, 6).
- The spill is archived as a host total per chunk, so it cannot be split by row. A asserts it is zero; if it is not, the
  per-row T is marked incomplete and the total stands.
- **The host's own transfers along the trench are not metered.** These are between top cells, along the sealed strip, and
  across the pond between rows; the host's flux fields were not archived. L_j therefore includes them. Over rows 0–18 they
  cancel, except at the row 18 | 19 face, which is in the total L.
- The represented total intake is T as registered, with the net A. T + |a⁻_rep| (including the contact's gross in) is
  reported beside it. The two are equal when nothing reverses (F4).

**(c) Events.**
- Every threshold is a volume on the side's own coefficient: thr = n · w · L · d_thr.
  - Represented: n_f,rep on V.
  - Resolved: N_F on F, under each reconstruction.
  - So the resolved E1 under the bottom extrapolation is exactly the registered functional and threshold.
- **E2 at the row** is the row's mean depth ≥ 31.25 mm, as registered (§2.2 (a)). "The bottom cell centre saturated,
  p_b ≥ 0" is exact per column. At the row level, A reports beside it how many columns have p_b ≥ 0 at the E2 time, and the
  first time all four do.
- An onset bracket is t(E2) − t(E1). A depletion bracket is t(E1) − t(E2). A bracket missing either end is open, and its
  width is +inf.
- **"The median row" (P4, P5):** the median over rows 0–18 of the per-row width, an open bracket taken as +inf. This is
  W4b-2r's `trench_onsets` convention; with 19 rows it is the 10th.
- **"Frames where they differ" (§2.4):** frames on which any fill column of rows 0–18 has d_cross ≠ d_reg. ΔF is reported
  per frame, as its maximum over the rows and as the total over rows 0–18. P6 reads the total.

**(d) Readability (§2.6).**
- The representative difference is δ = |x_rep − x_R3|.
- **State:** max(|R2 − R1|, |R3 − R1|) and |R3 − R2|, both reported. The category uses the larger.
- **Reconstruction:** |x_reg − x_cross| on R3, for the depth, F and the event times. It is "n/a" for the metered
  quantities (W, A, the gross terms, s, T, L).
- **Bracketing:** for event times, the larger of the two sides' bracket widths and the quantization (the chunk length at
  the represented event, the frame interval at the resolved one). It is "n/a" for endpoint states: endpoints fall exactly
  on frames and chunk boundaries.
- **Conservation:**
  - for totals, max(|represented domain residual|, |R3 domain residual|, |R3 fill closure residual|) at the endpoint;
  - per row, max(|R3 row closure residual|, |the network books' residual for segment j|). The represented host residual
    cannot be split by row and is reported with the totals;
  - for depths, the volumes divided by n · w · L · (rows), with each side's coefficient, taking the larger;
  - for event times, "n/a": a volume residual has no time equivalent. The endpoint residuals are reported beside.
- **Category:** "readable" when no numeric term exceeds δ/3, otherwise "sensitive on ⟨terms⟩". It is "undefined" when a
  side has no value, for example a row that never depletes.
- A term marked "n/a: ⟨reason⟩" counts as carried for §3.4.

**(e) Top intake and lateral intake (§2.3).**
- The represented top intake cannot be separated from L. It is marked **absent on the represented side**, with that
  reason, and reported as T and L.
- The lateral intake is compared as L_rep = T − rain on the top cell against the resolved s − rain on the strip + |a⁻|.
  The resolved overland part (net) and the gross subsurface part are added together because the represented L cannot be
  split.

**(f) Resolved additions, reported only.**
- **The strip's pond per row.** It is in the fill system's CV (§2.1). P_res = W_j as registered (§2.2 (b)). The pond's
  overland exchange with the soil surface is not in the frames, so its own balance is not closed.
- **The outlet reach's closure** (row 19): ΔW₁₉ = s₁₉ − a₁₉ + y₁₈ − y₁₉. Here y₁₉ is the toe's downstream face, which is
  the domain's y = 4 m face, a SeepageFace in the deck.
- **The domain's subsurface boundary faces** (y = 0, y = 4 m and z = 0, every cell). They are reported beside the domain
  budget, whose registered outflow is `overlandsum` only.
- **On the represented side:** the host's own per-chunk residual summed to each endpoint, and its `subsurf_out`.

**(g) A-I1's scope.** Every field of `W4b2r_E.json` is compared at 1e-12 m³, for both rules where archived:
- the represented `at`;
- the resolved `rules`, `state`, `closure`, `GR2`, `GR3` and `G_at_rep_onset`.

`events` and `onsets` are compared exactly. So is `W4b2r_review.json`'s `budget`, at 1e-12. A-I4 is gated on the books,
as registered; the placement's per-chunk closure is reported beside it.

**(h) Scoring.**
- **P9 "exactly":** the face map's found sets (two owners, misplaced, external, absent) must equal the predicted ones.
  The up- and downstream faces are listed by layer group (43–46, 47), like the side walls. P9's outcome is the same if
  they are not split, because the layer-47 part of a split face would still have its two owners.
- **P8:** scored on its per-row criterion. "+5 % in total" is a fact the review gave (R1) and is reported for R3 beside it.

**Review integration (2026-10-15, after landing).** Codex's review
(`validation/sanity/W4b-2a_critical_review__2026-10-15.md`, untracked) is integrated in the record's §10.
- **No gate, reading or prediction changed.** `W4b2a_review.json` re-scores the predictions from the stage JSONs, and they
  equal `W4b2a_gates.json`. The registered reading is reproduced ("incomplete" on term 2.4), and P10 stays a miss.

Notes against this prereg:
- **§2.3's "total intake" T_j is not the same transfer on the two sides** (record §10.1).
  - The represented T_j is a balance-inferred remainder: it carries the unmetered host transfers, signed, between rows and
    across 18 | 19.
  - The resolved s + |a⁻| is a metered gross intake.
  - The T and L comparisons are provisional. P3's hit stands.
- **§2.6's conservation term is a screening allocation, not a bound** (record §10.2).
  - On totals it is the domain residual. Per row it omits the represented host's part of the row closure, which is unknown.
  - The represented fill system's "budget with its residual" (§3.4) is an identity on T plus the network books' residual.
    It is not a closure of the composite fill.
  - A comparability flag and a qualification status now stand beside every registered category. Qualified: 0 of 1360.
- **§2.5's face map lists face classes, not interfaces** (record §10.3). An up class and a down class are the same
  interface: 11 interfaces, 5 with two geometric owners.
  - Its "two owners" is geometric capacity. In the archived states both owners are active only on the layer-47 sides, in 11
    of 80 chunks.
  - Its candidate constraint "each face one owner" is withdrawn as a construction instruction.
- **§3.4's reading is now versioned** (record §10.5).
  - The registered reader stays. Version 2 (`contract_reading_v2`, a schema of expected terms, budgets, coverage and
    field-specific value rules, tests first) reads "complete" on the real contract and "incomplete" on an empty one.
  - "Complete" means the declared evidence is present, not that the physics is validated or the uncertainty qualified.
- **§4's "complete" branch** (the reference qualification) is the next step, carrying record §10.7's additions:
  - host boundary metering;
  - success criteria declared before the runs;
  - the δ/3 screen kept out of acceptance.
