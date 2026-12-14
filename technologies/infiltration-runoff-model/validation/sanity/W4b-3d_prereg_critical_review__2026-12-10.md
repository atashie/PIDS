Amend before building — the archive can support a useful diagnostic, but the contraction claims, cap test, scoring rules and quarter-replay contract need correction first.

1. **[P1] The proposed slope does not establish capture-map stability.**

   **Evidence:** The [registration:41](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-10-W4b-3d-capture-iteration-prereg.md:41) interprets consecutive-evaluation secants as a capture-map derivative. However, [coupler.py:2416](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:2416) changes the head trials alongside delivery; network outputs, accepted exchange, caps and piece ponds consequently change too. These observations do not isolate a derivative with other inputs fixed.

   There is a useful, narrower identity. Write \(T_i=\max(R_i+c,0)\) and \(e_i=A_i-T_i\). Under M47, \(A_{i+1}=T_i\), so
   \[
   \frac{e_{i+1}}{e_i}=\frac{T_{i+1}-T_i}{A_{i+1}-A_i}.
   \]
   The registered \(g_i\) equals this **observed signed gap ratio** when clipping is inactive at both evaluations. Across clipping transitions, its numerator must use \(T\), not \(R\). Even then, it describes this coupled trajectory, not an autonomous scalar capture map.

   Moreover, the signed median in [A-2/A-3:62](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-10-W4b-3d-capture-iteration-prereg.md:62) can misclassify net growth. A synthetic sequence of ratios \(-2,0.5,2\) has median \(0.5\), although the gap magnitude doubles across those transitions. A genuinely contracting sequence can also remain above tolerance after eight evaluations; that does not establish “something other than the update.”

   **Amendment:** Report target-based signed gap ratios and the whole-vector residual \(E_i=\|A_i-T_i\|_\infty\). Freeze exactly three transitions within the last four evaluations, denominator guards and missing-data rules. Report absolute ratios, their maximum and cumulative change; use descriptive labels such as “uniform observed decrease” or “mixed/nondecreasing.” Treat 0.8 as a convention, not an eight-evaluation convergence guarantee. A causal stability claim would require separately registered perturbations or analysis of the coupled iteration.

   P3’s rationale also needs qualification: for a hypothetical scalar derivative \(\lambda\), relaxation changes it to \(1-\omega+\omega\lambda\). At \(\omega=0.5\), contraction requires \(-3<\lambda<1\). P1’s unsigned “slow or unstable” prediction does not imply that relaxation will help.

2. **[P1] A-4 conflates predictor, evaluated cap and accepted capture.**

   **Evidence:** The [cap test:72](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-10-W4b-3d-capture-iteration-prereg.md:72) assigns “cap-bound” from equality with a capped plan, and “pond-bound” otherwise. But equality with \(\min(W/d,\mathrm{cap})\) can occur when the **pond** limits the request. Inequality can reflect partial host acceptance or policy scaling, rather than pond limitation.

   The code distinguishes:
   
   - The chunk-start predictor, including M49’s no-arrival pond recurrence and spill depletion: [coupler.py:1303](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1303).
   - The evaluated cap at the network end state, using the whole chunk duration, outlet flow, positive net axial outflow and positive accepted exchange: [coupler.py:1618](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1618).
   - Refreshed piece requests, policy-scaled drains and checked capture: [coupler.py:1742](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1742) and [1923](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1923).

   **Archive feasibility:** This is not limited to segment totals. Every inspected evaluation has M49 cell identities, evaluated `cap_m_d`, and per-piece starting ponds, requests, drains and captures. The predictor’s cap is not separately exported in `m47.plan_m3`; recovering it requires the bound construction and attempt-start checkpoint. `plan_m3` alone cannot recover a cap hidden by the minimum operation.

   Finally, the drywell has **no sump cells**: [w4b_ladder.py:930](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b_ladder.py:930). Its fullness can influence channel capture through network coupling, but its own \(V_{\max}-V\) is not directly the sump-capture cap assumed by P2’s basis.

   **Amendment:** Test evaluated cap activity per cell and piece by comparing \(W/d\) with the evaluated cap. Separately test capture against the scaled requested volume. Specify equality, mixed-piece, zero-request, partial-acceptance and unavailable cases, and the rule aggregating them to a quarter. Keep predictor accuracy separate. Rewrite P2 against that definition. Terminal cap activity establishes an association, not the causal dependence of capture on delivery.

