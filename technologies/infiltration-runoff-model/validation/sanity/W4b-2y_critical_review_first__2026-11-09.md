# W4b-2y critical review — the frozen seed-rule comparison (landed)

**Reviewed:** 2026-11-09 at `1032812`

**Sources:** The [landed record](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2y_seed_rule__2026-11-09.md:1); the [registration and governing amendments](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-06-W4b-2y-seed-rule-prereg.md:455); the [preregistration review](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2y_prereg_critical_review__2026-11-06.md:1); the [W4b-2x carry audit and follow-through](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2x_crossed_chunk73__2026-11-05.md:320) and [landed review](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2x_critical_review__2026-11-05.md:1); the driver, tests and specified inherited helpers; the W4b-2y, W4b-2k and W4b-2x archives; and the local ParFlow 3.15.0 source.

All additional calculations and counterexamples below are **review diagnostics**, not newly registered experimental results.

## Recommendation

**Accept with corrections. Retain the registered reading—“change the rule,” R3, reason “R0 not admissible,” qualifier “at the rule’s predicted seeds”—and all eleven prediction hits.**

The numerical package survives reconstruction. All 104 cells are complete, all four identity controls hold, and every required clock and equivalence check reproduces. I found no landed construction, meter, response or arithmetic error that changes the reading.

The corrections are consequential but do not require repeating the replays:

- Repair the premise’s treatment of missing evidence: unread checks currently count as a holding premise.
- Complete the promised tests and correct two scoring edge cases.
- Remove the unsupported claim of a stored AC reading before A.
- Correct “smallest Φ of the passing rules,” several scope statements, and the account of what P8 establishes.
- Expand §7’s error list.

**I recommend K′ with M41′ unchanged at /64**, explicitly as confirmation of the existing coupled candidate. That recommendation rests on preserving the candidate and testing its coupled refinement, not on interpreting R0’s smaller Φ as demonstrated superior accuracy.

## 1. The stage JSONs and the numerical record agree

**Priority: high — verified.**

B’s JUnit file and JSON agree: **126 passed, zero failed or skipped**, comprising 33 W4b-2y tests and the five inherited suites. B, A and X record HEAD `81a45d4`, an empty run-path status and the same driver hash. The inspected code-tree diff since `4fac9dd` contains only the new driver.

The archive reconstruction establishes:

| Check | Result |
|---|---|
| A-I | Both 80-chunk R0 chains reproduce the written seeds, exact deck float strings, rungs, dump retries, counts and accepted steps. |
| A-II | Every entry of §13-1’s corrected table reproduces, including both stalls. |
| Admissibility | Exactly R1, R2 and R3. |
| A-III | All four far-pressure comparisons and all four sump-soil comparisons reproduce with zero difference. |
| X | Exactly 104 registered cells, in the prescribed order; all nine completeness predicates hold. |
| Identity | All 25 clauses hold across the four controls. |
| Premise | All 104 clocks agree; all five equivalence pairs agree exactly. |
| EX | Reproduces in memory, excluding its newly measured execution duration. |
| Predictions | All eleven groups, containing 156 clauses, reproduce as hits. |

I rebuilt every meter, stopping-norm check and pond/water trajectory from the dumps: **10,316 accepted steps**, no failed solve, and no differences from X. The largest relative L2 reconstruction discrepancy is `1.0093e-9`; the largest source reconciliation discrepancy is `3.3307e-16`.

The controls reproduce these endpoints:

| Control | End sump pond, L | End R water, L |
|---|---:|---:|
| I73-32 | 0.436900235085 | 47.077779401458 |
| I74-32 | 0 | 46.332384967142 |
| I73-16 | 0.328883418740 | 46.969778586999 |
| I74-16 | 0 | 46.353325039703 |

Their end-pressure arrays equal the corresponding booked dump arrays exactly; their booked-log reconciliations also hold. See [archived identity results](/Users/arik/parflow-runs/w4b2y/W4b2y_EX.json:22665).

**Action:** Retain the numerical results and immutable stage files. Record corrections and any repaired archive reading in a separate review supplement.

## 2. The clock and the /128 stall are correct under the model’s assumptions

**Priority: high.**

The implemented arithmetic follows the relevant source:

- growth before the first solve, then minimum and maximum clamps;
- the two strict dump comparisons;
- advancement of the dump index after a successful dump;
- terminal clipping below both `MinStep` and `TIME_EPSILON`;
- rollback and halving after failure, with the small-increment error;
- print/parse conversion before carrying the last step.

See [clock and acceptance implementation](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2y.py:162), [ParFlow’s dump test](/Users/arik/parflow/src/pfsimulator/parflow_lib/solver_richards.c:3141), [terminal clipping](/Users/arik/parflow/src/pfsimulator/parflow_lib/solver_richards.c:3210), and [host acceptance and retries](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:944).

An independently written source-clock reconstruction matched every printed time and step in the **4,083 booked steps** and the **10,316 replay steps** exactly. The printed carry matters: retaining unprinted precision would not reproduce the host’s chain.

`accepted` correctly represents the host’s printed-time acceptance for a clock that has completed successfully. It is not a replacement for `phase_complete` on arbitrary solver logs. Likewise, `clock` implements the failure-step arithmetic but does not simulate the complete nonlinear solver or its maximum-failure shutdown. Those limitations do not affect the failure-free chains being evaluated.

The R0 stall is real within that model:

1. At /128, chunk 62 uses seed and cap `14e-6 d`.
2. It takes 125 accepted steps; the last is printed as `4.336809e-18 d`.
3. Dump 1 prints the required endpoint, so the host accepts the attempt.
4. The tiny last step rounds to the base-unit seed for chunk 63.
5. Every one of the 16 rung/retry attempts writes `1e-6 d`.
6. Each dumps at printed time `0.003471625 d`, short of `0.003472 d` by `3.75e-7 d`, and is rejected.

R4 reaches the corresponding base-unit trap at chunk 0.

**This is a conditional host-behaviour prediction, not an observed /128 coupled stall.** No booked /16 or /32 chunk exercises a terminal step this tiny. A failed solve at that terminal step cannot simply halve again: the small-increment error intervenes, and the host can take another ladder path. Earlier nonlinear failures or a changed coupled chunk schedule can also change the carry chain.

The registered admissibility rule explicitly tests failure-free completion at /32, /64 and /128. Applying it symmetrically therefore justifies rejecting R0. It does **not** establish that R0 is unsuitable at /64 or that its pond offsets fail.

**Action:** Retain the state, but consistently say “predicted to stall under the failure-free fixed schedule.” “Not chain conditional” in EX means no X cell triggered that registered label; it does not remove the assumptions from an unrun /128 chain.

## 3. The interventions, meter adapter and far reader are appropriate

**Priority: medium — verified.**

At a fixed chunk, twin and cap, the decks differ only in `TimeStep.InitialStep`. Across caps, only `InitialStep` and `MaxStep` differ. Every deck equals the prescribed `replay_db(D, 1, 1)[0]` construction plus those assignments; controls change no step key. The host’s float construction and `repr` strings are preserved.

I verified all **1,664 staged input hashes** against the manifests and source archives. The fixed inputs agree across twins. `MinStep` and `ResidualTol` are unchanged. This is a clean frozen-input comparison.

The controls reproduce the booked solves through the registered replay construction. Their replay decks are not literally the original booked decks: replay printing and dump settings are intentionally different.

The adapter is correct: only the four controls receive `gates=True, booked=True`, the twin’s full ledger, and index 73 or 74. All other meters receive `NoLedger`; the complete reconstruction exercised those ungated paths successfully. See [adapter](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2y.py:562).

`FarReader` uses the shared `coupler_for` construction with the registered V4 keywords and switches. Its far-pressure operation is the coupled reader itself, including elevation interpolation. See [construction](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2y.py:988) and [Coupler._far_psi](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:812).

A-III’s exact agreement with archived `Psi_in` at chunks 74 and 75, together with inspection of this fixed geometric reader, is enough to trust its extraction of the replay endpoint vectors. It does not establish that those vectors would arise in a newly coupled history or that their differences are acceptable exchange errors.

The inventories are also kept correctly apart: R contains 95 cells and includes specific storage; sump-column soil water covers whole sump columns and uses saturation-based storage.

**Action:** Retain the design and reader. Keep the distinction between validating pressure extraction and validating subsequent coupled exchange.

## 4. Chunk 73 supports the offset reading, not convergence or an accuracy ranking

**Priority: high.**

