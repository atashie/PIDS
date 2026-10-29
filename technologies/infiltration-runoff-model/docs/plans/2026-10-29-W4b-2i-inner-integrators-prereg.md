# W4b-2i pre-registration — the inner time integrators at a fixed schedule, and the host tolerance on the fine schedule

**Date:** 2026-10-29, registered before any build or run.

**Parent:** the W4b-2v record (`validation/sanity/W4b-2v_numerical_qualification__2026-10-29.md`), §15.2 and §15.5 steps
2–3, and Codex's W4b-2v review (`validation/sanity/W4b-2v_critical_review__2026-10-29.md`, untracked), §3 and §6 steps 2–3.

**Registered on Arik's** "Integrate codex's findings then proceed" (2026-10-29). The build waits for Arik's call: build as
registered, or a Codex prereg review first.

**Status:** FINAL when committed. Deviations go in §8 before the affected gate or reading is evaluated.

**Label.** W4b-2i ("the inner integrators").

**The question.** W4b-2v found that halving every chunk (S1) moves the storm-time storage and exits by up to 2.68 τ. The
schedule sets three things at once (W4b-2v record §15.2):
- the coupling interval;
- the sub-models' step cap;
- the host's step controls.

This package refines the two inner integrators one at a time, at K_fo's fixed schedule. It also checks the host tolerance on
S2's fine schedule, where the host residual grew fourfold. It does not change the coupling interval. That is the next step
(record §15.5 step 4), and its design depends on this package's readings.

| arm | its base | the one change | the question |
|---|---|---|---|
| R | W′ (W4b-2v) | submodel_dt_frac 1/128 (from 1/64): the sub-models' step cap equals S1's | does the sub-models' cap carry the schedule sensitivity? |
| N | W′ | the host's InitialStep and MaxStep × 1/2 (M41) | does the host's stepping carry it? |
| H2 | S2 (W4b-2v) | host tolerance ×0.001 (from ×0.01), on S2's schedule | does the fine schedule's host residual reach the decision quantities? |

**Two new constructions,** both diagnostics or options that are off by default:
- **M40,** a record of the sub-models' steps (§2.1). It is off by default, and it changes no march.
- **M41,** a host step fraction (§2.2). At its default 1 it is bit-identical.

W″, the baseline re-run with M40 on and M41 at 1, is the identity gate. It also records where the baseline's sub-model cap
binds.

**The candidate stays a candidate.** The registered contact stays every registered run's default until Arik adopts a
construction. No W4b-2v, W4b-2s or W4b-2q gate, reading or prediction is re-read.

**Archive:** `~/parflow-runs/w4b2i/` (fresh). Read only:
- `~/parflow-runs/w4b2v/`: `Wp/`, `S2/`, `W4b2v_Wp.json`, `W4b2v_S1.json`, `W4b2v_S2.json`, `W4b2v_E.json`, `W4b2v_review.json`;
- the `M_S2` meter: `W4b2v_M_S2.json` and `M_S2_meter.npz`;
- `~/parflow-runs/w4b2q/`: `W4b2q_E.json` (τ), and K_fo's `coupled.npz` (the schedule);
- `~/parflow-runs/w4b2s/`: `W4b2s_M.json` and `M_W_meter.npz` (W′'s meter, as in W4b-2v §2.3).

Units: m³ unless stated; 1 L = 1e-3 m³, 1 mL = 1e-6 m³; times in d. τ is W4b-2q's comparison tolerance (W4b-2q prereg §4.1).

**Not in this package:**
- a change of the coupling interval, or a new coupling algorithm;
- S2 or an extrapolation as a reference (W4b-2v record §15.5);
- a native active-dry-wall test;
- any change of a physical law: capture, pending delivery, intake, contact, storage, outlet. The pending delivery and the
  capture semantics stay as they are;
- a second refinement of any inner setting, or a fallback setting for a failed arm.

## 0. What this package is

A one-change comparison per arm, against that arm's own base:
- R and N against W′, on K_fo's 80-chunk schedule;
- H2 against S2, on S2's 320-chunk schedule.

The three readings are separate. They are not a shared budget. The W′–S1 difference on W4b-2v's 616 exceptions is then split,
as a screening attribution, into the parts R and N carry and the remainder. The remainder holds the coupling interval and
every interaction (§3.5).

### 0.1 Facts from the code and the archives, read at registration (NOT predictions)

- **F1. The sub-models' cap.** W's lumped contact keeps a wet and a dry `RadialRichards` model per segment
  (`coupler.py:448–464`), advanced at `:955–981`. `RadialRichards.advance_to` caps each sub-step at
  `dt_cap = (t_target − t) * dt_max_frac`: the chunk times the coupler's `submodel_dt_frac`
  (`network/pids_network/exchange/radial.py:256–262`). W's runs set `submodel_dt_frac = 1/64` (`w4b2.v4_kw`; W4b2v_Wp.json `coupled.submodel_dt_frac`
  0.015625). The controller doubles the step after ≤ 3 Newton iterations, grows it 1.5 times after ≤ 5, halves it on a
  failure, and carries it across chunks per model (`self.dt`). So on S1 the cap is (chunk/2)/64 = chunk/128, which is R's cap
  on K_fo's chunks.
