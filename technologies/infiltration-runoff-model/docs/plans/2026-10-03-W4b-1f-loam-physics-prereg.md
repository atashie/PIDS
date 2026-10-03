# W4b-1f — the loam physics package (pre-registration, 2026-10-03)

**Status.** Registered before any build or run; nothing in §4 is built. **Authority.** Arik's decision of 2026-10-02
(plan §12: stop descending, one physics registration for the loam sign, then V4 / V8 and the sparse closure / W5), and
the pathway of the Codex review of W4b-1e stage A (`validation/sanity/W4b-1e_stage_A_critical_review__2026-10-03.md`
§5, integrated in `e6fab78`). **Scope.** One package, four stages: A (archives only), B (mock host, no ParFlow), C (a
clean matched resolved / represented pair on ParFlow), D (one confirmation on the loam rung V2b). **Ceiling.** 8 h of
awake compute for B–D together (§5); A is analysis. Units: volumes in L (1 L = 1e-3 m³) unless marked.

The package answers three questions about the loam pad, in this order:
- Is the represented model's miss on V2b numerical or physical?
- If physical, is it in the wall contact, in the host's treatment of the feature's own footprint, or in the
  capture / capacity law?
- Does one justified change, frozen before D, move V2b?

It does not promise to fix every known defect (the review's "bounded" — a declared run matrix, a ceiling and
conditional follow-ups).

## 0. Why this package, and the facts read at registration

V2b (the B′ loam pad, outlet-blocked trench) fails its registered target. The end arrest at L4 is **205.218 L**
against the band **[157, 167] L** (plan §5; `w4b_ladder.REF`), 38.2 L above it (W4b-1d record).

W4b-1b / 1c attributed the miss to the storm wall exchange's sign:
- the represented fill loses **65.239 / 78.383 / 86.756 L** to the soil at L1 / L2 / L4;
- "the resolved fill GAINS 0.042 from the loam" (W4b-1b record :108, :119-121);
- the attributed cause was the radial sub-model's missing rain-fed vertical input (W4b-1c record :347-352).

**That gain was never metered.** It is S_drain − arrest ≈ 0.21 − 0.16 m³ (B′ record :22-26, :85-86): a paired
storage difference, not a wall flux. The deck saved only one velocity plane. The raw `velx` / `vely` / `velz` /
`press` / `satur` frames of the three loam pad references survive outside the repo: 82 frames each, in
`~/parflow-runs/trench_v1/runs/loam_{feat_w0.3_sb3,feat_w0.3_sb3_ks86.4,base}_pad_ps0.1_sd0.6_g48x24x16`
(counted at registration; not read).

Facts read at registration (each from a named archive; the A driver re-reads them):

| # | fact | value | source |
|---|---|---|---|
| F1 | represented paired runoff reduction, end (0.9 d), gap lane = V2b's arrest | 204.869 / 205.306 / 205.218 L | `~/parflow-runs/w4b1d/W4b1d_V2b.json` `dQ_gap_m3` |
| F1 | the same, all lanes | 196.618 / 196.676 / 196.382 L | `dQ_all_m3` |
| F1 | all lanes at 0.2 d; gap lane at rain-off | 218.74 / 212.83 / 209.51 L; 222.39 / 218.96 / 216.36 L | `lane_all` / `lane_gap` of `V2b_<lv>` and `V2b_<lv>_ctl` |
| F1 | peak per-chunk runoff rate, coupled vs its control (all lanes) | 8.764 / 7.754 / 9.599 vs 7.200 m³/d | the same lanes |
| F1 | host storage, control − coupled, whole run | 0.626 / 0.639 / 0.660 L | ledgers (`dS`, `dS_host`) |
| F2 | storm partition: captured / returned / net wall exchange | 1015.148 / 1220.939 / 1373.118; 740.422 / 933.475 / 1077.126; 65.239 / 78.383 / 86.756 L | `~/parflow-runs/w4b1e/W4b1e_partition.json` |
| F3 | the represented exchange is a FILLING-phase loss: segment 9 at L4, fill head − far ψ | −0.014 / +0.206 / +0.001 / +0.002 m at 0.050 / 0.100 / 0.200 / 0.600 d; wet fraction 1 from 0.2 d; positive in 914 of 937 storm chunks | `w4b1d/V2b_L4/coupled.npz` `seg_head`, `seg_psi_far`, `seg_wet_frac`, `seg_wet` |
| F3 | the dry contact never opens | `seg_dry` = 0 on every segment and chunk | the same |
| F3 | the radial sub-model has no gravity and no source term | `gravity_sign` default 0, never set; residual (θ − θn)V − dt(Q[:-1] − Q[1:]) | `exchange/radial.py:97-99, :113`; `coupler.py:253, :257` |
| F4 | the resolved references | gap: 3.0289 / 3.0299 / 3.1883 m³ (amp864 / amp86.4 / base) → arrest 159.4 / 158.4 L; edge: 3.4165 / 3.4183 / 3.5707 m³ → 154.2 / 152.4 L; S_drain 0.2098 / 0.2101 m³; t_fill 0.135 d | `validation/sanity/reference_series/bp0_loam_*.npz` |
| F5 | the footprint convention | plan §3.4: in dense mode "the sump column IS the channel footprint". The V2b host keeps loam in the sump column under an FBz liner (`parflow_host.py:272-280`), while the network's V_max (0.210 m³) stores the drainable water of the same volume. The resolved model has gravel there. | plan, code |
| F6 | costs | resolved pad run 25–70 s; V2b coupled 76 / 119 / 198 s awake (317 / 519 / 900 s with the iterate archive); controls 26 / 59 / 101 s | native timing; `W4b1d_V2b.json`; W4b-1e record §1 |
| F7 | the capacity cap | `cap = ((V_max − V[k]) / dt + q_out_seg) / (n · area)` from the post-solve volume and the external-outlet rate at the end-of-chunk head; the rim `d_s_full` = 0 once the cap binds | `coupler.py:503-507`; `w4b_ladder.py:845` |
| F8 | per-chunk host fields retained | `V2b_L4`: 3,184 `press` PFBs; `V2b_L4_ctl`: 1,996 | counted at registration |

