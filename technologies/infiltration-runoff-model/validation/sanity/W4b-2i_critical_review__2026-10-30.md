# W4b-2i critical review — the inner integrators (landed)

**Reviewed:** 2026-10-30 at `e571ead`

**Sources:** [Landed record](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2i_inner_integrators__2026-10-29.md); [preregistration, including governing §9 and §8 deviations](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-10-29-W4b-2i-inner-integrators-prereg.md:373); [prereg review integration](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2i_prereg_review_integration__2026-10-29.md); [prereg critical review](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2i_prereg_critical_review__2026-10-29.md); tests at `a15184e` and their changes in `650e483`; the implementation cited below; every `W4b2i_*.json`, the five run directories and four meter archives under `/Users/arik/parflow-runs/w4b2i/`; and W4b-2v’s W′, S1, S2 and associated readings.

All recomputations and synthetic counterexamples below are **review diagnostics**. They do not amend the registered thresholds or replace the original archives.

## Recommendation

**Accept with corrections.**

The landed numerical readings reproduce: the actual W″ identity passes, its M40 counts reconcile, all four arms pass the registered sensitivity screen, and all 14 predictions are hits on the archived evidence. I found no numerical discrepancy requiring these runs to be repeated.

However, **the amended M40 gate is not enforced by the driver**, and two M40 field conventions need correction or explicit clarification. The tests miss these defects. Several sentences also need narrowing, particularly “each arm is one twofold step,” the interpretation of equal step counts, and permission to carry H2’s result into future fine-schedule configurations.

Required corrections are:

1. Enforce M40’s registered reconciliation in W″’s gate and P2; expose each arm’s reconciliation explicitly in its validation record.
2. Correct `n_cap_att` and document the restored dry-model proposal convention.
3. Add the missing negative and lifecycle tests identified below.
4. Correct the wording without changing the landed numerical categories.
5. Register the next experiments around common physical inner-step controls, controlled restart boundaries and verified event localization.

Preserve the existing JSONs. Any corrections belong in a versioned supplement and subsequent implementation.

## 1. The driver does not enforce the complete amended identity gate

**Priority: high.**

The registration makes M40 reconciliation part of **W″’s gate**, including reconciliation against W″’s own checkpoints and W′’s checkpoint differences. See [prereg:513](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-10-29-W4b-2i-inner-integrators-prereg.md:513) and [prereg:527](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-10-29-W4b-2i-inner-integrators-prereg.md:527).

The implementation records those checks but does not gate on them:

- `same_identity()` combines records, series, checkpoints and natives only. The M40 arrays’ presence is checked, but their contents are exempt. [w4b2i.py:157](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2i.py:157)
- `_wpp_passed()` checks only `identity.pass_`. [w4b2i.py:403](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2i.py:403)
- E likewise admits the package using only that Boolean. [w4b2i.py:608](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2i.py:608)
- P2 adds M38 coverage and magnitude, but still omits M40 reconciliation. [w4b2i.py:691](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2i.py:691)

**Review diagnostic:** I copied W″’s stage record in memory and changed both `M40.reconcile.pass_` and `M40.reconcile_ref.pass_` to `False`. `_wpp_passed()` still admitted it, and P2 still scored a hit.

This is a real enforcement defect, not a hypothetical disagreement about terminology. The required checks happen to pass in the landed archive, so the actual reading and P2 remain supported independently.

The other arms’ M40 results are also stored separately from their A records; inherited acceptance does not inspect them. That falls short of the amendment’s promised placement in “every arm’s A record.”

**Action:** centralize the complete W″ gate and use it consistently before launches, E and prediction scoring. Require M40 presence and both reconciliations, with the expected coverage. Include each arm’s own reconciliation explicitly in validation. Add tests where numerical identity passes but M40 is missing or fails.

## 2. M40 captures the booked state on the inspected paths, but its schema is not entirely as registered

**Priority: medium.**

The central bookkeeping design is sound for the current execution paths:

- Logs attach before the feedback/halving loop, so work from rejected attempts survives until the next accepted chunk.
- Model restores mark the log; `_m40_commit()` selects the marches after the last restore.
- Corrections mark their restore and retain the preceding proposal.
- The WL prepass is relabelled before restoration.
- M35 copies receive separate diagnostic logs.
- Commit precedes the normal stop check; detachment precedes the terminal checkpoint.

