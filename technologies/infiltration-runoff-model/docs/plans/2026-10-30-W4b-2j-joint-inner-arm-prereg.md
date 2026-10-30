# W4b-2j pre-registration — the joint inner arm, and event times located inside the chunk

**Date:** 2026-10-30, registered before any build or run.

**Parent:** the W4b-2i record (`validation/sanity/W4b-2i_inner_integrators__2026-10-29.md`), §9.6, and Codex's review of the
landed W4b-2i package (`validation/sanity/W4b-2i_critical_review__2026-10-30.md`, untracked), §8 items 1, 2 and 6.

**Registered on Arik's** "proceed" (2026-10-30), after my recommendation: the review's code fixes tests first, the record's
corrections, then the next registration written around the review's §8. The build waits for Arik's call: build as registered,
or a Codex prereg review first.

**Status:** FINAL when committed. Deviations go in §8 before the affected gate or reading is evaluated.

**Landed 2026-10-30** (`validation/sanity/W4b-2j_joint_inner_arm__2026-10-30.md`). W‴'s registered gate failed on my
registration error (`n_cap_att`, redefined by `a3546f7`); under §8-2 W‴ passes. J reads "within budget" (max 0.879 b,
interaction ≤ 0.086 b). J2 triggered and reads "within budget except 22 items" (1.228 b on the depth rows at 0.167 d);
"not settled" (|J2 − J| ≤ 0.349 b, 8 items above b/3). Every located event pair decides within budget, the 15 named
included. P1 and P3–P10 hit; P2 misses. All launches on battery under §8-1.

**Codex review of the landed package integrated 2026-10-30** (record §9). The readings and the scores stand. §8-2 stays
a post-failure amendment: P2 is a miss, and P3–P10 are conditional on 8-2. The exemption now takes whole counts. §3.4's
b/4 rule now applies to every reading, as registered; the implementation had exempted "resolved beyond budget", and no
landed reading changes. §5 is replaced by record §9.6: a bounded host-step package next.

**Label.** W4b-2j ("the joint inner arm").

**The questions.**
1. W4b-2i refined the three inner integrators one at a time on K_fo's schedule. Each moved no item by more than b = τ/9,
   but N used 0.90 b. Do they stay within budget **together**, and how large is their interaction?
2. Is the joint setting itself settled? A second joint refinement answers this as a finite check, on a registered trigger.
3. W′'s event times are known only to the chunk that contains them. Fifteen depletion timings stay unresolved (W4b-2i record
   §3.3). Can the event times be located inside the chunk, without a new coupling update, and do they then decide?

| run | its base | the change | the question |
|---|---|---|---|
| W‴ | W″ (W4b-2i) | M43 on (the network's within-chunk storage record); nothing else | is M43 nonintrusive? (the identity gate, and the base's located events) |
| J | W‴ | submodel_dt_frac 1/128, host_max_step_frac 1/8 (M41′), network_substeps 40 (M42), together | do R, N and Q stay within budget together? |
| J2 | W‴ | submodel_dt_frac 1/256, host_max_step_frac 1/16, network_substeps 80, together; **only on J2's trigger (§3.5)** | is J settled? |

**One new construction,** off by default: **M43,** the network's within-chunk storage record (§2.1). It changes no state and
no control decision.

**The candidate stays a candidate.** The registered contact stays every registered run's default until Arik adopts a
construction. No W4b-2i, W4b-2v, W4b-2s or W4b-2q gate, reading or prediction is re-read.