- **F2. The sub-models' steps are not archived.** `RadialRichards.history` is a 400-entry buffer in memory, and `coupled.npz`
  holds no sub-model step record (W4b-2v record §15.2). Where the cap binds is unknown. The class already has two diagnostic
  hooks that do not change the march: `monitor` (M33) and `recorder` (M34).
- **F3. The host's step controls.** Each chunk is one ParFlow run with stop = dump = the chunk, MaxStep = the chunk,
  InitialStep = max(rnd(d0 · 0.8^m), BASE), growth 1.3. Here d0 is the ladder's step from min(the carried step, the chunk),
  and m is the dump retry. MinStep = InitialStep · 1e-3 (`parflow_host.py:923–942`, `:638–642`). The carried step is the
  last step of the previous run (`:1012`).
- **F4. The baseline's host steps** (W4b2v_review.json `accepted_steps`; the ledger's step times):
  - W′'s 80 accepted runs took 366 steps, median 3 per run, with the median step 0.19 of the chunk;
  - 25 steps are longer than the chunk/2, 131 longer than the chunk/4, and 234 longer than the chunk/8;
  - the first step is 0.30 of the chunk at the median;
  - S1 took 665 steps, at a median 4.1e-4 d against W′'s 7.0e-4 d.

  So MaxStep = the chunk/2 alone would bind on 25 of 366 steps. That is why M41 scales InitialStep too.
- **F5. The host tolerance.**
  - On K_fo's schedule, T (×0.001) moved no OBS item by more than 0.0051 τ. Its host residual at t_b was −3.9 mL, against
    −79.9 mL at ×0.01.
  - On S2's schedule at ×0.01, the residual is −76.1 mL at 0.083 d and −301.3 mL at t_b (W4b2v_S2.json `resid_ss_to`).
  - T cost +9 % wall and +17 % Newton iterations on K_fo's schedule.
- **F6. The S1 exceptions.** W4b-2v's 616 comparable OBS items with |S1 − W′| > τ/9 (W4b2v_E.json `items`) are the
  attribution's set (§3.5). 504 of them still have |S2 − S1| > τ/9 (W4b2v_review.json `s2_all`).
- **F7. The readers.** W4b-2v's readers carry over unchanged:
  - the read rule (prereg §8-1 (a));
  - `categorize` with the repaired `package_reading` (record §15.4);
  - the event reader;
  - `paired_bracket` (record §15.3);
  - `accepted_steps`.
- **F8. Costs** (W4b-2v): W′ 656 s, S2 1,580 s, T 717 s, the M replays 44–70 s, E 2 s.

## 1. Stages and order

