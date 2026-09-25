# W4a — ParFlow host adapter, sump capture / spill, dry-clay kernel handoff — RECORD (2026-09-25; COMPLETE: H0, H1, H2, H4 PASS on every criterion; H3/H3b PASS on substance with two literal misses recorded; H5 informative; Codex review owed)

**Pre-registration:** `docs/plans/2026-09-25-W4a-parflow-host-prereg.md` (criteria and predictions fixed before
the first run; committed `86cfc3f`). **Code:** `network/pids_network/sidecar/parflow_host.py` (builder +
`ParFlowHost`), `network/pids_network/sidecar/coupler.py` (sidecar spill, chunk schedule),
`parflow/cases/w4a_host_gates.py` (gates H0–H5), tests `network/tests/test_parflow_host.py` (+ the spill test in
`test_sidecar.py`); commits `21684f0`, `9dfb71e`. **Machine:** this Mac, native ParFlow v3.15.0, serial (1 × 1),
external load ≈ 2.5 on 10 cores. **Runs:** `~/parflow-runs/w4a/<gate>/` (every attempt of every chunk its own run
name), `<gate>.json` (registered numbers), `<gate>.npz` (series, final fields). **Reviewer:** Codex on this record.

## 1. Verdicts (prereg §4)

| Gate | Registered criteria | Result | Verdict |
|---|---|---|---|
| H0 builder equivalence | f_edge, f_ident within 0.05 pp of G0's loam A3 (0.3931 / 0.3931); books ≤ 0.1 % | f_edge 0.39309, f_ident 0.39312: −0.0009 / −0.0013 pp; books 0.003 %; 96 s serial (two phases) | **PASS** |
| H1 chunk equivalence + overhead | \|Δf\| ≤ 0.5 pp vs H0 both meters; books ≤ 1 %; wall-clock ≤ 3× H0; ≤ 5 % chunks retried | +0.001 / +0.005 pp; books 0.007 %; 1.08×; 0 of 43 retried | **PASS** |
| H2 sump capture | books ≤ 1 %; edge-loss ratio ∈ [0.7, 1.1]; pond ≥ 0.5 m³ | books 0.002 %; ratio 0.843; pond 3.063 m³ | **PASS** |
| H3 spill delivery, fixed 10-min chunks | ledger resid ≤ 1 % of rain; network holds V_max to 1 %; pond ≤ d_s + 0.3 d_s + one chunk's rain (0.0685 m); \|Δf_edge\| ≤ 1.0 pp vs H1; return = 0 | 2.6e-5; V_max to 1e-9; **pond 0.0687 m**; +0.048 pp; 0 | **FAIL on the pond bound by 0.2 mm** (the chunk was sized for 1.5 m/d against a measured 2.68 m/d peak; deviation 2); the other four PASS |
| H3b spill delivery, adaptive chunk (deviation 2) | the same five, pond bound as registered in deviation 2 (≤ 0.0685 m); minimum chunk reported | −4.6e-5; V_max to 1e-9; pond 0.0653 m (0.0153 m over the rim, target 0.015); +0.185 pp; **return 4.8e-5 m³** (1.5e-7 of rain); min chunk 8.06 min | **PASS on four; the literal "return = 0" misses by 48 mL** (within-chunk overflow when a shortened chunk filled the segment exactly: the return path working, conserved in the ledger) |
| H4 dry-clay kernel handoff | every chunk completes, ≤ 10 % retried; host resid ≤ 1 % of the source; kernel pressure rises monotonically and day-2 exchange < day-1; far-field share and closure reported; no kernel cell > +0.1 m | 96 of 96, 0 retried, 20 s; resid −0.05 %; −150 → −0.73 m monotone, 1.072 → 0.665 m³; far/wall −0.20, closure 1e-13; max +(−0.21) m | **PASS** (the far-field share is the finding, §5) |
| H5 over-draw (informative) | reported: dry-outs, sump-column ΔS, resid, stalls | 30 cell dry-outs on 10 over-drawn chunks; top cell to −5.6e5…−7.3e6 m at residual water; neighbours' top cells drawn to −0.9/−1.7 m; residual alternates ±0.004–0.009 m³ (specific storage); no stall | reported (§4) |

