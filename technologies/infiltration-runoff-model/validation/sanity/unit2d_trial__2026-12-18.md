# In-house unit solver trial: record (2026-12-18)

**Accepted by the reviewer (pids-5d), 2026-12-18, after its own checks and Codex's read of the first draft (accept with
changes; all changes taken). Codex did not read this second form.**

- Registration: `docs/plans/2026-12-18-in-house-unit-solver-trial-registration.md` (5df0baf), with the build addendum §9
  accepted by the reviewer before any read run, and the reviewer's supplement §9.19 (declared after smoke values were seen;
  it changes no gate and no outcome).
- Code: 56fc97b (§9 and `prototype/unit2d/`, the code of every N1–N8 run); ea55c26 (the driver only: `n_runs.py` and its test,
  for N9–N11). `git diff 56fc97b ea55c26 -- prototype/unit2d` shows those two files only, so the solver files of every read
  run are identical.
- Reading code: `prototype/unit2d/reading/`, in its second form (§10): it wrote every `_v2` file named here, and its readings
  are identical to the first form's in all 1,843 compared readings and verdicts (`N/compare_v1_v2.json`). The first form,
  which wrote `read_first.json`, `read_n9_n11.json`, `read_g2_F_reference_fixed.json` and `record_tables.md`, is kept in
  `~/parflow-runs/unit2d/N/reading_first_form/`; those files are kept as written.
- Runs: `~/parflow-runs/unit2d/N/` (136 read runs; ledger `ledger.jsonl`; runs used twice `reused.jsonl`). Part R:
  `~/parflow-runs/unit2d/partR/`. Verification: `~/parflow-runs/unit2d/verify4/`.
- Checks by others: the reviewer found the repository's `read_n.py`, `read_n9_n11.py` and `read_g2.py` byte-identical to the
  first-form scratch copies at the time of its read; G2's ten ParFlow references equal `m_record.json`'s values and estimates;
  the two F series recomputed from C + gross X out − net X give (8, 8) values 206.5781 and 156.2758; V3's ParFlow values at
  (1, 1) fed (C, gross X out, C + I at the event's end) equal the record's series; the storage change of ten runs, recomputed
  with separate code, equals rain plus run-on minus outflow within 5e-6 L/m. Codex read the first draft (accept with changes):
  all 76 G1 readings and ten recomputed numbers reproduce, and row 3 is confirmed.
- Decisions belong to Arik. The reviewer gated the build, the runs and this record.

## 1. Outcome

**Registered outcome: row 3, "Fail". G1 fails for loam, and for clay: the registered rule names no working mesh W in
either soil.** The registered table then says: "The trial ends. Fallbacks: ParFlow with thin top layers and K2, within the
record's limits, or another host."

G1 fails on the split of the fill's intake between the channel and the soil: **the split is not established by the
registered rule.** Every other G1 quantity qualifies at F0 or F1. The quantities that are not established on F0–F3 are C and
net X at both reading times in N1, N2, N5 and N6, and I at both times in N2 and N6. Two cases:

- **N2 (loam unfed): the changes grow over the levels run, and C leaves its mark.** C falls 128.15, 126.80, 125.15,
  123.31 L/m (4.84 L/m over F0–F3, against a mark of 2.47); its changes are −1.34, −1.65, −1.84. I and net X move with it.
  Bin 6, beside the fill's upslope wall, grows by about 2.0 L/m per halving (14.86, 17.07, 19.10, 21.09), the pattern that
  the corner caution of §9.12 describes.
- **N1, N5 and N6: each series stays within its own mark, but fails the rule.** The largest range over F0–F3 is 1.14 L/m
  (N1's net X at the event's end); the marks of these quantities are 0.90 to 3.98 L/m. Most of the series rise and then fall;
  N6's I falls and then rises. The rule's "settled" needs differences that do not grow, and its estimate needs differences of
  one sign.

The registered reading at F2 (§2.4: with no W for loam, N9–N11 run at F2 for the record):

| Gate | At F2 | Note |
|---|---|---|
| G0 | passes in all 136 read runs | T1 |
| G1 | **fails** in both soils | no W (above; T2) |
| G1b | N1 17 of 17; N2 10 of 17; N5 13 of 17; N6 13 of 17: **by the rule G1b fails for N2, N5 and N6**, because the G series of N2's C, I, net X and t95, and of N5's and N6's C + I and Q, give no value (their changes grow, or the series turns) | T6 |
| G2 | passes, 12 of 12 rows | the largest is loam unfed C + I, −1.97 L/m against a mark of 4.88 (T7) |
| G3 | passes | N5–N8 complete on every level; the smallest step after a failed attempt is 7.2e-7 d (N8 at F3) against the 1e-7 d line (§2) |
| G4 | **fails for clay** | one quantity, N5's I at the event's end at F2, by 0.02 L/m (§4; T8) |
| G5 | **fails for clay** | N5 171 s, N6 160 s, N7 121 s against 120 s; N8 346 s against 240 s. Loam passes (§4; T9) |

**The reviewer's supplement (§9.19), declared after smoke values were seen; it changes no gate and no outcome.** At
W_tot = F1, the coarsest level at which the totals set qualifies in both soils (C + I, Q, F, gross X out, t95, ψ_b max, S_f
max; I and Q for UNIT-0):

| Reading at W_tot = F1 | Result |
|---|---|
| Totals set (S1) | qualifies at F1 in loam and in clay |
| Floors (N9) | every G1 quantity strictly under a quarter of its mark at F1, and N1 and N5 at F3 |
| G4 | All F1 regularisation checks pass, but **the complete G4 check fails for clay**, because N5's I at the event's end fails at the required finer level F2. On the totals set alone the check passes at F1 and F2; that is a supplementary reading, not a G4 pass |
| G5 | passes: every long storm at most 28.5 s (N5), the two-storm cases 15.4 s (N4) and 73.4 s (N8) |
| G2 | passes, 12 of 12. The largest difference relative to its mark is loam unfed F, −1.09 L/m against 3.13; the largest absolute difference is loam unfed C + I, −1.42 L/m against 4.88 |
| G1b | **fails by the rule on three totals**: N2's t95 and N5's and N6's C + I and Q. Each of those G series stays within 0.2 L/m (t95 within 0.0006 d) over G0–G2; the rule gives no value because the series turns or its small changes do not shrink |

So the totals-set reading is not a clean pass either. Which of the two readings matters for the design tool is Arik's
decision, not this record's.

## 2. What ran

- **V1–V7** on the code of the read runs: `verify4/`, all pass (§9.9).
- **N1–N8** (2026-12-18 18:33 to 20:12): 42 runs, all completed, none capped. Run time 9,120 s of the 5.5 h. N8 at F3 took
  2,592 s, under the 55 min cap of ruling 6; a 30 min cap would have stopped it.
- **N9–N11** (20:16 to 23:04): at F2 as registered, then at F1 (W_tot) by §9.19 S3, under the reviewer's go rulings on order
  and caps. All completed. Eight runs were named in both sets and ran once (`reused.jsonl`). N5 at F3 at ε/4 took 2,724 s and
  at ε/2 1,667 s, under the 55 min cap of the caps ruling; a 30 min cap would have stopped the ε/4 run.
- **Read run time in all:** 24,096 s of the 8 h (the sum of process wall times, ruling 7). Two runs at once, N11 alone, mains
  power checked at each launch, the tree clean at each read run (each run's `settings.json`: kind read, tree clean).
- **G0:** all 136 read runs pass (T1 gives each run's balances and run-on gap).
- **G3 and the smallest steps.** The reader's G3 verdict (second form, `read_first_v2.json` → `G3`) covers N5–N8 at the one
  setting: all complete; the smallest step after a failed attempt is 7.2e-7 d (N8 at F3) against the 1e-7 d line. G3 passes.
  Over all 136 read runs, all settings, the smallest step after a failed attempt is 1.19e-7 d, 19 % above the line, in a
  loam run: N1 at F3 at half the largest step, at 0.1532 d, when the fill's surface ponds. Twelve attempts failed by the
  iteration limit on the fill's top row at its upslope edge (cells 64 and 65 of row 263); the step fell from 3.6e-5 to
  1.19e-7 d before one passed (an iteration-limit failure does not call the fallback, which starts only when the line search
  fails). Over every clay run, all settings, the smallest is 6.5e-7 d (N6 at F1 at ε/4).
  *Seen before the read runs:* all 30 `sweep2` smoke runs completed; their smallest step after a failed attempt was 1.1e-6 d.

## 3. G1 and the working mesh

T2 gives every G1 quantity per row, with its levels, its changes, its mark, the rule's reading and the level it qualifies
from. W_loam: none (ten quantities not established: C and net X at both times in N1 and N2; I at both times in N2). W_clay:
none (ten: C and net X at both times in N5 and N6; I at both times in N6). W: none. The rule's addition (differences under
1 % of the mark count as equal) changes a reading only for S_f max and, in N2, ψ_b max, which are equal on every level.

*Seen before the read runs (§9.14 ruling 10):* the read runs at F0–F2 and G0–G1 repeat the `sweep2` smoke runs bit for bit
(checked on six pairs: readings and step counts identical); the reviewer read `sweep2`'s readings before declaring §9.19.
Before §9.12 (the G2 amendment) both the builder and the reviewer saw the arithmetic-mean smoke values `s5` (loam fed C 198.20,
199.28, 199.17 on F0–F2; Xin 7.32, 8.53, 9.34) and `s6` (clay fed C 128.35, 129.27 on F0–F1), which equal N1's and N5's values
to 0.01 L/m.

## 4. The floors, G4 and G5

- **Floors (T5).** The second-form reader requires both perturbed runs and a floor strictly under a quarter of the mark.
  Every floor is under: the largest share is t95 in loam unfed, 0.49 of a quarter at F2 and 0.46 at F1. No floor sits near
  the boundary, so `readrule.py`'s statement (`>` a quarter for "step- or tolerance-dependent", as in the record's own rule)
  gives the same reading; `readrule.py` is left as committed. *Seen before the read runs:* no smoke run varied the step or the
  stop.
- **G4 (T8).** By the letter, clay fails G4 at the registered level: N5's I at the event's end at F2 is 38.3755, 38.3561 and
  38.3345 L/m at ε, ε/2 and ε/4. The changes are −0.0194 and −0.0216 L/m (0.05 % of I), against a tenth of the mark,
  0.0192 L/m, and they do not shrink (ρ = 1.11). On the same quantity F1 and F3 pass (ρ 0.33 and 0.48). Every other
  quantity passes at every level run. *Seen before the read runs:* no smoke run varied ε (the `s10` runs varied δ alone, before
  the fallback existed).
- **ε and the solver's work (T8, second table).** In clay, failed attempts and fallback uses rise sharply as ε falls on F1:
  N5 12, 96 and 351 failed attempts (9, 98, 365 fallback uses) at ε, ε/2 and ε/4; N6 15, 66, 238 (16, 89, 258). On F2 and F3
  they rise less (N5 F3: 8, 7, 4). Wall time rises as ε falls at every level (N5 F3: 1,141, 1,667, 2,724 s). This bears on how
  far ε can be lowered. At the registered ε, **clay UNIT-0 (N7) is the hardest case for the step control**: 20, 72, 100 and 2
  failed attempts on F0–F3, almost all at the iteration limit (T1); it is the run that misses G5 by 0.8 s.
- **G5 (T9).** G5 uses the process wall time from `cap.json` (process start to exit, output included), as registered, and the
  second-form reader requires three timings unless the first takes over 300 s, each run complete and passing G0. The
  in-process times in `summary.json` are about 0.3 s shorter. N7 at F2: 120.56, 120.78, 120.91 s (median 120.78) against 120 s;
  in-process 120.26, 120.49, 120.60. It fails by either measure. *Seen before the read runs (§9.13):* the smoke timings on F2,
  clay fed 168 s, clay unfed 159 s, clay UNIT-0 122 s, clay two-storm 344 s, with the builder's statement "if W is F2, G5 fails
  for clay"; on F1 every smoke case was under 71 s.

## 5. G1b and G2

- **G1b (T6).** N1 passes every quantity. In N2 the changes of C, I and net X grow on G as on F, and t95 turns (0.30494,
  0.30525, 0.30470 d), so G gives no value for them. In N5 and N6, C + I and Q change by about 0.1 L/m per G halving and the
  changes do not shrink (N5 C + I 167.79, 167.69, 167.59), against marks of 2.8 to 5.6 L/m, so G gives no value. The result is
  the same with F's value at F2 or at F1, and the same in the second-form reader, which reads G with its own mark.
- **G2 (T7).** All 12 rows pass, at the in-house limit and at F1. The references are ParFlow's at full precision from
  `m_record.json`; F's reference is the rule's estimate (§9.12 item 2). *A slip of the builder's, corrected before reporting:*
  the first G2 file (`N/read_g2.json`) took ParFlow's (8, 8) value for the unfed F reference (156.2758) because that series
  reads settled; the corrected files (`N/read_g2_F_reference_fixed.json`, then `N/read_g2_v2.json`) use the rule's estimate,
  156.8459. All pass every row. *Seen before the read runs:* the F2 smoke values C 199.2, Xin 9.3 and C + Xin 208.5 L/m (loam
  fed), seen by both before §9.12 amended G2.
- **The quantities whose ParFlow reference is not established, and the three rows removed from G2** (T7, second table:
  in-house and ParFlow side by side, with the reason each carries no gate). The design-relevant open numbers, in-house on
  F0–F3: loam fed I 83.45, 81.90, 81.49, 81.66 (settled from F1); loam unfed Q 56.81, 57.18, 57.57, 57.73 (settled from F1);
  loam UNIT-0 I 123.29, 121.88, 121.20, 120.89 (settled from F1, estimate 120.61) and Q (estimate 139.18). Loam unfed C, I and
  net X are not established (§1).

## 6. The corner reading (§9.19 S2)

T3 and T4. On F, bin 6 grows by a nearly constant amount per halving in N1 (0.47, 0.50, 0.54), N2 (2.21, 2.03, 2.00) and N6
(0.22, 0.27, 0.29); in N5 it is small and growing (0.01, 0.07, 0.11). Xin's changes decrease, and most are classed "hold" by
S2. N2's C changes hold at −1.3 to −1.8 L/m per halving. G shows the same pattern. T4 sets the in-house bin 6, Xin, C and F
of N1 and N2 beside ParFlow's three series. The fill's total intake F agrees (loam fed 208.75 in-house at F3 against
ParFlow's estimate 208.64; loam unfed 157.12 against 156.85); the split differs (ParFlow's fed diagonal has Xin 16.58 at
(8, 8), the in-house F3 10.00).

**These observations are consistent with the corner and top-layer explanation of §9.12. They do not establish the cause, or
the behaviour at finer levels than those run.**

## 7. Part R (ParFlow 3.15.0, K2, information; T10)

**Part R supports the predicted direction of change in C, bin 6 and Xin. ParFlow's fed C approaches the in-house values;
bin 6 and Xin fall below the in-house F3 values and move away from them; no common limit is established.**

- Fed, depth only: C 192.74, 195.71, 197.22, 198.00 L/m at (1, 4), (1, 8), (1, 16), (1, 32); the rule reads it settled, with
  an estimate of 198.81. The in-house C is 198.75 at F3 and 199.27 at F1 (not established by the rule; §1). Bin 6 6.59 and
  6.30, Xin 9.14 and 8.90 at (1, 16) and (1, 32): below the in-house F3 values (7.75, 10.00), and bin 6 moves away from the
  in-house F1 value (6.71) too.
- Unfed, ParFlow's depth-only C at (1, 16) and (1, 32) is 128.42 and 129.37 L/m. ParFlow has no unfed depth-only runs at
  (1, 2) to (1, 8), so the rule is not applied to it.
- Loam UNIT-0 (beside N3): ParFlow's depth-only I settles at an estimate of 120.67 L/m (the in-house estimate 120.61); Q at
  139.10 (in-house 139.18).
- Part R ran before the reviewer's acceptance and beside the `s7` smoke batch (§9.18).

## 8. The two-storm rows (N4, N8; T11)

Gated for completion and cost only. All six runs completed. T11 gives every volume at the end of each storm and of the event,
with the rule's reading over F1–F3. By the record's code (`unitcell_marks.py`, one unit), the Q2a gap is 2.05, 2.09,
2.11 L/m in loam on F1–F3 (6.8 to 7.0 % of the nominal store, 30.078 L/m; the ParFlow record: 7.2 to 7.3 %) and 1.55 to
1.61 L/m in clay (5.2 to 5.4 %). The Q3a rates differ between storm 1 and storm 2 by 37 to 40 % in loam (the ParFlow record:
36 to 43 %) and 45 to 56 % in clay. So the in-house solver repeats the record's finding that the outward rate is not a
function of ψ_b alone.

## 9. Per-run observables (§3; T1, T12, T13)

T1 gives every read run: steps, failed attempts with their reasons, fallback uses, the smallest step after a failed attempt,
the balances, the run-on gap, the process wall time and the cost counters (assembly, surface projection, linear solves,
meters, other), S's range, the undershoot, the deep pressure change (the reviewer's B3) and the non-finite trial points (none
in any run). In every run S stays in [0.10661, 1.0] and the largest fall of p below its start is at most 1.6e-14 m. The
linear solves take the largest share of the wall time on F2 and F3 (for example N1 at F3: 296 of 414 s). T13 gives every
observable of §2.2 item 9 at the reading times for every N1–N8 run: C, I, UNIT-0's I at the channel's position (for
example N3 at F1: 40.60 L/m at the storm's end, 40.63 at the event's end), the four exchange parts, net X, Q, the run-on and
its applied part, the first column, the four regions' storage change, S_f and its specific-storage part, and the 16 bins.

**The deep pressure change** (cells whose centre is deeper than 1.53 m; no gate; per run in T1): large wherever the wetting
front reaches them: clay UNIT fed and unfed 1.05 to 1.14 m on every level (N5 at F0: 1.06 m at 1.59 m depth), and the
two-storm runs (loam 0.17 to 0.27 m, clay 2.27 to 2.29 m). It is at most 0.001 m in loam long fed, and zero in loam unfed,
loam UNIT-0 and clay UNIT-0. G1 halves those cells. V5's first form showed errors of 54.7 and 20.2 mm (loam) and 98.9 and
45.5 mm (clay) on F0's and F1's spacing in the coarse cells at a water table; that result was overwritten by the second
form's file and is known from its printed output (§9.9).

**Hydrograph and pond** (T12, fed and unfed long storms at F1 and F2; the series are in each run's `series.npz`): the outflow
peaks at the storm's end (loam fed 432 L/d per m, unfed 165; clay fed 577, unfed 324), reaches half its peak at 0.18, 0.26,
0.09 and 0.20 d, and is gone by 0.9 d. The largest pond is under 0.35 L/m. Between F1 and F2 the peaks differ by under 0.2 %
and the half-peak times by up to 2.6 % (N2: 0.266 and 0.259 d).

## 10. Deviations, lapses and corrections

- Part R ran before the reviewer's acceptance, beside the `s7` smoke batch (§9.18). Information only.
- V5's first form was overwritten (§9.9).
- The builder's G2 reference slip (§5), corrected before reporting; every file kept.
- The builder's G3 figure in the first report (7.2e-7 d) covered N1–N8 only; it is the right figure for G3 (one setting), but
  over all runs and settings the smallest is 1.19e-7 d in loam and 6.5e-7 d in clay (§2). Corrected by the reviewer's check.
- **The readers' second form** (Codex's read of the first draft): G0 fails a run that lacks its fill imbalance where there is a
  fill (the first form read a missing value as zero); the floors need both perturbed runs and a floor strictly under a quarter
  (the first form took either run and allowed equality); G1b reads the G family with G's own mark and compares with F's (the
  first form used F's mark for both); G2 reads a missing F estimate as "reference not established", with no gate (the first
  form would have stopped); G3 has an explicit verdict with its threshold (the first form gave its inputs only); G5 needs three
  timings unless the first takes over 300 s, each passing G0 (the first form took any number). Each reader was rerun to a new
  file (`_v2`); `compare_versions.py` compares 1,843 readings and verdicts of the two forms: all identical
  (`N/compare_v1_v2.json`). `record_tables.py` was changed for the reviewer's and Codex's table changes and rerun to
  `N/record_tables_v2.md`; `N/record_tables.md` is kept as written. `readrule.py` is left as committed (§4).
- The reviewer's go rulings for N9–N11 are named here "the go ruling on order" and "the go ruling on caps"; the reviewer's
  message numbered them 7 and 8, which §9.14 already uses for other rulings.
- Tests after code: `n_runs.py`'s first test, `verify/identity.py`'s test and `tests/test_reading.py`'s first seven tests
  (§9.18). The second-form reader changes were written test first. `compare_versions.py` is a check script without a test.

## 11. What this trial cannot show

Registration §5 stands. In addition:

- Codex read two drafts of the registration, not its final text.
- The totals-set reading is a supplement declared after smoke values were seen, and it is not a clean pass either: the
  complete G4 check fails for clay, and G1b fails by the rule on three totals.
- Four F levels and three G levels show neither divergence nor its absence. The corner growth is seen on two mesh families of
  one geometry; its cause is not established here.
- G5's timings are for this laptop, one thread, Python.

## 12. Files

- Reading code (second form): `prototype/unit2d/reading/read_n.py` (G0, G1, W, W_tot, G3, the corner reading, G1b;
  `N/read_first_v2.json`), `read_n9_n11.py` (floors, G4, G5; `N/read_n9_n11_v2.json`), `read_g2.py` (`N/read_g2_v2.json`),
  `two_storm.py` (`N/two_storm.json`; unchanged), `record_tables.py` (Appendix A, `N/record_tables_v2.md`, and
  `N/record_extra_v2.json`: G1b at F2 and part R's readings), `compare_versions.py` (`N/compare_v1_v2.json`).
- The first form's outputs, kept: `N/read_first.json`, `N/read_n9_n11.json`, `N/read_g2.json`,
  `N/read_g2_F_reference_fixed.json`, `N/record_tables.md`, `N/record_extra.json`.
- The first form's code, kept: `~/parflow-runs/unit2d/N/reading_first_form/` (`read_n.py`, `read_n9_n11.py`, `read_g2.py`,
  `record_tables.py`; `two_storm.py` did not change). Its `read_g2.py` is the form after the F-reference fix, which wrote
  `read_g2_F_reference_fixed.json`; the form that wrote `read_g2.json` differed only in the F reference (§5) and was not kept
  apart.