B (tests first, then code, then the suites) → W″ (the identity, with the baseline's M40 record) → {R, N, H2} concurrently →
M (each arm) → E → summary → the record.

- Each run directory is fresh, and a JSON once written is not rewritten.
- An arm that stops reads "not read" at the endpoints it did not reach, by W4b-2v's read rule.
- `pmset -g batt` is read and logged before every long launch (W′-class or longer). Long stages run under
  `caffeinate -s -i` on AC power. A stage that must run on battery is logged as a deviation before it starts.

## 2. Constructions

### 2.1 M40 — the sub-models' step record (a diagnostic; off by default)

`run_coupled(..., substep_record=False)`. When it is on:
- each `RadialRichards.advance_to` call counts, per call, the accepted sub-steps, the steps the cap bound (the controller's step
  was larger than `dt_cap`), the failures, and the smallest and largest accepted sub-step;
- the coupler keeps the count of the evaluation it retains for each accepted chunk, per segment, for the wet and the dry
  model;
- run_coupled writes them to `coupled.npz` as `substeps`, with the field names in `substeps_names`.

It changes no march and no stored value: the counters are read beside the controller, as M33 and M34 are. Off, nothing is
written. U1 shows bit-identity off and on, on W4b-2t's mock, apart from the new arrays. U2 checks the counts on a synthetic
march.

### 2.2 M41 — the host step fraction (default 1, bit-identical)

`ParFlowHost(step_frac=1.0)`, passed through `run_coupled(..., host_step_frac=1.0)`. In `run_chunk`, InitialStep =
max(rnd(d0 · 0.8^m · step_frac), BASE) and MaxStep = rnd(dt · step_frac). The carried step, the growth, the ladder, the dump
retries, MinStep's rule and the stop are unchanged. At step_frac = 1 both expressions equal today's exactly:
- dt is a multiple of BASE, so rnd(dt) = dt;
- a factor of 1.0 is exact.

U3 checks the deck keys `build_host_run` receives, at 1 and at 1/2, with a stub host run.

### 2.3 The runs

Each arm is W4b-2v's `_arm_run` for its base, with `final_checkpoint=True`, `substep_record=True`, its own log header and
wall cap, and the one change:

| run | base call | the change | wall cap |
|---|---|---|---|
| W″ | W′ (W4b-2v `_arm_run`, arm Wp) | substep_record=True, host_step_frac=1.0 explicitly | 60 min |
| R | W′ | substep_record=True, submodel_dt_frac=1/128 | 120 min |
| N | W′ | substep_record=True, host_step_frac=0.5 | 180 min |
| H2 | S2 (halve(halve(K_fo))) | substep_record=True, host_tol_factor=0.001 | 240 min |

U4 compares each arm's `run_coupled` keywords with its base's. It excludes log, log_header, final_checkpoint, wall_cap_s,
substep_record and the one change.

### 2.4 M — the meter

H1's construction (W4b-2v §2.3) on each arm's accepted chunks, with M-I1 and M-I2 against the arm's own archive.
- W″ is not metered: on an identity pass, W′'s meter (W4b-2s's M_W) serves.
- S2's meter (W4b-2v's M_S2) serves H2's base.

### 2.5 The driver and B (tests first)

`parflow/cases/w4b2i.py` reuses W4b-2v's readers by import and changes none of them. Its own pure readers are:
- the identity against W′, with the M40 arrays excluded;
- the per-arm contributions and categories;
- the attribution;
- the M40 summaries.

**B:**
- U (`network/tests/test_w4b2i.py`, written before the code: U1–U8 below, and each fails on import before the code);
- the network suite with no new failure, its two registered xfail-strict skips unchanged;
- the cases suite.

All must pass before any native run.

The tests:
- U1, M40: off and on bit-identical on the mock;
- U2, the M40 counts;
- U3, M41's deck keys;
- U4, the arms' keywords;
- U5, the identity comparator on synthetic archives: it passes on W′ plus M40, and fails on any other change;
- U6, the per-arm categories and the package reading, including an unread arm behind a sensitivity;
- U7, the attribution's shares on synthetic values;
- U8, the M40 reader on W″-shaped synthetic records.

