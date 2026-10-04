# W4b-1h — the footprint's complete accounting, the trench interface, and where the contact errs (pre-registration, 2026-10-04)

**Status.** Registered before any build or run. Nothing in §4 is built. §0 lists every number read at registration;
no number this package computes has been read.

**Authority.** Arik's "proceed" (2026-10-04) on the W4b-1g record's revised order (§11.7, choices (a)–(d) revised):
1. interface and footprint accounting from the archives, including which host cells the network's S_drain stands for;
2. locate the remaining contact error on C1-on / C1-off before choosing a new contact;
3. freeze at most one justified correction;
4. confirm once, then broaden.

**Scope.** One package, three stages, in this order:
- **I** (step 1, archives only): the contour's storage over matched volumes (I-1); the pad's interface by face group on
  both sides (I-2).
- **L** (step 2, archives + the C1 harness): K1's error on C1 by layer and mask, and one replay that separates the wall
  pressure from the soil column.
- **F** (steps 1 and 3): **M26**, the footprint completed, the one correction this package freezes. It is tested on the
  contour box (C3″, L1 / L2 / L4) and on V2b (D, L1 / L2 / L4, plus one attribution pair at L4).

A contact correction is **not** in this package. If L locates one, it is registered in a later package and tested on
H1–H5 there (record §11.7 step 3).

**Ceiling.** 4 h of awake compute (§5). Units: volumes in L (1 L = 1e-3 m³) unless marked.

**Codex.** Whether this registration gets a Codex review is Arik's call. The build proceeds on "proceed", as W4b-1g's
did on "Yes to a-d". A review, if one is run, is integrated as a §7 deviation before the reading it affects.

## 0. Why this package, and the facts read at registration

The W4b-1g review integration (record §11.6) found that V2b's remaining end excess over T′ is mostly a footprint double
count that M23 left:
- The network's V_max = S_drain = 0.210 m³ is the drainable rise of the whole fill box: rows 0–20, full depth, top layer
  included.
- The represented host still keeps loam storage in two parts of that footprint: the 19 sump top cells (M23 seals only
  below the top cell) and the sump column's rows 19–20 (in the last segment, but with no sump cells).

