Accept with corrections — the landed numerical readings, replay outcomes and P1–P5 scores reproduce, but several registered gate checks, feature reports and claims remain incomplete.

The P1 findings below are demonstrated gate or scoring defects on in-memory probes; none changed attempt 2’s reconstructed results.

1. **[P1] G-A does not enforce the registered completeness and consistency rules.**

   **Evidence:** [w4b3c.py:256](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3c.py:256) checks structural properties but not the required A-1 fields. Removing `contact`, `resid_max`, `limiting` or `resid_raw_m` from an evaluation still passes G-A. Removing `contact` from A1 attempt 47 also leaves root 42 eligible.

   Two further probes pass incorrectly:

   - Making flagged attempt 47’s terminal R equal 0.5 leaves G-A true; only its projection reports `"consistency"`.
   - Removing A3 quarter 117 while retaining the later quarter 119 passes `cut=True`. This permits a hole *before* the observed stop, rather than only an unrun suffix.

   These contradict prereg §§3, 11-5, 11-7 and 12-6. Moreover, [scoring:307](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3c.py:307) treats P1’s `"not read"` status as a demonstrated miss.

   **Correction:** Validate required fields, component indexing, consistent lineage metadata and flag/R consistency before reading; restrict cut exemptions to the actual trailing remainder. Propagate failures as “not read” and distinguish unavailable evidence from a prediction miss. Add tests for these cases. The actual archived populations passed my independent checks.

2. **[P1] Gate I can pass missing scientific series and silently omit registered books.**

   **Evidence:** [series_equal:550](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3c.py:550) skips any field absent from the archive. Consequently:

   - `series_equal({}, {}, …)` passes.
   - Removing `seg_capture` or `m40_booked` from both actual comparison dictionaries passes.
   - Altering `m49_pieces` leaves the comparison passing: that exported book is never compared.

   The iterate-level M49 records **are** compared, but that does not validate the separate exported book. The registered omission-on-both-sides test is absent; [T14:331](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b3c.py:331) itself accepts fixtures lacking several required series.

   Also, [end_equal:581](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3c.py:581) removes `refine_meta` from both sides: adding an unexpected nonempty refinement queue to the replay checkpoint still passes.

   **Correction:** Require the complete registered field set and lengths independently on both sides, compare exported M49 books, and reject unexpected replay refinement metadata. Preserve the registered source-side projection and `n_near` increment comparison. Direct comparison found the actual M49 books equal in all three B0 runs.

3. **[P1] The repaired launch contract still accepts insufficient evidence.**

   **Evidence:** [launch_equal:247](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3b.py:247) correctly abandons “Problem solved implies endpoint,” but checks only table presence/nonemptiness, not its required dump or completion evidence.

   In-memory probes accepted:

   - A `"failed"` launch with `kinsol=None`, an empty table and no pressure file on both sides.
   - A `"completed"` launch with a pressure hash but a table containing only the initialization dump.
   
   The tests even accept the same completed fixture as `"early_dump"` ([test_e3:236](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b3c_carry2.py:236)). Thus outcome equality does not establish that the evidence supports that outcome.

   **Correction:** Validate each outcome against its stop time, dump marker/time and required failure evidence, then compare the two valid evidence objects. Require an evidenced abort before allowing no table. Add symmetric-missing-evidence tests.

   The actual exceptions are sound: A1 B0 has two matching early dumps and four matching failed launches, each failed launch having no pressure output and last KINSOL return 3. §14-1 repaired the reported false rejection without changing those outcomes.

4. **[P1] A deadline can erase a demonstrated B-tile failure from P5.**

   **Evidence:** When a child dies without its result record, [_launch_child:1072](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3c.py:1072) saves only a censored outcome. [stage_Bt:1300](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3c.py:1300) then reads that record without inspecting the surviving iterate stream.

   An in-memory orchestration probe returned `"censored"` and P5 `"unscored"`, with zero calls to the tile reader, even when that reader was supplied a demonstrated flagged leaf. Prereg §11-10 explicitly makes an observed flag a failure despite a subsequent deadline.

   **Correction:** Recover complete commit events from interrupted tile streams and apply demonstrated-failure precedence before censoring the remainder. Report attempted, committed and unrun leaves separately. No landed launch timed out, so the observed P5 hit remains valid.

