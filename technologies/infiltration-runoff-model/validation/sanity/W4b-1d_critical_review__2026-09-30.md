# W4b-1d critical review — 2026-09-30

Reviewed HEAD `63a5c7a`, the registration and deviations, implementation, tests, and native archives in
`~/parflow-runs/w4b1d`, with W4b-1c as the comparison. This file changes no code, gate, or reference target.

**Call:** keep R-B and R-F PASS, R-E and C1″ FAIL. This package establishes a substantial numerical improvement:
iterating the host response suppresses the loam recession's large alternating exchange. It does not establish
that all remaining storm dependence is capture timing, that the clay failure is a particular physical response,
or that the model is ready for physical validation. Proceed with a bounded capture diagnostic, with complete
iteration diagnostics built first. Do not launch another broad validation ladder or tune wall physics yet.

## 1. What is supported

The rebuilt summaries reproduce the reported run-level numbers. The implementation now measures the interface
residual from the outputs of the iterate that is actually booked. The availability correction precedes the host
step and residual evaluation; the host and radial models are restored between rejected iterates. This addresses
the main acceptance-policy defect identified in W4b-1c. Native archives retain flags and the final attempted
residual when the explicit iteration/halving budget is exhausted.

R-A is a useful comparison: changing acceptance alone leaves the oscillation; including the host response removes
it. The improvement is present in gross exchange, not merely cancellation of large positive and negative totals.
At loam L1, the chain-net chunk-sign split falls to 4.765 L loss and 0.529 L gain. Splitting every segment before
summing gives 9.005 L loss and 4.770 L gain; these also remain small and nearly unchanged at L2/L4. Segment-level
second differences do not reveal a hidden counterpart of the old large chain oscillation.

The loam column-balance diagnostic also improves substantially: the archived endpoint-face calculation gives
total below-liner residuals of −0.276, −0.099, and −0.061 L at L1/L2/L4, with maximum per-column residual/gross
ratios 1.05%, 0.40%, and 0.25%. These are useful supporting diagnostics, not a replacement for the outstanding
geometry and independent boundary tests.

The dump-time fix addresses a real provenance defect. Both the L4 coupled run **and its control** archive the
early dump at chunk 192; both retry it. Requiring the frame used for restart and accounting to be at the chunk end
is appropriate. Changing the initial native step is a numerical change, but the registered interface schedule and
physical inputs remain fixed. This is a defensible repair and rerun, unlike excusing an early frame as a completed
chunk because the final native solve subsequently finished.

R-F's gated differences are indeed 0.808 L recession exchange, 0.0519 L end storage, and 0.000455 of S_drain.
Its recession delivery changes by −1.665 L, which is reported but not gated. Preserve that distinction.

## 2. HIGH — the storage quantity is an end inventory, not recession storage change

`summarize_pair_from_archive` reads `dS_network_m3` from the coupler's whole-run ledger. In these initially empty
chains it equals final storage. C1″ deliberately registers that quantity, so the evaluator is applying the written
gate correctly. The interpretation that recession storage change agrees to 0.2 L is stronger than that gate.

Directly differencing `V_seg` at the exact rain-off boundary and at the end gives:

| Loam quantity | L1 | L2 | L4 |
|---|---:|---:|---:|
| Final network storage, L | 196.909 | 196.781 | 196.735 |
| Rain-off network storage, L | 206.158 | 206.772 | 208.653 |
| Actual recession storage change, L | **−9.248** | **−9.990** | **−11.918** |

The recession drawdown spans **2.670 L**, not 0.2 L. Its successive changes are 0.742 and 1.928 L; they grow.
Applying the same 2.1 L rule to this additional quantity would still pass because both differences are inside
the absolute tolerance. That would be tolerance-level agreement, not evidence of a decreasing error or agreement
to 0.2 L. It is also roughly 22% of the finest-level recession drawdown.

Likewise `gap_m3` in the registered recession set is explicitly whole-run runoff. The four-quantity set is a mix
of a recession flux, final inventories, and a whole-run flux. Keep its registered result, but describe those
observables accurately. Future phase claims should also report the phase's own storage change and flux balance.

## 3. HIGH — capture timing is a justified hypothesis, not an established explanation of the storm drift

