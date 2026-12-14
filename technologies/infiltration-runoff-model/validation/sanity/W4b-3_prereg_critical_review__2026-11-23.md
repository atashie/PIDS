**Amend before building.** The numbered findings below are the recommended amendment order.

The screen-first structure is reasonable, and most historical facts check out. The main problems are that A0’s readers assume the schedule being replaced, its acceptance limits do not establish equivalence, and the proposed gates cannot by themselves distinguish representation error from numerical error on the new constructions.

1. **[P1] Make G2r an explicit, executable configuration.**

   M41′ is compatible with M47 and M49 on the current code. M47 requires host feedback and refuses halving; M44 requires a prescribed schedule. For M41′ with two pieces, the host computes the cap from the **whole chunk**, then passes that cap to both pieces. Those are the right basic mechanisms. See [coupler.py:461](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:461), [w4b_ladder.py:1190](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b_ladder.py:1190), and [parflow_host.py:1121](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:1121).

   However, amend §2.1 to specify:

   - `adaptive_ratio = 0.3 × refine`, not an unscaled 0.3 at L2; the actual ladder scales both the nominal interval and adaptive cap.
   - Extrapolated `q_max`, the `1e-4 d` adaptive floor, base-unit rounding, remainder splitting, and recursive integer-unit piece lengths.
   - The carried-step **algorithm**, including piece-to-piece carry, retries and restoration. G2’s `carries` array is an observed history, not a transferable schedule of starting steps.
   - All inherited settings, including `profile="discrete"`, diagnostic switches and checkpoint requirements.

   There is also a configuration conflict: “every other setting is G2’s” implies `elevation=True`, while “W4b-2 §2.4 exactly” implies `elevation=False` for RC. `v4_kw` explicitly distinguishes RC from FO. Resolve that before implementation; elevation changes the far-pressure sampling. See [w4b2.py:505](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2.py:505) and [coupler.py:488](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:488).

   **Read-only diagnostic RD-G2:** all 80 archived M44 radial fractions equal `1/128`, all host caps equal rounded `chunk/32`, and all network counts equal 40. This establishes the arithmetic part of T1, not equality of future carried steps or trajectories.

2. **[P1] Redesign A0’s comparison for unequal schedules.**

   The proposed reuse of W4b-2u’s comparison is not currently valid for arbitrary adaptive chunks. Its dense samples use canonical **parent/sample IDs**, require the expected samples per parent, and reject paired times differing by more than `1e-6 d`. `_compare` obtains the fixed twin schedule. The deck gate also derives each cap from its archived parent. See [w4b2u.py:889](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2u.py:889), [w4b2u.py:956](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2u.py:956), and [w4b2g.py:129](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2g.py:129).

   Register a physical-time comparison grid, interpolation or integration rules for each observable, event treatment, completeness requirements and alignment-error treatment. Do not equate chunk indices after schedules diverge. Keep the exact-schedule control regression separate from the adaptive-schedule comparison.

   P1’s premise is demonstrably false. **RD-SCHEDULE**, arithmetic using G2’s archived checkpoint states without advancing anything, finds three different proposed chunk lengths:

   | Zero-based chunk | Archived length, d | Adaptive proposal at archived G2 state, d |
   |---|---:|---:|
   | 62 | 0.001736 | 0.003472 |
   | 68 | 0.001736 | 0.003472 |
   | 73 | 0.004066 | 0.004189 |

   The third difference occurs at the important dry-out. This diagnostic is not a regenerated trajectory; after the first divergence, further differences are possible. The rule depends on capture and pond changes, which M47/M49 can change. See [coupler.py:953](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:953) and [coupler.py:2395](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:2395).

3. **[P1] Replace A0’s equivalence claim and justify its acceptance envelope.**

   The limits in [registration:154](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-23-W4b-3-transfer-rungs-prereg.md:154) are defensible as a deliberately permissive continuity screen, but not as evidence that G2r “stands for G2 on other storms.”

   D160 is not converged, so distance from D160 is not an uncertainty bound. Furthermore, the proposed test permits A0 to move away from D160 by approximately **5.22 b OBS and 24.34 b dense**, by the triangle inequality. Applying the largest dense discrepancy to every dense kind also permits widespread changes outside the localized tail; exceedance counts are merely reported.

   There is a small opposite problem: the archived dense maximum is **12.1726171052 b**, so `12.17` rounds the stated allowance downward. A candidate matching D160 exactly could exceed that nominal G2-distance threshold.

   Amend A0 to use exact archived constants, frozen populations and budgets, a declared common-time comparison, and limits on deterioration against D160 as well as departure from G2. Register distributional or exceedance-count limits if widespread changes should fail. Describe a pass as **FO-window continuity evidence**, followed by separate transfer evidence from the other arms.

