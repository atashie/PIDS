# W4b-2c pre-registration — the short continuation: the water-limited contact with an admissible correction wall (M34) through ponding onset, rain-off and rewetting on the dry-loam windows, with a tighter-tolerance arm and common endpoints

**Date:** 2026-10-13, registered before any build or run.

**Parent:** the W4b-2w record (`validation/sanity/W4b-2w_water_limited__2026-10-13.md`, §7) and the W4b-2e record §10.7 (the
Codex W4b-2e review's pathway). This package is the pathway's step 5:
- "A short continuation: several subsequent chunks, plus controlled transitions out of water limitation, rain-off and
  rewetting, compared at registered common physical endpoints. Evidence: no repeated empty-branch failure, an acceptable
  cost, and integrated transfers stable under a tighter interface tolerance."

It carries the three items of the W4b-2w record §7:
1. the correction's timing (finding 1; deviation 2's option (c)(ii));
2. the wet part's soil-to-fill direction (W4b-2w prereg §8-3);
3. the ownership, lag and solver-tolerance conventions of §8-1 and deviation 2, at 1e-12 m³.

**Approved by Arik 2026-10-13:** "proceed with the next step", on the W4b-2w landing report that ended: "Your call: the
next step. The registered next step is the short continuation … I'd register it to fix the correction's timing first, or
at least test it there, since its depletion chunks are where T7c failed."

**Status:** FINAL when committed. Deviations go in §7 before the affected gate or reading is evaluated. §7 deviation 1
(2026-10-13, during B, before any test was written). **Landed 2026-10-13** (`validation/sanity/W4b-2c_continuation__2026-10-13.md`): B passed as
registered; I passes; FO reads "admissible, stable continuation", RC "admissible, not stable" (1.29 % at t_c); P1–P5, P8, P10
hit, P6, P7, P9, P11 miss.

**Label.** W4b-2c ("the continuation"). One correction candidate (M34), a setting that is off by default, run with WL
(M32) as landed. **W4b-2 does not pass and W5-i is not readable; both stand.** No W4b-2, W5-i, W4b-2n, W4b-2e or W4b-2w
gate or reading is re-read. The 0.95 clamp is not used.

**Archive:** `~/parflow-runs/w4b2c/` (fresh). The W4b-2n, W4b-2e and W4b-2w archives are read only. Units as W4b-2w: m³
unless stated; 1 L = 1e-3 m³; 1 mL = 1e-6 m³; rates in m³/d; pressures in m; a scaled residual is a pressure over the
arm's tol_p.

**Not in this package:** the resolved first-wetting comparison and the ladder (step 6); any physical accuracy claim; a
timed exchange in the network solve; a σ term for the wet part's gain; the event budget, the featureless tolerance pair
and W5 (independent; registered separately).

## 0. What this package is

W4b-2w made "empty, with supply" an admissible state at exact zero on the dry-loam windows, up to D's window ends
(0.065968 d FO, 0.062496 d RC). No coupled dry-loam run has gone further:
- W4b-2's V4 dry-loam runs were stopped on cost (its deviation 4);
- W4b-2n's D runs stopped flagged at the first limit chunks.

**This package runs WL from t = 0 on both windows' constructions, through a controlled forcing.** In 11 simulated hours it
exercises:
- the first wetting through to ponding onset (WL → head with V > 0);
- rain-off: depletion back to empty, and the supply's end (head → empty; WL → empty);
- rewetting (empty → WL, and onset again).

There are three arms per window, compared at ten registered common endpoints:
- **K**, the candidate: WL + M34;
- **K10**: K at tol_p / 10;
- **Km**: WL with the existing mean wall (W4b-2w as landed).

**M34, the capped mean wall.**
- **The problem.** The existing correction (`_correct`) re-advances a corrected segment's wet model under a constant flux
  wall carrying the accepted wet volume. W4b-2w's T7c (b) showed that this wall can push more into the soil than the
  contact's head could drive, late in the chunk.
- **The rule.** M34 keeps the uniform wall where the head march can take it on every step, and caps it at the head
  march's own flux where it cannot.
  - On the head march's into-soil steps the wall is q_i = min(Q_i, c). On its soil-to-fill steps it is q_i = Q_i.
  - c is the one value that delivers the accepted wet volume exactly.
- **Where no step is capped,** M34 *is* the existing wall, taken by the existing code path, bit for bit.
- **Admissible by construction.** By the sub-models' comparison principle (§2.3), every re-advanced step satisfies
  W4b-2w's step-wise supply-limited condition.

**The package asks:**
1. Does WL + M34 carry both windows through these transitions without repeated failure at the empty boundary, at an
   acceptable cost, with every retained chunk admissible?
2. Are the integrated transfers stable when the interface tolerance is tightened tenfold?
3. Does the correction's within-chunk timing matter to the integrated transfers (K against Km)? And does Km's mean wall
   fail the step-wise check natively, where T7c (b) predicts it will?
4. How much soil water could the wet part return to an empty fill, which the empty branch cannot release (item 2)?

### 0.1 Facts read at registration (NOT predictions)