The one-chunk pending-water delay is real. The package changes neither that handoff rule nor the drain law.
Nevertheless, `_host_step` recomputes capacity, drain, return, and spill from each iterate's network result.
Changing the host feedback changes those actual fluxes and the adaptive schedule. It is therefore inaccurate
to treat the observed remaining dependence as uniquely identified by holding the capture *law* unchanged.

The archived budgets give a strong reason to investigate the capture/return system:

| Loam whole-run quantity | L1 | L2 | L4 |
|---|---:|---:|---:|
| Capture, including final pending, L | 1022.669 | 1227.132 | 1377.114 |
| Network overflow returned to host, L | 756.183 | 947.761 | 1089.525 |
| Sump spill, L | 1475.463 | 1283.787 | 1140.746 |
| Storm wet exchange, L | 65.239 | 78.383 | 86.765 |
| Paired gap-runoff arrest, L | 204.869 | 205.306 | 205.218 |

The almost constant arrest coexists with **354 L** change in capture and **333 L** in returns. This establishes
large, resolution-sensitive internal throughput. It does not prove how much of the storm wall flux comes from
delayed capture, axial routing, capacity/overflow switching, evolving host pressures, or contact discretization.
The convergence of a net runoff difference does not imply convergence of these pathways.

Use W4b-1e to discriminate those causes. An informative first ablation holds the prescribed host-pressure and
actual capture-volume histories fixed, preserves the same total water input, and changes only its temporal
handoff to the network. Register how the time histories are represented on different schedules. A coupled test
then determines whether the isolated timing effect survives host feedback. Neither result should be assumed.

The capacity issue from the preceding review still applies: moving `D` into the same solve while retaining
`D = V_max − V_end(D)` gives half capacity for an initially empty, blocked, lossless single vessel with ample
water. Write the intended intake balance and its evaluation time before implementing it. Distinguish an altered
intake law from a different numerical treatment of that law. Include finite pond, empty/full blocked vessels,
throughflow, wall gain/loss, and reduced host acceptance; no water credited provisionally may escape through an
outlet or wall before a lower accepted removal is reconciled by a consistent re-solve.

## 4. HIGH — diagnose the clay iteration before interpreting or generalizing its failure

The four flags are real and are correctly retained. Their final scaled residuals are **1.061, 88.216, 62.029,
and 14.916**. Thus one first-wetting chunk barely misses, two miss by 12–18 mm, and the recession-transition
chunk misses by about 3 mm. The record's broad statement that these chunks chatter between two values at
10–100 times tolerance does not describe all four histories.

More fundamentally, eight unsuccessful relaxed iterates do not establish that the map is noncontractive,
or that the host's response is largest there. The maximum norm can change its controlling component; Aitken's
weight also changes. Neither the responsible component nor all failed halving histories are archived. The
supported conclusion is **failure to meet the residual tolerance within the chosen algorithm and budget**.

There is a specific confound worth logging. On halving, `inflow = removed_prev / dt` still delivers the entire
previous chunk's pending volume into the shortened chunk. At the first clay flag, **11.938 L** enters over
0.000802 d, about **14.89 m³/d**. Two halvings multiply this inflow rate by approximately four relative to the
original attempt. Halving consequently changes the forcing rate as well as the integration interval. This is
consistent with the registered delayed-volume algorithm, but it is not a clean experiment isolating a smaller
step under the same forcing. It could interact with capacity, contact wetting, and iteration convergence.

Make the proposed diagnostics a prerequisite, not an optional later package:

- Archive every iterate, including discarded longer attempts: input/output interface vectors, component names,
  raw and scaled residuals, Aitken weights, exchange proposal/acceptance, wet/dry weights, drain scaling,
  capture/pending, return/spill, and the native attempt identifier.
- Retain reproducible chunk-start state for the host, network, radial models, pending volumes, adaptive-history
  variables, and carried native step. A pressure PFB alone cannot restart the coupled experiment faithfully.
- Replay the short first-wetting and rain-off windows with the current algorithm unchanged. Identify whether
  the limiting residual belongs to vessel head or a particular host layer, and whether contact/capacity switches
  coincide with it. Compare a constant-forcing refinement where appropriate.
- Only then test a narrowly chosen relaxation or iteration-budget change. A pressure residual should also be
  related to the resulting flux/volume error by a tighter-tolerance comparison; passing 0.2 mm alone is not an
  established bound on all nonlinear water-budget observables.

