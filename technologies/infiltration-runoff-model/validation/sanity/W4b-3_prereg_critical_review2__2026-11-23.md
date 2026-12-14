**Amend again before building.** Required amendment order:

1. Make A0a’s identity contract compatible with the changed archive schema.
2. Correct G-M26’s RC capacity equation.
3. Complete or explicitly narrow the native meter and piece-audit requirements.
4. Define the numerical-sensitivity decision rule mathematically.
5. Complete T9’s checkpoint regression.
6. Finish outcome and prediction-scoring rules.
7. Reconcile meter stages, cumulative allowances and execution order.

The findings below retain the original review’s numbering and priorities. **Six are resolved; seven are partly resolved.** I found no reason to abandon the package, but the current amendments contain gates that would reject correct implementations and leave some advertised evidence unavailable.

1. **[P1] Executable configuration — resolved.**

   §11-1 supplies the missing adaptive-rule details, uses the implemented carry algorithm rather than an archived history, requires inherited settings in the arm record, and resolves RC’s elevation setting. These are appropriate corrections. The ladder scales both nominal intervals and `adaptive_ratio` with refinement; RC’s existing constructor sets `elevation=False`. [W4b-3:350](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-23-W4b-3-transfer-rungs-prereg.md:350), [w4b_ladder.py:1114](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b_ladder.py:1114), [w4b2.py:505](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2.py:505).

   This resolves the configuration specification; it does not establish the literal archive identity now demanded by A0a.

2. **[P1] A0 comparison design — partly resolved. A0b is feasible; A0a needs a normalized identity contract.**

   **The numerical M41′/M44 identity is achievable in principle.** Both paths give the split host the same whole-chunk cap. Each piece carries its accepted last native step into the next piece; restoration restores `dt0`; the retry ladder then constructs the same initial-step and minimum-step parameters. [parflow_host.py:963](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:963), [parflow_host.py:1062](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:1062), [parflow_host.py:1121](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:1121), [parflow_host.py:891](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:891).

   **RD-CONTROLS / RD-DECK:** all 80 G2 controls exactly match `rnd(chunk/32)`, radial fraction `1/128` and 40 network steps. The existing deck audit passes **all 639 archived native decks**, including predecessor-based seeds and deck parameters.

   **Literal reuse of I0 cannot pass unchanged**, however:

   - M41′ without `chunk_controls` omits the three `m44_*` arrays; `id_series_exact` requires identical key sets.
   - Current M49 iterate records export `cap_m_d`, `removed_m3` and `capture_m3`; G2’s archived records lack them.
   - I0 includes meter and item comparisons, but §11-5 registers no A0a meter.

   These are deterministic schema/evidence differences, independent of solver reproducibility. [coupler.py:1864](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1864), [coupler.py:2015](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:2015), [w4b2d.py:1108](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2d.py:1108), [w4b2g.py:648](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2g.py:648).

   Amend A0a to compare an explicitly frozen common scientific schema, independently verify the newly exported fields and realized controls, and either supply its meter or explicitly replace the relevant I0 parts. Exact scientific-state identity remains the right regression test for changing the controls’ form; it is not a transfer test.

   **A0b’s reader choice is sound. RD-OWN:** read-only calls successfully read W4b-2v’s **160-chunk S1** and G2’s **80-chunk M47/M49 archive**; both reached eight endpoints and passed A1 and A5, with A5′ used for G2. `arm_read`, `obs_at` and `arm_acceptance` use the arm’s own schedule/count. A new arm-name/meter adapter is needed, but the fixed K_fo schedule is not an intrinsic blocker. Avoid wrapping these calls back inside `_part_u`, which still constructs schedule-bound dense evidence. [w4b2v.py:576](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2v.py:576), [w4b2v.py:596](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2v.py:596), [w4b2u.py:2122](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2u.py:2122).

3. **[P1] A0 acceptance envelope and equivalence claim — resolved for the stated continuity screen.**

   **RD-OBS:** independently reconstructed G2 and D160 OBS items have exactly the frozen **1,640 comparable keys and budgets**. Their maximum difference is **2.606604330443991 b**, at depth row 8, `t=0.29164999999999996 d`; **109 items exceed b**.

   The two clauses now bound both departure from G2 and aggregate distance from D160. They close the previous triangle-inequality loophole, and the FO-window-only interpretation is appropriate. [W4b-3:370](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-23-W4b-3-transfer-rungs-prereg.md:370).

   “No deterioration” must be understood as **no deterioration of these two population statistics**. Individual items may worsen, and the 109 exceedances may move to different keys. This is a deliberately permissive continuity envelope, not itemwise dominance or an uncertainty bound. Missing keys must fail completeness rather than shrink the population.