- Tests: 174 pass (`python -m pytest prototype/unit2d/tests`).

## Appendix A. Tables (generated by `reading/record_tables.py`, second form; not edited)

### T1. Every read run

Outcome; accepted steps / failed attempts; failed attempts by reason; fallback uses; the smallest step after a failed attempt [d]; G0: the unit's and the fill's largest cumulative imbalance and the largest run-on gap [L/m], and whether G0 passes (limit: 0.1 % of rain plus run-on for the balances, 0.01 L/m for the run-on); the process wall time [s] (`cap.json`); the cost counters [s]: assembly / projection / linear solves / meters / other; S's range; the largest fall of p below its start [m]; the largest |p − p_start| in the cells deeper than 1.53 m [m] (its cell's depth and the time); non-finite trial points.


| Run | Outcome | Steps / failed | Failed by reason | Fallback | Smallest after fail [d] | Unit imb. | Fill imb. | Run-on gap | G0 | Wall | Asm / proj / lin / met / other | S range | Undershoot | Deep change | Non-finite |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| N1_loam_unit_long_fed_F0 | completed | 417 / 2 | iterations 2 | 2 | 8.438e-05 | 1.0e-05 | 2.0e-07 | 2.1e-09 | yes | 2.8 | 1 / 0 / 1 / 0 / 0 | [0.1066, 1.000000] | 8.9e-16 | 0.0008 (1.59 m, 0.900 d) | 0 |
| N1_loam_unit_long_fed_F1 | completed | 475 / 7 | iterations 7 | 0 | 9.191e-06 | 4.4e-07 | 2.9e-09 | 2.9e-10 | yes | 11.4 | 4 / 1 / 6 / 0 / 0 | [0.1066, 1.000000] | 6.7e-15 | 0.0001 (1.56 m, 0.900 d) | 0 |
| N1_loam_unit_long_fed_F1_cost1 | completed | 475 / 7 | iterations 7 | 0 | 9.191e-06 | 4.4e-07 | 2.9e-09 | 2.9e-10 | yes | 11.1 | 4 / 1 / 6 / 0 / 0 | [0.1066, 1.000000] | 6.7e-15 | 0.0001 (1.56 m, 0.900 d) | 0 |
| N1_loam_unit_long_fed_F1_cost2 | completed | 475 / 7 | iterations 7 | 0 | 9.191e-06 | 4.4e-07 | 2.9e-09 | 2.9e-10 | yes | 11.0 | 4 / 1 / 6 / 0 / 0 | [0.1066, 1.000000] | 6.7e-15 | 0.0001 (1.56 m, 0.900 d) | 0 |
| N1_loam_unit_long_fed_F1_cost3 | completed | 475 / 7 | iterations 7 | 0 | 9.191e-06 | 4.4e-07 | 2.9e-09 | 2.9e-10 | yes | 11.1 | 4 / 1 / 6 / 0 / 0 | [0.1066, 1.000000] | 6.7e-15 | 0.0001 (1.56 m, 0.900 d) | 0 |
| N1_loam_unit_long_fed_F1_dt0.5 | completed | 806 / 6 | iterations 6 | 1 | 1.313e-05 | 8.4e-06 | 5.2e-08 | 3.3e-10 | yes | 14.9 | 5 / 1 / 8 / 1 / 0 | [0.1066, 1.000000] | 6.7e-15 | 0.0000 (1.56 m, 0.900 d) | 0 |
| N1_loam_unit_long_fed_F1_eps1.25e-4 | completed | 471 / 3 | iterations 3 | 1 | 8.438e-05 | 3.9e-07 | 4.6e-09 | 4.3e-12 | yes | 10.3 | 4 / 1 / 5 / 0 / 0 | [0.1066, 1.000000] | 6.7e-15 | 0.0001 (1.56 m, 0.900 d) | 0 |
| N1_loam_unit_long_fed_F1_eps2.5e-4 | completed | 474 / 6 | iterations 6 | 0 | 1.838e-05 | 4.3e-07 | 3.5e-09 | 3.2e-12 | yes | 10.8 | 4 / 1 / 5 / 0 / 0 | [0.1066, 1.000000] | 6.7e-15 | 0.0001 (1.56 m, 0.900 d) | 0 |
| N1_loam_unit_long_fed_F1_tol1e-9 | completed | 494 / 3 | iterations 3 | 1 | 8.438e-05 | 3.6e-09 | 1.4e-09 | 3.1e-13 | yes | 11.1 | 4 / 1 / 6 / 0 / 0 | [0.1066, 1.000000] | 4.9e-15 | 0.0001 (1.56 m, 0.900 d) | 0 |
| N1_loam_unit_long_fed_F2 | completed | 590 / 8 | iterations 8 | 3 | 1.103e-06 | 4.5e-07 | 2.2e-08 | 2.2e-13 | yes | 63.8 | 20 / 3 / 38 / 2 / 0 | [0.1066, 1.000000] | 1.3e-14 | 0.0000 (1.55 m, 0.900 d) | 0 |
| N1_loam_unit_long_fed_F2_cost1 | completed | 590 / 8 | iterations 8 | 3 | 1.103e-06 | 4.5e-07 | 2.2e-08 | 2.2e-13 | yes | 63.1 | 18 / 3 / 41 / 2 / 0 | [0.1066, 1.000000] | 1.3e-14 | 0.0000 (1.55 m, 0.900 d) | 0 |
| N1_loam_unit_long_fed_F2_cost2 | completed | 590 / 8 | iterations 8 | 3 | 1.103e-06 | 4.5e-07 | 2.2e-08 | 2.2e-13 | yes | 63.8 | 17 / 3 / 42 / 2 / 0 | [0.1066, 1.000000] | 1.3e-14 | 0.0000 (1.55 m, 0.900 d) | 0 |
| N1_loam_unit_long_fed_F2_cost3 | completed | 590 / 8 | iterations 8 | 3 | 1.103e-06 | 4.5e-07 | 2.2e-08 | 2.2e-13 | yes | 65.0 | 17 / 3 / 42 / 2 / 0 | [0.1066, 1.000000] | 1.3e-14 | 0.0000 (1.55 m, 0.900 d) | 0 |
| N1_loam_unit_long_fed_F2_dt0.5 | completed | 904 / 6 | iterations 6 | 3 | 6.434e-06 | 9.6e-07 | 6.7e-09 | 8.3e-14 | yes | 74.1 | 22 / 3 / 46 / 2 / 0 | [0.1066, 1.000000] | 1.3e-14 | 0.0000 (1.55 m, 0.900 d) | 0 |
| N1_loam_unit_long_fed_F2_eps1.25e-4 | completed | 600 / 5 | iterations 5 | 2 | 1.261e-05 | 1.3e-07 | 3.3e-09 | 1.9e-13 | yes | 60.7 | 18 / 3 / 38 / 2 / 0 | [0.1066, 1.000000] | 1.3e-14 | 0.0000 (1.55 m, 0.900 d) | 0 |
| N1_loam_unit_long_fed_F2_eps2.5e-4 | completed | 595 / 7 | iterations 7 | 2 | 2.207e-06 | 5.1e-07 | 1.0e-08 | 1.7e-13 | yes | 61.0 | 19 / 3 / 37 / 2 / 0 | [0.1066, 1.000000] | 1.3e-14 | 0.0000 (1.55 m, 0.900 d) | 0 |
| N1_loam_unit_long_fed_F2_tol1e-9 | completed | 638 / 7 | iterations 7 | 2 | 3.153e-06 | 4.8e-09 | 1.8e-10 | 5.6e-14 | yes | 63.8 | 20 / 3 / 39 / 2 / 0 | [0.1066, 1.000000] | 1.3e-14 | 0.0000 (1.55 m, 0.900 d) | 0 |
| N1_loam_unit_long_fed_F3 | completed | 853 / 3 | iterations 3 | 2 | 3.096e-05 | 1.4e-07 | 8.6e-09 | 2.8e-14 | yes | 413.8 | 100 / 8 / 296 / 9 / 1 | [0.1066, 1.000000] | 1.2e-14 | 0.0000 (1.54 m, 0.900 d) | 0 |
| N1_loam_unit_long_fed_F3_dt0.5 | completed | 1069 / 13 | iterations 13 | 2 | 1.188e-07 | 6.5e-07 | 4.0e-07 | 1.1e-13 | yes | 502.4 | 125 / 10 / 354 / 12 / 1 | [0.1066, 1.000000] | 1.2e-14 | 0.0000 (1.54 m, 0.900 d) | 0 |
| N1_loam_unit_long_fed_F3_eps1.25e-4 | completed | 913 / 10 | iterations 10 | 2 | 2.083e-06 | 2.8e-07 | 1.9e-08 | 1.4e-13 | yes | 453.8 | 114 / 10 / 319 / 10 / 1 | [0.1066, 1.000000] | 9.3e-15 | 0.0000 (1.54 m, 0.900 d) | 0 |
| N1_loam_unit_long_fed_F3_eps2.5e-4 | completed | 900 / 9 | iterations 9 | 1 | 1.176e-06 | 3.4e-08 | 3.8e-09 | 2.8e-14 | yes | 434.8 | 108 / 9 / 308 / 9 / 1 | [0.1066, 1.000000] | 9.3e-15 | 0.0000 (1.54 m, 0.900 d) | 0 |
| N1_loam_unit_long_fed_F3_tol1e-9 | completed | 1014 / 16 | iterations 7, ptc iterations 9 | 11 | 6.367e-06 | 1.1e-08 | 1.7e-10 | 1.4e-13 | yes | 544.0 | 126 / 10 / 395 / 11 / 1 | [0.1066, 1.000000] | 1.4e-14 | 0.0000 (1.54 m, 0.900 d) | 0 |
| N1_loam_unit_long_fed_G0 | completed | 408 / 0 | – | 2 | – | 3.7e-07 | 3.4e-08 | 3.5e-10 | yes | 5.6 | 2 / 0 / 2 / 0 / 0 | [0.1067, 1.000000] | 2.7e-15 | 0.0008 (1.53 m, 0.900 d) | 0 |
| N1_loam_unit_long_fed_G1 | completed | 455 / 7 | iterations 7 | 0 | 4.020e-05 | 9.5e-08 | 8.8e-09 | 2.3e-09 | yes | 27.4 | 9 / 2 / 16 / 1 / 0 | [0.1066, 1.000000] | 7.5e-15 | 0.0000 (1.55 m, 0.900 d) | 0 |
| N1_loam_unit_long_fed_G2 | completed | 565 / 6 | iterations 6 | 0 | 1.838e-05 | 3.6e-08 | 4.0e-09 | 9.7e-13 | yes | 151.1 | 40 / 4 / 103 / 4 / 0 | [0.1066, 1.000000] | 1.6e-14 | 0.0000 (1.54 m, 0.900 d) | 0 |
| N2_loam_unit_long_unfed_F0 | completed | 393 / 1 | iterations 1 | 1 | 1.250e-03 | 8.1e-06 | 3.9e-07 | 4.3e-10 | yes | 2.7 | 1 / 0 / 1 / 0 / 0 | [0.1066, 1.000000] | 8.9e-16 | 0.0000 (1.59 m, 0.900 d) | 0 |
| N2_loam_unit_long_unfed_F1 | completed | 421 / 1 | iterations 1 | 1 | 1.250e-03 | 7.2e-07 | 1.2e-07 | 2.2e-12 | yes | 9.4 | 3 / 1 / 5 / 0 / 0 | [0.1066, 1.000000] | 3.6e-15 | 0.0000 (1.56 m, 0.900 d) | 0 |
| N2_loam_unit_long_unfed_F1_cost1 | completed | 421 / 1 | iterations 1 | 1 | 1.250e-03 | 7.2e-07 | 1.2e-07 | 2.2e-12 | yes | 8.6 | 3 / 1 / 5 / 0 / 0 | [0.1066, 1.000000] | 3.6e-15 | 0.0000 (1.56 m, 0.900 d) | 0 |
| N2_loam_unit_long_unfed_F1_cost2 | completed | 421 / 1 | iterations 1 | 1 | 1.250e-03 | 7.2e-07 | 1.2e-07 | 2.2e-12 | yes | 8.5 | 3 / 1 / 5 / 0 / 0 | [0.1066, 1.000000] | 3.6e-15 | 0.0000 (1.56 m, 0.900 d) | 0 |
| N2_loam_unit_long_unfed_F1_cost3 | completed | 421 / 1 | iterations 1 | 1 | 1.250e-03 | 7.2e-07 | 1.2e-07 | 2.2e-12 | yes | 8.5 | 3 / 1 / 5 / 0 / 0 | [0.1066, 1.000000] | 3.6e-15 | 0.0000 (1.56 m, 0.900 d) | 0 |
| N2_loam_unit_long_unfed_F1_dt0.5 | completed | 758 / 0 | – | 1 | – | 7.0e-06 | 1.6e-07 | 1.1e-12 | yes | 12.3 | 4 / 1 / 6 / 1 / 0 | [0.1066, 1.000000] | 3.6e-15 | 0.0000 (1.56 m, 0.900 d) | 0 |
| N2_loam_unit_long_unfed_F1_eps1.25e-4 | completed | 424 / 1 | iterations 1 | 1 | 1.250e-03 | 8.0e-07 | 1.2e-07 | 7.4e-12 | yes | 8.7 | 3 / 1 / 4 / 0 / 0 | [0.1066, 1.000000] | 3.6e-15 | 0.0000 (1.56 m, 0.900 d) | 0 |
| N2_loam_unit_long_unfed_F1_eps2.5e-4 | completed | 422 / 1 | iterations 1 | 1 | 1.250e-03 | 6.5e-07 | 1.1e-07 | 4.0e-13 | yes | 8.5 | 3 / 1 / 4 / 0 / 0 | [0.1066, 1.000000] | 3.6e-15 | 0.0000 (1.56 m, 0.900 d) | 0 |
| N2_loam_unit_long_unfed_F1_tol1e-9 | completed | 429 / 1 | iterations 1 | 1 | 1.250e-03 | 7.8e-09 | 5.9e-09 | 1.5e-12 | yes | 8.7 | 3 / 1 / 4 / 0 / 0 | [0.1066, 1.000000] | 6.7e-15 | 0.0000 (1.56 m, 0.900 d) | 0 |
| N2_loam_unit_long_unfed_F2 | completed | 481 / 2 | iterations 2 | 2 | 4.375e-04 | 8.5e-07 | 7.3e-08 | 1.3e-12 | yes | 45.6 | 14 / 2 / 28 / 1 / 0 | [0.1066, 1.000000] | 8.4e-15 | 0.0000 (2.93 m, 0.000 d) | 0 |
| N2_loam_unit_long_unfed_F2_cost1 | completed | 481 / 2 | iterations 2 | 2 | 4.375e-04 | 8.5e-07 | 7.3e-08 | 1.3e-12 | yes | 46.0 | 12 / 2 / 31 / 1 / 0 | [0.1066, 1.000000] | 8.4e-15 | 0.0000 (2.93 m, 0.000 d) | 0 |
| N2_loam_unit_long_unfed_F2_cost2 | completed | 481 / 2 | iterations 2 | 2 | 4.375e-04 | 8.5e-07 | 7.3e-08 | 1.3e-12 | yes | 46.0 | 12 / 2 / 31 / 1 / 0 | [0.1066, 1.000000] | 8.4e-15 | 0.0000 (2.93 m, 0.000 d) | 0 |
| N2_loam_unit_long_unfed_F2_cost3 | completed | 481 / 2 | iterations 2 | 2 | 4.375e-04 | 8.5e-07 | 7.3e-08 | 1.3e-12 | yes | 45.9 | 12 / 2 / 31 / 1 / 0 | [0.1066, 1.000000] | 8.4e-15 | 0.0000 (2.93 m, 0.000 d) | 0 |
| N2_loam_unit_long_unfed_F2_dt0.5 | completed | 813 / 2 | iterations 2 | 1 | 4.687e-04 | 8.4e-07 | 7.2e-08 | 4.3e-13 | yes | 60.8 | 17 / 2 / 38 / 2 / 0 | [0.1066, 1.000000] | 8.4e-15 | 0.0000 (2.93 m, 0.000 d) | 0 |
| N2_loam_unit_long_unfed_F2_eps1.25e-4 | completed | 491 / 2 | iterations 2 | 2 | 4.375e-04 | 1.2e-07 | 7.0e-08 | 3.7e-13 | yes | 44.8 | 13 / 2 / 28 / 1 / 0 | [0.1066, 1.000000] | 8.4e-15 | 0.0000 (2.93 m, 0.000 d) | 0 |
| N2_loam_unit_long_unfed_F2_eps2.5e-4 | completed | 491 / 2 | iterations 2 | 1 | 6.250e-04 | 1.7e-07 | 7.0e-08 | 3.6e-13 | yes | 44.4 | 13 / 2 / 27 / 1 / 0 | [0.1066, 1.000000] | 8.4e-15 | 0.0000 (2.93 m, 0.000 d) | 0 |
| N2_loam_unit_long_unfed_F2_tol1e-9 | completed | 502 / 2 | iterations 2 | 2 | 4.375e-04 | 1.7e-08 | 6.2e-09 | 5.5e-15 | yes | 46.1 | 14 / 2 / 29 / 1 / 0 | [0.1066, 1.000000] | 8.4e-15 | 0.0000 (2.93 m, 0.000 d) | 0 |
| N2_loam_unit_long_unfed_F3 | completed | 594 / 2 | iterations 2 | 3 | 3.062e-04 | 1.0e-07 | 2.1e-08 | 7.4e-14 | yes | 283.9 | 68 / 6 / 203 / 6 / 1 | [0.1066, 1.000000] | 1.3e-14 | 0.0000 (2.96 m, 0.000 d) | 0 |
| N2_loam_unit_long_unfed_G0 | completed | 393 / 0 | – | 1 | – | 1.2e-06 | 2.1e-07 | 4.2e-12 | yes | 4.8 | 2 / 0 / 2 / 0 / 0 | [0.1067, 1.000000] | 6.2e-15 | 0.0000 (1.53 m, 0.900 d) | 0 |
| N2_loam_unit_long_unfed_G1 | completed | 417 / 0 | – | 1 | – | 9.8e-08 | 4.9e-08 | 5.3e-13 | yes | 20.3 | 6 / 1 / 12 / 1 / 0 | [0.1066, 1.000000] | 6.7e-15 | 0.0000 (2.86 m, 0.000 d) | 0 |
| N2_loam_unit_long_unfed_G2 | completed | 490 / 1 | iterations 1 | 0 | 1.250e-03 | 8.4e-08 | 4.2e-08 | 1.9e-13 | yes | 115.1 | 29 / 2 / 80 / 3 / 0 | [0.1066, 1.000000] | 9.8e-15 | 0.0000 (2.93 m, 0.000 d) | 0 |
| N3_loam_unit0_long_unfed_F0 | completed | 406 / 1 | iterations 1 | 0 | 5.000e-05 | 1.2e-05 | 0.0e+00 | 3.0e-09 | yes | 2.0 | 1 / 0 / 0 / 0 / 0 | [0.4120, 1.000000] | 4.4e-16 | 0.0000 (2.70 m, 0.000 d) | 0 |
| N3_loam_unit0_long_unfed_F1 | completed | 383 / 0 | – | 0 | – | 9.4e-06 | 0.0e+00 | 5.8e-10 | yes | 6.0 | 2 / 0 / 3 / 0 / 0 | [0.4110, 1.000000] | 8.9e-16 | 0.0000 (2.85 m, 0.000 d) | 0 |
| N3_loam_unit0_long_unfed_F1_cost1 | completed | 383 / 0 | – | 0 | – | 9.4e-06 | 0.0e+00 | 5.8e-10 | yes | 5.7 | 2 / 0 / 3 / 0 / 0 | [0.4110, 1.000000] | 8.9e-16 | 0.0000 (2.85 m, 0.000 d) | 0 |
| N3_loam_unit0_long_unfed_F1_cost2 | completed | 383 / 0 | – | 0 | – | 9.4e-06 | 0.0e+00 | 5.8e-10 | yes | 5.8 | 2 / 0 / 3 / 0 / 0 | [0.4110, 1.000000] | 8.9e-16 | 0.0000 (2.85 m, 0.000 d) | 0 |
| N3_loam_unit0_long_unfed_F1_cost3 | completed | 383 / 0 | – | 0 | – | 9.4e-06 | 0.0e+00 | 5.8e-10 | yes | 5.7 | 2 / 0 / 3 / 0 / 0 | [0.4110, 1.000000] | 8.9e-16 | 0.0000 (2.85 m, 0.000 d) | 0 |
| N3_loam_unit0_long_unfed_F1_dt0.5 | completed | 737 / 0 | – | 0 | – | 1.0e-05 | 0.0e+00 | 5.8e-10 | yes | 9.7 | 3 / 1 / 5 / 1 / 0 | [0.4110, 1.000000] | 8.9e-16 | 0.0000 (2.85 m, 0.000 d) | 0 |
| N3_loam_unit0_long_unfed_F1_tol1e-9 | completed | 383 / 0 | – | 0 | – | 4.7e-07 | 0.0e+00 | 2.7e-11 | yes | 6.0 | 2 / 0 / 3 / 0 / 0 | [0.4110, 1.000000] | 8.9e-16 | 0.0000 (2.85 m, 0.000 d) | 0 |
| N3_loam_unit0_long_unfed_F2 | completed | 386 / 0 | – | 0 | – | 4.3e-06 | 0.0e+00 | 7.1e-11 | yes | 26.4 | 8 / 1 / 16 / 1 / 0 | [0.4109, 1.000000] | 8.9e-16 | 0.0000 (2.93 m, 0.000 d) | 0 |
| N3_loam_unit0_long_unfed_F2_cost1 | completed | 386 / 0 | – | 0 | – | 4.3e-06 | 0.0e+00 | 7.1e-11 | yes | 27.3 | 7 / 1 / 18 / 1 / 0 | [0.4109, 1.000000] | 8.9e-16 | 0.0000 (2.93 m, 0.000 d) | 0 |
| N3_loam_unit0_long_unfed_F2_cost2 | completed | 386 / 0 | – | 0 | – | 4.3e-06 | 0.0e+00 | 7.1e-11 | yes | 27.3 | 7 / 1 / 18 / 1 / 0 | [0.4109, 1.000000] | 8.9e-16 | 0.0000 (2.93 m, 0.000 d) | 0 |
| N3_loam_unit0_long_unfed_F2_cost3 | completed | 386 / 0 | – | 0 | – | 4.3e-06 | 0.0e+00 | 7.1e-11 | yes | 27.7 | 7 / 1 / 19 / 1 / 0 | [0.4109, 1.000000] | 8.9e-16 | 0.0000 (2.93 m, 0.000 d) | 0 |
| N3_loam_unit0_long_unfed_F2_dt0.5 | completed | 740 / 0 | – | 0 | – | 9.1e-06 | 0.0e+00 | 7.1e-11 | yes | 41.6 | 12 / 1 / 26 / 2 / 0 | [0.4109, 1.000000] | 8.9e-16 | 0.0000 (2.93 m, 0.000 d) | 0 |
| N3_loam_unit0_long_unfed_F2_tol1e-9 | completed | 389 / 0 | – | 0 | – | 2.2e-08 | 0.0e+00 | 6.8e-12 | yes | 27.3 | 8 / 1 / 17 / 1 / 0 | [0.4109, 1.000000] | 4.4e-16 | 0.0000 (2.93 m, 0.000 d) | 0 |
| N3_loam_unit0_long_unfed_F3 | completed | 395 / 0 | – | 0 | – | 3.7e-07 | 0.0e+00 | 6.5e-12 | yes | 129.8 | 30 / 2 / 94 / 4 / 0 | [0.4107, 1.000000] | 1.3e-15 | 0.0000 (2.96 m, 0.000 d) | 0 |
| N4_loam_unit_two_fed_F1 | completed | 619 / 12 | iterations 12 | 2 | 9.191e-06 | 2.0e-06 | 1.1e-08 | 1.6e-10 | yes | 16.8 | 6 / 2 / 8 / 1 / 0 | [0.1066, 1.000000] | 6.7e-15 | 0.1650 (1.56 m, 1.100 d) | 0 |
| N4_loam_unit_two_fed_F1_cost1 | completed | 619 / 12 | iterations 12 | 2 | 9.191e-06 | 2.0e-06 | 1.1e-08 | 1.6e-10 | yes | 15.4 | 5 / 1 / 8 / 1 / 0 | [0.1066, 1.000000] | 6.7e-15 | 0.1650 (1.56 m, 1.100 d) | 0 |
| N4_loam_unit_two_fed_F1_cost2 | completed | 619 / 12 | iterations 12 | 2 | 9.191e-06 | 2.0e-06 | 1.1e-08 | 1.6e-10 | yes | 15.5 | 5 / 1 / 8 / 1 / 0 | [0.1066, 1.000000] | 6.7e-15 | 0.1650 (1.56 m, 1.100 d) | 0 |
| N4_loam_unit_two_fed_F1_cost3 | completed | 619 / 12 | iterations 12 | 2 | 9.191e-06 | 2.0e-06 | 1.1e-08 | 1.6e-10 | yes | 15.4 | 5 / 1 / 8 / 1 / 0 | [0.1066, 1.000000] | 6.7e-15 | 0.1650 (1.56 m, 1.100 d) | 0 |
| N4_loam_unit_two_fed_F2 | completed | 776 / 12 | iterations 12 | 5 | 1.103e-06 | 2.2e-06 | 3.2e-08 | 3.3e-13 | yes | 85.2 | 27 / 5 / 50 / 2 / 0 | [0.1066, 1.000000] | 1.3e-14 | 0.2027 (1.55 m, 1.100 d) | 0 |
| N4_loam_unit_two_fed_F2_cost1 | completed | 776 / 12 | iterations 12 | 5 | 1.103e-06 | 2.2e-06 | 3.2e-08 | 3.3e-13 | yes | 87.0 | 24 / 4 / 57 / 2 / 0 | [0.1066, 1.000000] | 1.3e-14 | 0.2027 (1.55 m, 1.100 d) | 0 |
| N4_loam_unit_two_fed_F2_cost2 | completed | 776 / 12 | iterations 12 | 5 | 1.103e-06 | 2.2e-06 | 3.2e-08 | 3.3e-13 | yes | 87.1 | 24 / 4 / 57 / 2 / 0 | [0.1066, 1.000000] | 1.3e-14 | 0.2027 (1.55 m, 1.100 d) | 0 |
| N4_loam_unit_two_fed_F2_cost3 | completed | 776 / 12 | iterations 12 | 5 | 1.103e-06 | 2.2e-06 | 3.2e-08 | 3.3e-13 | yes | 87.0 | 24 / 4 / 57 / 2 / 0 | [0.1066, 1.000000] | 1.3e-14 | 0.2027 (1.55 m, 1.100 d) | 0 |
| N4_loam_unit_two_fed_F3 | completed | 1090 / 8 | iterations 8 | 4 | 1.788e-06 | 8.0e-07 | 8.4e-09 | 2.8e-14 | yes | 545.8 | 135 / 11 / 386 / 11 / 1 | [0.1066, 1.000000] | 1.2e-14 | 0.2708 (1.54 m, 1.100 d) | 0 |
| N5_clay_unit_long_fed_F0 | completed | 556 / 4 | iterations 4 | 7 | 1.158e-04 | 2.5e-06 | 7.7e-08 | 1.5e-12 | yes | 5.5 | 3 / 1 / 1 / 0 / 0 | [0.1066, 1.000000] | 2.2e-15 | 1.0633 (1.59 m, 0.755 d) | 0 |
| N5_clay_unit_long_fed_F1 | completed | 960 / 12 | iterations 6, ptc iterations 6 | 9 | 8.088e-06 | 4.5e-07 | 2.2e-08 | 1.4e-12 | yes | 29.8 | 10 / 2 / 16 / 1 / 0 | [0.1066, 1.000000] | 5.8e-15 | 1.0991 (1.56 m, 0.678 d) | 0 |
| N5_clay_unit_long_fed_F1_cost1 | completed | 960 / 12 | iterations 6, ptc iterations 6 | 9 | 8.088e-06 | 4.5e-07 | 2.2e-08 | 1.4e-12 | yes | 28.5 | 9 / 2 / 17 / 1 / 0 | [0.1066, 1.000000] | 5.8e-15 | 1.0991 (1.56 m, 0.678 d) | 0 |
| N5_clay_unit_long_fed_F1_cost2 | completed | 960 / 12 | iterations 6, ptc iterations 6 | 9 | 8.088e-06 | 4.5e-07 | 2.2e-08 | 1.4e-12 | yes | 28.6 | 9 / 2 / 17 / 1 / 0 | [0.1066, 1.000000] | 5.8e-15 | 1.0991 (1.56 m, 0.678 d) | 0 |
| N5_clay_unit_long_fed_F1_cost3 | completed | 960 / 12 | iterations 6, ptc iterations 6 | 9 | 8.088e-06 | 4.5e-07 | 2.2e-08 | 1.4e-12 | yes | 28.5 | 9 / 2 / 17 / 1 / 0 | [0.1066, 1.000000] | 5.8e-15 | 1.0991 (1.56 m, 0.678 d) | 0 |
| N5_clay_unit_long_fed_F1_dt0.5 | completed | 1118 / 16 | iterations 5, ptc iterations 11 | 15 | 1.082e-05 | 1.8e-06 | 2.4e-08 | 8.5e-12 | yes | 31.9 | 10 / 3 / 18 / 1 / 0 | [0.1066, 1.000000] | 5.8e-15 | 1.0991 (1.56 m, 0.679 d) | 0 |
| N5_clay_unit_long_fed_F1_eps1.25e-4 | completed | 2395 / 351 | iterations 14, ptc iterations 337 | 365 | 6.662e-07 | 6.2e-06 | 2.2e-07 | 1.9e-11 | yes | 144.2 | 41 / 12 / 88 / 2 / 1 | [0.1066, 1.000000] | 5.8e-15 | 1.0991 (1.56 m, 0.679 d) | 0 |
| N5_clay_unit_long_fed_F1_eps2.5e-4 | completed | 1451 / 96 | iterations 12, ptc iterations 84 | 98 | 1.926e-06 | 9.4e-07 | 2.2e-08 | 1.1e-12 | yes | 61.8 | 19 / 5 / 36 / 1 / 1 | [0.1066, 1.000000] | 5.8e-15 | 1.0991 (1.56 m, 0.679 d) | 0 |
| N5_clay_unit_long_fed_F1_tol1e-9 | completed | 1139 / 7 | iterations 4, ptc iterations 3 | 7 | 4.529e-05 | 2.8e-07 | 4.4e-09 | 1.4e-12 | yes | 31.6 | 10 / 2 / 17 / 1 / 0 | [0.1066, 1.000000] | 7.1e-15 | 1.0991 (1.56 m, 0.678 d) | 0 |
| N5_clay_unit_long_fed_F2 | completed | 1468 / 6 | iterations 6 | 4 | 5.662e-06 | 9.1e-07 | 1.4e-08 | 5.6e-14 | yes | 162.5 | 44 / 6 / 108 / 4 / 1 | [0.1066, 1.000000] | 9.8e-15 | 1.1088 (1.55 m, 0.639 d) | 0 |
| N5_clay_unit_long_fed_F2_cost1 | completed | 1468 / 6 | iterations 6 | 4 | 5.662e-06 | 9.1e-07 | 1.4e-08 | 5.6e-14 | yes | 170.8 | 38 / 6 / 123 / 3 / 1 | [0.1066, 1.000000] | 9.8e-15 | 1.1088 (1.55 m, 0.639 d) | 0 |
| N5_clay_unit_long_fed_F2_cost2 | completed | 1468 / 6 | iterations 6 | 4 | 5.662e-06 | 9.1e-07 | 1.4e-08 | 5.6e-14 | yes | 170.9 | 38 / 6 / 123 / 3 / 1 | [0.1066, 1.000000] | 9.8e-15 | 1.1088 (1.55 m, 0.639 d) | 0 |
| N5_clay_unit_long_fed_F2_cost3 | completed | 1468 / 6 | iterations 6 | 4 | 5.662e-06 | 9.1e-07 | 1.4e-08 | 5.6e-14 | yes | 170.8 | 38 / 6 / 123 / 3 / 1 | [0.1066, 1.000000] | 9.8e-15 | 1.1088 (1.55 m, 0.639 d) | 0 |
| N5_clay_unit_long_fed_F2_dt0.5 | completed | 1539 / 7 | iterations 7 | 3 | 3.565e-06 | 1.2e-06 | 1.8e-08 | 1.1e-13 | yes | 163.9 | 44 / 6 / 109 / 4 / 1 | [0.1066, 1.000000] | 9.8e-15 | 1.1088 (1.55 m, 0.639 d) | 0 |
| N5_clay_unit_long_fed_F2_eps1.25e-4 | completed | 3209 / 29 | iterations 7, ptc iterations 22 | 43 | 1.861e-06 | 1.4e-06 | 8.8e-09 | 2.8e-12 | yes | 389.4 | 100 / 15 / 265 / 7 / 2 | [0.1066, 1.000000] | 9.8e-15 | 1.1088 (1.55 m, 0.639 d) | 0 |
| N5_clay_unit_long_fed_F2_eps2.5e-4 | completed | 2150 / 5 | iterations 4, ptc iterations 1 | 7 | 6.456e-06 | 4.0e-06 | 8.8e-09 | 3.9e-11 | yes | 241.4 | 64 / 9 / 162 / 5 / 1 | [0.1066, 1.000000] | 9.8e-15 | 1.1088 (1.55 m, 0.639 d) | 0 |
| N5_clay_unit_long_fed_F2_tol1e-9 | completed | 1719 / 7 | iterations 7 | 4 | 4.991e-06 | 4.3e-08 | 6.7e-09 | 6.9e-15 | yes | 183.2 | 48 / 7 / 123 / 4 / 1 | [0.1066, 1.000000] | 9.8e-15 | 1.1088 (1.55 m, 0.639 d) | 0 |
| N5_clay_unit_long_fed_F3 | completed | 2328 / 8 | iterations 8 | 2 | 1.088e-06 | 8.3e-07 | 1.2e-08 | 1.6e-13 | yes | 1141.5 | 243 / 20 / 856 / 20 / 3 | [0.1066, 1.000000] | 8.9e-15 | 1.1139 (1.54 m, 0.625 d) | 0 |
| N5_clay_unit_long_fed_F3_dt0.5 | completed | 2362 / 8 | iterations 8 | 2 | 1.088e-06 | 8.5e-07 | 1.3e-08 | 1.6e-13 | yes | 1143.3 | 247 / 20 / 853 / 20 / 3 | [0.1066, 1.000000] | 8.9e-15 | 1.1139 (1.54 m, 0.625 d) | 0 |
| N5_clay_unit_long_fed_F3_eps1.25e-4 | completed | 4958 / 4 | iterations 3, ptc iterations 1 | 14 | 8.677e-06 | 2.8e-06 | 1.1e-08 | 2.8e-14 | yes | 2724.3 | 514 / 40 / 2124 / 40 / 6 | [0.1066, 1.000000] | 8.9e-15 | 1.1139 (1.54 m, 0.625 d) | 0 |
| N5_clay_unit_long_fed_F3_eps2.5e-4 | completed | 3245 / 7 | iterations 7 | 9 | 1.000e-06 | 7.1e-07 | 8.5e-09 | 1.4e-14 | yes | 1667.1 | 352 / 27 / 1256 / 28 / 4 | [0.1066, 1.000000] | 9.8e-15 | 1.1139 (1.54 m, 0.625 d) | 0 |
| N5_clay_unit_long_fed_F3_tol1e-9 | completed | 2544 / 10 | iterations 10 | 2 | 6.852e-07 | 2.0e-08 | 5.4e-09 | 1.4e-14 | yes | 1252.8 | 259 / 21 / 949 / 21 / 3 | [0.1066, 1.000000] | 1.3e-14 | 1.1139 (1.54 m, 0.625 d) | 0 |
| N5_clay_unit_long_fed_G0 | completed | 840 / 11 | ptc iterations 11 | 18 | 1.223e-05 | 5.7e-06 | 3.3e-08 | 2.1e-10 | yes | 16.3 | 6 / 2 / 8 / 1 / 0 | [0.1067, 1.000000] | 6.7e-15 | 1.1369 (1.53 m, 0.673 d) | 0 |
| N5_clay_unit_long_fed_G1 | completed | 1251 / 2 | ptc iterations 2 | 4 | 4.134e-05 | 2.2e-07 | 1.6e-08 | 4.6e-11 | yes | 83.2 | 23 / 4 / 53 / 2 / 0 | [0.1066, 1.000000] | 8.0e-15 | 1.1121 (1.55 m, 0.653 d) | 0 |
| N5_clay_unit_long_fed_G2 | completed | 1770 / 2 | iterations 2 | 4 | 2.648e-05 | 4.5e-07 | 7.2e-09 | 2.8e-14 | yes | 482.9 | 106 / 10 / 356 / 9 / 1 | [0.1066, 1.000000] | 9.3e-15 | 1.1157 (1.54 m, 0.654 d) | 0 |
| N6_clay_unit_long_unfed_F0 | completed | 521 / 11 | iterations 2, ptc iterations 9 | 18 | 2.121e-05 | 1.0e-05 | 2.4e-07 | 1.1e-10 | yes | 5.9 | 3 / 1 / 2 / 0 / 0 | [0.1066, 1.000000] | 3.6e-15 | 1.0489 (1.59 m, 0.787 d) | 0 |
| N6_clay_unit_long_unfed_F1 | completed | 839 / 15 | iterations 5, ptc iterations 10 | 16 | 1.404e-05 | 1.3e-06 | 9.6e-08 | 3.9e-11 | yes | 29.2 | 10 / 2 / 16 / 1 / 0 | [0.1066, 1.000000] | 6.7e-15 | 1.0925 (1.56 m, 0.755 d) | 0 |
| N6_clay_unit_long_unfed_F1_cost1 | completed | 839 / 15 | iterations 5, ptc iterations 10 | 16 | 1.404e-05 | 1.3e-06 | 9.6e-08 | 3.9e-11 | yes | 27.2 | 8 / 2 / 16 / 1 / 0 | [0.1066, 1.000000] | 6.7e-15 | 1.0925 (1.56 m, 0.755 d) | 0 |
| N6_clay_unit_long_unfed_F1_cost2 | completed | 839 / 15 | iterations 5, ptc iterations 10 | 16 | 1.404e-05 | 1.3e-06 | 9.6e-08 | 3.9e-11 | yes | 27.3 | 9 / 2 / 16 / 1 / 0 | [0.1066, 1.000000] | 6.7e-15 | 1.0925 (1.56 m, 0.755 d) | 0 |
| N6_clay_unit_long_unfed_F1_cost3 | completed | 839 / 15 | iterations 5, ptc iterations 10 | 16 | 1.404e-05 | 1.3e-06 | 9.6e-08 | 3.9e-11 | yes | 27.4 | 9 / 2 / 16 / 1 / 0 | [0.1066, 1.000000] | 6.7e-15 | 1.0925 (1.56 m, 0.755 d) | 0 |
| N6_clay_unit_long_unfed_F1_dt0.5 | completed | 999 / 7 | iterations 3, ptc iterations 4 | 11 | 2.068e-05 | 4.9e-06 | 1.0e-07 | 4.0e-11 | yes | 27.6 | 9 / 2 / 15 / 1 / 0 | [0.1066, 1.000000] | 6.7e-15 | 1.0926 (1.56 m, 0.755 d) | 0 |
| N6_clay_unit_long_unfed_F1_eps1.25e-4 | completed | 1939 / 238 | iterations 12, ptc iterations 226 | 258 | 6.541e-07 | 7.9e-06 | 1.0e-07 | 4.3e-11 | yes | 111.3 | 31 / 8 / 69 / 1 / 1 | [0.1066, 1.000000] | 6.7e-15 | 1.0926 (1.56 m, 0.753 d) | 0 |
| N6_clay_unit_long_unfed_F1_eps2.5e-4 | completed | 1234 / 66 | iterations 8, ptc iterations 58 | 89 | 3.013e-06 | 1.4e-05 | 9.8e-08 | 8.8e-11 | yes | 52.1 | 17 / 4 / 30 / 1 / 0 | [0.1066, 1.000000] | 6.7e-15 | 1.0926 (1.56 m, 0.755 d) | 0 |
| N6_clay_unit_long_unfed_F1_tol1e-9 | completed | 1014 / 24 | iterations 3, ptc iterations 21 | 33 | 1.197e-05 | 6.8e-07 | 9.8e-09 | 3.2e-12 | yes | 33.6 | 11 / 3 / 19 / 1 / 0 | [0.1066, 1.000000] | 7.1e-15 | 1.0925 (1.56 m, 0.755 d) | 0 |
| N6_clay_unit_long_unfed_F2 | completed | 1398 / 8 | iterations 8 | 3 | 1.604e-05 | 1.8e-07 | 3.0e-08 | 5.8e-13 | yes | 158.4 | 43 / 6 / 104 / 4 / 1 | [0.1066, 1.000000] | 8.4e-15 | 1.1077 (1.55 m, 0.708 d) | 0 |
| N6_clay_unit_long_unfed_F2_cost1 | completed | 1398 / 8 | iterations 8 | 3 | 1.604e-05 | 1.8e-07 | 3.0e-08 | 5.8e-13 | yes | 160.9 | 36 / 5 / 115 / 3 / 0 | [0.1066, 1.000000] | 8.4e-15 | 1.1077 (1.55 m, 0.708 d) | 0 |
| N6_clay_unit_long_unfed_F2_cost2 | completed | 1398 / 8 | iterations 8 | 3 | 1.604e-05 | 1.8e-07 | 3.0e-08 | 5.8e-13 | yes | 160.1 | 37 / 5 / 114 / 3 / 1 | [0.1066, 1.000000] | 8.4e-15 | 1.1077 (1.55 m, 0.708 d) | 0 |
| N6_clay_unit_long_unfed_F2_cost3 | completed | 1398 / 8 | iterations 8 | 3 | 1.604e-05 | 1.8e-07 | 3.0e-08 | 5.8e-13 | yes | 159.2 | 38 / 6 / 112 / 3 / 1 | [0.1066, 1.000000] | 8.4e-15 | 1.1077 (1.55 m, 0.708 d) | 0 |
| N6_clay_unit_long_unfed_F2_dt0.5 | completed | 1422 / 5 | iterations 5 | 2 | 5.625e-05 | 9.2e-08 | 2.9e-08 | 4.9e-13 | yes | 149.0 | 40 / 6 / 99 / 3 / 1 | [0.1066, 1.000000] | 8.4e-15 | 1.1077 (1.55 m, 0.709 d) | 0 |
| N6_clay_unit_long_unfed_F2_eps1.25e-4 | completed | 3021 / 39 | iterations 11, ptc iterations 28 | 64 | 1.249e-06 | 3.7e-06 | 2.9e-08 | 9.6e-13 | yes | 387.9 | 103 / 15 / 261 / 7 / 2 | [0.1066, 1.000000] | 8.4e-15 | 1.1077 (1.55 m, 0.708 d) | 0 |
| N6_clay_unit_long_unfed_F2_eps2.5e-4 | completed | 2041 / 13 | iterations 12, ptc iterations 1 | 14 | 8.334e-06 | 1.4e-06 | 4.1e-08 | 9.1e-13 | yes | 234.1 | 63 / 9 / 156 / 5 / 1 | [0.1066, 1.000000] | 8.4e-15 | 1.1077 (1.55 m, 0.708 d) | 0 |
| N6_clay_unit_long_unfed_F2_tol1e-9 | completed | 1584 / 10 | iterations 10 | 3 | 1.672e-06 | 6.1e-08 | 6.4e-09 | 1.9e-13 | yes | 170.1 | 46 / 7 / 113 / 4 / 1 | [0.1066, 1.000000] | 1.2e-14 | 1.1077 (1.55 m, 0.708 d) | 0 |
| N6_clay_unit_long_unfed_F3 | completed | 2053 / 5 | iterations 5 | 2 | 2.268e-05 | 3.7e-07 | 1.9e-08 | 2.6e-14 | yes | 1010.5 | 217 / 17 / 755 / 18 / 2 | [0.1066, 1.000000] | 1.2e-14 | 1.1130 (1.54 m, 0.693 d) | 0 |
| N6_clay_unit_long_unfed_G0 | completed | 659 / 16 | iterations 3, ptc iterations 13 | 16 | 1.113e-05 | 4.5e-06 | 2.0e-07 | 2.0e-09 | yes | 14.2 | 5 / 1 / 6 / 0 / 0 | [0.1067, 1.000000] | 9.3e-15 | 1.1263 (1.53 m, 0.740 d) | 0 |
| N6_clay_unit_long_unfed_G1 | completed | 1114 / 4 | iterations 3, ptc iterations 1 | 11 | 5.906e-05 | 2.3e-07 | 9.0e-08 | 3.8e-10 | yes | 77.4 | 22 / 4 / 49 / 2 / 0 | [0.1066, 1.000000] | 5.8e-15 | 1.1098 (1.55 m, 0.724 d) | 0 |
| N6_clay_unit_long_unfed_G2 | completed | 1566 / 3 | iterations 3 | 6 | 1.125e-04 | 1.2e-07 | 1.4e-08 | 4.8e-12 | yes | 445.4 | 100 / 10 / 325 / 9 / 1 | [0.1066, 1.000000] | 9.8e-15 | 1.1138 (1.54 m, 0.709 d) | 0 |
| N7_clay_unit0_long_unfed_F0 | completed | 478 / 20 | iterations 18, ptc iterations 2 | 15 | 7.031e-06 | 2.8e-06 | 0.0e+00 | 4.2e-10 | yes | 4.5 | 2 / 1 / 1 / 0 / 0 | [0.7539, 1.000000] | 2.0e-15 | 0.0000 (1.59 m, 0.900 d) | 0 |
| N7_clay_unit0_long_unfed_F1 | completed | 646 / 72 | iterations 72 | 14 | 7.031e-06 | 5.3e-06 | 0.0e+00 | 8.3e-11 | yes | 25.7 | 10 / 3 / 12 / 1 / 0 | [0.7532, 1.000000] | 2.2e-15 | 0.0000 (1.56 m, 0.900 d) | 0 |
| N7_clay_unit0_long_unfed_F1_cost1 | completed | 646 / 72 | iterations 72 | 14 | 7.031e-06 | 5.3e-06 | 0.0e+00 | 8.3e-11 | yes | 23.6 | 9 / 2 / 12 / 0 / 0 | [0.7532, 1.000000] | 2.2e-15 | 0.0000 (1.56 m, 0.900 d) | 0 |
| N7_clay_unit0_long_unfed_F1_cost2 | completed | 646 / 72 | iterations 72 | 14 | 7.031e-06 | 5.3e-06 | 0.0e+00 | 8.3e-11 | yes | 23.7 | 9 / 2 / 12 / 0 / 0 | [0.7532, 1.000000] | 2.2e-15 | 0.0000 (1.56 m, 0.900 d) | 0 |
| N7_clay_unit0_long_unfed_F1_cost3 | completed | 646 / 72 | iterations 72 | 14 | 7.031e-06 | 5.3e-06 | 0.0e+00 | 8.3e-11 | yes | 23.5 | 9 / 2 / 12 / 0 / 0 | [0.7532, 1.000000] | 2.2e-15 | 0.0000 (1.56 m, 0.900 d) | 0 |
| N7_clay_unit0_long_unfed_F1_dt0.5 | completed | 966 / 47 | iterations 46, ptc iterations 1 | 7 | 7.031e-06 | 3.7e-06 | 0.0e+00 | 8.3e-11 | yes | 23.3 | 9 / 2 / 11 / 1 / 0 | [0.7532, 1.000000] | 2.9e-15 | 0.0000 (1.56 m, 0.900 d) | 0 |
| N7_clay_unit0_long_unfed_F1_tol1e-9 | completed | 654 / 64 | iterations 63, ptc iterations 1 | 15 | 7.031e-06 | 8.1e-07 | 0.0e+00 | 8.3e-11 | yes | 23.2 | 9 / 2 / 11 / 0 / 0 | [0.7532, 1.000000] | 2.2e-15 | 0.0000 (1.56 m, 0.900 d) | 0 |
| N7_clay_unit0_long_unfed_F2 | completed | 722 / 100 | iterations 100 | 4 | 4.688e-06 | 3.8e-06 | 0.0e+00 | 1.1e-10 | yes | 121.3 | 41 / 7 / 70 / 2 / 1 | [0.7530, 1.000000] | 2.4e-15 | 0.0000 (1.55 m, 0.900 d) | 0 |
| N7_clay_unit0_long_unfed_F2_cost1 | completed | 722 / 100 | iterations 100 | 4 | 4.688e-06 | 3.8e-06 | 0.0e+00 | 1.1e-10 | yes | 120.6 | 36 / 6 / 76 / 2 / 1 | [0.7530, 1.000000] | 2.4e-15 | 0.0000 (1.55 m, 0.900 d) | 0 |
| N7_clay_unit0_long_unfed_F2_cost2 | completed | 722 / 100 | iterations 100 | 4 | 4.688e-06 | 3.8e-06 | 0.0e+00 | 1.1e-10 | yes | 120.8 | 35 / 6 / 78 / 2 / 1 | [0.7530, 1.000000] | 2.4e-15 | 0.0000 (1.55 m, 0.900 d) | 0 |
| N7_clay_unit0_long_unfed_F2_cost3 | completed | 722 / 100 | iterations 100 | 4 | 4.688e-06 | 3.8e-06 | 0.0e+00 | 1.1e-10 | yes | 120.9 | 35 / 6 / 78 / 2 / 1 | [0.7530, 1.000000] | 2.4e-15 | 0.0000 (1.55 m, 0.900 d) | 0 |
| N7_clay_unit0_long_unfed_F2_dt0.5 | completed | 929 / 43 | iterations 43 | 1 | 8.750e-06 | 4.0e-06 | 0.0e+00 | 9.9e-12 | yes | 95.0 | 29 / 4 / 58 / 2 / 1 | [0.7530, 1.000000] | 2.2e-15 | 0.0000 (1.55 m, 0.900 d) | 0 |
| N7_clay_unit0_long_unfed_F2_tol1e-9 | completed | 734 / 96 | iterations 96 | 4 | 4.375e-06 | 7.4e-07 | 0.0e+00 | 9.9e-12 | yes | 118.1 | 39 / 6 / 70 / 2 / 1 | [0.7530, 1.000000] | 2.2e-15 | 0.0000 (1.55 m, 0.900 d) | 0 |
| N7_clay_unit0_long_unfed_F3 | completed | 643 / 2 | iterations 2 | 0 | 5.922e-04 | 1.5e-06 | 0.0e+00 | 5.7e-12 | yes | 333.1 | 76 / 6 / 244 / 6 / 1 | [0.7529, 1.000000] | 1.3e-15 | 0.0000 (1.54 m, 0.900 d) | 0 |
| N8_clay_unit_two_fed_F1 | completed | 1680 / 92 | iterations 12, ptc iterations 80 | 101 | 8.088e-06 | 3.3e-05 | 2.2e-08 | 1.4e-11 | yes | 75.2 | 25 / 6 / 42 / 1 / 1 | [0.1066, 1.000000] | 5.8e-15 | 2.2908 (1.56 m, 1.100 d) | 0 |
| N8_clay_unit_two_fed_F1_cost1 | completed | 1680 / 92 | iterations 12, ptc iterations 80 | 101 | 8.088e-06 | 3.3e-05 | 2.2e-08 | 1.4e-11 | yes | 73.4 | 22 / 6 / 43 / 1 / 1 | [0.1066, 1.000000] | 5.8e-15 | 2.2908 (1.56 m, 1.100 d) | 0 |
| N8_clay_unit_two_fed_F1_cost2 | completed | 1680 / 92 | iterations 12, ptc iterations 80 | 101 | 8.088e-06 | 3.3e-05 | 2.2e-08 | 1.4e-11 | yes | 73.3 | 22 / 6 / 43 / 1 / 1 | [0.1066, 1.000000] | 5.8e-15 | 2.2908 (1.56 m, 1.100 d) | 0 |
| N8_clay_unit_two_fed_F1_cost3 | completed | 1680 / 92 | iterations 12, ptc iterations 80 | 101 | 8.088e-06 | 3.3e-05 | 2.2e-08 | 1.4e-11 | yes | 73.4 | 22 / 6 / 43 / 1 / 1 | [0.1066, 1.000000] | 5.8e-15 | 2.2908 (1.56 m, 1.100 d) | 0 |
| N8_clay_unit_two_fed_F2 | completed | 2679 / 35 | iterations 26, ptc iterations 9 | 18 | 5.463e-06 | 1.4e-05 | 1.4e-08 | 6.4e-13 | yes | 336.2 | 96 / 14 / 218 / 7 / 2 | [0.1066, 1.000000] | 9.8e-15 | 2.2838 (1.55 m, 1.100 d) | 0 |
| N8_clay_unit_two_fed_F2_cost1 | completed | 2679 / 35 | iterations 26, ptc iterations 9 | 18 | 5.463e-06 | 1.4e-05 | 1.4e-08 | 6.4e-13 | yes | 346.4 | 83 / 12 / 245 / 6 / 1 | [0.1066, 1.000000] | 9.8e-15 | 2.2838 (1.55 m, 1.100 d) | 0 |
| N8_clay_unit_two_fed_F3 | completed | 4465 / 48 | iterations 39, ptc iterations 9 | 13 | 7.206e-07 | 2.1e-06 | 1.9e-08 | 1.6e-13 | yes | 2592.1 | 503 / 42 / 2006 / 35 / 6 | [0.1066, 1.000000] | 8.9e-15 | 2.2726 (1.54 m, 1.100 d) | 0 |