See [coupler.py:1081](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1081), [coupler.py:1340](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1340), [coupler.py:1444](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1444), [coupler.py:1617](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1617), [coupler.py:1875](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1875), and [coupler.py:2059](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:2059).

**Review diagnostic — checkpoint reconciliation:**

| Archive | Entries checked | Booked wet steps | Booked dry steps | Retained failures |
|---|---:|---:|---:|---:|
| W″ | 3,040 | 97,546 | 97,546 | 0 |
| R | 3,040 | 194,806 | 194,807 | 0 |
| N | 3,040 | 97,546 | 97,546 | 0 |
| Q | 3,040 | 97,546 | 97,546 | 0 |
| H2 | 12,160 | 389,346 | 389,336 | 0 |

Every check passes, including the final chunk, `dt_out` and the step-length sum. W″ also reconciles against W′’s checkpoints.

W″’s wet roles reproduce as 1,193 contact, 307 flux and 20 replay marches; its dry roles are 1,520 contact marches. The reported other-work counts—507,884 contact, 39,488 flux and 2,752 replay steps—also reproduce. The archive exercises neither prepass nor M35 diagnostic-copy work; those branches rely on the mock tests and source inspection.

Two schema issues remain.

**First, `n_cap_att` excludes truncated attempts.** The registration distinguishes accepted, untruncated `n_cap` from attempted cap-bound steps, failures included, in `n_cap_att`. The implementation applies `and not s[3]` to both. [prereg:502](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-10-29-W4b-2i-inner-integrators-prereg.md:502); [radial.py:75](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/exchange/radial.py:75).

**Review diagnostic:** a synthetic log with three cap-bound attempts, two also truncated, reports `n_cap_att = 1` rather than 3. This does not invalidate P5, which uses `n_cap`, or the reconciled booked counts.

**Second, the dry proposal convention needs an explicit exception.** The registration says the proposal is NaN where the booked march is the contact march. Yet restored dry models retain a finite proposal while their booked role remains contact:

| Archive | Such dry-model entries |
|---|---:|
| W″ | 327 |
| R | 327 |
| N | 327 |
| Q | 328 |
| H2 | 1,264 |

The implementation deliberately preserves these preceding dry marches, and the test explicitly requires them. [coupler.py:1633](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1633); [test_w4b2i.py:684](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2i.py:684). This is useful information, but it does not follow a literal role-based reading of the promised NaN convention. At minimum, that convention is ambiguous and needs correction.

For M40-off, I found no change to numerical state or control decisions, and no M40 arrays are written. The off/on mock comparisons and historical W″ identity provide substantial evidence. A blanket claim that **all outputs** remain byte-identical would nevertheless be too strong: `run_coupled()` unconditionally adds four provenance fields to its returned summary. [w4b_ladder.py:1263](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b_ladder.py:1263).

**Action:** correct future `n_cap_att` aggregation; label the landed field’s actual meaning in a supplement. Explicitly define restored dry-model proposals and their accounting. State numerical/default identity separately from additional provenance. Do not rewrite the archives to conceal these distinctions.

## 3. The identity, M41′, M42 and rung wiring are otherwise correct; the tests still leave material gaps

**Priority: medium.**

**Review diagnostic — W″ identity:** the registered comparison reproduces:

- 271 iterate records and the complete `iterates.json` header;
- 56 pre-existing `coupled.npz` keys, with exactly the four named M40 additions and only `ledger.wall_s` excluded;
- exactly c0001–c0081 on both sides, equal in content;
- 271 native decks and all 271 corresponding `press.00001` files, byte-equal.

`iterates.jsonl` is excluded as registered, rather than compared under a relaxed rule. M38 covers all 80 chunks, with maximum absolute discrepancy **1.1384×10⁻¹⁷ m³**.

The checkpoint comparator itself requires equality to the reference set, rather than independently hard-coding c0001–c0081. I separately verified the actual expected set on both archives. [w4b2i.py:147](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2i.py:147)

**M41′ is the registered construction.** The start is clamped once before the ladder; the same rounded cap reaches every rung and dump retry; MinStep retains its existing rounding/floor rule. `None` preserves the old arithmetic. [parflow_host.py:929](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:929)

