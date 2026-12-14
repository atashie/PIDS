# W4b-2z pre-registration review — K′, the joint confirmation

**Reviewed:** `docs/plans/2026-11-09-W4b-2z-joint-confirmation-prereg.md`, at commit `957e87a`  
**Date:** 2026-11-10

## Recommendation

**Amend before building. Retain the experiment.**

The inherited K′ is correctly identified, and one unchanged-M41′ joint confirmation is justified under W4b-2y §13-9. Keeping K″ conditional on a valid K′ − H32′ pass is defensible. No additional frozen experiment is needed before this confirmation.

The registration needs concrete corrections to the clock reader and its states, the enforcement of provenance, the distinction between comparison validity and instrumentation, and the rain-off delivery report. These are implementation and interpretation amendments, not grounds for redesign.

## 1. F1–F8 substantially reproduce, with several qualifications

**Priority: medium.**

I checked the stated facts against the code, records and archives.

| Fact | Review finding |
|---|---|
| **F1** | The listed run path has no changes from `6c41a6f` to reviewed HEAD. From H32′’s launch, `w4b2k.py` has changed, but the nine construction/launcher functions identified by W4b-2m remain AST-identical. The actual launch HEAD was **`7e8adb1`**; `ad47951` was the driver implementation commit. Say “numerical run construction unchanged,” not that the entire path has been unchanged since launch. |
| **F2** | The archived H16′ and J2′ first decks are identical. H16′ versus H32′ differs in exactly `TimeStep.InitialStep` and `TimeStep.MaxStep`, with the stated values. Radial fraction and network substeps are not direct host deck keys. |
| **F3** | Recomputing R0 /64 reproduces the archived compact chain and summary: **5,251 booked steps, zero modeled dump retries, rung 0 throughout, 37 first steps at the cap, three seeds at the cap**, and the stated chunk-73/74 seeds, caps and counts. The same model passes A-I on all 160 booked H16′/H32′ chunks. Its conditional status is essential. |
| **F4** | H32′’s acceptance, corrected V, 3,040 M40 entries, strict M43, 2,723 booked steps, 5,784 Newton iterations, 73 one-iteration steps, residual, 35 exceptions and event counts reproduce. “One dump retry” describes the **booked chain**, not every native evaluation. |
| **F5** | Reapplying the screens reproduces host′’s 37 exceedances, maximum **0.558500673 b**; the other-endpoint maximum **0.328860471 b**; rn′ maximum **0.239877924 b**; and tol32 maximum **0.005811626 b**. The tolerance maxima quoted as “at most 0.0058” and “at most 0.011” are rounded approximations, not literal upper bounds. |
| **F6** | The window rows reproduce: chunk-73 end ponds **0.328883419 L** and **0.436900235 L**, their removal in chunk 74, and H32′ − H16′ trench volume **+0.093054482 L** at chunk 75’s end. The capture/delivery interpretation is supported by the iterate archive. |
| **F7** | The archived frozen R0 increment is **0.012452381 L**; the base-unit /64-to-/512 increment is **0.024308026 L**. The approximately 0.062 b and 0.160 b projections have the stated frozen-context limitations. Keeping them out of the forecasts is correct. |
| **F8** | The coupled durations reproduce. The **45–69 s** meter range covers W4b-2k’s three meters; H32″’s meter took **81.49 s**. The observed wall-time ratios are not isolated estimates of refinement cost. |

`MinStep` deserves an explicit correction. It **is seed-dependent**:

```text
TimeStep.MinStep = rnd(dt0 × 1e-3)
```

See [parflow_host.py:638](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:638). Nevertheless, it remains `1e-6 d` here. Every predicted K′ seed is at most the largest /64 cap, `0.000326 d`; the minimum-step expression therefore rounds to the base unit. The archived H16′/H32′ decks also all have `MinStep = 1e-6`.

**Review diagnostic:** H32′ contains four `d1` decks at chunk 76—one for each rejection index 0–3—but only `c0076r3a0d1` is booked. This distinction matters to the proposed failure and retry inventory.

