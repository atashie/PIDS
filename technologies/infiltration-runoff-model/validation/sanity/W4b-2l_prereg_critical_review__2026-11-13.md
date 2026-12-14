# W4b-2l pre-registration review — the localization of the coupling-led change

**Reviewed:** `docs/plans/2026-11-13-W4b-2l-localization-prereg.md`, at commit `2a3ec45`  
**Date:** 2026-11-13

## Recommendation

**Amend before building. Retain the archive-only design.**

The archive supports the proposed accounting. The principal identities close on all six arms, and the proposed numerical tolerances are adequate. No new coupled run is needed to make this a useful localization package.

The registration nevertheless overstates what its labels and decision establish. A **supply** label does not necessarily identify what carries the **network-storage difference**. The half-boundary contract promises some books that are not directly archived. G requires a nonexistent self-hash of the review supplement, and the OBS reconciliation requires counts that the supplement does not contain. These are specification defects to repair before implementation.

The amendments below preserve the useful decomposition while separating accounting localization, evidence about timing, and a causal claim about a remedy.

## Numbered findings

### 1. [P1] The supply labels are well defined, but they do not establish the claimed storage pathway

The two-thirds rule with sign agreement is a defensible descriptive convention for splitting **D = ΔDel** into u and c. The row extension similarly describes supply plus net routing. It does not establish dominance in **ΔV**, because the exchange and outlet terms are excluded from its denominator and sign test. The registration calls these “supply” labels in §4, but §5 promotes them into the package’s pathway decision. [Prereg:185](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-13-W4b-2l-localization-prereg.md:185)

Two **review diagnostics — algebraic counterexamples**, in litres, expose the distinction:

- Let u = 1, c = 0 and ΔEx + ΔOut = 10. Then D = 1 and ΔV = −9. The registered rule says “timing-led,” although the storage change has the opposite sign and is dominated by losses.
- Let D = 0.21 and ΔV = 0.23, with b_f = 2/9 L. The registered rule says “loss-led,” although the net loss contribution is only 0.02 L and supply accounts for almost all the storage difference.

Thus “loss-led” is not a dominance label under the registered condition. It means only that supply is below the chosen floor while storage is not.

**Amendment:** retain the supply labels as explicitly named supply diagnostics. For a storage-pathway decision, add a separate rule using the signed storage terms

\[
u,\quad c,\quad -\Delta Ex,\quad -\Delta Out
\]

and, for rows, also \(l_r\), with sign agreement against ΔV and a denominator including all participating absolute contributions. Alternatively, keep §5 strictly a **supply-localization** decision and remove claims that it identifies the dominant storage pathway. Rename the present “loss-led” state to describe its actual threshold condition.

Also define zero-denominator behavior. `ΔV / D` is undefined when D = 0, and it is not generally a fraction between zero and one. The exchange/outlet shares are undefined when both changes vanish. Report null with a reason rather than infinity or a manufactured zero. [Prereg:200](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-13-W4b-2l-localization-prereg.md:200)

### 2. [P2] Cumulative dominance and window increments answer different questions

The cumulative decomposition is exact, but its labels are sensitive to elapsed time. A persistent difference in waiting inventory produces an approximately constant u, while a small persistent difference in net arrival accumulates in c. A label can therefore move from timing-led to arrival-led without a change in the local process.

Conversely, a window increment removes a timing offset that was already present at the window’s start. A window can have δu near zero while a large waiting-inventory difference persists throughout it. A non-timing window label consequently does not, by itself, demonstrate a different pathway.

The storm set is arithmetically correct: **review diagnostic:** its membership contains 62 boundaries. Those boundaries lie before rain-off and exclude the stated window boundaries. However:

- Constant rainfall does not mean a steady hydraulic state.
- Excluding window boundaries does not remove their accumulated contributions from later cumulative books.
- The two-thirds count is a descriptive proportion of correlated boundary readings, not independent corroboration.

