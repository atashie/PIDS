# W4b-2k pre-registration review

**Reviewed:** `docs/plans/2026-11-02-W4b-2k-host-tolerance-prereg.md`, at commit `93c2257d9bfdde4df68af0142af915f1ff615bea`.

**Recommendation: retain the experiment, amend the decision rules and reader requirements before building.** The local replays and three coupled arms are a useful, bounded next step. No additional numerical arm is needed for this package. The main changes concern evidence validity, interpretation of “causal,” prediction scoring, and enforcement of the promised runtime limit.

This is a prospective review. There is no W4b-2k implementation or run archive at the reviewed revision. I inspected the registration, inherited readers and tests, the integrated W4b-2h record, and its archived review supplement. Findings about future results below are counterexamples to the rules, not observed W4b-2k outcomes.

## 1. Keep the design and its limits

The package addresses the previous review's central requirements:

- H16′ and H32′ give a host-cap comparison at a common tighter tolerance.
- J2′ makes the **combined radial/network refinement** readable at that same tolerance; the old J2 − H16 result is not silently carried forward.
- H16′ − H16 and J2′ − J2 isolate the tolerance intervention at two accepted configurations.
- L32 and L16 hold each archived chunk's initial state and forcing fixed, helping separate local solver response from the coupled trajectory's feedback.
- Acceptance, endpoint A6, strict M43, complete finite OBS keys, and the distinction between a provisional candidate and confirmation remain intact.
- H32's unaccepted values remain descriptive. Neither a new reference nor convergence is claimed.

The registration's baseline numbers agree with the archived supplement: H32 has 2,723 booked steps, 2,006 one-iteration steps, and −2.737437980 L full residual, of which −2.728595652 L lies on one-iteration steps. H16 has 1,360 steps and −0.072443325 L. The existing norm reconstruction succeeds on both archives. The listed shared numerical paths are unchanged from `cf01aa8`.

Retain the chosen local-recovery and comparison thresholds. They are decision screens, not mathematical error bounds. Continue to distinguish passing the ×0.01 → ×0.001 sensitivity screen from establishing that ×0.001 is itself sufficiently accurate.

## 2. Make evidence validity precede every causal classification

**Priority: high; amend §§3.3–3.5 and U3/U4 before build.**

The supported branch requires accepted evidence and successful stopping-norm checks. The “not supported” and “mixed” branches require only that H32′ reached the end and was metered. This conflicts with §3.1's instruction that a failed deck gate makes every reading incomplete, and leaves other invalid-evidence cases ambiguous.

For example, L32 can read local recovery, while H32′ reaches the end with a 0.10 L residual but fails its norm reconstruction. The literal §3.5 table calls this “mixed.” It is an unresolved measurement/solver-check problem, not evidence of a coupled-feedback mechanism. A failed deck with a large residual similarly must not enter “not supported.”

Define a separate **valid balance evidence** predicate: correct intervention/decks; complete, finite meter coverage; reconciled step/log/dump counts and times; trustworthy solver statuses and tolerances; successful norm reconstruction. Check it before assigning a substantive balance result. Explicitly require this evidence for all coupled arms' new norm-based readings. Decide and document whether a failed required norm check also withholds candidate selection; I recommend that it does until explained.

Do not require A6 to pass merely to diagnose its failure. Valid evidence of a large residual can support “not supported” even when the run is unaccepted. Acceptance and diagnostic readability are different conditions. Conversely, neither a valid diagnostic nor a successful terminal residual overrides failed endpoint acceptance when selecting a candidate.

The §5 explanation of “mixed” also does not follow from the table:

| Hypothetical valid result | §3.5 outcome | What actually happened |
|---|---|---|
| L32 = 0.40 L in magnitude; H32′ accepted with 0.05 L | Mixed | Local recovery was partial; the coupled residual recovered strongly |
| L32 = 0.10 L; H32′ accepted with 0.40 L | Mixed | Both improved and the coupled run passed A6; only the stronger tenfold coupled criterion missed |

Neither means simply “the balance recovers locally, but not in the coupled run.” Replace that §5 sentence with the actual local state, coupled acceptance, residual reduction, and failed criterion. Prescribe a feedback diagnostic only when the observed discrepancy warrants it.

Use full-precision archived R0 values in code. The displayed 0.274 L and 1.369 L are rounded explanations, not alternative thresholds. Test exact threshold equality and adjacent floating-point values.

