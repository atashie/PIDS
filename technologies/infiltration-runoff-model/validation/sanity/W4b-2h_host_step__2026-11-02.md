# W4b-2h — the host step at the joint arm's other settings (2026-11-02)

**Prereg:** `docs/plans/2026-10-30-W4b-2h-host-step-prereg.md` (`df6307c`), amended before the build on Codex's prereg review
(`0c57487`, §9; the review `validation/sanity/W4b-2h_prereg_critical_review__2026-10-30.md`, untracked). §9-8's P3 rule was
added at the build, before any run (`063e955`). §8 deviation 8-1 (`a6bbf37`: the launches on battery, logged before B).

**Build:** tests `063e955` (U1–U8, all failing before the code), driver `25725ef` (`parflow/cases/w4b2h.py`). The landing
diagnosis: tests `961e558` (U9) and `e49135d` (U10), each failing before its code (`ba61b81`, `a4ced89`).

**Archive:** `~/parflow-runs/w4b2h/`: `W4b2h_B.json`, `W4b2h_H16.json`, `W4b2h_H32.json`, `W4b2h_M_{H16,H32}.json`
(+ `M_<run>_meter.npz`), `W4b2h_E1.json`, `W4b2h_E.json`, `W4b2h_gates.json`, the run directories, and the post-hoc
`W4b2h_diag.json` and `W4b2h_diag_kinsol.json`. Read only: `~/parflow-runs/w4b2j/` (W‴, J, J2 and their JSONs), and through
W4b-2j's readers `~/parflow-runs/w4b2i/`, `w4b2v/`, `w4b2q/`, `w4b2s/`. Every number below is read from these files.

Units: τ is W4b-2q's comparison tolerance; b = τ/9 per OBS item, τ/3 per event; times in d; volumes in L.

**Review.** Codex's review (2026-11-02, `W4b-2h_critical_review__2026-11-02.md`, at `f9a8828`, untracked) is integrated in
§9, with an archive-only supplement (`W4b2h_review.json`, `--stage review`) and reader fixes, tests U11–U16 first.
Corrections are marked in place ("Review 2026-11-02"), and the original wording is kept. No reading, category or prediction
changed.

## 0. The reading

| part | reading |
|---|---|
| H16 (1/128, rnd(ΔK/16), 40) against W‴ | **within budget except 22 items**; every event record within |
| H32 (1/128, rnd(ΔK/32), 40) | **not accepted (A6)**: the host domain residual exceeds 0.667 L at every endpoint |
| "host settled at /16" (H32 − H16, §9-1) | **incomplete** |
| "radial and network small at /16" (J2 − H16, §9-1) | **pass** (at most 0.240 b) |
| the candidate (§3.4, §9-2) | **incomplete (screen)**: no candidate |
| K | **not run** (the stopping rule) |

Predictions: P1, P4, P5 hit; P2, P3 miss; P6–P9 not scoreable (§6).

**What this establishes.**
- **At host /16, refining the radial and network steps once more is small.** J2 − H16 is at most 0.240 b on all 1,640
  items, complete on both sides. No item exceeds b/3, and 28 exceed b/6.
  - *Review 2026-11-02:* this is the **combined** perturbation (radial 1/128 → 1/256 and 40 → 80 network substeps together), at host
    tolerance ×0.01, on this schedule and this OBS vector. It does not show that either refinement is small alone: their
    effects could cancel.
- **On the 8 depth rows that failed W4b-2j's settlement, the host cap carries J → J2.** On the path host first:
  H16 − J is −0.339 to −0.361 b, J2 − H16 is +0.005 to +0.011 b, and J2 − J is −0.334 to −0.349 b (§3). Over all items,
  H16 − J reaches 0.361 b and exceeds b/3 on those 8 rows only.
  - *Review 2026-11-02:* this is the signed split along one path, host first. It is not a fraction of error, and not a decomposition
    against a limiting solution.
- **H16 reads the same as J2 against W‴.** Its 22 exceptions are exactly J2's 22 (1.052–1.240 b, against J2's
  1.086–1.228 b). Every event record is read, every both-observed pair is within its bracket-based budget, and the 15 named
  depletions are among them.
  - *Review 2026-11-02:* the same category, the same exception set and the same event qualification. It is not numerical identity:
    J2 − H16 reaches 0.240 b.