The H32′ values below reproduce from unrounded endpoints:

| Rule | ε(/32), L | ε(/64), L | Φ, L | Δ, L | Screen |
|---|---:|---:|---:|---:|---|
| R0 | −0.011409314 | −0.007157593 | +0.004251721 | +0.012452381 | Pass |
| R1 | −0.048638409 | −0.015993460 | +0.032644949 | +0.040845609 | Fail |
| R2 | −0.048638409 | −0.015993460 | +0.032644949 | +0.040845609 | Fail |
| R3 | −0.010870273 | −0.003637420 | +0.007232854 | +0.015433514 | Pass |
| R4 | 0 | 0 | 0 | +0.008200660 | Pass |

R1 and R2 are genuinely identical solves at chunk 73. Their /32 offset and Φ both fail the inclusive `0.032 L` screen. R3 is the only admissible passing rule. The implementation’s state order, reason and cost tie-breaking agree with §13-6. See [derived quantities and screen](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2y.py:828).

The sampled curves are non-increasing, with `E=M`: approximately `0.0486384 L` at /32 and `0.0159935 L` at /64. Thus the predicted-seed qualifier is correct.

The base-unit sequence also reproduces. Its successive H32′ increases are:

`0.008200660, 0.010490975, 0.008462232, 0.005354819 L`.

The final increment determines `u`; the /512 base-unit versus cap-start difference is much smaller. “Readable” follows the registered rule, but the sequence is not demonstrated converged.

**Review diagnostics:**

- The /32-to-/512 base-unit increase is **0.032508686 L**.
- The /64-to-/512 base-unit increase is still **0.024308026 L**.
- R0’s /64 endpoint lies **0.031465619 L below** the /512 base-unit endpoint.

These are finite-reference differences, not error estimates. In particular, θ was registered as an offset screen; it must not become a convergence tolerance retrospectively.

The implications are:

- **Baseline:** The base unit remains a valid, explicitly chosen baseline for deterministic offsets even though its cap sequence is changing.
- **Ordering:** Every chunk-73 sampled value lies below the reference, and larger seeds lower the pond. The ordering check therefore follows directly; `C_R=|ε_R|`. It supplies no independent proof of accuracy.
- **H32′ versus K′:** This remains a legitimate comparison of the existing coupled candidate at two cap settings. It is not a pure cap-effect experiment, because the carry sequence regenerates.
- **Resolution:** This package does not establish that /64 resolves the rain-off transient.

The registered decomposition is exact relative to the base-unit pair:

`0.012452381 = 0.008200660 + 0.004251721 L`.

It is not a unique decomposition of numerical error.

R3’s Φ exceeds R0’s by **0.002981133 L** in H32′, almost identically in H16′. That is a reproducible numerical contrast. It should neither be dismissed because it is smaller than `u` nor promoted into an accuracy ranking. **`u` is not an error bar on Φ.** R3 also has smaller absolute offsets at both caps, illustrating why smaller Φ alone is not “better.”

**Action:** Retain the numerical statements with their baseline and frozen-input qualifications. Base the K′ recommendation on candidate continuity, not a claimed accuracy advantage of roughly 3 mL.

## 5. Chunk 74 is correctly descriptive, but its scale statements need tightening

**Priority: medium.**

The principal quantities reproduce:

| Quantity | Reconstructed value |
|---|---:|
| Largest rule offset in R water | `1.81546e-4 L` |
| Largest /32 far-pressure difference from same-cap base unit | `6.54403e-5 m` |
| Largest /64 far-pressure difference from same-cap base unit | `1.67498e-5 m` |
| /32 far-pressure distances from /512 reference | `5.86264e-4` to `6.56824e-4 m` |
| /64 far-pressure distances from /512 reference | `3.02965e-4` to `3.22978e-4 m` |

The stated rule-specific pressure differences reproduce. Segment 18, layer 0 is the maximum-magnitude location in **94 of the 104 nonzero chunk-74 vector comparisons**. This denominator counts comparisons, not 104 chunk-74 cells.

“About ten times” is defensible as an order-of-magnitude summary of the stated reference comparisons, but it is not a universal cap/seed ratio.

**Review diagnostic:** For the base-unit pressure vectors, the /32-to-/512 cap difference is about **9 times** the largest same-cap seed difference; /64-to-/512 is about **18 times**. The direct /32-to-/64 base-unit cap difference is only about **4.4 times** the largest /32 seed difference. Name the comparison when quoting a factor.

