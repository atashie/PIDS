# The single-unit mesh and stall test: record (2026-12-18)

**Registration:** `docs/plans/2026-12-18-single-unit-mesh-and-stall-registration.md` (4d34358).
- **Build:** §9, accepted by the reviewer with four conditions and one changed choice (0e243d9); §9.13, part S's outcome
  and the reviewer's amendment to part M (283038e); §9.14, the reviewer's addition after the K2 stall (be7e1a2, 30f2af8).
- **Code after §9:** the reviewer's combinations K1, K2 (74b3e39); a table setting on all nine fills of the strip
  (3e6fa29); K2e (0751a9d); part M's runs in their own folder after a tooling failure (ea2ea69; §6).
- **Runs:** part S in `~/parflow-runs/unitmesh/`, part M in `~/parflow-runs/unitmesh/M/`; one at a time, on mains power,
  each capped and each on a clean tree (137 read runs at seven commits; every `manifest.json` has an empty dirty list).
  The wall times are in `ledger.jsonl`: part S 3,820 s of its 3 h, part M 9,241 s; the package 13,061 s of its 16 h.
- **Earlier archives** (`~/parflow-runs/unitcell/`, `unitcascade/`) were read and not changed.
- **Reading code, committed with this record** (`parflow/cases/`): `unitmesh_marks.py` (the reading rules, 8 tests in
  `test_unitmesh_marks.py`), `unitmesh_record.py` and `unitmesh_tables.py` (part M), `unitmesh_s2.py`, `unitmesh_s3.py`,
  `unitmesh_s4.py`, `unitmesh_k2e.py` (part S). Their outputs are in the run folders (§7).
- Built, run and read by the executing session. The reviewer gates.

## 1. Outcome

- **Part T.** The 1 h cap now kills ParFlow; two earlier runs had outlived it. The repeat-unit record carries the dated
  correction (its §9), including the misspelt Krylov restart key, which every earlier deck in the repository shares.
- **Part S: the clay stalls, described; one setting accepted.**
  - One clay unit stalls where the strips did: UNIT in the dry period after rain, UNIT-0 in the storm. Restarts (B1) rescue
    nothing.
  - **What the stalls look like** (no cause claimed): the line search fails (codes 3 and 7) a few Newton iterations in,
    with the max norm often within a factor of 2 to 7 of the 1e-8 tolerance, while cells cross saturation. No pond comes
    or goes, and in S1 no solve reaches the iteration limit or fails in the Krylov solve.
  - **No candidate alone is accepted.** Only candidate 8 (MaxConvergenceFailures 6) completes all four cases; it stalls at
    tolerance 1e-9 (S4 (c)).
  - **K2 = candidate 8 + the 40,000-point relative-permeability table is accepted** (§9.13). It passes S4 (a) to (d),
    including the nine-unit clay long strip on rung 0, and its table check (80,000 points) agrees on all nine runs.
    With the table, failed solves fall from 16–25 % to 2.5–13 %, the solves needed fall 1.7 to 7 times, and the smallest
    step grows 4 to 18 times: evidence, not proof, that the relative-permeability derivative at saturation takes part in
    the stalls.
  - **K2's limit:** it stalls at the storm's start on the finest fed levels it met (loam at (8, 8), clay at (4, 4)). At
    loam (8, 8), B1 completes.
- **Part M (loam long, UNIT fed, the diagonal (1, 1) to (8, 8); (8, 8) under B1, §9.14):**
  - **Settled at the registered mesh (1, 1) by §4's rule:** C + I, the outflow, and the largest fill water (the fill fills
    on every level). C + I is inside the 2 % mark from (1, 1), but it still falls on every level: 284.81, 283.56, 282.33,
    281.50 L/m (differences −1.25, −1.23, −0.83; 1.2 % over the four levels).
  - **Inside the mark by estimate at (8, 8), not before:** channel intake C, gross outward X and net X. They converge at
    first order (p 1.01 to 1.11). The estimates at the event's end: C 191.9 ± 0.1, gross X out 203.1 ± 0.5, net X
    186.4 ± 0.02 L/m. The registered mesh is 8.4 % (C), 9.6 % (gross X out) and 9.6 % (net X) below them.
  - **Not established:** soil infiltration I. It falls at a near-first order (p 0.83, 0.90); the estimate is 88.3 ± 0.7
    L/m, and (8, 8) is still 3.3 L/m above it (the mark is 1.8). The registered mesh is 23 % above it.
  - **Not established:** the time at which the fill first holds 95 % of the nominal store (0.139, 0.132, 0.126, 0.122 d;
    estimate 0.111 ± 0.011 d).
  - The largest base head ψ_b is D − dz/2 on every level, the registration's hypothesis; its estimate is D = 0.3125 m.
  - The numerical floor is at most 0.03 L/m on every quantity, far under a quarter of the mark: the fine levels are not
    step- or tolerance-dependent.
- **Fed, the split moves far more than the total.** Refining the mesh moves water from I to C (and X), by 16 L/m in C and
  21 L/m in I between (1, 1) and the estimate, while C + I moves 3 L/m, inside the mark. Depth refinement alone moves C up
  (+20 L/m at (1, 8)); across refinement alone moves it down (−30 L/m at (8, 1)). The two interact; neither series
  partitions the diagonal's change.
- **The first-order behaviour is shown along the diagonal only.** The across-only series does not converge in C or I on
  these levels (C differences −6.5, −13.3, −10.0 L/m; they do not shrink). No other refinement path is shown to lead to the
  same limit.
- **Unfed, and without a channel, the outflow is not mesh-converged.** The outflow is the design quantity.
  - UNIT unfed: the outflow rises 48.7, 52.1, 54.4, 55.8 L/m (+14.5 % from (1, 1) to (8, 8)) and is not established
    (estimate 57.7 ± 2.3 L/m); C + I falls 2.8 %; C is not established.
  - UNIT-0 along the depth series: I falls 135.2, 128.7, 125.0, 123.0 L/m (−9.0 %) and the outflow rises 119.8, 128.4,
    133.3, 136.0 L/m (+13.6 %), still moving at (1, 8).
  - So the registered mesh's plain infiltration, with no channel at all, is not mesh-converged in loam, and the fed case's
    stable total does not carry over to an unfed unit.
- **Thin top layers** (the graded deck, the registered mesh with the top 0.0625 m in four layers) give the (1, 8) mesh's C
  to 0.01 L/m and its X within 1.8 L/m (inside the mark), at a seventh of its cost, but not its I (7.8 L/m more).
  Against the diagonal's finest level, C is 5.7 L/m above, outside the mark.
- **Two-storm:** numbers per level, stable across the three levels: the Q2a gap is 7.2–7.3 % of the full store (above 5 %:
  the fill's storage needs a second state), and the Q3a rates at equal ψ_b differ 36–43 % (a law in ψ_b alone is ruled
  out). §4 gives these readings no "settled" status of their own. Clay: see §4.9.
- **What this means for a design tool:** with run-on, the registered mesh gives the unit's total intake inside the 2 %
  mark, and its split between the channel and the soil is not converged. Along the diagonal the split converges at first
  order with the cell size; for C and X a cell of 7.8 mm is inside 2 %, and for I not even that. Without run-on, and with
  no channel at all, the outflow rises by 14.5 % (UNIT unfed) and 13.6 % (UNIT-0) from the registered mesh to the finest
  level and is still moving, so in loam the outflow itself, the design quantity, is not mesh-converged at the registered
  mesh. All of this is the limit of ParFlow's discrete equations on this unit (§5), not the truth.

## 2. Part T: the cap

The fix, its proof and the audit are in §9.1 of the registration. The dated correction to the repeat-unit record (its §9,
0e243d9) gives the two runs that outlived the cap, the 19 runs that shared the machine with them, the misspelt Krylov
restart key and the quarter-size storm as found data; one line in the unit-cascade record points to it. Every run of this
test was capped by the new kill. Three runs reached their cap: the two cap proofs in smoke and
`unit_loam_long_unfed_l8x8_K2`. After each, no `parflow` process was left on the machine.

## 3. Part S: the clay stalls

