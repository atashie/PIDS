# W4a — ParFlow host adapter, sump capture / spill round trip, dry-clay kernel handoff — PRE-REGISTRATION (2026-09-25)

**Parent:** represented-network plan rev. 3 with the 2026-09-25 amendments (§3.1 kinematic routing, §3.4 sidecar
spill, §3.5 vertical placement, §6 W5 by mode) — Arik's decisions of 2026-09-25 after the G0 gate and the Codex
review. **Status:** REGISTERED before any run; committed before the first run (repo rule). **Runs on:** this Mac,
native ParFlow v3.15.0, serial (1 m grids run in minutes). **Builder / adapter:**
`network/pids_network/sidecar/parflow_host.py` (new). **Driver:** `parflow/cases/w4a_host_gates.py` (new).
**Record:** `validation/sanity/W4a_parflow_host_gates__2026-09-25.md`. **Reviewer:** Codex on the record.

## 1. Questions

1. Does the sidecar's host contract (`MockHost`, W3) hold on ParFlow at the G0 grid WITH the A3 skin — chunked
   restarts reproduce the monolithic partition, at a bounded overhead?
2. Do kinematic pit sumps capture what reaches them, and does the sidecar spill rule (plan §3.4 as amended)
   deliver a full sump's excess downstream with the books closed? (The two checks Arik chose with routing option A.)
3. Does a kernel source from the W2 wall sub-model into wilting-point clay run in ParFlow — the sub-model → host
   handoff the interface review named as the first thing to test — with the retry ladder, closed books and the
   far-field feedback visible?
4. What does ParFlow do when a sump drain over-draws (the plan §3.4 risk)?

## 2. Construction (fixed before running)

