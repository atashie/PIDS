# W4b-1d — the feedback's acceptance policy and the wall coupling's stability: BUILT, MOCK-GATED, STOPPED AT THE REGISTERED STOP RULE (2026-09-29)

**Pre-registration:** `docs/plans/2026-09-29-W4b-1d-feedback-acceptance-wall-stability-prereg.md` (committed `d53c00b`
before any build; §7 deviations 1–5 logged as they were found, each before the affected gate was read). **Runs:**
`~/parflow-runs/w4b1d/D1.json` (archives only). **No ParFlow run was made** (§4 below). Every number here is read from
the named test output, the D1 json or the linear model's own evaluation (§7 reproduces them).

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
.venv/bin/python -m pytest network/tests/test_w4b1d_stability.py -q -o addopts="" -s     # D2, D1 metrics, P1', M-mock (≈ 4 min)
.venv/bin/python parflow/cases/w4b_ladder.py --gates D1 --out ~/parflow-runs/w4b1d          # D1 from ~/parflow-runs/w4b1c (seconds)
.venv/bin/python -m pytest network/tests -q -o addopts=""                                     # the network suite (unchanged paths)
(cd parflow/cases && ../../.venv/bin/python -m pytest -q -o addopts="")                       # the cases suite
```
The D2 table of §2 is the test file's own evaluations (`TwoNode` calls with the parameters stated); the M-mock table
of §4 is the test's printed output; §5 is `D1.json` verbatim.
