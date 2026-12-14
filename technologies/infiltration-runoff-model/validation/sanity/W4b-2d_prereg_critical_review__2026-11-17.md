**Amend before building.** The intervention is worth testing, but M47’s capture predictor, signed-carry contract and reader compatibility need correction first. Freeze the scoring and test requirements next, then qualify the timing claims and execution limits. The amendments below are ordered accordingly.

1. **[P1] Correct the planned capture: §1 currently double-counts positive top flux.**

   The host sees `top = pos − drain − spill`. Its net removal request is therefore `max(drain + spill − pos, 0)·dt·area`. Read-back adds the intercepted positive flux and subtracts spill. When the host removes the full net request, this simplifies to **capture = drain·dt·area**, not the drain volume plus intercepted rain/return minus spill.

   For example, with `dt·area = 1`, drain 1, positive flux 0.2 and no spill, the host removes 0.8 and books capture 1.0; the registered predictor gives 1.2. The proposed “plan equals read-back when the whole request is removed” test would expose this.

   “Every term is known at the chunk start” is also false. The actual capacity uses the network’s **end state**; current-chunk return comes from its solved overflow; spill depends on the capped, policy-scaled drain. A start-state estimate is a predictor, not the host’s eventual request. Specify its assumptions and distinguish the starting pond, capped request, scaled drain, net host request and booked capture.

   Evidence: [registration:60](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-17-W4b-2d-delivery-prereg.md:60), [coupler.py:1481](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1481), [coupler.py:1539](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1539), [coupler.py:1586](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1586).

2. **[P1] Define physical delivery separately from the signed accounting carry.**

   Let \(A_k=I_k\Delta t_k\) be the volume actually delivered, \(R_k\) the booked capture and \(c_k\) the incoming signed carry. The conservative recurrence is

   \[
   c_{k+1}=c_k+R_k-A_k,\qquad
   \sum A_k=\sum R_k+c_0-c_N.
   \]

   The registration’s \(D_k=A_k-c_k\) is a current-chunk allocation, **not the volume delivered to the network**. D4 must identify which quantity it sums. “Receives exactly what the host removed, over the run” needs the final-carry qualification; a negative final carry means the network received more than the host booked.

   Negative-inflow clipping also conflicts with the registered convergence residual. If \(R_k+c_k<0\), zero delivery can satisfy the projected update while `R − (A − carry)` remains larger than tolerance. Define whether that is an expected debt-carry state, a nonconverged chunk, or a refused result. Do not silently substitute a different residual during implementation.

   Specify initialization, restart semantics, per-segment identities, clipping, final settlement and limits on negative carry. At an unconverged limit, a closing ledger can still include water advanced before capture, potentially already exchanged or discharged. That is accounting conservation with a signed liability, not proof of physical availability. Report maximum positive/negative carry and per-segment errors; their total can conceal cancellation.

   The tolerance’s scale is reasonable: 0.1 mL is about 0.9% of the minimum row budget. But the \(10^{-12}\,\mathrm{m^3}\) total identity checks bookkeeping, not the accuracy of the coupled solution. Evidence: [registration:65](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-17-W4b-2d-delivery-prereg.md:65), [registration:107](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-17-W4b-2d-delivery-prereg.md:107), [coupler.py:2134](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:2134).

3. **[P1] Complete the iteration, failure and compatibility contract before coding.**

   The current loop fixes inflow before all iterates. M47 changes the solved interface, not merely its convergence check. Register that each candidate restores the same chunk-start host/sub-model states, solves with that candidate’s inflow, obtains checked capture before restoration, and commits exactly the candidate whose residual was evaluated. Updating inflow after the last solve must not change the booked inflow.

   “Other parts keep Aitken” is ambiguous: including capture in the vector used to calculate Aitken’s weight changes relaxation of the existing components. Specify whether capture participates in that calculation. The archive also currently multiplies every scaled residual by `tol_p` and calls it `resid_raw_m`; appending a volume residual would mislabel units.

   Define exception rollback through host execution, read-back and commit, preserving rejected-work diagnostics but leaving no booked state or carry behind. Define or refuse ordinary halving as well as `hold_rate`; the registered fixed schedules already forbid `on_limit="halve"`. Require the intended `feedback["host"]=True` configuration and explicitly address external supply, non-feedback/Picard modes and cross-handoff checkpoints.

   Preserve M44’s parent-based ceilings exactly. M45 defaults to one piece in these arms: either scope M47 to that setting or specify aggregation across both pieces, with no delivery update at the internal restart. The refusal of native M47 with prescribed mode must preserve the existing prescribed-mode `handoff="same"` feature.

   Evidence: [coupler.py:1994](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1994), [coupler.py:2026](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:2026), [coupler.py:1743](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1743), [parflow_host.py:1075](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:1075).