3. **[P1] The prediction and replay outcome tables are not exhaustive.**

   **Evidence:** In [§5:99](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-10-W4b-3d-capture-iteration-prereg.md:99), P3 has an unscored case only when “none read.” One successful lineage plus two unavailable lineages fits neither its hit, miss nor unscored rule. P1 does not explicitly distinguish “not read” from “any read otherwise”—the precise scoring problem carried forward as (j).

   The [Stage B table:93](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-10-W4b-3d-capture-iteration-prereg.md:93) also mixes arm outcomes with lineage readings. BR succeeding while BM aborts or times out has no unambiguous treatment. “A deadline” must not erase a demonstrated BR failure, nor does an unavailable BM necessarily prevent scoring a prediction about BR.

   **Amendment:** Freeze separate arm statuses: successful completed quarter, flagged completed quarter, evidenced model abort, censored/unrun, and crash. Define the lineage comparison from those statuses, preserving partial evidence. Require success to include exactly one commit at the prescribed endpoint.

   Score each prediction directly:
   
   - **P1:** miss on any readable counterexample; hit only when the entire frozen attempt population satisfies it; otherwise unscored.
   - **P2:** after repairing A-4, hit on five demonstrated qualifying quarters; miss when five have become impossible; otherwise unscored.
   - **P3:** express the intended predicate directly as BR success on all three planned lineages. Any evidenced BR failure is a miss; all three successes are a hit; otherwise unscored.

   Apply demonstrated-failure precedence separately to each prediction. Explicitly reconcile expected model-abort outcomes with the inherited “continuation after a failure” rule.

4. **[P2] M52 needs an executable contract, including an exact legacy branch.**

   **Evidence:** The basic M47 description is substantially correct: initialization, clipped target, unrelaxed assignment, joint convergence test and signed committed carry match [coupler.py:2368](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:2368), [1348](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1348) and [2506](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:2506).

   But the [proposed expression:89](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-10-W4b-3d-capture-iteration-prereg.md:89), \(A+\omega(T-A)\), need not equal direct assignment to \(T\) bit for bit when \(\omega=1\). A synthetic floating-point check confirms that distinction.

   **Amendment:** Specify:

   - Absent option and \(\omega=1\) execute the existing assignment path exactly; validate finite \(0<\omega\le1\).
   - First delivery remains the existing predictor plus carry, clipped at zero. Later relaxation uses the already clipped target.
   - Convergence uses the **unrelaxed mismatch** \(\|A-T\|_\infty\), not the smaller update magnitude. Head Aitken inputs remain unchanged.
   - Commit the evaluated delivery; carry remains signed \(c+R-A\), without relaxation or clipping. Report debt separately from clipped residual convergence.
   - Preserve rollback and refinement transactions. Recompute each child’s predictor for its own duration and start state; rejected parents do not advance carry.
   - Preserve M47’s refusal of ordinary halving and `hold_rate`: [coupler.py:489](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:489).
   - M52 changes whole-chunk network delivery only. M49 keeps its evaluated coarse cap frozen across pieces, refreshes ponds, and aggregates checked piece captures as before.

   Define identity’s compared objects and any provenance-only exemptions. Include clipping, signed carry, refinement rollback, piece failures and restart cases in the independent mock tests.

5. **[P2] The quarter starts are valid, but inherited gate I uses the wrong endpoints.**

   **Evidence:** Structural archive checks confirm these mappings:

   | Root | First quarter attempt | Start checkpoint | Quarter end checkpoint |
   |---|---:|---|---|
   | 102 | 104 | `c0097.npz` | `c0098.npz` |
   | 108 | 110 | `c0101.npz` | `c0102.npz` |
   | 114 | 116 | `c0105.npz` | `c0106.npz` |

   All three first quarters share their root’s start, and their native names confirm restore offset 16. The start checkpoints have the expected empty queue, cursor, identifiers and M47/M49 tags.

   However, [w4b3c.py:1144](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3c.py:1144) takes its end checkpoint and boundary interval from the whole-lineage `ROOTS` table. Merely passing a one-quarter tiling does not change those endpoints. Each actual quarter-end checkpoint also has two pending refinement entries, including for roots whose whole lineage was not cut.

   **Amendment:** Freeze the table above and a quarter-specific gate. Validate the two pending source queue entries before excluding source refinement metadata; reject unexpected replay refinement metadata. Compare exactly two boundaries, one committed chunk, its evaluations, books, rows, pieces and owned native launches. Preserve the ordinal/name mappings and `n_near` increment rule.

   **BM can be a clean single change:** launch independently from the same projected checkpoint and one-quarter schedule, changing only `max_iter: 8 → 32`. Assert the configuration difference and equality of the first eight evaluated physical outputs/books; continuation and retention metadata legitimately differ at the eighth evaluation.