4. **[P1] Conservation, sensitivity and representation findings — partly resolved.**

   The decision-window books are implementable from archived host rows. The CQ windows match the existing meter, and the registered tolerances evaluate to **0.34615 L for V8** and **13.3505 L for V4**. Applying the sum of absolute residuals across contributing V4 runs is a useful joint conservation gate. [W4b-3:388](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-23-W4b-3-transfer-rungs-prereg.md:388), [w4b2.py:62](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2.py:62).

   The new sensitivity rule is not yet executable unambiguously:

   - Define the scalar quantity for each criterion: CQ ratio, saturation, blocked gain, each RC–FO contrast, clay dry–wet contrast, and loam relative difference.
   - Define “margin” for a **failed** criterion. A signed negative margin makes every nonnegative `|L1−L2|` exceed its one-third threshold, even when both levels are identical.
   - Define the nearest boundary for the two-sided CQ interval, zero-margin handling, denominator validity and outcome precedence.

   For example, use a declared nonnegative distance to the decision boundary, while retaining a separate pass/fail predicate. [W4b-3:392](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-23-W4b-3-transfer-rungs-prereg.md:392).

   Also specify whether books are checked at the sampled maximum entering the blocked-gain denominator; endpoint/window sums can hide cancellation before that maximum. Agreement under L1/L2 establishes sensitivity to this combined refinement. It does not isolate representation error from untested reference, spatial or shared numerical errors. Scope “representation finding” accordingly.

5. **[P1] Construction gates — partly resolved; G-M26 introduces a hard RC contradiction.**

   §11-4 requires `Σ V_max = S_eff` for every construction. In RC, **`S_eff` is the channel capacity**, and the drywell adds its own capacity. The existing V4 gate correctly compares the total against `S_eff + S_dw`. [W4b-3:404](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-23-W4b-3-transfer-rungs-prereg.md:404), [w4b2.py:498](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2.py:498), [w4b2.py:554](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2.py:554).

   **RD-M26:** archived RC clay dry has:

   - Channel `S_eff = 0.10357007391425524 m³`.
   - Drywell capacity `0.051734247106743 m³`.
   - Network total `0.15530432102099825 m³`.

   The amended equation would reject this correct construction by **51.734 L**, against a `1e-9 m³` tolerance. Require channel sum = `S_eff`, drywell capacity = `S_dw`, and total = their sum.

   The other corrections are satisfactory: G-M5 explicitly retains B6/B7; C_sub now uses the absolute residual sum with one run-level floor and a complete part inventory; finite values and coverage are required. The existing closure function and coupler part names support that implementation. [closure.py:29](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/exchange/closure.py:29), [coupler.py:537](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:537).

6. **[P1] Generic M47/M49 audit and meters — partly resolved.**

   Binding ownership, links, parts and drywell geometry to the construction is correct. The stated M47 contract is implementable, and requiring the new M49 exports closes an important legacy-reader gap. [W4b-3:417](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-23-W4b-3-transfer-rungs-prereg.md:417), [w4b2d.py:378](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2d.py:378).

   The meter amendment remains incomplete in two ways.

   **First, two class arrays do not define the promised cell balance.** `cls_src_R` sums source volume over each region-row mask; `cls_infil` sums its top-face flux. The full cell balance also contains storage, specific storage, pond change, rain and lateral/boundary transfers. [w4b2q.py:216](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2q.py:216), [w4b2q.py:327](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2q.py:327).

   **RD-METER:** G2’s arrays are `3090 × 19`; each region-row contains **five cells**, including one top cell. Total `src_R = −0.3065359418560871 m³`, while total `infil = 0.33035349165448746 m³`. Their difference is not itself a conservation defect. Separately, capture plus summed source agrees per chunk and row to **5.42e-19 m³**, confirming that useful identity.

   Register either a clearly labelled sink-versus-infiltration report, with the source-to-sump mapping proved, or the complete balance equation and required cell terms. Do not describe the two-term comparison as a completed cell balance.

   **Second, coverage is incomplete.** Only A0b and A4 receive meters. V8/RC explicitly lack them; other B FO runs have none registered; A0a’s I0 meter is absent. Yet §11-9 calls the piece-meter link mandatory. Moreover, an aggregate chunk identity can conceal opposite piece errors. [W4b-3:427](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-23-W4b-3-transfer-rungs-prereg.md:427), [W4b-3:483](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-23-W4b-3-transfer-rungs-prereg.md:483).

   State which runs require independent **per-piece, per-owned-cell/segment** linkage, its tolerances and completeness checks. Either provide that coverage or explicitly narrow the gate and resulting interpretation where it is unavailable.

7. **[P1] A-R chained reruns and baselines — resolved.**

   The amended chain is right: V8 **storm 1 → gap → storm 2 → recession**; V4 **storm → recession**. Every dependent phase must use its tightened predecessor’s output, with physical-time offsets preserved for the combined meters. [W4b-3:435](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-23-W4b-3-transfer-rungs-prereg.md:435).

   **RD-REF:** all **24 decks**, **14 restart dependencies**, and named input files were present; all decks use `ResidualTol=1e-6`. The proposed `1e-7` chains are feasible.

   Separating local-archive reproduction from unchanged July targets also resolves the baseline problem. The local soil-only recharge series gives RC loam dry **3.4291108977751596 m³** and RC clay dry **2.7705720292315776 m³**. The driver must bind those actual series/meters rather than require equality to rounded July constants.