I checked the archived deck controls for every native evaluation in all five runs. They agree with the specified cap and MinStep rules. All actual runs used rung 0; native evidence therefore does not exercise the other rungs or retries.

**M42 is wired correctly.** `None` leaves the Coupler default intact, 40 is forwarded, and invalid integer settings are rejected. The water-limited network solve uses `dt / self.substeps`. [w4b_ladder.py:1088](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b_ladder.py:1088); [coupler.py:1105](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1105)

**The rung rule applies to all four arms.** `_as_v` redirects the imported reader’s stage and meter lookups and restores its globals in `finally`; the wrapper then recomputes readability using that arm’s accepted rung-2 chunks. [w4b2i.py:330](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2i.py:330)

**Review diagnostic:** injecting a rung-2 chunk ending exactly at the second endpoint made that endpoint and every later endpoint unread on R, N, Q and H2, while preserving readability at the first endpoint. The scoped reader view also restored correctly after an injected exception.

The two post-commit test fixes were legitimate:

- U11 changed an invalid chain kind, `"fo"`, to the actual `"rc_fo"` construction.
- U12 corrected the expected wet role for a case with positive proposal and zero accepted exchange. Flux re-advance is the correct booked path. The replacement added assertions establishing those premises; it did not merely remove the failing assertion.

See [test_w4b2i.py:304](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2i.py:304) and [test_w4b2i.py:645](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2i.py:645), and the `a15184e..650e483` diff.

The suite is substantial, but “U1–U16 passed” should not be treated as exhaustive coverage:

- There is no negative test connecting failed M40 reconciliation to the launch/E/P2 gates.
- There is no targeted M40 halving-and-acceptance test or stop-plus-terminal-checkpoint test. `_cks_list()` manually appends the final state; it does not test the terminal callback.
- U14 tests helper functions, not the actual acceptance wrapper. Looking for the word `"attempts"` in source is not a behavioral test of discarded attempts.
- U11 checks constructor plumbing, rather than observing the solver’s requested timestep.
- The truncated cap-attempt case is absent.

**Action:** retain both test corrections. Add focused tests for these missing contracts before reusing the driver. The archived B results are credible—20 U tests, 680 network passes plus the two registered xfails, and 207 cases passes—but they did not catch the gate defect.

## 4. The arm readings reproduce; counts and budget ratios need precise interpretation

**Priority: medium.**

**Review diagnostic — OBS recomputation:** all **7,200** serialized OBS records reproduce, including values, differences, categories and closure terms. Each arm has 1,640 comparable items within budget and 160 non-comparable items. Acceptance A1, A2 and A4–A9 reproduces on every arm.

| Arm | Largest e/τ | Location | Largest e/b | Items > 0.01 τ | Items > b/2 |
|---|---:|---|---:|---:|---:|
| R | 0.000498987 | depth, row 18, 0.333316 d | 0.004491 | 0 | 0 |
| N | 0.100145879 | depth, row 18, 0.166656 d | **0.901313** | 423 | 86 |
| Q | 0.053162140 | depth, row 0, 0.291650 d | 0.478459 | 165 | 0 |
| H2 | 0.016681932 | (iv) out/net, 0.208320 d | 0.150137 | 42 | 0 |

Thus **“N within budget at 0.90 b” is correct**. Its remaining slack is approximately **0.099 b**, or 9.9% of the budget. Calling 0.90 b its “margin” is imprecise. Its 86 items above b/2 are exactly 46 depth rows, 38 V_F rows, and the two stated exit totals.

The step claims also reproduce:

- R’s wet/dry totals equal S1’s exactly. More strongly, pairing S1’s half-chunks reproduces R’s counts in **every one of the 3,040 model entries**.
- R and Q have the same accepted host step tables as W′ on all 80 chunks.
- N’s 80 tables equal the failure-free clock at the logs’ printed precision: **673 steps**. Thirteen chunks take fewer steps than W′, but none has a larger maximum step.
- H2’s 320 accepted host tables equal S2’s, with **1,193 steps**.

Equal counts are not equal integration histories. R does not insert S1’s intermediate boundary update, and the six odd coarse chunks still have the registered nominal-cap discrepancy. The record’s inference that R doubled resolution “as S1 did” should explicitly refer to the **cap and counts**, not the complete march. [record:109](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2i_inner_integrators__2026-10-29.md:109)

