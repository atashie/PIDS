# W4b-1d — the feedback's acceptance policy and the wall coupling's stability: BUILT, MOCK-GATED, STOPPED AT THE REGISTERED STOP RULE — THEN RE-REGISTERED AND RUN (2026-09-29)

**Pre-registration:** `docs/plans/2026-09-29-W4b-1d-feedback-acceptance-wall-stability-prereg.md` (committed `d53c00b`
before any build; §7 deviations 1–5 logged as they were found, each before the affected gate was read). **Runs:**
`~/parflow-runs/w4b1d/D1.json` (archives only). **No ParFlow run was made** (§4 below) — *as first written; the stop was
lifted the same day by Arik's re-registration (prereg §7 deviation 6) and the run set was run: §8, with deviations 7–8.*
Every number here is read from the named test output, the D1 json, the linear model's own evaluation or, in §8, the
run set's json and archives (§7 reproduces them).

## 0. Verdict

- **The package is built and mock-gated; the ParFlow run set (prereg §2.5) is NOT run.** The registration's §5
  step 2 stop rule ("M-mock fails: report, no ParFlow") fired on one clause of six — the iteration count on one mock
  chunk (7 against the registered ≤ 6) — while every stability clause of M-mock passed. Applied as written (the
  W4b-1c review's finding 6: a continuation past a registered stop rule does not satisfy the registration). The
  decision to re-register and resume is Arik's (§6).
- **What the mock and the linear model established** (§2–§4): the sequential wall coupling is an explicit loop whose
  chunk-to-chunk exchange differences alternate with the ratio −(g·r_c + g·dt/C) — exactly on the linear model; the
  conductive part does not shrink with the chunk; a plain fixed-point iteration of the interface diverges for a gain
  above 1 and the Aitken-relaxed one converges at every gain tried; the interface read at the chunk END damps a stiff
  ring mode (amplification 0.0000) where the chunk-MEAN reading rings (−0.9091). On the responding mock host with a
  loop gain of 2 the sequential coupler flips the sign of its wall exchange at 17 of 19 transitions (0.89) with a
  growing envelope (to ±1.5–1.7 m³/d), and the interface loop (M15+M16) turns that into a smooth decay (0 flips, 0
  flagged, every residual inside tolerance, the ledger closed, the alternating amplitude 1e-4 m³/d) at 3.35 iterates
  per chunk on average.
- **Registered misses, all kept:** D2's "Aitken in ≤ 4 iterations" at G = 20 (6; the registered clamp floor; deviation
  1); P1′ under the registered VOLUME scales at 1/1152 d (0.018492 vs 0.018410; deviation 3 — a construction failure
  of the scales, re-registered as one PRESSURE scale on both sides of the wall, 0.2 mm, under which P1′ passes: §3);
  M-mock's iteration clause (7 on chunk 3; deviation 4 — the stop); D1-a's "ρ ≥ 1.3 at every level" (1.32 / 1.17 /
  1.08 on the loam pad: the growth is there at every level, the number is not); D1-c void (the registered loop-gain
  estimator is an identity on an alternating series, −1.00 at every level; deviation 5).
- **D1's readings that stand** (§5): the pads' recession alternation GROWS at every chunk level (ρ > 1 at L1, L2, L4,
  L2p, L1s128 and without the feedback), the rate amplitude saturates at 1.1–1.8 m³/d, and the growth ratio's level
  scaling ρ(L4)/ρ(L1) = 0.81 (loam) / 0.82 (clay) falls on the registered CONDUCTIVE side of the discriminator —
  chunk refinement is not a remedy (R3 closed as registered) — with the caveat that ρ itself falls with the chunk
  (1.32 → 1.17 → 1.08 ≈ 1.0 + 15·dt): a conductive part at the threshold plus a capacitive part, so the alternation
  weakens but does not vanish under refinement, which is what the archived flip counts (14/16, 27/31, 56/60) say.
  V3 has no growing phase (0 flips at every level).
