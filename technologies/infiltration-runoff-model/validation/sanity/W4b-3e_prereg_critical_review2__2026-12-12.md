Amend again before building — the experiment remains viable, but the replay contract requires absent artifacts, and partial-run scoring and comparator binding still need explicit rules.

1. **[P1] N32/N0 require a refinement log that neither comparator contains.**

   **Evidence:** [Prereg:164](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-12-W4b-3e-capture-budget-prereg.md:164) makes every listed object mandatory on both sides, including the refinement log. Neither `w4b3d_a2/B0_A3_102/coupled.npz` nor `BM_A3_102/coupled.npz` contains `refine_log` or `refine_depths`. This is intentional: [w4b_ladder.py:1383](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b_ladder.py:1383) exports those fields only under refinement policy, while both replays use `on_limit="flag"`.

   The other principal inventories are present: B0 has 8 evaluations, 16 launches, 1 booked/7 rejected host rows and 2 booked/14 rejected piece rows; BM has 9 evaluations, 18 launches, 1/8 host rows and 2/16 piece rows. Both have two checkpoints. Their seals verify across **1,436 files**, with no inventory differences.

   **Amendment:** Freeze a policy-specific schema: require the refinement fields to be **absent** in these flag-policy comparators, and present for G4 stage-A runs. Do not repair this by treating arbitrary missing fields as empty.

   Also enumerate the promised exemptions before executing B. Necessary examples are `iterates.jsonl` header `created`, mapped caller registration/run/arm identifiers, `start.src_dir`, `coupled.npz`’s `ledger.wall_s`, and native-log absolute run-directory prefixes and wall-clock timings. Preserve scientific times, timestep tables, residuals, iteration counts and outcomes. Preserve filename relationships and referenced-file hashes; “path” must not become a blanket exemption for `host.ic`, `source_file` or launch ownership. Clarify whether stage-record wrappers are separately audited or compared.

   **N0’s ancestry requirement is consistent.** I reran its read-only quarter gate successfully: restore offset 16, quarter 104, `c0097`–`c0098`, and the validated pending remainder. Keep that ancestry projection separate from the full N0-to-B0 comparison.

2. **[P2] Partial-run validity and execution outcomes remain insufficiently specified.**

   **Evidence:** [Prereg:173](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-12-W4b-3e-capture-budget-prereg.md:173) improves scoring substantially, but “the readers’ required fields present” does not identify which evidence is required for a recovered flag versus a complete screen. A killed run can lack `coupled.npz`, a final checkpoint, control results and meters while still containing a decisive committed flag.

   The inherited recovery helper is insufficient by itself: [w4b3c.py:607](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3c.py:607) accepts flagged commit booleans without checking their residual consistency; it can also report endpoint success despite earlier flagged commits. Conversely, the full [screen:366](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3.py:366) combines numerical failures with absent evidence.

   The outcome list also leaves untreated or implicit: not attempted after an allowance/gate refusal, a pre-launch disk refusal, and interruption during a control or meter after the coupled run completes. The inherited [meter stage:1040](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3b.py:1040) refuses without `coupled.npz`; simply running the amended stage sequence cannot handle every censored case.

   **Amendment:** Register separate validity requirements for complete screens, decisive committed prefixes, evidenced model failures and resource-censored records. Preserve execution cause separately from scientific evidence. A recovered flag must have a valid commit/accepted-evaluation association, coherent identifiers and finite, consistent head/capture evidence; verify the binding and sealed prefix before scoring it. Inspect **all** commits, including when the endpoint is unflagged.

   Complete the outcome table and define sealed “not attempted/not available” control and meter records. Specify whether an evidenced failure occurred in the coupled run or its control; `classify_failure` also recognizes submodel failures, beyond the prose’s “host abort.”

   P4 should hit on a valid demonstrated numerical screen failure, miss on a valid complete pass, and otherwise remain unscored. That hit tests the broad failure forecast, not its head-limitation explanation. Add production-route tests for these combinations, including a flag followed by censoring and a contradictory flag/residual record.

3. **[P2] P5’s statistic is now coherent, but its decisive-count recovery is not registered.**

   **Evidence:** [Prereg:186](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-12-W4b-3e-capture-budget-prereg.md:186) defines the count as refinement-log entries and permits a miss before completion. However, that log is held in memory and exported when `run_coupled` returns. A deadline or exception can leave no exported log despite enough refinements to establish a miss.

   The durable evidence is available: [coupler.py:2459](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:2459) emits `attempt_discard(reason="refine")` immediately before appending the corresponding refinement-log entry.

   The amended baselines reproduce:

   - A2: **24 events, 20 refined roots**, through approximately 0.9 d.
   - A3: **13 events, 9 refined roots**, through `0.31479299999999993` d.

   The start-before-boundary convention matters. A3 attempts **114 and 118** start before `0.314793` but extend to approximately `0.315532`. The registered rule includes both and gives 13; counting only attempts ending within the horizon gives **11**. Thus the new rule is explicit and consistent with the comparator, although “common prefix” should not imply that every counted evaluation stays inside that horizon.

   **Amendment:** Define the interrupted-run count from unique, validated refinement-discard events joined to their attempt start times. Reconcile it exactly with `refine_log` whenever the latter exists. Require valid evidence for P5’s hit **and miss**; “whatever the other arm’s state” must not waive validity of the arm supplying the counterexample.

   Specify boundary comparisons in the host’s base-time units, including equality at the horizon. Test a spanning parent, spanning child, censoring before export, duplicate/missing events, and an incomplete arm that has already reached its comparator. Report later A3 events separately as proposed.

