# W4b-3f landed review (reviewer session, 2026-12-14)

**Reviewer:** the reviewer session (Claude, pids-5d), as the gate set by Arik on 2026-12-14. No Codex or Antigravity run was used.
**Reviewed:** `validation/sanity/W4b-3f_capture_tail__2026-12-14.md` at `f799e97`; `~/parflow-runs/w4b3f_a3/W4b3f_A.json`
(sha256 `2af12e5bb915430c...`, matches the record) and `W4b3f_B.json` (`9fb097f5a9da1550...`, matches).

## Verdict: accept. W4b-3f is closed. No correction to the record is required.

## What I checked, and how

1. **The residual series against the raw archive, by a path that does not use the driver.** For all 207 capture flags I read
   `m47.cap_resid_m3` from `~/parflow-runs/w4b3e/{A3,A1}/iterates.jsonl`, matched on (chunk, attempt, attempt id), and compared
   with the `E` arrays in `W4b3f_A.json`: 39 x 32 and 168 x 32 values, every flag with exactly 32 evaluations, largest relative
   difference 0.
2. **The statistics from the sealed arrays.** Recomputed from `E` and `H` in `W4b3f_A.json`: late rate median 0.950 (0.845 to 0.986)
   for A3 and 0.962 (0.920 to 0.987) for A1; non-increasing over evaluations 17 to 32 for 10 and 161 flags; labels 19 slow and
   20 contracting, 87 and 81; oscillating 23 and 0; scale labels 17 / 21 / 1 and 168; median E/H 1.94 and 117.9; terminal E
   1.01e-7 to 4.56e-7 and 2.57e-7 to 1.15e-6 m³. All equal the record's §3 and §4 (the record prints A1's maximum as 0.988; I get 0.987, a rounding difference).
   No flag has E at evaluation 32 at or above E at evaluation 24. The rate over the last four evaluations alone is below 1 for all 207 (maximum 0.978).
3. **The three scores** follow from those counts under the registered rules.
4. **Not checked:** the control populations (§6), the KINSOL counts and the pond ratios (§5), the B gate's test results beyond its
   recorded pass, and the code of `w4b3f.py`. These do not carry the result.

## Findings

1. **The result is sound and it is useful.** The capture iteration does not stall at these flags; it converges linearly at about
   0.95 to 0.96 per evaluation, against about 0.49 at the attempts that converged. Each evaluation is a full host chunk solve.
2. **Reading for the strategy (my judgment, not the record's claim).** A fixed-point iteration whose error falls 4 to 5 % per
   evaluation is working where the coupling map's contraction factor is close to 1. That is what a strongly coupled exchange
   looks like to a partitioned solver, and it agrees with the structural reading in `docs/strategy/2026-12-14-strategic-review.md` §2.
   The record's limits apply: these are secant ratios of a moving system, from one archive and two cases.
3. **The extrapolation in §0 is not a proposal.** A budget of 64 evaluations would, on the record's own assumption, still leave
   8 of A3's 39 flags and 86 of A1's 168, at twice the cost per flagged chunk. A larger budget is not an acceptable successor package.
4. **Note for the comparison of architectures.** Aitken relaxation is already on (`relax: aitken`) and the rate is still 0.95.
   At A3 the segment with the largest gap changes 5 to 26 times in the window, so a scalar relaxation has little to work with.
   Whether a Newton-type coupling removes the slow tail is the question that the monolithic arm of the proposed comparison answers
   directly; it should be answered there, not by another mechanism on this line.
5. **Process cost, for the record.** Three attempts: 9.2 h of gates for a reading of 1,384 s. Both failures were tooling
   failures, not results. All three predictions were made after the terminal values were known (the record says so in §7);
   scoring them added nothing. Under the protocol now in force (strategic review §6) a package of this kind runs with the
   tests of its own code and a smoke check.
6. **Debt carried forward.** U11's coverage stays lost until W4b-2r's R3 `overlandsum` files are regenerated. The 2-minute
   battery interval during B is disclosed and does not affect an archive reading.

## State after this review

No rung of the ladder changes (`STATUS.md` §3). The restart-sidecar line has no open package. No successor is registered until
Arik decides on the recommendation in the strategic review §5.