**F1. The existing correction** (`coupler.py`: `_correct`, `_advance_submodels(wet_only_flux=)`, `_advance_dw`).
- **When it applies.** A segment is corrected where |E − accepted| > 1e-12·max(1, max|E|).
- **The network solver's cap** (`solver.step`): E_eff = min(E, max(V_n/dt + I, 0)) per substep. It limits removal and
  never a gain. So a corrected segment always has E > accepted ≥ 0.
- **Channels.** The wet model is restored to the chunk start and re-advanced under ("flux", q0), with q0 = (accepted −
  Ed)/(L·wet), constant over the chunk. The dry model is re-advanced under its own seepage face, with an identical
  result.
- **Drywells.** The head slices are re-advanced as flux walls carrying (accepted − Ed)·share, with the share proportional
  to the slices' *signed* proposals. The seepage slices are re-advanced as flux walls at their own chunk-mean proposals.
- **What it changes.** The correction changes neither the accepted exchange nor the host's forcing (W4b-2w F2: the host
  receives the accepted net, placed by layer weights). It changes only the sub-models' carried state, and through that the
  next chunk's proposals. Within a chunk, therefore, the interface map does not depend on the correction's wall.

**F2. T7c (b)** (W4b-2w record §1.3; `W4b2w_B2.json`).
- The case is a routed-fed head channel that accepts 0.258 of a 0.272 m³/d proposal.
- The mean wall exceeds the head capacity at p0 = +0.044 m on 29 of 77 steps.
- At the end, q = 1.61 against Q_cap = −6.96. The wall cell is wetter than the fill's head, so the head march itself ended
  by drawing water out of the soil.

**F3. The WL chunks so far** (W4b-2w A; `W4b2w_A_<w>.json`).
- Every supplied channel is corrected, since WL's accepted equals the inflow.
- λ = accepted/proposal ≈ 0.079 at FO chunk 14: 3.24e-5 of 4.08e-4 m³ per channel.
- The mean wall's step flux is 0.107–0.109 against a step-wise Q_cap ≈ 10.8 (model units) on every step, with margins ≈
  −10.7.
- The head march's own step fluxes are not archived.

**F4. The case** (W4b-2 prereg §0.3; `w4b2.v4_kw("loam", "dry", kind, "L1")`).
- **The box.** The RC box is 3 × 4 × 3 m at 48 × 20 × 48, dry loam at ψ_i = −150 m.
- **The registered storm** is 0.5 m/d for 0.6 d, then 0.3 d dry.
- **The windows.** FO is `rc_fo` (19 channels). RC is `rc`: 20 channels plus the drywell (index 20); channel 19 has no
  prescribed inflow; `overflow_to` is {20: 19}.
- **The coupler.**
  - Chunk nominals are 5 min raining and 30 min dry, quantized to 0.003472 and 0.020833 d.
  - The adaptive chunk rule runs with the 5 % margin. M25's min_chunk_frac is 0.5: a remainder r to the next boundary
    with dt < r < 1.5 dt is split into two halves.
  - Every rain switch and every extra switch is a chunk boundary.
  - The feedback is FEEDBACK_1D: max_iter 8, tol_p 2e-4 m, Aitken, ω0 0.5, halving ×2.
- **The host deck** carries the chunk's top flux as a constant per chunk (`run_chunk(dt, top_flux, …)`). The rain
  schedule does not enter a deck.
- **No coupled dry-loam run has passed 0.066 d.**
  - W4b-2's deviation 4 stopped the V4 dry-loam runs on cost: 24 host runs per chunk from chunk 19, ≈ 19 h projected per
    run.
  - W4b-2n's D runs stopped flagged at 0.063364 d and 0.062496 d.

