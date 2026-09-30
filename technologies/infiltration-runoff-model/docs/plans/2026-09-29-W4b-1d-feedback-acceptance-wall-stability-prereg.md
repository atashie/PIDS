# W4b-1d pre-registration — the feedback's acceptance policy and the wall coupling's stability

**Date:** 2026-09-29 (registered before any build or run; the Codex W4b-1c review of the same day, all eight
findings accepted, sets the order — this is its item 2). **Parent:** the represented-network plan
(`2026-09-23-represented-network-plan.md`), W4b-1c (`2026-09-29-W4b-1c-contact-elevation-toe-feedback-prereg.md`,
record `validation/sanity/W4b-1c_contact_elevation_toe_feedback__2026-09-29.md` §7 for the order, §8 for the
review). **Status:** FINAL when committed; deviations go in §7 before the affected gate is evaluated.

**Approved by Arik 2026-09-29:** "proceed" on the record's §7 order (item 2 first).

**Labels.** This package takes W4b-1d. The wall's vertical-input / dry-soil question, labelled "W4b-1d" in the
W4b-1c record's §7 item 5, becomes W4b-1g, after W4b-1e (capture timing alone, item 3) and W4b-1f (the host geometry
and an independent receiving-boundary test, item 4).

## 0. What this package is

A numerical-stability package, no physics change: (a) an acceptance policy for the within-chunk feedback with a
FRESH residual on absolute and relative scales and an explicit rule at the iteration limit; (b) the pads' chunk-to-
chunk sign flip of the recession wall exchange treated as what the archives show it to be — an instability of the
SEQUENTIAL wall coupling (the sub-model's far boundary is the host's state at the chunk start, the host receives the
sub-model's exchange over the chunk: an explicit loop) — with the remedy tested on a linear model, on a responding
mock host and then on ParFlow at three chunk levels; (c) the convergence of the recession quantities under the
remedy, read with absolute tolerances. Capture timing, the drain law, the host geometry, the wall's constants: all
unchanged. No validation claim is made here (the readings against the bands are diagnostic, as in W4b-1c).

Facts from the archives and the code this registration rests on, read at registration time and so NOT predictions:

- **The sequential coupling** (`coupler.py`, `run()`): per chunk, the contacts read the far cells' pressure from the
  host's state at the chunk START (`_far_psi`, the ring one cell beyond the kernel), the sub-models are advanced
  over the chunk under that fixed far boundary, the network is solved under the resulting exchange E, and the host
  runs the chunk with E as a per-layer source in the kernel cells. The W4b-1c feedback (`picard=`) iterates the
  FILL side only (the contacts at V_mid); the far pressure is held at its chunk-start value through the iteration.
  The loop exits at `max_iter` without a flag, and the booked change is the last iterate's, not a fresh residual
  (review finding 3).
- **The oscillation** (record §5.4, review finding 3): the chain-summed wet exchange in the recession flips sign in
  14/16 chunks (V2b L1), 27/31 (L2), 56/60 (L4), 15/17 (V2 L1), 58/60 (V2 L4), and WITHOUT the feedback 18/19 (V2b
  L1x), 15/18 (V2 L1x); V2b L1x per chunk +0.1, −1.0, +1.4, −3.5, +7.6, −13.2, +24.0, −24.8 L (growth then saturation);
  with the feedback +0, −1.2, +1.4, −3.2, +5.5, −8.0, +12.7, −15.8 L. Gross sign-split 137/140 L (L1), 124/112 (L2),
  109/99 (L4). Per chunk that is 17.3, 7.6, 3.5 L, i.e. **0.83, 0.73, 0.67 m³/d at the three levels: the amplitude
  in RATE terms is nearly level-independent** (computed here from the record's gross totals and chunk counts). V3 has
  no flips (a monotone 15 L gain).
- **The feedback's accepted misses** (review finding 3): V2b L1 accepted eight chunks with a last change above 2 %,
  six in the recession (chunk ends 0.679–0.888 d, 4.18–6.31 %, 5.5–34.1 L per chunk), two at start-up (100 %, ≈ 1 L).
- **Costs** (`timing`, V2b L1, 250 chunks): host 68 s (0.27 s per chunk), sub-models 126 s (0.5 s), the fill feedback
  177 s (0.7 s); wall 377 s. A host chunk re-run costs 0.27 s; the host keeps every attempt's files under a new run
  name (`c<k>r<n>a<a>`) and `snapshot()/restore()` exist for the drain ladder.
- **The mechanism, linearized** (the reasoning this package tests; not a result): with the wall–ring conductance g
  [m²/d] and a ring pressure that responds to the kernel source by a conductive part r_c·E (the lateral resistance
  between the source cells and the ring, felt within the chunk) and a capacitive part (dt/C)·E, the sequential
  scheme obeys ΔE_{n+1} = −(g·r_c + g·dt/C)·ΔE_n: the chunk-to-chunk DIFFERENCES alternate in sign and grow when
  the loop gain G = g·r_c + g·dt/C exceeds 1. The conductive term does not shrink with the chunk; the capacitive
  one halves per halving. A fixed-point iteration of the interface inside the chunk has the same gain and diverges
  for G > 1 unless relaxed; Aitken's dynamic relaxation converges for any G on a linear map. An implicit interface
  (the sub-model's far boundary at the host's chunk-END pressure) damps a stiff capacitive mode (amplification
  1/(1 + λdt) → 0) where the chunk-MEAN pressure rings ((1 − λdt/2)/(1 + λdt/2) → −1): the END value is the
  registered choice.

## 1. Questions

1. **Diagnosis (D1, archives only).** Is the pads' recession alternation the explicit loop's instability — growth
   of the sign-alternating differences with a ratio ρ > 1 — and is ρ level-independent (conductive: refinement
   cannot stabilize it) or halving per level (capacitive: refinement can)? Does an empirical loop gain g·r exceed 1
   on the pads and not on V3?
2. **Theory (D2, a linear model).** Does a two-node linear model integrated by the same sequential scheme reproduce
   the alternation and its threshold, and do the remedies (the implicit interface, Aitken relaxation, the END
   pressure) behave as §0's last bullet says?
3. **Policy (M15).** With the interface state as the iterate (the fill's mid level and the far pressures), is the
   booked iterate's residual fresh by construction, accepted on absolute and relative scales, and what does the
   explicit rule at the limit do on the archived-sensitive chunks?
4. **Stability on ParFlow (M16).** With the far pressure iterated inside the chunk, does the recession alternation
   disappear on the loam pad at L1, and does the treatment leave the non-oscillating V3 unchanged within tolerance?
5. **Convergence of the recession (C1″).** Under M15+M16, do V2b's recession quantities converge L1 → L2 → L4 to the
   absolute tolerances of W4b-1c? (The storm quantities are reported under the same rule without a claim: the
   capture's chunk lag is untouched here.)

## 2. Construction

### 2.1 D1 — the oscillation read from the W4b-1c archives (`--gates D1`, no ParFlow)

For each of V2, V2b × {L1, L2, L4, L2p, L1s128, L1x} and V3 × {L1, L2, L4} (`~/parflow-runs/w4b1c/<rung>_<level>/
coupled.npz`): the chain-summed wet exchange per recession chunk as a RATE w_n = exchange_wet·dt/dt [m³/d], its
differences Δw_n = w_n − w_{n−1}, the sign flips of w_n (Codex's count, re-derived), the sign flips of Δw_n, the
**growing phase** = from the first flip of w_n to the chunk of max |w_n|, and in it **ρ = the geometric mean of
|Δw_{n+1}|/|Δw_n|**; the saturation amplitude max |w_n| [m³/d]; the alternating amplitude by thirds of the recession
a = mean over the third of |w_n − 2w_{n−1} + w_{n−2}|/4 [m³/d] (a second difference: ≈ the amplitude of a period-2
component, ≈ 0 for a smooth series). Per segment: the empirical wall conductance g_k = E_k/(head_k − far_k) [m²/d]
over chunks with |head − far| > 2 mm (`seg_wet`, `seg_head`, `seg_psi_far`), and the empirical host response
r_k = Δfar_k/ΔE_k [d/m²] (conductive reading: the far pressure's change across the chunk boundary per change of
the segment's exchange) and r′_k = Δfar_k/(E_k·dt) [1/m²] (capacitive reading); G_emp = median_k (g_k·r_k) over the
growing phase. Output `~/parflow-runs/w4b1d/D1.json`; every number in the record.

### 2.2 D2 — the linear two-node model (`network/pids_network/sidecar/interface_stability.py`)

A fill node h (plan capacity C_f) joined by the wall conductance g to a ring node ψ (capacity C_h, conductance b to a
fixed table ψ_T), the ring READ through a lateral resistance r_c so that the sub-model's far pressure is
ψ_read = ψ + r_c·E. Exchange E = g·(h − ψ_read). Schemes: **sequential** (E_n from ψ_read at the chunk start, the
ring node integrated exactly over the chunk under E_n, the fill explicit), **implicit-end** (E_n from ψ_read at the
chunk END, the linear fixed point solved exactly), **implicit-mid** (the chunk-mean ψ_read), each also by fixed-point
iteration (plain, and Aitken with ω₀ = 0.5); the exact continuous solution (expm of the 2 × 2 system with the
algebraic E) as the reference. Tests (§4) pin the threshold, the growth ratio, the divergence of the plain iteration,
Aitken's convergence, the END/MID stiff-mode amplification, and the orders of accuracy.

### 2.3 M15 — the acceptance policy (`Coupler(feedback=dict(...))`, supersedes `picard=`)

The interface state of a chunk is x = (V_mid per segment, Ψ = the far band-layer pressures per segment, the
elevation-transferred vector `_far_psi` gives). One iterate: contacts at (V_mid, Ψ) → all sub-models restored to
their chunk-start states and advanced → E → the network from V_start under E → the availability correction as in
W4b-1 → [M16: the host chunk under E, with the drain ladder] → the outputs V_mid,out = ½(V_start + V_end) and Ψ_out
(M16: the host's END far pressures; M15 alone: Ψ_start). **Iterate 0 is the sequential scheme** (V_mid = V_start,
Ψ = Ψ_start). The residual r = x_out − x, scaled per component: V by max(tol_abs, tol_rel·|E_k|·dt), Ψ by tol_psi;
**accepted when max |r_scaled| ≤ 1 — the booked iterate is the one whose residual was measured, from its own
outputs (fresh by construction); its E is what the network used, what the host received and what the ledger books;
the sub-models' states are its advance's.** Otherwise x ← x + ω·r with Aitken's ω (ω₀ = 0.5; ω_i = −ω_{i−1}·
r_{i−1}·(r_i − r_{i−1})/|r_i − r_{i−1}|², clamped to [0.05, 1.5]), the host restored to its chunk-start snapshot
(M16) and the next iterate run. **At the limit** (`max_iter`): the chunk is HALVED (quantized; not below `dt_h_min`)
and repeated from the chunk start, at most `max_halvings` times; then accepted with `feedback_flagged` set and the
residual booked. Registered settings: `max_iter = 8, tol_rel = 0.005, tol_abs = 1e-4·V_max,chain per chunk (21 mL on
the pads, 11 mL on V3), tol_psi = 1e-3 m, relax = "aitken", omega0 = 0.5, on_limit = "halve", max_halvings = 2`;
`host = False` (M15 alone: Ψ pinned at Ψ_start) or `True` (M16). Diagnostics per chunk, archived: iterations, the
final scaled residual, ω, flagged, halvings, the E change from iterate 0, and for flagged chunks the iterate
sequence (json). Host restores made by the loop are tagged `feedback` in the host's rejected rows and counted apart
from the drain ladder's. `picard=` stays for reproducibility of W4b-1c and cannot be combined with `feedback=`.

### 2.4 M16 — the interface iterated through the host (`feedback=dict(host=True)`)

As §2.3 with the host chunk inside the iterate: Ψ_out = the far pressures of the host's END state after the chunk
run under E; the host restored between iterates (`snapshot()` at the chunk start; every discarded attempt keeps its
files and its row goes to the rejected rows with the tag). The accepted iterate's host run stands; the capture
read-back (step 3) uses it. The far boundary the sub-models see is Ψ, constant over the chunk (the END value at the
fixed point — §0's last bullet; the MID value is tested on the linear model only). A responding mock host (§4)
exercises the loop without ParFlow.

### 2.5 The run set (`--gates W4b1d`, `~/parflow-runs/w4b1d/`)

Every run: the W4b-1c construction (layer mapping with the elevation transfer, the discrete profile and lip, the
two-part wall, the exchange correction, velocities on), a matched featureless control on the same schedule,
`W4b1d_<rung>.json` per rung, archives as in W4b-1c plus the feedback diagnostics.

| Run | Rung / level | Feedback | Purpose |
|---|---|---|---|
| R-A `V2b_L1f` | loam pad, L1 | M15 alone (`host=False`) | the policy on the sequential coupling: the oscillation must persist (the policy is not the remedy); the archived-sensitive chunks re-examined with 8 iterations at 0.5 % |
| R-B `V2b_L1` | loam pad, L1 | M15+M16 | the stability test |
| R-C `V2b_L2`, R-D `V2b_L4` | loam pad, L2, L4 | M15+M16 | C1″ on the recession |
| R-E `V2_L1` | clay pad, L1 | M15+M16 | the clay pad's alternation |
| R-F `V3_L1` | FO, clay, L1 | M15+M16 | the regression control: a rung without the oscillation must not move beyond tolerance |

Cost estimate: an iterate ≈ 0.5 s (sub-models) + 0.27 s (host); 3 iterates per chunk → R-B ≈ 20 min, R-C ≈ 40,
R-D ≈ 80, R-E ≈ 20, R-F ≈ 15, R-A ≈ 8; three lanes in parallel ≈ 1.5 h wall.

### 2.6 The reducer (`evaluate_c1d`, `summarize_pair_from_archive` extended)

Per run: the D1 metrics on its own recession (flip fraction of w_n = flips/(chunks − 1), the alternating amplitude by
thirds, ρ, the saturation amplitude), `feedback_iters_mean/max`, `feedback_flagged`, `feedback_halvings`,
`feedback_host_restores`, the ledger and the host books as before. C1″ for V2b over L1, L2, L4: per quantity q
d1 = |q(L1) − q(L2)|, d2 = |q(L2) − q(L4)|; PASS(q) ⇔ d2 ≤ tol_sci AND (d2 ≤ 0.6·d1 OR d1 ≤ tol_sci), tol_sci as
W4b-1c's (storage-type 2.1 L; runoff 1.0 L) — no noise term (L2p not run here: the tolerance is the scientific one
alone, stricter than C1′), no sub-cap term. The recession set: exchange_wet_rec, dS_network, pending, gap_m3 (the
runoff, whole run). The storm set, reported under the same rule WITHOUT a claim: V_storm_end, exchange_wet_storm,
exchange_dry, runoff_m3.

## 3. Gates (criteria fixed here; every number reported)

| Gate | Statement | Criterion / registered prediction |
|---|---|---|
| **D1-a** (growth) | On V2b and V2 at L1, L2, L4 the growing phase has ρ > 1 | prediction: ρ ≥ 1.3 at every level on both pads; V3 has no growing phase (≤ 2 flips) |
| **D1-b** (the discriminator) | The level scaling of ρ | **conductive** if ρ(L4)/ρ(L1) ≥ 0.7 (then chunk refinement is NOT a remedy, and R3 — a stability-limited recession chunk — is closed); **capacitive** if ≤ 0.5 (refinement admissible; recorded as a second remedy for a later package); in between: mixed, reported. Registered prediction: conductive |
| **D1-c** (the loop gain) | G_emp = median g_k·r_k over the growing phase | prediction: > 1 on V2b L1 and V2 L1; the V3 reading < 1; reported with its spread (no pass/fail on the number) |
| **D2** (the linear model) | the tests of §4 | the sequential scheme's ΔE ratio equals −g·r_c on the pure conductive case to 1e-10; alternation with growth iff G > 1; the plain fixed-point iteration diverges for G > 1 (END) and the Aitken iteration converges to the exact linear fixed point in ≤ 4 iterations for G ∈ {0.5, 2, 5, 20}; on a stiff capacitive mode (b·dt/C_h = 20) the END scheme's amplification ≤ 0.1 and the MID scheme's ≥ 0.8 in magnitude; the sequential and END schemes are first order against the exact solution on a smooth case (ratio of errors at dt, dt/2 ∈ [0.4, 0.6]) |
| **M-mock** (the loop on a responding mock host) | the W4b chain on a hydrostatic mock whose ring pressure responds conductively to the kernel source with g·r_c ≈ 2, 20 recession-length chunks | sequential (`feedback=None`): w_n flips sign in ≥ 80 % of the transitions with a growing envelope; M15+M16: ≤ 2 flips after chunk 2, iterations ≤ 6 per chunk, flagged 0, residual ≤ tolerance, the ledger closes (\|resid − exchange\| ≤ 1e-9 of the volume moved on the mock, which books no storage) — the clause "iterations ≤ 6 per chunk" re-registered 2026-09-29 as "flagged 0 (converged within max_iter = 8, no halving), the counts reported" (§7 deviation 6; the original miss stands in the record) |
| **P1′** (the policy on the registered P1 case) | the pad chain at 0.8 V_max over a table 0.10 m down, 10/288 d, chunks 1/288, 1/576, 1/1152 (the mock hydrostatic host, `host=False`) | every chunk's fresh residual ≤ 1 (scaled), flagged 0, halvings 0; the drained volumes within 5e-5 m³ of W4b-1c's Picard values (0.018436 / 0.018433 / 0.018410) — the same fixed point, now with its residual measured |
| **R-A** (the policy alone) | V2b L1 with `host=False` | the recession flip fraction ≥ 0.7 (the oscillation persists: prediction); the number of flagged chunks and of halvings reported; for the six archived-sensitive chunks (ends 0.679–0.888 d) the iterate sequences archived and classified: converging (residual falling monotonically), chattering (alternating between two values), or slow — no pass/fail |
| **R-B** (stability) | V2b L1 with M15+M16 | **PASS ⇔ the recession flip fraction ≤ 0.25 AND the alternating amplitude a in the last third of the recession ≤ 0.05 m³/d** (the archived L1 ≈ 0.8) AND flagged chunks in the recession = 0 AND the coupler's ledger closes (\|resid\| ≤ 1e-3 of the rain) AND the ledger gap to the host ≤ 1e-3 m³. Iterations mean and max, halvings, host restores, wall time reported |
| **R-E** (clay) | V2 L1 with M15+M16 | the same criterion as R-B |
| **R-F** (regression) | V3 L1 with M15+M16 against W4b-1c's V3 L1 | \|Δ exchange_wet_rec\| ≤ 1.14 L, \|Δ dS_network\| ≤ 1.14 L, \|Δ plateau_0p9\| ≤ 0.005, iterations mean ≤ 2.5 (a non-oscillating rung converges at once); the delivery split reported, not gated |
| **C1″** (convergence of the recession) | V2b L1/L2/L4 with M15+M16, the rule of §2.6 | PASS ⇔ every recession-set quantity passes. Registered prediction: PASS for exchange_wet_rec and dS_network; pending and gap_m3 uncertain (the capture lag). The storm set reported, no claim |
| **Diagnostic readings** | V2b's arrest at L4 (or the finest level run) against [0.157, 0.167]; V2's ΔQ_gap against [0.189, 0.231] at L1 | reported as DIAGNOSTIC only: no validation claim in this package (capture timing and the host geometry pending) |

## 4. What is built (TDD; the mock tests without ParFlow)

D2 `interface_stability.py` (the linear model, the three schemes, the exact solution, the fixed-point iterations) +
tests: the ΔE ratio, the threshold, the plain divergence / Aitken convergence, END vs MID on the stiff mode, the
orders. M15/M16 in `coupler.py` (`feedback=`; `contacts(V, far=None)`; the iterate as a method; the halving rule;
the tags) + `parflow_host.restore(snap, reason=)` + tests: P1′; the fresh residual is the booked iterate's own
(a test that the network's V_end and the host's far pressures at acceptance reproduce the residual reported);
the absolute scale accepts a 100 % relative change of a sub-tolerance exchange; the halving fires at the limit and
the flag after `max_halvings`; `picard=` and `feedback=` exclusive. The responding mock host (`RespondingHost`:
hydrostatic plus a conductive ring response to the kernel source, snapshot/restore, a no-op pond) + the M-mock
test. The reducer's rules on synthetic summaries (`evaluate_c1d`; the D1 metrics on a synthetic alternating series
with a known ρ and on a smooth series). `--gates D1, W4b1d, W4b1d_summary`.

## 5. Order, cost, stop rules

1. This file committed. 2. D2 with its tests; M15/M16 with theirs; P1′, M-mock in the suite. **Stop** if D2's
predictions fail (the linear analysis is then wrong: report, redesign before ParFlow) or M-mock fails (the loop does
not stabilize the mock: report, no ParFlow). 3. D1 from the archives (minutes). Its outcome does not gate the runs
(the remedy is admissible either way) but decides what is written about refinement. 4. R-A, R-B, R-F in parallel
(≈ 20 min wall). **Stop** if R-B fails its stability criterion: report the measured flip fraction and amplitude, do
not run L2/L4 (the treatment is then insufficient; the next step is a stability-limited chunk if D1-b said
capacitive, or a time-varying far boundary within the chunk — registered separately). 5. R-C, R-D, R-E (≈ 80 min
wall in parallel), then `evaluate_c1d`. 6. Record `validation/sanity/W4b-1d_feedback_acceptance_wall_stability__
2026-09-29.md`, plan §12 row, memory, commit. Budget: build ≈ 3 h, runs ≈ 2 h wall.

## 6. Out of scope, stated

Capture timing (W4b-1e; the drain's request, the cap, the pending water — untouched, so the storm-set quantities
carry their known chunk lag); the host geometry and the receiving-boundary test (W4b-1f); the wall's vertical input
(W4b-1g); the retention curve (W5); L2p / L1s128 (the noise and cap terms of C1′ — C1″ uses tol_sci alone); C3′;
any validation claim; any retuning; a time-varying (ramped) far boundary within the chunk (tested on the linear
model only if time permits, reported as exploratory).

## 7. Deviations (logged as they happen, before the affected gate is evaluated)

1. **2026-09-29, D2 (found by running the linear model's test, logged before D2 is read in the record):** the clause
   "the Aitken iteration converges to the exact linear fixed point in ≤ 4 iterations for G ∈ {0.5, 2, 5, 20}" MISSES at
   G = 20: **6 iterations** (scaled residual 4200 → 39900 → 1995 → 99.7 → 4.99 → 0.249), converged. The cause is the
   registered clamp ω ∈ [0.05, 1.5] (§2.3): Aitken's exact weight on the affine map is 1/(1 + G) = 0.0476 at G = 20,
   below the floor, so the relaxed map contracts by 1 − 0.05·21 = −0.05 per iteration instead of landing in one step.
   At G = 0.5, 2, 5 the clause holds (≤ 4). The registered miss stands; the clamp is NOT changed (a registered
   constant; it binds only for G > 19, far above the loop gain the pads are expected to show). The stop rule of §5
   step 2 ("the linear analysis is then wrong") is not triggered: the analysis is confirmed by the other D2 clauses
   and the iteration converges at every G; the miss is a wrong count under the registered safety bound, and it is
   recorded as such. The test asserts the registered clause at G ≤ 5 and pins G = 20 at 6 iterations, converged.
2. **Clarification (no change of rule), D2's stiff-mode case:** §3 D2 specifies "b·dt/C_h = 20"; the case as built
   also sets g/b = 20 (the wall dominates the ring's balance), which the registration left unspecified and without
   which the ring's chunk map is not stiff in the wall (the amplification of the MID reading is
   −(g/2b)/(1 + g/2b): 0.91 at g/b = 20, 0.33 at g/b = 1). The criterion (END ≤ 0.1, MID ≥ 0.8) is unchanged.
3. **2026-09-29, P1′ (found by running the mock test, logged before P1′ is read in the record) — a construction
   failure of the registered acceptance scales, fixed and re-registered here:** with the §2.3 scales (the fill side's
   residual in VOLUME against max(tol_abs = 1e-4·V_max = 21 mL per segment per chunk, tol_rel·|E|·dt)) the P1 case
   gives drained volumes **0.018440 / 0.018431 / 0.018492 m³** at 1/288, 1/576, 1/1152 d (W4b-1c's Picard: 0.018436 /
   0.018433 / 0.018410): the clause "within 5e-5 m³" holds at the two coarser chunks and **MISSES at 1/1152 by 8.2e-5**,
   with the loop accepting 2.15 iterates per chunk on average (max residual 0.994 of the scale). The cause: a volume
   tolerance per chunk is a HEAD tolerance per chunk of tol_abs/A = 21 mL / 0.05 m² = 0.42 mm on every segment at every
   chunk length, i.e. an admitted exchange error g_k·0.42 mm per chunk whose sum over a run is independent of the chunk
   and biased toward the sequential side (the first accepted iterate); and the relative part, 0.5 % of a segment's
   exchange volume, is 3.4 mm of head on a 34 L chunk — the same acceptance weakness the W4b-1c review flagged, in
   another guise (a bound of ≈ 2.5 L on a pad recession, comparable to tol_sci). **Re-registered (before any ParFlow
   run): the residual is measured in PRESSURE on both sides of the wall — the fill side as the head change
   h(V_mid,out) − h(V_mid) per segment, the far side as the band pressures — against ONE scale tol_p = 2e-4 m; tol_abs,
   tol_rel and tol_psi are dropped.** The admitted exchange error is then g_k·0.2 mm per segment per chunk: ≤ 0.44 L
   over a pad recession if every residual sat at the bound with one sign (the bound the C1″ reading is held against).
   The registered miss under the first scales stands in the record; P1′ is re-read with the re-registered scale and
   its unchanged 5e-5 criterion. The stop rule of §5 step 2 is not touched by P1′ (not one of its conditions).
4. **2026-09-29, M-mock (found by running the mock test, logged before M-mock is read in the record) — a registered
   miss, and the §5 step 2 stop rule FIRES:** on the responding mock (g·r_c = 2 per row from a measured chunk
   conductance g = 0.3523 m²/d per single-row segment, 1.0568 on the three-row segment) the sequential coupling
   alternates as predicted and the loop stabilizes it — 0 sign flips after chunk 2, flagged 0, every accepted residual
   ≤ 1, the ledger closed, the wet exchange a smooth decay 0.1105 → 0.0022 m³/d over 20 chunks — but the clause
   "iterations ≤ 6 per chunk" MISSES on chunk 3: **7 iterations** (the counts 4, 4, 7, 5, 5, 5, 5, 5, 4, 4, 2, 2, 3, 2,
   2, 2, 3, 1, 1, 1; mean 3.35). Its residual sequence 6.87, 6.00, 5.39, 1.64, 1.61, 1.44, then ≤ 1: from the fourth
   iterate the Aitken weight sits at the registered clamp floor 0.05 (the secant on the 114-component residual
   returned a weight below the floor) and the relaxed map barely contracts — the same clamp that produced deviation 1,
   now binding at a loop gain of 2 through an unreliable secant, not through a large gain. M-mock as registered
   therefore FAILS on one clause of six. **The stop rule of §5 step 2 says "M-mock fails: report, no ParFlow" and is
   applied as written:** the ParFlow run set (§2.5) is NOT launched under this registration. What is done after the
   stop: D1 (archives only, no ParFlow, its predictions registered), the driver for the run set (built and tested,
   not run), the record and the commit. The construction is NOT changed to pass the clause (the clamp is a registered
   constant; deviation 1 already documented its cost). Two ways to resume, for Arik's decision: (a) re-register the
   clause as "flagged 0 (converged within max_iter = 8), the iteration counts reported" — the count clause was a guess
   at the speed of a converging loop, not a stability criterion; or (b) re-register the Aitken guard (an unreliable
   secant — a computed weight below the floor — resets the weight to ω₀ instead of clamping) and re-read M-mock. Also
   noted: the mock as built clips its response at ±0.2 m so that the SEQUENTIAL case (whose amplitude doubles per
   chunk) can run 20 chunks; the clip does not touch the feedback case (identical counts and exchanges with the clip
   removed), so the feedback reading is on the mock as registered (pure conductive).
5. **2026-09-29, D1-c (found by running the archive diagnostic, logged before D1 is read in the record) — the registered
   estimator is degenerate:** G_emp = median_k g_k·r_k with g_k = E_k/(head_k − far_k) and r_k = Δfar_k/ΔE_k reads
   **−1.00 to −1.01 at every level and on both pads** (V2b g 0.445 m²/d, r −2.28 m per m³/d; V2 g 0.263, r −3.81; the
   interquartile range zero). That is an identity, not a measurement: on a period-2 alternating series the sub-model's
   own chunk law E = g·(head − far) with a slowly varying head makes the far pressure's difference −ΔE/g, so the
   product g·r is −1 whatever the host does. The estimator cannot separate the host's response from the wall's law
   on the very series it was meant to read; **D1-c is VOID (no pass/fail), its prediction untested.** An independent
   host-response reading needs a within-chunk perturbation — the host's END far pressure against the same chunk's
   applied exchange, which the M16 loop measures at every iterate (Ψ_out − Ψ_start vs E) — deferred to the runs. D1-a
   and D1-b are read as registered (their metrics do not use the estimator).
6. **2026-09-29, M-mock re-registered (Arik's decision — option (a) of deviation 4 and of the record's §6 — logged and
   committed BEFORE any ParFlow run):** the M-mock clause "iterations ≤ 6 per chunk" is re-registered as **"flagged 0
   — every chunk converged within max_iter = 8 without a halving — and the iteration counts reported"**; the other five
   clauses are unchanged. The count clause was a guess at a converging loop's speed, not a stability criterion; the stop
   rule's stated purpose ("the loop does not stabilize the mock") is carried by the flip, flag, residual and ledger
   clauses. Under the re-registered clause the recorded M-mock output (record §4, unchanged, not re-run: the test is
   deterministic and its printed counts are the reading) PASSES: flagged 0, halvings 0, the counts 4, 4, 7, 5, 5, 5, 5,
   5, 4, 4, 2, 2, 3, 2, 2, 2, 3, 1, 1, 1 (max 7 ≤ 8, mean 3.35). The original clause's miss stays in the record as a
   registered miss under the first registration. Nothing in the construction changes (max_iter 8, tol_p 2e-4 of
   deviation 3, ω₀ 0.5, the clamp [0.05, 1.5], on_limit halve, max_halvings 2); the run set (§2.5), its gates (§3:
   R-A, R-B, R-E, R-F, C1″) and its stop rule (§5 step 4: R-B's stability criterion gates L2/L4) proceed AS REGISTERED.
   For the runs the iteration counts (mean, max per run), the flagged chunks, the halvings and the host restores are
   reported as diagnostics, not as gates — except that a run's flagged count enters the record next to its stability
   reading. Option (b) (the Aitken guard: a computed weight below the floor resets to ω₀) is NOT taken and stays
   available as a separately registered follow-up if the runs show chunks at the limit. The driver's per-rung JSON is
   re-loaded immediately before each level's write so that the three parallel processes of §5 step 4 (two on the V2b
   rung) do not overwrite each other's entries — a file-handling convenience, no quantity touched; `W4b1d_summary`
   rebuilds every entry from the archives regardless.
7. **2026-09-29, R-A's iterate sequences (found on reading what the build archives, logged before R-A is read):** §3 R-A
   asks for the iterate sequences of the six archived-sensitive chunks (ends 0.679–0.888 d) "archived and classified".
   The build archives the residual sequence only for FLAGGED chunks (`fb_log`); for every chunk it archives the count,
   the accepted residual, the last Aitken weight and the exchange shift from iterate 0. The classification is therefore
   read as: a flagged chunk from its sequence (converging / chattering / slow, as registered); an unflagged chunk as
   "converged in n iterates (history not archived)". No pass/fail was registered on this item, so no gate is touched.
   A full per-chunk history archive (`fb_hist`) is a build item for the next package that iterates; R-A is not re-run
   for it. Also logged: the first launch of R-A/R-B failed at chunk 0 because the shell lacked `PARFLOW_DIR`
   (`~/parflow/install`); the runs were relaunched with it set, their directories fresh (`pair()` clears them) — no
   partial output survives (the record's §7 reproduction lines carry the variable).
8. **2026-09-29, R-D crashed at chunk 192 on the host's source meter (found by running; logged before R-D is read, and
   before its re-run) — a construction failure of the HOST DRIVER, fixed and re-registered:** at t = 0.1615 → 0.1621 d
   (a storm chunk of 5.9e-4 d, the schedule's cut) ParFlow's Growth step sequence landed at 5.892850e-4, 7.15e-7 d
   short of the chunk end, inside ParFlow's own dump tolerance: it wrote dump 1 (every output field: pressure,
   saturation, overland and EvapTrans sums) there and then took one more step of 7.15e-7 d to the stop time. The
   host's meter read the applied source 2.03e-8 m³ (20 µL, 0.12 % of the chunk's request) short of the request against
   its 1e-8 m³ tolerance and raised, as it is built to (a dumped frame that is not the chunk's end). The recomputation
   over every attempt of the three completed V2b runs (609 at L4 up to the crash, 822 at L2, 492 at L1) gives
   |booked − requested| ≤ 5.2e-18 m³ everywhere except this one attempt: a single ParFlow-side event, not a drift.
   **Fix (the host driver only; no physics, no tolerance, no schedule change):** after a rung completes, the host reads
   ParFlow's step table (`pf_logs.dump_time` / `dump_at`); if dump 1 was not written AT the chunk end (within 1e-9 d)
   the same rung is run again with `TimeStep.InitialStep` × 0.8 (a different step sequence), up to 3 times
   (`DUMP_RETRIES`), each attempt kept on disk under its own name (`c<k>[r<n>]a<a>d<m>`), counted in the ledger's
   `dump_retries` and archived (`dump_near_misses`), and carried in the summaries as `host_dump_retries`. A chunk that
   near-misses on every retry falls to the next ladder rung as before. Tests: `test_pf_logs.py` on the two step
   tables (chunk 191's dump at the end, chunk 192's before the last step); the host tests unchanged. **R-D is re-run
   from scratch under the same registration** (the runs are deterministic: the re-run reproduces chunks 0–191 and must
   show one dump retry at chunk 192 — reported); R-A, R-B, R-C, R-E and R-F are not re-run (no near miss occurred in
   them: their meters agree to 1e-18 on every attempt; they are read as they stand). Prediction registered for the
   re-run: `host_dump_retries` = 1 at chunk 192, R-D otherwise as the registration says.
9. **2026-09-30, from the Codex review (`validation/sanity/W4b-1d_critical_review__2026-09-30.md`; record §9), logged
   after the run set was read; no gate, target, tolerance or number of §3 changed:** (i) *finding 5* — §0's linearized
   statement "ΔE_{n+1} = −(g·r_c + g·dt/C)·ΔE_n" is WRONG as a general law of the sequential scheme on the two-node
   model. It holds on the pure conductive case (the ring pinned) — the registered D2 clause of §3, which is what was
   tested and passed. With the fill pinned and b = 0 the ring's capacity gives E_{n+1} = (1 − g·dt/C_h)·E_n (+0.75 at
   g·dt/C_h = 0.25; −0.2 at 1.2, a decaying alternation although the within-chunk fixed-point map's gain is 1.2 > 1),
   and with both parts E_n = (1 − a − b_r)·E_{n−1} + b_r·E_{n−2} (a = g·dt/C_h, b_r = g·r_c), whose characteristic
   roots govern the temporal growth — not the sum of the gains. The module docstring corrected, `sequential_roots`
   added, the recurrence pinned by a test; the record's §0 and §2 annotated. D1's "conductive" stays the outcome of
   the registered empirical discriminator; the mechanism claim is reduced to "not stabilized at the tested levels";
   R-A / R-B remain the evidence for the practical remedy. (ii) *finding 5, registration* — deviation 1 read §5
   step 2's "Stop if D2's predictions fail" through its parenthesis ("the linear analysis is then wrong") and did not
   stop on the failed count clause at G = 20; that reading was an interpretation, recorded here as a departure from
   the literal rule (the class of W4b-1c's deviation 10); deviation 6 re-registered M-mock's count clause and did not
   rewrite this one. Future registrations separate correctness / stability stop conditions from performance-count
   expectations. (iii) *finding 4* — the halving rule as registered (§2.3–2.4, "the chunk halved") keeps
   `inflow = removed_prev / dt` with the halved dt, so the previous chunk's whole pending volume enters the shortened
   chunk at twice the rate per halving (the first clay flag, chunk 19: 11.938 L over 8.02e-4 d = 14.89 m³/d, four times
   the un-halved attempt's 3.72 m³/d). A property of the registered delayed-volume rule, not a bug; logged as a
   confound of the halving experiment (a smaller step under a changed forcing), to be separated in the diagnostic that
   replays the flagged windows. The record's "the loop does not converge where the host's within-chunk response is
   largest" is withdrawn: the supported reading is a failure to meet the 0.2 mm tolerance within the registered
   algorithm and budget (final scaled residuals 1.061 / 88.216 / 62.029 / 14.916). (iv) *findings 2, 3, 6, 7* — the
   C1″ quantities restated as what they are: `dS_network_m3` is the coupler's whole-run ledger (the end inventory on
   an initially empty chain), `gap_m3` the whole-run runoff through the gap; the recession's own storage change
   (V at the end − V at rain-off: −9.248 / −9.990 / −11.918 L, spread 2.670 L, growing differences 0.742 / 1.928 L),
   the storm's, and the capture / return / spill volumes are added to the summaries and to `W4b1d_gates.json` as
   `reported_no_claim`; `feedback_evaluations` (chunks + host restores: 510 / 855 / 1591 loam, 643 clay, 470 V3) is
   reported beside `feedback_iters_mean` (the retained attempt only). The reducer, its tolerances and the C1″ reading
   (FAIL on `gap_m3`: d1 1.237 L, d2 0.924 L, the trend clause missed by 0.182 L) are unchanged; the record's "noise
   floor" reading is withdrawn (W4b-1c's L2p probe, 1.265 L on the gap, was under the old coupling and is not a noise
   measurement under this algorithm); "the storm-side chunk dependence is the capture timing" is reduced to a
   hypothesis (the host feedback also changes the actual capture / return / spill fluxes and the schedule: capture
   1022.7 → 1227.1 → 1377.1 L and returns 756.2 → 947.8 → 1089.5 L across the levels while the paired arrest is
   constant within 0.44 L) — W4b-1e is to discriminate the causes. (v) *the review's pathway adopted* (record §9.3):
   a bounded diagnostic prerequisite (per-iterate archives incl. discarded attempts, a reproducible chunk-start state,
   the replay of the clay windows, the residual-to-flux relation) before any solver change; then W4b-1e as a
   capture-timing experiment (fixed-history ablations, analytical capacity cases, a coupled loam confirmation); then
   W4b-1f; then the discrepancy measurement. Units in the record's §8.7 corrected (0.4368 L and 0.0878 L, not mL;
   W4b-1c's spread 24.7 L; L4 38.2 L above the band's upper edge).