4. **[P1] Separate conservation, numerical qualification and representation findings.**

   The proposed volume arithmetic is sound: the rounded limits are approximately **0.346 L** and **13.3505 L**. Using specific-storage-consistent books is also appropriate. But these are conservation tolerances, not bounds on errors in vessel storage, CQ or recharge.

   In particular:

   - V8’s decisive quantities use `t=0.5` and separate CQ windows. A residual checked only at `t_end=1.1` can hide earlier error or cancellation.
   - The smallest **archived target margin** need not be the smallest margin of a new represented result.
   - V4 decisions combine multiple runs; their numerical allowances must be considered jointly.
   - No flagged chunk establishes interface acceptance at the registered tolerance, not accuracy of the observable.
   - L1/L2 changes the coupling interval and inner caps together. Agreement is useful sensitivity evidence, not independent qualification of every numerical component.

   W4b-2 already supplied a concrete counterexample: FO recharge deficits of **150.7–202.2 L** accompanied global residuals of only **3.7–21.1 L**. See [W4b-2 record:394](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2_transfer_V8_N_V4__2026-10-05.md:394).

   Require books at decision boundaries and by relevant windows, and register observable-based numerical sensitivity checks on the transferred constructions—or retain an explicit “numerically unresolved” outcome. The unconditional “a miss is a representation finding” at [registration:240](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-23-W4b-3-transfer-rungs-prereg.md:240) is too strong with the present screen. Preserve the earlier request for event budgets alongside endpoint recharge and CQ.

5. **[P1] Restore omitted construction gates and define S3 completely.**

   W4b-2 explicitly registered **G-M26** and **G-M5**, in addition to G-run and G-gap. S1–S6 do not explicitly retain them. “Construction unchanged” and new M47/M49 mocks are not equivalent to requiring those gates to pass. See [W4b-2 prereg:363](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-10-05-W4b-2-transfer-V8-V4-N-prereg.md:363).

   Restore:

   - M26’s checked top capacity and total network capacity for every applicable construction and antecedent state.
   - M5’s existing geometry, backing-up, contact, placement, conservation and host-seal checks, alongside T5.
   - Explicit finite-value, completeness and time-coverage requirements for every gate.
   - The host checks for the matched featureless control as well as the represented host.

   C_sub is the correct replacement for the defective relative closure clause, but specify its actual definition: **`E = Σ|e_chunk,part|`**, not the absolute value of a signed aggregate. Its absolute floor applies once per run. Require the complete part inventory, including all 43 drywell slices; W4b-2n A itself was only segment-level on the old archives. See [closure.py:29](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/exchange/closure.py:29) and [W4b-2n record:117](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2n_numerical_probes__2026-10-09.md:117).

   S5 faithfully carries the old exchange-gap gate. Bind its numerator and denominator to the existing definitions, including zero-exchange and nonfinite handling; report gross exchanges and windowed gaps alongside the cumulative ratio.

6. **[P1] Specify the generic M47/M49 audit and the native meters it requires.**

   Generalizing array length is insufficient. The new audit must bind segment IDs, sump-cell ownership, links, sub-model parts and drywell geometry to the constructed network.

   **RD-NETWORK:** archived open V8 and RC each have 21 segments and 20 links; blocked V8 and FO each have 19 segments and 18 links. The existing localization/pathway readers explicitly assume `19/18/80`. See [w4b2l.py:49](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2l.py:49).

   Preserve the full M47 contract: recurrence, clipped residual, debt, final carry, ledger pending, nonnegative delivery and network inflow reconciliation. The drywell’s native capture is zero because it has no sump cells; its junction transfers and wall exchange still need their own accounting. See [w4b2d.py:378](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2d.py:378).

   The current `piece_checks` still permits absent exported caps and does not validate the exported per-piece read-back fields. It checks cell consistency across chunks, rather than equality to an independently constructed cell inventory. Consequently, “as fixed in W4b-2g” is not a complete executable specification. See [w4b2g.py:255](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2g.py:255).

   Require caps and read-back on **new** runs, validate the refresh law, reconcile piece captures to segment capture, and link the applied native sink to the requested drains. Keep a clearly labelled legacy path for archived G2: **RD-PIECE found no exported cap in any of its 80 retained records**, because those fields were added later.

   Finally, §7 has no explicit meter stages or meter deadlines. The promised per-cell, per-step sink/infiltration balance cannot be obtained from ordinary piece-end output alone. G2’s inspected decks dump at piece end, and V4’s normal host configuration has velocities disabled. Register the required meter/replay procedure, its identity checks, inputs, outputs and costs. This is necessary to complete W4b-2g’s carry-forward list, not merely an additional report.

