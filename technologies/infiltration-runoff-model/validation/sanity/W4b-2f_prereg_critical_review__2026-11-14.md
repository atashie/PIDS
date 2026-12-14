**Amend before building.** The archive-only correction is justified, and keeping W4b-2p’s registered **“incomplete”** row separate is correct. C1–C7 addresses all seven categories in record §13.3, but does not yet define a complete, internally consistent acceptance contract. Make the following amendments in numbered order.

1. **[P1] Make E1 validate a fixed contract, independently of L’s declarations.**

   C1-i lets L describe its arrays; C2 then validates against that description. This permits the original failure in another form: omit an output **and its schema entry**, or shorten both an array and its declared dimension. “Present and non-empty” also accepts wrong samples, duplicate mapping keys, invalid states and nonfinite payloads. ([Completion:89](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-14-W4b-2f-completion-prereg.md:89))

   Register required field families, dimensions, coordinates, units, permissible states and conditional nulls independently of the produced manifest. Require exact mapping-key coverage and uniqueness, actual payload counts, and agreement between arrays and JSON summaries—not merely matching declared counts. Distinguish legitimate unread/unmapped evidence, with reasons, from missing content.

   Include deletion of both payload and schema, wrong shape with a matching false declaration, duplicated samples, and finite but incorrect recompositions among the negative cases. Otherwise another false E1 pass remains possible.

2. **[P2] Complete C1’s output definitions; several inherited requirements remain missing or ambiguous.**

   The following need explicit registration:

   - **Residuals:** the parent requires ε **per substep and row**; C1-a promises a cumulative residual. The implementation resets its residual prefix at each fine-chunk start, while exchange accumulates across chunks. Specify both the substep residual and chunk prefix, or an explicitly approved equivalent representation with chunk offsets and differencing rules. Flattened timestamps alone are insufficient because chunk endpoints repeat. ([Parent:612](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-13-W4b-2p-pathway-prereg.md:612), [driver:649](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:649))
   - **Host domain books:** the parent requires the six domain books on each arm’s reported host-step paths. C1-d adds them at common C/H times, but does not explicitly complete those per-arm paths. **Read-only diagnostic D3:** the existing NPZ has 1,302 host arrays and no `host_*dom_*` arrays. ([Parent:189](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-13-W4b-2p-pathway-prereg.md:189), [completion:79](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-14-W4b-2f-completion-prereg.md:79))
   - **Common host prefixes:** define a common accumulation origin for C and H, including H’s second fine chunk. “Inside the chunk” does not distinguish parent-chunk from fine-chunk accumulation.
   - **Shares and windows:** specify canonical versus raw M43 samples, row ordering, signs, null representation and applicable comparisons. Existing comparison arrays have 3,201 canonical samples and row shape `(3201,19)`; the 3,120 interiors are a distinct population. State whether window extrema concern cumulative values, entry-relative increments, or both, including tie-breaking and signed values.
   - **T_c and pathway tables:** name endpoint populations, total/row scope, tolerances and failure consequences. **D5:** E contains 48 total-level T_c records. State how those identities interact with Z9, which the parent explicitly excludes from E1. Define the P-item population and phase grouping, and distinguish fate counts from carry-state counts. ([Completion:84](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-14-W4b-2f-completion-prereg.md:84), [parent:830](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-13-W4b-2p-pathway-prereg.md:830))

   Also resolve the row-observable scope: parent §4.2 names both V_r and Ex_r; C1-b names only V_r shares, and the existing dense arrays contain no row Ex fate. This should be an explicit interpretation, not an implementation choice.

