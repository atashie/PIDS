Amend before building — the archived quantities are recoverable, but the proposed labels overstate what they measure, the control-population source is incomplete, and the abbreviated B option does not validate the current code.

1. **[P1] H is a balance-residual scale, not a bound on capture noise.**

   **Evidence:** [A-3 and §8](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-13-W4b-3f-capture-tail-prereg.md:54) call E ≤ H “within the host’s noise” and describe H as approximately bounding bookkeeping noise. However, [ledger_row](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:544) combines signed, whole-domain balance terms. Summing their absolute residuals across two pieces avoids cancellation **between pieces**, but does not prevent spatial cancellation or establish an error bound for a segment’s capture. E/H is a legitimate descriptive comparison of volumes; its noise interpretation is unsupported.

   The archive contains more directly relevant evidence: per-segment capture and target vectors, per-piece pond depths, and native solver summaries. Moreover, [the feedback update](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:2434) sets \(A_{i+1}=T_i\). Thus \(A_i-T_i=T_{i-1}-T_i\); with unchanged carry and inactive clipping, this is \(R_{i-1}-R_i\). Capture variation is therefore closely related to the diagnostic itself, not an independent noise estimate.

   **Amendment:** Retain H as “sum of absolute domain balance residuals,” with neutral magnitude labels. Remove the noise-bound claim. Add fixed-segment capture changes and pond-volume context, explicitly as variation and scale—not demonstrated numerical noise. Report KINSOL evidence separately: [pf_logs.py:145](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/pf_logs.py:145) identifies printed `fnorm` as an L2 norm, distinct from the stopping norm. Neither those values nor the ×0.001 tolerance factor establish a segment-volume error bound. Reword P3’s interpretation accordingly.

2. **[P1] A-2 confuses upward steps with oscillation and endpoint decrease with tail shape.**

   **Evidence:** [A-2](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-13-W4b-3f-capture-tail-prereg.md:49) gives “oscillating” precedence whenever five ratios exceed one. A synthetic strictly increasing sequence receives that label despite having no reversals. A synthetic early decrease followed by eight flat transitions receives “contracting.” These are classification defects, not archive findings.

   The geometric-mean formula is correct for 15 positive ratios, but telescopes to two endpoints: it discards the intervening shape. Maximiser switching does not invalidate E as a maximum norm; it does prevent interpreting its ratios as one segment’s response. The parent already addresses this through [fixed signed components, fixed-component ratios and maximiser changes](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3d.py:73).

   **Amendment:** Separate net change from oscillation. Report ρ and `n_up`, distinguish net growth, and define oscillation through an explicit reversal/sign-change rule with a frozen treatment of negligible changes. Add the signed gap at the terminal-selected segment, its capture/target series, and maximiser-switch counts. Include a predetermined within-window comparison capable of exposing a late plateau.

   Evaluations 17–32 are a defensible fixed descriptive window. The 0.95/0.99 ordering is internally consistent, but these are operational bins, not established dynamical boundaries. Keep them frozen and report continuous statistics. Describe \(n^*\) only as an extrapolation assuming the observed average decrease persists.

3. **[P2] The correction record cannot supply all four registered populations.**

   **Evidence:** [§2 and §5](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-13-W4b-3f-capture-tail-prereg.md:39) require freezing all populations from the correction record. Its actual top-level scientific fields are `flags`, `drywell_A3`, and the corrected tables. It contains 39 A3 flags, 169 A1 flags, and an A3 continuation census; **there is no A1 continuation census**. This matches [the correction writer](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3e.py:1393).

   Independent stream reconstruction recovers the registered 59 and 179 controls. Therefore the data exist, but C1’s specified source does not.

   **Amendment:** Freeze F3/F1 from explicit correction-record predicates, and C3/C1 from the sealed streams or named, sealed continuation records. Define controls as uniquely accepted and committed, unflagged attempts with **9–31 evaluations**, whose accepted evaluation satisfies both convergence criteria. Freeze `(arm, attempt_id)` plus chunk/attempt metadata, assert exact membership and counts, and forbid substitution after missing evidence. Explicitly exclude discarded attempts and convergence at evaluation 32.

