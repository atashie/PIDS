Accept with corrections — the archives reproduce all five prediction scores, but the record misstates A1’s residual scale and SA’s blocking reasons, and several registered safeguards are incomplete.

1. **[P1] The conclusion incorrectly gives A1 the same residual scale and failure explanation as A3.**

   **Evidence:** [Record:25](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-3e_capture_budget__2026-12-13.md:25) says A1 fails “for a different reason”; [record:115](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-3e_capture_budget__2026-12-13.md:115) gives the flagged quarters a common range of 1–4.6 times tolerance. Recomputing the accepted residuals from their vectors gives:

   | Population | Count | Terminal capture residual, m³ | Median, m³ |
   |---|---:|---:|---:|
   | A3 flags | 39 | 1.0126356e-7–4.5639363e-7 | 2.3345015e-7 |
   | A1 capture-limited flags | 168 | 2.5742713e-7–1.1532050e-6 | 8.9337461e-7 |

   A1’s capture-limited flags therefore span **2.57–11.53 tolerances**, with median **8.93**. Its first flag, chunk 17/attempt 19 at **0.053425 d**, remains head-limited: **r = 1.7101386924**, **E = 3.0632417e-8 m³**. That flag alone establishes P4’s numerical failure.

   The comparison with W4b-3c is consistent with its [classification rule](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3c.py:169): any terminal **r > 1** is called head-limited, even when capture also fails. These are different realized trajectories. Moreover, all 168 G4 capture-limited flags were already capture-limited at evaluation eight on those attempts.

   **Correction:** Report the two residual distributions separately. Say that A1’s *later flags are predominantly capture-limited*, while its first counterexample remains head-limited. Retain P4’s hit without treating it as a mechanism test. In §7–§8, describe an unresolved tail and a possible floor, not an established stall/floor. “Refinement fell” also needs its registered horizons: A3’s prefix falls from 13 to 7, while its total rises to 54 over the longer run.

2. **[P1] SA’s proceed table has incorrect classifications and membership fields.**

   **Evidence:** The sealed `W4b3e_SA.json` contains:

   - V8: `outcome="not run (allowance)"`, `failing=[]`, `not_attempted=["A1"]`.
   - V4: the same outcome, `failing=[]`, `not_attempted=["A3"]`.

   Both arms ran and supplied valid numerical failures. [The driver](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3e.py:1153) passes `None` screens for decisive arms to [the inherited table reader](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3.py:1125), which interprets them as missing.

   **Correction:** The authoritative corrected table should say **“not run (screen)”** for both; V8 has `failing=["A1"]`, V4 `failing=["A3"]`, and both have empty `not_attempted` lists. Retain V4’s two nonstanding wet-clay references. Preserve the original sealed SA and publish an explicit correction covering these fields, not merely the label. Eligibility remains false and P1–P5 remain unchanged.

3. **[P2] The manifest does not enforce the promised complete inventory or source closure.**

   **Evidence:** [manifest_verify:598](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3e.py:598) hashes only paths already listed; it never compares the current inventory with the frozen set. An in-memory probe adding an inventory member still returned `pass_=True`.

   [inventory_files:466](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3e.py:466) also inherits existing-files-only collection, including [this final filter](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3.py:2371). `inventory_check` cannot reject a mandatory file that disappeared before collection.

   Finally, `network/tests/test_w4b3e_route.py` is absent from B’s 86-file source closure because [TESTS:503](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3e.py:503) names only the other two test files. Its eight tests did run in the network suite.

   **Correction:** Compare inventory membership as well as hashes, enforce mandatory comparator dependencies independently of discovery, and include the route tests and their helper closure. **No actual inventory drift was found:** regeneration produced exactly 767,483 paths, and every recorded source/comparator hash matched.

4. **[P2] Not every binding artifact is sealed or verified when consumed.**

   **Evidence:** [seal_run:516](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3e.py:516) covers the run, control and run record, but not its launch record or `N32_src`/`N0_src`. B and Bpre have no seals. Launch records subsequently determine allowance charging through [_used_s:677](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3e.py:677).

   [require_B:635](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3e.py:635) trusts B’s `all_pass`; it does not verify the stored N-gate record hashes or their seals. This falls short of §11-8 and makes [record:10](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-3e_capture_budget__2026-12-13.md:10)’s universal sealing claim too broad.

   **Correction:** Seal the binding and launch records and staged gate inputs, and verify them at their consuming stages. The existing gate outputs and staged input hashes all checked out in this review; this is an enforcement defect, not evidence of altered results.

5. **[P2] Traced-input checks are recorded rather than asserted.**

   **Evidence:** [stage_child:915](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3e.py:915) saves the result of `traced_check` without refusing a failure. [stage_SA:1164](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3e.py:1164) likewise saves SA and its scores even if its trace check fails. The check uses a freshly collected inventory rather than exclusively B’s frozen membership.

   **Correction:** Refuse the stage before saving a reading when any external input is outside the frozen manifest, and compare its digest to that manifest. The landed membership claims themselves reproduce: no external inputs were unbound, and **all 2,094,517 SA input digests matched**.

