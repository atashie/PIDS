# W4b-2n follow-up critical review and action plan — 2026-10-11

Reviewed at `9ea6bb6`, including the [updated record](W4b-2n_numerical_probes__2026-10-09.md), the changes since `5b84bde`, tests, and read-only archives in `/Users/arik/parflow-runs/w4b2n`. This supplements the [2026-10-10 review](W4b-2n_critical_review__2026-10-10.md); it preserves that review as the assessment of the original landing.

**Assessment: the integration materially improves the interpretation and diagnostic infrastructure. The revised numerical claims check out. Two remaining harness defects should be fixed, and the proposed water-limited contact needs a complete time-discrete specification before implementation. Proceed with a bounded diagnostic package, not a broad validation ladder.**

The latest commit adds analysis, corrections and code safeguards; it contains no new native experiment. W4b-2 still does not pass, and W5-i remains unreadable. Nothing in this review changes a registered result.

**1. What is now established, and which previous findings are resolved**

I independently recomputed the new branch-return counts from the raw iterate records. All 20 FO, 26 RC and 18 tighter-tolerance replay returns to the empty branch followed an Aitken weight at least one; every channel's trial volume was negative on those returns. This is stronger evidence for the observed route into the branch switch. It is still observational evidence, not a demonstration that an alternative relaxation rule solves the problem.

The full-vector lag-three distances reproduce §12.3. The later FO/replay attempts and all three RC attempts repeat to about 0.003%–1.7%; FO's first attempt and the tighter replay's first attempt do not show comparable vector repetition. Distinguishing the contact-branch pattern from a periodic full state is the right correction.

All seven per-part closure totals and absolute maxima in §12.5 reproduce directly from the NPZ arrays. The largest per-entry absolute residual is `1.62235e-14 m³`. All seven original JSONL archives equal their final JSON records. These checks support the bookkeeping conclusions, within the stated limitation that M28 measures the booked sub-model march rather than physical accuracy or conservation under changing partitions.

The following earlier concerns are substantially addressed:

- Non-finite terms, incompatible array shapes and overflowing closure totals are rejected. The earlier infinity and broadcasting examples now raise `ValueError`.
- The event stream durably saves completed evaluations during a failing first chunk. The new failure-injection tests exercise this, rather than only successful end-of-run equality.
- Stopped T runs no longer receive ordinary T2-books/T2-sub readings, and R1 now checks replay identity and stop status.
- Missing per-part maxima are reconstructed and explicitly acknowledged as an omission from the original registration.
- “No fixed point,” universal failure of halving, and allocation of the books defect to recharge have been withdrawn. The revised tolerance interpretation is appropriately limited.

Retain those corrections. There is no reason to repeat the original experiments merely to replace their archives with the new logging schema.

**2. Medium priority: a stopped baseline still produces an ordinary recharge comparison**

In [w4b2n.py](../../parflow/cases/w4b2n.py), `summary_of` checks all three T runs for T2-books, but at line 525 checks only the two tighter runs before computing T2-R. Its subtraction and denominator also use `T1`.

I reproduced this with the existing synthetic summary fixtures: mark only `T_fo_f1` stopped at `t = 0.4`, leave the tighter runs complete, and the output contains both:

- `T2_books.reading = "not readable (stopped)"`;
- `T2_R.reading = "the free-outlet deficit is not the host tolerance"`, with a numerical recovery ratio.

That compares a partial baseline against completed runs. Cost ratios also remain unqualified when operands are partial. The current experimental baseline completed, so this does **not** invalidate the archived result.

**Fix:** require every operand of a comparative reading to have reached its intended physical endpoint, with the required identity gate passed. Apply this to the factor-1 FO baseline and the source RC baseline as well as the tighter runs. Keep partial measurements separately. Use actual start/end times and configuration identity when making the next driver reusable; absence of a stop reason alone is weaker than positive completion evidence.

**Focused regression:** stop the baseline alone; fail baseline identity alone; supply mismatched endpoints. No comparative scientific gate should be read in any of these cases. Full-run cost comparisons should likewise be withheld or explicitly labelled partial.