4. **[P2] The proposed B shortcut does not establish current regression coverage.**

   **Evidence:** [§6](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-13-W4b-3f-capture-tail-prereg.md:83) permits reuse because the coupler is unchanged. Comparing current files with `W4b3e_B.json`’s source hashes confirms that the coupler and host match, but `w4b3e.py` and its coupler tests differ; additional review tests were introduced afterward. The changed driver includes population validation, seals, binding and replay checks—all relevant to this diagnostic.

   One premise in the question needs correction: **`w4b3b.py` and `w4b3c.py` both match W4b-3e’s B manifest.** Their earlier fixes were already present. The [integration record](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-3e_capture_budget__2026-12-13.md:166) documents selected subsequent tests, not another full network-suite B.

   **Amendment:** Require the network suite on the frozen W4b-3f source, including the parent’s corrected reader and route tests. Address disk use through predeclared batches with complete test-node accounting and temporary-directory cleanup, or obtain sufficient space. A smaller replacement gate would require its own explicit dependency-and-coverage justification; “same coupler” is insufficient.

5. **[P2] Feasible joins and arithmetic still need a precise validity contract.**

   **Evidence:** The archive check found finite, consistently sized M47 vectors and head residuals for **every evaluation**, including discarded attempts. Every evaluation joined uniquely to one aggregate row and pieces 0 and 1 across the booked/rejected inventories, with coherent names, times and launch ownership. R is present in `capture_m3` in the same segment order.

   Nevertheless, [A-2/A-3](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-13-W4b-3f-capture-tail-prereg.md:49) guard only E₁₇ = 0 and “no row joined.” They do not specify an interior zero denominator, missing/duplicate pieces, nonfinite H/R, or zero H/R. Also, [the stream records zero-based `it`](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:2396), while the registration uses evaluation ordinals.

   **Amendment:** Specify evaluation \(i=\texttt{it}+1\), require contiguous unique ordinals, and define the maximiser tie rule and index-to-segment mapping. Require exactly one aggregate row and two distinct, correctly owned piece rows—not merely any successful join. Define missingness and zero-denominator outcomes before division; never sum a partial pair or silently drop an attempt. Reuse the substantive checks in [W4b-3d’s coverage contract](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b3d.py:558).

6. **[P2] The control window is ambiguous and does not directly match the flagged window.**

   **Evidence:** [A-4](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-13-W4b-3f-capture-tail-prereg.md:59) requests ratios over the last `min(8, n − 8)` **evaluations**. For n = 9, that means one evaluation and therefore no ratio, although the likely intention is the transition from evaluation 8 to 9.

   Controls are selected for convergence before 32 and use shorter, variable windows. They can also continue because heads have not converged even when capture already meets tolerance. Their comparison with F3/F1 is consequently descriptive and conditioned on the stopping outcome.

   **Amendment:** Define \(m=\min(8,n-8)\) **transitions**, with ratios \(E_{i+1}/E_i\) for \(i=n-m,\ldots,n-1\). Report the eighth-evaluation limitation, depth and duration. If Q3 asks about comparable tail shape, add a frozen common summary for flags and controls, while retaining the registered primary window. Describe controls as selected converged attempts, not matched evidence establishing a failure mechanism.

7. **[P2] Predictions need an explicit scoring hierarchy and narrower independence claims.**

   **Evidence:** [§0](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-13-W4b-3f-capture-tail-prereg.md:18) discloses terminal/eighth residuals and the parent’s slow tail. These inform population selection, thresholds and predictions. The forecasts concern reportedly uninspected summaries of an already inspected archive; they are not independent validation. P2’s terminal distance does not determine its tail trend, and P3’s tolerance-factor rationale does not determine H.

   The [count thresholds](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-12-13-W4b-3f-capture-tail-prereg.md:64) themselves are sound: 30 successes versus 10 failures among 39, and 84 versus 85 among 168, are mutually exclusive and accommodate unread cases. But “a demonstrated counterexample is a miss” could incorrectly turn one contrary attempt into a prediction miss.

   **Amendment:** State the order: validate binding and membership; determine each statistic’s availability; assign labels; count successes, contrary cases and unread cases against the **fixed denominator**; apply the tabulated miss threshold, then hit threshold, otherwise unscored. One contrary attempt is insufficient. Call these outcome-informed, conditional forecasts, and preserve an amendment/exposure log before any feature computation. Respecify affected predictions after correcting the labels.

I inspected the registration, parent records/review, relevant drivers, feedback loop, ledger and solver-log reader. I verified the correction-record seal and both streams’ and NPZ files’ digests against their run seals; audited 17,365 evaluations and their inventory joins; reconciled population counts; checked B’s source hashes and JUnit records; and used only synthetic sequences to probe label behavior. I did not rehash every native file, run suites or models, edit files, or calculate the populations’ tails, labels, H sums/ratios or prediction scores.

Verification performed