6. **[P2] The recovery/outcome implementation does not fully enforce §12-2.**

   **Evidence:** [decisive_flags:159](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3e.py:159) iterates reconstructed attempts, rather than validating every raw commit. Read-only in-memory probes showed that:

   - An orphan flagged `chunk_commit` is silently omitted.
   - A commit with a contradictory depth is accepted.
   - `outcome="ran (infeasible)"` is classified as a valid model failure without failure evidence.
   - A `stopped={"reason":"flagged"}` record without recoverable flags becomes valid censoring, whereas the corresponding string becomes invalid.

   The disclosed dictionary/string defect is at [line 251](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3e.py:251). Additionally, the child merely stores contradictions at [line 913](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3e.py:913); the successor check rejects only an `error…` outcome, so contradictions do not trigger the registered stop for Arik’s call. A prelaunch disk refusal also writes no sealed outcome ([line 936](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3e.py:936)).

   **Correction:** Validate every raw commit with a unique, coherent accept/evaluation association; parse `stopped.reason`; require actual model-failure evidence and complete-screen artifacts; seal resource-refusal outcomes; stop the chain on invalid evidence.

   **Landed impact:** None found. I independently joined **all 1,114 commits**, checked their accepted residual vectors, and found no contradictions. A3 and A1 genuinely qualify as valid decisive prefixes.

7. **[P2] The replay helper can pass vacuously, although the landed N gates did not.**

   **Evidence:** [replay_equal:426](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3e.py:426) returns `pass_=True, n_files=0` when both inventories are empty. Its NPZ check compares the two key sets and forbids refinement exports, but does not independently require the complete mandatory schema. Common omissions can therefore escape the standalone helper.

   **Correction:** Require the core artifacts, nonempty stream/header/evaluation populations, checkpoint population and frozen policy-specific NPZ schema, in addition to equality.

   **For these executions:** Neither pass was vacuous. N32 compared **758 files, 71 NPZ keys, nine evaluations and two checkpoints**; N0 compared **676 files, 71 keys, eight evaluations and two checkpoints**. Both have one commit and no refinement exports. Their pinned comparators were nonempty, and N0’s independent ancestry gate also passed.

8. **[P2] The registered per-attempt A3 drywell report is missing.**

   **Evidence:** [Prereg:67](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-12-W4b-3e-capture-budget-prereg.md:67) requires drywell fill at every continued or flagged A3 attempt. Neither [continuations:146](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3e.py:146) nor SA’s report supplies it.

   The raw evidence supports reconstruction: terminal midpoint fill is exactly full for **all 39 flagged attempts** and **151 of 155 continued attempts**. Across the continued population, the ratio ranges from **0.0784488 to 1.0**.

   **Correction:** Add an archive-derived per-attempt report with explicitly defined sampling points and fill/full-state fields. No new native run is needed. Narrow §6’s “went as registered” statement to acknowledge this reporting omission and the safeguard departures above.

9. **[P2] The “before the old limit” mock test does not test the registered regime.**

   **Evidence:** [test_E4:126](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b3e_coupler.py:126) compares **12 against 32**, under `on_limit="flag"`, and asserts only that evaluation counts stay below 12. Re-running its lower-budget construction produced counts **[7, 7, 8, 8, 11, 11]**: two attempts exceed the actual old limit of eight.

   The route suite also lacks the expressly required production-route cases for contradictory flags, an unflagged endpoint after an earlier flag, and interruption during a control. Some related helper tests exist, but that is not the registered route coverage.

   **Correction:** Add a genuine G3/G4 comparison at **8 versus 32**, under the registered policies, with all attempts below eight and full checkpoint/output equality; add the missing route cases. The tests-first commit chronology is supported, but the coverage claim needs qualification.

10. **[P2] A2’s continuation median is 13, not 14.**

    **Evidence:** [Record:79](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-3e_capture_budget__2026-12-13.md:79) reports 14. The 22 continued attempts have evaluation-count frequencies:

    `10×6, 11×4, 12×1, 14×4, 23×1, 32×6`.

    The two central values are 12 and 14, giving **13**.

    **Correction:** Change that median to 13. The remaining continuation-table counts reproduce, including A3’s three unflagged commits at exactly evaluation 32.

