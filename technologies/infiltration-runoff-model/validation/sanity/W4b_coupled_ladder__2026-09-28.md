# W4b-1 — the coupled ladder on the reference boxes: B0a, B0b, V2, V2b, V3 — RECORD (2026-09-28)

**Pre-registration:** `docs/plans/2026-09-28-W4b-coupled-ladder-prereg.md` (FINAL for W4b-1, committed `533795d`
before any run; §0.1 finalization corrections; §7-1 the rim-rule clarification, committed `e6f39b6` before B0a).
**Code:** M1–M4 `e6f39b6` (network 115 + 1 xfail, cases 201); driver `parflow/cases/w4b_ladder.py` `4b88142`.
**Runs:** this Mac, native ParFlow v3.15.0, serial per run; outputs `~/parflow-runs/w4b/<gate>[_<variant>]/`,
`<gate>.json`, `coupled.npz` / `control.npz` / `series.npz` per run directory. **Status:** RUNNING — sections are
filled as the gates land; every number below is read from the archived json/npz of the run named.

## 1. Construction as run (prereg §2 with §0.1)

- **Boxes.** Pad: 3 × 4.8 × 1 m, NX 12 (DX 0.25; B0a: 48, DX 0.0625), NY 24 (DY 0.2), NZ 16 × 0.0625 m, the A0
  strips from `pad_geometry.build` (catchment 3.8, diversion 0.2, berm 0.2 at +0.05, pad 0.6 at −0.10, gap 0.5 m
  left), terrain-following grid, all subsurface faces closed. FO: 3 × 4 × 1 m, NX 12 (B0a 48), NY 20, the same
  vertical grid, terrain-following grid, `SeepageFace` on y_upper, toe drop 0.35 m on the last row. Both: tilted-V
  SX 0.05, SY 0.02, Manning 0.05, hydrostatic IC with the water table 0.35 m above z_lower (`HydroStaticPatch`),
  storm 0.5 m/d × 0.6 d + 0.3 d recession, Ss 1e-6, analytic Jacobian, tol 1e-6, PFMG.
- **Sump line (coupled runs).** Column i = 6 (x 1.5–1.75) over rows 0–18, zero slope, Manning 1.0, FBz 1e-6 under
  the top cell; every sump spills to the exit cell (19, 6); rim d_s 0.05 m while the drain takes the pond, 0 where it
  is capacity-capped (prereg §7-1). Pond-only drain (β = 0), the rejection ladder (−10 m; 1 → 0.5 → 0), nominal
  chunks 5 min raining / 30 min dry, adaptive 0.3 d_s / (1.05 q̂) on the extrapolated inflow, snapped to t = 0.6 d,
  one clock (base unit 1e-6 d).
- **Network.** The V1a chain: pad = 18 × 0.2 m + 1 × 0.6 m (rows 18–20), D 0.65 (above the water table), w 0.25,
  n_f,eff 0.3077 → Σ V_max 0.2100 m³, beds = local surface − 0.65, blocked; FO = 19 × 0.2 m, D 0.3, n_f,eff 0.400
  → Σ V_max 0.1140 m³, `FreeOutfall(z_out 0.272, L_end 0.2, K 864)` over the toe row. Links head-driven, K_f 864.
