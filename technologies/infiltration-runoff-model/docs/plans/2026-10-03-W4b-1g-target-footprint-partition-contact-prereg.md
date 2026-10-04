# W4b-1g — V2b's target, the footprint, the capture partition and the contact model (pre-registration, 2026-10-03)

**Status.** Registered before any build or run; nothing in §4 is built, and no number this package computes has been
read (§0 lists what was read and what was only counted).

**Authority.** Arik's "Yes to a-d" (2026-10-03) on the W4b-1f record's open choices (`validation/sanity/W4b-1f_loam_physics__2026-10-03.md` §6):
- (a) re-read A on a storage-consistent identity, then M23 + D;
- (b) a contact-model registration, with C1's harness and the contour box as its test bed;
- (c) re-derive V2b's target from a storage-based or densified meter before any further fitting;
- (d) adopt M24 for the partition, with a rule for the rain-switch sliver.

**Scope.** One package with six stages, in this order:
- **T** (c): archives only;
- **A′** (a): archives only;
- **P** (d): a build; read on C3′ and D;
- **K** (b): the harness on archived histories, plus two new resolved contour runs;
- **C3′**: the contour box with the frozen set;
- **D**: V2b with the frozen set.

**Ceiling.** 8 h of awake compute for K–D (§5). Units: volumes in L (1 L = 1e-3 m³) unless marked.

**Codex.** Whether the prereg gets a Codex review is Arik's call. The build proceeds on "Yes to a-d", as W4b-1f's did. A
review, if one is run, is integrated as a §7 deviation before the reading it affects.

## 0. Why this package, and the facts read at registration

W4b-1f left V2b 38 L above its band with every numerical lever exhausted:
- the end arrest is chunk-converged (0.44 L), and M24 moves it by ≤ 0.29 L;
- three findings stand: the footprint double count (on both constructions), the represented contact's failure on
  matched conditions (rain on and off), and a biased reference meter under V2b's own band;
- its gates kept the footprint correction (M23) out of D because A's identity failed on that reference meter.

**A correction to the W4b-1f record, found while preparing this registration.**
- W4b-1f §0-4 / §6 said the gap-lane bias "cannot be computed per lane from storage". That is true of storage alone.
- But all three pad references wrote ParFlow's own `overlandsum` for every dump interval:
  `loam_{feat_w0.3_sb3,feat_w0.3_sb3_ks86.4,base}_pad_ps0.1_sd0.6_g48x24x16`, 40 storm + 40 recession files each,
  counted 2026-10-03, values not read.
- `overlandsum` is ParFlow's boundary outflow per cell. It is accumulated at every solver step from the end-of-step
  pressure (`overlandsum.c`: Manning on each boundary cell × dt) and reset after each write
  (`solver_richards.c:4030`).
- It is the represented host's own lane meter (`parflow_host.py:854-855`), so it is per-lane and solver-consistent,
  and it can be checked against storage.
- W4b-1f did not use it. The W4b-1f record gets an appended correction in this commit.

| # | fact | value | source |
|---|---|---|---|
| F1 | V2b's arrest, M24 (W4b-1f D) and the registered law (W4b-1d) | 205.159 / 205.340 / 205.255 L; 204.869 / 205.306 / 205.218 L at L1 / L2 / L4 | `~/parflow-runs/w4b1f/W4b1f_D_<lv>.json`; `~/parflow-runs/w4b1d/W4b1d_V2b.json` |
| F2 | V2b's band and how it was built | [157, 167] L = (0.77 ± 0.1 × 0.23) × S_drain 0.210 m³ (the plan's banked 0.77, ± 10 % of the deficit); the reference's own gap-lane Manning value 159.4 L (amp864) = 0.759 × 0.210, i.e. the band's centre sits 2.3 L above it | plan §5; W4b prereg §4 row V2b; `w4b_ladder.REF` |
| F3 | the Manning reconstruction's bias (rain − storage = outflow) | over-reads 0.39 / 0.47 / 0.69 % (amp864 / amp86.4 / base); the all-lanes paired reduction 154.164 (Manning) vs 143.273 L (storage) | W4b-1f record §1 A3; `W4b1f_A.json` |
| F4 | A3's clause values (archived; NOT A's reading, which was "not readable") | (a) the sump column's \|cpl − ctl\| / ctl = 0.00096–0.00099 (threshold 0.25); (b) E_x = 52.856 L vs ΔS_strip(base) = 56.729 L (ratio 0.068, threshold 0.25); the validated A2 storm wall flux = a 68.880 L gain (U 9.27 L) ≥ the 21 L clause | `W4b1f_A.json`; record §1 |
| F5 | the contour box's footprint (C3, current convention) | E_x = 23.59 / 23.42 / 23.29 L vs the strip's 24.92 L; resolved P 69.531 L (storage), 69.800 L (Manning) | `W4b1f_C_C3.json` |
| F6 | the lumped contact on C1's histories (the K dev set) | C1-on: filling +23.913 vs W −10.052 L (U 2.574), full −0.669 vs −1.959, drain-down +0.578 vs +0.291; C1-off: filling +100.009 vs +75.065 (U 0.804), drain-down +71.406 vs +39.143 (U 1.253); E_dry = 0 on both | `W4b1f_C_C1r.json` |
| F7 | the lumped contact's construction | per segment one wet and one dry CYLINDRICAL Richards model at r_eq = (2D + w)/(2π) (0.247 m pad, 0.238 m contour) to R_out 0.5, N 96, gravity off; both start UNIFORM at the band's thickness-weighted mean far ψ; the wet model's wall = the s-weighted fill pressure on the wet fraction (2 min(d − h_ae,f, D) + w)/(2D + w) of the perimeter, which includes the bed w and the fill's fringe (h_ae,f = −1/14.5 m); the dry model's wall = a seepage face (soil → fill only) on the rest; far = the s- / u-weighted ring pressure over the 9 band layers (6–14, centres 0.094–0.594 m deep); the exchange is placed in the kernel columns (sump column included) | `coupler.py:255-270, 304-376, 398-447, 548-561`; `radial.py` |
| F8 | the rain-switch sliver | the chunk before rain-off: M24 (W4b-1f D) dt 0.000118 / 0.000220 / 0.000189 d, spill 11.28 / 4.80 / 2.01 L, against 5.09 / — / 1.27 L per preceding full chunk (0.00236 / — / 0.00059 d); the registered law (W4b-1d) dt 0.001722 / 0.001022 / 0.000028 d, spill 8.36 / 3.55 / 2.35 L | `coupled.npz` `times`, `spill` of `w4b1f/D_V2b_<lv>`, `w4b1d/V2b_<lv>` |
| F9 | the geometry both references share | the represented chain's bed sits at the water table (z_wt 0.35 m above the base: pad bed = surface − 0.65 m; contour D_eff 0.6225 m); the resolved fill is full depth to the no-flow base on both | `w4b_ladder.py:34, 794-808`; `contour_box.py`; W4b prereg D1 |
| F10 | costs | the C1 harness 48–52 s per run; resolved contour run ≈ 1 min; V2b coupled 427 / 723 / 1,210 s awake (M24, with the feedback loop); C3 ≈ 1,260 s for 3 pairs | W4b-1f record §7 |

