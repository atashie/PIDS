# W4a — ParFlow host adapter, sump capture / spill, dry-clay kernel handoff — RECORD (2026-09-25; corrected 2026-09-27 after the Codex review; confirmation runs 2026-09-27: **H3d PASS on §4's literal criteria, H5b PASS**, H3c eight of nine; H0, H1, H2, H4 PASS; H3 and H3b FAIL as registered. **GATE CLOSED 2026-09-28 — accepted as a scoped host/sump mechanics gate** on Codex's confirmation review (§9; Arik: "integrate all suggestions you agree with … then move on"); the interpretation limits of §9 carry into W4b)

**Pre-registration:** `docs/plans/2026-09-25-W4a-parflow-host-prereg.md` (criteria and predictions fixed before
the first run; committed `86cfc3f`; deviations 1–2 in §7; the post-review confirmation runs in §8). **Code:**
`network/pids_network/sidecar/parflow_host.py` (builder + `ParFlowHost`), `network/pids_network/sidecar/coupler.py`
(sidecar spill, chunk schedule), `parflow/cases/w4a_host_gates.py` (gates H0–H5, H3b; H3c/H5b), tests
`network/tests/test_parflow_host.py` (+ `test_sidecar.py`); commits `21684f0`, `9dfb71e` (adapter), `65dedfb`
(deviation 1: the construction actually used for H1–H5), `009d50f` (adaptive chunk, H3b), `4e578c8` (record).
**Machine:** this Mac, native ParFlow v3.15.0, serial (1 × 1), external load ≈ 2.5 on 10 cores. **Runs:**
`~/parflow-runs/w4a/<gate>/` (every attempt of every chunk its own run name), `<gate>.json` (registered numbers),
`<gate>.npz` (series, final fields). **Reviewer:** Codex, `validation/sanity/W4a_critical_review__2026-09-26.md`
(seven findings, all reproduced; §7 below).

## 1. Verdicts (prereg §4; corrected 2026-09-27)

| Gate | Registered criteria | Result | Verdict |
|---|---|---|---|
| H0 builder equivalence | f_edge, f_ident within 0.05 pp of G0's loam A3 (0.3931 / 0.3931); books ≤ 0.1 % | f_edge 0.39309, f_ident 0.39312: −0.0009 / −0.0013 pp; books 0.003 %; 96 s serial (two phases) | **PASS** |
| H1 chunk equivalence + overhead | \|Δf\| ≤ 0.5 pp vs H0 both meters; books ≤ 1 %; wall-clock ≤ 3× H0; ≤ 5 % chunks retried | +0.001 / +0.005 pp; books 0.007 %; 1.08×; 0 of 43 retried | **PASS** |
| H2 sump capture | books ≤ 1 %; edge-loss ratio (edge loss / pond) ∈ [0.7, 1.1]; pond ≥ 0.5 m³ | books 0.002 %; ratio 0.843; pond 3.063 m³ | **PASS** |
| H3 spill delivery, fixed 10-min chunks | ledger resid ≤ 1 % of rain; network holds V_max to 1 %; **pond ≤ d_s + 0.3 d_s = 0.065 m**; \|Δf_edge\| ≤ 1.0 pp vs H1; return = 0 | 2.6e-5; V_max to 1e-9; **pond 0.0687 m**; +0.048 pp; 0 | **FAIL on the pond bound, by 3.7 mm** (the first version of this record scored it against an unregistered 0.0685 m and called the miss 0.2 mm — §7, finding 1); the other four PASS |
| H3b spill delivery, adaptive chunk (deviation 2) | the same five with the pond bound deviation 2 registered (≤ 0.0685 m); minimum chunk reported; the same forcing as H3 | −4.6e-5; V_max to 1e-9; pond 0.0653 m (passes deviation 2's bound; **0.33 mm over §4's 0.065**); +0.185 pp; **return 4.8e-5 m³ — an accounting artefact of two clocks** (§7, finding 2); **rain 314.9 m³, 0.93 % over the registered 312** (finding 3); min chunk 8.06 min | **FAIL** on the return criterion, and the forcing was not the registered storm; its delivery and conservation numbers stand as measured for THAT forcing |
| H4 dry-clay kernel handoff | every chunk completes, ≤ 10 % retried; host resid ≤ 1 % of the source; kernel pressure rises monotonically and day-2 exchange < day-1; far-field share and closure reported; no kernel cell > +0.1 m | 96 of 96, 0 retried, 20 s; resid −0.05 %; −150 → −0.73 m monotone (the last chunk's start; the final field reads −0.72 unweighted / −0.92 thickness-weighted), 1.072 → 0.665 m³; far/wall −0.20, closure 1e-13; max +(−0.21) m | **PASS** (the far-field share is the finding, §5; limits in §7, finding 5) |
| H5 over-draw (informative) | reported: dry-outs, sump-column ΔS, resid, stalls | 30 cell dry-outs on 10 over-drawn chunks; top cell to **−130 … −1.2e7 m** at residual water; neighbours' top cells drawn to −0.9/−1.7 m; residual alternates ±0.004–0.009 m³ (ParFlow's specific-storage term Ss V Δ(pS)); no stall | reported (§4); the booking it exposes → prereg §8 C3 |
| H3c (prereg §8.2): the spill gate with C1–C4 | §4's five as written (pond ≤ 0.065 m; return = 0) + rain = 312.000 + cumulative runoff vs H1 ≤ 0.5 m³ at every H1 chunk end + host/coupler ledgers agree + no accepted trip | −3.5e-5; V_max to 1e-9; **pond 0.065025 m**; +0.104 pp; return 0; rain 312.000; max \|ΔV\| 0.324 m³; gap 4e-14 m³; 0 trips | **FAIL on the pond bound by 25 µm**; the other eight PASS (§8) |
| H3d (prereg §8.4): H3c with the 5 % chunk-rule margin | H3c's nine, unchanged | −2.2e-5; V_max to 1e-9; **pond 0.064304 m**; +0.065 pp; return 0; rain 312.000; max \|ΔV\| 0.247 m³; gap 1e-14 m³; 0 trips | **PASS on all nine** (§8) |
| H5b (prereg §8.3): the production drain through two pulses and two rain-offs | no accepted chunk with a sump top cell below −10 m; soil extraction 0; ledger ≤ 1 %; rain = 312.000; host/coupler ledgers agree | 0 trips, min top pressure −0.082 m; 0; −6.3e-5; 312.000; gap 2e-11 m³ | **PASS on all five** (§8) |

## 2. Construction as run (prereg §2 with deviation 1; checked against the code at `65dedfb`/`009d50f`)

