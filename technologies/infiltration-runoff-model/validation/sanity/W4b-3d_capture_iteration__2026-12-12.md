# W4b-3d — M47's capture iteration at A3's full drywell, archive first: the record

**Date:** 2026-12-12 (attempt 1 ran on 2026-12-11, attempt 2 on 2026-12-11/12). **Prereg:**
`docs/plans/2026-12-10-W4b-3d-capture-iteration-prereg.md` (draft `c2c1f33`; amended §11 `29e2d31` and §12 `72d2140` on two Codex prereg
reviews; build readings §13 `e76809f`; deviation §14-1 `37b2295`, `5df9133`). **Build (tests first; two test corrections after the code,
§13):** W4b-3c's carry-forward (j)–(o) tests `6a7da95`, fixtures `9660217`, `e29113b`, code `97f8fc2`; M52 tests `5039a40`, `d003c03`,
code `d9d1e40`; the driver `parflow/cases/w4b3d.py` tests `9500eb7`, code `fa3d192`; the §14-1 guard tests `9d9984d`, code `56d4a07`.
**Archives:** attempt 2 `~/parflow-runs/w4b3d_a2/` (every reading below); attempt 1 `~/parflow-runs/w4b3d/` (the dry check and a failed
B, §8). **Source, read only and sealed:** W4b-3b's attempt 3, `~/parflow-runs/w4b3b_a3/` (210,380 files); the dry check also read W4b-3c's
attempt 2, `~/parflow-runs/w4b3c_a2/`.

**The records (attempt 2):** D `79a9635b...`; B `09395d76...`; A `25b735e9...`; Bq `4a08fe8f...`; R `2ce96d3f...`; each replay's record and
directory sealed (`W4b3d_seal_<run>.json`). **Stage A note:** `validation/sanity/W4b-3d_stageA__2026-12-12.md` (`1115bc2`). **Power:** B,
every replay and every stage record hold AC; every launch ran behind the `pmset` gate.

## 0. The result

- **The capture gap decreases at A3's flagged quarters; eight evaluations are too few.** At 6 of the 7 flagged quarters the capture
  residual E = max |A − T| falls by a factor of 0.41–0.97 at each of the last three evaluations (one quarter, 111, rises once: 1.12); the
  heads are converged. A gap segment is a channel segment (0–4) whose sump cell's pond rate exceeds the evaluated cap at both M49 pieces
  in 5 quarters and at one of the two in the other 2; the drywell and the network are full at every terminal evaluation. The controls
  (C1, C2) are pond-active in 69 of 73 attempts (no demand 3, mixed 1).
- **A larger budget converges every replayed quarter; the relaxed delivery does not.** Replayed from their archived starts (B0
  reproduces each quarter bit for bit), BM (max_iter 32) commits unflagged on all three lineages, at evaluations 9 (root 102), 10 (108)
  and 31 of 32 (114). BR (M52, ω = 0.5) stays flagged on all three; its E at the eighth evaluation is 1.5–1.7e-6 m³, against B0's 2.1e-7,
  2.7e-7 and 1.4e-6. **Reading per lineage: "budget" (3 of 3)**, every arm valid.
- **Predictions:** P1 hit, P2 hit, P3 hit, P4 hit. P4's hit does not confirm its stated basis (§9).
- **Root 114's success is marginal:** from its 15th evaluation E decreases by about 4 % per evaluation (2.0e-7 to 9.8e-8 m³ over 16
  evaluations) and reaches the tolerance at the 31st of 32.

## 1. What ran

**Attempt 2** (`~/parflow-runs/w4b3d_a2/`, all on AC): the dry check (stage D) passed; B at `56d4a07` (2026-12-11 ~18:30 to 2026-12-12
~00:45) passed; stage A (14 s) wrote its record and its note was committed; stage B ran B0, BR and BM on roots 102, 108 and 114 (15–87 s
each; 466 s of the 3,600 s allowance); R scored the predictions.

**Attempt 1** (`~/parflow-runs/w4b3d/`, 2026-12-11): the dry check passed; B failed on the manifest's executable check (§8). Nothing
else ran.

## 2. The dry check (§11-6, §12-5)

Before B, archive only: W4b-3c attempt 2's `B0_A3_102` replay, through its first-quarter view (chunk 0, 8 evaluations, checkpoints
`c0001` and `c0002`, its 16 owned launches), against the source's quarter 104 (`c0097` to `c0098`, restore offset 16). Its inputs were
sealed first; W4b-3c's gate record for the containing replay passed; the 16 launches are owned; the quarter gate passes on every object
(ordinals, records, series, the row, the pieces, the M49 entry, the natives, the end state with the two pending queue entries
[first child's second quarter, root's second child] validated by the recursive split, two boundaries, one commit, the join). Its output
was sealed; B verified both seals before and after the suites.

## 3. Stage A

**Gates:** the populations reproduce the frozen ids (F 14, C1 99, 100, 101, 107, 113, C2 20 roots and 68 attempts, 7 quarters); the
streams' segment order is the constructions'; G-A passes on all 8 A3 groups and all 20 A2 lineages.