As sent to the reviewer before the combinations ran; its outcome ("no setting is accepted") was
superseded by the additions at its end, which the reviewer asked to be added as written. All runs at (1, 1), clay, in
`~/parflow-runs/unitmesh/` (logs `s1.log`, `s3.log`, `s4bc.log`; ledger `ledger.jsonl`).
Part S used 831 s of its 3 h. Code at 0e243d9; every read run on a clean tree. No tooling failure.

### Outcome as reported (superseded by the additions below)

**No setting is accepted.** Candidate 8 (MaxConvergenceFailures 6, MinStep / 8) is the only one that completes all four
S1 cases on rung 0 (S4 (a)), and it passes S4 (b). It fails S4 (c): at tolerance 1e-9 it stalls on all three rungs. No
other candidate passed (a), so the list is exhausted. S4 (d) was not run. Part M therefore uses **B1**, and row 9 (clay)
is not run.

### S1: all eight runs stall (B0 and B1)

| Case | B0 | B1 |
|---|---|---|
| UNIT clay long unfed | stalled, recession, all 3 rungs (0.05–0.10 d after rain-off) | stalled, recession (0.05–0.12 d) |
| UNIT clay long fed | stalled, recession (0.05–0.11 d) | stalled, recession (0.07–0.09 d) |
| UNIT-0 clay long unfed | stalled, storm (0.16–0.21 d) | identical to B0 |
| UNIT clay two-storm fed | rung 0 in storm 2, rung 1 in the gap, rung 2 in the recession | identical to B0 |

- The single unit stalls where the strips stalled: UNIT in the dry period after rain, UNIT-0 during the storm.
- B0 and B1 are identical wherever no linear solve used up its Krylov cycle. Restarts changed only the cases where one
  did, and nothing was rescued.

### S2: description of the stalls (no cause claimed)

From S1's 24 rung stalls (KINSOL at NormalVerbosity) and the 27 rung stalls of the nine stalled strips in
`~/parflow-runs/unitcell/` (L2 norm only). The state is that of the last accepted step, not ParFlow's dump of the failed
iterate.

| Sign looked for | S1 (24 rung stalls) | Archived strips (27) |
|---|---|---|
| Return paths of all failed solves | 375 line search failed (code 3), 9 beta-condition (7); **no iteration limit (4), no Krylov failure (8)** | 724 code 3, 88 code 7, 10 code 4 (all at 200 iterations), 6 code 8 |
| The linear solve: final attempts with `Lin. Conv. Fails` > 0 | 3 of 24 | 15 of 27 |
| Cells crossing saturation between the last two accepted steps | **23 of 24** (UNIT in the recession: mostly desaturating, up to 24 cells; UNIT-0 and storm 2: 3–7 saturating) | 25 of 27 |
| Cells within 1 cm of saturation at the last accepted step | 29–174 of 768 | hundreds to thousands |
| A pond appearing or vanishing between the last two accepted steps | 0 of 24 (UNIT recession stalls have no pond at all; UNIT-0 storm stalls have all 16 surface cells ponded) | 1 of 27 (quarter size, rung 0: 7 ponds) |
| The iteration limit | 0 | 6 rungs (10 solves, all at 200 iterations) *(corrected: the report as sent said 4)* |

- **A typical failed attempt:** 3 to 5 Newton iterations, then the line search gives up after about 40 backtracks
  (code 3). The max norm it stops at is 1.1e-8 to 4.7e-6 (median 1.5e-7, 72 final attempts), often within a factor of 2
  to 7 of the 1e-8 tolerance. Each stall is three such failures in a row at dt, dt/2 and dt/4.
- So the signs present are the line search failing near the tolerance while cells cross saturation. The signs absent in
  S1 are the iteration limit, Krylov failures and a pond coming or going. This is a description: the failed iterate is
  not in the files, and no cause is claimed.

### S3 and S4 (a): every candidate, rung 0, 3 min each (event time reached; * = helped against B1)

| Setting | unit_clay_long_unfed | unit_clay_long_fed | unit0_clay_long_unfed | unit_clay_two_fed | S4 (a) |
|---|---|---|---|---|---|
| B1 | stalled 0.7213 d (rec) | stalled 0.6676 d (rec) | stalled 0.2085 d (storm) | stalled 0.5065 d (s2) | – |
| C1 | stalled 0.7213 d (rec) | stalled 0.6676 d (rec) | stalled 0.2085 d (storm) | stalled 0.5065 d (s2) | – |
| C2 | stalled 0.6953 d (rec) | stalled 0.6467 d (rec) | stalled 0.2085 d (storm) | stalled 0.5065 d (s2) | – |
| C3 | stalled 0.6671 d (rec) | stalled 0.6486 d (rec) | stalled 0.1646 d (storm) | stalled 0.5189 d (s2) * | – |
| C4 | stalled 0.1523 d (storm) | stalled 0.6392 d (rec) | completed 0.9000 d, bal 0.0049 % * | stalled 0.5158 d (s2) * | – |
| C5 | stalled 0.7049 d (rec) | stalled 0.6704 d (rec) * | stalled 0.2130 d (storm) * | stalled 0.5086 d (s2) * | – |
| C6 | stalled 0.7065 d (rec) | stalled 0.6673 d (rec) | completed 0.9000 d, bal 0.0046 % * | stalled 0.8292 d (rec) * | – |
| C7 | stalled 0.1525 d (storm) | stalled 0.6963 d (rec) * | stalled 0.2074 d (storm) | stalled 0.3932 d (gap) | – |
| C8 | completed 0.9000 d, bal 0.0035 % * | completed 0.9000 d, bal 0.0043 % * | completed 0.9000 d, bal 0.0032 % * | completed 1.1000 d, bal 0.0120 % * | pass |
| C9 | stalled 0.7207 d (rec) | stalled 0.6677 d (rec) * | stalled 0.4988 d (storm) * | stalled 0.3639 d (gap) | – |
| C10 | stalled 0.1428 d (storm) | stalled 0.0997 d (storm) | stalled 0.2096 d (storm) * | stalled 0.0997 d (s1) | – |
| C11 | stalled 0.0002 d (storm) | stalled 0.0002 d (storm) | stalled 0.0000 d (storm) | stalled 0.0002 d (s1) | – |
| C12 | completed 0.9000 d, bal 0.0001 % * | stalled 0.0030 d (storm) | stalled 0.0304 d (storm) | stalled 0.0030 d (s1) | – |
| C13 | stalled 0.7099 d (rec) | not run | stalled 0.2085 d (storm) | not run | – |
| C14 | stalled 0.6415 d (rec) | stalled 0.6000 d (rec) | stalled 0.2543 d (storm) * | stalled 0.3939 d (gap) | – |

- Candidate 1 is identical to B1: no solve reached the iteration limit.
- Candidates 10 (finite differences) and 11 (InexactNewton) fail early in the storm on every case (11 at the first steps).
- Candidate 12 (20,000-point table) completes UNIT clay long unfed but stalls in the first 0.03 d of storm on the other
  three, as it did in the loam smoke run. It did not pass (a), so C12d and C12e were not run.
- Candidates 4 and 6 complete UNIT-0; 6 carries the two-storm case to 0.83 d.
- Diagnostics: 13 (OverlandKinematic) helps neither unfed case; 14 (specific storage 1e-4) carries UNIT-0 later
  (0.25 d) and the others earlier.
- **Candidate 8 passes (a)** inside the gates (balance ≤ 0.012 %, run-on gap ≤ 8e-5 L/m). It does so by allowing up to
  5 failed solves in a row per step. Its steps fall to 1.9e-6 d in the recessions, within a factor of 1.6 of ParFlow's
  floor of 1.2e-6 d (`TIME_EPSILON` = 10 FLT_EPSILON, `solver_richards.c` 3019). About 27 % of its recession solves
  fail (1,279 of 4,728 in the two-storm recession).

### S4 for candidate 8

- **(b) passes, with zero difference:** loam long UNIT fed at (1, 1) and (2, 2), and clay short UNIT unfed, give the
  same C, I, gross X out, net X, outflow and S_f as B0 to 0.0000 L/m. On runs that complete without it, the setting
  changes nothing.
