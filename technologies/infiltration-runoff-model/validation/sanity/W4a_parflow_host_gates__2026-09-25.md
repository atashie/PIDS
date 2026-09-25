# W4a — ParFlow host adapter, sump capture / spill, dry-clay kernel handoff — RECORD (2026-09-25; RUNNING: H0 landed, H1–H5 in progress)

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
| H1 chunk equivalence + overhead | \|Δf\| ≤ 0.5 pp vs H0 both meters; books ≤ 1 %; wall-clock ≤ 3× H0; ≤ 5 % chunks retried | pending | — |
| H2 sump capture | books ≤ 1 %; edge-loss ratio ∈ [0.7, 1.1]; pond ≥ 0.5 m³ | pending | — |
| H3 spill delivery | ledger resid ≤ 1 % of rain; network holds V_max to 1 %; pond ≤ d_s + 0.3 d_s + one chunk's rain; \|Δf_edge\| ≤ 1.0 pp vs H1; return = 0 | pending | — |
| H4 dry-clay kernel handoff | every chunk completes, ≤ 10 % retried; host resid ≤ 1 % of the source; kernel pressure rises monotonically and day-2 exchange < day-1; far-field share and closure reported; no kernel cell > +0.1 m | pending | — |
| H5 over-draw (informative) | reported: dry-outs, sump-column ΔS, resid, stalls | pending | — |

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

## 4. H1–H5 — (appended as they land)

## 5. What this teaches — (after the gates)

## 6. Consequence for the plan — (after the gates)