3. **[P2] Replace the unconditional “nothing changes a label or count” claim with scoped invariants and registered corrections.**

   The claim at lines 30–31 is false as written:

   - C7 deliberately removes L_KQ/L_TQ classifications.
   - C3 suppresses labels and changes completeness outcomes on invalid evidence.
   - C6 changes erroneous prediction states.
   - New outputs necessarily change structural counts.

   **D1–D2:** both control comparisons currently contain boundary classifications and together have 20 classified NPZ arrays. Removing them is correct under the parent contract, but is still a change. ([Completion:27](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-14-W4b-2f-completion-prereg.md:27), [completion:118](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-14-W4b-2f-completion-prereg.md:118))

   Register unchanged scientific rules and expected invariance of the five labelled comparisons on valid attempt-3 inputs; separately enumerate permitted corrections.

   Two inherited ambiguities also need resolution. Parent §4.2 makes fate undefined at `D=0`, whereas the landed `fate_state` uses `|D|<floor`; §13-5 explicitly introduces that floor for **carry**. Also, `_fc` reports shares whenever D is nonzero, including below-floor supply, whereas C1-b introduces nulls there. **D2:** 612 existing boundary carry entries have an undefined state and a finite share. Specify the intended fate rule and whether nulling applies only to newly added dense shares or consistently across outputs. ([Parent:267](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-13-W4b-2p-pathway-prereg.md:267), [driver:357](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:357), [driver:1097](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:1097))

4. **[P2] Enumerate Z11’s evidence and distinguish documented defaults from missing evidence.**

   “Z11 fails when any of its evidence is missing” is not sufficiently defined. **Read-only diagnostic D6:** `feedback.halving` is absent on **all six arms**. The producer explicitly interprets its absence as `"registered"`. Requiring that raw key would reject the landed archive; silently treating every missing field as benign would retain the defect. ([Completion:99](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-14-W4b-2f-completion-prereg.md:99), [coupler.py:1991](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1991))

   Register an evidence table: required fields, allowed producer defaults, bound source establishing each default, and missing/corrupt outcomes. Include retained `attempt`, the no-supply evidence, drain configuration and Z5.

   C3 also needs shape, type and cardinality requirements—not just finiteness. Retained records currently enter a dictionary keyed by `int(k)`, which can discard duplicate keys. Define exact chunk coverage, integer identities and expected vector shapes. Specify downstream suppression separately for boundary, dense, half, window and mapping outputs; preserve independently valid books where appropriate. ([driver:505](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:505), [parent:747](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-13-W4b-2p-pathway-prereg.md:747))

5. **[P2] C4 does not fully close the binding defect, and its archive-hash rule needs a generated-record exception.**

   The landed reviews explicitly identified later-stage scientific reads **outside** the archive. C4’s first bullet addresses archive files only; recording package versions at B does not enforce later-stage external-file classification. ([Completion:109](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-14-W4b-2f-completion-prereg.md:109), [review run1:50](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2p_critical_review__2026-11-14_run1.md:50))

   Register three distinct mechanisms:

   - Scientific archive inputs: discovered at B and checked against G.
   - Generated predecessors: exact stage-specific paths, checked through required digest edges.
   - External reads: closure, frozen reviews, environment or explicitly exempt system files; unknown scientific inputs refuse the stage.

   Literally requiring every post-G archive read to have a G hash would reject newly generated Z/L records and arrays. Explicitly exempt these through their predecessor-binding mechanism, including the L→NPZ and S→NPZ checks.

   Complete the generated-file inventory: copying the driver also retains discovery JSON and JUnit files absent from §1’s short list. Specify environment revalidation after B and handling of distribution files that cannot be mapped by `importlib.metadata`. Keep the inherited hashing-only audit pause narrowly scoped.