- **(c) fails.** At half the largest step clay long UNIT fed completes and moves no quantity by more than 0.08 L/m
  (mark 2 % or 0.5 L/m; S_f series 0.06 L/m). At tolerance 1e-9 it stalls on all three rungs in the recession (0.104 d
  after rain-off). The final attempts there end at max norm 1.4–3.4e-9 against 1e-9. On rung 2 ParFlow aborted because
  the halved step fell below its floor ("Time increment is too small; solver has failed").
- **(d) not run**, because (c) failed and no later candidate passed (a).

### Questions to the reviewer (as sent; the answers are the additions below)

1. **Combinations.** §6 rule 2 allows up to two, named first. Helped: 3, 4, 5, 6, 7, 8, 9, 10, 12 and 14. Any
   combination would have to pass (c) at 1e-9, where C8 already runs into ParFlow's time floor. My recommendation:
   none. If you want one for evidence on the cause, the natural one is C8 + C6 (more failures allowed and a smaller
   largest step). It costs about 15 min, within part S's remaining 2.7 h.
2. **S4 (d) for C8 as information only** (1 h cap). It cannot change the outcome. My recommendation: not run.
3. **Part M with B1** (the registration's rule when no setting is accepted), the same on every level; row 9 not run.
   M starts when you say so.

### Added: the combinations and the information run (reviewer's decisions, 2026-12-18)

The reviewer named two combinations as evidence on the cause (§6 rule 2): K1 = C8 + C4 + C6 and K2 = C8 + C12d. Code
74b3e39 (with a test and smoke runs), then 3e6fa29 (a table setting reaches all nine fills of the strip; found before
S4 (d) ran with a table). Part S has now used 2,885 s of its 3 h.

### S4 (a): both pass

| Setting | Case | Solves | Failed | Failed fraction | Longest failed run | Smallest step [d] | Wall [s] |
|---|---|---|---|---|---|---|---|
| C8 | UNIT clay long unfed | 1743 | 394 | 22.6 % | 4 | 3.75e-06 | 30 |
| C8 | UNIT clay long fed | 2673 | 649 | 24.3 % | 5 | 2.74e-06 | 53 |
| C8 | UNIT-0 clay long unfed | 681 | 107 | 15.7 % | 4 | 5.18e-06 | 6 |
| C8 | UNIT clay two-storm fed | 5092 | 1292 | 25.4 % | 5 | 1.85e-06 | 131 |
| K1 | UNIT clay long unfed | 3414 | 572 | 16.8 % | 4 | 3.64e-06 | 45 |
| K1 | UNIT clay long fed | 3377 | 558 | 16.5 % | 4 | 3.36e-06 | 57 |
| K1 | UNIT-0 clay long unfed | 1719 | 91 | 5.3 % | 3 | 2.90e-06 | 7 |
| K1 | UNIT clay two-storm fed | 6369 | 1320 | 20.7 % | 5 | 1.84e-06 | 147 |
| K2 | UNIT clay long unfed | 415 | 19 | 4.6 % | 2 | 6.73e-05 | 39 |
| K2 | UNIT clay long fed | 573 | 68 | 11.9 % | 3 | 1.16e-05 | 61 |
| K2 | UNIT-0 clay long unfed | 394 | 10 | 2.5 % | 4 | 6.60e-05 | 37 |
| K2 | UNIT clay two-storm fed | 725 | 91 | 12.6 % | 3 | 1.16e-05 | 85 |

- All complete on rung 0 inside the gates (balance ≤ 0.012 %).
- With the table (K2), the fraction of failed solves falls from 16–25 % (C8) to 2.5–12.6 %, the number of solves falls
  1.7 to 7 times, and the smallest step is 4 to 18 times larger. *(Corrected in the record: the report sent to the
  reviewer said 4 to 7 and 10 to 30, which the table above does not support.)* This is what removing the singular derivative at
  saturation would do if it caused the failures; it is evidence, not proof, because the table also changes the function.
  The table costs time per solve: K2's wall time is up to 6 times C8's at fewer solves.

### S4 (b) and (c)

| | K1 | K2 |
|---|---|---|
| (b) loam long UNIT fed (1, 1), (2, 2), clay short UNIT unfed, against B0 | pass (worst 0.15 L/m, inside the mark of 0.5 % or 0.1 L/m; S_f ≤ 0.087 L/m) | pass (worst 0.047 L/m; S_f ≤ 0.073 L/m) |
| (c) half the largest step | pass (worst 0.022 L/m) | pass (worst 0.073 L/m) |
| (c) tolerance 1e-9 | **stalled** | pass (worst 0.062 L/m; S_f 0.035 L/m) |

### S4 (d) for K2: passes

`strip_clay_long_K2`: the nine-unit clay long strip completes on rung 0 in 958 s (storm 715 s, recession 242 s; 94 of
610 solves failed). The balance is 0.00005 % of rain for the run and for the worst unit. Information beside it: units 3
to 7 against the repeat-unit record's read clay strip (`strip_clay_long_tol1e-6`, read at 1e-6) differ by at most
0.03 L/m in C, I, gross X out and net X at both reading times. Outflow: 1213.88 against 1213.58 L/m.

### Information run (outside the acceptance rule)

C8 at tolerance 1e-7 on clay long UNIT fed, against C8 at 1e-8: no quantity moves by more than 0.0012 L/m; S_f by
0.0066 L/m.

### What is still open before K2 can be accepted

K2 contains candidate 12's table at 40,000 points. The registration makes a table eligible only if doubling the
sample points leaves the answers inside S4's mark, and condition 4 shows the table's resolution affects convergence. So
K2 needs its own check: K2 against C8 + the 80,000-point table on the S4 cases. That is a new setting, so it waits for
the reviewer.

### K2's table check (reviewer's choice (a)): K2 is accepted

K2e = K2 with the 80,000-point table (code 0751a9d), on all nine runs K2 made in S4 (a) to (c), against K2 by S4 (b)'s mark:

| Run | Worst difference [L/m] | S_f series [L/m] |
|---|---|---|
| UNIT clay long unfed | −0.016 (net X, storm end) | 0.023 |
| UNIT clay long fed | −0.043 (C, storm end) | 0.056 |
| UNIT-0 clay long unfed | +0.011 (outflow, end) | – |
| UNIT clay two-storm fed | −0.076 (C, end of storm 2) | 0.057 |
| clay long UNIT fed, half step | −0.006 | 0.022 |
| clay long UNIT fed, 1e-9 | +0.018 | 0.028 |
| loam long UNIT fed (1, 1) | +0.043 | 0.035 |
| loam long UNIT fed (2, 2) | +0.011 | 0.030 |
| clay short UNIT unfed | +0.012 | 0.006 |

All inside. **K2 = C8 + C12d is accepted** (§9.13, 283038e). Part S used 3,820 s of its 3 h. Part M runs with K2, with the
reviewer's row 2b and row 9.


### K2's limit in part M (§9.14)

- Loam long UNIT fed at (8, 8) under K2 stalls at the storm's start (0.0007 d) on all three rungs: line-search failures in
  the first steps, while a pond forms on the upslope edge, where the run-on enters a first cell 7.8 mm wide (32 m/d).
  Under B1 the same run completes on rung 0 in 374 s.
- Clay long UNIT fed at (4, 4) under K2 (row 9) stalls the same way (0.0002 d).
- Loam long UNIT unfed at (8, 8) under K2 completed the storm in 3,483 s and was capped 2 min into the recession; 24 % of
  its storm solves failed.
- ParFlow aborted nine stalled phases at its time floor ("Time increment is too small", `solver_richards.c` 3019, at
  10 × FLT_EPSILON = 1.2e-6 d): both fed runs above, C8 and K1 at 1e-9, and C11 on UNIT-0. Their logs keep no step
  table, so S2 has no state for them.
- So K2 is accepted on the S4 cases and not shown at the finest fed levels. The table is the likely cause of the difference
  from B1 at the storm's start (candidate 12 alone stalled early in the storm on three of the four clay cases, and in a
  loam smoke run). That is a hypothesis.

