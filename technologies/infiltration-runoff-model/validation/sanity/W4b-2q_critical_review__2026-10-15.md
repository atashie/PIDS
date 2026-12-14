# W4b-2q critical review — reference qualification

**Reviewed:** 2026-10-15, repository HEAD `09b6357113a5b7085c45b82618a0a8e93cc081ff`.

**Scope:** [landing record](W4b-2q_reference_qualification__2026-10-15.md), [pre-registration](../../docs/plans/2026-10-15-W4b-2q-reference-qualification-prereg.md), implementation and tests, and read-only evidence in `/Users/arik/parflow-runs/w4b2q/`, with the preceding archives as inputs. This review adds no implementation change or native experiment and does not rescore the registered predictions.

## Recommendation

Accept the metering work and use R4 as the working resolved reference for the declared FO comparison. The large differences in flow paths survive the numerical checks performed here. Do **not** yet describe the represented side as numerically qualified on every observable, or accept the three C2 flags as an unexplained cost of tighter host tolerance.

There is a specific new lead in the existing iterate archive: all three flagged chunks chatter across the historical `U <= 0 → wet = 1` contact rule. It abruptly adds one seventh of the full contact area when the last dry band thickness disappears. This deserves a small, isolated transition investigation before the construction package. There is also an archive-only reporting omission: 22 represented depletion events are censored at the observation end, but disappear from the baseline comparison; 16 already have timing lower bounds beyond the declared tolerance.

Preserve W4b-2q's registered readings. Correct their interpretation and add the missing diagnostics in a separately labelled supplement. Keep the ladder and W5 on hold.

## What the package establishes well

- The represented host replay is unusually strong evidence: H1 reproduces the accepted trajectory, the step sequence, and the source/overland sums. The face meters and local balances replace the earlier balance-inferred intake with independently read transfers.
- The tolerance intervention explains almost all of the represented domain imbalance. At `t_a`, the fixed-forcing host residual changes from −16.0747 L to −0.08061 L; the represented fill-system host closure changes from +0.06403 L to +0.000197 L. The residual map supports locating the original imbalance primarily in the surrounding wetting soil. Its small local closure does not imply that surrounding errors cannot affect the fill; C2 directly measures some of that feedback.
- R4's measured step sensitivity is small under the declared tolerances: the largest `|R4−R3|/τ` is 0.1979004, and the largest closure/τ is 0.0817604. This supports using R4 without demanding an open-ended refinement campaign. It remains qualification under the registered first-order assumption, on this grid and window, rather than demonstrated spatial or full numerical convergence.
- The path disagreement is substantial. At rain-off, K_fo/R4 land-surface intake is 333.843/239.962 L; upper-side intake is 0.06394/66.8286 L; band-and-bottom intake is 0.02054/15.1324 L. C2 changes the represented land-surface intake to 329.401 L and leaves subsurface intake near zero. The basic discrepancy therefore survives the tighter host tolerance.
- The record retains the prediction misses and discloses the first-step implementation/test mistake. Catching that shared mistake against native logs is a useful independent check. B's historical pass should remain explicitly distinguished from verification of the corrected build.

## 1. High priority: the C2 flags expose a discontinuous contact transition

**Evidence:** `C2/iterates.json`, chunks 64, 66 and 71; `network/pids_network/sidecar/coupler.py`, `contacts()` around lines 845–861.

The record reports the final scaled residuals and concludes that convergence degrades at the tighter host tolerance. The archive supports a more specific reading. After the initial large far-pressure adjustment, the limiting components are `far:9:0`, `far:14:0`, and `far:8:0`, respectively. Index 0 is band layer 43. During those attempts the corresponding segment repeatedly crosses between a tiny positive dry-band thickness and zero dry-band thickness.

| Chunk; row | Example iterate transition | Change in midpoint volume | Wet fraction | Exchange-rate jump | Final limiting residual |
|---|---|---:|---|---:|---:|
| 64; 9 | 5 → 6 | +0.3701 mL | 0.857128 → 1 | +9.218 L/d | +0.2618 mm |
| 66; 14 | 6 → 7 | +0.0900 mL | 0.857140 → 1 | +9.008 L/d | +0.6357 mm |
| 71; 8 | 5 → 6 | +0.2026 mL | 0.857129 → 1 | +8.505 L/d | +0.3617 mm |