7. **[P1] Register A-R as chained reference reruns with identified baselines.**

   A-R is feasible from the inspected archive, but “ten references” means **24 phase decks**, with **14 restart-dependent phases**.

   **RD-REF-DECKS:** all 24 decks were found under `~/parflow-runs/trench_v1/runs/`; all use `ResidualTol=1e-6`; no named input file was missing. Each V8 reference has four phases, and each V4 reference has two.

   The tightened gap, second storm and recession must start from the corresponding **tightened predecessor output**. Copying every archived restart input would test individual phases with old antecedent states, not the full reference’s tolerance sensitivity. T8’s “nothing else changed” must distinguish unchanged deck settings from necessarily changed generated restart contents.

   Bind the exact phase order, decks, input hashes, executable, complete-run requirements and meters. Also identify the comparison baseline precisely: W4b-2’s V4 constants come from the July record, while the local W0 reference series differ slightly. For example:

   - RC loam dry: banked constant **3.4282 m³**, local series **3.4291109 m³**.
   - RC clay dry: **2.7702 m³**, local series **2.7705720 m³**.

   These differences are small, but T8 cannot require exact equality to rounded historical constants. Preserve the registered target while separately verifying reproduction of the identified local archive. See [w4b2.py:436](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2.py:436).

8. **[P2] Keep A-R’s limited qualification claim and add joint checks.**

   The one-third-margin rule is a reasonable **solver-tolerance stability screen** for the listed reference quantities. The V4 allocations are conservative enough to preserve the listed inequalities under simultaneous worst-direction changes. For example, the proposed loam allowances still give approximately **3.737%**, below 5%.

   Use unrounded margins and also evaluate the complete tightened reference tuples against the criteria. State that one tolerance pair establishes sensitivity to that perturbation, not convergence.

   A-R leaves several things untested:

   - Native time-step sensitivity.
   - V8 CQ integration and output cadence.
   - Sampling of the blocked vessel maximum.
   - Spatial resolution, geometry and shared meter errors.

   CQ is a trapezoidal integral of saved face fluxes, not an exact cumulative native flux. The V8 archived storm decks use a `0.015 d` maximum step and dump interval; gap/recession use `0.01 d`. Tightening the nonlinear residual alone does not qualify that sampling. See [feature_analysis.py:227](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/feature_analysis.py:227).

   Also state the storage convention explicitly: reference recharge is a θ integral, while represented `recharge` includes specific storage. Report that component separately rather than describing the meters as identical. See [w4b2.py:481](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2.py:481).

9. **[P2] Describe A1–A4 as selected screens, and resolve the proceed-rule ambiguity.**

   The selected cases are sensible: they cover the pad, the drywell on both soils, and the previously expensive dry-loam FO case. They are not evidence that all untested variants are easier. In particular, an open outlet does not establish numerical dominance over the blocked case, whose retention and return pathways differ.

   This does **not** require screening every B case beforehand: retaining S1–S5 on every B run provides the necessary protection. Amend the “four construction families”/“harder” language to avoid implying coverage of blocked V8, wet starts or clay FO.

   The all-or-nothing rung rule is conservative and acceptable. However, it conflicts with the later per-criterion “no target” wording: under §3.5, one failed V4 reference prevents the entire V4 rung from running. Specify whether the intended policy is whole-rung blocking or criterion-level continuation. Do not leave the driver to choose.

   Reusing A1–A4 as B L1 is sound **only while their complete construction, controls, meters and gates remain applicable**. Any post-SA amendment must state whether those runs remain admissible and why. See [registration:208](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-23-W4b-3-transfer-rungs-prereg.md:208).

10. **[P2] Make stopping, outcome categories and prediction scoring explicit.**

   The numerical criteria and the rule that a level-dependent criterion is “chunk-sensitive” and fails are faithfully carried from W4b-2. Preserve that wording; it does not mean that any numerical L1/L2 difference constitutes failure.

   Amend the following:

   - `stop_flagged=3` means **three consecutive** flagged chunks, not three total. S2 still fails on the first flag. See [coupler.py:193](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:193).
   - Distinguish criterion failure, construction failure, reference unavailable, screen-blocked and not attempted in the package verdict.
   - Define P4’s “first wetting” interval or event rule.
   - Define P3’s cost denominator and whether wall time includes its matched control.
   - Score P7/P8 as untested or unreadable when their prerequisites fail; merely launching B does not make the physical predictions scorable.
   - Resolve whether an expected failed screen arm permits the next independent screen arm. The current “continuation after a failure needs Arik’s call” can interrupt the stated A0→A4→A2→A3→A1→A-R sequence.

   P1’s basis must be corrected using finding 2. P2–P6 are otherwise scorable with explicit dependencies; P7/P8 are legitimately conditional predictions.

