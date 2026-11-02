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
- **On the 8 depth rows that failed W4b-2j's settlement, the host cap carries J → J2.** On the path host first:
  H16 − J is −0.339 to −0.361 b, J2 − H16 is +0.005 to +0.011 b, and J2 − J is −0.334 to −0.349 b (§3). Over all items,
  H16 − J reaches 0.361 b and exceeds b/3 on those 8 rows only.
- **H16 reads the same as J2 against W‴.** Its 22 exceptions are exactly J2's 22 (1.052–1.240 b, against J2's
  1.086–1.228 b). Every event record is read, every both-observed pair is within its bracket-based budget, and the 15 named
  depletions are among them.
- **At the held host tolerance (×0.01, `fnormtol` 1e-8), H32 is not accepted.** Its host domain residual is −0.75 L at
  0.083 d and grows to −2.74 L at t_b, against A6's 0.667 L. Every other acceptance test passes. H16's residual is at most
  0.072 L in magnitude.

**What it does not establish.**
- Whether the host step is settled at /16. The registered test (H32 − H16) is incomplete, so this package gives no
  numerical answer (§9-9: "no numerical conclusion").
- A candidate, or a confirmation. K was not run.
- The cause of H32's host residual. The post-hoc diagnosis (§4) localises it to host steps that stopped after one nonlinear
  iteration. That is a correlation in the archive; no run has tested it.
- Anything about the 156 items where H32's unaccepted values differ from H16's by more than b/3 (§4.3). They include H32's
  host residual, so they are not a host-step effect.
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
- **The provenance (§9-6).** Every launch recorded git HEAD `a6bbf37` with a clean run path, and the same ParFlow executable
  (sha256 `546cca54e452…`).
- **B** ran `test_w4b2h.py` and `test_w4b2j.py`: 26 passed, 137 s. No shared code had changed (`shared_changes` empty), so
  the network and cases suites were not required. After B, only the post-hoc diagnosis was added (U9, U10; 10 passed), with
  no change to the run path.
- **The order.** H16 and H32 ran concurrently as two processes, then the meters, then E1. E1 read the host screen as
  incomplete. It named no candidate, so K was not launched (§3.4's stopping rule, §9-2). E and the summary followed.
- **Run directories:** fresh. No JSON was rewritten. Nothing was pushed.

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

- H32's residual is negative: its storage change and outflow exceed its inflow. It builds from about chunk 10 (−0.67 L by
  0.083 d, −1.93 L by 0.167 d, −2.58 L by 0.250 d) and is flat after that.
- The ledger residual tracks A6's domain residual: −2.56 L against −2.74 L at t_b.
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

- In H32, 74 % of the steps stopped after one Newton iteration. Their median final fnorm is 6.9e-8. H32's steps with two or
  more iterations end at a median of 3.3e-11.
- Per chunk, from the `per_chunk` arrays: the 53 H32 chunks where at least 90 % of the steps took one iteration carry
  −2.30 L. The 22 chunks below 50 % carry −0.02 L. The Spearman correlation between the one-iteration share and the chunk
  residual is −0.63.
- **A hypothesis, not tested:** at `fnormtol` 1e-8, a step capped at rnd(ΔK/32) often starts close enough to its solution
  that one Newton iteration meets KINSOL's stopping test. That step keeps a larger remainder than a step that takes a second
  iteration, and over about 2,000 such steps the remainders add up to the host residual. No run here changes the tolerance
  or the iteration count, so this mechanism is unconfirmed.

### 4.3 H32's unaccepted values (descriptive only)

Read as if accepted (an override of the registered rule, for description only): H32 − H16 reaches 1.44 b (depth row 18,
0.167 d), and 156 items exceed b/3. These are depth 60, V_F 39, i_net 26, P 20, (iv) out and net 10, and X_c 1, mostly at
0.167 d and at 0.292–0.333 d. Against W′, only 2 of H32's items exceed b, against H16's 22. These values carry H32's host
residual, so they measure no host-step effect. Nothing is read from them.

## 5. What it feeds (each Arik's call; prereg §9-9)

The registered outcome is "a screen incomplete". It supports this: resolve the acceptance problem; no numerical
conclusion. Three things now stand:
- At host /16, the radial and network refinement is small (J2 − H16 passes).
- At J's other settings, the host cap /8 → /16 moves the 8 depth rows by 0.34–0.36 b.
- At the held tolerance, the next host level (/32) is not accepted: its host balance fails A6.

The last point bears on the coupling package too. A shorter coupling interval also shortens the host steps, and the same
acceptance failure could recur at ×0.01. The requirement "one host tolerance across the compared arms, with its sensitivity
checked on the intended fine configuration" (§9-9) therefore has to be met before any arm finer than /16 is compared.

The options:
1. **Codex review of this landed package** (the working agreement: a review between packages). Recommended first.
2. **A bounded package on the host tolerance at the fine host cap:** for example, H16 and H32 both at a tighter host
   tolerance (×0.001, which W4b-2i's H2 ran on S2's schedule), with the screen H32′ − H16′ and H16′ − H16 as the
   tolerance's effect at /16. This tests §4.2's hypothesis and could complete the host screen. It needs its own
   registration, with A6 and the iteration counts as gates.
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
  - the diagnosis: `host_balance`, `signed`, `kinsol_steps`, `kinsol_summary`, `stage_diag`, `stage_kinsol`.

  W4b-2j's, W4b-2i's and W4b-2v's readers and W4b-2j's run construction are used by import, unchanged.
