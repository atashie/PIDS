Accept with corrections — the native gates, A0, screen outcomes and prediction scores reproduce, but the package has reporting errors and incomplete registered safeguards that should be corrected before reuse.

1. **[P1] Native summaries mix committed and discarded attempts without the registered separation.**

   [w4b3b.py:755](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3b.py:755) reads native failures from the entire directory; [line 804](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3b.py:804) likewise counts all native work. Neither separates refinement-discarded attempts as §11-6 requires.

   Reclassifying native launches by the stream’s attempt dispositions gives:

   | Arm | Committed attempts’ launches | Discarded attempts’ launches | Recorded total |
   |---|---:|---:|---:|
   | A2 | 2,510 | 400 | 2,910 |
   | A3 | 1,163 | 216 | 1,379 |
   | A1 | 426 | 244 | 670 |

   A3’s `native_failures` includes 19 discarded-attempt decks alongside 67 committed-attempt decks; A1 includes 134 alongside 160. These are decks containing KINSOL failures, not necessarily aborted phases.

   **Correction:** report committed, discarded, partial and total-work populations explicitly. Preserve the totals as costs. This changes native-work readings, **not S1–S5 or the prediction scores**. The committed host rows, M49 books and M40 booked marches did not show contamination.

2. **[P2] M51 can suppress validation failures, and the driver can downgrade an unrelated exit to numerical infeasibility.**

   At [parflow_host.py:1023](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:1023), validation errors are inspected only if `r.run()` raises. Because execution uses `skip_validation=True`, successful execution with nonzero validation errors proceeds to booking. An in-memory mock with **two validation errors booked one coupled row**. H4 tests validation failure only together with an execution abort.

   Separately, M51’s narrow rethrow is weakened by [w4b3.py:1698](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3.py:1698): the driver accepts any nonzero integer `SystemExit` as infeasible when *any* output in the latest chunk contains a recognised failure line. Calling it with `SystemExit(2)` against archived W4b-3 A1 returned `"infeasible"`, using earlier decks’ messages.

   `abort_evidence` itself implements §12-4’s predicate, but that predicate establishes qualifying evidence, not exclusive causation: an unrelated process failure after a failed KINSOL solve could also satisfy it.

   **Correction:** fail immediately on nonzero validation errors; preserve deck-specific exception context through the driver; do not reclassify an explicitly ineligible exit using other decks’ logs. Describe N51 as meeting the registered eligibility predicate. I found no evidence that these defects affected attempt 3.

3. **[P2] The reused rung reader cannot read a committed rung-4 result.**

   [w4b2v.py:246](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2v.py:246), called by `run_readings`, indexes the original four-rung `ladder_settings` and `LADDER_NAMES`. Rung 4 raises `IndexError`; I reproduced that failure.

   It also compares the chunk’s maximum rung against the aggregate row, whose native identity comes from the last piece. Those need not describe the same piece.

   **Correction:** audit each piece against the five-rung policy, then aggregate. Test a committed piece-0 rung-4 recovery followed by piece 1 at rung 0. Attempt 3 avoids this defect because its only rung-4 execution belongs to N51’s discarded parent.

4. **[P2] The binding is substantial but does not fulfil the complete consumption-and-output contract.**

   All **79 source and 765,272 comparator hashes match**. Nevertheless:

   - SA consumed **85 external files absent from B’s manifest**: 80 `w4b2k/H32p/*.pfidb` files, four `w4b2n/D_rc_fo` inputs, and `w4b2w/W4b2w_A_fo.json`. They were hashed afterward in SA.
   - B stores gate-record digests, but [require_B](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3b.py:458) does not verify those digests or their transitive inputs.
   - N51’s input digest map binds only **two of its 2,614 output files**. Its aborting deck’s KINSOL log is not bound.
   - [manifest_verify](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3b.py:420) checks listed files, not inventory additions or registered absent-file expectations.

   All recorded input digests I rechecked still match; this is a provenance defect, not evidence of alteration.

   **Correction:** freeze the missing external dependencies before consumption, seal complete gate-output inventories before accepting B, and verify that seal on consumption. Report the existing gap as a post hoc limitation.

5. **[P2] A0’s projection does not enforce its advertised preconditions.**

   [project_a0a](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3b.py:215) checks queues and selected activity indicators, but does not validate cursor progression, identifier progression, stop counts, all dispositions, or the required policy settings before removing them. Missing activity arrays default to empty populations. The stream header does not record `abort_rung` at all.

   With output operations suppressed and inputs changed only in memory, the activity check still passed with:

   - `on_limit="flag"` and `max_refine=999`;
   - checkpoint cursors and identifiers set to 999;
   - checkpoint `flag_run=9`.

   **The actual archive passes the additional checks:** all 81 A0a checkpoints have the expected queue/cursor/identifier/count values, and its call record enables M51.

   **Correction:** require the fields and validate every exempted value before projection. Record the host option in the header.

   The **§14-3 caller-header repair does not weaken the scientific identity**: it restores W4b-3’s existing shape; `window` and `contact_override` remain compared, while only the already-free caller fields are exempted.

