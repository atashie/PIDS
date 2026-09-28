# W4b-1 — the coupled ladder on the reference boxes: B0a, B0b, V2, V2b, V3 — RECORD (2026-09-28)

**Pre-registration:** `docs/plans/2026-09-28-W4b-coupled-ladder-prereg.md` (FINAL for W4b-1, committed `533795d`
before any run; §0.1 finalization corrections; §7-1 the rim-rule clarification, committed `e6f39b6` before B0a).
**Code:** M1–M4 `e6f39b6` (network 115 + 1 xfail, cases 201); driver `parflow/cases/w4b_ladder.py` `4b88142`.
**Runs:** this Mac, native ParFlow v3.15.0, serial per run; outputs `~/parflow-runs/w4b/<gate>[_<variant>]/`,
`<gate>.json`, `coupled.npz` / `control.npz` / `series.npz` per run directory. **Status:** LANDED 2026-09-28 (all
registered runs of W4b-1 done: 5 monolithic, 13 coupled pairs); every number is read from the archived json/npz of
the run named. **Open for Codex's review and Arik's call.**

## 0. Verdict in one table

| Gate | Registered criterion | Result | Call |
|---|---|---|---|
| B0a | builder = references' meters within 0.5 %; books ≤ 0.5 % | Q_gap −0.024 %, q_edge −0.0004 %; books 0.06 % / 0.03 % | **PASS** |
| B0b | informative; books ≤ 0.5 % | DX effect +0.07 % / +0.03 %; A3 skin +0.006 pp; chunked = monolithic to 0.01 pp | PASS (informative) |
| V2 clay | ΔQ_gap ∈ [0.189, 0.231] m³; V_max to 1 %; construction | 0.1870 (0.2186 at rain-off, matching the twin's 0.2222); fill 0.85; construction all PASS | **FAIL on the target by 0.002 m³** (§4.1: the submerged wall drains the fill into a host the line has dried) |
| V2b loam | arrest ∈ [0.157, 0.167]; V_max; construction | 0.1873 (deficit 10.8 % vs the reference's 23 %); fill 0.89; construction all PASS | **FAIL, arrest too high** (§5.1: the submerged wall leaks K_s × a 2 cm mismatch; the far-field rule moves it −12 … +23 pp) |
| V3 fo6 | CQ ∈ [2.27, 3.40]; plateau ∈ [0.59, 0.89]; construction | CQ 2.862 (+0.8 %); plateau 0.006; construction all PASS | **delivery PASS, plateau FAIL** (§6.1: the reference's plateau is capillary retention) |

**W4b-1 as registered: FAIL** (B0a and V3's delivery pass; V2, V2b and V3's plateau miss their banked targets). Every
miss is a representation finding on one term — the fill's contact with a saturated matrix (the submerged wall's
boundary, plan §3.3, and the fill's retained saturation) — not a construction failure: books, pond, trips,
exchange gap, interface, control identity and closure pass on all 13 coupled runs. Six construction deviations
were found by running and logged before any result was evaluated (§7.1).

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

## 4. V2 — clay amputated trench (the storage identity + capture): target FAIL by 1 % of S_drain, construction PASS

Run dirs `V2` (coupled, 263 chunks, 105 s) and `V2_ctl` (the featureless pad box on the same boundaries, 43 s).
Every construction criterion holds; the banked target is missed at the run's end after being met through the storm.

| Criterion (prereg §4) | Value | Bound | Verdict |
|---|---|---|---|
| **ΔQ_gap = Q_gap(control) − Q_gap(coupled) at 0.9 d** | **0.1870 m³ = 0.891 × S_drain** | S_drain ± 10 % → [0.189, 0.231] (ref 0.217 / 0.223) | **FAIL by 0.002 m³** (representation finding, §4.1) |
| the network holds V_max to 1 % | 0.1793 m³ = **0.854** V_max (full from 0.078 d to 0.6 d, then drains) | 0.99–1.01 | **FAIL** (same finding) |
| books (coupler / host / Ss) | 8.5e-5 / 8.5e-5 / 8.4e-5 of rain | ≤ 0.5 % | PASS |
| literal pond peak | 0.0148 m | ≤ 0.065 | PASS |
| trips / rejections / retries | 0 / 0 / 0 | 0 trips | PASS |
| exchange gap after the correction | 9e-16 of the exchange (the cap never bound) | ≤ 1 % | PASS |
| rain error / interface gap / clocks | 1e-14 m³ / 5.4e-10 m³ / equal | 1e-6 / 1e-9 rain | PASS |
| control: identity / books | True / 1.4e-4 | — | PASS |
| sub-model closure | 1.2e-10 | ≤ 1e-8 | PASS |

**Time-resolved arrest against the references' own** (base − amputated `edge_gap_cum` at the same times; both
references' S_drain 0.210):

| t [d] | coupled ΔQ_gap | a2_sb3_amp864 (K_f 864) | bp0_clay_amp8.64 (K_f 8.64) | network V / V_max | reference vessel / S_drain |
|---|---|---|---|---|---|
| 0.10 | 0.2196 | 0.2219 | 0.2083 | 0.98 | 1.00 |
| 0.30 | 0.2198 | 0.2220 | 0.2085 | 0.98 | 1.00 |
| **0.60 (rain-off)** | **0.2186** | **0.2222** | **0.2087** | 0.98 | 1.00 |
| 0.65 | 0.2021 | 0.2194 | 0.2077 | 0.96 | 0.98 |
| 0.75 | 0.1985 | 0.2188 | 0.2066 | — | — |
| **0.90 (end)** | **0.1870** | **0.2188** | **0.2060** | **0.85** | **0.98 / 0.99** |

Through the storm the represented trench reproduces the storage identity to the references' own spread (−1.6 %
against the K_f 864 twin, +4.7 % against the K_f 8.64 twin; the identity is built in and the clay wall takes
little). The miss is the recession: the references lose 0.003 of their arrest and keep 98 % of their vessel; the
represented run loses 0.032 (14 % of S_drain) and its vessel drains to 85 %.

Other numbers: chunks 2.9 min (min) – 5 min (nominal, storm), 30 min (recession); network full at 0.078 d (ref
t_fill 0.075); spill 1.749 m³ (the surface excess conveyed to the exit), return 0.893 m³ (the link circulation
through the full chain, §0.1/§7-4: 0.765 at segment 17, 0.128 at 18), pending 0.007; wall exchange net +0.067 m³
INTO the soil = submerged wall +0.116 (storm +0.033, recession +0.083), dry wall −0.049 (storm −0.018, recession
−0.031); far boundary +0.028; sump-column soil gain 0.013 m³; sump top-cell minimum −0.22 m (140 dry-out chunks,
the recession's exact consumptions; no trip); host ΔS 0.2119 vs the control's 0.2156; runoff 3.921 vs 4.104.

### 4.1 Mechanism (from the archived end states and series)

1. **At rain-off** (0.60 → 0.65 d) the arrest drops 0.0165: the pit line held 0.010 m³ at the rim (19 × ≈ 14 mm)
   plus the exit cell's pond, all of it spilled to the gap within two chunks, while the control's valley line drains
   its thinner sheet more slowly. The references' arrest drops 0.001–0.003 in the same window.
2. **Through the recession** the submerged wall drains the fill into the clay at 0.083 m³ per 0.3 d (≈ 0.28 m³/d)
   and the fill falls from 98 % to 85 %; the injected water re-surfaces around the line (the kernel columns'
   unlined top cells), is captured by the pits (0.042 m³ captured after rain-off), passes back through the fill,
   and part of it reaches the gap: the coupled run's edge outflow exceeds the control's by 0.034 m³ over the
   recession. The reference fill loses 0.003 in the same window.
3. **Why the wall drains:** the sub-model's far boundary is the host's ring band (0.5 m from the axis). At the end
   the coupled host's water table under the lined sump column is 0.50–0.56 m deep and at the ring 0.25–0.31 m
   (row 9), against 0.06 m everywhere in the control — the line dries its own neighbourhood: the pits take every
   drop that reaches the valley line and the liner blocks infiltration under it, so the column below the liner
   drains laterally and its pressure falls (band mean −0.03 … −0.05 m under the liner, +0.06 … +0.10 at the ring,
   +0.29 in the control). In clay this is a tiny water difference (−1 L per column) with a large pressure signal
   (the retention curve near saturation), and the fill's 0.325 m mean head then drives K_s-scale leakage into a
   band that the resolved reference keeps saturated to the surface (its amputated soil holds a constant −0.03 m³
   against the base through the whole recession; the fill sits in pressure continuity with it).

### 4.2 The registered variants (each with its own matched control)

| Variant | ΔQ_gap [m³] | vs primary | at rain-off | fill at end | wall wet / dry / far [m³] | pond peak | chunks / wall | note |
|---|---|---|---|---|---|---|---|---|
| primary (lined, uniform grid, 5-min chunks) | 0.1870 | — | 0.2186 | 0.854 | +0.116 / −0.049 / +0.028 | 0.0148 | 263 / 105 s | |
| unlined sump column (D1's counterfactual) | 0.1908 | +0.0038 | 0.2185 | 0.919 | +0.104 / −0.048 / +0.015 | 0.0150 | 263 / 100 s | sump-column soil gain 0.0129 in BOTH (the box is saturated: no direct infiltration to speak of, the D1 worry of 0.05–0.09 m³ did not materialize); the unlined column keeps the line's neighbourhood wetter, so the fill leaks less |
| refinement: nominal chunks and adaptive ratio halved (2.5 / 15 min) | 0.1901 | +0.0030 (prediction ≤ 0.02: met) | 0.2130 | 0.937 | +0.087 / −0.046 / +0.003 | 0.0076 | 521 / 187 s | the pond peak halves with the chunk (the rule works); the storm-phase identity moves −0.006, the recession erosion −0.015: the leak is schedule-sensitive through the far field |
| A3-like skin (2 mm top cell, D2's sensitivity) | 0.1891 | +0.0020 | 0.2170 | 0.905 | +0.179 / −0.053 / +0.088 | 0.0150 | 265 / 124 s | the control's Q_gap +0.0095 pp vs the uniform grid; the skin changes nothing on the partition and little on the trench |

All four runs miss or graze the 0.189 bound at 0.9 d and agree at rain-off within 0.006; none of the registered
levers (liner, chunk length, skin) is the mechanism.

**Reading.** The storage identity and the capture mechanics are right; the representation misses the resolved
fill's pressure continuity with a saturated matrix in the recession. The registered call is FAIL on the target (by
0.002 m³ against the bound, 0.03 against the twin) and FAIL on V_max, both from one mechanism; the construction
criteria all pass. No re-run without a registered change (prereg §4). The lever is the submerged wall's boundary in
a saturated host (plan §3.3), not the sump, the chunking or the host grid (B0b; the A3 and refinement variants below).

## 5. V2b — loam amputated trench (the soil → fill leg through the entry gate): target FAIL (arrest too HIGH), construction PASS

Run dirs `V2b` (251 chunks, 111 s) and `V2b_ctl` (31 s). Every construction criterion holds; the target is missed
in the direction opposite to the prereg's stated risk ("a miss on the LOW side means C_d is too small").

| Criterion (prereg §4) | Value | Bound | Verdict |
|---|---|---|---|
| **arrest = ΔQ_gap at 0.9 d** | **0.1873 m³ = 0.892 × S_drain (deficit 10.8 %)** | 0.77 × S_drain ± 10 % of the deficit → [0.157, 0.167] (ref 0.159 / 0.160, deficit 23–24 %) | **FAIL: +0.020 above the band** (§5.1) |
| the network holds V_max to 1 % | 0.1864 = **0.888** V_max (full 0.157–0.6 d, then drains) | 0.99–1.01 | **FAIL** (same finding) |
| books (coupler / host / Ss) | −1.4e-4 / −1.4e-4 / −1.4e-4 of rain | ≤ 0.5 % | PASS |
| literal pond peak | 0.0151 m | ≤ 0.065 | PASS |
| trips / rejections / retries | 0 / 0 / 0 | 0 trips | PASS |
| exchange gap: uncorrected 0.83 % of the exchange (the cap bound while the fill was filling) → after the correction | **8e-16** | ≤ 1 % | PASS (the correction exercised here) |
| rain error / interface gap / clocks | 2e-14 / 1.0e-10 m³ / equal | 1e-6 / 1e-9 rain | PASS |
| control: identity / books | True / −1.2e-4 | — | PASS |
| sub-model closure | 5e-11 | ≤ 1e-8 | PASS |

**Time-resolved arrest against the references' own** (bp0_loam_amp864 / bp0_loam_amp86.4, S_drain 0.210):

| t [d] | coupled ΔQ_gap | ref K_f 864 | ref K_f 86.4 | network V / V_max | reference vessel / S_drain |
|---|---|---|---|---|---|
| 0.10 | 0.1079 | 0.1216 | 0.1208 | 0.44 | 0.66 / 0.72 |
| 0.30 | 0.2231 | 0.1676 | 0.1672 | 0.98 | 1.00 |
| **0.60 (rain-off)** | **0.2220** | **0.1679** | **0.1676** | 0.98 | 1.00 |
| 0.65 | 0.2057 | 0.1628 | 0.1630 | 0.95 | 0.98 / 0.99 |
| **0.90 (end)** | **0.1873** | **0.1594** | **0.1585** | **0.89** | **0.98** |

The onset matches (the loam fill fills slowly: full at 0.157 d, the reference's vessel 66–72 % at 0.1 d) and the
recession erosion is the same mechanism as V2 (−0.035 here). The loam-specific miss is the STORM: the references'
fill takes 20 % of its volume from the soil during the storm (arrest 0.80 S_drain at rain-off), while the
represented fill ends the storm having LOST 8 % net to the soil (arrest 1.06 S_drain): the dry wall did gain
0.026 m³ from the wet loam (the entry gate's soil → fill leg, active), but the submerged wall lost 0.104 m³ into
it over the same 0.6 d (and 0.100 more in the recession; net +0.121 into the soil over the run, far boundary
−0.016). Wall exchange by part: storm wet +0.104 / dry −0.026, recession wet +0.100 / dry −0.057; captured 1.026
(storm) + 0.047 (recession); return 0.743 + 0.022 (link circulation, segments 17/18); spill 1.482; sump-column
soil gain 0.050 m³; sump top-cell minimum −0.45 m (119 dry-out chunks, no trip).

### 5.1 Mechanism

The submerged wall is a `head` boundary (the fill's mean submergence, 0.325 m) against a Dirichlet far field 0.25
m away (the host's ring band mean), through a sub-model of the host's own soil. A saturated loam host with its
water table at the surface has a band-mean pressure of ≈ 0.30–0.33 m at the ring; the fill's 0.325 m is the
same number, and the resolved fill (in pressure continuity with the matrix, both ponded) exchanges nothing net
across its submerged wall. In the sequential coupling the ring sits ≈ 0.02 m below the fill's head through the
storm (the line's neighbourhood receives the pits' capture, not infiltration through the liner), and 0.02 m ×
K_s (0.25 m/d) × 6.5 m² of wall / (r_eq ln(R_out/r_eq) = 0.174 m) = 0.19 m³/d — the observed 0.17 m³/d. A
pressure mismatch that is 5 % of the band's own pressure, and well inside any host error, drives a K_s-scale
flux because the resolved contact has none. In clay (V2) the same term is 0.03 m³ over the storm (K_s 0.148 and
a smaller offset) and is hidden inside the references' own 7 % spread. The end-state band pressures confirm the
loam variant of the mechanism: the coupled kernel band ends at +0.34 … +0.48 m (the injected wall loss pressurizes
it) against the control's +0.30, with the water table 0.19 m deep under the liner against 0.06 m.

**Reading.** The entry gate does its registered job (the dry-wall leg gained 0.083 m³ over the run, of the right
order); the miss is the submerged wall's Dirichlet-driven leak in a saturated host — a representation finding
on the plan's §3.3 wall boundary in the saturated regime, common to V2 and V2b and largest where K_s is largest.
The far-field sensitivities (a)–(c) below test whether the ring rule is the lever; the prereg's selection rule
keeps the primary rule regardless.

### 5.2 The registered far-field sensitivities (V2b only; V3 held out and scored on the primary rule)

| Rule | arrest / S_drain | deficit | Δ deficit vs primary | wall exchange wet / dry / far [m³] | fill at end | pond peak | chunks / wall |
|---|---|---|---|---|---|---|---|
| **primary: ring at 0.5 m, thickness weights, R_out 0.5** | 0.892 | 10.8 % | — | +0.204 / −0.083 / −0.016 | 0.888 | 0.0151 | 251 / 111 s |
| (a) kernel-cell mean (the W4a rule) | 0.661 | 33.9 % | **+23.1 pp** | +0.491 / −0.193 / +0.111 | 0.793 | 0.0491 | 266 / 178 s |
| (b) uniform layer weights | 0.892 | 10.8 % | 0.00 pp (identical run, the registered null on the uniform grid) | +0.204 / −0.083 / −0.016 | 0.888 | 0.0151 | 251 / 114 s |
| (c) far field at 1.0 m (columns 2, 10), R_out 1.0 | 1.012 | −1.2 % | **−12.0 pp** | +0.267 / −0.028 / −0.672 | 0.937 | 0.0150 | 258 / 137 s |

All three pass every construction criterion (books ≤ 9.4e-4, no trip, gap after the correction ≤ 3e-15, control
identity). Two of the three move the deficit by far more than the 2 pp the prereg set as "insensitive": (a) doubles
the submerged wall's loss (the kernel-cell mean reads the pressure the sub-model's own source builds — W4a H4's
contamination — and the loop runs away: 0.49 m³ out of the fill, the pits' pond to the rim at 0.049 m); (c) with the
far boundary twice as far away in a saturated box, the far side FEEDS the domain (−0.67 m³ through the far boundary)
and the dry-wall gain nearly vanishes. **Per the prereg's selection rule the primary rule stands and this is the
finding:** on a saturated host the exchange is governed by where the far boundary is and what it reads, not by the
wall physics — the submerged wall leaks or gains by 0.2–0.5 m³ depending on a construction choice, on a rung whose
reference number is a 0.05 m³ soil → fill gain. The wall boundary in the saturated regime (§5.1) needs a
formulation that does not depend on a Dirichlet distance; the ring rule is not the lever that fixes it.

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
| V2 primary / unlined / refine / A3 (coupled + control) | 263 / 263 / 521 / 265 | 105 + 43 / 100 + 41 / 187 + 62 / 124 + 51 s | |
| V2b primary / a / b / c (coupled + control) | 251 / 266 / 251 / 258 | 111 + 31 / 178 + 31 / 114 + 30 / 137 + 32 s | |
| whole package (after the fixes) | 13 pairs + 5 monolithic | ≈ 35 min of ParFlow + sub-models | prereg §6 predicted ≈ 1 h for 15 runs |

The coupler's stage timers (`Coupler.timing`) are in every coupled run's summary. Before deviation 2 a coupled chunk
cost ≈ 14 s (103 of 104 s in the dry-wall sub-models); after it ≈ 0.9 s on the pad box, 0.43 s on the FO box.

### 7.3 Standing diagnostics (prereg §5), the three primary coupled runs

| Diagnostic | V2 clay | V2b loam | V3 fo6 clay | Bound |
|---|---|---|---|---|
| chunks (storm / recession) | 263 (248 / 15) | 251 (236 / 15) | 252 (236 / 16) | — |
| books: coupler / host / host with Ss (of rain) | 8.5e-5 / 8.5e-5 / 8.4e-5 | −1.4e-4 / −1.4e-4 / −1.4e-4 | 9.2e-5 / 9.2e-5 / 9.0e-5 | ≤ 5e-3 |
| interface gap host vs coupler [m³] / clocks | 5.4e-10 / equal | 1.0e-10 / equal | 1.9e-10 / equal | ≤ 1e-9 × rain |
| rain error [m³] | 1e-14 | 2e-14 | 6e-15 | ≤ 1e-6 |
| literal pond peak [m] (chunks above 0.05) | 0.0148 (0) | 0.0151 (0) | 0.0153 (0) | ≤ 0.065 |
| rejections / accepted trips / `over_pond_on_trip` | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 trips |
| sump top-cell minimum [m] (dry-out chunks) | −0.22 (140) | −0.45 (119) | −0.22 (19) | > −10 |
| retries (ladder) | 0 of 263 | 0 of 251 | 0 of 252 | ≤ 5 % |
| exchange proposed / accepted / gap uncorrected / after [m³] | 0.0667 / 0.0667 / 6e-17 / 6e-17 | 0.1222 / 0.1212 / 0.0010 (0.83 %) / 1e-16 | −0.1105 / −0.1105 / 5e-17 / 5e-17 | after ≤ 1 % |
| far-field share I_far / I_wall (run) | +0.42 (storm −0.73) | −0.14 (storm −0.59) | −1.75 | reported |
| sub-model closure (max over 38 models) | 1.2e-10 | 5e-11 | 1.8e-9 | ≤ 1e-8 |
| first sub-model cell [mm] | 1.82 | 1.82 | 1.85 | ≤ 2 |
| initial state analytic vs ParFlow frame 0 [m³] | 6.3917 / 6.3917 | 5.4132 / 5.4132 | 5.3264 / 5.3264 | equal to 1e-6 |
| control: schedule identity / books | True / 1.4e-4 | True / −1.2e-4 | True / 1.2e-4 | — |
| overland out through any cell other than the edge row [m³] | 0 | 0 | 0 | 0 |

The far-field share is negative where the ring FEEDS the sub-model domain (the saturated host pushing toward the
wall), positive where the domain drains outward; W4a H4's −0.20 was the contaminated-kernel value in a dry host.
On these saturated boxes the share is large in both directions because the far boundary is 0.25 m from the wall in
a domain that is itself saturated: the sub-model is a conductor, not a store, and I_far tracks I_wall.

### 7.4 B0b chunked = the matched controls

| Box | Monolithic (B0b) | Chunked control | Δ (pp of rain) |
|---|---|---|---|
| fo8 q_edge | 3.4228 m³ | 3.4226 (V3's 252 chunks) | −0.006 pp |
| pad clay Q_gap | 3.6710 m³ | 3.6705 (V2's 263 chunks) | −0.012 pp |
| pad loam Q_gap | — (B0b ran clay only) | 3.1679 (V2b's 251 chunks) vs the reference's 3.188 (Manning, 0.0625) | — |

Chunked = monolithic within 0.012 pp of rain on both boxes (criterion ≤ 0.5 pp): the restart chain is not a
source of error at these chunk lengths, as W4a H1 found at 1 m.