## 1. Hypotheses and the registered predictions

- **H-meter (T, A′).** The Manning reconstruction is a trapezoid over 0.015-d snapshots of a curved hydrograph, about
  4.8 solver steps per interval. `overlandsum` integrates the same law at every solver step, so it closes the
  storage balance and carries no such bias. V2b's band, re-derived on it with the band's own rule, is the target this
  package reads D against.
- **H-footprint (carried from W4b-1f).** In dense mode the host keeps loam in the sump column that its control also
  wets, while the network stores the fill's volume on top. M23 seals the footprint below the top cell.
- **H-lumping (K, new).** The contact's failure on matched conditions comes from lumping a depth-varying contact into
  one wet and one dry radial model (F7):
  - **(i) The initial state.** The uniform band-mean start gives the soil next to the rising water the storage
    deficit of soil ≈ 0.3 m drier (θ deficit ≈ 0.08 at ψ −0.3 m vs ≈ 0.004 at −0.03 m). This drives the loss into
    dry loam (C1-off filling +33 %).
  - **(ii) The wet/dry split.** The wetted near-wall soil belongs to the wet model. When the level falls, it cannot
    seep back through the separate dry model, which never wetted. This drives the drain-down (+82 %).
  - **(iii) The bed.** The bed is counted as wall against band soil, while the soil under the bed is saturated and the
    resolved fill continues below it.
  - **(iv) The geometry.** A cylinder at r_eq stands in for two planar trench walls.
- **H-vertical (K, conditional).** The storm's soil → fill gain above the water level (A2: −79.8 L dry part) needs the
  near-wall soil's rain-fed wetting, which a horizontal column receives only through its far boundary.
- **H-sliver (P).** The chunk snapped to the rain switch drains the pond carried from a full chunk over a sliver of
  time (F8). The excess spill and the per-chunk peak are artifacts of the chunk length, not of the capture law.

**Registered predictions.**
- **T.** The `overlandsum` meter closes to ≤ 2e-4 of the rain on each reference. The re-derived arrest (amp864) lies in
  **[145, 155] L**, below the Manning 159.4 L.
- **A′.** G-A′ passes: storage P vs the `overlandsum` all-lanes reduction within 0.5 % on the resolved side. A′ reads
  "both". The clause values are already known (F4); only the identity is new.
- **P.** With the sliver rule no chunk before a switch is shorter than half its nominal. The rain-off chunk's spill
  rate is ≤ 1.5 × its predecessors' mean. The base arrest (M24 + M25) is within 1.25 L of W4b-1f's D at L4.
- **K.**
  - K1 holds on C1-off and is "partial" or "fails" on C1-on. K2 is then built, and K2 holds on C1-on and C1-off.
  - The candidate is confirmed on the held-out contour runs, and no pad phase reads "contact fails".