F5's arithmetic (an estimate, not a measurement, made from the loam's van Genuchten curve and the references'
hydrostatic IC):
- the loam strip under the represented sump line (0.25 m × ≈ 4.2 m × 0.65 m above the water table) fills from
  θ(ψ_init) toward θ_s;
- the mean deficit is ≈ 0.08 (0.083 at ψ = −0.3 m, 0.151 at −0.65 m), so ≈ 0.05 m³;
- that is the size of the excess of the represented all-lanes reduction over the resolved one at L4: 196.4 −
  154.2 = 42.2 L.

The meters differ: the represented lanes come from the host's lane series and the resolved edge from a Manning
reconstruction on the last row (A1 states both).

## 1. Hypotheses and the registered prediction

- **H-contact (W4b-1b / 1c).** The represented wall loses water where the resolved wall gains from the loam, for
  want of the near-wall soil's vertical (rain-fed) wetting. The dry contact never opens.
- **H-footprint (new).** In dense mode the represented host stores the feature's own volume twice. The host's
  loam in the sump column fills (here from the network's wall exchange; under the liner it gets no rain) as the
  control's loam does, and on top of that the network stores V_max. The resolved model has gravel there, so its
  arrest is S_fill minus the loam strip's storage. The represented arrest exceeds the resolved one by that strip's
  storage, and the represented wall loss is a symptom: the network wets loam that occupies its own footprint.
- **H-capture.** The capture / capacity law's chunk dependence (F7: the cap ignores the vacancy the axial transfer
  creates during the next chunk; the rim drops to 0 once the cap binds) sets the internal partition (F2). It cannot
  explain V2b's miss: the end arrest is chunk-converged to 0.44 L (F1). It does matter for mid-storm reduction
  (209.5–218.7 L at 0.2 d), for the hydrograph peak (F1) and for any throughput claim.

**Registered prediction.**
- **Stage A reads "footprint":** H-footprint supported by A3's rule.
- **The resolved storm wall flux is not a gain of ≈ 42 L:** the metered net storm wall flux (A2) lies between a
  15 L gain and any loss, i.e. W_storm ≤ 15 L soil→fill.
- **B:** the existing law fails the throughflow limit KL-c at every interval. Its cap is built from the post-solve
  volume alone, so a full intake segment alternates between no room and one chunk's axial outflow of room, and the
  late-time capture rate stays well below Q_a rather than converging. M24 passes KL-a–c.
- C and D are conditional (§2.3, §2.4); their predictions are stated there.

## 2. Construction

### 2.1 Stage A — the decision table and the two premises (archives only; `parflow/cases/w4b1f_loam.py --stage A`)

