# W4b-2x — the crossed chunk-73 test: start state × forcing × seed (2026-11-05)

**Prereg:** `docs/plans/2026-11-04-W4b-2x-crossed-chunk73-prereg.md` (`6f1ded3`), amended before the build on Codex's prereg review
(§9, `f8f2dd9`). §8 deviation 8-1 (`b15f817`: the build's readings of unstated numbers and terms, logged before B). No other
deviation.

**Build:** tests `db2b281` (U1–U9 with the §9-11 cases, all 19 failing before the code), one test corrected after its first run
(`31872d9`), driver `cd6eefa` (`parflow/cases/w4b2x.py`), plan row `dbb5f7b`. No shared code changed since `6155096`.

**Archive:** `~/parflow-runs/w4b2x/` (516 MB): `W4b2x_B.json` (+ `B_U_junit.xml`), `W4b2x_X.json` (+ `C32/`, `C64/`, 8 cell
directories each), `W4b2x_EX.json`, `W4b2x_gates.json`, and the four stage logs. Read only: `~/parflow-runs/w4b2k/` (H16′'s and
H32′'s run directories, ledgers and decks) and `~/parflow-runs/w4b2m/` (`W32/`, `W16/`, `W4b2m_W.json`). Every number below is read
from these files.

**Review.** Codex's review of the landed package (2026-11-05, `W4b-2x_critical_review__2026-11-05.md`, at `24b1cfa`, untracked)
recommends **accept with corrections**, retaining both "seed-led" readings and all eight hits. It reproduces every registered reading
from the archive. It is integrated in §9: corrections marked in place ("Review 2026-11-05", the original wording kept); a launch
deadline gap and a scoring hole fixed (tests U10–U15 first, `e8ba96c`; code `b516f89`); and an archive-only supplement
(`W4b2x_review.json`, `--stage review`) that holds every number §9 adds. No reading, category or prediction changed.

Units: volumes in L; times in d unless marked s. Level labels 16 and 32 name the twin that a value comes from, not a cap. C32 is
MaxStep 0.000127 d; C64 is 6.35e-05 d (half of C32, not K′'s cap, §9-2). y is a cell's end sump pond. g = |G|.

## 0. The reading

| cap | state | G | E_I | E_S | E_F | largest interaction |
|---|---|---|---|---|---|---|
| C32 | **seed-led** | 0.0372814 | +0.0372291 (0.9986 of G) | −0.0000627 (−0.0017) | +0.0001150 (+0.0031) | 4.0e-08 (E_FI) |
| C64 | **seed-led** | 0.0120866 | +0.0120332 (0.9956 of G) | −0.0000615 (−0.0051) | +0.0001149 (+0.0095) | 2.1e-08 (E_SI) |

Both caps are complete: 8 of 8 cells each, and both identity controls hold at each cap. G = E_S + E_F + E_I + E_SFI within 1e-12 L at
both caps.

Predictions: **P1–P8 all hit** (§6). None is a miss and none is not scoreable.

**What this establishes.**
- **At equal cap, the scaled seed carries the H16′–H32′ chunk-73 gap under the endpoint screen.** E_I is 99.9 % of G at C32 and
  99.6 % at C64. The start pressure field moves the end pond by −6e-05 L and the whole source field by +1.1e-04 L, at both caps.
- **The response is additive in this design.** Each two-way and three-way interaction is below 5e-08 L. Each factor's four
  conditional effects agree within 1e-07 L, and none reverses sign. So the "average leadership" of §9-6 is, in this case,
  leadership in every corner.
  - *Review 2026-11-05:* "the response is additive" is narrowed to **"approximately additive for the tested endpoint response"**. The
    interactions are small but not zero, and the statement covers the end sump pond at these two levels only, not the trajectory or
    the state. Leadership in every corner stands.
- **The level I32 leaves more pond.** At C32, I16 starts at the cap (first accepted step 0.000127 d). I32 starts at 2.21e-05 d and
  grows by 1.3 per step. Its 8th step, at 0.00039 d, is the first at the cap. The I32 cells end with 0.0372 L more pond. At C64
  the first steps are 6.35e-05 d against 1.105e-05 d (the cap reached at 0.00019 d), and the difference is 0.0120 L.
  - *Review 2026-11-05:* 0.00039 d and 0.00019 d are where I32's first capped step **begins**. That step runs from 0.0003886 to
    0.0005156 d at C32 and from 0.0001943 to 0.0002578 d at C64 (§9.4). I also changes the whole growth ramp, the phase of the later
    capped steps and the final shortened step. It does not isolate the first step.
- **The seed effect is in place early, then carried.** At C32, E_I is 0.0399 L at 0.0005 d, 0.0375 L at 0.001 d and 0.0372 L at the
  end. From 0.001 d on it changes by less than 1 %. C64 has the same shape: 0.0127, 0.0121, 0.0120 L.
  - *Review 2026-11-05:* kept as "the seed-associated endpoint difference is largely established early and changes little after
    0.001 d" (by 0.69 % at C32 and 0.59 % at C64). These values are interpolated and descriptive. The raw accepted states show the
    early separation without interpolation (§9.4).
- **E_I shrinks with the cap; E_S and E_F do not.** E_I at C64 is 0.323 of its C32 value (G 0.324). E_S's ratio is 0.981 and E_F's
  is 0.999.
  - *Review 2026-11-05:* all three magnitudes decrease. The supported statement: under this joint cap and seed scaling, **E_I
    decreases substantially, while E_S and E_F stay nearly unchanged**. The apparent exponent −log2(0.323) = 1.63 is a review
    diagnostic for the difference between two startup schedules over two settings. It is not an order of either solution's error (§9-7).

**What it does not establish** (§9-10).
- **Not a startup effect in the 0.292 d coupled exceedance.** The replays do not recompute the exchange, chunk 74's dry-out, the
  delivery or the later trench state.
- **Not a test of M41′'s seed rule.** I is the archived seed scaled with the cap (§9-2). At C32, I16 is equivalent to starting at the
  cap, so C32 contrasts "start at the cap" with "grow from 2.21e-05 d". K′'s seeds at its own cap (6.4e-05 d) are not these.
- **Not a cap-only sensitivity.** The C64 values describe this design's combined cap and seed scaling (§9-7).
- **Not why a smaller first step leaves more pond** (§7). The drain-down shows when the difference forms, not its cause.
  - *Review 2026-11-05:* still not shown. One hypothesis fits the archive: the pond's loss rate rises steeply during startup (§9.4), so
    a large first implicit step can take more water than a ramp of small steps. That is a mechanism hypothesis, not a result. A larger
    startup step leaving less pond and W4b-2m's W32 ladder rising as the cap shrinks are compatible. Neither shows which finite-step
    result is closer to the solution.
- **Not coupled admissibility or solution accuracy.** The meter and the norm gate establish the numerical consistency of these
  prescribed-input solves only (§9-8).
- **The small effects are not resolved values.** E_S and E_F (6e-05 to 1.2e-04 L) are of the same order as each run's domain balance
  residual (2.3e-05 to 1.0e-04 L, §4). This record reads them only as small against G.
  - *Review 2026-11-05:* replaced. A run's domain residual is not an error bar on the sump pond, nor on a paired contrast between runs
    with the same step tables. The S and F contrasts of the residual itself are at most 1.1e-06 L (§9.4). The supported statement:
    **E_S and E_F are reproducible signed differences of these numerical solves; their accuracy as continuum sensitivities has not
    been established** by a paired tolerance or refinement study. They remain small against G.

## 1. Conduct

- **Power.** `pmset -g batt` read AC, 100 %, charged, before B, before X, and before and after each of the 16 launches (stored in each
  JSON). No launch was on battery. No deviation for power was needed.
- **Calendar times (2026-11-05) and process durations (`perf_counter`):**

  | stage | start | duration |
  |---|---|---|
  | B | 13:25:44 | 150 s (86 passed, 0 failed, 0 skipped) |
  | X (C32 then C64, one process) | 13:28:29 | 28.8 s (deadline 10 min, not reached; each child 1.0–1.7 s) |
  | EX | 13:29:15 | 0.3 s, archive only |
  | summary | 13:29:23 | archive only |

- **Provenance.** B and X record HEAD `dbb5f7b` with a clean run path, so X's binding to B (§9-12) held. The executable is
  `~/parflow/install/bin/parflow` (sha256 `546cca54…`), with `OMP_NUM_THREADS=1` in each child. Fresh directories; each JSON written
  once; nothing pushed.
- **Estimates against §4:** B ≈ 4 min (150 s); X ≈ 1 min (29 s); EX < 1 min (0.3 s). Disk ≈ 0.5 GB (516 MB).

## 2. The cells (`W4b2x_X.json`)

Each cell: `replay_db(D_I, 1, sd)[0]`, the start file from S's twin, the source from F's twin, and the six fixed inputs from I's
twin, each with its `.dist`. Every cell passed the deck, manifest and hash gates before its launch. After its run, every cell passed
the post-run gates: `press.00000` equal to the S array, shapes, rows, the source reconciliation (`dt_vs_evaptranssum` 2.2e-16 on all
16), the clock to the stop time, and the dumps. Every child returned 0 and none was capped. The norm gate passed on all 16 (max rel
L2 ≤ 4.1e-10; max |F| ≤ 0.980 tol). No solver attempt failed, so each first accepted step equals the proposed step (F5).

| cell | C32: steps, y | C64: steps, y |
|---|---|---|
| S16F16I16 | 33, 0.399619 | 65, 0.440810 |
| S16F16I32 | 36, 0.436848 | 68, 0.452843 |
| S16F32I16 | 33, 0.399734 | 65, 0.440925 |
| S16F32I32 | 36, 0.436963 | 68, 0.452958 |
| S32F16I16 | 33, 0.399556 | 65, 0.440748 |
| S32F16I32 | 36, 0.436785 | 68, 0.452782 |
| S32F32I16 | 33, 0.399671 | 65, 0.440863 |
| S32F32I32 | 36, 0.436900 | 68, 0.452896 |

The step count follows I alone: I16 takes 33 steps (C32) and 65 (C64); I32 takes 36 and 68.

## 3. The identity controls (`W4b2x_EX.json`, `identity`)

| corner | reference | deck | inputs | step table | end pressure (exact) | pond (≤ 1e-9 L) | M-I1, M-I2 |
|---|---|---|---|---|---|---|---|
| C32 S32F32I32 | W32 s=1 (final dump 36) | pass | pass | pass | pass | pass | pass, pass (M-I1 exact) |
| C32 S16F16I16 | W16 s=2 (final dump 33) | pass | pass | pass | pass | pass | — |
| C64 S32F32I32 | W32 s=2 (final dump 68) | pass | pass | pass | pass | pass | — |
| C64 S16F16I16 | W16 s=4 (final dump 65) | pass | pass | pass | pass | pass | — |

Each corner's pond is the same float as its W4b-2m replay's pond (F6).

## 4. The effects and the reported quantities (`W4b2x_EX.json`)

**The effects (L).**

| | C32 | C64 | C64 / C32 |
|---|---|---|---|
| E_S | −6.2665e-05 | −6.1500e-05 | 0.981 |
| E_F | +1.14963e-04 | +1.14859e-04 | 0.999 |
| E_I | +0.0372291 | +0.0120332 | **0.323** |
| E_SF | +1.7e-10 | +4.7e-10 | unread (denominator < 1e-9 L) |
| E_SI | −4.3e-09 | −2.1e-08 | 4.96 |
| E_FI | −4.0e-08 | −7.6e-09 | 0.188 |
| E_SFI | −2.4e-11 | −7.3e-10 | unread (denominator < 1e-9 L) |
| G | 0.0372814 | 0.0120866 | 0.324 |

No effect changes sign across the caps. The ratios of the interactions are ratios of values below 5e-08 L. They carry no reading.

**The conditional effects** (each factor's change at the four fixed levels of the other two):
- C32: E_I 0.0372291–0.0372292; E_S −6.2669e-05 to −6.2660e-05; E_F 1.14922e-04 to 1.15003e-04.
- C64: E_I 0.0120332 (all four, to 6e-08); E_S −6.1522e-05 to −6.1477e-05; E_F 1.14852e-04 to 1.14868e-04.
- No sign reversal at either cap.

**The drain-down** (the main-effect contrasts at §3.5's times, each cell interpolated first; elapsed time from the replay's zero,
which is 0.249984 d of coupled time):

| t (d) | C32 E_I | C32 E_S | C32 E_F | C64 E_I | C64 E_S | C64 E_F |
|---|---|---|---|---|---|---|
| 0.0005 | 0.03990 | −7.37e-05 | 1.54e-05 | 0.01275 | −7.24e-05 | 1.54e-05 |
| 0.001 | 0.03749 | −6.53e-05 | 3.04e-05 | 0.01210 | −6.41e-05 | 3.04e-05 |
| 0.002 | 0.03736 | −6.44e-05 | 5.80e-05 | 0.01207 | −6.32e-05 | 5.79e-05 |
| 0.003 | 0.03729 | −6.36e-05 | 8.56e-05 | 0.01205 | −6.24e-05 | 8.55e-05 |
| 0.004066 | 0.03723 | −6.27e-05 | 1.150e-04 | 0.01203 | −6.15e-05 | 1.149e-04 |

E_F grows steadily over the chunk. E_I and E_S are largest at the first time and then decrease slightly. The pond drains from
9.89 L at the start to about 0.40–0.45 L at the end in every cell.

*Not used (post hoc, my check):* contrasts at times inside the first 0.0005 d zig-zag, because the I16 and I32 cells step on different
grids and are interpolated linearly between steps. I did not read them.
- *Review 2026-11-05:* "because of interpolation" is too categorical, and 0.0005 d is not an accuracy boundary: the registered values
  are interpolants too. The two clocks share only frame 0 and the end, so the raw accepted states are compared instead (§9.4). They
  show the early separation, and the steep rise of the loss rate explains why interpolation zig-zags there.

**Rowwise** (the 19 sump rows at the end):
- E_I is positive in every row: 0.00055 L (row 0) rising to 0.00232 L (row 18) at C32; 0.00020 to 0.00073 L at C64.
- E_S is negative and E_F positive in every row, at both caps.
- No main-effect row has the opposite sign to its total. Some interaction rows do (1 to 12 rows per interaction), but every
  interaction row is below 1.2e-08 L.

**The start states** (frame 0, the same in all 8 cells of each start, both caps):
- S16: sump pond 9.891864 L, R storage 46.638145 L. S32: 9.891753 L and 46.638129 L.
- S32 − S16: −0.000111 L of pond (−3.7e-06 to −7.8e-06 L per row) and −0.000016 L of R storage.

**The imposed removal and drying** (§9-3, §8-1 (c)–(d)):
- The source on the sump top cells removes 9.891864 L (F16) and 9.891753 L (F32) over the chunk, each exactly its own twin's
  starting pond.
- So each cell's starting pond plus its removal is 0 in the native-S/F cells (to 3e-16 L), +0.000111 L in S16F32 (each row +3.7e-06
  to +7.8e-06 L), and −0.000111 L in S32F16.
- No sump cell dries out in any of the 16 cells.

*Post hoc arithmetic (descriptive, not a decomposition):* E_F (+0.000115 L) is close to the pond-removal part of the source
difference (F32 removes 0.000111 L less). E_S (−0.000063 L) has the sign of S32's smaller starting pond (−0.000111 L), at about half
its size.

**The end pressure against the cap's S32F32I32 cell:**
- The S16 cells differ in 7,078–7,080 of 11,520 cells, by at most 0.122–0.127 m. The start fields differ by at most 0.181 m (F3).
- The S32 I16 cells differ by at most 0.0043 m (C32) and 0.0010 m (C64).
- S32F16I32 differs by at most 6.2e-06 m (C32) and 5.8e-06 m (C64).

**The balance and the solver:**
- The meter's domain residual (`resid_ss_meter`) is 2.27e-05 to 2.57e-05 L at C32 and 9.06e-05 to 9.98e-05 L at C64.
- The Newton iterations per cell are 113–117 (C32 I16), 123–124 (C32 I32), 199–200 (C64 I16) and 204–205 (C64 I32).
- `tables_equal` against the I twin is descriptive only (§9-5). It is true for the four C32 I32 cells, whose decks equal H32′'s
  booked deck, and false for the other 12. §9-5 expected false in all changed cells; the step table follows the deck, not S or F.
  - *Review 2026-11-05:* the decks are not equal. H32′'s booked deck has 203 keys and the replay 206 (three print keys added,
    `DumpInterval` −1). Their **time-step settings** match. With no failed attempt, the clock follows those settings, not S or F.
    §9-5's expectation was mistaken; it was not a gate, and nothing failed.

## 5. What it feeds (each Arik's call; prereg §9-10, the "seed-led" row)

The registered row: "the scaled seed leads, on average, under the endpoint screen for the frozen chunk-73 gap at equal cap … inspect
the conditional effects and the drain-down first; then a seed-rule comparison if changing M41′ is the aim, or K′ with the rule
unchanged, its actual seed and clock reported, and no scored 0.292 d expectation drawn from this test."

- **The inspection is in §4.** The conditional effects agree within 1e-07 L with no sign reversal. The seed effect is in place by
  0.001 d and changes by less than 1 % after that.
- **Then one of these, each its own registration:**
  - **a seed-rule comparison**, if changing M41′ is the aim: the rounded carried-remainder seed against a stated alternative (the cap,
    or the last full step) at the actual rounded coupled cap (§9-2);
  - **K′ with M41′ unchanged**: its actual chunk-73 seed and clock read and reported, and no scored 0.292 d expectation from this test.
- **The order stays** (§9-10): M41′ is not changed before a K′ meant to confirm the existing candidate. Before K′ is used as a
  qualified setting, a tolerance check at the finest setting is registered (the W4b-2m record §8.5).
- A Codex review of this landed package is the usual step before either.

*Review 2026-11-05:* done (§9). §9.5 replaces this list with the review's sequence: the carry audit (done, §9.4), then a frozen
seed-rule comparison, then an explicit candidate decision; K′ with M41′ unchanged remains a valid alternative.

## 6. The predictions (`W4b2x_gates.json`; prereg §3.7, scored by clauses, §9-9)

| | prediction | result |
|---|---|---|
| P1 | B passes on its first reading | **hit** |
| P2 | all four identity controls hold (22 clauses) | **hit** (22 of 22) |
| P3 | C32 reads "seed-led" | **hit** |
| P4 | E_I at C32 in [+0.020, +0.040] L | **hit** (+0.0372) |
| P5 | at C32, \|E_S\| ≤ 0.008 L and \|E_F\| ≤ 0.002 L | **hit** (6.3e-05, 1.15e-04) |
| P6 | at C32, every interaction ≤ 0.006 L | **hit** (largest 4.0e-08) |
| P7 | C64 reads "seed-led" | **hit** |
| P8 | \|E_I at C64\| / \|E_I at C32\| in [0.2, 0.6] | **hit** (0.323) |

- The reasoning for P3, P5 and P8 was heuristic (§9-9). The hits do not confirm that reasoning. In particular, P8 used G's ratio for
  E_I's, and the two agree here only because E_I is nearly all of G.
- P2 is a reproducibility prediction for archived controls, not a new scientific test.

## 7. Errors of mine in this package

- **One test error** (U4, `31872d9`): its NaN case built a dict with a tuple key through `**`, which is invalid Python. Corrected
  after the first run; the test's intent is unchanged.
- **One driver error, found by the tests before any run:** a log line inside the meter's `try` read a key that a failed post-run
  gate leaves out, so it turned the missing key into a meter failure. The log line now sits outside the `try`.
- No error was found in the runs or the readings.
  - *Review 2026-11-05:* the runs and the readings stand. The review names more errors of mine: a launch deadline gap, two missing
    tests, a scoring hole, and four statements in this record (§9.6).

## 8. Sources

- `parflow/cases/w4b2x.py` at `cd6eefa`: `cells`, `stage_cell`, `deck_gate`, `input_gate`, `post_gate`, `meter_cell`, `trajectory`,
  `x_run`, `cell_complete`, `cap_check`, `cap_status`, `ref_facts`, `identity`, `effects`, `reading_of`, `drain_contrasts`,
  `row_contrasts`, `ratios`, `p8_ratio`, `score_predictions`, the stages.
- W4b-2k's construction, bounded launcher and meter (`parflow/cases/w4b2k.py` at `6c41a6f`), W4b-2m's readers (`w4b2m.py` at
  `6155096`), and W4b-2q's and W4b-2h's helpers, unchanged.
- Tests in B: `network/tests/test_w4b2x.py` (19), `test_w4b2m.py` (14), `test_w4b2k.py` (19), `test_w4b2h.py` (16), `test_w4b2j.py`
  (18), all passed.
- *Review 2026-11-05:* the review integration: tests `e8ba96c` (U10–U15), code `b516f89` (`x_run`'s deadline read,
  `score_predictions`' P1, `retry_of`, `carry_seed`, `chunk_audit`, `carry_audit`, `common_times`, `step_rates`, `level_mean`,
  `contrasts`, `deck_diff`, `_early`, `stage_review`); `W4b2x_review.json`; the host's carry rule in
  `network/pids_network/sidecar/parflow_host.py` (`run_chunk`, `ladder_settings`, `build_host_run`).

## 9. Codex review integration (2026-11-05)

Codex reviewed the landed package at `24b1cfa` (`validation/sanity/W4b-2x_critical_review__2026-11-05.md`, untracked), launched on
Arik's "launch a codex review of this result". Its recommendation: "Accept with corrections. Retain both 'seed-led' readings and all
eight prediction hits." Arik's call: "integrate it" (2026-11-05).

### 9.1 What the review confirms

- **The numerical reading reproduces.** Codex rebuilt the 16 meters and stopping norms (808 accepted steps) and reproduced EX and
  summary in memory. Every end pond, effect, identity clause and score matches the archive and the record.
- **The interventions are clean as built.** At a fixed cap, the I16 and I32 decks differ only in `TimeStep.InitialStep`. S and F
  change only the contents of the start and source files. The six fixed PFBs and all eight `.dist` files are byte-identical between
  the twins (each `.dist` holds `0`). All 256 staged hash instances agree with their twins, and each deck is exactly
  `replay_db(D_I, 1, sd)[0]` with `ResidualTol` 1e-9.
- **The adapter is restricted correctly.** Only C32 S32F32I32 is gated, against H32′; every cell has `booked=False`. Codex metered a
  changed C32 I32 cell with ledger objects that raise on any access, and it passed without touching them.
- **Completeness and conduct stand.** All eight predicates hold for every cell. AC power is stored at every read; B and X record HEAD
  `dbb5f7b`; one executable hash; `OMP_NUM_THREADS=1` in each child.
- **The eight hits are honest**, and the U4 correction touches no prediction rule. The post hoc arithmetic of §4 is sound and
  correctly labelled.

### 9.2 Claims narrowed in place (marked "Review 2026-11-05")

- §0: "additive" becomes "approximately additive for the tested endpoint response".
- §0: the interval of I32's first capped step, its beginning and its end.
- §0: "in place early, then carried" is kept, with the interpolation caveat and the raw evidence.
- §0: "E_I shrinks with the cap; E_S and E_F do not" becomes "E_I decreases substantially; E_S and E_F stay nearly unchanged".
- §0: one hypothesis for why a large first step drains more, labelled as a hypothesis.
- §0: the small effects' uncertainty argument is replaced.
- §4: the early-value exclusion gives way to the raw accepted states; `tables_equal`'s "decks equal" becomes "time-step settings
  match".
- §5 and §7 point to §9.5 and §9.6.

### 9.3 The code fixes and the supplement

- **Tests first** (`e8ba96c`). U10 (the deadline), U13 (P1), the two U14 tests (the carry audit) and U15 (the review helpers) fail
  before the code. U11 (a failed deck or input gate driven through X's loop) and U12 (both floats at every reading boundary) pass at
  once: they add the coverage the review asked for, of behaviour that was already correct.
- **Code** (`b516f89`):
  - `x_run` reads the clock again after the power read, the executable hash and the git call, just before the launch. The child's
    allowance and the recorded time left come from that read, and a cell past the deadline there is not launched.
  - `score_predictions` leaves P1 unread when B holds no boolean `all_pass`.
  - `--stage review` writes `W4b2x_review.json`: the landed readings re-read; the raw early histories and the first capped step; the
    residual contrasts; the C32 I32 decks against H32′'s booked deck; the carry audit.
- **The five B suites:** 93 passed (`test_w4b2x.py` 26, `test_w4b2m.py` 14, `test_w4b2k.py` 19, `test_w4b2h.py` 16, `test_w4b2j.py`
  18). No shared code changed. The landed B record is not rewritten.
- **The landed X ran under the old deadline code.** Its 28.8 s never came near the deadline (the child allowances were 573–600 s),
  so no landed value depends on the gap.
- **The review stage** (14:49, archive only, AC power, nothing launched) re-reads both caps as "seed-led" with the same effects and
  the same eight hits: **the landed readings are unchanged.**

### 9.4 The review's diagnostics, read from the archive (`W4b2x_review.json`; post hoc, gating nothing)

**The raw early histories** (the S/F-mean pond at accepted states, no interpolation). At each cap the I16 and I32 clocks share only
frame 0 and the end, 0.004066 d. The four S/F cells at one seed level share one clock.

| cap | I16: t (d), pond (L) | I32: the next accepted state, t (d), pond (L) | I32 − I16 |
|---|---|---|---|
| C32 | 0.000127, 9.773866 | 0.000137, 9.795999 | +0.0221 |
| C32 | 0.000381, 9.333958 | 0.000389, 9.360731 | +0.0268 |
| C64 | 6.35e-05, 9.857076 | 6.84e-05, 9.864105 | +0.0070 |
| C64 | 0.0001905, 9.713775 | 0.0001943, 9.724000 | +0.0102 |

In each pair the I32 state is later and still holds more pond. Every sampled pond falls strictly. If it also falls between accepted
states (an assumption about the reconstruction), the excess at I16's time is at least the value shown.

**The loss rates** (the mean over each accepted step, L/d, S/F mean):
- C32 I16 (steps of 0.000127 d): 929, 1,533, 1,931, 2,172, …
- C32 I32: 239, 465, 729, 1,029, 1,354, 1,683, 1,985 over the seven ramp steps, then 2,202 on its first capped step.
- C64 I16: 547, 959, 1,298, 1,575, …; C64 I32: 148, 268, 416, 596, 810, 1,058, 1,334, then 1,604.
- By 0.001 d all four are near 2,430 L/d. For reference (arithmetic): the imposed sump-top removal is 9.891864 L over 0.004066 d,
  2,433 L/d.

The rate rises steeply over the first 0.0005 d. Straight-line interpolation between unequal steps there can make the contrasts
zig-zag.

**I32's first capped step** is step 8 at both caps: from 0.0003885807 to 0.0005155807 d at C32, and from 0.0001942904 to
0.0002577904 d at C64.

**The balance residual's contrasts** (`resid_ss_meter`, L):

| | C32 | C64 |
|---|---|---|
| S contrast | −4.13e-08 | −5.20e-07 |
| F contrast | −3.5e-10 | +2.49e-08 |
| largest conditional S difference | 6.36e-08 | 1.10e-06 |
| largest conditional F difference | 9.6e-09 | 1.96e-07 |
| I contrast | +2.96e-06 | +8.60e-06 |

The meter region's closure contrasts (`c_R`) are 1.1e-07 L or less. All of these are far below E_S and E_F. They do not bound the
pond's error.

**The C32 I32 decks against H32′'s booked chunk-73 deck:** 206 keys against 203. The replay adds `Solver.PrintQxOverland`,
`Solver.PrintQyOverland` and `Solver.PrintVelocities`, and changes `TimingInfo.DumpInterval` from 0.004066 to −1. Every `TimeStep`
key is equal, and `tables_equal` is true for all four.

**The carry audit** (every booked chunk of each twin: its clock, and its written seed against the host's carry rule applied to the
previous booked chunk's log):

| | H16′ | H32′ |
|---|---|---|
| booked chunks; accepted steps | 80; 1,360 | 80; 2,723 |
| seed equal to the cap | 64 | 3 |
| first accepted step equal to the cap | 66 | 9 |
| last step shorter than the controller's next proposal | 17 | 80 |
| seeds reconciled with the carry rule | 80 | 80 |
| dump retries | 0 | 1 (chunk 76) |

Chunks 72–74 (d):

| chunk | twin | seed | cap | first step | last step | steps |
|---|---|---|---|---|---|---|
| 72 | H16′ | 1.2e-05 | 0.000217 | 1.56e-05 | 0.0002050766 | 23 |
| 72 | H32′ | 8.2e-05 | 0.000108 | 0.0001066 | 1.74e-05 | 33 |
| 73 | H16′ | 0.000205 | 0.000254 | 0.000254 | 2e-06 | 17 |
| 73 | H32′ | 1.7e-05 | 0.000127 | 2.21e-05 | 0.0001214193 | 36 |
| 74 | H16′ | 2e-06 | 0.001302 | 2.6e-06 | 0.0005133933 | 37 |
| 74 | H32′ | 0.000121 | 0.000651 | 0.0001573 | 0.0005984765 | 35 |

- Each chunk carries the previous booked chunk's **last accepted step**, clamped and rounded (and reduced on a dump retry). That step
  is not always a shortened one: in H16′ only 17 of 80 chunks end on a step shorter than the controller's proposal.
- **In chunk 74 the roles reverse.** H16′'s chunk 73 ends on a 2e-06 d remainder, so H16′ starts chunk 74 from a 2e-06 d seed at a
  cap of 0.001302 d. H32′ starts from 0.000121 d at 0.000651 d. This does not show a chunk-74 solution effect. It does show that an
  account of the later coupled response from chunk 73 alone is not enough.

### 9.5 The next step (replaces §5's list; each Arik's call)

The review's sequence, which I adopt: **the carry audit (§9.4, done) → register a frozen seed-rule comparison → make the candidate
decision explicit.** K′ with M41′ unchanged remains a valid registered alternative for confirming the existing candidate.

- A seed-rule comparison on frozen replays does not change M41′, so it keeps §9-10's order. K′ changes the cap and regenerates the
  carried remainders through its own coupled history, so it cannot isolate the rule.
- An unchanged K′ is not a flawed confirmation: there the carry rule is part of the candidate. If K′ comes first, its registration
  states that purpose and draws no scored 0.292 d expectation from this test.
- **The seed-rule registration states:**
  1. the question: diagnose the existing rule, compare candidate rules, or confirm the existing coupled candidate;
  2. the exact algorithms: the carry source, the clamp order, the base-unit rounding, the growth, the minimum step, the terminal
     clipping and the retry treatment, with "last full step" defined operationally;
  3. the actual rounded caps, including 6.4e-05 d for chunk 73 at /64 (not this package's 6.35e-05 d);
  4. controlled comparisons: rules at the same cap with frozen S and F; if the caps also change, a design that separates the rule and
     cap effects. An archived carry held fixed is a counterfactual, not a prediction of K′'s carry;
  5. identity and validity: unchanged controls, exact provenance, complete clocks and dumps, rebuilt norms, and no coupled-ledger gate
     on changed frozen cells;
  6. responses and decisions: the end pond, the raw startup histories, the row quantities, the balances and the pressure
     differences, with criteria for choosing a rule stated in advance. A smaller remainder alone is not evidence of greater accuracy;
  7. coupled follow-through: every chunk's clock reported, the established acceptance, meter and OBS requirements, and the
     finest-setting tolerance check before qualification.
- Chunk 74 is examined as well as chunk 73 before the diagnostic cases are chosen.
- **Not changed by this package:** W4b-2k's 37 host′ exceedances at 0.292 d remain exceedances. W4b-2m's 0.062 b projection remains
  a conditional reference calculation; its alternative-family value near 0.160 b remains a warning about that dependence, not a
  competing forecast.

### 9.6 Errors of mine (in addition to §7)

- **The deadline gap in `x_run`.** The time left was read before the power read, the executable hash and the git call, and not
  again before the launch, so `before_deadline` was set without a check. Fixed in `b516f89`; no landed value depends on it.
- **Two promised tests were missing:** a failed input gate driven through `x_run`, and the inside neighbour at each reading boundary
  (§9-11). Added as U11 and U12.
- **The P1 scoring hole:** a B record without `all_pass` scored P1 as a miss instead of unread. Fixed.
- **"Decks equal H32′'s booked deck"** (§4) was wrong; their time-step settings are equal.
- **The startup time:** I gave the beginning of I32's first capped step as the time the cap was reached, without its end.
- **The small-effect argument:** I compared paired contrasts with each run's absolute domain residual, which is not their error bar.
- **The early values:** I set them aside as interpolation artefacts, where the raw accepted states carry usable evidence.
- **In my review prompt (not in this record):** "every chunk's seed carries the previous chunk's shortened last step". The carry is
  the last accepted step, which need not be shortened.
