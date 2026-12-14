# W4b-1i critical review — 2026-10-05

**Continuation note (2026-10-05, repository at `4ce2f33`):** the original review below concerns `8796952`. Claude has since integrated its findings in W4b-1i record §9 and added the ratio guards and stop-gate enforcement. I inspected those changes and reran the W4b-1i / W4b-1h tests: **31 passed**. The subsequently landed W4b-1j stage R reports that C1's top-layer flux is resolution-sensitive and stops before building M27. That newer result supersedes the recommendation below to use the top-layer flux as a fixed physical development target: **hold M27 pending assessment of reference resolution and suitable aggregate targets.** I read the W4b-1j record during this continuation; this note is not an independent audit of its implementation or native results. The original findings and verification below are preserved as the dated review.

Reviewed landing `8796952`, preregistration `34bf94f`, deviations `6d0821b` / `2823baa`, the implementation and tests, and the read-only W4b-1i / W4b-1h / W4b-1g archives.

**Assessment:** retain the registered result at 0.129 d. The disjoint budget makes the missing top-layer pathway a well-supported target for one candidate. It does not uniquely identify the cause of the coupled error or rule out storage–head and capture-history effects. M27 needs a predictive top-layer contact state and matched development metrics before a ladder run; a direct soil-to-vessel sink is not yet justified.

## 1. The main budget holds; the causal exclusions are stronger than the experiment

The record's §0.4 and §6 rule out capture timing and M26. What was measured is a budget on one coupled trajectory, not an intervention that separates those mechanisms.

At L4, 0.129 d, the paired represented-minus-resolved values are:

| Quantity | Difference, L |
|---|---:|
| Footprint net surface intake | +30.42 |
| Outside net surface intake | −64.28 |
| Supply into the outside region | +63.11 |
| Outside storage, including pond | −1.17 |
| Footprint storage, including network and pending | −32.70 |

These support the registered “outside / displacement / footprint storage” readings. An independent integration of the dense native velocity fields through frame 86 reproduces the feature's top-layer lateral inflow, **−51.239468 L**, and below-top exports, **+23.214724 L** in layers 6–14 and **+27.539586 L** in layers 0–5.

The exclusions should nevertheless be narrowed:

- **Spill and return are excluded as direct losses before t\*.** Their archived cumulative volumes are zero there.
- **A net shortage of surface intake into FP at t\* is excluded.** A wrong capture history or delivery lag is not thereby excluded: either can change the vessel head, exchange, and outside infiltration. Pending at t\* is 8.884 / 5.554 / 2.832 L at L1 / L2 / L4. That inventory is already included in FP storage, so simply delivering it sooner cannot add that amount to the combined FP budget; its possible effect is through changed dynamics.
- **The location of missing storage does not exclude M26's storage–head law.** M26 acts on the vessel below the top layer. At the archived L4 inventory of 156.139 L, its law raises the mean head by about **23.2 mm** relative to the original porosity law at the same segment inventories. At 97.687 L it raises it by **14.5 mm**. These are algebraic comparisons, not counterfactual simulation results, but they show why a deficit below the top cannot exonerate that law. Head affects wall exchange.

The registered classification remains valid. A defensible interpretation is: **the budget identifies a missing top-layer route and excessive net export as leading correction targets; capture-history and storage–head interactions remain unresolved.** This does not require another broad diagnostic campaign before testing a candidate.

Also distinguish an accounting decomposition from a predicted intervention effect. On a consistently paired basis, the +63.110 L supply difference splits into **+51.178 L at the top** and **+11.932 L below it, including network exchange**. The record's approximately 51.5 + 12.4 L uses feature-only components against a paired denominator. The difference is small and does not change the conclusion. Neither version means that restoring this pathway will recover 51 L, or 82% of the outcome error: changing it changes the other fluxes too.

## 2. One all-level claim contradicts the archived gates

Record §0.1 says the readings also agree at 0.1005 d at every level. `W4b1i_E.json` says otherwise:

| Level at 0.1005 d | G-close difference, L | Allowed magnitude, L | R-where |
|---|---:|---:|---|
| L1 | −2.2790 | 1.9808 | not readable |
| L2 | −1.9331 | 1.9264 | not readable |
| L4 | −1.7381 | 1.9735 | outside |

L2 is a very small miss, but the registered rule still applies. Correct the prose to “all levels at 0.129 d; L4 also at 0.1005 d.” **This does not invalidate the registered result at t\*.**

## 3. M27 needs the pressure of the unsaturated top layer, not just a destination for its water

The record correctly leaves the correction's form open. The native fields constrain that form more strongly than the proposed description currently does.

Using the resolved fill's own common elevation datum, I read:

| Time, d | Mean hydraulic head in top-layer fill cells, m | Mean head in saturated fill cells, m | Difference, mm |
|---|---:|---:|---:|
| 0.0495 | 0.7650 | 0.3335 | 431 |
| 0.1005 | 0.7836 | 0.6464 | 137 |
| 0.129 | 0.8810 | 0.8805 | 0.5 |

At 0.1005 d the top fill has saturation 0.287–0.474, with median pressure −0.148 m; the neighbouring topsoil's median pressure is about +0.00019 m. The lateral inflow enters an unsaturated, vertically transmitting top layer whose hydraulic head is not the saturated fill's head. The states approach each other only later.

Consequently, connecting soaked topsoil directly to the vessel's hydrostatic head can overstate the early driving gradient. This is a risk to test, not a finding about an implementation that does not yet exist. A one-way seepage-face approximation or a reduced top-layer state may be sufficient; the package does not establish which. Require a predictive constitutive rule and vertical-transfer/storage accounting, rather than using the resolved pressure history or interpreting “network ownership” as proof of instantaneous delivery to free water.