**A1 — the decision table.** One table, by phase (storm to 0.6 + 1e-9 d; recession) and at the horizons 0.1 / 0.2 /
0.3 / 0.6 / 0.9 d. Each quantity is labelled OUTCOME or INTERNAL. Represented: W4b-1d `V2b_L1 / L2 / L4` with their
`_ctl` (the coupled archives equal W4b-1e's A0 bit for bit, A0-a). Resolved: the three `bp0_loam_*` reference
series.

- **Outcome quantities.**
  - The paired runoff reduction (control − feature, cumulative) on the gap lane (V2b's arrest) and on all lanes
    (the resolved edge).
  - The runoff hydrograph: the peak per-chunk rate and its time, and the largest per-chunk excess of the feature
    run over its control (positive = the feature raises the instantaneous runoff).
  - The paired host / soil storage change, the feature storage, and the pond.
- **Internal quantities.** Capture, spill, return, pending; the gross positive and gross negative wall exchange
  and the net, by phase and by segment; the fill head − far ψ (all segments; the mid segment printed); the dry
  contact.

For each quantity the table reports:
- **the numerical spread:** max − min over L1 / L2 / L4, the communication-interval uncertainty;
- **the physical discrepancy:** represented L4 − resolved amp864, where a resolved counterpart exists;
- **the BUDGET it must meet to carry a claim, fixed now from the claims, not from the spreads:**
  - V2b's arrest: one quarter of the band's half-width, 1.25 L;
  - W5's partition: 0.5 pp; W5's network delivery: 2.5 %;
  - any quantity read for sign only: the spread must not straddle 0;
- **"adequate" / "not adequate"** against that budget.

A1 keeps construction / solver uncertainty (the spread, the books' residuals) separate from discrepancy against a
physical reference. It writes no pass threshold for C or D.

**A2 — the resolved wall meter** (tests H-contact's premise). On the amp864 run (and amp86.4 as its sensitivity), the
fill box is the vessel meter's box: rows 0–20, columns 22–25, all layers (`feature_analysis.py:265-274`).
- **The flux through every boundary face of the box.** From `velx` / `vely` / `velz` × face area (DY·DZ, DX·DZ,
  DX·DY on the terrain-following grid), split into:
  - the side walls (x-faces 21|22 and 25|26);
  - the end wall (y-face 20|21, the CQ face);
  - the bottom (the domain base, no-flow; checked to be 0);
  - the top (the surface intake).
- **The wall flux W.** The sides and the end, per layer, signed + = fill → soil. It is split wet / dry by the fill
  head at each frame: a layer is wet where its centre lies below the frame's fill head (the mean of z + ψ over the
  saturated fill cells; dry where no fill cell is saturated).
- **Time integration.** Trapezoid over the 82 frames (0.015 d storm, 0.0075 d recession).
- **Validation (the meter's closure).** Per phase:
  |ΔS_fill − ∫(top − W − bottom)| ≤ 5 % of the phase's gross intake ∫|top|.
  - ΔS_fill = Σ (satur × porosity × cell volume) over the box, plus the specific-storage term.
  - A phase that misses this is "meter not validated" and A2 reads nothing for it. The frames are snapshots, so
    the residual includes the trapezoid error; that is what the 5 % allows.
- **Readings.**
  - W_storm and W_recession, net and gross, wet / dry, by layer band (above / below the initial water table);
  - their sign;
  - the meter uncertainty U = the closure residual of the phase.

**A3 — the footprint decomposition** (tests H-footprint).
- **Zones** — represented: the sump column (column 6, the sump rows), the kernel neighbours (5, 7), the ring (4, 8),
  the rest. Resolved: the fill box, the soil within 0.25 m of it, the soil within 0.25–0.75 m, the rest.
- **Storage** = Σ satur × porosity × cell volume + specific storage × press × satur-weighted volume, per zone. It is
  read from the retained per-chunk `press` / `satur` PFBs (F8) at t = 0, rain-off (the first chunk end ≥ 0.6 d)
  and the end, for each feature run and its control. The resolved side reads the same frames.
- **The paired identity checked first.** The storage-based paired difference is
  P = [ΔS_host + ΔV_network or ΔS_fill + pending + Δpond](feature) − [ΔS_host + Δpond](control), from the fields.
  It must equal the metered all-lanes reduction (the edge, resolved) to ≤ 5 % on each side, or A3 reports the
  meter disagreement beside its readings, which use P. The runoff meters are reconstructions, so the readings rest
  on storage.
- **Readings.**
  - **(a)** The represented sump column's paired storage difference |ΔS_col(cpl − ctl)| at the end, against its
    control's own change ΔS_col(ctl).
  - **(b)** The excess E_x = P(represented, L4) − P(resolved, amp864), against the resolved base's loam storage
    change over the fill box's footprint, ΔS_strip(base).
  - **(c)** The represented and the resolved paired soil storage outside the footprint (kernel / ring /
    neighbours).

**A's reading (registered with precedence):**
- **"footprint"** iff A3(a) |ΔS_col(cpl − ctl)| ≤ 0.25 × ΔS_col(ctl) at L1, L2 and L4, AND A3(b)
  |E_x − ΔS_strip(base)| ≤ 0.25 × ΔS_strip(base).
- **"contact"** iff A2's validated W_storm is a gain (soil → fill) of at least 21 L (half the inferred 42 L) and
  "footprint" fails.
- **"both"** iff "footprint" holds and W_storm is such a gain.
- **"neither"** otherwise.
- **"not readable"** if A2's storm meter is not validated or A3's identity does not close.

The registered prediction is "footprint" with W_storm ≤ 15 L soil → fill.

**What follows.**
- On "footprint" or "both", M23 (§2.5) is built and carried into C3 and D, beside the current convention.
- On "contact", "both" or "neither", C1 / C2 run as written; M22 stays conditional on C1.
- On "not readable", C runs without A's steer and the record says so.

A also re-reads one premise of the W4b-1c record. If W_storm is a loss or below 21 L soil → fill, the "loam
sign" attribution is withdrawn as unmetered, and the 38 L miss is read through A3.

### 2.2 Stage B — capture / capacity as an interacting subsystem (mock host; `--stage B`; no ParFlow)

**The subsystem.** The registered Coupler path (lag handoff, `_host_step`'s drain / cap / rim / spill / return, the
NetworkSolver at 20 substeps) on a deterministic mock host.

**SupplyHost** (new, test / driver side):
- a sump cell of area 1.0 m² with a pond and a rim d_s = 0.05 m. Its rim volume of 50 L exceeds one coarse chunk's
  supply at every q_s below, so within-chunk overtopping, which the registered adaptive chunk rule prevents on the
  pad, is not what B measures;
- an exit cell that receives spill and return and keeps them (a meter);
- no soil and no rain on the sump;
- a prescribed external supply q_s(t) [m³/d] enters the sump pond as run-on within the chunk, integrated exactly;
- the drain removes min(request × dt, pond) at the chunk's end, as `PondingHost` does.

**The chain.** Two channel segments (L 1.0 m, w 0.25, D 0.65, n_f 0.308, K_f 864 m/d; the V2b fill), segment 0 under
the sump, connected 0 → 1. No wall exchange (submodel None: B isolates capture and capacity).

**The cases (each with its balance written now).**
- **KL-a (blocked storage, below capacity).**
  - Flat beds, Blocked outlet on segment 1.
  - q_s = 1.0 m³/d for 0.06 d (60 L < ΣV_max = 100.1 L), run to 0.1 d.
  - Exact: captured = supplied = 60 L, spill 0, return 0, V_0 + V_1 = 60 L.
  - The supply rate is below the axial capacity of the half-full chain (checked on the reference).
- **KL-b (blocked storage, over capacity).**
  - As KL-a with q_s = 1.0 m³/d for 0.2 d (200 L), run to 0.25 d.
  - Exact: supplied = captured + spill + pond at the end (the books); captured within 1 % of ΣV_max = 100.1 L
    (both full, equal beds, no axial gradient); return 0.
- **KL-c (sustained throughflow).**
  - Segment 0's bed Δz = 0.02 m above segment 1's; segment 1's overflow returned to the exit cell.
  - Steady state with both full: captured rate = Q_a = K_f · w · D · Δz / L_link = 864 × 0.25 × 0.65 × 0.02 / 1.0 =
    2.808 m³/d. If q_s < Q_a the steady state is "everything captured, everything returned", so q_s is set ABOVE
    Q_a: q_s = 4.0 m³/d for 0.4 d (13.9 L per coarse chunk, under the 50 L rim).
  - Exact: steady capture rate = Q_a, steady return rate = Q_a, steady spill rate = q_s − Q_a = 1.192 m³/d.
- **KL-d (pulse crossing filling and rain-off).** KL-c's chain, q_s = 4.0 m³/d for 0.05 d (200 L, twice ΣV_max) then 0
  to 0.2 d. No analytical answer; the reference only.

**The reference (independent of the coupler's handoff and cap).** A monolithic fine-step integrator:
- at each step δ the sump's intake into segment 0 is min(q_s + P / δ, room_δ),
  with room_δ = (V_max,0 − V_0) / δ + the segment's net outflow at the step's start head (axial + outlet);
- the pond P is advanced with the rim law (rim d_s; 0 once segment 0 is full);
- the network is advanced over δ with that intake, one substep, by the NetworkSolver (validated separately, V1a–c).
It is the same physical law in its time-continuous limit, solved without a chunk.
- δ = 1e-5 d and 5e-6 d. The reference is "resolved" iff every reported total changes by ≤ 1e-4 relative between
  them.
- It must reproduce KL-a and KL-b exactly, to 1e-9 m³, and KL-c's steady rates to 0.1 %.

**The communication intervals.** Fixed chunks 1/288, 1/576, 1/1152 d (the loam storm rule's 5 / 2.5 / 1.25 min at
L1 / L2 / L4). Recorded per chunk and per segment: requested vs actual capture, cap binding, the integrated axial
transfer, overflow, spill, pending, the books.

**Readings (fixed now).**
- **KL-a passes** iff spill ≤ 1e-6 m³ at every interval.
- **KL-b passes** iff captured is within 1 % of ΣV_max at every interval and its books close.
- **KL-c passes** iff the late-time capture rate (mean over 0.3–0.4 d) is within 2 % of Q_a at 1/1152 d, and its
  error falls monotonically with the interval.
- **KL-d converges** iff captured, spill and return at 1/1152 d are each within 2 % of the reference's, and each
  error falls by ≥ 1.5× per halving.
- **The books.** |resid| ≤ 1e-6 × the case's throughput, on every run.

**The existing law runs first. If it fails any KL case, ONE named correction is tested: M24 (§2.5), a
capacity-law change under the unchanged lag handoff,** so that a timing change and a capacity change stay distinct.
M20 (the same-chunk handoff) is NOT revived here. A same-chunk implementation would have to meet W4b-1e §8-2's
two-sided conservation contract first, and it stays out of scope.

**B's reading.**
- "existing law adequate" iff every KL case passes;
- "M24 justified" iff the existing law fails a case and M24 passes every case and the books;
- "unresolved" otherwise (reported; nothing carried to D).

### 2.3 Stage C — the loam contact under matched physical conditions (ParFlow; `--stage C`)

**The contour box: one new matched pair, built from one elevation function** (the old pad and its references are
kept as diagnostic evidence, unchanged).

- **Geometry.**
  - Domain 3.0 × 2.0 × 1.0 m (x across a straight trench, y along it).
  - Surface z_s(x) = 1.0 − 0.02 x, a plane sloping toward x = 3. The trench lies along y at x 1.25–1.50, so it
    intercepts the sheet flow.
  - Lateral faces and the base are no-flow. The top is OverlandFlow, with outflow at the x = 3 edge.
  - The slopes are the differences of z_s on each grid: S_x = −0.02 on every cell, S_y = 0. On the represented
    twin the sump column's S_x is zeroed (a pit). With S_y ≡ 0 every elementary loop sums to 0 on both twins, pit
    included, so the field is integrable by construction and C0 checks it.
- **Grids.**
  - Resolved: DX 0.0625, DY 0.2, DZ 0.0625: 48 × 10 × 16; the trench is columns 20–23.
  - Represented: DX 0.25, the same DY and DZ: 12 × 10 × 16; the sump column is 5, the kernel 4–6, the ring 3 and 7.
  - The terrain-following grid on both.
- **Materials (the B′ set).**
  - Loam: θr .078, θs .43, α 3.6, n 1.56, Ks .25.
  - The fill: θs .43, θr .045, α 14.5, n 2.68, Ks 864. It is full depth on the resolved twin.
  - Manning 0.05 (/86400); the represented sump cells at the registered sump Manning.
  - Specific storage 1e-6.
- **Initial condition.** Hydrostatic on a FLAT water table at true elevation 0.35 m (datum: the base at x = 0; the base
  and the surface both follow the terrain), so the water table is 0.65 − 0.02 x below the surface. ψ = 0.35 −
  z_true, an IC PFB identical on both twins and their controls. The B′ references used a terrain-parallel water
  table, which is not still on a sloped plane.
- **Represented twin.**
  - The V2b construction's frozen settings: the layers mapping, M9, FEEDBACK_1D, the discrete profile, sub-model
    step 1/64, R_out 0.5, the frozen far rule, the liner as in V2b.
  - The network: 10 segments along y (DY 0.2), bed at the water table. D_eff = the trench column's surface elevation
    − the water table = 0.9725 − 0.35 = 0.6225 m. The beds are level along y, so there is no axial gradient by
    construction.
  - n_f,eff from the resolved twin's own drainable fill storage S_drain(C3 resolved run), computed the way V2b's was
    and fixed before any represented C run.
  - Spill and return go to the downslope neighbour cell of each sump cell (x column 6), a geometric convention fixed
    now: the "independent receiving boundary".
- **Controls.** Each twin's featureless twin: the same box without trench / sump / network.
- **Meters.** The x = 3 edge outflow, computed identically on both twins: the Manning reconstruction of
  `feature_analysis.py` on the last column, applied to both. The resolved wall meter of A2. The represented
  ledgers.

**C0 — the construction (a prerequisite; C reads nothing if it fails).**
- (i) Integrability: max |elementary loop sum of the face jumps| ≤ 1e-12 m on both twins' slope fields (the
  `face_jump` helper).
- (ii) Stillness: no rain, no supply, 0.1 d, on both twins and both controls. Max |Δψ| ≤ 1 mm in every cell, and
  |ΔS_host| ≤ 1e-6 m³.
- (iii) The zero-head-difference check on the represented contact at the hydrostatic state:
  - |E| ≤ 1e-3 m³/d per segment (the existing criterion, `test_w4b_extensions.py:394-401`);
  - the dry contact's seepage counted in E.
  - At the static state the soil within h_ae,f of the water table is wetter than h_ae,f, so this check can fail. A
    failure is a construction finding.

**C1 — the contact under common histories (the vertical-wetting off / on comparison).** Two resolved runs with
identical forcing on both sides:
- **C1-on:** the storm. 0.5 m/d × 0.6 d over the whole top, then 0.3 d dry; this run is also C3's resolved feature
  run.
- **C1-off:** no rain; an external supply into the fill's top cells through `Solver.EvapTrans` (a source PFB),
  0.5 m³/d for 0.3 d (150 L, above the fill's drainable storage of ≈ 0.11 m³, so filling, full and drain-down
  phases all occur), then 0 to 0.9 d.

From each run:
- the fill head h_f(t) per represented segment: z + ψ of the saturated fill cells, averaged over the segment's
  rows;
- the soil ψ at the represented ring columns' footprint, per layer: the mean of the resolved cells inside each
  represented ring cell;
- the resolved wall flux W(t) by part (A2's meter).

The represented contact is then driven by those histories: `contacts(V)` + `_advance_submodels` per frame interval,
with V = `V_of_h(h_f)` per segment and the far ψ from the resolved soil, through the represented `_far_psi` (M9
offsets included). This is the contact harness, §4. Its E(t) is compared with W(t).

**C1 reading, per run.** By phase: filling = until the resolved fill head reaches its maximum; full; drain-down.
- **"contact holds"** iff, in every phase where |W_phase| > 2 U, E and W agree in sign, and every phase's
  |∫E − ∫W| ≤ 0.25 × max(|∫W|, 2 U).
- **"contact fails"** iff any such phase disagrees in sign, or any phase's error > 0.5 × max(|∫W|, 2 U).
- **"partial"** otherwise.

**C2 — the fill released under common external supply** (rain off). The represented coupled twin with the network's
inflow prescribed = C1-off's supply (bypassing the sump and capture), at the L1 and L4 intervals, against the
C1-off resolved run. Compared: h_f(t), the wall flux (E vs W), the fill storage, the host storage by zone. Read
with C1's rule on the exchange; h_f(t) within 0.05 m RMS over each phase.

**C3 — the full forcing.**
- C1-on's storm on both twins: the resolved feature + control, and the represented coupled at L1 / L2 / L4 +
  controls.
- If A read "footprint" or "both", the represented C3 runs in BOTH footprint conventions (current, M23); the
  controls are shared.
- Readings:
  - the paired reduction (end, rain-off) and its A3-style decomposition;
  - the net and gross wall exchange E vs W, by phase;
  - the fill storage at rain-off and end;
  - C1's rule on the exchange; the reduction within 10 % of the resolved one at the end.

**C's reading (registered; Codex's three outcomes + the footprint).**
- **"construction"** iff C0 fails. C reads nothing further; the physical comparison is not interpretable on this
  construction.
- **"vertical wetting"** iff C1-off holds and C1-on fails. M22 (§2.5) is built and C1-on / C3 re-read with it.
- **"contact"** iff C1-off fails. The wall / contact mapping itself (no gravity in the sub-model, the initial
  interior state, the far rule, the dry contact) is wrong. Reported with the phase-wise errors; no correction in
  this package (each candidate needs its own registration). Intake is not changed to compensate.
- **"level evolution"** iff C1 holds on both runs and C2 or C3 fails on the exchange. The candidates are capture,
  fill storage, the footprint and the receiving boundary. B's and A's candidates carry into D.
- **"consistent"** iff C1, C2 and C3 hold. The loam contact is represented adequately on matched conditions; V2b's
  miss is read through A.

**Registered C predictions.** C0 passes (i) and (ii); (iii) is uncertain (no prediction). C1-off "contact holds".
C1-on "contact holds" or "partial". C3's represented reduction exceeds the resolved one by the footprint strip's
storage under the current convention and lies within 10 % under M23.

### 2.4 Stage D — one confirmation on V2b

**The run.** The loam V2b at L1 / L2 / L4 with the FROZEN candidate set, each run with a fresh matched control (the
schedule may change):
- the candidate set: M23 if A read "footprint" / "both" and C3 agreed; M24 if B read "M24 justified"; M22 if C read
  "vertical wetting";
- the set is frozen and logged in §7 before D runs;
- with more than one candidate, each also alone at L4.

**Readings.**
- V2b's arrest against its unchanged band [157, 167] L;
- the A1 table on the new runs;
- the books;
- the storm exchange's sign;
- the numerical spread against A1's budgets.

A miss is reported with its scope. No further ladder is generated automatically. V2b's target, R-E, C1″, T1, the
clay (V2) convergence issue and the earlier failures carry forward unchanged.

**Registered D prediction.** With M23, V2b's end arrest lies in [157, 167] L at L4. Without a candidate (A reads
"neither"), D is not run.

### 2.5 The named candidates (defined now; each built only on its stage's reading)

- **M22 — vertical supply to the radial sub-model** (only on C "vertical wetting").
  - **The term.** A prescribed volumetric source per sub-model cell, S(t) [1/d]. It is the host ring columns'
    vertical flux convergence (q_z,top − q_z,bottom) / Δz in each band layer at the chunk start, aggregated over the
    wet layers with s_k (and over the dry layers with u_k), the same way as the far ψ.
  - **Conservation contract.**
    - S enters the residual as −dt · S_i · V_i (`radial.py:113`), with a cumulative I_src in the model's ledger,
      `ledger_closure` and `state` / `restore`.
    - It is an auxiliary forcing on the sub-model's state only. It is never booked as rain, never added to the
      network, and never moved into the host. The host's books see only E (wall flux), as now.
    - The sub-model closure becomes dS = dt(Q0 − Qn) + I_src, and must close to the existing 1e-9 scale.
    - A test shows that with S = 0 the results are bit-identical to the current model, and that a sealed sub-model
      with S > 0 stores exactly ∫S.
- **M23 — the footprint exclusion** (only on A "footprint" / "both").
  - **The change.** In dense mode the host cells of each sump column below the top layer are sealed: FBx / FBy on
    their faces and FBz on the faces below the top layer are set to 0, or to the liner's 1e-6 if ParFlow refuses 0
    (decided at the build and logged in §7). No water enters or leaves them, and their storage cannot change.
  - **Where the exchange goes.** The wall exchange is placed in the kernel columns beside the sump column, not in
    it: the layer weights renormalised over the remaining kernel columns.
  - **What stays the same.** The control is unchanged: the featureless host, whose footprint column is loam,
    exactly as the resolved base's strip is loam. The network's V_max is unchanged.
  - **Tests.**
    - A mock host shows that a sealed column's storage is constant to 1e-12 m³ under rain and exchange.
    - On ParFlow, a sealed column's storage change over the V2b storm must be ≤ 1e-3 × the same column's change in the
      control.
    - The ParFlow host's FB fields are verified in the written PFBs.
    - With M23 off, the books are bit-identical.
- **M24 — the axial-outflow cap** (only on B's existing-law failure). The cap adds the segment's endpoint net
  outflow through its links and its wall:
  cap = ((V_max − V[k]) / dt + q_out_seg + max(Σ_links Q_out,k(h_end), 0) + max(E_k, 0)) / (n · area).
  - It uses the same endpoint convention as the existing outlet term, with the lag handoff unchanged.
  - Overflow from an over-estimate stays booked by the network's active set and returned as now, so conservation
    is unchanged.
  - With M24 off, the books are bit-identical.

## 3. Gates (correctness) and readings (physics)

Correctness gates, each a stop on failure (diagnose; no physics read on a failed gate):
- **G-A.** A3's paired identity closes, and A2's meter is validated; otherwise the reading is "not readable".
- **G-B.** The reference resolves (δ-halving) and reproduces KL-a / KL-b exactly; the coupler's books close on every
  B run.
- **G-C0.** Integrability and stillness.
- **G-C.** Every run's books: host resid / rain ≤ 1e-3 (the W4b-1d runs: 1.2e-4 – 4.9e-4), and the network closure
  ≤ 1e-8 m³. That is ≈ 3 × the largest registered-path closure, 3.0e-9 m³ (W4b-1e deviation 4), registered here
  BEFORE the runs.
- **G-D.** The same on D, and the controls' schedule identity.

The physics readings are A's, B's, C's and D's (§2). Each is reported with values, thresholds and margins. A reading
within 5 % of a threshold is reported "marginal" beside its call; it is not a separate outcome.

## 4. What is built (TDD; tests first; mock tests without ParFlow)

1. `parflow/cases/w4b1f_loam.py`:
   - **A:** the table, the resolved wall meter, the zone storage.
   - **B:** SupplyHost, the reference integrator, the KL cases.
   - **C:** the contour box builders and the contact harness.
   - **D:** the D driver.
   - The evaluator → `~/parflow-runs/w4b1f/W4b1f_gates.json`.
2. Tests `network/tests/test_w4b1f_loam.py`:
   - **(i)** The wall meter closes exactly on a synthetic fill box with prescribed face fluxes and storage, and
     fails on a dropped face.
   - **(ii)** The zone storage and the paired identity on synthetic fields.
   - **(iii)** The B reference reproduces KL-a and KL-b exactly and KL-c's steady rates; SupplyHost conserves.
   - **(iv)** The contact harness reproduces the coupler's own E to the bit when fed a coupled run's own histories
     (on a mock).
   - **(v)** The contour box's slope fields integrate (loop sums 0), and the pad's do not (the known 0.025 m).
   - **(vi)** The readings' rules on synthetic values.
   - **(vii)** M22, M23 and M24 as specified in §2.5, each with its "off = bit-identical" test, built only when
     triggered.
3. Deck support:
   - the contour geometry in `feature_trench_tiltedv.py`, as a new mode (the pad and tilted-V modes untouched);
   - a flat-water-table IC PFB;
   - the EvapTrans fill supply (the represented host already injects through EvapTrans, `parflow_host.py:321-346`);
   - `w4b_ladder.box("contour", ...)`.
4. The existing suites must stay unchanged, as last recorded: network 176 passed + 3 skipped + 2 xfailed under the
   default options, cases 207, `test_w4b1e_timing.py` 12.

## 5. Order, cost, stop rules

**Order.** A → B → C0 → C1 → C2 → C3 → (the candidate set frozen in §7) → D → record, §12 row, commit, stop for
review. A and B do not depend on each other, and B may run first. C0 must pass before C1.

**Declared run matrix.**

| stage | runs | awake cost |
|---|---|---|
| A | analysis only | none |
| B | 4 KL cases × 3 intervals for the existing law, plus 12 if M24 is triggered; the reference: 4 cases × 2 δ | ≤ 0.5 h |
| C0 | 4 stillness runs × 0.1 d | small |
| C1 | 2 resolved runs, plus the harness | ≈ 2 min |
| C2 | 2 represented coupled runs | small |
| C3 | 2 resolved runs, plus 3 represented coupled (×2 under M23) + 3 controls | ≤ 1.5 h |
| D | 3 coupled + 3 controls, plus ≤ 2 single-candidate L4 runs | ≤ 1 h |

**Ceiling.** 8 h of awake compute (`caffeinate -s -i`; perf_counter) for B–D. On reaching it the package stops and
reports what it has.

**Stop rules (correctness only):**
- a failed G-gate stops its stage until diagnosed;
- a run directory is never overwritten (`_fresh_dir`);
- an archive or gates JSON once cited is immutable;
- a construction failure is fixed and re-registered in §7 before the affected reading is evaluated;
- a target miss is a finding and is not re-run without a registered change.

## 6. Out of scope, stated

- M20 and any same-chunk handoff.
- The clay rungs (V2, V3) and their convergence issue.
- V4 / V8 runs. Their design may proceed in parallel, per the 2026-10-02 decision.
- The sparse-mode closure and W5 (design in parallel; W5 compares dense and sparse on a common accurate schedule
  first — the review's §5 D).
- Any retargeting of V2b.
- Gravity in the radial sub-model, unless C reads "contact" (then a separate registration).
- A native-solver tolerance campaign.

## 7. Deviations (logged as they happen, before the affected reading is evaluated)

**Deviation 1 (2026-10-03, at A's build, before A ran): the A2 meter's construction details.** Found by reading the
frames' headers and ParFlow's source, not the meter's result:
- ParFlow writes ALL-ZERO velocity files at each run's initial frame: the storm's frame 0 and the recession's frame 0
  (max |v| = 0 on amp864; no flux is computed at the IC). The trapezoid's first interval in each phase therefore takes
  the next frame's rates (constant over that interval). The frames counted are still 82 (41 per phase).
- The references took ≈ 4.8 solver steps per dump interval (191 KINSOL steps over the amp864 storm's 40 intervals), so
  each frame's flux is the last substep's. The trapezoid's error is what the registered 5 % allows; the closure
  decides, as registered.
- The top face of an OverlandFlow patch, as ParFlow writes it (`nl_function_eval.c`, the OverlandBC case:
  v_z = the BC value + Δpond/dt + the overland divergence), is the infiltration into the top subsurface cell. ΔS_fill is
  therefore the box's subsurface storage, the pond excluded, as registered.
- Face indexing: `velx[:, j, c]` is the face between cells c − 1 and c (likewise y and z); the walls are the x-faces
  22 and 26 and the y-face 21; the y-face 0 and the bottom are domain boundaries (no-flow, metered, expected 0).
- The wet / dry split uses each cell's true elevation: the layer centre plus the column's surface offset by the face
  rule (`face_jump`), from the box's first cell (row 0, column 22) along column 22 in y and then along the row in x,
  with the slope fields rebuilt from the deck's TopoSlopes boxes (centre-in-box, later geometries overriding).

**Deviation 2 (2026-10-03, at A's build, before A ran): A3's and A's reading's undefined details.**
- **ΔS_col** = the subsurface storage change of column 6 over the sump rows 0–18, all 16 layers, the pond excluded.
  The same column below its top layer is reported as a companion; it is not read.
- **Precedence.** The registered "footprint iff …" and "both iff footprint holds and …" overlap. The reading is taken
  in the order 'not readable' (G-A) > 'both' > 'footprint' > 'contact' > 'neither'.
- **The represented P's terms.**
  - ΔS_host and Δpond come from the fields. Chunk k's `c<k>a0.out.{press,satur}.00000.pfb` is the accepted end of
    chunk k − 1: bit-equal on `V2b_L4`, chunk 0 → 1, and the final fields equal the archive's `press`.
  - ΔV_network comes from `V_seg`; pending is the lag pending (W4b-1e's books rule).
  - The identity is checked at the end (0.9 d) against `dQ_all_m3` (`W4b1d_V2b.json`).
- **The resolved side.**
  - P is checked against the edge reduction: `edge_cum` of `bp0_loam_base` minus `bp0_loam_amp864`, at the end.
  - The resolved rain-off state is the storm's last frame (0.6 d). The represented rain-off is the first chunk end
    ≥ 0.6 − 1e-9 d.
- **The 0.25 m and 0.25–0.75 m zones** use the plan-view distance from a cell centre to the box's rectangle (x 1.375–
  1.625, y 0–4.2), with the box excluded.

**Deviation 3 (2026-10-03, at A's build, before A ran): A1's budgets mapped to the quantities.** The budgets are the
registered three, and the mapping is fixed here:
- the gap-lane reduction at every horizon: the arrest's 1.25 L;
- the all-lanes reduction, the paired storage P and the paired pond: W5's partition, 0.5 pp of the rain to date;
- the feature storage, capture, delivered, returned and spill: W5's network delivery, 2.5 % of the finest level's
  value;
- the net wall exchange (cumulative and by phase) and the fill head − far ψ: the sign rule;
- the hydrograph (peak rate, its time, the largest per-chunk excess), the gross exchange and the dry contact: no
  current claim, so no budget (reported).

The horizons are read by linear interpolation of the cumulative series. The represented capture is the lag rule's
chunk capture (W4b-1e books).

**Deviation 4 (2026-10-03, a note logged AFTER A ran; A's reading is unchanged): two registered texts disagree on a
failed identity.**
- §2.1 A3 says that when the paired identity misses its 5 %, "A3 reports the meter disagreement beside its readings,
  which use P".
- §2.1's reading rule and §3 G-A say that A3's identity not closing makes the reading "not readable".
- The driver implemented the reading rule and G-A, and A ran on them. The resolved identity missed: P = 143.273 L
  against the Manning edge reduction 154.164 L, −7.06 %. A's registered reading is therefore **"not readable"**.
- The clause values are reported beside it, labelled as not the reading (record).
- This note changes nothing. Whether A3's sentence should have governed is a question for review; it is not answered
  by re-reading here.

**Deviation 5 (2026-10-03, at B's build, before any B reading was evaluated): the reference's room.** A smoke run of
the reference as registered (room = (V_max,0 − V_0)/δ + segment 0's net outflow at the step's START head) returned
5.014 mL on KL-b at δ = 1e-5 d, where the exact answer is 0. The cause:
- the room is taken at the start head, but the network step is implicit;
- on equal beds the start-head outflow over-predicts the end-head outflow, so segment 0 overflows by O(δ).

That cannot meet G-B's "reproduces KL-b exactly, to 1e-9 m³". The fix:
- **The reference's room is taken at the step's END head.** The step is taken with the whole available intake; segment
  0's overflow (the part that does not fit) stays in the pond, so only segment 1's overflow is a return. This is the
  same law in its time-continuous limit.
- G-B and B's readings use the corrected reference. The registered explicit variant is run beside it and reported.
- Smoke-run facts seen before this entry, to be disclosed: the reference totals of all four cases, and the coupler at
  1/288 d. Those coupler figures are KL-a exact; KL-b captured 100.100 L; KL-c captured 238.663 L over 0.4 d;
  KL-d captured 106.513 L against the explicit reference's 170.431 L.
- No threshold or KL definition is changed.

**Deviation 6 (2026-10-03, at C's build, before any C run): the stage-C construction and its readings' undefined
details.**

*Trigger state at this entry:*
- A read "not readable". M23 is not built, and C3 runs in the current footprint convention only.
- B read "M24 justified" (`W4b1f_B_M24.json`). M24 is built as `Coupler(capacity_law="axial")`; the default is
  "registered", whose bit identity is tested.

*Construction.*
- **The resolved deck is a new module, `parflow/cases/contour_box.py`.** It is a pftools Run with the B′ references'
  solver block, the geometry helpers and the flat-water-table IC. It is not an environment mode of
  `feature_trench_tiltedv.py`, which stays byte-identical (the "untouched" requirement held literally).
- **The represented twin.**
  - `HostConfig(contour=0.02)`: S_x = −0.02 and S_y = 0, the sump column zeroed, and the edge meter on the x = L column.
  - In `w4b_ladder`: `box("contour", …)`, `chain_contour` and `lanes`.
  - `run_coupled` / `run_control` / `pair` take an `ic` (the default is unchanged). Each contour twin and control
    starts from the flat-water-table IC in its own discrete frame.
- **The pit's discrete offset.** The face rule puts the represented sump column 2.5 mm above the plane, and the
  columns downslope of it 5 mm above. The control (no pit) lies on the plane. D_eff is kept at the registered 0.6225 m.
- **The C1 harness.**
  - V = n_f w L · clip(h_f − 0.35, 0, D): the bed sits at the water table.
  - The far field is the resolved pressure averaged per layer over each represented cell's footprint (4 resolved
    columns).
  - The harness's sub-models start from the represented twin's IC. Its interval lengths are the resolved frame
    intervals.
  - The harness reproduces a sequential coupled run's Ew / Ed bit for bit (test iv).
- **The resolved frames.**
  - A run's phases are concatenated. A later phase's frame 0 is dropped: it is the previous phase's last state, and has
    no velocities.
  - The first frame takes frame 1's rates (deviation 1's rule).
- **C2's coupler.**
  - The registered twin's settings, with NO sump cells (no drain, capture or spill).
  - The C1-off supply goes straight into the network, equal per segment, through a new coupler option `supply`. It is
    booked as `supplied`, and is off = bit-identical.
  - Chunks follow the storm rule's 5 min × refine while the supply runs, then the recession rule's; the switch is at
    0.3 d. The interface loop is FEEDBACK_1D.
- **C0 (ii).** The resolved runs: 0.1 d with dumps every 0.01 d. The represented runs: the ParFlowHost in 5 chunks of
  0.02 d. The storage criterion applies to each run's subsurface storage.
- **n_f,eff.** S_drain is the maximum rise of θ = S·φ in C1-on's fill box (feature_analysis's rule), fixed before any
  represented C run.

*Readings.*
- **G-C0** is (i) integrability and (ii) stillness, as §3 lists. (iii) is reported. Its failure is a construction
  finding (§2.3) and does not stop C. C reads "construction" iff G-C0 fails.
- **The C1 phases** come from the resolved mean fill head:
  - filling ends at the first frame within 5 mm of its maximum;
  - full runs to the last such frame;
  - drain-down follows.

  U per phase is the meter's closure residual over that phase's frames.
- **C2 "holds"** iff, at both L1 and L4:
  - its exchange (∫ the chunk exchange rate over C1-off's phase windows) reads "contact holds" by C1's rule;
  - AND the mean fill head (0.35 m + the segments' mean V/(n_f w L)) is within 0.05 m RMS of C1-off's in every phase.
- **C3.**
  - The exchange is read by C1's rule on C1-on's phase windows.
  - "Within 10 %" uses the Manning reconstruction on the last column on both twins: the resolved frames and the
    represented chunk-boundary fields. The storage-based P and the represented host's own overlandsum lanes are reported
    beside it.
  - C3 "holds" iff the exchange reads "contact holds" AND the reduction is within 10 %. It is read at L4; L1 and L2
    are reported.
- **"Fails on the exchange"** (level evolution) means the exchange does not read "contact holds".
- **Precedence:** construction > contact (C1-off fails) > vertical wetting (C1-off holds, C1-on fails) > level evolution
  / consistent (both hold). A C1 "partial" that no registered outcome covers reads "none (C1 partial)".

**Deviation 7 (2026-10-03, found by running C1; logged before the corrected C1 reading is evaluated): the wall meter
omitted C1-off's prescribed source.**
- **The defect.** C1-off feeds the fill through an EvapTrans source in its top cells. The meter's closure
  (ΔS − (top − W − bottom)) and its gross intake (∫|top|) leave that source out. C1-off's filling-phase residual
  (149.196 L) is therefore the 150 L supplied, not a meter error.
- **What is unaffected.** W itself (face fluxes) is unaffected, and so is C1-on (no source).
- **The fix.**
  - The meter's closure becomes ΔS − (top − W − bottom + Q_src), and the gross intake ∫|top| + Q_src. Q_src is the
    prescribed source volume over the phase, integrated exactly from the schedule.
  - C1 is re-read from the SAME run directories (`C1_on`, `C1_off`; no ParFlow re-run) into a new archive
    `W4b1f_C_C1r.json`. `W4b1f_C_C1.json` stays as the first pass.
- **Facts seen before this entry, disclosed:**
  - the first pass printed C1-on "contact fails" (filling: E +23.913 L vs W −10.052 L, U 2.574 L);
  - and C1-off "contact fails" (filling E 100.009 vs W 75.065 L with the defective U 149.196 L; drain-down E 71.406 vs
    W 39.143 L, U 1.253 L);
  - S_drain = 94.659 L.
- **The validation clause.** A phase with no top intake and no source (a drain-down) has a gross intake of 0. Its
  "validated" flag is reported as such: the registered 5 % has no scale there. C1's rule uses U as registered.
- No threshold, phase rule or reading rule changes.

**Deviation 8 (2026-10-03, before D runs): the candidate set frozen, and D's details.**
- **Readings fixing the set:**
  - A "not readable" (M23 not triggered);
  - B "M24 justified" (`W4b1f_B_M24.json`);
  - C "contact" (`W4b1f_C_C1r.json`: C1-off "contact fails"). That reading has precedence over the C2 / C3 outcomes,
    so C2 / C3, still running at this entry, cannot change it. M22 is not triggered.
- **The frozen set is {M24}**, `capacity_law="axial"`. With a single candidate there are no single-candidate L4
  companions.
- **D runs** the W4b-1d V2b construction unchanged otherwise (FEEDBACK_1D host=True, the layers mapping, M9, the
  discrete profile, sub-model step 1/64), plus M24, at L1 / L2 / L4, each with a fresh matched control. D starts
  before C2 / C3 finish.
- **The registered D prediction ("with M23 …")** is not testable: M23 is not in the set. The record says so; no other
  prediction is substituted.
- **G-D** uses G-C's thresholds on every D run: host resid / rain ≤ 1e-3, network closure ≤ 1e-8 m³, the control's
  schedule identity.

**Deviation 9 (2026-10-03, while C2 / C3 / D run, before G-C / G-D are evaluated): G-C's host term on C2.**
- **The scale.** C2 has no rain, so "host resid / rain" has no denominator there. The host term is read against the
  run's only external input, the supplied volume (150 L). On C3 and D it is read against the rain, as registered.
- **The network term:** ≤ 1e-8 m³ on every run, as registered.
- **Disclosed before this entry:** C2 L1's run log printed the coupler's whole-system residual, 2.22e-4 m³
  (1.5e-3 of the supply).
- **A failed G-C** on C2 means C2 is not read (its values are reported, labelled). C's reading ("contact", from C1)
  does not depend on C2.