4. **[P2] The binding list still omits A0’s transitive dependencies.**

   **Evidence:** [Prereg:229](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-12-W4b-3e-capture-budget-prereg.md:229) names G2’s FO run, but A0’s readers consume substantially more. [w4b3b.py:1137](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3b.py:1137) reads G2, **D160**, and W4b-3 attempt 2’s B record for the frozen population. [w4b3.py:521](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3.py:521) additionally reads the inherited twin-side budgets and acceptance dependencies.

   I independently compared W4b-3b’s archived SA input map with its B manifest: **85 external inputs remain outside that manifest**—80 `w4b2k/H32p/*.pfidb` files, four `w4b2n` inputs, and `w4b2w/W4b2w_A_fo.json`. Reusing the old comparator collector therefore does not satisfy the amended promise.

   The named G2 comparator is feasible and present: **`~/parflow-runs/w4b2g/G2/`**, W4b-2g’s FO-window run on C_id’s 80-chunk schedule, ending at approximately **0.374982 d**. It is neither W4b-3’s A0a nor the full A4 run. Its required companions include `W4b2g_G2.json`, the M2 record and meter arrays, and any meter inventory consumed by the comparisons.

   For A-R, [reused_refs:532](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3b.py:532) reads only summary JSON. Tracing that function alone cannot bind the evidence underlying those summaries.

   **Amendment:** Specify a complete comparator inventory and assert that every traced external input belongs to it. Include D160’s run/record/meters, the frozen population record and budgets, and the additional acceptance dependencies above.

   Explicitly bind the ten `w4b3_a2/W4b3_AR_*.json` records, their `AR_*` tightened chains and restart dependencies, the corresponding `trench_v1/runs` and `summaries` inputs, and the banked `validation/sanity/reference_series` files. Preserve the legitimate incomplete-chain structure of the two wet-clay references. Also identify the archived evidence supporting P5’s fixed baselines. Require missing mandatory inputs to fail rather than disappear through an existing-files-only glob.

5. **[P3] Cutting stage B leaves obsolete scope and resolution claims.**

   **Evidence:** The governing [§11-6:211](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-12-W4b-3e-capture-budget-prereg.md:211) clearly cuts stage B and E. Nevertheless, lines 9, 20, §4 and lines 100–105 still prescribe stage B, B2, E or their costs. [Line 123](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-12-W4b-3e-capture-budget-prereg.md:123) still says “L1 and L2 only,” although the remaining screen exercises **L1 only**.

   **Amendment:** Consolidate the operative order and scope: remove B2/stage-B/E from this package, correct the resolution limitation to L1, and label SA’s “proceeds” as eligibility for a possible later package. The precedence clause settles the governing rule, so this is cleanup rather than a reason to restore stage B.

| Earlier finding | Status | What remains |
|---|---|---|
| 1. A0a projection | resolved | `max_iter` normalization is explicit; enforce activity checks on both A0 arms. |
| 2. N32/N0 identity | partly | Correct factories and ancestry; required-artifact schema and exact exemptions need correction. |
| 3. Outcome/scoring distinction | partly | Main precedence fixed; partial validity and exceptional outcomes need the table above. |
| 4. P5 statistic/window | partly | Counts and boundary convention fixed; interrupted-count recovery and validity remain. |
| 5. Equality scope/tests | resolved | Appropriate 8/9/32, limiter, floor/depth and rollback tests are now required; implementation remains unverified. |
| 6. Prior evidence disclosure | resolved | B1 results are disclosed accurately; forecasts remain limited, prospective full-policy tests. |
| 7. Order/caps | resolved | A3 now receives its full 20-hour cap after A0; secondary arms may be censored. |
| 8. Stage contract | resolved | Fresh controls, all three meters and P1–P5-only scoring are explicit; obsolete stage-B prose needs cleanup. |
| 9. Production binding | partly | Own child route and safeguards specified; complete external dependency inventory still needed. |

**Verification performed**

Read-only inspection of `git show eccd1a6`, the registration and first review, relevant parent registrations/records/reviews, drivers, coupler, host and test definitions. The first review’s SHA-256 matches the amendment’s cited prefix.

Additional checks:

- **Activity is observable.** Evaluation eight is `it=7`; the nonconverged continuation branch writes an `omega_out` update before the next evaluation. Archived B0 has `omega_out=null` there; BM has `0.05`. Apply updates and inspect committed, discarded and partial attempts—requiring a completed ninth evaluation would miss some interrupted continuations. G2/A0a reproduce **80 attempts/309 evaluations**; A0b **79/305**, all 3–5 evaluations.
- **A0b legitimately differs without activity.** Its archived schedule first differs at chunk 62. Preserve its own-schedule acceptance, meters and both 1,640-key thresholds: maximum **2.606604330443991 b**, at most **109** exceedances. Do not impose A0a’s identity on it.
- **Prior evidence reproduces.** B1 converges at evaluations 9 and 10 for A1/A2; A3 remains flagged at 32 with head residual **11.1285678205**. P1 and A4’s P3 component are regression expectations; the full-policy forecasts remain meaningful but do not independently establish the choice of 32 or their proposed mechanisms.
- **Caps are coherent.** The two 75-minute A0 caps leave at least 21.5 hours of the allowance before A3’s 20-hour cap. Worst-case use leaves only 1.5 hours for later arms. Archived A0 launches took about 25.5 minutes each; selected B0/BM launches took 40/45 seconds. The 8–16-hour estimate remains unverified.
- Verified both replay seals and N0’s ancestry gate; recounted refinement events; matched all ten reused A-R record digests. Eight references stand; the two wet-clay chains remain incomplete.
- Fresh matched controls and M2/piece-link stages for A0a, A0b and A4 agree with the inherited implementation contract.

No files edited; no test suites, mock models or native models run.