The G0 quarter-acre: 26 × 40 × 24 cells, DX = DY = 1 m, H = 3 m, A3 profile (top cell 2 mm, growth 1.5, cap 0.3 m),
channel line XC = 13 m on a cell face, cross-slopes ∓0.05 by half-plane, down-valley −0.02 (routes +y), Manning
0.05 s m^-1/3 (5.79e-7 in day units), every subsurface face `FluxConst 0`, `OverlandFlow` top BC, no
terrain-following grid, Richards with the analytic Jacobian, `ResidualTol` 1e-6, EtaConstant 1e-3, PFMG, Krylov
20 / 2 restarts, `MaxConvergenceFailures` 3, `PrintOverlandSum`, specific storage 1e-6 /m. Times rounded to the
1e-6 d base unit. Loam: θr 0.078, θs 0.43, α 3.6, n 1.56, Ks 0.25 m/d. Clay: θr 0.098, θs 0.459, α 1.5, n 1.25,
Ks 0.148 m/d.

Chunking: each chunk is one ParFlow run named `c<k>a<attempt>`, restarted from the previous chunk's final pressure
(`ICPressure PFBFile`) with `TimeStep.InitialStep` = the previous chunk's last accepted step, `MaxStep` = the chunk,
one dump per chunk. The contract's per-cell top flux is split (deviation 1): its uniform part, the rain, is the
constant `OverlandFlow` BC (the `overlandsum` edge meter stays valid); its per-cell deviation — sump drain, spill —
is an `EvapTransFile` sink/source in the 2 mm top cell, whose positive pressure is the pond. A subsurface source is
an `EvapTransFile` field spread uniformly over the layers whose centres lie in 0–0.5 m depth (12 layers of the A3
profile, 0.515 m thick in total: the deepest of them is 0.173 m thick). A chunk counts as complete only when its
step table reaches the chunk length AND its final KINSOL return is a success (`pf_logs.phase_complete`); otherwise
the registered ladder retries it in a new run name: step ÷ 4 → tol 1e-5 → `MaxConvergenceFailures` 9. Per chunk
the adapter books `net_top_in + source_in − ΔS_soil − ΔPond − overland_out = resid` with the REQUESTED EvapTrans
volumes (ParFlow's `evaptranssum` is scaled by the nominal DZ per layer — 62.5× for the 2 mm cell — and was kept
as a raw diagnostic in these runs; the per-layer corrected sum equals the request to 1e-9 on every gate, §7
finding 6, and is a checked meter in the code from `§8` on), from ParFlow's `overlandsum` / `satur` / `press`
outputs, counts sump dry-outs, and records the sump ponds. All 484 accepted chunk endpoints of H1–H5/H3b have
their `overlandsum` file (Codex audit, §7).

Sump (H2, H3, H5): cells (19, 5), (19, 6), (19, 7) — x 5–8 m on the left plane, y 19–20 m — with both slopes
zero (a kinematic pit; W3 keys record §3), Manning 1.0 s m^-1/3, and the liner `FBz` = 1e-6 in layer k = 22 of
those columns (the face under the 2 mm top cell). Rim d_s = 0.05 m. Spill target (20, i). Storm chunks
0.6/86 d ≈ 10 min (86), recession 0.3/14 d ≈ 31 min (14); H1 uses 29 + 14 chunks of ≈ 30 min. The chunk lengths
are quantized to 1e-6 d, so the fixed-schedule storms run 0.600022 d (H2, H3: 312.011 m³) and 0.60001 d (H1:
312.005 m³) instead of 0.6.