The windows themselves are sensible: W_32, 62–65, 68–71 and 73–76 cover the requested parent chunks, including the chunk-75 I_Q tail. [Prereg:147](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-13-W4b-2l-localization-prereg.md:147)

**Amendment:** call S the **constant-rain boundary set**. Retain cumulative labels, but report parent-interval increments alongside them on S. For each window, retain the entry and exit inventories, internal boundary trajectory and extrema, as well as the endpoint increment. State explicitly that a difference between cumulative and incremental labels is not automatically a mechanism change. Do not select a timing intervention solely from a cumulative majority that disagrees with the local readings.

### 3. [P2] F2 is correct as a booking rule, but its parcel narrative and the interpretation of shortfall need tightening

The implemented drain request is

\[
q_{\rm req}(c)=P_{\rm start}(c)/dt+\beta\,\hat q(c),
\]

with β = 0 in the ladder. Capacity limits and the drain-policy scale are then applied. The capacity calculation uses the network state supplied to `_host_step`; under the axial law it also includes outward link transport and positive exchange capacity. It is more specific than a generic “segment capacity” cap. [coupler.py:1481](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1481), [w4b_ladder.py:1114](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b_ladder.py:1114)

With no return or spill, the host assigns

\[
{\tt removed}=\max(q_{\rm drain}-q_{\rm rain},0)\,dt\,A,
\]

and readback adds the rainfall consumed directly by the drain. Therefore capture equals \(q_{\rm drain}dtA\). **Rainfall diversion does not break the equality between capture and starting pond volume when the uncapped, unscaled β = 0 drain is used.** It breaks the interpretation that the captured water consists exclusively of the old pond water. [parflow_host.py:1021](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:1021), [coupler.py:1586](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1586)

**Review diagnostic:** every retained chunk on all six arms has `scale_index = 0` and no binding capacity flag. Capture equals starting sump-pond volume to floating-point roundoff on every arm.

The one-chunk transit is also correct: chunk k’s capture becomes the next boundary’s `removed_prev`, and chunk k + 1 supplies it uniformly. This is a discrete ownership and delivery rule, not a measurement of individual parcels’ ages. [coupler.py:2080](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:2080)

The rim `d_s` is not a cap on W or on the initial pond drained. It controls the pond left above the rim **after** the scaled drain request. An uncapped full-pond drain leaves no starting excess for this spill calculation. [coupler.py:1540](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1540)

Two qualifications matter:

- `Cap_h = −Σ deviation_in` is the drain-deviation request/book, including rain diverted into capture. `host.removed` is itself assigned from the prescribed net flux; it is not an independent measurement of pond depletion.
- A binding capacity cap need not create Sh. Both requested removal and captured volume can fall together, leaving `Cap_h − Cap = 0`. Its effect then appears through the waiting and capture trajectories, not automatically through `a_Sh`.

**Amendment:** state the conditional drain identity, including the policy scale. Replace the parcel narrative with the actual booking sequence. Describe Sh as a **removal-to-capture booking discrepancy**, with a numerical zero tolerance; do not identify it with unmet pond-drain demand. Correct §3’s suggestion that a binding cap necessarily enters `a_Sh`.

Z4 need not gate the algebraic decomposition. It should gate the stronger interpretation “W is the next chunk’s capture” and qualify any timing-method inference.

### 4. [P1] The nonzero spill/return fallback has the wrong network accounting

For this archive, the zero-spill/zero-return identities work. Their proposed extension does not.

`return_seg` records network overflow returned to the host. It **leaves** network storage, so its sign in the network balance is negative. The coupler’s `spill` is sump water transferred to another host surface cell; it is not a separate loss from network storage. The proposed `+ Ret − Sp` extension therefore has the wrong ownership and signs. [Prereg:135](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-13-W4b-2l-localization-prereg.md:135), [coupler.py:2068](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:2068), [solver.py:226](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/solver.py:226)

Checking only totals when either is nonzero does not repair this.