**Archive:** `~/parflow-runs/w4b2j/` (fresh). Read only:
- `~/parflow-runs/w4b2i/`: `Wpp/`, `W4b2i_Wpp.json`, `W4b2i_E.json`, `W4b2i_review.json` (the separate arms' items);
- `~/parflow-runs/w4b2v/`: `Wp/`, `W4b2v_Wp.json`, `W4b2v_E.json`;
- `~/parflow-runs/w4b2q/`: `W4b2q_E.json` (τ, the event items), and K_fo's `coupled.npz` (the schedule);
- `~/parflow-runs/w4b2s/`: `W4b2s_M.json` and `M_W_meter.npz` (W′'s meter, which serves W‴ as it served W″).

Units: m³ unless stated; 1 L = 1e-3 m³, 1 mL = 1e-6 m³; times in d. τ is W4b-2q's comparison tolerance.

**Not in this package:**
- a change of the coupling interval, a restart-only arm, or a new coupling algorithm (they are the next package's, §5);
- a fine-schedule run (S1's or S2's schedule) of any kind;
- a change of the host tolerance (W′'s ×0.01 stays);
- any change of a physical law: capture, pending delivery, intake, contact, storage, outlet;
- a third joint refinement, or a fallback setting for a failed run.

## 0. What this package is

Two comparisons on K_fo's 80-chunk schedule, each against W‴:
- **J** refines the three inner integrators together by the factors W4b-2i used one at a time;
- **J2** refines them together once more, if J's trigger fires (§3.5).

And one observation change, on every run: the network's storage path inside each accepted chunk is recorded (M43). The
events are then located on that path, at the network's own substep grid, and read with paired brackets that wide chunks no
longer limit (§3.4).

W‴'s M43 record adds no coupling update. The coupling experiment stays the same; only the observation is finer.

The review's §8 item 2 also asks that the intended combination be checked on the fine schedule. That check belongs to the
coupling package, where the fine schedule and the common physical controls are defined (§5). This package does not run a
fine schedule.

### 0.1 Facts from the code and the archives, read at registration (NOT predictions)

- **F1. The settings.** W′ and W″ run K_fo's 80-chunk schedule (chunks 0.001736–0.020833 d, median 0.003472 d) with
  `submodel_dt_frac` 1/64 (the Coupler default, `coupler.py:208`), the host's MaxStep = the chunk (M41′ None), 20 network
  substeps (W″ explicitly), host tolerance ×0.01, and the interface loop `feedback` = (max_iter 8, tol_p 2e-4, Aitken,
  ω₀ 0.5, on_limit 'flag', max_halvings 2, host True) (`W4b2i_Wpp.json`). With on_limit 'flag', a chunk is never halved.
- **F2. The separate arms** (W4b-2i, each against W′ on 1,640 comparable OBS items): R max 0.0045 b, N 0.9013 b (depth, row
  18, 0.167 d), Q 0.4785 b (depth, row 0, 0.292 d). Every event's detection time equals W′'s.
- **F3. The additive surrogate** (`W4b2i_review.json`, `additive_surrogate`): max |d_R + d_N + d_Q| = 0.0976 τ = 0.879 b
  (depth, row 18, 0.167 d); max |d_R| + |d_N| + |d_Q| = 0.1494 τ = 1.344 b (depth, row 8, 0.292 d); 22 items have the
  magnitudes' sum above b, none the signed sum. Neither predicts J.
- **F4. The network integrator.** `NetworkSolver.run` steps from the chunk start to its end with fixed substeps
  chunk/`Coupler.substeps`, the last truncated (`solver.py:184–209`). It keeps every substep's storage in `Result.V` and the
  times in `Result.times`. The booked chunk takes `V = res.V[-1]` from the last evaluation's solve (`coupler.py:2007`).
  Nothing of `res.V` before its last entry is archived: `coupled.npz` holds V at the chunk ends only.
- **F5. The events.** E1 and E2 are threshold crossings of each row's storage V (`w4b2a.rep_side`, `bracket`, on
  `w4b2r.events`): the onset is the first time V ≥ thr at or before t_a = 0.249984 d; the depletion is the first time after
  t_a with V < thr, given V ≥ thr at t_a; t_b = 0.374982 d ends the window. There are 80 event items (E1, E2 × onset,
  depletion × 19 rows, and the first and median onsets). b = τ/3, with τ = 0.10 t + 0.003472 d (onset) and
  0.10 (t − t_a) + 0.020833 d (depletion).
- **F6. The unresolved timings.** On R, N and Q, 57 events are both observed and 23 jointly censored. The paired detection
  brackets leave 15 unresolved: E1 depletion rows 0–2 and E2 depletion rows 0–11. All 15 lie in chunks of 0.020833 d, against
  b of 0.0082–0.0090 d (`W4b2i_E.json`, `paired`). On the network's substep grid, those chunks have substeps of 0.00104 d
  (20 substeps) and 0.00052 d (40).
- **F7. Costs** (W4b-2i, concurrent where stated): W″ 670 s alone; R 1,151 s, N 745 s, Q 734 s concurrently; the meters
  70–85 s on K_fo's schedule; E and the review stage seconds.

## 1. Stages and order

B (tests first, then code, then the suites) → W‴ (the identity and M43's checks) → J → M_J → E_J (J's reading and J2's
trigger) → J2 and M_J2 if triggered → E → summary → the record.

- Each run directory is fresh, and a JSON once written is not rewritten.
- A run that stops reads "not read" at the endpoints it did not reach, by W4b-2v's read rule.
- `pmset -g batt` is read before every launch, the meters and B included. A launch on battery is refused unless
  `--battery-deviation` names its §8 entry, logged before the launch. Long stages run under `caffeinate -s -i` on AC.

## 2. Constructions

### 2.1 M43 — the network's within-chunk storage record (a diagnostic; off by default)

`Coupler(network_record=False)`, through `run_coupled(network_record=False)`. Off, nothing is recorded or written, and the
run is bit-identical. On:
- At each accepted chunk's commit, the coupler keeps the booked solve's `res.times` (from the chunk start) and `res.V`:
  the solve whose last storage the chunk books (F4). Rejected evaluations are not kept.
- **Archive:** `m43_t` (the times, made absolute by the chunk start, all chunks concatenated), `m43_V` (the matching
  storages, one row per sample, one column per segment) and `m43_off` (each chunk's first index; n + 1 entries). float64.
- **The checks** (W‴'s gate, and reported for J and J2), on every accepted chunk k:
  - the first sample equals the booked V at the chunk start, and the last equals the booked V at the chunk end, bit for bit;
  - the last time equals the chunk end within 1e-12 d;
  - the samples per chunk equal the substeps plus one (a truncated last substep adds one; it is reported, not a failure).
- **Scope.** The main run loop with the interface loop (`feedback=`), which K_fo's runs use. Another path with M43 on raises.
- M43's arrays are kept out of `state()`, the checkpoints and every control decision.

### 2.2 The runs

Every run is W4b-2i's `_arm_run` construction with M40 on (the sub-models' step record) and M43 on:
- **W‴:** W″'s arguments exactly, plus M43.
- **J:** W‴'s, with `submodel_dt_frac` 1/128, `host_max_step_frac` 1/8 and `network_substeps` 40.
- **J2:** W‴'s, with `submodel_dt_frac` 1/256, `host_max_step_frac` 1/16 and `network_substeps` 80.

W4b-2i's M41′ and M42 carry over unchanged. No other argument differs from W‴'s.

### 2.3 M — the meter

H1's meter on J's (and J2's) accepted chunks, as W4b-2i's `stage_M`, with the power gate. W‴ is not metered: it must be
bit-identical to W″, so W′'s meter (W4b-2s's M_W) serves, as it served W″.

### 2.4 The driver and B (tests first)

`parflow/cases/w4b2j.py` reuses W4b-2i's and W4b-2v's readers by import and changes none of them. Tests
`network/tests/test_w4b2j.py`, written before the code:
- **U1.** M43 off and on are bit-identical on W4b-2t's mock (results, records, checkpoints, final states); its arrays'
  shapes; the first and last samples equal the booked V.
- **U2.** M43 over a halved chunk keeps only the accepted evaluation's path; over a stop with the terminal checkpoint, the
  booked chunks only.
- **U3.** The located events (§3.4) on synthetic series with known crossings: the first crossing, the censoring at t_a and
  t_b, an excursion inside a chunk, and agreement with `w4b2a.bracket` on the chunk ends when there is one substep.
- **U4.** The located paired bracket: its widths, the resolution check, the readings.
- **U5.** The runs' arguments: each is W‴'s with exactly its registered changes.
- **U6.** W‴'s identity comparator: W″'s files plus exactly M43's three keys; any other change fails.
- **U7.** W‴'s complete gate at every consumer: the launches, E and the predictions (a failing identity, M40 or M43 check).
- **U8.** The interaction diagnostic (§3.3), J2's trigger and its reading (§3.5).
- **U9.** The power gate at every launch, the meters included, and `main` forwarding the deviation.

B runs `test_w4b2j.py`, the network suite and the cases suite. M43 changes shared code.

## 3. Gates and readings

### 3.1 W‴ — the gate (`W4b2j_W3.json`)

All of:
- **the identity against W″:** every iterate record and iterates.json's header; every `coupled.npz` key bit-equal except
  exactly `m43_t`, `m43_V` and `m43_off` (W″ has none; the ledger's wall_s exempt); the same checkpoint set c0001–c0081, each
  equal; every native deck and press.00001 byte-equal (W4b-2i's comparator with the exemption changed);
- **M40:** present, and reconciled with W‴'s checkpoints on all 3,040 entries (W4b-2i's `m40_check`);
- **M43:** present, and its checks (§2.1) pass on all 80 chunks.

Nothing else runs or is read unless W‴ passes. The launches, E and the predictions read this one gate.

### 3.2 J — the reading (`W4b2j_E.json`)

J against W‴, by W4b-2i's per-arm readers: A1–A10 with the rung rule; the 1,640 comparable OBS items at the eight endpoints,
b = τ/9, W4b-2v's `categorize`; the closures (A4–A9); and the events, located (§3.4).
- **"within budget":** every comparable item within b; every both-observed located event pair "within the bracket-based
  budget"; no censoring state that differs from W‴'s; no unread endpoint.
- Otherwise W4b-2v's categories, each exception listed.

J's M40 check and M43 check are reported in its A record. They are not acceptance conditions.

### 3.3 The interaction (reported; gating nothing)

On every comparable item: d_J = J − W‴, and the interaction ι = d_J − (d_R + d_N + d_Q), with W4b-2i's d_a = a − W′
(W‴ = W′ bit for bit). Reported: max |ι| / τ, its item, the items with |ι| > b/3, and d_J beside the additive surrogate. ι is
a finite interaction diagnostic. It is not a decomposition, and no ratio of it is a fraction of error.

### 3.4 The located events (every run)

- **The dense series.** For each run, the samples of M43 in time order, each chunk's first sample dropped after the first
  chunk (it repeats the previous chunk's end). Each chunk's last sample is placed at the chunk end, so t_a and t_b are on
  the grid.
- **The crossings.** `w4b2a.bracket` on the dense series, with the registered thresholds: the first dense sample at or
  past the threshold, under the same censoring as F5. An event in the dense series that the chunk ends do not show (an
  excursion inside a chunk) is reported per run and counted. The located event stays the first crossing.
- **The paired bracket.** W4b-2v's `paired_bracket` on the located times, each run's own dense step before its event:
  "within the bracket-based budget", "resolved beyond budget" or "unresolved".
- **The resolution check.** A located pair decides only if its bracket width (the two dense steps) is at most b/4; otherwise
  it reads "unresolved (localization)".
- **The chunk-end reading** (W4b-2v's `events_of`, as W4b-2i read it) is reported beside it for continuity. The located
  reading decides the events.
- The 15 items of F6 are reported by name.

### 3.5 J2 — its trigger and its reading

- **The trigger:** J's largest comparable e/b is above 1/2, or J reads other than "within budget". Then J2 runs.
- **J2's reading** against W‴: as §3.2.
- **"Settled at J":** |J2 − J| ≤ b/3 on every comparable item that both read. Otherwise "not settled", with the items
  listed. Reported beside it: the median of |J2 − J| / |J − W‴| on the items where |J − W‴| > b/10, and the located event
  pairs J2–J with paired brackets at b/3. Those event pairs do not enter "settled": on the 0.020833-d chunks their bracket
  widths (about 0.0008 d) are not below b/12, so the resolution check of §3.4 would not hold.

This is one further finite refinement. It is not a convergence study, and no extrapolation is read.

### 3.6 The package reading

One line per part: W‴ (passes or fails), J (§3.2), J2 (§3.5, or "not triggered"), the located events (§3.4), and the 15
named items. No part is read where W‴ fails.

### 3.7 Predictions (registered; separate from the readings)

- **P1.** B passes on its first reading (high).
- **P2.** W‴ passes §3.1 (high).
- **P3.** J reaches t_b, accepted, with no flag and no rung-2 run (moderate–high).
- **P4.** J reads "within budget" on the OBS items (§3.2) (moderate).
- **P5.** max |ι| ≤ b/3: the interactions are small (moderate).
- **P6.** J2's trigger fires (high).
- **P7.** J2 reads "not settled": the host's step still moves the depth rows by more than b/3 (low–moderate).
- **P8.** Every both-observed located event pair J–W‴ decides; none reads "unresolved" (moderate–high).
- **P9.** The 15 items of F6 read "within the bracket-based budget" for J–W‴ (moderate).
- **P10.** No excursion inside a chunk on W‴ or J (moderate–high).

- P4 and P5 are not independent: with small interactions, J tracks the surrogate, whose largest signed value is 0.88 b (F3).
- P7's reasoning: N's change W′ → chunk/8 was about 0.1 τ; if the host's error is first order in its step, chunk/8 →
  chunk/16 moves the same items by about half of that, 0.45 b, above b/3.
- P2 and P10 are mostly instrumentation checks.

A miss stays a miss.

## 4. Costs, wall caps, conduct

- W‴ about 11 min alone; J about 20–25 min; J2 about 40 min (four times W′'s sub-model steps, about 16 host steps per
  chunk); each meter about 2 min; E and the summary seconds. Soft wall caps: W‴ 60 min, J 120 min, J2 240 min.
- J runs alone after W‴; J2 after J's reading. They do not run concurrently, so their walls are comparable with W″'s.
- Power, caffeinate and deviations: §1.

## 5. What comes out, and the decisions it feeds (each Arik's call)

| outcome | what it supports | next |
|---|---|---|
| W‴ fails | nothing is read | the M43 defect, in a new registration |
| J "within budget", J2 not triggered | W′'s inner settings and J's pass the joint screen on K_fo | the coupling package uses J's physical inner controls |
| J "within budget", J2 "settled at J" | J's inner controls pass a finite further check on K_fo | the coupling package uses J's physical inner controls |
| J2 "not settled" | the inner error at J's level is material against b/3 | the coupling package uses J2's controls, or a further inner package |
| J exceeds the budget | W′'s inner settings fail the joint screen | J2's reading decides which controls; then as above |

In every outcome, a pass is a finite sensitivity result on K_fo's schedule. It is not convergence, and it does not certify
any setting on another schedule.

**What the next package (the coupling interval) must register,** whatever the outcome (Codex's landed review §8 items 3–5;
W4b-2i record §9.6):
- **Common physical inner controls.** The inner controls are set as physical times tied to the common coarse intervals ΔK:
  the radial cap ΔK × (J's or J2's fraction), the host cap rnd(ΔK × its fraction), the network step ΔK / its substeps. A
  finer schedule keeps those physical values. It does not apply the fractions to each finer chunk again. The odd-clock
  rounding, the forcing boundaries, the starts, the carries and the terminal truncations are registered, and the realized
  step histories are archived and compared.
- **The inner check on the fine schedule.** The intended controls are checked once more on the finest schedule used, as
  J2 checks them here.
- **"Restart-only" defined.** The coarse coupling updates, the contact and far-field updates, the source fields and the
  coarse-boundary bookkeeping stay fixed while the host's restart boundaries change. The source integrals, the pending
  transfers, the host state and the step carry are stated across the subdivision. An arm that changes the carry or the
  truncation as well is named for that combination.
- **Successive schedules.** Coarse → half and half → quarter, if a refinement trend is claimed; all items and signed
  differences recomputed. S1 and S2 are context, and S2 stays a candidate, not a reference.
- **The host tolerance.** One tolerance across the compared arms, its sensitivity checked on the intended fine
  configuration. ×0.001 is a reasonable choice; H2 does not show that it has converged.
- **The events.** M43 on every arm, the located reading (§3.4) as the event decision. With a common physical network step,
  every schedule's dense grid has the same resolution.

Unchanged: no physical construction change, no claim of better physics, no adoption.

## 6. Not done here

The coupling interval; a restart-only arm; a fine schedule; the host tolerance; a third joint refinement; any physics.

## 7. Open questions this registration does not answer

- Whether the inner sensitivity on a finer schedule matches K_fo's (the next package's inner check).
- Whether the network's within-chunk path is the right physical time of an event. It is the represented model's own path
  under the chunk's constant forcing; the forcing itself changes only at chunk boundaries.
- Whether the onset items, already decided on the chunk ends, change category when located.

## 8. Deviations

**8-1 (logged 2026-10-30 09:13 EDT, before B and before any native run): the launches start on battery.** On Arik's "start on the
battery now" (2026-10-30), after I reported that the Mac was on battery and offered this deviation. `pmset -g batt` at
logging: `Now drawing from 'Battery Power' -InternalBattery-0 (id=7209059)	92%; discharging; 14:40 remaining present: true`.
- **Scope.** The package's launches in §1's order: B, W‴, J and J's meter, then J2 and its meter if the trigger fires.
  Each runs with `--battery-deviation 8-1`; the launcher does not wait for AC. A stage that starts on AC runs on AC.
- **The record.** The driver reads `pmset -g batt` before and after every launch and stores both in the stage's JSON.
  The power at each launch is reported in the record.
- **The effect on the readings: none expected, and none is claimed from it.** The power source enters no deck, input or
  setting. `caffeinate -s` has no effect on battery, but `-i` still holds off idle sleep. A sleep pauses the processes, and
  `perf_counter` excludes it, so a pause changes elapsed time only. The walls become less comparable with W″'s (§4). The
  gates (B, W‴'s identity against W″) are the evidence on the battery-run stages.
- **Risk.** The planned work is about 2 h of sequential runs at 92 % charge. A low-battery sleep pauses the runs; it does not
  change a value.

**8-2 (logged 2026-10-30 10:33 EDT, after W‴'s registered gate failed and before J or any other reading; on Arik's choice "Deviation
8-2, then J"): W‴'s identity exempts M40's `n_cap_att`, within a bound.**
- **What failed.** W‴'s registered gate (`W4b2j_W3.json`): the `coupled.npz` comparison failed on `m40_booked` and
  `m40_proposal` only. The records, the checkpoints c0001–c0081, every native deck and press.00001, and the 58 other keys
  are bit-equal. M40 reconciles on 3,040 of 3,040 entries, and M43 passes on 80 of 80 chunks. J refused to launch, as §3.1
  requires.
- **The cause: my registration error.** `a3546f7` (the W4b-2i review's fix, committed before this registration)
  redefined `n_cap_att` to count the truncated cap-bound attempts too. W″'s archive carries the old definition. §3.1 still
  required those two arrays to be bit-equal. U6 tested the comparator on synthetic M40 arrays that were equal on both
  sides, so it could not catch this.
- **The read-only diagnosis.** Only `n_cap_att` differs: on 2,223 of 3,020 finite booked entries and 498 of 654 proposal
  entries. W‴ − W″ is always 0 or +1, and never above the entry's own n_trunc + n_fail. Every other M40 field is
  bit-equal, the NaN patterns are equal, and `m40_other` and `m40_names` are equal.
- **The deviation.** W‴'s identity compares `m40_booked` and `m40_proposal` with `n_cap_att` exempt only where
  W‴ − W″ lies in [0, n_trunc + n_fail] of W‴'s own entry, with equal NaN patterns. Every other field and key stays
  bit-equal. The re-read is a new JSON, `W4b2j_W3_dev2.json` (`--stage W3g`, archive only). `W4b2j_W3.json` is not
  rewritten. The launches, the meters, EJ and E read the 8-2 gate. Tests U10 come first.
- **What stays.** The registered gate stays failed, and P2 stays a miss: it is scored on `W4b2j_W3.json`. The 8-2 gate
  is reported beside it.
