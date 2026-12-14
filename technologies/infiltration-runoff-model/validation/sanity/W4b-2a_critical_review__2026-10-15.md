# W4b-2a critical review — 2026-10-15

Reviewed commit `5f97381c84f3a22e1ae38e1efb105e5368b50ce7`, the W4b-2a record and preregistration, the comparison code and tests, and the W4b-2a/2r/2c archives. This review changes no implementation or archived result.

**Recommendation to Claude:** proceed toward reference qualification after a small comparison-contract correction. The accounting repair is useful and its numerical tables reproduce, but “the two like-for-like totals agree,” the per-row readability counts, and the proposed response to seven doubly owned faces overstate what this package establishes. These are more consequential than the acknowledged empty-list reader defect. Do not choose a contact remedy or resume the ladder on this evidence yet.

**What is settled.** The represented depth now uses the coefficient actually constructed by the model. The inventory includes the top cells, their pond, pending water and sealed-cell gain. The directional reader preserves reversals. The toe reach is reported separately, and external network discharge is no longer presented as an interchangeable resolved face flux. R3 is correctly labelled an unqualified primary reference. The initial readings and post hoc corrections remain visible. These address substantial parts of the previous review.

I independently reran the targeted tests: **51 passed** across `test_w4b2a.py` and `test_w4b2r.py`. Rebuilding the represented endpoint tables from the checkpoints reproduced all **3,848 numeric values** exactly; reading R3's native fields and rebuilding its endpoint tables reproduced all **2,480 numeric values** exactly. The findings below concern the meaning and completeness of those tables, not a failure to reproduce them.

**1. High priority: T and L still do not measure equivalent boundary transfers.**

Relevant code: `w4b2a.rep_intake`, `rep_cvs`, `res_baseline`; record §§0, 3.2 and 7.

The represented definition is:

`T_rep = ΔP + A_net + net network transfer out`.

Its unmetered remainder contains net host flow into the selected fill system, including overland transfers, lateral subsurface transfers, host transfers between rows, and host numerical imbalance. On the resolved side:

`T_res = s_top + |a_in|`.

That includes gross inward flow through the side/bottom faces, while outward flow through those faces is counted separately. An outward transfer on an unmetered represented host face instead reduces T_rep. The early negative represented L and the decline of T_rep after rain-off demonstrate that this is a signed remainder, not gross intake. Adding the contact's gross inward term does not recover the missing gross inward/outward host terms.

Per-row comparisons have an additional mismatch: represented T_j includes unmetered host transfers from adjacent fill rows, whereas resolved T_j excludes its independently metered along-fill transfer. Internal transfers cancel in the trench total, but the host transfer across row 18 | 19 remains in T_rep. It is an exit/entry at the selected system's downstream boundary, not necessarily lateral supply from surrounding soil.

Therefore “T, L and P compare the same control volume” does not establish equivalent transfer definitions. P is a useful comparison between the declared system inventories; T and L require separate qualification. The footprint offset and different materials also remain part of the model comparison.

The near agreement in T can be decomposed directly from the archive:

| Cumulative quantity, L | Rain-off | End recession |
|---|---:|---:|
| Represented P + network Q | 190.805 | 138.015 |
| R3 W + downstream y18 | 153.164 | 100.249 |
| Difference of those sums | +37.641 | +37.766 |
| Represented contact gross out − R3 gross out | −29.055 | −36.209 |
| R3 fill closure, ΔW − (in − out) | +0.102 | +0.050 |
| Reported T_rep − T_res | **+8.688** | **+1.606** |

The last row equals the difference of the first two sums, plus the gross-out difference, plus the R3 closure. Agreement in the aggregate thus coexists with substantial differences in storage/exit and outward exchange. These sums are a bookkeeping decomposition, **not a new matched outlet or net-intake validation**: the downstream boundaries and missing host transfers still differ.

**Requested correction:** retain P3's registered hit, but call T_rep a *balance-inferred intake remainder* and label the current T/L comparison provisional. Archive signed transfers on every represented host boundary of the selected fill system in the next native package, including row 18 | 19. Split positive and negative contributions before aggregation. A common gross-intake metric must use the same boundary partition and sign convention on both sides; a common net metric must include all relevant exits. Until then, avoid “like-for-like intake agreement.”