- **At the held host tolerance (×0.01, `fnormtol` 1e-8), H32 is not accepted.** Its host domain residual is −0.75 L at
  0.083 d and grows to −2.74 L at t_b, against A6's 0.667 L. Every other acceptance test passes. H16's residual is at most
  0.072 L in magnitude.
  - *Review 2026-11-02:* this is a numerical conservation failure of the archived coupled solution. The full host residual (with
    specific storage) equals A6's domain residual within 6.5e-14 m³ at every endpoint, and no accounting or reader defect
    explains it away (§9.1). There is no basis for waiving A6.

**What it does not establish.**
- Whether the host step is settled at /16. The registered test (H32 − H16) is incomplete, so this package gives no
  numerical answer (§9-9: "no numerical conclusion").
- A candidate, or a confirmation. K was not run.
- The cause of H32's host residual. The post-hoc diagnosis (§4) localises it to host steps that stopped after one nonlinear
  iteration. That is a correlation in the archive; no run has tested it.
  - *Review 2026-11-02:* the localisation is stronger than this: matched step by step, H32's one-iteration steps carry −2.729 L of its
    −2.737 L (99.7 %; §9.2). It is still a localisation, not a causal test. Whether a tighter tolerance removes the
    imbalance, and how much that moves the OBS response, is untested.
- Anything about the 156 items where H32's unaccepted values differ from H16's by more than b/3 (§4.3). They include H32's
  host residual, so they are not a host-step effect.
  - *Review 2026-11-02:* "not a host-step effect" is imprecise. These are unqualified responses to the host-control change; the archive
    cannot separate integration sensitivity from the changed nonlinear balance error.
- No physical construction, physics claim or adoption follows.

## 1. Conduct

- **The power.** Every launch was on battery under §8-1, on Arik's "start on battery now", logged and committed before B
  (`a6bbf37`). The first launcher waited for AC; it was stopped before it launched anything. `pmset` at each launch and end,
  from the stage JSONs:

  | stage | start | end |
  |---|---|---|
  | B | 99 % (2026-10-30 16:11) | 99 % (16:13) |
  | H16 | 99 % (16:13) | 90 % (2026-10-31 14:11) |
  | H32 | 99 % (16:13) | 90 % (2026-10-31 15:12) |
  | the meters | 90 % | 89 % |

  These are snapshots. The Mac slept for most of the time between launch and end: the runs' process walls are 1,108 s and
  1,150 s. A sleep pauses the processes and changes no value. No reading depends on the power source.
  - *Review 2026-11-02:* 1,108 s and 1,150 s are `perf_counter` process durations: not CPU time, and not the ≈ 22 h calendar spans.
    Suspension explains the gap, but the power snapshots do not record the full sleep and wake history. The same holds for
    H32's meter (64.8 s over a longer calendar interval). Nothing in the results points to sleep or battery power as the
    source of the A6 failure. But "changes no value" claims more than the archive shows: a suspension can affect completion
    and how a wall limit is read.
- **The provenance (§9-6).** Every launch recorded git HEAD `a6bbf37` with a clean run path, and the same ParFlow executable
  (sha256 `546cca54e452…`).
- **B** ran `test_w4b2h.py` and `test_w4b2j.py`: 26 passed, 137 s. No shared code had changed (`shared_changes` empty), so
  the network and cases suites were not required. After B, only the post-hoc diagnosis was added (U9, U10; 10 passed), with
  no change to the run path.