**F5. Supply and capacity at the first wetting** (D's `iterates.json`, retained iterates).

| FO chunk | t [d] | dt [d] | Σ inflow [m³/d] | max inflow per channel | Σ head proposal | min proposal per supplied channel |
|---|---|---|---|---|---|---|
| 14 | 0.048608 | 0.003472 | 0.177 | 0.0097 | 2.24 | 0.118 |
| 15 | 0.052080 | 0.003472 | 0.353 | 0.0189 | 2.08 | 0.109 |
| 16 | 0.055552 | 0.003472 | 0.370 | 0.0197 | 1.81 | 0.095 |

- RC is alike: Σ inflow 0.180 and 0.355 m³/d at chunks 14 and 15.
- Inflow rates in halved chunks carry the pending convention and are not comparable.
- So ponding needs the per-channel supply to rise about fivefold, or the capacity to fall. When ponding happens natively
  is not known.

**F6. The resolved reference** (`reference_series/rc_loam_dry_ref.npz`). This is step 6's target, not this package's; it is
quoted only to place the schedule.
- The fill's drainable storage rises from t = 0, because rain falls on the open fill.
  - It reaches 0.0228 m³ at 0.06 d, 0.0346 at 0.12 d, 0.0460 at 0.15 d, 0.0702 at 0.21 d, 0.0809 at 0.30 d and 0.107 at
    0.60 d.
  - Edge runoff starts at ≈ 0.15 d.
- After rain-off the storage falls to 0.0710 within 0.015 d, and to 0.0423 within 0.06 d.
- The reference does not separate free water from the fringe (W4b-2w F6).

**F7. Costs.**
- **W4b-2w A:** 57.6 s for FO chunks 14–18 and 54.8 s for RC chunks 14–17, about 12–14 s a chunk at 3 evaluations.
- **The nearest ponded-loam costs** are the completed wet-loam V4 L1 runs on the registered loop
  (`~/parflow-runs/w4b2/W4b2_V4_rc_loam_wet_L1.json`, `…_rc_fo_loam_wet_L1.json`):

  | run | chunks | wall [s] | iterates per chunk | halvings | flags |
  |---|---|---|---|---|---|
  | RC | 197 | 2579 | 4.88 | 19 | 0 |
  | FO | 191 | 1020 | 2.66 | 4 | 0 |

- **Residual floors.** On the clay first wetting the floor was 0.05–0.4 mm (W4b-1d-diag), above tol_p/10 = 0.02 mm. The
  loam's floor has not been measured.

**F8. The record already in place** (W4b-2w M33).
- **The `wl` block per iterate:** branch, σ and eligibility; the books (`segment_books`); the step-wise pressure record
  (`WallMonitor`) on the booked march; `corrected`; the transfer gap; the Newton residual.
- **The readers:** `w4b2w.wl_clauses`, clauses (a)–(e) and (g) at 1e-12 m³; `_closure_ok` (M28); `range_identity`.

**F9. The wet part's soil-to-fill water** (W4b-2w prereg §8-3).
- **Why it is stuck.** At V = 0 with no supply, the empty branch makes a channel's wet model no-flow, and its dry model a
  seepage face at h_ae,f at the whole wall's weight. Water in the wet model's soil that is wetter than the zero-depth head
  p0 (−0.0345 m on the windows' channels) therefore cannot return to the fill.
- **When it is exactly zero.** The sub-models have no gravity term (`gravity_sign` 0). With every cell and the far
  pressure at ψ ≤ p0, the discrete maximum principle keeps ψ ≤ p0, so a head p0 would draw nothing out of the soil.

**F10. The chunk grid at the endpoints.**
- The schedule's times (§2.5) are multiples of the quantized nominals.
- Accumulated in floating point, the remainder to an endpoint can land a rounding *above* one nominal chunk. Simulated with
  t += dt, this happens at two of the dry endpoints. M25's rule then splits the last chunk before that endpoint into two
  halves.
- That is the registered chunk rule, unchanged. Every arm still ends a chunk at every endpoint.
- No chunk starting before 0.0781 d is affected, so the comparisons with D and A are not.

**F11. Disk.** A full D run took 263 MB for 22 chunks (164 evaluations); a checkpoint ≈ 0.34 MB; 395 GB are free.

## 1. Stages and order

**B → I → K → K10 → Km → summary.**
- Each native stage runs in its own process, under `caffeinate -s -i` on AC power, in a fresh directory.
- The native stages run sequentially, so that the wall times are cost readings.
- A JSON, once written, is not rewritten.

| stage | what | cost (predicted) |
|---|---|---|
| B | build M34, M35 and the driver, tests first: the U gates (§3.1) and W4b-2w's T suite re-run under M34 | — |
| I | each window from t = 0 to A's stop, WL on, the **mean** wall (= W4b-2w as landed) | ≈ 2 + 2 min |
| K | each window from t = 0 to t_c under the controlled schedule (§2.5): WL + M34 at tol_p, plus the re-evaluations K6 | ≈ 25 + 35 min |
| K10 | K at tol_p / 10, with max_iter 16 | ≈ 40 + 60 min |
| Km | K with the mean wall | ≈ 25 + 35 min |
| summary | S, Tm, the combined reading and the predictions → `W4b2c_gates.json` | seconds |

**Stops:**
- **Any U gate fails, or the W4b-2w T suite fails under M34:** stop before any native run. Any change is a §7 deviation,
  with Arik's approval.
- **I fails:** stop. The code no longer reproduces the landed WL runs.
- **K0 fails** (K's chunks 0–13 differ from D's, §3.2): stop. M34 has acted where no correction happens, which is a
  construction failure.
- **K stops before 0.083328 d** (the first endpoint): stop. K is then the reading.
- Everything else is read as found. K10 and Km run whatever K shows.

## 2. The candidate (M34), the record (M35), the schedule and the arms

### 2.1 The setting

`Coupler(..., correction_wall="mean" | "capped")`. The default is "mean", the existing `_correct`, bit for bit. "capped"
requires `exchange_correction=True`, contact "lumped" and a submodel, and raises a ValueError otherwise, like WL's guard.
It does not require WL, but every native arm here runs with WL on.

### 2.2 The rule

**Columns.** A channel's wet model is one column. A drywell's slices are its columns, split into head and seepage slices
by the contact.

**The head march's record.** With "capped", every column's first advance in an iterate (the march under the contact)
records its accepted steps (h_i, Q_i). Q_i is the step's face flux in the model's units (`Q[0]`). The recording is a
diagnostic and leaves the march unchanged.

**The corrected segment's target** is as in F1:
- a channel's wet target is W = (accepted − Ed)·dt;
- a drywell's head-slice target is W = (accepted − Ed)·dt, with Ed the seepage slices' proposal.

It is converted to the columns' units by the scales the code uses (L·wet; sc/A_wall).

**The split and the cap.** Over the segment's head columns and their recorded steps:
- the gain is G = Σ h_i·min(Q_i, 0) (soil → fill; ≤ 0) and the loss is P = Σ h_i·max(Q_i, 0), each scaled to m³;
- c ≥ 0 solves Σ_columns Σ_i h_i·min(max(Q_i, 0), c) = W − G (in m³ by the scales). The left side is piecewise linear
  and nondecreasing in c, so c is solved exactly on the sorted breakpoints;
- the wall is q_i = min(Q_i, c) where Q_i > 0, and q_i = Q_i where Q_i ≤ 0;
- so q_i ≤ Q_i on every step, the soil-to-fill steps keep the head march's own flux, and Σ h_i q_i = W to rounding.

**When c exists.** It exists iff 0 ≤ W − G ≤ P. By F1, a corrected segment has E > accepted ≥ 0. With Ed ≤ 0 (the
seepage rule), W ≥ 0 ≥ G and W < Ew·dt = P + G. So W − G lies in [0, P) whenever the correction applies. Outside that
interval the rule falls back to the mean wall, recorded as **fallback**; it is a guard only.

**Path selection (the regression rule).**
- **"mean":** a channel whose head march has no step with Q_i ≤ 0, and whose mean rate W/dt ≤ min_i Q_i, takes the
  existing code path, ("flux", q0) through `advance_to`. Here c equals the mean and no step is capped, so the result is
  bit-identical to "mean".
- **"replay":** otherwise the column re-marches exactly the recorded steps h_i under ("flux", q_i).
  - A step that fails (Newton) is halved, with the same q_i, until it succeeds. The subdivisions are recorded.
  - A corrected drywell always replays: its head slices with the common c and their gains kept, its seepage slices with
    their own recorded profile (exactly their proposal).
- **The step-wise monitor** (W4b-2w M33) runs on the march that is booked: the replay, where one ran.

### 2.3 Why this rule; what it does not fix

**Admissible by construction.**
- **The comparison.** The sub-models' backward-Euler residual (θ and the Kirchhoff φ increasing, no gravity term) is an
  M-function, so the discrete comparison principle holds. Two marches over the same steps from the same state, with wall
  inflows q_i ≤ Q_i, give ψ_replay ≤ ψ_head in every cell.
- **The head flux is the head's capacity.** The head march's Q_i is the head law at its own end state: Q_i =
  Q_cap,i(ψ_head).
- **So:** Q_cap,i(ψ_replay) ≥ Q_cap,i(ψ_head) = Q_i ≥ q_i on every step. W4b-2w's step-wise condition holds on the
  replay, to the Newton tolerance. Inside a subdivided step the argument is not exact; such steps are recorded.

**Why not deviation 2's example (c)(ii), the head profile scaled by one λ.** It is admissible by the same argument, but:
- it would change every corrected chunk, including every WL chunk, where the existing wall is admissible with margins of ≈
  −10.7 (F3);
- it would front-load a WL segment's uptake along the head's sorptive decay, while the WL supply arrives uniformly over
  the chunk;
- scaling a soil-to-fill step by λ < 1 makes that step violate the condition, because it draws out less than the head
  would.

M34 keeps the uniform wall wherever it is admissible and departs from it only where it is not.

**What M34 is not.**
- **Not a timing model.** The network solver still removes the proposal at the chunk-mean rate. The network's depletion
  time within a chunk and the wall's are therefore not made consistent. A timed exchange in the network solve is a later
  candidate (§4, decision 5).
- **Not a drywell contact.** For a drywell, the common c spreads the deficit over the head slices uniformly by flux
  density. Physically the upper slices lose their head first as the level falls, which needs a re-solved contact. This is
  recorded, not modelled.
- **Unchanged:** the accepted exchange, the host's forcing, the contact, σ, WL, the network solver, the chunk rule, the
  pending convention and the relaxation.

### 2.4 M35: the record and the readers

**`rec["m34"]` per segment** (every iterate; JSON-ready):
- path: None, "mean", "replay" or "fallback";
- c (model units); W, G, P and the realized volume (m³), and gap = realized − W;
- n_steps, n_capped, n_gain and the subdivisions;
- for a drywell, n_capped per slice.

**`rec["wl"]["wet_gain_cf"]`** (item 2, channels only).
- It covers a channel on the empty branch at V_mid = 0 with σ = 0.
- It records the counterfactual soil-to-fill volume, gross and net in m³, of the channel's wet model under the WL head p0
  over the chunk. It starts from the chunk-start state and is weighted by L·w0.
- It is computed on a deep copy, so nothing is booked and nothing changes.
- It is exactly 0, with no advance, when every cell and the far pressure are at or below p0 (F9).

**The driver's readers** (`parflow/cases/w4b2c.py`): `census` (§3.3), `integrated` (§3.4), the K1–K6 readings,
`stability`, `timing`, `combined_reading` and `score_predictions`.

### 2.5 The controlled schedule and the common endpoints

The rain rate is the registered storm's, 0.5 m/d, switched on a controlled schedule. All times are multiples of the
quantized nominals (F4), computed with `ph.rnd`:

| interval | time [d] | what it exercises |
|---|---|---|
| 0 → t_a | 0 → 0.249984 (72 rain chunks) | the first wetting through to ponding onset |
| t_a → t_b | 0.249984 → 0.374982 (6 dry chunks) | rain-off: depletion, and the supply's end |
| t_b → t_c | 0.374982 → 0.458310 (24 rain chunks) | rewetting |

The run uses `rain_schedule = ((0, t_a, 0.5), (t_b, t_c, 0.5))` and `t_end = t_c`.

**The common endpoints E:** 0.083328, 0.124992, 0.166656, 0.208320, t_a, 0.291650, 0.333316, t_b, 0.416646 and t_c.
- Each is a schedule boundary; the ones that are not rain switches enter as `extra_switches`.
- Every arm ends a chunk at each endpoint (F10).

**Why these times.**
- t_a, at 6 h, leaves room for an onset whose native timing is unknown (F5).
- The 3 h dry period is the reference's 0.06-d post-rain-off drainage more than twice over.
- The 2 h of rewetting is enough for the runoff to restart on a pre-wetted surface.

**Nothing before 0.0781 d** sees the schedule, so I, K0 and the comparison with A see the registered chunking.

### 2.6 The arms

All three arms run:
- `w4b2.v4_kw("loam", "dry", kind, "L1")`, the schedule above, host tolerance factor 1 and `water_limited=True`;
- `archive_iterates` with the event stream;
- a stop after 3 consecutive flagged chunks, and the soft wall cap (§5).

| arm | correction_wall | feedback | checkpoints |
|---|---|---|---|
| K | "capped" | FEEDBACK_1D | yes (at chunk starts) |
| K10 | "capped" | FEEDBACK_1D with tol_p 2e-5 and max_iter 16 | no |
| Km | "mean" | FEEDBACK_1D | no |

**Why max_iter 16 in K10.**
- At tol_p/10 a chunk needs about ln 10 / ln(1/ρ) more iterates: 3–7 at W4b-2n's ρ of 0.47–0.71.
- Kept at 8, K10 would halve and flag where K converges, and tolerance and chunking would be confounded.
- With 16, K10's first 8 iterates of a chunk are K's (the same Aitken path), and its retained iterate refines K's.

### 2.7 B (tests first)

- **The tests** go in `network/tests/test_w4b2c.py`, written before the code: the U gates (§3.1).
- **W4b-2w's T suite** (`test_w4b2w.py`, unchanged) is then re-run with the default switched to "capped" by a fixture.
- **The whole network and cases suites** are run with no existing test changed.
- **Mock set-up values are chosen in B and asserted** in the test, so that no test can be vacuous: supply multiples, V0,
  table depths.

## 3. Gates and readings

### 3.1 U: the mock gates (B)

These run on the mock hosts of `test_w4b2w.py`. "The clauses" means `wl_clauses` at 1e-12 m³, plus the re-evaluation
wherever the corresponding T test had one.

- **U1, default and guards.**
  - Omitting `correction_wall` is the same as "mean": T2's and T7c's set-ups give records identical (as JSON) to "mean"
    given explicitly.
  - "capped" without `exchange_correction`, with contact "K1", or without a submodel raises a ValueError.
- **U2, the mean path.** T2's WL set-up (supply 0.31 of capacity) under "capped":
  - every corrected segment takes the path "mean", with c equal to the mean and n_capped 0;
  - the run's records are identical to "mean" apart from the `m34` block.
- **U3, T7c (b) resolved.** T7c's set-up under "capped":
  - channel 0 takes the path "replay", with n_capped > 0 or n_gain > 0 (not vacuous);
  - its step-wise check passes on every step, and |gap| ≤ 1e-12·max(1, |W|) m³;
  - every clause passes, with no allow.
- **U4, a ponded segment depleting within the chunk.**
  - **The set-up:** a channel at V0 > 0 on dry soil, no supply, its proposal over the chunk above V0, and accepted ≥ 0.9
    of the proposal (asserted).
  - **Under "mean"** the step-wise check fails on ≥ 1 step (not vacuous).
  - **Under "capped"** it passes: path "replay", the gap within 1e-12, the clauses pass.
- **U5, the c solver** (unit tests on synthetic profiles: zero, mixed-sign, all-capped, equal fluxes).
  - Σ h·q = W to 1e-14 relative; q ≤ Q on every step; c ≤ max Q.
  - The mean-path condition is detected exactly.
  - Fallback occurs outside [0, P] (W − G < 0 and W − G > P).
- **U6, subdivision.** One recorded step is forced to fail once (a wrapped `step`). It is halved, the volume stays exact,
  and `subdivisions` is 1.
- **U7, the drywell.** T8c's mixed-sign ponded drywell with the cap binding (asserted):
  - the path is "replay";
  - on every head slice, q ≤ Q per step and the step-wise check passes;
  - the seepage slices' volumes equal their proposals, and the head slices' total equals W;
  - no slice's net reverses direction against its head march's net.
- **U8, the transition sequence.** One channel pair, WL + "capped", with the supply set by chunk:
  - 2× the WL capacity for 2 chunks (onset);
  - 0 for 3 chunks (depletion to empty within a chunk, then empty);
  - 0.3× the capacity for 2 chunks (rewetting).

  On every retained chunk the clauses pass, M28 closes and nothing is flagged. The census reads onset, depletion, supply
  end and rewetting, in that order.
- **U9, item 2.** T5b's set-up (wet model wetter than p0, no supply):
  - `wet_gain_cf` is > 0 gross;
  - the run is identical with the diagnostic on and off (records apart from `wet_gain_cf`);
  - a dry-soil case gives exactly 0 with no advance (counted).
- **U10, the record.** `m34` and `wet_gain_cf` are present and round-trip through JSON. `census`, `integrated` and
  `stability` on synthetic inputs give the expected events and numbers.
- **U11, the T suite under "capped".** Every test of `test_w4b2w.py` passes with the default switched, and T7c (b)'s
  pinned allow is never invoked.

**Stop rule:** any U fails → stop (§1).

### 3.2 I, K0 and K–A: the identities (gates)

**I** (per window; `W4b2c_I_<w>.json`): Km's construction, from t = 0 to A's stop.
1. Chunks 0–13 reproduce D, through `range_identity` against D's checkpoint at chunk 14's start: the records on W4b-2e's
   R0 fields, the decks, the times, the rows, the series and the end fields.
2. Chunks 14–18 (FO) and 14–17 (RC) reproduce A's records (A's k + 14), on the R0 fields and the `wl` block.

**K0** (read from K's run): chunks 0–13 as in I (1).

**K–A** (a gate where it applies).
- **The prefix:** A's chunks, up to the first one in which some corrected segment of K takes a path other than "mean".
- **The gate:** on that prefix, K's records equal A's (the R0 fields and `wl`).
- If the prefix is empty, the gate is vacuous and reported as such.

### 3.3 K1–K6: per arm and window (`W4b2c_<arm>_<w>.json`; K6 on K only)

**K1, convergence and cost:** chunks, attempts (halvings), flagged chunks, evaluations per chunk (mean and max), host
restores, the wall time, and how the run stopped.
- **An empty-boundary chunk** is one where some segment has V0 ≤ 1e-12 or V_end ≤ 1e-12, and water is present (inflow >
  0 or V0 > 1e-12).
- **"Repeated empty-branch failure"** is any flagged chunk, or two consecutive empty-boundary chunks that were both
  halved. Otherwise the reading is "none".

**K2, admissibility.**
- Every retained chunk is read on the clauses (a)–(e) and (g) at 1e-12 m³, with clause (a) scaled by the arm's tol_p.
- M28 is read over the run.
- Failures are tabulated by clause, segment and census label.

**K3, the census** (retained chunks, per segment):
- **onset:** V0 ≤ 1e-12 and V_end > 1e-12;
- **depletion:** V0 > 1e-12 and V_end ≤ 1e-12;
- **supply end:** branch "wl" in chunk j − 1, then "empty" in chunk j;
- **rewetting:** "empty" in chunk j − 1, then "wl" or "head" in chunk j, with t_j ≥ t_b, on a segment that was "wl" or
  "head" before t_a;
- **full:** V_end ≥ V_max (1 − 1e-12).

"Exercised" per window means:
- onset somewhere in [0, t_a];
- depletion and supply end in [t_a, t_b];
- rewetting in [t_b, t_c].

Also reported: the first onset time, the segments ponded at t_a, the peak V_tot, the segments depleted by t_b and the first
rewetting time.

**K4, conservation.** M28 (`_closure_ok`) and the coupler ledger residual. The host / coupler residual is reported but not
gated (W4b-2e record §10.4).

**K5, item 2.** The sum of `wet_gain_cf` gross over the run, and its maximum per segment-chunk. The reading is "material"
if the sum exceeds 1 % of A_cum(t_c) (§3.4), and "immaterial here" otherwise.

**K6, re-evaluation (K only).**
- **Where:** the first onset, depletion, supply-end and rewetting chunks of K.
- **What:** the retained iterate is re-evaluated once from K's checkpoint (W4b-2w's `_reeval`).
- **The gate:** its records are reproduced bit for bit, on the R0 fields, `wl` and `m34`.

### 3.4 S: stability under the tighter tolerance (K10 against K)

**The integrated transfers at an endpoint e.** These are cumulative from t = 0, taken from `coupled.npz` as rate × dt
summed over the chunks that end at or before e:
- the accepted exchange A: total, wet and dry;
- the network inflow I;
- the return plus spill to the host, R;
- the outlet, Q;
- the edge runoff, Roff;
- and the network storage V_tot(e).

**The scale** s(e) is K's A_cum at e. One scale serves every quantity, so that a small term is not judged against its own
small size.

**The reading:**
- **"stable"** if max over the quantities of |X_K10(e) − X_K(e)| ≤ 0.01·s(e), at every endpoint both arms reached;
- **"not stable (first e, quantity)"** otherwise;
- **"readable to e"** if K10 stopped earlier.

Each quantity's own relative difference is reported.

### 3.5 Tm: the correction's timing (Km against K)

- **The comparison:** as S, with the same threshold. The reading is "timing immaterial at the 1 % scale", or "material
  (first e, quantity)".
- **The step-wise check:** for clause (d) on corrected head segments, the chunks that fail in Km and in K, with n_viol and
  the census label.

### 3.6 The combined reading (per window)

This is read on K, together with S.
1. **"admissible, stable continuation":**
   - I and K0 pass, and K–A passes or is vacuous;
   - K has no repeated empty-branch failure, every retained chunk is admissible, M28 closes, K6 reproduces and K is not
     cost-limited;
   - S reads "stable".
2. **"admissible, not stable":** as 1, but S fails.
3. **"not admissible (clause, transition)":** some retained chunk of K fails a clause, or K6 does not reproduce.
4. **"repeated empty-branch failure (t)".**
5. **"cost-limited (t)":** K hit its wall cap.

Reported separately: which transitions were exercised, Tm, and K5.

### 3.7 Predictions (registered; separate from the readings)

- **P1.** B passes as registered on the first reading: every U gate, and the T suite under "capped".
- **P2.** I passes on both windows.
- **P3.** K0 passes, and K–A's prefix covers all of A's chunks: every corrected segment there takes the "mean" path.
- **P4.** Onset occurs on both windows in K, with the first onset chunk in [0.07, 0.20] d.
- **P5.** On both windows, K has:
  - no repeated empty-branch failure and no flagged chunk;
  - every retained chunk admissible, including the step-wise check;
  - M28 closing;
  - K6 bit-identical.
- **P6.** In Km, clause (d) fails on ≥ 1 retained chunk per window, each time on a corrected head segment (never on WL).
  Km is otherwise admissible.
- **P7.** S reads "stable" on both windows, with max |ΔX| ≤ 0.1 % of s(e) at every endpoint.
- **P8.** Tm reads "timing immaterial at the 1 % scale" at every endpoint, on both windows.
- **P9.** All four transitions are exercised on both windows.
- **P10.** K5 reads "immaterial here", with a sum ≤ 0.1 L per window.
- **P11.** Cost:
  - K's mean evaluations per chunk ≤ 5 on both windows;
  - K's wall ≤ 30 min on FO and ≤ 45 min on RC;
  - K10's wall ≤ 2 × K's;
  - total native time ≤ 4 h.

## 4. What comes out, and the decisions it feeds (each Arik's call)

1. **"admissible, stable continuation" on both windows** → step 6: the resolved first-wetting comparison, registered next
   with WL + M34 as the construction. The complete dry-loam runs follow it.
2. **"not stable"** → the tight arm's floor or its halving pattern is diagnosed from the trace (host floor or interface)
   before any physical comparison.
3. **"not admissible" at a transition** → that transition is diagnosed from the records. Any change gets a new M-number
   and is registered.
4. **"repeated empty-branch failure"** → the failing state is probed the way W4b-2e and W4b-2w probed k\* (the map at the
   corner) before anything else.
5. **Tm reads "material"** → a timed exchange is registered before step 6: the network solve driven by the proposal's own
   time profile, and the wall by the network's accepted volume per substep.
6. **K5 reads "material"** → a σ term for the wet part's gain is registered.
7. **Onset not exercised** → a registered extension of the first rain (cheap).

**What the readings will not establish:**
- any physical accuracy, since there is no reference comparison;
- WL's fringe-inclusive area or the unbooked fringe (W4b-2w F6);
- the timing consistency between network and wall within a chunk;
- the drywell's within-segment distribution under M34;
- the recharge (the host / coupler residual);
- any V4, V8 or W5 quantity;
- anything about clay.

## 5. Costs, wall caps, conduct

**Wall caps** (soft, checked at chunk ends), per window: I 10 min, K 60 min, K10 120 min, Km 60 min. A capped run is
"cost-limited".

**Predicted total ≈ 3.5 h** (P11: ≤ 4 h). The caps sum to 8.3 h.

**Conduct** (as W4b-2w §5):
- This prereg is committed before any build or run, and the tests come before the code.
- A deviation is logged in §7 before the affected reading.
- Every number in the record is read from a named archive file.
- Run directories are fresh, and a JSON once written is not rewritten.
- Native stages run under `caffeinate -s -i` on AC power (`pmset -g batt` checked first).
- Nothing is pushed.
- A failed expectation about reused code is a finding. Reused code is not changed to pass a test.

**The regression rule:** bit identity is required where M34 leaves the path untouched: U1, U2, I, K0, K–A on its prefix,
and K6. Elsewhere the comparisons are prospective, and an expected solver difference is not a physical regression.

**The record:** `validation/sanity/W4b-2c_continuation__<date>.md`.

## 6. Not done here

- No resolved comparison, no ladder, and no complete dry-loam run to 0.9 d (step 6).
- No change to WL, σ, the contact, the fringe, the network solver, the cap, the link lag or clip, the host tolerance, the
  chunk rule, the pending convention or the relaxation.
- No timed exchange in the network solve; no σ term for the wet part's gain; no re-solved drywell contact.
- No subdivision of chunks: halving stays as registered.
- No event budget, featureless tolerance pair or W5 work (independent).

## 7. Deviations

### Deviation 1 (2026-10-13, during B, before any test was written or run): two registration errors corrected, two set-up choices

Nothing below changes M34's rule, a native stage, a threshold or a prediction.

- **(a) U8's schedule (my registration error).**
  - **The error.** The registered schedule was 2× capacity for 2 chunks, then 0 for 3 chunks, then 0.3× for 2 chunks. It
    cannot produce a "supply end" as K3 defines it (branch "wl" in one chunk, "empty" in the next). After onset the
    segments are on "head", and at zero supply they deplete straight to "empty", never passing through "wl".
  - **Corrected schedule:**
    - 2× capacity for 2 chunks (onset);
    - 0.3× for 3 chunks (depletion while supplied, then WL);
    - 0 for 1 chunk (supply end);
    - 0.3× for 2 chunks (rewetting).
  - **The mock.** It runs on W4b-2w's pad mock (19 channels), where T3, T4 and T6 were registered, not on "one channel
    pair".
  - **The census on the mock.** t_a is the end of the 2× phase, and t_b the start of the last phase.
- **(b) U11's scope (my registration error).**
  - **The two excluded tests.** Two tests of `test_w4b2w.py` assert fingerprints of the code *before W4b-2w*:
    `test_off_is_bit_identical_to_the_code_before_the_build`, and the GOLDEN comparisons of
    `test_T9_ponded_runs_are_untouched`.
  - **Why they cannot pass under "capped":**
    - every record carries M35's `m34` block, so a fingerprint of the pre-M35 record cannot match by construction;
    - T9's runs are corrected ponded runs, where M34 is meant to change the path.
  - **What happens instead.** Both are excluded from U11. They run unchanged under the default, in the full-suite run.
  - **"T7c (b)'s allow is not invoked"** is read from the run's output: the allow prints its marker.
- **(c) M35's item-2 diagnostic is a setting.**
  - `wet_gain_diag` defaults to False and needs WL, so the default records stay those of the landed W4b-2w.
  - All three native arms run with it on.
  - I and K–A compare the `wl` block on W4b-2w's keys. `wet_gain_cf` is new, and is excluded from those comparisons.
- **(d) I's identity on chunks 0–13.**
  - I's run continues to A's stop, so `range_identity`'s window clause cannot apply as written. A sub-range variant reads
    the records, decks, times, rows and series of chunks 0–13.
  - I's checkpoint at chunk 14's start is compared with D's `c0015.npz`: the host fields and the sub-model states.
  - I writes checkpoints for this. K0 is read the same way on K's run.

**Addendum (2026-10-13, during B, before the B reading; nothing native has run).** Found while building the tests.

- **(e) U11's plugin switches the default only where the correction is on.**
  - It applies to couplers with `exchange_correction=True` and contact "lumped".
  - The guard refuses "capped" for a coupler without the correction, and such a coupler has no correction wall.
  - One test of `test_w4b2w.py` builds one (the solver and sub-model diagnostics test).
- **(f) The replay's leading steps are the contact march itself.**
  - **The change.** A replayed column marches under its contact's own wall (head, or seepage for a drywell's seepage slice)
    up to its first capped step, and under the flux walls q_i from there.
  - **Why.** Re-imposing a column's own fluxes as flux walls reproduces its state only to the sub-model's Newton tolerance.
    On steps where q = Q_cap holds by construction, the monitor's registered relative threshold (1e-9) then flagged noise.
    Traced on U7: 3 steps at relative 1.3–2.3e-9 on slices that were never capped, m ≤ 5.5e-13.
  - **What is unchanged.** The delivered fluxes are unchanged, since on those steps the march gives Q_i bit for bit, so
    Σ h q = W still holds. The registered check and its threshold are unchanged.
  - With the change, U7's maximum margin is exactly 0.0 on its uncapped slices.
