# Critical review: W4b-2w, W4b-2c and W4b-2r (2026-10-14)

Reviewed at `49b842a`. Sources: the review handoff, all three records and registrations, the implementation and tests, and the read-only archives under `/Users/arik/parflow-runs/w4b2{w,c,r}`. The additional calculations below are **review diagnostics**, not replacements for registered readings. No native experiment, implementation change, archive rewrite, commit or push was performed.

**Recommendation: retain WL + M34 as the numerical candidate, retain the overall resolved-comparison failure, and repair the comparison/storage contract before building the proposed contact extension.** The evidence supports a substantial construction mismatch. It does not yet isolate a single remedy. There is a material error in the claimed common free-water functional, and “add a bottom face” needs qualification because the existing contact already counts bottom area.

## 1. What this round establishes

- **W4b-2w:** the supplied-empty corner has a working numerical treatment on the tested windows. Exact-zero trials, three evaluations, undamped residual checks, local books and reproducible re-evaluation are meaningful improvements. The original B failures and subsequent approved amendment remain visible.
- **W4b-2c:** FO continues through the exercised transitions without flags and is insensitive to the tested tighter interface setting. RC does not meet the registered stability threshold. The mean correction's pressure violations are real, and M34 removes them in the tested cases without materially changing the integrated transfers.
- **W4b-2r:** the represented construction does not reproduce the resolved trench on this window. The signed face measurements, bottom-dominated outward exchange and prolonged represented depletion are useful findings. The failures are not rescued by the corrections discussed below.

However, “construction rather than numerics” is too exclusive. FO's interface-setting sensitivity is small, but its host water-budget residual remains about 16 L by rain-off; R1 also has a substantial residual; and neither spatial convergence nor represented chunk convergence was established here. The results identify construction deficiencies **alongside** those unresolved numerical errors.

## 2. HIGH — the supposed common free-water functional uses the wrong represented porosity

`w4b2r.N_F` is `w4b2.v4_capacities(-150)["n_f"] = 0.384999048236227`. The registration calls this the represented channel porosity and uses it for both the resolved free-water meter and the represented “1 mm” threshold.

But the native construction does this:

1. `w4b2.v4_kw` returns `S_eff = S_fo - C_top`.
2. `w4b2c._arm_run` passes that reduced capacity to `run_coupled`.
3. `w4b_ladder.chain` sets `segment.n_f = S_eff / (w D L_total)`.

On the actual FO construction:

| quantity | value |
|---|---:|
| fill drainable porosity used by the resolved meter | 0.3849990482 |
| represented channel porosity after M26 subtraction | **0.3166698204** |
| represented/reference coefficient ratio | **0.8225210473** |
| network capacity | 94.011353 L |

This is not a small tolerance issue. The registration's F1 description and the assertion that the two sides use the same `V = n_f w L d` functional are false. The existing tests assert the registered constant; they do not compare it with an instantiated production channel.

The registered V-versus-F numbers are still correctly computed as volumes. What fails is their interpretation as a comparison of the same depth functional. For illustration, converting the resolved depth to the **actual represented** volume coefficient gives:

| time | represented V | resolved F as registered | resolved depth expressed with actual represented coefficient |
|---|---:|---:|---:|
| 0.208320 d | 51.079 L | 50.909 L | 41.874 L |
| rain-off, 0.249984 d | 54.182 L | 62.751 L | **51.614 L** |
| end recession, 0.374982 d | 7.529 L | 0.02476 L | 0.02036 L |

At rain-off the represented water **depth** is about 5% greater in the aggregate, although its stored volume is 14% lower. A same-coefficient comparison would fall inside the existing 10% band there; conversely, the apparent agreement at 0.208320 d disappears. These are diagnostic reinterpretations, not retrospective gate changes.