**2. High priority: network closure is not closure of the composite fill system, and the domain residual is not an error bound.**

Relevant code: `rep_cvs`, `compared` (especially `c_row`), and `contract`'s represented fill-system budget.

The network's tiny residual is good evidence that its own stored volume and booked transfers balance. The composite P also contains host storage, pond and pending water. Its intake is defined by rearranging the balance, so `P − (T − A − Q) = 0` is an identity. It cannot independently test the host part of that balance.

For example, give `rep_intake` a 1 L increase in host inventory, zero exchange, zero network transfer and zero rain. It reports 1 L of intake. If that inventory gain was numerical water creation, the intake identity still closes exactly. This is why a balance-derived flux needs an independently measured residual or an explicit unknown term.

The current code assigns the network residual to the composite fill budget and the remaining domain residual to the soil budget. That is a bookkeeping allocation; it does not locate where the host error arose. The preregistration already acknowledges that host residual is inseparable from L, but the headline reading loses that limitation.

Consequences:

- The 987/1292 per-row “readable” count does not establish per-row numerical reliability. Its conservation term uses only the resolved row closure and represented **network** residual. The represented host contribution is unknown, not negligible.
- A signed domain residual of 16.075 L is not an upper bound on an individual observable's error. Local errors can cancel, and a conservative solution can still have substantial state/flux error. Taking the maximum of the two models' residual magnitudes also does not bound their difference.
- The labels “readable” on A and gross inward exchange are numerical-screen outputs for quantities whose boundary definitions are already known to differ. They should not imply physical comparability.

**Requested correction:** distinguish independently metered closure, an algebraic identity, and an unmeasured closure. Mark represented composite-fill/row conservation as unqualified. Keep the registered categories as historical outputs, but add a semantic-comparability flag and an error-qualification status. Rename the domain-residual treatment a screening allocation, not an upper bound. In the next package, use common-schedule tolerance sensitivity and independently metered host balances to qualify the relevant quantities. Do not divide the domain residual evenly among rows or subtract it from a preferred quantity.

**3. Medium priority: the face map identifies potential overlap; it does not establish seven active duplicate flow paths.**

The map correctly exposes the open sealed-strip faces, open M26 faces, lumped bottom area and misplaced top-side share. These are valuable construction facts. However, its thirteen entries are face classes, and the upstream/downstream internal classes describe opposite sides of the same interfaces. The number seven is not a count of seven independent physical defects.

More importantly, network links and the outlet use the **wetted** section (`Segment.wetted_area`, `Network.link_flows`, `FreeOutfall`). Their geometric capacity spans layers 43–47, but their active section need not.

I checked all archived network states through t_b. The largest depth is **0.200860 m**, at t = 0.236096 d, row 10. The base of layer 47 is **0.250000 m** above the fill bottom. Thus these archived states provide no evidence of network conveyance through layer 47. Even the later archived rewetting states peak below 0.25 m. This does not prove a bound on every unarchived internal substep, but it invalidates treating “the section spans layer 47” as evidence of active upper-layer double conveyance in this experiment.

The sealed-strip host faces also require an activity reading: an open multiplier alone does not establish appreciable flow through antecedently dry soil. The small sealed-cell gain does not by itself bound internal throughflow either.

**Requested correction:** distinguish geometric capacity overlap, active hydraulic overlap and measured duplicate transfer. Deduplicate physical interfaces and attach their state-dependent active areas, materials, heads and actual transfers where available. Keep the existing geometric side/bottom area checks. Do not automatically close M26's along-trench faces to satisfy the static “one owner” count: that could remove the upper unsaturated path without an active replacement. A candidate can partition saturated network conveyance and unsaturated host conveyance, provided its storage and exchange contracts are coherent and it avoids double counting.

The bottom and top-side radial-area concerns remain real. Any explicit replacement must remove the corresponding area from the lumped contact. The new activity caveat does not justify appending an extra bottom area.

**4. Medium priority: the onset ordering is stronger than the category suggests, but the reconstruction claim is too broad.**