**Amendment:** for this narrowly scoped package, make zero spill, zero return and absence of full-network routing an explicit applicability check. Unexpected nonzero values should make the unsupported localization incomplete. Remove the incorrect fallback. A generalization would need the correct overflow sign, host spill accounting and any additional routed-excess books.

### 5. [P2] F3 reproduces on all arms; the tolerances are adequate, but Z0–Z3 need more structural checks

**Review diagnostic — maximum absolute errors, in m³:**

| Arm | Fine-chunk network identity, per row | Capture versus `−deviation_in` | Booked source identity | Host source versus network exchange |
|---|---:|---:|---:|---:|
| C_id | 4.48e−14 | 1.73e−18 | 5.20e−18 | 2.01e−16 |
| H | 2.90e−14 | 8.67e−19 | 1.73e−18 | 1.14e−16 |
| R_h | 4.49e−14 | 3.47e−18 | 3.47e−18 | 1.76e−16 |
| Q | 2.62e−14 | 8.67e−19 | 1.30e−18 | 6.09e−17 |
| Q_K | 2.64e−14 | 8.67e−19 | 1.30e−18 | 3.87e−17 |
| Q_T | 2.62e−14 | 4.34e−19 | 8.67e−19 | 6.92e−17 |

The C_id F3 values reproduce with the corresponding summation order. Different valid summation orders change a few last-bit maxima, without significance.

Additional **review diagnostics**:

- Maximum accumulated rowwise network error at parent boundaries: **1.03e−13 m³**.
- Every checkpoint time equals its own archived boundary time exactly; checkpoint V equals `V_seg`.
- Maximum parent-time discrepancy against C_id: **8.88e−16 d**.
- Maximum cumulative rain discrepancy against C_id: **1.11e−15 m³**.
- Maximum capture-versus-starting-sump-pond total discrepancy: **1.73e−18 m³**.
- Maximum whole-domain pond-prefix discrepancy: **6.51e−19 m³**.
- All six arms have zero spill, zero return and no reported full network.

Thus the 1e−12 m³ rain gate is comfortably safe for this archive despite floating-point chunk times. The proposed network chunk tolerance is about 22 times the largest measured error, including R_h. The cumulative tolerance is ample. There is no reason to loosen either. [Prereg:165](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-13-W4b-2l-localization-prereg.md:165)

The host identity is correct, with the registered zero initial pond:

\[
Cap+W=Rain+X-S-(P-W)-R-Res-Sh.
\]

**Review diagnostic:** its maximum discrepancy over all checked boundaries and arms was approximately **1.02e−15 m³**.

Using `dS + dS_ss` and `resid_ss` is essential. The specific-storage contribution is a real host storage term, not something to count again as residual. [parflow_host.py:731](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:731)

However, several checks are missing:

- Exact expected checkpoint, row and array inventories; finite values; valid shapes; unique ordered identities.
- Initial-state assumptions, including equal initial network storage and zero initial pending and pond.
- Agreement of checkpoint V with `V_seg`, and sump W with both checkpoint pond and the coupled sump-volume series.
- Storage prefixes against checkpoint saturation and pressure, including specific storage.
- Source and runoff prefixes against checkpoint counters.
- Explicit recomposition of the **comparison** and **window** identities after indexing and unit conversion.

Checking that a stored residual equals the expression that produced it is an integrity check, not an independent demonstration of physical accuracy. Similarly, the arrival-source split is an exact balance rearrangement, not an independent measurement of causal sources.

**Amendment:** add these checks, apply cumulative checks at every boundary actually consumed by L, and make rain agreement a clearly identified pairwise subgate. Keep measured ΔRain in the recomposition diagnostic even when it is small enough to omit from the displayed arrival-source split.

### 6. [P1] R_h’s half-boundary waiting book is reconstructible; its complete piecewise network balance is not supplied by the stated archive fields

Let \(\alpha=d_0/\Delta K_p\). With the verified constant coarse drain request, R_h’s half-boundary books can be written explicitly:

\[
\begin{aligned}
Cap_{1/2}&=Cap_p+\alpha\,Pend_{p+1},\\
Del_{1/2}&=Del_p+\alpha\,Pend_p,\\
Pend_{1/2}&=(1-\alpha)Pend_p+\alpha\,Pend_{p+1}.
\end{aligned}
\]

The second part of `Pend` is capture removed during piece 0 but not yet supplied to the network. W comes from piece 0’s output pressure. For totals, `−piece0.deviation_in` supplies the corresponding capture book under this archive’s verified assumptions. It must not be confused with net-negative-top-flux removal alone.

**Review diagnostic:** all 80 aggregated R_h rows equal the sums of their booked pieces for the additive host fields checked. Piece booking and exchange identities close within 1.74e−18 and 8.73e−17 m³ respectively. Piece-0 pond changes agree with the pressure-output pond volumes.

But “Z1–Z3 run … on the piece rows” is not a complete implementable specification. `piece_rows` contain host books, not piecewise network link and outlet integrals. M43 contains network times and volumes, not those cumulative integrals. Proportionally dividing the coarse link/outlet totals would generally be wrong. [Prereg:155](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-13-W4b-2l-localization-prereg.md:155), [Prereg:178](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-13-W4b-2l-localization-prereg.md:178), [coupler.py:2063](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:2063)

The timing mismatch also matters. **Review diagnostic:** six R_h midpoint network samples occur approximately 0.5 µd after the actual piece boundary; the largest computed offset was `5.00000000014e−7 d`. Consequently, a host book at the piece boundary and network V at the nearest sample do not form an exact same-time identity.

**Amendment:**

- Register the formulas above, piece identity validation and the precise half-boundary field inventory.
- Apply Z2 and the applicable host parts of Z3 to pieces; retain Z1 on complete coupled chunks.
- Either limit the half-boundary output to the available waiting, host and network-state diagnostics, or specify a separate read-only reconstruction of link/outlet integrals from M43 and the actual solver flow laws, validated against full-chunk totals. Do not infer the missing terms from the balance being tested.
- Match M43 by canonical parent/local sample identity; record actual times, numerical slack and an alignment-sensitivity estimate. Do not assert exact closure across the 0.5 µd mismatch.

L_QH at H’s 161 boundaries is straightforward and supported. **Review diagnostic:** Q/H boundary times agree within 1.34e−15 d.

Finally, small L_RC at parent boundaries does **not** bound its unobserved host-pond difference at half boundaries. L_HR is a valid comparison in its own right. It is not a verified surrogate for the entire L_HC pathway at those halves. The dense L_RC network-volume comparison can support a narrower network-state approximation.

### 7. [P2] The facts are mostly sound, but F5 misidentifies a book

The fact audit is:

| Fact | Assessment |
|---|---|
| **F1** | Confirmed: chunk/checkpoint counts, M43 counts and required arrays; R_h has piece rows. Distinguish the coupled scalar `pond_sump` volume from the host rows’ per-cell pond-depth list. |
| **F2** | Confirmed as the conditional booking rule, with the qualifications in finding 3. |
| **F3** | Reproduced on C_id and extended to all six arms by this review; see finding 5. |
| **F4** | Correct. Rain is constant before boundary 73. Parents 62 and 68 are K_fo interface-loop halvings, not forcing switches. |
| **F5** | The principal quoted maxima reproduce, but “whole domain’s pond” is wrong for the supplement’s `pond_L`. Its storage diagnostic also excludes specific storage. |
| **F6** | Confirmed, including the distinction between the OBS and dense maxima. |
| **F7** | Correct as rounded **absolute floors**, not as every actual OBS budget. |
| **F8** | Correct as a statement about directly archived integrals and states, with R_h’s piece outputs explicitly available at the halves. Gross overland arrival to sump cells is not separately metered. |

`_diag_values` defines `pond_L` by summing **only sump cells**. Its `storage_L` uses `storage_of(satur)`, without the additional specific-storage term. [w4b2u.py:2569](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2u.py:2569)