The represented event threshold is also 1.216 mm of its actual depth, not 1 mm. Re-reading the archive at the actual 1 mm threshold moves its first onset from 0.118048 to **0.114576 d**, and row 0 from 0.124992 to 0.121520 d. The end-recession row classifications remain unchanged, so the depletion mismatch survives.

**Required repair:** register separate quantities for (a) geometric water depth/head, (b) physical incremental fill water, and (c) represented network plus associated host inventories. Read the represented coefficient from the constructed model and assert it against the comparison metadata. Keep physical fill porosity for physical fill storage; do not silently replace it with the reduced coefficient and continue calling the result physical free water. Publish corrected interpretations beside the original registration.

## 3. HIGH — bottom area is already present; a new bottom path must replace its lumped contribution

The record is right that the represented host receives no source below the fill. It is not right to infer that the exchange calculation currently contains only side-wall area.

In `Coupler.__init__`, the channel's equivalent radius is

`r_eq = (2 D + w) / (2 pi)`.

Its radial contact therefore has perimeter `2 D + w`. The wet fraction in `contacts` is

`[2 min(d - h_ae, D) + w] / (2 D + w)`.

The `w` is the bottom contribution. At zero-depth WL, the contact already includes the whole bottom plus the fringe's side area. What is missing is **a distinct bottom pressure, gravity contribution, soil response and placement below the footprint**. The current lumped calculation places their combined exchange into the side band.

Consequently, simply appending a bottom model to the existing contact would count bottom area twice. Likewise, the existing full perimeter includes the top part of the side walls geometrically, while its pressure sampling and placement exclude the open top layer. Adding that layer is also a repartitioning problem.

**Required specification before implementation:** identify each physical face once, with its area, normal, gravity term, near/far pressure, host recipient and storage ownership. A bottom path needs the vertical face law and the soil below the footprint; it cannot inherit the lateral band's averaged far pressure. Separate top-layer side exchange must also account for the open M26 cells, whose existing lateral flow and drainage already supply the network. An additional sink must not withdraw the same water a second time.

This supports contact **decomposition**, but does not establish that adding conductance is the remedy. The 64–67% resolved bottom share is a strong reason to separate the paths, not a calibrated fraction to impose.

## 4. HIGH — close the common budget before attributing the soil deficit or changing the outlet

The post-hoc net/gross/intake reframing is useful and appropriately labelled. Keep all three measurements. Gross outward transfer is not itself net recharge: soil water can enter the trench and later return elsewhere, contributing to gross exchange without adding water to the domain.

There are two important boundary differences:

- `Q_outlet` is an **external loss** in the represented coupler ledger. It is not returned to the host toe row.
- Resolved `y_18` is an **internal transfer** into row 19. That row stores water, exchanges with soil and connects to surface runoff. It holds 6.02 L at rain-off and its cumulative outward exchange is 12.12 L then.

The comparison at face 18|19 is a useful comparison of upstream export, but the statement “the outfall passes 65% more” does not isolate the outfall law's error. The two sides have different upstream histories and different downstream states/terminal constructions. Nor can that internal flux be added to resolved domain outflow.

The archived fields already permit a nearly direct domain-budget reconciliation. At rain-off, the following inventory table makes the issue clearer. Resolved edge outflow is the rounded `overlandsum` reported in the post-hoc archive; represented residual includes specific storage.

| domain-budget term at rain-off | represented | R1 | R3 |
|---|---:|---:|---:|
| soil storage gain under each construction's reported mask | 1279.787 L | 1326.620 L | 1317.533 L |
| network / resolved fill rows 0–18 | 54.182 L | 97.607 L | 97.452 L |
| represented open top-cell gain | 20.285 L | included in fill | included in fill |
| represented sealed-cell gain | 0.124 L | included in fill | included in fill |
| resolved toe-fill gain | included in host soil | 6.016 L | 6.016 L |
| pond | 11.615 L | 1.421 L | 1.418 L |
| undelivered pending water | **9.916 L** | — | — |
| total external outflow | **140.069 L** | **82.430 L** | **79.200 L** |
| residual, rain minus accounted water | −16.075 L | −14.190 L | −1.715 L |