6. **[P2] R2 needs a comparison specification, not “every value both write.”**

   The current formulation both guarantees irrelevant differences and permits omissions to disappear from the intersection. New timestamps, HEAD, paths, hashes, outcomes, schema sizes and test counts cannot match attempt 3. Its old classifications and completeness claims must not become correctness oracles. ([Completion:134](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-14-W4b-2f-completion-prereg.md:134))

   Register:

   - Scientific fields and NPZ arrays compared, keyed by stable identities.
   - Expected additions, removals and corrections.
   - Missing required baseline fields as findings, rather than silently excluding them.
   - Dimension-specific comparisons: `1e-12 L` means `1e-15 m³` for volume arrays; it does not define tolerances for times, ratios or other quantities.
   - Complete difference counts per comparison, with any display truncation separate.

   Keeping R2 nonblocking for the inherited scientific decision is reasonable. An unexpected difference must nevertheless invalidate an unqualified claim that the completion reproduces unchanged results.

   **D1:** the frozen summary still says `supported`; the integrated record says the registered result is `incomplete`. Report both historical facts distinctly alongside W4b-2f’s own decision. The separation promised at line 32 should remain.

7. **[P2] Relabel the predictions and freeze Q7’s population now.**

   **D2:** attempt 3 already contains supply labels at all 161 L_QH fine boundaries. Q7 therefore re-tabulates known labels; calling it merely “informed” understates the available information.

   Its denominator also depends on boundary ownership:

   | Interpretation of boundaries in C_S | Timing-led / total |
   |---|---:|
   | Boundaries assigned to the ending chunk | 92/118 |
   | Boundaries assigned to the starting chunk | 91/118 |
   | Unique union including both endpoints | 94/121 |

   These are **read-only review diagnostics**, not proposed replacement populations. All pass, but the counts differ. Register ownership, treatment of time zero, deduplication and inclusion of below-floor/unread units before building. Record these now-disclosed counts among registration facts. ([Completion:148](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-14-W4b-2f-completion-prereg.md:148))

   Q6’s residual-prefix result is also a reproduction: the saved maximum is **4.49049×10⁻¹⁴ m³**. Q3 is a new implementation-completeness check, not a new scientific prediction. F1’s claim that attempt 3 holds “every value” recomputed is too broad given the missing trajectories.

   Q1 must explicitly retain **74 readable even halves and six expected odd-half unread states**, rather than saying every gate passes without qualification.

8. **[P2] Register a scoring dependency table and outcome truth table.**

   C6’s fixes point in the right direction, but “prerequisite evidence is missing” and “scored the same way” leave material choices open. ([Completion:118](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-14-W4b-2f-completion-prereg.md:118))

   P4 illustrates the problem: six halves are intentionally unread. E1 requires Z10 on 59 C_S halves; E4 evaluates phase populations of 18, 15 and 13 halves. “An unread half makes P4 unscored” must identify which half and which subclause.

   Define the distinction between an evaluated false prediction, unavailable evidence, and a failed prerequisite. Preserve the historical P11 miss already recorded for W4b-2p; do not retroactively reinterpret it through the new scorer.

   Q5 should not require Q2 or Q4’s **prediction hits**: R2 may differ, or counts may differ while all scientific clauses pass, and the inherited decision can still be `supported`. Distinguish evidence dependencies from predicted outcomes. Test mixed hit/miss/unscored aggregation explicitly.

9. **[P2] §5 improves coverage but still does not fully satisfy the stage-path and real-reader promises.**

   TI-F now names the mapping outputs, and fixture-versus-real key/type comparison is an improvement. Nevertheless, “in memory, or in a toy archive” still permits helper-only tests where production-path coverage is needed. Existing toy tests synthesize B’s record and run G–S; that should be described accurately rather than called a complete B–S execution. ([Completion:150](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-14-W4b-2f-completion-prereg.md:150), [tests:498](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2p.py:498))

   Add an explicit test matrix covering:

   - Serialized L/NPZ reopening through S, including coordinated payload/schema corruption.
   - Each required missing/nonfinite field, malformed shapes and duplicate retained records.
   - Correct Z11 suppression through mappings, clauses and scoring.
   - Every binding-edge deletion, later external input, generated-array substitution and environment mismatch.
   - Independent expected values for new residual, host-prefix, T_c and share outputs.
   - Window cancellation and exact regime-mismatch counts—the run1 review named these, but §5 still does not explicitly repair them. The inherited regime test checks only that `mismatch_n` exists. ([tests:877](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2p.py:877))
   - R2 additions/deletions, unit conversion and late-comparison differences; all Q scoring dependencies.

   Keep binding valid when testing numerical/content failures, so the intended check is actually reached. For real-reader tests, assert the named mapping state and its downstream completeness/scoring effect. Continue identifying pure unit tests separately.