4. **[P1] D5 cannot use the existing supply reader unchanged.**

   W4b-2l reconstructs cumulative capture from `Pend[1:]` and cumulative delivery from `Pend[:-1]`. W4b-2p explicitly checks retained inflow times duration against starting `removed_prev`. Both encode lagged delivery. Replacing `pending` with signed reconciliation carry breaks those reconstructions and applicability checks.

   Archive explicit per-segment capture, actual delivery, carry-in/out and their identities, then adapt the supply reader to those fields. Preserve the old lag reconstruction as a regression path. A signed carry must not simply be relabelled “in transit,” particularly when negative.

   W4b-2u’s comparison arithmetic is reusable, but its stage/arm machinery is specialized to its named arms. Register the new arm adapters, completeness checks, canonical sample mapping and immutable budgets. “Use W4b-2u’s E stage” does not specify those changes.

   Evidence: [w4b2l.py:227](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2l.py:227), [w4b2p.py:1052](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:1052), [w4b2u.py:2122](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2u.py:2122), [w4b2u.py:2186](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2u.py:2186).

5. **[P1] Freeze D1–D5’s populations and unread rules; D2 currently permits materially different decisions.**

   D1 needs an explicit choice between separate OBS/dense requirements and a pooled requirement. Dense data comprise 3,201 samples with 40 storage/depth quantities per sample; pooling heavily weights storage and counts related volume/depth representations repeatedly. Freeze full key sets, not stored exceedance previews, and require completeness, finite values and alignment checks.

   **Read-only diagnostic RD6**, calculated from W4b-2u E’s archived comparable items, found 1,640 OBS keys, 652 C_id–Q exceedances and a maximum of **37.567638 b**. Thus an OBS-only one-third maximum target still permits **12.522546 b**: substantial relative improvement, not budget-level accuracy.

   D2 needs family-by-family denominators and an explicit empty-set rule. Under the natural storage/iii/iv grouping, RD6 found:

   | Endpoint | Eligible storage | Eligible wall | Eligible outlet |
   |---|---:|---:|---:|
   | 24 | 0 | 40 | 0 |
   | 36 | 39 | 40 | 0 |
   | 48 | 40 | 40 | 0 |
   | 60 | 33 | 40 | 2 |

   Pooling at endpoint 60 would let 73 storage/wall items dominate the two outlet items. Separate clauses would instead encounter empty populations at earlier endpoints. Neither treatment is registered. Also, cumulative endpoint values are not phase increments; endpoint 60’s exchange includes earlier phases.

   Enumerate D4’s gates and full-run completion requirement. C0 has zero archived flags, so its flag comparison means **zero T flags**; give T_H/T_Q an equally explicit convergence rule. Define D5’s convergence statistic. Missing, malformed or unread evidence must produce “not read,” never a Boolean false or an empty-population pass. State the decision row as `D3 and (D1 or D2)` for “partial.”

   Evidence: [registration:98](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-17-W4b-2d-delivery-prereg.md:98), [w4b2u.py:956](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2u.py:956), [w4b2u.py:940](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2u.py:940).

6. **[P1] Expand §5’s tests before any native run.**

   The proposed tests cover useful headings, but not the cases needed to establish the amended contract. Require:

   - Full and partial host acceptance; rain with and without starting pond; capacity binding; policy scales 1, 0.5 and 0; spill; return to sump versus exit; and multiple cells/segments. Check against independent arithmetic.
   - Positive and negative carry, clipping through several chunks, nonzero initial carry, terminal carry, early stopping and restart equivalence.
   - A capture residual that fails while pressure residuals pass; changing inflow on successive iterates; correct final-iterate selection; nonfinite values; and atomic rollback after failures at each affected boundary.
   - M44 realization and unsupported-mode refusals; preserved prescribed-mode behavior; M45 rollback/aggregation if supported.
   - Actual driver forwarding through both `run_coupled` and `coupler_for`, plus an end-to-end reader/scorer path using realistic schemas. Exercise empty D2 populations, missing/duplicate keys, nonfinite values, unit errors, incomplete runs, threshold equality and every decision row.

   “Host restore leaves no trace” should mean **no effect on booked physics or accounting**. Existing restore intentionally retains rejected rows and reasons.

   The native host assigns `removed` from the imposed net-negative flux, whereas `PondingHost` can remove less than requested. Consequently, native booking alone does not independently measure removal availability; partial-acceptance tests matter.

   Evidence: [registration:134](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-17-W4b-2d-delivery-prereg.md:134), [parflow_host.py:1021](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:1021), [test_w4b1e_timing.py:30](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b1e_timing.py:30), [parflow_host.py:872](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:872).