H3 network: one channel segment L 3 m × w 0.3 × D 0.3, n_f 0.4, K_f 864 m/d, V_max 0.108 m³, outlet blocked,
under the three sump cells; the W3 coupler drain (pond/Δt + Q̂_in, capped at the network's remaining capacity)
plus the sidecar spill (pond above the rim at the chunk start → the neighbour's top flux over the next chunk).
H3b = H3 with the adaptive chunk (deviation 2), whose chunk boundaries were NOT snapped to the rain switch and
whose coupler clock was NOT the host's (§7, findings 2–3).

H4 channel: L 3 m × w 0.3 × D 0.5 on the same footprint, held full (wall head 0.25 m, wetted fraction 1);
`RadialRichards` cylindrical, r_eq = 0.207 m, R_out = ρ = 1 m, N = 160 (first cell 2.047 mm — above the plan's
literal ≤ 2 mm, a construction discrepancy; W4b sets N for ≤ 2 mm), ParFlow clay with h_s = 0; far field =
Dirichlet at the UNWEIGHTED mean pressure of the 11 kernel cells over the 12 band layers at the chunk start;
exchange = ΔI_wall × 2π r_eq × L per chunk, injected in full (no network, no cap), distributed uniformly over the
11 cells; clay host, no rain, 96 chunks of 1/48 d (2 days).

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

## 4. H1–H5 (chain relaunched after deviation 1, commit `65dedfb` 18:41; every gate serial on the loaded Mac)

The first chain (from 18:35, stopped during its H1 attempt; `OverlandFlowPFB` top flux) is VOID: its edge meter
read zero (deviation 1); its directories were discarded. All numbers below are from the relaunched chain (rain as
the constant `OverlandFlow` BC, per-cell deviations as top-cell EvapTrans; H1 18:42:48, H2 18:43:43, H3 18:44:39,
H4 18:44:59, H5 18:45:27) and, for H3b, the run after deviation 2 (commit `009d50f` 18:51; H3b 18:52:22).

### H1 — chunk equivalence and overhead: PASS

| | f_edge | f_ident | books | chunks / retried | wall-clock | overhead |
|---|---|---|---|---|---|---|
| H0 monolithic (2 runs) | 0.393091 | 0.393123 | 0.003 % | — | 96 s | 1 |
| H1, 43 chunks (29 × 0.0207 d storm + 14 × 0.0214 d recession) | 0.393101 | 0.393171 | 0.007 % | 43 / 0 | 104 s | **1.08×** |
| difference | +0.001 pp | +0.005 pp | | | | |

Registered: ≤ 0.5 pp, books ≤ 1 %, ≤ 3×, ≤ 5 % retried. Predicted ≤ 0.3 pp and 1.3–2.5×. The measured overhead
of 43 restarts is 8 s (1.08×); what those seconds are (process start-up, restart reads, step-sequence) is not
isolated by H0/H1 [corrected 2026-09-27: the first version attributed them to process start-up and said "the
skin adds nothing"; neither is tested here]. Largest per-chunk identity residual 0.0020 m³ (rain 10.8 m³ per
chunk) [corrected: was stated as ≤ 1e-3 m³].

### H2 — sump capture: PASS

| quantity | value |
|---|---|
| pond in the three pit cells at t_end (i = 5, 6, 7) | 1.343 / 0.823 / 0.897 m → **3.063 m³** |
| edge outflow H1 → H2 | 122.650 → 120.068 m³: **edge loss 2.581 m³** |
| edge-loss ratio = edge loss / pond (registered [0.7, 1.1]; predicted 0.85–1.0) | **0.843** |
| soil-water gain H1 → H2 | 189.334 → 188.875 m³: **0.459 m³ less infiltration** |
| rain difference H2 − H1 (chunk rounding); residual difference | 0.006 m³; 0.016 m³ |
| balance: edge loss + infiltration reduction + rain difference + residual difference | 2.581 + 0.459 + 0.006 + 0.016 = **3.063 m³ = the pond** |
| books; largest per-chunk residual | 0.002 %; 0.0029 m³ |
| intake per pit cell, mean over the storm / peak (at rain-off) | 1.70 / **2.68 m/d** |
| chunks / retried / wall-clock | 100 / 0 / 53 s |

The pit holds MORE water than the edge loses (1.19×): the registered ratio is edge loss over pond and it passes,
but it is not a capture efficiency [corrected 2026-09-27: the first version said "captures 84 % of the edge loss"
and gave a confused account of the remainder]. The balance above closes exactly: the rest of the pond is water
that no longer infiltrates downstream of the pit — cells that stop receiving sheet flow infiltrate 0.46 m³ less.
Which cells would need a spatial comparison of the two saturation fields (not done). The registered prediction
for the pond (0.8–1.5 m³) was low by 2×: the diagonal streamtube feeding a cell on the left plane gathers from
the whole slope up-x and up-y, not six cells, and the western cell (i = 5) collects the most. Consequence: the
chunk rule at the measured peak wants 0.3 × 0.05 / 2.68 = 0.0056 d = 8.1 min, not the 10 min §2 assumed — the
origin of H3's miss. Timing: H2's 100 chunks of 10 min ran in 53 s against H1's 43 chunks of 30 min in 104 s;
the sump, liner, roughness and PFB fields differ too, so this is reported, not attributed to `MaxStep`.

### H3 — spill delivery, fixed 10-min chunks: FAIL on one of five criteria (the pond bound, by 3.7 mm); the other four PASS

| criterion | registered | result |
|---|---|---|
| full ledger residual | ≤ 1 % of rain | **2.6e-5** (0.008 m³ of 312) |
| network holds V_max | to 1 % | 0.1080 m³ = V_max to 1e-9 |
| pond peak | ≤ d_s + 0.3 d_s = **0.065 m** | **0.0687 m** at rain-off (cell i = 5), **3.7 mm over**; 73 of 100 chunks above the rim, mean excess 0.0172 m = one chunk's inflow; every pond back at the rim (0.0499 m) by t_end |
| f_edge vs H1 (total event runoff fraction) | within 1.0 pp (predicted ≤ 0.3) | 0.393581 vs 0.393101: **+0.048 pp** (the liner takes 3 m² out of infiltration; the network keeps 0.108 m³ and the ponds 0.150) |
| return (within-chunk overflow) | 0 | 0 |
| spill delivered downstream | reported | 2.807 m³ (the pit's 3.06 m³ of H2 less the network's 0.108 and the ponds' 0.15) |
| chunks / retried / wall-clock; largest chunk residual | reported | 100 / 0 / 56 s; 0.0016 m³ |

The spill rule does what plan §3.4 (rev. 3.1) says: the sump fills the network, stops at the rim plus one chunk's
inflow, and hands the excess to the down-valley neighbour one chunk late; the total event runoff fraction is the
featureless one within 0.05 pp — a total, not a hydrograph comparison (peak, timing and shape are untested here;
H3c adds the cumulative comparison). The miss is the chunk length: sized for 1.5 m/d in §2, against a measured
2.68 m/d peak (H2). Plan §3.4 prescribes an adaptive chunk for exactly this; deviation 2 registered H3b with it.
[Corrected 2026-09-27: the first version of this record scored the pond against "d_s + 0.3 d_s + one chunk's rain
= 0.0685 m", a bound the driver computed and that was never registered; §4 says 0.065 m.]

### H3b — spill delivery with the adaptive chunk rule (deviation 2): FAIL as registered

| criterion | registered | result |
|---|---|---|
| full ledger residual | ≤ 1 % of rain | −4.6e-5 |
| network holds V_max | to 1 % | 0.1080 = V_max to 1e-9 |
| pond peak | ≤ 0.0685 m (deviation 2); §4: 0.065 m | **0.0653 m**: 0.0153 m over the rim — passes deviation 2's bound, 0.33 mm over §4's; the rule holds 0.306 d_s, not 0.3 (Q̂ lags one chunk and the inflow was rising) |
| f_edge vs H1 | within 1.0 pp (predicted ≤ 0.3) | 0.394953 vs 0.393101: **+0.185 pp**, under a storm 0.93 % longer than H1's (below) |
| return | 0 | **4.8e-5 m³** (1.5e-7 of rain) — an artefact, not an event (below) |
| minimum chunk taken | reported | 0.005595 d = **8.06 min** (= 0.3 × 0.05 / 2.68 m/d) |
| spill; chunks / retried / wall-clock; largest chunk residual | reported | 2.842 m³; 115 / 0 / 54 s; 0.0032 m³ |

What the Codex review established (§7, findings 2 and 3), reproduced here from the archived chunk rows:

- **Two clocks.** The host rounded every chunk to the 1e-6 d base unit; the coupler advanced the network, the
  rain and its ledger with the unrounded float. For a full network (drain 0) with spill above rain, the
  reconstructed capture is (spill − rain)(dt_host − dt_coupler)·area — zero on one clock, alternating in sign on
  two. Replaying H3b's archived ponds and increments through the coupler reproduces the return exactly
  (4.813584690732675e-5 m³): the network first fills at chunk 12, overflow starts at chunk 22 and occurs in 40
  chunks, and 29 chunks receive NEGATIVE network inflow (−3.05e-5 m³ in total) — a blocked, non-exchanging
  network being fed and un-fed by rounding. The same replay with the coupler's own dt for the removal gives a
  return of exactly 0 and a residual negative inflow of −1.9e-17 m³. The host and coupler ledgers differ by
  0.00103 m³ and end at 0.900030 vs 0.900028 d. [The first version of this record explained the 48 mL as "the
  return path doing its job when a shortened chunk filled the segment exactly" — wrong.]
- **The forcing.** Chunk 99 runs 0.599979 → 0.605575 d with rain held at its start value: rain continued 8.03 min
  past the switch; 314.898 m³ against 312. That is eleven times the network + pond volume, and the +0.185 pp is
  not comparable with H1's fraction; the first version's attribution of "most" of it to the longer storm was a
  hypothesis without a matched control. The schedule function chose a chunk LENGTH and never clipped it at a
  forcing event.

Both are construction faults of the coupler, now fixed and tested (prereg §8 C1, C2), and H3c reruns the gate.
The "pond at the rim + 0.3 d_s" numbers of this run are correct as measured under its own forcing.

### H4 — dry-clay kernel handoff (sub-model → host): PASS

| t [d] | far-field ψ (unweighted mean of the 11 kernel cells over the 12 band layers, chunk start) [m] | wall flux E [m³/d] | I_wall [m per m² wall] | I_far / I_wall | max kernel pressure [m] |
|---|---|---|---|---|---|
| 0.021 | −150.0 | 4.81 | 0.026 | 0.000 | −74.8 |
| 0.125 | −31.2 | 1.40 | 0.072 | −0.003 | −26.9 |
| 0.25 | −14.9 | 1.10 | 0.111 | −0.012 | −13.5 |
| 0.50 | −5.75 | 0.89 | 0.173 | −0.040 | −5.27 |
| 1.00 | −1.92 | 0.73 | 0.275 | −0.101 | −1.36 |
| 1.50 | −1.07 | 0.66 | 0.364 | −0.157 | −0.42 |
| 2.00 | −0.73 | 0.62 | 0.445 | **−0.202** | −0.21 |

Exchange: **1.072 m³ on day 1, 0.665 m³ on day 2** (registered: day 2 < day 1 ✓; predicted 0.4–0.7 and 0.2–0.4 —
both low by ~1.7×). Host ledger residual −0.05 % of the delivered 1.736 m³ (the raw `evaptranssum` reads 5.06 m³:
nominal-DZ scaling; corrected per layer it is 1.736486 m³ = the request). 96 chunks, **0 retried, 20 s** of
wall-clock — a clay host fed through a kernel source, without rain, is the cheapest run in this record: no surface
state transitions. Kernel pressure rises monotonically; the maximum pressure in the band is −0.21 m, no
over-saturation. Sub-model: N = 160, first cell 2.047 mm (the plan says ≤ 2 mm; recorded as a construction
discrepancy), closure 1e-13.

Numbers corrected 2026-09-27 (§7, finding 5): the table's −0.73 m at day 2 is the START of the last chunk
(the series samples the far field before each chunk); the final saved field reads **−0.7216 m** as the
unweighted layer mean and **−0.9190 m** thickness-weighted over the same 0.515 m band — the sampling rule changes
the boundary state by 0.2 m at this point and is not yet registered (W4b). The far-field influx is 0.202 × 1.736 ≈
0.350 m³ in wall-area units: the sub-model is a flux evaluator outside the host ledger, so this is not a global
leak; it is evidence of state feedback whose sign does not give the sign of the intake bias. H4 injects the full
radial flux with no network and no cap; in the production loop the network solver caps the exchange at what the
segment holds and nothing corrects the radial state when that cap binds — the proposed-vs-accepted gap is a W4b
item (prereg §8.1).

The far-field share is the finding. By day 2 the sub-model has gained 20 % of its wall intake back through its
outer boundary at R_out = 1 m, because that boundary is slaved to the mean pressure of kernel cells that the
same wall flux is wetting: 1.74 m³ spread over 11 cells × 0.515 m of band (5.7 m³ of soil, air-filled capacity
≈ 1.5 m³) lifts the cell average from −150 m to −0.7 m in two days. The sub-model's own profile at day 2 is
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
2 mm top cell at its residual water content (0.16 mm of water) and at a pressure between **−130 and −1.2e7 m**
[corrected 2026-09-27: was "−5.6e5 to −7.3e6"], and pulled the four neighbouring top cells from −0.24 m to
−0.86 / −1.74 m. No chunk stalled (0 retries). The identity residual alternates ±0.004–0.009 m³ between an
over-drawn chunk and the next: ParFlow's specific-storage term is Ss · V · Δ(p · S) [corrected: the first
version wrote Ss · |ψ| · V, without the saturation] — on chunk 1 the residual is −0.0018396 m³ and that term
−0.0018397 m³ (recomputed from the saved fields 2026-09-27, as Codex had; difference 1.1e-7) — it releases
fictitious water under the sink and takes it back when the cell re-wets, which is why the books close over pairs
of chunks. Over all 30 chunks the residual with the term included is −0.004776 m³ (reproduced; the plain sum is
+0.006937): the term explains the alternation, not every last residual. Reading: ParFlow applies an EvapTrans sink regardless of what the cell holds; an over-draw of
one chunk is absorbed by the compressibility term and the neighbours' top cells rather than by a solver failure,
so nothing in the solver would warn.

What this run does NOT show (§7, finding 4): the host books the REQUESTED negative flux as "removed" even when
the surface has dried and the sink is taking subsurface and compressibility water; the mock host of the W3
tests caps removal at the pond, so the mock round trips could not establish that the ParFlow drain takes surface
water only. Zeroing Q̂ after a dry-out limits the NEXT chunk; it neither rejects the bad chunk nor undoes its
pressure field or the water credited to the network. H3's segment filled early, after which its drain was
largely off, so no run here exercised sustained drainage through a rain-off under the production rule. Prereg
§8 C3 replaces the rule (pond-only drain, rejection ladder, soil extraction booked) and H5b exercises it.

## 5. What this teaches (corrected 2026-09-27)

1. **The W3 host contract holds on ParFlow at the G0 grid with the A3 skin.** Chunked restarts with the carried
   step reproduce the monolithic partition to 0.005 pp at 1.08× the cost (43 restarts, 8 s); per-chunk books close
   to ≤ 3.3e-3 m³ against 10.8 m³ of rain per chunk. The restart overhead the plan feared (§7: ≤ 3×) is not there
   at 1 m; what the 8 s are is not isolated. The 0.25 m onset cost seen in G0 is a solver cost, not a restart
   cost, and W4b's boxes are small.
2. **Kinematic pits plus the sidecar spill are the sump mechanism, and they work.** A zero-slope cell traps what
   reaches it (the pit holds 1.19× the edge loss: the edge's loss plus the infiltration the intercepted sheet flow
   would have fed downstream), a lined pit stops infiltrating, the network fills first, and the excess reaches the
   down-valley cell one chunk late with the total event runoff fraction within 0.05 pp of the featureless case
   (H3). The chunk length must come from the MEASURED inflow: 8 min here for a 5 cm rim at 2.7 m/d, against the
   10 min guessed — and, as H3b's 0.33 mm shows, from the inflow extrapolated to the coming chunk, not the last one.
3. **A per-cell top flux must not use `OverlandFlowPFB`.** ParFlow's `overlandsum` is filled only for the
   `OverlandFlow` BC type (deviation 1); the edge meter that gave G0 its 0.00–0.04 % books is lost under the PFB
   type. Rain stays the constant BC; drain and spill are EvapTrans sinks and sources in the 2 mm top cell, whose
   positive pressure is the pond — verified to remove exactly the requested volume. `evaptranssum` under variable
   dz is scaled by the nominal DZ per layer; corrected per layer it IS a meter of what was applied (to 1e-9 here),
   not of where the water came from.
4. **The dry-clay kernel handoff is cheap and stable on the ParFlow side.** Two days of a full channel feeding
   wilting-point clay through 11 kernel cells: 96 chunks, no retry, 20 s, books to 0.05 %, no over-saturation, the
   kernel wetting from −150 m to −0.7 m. The interface risk the review anticipated is NOT ParFlow choking on a
   saturating source at depth. It is the far-field slaving: the sub-model's bulb at day 2 reads +0.25 m at the
   wall, +0.05 m at 0.5 m, −0.06 m at 0.7 m, **−71 m at 0.88 m**, and −0.73 m at its 1 m boundary — wetted from
   both ends, with a dry ring between the wall-fed front and the host-fed boundary, and 20 % of the wall intake
   re-entering through the far side. The host's kernel-cell MEAN pressure (the wall water spread over 5.7 m³ of
   soil) is wetter than the true soil at 1 m from a wall whose front has only reached 0.85 m — and which mean
   (−0.72 unweighted, −0.92 thickness-weighted) is itself an unregistered choice. Whether that makes the coupled
   intake too low or too high against the resolved references is V2/V3's question (W4b), with the sampling rule,
   the ring beyond ρ and R_out > ρ as pre-registered sensitivities and I_far / I_wall as the standing diagnostic
   (plan §3.3), plus the proposed-vs-accepted exchange gap once the network caps the flux.
5. **An EvapTrans sink is unconditional.** Over-drawing a sump drives its 2 mm top cell to −1e6 m and pulls the
   neighbours' top cells down; the specific-storage term Ss V Δ(pS) absorbs the shortfall so the solver does not
   fail and the books still close over pairs of chunks. A drain that asks for more than the pond present is
   therefore a booking error the ledger cannot see — hence the pond-only drain with the rejection ladder (prereg
   §8 C3) and the top-cell pressure as a per-chunk column.
6. **Two predictions were wrong by ~2×**, both from the same habit of copying a number from a different
   construction: the pit's pond (streamtube length) and the channel's day-1 intake (V7 had no wall head). The
   criteria held because they were written as ratios and bounds, not as the predicted values.
7. **From the review.** A bound is what the pre-registration says, not what the driver computes; a symptom with a
   tidy physical story (the 48 mL) still needs the mechanism reproduced before it is written down; a mock host
   that is safer than the real one proves nothing about the real one; and every quantity the coupler and the host
   share (the clock, the removed volume, the forcing) needs an assertion, not an assumption.

## 6. Consequence for the plan (2026-09-27)

- **W4a CLOSED 2026-09-28 as a scoped host/sump mechanics gate.** H0, H1, H2, H4 PASS on every registered
  criterion; H3 fails the pond bound (3.7 mm) and H3b fails the return criterion under a forcing that was not
  the registered storm; H3c met eight of nine (the literal pond bound by 25 µm); H3d (the chunk rule with a 5 %
  margin) meets all nine including §4's five as written; H5b meets all five (no severe collapse under the
  pond-only drain through two rain-offs). Codex's confirmation review (§9) recommends closing the gate on that
  scope and Arik accepted. What the gate does NOT establish carries into W4b as prerequisites: the far-field
  sampling rule and state feedback (H4), the finite-volume exchange consistency once the network caps the
  sub-model flux, a local flux balance for drain provenance before the liner is dropped, matched
  featureless controls on each represented run's chunk schedule before small feature effects are read, and
  the literal pond diagnostic with the 5 % margin's adequacy at 0.25 m treated as a prediction.
- **The ParFlow host adapter is the W4b vehicle**: `ParFlowHost` + `Coupler(spill_to, d_s, adaptive_ratio,
  switch_times, drain_policy)` on the 3 × 4 m reference boxes at DX 0.25 m (plan §5: V2, V2b, V3, V4, V5, V8), with
  the retry ladder, the rejection ladder, the dry-out counter, the top-cell pressure, the corrected applied-source
  check and the far-field share as standing diagnostics.
- **W4b pre-registration items** (not started): the far-field sampling rule (weights and location: kernel cells vs
  a ring beyond ρ; R_out = ρ vs 2ρ) with a selection criterion and a held-out check, declared before V2/V3; the
  proposed-vs-accepted exchange gap carried per segment and a finite-volume coupling check; N set for a first
  cell ≤ 2 mm; the liner in dense mode dropped per plan §9.1; every reference box's own registered tolerance (§5).
- Plan §3.4: the drain rule amended (rev. 3.2): pond-only drain + rejection ladder; the chunk rule on the
  extrapolated inflow. Plan §3.7 addenda: `OverlandFlowPFB` verified but NOT usable with the `overlandsum`
  meter; `evaptranssum` is a meter only after the per-layer correction (rev. 3.1 note amended).

## 7. Codex review (2026-09-26) — findings → what was checked → resolution

Every number below was recomputed from the archived outputs on 2026-09-27 without a new ParFlow run
(`~/parflow-runs/w4a/`, the chunk rows in each `.npz`, the ParFlow source at `~/parflow/src`).

| # | Finding | Checked | Resolution |
|---|---|---|---|
| 1 | H3's registered pond bound was 65 mm, not 68.5; the miss is 3.7 mm; H3b passes the amended bound but is 0.33 mm over the original; both `pass_` false | prereg §4 at `86cfc3f` and today; `H3.json`, `H3b.json` | Conceded in full. §1, §4 rescored; the driver's bound is the registered one; deviation 2 annotated; H3c registered on §4's literal bound (prereg §8.2). |
| 2 | Two simulation clocks: the host rounds dt to 1e-6 d, the coupler keeps the float → false capture ± and the 48 mL return | replayed H3b's archived ponds and increments through the coupler: return 4.813584690732675e-5 m³ exactly, 40 overflow chunks, 29 negative-inflow chunks (−3.05e-5 m³); with one clock 0 and −1.9e-17; ledgers differ by 0.00103 m³, end times 0.900030 vs 0.900028 d | Conceded; the record's explanation of the return withdrawn. C1: the host quantizes the one chunk length before anything advances; interface assertions every chunk; tests with a quantizing mock. |
| 3 | H3b is not a controlled comparison with H1: the storm-crossing chunk held rain 8.03 min past the switch, 314.898 vs 312 m³ | chunk 99 of the host rows: 0.599979 → 0.605575 d, base rain 0.5; Σ rain 314.899 (host) / 314.898 (coupler) | Conceded. C2: chunks snapped to forcing switches; forcing exactness a criterion of H3c/H5b. |
| 4 | H5 shows a failure mechanism, not a safe production drain: requested removal booked unconditionally; MockHost caps at the pond; zeroing Q̂ is not a recovery rule; the Ss formula omits saturation | `parflow_host.py` (`removed = max(−top, 0)·dt·area`), `host.py` (`min(req, pond)`), `nl_function_eval.c:471` (`ss·vol·z_mult·(p·s·ρ − p_old·s_old·ρ_old)`) | Conceded. C3: pond-only drain, spill after the drain, rejection ladder with restore, soil extraction booked; C4: Ss V Δ(pS) as a ledger column; H5b registered (prereg §8.3) and passed (§8). Codex's −0.004776 m³ over all H5 chunks reproduced from the saved fields. |
| 5 | H4 passes its handoff test; the far-field influx ≈ 0.35 m³ is state feedback, not a leak; H4 has no network cap; the sampling is unweighted over unequal layers (−0.7216 vs −0.9190 m), the band is 0.515 m, the first cell 2.047 mm; freeze the rule and a selection criterion before W4b | final H4 field: unweighted −0.72155, weighted −0.91903 m; band 0.514985 m (12 layers, 0.173 → 0.002 m); `first_cell_mm` 2.0474; series[-1] is the last chunk's start (−0.7309) | Conceded. §2/§4 corrected; the sampling rule, the exchange gap and N ≤ 2 mm are W4b pre-registration items (§6). |
| 6 | A missing `overlandsum` reads as zero; H1 can pass without a finite H0 overhead; the per-layer EvapTrans correction works; §2 still described the void construction | `read_frame` / `run_chunk`; per-layer corrected sums: H3 −0.108000, H3b −0.107994, H4 +1.736486, H5 −0.729866 m³ = the requests to 1e-9; 484 of 484 accepted chunks have the meter | Conceded. C4: required meters raise; the corrected applied volume is checked every chunk; H1 requires H0; §2 rewritten. |
| 7 | H2's ratio is not "84 % capture"; the fraction comparison is not a hydrograph comparison; runtime causality overstated; H1 max residual 0.002001; H5 range −1.1675e7 … −129.93 m; H4 end mean; 2.047 mm; deviation timestamps; the code list | H2 balance closes exactly (2.5812 + 0.4591 + 0.0062 + 0.0161 = 3.0627); H1 max 0.002001, H2 0.002936, H3 0.001646, H3b 0.003226 m³; H5 dry cells −1.1675e7 … −129.93 m; git: `65dedfb` 18:41:03 / H1 18:42:48, `009d50f` 18:51:27 / H3b 18:52:22 | Conceded on every item; corrected in place with the originals noted; H3c carries a cumulative-runoff comparison. |

Checks Codex performed that this record relies on: all 484 accepted chunk logs of H1/H2/H3/H3b/H4/H5 pass
`phase_complete`; H0's fractions recomputed from its outputs; the targeted host/sidecar suite (16 tests) green.

## 8. Confirmation runs H3c, H3d, H5b (prereg §8; run 2026-09-27 11:32–11:40 after commits `4b93732` and `ccbc576`)

All three on this Mac, serial, from the same construction (§2 with C1–C4: one clock, the schedule snapped to
the rain switches, the chunk rule on the extrapolated inflow, the pond-only drain with the rejection ladder
armed, the corrected ledger). Directories `~/parflow-runs/w4a/H3c/`, `H3d/`, `H5b/`; every chunk's row, the
coupler ledger and the network inflow series in the `.npz`.

### H3c — the spill gate re-run as registered (prereg §8.2): eight of nine; the pond bound missed by 25 µm

| # | criterion | registered | result |
|---|---|---|---|
| 1 | full ledger residual | ≤ 1 % of rain | −3.5e-5 |
| 2 | network holds V_max | to 1 % | 0.1080 m³ = V_max to 1e-9 |
| 3 | pond peak | ≤ d_s + 0.3 d_s = 0.065 m | **0.065025 m** — 25 µm over, at chunk 25 (t = 0.172 d, the rising limb), cell i = 5 |
| 4 | f_edge vs H1 | ≤ 1.0 pp | 0.394145 vs 0.393101: +0.104 pp |
| 5 | return | 0 exactly | 0 |
| 6 | rain | 312.000 ± 1e-6 m³ | 312.000 (−6e-14) |
| 7 | cumulative edge runoff vs H1 at every H1 chunk end | max \|ΔV\| ≤ 0.5 m³ | **0.324 m³**: minimum −0.247 at t = 0.124 d, zero crossing at 0.50 d, final +0.324 |
| 8 | host and coupler ledgers | \|Δresid\| ≤ 1e-9 × rain; equal end times | 4e-14 m³; 0.9 = 0.9 d |
| 9 | the policy | no accepted trip; soil extraction 0 | 0 rejections, 0 trips, 0 m³ |

Reported: 116 chunks (100 in the storm, median 8.25 min; the 2.77-min minimum is the chunk clipped at the
switch — a chunk ends at 0.6 d exactly), 0 retried, 0 dry-outs, minimum sump top pressure +2.7 mm (never dry),
largest chunk residual 0.0023 m³, resid_ss −1.3e-4 of rain, 55 s. Rates on H1's chunks: peak 257.7 vs H1's
256.9 m³/d in the same chunk (28); the largest difference, 11.2 m³/d, is the first recession chunk
(0.600–0.621 d: 0.491 vs 0.252 m³ — below). Predictions: chunks 115–130 ✓, rejections 0 ✓, ledger gap ✓, wall ✓;
pond 0.060–0.065 ✗ (25 µm over); Δf +0.02 to +0.08 pp ✗ (+0.104); ΔV minimum −0.20 to −0.35 m³ ✓ in size but at
t = 0.124 d, not near the end of the storm ✗; final ΔV +0.10 to +0.20 ✗ (+0.324).

The miss: over chunks 21–27 the excess above the rim reads 14.94, 14.99, 14.98, 14.92, **15.03**, 14.99, 14.99 mm
against the rule's 15.00 — the coming chunk's inflow (2.323 m/d at chunk 25) ran 0.17 % above the extrapolated
estimate (2.319). A first-order predictor of a concave rise holds the target to ±0.7 %; a literal bound needs a
margin in the rule. Prereg §8.2's decision rule ("fix, register H3d") applied: §8.4 registered a 5 % margin
(C2′) before H3d ran.

### H3d — H3c with the 5 % chunk-rule margin (prereg §8.4): PASS on all nine

| # | criterion | registered | result |
|---|---|---|---|
| 1 | full ledger residual | ≤ 1 % of rain | −2.2e-5 |
| 2 | network holds V_max | to 1 % | 0.1080 = V_max to 1e-9 |
| 3 | pond peak | ≤ 0.065 m | **0.064304 m** at chunk 32 (t = 0.213 d) — predicted 0.0643 ± 0.0002 ✓; no chunk above 15.0 mm, 31 of 120 above 14.3 |
| 4 | f_edge vs H1 | ≤ 1.0 pp | 0.393750 vs 0.393101: +0.065 pp |
| 5 | return | 0 exactly | 0 |
| 6 | rain | 312.000 ± 1e-6 | 312.000 (0.0) |
| 7 | cumulative vs H1 | ≤ 0.5 m³ | **0.247 m³**: minimum −0.247 at 0.124 d, final +0.200 |
| 8 | ledgers | ≤ 1e-9 × rain; equal ends | 1e-14 m³; 0.9 = 0.9 |
| 9 | the policy | no trip; soil 0 | 0 / 0 / 0 |

Reported: 120 chunks (104 in the storm, median 7.86 min), 0 retried, 0 dry-outs, min top pressure +2.7 mm,
largest chunk residual 0.0035 m³, resid_ss −1.2e-4 of rain, 55 s; rates: peak 257.9 vs 256.9 m³/d, same chunk;
largest difference 7.7 m³/d in the first recession chunk (0.350 vs 0.252 m³). Predictions: pond ✓, return ✓,
rain ✓, chunks 120–125 ✓ (120), rejections ✓, wall ✓; **f_edge within 0.02 pp of H3c's ✗** (+0.065 vs +0.104);
**final ΔV within 0.02 m³ of H3c's ✗** (+0.200 vs +0.324).

**The schedule sensitivity behind those two misses (a finding, not a criterion).** Cumulative edge runoff minus
H1's, in m³, at fixed times, for the three spill runs (H3: fixed 10-min chunks, β = 1; H3c; H3d):

| t [d] | 0.05 | 0.10 | 0.124 | 0.20 | 0.30 | 0.40 | 0.50 | 0.58 | **0.60** | **0.621** | 0.65 | 0.90 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| H3 | −0.005 | −0.258 | −0.258 | −0.216 | −0.135 | −0.065 | +0.005 | +0.062 | +0.076 | +0.152 | +0.152 | +0.152 |
| H3c | −0.005 | −0.253 | −0.248 | −0.213 | −0.133 | −0.062 | +0.007 | +0.064 | +0.082 | +0.320 | +0.324 | +0.324 |
| H3d | −0.005 | −0.253 | −0.248 | −0.207 | −0.124 | −0.055 | +0.015 | +0.072 | +0.094 | +0.191 | +0.200 | +0.200 |

Through the whole storm the three agree within 0.02 m³: the pit takes its 0.25 m³ early (the network's 0.108
plus the ponds plus one chunk of spill lag: the minimum at 0.124 d), and the liner's 3 m² and the spill's
concentrated delivery bring the curve back through zero at 0.50 d. Most of the spread between the runs
develops around rain-off: within the FIRST H1 REFERENCE INTERVAL after it (0.600–0.621 d, which spans several
host chunks — H3c's first recession chunk ends at 0.6056 d and its next one still discharges 0.015 m³, H3d's
0.041 m³) the three deliver +0.076, +0.239 and +0.098 m³ over H1's 0.252, and no run discharges anything after
0.6214 d (the kinematic recession is over in 30 min). Under the same construction the rain-off interval thus
delivers 0.08–0.24 m³ more than the featureless case depending on the chunk schedule, with no monotone
dependence on the chunk length (10.0 / 8.25 / 7.86 min median). Mechanism not isolated. The spatial evidence
(confirmation review 2026-09-28, finding 2, reproduced): H3c's final runoff exceeds H3d's by 0.123 m³ while
their spills differ by 0.002 m³; the balance is 0.119 m³ LESS soil water in H3c, spread over the whole domain —
0.060 m³ in the right half (opposite the sump), 0.054 m³ in rows 0–17 (upstream of the sump), 0.006 in the sump
rows, 0.060 in rows 21–39. A difference distributed like that is the host's own temporal discretization and
restart schedule (116 vs 120 chunks with different step sequences), not only the local spill lag or the
concentrated spill stream downstream — those remain candidates for the part near the sump. H3 also differs
from H3c/H3d in drain rule (β = 1), nominal schedule and forcing (312.011 m³), so the three-way comparison is
not a chunk-length convergence study. Consequence: ±0.05 pp / ±0.12 m³ is a DESCRIPTIVE scale of this
realization set, not a transferable error bound for other storms, grids or layouts; the storm-time delivery
is robust to 0.02 m³ here. Before W4b/W5 interpret any feature effect of that size, they register matched
featureless controls driven with each represented run's exact chunk schedule, plus a refinement check around
rain-off (plan §7 spill-lag row; W4b prereg).

### H5b — the production drain through two pulses and two rain-offs (prereg §8.3): PASS on all five

| # | criterion | registered | result |
|---|---|---|---|
| 1 | no accepted chunk with a sump top cell below −10 m | trips 0; min top pressure > −10 m | 0 trips; **−0.082 m** minimum over accepted chunks |
| 2 | soil extraction | 0 | 0 |
| 3 | physical ledger residual | ≤ 1 % of rain | −6.3e-5 |
| 4 | rain | 312.000 ± 1e-6 | 312.000 (−6e-14) |
| 5 | ledgers | ≤ 1e-9 × rain; equal ends | 2e-11 m³ (6e-14 of rain); 1.1 = 1.1 d |

Reported against the predictions: **rejections 0 ✓** — the pond-only drain never over-drew through either
rain-off; dry-out counts **6 ✗ against "≤ 3"** as cell-counts, 2 events: chunk 48 (t = 0.306 d) and chunk 112
(t = 0.806 d), the second 30-min chunk after each rain-off, all three cells, top cells at −2.2 / −2.1 cm with
the pond exactly consumed — the benign case, 2 orders of magnitude from the −10 m trip and the −1e6 m
collapse of H5; pond peak 15.03 mm ✓ (predicted ≤ 20 mm; no spill, the 50 mm rim never approached; the
0.3 d_s excess of the un-margined rule C2 shows again as 15.03 vs 15.00); network never full ✓; Q_outlet
2.987 m³ ✓ (predicted 2.5–3.5; network inflow 2.989, 0.0017 m³ left in the segment at the end); 127 chunks
(predicted ≈ 140; the 1.51-min minimum is the clip at the 0.3 d switch), 0 retried, largest chunk residual
0.0026 m³, resid_ss −1.6e-4 of rain, 64 s (predicted 90). f_edge 0.371 under the two-pulse forcing has no
registered comparison. H5b ran before the margin C2′ existed; the margin does not touch its criteria (prereg
§8.4). The 6 cell-counts are the dry-out counter doing what it was built for: flagging exact consumption, which
the top-cell pressure column then shows to be harmless.

What H5b does and does not establish (confirmation review 2026-09-28, finding 1; §9). The ledger term this
record's first version called "soil extraction" increments only when the LAST rung of the ladder still trips,
as the requested drain beyond the starting pond; for the pond-only drain it is zero by construction and it
stays zero for any soil contribution that trips nothing. It is now named `over_pond_on_trip` and is a policy
diagnostic. It is not a water-origin meter: at the two dry-out chunks the sump's top cells desaturated by
13.4 and 12.0 mL (from the saturation fields; prescribed drains 0.570 and 1.272 L, equal to the starting
ponds) — 25.4 mL of soil water left those cells while the counter read zero, and whether it went to the sink
or through the cells' other faces is not resolved by these outputs. The registered PASS stands as: **no
severe pressure collapse under the pond-only drain in the lined, 1 m loam, two-pulse test**; the −10 m trip is
a collapse detector, not a provenance test. A claim that the drain takes surface water only needs a local
flux balance or a counterfactual separating drainage from redistribution — required before W4b drops the
liner in dense mode, where the sink competes with infiltration.

### What §8 establishes

- **The spill gate passes as written** (H3d): with one clock, the schedule snapped to the rain switch and a 5 %
  margin on the extrapolated chunk rule, the sump pond stays under the rim + 0.3 d_s, the return is exactly
  zero, the forcing is exact, the network holds V_max, and the total runoff fraction is within 0.07 pp of the
  featureless case with the cumulative curve never more than 0.25 m³ away from it. The host and coupler
  ledgers agree to 1e-14 m³ — an interface-accounting check; the PHYSICAL residual is the separate 2.2e-5 of
  rain (0.007 m³) reported above. The three spill runs agree within 0.02 m³ through the storm. The 5 % margin
  was selected from H3c and confirmed by H3d at 1 m; the rule has no rejection for a pond-bound violation, its
  predictor differences chunk-average rates of unequal duration, and the minimum-duration floor can exceed the
  adaptive cap at high inflow — its adequacy at 0.25 m is a prediction, so W4b keeps the literal pond
  diagnostic in every case and defines a violation policy if enforcement is ever needed (§9, finding 3).
- **No severe pressure collapse under the pond-only drain through rain-off** (H5b, lined 1 m loam, two pulses):
  3.0 m³ through a free-outfall segment without a trip or a rejection; the only dry-outs are exact
  consumptions at −2 cm. Not established: that the drain took surface water only (25 mL of top-cell soil water
  moved at those chunks; §9, finding 1).
- **Two prediction misses are the same finding**: the represented case's extra delivery around rain-off is
  schedule-sensitive at the 0.1 m³ level and the host's own discretization is in it (table and spatial balance
  above); a descriptive scale, carried as an uncertainty, with matched featureless controls registered before
  W4b/W5 read effects of that size.
- **Cost:** 55 s for 120 chunks (H3d), 64 s for 127 (H5b) — the confirmation runs are cheaper than the plan's
  W4a budget by an order of magnitude.

## 9. Codex confirmation review (2026-09-28, `validation/sanity/W4a_confirmation_review__2026-09-28.md`) — findings → resolutions

Codex's recommendation: accept W4a as a scoped host/sump mechanics gate; H3d nine of nine, H5b five of five as
registered, H3c's 25 µm miss preserved; the 5 % margin a declared implementation change, not a relaxed
threshold. Independently checked by Codex: all 363 new accepted chunk logs pass `phase_complete`; every final
field present; each chunk's initial pressure bit-identical to the previous final pressure; saved minima and
overland volumes equal the PFB fields; corrected EvapTrans volumes equal the requests to < 9e-18 m³ per chunk;
host and coupler times coincide at every boundary; all network inflows non-negative; the interface gaps
4.1e-14 / 1.1e-14 / 2.0e-11 m³ reproduce (interface accounting, not the physical residual). Every number in
the findings below was reproduced here on 2026-09-28 from the archives before being accepted.

| # | Finding | Reproduced | Resolution |
|---|---|---|---|
| 1 | `soil_extraction = 0` is a policy diagnostic (requested drain beyond the starting pond on an accepted trip; zero by construction for the pond-only drain), not a water-origin meter: at H5b's dry-out chunks the sump top cells lost 13.4 + 12.0 mL of soil water while it read zero | yes, from the saturation fields (drains 0.570 / 1.272 L = the starting ponds) | Counter renamed `over_pond_on_trip` and defined as such in the coupler; H5b's conclusion narrowed in §8 to "no severe pressure collapse under the pond-only drain in the lined 1 m loam two-pulse test"; a local flux balance is a W4b prerequisite before the liner is dropped. The archived JSONs keep the old key. |
| 2 | The schedule sensitivity is real but its mechanism and bound are unestablished: H3c − H3d = +0.123 m³ runoff, +0.002 spill, −0.119 m³ soil water spread over the whole domain (−0.060 right half, −0.054 rows 0–17); the timing language ("entire spread in the first chunk", "identical tails") too literal (H3c's next chunk discharges 0.015 m³, H3d's 0.041); ±0.05 pp is a descriptive scale; H3 differs in drain rule/schedule/forcing | yes (all four numbers and the chunk ends) | §8 paragraph rewritten: host temporal discretization / restart schedule added as a candidate with the spatial balance; timing narrowed to the H1 reference interval; the figures labelled descriptive; matched featureless controls on each represented run's exact chunk schedule plus a rain-off refinement check registered as a W4b/W5 prerequisite (plan §7). |
| 3 | The 5 % margin is validated at 1 m, not a general enforcement: no rejection for a pond-bound violation; the predictor differences chunk-average rates of unequal duration (switch-clipped chunks); the minimum-duration floor can exceed the cap | code reading (`chunk_length`) | Stated in §8 and plan §3.4; W4b keeps the literal pond diagnostic in every case, treats the margin's adequacy at 0.25 m as a prediction, and defines a violation policy if enforcement is ever needed. |
| 4 | Rejected runs overwrite their source input (`src<k>.pfb` shared by `c0002a0` and `c0002r1a0`) | yes (code reading; the toy test's files) | Source inputs named `src<k>r<n>.pfb` per rejection; each row records `source_file`; the toy rejection test asserts both files exist. H3c/H3d/H5b had no rejections. |
| 5 | Event snapping assumes switches on the host quantum (a switch at 0.0250004 d would be crossed by nearest rounding) | yes (code reading) | `Coupler` refuses `switch_times` and `t_end` that are not on the host clock (ValueError) — a documented precondition, tested; all registered switches (0.3, 0.5, 0.6, 0.8) and end times satisfy it. |

Scope carried to W4b unchanged from Codex's list: the far-field sampling rule and state feedback (H4), the
finite-network availability cap after the radial state has advanced, the proposed-vs-accepted exchange
discrepancy as a prerequisite to reading W4b's two-storm validation. No repeat of H0/H1/H2/H4 indicated.
Codex's suite run: 26 tests including both native integration tests; this repo's suites after the fixes:
network 104 + 1 xfail, cases 201.

**Gate call (Arik, 2026-09-28): W4a CLOSED as a scoped host/sump mechanics gate**; next package = the W4b
pre-registration.