The represented outflow is `Q_outlet + edge runoff`. The resolved outflow here is the domain edge, with negligible seepage. Including the small sealed-cell gain closes the represented partition against its ledger; omitting it leaves 0.124 L. These masks still represent different materials and the footprint offset remains, so this is a budget reconciliation, not a claim of matched local soil volumes.

Against R3, the soil deficit at rain-off is **37.75 L**, not R1's 46.83 L. Its external-outflow excess is about **60.87 L**, offset by differences in the other inventories and residuals. The host residual cannot be dismissed because it happened to resemble R1's residual: after tightening the reference, their residual difference is about **14.36 L**.

Also, resolved **top-face** intake stops at rain-off; total intake does not. Its lateral inflow continues by approximately 6.18 L through the recession. The represented additional 20.14 L of supply is evidence of a different transient, but is not by itself a causal explanation of all the depletion delay.

**Next meters:** retain signed net exchange, gross outward exchange, gross inward exchange, top intake, total intake, total external outflow, inventories and residuals on explicitly drawn control volumes. Derive the represented fill-system intake from the host top-cell boundary balance as well as network delivery; `I` crosses an internal delayed-transfer boundary in that system.

Before changing the outlet, compare its response under prescribed, matched upstream and downstream head histories, including the terrain-following face datum. Separate a law/terminal-boundary error from different forcing and storage. Do not tune its coefficient to the cumulative 65% discrepancy.

## 5. The free-water meter is useful, but its hydrostatic premise is only partly supported

The bottom-pressure functional is a reasonable **registered diagnostic**, particularly once a connected saturated zone exists. It is not an independently verified physical decomposition of the transient fill.

I read the raw R1 and R3 pressure fields and formed `H_k = p_k + z_k` within each fill column:

- At 0.083328 d, R1's head spread over the five fill layers is **166–194 mm**; no fill cell is saturated.
- Near first onset, 0.156240 d, that spread is **112–143 mm**; again no cell centre is saturated. The inferred small positive free-water depth is an extrapolation into the bottom half-cell.
- At rain-off, the saturated portion is much closer to hydrostatic: departure from the bottom-inferred head is at most **0.300 mm** in cells with saturation above 0.999. Interpolating the actual pressure-zero crossing gives aggregate F = **62.893 L**, versus 62.751 L from the bottom extrapolation. R3 gives a similar difference, about 0.141 L.

Thus the saturated storm-end diagnostic looks robust to this particular reconstruction. The very early onset and near-empty recession diagnostic are less secure. High **saturated** conductivity alone does not justify hydrostatic pressure throughout an unsaturated wetting front. The 1 mm event threshold is also far below the 62.5 mm vertical cell size; it is legitimate as a numerical functional, but its physical interpretation needs a reconstruction/grid check.

`G = W_gain - F` is the remainder of an incremental-storage decomposition. It includes the consequences of that reconstruction, discrete cells and specific storage. Call it **non-free incremental fill storage under this functional**, rather than treating every litre as a directly measured fringe reservoir.

There is nevertheless strong evidence for water held before free-water onset. What is not established is that all 27–49 L is a new inventory missing from the represented **system**. M26 already holds about 20.29 L, reduces the channel coefficient, and creates a pending-water inventory. At rain-off, represented `V + top_gain + pending` is **84.38 L**, against 97.61 L of resolved fill gain; at recession end it is **26.70 L**, against 36.21 L. These are different deficits from G itself and do not imply that adding a constant reservoir would fix them.

A matrix-storage change needs a conserving storage–head relation and a clear replacement for the existing M26 allocation. It is not merely an extra ledger entry. Keep the fully saturated capacity consistent and prevent matrix water from being counted both in a new state and in the existing reduced free-water capacity/top-cell proxy.