- **The order.** H16 and H32 ran concurrently as two processes, then the meters, then E1. E1 read the host screen as
  incomplete. It named no candidate, so K was not launched (§3.4's stopping rule, §9-2). E and the summary followed.
- **Run directories:** fresh. No JSON was rewritten. Nothing was pushed.
  - *Review 2026-11-02:* this rests on `moved_aside: null`, the directory inventory, the single stage records, and the driver's refusal
    to overwrite a stage JSON. It is consistent with immutability; it is not a forensic proof that no file was rewritten.

## 2. The runs

| | H16 | H32 |
|---|---|---|
| reached t_b | yes | yes |
| acceptance | accepted | **not accepted (A6)** |
| A1, A2, A4, A5, A7, A8, A9 | pass | pass |
| A6 | pass | **fails: the host domain** (every endpoint; no closure term over τ/3) |
| flags, rung-2 chunks | none | none |
| M40 reconciliation | 3,040 / 3,040 | 3,040 / 3,040 |
| strict M43 | 80 / 80 chunks | 80 / 80 chunks |
| accepted host steps | 1,360 (the clock: 1,360) | 2,723 (the clock: 2,737) |
| step tables equal to the clock | 80 / 80 | 76 / 80 |
| accepted dump retries | 0 | 1 (chunk 76, `c0076r3a0d1`) |
| host domain residual, 0.083 → 0.375 d | −0.014 → −0.072 L | **−0.747 → −2.737 L** |
| meter (M-I1, M-I2) | pass, pass (43 s) | pass, pass (65 s) |
| native work (all evaluations) | 271 evaluations, 4,619 steps, 9,722 iterations | 271, 9,361, 12,400 |

- H32's four unequal step tables are chunks 76–79: the dump retry at chunk 76, then its carry. They account for the 14
  steps below the clock (0, −17, +2, +1).
- Because A6 fails, W4b-2v's read rule reads H32 as "not accepted" at every endpoint. Under §9-1 its OBS items and its
  events are unread.

## 3. The comparisons (E1)

### 3.1 The registered screens (§9-1)

| screen | state | coverage | largest \|d\|/b | above b/3 | above b/6 |
|---|---|---|---|---|---|
| H32 − H16 ("host settled at /16") | **incomplete** | H32 not accepted (A6); all 8 endpoints unread | — | — | — |
| J2 − H16 ("radial and network small at /16") | **pass** | 1,640 / 1,640 | 0.240 (depth row 0, 0.292 d) | 0 | 28 |

The candidate rule reads "incomplete (screen)". An incomplete screen selects no candidate and is no numerical result
(§9-1, §9-2).

### 3.2 The signed comparisons (§3.3, §9-4; reported, gating nothing)

- **H16 − J** (the host cap /8 → /16 at J's other settings): 1,640 / 1,640; at most 0.361 b (depth row 18, 0.167 d); 8 items
  above b/3, exactly the 8 settlement rows; 42 above b/6.
- **The split** J2 − J = (H16 − J) + (J2 − H16) on all 1,640 items: the residual is 0.0 in floating point on every item.
  The two parts have opposite signs on 990 items. No item has |J2 − J| ≤ b/3 while a part exceeds b/3 (masked: 0).
- **The 8 settlement rows** (`depth_mm`, rows 11–18, 0.166656 d), in b:

  | row | H16 − J | J2 − H16 | J2 − J |
  |---|---|---|---|
  | 11 | −0.339 | +0.005 | −0.334 |
  | 12 | −0.344 | +0.007 | −0.337 |
  | 13 | −0.349 | +0.008 | −0.341 |
  | 14 | −0.353 | +0.009 | −0.343 |
  | 15 | −0.356 | +0.010 | −0.346 |
  | 16 | −0.358 | +0.011 | −0.348 |
  | 17 | −0.360 | +0.011 | −0.349 |
  | 18 | −0.361 | +0.011 | −0.349 |

  This is a split along one path, host first. It is not a decomposition, gives no reverse-path split, and is not an error
  against a limit.
- **The carried sets** (§9-6), read by exact key: J2's 22 exceptions are H16's 22 exceptions against W′. The 15 named
  depletions are within their bracket-based budgets for H16; H32's are unread.

### 3.3 The events

- **H16 against W‴** (ordinary budget, b/4 rule): 80 records, all read; 57 both-observed pairs, all within; 23 not both
  observed, with no changed censoring; the 15 named within.
- **H32 against W‴:** strict M43 passes on both members, but H32 is not accepted, so its 80 records are unread.
- **The b/3 comparisons** (descriptive, resolution check on): J2–H16 gives 42 within, 15 "unresolved (localization)" and 23
  not both observed, with the largest width 0.288 of b/3. These are W4b-2j's J2–J counts. H32–H16 is unread.

## 4. Why H32 is not accepted (post hoc, archive only, gating nothing)

`W4b2h_diag.json` (`--stage diag`) and `W4b2h_diag_kinsol.json` (`--stage kinsol`). None of this enters a reading.

### 4.1 Where the host residual builds up

The host's own ledger per booked chunk (coupled.npz `rows`: inflow − ΔS − Δpond − outflow, `parflow_host.ledger_row`):

| run | accepted host steps | iterations per step | chunks with one iteration on every step | residual over the run | on those chunks | chunks above 10 mL |
|---|---|---|---|---|---|---|
| J (/8) | 673 | 2.492 | 0 | +0.139 L | — | 1 |
| J2 (/16) | 1,360 | 2.104 | 0 | +0.106 L | — | 3 |
| H16 (/16) | 1,360 | 2.101 | 0 | +0.106 L | — | 3 |
| H32 (/32) | 2,723 | 1.320 | 47 | **−2.559 L** | **−2.054 L** | 60 |

*Review 2026-11-02:* "residual over the run" is `resid`, which leaves out specific storage. A6's domain budget includes it. The full
residual is `resid_ss` = resid − ΔS_ss:

| run | `resid` | specific-storage change | `resid_ss` (the full residual) |
|---|---|---|---|
| J | +0.139 L | +0.179 L | −0.040 L |
| J2 | +0.106 L | +0.179 L | −0.072 L |
| H16 | +0.106 L | +0.179 L | −0.072 L |
| H32 | −2.559 L | +0.179 L | **−2.737 L** |

So the positive J, J2 and H16 values are not their full residuals; all four are negative. The one-iteration chunk count
(47) is unchanged under the exact rule (§9.5).

- H32's residual is negative: its storage change and outflow exceed its inflow. It builds from about chunk 10 (−0.67 L by
  0.083 d, −1.93 L by 0.167 d, −2.58 L by 0.250 d) and is flat after that.
- The ledger residual tracks A6's domain residual: −2.56 L against −2.74 L at t_b.
  - *Review 2026-11-02:* not "tracks": the difference is specific storage. The cumulative `resid_ss` equals A6's domain residual within
    6.5e-14 m³ at every endpoint (§9.1).
- H16 and J2 agree closely on the host (1,360 steps each; 2,858 and 2,862 iterations; +0.106 L each), although their radial
  and network settings differ.

### 4.2 The nonlinear solve per host step (ParFlow's KINSOL logs)

All four runs use `fnormtol` 1e-8 (the host tolerance ×0.01).

| run | steps | steps that stopped after one iteration | median final fnorm | sum of final fnorm | median initial fnorm |
|---|---|---|---|---|---|
| J | 673 | 4 | 1.42e-9 | 3.62e-6 | 9.96e-5 |
| J2 | 1,360 | 113 | 2.02e-10 | 5.56e-6 | 4.98e-5 |
| H16 | 1,360 | 111 | 2.02e-10 | 5.58e-6 | 4.98e-5 |
| H32 | 2,723 | **2,006** | **5.65e-8** | **1.46e-4** | 2.47e-5 |

*Review 2026-11-02:* the printed `fnorm` is the L2 norm of ParFlow's residual. KINSOL stops on the scaled **maximum** norm, max |F| ≤
`fnormtol`, and ParFlow sets the scaling vector to ones. So a median final L2 norm of 5.65e-8 against 1e-8 is no
stopping failure. The supplement rebuilt both norms from the meter's cell closure on every booked step of all four runs.
The L2 norm reproduces the printed final `fnorm` within 2.5e-10 (relative). The maximum norm is at most `fnormtol` on
every step: at most 0.9993 of it in H32, and 0.991–0.994 of it in J, J2 and H16 (§9.2).

- In H32, 74 % of the steps stopped after one Newton iteration. Their median final fnorm is 6.9e-8. H32's steps with two or
  more iterations end at a median of 3.3e-11.
- Per chunk, from the `per_chunk` arrays: the 53 H32 chunks where at least 90 % of the steps took one iteration carry
  −2.30 L. The 22 chunks below 50 % carry −0.02 L. The Spearman correlation between the one-iteration share and the chunk
  residual is −0.63.
  - *Review 2026-11-02:* these use `resid`. On the full residual they are −2.388 L and −0.610. The ranks are descriptive: the chunks
    share forcing phases, states and step histories, so no statistical test is read. Step by step, the one-iteration
    steps carry −2.729 L of H32's full residual and the other steps −0.009 L (H16: −0.057 L and −0.016 L; §9.2).
- **A hypothesis, not tested:** at `fnormtol` 1e-8, a step capped at rnd(ΔK/32) often starts close enough to its solution
  that one Newton iteration meets KINSOL's stopping test. That step keeps a larger remainder than a step that takes a second
  iteration, and over about 2,000 such steps the remainders add up to the host residual. No run here changes the tolerance
  or the iteration count, so this mechanism is unconfirmed.
  - *Review 2026-11-02:* restated in §9.2. The stopping test is per cell and absolute (max |F| ≤ 1e-8 m³, 0.01 mL per cell), so the
    same-signed sum over 11,520 cells can be far larger than the tolerance. Shorter steps let more solves stop after one
    iteration just under the tolerance. Shortening the step also changes the effective tolerance per unit time. These are
    related explanations that this archive does not separate. A controlled tolerance intervention would test them.

### 4.3 H32's unaccepted values (descriptive only)

Read as if accepted (an override of the registered rule, for description only): H32 − H16 reaches 1.44 b (depth row 18,
0.167 d), and 156 items exceed b/3. These are depth 60, V_F 39, i_net 26, P 20, (iv) out and net 10, and X_c 1, mostly at
0.167 d and at 0.292–0.333 d. Against W′, only 2 of H32's items exceed b, against H16's 22. These values carry H32's host
residual, so they measure no host-step effect. Nothing is read from them.

*Review 2026-11-02:* replace "they measure no host-step effect" with: these are unqualified responses to the host-control change; the
archive cannot separate integration sensitivity from the changed nonlinear balance error. "They carry H32's host
residual" does not make −2.737 L a known additive correction to each observable; how it propagates into the depth,
exchange and flow items is not identified. The two exceptions against W′ do not make H32 better or closer to a limit.

## 5. What it feeds (each Arik's call; prereg §9-9)

*Review 2026-11-02:* replaced by §9.7.

The registered outcome is "a screen incomplete". It supports this: resolve the acceptance problem; no numerical
conclusion. Three things now stand:
- At host /16, the radial and network refinement is small (J2 − H16 passes).
- At J's other settings, the host cap /8 → /16 moves the 8 depth rows by 0.34–0.36 b.
- At the held tolerance, the next host level (/32) is not accepted: its host balance fails A6.

The last point bears on the coupling package too. A shorter coupling interval also shortens the host steps, and the same
acceptance failure could recur at ×0.01. The requirement "one host tolerance across the compared arms, with its sensitivity
checked on the intended fine configuration" (§9-9) therefore has to be met before any arm finer than /16 is compared.

*Review 2026-11-02:* "a shorter coupling interval also shortens the host steps" needs a limit. With the physical inner caps tied to common
coarse intervals, a shorter coupling interval need not shorten every native step in proportion. It changes the starts, the
truncations and the restart history. The acceptance risk stays, and the intended fine schedule has to be checked directly.

The options:
1. **Codex review of this landed package** (the working agreement: a review between packages). Recommended first.
2. **A bounded package on the host tolerance at the fine host cap:** for example, H16 and H32 both at a tighter host
   tolerance (×0.001, which W4b-2i's H2 ran on S2's schedule), with the screen H32′ − H16′ and H16′ − H16 as the
   tolerance's effect at /16. This tests §4.2's hypothesis and could complete the host screen. It needs its own
   registration, with A6 and the iteration counts as gates.
   - *Review 2026-11-02:* the iteration counts are diagnostics, not gates (§9.7). A one-iteration solve can satisfy the equation.
3. **The coupling package with H16 as an explicitly unqualified working setting.** The radial and network steps are small at
   /16, but host settlement is untested. Its fine-schedule inner check would decide, and it would have to fix a host
   tolerance under which its finest arm passes A6.

My recommendation is 1, then 2. Option 3 could hit the same acceptance failure on its fine schedule.

## 6. The predictions (`W4b2h_gates.json`; prereg §3.6 as amended §9-8)

| | claim | result |
|---|---|---|
| P1 | B passes on its first reading | hit |
| P2 | H16 and H32 reach t_b, accepted, no flag, no rung-2 run, M40 and strict M43 pass | **miss** (H32 not accepted, A6; H16 passes every part) |
| P3 | the accepted host steps equal the clock: 1,360 and 2,737 | **miss** (H16 1,360; H32 2,723: one dump retry and its carry) |
| P4 | on the 8 settlement rows \|J2 − H16\| ≤ b/6 | hit (at most 0.011 b) |
| P5 | "radial and network small at /16" | hit (pass, 0.240 b) |
| P6 | "host settled at /16" | not scoreable (incomplete) |
| P7 | C = H16, and K confirms it | not scoreable (incomplete screen) |
| P8 | H32 has at least one OBS item beyond b against W′ | not scoreable (H32 incomplete) |
| P9 | every event record of H16 and H32 read, within, no censoring change | not scoreable (H32's events unread; H16's all within) |

- P2's reasoning assumed that a finer host cap changes only cost. It also changed the nonlinear solve (§4.2).
- P3 is mostly an instrumentation check. H16 hits it exactly; H32's dump retry is the one native event that the
  failure-free clock does not model.
- P4 and P5 are the informative hits. P4 is the path contribution on the 8 rows, not a fraction of error.

## 7. Errors of mine in this package

- **In the registration,** all found by Codex's prereg review and amended before the build (§9):
  - F4's range (0.341 had no source; it is 0.334);
  - P6's arithmetic (0.12–0.15 b, not 0.12–0.17 b);
  - a rerun fallback ("bit-equal on every file") that no rerun can meet;
  - W4b-2j's `settled` reused as a gate, although it passes on a subset of the items and on NaN.
- **In the amendment:** P3's scoring of a run that does not reach t_b was left out. It was added at the build, before any
  run (`063e955`).
- **Two test errors,** corrected in the code commit `25725ef` and disclosed there. U4's fixture contradicted its own
  assertion. U7 replaced `stage_run` before its own later check called it.
- **In the session, not in a file:** I first described H32's residual as water "lost". By the ledger's sign it is the
  reverse: the storage change and outflow exceed the inflow (§4.1).
- **A design gap:** the registration held the host tolerance fixed without asking whether a finer host cap could fail
  acceptance at it. The §9-1 rule made that failure read as "incomplete" rather than as a numerical result, as intended.

## 8. Sources

- Stage JSONs and logs: `~/parflow-runs/w4b2h/` (`stage_<x>.log`, `stage_<x>.out`). Launchers: the session's scratchpad
  (`run_w4b2h.sh`, stopped before it launched anything; `run_w4b2h_battery.sh`).
- The readers: `parflow/cases/w4b2h.py`:
  - the three states and the candidate: `run_complete`, `compare`, `candidate`, `k_settings`;
  - the signed comparisons: `path_split`, `rectangle`, `carried`;
  - the events: `m43_dir`, `events_between`, `event_status`, `events_desc`;
  - the predictions: `run_facts`, `score_predictions`;
  - the diagnosis: `host_balance`, `signed`, `kinsol_steps`, `kinsol_summary`, `stage_diag`, `stage_kinsol`;
  - the review supplement: `kinsol_tols`, `step_localise`, `reconcile`, `spearman`, `chunk_groups`, `norm_check`, `stage_review`.

  W4b-2j's, W4b-2i's and W4b-2v's readers and W4b-2j's run construction are used by import, unchanged.

## 9. Codex review integration (2026-11-02)

**The review** (`W4b-2h_critical_review__2026-11-02.md`, at `f9a8828`, untracked) recommends **accept with corrections**.
It reproduced the registered outcome:
- H16 accepted; H32 failing A6 at every endpoint;
- H32 − H16 incomplete, J2 − H16 pass, the package "incomplete (screen)", no candidate, and K correctly not run;
- every stage JSON, the screens, the split, the carried sets, the events and all nine prediction scores.

No run needs repeating. I reproduced each archive figure that this section cites, and I reject no finding.

**What this integration adds:**
- tests U11–U15 (`870bc6b`) and U16 (`974bf4c`) first, then the code (`05dd04e`);
- `w4b2h.py --stage review` → `~/parflow-runs/w4b2h/W4b2h_review.json` (30 s). It is archive only, post hoc, and gates
  nothing. It launches no ParFlow run, so the power gate does not apply; the Mac was on battery (100 %);
- `test_w4b2h.py` 16 passed and `test_w4b2j.py` 18 passed. No shared code changed, so the suites were not rerun.

No reading, category or prediction changed. The landed JSONs are unchanged.

| review § | finding | reproduced | disposition |
|---|---|---|---|
| §1 | the acceptance decision and its consequences are correct | yes | kept |
| §2 | A6's failure is genuine; §4 left out specific storage | yes (exact; §9.1) | the full residual shown in place |
| §3 | printed `fnorm` is the L2 norm, the stop is the maximum norm; the step-level localisation; the mechanism untested | yes (every step, four runs; §9.2) | narrowed in place; the rebuilt norms archived |
| §4 | the clock gap is the chunk-76 retry and its carry, too late to cause A6's failure; no step at the floor | yes | kept (§9.3) |
| §5 | the accepted comparisons hold in their finite, combined and categorical senses | yes | narrowed in place |
| §6 | "not a host-step effect" imprecise | — | replaced in place |
| §7 | the nine scores and the disclosed corrections stand | yes | kept |
| §8 | brackets built behind a present but failed M43; the b/3 comparisons carry one member's status; the parsers assume more than they check | yes | fixed (U11–U16; §9.5) |
| §9 | conduct consistent; process durations against calendar time; immutability claims limited | — | narrowed in place (§9.6) |
| §10 | a bounded tolerance package next, with acceptance, interpretation and stopping rules | — | §9.7 |

### 9.1 The host balance (review §2)

`resid` (the ledger row's `inflow − ΔS − Δpond − outflow`) leaves out specific storage. A6's domain budget books it. The
full residual is `resid_ss = resid − ΔS_ss`:

| run | `resid` | ΔS_ss | `resid_ss` | `resid_ss` against A6, every endpoint |
|---|---|---|---|---|
| J | +0.138747 L | +0.178538 L | −0.039790 L | (not in this package's A6) |
| J2 | +0.106221 L | +0.178577 L | −0.072356 L | (not in this package's A6) |
| H16 | +0.106137 L | +0.178580 L | −0.072443 L | within 6.3e-14 m³ |
| H32 | −2.558572 L | +0.178866 L | **−2.737438 L** | within 6.4e-14 m³ |

The review's independent checks also reject an accounting artifact. Its domain budgets reproduce A6's values. The meters
reproduce the storage, specific-storage, pond, rain and source terms within about 1.4e-15 m³ per chunk. Metered subsurface
boundary outflow is zero. Raw meter outputs for four H32 chunks reproduce the saved arrays. The sign is as §4.1 states:
the accounted storage increase and outflow exceed the inflow.

### 9.2 The nonlinear solve (review §3)

**The two norms.** ParFlow prints the weighted L2 norm (`N_VWL2Norm`, `kinsol.c:1205`). KINSOL's stopping test compares
the scaled maximum norm with `fnormtol` (`KINScFNorm`, `kinsol.c:1478`, `:1530`). ParFlow initializes the scaling vector to
ones (`kinsol_nonlin_solver.c:700`). I read each line.

**The stopping norms rebuilt** from the meter's cell closure (`w4b2q.cell_closure`, ParFlow's residual at each step's
solution), on every booked step:

| run | steps | max \|L2 / printed − 1\| | steps with max \|F\| > `fnormtol` | largest max \|F\| / `fnormtol` | Σ F |
|---|---|---|---|---|---|
| J | 673 | 1.6e-10 | 0 | 0.9913 | +0.039790 L |
| J2 | 1,360 | 1.7e-10 | 0 | 0.9882 | +0.072356 L |
| H16 | 1,360 | 1.7e-10 | 0 | 0.9944 | +0.072443 L |
| H32 | 2,723 | 2.4e-10 | 0 | 0.9993 | +2.737438 L |

So every accepted step met KINSOL's stopping test. The meter's closure is the solver's residual, and its sum is the full
host residual with the sign reversed. Every booked block returns success, `fnormtol` is 1e-8 in every block of every
chunk, and the per-step iteration counts equal the run's own record and the meter's replay on all 80 chunks of each run.

**The step-level localisation** (the host balance is −Σ F):

| run | one-iteration steps | the full residual on them | on the other steps |
|---|---|---|---|
| J | 4 / 673 | −0.004 L | −0.036 L |
| J2 | 113 / 1,360 | −0.057 L | −0.016 L |
| H16 | 111 / 1,360 | −0.057 L | −0.016 L |
| H32 | 2,006 / 2,723 | **−2.729 L** | −0.009 L |

99.7 % of H32's signed residual sits on its one-iteration steps. One example (chunk 23, step 8, 0.000108 d): the printed
norm is 1.0842920761e-7, the rebuilt L2 norm is the same, the maximum norm is 7.63e-9 (under 1e-8), and the residual sums to
+2.12 mL over the cells. The chunk groups on the full residual: the 53 chunks with ≥ 90 % one-iteration steps carry
−2.388 L, the 22 below 50 % carry −0.102 L, and the rank correlation is −0.610 (on `resid`: −2.302 L, −0.019 L, −0.633).

**The hypothesis, restated.** The stopping test bounds each cell's residual (1e-8 m³), not their sum. A solve that stops
after one iteration just under that bound can leave a same-signed remainder over many of the 11,520 cells. Shorter host
steps start closer to their solutions, so more of them stop after one iteration, and the remainders accumulate. Shortening
the step also changes the effective tolerance per unit time. The archive supports this localisation. It does not test the
intervention: whether a tighter tolerance removes the imbalance, and how much that moves the OBS response.

### 9.3 The clock and the step floor (review §4)

H32's 14 missing steps are chunks 76–79 (0, −17, +2, +1): the near-miss dump at `c0076r3a0` (0.020832 against a stop near
0.020833 d), the booked retry `c0076r3a0d1`, and its carry. That chunk carries −0.2 mL of the full residual, and H32
already fails A6 at 0.083 d. No accepted step reaches the floor: `MinStep` is 1e-6 d, H32's smallest step is 7.0e-6 d, and
its smallest cap is 5.4e-5 d. M41′ clamps the initial step as well as the maximum step. That is part of the registered host
control, and the next registration states it.

### 9.4 Claims narrowed in place (marked "Review 2026-11-02", the original wording kept)

- §0: "combined", at ×0.01; the path split; the same category and exception set, not identity; a conservation failure of
  the archived solution; the step-level localisation; "not a host-step effect" replaced.
- §1: process durations against calendar time; "changes no value"; immutability.
- §4.1: the full residual table; "tracks" replaced.
- §4.2: the two norms and the rebuilt norms; the full-residual groups; the hypothesis restated.
- §4.3: the replacement wording; no additive correction; the W′ exceptions.
- §5: replaced by §9.7; the coupling-interval sentence limited; the iteration counts are not gates.

### 9.5 The readers and the parsers (review §8)

**Fixes,** tests first:
- **U11:** `_located` builds brackets only behind a passing strict M43 check (it read `present`).
- **U12:** `events_between` takes the base member's read status, and `events_b3` carries H16's into both b/3 comparisons.
  A pair is read only when both members are accepted.
- **U13:** `kinsol_steps` refuses an incomplete or failed block, and `kinsol_tols` reads the tolerance of every block;
  `stage_kinsol` reads every chunk.
- **U14:** `host_balance` counts a chunk as one-iteration on total = steps and largest count 1, and reports `resid_ss`.
- **U15, U16:** the supplement's step attribution, its reconciliation against A6, its chunk groups and ranks, and the
  rebuilt stopping norms.

**On the landed archive:** strict M43 passes on W‴, J, J2, H16 and H32, and H16 is read at t_b. So the conditions the
fixes add hold, and no landed reading changes. U5 tests the helper gate; U11 and U12 now cover the stage paths.

### 9.6 Conduct (review §9)

Deviation 8-1 was committed at 16:11:13 EDT, before B's launch at 16:11:25. All five launches record HEAD `a6bbf37`, a
clean run path, the same executable hash, the same library versions and the thread variables unset. The stopped AC
launcher rests on its source and the stage chronology. Process durations and calendar times are now stated apart (§1).

### 9.7 Next (the review's §10; replaces §5; each Arik's call)

**On Arik's "integrate, then register the tolerance package with J2′" (2026-11-02):** a bounded package on the host solver
tolerance, registered separately as W4b-2k. Its requirements, from the review:
1. **One change.** Only the host tolerance factor, ×0.01 → ×0.001 (`ResidualTol` 1e-8 → 1e-9). The schedule, the radial
   and network controls, the forcing, the initial state, the executable, the solver and linear-solver settings, the retry
   ladder, the dump retries, the clock rules and M41′'s start and cap clamps stay as in H16, H32 and J2.
2. **The arms:** H16′, H32′ and J2′, each its ×0.01 twin's settings at ×0.001. H32′ − H16′ is the host screen at ×0.001,
   and J2′ − H16′ the radial and network screen at ×0.001. H16′ − H16 and J2′ − J2 are the tolerance's effect at each
   setting. The old J2 − H16 pass does not carry to ×0.001.
3. **Acceptance and evidence gates as here:** A6 at every endpoint, never relaxed; complete meters; M40 and strict M43;
   the same complete finite key checks; "incomplete" kept as its own outcome.
4. **Iteration counts are diagnostics.** Report the iteration distributions, the rebuilt stopping norms and the signed
   per-step balances; gate on none of them.
5. **The causal test registered in advance.** The hypothesis predicts that the tighter tolerance removes most of H32's
   signed residual on its one-iteration steps. A change in counts alone is not enough. A local replay of H32's archived
   chunks at the tighter tolerance (the review's discriminating diagnostic) tests the algebraic recovery without the
   coupled trajectory's feedback.
6. **Recovery is not tolerance qualification.** Two accepted runs at ×0.001 give a host screen at ×0.001. They do not show
   that the tolerance effect on H32′ is small; that needs a further tolerance level (for example ×0.0001), registered
   separately if needed.
7. **Bounded costs, without promises.** H32 used 9,361 native steps over all evaluations against H16's 4,619. Process
   caps, meter limits and explicit incomplete outcomes; calendar time, suspension and concurrency reported apart.

### 9.8 My errors (named by the review)

- **§4.1 used `resid`,** which leaves out specific storage, beside A6's full residual, and called the two "tracking".
  The positive J, J2 and H16 values in its table are not their full residuals.
- **§4.2 put the printed L2 norm beside `fnormtol`** without saying that the stopping test uses the maximum norm. It
  invited the reading that KINSOL stopped above its tolerance.
- **The localisation stopped at a chunk correlation,** although the archive held each step's balance.
- **Two reader gaps:** brackets built behind a present but failed M43 path, and a b/3 comparison that carried one
  member's status. Neither changed a landed result.
- **Parsers that assumed more than they checked:** one-iteration chunks from totals, any log block, the first chunk's
  tolerance.
- **Wording:** "not a host-step effect"; "a sleep … changes no value"; "no JSON was rewritten" without its evidence;
  "a shorter coupling interval also shortens the host steps"; "the iteration counts as gates".