## 4. Part M: the mesh (loam long, K2 on every level; (8, 8) of the diagonals under B1)

### 4.1 Every run

| Run | Outcome | Rung | Steps | Failed solves | Balance [%] | Run-on gap [L/m] | Wall [s] |
|---|---|---|---|---|---|---|---|
| unit0_loam_long_unfed_l1x1_K2 | completed | 0 | 366 | 0 of 366 | 0.0007 | 1.0e-05 | 4.6 |
| unit0_loam_long_unfed_l1x2_K2 | completed | 0 | 366 | 0 of 366 | 0.0008 | 1.5e-05 | 8.3 |
| unit0_loam_long_unfed_l1x4_K2 | completed | 0 | 366 | 0 of 366 | 0.0003 | 6.6e-06 | 13.4 |
| unit0_loam_long_unfed_l1x8_K2 | completed | 0 | 367 | 1 of 368 | 0.0004 | 5.5e-06 | 22.9 |
| unit_clay_long_fed_l1x1_K2 | completed | 0 | 505 | 68 of 573 | 0.0000 | 1.3e-05 | 61.8 |
| unit_clay_long_fed_l2x2_K2 | completed | 1 | 625 | 98 of 723 | 0.0001 | 6.2e-08 | 160.2 |
| unit_clay_long_fed_l4x4_K2 | stalled | 2 | – | 9 of 13 | – | – | 7.0 |
| unit_clay_long_unfed_l1x1_K2 | completed | 0 | 396 | 19 of 415 | 0.0001 | 1.9e-05 | 38.4 |
| unit_clay_long_unfed_l2x2_K2 | completed | 0 | 410 | 19 of 429 | 0.0001 | 5.4e-06 | 120.7 |
| unit_clay_long_unfed_l4x4_K2 | completed | 0 | 423 | 25 of 448 | 0.0019 | 8.5e-06 | 478.2 |
| unit_loam_long_fed_graded_K2 | completed | 0 | 381 | 7 of 388 | 0.0002 | 4.7e-07 | 5.1 |
| unit_loam_long_fed_l1x1_B1 | completed | 0 | 366 | 0 of 366 | 0.0002 | 4.5e-06 | 2.4 |
| unit_loam_long_fed_l1x1_K2 | completed | 0 | 387 | 12 of 399 | 0.0002 | 7.5e-06 | 5.2 |
| unit_loam_long_fed_l1x2_K2 | completed | 0 | 376 | 6 of 382 | 0.0000 | 7.4e-08 | 10.0 |
| unit_loam_long_fed_l1x4_K2 | completed | 0 | 401 | 17 of 418 | 0.0000 | 8.4e-08 | 14.8 |
| unit_loam_long_fed_l1x8_K2 | completed | 0 | 399 | 14 of 413 | 0.0001 | 6.3e-08 | 36.3 |
| unit_loam_long_fed_l2x1_K2 | completed | 0 | 394 | 14 of 408 | 0.0002 | 2.0e-07 | 9.4 |
| unit_loam_long_fed_l2x2_B1 | completed | 0 | 366 | 0 of 366 | 0.0001 | 1.2e-07 | 7.7 |
| unit_loam_long_fed_l2x2_K2 | completed | 0 | 399 | 15 of 414 | 0.0000 | 1.2e-07 | 15.3 |
| unit_loam_long_fed_l2x2_K2_dt0.5 | completed | 0 | 775 | 24 of 799 | 0.0010 | 2.2e-06 | 23.5 |
| unit_loam_long_fed_l2x2_K2_tol1e-09 | completed | 0 | 400 | 16 of 416 | 0.0000 | 4.1e-08 | 23.8 |
| unit_loam_long_fed_l4x1_K2 | completed | 0 | 486 | 52 of 538 | 0.0001 | 4.8e-06 | 37.9 |
| unit_loam_long_fed_l4x4_B1 | completed | 2 | 380 | 3 of 383 | 0.0001 | 2.9e-06 | 90.9 |
| unit_loam_long_fed_l4x4_K2 | completed | 0 | 517 | 61 of 578 | 0.0001 | 1.4e-05 | 120.7 |
| unit_loam_long_fed_l4x4_K2_dt0.5 | completed | 0 | 832 | 45 of 877 | 0.0169 | 1.9e-05 | 133.0 |
| unit_loam_long_fed_l4x4_K2_tol1e-09 | completed | 0 | 489 | 51 of 540 | 0.0000 | 9.5e-08 | 197.5 |
| unit_loam_long_fed_l8x1_K2 | completed | 0 | 633 | 121 of 754 | 0.0038 | 1.6e-05 | 124.7 |
| unit_loam_long_fed_l8x8_B1 | completed | 0 | 407 | 18 of 425 | 0.0097 | 3.9e-06 | 374.4 |
| unit_loam_long_fed_l8x8_K2 | stalled | 2 | – | 9 of 14 | – | – | 17.5 |
| unit_loam_long_unfed_l1x1_K2 | completed | 0 | 366 | 0 of 366 | 0.0010 | 5.1e-06 | 3.7 |
| unit_loam_long_unfed_l2x2_K2 | completed | 0 | 366 | 0 of 366 | 0.0004 | 2.1e-07 | 12.9 |
| unit_loam_long_unfed_l4x4_K2 | completed | 0 | 449 | 45 of 494 | 0.0017 | 4.5e-08 | 222.7 |
| unit_loam_long_unfed_l8x8_B1 | completed | 1 | 1258 | 353 of 1611 | 0.0447 | 3.4e-06 | 3061.4 |
| unit_loam_long_unfed_l8x8_K2 | capped | 0 | – | 365 of 1566 | – | – | 3600.6 |
| unit_loam_norain_unfed_graded_K2 | completed | 0 | 363 | 0 of 363 | – | 0.0e+00 | 0.8 |
| unit_loam_two_fed_l1x1_K2 | completed | 0 | 473 | 12 of 485 | 0.0001 | 8.7e-06 | 5.9 |
| unit_loam_two_fed_l2x2_K2 | completed | 0 | 492 | 18 of 510 | 0.0001 | 7.6e-08 | 18.5 |
| unit_loam_two_fed_l4x4_K2 | completed | 0 | 637 | 76 of 713 | 0.0005 | 3.1e-07 | 148.8 |

- The balance gate (0.1 % of rain plus run-on) and the run-on gate (0.01 L/m) hold on every completed run: worst 0.045 %
  (B1 unfed at (8, 8)) and 1.9e-5 L/m. The no-rain graded run changes no storage (0.0000 L/m over 0.9 d).
- The meters close to 1.0e-8 m³ per top cell per step at worst, on every level.
- Rungs: B1 at (4, 4) fed stalled on rungs 0 and 1 at 0.16 d and completed on SMG (rung 2); B1 at (8, 8) unfed completed
  on rung 1; K2 clay fed at (2, 2) on rung 1. All other completed runs used rung 0.

### 4.2 The numerical floor and row 2b

| Quantity | (2, 2) half step | (2, 2) 1e-9 | (4, 4) half step | (4, 4) 1e-9 | floor (4, 4) | quarter of the mark |
|---|---|---|---|---|---|---|
| C@storm | -0.0503 | +0.0002 | -0.0264 | -0.0163 | 0.0264 | 0.9493 |
| C@end | -0.0516 | +0.0002 | -0.0264 | -0.0163 | 0.0264 | 0.9500 |
| I@storm | +0.0601 | +0.0001 | +0.0244 | +0.0114 | 0.0244 | 0.4572 |
| I@end | +0.0358 | +0.0001 | +0.0244 | +0.0114 | 0.0244 | 0.4576 |
| Xout@storm | -0.0420 | +0.0002 | -0.0290 | -0.0051 | 0.0290 | 0.8728 |
| Xout@end | -0.0326 | +0.0002 | -0.0095 | -0.0051 | 0.0095 | 1.0042 |
| Xnet@storm | -0.0504 | +0.0002 | -0.0263 | -0.0162 | 0.0263 | 0.7993 |
| Xnet@end | -0.0302 | +0.0002 | -0.0028 | -0.0162 | 0.0162 | 0.9212 |
| CI@end | -0.0158 | +0.0003 | -0.0021 | -0.0049 | 0.0049 | 1.4075 |
| Q@end | +0.0158 | -0.0003 | +0.0021 | +0.0049 | 0.0049 | 0.8425 |
| Sf_max | +0.0000 | +0.0000 | +0.0000 | +0.0000 | 0.0000 | 0.1680 |
| t_Sf_28.57 | -0.0003 | +0.0000 | -0.0003 | -0.0000 | 0.0003 | 0.0013 |
| psi_b_max | +0.0000 | +0.0000 | +0.0000 | -0.0000 | 0.0000 | 0.0013 |