**Review diagnostics:**

- H−C maximum sump-pond difference: **5.026605 L**, boundary 70.
- H−C maximum whole-domain pond difference: **5.031904 L**, boundary 70.
- H−C maximum host storage difference using `dS + dS_ss`: **2.824630 L**, boundary 52.

The numerical discrepancy is small, but the distinction is central to `a_O = −Δ(P−W)` and must not be blurred.

**Amendment:** correct F5’s book names and distinguish inherited supplement quantities from the new §2 definitions. Retain the correction to the “forcing switches” wording; the earlier review repeated that error.

### 8. [P2] The floors and depth mapping are usable, but the OBS reconciliation needs an attainable contract

Use exact floors in code:

\[
b_f=(2/9)\ {\rm L},\qquad b_r=(0.1/9)\ {\rm L}.
\]

The printed 0.2222 and 0.01111 L values are rounded descriptions. Actual W4b-2u budgets are `max(0.10 |res|, floor)/9` and can exceed these floors. The localization thresholds are therefore prospective detection conventions, not a reproduction of every OBS significance threshold. [w4b2q.py:594](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2q.py:594)

The depth relationship need not be discovered empirically from six-arm scatter plots. It is explicitly linear:

\[
d_r=V_r/(n_f\,wL).
\]

The common positive coefficient also makes mean depth proportional to total volume. **Review diagnostic:** E’s depth values agree with this relationship to at most 5.69e−14 mm across the six arms. Equal volume/depth pairs must not fail a “strictly increasing function” test merely because the samples contain ties. [w4b2a.py:62](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2a.py:62)

Recomputing complete exceedance lists through W4b-2u’s comparison path is the right approach. **Review diagnostic:** that path reproduces all six supplement exceedance summaries:

| Comparison | OBS exceedances | Dense exceedances |
|---|---:|---:|
| S_HC | 618 | 69,658 |
| S_QH | 496 | 57,175 |
| R_RC | 0 | 0 |
| R_HR | 618 | 69,658 |
| I_Q | 0 | 515 |
| T_Q | 0 | 0 |

However, the supplement does **not** contain exceedance counts by observable. `_exceed_summary` stores counts by part, dense parent ranges, dense row sets and a dense maximum. The requested equality “by part and observable” cannot be checked against it as written. [w4b2u.py:2674](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2u.py:2674)

**Review diagnostic:** the proposed mapping covers 240 of 618 S_HC OBS exceedances—117 V_F and 123 depth—and 194 of 496 S_QH exceedances—95 V_F and 99 depth. It therefore localizes about 39% of the OBS exceedance entries. Volume and depth entries are related descriptions, not independent confirmations.

**Amendment:** verify the common positive depth conversion directly, explicitly map depth mean to the total-volume diagnostic, and retain each OBS item’s actual b beside the localization floor. Compare recomputed lists against the summary fields that actually exist. Publish the newly computed observable counts as new outputs, with complete key inventories and uniqueness checks. Keep unmapped observables prominently identified.

### 9. [P1] G has an impossible self-hash requirement and an incomplete dependency contract

The review stage records E’s hash and six arm-directory digests. It does not record the hash of the completed `W4b2u_review.json` inside that same file. G’s requirement that the supplement hash equal “what the review stage recorded” has no corresponding input. [Prereg:107](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-13-W4b-2l-localization-prereg.md:107), [w4b2u.py:2808](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2u.py:2808)

The reuse of W4b-2u readers also reaches beyond the six coupled directories. `_compare` calls `_twin_side`, which reads inherited frozen budgets, keys and comparator artifacts. Depending on the chosen reader path, meters and their producer records are additional dependencies. Merely hashing a changed input when G starts does not show that it is the reviewed input. [w4b2u.py:2035](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2u.py:2035)

**Review diagnostic:** the current B5, A, I2, N and E producer hashes match the supplement’s recorded hashes. B5 reports `all_pass = true`; the supplement reports complete, all named eligibility flags true and no open audits. This is reassuring evidence, not a replacement for a specified binding rule.