### T2. G1 on the F family (event end and storm end; levels F0, F1, F2, F3)


**N1** (loam UNIT long storm fed)


| Quantity | F0 / F1 / F2 / F3 | Changes per halving | Mark | Reading | Qualifies from | Estimate |
|---|---|---|---|---|---|---|
| C@storm | 198.080 / 199.149 / 199.048 / 198.631 | 1.069 / -0.101 / -0.417 | 3.973 | not established | – | – |
| I@storm | 83.378 / 81.831 / 81.421 / 81.584 | -1.547 / -0.410 / 0.163 | 1.632 | settled | F1 | – |
| Xout@storm | 173.757 / 175.897 / 176.540 / 176.769 | 2.141 / 0.643 / 0.229 | 3.535 | settled | F0 | 176.895 |
| Xnet@storm | 168.075 / 169.144 / 169.042 / 168.626 | 1.069 / -0.101 / -0.417 | 3.373 | not established | – | – |
| CI@storm | 281.458 / 280.980 / 280.468 / 280.215 | -0.478 / -0.512 / -0.254 | 5.604 | settled | F1 | – |
| Q@storm | 168.234 / 168.714 / 169.227 / 169.481 | 0.480 / 0.513 / 0.254 | 3.390 | settled | F1 | – |
| F@storm | 203.762 / 205.903 / 206.546 / 206.774 | 2.141 / 0.643 / 0.229 | 4.135 | settled | F0 | 206.900 |
| C@end | 198.201 / 199.271 / 199.170 / 198.751 | 1.070 / -0.101 / -0.420 | 3.975 | not established | – | – |
| I@end | 83.453 / 81.903 / 81.490 / 81.658 | -1.550 / -0.413 / 0.168 | 1.633 | settled | F1 | – |
| Xout@end | 199.871 / 202.216 / 202.950 / 203.218 | 2.345 / 0.733 / 0.268 | 4.064 | settled | F0 | 203.373 |
| Xnet@end | 192.545 / 193.683 / 193.614 / 193.214 | 1.139 / -0.069 / -0.400 | 3.864 | not established | – | – |
| CI@end | 281.654 / 281.174 / 280.661 / 280.409 | -0.480 / -0.514 / -0.252 | 5.608 | settled | F1 | – |
| Q@end | 168.346 / 168.826 / 169.339 / 169.591 | 0.480 / 0.514 / 0.252 | 3.392 | settled | F1 | – |
| F@end | 205.528 / 207.805 / 208.506 / 208.754 | 2.277 / 0.702 / 0.248 | 4.175 | settled | F0 | 208.890 |
| t95 | 0.1256 / 0.1208 / 0.1176 / 0.1159 | -0.0048 / -0.0032 / -0.0017 | 0.005 | settled | F1 | 0.114 |
| psi_b_max | 0.3125 / 0.3125 / 0.3125 / 0.3125 | -0.0000 / 0.0000 / 0.0000 | 0.005 | settled | F0 | – |
| Sf_max | 33.594 / 33.594 / 33.594 / 33.594 | 0.000 / -0.000 / 0.000 | 0.672 | settled | F0 | – |