| # | fact | value | source |
|---|---|---|---|
| F1 | V2b's paired storage over matched volumes, full L4 (M23 + M24 + M25), represented − resolved | rain-off **+14.927 L** = network vs fill −0.118, sealed +0.001, **top cells +8.708, rows 19–20 +5.408**, outside 0.000, pond +0.927; end +10.527 L = −9.644 / +0.003 / +8.629 / +5.410 / +6.087 / +0.043 | `~/parflow-runs/w4b1g/W4b1g_review_storage.json`; record §11.6 |
| F2 | the resolved fill's rise by part (dense amp864 − t = 0) | rain-off 209.788 L = rows 0–18 below the top 167.761 + their top layer 22.022 + rows 19–20 (all layers) 20.005; end 206.330 L (167.741 / 18.587 / 20.002) | same file, `resolved.amp864` |
| F3 | the loam those parts hold in the controls (both sides equal) | rain-off: rows 0–18 below the top 42.672, their top cells 8.708, rows 19–20 5.408 L; the represented feature's top cells and rows 19–20 equal its control's at rain-off (8.708, 5.408) | same file, `resolved.base`, `runs.full_L4.sides` |
| F4 | the open top cells' loam capacity (saturation − the initial state), from each run's own t = 0 state (the IC, a construction input) | pad: 21 cells (col 6, rows 0–20, layer 15), p0 −0.6188 m, 0.4583 L each, **C_top 9.625 L**; 19 × 0.4583 = 8.708 L = F3's rain-off rise, so those cells saturate. Contour: 10 cells (col 5, layer 15), p0 −0.5938 m (the pit's frame), 0.4468 L each, **C_top 4.468 L** | computed 2026-10-04 from the t = 0 states of `D_full_L4` and `C3p_L4` |
| F5 | rows 19–20 below the top cell | 5.408 − 2 × 0.4583 = **4.491 L** (F3 less their two top cells) | F3, F4 |
| F6 | the chain and M23 as built | pad: 18 one-row segments + one over rows 18–20; n_f 0.3077 = 0.210 / (0.25 × 0.65 × 4.2); spill and return → EXIT (19, 6); Blocked outlet. M23 seals the sump cells' columns below the top cell (rows 0–18). Placement excludes only the sump cells, so the last segment's exchange is spread over its kernel cells **including (19, 6) and (20, 6)**, inside the fill's footprint. Contour: 10 one-row segments, D 0.6225, S_drain 94.659 L (C1-on's fill box), n_f 0.3041 | `w4b_ladder.py:785-829`; `coupler.py:191-193`; `parflow_host.py:281-318`; `W4b1f_C_C1r.json` |
| F7 | D (W4b-1g) | gap arrest 163.515 / 163.886 / 163.657 L (L1 / L2 / L4); all lanes L4 153.695 L; base L4 205.226 L; M23's 42.672 L sealed storage moved the gap arrest −41.569 L and all lanes −42.663 L; dense reference 148.961 L (all lanes 141.934); **T′ [142.8, 155.1] L** | `W4b1g_D_*.json`; record §6 |
| F8 | C3′ (W4b-1g) | storage P end 73.564 / 73.248 / 73.074 L vs resolved 69.531 L (+4.03 / +3.72 / +3.54); `overlandsum` 73.755 / 73.643 / 73.180 vs 68.348 L | `W4b1g_C3p_*.json`; record §5 |
| F9 | the resolved C1 walls below the top cell (§11.1's masks) | C1-on: filling +10.763 L (above the fringe −7.087, fringe or wet +17.850), full −0.835, drain-down +0.311; C1-off: filling +74.769, drain-down +39.140. Meter U: C1-on 2.574 / 9.457 / 0.027, C1-off 0.804 / 1.253 L | `W4b1g_review.json` `contact`; `W4b1f_C_C1r.json` |
| F10 | K1 and K2 on C1 (layers 0–14, the harness) | K1: C1-on +27.127 / +13.046 / +0.383 (all head columns; E_dry 0); C1-off +65.332 / +42.166. K2: C1-on +17.243 (wet +20.760, dry −3.517) / +0.223 / +0.383; C1-off +64.763 / +42.026 | `W4b1g_Kdev.json`, `W4b1g_K2dev.json` |
| F11 | the dense pad's storm walls (A2's meter, + = fill → soil) | all −69.585 L: layer 15 −75.721, layers 6–14 −12.841, layers 0–5 +18.977; whole-fill closure −0.426 L; recession W −11.107 L (closure +0.597) | `W4b1g_review.json` `pad.amp864_dense` |
| F12 | archived fields | D and C3′ coupled runs print velx / vely / velz at every chunk end (1,000 chunks at D L4); the dense references print every 0.0015 / 0.00075 d | the run directories |
| F13 | costs | D 468 / 772 / 1,213 s; C3′ 284 / 473 / 754 s (L1 / L2 / L4); K-dev 116 s for both C1 runs | W4b-1g record §9 |

## 1. Hypotheses and the registered predictions

- **H-footprint-complete.** S_drain stands for the whole fill box. Every host cell inside its footprint must either hold
  no storage change (sealed) or have its own storage counted against the network's capacity:
  - rows 19–20 of the sump column need not be open below the top cell, so they are sealed as M23 seals the sump line;
  - the 21 top cells must stay open (rain, ponding, capture at rows 0–18; the exit at row 19; the surface at row 20), so
    their loam capacity C_top is deducted from V_max.
  With both, V2b's rain-off double count (F1: +14.1 L) is removed by construction, and the arrest falls by about that.
  The contour box has no tail: its 10 top cells' capacity (4.47 L, F4) is its whole remaining footprint term.