## 6. Reference quality and readability

Use R3 as the starting point for a **new** reference qualification. Keep the registered R1 readings unchanged. R1's approximately 14 L global water creation is too large for attributing litre-scale first-wetting differences. Even R3's approximately 0.88 L early residual should be assessed against the early exchange/error allowance, not only the 1.5 m³ event rain.

R3 strongly implicates nonlinear tolerance in the closure problem, but “G-R2 measures tolerance, not integration” overstates the isolation. The runs also have unresolved flux-sampling and time-discretization errors; R2 changes the integration frames and the native stepping together. Right-versus-trapezoid agreement is a sensitivity diagnostic, not a guaranteed quadrature-error bound.

A small next reference check should combine the tighter tolerance with the finer step, and require the relevant state/flux spreads and closure errors to fit a prospective fraction of each comparison tolerance. Tighten further only if that check fails. A later spatial check should preserve the physical trench/footprint and outlet geometry; otherwise it tests a changed object as well as resolution.

Deviation 1(c), making event readability depend on closure throughout the event window, is a defensible conservative interpretation logged before the result. Do not now release T1 from that condition. For the next registration, state-event readability should explicitly cover state sensitivity, reconstruction and event-time bracketing, with a separate conservation qualification. The scientifically useful observation “represented onset appears earlier” can remain diagnostic without promoting T1 to a registered failure or pass.

## 7. M34: worthwhile numerical correction, not yet a shared within-chunk trajectory

M34 is more defensible than forcing the original uniform flux through a wall that cannot support it. Its tests and native pressure monitors establish the specified inequality on the corrected soil march. Retain that result.

However, the cap is constructed from a **counterfactual head march**, then adjusted to match the network's chunk-integrated accepted volume. It is not a simultaneous vessel–soil trajectory. The network still consumes its accepted rate according to its own substeps.

I reconstructed FO retained chunk 30, channel 0, directly from `K_fo/checkpoints/c0031.npz` and its retained iterate. The uncorrected head march reproduces the archived cap exactly:

| diagnostic | value |
|---|---:|
| chunk-start network volume; link/routed inputs | zero; zero |
| prescribed network inflow | 0.02463710757 m³/d |
| archived/reconstructed cap c | 0.3155853891542231 |
| corrected soil exchange rate on the first step | **0.02798294091 m³/d** |
| maximum cumulative soil uptake ahead of scheduled network delivery | **1.348253 mL**, at 117.18 s |
| end-of-chunk volume difference | approximately 9e-18 m³ |

This is not new global water creation: the chunk starts with captured water in `pending`. It does show that passing the step-wise **pressure** check plus the whole-chunk ownership check does not establish agreement with the registered **delivery history**. The soil uses some of that pending water earlier than the network's prescribed delivery does.

Describe this as a conservative, pressure-admissible correction under the registered tests, with residual within-chunk splitting error. If within-chunk physical admissibility becomes a claim, add a prefix inventory/delivery check or explicitly synchronize those histories. This millilitre example is not evidence that M34 causes the tens-of-litres resolved mismatch, and does not justify another broad solver search before the construction work.

## 8. RC, conduct, and one reader defect to fix before two-way exchange

**RC:** the max-iteration change is a real confound. A `tol_p, max_iter=16` arm is a reasonable inexpensive discriminator. If it follows K10's schedule and agrees, that supports iteration-limit/partition sensitivity. It still does not isolate the pending-delivery rule from ordinary time-discretization and evolving capture. For attribution, compare both tolerances on a common imposed schedule, then alter delivery under that same schedule. This is secondary to repairing FO's comparison, but remains necessary before claiming RC stability.