**The seven flagged quarters** (8 evaluations each):

| quarter | gap seg | E, last four (m³) | E ratios | E_last / E_last−3 | fixed-component ratios | gap label | cap pairs | cap label |
|---|---|---|---|---|---|---|---|---|
| 104 | 0 | 2.69e-6, 1.15e-6, 5.05e-7, 2.08e-7 | 0.428, 0.440, 0.412 | 0.077 | −0.428, −0.440, −0.412 | uniform observed decrease | 1 cap-active, 1 pond-active | mixed |
| 105 | 2 | 8.28e-7, 6.25e-7, 3.60e-7, 2.54e-7 | 0.755, 0.576, 0.704 | 0.306 | 0.794, 0.576, 0.704 | uniform observed decrease | 2 cap-active | cap-active |
| 110 | 1 | 3.16e-6, 1.43e-6, 6.06e-7, 2.71e-7 | 0.454, 0.423, 0.447 | 0.086 | −0.613, −0.300, −0.630 | uniform observed decrease | 1 cap-active, 1 pond-active | mixed |
| 111 | 4 | 2.41e-6, 1.86e-6, 2.08e-6, 1.93e-6 | 0.769, 1.122, 0.925 | 0.798 | 0.769, 1.122, 0.925 | mixed or nondecreasing | 2 cap-active | cap-active |
| 116 | 3 | 7.69e-6, 4.08e-6, 2.42e-6, 1.41e-6 | 0.531, 0.594, 0.583 | 0.184 | −0.585, −0.348, −0.994 | uniform observed decrease | 2 cap-active | cap-active |
| 117 | 3 | 7.25e-6, 5.42e-6, 2.52e-6, 2.44e-6 | 0.747, 0.465, 0.968 | 0.336 | −16.1, 0.352, 1.277 | uniform observed decrease | 2 cap-active | cap-active |
| 119 | 4 | 6.91e-6, 3.74e-6, 2.21e-6, 1.58e-6 | 0.542, 0.591, 0.716 | 0.229 | −1.72, 0.063, 6.74 | uniform observed decrease | 2 cap-active | cap-active |

Each gap segment has one sump cell (2 cell–piece pairs); every pair has full acceptance. Two segments' targets are clipped (T = 0) at
every quarter's terminal evaluation. The first evaluation's maximiser of E is segment 12, 14 or 18 in six quarters (3 in 119); it stays
on the gap segment for the last three to five evaluations in 104, 105 and 111 and alternates between two segments to the end in 110,
116, 117 and 119. The fixed component's ratios equal the E ratios in size in 104 (negative: its gap changes sign each evaluation) and 111,
and in two of three transitions in 105; in 110 and 116 they are negative and differ in size; in 117 and 119 they swing in sign and size
while E decreases. At every terminal evaluation the drywell (segment 20) is full (fill 1.0) and `network_full` is true.