7. **[P2] Narrow the timing claim and replace R3/R6’s delay argument.**

   Same-chunk delivery removes the explicit lag **for the capture actually delivered, subject to carry**. It preserves the starting-pond drain rule, but does not hold the sump-wait inventory fixed. Changed network inflow changes storage, contacts, wall exchange and host sources; changed network end state can change the capture cap, spill and return. Even positive top flux can be intercepted within the current chunk, so “water that reaches the sump during k is drained in k+1” is too categorical.

   Distinguish the **host capacity cap** from the **network water-availability cap on exchange**. Historical nonbinding of the first does not imply absence of the second.

   R3 treats delivery too much like an impulse at the chunk start. It is applied as a rate throughout the chunk. For a deliberately simple constant-duration, uniform-arrival case with full starting-pond capture, centroid delays are approximately **2Δt for lag and Δt for same**. In coarse-duration units, C/H/Q/T then have delays 2/1/0.5/1. The ideal T-to-Q distance ratio is 1/3, and T ties H in this model; R6’s “T is earlier than H” does not follow. This is an illustrative calculation, not a forecast for the variable schedule.

   RD2–RD3 confirmed no retained capacity binding, spill, return or policy scaling in archived C_id/H/Q, and capture equals starting sump pond within \(3.5\times10^{-18}\,\mathrm{m^3}\). That supports a local simplification, not its persistence under M47. The opening causal wording should follow W4b-2f’s narrower “accounting consistency” conclusion.

   Evidence: [registration:22](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-17-W4b-2d-delivery-prereg.md:22), [registration:76](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-17-W4b-2d-delivery-prereg.md:76), [coupler.py:1209](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1209), [W4b-2f record:629](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2f_completion__2026-11-15.md:629).

8. **[P2] C0’s numerical identity is plausible; literal identity is not the right contract.**

   Read-only provenance diagnostic RD1 found C_id ran at `f8f2070`. Four of the original B manifest’s 62 source entries now differ: the preregistration, `parflow_host.py`, `test_w4b2u.py` and `w4b2u.py`. The host changes concern M45’s two-piece aggregation/rollback; the coupler and ladder are unchanged. All 62 source hashes in the later B5 manifest match the current files. Thus I found no basis to assert that the ordinary C_id numerical path has changed.

   Nevertheless, “every … ledger [and] meter bit for bit” needs exact exemptions. The host ledger contains `wall_s`; stream headers contain creation timestamps. W4b-2u already had a failed identity gate over the latter. Register equality of numerical arrays, decoded scientific records and selected native artifacts, with a narrow metadata exemption list and explicit treatment of added M47 fields.

   Distinguish **M47-off equals pre-M47 code** from **C0 reproduces the historical archive**. Re-read comparisons under one frozen reader version; do not require new timing/provenance records to equal historical ones.

   Evidence: [registration:100](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-17-W4b-2d-delivery-prereg.md:100), [w4b2u.py:589](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2u.py:589), [w4b2u.py:626](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2u.py:626).

9. **[P2] Keep Q as a benchmark, but use the new fine arms to expose agreement by cancellation.**

   Q is a fair fixed comparator for “moves toward the archived finest lagged arm.” It is not an accuracy reference. W4b-2u reported Q−H maxima of 12.8 b OBS and 23.7 b dense, no overall decreasing-trend claim, and a Q inner-step sensitivity reaching 0.549 b dense.

   T_H and T_Q are useful for same-method interval sensitivity; they are not required merely to answer the narrow C0/T-versus-Q question. Three same-method levels still do not establish convergence under unchanged inner-step and host tolerances. At minimum report signed T−T_H, T_H−T_Q and T_Q−Q comparisons, alongside the registered distances. Otherwise T could approach Q through offsetting errors while the same-method sequence moves away from both.

   Register what a failed or nondecreasing same-method sequence does to the interpretation, even if it remains outside the primary decision. Rename the new T_Q arm to avoid collision with W4b-2u’s existing `T_Q` tolerance comparison.

   Evidence: [W4b-2u record:20](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2u_coupling_interval__2026-11-12.md:20), [W4b-2u record:31](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2u_coupling_interval__2026-11-12.md:31), [W4b-2u record:297](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2u_coupling_interval__2026-11-12.md:297).

