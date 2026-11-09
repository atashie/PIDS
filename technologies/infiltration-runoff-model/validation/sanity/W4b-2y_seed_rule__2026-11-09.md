# W4b-2y — the frozen seed-rule comparison at chunks 73 and 74 (2026-11-09)

**Prereg:** `docs/plans/2026-11-06-W4b-2y-seed-rule-prereg.md` (`6a5dfdc`), amended before the build on Codex's prereg review (§13,
`e2c8718`). §12-1 (`81a45d4`: the build's readings of unstated numbers and terms, logged before B). No other deviation.

**Build:** tests `d69f9c4` (U1–U9 and two archive integration tests, all 32 failing before the code), driver `d7123d3`
(`parflow/cases/w4b2y.py`, with two of my test expectations corrected and U10 added after the code, §12-1 (m)). No shared code changed
since the inspection base `4fac9dd`.

**Archive:** `~/parflow-runs/w4b2y/` (6.2 GB): `W4b2y_B.json` (+ `B_U_junit.xml`), `W4b2y_A.json`, `W4b2y_X.json` (+ `X/`, 104 cell
directories), `W4b2y_EX.json`, `W4b2y_gates.json`, and the stage logs. Read only: `~/parflow-runs/w4b2k/` (H16′'s and H32′'s run
directories, ledgers, `iterates.json` and decks) and `~/parflow-runs/w4b2x/` (`W4b2x_X.json` and two cells). Every number below is read
from these files.

**Review.** Codex's review of the landed package (2026-11-09, `W4b-2y_critical_review__2026-11-09.md`, at `1032812`, untracked)
recommends **accept with corrections**, retaining the registered reading and all eleven hits. It reproduces every number from the
archive. It is integrated in §9: corrections marked in place ("Review 2026-11-09", the original wording kept); a premise bug and two scoring
edge cases fixed, with tests U11–U15 first (`88088b8`, code `7c5f7bf`); and an archive-only re-read (`W4b2y_review.json`, `--stage
review`) that holds every number §9 adds. The landed reading, the state and the scores are unchanged.
**Second review.** A second Codex review (12:47) replaced the first at the same path before Arik's call. §9.1–§9.6 integrate the first,
now restored untracked as `W4b-2y_critical_review_first__2026-11-09.md`. §9.7 integrates the second: two code fixes with tests U16–U17
first (`9220d7b`, code `00d4787`), a re-read (`W4b2y_review2.json`), the R0–R3 account and K′'s definition. Again nothing landed
changes.

Units: volumes in L; pressures in m; times in d unless marked s. A seed written as an integer n is n × 1e-06 d. "/N" is the chunk's cap
rnd(dt / N). y is the chunk-73 end sump pond; at chunk 74 it is R's end water (descriptive). ε_R is an offset from the base-unit seed at
the same cap, not an error.

## 0. The reading

**State: "change the rule", naming R3. Reason: "R0 not admissible".** The seed qualifier is "at the rule's predicted seeds". There is
no reference label, and the chain is not conditional (no failed solve). The decision rests on chunk 73 only (§13-6). Chunk 74 is
descriptive.

The chunk-73 screen (both twins; |ε(/32)|, |ε(/64)| and |Φ| ≤ θ = 0.032 L; H32′ shown; every H16′ value is within 1.1e-06 L of it):

| rule | seeds /32, /64 | ε(/32) | ε(/64) | Φ = ε(/64) − ε(/32) | halving change Δ | screen | admissible (stage A) |
|---|---|---|---|---|---|---|---|
| R0 carried remainder (M41′) | 17, 16 | −0.0114 | −0.0072 | +0.0043 | +0.0125 | pass | **no: stalls at /128, chunk 63** |
| R1 last full step | 108, 54 | −0.0486 | −0.0160 | +0.0326 | +0.0408 | **fail** (ε(/32), Φ) | yes |
| R2 cap start | 127, 64 | −0.0486 | −0.0160 | +0.0326 | +0.0408 | **fail** (ε(/32), Φ) | yes |
| R3 cap/8 | 16, 8 | −0.0109 | −0.0036 | +0.0072 | +0.0154 | pass | yes |
| R4 base unit | 1, 1 | 0 | 0 | 0 | +0.0082 | pass | no: stalls at /128, chunk 0 |

R1's and R2's chunk-73 cells are the same solve (both start at the cap; the equivalence holds exactly), so their screens are the same.
R3 is the only admissible rule that passes. The state follows from stage A's arithmetic, not from an offset: **R0 passes the screen with
the smallest Φ of the passing rules**, and fails only the registered /128 admissibility test. **[Review 2026-11-09: "the smallest Φ of the
passing rules" is false as written: R4 passes with Φ = 0. Read "R0 has a smaller Φ than R3" (by 0.0030 L, a reproducible contrast,
not an accuracy ranking). R0's stall is predicted under the failure-free fixed schedule; it is not an observed /128 stall.]**

Predictions: **P1–P11 all hit** (§6). None is a miss and none is not scoreable.

**What this establishes** (local to chunks 73 and 74 and to the two archived input contexts, §13-6):
- **M41′'s predicted seeds are within θ at chunk 73.** At /32 its seed moves the end pond by −0.0114 L from the base-unit start, and at
  /64 by −0.0072 L. Its share of the /32 → /64 halving change is Φ = +0.0043 L, a third of that change (+0.0125 L).
- **A cap start would put about θ of seed effect into a halving.** R1 and R2 move the /32 pond by −0.0486 L and carry Φ = +0.0326 L.
  That Φ alone exceeds θ.
- **Uniformity over seeds is not established.** The pond falls monotonically as the seed rises, by 0.0486 L over the sampled /32 curve
  (seed 1 to the cap) and 0.0160 L at /64. So a seed near the cap at /32 would move the response by more than θ. Only the rules'
  predicted seeds are within θ. **[Review 2026-11-09: too broad. R1 and R2 fail at their predicted seeds; read "R0's and R3's predicted
  seeds".]**
- **The cap itself moves chunk 73 by about θ from /32 to /512.** At the base-unit seed, the pond rises at every halving: +0.0082,
  +0.0105, +0.0085, +0.0054 L (in total +0.0325 L). The last halving still changes it by 0.0054 L. The registered spread u = 0.0054 L
  is ≤ θ/3, so the reference reads "readable", but the sequence is not shown converged, and u is not an error bar. **[Review 2026-11-09:
  these are finite-reference differences, not error estimates. θ is an offset screen and must not become a convergence tolerance. The
  /64 → /512 rise is still 0.0243 L, and R0's /64 end pond lies 0.0315 L below the /512 base unit.]**
- **The twins barely differ.** At equal seed and cap, H32′'s chunk-73 pond is 5.2e-05 to 6.2e-05 L above H16′'s. The two archived
  input contexts give nearly the same curves, as W4b-2x found. **[Review 2026-11-09: for the matched chunk-73 pond curves only. It is not a
  statement about the pressure fields or the chunk-74 inventories (the chunk-74 R-water twin difference is −0.018 L).]**
- **At chunk 74 the seed hardly moves R's water or the far pressures; the cap moves both more** (§4). No conclusion is drawn on
  chunk 74's effect on the coupled exchange: no criterion is registered.

**What it does not establish.** Not the coupled behavior: the replays hold the exchange fixed, and a rule's own coupled history would
give other start states and sources. Not the other 78 chunks: R0's /64 chain starts at the cap in 37 of 80 chunks. Not accuracy: the
offsets are against the smallest registered seed, and the base-unit sequence itself is still changing at /512. Not a 0.292 d expectation
for K′.

## 1. Conduct

- **Power:** `pmset -g batt` read AC before B, A and X, after X, and before and after every one of the 104 launches. No battery
  deviation. **[Review 2026-11-09: unsupported for A. A never reads power, and its JSON and log hold no reading. A launches nothing; the
  registration requires power reads before B and X and around launches. The B and X readings and all 208 launch readings are stored.]**
- **B** (2026-11-09 11:18, 149 s): the six test files, 126 passed, none failed or skipped; no shared change since `4fac9dd`, so the
  network and cases suites did not run (§3). Bound to `81a45d4`.
- **A** (11:21, 0.7 s, archive only): bound to B's HEAD and run-path status.
- **X** (11:21:14–11:27:04, 351 s; the children 249 s): 104 of 104 launched and complete, in §13-8's order, the 30-min deadline not
  reached. Every launch's `run` script and `parflow` binary had W4b-2x's sha256 (`088e5033…`, `546cca54…`). 10,316 accepted steps
  (the review's count from the clock), no failed solve. Every norm gate passed (largest relative L2 reconstruction error 1.0e-09);
  the largest source reconciliation error is 3.3e-16.
- **EX** (1.0 s) and **summary**: archive only.
- Fresh directories; no JSON rewritten; nothing pushed.

## 2. Stage A (`W4b2y_A.json`)

- **A-I passes.** For H16′ at /16 and H32′ at /32, the R0 model gives every booked chunk's written seed (and the deck's float strings),
  its dump retry, its rung, its step count and every accepted step, for all 80 chunks. Both twins have the same 80 chunk lengths (F5),
  and every cap of F6 is reproduced.
- **A-II passes:** every entry of §13-1's corrected table. R0 at /128 completes chunk 62 in 125 steps, the last step 4.336809e-18 d. It
  then stalls at chunk 63: all 16 attempts write the base unit and dump short of the end. R4 stalls at chunk 0. **[Review 2026-11-09: both
  are predicted under the failure-free fixed schedule; no booked chunk exercises a terminal step this small.]**
- **Admissible:** R1, R2 and R3. Not admissible: R0 and R4.
- **A-III passes.** From each twin's booked end states of chunks 73 and 74, the far reader gives the archived `Psi_in` of chunks 74 and
  75 exactly (largest difference 0.0 m). The sump-column soil water equals the ledger's `sump_soil` exactly (0.0 L).
- The /16 chains are reported: R0 1,360 booked steps (H16′'s booked total), R1 1,292, R2 1,288, R3 1,680, R4 2,675.

## 3. The cells, the identity controls and the premise (`W4b2y_X.json`, `W4b2y_EX.json`)

- **All 104 cells are complete** (§4.2's nine predicates); the record set is exactly the registered one.
- **All four identity controls hold**, every clause: the deck, the inputs, the step table, the end pressure equal to the archive's
  dump exactly, M-I1 and M-I2. I73-32's end pond equals W4b-2x's C32 S32F32I32 within 1e-09 L. Each control's KINSOL log also
  reconciles with its booked log (reported, gating nothing).
- **The premise holds.** Every cell's step table equals stage A's clock for its seed, cap and stop (none differs). All five
  equivalence pairs are identical, the step table and the end pressure exactly: seeds 108 and 127 at chunk 73 /32, seeds 54 and 64 at
  /64 (both twins), and H16′'s /32 cap cell against W4b-2x's C32 S16F16I16.

## 4. The quantities (`W4b2y_EX.json`, `derived`, `descriptive`)

### 4.1 Chunk 73 (the end sump pond)

| quantity | H32′ | H16′ |
|---|---|---|
| E(/32) = M(/32); E(/64) = M(/64) | 0.0486384; 0.0159935 | 0.0486383; 0.0159935 |
| y non-increasing in the seed, /32 and /64 | yes, yes | yes, yes |
| base-unit sequence /32, /64, /128, /256, /512 | 0.44831, 0.45651, 0.46700, 0.47546, 0.48082 | 0.44826, 0.45646, 0.46694, 0.47541, 0.48076 |
| u (readable at θ/3 = 0.0107) | 0.0054 (readable) | 0.0054 (readable) |
| ordering (the base unit nearest the reference), /32 and /64 | yes, yes | yes, yes |

- **The cap-only change** from /32 to /64 grows with the seed: +0.0082 L at seed 1, +0.0119 at 16, +0.0168 at 32, +0.0302 at 64 (H32′).
  At seed 64 the /64 cell starts at its cap, so this change mixes the cap with the start. **[Review 2026-11-09: it stays a controlled
  `MaxStep` intervention; the first accepted step changes through the clamp min(1.3 s, h), not through a second seed change.]**
- **C_R equals |ε_R|** at both caps, because every sampled value lies below the reference: each larger seed is further from it.
- **The twin difference** at equal seed and cap is between +5.2e-05 and +6.2e-05 L (H32′ − H16′), at every chunk-73 cell.

### 4.2 Chunk 74 (descriptive; R's end water and the far pressures)

- **R's end water:** the offsets of every rule are at most 1.8e-04 L. E(/32) is 1.8e-04 L (H32′) and 1.5e-04 L (H16′); E(/64) is
  8.2e-05 L. The water is not monotone in the seed (variations of order 1e-05 L). The base-unit sequence falls at every halving:
  −0.0017, −0.0009, −0.0006, −0.0005 L. The reference is readable (u 0.0005 L). The ordering check fails at /64 (H32′) and at both
  caps (H16′), at the 1e-05 L level. **[Review 2026-11-09: the bounds are approximate maxima (the largest offset is 1.815e-04 L). The
  variations are understated: adjacent /32 seed changes reach 1.84e-04 L (H32′). The failed-ordering improvements over the base unit
  are 1.9e-05 to 9.3e-05 L. These are reproducible features of the schedules, neither noise nor shown physical.]**
- **The far-pressure vector ψ_far** (19 segments × 4 band layers), against the base-unit cell at the same cap: at most 6.5e-05 m over
  the /32 curve and 1.7e-05 m over the /64 curve. M41′'s seeds move it by 2.5e-05 m (/32) and 3.8e-06 m (/64); R3's by 1.8e-05 and
  5.0e-06 m; R2's by 5.8e-05 and 1.7e-05 m. Against the /512 base-unit reference, the /32 cells differ by 5.9e-04 to 6.6e-04 m and
  the /64 cells by 3.0e-04 to 3.2e-04 m. So the cap moves the far pressures about ten times more than the seed. The largest difference is at
  segment 18, band layer 0, in 94 of the 104 nonzero comparisons. **[Review 2026-11-09: name the comparison. For the base-unit vectors,
  the /32 → /512 cap difference is 9.1 times the largest same-cap /32 seed difference, /64 → /512 is 18 times the /64 one, and
  /32 → /64 is 4.4 times the /32 one. The 104 counts comparisons, not cells.]**
- **The sump-column soil water** ranges 285.6287–285.6296 L over the H32′ /32 curve and rises with the cap: 285.6338 L at /512.
  **[Review 2026-11-09: read "rises as the cap is reduced".]**
- **The twin difference** in R's water is −0.0178 to −0.0183 L (H32′ − H16′), an archived-input-context difference.

## 5. What it feeds (prereg §13-9, row "change the rule, R0 not admissible only"; Arik's call)

The registration gives two options for this state:
1. **A candidate registration with R3:** new /32 and /64 coupled runs (the rule changes the candidate), the full acceptance, then the
   tolerance check at the finest setting.
2. **K′ with M41′ unchanged at /64,** with the predicted /128 stall stated and a rule change required before any /128 run.

**My recommendation is option 2.** At chunk 73, M41′ passes the screen with the smallest Φ of the passing rules (0.0043 L against
R3's 0.0072 L). **[Review 2026-11-09: see §0's correction. The preference for option 2 is a post-result judgment. It rests on keeping
the existing candidate and testing its coupled refinement, not on R0's smaller Φ (§9.5).]** **[Second review 2026-11-09 §2: R3 has the
smaller absolute offset at both caps (at /64 about half of R0's) and lies nearer the /512 reference at /64. R0's smaller Φ is therefore
no evidence that R0 is the better rule. The balanced account is in §9.7.]** Its /64 chain is predicted to complete, so K′ can run under it, and H32′ stays the /32 member. Option 1 adds a new
/32 coupled run and gains only the /128 admissibility, which matters only if K′ fails its screen and a further halving is needed.
**[Review 2026-11-09: overclaims. R3 also changes the /32 and /64 schedules and offsets; its coupled advantages and disadvantages are not
established.]** If a
/128 run is ever registered, the rule must change first: R3 is the registered admissible candidate. A floor on M41′'s carry would
also remove the stall, but no such rule was tested here. **[Review 2026-11-09: a floor is not an algorithm until its value and its place
before the clamps, the rung division and the retries are set; §9.4 gives the arithmetic for two floors.]**

For K′'s registration (§9, §13-9): stage A's /64 chain is its clock prediction (chunk 73 from 1.6e-05 d, chunk 74 from 3.8e-05 d).
Here, the frozen chunk-73 halving change under M41′ is +0.0125 L. Of that, +0.0082 L is the cap-only change at the base unit and
+0.0043 L is seed-associated. These are frozen-replay numbers, not a K′ expectation. The cap effect continues past /64.

## 6. The predictions (`W4b2y_gates.json`; prereg §7 as amended by §13-10, clause by clause)

| | claim | result |
|---|---|---|
| P1 | B passes on its first reading | **hit** |
| P2 | A-I and A-II pass (§13-1's corrected table) | **hit** |
| P3 | all four identity controls hold | **hit** (25 clauses) |
| P4 | every cell's step table is the model's, no failed solve | **hit** (104 clauses) |
| P5 | chunk 73: y non-increasing in the seed, both caps and twins | **hit** |
| P6 | chunk 73: E(/32) in [0.030, 0.080], E(/64) in [0.010, 0.040] | **hit** (0.0486; 0.0160) |
| P7 | chunk 74: E(/32), E(/64) of R's water ≤ 0.008 L | **hit** (≤ 1.8e-04) |
| P8 | "change the rule", R3, R0 passing the screen, "at the rule's predicted seeds" | **hit** (4 clauses) |
| P9 | chunk 73 /32: ε_R2 < −θ | **hit** (−0.0486) |
| P10 | chunk 73: the base-unit sequence rises at every halving to /512 | **hit** |
| P11 | the reference readable at both chunks, both twins | **hit** |

P2 is a reproducibility prediction, and P8's state follows from stage A's arithmetic once R0 passes the screen. Neither is a test of
new physics. **[Review 2026-11-09: P8 needs X too: R3 must pass the numerical screen, and the named rule and the qualifier depend on X. Its
state is not evidence that R0's offsets are excessive. The predictions overlap; eleven hits are not eleven independent confirmations.]**

## 7. Errors of mine in this package

- **F9's /128 column (the registration).** My scratch model rejected dumps that the host accepts. Under it, R0 completed at /128,
  when in fact it stalls. Codex found this; I corrected it in §13 before the build. Had the registration been built as written, the
  correct code would have failed A-II.
- **F8's account of chunk 74** ("passes no captured pond on") was wrong. Chunk 74 captures the chunk-73 remainder for chunk 75.
  Corrected in §13-3.
- **Two test expectations** (U8's deadline ticks, U9's missing I73-32 clause) were wrong in the tests commit. They were corrected before
  the code passed (§12-1 (m)).

## 8. Sources

- Prereg and amendment: `docs/plans/2026-11-06-W4b-2y-seed-rule-prereg.md` (§13 governs; §12-1).
- Codex's prereg review: `validation/sanity/W4b-2y_prereg_critical_review__2026-11-06.md` (untracked).
- Driver and tests: `parflow/cases/w4b2y.py`, `network/tests/test_w4b2y.py`.
- Archive: `~/parflow-runs/w4b2y/` (B, A, X, EX, gates); read only `~/parflow-runs/w4b2k/`, `~/parflow-runs/w4b2x/`.
- Parent records: `validation/sanity/W4b-2x_crossed_chunk73__2026-11-05.md` §9.4–§9.5; `W4b-2k_host_tolerance__2026-11-03.md` §9.5.

## 9. Codex review integration (2026-11-09)

Codex reviewed the landed package at `1032812` (`validation/sanity/W4b-2y_critical_review__2026-11-09.md`, untracked). **[Second
review 2026-11-09: §9.1–§9.6 integrate the first review, which that path held until 12:47. It is restored, untracked, as
`W4b-2y_critical_review_first__2026-11-09.md`, and §9.1–§9.6's section citations refer to it. The path now holds the second review,
integrated in §9.7.]** Its recommendation: **"Accept with corrections. Retain the registered reading ... and all eleven prediction hits."** Arik's call:
"Integrate codex's findings" (2026-11-09).

### 9.1 What the review confirms

- **Every number reproduces from the archive** (review §1). B's 126 tests; A-I; every A-II entry including both stalls; admissibility
  (R1, R2, R3); A-III (zero differences); the 104 complete cells; the 25 control clauses; the 104 clocks and five equivalence pairs; EX
  and the eleven prediction groups (156 clauses). Codex rebuilt all 104 meters, norm gates and trajectories (10,316 steps, no failed
  solve) and verified 324 A input hashes and 1,664 staged input hashes.
- **The clock model is faithful** (review §2). An independent source-clock reconstruction matched every printed time and step of the
  4,083 booked and the 10,316 replay steps exactly. R0's /128 stall is real within the model, as a conditional prediction for a
  failure-free run on the fixed schedule.
- **The design is clean** (review §3): the decks differ only in the registered keys; the meter adapter, `NoLedger` and the far reader
  are correct; A-III is enough to trust the far-pressure extraction, not to judge the coupled exchange.
- **The reading is right** (review §4, §7): R1 and R2 are the same solve at chunk 73 and fail; R3 is the only admissible passing rule;
  the state order, reason and cost ties agree with §13-6; the qualifier is correct; all eleven scores are correct.
- **The next step** (review §10): K′ with M41′ unchanged at /64, as the confirmation of the existing candidate.

### 9.2 Claims narrowed in place (marked "Review 2026-11-09")

§0 (R0's Φ is smaller than R3's, not the smallest; R0's stall is predicted; "only R0's and R3's predicted seeds"; the cap-effect numbers
are finite-reference differences, not error estimates; the twins' agreement is for the chunk-73 pond curves only); §1 (no power
reading before A); §2 (the stalls are predictions); §4.1 (the seed-64 cap-only change is a controlled `MaxStep` intervention); §4.2 (the
chunk-74 bounds are approximate, the variations larger than stated, each cap ratio named, "rises as the cap is reduced"); §5 (option 2
rests on candidate continuity; option 1's gain overclaimed; a floor needs a definition); §6 (what P8 establishes).

### 9.3 The code fixes and the supplement

- **The premise (review §6, high).** `premise` ignored unread clocks and unread equivalence pairs and returned "holds". Now an unread
  clock or pair, or no clock at all, leaves the premise unestablished (None), and the state is "incomplete". An explicit difference still
  refutes it; a failed solve still keeps it and sets "chain conditional". Codex's two counterexamples (the W4b-2x comparator missing; a
  decision cell's deck unreadable) now read "incomplete" (U11, on the synthetic archive). U5 no longer encodes the old behaviour.
- **The qualifier (review §7).** `reading` returned before computing the qualifier when an unrelated prerequisite failed. The qualifier
  and the label are now read whenever both twins' chunk-73 records are there, as §12-1 (e)-(f) say (U12).
- **Nonfinite evidence (review §7).** A NaN or infinite value in P6, P7, P9 or P10 now makes its clause unread, not a miss (U12).
- **A's start time (review §8).** `stage_A` recorded `started_at` after its computation. It now records it before, and `ended_at` after
  (U15).
- **Tests the review found missing:** a failed deck or input gate driven through the new `x_run`, and a deadline-capped child (U13); the
  inside neighbour at each reading boundary (U14). Both passed at once: coverage of behaviour already correct. The test file's opening
  now says that U10 was written after the code.
- **The re-read** (`--stage review`, `W4b2y_review.json`; post hoc, archive only, gating nothing): the landed archive re-read with the
  integrated code gives the same state, named rule, reason, qualifier, label and scores; the premise holds with every clock and pair read.
  The tests: 38 pass (`7c5f7bf`).

### 9.4 The review's diagnostics, read from the archive (`W4b2y_review.json`; post hoc)

- **Chunk 73, the finite reference** (H32′; H16′ within 5e-06 L): the base-unit pond rises 0.0325 L from /32 to /512 and still 0.0243 L
  from /64 to /512; R0's /64 end pond lies 0.0315 L below the /512 base unit. R3's Φ exceeds R0's by 0.0030 L in both twins.
- **Chunk 74, the far pressures** (base-unit vectors, H32′; H16′ alike): the /32 → /512 cap difference is 5.9e-04 m, 9.1 times the
  largest same-cap /32 seed difference (6.4e-05 m); /64 → /512 is 3.0e-04 m, 18 times the /64 one (1.7e-05 m); /32 → /64 is 2.8e-04 m,
  4.4 times the /32 one.
- **Chunk 74, R's water:** the largest adjacent /32 seed change is 1.84e-04 L (H32′) and 1.37e-04 L (H16′). Where the ordering fails,
  other sampled seeds lie 1.9e-05 to 9.3e-05 L nearer the reference than the base unit.
- **Carry floors on R0** (arithmetic only, the floor applied to the carry before the clamps, the rung division and the retries):
  - a floor of 2 base units (2e-06 d) completes the /128 chain (10,336 booked steps, 2 dump retries) and leaves every /32 and /64
    written seed unchanged;
  - a floor of 8 base units also completes /128 but changes 16 written seeds at /32, chunk 73's among them (101 instead of 17).

  These are arithmetic checks, not a registered rule. They show that a small floor is worth a separate registration before any /128
  study. They do not show coupled acceptance or an advantage over R3.

### 9.5 The next step (replaces §5's framing; Arik's call)

**K′ with M41′ unchanged at /64, registered as the confirmation of the existing coupled candidate.** This rests on keeping the candidate
and testing its coupled refinement, not on R0's smaller Φ. Nothing here qualifies /64 in advance, and nothing shows that /64 resolves the
rain-off transient. K′'s registration requires (review §10):
1. the candidate defined explicitly: M41′ unchanged, the host cap /64, every other candidate setting kept; **[Second review 2026-11-09
   §6: wrong as written. K′ is the inherited joint refinement: radial 1/256, host cap rnd(ΔK/64), network substeps 80, tolerance factor
   ×0.001, against H32′ at (1/128, /32, 40, ×0.001). It is not a host-cap-only test (§9.7).]**
2. the conditional clock prediction: stage A's /64 chain (5,251 booked steps, no modelled dump retry, chunk 73 from 1.6e-05 d, chunk 74
   from 3.8e-05 d, the first step at the cap in 37 of 80 chunks);
3. the actual clock reported for every chunk (the carry, the written seed, the cap, the first step, the last full step, the terminal
   remainder, the rung, the retries, failed solves), the first departure diagnosed, a schedule change told apart from a failure of the
   per-chunk clock arithmetic;
4. the established coupled acceptance: A1–A10, A6 at every endpoint, the rung rule, M40, strict M43, the meter, and the same 1,640
   comparison keys, budgets and three states at b/3;
5. the rain-off follow-through: the actual chunk-73 pond, the chunk-74 capture and end pressures, the chunk-75 delivery and exchange,
   and the later coupled response; frozen values are context, not scored forecasts;
6. the tolerance check at the finest setting before any qualification;
7. no /128 run under unchanged M41′ without a separately registered rule decision first (a defined floor, or R3).

A departure from stage A's chain invalidates only the confirmation of the chain premise; the coupled run stays subject to its own
acceptance.

### 9.6 Errors of mine (in addition to §7)

- **The premise accepted missing evidence** as a holding premise, and U5 encoded that. The landed result is unaffected (every clock and
  pair was read), but the code was wrong.
- **`reading` dropped the qualifier** when an unrelated prerequisite failed, against my own §12-1 (f).
- **The scoring read NaN evidence as a miss.**
- **Two tests the registration promised were missing** (a failed gate through the new loop; the deadline-capped child), and the
  boundary tests skipped the inside neighbour. The test file's opening claimed that all its tests came before the code.
- **The record claimed a power reading before A** that does not exist, and A recorded its start time after its computation.
- **Interpretation errors:** "the smallest Φ of the passing rules"; "only the rules' predicted seeds are within θ"; "option 1 gains
  only the /128 admissibility"; the unscoped "the twins barely differ"; the seed-64 mechanism; chunk 74's bounds and variations stated
  too tightly; "about ten times" without its comparison; "rises with the cap"; and P8 described as following from arithmetic alone.

### 9.7 The second review (integrated 2026-11-09, after §9.1–§9.6)

**What happened.** Codex wrote two reviews of the landed package, both at `1032812`. The first (finished 11:50) is the one that
§9.1–§9.6 integrate. A second review (12:47) then replaced it at the same path. Arik's call named that path. I integrated from my
earlier reading and did not read the file again. The first version is restored, untracked, from this session's transcript as
`W4b-2y_critical_review_first__2026-11-09.md`. Below, "second review §n" refers to the file at the named path.

**What it confirms** (second review §1). Every landed number reproduces: the 104 cells, the 10,316 steps, the endpoint responses
(within 7.11e-15 L), the 204 far-pressure comparisons and P1–P11. Its recommendation: accept the registered local result, then run one
bounded K′ confirmation with M41′ unchanged. Its §4.1 (the premise) is the first review's §6, already fixed in §9.3.

**The code fixes** (tests first, `9220d7b`, where U16, the real-EX test and U17 failed; code `00d4787`; 41 tests pass):
- **A clause now needs its controls** (second review §4.2, medium). §13-10 registered that invalid controls make the dependent clauses
  unread. The scorer did not do this. With I74-16 failed, it still scored P5–P7 and P9–P11 as hits. Now a clause at (chunk, twin) needs
  that twin's control at that chunk. P8's screen and qualifier clauses need both chunk-73 controls. P3 and P4 need none. U16 tests this
  on a populated synthetic EX record. A second test does it on a copy of the landed EX record, as the review did.
- **X binds A's archive inputs and the driver** (second review §5, medium). X compared only HEAD and the run path's status. Now it also
  refuses unless every archive file that A read keeps A's sha256, and unless the driver's sha256 equals B's and A's. An A without input
  hashes is refused. U17 tests each case with HEAD and status unchanged. U8's fake A now records one input hash.

**The re-read** (`--stage review2`, `W4b2y_review2.json`; post hoc, archive only, gating nothing). With the dependency-aware scoring, the
landed state, the named rule, the reason, the hits and every clause are unchanged. All four controls pass, so no clause depends on a
failed one. All 324 archive files that A read keep their hashes, and B, A and X ran the same driver (`a78dd137…`). So the landed package
is not affected by either defect.

**R0 against R3** (second review §2; `W4b2y_review2.json`; H32′ shown, H16′ within 4e-06 L):

| quantity (L) | R0 | R3 | base unit |
|---|---|---|---|
| \|ε\| at /32 | 0.0114093 | 0.0108703 | 0 |
| \|ε\| at /64 | 0.0071576 | 0.0036374 | 0 |
| Φ | 0.0042517 | 0.0072329 | 0 |
| the /32 → /64 change | 0.0124524 | 0.0154335 | 0.0082007 |
| the /64 end pond below the /512 base-unit reference | 0.0314656 | 0.0279454 | 0.0243080 |

- R3 has the smaller absolute offset at both caps. At /64 it is about half of R0's. R0 has the smaller Φ.
- A small change between adjacent caps can come from an offset that persists at both caps. So R0's smaller Φ is not evidence that R0 is
  the better rule. The reference distances are finite comparisons, not errors. Neither rule is shown to be more accurate.
- R3 takes its start from the current cap, not from the previous chunk's printed remainder. This removes one cross-chunk dependence.
  Rounding, retries and failed solves can still change its clock.
- In stage A's chains, R3 books 8.7 % more steps than R0 at /32 (2,960 against 2,723) and 5.1 % more at /64 (5,519 against 5,251).
  These are step counts, not runtimes.
- The larger cost of a change is coupled work. R3 changes the candidate, so it needs its own /32 and /64 coupled runs. H32′ cannot be
  R3's /32 member.
- The preference for K′ with M41′ unchanged rests on cost and on keeping the candidate as H32′'s refinement (§9.5). It does not rest on
  R0's Φ. R3 stays the eligible alternative if a changed startup rule is needed.

**What a K′ pass can mean** (second review §3). At the base unit, the /32 → /64 change (0.0082 L) is about a third of the /64 → /512
rise (0.0243 L). R0's /64 pond lies 0.0315 L below the /512 reference, while its observed halving change is 0.0125 L. So a screen between
adjacent caps is a finite sensitivity test, not an estimate of the remaining error. A K′ pass means that the existing finite comparison
passed at its registered budgets, together with the acceptance and the tolerance check. It does not certify accuracy. The small local
Δ, the readable reference and W4b-2m's 0.062 b projection do not predict a K′ pass. The fine-cap sequence belongs in K′'s motivation.
θ is not to be read as a bound on the coupled observables.

**K′'s definition** (second review §6; corrects §9.5 item 1). K′ is the inherited joint refinement of W4b-2k record §8 and §9.6 and
W4b-2m prereg §5: radial 1/256, host cap rnd(ΔK/64), network substeps 80 and tolerance factor ×0.001, against H32′ at (1/128, /32, 40,
×0.001). It is not a host-cap-only test. The rest of §9.5 stands. The second review adds:
- the run and meter deadlines are stated, and no startup rule or tolerance is changed silently;
- the branches are stated in advance. A readable pass supports the joint finite-sensitivity claim, and the tolerance check at the
  finest setting comes before any qualification. An exceedance keeps the qualification open and names the observables; it does not
  show that the startup is responsible. An incomplete run supports no pass;
- no branch permits a /128 run under unchanged R0 or a carry floor that is not registered;
- the 37 historical host′ exceedances (W4b-2k) stay historical exceedances.

**Errors of mine** (in addition to §7 and §9.6):
- I integrated the file at the named path from my earlier reading and did not read it again. It had been replaced. So §9.1–§9.6 integrate
  only the first review, and the second review's §2, §3, §4.2, §5 and §6 were missing until this section.
- §9.5 item 1 misdefined K′ as a host-cap change with every other setting kept.
- The scorer did not implement §13-10's control dependency, which my registration stated.
- §13-7 bound A to X by HEAD and status only, although A recorded the input hashes and the driver's. My registration and my code compared
  less than A recorded.