- **Wall exchange.** Two-part wall per segment: submerged part `head` = half the submergence × wetted fraction; dry
  part `seepage` at h_ae,f −0.069 m × (1 − wetted fraction). `RadialRichards` cylindrical at r_eq (2D + w)/2π
  (0.247 pad, 0.135 FO), R_out 0.5 m, N 96 (first cell 1.82 / 1.86 mm), the host's soil (h_s 0). Far field =
  thickness-weighted band mean over the ring columns 4 and 8 of the segment's rows, sampled at the chunk start.
  Kernel columns 5–7, band 0.0625–0.65 m (pad) / 0.0625–0.30 m (FO), uniform over the band's layers. The exchange
  correction (flux-wall re-advance when the network's cap binds) ON.
- **Controls.** The featureless box (no sump line, standard slopes/Manning, no liner) driven through the coupled
  run's exact chunk boundaries (`drive_schedule`), same rain; the schedule identity is asserted.
- **Meters.** Q_gap / q_edge / lanes = ParFlow's `overlandsum` on the y = W edge row per chunk (frame) summed over
  the lane's columns (gap = columns 0–1 at 0.25, 0–7 at 0.0625); B0a also computes the references' Manning
  reconstruction (`feature_analysis.lane_edge_flux` with the pad grade 0.10; `overland_edge_flux` with the toe row's
  1.75) on the 81 saved frames.

## 2. B0a — builder equivalence at the references' own 0.0625 m (PASS)

Two monolithic runs (storm 40 dumps + recession 40 dumps, restarted from the storm's last frame, ss5) through
`build_host_run`; run dirs `B0a_pad_clay`, `B0a_fo8`; both phases complete with a successful final KINSOL return.

| Box | Meter | This builder | Banked (record print) | Extracted series (W0) | vs banked | Criterion |
|---|---|---|---|---|---|---|
| pad clay base (a2_base) | Q_gap, Manning reconstruction (the references' meter) | **3.7071 m³** | 3.708 | 3.7045 | **−0.024 %** (+0.07 % vs the series) | ≤ 0.5 % → PASS |
| pad clay base | Q_gap, `overlandsum` gap lane | 3.6683 m³ | — | — | −1.05 % vs the Manning meter | informative |
| fo8 (clay base, toe drop) | q_edge, Manning (edge row at 1.75) | **3.4560 m³** | 3.456 | 3.4563 | **−0.0004 %** (−0.009 % vs the series) | ≤ 0.5 % → PASS |
| fo8 | q_edge, `overlandsum` | 3.4218 m³ | — | — | −0.99 % vs the Manning meter | informative |

Books (rain − ΔS − ΔPond − overland out, over rain): pad **0.056 %**, fo8 **0.034 %** (≤ 0.5 %). Overland out through
any cell other than the edge row: 0.0 m³ on both. Other numbers: pad rain 4.32 m³, ΔS +0.2157, ΔPond +1e-5, total
out 4.1019 (storm-end 4.0938); the trench lane 0.0434 / monitor 0.3901 m³ (`overlandsum`) against the reference's
0.0439 / 0.3942 (Manning, a2 sb3 run; the base's lane split is not in the series). fo8 rain 3.6, ΔS +0.1769, out
3.4218. KINSOL: pad storm 100 solves / 25 failed (longest run 2, final success), recession 172 / 3; fo8 83 / 15,
113 / 1. Wall: pad 63 s, fo8 37 s (both phases; the WSL references took 4–8 min).

**Reading.** The builder reproduces the two references' banked meters to < 0.1 % on the meter that banked them —
the pad strips, the terrain-following grid, the hydrostatic water table, the seepage toe face and the toe drop are
all in the host construction. The `overlandsum` meter reads 1 % below the Manning reconstruction on both boxes
(the reconstruction integrates d^(5/3) on 81 frames with the trapezoid rule; `overlandsum` is ParFlow's own interval
sum). The coupled deltas below use `overlandsum` on both sides of every pair, so this 1 % is a meter offset, not a
delta error; it is stated here so the coupled Q_gap values are not compared with the banked Manning numbers directly.

## 3. B0b — the boxes at DX 0.25 (informative; books criterion PASS)

The same two boxes at DX 0.25 (12 × 24 × 16 / 12 × 20 × 16), monolithic, plus the pad box with the A3-like skin
(2 mm top cell, growth 1.5, NZ 16; D2's sensitivity). Run dirs `B0b_pad_clay`, `B0b_fo8`, `B0b_pad_clay_A3`.
**Solver finding:** at DX 0.25 every storm phase STALLED on the decks' first lever (ss5: three consecutive failed
steps at t = 0.054 d pad, 0.041 d A3; the fo8 storm likewise) and completed on ss20 (the second registered lever;
the stalled attempts stay on disk as `storm.out.*`, the completed ones as `storm_ss20.out.*`); every recession
completed on ss5 with zero failed solves. The coupled runs' 5-minute chunks start at dt/5 ≈ 1 min and never met this.

| Quantity | DX 0.0625 (B0a) | DX 0.25 uniform | DX 0.25 A3 skin | DX effect |
|---|---|---|---|---|
| Q_gap, `overlandsum` [m³] | 3.6683 | **3.6710** | 3.6712 | **+0.07 %** (A3 − uniform: +0.006 pp of rain) |
| Q_gap, Manning reconstruction [m³] | 3.7071 | 3.6951 | 3.6743 | −0.32 % |
| q_edge fo8, `overlandsum` [m³] | 3.4218 | **3.4228** | — | **+0.03 %** |
| q_edge fo8, Manning [m³] | 3.4560 | 3.4454 | — | −0.31 % |
| ΔS soil [m³] (pad / fo8) | 0.2157 / 0.1769 | 0.2156 / 0.1770 | 0.2166 | — |
| books over rain | 0.056 % / 0.034 % | 0.003 % / 0.006 % | −0.026 % | ≤ 0.5 % → PASS |
| wall [s] | 63 / 37 | 19 / 11 | 33 | — |

**Reading.** On these shallow-water-table boxes the coarse host reproduces the featureless partition to 0.1 % on
ParFlow's own meter (the prereg predicted ≤ 5 % on Q_gap and ≤ 3 % on q_edge), and the A3 skin changes nothing
(+0.006 pp; the prereg predicted +2–4 pp from G0's dry-antecedent cells): the partition here is saturation-excess
from a water table 0.65 m below the surface, not infiltration-excess through a skin (the B0 record's "box-limited"
regime). D2's choice of the references' uniform grid therefore carries no partition cost at 0.25 m, and the coupled
deltas below are read against matched controls at the same DX in any case. The Manning meter moves −0.3 % with DX
while `overlandsum` moves +0.07 %: the reconstruction's d^(5/3) on 4 edge cells instead of 16 is the difference.
The chunked part of B0b (the V2 / V3 controls against these monolithic values) is in §7.

## 4. V2 — clay amputated trench (the storage identity + capture)

(pending)

## 5. V2b — loam amputated trench (the soil → fill leg through the entry gate)

(pending)

## 6. V3 — fo6 toe drop, clay (intake + conveyance + re-feed): delivery PASS, vessel plateau FAIL as registered

Run dirs `V3` (coupled) and `V3_ctl` (the fo8 box, featureless, on V3's 252 chunk boundaries). Coupled 107 s,
control 41 s (the whole pair in 2.5 min; prereg §6 predicted ≤ 5 min per box run).

| Criterion (prereg §4) | Value | Bound | Verdict |
|---|---|---|---|
| **CQ = network delivery through the toe outfall** | **2.8617 m³** = 25.1 × S_drain | 2.83 m³ (24.8 ×) ± 20 % → [2.27, 3.40] | **PASS (+0.83 % vs the banked 2.838)** |
| **vessel plateau in the recession**: V/S_drain at 0.9 d | **0.006** | ~0.74 ± 15 pp → [0.59, 0.89] | **FAIL** (representation finding, §6.1) |
| books (coupler / host, over rain) | 9.2e-5 / 9.2e-5 (Ss term 9.0e-5) | ≤ 0.5 % | PASS |
| literal pond peak (sump cells) | 0.0153 m | ≤ 0.065 | PASS |
| accepted trips / rejections / retries | 0 / 0 / 0 | 0 trips | PASS |
| exchange gap after the correction | 4.3e-16 of the exchange (the cap never bound) | ≤ 1 % | PASS |
| rain error / interface gap / clocks | 6e-15 m³ / 1.9e-10 m³ / equal | 1e-6 / 1e-9 rain | PASS |
| control: schedule identity / books | True / 1.2e-4 | — | PASS |
| sub-model closure | 1.8e-9 | ≤ 1e-8 | PASS |

Other numbers: chunks 252 (236 in the storm; storm chunk 0.68 min–3.6 min, median 3.6 min; recession 30 min);
first sub-model cell 1.85 mm; initial state = ParFlow's frame 0 (5.3264 m³ both); the sump top cell's minimum
pressure −0.22 m (one dry-out chunk at the start, before any pond); rain 3.600 m³. Edge outflow: control 3.4226 m³
(B0b monolithic 3.4228: the chunked control reproduces the monolithic box to +0.006 pp of rain — B0b's chunked
part for the FO box, §7), coupled 0.5731 m³ (the apex lane 0.0313), so the line diverted ΔQ_edge = 2.8496 m³ of
surface flow, which left through the outfall as CQ = 2.8617 (the difference, 0.012 m³, is the net wall gain
0.1105 less the vessel's residual and pending, all in the ledger). Wall exchange: −0.1105 m³ net INTO the fill
(submerged wall −0.032, dry wall −0.078: the saturated host feeds the fill; the fill lost 0.0155 into the still
dry soil in the first 0.1 d), far field −0.19 m³ (the ring feeding the kernel band), sump-column soil gain 0.013 m³.

**Delivery in time** (network Q_outlet, cumulative, vs the reference's `cq_cum`): 0.1 d 0.25 vs 0.27; 0.3 d
1.25 vs 1.26; 0.6 d 2.78 vs 2.78; 0.9 d 2.862 vs 2.837 — the two curves agree to ≤ 0.03 m³ at every checkpoint,
and the recession delivery is 0.077 vs 0.054 m³. Outlet rate 5.0 m³/d at 0.3 d, 7.5 at the storm end, 0.5 at
0.65 d, 0.02 at 0.9 d.

### 6.1 The plateau: what the reference's 74 % is, and why a drainable-storage vessel cannot show it

The reference's vessel (fo6 series, `vessel_V` = the θ-rise of the fill cells from t = 0) reaches 100 % of
S_drain at 0.105 d and holds it through the storm (mean fill saturation 0.989); at rain-off it drops to 82 % in
0.015 d, 76 % by 0.65 d and 74 % at 0.9 d, while the toe delivers only 0.054 m³ and the soil loses 0.044 m³ in
the whole recession. So the reference fill releases 0.030 m³ of its 0.114 and KEEPS 0.084 m³ with a mean
saturation of 0.77. The Carsel–Parrish sand of the fill (α 14.5, n 2.68) holds S ≈ 0.77 at ψ ≈ −0.05 m, and the
host at the end of the run is that wet: the coupled host's kernel band ends at ψ −0.016 … −0.023 m (the box stays
near-saturated — the FO record's "box-limited" regime, B0b §3). The 74 % is therefore the fill's CAPILLARY
equilibrium with a nearly saturated host, plus the toe row's fill below the toe column's water table, not free
water the vessel would deliver if the toe stayed open — the FO record itself could not separate "matrix re-feed"
from "re-equilibration" and left the plateau as a registered FAIL of its own drain-down gate.

The represented vessel holds DRAINABLE water above its bed with a free surface (plan §3.2); its walls DO re-feed
it in the recession (dry-wall gain 0.066 m³/d at 0.7 d, 0.03 at 0.85 d — the same host-to-fill leg), but the toe
outfall over the 0.35 m drop passes 0.5 m³/d at 0.65 d against that 0.07, so the free water drains: 64.5 % at
0.6 d → 30 % at 0.62 → 15 % at 0.65 → 6 % at 0.7 → 0.6 % at 0.9. The recession budget is consistent: ΔV −0.073 =
inflow 0.017 − outfall 0.078 + wall gain 0.018. A second difference of the same kind is the STORM level: the
reference fill is saturated (pressurized under its ponded surface, conveying with its whole cross-section) while
the chain conveys with a free-surface profile (segment fill 0.73 at the head → 0.06 at the toe at 0.6 d, 58 %
overall at 0.1–0.4 d, 64.5 % at 0.6 d); delivery matches because the intake, not the conveyance, limits CQ
(V1a's finding). **Reading:** the delivery target (the plan §5 number) is met to 0.8 %; the plateau target
measures the fill's retained saturation, which a drainable-storage vessel does not represent by construction.
No re-run: a representation finding under the prereg's rule (§4: "failing on its banked target is a
representation finding"). What it would take to represent it — a fill retention curve on top of the drainable
state, or reading the reference's plateau as drainable-plus-retained — is a plan-level decision (W5), not a W4b fix.

## 7. Standing diagnostics, cost, deviations

### 7.1 Deviations (prereg §7; each logged before the affected result was read)

| # | When | What | Effect on results |
|---|---|---|---|
| 1 | before B0a | the rim rule's trigger: rim 0 where the drain is capacity-capped (not "once full") | the intended dense-mode physics; coincides with the draft wording except on a nearly full trench |
| 2 | after B0a/B0b, 15 chunks of V2/V2b/V3 (killed) | the seepage wall's step controller summed both Newton solves' counts → 14,568 steps per model per nine chunks; the accepted solve's count only | none on the converged physics (closure unchanged); 12.5× faster |
| 3 | after V2/V2b/V3 died at chunks 64/76/33 | the completion guard read KINSOL's silent `INITIAL_GUESS_OK` (a steady state: zero iterations, no return line) as "no proof" → false stalls on every ladder rung; `pf_logs` books such blocks as code 2 | none on any G0/W4a verdict (those phases ended on printed successes); the rungs restarted |
| 4 | after V2/V2b died in the recession (the crash dumps) | a full segment's return goes to the exit cell like the spill: the links convey ≈ 2.8 m³/d down the blocked chain's 2 % bed, the lowest segments overflow, and the return in their pits was read by the chunk rule as 54 m/d of intake (22.6-s chunks, 3,400 per storm) | mass-neutral (same exit cell, one chunk earlier); V3 unaffected (return 0) |

### 7.2 Cost (wall, this Mac, serial per run; prereg §6 predicted ≤ 5 min per box run)

| Run | Chunks | Wall | Notes |
|---|---|---|---|
| B0a pad / fo8 (48 × 24 / 20 × 16, monolithic) | 2 phases | 63 s / 37 s | the WSL references took 4–8 min |
| B0b pad / fo8 / pad A3 (12 × 24 / 20 × 16) | 2 phases | 19 / 11 / 33 s | storms on ss20 (ss5 stalled at 0.04–0.05 d) |
| V3 coupled / control | 252 | 107 s / 41 s | 0.43 s per coupled chunk: sub-models ≈ 0.3 s (38 models, N 96), host ≈ 0.12 s |
| V2 / V2b | (pending) | | |

The coupler's stage timers (`Coupler.timing`) are in every coupled run's summary. Before deviation 2 a coupled chunk
cost ≈ 14 s (103 of 104 s in the dry-wall sub-models); after it ≈ 0.9 s on the pad box, 0.43 s on the FO box.

### 7.3 Standing diagnostics (prereg §5), every coupled run

(pending: the table over V2, V2b, V3 — books, Ss term, literal pond, rejections/trips/`over_pond_on_trip`, sump
top-cell minimum, retries, far-field share, closure, exchange proposed/accepted/gap, control identity, interface gaps)

### 7.4 B0b chunked = the matched controls

| Box | Monolithic (B0b) | Chunked control | Δ (pp of rain) |
|---|---|---|---|
| fo8 q_edge | 3.4228 m³ | 3.4226 (V3's 252 chunks) | −0.006 pp |
| pad clay Q_gap | 3.6710 m³ | (V2's control, pending) | |