**The controls.** C1 (A3's five unrefined depth-0 commits in [0.29, 0.3148] d): all "capture-converged" in 5–7 evaluations; cap labels
pond-active (4), mixed (1). C2 (A2's 68 refined-lineage attempts): 67 "capture-converged", 1 "mixed or nondecreasing"; cap labels
pond-active (65), no demand (3); none flagged. F's 14 attempts: 11 "uniform observed decrease", 3 "mixed or nondecreasing"; 11 cap-active,
3 mixed.

**Also in stage A's record (§11-8, §12-6), not read here:** per evaluation of F the state inventory, the ponds, the switches (contact,
contact_dry, wet, U), the drywell's head mask and its complement, the branch, the head and capture trajectories; the family and
component marks for every attempt; the host censuses of F, C1 and C2; M40's refine columns per committed chunk. The predictor's cap is not
rebuilt (§13).

## 4. Stage B

Each arm replays the lineage's first flagged quarter (104, 110, 116) from the root's projected start checkpoint, under G3-flag, in a
fresh directory. E and r per evaluation:

| run | evaluations | E, first → eighth (m³) | E at the end (m³) | terminal r | status | validity |
|---|---|---|---|---|---|---|
| B0 102 | 8 | 8.9e-5 → 2.1e-7 | 2.1e-7 | 0.06 | flagged (R 2.08) | quarter gate passes |
| BR 102 | 8 | 8.9e-5 → 1.7e-6 | 1.7e-6 | 0.09 | flagged (R 17.0) | first evaluation = B0's |
| BM 102 | 9 | 8.9e-5 → 2.1e-7 | 9.1e-8 | 0.03 | success (R 0.905) | first eight = B0's |
| B0 108 | 8 | 8.9e-5 → 2.7e-7 | 2.7e-7 | 0.09 | flagged (R 2.71) | quarter gate passes |
| BR 108 | 8 | 8.9e-5 → 1.7e-6 | 1.7e-6 | 0.08 | flagged (R 17.1) | first evaluation = B0's |
| BM 108 | 10 | 8.9e-5 → 2.7e-7 | 5.1e-8 | 0.06 | success (R 0.508) | first eight = B0's |
| B0 114 | 8 | 8.9e-5 → 1.4e-6 | 1.4e-6 | 0.26 | flagged (R 14.1) | quarter gate passes |
| BR 114 | 8 | 8.9e-5 → 1.5e-6 | 1.5e-6 | 0.07 | flagged (R 15.5) | first evaluation = B0's |
| BM 114 | 31 | 8.9e-5 → 1.4e-6 | 9.8e-8 | 0.01 | success (R 0.982) | first eight = B0's |

- **B0** reproduces each archived quarter on every compared object (its terminal R equals the quarter's: 2.08, 2.71, 14.1).
- **BM** equals B0 for eight evaluations (the registered prefix identity, with the eighth's continuation as the expected difference) and
  then continues: 102 and 108 reach the tolerance one and two evaluations later at the ratio B0 had (about 0.42); 114 drops to 5.8e-7 at
  the ninth, then oscillates between 2.0e-7 and 5.9e-7 for five evaluations and decreases by about 4 % per evaluation from the 15th to the
  31st.
- **BR** equals B0 at its first evaluation; then it halves E at each of the first four transitions (ratio 0.501–0.503 on all three
  lineages) and slows to 0.55–0.74 for the last three. Its terminal gap segment moves to 12 (102) and 13 (108, 114), against B0's 0, 1 and
  3; all are channel segments. Its head residual is lower than B0's from the third evaluation (r 2.1–2.3 against 3.7–4.9).

## 5. The predictions

| | prediction | inputs | score |
|---|---|---|---|
| P1 | ≥ 5 of 7 quarters "uniform observed decrease" | 6 uniform, 1 mixed | **hit** |
| P2 | ≥ 5 of 7 quarters "cap-active" | 5 cap-active, 2 mixed | **hit** |
| P3 | BM succeeds on all three lineages | 3 valid successes | **hit** |
| P4 | BR succeeds on none | 3 valid, flagged | **hit** |

## 6. The build

As §13 of the prereg: tests first, with two test corrections after the code (M52-2b's precondition; D1e's floating-point tie). Before
B, on the archive, I ran stage A's computation for crashes and printed only its key names and structural gates (§13). M52's legacy
branch (ω absent or 1) is bit for bit M47 on the pad and RC chains (every committed series, record and chunk-start state).

## 7. The cost

Stage B used 466 s; BM 114's 31 evaluations took 87 s against 18–23 s for an eight-evaluation quarter.

## 8. Deviations and my errors

- **§14-1 (attempt 1): my launch error.** I launched B without `PARFLOW_DIR`; the manifest's executable check failed after the suites
  (2.8 h) and three native ParFlow tests skipped. B's gate caught it. Arik's call "Guard + fresh attempt": a guard (tests first) makes B
  refuse before the suites without the executable; attempt 2 ran in a fresh archive.
- **Test corrections after the code** (§13): M52-2b's precondition; D1e's tie. **Draft errors corrected before the test commit:** two.
- **My errors in drafting the stage A note,** caught before its commit: a count (six quarters, not five) and a claim that the maximiser
  settled in every quarter (it alternates in four).
- **My exposure while building** (§13): one printed M49 entry of quarter 104's retained evaluation, before stage A.

## 9. What this does not establish

- **A fix for A3.** One quarter per lineage, from its archived start. BM's success names a candidate (a larger capture budget under M47)
  for a later registration; it does not show that A3 runs to its end, passes W4b-3's screen, or keeps A0's identity with max_iter 32. The
  quarters after the first in each lineage (105, 111, 117, 119) were not replayed; 111 is the one quarter whose E does not decrease
  uniformly.
- **That 32 is enough.** Root 114 converges at its 31st evaluation after a near-stagnant tail; a quarter with a slower tail, or a later
  chunk, could exceed 32.
- **P4's basis.** P4 reasoned from a scalar ratio λ in (0, 1), for which ω = 0.5 slows the decrease. The archived fixed-component ratios
  are negative in 104, 110 and 116 (−0.30 to −0.99), where the same heuristic (1 − ω + ωλ) gives a faster decrease. BR's observed ratios
  (0.50, then 0.55–0.74) and its moved gap segment do not follow that heuristic. The prediction hit; its reasoning is not confirmed (§12-0).
- **A cause.** The cap label is an association: the gap segments' sump cells are cap-active while the network is full, and the
  converging controls are pond-active. This package does not show that the cap's dependence on the network's room sets the iteration's
  ratio, nor why E starts at 8.9e-5 m³ in every replay.
- **P1's independence.** P1 is a secondary archive check informed by W4b-3c's summaries of the same tails (§11-0, §12-0).
- **L1 only**, this construction (rc_clay_dry), these initial states and forcing.

## 10. Next

Codex's landed review, its integration, then Arik's call. The open lines: (1) a registered capture budget for G3 under M47 (max_iter 32,
or a capture-only continuation while r ≤ 1), tested on a full A3 run with A0's identity and W4b-3's screen; (2) the slow tail at root 114
(E near 1e-7 m³ at a ratio of about 0.96) before any budget is fixed; (3) why the first delivery's gap is 8.9e-5 m³ in every replay (the
plan against the capture at a full network).