## 3. Harden the norm reader before promoting it to a gate

**Priority: high; confirmed implementation issue in an inherited diagnostic.**

The plan imports W4b-2h's `norm_check` unchanged. That helper was a descriptive supplement; it is not yet a robust eligibility test. In-memory calls against the reviewed code reproduced:

| Input | Current result |
|---|---|
| One all-zero closure vector and printed norm zero | `ZeroDivisionError` |
| A finite step followed by a closure containing NaN | `max_rel_l2 = 0`, `n_over_tol = 0`, a finite maximum norm, but `sum_L = NaN` |
| No steps | Zero tolerance violations and null maxima |

Thus a gate checking only `max_rel_l2 <= 1e-6` and `n_over_tol == 0` can miss a nonfinite step. The existing archive is finite and unaffected; these are prospective failures exposed by making the helper operationally decisive. See [norm_check](../../parflow/cases/w4b2h.py#L993).

Before reuse, require nonempty expected coverage, correct cell shapes, finite closure arrays and printed norms, nonnegative printed norms, and finite positive tolerances. Handle zero explicitly: an exactly zero reconstructed and printed pair agrees; a nonzero reconstructed norm against a zero print needs a defined outcome. Do not silently introduce a post-run absolute floor. Preserve the registered relative criterion for positive printed norms.

Also require `seq_ok` from the replay meter. `chunk_meter` and `_step_closures` use `step_sequence`, which falls back to printed, rounded times when exact reconstruction fails. Merely returning a meter does not establish an exact native-step balance. Validate each replay's own successful steps, counts, times, and tolerance before matching its closures to its log.

For coupled runs, take closures from their meter replays only after the meter identity checks pass, and reconcile those logs with the original booked solve histories. If a retry creates failed solver blocks, the inherited `kinsol_steps` raises; register either an explicit incomplete result or a tested mapping of successful solves to metered steps. Do not silently discard blocks or let an exception prevent the package record from being written.

Add tests for zero, NaN, infinity, empty/truncated coverage, a missing tolerance, an unreconstructed clock, and mismatched original/replay histories. An experiment-specific validating wrapper is acceptable; changing a shared helper should trigger the registration's broader test requirement.

## 4. Separate net-balance recovery from localisation of the mechanism

**Priority: medium; strengthen interpretation using the already planned outputs.**

The local intervention is useful, but it produces 80 independent trajectories, each restarted from its old chunk state. Their summed residual is an aggregate of local balances, not the domain balance of one continuous tighter-tolerance run. Call it that explicitly.

Further, a small signed sum does not by itself show that the previously dominant one-iteration errors disappeared. Opposite-signed errors can cancel. Reporting only the share carried by the **new** one-iteration steps can obscure the explanation: after tightening, many previously one-iteration steps may take two iterations and leave that category.

Keep the existing net-recovery gate, but distinguish two claims:

1. **Tolerance intervention supports balance recovery:** the registered local and coupled residual criteria pass with valid evidence.
2. **Recovery is localised to the previously identified steps:** paired evidence shows where the residual reduction occurred.

For the second claim, use the **original H32 one-iteration cohort** where replay step histories match. Report its old and new signed residual, the complementary cohort, and their contributions to the reduction. Also report positive/negative residual totals, the sum of absolute step balances, and cumulative balance at the existing endpoints. The meter already stores per-step `c_sum` and `c_abs`; distinguish the absolute value of each step's domain sum from the sum of absolute cell residuals.

Where clocks differ, retain the policy-intervention reading but label exact step attribution unavailable; compare matched chunk totals instead. There is no need to force identical clocks or add another arm.

The §3.5 label “causal supported” should mean the first claim unless the second is explicitly evaluated. It cannot uniquely establish that taking a second Newton iteration is the remedy, or distinguish that account from the effective absolute tolerance per unit time. Iteration counts should remain diagnostics.

Likewise, if L32 misses the half-reduction screen, say **“this tenfold tightening did not meet the registered local-recovery screen.”** Section 5's “the tolerance is not the lever” is too categorical: one tested tightening does not rule out other tolerance levels or interactions. The stopping decision can remain unchanged.

## 5. Preserve falsifiability of acceptance predictions

**Priority: medium; amend §3.9 and U8.**

“A prediction about a part that is incomplete … is not scoreable” is ambiguous because §3.2 defines completeness partly by acceptance. Applied literally, a completed run that fails A6 would make P5 unscoreable, although P5 predicts acceptance. W4b-2h correctly scored the analogous failed acceptance prediction as a miss; its inherited scorer explicitly handles it separately.

Register eligibility per prediction:

- P5 is a miss when readable evidence establishes a predicted acceptance/flag/rung/M40/M43/D condition failed. Reserve unscoreable for genuinely unavailable evidence or an arm not launched under the stopping rule.
- P6/P7 retain their reach-end eligibility, independently of acceptance.
- OBS and event predictions require the evidence needed by their own readers. A known failed clause remains a miss even if another clause is unread; unread evidence alone cannot establish a hit.
- P12 bundles a causal classification with coupled residual and iteration predictions. If L32 validly reads “no local recovery,” the causal-support clause has already missed, even though the coupled clauses are untested. Either split P12 into clause-level scores or explicitly report that known miss alongside the untested clauses. Blanket suppression of P5–P13 hides this distinction.

Include synthetic completed-but-A6-failed, stopped-before-launch, failed-deck, and mixed-known-failure/missing-evidence cases. A missing E-stage output after an early stop must not suppress the local result or terminal summary.

## 6. Enforce the aggregate replay cap; inherited helpers do not do so

**Priority: medium; implementation requirement before launch.**

The registration promises a 30-minute limit for L and reuses `_replay_arm` unchanged. That helper loops through chunks, gives each `run_replay` its default 600-second timeout, and continues after an incomplete chunk. It has no aggregate deadline. Across L32 and L16, the per-chunk limits alone permit approximately 26.7 hours, excluding overhead.

Likewise, inherited `stage_M` computes `cost_limited` after its replay loop finishes. That labels overspending; it does not stop it. See [replay loop](../../parflow/cases/w4b2q.py#L983), [per-chunk timeout](../../parflow/cases/w4b2q.py#L131), and [meter stage](../../parflow/cases/w4b2h.py#L578).

Have W4b-2k enforce the L-stage deadline, including both replay sets and the intended metering/norm work. Bound each child by remaining time, stop launching further chunks when exhausted, terminate the relevant child process tree on timeout, and write an immutable incomplete record with completed coverage. State the corresponding aggregate meter limit explicitly. Test this with a fake clock and child process; no native timing experiment is necessary.

The estimated cost is plausible but its explanation is too strong. H32 costing only 4% more than H16 does not establish that network/radial integration dominates: H32 also used far fewer Newton iterations per host step. Keep the estimates provisional and the concurrent/solo timing distinction.

## 7. Practical sequence after amendment

1. Commit the interpretation, evidence-precedence, scoring, and deadline amendments before build. Keep the arm set, physics, comparison keys, thresholds, and A6 unchanged.
2. Implement and test the driver, including stage-level invalid-evidence cases and the norm-reader edge cases above. Preserve immutable terminal records for early stops.
3. Run B, then L. Interpret its result as the registered aggregate local-balance screen, with cohort and cancellation diagnostics alongside it.
4. If eligible, run the three coupled arms once each and meter them. Publish the four comparisons, candidate, tolerance status, acceptance failures, and balance explanation separately.
5. Choose the next package from those results. A successful result supports a provisional setting and a finite same-schedule screen. Joint confirmation, a finer tolerance check where needed, and the intended coupling schedule's qualification remain separate decisions.

No extra tolerance level, solver change, physics change, or ladder run is needed to resolve these pre-registration issues.

## Verification

- Inspected the registration, parent record/review, relevant driver/replay/norm/scoring code, tests, and commit history at `93c2257`.
- Checked the archived H16/H32 review supplement's balance, iteration, norm, and log-reconciliation values; confirmed the listed shared numerical paths have no diff from `cf01aa8`.
- Exercised the norm-reader zero, nonfinite, and empty cases in memory. No archived result was altered.
- Ran `.venv/bin/python -m pytest network/tests/test_w4b2h.py network/tests/test_w4b2j.py -q -o addopts='' --basetemp=/private/tmp/w4b2k-prereg-review-tests`: **34 passed in 138.79 seconds**. These inherited tests do not cover the newly demonstrated norm edge cases.
- Created only this review document. No implementation edits, native ParFlow runs, meter replays, commits, or pushes.