8. **[P2] Reference qualification and joint checks — resolved.**

   §11-6 now limits the claim to sensitivity to one solver-tolerance perturbation, requires unrounded margins and evaluation of the tightened tuples, and identifies the untested time-step, sampling, spatial and geometry effects. It also distinguishes θ-only reference recharge from represented storage including specific storage. [W4b-3:444](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-23-W4b-3-transfer-rungs-prereg.md:444).

   **RD-REF-R:** using the local loam recharge values and the unrounded registered allowance `0.04450166666666674 m³` per RC run, the simultaneous worst-direction ratio is approximately **3.7606%**, still below 5%. The allocations remain conservative for this screen.

9. **[P2] Selected screens and proceed rule — resolved.**

   §11-7 removes the unsupported “harder case” implication, makes blocking whole-rung, withdraws contradictory criterion-level continuation language, and conditions reuse of A runs on unchanged admissibility. These are coherent choices. [W4b-3:452](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-23-W4b-3-transfer-rungs-prereg.md:452).

10. **[P2] Outcomes and prediction scoring — partly resolved.**

   Consecutive flags, selected first-wetting times, exclusion of matched-control cost from P3, and continuation after ordinary screen failures are now explicit. **RD-REF** confirms `t_fill=0.075 d` and `0.27 d`. [W4b-3:461](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-23-W4b-3-transfer-rungs-prereg.md:461).

   Remaining requirements:

   - Define precedence among construction failure, chunk sensitivity, numerical unresolvedness and criterion pass/fail.
   - Explicitly make P7/P8 unscored when their physical reading is **numerically unresolved**; that category is distinct from “not readable.”
   - Give all P1–P8 hit/miss/unscored rules for incomplete or unattempted dependencies, including allowance exhaustion.
   - Define whether a chunk straddling `t_fill` belongs to P4’s interval.
   - Map deadline termination and allowance exhaustion to records and outcomes, distinguishing a completed negative screen from a stage crash.

   Listing categories alone does not yet give the driver a complete decision table.

11. **[P2] Build and binding contract — partly resolved.**

   The source freeze, stage-entry/exit checks, executable/library/configuration identities, B2 binding and T4’s available evidence are substantial improvements. [W4b-3:474](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-23-W4b-3-transfer-rungs-prereg.md:474).

   **T9 still does not specify the promised current-build checkpoint regression.** The cited inherited fingerprints cover results and iterates; `_coupler_fp` does not hash checkpoint contents. Historical G1=D80 I0 is valuable archived evidence, but rerunning its reader does not exercise the newly built one-piece path against pre-M49 checkpoint expectations. [test_w4b2w.py:64](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2w.py:64), [test_w4b2t.py:159](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2t.py:159).

   Name the current-code regression, immutable expected checkpoint contents and comparison scope. Keep historical I0 as separate evidence.

12. **[P2] Resources — partly resolved; the main arithmetic is now consistent.**

   **RD-RESOURCES:** the A deadlines sum to **49.5 h**. A separate cumulative **30 h** allowance is valid: it intentionally permits later chains to remain unattempted. The phrase “That is the sum” should be corrected, but the following sentence makes the intended cap distinction clear. B’s roughly **34 h before controls** is consistent with a **50 h** allowance. Hard process-group deadlines, locking and disk thresholds are appropriate. [W4b-3:486](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-23-W4b-3-transfer-rungs-prereg.md:486).

   Still specify:

   - Whether M2 native replay time is inside or outside the 30/50 h allowances.
   - The additional A0a meter and any coverage added under finding 6.
   - The order of the ten reference chains, because the cumulative cap can determine which rung obtains complete evidence.
   - Build/test cost planning and the package total including meters.

   The two presently named M2 stages add **one hour of deadline allowance**, wherever that time is accounted.

13. **[P3] Historical shorthand — resolved.**

   §11-11 correctly distinguishes residual-distance ratios from signed progress, uses exact executable OBS constants, extends the closure-defect description beyond drywell slices, and distinguishes July targets from local reference outputs. [W4b-3:499](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-23-W4b-3-transfer-rungs-prereg.md:499).

## Verification performed

- Confirmed repository HEAD **`5b4f287`** and inspected working-tree status.
- Read the complete W4b-3 registration and prior 13-finding review; relevant W4b-2 registration, record and review; W4b-2g registration, record and landed review; and W4b-2n closure findings.
- Inspected relevant coupler, host, ladder, V8/V4 construction and meter code; W4b-2u/2v/2q/2d/2g readers; closure code; and cited golden-test definitions.
- Used **`.venv/bin/python -B` from the repository root** for read-only diagnostics of G2 controls, all 639 native decks, archive schemas, own-schedule readers, the exact frozen OBS comparison, M2 terms, RC capacities, reference decks/restarts, reference quantities and resource arithmetic.
- **No ParFlow run, replay, meter, coupled run, test run or package stage was launched. No file was modified, created or deleted, and no commit was made.**