6. **[P2] Freeze population semantics and complete the feature rules.**

   **Evidence:** The [population definitions:51](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-10-W4b-3d-capture-iteration-prereg.md:51) are largely recoverable, but should specify their counting unit. Structural reconstruction gives:

   - F: **14 distinct attempts** in the union of the seven flagged paths.
   - C1: attempts **99, 100, 101, 107, 113** under the literal inclusive time-window rule.
   - C2: **20 refined roots, 68 distinct attempts** when all observed descendants are included.

   Shared ancestors otherwise risk being repeated per path. “Without a full drywell” must not become an outcome-based C2 exclusion. Also, “the same features” on converged controls encounters A-3’s missing case for a capture gap already within tolerance.

   **Amendment:** Freeze these structural populations and deduplication rules before features; validate convergence/fullness descriptions rather than silently filtering on them. Retain maximal-path relationships separately.

   Specify whether “last four evaluations” means the three internal pairs; require finite inputs and a defined minimum number of pairs. Add a capture-converged category before ratio classification. Apply stream updates before reading relaxation factors. G-A must validate segment ordering, dimensions, M49 cell/piece coverage and required fields—not merely the original W4b-3c field set. Explicitly report target-clipping activity and component changes.

7. **[P2] Carry-forward (j)–(o) is incorporated, but its application and supplement are incomplete.**

   **Evidence:** [§6:109](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-10-W4b-3d-capture-iteration-prereg.md:109) does explicitly require all six fixes; they are not absent. Their authoritative definitions are in [W4b-3c record:227](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-3c_late_flags__2026-12-10.md:227).

   The package needs:
   
   - **(j):** expanded archive validation and unavailable-evidence scoring.
   - **(k), (l):** complete quarter identity comparisons and independently validated native outcomes.
   - **(m):** recovery of a committed quarter from a stream when interruption prevents the result record.
   - **(o):** sealed gate records and complete output inventories on consumption.
   - **(n):** promised maintenance; its A0 projection component is not evidence for these quarter replays, although identifier validation remains relevant.

   A-6 also omits the state inventory and separately reported refinement work listed in [the parent’s outstanding inventory:175](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-3c_late_flags__2026-12-10.md:175). Its A3-only scope does not complete the entire earlier A1/A3 supplement.

   **Amendment:** Add an explicit applicability/test matrix. Enumerate the supplement’s state fields, fixed-component trajectories, switching definitions, control censuses and discarded work. Label it an **A3 supplement** if A1 remains out of scope; preserve the original records.

8. **[P2] “Archive first” has no binding replay-selection rule, and the operational binding needs extension.**

   **Evidence:** The [opening:7](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-10-W4b-3d-capture-iteration-prereg.md:7) and [parent closure:241](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-3c_late_flags__2026-12-10.md:241) make replay conditional on the archive reading. Yet §4 schedules both interventions on every lineage without a condition.

   The inherited [binding helper:759](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3c.py:759) seals W4b-3b arms and records; it does not automatically bind the newly consumed W4b-3c records, review, amendments or quarter-specific projection recipe.

   **Amendment:** Either register a deterministic replay-eligibility rule now, or explicitly amend the design to unconditional tests of two fixed interventions. Do not let the builder choose after Stage A.

   Bind the final registration, population recipe, readers/scorers, consumed parent evidence, quarter checkpoints, construction, executable/configuration and staged inputs before use. Seal Stage A and gate outputs and verify them on consumption.

   The stated runtime estimate is reasonable as a planning estimate. Make the one-hour allowance executable: inherited per-launch cap limited by remaining allowance, process-group termination, all failed/killed/repeated launches charged, and explicit handling of allowance exhaustion. Preserve the fixed order and prohibit unregistered tuning or native dry checks.

9. **[P2] The prior-knowledge disclosure should distinguish already produced features from new readings.**

   **Evidence:** [§0:20](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-10-W4b-3d-capture-iteration-prereg.md:20) discloses the late-flag summaries, but more closely related evidence already exists:

   - W4b-3c’s `W4b3c_A.json` contains terminal-selected `capture_component`, `capture_signed`, fixed head trajectories and combined residual trajectories. Those fields are generated by [w4b3c.py:188](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3c.py:188).
   - Attempt 2 already contains a root-102 identity replay encompassing its first quarter.
   - The lineage selection and late-time control window are informed by previously observed outcomes.

   **Amendment:** State that this is a new analysis of an already examined archive. Distinguish previously published/generated features, the structure-only check, and genuinely new slope/cap/intervention results. I found no evidence that the new slopes or cap-test outcomes were inspected or used to tune the thresholds; filesystem evidence cannot establish what someone previously viewed. “Structure only” can describe the specific feasibility check, but should not imply that all related features were unseen.

**Verification performed**

Read-only inspection of the registration, parent registrations/records/review, coupler, host and replay code; structural parsing of all three source streams; checkpoint and quarter-offset checks; inspection of W4b-3c attempt-2 artifacts; and SHA-256 verification of 12 inspected source files against its seal. Synthetic arithmetic checks tested the signed-median and floating-point identity issues.

No files were edited, tests/builds or simulations launched, or population delivery/capture values, gaps, slopes, cap-test outcomes or prediction scores calculated or reported.