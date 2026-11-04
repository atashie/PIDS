# W4b-2m — the tolerance at the candidate, and the rain-off pond at finer host steps (2026-11-03)

**Prereg:** `docs/plans/2026-11-03-W4b-2m-candidate-tolerance-prereg.md` (`da4668f`). §8 deviation 8-1 (`f33144b`: the launches on
battery, logged before B).

**Build:** tests `19a2a4a` (U1–U8, all failing before the code), driver `4bd99d6` (`parflow/cases/w4b2m.py`), notes `2398d34`. No
shared code changed.

**Archive:** `~/parflow-runs/w4b2m/`: `W4b2m_B.json`, `W4b2m_W.json` (+ `W32/`, `W16/`), `W4b2m_EW.json`, `W4b2m_H32pp.json` and its
run directory, `W4b2m_M_H32pp.json` (+ `M_H32pp/`, `M_H32pp_meter.npz`), `W4b2m_E.json`, `W4b2m_gates.json`. Read only:
`~/parflow-runs/w4b2k/` (H16′, H32′, `W4b2k_E.json`, `W4b2k_window.json`) and through the readers `w4b2h/`, `w4b2j/`, `w4b2i/`,
`w4b2v/`, `w4b2q/`, `w4b2s/`. Every number below is read from these files.

**Review.** Codex's review of the landed package (2026-11-04, `W4b-2m_critical_review__2026-11-04.md`, at `b43818a`, untracked)
recommends **accept with corrections**. It reproduces every registered reading and all 10 scores. It is integrated in §8:
corrections marked in place ("Review 2026-11-04", the original wording kept); the tolerance gate, W's evidence checks, the
extrapolation and the scoring contracts fixed (tests U9–U14 first); and an archive-only supplement (`W4b2m_review.json`). No
reading, category or prediction changed.

Units: τ is W4b-2q's comparison tolerance; b = τ/9 per OBS item, τ/3 per event; times in d; volumes in L. H32″ is the run `H32pp`.

## 0. The reading