The non-monotonic R-water response and failed ordering checks are present in the reconstructed endpoints. They are not record corruption or a failed meter gate. They are reproducible features of these numerical schedules; this package does not determine whether tolerance effects or time-discretization effects dominate them. Calling them random noise would be unsupported, as would assigning them physical significance.

The record understates their scale slightly. Some adjacent /32 seed changes are of order `1e-4 L`, reaching approximately `1.78e-4 L`. The failed-ordering improvements over the base unit are approximately `3.82e-5` to `9.25e-5 L`.

The sump-soil range `285.6287–285.6296 L` and /512 value `285.6338 L` reproduce. The phrase “rises with the cap” should read **“rises as the cap is reduced.”** The twin difference in R water, approximately `−0.0178` to `−0.0183 L`, is an archived-input-context difference and is much larger than the local seed effects.

No pressure acceptance criterion was registered. Small pressure differences therefore cannot certify harmless coupled feedback. Chunk 74 also captures the previous pond for delivery in chunk 75; the prescribed source fixes that capture in these replays.

**Action:** Retain the descriptive findings. Use approximate maxima or outward-rounded upper bounds, state the cap comparison behind the ratio, and preserve the explicit refusal to conclude an acceptable coupled-exchange effect.

## 6. The premise has a genuine missing-evidence bug

**Priority: high — repair before reuse.**

[`premise`](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2y.py:805) rejects explicit clock differences and explicit false equivalences. It ignores unread clocks and `None` equivalences, then returns `holds=True`.

The stage wiring exposes this weakness because exceptions become unread evidence, while the state uses only `prem["holds"]`. See [EX clock and equivalence handling](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2y.py:1333).

**Review diagnostics, performed entirely in memory:**

- Making the required W4b-2x `C32/S16F16I16` comparator unavailable leaves that equivalence `None`, but the premise holds and the state remains “change the rule.”
- Making the deck unreadable for complete decision cell `c73_H32p_f64_s16` leaves its clock unread, but again the premise holds and the state remains “change the rule.”

Absence of a contradiction is not establishment of the registered premise. Worse, [U5 explicitly expects a `None` pair to be compatible with `holds=True`](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2y.py:472).

**The landed result is unaffected:** all 104 clocks and all five pairs are actually available and verified.

**Action:** Require a readable clock assessment for every complete cell and establishment of every required equivalence pair. Preserve the explicit failed-solve/chain-conditional treatment, but distinguish it from unread evidence. Add stage-level tests for both counterexamples and reread the existing archive without rerunning ParFlow.

## 7. The hits are honest; test coverage and scoring edge cases remain incomplete

**Priority: medium.**

All eleven landed prediction scores are correct. P3 contains 25 clauses, P4 contains 104 non-vacuous clauses, and P8 contains four. The numerical boundaries used for the landed reading are applied to unrounded values.

P8 nevertheless needs a more accurate explanation. Stage A establishes R0’s inadmissibility; it does **not** alone establish “change the rule, R3.” R3 must pass the numerical screen, and the named-rule and qualifier outcomes depend on X. If no admissible rule passed, the state would differ.

Thus P8 contains numerical evidence beyond stage A’s arithmetic, but its state is not independent evidence that R0 has excessive offsets. The predictions also overlap substantially; eleven hits are not eleven independent confirmations.

The tests-first chronology and the two expectation corrections are adequately disclosed in [§12-1(m)](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-06-W4b-2y-seed-rule-prereg.md:479). The corrections are justified:

- a second deadline read at 1,799 s leaves time to launch;
- I73-32 needs its registered W4b-2x pond clause.

Adding U10 after the code was appropriate. Its synthetic archive tests EX wiring, not an independent numerical clock oracle. Its after-code status is disclosed; the test-file opening claim that the tests were written before the code should be narrowed accordingly.

Coverage is substantial, but not complete:

- The new driver lacks the promised test driving a failed deck/input gate through its own `x_run`. W4b-2x’s test covers another function. My read-only diagnostic confirmed the new loop behaves correctly.
- U8’s exception test does not actually exercise the deadline-capped child branch despite its title. My diagnostic confirmed that branch stops subsequent launches.
- Boundary tests cover equality and the outside neighbour, but do not consistently cover the inside neighbour.
- The missing-evidence premise behaviour requires correction, not merely additional coverage.