Ownership must also be explicit: subtract every accepted transfer from the host donor once, credit it to one network-owned store once, and account for any top-layer inventory within the existing total capacity. The host's open top cells already exchange laterally and hold water. M27 must specify how its represented fill contact relates to those cells so it does not add a parallel duplicate path or another uncounted storage volume. Couple the transfer to the existing host feedback and donor-availability check.

## 4. There is a better matched C1 development target already archived

The cited **−7.087 L** in W4b-1h §10.1 is C1-on's **above-fringe contribution below the top layer**, not its top-layer lateral inflow. It establishes a related direction, but is not the right target for a top-layer-only correction.

`W4b1g_review.json → contact` already provides the disjoint top-layer meter:

| C1 phase | Top-layer lateral flow, L, positive out |
|---|---:|
| Rain-on filling | **−20.8153** |
| Rain-on full | −1.1236 |
| Rain-off filling | +0.2963 |
| Rain-off drain-down | +0.0032 |

Develop M27 against that physical face group, its temporal evolution, top-layer storage, and vertical transfer. Retain the existing below-top groups as non-regression diagnostics. A lower whole-contact error could otherwise hide cancellation between a new top inflow and the existing incorrect band export—the same problem exposed in W4b-1h.

A transfer restricted to topsoil-to-network inflow also needs an explicit scope: the rain-off reference has a small opposite-sign top flux. Do not call a one-way candidate a generally validated top-layer contact without checking when that simplification is acceptable.

## 5. Stable outcome and classification do not imply converged component histories

At 0.129 d the all-lane discrepancy changes little across levels, but several interacting components do:

| Feature-run quantity, L | L1 | L2 | L4 |
|---|---:|---:|---:|
| Cumulative capture | 211.33 | 218.84 | 222.07 |
| Exchange to soil | 56.29 | 60.58 | 63.10 |
| Vessel inventory | 146.15 | 152.71 | 156.14 |
| Pending | 8.88 | 5.55 | 2.83 |
| Footprint pond | 11.02 | 5.66 | 2.89 |

The record acknowledges pond dependence. The stronger implication is that compensating internal changes still exist at the very time used to diagnose the error. M27 should be assessed against component histories as well as the cumulative outcome and categorical budget readings. Preserve the existing endpoint target; do not infer component convergence from staying inside it.

## 6. Meter and evaluator qualifications

`I` includes pond change. It is a residual net intake into the combined subsurface-and-pond region, not a direct measurement of infiltration alone. At L4, t\*, the paired outside pond difference is only −0.656 L, so this qualification does not explain away the −64.28 L outside result. The separately archived printed top-face fluxes also support the same direction: their paired FP / OUT differences are approximately **+27.58 / −62.47 L**. They use a different storage boundary and are checks, not replacements for the registered meter.

G-close cancels the interior lateral flux by construction. It therefore cannot independently establish the accuracy of that regional split. The native wall integration and the separate printed surface-flux check add useful support beyond global closure.

Two code issues should be fixed before reusing this evaluator for new cases, without changing the present readings:

- `parflow/cases/w4b1i.py:331`: `_readings` computes ratios before applying readability floors. An all-zero synthetic state raises `ZeroDivisionError` instead of returning “not readable.” Apply guards before division.
- `parflow/cases/w4b1i.py:510`: `evaluate` can report successful predictions even when `E['gates']['passes']` is false; `stage_E` also computes readings before enforcing the non-control stop gates. Enforce the registered stop/invalidation rules explicitly. The actual t\* gates pass, so this is a latent enforcement defect, not a retrospective failure of this package.

## Practical next package

I support **one bounded M27 development-and-confirmation package**, while retaining M23–M26 as the scoped baseline:

1. Correct the 0.1005 d claim and narrow the causal exclusions. Freeze the baseline, targets, and archive references.
2. On C1, register one predictive top-layer rule with explicit contact pressure, donor availability, vertical delivery, and storage ownership. Use the actual top-layer meter above, with matched control-volume closure and fixed absolute/relative tolerances. Check hydrostatic zero exchange and the rain-off case before proceeding.
3. Freeze the candidate before V2b. Test L1 / L2 / L4 once. Require a numerical definition of “most of the deficit,” for example at least a 50% reduction at t\* (a proposed new criterion, not an existing gate), alongside the unchanged endpoint band, the full early cumulative curve, component convergence, conservation, and no new solver flags. Archive the separate top intake, below-top exchange, capture, pending, vessel head/storage, and pond histories. Do not tune a conductance to recover 32 L.
4. Use new forcing histories for transfer evidence, including a case that leaves the vessel partly filled. H1/H2 can provide prospective tests if still unrun. The amp864 pad history has now informed mechanism selection repeatedly; its H3 check remains useful confirmation, but should not be described as independent held-out evidence merely because its gate is unchanged.
5. If the candidate passes its declared checks, retain it and move to V4/V8 and sparse closure. If it fails, record the specific failure and continue that broader work on the scoped baseline; another sequence of contact variants should require a new decision.

The purpose is to test whether a physically specified missing pathway improves both the dynamics and the budget. Recovering one cumulative runoff number alone is insufficient evidence of that.

## Verification

- Ran `.venv/bin/python -m pytest network/tests/test_w4b1i.py network/tests/test_w4b1h.py -q -o addopts=''`: **23 passed**.
- Recomputed archive-level regional, paired, gate, source, pending, and pathway comparisons; checked the existing C1 top-layer meters.
- Independently integrated the dense native lateral velocities through 0.129 d and inspected native pressure/saturation fields at the common early times.
- No native solver simulations, implementation changes, archive rewrites, commits, or pushes. This review file is the only added artifact.