| part | reading |
|---|---|
| W (chunk 73 at finer host steps, from H32′'s start) | **mixed**: the sump pond's remainder rises 0.0160, 0.0133, 0.0092 L per halving of MaxStep (/32 → /64 → /128 → /256); each change is 0.83 and 0.69 of the last, not at most half |
| the local /16 → /32 check | \|q2 − p1\| = **0.0373 L**: halving MaxStep from H16′'s start gives 0.3996 L, not H32′'s 0.4369 L |
| the projection for K′ (an input, not a reading) | host /32 → /64 adds about **0.062 b** on V_F total at 0.29165 d |
| H32″ (1/128, /32, 40, ×0.0001) against W‴ | accepted; within budget except 35 items (H32′'s 35 by key); every event record within |
| tol32 = H32″ − H32′ | **pass**: at most 0.0058 b (depth row 18, 0.167 d) |
| C′'s tolerance status | **pass (×0.001 against ×0.0001 at /32)** |

Predictions: P1, P2, P5, P6, P8, P9, P10 hit; **P3, P4, P7 miss** (§5). None is not scoreable.

**What this establishes.**
- **At the candidate, the next tenfold tightening moves the OBS vector very little.** H32″ − H32′ is at most 0.0058 b on all 1,640
  items, with none above b/6. On the 8 settlement rows it is −0.0055 to −0.0058 b. At the 37 items where the host screen exceeded
  (0.29165 d), it is at most 0.0002 b: the tolerance plays no part there.
  - *Review 2026-11-04:* "the tolerance plays no part there" is withdrawn. The next tenfold tightening changes the 37 host′ exceedance items by
    at most 0.000202 b, so this measured tolerance response does not explain the host′ exceedance. A passing pair can share a
    bias, and a small difference between two tolerances does not bound their common error.
- **H32″'s balance improves tenfold again.** Its full residual at t_b is −0.00103 L (H32′: −0.00955 L), with A6 passing at every
  endpoint. Only 0.22 % of its 2,723 steps stop after one Newton iteration (H32′: 2.68 %).
- **The rain-off remainder does not settle by the registered screen under a global host cap down to /256,** with chunk 73's start
  state and forcing fixed. It keeps rising, by smaller steps: 0.4369 → 0.4529 → 0.4661 → 0.4754 L.
  - *Review 2026-11-04:* the "global host cap" here is `step_div`, which divides `InitialStep` and `MaxStep` together. The registered screen asks
    for each change to be at most half the last. That is an operational criterion, not a convergence test: the changes do fall
    (ratios 0.83, 0.69; apparent orders 0.27, 0.52, descriptive only). So "mixed" is not evidence that the remainder diverges, and
    it does not show that it settles.
- **MaxStep alone does not carry the coupled /16 → /32 change.** From H16′'s start, halving MaxStep raises the remainder from 0.3289
  to 0.3996 L, two thirds of the way to H32′'s 0.4369 L. The two decks also differ in the chunk's first step: H16′'s is 0.000205 d
  (halved to 0.0001025 in the replay), H32′'s 1.7e-05 d (M41′'s carried-step clamp).
  - *Review 2026-11-04:* not shown as stated. W16 and W32 differ in more than the step: their chunk-73 start pressures differ in 7,081 of 11,520
    cells (at most 0.181 m), their start storage by 0.057 L and their source fields in 171 cells. The supported statement is
    narrower: the registered joint step scaling, applied to H16′'s frozen chunk, does not reproduce H32′'s coupled remainder. Also,
    0.000205 and 1.7e-05 d are the decks' `InitialStep` seeds. ParFlow grows and clamps a seed before its first step, so the first
    accepted steps are 0.000254 and 2.21e-05 d (§8.4).

**What it does not establish.**
- **Not the accuracy of ×0.001 or ×0.0001.** tol32 is a finite sensitivity screen at one schedule. It is not an error bound.
- **Not host settlement at /32.** The host screen (W4b-2k) exceeded at /16 → /32; nothing here tests /32 → /64 in the coupled run.
  The projection is an input to K′'s registration, not a result.
- **Not the cause of the start-step effect.** The local check shows that something besides MaxStep, likely the chunk's first step,
  carries about a third of the coupled /16 → /32 change. That is not tested.
  - *Review 2026-11-04:* "likely the chunk's first step" is withdrawn. The third (34.5 % of p1 − q1) is an arithmetic fraction, not a
    decomposition. Startup stepping, the start state and the forcing are confounded in it. It is a post hoc hypothesis.
- **Not why the finer step leaves more pond.**

## 1. Conduct

- **Power.** Every launch was on battery under §8-1 (Arik's "run it (we are on battery but battery is 100% so we should be ok)"),
  logged before B. `pmset -g batt` read 100 %, discharging, before and after each launch (stored in each JSON). No run stopped.
- **Calendar times (2026-11-03) and process durations (`perf_counter`), each stage alone:**

  | stage | start | duration |
  |---|---|---|
  | B | 13:37:20 | 145 s |
  | W (W32 then W16) | 13:39:51 | 18.5 s (deadline 10 min, not reached) |
  | EW | 13:40:10 | archive only |
  | H32″ | 13:40:24 | 1,156 s |
  | M H32″ | 15:02:28 | 81.5 s (launched 63 min after H32″ ended: my wait for the notification; no value depends on it) |
  | E, summary | 15:03:51 | 0.7 s, 0 s |

  *Review 2026-11-04:* `stage_E.log` starts at 15:03:50; the summary at 15:03:51.

  H32′ took 1,236 s at ×0.001 with two other runs; H32″ took 1,156 s alone. These durations are not like for like.
- Provenance at every launch: HEAD `f33144b`, a clean run path, the same executable hash as W4b-2k. Fresh directories; each JSON
  written once; nothing pushed.

## 2. W: chunk 73 at finer host steps (`W4b2m_W.json`, `W4b2m_EW.json`)

Each replay: the twin's booked chunk 73 (`c0073r2a0`) from its archived deck and start state, `tol_mult` 1, `step_div` s, metered,
the norm gate on every step. Every replay completed, every W deck gate passed (exactly `replay_db`'s keys; `ResidualTol` 1e-9
kept), and the norm gate passed on all eight.

| step_div | W32 (H32′'s start): MaxStep, steps, pond at the end | W16 (H16′'s start): MaxStep, steps, pond at the end |
|---|---|---|
| 1 | 0.000127 d, 36, **0.436900** L | 0.000254 d, 17, **0.328883** L |
| 2 | 6.35e-05, 68, 0.452896 | 0.000127, 33, 0.399619 |
| 4 | 3.175e-05, 133, 0.466148 | 6.35e-05, 65, 0.440810 |
| 8 | 1.5875e-05, 261, 0.475357 | 3.175e-05, 129, 0.462667 |

- **The identity holds:** both step_div-1 replays reproduce the ledger's pond (0.436900235 and 0.328883419 L) to rounding, with
  M-I1 exact.
- **W reads "mixed":** d2 = +0.0160, d3 = +0.0133, d4 = +0.0092 L. |d3| is above |d2|/2 and below |d2|; |d4| is above |d3|/2 and
  below |d3|. No extrapolation is made (it is defined only for "settling").
- **The two ladders do not meet at equal MaxStep.** At MaxStep 0.000127 d: W16 0.3996 against W32 0.4369 L; at 6.35e-05: 0.4408
  against 0.4529; at 3.175e-05: 0.4627 against 0.4661. The gap closes as the step shrinks (0.037, 0.012, 0.003 L), so the start
  state and the first step matter less at finer steps.
  - *Review 2026-11-04:* replaced by: "the combined difference between these two replay families decreases at the tested equal caps." The gaps
    do not separate the start state, the startup step and the forcing. The gap sequence is a post hoc calculation from registered
    outputs; its reading here is exploratory.
- **The projection for K′:** d2 / (p1 − q1) × 0.4187 b = 0.0160 / 0.1080 × 0.4187 = 0.062 b on V_F total at 0.29165 d, if the
  trench response is proportional to the delivered remainder (W4b-2k record §9.5). An input to K′'s registration.
  - *Review 2026-11-04:* the projection is kept only as a labelled conditional calculation. Its d2 is a joint seed and cap change from H32′'s
    frozen start, not a host-cap-alone change. The same formula on W16's equal-cap /32 → /64 change (q at step_div 4 minus q at
    step_div 2) gives 0.160 b, not 0.062 b. So the number depends on the replay family, and the archive gives no band for K′'s
    joint response. It is not to be K′'s scored expectation before the local test (§8.5).

## 3. T: H32″ (`W4b2m_H32pp.json`, `W4b2m_M_H32pp.json`, `W4b2m_E.json`)

| | H32″ (×0.0001) | H32′ (×0.001) |
|---|---|---|
| acceptance | accepted | accepted |
| reached t_b; flags; rung | yes; none; 0 on all 80 | yes; none; 0 on all 80 |
| D (decks; the first differs from H32′'s in) | pass (275; `ResidualTol` only) | — |
| V | holds | holds |
| M40 (3,040); strict M43 (80) | pass; pass | pass; pass |
| accepted host steps; dump retries | 2,723; one at chunk 76 | 2,723; one at chunk 76 |
| accepted Newton iterations | 6,075 (+5.0 %) | 5,784 |
| one-iteration steps | 0.22 % | 2.68 % |
| full residual at t_b | **−0.00103 L** | −0.00955 L |
| meter: M-I1, M-I2, logs equal, norm gate | pass, pass, 80/80, pass (L2 within 9.1e-8; max \|F\| ≤ 0.980 tol) | pass |
| OBS against W‴ | within budget except 35 (the same 35 by key) | within budget except 35 |
| events against W‴ | every record within (the registered rule) | the same |

H32″'s residual at the endpoints (L): −0.00070, −0.00072, −0.00087, −0.00090, −0.00093, −0.00098, −0.00102, −0.00103.

**tol32 = H32″ − H32′** (three states at b/3 on the 1,640 frozen keys): **pass**; largest 0.0058 b at depth row 18, 0.167 d; none
above b/6.

**Descriptive only:**
- H32″ − H16′ (host cap and tolerance together): at most 0.558 b, 37 items above b/3, all at 0.29165 d — the same items as W4b-2k's
  host′. It differs from host′ by tol32 on each item: at most 0.0058 b anywhere, at most 0.0002 b at those 37.
- H32″ − H32 (H32 read as if accepted; it carries H32's balance error): at most 1.64 b, 105 items above b/3.

## 4. What it feeds (each Arik's call; prereg §5)

The registered rows are "tol32 pass → K′ (1/256, /64, 80) at ×0.001 against H32′, with W's projection as its expectation at
0.292 d" and "W mixed → a registration on the host step at the rain-off transient before K′".

- **K′ at ×0.001** is supported on the tolerance side: at the candidate, ×0.001 is within 0.006 b of ×0.0001.
- **The rain-off transient** is the open host-step question. The pond remainder does not settle by the screen down to /256, and
  the local check shows the chunk's first step also matters. K′ halves both the cap and, through M41′'s clamp, the start step. W's
  projection (about 0.06 b at 0.292 d) suggests the host cap alone would not move K′ past b/3 there. That is an extrapolation,
  and K′ tests the joint change.
  - *Review 2026-11-04:* two corrections. M41′'s clamp is `dt0 = min(carried step, cap)`, so K′ does not necessarily halve the start step: H32′
    carries 1.74e-05 d into chunk 73, already below the /32 and /64 caps. The carried step is chunk 72's last accepted step,
    shortened to land on the chunk's end (§8.4). And the projection is not a "host cap alone" estimate (§2).
- A registration could therefore take either of these orders. Both are Arik's call:
  - K′ directly, with the projection as a registered expectation;
  - a local first-step check of chunk 73 first, at a fixed MaxStep with the first step varied, which costs seconds.

*Review 2026-11-04:* the two orders are not equally registered. The prereg's §5 row for W "mixed" is "a registration on the host step at the
rain-off transient before K′". K′ first would be an explicit change of plan, which only Arik can authorize. §8.5 states the next
step as the review recommends it.

## 5. The predictions (`W4b2m_gates.json`; prereg §3.6, scored by clauses)

| | prediction | result |
|---|---|---|
| P1 | B passes on its first reading | **hit** |
| P2 | W's identity | **hit** |
| P3 | \|q2 − 0.436900\| ≤ 0.0108 L | **miss** (0.0373 L) |
| P4 | W "settling", d2 in [+0.03, +0.08] L | **miss** ("mixed"; d2 = +0.0160 L) |
| P5 | H32″ complete, no native solver failure | **hit** |
| P6 | 2,723 steps, one dump retry at chunk 76 | **hit** |
| P7 | Newton iterations in 6,300–9,000 | **miss** (6,075) |
| P8 | tol32 passes, ≤ 0.02 b | **hit** (0.0058 b) |
| P9 | \|residual at t_b\| ≤ 0.003 L | **hit** (0.00103 L) |
| P10 | the 35 exceptions by key; every event record within | **hit** |

- P3's and P4's reasoning assumed that MaxStep carries the /16 → /32 change and that the error is first order. Neither held.
  - *Review 2026-11-04:* "Neither held" is too categorical. The experiment did not isolate MaxStep, and a miss on the factor-of-two screen does not
    disprove first-order behaviour at finer steps. The supported statement: the result did not match either assumption.
- P7's reasoning assumed the next decade adds an iteration on many steps. It added 5 %.

## 6. Errors of mine in this package

- **U3's fixture** (test construction): it sat exactly on the registered "at most half" line, where rounding reads it as "mixed".
  Corrected after the first run; the rule and the code are as registered.
- **The meter's launch** came 63 minutes after H32″ ended (my wait). No value depends on it.
- **The registration's P3 framing** treated `step_div` 2 from H16′'s start as an equal-cap check while F6 recorded the different
  first step. The result shows that difference matters.
  - *Review 2026-11-04:* corrected. P3 was an equal-cap comparison. The error was to treat equal caps as enough control when the two starts
    also differ in the startup step, the start pressure field and the source field. The result does not show that the
    first-step difference caused the miss. The review names more errors (§8.6).

## 7. Sources

- `parflow/cases/w4b2m.py` at `4bd99d6`: `w_set`, `_w_meter`, `deck_gate_w`, `w_state`, `w_reading`, `deck_gate_H`, `tol32`,
  `tol_status`, `score_predictions`, the stages.
- W4b-2k's construction, gates, readers, bounded launcher and meter loop (`parflow/cases/w4b2k.py` at `6c41a6f`), unchanged;
  W4b-2q's `stage_replay`, `chunk_meter`, `_end_quantities`; W4b-2h's readers.
- Tests: `network/tests/test_w4b2m.py` (8), `test_w4b2k.py` (19), `test_w4b2h.py` (16), `test_w4b2j.py` (18), all passed in B.
- *Review 2026-11-04:* the review integration: tests `b2d5420` (U9–U14), code `6155096` (`tol_gate`, `_twin_valid`, `w_reading`,
  `_w_meter`, `score_predictions`, `ladder_diag`, `start_storage_L`, `field_diff`, `startup`, `stage_review`); `W4b2m_review.json`.

## 8. Codex review integration (2026-11-04)

**The review** (`W4b-2m_critical_review__2026-11-04.md`, at `b43818a`, untracked) recommends **accept with corrections**. Arik's
call: "integrate the review" (2026-11-04). The package had no Codex prereg review: Arik's call at registration was "build as
registered". The review rebuilt the meters and stopping norms on 88 chunks (3,465 steps), compared 3,120 stored meter arrays
exactly, read all 275 H32″ native logs, and recomputed every reading, gate and score.

**What this integration adds:**
- corrections marked in place ("Review 2026-11-04"), the original wording kept (§8.2);
- the tolerance gate, W's evidence checks, the extrapolation and the scoring contracts fixed: tests U9–U14 first (`b2d5420`),
  then the code (`6155096`) (§8.3);
- an archive-only supplement, `w4b2m.py --stage review` → `W4b2m_review.json` (§8.3, §8.4);
- the next step, replacing §4's two orders (§8.5), and my errors (§8.6).

No registered reading, category or prediction changes. The landed stage JSONs are not rewritten.

### 8.1 What the review confirms

- W reads "mixed" under its registered rule. All eight deck gates pass, the decks equal `replay_db(archive, 1, s)` exactly, the
  staged inputs equal the archived inputs byte for byte, and the identity holds with M-I1 and M-I2 passing in full.
- H32″ is accepted, with D and V. Its 2,723 steps, 6,075 Newton iterations, 6 one-iteration steps (0.22 %) and the chunk-76
  retry reproduce. A6 passes at every endpoint, and the meter's residual equals A6's domain residual within 6.4e-11 L.
- tol32 passes (at most 0.00581 b). C′'s status is "pass (×0.001 against ×0.0001 at /32)". H32″ has H32′'s 35 exceptions
  against W‴ by key. Its 80 event records are 57 observed pairs within budget and 23 jointly censored pairs.
- Two loopholes are excluded. Every booked solve and deck is at rung 0, so the ×0.0001 rung-2 tolerance (1e-9) never applied. The
  stopping test is KINSOL's scaled max norm, not the printed L2 norm. H32′ and H32″ have 142 and 175 solves whose printed L2
  exceeds the tolerance (at most 14.9 times), and every rebuilt max norm passes.
- The intervention was real: Newton counts rose on 243 steps, stayed equal on 2,480 and fell on none.
- The 10 clause-level scores reproduce: 7 hits; P3, P4 and P7 miss.
- Conduct: §8-1 was committed at 13:37:14, before B at 13:37:20. Every launch has HEAD `f33144b`, a clean run path and the
  W4b-2k executable hash. The meter gap was 62 min 48 s.

### 8.2 Claims narrowed in place (marked "Review 2026-11-04")

- §0: "the tolerance plays no part there" is withdrawn. The supported statement: the next tightening changes the 37 items by at
  most 0.000202 b, so this tolerance response does not explain the host′ exceedance.
- §0, §2: "a global host cap" is the joint `InitialStep` and `MaxStep` scaling of `step_div`. "Mixed" fails a chosen
  factor-of-two criterion while the changes decrease. It is not evidence of divergence and not evidence of settlement.
- §0: "MaxStep alone does not carry the coupled change" is narrowed. The registered joint step scaling, applied to H16′'s frozen
  chunk, does not reproduce H32′'s coupled remainder.
- §0: "likely the chunk's first step" is withdrawn. The leftover 34.5 % confounds startup stepping, the start state and the
  forcing. It is a post hoc hypothesis.
- §0, §4: the seed (`InitialStep`) and the first accepted step are different quantities.
- §2: "the start state and the first step matter less" is replaced by "the combined difference between these two replay
  families decreases at the tested equal caps".
- §2, §4: the projection is a conditional calculation, not a host-cap-alone estimate and not K′'s scored expectation.
- §4: K′ does not necessarily halve the start step through M41′.
- §4: the two orders are not equally registered (§8.5).
- §5: "Neither held" becomes "the result did not match either assumption".
- §6: the P3 framing error is restated; more errors are in §8.6.

### 8.3 The code fixes and the supplement

- **The tolerance gate** (§9 of the review). `stage_E` computed V and tol32 apart, so a run whose V failed could still give the
  status "pass". The review showed this with an in-memory counterexample. `tol_gate` now makes tol32 "incomplete" unless V holds
  on both members. H32′'s V is read from W4b-2k's corrected re-reading (`W4b2k_review.json`), else from its landed E. U9 tests
  this through `stage_E`.
- **W's evidence.** `w_reading` now needs each replay once, with the set's chunk name, and M-I1 whole (`pass_` as well as an
  exact pressure). Before, it accepted duplicate records and checked only `exact`. `_w_meter` now reads a missing, empty or
  non-finite end state as no pond, where before it gave 0 L. Tests: U11, U12.
- **The extrapolation** now follows the registration's first-order rule (p8 + d4). Before, it used the observed ratio. W reads
  "mixed", so it is not computed for this package. U3's expectation changed with it.
- **The boundaries.** U10 tests the exact half (settling), one float above it (mixed), exact equality (not settling) and the
  all-zero case. The all-zero case reads "settling" because that row comes first, and the docstring now says so. No tolerance was
  added to the frozen rule. U10 tests existing behaviour, so it fails only on the docstring before the code.
- **The scoring** (U13). P3 now uses the registered literal (|q2 − 0.436900|; the code used p1, 2.35e-7 L away). P10 now has a
  count clause (35 items) beside the key equality. A missing fact is now unread, not a miss. P8 reads the gated state.
- **The supplement** (`W4b2m_review.json`, archive only, 0.1 s). The corrected readers give the landed readings unchanged: W
  "mixed", the status "pass (×0.001 against ×0.0001 at /32)", the scores 7 hits with P3, P4 and P7 missed.

Tests: `test_w4b2m.py` 14, `test_w4b2k.py` 19, `test_w4b2h.py` 16, `test_w4b2j.py` 18, all passed. No shared code changed.

### 8.4 The review's diagnostics, read from the archive (`W4b2m_review.json`; post hoc, gating nothing)

**Chunk 73's two start states and forcing (W32 = H32′'s, W16 = H16′'s):**

| quantity | W16 | W32 | W32 − W16 |
|---|---|---|---|
| sump pond at the start (L) | 9.891864 | 9.891753 | −0.000111 |
| domain storage at the start, incl. specific storage (L) | 4,467.99782 | 4,468.05456 | +0.05675 |
| start pressure (cells that differ; largest \|Δp\|) | — | — | 7,081 of 11,520; 0.1807 m |
| source field (cells that differ); booked source over the chunk (L) | −5.970990 | −5.970791 | 171 cells; +0.000199 |

The storage difference is larger than the 0.0373 L gap to explain. That does not show that storage causes the gap, but it rules
out setting the start state aside.

**The seeds and the first accepted steps (d):**

| replay | MaxStep | seed (`InitialStep`) | first three accepted steps |
|---|---|---|---|
| W32 s=1 | 0.000127 | 1.7e-05 | 2.21e-05, 2.873e-05, 3.735e-05 |
| W16 s=2 | 0.000127 | 0.0001025 | 0.000127, 0.000127, 0.000127 |
| W16 s=1 | 0.000254 | 0.000205 | 0.000254, 0.000254, 0.000254 |

At equal MaxStep, W16 starts at the cap and W32 grows from about a sixth of it.

**The carried step.** M41′'s seed is the previous chunk's last accepted step, clamped to the cap. In both twins, chunk 72's last
step is shortened to land on the chunk's end (3.472e-03 d into the chunk). H32′'s 33 steps end with steps of 1.08e-04 d, then
1.74e-05 d. H16′'s 23 steps end with steps of 2.17e-04 d, then 2.050766e-04 d. So chunk 73's seed is set by how chunk 72's steps fall against its end. That
is an archive fact, not a tested cause.

**The ladders:** the equal-cap gaps (p_s − q_2s) are 0.03728, 0.01209 and 0.00348 L. The apparent orders log2|d2/d3| and
log2|d3/d4| are 0.272 and 0.525 (descriptive). The registered projection formula on W16's equal-cap /32 → /64 change gives
0.160 b, against 0.062 b on W32's.

**tol32 at the 37 host′ items:** at most 0.000202 b.

### 8.5 The next step (replaces §4's two orders; each Arik's call)

tol32 "pass" supports ×0.001 for K′. W "mixed" calls for a registration on the host step at the rain-off transient **before**
K′ (prereg §5). The review recommends that order, and so do I. K′ first remains possible only as an explicit change of plan.

**The local registration (chunk 73, frozen replays, seconds each).** Cross the factors instead of varying one first step at one
start:
- At a fixed MaxStep, cross both archived start pressure fields with both seeds, with the forcing held common. That is four
  cells. Repeat with the other archived forcing, for eight.
- Include the original native-input combinations as identity controls.
- Repeat the informative cells at /64 if the result is to inform K′'s expectation.
- Keep every other deck key: tolerance, growth factor, minimum step, stop time and solver settings. Register exactly which files
  and keys may differ.
- Readings: the accepted clocks; the seed and the first accepted step apart; the rowwise pond and storage at start and end; the
  drain-down within the chunk; the domain balance; the spatial pressure differences; and the registered sum of the end ponds.
  Report factorial differences and interactions. Do not infer a mechanism from one endpoint sum.
- Gates: exact input provenance, deck gates, full stop-time coverage, mapped histories and rebuilt norms on every replay. The
  identity and ledger checks apply to the unchanged controls only.
- The carried-step fact (§8.4) is a candidate factor: the seed comes from chunk 72's shortened last step.

**K′ afterwards.**
- Keep (1/256, rnd(ΔK/64), 80) at ×0.001 as the joint comparison against H32′.
- Keep the schedule, the physics, the executable, the forcing, the retry rules and the controls not changed.
- Require D, V (as gated in §8.3), A1–A10 in their roles, A6 at every endpoint, M40, strict M43, full meter coverage and rebuilt
  norms.
- Use the same 1,640 keys, budgets and three states, with signed differences and the carried exception sets.
- Comparisons with H16′ and J2′ state their changed controls. Comparisons with H32″ are mixed-control comparisons. H32 stays not
  accepted.
- Read K′'s carried seed into chunk 73; do not assume it.
- Before K′ is used as a qualified setting, register a tolerance check at the finest setting.
- A joint pass does not isolate the convergence of each component and does not exclude cancellation.
- Price the local test and K′ apart. H32″'s 19.3 min alone is a reference, not a runtime estimate for /64.

### 8.6 Errors of mine (in addition to §6)

- **The tolerance gate.** `stage_E` let tol32 pass without V on both members, against the registration (§3.2–§3.3). The landed
  V holds on both, so no landed value changes.
- **The extrapolation** was coded as an observed-ratio formula, not the registered first-order rule. It was not used.
- **W's readers** accepted duplicate records, checked only M-I1's exact pressure, and gave a missing end pond as 0 L. None
  occurred in the landed archive.
- **The scoring** used p1 for P3's registered literal, had no count clause for P10, and scored a missing fact as a miss. No
  landed score changes.
- **Causal claims beyond the design:** "the tolerance plays no part"; "MaxStep alone"; "likely the chunk's first step"; "host cap
  alone"; and "K′ halves the start step through M41′", which is wrong. I also wrote "first step" where the deck sets a seed.
- **The next-step framing** offered two equal orders against the registered "mixed" row.
- **U3's boundary repair** moved the fixture but did not test the boundary. U10 does now.
