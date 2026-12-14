# W4b-1e stage A — critical review and a bounded pathway forward

Reviewed 2026-10-03 at `7ee0b6e`. Sources: the stage-A record, its amended registration, the implementation and tests, the A0 and all 24 A1 archives under `/Users/arik/parflow-runs/w4b1e`, and the represented-network plan, including Arik's 2026-10-02 decision in §12.

**Recommendation:** accept stage A as useful diagnostic evidence, preserving A1-b FAIL and the decision reading “other.” Keep the agreed move to one larger physics package, followed by the broader ladder. Include a bounded capture/capacity diagnostic in that package, but do not make indefinite convergence of gross capture the new project objective. The next package should distinguish numerical transport, physical exchange, and the impact quantities the model is intended to predict.

## 1. What holds up

The archived numbers reproduce. All 41 numeric arrays in each A0 run equal their W4b-1d counterparts, including NaNs in the same positions. Reapplying the full A0-a contract also passes at all three levels. The capture-to-next-delivery identity reproduces to 1.08e-19 / 5.42e-20 / 2.71e-20 m³. The recorded retained and total iterate counts reproduce.

Reintegrating the raw arrays in all 24 A1 runs reproduces the storm wet exchange and network closure. There are 23 network-closure misses; the full residual range is 4.93e-10 to 4.59e-9 m³. The capture/delivery/pending identity closes to 2.43e-16 m³ in this independent summation. The run summary lists no missing required runs or companions. Reapplying the decision rule to the reintegrated exchange gives “other” on both readings. All six flag companions have zero storm flags; their exchange changes reproduce at 0.000058–0.000485 L.

On the L4 history, same minus lag is 7.823 / 3.966 / 1.970 L. On the L1 history it is 7.216 / 3.572 / 1.745 L. This is strong evidence of a first-order direct handoff error on these prescribed histories. The mean-pressure same-chunk results are nearly invariant across schedules. The crossed histories are valuable: pressure changes offset a substantial part of the capture-history effect. Keeping M20 unbuilt is consistent with the agreed conditional registration.

The record correctly preserves the physical validation failures and explicitly says that feedback-mediated timing effects remain unresolved. No new native simulation is needed just to establish these findings again.

## 2. HIGH — gross capture is not retained water or the primary impact metric

The planning paragraph at stage-A record lines 138–142 says storm capture is the volume an impact assessment reads first, and makes its convergence a prerequisite for W5. That needs qualification. Most of the increase in capture exits the network again as overflow returned to the host.

Independent reconstruction from A0's raw series, storm ending at 0.6 d, all volumes in L:

| Quantity | L1 | L2 | L4 |
|---|---:|---:|---:|
| Gross captured | 1015.148 | 1220.939 | 1373.118 |
| Network overflow returned to host | 740.422 | 933.475 | 1077.126 |
| Captured minus returned | 274.726 | 287.464 | 295.992 |
| Network inventory at rain-off | 206.158 | 206.772 | 208.653 |
| Net wall exchange during storm | 65.239 | 78.383 | 86.756 |
| Pending at rain-off | 3.329 | 2.310 | 0.582 |

Here there is no external network outlet, and the storm balance is

`captured − returned = network storage change + net wall exchange + pending change + numerical residual`.

From L2 to L4, gross capture rises 152.178 L and returns rise 143.651 L: **94.4% of the increment is returned**, leaving an 8.527 L increase in captured-minus-returned. Across L1 to L4, the corresponding increases are 357.970 and 336.704 L. This is throughput and bypass partitioning, not a 36% increase in water retained by the feature. The return destination is an exit cell; these numbers do not establish repeated recapture of the same water.

Captured-minus-returned is itself not recharge or runoff reduction: it includes pending water and network inventory, and exchanged water can later drain. Impact requires a matched control and a stated time horizon. Whole-run raw host runoff is 3350.301 / 3352.110 / 3351.283 L (spread 1.809 L), while the storm wall exchange spans 21.518 L. That mismatch is a reason to inspect compensating partitions, not proof that the internal errors are harmless.