**Amendment:** Correct the launch revision, qualify F1 as construction continuity, state the `MinStep` formula and its constant value for this package, distinguish booked retries from all evaluations, and use approximate signs or outward-rounded bounds in F5. Scope F8’s meter range explicitly.

## 2. K′ is the inherited refinement, but U1 needs an executable definition

**Priority: high.**

The numerical definition is correct:

```text
H32′: (radial 1/128, host /32, network 40, tolerance ×0.001)
K′:   (radial 1/256, host /64, network 80, tolerance ×0.001)
K″:   K′ with tolerance ×0.0001
```

The construction preserves the schedule, forcing, feedback, contact rule, checkpoints, M40/M43 recording, M41′ and retry ladder. The actual forwarding occurs in [w4b2j.py:523](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2j.py:523).

Eighty network substeps does not change the 1,640 OBS keys or M40’s **38 segment/wet–dry records per chunk**. It changes the network integration and M43 sampling. Strict M43 must use **80 substeps**, ordinarily 81 samples per chunk, while retaining its allowance for a final truncated substep. J2′ demonstrates that this combination of radial/network settings and record definitions has already worked.

There are two practical omissions:

- H32′’s record has `cap_min = 180`; K′ requires **240**. Thus “exactly three fields and names” cannot literally describe the entire record.
- `k._as_j` indexes `k.CHANGE[arm]` and uses `k.PREREG`. It is not directly label-generic for new K′/K″ names. The driver needs explicit metadata adapters, as previous drivers did. See [w4b2k.py:115](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2k.py:115).

Record equality alone also cannot establish argument equality: several arguments are hard-coded in `_arm_run`.

**Amendment:** Define an exact allowlist separating the three numerical changes from names, registration metadata, archive destination and the **240-minute cap**. U1 must intercept the actual `run_coupled` call, compare its complete arguments and nested configuration against H32′, and exercise refusal before launch for a forbidden mutation. Include feedback, schedule, contact, recording and checkpoint changes. Use a frozen expected baseline so changing a shared constructor cannot move both sides of the test unnoticed.

## 3. The chain comparison is feasible, but cannot consume stage A’s JSON directly

**Priority: high.**

The proposed use of `gate_A1` needs an explicit reconstruction step.

Stage A saves `_strip(chain)`, which omits the accepted-step arrays and `first_raw`. `gate_A1` requires `c["steps"]`. See [w4b2y.py:332](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2y.py:332) and [w4b2y.py:1168](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2y.py:1168).

**Review diagnostics:**

- The reconstructed full /64 chain, after `_strip`, equals the archived chain exactly; its summary also equals the archive.
- Passing the compact archived chain directly to `gate_A1` raises **`KeyError: 'steps'`**.
- In otherwise matching synthetic evidence, replacing an accepted step with NaN still lets `gate_A1` pass.
- Changing a booked record’s chunk identity to 999 also passes: the helper compares records positionally.

These are wrapper requirements, not reasons to discard the clock model.

**Amendment:** Register this sequence:

1. Bind stage A and verify its archived inputs.
2. Reconstruct `chain(A["durations"], 64, "R0")`.
3. Require its compact representation and summary to equal stage A’s stored prediction.
4. Validate actual chunk identities, coverage, finite values, deck fields and log completeness.
5. Apply `gate_A1` to the full reconstructed chain, with the separate duration check.

U3 must include the compact-archive integration path, missing/duplicate/reordered chunks, nonfinite values and malformed logs. A fixture created entirely by the same clock function is insufficient as the numerical oracle.

## 4. Rejection restores the carry; the proposed clock states and “cause” language need repair

**Priority: high.**

A rejected host evaluation does **not** donate its last step to the next chunk.

The host snapshot includes `dt0`; `restore` restores it along with the pressure state and chunk index. Feedback iterations and drain-policy retries call this restore. Only the final booked evaluation leaves the carry that reaches the next chunk. See [parflow_host.py:852](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:852), [parflow_host.py:1022](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:1022), and [coupler.py:2000](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:2000).

Consequently:

- `r<rej>` counts restores/rejections within the chunk; it is not itself a rung, dump retry or reliable feedback-iteration number.
- `a<rung>` identifies the host retry rung.
- `d<m>` identifies the dump retry.
- A failed solve in a discarded evaluation does not directly carry forward its altered clock. A failed solve in the booked evaluation can alter its last step and subsequent carries.
- Rejected evaluations still matter to solver-failure acceptance and to diagnosing why another evaluation was selected.

The per-chunk arithmetic is implementable from the deck, step table and **ordered KINSOL solve blocks**. `clock(fails=...)` needs zero-based solve-attempt indices, not merely a failure count. A shortened terminal step is not evidence of nonlinear failure. The existing history parser provides a suitable starting point at [w4b2k.py:245](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2k.py:245).

Three state problems remain:

1. **“Arithmetic holds” does not establish the cause of a departure.** It establishes consistency conditional on the supplied carry, rung, retry and failures. The proposed cause order can label a downstream retry while missing a failure in its predecessor.
2. **“Arithmetic fails” does not prove the clock model is wrong.** Bad parsing, wrong attempt selection, incorrect seed construction or changed code can produce the same mismatch.
3. **“As predicted, and no solve failed” is ambiguous about discarded evaluations.** A discarded evaluation can fail while the entire booked chain still matches. Under the current wording that case has no clear clock state.

There is also an acceptance consequence worth stating plainly: inherited **A1 requires zero native failures and the registered schedule**. A nonlinear failure in a discarded evaluation can therefore leave the booked clock intact but fail coupled acceptance. A changed coupling schedule also fails A1. See [w4b2v.py:810](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2v.py:810). The clock diagnostic does not waive either requirement.

**Amendment:** Separate:

- agreement of the booked chain;
- per-chunk arithmetic agreement;
- failures/retries in booked and discarded evaluations;
- coupled acceptance.

Call a passing-arithmetic departure a **realized host-step sequence departure**, distinguishing it from a changed coupling schedule. Replace “failure of the clock model” with “arithmetic mismatch requiring diagnosis.” Report all relevant antecedents; treat the proposed priority order as a display convention, not causal proof.

Define “last full step” operationally as the preceding accepted step, together with a terminal-clipping flag; it need not equal the cap. Extend U3 to rejected-evaluation failures, terminal clipping without failure, inherited downstream departures, and mixed unread/mismatching evidence.

## 5. The comparison contract is right; the instrumentation roles must be explicit

**Priority: high.**

`k.screen`, followed by a both-member V gate, is the correct established comparison mechanism. It preserves the frozen comparable set, matching positive budgets, signed differences, unrounded b/3 boundary and three states.

H32′’s corrected V is available and true in `W4b2k_review.json`. The fallback must apply only when that value is unavailable; an explicit `False` must never fall back to the older E. The current `_twin_valid` has that behavior. See [w4b2m.py:313](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2m.py:313).

However, listing M40 and strict M43 in §3.2 does not automatically make them comparison gates:

- `h.run_complete` does not inspect either.
- `h.arm_acceptance` records both with `gates=False`.
- Strict M43 gates located-event reading.
- `coupled_valid` checks D and meter validity, not M40/M43.

These are intentional inherited roles, visible at [w4b2h.py:95](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2h.py:95) and [w4b2h.py:626](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2h.py:626). The registration must not leave the builder to infer a different contract.

**Amendment:** Preserve the established OBS screen and explicitly state the instrumentation’s separate consequences. Require passing M40 and strict M43 for an unqualified package hand-off; preserve the raw OBS state if an instrumentation check fails, with that qualification attached. Require strict M43 on both members before dense/event comparisons. U4 must exercise failed and unavailable V through E/EK and the K″ launch decision, not only through the pure helper.

## 6. The rain-off report needs the actual delivery and careful time matching

**Priority: medium.**

The selected window quantities address the intended transient, and the far-pressure choice is correct.

At chunk 75, attempt 0, iterate 0, `Psi_in` is initialized from the host state left by booked chunk 74, before feedback relaxation. It is therefore the relevant endpoint far-pressure vector, not the final relaxed interface iterate. See [coupler.py:1963](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1963).

