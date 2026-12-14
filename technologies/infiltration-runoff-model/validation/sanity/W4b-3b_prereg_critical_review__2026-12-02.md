Amend before building — The archives support testing G3, but the refinement transaction, identity gates, and host-abort policy need explicit contracts before implementation.

1. **[P1] M50 needs a complete rollback contract, including an immutable snapshot.**

   The cited exception path restores sub-models, drywell exchange and the host, but it is not a complete refinement transaction. Moreover, [parflow_host.py:891](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:891) assigns snapshot arrays directly; subsequent native runs overwrite `removed` and `inflow` in place at line 1032. I reproduced this aliasing in memory: after restore → mutation → restore, the original snapshot values were lost.

   **Amendment:** enumerate what remains unchanged until a child commits: time, network volumes, incoming signed carry and `_m47_carry`, pending volumes, overflow/exchange rates, `q_hat/q_prev`, cumulative books and series lengths. Restore every wet/dry model’s numerical state, drywell `E`, and an immutable host snapshot including pressure, saturation, pond, meters, `ic`, `dt0`, clock and chunk index. Truncate booked host rows, attempts and piece rows to their saved boundaries; retain rejected-work provenance separately.

   Recompute each child’s M47 plan and initial delivery from its restored start and new length; reset the interface guess, Aitken history, read-back and M49 piece state. `_m47_iter` is currently overwritten before recording ([coupler.py:2308](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:2308)); specify its invalidation without claiming that its present stale value necessarily affects arithmetic. Book M43 only for committed children, and explicitly allocate discarded M40 work.

   M47’s refusal of `halve` is a registered compatibility restriction: its original contract keeps chunk length fixed inside the loop. The old halving path also lacks drywell-exchange restoration and a forced remainder. Calling the new operation `refine` does not itself remove those issues; the complete transaction does.

2. **[P1] The forced queue is not yet a complete scheduler or restart specification.**

   [coupler.py:2211](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:2211) indexes `schedule` by committed chunk count. Refinement creates additional commits, so that index cannot also identify the next original schedule entry. This affects both N50 and scheduled A0a. Existing checkpoints contain neither a forced queue nor refinement depth or schedule cursor ([coupler.py:1930](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1930)).

   **Amendment:** define separate parent-schedule, committed-chunk, attempt and host indices. Persist pending intervals, their depths and the schedule cursor. Specify restart compatibility and checkpoint naming; the current writer uses `c{k+1}.npz` and can overwrite repeated callbacks at the same index.

   Tiling is sound when a legal parent interval is split in integer base units. Adaptive parents already stop at switches/end time, but `schedule=` validates total duration without checking internal rain switches. Require legal parent boundaries, exact sibling order and no adaptive/sliver adjustment inside a forced interval. Update `q_hat/q_prev` after **each committed child**, then resume adaptation from those histories.

   Also specify the unsplittable case and interaction with `dt_h_min`: M49 requires at least one base unit per native piece ([parflow_host.py:1103](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:1103)).

   The proposed odd-unit order **does match B2**: A1 used `0.001562 + 0.001561` days. Preserve B2’s six-decimal conversion, however: `1561 * 1e-6` differs by one floating-point bit from its archived `0.001561`.

3. **[P1] N50 needs a new, explicit comparison contract.**

   Scientific identity with B2 is plausible; literal identity of the complete run artifacts is not. B2 starts on a fresh host from the checkpoint. G3 first executes eight discarded evaluations, accumulating restore counters, rejected rows, files and iterate records. `restore()` increments `rej`; `restore_from()` resets it ([parflow_host.py:877](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:877)). The resulting names and attempt metadata differ.

   The existing gate implementation maps only `k` in records and requires identical native inventories ([w4b3diag.py:399](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3diag.py:399)); it cannot be inherited unchanged.

   **Amendment:** freeze N50’s comparison population and mappings before building. Require the discarded parent to reproduce B0’s scientific trajectory without committing, followed by exactly two unflagged depth-1 children. Compare **every evaluation of those children**, their full native inventories including retries, deck keys after narrowly specified filename mapping, referenced input contents, pressure bytes and step tables.

   Compare intermediate and final scientific checkpoints, including sub-model step controllers, drywell state, carry, `dt0`, exchange/overflow rates and `q_hat/q_prev`. Explicitly distinguish bookkeeping exemptions from scientific equality. Check the empty queue and the next adaptive proposal separately.

   The archives give concrete targets: A1 and A2 have `5+5` child evaluations; A3 has `4+4`. A1’s initial carried native step is `2.51e-6` days. No stochastic state was evident in the inspected numerical paths; carried step state and mutable diagnostics are the concrete concerns.