**Improve the plan:** separate internal diagnostics (capture, spill, return, pending, head, signed/gross exchange) from outcome metrics (paired runoff reduction, hydrograph peak/timing, useful outlet delivery where applicable, soil and feature storage at stated horizons). Require adequate numerical accuracy for each quantity used in a claim. Gross throughput still matters for transport and sizing, but should not be presented as water saved. Conversely, stable net runoff alone cannot validate a model whose internal exchange has the wrong sign.

## 3. HIGH — the quarter/three-quarter split is a conditional decomposition, not causal attribution

The stage-A caveat is correct, but the headlines at lines 26–35 are stronger than it. The 5.520 + 16.007 = 21.527 L identity moves first along the schedule axis at a fixed L1 history, then along the history axis at a fixed L4 schedule. It reconstructs the observed endpoint difference. It does not show that a coupled same-chunk implementation would remove only one quarter, or that the other three quarters originate in the intake law.

The histories were generated by the lagged coupled model. They contain consequences of its capacity cap, axial routing, overflow, host response, and lag-mediated feedback. A same-chunk coupled solve would change these histories. The present ablation deliberately does not measure that response.

The crossed cases yield:

- capture contrast at the L4 pressure history: +30.9904 L;
- pressure contrast at the L4 capture history: −15.2239 L;
- interaction: −0.2402 L;
- joint contrast: +16.0068 L.

With the registered definitions, `joint = capture contrast + pressure contrast − interaction`. These are both contrasts at the high-history corner, so adding the interaction instead would be wrong. The pressure effect offsets approximately half the capture effect and is almost as large as the joint effect. “Mixed, with opposing contributions” is the useful conclusion. “Not mainly pressure” should not become a reason to defer pressure/geometry work needed to interpret the loam sign.

**Improve the plan:** retain “the capture/capacity treatment is a candidate.” Test that candidate with common external supply and a responding network/sump, so the capacity feedback remains active. Do not prescribe the capture that the test is supposed to explain. Stage A already served its purpose; another large fixed-history matrix is unnecessary.

## 4. MEDIUM — qualify schedule independence and the closure explanation

The claim that same-chunk handoff removes schedule dependence to ≤0.07 L applies to the mean-pressure representation. The midpoint-pressure same-chunk results are 88.1776 / 88.0427 / 88.7238 L, a **0.6811 L span**. This still supports a large improvement and leaves the decision reading “other,” but the general claim should include the representation sensitivity. The 0.0117 L construction discrepancy is an operational decision floor, not a demonstrated bound on all numerical errors or on crossed-history effects.

The closure misses are at most **4.59 µL**, versus a construction discrepancy of 11.7 mL and litre-scale effects. I support continuing the diagnostic interpretation while retaining the FAIL. However, being within twice the baseline closure is a comparison rule, not an experiment proving that Newton tolerance causes the discrepancy. The solver also clips states and handles active sets. Use “consistent in scale with baseline numerical closure.” There is no practical reason to launch a separate native tolerance campaign for this microlitre discrepancy.

Deviation 4 was introduced after runs began, albeit before the formal affected gate was read and with the seen evidence disclosed. It is a transparent exploratory allowance, not an untouched prospective gate. The record's retained failure and labelled decision are appropriate; the same discipline should carry into later summaries.

## 5. A practical next package

This respects Arik's approved 2026-10-02 direction: stop multiplying diagnostic sub-packages, address the loam physics, then climb the ladder. “Bounded” should mean a declared run matrix, cost ceiling and conditional follow-ups, not a promise to solve every known defect first.

### A. Define the decision and recompute its budget from existing archives

Produce one table of matched-control outcome metrics and the internal quantities supporting them, by phase and chunk level. Include the table above, paired runoff reduction, actual recession storage change, head differences, and gross positive/negative wall exchange. Keep construction/solver uncertainty separate from discrepancy against a physical reference. Choose tolerances before new runs from the smallest effect the intended comparison needs to distinguish; do not derive a pass threshold solely from the current spread.

This is analysis of existing outputs, not a new simulation campaign. The current V2b arrest remains 38.2 L above its band; no retargeting to the represented model's result.

### B. Test capture/capacity as an interacting subsystem

Use a small conservative supply–sump–network test with a specified external supply hydrograph, physical storage/rim, and an independently resolved-in-time reference. Let capture, spill and overflow emerge. Start with blocked storage, then sustained throughflow through a two-segment chain and a return destination. Include a pulse crossing filling/rain-off, since a steady case can hide scheduling errors.