- Every floor is under a quarter of its mark, so every quantity gets a spatial statement.
- **Row 2b** (B1 against K2 on the diagonal, S4 (b)'s mark): inside at all three levels; worst 0.039, 0.047 and 0.028 L/m at
  (1, 1), (2, 2) and (4, 4); S_f within 0.073 L/m. So the table changes nothing on loam where M's claims are made, and the
  B1 runs at (8, 8) are read as the diagonals' fourth level (§9.14).

### 4.3 Diagonal, UNIT fed (the registered series)

Values in L/m at the end of the storm (`@storm`) and of the event (`@end`); heads in m; times in d. (8, 8) is B1. The
reading follows §4: "settled at L", "inside the mark by estimate at L" (with the estimate q* ± its uncertainty and the two
orders p), or "not established".

| Quantity | (1, 1) | (2, 2) | (4, 4) | (8, 8) | Mark | Floor | Reading |
|---|---|---|---|---|---|---|---|
| C@storm | 175.71 | 183.83 | 187.87 | 189.86 | 3.80 | 0.03 | inside the mark by estimate at (8, 8) (q* 191.80 ± 0.05; p 1.01/1.02) |
| C@end | 175.84 | 183.96 | 188.00 | 189.99 | 3.80 | 0.03 | inside the mark by estimate at (8, 8) (q* 191.94 ± 0.07; p 1.01/1.02) |
| I@storm | 108.84 | 99.47 | 94.25 | 91.44 | 1.83 | 0.02 | not established (q* 88.14 ± 0.47; p 0.84/0.89) |
| I@end | 108.97 | 99.60 | 94.33 | 91.51 | 1.83 | 0.02 | not established (q* 88.25 ± 0.69; p 0.83/0.90) |
| Xout@storm | 159.15 | 168.19 | 172.45 | 174.56 | 3.49 | 0.03 | inside the mark by estimate at (8, 8) (q* 176.62 ± 0.37; p 1.08/1.02) |
| Xout@end | 183.57 | 193.77 | 198.51 | 200.83 | 4.02 | 0.01 | inside the mark by estimate at (8, 8) (q* 203.07 ± 0.46; p 1.11/1.03) |
| Xnet@storm | 145.71 | 153.83 | 157.86 | 159.85 | 3.20 | 0.03 | inside the mark by estimate at (8, 8) (q* 161.79 ± 0.06; p 1.01/1.02) |
| Xnet@end | 168.44 | 177.56 | 182.04 | 184.25 | 3.68 | 0.02 | inside the mark by estimate at (8, 8) (q* 186.37 ± 0.02; p 1.02/1.03) |
| CI@storm | 284.55 | 283.30 | 282.12 | 281.29 | 5.63 | 0.00 | settled at (1, 1) |
| CI@end | 284.81 | 283.56 | 282.33 | 281.50 | 5.63 | 0.00 | settled at (1, 1) |
| Q@end | 165.19 | 166.44 | 167.67 | 168.50 | 3.37 | 0.00 | settled at (1, 1) |
| Sf_max | 33.59 | 33.59 | 33.59 | 33.59 | 0.67 | 0.00 | settled at (1, 1) |
| t_Sf_28.57 | 0.1393 | 0.1319 | 0.1258 | 0.1216 | 0.0050 | 0.0003 | not established (q* 0.1109 ± 0.0106; p 0.31/0.49) |
| psi_b_max | 0.2813 | 0.2969 | 0.3047 | 0.3086 | 0.0050 | 0.0000 | inside the mark by estimate at (8, 8) (q* 0.3125 ± 0.0000; p 1.00/1.00) |
| p_top_f_max | 0.0003 | 0.0003 | 0.0003 | 0.0003 | 0.0050 | 0.0000 | settled at (2, 2) |
| cell0@end | 10.95 | 4.79 | 2.24 | 1.05 | 0.50 | 0.02 | not established (q* 0.01 ± 0.43; p 1.27/1.10) |

### 4.4 Diagonal, UNIT unfed

| Quantity | (1, 1) | (2, 2) | (4, 4) | (8, 8) | Mark | Floor | Reading |
|---|---|---|---|---|---|---|---|
| C@storm | 107.94 | 106.63 | 105.14 | 103.73 | 2.07 | 0.03 | not established (p –/0.08) |
| C@end | 107.97 | 106.65 | 105.17 | 103.77 | 2.08 | 0.03 | not established (p –/0.07) |
| I@storm | 143.23 | 141.22 | 140.37 | 140.42 | 2.81 | 0.02 | settled at (2, 2) |
| I@end | 143.32 | 141.30 | 140.43 | 140.47 | 2.81 | 0.02 | settled at (2, 2) |
| Xout@storm | 117.00 | 121.70 | 123.55 | 124.17 | 2.48 | 0.03 | settled at (2, 2) |
| Xout@end | 141.34 | 147.20 | 149.54 | 150.38 | 3.01 | 0.01 | inside the mark by estimate at (4, 4) (q* 150.84 ± 0.25; p 1.32/1.48) |
| Xnet@storm | 77.93 | 76.62 | 75.13 | 73.55 | 1.47 | 0.03 | not established |
| Xnet@end | 100.59 | 100.27 | 99.23 | 97.87 | 1.96 | 0.02 | not established |
| CI@storm | 251.17 | 247.84 | 245.51 | 244.15 | 4.88 | 0.00 | settled at (2, 2) |
| CI@end | 251.29 | 247.95 | 245.61 | 244.24 | 4.88 | 0.00 | settled at (2, 2) |
| Q@end | 48.71 | 52.05 | 54.39 | 55.76 | 1.12 | 0.00 | not established (q* 57.66 ± 2.33; p 0.51/0.78) |
| Sf_max | 33.59 | 33.59 | 33.59 | 33.59 | 0.67 | 0.00 | settled at (1, 1) |
| t_Sf_28.57 | 0.3128 | 0.3091 | 0.3070 | 0.3060 | 0.0050 | 0.0003 | settled at (2, 2) |
| psi_b_max | 0.2811 | 0.2967 | 0.3045 | 0.3084 | 0.0050 | 0.0000 | inside the mark by estimate at (8, 8) (q* 0.3123 ± 0.0000; p 1.00/1.00) |
| p_top_f_max | 0.0001 | 0.0001 | 0.0001 | 0.0001 | 0.0050 | 0.0000 | settled at (1, 1) |
| cell0@end | 10.26 | 4.79 | 2.31 | 1.13 | 0.50 | 0.02 | not established (q* 0.07 ± 0.16; p 1.14/1.08) |

- (8, 8) is B1 (completed on rung 1 in 3,061 s). Beside it, the capped K2 run at (8, 8), labelled as from a capped run whose
  storm phase completed and not used in the rows above, at the storm's end: C 103.72, I 140.44, gross X out 124.16, net X
  73.54, C + I 244.16, outflow 55.72 L/m; its balance at 0.6 d is 0.045 %, and 24 % of its storm solves failed. B1's values
  at the same time agree within 0.02 L/m.
- Unfed, C falls with refinement (by 4.2 L/m from (1, 1) to (8, 8)), the opposite of the fed case, and its differences do not
  shrink: C, net X and the outflow are not established. I, C + I and the time to 95 % settle at (2, 2); gross X out settles
  at (2, 2) at the storm's end and is inside the mark by estimate at (4, 4) at the event's end.

### 4.5 Depth only and across only (reported; they do not partition the diagonal)

| Quantity | (1, 1) | (1, 2) | (1, 4) | (1, 8) |
|---|---|---|---|---|
| C@storm | 175.71 | 186.90 | 192.61 | 195.59 |
| C@end | 175.84 | 187.02 | 192.74 | 195.71 |
| I@storm | 108.84 | 95.87 | 88.71 | 84.81 |
| I@end | 108.97 | 96.00 | 88.84 | 84.94 |
| Xout@storm | 159.15 | 167.33 | 171.36 | 173.45 |
| Xout@end | 183.57 | 192.73 | 197.15 | 199.39 |
| Xnet@storm | 145.71 | 156.89 | 162.61 | 165.59 |
| Xnet@end | 168.44 | 180.54 | 186.64 | 189.78 |
| CI@storm | 284.55 | 282.77 | 281.32 | 280.40 |
| CI@end | 284.81 | 283.02 | 281.58 | 280.65 |
| Q@end | 165.19 | 166.98 | 168.42 | 169.35 |
| Sf_max | 33.59 | 33.59 | 33.59 | 33.59 |
| t_Sf_28.57 | 0.1393 | 0.1345 | 0.1317 | 0.1301 |
| psi_b_max | 0.2813 | 0.2969 | 0.3047 | 0.3086 |
| p_top_f_max | 0.0003 | 0.0003 | 0.0003 | 0.0003 |
| cell0@end | 10.95 | 9.44 | 8.72 | 8.36 |

| Quantity | (1, 1) | (2, 1) | (4, 1) | (8, 1) |
|---|---|---|---|---|
| C@storm | 175.71 | 169.23 | 155.89 | 145.93 |
| C@end | 175.84 | 169.35 | 156.02 | 146.05 |
| I@storm | 108.84 | 115.77 | 129.18 | 139.16 |
| I@end | 108.97 | 115.90 | 129.27 | 139.24 |
| Xout@storm | 159.15 | 159.92 | 159.94 | 159.88 |
| Xout@end | 183.57 | 184.52 | 184.62 | 184.59 |
| Xnet@storm | 145.71 | 139.22 | 125.89 | 115.91 |
| Xnet@end | 168.44 | 162.05 | 148.78 | 138.85 |
| CI@storm | 284.55 | 284.99 | 285.07 | 285.09 |
| CI@end | 284.81 | 285.24 | 285.29 | 285.29 |
| Q@end | 165.19 | 164.76 | 164.71 | 164.71 |
| Sf_max | 33.59 | 33.59 | 33.59 | 33.59 |
| t_Sf_28.57 | 0.1393 | 0.1377 | 0.1364 | 0.1355 |
| psi_b_max | 0.2813 | 0.2813 | 0.2813 | 0.2813 |
| p_top_f_max | 0.0003 | 0.0003 | 0.0003 | 0.0003 |
| cell0@end | 10.95 | 5.60 | 2.90 | 1.54 |

- Depth refinement raises C and lowers I; across refinement does the opposite and leaves gross X out almost unchanged
  (159.2 to 159.9 L/m at the storm's end).
- The across-only series does not converge in C or I on these levels: C changes by −6.5, −13.3 and −10.0 L/m between
  levels, and the differences do not shrink. The first-order behaviour of §4.3 is shown along the diagonal only; no other
  refinement path is shown to lead to the same limit. The diagonal's change (C +14 L/m to (8, 8)) is neither the sum nor either series alone.

### 4.6 UNIT-0 along the depth series (the no-channel baseline; reported)

| Quantity | (1, 1) | (1, 2) | (1, 4) | (1, 8) |
|---|---|---|---|---|
| I@storm | 135.06 | 128.56 | 124.90 | 122.87 |
| I@end | 135.18 | 128.68 | 125.01 | 122.98 |
| Q@end | 119.76 | 128.42 | 133.31 | 136.01 |
| I_ch@end | 45.07 | 42.90 | 41.68 | 41.00 |
| cell0@end | 11.25 | 10.70 | 10.40 | 10.23 |

### 4.7 The graded level (the top 0.0625 m in layers of 31.25, 15.625, 7.8125 and 7.8125 mm)

| Quantity | Graded − (1, 8) | inside | Graded − finest diagonal | inside |
|---|---|---|---|---|
| I@storm | 7.78 | False | 1.15 | True |
| Q@storm | -7.78 | False | -6.89 | False |
| C@storm | 0.00 | True | 5.74 | False |
| Xout@storm | -0.23 | True | -1.34 | True |
| Xnet@storm | 0.00 | True | 5.74 | False |
| CI@storm | 7.78 | False | 6.89 | False |
| I@end | 7.78 | False | 1.21 | True |
| Q@end | -7.78 | False | -6.93 | False |
| C@end | 0.00 | True | 5.72 | False |
| Xout@end | -1.76 | True | -3.20 | True |
| Xnet@end | -1.45 | True | 4.08 | False |
| CI@end | 7.78 | False | 6.93 | False |
| Sf_max | -0.00 | True | -0.00 | True |
| t_Sf_28.57 | 0.0073 | False | 0.0158 | False |
| psi_b_max | 0.0000 | True | 0.0000 | True |
| p_top_f_max | -0.0000 | True | -0.0000 | True |
| cell0@end | 0.80 | False | 8.11 | False |

- The gate and the geometry checks of §2 hold on the read runs' own dumps: depth 3.0 m, fill 0.3125 m in 8 layers, the top
  layer 7.8125 mm; ParFlow's dumped materials and dz multipliers match the layout; the start is exact; the base layer is
  0.0625 m; no storage change without rain.
- Against (1, 8): C and net X at the storm's end are equal to 0.01 L/m and gross X out within 1.8 L/m (inside the mark);
  I is 7.8 L/m higher (outside). Against the diagonal's finest level: C is 5.7 L/m higher (outside), I within 1.2 L/m.
- So thin top layers reach the depth-refined C and X at the registered cost (5.1 s against 36.3 s for (1, 8)), and not the
  diagonal's: the across resolution matters too.

### 4.8 Two-storm (fed; three levels; no floor measured for this series)

| Quantity | (1, 1) | (2, 2) | (4, 4) | Mark | Floor | Reading |
|---|---|---|---|---|---|---|
| C@s1 | 99.28 | 104.21 | 106.92 | 2.14 | – | not established (q* 110.21; p 0.87) |
| C@s2 | 180.70 | 188.39 | 192.30 | 3.85 | – | not established (q* 196.36; p 0.98) |
| C@end | 180.83 | 188.52 | 192.43 | 3.85 | – | not established (q* 196.50; p 0.97) |
| I@s1 | 82.54 | 75.44 | 71.16 | 1.42 | – | not established (q* 64.62; p 0.73) |
| I@s2 | 122.44 | 113.55 | 108.32 | 2.17 | – | not established (q* 100.85; p 0.77) |
| I@end | 122.57 | 113.68 | 108.41 | 2.17 | – | not established (q* 100.72; p 0.75) |
| Xout@end | 196.22 | 206.70 | 211.53 | 4.23 | – | inside the mark by estimate (provisional) at (4, 4) (q* 215.64; p 1.12) |
| Xnet@end | 173.43 | 182.11 | 186.47 | 3.73 | – | not established (q* 190.88; p 0.99) |
| CI@end | 303.40 | 302.20 | 300.84 | 6.02 | – | not established |
| Q@end | 146.60 | 147.80 | 149.16 | 2.98 | – | not established |
| Sf_max | 33.59 | 33.59 | 33.59 | 0.67 | – | settled at (1, 1) |
| t_Sf_28.57 | 0.1393 | 0.1319 | 0.1258 | 0.0050 | – | not established (q* 0.1004; p 0.31) |
| psi_b_max | 0.2813 | 0.2969 | 0.3047 | 0.0050 | – | not established (q* 0.3125; p 1.00) |
| p_top_f_max | 0.0003 | 0.0003 | 0.0003 | 0.0050 | – | not established |
| cell0@end | 11.52 | 5.06 | 2.36 | 0.50 | – | not established (q* 0.44; p 1.26) |

| Level | Q2a gap [L/m] | gap / full store | Q3a: outward rate, storm 1 → storm 2, at ψ_b 0.1 / 0.2 / 0.3 m [m³/d per m] | differences | a law in ψ_b alone |
|---|---|---|---|---|---|
| (1, 1) | 2.20 | 7.3 % | 0.318 → 0.181 / 0.335 → 0.205 / – | 43 %, 39 % | ruled out |
| (2, 2) | 2.20 | 7.3 % | 0.328 → 0.191 / 0.342 → 0.210 / – | 42 %, 39 % | ruled out |
| (4, 4) | 2.18 | 7.2 % | 0.330 → 0.197 / 0.348 → 0.213 / 0.436 → 0.278 | 40 %, 39 %, 36 % | ruled out |

- The gap exceeds 5 % of the full store on every level: the storage law needs a second state on every level.
- The rates differ by 36 to 43 % at equal ψ_b on every level: a law in the fill's state alone is ruled out on every level.
  ψ_b 0.3 m is reached only at (4, 4).
- The equilibrium-profile law's error on the filling branch grows with refinement: 9.6, 13.5 and 14.9 % of the full store
  (draining branch 1.0, 0.6 and 0.5 %). On the registered mesh the repeat-unit record found it within 10 %.

### 4.9 Clay (row 9; K2; fed two levels, unfed three; no floor measured for clay)

| Quantity | (1, 1) | (2, 2) | (4, 4) | Mark | Floor | Reading |
|---|---|---|---|---|---|---|
| C@storm | 116.49 | 121.70 | – | 2.43 | – | not established |
| C@end | 116.61 | 121.81 | – | 2.44 | – | not established |
| I@storm | 53.72 | 47.69 | – | 0.95 | – | not established |
| I@end | 53.82 | 47.76 | – | 0.96 | – | not established |
| Xout@storm | 91.66 | 96.72 | – | 1.93 | – | not established |
| Xout@end | 112.29 | 117.87 | – | 2.36 | – | not established |
| Xnet@storm | 86.49 | 91.70 | – | 1.83 | – | not established |
| Xnet@end | 106.88 | 112.62 | – | 2.25 | – | not established |
| CI@storm | 170.21 | 169.40 | – | 3.39 | – | not established |
| CI@end | 170.43 | 169.57 | – | 3.39 | – | not established |
| Q@end | 279.57 | 280.43 | – | 5.61 | – | not established |
| Sf_max | 33.59 | 33.59 | – | 0.67 | – | not established |
| t_Sf_28.57 | 0.0807 | 0.0774 | – | 0.0050 | – | not established |
| psi_b_max | 0.2815 | 0.2971 | – | 0.0050 | – | not established |
| p_top_f_max | 0.0003 | 0.0003 | – | 0.0050 | – | not established |
| cell0@end | 5.49 | 2.43 | – | 0.50 | – | not established |

| Quantity | (1, 1) | (2, 2) | (4, 4) | Mark | Floor | Reading |
|---|---|---|---|---|---|---|
| C@storm | 98.17 | 102.13 | 104.13 | 2.08 | – | inside the mark by estimate (provisional) at (4, 4) (q* 106.17; p 0.98) |
| C@end | 98.24 | 102.19 | 104.19 | 2.08 | – | inside the mark by estimate (provisional) at (4, 4) (q* 106.24; p 0.98) |
| I@storm | 63.39 | 58.14 | 55.19 | 1.10 | – | not established (q* 51.41; p 0.83) |
| I@end | 63.47 | 58.21 | 55.24 | 1.10 | – | not established (q* 51.38; p 0.82) |
| Xout@storm | 80.68 | 84.81 | 86.65 | 1.73 | – | inside the mark by estimate (provisional) at (4, 4) (q* 88.13; p 1.17) |
| Xout@end | 101.26 | 105.94 | 107.83 | 2.16 | – | inside the mark by estimate (provisional) at (4, 4) (q* 109.12; p 1.30) |
| Xnet@storm | 68.17 | 72.12 | 74.12 | 1.48 | – | not established (q* 76.17; p 0.98) |
| Xnet@end | 88.52 | 93.02 | 95.08 | 1.90 | – | inside the mark by estimate (provisional) at (4, 4) (q* 96.84; p 1.12) |
| CI@storm | 161.56 | 160.27 | 159.32 | 3.19 | – | settled at (1, 1) |
| CI@end | 161.71 | 160.41 | 159.44 | 3.19 | – | settled at (1, 1) |
| Q@end | 138.29 | 139.59 | 140.56 | 2.81 | – | settled at (1, 1) |
| Sf_max | 33.59 | 33.59 | 33.59 | 0.67 | – | settled at (1, 1) |
| t_Sf_28.57 | 0.1589 | 0.1579 | 0.1562 | 0.0050 | – | not established |
| psi_b_max | 0.2813 | 0.2969 | 0.3047 | 0.0050 | – | not established (q* 0.3125; p 1.00) |
| p_top_f_max | 0.0002 | 0.0002 | 0.0002 | 0.0050 | – | settled at (1, 1) |
| cell0@end | 5.25 | 2.40 | 1.14 | 0.50 | – | not established (q* 0.14; p 1.18) |

- Clay fed at (4, 4) stalled under K2 (§3), so the clay fed series has two levels and no reading.
- Clay unfed: C and gross X out are inside the mark by a provisional estimate at (4, 4), and net X at the event's end; I is
  not established; C + I, the outflow and the largest fill water settle at (1, 1).

### 4.10 Where the infiltration enters, and where the water is (diagonal fed, event end)

Bins 1 to 6 and 11 to 16 are soil (I); bins 7 to 10 are the channel's top (C). `cell0` is the first cell alone (0.0625 / rx
m), where the run-on enters. The regions are the soil beside the channel above its base, upslope and downslope, the
channel's cells, and all below the base level.

| Quantity | (1, 1) | (2, 2) | (4, 4) | (8, 8) | Reading |
|---|---|---|---|---|---|
| bin01@end | 10.95 | 9.40 | 8.71 | 8.39 | inside the mark by estimate at (8, 8) |
| bin02@end | 9.93 | 8.90 | 8.41 | 8.06 | not established |
| bin03@end | 9.32 | 8.40 | 7.81 | 7.52 | not established |
| bin04@end | 8.40 | 7.47 | 6.95 | 6.69 | inside the mark by estimate at (8, 8) |
| bin05@end | 7.19 | 6.38 | 5.88 | 5.60 | inside the mark by estimate at (8, 8) |
| bin06@end | 14.35 | 14.43 | 14.44 | 14.53 | not established |
| bin07@end | 83.84 | 86.99 | 88.60 | 89.16 | not established |
| bin08@end | 34.28 | 36.68 | 37.78 | 38.41 | not established |
| bin09@end | 30.81 | 32.56 | 33.40 | 33.86 | not established |
| bin10@end | 26.90 | 27.72 | 28.23 | 28.56 | not established |
| bin11@end | 6.10 | 5.80 | 5.57 | 5.34 | settled at (2, 2) |
| bin12@end | 7.10 | 6.35 | 5.81 | 5.52 | not established |
| bin13@end | 7.95 | 7.17 | 6.75 | 6.52 | inside the mark by estimate at (8, 8) |
| bin14@end | 8.79 | 7.99 | 7.57 | 7.35 | inside the mark by estimate at (4, 4) |
| bin15@end | 9.32 | 8.52 | 8.10 | 7.88 | inside the mark by estimate at (4, 4) |
| bin16@end | 9.57 | 8.78 | 8.35 | 8.13 | inside the mark by estimate at (4, 4) |
| cell0@end | 10.95 | 4.79 | 2.24 | 1.05 | not established |
| region_below@end | 230.79 | 230.90 | 230.26 | 229.74 | settled at (2, 2) |
| region_channel@end | 7.40 | 6.40 | 5.95 | 5.75 | inside the mark by estimate at (4, 4) |
| region_down@end | 23.31 | 23.13 | 23.06 | 23.03 | settled at (1, 1) |
| region_up@end | 23.31 | 23.13 | 23.06 | 23.03 | settled at (1, 1) |

- C's change with the mesh (+14.2 L/m from (1, 1) to (8, 8)) is spread over the channel's top and largest in bin 7, its
  upslope quarter, where the surface water meets the fill (+5.3 L/m). The soil bins lose water on both sides, except
  bin 6, the soil beside the channel's upslope wall.
- The first cell's intake falls with its width (11.0 to 1.1 L/m).
- The water stored below the channel's base (230 L/m) settles at (2, 2); beside the channel the soil stores the same
  23 L/m upslope and downslope.

### 4.11 Cost

| Level | Fed wall [s] | Unfed wall [s] |
|---|---|---|
| (1, 1) | 5.2 | 3.7 |
| (2, 2) | 15.3 | 12.9 |
| (4, 4) | 120.7 | 222.7 |
| (8, 8) | 374 (B1); K2 stalled | 3,061 (B1, rung 1); K2 capped |
| graded | 5.1 | – |

Part M used 9,241 s of run time; the package 13,061 s of 16 h.

## 5. What this test cannot show

- It is the limit of ParFlow's discrete equations on one unit, not the truth. At (8, 8) a cell is 7.8 mm, smaller than the
  stones of a gravel fill; Richards' equation and the kinematic sheet are continuum idealisations there.
- A closed, level, 2-D unit with a constant run-on: no flow along the channel, no subsurface slope, no deeper host, one
  geometry, one rain rate, one antecedent state.
- Clay is read under K2 on three levels, with its fed series stopped at (4, 4).
- K2 is shown on the S4 cases only. It is a constitutive approximation (a table) plus more failures allowed; it rescues the
  strip, and it does not run at the storm's start on the finest fed levels.
- The numerical floor was measured on loam long fed only; the two-storm and clay statements carry no floor of their own.
- Different exchange at equal ψ_b rejects a law in ψ_b alone, not every law in the fill's state.
- With one absolute tolerance, smaller cells are solved relatively less tightly; the tolerance check is at (2, 2) and (4, 4).

## 6. Deviations and notes

- **Decisions after §9, all by the reviewer, recorded in §9.12 to §9.14 before the runs they govern:** S3 on rung 0 at
  3 min; every candidate through S4 (a) before any (b) to (d); the combinations K1 and K2; the information run C8 at 1e-7;
  K2e; row 2b and row 9 with K2; the B1 runs at (8, 8) after the K2 stall.
- **Tooling failure** (§6 rule 4): part M's first launch was refused before any ParFlow ran, because a run of the same name
  existed from S4 (b). M's runs moved to their own folder (ea2ea69) and the batch was relaunched.
- **A fix before S4 (d):** a table setting reached only `fill0` of the nine-unit strip (3e6fa29). No earlier run used a
  table on the strip.
- **A reading at round-off:** the fill's top pressure is 0.0001 to 0.0003 m on every level. Where its differences grow at
  round-off level, §4's rule reads "not established" (the two-storm series); elsewhere it reads "settled".
- **Corrected figures:** the part S report as sent gave the K2-against-C8 ratios as "4 to 7 times fewer solves" and "10 to
  30 times larger" smallest steps, and the archived strips' iteration-limit stalls as 4 rungs; the data support 1.7 to 7,
  4 to 18 and 6 rungs. §3 carries the corrected figures, marked.
- Smoke runs (§9.11 and later: K1, K2, the strip with K2) were not read.

## 7. The reviewer's independent check

The reviewer computed the storage change of five runs from ParFlow's pressure, saturation and porosity dumps with a separate
pure-python reader, from the first dump of the storm to the last dump of the recession, in L/m:

| Run | Reviewer | This record (C + I at the end) | Note |
|---|---|---|---|
| loam fed (4, 4), K2 | 282.330 | 282.33 | |
| loam fed (8, 8), B1 | 281.547 | 281.50 | the gap 0.047 is the run's balance, 0.0097 % of 450 L/m |
| loam unfed (8, 8), B1 | 244.137 | 244.24 | the run's balance is 0.045 % of 300 L/m |
| loam unfed (1, 1), K2 | 251.290 | 251.29 | |
| clay unfed (4, 4), K2 | 159.443 | 159.44 | |

The pond at the end is zero in all five. The check covers the totals, not the split between C and I.

## 8. Files

- **Outputs** (in `~/parflow-runs/unitmesh/`; each regenerated from the runs by the committed code; `M/m_record.json`
  was rerun and reproduced byte for byte):

| File | sha256 |
|---|---|
| `M/m_record.json` | 1d41ee05cf8453a37bd970deed4f32abef6870fc22123059108cbbfe3bbb00b2 |
| `M/m_tables.md` | 739a7c8f7ad8cca5dabe822f0e68937afb0a55ae18842460ec401b3db21e2b39 |
| `s2_S1.json` | bd26fc93e8663102d25e8ed578acd35e793c9aa229a5a66b938c9ef9b01612a6 |
| `s2_strips.json` | 311e21f7efaa05c2b83c48b7b6a6a177626ddaf0f66ae3cb47a570ab0a371fb2 |
| `s2_later.json` | 36ee6a86a1ae4128b990e2f88d696cc0f51eb5ad9ced7c65ca551144e231ef4a |
| `s3_table.json` | 4f41a5240e07bfa7c8150652451b9c158bd089ac55c042d88d4550da16f2db21 |
| `s4_C8.json` | ab9aa93af88f4a3d6a2e9d42745e8e3e97a95cb8baec7759642b6e911098c994 |
| `s4_K1.json` | 0e7e8a54dc2e7dbe69add211a290e59e7458a5d22fcfe716775ed93b9d9a524c |
| `s4_K2.json` | 297dc58de051da5b4132625af3fbe2b305bd6ffba3466bc068dcedc7c1ba5e80 |
| `k2e_compare.json` | c13f453e6e5278b3045bfd962310d158df577be6e51c02eb513de68e0c8edf95 |
| `ledger.jsonl` | 81f99671b55d63e462aacab03f7abdb14dd695eeb42b970d1c33d30421dbf063 |

- **Code** (`parflow/cases/`, as committed with this record):

| File | sha256 |
|---|---|
| `unitmesh.py` | feeb28f3a436d0bc01c5f17b80f1636968e0ff56d838b68deeb0838274fd252e |
| `unitmesh_marks.py` | cbfbe903ebde9ad675a3725401a7dd5f40052231db7f81d7a49033a84b9b0884 |
| `unitmesh_record.py` | 8976b4ae39e30a7d46216d56d00aa32fdccee410b5dff51c3b18e77b4a04f766 |
| `unitmesh_tables.py` | d79fda256e5d8161bf31bb99d373d03da0ded2401b0f70eca31f26f8d6973993 |
| `unitmesh_s2.py` | 02677b7f8cb9dc82cea337ba531376125ead9c7993512da6f303092aaf67bfd8 |
| `unitmesh_s3.py` | 8bf9469e727195440896f8c4d382c9cfb330790f34a363aabf7e28319cbd2b78 |
| `unitmesh_s4.py` | 5acad1d80db3abffe6d8ec5fc1387137150a1ba45792a530e23c63e89c1a2153 |
| `unitmesh_k2e.py` | b0fb0a5bc0404839675b7cd88c87ad3438b155b8ce781fefab2c21dee28a9e69 |
| `test_unitmesh.py` | afc264e3877d8dafd19f56e7cbccc31317bc4842b90ea50c4ba54042ba04f7dc |
| `test_unitmesh_marks.py` | 277c4e387739c3c7fe6aa04eb15218ed6c3cc3a45c4bff41d5f9f4cb2c8e440e |
| `pf_proc.py` | 2c223f25bd818828cdf6976a0c067a7dcc04a63c38bab51d4917d85af898b74a |
| `pf_logs.py` | b984ec832eae92d849528cffcfcf7595506207f093f4b235920a6d70f2116a13 |
| `unitcell_read.py` | 02d0d35dd2eacc70d993697b4745fe6e2b2bc7a948b3afca4b300b519eaa6d3b |

- The part S report as sent and its additions are §3 above; the run logs are `s1.log`, `s3.log`, `s4bc.log`, `sk.log`,
  `s4k.log`, `s4d.log`, `sk2e.log`, `m.log`, `m_added.log` and `m_refused_1110.log` in the same folder.