10. **[P2] Prefer one corrected implementation; if retaining the copy, register its identity and closure explicitly.**

   Copying roughly 2,500 driver lines and carrying another test suite creates two implementations of the same accounting contract. Git already preserves the landed source. Correcting `w4b2p.py` in a new revision, with a distinct completion entry point/output identity, would preserve the historical archive while reducing divergence.

   A separate copied driver is defensible if historical executable isolation is intentional, but then register all renamed constants, discovery environment flags, output names, attempt numbering and test bindings. Freeze the actual source baseline. **D4:** `f194d5e`’s driver matches the current file and attempt-3 driver hash.

   Explicitly include **both preregistrations and the integrated W4b-2p record** in the new closure. Merely changing `PREREG` in the copied driver’s `DOCS` tuple would drop the parent preregistration from that explicit list. The copied tests must demonstrably exercise the new driver rather than their inherited `_p()` import. ([Completion:65](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-14-W4b-2f-completion-prereg.md:65), [driver:62](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:62))

11. **[P2] Finish the units and attempt-record contract for every outcome.**

   C7 repairs mixed numeric/null lists, but does not explicitly repair context-insensitive unit validation. A global key-name dictionary cannot reliably distinguish event `b` in days from observable budgets in m³ or mm. Bind units to field paths/types and array columns, with state/index metadata distinguished from physical units. ([Completion:124](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-14-W4b-2f-completion-prereg.md:124), [driver:1982](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:1982))

   Require power/assertion evidence for **refusal and exception** records as well as `"failure"`, including preflight refusal. If collection itself fails, record explicit unavailable evidence and the error. Test that recording the failure cannot fail its own units check. Include discovery JSON if it remains a package record. Preserve the inherited checks preventing output overwrites and orphan L arrays.

12. **[P3] Re-estimate costs and retain the limits of the result.**

   The conduct rules—fresh archive, preserved attempts, no commit between B and S, and waiting for review-process completion—are appropriate.

   The cost estimates need qualification: S now opens arrays, performs R2 and checks mappings against recomputed lists. **D3:** the old NPZ alone is approximately **311 MB**. The landed review reports G hashing 16 directory digests covering 857,063 files and 29.184 GB; I did not repeat that full scan. Register what S recomputes versus reuses, and report actual per-stage time, input bytes and peak memory. ([Completion:182](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-14-W4b-2f-completion-prereg.md:182), [review run2:47](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2p_critical_review__2026-11-14_run2.md:47))

   A completed `supported` row would remain accounting consistency, with the inherited **9/13 outlet margin**, correlated populations and informed phase choices. Additional reproduction checks do not establish intervention efficacy or justify selecting a refinement on cost alone.

**Verification performed**

- Read the completion preregistration, relevant parent rules/amendments/deviations, integrated record, both landed reviews, driver, tests and relevant producer code.
- Used repository-root `.venv/bin/python -B` for read-only diagnostics D1–D7: all **8 F2 hashes**, **15 inherited frozen hashes**, and **10 predecessor edges** matched.
- Inspected archived arrays and summaries; checked **1,280 retained records**, finding no duplicate chunk keys, nonfinite named Z7 fields or invalid/nonzero clips. Verified the optional `halving` absence described above.
- Confirmed HEAD `61cf74b` and no tracked changes. Did not run tests, package stages, ParFlow, replay, meters or coupled execution; did not repeat the prior full numerical reconstruction or directory-digest scan.
- **No file was modified, created or deleted. No commit was made.**