5. **[P2] Stage A omits substantial registered diagnostic output.**

   **Evidence:** [attempt_summary:192](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3c.py:192) and the archived A record contain terminal r/c, R trajectories and signed component trajectories. They do not report the registered per-evaluation head/capture series, relaxation factors, switching inventory, drywell mask complements, or the requested state inventory. Family/component changes are not systematically marked.

   [read_lineage:876](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3c.py:876) supplies separate head/capture ratios only for flagged paths. [stage_A:998](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3c.py:998) computes host censuses only for the six flagged roots, not the resolved-control populations required to receive the same features. Refinement work is also not reported separately as §11-9 requests.

   **Correction:** Add an explicitly identified, archive-derived supplement containing the omitted registered features and control censuses; preserve the original records. Narrow claims that Stage A completed A-1 through A-4 until then. The implemented fixed-head indexing through `names` and largest-gap capture selection reproduce correctly.

6. **[P2] Carry-forward (d) and (e) remain weaker than advertised.**

   **Evidence:** The read-only validation portion of [project_a0a:334](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3b.py:334) passes synthetic archives with an empty `refine_depths` array for two chunks, no stream header, or no checkpoints. Existing checks validate values encountered, without requiring the complete expected population.

   [child_records_equal:119](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3b.py:119) requires one integer child ID and the correct parent reference, but accepts a child whose ID equals its parent’s ID, or an arbitrary ID such as 999. The [N50 caller:749](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3b.py:749) does not supply or validate expected child IDs.

   **Correction:** Require the header, checkpoint coverage and array lengths; validate the complete parent/child identifier relationships against commits and refinement records before stripping them. Extend the tests beyond incorrect parent references. These are maintenance defects; they do not invalidate this package’s reconstructed B0 comparisons.

7. **[P2] Carry-forward (g) seals the source archive, but not the complete gate-output inventories on reuse.**

   **Evidence:** [bound_seal:759](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3c.py:759) seals the source arms and parent records. N-I hashes its result JSON files, while [stage_Bt:1285](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3c.py:1285) checks those hashes only when reusing an eligible N-I lineage. Replay directories have traced file hashes, but no complete inventory seal checked on consumption. Existing non-N-I B0 records are consumed directly.

   **Correction:** Seal and verify the gate records and their replay-output inventories before reuse, including additions and removals. Distinguish source sealing from gate-output sealing in the record. All currently recorded traced-input hashes matched during this review.

8. **[P2] The control interpretation overstates what the correctly computed table shows.**

   **Evidence:** The table in [record §4.3:103](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-3c_late_flags__2026-12-10.md:103) reproduces. Its interpretation does not:

   - A3’s child X exceeds its parent’s on **6 of 12** paths, not “usually”; the other six decrease.
   - Thus [§0:30](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-3c_late_flags__2026-12-10.md:30), “Only A2’s resolved lineages show X falling,” is false.
   - Six of A1’s nine control paths pass through a discarded depth-1 attempt. Their ρ1 values are not nine observations of “children that converged.”
   - These descriptive, path-weighted X ratios do not test the separate maximum-based eligibility rule. The categorical recommendation in [§10:179](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-3c_late_flags__2026-12-10.md:179) exceeds that evidence.

   **Correction:** Retain the table, state the proportions and intermediate-attempt dispositions, and conclude only that increasing X can coexist with successful refinement. Keep descriptive ρ comparisons separate from the M/σ projection. Neither these controls nor unsupported projections establish that further refinement cannot help A3.

9. **[P2] “Not replayed” is false unless qualified as “no finer B-tile.”**

   **Evidence:** [record §0:21](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-3c_late_flags__2026-12-10.md:21) says no A3 lineage is replayed; [§9:165](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-3c_late_flags__2026-12-10.md:165) says A1 root 18 and every A3 lineage were not replayed.

   Both attempts contain B0 replays of **A3 root 102 and A1 root 18** under N-I.

   **Correction:** Say those lineages received identity replays, while no A3 lineage—and neither A1 root 18 nor 49—received a finer B-tile. Retain the correctly stated limitation that deeper-refinement efficacy remains untested there.