## 3. Gates and readings

### 3.1 B (`W4b2i_B.json`)

As §2.5.

### 3.2 W″ — the identity (`W4b2i_Wpp.json`)

W″ passes when it is bit-identical to W′ (W4b-2v's archive) on:
- every iterate record;
- every `coupled.npz` series except `substeps` and `substeps_names`, and the ledger rows except their wall_s;
- checkpoints c0001–c0081;
- every native evaluation's deck and `press.00001`.

Its `substeps` has one entry per accepted chunk and segment, for both the wet and the dry model. On a pass, W″'s M40 record
is the baseline's sub-model step record. M38 on W″ covers chunks 0–79.

### 3.3 Each arm's acceptance (`W4b2i_E.json`, `A`)

W4b-2v's A1–A10 (its §3.3 and §8-1 (a)), on each arm's own schedule. H2 is read at an endpoint only when no accepted host run
ending at or before it used rung 2: rung 2 at ×0.001 is 1e-8, the ×0.01 baseline's rung 0 (W4b-2v F5, its T condition).

### 3.4 The contributions and the categories (`W4b2i_E.json`, `items`, `events`)

**The contributions.** For each OBS item at each endpoint:
- e_R = |R − W′|;
- e_N = |N − W′|;
- e_H = |H2 − S2|.

**The budget.** Each arm is read against b = τ/9 on volumes, depths and transfers, as in W4b-2v. Its base's closure term
must be ≤ τ/3: W′'s for R and N, S2's for H2. Events use b = τ/3, with W4b-2v's event reader in the arm's "rep" role and the
base in the "res" role. The paired detection brackets (W4b-2v record §15.3) are reported beside each event, gating nothing.

**The categories, per arm,** are W4b-2v's: "not comparable", "sensitive (⟨arm⟩)", "not within budget on closure", "not read
(⟨arm⟩: ⟨cause⟩)", "within budget". They follow the precedence of W4b-2v §8-1 (c). Each arm's package part uses the repaired
`package_reading` on its own items and events:
- "within budget";
- "within budget except ⟨n⟩ items";
- "incomplete (⟨arm⟩)".

**The named items** are W4b-2v's: V_F and the depth at 0.167 d, and (iv) out from 0.208 d. They are reported apart.

### 3.5 The attribution (`W4b2i_E.json`, `attribution`; reported, gating nothing)

On W4b-2v's 616 S1 exceptions, with d_S = S1 − W′ (signed, nonzero on each), the signed shares are:
- s_R = (R − W′)/d_S;
- s_N = (N − W′)/d_S;
- the remainder ρ = 1 − s_R − s_N.

They are reported per item, and as the median and the interquartile range by observable and endpoint.
- ρ holds the coupling interval, S1's mid-chunk host restarts (which N does not reproduce), the sub-models' boundary
  truncation and every interaction. It is a screening split, not a decomposition.
- N is a comparable host refinement, not S1's host history. F4's step counts and N's accepted steps are reported beside it.

### 3.6 The package reading

| part | reading |
|---|---|
| the identity | "passes" / "fails". On a fail, the package reads "not readable (identity)" and nothing else is read |
| the sub-models' cap (R) | R's package part (§3.4) |
| the host's step controls (N) | N's package part |
| the fine-schedule host tolerance (H2) | H2's package part |

### 3.7 Predictions (registered; separate from the readings)

- **P1.** B passes on its first reading (high).
- **P2.** W″ passes §3.2, and M38 on W″ covers chunks 0–79 within 1e-12 m³ (high).
- **P3.** R and N each reach t_b, accepted, with no flag (moderate).
- **P4.** H2 reaches t_b, accepted, with no flag and no rung-2 chunk (moderate).
- **P5.** W″'s M40 record shows the cap binding on at least one sub-step in more than half of the accepted wet
  segment-chunks (low).
- **P6.** R reads "within budget" (low–moderate).
- **P7.** N reads "within budget" (moderate).
- **P8.** H2 reads "within budget" (moderate).
- **P9.** N's accepted host runs take 1.3–2.0 times W′'s 366 native steps (moderate).
- **P10.** On the 616 S1 exceptions, the median remainder share ρ is ≥ 0.5 (low–moderate).
- **P11.** On every accepted arm, the dry-wall exchange Ed is exactly 0, and F_dry is nonzero on the open side of every
  closure and reopening (high).
- **P12.** On every accepted arm, the subsurface intake ((ii) + (iii) gross in) stays below 1 L at every endpoint (high).

A miss stays a miss.

## 4. Costs, wall caps, conduct

**Predicted wall time:**
- B: about 50 min (the suites);
- W″: about 11 min;
- R, N and H2 concurrently: about 30–50 min. H2 is the longest, at about S2's 26 min plus ×0.001's cost; N's extra host
  steps cost the most uncertainty;
- M: about 1–2 min per arm;
- E: under a minute.

**Wall caps** as §2.3, soft (checked at chunk ends). An arm that reaches its cap stops there, and the endpoints after it read
"not read (cap)".

**Conduct.**
- This prereg is committed before any build or run, and the tests come before the code.
- A deviation is logged in §8 before the affected reading.
- Every number in the record is read from a named archive file.
- Run directories are fresh, and a JSON once written is not rewritten.
- The power source is read and logged before each long launch (§1).
- Nothing is pushed.

**The record:** `validation/sanity/W4b-2i_inner_integrators__<date>.md`.

## 5. What comes out, and the decisions it feeds (each Arik's call)

**R and N both "within budget".** At K_fo's schedule, neither inner integrator moves a decision quantity when it is refined
twofold. S1's change then lies in the coupling interval, its restarts and their interactions, by elimination (ρ, §3.5).
Next: the coupling-interval package (record §15.5 step 4), run with W′'s inner settings, or a better coupling algorithm in
its own package, with the physical laws fixed.

**R "within budget except ⟨n⟩".** The sub-models' cap carries part of the sensitivity. Step 4 then runs with the cap
registered at R's setting or finer. M40's record shows where the cap binds, so a targeted cap can be registered instead of a
global one.

**N "within budget except ⟨n⟩".** The host's stepping carries part of the sensitivity. Step 4 then runs with the host's step
controls registered at N's setting or finer. The coupling interval is compared only between runs whose host steps are
controlled alike.

**H2 "within budget".** ×0.01 is adequate on S2's schedule too, so S2 stays a finer candidate at ×0.01. It is still not a
reference (record §15.5).

**H2 "within budget except ⟨n⟩".** Finer schedules need the tighter host tolerance. Step 4's fine arms run at ×0.001.

**"incomplete".** The arm's failure gets a bounded diagnostic, registered first. No fallback setting runs here.

**"not readable (identity)".** A deviation: the cause is found before anything is read.

**Whatever this reads,** it supports no physical construction change, no claim of better physics, and no adoption beyond
this window.

**Not on any outcome:** the ladder, W5, a placement change, or a joint tuning of capture, storage, contact and outlet.

## 6. Not done here

- No change to the registered contact or its default, and no physical law changed.
- No coupler or host change except M40 (off by default) and M41 (default 1).
- No change of the coupling interval, and no new coupling algorithm.
- No re-reading of W4b-2v, W4b-2s or W4b-2q.

## 7. Open questions this registration does not answer

- Whether the inner settings are themselves converged. This package measures one twofold step past the baseline on each.
- What the restarts contribute: N refines the host's steps, not S1's restart pattern.
- Whether the event timing differences are real at the output grid's resolution: W4b-2v record §15.3 read them as
  unresolved.

## 8. Deviations

None yet.