6. **[P2] N50’s comparisons retain avoidable false-pass paths.**

   At [w4b3b.py:184](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3b.py:184), required inputs and pressure outputs missing on *both* sides are accepted. Empty step tables on both sides also compare equal. In-memory suppression of both sides’ pressures and step tables left the native comparison passing.

   Lineage checks are incomplete: a child with `parent=999` passes; the parent comparator also accepts altered depth and parent identifiers after stripping them.

   **Correction:** require nonempty complete inventories, required outputs and step tables, and exact parent/child identifier relationships before applying exemptions.

   These weaknesses did **not** produce the archived N50 passes. The required files exist, lineage is correct, the restore offset is eight, and the mapped records, native inputs/outputs, host rows and states reproduce. Exempting the discarded parent’s `retained` field is justified; its scientific trajectory remains compared, and its own evaluations are checked as discarded and unretained.

7. **[P2] Checkpoint and work-log diagnostics fall short of §12.**

   [coupler.py:1977](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1977) records only queue, cursor, next identifier and flag count, rather than the full promised metadata. More concretely, `_flag_run` is refreshed at chunk starts but not before the final checkpoint: **both A1 and A3 end with `flag_run=2`, although three consecutive flags stopped them**.

   [parflow_host.py:1033](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:1033) omits attempt identifiers and ordinary launches’ validation counts. Its work log is an in-memory list, exported after the coupled run returns; an interrupted run does not retain the promised durable launch history. M40 refinement work is aggregated into the next committed row without a per-attempt log.

   **Correction:** complete the metadata, refresh terminal counts, and persist native/M40 work with attempt identifiers independently of successful completion. Continuation from G3 checkpoints is correctly refused, so the stale count did not alter these runs.

8. **[P2] The tests and dry checks support narrower claims than the record makes.**

   [test_w4b3b_coupler.py:48](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b3b_coupler.py:48) silently skips absent scientific fields. `_sci_equal` returns success even for two empty objects. M3 compares a selected field list on a **pad mock without a drywell**; it does not perform §11-1’s promised exhaustive transaction-state checks.

   The scratch checks with binding functions replaced can establish reader execution and numerical agreement on those inputs. They cannot establish production binding, ordering, fresh-launch behaviour or crash handling.

   The record’s [line 182](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-3b_refine_on_flag__2026-12-06.md:182) says the dry check caught three defects “before a run did.” The missing `dg.m40_of` had already crashed attempt 2.

   **Correction:** require field presence; test the full transaction, drywell state and capture-only refinement trigger; distinguish reader checks from execution checks. Say **one defect was exposed by attempt 2 and two more by the dry check**.

9. **[P2] The record misidentifies the fill variable and overstates parts of the refinement interpretation.**

   The descriptions at [record:105](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-3b_refine_on_flag__2026-12-06.md:105), [record:159](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-3b_refine_on_flag__2026-12-06.md:159) and §10 need correction:

   - **A3’s drywell fill is 1.0**, including at every flagged commit. Its stop volume and capacity are both `0.051734247106743 m³`. **0.9656567653692186 is total network fill.**
   - **A1 has no drywell**: all 21 constructed segments are channels. Its **0.9842788562174395** is total network fill.
   - A1’s early flagged commits 17–18 span total network fills approximately **0.570–0.600**. A blanket high-fill description does not cover them.
   - The A1 refinement narrative omits the depth-1 refinement at **0.058844 d**. This accounts for the otherwise missing refinement in its description of the reported total of 14.
   - “V4 not run” should say **V4 stage B not run**. A2–A4 are V4 screen runs. L1 was exercised; L2 was not.
   - Refinement resolves the replayed first flags and A2’s encountered nonconvergence; it does not resolve all early A1 flags.

   **Correction:** name the measured fill variable and construction correctly, complete the refinement inventory, and keep causal interpretation separate from temporal association.

   Conversely, **“no abort occurs anywhere in A1” is supported in the pftools/M51 sense**: all 670 native `.out.txt` files contain “Problem solved,” and there are no caught aborts or rung-4 launches. There are still **28 incomplete native phases**, recovered by earlier rungs. N51’s detailed description reproduces.

10. **[P2] The universal power-gating claim exceeds the archived evidence.**

    Run and meter records support AC at their recorded endpoints. However, SA, E and S do not call `power_gate`, and their supplied logs do not retain the claimed shell-level `pmset` gates. See [stage_SA](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3b.py:962) and [stage_E](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3b.py:1022).

    **Correction:** distinguish recorded AC checks from the operator’s account of external shell gates, or preserve the launch commands and gate results. This does not demonstrate a battery launch.