**N2** (loam UNIT long storm unfed)


| Quantity | F0 / F1 / F2 / F3 | Changes per halving | Mark | Reading | Qualifies from | Estimate |
|---|---|---|---|---|---|---|
| C@storm | 128.108 / 126.764 / 125.110 / 123.269 | -1.344 / -1.653 / -1.842 | 2.465 | not established | – | – |
| I@storm | 114.984 / 115.959 / 117.227 / 118.907 | 0.975 / 1.269 / 1.679 | 2.378 | not established | – | – |
| Xout@storm | 121.500 / 123.921 / 124.828 / 125.204 | 2.421 / 0.907 / 0.376 | 2.504 | settled | F1 | 125.471 |
| Xnet@storm | 98.103 / 96.758 / 95.105 / 93.263 | -1.344 / -1.653 / -1.842 | 1.865 | not established | – | – |
| CI@storm | 243.092 / 242.722 / 242.338 / 242.176 | -0.370 / -0.385 / -0.162 | 4.844 | settled | F1 | – |
| Q@storm | 56.785 / 57.158 / 57.544 / 57.707 | 0.373 / 0.386 / 0.163 | 1.154 | settled | F1 | – |
| F@storm | 151.506 / 153.926 / 154.834 / 155.210 | 2.421 / 0.907 / 0.376 | 3.104 | settled | F1 | 155.476 |
| C@end | 128.149 / 126.805 / 125.152 / 123.310 | -1.345 / -1.652 / -1.842 | 2.466 | not established | – | – |
| I@end | 115.041 / 116.013 / 117.278 / 118.957 | 0.972 / 1.265 / 1.679 | 2.379 | not established | – | – |
| Xout@end | 147.563 / 150.188 / 151.185 / 151.602 | 2.625 / 0.997 / 0.417 | 3.032 | settled | F1 | 151.902 |
| Xnet@end | 122.513 / 121.237 / 119.616 / 117.796 | -1.276 / -1.621 / -1.820 | 2.356 | not established | – | – |
| CI@end | 243.190 / 242.817 / 242.430 / 242.267 | -0.373 / -0.387 / -0.163 | 4.845 | settled | F1 | – |
| Q@end | 56.810 / 57.183 / 57.570 / 57.733 | 0.373 / 0.387 / 0.163 | 1.155 | settled | F1 | – |
| F@end | 153.199 / 155.755 / 156.721 / 157.117 | 2.556 / 0.966 / 0.395 | 3.142 | settled | F1 | 157.390 |
| t95 | 0.3106 / 0.3075 / 0.3057 / 0.3046 | -0.0031 / -0.0017 / -0.0012 | 0.005 | settled | F1 | 0.302 |
| psi_b_max | 0.3123 / 0.3123 / 0.3123 / 0.3123 | 0.0000 / 0.0000 / 0.0000 | 0.005 | settled | F0 | – |
| Sf_max | 33.594 / 33.594 / 33.594 / 33.594 | 0.000 / -0.000 / 0.000 | 0.672 | settled | F0 | – |



**N3** (loam UNIT-0 long storm unfed)


| Quantity | F0 / F1 / F2 / F3 | Changes per halving | Mark | Reading | Qualifies from | Estimate |
|---|---|---|---|---|---|---|
| I@storm | 123.199 / 121.794 / 121.118 / 120.801 | -1.405 / -0.676 / -0.317 | 2.416 | settled | F0 | 120.523 |
| Q@storm | 135.565 / 137.441 / 138.343 / 138.766 | 1.876 / 0.902 / 0.423 | 2.775 | settled | F1 | 139.138 |
| I@end | 123.285 / 121.881 / 121.204 / 120.886 | -1.404 / -0.677 / -0.317 | 2.418 | settled | F0 | 120.607 |
| Q@end | 135.615 / 137.486 / 138.388 / 138.811 | 1.871 / 0.902 / 0.423 | 2.776 | settled | F1 | 139.183 |



**N5** (clay UNIT long storm fed)


| Quantity | F0 / F1 / F2 / F3 | Changes per halving | Mark | Reading | Qualifies from | Estimate |
|---|---|---|---|---|---|---|
| C@storm | 128.244 / 129.169 / 129.209 / 129.084 | 0.924 / 0.040 / -0.125 | 2.582 | not established | – | – |
| I@storm | 39.534 / 38.536 / 38.321 / 38.354 | -0.997 / -0.215 / 0.033 | 0.767 | settled | F1 | – |
| Xout@storm | 99.784 / 100.884 / 101.067 / 101.077 | 1.101 / 0.183 / 0.010 | 2.022 | settled | F0 | – |
| Xnet@storm | 98.239 / 99.163 / 99.204 / 99.079 | 0.924 / 0.040 / -0.125 | 1.982 | not established | – | – |
| CI@storm | 167.778 / 167.705 / 167.530 / 167.438 | -0.073 / -0.175 / -0.092 | 3.349 | settled | F1 | – |
| Q@storm | 281.875 / 281.950 / 282.126 / 282.219 | 0.075 / 0.176 / 0.093 | 5.644 | settled | F1 | – |
| F@storm | 129.789 / 130.890 / 131.072 / 131.082 | 1.101 / 0.183 / 0.010 | 2.622 | settled | F0 | – |
| C@end | 128.347 / 129.272 / 129.313 / 129.189 | 0.925 / 0.041 / -0.125 | 2.584 | not established | – | – |
| I@end | 39.600 / 38.595 / 38.375 / 38.409 | -1.005 / -0.219 / 0.034 | 0.768 | settled | F1 | – |
| Xout@end | 120.855 / 122.008 / 122.208 / 122.222 | 1.153 / 0.200 / 0.014 | 2.444 | settled | F0 | – |
| Xnet@end | 119.144 / 120.097 / 120.146 / 120.022 | 0.953 / 0.049 / -0.124 | 2.400 | not established | – | – |
| CI@end | 167.947 / 167.867 / 167.689 / 167.598 | -0.080 / -0.178 / -0.091 | 3.352 | settled | F1 | – |
| Q@end | 282.053 / 282.133 / 282.311 / 282.402 | 0.080 / 0.178 / 0.091 | 5.648 | settled | F1 | – |
| F@end | 130.058 / 131.183 / 131.375 / 131.389 | 1.125 / 0.192 / 0.014 | 2.628 | settled | F0 | – |
| t95 | 0.0742 / 0.0722 / 0.0713 / 0.0709 | -0.0020 / -0.0010 / -0.0004 | 0.005 | settled | F0 | 0.071 |
| psi_b_max | 0.3127 / 0.3127 / 0.3127 / 0.3127 | -0.0000 / -0.0000 / -0.0000 | 0.005 | settled | F0 | 0.313 |
| Sf_max | 33.594 / 33.594 / 33.594 / 33.594 | 0.000 / -0.000 / 0.000 | 0.672 | settled | F0 | – |



**N6** (clay UNIT long storm unfed)