4. **[P1] Catching every pftools `SystemExit` would misclassify infrastructure failures.**

   Installed pftools exits when execution fails **or validation reports errors**; its execution check also fails when the output file is missing ([core.py:521](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/.venv/lib/python3.12/site-packages/parflow/tools/core.py:521)). “Problem solved missing” therefore does not uniquely identify a numerical solver abort. The existing package deliberately distinguishes evidenced model failure from a crash ([w4b3.py:1691](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3.py:1691)).

   **Amendment:** catch narrowly around `r.run`, require evidence from that exact deck of an eligible solver failure, and re-raise validation, missing-output and unrelated exits. Preserve the exception code and evidence.

   Retain partial outputs under unique names, but never adopt them as an initial condition or book their rows. Continue to require both solve completion and an endpoint dump. Specify that an abort during a dump retry abandons that rung; ultimate exhaustion must invoke the existing whole-M49-chunk rollback. Test failures in both pieces, including piece 1 after piece 0 succeeded.

5. **[P1] A0a’s stated frozen-schema identity will fail even when the numerics are unchanged.**

   The premise is correct: I checked G2 directly—80 committed chunks, zero flags and zero incomplete solves among 639 decks. It nevertheless had early dumps and dump retries, which must remain unchanged.

   The gate problem is metadata. [w4b3.py:578](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3.py:578) compares the JSON feedback header exactly; line 588 compares the stream settings. G2 records `on_limit="flag"`. G3 records `"refine"` and adds `max_refine`. Existing exemptions do not cover these differences. New depth arrays or fields would also violate exact key comparisons.

   **Amendment:** preregister a narrowly enumerated G3-to-G2 comparison projection. Independently verify the G3 policy settings, zero refinement activity and zero M51 use, then compare the unchanged scientific schema, native artifacts and checkpoints exactly. Extend the no-trigger mock gate to cover this distinction.

6. **[P2] M51 needs an exact, opt-in rung definition; C1/B4 do not establish its coupled outcome.**

   The current ladder uses independent overrides of the baseline, not cumulative settings ([parflow_host.py:532](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:532)). At G2r’s factor, rung 2 already uses `1e-8`; rung 3 returns to `1e-9` with nine convergence failures.

   C1 supports trying `1e-7`: its a0 deck differs only in ResidualTol and completes. It does **not** test loosening terminal `a3d1`. B4 changes tolerance throughout the coupled chunk; factor `0.1` converges at residual `0.529`, whereas factor `1` completes flagged at `7.208`. A fallback-only policy is a different experiment.

   **Amendment:** define rung 4 as, for example, `100 * cfg.tol * tol_factor`, with baseline carried/clamped initial step and baseline `maxfail`, its own dump-retry counter, and no persistence into later phases. State explicitly whether it retains rung 3’s `maxfail=9`; “nothing else changed” is ambiguous.

   Make M51 an explicit G3 host option, forwarded to matched controls. `on_limit="flag"` does not disable a host-ladder change, so N0’s general inertness claim is false without such a switch. Record usage per piece and attempt: the aggregate host row inherits the last piece’s fields and can conceal an earlier piece’s rung-4 use.

7. **[P2] Keeping discarded iterates requires corresponding reader and accounting changes.**

   The stream reader places all records sharing a committed `k` in its `records` population ([w4b_ladder.py:1082](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b_ladder.py:1082)). Conversely, diagnostic `_chunk()` selects only `attempt==0` ([w4b3diag.py:167](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3diag.py:167)). Either behavior can misidentify a refined child.

   M40 also counts marches preceding the last restore as “other” work ([coupler.py:1822](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1822)); retaining or resetting that log changes its accounting.

   **Amendment:** register parent/child lineage, unique attempt identifiers, disposition and committed-attempt selection. Define which records feed S2, M47/M49 audits, M40 reconciliation, meters, native counts and costs. Preserve discarded work without treating it as committed science or silently deleting its cost. Add reader tests for nested refinement, interrupted children and incomplete streams.