The dry contact switches from `seepage` to `noflow` at the same transitions. The availability correction is inactive on those segment/iterate pairs. These observations come from discarded and retained iterates, not just the final chunk series.

The implementation explains the area jump. It first computes the physical wet fraction using the free surface and capillary fringe. It then overrides that fraction to 1 whenever the **represented band** has no dry thickness. The band stops below layer 47. Immediately below this threshold the wet perimeter fraction approaches

`(2 × 0.25 + 0.25) / (2 × 0.3125 + 0.25) = 6/7`.

Immediately above it, the override makes the fraction 1. This is a 1/7 jump of the full perimeter, or a 16.7% increase relative to the lower branch. The review's archive-derived examples show the corresponding exchange jump. `wet_share_L47()` simultaneously changes its allocated upper-side share from zero to 1/7. Thus the reported 2.71 L upper-side contact allocation should also be understood in light of this rule; it is not independently metered transport through layer 47.

**Interpretation:** a discontinuity in the interface map is an evidenced candidate for the chatter. It is not yet proof that removing it will make every attempt converge, nor that it explains the large resolved/represented path mismatch. The example rate jumps integrate to about 0.030–0.032 L per affected segment over one chunk; those are branch differences, **not** bounds on accumulated solution error.

**Action:** first register a narrow transition check. Sweep midpoint volume across this threshold with the same saved host/sub-model states, and archive wet/dry areas, active boundaries, exchange and storage. Then replay the three checkpoints with a fixed schedule and a bounded iteration budget. This is more informative than initially changing relaxation or accepting whichever attempt happens to have the smallest residual.

Do not simply delete the override. It was introduced to prevent a dry sub-model with no dry host band from shedding its own stored water into the fill. Any correction must separate physical contact area from dry-model activation, assign the upper-layer area explicitly, and preserve the water accounting of deactivated/reassigned state. Require continuity of the intended area/flux law and no spurious release of dry-model storage. Compare any correction first against C2 under identical numerical settings; do not combine it with new storage, capture or outlet laws.

## 2. High priority: “qualified at ×0.01 only” does not establish accuracy at ×0.01

**Evidence:** preregistration §4.2; `parflow/cases/w4b2q.py`, `rep_outcome()` at line 613 and `qualification()` at line 1254; record §§0, 5 and 8.

The implementation faithfully follows the registered rule. The problem is the inference built into that rule:

1. A large `|C2−C1|` disqualifies the coarse tolerance.
2. A small `|C1−K_fo|` and small C2 closure then qualify the tighter tolerance.

Neither condition measures the remaining error in C2. `C1−K_fo` tests replay of the accepted schedule, not C2's accuracy. A small closure measures conservation, not solution accuracy or convergence of the interface iteration. As a direct arithmetic counterexample, `rep_outcome(100., 0., 0., 0., .003)` returns `qualified at x 0.01 only`, despite a 100 m³ tolerance sensitivity and no bound on the tighter solution.

The 52 affected entries are not 52 independent failures: they comprise 40 free-water/depth entries at 0.166656 d, two net-exchange row entries, and ten downstream outflow/net entries over five endpoints. The correct prospective interpretation is **“coarse setting fails the sensitivity screen; tighter setting is the candidate requiring qualification.”** Keep the original category in the historical archive alongside that interpretation.

The C2 flags add a separate unresolved error source. The outflow difference already present at 0.208 d establishes that it is not wholly caused by later flags. It does **not** establish that the later outflow or recession is unaffected by those flags. Likewise, W4b-2c's earlier interface-tolerance result at the original host settings does not automatically qualify these newly unconverged chunks.

