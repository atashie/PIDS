# W4b-2i pre-registration — the inner time integrators at a fixed schedule, and the host tolerance on the fine schedule

**Date:** 2026-10-29, registered before any build or run.

**Parent:** the W4b-2v record (`validation/sanity/W4b-2v_numerical_qualification__2026-10-29.md`), §15.2 and §15.5 steps
2–3, and Codex's W4b-2v review (`validation/sanity/W4b-2v_critical_review__2026-10-29.md`, untracked), §3 and §6 steps 2–3.

**Registered on Arik's** "Integrate codex's findings then proceed" (2026-10-29). The build waits for Arik's call: build as
registered, or a Codex prereg review first.

**Status:** FINAL when committed. Deviations go in §8 before the affected gate or reading is evaluated. **Amended
2026-10-29 before the build on the Codex review of the registration** (`validation/sanity/W4b-2i_prereg_critical_review__2026-10-29.md`,
untracked): the amendments are §9, and §9 governs where it differs from §0–§7. The originals are kept with markers.

**Landed 2026-10-29** (`validation/sanity/W4b-2i_inner_integrators__2026-10-29.md`): the identity passes; R, N, Q and H2 each
read "within budget" (N at 0.90 b); all 14 predictions hit. §8 deviations 1 and 2 (B and W″ on battery) were logged before
their launches; the four arms ran on AC.

**Codex review of the landed package integrated 2026-10-30** (record §9). The readings and the scores stand. Four things
change:
- W″'s gate is now enforced as amended (§9-3, §9-4): the identity and both M40 reconciliations, at the launches, E and P2.
  The landed W″ passes it, and P2 re-scores as a hit.
- §9-3's proposal convention is corrected: the proposal is NaN where no correction restored the model. A restored dry model
  has a booked contact march and a finite proposal (record §9.2).
- `n_cap_att` counts every attempted cap-bound step, as §9-3 defines it. The landed field leaves out the truncated ones.
- Each arm's M40 check is reported in its A record. It is not an acceptance condition.

§5 and §9-6's options are replaced by record §9.6: the requirements that the next registration must meet.

**Label.** W4b-2i ("the inner integrators").

**The question.** W4b-2v found that halving every chunk (S1) moves the storm-time storage and exits by up to 2.68 τ. The
schedule sets three things at once (W4b-2v record §15.2):
- the coupling interval;
- the sub-models' step cap;
- the host's step controls.

*(Amended 2026-10-29, §9-1: and a fourth, the network's own backward-Euler step, which this list omitted. Arm Q
tests it.)*

This package refines the two inner integrators one at a time, at K_fo's fixed schedule. It also checks the host tolerance on
S2's fine schedule, where the host residual grew fourfold. It does not change the coupling interval. That is the next step
(record §15.5 step 4), and its design depends on this package's readings.

| arm | its base | the one change | the question |
|---|---|---|---|
| R | W′ (W4b-2v) | submodel_dt_frac 1/128 (from 1/64): the sub-models' step cap equals S1's | does the sub-models' cap carry the schedule sensitivity? |
| N | W′ | the host's InitialStep and MaxStep × 1/2 (M41) *(amended §9-2: a host step cap h = rnd(chunk/8), the starting step clamped to it (M41′))* | does the host's stepping carry it? |
| Q *(added §9-1)* | W′ | the network's substeps 40 (from 20) (M42): the network step equals S1's | does the network integrator carry it? |
| H2 | S2 (W4b-2v) | host tolerance ×0.001 (from ×0.01), on S2's schedule | does the fine schedule's host residual reach the decision quantities? |

**Two new constructions,** both diagnostics or options that are off by default *(amended §9: three — M40 as specified in
§9-3, M41′ in place of M41 (§9-2), and M42 (§9-1))*:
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
every interaction (§3.5). *(Amended 2026-10-29, §9-1 and §9-5: the remainder also holds the network integrator, which Q
tests apart; the attribution is descriptive, not causal.)*

### 0.1 Facts from the code and the archives, read at registration (NOT predictions)