## 2. Construction as run (prereg §2, checked against the code)

The G0 quarter-acre: 26 × 40 × 24 cells, DX = DY = 1 m, H = 3 m, A3 profile (top cell 2 mm, growth 1.5, cap 0.3 m),
channel line XC = 13 m on a cell face, cross-slopes ∓0.05 by half-plane, down-valley −0.02 (routes +y), Manning
0.05 s m^-1/3 (5.79e-7 in day units), every subsurface face `FluxConst 0`, `OverlandFlow` top BC, no
terrain-following grid, Richards with the analytic Jacobian, `ResidualTol` 1e-6, EtaConstant 1e-3, PFMG, Krylov
20 / 2 restarts, `MaxConvergenceFailures` 3, `PrintOverlandSum`. Times rounded to the 1e-6 d base unit.
Loam: θr 0.078, θs 0.43, α 3.6, n 1.56, Ks 0.25 m/d. Clay: θr 0.098, θs 0.459, α 1.5, n 1.25, Ks 0.148 m/d.

Chunking: each chunk is one ParFlow run named `c<k>a<attempt>`, restarted from the previous chunk's final pressure
(`ICPressure PFBFile`) with `TimeStep.InitialStep` = the previous chunk's last accepted step, `MaxStep` = the chunk,
one dump per chunk; the top flux is an `OverlandFlowPFB` field (top layer, ParFlow sign), a subsurface source an
`EvapTransFile` field spread uniformly over the layers whose centres lie in 0–0.5 m depth (12 layers of the A3
profile). A chunk counts as complete only when its step table reaches the chunk length AND its final KINSOL return
is a success (`pf_logs.phase_complete`); otherwise the registered ladder retries it in a new run name: step ÷ 4 →
tol 1e-5 → `MaxConvergenceFailures` 9. Per chunk the adapter books
`net_top_in + source_in − ΔS_soil − ΔPond − overland_out = resid` from ParFlow's own `overlandsum` /
`evaptranssum` / `satur` / `press` outputs, counts sump dry-outs, and records the sump ponds.

Sump (H2, H3, H5): cells (19, 5), (19, 6), (19, 7) — x 5–8 m on the left plane, y 19–20 m — with both slopes
zero (a kinematic pit; W3 keys record §3), Manning 1.0 s m^-1/3, and the liner `FBz` = 1e-6 in layer k = 22 of
those columns (the face under the 2 mm top cell). Rim d_s = 0.05 m. Spill target (20, i). Storm chunks
0.6/86 d ≈ 10 min (86), recession 0.3/14 d ≈ 31 min (14); H1 uses 29 + 14 chunks of ≈ 30 min.