**Gross represented exchange reader:** `w4b2r.rep_at` sums placement over chunks and only then applies `maximum(..., 0)` and `minimum(..., 0)`. That loses temporal reversals. A +1 L then −1 L transfer becomes zero in both gross columns. The current K archive is one-directional, so this does not change its reported gross totals. It becomes wrong precisely when the proposed two-way contact is introduced. Split by direction before temporal aggregation, and use the substep directional records where within-chunk reversals matter. Test with cancellation across chunks and within a chunk.

**Conduct:** I do not see grounds to discard the numerical gains because of the logged deviations. The supply double-count and checkpoint-start corrections are appropriate reader repairs; the stricter checkpoint identities are useful. WL's failed original mock reading remains a miss, and the later approved amended reading is distinct. Post-hoc gross/intake and global-budget analyses can guide new hypotheses, but cannot retrospectively validate them. Battery operation is not a substantive scientific objection absent interruption or corruption.

The porosity mistake above is a new substantive comparison defect. It deserves an explicit correction record, not just a sentence in a future registration. “Tests written first” did not catch it because they encoded the same mistaken constant as the registration.

## 9. Practical next package and decision sequence

**First, an archive-only comparison and accounting repair.** This should precede the proposed production contact change:

1. Correct the represented coefficient metadata and publish separate head, incremental-water and total represented-inventory comparisons. Re-read event thresholds at actual 1 mm depths; retain original registered scores beside the diagnostic corrections.
2. Validate the free-water reconstruction against the archived vertical profiles and identify the subcell uncertainty near onset/depletion.
3. Close both constructions' budgets, including M26 top cells, sealed-cell changes, pending, toe storage/exchange, external outflow and specific storage. State which geometric volumes differ.
4. Fix the gross-direction reader and specify an exclusive face-area/storage map for the candidate contact.

**Then qualify the reference with one bounded numerical cross-check.** Start from R3, halve its step, and apply an error budget tied to the comparison quantities. Before interpreting changes in represented soil recharge, qualify the represented host residual too, preferably on a common schedule. Interface tolerance agreement is not a substitute for that check.

**Then one targeted construction package.** I favor an explicit bottom/side contact decomposition as the next substantial implementation, provided the accounting work above is complete. It addresses the clearest geometric mismatch. It must replace the existing bottom/top-side contributions rather than append area. Use prescribed-state tests first to separate the face law from supply and storage feedback, then the same short FO window with prospectively chosen head, directional-transfer, inventory and timing tolerances.

Booking matrix storage should be specified at the same time so the interface has a coherent state meaning. Whether it is implemented in that package depends on what the corrected accounting shows. If a dynamic fill state is necessary to define the new top contact, one coherent package may contain both; register independent ablations or prescribed-state checks so their effects remain distinguishable. Do not change contact, storage, intake timing and outlet law together in one coupled arm and infer causality from the total improvement.

The outlet diagnostic can initially be an offline, prescribed-head comparison. RC's controlled numerical discriminator can follow once the reference/comparison contract is settled. A complete FO/RC ladder and W5 remain deferred until the repaired short comparison supports proceeding.

## 10. Verification performed for this review

- `network/tests/test_w4b2r.py`: **20 passed**, including the archived represented-reader identities.
- Targeted W4b-2c tests for the cap solver, failed-step replay subdivision, integrated/stability reader and schedule: **4 passed**, 16 deselected.
- Independently reconstructed the production `v4_kw` → `chain` capacity/porosity calculation and re-read the represented event series.
- Read R1/R3 raw pressure and saturation fields at early wetting, near onset, rain-off and recession end; checked hydrostatic-head variation and an alternate pressure-zero reconstruction.
- Reconstructed the chunk-30 radial head march and capped profile from the checkpoint and retained interface data; reproduced c exactly and computed the delivery-prefix difference.
- Reconciled the archived state partitions, pending inventories and external exits at rain-off and recession end, including the small sealed-cell storage change.

The archived full-suite results were inspected, not rerun. No production physics or experiment record was changed; this report is the only repository addition.