| Quantity | F0 / F1 / F2 / F3 | Changes per halving | Mark | Reading | Qualifies from | Estimate |
|---|---|---|---|---|---|---|
| C@storm | 112.369 / 112.968 / 112.859 / 112.597 | 0.599 / -0.108 / -0.263 | 2.252 | not established | – | – |
| I@storm | 45.567 / 44.941 / 44.954 / 45.171 | -0.627 / 0.013 / 0.217 | 0.903 | not established | – | – |
| Xout@storm | 86.961 / 88.032 / 88.286 / 88.349 | 1.070 / 0.254 / 0.063 | 1.767 | settled | F0 | 88.370 |
| Xnet@storm | 82.363 / 82.962 / 82.854 / 82.591 | 0.599 / -0.108 / -0.263 | 1.652 | not established | – | – |
| CI@storm | 157.936 / 157.909 / 157.813 / 157.767 | -0.027 / -0.095 / -0.046 | 3.155 | settled | F1 | – |
| Q@storm | 141.868 / 141.900 / 141.997 / 142.044 | 0.031 / 0.097 / 0.047 | 2.841 | settled | F1 | – |
| F@storm | 116.967 / 118.037 / 118.291 / 118.355 | 1.070 / 0.254 / 0.063 | 2.367 | settled | F0 | 118.375 |
| C@end | 112.433 / 113.032 / 112.925 / 112.661 | 0.599 / -0.108 / -0.264 | 2.253 | not established | – | – |
| I@end | 45.616 / 44.986 / 44.994 / 45.213 | -0.630 / 0.008 / 0.219 | 0.904 | not established | – | – |
| Xout@end | 108.002 / 109.125 / 109.397 / 109.465 | 1.123 / 0.272 / 0.067 | 2.189 | settled | F0 | 109.487 |
| Xnet@end | 103.240 / 103.866 / 103.767 / 103.505 | 0.626 / -0.099 / -0.262 | 2.070 | not established | – | – |
| CI@end | 158.049 / 158.018 / 157.919 / 157.874 | -0.032 / -0.099 / -0.045 | 3.157 | settled | F1 | – |
| Q@end | 141.951 / 141.982 / 142.081 / 142.126 | 0.032 / 0.099 / 0.045 | 2.843 | settled | F1 | – |
| F@end | 117.196 / 118.291 / 118.555 / 118.621 | 1.096 / 0.263 / 0.066 | 2.372 | settled | F0 | 118.642 |
| t95 | 0.1577 / 0.1559 / 0.1548 / 0.1543 | -0.0018 / -0.0011 / -0.0005 | 0.005 | settled | F0 | 0.154 |
| psi_b_max | 0.3125 / 0.3125 / 0.3125 / 0.3125 | -0.0000 / -0.0000 / -0.0000 | 0.005 | settled | F0 | 0.313 |
| Sf_max | 33.594 / 33.594 / 33.594 / 33.594 | 0.000 / -0.000 / 0.000 | 0.672 | settled | F0 | – |



**N7** (clay UNIT-0 long storm unfed)


| Quantity | F0 / F1 / F2 / F3 | Changes per halving | Mark | Reading | Qualifies from | Estimate |
|---|---|---|---|---|---|---|
| I@storm | 69.305 / 69.245 / 69.351 / 69.410 | -0.061 / 0.107 / 0.059 | 1.388 | settled | F1 | – |
| Q@storm | 207.387 / 207.470 / 207.331 / 207.253 | 0.083 / -0.139 / -0.078 | 4.145 | settled | F1 | – |
| I@end | 69.383 / 69.319 / 69.424 / 69.485 | -0.064 / 0.105 / 0.062 | 1.390 | settled | F1 | – |
| Q@end | 207.485 / 207.569 / 207.430 / 207.347 | 0.084 / -0.139 / -0.083 | 4.147 | settled | F1 | – |




### T3. The corner reading (§9.19 S2), event end


| Row | Family | Quantity | Levels | Changes | Ratios | Behaviour (S2) |
|---|---|---|---|---|---|---|
| N1 | F | bin6 | 6.24 / 6.71 / 7.20 / 7.75 | 0.47 / 0.50 / 0.54 | 1.05 / 1.10 | hold, hold |
| N1 | F | Xin | 7.33 / 8.53 / 9.34 / 10.00 | 1.21 / 0.80 / 0.67 | 0.67 / 0.83 | shrink, hold |
| N1 | F | C | 198.20 / 199.27 / 199.17 / 198.75 | 1.07 / -0.10 / -0.42 | -0.09 / 4.16 | shrink, grow |
| N1 | F | Xnet | 192.54 / 193.68 / 193.61 / 193.21 | 1.14 / -0.07 / -0.40 | -0.06 / 5.76 | shrink, grow |
| N1 | G | bin6 | 5.76 / 6.13 / 6.60 | 0.37 / 0.47 | 1.25 | hold |
| N1 | G | Xin | 6.83 / 7.73 / 8.53 | 0.90 / 0.80 | 0.89 | hold |
| N1 | G | C | 198.41 / 199.47 / 199.60 | 1.06 / 0.12 | 0.11 | shrink |
| N1 | G | Xnet | 192.53 / 193.80 / 194.00 | 1.27 / 0.20 | 0.16 | shrink |
| N2 | F | bin6 | 14.86 / 17.07 / 19.10 / 21.09 | 2.21 / 2.03 / 2.00 | 0.92 / 0.99 | hold, hold |
| N2 | F | Xin | 25.05 / 28.95 / 31.57 / 33.81 | 3.90 / 2.62 / 2.24 | 0.67 / 0.85 | shrink, hold |
| N2 | F | C | 128.15 / 126.80 / 125.15 / 123.31 | -1.34 / -1.65 / -1.84 | 1.23 / 1.11 | hold, hold |
| N2 | F | Xnet | 122.51 / 121.24 / 119.62 / 117.80 | -1.28 / -1.62 / -1.82 | 1.27 / 1.12 | hold, hold |
| N2 | G | bin6 | 13.48 / 15.33 / 17.19 | 1.85 / 1.87 | 1.01 | hold |
| N2 | G | Xin | 23.99 / 26.79 / 29.30 | 2.80 / 2.51 | 0.90 | hold |
| N2 | G | C | 129.90 / 128.73 / 127.14 | -1.17 / -1.59 | 1.36 | grow |
| N2 | G | Xnet | 124.03 / 123.08 / 121.57 | -0.96 / -1.51 | 1.57 | grow |
| N5 | F | bin6 | 2.07 / 2.08 / 2.15 / 2.26 | 0.01 / 0.07 / 0.11 | 6.48 / 1.45 | grow, grow |
| N5 | F | Xin | 1.71 / 1.91 / 2.06 / 2.20 | 0.20 / 0.15 / 0.14 | 0.75 / 0.92 | hold, hold |
| N5 | F | C | 128.35 / 129.27 / 129.31 / 129.19 | 0.92 / 0.04 / -0.12 | 0.04 / -3.03 | shrink, grow |
| N5 | F | Xnet | 119.14 / 120.10 / 120.15 / 120.02 | 0.95 / 0.05 / -0.12 | 0.05 / -2.52 | shrink, grow |
| N5 | G | bin6 | 2.02 / 2.00 / 2.05 | -0.02 / 0.05 | -2.55 | grow |
| N5 | G | Xin | 1.57 / 1.80 / 1.92 | 0.23 / 0.13 | 0.55 | shrink |
| N5 | G | C | 128.06 / 128.88 / 129.17 | 0.82 / 0.29 | 0.36 | shrink |
| N5 | G | Xnet | 118.82 / 119.71 / 120.01 | 0.90 / 0.30 | 0.33 | shrink |
| N6 | F | bin6 | 3.48 / 3.70 / 3.97 / 4.26 | 0.22 / 0.27 / 0.29 | 1.21 / 1.08 | hold, hold |
| N6 | F | Xin | 4.76 / 5.26 / 5.63 / 5.96 | 0.50 / 0.37 / 0.33 | 0.75 / 0.89 | hold, hold |
| N6 | F | C | 112.43 / 113.03 / 112.92 / 112.66 | 0.60 / -0.11 / -0.26 | -0.18 / 2.45 | shrink, grow |
| N6 | F | Xnet | 103.24 / 103.87 / 103.77 / 103.50 | 0.63 / -0.10 / -0.26 | -0.16 / 2.65 | shrink, grow |
| N6 | G | bin6 | 3.32 / 3.47 / 3.69 | 0.15 / 0.23 | 1.53 | grow |
| N6 | G | Xin | 4.44 / 4.99 / 5.30 | 0.55 / 0.31 | 0.57 | shrink |
| N6 | G | C | 112.42 / 112.95 / 113.05 | 0.53 / 0.10 | 0.19 | shrink |
| N6 | G | Xnet | 103.19 / 103.80 / 103.91 | 0.61 / 0.11 | 0.17 | shrink |


### T4. bin 6, Xin, C and F at the event's end, per level and family (§9.12 item 6) [L/m]


| Series | Level | bin 6 | Xin | C | F = C + Xin |
|---|---|---|---|---|---|
| in-house N1 | F0 | 6.24 | 7.33 | 198.20 | 205.53 |
| in-house N1 | F1 | 6.71 | 8.53 | 199.27 | 207.80 |
| in-house N1 | F2 | 7.20 | 9.34 | 199.17 | 208.51 |
| in-house N1 | F3 | 7.75 | 10.00 | 198.75 | 208.75 |
| in-house N1 | G0 | 5.76 | 6.83 | 198.41 | 205.24 |
| in-house N1 | G1 | 6.13 | 7.73 | 199.47 | 207.20 |
| in-house N1 | G2 | 6.60 | 8.53 | 199.60 | 208.12 |
| in-house N2 | F0 | 14.86 | 25.05 | 128.15 | 153.20 |
| in-house N2 | F1 | 17.07 | 28.95 | 126.80 | 155.76 |
| in-house N2 | F2 | 19.10 | 31.57 | 125.15 | 156.72 |
| in-house N2 | F3 | 21.09 | 33.81 | 123.31 | 157.12 |
| in-house N2 | G0 | 13.48 | 23.99 | 129.90 | 153.89 |
| in-house N2 | G1 | 15.33 | 26.79 | 128.73 | 155.52 |
| in-house N2 | G2 | 17.19 | 29.30 | 127.14 | 156.44 |
| ParFlow fed diagonal (1,1)…(8,8) | 0 | 14.35 | 15.13 | 175.84 | 190.97 |
| ParFlow fed diagonal (1,1)…(8,8) | 1 | 14.43 | 16.21 | 183.96 | 200.17 |
| ParFlow fed diagonal (1,1)…(8,8) | 2 | 14.44 | 16.46 | 188.00 | 204.46 |
| ParFlow fed diagonal (1,1)…(8,8) | 3 | 14.53 | 16.58 | 189.99 | 206.58 |
| ParFlow fed depth-only (1,1)…(1,8) | 0 | 14.35 | 15.13 | 175.84 | 190.97 |
| ParFlow fed depth-only (1,1)…(1,8) | 1 | 10.40 | 12.19 | 187.02 | 199.21 |
| ParFlow fed depth-only (1,1)…(1,8) | 2 | 8.28 | 10.51 | 192.74 | 203.25 |
| ParFlow fed depth-only (1,1)…(1,8) | 3 | 7.16 | 9.61 | 195.71 | 205.32 |
| ParFlow fed across-only (1,1)…(8,1) | 0 | 14.35 | 15.13 | 175.84 | 190.97 |
| ParFlow fed across-only (1,1)…(8,1) | 1 | 21.58 | 22.47 | 169.35 | 191.82 |
| ParFlow fed across-only (1,1)…(8,1) | 2 | 35.07 | 35.83 | 156.02 | 191.85 |
| ParFlow fed across-only (1,1)…(8,1) | 3 | 45.04 | 45.74 | 146.05 | 191.79 |
| ParFlow unfed diagonal (1,1)…(8,8) | 0 | 28.24 | 40.75 | 107.97 | 148.72 |
| ParFlow unfed diagonal (1,1)…(8,8) | 1 | 33.63 | 46.93 | 106.65 | 153.58 |
| ParFlow unfed diagonal (1,1)…(8,8) | 2 | 37.13 | 50.31 | 105.17 | 155.48 |
| ParFlow unfed diagonal (1,1)…(8,8) | 3 | 39.57 | 52.51 | 103.77 | 156.28 |


### T5. Floors (N9): the largest floor as a fraction of its quarter mark, per case and level


| Set | Case @ level | All under a quarter | Largest floor / quarter mark | Quantity |
|---|---|---|---|---|
| F2 set | N1@F2 | True | 0.202 | t95 |
| F2 set | N2@F2 | True | 0.488 | t95 |
| F2 set | N3@F2 | True | 0.039 | Q@storm |
| F2 set | N5@F2 | True | 0.013 | t95 |
| F2 set | N6@F2 | True | 0.014 | Xnet@end |
| F2 set | N7@F2 | True | 0.018 | I@end |
| F2 set | N1@F3 | True | 0.052 | t95 |
| F2 set | N5@F3 | True | 0.008 | Xout@end |
| F1 set | N1@F1 | True | 0.244 | t95 |
| F1 set | N2@F1 | True | 0.456 | t95 |
| F1 set | N3@F1 | True | 0.068 | Q@storm |
| F1 set | N5@F1 | True | 0.036 | t95 |
| F1 set | N6@F1 | True | 0.044 | t95 |
| F1 set | N7@F1 | True | 0.046 | I@end |
| F1 set | N1@F3 | True | 0.052 | t95 |
| F1 set | N5@F3 | True | 0.008 | Xout@end |


### T6. G1b: the G family's value against F's


| Row | F's value at | Pass | Failing (why or difference) |
|---|---|---|---|
| N1 | F2 | 17 of 17 | – |
| N1 | W_tot = F1 | 17 of 17 | – |
| N2 | F2 | 10 of 17 | C@storm (no G value); I@storm (no G value); Xnet@storm (no G value); C@end (no G value); I@end (no G value); Xnet@end (no G value); t95 (no G value) |
| N2 | W_tot = F1 | 10 of 17 | C@storm (no G value); I@storm (no G value); Xnet@storm (no G value); C@end (no G value); I@end (no G value); Xnet@end (no G value); t95 (no G value) |
| N5 | F2 | 13 of 17 | CI@storm (no G value); Q@storm (no G value); CI@end (no G value); Q@end (no G value) |
| N5 | W_tot = F1 | 13 of 17 | CI@storm (no G value); Q@storm (no G value); CI@end (no G value); Q@end (no G value) |
| N6 | F2 | 13 of 17 | CI@storm (no G value); Q@storm (no G value); CI@end (no G value); Q@end (no G value) |
| N6 | W_tot = F1 | 13 of 17 | CI@storm (no G value); Q@storm (no G value); CI@end (no G value); Q@end (no G value) |


### T7. G2 (as amended, §9.12)


| Case | Quantity | ParFlow | ParFlow's reading | In-house limit | How | Difference | Mark | Within | In-house at F1 | Difference | Within |
|---|---|---|---|---|---|---|---|---|---|---|---|
| loam fed | Xout@end | 203.0722 | inside the mark by estimate | 203.2180 | F3 (settled) | 0.1458 | 4.02 | yes | 202.2164 | -0.8558 | yes |
| loam fed | CI@end | 281.5034 | settled | 280.4087 | F3 (settled) | -1.0947 | 5.63 | yes | 281.1743 | -0.3291 | yes |
| loam fed | Q@end | 168.4966 | settled | 169.5913 | F3 (settled) | 1.0947 | 3.37 | yes | 168.8257 | 0.3291 | yes |
| loam fed | psi_b_max | 0.3125 | inside the mark by estimate | 0.3125 | F3 (settled) | 0.0000 | 0.005 | yes | 0.3125 | 0.0000 | yes |
| loam unfed | psi_b_max | 0.3123 | inside the mark by estimate | 0.3123 | F3 (settled) | 0.0000 | 0.005 | yes | 0.3123 | 0.0000 | yes |
| loam fed | Sf_max | 33.5938 | settled | 33.5938 | F3 (settled) | 0.0000 | 0.67 | yes | 33.5938 | 0.0000 | yes |
| loam unfed | Sf_max | 33.5938 | settled | 33.5938 | F3 (settled) | 0.0000 | 0.67 | yes | 33.5938 | 0.0000 | yes |
| loam unfed | CI@end | 244.2396 | settled | 242.2671 | F3 (settled) | -1.9725 | 4.88 | yes | 242.8175 | -1.4222 | yes |
| loam unfed | Xout@end | 150.8434 | inside the mark by estimate | 151.6021 | F3 (settled) | 0.7587 | 3.01 | yes | 150.1875 | -0.6559 | yes |
| loam unfed | t95 | 0.3060 | settled | 0.3046 | F3 (settled) | -0.0014 | 0.005 | yes | 0.3075 | 0.0015 | yes |
| loam fed | F@end | 208.6370 | inside the mark by estimate; reference = the rule's estimate | 208.7543 | F3 (settled) | 0.1173 | 4.1316 | yes | 207.8046 | -0.8324 | yes |
| loam unfed | F@end | 156.8459 | settled; reference = the rule's estimate | 157.1165 | F3 (settled) | 0.2706 | 3.1255 | yes | 155.7552 | -1.0907 | yes |