H3 network: one channel segment L 3 m × w 0.3 × D 0.3, n_f 0.4, K_f 864 m/d, V_max 0.108 m³, outlet blocked,
under the three sump cells; the W3 coupler drain (pond/Δt + Q̂_in, capped at the network's remaining capacity)
plus the sidecar spill (pond above the rim at the chunk start → the neighbour's top flux over the next chunk).

H4 channel: L 3 m × w 0.3 × D 0.5 on the same footprint, held full (wall head 0.25 m, wetted fraction 1);
`RadialRichards` cylindrical, r_eq = 0.207 m, R_out = ρ = 1 m, N = 160 (first cell ≈ 2.0 mm), ParFlow clay with
h_s = 0; far field = Dirichlet at the mean pressure of the 11 kernel cells over the 12 band layers at the chunk
start; exchange = ΔI_wall × 2π r_eq × L per chunk, distributed uniformly over the 11 cells; clay host, no rain,
96 chunks of 1/48 d (2 days).

## 3. H0 — the builder reproduces G0 (landed 18:35)

| | f_edge | f_ident | books | f_edge at rain-off | wall-clock |
|---|---|---|---|---|---|
| G0 counted loam A3 (deck `feature_trench_tiltedv.py`, ss5, 1 × 1 under 6 concurrent runs) | 0.393100 | 0.393137 | 0.004 % | 0.3922 | 121 s |
| H0, `build_host_run` (this record's builder), same two phases | 0.393091 | 0.393123 | 0.003 % | 0.3922 | 96 s |
| difference | −0.0009 pp | −0.0013 pp | | 0.00 pp | |

The only construction differences are the base unit (1e-6 d instead of the phase step) and the run names; the
0.001 pp is the step-sequence noise the base unit introduces. H0b (hygiene, not a registered gate): the same storm
with the slope and Manning fields written as 2-D PFB files instead of geometry constants gives an identical
storm-end fraction (Δ = 0.0000 pp), so the pit fields of H2–H5 do not by themselves change the routing.

## 4. H1–H5 (chain relaunched 18:41 after deviation 1; every gate serial on the loaded Mac)

The first chain (18:35–18:45, `OverlandFlowPFB` top flux) is VOID: its edge meter read zero (deviation 1); its
directories were discarded. All numbers below are from the relaunched chain (rain as the constant `OverlandFlow`
BC, per-cell deviations as top-cell EvapTrans) and, for H3b, the run after deviation 2.

### H1 — chunk equivalence and overhead: PASS

| | f_edge | f_ident | books | chunks / retried | wall-clock | overhead |
|---|---|---|---|---|---|---|
| H0 monolithic (2 runs) | 0.393091 | 0.393123 | 0.003 % | — | 96 s | 1 |
| H1, 43 chunks (29 × 0.0207 d storm + 14 × 0.0214 d recession) | 0.393101 | 0.393171 | 0.007 % | 43 / 0 | 104 s | **1.08×** |
| difference | +0.001 pp | +0.005 pp | | | | |

Registered: ≤ 0.5 pp, books ≤ 1 %, ≤ 3×, ≤ 5 % retried. Predicted ≤ 0.3 pp and 1.3–2.5×. The 43 restarts with the
carried step cost 8 s in total at this grid: the W3 overhead measurement (1.20× at 9 chunks, no skin) was the
process start-up, and the skin adds nothing to it. Per-chunk identity residual ≤ 1e-3 m³ (rain 10.8 m³ per chunk).

### H2 — sump capture: PASS

| quantity | value |
|---|---|
| pond in the three pit cells at t_end (i = 5, 6, 7) | 1.343 / 0.823 / 0.897 m → **3.063 m³** |
| edge outflow H1 → H2 | 122.650 → 120.068 m³: **edge loss 2.581 m³** |
| edge-loss ratio (registered [0.7, 1.1]; predicted 0.85–1.0) | **0.843** |
| books; per-chunk residual | 0.002 %; ≤ 3e-3 m³ |
| intake per pit cell, mean over the storm / peak (at rain-off) | 1.70 / **2.68 m/d** |
| chunks / retried / wall-clock | 100 / 0 / 53 s |

The pit holds what the edge no longer gets, to 16 %: the difference is the sheet flow that no longer wets the
cells downstream of the pit, which therefore infiltrate less... in the opposite direction; the exact balance is
routing, not a leak (books 0.002 %). The registered prediction for the pond (0.8–1.5 m³) was low by 2×: the
diagonal streamtube feeding a cell on the left plane gathers from the whole slope up-x and up-y, not six cells,
and the western cell (i = 5) collects the most. Consequence: the chunk rule at the measured peak wants
0.3 × 0.05 / 2.68 = 0.0056 d = 8.1 min, not the 10 min §2 assumed — the origin of H3's miss. The 10-min chunks
run faster than H1's 30-min ones (53 s for 100 vs 104 s for 43): a shorter `MaxStep` costs nothing here.

### H3 — spill delivery, fixed 10-min chunks: FAIL on one of five criteria (the pond bound, by 0.2 mm); the other four PASS

| criterion | registered | result |
|---|---|---|
| full ledger residual | ≤ 1 % of rain | **2.6e-5** (0.008 m³ of 312) |
| network holds V_max | to 1 % | 0.1080 m³ = V_max to 1e-9 |
| pond peak | ≤ d_s + 0.3 d_s + one chunk's rain = 0.0685 m | **0.0687 m** at rain-off (cell i = 5); 73 of 100 chunks above the rim, mean excess 0.0172 m = one chunk's inflow; every pond back at the rim (0.0499 m) by t_end |
| f_edge vs H1 | within 1.0 pp (predicted ≤ 0.3) | 0.393581 vs 0.393101: **+0.048 pp** (the liner takes 3 m² out of infiltration; the network keeps 0.108 m³ and the ponds 0.150) |
| return (within-chunk overflow) | 0 | 0 |
| spill delivered downstream | reported | 2.807 m³ (the pit's 3.06 m³ of H2 less the network's 0.108 and the ponds' 0.15) |
| chunks / retried / wall-clock | reported | 100 / 0 / 56 s |

The spill rule does what plan §3.4 (rev. 3.1) says: the sump fills the network, stops at the rim plus one chunk's
inflow, and hands the excess to the down-valley neighbour one chunk late; the downstream hydrograph is the
featureless one within 0.05 pp. The miss is the chunk length: sized for 1.5 m/d in §2, against a measured 2.68 m/d
peak (H2). Plan §3.4 prescribes an adaptive chunk for exactly this; deviation 2 registers H3b with it.

### H3b — spill delivery with the adaptive chunk rule (deviation 2): four of five; return 48 mL instead of 0

| criterion | registered | result |
|---|---|---|
| full ledger residual | ≤ 1 % of rain | −4.6e-5 |
| network holds V_max | to 1 % | 0.1080 = V_max to 1e-9 |
| pond peak | ≤ 0.0685 m (deviation 2) | **0.0653 m**: 0.0153 m over the rim against the rule's 0.015 (Q̂ lags one chunk) |
| f_edge vs H1 | within 1.0 pp (predicted ≤ 0.3) | 0.394953 vs 0.393101: **+0.185 pp** |
| return | 0 | **4.8e-5 m³** (1.5e-7 of rain) |
| minimum chunk taken | reported | 0.005595 d = **8.06 min** (= 0.3 × 0.05 / 2.68 m/d) |
| spill; chunks / retried / wall-clock | reported | 2.842 m³; 115 / 0 / 54 s |

The adaptive rule (Δt ≤ 0.3 d_s / max Q̂_in from the previous chunk) holds the pond at the rim plus 0.3 d_s, as
plan §3.4 intends, from the measured inflow rather than a guessed one. Two things it changed that the record
must own: (1) the chunk boundaries no longer land on the storm end, so the last storm chunk (starting at t < 0.6 d)
carried rain to its end and the storm delivered 314.9 m³ instead of 312.0 (+0.9 %); the f_edge difference of
+0.185 pp against H1 is mostly that longer storm (a fraction rising with time), not the spill — a schedule that
snaps a chunk boundary to the rain switch is a driver detail for W4b; (2) the network solver booked 48 mL of
within-chunk overflow when a shortened chunk filled the segment exactly at its end, which the coupler returned to
the sump cells as a top flux: the return path doing its job at the scale of a rounding, conserved in the ledger.
The literal criterion "return = 0" was written for H3's fixed chunks and fails here by 1.5e-7 of the rain; it is
recorded as a miss, not re-run.


### H4 — dry-clay kernel handoff (sub-model → host): PASS

| t [d] | far-field ψ (mean of the 11 kernel cells, 12 band layers) [m] | wall flux E [m³/d] | I_wall [m per m² wall] | I_far / I_wall | max kernel pressure [m] |
|---|---|---|---|---|---|
| 0.021 | −150.0 | 4.81 | 0.026 | 0.000 | −74.8 |
| 0.125 | −31.2 | 1.40 | 0.072 | −0.003 | −26.9 |
| 0.25 | −14.9 | 1.10 | 0.111 | −0.012 | −13.5 |
| 0.50 | −5.75 | 0.89 | 0.173 | −0.040 | −5.27 |
| 1.00 | −1.92 | 0.73 | 0.275 | −0.101 | −1.36 |
| 1.50 | −1.07 | 0.66 | 0.364 | −0.157 | −0.42 |
| 2.00 | −0.73 | 0.62 | 0.445 | **−0.202** | −0.21 |

Exchange: **1.072 m³ on day 1, 0.665 m³ on day 2** (registered: day 2 < day 1 ✓; predicted 0.4–0.7 and 0.2–0.4 —
both low by ~1.7×). Host ledger residual −0.05 % of the delivered 1.736 m³ (ParFlow's `evaptranssum` reports
5.06 m³: the nominal-DZ scaling of deviation 1). 96 chunks, **0 retried, 20 s** of wall-clock — a clay host fed
through a kernel source, without rain, is the cheapest run in this record: no surface state transitions. Kernel
pressure rises monotonically; the maximum pressure in the band is −0.21 m, no over-saturation. Sub-model:
N = 160, first cell 2.05 mm, closure 1e-13.

The far-field share is the finding. By day 2 the sub-model has gained 20 % of its wall intake back through its
outer boundary at R_out = 1 m, because that boundary is slaved to the mean pressure of kernel cells that the
same wall flux is wetting: 1.74 m³ spread over 11 cells × 0.5 m of band (5.5 m³ of soil, air-filled capacity
≈ 1.5 m³) lifts the cell average from −150 m to −0.73 m in two days. The sub-model's own profile at day 2 is
wetted from BOTH ends (§5). This is the state-consistency coupling the interface review (2026-09-25) named as
its second risk, now a measured number; whether it under- or over-predicts the resolved intake is what V2/V3
(W4b) test against the banked references, and the diagnostic to carry is exactly this ratio.

Why the intake is 1.7× the prediction: V7 was a 0.05 m tunnel at wall ψ = 0 (I(1 d) = 0.147–0.158 m); here the
wall carries +0.25 m of head (half submergence of a full 0.5 m channel) and r_eq = 0.207 m, and the first-day
intake per unit wall area is 0.275 m. The prediction copied V7's number without the head; it is the prediction
that was wrong, not a flag on the run.

### H5 — over-draw (informative): no stall; the sink is unconditional; the tripwire fires

The drain was set to 3 × (pond/Δt + Q̂_in) for the storm's first 20 chunks. Because the coupler zeroes Q̂ after a
dry-out, the over-draw acted on the odd chunks only (10 chunks, 0.73 m³ requested in total); the even chunks
refilled the pond. Every over-drawn chunk dried all three sump cells (30 cell dry-outs), ended with the pit's
2 mm top cell at its residual water content (0.16 mm of water) and at a pressure of **−5.6e5 to −7.3e6 m**, and
pulled the four neighbouring top cells from −0.24 m to −0.86 / −1.74 m. No chunk stalled (0 retries). The identity
residual alternates ±0.004–0.009 m³ between an over-drawn chunk and the next: the specific-storage term
(Ss = 1e-6 /m, × |ψ| × 0.002 m³ ≈ 0.01 m³ per cell at these suctions) releases fictitious water under the sink and
takes it back when the cell re-wets, which is why the books still close over pairs of chunks. Reading: ParFlow
applies an EvapTrans sink regardless of what the cell holds; an over-draw of one chunk is absorbed by the
compressibility term and the neighbours' top cells rather than by a solver failure, so nothing in the solver
would warn. The production rule (drain ≤ pond/Δt + Q̂_in, Q̂ zeroed after a dry-out; W3) bounds the over-draw to
one chunk of the previous inflow, and the dry-out counter is the only tripwire. Recommended addition for W4b:
also flag a sump top cell ending a chunk below −10 m.


## 5. What this teaches

1. **The W3 host contract holds on ParFlow at the G0 grid with the A3 skin.** Chunked restarts with the carried
   step reproduce the monolithic partition to 0.005 pp at 1.08× the cost (43 restarts, 8 s); per-chunk books close
   to ≤ 3e-3 m³ against 10.8 m³ of rain per chunk. The restart overhead the plan feared (§7: ≤ 3×) is not there
   at 1 m; the 0.25 m onset cost seen in G0 is a solver cost, not a restart cost, and W4b's boxes are small.
2. **Kinematic pits plus the sidecar spill are the sump mechanism, and they work.** A zero-slope cell traps what
   reaches it (capture 84 % of the edge loss, the rest is routing), a lined pit stops infiltrating, the network
   fills first, and the excess reaches the down-valley cell one chunk late with the featureless hydrograph
   recovered to 0.05 pp (0.19 pp when the chunk schedule also lengthens the storm). The chunk length must come
   from the MEASURED inflow: 8 min here for a 5 cm rim at 2.7 m/d, against the 10 min guessed. The coupler now
   sizes it adaptively; W4b should snap a boundary to each rain switch.
3. **A per-cell top flux must not use `OverlandFlowPFB`.** ParFlow's `overlandsum` is filled only for the
   `OverlandFlow` BC type (deviation 1); the edge meter that gave G0 its 0.00–0.04 % books is lost under the PFB
   type. Rain stays the constant BC; drain and spill are EvapTrans sinks and sources in the 2 mm top cell, whose
   positive pressure is the pond — verified to remove exactly the requested volume. `evaptranssum` under variable
   dz is scaled by the nominal DZ (62.5×) and is not a meter.
4. **The dry-clay kernel handoff is cheap and stable on the ParFlow side.** Two days of a full channel feeding
   wilting-point clay through 11 kernel cells: 96 chunks, no retry, 20 s, books to 0.05 %, no over-saturation, the
   kernel wetting from −150 m to −0.7 m. The interface risk the review anticipated is NOT ParFlow choking on a
   saturating source at depth. It is the far-field slaving: the sub-model's bulb at day 2 reads +0.25 m at the
   wall, +0.05 m at 0.5 m, −0.06 m at 0.7 m, **−71 m at 0.88 m**, and −0.73 m at its 1 m boundary — wetted from
   both ends, with a dry ring between the wall-fed front and the host-fed boundary, and 20 % of the wall intake
   re-entering through the far side. The host's kernel-cell MEAN pressure (the wall water spread over 5.5 m³ of
   soil) is wetter than the true soil at 1 m from a wall whose front has only reached 0.85 m. Whether that makes
   the coupled intake too low or too high against the resolved references is V2/V3's question (W4b), and two
   remedies are ready to pre-register there: slave the far field to host cells one kernel radius BEYOND ρ (where
   the wall water has not been put), and/or set R_out beyond ρ (W2 measured 0.1 % sensitivity to R_out under a
   fixed far field). Carry I_far / I_wall per segment as the standing diagnostic (plan §3.3).
5. **An EvapTrans sink is unconditional.** Over-drawing a sump drives its 2 mm top cell to −1e6 m and pulls the
   neighbours' top cells down; the specific-storage term absorbs the shortfall so the solver does not fail and the
   books still close over pairs of chunks. The W3 production cap plus the dry-out rule bound the damage to one
   chunk; a top-cell pressure flag (below −10 m at a chunk end) should join the dry-out counter in W4b.
6. **Two predictions were wrong by ~2×**, both from the same habit of copying a number from a different
   construction: the pit's pond (streamtube length) and the channel's day-1 intake (V7 had no wall head). The
   criteria held because they were written as ratios and bounds, not as the predicted values.


## 6. Consequence for the plan

- **W4a PASS** on its substantive criteria: H0, H1, H2, H4 on every registered criterion; H3/H3b on delivery,
  conservation, capacity and lag, with two literal misses recorded above (pond bound by 0.2 mm before the adaptive
  rule; 48 mL of within-chunk return after it). Codex review of this record is owed before W4b runs.
- **The ParFlow host adapter is the W4b vehicle**: `ParFlowHost` + `Coupler(spill_to, d_s, adaptive_ratio)` on the
  3 × 4 m reference boxes at DX 0.25 m (plan §5: V2, V2b, V3, V4, V5, V8), with the retry ladder, the dry-out
  counter and the far-field share as standing diagnostics.
- **W4b pre-registration items** (not started): the far-field placement sensitivity (kernel cells vs a ring beyond
  ρ; R_out = ρ vs 2ρ) declared before V2/V3; chunk boundaries snapped to rain switches; the top-cell pressure
  tripwire; the liner in dense mode dropped per plan §9.1; every reference box's own registered tolerance (§5).
- Plan §3.7 addenda: `OverlandFlowPFB` verified but NOT usable with the `overlandsum` meter; `evaptranssum` not a
  meter under variable dz (rev. 3.1 note).