**3. Medium priority: the new “commit” means interface acceptance, not completed chunk**

The per-evaluation stream fixes the original data-loss problem. Its commit semantics still need correction before downstream tools treat committed records as completed coupled chunks.

In [coupler.py](../../network/pids_network/sidecar/coupler.py), `_iter_commit` runs at line 1340, before `_readback` at line 1363, pending-volume updates, clock advance and chunk-series bookkeeping. With feedback that excludes the host, it also precedes the host advance. `_readback` can legitimately reject a clock mismatch, excess removal or negative capture.

I injected a readback exception in the first chunk of the existing mock chain. The reader returned **one committed record, zero partial records, and an exception end event**. No completed chunk had been returned. This does not discard the evaluation, but it contradicts the reader's description that a failed chunk is kept under `partial`.

**Fix:** distinguish an `interface_accept` event, which identifies the selected iterate, from `chunk_commit`, emitted after successful readback and bookkeeping. Alternatively, move the existing chunk commit to that point while retaining the iterate-selection information separately. An accepted but unbooked iterate is valuable diagnostic evidence and should remain visible as partial.

**Focused regression:** fail after interface acceptance but before readback completes; verify that the selected iterate survives without a chunk commit. Repeat for failure in a later chunk and preserve prior commits. Successful runs must still reconstruct the same retained iterates and numerical results.

Neither this issue nor the baseline-status defect warrants rerunning the old native experiments. Both are safeguards for the next diagnostic failure.

**4. High priority for the next registration: finish the water-limited contact's equations**

The proposal in record §12.7 is a good direction, but its complementarity statement is a conceptual outline, not yet an implementable scheme. Four choices remain consequential.

**Units and mass balance.** `A_k` includes starting storage and chunk-integrated transfers, so it is a volume. Existing `E` arrays are rates. Define whether the new capacity and accepted exchange are rates or integrated volumes, and write the segment balance explicitly. The inequalities alone do not imply `E = A` on an empty segment; that conclusion needs the balance and a specified endpoint state.

A useful bookkeeping convention, with every term below in m³, is:

`V_end = V_start + delivery + net_link_transfer - outlet - surface_return + soil_to_fill - fill_to_soil`.

This is an accounting template, not a proposed replacement solver. Define all transfers using the actual discretization, and include any additional represented storage change consistently.

**Signed exchange and local ownership.** Choose either signed net wall exchange or separate nonnegative directional wall transfers. If using net exchange, soil supply is already included in that net and must not also be added independently to availability. If splitting directions, book each once, including simultaneous inward/outward flow on different contact parts. “Returns” must distinguish soil-to-fill supply from network-to-surface loss. Link transfers and outlets depend on the network solve; availability cannot generally be prescribed independently of it. Retain the drywell counterexample to any chain-wide supply allocation.

**Which volume is complementary to capacity?** The present interface uses `V_mid = (V_start + V_end)/2`. A segment can begin ponded and empty before the chunk ends; its midpoint proxy stays positive even though infiltration becomes supply-limited during part of the interval. Conversely, a dry segment can begin ponding partway through a chunk. Applying a single instantaneous complementarity condition indiscriminately to midpoint storage and chunk-average flux can force the wrong branch.

Register whether the candidate resolves those events in network substeps, splits the chunk, or uses an explicitly justified implicit approximation. A valid endpoint formulation is possible, but it is a discretization choice whose timing error must be measured. Add **initially ponded depletion within a chunk** and **within-chunk onset of ponding** to the proposed tests; zero-volume steady supply tests alone will miss this problem.

**Capacity, moisture memory and flux distribution.** Capacity depends on the restored sub-model state and time interval as well as trial head and far pressure. Specify those dependencies and the flux-boundary solve used when supply limits infiltration. A successful scalar cap is insufficient if host layer sources, sub-model advancement and network exchange disagree. The zero-free-water layer weights and fringe inventory remain physical modelling choices. Measure gross directional transfers as well as net exchange so cancellation cannot hide a wrong distribution.

Accept a candidate only when nonnegative storage, local balance, contact admissibility and the host/interface residual all pass at the same retained state. Closure alone or zero flags alone is insufficient.