**The quantities whose ParFlow reference is not established, and the three rows removed from G2** (in-house F0 / F1 / F2 / F3; ParFlow's series as the record reads them, from `m_record.json`: diagonal (1,1)…(8,8), UNIT-0 depth (1,1)…(1,8), clay (1,1)…)


| Quantity | In-house F0 / F1 / F2 / F3 | In-house reading | In-house estimate | ParFlow (reading; estimate) | Why no gate |
|---|---|---|---|---|---|
| loam fed C | 198.201 / 199.271 / 199.170 / 198.751 | not established | – | 175.84 / 183.96 / 188.00 / 189.99 (inside the mark by estimate; estimate 191.94 ± 0.07) | removed from G2: depends on the refinement path in ParFlow (§9.12) |
| loam fed net X | 192.545 / 193.683 / 193.614 / 193.214 | not established | – | 168.44 / 177.56 / 182.04 / 184.25 (inside the mark by estimate; estimate 186.37 ± 0.02) | removed from G2: depends on the refinement path in ParFlow (§9.12) |
| loam unfed I | 115.041 / 116.013 / 117.278 / 118.957 | not established | – | 143.32 / 141.30 / 140.43 / 140.47 (settled) | removed from G2: depends on the refinement path in ParFlow (§9.12) |
| loam fed I | 83.453 / 81.903 / 81.490 / 81.658 | settled | – | 108.97 / 99.60 / 94.33 / 91.51 (not established; estimate 88.25 ± 0.69) | registered: not established |
| loam fed t95 | 0.126 / 0.121 / 0.118 / 0.116 | settled | 0.114 | 0.14 / 0.13 / 0.13 / 0.12 (not established; estimate 0.11 ± 0.01) | registered: not established |
| loam unfed Q | 56.810 / 57.183 / 57.570 / 57.733 | settled | – | 48.71 / 52.05 / 54.39 / 55.76 (not established; estimate 57.66 ± 2.33) | registered: not established |
| loam unfed C | 128.149 / 126.805 / 125.152 / 123.310 | not established | – | 107.97 / 106.65 / 105.17 / 103.77 (not established) | registered: not established |
| loam unfed net X | 122.513 / 121.237 / 119.616 / 117.796 | not established | – | 100.59 / 100.27 / 99.23 / 97.87 (not established) | registered: not established |
| loam UNIT-0 I | 123.285 / 121.881 / 121.204 / 120.886 | settled | 120.607 | 135.18 / 128.68 / 125.01 / 122.98 (not established; estimate 120.47 ± 0.20) | registered: not established; part R in T10 |
| loam UNIT-0 Q | 135.615 / 137.486 / 138.388 / 138.811 | settled | 139.183 | 119.76 / 128.42 / 133.31 / 136.01 (not established; estimate 139.36 ± 0.27) | registered: not established; part R in T10 |
| clay unfed C + I | 158.049 / 158.018 / 157.919 / 157.874 | settled | – | 161.71 / 160.41 / 159.44 (settled) | registered: three levels, no floor measured |
| clay unfed Q | 141.951 / 141.982 / 142.081 / 142.126 | settled | – | 138.29 / 139.59 / 140.56 (settled) | registered: three levels, no floor measured |
| clay fed C | 128.347 / 129.272 / 129.313 / 129.189 | not established | – | 116.61 / 121.81 / – (not established) | registered: two levels |
| clay fed I | 39.600 / 38.595 / 38.375 / 38.409 | settled | – | 53.82 / 47.76 / – (not established) | registered: two levels |
| clay fed C + I | 167.947 / 167.867 / 167.689 / 167.598 | settled | – | 170.43 / 169.57 / – (not established) | registered: two levels |
| clay fed Q | 282.053 / 282.133 / 282.311 / 282.402 | settled | – | 279.57 / 280.43 / – (not established) | registered: two levels |


### T8. G4 (N10): ε, ε/2, ε/4


| Set | Case @ level | G4 | Failing quantities | I at the end: ε / ε/2 / ε/4 | d1 / d2 | ρ |
|---|---|---|---|---|---|---|
| F2 set | N1@F2 | pass | – | 81.4901 / 81.4714 / 81.4631 | -0.0186 / -0.0083 | 0.45 |
| F2 set | N2@F2 | pass | – | 117.2779 / 117.2394 / 117.2202 | -0.0385 / -0.0192 | 0.50 |
| F2 set | N5@F2 | FAIL | I@end | 38.3755 / 38.3561 / 38.3345 | -0.0194 / -0.0216 | 1.11 |
| F2 set | N6@F2 | pass | – | 44.9942 / 44.9506 / 44.9311 | -0.0436 / -0.0195 | 0.45 |
| F2 set | N1@F3 | pass | – | 81.6580 / 81.6295 / 81.6197 | -0.0286 / -0.0098 | 0.34 |
| F2 set | N5@F3 | pass | – | 38.4093 / 38.3787 / 38.3641 | -0.0306 / -0.0146 | 0.48 |
| F1 set | N1@F1 | pass | – | 81.9029 / 81.8860 / 81.8795 | -0.0169 / -0.0064 | 0.38 |
| F1 set | N2@F1 | pass | – | 116.0129 / 115.9779 / 115.9607 | -0.0351 / -0.0171 | 0.49 |
| F1 set | N5@F1 | pass | – | 38.5950 / 38.5703 / 38.5621 | -0.0247 / -0.0082 | 0.33 |
| F1 set | N6@F1 | pass | – | 44.9859 / 44.9540 / 44.9375 | -0.0320 / -0.0165 | 0.52 |
| F1 set | N1@F2 | pass | – | 81.4901 / 81.4714 / 81.4631 | -0.0186 / -0.0083 | 0.45 |
| F1 set | N5@F2 | FAIL | I@end | 38.3755 / 38.3561 / 38.3345 | -0.0194 / -0.0216 | 1.11 |


**Clay: failed attempts, fallback uses and wall time against ε** (wall: `summary.json`, shared machine)


| Row | Level | Width | Accepted | Failed | Fallback uses | Wall [s] | Smallest step after a failure [d] |
|---|---|---|---|---|---|---|---|
| N5 | F1 | ε | 960 | 12 | 9 | 30 | 0.000008088 |
| N5 | F1 | ε/2 | 1451 | 96 | 98 | 61 | 0.000001926 |
| N5 | F1 | ε/4 | 2395 | 351 | 365 | 144 | 0.000000666 |
| N5 | F2 | ε | 1468 | 6 | 4 | 162 | 0.000005662 |
| N5 | F2 | ε/2 | 2150 | 5 | 7 | 241 | 0.000006456 |
| N5 | F2 | ε/4 | 3209 | 29 | 43 | 389 | 0.000001861 |
| N5 | F3 | ε | 2328 | 8 | 2 | 1141 | 0.000001088 |
| N5 | F3 | ε/2 | 3245 | 7 | 9 | 1667 | 0.000001000 |
| N5 | F3 | ε/4 | 4958 | 4 | 14 | 2724 | 0.000008677 |
| N6 | F1 | ε | 839 | 15 | 16 | 29 | 0.000014040 |
| N6 | F1 | ε/2 | 1234 | 66 | 89 | 52 | 0.000003013 |
| N6 | F1 | ε/4 | 1939 | 238 | 258 | 111 | 0.000000654 |
| N6 | F2 | ε | 1398 | 8 | 3 | 158 | 0.000016041 |
| N6 | F2 | ε/2 | 2041 | 13 | 14 | 234 | 0.000008334 |
| N6 | F2 | ε/4 | 3021 | 39 | 64 | 388 | 0.000001249 |
| N6 | F3 | ε | 2053 | 5 | 2 | 1010 | 0.000022676 |


### T9. G5 (N11): process wall times from `cap.json` (process start to exit), and the in-process times


| Level | Row | Process walls [s] | Median | In-process walls [s] | Limit | G5 |
|---|---|---|---|---|---|---|
| F2 | N1 | 63.10 / 63.77 / 64.99 | 63.77 | 62.75 / 63.50 / 64.72 | 120 | pass |
| F2 | N2 | 46.04 / 46.00 / 45.94 | 46.00 | 45.74 / 45.72 / 45.66 | 120 | pass |
| F2 | N3 | 27.31 / 27.27 / 27.73 | 27.31 | 27.03 / 27.02 / 27.46 | 120 | pass |
| F2 | N5 | 170.80 / 170.91 / 170.77 | 170.80 | 170.52 / 170.61 / 170.50 | 120 | FAIL |
| F2 | N6 | 160.92 / 160.08 / 159.25 | 160.08 | 160.60 / 159.80 / 158.90 | 120 | FAIL |
| F2 | N7 | 120.56 / 120.78 / 120.91 | 120.78 | 120.26 / 120.49 / 120.60 | 120 | FAIL |
| F2 | N4 | 87.01 / 87.11 / 86.97 | 87.01 | 86.76 / 86.78 / 86.65 | 240 | pass |
| F2 | N8 | 346.40 | 346.40 | 346.13 | 240 | FAIL |
| F1 | N1 | 11.11 / 11.04 / 11.06 | 11.06 | 10.79 / 10.80 / 10.81 | 120 | pass |
| F1 | N2 | 8.55 / 8.50 / 8.52 | 8.52 | 8.29 / 8.25 / 8.24 | 120 | pass |
| F1 | N3 | 5.71 / 5.78 / 5.72 | 5.72 | 5.47 / 5.52 / 5.45 | 120 | pass |
| F1 | N5 | 28.52 / 28.64 / 28.49 | 28.52 | 28.26 / 28.35 / 28.22 | 120 | pass |
| F1 | N6 | 27.18 / 27.26 / 27.37 | 27.26 | 26.90 / 26.97 / 27.05 | 120 | pass |
| F1 | N7 | 23.59 / 23.74 / 23.48 | 23.59 | 23.30 / 23.48 / 23.21 | 120 | pass |
| F1 | N4 | 15.42 / 15.54 / 15.40 | 15.42 | 15.12 / 15.20 / 15.13 | 240 | pass |
| F1 | N8 | 73.38 / 73.25 / 73.40 | 73.38 | 73.12 / 72.97 / 73.07 | 240 | pass |


### T10. Part R (ParFlow 3.15.0, K2, information): depth-only series by the record's rule


| ParFlow series | Values | Mark | Reading | Estimate | In-house F3 | In-house F1 |
|---|---|---|---|---|---|---|
| loam fed C, depth-only (1,4) (1,8) (1,16) (1,32) | 192.74 / 195.71 / 197.22 / 198.00 | 3.960 | settled | 198.808 | 198.751 | 199.271 |
| loam unfed C, (1,1) (1,16) (1,32) | 107.97 / 128.42 / 129.37 | – | not a series of halvings; reported | – | 123.310 | 126.805 |
| loam UNIT-0 I, depth-only (1,8) (1,16) (1,32) (1,64) | 122.98 / 121.89 / 121.31 / 121.01 | 2.420 | settled | 120.671 | 120.886 | 121.881 |
| loam UNIT-0 Q, depth-only (1,8) (1,16) (1,32) (1,64) | 136.01 / 137.47 / 138.24 / 138.65 | 2.773 | settled | 139.096 | 138.811 | 137.486 |


| Part R run | C | I | Q | bin 6 | Xin | Wall [s] |
|---|---|---|---|---|---|---|
| unit0_loam_long_unfed_l1x16_K2 | – | 121.89 | 137.47 | 10.16 | – | 54.5 |
| unit0_loam_long_unfed_l1x32_K2 | – | 121.31 | 138.24 | 10.11 | – | 131.7 |
| unit0_loam_long_unfed_l1x64_K2 | – | 121.01 | 138.65 | 10.08 | – | 304.7 |
| unit0_loam_long_unfed_l2x16_K2 | – | 121.88 | 137.48 | 10.15 | – | 161.4 |
| unit0_loam_long_unfed_l2x8_K2 | – | 122.98 | 136.02 | 10.25 | – | 74.1 |
| unit_loam_long_fed_l1x16_K2 | 197.22 | 82.88 | 169.89 | 6.59 | 9.14 | 50.9 |
| unit_loam_long_fed_l1x32_K2 | 198.00 | 81.81 | 170.19 | 6.30 | 8.90 | 125.3 |
| unit_loam_long_unfed_l1x16_K2 | 128.42 | 114.93 | 56.65 | 15.19 | 28.99 | 53.5 |
| unit_loam_long_unfed_l1x32_K2 | 129.37 | 113.56 | 57.07 | 14.52 | 28.33 | 127.4 |


### T11. The two-storm rows (N4, N8): Q2a and Q3a by the record's code; volumes at each storm's end and the event's end


| Row | Level | Q2a gap [L/m] | % of 30.078 | Q3a storm 1 at ψ_b 0.1 / 0.2 / 0.3 [m³/d per m] | Storm 2 | Differences [%] | Wall [s] |
|---|---|---|---|---|---|---|---|
| N4 | F1 | 2.050 | 6.82 | 0.3249 / 0.3550 / 0.4360 | 0.1982 / 0.2144 / 0.2736 | 39.0 / 39.6 / 37.3 | 16 |
| N4 | F2 | 2.089 | 6.95 | 0.3202 / 0.3558 / 0.4389 | 0.1999 / 0.2143 / 0.2748 | 37.6 / 39.8 / 37.4 | 85 |
| N4 | F3 | 2.110 | 7.01 | 0.3176 / 0.3571 / 0.4402 | 0.2000 / 0.2152 / 0.2757 | 37.0 / 39.7 / 37.4 | 545 |
| N8 | F1 | 1.553 | 5.16 | 0.2046 / 0.2390 / 0.3021 | 0.1050 / 0.1046 / 0.1402 | 48.7 / 56.2 / 53.6 | 75 |
| N8 | F2 | 1.598 | 5.31 | 0.1947 / 0.2383 / 0.3016 | 0.1053 / 0.1050 / 0.1402 | 45.9 / 56.0 / 53.5 | 336 |
| N8 | F3 | 1.608 | 5.35 | 0.1935 / 0.2361 / 0.3019 | 0.1056 / 0.1052 / 0.1404 | 45.4 / 55.5 / 53.5 | 2592 |


| Row | Quantity at the end of s1 (storm 1), s2 (storm 2), rec (the event) | F1 / F2 / F3 | Reading (three levels) |
|---|---|---|---|
| N4 | C@s1 | 117.200 / 116.984 / 116.537 | not established |
| N4 | I@s1 | 59.367 / 59.048 / 59.234 | settled |
| N4 | Xout@s1 | 93.948 / 94.476 / 94.675 | settled |
| N4 | Xin@s1 | 6.753 / 7.498 / 8.143 | not established |
| N4 | Xnet@s1 | 87.194 / 86.978 / 86.532 | not established |
| N4 | Q@s1 | 48.153 / 48.690 / 48.950 | settled |
| N4 | F@s1 | 123.953 / 124.482 / 124.681 | settled |
| N4 | C@s2 | 207.005 / 206.598 / 205.876 | not established |
| N4 | I@s2 | 92.120 / 92.006 / 92.440 | not established |
| N4 | Xout@s2 | 188.784 / 189.508 / 189.748 | settled |
| N4 | Xin@s2 | 11.784 / 12.916 / 13.877 | not established |
| N4 | Xnet@s2 | 176.999 / 176.592 / 175.870 | not established |
| N4 | Q@s2 | 150.568 / 151.090 / 151.379 | settled |
| N4 | F@s2 | 218.789 / 219.514 / 219.753 | settled |
| N4 | C@rec | 207.127 / 206.720 / 205.995 | not established |
| N4 | I@rec | 92.191 / 92.074 / 92.513 | not established |
| N4 | Xout@rec | 215.095 / 215.909 / 216.189 | settled |
| N4 | Xin@rec | 13.562 / 14.752 / 15.735 | not established |
| N4 | Xnet@rec | 201.533 / 201.158 / 200.453 | not established |
| N4 | Q@rec | 150.683 / 151.206 / 151.492 | settled |
| N4 | F@rec | 220.689 / 221.472 / 221.730 | settled |
| N8 | C@s1 | 85.515 / 85.425 / 85.257 | not established |
| N8 | I@s1 | 26.706 / 26.530 / 26.573 | settled |
| N8 | Xout@s1 | 57.231 / 57.283 / 57.250 | settled |
| N8 | Xin@s1 | 1.721 / 1.863 / 1.998 | settled |
| N8 | Xnet@s1 | 55.510 / 55.419 / 55.252 | not established |
| N8 | Q@s1 | 112.442 / 112.710 / 112.835 | settled |
| N8 | F@s1 | 87.236 / 87.288 / 87.255 | settled |
| N8 | C@s2 | 142.431 / 142.457 / 142.287 | not established |
| N8 | I@s2 | 41.620 / 41.490 / 41.594 | settled |
| N8 | Xout@s2 | 115.443 / 115.693 / 115.727 | settled |
| N8 | Xin@s2 | 3.017 / 3.242 / 3.446 | settled |
| N8 | Xnet@s2 | 112.426 / 112.452 / 112.281 | not established |
| N8 | Q@s2 | 265.603 / 265.708 / 265.775 | settled |
| N8 | F@s2 | 145.449 / 145.699 / 145.733 | settled |
| N8 | C@rec | 142.533 / 142.560 / 142.390 | not established |
| N8 | I@rec | 41.677 / 41.543 / 41.649 | settled |
| N8 | Xout@rec | 136.343 / 136.677 / 136.772 | settled |
| N8 | Xin@rec | 3.207 / 3.440 / 3.648 | settled |
| N8 | Xnet@rec | 133.136 / 133.237 / 133.124 | not established |
| N8 | Q@rec | 265.790 / 265.897 / 265.961 | settled |
| N8 | F@rec | 145.740 / 146.000 / 146.038 | settled |


### T12. Hydrograph and pond, fed and unfed long storms (§3), at F1 (W_tot) and F2


| Row | Level | Peak outflow [L/d per m] | At [d] | Half of peak at [d] | 95 % of peak at [d] | Outflow at 0.6 d | Outflow at 0.9 d | Largest pond [L/m] | At [d] | Pond at 0.9 d |
|---|---|---|---|---|---|---|---|---|---|---|
| N1 | F1 | 432.3 | 0.6000 | 0.1814 | 0.4657 | 432.3 | 0.00 | 0.306 | 0.6000 | 0.0000 |
| N1 | F2 | 432.3 | 0.6000 | 0.1804 | 0.4654 | 432.3 | 0.00 | 0.305 | 0.6000 | 0.0000 |
| N2 | F1 | 164.5 | 0.6000 | 0.2659 | 0.5622 | 164.5 | 0.00 | 0.120 | 0.6000 | 0.0000 |
| N2 | F2 | 164.6 | 0.6000 | 0.2591 | 0.5617 | 164.6 | 0.00 | 0.119 | 0.6000 | 0.0000 |
| N5 | F1 | 576.7 | 0.6000 | 0.0911 | 0.3117 | 576.7 | 0.00 | 0.345 | 0.6000 | 0.0000 |
| N5 | F2 | 576.4 | 0.6000 | 0.0900 | 0.3104 | 576.4 | 0.00 | 0.344 | 0.6000 | 0.0000 |
| N6 | F1 | 323.7 | 0.6000 | 0.1998 | 0.4234 | 323.7 | 0.00 | 0.192 | 0.6000 | 0.0000 |
| N6 | F2 | 323.3 | 0.6000 | 0.1989 | 0.4210 | 323.3 | 0.00 | 0.190 | 0.6000 | 0.0000 |


### T13. The observables at the reading times (§2.2 item 9, §3), every N1–N8 run [L/m]

C, I, I at the channel's position (UNIT-0's I_ch), the four exchange parts (wall out, wall in, base out, base in) and net X, Q, run-on and applied run-on, the first column's intake, the four regions' storage change, S_f and its specific-storage part at the reading time, and the 16 bins (bin 1 is the first 0.0625 m).