**Review diagnostic:** Reconstructing A-III from the archived endpoint fields reproduces all four H16′/H32′ far-pressure identities exactly, including chunk-74 end to chunk-75 initial `Psi_in`.

Two amendments are needed:

- **Exchange is not delivery.** `source_in_L` is the requested host exchange; `source_booked_L` includes the deviation field. Neither explicitly reports the pending water delivered to the network. The iterate record already contains `pending_delivered_m3`, and the coupled series records inflow. See [coupler.py:1736](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1736). In the archive, chunk-75 delivery reproduces the previous capture.
- **Even substeps are mathematically common times, not guaranteed bit-identical floats.** The network solver accumulates floating-point times and permits terminal truncation. **Review diagnostic:** H32′’s 40-substep times versus J2′’s even 80-substep times match exactly in chunk 73 and differ by at most **5.55e-17 d** in chunks 74–75. The registered `1e-12 d` check is appropriate.

**Amendment:** Add chunk-74 capture and chunk-75 pending delivery explicitly, with their reconciliation and signs. Validate a unique `(k=75, attempt=0, it=0)` pressure record, the exact segment set, 19 × 4 finite values and units.

Match dense samples per chunk using M43 offsets; handle shared endpoints and any permitted extra terminal sample explicitly. Do not blindly stride a concatenated array. State the separate denominators: at this endpoint, V_F’s budget is **0.222222… L for the total** and **0.011111… L for row 8**. U8 should test these units, truncation, duplicate/missing iterate records and invalid M43.

## 7. Conditional K″ is defensible; complete its deck and clock contracts

**Priority: medium.**

I support running K″ only after a **V-gated** K′ − H32′ pass.

An exceedance makes K′ the finest completed configuration, but does not oblige this bounded confirmation package to qualify it. The existing row leaves qualification open and permits only an explicitly unqualified working candidate. That is consistent with the requirement for a finest-setting tolerance check **before qualification**, including [W4b-2m record:336](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2m_candidate_tolerance__2026-11-03.md:336).

K″ after an exceedance could be informative, but it would be an additional diagnostic branch. It is not required to answer whether this confirmation passed. An exceedance without K″ must remain a difference at ×0.001, with K′’s tolerance sensitivity untested.

The tolerance deck values are correct:

| Rung | K′ | K″ |
|---|---:|---:|
| 0, 1, 3 | `1e-9` | `1e-10` |
| 2 | `1e-8` | `1e-9` |

A K″ rung-2 booked chunk remains excluded even though its tolerance equals K′’s rung-0 tolerance.

**Amendment:** Apply the /64 cap and seed/`MinStep` checks to **every K″ deck**, as well as its tolerance check. Audit K″’s clock with the same per-chunk method and report its difference from K′ separately. A tolerance-induced clock difference is part of the observed tolerance response; it is not, by itself, a failed tolerance screen.

## 8. The forecasts are mostly honest; clause eligibility needs tightening

**Priority: medium.**

The refusal to predict 0.29165 d is consistent with W4b-2x §9.5 and the second W4b-2y review. P4’s seven-endpoint restriction is explicit and does not remove that endpoint from the registered comparison.

The coupled evidence cited for P4 is correct, but weak: 0.328860 b is already close to b/3, and the radial/network effect was measured at host /16. These maxima supply no bound on their combination or next refinement. The low–moderate confidence and warning that effects can add are appropriate.

P3 needs narrower wording. The clock arithmetic has no direct radial/network argument, **conditional on its seed, cap, stop, minimum step, dump behavior and solve history**. Radial/network settings can change sources, feedback and nonlinear failures, which can change the realized clock. They are not causally irrelevant.

P6’s numerical conversions are correct. **Review diagnostic:** carrying the exact archived H32′ and J2′ iteration averages onto 5,251 steps gives approximately **11,154** and **12,089** iterations. This supports the scale, not the whole interval. If no zero-iteration steps occur and at most 10% stop after one iteration, at least **9,977** iterations are required. The lower part of P6’s interval would therefore require zero-iteration stops or a miss of its other clause. That does not invalidate the prediction, but its two clauses are not independent.