- **C3′.** Under M23 the represented end reduction lies within 10 % of the resolved one at every level.
- **D.**
  - M23 lowers the L4 arrest by 40–55 L.
  - The full frozen set's L4 arrest lies inside the re-derived band.
  - If a contact candidate is in the set, the storm exchange is a soil → fill gain (A2's sign).

## 2. Construction

### 2.1 Stage T — V2b's target from the solver's own outflow (archives only; `parflow/cases/w4b1g.py --stage T`)

**The meter.** Each pad reference has 40 storm + 40 recession `overlandsum` files. For each:
- O_i (1, ny, nx) [m³] is the outflow booked per cell over dump interval i;
- the cumulative series is Q(t_i) = Σ_{m ≤ i} O_m, with linear interpolation inside an interval for the horizons;
- lane ℓ's outflow is the sum over its columns of the y = W edge row (row 23): the gap, trench lane, monitor and all
  lanes (`pad_geometry`, as `extract_reference_series`);
- any outflow booked off that row is reported (expected 0).

**Validation (G-T), per run.**
- The closure c = rain − ΔS − ΔPond − Σ O over the whole run (0–0.9 d), where:
  - rain = 0.5 m/d × 0.6 d × the top area;
  - ΔS = Σ (φ S + Ss S p) V from the run's own `press` / `satur` / porosity / specific-storage PFBs (W4b-1f A3's
    storage);
  - ΔPond is from the top cell's positive pressure.