8. **[P2] P1–P7 need exhaustive, non-overlapping scoring rules.**

   [Registration:95](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-02-W4b-3b-refine-on-flag-prereg.md:95) leaves several cases unresolved. P1 can simultaneously meet “miss” and “unscored”; P3/P4 omit missing-run cases; P2’s “cannot run” can hide a demonstrated mechanism failure. P6 predicts proceeding but becomes unscored when that prediction fails, and omits the parent rule’s explicit treatment of “numerically unresolved.” P7 can score cheaply on an aborted prefix.

   **Amendment:** give a complete decision table. A demonstrated failed gate is a miss; distinguish model failure, deadline termination, infrastructure crash and unattempted work. Split P6 into a proceed prediction and conditional criterion prediction, retaining numerical-unresolved handling. Define P7 separately for each arm as committed depth-positive chunks divided by all committed chunks, with incomplete-run scoring specified and prefix counts reported separately.

   P3–P5 are defensible forecasts, not established consequences: later flags and the remaining run windows were not replayed.

9. **[P2] Reusing A-R is legitimate, but record digests alone are insufficient provenance.**

   I rebuilt the eight completed tightened readings from their native outputs; all match their records and stand. The two incomplete storm chains stop at `0.2873146` and `0.4960337` days. These references are independent of the proposed coupler policy.

   However, the old A-R records lack traced input digests, and the integrations explicitly acknowledge incomplete manifest coverage ([W4b-3 record:252](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-3_transfer_rungs__2026-12-01.md:252); [diagnostic record:167](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-3-diag_flags__2026-12-02.md:167)).

   **Amendment:** bind the reused records plus their baseline series, tightened decks, restart dependencies, outputs and reconstruction dependencies. Bind B0/B2 comparison populations and their complete native inventories explicitly, including required absent/present files. Freeze inputs before native gates, verify them on consumption and afterward, and bind gate outputs before accepting B. Importing “integration fixes” does not automatically supply the inventories those integrations left open.

10. **[P2] Costs and stopping rules need to include discarded work and distinguish expected failure from a crash.**

   Direct B2 costs omit the failed parent that M50 must first execute. Archived B0+B2 native-deck counts are `16+20` for A1/A2 and `16+16` for A3. Depth-two refinement can require up to seven attempts per proposed parent before host retries.

   The inherited stage-A deadlines total **19.5 hours**; the three additional V8 stage-B deadlines total **10 hours** ([w4b3.py:1085](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3.py:1085)). A 20-hour allowance does not extend individual deadlines. The three required FO meter stages are omitted from the displayed order, although the inherited protocol requires them.

   **Amendment:** state the hard deadlines for N0/N50/N51, their allowance, and treatment of every failed launch and retry. Include all discarded evaluations in wall/native/M40 cost reporting. Explicitly retain the FO meter stages and their separate limits.

   Clarify conduct: a negative screen reading continues the prescribed screen sequence; an infrastructure crash or binding refusal stops it. A reported N51 numerical failure is not a gate failure. Missing or failed N0/N50 evidence must prevent stage A. The inherited rules distinguish these cases; “continuation after a failure” alone does not.

11. **[P3] Preserve the full V4 precedence and narrow “V4 not run.”**

   [w4b3.py:1114](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3.py:1114) gives precedence to screen failure, then missing/allowance cases, then reference failure. Thus V4 reads “not run (reference)” only when **A0 and every required V4 screen pass**. If P4 hits, V4 instead reads “not run (screen),” with the reference blockers also reported.

   **Amendment:** state that full condition and replace “V4 not run in this package” with “V4 stage B not run”; A2–A4 are V4 screen runs.

   The proposed three additional V8 pairs and inherited criterion precedence are otherwise correct. Report realized schedules, refinement depths and tolerance usage at both levels so L1/L2 remains interpretable as sensitivity of the complete G3 policy.

Read-only verification included the named registrations, integrated records, implementation and installed pftools; all three B0 identity comparisons; B2/B1/B4 residual calculations; C0 failure identities and C1 deck differences; G2’s 639-deck census; reconstruction of all eight completed A-R readings; and all 12,431 diagnostic comparator digests, which still match. No files were edited and no native simulations were launched.

Verification performed