There is also a plain wording error in §0: **“Each arm is one twofold step past its base” is false.** R and Q apply twofold nominal refinements; N applies the registered chunk/8 cap policy; H2 tightens tolerance tenfold. [record:40](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2i_inner_integrators__2026-10-29.md:40)

**Action:** retain the numerical tables and categories. Replace that sentence with “Each arm tests one finite perturbation of its base; none is a convergence study.” Qualify R’s history comparison and describe N’s remaining slack correctly.

## 5. H2 supports the narrow sensitivity claim, not blanket tolerance approval for future fine arms

**Priority: medium.**

**Review diagnostic — cumulative host residuals, mL:**

| Endpoint (d) | S2, ×0.01 | H2, ×0.001 |
|---|---:|---:|
| 0.083328 | −76.072 | −7.029 |
| 0.124992 | −138.192 | −10.071 |
| 0.166656 | −205.337 | −12.253 |
| 0.208320 | −239.427 | −13.307 |
| 0.249984 | −282.999 | −14.228 |
| 0.291650 | −285.279 | −14.485 |
| 0.333316 | −288.789 | −14.570 |
| 0.374982 | −301.283 | −15.412 |

These reproduce the record. Both arms pass their own A6 checks at every endpoint. The terminal residual decreases approximately **19.55-fold**, while the largest comparable response is **0.016682 τ**. H2’s terminal subsurface intake is **0.335406 L**.

The unchanged host step tables substantiate the claim that tightening cost Newton work rather than additional host steps. Accepted-run Newton iterations rise from **2,352 to 2,804**; the record’s **8,389** is work across all H2 evaluations.

The interpretation in §0 and §3.4 is appropriately limited: low sensitivity to this tightening on this schedule, construction and window; no convergence claim; residual reduction reported separately from success criteria.

The sentence allowing future “fine arms” to run at ×0.01 is broader than this evidence. H2 holds S2’s other settings fixed. It does not test ×0.01 after combining R, N and Q, changing restart policy, or introducing another schedule. [record:190](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2i_inner_integrators__2026-10-29.md:190)

**Action:** retain ×0.01 as a supported candidate for the tested S2 configuration. For the next configuration, register a common tolerance across compared arms and verify its sensitivity on the intended fine configuration. Choosing ×0.001 is reasonable, but this package neither proves it converged nor makes it universally necessary.

## 6. The attribution and event statements mostly respect their limits; “essentially none” is too sweeping

**Priority: medium.**

**Review diagnostic — attribution:** all 616 selected items reproduce, with complete coverage for both ρ and ρ₃.

| Quantity | Median | Interquartile range |
|---|---:|---|
| s_R | −0.00003422 | [−0.00011224, approximately 0] |
| s_N | −0.02525015 | [−0.03694264, 0.00415599] |
| s_Q | 0.00093544 | [approximately 0, 0.02407531] |
| ρ | 1.02531167 | [0.99558967, 1.03699701] |
| ρ₃ | 1.01425882 | [0.99677398, 1.02300639] |

The sign counts—154, 214 and 426 agreeing with S1—and maximum absolute shares—0.000615, 0.252825 and 0.043696—also reproduce. Grouped total-observable median ρ ranges from **0.935748 to 1.074782**.

The phrase “reproduce essentially none of S1’s change” is defensible as a loose summary of the typical ratios and the largest S1 responses. It is too sweeping as a statement about every selected item: N reaches approximately **−25.3% and +24.4%** on some P rows. The record supplies those exceptions immediately beforehand, but the concluding sentence should not erase them. [record:171](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2i_inner_integrators__2026-10-29.md:171)

More fundamentally, these are different interventions from subdividing the schedule. Small separate responses cannot exclude schedule-dependent inner integration effects or interactions. The signed ratios are not fractions of physical error, explained variance or causal contributions.

**Review diagnostic — events:** all **320** event records and all paired-bracket records reproduce.

| Arm | Point-time within budget | Jointly censored | Paired within budget | Paired unresolved |
|---|---:|---:|---:|---:|
| R | 57 | 23 | 42 | 15 |
| N | 57 | 23 | 42 | 15 |
| Q | 57 | 23 | 42 | 15 |
| H2 | 60 | 20 | 60 | 0 |