10. **[P2] The extra pre-B native dry-check lacks independently reviewable evidence.**

   **Evidence:** [prereg §13:430](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-07-W4b-3c-late-flags-prereg.md:430) retrospectively describes a native G3-flag replay of W4b-3b’s N50_A3 lineage, outside the amended B0/B-tile inventory and without binding. [record:158](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-3c_late_flags__2026-12-10.md:158) says its scratch outputs were deleted.

   Its asserted bit-for-bit identity therefore cannot be checked against the supplied archives. This is additional native execution beyond the preregistered experiment, although disclosed before B and concerning an already-read lineage.

   **Correction:** Label it explicitly as an additional engineering diagnostic, retrospectively reported and unauditable here. Do not count it as registered validation evidence. The separate tests-first breach is already clearly disclosed; commit ordering alone cannot verify when drafts or failing test runs occurred.

11. **[P3] One head-ratio summary loses a materially different second path.**

   **Evidence:** [record §4.2:99](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-3c_late_flags__2026-12-10.md:99) gives A1 root 18’s head ratios as “1.26 then 0.09.” The two quarter ratios are **0.0944722256** and **0.0621910680**.

   **Correction:** Write “1.26, then 0.062–0.094.” The path table and scores are unaffected.

## Verification performed

All work was read-only. No files were edited and no native simulations were launched.

- **History and execution:** Inspected `git log 799950e^..HEAD`, commit diffs, both Stage A notes, launch records, chain logs and JUnit XML. Attempt 2 followed **B → A → committed note → N-I → Bt → R**. Between B at `58c5148` and the readings, the only commit was Stage A’s note, `606bbba`. §14-1 was committed before its repair tests, repair and fresh B; the repair diff stayed within the named launch-contract work. Attempt 1 stopped after N-I and contains no B-tile.
- **Binding:** Python SHA-256 verification matched **210,380 sealed files**, with no inventory additions/removals; **79 source files**; the executable; **seven libraries**; the configuration; and **3,890 traced-input hashes**. Both Stage A record hashes and N-I’s referenced result hashes matched.
- **Independent Stage A reconstruction:** Parsed raw events, applied updates/acceptances, rebuilt descendants and maximal paths, and checked all **35 lineages**. Recomputed the summaries for **904 lineage evaluations**, including fixed-component signed trajectories, R, X, M, q, statuses, ratios and projections: **zero differences** from the saved summaries. Unrefined-control summaries also matched.
- **Populations and selection:** Reproduced six flagged roots, twelve flagged paths, 29 resolved roots, the registered unrefined controls, offsets and cut remainders. Only **A1 root 42** qualifies, at depth **4**, from both flagged paths; their σ values are **0.4036709028** and **0.3839271395**. Every other flagged-path projection is unsupported.
- **Controls:** Recomputed ρ1 medians **A3 2.7986924285**, **A1 3.8402704801**, **A2 0.3259886232**; ρ2 medians **A1 1.7754820946**, **A2 0.4567458201**. Counts, ranges and unrefined-control evaluation counts reproduce.
- **Census:** Reconciled all source launches to evaluations and native decks: **A1 670, A2 2,910, A3 1,379**. No KINSOL logs were missing. The six reported flagged-lineage launch/failure censuses reproduce.
- **Gate I:** Re-executed its read-only comparisons and independently compared aligned records, series, host/piece rows and exported M49 books:

  | B0 replay | Evaluations | Native launches | Boundaries | Result |
  |---|---:|---:|---:|---|
  | A3 / 102 | 22 | 44 | 4 | Equal |
  | A1 / 18 | 27 | 60 | 5 | Equal |
  | A1 / 42 | 29 | 58 | 5 | Equal |

  The actual alignments skip only the registered initialization rows. Staged copies match their sources.

- **T4:** Independently reconstructed the recursive split: **2,368 base units → 16 × 148**. All 16 leaves commit unflagged, using **96 evaluations**, and reach **0.07743399999999993 d**. Terminal R spans **0.1997847307–0.9354579678**. The first leaf converges at evaluation 8. The reported margins are supported, but provide no full-run robustness evidence.
- **Scores and allowance:** Recomputed **P1 hit, P2 hit, P3 miss, P4 miss, P5 hit**. Charged launch time is **410.7976314 s**, reproducing the reported 411 s.
- **Tests and probes:** Ran **73 existing test cases** selected to avoid filesystem-writing fixtures, using Python `-B`, disabled bytecode/cache output and no capture; **exit 0**. This included the in-memory refinement, checkpoint and drywell transaction tests. Separately ran the malformed-input probes described above. Archived B XML confirms **101 package passes, 1,738 network passes plus two expected failures, and 207 cases passes**.