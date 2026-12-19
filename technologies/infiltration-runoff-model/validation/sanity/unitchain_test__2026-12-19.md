# A chain of in-house units against an in-house strip: record (2026-12-19)

**Accepted by the reviewer (pids-5d), 2026-12-19, after two Codex reads (draft 2 refused, six findings; draft 3 accept with
changes, three, taken) and the reviewer's own recomputation of H2's e for passed-on water and C + I from the raw series, all four
cases.**

- Registration: `docs/plans/2026-12-19-in-house-unit-chain-registration.md` (48e5bd2), with its build addendum §9 accepted by
  the reviewer before any verification or read run (committed with the code at 20509c4).
- Code of every verification and read run: 20509c4; the driver alone changed after it: `--skip` for the held run (59bcb77)
  and the steps S4 and C11 with the 7 h budget (a3145a6); the run code is the same. `curves.py`, `model.py`, `solver.py`, `meters.py` and
  `readrule.py` are byte-identical to 765a855.
- Runs: `~/parflow-runs/unit2d_chain/` (ledger `ledger.jsonl`; logs `verify.log`, `step5.log` … `step10.log`, `stepS4.log`,
  `stepC11.log`). Readings: the `read_*_v3.json` files there, written by the readers in their committed form (§7); their 7,526
  compared values equal those of the earlier forms (`compare_readers_v1_v2.json`, `compare_readers_v2_v3.json`). The reading code
  is in `prototype/unit2d/reading_chain/`, committed with this record; its earlier forms are kept in
  `~/parflow-runs/unit2d_chain/reading_earlier_forms/` (§7). The gate and reader code after Codex's reads: 6f81887 and
  430b308 (`chain_gates.py`), c2b5784 (T1's transfer check), ea2c05a (`chain_read.py`).
- Decisions belong to Arik. The reviewer gated the build, the runs and this record.

## 1. Outcome

The registered outcome is the first column. The second column is the reading under the owner's amendment of 2026-12-19,
made before S4 ran ("Raise the budget": S4's cap 2 h, the run budget 7 h).

| | Under the registration as written | Under Arik's amendment of 2026-12-19, made before S4 ran (cap 2 h) |
|---|---|---|
| Loam | Mesh or step dependence not excluded (H3 fails on 23 of 105 readings; H0, H5, H2, H4 and H6 pass) | the same |
| Clay | Incomplete: S4 took 3,420 s against the 3,300 s cap | Pass (H0, H5, H2 long and two-storm, H3, H4 and H6 pass) |
| Overall | Not established | Clay only |

The one diagnosis round (C11) changes no outcome (§5).

**H2's tail screen in loam two-storm passes on its second condition only:** for the water passed on at the end of the first
storm and of the gap, e rises down the chain from 0.006 (unit 4) to 0.068 (unit 9), so units 7–9 show about three times the
difference of units 3–5; the screen passes because every e of units 3–9 is under 0.25 (§4). A difference does grow down the
chain for this reading, inside the marks.

What the passes say (§4 "what a Pass means"): for all four cases (loam and clay, long and two-storm; clay two-storm under the
amendment), the chain reproduces the F1 strip within the registered marks, with the tail screen, and every chain at F1 runs
inside its cost target; for clay the long-storm chain also passes the mesh and step screens. They say nothing about a converged strip reference, nor about the solver beyond the trial record (registered outcome
Fail; the totals reading not a clean pass).

## 2. What ran

| Step | Runs | Result | Process wall [s] |
|---|---|---|---|
| 1 Regression, V1–V7 | N1, N5, N6 at F1 by `case.py`; `verify_all.sh` | identical to the trial's archive (five arrays, every step column, 23 summary keys each); V1–V7 pass (227 tests) | 68; 474 |
| 2 T1 | `unitrun` with the trial's feed, loam and clay at F1 | identical to N1 and N5; H0 with the transfer: gaps 2.9e-10 and 1.4e-12 L/m, every source end matched (the check was added after Codex's read; rerun on the archived runs, `verify/t1_v2.json`) | 12; 29 |
| 3 T2 | the nine units of `B_loam_long` replayed, ParFlow-like PF(1, 1) | H1 passes; largest 0.12 of the criterion | 18 |
| 4 T3 | STRIP-9 ParFlow-like against `strip_loam_long` | H1 passes; largest 0.19 of the criterion (the outlet) | 24 |
| 5 | S3, C3 (clay long, F1) | both complete; H0, H5 pass; H2 passes | 1,540; 456 |
| 6 | S1, C1 (loam long) | as step 5 | 122; 90 |
| 7 | S2, C2 (loam two-storm); C4 (clay two-storm chain); **S4 held** | S2, C2 as step 5; C4 completes, H0 and H5 pass | 182; 129; 866 |
| 8 | C5–C8 (chains at F0 and F2, long) | all complete; H0, H5 pass | 24; 450; 122; 1,802 |
| 9 | C9, C10 (chains at F1, half the largest step) | both complete; H0, H5 pass | 130; 492 |
| 10 | C1–C4 cost runs, each alone, three times | all complete; H0, H5 pass | T9 |
| S4 | the clay two-storm strip, alone, cap 7,200 s (Arik) | completes; H0, H5 pass; H2 against C4 passes | 3,420 |
| C11 | the loam long chain at F3, alone, cap 3,300 s (the diagnosis round) | **capped** in unit 9 (at t = 0.294 d); units 1–8 complete | 3,301 |

- **Order** (the reviewer's logged deviation from §2.5, declared before these runs and with no result of theirs seen): S4 is
  held because §6 rule 3 sends a run expected over 1 h to Arik first (S3 took 1,540 s; the trial's clay two-storm runs took
  2.1 to 2.5 times their long-storm runs, so S4 was expected at about 3,200–3,900 s). Steps 6, 7 without S4, 8, 9 and 10
  ran in the registered order; S4 runs last, alone, on Arik's answer.
- **Budget:** 18,274 s of the 25,200 s of the amendment (T1 in Appendix A). Before S4, 11,554 s of the registered 18,000 s
  had been used. **The amendment's two parts depend on each other:** the driver reserves a run's cap before it launches, and
  11,554 + 7,200 = 18,754 s > 18,000 s, so S4 under the raised cap could not have launched on the registered budget. Under the
  registered cap (11,554 + 3,300 = 14,854 s) it could have launched, and would have been capped. No launch was refused.
- **Verification** passed before any read run (H1, H0 for each run and unit; the reviewer checked the files).

## 3. H0 and H5

Every read run that completed passes H0 (T3): strip domains within 3.7e-5 L/m of 2,700; strip unit regions within 1.2e-5 and
strip fills within 6.9e-7; chain unit balances within 1.1e-5 and chain fills within 6.1e-6; every transfer matched at every source step
end, the largest gap 1.4e-9 L/m; chain balances within 2.7e-8 of the rain. Every read run of the registered matrix completes (S4 under Arik's cap; under the registered cap S4 would not have, §1), and
the smallest step after a failed attempt over them is 2.9e-6 d (C4), against the 1e-7 d line (T2). **Seen before the read runs
(§9.10, a deviation):** the loam long strip and chain at F1 were run whole as smoke runs before §9 was accepted; their completion
(H5) was seen by the builder and the reviewer before the read runs. C11, the diagnosis round, did not complete (its cap); it is
not a registered run and gates nothing.

## 4. H2: chain against strip (T4, T5)

All four cases pass: every gated reading of every unit and of the end is within its mark, and every observable passes the
tail screen.

| Case | Largest e (observable, unit) | Tail screen: max e over units 7–9 / max e over units 3–5 |
|---|---|---|
| Clay long | 0.19 (gross X out at the storm's end, u1) | at most 0.62 (passed on, storm's end), except S_f max and t95 (1.0, both e near zero); all pass by the first condition |
| Loam long | 0.83 (passed on, u1) | at most 0.47, except ψ_b max (0.84) and S_f max and t95 (1.0, both e near zero); all pass by the first condition |
| Loam two-storm | 0.91 (passed on at the second storm's end, u1) | at most 0.86, except S_f max and t95 (1.0, both e near zero) and the water passed on at the first storm's end and at the gap's end (3.2 and 3.1), which pass by the second condition only (every e of units 3–9 at most 0.25: see below) |
| Clay two-storm | 0.278 (passed on at the second storm's end and the event's end, u1) | 18 observables pass by the first condition; C + I at the first storm's end passes by the second only (0.003 against 0.001, both near zero) |

In loam two-storm, the chain's water passed on at the end of the first storm and of the gap departs from the strip's more
downslope than in mid-chain (e rises from 0.006 at unit 4 to 0.068 at unit 9 at the first storm's end, and to 0.064 at the gap's end; every value under 0.07 of its mark). The screen passes because every e of units 3–9 is under 0.25; it bounds the
amplification over nine units and is no evidence about longer chains (§4).

As predicted (§1), unit 1 carries the largest differences. The strip has a flow that a closed first unit of a chain cannot have
(T6): its subsurface carries water from unit 2 back into unit 1 across x = 1 m, net 1.78 L/m in clay long, 3.56 in loam
long and 4.29 in loam two-storm by the event's end; across the other planes the net subsurface flow is 0.03 to 0.12 (clay
long), 0.04 to 0.17 (loam long) and 0.06 to 0.28 L/m (loam two-storm), all toward −x. This fits unit 1 carrying the largest differences; no cause is claimed. In loam the passed-on water of unit 1
uses 0.83 to 0.91 of its mark, so loam's H2 pass has less room than clay's.

## 5. H3 and H4 (T7, T8)

- **H4** passes in both soils: the largest e is 0.114 (loam, u1 t95) and 0.011 (clay), against 0.25.
- **H3** passes in clay (all 105 readings; the largest |F2 − F1| is 0.30 of its mark, u2 t95) and **fails in loam on 23 of 105**.
  Every loam reading has |F2 − F1| within its mark; the failures are all on the second condition (the change grows, and is
  over a quarter of the mark): the water passed on by units 1–9 at both reading times, and the outlet's outflow at both times
  with t10, t50 and t90. Facts, without a conclusion drawn here:
  - Unit 1 passes on 56.81, 57.18, 57.57 L/m at F0, F1, F2 (changes +0.373, +0.387); unit 9, the outlet, 372.11, 373.26,
    375.41 (+1.149, +2.157; a quarter of the mark is 1.877).
  - The growth is in every unit, not unit 1 alone: each fed unit (2–9) adds 0.094 to 0.109 L/m more water at F1 than at F0,
    and 0.208 to 0.225 L/m more at F2 than at F1 (the reviewer's note, checked against the files).
  - Unit 1 is the trial's loam unfed unit (N2); its passed-on water equals N2's Q, which at F3 in the trial is 57.73 (a change of
    +0.16 from F2). The three-level screen does not see F3.
- **C11, the one diagnosis round** (§6 rule 4, named by the reviewer, approved by Arik 2026-12-19; T10): the loam long chain at
  F3, read only for whether |F3 − F2| is smaller than |F2 − F1| on the 23 failed readings. It reached its 55 min cap in unit 9
  (at t = 0.294 d), so 16 of the 23 can be read: the water passed on by units 1–8 at both times. **All 16 shrink**: |F3 − F2|
  is 0.42 to 0.50 of |F2 − F1| (unit 1: +0.373, +0.387, then +0.163, and its F3 value, 57.733 L/m, equals the trial's N2 at F3;
  unit 8: +1.05, +1.93, then +0.97). The other 7 (unit 9's water passed on at both times, the outlet's at both times, and t10,
  t50, t90) were not reached. It changes no outcome.

## 6. H6 and the cost (T9, T2)

Median process wall time of a whole nine-unit chain at F1, each run alone: loam long 87 s, loam two-storm 126 s, clay long
438 s, clay two-storm 853 s, against 600 s and 1,200 s: all pass. **Seen before the read runs (§9.10, a deviation):** the
smoke runs of the loam long strip and chain at F1 (121 s and 91 s) were seen by the builder and the reviewer before the read
runs. The strips at F1 took 122 s (loam long), 182 s (loam
two-storm), 1,540 s (clay long, sharing the machine with C3 for its first 456 s) and 3,420 s (clay two-storm, alone). These are the working targets
of the registration; they are not derived from the 36 h budget and show no advantage over the strip by themselves.

In clay the strips needed the fallback far more than the chains: S3 had 409 failed attempts (394 at the fallback's iteration
limit) and 412 fallback uses, S4 931 failed attempts (901 at the fallback's limit) and 940 uses; C3's nine units had 15 to 67
failed attempts each. The share of landing steps of units 2–9 (T2) is
0.13 to 0.33 in loam long, 0.18 to 0.47 in loam two-storm, 0.59 to 0.86 in clay long and 0.55 to 0.91 in clay two-storm: a
minority of the steps in loam, most of them in clay. A landing step neither grows nor shrinks the proposed step (§9.1), so the
iteration-count shrink of the step control acts less often in the fed units than in the trial, most of all in clay.

## 7. Deviations, lapses and gaps

- **§3's reporting is not complete:** the strips' bin 6 is missing (below). Every other value §3 lists is in Appendix A (T2, T5,
  T6, T11, T12).
- **The readers after Codex's read of draft 2** (2026-12-19): the gate code took its comparison lists from the fields present, so
  a missing comparator t95 or outlet, a null S_f max on both sides or an unreached t90 on both sides would have passed, and the
  readers' H5 ignored the cap's flag. `chain_gates.py` now takes the lists from the registration (§3: every reading time of the
  case) and fails a missing, null or unreached required reading (t95's "not reached" stays a value), and H5 fails a capped run
  (6f81887, with tests for each case). T1's H0 lacked its transfer check (c2b5784; the T1 comparison rerun on the archived runs).
  Every reader was rerun to a `_v2` file; the 7,526 values the two forms share are identical, and no reading exists in one form
  only (`compare_readers_v1_v2.json`). No result changes.
- **After Codex's second read** (2026-12-19): `chain_read.py` read an absent t95 in a unit's summary as "not reached"; now an
  absent field is a missing reading, which fails, and only an explicit null is "not reached" (ea2c05a, tested through the
  raw-summary reader); the gate code's docstring said two unreached crossing times agree, which the code did not do (430b308).
  Every reader was rerun to a `_v3` file: identical to `_v2` in all 7,526 values and in C11's reading
  (`compare_readers_v2_v3.json`); every real summary carries t95, so nothing moved. T12 now gives only the comparisons a gate
  makes (H3's F0 and F1 chains against F2's final, H4's half-step chain against F1's final). **A slip in that edit:** the third
  form of the table generator matched "C10" as "C1" and labelled C10's row as an H3 comparison (`record_tables_v3.md`, kept as
  written); the fourth form compares whole run names, and `record_tables_v4.md`, Appendix A, differs from v3 in that row only.
- **The readers' earlier forms** were edited in place in the build session's scratchpad. They are rebuilt from the session's
  transcript and kept in `~/parflow-runs/unit2d_chain/reading_earlier_forms/`. The first forms of `read_c11.py` and
  `compare_chain_versions.py` and the first and second forms of `chain_record_tables.py` reproduce their outputs exactly when
  rerun (`read_c11.json`, `compare_readers_v1_v2.json`, `record_tables.md`, `record_tables_v2.md`). The first forms of
  `read_pair.py` and `read_chains.py` call the gate code as it was before 6f81887 and cannot be rerun on it; each differs from
  the committed form exactly by the edits listed above. `tests/test_reading_chain.py` was written after the readers.

- **Two smoke runs were whole read cases** (loam long at F1, strip and chain) run before the reviewer accepted §9; their
  completion and wall times (121 s and 91 s) bear on H5 and H6 and were seen by both before the read runs (§9.10).
- **The order of steps 7–10 and S4** (the reviewer's ruling, §2 above).
- **A gap in the strip meters:** the registration lists bin 6 per unit among the reported values; `StripMeters` does not meter
  the bins, so bin 6 is reported for the chains only (T5), and the agreement of chain and strip on bin 6 is therefore not
  shown. No gate is touched. It cannot be rebuilt from the strip's files (the bins need every step's surface exchange per
  column); by the reviewer's decision there is no rerun. Found while drafting this record.
- The `--skip` option was added to the driver between steps 5 and 6, with its test, committed with nothing running (59bcb77).
- **Arik's raise, 2026-12-19** ("Raise the budget", his answer to the reviewer's question: S4 alone with a 2 h cap; C11, the
  loam long chain at F3, once with a 55 min cap; the run budget 5 h → 7 h). Deviations from the registration: S4's cap is
  7,200 s instead of 55 min (§6 rule 3 sent it to Arik); the read and verification budget is 25,200 s instead of 18,000 s (§7);
  S4 runs after step 10 and C11 after S4 (the reviewer's order). C11 is the one diagnosis round of §6 rule 4, named by the
  reviewer before it ran; it is read only for whether |F3 − F2| < |F2 − F1| on H3's 23 failed loam readings, and changes no
  outcome. The driver gained steps S4 and C11 and the 7 h budget (a3145a6; only the driver and its test change).
- **S4 ran over the registered cap:** 3,420 s against 3,300 s. Without Arik's raise it would have been capped and clay would
  read Incomplete; the record states both readings (§1).
- **C11 reached its cap** in unit 9 (3,301 s); its reading covers units 1–8 (§5). Its reader (`read_c11.py`) first assumed nine
  completed units and stopped before writing anything; it was changed to mark a unit that did not complete as not reached, and
  a dead line left by that edit was removed and the reader rerun to a new file, identical (`read_c11.json`, `read_c11_v2.json`).

## 8. What this test cannot show

Registration §5 stands: a level subsurface, 2-D, one state, nine units, one spacing; both sides of H2 are the same code at the
same level; the strip is neither mesh- nor step-checked; H3 and H4 screen the chain for the long storms only; the split is
reported and not gated; a pass in loam would largely have been expected from the cascade record.

## Appendix A. Tables (generated by `reading_chain/chain_record_tables.py` in its committed form, `record_tables_v4.md`; not edited)

### T1. The ledger: every verification and read run (process wall time, cap)


| Run | Outcome | Wall [s] | Cap [s] | Capped |
|---|---|---|---|---|
| R_N1_loam_unit_long_fed_F1 | completed | 11.2 | 1800 | False |
| R_N5_clay_unit_long_fed_F1 | completed | 29.1 | 1800 | False |
| R_N6_clay_unit_long_unfed_F1 | completed | 28.1 | 1800 | False |
| T1_loam_F1 | completed | 12.0 | 1800 | False |
| T1_clay_F1 | completed | 29.2 | 1800 | False |
| T2_replay_B_loam_long | replay done to unit 9 | 18.3 | 3300 | False |
| T3_strip_PF1x1_loam_long | completed | 24.4 | 3300 | False |
| V1_V7 | see verify4-like log | 474.2 | 1800 | False |
| C3_chain_clay_long_F1 | completed | 456.1 | 3300 | False |
| S3_strip_clay_long_F1 | completed | 1539.9 | 3300 | False |
| C1_chain_loam_long_F1 | completed | 89.6 | 3300 | False |
| S1_strip_loam_long_F1 | completed | 122.0 | 3300 | False |
| C2_chain_loam_two_F1 | completed | 129.1 | 3300 | False |
| S2_strip_loam_two_F1 | completed | 182.1 | 3300 | False |
| C4_chain_clay_two_F1 | completed | 865.7 | 3300 | False |
| C5_chain_loam_long_F0 | completed | 23.9 | 3300 | False |
| C7_chain_clay_long_F0 | completed | 121.8 | 3300 | False |
| C6_chain_loam_long_F2 | completed | 450.4 | 3300 | False |
| C8_chain_clay_long_F2 | completed | 1801.8 | 3300 | False |
| C9_chain_loam_long_F1_dt0.5 | completed | 129.5 | 3300 | False |
| C10_chain_clay_long_F1_dt0.5 | completed | 492.3 | 3300 | False |
| C1_chain_loam_long_F1_cost1 | completed | 86.8 | 3300 | False |
| C1_chain_loam_long_F1_cost2 | completed | 87.0 | 3300 | False |
| C1_chain_loam_long_F1_cost3 | completed | 86.8 | 3300 | False |
| C2_chain_loam_two_F1_cost1 | completed | 126.0 | 3300 | False |
| C2_chain_loam_two_F1_cost2 | completed | 125.4 | 3300 | False |
| C2_chain_loam_two_F1_cost3 | completed | 125.8 | 3300 | False |
| C3_chain_clay_long_F1_cost1 | completed | 436.1 | 3300 | False |
| C3_chain_clay_long_F1_cost2 | completed | 441.2 | 3300 | False |
| C3_chain_clay_long_F1_cost3 | completed | 437.6 | 3300 | False |
| C4_chain_clay_two_F1_cost1 | completed | 853.3 | 3300 | False |
| C4_chain_clay_two_F1_cost2 | completed | 865.3 | 3300 | False |
| C4_chain_clay_two_F1_cost3 | completed | 851.9 | 3300 | False |
| S4_strip_clay_two_F1 | completed | 3419.6 | 7200 | False |
| C11_chain_loam_long_F3 | capped | 3300.5 | 3300 | True |


Sum of process wall times: 18274 s of the 25,200 s of Arik's amendment of 2026-12-19 (the registration's 18,000 s); 11554 s before S4.


### T2. Every verification run, every unit of every chain, and every strip: steps, failed attempts by reason, fallback uses, the smallest step after a failed attempt, the share of landing steps, the wall time and its shares (assembly / projection / linear / meters / other, s)


| Run | Unit | Outcome | Steps | Failed by reason | Fallback | Smallest after fail [d] | Landing share | Wall [s] | Shares [s] |
|---|---|---|---|---|---|---|---|---|---|
| verify/regression/N1_loam_unit_long_fed_F1 | unit | completed | 475 | iterations 7 | 0 | 9.19e-06 | 0.00 | 10.9 | 4 / 1 / 5 / 0 / 0 |
| verify/regression/N5_clay_unit_long_fed_F1 | unit | completed | 960 | iterations 6, ptc iterations 6 | 9 | 8.09e-06 | 0.00 | 28.8 | 10 / 2 / 16 / 1 / 0 |
| verify/regression/N6_clay_unit_long_unfed_F1 | unit | completed | 839 | iterations 5, ptc iterations 10 | 16 | 1.40e-05 | 0.00 | 27.8 | 9 / 2 / 15 / 1 / 0 |
| verify/t1/T1_clay_F1 | unit | completed | 960 | iterations 6, ptc iterations 6 | 9 | 8.09e-06 | 0.00 | 28.9 | 10 / 2 / 16 / 1 / 0 |
| verify/t1/T1_loam_F1 | unit | completed | 475 | iterations 7 | 0 | 9.19e-06 | 0.00 | 11.7 | 4 / 1 / 6 / 0 / 0 |
| verify/t2/u1 | unit | completed | 383 | – | 0 | – | 0.01 | 1.6 | 1 / 0 / 0 / 0 / 0 |
| verify/t2/u2 | unit | completed | 404 | iterations 2 | 0 | 6.25e-04 | 0.07 | 1.8 | 1 / 0 / 1 / 0 / 0 |
| verify/t2/u3 | unit | completed | 397 | – | 0 | – | 0.07 | 1.8 | 1 / 0 / 1 / 0 / 0 |
| verify/t2/u4 | unit | completed | 395 | – | 1 | – | 0.06 | 1.8 | 1 / 0 / 1 / 0 / 0 |
| verify/t2/u5 | unit | completed | 400 | – | 0 | – | 0.07 | 1.8 | 1 / 0 / 1 / 0 / 0 |
| verify/t2/u6 | unit | completed | 409 | iterations 3 | 2 | 3.12e-04 | 0.07 | 2.0 | 1 / 0 / 1 / 0 / 0 |
| verify/t2/u7 | unit | completed | 404 | iterations 2 | 1 | 6.25e-04 | 0.07 | 2.2 | 1 / 0 / 1 / 0 / 0 |
| verify/t2/u8 | unit | completed | 406 | iterations 3 | 1 | 3.12e-04 | 0.07 | 2.1 | 1 / 0 / 1 / 0 / 0 |
| verify/t2/u9 | unit | completed | 405 | iterations 3 | 0 | 3.12e-04 | 0.07 | 2.0 | 1 / 0 / 1 / 0 / 0 |
| verify/t3 | strip | completed | 452 | iterations 4 | 1 | 4.92e-04 | – | 24.1 | 9 / 0 / 14 / 1 / 0 |
| C10_chain_clay_long_F1_dt0.5 | u1 | completed | 999 | iterations 3, ptc iterations 4 | 11 | 2.07e-05 | 0.00 | 28.8 | 10 / 2 / 15 / 1 / 0 |
| C10_chain_clay_long_F1_dt0.5 | u2 | completed | 1340 | iterations 3, ptc iterations 28 | 36 | 1.06e-05 | 0.47 | 40.6 | 13 / 3 / 23 / 1 / 0 |
| C10_chain_clay_long_F1_dt0.5 | u3 | completed | 1627 | iterations 1, ptc iterations 64 | 72 | 4.23e-06 | 0.55 | 53.5 | 16 / 4 / 31 / 1 / 1 |
| C10_chain_clay_long_F1_dt0.5 | u4 | completed | 1978 | iterations 1, ptc iterations 59 | 65 | 4.01e-06 | 0.60 | 54.4 | 16 / 4 / 32 / 2 / 1 |
| C10_chain_clay_long_F1_dt0.5 | u5 | completed | 2294 | iterations 5, ptc iterations 78 | 85 | 4.20e-06 | 0.68 | 63.6 | 18 / 5 / 38 / 2 / 1 |
| C10_chain_clay_long_F1_dt0.5 | u6 | completed | 2499 | iterations 3, ptc iterations 46 | 53 | 5.03e-06 | 0.75 | 56.4 | 17 / 4 / 33 / 2 / 1 |
| C10_chain_clay_long_F1_dt0.5 | u7 | completed | 2759 | iterations 3, ptc iterations 66 | 70 | 4.36e-06 | 0.76 | 63.8 | 19 / 5 / 38 / 2 / 1 |
| C10_chain_clay_long_F1_dt0.5 | u8 | completed | 3014 | iterations 1, ptc iterations 60 | 66 | 3.85e-06 | 0.78 | 64.1 | 19 / 4 / 38 / 2 / 1 |
| C10_chain_clay_long_F1_dt0.5 | u9 | completed | 3251 | iterations 2, ptc iterations 61 | 65 | 3.90e-06 | 0.80 | 65.6 | 19 / 5 / 39 / 2 / 1 |
| C11_chain_loam_long_F3 | u1 | completed | 594 | iterations 2 | 3 | 3.06e-04 | 0.00 | 308.3 | 61 / 5 / 236 / 6 / 1 |
| C11_chain_loam_long_F3 | u2 | completed | 905 | iterations 2 | 2 | 1.74e-04 | 0.44 | 397.1 | 75 / 6 / 308 / 8 / 1 |
| C11_chain_loam_long_F3 | u3 | completed | 950 | iterations 1 | 2 | 4.29e-04 | 0.68 | 387.7 | 71 / 5 / 303 / 8 / 1 |
| C11_chain_loam_long_F3 | u4 | completed | 960 | – | 2 | – | 0.68 | 378.6 | 68 / 5 / 296 / 8 / 1 |
| C11_chain_loam_long_F3 | u5 | completed | 982 | iterations 4 | 1 | 9.37e-06 | 0.71 | 391.3 | 71 / 5 / 306 / 9 / 1 |
| C11_chain_loam_long_F3 | u6 | completed | 1009 | iterations 5 | 2 | 2.68e-05 | 0.68 | 408.0 | 76 / 6 / 317 / 9 / 1 |
| C11_chain_loam_long_F3 | u7 | completed | 1083 | iterations 1 | 2 | 3.92e-04 | 0.67 | 413.8 | 74 / 5 / 324 / 9 / 1 |
| C11_chain_loam_long_F3 | u8 | completed | 1128 | iterations 1 | 2 | 5.25e-05 | 0.73 | 425.4 | 76 / 5 / 334 / 10 / 1 |
| C11_chain_loam_long_F3 | u9 | not complete (the chain's cap) | – | – | – | – | – | – | – |
| C1_chain_loam_long_F1 | u1 | completed | 421 | iterations 1 | 1 | 1.25e-03 | 0.00 | 8.8 | 3 / 1 / 4 / 0 / 0 |
| C1_chain_loam_long_F1 | u2 | completed | 462 | iterations 2 | 1 | 6.25e-04 | 0.13 | 9.8 | 4 / 1 / 5 / 0 / 0 |
| C1_chain_loam_long_F1 | u3 | completed | 496 | iterations 4 | 1 | 5.25e-05 | 0.20 | 10.4 | 4 / 1 / 5 / 0 / 0 |
| C1_chain_loam_long_F1 | u4 | completed | 512 | iterations 2 | 2 | 1.97e-05 | 0.26 | 9.9 | 3 / 1 / 5 / 0 / 0 |
| C1_chain_loam_long_F1 | u5 | completed | 519 | – | 2 | – | 0.29 | 9.6 | 3 / 1 / 5 / 0 / 0 |
| C1_chain_loam_long_F1 | u6 | completed | 520 | – | 2 | – | 0.29 | 9.7 | 3 / 1 / 5 / 0 / 0 |
| C1_chain_loam_long_F1 | u7 | completed | 520 | – | 2 | – | 0.29 | 9.6 | 3 / 1 / 5 / 0 / 0 |
| C1_chain_loam_long_F1 | u8 | completed | 543 | iterations 3 | 1 | 6.92e-06 | 0.30 | 10.4 | 4 / 1 / 5 / 0 / 0 |
| C1_chain_loam_long_F1 | u9 | completed | 546 | – | 2 | – | 0.33 | 10.0 | 3 / 1 / 5 / 0 / 0 |
| C1_chain_loam_long_F1_cost1 | u1 | completed | 421 | iterations 1 | 1 | 1.25e-03 | 0.00 | 8.4 | 3 / 1 / 5 / 0 / 0 |
| C1_chain_loam_long_F1_cost1 | u2 | completed | 462 | iterations 2 | 1 | 6.25e-04 | 0.13 | 9.6 | 3 / 1 / 5 / 0 / 0 |
| C1_chain_loam_long_F1_cost1 | u3 | completed | 496 | iterations 4 | 1 | 5.25e-05 | 0.20 | 10.0 | 3 / 1 / 5 / 0 / 0 |
| C1_chain_loam_long_F1_cost1 | u4 | completed | 512 | iterations 2 | 2 | 1.97e-05 | 0.26 | 9.6 | 3 / 1 / 5 / 0 / 0 |
| C1_chain_loam_long_F1_cost1 | u5 | completed | 519 | – | 2 | – | 0.29 | 9.4 | 3 / 1 / 5 / 0 / 0 |
| C1_chain_loam_long_F1_cost1 | u6 | completed | 520 | – | 2 | – | 0.29 | 9.4 | 3 / 1 / 5 / 0 / 0 |
| C1_chain_loam_long_F1_cost1 | u7 | completed | 520 | – | 2 | – | 0.29 | 9.3 | 3 / 1 / 5 / 0 / 0 |
| C1_chain_loam_long_F1_cost1 | u8 | completed | 543 | iterations 3 | 1 | 6.92e-06 | 0.30 | 10.1 | 3 / 1 / 5 / 0 / 0 |
| C1_chain_loam_long_F1_cost1 | u9 | completed | 546 | – | 2 | – | 0.33 | 9.6 | 3 / 1 / 5 / 0 / 0 |
| C1_chain_loam_long_F1_cost2 | u1 | completed | 421 | iterations 1 | 1 | 1.25e-03 | 0.00 | 8.3 | 3 / 1 / 4 / 0 / 0 |
| C1_chain_loam_long_F1_cost2 | u2 | completed | 462 | iterations 2 | 1 | 6.25e-04 | 0.13 | 9.5 | 3 / 1 / 5 / 0 / 0 |
| C1_chain_loam_long_F1_cost2 | u3 | completed | 496 | iterations 4 | 1 | 5.25e-05 | 0.20 | 10.1 | 3 / 1 / 5 / 0 / 0 |
| C1_chain_loam_long_F1_cost2 | u4 | completed | 512 | iterations 2 | 2 | 1.97e-05 | 0.26 | 9.7 | 3 / 1 / 5 / 0 / 0 |
| C1_chain_loam_long_F1_cost2 | u5 | completed | 519 | – | 2 | – | 0.29 | 9.5 | 3 / 1 / 5 / 0 / 0 |
| C1_chain_loam_long_F1_cost2 | u6 | completed | 520 | – | 2 | – | 0.29 | 9.4 | 3 / 1 / 5 / 0 / 0 |
| C1_chain_loam_long_F1_cost2 | u7 | completed | 520 | – | 2 | – | 0.29 | 9.4 | 3 / 1 / 5 / 0 / 0 |
| C1_chain_loam_long_F1_cost2 | u8 | completed | 543 | iterations 3 | 1 | 6.92e-06 | 0.30 | 10.1 | 3 / 1 / 5 / 0 / 0 |
| C1_chain_loam_long_F1_cost2 | u9 | completed | 546 | – | 2 | – | 0.33 | 9.6 | 3 / 1 / 5 / 0 / 0 |
| C1_chain_loam_long_F1_cost3 | u1 | completed | 421 | iterations 1 | 1 | 1.25e-03 | 0.00 | 8.3 | 3 / 1 / 4 / 0 / 0 |
| C1_chain_loam_long_F1_cost3 | u2 | completed | 462 | iterations 2 | 1 | 6.25e-04 | 0.13 | 9.6 | 3 / 1 / 5 / 0 / 0 |
| C1_chain_loam_long_F1_cost3 | u3 | completed | 496 | iterations 4 | 1 | 5.25e-05 | 0.20 | 10.0 | 3 / 1 / 5 / 0 / 0 |
| C1_chain_loam_long_F1_cost3 | u4 | completed | 512 | iterations 2 | 2 | 1.97e-05 | 0.26 | 9.7 | 3 / 1 / 5 / 0 / 0 |
| C1_chain_loam_long_F1_cost3 | u5 | completed | 519 | – | 2 | – | 0.29 | 9.4 | 3 / 1 / 5 / 0 / 0 |
| C1_chain_loam_long_F1_cost3 | u6 | completed | 520 | – | 2 | – | 0.29 | 9.4 | 3 / 1 / 5 / 0 / 0 |
| C1_chain_loam_long_F1_cost3 | u7 | completed | 520 | – | 2 | – | 0.29 | 9.3 | 3 / 1 / 5 / 0 / 0 |
| C1_chain_loam_long_F1_cost3 | u8 | completed | 543 | iterations 3 | 1 | 6.92e-06 | 0.30 | 10.1 | 3 / 1 / 5 / 0 / 0 |
| C1_chain_loam_long_F1_cost3 | u9 | completed | 546 | – | 2 | – | 0.33 | 9.6 | 3 / 1 / 5 / 0 / 0 |
| C2_chain_loam_two_F1 | u1 | completed | 532 | iterations 2 | 1 | 1.25e-03 | 0.01 | 11.4 | 4 / 1 / 6 / 1 / 0 |
| C2_chain_loam_two_F1 | u2 | completed | 606 | iterations 8 | 0 | 7.54e-06 | 0.18 | 13.8 | 5 / 1 / 7 / 1 / 0 |
| C2_chain_loam_two_F1 | u3 | completed | 659 | iterations 8 | 3 | 5.36e-05 | 0.26 | 14.7 | 5 / 1 / 7 / 1 / 0 |
| C2_chain_loam_two_F1 | u4 | completed | 711 | iterations 6 | 2 | 1.31e-05 | 0.33 | 14.4 | 5 / 1 / 7 / 1 / 0 |
| C2_chain_loam_two_F1 | u5 | completed | 736 | iterations 1 | 3 | 1.53e-04 | 0.39 | 13.9 | 5 / 1 / 7 / 1 / 0 |
| C2_chain_loam_two_F1 | u6 | completed | 738 | – | 2 | – | 0.41 | 13.6 | 5 / 1 / 7 / 1 / 0 |
| C2_chain_loam_two_F1 | u7 | completed | 787 | iterations 5 | 3 | 1.48e-05 | 0.41 | 15.3 | 5 / 1 / 8 / 1 / 0 |
| C2_chain_loam_two_F1 | u8 | completed | 811 | iterations 2 | 4 | 1.44e-05 | 0.45 | 15.0 | 5 / 1 / 8 / 1 / 0 |
| C2_chain_loam_two_F1 | u9 | completed | 845 | iterations 3 | 4 | 1.66e-05 | 0.47 | 15.6 | 5 / 1 / 8 / 1 / 0 |
| C2_chain_loam_two_F1_cost1 | u1 | completed | 532 | iterations 2 | 1 | 1.25e-03 | 0.01 | 11.1 | 4 / 1 / 6 / 0 / 0 |
| C2_chain_loam_two_F1_cost1 | u2 | completed | 606 | iterations 8 | 0 | 7.54e-06 | 0.18 | 13.4 | 5 / 1 / 7 / 1 / 0 |
| C2_chain_loam_two_F1_cost1 | u3 | completed | 659 | iterations 8 | 3 | 5.36e-05 | 0.26 | 14.5 | 5 / 1 / 7 / 1 / 0 |
| C2_chain_loam_two_F1_cost1 | u4 | completed | 711 | iterations 6 | 2 | 1.31e-05 | 0.33 | 14.2 | 5 / 1 / 7 / 1 / 0 |
| C2_chain_loam_two_F1_cost1 | u5 | completed | 736 | iterations 1 | 3 | 1.53e-04 | 0.39 | 13.5 | 4 / 1 / 7 / 1 / 0 |
| C2_chain_loam_two_F1_cost1 | u6 | completed | 738 | – | 2 | – | 0.41 | 13.2 | 4 / 1 / 7 / 1 / 0 |
| C2_chain_loam_two_F1_cost1 | u7 | completed | 787 | iterations 5 | 3 | 1.48e-05 | 0.41 | 14.8 | 5 / 1 / 8 / 1 / 0 |
| C2_chain_loam_two_F1_cost1 | u8 | completed | 811 | iterations 2 | 4 | 1.44e-05 | 0.45 | 14.7 | 5 / 1 / 8 / 1 / 0 |
| C2_chain_loam_two_F1_cost1 | u9 | completed | 845 | iterations 3 | 4 | 1.66e-05 | 0.47 | 15.1 | 5 / 1 / 8 / 1 / 0 |
| C2_chain_loam_two_F1_cost2 | u1 | completed | 532 | iterations 2 | 1 | 1.25e-03 | 0.01 | 11.0 | 4 / 1 / 6 / 0 / 0 |
| C2_chain_loam_two_F1_cost2 | u2 | completed | 606 | iterations 8 | 0 | 7.54e-06 | 0.18 | 13.3 | 5 / 1 / 7 / 1 / 0 |
| C2_chain_loam_two_F1_cost2 | u3 | completed | 659 | iterations 8 | 3 | 5.36e-05 | 0.26 | 14.4 | 5 / 1 / 7 / 1 / 0 |
| C2_chain_loam_two_F1_cost2 | u4 | completed | 711 | iterations 6 | 2 | 1.31e-05 | 0.33 | 14.1 | 5 / 1 / 7 / 1 / 0 |
| C2_chain_loam_two_F1_cost2 | u5 | completed | 736 | iterations 1 | 3 | 1.53e-04 | 0.39 | 13.5 | 4 / 1 / 7 / 1 / 0 |
| C2_chain_loam_two_F1_cost2 | u6 | completed | 738 | – | 2 | – | 0.41 | 13.3 | 4 / 1 / 7 / 1 / 0 |
| C2_chain_loam_two_F1_cost2 | u7 | completed | 787 | iterations 5 | 3 | 1.48e-05 | 0.41 | 14.8 | 5 / 1 / 8 / 1 / 0 |
| C2_chain_loam_two_F1_cost2 | u8 | completed | 811 | iterations 2 | 4 | 1.44e-05 | 0.45 | 14.5 | 5 / 1 / 8 / 1 / 0 |
| C2_chain_loam_two_F1_cost2 | u9 | completed | 845 | iterations 3 | 4 | 1.66e-05 | 0.47 | 15.0 | 5 / 1 / 8 / 1 / 0 |
| C2_chain_loam_two_F1_cost3 | u1 | completed | 532 | iterations 2 | 1 | 1.25e-03 | 0.01 | 11.0 | 4 / 1 / 6 / 0 / 0 |
| C2_chain_loam_two_F1_cost3 | u2 | completed | 606 | iterations 8 | 0 | 7.54e-06 | 0.18 | 13.3 | 5 / 1 / 7 / 1 / 0 |
| C2_chain_loam_two_F1_cost3 | u3 | completed | 659 | iterations 8 | 3 | 5.36e-05 | 0.26 | 14.5 | 5 / 1 / 7 / 1 / 0 |
| C2_chain_loam_two_F1_cost3 | u4 | completed | 711 | iterations 6 | 2 | 1.31e-05 | 0.33 | 14.1 | 5 / 1 / 7 / 1 / 0 |
| C2_chain_loam_two_F1_cost3 | u5 | completed | 736 | iterations 1 | 3 | 1.53e-04 | 0.39 | 13.6 | 4 / 1 / 7 / 1 / 0 |
| C2_chain_loam_two_F1_cost3 | u6 | completed | 738 | – | 2 | – | 0.41 | 13.4 | 4 / 1 / 7 / 1 / 0 |
| C2_chain_loam_two_F1_cost3 | u7 | completed | 787 | iterations 5 | 3 | 1.48e-05 | 0.41 | 14.9 | 5 / 1 / 8 / 1 / 0 |
| C2_chain_loam_two_F1_cost3 | u8 | completed | 811 | iterations 2 | 4 | 1.44e-05 | 0.45 | 14.6 | 5 / 1 / 8 / 1 / 0 |
| C2_chain_loam_two_F1_cost3 | u9 | completed | 845 | iterations 3 | 4 | 1.66e-05 | 0.47 | 15.0 | 5 / 1 / 8 / 1 / 0 |
| C3_chain_clay_long_F1 | u1 | completed | 839 | iterations 5, ptc iterations 10 | 16 | 1.40e-05 | 0.00 | 28.8 | 10 / 2 / 15 / 1 / 0 |
| C3_chain_clay_long_F1 | u2 | completed | 1292 | iterations 5, ptc iterations 25 | 31 | 1.12e-05 | 0.59 | 40.4 | 13 / 3 / 22 / 1 / 0 |
| C3_chain_clay_long_F1 | u3 | completed | 1628 | iterations 2, ptc iterations 32 | 38 | 5.01e-06 | 0.72 | 45.8 | 15 / 4 / 26 / 1 / 1 |
| C3_chain_clay_long_F1 | u4 | completed | 1804 | iterations 2, ptc iterations 28 | 33 | 5.00e-06 | 0.83 | 44.5 | 14 / 3 / 25 / 1 / 0 |
| C3_chain_clay_long_F1 | u5 | completed | 2061 | iterations 1, ptc iterations 62 | 70 | 5.08e-06 | 0.81 | 56.6 | 17 / 4 / 33 / 2 / 1 |
| C3_chain_clay_long_F1 | u6 | completed | 2271 | ptc iterations 39 | 46 | 4.19e-06 | 0.85 | 52.5 | 16 / 4 / 30 / 2 / 1 |
| C3_chain_clay_long_F1 | u7 | completed | 2479 | ptc iterations 51 | 56 | 4.20e-06 | 0.85 | 56.7 | 17 / 4 / 33 / 2 / 1 |
| C3_chain_clay_long_F1 | u8 | completed | 2737 | ptc iterations 67 | 72 | 3.87e-06 | 0.85 | 63.4 | 19 / 5 / 37 / 2 / 1 |
| C3_chain_clay_long_F1 | u9 | completed | 2995 | iterations 3, ptc iterations 63 | 68 | 4.90e-06 | 0.86 | 65.8 | 20 / 5 / 38 / 2 / 1 |
| C3_chain_clay_long_F1_cost1 | u1 | completed | 839 | iterations 5, ptc iterations 10 | 16 | 1.40e-05 | 0.00 | 26.6 | 9 / 2 / 15 / 1 / 0 |
| C3_chain_clay_long_F1_cost1 | u2 | completed | 1292 | iterations 5, ptc iterations 25 | 31 | 1.12e-05 | 0.59 | 37.5 | 11 / 3 / 22 / 1 / 0 |
| C3_chain_clay_long_F1_cost1 | u3 | completed | 1628 | iterations 2, ptc iterations 32 | 38 | 5.01e-06 | 0.72 | 42.4 | 13 / 3 / 25 / 1 / 0 |
| C3_chain_clay_long_F1_cost1 | u4 | completed | 1804 | iterations 2, ptc iterations 28 | 33 | 5.00e-06 | 0.83 | 43.3 | 13 / 3 / 26 / 1 / 0 |
| C3_chain_clay_long_F1_cost1 | u5 | completed | 2061 | iterations 1, ptc iterations 62 | 70 | 5.08e-06 | 0.81 | 54.9 | 16 / 4 / 33 / 1 / 0 |
| C3_chain_clay_long_F1_cost1 | u6 | completed | 2271 | ptc iterations 39 | 46 | 4.19e-06 | 0.85 | 50.7 | 15 / 4 / 30 / 2 / 0 |
| C3_chain_clay_long_F1_cost1 | u7 | completed | 2479 | ptc iterations 51 | 56 | 4.20e-06 | 0.85 | 54.8 | 16 / 4 / 33 / 2 / 1 |
| C3_chain_clay_long_F1_cost1 | u8 | completed | 2737 | ptc iterations 67 | 72 | 3.87e-06 | 0.85 | 61.2 | 17 / 4 / 37 / 2 / 1 |
| C3_chain_clay_long_F1_cost1 | u9 | completed | 2995 | iterations 3, ptc iterations 63 | 68 | 4.90e-06 | 0.86 | 62.9 | 18 / 4 / 38 / 2 / 1 |
| C3_chain_clay_long_F1_cost2 | u1 | completed | 839 | iterations 5, ptc iterations 10 | 16 | 1.40e-05 | 0.00 | 26.8 | 9 / 2 / 15 / 1 / 0 |
| C3_chain_clay_long_F1_cost2 | u2 | completed | 1292 | iterations 5, ptc iterations 25 | 31 | 1.12e-05 | 0.59 | 37.5 | 11 / 3 / 22 / 1 / 0 |
| C3_chain_clay_long_F1_cost2 | u3 | completed | 1628 | iterations 2, ptc iterations 32 | 38 | 5.01e-06 | 0.72 | 42.4 | 13 / 3 / 25 / 1 / 0 |
| C3_chain_clay_long_F1_cost2 | u4 | completed | 1804 | iterations 2, ptc iterations 28 | 33 | 5.00e-06 | 0.83 | 43.1 | 13 / 3 / 26 / 1 / 0 |
| C3_chain_clay_long_F1_cost2 | u5 | completed | 2061 | iterations 1, ptc iterations 62 | 70 | 5.08e-06 | 0.81 | 55.0 | 16 / 4 / 33 / 1 / 1 |
| C3_chain_clay_long_F1_cost2 | u6 | completed | 2271 | ptc iterations 39 | 46 | 4.19e-06 | 0.85 | 51.4 | 15 / 4 / 30 / 2 / 1 |
| C3_chain_clay_long_F1_cost2 | u7 | completed | 2479 | ptc iterations 51 | 56 | 4.20e-06 | 0.85 | 55.9 | 16 / 4 / 33 / 2 / 1 |
| C3_chain_clay_long_F1_cost2 | u8 | completed | 2737 | ptc iterations 67 | 72 | 3.87e-06 | 0.85 | 62.5 | 18 / 4 / 37 / 2 / 1 |
| C3_chain_clay_long_F1_cost2 | u9 | completed | 2995 | iterations 3, ptc iterations 63 | 68 | 4.90e-06 | 0.86 | 64.9 | 19 / 5 / 38 / 2 / 1 |
| C3_chain_clay_long_F1_cost3 | u1 | completed | 839 | iterations 5, ptc iterations 10 | 16 | 1.40e-05 | 0.00 | 27.1 | 9 / 2 / 15 / 1 / 0 |
| C3_chain_clay_long_F1_cost3 | u2 | completed | 1292 | iterations 5, ptc iterations 25 | 31 | 1.12e-05 | 0.59 | 37.5 | 12 / 3 / 22 / 1 / 0 |
| C3_chain_clay_long_F1_cost3 | u3 | completed | 1628 | iterations 2, ptc iterations 32 | 38 | 5.01e-06 | 0.72 | 42.6 | 13 / 3 / 25 / 1 / 0 |
| C3_chain_clay_long_F1_cost3 | u4 | completed | 1804 | iterations 2, ptc iterations 28 | 33 | 5.00e-06 | 0.83 | 43.3 | 13 / 3 / 26 / 1 / 0 |
| C3_chain_clay_long_F1_cost3 | u5 | completed | 2061 | iterations 1, ptc iterations 62 | 70 | 5.08e-06 | 0.81 | 55.4 | 16 / 4 / 33 / 2 / 0 |
| C3_chain_clay_long_F1_cost3 | u6 | completed | 2271 | ptc iterations 39 | 46 | 4.19e-06 | 0.85 | 50.8 | 15 / 4 / 30 / 2 / 0 |
| C3_chain_clay_long_F1_cost3 | u7 | completed | 2479 | ptc iterations 51 | 56 | 4.20e-06 | 0.85 | 55.1 | 16 / 4 / 33 / 2 / 1 |
| C3_chain_clay_long_F1_cost3 | u8 | completed | 2737 | ptc iterations 67 | 72 | 3.87e-06 | 0.85 | 61.0 | 17 / 4 / 37 / 2 / 1 |
| C3_chain_clay_long_F1_cost3 | u9 | completed | 2995 | iterations 3, ptc iterations 63 | 68 | 4.90e-06 | 0.86 | 63.2 | 18 / 4 / 38 / 2 / 1 |
| C4_chain_clay_two_F1 | u1 | completed | 1313 | iterations 20, ptc iterations 35 | 53 | 5.38e-06 | 0.00 | 52.2 | 18 / 4 / 28 / 1 / 0 |
| C4_chain_clay_two_F1 | u2 | completed | 2190 | iterations 12, ptc iterations 114 | 134 | 4.54e-06 | 0.55 | 82.2 | 24 / 6 / 49 / 2 / 1 |
| C4_chain_clay_two_F1 | u3 | completed | 2935 | iterations 11, ptc iterations 130 | 145 | 3.65e-06 | 0.69 | 93.1 | 27 / 7 / 56 / 2 / 1 |
| C4_chain_clay_two_F1 | u4 | completed | 3504 | iterations 5, ptc iterations 147 | 165 | 3.49e-06 | 0.79 | 103.6 | 30 / 8 / 62 / 3 / 1 |
| C4_chain_clay_two_F1 | u5 | completed | 4013 | iterations 2, ptc iterations 129 | 142 | 3.72e-06 | 0.83 | 101.2 | 29 / 7 / 61 / 3 / 1 |
| C4_chain_clay_two_F1 | u6 | completed | 4519 | iterations 8, ptc iterations 120 | 135 | 3.70e-06 | 0.85 | 104.6 | 31 / 8 / 62 / 3 / 1 |
| C4_chain_clay_two_F1 | u7 | completed | 5006 | iterations 3, ptc iterations 111 | 125 | 3.57e-06 | 0.87 | 106.2 | 31 / 7 / 63 / 4 / 1 |
| C4_chain_clay_two_F1 | u8 | completed | 5509 | iterations 3, ptc iterations 114 | 125 | 3.32e-06 | 0.88 | 110.9 | 32 / 8 / 66 / 4 / 1 |
| C4_chain_clay_two_F1 | u9 | completed | 5915 | iterations 3, ptc iterations 95 | 111 | 2.91e-06 | 0.91 | 110.1 | 33 / 8 / 64 / 4 / 1 |
| C4_chain_clay_two_F1_cost1 | u1 | completed | 1313 | iterations 20, ptc iterations 35 | 53 | 5.38e-06 | 0.00 | 50.3 | 16 / 4 / 29 / 1 / 0 |
| C4_chain_clay_two_F1_cost1 | u2 | completed | 2190 | iterations 12, ptc iterations 114 | 134 | 4.54e-06 | 0.55 | 80.6 | 24 / 6 / 48 / 2 / 1 |
| C4_chain_clay_two_F1_cost1 | u3 | completed | 2935 | iterations 11, ptc iterations 130 | 145 | 3.65e-06 | 0.69 | 91.9 | 27 / 7 / 55 / 2 / 1 |
| C4_chain_clay_two_F1_cost1 | u4 | completed | 3504 | iterations 5, ptc iterations 147 | 165 | 3.49e-06 | 0.79 | 102.1 | 30 / 7 / 61 / 3 / 1 |
| C4_chain_clay_two_F1_cost1 | u5 | completed | 4013 | iterations 2, ptc iterations 129 | 142 | 3.72e-06 | 0.83 | 100.0 | 29 / 7 / 60 / 3 / 1 |
| C4_chain_clay_two_F1_cost1 | u6 | completed | 4519 | iterations 8, ptc iterations 120 | 135 | 3.70e-06 | 0.85 | 103.2 | 30 / 7 / 61 / 3 / 1 |
| C4_chain_clay_two_F1_cost1 | u7 | completed | 5006 | iterations 3, ptc iterations 111 | 125 | 3.57e-06 | 0.87 | 104.8 | 31 / 7 / 62 / 4 / 1 |
| C4_chain_clay_two_F1_cost1 | u8 | completed | 5509 | iterations 3, ptc iterations 114 | 125 | 3.32e-06 | 0.88 | 109.7 | 32 / 8 / 65 / 4 / 1 |
| C4_chain_clay_two_F1_cost1 | u9 | completed | 5915 | iterations 3, ptc iterations 95 | 111 | 2.91e-06 | 0.91 | 108.9 | 32 / 8 / 64 / 4 / 1 |
| C4_chain_clay_two_F1_cost2 | u1 | completed | 1313 | iterations 20, ptc iterations 35 | 53 | 5.38e-06 | 0.00 | 50.6 | 16 / 4 / 28 / 1 / 0 |
| C4_chain_clay_two_F1_cost2 | u2 | completed | 2190 | iterations 12, ptc iterations 114 | 134 | 4.54e-06 | 0.55 | 81.6 | 24 / 6 / 49 / 2 / 1 |
| C4_chain_clay_two_F1_cost2 | u3 | completed | 2935 | iterations 11, ptc iterations 130 | 145 | 3.65e-06 | 0.69 | 92.9 | 27 / 7 / 56 / 2 / 1 |
| C4_chain_clay_two_F1_cost2 | u4 | completed | 3504 | iterations 5, ptc iterations 147 | 165 | 3.49e-06 | 0.79 | 103.8 | 31 / 8 / 62 / 3 / 1 |
| C4_chain_clay_two_F1_cost2 | u5 | completed | 4013 | iterations 2, ptc iterations 129 | 142 | 3.72e-06 | 0.83 | 102.0 | 30 / 7 / 60 / 3 / 1 |
| C4_chain_clay_two_F1_cost2 | u6 | completed | 4519 | iterations 8, ptc iterations 120 | 135 | 3.70e-06 | 0.85 | 105.6 | 31 / 8 / 62 / 3 / 1 |
| C4_chain_clay_two_F1_cost2 | u7 | completed | 5006 | iterations 3, ptc iterations 111 | 125 | 3.57e-06 | 0.87 | 107.1 | 32 / 7 / 63 / 4 / 1 |
| C4_chain_clay_two_F1_cost2 | u8 | completed | 5509 | iterations 3, ptc iterations 114 | 125 | 3.32e-06 | 0.88 | 110.6 | 32 / 8 / 65 / 4 / 1 |
| C4_chain_clay_two_F1_cost2 | u9 | completed | 5915 | iterations 3, ptc iterations 95 | 111 | 2.91e-06 | 0.91 | 109.4 | 32 / 8 / 64 / 4 / 1 |
| C4_chain_clay_two_F1_cost3 | u1 | completed | 1313 | iterations 20, ptc iterations 35 | 53 | 5.38e-06 | 0.00 | 50.1 | 16 / 4 / 28 / 1 / 0 |
| C4_chain_clay_two_F1_cost3 | u2 | completed | 2190 | iterations 12, ptc iterations 114 | 134 | 4.54e-06 | 0.55 | 80.7 | 24 / 6 / 48 / 2 / 1 |
| C4_chain_clay_two_F1_cost3 | u3 | completed | 2935 | iterations 11, ptc iterations 130 | 145 | 3.65e-06 | 0.69 | 92.5 | 27 / 7 / 56 / 2 / 1 |
| C4_chain_clay_two_F1_cost3 | u4 | completed | 3504 | iterations 5, ptc iterations 147 | 165 | 3.49e-06 | 0.79 | 102.2 | 30 / 7 / 62 / 3 / 1 |
| C4_chain_clay_two_F1_cost3 | u5 | completed | 4013 | iterations 2, ptc iterations 129 | 142 | 3.72e-06 | 0.83 | 99.6 | 29 / 7 / 60 / 3 / 1 |
| C4_chain_clay_two_F1_cost3 | u6 | completed | 4519 | iterations 8, ptc iterations 120 | 135 | 3.70e-06 | 0.85 | 103.0 | 30 / 7 / 61 / 3 / 1 |
| C4_chain_clay_two_F1_cost3 | u7 | completed | 5006 | iterations 3, ptc iterations 111 | 125 | 3.57e-06 | 0.87 | 104.2 | 31 / 7 / 62 / 4 / 1 |
| C4_chain_clay_two_F1_cost3 | u8 | completed | 5509 | iterations 3, ptc iterations 114 | 125 | 3.32e-06 | 0.88 | 109.4 | 32 / 8 / 65 / 4 / 1 |
| C4_chain_clay_two_F1_cost3 | u9 | completed | 5915 | iterations 3, ptc iterations 95 | 111 | 2.91e-06 | 0.91 | 108.3 | 32 / 7 / 63 / 4 / 1 |
| C5_chain_loam_long_F0 | u1 | completed | 393 | iterations 1 | 1 | 1.25e-03 | 0.01 | 2.2 | 1 / 0 / 1 / 0 / 0 |
| C5_chain_loam_long_F0 | u2 | completed | 414 | iterations 2 | 2 | 6.25e-04 | 0.08 | 2.5 | 1 / 0 / 1 / 0 / 0 |
| C5_chain_loam_long_F0 | u3 | completed | 437 | iterations 2 | 2 | 2.63e-05 | 0.14 | 2.5 | 1 / 0 / 1 / 0 / 0 |
| C5_chain_loam_long_F0 | u4 | completed | 447 | iterations 1 | 3 | 1.25e-03 | 0.18 | 2.4 | 1 / 0 / 1 / 0 / 0 |
| C5_chain_loam_long_F0 | u5 | completed | 461 | iterations 4 | 2 | 7.81e-05 | 0.19 | 2.7 | 1 / 0 / 1 / 0 / 0 |
| C5_chain_loam_long_F0 | u6 | completed | 478 | iterations 2 | 2 | 3.32e-05 | 0.23 | 2.6 | 1 / 0 / 1 / 0 / 0 |
| C5_chain_loam_long_F0 | u7 | completed | 483 | – | 2 | – | 0.26 | 2.6 | 1 / 0 / 1 / 0 / 0 |
| C5_chain_loam_long_F0 | u8 | completed | 483 | – | 2 | – | 0.26 | 2.5 | 1 / 0 / 1 / 0 / 0 |
| C5_chain_loam_long_F0 | u9 | completed | 485 | – | 2 | – | 0.26 | 2.5 | 1 / 0 / 1 / 0 / 0 |
| C6_chain_loam_long_F2 | u1 | completed | 481 | iterations 2 | 2 | 4.37e-04 | 0.00 | 41.7 | 12 / 2 / 26 / 1 / 0 |
| C6_chain_loam_long_F2 | u2 | completed | 551 | iterations 1 | 2 | 1.86e-04 | 0.16 | 45.7 | 13 / 2 / 29 / 1 / 0 |
| C6_chain_loam_long_F2 | u3 | completed | 595 | iterations 1 | 1 | 4.29e-04 | 0.30 | 45.8 | 13 / 2 / 29 / 2 / 0 |
| C6_chain_loam_long_F2 | u4 | completed | 604 | iterations 1 | 2 | 6.12e-04 | 0.36 | 47.5 | 13 / 2 / 30 / 2 / 0 |
| C6_chain_loam_long_F2 | u5 | completed | 631 | iterations 1 | 2 | 5.25e-05 | 0.40 | 51.3 | 15 / 2 / 33 / 2 / 0 |
| C6_chain_loam_long_F2 | u6 | completed | 641 | – | 1 | – | 0.42 | 52.0 | 15 / 2 / 33 / 2 / 0 |
| C6_chain_loam_long_F2 | u7 | completed | 673 | iterations 3 | 2 | 1.68e-05 | 0.43 | 56.4 | 16 / 2 / 36 / 2 / 0 |
| C6_chain_loam_long_F2 | u8 | completed | 681 | – | 2 | – | 0.46 | 53.7 | 15 / 2 / 34 / 2 / 0 |
| C6_chain_loam_long_F2 | u9 | completed | 681 | – | 2 | – | 0.47 | 54.7 | 15 / 2 / 35 / 2 / 0 |
| C7_chain_clay_long_F0 | u1 | completed | 521 | iterations 2, ptc iterations 9 | 18 | 2.12e-05 | 0.00 | 5.2 | 3 / 1 / 1 / 0 / 0 |
| C7_chain_clay_long_F0 | u2 | completed | 865 | iterations 10, ptc iterations 85 | 93 | 5.60e-06 | 0.36 | 13.1 | 6 / 2 / 4 / 0 / 0 |
| C7_chain_clay_long_F0 | u3 | completed | 1126 | iterations 3, ptc iterations 71 | 76 | 5.14e-06 | 0.54 | 12.4 | 6 / 2 / 4 / 0 / 0 |
| C7_chain_clay_long_F0 | u4 | completed | 1389 | iterations 4, ptc iterations 64 | 66 | 5.09e-06 | 0.63 | 12.6 | 6 / 2 / 4 / 1 / 0 |
| C7_chain_clay_long_F0 | u5 | completed | 1633 | iterations 2, ptc iterations 75 | 79 | 4.89e-06 | 0.70 | 14.3 | 7 / 2 / 4 / 1 / 0 |
| C7_chain_clay_long_F0 | u6 | completed | 1914 | iterations 5, ptc iterations 88 | 91 | 4.98e-06 | 0.73 | 15.7 | 8 / 2 / 5 / 1 / 0 |
| C7_chain_clay_long_F0 | u7 | completed | 2159 | iterations 1, ptc iterations 74 | 76 | 4.93e-06 | 0.77 | 15.3 | 7 / 2 / 5 / 1 / 0 |
| C7_chain_clay_long_F0 | u8 | completed | 2412 | iterations 6, ptc iterations 62 | 67 | 5.26e-06 | 0.81 | 15.4 | 7 / 2 / 5 / 1 / 0 |
| C7_chain_clay_long_F0 | u9 | completed | 2636 | iterations 7, ptc iterations 61 | 65 | 5.09e-06 | 0.83 | 16.2 | 8 / 2 / 5 / 1 / 0 |
| C8_chain_clay_long_F2 | u1 | completed | 1398 | iterations 8 | 3 | 1.60e-05 | 0.00 | 158.9 | 43 / 7 / 105 / 4 / 1 |
| C8_chain_clay_long_F2 | u2 | completed | 1820 | iterations 4, ptc iterations 1 | 4 | 1.94e-05 | 0.73 | 189.1 | 49 / 7 / 127 / 5 / 1 |
| C8_chain_clay_long_F2 | u3 | completed | 2048 | iterations 5 | 4 | 6.94e-06 | 0.86 | 194.8 | 46 / 7 / 137 / 4 / 1 |
| C8_chain_clay_long_F2 | u4 | completed | 2221 | iterations 3, ptc iterations 2 | 6 | 3.47e-06 | 0.90 | 204.4 | 47 / 7 / 144 / 5 / 1 |
| C8_chain_clay_long_F2 | u5 | completed | 2315 | ptc iterations 1 | 5 | 4.04e-05 | 0.93 | 207.8 | 47 / 7 / 148 / 5 / 1 |
| C8_chain_clay_long_F2 | u6 | completed | 2342 | – | 5 | – | 0.96 | 207.2 | 47 / 7 / 147 / 5 / 1 |
| C8_chain_clay_long_F2 | u7 | completed | 2408 | – | 5 | – | 0.94 | 209.8 | 48 / 7 / 149 / 5 / 1 |
| C8_chain_clay_long_F2 | u8 | completed | 2459 | iterations 1 | 5 | 8.34e-06 | 0.95 | 212.8 | 48 / 7 / 151 / 5 / 1 |
| C8_chain_clay_long_F2 | u9 | completed | 2491 | iterations 1 | 4 | 1.55e-04 | 0.94 | 215.3 | 49 / 7 / 154 / 5 / 1 |
| C9_chain_loam_long_F1_dt0.5 | u1 | completed | 758 | – | 1 | – | 0.00 | 12.7 | 4 / 1 / 6 / 1 / 0 |
| C9_chain_loam_long_F1_dt0.5 | u2 | completed | 786 | iterations 2 | 1 | 5.25e-05 | 0.06 | 13.7 | 5 / 1 / 7 / 1 / 0 |
| C9_chain_loam_long_F1_dt0.5 | u3 | completed | 808 | iterations 3 | 1 | 4.69e-05 | 0.10 | 14.7 | 5 / 1 / 7 / 1 / 0 |
| C9_chain_loam_long_F1_dt0.5 | u4 | completed | 813 | – | 2 | – | 0.12 | 14.0 | 5 / 1 / 7 / 1 / 0 |
| C9_chain_loam_long_F1_dt0.5 | u5 | completed | 825 | iterations 1 | 2 | 6.20e-05 | 0.13 | 14.2 | 5 / 1 / 7 / 1 / 0 |
| C9_chain_loam_long_F1_dt0.5 | u6 | completed | 842 | iterations 1 | 2 | 1.55e-05 | 0.14 | 14.3 | 5 / 1 / 7 / 1 / 0 |
| C9_chain_loam_long_F1_dt0.5 | u7 | completed | 858 | iterations 1 | 2 | 1.83e-05 | 0.16 | 14.5 | 5 / 1 / 8 / 1 / 0 |
| C9_chain_loam_long_F1_dt0.5 | u8 | completed | 873 | iterations 1 | 1 | 2.16e-05 | 0.17 | 15.0 | 5 / 1 / 8 / 1 / 0 |
| C9_chain_loam_long_F1_dt0.5 | u9 | completed | 886 | iterations 1 | 1 | 1.70e-05 | 0.19 | 14.9 | 5 / 1 / 8 / 1 / 0 |
| S1_strip_loam_long_F1 | strip | completed | 533 | iterations 7 | 5 | 1.89e-05 | – | 121.7 | 32 / 11 / 76 / 3 / 1 |
| S2_strip_loam_two_F1 | strip | completed | 723 | iterations 16 | 12 | 1.20e-05 | – | 181.8 | 51 / 18 / 108 / 4 / 1 |
| S3_strip_clay_long_F1 | strip | completed | 2716 | iterations 15, ptc iterations 394 | 412 | 4.00e-06 | – | 1539.5 | 261 / 107 / 1153 / 11 / 8 |
| S4_strip_clay_two_F1 | strip | completed | 4909 | iterations 30, ptc iterations 901 | 940 | 3.56e-06 | – | 3419.2 | 553 / 248 / 2585 / 20 / 13 |


### T3. H0 for every read run


| Run | H0 | Domain [L/m] | Largest unit or region [L/m] | Largest fill [L/m] | Largest transfer gap [L/m] (matched ends) | Chain balance / rain |
|---|---|---|---|---|---|---|
| step5_v3 strip | True | 2.7e-05 of 2700 | 5.5e-06 | 1.1e-07 | – | – |
| step5_v3 chain | True | – | 1.1e-05 | 1.7e-06 | 3.4e-11 (15111 of 15111 ends) | 1.5e-08 |
| step6_v3 strip | True | 1.2e-05 of 2700 | 3.0e-06 | 1.4e-07 | – | – |
| step6_v3 chain | True | – | 7.9e-07 | 1.2e-07 | 1.3e-12 (3993 of 3993 ends) | 2.2e-09 |
| step7_loam_v3 strip | True | 9.6e-06 of 2700 | 2.9e-06 | 3.0e-07 | – | – |
| step7_loam_v3 chain | True | – | 2.0e-06 | 1.4e-07 | 9.7e-11 (5580 of 5580 ends) | 1.9e-09 |
| S4_C4_v3 strip | True | 3.7e-05 of 2700 | 1.2e-05 | 6.9e-07 | – | – |
| S4_C4_v3 chain | True | – | 1.0e-05 | 5.5e-06 | 6.2e-11 (28989 of 28989 ends) | 1.5e-08 |
| C4_chain_clay_two_F1 | True | – | 1.0e-05 | 5.5e-06 | 6.2e-11 (28989 of 28989 ends) | 1.5e-08 |
| C5_chain_loam_long_F0 | True | – | 8.1e-06 | 3.9e-07 | 1.4e-09 (3596 of 3596 ends) | 1.6e-08 |
| C6_chain_loam_long_F2 | True | – | 1.3e-06 | 7.3e-08 | 6.1e-13 (4857 of 4857 ends) | 1.3e-09 |
| C7_chain_clay_long_F0 | True | – | 1.0e-05 | 6.1e-06 | 5.9e-10 (12019 of 12019 ends) | 9.8e-09 |
| C8_chain_clay_long_F2 | True | – | 9.5e-06 | 1.3e-07 | 8.6e-11 (17011 of 17011 ends) | 8.1e-09 |
| C9_chain_loam_long_F1_dt0.5 | True | – | 1.1e-05 | 1.9e-07 | 5.3e-11 (6563 of 6563 ends) | 2.7e-08 |
| C10_chain_clay_long_F1_dt0.5 | True | – | 1.0e-05 | 2.5e-06 | 9.5e-12 (16510 of 16510 ends) | 5.3e-09 |
| C1_chain_loam_long_F1_cost1 | True | – | 7.9e-07 | 1.2e-07 | 1.3e-12 (3993 of 3993 ends) | 2.2e-09 |
| C1_chain_loam_long_F1_cost2 | True | – | 7.9e-07 | 1.2e-07 | 1.3e-12 (3993 of 3993 ends) | 2.2e-09 |
| C1_chain_loam_long_F1_cost3 | True | – | 7.9e-07 | 1.2e-07 | 1.3e-12 (3993 of 3993 ends) | 2.2e-09 |
| C2_chain_loam_two_F1_cost1 | True | – | 2.0e-06 | 1.4e-07 | 9.7e-11 (5580 of 5580 ends) | 1.9e-09 |
| C2_chain_loam_two_F1_cost2 | True | – | 2.0e-06 | 1.4e-07 | 9.7e-11 (5580 of 5580 ends) | 1.9e-09 |
| C2_chain_loam_two_F1_cost3 | True | – | 2.0e-06 | 1.4e-07 | 9.7e-11 (5580 of 5580 ends) | 1.9e-09 |
| C3_chain_clay_long_F1_cost1 | True | – | 1.1e-05 | 1.7e-06 | 3.4e-11 (15111 of 15111 ends) | 1.5e-08 |
| C3_chain_clay_long_F1_cost2 | True | – | 1.1e-05 | 1.7e-06 | 3.4e-11 (15111 of 15111 ends) | 1.5e-08 |
| C3_chain_clay_long_F1_cost3 | True | – | 1.1e-05 | 1.7e-06 | 3.4e-11 (15111 of 15111 ends) | 1.5e-08 |
| C4_chain_clay_two_F1_cost1 | True | – | 1.0e-05 | 5.5e-06 | 6.2e-11 (28989 of 28989 ends) | 1.5e-08 |
| C4_chain_clay_two_F1_cost2 | True | – | 1.0e-05 | 5.5e-06 | 6.2e-11 (28989 of 28989 ends) | 1.5e-08 |
| C4_chain_clay_two_F1_cost3 | True | – | 1.0e-05 | 5.5e-06 | 6.2e-11 (28989 of 28989 ends) | 1.5e-08 |


### T4. H2, chain against strip: the largest e = |chain − strip| / mark per observable (its unit), and the tail screen (max e over units 7–9 against max e over units 3–5)


**clay long**: H2 passes

| Observable | Largest e | Where | Tail screen |
|---|---|---|---|
| Xout@storm | 0.191 | u1 | 0.004 vs 0.008 first condition |
| passed_on@end | 0.187 | u1 | 0.001 vs 0.003 first condition |
| passed_on@storm | 0.186 | u1 | 0.002 vs 0.003 first condition |
| CI@end | 0.169 | u1 | 0.003 vs 0.005 first condition |
| CI@storm | 0.169 | u1 | 0.003 vs 0.006 first condition |
| Xout@end | 0.150 | u1 | 0.005 vs 0.008 first condition |
| F@end | 0.142 | u1 | 0.002 vs 0.005 first condition |
| F@storm | 0.142 | u1 | 0.003 vs 0.006 first condition |
| t95 | 0.029 | u1 | 0.001 vs 0.001 first condition |
| t90 | 0.003 | end | – |
| t50 | 0.003 | end | – |
| outlet@storm | 0.002 | end | – |
| peak | 0.002 | end | – |
| t10 | 0.002 | end | – |
| outlet@end | 0.001 | end | – |
| psi_b_max | 0.000 | u2 | 0.000 vs 0.000 first condition |
| Sf_max | 0.000 | u1 | 0.000 vs 0.000 first condition |


**loam long**: H2 passes

| Observable | Largest e | Where | Tail screen |
|---|---|---|---|
| passed_on@end | 0.831 | u1 | 0.052 vs 0.119 first condition |
| passed_on@storm | 0.830 | u1 | 0.055 vs 0.121 first condition |
| CI@storm | 0.242 | u2 | 0.002 vs 0.006 first condition |
| CI@end | 0.241 | u2 | 0.002 vs 0.006 first condition |
| Xout@storm | 0.198 | u2 | 0.002 vs 0.004 first condition |
| Xout@end | 0.169 | u2 | 0.002 vs 0.004 first condition |
| F@storm | 0.165 | u2 | 0.001 vs 0.004 first condition |
| F@end | 0.163 | u2 | 0.001 vs 0.003 first condition |
| t95 | 0.071 | u1 | 0.001 vs 0.001 first condition |
| t50 | 0.051 | end | – |
| outlet@storm | 0.045 | end | – |
| t90 | 0.045 | end | – |
| outlet@end | 0.042 | end | – |
| t10 | 0.004 | end | – |
| peak | 0.004 | end | – |
| psi_b_max | 0.001 | u1 | 0.000 vs 0.000 first condition |
| Sf_max | 0.000 | u1 | 0.000 vs 0.000 first condition |


**loam two-storm**: H2 passes

| Observable | Largest e | Where | Tail screen |
|---|---|---|---|
| passed_on@s2 | 0.906 | u1 | 0.051 vs 0.131 first condition |
| passed_on@end | 0.905 | u1 | 0.053 vs 0.134 first condition |
| t95 | 0.316 | u1 | 0.001 vs 0.001 first condition |
| CI@end | 0.225 | u2 | 0.003 vs 0.008 first condition |
| CI@s2 | 0.225 | u2 | 0.003 vs 0.008 first condition |
| Xout@s2 | 0.183 | u2 | 0.006 vs 0.007 first condition |
| Xout@end | 0.157 | u2 | 0.004 vs 0.005 first condition |
| F@s2 | 0.153 | u2 | 0.005 vs 0.006 first condition |
| F@end | 0.151 | u2 | 0.005 vs 0.005 first condition |
| t10 | 0.082 | end | – |
| passed_on@s1 | 0.068 | u9 | 0.068 vs 0.021 second condition only |
| outlet@s1 | 0.068 | end | – |
| passed_on@gap | 0.064 | u9 | 0.064 vs 0.021 second condition only |
| outlet@gap | 0.064 | end | – |
| t50 | 0.048 | end | – |
| outlet@end | 0.039 | end | – |
| outlet@s2 | 0.037 | end | – |
| t90 | 0.028 | end | – |
| Xout@s1 | 0.018 | u2 | 0.003 vs 0.007 first condition |
| F@s1 | 0.012 | u2 | 0.002 vs 0.005 first condition |
| F@gap | 0.012 | u2 | 0.000 vs 0.003 first condition |
| CI@s1 | 0.012 | u2 | 0.002 vs 0.002 first condition |
| CI@gap | 0.012 | u2 | 0.002 vs 0.002 first condition |
| Xout@gap | 0.010 | u2 | 0.003 vs 0.005 first condition |
| peak | 0.002 | end | – |
| psi_b_max | 0.001 | u1 | 0.000 vs 0.000 first condition |
| Sf_max | 0.000 | u1 | 0.000 vs 0.000 first condition |


**clay two-storm**: H2 passes

| Observable | Largest e | Where | Tail screen |
|---|---|---|---|
| passed_on@s2 | 0.278 | u1 | 0.005 vs 0.010 first condition |
| passed_on@end | 0.278 | u1 | 0.005 vs 0.010 first condition |
| passed_on@gap | 0.242 | u1 | 0.003 vs 0.004 first condition |
| passed_on@s1 | 0.237 | u1 | 0.006 vs 0.013 first condition |
| CI@s2 | 0.209 | u1 | 0.004 vs 0.011 first condition |
| CI@end | 0.209 | u1 | 0.003 vs 0.011 first condition |
| Xout@s2 | 0.197 | u2 | 0.006 vs 0.014 first condition |
| Xout@end | 0.171 | u2 | 0.006 vs 0.015 first condition |
| F@end | 0.156 | u2 | 0.005 vs 0.011 first condition |
| F@s2 | 0.155 | u2 | 0.005 vs 0.011 first condition |
| Xout@s1 | 0.143 | u1 | 0.003 vs 0.002 first condition |
| CI@s1 | 0.123 | u2 | 0.003 vs 0.001 second condition only |
| CI@gap | 0.120 | u1 | 0.003 vs 0.004 first condition |
| Xout@gap | 0.108 | u2 | 0.004 vs 0.008 first condition |
| F@s1 | 0.084 | u1 | 0.002 vs 0.001 first condition |
| F@gap | 0.084 | u1 | 0.002 vs 0.003 first condition |
| t95 | 0.029 | u1 | 0.001 vs 0.001 first condition |
| outlet@s1 | 0.006 | end | – |
| t50 | 0.006 | end | – |
| t90 | 0.005 | end | – |
| outlet@end | 0.004 | end | – |
| outlet@s2 | 0.004 | end | – |
| outlet@gap | 0.003 | end | – |
| t10 | 0.001 | end | – |
| peak | 0.001 | end | – |
| psi_b_max | 0.000 | u1 | 0.000 vs 0.000 first condition |
| Sf_max | 0.000 | u1 | 0.000 vs 0.000 first condition |



### T5. Per-unit totals at the event's end, chain / strip [L/m] (gated: F, C + I, passed on, gross X out; reported: C, I, net X, Xin; bin 6 for the chain only: the strip meters do not record the bins, so §3's reporting is not complete)


**clay long**

| Unit | F | C + I | Passed on | Gross X out | C | I | Net X | Xin | bin 6 (chain) |
|---|---|---|---|---|---|---|---|---|---|
| u1 | 118.29 / 117.96 | 158.02 / 157.49 | 141.98 / 142.51 | 109.13 / 108.80 | 113.03 / 112.70 | 44.99 / 44.79 | 103.87 / 103.54 | 5.26 / 5.26 | 3.70 |
| u2 | 126.37 / 126.70 | 164.11 / 164.64 | 277.87 / 277.87 | 117.19 / 117.53 | 123.41 / 123.74 | 40.70 / 40.90 | 114.23 / 114.57 | 2.96 / 2.96 | 2.61 |
| u3 | 126.45 / 126.46 | 164.20 / 164.22 | 413.67 / 413.65 | 117.27 / 117.29 | 123.50 / 123.51 | 40.70 / 40.71 | 114.32 / 114.34 | 2.95 / 2.95 | 2.61 |
| u4 | 126.51 / 126.51 | 164.27 / 164.28 | 549.40 / 549.38 | 117.32 / 117.33 | 123.56 / 123.56 | 40.71 / 40.72 | 114.37 / 114.38 | 2.95 / 2.95 | 2.61 |
| u5 | 126.56 / 126.56 | 164.34 / 164.34 | 685.06 / 685.04 | 117.36 / 117.37 | 123.61 / 123.61 | 40.73 / 40.73 | 114.42 / 114.42 | 2.95 / 2.95 | 2.61 |
| u6 | 126.60 / 126.60 | 164.40 / 164.40 | 820.66 / 820.64 | 117.40 / 117.41 | 123.66 / 123.65 | 40.74 / 40.74 | 114.46 / 114.46 | 2.95 / 2.95 | 2.61 |
| u7 | 126.65 / 126.65 | 164.45 / 164.45 | 956.21 / 956.19 | 117.44 / 117.45 | 123.70 / 123.70 | 40.75 / 40.75 | 114.49 / 114.50 | 2.95 / 2.95 | 2.61 |
| u8 | 126.69 / 126.69 | 164.50 / 164.50 | 1091.71 / 1091.69 | 117.48 / 117.48 | 123.74 / 123.74 | 40.77 / 40.77 | 114.53 / 114.53 | 2.95 / 2.95 | 2.61 |
| u9 | 126.72 / 126.73 | 164.55 / 164.56 | 1227.16 / 1227.13 | 117.51 / 117.52 | 123.78 / 123.78 | 40.78 / 40.78 | 114.56 / 114.57 | 2.95 / 2.95 | 2.61 |


**loam long**

| Unit | F | C + I | Passed on | Gross X out | C | I | Net X | Xin | bin 6 (chain) |
|---|---|---|---|---|---|---|---|---|---|
| u1 | 155.76 / 155.66 | 242.82 / 241.85 | 57.18 / 58.15 | 150.19 / 150.09 | 126.80 / 127.00 | 116.01 / 114.85 | 121.24 / 121.43 | 28.95 / 28.66 | 17.07 |
| u2 | 180.65 / 181.24 | 259.92 / 261.18 | 97.27 / 96.97 | 175.07 / 175.67 | 163.52 / 164.09 | 96.40 / 97.09 | 157.94 / 158.51 | 17.14 / 17.16 | 11.07 |
| u3 | 181.40 / 181.41 | 260.36 / 260.39 | 136.91 / 136.58 | 175.82 / 175.83 | 164.69 / 164.70 | 95.67 / 95.70 | 159.10 / 159.11 | 16.72 / 16.72 | 10.83 |
| u4 | 181.52 / 181.52 | 260.46 / 260.46 | 176.44 / 176.12 | 175.94 / 175.93 | 164.85 / 164.85 | 95.61 / 95.62 | 159.27 / 159.26 | 16.67 / 16.67 | 10.80 |
| u5 | 181.58 / 181.58 | 260.53 / 260.53 | 215.91 / 215.60 | 175.99 / 175.99 | 164.91 / 164.91 | 95.62 / 95.62 | 159.32 / 159.32 | 16.67 / 16.67 | 10.80 |
| u6 | 181.62 / 181.62 | 260.59 / 260.58 | 255.33 / 255.01 | 176.03 / 176.03 | 164.96 / 164.96 | 95.63 / 95.62 | 159.36 / 159.37 | 16.67 / 16.66 | 10.80 |
| u7 | 181.67 / 181.66 | 260.64 / 260.64 | 294.68 / 294.38 | 176.07 / 176.07 | 165.00 / 165.00 | 95.64 / 95.63 | 159.40 / 159.41 | 16.67 / 16.66 | 10.80 |
| u8 | 181.70 / 181.70 | 260.69 / 260.69 | 333.99 / 333.69 | 176.11 / 176.11 | 165.04 / 165.04 | 95.65 / 95.65 | 159.44 / 159.44 | 16.66 / 16.66 | 10.80 |
| u9 | 181.74 / 181.75 | 260.74 / 260.75 | 373.26 / 372.94 | 176.14 / 176.15 | 165.08 / 165.09 | 95.66 / 95.66 | 159.48 / 159.49 | 16.66 / 16.66 | 10.80 |


**loam two-storm**

| Unit | F | C + I | Passed on | Gross X out | C | I | Net X | Xin | bin 6 (chain) |
|---|---|---|---|---|---|---|---|---|---|
| u1 | 156.14 / 156.03 | 247.61 / 246.64 | 52.39 / 53.36 | 150.57 / 150.46 | 120.79 / 120.95 | 126.81 / 125.69 | 115.23 / 115.38 | 35.34 / 35.08 | 19.46 |
| u2 | 183.32 / 183.88 | 269.84 / 271.06 | 82.56 / 82.30 | 177.74 / 178.29 | 157.28 / 157.78 | 112.56 / 113.28 | 151.69 / 152.19 | 26.04 / 26.10 | 15.27 |
| u3 | 184.44 / 184.44 | 270.53 / 270.58 | 112.03 / 111.73 | 178.85 / 178.86 | 159.04 / 159.03 | 111.49 / 111.55 | 153.45 / 153.44 | 25.40 / 25.42 | 14.92 |
| u4 | 184.62 / 184.60 | 270.68 / 270.67 | 141.35 / 141.06 | 179.02 / 179.01 | 159.28 / 159.25 | 111.39 / 111.42 | 153.69 / 153.66 | 25.33 / 25.35 | 14.88 |
| u5 | 184.69 / 184.67 | 270.77 / 270.75 | 170.58 / 170.31 | 179.10 / 179.08 | 159.36 / 159.34 | 111.40 / 111.41 | 153.77 / 153.74 | 25.33 / 25.33 | 14.88 |
| u6 | 184.75 / 184.73 | 270.84 / 270.83 | 199.74 / 199.48 | 179.15 / 179.14 | 159.43 / 159.40 | 111.42 / 111.42 | 153.83 / 153.81 | 25.33 / 25.33 | 14.88 |
| u7 | 184.81 / 184.79 | 270.91 / 270.90 | 228.82 / 228.58 | 179.21 / 179.19 | 159.49 / 159.46 | 111.43 / 111.44 | 153.88 / 153.86 | 25.32 / 25.33 | 14.88 |
| u8 | 184.86 / 184.84 | 270.98 / 270.97 | 257.84 / 257.62 | 179.26 / 179.24 | 159.54 / 159.52 | 111.44 / 111.45 | 153.94 / 153.91 | 25.32 / 25.33 | 14.88 |
| u9 | 184.91 / 184.90 | 271.04 / 271.04 | 286.80 / 286.57 | 179.30 / 179.29 | 159.59 / 159.57 | 111.45 / 111.47 | 153.99 / 153.97 | 25.32 / 25.33 | 14.88 |


**clay two-storm**

| Unit | F | C + I | Passed on | Gross X out | C | I | Net X | Xin | bin 6 (chain) |
|---|---|---|---|---|---|---|---|---|---|
| u1 | 128.78 / 128.42 | 171.84 / 171.13 | 128.16 / 128.87 | 119.61 / 119.26 | 120.44 / 120.08 | 51.40 / 51.05 | 111.27 / 110.92 | 8.34 / 8.34 | 5.08 |
| u2 | 139.60 / 140.04 | 179.62 / 180.37 | 248.54 / 248.50 | 130.42 / 130.86 | 134.79 / 135.23 | 44.83 / 45.14 | 125.61 / 126.06 | 4.81 / 4.81 | 3.47 |
| u3 | 139.75 / 139.78 | 179.78 / 179.82 | 368.76 / 368.68 | 130.56 / 130.60 | 134.97 / 135.00 | 44.81 / 44.82 | 125.78 / 125.82 | 4.78 / 4.78 | 3.46 |
| u4 | 139.85 / 139.85 | 179.90 / 179.90 | 488.86 / 488.78 | 130.65 / 130.66 | 135.07 / 135.07 | 44.83 / 44.83 | 125.87 / 125.88 | 4.78 / 4.78 | 3.46 |
| u5 | 139.93 / 139.93 | 180.00 / 180.00 | 608.86 / 608.78 | 130.72 / 130.73 | 135.15 / 135.15 | 44.85 / 44.85 | 125.95 / 125.95 | 4.77 / 4.78 | 3.46 |
| u6 | 140.00 / 140.01 | 180.10 / 180.10 | 728.76 / 728.68 | 130.79 / 130.80 | 135.22 / 135.23 | 44.87 / 44.87 | 126.01 / 126.02 | 4.78 / 4.78 | 3.46 |
| u7 | 140.07 / 140.07 | 180.18 / 180.18 | 848.58 / 848.50 | 130.86 / 130.86 | 135.29 / 135.30 | 44.89 / 44.89 | 126.08 / 126.09 | 4.78 / 4.78 | 3.46 |
| u8 | 140.13 / 140.14 | 180.27 / 180.27 | 968.31 / 968.23 | 130.92 / 130.92 | 135.36 / 135.36 | 44.91 / 44.90 | 126.14 / 126.15 | 4.77 / 4.78 | 3.46 |
| u9 | 140.19 / 140.21 | 180.35 / 180.36 | 1087.97 / 1087.87 | 130.97 / 130.99 | 135.42 / 135.43 | 44.93 / 44.93 | 126.20 / 126.21 | 4.77 / 4.77 | 3.46 |



### T6. The strips' flows across the planes x = 1 … 9 m at the event's end [L/m]: surface; subsurface toward +x, toward −x, net


**clay long**

| Plane | Surface | Subsurface +x | Subsurface −x | Net subsurface |
|---|---|---|---|---|
| x = 1 m | 142.51 | 0.0181 | 1.7957 | -1.7776 |
| x = 2 m | 277.87 | 0.0150 | 0.1313 | -0.1163 |
| x = 3 m | 413.65 | 0.0148 | 0.0591 | -0.0443 |
| x = 4 m | 549.38 | 0.0148 | 0.0539 | -0.0391 |
| x = 5 m | 685.04 | 0.0149 | 0.0522 | -0.0373 |
| x = 6 m | 820.64 | 0.0149 | 0.0511 | -0.0361 |
| x = 7 m | 956.19 | 0.0150 | 0.0501 | -0.0351 |
| x = 8 m | 1091.69 | 0.0151 | 0.0476 | -0.0326 |
| x = 9 m | 1227.13 | 0.0000 | 0.0000 | 0.0000 |


**loam long**

| Plane | Surface | Subsurface +x | Subsurface −x | Net subsurface |
|---|---|---|---|---|
| x = 1 m | 58.15 | 0.0001 | 3.5565 | -3.5563 |
| x = 2 m | 96.97 | 0.0018 | 0.1705 | -0.1687 |
| x = 3 m | 136.58 | 0.0082 | 0.0644 | -0.0561 |
| x = 4 m | 176.12 | 0.0093 | 0.0559 | -0.0466 |
| x = 5 m | 215.60 | 0.0095 | 0.0540 | -0.0446 |
| x = 6 m | 255.01 | 0.0096 | 0.0531 | -0.0436 |
| x = 7 m | 294.38 | 0.0096 | 0.0525 | -0.0429 |
| x = 8 m | 333.69 | 0.0096 | 0.0512 | -0.0416 |
| x = 9 m | 372.94 | 0.0000 | 0.0000 | 0.0000 |


**loam two-storm**

| Plane | Surface | Subsurface +x | Subsurface −x | Net subsurface |
|---|---|---|---|---|
| x = 1 m | 53.36 | 0.0003 | 4.2868 | -4.2865 |
| x = 2 m | 82.30 | 0.0034 | 0.2791 | -0.2756 |
| x = 3 m | 111.73 | 0.0118 | 0.0948 | -0.0829 |
| x = 4 m | 141.06 | 0.0131 | 0.0796 | -0.0665 |
| x = 5 m | 170.31 | 0.0134 | 0.0771 | -0.0637 |
| x = 6 m | 199.48 | 0.0135 | 0.0760 | -0.0625 |
| x = 7 m | 228.58 | 0.0135 | 0.0752 | -0.0616 |
| x = 8 m | 257.62 | 0.0137 | 0.0731 | -0.0594 |
| x = 9 m | 286.57 | 0.0000 | 0.0000 | 0.0000 |


**clay two-storm**

| Plane | Surface | Subsurface +x | Subsurface −x | Net subsurface |
|---|---|---|---|---|
| x = 1 m | 128.87 | 0.0208 | 2.8156 | -2.7948 |
| x = 2 m | 248.50 | 0.0201 | 0.6091 | -0.5890 |
| x = 3 m | 368.68 | 0.0159 | 0.2417 | -0.2258 |
| x = 4 m | 488.78 | 0.0161 | 0.1721 | -0.1560 |
| x = 5 m | 608.78 | 0.0165 | 0.1695 | -0.1530 |
| x = 6 m | 728.68 | 0.0167 | 0.1549 | -0.1382 |
| x = 7 m | 848.50 | 0.0167 | 0.1380 | -0.1214 |
| x = 8 m | 968.23 | 0.0164 | 0.1070 | -0.0906 |
| x = 9 m | 1087.87 | 0.0000 | 0.0000 | 0.0000 |



### T7. H3: |F2 − F1|, |F1 − F0| and the mark for every gated reading (failed rows marked)


**loam**: H3 FAILS (23 of 105 fail)

| Reading | |F2 − F1| | |F1 − F0| | Mark | H3 |
|---|---|---|---|---|
| u1 F@storm | 0.9074 | 2.4206 | 3.0967 | pass |
| u1 CI@storm | 0.3846 | 0.3695 | 4.8468 | pass |
| u1 passed_on@storm | 0.3862 | 0.3730 | 1.1509 | FAIL |
| u1 Xout@storm | 0.9074 | 2.4206 | 2.4966 | pass |
| u1 F@end | 0.9661 | 2.5558 | 3.1344 | pass |
| u1 CI@end | 0.3874 | 0.3727 | 4.8486 | pass |
| u1 passed_on@end | 0.3874 | 0.3727 | 1.1514 | FAIL |
| u1 Xout@end | 0.9974 | 2.6246 | 3.0237 | pass |
| u1 Sf_max | 0.0000 | 0.0000 | 0.6719 | pass |
| u1 psi_b_max | 0.0000 | 0.0000 | 0.0050 | pass |
| u1 t95 | 0.0017 | 0.0031 | 0.0050 | pass |
| u2 F@storm | 1.0412 | 2.5279 | 3.5958 | pass |
| u2 CI@storm | 0.2039 | 0.1060 | 5.1902 | pass |
| u2 passed_on@storm | 0.5909 | 0.4808 | 1.9556 | FAIL |
| u2 Xout@storm | 1.0412 | 2.5279 | 2.9957 | pass |
| u2 F@end | 1.0975 | 2.6633 | 3.6350 | pass |
| u2 CI@end | 0.2077 | 0.1086 | 5.1941 | pass |
| u2 passed_on@end | 0.5952 | 0.4812 | 1.9573 | FAIL |
| u2 Xout@end | 1.1293 | 2.7318 | 3.5241 | pass |
| u2 Sf_max | 0.0000 | 0.0000 | 0.6719 | pass |
| u2 psi_b_max | 0.0000 | 0.0000 | 0.0050 | pass |
| u2 t95 | 0.0035 | 0.0050 | 0.0050 | pass |
| u3 F@storm | 1.0121 | 2.5537 | 3.6090 | pass |
| u3 CI@storm | 0.2202 | 0.0933 | 5.1973 | pass |
| u3 passed_on@storm | 0.8115 | 0.5753 | 2.7513 | FAIL |
| u3 Xout@storm | 1.0121 | 2.5537 | 3.0089 | pass |
| u3 F@end | 1.0691 | 2.6884 | 3.6494 | pass |
| u3 CI@end | 0.2219 | 0.0943 | 5.2028 | pass |
| u3 passed_on@end | 0.8171 | 0.5755 | 2.7545 | FAIL |
| u3 Xout@end | 1.1001 | 2.7572 | 3.5383 | pass |
| u3 Sf_max | 0.0000 | 0.0000 | 0.6719 | pass |
| u3 psi_b_max | 0.0000 | 0.0000 | 0.0050 | pass |
| u3 t95 | 0.0035 | 0.0049 | 0.0050 | pass |
| u4 F@storm | 1.0048 | 2.5623 | 3.6104 | pass |
| u4 CI@storm | 0.2232 | 0.0912 | 5.1981 | pass |
| u4 passed_on@storm | 1.0350 | 0.6674 | 3.5447 | FAIL |
| u4 Xout@storm | 1.0048 | 2.5623 | 3.0103 | pass |
| u4 F@end | 1.0611 | 2.6986 | 3.6517 | pass |
| u4 CI@end | 0.2234 | 0.0936 | 5.2048 | pass |
| u4 passed_on@end | 1.0405 | 0.6690 | 3.5497 | FAIL |
| u4 Xout@end | 1.0919 | 2.7673 | 3.5406 | pass |
| u4 Sf_max | 0.0000 | 0.0000 | 0.6719 | pass |
| u4 psi_b_max | 0.0000 | 0.0000 | 0.0050 | pass |
| u4 t95 | 0.0035 | 0.0049 | 0.0050 | pass |
| u5 F@storm | 1.0086 | 2.5578 | 3.6107 | pass |
| u5 CI@storm | 0.2216 | 0.0938 | 5.1983 | pass |
| u5 passed_on@storm | 1.2568 | 0.7618 | 4.3364 | FAIL |
| u5 Xout@storm | 1.0086 | 2.5578 | 3.0106 | pass |
| u5 F@end | 1.0660 | 2.6946 | 3.6529 | pass |
| u5 CI@end | 0.2242 | 0.0952 | 5.2061 | pass |
| u5 passed_on@end | 1.2647 | 0.7642 | 4.3436 | FAIL |
| u5 Xout@end | 1.0979 | 2.7632 | 3.5417 | pass |
| u5 Sf_max | 0.0000 | 0.0000 | 0.6719 | pass |
| u5 psi_b_max | 0.0000 | 0.0000 | 0.0050 | pass |
| u5 t95 | 0.0035 | 0.0049 | 0.0050 | pass |
| u6 F@storm | 1.0103 | 2.5556 | 3.6109 | pass |
| u6 CI@storm | 0.2210 | 0.0949 | 5.1985 | pass |
| u6 passed_on@storm | 1.4779 | 0.8571 | 5.1266 | FAIL |
| u6 Xout@storm | 1.0103 | 2.5556 | 3.0108 | pass |
| u6 F@end | 1.0686 | 2.6914 | 3.6538 | pass |
| u6 CI@end | 0.2220 | 0.0947 | 5.2073 | pass |
| u6 passed_on@end | 1.4867 | 0.8588 | 5.1362 | FAIL |
| u6 Xout@end | 1.1009 | 2.7593 | 3.5426 | pass |
| u6 Sf_max | 0.0000 | 0.0000 | 0.6719 | pass |
| u6 psi_b_max | 0.0000 | 0.0000 | 0.0050 | pass |
| u6 t95 | 0.0035 | 0.0049 | 0.0050 | pass |
| u7 F@storm | 1.0069 | 2.5544 | 3.6109 | pass |
| u7 CI@storm | 0.2223 | 0.0953 | 5.1986 | pass |
| u7 passed_on@storm | 1.7001 | 0.9526 | 5.9155 | FAIL |
| u7 Xout@storm | 1.0069 | 2.5544 | 3.0108 | pass |
| u7 F@end | 1.0657 | 2.6901 | 3.6546 | pass |
| u7 CI@end | 0.2248 | 0.0960 | 5.2083 | pass |
| u7 passed_on@end | 1.7116 | 0.9548 | 5.9279 | FAIL |
| u7 Xout@end | 1.0982 | 2.7579 | 3.5433 | pass |
| u7 Sf_max | 0.0000 | 0.0000 | 0.6719 | pass |
| u7 psi_b_max | 0.0000 | 0.0000 | 0.0050 | pass |
| u7 t95 | 0.0035 | 0.0049 | 0.0050 | pass |
| u8 F@storm | 1.0065 | 2.5540 | 3.6110 | pass |
| u8 CI@storm | 0.2224 | 0.0955 | 5.1987 | pass |
| u8 passed_on@storm | 1.9223 | 1.0482 | 6.7032 | FAIL |
| u8 Xout@storm | 1.0065 | 2.5540 | 3.0109 | pass |
| u8 F@end | 1.0650 | 2.6907 | 3.6554 | pass |
| u8 CI@end | 0.2218 | 0.0981 | 5.2094 | pass |
| u8 passed_on@end | 1.9333 | 1.0529 | 6.7185 | FAIL |
| u8 Xout@end | 1.0973 | 2.7588 | 3.5441 | pass |
| u8 Sf_max | 0.0000 | 0.0000 | 0.6719 | pass |
| u8 psi_b_max | 0.0000 | 0.0000 | 0.0050 | pass |
| u8 t95 | 0.0035 | 0.0049 | 0.0050 | pass |
| u9 F@storm | 1.0065 | 2.5538 | 3.6111 | pass |
| u9 CI@storm | 0.2224 | 0.0956 | 5.1988 | pass |
| u9 passed_on@storm | 2.1445 | 1.1437 | 7.4896 | FAIL |
| u9 Xout@storm | 1.0065 | 2.5538 | 3.0110 | pass |
| u9 F@end | 1.0639 | 2.6918 | 3.6561 | pass |
| u9 CI@end | 0.2237 | 0.0966 | 5.2103 | pass |
| u9 passed_on@end | 2.1570 | 1.1494 | 7.5082 | FAIL |
| u9 Xout@end | 1.0962 | 2.7598 | 3.5447 | pass |
| u9 Sf_max | 0.0000 | 0.0000 | 0.6719 | pass |
| u9 psi_b_max | 0.0000 | 0.0000 | 0.0050 | pass |
| u9 t95 | 0.0035 | 0.0049 | 0.0050 | pass |
| end outlet@storm | 2.1445 | 1.1437 | 7.4896 | FAIL |
| end outlet@end | 2.1570 | 1.1494 | 7.5082 | FAIL |
| end peak | 2.2093 | 3.0976 | 77.5731 | pass |
| end t10 | 0.0019 | 0.0019 | 0.0050 | FAIL |
| end t50 | 0.0014 | 0.0010 | 0.0050 | FAIL |
| end t90 | 0.0014 | 0.0008 | 0.0050 | FAIL |


**clay**: H3 passes (0 of 105 fail)

| Reading | |F2 − F1| | |F1 − F0| | Mark | H3 |
|---|---|---|---|---|
| u1 F@storm | 0.2545 | 1.0703 | 2.3658 | pass |
| u1 CI@storm | 0.0954 | 0.0274 | 3.1563 | pass |
| u1 passed_on@storm | 0.0975 | 0.0313 | 2.8399 | pass |
| u1 Xout@storm | 0.2545 | 1.0703 | 1.7657 | pass |
| u1 F@end | 0.2634 | 1.0957 | 2.3711 | pass |
| u1 CI@end | 0.0992 | 0.0315 | 3.1584 | pass |
| u1 passed_on@end | 0.0992 | 0.0315 | 2.8416 | pass |
| u1 Xout@end | 0.2720 | 1.1229 | 2.1879 | pass |
| u1 Sf_max | 0.0000 | 0.0000 | 0.6719 | pass |
| u1 psi_b_max | 0.0000 | 0.0000 | 0.0050 | pass |
| u1 t95 | 0.0011 | 0.0018 | 0.0050 | pass |
| u2 F@storm | 0.2708 | 1.2831 | 2.5261 | pass |
| u2 CI@storm | 0.0882 | 0.1140 | 3.2761 | pass |
| u2 passed_on@storm | 0.1870 | 0.0803 | 5.5563 | pass |
| u2 Xout@storm | 0.2708 | 1.2831 | 1.9260 | pass |
| u2 F@end | 0.2778 | 1.3097 | 2.5329 | pass |
| u2 CI@end | 0.0936 | 0.1099 | 3.2803 | pass |
| u2 passed_on@end | 0.1928 | 0.0784 | 5.5614 | pass |
| u2 Xout@end | 0.2838 | 1.3362 | 2.3495 | pass |
| u2 Sf_max | 0.0000 | 0.0000 | 0.6719 | pass |
| u2 psi_b_max | 0.0000 | 0.0000 | 0.0050 | pass |
| u2 t95 | 0.0015 | 0.0032 | 0.0050 | pass |
| u3 F@storm | 0.2703 | 1.2804 | 2.5266 | pass |
| u3 CI@storm | 0.0876 | 0.1091 | 3.2765 | pass |
| u3 passed_on@storm | 0.2758 | 0.1873 | 8.2694 | pass |
| u3 Xout@storm | 0.2703 | 1.2804 | 1.9265 | pass |
| u3 F@end | 0.2761 | 1.3065 | 2.5345 | pass |
| u3 CI@end | 0.0923 | 0.1030 | 3.2822 | pass |
| u3 passed_on@end | 0.2852 | 0.1814 | 8.2792 | pass |
| u3 Xout@end | 0.2819 | 1.3340 | 2.3510 | pass |
| u3 Sf_max | 0.0000 | 0.0000 | 0.6719 | pass |
| u3 psi_b_max | 0.0000 | 0.0000 | 0.0050 | pass |
| u3 t95 | 0.0015 | 0.0032 | 0.0050 | pass |
| u4 F@storm | 0.2695 | 1.2803 | 2.5268 | pass |
| u4 CI@storm | 0.0881 | 0.1085 | 3.2768 | pass |
| u4 passed_on@storm | 0.3650 | 0.2938 | 10.9800 | pass |
| u4 Xout@storm | 0.2695 | 1.2803 | 1.9267 | pass |
| u4 F@end | 0.2752 | 1.3072 | 2.5357 | pass |
| u4 CI@end | 0.0928 | 0.1044 | 3.2836 | pass |
| u4 passed_on@end | 0.3780 | 0.2858 | 10.9955 | pass |
| u4 Xout@end | 0.2809 | 1.3345 | 2.3520 | pass |
| u4 Sf_max | 0.0000 | 0.0000 | 0.6719 | pass |
| u4 psi_b_max | 0.0000 | 0.0000 | 0.0050 | pass |
| u4 t95 | 0.0015 | 0.0032 | 0.0050 | pass |
| u5 F@storm | 0.2694 | 1.2802 | 2.5269 | pass |
| u5 CI@storm | 0.0881 | 0.1084 | 3.2770 | pass |
| u5 passed_on@storm | 0.4542 | 0.4004 | 13.6883 | pass |
| u5 Xout@storm | 0.2694 | 1.2802 | 1.9268 | pass |
| u5 F@end | 0.2763 | 1.3074 | 2.5367 | pass |
| u5 CI@end | 0.0912 | 0.1032 | 3.2849 | pass |
| u5 passed_on@end | 0.4691 | 0.3891 | 13.7106 | pass |
| u5 Xout@end | 0.2834 | 1.3352 | 2.3529 | pass |
| u5 Sf_max | 0.0000 | 0.0000 | 0.6719 | pass |
| u5 psi_b_max | 0.0000 | 0.0000 | 0.0050 | pass |
| u5 t95 | 0.0015 | 0.0032 | 0.0050 | pass |
| u6 F@storm | 0.2690 | 1.2797 | 2.5270 | pass |
| u6 CI@storm | 0.0886 | 0.1076 | 3.2771 | pass |
| u6 passed_on@storm | 0.5438 | 0.5063 | 16.3946 | pass |
| u6 Xout@storm | 0.2690 | 1.2797 | 1.9269 | pass |
| u6 F@end | 0.2773 | 1.3070 | 2.5376 | pass |
| u6 CI@end | 0.0909 | 0.1018 | 3.2861 | pass |
| u6 passed_on@end | 0.5600 | 0.4909 | 16.4244 | pass |
| u6 Xout@end | 0.2849 | 1.3344 | 2.3538 | pass |
| u6 Sf_max | 0.0000 | 0.0000 | 0.6719 | pass |
| u6 psi_b_max | 0.0000 | 0.0000 | 0.0050 | pass |
| u6 t95 | 0.0015 | 0.0032 | 0.0050 | pass |
| u7 F@storm | 0.2690 | 1.2794 | 2.5272 | pass |
| u7 CI@storm | 0.0886 | 0.1073 | 3.2773 | pass |
| u7 passed_on@storm | 0.6335 | 0.6119 | 19.0990 | pass |
| u7 Xout@storm | 0.2690 | 1.2794 | 1.9271 | pass |
| u7 F@end | 0.2785 | 1.3064 | 2.5385 | pass |
| u7 CI@end | 0.0903 | 0.1012 | 3.2872 | pass |
| u7 passed_on@end | 0.6504 | 0.5921 | 19.1372 | pass |
| u7 Xout@end | 0.2860 | 1.3336 | 2.3545 | pass |
| u7 Sf_max | 0.0000 | 0.0000 | 0.6719 | pass |
| u7 psi_b_max | 0.0000 | 0.0000 | 0.0050 | pass |
| u7 t95 | 0.0015 | 0.0032 | 0.0050 | pass |
| u8 F@storm | 0.2688 | 1.2784 | 2.5273 | pass |
| u8 CI@storm | 0.0887 | 0.1061 | 3.2775 | pass |
| u8 passed_on@storm | 0.7232 | 0.7163 | 21.8015 | pass |
| u8 Xout@storm | 0.2688 | 1.2784 | 1.9272 | pass |
| u8 F@end | 0.2790 | 1.3047 | 2.5393 | pass |
| u8 CI@end | 0.0907 | 0.1003 | 3.2882 | pass |
| u8 passed_on@end | 0.7410 | 0.6924 | 21.8490 | pass |
| u8 Xout@end | 0.2867 | 1.3314 | 2.3553 | pass |
| u8 Sf_max | 0.0000 | 0.0000 | 0.6719 | pass |
| u8 psi_b_max | 0.0000 | 0.0000 | 0.0050 | pass |
| u8 t95 | 0.0015 | 0.0032 | 0.0050 | pass |
| u9 F@storm | 0.2689 | 1.2774 | 2.5274 | pass |
| u9 CI@storm | 0.0886 | 0.1057 | 3.2776 | pass |
| u9 passed_on@storm | 0.8129 | 0.8203 | 24.5024 | pass |
| u9 Xout@storm | 0.2689 | 1.2774 | 1.9273 | pass |
| u9 F@end | 0.2787 | 1.3026 | 2.5401 | pass |
| u9 CI@end | 0.0902 | 0.0988 | 3.2892 | pass |
| u9 passed_on@end | 0.8312 | 0.7912 | 24.5597 | pass |
| u9 Xout@end | 0.2861 | 1.3295 | 2.3559 | pass |
| u9 Sf_max | 0.0000 | 0.0000 | 0.6719 | pass |
| u9 psi_b_max | 0.0000 | 0.0000 | 0.0050 | pass |
| u9 t95 | 0.0015 | 0.0032 | 0.0050 | pass |
| end outlet@storm | 0.8129 | 0.8203 | 24.5024 | pass |
| end outlet@end | 0.8312 | 0.7912 | 24.5597 | pass |
| end peak | 2.2308 | 3.7713 | 146.2287 | pass |
| end t10 | 0.0010 | 0.0015 | 0.0050 | pass |
| end t50 | 0.0005 | 0.0003 | 0.0050 | pass |
| end t90 | 0.0003 | 0.0002 | 0.0050 | pass |



### T8. H4: the largest e (|half step − registered step| / mark; the limit is 0.25)


| Soil | H4 | Largest five |
|---|---|---|
| loam | passes | u1 t95 0.114; u2 t95 0.085; u3 t95 0.084; u4 t95 0.084; u5 t95 0.084 |
| clay | passes | u1 t95 0.011; u2 t95 0.011; u3 t95 0.006; u1 Xout@end 0.006; u4 t95 0.006 |


### T9. H6: the cost runs, each alone, process wall times [s]


| Chain | Walls | Median | Limit | H6 |
|---|---|---|---|---|
| C1_chain_loam_long_F1 | 86.8 / 87.0 / 86.8 | 86.8 | 600 | passes |
| C2_chain_loam_two_F1 | 126.0 / 125.4 / 125.8 | 125.8 | 1200 | passes |
| C3_chain_clay_long_F1 | 436.1 / 441.2 / 437.6 | 437.6 | 600 | passes |
| C4_chain_clay_two_F1 | 853.3 / 865.3 / 851.9 | 853.3 | 1200 | passes |


### T11. The gated values themselves (§3): per unit, F, C + I, the water passed on and gross X out at every reading time [L/m], S_f max [L/m], psi_b max [m], t95 [d]


**clay long**

| Run | Unit | F@storm | CI@storm | passed_on@storm | Xout@storm | F@end | CI@end | passed_on@end | Xout@end | S_f max | psi_b max | t95 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| strip S3 | u1 | 117.702 | 157.377 | 142.431 | 87.696 | 117.955 | 157.486 | 142.514 | 108.799 | 33.594 | 0.31253 | 0.15577 |
| strip S3 | u2 | 126.364 | 164.430 | 277.621 | 96.359 | 126.699 | 164.644 | 277.870 | 117.531 | 33.594 | 0.31272 | 0.10286 |
| strip S3 | u3 | 126.074 | 163.934 | 413.169 | 96.068 | 126.464 | 164.219 | 413.651 | 117.287 | 33.594 | 0.31285 | 0.10282 |
| strip S3 | u4 | 126.072 | 163.930 | 548.606 | 96.066 | 126.510 | 164.275 | 549.376 | 117.326 | 33.594 | 0.31297 | 0.10282 |
| strip S3 | u5 | 126.078 | 163.939 | 683.932 | 96.073 | 126.559 | 164.338 | 685.037 | 117.369 | 33.594 | 0.31307 | 0.10282 |
| strip S3 | u6 | 126.085 | 163.947 | 819.154 | 96.080 | 126.604 | 164.397 | 820.641 | 117.409 | 33.594 | 0.31317 | 0.10282 |
| strip S3 | u7 | 126.091 | 163.956 | 954.281 | 96.086 | 126.647 | 164.451 | 956.190 | 117.447 | 33.594 | 0.31325 | 0.10282 |
| strip S3 | u8 | 126.097 | 163.964 | 1089.317 | 96.092 | 126.687 | 164.502 | 1091.688 | 117.482 | 33.594 | 0.31334 | 0.10282 |
| strip S3 | u9 | 126.108 | 163.981 | 1224.259 | 96.103 | 126.730 | 164.560 | 1227.127 | 117.520 | 33.594 | 0.31341 | 0.10282 |
| chain C3 | u1 | 118.037 | 157.909 | 141.900 | 88.032 | 118.291 | 158.018 | 141.982 | 109.125 | 33.594 | 0.31253 | 0.15592 |
| chain C3 | u2 | 126.033 | 163.893 | 277.626 | 96.028 | 126.368 | 164.107 | 277.875 | 117.191 | 33.594 | 0.31272 | 0.10288 |
| chain C3 | u3 | 126.059 | 163.915 | 413.194 | 96.054 | 126.451 | 164.202 | 413.672 | 117.268 | 33.594 | 0.31285 | 0.10281 |
| chain C3 | u4 | 126.069 | 163.927 | 548.635 | 96.063 | 126.509 | 164.275 | 549.398 | 117.320 | 33.594 | 0.31297 | 0.10281 |
| chain C3 | u5 | 126.076 | 163.937 | 683.962 | 96.071 | 126.559 | 164.339 | 685.059 | 117.364 | 33.594 | 0.31307 | 0.10281 |
| chain C3 | u6 | 126.083 | 163.946 | 819.186 | 96.078 | 126.604 | 164.397 | 820.662 | 117.404 | 33.594 | 0.31317 | 0.10281 |
| chain C3 | u7 | 126.090 | 163.954 | 954.314 | 96.084 | 126.646 | 164.452 | 956.210 | 117.441 | 33.594 | 0.31325 | 0.10281 |
| chain C3 | u8 | 126.095 | 163.962 | 1089.353 | 96.090 | 126.686 | 164.503 | 1091.707 | 117.476 | 33.594 | 0.31334 | 0.10281 |
| chain C3 | u9 | 126.101 | 163.969 | 1224.306 | 96.095 | 126.724 | 164.551 | 1227.156 | 117.510 | 33.594 | 0.31341 | 0.10281 |


**loam long**

| Run | Unit | F@storm | CI@storm | passed_on@storm | Xout@storm | F@end | CI@end | passed_on@end | Xout@end | S_f max | psi_b max | t95 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| strip S1 | u1 | 153.833 | 241.757 | 58.122 | 123.828 | 155.660 | 241.851 | 58.149 | 150.094 | 33.594 | 0.31228 | 0.30711 |
| strip S1 | u2 | 179.341 | 260.977 | 96.891 | 149.335 | 181.243 | 261.175 | 96.974 | 175.667 | 33.594 | 0.31243 | 0.21793 |
| strip S1 | u3 | 179.452 | 260.118 | 136.424 | 149.447 | 181.413 | 260.391 | 136.583 | 175.830 | 33.594 | 0.31253 | 0.21752 |
| strip S1 | u4 | 179.509 | 260.125 | 175.869 | 149.504 | 181.518 | 260.461 | 176.122 | 175.932 | 33.594 | 0.31261 | 0.21752 |
| strip S1 | u5 | 179.523 | 260.135 | 215.234 | 149.518 | 181.576 | 260.525 | 215.597 | 175.986 | 33.594 | 0.31269 | 0.21752 |
| strip S1 | u6 | 179.532 | 260.143 | 254.526 | 149.526 | 181.623 | 260.583 | 255.014 | 176.030 | 33.594 | 0.31275 | 0.21752 |
| strip S1 | u7 | 179.538 | 260.150 | 293.751 | 149.532 | 181.665 | 260.637 | 294.377 | 176.070 | 33.594 | 0.31281 | 0.21752 |
| strip S1 | u8 | 179.543 | 260.156 | 332.914 | 149.538 | 181.704 | 260.687 | 333.691 | 176.106 | 33.594 | 0.31287 | 0.21752 |
| strip S1 | u9 | 179.555 | 260.175 | 372.003 | 149.549 | 181.748 | 260.747 | 372.943 | 176.148 | 33.594 | 0.31292 | 0.21752 |
| chain C1 | u1 | 153.926 | 242.722 | 57.158 | 123.921 | 155.755 | 242.817 | 57.183 | 150.188 | 33.594 | 0.31227 | 0.30746 |
| chain C1 | u2 | 178.750 | 259.715 | 97.189 | 148.745 | 180.654 | 259.915 | 97.267 | 175.074 | 33.594 | 0.31243 | 0.21793 |
| chain C1 | u3 | 179.439 | 260.085 | 136.755 | 149.434 | 181.401 | 260.360 | 136.907 | 175.817 | 33.594 | 0.31253 | 0.21753 |
| chain C1 | u4 | 179.514 | 260.126 | 176.200 | 149.508 | 181.525 | 260.463 | 176.444 | 175.937 | 33.594 | 0.31261 | 0.21752 |
| chain C1 | u5 | 179.527 | 260.137 | 215.562 | 149.521 | 181.579 | 260.530 | 215.914 | 175.988 | 33.594 | 0.31269 | 0.21752 |
| chain C1 | u6 | 179.534 | 260.145 | 254.852 | 149.528 | 181.624 | 260.588 | 255.326 | 176.030 | 33.594 | 0.31275 | 0.21752 |
| chain C1 | u7 | 179.540 | 260.152 | 294.075 | 149.534 | 181.665 | 260.642 | 294.684 | 176.069 | 33.594 | 0.31281 | 0.21752 |
| chain C1 | u8 | 179.545 | 260.158 | 333.235 | 149.539 | 181.705 | 260.690 | 333.994 | 176.106 | 33.594 | 0.31287 | 0.21752 |
| chain C1 | u9 | 179.550 | 260.164 | 372.336 | 149.544 | 181.743 | 260.739 | 373.255 | 176.141 | 33.594 | 0.31292 | 0.21752 |


**loam two-storm**

| Run | Unit | F@s1 | CI@s1 | passed_on@s1 | Xout@s1 | F@gap | CI@gap | passed_on@gap | Xout@gap | F@s2 | CI@s2 | passed_on@s2 | Xout@s2 | F@end | CI@end | passed_on@end | Xout@end | S_f max | psi_b max | t95 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| strip S2 | u1 | 72.667 | 129.599 | 20.336 | 48.040 | 74.416 | 129.657 | 20.343 | 67.190 | 154.202 | 246.542 | 53.335 | 124.197 | 156.028 | 246.639 | 53.361 | 150.458 | 33.594 | 0.31228 | 0.63355 |
| strip S2 | u2 | 91.893 | 148.760 | 21.462 | 61.888 | 93.378 | 148.865 | 21.478 | 85.500 | 181.973 | 270.856 | 82.222 | 151.968 | 183.876 | 271.058 | 82.303 | 178.295 | 33.594 | 0.31244 | 0.21793 |
| strip S2 | u3 | 92.674 | 149.218 | 22.062 | 62.668 | 94.213 | 149.387 | 22.091 | 86.322 | 182.481 | 270.298 | 111.571 | 152.476 | 184.444 | 270.576 | 111.727 | 178.857 | 33.594 | 0.31254 | 0.21752 |
| strip S2 | u4 | 92.748 | 149.256 | 22.590 | 62.743 | 94.313 | 149.459 | 22.632 | 86.419 | 182.584 | 270.326 | 140.811 | 152.578 | 184.596 | 270.666 | 141.061 | 179.005 | 33.594 | 0.31262 | 0.21752 |
| strip S2 | u5 | 92.758 | 149.261 | 23.082 | 62.753 | 94.345 | 149.494 | 23.138 | 86.448 | 182.617 | 270.356 | 169.948 | 152.612 | 184.672 | 270.751 | 170.309 | 179.078 | 33.594 | 0.31270 | 0.21752 |
| strip S2 | u6 | 92.761 | 149.263 | 23.546 | 62.755 | 94.368 | 149.522 | 23.616 | 86.469 | 182.641 | 270.383 | 198.992 | 152.635 | 184.735 | 270.828 | 199.481 | 179.138 | 33.594 | 0.31276 | 0.21752 |
| strip S2 | u7 | 92.761 | 149.264 | 23.983 | 62.756 | 94.388 | 149.547 | 24.070 | 86.486 | 182.661 | 270.407 | 227.951 | 152.656 | 184.791 | 270.899 | 228.582 | 179.191 | 33.594 | 0.31282 | 0.21752 |
| strip S2 | u8 | 92.762 | 149.264 | 24.396 | 62.756 | 94.405 | 149.569 | 24.500 | 86.502 | 182.680 | 270.430 | 256.831 | 152.674 | 184.844 | 270.965 | 257.617 | 179.241 | 33.594 | 0.31288 | 0.21752 |
| strip S2 | u9 | 92.762 | 149.267 | 24.784 | 62.757 | 94.422 | 149.594 | 24.906 | 86.517 | 182.703 | 270.465 | 285.621 | 152.698 | 184.899 | 271.042 | 286.575 | 179.295 | 33.594 | 0.31294 | 0.21752 |
| chain C2 | u1 | 72.664 | 129.629 | 20.307 | 48.051 | 74.412 | 129.687 | 20.313 | 67.193 | 154.309 | 247.510 | 52.368 | 124.303 | 156.138 | 247.605 | 52.395 | 150.569 | 33.594 | 0.31228 | 0.63513 |
| chain C2 | u2 | 91.916 | 148.725 | 21.467 | 61.910 | 93.400 | 148.830 | 21.483 | 85.518 | 181.417 | 269.638 | 82.474 | 151.412 | 183.319 | 269.837 | 82.558 | 177.736 | 33.594 | 0.31244 | 0.21793 |
| chain C2 | u3 | 92.681 | 149.217 | 22.067 | 62.676 | 94.218 | 149.388 | 22.095 | 86.328 | 182.481 | 270.257 | 111.864 | 152.476 | 184.442 | 270.533 | 112.026 | 178.853 | 33.594 | 0.31254 | 0.21753 |
| chain C2 | u4 | 92.757 | 149.263 | 22.587 | 62.751 | 94.319 | 149.466 | 22.629 | 86.427 | 182.606 | 270.338 | 141.091 | 152.600 | 184.616 | 270.676 | 141.350 | 179.024 | 33.594 | 0.31262 | 0.21752 |
| chain C2 | u5 | 92.763 | 149.267 | 23.072 | 62.758 | 94.348 | 149.501 | 23.127 | 86.454 | 182.637 | 270.373 | 170.211 | 152.632 | 184.690 | 270.768 | 170.582 | 179.095 | 33.594 | 0.31270 | 0.21752 |
| chain C2 | u6 | 92.765 | 149.268 | 23.528 | 62.759 | 94.369 | 149.529 | 23.599 | 86.473 | 182.660 | 270.400 | 199.239 | 152.654 | 184.751 | 270.845 | 199.737 | 179.152 | 33.594 | 0.31276 | 0.21752 |
| chain C2 | u7 | 92.765 | 149.268 | 23.959 | 62.760 | 94.388 | 149.552 | 24.047 | 86.491 | 182.679 | 270.423 | 228.182 | 152.674 | 184.807 | 270.914 | 228.823 | 179.206 | 33.594 | 0.31282 | 0.21752 |
| chain C2 | u8 | 92.765 | 149.269 | 24.366 | 62.760 | 94.406 | 149.576 | 24.471 | 86.507 | 182.698 | 270.447 | 257.045 | 152.692 | 184.860 | 270.983 | 257.840 | 179.257 | 33.594 | 0.31288 | 0.21752 |
| chain C2 | u9 | 92.765 | 149.269 | 24.751 | 62.760 | 94.422 | 149.597 | 24.874 | 86.522 | 182.715 | 270.468 | 285.832 | 152.710 | 184.910 | 271.044 | 286.796 | 179.304 | 33.594 | 0.31294 | 0.21752 |


**clay two-storm**

| Run | Unit | F@s1 | CI@s1 | passed_on@s1 | Xout@s1 | F@gap | CI@gap | passed_on@gap | Xout@gap | F@s2 | CI@s2 | passed_on@s2 | Xout@s2 | F@end | CI@end | passed_on@end | Xout@end | S_f max | psi_b max | t95 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| strip S4 | u1 | 72.709 | 100.186 | 49.638 | 42.704 | 72.931 | 100.295 | 49.705 | 61.359 | 128.165 | 171.019 | 128.787 | 98.159 | 128.418 | 171.129 | 128.871 | 119.256 | 33.594 | 0.31254 | 0.15577 |
| strip S4 | u2 | 81.959 | 107.962 | 91.324 | 51.953 | 82.259 | 108.178 | 91.527 | 70.642 | 139.701 | 180.155 | 248.249 | 109.696 | 140.037 | 180.371 | 248.500 | 130.862 | 33.594 | 0.31272 | 0.10286 |
| strip S4 | u3 | 81.851 | 107.717 | 133.128 | 51.845 | 82.210 | 108.006 | 133.521 | 70.572 | 139.394 | 179.532 | 368.194 | 109.388 | 139.784 | 179.818 | 368.682 | 130.600 | 33.594 | 0.31286 | 0.10282 |
| strip S4 | u4 | 81.855 | 107.723 | 174.817 | 51.850 | 82.264 | 108.076 | 175.444 | 70.612 | 139.416 | 179.556 | 488.000 | 109.410 | 139.853 | 179.901 | 488.781 | 130.661 | 33.594 | 0.31298 | 0.10282 |
| strip S4 | u5 | 81.860 | 107.729 | 216.404 | 51.854 | 82.313 | 108.139 | 217.305 | 70.648 | 139.452 | 179.603 | 607.654 | 109.447 | 139.932 | 180.002 | 608.779 | 130.733 | 33.594 | 0.31308 | 0.10282 |
| strip S4 | u6 | 81.864 | 107.734 | 257.898 | 51.858 | 82.358 | 108.197 | 259.108 | 70.681 | 139.488 | 179.649 | 727.168 | 109.482 | 140.006 | 180.096 | 728.682 | 130.801 | 33.594 | 0.31318 | 0.10282 |
| strip S4 | u7 | 81.867 | 107.739 | 299.305 | 51.862 | 82.399 | 108.250 | 300.858 | 70.711 | 139.520 | 179.691 | 846.551 | 109.515 | 140.074 | 180.184 | 848.498 | 130.865 | 33.594 | 0.31327 | 0.10282 |
| strip S4 | u8 | 81.870 | 107.744 | 340.631 | 51.865 | 82.438 | 108.300 | 342.558 | 70.739 | 139.551 | 179.731 | 965.811 | 109.546 | 140.139 | 180.267 | 968.231 | 130.924 | 33.594 | 0.31335 | 0.10282 |
| strip S4 | u9 | 81.876 | 107.754 | 381.873 | 51.871 | 82.477 | 108.353 | 384.205 | 70.769 | 139.587 | 179.780 | 1084.943 | 109.581 | 140.206 | 180.357 | 1087.874 | 130.987 | 33.594 | 0.31343 | 0.10282 |
| chain C4 | u1 | 72.831 | 100.422 | 49.402 | 42.826 | 73.053 | 100.536 | 49.464 | 61.456 | 128.530 | 171.735 | 128.071 | 98.524 | 128.784 | 171.844 | 128.156 | 119.612 | 33.594 | 0.31254 | 0.15592 |
| chain C4 | u2 | 81.826 | 107.696 | 91.355 | 51.820 | 82.129 | 107.919 | 91.545 | 70.490 | 139.268 | 179.407 | 248.281 | 109.263 | 139.601 | 179.620 | 248.536 | 130.416 | 33.594 | 0.31272 | 0.10288 |
| chain C4 | u3 | 81.848 | 107.715 | 133.162 | 51.843 | 82.213 | 108.013 | 133.531 | 70.561 | 139.363 | 179.494 | 368.266 | 109.358 | 139.753 | 179.779 | 368.757 | 130.560 | 33.594 | 0.31286 | 0.10281 |
| chain C4 | u4 | 81.854 | 107.722 | 174.852 | 51.849 | 82.269 | 108.084 | 175.447 | 70.605 | 139.410 | 179.552 | 488.075 | 109.405 | 139.847 | 179.897 | 488.860 | 130.648 | 33.594 | 0.31298 | 0.10281 |
| chain C4 | u5 | 81.859 | 107.728 | 216.440 | 51.853 | 82.317 | 108.146 | 217.301 | 70.642 | 139.450 | 179.602 | 607.730 | 109.445 | 139.929 | 180.001 | 608.859 | 130.725 | 33.594 | 0.31308 | 0.10281 |
| chain C4 | u6 | 81.863 | 107.734 | 257.934 | 51.857 | 82.362 | 108.203 | 259.098 | 70.675 | 139.482 | 179.647 | 727.245 | 109.477 | 140.000 | 180.096 | 728.763 | 130.790 | 33.594 | 0.31318 | 0.10281 |
| chain C4 | u7 | 81.866 | 107.739 | 299.342 | 51.861 | 82.403 | 108.256 | 300.842 | 70.706 | 139.515 | 179.690 | 846.629 | 109.509 | 140.068 | 180.184 | 848.579 | 130.855 | 33.594 | 0.31327 | 0.10281 |
| chain C4 | u8 | 81.870 | 107.743 | 340.668 | 51.864 | 82.441 | 108.305 | 342.537 | 70.735 | 139.545 | 179.730 | 965.890 | 109.540 | 140.133 | 180.267 | 968.312 | 130.915 | 33.594 | 0.31335 | 0.10281 |
| chain C4 | u9 | 81.873 | 107.748 | 381.917 | 51.867 | 82.477 | 108.352 | 384.185 | 70.763 | 139.574 | 179.768 | 1085.035 | 109.569 | 140.193 | 180.346 | 1087.966 | 130.971 | 33.594 | 0.31343 | 0.10281 |


**loam long, H3 and H4 chains**

| Run | Unit | F@storm | CI@storm | passed_on@storm | Xout@storm | F@end | CI@end | passed_on@end | Xout@end | S_f max | psi_b max | t95 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| C5 F0 | u1 | 151.506 | 243.092 | 56.785 | 121.500 | 153.199 | 243.190 | 56.810 | 147.563 | 33.594 | 0.31227 | 0.31059 |
| C5 F0 | u2 | 176.222 | 259.821 | 96.708 | 146.217 | 177.991 | 260.024 | 96.786 | 172.342 | 33.594 | 0.31243 | 0.22293 |
| C5 F0 | u3 | 176.886 | 260.178 | 136.180 | 146.880 | 178.713 | 260.454 | 136.332 | 173.060 | 33.594 | 0.31253 | 0.22242 |
| C5 F0 | u4 | 176.952 | 260.218 | 175.532 | 146.946 | 178.826 | 260.557 | 175.775 | 173.170 | 33.594 | 0.31261 | 0.22241 |
| C5 F0 | u5 | 176.969 | 260.231 | 214.800 | 146.963 | 178.884 | 260.625 | 215.149 | 173.225 | 33.594 | 0.31268 | 0.22241 |
| C5 F0 | u6 | 176.978 | 260.240 | 253.995 | 146.973 | 178.932 | 260.683 | 254.467 | 173.270 | 33.594 | 0.31275 | 0.22241 |
| C5 F0 | u7 | 176.985 | 260.247 | 293.122 | 146.980 | 178.975 | 260.738 | 293.729 | 173.311 | 33.594 | 0.31281 | 0.22241 |
| C5 F0 | u8 | 176.991 | 260.254 | 332.187 | 146.985 | 179.014 | 260.788 | 332.941 | 173.347 | 33.594 | 0.31287 | 0.22241 |
| C5 F0 | u9 | 176.996 | 260.260 | 371.192 | 146.990 | 179.051 | 260.835 | 372.106 | 173.382 | 33.594 | 0.31292 | 0.22241 |
| C1 F1 | u1 | 153.926 | 242.722 | 57.158 | 123.921 | 155.755 | 242.817 | 57.183 | 150.188 | 33.594 | 0.31227 | 0.30746 |
| C1 F1 | u2 | 178.750 | 259.715 | 97.189 | 148.745 | 180.654 | 259.915 | 97.267 | 175.074 | 33.594 | 0.31243 | 0.21793 |
| C1 F1 | u3 | 179.439 | 260.085 | 136.755 | 149.434 | 181.401 | 260.360 | 136.907 | 175.817 | 33.594 | 0.31253 | 0.21753 |
| C1 F1 | u4 | 179.514 | 260.126 | 176.200 | 149.508 | 181.525 | 260.463 | 176.444 | 175.937 | 33.594 | 0.31261 | 0.21752 |
| C1 F1 | u5 | 179.527 | 260.137 | 215.562 | 149.521 | 181.579 | 260.530 | 215.914 | 175.988 | 33.594 | 0.31269 | 0.21752 |
| C1 F1 | u6 | 179.534 | 260.145 | 254.852 | 149.528 | 181.624 | 260.588 | 255.326 | 176.030 | 33.594 | 0.31275 | 0.21752 |
| C1 F1 | u7 | 179.540 | 260.152 | 294.075 | 149.534 | 181.665 | 260.642 | 294.684 | 176.069 | 33.594 | 0.31281 | 0.21752 |
| C1 F1 | u8 | 179.545 | 260.158 | 333.235 | 149.539 | 181.705 | 260.690 | 333.994 | 176.106 | 33.594 | 0.31287 | 0.21752 |
| C1 F1 | u9 | 179.550 | 260.164 | 372.336 | 149.544 | 181.743 | 260.739 | 373.255 | 176.141 | 33.594 | 0.31292 | 0.21752 |
| C6 F2 | u1 | 154.834 | 242.338 | 57.544 | 124.828 | 156.721 | 242.430 | 57.570 | 151.185 | 33.594 | 0.31227 | 0.30572 |
| C6 F2 | u2 | 179.791 | 259.511 | 97.780 | 149.786 | 181.752 | 259.707 | 97.863 | 176.203 | 33.594 | 0.31243 | 0.21439 |
| C6 F2 | u3 | 180.451 | 259.865 | 137.567 | 150.446 | 182.471 | 260.138 | 137.724 | 176.917 | 33.594 | 0.31253 | 0.21398 |
| C6 F2 | u4 | 180.519 | 259.903 | 177.235 | 150.513 | 182.586 | 260.240 | 177.484 | 177.029 | 33.594 | 0.31261 | 0.21398 |
| C6 F2 | u5 | 180.535 | 259.916 | 216.819 | 150.530 | 182.645 | 260.306 | 217.178 | 177.086 | 33.594 | 0.31269 | 0.21398 |
| C6 F2 | u6 | 180.544 | 259.924 | 256.330 | 150.539 | 182.692 | 260.366 | 256.812 | 177.131 | 33.594 | 0.31275 | 0.21398 |
| C6 F2 | u7 | 180.546 | 259.930 | 295.775 | 150.541 | 182.731 | 260.417 | 296.395 | 177.167 | 33.594 | 0.31281 | 0.21398 |
| C6 F2 | u8 | 180.551 | 259.936 | 335.158 | 150.546 | 182.770 | 260.468 | 335.927 | 177.203 | 33.594 | 0.31287 | 0.21398 |
| C6 F2 | u9 | 180.556 | 259.942 | 374.481 | 150.551 | 182.806 | 260.515 | 375.412 | 177.237 | 33.594 | 0.31292 | 0.21398 |
| C9 F1 half step | u1 | 153.914 | 242.729 | 57.151 | 123.909 | 155.740 | 242.824 | 57.176 | 150.197 | 33.594 | 0.31227 | 0.30689 |
| C9 F1 half step | u2 | 178.741 | 259.720 | 97.178 | 148.736 | 180.643 | 259.918 | 97.258 | 175.087 | 33.594 | 0.31243 | 0.21750 |
| C9 F1 half step | u3 | 179.429 | 260.087 | 136.742 | 149.423 | 181.388 | 260.362 | 136.896 | 175.828 | 33.594 | 0.31253 | 0.21711 |
| C9 F1 half step | u4 | 179.502 | 260.128 | 176.186 | 149.496 | 181.508 | 260.466 | 176.431 | 175.944 | 33.594 | 0.31261 | 0.21710 |
| C9 F1 half step | u5 | 179.515 | 260.139 | 215.547 | 149.509 | 181.566 | 260.531 | 215.900 | 175.998 | 33.594 | 0.31269 | 0.21710 |
| C9 F1 half step | u6 | 179.522 | 260.146 | 254.835 | 149.517 | 181.613 | 260.589 | 255.311 | 176.043 | 33.594 | 0.31275 | 0.21710 |
| C9 F1 half step | u7 | 179.528 | 260.153 | 294.057 | 149.522 | 181.655 | 260.642 | 294.669 | 176.083 | 33.594 | 0.31281 | 0.21710 |
| C9 F1 half step | u8 | 179.533 | 260.160 | 333.216 | 149.528 | 181.694 | 260.692 | 333.977 | 176.119 | 33.594 | 0.31287 | 0.21710 |
| C9 F1 half step | u9 | 179.538 | 260.166 | 372.315 | 149.533 | 181.731 | 260.739 | 373.238 | 176.154 | 33.594 | 0.31292 | 0.21710 |


**clay long, H3 and H4 chains**

| Run | Unit | F@storm | CI@storm | passed_on@storm | Xout@storm | F@end | CI@end | passed_on@end | Xout@end | S_f max | psi_b max | t95 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| C7 F0 | u1 | 116.967 | 157.936 | 141.868 | 86.961 | 117.196 | 158.049 | 141.951 | 108.002 | 33.594 | 0.31253 | 0.15775 |
| C7 F0 | u2 | 124.750 | 163.779 | 277.707 | 94.745 | 125.058 | 163.997 | 277.953 | 115.855 | 33.594 | 0.31272 | 0.10607 |
| C7 F0 | u3 | 124.779 | 163.806 | 413.382 | 94.773 | 125.145 | 164.099 | 413.854 | 115.934 | 33.594 | 0.31285 | 0.10605 |
| C7 F0 | u4 | 124.788 | 163.818 | 548.929 | 94.783 | 125.202 | 164.170 | 549.683 | 115.985 | 33.594 | 0.31297 | 0.10605 |
| C7 F0 | u5 | 124.796 | 163.828 | 684.363 | 94.791 | 125.252 | 164.235 | 685.448 | 116.029 | 33.594 | 0.31307 | 0.10605 |
| C7 F0 | u6 | 124.804 | 163.838 | 819.693 | 94.798 | 125.297 | 164.295 | 821.153 | 116.069 | 33.594 | 0.31317 | 0.10605 |
| C7 F0 | u7 | 124.810 | 163.847 | 954.926 | 94.805 | 125.340 | 164.350 | 956.802 | 116.107 | 33.594 | 0.31326 | 0.10605 |
| C7 F0 | u8 | 124.817 | 163.856 | 1090.069 | 94.812 | 125.381 | 164.403 | 1092.399 | 116.144 | 33.594 | 0.31334 | 0.10605 |
| C7 F0 | u9 | 124.823 | 163.864 | 1225.126 | 94.818 | 125.421 | 164.452 | 1227.947 | 116.180 | 33.594 | 0.31342 | 0.10605 |
| C3 F1 | u1 | 118.037 | 157.909 | 141.900 | 88.032 | 118.291 | 158.018 | 141.982 | 109.125 | 33.594 | 0.31253 | 0.15592 |
| C3 F1 | u2 | 126.033 | 163.893 | 277.626 | 96.028 | 126.368 | 164.107 | 277.875 | 117.191 | 33.594 | 0.31272 | 0.10288 |
| C3 F1 | u3 | 126.059 | 163.915 | 413.194 | 96.054 | 126.451 | 164.202 | 413.672 | 117.268 | 33.594 | 0.31285 | 0.10281 |
| C3 F1 | u4 | 126.069 | 163.927 | 548.635 | 96.063 | 126.509 | 164.275 | 549.398 | 117.320 | 33.594 | 0.31297 | 0.10281 |
| C3 F1 | u5 | 126.076 | 163.937 | 683.962 | 96.071 | 126.559 | 164.339 | 685.059 | 117.364 | 33.594 | 0.31307 | 0.10281 |
| C3 F1 | u6 | 126.083 | 163.946 | 819.186 | 96.078 | 126.604 | 164.397 | 820.662 | 117.404 | 33.594 | 0.31317 | 0.10281 |
| C3 F1 | u7 | 126.090 | 163.954 | 954.314 | 96.084 | 126.646 | 164.452 | 956.210 | 117.441 | 33.594 | 0.31325 | 0.10281 |
| C3 F1 | u8 | 126.095 | 163.962 | 1089.353 | 96.090 | 126.686 | 164.503 | 1091.707 | 117.476 | 33.594 | 0.31334 | 0.10281 |
| C3 F1 | u9 | 126.101 | 163.969 | 1224.306 | 96.095 | 126.724 | 164.551 | 1227.156 | 117.510 | 33.594 | 0.31341 | 0.10281 |
| C8 F2 | u1 | 118.291 | 157.813 | 141.997 | 88.286 | 118.555 | 157.919 | 142.081 | 109.397 | 33.594 | 0.31253 | 0.15478 |
| C8 F2 | u2 | 126.304 | 163.804 | 277.813 | 96.299 | 126.646 | 164.014 | 278.068 | 117.475 | 33.594 | 0.31272 | 0.10140 |
| C8 F2 | u3 | 126.329 | 163.827 | 413.470 | 96.324 | 126.727 | 164.110 | 413.958 | 117.549 | 33.594 | 0.31285 | 0.10136 |
| C8 F2 | u4 | 126.338 | 163.839 | 549.000 | 96.333 | 126.785 | 164.182 | 549.775 | 117.601 | 33.594 | 0.31297 | 0.10136 |
| C8 F2 | u5 | 126.346 | 163.848 | 684.416 | 96.340 | 126.835 | 164.247 | 685.528 | 117.647 | 33.594 | 0.31307 | 0.10136 |
| C8 F2 | u6 | 126.352 | 163.857 | 819.730 | 96.347 | 126.882 | 164.306 | 821.222 | 117.689 | 33.594 | 0.31316 | 0.10136 |
| C8 F2 | u7 | 126.359 | 163.866 | 954.948 | 96.353 | 126.925 | 164.361 | 956.860 | 117.727 | 33.594 | 0.31325 | 0.10136 |
| C8 F2 | u8 | 126.364 | 163.873 | 1090.076 | 96.359 | 126.965 | 164.412 | 1092.448 | 117.763 | 33.594 | 0.31333 | 0.10136 |
| C8 F2 | u9 | 126.370 | 163.881 | 1225.118 | 96.364 | 127.003 | 164.461 | 1227.987 | 117.796 | 33.594 | 0.31341 | 0.10136 |
| C10 F1 half step | u1 | 118.036 | 157.906 | 141.902 | 88.030 | 118.291 | 158.015 | 141.985 | 109.139 | 33.594 | 0.31253 | 0.15587 |
| C10 F1 half step | u2 | 126.031 | 163.887 | 277.635 | 96.025 | 126.366 | 164.102 | 277.883 | 117.200 | 33.594 | 0.31272 | 0.10282 |
| C10 F1 half step | u3 | 126.058 | 163.911 | 413.206 | 96.053 | 126.450 | 164.200 | 413.683 | 117.276 | 33.594 | 0.31285 | 0.10278 |
| C10 F1 half step | u4 | 126.069 | 163.924 | 548.649 | 96.063 | 126.508 | 164.275 | 549.408 | 117.328 | 33.594 | 0.31297 | 0.10278 |
| C10 F1 half step | u5 | 126.074 | 163.933 | 683.980 | 96.068 | 126.558 | 164.337 | 685.071 | 117.372 | 33.594 | 0.31307 | 0.10278 |
| C10 F1 half step | u6 | 126.080 | 163.942 | 819.208 | 96.075 | 126.604 | 164.396 | 820.675 | 117.413 | 33.594 | 0.31317 | 0.10278 |
| C10 F1 half step | u7 | 126.087 | 163.950 | 954.340 | 96.081 | 126.646 | 164.450 | 956.225 | 117.450 | 33.594 | 0.31325 | 0.10278 |
| C10 F1 half step | u8 | 126.093 | 163.958 | 1089.382 | 96.087 | 126.686 | 164.501 | 1091.723 | 117.486 | 33.594 | 0.31334 | 0.10278 |
| C10 F1 half step | u9 | 126.098 | 163.966 | 1224.339 | 96.093 | 126.724 | 164.549 | 1227.174 | 117.519 | 33.594 | 0.31341 | 0.10278 |



### T12. The outlet (§3): the outflow at every reading time [L/m], its peak [L/d per m], and t10, t50, t90 [d], each run against its own final outflow and, for a chain, against its comparator's final as the gates read it


| Case | Run | Crossings against | Outflow 1 | Outflow 2 | Outflow 3 | Outflow 4 | Peak | t10 | t50 | t90 |
|---|---|---|---|---|---|---|---|---|---|---|
| clay long | strip S3 | own | 1224.259 | 1227.127 | – | – | 2927.071 | 0.19128 | 0.38618 | 0.55891 |
| clay long | chain C3 | own | 1224.306 | 1227.156 | – | – | 2926.805 | 0.19127 | 0.38617 | 0.55890 |
| clay long | chain C3 | the strip's final (H2) | – | – | – | – | – | 0.19127 | 0.38617 | 0.55889 |
| loam long | strip S1 | own | 372.003 | 372.943 | – | – | 1549.583 | 0.32323 | 0.47096 | 0.57630 |
| loam long | chain C1 | own | 372.336 | 373.255 | – | – | 1549.252 | 0.32325 | 0.47082 | 0.57626 |
| loam long | chain C1 | the strip's final (H2) | – | – | – | – | – | 0.32320 | 0.47070 | 0.57607 |
| loam two-storm | strip S2 | own | 24.784 | 24.906 | 285.621 | 286.575 | 1584.922 | 0.55645 | 0.70595 | 0.78241 |
| loam two-storm | chain C2 | own | 24.751 | 24.874 | 285.832 | 286.796 | 1584.785 | 0.55713 | 0.70579 | 0.78240 |
| loam two-storm | chain C2 | the strip's final (H2) | – | – | – | – | – | 0.55686 | 0.70571 | 0.78227 |
| clay two-storm | strip S4 | own | 381.873 | 384.205 | 1084.943 | 1087.874 | 2971.808 | 0.18431 | 0.61484 | 0.76426 |
| clay two-storm | chain C4 | own | 381.917 | 384.185 | 1085.035 | 1087.966 | 2971.656 | 0.18431 | 0.61483 | 0.76426 |
| clay two-storm | chain C4 | the strip's final (H2) | – | – | – | – | – | 0.18430 | 0.61481 | 0.76423 |
| loam long, H3 and H4 chains | C5 F0 | own | 371.192 | 372.106 | – | – | 1546.154 | 0.32498 | 0.47137 | 0.57636 |
| loam long, H3 and H4 chains | C5 F0 | F2's final (H3) | – | – | – | – | – | 0.32550 | 0.47264 | 0.57831 |
| loam long, H3 and H4 chains | C1 F1 | own | 372.336 | 373.255 | – | – | 1549.252 | 0.32325 | 0.47082 | 0.57626 |
| loam long, H3 and H4 chains | C1 F1 | F2's final (H3) | – | – | – | – | – | 0.32360 | 0.47166 | 0.57754 |
| loam long, H3 and H4 chains | C6 F2 | own | 374.481 | 375.412 | – | – | 1551.461 | 0.32167 | 0.47028 | 0.57616 |
| loam long, H3 and H4 chains | C9 F1 half step | own | 372.315 | 373.238 | – | – | 1549.931 | 0.32306 | 0.47081 | 0.57626 |
| loam long, H3 and H4 chains | C9 F1 half step | F1's final (H4) | – | – | – | – | – | 0.32307 | 0.47081 | 0.57627 |
| clay long, H3 and H4 chains | C7 F0 | own | 1225.126 | 1227.947 | – | – | 2930.576 | 0.19276 | 0.38657 | 0.55895 |
| clay long, H3 and H4 chains | C7 F0 | F2's final (H3) | – | – | – | – | – | 0.19276 | 0.38657 | 0.55897 |
| clay long, H3 and H4 chains | C3 F1 | own | 1224.306 | 1227.156 | – | – | 2926.805 | 0.19127 | 0.38617 | 0.55890 |
| clay long, H3 and H4 chains | C3 F1 | F2's final (H3) | – | – | – | – | – | 0.19131 | 0.38632 | 0.55916 |
| clay long, H3 and H4 chains | C8 F2 | own | 1225.118 | 1227.987 | – | – | 2924.574 | 0.19030 | 0.38586 | 0.55885 |
| clay long, H3 and H4 chains | C10 F1 half step | own | 1224.339 | 1227.174 | – | – | 2926.848 | 0.19124 | 0.38616 | 0.55889 |
| clay long, H3 and H4 chains | C10 F1 half step | F1's final (H4) | – | – | – | – | – | 0.19124 | 0.38616 | 0.55889 |


Outflow 1–4 are at the case's reading times in order: long storm 0.6 and 0.9 d; two-storm 0.3, 0.5, 0.8 and 1.1 d.


### T10. C11, the one diagnosis round (the loam long chain at F3; capped in unit 9): H3's failed readings at F0 / F1 / F2 / F3


| Reading | F0 / F1 / F2 / F3 | |F1 − F0| | |F2 − F1| | |F3 − F2| | At F3 |
|---|---|---|---|---|---|
| u1 passed_on@storm | 56.7846 / 57.1575 / 57.5438 / 57.7067 | 0.3730 | 0.3862 | 0.1630 | shrinks |
| u1 passed_on@end | 56.8099 / 57.1825 / 57.5700 / 57.7329 | 0.3727 | 0.3874 | 0.1629 | shrinks |
| u2 passed_on@storm | 96.7080 / 97.1888 / 97.7797 / 98.0528 | 0.4808 | 0.5909 | 0.2731 | shrinks |
| u2 passed_on@end | 96.7861 / 97.2673 / 97.8625 / 98.1357 | 0.4812 | 0.5952 | 0.2732 | shrinks |
| u3 passed_on@storm | 136.1797 / 136.7550 / 137.5665 / 137.9553 | 0.5753 | 0.8115 | 0.3887 | shrinks |
| u3 passed_on@end | 136.3316 / 136.9071 / 137.7242 / 138.1131 | 0.5755 | 0.8171 | 0.3889 | shrinks |
| u4 passed_on@storm | 175.5321 / 176.1995 / 177.2345 / 177.7393 | 0.6674 | 1.0350 | 0.5048 | shrinks |
| u4 passed_on@end | 175.7747 / 176.4437 / 177.4842 / 177.9892 | 0.6690 | 1.0405 | 0.5050 | shrinks |
| u5 passed_on@storm | 214.8002 / 215.5620 / 216.8188 / 217.4392 | 0.7618 | 1.2568 | 0.6204 | shrinks |
| u5 passed_on@end | 215.1494 / 215.9136 / 217.1783 / 217.7995 | 0.7642 | 1.2647 | 0.6213 | shrinks |
| u6 passed_on@storm | 253.9949 / 254.8520 / 256.3298 / 257.0662 | 0.8571 | 1.4779 | 0.7364 | shrinks |
| u6 passed_on@end | 254.4667 / 255.3255 / 256.8123 / 257.5494 | 0.8588 | 1.4867 | 0.7372 | shrinks |
| u7 passed_on@storm | 293.1224 / 294.0750 / 295.7751 / 296.6268 | 0.9526 | 1.7001 | 0.8518 | shrinks |
| u7 passed_on@end | 293.7289 / 294.6837 / 296.3953 / 297.2468 | 0.9548 | 1.7116 | 0.8515 | shrinks |
| u8 passed_on@storm | 332.1871 / 333.2352 / 335.1576 / 336.1248 | 1.0482 | 1.9223 | 0.9672 | shrinks |
| u8 passed_on@end | 332.9411 / 333.9940 / 335.9273 / 336.8959 | 1.0529 | 1.9333 | 0.9687 | shrinks |
| u9 passed_on@storm | – | 1.1437 | 2.1445 | not reached (capped) | – |
| u9 passed_on@end | – | 1.1494 | 2.1570 | not reached (capped) | – |
| end outlet@storm | – | 1.1437 | 2.1445 | not reached (capped) | – |
| end outlet@end | – | 1.1494 | 2.1570 | not reached (capped) | – |
| end t10 | – | 0.0019 | 0.0019 | not reached (capped) | – |
| end t50 | – | 0.0010 | 0.0014 | not reached (capped) | – |
| end t90 | – | 0.0008 | 0.0014 | not reached (capped) | – |