Every both-observed detection-time difference is zero. The 15 unresolved items are precisely E1 depletion rows 0–2 and E2 depletion rows 0–11. Their paired readings equal W′’s self-comparison item by item.

The record correctly identifies an observation-resolution limit and explicitly refuses to equate identical detections with identical crossings. Retain that distinction. “Not a response of the arms” is valid for the **existence of this unresolved label**, not a finding that the underlying crossing times did not respond.

**Action:** replace “essentially none” with a statement about small typical signed responses, while retaining the larger P-row shares. Carry the 15 unresolved timing items into the next decision criteria explicitly. Do not treat a package’s point-time “within budget” label as resolved timing accuracy.

## 7. Conduct is consistent with the registered deviations; the meter launch guard needs completion

**Priority: low.**

The battery departures were disclosed before the affected launches:

| Stage | Deviation commit time | Recorded launch power |
|---|---|---|
| B | `05b4b29`, 19:07:30 | 19:07:39, battery 56% |
| W″ | `c7cf807`, 19:53:14 | 19:53:18, battery 36% |

B ended on battery at 36%. W″ ended on AC at 42%. R, N, Q and H2 all recorded AC at launch and completion. Their launch charge was 43%; their completion readings were respectively 67%, 57%, 57% and 77%. The record’s parenthetical “43%, charging” should clearly refer to launch. [record:46](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2i_inner_integrators__2026-10-29.md:46)

The quoted instruction explicitly acknowledged the pending connection to power, and each launch had its own previously committed deviation. I find no basis to call these concealed or improper launches. Power sampling establishes the source at the sampled times, not uninterrupted AC throughout execution.

The five stage records have `moved_aside: null`; no superseded directory is present. The driver’s freshness handling and write-once JSON guard are consistent with the claimed conduct. These are supporting evidence, not a forensic proof that no file was ever rewritten. [w4b2i.py:464](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2i.py:464); [w4b1f_loam.py:65](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b1f_loam.py:65)

One implementation hole remains: `stage_M()` records power but does not call `_power_gate()`, even though it subsequently launches native replay runs. Its `deviation` argument is unused. [w4b2i.py:555](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2i.py:555). All four landed meters recorded AC, so this caused no demonstrated conduct violation here.

**Action:** apply the prelaunch power rule to meter stages too. Preserve the distinction between launch/end snapshots and continuous monitoring. Keep concurrent wall times out of performance comparisons, as the record already does.

## 8. The proposed order is reasonable, but the next registration must control the comparisons more tightly

**Priority: high for the next package.**

A combined inner arm, then a restart diagnostic when a coupling-specific claim is needed, then a controlled schedule comparison is a reasonable dependency order. Merely running those labels in sequence will not isolate coupling.

**Action — require the following in the next registration:**

1. **Specify the combined arm exactly.** On K_fo, the natural first comparison is radial fraction 1/128, host cap `rnd(ΔK/8)` with the registered start clamp, and 40 network substeps, against W′/W″. Keep the host tolerance, interface rule and physical construction fixed. Score the full trajectory, all comparable items, closure and events—not only the selected 616 exceptions.

   Report the combined signed response alongside the sum of the three isolated signed responses. Their difference is a finite interaction diagnostic, not a causal decomposition.

   **Review diagnostic:** the largest absolute signed additive surrogate from R+N+Q is **0.097623 τ**, while the largest sum of their absolute responses is **0.149378 τ**, exceeding τ/9. Neither predicts the actual combined result. They show why separate passes do not supply a combined guarantee.

2. **Qualify the inner settings that will actually be used.** A combined pass against W′ is another finite sensitivity result. It does not establish convergence. Predefine any further combined refinement and its trigger, and check the intended combination on the fine schedule as well. N’s approximately 10% remaining budget slack is insufficient grounds for assuming interactions are harmless.

3. **Use common physical inner-step controls across schedules.** Do not apply 1/128, chunk/8 and 40 substeps independently to every finer chunk: that would refine all three inner integrators again while supposedly testing coupling.

   For illustration, on evenly split coarse intervals, preserving the combined coarse arm’s nominal resolutions would translate as follows:

   | Coupling interval | Radial fraction | Host cap fraction | Network substeps |
   |---|---:|---:|---:|
   | ΔK | 1/128 | 1/8 | 40 |
   | ΔK/2 | 1/64 | 1/4 | 20 |
   | ΔK/4 | 1/32 | 1/2 | 10 |

   This is an illustration, not approval of those settings. Prefer explicit physical-time targets tied to the common coarse intervals. Register odd-clock rounding, forcing boundaries, starts, carries and terminal truncations. Matching ceilings does not guarantee matching realized step histories; archive and compare those histories.