- **Nothing physical changed**; no validation reading; the W4b-1c results stand as recorded. Cost: build ≈ 3.5 h;
  runs 0 (the run set's estimate stays ≈ 2 h wall).
- **Addendum, 2026-09-29 (later): the run set under the re-registration (§8).** Arik took option (a) of §6; the
  registration's other clauses, the construction and the run set were unchanged. Read as registered: **R-A** — the
  policy alone leaves the loam pad's recession alternation in place (flip fraction 0.933, ρ 1.32, ±1.7 m³/d: the
  archive reproduced; the prediction held). **R-B PASS** — the interface loop through the host turns it into a smooth
  recession (1 flip in 17, the physical sign change; alternating amplitude 0.0000 m³/d in the last third; 0 flagged;
  books 1.2e-4 of the rain). **R-C** the same at L2. **R-E FAIL on one clause of five** — the clay pad's recession is
  smooth too (2 flips, amplitude 0.0000) but one of its 270 chunks is booked flagged in the recession (the
  storm-to-recession chunk, residual 14.9 × the scale) and three more in the storm at the dry clay's first wetting
  (62–88 × after two halvings): the loop does not converge where the host's within-chunk response is largest; the
  miss stands. **R-F PASS** — the FO rung moves by 0.81 L / 0.05 L / 0.00046 on its gated quantities against W4b-1c.
  **R-D** ran clean at L4 (997 chunks, 0 flagged, one dump retry at chunk 192 as predicted). **C1″ FAIL on one of four
  recession quantities:** the recession exchange, the network storage change and the pending volume converge (the
  three levels within 0.2 L, 0.2 L and 0.1 L; W4b-1c's recession exchange spanned 15 L and changed sign), gap_m3
  misses the trend clause at 1 L on 2.96 m³ — the runoff noise floor W4b-1c measured, excluded from this tolerance
  by registration; the miss stands. The storm set (no claim) keeps W4b-1c's storm-leak growth (65 → 78 → 87 L):
  the loop did not touch the storm-side chunk dependence (capture timing, W4b-1e). **Diagnostic:** the loam pad's arrest at L1 under the loop (0.2049 m³) is what W4b-1c
  reached only at L4 (0.2022) — the chunk dependence W4b-1c located is removed, and the value sits above the band
  as W4b-1c's L4 did; the clay pad's 0.2011 is inside its band. **Construction event:** R-D crashed once at chunk 192
  on the host's source meter (ParFlow dumped 7.15e-7 d before its last step; the meter read 20 µL short); the host
  driver now retries the rung with a shorter first step (deviation 8, committed before the re-run), and R-D was
  re-run from scratch — it reproduced the near miss at chunk 192 exactly and the retry dumped at the chunk end (1 dump
  retry in 997 chunks, as registered). Nothing physical changed; no validation claim; cost: runs ≈ 1.2 h wall in lanes.

## 1. What was built (prereg §2, §4)

- **D2** `network/pids_network/sidecar/interface_stability.py`: the linear two-node model (`TwoNode`: sequential,
  implicit-END/MID exact and by fixed-point iteration, the exact solution by `expm`), `aitken_omega` (the registered
  clamp [0.05, 1.5]), and the D1 metrics (`growth_ratio`, `alternating_amplitude`, `sign_flips`,
  `oscillation_metrics`).
- **M15/M16** `coupler.py`: `Coupler(feedback=dict(max_iter=8, tol_p=2e-4, relax="aitken", omega0=0.5,
  on_limit="halve", max_halvings=2, host=False|True))`, exclusive with `picard=` (kept for W4b-1c's reproducibility;
  the network suite's 138 tests pass unchanged, so the sequential and the W4b-1c Picard paths reproduce). The chunk's
  pieces are methods now (`_iterate`, `_correct`, `_host_step`, `_readback`, `_restore_submodels`); the interface
  state is x = (V_mid per segment, Ψ = the far band-layer pressures per segment); **iterate 0 is the sequential
  scheme**; the residual is measured in PRESSURE on both sides of the wall (the head change h(V_mid,out) − h(V_mid),
  the far pressures Ψ_out − Ψ, against tol_p; deviation 3) from the iterate's own outputs, so the booked iterate's
  residual is fresh by construction; Aitken relaxation on the scaled residual vector; with `host=True` the host chunk
  runs inside the iterate and Ψ_out is the host's END far pressure, the host restored between iterates
  (`restore(snap, reason="feedback")`: tagged in `rejected_reasons`, counted in `restores` and the ledger's
  `rejected_feedback`, apart from the drain ladder's); at the limit the chunk is halved (quantized, ≥ dt_h_min, at
  most twice), then accepted flagged with the iterate sequence in `Coupler.fb_log`. `CouplerResult` carries
  `fb_iters/resid/flag/halvings/omega/shift/host_restores`; the ledger `feedback_flagged/halvings/host_restores/
  iters_total`; `timing["feedback"]`. `contacts(V, far=None)` takes the override.
- **Driver** `w4b_ladder.py`: `--gates D1` (`d1_segments`, `gate_D1` → `D1.json`), `osc_metrics` in every run's summary
  (`recession_oscillation`) and in `summarize_pair_from_archive` with the feedback diagnostics, `FEEDBACK_1D`,
  `RUNS_1D`, `gate_W4b1d` / `summarize_w4b1d` / `evaluate_c1d` (C1″: the recession set with tol_sci alone, the storm
  set reported without a claim), `run_coupled(feedback=)` archiving `fb_*` and `feedback_log`. Built and tested, not
  run.
- **Tests** `network/tests/test_w4b1d_stability.py` (19, all passing, the two registered misses PINNED at their
  measured values): D2 (six), the D1 metrics, P1′, the fresh residual (the reported residual recomputed from the
  accepted iterate's inputs and outputs; V_mid,out is the booked network solve; Ψ_out is the host's standing far
  pressure), a tight scale (1e-12) forces a second iterate on every chunk while the registered 0.2 mm accepts iterate 0
  — the sequential scheme — on the M-mock run's tail (a chain at or 1 mm above its table is NOT a sub-tolerance case:
  the sub-model's start-up transient moves the head 2.4–2.5 mm in a 5-min chunk), the rule at the limit (two halvings
  then the flag; `on_limit="flag"`), the exclusivity and the mapping check, M-mock, the reducer's rules and the
  driver's metrics. Suites: network 138 (unchanged) + 19, cases 204.

## 2. D2 — the linear model (prereg §2.2, §3 D2; deviations 1–2)

| Clause | Registered | Read |
|---|---|---|
| ΔE ratio on the pure conductive case | −g·r_c to 1e-10 | −0.3, −0.8, −1.7, −5.0 at G = 0.3, 0.8, 1.7, 5.0, every step |
| Alternation with growth iff G > 1 | — | growth at 1.7 and 5.0; decay to E* = g·h/(1 + g·r_c) at 0.3 and 0.8 |
| The conductive gain does not shrink with the chunk | — | ρ = 1.2 at dt = 1, ½, ¼ (G = 1.2); the capacitive case \|1 − g·dt/C_h\| = 1.4 → 0.2 when dt halves (4·dt = 2.4 → 1.2) |
| Plain fixed point diverges for G > 1 (END) | — | G = 2: residual 600 → 1200 → 2400 … 1.2e6 after 12; G = 5, 20 likewise; G = 0.5 converges in 10 |
| Aitken converges in ≤ 4 for G ∈ {0.5, 2, 5, 20} | ≤ 4 | **3, 3, 3, 6** — the miss at G = 20 is deviation 1 (the clamp floor 0.05 > 1/21; the residual 4200 → 39900 → 1995 → 99.7 → 4.99 → 0.249); E within 0.5 % of E* in every case |
| Stiff ring: END ≤ 0.1, MID ≥ 0.8 | b·dt/C_h = 20 (+ g/b = 20, deviation 2) | END **0.0000**, MID **−0.9091** (= −(g/2b)/(1 + g/2b)); the ring's true decay e^{−(g+b)dt/C_h} < 1e-100 |
| Sequential and END first order | error ratios ∈ [0.4, 0.6] | sequential 7.76e-3 → 3.89e-3 → 1.95e-3 (0.501, 0.500); END 1.47e-3 → 7.20e-4 → 3.57e-4 (0.491, 0.496) — the END scheme's error is 5.3 × smaller at the same chunk |

**D2 as registered: PASS on every clause but the iteration count at G = 20.** The analysis of prereg §0 is confirmed:
the sequential coupling's instability is the explicit loop's, the conductive part is chunk-independent, the remedy
(the interface iterated to the END pressure with Aitken relaxation) is stable and converges.

## 3. P1′ and the acceptance policy (prereg §3 P1′; deviation 3)

Under the REGISTERED scales (the fill side's residual in volume against max(1e-4·V_max = 21 mL per segment per
chunk, 0.5 % of the segment's exchange volume)): drained volumes **0.018440 / 0.018431 / 0.018492 m³** at 1/288,
1/576, 1/1152 d against W4b-1c's Picard 0.018436 / 0.018433 / 0.018410 — **MISS at 1/1152 by 8.2e-5** (the clause 5e-5),
2.15 iterates per chunk there (max residual 0.994 of the scale). A volume tolerance per chunk is a head tolerance of
tol_abs/A = 0.42 mm per chunk on every segment at every chunk length, so the admitted exchange error g_k·0.42 mm per
chunk sums to a run-level error independent of the chunk and biased toward the sequential side; the relative part
was 3.4 mm of head on a 34 L chunk. That is the acceptance weakness the W4b-1c review flagged, rebuilt. **Re-registered
(deviation 3, before any ParFlow run): one PRESSURE scale on both sides of the wall, tol_p = 0.2 mm.** Under it
(P1′ as registered, the 5e-5 criterion unchanged): drained volumes **0.018434 / 0.018431 / 0.018433 m³** (differences from W4b-1c's 1.6e-6, 2.0e-6, 2.3e-5) — within 5e-5 of W4b-1c's
fixed point at every chunk, every residual ≤ 1, flagged 0, halvings 0, the ledger closed. The bound this scale puts
on the booked exchange error is g_k·0.2 mm per segment per chunk, ≤ 0.44 L over a pad recession if every residual
sat at the bound with one sign (the bound a C1″ reading would be held against).

## 4. M-mock — the loop on a responding host (prereg §3 M-mock; deviation 4): the stop

The mock (`RespondingHost`): the hydrostatic pad host whose ring columns respond conductively to the row's kernel
source, r_c[j] = 2/g_k from the chunk-effective wall conductance measured on the plain host (g = 0.3523 m²/d per
single-row segment, 1.0568 on the three-row segment; loam, a 30-min chunk, the chain 2 cm above its table); the
response is clipped at ±0.2 m so that the sequential case can run 20 chunks (the clip does not touch the feedback case:
identical counts and exchanges with it removed).

| Clause | Sequential (`feedback=None`) | M15+M16 (`feedback=dict(host=True)`) |
|---|---|---|
| Sign flips of the chain's wet exchange | 17 of 19 transitions (**0.89**, ≥ 0.8 registered): +0.148, +0.017, +0.115, −0.152, +0.440, −0.887, +1.468, −1.476, +1.576, −1.489, … +1.700, −1.514 m³/d | **0 after chunk 2** (≤ 2 registered; 0 in all) |
| Envelope | growing: the alternating amplitude by thirds 0.515 / 1.554 / 1.603 m³/d, ρ 1.24 over chunks 2–18, saturation 1.70 m³/d (the clip) | a smooth decay 0.1105 → 0.0534 → 0.0401 → … → 0.0022 m³/d; alternating amplitude by thirds 0.0022 / 0.0002 / 0.0001 m³/d |
| Iterations per chunk | — | 4, 4, **7**, 5, 5, 5, 5, 5, 4, 4, 2, 2, 3, 2, 2, 2, 3, 1, 1, 1 (mean 3.35; **max 7 against the registered ≤ 6**) |
| Flagged / residual | — | 0 flagged; every accepted residual ≤ 1 (0.35–0.96) |
| Ledger | — | \|resid − exchange\| ≤ 1e-9 of the volume moved (the mock books no storage); host restores = Σ (iterates − 1) = 47, booked per chunk and in total |

Chunk 3's iterate residuals: 6.87, 6.00, 5.39, 1.64, 1.61, 1.44, then ≤ 1 — from the fourth iterate the Aitken weight
sits at the registered clamp floor 0.05 (the secant on the 114-component residual returned a weight below the floor)
and the relaxed map barely contracts. It is the clamp of deviation 1 binding at a gain of 2 through an unreliable
secant. **M-mock as registered FAILS on this one clause of six; the §5 step 2 stop rule is applied as written: no
ParFlow.** The construction was not changed to pass the clause (the clamp is a registered constant).

## 5. D1 — the alternation read from the W4b-1c archives (prereg §2.1, §3 D1; deviation 5)

Read after the stop (archives only, no ParFlow; the predictions were registered; the reading does not depend on the
loop). Per level: the recession's chunk-summed wet exchange as a rate; ρ = the geometric mean of |Δw_{n+1}|/|Δw_n|
over the growing phase (from the first sign flip to the chunk of max |w|); the alternating amplitude a (the second
difference/4) by thirds; the saturation amplitude max |w|.

| Rung, level | chunks | flips (fraction) | ρ | phase | max \|w\| m³/d | a by thirds m³/d |
|---|---|---|---|---|---|---|
| V2b L1 | 16 | 14 (0.93) | **1.322** | 1–15 | 1.776 | 0.145 / 0.795 / 1.539 |
| V2b L2 | 31 | 27 (0.90) | **1.166** | 0–27 | 1.434 | 0.083 / 0.794 / 1.354 |
| V2b L4 | 60 | 56 (0.95) | **1.075** | 0–59 | 1.086 | 0.193 / 0.855 / 0.984 |
| V2b L2p | 34 | 32 (0.97) | 1.133 | 0–33 | 1.466 | 0.121 / 0.901 / 1.311 |
| V2b L1s128 | 16 | 14 (0.93) | 1.322 | 1–15 | 1.776 | 0.145 / 0.795 / 1.539 |
| V2b L1x (no feedback) | 19 | 18 (1.00) | 1.253 | 0–17 | 2.675 | 0.286 / 1.893 / 2.249 |
| V2 L1 | 17 | 15 (0.94) | **1.317** | 1–16 | 1.440 | 0.265 / 1.111 / 1.330 |
| V2 L2 | 31 | 29 (0.97) | **1.185** | 0–25 | 1.261 | 0.158 / 1.051 / 1.174 |
| V2 L4 | 60 | 58 (0.98) | **1.081** | 0–59 | 1.095 | 0.467 / 1.002 / 0.987 |
| V2 L2p | 34 | 32 (0.97) | 1.148 | 0–33 | 1.258 | 0.321 / 1.104 / 1.125 |
| V2 L1s128 | 17 | 15 (0.94) | 1.317 | 1–16 | 1.457 | 0.264 / 1.107 / 1.327 |
| V2 L1x | 18 | 15 (0.88) | 1.553 | 2–16 | 1.769 | 0.135 / 1.232 / 1.600 |
| V3 L1 / L2 / L4 | 16 / 31 / 60 | **0 / 0 / 0** | — | none | 0.184 / 0.171 / 0.155 | 0.025 / 0.001 / 0.000 (L1); ≤ 0.007 (L2, L4) |

- **D1-a** (ρ ≥ 1.3 at every level on both pads): **MISS** — ρ > 1 (growth) at every level, but 1.17 / 1.08 (loam) and
  1.19 / 1.08 (clay) at L2 / L4 are below 1.3. V3: no growing phase (0 flips), as registered.
- **D1-b** (the discriminator): ρ(L4)/ρ(L1) = **0.813** (V2b), **0.820** (V2) ≥ 0.7 → **CONDUCTIVE as registered:
  chunk refinement is not a remedy; R3 (a stability-limited recession chunk) is closed.** Caveat, stated: ρ falls
  with the chunk (1.32 → 1.17 → 1.08; a fit ρ ≈ 1.0 + 15·dt on the loam pad), i.e. a conductive part AT the threshold
  plus a capacitive part of 0.3 at L1 — the alternation weakens under refinement without vanishing (the archived flip
  fractions 0.93 / 0.90 / 0.95 and amplitudes 1.8 → 1.4 → 1.1 m³/d say the same). The registered thresholds (0.7 /
  0.5) were coarse; the reading "conductive" is the registered one and the fit is the finer picture.
- **D1-c** (G_emp): **VOID** — the estimator reads −1.00 to −1.01 at every level and rung with zero spread (deviation
  5: an identity of the wall's chunk law on an alternating series). The registered prediction is untested; the
  host's response is to be measured within a chunk (M16's Ψ_out − Ψ_start against E), once the runs exist.
- The without-feedback runs (L1x) have the largest saturation amplitudes (2.68 / 1.77 m³/d): the W4b-1c fill-side
  feedback damped the alternation by a third (as the review found) and did not remove it.

## 6. What the stop means; the way forward (Arik's decision)

The registration's purpose for the stop rule — "the loop does not stabilize the mock" — is not what happened: it
stabilizes it, at a cost of one extra iterate on one chunk in twenty. But the rule is written on M-mock's clauses and
one clause missed, so the runs are not made under this registration. Two ways to resume, both re-registrations:

- **(a) Re-register the M-mock clause** as "flagged 0 (converged within max_iter = 8), the iteration counts reported"
  and launch the run set as registered (R-A, R-B, R-F in parallel ≈ 20 min; R-C, R-D, R-E ≈ 80 min). The count
  clause was a guess at speed, not a stability criterion; nothing else changes.
- **(b) Re-register the Aitken guard** (a computed weight below the floor resets to ω₀ = 0.5 instead of clamping to
  0.05 — the standard treatment of an unreliable secant), re-read D2's G = 20 case and M-mock, then launch. A
  construction change, so it goes through the same gates first (minutes on the mock).

Recommendation: (a), then the runs. (b) can be tested inside the run package's mock gates if the ParFlow runs show
chunks at the limit; the runs report the counts either way.

Everything else in the review's order is untouched: capture timing (W4b-1e), the host geometry and the receiving
boundary (W4b-1f), the wall's vertical input (W4b-1g). Owed and untouched: C3′, F1's CQ cadence rerun, the retention
curve (W5), V1c's refinement prereg, W5's dense-vs-sparse.

## 7. Reproduction (this Mac; the project venv from `technologies/infiltration-runoff-model`)

```
.venv/bin/python -m pytest network/tests/test_w4b1d_stability.py -q -o addopts="" -s     # D2, D1 metrics, P1', M-mock, the reducers (≈ 4 min)
.venv/bin/python parflow/cases/w4b_ladder.py --gates D1 --out ~/parflow-runs/w4b1d          # D1 from ~/parflow-runs/w4b1c (seconds)
.venv/bin/python -m pytest network/tests -q -o addopts=""                                     # the network suite (158 + 3 skipped + 2 xfailed)
(cd parflow/cases && ../../.venv/bin/python -m pytest -q -o addopts="")                       # the cases suite (205)
PARFLOW_DIR=~/parflow/install .venv/bin/python -m pytest network/tests/test_parflow_host.py -q -o addopts=""   # the host with ParFlow (12)
# the run set (§8): one process per run, in parallel lanes; PARFLOW_DIR is required (prereg §7 deviation 7)
PARFLOW_DIR=~/parflow/install .venv/bin/python parflow/cases/w4b_ladder.py --gates W4b1d --out ~/parflow-runs/w4b1d --levels V2b_L1f
#   ... likewise --levels V2b_L1 | V3_L1 (step 4), then V2b_L2 | V2b_L4 | V2_L1 (step 5, after R-B passed)
.venv/bin/python parflow/cases/w4b_ladder.py --gates W4b1d_summary --out ~/parflow-runs/w4b1d   # rebuilds W4b1d_<rung>.json from the archives, writes W4b1d_gates.json
```
§8's tables are `W4b1d_gates.json` and `W4b1d_<rung>.json` verbatim; the per-chunk series and the halved / flagged
chunks are `<tag>/coupled.npz` (`fb_iters`, `fb_resid`, `fb_flag`, `fb_halvings`, `fb_omega`, `fb_shift`,
`feedback_log`); the host meter recomputation of deviation 8 is `src<k>[r<n>].pfb` against
`c<k>[r<n>]a0.out.evaptranssum.00001.pfb` with `applied_source_volume`, per attempt directory.
The D2 table of §2 is the test file's own evaluations (`TwoNode` calls with the parameters stated); the M-mock table
of §4 is the test's printed output; §5 is `D1.json` verbatim.

## 8. The run set after the re-registration (2026-09-29, later; prereg §7 deviations 6–8; commits f00ac20, 1109ed6)

Arik chose option (a) of §6: the M-mock clause re-registered as "flagged 0 (converged within max_iter = 8, no halving),
the counts reported" (deviation 6, committed `f00ac20` before any run; M-mock re-read under it: the same output, PASS).
The run set of prereg §2.5 was then launched as registered — R-A, R-B, R-F in parallel; R-B passed its stability
criterion (§5 step 4), so R-C, R-D, R-E followed. Two construction events on the way, both logged before the affected
reading (§7 of the prereg): the first launch failed at chunk 0 for lack of `PARFLOW_DIR` in the shell (relaunched, no
partial output survives; deviation 7 also records that the iterate histories are archived for flagged chunks only);
and **R-D crashed at chunk 192 on the host's source meter** — ParFlow's step sequence landed 7.15e-7 d short of a
5.9e-4 d chunk, inside ParFlow's dump tolerance, so every output field was dumped before the final step and the meter
read the applied source 20 µL (0.12 %) short of the request against its 10 µL tolerance. The recomputation over every
attempt of the three V2b runs (1,923) agrees to 5e-18 m³ except that one attempt. The host driver now re-runs the same
rung with a shorter first step when the dump is not at the chunk end (deviation 8, `1109ed6`, committed before the
re-run); R-D was re-run from scratch; the other runs stand (no near miss in them). Every number below is read from
`~/parflow-runs/w4b1d/W4b1d_<rung>.json` (rebuilt from the archives by `--gates W4b1d_summary`) and
`W4b1d_gates.json`; the per-chunk series from `<tag>/coupled.npz`; the wall times from the run logs.

### 8.1 The runs

| Run | chunks | wall (pair) | iters mean / max | flagged / halvings / host restores | max accepted residual | rec. chunks | flips (fraction) | ρ | max \|w\| m³/d | a by thirds m³/d | \|resid\|/rain | ledger gap m³ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R-A V2b L1f (policy alone) | 250 | 4.8 min | 1.54 / 7 | 0 / 0 / 0 | 0.93 | 16 | 14 (**0.933**) | 1.319 | 1.671 | 0.146 / 0.808 / 1.525 | 1.0e-4 | 4.5e-10 |
| R-B V2b L1 | 252 | 6.4 min | 1.87 / 7 | 0 / 5 / 258 | 0.99 | 18 | 1 (**0.059**) | 0.54 | 0.027 | 0.0024 / 0.0004 / **0.0000** | 1.2e-4 | 6.5e-10 |
| R-C V2b L2 | 499 | 11.2 min | 1.68 / 8 | 0 / 2 / 356 | 0.95 | 31 | 2 (0.067) | 1.20 | 0.027 | 0.0010 / 0.0001 / 0.0002 | 4.9e-4 | 1.5e-9 |
| R-D V2b L4 (re-run) | 997 | 19.3 min | 1.58 / 8 | 0 / 2 / 594 | 1.00 (0.9967) | 60 | 2 (0.034) | 0.74 | 0.035 | 0.0005 / 0.0001 / **0.0000** | 2.7e-4 | 3.0e-9 |
| R-E V2 L1 | 270 | 10.0 min | 1.79 / 8 | **4** / 20 / 373 | **88.22** | 18 | 2 (0.118) | 0.49 | 0.016 | 0.0025 / 0.0002 / **0.0000** | 9.1e-5 | 2.5e-13 |
| R-F V3 L1 | 260 | 7.0 min | 1.65 / 8 | 0 / 5 / 210 | 0.96 | 17 | 0 (0.000) | — | 0.111 | 0.0047 / 0.0003 / 0.0002 | 6.1e-5 | 2.1e-10 |

(ρ on a non-growing series — R-B, R-E, R-C — is the ratio over the few chunks before the sign change and carries no
reading; the flip counts and amplitudes carry it. The wall times are for the coupled run plus its control, three or
four lanes in parallel.)

The recession's chain-summed wet exchange per chunk (m³/d), the series the D1 metrics are read from:

- R-A (policy alone): −0.017, −0.086, +0.070, −0.155, +0.268, −0.391, +0.619, −0.771, +1.044, −1.198, +1.395, −1.521,
  +1.584, −1.540, +1.619, −1.671 — the W4b-1c L1 archive's alternation (14/16, ρ 1.322, max 1.776, thirds 0.145 /
  0.795 / 1.539) reproduced to within the policy's corrections.
- R-B (the loop): −0.011, −0.014, −0.027, −0.019, −0.003, +0.009, +0.016, +0.019, +0.021, +0.022, +0.022, +0.021,
  +0.021, +0.020, +0.019, +0.019, +0.018, +0.017 — one sign change, the physical one (a gain from the host in the first
  five chunks, then a loss), no alternation.
- R-C (L2, 31 chunks): +0.002, −0.011, −0.027, −0.023, −0.015, −0.005, +0.003, +0.009, +0.013, +0.016, +0.018,
  +0.020, +0.021, +0.021, +0.022, +0.022, +0.022, … +0.017 — the same curve at twice the resolution (peak 0.0218 vs
  0.0215 at L1).
- R-E (clay): +0.001, −0.013, −0.015, +0.000, +0.004, +0.011, +0.014, +0.016, +0.016, +0.016, +0.016, +0.016, +0.015,
  +0.015, +0.014, +0.014, +0.013, +0.013.
- R-F (FO): −0.075, −0.076, −0.111, −0.094, −0.082, −0.070, … −0.017 (a gain throughout, as in W4b-1c).

### 8.2 R-A — the policy alone (prereg §3 R-A): the prediction holds

The recession flip fraction with M15 alone is **0.933** (≥ 0.7 registered: the oscillation persists — the acceptance
policy is not the remedy; the growth ρ 1.319 and the saturation 1.67 m³/d are the archive's). Flagged 0, halvings 0,
1.54 iterates per chunk (the storm 1.40, the recession 3.62, max 4 in the recession). The archived-sensitive window
(chunk ends 0.679–0.888 d) holds 11 chunk ends here (the six of the W4b-1c review were the Picard's above-tolerance
ones among them): none flagged, every one **converged in 3–4 iterates** with accepted residuals 0.11–0.85 of the
0.2 mm scale, final Aitken weights 0.77–0.95, and the correction from iterate 0 (`fb_shift`) 0.009–0.060 m³/d, i.e.
1–4 % of the chunk's rate — the size of the fill-side correction the W4b-1c Picard was accepting or missing at its
2 % tolerance. The converging / chattering / slow classification is available only for flagged chunks (deviation 7);
for these eleven the reading is "converged in n".

### 8.3 R-B — the stability test (prereg §3 R-B): PASS on every clause

| Clause | Registered | Read |
|---|---|---|
| Recession flip fraction | ≤ 0.25 | **0.059** (1 of 17 transitions; the physical sign change) |
| Alternating amplitude, last third of the recession | ≤ 0.05 m³/d | **0.0000** (2.2e-5; the thirds 0.0024 / 0.0004 / 0.0000; the archived L1's thirds 0.145 / 0.795 / 1.539, §5) |
| Flagged chunks in the recession | 0 | **0** (0 in the run) |
| Coupler books | \|resid\| ≤ 1e-3 of the rain | 1.2e-4 |
| Ledger gap to the host | ≤ 1e-3 m³ | 6.5e-10 |
| Reported | — | iterates 1.87 mean (storm 1.64, recession 4.83), max 7; halvings 5 (chunk ends 0.137 — the wall's first wetting — and 0.609 / 0.615 / 0.625, the storm-to-recession transition, none flagged); host restores 258; the pair 6.4 min wall in a lane of three |

The sequential coupling's growing alternation of the W4b-1c archive (14 flips in 16, ±1.5 m³/d) and of R-A is gone
under the interface loop: the net recession exchange is +4.2 L with a gross 4.8 L lost to the host and 0.5 L gained
(W4b-1c L1: −3.6 L net from ±100–140 L gross). **R-B PASS → step 5 was run.**

### 8.4 R-E — the clay pad (prereg §3 R-E, the R-B criterion): FAIL on one clause of five — a registered miss

| Clause | Registered | Read |
|---|---|---|
| Recession flip fraction | ≤ 0.25 | 0.118 (2 of 17) — pass |
| Alternating amplitude, last third | ≤ 0.05 m³/d | 0.0000 (6.6e-6) — pass |
| Flagged chunks in the recession | 0 | **1 — FAIL** (chunk end 0.6059 d, the first recession chunk, after two halvings to 3.5e-3 d; residual sequence 112 → 18 → 19 → 15 → 11 → 3.9 → 3.3 → 14.9, accepted at 14.9 × the scale = 3 mm) |
| Coupler books | ≤ 1e-3 | 9.1e-5 — pass |
| Ledger gap | ≤ 1e-3 m³ | 2.5e-13 — pass |
| Reported | — | iterates 1.79 mean (storm 1.56, recession 4.94), max 8; **flagged 4** (the three others in the storm at chunk ends 0.0587 / 0.0603 / 0.0611 d — the clay pad's first wetting, the wall at 0.65–0.79 m³/d — after two halvings each: residual sequences 110 → 56 → 3.3 → 4.6 → 1.9 → 3.6 → 1.6 → 1.06; 401 → 180 → 89 → 15 → 88 → 13 → 11 → **88**; 814 → 299 → 94 → 116 → 176 → 69 → 108 → **62**); halvings 20; host restores 373; the pair 10.0 min |

The clay pad's recession is smooth under the loop (the series above; the alternation of the archive — 15 flips in 17,
±1.4 m³/d — is gone), but the registered criterion carries the flagged count and one flagged chunk sits in the
recession: **R-E FAILS as registered.** What the flagged chunks say: at the first wetting of the dry clay and at the
storm-to-recession transition the interface map is not a contraction even relaxed — the residual chatters between
two values at 10–100 × the scale (2–18 mm of pressure on the worst component) through eight iterates and two
halvings, and the chunk is booked flagged with a 62–88 × residual. Which component (the fill's head or a far
band-layer pressure of which segment) is not archived — the per-component residual is a build item — so the reading
stops here: the loop stabilizes the recession on both pads and does not converge on 4 of 270 clay-pad chunks where
the host's response within the chunk is largest. R-B has the same transitions (its halved chunks are at the same
places) and converges there in ≤ 7 iterates.

### 8.5 R-F — the regression control (prereg §3 R-F): PASS

| Quantity | R-F (loop) | W4b-1c V3 L1 (Picard) | Δ | Tolerance | |
|---|---|---|---|---|---|
| exchange_wet_rec | −0.014592 m³ | −0.015399 | +0.81 L | 1.14 L | PASS |
| dS_network | 0.043692 | 0.043640 | +0.05 L | 1.14 L | PASS |
| plateau_0p9 | 0.38326 | 0.38281 | +0.00046 | 0.005 | PASS |
| iterates mean | 1.65 | (Picard 1.12) | — | ≤ 2.5 | PASS |
| delivery rain-off / recession / total (reported) | 2.68307 / 0.08737 / 2.77044 | 2.68271 / 0.08903 / 2.77174 | +0.36 / −1.66 / −1.30 L | — | not gated |

The non-oscillating rung moves by less than a litre on the gated quantities; its recession delivery moves by 1.7 L
(reported, not gated — the same quantity that failed C1′'s split in W4b-1c by 0.5 L). Flagged 0; halvings 5 (chunk
ends 0.045–0.064 d, the fill's first wetting, and 0.629); iterates max 8; 0 flips.

### 8.6 R-C, R-D and C1″ (prereg §3 C1″; §2.6)

R-C (L2) and R-D (L4) ran clean under the loop. R-D: 997 chunks in 19.3 min (the pair, alone in its lane), 1.58
iterates per chunk (the storm 1.50, the recession 2.78; max 8), **flagged 0**, halvings 2 (chunk ends 0.1358 / 0.1371 d,
the wall's first wetting), host restores 594, max accepted residual 0.997, books 2.7e-4 of the rain, ledger gap
3.0e-9 m³, host retries 0, **dump retries 1** — the re-run reproduced chunk 192's near miss exactly (dump at
5.892850e-4 of 5.9e-4, a final step of 7.15e-7 d) and the retry with the first step × 0.8 dumped at the chunk end
(`c0192a0d1`; the prediction of deviation 8 held). Its recession: 60 chunks, 2 flips (0.034 — the physical sign
changes: +0.025, +0.0005, −0.022, −0.035, −0.031, −0.024, −0.017, −0.010, −0.005, −0.001, +0.003, +0.006, +0.009,
+0.012, … +0.018, +0.017, +0.017, +0.017 m³/d), alternating amplitude 0.0000 in the last third; the archive's L4 had
56 flips in 60 at ±1.1 m³/d.

**C1″ (the rule of §2.6: d1 = |L1 − L2|, d2 = |L2 − L4|; PASS ⇔ d2 ≤ tol_sci ∧ (d2 ≤ 0.6·d1 ∨ d1 ≤ tol_sci); tol_sci
2.1 L storage-type, 1.0 L runoff-type; W4b-1c's Picard levels beside):**

| Set | Quantity | L1 | L2 | L4 | d1 | d2 | tol_sci | d2/d1 | | W4b-1c L1 / L2 / L4 |
|---|---|---|---|---|---|---|---|---|---|---|
| recession | exchange_wet_rec | 4.24 L | 4.16 L | 4.07 L | 0.08 L | 0.08 L | 2.1 L | 1.04 | **PASS** (d1 ≤ tol) | −3.56 / +11.85 / +9.58 L |
| recession | dS_network | 196.91 L | 196.78 L | 196.74 L | 0.13 L | 0.05 L | 2.1 L | 0.36 | **PASS** | 192.71 / 191.31 / 197.46 L |
| recession | pending | 0.10 L | 0.05 L | 0.02 L | 0.05 L | 0.03 L | 2.1 L | 0.52 | **PASS** | 2.78 / 1.27 / 0.00 L |
| recession | gap_m3 (runoff through the gap, whole run) | 2963.16 L | 2964.40 L | 2963.47 L | 1.24 L | 0.92 L | 1.0 L | 0.75 | **FAIL** (d2 > 0.6·d1 = 0.74 L and d1 > tol) | 2990.51 / 2975.04 / 2966.24 L |
| storm (no claim) | V_storm_end | 206.16 L | 206.77 L | 208.65 L | 0.61 L | 1.88 L | 2.1 L | 3.07 | pass (d1 ≤ tol) | 207.46 / 207.50 / 208.37 L |
| storm (no claim) | exchange_wet_storm | 65.24 L | 78.38 L | 86.76 L | 13.14 L | 8.37 L | 2.1 L | 0.64 | fail | 69.39 / 80.70 / 87.92 L |
| storm (no claim) | exchange_dry | 0 | 0 | 0 | 0 | 0 | 2.1 L | — | pass | 0 / 0 / 0 |
| storm (no claim) | runoff (whole run) | 3350.30 L | 3352.11 L | 3351.28 L | 1.81 L | 0.83 L | 1.0 L | 0.46 | pass | 3376.98 / 3362.37 / 3353.69 L |

**C1″ FAILS as registered, on one of the four recession quantities.** The registered prediction (PASS for
exchange_wet_rec and dS_network; pending and gap_m3 uncertain) is met on the three that pass: under the loop the
recession exchange is the same number at every level (4.24 / 4.16 / 4.07 L — W4b-1c's three levels spanned 15 L
and changed sign), the network storage change agrees to 0.2 L and the pending volume to 0.1 L. gap_m3 misses the
trend clause at 1 L on 2.96 m³ (0.04 %): the three levels are 2963.2 / 2964.4 / 2963.5 L, not monotone, at the
level W4b-1c's schedule probe put the runoff noise floor (≤ 1 L, L2p) — the C1″ tolerance excludes that term by
registration ("stricter than C1′"), so the miss stands as registered and is read as the noise floor, not a trend.
The storm set, reported without a claim: the storm-side wet exchange still grows with refinement (65 → 78 → 87 L;
W4b-1c 69 → 81 → 88 L, the same sequence within 1–4 L) — the interface loop did not touch the storm's chunk
dependence, which is the capture timing (W4b-1e's item), as expected of a package that changes the wall coupling
only; the storm-end storage and the runoff are within tolerance without a trend.

### 8.7 Diagnostic readings (prereg §3, no claim)

| Reading | W4b-1d | W4b-1c (Picard) | Band |
|---|---|---|---|
| V2b's arrest ΔQ_gap [m³], L1f / L1 / L2 / L4 | 0.1786 / 0.2049 / 0.2053 / **0.2052** | 0.1775 / 0.1947 / 0.2022 (L1 / L2 / L4) | [0.157, 0.167] — **above** at every level |
| V2's ΔQ_gap at L1 [m³] | 0.2011 | 0.1840 (L1), 0.1966 (L4) | [0.189, 0.231] — inside |

The interface loop removes the chunk dependence W4b-1c located (the one-chunk capture lag; §0 of that record): the
loam pad's arrest at L1 (0.2049) is what W4b-1c reached only at L4 (0.2022), and L2 / L4 add 0.4 / 0.3 mL: converged
across the three levels to 0.4 mL where W4b-1c's spread was 25 mL. It lands where the W4b-1c sequence was
converging — above the band. Diagnostic only: capture timing (W4b-1e) and the host geometry
(W4b-1f) are pending, and nothing here is a validation reading.