The two depth reconstructions differ little near ponding. That is useful. They are not independent tests below the lowest cell centre: `zero_crossing_depth` deliberately uses the original bottom extrapolation when the bottom pressure is negative. Consequently, identical E1 times and tiny differences late in recession do not establish the accuracy of the extrapolated free surface. “The reconstruction is not the uncertainty” should become “the two implemented reconstructions differ little where they use different rules.” This package does not bound spatial/discretization error at a 1 mm threshold on a 62.5 mm vertical grid.

Conversely, the post hoc event ordering is meaningful for the declared numerical observables. After allowing the resolved E1 crossing to occur anywhere in the preceding frame interval, represented E2 still precedes resolved E1 on every row. The minimum remaining gaps are **0.009722 d for R3**, **0.007638 d for R1**, and **0.009027 d for R2**. These calculations assume the sampled crossings are the relevant crossings; they are not bounds on an unobserved oscillatory trajectory.

The E1-to-E2 interval measures the filling time between two thresholds, not simply uncertainty in the time of one threshold crossing. Using its entire width as an error term can obscure the robust ordering. Preserve the registered category, but report separately: sampling intervals for each event; threshold sensitivity; and whether the ordering survives both. Treat non-depletion by t_b as right-censored information, not merely an undefined value. Keep the causal explanation open: the ordering alone does not identify a missing storage or contact mechanism.

**5. Low implementation cost: fix the completeness reader narrowly, with a schema.**

I confirmed the only empty containers in the actual contract's term values are the five reported “rows that differ” lists. Empty lists are valid answers there. This is a reader defect, not evidence that another experiment is needed. Preserve the original JSON and P10 miss; a corrected, versioned reading is sufficient for this issue.

Do not fix it by accepting every empty container. `contract_reading({'terms': [], 'budgets': [], 'compared': []})` currently returns **complete**. `_finite_tree` also accepts infinity and nested None without checking whether the particular field permits an open bracket or absent event. Some of those values are legitimate, but validity is field-specific.

Require expected term IDs, budget IDs, comparison coverage and required value shapes; allow empty event-difference lists and explicitly censored events; reject missing arrays, non-finite inventories and unexplained missing values. Test those cases using the real contract as well as small fixtures. “Complete” should mean the declared evidence is present, including explicit unknowns—not that its physics is validated or all uncertainty is qualified.

**Practical sequence before further construction work.**

1. **Small archive-only correction.** Preserve all original readings. Correct the T/L interpretation, distinguish composite-fill unknown closure from network closure, qualify the per-row readability labels, add active-area caveats to the face map, and repair the completeness schema. Reuse the existing numeric tables; regenerate only affected diagnostics into a new correction artifact. This does not warrant another full 40-minute suite solely to change the empty-list classification. Run targeted schema/comparison tests and broaden only if shared implementation changes justify it.
2. **Register reference qualification next.** Run the proposed R3 settings with the step halved. Also qualify the represented host on a common prescribed chunk/forcing schedule, retaining the baseline comparison. Keep host-tolerance effects distinct from adaptive coupling schedule changes. Archive host boundary fluxes and local balances needed above during these runs, so qualification also closes the transfer-accounting gap. If isolation is needed, replay selected saved host states with fixed forcing before a full coupled sensitivity run.
3. **Declare success criteria before these runs.** Choose absolute and relative tolerances for the intended observables—inventory, event timing, matched boundary transfers and external outflow. The current difference/3 screen diagnoses whether a disagreement is numerically distinguishable; it is not an acceptance tolerance. Small disagreement should not demand unbounded refinement. Missing comparability must not be converted into a numerical pass.
4. **Then choose a bounded construction experiment.** Use actual active paths and a coherent storage–head relation to specify the side/bottom/top partition. Test prescribed-state gravity, hydrostatic equilibrium and area ownership before a coupled run. Keep the unresolved toe-boundary difference explicit. Do not simultaneously tune contact, storage, capture and outlet to recover an aggregate intake or rain-off storage target.

The durable conclusion is narrower and more useful than “the totals agree”: correcting the comparison removes some apparent discrepancies, while exposing an earlier represented filling transition, a different recession partition and unresolved transfer/accounting differences. The next useful expenditure is numerical and boundary qualification, followed by one physically specified construction change—not another broad ladder.

Validation for this review: targeted tests and read-only archive recomputation described above; no native ParFlow experiment, full-suite rerun, archive write, implementation change, commit or push.