Flagged acceptance is an explicit diagnostic policy here, not a hidden bug. Keep it available for diagnosis;
do not use a physical-validation result that depends on unresolved flagged chunks without bounding their effect.

## 5. MEDIUM — the general D2 growth formula is wrong; the empirical discriminator is not a proof

The record's opening statement claims the temporal exchange differences have ratio
`−(g r_c + g dt/C)` exactly on the linear model. That is correct for the special pinned pure-resistance case
with the capacity term absent. It is **not** the general sequential time-stepping recurrence implemented by
`TwoNode`.

For a pinned fill, `b = 0`, and `r_c = 0`, the implemented equations give
`E_(n+1) = (1 − g dt/C_h) E_n`. The exchange differences have the same ratio. Running the supplied model with
`g = C_h = 1` and `dt = 0.25` gives **+0.75**, not −0.25. With `g dt/C_h = 1.2`, temporal oscillations decay with
factor −0.2, despite a within-chunk plain fixed-point iteration having magnitude of gain greater than one.
The existing D2 test and the record's detailed table actually use the correct capacitive expression.

With a pinned fill, no external drainage, and nonzero resistance, the temporal recurrence instead has memory:
`E_n = (1 − a − b_r) E_(n−1) + b_r E_(n−2)`, where `a = g dt/C_h`, `b_r = g r_c`.
Its characteristic roots, rather than the sum of two asserted gains, determine temporal stability. General
finite-capacity/draining cases need their corresponding state-transition map.

Correct the opening interpretation and module explanation. Separate temporal amplification from the
within-chunk iteration map. D1's “conductive” label is the outcome of its registered empirical threshold;
the finite-level fit and a void independent gain estimator do not prove refinement can never stabilize the
actual nonlinear system. No need to spend another ladder trying blind refinement: R-A/R-B already provide
better evidence for the practical remedy. But retain “not stabilized at the tested levels” as the empirical
claim, and measure a within-chunk response before making a stronger mechanism claim.

Registration detail: deviation 6 legitimately changes the mock count clause before the native runs.
Deviation 1 is different: D2's count prediction failed, while §5 literally says to stop if D2's predictions
fail. It was treated as nonblocking by interpreting the explanatory parenthesis. That exception is documented,
but was not applying the original stop condition literally; the later mock re-registration does not expressly
rewrite it. Preserve it as a deviation. Future registrations should separate correctness/stability stops from
performance-count expectations to avoid this recurring ambiguity.

## 6. MEDIUM — the runoff miss is small, but “the noise floor” is not identified by this package

The exact C1″ runoff differences are **d1 = 1.23723 L**, **d2 = 0.92445 L**. The absolute clause passes; the trend
allowance is 0.74234 L, so the trend miss is **0.18211 L**. Calling it a “1 L miss” conflates the difference and
the amount by which it misses the criterion. Keep FAIL, without implying a large physical discrepancy.

The controls move similarly: 3168.031, 3169.705, and 3168.692 L through the gap. Their matched differences leave
the arrest much steadier. This supports a common schedule/host contribution. However, the old L2p comparison
changed the chunk schedule under the old coupling; it contains deterministic discretization effects and is not
an independent noise measurement under this algorithm. Its loam gap difference is **1.265 L**, not ≤1 L.

The current coupled whole-domain balance residuals are −0.514, −2.120, and −1.158 L; controls are −0.703,
−2.541, and −1.411 L. These satisfy the package's rain-relative criterion but are relevant at a 1 L runoff
tolerance. They do not identify an error in the particular gap meter and must not be subtracted from that meter
as a correction. They do prevent treating a very small level difference as demonstrated absolute accuracy.

Do not enlarge the tolerance just to remove this miss. If a pass at that precision matters, use one registered
schedule perturbation under the new coupling and a host-solver tolerance check, with both paired and absolute
runoff reported. Otherwise leave the small numerical miss visible and proceed with the causal diagnostic.

## 7. MEDIUM — correct units and distinguish accepted-attempt counts from total work

The final paragraph of §8.7 contains repeated litre/millilitre mistakes:

- New arrest spread: **0.4368 L = 436.8 mL**, not 0.4 mL.
- L2 → L4 arrest change: **0.0878 L = 87.8 mL**, not 0.3 mL.
- Old W4b-1c arrest spread: about **24.7 L**, not 25 mL.

The improvement is substantial without overstating its precision. At L4 the loam result remains **38.218 L above
the upper edge** of [157, 167] L, about 23% above that upper edge. That mismatch is much larger than the remaining
level spread; it is the decision-relevant physical issue once numerical and host-construction questions are settled.

`fb_iters` counts only the final, retained halving attempt. Work spent on discarded longer attempts is omitted.
For host-loop runs the actual interface evaluations are `chunks + feedback restores`: loam L1/L2/L4 are
**510/855/1591**, clay **643**, and V3 **470**, giving means **2.02/1.71/1.60, 2.38, 1.81**. The corresponding
reported retained-attempt means are 1.87/1.68/1.58, 1.79, and 1.65. R-F remains inside 2.5 either way. Report both
counts, and native dump/solver/drain retries separately, when discussing computational cost.

## 8. Practical pathway

The work is now close enough to a usable numerical method that the next experiments should each resolve a
specific decision. A clean loam recession baseline is available; a general two-host solver is not yet established.

1. **Make the next diagnostic reproducible.** Add full iteration/component archives and replay the clay windows
   before selecting a solver modification. Correct the record's quantities, units, and theory wording. This is a
   small, bounded prerequisite; it does not require repeating all six pairs.
2. **Register W4b-1e as a capture-timing experiment.** Begin with fixed-history ablations and small analytical
   capacity cases, then a coupled loam confirmation. Define pending-water timing, the capacity balance, axial
   inflows/outflows, overflow, and reduced-acceptance reconciliation explicitly. Hold physics and target bands
   fixed. Record gross capture/return/spill and phase budgets alongside runoff arrest. A useful outcome can be
   a rejected timing hypothesis; success is an attributable result and a conservative, well-defined update.
3. **Resolve the host geometry and receiving boundary before physical inference.** W4b-1c's nonintegrable pad
   slope field and flattened-sump gravity defect still stand. Design the geometry from a consistent elevation
   field, then demonstrate stillness and the intended surface-routing behavior. Revisit the toe with matched
   initial water and separate interior delivery, toe storage, and external exit. W4b-1d's stability result does
   not repair these constructions. A bounded timing diagnostic on the present host remains useful, but another
   full physical ladder on it would have limited value.
4. **Then measure the remaining model discrepancy.** Rerun the minimum validation set on the corrected host
   with an established acceptance/timing scheme. If loam still misses by tens of litres, use matched head histories
   and side/top/bottom/toe flux budgets to test omitted vertical supply and dry-soil wetting. Neither mechanism
   should be tuned to cancel the present runoff-band error. Preserve the existing storage proxy/fringe limitation
   until an independently justified storage contract replaces it.

Before a broad run set, use clear advance conditions: stable accepted interface states in the relevant windows,
exact accounting of intake and returns, an independently checked geometry, and observables defined at the same
locations and times as their references. Keep performance expectations separate from these scientific conditions.

## Verification

- Rebuilt all six pair summaries from the NPZ archives without writing into the run directories; reproduced
  the R-A/R-B/R-E/R-F and C1″ readings and independently computed phase storage changes, gross exchange,
  capture/return budgets, and iteration costs.
- Re-ran the new stability suite: **20 passed**. Re-ran the cases suite: **205 passed**. No new ParFlow experiment
  was launched; the full network/native-test counts in Claude's report were not independently rerun here.
- Independently audited **5,056 accepted native chunks across all six coupled/control pairs**: complete final
  native solves, dumps at the chunk end, bit-identical pressure restarts, and exact paired schedules throughout.
  Recomputed storage, pond, runoff/lane meters, source volumes, sump pressure, and row times from the raw PFBs.
  Maximum source discrepancy was **1.39e-17 m³**, pond discrepancy **2.78e-18 m³**; the other audited quantities
  matched exactly. These are provenance/accounting checks, not bounds on discretization error. Rejected nonlinear
  attempts were not all independently audited. Script and machine-readable results:
  `/private/tmp/w4b1d_raw_audit.py`, `/private/tmp/w4b1d_raw_audit.json`.

Only this review file was added. No implementation, registration, or original record was edited.