**5. Claude's pushback is useful, with one qualification**

I accept the wall-cost correction: the unconfounded 1.03× measurement is FO only. I also accept the clarification that an update with exactly `omega = 1` can reach zero; strictly greater than one is needed for the observed negative extrapolation.

The taper discussion improves the mechanism. Under sustained supply, if a stable attainable ponded equilibrium exists, a taper can eventually infiltrate the full supply after accumulating artificial storage. My earlier wording should not imply permanent loss of steady infiltration. However, finite storm windows, competing outlets and moisture-dependent capacity can change both timing and integrated infiltration. The equilibrium argument is not a guarantee for this coupled transient problem. Both reviews therefore support the same decision: prefer an explicit water-limited state, and treat an area taper as a separate physical regularization requiring a scale study.

**6. Practical pathway: isolate the cause before buying another ladder**

| Order | Bounded work | Decision / stopping rule |
|---|---|---|
| 1 | Fix baseline eligibility and chunk-commit semantics; add the focused regressions above. | A failure remains interpretable and cannot acquire a completed-run reading. |
| 2 | Fresh-process unchanged-physics RC checkpoint replay, with the new logger. | Require trajectory, ledger and window identity before comparing an RC candidate. The existing drywell checkpoint test only checks restoration. |
| 3 | Empty-transition map probe and one relaxation-only comparator. | Distinguish contact-branch inconsistency from the particular extrapolation path. If inconclusive, keep that conclusion rather than declare nonexistence of a fixed point. |
| 4 | Register and replay one fully specified water-limited candidate on FO and RC windows. | Require balance, admissibility, residuals and a bounded native-evaluation cost; then test depletion, rain-off and rewetting. |
| Independent | Archived event budget and featureless tolerance pair on common schedules. | Locate the recharge discrepancy and test numerical sensitivity without waiting for dry-loam repair. |
| After those gates | Small resolved first-wetting comparison, then complete dry-loam FO/RC and temporal refinement. | Establish physical accuracy and stability of the actual validation observables. |
| W5 restart | Common footprint control volume, routing mini-test, instrumented first sparse chunk. | Establish comparability and diagnose sparse directly before a dense/sparse ladder. |

For the map probe, separate two questions: hold far pressures fixed to measure the local contact discontinuity; then include the host response to test the coupled map. Do not confuse a root of the first with a fixed point of the second. Use restored chunk-start states throughout, and state the trial-volume range and evaluation budget in advance.

For the relaxation comparator, `omega <= 1` still permits the exact-zero branch transition. If the aim is to prevent that transition from a positive trial volume, explicitly test a strictly under-relaxed update. Retain the undamped residual and all state constraints; a small damped step is not convergence. Compare evaluation cost as well as flag counts. Do not tune a tiny positive storage floor until the test passes.

Keep pending delivery unchanged in the primary comparison. Any forcing-preserving subdivision is a separate intervention and must carry undelivered water forward conservatively.

The tolerance proposal should compare factors 0.1 and 0.01 on the **same** archived schedule for each geometry; the existing factor-0.1 controls used their respective coupled schedules. Check recharge/storage and exports as well as volume closure. A featureless plateau would justify a candidate setting, not establish convergence of the coupled case or resolved reference.

The event budget can start immediately from archives. Use matching physical footprints and storm/recession windows, include top-cell and network storage plus pending water, and count internal transfers once. Keep RC-minus-FO labelled a construction contrast. W5's accounting and routing problems remain independent of this contact repair.

**Verification and scope**

Independent checks covered the branch counts, lag-three vectors, all seven part-closure totals/maxima and original JSON/JSONL equality. Synthetic reproductions established the two remaining harness defects; the earlier invalid-input examples are now rejected.

Ran `.venv/bin/python -m pytest network/tests/test_w4b2n.py network/tests/test_w4b2.py network/tests/test_w5i.py -q -o addopts=''`: **98 passed in 179.36 s**. This includes the current summary's exact reproduction of the archived gates. No full-suite claim is made.

No native ParFlow experiment, implementation change, archive write, commit or push was performed. This follow-up report is the only repository change made for this review.