11. **[P3] Several bookkeeping labels need correction.**

    **Evidence and correction:**

    - [Prereg:348](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-12-W4b-3e-capture-budget-prereg.md:348)’s root breakdown omits **19 files**: `w4b2c` 2, `w4b2j` 3, `w4b2n` 4, `w4b2q` 2, `w4b2s` 3, `w4b2w` 1, `w4b2z` 4. They are present in the manifest; complete the breakdown.
    - [Record:47](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-3e_capture_budget__2026-12-13.md:47)’s **1,505 s** is SA’s recorded reader interval, not combined SA-and-S wall time.
    - The archive-size figures use **GiB**, not decimal GB. `du -sk` reports **70,446,792 KiB** overall, **31,828,556 KiB** for A1 and **15,490,288 KiB** for A3: approximately **67.18, 30.35 and 14.77 GiB**. Label the units accordingly.
    - The 8–16-hour estimate comes from prereg §7/§11-6, not §13; call P5’s statistic “refinement events” rather than the ambiguous “intervals.”

## Verification performed

- **History and conduct:** Inspected `git log --reverse --stat 750c6a4^..HEAD`, implementation/test changes, the replay fixes, and `git diff --name-only 97263c0..HEAD`. Tests precede their implementations/fixes; the original tests were not subsequently rewritten. Every archived run/stage binding names `97263c0`; the only later commit is the record, after S. Both prereg-review SHA-256 values match their cited prefixes.

- **Execution:** Launch records and logs support the amended order, fresh controls and all three meters. No unregistered native arm or omitted registered native stage was found. No B2, Stage B or E ran; `stage_B.log` contains the build gate B. Registered caps and allowance calculations reproduce, including A2’s allowance-limited deadline of **68,136.682 s**. Charged Stage A launch time is **40,584.189 s**. AC records and `caffeinate` launch commands are present.

- **Binding:** Rehashed **3,185,899 distinct files**, covering the source/comparator manifest, executable/libraries, every available W4b3e seal and the inspected W4b3d comparator seals. **Zero hash discrepancies, additions or removals** were found. Regenerated inventory membership exactly matches B. B/SA/S hashes reproduce the record’s prefixes.

- **Native gates:** Re-ran the read-only full replay comparisons. N32 and N0 pass with the counts above. All raw differences fall within the enumerated stream provenance, ledger wall time, native-log, metadata-prefix and timing-column exemptions; checkpoints and remaining files match byte-for-byte. N0’s ancestry passes with **offset 16**, quarter **104**, two boundaries, one commit and **16 uniquely owned launches**, including the pending remainder.

- **A0:** Independently reconstructed A0a’s projection in memory and verified it against the existing projected archive. All three `max_iter=32` assertions hold; activity is zero. Identity reproduces across **309 records, 69 series entries, 81 checkpoints, 639 native/log comparisons and 701 stream events**, plus meters. A0b reproduces all **1,640 keys**, departure maximum **0.4008201741 b**, D160-distance maximum **2.4376395938 b**, and **109 exceedances**, within the frozen thresholds. Its recomputation used the bound G2 schedule to avoid the call-capture helper’s temporary-directory creation.

- **Stage A:** Independently counted attempts, evaluations, commits, continuations and refinement events; joined every commit to its accept; recomputed accepted head/capture residuals from vectors.

  | Arm | Commits | Continued | Refinements | Flags | Verified result |
  |---|---:|---:|---:|---:|---|
  | A0a | 80 | 0 | 0 | 0 | Reached; A0a passes |
  | A0b | 79 | 0 | 0 | 0 | Reached; A0b passes |
  | A3 | 190 | 155 | 54 | 39 | Flag stop at 0.437363 d; valid decisive prefix |
  | A4 | 189 | 0 | 0 | 0 | Complete; S1–S5 pass |
  | A2 | 195 | 22 | 6 | 0 | Complete; S1–S5 pass |
  | A1 | 381 | 521 | 173 | 169 | Disk stop at 0.684788 d; valid decisive prefix |

  All four control schedules match exactly. All three piece-meter links reproduce. There are **three caught aborts in A1**, zero in the other arms, and no rung-4 launches.

- **P5 and scoring:** All refinement counts reconcile with exported logs. The strict start boundary gives **G4 A3: 7 prefix + 47 later**, versus **G3: 13**. G3 attempts 114 and 118 correctly count despite ending at 315,532 units; an end-based count would incorrectly give 11. A2 gives **6 versus 24** over its completed horizon. Recomputed scores are **P1 hit, P2 miss, P3 hit, P4 hit, P5 hit**.

- **Disk interpretation:** A3 first reaches three consecutive flags at its final chunk. A1 never exceeds two consecutive flags and ends unflagged; its recorded stop is the disk rule. The approximately 15 GB remaining does not invalidate intact, verified evidence. A1’s completion remains unresolved, while its earlier flags decide P4.

- **Tests:** Ran the read-only subset with `PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -B -m pytest -p no:cacheprovider -s -q … -k 'test_E or test_F5 or test_F11'`: **32 passed, exit 0**. Archived JUnit independently confirms **46 package passes, 1,963 network passes plus two expected failures, and 207 cases passes**, including all eight route tests. Also ran the in-memory malformed-input probes described above.

No files were edited and no native models were rerun.