At three host communication intervals, record requested/actual capture, storage availability, integrated axial transfers, overflow, spill and pending per segment. Hold the network integrator accurately resolved while varying the communication interval. The current cap is based on post-solve vacant storage plus an endpoint external-outlet rate; in this no-outlet chain, axial flow creates vacancy indirectly. That is a concrete place to test, not yet an identified defect.

Run the existing law first. If it fails a known-limit case, test one explicitly named correction. Distinguish a timing change from a change in the capacity law. Any same-chunk implementation must satisfy the previously registered two-sided conservation and availability cases, including reduced host acceptance, overflow, exchange, and nonzero initial pending. Do not revive the one-sided reconciliation.

### C. Put the loam sign under matched physical conditions

Use one small resolved/represented comparison with a consistent elevation field and independent receiving-boundary convention. Match initial ponding, pressure/saturation, fill storage, rain footprint and the observation surfaces. The existing pad's non-integrable gravity field and the earlier unmatched drain-down twins prevent a wall-law attribution merely from re-running that pad at smaller chunks.

First compare exchange under common imposed fill and far-field head histories spanning gain and loss; include the zero-head-difference check. This isolates the wall/contact mapping. Then release the fill level under common external supply and compare its evolution. The distinction yields actionable outcomes:

- Correct exchange under common heads, wrong sign when the level evolves: focus on capture, fill storage, vertical supply or receiving boundary.
- Wrong exchange under common heads: focus on the wall/contact/vertical-wetting representation before changing intake to compensate.
- Wrong behaviour already in the host-only geometry check: the physical comparison is not interpretable on that construction.

The vertical rainfall/wetting hypothesis can be one registered off/on comparison in this package, with identical physical forcing on both twins. Do not add rainfall to a radial sub-model without a conservation contract: in the current architecture its state is auxiliary and exchange is booked into the host. Rain and storage cannot be counted twice.

A zero-flow geometry check is a prerequisite to a physical claim, not a demand to redesign every host before doing useful work. Preserve old pad runs as diagnostic evidence; create a clean comparison rather than silently changing the reference.

### D. Confirm once, then broaden with explicit claim limits

After selecting a justified change, run one loam confirmation at three communication intervals with matched controls. Read both internal balances and outcome metrics. Carry forward V2b's physical target and the earlier outstanding failures. If a relevant error remains, report that result and its scope; do not automatically generate another exploratory ladder.

V4/V8 design and sparse-closure development can proceed alongside this package. Passing them later would add evidence, not erase V2b or the unresolved clay convergence issue. Before an acre-scale performance claim, W5 must distinguish spatial approximation from communication timing: compare dense and sparse under a common sufficiently accurate communication schedule first, then evaluate the proposed cheaper sparse schedule with its own error/cost reading.

Sparse spatial resolution does **not inherently require** longer host chunks. The approved plan defines it by grid resolution and a fractional-coverage closure; longer chunks are a prospective cost choice. Acre size likewise does not by itself set a local exchange timescale. Preserve the option of fine communication during filling/rainfall transitions and longer intervals in quiet periods, subject to measurement. This is a design option, not a claim that the current adapter can subcycle host feedback for free.

**Package exit:** a supported diagnosis or clearly delimited unresolved mechanism, one frozen candidate if justified, its conservation/convergence reading on decision metrics, and the resulting V4/V8/W5 claim scope. That would materially improve understanding without requiring every small numerical anomaly to be solved first.

## 6. Verification scope

Independent raw-array integration of all 24 A1 outputs; comparison of 41 numeric arrays for each of three A0/W4b-1d pairs; capture/delivery identity and iterate counts from all three A0 archives; reconstruction of the storm capture/return/storage/exchange table and whole-run host runoff; inspection of prescribed-mode dispatch, capacity policy, ledger, representation, gate and attribution code. The review does not re-audit every native ParFlow log/PFB or run a new physical simulation. Original archives, registrations, implementation and gate verdicts are unchanged.

Focused verification: `.venv/bin/python -m pytest network/tests/test_w4b1e_timing.py -q -o addopts=''` — **11 passed in 317.33 s**. No full suite or new ParFlow run. Only this review file was added; nothing committed or pushed.