| Run | Reading | C | I | I_ch | Wall out | Wall in | Base out | Base in | Net X | Q | Run-on | Applied | First column | Regions up / channel / down / below | S_f | Ss part |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| N1_loam_unit_long_fed_F0 | storm | 198.08 | 83.38 | 0.00 | 77.24 | 5.68 | 96.52 | 0.00 | 168.07 | 168.23 | 150.00 | 150.00 | 2.106 | 29.31 / 30.01 / 29.31 / 192.83 | 33.594 | 1.22e-05 |
| N1_loam_unit_long_fed_F0 | rec | 198.20 | 83.45 | 0.00 | 84.46 | 7.33 | 115.41 | 0.00 | 192.54 | 168.35 | 150.00 | 150.00 | 2.107 | 23.04 / 5.66 / 23.04 / 229.91 | 9.245 | -4.04e-06 |
| N1_loam_unit_long_fed_F1 | storm | 199.15 | 81.83 | 0.00 | 79.17 | 6.75 | 96.73 | 0.00 | 169.14 | 168.71 | 150.00 | 150.00 | 1.027 | 29.31 / 30.01 / 29.31 / 192.35 | 33.594 | 1.22e-05 |
| N1_loam_unit_long_fed_F1 | rec | 199.27 | 81.90 | 0.00 | 86.60 | 8.53 | 115.62 | 0.00 | 193.68 | 168.83 | 150.00 | 150.00 | 1.027 | 23.02 / 5.59 / 23.02 / 229.54 | 9.177 | -4.04e-06 |
| N1_loam_unit_long_fed_F2 | storm | 199.05 | 81.42 | 0.00 | 79.97 | 7.50 | 96.57 | 0.00 | 169.04 | 169.23 | 150.00 | 150.00 | 0.508 | 29.31 / 30.01 / 29.31 / 191.84 | 33.594 | 1.22e-05 |
| N1_loam_unit_long_fed_F2 | rec | 199.17 | 81.49 | 0.00 | 87.48 | 9.34 | 115.47 | 0.00 | 193.61 | 169.34 | 150.00 | 150.00 | 0.508 | 23.02 / 5.56 / 23.02 / 229.07 | 9.145 | -4.04e-06 |
| N1_loam_unit_long_fed_F3 | storm | 198.63 | 81.58 | 0.00 | 80.28 | 8.14 | 96.49 | 0.00 | 168.63 | 169.48 | 150.00 | 150.00 | 0.253 | 29.31 / 30.01 / 29.31 / 191.58 | 33.594 | 1.22e-05 |
| N1_loam_unit_long_fed_F3 | rec | 198.75 | 81.66 | 0.00 | 87.82 | 10.00 | 115.39 | 0.00 | 193.21 | 169.59 | 150.00 | 150.00 | 0.253 | 23.01 / 5.54 / 23.01 / 228.85 | 9.125 | -4.04e-06 |
| N1_loam_unit_long_fed_G0 | storm | 198.29 | 82.33 | 0.00 | 77.36 | 5.25 | 96.18 | 0.00 | 168.28 | 169.08 | 150.00 | 150.00 | 4.218 | 29.31 / 30.01 / 29.31 / 191.98 | 33.594 | 1.22e-05 |
| N1_loam_unit_long_fed_G0 | rec | 198.41 | 82.41 | 0.00 | 84.57 | 6.83 | 114.79 | 0.00 | 192.53 | 169.18 | 150.00 | 150.00 | 4.220 | 23.07 / 5.88 / 23.07 / 228.79 | 9.472 | -4.03e-06 |
| N1_loam_unit_long_fed_G1 | storm | 199.35 | 81.02 | 0.00 | 78.83 | 6.00 | 96.52 | 0.00 | 169.35 | 169.32 | 150.00 | 150.00 | 2.060 | 29.31 / 30.01 / 29.31 / 191.74 | 33.594 | 1.22e-05 |
| N1_loam_unit_long_fed_G1 | rec | 199.47 | 81.09 | 0.00 | 86.22 | 7.73 | 115.31 | 0.00 | 193.80 | 169.43 | 150.00 | 150.00 | 2.061 | 23.04 / 5.67 / 23.04 / 228.82 | 9.263 | -4.03e-06 |
| N1_loam_unit_long_fed_G2 | storm | 199.47 | 80.72 | 0.00 | 79.66 | 6.72 | 96.53 | 0.00 | 169.47 | 169.50 | 150.00 | 150.00 | 1.017 | 29.31 / 30.01 / 29.31 / 191.56 | 33.594 | 1.22e-05 |
| N1_loam_unit_long_fed_G2 | rec | 199.60 | 80.79 | 0.00 | 87.14 | 8.53 | 115.39 | 0.00 | 194.00 | 169.61 | 150.00 | 150.00 | 1.017 | 23.02 / 5.59 / 23.02 / 228.75 | 9.181 | -4.04e-06 |
| N2_loam_unit_long_unfed_F0 | storm | 128.11 | 114.98 | 0.00 | 45.70 | 23.40 | 75.80 | 0.00 | 98.10 | 56.78 | 0.00 | 0.00 | 2.275 | 29.31 / 30.01 / 29.31 / 154.46 | 33.594 | 1.22e-05 |
| N2_loam_unit_long_unfed_F0 | rec | 128.15 | 115.04 | 0.00 | 52.88 | 25.05 | 94.68 | 0.00 | 122.51 | 56.81 | 0.00 | -0.00 | 2.275 | 23.03 / 5.64 / 23.03 / 191.49 | 9.225 | -4.04e-06 |
| N2_loam_unit_long_unfed_F1 | storm | 126.76 | 115.96 | 0.00 | 47.88 | 27.16 | 76.04 | 0.00 | 96.76 | 57.16 | 0.00 | -0.00 | 1.118 | 29.31 / 30.01 / 29.31 / 154.09 | 33.594 | 1.22e-05 |
| N2_loam_unit_long_unfed_F1 | rec | 126.80 | 116.01 | 0.00 | 55.27 | 28.95 | 94.91 | 0.00 | 121.24 | 57.18 | 0.00 | -0.00 | 1.119 | 23.01 / 5.57 / 23.01 / 191.22 | 9.156 | -4.04e-06 |
| N2_loam_unit_long_unfed_F2 | storm | 125.11 | 117.23 | 0.00 | 48.82 | 29.72 | 76.01 | 0.00 | 95.10 | 57.54 | 0.00 | 0.00 | 0.554 | 29.31 / 30.01 / 29.31 / 153.71 | 33.594 | 1.22e-05 |
| N2_loam_unit_long_unfed_F2 | rec | 125.15 | 117.28 | 0.00 | 56.30 | 31.57 | 94.89 | 0.00 | 119.62 | 57.57 | 0.00 | 0.00 | 0.555 | 23.01 / 5.54 / 23.01 / 190.88 | 9.125 | -4.04e-06 |
| N2_loam_unit_long_unfed_F3 | storm | 123.27 | 118.91 | 0.00 | 49.17 | 31.94 | 76.03 | 0.00 | 93.26 | 57.71 | 0.00 | 0.00 | 0.276 | 29.31 / 30.01 / 29.31 / 153.54 | 33.594 | 1.22e-05 |
| N2_loam_unit_long_unfed_F3 | rec | 123.31 | 118.96 | 0.00 | 56.69 | 33.81 | 94.92 | 0.00 | 117.80 | 57.73 | 0.00 | 0.00 | 0.276 | 23.00 / 5.51 / 23.00 / 190.76 | 9.103 | -4.04e-06 |
| N2_loam_unit_long_unfed_G0 | storm | 129.86 | 113.04 | 0.00 | 46.20 | 22.41 | 76.06 | 0.00 | 99.85 | 56.98 | 0.00 | 0.00 | 4.516 | 29.31 / 30.01 / 29.31 / 154.26 | 33.594 | 1.22e-05 |
| N2_loam_unit_long_unfed_G0 | rec | 129.90 | 113.09 | 0.00 | 53.37 | 23.99 | 94.66 | 0.00 | 124.03 | 57.01 | 0.00 | 0.00 | 4.516 | 23.06 / 5.86 / 23.06 / 191.01 | 9.453 | -4.03e-06 |
| N2_loam_unit_long_unfed_G1 | storm | 128.69 | 113.74 | 0.00 | 47.48 | 25.05 | 76.25 | 0.00 | 98.68 | 57.46 | 0.00 | 0.00 | 2.229 | 29.31 / 30.01 / 29.31 / 153.79 | 33.594 | 1.22e-05 |
| N2_loam_unit_long_unfed_G1 | rec | 128.73 | 113.79 | 0.00 | 54.84 | 26.79 | 95.03 | 0.00 | 123.08 | 57.48 | 0.00 | 0.00 | 2.230 | 23.03 / 5.65 / 23.03 / 190.81 | 9.243 | -4.04e-06 |
| N2_loam_unit_long_unfed_G2 | storm | 127.10 | 115.09 | 0.00 | 48.44 | 27.49 | 76.14 | 0.00 | 97.09 | 57.70 | 0.00 | 0.00 | 1.108 | 29.31 / 30.01 / 29.31 / 153.55 | 33.594 | 1.22e-05 |
| N2_loam_unit_long_unfed_G2 | rec | 127.14 | 115.14 | 0.00 | 55.89 | 29.30 | 94.99 | 0.00 | 121.57 | 57.72 | 0.00 | -0.00 | 1.108 | 23.01 / 5.57 / 23.01 / 190.68 | 9.159 | -4.04e-06 |
| N3_loam_unit0_long_unfed_F0 | storm | 0.00 | 123.20 | 41.07 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 135.56 | 0.00 | 0.00 | 2.562 | 29.31 / 19.54 / 29.31 / 86.10 | – | – |
| N3_loam_unit0_long_unfed_F0 | rec | 0.00 | 123.29 | 41.10 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 135.61 | 0.00 | 0.00 | 2.562 | 23.00 / 15.33 / 23.00 / 103.06 | – | – |
| N3_loam_unit0_long_unfed_F1 | storm | 0.00 | 121.79 | 40.60 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 137.44 | 0.00 | 0.00 | 1.266 | 29.31 / 19.54 / 29.31 / 84.23 | – | – |
| N3_loam_unit0_long_unfed_F1 | rec | 0.00 | 121.88 | 40.63 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 137.49 | 0.00 | 0.00 | 1.266 | 22.99 / 15.33 / 22.99 / 101.21 | – | – |
| N3_loam_unit0_long_unfed_F2 | storm | 0.00 | 121.12 | 40.38 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 138.34 | 0.00 | 0.00 | 0.629 | 29.31 / 19.54 / 29.31 / 83.33 | – | – |
| N3_loam_unit0_long_unfed_F2 | rec | 0.00 | 121.20 | 40.41 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 138.39 | 0.00 | 0.00 | 0.629 | 22.99 / 15.33 / 22.99 / 100.31 | – | – |
| N3_loam_unit0_long_unfed_F3 | storm | 0.00 | 120.80 | 40.27 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 138.77 | 0.00 | 0.00 | 0.313 | 29.31 / 19.54 / 29.31 / 82.91 | – | – |
| N3_loam_unit0_long_unfed_F3 | rec | 0.00 | 120.89 | 40.30 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 138.81 | 0.00 | 0.00 | 0.313 | 22.99 / 15.33 / 22.99 / 99.89 | – | – |
| N5_clay_unit_long_fed_F0 | storm | 128.24 | 39.53 | 0.00 | 45.08 | 1.54 | 54.71 | 0.00 | 98.24 | 281.87 | 150.00 | 150.00 | 1.050 | 12.93 / 30.01 / 12.93 / 111.91 | 33.594 | 1.22e-05 |
| N5_clay_unit_long_fed_F0 | rec | 128.35 | 39.60 | 0.00 | 51.55 | 1.71 | 69.30 | 0.00 | 119.14 | 282.05 | 150.00 | 150.00 | 1.051 | 11.22 / 9.20 / 11.22 / 136.31 | 12.792 | -3.82e-06 |
| N5_clay_unit_long_fed_F1 | storm | 129.17 | 38.54 | 0.00 | 45.97 | 1.72 | 54.91 | 0.00 | 99.16 | 281.95 | 150.00 | 150.00 | 0.517 | 12.93 / 30.01 / 12.93 / 111.83 | 33.594 | 1.22e-05 |
| N5_clay_unit_long_fed_F1 | rec | 129.27 | 38.59 | 0.00 | 52.63 | 1.91 | 69.38 | 0.00 | 120.10 | 282.13 | 150.00 | 150.00 | 0.517 | 11.21 / 9.18 / 11.21 / 136.27 | 12.764 | -3.82e-06 |
| N5_clay_unit_long_fed_F2 | storm | 129.21 | 38.32 | 0.00 | 46.22 | 1.86 | 54.85 | 0.00 | 99.20 | 282.13 | 150.00 | 150.00 | 0.257 | 12.93 / 30.01 / 12.93 / 111.66 | 33.594 | 1.22e-05 |
| N5_clay_unit_long_fed_F2 | rec | 129.31 | 38.38 | 0.00 | 52.94 | 2.06 | 69.27 | 0.00 | 120.15 | 282.31 | 150.00 | 150.00 | 0.257 | 11.21 / 9.17 / 11.21 / 136.11 | 12.756 | -3.82e-06 |
| N5_clay_unit_long_fed_F3 | storm | 129.08 | 38.35 | 0.00 | 46.27 | 2.00 | 54.81 | 0.00 | 99.08 | 282.22 | 150.00 | 150.00 | 0.129 | 12.93 / 30.01 / 12.93 / 111.57 | 33.594 | 1.22e-05 |
| N5_clay_unit_long_fed_F3 | rec | 129.19 | 38.41 | 0.00 | 53.01 | 2.20 | 69.21 | 0.00 | 120.02 | 282.40 | 150.00 | 150.00 | 0.129 | 11.21 / 9.17 / 11.21 / 136.02 | 12.755 | -3.82e-06 |
| N5_clay_unit_long_fed_G0 | storm | 127.96 | 39.67 | 0.00 | 44.77 | 1.40 | 54.58 | 0.00 | 97.95 | 282.03 | 150.00 | 150.00 | 2.133 | 12.93 / 30.01 / 12.93 / 111.75 | 33.594 | 1.22e-05 |
| N5_clay_unit_long_fed_G0 | rec | 128.06 | 39.73 | 0.00 | 51.30 | 1.57 | 69.08 | 0.00 | 118.82 | 282.21 | 150.00 | 150.00 | 2.135 | 11.21 / 9.24 / 11.21 / 136.12 | 12.828 | -3.82e-06 |
| N5_clay_unit_long_fed_G1 | storm | 128.77 | 38.76 | 0.00 | 45.59 | 1.61 | 54.79 | 0.00 | 98.77 | 282.13 | 150.00 | 150.00 | 1.045 | 12.93 / 30.01 / 12.93 / 111.66 | 33.594 | 1.22e-05 |
| N5_clay_unit_long_fed_G1 | rec | 128.88 | 38.82 | 0.00 | 52.25 | 1.80 | 69.26 | 0.00 | 119.71 | 282.31 | 150.00 | 150.00 | 1.046 | 11.21 / 9.16 / 11.21 / 136.11 | 12.749 | -3.83e-06 |
| N5_clay_unit_long_fed_G2 | storm | 129.07 | 38.36 | 0.00 | 46.00 | 1.72 | 54.79 | 0.00 | 99.06 | 282.23 | 150.00 | 150.00 | 0.517 | 12.93 / 30.01 / 12.93 / 111.56 | 33.594 | 1.22e-05 |
| N5_clay_unit_long_fed_G2 | rec | 129.17 | 38.42 | 0.00 | 52.71 | 1.92 | 69.22 | 0.00 | 120.01 | 282.41 | 150.00 | 150.00 | 0.518 | 11.21 / 9.16 / 11.21 / 136.02 | 12.744 | -3.83e-06 |
| N6_clay_unit_long_unfed_F0 | storm | 112.37 | 45.57 | 0.00 | 37.38 | 4.60 | 49.59 | 0.00 | 82.36 | 141.87 | 0.00 | -0.00 | 1.086 | 12.93 / 30.01 / 12.93 / 102.07 | 33.594 | 1.22e-05 |
| N6_clay_unit_long_unfed_F0 | rec | 112.43 | 45.62 | 0.00 | 43.83 | 4.76 | 64.17 | 0.00 | 103.24 | 141.95 | 0.00 | 0.00 | 1.086 | 11.22 / 9.19 / 11.22 / 126.42 | 12.781 | -3.82e-06 |
| N6_clay_unit_long_unfed_F1 | storm | 112.97 | 44.94 | 0.00 | 38.30 | 5.07 | 49.73 | 0.00 | 82.96 | 141.90 | 0.00 | 0.00 | 0.537 | 12.93 / 30.01 / 12.93 / 102.04 | 33.594 | 1.22e-05 |
| N6_clay_unit_long_unfed_F1 | rec | 113.03 | 44.99 | 0.00 | 44.94 | 5.26 | 64.18 | 0.00 | 103.87 | 141.98 | 0.00 | 0.00 | 0.537 | 11.21 / 9.17 / 11.21 / 126.43 | 12.754 | -3.82e-06 |
| N6_clay_unit_long_unfed_F2 | storm | 112.86 | 44.95 | 0.00 | 38.59 | 5.43 | 49.70 | 0.00 | 82.85 | 142.00 | 0.00 | -0.00 | 0.268 | 12.93 / 30.01 / 12.93 / 101.94 | 33.594 | 1.22e-05 |
| N6_clay_unit_long_unfed_F2 | rec | 112.92 | 44.99 | 0.00 | 45.30 | 5.63 | 64.10 | 0.00 | 103.77 | 142.08 | 0.00 | -0.00 | 0.268 | 11.21 / 9.16 / 11.21 / 126.35 | 12.746 | -3.82e-06 |
| N6_clay_unit_long_unfed_F3 | storm | 112.60 | 45.17 | 0.00 | 38.68 | 5.76 | 49.67 | 0.00 | 82.59 | 142.04 | 0.00 | -0.00 | 0.134 | 12.93 / 30.01 / 12.93 / 101.90 | 33.594 | 1.22e-05 |
| N6_clay_unit_long_unfed_F3 | rec | 112.66 | 45.21 | 0.00 | 45.40 | 5.96 | 64.06 | 0.00 | 103.50 | 142.13 | 0.00 | -0.00 | 0.134 | 11.21 / 9.16 / 11.21 / 126.31 | 12.744 | -3.82e-06 |
| N6_clay_unit_long_unfed_G0 | storm | 112.36 | 45.57 | 0.00 | 37.10 | 4.27 | 49.52 | 0.00 | 82.35 | 141.88 | 0.00 | 0.00 | 2.200 | 12.93 / 30.01 / 12.93 / 102.05 | 33.594 | 1.22e-05 |
| N6_clay_unit_long_unfed_G0 | rec | 112.42 | 45.62 | 0.00 | 43.62 | 4.44 | 64.01 | 0.00 | 103.19 | 141.96 | 0.00 | 0.00 | 2.201 | 11.21 / 9.23 / 11.21 / 126.38 | 12.818 | -3.83e-06 |
| N6_clay_unit_long_unfed_G1 | storm | 112.88 | 45.01 | 0.00 | 37.97 | 4.80 | 49.71 | 0.00 | 82.88 | 141.92 | 0.00 | 0.00 | 1.083 | 12.93 / 30.01 / 12.93 / 102.02 | 33.594 | 1.22e-05 |
| N6_clay_unit_long_unfed_G1 | rec | 112.95 | 45.05 | 0.00 | 44.62 | 4.99 | 64.17 | 0.00 | 103.80 | 142.00 | 0.00 | -0.00 | 1.083 | 11.21 / 9.15 / 11.21 / 126.43 | 12.737 | -3.83e-06 |
| N6_clay_unit_long_unfed_G2 | storm | 112.98 | 44.80 | 0.00 | 38.42 | 5.11 | 49.67 | 0.00 | 82.98 | 142.02 | 0.00 | 0.00 | 0.538 | 12.93 / 30.01 / 12.93 / 101.92 | 33.594 | 1.22e-05 |
| N6_clay_unit_long_unfed_G2 | rec | 113.05 | 44.85 | 0.00 | 45.12 | 5.30 | 64.09 | 0.00 | 103.91 | 142.10 | 0.00 | 0.00 | 0.538 | 11.21 / 9.14 / 11.21 / 126.34 | 12.731 | -3.83e-06 |
| N7_clay_unit0_long_unfed_F0 | storm | 0.00 | 69.31 | 23.10 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 207.39 | 0.00 | 0.00 | 1.440 | 12.93 / 8.62 / 12.93 / 57.92 | – | – |
| N7_clay_unit0_long_unfed_F0 | rec | 0.00 | 69.38 | 23.13 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 207.49 | 0.00 | 0.00 | 1.440 | 10.80 / 7.20 / 10.81 / 63.70 | – | – |
| N7_clay_unit0_long_unfed_F1 | storm | 0.00 | 69.24 | 23.09 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 207.47 | 0.00 | 0.00 | 0.719 | 12.93 / 8.62 / 12.93 / 57.84 | – | – |
| N7_clay_unit0_long_unfed_F1 | rec | 0.00 | 69.32 | 23.11 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 207.57 | 0.00 | 0.00 | 0.719 | 10.80 / 7.20 / 10.80 / 63.62 | – | – |
| N7_clay_unit0_long_unfed_F2 | storm | 0.00 | 69.35 | 23.12 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 207.33 | 0.00 | 0.00 | 0.360 | 12.93 / 8.62 / 12.93 / 57.98 | – | – |
| N7_clay_unit0_long_unfed_F2 | rec | 0.00 | 69.42 | 23.15 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 207.43 | 0.00 | 0.00 | 0.360 | 10.80 / 7.20 / 10.80 / 63.76 | – | – |
| N7_clay_unit0_long_unfed_F3 | storm | 0.00 | 69.41 | 23.14 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 207.25 | 0.00 | 0.00 | 0.180 | 12.93 / 8.62 / 12.93 / 58.06 | – | – |
| N7_clay_unit0_long_unfed_F3 | rec | 0.00 | 69.49 | 23.17 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 207.35 | 0.00 | 0.00 | 0.180 | 10.80 / 7.20 / 10.80 / 63.85 | – | – |
| N4_loam_unit_two_fed_F1 | s1 | 117.20 | 59.37 | 0.00 | 43.27 | 6.75 | 50.67 | 0.00 | 87.19 | 48.15 | 75.00 | 75.00 | 0.676 | 29.31 / 30.01 / 29.31 / 87.94 | 33.594 | 1.22e-05 |
| N4_loam_unit_two_fed_F1 | gap | 117.32 | 59.46 | 0.00 | 50.20 | 8.18 | 67.30 | 0.00 | 109.32 | 48.22 | 75.00 | 75.00 | 0.676 | 24.22 / 8.00 / 24.21 / 120.34 | 11.591 | -3.91e-06 |
| N4_loam_unit_two_fed_F1 | s2 | 207.00 | 92.12 | 0.00 | 80.45 | 11.78 | 108.33 | 0.00 | 177.00 | 150.57 | 150.00 | 150.00 | 1.083 | 29.31 / 30.01 / 29.31 / 210.49 | 33.594 | 1.22e-05 |
| N4_loam_unit_two_fed_F1 | rec | 207.13 | 92.19 | 0.00 | 87.88 | 13.56 | 127.22 | 0.00 | 201.53 | 150.68 | 150.00 | 150.00 | 1.083 | 23.03 / 5.59 / 23.03 / 247.67 | 9.182 | -4.04e-06 |
| N4_loam_unit_two_fed_F2 | s1 | 116.98 | 59.05 | 0.00 | 43.99 | 7.50 | 50.49 | 0.00 | 86.98 | 48.69 | 75.00 | 75.00 | 0.332 | 29.31 / 30.01 / 29.31 / 87.40 | 33.594 | 1.22e-05 |
| N4_loam_unit_two_fed_F2 | gap | 117.10 | 59.14 | 0.00 | 50.98 | 8.98 | 67.11 | 0.00 | 109.11 | 48.76 | 75.00 | 75.00 | 0.333 | 24.21 / 7.99 / 24.21 / 119.84 | 11.580 | -3.91e-06 |
| N4_loam_unit_two_fed_F2 | s2 | 206.60 | 92.01 | 0.00 | 81.34 | 12.92 | 108.17 | 0.00 | 176.59 | 151.09 | 150.00 | 150.00 | 0.535 | 29.31 / 30.01 / 29.31 / 209.97 | 33.594 | 1.22e-05 |
| N4_loam_unit_two_fed_F2 | rec | 206.72 | 92.07 | 0.00 | 88.85 | 14.75 | 127.06 | 0.00 | 201.16 | 151.21 | 150.00 | 150.00 | 0.535 | 23.02 / 5.56 / 23.02 / 247.19 | 9.151 | -4.04e-06 |
| N4_loam_unit_two_fed_F3 | s1 | 116.54 | 59.23 | 0.00 | 44.27 | 8.14 | 50.40 | 0.00 | 86.53 | 48.95 | 75.00 | 75.00 | 0.165 | 29.31 / 30.01 / 29.31 / 87.14 | 33.594 | 1.22e-05 |
| N4_loam_unit_two_fed_F3 | gap | 116.66 | 59.32 | 0.00 | 51.30 | 9.64 | 67.02 | 0.00 | 108.68 | 49.02 | 75.00 | 75.00 | 0.165 | 24.20 / 7.98 / 24.20 / 119.60 | 11.567 | -3.91e-06 |
| N4_loam_unit_two_fed_F3 | s2 | 205.88 | 92.44 | 0.00 | 81.68 | 13.88 | 108.07 | 0.00 | 175.87 | 151.38 | 150.00 | 150.00 | 0.266 | 29.31 / 30.01 / 29.31 / 209.68 | 33.594 | 1.22e-05 |
| N4_loam_unit_two_fed_F3 | rec | 205.99 | 92.51 | 0.00 | 89.22 | 15.74 | 126.97 | 0.00 | 200.45 | 151.49 | 150.00 | 150.00 | 0.266 | 23.01 / 5.54 / 23.01 / 246.94 | 9.130 | -4.04e-06 |
| N8_clay_unit_two_fed_F1 | s1 | 85.52 | 26.71 | 0.00 | 26.94 | 1.72 | 30.30 | 0.00 | 55.51 | 112.44 | 75.00 | 75.00 | 0.332 | 12.93 / 30.01 / 12.93 / 56.35 | 33.594 | 1.22e-05 |
| N8_clay_unit_two_fed_F1 | gap | 85.63 | 26.77 | 0.00 | 33.07 | 1.88 | 42.79 | 0.00 | 73.98 | 112.61 | 75.00 | 75.00 | 0.332 | 11.55 / 11.65 / 11.55 / 77.64 | 15.235 | -3.50e-06 |
| N8_clay_unit_two_fed_F1 | s2 | 142.43 | 41.62 | 0.00 | 49.85 | 3.02 | 65.59 | 0.00 | 112.43 | 265.60 | 150.00 | 150.00 | 0.532 | 12.93 / 30.01 / 12.93 / 128.18 | 33.594 | 1.22e-05 |
| N8_clay_unit_two_fed_F1 | rec | 142.53 | 41.68 | 0.00 | 56.47 | 3.21 | 79.88 | 0.00 | 133.14 | 265.79 | 150.00 | 150.00 | 0.532 | 11.31 / 9.40 / 11.31 / 152.20 | 12.985 | -3.80e-06 |
| N8_clay_unit_two_fed_F2 | s1 | 85.42 | 26.53 | 0.00 | 27.11 | 1.86 | 30.17 | 0.00 | 55.42 | 112.71 | 75.00 | 75.00 | 0.165 | 12.93 / 30.01 / 12.93 / 56.08 | 33.594 | 1.22e-05 |
| N8_clay_unit_two_fed_F2 | gap | 85.54 | 26.58 | 0.00 | 33.31 | 2.03 | 42.69 | 0.00 | 73.97 | 112.88 | 75.00 | 75.00 | 0.165 | 11.55 / 11.57 / 11.55 / 77.45 | 15.159 | -3.51e-06 |
| N8_clay_unit_two_fed_F2 | s2 | 142.46 | 41.49 | 0.00 | 50.15 | 3.24 | 65.54 | 0.00 | 112.45 | 265.71 | 150.00 | 150.00 | 0.265 | 12.93 / 30.01 / 12.93 / 128.08 | 33.594 | 1.22e-05 |
| N8_clay_unit_two_fed_F2 | rec | 142.56 | 41.54 | 0.00 | 56.84 | 3.44 | 79.83 | 0.00 | 133.24 | 265.90 | 150.00 | 150.00 | 0.265 | 11.28 / 9.32 / 11.28 / 152.22 | 12.911 | -3.81e-06 |
| N8_clay_unit_two_fed_F3 | s1 | 85.26 | 26.57 | 0.00 | 27.14 | 2.00 | 30.11 | 0.00 | 55.25 | 112.84 | 75.00 | 75.00 | 0.082 | 12.93 / 30.01 / 12.93 / 55.96 | 33.594 | 1.22e-05 |
| N8_clay_unit_two_fed_F3 | gap | 85.37 | 26.63 | 0.00 | 33.36 | 2.17 | 42.63 | 0.00 | 73.83 | 113.00 | 75.00 | 75.00 | 0.082 | 11.55 / 11.54 / 11.55 / 77.36 | 15.131 | -3.52e-06 |
| N8_clay_unit_two_fed_F3 | s2 | 142.29 | 41.59 | 0.00 | 50.23 | 3.45 | 65.50 | 0.00 | 112.28 | 265.77 | 150.00 | 150.00 | 0.132 | 12.93 / 30.01 / 12.93 / 128.01 | 33.594 | 1.22e-05 |
| N8_clay_unit_two_fed_F3 | rec | 142.39 | 41.65 | 0.00 | 56.95 | 3.65 | 79.82 | 0.00 | 133.12 | 265.96 | 150.00 | 150.00 | 0.133 | 11.25 / 9.27 / 11.25 / 152.27 | 12.854 | -3.81e-06 |