- The meter is validated iff |c| ≤ 1e-3 × rain on each of the three runs (the host ledger's bound), AND the paired
  residual |c(amp864) − c(base)| ≤ 1.25 L (A1's arrest budget).
- The same closure is reported at rain-off.

**The re-derived target T′.**
- arrest_ref′ = Q_gap(base) − Q_gap(amp864) at 0.9 d.
- c′ = arrest_ref′ / S_drain with S_drain = 0.210 m³ (registered, unchanged).
- **T′ = [c′ − 0.1 (1 − c′), c′ + 0.1 (1 − c′)] × S_drain**, rounded outward to 0.1 L. This is the band's own rule (± 10 %
  of the deficit), centred on the reference value.
- Reported beside it:
  - the same rule on the Manning value 159.4 L, which separates the meter's shift from the banked 0.77's rounding (F2);
  - amp86.4's value (the fill-K sensitivity);
  - the gap-lane reduction at 0.1 / 0.2 / 0.6 d;
  - the all-lanes reduction (for A′);
  - the per-interval resolved hydrograph (for P's binned metric).
- **The contour pair.** The same meter and closure on W4b-1f's resolved contour pair (`C1_on`, `C3_res_base`; their
  decks printed `overlandsum`). The resolved C3′ reduction is taken from it, on the x = L edge.

**T's reading.**
- **"target re-derived"** iff G-T passes. T′ is then V2b's band for every W4b-1g reading, and the original [157, 167] is
  reported beside every one.
- Plan §5 is NOT edited by this package; the record proposes the edit and Arik decides.
- **"meter not validated"** otherwise. The fallback is the densified rerun:
  - the three references rerun into a fresh directory with the deck unchanged except dumps every 0.0015 d (10×);
  - the Manning reconstruction and `overlandsum` read on the dense frames, with the same closure;
  - the deck knob is built only then, and logged in §7.
  - If that also fails, T reads **"no storage-validated target"** and D is read against the original band only.

T is computed before any W4b-1g coupled run, and before K's held-out runs.

### 2.2 Stage A′ — A re-read on the solver's meter (archives only; `--stage A1p`)

**G-A′.**
- W4b-1f §2.1's identity is used with the resolved metered reduction replaced by the `overlandsum` all-lanes paired
  reduction (T): |P(storage) − M| ≤ 5 %.
- The represented side is unchanged (the host's `overlandsum` lanes): −0.10 / −0.21 / −0.13 % (`W4b1f_A.json`).
- A2's storm meter is validated, unchanged (0.22 %).

**The reading.** W4b-1f §2.1's rule verbatim, with its §7 deviation 2 precedence, on the archived clause values (F4):
"not readable" (G-A′) > "both" > "footprint" > "contact" > "neither".

**What it is.** A registered re-reading on a corrected meter, made with the clause values already known. It is not a
test of H-footprint. The tests are C3′ and D.

**What follows.** On "footprint" or "both", M23 (§2.5) is built and carried into C3′ and D (W4b-1f §2.1's rule).

### 2.3 Stage P — M24 adopted, the sliver rule (M25), the binned hydrograph

- **M24 is the capacity law of every W4b-1g coupled run:** `capacity_law="axial"`, as in W4b-1f D. The Coupler's
  default stays "registered", so earlier drivers reproduce bit for bit.
- **M25 — the sliver rule.** `Coupler(min_chunk_frac=f)` with f = 0.5. In `chunk_length`, after the nominal dt (the
  `dt_h_fn` rule and the adaptive cap), let r be the time to the next switch, or to t_end:
  - if r ≤ dt, the chunk is r;
  - if dt < r < (1 + f) dt, the chunk is quantize(r / 2);
  - otherwise dt.

  **The guarantee:** no chunk ending at a switch or at t_end is shorter than f × its nominal. The exceptions are a
  nominal limited by `dt_h_min` and the host quantum. The control follows the coupled schedule, as now. With f = None
  the schedule is bit-identical.
- **The binned hydrograph (an OUTCOME metric, replacing the per-chunk peak).**
  - **Bins:** the references' own frame grid, 0.015 d over 0–0.6 and 0.0075 d over 0.6–0.9.
  - **Represented:** each chunk's lane volume is apportioned to the bins by time overlap (uniform within the chunk).
  - **Resolved:** `overlandsum` per interval, exactly.
  - **Reported:** the peak binned rate and its bin, the largest binned excess of the feature over its control, and the
    0.01-d bins used in W4b-1f, for continuity.
  - The per-chunk peak becomes an INTERNAL quantity.
- **P's readings** (on the C3′ and D runs; no runs of its own):
  - (i) no pre-switch chunk is shorter than 0.5 × its nominal;
  - (ii) the rain-off chunk's spill rate is ≤ 1.5 × the mean spill rate of the three preceding storm chunks;
  - (iii) the base run (M24 + M25, L4) against W4b-1f's D L4 (M24 alone): Δarrest, Δcapture and Δspill, reported.

### 2.4 Stage K — the contact model (`--stage K`)

**K1 — depth-resolved, per-wall planar contacts** (tests H-lumping (i)–(iv) together; parameter-free).

*Columns and geometry.*
- Per segment, per side wall (−x, +x), per host layer below the top cell (layers 0–14; 15 per wall), there is one
  planar Richards column.
- Each column runs from the wall (w/2 = 0.125 m from the sump line's axis) to its own side's ring-cell centre (0.5 m,
  R_OUT).
- Grid: log-graded, N 96 (first cell 1.8 mm ≤ 2 mm); the loam's van Genuchten curve; no gravity term (each column is
  horizontal).
- The contact area of a column is t_k × L_seg. There is no bed contact (F9: both references' fills are full depth, and
  the represented bed is at the water table).

*Initial state.*
- Each column starts uniform at its far reading at t = 0. The far reading is its ring cell's pressure at the fill
  layer's elevation (M9, as now; one cell per wall instead of the ring's mean).

*Boundary conditions, per column, at every chunk start.*
- Far boundary: Dirichlet at that reading.
- Wall: p_k = the fill's hydrostatic pressure at the layer centre in the M9 datum. That is c_k − z_f with
  z_f = D − d, the fill's free-surface depth (below the bed this is c_k − D + d, so the saturated zone below the
  bed is a contact).
  - ("head", p_k) iff p_k ≥ h_ae,f (submerged or inside the fill's capillary fringe);
  - otherwise ("seepage", h_ae,f) (soil → fill only, `radial.py`'s rule).

*Bookkeeping.*
- E_seg = Σ over columns, booked as E_wet (the head columns) and E_dry (the seepage columns).
- **Placement:**
  - Under M23: each column's E goes into ITS layer of the kernel cell on its own side (the sump column's neighbour);
    nothing goes to the sealed sump column.
  - Under the current convention (K-alone attribution only): the layer's E (both walls' columns) is split equally over
    that layer's three kernel cells, the sump column included, as the lumped mapping spreads it now.
- **The interface loop** (`FEEDBACK_1D`) carries its far iterate per column.

*The solver.*
- All columns of a run are advanced as one batched system:
  - one Newton per step over a (columns × N) array with a vectorised tridiagonal solve;
  - a common adaptive step under `advance_to`'s controls (the step cap 1/64 of the chunk);
  - the seepage face's one-sidedness per column.
- Tests show it equals `RadialRichards(geometry="planar")` per column under a common fixed step sequence, to 1e-12
  relative.

**K0 — K1's construction checks (G-K0; K reads nothing if one fails).**
- (i) Zero head: |E| ≤ 1e-3 m³/d per segment over 60 chunks at V = 0, on the contour IC (flat water table) and on the
  pad's IC.
- (ii) Batched = per-column (the test above).
- (iii) Every column's ledger closes to its Newton tolerance (`ledger_closure` ≤ 1e-6).

**K-dev — C1's histories** (`W4b1f_C_C1r.json`: its frames, phases, meter W / U and rule, unchanged). The harness is
W4b-1f's (`contact_harness`, `FieldHost`) with only the contact model changed.
- **"K1 holds"** iff C1-on and C1-off both read "contact holds".
- **"vertical wetting under K1"** iff C1-off holds and C1-on does not. Then K2 is built and run on both; **"K2 holds"**
  iff both hold.
- **"no contact candidate"** otherwise. K1's phase errors are reported against the lumped baseline (F6), and no
  contact change enters C3′ or D.

**K2 — K1 plus a vertical source in the seepage columns** (only on "vertical wetting under K1"; M22's conservation
contract, W4b-1f §2.5).
- **The source.** S_k(t) [1/d] = the vertical flux convergence of the column's ring cell in layer k at the chunk start,
  (q_z,in − q_z,out) / t_k, both signs. It is applied uniformly over the column's cells, and only while the column's
  wall is a seepage face (above the fill's fringe, so the fill's own plume is not fed back).
- **Where it comes from.** In the harness: the resolved `velz` averaged over the ring cell's footprint. In coupled runs:
  the host's chunk-end velocities (the host prints velocities, as V2b's already do).
- **Its books.** It enters the column's residual as −dt S V, with a cumulative I_src in the column's ledger. It is an
  auxiliary forcing on the column's state only: never rain, never the network's, never moved into the host. The system's
  books see only E.