The principal scoring weakness is the blanket statement that an incomplete run makes evidence unread. Applied indiscriminately, it makes a prediction of completion unable to miss.

**Amendment:** Give each clause explicit dependencies:

- A recorded failure to reach t_b, failed D, flag, wrong rung, failed M40/M43 or failed V is a **readable miss of the corresponding P2 completion clause**.
- Numerical comparison clauses require valid comparison evidence.
- A recorded A6 failure is a miss of P5’s A6 clause; unavailable residual evidence is unread.
- Separate P7’s completion clauses from its valid tolK/max-difference clauses.
- Separate P8’s coverage, timing, censoring and named-event clauses.
- Define P1 as the first formal B after implementation, excluding intentional preimplementation failures.

Correct P4’s phrase “neither was measured at /32”: the missing evidence is the **next host increment** and the radial/network increment at the finer host setting.

I found no K′/K″ driver, test file or archive at review time, and no evidence that these predictions use results read in advance.

## 9. The decision rows are sound, but their qualifiers are incomplete

**Priority: medium.**

The five numerical rows support appropriately limited conclusions. In particular:

- pass/pass retains H32′ as a provisional candidate supported by one finite joint check;
- tolerance exceedance requires a separate tolerance decision;
- joint exceedance names affected observables, not an integrator or startup mechanism;
- incomplete evidence supports no numerical conclusion.

The existing prose already covers **K′ clock departure plus comparison pass**. A separate numerical row is unnecessary. What is missing is a complete treatment of K″’s clock, unread clocks, arithmetic mismatches and event qualifications.

W4b-2h §9-9 explicitly requires event exceptions, changed censoring and unread events to accompany an OBS pass. See [W4b-2h prereg:385](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-10-30-W4b-2h-host-step-prereg.md:385).

**Amendment:** Add orthogonal qualifiers to every row:

- K′ and K″ clock status separately;
- explained stepping departure: chain prediction unconfirmed, comparison assessed under its own gates;
- unread/arithmetic mismatch: retain readable numerical results and identify the unresolved audit;
- M40/M43 and event status, including censoring/localization limitations.

Do not present an unresolved required audit as a fully completed package. Preserve the coupling-package requirements of §9-9—not only its fine-schedule inner check, but common physical controls and tolerance, restart diagnostic and event-grid requirements. Retain the prohibition on an unchanged-M41′ /128 extension without a separate rule decision.

## 10. HEAD, status and driver hash are not sufficient binding

**Priority: high.**

The proposed binding improves on the earlier implementation, but still does not establish the promised unchanged construction and inputs.

Matching porcelain status cannot distinguish two versions of an already modified shared file. Hashing only the driver does not cover imported helpers. The listed historical run path also omits construction dependencies such as `w4b2.py` and `w4b2c.py`.

Recording archive hashes when E/EK reads them establishes what those stages used. It does not establish that those files equal the inputs frozen before launch. A summary that merely reports changed hashes also leaves the validity consequence unspecified.

The executable requires enforcement too. The current binary matches H32′’s archived hash, but recording its identity is weaker than refusing a substitution.

**Amendment:** At B, freeze a manifest covering:

- the driver, relevant tests and construction/reader dependencies;
- stage A itself and its input manifest;
- comparator values, budgets, corrected V records and their required archives;
- the actual ParFlow executable and relevant launcher identity.

Require a clean relevant source tree or content hashes for every allowed dirty dependency. Verify the manifest before each dependent launch/read; a changed required input must prevent the dependent conclusion or launch, not merely appear in the summary. Invoke `y.input_binding(A)` explicitly at the registered stages.

**Review diagnostic:** All **324** inputs currently bound by stage A still match. There is no observed archive substitution in this review. The amendment closes an enforcement gap.

## 11. U1–U10 are a useful outline, but need independent values and stage-level failures

**Priority: medium.**

The proposed tests cover the main categories. They do not yet specify enough to prevent the failure modes above.

**Amendment:** Expand their acceptance criteria before implementation:

| Test | Required addition |
|---|---|
| **U1** | Actual forwarded arguments, independent baseline, permitted metadata/cap changes, and prelaunch refusal of forbidden changes. |
| **U2** | Both arms’ all-deck caps, seeds and `MinStep`; malformed names/key sets; rejected evaluations; literal rung tolerances. |
| **U3** | Compact-A reconstruction, finite/identity checks, discarded failures, predecessor retries, terminal clipping and downstream carry propagation. |
| **U4** | Populated E/EK fixtures with each member’s V false or unavailable; persisted state and K″ eligibility must follow the gated result. |
| **U5** | Every numerical row combined with both runs’ clock and instrumentation/event qualifiers. |
| **U6** | Existing partial directories without a stage JSON; incomplete runs; meter failure; no accidental second launch. |
| **U7** | Changed shared-file content with unchanged status, changed archive input and changed executable, through the actual launch path. |
| **U8** | Capture/delivery reconciliation, separate budgets and units, M43 truncation and malformed pressure records. |
| **U9** | Readable failure versus unavailable evidence; equality and adjacent floating-point neighbors at numerical boundaries. |
| **U10** | Deadline crossing during staging, during a child, during meter work and after the final chunk; termination/result recording. |

Useful independently specified clock fixtures include chunk 0’s **65 steps, first step `54e-6 d`, last step `16e-6 d`**, and the registered chunk-73/74 values. Do not derive every expected answer by calling the function under test.

Also qualify “each fails before the code”: a newly introduced behavior should fail before implementation; a test documenting already-correct imported behavior may pass immediately. Preserve that chronology honestly.

## 12. The cost envelope is reasonable, but the inherited wall cap is soft

**Priority: medium.**

Fifteen minutes per meter appears generous.

**Review diagnostic:** Simple proportional scaling of the archived H32′ and H32″ meter durations to 5,251 steps gives approximately **134 s** and **157 s**. This is a workload illustration, not a runtime guarantee. Retaining the 900-second deadline and reading an overrun as incomplete is reasonable.

The 240-minute coupled cap is different: the inherited stop rule is checked **after a chunk commits**. It cannot interrupt a hung native solve or a long feedback chunk. See [coupler.py:2085](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:2085). The registration currently promises a stronger stop than that implementation provides.

Fresh-directory enforcement also needs an outer guard: reused `_arm_run` and `replay_set` can move an existing directory aside. That behavior alone does not enforce “one run, fresh directory.”

**Amendment:** Explicitly register the 240-minute limit as a **soft chunk-boundary cap**, or add and test an external hard deadline with process-group cleanup. Refuse existing run/meter directories before invoking inherited helpers. Preserve power-end and stop records on early returns and failures, and state whether “every launch” means the five named stages or also each meter replay. Keep a durable result record for any future launcher check.

## Verification performed

- Read the registration at HEAD `957e87aee3eeb8f4ebf9a5a9e51438ef0acb763d`, both untracked W4b-2y reviews, the specified parent registrations/records and relevant implementation paths. The coupler is at `network/pids_network/sidecar/coupler.py`.
- Checked run-path diffs and AST identity of the specified W4b-2k construction/launcher functions against launch HEAD.
- Compared archived first decks and inspected minimum-step and retry decks.
- Recomputed R0 /64, verified its archived compact representation and summary, and reproduced A-I over 160 booked chunks.
- Recomputed host′, rn′ and tol32 screens on the 1,640 frozen keys; checked corrected V and archived meter coverage/norm results.
- Recounted booked Newton statistics from 320 native logs; checked strict M43 on the three W4b-2k runs.
- Reproduced window rows, checked pending delivery and common 40/80-substep times, and reconstructed A-III from archived endpoint fields. Far-reader geometry writes were intercepted in memory.
- Verified stage A’s 324 input hashes and the current executable’s equality to the archived H32′ binary.
- Exercised the labelled in-memory reader counterexamples using the repository’s `.venv/bin/python -B`.
- Did not rerun the full test suites or independently re-meter the archived trajectories. No W4b-2z implementation or results existed to validate.

**No file was modified, created or deleted; no commit was made; no ParFlow, replay or coupled run was launched.**