10. **[P2] Treat the thresholds as chosen performance targets and score every prediction explicitly.**

    No cited evidence establishes 1/3 distance reduction, 1/2 itemwise reduction, a 2/3 population fraction or 1.5× cost as necessary consequences of this intervention. They are permissible targets if labelled and justified as such. W4b-2f’s **1/3 signed carrier-share threshold** does not justify a **1/3 error-distance threshold**.

    R1 is a regression expectation. R2 extrapolates historical nonbinding capacity and policy behavior into changed states. R3 needs the corrected reasoning above. R4 is a prospective intervention prediction informed by already-known phases and selected endpoints, not an independent discovery of those phases. R5 needs separate scoring for its 1.2× prediction and D3’s 1.5× gate. R6 needs a defined population, treatment of ties/zeros and an exact meaning of “most.”

    Archived C_id/H/Q had zero flags, maximum four retained iterates and mean counts 3.39/3.04/3.00. That shows headroom under eight iterates, not evidence that the new map converges or costs only 20% more. Preserve the distinction between informed hypotheses and newly observed results.

    Evidence: [registration:120](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-17-W4b-2d-delivery-prereg.md:120), [W4b-2f record:631](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2f_completion__2026-11-15.md:631).

11. **[P2] §7 repeats the carry-list labels but does not carry their operational requirements faithfully.**

    Four selected endpoints do not preserve the original phase populations, denominators, signed shares, floors and 9/13 outlet margin. “Windows are not a clause” does not specify that their results will be reported. Likewise, D4 ledger closure does not carry event censoring, host residual growth or the limits of I_Q, the old T_Q and the restart control.

    Specify mandatory reporting for the first wetting, transition 30–31, onsets 34–37 and 50–53, named peaks, all four windows, odd-half exclusions, rain-off and dry-out. Preserve the directional iii/iv definitions and related-item dependence. Carry P11/P12’s misses and mixed later P behavior as limitations on the prior inference; D5’s supply split does not substitute for them.

    W4b-2f §16.2’s independence qualification also survives a reader change: recomputation sharing the same definitions is not independent physical validation. The stage-A precedent is appropriately qualified for mean versus midpoint pressure, but its review additionally warns that prescribed histories cannot predict the coupled response.

    Evidence: [registration:156](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-17-W4b-2d-delivery-prereg.md:156), [W4b-2f record:637](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2f_completion__2026-11-15.md:637), [W4b-2p preregistration:345](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-13-W4b-2p-pathway-prereg.md:345), [stage-A review:42](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-1e_stage_A_critical_review__2026-10-03.md:42).

12. **[P2] Make execution bounded and put C0’s identity gate before the expensive intervention arms.**

    Serial AC runs, source closure, immutable records and sentinel-based completion are sound. Define D3’s timer boundaries and include discarded iterates/retries; report native solve counts and total package cost separately. Historical fine-arm times were concurrent and do not establish the new serial costs.

    Add explicit per-arm/package wall limits, meter deadlines and disk limits, or cite exact inherited values. The advertised four runs alone imply roughly 80–160 minutes, plus meters, build checks and analysis. “About 20–40 minutes each” is an estimate, not a stopping rule.

    The simpler execution order is C0 → its meter and identity gate → T → the two same-method fine arms after validity checks. Stop on an invalid baseline rather than discovering D0 failure after all four runs. Scope the first implementation to the registered fixed schedule, host-feedback mode, no external supply and one-piece host unless broader compatibility is explicitly tested.

    Bind source/executable/configuration before and after the build and stages. Record deviations before evaluating the affected result, as proposed, but also disclose evidence already inspected; a post-failure amendment remains post-failure even if its replacement gate has not yet been evaluated.

    Evidence: [registration:91](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-17-W4b-2d-delivery-prereg.md:91), [registration:148](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-17-W4b-2d-delivery-prereg.md:148), [w4b2u.py:78](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2u.py:78).

**Verification performed**

Read-only inspection at HEAD `60240bb` covered the registration, coupler, drivers, host implementation, specified prior records and stage-A review. Bounded `.venv/bin/python -B` diagnostics inspected source manifests, archived C_id/H/Q retained iterates and capture identities, iteration counts, and the 1,640-item OBS baseline. Git reported zero tracked changes at completion.

No build, ParFlow run, replay, meter, coupled run, test run or package stage was launched. No commit was made. **No file was modified, created or deleted.**