4. **Define what “restart-only” preserves.** Keep coarse coupling updates, contact/far updates, source fields and coarse-boundary bookkeeping fixed while changing host restart boundaries. Specify how source integrals, pending transfers, host state and timestep carry survive the subdivision.

   A restart experiment that also changes carry and boundary truncation measures that restart policy’s combined effect. Name it accordingly unless those additional effects are controlled. A subsequent coupling-update comparison should use matched host restart boundaries; otherwise it remains a coupling-plus-restart comparison.

5. **Compare successive schedules under the new controls.** At minimum, retain both coarse→half and half→quarter comparisons if making claims about a refinement trend. Recompute all items and signed differences. Existing S1/S2 are contextual evidence, not interchangeable controlled arms once inner settings change, and S2 remains a candidate rather than a reference.

6. **Register event localization now.** Preserve the coupling experiment while refining observation or localizing crossings. Inserting observation times as new coupling updates changes the treatment. Verify that added observation is numerically nonintrusive, specify first-crossing and censoring rules, and require paired brackets narrow enough to decide against the existing event budget. Endpoint interpolation alone is not a verified crossing locator.

The main limitations in record §0 are otherwise appropriate. Section §5 should remain a pathway to further diagnostics, not certification of W′’s inner settings or a declaration that the remaining sensitivity is coupling error.

## Verification performed

All work was read-only. I used repository `.venv/bin/python -B` checks with `PYTHONPATH=network:parflow/cases`; no test suite, ParFlow run, replay run or coupled run was launched.

- Confirmed HEAD `e571eaddf1e18df2f375641ff044822a55cebc7b`.
- Inspected the governing amendments, deviations, integration record, prior review, build diff and all 20 new test functions.
- Reproduced W″’s identity, exact checkpoint set, M38, all five M40 summaries/reconciliations, and W″’s reconciliation against W′.
- Recomputed the four raw arm readings and acceptance records.
- Reproduced all 7,200 OBS records, 320 event records, paired brackets, package parts and 616 attribution entries.
- Checked all five runs’ native totals, accepted step tables, rung records, failures and deck step controls.
- Recomputed M-I1 from archived replay pressures, accumulated overland/source dumps and step tables for all **560** metered chunks. Recomputed M-I2 from saved meter terms and the corresponding host ledger rows; every result matches.
- Checked the archived JUnit results and the two registered xfails.
- Exercised in-memory gate-failure, cap-count, bookkeeping and rung-boundary diagnostics.

**Review diagnostic — all 14 prediction scores:**

| Prediction | Recomputed result | Supporting reading |
|---|---|---|
| P1 | Hit | B: 20 U passes; 680 network passes and two registered xfails; 207 cases passes |
| P2 | Hit | Actual full identity and M40 reconciliations pass; M38 covers 80 chunks within tolerance |
| P3 | Hit | R and N complete, accepted, unflagged |
| P4 | Hit | H2 completes, accepted, unflagged, no rung 2 |
| P5 | Hit | Contact cap binds in 1,520/1,520 wet segment-chunks |
| P6 | Hit | R within budget |
| P7 | Hit | N within budget; maximum 0.901313 b |
| P8 | Hit | H2 within budget |
| P9 | Hit | N clock/log equality on 80/80 chunks; 673 steps |
| P10 | Hit | Complete 616-item coverage; median ρ = 1.025312 |
| P11 | Hit | Ed exactly zero; closure/reopening checks 30/30 on R and N, 31/31 on Q, 25/25 on H2 |
| P12 | Hit | Every metered endpoint below 1 L; maxima approximately 0.101 L on coarse arms and 0.335406 L on H2 |
| P13 | Hit | Q completes, accepted, unflagged, no rung 2 |
| P14 | Hit | Q within budget |

The record correctly discloses that P5 is largely an instrumentation check and P10 is not independent evidence alongside P6/P7. Fourteen hits do not constitute fourteen independent demonstrations of accuracy.

**No file was modified, created or deleted. Nothing was committed or pushed.**