## Verification performed

All computations were read-only, using `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -B -c …`. No files were edited and no native simulations were launched. Write-producing pytest suites were not rerun.

- **Registration and execution:** inspected the amended registration, both earlier reviews, frozen note, record, code and tests with `rg`, `nl` and `sed`; examined `git log af4d04a^..HEAD` and the repair diffs. §14-1 through §14-3 precede their replacement gates; the repairs are confined to their named comparison/reader/header defects. Attempt 1 stopped after failed B; attempt 2 stopped after A4’s record crash; attempt 3 followed the registered run/meter order. No B2 or stage-B run exists, correctly.

- **Disk refusal:** [stage_A.chain.log:3](/Users/arik/parflow-runs/w4b3b_a3/stage_A.chain.log:3) records refusal before restart. The disk check occurs before lock acquisition and child launch, so no launch record or run directory was created. Deleting unbound pytest scratch and retrying the fresh A0a launch under the unchanged B was consistent with that preflight rule; it was not continuation of a failed numerical run. No scientific archive difference attributable to the refusal was found. The refusal/restart logs and elapsed timing remain.

- **Integrity:** recomputed **765,351 source/comparator SHA-256 hashes**, the executable and seven library hashes, all seven gate-record hashes, and the union of **17,574 traced inputs**. No recorded digest mismatch. SA, E and S reproduce their stated hashes. Tracked working-tree status remained clean.

- **Archived tests:** parsed all nine JUnit files. Package counts were **59, 62 and 66** for attempts 1–3; each network suite had **1,673 passes and two expected failures**; each cases suite had **207 passes**.

- **N0/N50:** N0 reproduced eight evaluations, 16 decks and the end state in each arm. N50 reproduced eight discarded-parent evaluations; children had **5+5, 5+5 and 4+4 evaluations** for A1/A2/A3, with **10+10, 10+10 and 8+8 decks**. Both states and mapped host/piece rows matched. Independently calculated next lengths were **0.003122, 0.003472 and 0.003472 d**. Rechecking attempts 1–2 with the repaired comparisons also passed; their original records remain unchanged.

- **N51:** independently read the decks and logs. Rungs 0–2 failed completion; rung 3 completed with an early dump; `c0020r1p0a3d1` had **17 KINSOL failures, last code 3, and no “Problem solved.”** Rung 4 used **`ResidualTol=1e-7`, initial step `9e-6 d`, MaxConvergenceFailures 3**, and completed. The parent’s residuals ran from **825.8765566** to **21.3627668**; its two children committed unflagged.

- **A0:** A0a’s seven identity parts passed: **309 records, 69 compared arrays, 81 checkpoints, 639 natives and step tables, 701 stream lines, and the meter**. Additional metadata checks passed. A0b reproduced all **1,640 keys**: departure maximum **0.4008201741 b**; D160 distance maximum **2.4376395938 b**, with **109 exceedances**.

- **Screens:** recomputed the readers and independently checked commit/row/piece clocks, native deck durations and caps, control schedules, lineage and carry recurrence. Every committed refined child was included.

  | Arm | Commits / refined commits | S1 | S2 | S3 | S4 | S5 |
  |---|---:|---|---|---|---|---|
  | A4 | 189 / 0 | pass | pass | pass | pass | pass |
  | A2 | 213 / 44 | pass | pass | pass | pass | pass |
  | A3 | 107 / 21 | fail | fail | fail | fail | pass |
  | A1 | 38 / 18 | fail | fail | fail | fail | pass |

  **A2’s pass is genuine.** Its books residual is **−3.0112201778e-5 m³**, against **0.0133505 m³**. Its M47 recurrence error is zero and final carry is zero.

  A3/A1’s S3 failures are unreached decision windows, not demonstrated excessive window residuals. Their S4 failures are precisely M47 carry bounds: minima **−2.4367818376e-6 / −2.3014263101e-6 m³**, final maximum absolute carries **1.5832942860e-6 / 2.4397932268e-6 m³**. M49, C_sub, applicable drywell books, controls and M40 reconciliation pass.

- **References and decisions:** reconstructed all ten baselines and eight completed tightened readings from native outputs; all matched. The two wet-clay chains remain incomplete. The proceed table reproduces **V8 and V4 “not run (screen)”**; all six E criteria have that outcome.

- **Scores:** independently applied §11-7/§12-7: **P1–P4 hit; P5, P6a and P7 miss; P6b unscored**. P7 misses because completed A2 has **44/213 = 20.6573%** refined commits; incomplete A1’s **18/38** is descriptive only.

- **Negative probes:** performed the in-memory validation, unrelated-exit, rung-4, missing-evidence, malformed-lineage and projection checks described above, with all output operations suppressed.