- **(g) Mock set-up values chosen in B** (asserted in the tests):
  - **U4:** V0 = 1.0 × the WL capacity's chunk volume, on soil at −3 m. The accepted fraction is 0.92, and the mean wall
    fails the step-wise check on 19 of 19 segments.
  - **U7:**
    - level 0.3 m; the two lowest slices at −60 m; the next slices up to index 11 at −0.002 m (wet, unsaturated);
    - one 0.2-d chunk, table 4.0 m.
    - A saturated slice cannot feed a fill whose pressure there is positive: with no storage it re-equilibrates within one
      step, traced. The soil-to-fill head slice is therefore a fringe-zone slice.
  - **U8:** the phases are 1.5× capacity for 1 chunk, 0.1× for 4 chunks, 0 for 1 chunk and 0.3× for 2 chunks; t_a = 1 DT,
    t_b = 6 DT.
    - Deviation 1 (a)'s values (2× for 2, 0.3× for 3, 0 for 1, 0.3× for 2) never depleted the pond. Traced: every
      segment stayed ponded through chunk 7.
    - The phases are the same four, in the same order.
- **(h) U7's non-vacuity clause is T8c's: both gross directions on the head slices,** plus at least one gain step.
  - My first draft also asserted per-slice nets of both signs, which the registration does not require.
  - The registered direction clause stands: no slice's net reverses its head march's net.

**Review integration (2026-10-14, after landing).** Codex's review of W4b-2w, W4b-2c and W4b-2r
(`validation/sanity/W4b-2w-2c-2r_critical_review__2026-10-14.md`, untracked) is integrated in the record's §11. No gate,
reading or prediction changed. Notes against this prereg:
- **M34 (§2.2) is pressure-admissible under the registered tests, not a shared within-chunk trajectory.**
  - The cap comes from a counterfactual head march and is scaled to the chunk-integrated accepted volume.
  - At FO chunk 30 the soil's cumulative uptake leads the network's delivery by up to 1.348 mL (record §11.1).
- **K10 (§2.6) changed max_iter with the tolerance.** It is a confound for RC's "not stable". A tol_p / max_iter 16 arm
  discriminates the iteration limit. It does not isolate the delivery rule (record §11.2).