- **F1. The sub-models' cap.** W's lumped contact keeps a wet and a dry `RadialRichards` model per segment
  (`coupler.py:448–464`), advanced at `:955–981`. `RadialRichards.advance_to` caps each sub-step at
  `dt_cap = (t_target − t) * dt_max_frac`: the chunk times the coupler's `submodel_dt_frac`
  (`network/pids_network/exchange/radial.py:256–262`). W's runs set `submodel_dt_frac = 1/64` (`w4b2.v4_kw`; W4b2v_Wp.json `coupled.submodel_dt_frac`
  0.015625). The controller doubles the step after ≤ 3 Newton iterations, grows it 1.5 times after ≤ 5, halves it on a
  failure, and carries it across chunks per model (`self.dt`). So on S1 the cap is (chunk/2)/64 = chunk/128, which is R's cap
  on K_fo's chunks. *(Amended 2026-10-29, §9-5: approximately — on the six odd chunks 74–79, S1's caps differ from R's by
  ±7.8125e-9 d; and equal caps do not make the marches equal.)*
- **F2. The sub-models' steps are not archived.** *(Withdrawn 2026-10-29, §9-3: the checkpoints hold every model's n_steps,
  n_fail and carried dt; their differences give the accepted steps and failures per chunk, and W′ contains 20 retained
  replay marches.)* `RadialRichards.history` is a 400-entry buffer in memory, and `coupled.npz`
  holds no sub-model step record (W4b-2v record §15.2). Where the cap binds is unknown. The class already has two diagnostic
  hooks that do not change the march: `monitor` (M33) and `recorder` (M34).
- **F3. The host's step controls.** Each chunk is one ParFlow run with stop = dump = the chunk, MaxStep = the chunk,
  InitialStep = max(rnd(d0 · 0.8^m), BASE), growth 1.3. Here d0 is the ladder's step from min(the carried step, the chunk),
  and m is the dump retry. MinStep = InitialStep · 1e-3 (`parflow_host.py:923–942`, `:638–642`). *(Amended 2026-10-29, §9-2: MinStep = rnd(InitialStep ·
  1e-3), with the BASE floor.)* The carried step is the
  last step of the previous run (`:1012`).
- **F4. The baseline's host steps** (W4b2v_review.json `accepted_steps`; the ledger's step times):
  - W′'s 80 accepted runs took 366 steps, median 3 per run, with the median step 0.19 of the chunk;
  - 25 steps are longer than the chunk/2, 131 longer than the chunk/4, and 234 longer than the chunk/8;
  - the first step is 0.30 of the chunk at the median;
  - S1 took 665 steps, at a median 4.1e-4 d against W′'s 7.0e-4 d.

  So MaxStep = the chunk/2 alone would bind on 25 of 366 steps. That is why M41 scales InitialStep too. *(Amended 2026-10-29,
  §9-2: counting archived steps above a cap is a frozen-history diagnostic; the clock shows that scaling the carry does not
  refine uniformly.)*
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
M (each arm) → E → summary → the record. *(Amended 2026-10-29, §9-1: {R, N, Q, H2}.)*

- Each run directory is fresh, and a JSON once written is not rewritten.
- An arm that stops reads "not read" at the endpoints it did not reach, by W4b-2v's read rule.
- `pmset -g batt` is read and logged before every long launch (W′-class or longer). *(Amended 2026-10-29, §9-7: B included,
  and an ordinary "proceed" is no exception.)* Long stages run under
  `caffeinate -s -i` on AC power. A stage that must run on battery is logged as a deviation before it starts.

## 2. Constructions

### 2.1 M40 — the sub-models' step record (a diagnostic; off by default)

*(Amended 2026-10-29, §9-3: M40 is specified there — the booked march per model, the replay path, the proposal and
the other marches apart, the reconciliation with the checkpoints, and the arrays renamed `m40_*`.)*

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

*(Withdrawn 2026-10-29, §9-2: not built. M41′, an explicit host step cap with the starting step clamped to it, replaces
it.)*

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
| N | W′ | substep_record=True, host_step_frac=0.5 *(amended §9-2: host_max_step_frac=1/8)* | 180 min |
| Q *(added §9-1)* | W′ | substep_record=True, network_substeps=40 | 120 min |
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