**The 16 bins** (x = 0 to 1 m in steps of 0.0625 m) [L/m]


| Run | Reading | bin 1 … bin 16 |
|---|---|---|
| N1_loam_unit_long_fed_F0 | storm | 8.38 8.12 7.58 6.75 5.68 6.23 96.67 37.41 33.64 30.36 5.12 5.53 6.58 7.38 7.89 8.13 |
| N1_loam_unit_long_fed_F0 | rec | 8.38 8.13 7.59 6.76 5.68 6.24 96.72 37.44 33.66 30.39 5.12 5.54 6.58 7.39 7.90 8.14 |
| N1_loam_unit_long_fed_F1 | storm | 8.17 7.90 7.36 6.52 5.44 6.70 97.30 38.13 33.93 29.78 5.07 5.34 6.39 7.21 7.74 7.99 |
| N1_loam_unit_long_fed_F1 | rec | 8.18 7.91 7.36 6.52 5.45 6.71 97.35 38.16 33.96 29.80 5.07 5.35 6.40 7.22 7.74 8.00 |
| N1_loam_unit_long_fed_F2 | storm | 8.08 7.81 7.27 6.42 5.34 7.20 96.89 38.58 34.13 29.43 4.99 5.26 6.31 7.14 7.67 7.93 |
| N1_loam_unit_long_fed_F2 | rec | 8.09 7.82 7.27 6.43 5.34 7.20 96.94 38.61 34.16 29.45 4.99 5.26 6.32 7.15 7.68 7.94 |
| N1_loam_unit_long_fed_F3 | storm | 8.04 7.78 7.23 6.38 5.29 7.74 96.28 38.85 34.26 29.23 4.95 5.22 6.28 7.12 7.65 7.90 |
| N1_loam_unit_long_fed_F3 | rec | 8.05 7.78 7.24 6.39 5.30 7.75 96.33 38.88 34.28 29.25 4.95 5.22 6.28 7.12 7.66 7.91 |
| N1_loam_unit_long_fed_G0 | storm | 8.39 8.08 7.52 6.68 5.62 5.75 95.87 38.78 34.09 29.55 5.11 5.47 6.49 7.31 7.83 8.08 |
| N1_loam_unit_long_fed_G0 | rec | 8.39 8.09 7.53 6.68 5.62 5.76 95.92 38.81 34.11 29.57 5.11 5.47 6.50 7.32 7.84 8.09 |
| N1_loam_unit_long_fed_G1 | storm | 8.18 7.90 7.34 6.49 5.42 6.12 97.09 38.86 34.18 29.22 5.03 5.31 6.36 7.18 7.71 7.97 |
| N1_loam_unit_long_fed_G1 | rec | 8.19 7.90 7.35 6.50 5.42 6.13 97.15 38.88 34.21 29.24 5.04 5.32 6.36 7.19 7.72 7.98 |
| N1_loam_unit_long_fed_G2 | storm | 8.09 7.81 7.26 6.41 5.33 6.59 97.10 39.00 34.29 29.09 4.97 5.24 6.30 7.13 7.67 7.92 |
| N1_loam_unit_long_fed_G2 | rec | 8.09 7.82 7.27 6.42 5.33 6.60 97.15 39.02 34.32 29.11 4.97 5.25 6.30 7.14 7.67 7.93 |
| N2_loam_unit_long_unfed_F0 | storm | 9.10 9.01 8.81 8.57 8.50 14.85 67.91 20.83 19.98 19.39 12.07 8.55 8.58 8.82 9.01 9.12 |
| N2_loam_unit_long_unfed_F0 | rec | 9.10 9.01 8.82 8.57 8.51 14.86 67.94 20.84 19.98 19.39 12.07 8.55 8.58 8.82 9.02 9.13 |
| N2_loam_unit_long_unfed_F1 | storm | 8.94 8.84 8.64 8.39 8.36 17.06 66.93 20.73 19.86 19.24 12.45 8.41 8.40 8.64 8.85 8.96 |
| N2_loam_unit_long_unfed_F1 | rec | 8.94 8.85 8.64 8.40 8.37 17.07 66.95 20.74 19.87 19.24 12.45 8.41 8.40 8.65 8.86 8.97 |
| N2_loam_unit_long_unfed_F2 | storm | 8.87 8.77 8.56 8.31 8.30 19.09 65.34 20.75 19.83 19.18 12.44 8.35 8.32 8.57 8.78 8.89 |
| N2_loam_unit_long_unfed_F2 | rec | 8.87 8.77 8.56 8.32 8.30 19.10 65.37 20.76 19.84 19.18 12.44 8.35 8.32 8.57 8.78 8.90 |
| N2_loam_unit_long_unfed_F3 | storm | 8.84 8.73 8.53 8.28 8.27 21.08 63.53 20.77 19.82 19.15 12.44 8.32 8.28 8.53 8.74 8.86 |
| N2_loam_unit_long_unfed_F3 | rec | 8.84 8.74 8.53 8.28 8.27 21.09 63.55 20.78 19.82 19.15 12.44 8.32 8.29 8.54 8.75 8.86 |
| N2_loam_unit_long_unfed_G0 | storm | 9.02 8.91 8.71 8.45 8.49 13.47 69.38 21.15 20.03 19.30 12.29 8.57 8.46 8.71 8.92 9.03 |
| N2_loam_unit_long_unfed_G0 | rec | 9.02 8.92 8.71 8.46 8.50 13.48 69.41 21.16 20.03 19.30 12.29 8.57 8.47 8.72 8.93 9.04 |
| N2_loam_unit_long_unfed_G1 | storm | 8.90 8.80 8.59 8.34 8.33 15.32 68.65 20.94 19.90 19.20 12.40 8.39 8.35 8.60 8.81 8.92 |
| N2_loam_unit_long_unfed_G1 | rec | 8.91 8.80 8.59 8.34 8.33 15.33 68.67 20.95 19.91 19.20 12.40 8.39 8.35 8.60 8.81 8.93 |
| N2_loam_unit_long_unfed_G2 | storm | 8.85 8.75 8.54 8.29 8.28 17.18 67.24 20.85 19.85 19.16 12.41 8.33 8.29 8.54 8.76 8.87 |
| N2_loam_unit_long_unfed_G2 | rec | 8.85 8.75 8.54 8.29 8.28 17.19 67.27 20.86 19.85 19.16 12.41 8.33 8.30 8.55 8.76 8.88 |
| N3_loam_unit0_long_unfed_F0 | storm | 10.25 10.26 10.26 10.26 10.26 10.26 10.27 10.27 10.27 10.27 10.27 10.27 10.27 10.27 10.27 10.27 |
| N3_loam_unit0_long_unfed_F0 | rec | 10.26 10.26 10.27 10.27 10.27 10.27 10.27 10.27 10.28 10.28 10.28 10.28 10.28 10.28 10.28 10.29 |
| N3_loam_unit0_long_unfed_F1 | storm | 10.14 10.14 10.14 10.15 10.15 10.15 10.15 10.15 10.15 10.15 10.15 10.15 10.16 10.16 10.16 10.16 |
| N3_loam_unit0_long_unfed_F1 | rec | 10.14 10.14 10.15 10.15 10.15 10.15 10.16 10.16 10.16 10.16 10.16 10.16 10.16 10.17 10.17 10.17 |
| N3_loam_unit0_long_unfed_F2 | storm | 10.08 10.08 10.09 10.09 10.09 10.09 10.09 10.09 10.10 10.10 10.10 10.10 10.10 10.10 10.10 10.10 |
| N3_loam_unit0_long_unfed_F2 | rec | 10.08 10.09 10.09 10.09 10.10 10.10 10.10 10.10 10.10 10.10 10.11 10.11 10.11 10.11 10.11 10.11 |
| N3_loam_unit0_long_unfed_F3 | storm | 10.05 10.06 10.06 10.06 10.06 10.06 10.07 10.07 10.07 10.07 10.07 10.07 10.07 10.07 10.08 10.08 |
| N3_loam_unit0_long_unfed_F3 | rec | 10.05 10.06 10.06 10.07 10.07 10.07 10.07 10.08 10.08 10.08 10.08 10.08 10.08 10.08 10.09 10.09 |
| N5_clay_unit_long_fed_F0 | storm | 4.18 4.05 3.74 3.24 2.54 2.06 59.44 23.68 22.82 22.31 2.11 2.52 3.21 3.71 4.01 4.15 |
| N5_clay_unit_long_fed_F0 | rec | 4.19 4.05 3.74 3.25 2.55 2.07 59.48 23.70 22.85 22.33 2.11 2.53 3.22 3.71 4.02 4.16 |
| N5_clay_unit_long_fed_F1 | storm | 4.11 3.96 3.64 3.13 2.43 2.07 59.81 24.02 23.06 22.28 2.00 2.41 3.12 3.62 3.94 4.09 |
| N5_clay_unit_long_fed_F1 | rec | 4.12 3.97 3.65 3.14 2.43 2.08 59.84 24.04 23.08 22.30 2.00 2.42 3.12 3.63 3.95 4.10 |
| N5_clay_unit_long_fed_F2 | storm | 4.10 3.94 3.62 3.10 2.39 2.14 59.67 24.16 23.15 22.22 1.95 2.38 3.09 3.60 3.93 4.08 |
| N5_clay_unit_long_fed_F2 | rec | 4.10 3.95 3.62 3.10 2.39 2.15 59.71 24.19 23.17 22.25 1.95 2.38 3.09 3.61 3.93 4.09 |
| N5_clay_unit_long_fed_F3 | storm | 4.09 3.94 3.61 3.09 2.38 2.25 59.49 24.22 23.19 22.18 1.94 2.37 3.08 3.60 3.92 4.08 |
| N5_clay_unit_long_fed_F3 | rec | 4.10 3.94 3.62 3.10 2.38 2.26 59.53 24.25 23.21 22.20 1.94 2.37 3.09 3.61 3.93 4.09 |
| N5_clay_unit_long_fed_G0 | storm | 4.24 4.08 3.76 3.25 2.55 2.02 58.87 24.01 22.97 22.10 2.08 2.53 3.21 3.72 4.04 4.19 |
| N5_clay_unit_long_fed_G0 | rec | 4.25 4.09 3.76 3.25 2.56 2.02 58.91 24.04 22.99 22.13 2.09 2.53 3.22 3.73 4.05 4.20 |
| N5_clay_unit_long_fed_G1 | storm | 4.15 4.00 3.67 3.15 2.44 2.00 59.32 24.19 23.13 22.13 2.07 2.43 3.13 3.64 3.97 4.12 |
| N5_clay_unit_long_fed_G1 | rec | 4.16 4.00 3.67 3.16 2.45 2.00 59.36 24.21 23.15 22.15 2.07 2.43 3.13 3.65 3.97 4.13 |
| N5_clay_unit_long_fed_G2 | storm | 4.12 3.96 3.63 3.11 2.40 2.04 59.49 24.26 23.19 22.13 1.98 2.39 3.10 3.61 3.94 4.09 |
| N5_clay_unit_long_fed_G2 | rec | 4.12 3.96 3.63 3.12 2.40 2.05 59.52 24.28 23.21 22.16 1.99 2.39 3.10 3.62 3.95 4.10 |
| N6_clay_unit_long_unfed_F0 | storm | 4.34 4.23 3.98 3.60 3.10 3.48 48.75 21.82 21.11 20.68 3.55 3.10 3.60 3.98 4.23 4.36 |
| N6_clay_unit_long_unfed_F0 | rec | 4.34 4.23 3.99 3.61 3.10 3.48 48.78 21.84 21.13 20.69 3.56 3.10 3.61 3.99 4.24 4.36 |
| N6_clay_unit_long_unfed_F1 | storm | 4.29 4.17 3.91 3.52 3.01 3.70 49.14 22.02 21.22 20.59 3.43 3.01 3.52 3.91 4.17 4.30 |
| N6_clay_unit_long_unfed_F1 | rec | 4.29 4.17 3.91 3.52 3.01 3.70 49.17 22.03 21.23 20.60 3.44 3.01 3.52 3.92 4.18 4.31 |
| N6_clay_unit_long_unfed_F2 | storm | 4.28 4.15 3.89 3.49 2.98 3.97 48.99 22.10 21.25 20.52 3.38 2.98 3.49 3.89 4.16 4.29 |
| N6_clay_unit_long_unfed_F2 | rec | 4.28 4.15 3.89 3.50 2.98 3.97 49.01 22.12 21.26 20.53 3.38 2.98 3.50 3.90 4.16 4.30 |
| N6_clay_unit_long_unfed_F3 | storm | 4.27 4.15 3.89 3.49 2.97 4.25 48.72 22.14 21.26 20.48 3.36 2.97 3.49 3.89 4.16 4.29 |
| N6_clay_unit_long_unfed_F3 | rec | 4.27 4.15 3.89 3.49 2.97 4.26 48.74 22.15 21.28 20.49 3.36 2.97 3.49 3.89 4.16 4.29 |
| N6_clay_unit_long_unfed_G0 | storm | 4.39 4.26 4.01 3.61 3.11 3.32 48.54 22.11 21.20 20.51 3.47 3.11 3.61 4.01 4.27 4.40 |
| N6_clay_unit_long_unfed_G0 | rec | 4.39 4.27 4.01 3.62 3.12 3.32 48.56 22.12 21.21 20.52 3.47 3.12 3.62 4.01 4.27 4.40 |
| N6_clay_unit_long_unfed_G1 | storm | 4.32 4.19 3.93 3.53 3.02 3.46 48.97 22.17 21.26 20.48 3.56 3.02 3.53 3.93 4.20 4.33 |
| N6_clay_unit_long_unfed_G1 | rec | 4.32 4.19 3.93 3.53 3.02 3.47 48.99 22.19 21.27 20.49 3.56 3.02 3.53 3.94 4.20 4.33 |
| N6_clay_unit_long_unfed_G2 | storm | 4.29 4.16 3.90 3.50 2.98 3.69 49.08 22.18 21.27 20.45 3.43 2.98 3.50 3.90 4.17 4.30 |
| N6_clay_unit_long_unfed_G2 | rec | 4.29 4.16 3.90 3.50 2.99 3.69 49.10 22.20 21.29 20.46 3.43 2.99 3.50 3.91 4.17 4.31 |
| N7_clay_unit0_long_unfed_F0 | storm | 5.77 5.77 5.77 5.77 5.77 5.77 5.77 5.78 5.78 5.78 5.78 5.78 5.78 5.78 5.78 5.78 |
| N7_clay_unit0_long_unfed_F0 | rec | 5.77 5.77 5.78 5.78 5.78 5.78 5.78 5.78 5.78 5.78 5.79 5.79 5.79 5.79 5.79 5.79 |
| N7_clay_unit0_long_unfed_F1 | storm | 5.76 5.76 5.77 5.77 5.77 5.77 5.77 5.77 5.77 5.77 5.77 5.77 5.77 5.77 5.78 5.78 |
| N7_clay_unit0_long_unfed_F1 | rec | 5.76 5.77 5.77 5.77 5.77 5.77 5.78 5.78 5.78 5.78 5.78 5.78 5.78 5.78 5.78 5.79 |
| N7_clay_unit0_long_unfed_F2 | storm | 5.77 5.77 5.77 5.78 5.78 5.78 5.78 5.78 5.78 5.78 5.78 5.78 5.78 5.78 5.78 5.79 |
| N7_clay_unit0_long_unfed_F2 | rec | 5.77 5.78 5.78 5.78 5.78 5.78 5.78 5.79 5.79 5.79 5.79 5.79 5.79 5.79 5.79 5.80 |
| N7_clay_unit0_long_unfed_F3 | storm | 5.77 5.78 5.78 5.78 5.78 5.78 5.78 5.78 5.79 5.79 5.79 5.79 5.79 5.79 5.79 5.79 |
| N7_clay_unit0_long_unfed_F3 | rec | 5.78 5.78 5.78 5.79 5.79 5.79 5.79 5.79 5.79 5.79 5.79 5.80 5.80 5.80 5.80 5.80 |
| N4_loam_unit_two_fed_F1 | s1 | 5.38 5.27 5.03 4.67 4.25 6.28 69.72 17.82 15.82 13.84 4.65 4.14 4.54 4.88 5.09 5.19 |
| N4_loam_unit_two_fed_F1 | gap | 5.39 5.27 5.04 4.68 4.25 6.29 69.77 17.85 15.84 13.86 4.65 4.15 4.55 4.89 5.10 5.20 |
| N4_loam_unit_two_fed_F1 | s2 | 8.62 8.39 7.93 7.23 6.38 9.09 113.13 34.77 31.27 27.83 6.80 6.26 7.07 7.75 8.19 8.41 |
| N4_loam_unit_two_fed_F1 | rec | 8.63 8.40 7.93 7.23 6.38 9.10 113.18 34.80 31.30 27.85 6.80 6.26 7.07 7.76 8.20 8.42 |
| N4_loam_unit_two_fed_F2 | s1 | 5.30 5.18 4.95 4.59 4.15 6.78 69.16 18.13 15.98 13.72 4.57 4.06 4.47 4.82 5.04 5.13 |
| N4_loam_unit_two_fed_F2 | gap | 5.31 5.19 4.96 4.59 4.16 6.79 69.22 18.15 16.00 13.73 4.58 4.07 4.48 4.83 5.05 5.15 |
| N4_loam_unit_two_fed_F2 | s2 | 8.53 8.30 7.84 7.13 6.27 9.88 112.40 35.18 31.47 27.55 6.72 6.17 6.99 7.68 8.13 8.35 |
| N4_loam_unit_two_fed_F2 | rec | 8.54 8.31 7.84 7.13 6.28 9.89 112.45 35.21 31.49 27.57 6.73 6.18 7.00 7.69 8.14 8.36 |
| N4_loam_unit_two_fed_F3 | s1 | 5.26 5.15 4.92 4.55 4.11 7.32 68.51 18.31 16.08 13.64 4.53 4.03 4.44 4.79 5.01 5.11 |
| N4_loam_unit_two_fed_F3 | gap | 5.27 5.16 4.92 4.56 4.11 7.33 68.56 18.34 16.10 13.66 4.54 4.04 4.45 4.80 5.02 5.12 |
| N4_loam_unit_two_fed_F3 | s2 | 8.49 8.26 7.80 7.09 6.23 10.70 111.46 35.43 31.59 27.40 6.69 6.14 6.96 7.66 8.11 8.32 |
| N4_loam_unit_two_fed_F3 | rec | 8.50 8.27 7.80 7.09 6.23 10.71 111.51 35.46 31.61 27.42 6.69 6.14 6.97 7.66 8.12 8.33 |
| N8_clay_unit_two_fed_F1 | s1 | 2.64 2.57 2.42 2.16 1.79 1.85 47.95 13.23 12.50 11.84 1.78 1.78 2.14 2.40 2.55 2.62 |
| N8_clay_unit_two_fed_F1 | gap | 2.65 2.58 2.42 2.16 1.80 1.86 47.98 13.25 12.52 11.86 1.78 1.79 2.15 2.40 2.56 2.63 |
| N8_clay_unit_two_fed_F1 | s2 | 4.24 4.10 3.81 3.35 2.71 2.70 74.65 23.39 22.54 21.86 2.60 2.70 3.33 3.79 4.08 4.22 |
| N8_clay_unit_two_fed_F1 | rec | 4.24 4.11 3.82 3.35 2.72 2.70 74.68 23.42 22.56 21.88 2.60 2.70 3.33 3.80 4.09 4.22 |
| N8_clay_unit_two_fed_F2 | s1 | 2.63 2.55 2.40 2.13 1.76 1.93 47.74 13.33 12.56 11.80 1.73 1.75 2.12 2.38 2.54 2.61 |
| N8_clay_unit_two_fed_F2 | gap | 2.63 2.56 2.40 2.14 1.77 1.93 47.78 13.35 12.58 11.82 1.74 1.76 2.12 2.39 2.54 2.62 |
| N8_clay_unit_two_fed_F2 | s2 | 4.22 4.08 3.79 3.32 2.68 2.83 74.50 23.52 22.62 21.81 2.55 2.67 3.31 3.77 4.07 4.21 |
| N8_clay_unit_two_fed_F2 | rec | 4.23 4.09 3.79 3.32 2.68 2.84 74.54 23.55 22.65 21.83 2.55 2.67 3.31 3.78 4.07 4.22 |
| N8_clay_unit_two_fed_F3 | s1 | 2.63 2.55 2.39 2.12 1.75 2.03 47.54 13.37 12.58 11.76 1.72 1.74 2.11 2.38 2.54 2.61 |
| N8_clay_unit_two_fed_F3 | gap | 2.63 2.55 2.39 2.13 1.76 2.04 47.58 13.40 12.61 11.78 1.72 1.75 2.12 2.38 2.54 2.62 |
| N8_clay_unit_two_fed_F3 | s2 | 4.22 4.08 3.78 3.31 2.67 3.00 74.28 23.58 22.66 21.77 2.53 2.66 3.30 3.77 4.07 4.21 |
| N8_clay_unit_two_fed_F3 | rec | 4.22 4.08 3.79 3.31 2.67 3.00 74.32 23.60 22.68 21.80 2.53 2.66 3.30 3.78 4.07 4.22 |
