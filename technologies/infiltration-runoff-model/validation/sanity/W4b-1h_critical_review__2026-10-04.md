# W4b-1h critical review (2026-10-04)

Reviewed landing `022430a`, preregistration `08c61b8`, build `1e79ec6`, deviation `43639c9`, the implementation, tests, and read-only archives in `~/parflow-runs/w4b1h`, `w4b1g`, and `w4b1f`.

**Assessment:** retain M26 as the scoped baseline. Its prospective capacity prediction succeeds on both geometries, and the end-of-event improvement is substantial. Do not yet adopt the claim that the rainless replay establishes an adequate soil column or uniquely locates its remaining error in the wall. The archived layer results show cancellation that the total-exchange comparison conceals. Complete a bounded archive analysis of the early deficit before choosing another contact implementation.

## 1. The rainless replay's close total conceals larger errors across depth

**Priority: high, because this changes the justification for the next contact model.** Record §3, especially lines 136–143, concludes that the soil column is adequate without rain and locates the error in the fringe-switched wall. The total exchange supports a narrower conclusion.

Comparing `W4b1h_L.json`'s `per_layer` integrals with the resolved `per_layer` integrals in `W4b1g_review.json`, using the same below-top layers 0–14:

| C1-off phase and model | Net error, L | Sum of absolute layer errors, L |
|---|---:|---:|
| Filling, K1 | −9.437 | 9.613 |
| Filling, replay | −0.594 | **14.812** |
| Drain-down, K1 | +3.026 | 3.952 |
| Drain-down, replay | +0.148 | **4.051** |

During filling, layers 12–14 carry **10.847 L** in the replay against **3.967 L** resolved. The replay underestimates lower-layer losses and overestimates upper-layer losses. Its aggregate improves while this depth-resolved discrepancy increases.

The archived moving fringe masks tell the same story, with the qualification that the harness uses interval-start masks and the reference uses frame/trapezoid masks:

- Resolved above-fringe, below-top filling exchange: **+2.320 L**; replay **+13.939 L**.
- Resolved fringe/wet exchange: **+72.449 L**; replay **+60.236 L**.

Thus the replay's 13.9 L above-fringe loss is not a measured 13.9 L omission in K1. It replaces a physically excluded route, but greatly exceeds the reference on that route. The fixed-layer comparison avoids the moving-mask ambiguity and still shows cancellation.

**Keep the registered calls:** C1-off remains “nothing to locate”; C1-on remains “mixed.” These new diagnostics are not retrospective gates. The useful physical finding is that the resolved unsaturated fill can wet adjacent soil above the assumed fringe, so a permanently one-way seepage condition can exclude a real pathway. Its required magnitude, the adequacy of the horizontal soil response, and a predictive wall-pressure closure remain unsettled.

For C1-on, missing vertical redistribution is a plausible and well-supported mechanism: imposing the resolved wall does not remove the combined filling/full error, and the resolved near-wall soil receives vertical supply. This does not uniquely exclude errors in initialization, horizontal profile, far-boundary representation, or temporal forcing. A replay using resolved fill pressures is also an imposed-history diagnostic, not a deployable way to predict those pressures.

**Action:** include fixed-layer or grouped-depth discrepancies beside the total before freezing a candidate. Do not select a more complex contact on the strength of the rainless aggregate alone.

## 2. M26 fixes full capacity; it does not establish the transient storage–level relation

**Priority: medium, particularly for shorter storms, different antecedent moisture, and repeated events.** The predicted M26 correction is convincing. But “complete footprint accounting” needs a state-dependent qualification.

`m26_drain` subtracts C_top from S_drain, and `chain` implements the subtraction by reducing the effective porosity uniformly over the vessel's entire depth. The host's open top cells retain their own independent wetting dynamics. At a given set of vessel heads, the capacity removed from the old linear vessel law is

`C_top × V_network / (S_drain − C_top)`.

That quantity need not equal the host top cells' actual storage increase at that time. Reading the existing D_m26_L4 states gives:

| Archived time, d | Network water, L | Top-cell storage increase, L | Reduction in vessel storage at the same heads, L |
|---|---:|---:|---:|
| 0.050344 | 8.976 | 9.625 | 0.431 |
| 0.100688 | 98.004 | 9.625 | 4.708 |
| 0.129766 | 158.169 | 9.625 | 7.597 |
| 0.200500 | 198.781 | 9.625 | 9.548 |
| 0.900000 | 187.887 | 9.508 | 9.025 |

The top cells are already saturated while the vessel is still filling. The capacity compensation is therefore exact at full storage, not throughout this trajectory. This comparison is against the original vessel's storage law at the same heads; it is **not** an independent resolved-storage error or a failure of conservation. M26 also changes hydraulic response: at a uniform 100 L filling state, its reduced effective porosity raises the depth by about **14.9 mm** compared with the previous capacity law.

The registration explicitly excluded a transient correction, so none of this overturns its successful prediction. It does mean that deducting a scalar C_top is not yet a general storage contract for partially filled, drying, or repeatedly wetted systems. The contour is useful prospective confirmation of the rule, but its top cells also saturate; it does not resolve that particular limitation.

**Action:** retain M26, and include actual top storage, vessel head/volume, and resolved fill storage in the existing proposed early-storm archive diagnostic. Do not assume its remaining error can only be capture timing or contact physics. Do not change effective porosity again merely to improve a hydrograph fit.

## 3. The interface diagnosis is useful, but the table is not yet a disjoint flux budget

**Priority: medium.** The missing/incorrect pathways are real. There are two accounting qualifications before using their magnitudes to design a replacement contact.

**The depth bands already include the trench end.** `cv_meter` builds `bands` from all four walls. `matched_table` then reports `fb['ends']` again in a separate row. An independent integration of the dense reference's velocity fields gives the following storm decomposition:

| Resolved face group, L | Side walls only | End faces | Reported combined band |
|---|---:|---:|---:|
| Layers 6–14 | −15.716 | +2.875 | −12.841 |
| Layers 0–5 | +16.067 | +2.911 | +18.977 |
| Below-top total | +0.350 | +5.786 | +6.136 |

The separate +5.79 L end row is therefore a subset of the preceding two rows. Either label it as such or make the bands side-only when displaying the end separately. The represented contact also has its own bed/perimeter geometry, so this table is a pathway inventory, not proof of an exactly matched contact surface.

**Use the same control-volume boundary for each intake comparison.** Correcting the erroneous spill subtraction is justified: spill is a host-to-host move within RT. The original failed reading was properly retained. However, `captured − return` crosses the network boundary, whereas resolved FT `top_in` crosses the surface. For M26 the like-position comparisons are approximately:

- Surface to footprint: **293.49 versus 140.63 L**.
- Transfer below the top layer / into the network: **284.33 versus 191.73 L**.

The corrected historical +151.26 L prediction can remain as the registered/deviated reading. It should not be interpreted as a pure capture-law error or a matched surface-flux discrepancy. Top-layer storage and lateral exchange intervene between those boundaries. The represented surface value is reconstructed from RT's balance, not an independently printed overland-face measurement.

**Action:** make the next budget additive, with one owner for every face, top-cell storage, capture, return, and any auxiliary vertical supply. The measured sign problem survives these corrections; they change what a replacement should reproduce.

## 4. Qualify the closure and precision claims

Record §2 says “Every control volume closes within A2's 5 %.” The archived recession `FT_rows0-18` has closure **−0.385 L** on gross intake **2.425 L**, or **15.9 %**, and its `validated` field is false. The registered G-I2 gates only the whole FT and FB volumes, which do pass. Preserve that PASS; narrow the prose to the actually gated volumes. This does not undermine the large storm circulation finding.

Stage L still uses the **whole-fill** U values from C1's original meter, although W now covers only layers 0–14. They are not uncertainty bounds for individual layers or masks. As a diagnostic, applying the new CV meter to those below-top volumes gives closure magnitudes of **3.529 / 0.158 / 0.011 L** for C1-on filling/full/drain-down and **1.448 / 1.823 L** for C1-off filling/drain-down. These closure residuals are also not rigorous flux-error bounds. In particular, a net replay discrepancy of 0.15–0.59 L is not evidence of sub-litre physical accuracy.