Two scoring edge cases also depart from the written contract:

1. `reading` returns early on an unrelated failed prerequisite, suppressing the qualifier even when both chunk-73 curves are complete. Consequently P8’s qualifier becomes unread contrary to §12-1(f).
2. Numeric scoring checks do not reject nonfinite evidence as unread. **Review diagnostic:** a NaN P6 envelope scores a miss. Normal `derived` output sanitizes this, so it does not affect this archive.

See [reading’s early return](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2y.py:882) and [prediction scoring](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2y.py:937).

**Action:** Retain all eleven hits. Repair the edge cases and add the missing tests, including independent clause readability when the overall state is incomplete.

## 8. Conduct is supported except for the claimed AC reading before A

**Priority: medium.**

The archived evidence supports:

- AC before B and X, after both, and before and after every launch;
- the same executable hashes as W4b-2x;
- `OMP_NUM_THREADS=1` in every recorded child environment;
- HEAD `81a45d4` and clean run-path status;
- the required deadline reread after power, executable and provenance checks;
- all 104 launches comfortably before the deadline;
- fresh-directory and immutable-stage refusal logic.

X took **350.841 s**, with **249.215 s** summed child wall time. The smallest recorded time remaining before launch was approximately **1,456 s**; every child allowance was 600 s. Calendar timestamps and process durations are kept separately.

However, [record §1](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2y_seed_rule__2026-11-09.md:64) says AC was read before A. There is **no power reading in A’s JSON or [stage log](/Users/arik/parflow-runs/w4b2y/stage_A.log:1)**, and [`stage_A`](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2y.py:1175) never calls `power`.

This is an unsupported record claim, not evidence that A ran on battery. The registration requires power reads before B and X and around launches; A launches nothing.

A smaller timestamp defect is that A assigns `started_at` after `a_compute` returns. Its provenance timestamp and stage-log header are the actual available start records.

The files and refusal logic are consistent with fresh execution and no stage rewrites. They are not an independent forensic proof of every historical filesystem action.

**Action:** Remove or document separately the claimed pre-A AC reading. Correct A’s timestamp semantics in future code; do not fabricate a retrospective power entry.

## 9. Several claims need correction, and §7 is no longer a complete error list

**Priority: medium.**

The following changes are needed in the record:

- **“R0 passes with the smallest Φ of the passing rules” is false as written.** R4 passes with Φ = 0. Say “R0 has smaller Φ than R3,” or explicitly exclude the baseline rule. This occurs in both [§0](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2y_seed_rule__2026-11-09.md:35) and [§5](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2y_seed_rule__2026-11-09.md:136).
- **“Only the rules’ predicted seeds are within θ” is too broad.** R1 and R2 fail at their predicted seeds. Name R0 and R3, or describe the kept/named rule’s qualification.
- **“Option 1 … gains only the /128 admissibility” overclaims.** R3 also changes schedules and offsets at /32 and /64. The package does not establish all its coupled advantages or disadvantages.
- **“The twins barely differ” is supported for the matched chunk-73 pond curves.** It is not a general statement about their pressure fields or chunk-74 inventories.
- At common seed 64, the cap comparison remains a controlled `MaxStep` intervention. The first accepted step also changes because of clamping. Describe that mechanism rather than implying an additional independent seed change.
- Replace the overly absolute chunk-74 upper bounds with approximate values or outward-rounded bounds; correct the soil-water refinement direction.
- Correct the P8 explanation as discussed above.

The central claims remain supported when scoped properly:

- M41′’s predicted chunk-73 offsets and Φ are within θ.
- A cap-start rule contributes approximately θ to the frozen halving change relative to the base-unit pair.
- Reducing the cap from /32 to /512 moves the base-unit pond by approximately θ.
- Cap refinement has the larger chunk-74 pressure effect under the stated comparisons.

The quantities were registered; their descriptive interpretation need not all be labelled post hoc. The preference for option 2, the assertion about what option 1 “gains,” and any mechanism or general accuracy inference are post-result judgments and should be identified as such.

**Action:** Amend these statements and expand §7 to include the premise bug, scoring/test gaps, unsupported A-power claim and interpretation errors. Preserve the original disclosed registration and test-expectation errors.