*(Amended 2026-10-29, §9-4: U9–U16 added.)*

## 3. Gates and readings

### 3.1 B (`W4b2i_B.json`)

As §2.5.

### 3.2 W″ — the identity (`W4b2i_Wpp.json`)

W″ passes when it is bit-identical to W′ (W4b-2v's archive) on:
- every iterate record;
- every `coupled.npz` series except `substeps` and `substeps_names`, and the ledger rows except their wall_s;
- checkpoints c0001–c0081;
- every native evaluation's deck and `press.00001`.

*(Amended 2026-10-29, §9-4: exactly c0001–c0081 on both sides; coupled.npz's key set W′'s plus exactly the four `m40_*` keys;
M40 reconciled with the checkpoints.)* Its `substeps` has one entry per accepted chunk and segment, for both the wet and the dry model. On a pass, W″'s M40 record
is the baseline's sub-model step record. M38 on W″ covers chunks 0–79.

### 3.3 Each arm's acceptance (`W4b2i_E.json`, `A`)

W4b-2v's A1–A10 (its §3.3 and §8-1 (a)), on each arm's own schedule. H2 is read at an endpoint only when no accepted host run
ending at or before it used rung 2 *(amended 2026-10-29, §9-2: every arm, R, N and Q too)*: rung 2 at ×0.001 is 1e-8, the ×0.01 baseline's rung 0 (W4b-2v F5, its T condition).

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

*(Amended 2026-10-29, §9-5: descriptive, not causal; signed raw differences beside the shares, no clipping, unread items
with their causes and the coverage; ρ₃ = ρ − s_Q reported too.)*

### 3.6 The package reading

| part | reading |
|---|---|
| the identity | "passes" / "fails". On a fail, the package reads "not readable (identity)" and nothing else is read |
| the sub-models' cap (R) | R's package part (§3.4) |
| the host's step controls (N) | N's package part |
| the fine-schedule host tolerance (H2) | H2's package part |
| the network integrator (Q) *(added §9-1)* | Q's package part |

### 3.7 Predictions (registered; separate from the readings)

- **P1.** B passes on its first reading (high).
- **P2.** W″ passes §3.2, and M38 on W″ covers chunks 0–79 within 1e-12 m³ (high).
- **P3.** R and N each reach t_b, accepted, with no flag (moderate).
- **P4.** H2 reaches t_b, accepted, with no flag and no rung-2 chunk (moderate).
- **P5.** W″'s M40 record shows the cap binding on at least one sub-step in more than half of the accepted wet
  segment-chunks (low). *(Amended 2026-10-29, §9-7: denominators defined; confidence high.)*
- **P6.** R reads "within budget" (low–moderate).
- **P7.** N reads "within budget" (moderate).
- **P8.** H2 reads "within budget" (moderate).
- **P9.** N's accepted host runs take 1.3–2.0 times W′'s 366 native steps (moderate). *(Withdrawn 2026-10-29 with M41, §9-7;
  replaced for N as redefined.)*
- **P10.** On the 616 S1 exceptions, the median remainder share ρ is ≥ 0.5 (low–moderate). *(Amended 2026-10-29, §9-7:
  largely implied by P6 and P7; its scoring rule.)*
- **P11.** On every accepted arm, the dry-wall exchange Ed is exactly 0, and F_dry is nonzero on the open side of every
  closure and reopening (high).
- **P12.** On every accepted arm, the subsurface intake ((ii) + (iii) gross in) stays below 1 L at every endpoint (high).

*(Amended 2026-10-29, §9-7: P11 and P12's arm sets; P13 and P14 added for Q.)*

A miss stays a miss.

## 4. Costs, wall caps, conduct

**Predicted wall time** *(amended 2026-10-29, §9-7, for Q and N as redefined)*:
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

*(Amended 2026-10-29, §9-6: the outcomes are replaced there. "By elimination" is withdrawn.)*

**R and N both "within budget".** At K_fo's schedule, neither inner integrator moves a decision quantity when it is refined
twofold. S1's change then lies in the coupling interval, its restarts and their interactions, by elimination (ρ, §3.5).
Next: the coupling-interval package (record §15.5 step 4), run with W′'s inner settings, or a better coupling algorithm in
its own package, with the physical laws fixed. *(Withdrawn 2026-10-29, §9-6.)*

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

**8-1. B launched on battery** (logged 2026-10-29, before B). `pmset -g batt` before the launch: "Now drawing from 'Battery
Power'", 56 %, discharging. Arik's instruction: "please proceed now; I'll plug in the computer shortly". §9-7 requires AC or a
deviation logged first. This deviation covers B only. B runs under `caffeinate -i` (the `-s` assertion holds only on AC), with
`--battery-deviation 8-1`, and its JSON records the power at its start and its end. Every later launch reads the power again;
if it is still on battery, a further deviation is logged before that launch. B gates on the tests alone, so the power source
changes no reading; a run that the battery stops is recorded as stopped, not re-read.

**8-2. W″ launched on battery** (logged 2026-10-29, after B passed, before W″). `pmset -g batt`: "Battery Power", 36 %,
discharging. The instruction is 8-1's ("please proceed now; I'll plug in the computer shortly"); AC was not connected when B
ended. This deviation covers W″ only, one run of about 11 min, under `caffeinate -i` with `--battery-deviation 8-2`. W″ gates
on a bit-for-bit identity with W′, which the power source cannot change. R, N, Q and H2 (30–60 min, concurrently) are not
launched on battery under 8-1 or 8-2; they wait for AC or for Arik's word.

## 9. Amendments before the build (the Codex prereg review, 2026-10-29)

Codex reviewed this registration at `ee4c4e4` (`validation/sanity/W4b-2i_prereg_critical_review__2026-10-29.md`,
untracked). Its recommendation: "Amend first. Retain the bounded diagnostic approach, R's radial-cap comparison, and H2's
fine-schedule tolerance check. Do not build the present registration unchanged."

Every review diagnostic used below was reproduced on the code and the read-only archives before this amendment
(`validation/sanity/W4b-2i_prereg_review_integration__2026-10-29.md`). Nothing has been built or run. Where this section
and §0–§7 differ, this section governs.

### 9-1 The network integrator: arm Q, and no conclusion by elimination

- **The omission.** The schedule also sets the network's own time step. `Coupler(substeps=20)` advances the network by
  backward Euler with the step chunk/20 (`coupler.py:203`; W's water-limited evaluation at `:1092`; `solver.py:137`).
  `w4b_ladder.coupler_for` does not override it. So S1 also halves the network step, from 1.736e-4 d to 8.68e-5 d on a
  0.003472 d chunk. The three-part inventory of §0, carried over from W4b-2v record §15.2, was incomplete. That was my
  error.
- **Arm Q (added).** Its base is W′. Its one change: the network's substeps 40 (from 20). On an even chunk, Q's network step
  equals S1's. On the six odd chunks (74–79), S1's two halves differ by one host-clock unit.
- **M42 (added).** `run_coupled(network_substeps=None)` → `coupler_for(substeps=None)` → `Coupler(substeps=...)`.
  - None passes nothing, so the Coupler's default 20 stands, bit for bit.
  - Any other value must be an integer ≥ 1; otherwise a ValueError.
  - `Coupler.substeps` keeps its meaning. M40 does not use that name (§9-3).
- **Q's run:** W′'s call with substep_record=True and network_substeps=40; its wall cap is 120 min.
- **Q's reading:** as R's and N's (§3.3, §3.4), against W′, with e_Q = |Q − W′|.
- **"By elimination" is withdrawn** (§0, §5). The replacement is the review's wording: "The tested radial-cap and
  host-control perturbations are individually within the declared sensitivity budgets on K_fo's schedule. The remaining
  schedule sensitivity has not yet been isolated among network integration, coupling updates, restarts, boundary
  truncation and interactions."
  - Network integration leaves that list only if Q also reads within budget, and then only as a separate response.
  - Interactions remain unresolved. A combined inner arm and a restart-only arm are not in this package (§9-6).

### 9-2 N redefined: an explicit host step cap (M41 replaced by M41′)

**The facts** (a clock-only calculation, no solver, failure-free; `parflow_host.run_chunk` and the logs' printed steps):
- The Growth/carry/rounding/stop recurrence reproduces every accepted step table: W′ 80 of 80 runs (366 steps), S1 160 of
  160 (665), S2 320 of 320 (1,193).
- Under the registered M41 at 0.5, the same recurrence gives 446 steps (×1.219). 23 of 80 chunks take fewer steps than W′,
  and 20 of 80 have a larger maximum step. The carry is the last printed step, so a scaled carry changes the next chunk's
  remainder, and the march is not a bisection of W′'s.
- So M41 as registered was not a uniform refinement. I did not simulate the clock before I registered it. That was my error.

**M41 is withdrawn and not built. M41′:** `ParFlowHost(max_step_frac=None)`, through `run_coupled(host_max_step_frac=None)`.
When f is set (0 < f ≤ 1), on each chunk of length dt:
- h = rnd(dt · f), so h ≥ BASE;
- the starting step is clamped once, before the ladder: dt0 = min(the carried step, or dt/5 on the first chunk; dt; h);
- every rung and every dump retry starts from that dt0 as today (rung 1: rnd(dt0/4); retry m: max(rnd(d0 · 0.8^m), BASE)),
  so InitialStep ≤ h on all of them;
- MaxStep = h on every rung and every retry;
- MinStep = rnd(InitialStep · 1e-3), today's rule with its BASE floor (F3 corrected);
- the growth, the stop, the dump and the carry rule (the last printed step, then min with dt) are unchanged.

None (the default) is today's construction bit for bit: MaxStep = dt, and no clamp.

**N** uses f = 1/8 on K_fo's schedule. The cap is defined against N's own chunks, and those are K_fo's coarse intervals. A
later schedule comparison must define its cap in physical time or against common coarse intervals. That is not built here.

**The clock for f = 1/8** (failure-free, no dump retry; not a prediction of N's trajectory):
- 673 steps (×1.839);
- no chunk has a larger maximum step than W′;
- 13 of 80 chunks take fewer steps than W′ (the smallest ratio per chunk is 0.80), because the carries differ.

For comparison, f = 1/4 gives 374 steps with 13 chunks above W′'s maximum, and f = 1/16 gives 1,360 steps.

**Reported for every arm:** the accepted runs' step tables (count, median, minimum, maximum, first and last step over the
chunk), the carries, the ladder rungs, the dump retries, the native failures inside accepted runs, and the discarded
evaluations, each apart. For N, also the clock's table per chunk beside its own.

**The rung rule, for every arm.** An arm is read at an endpoint only when no accepted host run ending at or before that
endpoint used rung 2. Rung 2 relaxes the tolerance to 1e-5 × the factor, so it is not the arm's one change.
- This extends §3.3's H2 condition to R, N and Q.
- "At or before" is inclusive: a rung-2 run ending exactly at the endpoint excludes it.
- Only accepted runs count. A discarded attempt does not.
- A later return to rung 0 does not restore readability.
- Rung 1, rung 3 and the dump retries are reported per arm, labelled, gating nothing.
- W′'s and S2's accepted runs all used rung 0.

### 9-3 F2 corrected; M40 specified

**F2 is withdrawn as written.** The archives hold the sub-models' accepted-step and failure counts. `RadialRichards.state()`
keeps n_steps, n_fail and the carried dt, and every checkpoint stores each wet and dry state. The successive checkpoint
differences (reproduced):

| archive | wet accepted steps | dry accepted steps | failures, either model |
|---|---:|---:|---:|
| W′ | 97,546 | 97,546 | 0 |
| S1 | 194,806 | 194,807 | 0 |
| S2 | 389,345 | 389,343 | 0 |

- On W′, each model takes exactly 64 steps in 1,482 of 1,520 segment-chunks. The exceptions are chunk 0 (76 per segment)
  and chunk 74 (66 per segment). The wet and dry counts are equal on all 1,520.
- On W′, the wet carry at a chunk start exceeds that chunk's nominal cap (dt/64) in 1,444 of 1,520 segment-chunks.
- The retained wet monitors' counts (`wl.pressure.n_steps`) equal the checkpoint differences on W′, S1 and S2.
- Retained wet marches on M34's replay path: W′ 20 (chunks 30, 32 and 79), S1 21, S2 19. `RadialRichards.replay()` calls
  `step()` directly and can subdivide a failed prescribed step. It does not pass through `advance_to()`.

These counts are M40's baseline and its independent check. They are not presented later as M40's findings.

**M40 as amended.** `Coupler(substep_record=False)`, through `run_coupled(substep_record=False)`. Off, nothing is recorded or
written, bit for bit. On:
- **The hook.** `RadialRichards` gains a `steplog` attribute (None by default, as `monitor` and `recorder` are).
  `advance_to` and `replay` append one entry per attempted step: (h, ok, Newton iterations, truncated, cap bound).
  - "Cap bound" means that the controller's carried step exceeded dt_cap and was cut to it (`advance_to`).
  - In `replay` it is NaN, because the steps are prescribed.
- **The marches.** The coupler opens one log per march and labels it by its role:
  - "contact": the march under the contact's wall;
  - "flux": the correction's re-advance under the accepted flux;
  - "replay": M34's capped-wall replay;
  - "prepass": WL's empty-branch prepass;
  - "diagnostic": M35's counterfactual copies, and any other march whose end state is not booked.
- **The booked march** of a model in an accepted chunk: the marches since that model's last restore to the chunk-start
  state, in the retained evaluation. Their end state is the booked state.
  - Its record is `m40_booked[k, j, m, :]` (k the accepted chunk, j the segment, m ∈ {wet, dry}), with the field names in
    `m40_names`.
  - The fields: the role code; n_acc; n_fail; n_trunc (accepted steps cut to land on the target); n_cap (accepted,
    untruncated steps that the cap bound); n_cap_att (attempted steps that the cap bound, failures included); h_min, h_max
    and h_sum over the accepted steps; dt_in and dt_out (the carried step before and after); cap (dt_cap; for a replay, its
    source march's cap); n_sub (the replay's subdivisions).
  - Missing values are NaN: a segment without that model, and n_cap and n_cap_att on a replay.
- **The proposal.** For a corrected or replayed model, its contact march in the retained evaluation:
  `m40_proposal[k, j, m, :]`, with the same fields. It is NaN where the booked march is the contact march. *(Corrected
  2026-10-30 on Codex's landed review: NaN where no correction restored the model. A restored dry model's booked march is a
  second contact march, and its proposal is the earlier one; record §9.2.)*
- **Everything else** (discarded interface evaluations, rejected chunks, prepasses, diagnostic copies): totals per accepted
  chunk, `m40_other[k, :]`, the accepted steps and the failures by role. Work before a rejection belongs to the chunk
  accepted next.
- **Types.** float64 arrays, the counts stored as whole numbers; `m40_names` a list of strings.
- **The reconciliation** (W″'s gate, and every arm's A record). For every accepted chunk k, segment j and model m, the
  terminal chunk included (M39's c0081):
  - booked n_acc = n_steps(c_{k+1}) − n_steps(c_k);
  - booked n_fail = n_fail(c_{k+1}) − n_fail(c_k);
  - booked dt_out = c_{k+1}'s carried dt;
  - |h_sum − the chunk| ≤ 1e-9 d.
- The hook reads beside the controller. It changes no march, no state and no control decision. M40's arrays are kept out
  of `state()`, the checkpoints and every control decision.
- **Scope.** RadialRichards channel models only. Drywells (PlanarStack) are not recorded; the FO window has none.
- **Renamed arrays.** §2.1's `substeps` and `substeps_names` become `m40_booked`, `m40_proposal`, `m40_other` and
  `m40_names`, so the archive does not reuse `Coupler.substeps`' name. §3.2's exemption is exactly these four keys.

### 9-4 The identity and the readers' tests

**W″'s identity** (§3.2 as amended):
- **Checkpoints:** exactly c0001–c0081 on both sides (W′ has M39's c0081 too), each equal in content. W4b-2v's
  `_id_checkpoints` expects one more checkpoint in the new archive (`w4b2v.py:195`), so it is not reused. W4b-2i's comparator
  requires equal name sets.
- **coupled.npz:** W″'s key set is W′'s plus exactly the four `m40_*` keys. Every other key is bit-equal (the ledger's
  wall_s exempt, as before). A missing, extra or altered non-exempt key fails.
- **iterates.json:** its header and every record equal. iterates.jsonl is not compared, because its header carries the
  caller's log header, which differs by design. Its records are the records of iterates.json.
- **Natives:** the same deck set, and each deck and press.00001 byte-equal.
- **M40:** W″'s record reconciles with W″'s checkpoints on every (k, j, m) (§9-3), and its booked counts equal W′'s
  checkpoint differences.

**Added tests** (written before the code, each failing before it; U1–U8 stand):
- **U9, M41′:** None leaves every deck key of every rung and dump retry as today's (a stub host run). f = 1/8 gives
  MaxStep = h and InitialStep ≤ h on rungs 0–3 and retries 0–3. MinStep = rnd(InitialStep · 1e-3), with the BASE floor. h
  rounds to ≥ BASE. f outside (0, 1] is refused.
- **U10, the clock:** the pure failure-free clock reproduces synthetic step tables (truncation, growth, MinStep, the printed
  carry) and the cap's effect on a synthetic schedule.
- **U11, M42:** None gives the solver chunk/20 (the Coupler's default), and 40 gives chunk/40. 0, a negative value and a
  non-integer are refused.
- **U12, M40's paths:** on a mock with real RadialRichards models: the contact march; a flux correction; a replay with a
  failed prescribed step (a subdivision); a rejected interface evaluation and a restore; the WL prepass; wet and dry. The
  booked counts reconcile with the `state()` differences, and off/on is bit-identical.
- **U13, the identity comparator:** exact checkpoint name sets (an extra c0082 fails, and so does a missing one), and the
  `m40_*` exemption exactly (an extra other key fails, and an altered non-exempt key fails).
- **U14, the rung rule:** on synthetic arm records, for H2 and for the other arms. A rung-2 accepted run ending exactly at an
  endpoint makes that endpoint unread; a rung-2 discarded attempt does not; a later rung-0 run does not restore it.
- **U15, the attribution with missing inputs:** an item with an unread arm carries its cause; the coverage is reported; the
  median is taken over complete items only and marked partial; the shares are not clipped; the signed raw differences are
  kept.
- **U16, the M40 reader** (U8 as amended): the summaries by role on W″-shaped records, and a reconciliation failure on a
  perturbed count.

### 9-5 R, H2, the attribution and the events, narrowed

- **R** is "halving the radial cap at fixed coupling boundaries, approximately matching S1's nominal cap".
  - On the 74 even chunks, R's cap equals S1's nominal cap. On the six odd chunks (74–79), S1's halves give caps that differ
    from R's by ±7.8125e-9 d (at most 6.0e-5 relative).
  - Equal caps do not make the marches equal. S1 adds a landing boundary, updates the contact and the far conditions in
    mid-chunk, and changes the controller's history.
  - A small R response does not show that every radial effect of the schedule is negligible.
  - R's wet and dry histories are reported apart, the corrections and the replays included (M40).
- **H2.** S2's and H2's local closure and domain residuals are reported side by side at every endpoint.
  - H2 passing: low sensitivity to this tightening, on this schedule and this window.
  - H2 failing: a sensitivity that needs further numerical control.
  - Neither establishes that ×0.001 has converged, or a tolerance requirement for finer schedules.
  - A residual reduction is reported. It is not a success condition.
- **The attribution (§3.5) is descriptive, not causal.**
  - The signed raw differences d_R, d_N and d_Q are reported beside the shares. The shares are not clipped to [0, 1].
  - ρ = 1 − s_R − s_N stays as registered. ρ₃ = ρ − s_Q is reported too.
  - An item with an unread arm carries its cause and leaves the median's set; the coverage is stated.
  - Rows and totals are reported apart.
  - The 616-item selection limits every statement to that subset.
- **The events.** The point-time categories and the paired brackets stay as registered.
  - Fact: W′ against itself gives 57 both-observed timing items, and 15 of them are "unresolved" under the paired brackets
    at the event budget. S2 against itself gives 60 of 60 within the bracket-based budget.
  - So a fixed schedule does not remove the event-resolution limit for R, N and Q.
  - Unresolved timing is labelled in every arm's part and in the decisions.
  - No τ is enlarged, and a zero detection-time difference is not read as identical crossings.

### 9-6 §5 replaced: the outcomes and the decisions (each Arik's call)

- **R, N and Q each "within budget".** The tested perturbations are individually within the declared budgets on K_fo's
  schedule. The remaining schedule sensitivity is not isolated among coupling updates, restarts, boundary truncation and
  interactions. The options, each its own registration:
  - a combined inner arm (R, N and Q at once), before W′'s inner settings are treated as adequate for a coupling-only
    comparison;
  - a restart-only arm (coarse coupling updates kept, the host's restart boundaries changed), if a coupling-specific claim
    is needed. S1 does not isolate restarts;
  - then the coupling-interval package (record §15.5 step 4).
- **An arm "within budget except ⟨n⟩".** The follow-up depends on the exceptions' type (an OBS item, an event or a
  closure), their sign and size, and the control's realized effect (M40, the step tables). A tighter setting for step 4
  follows only from exceptions that the arm's change produced. An event-only or closure-only exception does not prescribe
  a tighter integrator.
- **H2:** as §9-5.
- **"incomplete"** and **"not readable (identity)":** unchanged.
- The package selects the next diagnostic. It does not certify W′'s inner settings.
- Unchanged: no physical construction change, no claim of better physics, no adoption; not the ladder, W5, a placement
  change or a joint tuning.

### 9-7 Predictions, costs and conduct

**Predictions** (the originals kept with markers):
- **P1–P2:** unchanged; P2's §3.2 is §3.2 as amended (§9-4). P1 scores the final B gate, apart from the intended failures
  before the code.
- **P3:** unchanged (R and N). **P13 (added):** Q reaches t_b, accepted, with no flag and no rung-2 run (moderate).
- **P4:** unchanged.
- **P5 (amended):** its denominator is W″'s 1,520 wet segment-chunks. For each, the contact march is read: the booked march
  when its role is "contact", otherwise the proposal. "The cap binding" means n_cap ≥ 1. The archive already shows the carry
  above the next cap at 1,444 of 1,520 chunk starts, so P5 is an instrumentation check. Its confidence is amended from low
  to high.
- **P6–P8:** each arm's complete package part, events and incompleteness included. They predict sensitivity-screen
  readings, not accuracy. P7 applies to N as redefined (§9-2). **P14 (added):** Q reads "within budget" (moderate).
- **P9 (amended, for N as redefined):** N's accepted host step tables equal the failure-free clock's on every chunk (673
  steps). That is, no native failure inside an accepted run and no accepted dump retry (moderate). The original P9 (1.3–2.0
  × 366 under M41 at 0.5) is withdrawn with M41 and is not scored.
- **P10:** unchanged, on ρ. Disclosed: if R and N both pass their OBS budgets, ρ ≥ 1 − 2b/|d_S| on every item, and the
  median of that bound over the 616 is 0.5573. So a P10 hit beside P6 and P7 hits is not independent evidence. P10 is
  scored only when all 616 items are complete for R and N; otherwise it is "not scoreable". ρ₃ gates nothing (with Q also
  within budget, its bound's median is 0.336).
- **P11:** on every accepted arm of R, N, Q and H2, each with at least one closure and one reopening; otherwise unchanged.
- **P12:** on every accepted arm of R, N, Q and H2 with a nonempty set of metered endpoints; the set of accepted arms is
  nonempty.

**Costs.**
- Q: about W′'s 11 min, plus the doubled network solve.
- N: the clock gives ×1.84 host steps, about 20 min alone.
- R, N, Q and H2 concurrently on the Mac's 10 cores: about 30–60 min.
- The caps (soft, checked at chunk ends) do not bound one stalled chunk.

**Conduct.**
- `pmset -g batt` is read and logged before B and before each native launch.
- A launch on battery needs a deviation logged in §8 first. An ordinary "proceed" is not an exception to this rule.
- A power change observed during a run is recorded.
- Wall time, accepted native work, discarded evaluations and replay cost are reported apart.