**Amendment:**

- Freeze the completed supplement’s hash independently in the amended registration or B, then verify it in G and downstream stages.
- Freeze the complete expected read-input inventory, including transitive reader dependencies, test files and fixtures. Missing entries must fail.
- Compare inherited inputs against the relevant recorded historical hashes, rather than accepting newly computed hashes as historical verification.
- Require the supplement’s completeness, eligibility and audit state, and reconcile them with the bound producer records.
- Revalidate the applicable bindings and source closure through S; do not rely only on an earlier successful G.

`dir_digest` deliberately skips symlinks. Either reject required symlink inputs or explicitly bind their resolved targets. [w4b2u.py:2534](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2u.py:2534)

### 10. [P1] §5 needs completeness branches and observable-specific checks before it can support the proposed next step

The basic precedence—build, binding, identities, then scientific reading—is sound. The remaining contract is too permissive.

A readable L_HC does not make the package complete if a required window, L_QH qualifier, restart control, fine-boundary output, OBS mapping or inherited event record is unread. Conversely, an unread qualifier need not erase a valid historical L_HC numerical result. Those two states should be represented separately.

The named peaks also need their **observable identities**, not just their boundary numbers:

- H−C peaks at boundaries 44 and 48 concern depth **row 18**. A total-volume label at those times does not establish row 18’s pathway.
- Q−H’s OBS maximum at boundary 60 is **outlet outflow**, outside the proposed storage/depth mapping.
- Its dense storage maximum at boundary **74, row 8** is absent from §5’s peak requirement.

“Arrival-source” terms also need careful wording. `a_S = ΔX − ΔS` is the host-storage balance after subtracting exchange; it does not independently isolate a soil process. X and Ex are the same transfer in the two subsystem books and cancel in the combined balance. Their appearances in different components are not independent causal contributions.

**Amendment:** give S separate fields for the readable L_HC result, package completeness, required qualifications and next-step eligibility. Missing required evidence must prevent a method-directed recommendation. Add explicit states for unread L_QH/control/windows/mapping, no unique storm classification and inadequate signal. Evaluate the named peak rows and outlet book, and include Q−H boundary 74.

A later **candidate** that changes timing is justified if the corrected accounting shows a substantial timing-associated storage pathway and the local, rowwise and control evidence agrees. It is not established as a remedy by a two-thirds supply vote. Preserve the requirements for time ownership, conservative booking, capture known only after the host solve, rollback, convergence and control comparisons. The split of u into pond and transit **inventory differences** can prioritize a candidate; it does not measure waiting times or prove which intervention will work. [Prereg:227](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-13-W4b-2l-localization-prereg.md:227)

### 11. [P2] The predictions are mostly falsifiable, but their novelty and scoring dependencies need explicit treatment

Reading C_id’s identities before registration does not invalidate an uncomputed cross-arm pathway prediction. It does make the C_id portion of P1 a reproduction of known evidence. F5 similarly makes parts of P2 and P8 weak tests. This is disclosed prior information, not evidence of concealed outcome selection.

F5a should nevertheless say “no matched decomposition or label at a boundary was read.” Literally saying no H−C term at a boundary was read conflicts with the disclosed single-book maxima and their locations. [Prereg:85](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-13-W4b-2l-localization-prereg.md:85)