## 10. Proceed toward an unchanged-M41′ K′ registration; reserve a floor for a separately defined remedy

**Priority: high.**

The second option in [§13-9](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-06-W4b-2y-seed-rule-prereg.md:668) is the better next step for confirming the existing candidate.

R0 passes this diagnostic’s numerical screen, and its /64 arithmetic chain completes. Nothing here compels replacing it before that confirmation. Conversely, the result does not qualify /64 in advance.

K′’s registration should require:

1. **An explicit candidate definition:** M41′ unchanged, host cap /64, all other candidate settings retained.
2. **The conditional clock prediction:** stage A’s full /64 chain—5,251 booked steps, no modeled dump retry, chunk-73 seed `16e-6 d`, chunk-74 seed `38e-6 d`, and 37 first steps at the cap.
3. **Actual clock reporting for every chunk:** carry, written seed, cap, first step, preceding/full step, terminal remainder, rung, retries and failed solves. Diagnose the first departure. If chunk lengths change, distinguish schedule departure from failure of the per-chunk clock arithmetic.
4. **The established coupled acceptance:** A1–A10, A6 at every endpoint, the rung rule, M40, strict M43, the meter, and the same 1,640 comparison keys, budgets and three states at b/3.
5. **Rain-off follow-through:** actual chunk-73 pond, chunk-74 capture and endpoint pressure state, chunk-75 delivery and exchange, and the subsequent coupled response. Frozen values are context, not scored forecasts.
6. **The finest-setting tolerance check before qualification.**
7. **The /128 limitation:** no /128 extension under unchanged M41′ without first addressing the predicted stall through a separately registered rule decision.

These requirements follow the retained [coupled follow-through](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-06-W4b-2y-seed-rule-prereg.md:423). A departure from stage A invalidates confirmation of that chain premise; it does not automatically invalidate a coupled run that satisfies its own acceptance.

No additional ParFlow run is needed to settle this review. The archive reconstruction has supplied the necessary numerical checks. Repairing the premise and scoring logic should be followed by an archive-only rereading, recorded separately.

A carry floor is a plausible later remedy, but “a floor” is not an algorithm until its value and placement relative to clamps, rung division and retries are specified.

**Review diagnostic:** Defining the pre-ladder carry as `max(R0 carry, 2e-6 d)` completes the modeled /128 chain and leaves all modeled /32 and /64 written seeds unchanged on this schedule. A floor of `8e-6 d`, by contrast, changes 16 /32 seeds, including chunk 73. These are arithmetic checks only.

That makes a small floor worth considering before a future /128 study; it does not demonstrate coupled acceptance or superiority to R3. It is neither necessary to test it with new solves before unchanged-M41′ K′ nor sensible to dismiss it forever.

**Action:** Register K′ as the unchanged-candidate confirmation. Keep a precisely defined floor as a separate future candidate, with its own contracts and required validation before use.

## Verification performed

- Read the registration, governing amendments, earlier reviews, landed record, driver, tests, inherited helpers and relevant ParFlow source.
- Checked commit chronology, the two corrected test expectations, U10’s addition, and the absence of shared code changes.
- Reconciled B’s 126 test results against the JUnit archive.
- Recomputed all 20 rule/fraction chains, A-I, every corrected A-II entry, admissibility, all listed caps and the /16 totals.
- Verified all 324 A input hashes, the driver hashes, all 104 decks, 1,664 staged input hashes and executable hashes.
- Independently reconstructed the printed clocks for 160 booked chunks and 104 replays.
- Rebuilt all 104 meters, norm gates, post-run gates and raw pond/water histories.
- Recomputed A-III, all endpoint far-pressure comparisons and sump-soil quantities.
- Reproduced EX in memory, including all identities, equivalences, derived quantities, labels and the reading; reproduced every prediction clause.
- Directly invoked 22 read-only unit tests and performed the labelled in-memory counterexamples and floor diagnostics. I did not rerun the complete suite, which creates test artifacts and launches test subprocesses.
- Used the repository’s `.venv/bin/python -B`. Far-reader disk writers and EX output writes were intercepted in memory; filesystem mutation and subprocess creation were blocked during those checks.

**No file was modified, created or deleted; no commit was made; no ParFlow or coupled run was launched.**