Keep the old registered tolerances for this package. For the next registration, specify matched-volume closure and a useful absolute scale, and separately assess the depth/pathway quantities being used to select the model. Do not infer their accuracy merely from a 5 % test against several cubic metres of gross circulation.

## 5. The early deficit is robust enough to prioritize, but end agreement is not hydrograph validation

The reported gap reductions and their reference comparison reproduce directly from the coupled/control NPZs and the dense reference's cumulative lane series. At 0.129 d, L4's paired discrepancy is **−31.805 L**. Its components are:

- represented control minus resolved control runoff: **+0.270 L**;
- represented feature minus resolved feature runoff: **+32.074 L**.

This is overwhelmingly a feature-side discrepancy, not a bad control subtraction. The all-lane discrepancy is **−32.385 L**, so moving water between the gap and adjacent lanes does not explain it either.

“Insensitive to the tested chunk refinements” is the appropriate scope of “converged early deficit.” There is no spatial-convergence result here. The storm/recession split remains sensitive: gap reduction at rain-off is **174.176 / 162.817 / 160.569 L**, versus **158.486 L** resolved. The corresponding end reductions agree within 0.161 L partly because differences unwind during recession. A binned hydrograph does not remove the roughly 32 L cumulative error.

The endpoint prediction is nevertheless a real success: M26 was registered from the construction, the finest gap reduction is only 0.944 L above the finite-resolution reference, and the all-lane result is 1.181 L below it. The disclosed C3″ L1 flag is correctly kept separate from its balance gate. I independently confirmed identical coupled/control schedules at all three levels for both geometries.

## Practical next package

1. **Adopt the scoped M23–M26 baseline now.** Use it for end-of-event comparisons on these constructions, with separate limitations for transient timing, contact pathways, and extrapolation to incomplete saturation. Do not turn the endpoint success into a claim about retention across arbitrary storms or antecedent conditions.
2. **Do the archive diagnostic before selecting the contact correction.** Use common times around first intake, 0.05, 0.10, 0.129 and 0.20 d. Show disjoint surface/top/below-top budgets; actual top-cell storage; vessel/fill storage and heads; capture, pending, return and spill; and the separate feature/control runoff discrepancies. Add grouped-depth C1 errors to expose the replay's cancellation. This is one bounded analysis, not another ladder.
3. **Freeze at most one deployable candidate if that diagnosis justifies it.** Missing vertical redistribution and an overly restrictive unsaturated wall remain candidates. A 2-D near-wall model is not yet compelled by the evidence. Any candidate needs a predictive fill-side pressure rule and explicit ownership of soil storage and vertical supply; resolved pressure histories can diagnose it but cannot be its operational input. Develop on C1, freeze the rule and matched meters, then use untouched H1–H5 without tuning to their results.
4. **Confirm once, then broaden.** A successful contact candidate gets one coupled confirmation with endpoint, transient, and pathway readings. V4/V8 and sparse-model development can proceed on the frozen baseline in parallel, but transfer validation should include a case that does not fully wet the top cells or fill the vessel, and eventually a second event without resetting state. Those cases distinguish an effective full-capacity correction from a general storage representation. Sparse/dense comparisons should share forcing, boundaries, horizons and runoff meters before temporal or spatial coarsening is introduced.

This supports choices (a) and (d) with the stated scope, puts (c) before candidate selection, and narrows the evidential basis for (b). It does not justify another unbounded round of contact variants.

## Verification and scope

- Ran `.venv/bin/python -m pytest network/tests/test_w4b1h.py network/tests/test_w4b1g.py -q -o addopts=''`: **38 passed in 58.69 s**.
- Read the registration, deviation, landing, code and stage archives; recomputed layer discrepancies and curve differences; read native pressure/saturation/velocity fields for transient storage, matched C1 volume closure, and the pad side/end partition.
- Checked the finest pad and contour M26 construction against archived barrier fields, initial capacity, sealed storage and source placement.
- No new native ParFlow simulations, target changes, implementation edits, archive rewrites, commits or pushes. This review is the only added file.