| Prediction | Assessment and required clarification |
|---|---|
| **P1** | Score each gate on each arm, and cap/scale/shortfall separately. An observed gate failure is a miss of the prediction about that gate; dependent scientific clauses are unscored. Define numerical zero for Sh. C_id closures were already known; this review now supplies additional six-arm diagnostics. |
| **P2** | Falsifiable, but largely informed by prior restart-control maxima. Cap and V are also constrained by the previously read delivered, pending, exchange and outlet books. Label it a consistency forecast. |
| **P3** | Clause-scoreable after findings 1 and 10 are resolved. State whether it predicts supply dominance or storage dominance. Require a complete denominator and the minimum readable population. |
| **P4** | Same issue as P3. Boundary 60’s total-storage label does not explain the outlet maximum. Keep any added dense-peak clause visibly amended. |
| **P5** | Literally scoreable, but weak: “below the floor” qualifies as “other than timing-led,” and endpoint increments can erase a persistent timing offset. If intended to predict a different pathway, require a readable above-floor alternative label. |
| **P6** | Falsifiable. Freeze the case inventory and denominator, including treatment of residual-limited cases. Report boundary and window counts separately because they overlap and are not independent. |
| **P7** | Structurally favored by the coarse delivery rule, but not a tautology: arrivals, initial transients, caps and the floor still matter. It is a timing-inventory check, not independent causal confirmation. |
| **P8** | Falsifiable but informed by F5 and strongly suggested by the scheme. Define behavior when u is zero and when S_read is empty or insufficient. |

A **review diagnostic — idealized steady-arrival calculation** explains the weakness of P7 and part of P8. With constant arrival rate J, coarse interval T, and an uncapped equilibrated pond-only drain, R_h holds approximately JT in pond plus JT in transit at the half. H holds approximately JT/2 in each. R_h therefore holds about JT more water on its way, and the pond contribution is about half the timing difference. These are expected consequences of the scheme under those assumptions.

**Amendment:** add a clause/dependency table and an explicit novelty classification. Mark results newly exposed by this review as review diagnostics available before the build. Do not treat later reproduction of those facts as new physical confirmation. Preserve the original predictions and dated amendments rather than silently replacing them.

### 12. [P2] T1–T12 are the right testing approach, but they omit the failures most likely to corrupt this package

The promise to use real-schema synthetic archives through G, Z, L and S directly answers the earlier review’s principal testing criticism. It will do so only if those paths actually read the fixtures and propagate their failures; mocking their central readers or classifiers would reproduce the old weakness. [Prereg:250](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-13-W4b-2l-localization-prereg.md:250)

**Amendment:** extend the registered fixtures to cover:

- Missing, duplicate, reordered and nonfinite checkpoint/row/piece data; wrong initial state, row mapping and units.
- Loss-dominated and sign-reversing storage changes despite timing-led supply; near-floor false “loss-led” cases; cancellation and zero denominators.
- Residual-limited precedence, signed shortfall, binding caps with **zero Sh**, policy scaling, rain diversion and the unsupported spill/return branch.
- Complete 80/160/320 schedules, odd half lengths, canonical M43 identity, extra/missing samples and mixed-time half-boundary handling.
- Window changes that cancel internally, and a persistent timing offset with zero window increment.
- Depth ties, mean mapping, differing OBS/localization thresholds, complete list coverage and count mismatches.
- Missing or failed inherited eligibility, changed meter/comparator input, changed supplement, absent inventory entries and changes after G.
- A valid L_HC with an unread required qualifier, prediction misses versus dependent unscored clauses, and insufficient/empty populations.

Include a failing fixture that reaches the actual S reconciliation path.

B’s two-file test scope is reasonable **if only the new archive reader and its tests change**, as registered, and unchanged imported sources are bound. It is not a substitute for relevant broader suites if shared readers or run-path code are changed. The tests and fixtures must themselves be in B’s source closure.

### 13. [P2] The carry list is partly met; event brackets and several operational details are missing

Against the earlier review §14 and record §11.6:

| Carry requirement | Status |
|---|---|
| Archive-first localization; no schedule or method selected | **Met in scope**, subject to narrowing §5’s inference. |
| Parents 62–64, 68–70, 73–75 and parent 32 separately | **Met.** |
| Rowwise capture, pending, delivery, exchange, routing, storage and outlet books | **Substantially met at parent boundaries**; half-boundary contract needs repair. |
| Requested source, booked source and actual removal distinguished | **Partly met**; clarify request/readback versus independently metered removal. |
| Host storage, pond, sump soil, saturation and residual | **Partly met**; books exist, but define saturation and sump-soil output fields and locations rather than merely saying “reported.” |
| Matched half boundaries | **Partly met**; waiting/host states are available, complete network piece books are not directly archived. |
| Event brackets, named depletions and censoring states | **Missing from the operative output contract and §10.** |
| Original I failure, §8-5/§8-7, B4/B5 provenance | **Met.** |
| Corrected binding and eligibility | **Stated, partly specified**; finding 9 is required. |
| I_Q dry-out limit, Q-only T_Q scope, residual growth, half-only restart control | **Met as qualifications**; require them in S’s machine-readable output. |
| Existing carry rule, physical ceilings and inherited acceptance limits | **Partly met**; make the unchanged M41′ rule and ceilings explicit, and enumerate or bind the inherited qualifiers. |

The omission of events is direct: both predecessor documents explicitly require brackets and censoring states. They can be carried from the existing bound evidence; this needs no new event experiment. [Earlier review:317](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2u_critical_review__2026-11-12.md:317), [Record:398](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2u_coupling_interval__2026-11-12.md:398)

**Amendment:** add the missing event output and explicit field-level carry inventory. Preserve named censoring changes separately from within-budget events. Report signed residual prefixes alongside absolute accumulation or equivalent cancellation diagnostics; a small signed global residual does not bound an observable’s error.

### 14. [P3] Costs are plausible, but G’s work and failure conduct are understated

The “about 1,300 checkpoints” estimate is accurate: **review diagnostic:** the archive contains **1,286** expected checkpoints. The half-boundary pressure/saturation files and inherited comparison dependencies add reads.

G’s six directory digests are substantially more work than those checkpoint reads. **Review diagnostic from the recorded digest inventories:** the six coupled directories contain **173,759 regular files totaling approximately 7.12 GB**. Reusing the complete W4b-2u comparison path adds ancestor-archive reads. “Minutes” may remain plausible, but the estimate should identify the hashing and comparison work separately. [Prereg:271](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-13-W4b-2l-localization-prereg.md:271)

The AC check, corrected caffeinate assertion, source-closure freeze and no-commit interval address the relevant prior conduct problems. Native-run stall monitoring is unnecessary for this archive-only package.

**Amendment:** estimate B, full hashing, numerical reading and comparison reconstruction separately. Require command, start/end time, power/assertion evidence and a structured outcome on success, exceptions and early returns. Refuse pre-existing stage outputs and retain failed attempts under distinct names. Specify a process for a logged deviation that changes the preregistration after B: because the prereg is in the closure, the affected continuation needs a newly bound B attempt rather than silently using the old manifest.

## Verification performed

All new numerical results in this review are **review diagnostics**, not W4b-2l stage outputs or registered prediction scores.

I performed read-only inspection of:

- The reviewed registration at HEAD `2a3ec45f85fc960d475a92afd7b0ee27e92b6f95`.
- The W4b-2u registration, including §8 and §9; the record and its §11 integration; the landed critical review, especially §10–§14.
- The specified coupler, host, ladder, comparison, dense-sampling, budget and depth-conversion code, plus the network balance implementation.
- All six coupled archives and all 1,286 expected checkpoints.
- R_h’s 160 booked piece rows and all 80 piece-0 pressure outputs.
- Retained-iterate capacity and drain-policy flags across all six arms.
- B5 and the review supplement, selected producer-record hashes, eligibility, audit state and stored digest inventories.

Using only the repository’s `.venv/bin/python -B`, with repository import paths supplied in memory, I independently checked the identities and state-prefix reconciliations described above. I also reconstructed all six W4b-2u comparisons through `_compare`, using E’s archived item/eligibility tables and freshly read dense arrays; their complete exceedance summaries reproduce.

I did **not** rerun full directory-digest verification, the full native acceptance/meter audit, any test suite, or any W4b-2l stage. I did not score the proposed pathway-majority predictions.

No file was modified, created or deleted; no commit was made; and no ParFlow process, replay, meter or coupled run was launched.