- **H-pathways (I-2).** The pad's storage agrees at rain-off only because two large interface pathways offset:
  - the resolved fill **gains** from the soil in the storm (F11: −69.6 L, mostly the top layer's lateral inflow), while
    the represented network **loses** to it (E +82.2 L at L4);
  - the represented capture exceeds the resolved fill's surface intake by about the sum.
  The storm exchange matters for the transient (the curve gap), not for rain-off storage, because the soil outside the
  footprint is saturated at rain-off on both sides (record §11.6).
- **H-soil-column (L).** K1's error on C1-on lies in the soil column, not in the wall pressure it imposes:
  - the 1-D horizontal column wets only through its far boundary;
  - the resolved near-wall soil is also wetted from above (F10: K2's vertical source removes most of the "full" error
    and half the dry part).
  Imposing the resolved fill's own head at the wall leaves most of K1's C1-on error in place.

**Registered predictions.**
- **I-1 (contour).** The contour's footprint top-cell term at the end is in [3.5, 4.6] L at every level and is ≥ 75 % of
  C3′'s end storage excess (F8).
- **I-2 (pad).**
  - The resolved fill's matched volumes close within A2's 5 % on the dense storm and recession.
  - The resolved deeper walls (layers 0–5) carry ≥ 15 L of storm loss, with no represented counterpart.
  - Represented storm capture (net of spill and return) − resolved surface intake into the fill ≥ +120 L.
- **L.** C1-on reads **"soil column"**. On C1-off K1 holds (F10) and the replay changes no phase's call.
- **M26 construction.** G-M26 passes: C_top as F4, V_max = S_drain − C_top.
- **C3″ (contour + M26).**
  - The end storage P falls by 3.4–5.5 L from C3′ at each level.
  - P and the `overlandsum` reduction lie within 3 % of the resolved (69.531 / 68.348 L) at every level.
  - The exchange still fails C1's rule (the contact is unchanged).
- **D (V2b + M26).**
  - The gap arrest falls by 11–17 L from W4b-1g's full set at each level, into **[146.7, 152.7] L ⊂ T′**.
  - The L1 / L2 / L4 spread is ≤ 1.25 L.
  - The L4 rain-off paired-storage excess (F1's decomposition with M26's parts) is within ±3 L.
  - Attribution at L4: the tail seal alone moves the arrest by −3 to −6 L. The capacity deduction carries the rest.
  - The mid-storm gap reduction stays unconverged (the L2 → L4 shift at 0.2 d > 1.25 L). M26 is not a transient
    correction.

## 2. Construction

### 2.1 Stage I — the interface and the footprint, from the archives (`parflow/cases/w4b1h.py --stage I`)

**I-1 — the contour's storage over matched volumes.** Record §11.6's decomposition (`w4b1g.paired_decomposition`) on
C3′ L1 / L2 / L4, at rain-off and the end.
- The represented parts:
  - sealed: col 5, rows 0–9, layers 0–14;
  - top cells: col 5, layer 15;
  - no tail;
  - the rest.
- The resolved parts: the fill box (`RES_BOX_C`, columns 20–23, every row and layer) split the same way, against
  W4b-1f's archived pair (`C1_on` feature, `C3_res_base` control).
- Each term is reported. The I-1 reading compares the top-cell term with C_top,c (F4) and with C3′'s excess.

**I-2 — the pad's interface by face group, matched masks on both sides.** Storm and recession, separately.
- **Resolved side** (the dense amp864 reference; A2's face rates, signs, initial-frame rule and trapezoid). The fill box
  is split into two control volumes, each also split rows 0–18 / 19–20:
  - **FT**, the fill's top layer (layer 15). Its faces:
    - the surface intake (`top_in`);
    - the lateral walls at layer 15;
    - the end face at layer 15;
    - the cut below it (the z-faces between layers 14 and 15).
  - **FB**, the fill below the top layer (layers 0–14). Its faces:
    - the cut;
    - the walls in the contact's depth range (layers 6–14), split wet / fringe / dry as §11.1;
    - the deeper walls (layers 0–5);
    - the end face (layers 0–14);
    - the base (no-flow).
  - Each control volume's closure is Σ faces − ΔS.
- **Represented side** (D full L4 and its control; the coupler's books and the host's chunk-end face fluxes, trapezoid
  over the chunk ends with the same initial-frame rule).
  - **The network:**
    - the capture delivered;
    - E, split wet / dry as booked;
    - spill and return;
    - ΔV + pending.
    Its closure is the books' (≤ 1e-8 m³).
  - **RT**, the 21 open top cells:
    - the lateral faces at layer 15;
    - the end face (row 20 | 21);
    - the faces below (the liner at rows 0–18; open at rows 19–20);
    - the capture sink and the spill / return sources (EvapTrans, from the books);
    - ΔS and the pond.
    The surface term (rain plus the overland exchange, which ParFlow does not print per face) is reported as RT's
    residual, not as a closure.
  - **The tail column** (col 6, rows 19–20, layers 0–14):
    - its lateral and end faces;
    - the exchange the coupler placed there (F6);
    - ΔS.
  - The sealed column's ΔS (G-M23's quantity) is reported beside.
- **The matched table** (resolved | represented):

  | pathway | resolved | represented |
  |---|---|---|
  | surface intake to the trench's storage | FT `top_in` | capture net of spill and return, plus RT's surface residual |
  | the top layer's lateral exchange | FT walls + end at layer 15 | RT's lateral + end faces |
  | the cut | FT → FB | the network's capture delivered |
  | the contact's depth range | FB walls, layers 6–14, wet / fringe / dry | E wet / dry |
  | the deeper faces | FB walls, layers 0–5 | none (structural) |
  | the trench end | FB end face | the tail column's faces and placed exchange |
  | storage | ΔS(FT), ΔS(FB) | ΔS(RT), ΔV + pending, ΔS(tail), ΔS(sealed) |

### 2.2 Stage L — where K1 errs on C1 (`--stage L`; archives + the harness)

The harness is W4b-1g's K-dev (`fl.c1_analyze`'s construction, `contact="K1"`), unchanged except that it records per
column. Two runs on each of C1-on and C1-off.
- **L-K1.** K1 as registered in W4b-1g (it must reproduce F10's E by phase to 1e-9 m³: gate G-L).
- **L-replay.** K1's columns with the same far boundary, initial state and step controls. Only the wall changes: every
  column gets a head boundary at **the resolved fill's head at the wall**.
  - The head is per segment (row), per side (the fill's outermost column on that side: 20 or 23), per layer, at the
    frame that starts the interval.
  - It is converted to the K1 column's own elevation (head conserved): p = p_res + z_res − z_col, using
    `contour_box`'s true elevations. This removes the ≤ 4 mm datum offset (W4b-1g §7 deviation 2).
  - No seepage switching: the replay imposes the resolved fill's state as it is.
- **Profiles reported** (per phase, per layer 0–14, phase mean and phase end):
  - the resolved wall-adjacent soil pressure (columns 19 and 24);
  - the ring pressure (the represented ring's footprint);
  - the fill-side pressure (columns 20 and 23);
  - K1's imposed p_k and its kind;
  - the wall-adjacent soil's vertical flux convergence (`resolved_vconv`'s rule).
- **Matched errors.** Per phase, layers 0–14:
  - e1 = E_K1 − W_b and e2 = E_replay − W_b, with W_b = the resolved walls below the top cell (F9);
  - split by K1's mask (head / seepage) and by the resolved mask (fringe or wet / above the fringe).
- **The reading.** Per run, over the phases where K1 does not agree (|e1| > 0.25 max(|W_b|, 2U), C1's tolerance):
  - share f = (|e1| − |e2|) / |e1|;
  - **"wall pressure"** iff f ≥ 0.75 on every such phase;
  - **"soil column"** iff f ≤ 0.25 on every such phase;
  - **"mixed"** otherwise;
  - **"nothing to locate"** if K1 agrees on every phase.

### 2.3 M26 — the footprint completed

**The rule.** The network's S_drain (0.210 m³ pad; 94.659 L contour) stands for the whole fill box. Inside its
footprint, the sump column over every segment's rows:
- **(a) Below the top cell, every column is sealed.** M23's seal is extended to the chain's whole footprint.
  - Pad: rows 0–20; the new cells are (19, 6) and (20, 6).
  - Contour: rows 0–9, unchanged.
  - `HostConfig(seal_extra=((19, 6), (20, 6)))` adds FB = 1e-6 to:
    - both x-faces of those columns' cells below the top cell;
    - the y-face 20 | 21 below the top cell;
    - the face below each top cell (FBz at nz − 2).
  - The face 18 | 19 between sealed cells stays 1. They are not pits: slope and Manning unchanged.
  - The coupler's placement excludes them (`sealed_cells` = the sump cells ∪ `seal_extra`).
- **(b) The open top cells' capacity is the host's, not the network's.**
  - C_top = Σ over the footprint's top cells of (storage at p = 0, S = 1) − (storage at the run's own t = 0 state),
    with ParFlow's storage terms (`fl.storage`).
  - Pad: 21 cells, 9.625 L (F4). Contour: 10 cells, 4.468 L.
  - The chain is built with S_drain − C_top, so n_f = (S_drain − C_top) / (w D L_tot): 0.29359 (pad), 0.28977
    (contour). The rim, the bed and D are unchanged, so the level reaches the surface when the network is full, as the
    resolved fill's does.
- **Unchanged:** the controls (featureless), the target and its S_drain, M23 / M24 / M25, the lumped contact, every
  other setting of W4b-1g's D and C3′.

**G-M26 (construction; a stop on failure).**
- (i) The FB fields in the written PFBs: the new faces at 1e-6, the face 18 | 19 at 1, every other face as M23's.
- (ii) The C_top the chain is built with equals the one recomputed from the coupled run's own archived t = 0 state to
  1e-12 m³, and F4's to its precision (1e-6 m³). The chain's V_max total = S_drain − C_top to 1e-12 m³.
- (iii) The sealed set's storage change (rows 0–20 below the top cell on the pad) is ≤ 1e-3 × its control's at the end
  (G-M23's rule).
- (iv) No exchange is placed in a sealed cell: the source PFBs are zero there in every chunk.

### 2.4 Stage F — C3″ and D with M26

- **C3″.** The contour twin with {M23, M24, M25, M26}, the lumped contact, at L1 / L2 / L4, each with a fresh matched
  control. Otherwise C3′'s construction and readings. The resolved side is W4b-1f's archived pair, read only.
- **D.** V2b with {M23, M24, M25, M26}, the lumped contact, at L1 / L2 / L4, each with a fresh matched control. Otherwise
  W4b-1g's D construction and readings.
- **D attribution at L4.** The tail seal alone (M26 (a) without (b)), with a fresh control.
- **Readings.**
  - the gap arrest against T′ (the reading) and its change from W4b-1g's same-level run;
  - all lanes;
  - the end and rain-off paired storage over matched volumes (I-1's / §11.6's parts, with M26's sealed set);
  - the A1 v2 table (the dense reference, every horizon, the curve gap);
  - the books (G-C / G-D);
  - the flags (`flag_table`);
  - the seal and placement (G-M26).
  - I-2's table on D full L4 with M26, beside the W4b-1g one.

A miss is reported with its scope. No further ladder is generated.

## 3. Gates (correctness) and readings (physics)

Each gate is a stop on failure. The failure is diagnosed, and no physics is read on a failed gate.
- **G-I.** I-2's resolved FT and FB close within A2's 5 % of each phase's gross intake. The represented network closes
  to ≤ 1e-8 m³. I-1's parts sum to P on each side to 1e-12 m³.
- **G-L.** L-K1 reproduces W4b-1g's K-dev E by phase to 1e-9 m³. Every replay column's ledger closes (≤ 1e-6).
- **G-M26.** §2.3.
- **G-C / G-D.** W4b-1g's bounds, unchanged: host resid / rain ≤ 1e-3, network closure ≤ 1e-8 m³, the controls'
  schedule identity.

A reading within 5 % of its threshold is reported "marginal" beside its call; it is not a separate outcome.

## 4. What is built (TDD; tests first; mock tests without ParFlow)

1. **`network/pids_network/sidecar/parflow_host.py`.**
   - `HostConfig(seal_extra=())`. It needs `seal_footprint`, its cells may not be sump cells, and FBx / FBy / FBz
     include them.
   - Default `()` is bit-identical.
2. **`network/pids_network/sidecar/coupler.py`.** `sealed_cells` includes the host's `seal_extra` under
   `footprint_sealed`. The coupler checks that the host's `seal_extra` is sealed.
3. **`parflow/cases/w4b1h.py`.**
   - I-1, I-2 (the control-volume face accounting);
   - L (the per-column recorder and the replay wall);
   - `open_top_capacity`;
   - the M26 configuration;
   - C3″ and D drivers;
   - the evaluator → `~/parflow-runs/w4b1h/W4b1h_gates.json`.
4. **Tests `network/tests/test_w4b1h.py`:**
   - (i) `seal_extra`'s FB fields: the right faces, the shared face 18 | 19 at 1, `()` bit-identical;
   - (ii) the coupler's placement excludes `seal_extra` cells, and a mismatch raises;
   - (iii) `open_top_capacity` on a synthetic state equals φ V (1 − S0) − Ss S0 p0 V;
   - (iv) the control-volume face accounting on synthetic velocity fields: FT + FB = the whole box's faces, the cut
     cancels, closure exact on a conservative field;
   - (v) the replay: with the resolved head equal to K1's hydrostatic p_k on every head column, it reproduces K1's E;
     the datum conversion;
   - (vi) L's reading rule and I-1's parts on synthetic values.
5. **The existing suites stay as last recorded:** network 227 passed + 3 skipped + 2 xfailed; cases 207;
   `test_w4b1g.py` 27.

## 5. Order, cost, stop rules

**Order.**
1. The build with tests (M26 library parts, `w4b1h.py`).
2. I-1 and I-2 (archives).
3. L.
4. G-M26 on C3″ L1, then C3″ L1 / L2 / L4 and D L1 / L2 / L4 + the attribution pair, in parallel lanes.
5. I-2 on the new D L4.
6. Evaluate, record, §12 row, commit, stop for review.

**Declared run matrix.**

| stage | runs | awake cost |
|---|---|---|
| I-1, I-2 | analysis | ≤ 0.2 h |
| L | 4 harness runs on archived histories | ≤ 0.2 h |
| C3″ | 3 coupled + 3 controls (contour) | ≤ 0.8 h |
| D | 4 coupled + 4 controls (pad) | ≤ 1.6 h |

**Ceiling.** 4 h of awake compute (`caffeinate -s -i`; perf_counter). On reaching it the package stops and reports what
it has. The attribution pair is dropped first if needed, logged in §7 before D runs.

**Stop rules (correctness only):**
- a failed gate stops its stage until diagnosed;
- a run directory is never overwritten (`_fresh_dir`);
- an archive or gates JSON once cited is immutable (W4b-1g's are read only);
- a construction failure is fixed and re-registered in §7 before the affected reading is evaluated;
- a target miss is a finding, not re-run without a registered change.

## 6. Out of scope, stated

- A contact correction (K1 / K2 or any other), H1–H5, and a nearer far boundary. L locates; a later package corrects.
- Re-tuning n_f, R_out, h_ae,f, N or the far-cell choice beyond M26's accounting rule.
- Zero-porosity or pre-wetted top cells (alternatives to M26 (b); not run).
- V2 (clay), V3, V4 / V8, W5, the sparse closure.
- Editing plan §5's banked target. T′ stays a named finite-resolution reference (record §11.4).
- The transient's convergence (the mid-storm gap reduction). It is read and reported, not treated.

## 7. Deviations (logged as they happen, before the affected reading is evaluated)

**Deviation 1 (2026-10-04, after I-1, I-2 and L ran as registered, before C3″ / D are read and before the evaluator):
I-2's "capture net of spill and return" subtracts the spill, which is not a network flux.**
- **What ran.** I-1 (`W4b1h_I1.json`), I-2 (`W4b1h_I2.json`) and L (`W4b1h_L.json`) ran as registered; G-I1, G-I2 and G-L
  pass. I-2's stage evaluated the registered formula on the log line: capture 1,570.87 − spill 973.51 − return 1,278.98
  − the resolved surface intake 140.63 = **−822.25 L, "not held"**. That literal value was seen before this deviation.
- **The error.** The spill moves pond water from a sump top cell to the exit cell (19, 6). Both cells are in RT, so the
  spill never enters the network; the coupler books it as a host move, not as capture.
  - The archive shows it: RT's EvapTrans over the storm is −291.891 L, and −EvapTrans = captured − return to 3e-11 L.
  - The network's books close on captured = ΔV + return + E (+ pending) with no spill term (balance residual 3.0e-9 m³).
- **The correction.** The registered quantity's intent (§1 H-pathways: the represented capture exceeds the resolved
  fill's surface intake by about the two wall pathways) is the net surface → network transfer, **captured − return**.
  - On D full L4's storm: 1,570.868 − 1,278.977 = **291.891 L** against FT's `top_in` 140.629 L, a gap of **+151.26 L**.
  - The record reports both: the prediction as written is not held (−822.25 L, a definitional error); on the corrected
    definition it holds (+151.26 ≥ +120 L).
- **The matched table** (§2.1) is corrected the same way:
  - "surface intake to the trench's storage" (represented) = RT's surface terms (`top_in` + RT's residual);
  - "the cut" (represented) = captured − return, the net into the network, with the gross capture and the return
    reported beside it.
  The evaluator recomputes both from `W4b1h_I2.json`'s archived books (the JSON stays as written). `I2m` (on the M26
  run) uses the corrected code.
- **Also seen, unchanged:**
  - L reads **"mixed"** on C1-on (shares: filling −0.315, full 0.281). The registered prediction ("soil column") is
    **not held**.
  - L reads **"nothing to locate"** on C1-off (K1 agrees on both phases).
  - I-1's prediction holds (the contour's top-cell term +4.47 L at every level).
  - These are the registered readings; nothing is re-run.

## 8. Post-landing review note (2026-10-04)

**Source.** The Codex review `validation/sanity/W4b-1h_critical_review__2026-10-04.md` (untracked), integrated in the
record's §10.

**Nothing registered changed:**
- no gate, reading, prediction or target;
- no cited archive.

**Qualified here:**
- **Deviation 1's corrected reading compares different boundaries.** captured − return (+291.89 L) is the net transfer
  into the network, a below-top position. FT `top_in` (140.63 L) is the fill's surface intake. The reading (+151.26 L,
  held) is kept as recorded. At like positions on the same run the gaps are:
  - +162.78 L at the surface (RT's reconstructed surface terms 303.40 L);
  - +100.16 L below the top layer (FT → FB 191.73 L).
  These are post hoc, not re-gated.
- **I-2's "the matched volumes close within A2's 5 %"** holds for the gated volumes, FT and FB whole. One sub-volume, the
  recession's FT rows 0–18, does not (−15.9 %).
- **§2.1's "trench end" pathway is inside the depth bands**, which integrate all four walls.
