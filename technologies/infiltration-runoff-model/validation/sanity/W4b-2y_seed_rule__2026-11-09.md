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
the smallest Φ of the passing rules**, and fails only the registered /128 admissibility test.

Predictions: **P1–P11 all hit** (§6). None is a miss and none is not scoreable.

**What this establishes** (local to chunks 73 and 74 and to the two archived input contexts, §13-6):
- **M41′'s predicted seeds are within θ at chunk 73.** At /32 its seed moves the end pond by −0.0114 L from the base-unit start, and at
  /64 by −0.0072 L. Its share of the /32 → /64 halving change is Φ = +0.0043 L, a third of that change (+0.0125 L).
- **A cap start would put about θ of seed effect into a halving.** R1 and R2 move the /32 pond by −0.0486 L and carry Φ = +0.0326 L.
  That Φ alone exceeds θ.
- **Uniformity over seeds is not established.** The pond falls monotonically as the seed rises, by 0.0486 L over the sampled /32 curve
  (seed 1 to the cap) and 0.0160 L at /64. So a seed near the cap at /32 would move the response by more than θ. Only the rules'
  predicted seeds are within θ.
- **The cap itself moves chunk 73 by about θ from /32 to /512.** At the base-unit seed, the pond rises at every halving: +0.0082,
  +0.0105, +0.0085, +0.0054 L (in total +0.0325 L). The last halving still changes it by 0.0054 L. The registered spread u = 0.0054 L
  is ≤ θ/3, so the reference reads "readable", but the sequence is not shown converged, and u is not an error bar.
- **The twins barely differ.** At equal seed and cap, H32′'s chunk-73 pond is 5.2e-05 to 6.2e-05 L above H16′'s. The two archived
  input contexts give nearly the same curves, as W4b-2x found.
- **At chunk 74 the seed hardly moves R's water or the far pressures; the cap moves both more** (§4). No conclusion is drawn on
  chunk 74's effect on the coupled exchange: no criterion is registered.

**What it does not establish.** Not the coupled behavior: the replays hold the exchange fixed, and a rule's own coupled history would
give other start states and sources. Not the other 78 chunks: R0's /64 chain starts at the cap in 37 of 80 chunks. Not accuracy: the
offsets are against the smallest registered seed, and the base-unit sequence itself is still changing at /512. Not a 0.292 d expectation
for K′.

## 1. Conduct

- **Power:** `pmset -g batt` read AC before B, A and X, after X, and before and after every one of the 104 launches. No battery
  deviation.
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
  then stalls at chunk 63: all 16 attempts write the base unit and dump short of the end. R4 stalls at chunk 0.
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
  At seed 64 the /64 cell starts at its cap, so this change mixes the cap with the start.
- **C_R equals |ε_R|** at both caps, because every sampled value lies below the reference: each larger seed is further from it.
- **The twin difference** at equal seed and cap is between +5.2e-05 and +6.2e-05 L (H32′ − H16′), at every chunk-73 cell.

### 4.2 Chunk 74 (descriptive; R's end water and the far pressures)

- **R's end water:** the offsets of every rule are at most 1.8e-04 L. E(/32) is 1.8e-04 L (H32′) and 1.5e-04 L (H16′); E(/64) is
  8.2e-05 L. The water is not monotone in the seed (variations of order 1e-05 L). The base-unit sequence falls at every halving:
  −0.0017, −0.0009, −0.0006, −0.0005 L. The reference is readable (u 0.0005 L). The ordering check fails at /64 (H32′) and at both
  caps (H16′), at the 1e-05 L level.
- **The far-pressure vector ψ_far** (19 segments × 4 band layers), against the base-unit cell at the same cap: at most 6.5e-05 m over
  the /32 curve and 1.7e-05 m over the /64 curve. M41′'s seeds move it by 2.5e-05 m (/32) and 3.8e-06 m (/64); R3's by 1.8e-05 and
  5.0e-06 m; R2's by 5.8e-05 and 1.7e-05 m. Against the /512 base-unit reference, the /32 cells differ by 5.9e-04 to 6.6e-04 m and
  the /64 cells by 3.0e-04 to 3.2e-04 m. So the cap moves the far pressures about ten times more than the seed. The largest difference is at
  segment 18, band layer 0, in 94 of the 104 nonzero comparisons.
- **The sump-column soil water** ranges 285.6287–285.6296 L over the H32′ /32 curve and rises with the cap: 285.6338 L at /512.
- **The twin difference** in R's water is −0.0178 to −0.0183 L (H32′ − H16′), an archived-input-context difference.

## 5. What it feeds (prereg §13-9, row "change the rule, R0 not admissible only"; Arik's call)

The registration gives two options for this state:
1. **A candidate registration with R3:** new /32 and /64 coupled runs (the rule changes the candidate), the full acceptance, then the
   tolerance check at the finest setting.
2. **K′ with M41′ unchanged at /64,** with the predicted /128 stall stated and a rule change required before any /128 run.

**My recommendation is option 2.** At chunk 73, M41′ passes the screen with the smallest Φ of the passing rules (0.0043 L against
R3's 0.0072 L). Its /64 chain is predicted to complete, so K′ can run under it, and H32′ stays the /32 member. Option 1 adds a new
/32 coupled run and gains only the /128 admissibility, which matters only if K′ fails its screen and a further halving is needed. If a
/128 run is ever registered, the rule must change first: R3 is the registered admissible candidate. A floor on M41′'s carry would
also remove the stall, but no such rule was tested here.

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
new physics.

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