| Item | Value | Why |
|---|---|---|
| Host | the G0 quarter-acre: 26 × 40 m tilted-V, NX = NY = 26/40 (DX = 1 m), NZ = 24, H = 3 m, **A3 skin** (`g0_profiles.dz_profile("A3")`), channel line XC = 13 m (a cell face), cross-slopes ∓0.05, down-valley 0.02 toward the y = W edge, Manning 0.05 s m^-1/3, every subsurface face no-flow (`PF_NOGW` construction), `OverlandFlow` top BC, no terrain-following grid (as G0) | the validated partition host, sparse mode |
| Solver | Richards, analytic Jacobian, `ResidualTol` 1e-6, EtaConstant 1e-3, PFMG, Krylov 20 / restart 2, `MaxConvergenceFailures` 3, `PrintOverlandSum` | G0's registered settings |
| Timing | `TimingInfo.BaseUnit` 1e-6 d (every time value rounded to it; W3 keys convention); each chunk one ParFlow run restarted from the previous chunk's final pressure (`ICPressure PFBFile`), `TimeStep.InitialStep` = the previous chunk's last ACCEPTED step (`pf_logs.accepted` / `last_dt`), `MaxStep` = the chunk length; one dump per chunk | plan §3.7, rev. 3 carry-over |
| Chunk length Δt_h | 1/48 d (30 min) unless the sump rule says less; H2/H3/H5 use 1/144 d (10 min) during the storm (plan §3.4: Δt_h · q_in,max / d_s ≲ 0.3 with q_in ≈ 1.5 m/d at the registered sump) and 1/48 d in recession | the registered chunk rule |
| Storm (H0–H3, H5) | loam_ref: 0.5 m/d × 0.6 d + 0.3 d recession (G0's loam A3 counted realization: f_edge 0.3931 / f_ident 0.3931, books 0.00 %) | the cheapest runoff-producing G0 cell (2 min monolithic) |
| Sump (H2, H3, H5) | three cells ON CONTOUR on the left plane, row j = 19 (y 19–20 m), i = 5, 6, 7 (x 5–8 m): `TopoSlopesX/Y` = 0 there (2-D PFB slope fields; a zero-slope cell releases nothing under cell-centred `OverlandFlow` — W3 keys record §3, "open right" case), Manning 1.0 s m^-1/3 on the sump cells (plan §3.4), liner = `FBz` 1e-6 in cell k = NZ−2 of the sump columns (blocks the face below the 2 mm top cell; W3 keys record: the multiplier in cell k scales the k|k+1 face), rim d_s = 0.05 m (the sidecar's threshold; the host is not carved, so the pond is bounded by the spill rule, not by topography) | a PIDS channel intercepting sheet flow on contour; contributing streamtube ≈ 6 cells → q_in ≈ 1.5 m/d per sump cell |
| Spill rule (H3) | at each chunk boundary, pond above the rim in a sump cell → moved to its down-valley neighbour (j + 1, i) as a positive top flux over the next chunk, and removed from the sump by an equal negative top flux over the same chunk (net: the sump sees rain − drain − spill; the neighbour rain + spill); one-chunk lag | plan §3.4 as amended |
| Network (H3) | one channel segment under the three sump cells: L = 3 m, w = 0.3, D = 0.3, n_f = 0.4, K_f = 864 m/d, V_max = 0.108 m³, outlet BLOCKED (so the sump must fill and spill); drain per the W3 coupler (pond/Δt + Q̂_in, capped at the network's remaining capacity) | the W3 two-cell round trip on ParFlow |
| Kernel channel (H4) | clay_ref host (ParFlow clay: θr 0.098, θs 0.459, α 1.5, n 1.25, Ks 0.148; h_s = 0), ψᵢ = −150 m, NO rain, 2 simulated days in 96 chunks of 1/48 d; one channel segment on the same footprint, D = 0.5 m, w = 0.3 m, kept FULL (wall head = half submergence = 0.25 m, wetted fraction 1); sub-model `RadialRichards` cylindrical, r_eq = (2D + w)/2π = 0.207 m, R_out = ρ = max(DX, 2 r_eq) = 1 m, **N = 160** (first cell ≤ 2 mm — G0's skin finding applied to the wall, interface review 2026-09-25; W2 ran N = 48 at r_w = 0.05 m), far field = Dirichlet at the mean pressure of the kernel cells over the channel-depth layers at the chunk start; kernel cells = centres within ρ of the centreline (11 cells: (19, 4..8), (18, 5..7), (20, 5..7)), uniform weights; **vertical placement** (plan §3.5 amendment): the exchange is spread uniformly over the layers whose centres lie in the wetted depth 0–0.5 m (thickness-weighted = one EvapTrans value [1/d] for the band), delivered by `Solver.EvapTransFile` per chunk | the handoff test; plan §3.3/§3.5/§3.6 |
| Retry ladder per chunk | attempt 1: carried step; a chunk whose phase is not complete (`pf_logs.phase_complete`: table time AND a successful final solve) is retried in a NEW directory: 2: restart step ÷ 4; 3: `ResidualTol` 1e-5; 4: `MaxConvergenceFailures` 9. The accepted attempt and its rung are recorded per chunk; a run with > 5 % of chunks beyond attempt 1, or any chunk failing all four, is reported as such | G0 §6.5/§6.8: the per-chunk ladder the sidecar needs |

## 3. What is built (TDD; tests green without ParFlow, integration tests skipped without `PARFLOW_DIR`)

- `parflow_host.py`: `build_host_run(...)` (the construction above as a function, from the G0 deck's keys),
  `ParFlowHost` implementing the W3 host contract — `run_chunk(dt, top_flux, sub_source)` with top_flux [m/d, +
  into the surface] written as an `OverlandFlowPFB` field (ParFlow sign: negative = into the domain), sub_source
  [m³/d per column] written as an `EvapTransFile` field over the registered layer band; `pond`, `removed`
  (= requested drain × Δt × A; the identity below tells whether ParFlow delivered it), `inflow`, `psi_kernel(cells)`
  (mean over the band layers), `storage()` (θ = porosity × saturation, per-layer thickness), `pond_volume()`,
  `runoff_out` (Σ `overlandsum`), `subsurf_out` (0, closed faces), `source_total`; the retry ladder; a per-chunk
  ledger row `net_top_in + source_in − ΔS − ΔPond − overland_out = resid` and the `dry_out` counter (a sump cell
  whose top pressure ends a chunk ≤ 0 while its drain was on).
- `Coupler`: optional sidecar spill (`spill_to`, `d_s`) as registered above; the MockHost keeps its own overtop
  for the W3 tests; a MockHost test shows spill = overtop up to the one-chunk lag.
- `w4a_host_gates.py`: runs H0–H5 below, writes one npz + JSON per gate under `~/parflow-runs/w4a/`, prints the
  registered numbers.

## 4. Gates (criteria fixed here; every number reported whether or not it passes)

| Gate | Run | Criteria | Registered prediction |
|---|---|---|---|
| **H0 builder equivalence** | the construction, monolithic, two phases exactly as the G0 deck (storm dump 0.03 d / MaxStep 0.03, recession dump 0.015 / MaxStep 0.015, InitialStep dump/5) | f_edge and f_ident within **0.05 pp** of G0's loam A3 (0.3931 / 0.3931); books ≤ 0.1 % | ≤ 0.02 pp (only the base unit differs) |
| **H1 chunk equivalence + overhead** | same, through `ParFlowHost` in 43 chunks of 1/48 d + 1 short one, rain as the top flux, no sump, no source | \|Δf_edge\| and \|Δf_ident\| ≤ **0.5 pp** vs H0; books ≤ 1 %; wall-clock ≤ **3×** H0 (same machine, same hour, both serial); ≤ 5 % of chunks beyond ladder attempt 1 | ≤ 0.3 pp; 1.3–2.5× (W3 measured 1.20× at 9 chunks without the skin) |
| **H2 sump capture** | H1 + the three-cell pit, liner and roughness, NO drain, NO spill | books ≤ 1 %; edge loss ratio = [V_edge(H1) − V_edge(H2)] / V_pond(H2) ∈ **[0.7, 1.1]** (the pit's pond is water the edge no longer gets; < 1 because less sheet flow passes the downstream cells); the pond ≥ 0.5 m³ | pond 0.8–1.5 m³ (≈ 1.5 m/d × 3 m² × 0.6 d minus what the storm's first minutes infiltrate upslope); ratio 0.85–1.0 |
| **H3 spill delivery** | H2 + the blocked-outlet segment, the coupler drain, the spill rule; Δt_h 1/144 d in the storm, 1/48 in recession | full ledger (host + network + pending) resid ≤ **1 %** of rain; the network holds V_max (0.108 m³) to 1 %; the sump pond never exceeds d_s + one chunk's inflow (≤ d_s + 0.3 d_s); **f_edge(H3) within 1.0 pp of f_edge(H1)** (everything but V_max and the liner's 3 m² of infiltration is delivered downstream, one chunk late); return (within-chunk network overflow) = 0 | \|Δf\| ≤ 0.3 pp; pond peak ≈ d_s + 0.1–0.3 d_s |
| **H4 dry-clay kernel handoff** | clay_ref, no rain, 2 d, the full channel + sub-model + kernel source | (a) every chunk completes on the ladder, ≤ 10 % beyond attempt 1; (b) host ledger \|resid\| ≤ **1 %** of source_total; (c) the mean kernel pressure rises monotonically (chunk to chunk, tolerance 0.01 m) and the exchange rate on day 2 is below day 1; (d) sub-model far-field share I_far/I_wall and per-chunk closure reported; (e) no kernel cell ends a chunk with pressure > 0.1 m (over-saturation backing the source up) | exchange 0.4–0.7 m³ on day 1 (V7: I(1 d) ≈ 0.15 m per m² of wall × 3.9 m²), 0.2–0.4 m³ on day 2; mean kernel ψ from −150 m to above −10 m by day 2; ≤ 5 % of chunks retried; (e) holds because the kernel cells' air-filled capacity (≈ 1.5 m³) exceeds the two-day intake |
| **H5 over-draw (informative, not blocking)** | H2 + a drain of 3 × (pond/Δt + Q̂_in) on the sump for the storm's first 20 chunks, no network | reported: dry-out count; ΔS of the sump columns per chunk; the identity's resid (if ParFlow limits an outward top flux at a dry surface the resid shows the shortfall); whether any chunk stalls on the ladder | the liner leaves only the 2 mm top cell to pull from: either the chunk stalls (top-cell pressure collapses) or ParFlow limits the flux; the production cap (drain ≤ pond/Δt + Q̂_in, Q̂ zeroed after a dry-out) stands unless H5 shows a cheaper safe rule |

**W4a PASS** = H0–H4 within their criteria. H1 failing on overhead alone (> 3×) is a cost finding (plan §7:
coarsen Δt_h), not a construction failure; H2/H3 failing reopens the routing decision (the registered fallback is
`OverlandDiffusive` + a perimeter berm + a reconstructed perimeter meter, W3 keys record §3.3); H4 failing on (a)
or (e) is the interface failure the review anticipated and is reported before any coupled rung runs.

## 5. Order, cost, stop rule

H0 → H1 → H2 → H3 → H4 → H5, serial, one at a time, each with its own directory under `~/parflow-runs/w4a/`.
Expected wall-clock: H0 ≈ 2–4 min, H1 ≈ 5–10, H2 ≈ 10, H3 ≈ 15–25 (130 chunks), H4 ≈ 20–40, H5 ≈ 10. Stop
and report if H1 exceeds 3× or any gate stalls on all four ladder rungs.

## 6. Not decided here

The dense-vs-sparse comparison (one patent-spacing design, one storm, a quarter acre both ways) is W5's first
pre-registered item, not W4a's. The coupled validation ladder V2–V5, V8 (W4b) is pre-registered after this record.

## 7. Deviations (logged as they happen, before the affected gate is evaluated)

1. **Surface deviations go through the top cell, not `OverlandFlowPFB` (2026-09-25 18:50, after H0 and 15 chunks of
   the first H1 attempt, before any H1 number was evaluated)** [corrected 2026-09-27, review finding 7: the prose
   time was wrong; the change is commit `65dedfb` at 18:41:03 and the relaunched H1 completed at 18:42:48 — the
   change preceded the affected runs]: under `OverlandFlowPFB` ParFlow writes the
   `overlandsum` file but never fills it (`overlandsum.c` sums outflow for the `OverlandFlow` BC type only): the
   H1 attempt's per-chunk identity residual equalled the runoff (4.42 m³ in chunk 8 against 0.0000 in the file),
   and the whole chain was stopped and its directories discarded. Mechanism now: the contract's top flux is split
   into its uniform part (rain → the constant `OverlandFlow` BC, meter intact) and its per-cell deviation (drain,
   spill → an `EvapTransFile` sink/source in the 2 mm top cell, whose positive pressure is the pond). Verified on
   the 4 × 4 toy before relaunch: base run books close to 3e-7 m³; a top-cell sink of 0.3 m³/d over 0.02 d removes
   exactly the requested 0.006 m³ (the identity closes with the requested volume) and lowers that cell's pond
   (0.0004 vs 0.0006 m). Second finding from the same toy: with variable dz ParFlow's `evaptranssum` output is
   scaled by the nominal DZ (0.125 m here: −0.375 m³ reported for −0.006 m³ applied, ratio 62.5 = 0.125/0.002),
   while the applied source uses the true cell volume — the ledger therefore books requested volumes and keeps
   `evaptranssum` as a raw diagnostic. H1 is now a purer test (no per-cell field at all: rain only), H2–H5
   unchanged in construction; the criteria of §4 are unchanged. Consequence for W3's key table: two addenda.

2. **H3b — the adaptive chunk rule (2026-09-25 19:05, after H3 landed and before H3b runs)** [corrected 2026-09-27,
   review finding 7: commit `009d50f` at 18:51:27, H3b completed at 18:52:22; and review finding 1: the "0.0685 m"
   below adds a chunk of rain to §4's bound, which reads d_s + 0.3 d_s = 0.065 m — H3's miss is 3.7 mm, and the
   bound this deviation registered for H3b is a wider one than §4's]**:** H3 met four of its
   five criteria (ledger 2.6e-5 of rain; network at V_max to 1e-9; return 0; f_edge +0.048 pp vs H1) and missed the
   pond bound by 0.2 mm: peak 0.0687 m against d_s + 0.3 d_s + one 10-min chunk's rain = 0.0685 m. The pond sat
   exactly one chunk's inflow above the rim (mean excess 0.0172 m over 73 chunks), as the spill rule implies; the
   miss is that the fixed 10-min chunk was sized in §2 for q_in ≈ 1.5 m/d while H2 measures a peak intake of
   2.68 m/d per sump cell (mean 1.70) — the registered rule Δt ≤ 0.3 d_s / q_in,max gives 8.1 min at that peak.
   Plan §3.4 (rev. 3, R3-2) already prescribes an ADAPTIVE chunk during storms; the coupler now implements it
   (`adaptive_ratio`: Δt ≤ ratio · d_s / max Q̂_in from the previous chunk's measured inflow; mock-host test) and
   H3b = H3 with `adaptive_ratio = 0.3`, everything else identical. Registered criteria for H3b: the five of H3 with
   the pond bound read as peak ≤ d_s + 0.3 d_s + the first chunk's inflow before any Q̂ exists (≤ 0.0685 m),
   plus: the minimum chunk taken is reported. H3 stays in the record as run (FAIL on the bound as literally
   registered; its lag and delivery numbers stand).

## 8. Post-review confirmation runs (registered 2026-09-27, committed before either run)

Context: the Codex review `validation/sanity/W4a_critical_review__2026-09-26.md` (seven findings, every one
reproduced from the archived outputs; record §7). W4a is OPEN on H3: the pond bound of §4 is 0.065 m and H3
missed it by 3.7 mm (the record's first version scored it against an unregistered 0.0685 m); H3b's 48 mL
"return" was an accounting artefact of two clocks (the host rounded the chunk to 1e-6 d, the coupler kept the
float) and its storm ran 8 min long (the adaptive chunk straddled the rain switch). This section registers the
construction changes made in response and two confirmation runs with their criteria and predictions.

### 8.1 Construction changes C1–C4 (implemented and tested before this section was committed)

- **C1 — one clock (finding 2).** `Coupler.chunk_length` picks the chunk (nominal → adaptive cap → clipped at
  the next forcing switch and at t_end) and the HOST quantizes it (`ParFlowHost.quantize`: the 1e-6 d base
  unit); that one value advances the network, the host, the rain and the ledger. `ParFlowHost.run_chunk`
  refuses any other length. Every chunk the coupler asserts: host clock = coupler clock; the host removed no
  more than requested; capture ≥ 0 (below −1e-10 m³ raises; floating noise above it is clamped). Test: a
  quantizing mock host, adaptive chunks, a full blocked network, nonzero spill → return exactly 0, every
  network inflow ≥ 0, equal clocks. Replay evidence (record §7): H3b's archived ponds through the coupler
  reproduce the 4.8135846907e-5 m³ return to the last digit and give 0 with one clock.
- **C2 — schedule and chunk rule (findings 3 and 1).** `switch_times`: no chunk crosses a forcing switch, so
  the integrated forcing is exact; the nominal chunk is 10 min while raining and 30 min otherwise (by the rain
  state at the chunk start, not by cumulative bins). The adaptive rule Δt ≤ 0.3 d_s / q uses the inflow
  EXTRAPOLATED from the last two chunks, q = Q̂ + max(Q̂ − Q̂_prev, 0), never below the last measured (plan §3.4
  R3-2 amended, rev. 3.2): the previous chunk's inflow is not a bound on a rising one (H3b: 0.33 mm over).
  Tests: exact forcing with a switch; the bound holds on a rise where the measured-inflow rule overshoots.
- **C3 — the drain (finding 4).** (i) drain = pond/Δt + β Q̂ with **β = 0** (the pond-only drain): the sink
  never asks for more than the water present at the chunk start; Q̂ serves the chunk rule only. The W3 rule
  (β = 1, `drain_q_hat_weight`) stays available and is what H3/H3b ran with. Cost: capture lags one chunk and
  a standing pond of at most 0.3 d_s (the chunk rule) sits in the sump — below the rim, so it never spills.
  (ii) The spill is what the drain LEAVES above the rim (before, drain and spill were both taken from the same
  pond; identical in H3/H3b, whose network was full whenever it spilled). (iii) The rejection ladder: a chunk in
  which a drained sump cell's top cell ends below p_trip = −10 m is rejected — the host restored
  (`snapshot`/`restore`; the rejected run stays on disk as `c<k>r<n>a<a>`, its row in `rejected_rows`) — and
  rerun with the WHOLE drain scaled 0.5, then 0. A trip that survives the ladder is accepted, counted
  (`trips_accepted`) and books `soil_extraction` = Σ max(drain·Δt·A − pond_start·A, 0) as an upper bound on soil
  water taken (zero by construction at the pond-only rung). Tests: a collapsing mock host (rejections ≥ 1, no
  accepted trip, soil extraction 0, only surface water reaches the network) and the 4 × 4 ParFlow toy (β = 1
  through a rain-off: the collapse happens, the ladder catches it, every accepted chunk's sump top cell > −10 m).
- **C4 — ledger and meters (findings 4 and 6).** Per chunk: `dS_ss` = Ss Σ V Δ(p S) (ParFlow's compressibility
  term, `nl_function_eval.c`, Ss = 1e-6 /m) and `resid_ss = resid − dS_ss`; `source_booked` = the per-layer
  corrected `evaptranssum` (Σ_k E_k · thick_k / DZ_nominal), checked against the requested field volume to 1e-8
  every chunk (raises otherwise); a missing `overlandsum`, or a missing `evaptranssum` when a field was
  written, raises; `p_top_min_sump` per chunk; H1 refuses to run without H0's summary. The physical residual
  `resid` stays the criterion; `resid_ss` is reported.
- **Not changed here** (W4b pre-registration items): the far-field sampling weights (uniform vs thickness over
  the band) and location, the proposed-vs-accepted exchange gap when the network caps the sub-model's flux,
  R_out. H4's numbers stand as run.

### 8.2 H3c — the spill gate, re-run as registered

Construction: H3b's (§2; §7 deviation 2: `adaptive_ratio` 0.3) + C1–C4, fresh directory `~/parflow-runs/w4a/H3c/`;
H1 unchanged as the control (its own rain is 312.005 m³ from its 29-chunk rounding — a 0.0017 % forcing
difference, noted, not corrected). Criteria — ALL must hold; §4's five as written plus four:

1. full ledger residual ≤ 1 % of rain;
2. the network holds V_max (0.108 m³) to 1 %;
3. sump pond peak ≤ d_s + 0.3 d_s = **0.065 m** (§4, literal);
4. |f_edge(H3c) − f_edge(H1)| ≤ 1.0 pp (total event runoff fraction);
5. return (within-chunk network overflow) = 0, exactly;
6. rain = 312.000 m³ to 1e-6 m³ (the snapped schedule);
7. cumulative edge runoff vs H1 at EVERY H1 chunk end (H3c's cumulative curve interpolated linearly onto
   H1's chunk ends): max |ΔV| ≤ 0.5 m³;
8. host and coupler ledgers agree: |resid_host − resid_coupler| ≤ 1e-9 × rain, end times equal to 1e-12 d;
9. no accepted trip and soil_extraction = 0.

Reported: rejections, dry-outs, minimum chunk, largest per-chunk residual, resid_ss, the rate comparison on
H1's chunks (peak rate, peak chunk, max |Δrate|), chunk count, wall-clock. Predictions: pond peak 0.060–0.065 m;
return 0; Δf_edge +0.02 to +0.08 pp (H3 gave +0.048 under the same forcing); ΔV_cum minimum −0.20 to −0.35 m³
near the end of the storm (the network's 0.108 m³ + ponds ≈ 0.15 + one chunk of spill), final +0.10 to
+0.20 m³ (the liner's 3 m² not infiltrating); 115–130 chunks, minimum chunk ≈ 8 min; 0 rejections; ledger gap
below 1e-12 of rain; wall ≈ 60–70 s. A failure on 3 or 5 means the rule or the clock is still wrong (fix,
register H3d); a failure on 7 means the one-chunk lag moves more water than the sump volume explains (a
spill-routing question for plan §7).

### 8.3 H5b — the production drain through rain-off and pulses

Construction: G0 loam + the sump (§2) with the 3 m segment (L 3, w 0.3, D 0.3, n_f 0.4, K_f 864, V_max 0.108)
on a `FreeOutfall(z_out = 0, L_end = 1 m, K = K_f)`, Q = K · w · d · d / L_end, so the network keeps accepting
water (8 m³/d — the sump's measured peak intake — passes at d ≈ 0.18 m, V ≈ 0.06 < V_max); the coupler as in
H3c (C1–C4: β = 0, ladder armed, extrapolated rule, switches). Rain 0.5 m/d on [0, 0.3) and [0.5, 0.8) d, dry
on [0.3, 0.5) and [0.8, 1.1); switches {0.3, 0.5, 0.8}; total 312.000 m³ — H3c's water over two pulses with two
rain-offs. Directory `~/parflow-runs/w4a/H5b/`. Criteria — ALL must hold:

1. no accepted chunk with a sump top cell below −10 m (trips_accepted = 0 and the minimum top-cell pressure
   over accepted chunks > −10 m);
2. soil_extraction = 0;
3. physical ledger residual ≤ 1 % of rain;
4. rain = 312.000 m³ to 1e-6 m³;
5. host/coupler ledger gap ≤ 1e-9 × rain, end times equal.

Reported, with predictions: rejections 0 (the pond-only drain cannot over-draw; a rejection here is a finding
about ParFlow's numerics at exact consumption); dry-out counts on accepted chunks ≤ 3 (exact consumption);
pond peak ≤ 0.02 m (no spill; the network never full: `network_full_ever` False); Q_outlet 2.5–3.5 m³ (the pit's
intake over 0.6 d of rain — H2 measured 3.06 m³ for one 0.6 d storm); resid_ss; ≈ 140 chunks; wall ≈ 90 s.

Order: H3c then H5b, serial, after this section and the record corrections are committed. Codex reviews the
results; the W4a gate call is Arik's.

### 8.4 H3d — the chunk rule with a registered margin (registered 2026-09-27 after H3c, before H3d runs)

H3c (record §8) met eight of its nine criteria and missed criterion 3 by **25 µm**: pond peak 0.065025 m at
chunk 25 (t = 0.172 d, the storm's rising limb, cell i = 5), where the coming chunk's inflow (2.323 m/d) ran
0.17 % above the extrapolated estimate (2.319). Across chunks 21–27 the excess reads 14.94, 14.99, 14.98,
14.92, 15.03, 14.99, 14.99 mm: the rule holds 0.3 d_s to ±0.7 % in either direction, which is what a first-order
predictor of a concave rise does. A LITERAL bound needs a margin in the rule, not a wider criterion. §8.2's
decision rule applies ("fix, register H3d").

Change C2′: Δt ≤ ratio · d_s / ((1 + m) · q_rule) with **m = 0.05** (`chunk_rule_margin`), q_rule the extrapolated
inflow of C2. Five per cent is 30× the error H3c measured; it is chosen for W4b's 0.25 m boxes, where the inflow
varies more within a chunk, at a cost of ≈ 5 % more chunks. H3d = H3c with C2′, everything else identical, in
`~/parflow-runs/w4a/H3d/`. Criteria: H3c's nine, unchanged (§8.2). Predictions: pond peak 0.0643 ± 0.0002 m
(excess 0.3 d_s / 1.05 = 14.3 mm, ± the predictor's 0.7 %); return 0; rain 312.000; ≈ 120–125 chunks; the
cumulative comparison and f_edge within 0.02 m³ / 0.02 pp of H3c's (+0.324 m³ final, +0.104 pp); 0 rejections;
wall ≈ 55 s. H5b is not re-run: its pond never approached the rim (peak 15.03 mm against a 50 mm rim; no spill)
and the margin does not touch its criteria; the rule change is noted against its record.

### 8.5 Post-run notes (2026-09-28, after Codex's confirmation review; no new registration)

- The §8.1 C3 term "soil extraction" is a POLICY diagnostic — the requested drain beyond the starting pond on
  an accepted trip, zero by construction for the pond-only drain — and is renamed `over_pond_on_trip` in the
  coupler; it does not measure soil water taken (H5b's dry-out chunks moved 25 mL of top-cell soil water while
  it read zero; record §9 finding 1). H5b's criterion 2 stands as registered under that definition.
- The §8.4 margin m = 0.05 was selected from H3c and confirmed by H3d at 1 m; it is an empirical reserve, not
  an enforcement of the pond bound (no rejection on a violation; the predictor uses chunk-average rates of
  unequal duration; the minimum-duration floor can exceed the cap). W4b keeps the literal pond diagnostic.
- Provenance: rejected chunks now keep their own source input (`src<k>r<n>.pfb`) and every row names its file.
  Clock contract: `switch_times` and `t_end` must lie on the host quantum (the coupler refuses others).
- The ±0.05 pp / ±0.12 m³ schedule spread of record §8 is descriptive; matched featureless controls on the
  represented run's exact chunk schedule are a W4b/W5 prerequisite (record §9 finding 2).