**Action:** after the bounded transition investigation, qualify only the decision-critical tighter-run quantities with a prospective sensitivity check: the early free water/depth and the downstream exit, plus the path totals and censored-event states used in the decision. Use a common schedule, resolve or bound the flagged iterations, and compare against a preselected tighter host tolerance. Declare the acceptance budget and iteration cap before running. A same-setting checkpoint comparison can isolate the transition, but local replays alone cannot establish the accumulated effect; use a bounded continuation through the affected downstream endpoints where needed.

Prefer ×0.01 as the **candidate baseline**: its host balance is much better, and the recorded coupled wall times are 691 versus 660 seconds, about 5% higher, despite roughly twice the Newton iterations. The measured cost does not justify retaining the coarse setting merely to avoid checking three flags. Excluding early storage and exit from validation would also remove important measures of the very mechanisms the next package must assess.

## 3. High priority: 22 censored depletion cases are omitted from the baseline reading

**Evidence:** `W4b2q_E.json`, `items` and `baseline`; C1/C2 contract brackets; `w4b2q.py`, `_ev_item()` at line 1301 and `baseline_reading()` at line 1315.

For 22 row/threshold pairs, R4 depletes during the window while K_fo, C1 and C2 all remain above the threshold at `t_b = 0.374982 d`. The represented reader reports `None`. Because `event_error(None, None)` is zero, numerical agreement among the represented runs becomes `qualified at x 1`. The baseline reader then silently skips the comparison because the represented event time is missing.

The registered timing tolerance applies to rows depleting on both sides, so leaving these out of that **timing-only score** is faithful to its restricted scope. It is not adequate coverage of depletion behavior, and “qualified on every observable” conceals that restriction. These are right-censored events, not missing output and not agreement with R4.

| Event | Represented censored rows | Rows whose delay lower bound already exceeds τ |
|---|---|---|
| E1 depletion | 3–17 | 3–11 |
| E2 depletion | 12–18 | 12–18 |

Using the existing operational event definition, the lower bound on the represented delay is `t_b − t_R4`. It exceeds the existing numerical value of τ in **16 of 22** cases; the remaining six are unresolved at this horizon. The smallest excess among those 16 is 0.0025694 d. For example, E2 row 18 has a delay lower bound of 0.0428813 d against τ = 0.0290447 d. No longer simulation is needed to establish these lower bounds. They concern the sampled threshold events; they do not rule out unobserved within-chunk crossings.

There is also one jointly censored E1 case, row 18. It should be labelled as joint censoring, not numerical agreement on a finite event time.

**Action:** supplement the record with an event-state table: observed, right-censored, dry at rain-off, or not read, on each side; then provide a time comparison only where defined and a delay bound where one side is censored. Preserve the registered 398/1,299 baseline counts and report the omitted 22 separately. Do not retroactively turn the 16 lower-bound disagreements into registered timing failures. Prospectively, ensure that censoring cannot remove an otherwise important depletion mismatch from the construction package's assessment.

## 4. Medium priority: C1 tests replay invariance, not the effect of chunk refinement

**Evidence:** preregistration §2.3; `k_schedule()` and `_c_run()`; record §§4 and 8.

C1 uses K_fo's **accepted** schedule, including the two already-halved chunks. Equality demonstrates that replaying those shorter chunks directly gives the same trajectory as reaching them after discarded larger attempts. This is valuable evidence that rollback and discarded trial state did not contaminate the accepted trajectory.

It does not compare the accepted halved schedule against a schedule with those chunks unhalved. The statements “K_fo's adaptive halvings had no effect on its trajectory” and “the coupled schedule's adaptive halving has no effect” are therefore too broad.

**Action:** say “direct replay of the accepted schedule is bit-identical; discarded larger attempts leave no detectable extra history.” Keep the registered zero schedule term, but name its meaning. Coupling-step convergence remains explicitly untested here. H3's small sum of local host storage/pond differences also does not substitute for it: every H replay restarts from the archived state, and that measure neither accumulates feedback nor covers all transfer observables.

## 5. Medium priority: use the common partition as a diagnostic, with explicit geometric ownership

