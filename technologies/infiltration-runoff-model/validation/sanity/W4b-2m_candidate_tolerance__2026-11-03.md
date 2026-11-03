# W4b-2m — the tolerance at the candidate, and the rain-off pond at finer host steps (2026-11-03)

**Prereg:** `docs/plans/2026-11-03-W4b-2m-candidate-tolerance-prereg.md` (`da4668f`). §8 deviation 8-1 (`f33144b`: the launches on
battery, logged before B).

**Build:** tests `19a2a4a` (U1–U8, all failing before the code), driver `4bd99d6` (`parflow/cases/w4b2m.py`), notes `2398d34`. No
shared code changed.

**Archive:** `~/parflow-runs/w4b2m/`: `W4b2m_B.json`, `W4b2m_W.json` (+ `W32/`, `W16/`), `W4b2m_EW.json`, `W4b2m_H32pp.json` and its
run directory, `W4b2m_M_H32pp.json` (+ `M_H32pp/`, `M_H32pp_meter.npz`), `W4b2m_E.json`, `W4b2m_gates.json`. Read only:
`~/parflow-runs/w4b2k/` (H16′, H32′, `W4b2k_E.json`, `W4b2k_window.json`) and through the readers `w4b2h/`, `w4b2j/`, `w4b2i/`,
`w4b2v/`, `w4b2q/`, `w4b2s/`. Every number below is read from these files.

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
- **H32″'s balance improves tenfold again.** Its full residual at t_b is −0.00103 L (H32′: −0.00955 L), with A6 passing at every
  endpoint. Only 0.22 % of its 2,723 steps stop after one Newton iteration (H32′: 2.68 %).
- **The rain-off remainder does not settle by the registered screen under a global host cap down to /256,** with chunk 73's start
  state and forcing fixed. It keeps rising, by smaller steps: 0.4369 → 0.4529 → 0.4661 → 0.4754 L.
- **MaxStep alone does not carry the coupled /16 → /32 change.** From H16′'s start, halving MaxStep raises the remainder from 0.3289
  to 0.3996 L, two thirds of the way to H32′'s 0.4369 L. The two decks also differ in the chunk's first step: H16′'s is 0.000205 d
  (halved to 0.0001025 in the replay), H32′'s 1.7e-05 d (M41′'s carried-step clamp).

**What it does not establish.**
- **Not the accuracy of ×0.001 or ×0.0001.** tol32 is a finite sensitivity screen at one schedule. It is not an error bound.
- **Not host settlement at /32.** The host screen (W4b-2k) exceeded at /16 → /32; nothing here tests /32 → /64 in the coupled run.
  The projection is an input to K′'s registration, not a result.
- **Not the cause of the start-step effect.** The local check shows that something besides MaxStep, likely the chunk's first step,
  carries about a third of the coupled /16 → /32 change. That is not tested.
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
- **The projection for K′:** d2 / (p1 − q1) × 0.4187 b = 0.0160 / 0.1080 × 0.4187 = 0.062 b on V_F total at 0.29165 d, if the
  trench response is proportional to the delivered remainder (W4b-2k record §9.5). An input to K′'s registration.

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
- A registration could therefore take either of these orders. Both are Arik's call:
  - K′ directly, with the projection as a registered expectation;
  - a local first-step check of chunk 73 first, at a fixed MaxStep with the first step varied, which costs seconds.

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
- P7's reasoning assumed the next decade adds an iteration on many steps. It added 5 %.

## 6. Errors of mine in this package

- **U3's fixture** (test construction): it sat exactly on the registered "at most half" line, where rounding reads it as "mixed".
  Corrected after the first run; the rule and the code are as registered.
- **The meter's launch** came 63 minutes after H32″ ended (my wait). No value depends on it.
- **The registration's P3 framing** treated `step_div` 2 from H16′'s start as an equal-cap check while F6 recorded the different
  first step. The result shows that difference matters.

## 7. Sources

- `parflow/cases/w4b2m.py` at `4bd99d6`: `w_set`, `_w_meter`, `deck_gate_w`, `w_state`, `w_reading`, `deck_gate_H`, `tol32`,
  `tol_status`, `score_predictions`, the stages.
- W4b-2k's construction, gates, readers, bounded launcher and meter loop (`parflow/cases/w4b2k.py` at `6c41a6f`), unchanged;
  W4b-2q's `stage_replay`, `chunk_meter`, `_end_quantities`; W4b-2h's readers.
- Tests: `network/tests/test_w4b2m.py` (8), `test_w4b2k.py` (19), `test_w4b2h.py` (16), `test_w4b2j.py` (18), all passed in B.