**K-hold — the held-out confirmation** (only for the candidate that holds on dev; none of these histories is used to
choose it).
- **H1 — C1-on2.** A new resolved contour run: rain 1.0 m/d × 0.3 d, then 0.6 d dry (C1-on's depth at twice its
  intensity). Dumps 0.0075 d storm, 0.015 d dry.
- **H2 — C1-off2.** A new resolved contour run: supply 0.25 m³/d × 0.6 d into the fill's top cells (EvapTrans, as
  C1-off), then 0.3 d rest (C1-off's volume at half its rate). Dumps 0.015 / 0.0075 d.
- **H3–H5 — the pad references' A2 phases.** amp864 storm; amp86.4 storm; amp86.4 recession. amp864's recession meter
  is not validated and is excluded.
  - The harness runs on the V2b represented configuration and the pad's resolved histories: the segment heads are the
    mean of the fill box rows in each segment (`chain`'s rows), V from the head above each segment's bed, and the far
    field from the represented-grid mean of the resolved cells.
- **The rule.** C1's rule on each run: the contour runs by C1's phase rule (filling / full / drain-down), the pad by A2's
  phases. Each run's meter is validated by A2's 5 % closure (G-K).
- **"confirmed"** iff H1 and H2 read "contact holds" and none of H3–H5 reads "contact fails". **"not confirmed"**
  otherwise; then no contact change enters C3′ or D.

### 2.5 The candidate set and C3′ (the contour box)

**The frozen set** (logged in §7 before C3′ runs):
- {M24, M25} always (P);
- **M23** iff A′ reads "footprint" or "both";
- **K1 or K2** iff K reads "confirmed".

**M23 — the footprint seal** (W4b-1f §2.5, made concrete).
- **The seal.** `HostConfig(seal_footprint=True)` writes FBx / FBy / FBz PFB fields with 1e-6 (the liner's proven
  multiplier) on every face of the sump column's cells below the top cell:
  - the x-faces to both neighbours;
  - the y-faces to the rows beyond the sump line (pad: 18 | 19);
  - the liner face.
  The faces between sealed cells stay 1, and the domain boundaries are no-flow already.
- **Placement.** The exchange goes to the kernel cells beside the sump column only (K1's rule, or the lumped mapping's
  layer weights renormalised over those cells).
- **Unchanged:** the control (the featureless host, footprint loam) and the network's V_max.
- **The build fixes** ParFlow's FBx / FBy face convention from its source and verifies it in the written PFBs (G-M23).

**C3′.**
- The represented contour twin is coupled at L1 / L2 / L4 with the frozen set, each with a fresh matched control.
- The resolved side is W4b-1f's archived pair (`C1_on`, `C3_res_base`), read only.
- **Readings:**
  - (i) the paired end reduction (storage P on both sides; `overlandsum` on both sides) within 10 % of the resolved one;
  - (ii) E vs W by phase under C1's rule;
  - (iii) E_x = P(rep) − P(res), against the strip;
  - (iv) the books (G-C) and the seal (G-M23).
- **Registered:** (i) holds at every level under M23; (ii) holds iff K was confirmed, otherwise "contact fails" as in
  W4b-1f.

### 2.6 Stage D — V2b with the frozen set

**The construction.** V2b (pad, loam) is built as in W4b-1d / 1f: the layers mapping, M9, the discrete profile,
`FEEDBACK_1D`, the sub-model step 1/64, R_out 0.5, the liner. It carries the frozen set at L1 / L2 / L4, each with a
fresh matched control.

**Attribution at L4** (each with a fresh control):
- **base** = {M24, M25};
- base + M23;
- base + K (only if K is in the set).

**Readings.**
- V2b's arrest against **T′** (the reading) and against [157, 167] (reported);
- the A1 table on the new runs, with the binned hydrograph;
- the books;
- the storm exchange against A2's metered 68.9 L gain;
- the spread against A1's budgets;
- P's readings (§2.3).

A miss is reported with its scope; no further ladder is generated.

## 3. Gates (correctness) and readings (physics)

Each gate is a stop on failure. The failure is diagnosed, and no physics is read on a failed gate.
- **G-T.** The `overlandsum` closure, per run and paired (§2.1).
- **G-A′.** The identity on the solver's meter, plus A2's storm meter (§2.2).
- **G-K0.** K1's construction checks (§2.4).
- **G-K.** Each held-out run's meter closes to 5 % of its phase's gross intake.
- **G-M23.** The sealed column's storage change over C3′ L1 and D L4 is ≤ 1e-3 × the same column's change in the
  control, and the FB fields are verified in the written PFBs.
- **G-C.** C3′'s books: host resid / rain ≤ 1e-3, and the network closure ≤ 1e-8 m³ (W4b-1f's bounds, unchanged).
- **G-D.** D's books and the controls' schedule identity.

A reading within 5 % of its threshold is reported "marginal" beside its call; it is not a separate outcome.

## 4. What is built (TDD; tests first; mock tests without ParFlow)

1. **`parflow/cases/w4b1g.py`.** T, A′, the K harness drivers (dev, held-out, the pad harness), C3′, D, and the
   evaluator → `~/parflow-runs/w4b1g/W4b1g_gates.json`. It reuses `w4b1f_loam`'s meters, harness and readings.
2. **M23.**
   - `HostConfig(seal_footprint=)` with `fbx_field` / `fby_field` / `fbz_field`, and `build_host_run`'s FBx / FBy
     keys;
   - the Coupler's placement over the kernel cells excluding the sealed column.
3. **M25.** `Coupler(min_chunk_frac=)`.
4. **K1.**
   - `network/pids_network/exchange/planar_stack.py` (the batched columns: state / restore, ledgers, I_wall / I_far,
     seepage one-sidedness);
   - `Coupler(contact="lumped"|"K1"|"K2")`, with "lumped" the default and bit-identical.
5. **K2.** Only on "vertical wetting under K1": the per-column source and the host's per-layer vertical convergence
   reader.
6. **The binned hydrograph.**
7. **Tests `network/tests/test_w4b1g.py`:**
   - (i) the `overlandsum` meter on synthetic files: the lanes sum to the total, the closure, the interval interpolation;
   - (ii) M23's FB fields (values on the right faces; off = no field written, bit-identical decks);
   - (iii) M25: the schedule property on a mock clock; off = bit-identical; the control follows the schedule;
   - (iv) K1 against an analytic steady planar flux between two heads (the Kirchhoff conductance); batched =
     per-column `RadialRichards(planar)`; zero flux in hydrostatic equilibrium on flat and sloping (M9) hosts; the
     seepage face's one-sidedness; the ledger;
   - (v) `Coupler(contact="K1")` on a mock host: the network's exchange equals the host's placed source; "lumped" =
     bit-identical; the interface loop's far iterate per column;
   - (vi) the binned apportioning is exact on a synthetic schedule;
   - (vii) the readings' rules on synthetic values;
   - K2's tests only when it is built.
8. **The existing suites stay as last recorded:** network 205 passed + 3 skipped + 2 xfailed; cases 207.

## 5. Order, cost, stop rules

**Order.**
1. T → A′ (archives).
2. The builds with tests (M23, M25, K1, the binned hydrograph).
3. K0 → K-dev → (K2 if triggered).
4. H1 / H2 (resolved), then K-hold.
5. The frozen set logged in §7 → C3′ → D.
6. Evaluate, record, §12 row, commit, stop for review.

**Declared run matrix.**

| stage | runs | awake cost |
|---|---|---|
| T, A′ | analysis | none |
| K0 / K-dev | harness on archived histories (2 runs; K2: + 2) | ≤ 0.3 h |
| K-hold | 2 resolved contour runs + 5 harness runs | ≤ 0.3 h |
| C3′ | 3 coupled + 3 controls (contour) | ≤ 1.5 h |
| D | 3 coupled + 3 controls, plus ≤ 3 attribution pairs at L4 | ≤ 5 h |

**Ceiling.** 8 h of awake compute (`caffeinate -s -i`; perf_counter). On reaching it the package stops and reports what
it has. If K1's per-chunk cost would put D over the ceiling, the attribution runs are dropped first, in reverse order,
and logged in §7 before D runs.

**Stop rules (correctness only):**
- a failed gate stops its stage until diagnosed;
- a run directory is never overwritten (`_fresh_dir`);
- an archive or gates JSON once cited is immutable;
- a construction failure is fixed and re-registered in §7 before the affected reading is evaluated;
- a target miss is a finding, not re-run without a registered change.

## 6. Out of scope, stated

- V2 (clay), V3, V4 / V8, W5 and the sparse closure.
- Re-tuning any parameter: n_f, R_out, h_ae,f, N, the far-cell choice, f.
- Editing plan §5's banked target. The record proposes it; Arik decides.
- M20, or any same-chunk handoff.
- A contact candidate other than K1 / K2. K's failure is reported, not iterated within this package.
- A native-solver tolerance campaign.

## 7. Deviations (logged as they happen, before the affected reading is evaluated)

**Deviation 1 (2026-10-03, after T and A′ ran as registered, before the fallback's build or run): G-T failed; its
diagnosis; the fallback's construction.**
- **What T found** (`~/parflow-runs/w4b1g/W4b1g_T.json`).
  - The `overlandsum` closes per run: c = −0.487 / −1.119 / +3.498 L of the 4,320 L rain (amp864 / amp86.4 / base),
    i.e. 1.1e-4 / 2.6e-4 / 8.1e-4, each inside 1e-3.
  - The paired residual |c(amp864) − c(base)| = 3.99 L > 1.25 L, so **G-T fails and T reads "meter not validated"**, as
    registered.
  - No outflow is booked off the edge row (0.0000 L).
  - The values are reported, not read: the `overlandsum` gap-lane arrest is 146.578 L (Manning 159.405 L); the band rule
    would give [140.2, 153.0] L.
- **A′ ran as registered and passes G-A′**: P 143.273 L vs the `overlandsum` all-lanes reduction 139.287 L, +2.86 %
  against 5 %. A′ reads "both", so M23 is triggered (`W4b1g_A1p.json`).
  - That 2.86 % is G-T's paired residual itself: P − M = c(base) − c(amp864) = 3.99 L.
  - A′'s registered prediction (within 0.5 %) is not held.
- **The diagnosis** (the closure's time history; `scratchpad/t_diag.py` run on the same files).
  - The base run's residual forms in the first 0.15 d: −1.47 L at 0.075 d, +3.44 L at 0.15 d, with the largest
    per-interval steps −2.25 L (0–0.015 d) and +1.70 L (0.075–0.09 d). From 0.15 d to 0.9 d it is flat within ±0.05 L.
  - The restart between the storm and recession runs is exact (max |Δp| = 0, ΔS = 0).
  - amp864's residual stays within ±0.5 L throughout.
  - The miss is therefore the base reference's own mass balance (its storage against its fluxes) while its surface
    first saturates and ponds. It is not the meter, and not the restart. Any meter checked against that storage
    inherits it.
- **The registered fallback runs as written**, with these construction details fixed now:
  - **The knob.** `PF_FRAME_MULT=k` in `feature_trench_tiltedv.py` multiplies the frames per phase (40 + 40 → 400 + 400:
    dumps 0.0015 / 0.00075 d), tagged `_fm<k>`. The default 1 leaves every existing tag and deck unchanged.
  - **What else it changes.** The deck sets `TimeStep.MaxStep` = the dump and `TimeStep.InitialStep` = the dump /
    `PF_SUBSTEPS` (20, as the reference set ran: InitialStep 0.00075 = 0.015 / 20). The densified rerun is therefore
    also time-refined, by up to 10×: a more resolved realization of the same reference, not the archived run with more
    output. Its arrest is compared with the archived one (both meters) and reported as the reference's time-step
    sensitivity.
  - **Where it runs.** The three runs go into the fresh directory `~/parflow-runs/w4b1g/T_dense/` (the deck's
    `runs/` + `summaries/` under it), with the reference set's environment recovered from each tag
    (`run_reference_set.env_from_tag`) plus `PF_FRAME_MULT=10`.
  - **What it reads.** The dense runs' `overlandsum` lanes and the Manning reconstruction on their dense frames, each with
    T's closure and G-T's bounds.
  - **What T′ becomes.** If G-T passes on the dense runs, T′ is the dense `overlandsum` value under the band rule. If it
    fails, T reads "no storage-validated target" (§2.1) and D is read against [157, 167] only.

**Deviation 2 (2026-10-03, at K1's build, before K0, K-dev or any C3′ / D run): K1's construction details and K0 (i)
on the pad.** Fixed by building and testing, not by reading any K result.
- **T's fallback has read.** `W4b1g_Tdense.json`: the 10× runs close to 4.5e-4 / 2.4e-4 / 2.4e-4 of the rain, and the
  paired residual is 0.92 L ≤ 1.25 L, so **G-T PASSES and T reads "target re-derived"**.
  - arrest_ref′ = 148.961 L; Manning on the same dense frames gives 148.169 L.
  - **T′ = [142.8, 155.1] L.** The registered T prediction [145, 155] holds.
  - The archived runs read 146.578 L (`overlandsum`) and 159.405 L (Manning).
  - Each rerun took 70–74 s.
- **K0 (i) on the pad.** The pad's IC is a terrain-parallel water table under TFG, which is not still (W4b-1f §2.3;
  W4b-1c E5). At V = 0, K1's columns read the ring 2.5 cm wetter at the fill's elevation and flow toward the fill: the
  IC's own drive, not a contact defect.
  - K0 (i) on the pad is therefore taken on the pad geometry flattened (sx = sy = 0, no pad strips), with a still
    hydrostatic field at the water-table depth 0.65 m: W4b-1b's E1 construction.
  - The pad-IC value is reported, not gated.
- **The contour's bed offset (a fact, not a change).**
  - D_eff = 0.6225 m was set from the true plane, while the represented sump column (the pit) sits 2.5 mm above it. The
    represented bed is therefore 2.5 mm above the water table.
  - The lumped contact is closed at V = 0. K1's below-bed columns see the offset as a 2.5 mm head: a slow loss of
    ≤ 4.4e-4 m³/d per segment, decaying (test `test_k1_zero_head_on_the_contour_ic`).
  - It passes K0 (i)'s registered 1e-3, is reported with K's readings, and is not corrected.
- **The batched solver.**
  - `PlanarStack` reproduces `RadialRichards(geometry="planar")` column by column: bit-equal on head walls; 7.8e-16
    relative on a seepage face, from scalar vs array evaluation of the same expressions. The registered 1e-12 holds.
  - The Newton evaluates only the columns still iterating; the soil functions are evaluated once per call with
    `vg.py`'s own expressions.
  - Cost: 0.56 s per 5-min chunk on the contour's 300 columns.
- **K1's availability correction.** A flagged segment is re-advanced alone with every column under a FLUX wall:
  - the head columns carry the accepted net less the seepage part, in proportion to their proposal;
  - the seepage columns carry their own proposal;
  - so the booked E equals what the network gave, to round-off (test).
- **The pad harness (H3–H5).**
  - The segment's V is n_f w L × clip(d, 0, D), with d the resolved fill head's height above the water table under the
    same rows: the box's top surface per row − 0.65 m, which is frame-independent. The rows are `chain`'s segment rows.
  - The far field is the represented-grid mean of the resolved cells (48 → 12 columns nest), as in C1.
  - W and U per phase are A2's archived values (`W4b1f_A.json`).
- **The lumped baseline.** K-dev first reruns the lumped harness on C1's histories; it must reproduce
  `W4b1f_C_C1r.json`'s phase integrals to round-off, or the harness has changed and K reads nothing.

**Deviation 3 (2026-10-03, after K0 and K-dev read as registered, before K2 is run): K2's construction details.**
- **K0 and K-dev.** `W4b1g_K0.json`, `W4b1g_Kdev.json`.
  - **G-K0 PASSES:**
    - zero head 2.71e-4 m³/d on the contour (the 2.5 mm bed offset) and 0 on the flattened pad; the pad IC reads
      2.00e-3 (reported);
    - batched = per column to 7.0e-15;
    - ledgers ≤ 1.4e-11.
  - **The lumped harness reproduces `W4b1f_C_C1r.json` exactly** (difference 0.0 on both runs).
  - **K1 on C1-off: "contact holds".** Filling +65.332 vs W +75.065 L; drain-down +42.166 vs +39.143 L. The lumped model
    gave +100.009 / +71.406.
  - **K1 on C1-on: "contact fails".** Filling +27.127 vs −10.052 L; full +13.046 vs −1.959; drain-down +0.383 vs +0.291.
    K1's dry faces pass 0.0 in the storm.
  - **K-dev reads "vertical wetting under K1"**, so K2 is built as registered (§2.4). K1's prediction (C1-off holds,
    C1-on partial or fails) is held.
- **K2's details, fixed at its build** (tests `test_k2_*`, `test_vertical_convergence_and_the_resolved_mapping`):
  - **The convergence field.**
    - A cell's vertical flux convergence is (velz[k] − velz[k+1]) / t_k [1/d], with ParFlow's velz plane k the cell's
      bottom face, + up.
    - A column's source is the mean of its side's ring cells in its own layer index (no elevation interpolation: a rate,
      not a pressure).
    - It applies only to the seepage-face columns (zero on head columns), both signs, evaluated when the contacts are
      formed (the chunk start; the interface loop's iterates read the restored host's).
  - **In the harness.** The resolved velz is mapped to the represented grid per layer (the mean over each represented
    cell's footprint). A frame with all-zero velocities (ParFlow's initial frame) takes the next frame's field (W4b-1f §7
    deviation 1's rule).
  - **In coupled runs.** The host's last chunk-end velocities (`ParFlowHost.vconv`, 0 at the IC, carried through
    `snapshot` / `restore`).
  - **K2's availability correction** keeps each column's source.
  - **With a zero field K2 is K1, bit for bit** (test).

**Deviation 4 (2026-10-03, after K2-dev read as registered, before any C3′ or D run): K's reading and the frozen
set.**
- **K2-dev** (`W4b1g_K2dev.json`).
  - **C1-on: "contact fails".** Filling +17.243 vs W −10.052 L; full +0.223 vs −1.959; drain-down +0.383 vs +0.291.
  - **C1-off: "contact holds".** Filling +64.763 vs +75.065 L; drain-down +42.026 vs +39.143 L.
  - **K therefore reads "no contact candidate"**, and K2's registered prediction (holds on both) is not held.
  - **K-hold is not run**: registered only for a candidate that holds on dev. H1 / H2 were not run.
- **The storm's filling phase, by part** (reported, not read).

  | | the wet part (submerged) | the dry part (above the fill level) |
  |---|---|---|
  | metered | +15.67 L | −25.72 L |
  | K1 | +27.13 L | 0.0 L |
  | K2 | +20.76 L | −3.52 L |

  - K2's source opens the dry faces, but they take in 3.5 L where the resolved wall gains 25.7 L.
  - The meter's wet / dry split is by the frame's fill head; K's is by head vs seepage columns (the fringe included).
  - The contrast is of size, not of definition.
- **The frozen set: {M24, M25, M23}, the contact lumped (the registered W4b construction).**
  - P is always in: M24 and M25.
  - M23, because A′ read "both".
  - No contact candidate.
  - `w4b1g.FROZEN = dict(M23=True, contact="lumped")`.
- **D's matrix** (`w4b1g.d_runs()`): the full set at L1 / L2 / L4, plus the base {M24, M25} at L4. "M23 alone" at L4 is
  the full set at L4.
- **C3′:** the contour twin with the same set at L1 / L2 / L4.
- **The runs** go in parallel lanes (3 C3′ + 4 D processes on the Mac's 10 cores) under `caffeinate -s -i`.

## 8. Post-landing review note (2026-10-04)

**Source.** The Codex review `validation/sanity/W4b-1g_critical_review__2026-10-04.md` (untracked), integrated in the
record's §11.

**Nothing registered changed:**
- no gate, reading, prediction or target;
- no cited archive.

**Corrected here:** deviation 4's sentence "the contrast is of size, not of definition" is wrong.
- The meter's −25.72 L "dry part" includes −20.82 L in the top layer, which K does not model.
- On K's layers and K's fringe split the matched resolved value is −7.09 L.
- Below the top cell the resolved filling flux is a +10.76 L loss, the same sign as K1 and K2.
- K's registered reading ("no contact candidate") and K1's and K2's C1-rule failures stand.
