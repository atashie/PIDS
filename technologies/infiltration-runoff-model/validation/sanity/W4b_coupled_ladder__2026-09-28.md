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

## 6. V3 — fo6 toe drop, clay (intake + conveyance + re-feed)

(pending)

## 7. Standing diagnostics, cost, deviations

(pending)