The new partition resolves the earlier gross/net accounting ambiguity and is useful for comparing **functional boundary classes**. It does not make the two spatial constructions identical. The represented footprint is offset relative to the resolved strip on a coarser lateral grid; its upper host cells contain soil; the contact's upper-layer transfer is allocated under a lumped law; and its network exit is external while the resolved 18|19 face feeds the toe region. These distinctions matter when choosing a remedy.

At rain-off, the total intake agreement is approximately the cancellation of **+93.88 L land-surface intake** and **−81.88 L subsurface intake**, leaving +12.00 L. The total exit agreement similarly combines about **+40.73 L downstream exit**, **−31.78 L band/bottom loss**, and **+5.93 L upper-side loss**, leaving +14.88 L. These arithmetic decompositions support the record's warning about paths. They should not become a calibration objective that rewards compensation.

The resolved 66.83 L upper-side intake is a measured benchmark for this forcing, grid and material arrangement, not an independently identified conductance target. Increasing contact conductance until that number matches could distort free water, onset and recession, or duplicate a host path. The current meter does not identify whether the discrepancy originates primarily in material retention/conductivity, pressure/head mapping, geometric placement, or the capture/storage representation.

**Action:** before a construction change, use the existing fields to align the physical face coordinates, materials, active area, pressure and flux histories on both sides. Separate pre-onset, filling, late storm and recession. On the represented side distinguish directly metered host faces from the allocated contact share and explicitly show the switch identified in finding 1. Keep the downstream functional-exit comparison, but require a toe control volume/boundary contract before inferring an outlet-law correction from it. Preserve a row-wise transport diagnostic as well as totals; internal flow can cancel globally while moving water to the wrong rows.

## Practical sequence for Claude

1. **Archive-only supplement.** Add the censored-event table, qualification caveat, C1 wording correction and three flagged-attempt transition plots/tables. Add meaningful reader tests for censored/observed combinations and for a tighter candidate that has not yet been qualified. Preserve all original stage files and registered outcomes.
2. **Bounded contact-transition diagnostic.** Use the three existing checkpoints and a frozen-state volume sweep to test the discontinuity, area ownership and dry-state accounting. State beforehand what result would support a continuity correction and what would leave the cause unresolved. If a correction is justified, test it alone, with identical host tolerance and schedule. Do not remove the historical safeguard without replacing its storage guarantee.
3. **Close the limited numerical qualification gap.** At the chosen construction, compare a converged tighter-host candidate under the same schedule and a preselected further tolerance tightening, covering the early inventory and later exit quantities. Bound the effect of the previously flagged interval with continuation, rather than treating local residuals as an endpoint error bound. R4 remains the working reference; repeat resolved refinement only if a decision-critical result or changed geometry supplies a reason.
4. **Then one construction hypothesis.** Choose it from aligned pressure/material/flux histories. Register expected changes in onset, inventory, subsurface intake, surface run-on, exit and depletion state. Preserve every existing pathway and its ownership in the balance. Do not tune capture, storage, contact and outlet together. Inspect improvement across the time series and rows, not only the rain-off totals.

This sequence permits useful construction design now while keeping the numerical claim narrower than the evidence. The current path and depletion discrepancies are already sufficient to reject aggregate agreement as validation.

## Verification performed for this review

- Ran `.venv/bin/python -m pytest network/tests/test_w4b2q.py network/tests/test_w4b2a.py network/tests/test_w4b2r.py -q -o addopts=''`: **90 passed**.
- Recomputed represented metered intake and common intake/exit at every registered endpoint from the saved NPZ meters and directional books for K_fo, C1 and C2: maximum difference from the archived readings was **zero**.
- Re-read native PFB fields through `chunk_meter()` for H1 chunks 20 and 79 and M_C2 chunk 66: reconstructed step sequences matched, and the region/domain closures reproduced the saved values exactly. These were read-only calculations, not new native runs.
- Independently checked the maximum R4 step/closure ratios, the 52 tighter-only categories, all 22 censored cases and their delay bounds, and the three flagged iterate histories reported above.
- No full-suite rerun or new ParFlow experiment was needed for these findings. Only this review document was added; no archive, implementation, commit or push was changed.