11. **[P2] Complete the build and binding contract.**

   T1–T10 cover useful areas, but add the unequal-schedule reader work, native meter stages, restored construction gates and failure modes above.

   Two concrete qualifications:

   - **RD-CHECKPOINT:** W4b-2’s V8 open L1 and L2 directories contain no checkpoint archives. T4 cannot rely on those archives for its proposed checkpoint comparison. Name an available alternative, or make the mock comparison plus independently reconstructed archived boundary fields the declared evidence.
   - T9 must name and bind the actual pre-M49 fingerprint and checkpoint artifacts. Comparing two paths of current code would not meet that requirement.

   The binding clause correctly mentions traced inputs, test helpers and stage-record digests. Extend it to executable/library/configuration identities, freeze the source closure before the build suites, and verify it at stage entry and exit. Define a separate B-stage binding after the allowed SA commit or amendment, while preserving links to the admitted A runs.

   Explicitly carry forward carry-aware delivered/captured readers, including Z9’s P family **if used**, and the piece-meter linkage. These were mandatory carry-forward items, not optional historical context. See [W4b-2g record:261](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2g_pond_wait__2026-11-22.md:261).

12. **[P2] Correct the resource totals and specify enforceable limits.**

   The historical per-chunk costs check out. The new multipliers are estimates, appropriately testable through the screen, but §7 mixes expectations and maxima.

   - Ten references at a three-hour deadline permit **30 hours**, not “10 h at most.”
   - Listed A deadlines total **48.5 hours before separately accounted controls/meters**.
   - Applying the table’s own L1 estimates and L2 doubling gives approximately **34.3 hours for the new B runs before controls**, rather than 30 hours.
   - A0’s 90-minute deadline differs from the general three-times-25-minute rule.

   Specify whether each deadline covers the coupled run, the pair, or the complete reference phase chain. Include meters, tests and disk use in planning; declare a cumulative allowance.

   The existing `wall_cap_s` is soft and checked at chunk ends. A hard deadline needs the process-group termination mechanism and termination record. Restore the run lock and disk thresholds previously required by W4b-2g; “one native run at a time” alone does not enforce exclusivity. See [w4b_ladder.py:1160](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b_ladder.py:1160) and [W4b-2g prereg:358](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-19-W4b-2g-pond-wait-prereg.md:358).

   The AC launch gate and sentinel requirement are appropriate. Record their evidence for every relevant stage.

13. **[P3] Correct §0’s shorthand while retaining its verified facts.**

   **Verified from the inspected archives:**

   - G2: 80 chunks, **1,398.295 s**, 639 native runs, mean **3.8625** feedback iterations, maximum 5, with the stated M47/M49 settings.
   - C_id’s schedule matches K_fo’s prefix to floating-point round-off; K’s halvings are at zero-based chunks 62 and 68.
   - The quoted W4b-2 V8 readings and representative per-chunk costs reproduce.
   - The recorded adoption is confined to the FO window and rests on the post hoc reading.
   - The named M44, `final_checkpoint`/`top_cells`, and matched-control blockers are real. No dedicated drywell case was found in the inspected M47/M49 test suites.

   Amend these details:

   - “Within 0.5% of D80’s distance” is misleading without naming the statistic. Archived median absolute residual-distance ratios are **0.5208% OBS** and **1.2736–1.4953% across dense kinds**. Signed progress is a different statistic.
   - Use exact maxima for executable thresholds, while retaining rounded values in prose.
   - Explain that the old closure-meter defect also affected channel/FO cases; it was not exclusively an empty-drywell issue.
   - Distinguish July banked constants from the local W0 reference outputs used by A-R.

   The records support “no reference tolerance/spatial-convergence qualification documented here.” The review does not establish an exhaustive absence of every possible historical diagnostic.

## Verification performed

- Confirmed repository HEAD `1d84cb1` and inspected the existing working-tree status.
- Read W4b-3; relevant W4b-2 and W4b-2g registrations, records and reviews; W4b-2n’s closure findings; the represented-network plan; and the V8/V4 reference documentation.
- Inspected the relevant ladder, host, coupler, M5, closure, reference-meter and W4b-2*/comparison-reader code, plus relevant test definitions without executing them.
- Used `.venv/bin/python -B` from the repository root for read-only JSON/NPZ/PFIDB inspection and arithmetic: G2 settings/control equality, schedule provenance and archived-state chunk proposals, historical readings/costs, topology/checkpoint counts, reference-deck availability and phase dependencies, target values and resource totals.
- **No ParFlow run, replay, meter, coupled run, test run or package stage was launched. No file was modified, created or deleted, and no commit was made.**