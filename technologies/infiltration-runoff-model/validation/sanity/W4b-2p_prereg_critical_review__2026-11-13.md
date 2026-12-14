**Amend before building.** The archive supports a useful diagnostic, and the central exchange reconstruction reproduces. The registration still has material gaps in timestamp validation, half-boundary accounting, class mapping, decision denominators, and binding.

Amend in this order:

1. Make M46 and the half-boundary books temporally consistent and fully validated.
2. Correct the class identities and complete the dense mapping.
3. Specify decision denominators and limit the decision to accounting evidence.
4. Complete the binding, output inventory, and stage-path tests.
5. Correct the factual and novelty claims.

All numerical results below labelled **review diagnostic** were computed read-only; they are not W4b-2p stage results.

1. **[P1] Z7 does not validate the interior timestamps on which the pathway depends.**

   Z7 requires increasing sample times, correct endpoints, and closing chunk integrals. It does **not** require the interior times to follow the booked substep schedule. Consequently, T1’s promise that “a moved sample time … fails Z7” does not follow from the registered gate. [Prereg:229](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-13-W4b-2p-pathway-prereg.md:229), [Prereg:466](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-13-W4b-2p-pathway-prereg.md:466)

   **Review diagnostic:** in an in-memory copy of C_id chunk 44, I moved interior sample 10 by **8.68 µd**, preserving ordering and endpoints. The registered integral checks still close:

   | Check | Error, m³ |
   |---|---:|
   | Exchange | 3.25e−19 |
   | Links | 3.14e−15 |
   | Outlet | 5.62e−18 |

   This is expected: with uncapped constant exchange, moving an interior timestamp does not change the summed exchange; the residual routing telescopes.

   **Amendment:** require the booked substep spacing, canonical identity, retained-record chunk identity/time/duration, and cross-arm time tolerance explicitly. W4b-2u already checks substep spacing. Also qualify T1: changing an already-capped proposal while leaving it above availability need not change any exchange integral. Such a mutation cannot universally be detected by closure alone. [w4b2u.py:849](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2u.py:849)

2. **[P1] M46’s exchange is supported, but its residual routing should not be presented as the only recoverable routing book.**

   The concern about `E_proposal` is resolved positively. `_fb_iterate` copies the proposal **before** `_correct`; `_correct` changes submodel fluxes without rerunning the network; M43 records the retained network result. Thus the proposal is the rate supplied to that booked solve, including corrected chunks. [coupler.py:1202](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1202), [coupler.py:1332](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1332), [coupler.py:2062](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:2062)

   **Review diagnostics, all six arms:**

   - Capped row-chunks reproduce: **327, 634, 327, 1,264, 1,264, 1,264** for C_id, H, R_h, Q, Q_K, Q_T.
   - Maximum rebuilt exchange error against `accepted × dt`: **1.84e−18 m³** using differences of archived absolute timestamps.
   - Maximum residual-link/outlet errors against chunk books: approximately **7.10e−14 / 6.02e−14 m³**.
   - Every archived clip volume is zero.

   However, residual routing assigns numerical imbalance to links and the outlet by construction. Chunk-end agreement alone cannot establish its substep accuracy.

   There is a better independent check available without a solve. The solver evaluates links and outlet from the accepted step’s end head; with zero clipping and no full segments, those heads are recoverable from M43. [solver.py:149](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/solver.py:149), [solver.py:165](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/solver.py:165)

   **Review diagnostic:** evaluating only the frozen network’s algebraic flow laws at archived end states reproduces all six arms’ link/outlet chunk totals within **3.0e−17 m³**. Maximum within-chunk prefix differences from residual routing are about **7.11e−14 m³** for links and **6.03e−14 m³** for outlet—negligible relative to the floors.

   **Amendment:** preferably use these algebraic fluxes and retain the numerical residual separately. Alternatively, keep residual routing but add this independent prefix check and call it an effective accounting book. Revise §4.10’s claim that substep links/outlet are unavailable except through the identity.

3. **[P1] The half-boundary construction mixes timestamps and can violate the inherited arrival identity.**

   H’s boundary and R_h’s piece-0 host state occur at the quantized half; R_h’s M43 sample occurs at the mathematical half. On parents 74–79 these differ by approximately **0.5 µd**. The registration evaluates R_h’s capture at the latter time but its host books at the former. Bounding only W does not fix this. [Prereg:195](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-13-W4b-2p-pathway-prereg.md:195)

   **Review diagnostic, parent 74:**

   - Registered hybrid-time \(c\): **0.001623731558 m³**.
   - Arrival-source sum using piece-0 host books: **0.001623741990 m³**.
   - Discrepancy: **1.0432e−8 m³**, about **52 times** the inherited \(2e−10\) recomposition tolerance.

   Defining `Sh` from those mixed-time quantities merely moves the discrepancy into an artificial shortfall.

   The W checks themselves reproduce: pressure-derived and meter-derived half ponds agree within **1.09e−19 m³**. But “last step’s average slope × offset” is an **estimate**, not a mathematical bound on subsequent nonlinear evolution.

   Also preserve the distinct intermediate exchange books. **Review diagnostic:** R_h’s network exchange minus host exchange at the half is −7.37e−7 m³ at parent 31 and +6.14e−5 m³ at parent 79. Their agreement is a chunk-end property, correctly acknowledged in §4.10.

   **Amendment:** choose one timestamp convention for all half books, or register explicit clock-correction terms and uncertainty for every affected quantity. Enforce H’s timestamp, piece identities/durations, host-state prefixes, row and total recomposition, and the exchange timing discrepancy. Otherwise mark the affected halves unread. The observed odd-half issue is outside C_S, but still invalidates the promised complete 80-half output and unconditional TI expectation.

4. **[P1] Correct F7 and separate gross class observables from net exchange.**

   The cumulative class formula must be

   \[
   iii_{\rm out,r}=\sum_k(1-sh_{k,r})\,wet\_in_{k,r}
                  +\sum_k hostiii_{\rm out,k,r},
   \]

   with the analogous inward formula. The share varies by chunk; it cannot sit outside the cumulative sum as written in §2.6. `contact_alloc` explicitly allocates **before summing**. [Prereg:214](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-13-W4b-2p-pathway-prereg.md:214), [w4b2q.py:495](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2q.py:495)

   F7’s statement that “the liners carry at most 9.8e−20 m³” is materially incomplete.

   **Review diagnostic, C_id:** cumulative liner **outflow** is approximately **1.74e−18 m³**, but cumulative liner **inflow** is **3.5756e−5 m³ = 0.03576 L**. The quoted negligible magnitude cannot describe both directions.

   The net identity involving κ is correct, subject to the measured contact-transfer closure. It does not justify assigning Ex’s fate to **each** of `iii_in`, `iii_out`, and `iii_net`. A gross inward change can differ independently of net exchange. The same issue affects assigning Out’s fate to `iv_in`.

   The “exchange share not dominant” test is a conservative sufficient check for the **net** decomposition; it is neither the general registered dominance rule nor a validation of either gross component.

   **Amendment:** reconstruct and map each directional observable using its own signed difference and remainder; apply a signal floor before interpretation. Write class (ii)’s inward term explicitly, including `wet_out + G`. Give X_c its full gross-out decomposition rather than only adjacent Ex/Out fate labels.

5. **[P1] The decision’s denominators are ambiguous and its intended interpretation substantially weakens the parent criterion.**

   E5–E8 say “read S boundaries” without defining an observable-specific boundary population. P5’s “31 of 31” reveals the intended exclusion of below-floor storage, whereas the parent evaluated **31 of 49**, which failed. [Prereg:368](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-13-W4b-2p-pathway-prereg.md:368), [Prereg:426](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-13-W4b-2p-pathway-prereg.md:426)

   **Review diagnostic from the frozen parent boundary terms:**

   | Comparison | Observable | Fed | Below floor |
   |---|---|---:|---:|
   | L_HC | V | 31 | 31 |
   | L_HC | Ex | 49 | 13 |
   | L_HC | Out | 14 | 48 |
   | L_QH | V | 29 | 33 |
   | L_QH | Ex | 49 | 13 |
   | L_QH | Out | 15 | 47 |

   Thus all six observable-specific “fed among above-floor values” boundary shares are **100%**, already determined by the parent data. The outlet clause can pass while 48/62 boundaries show no detectable outlet difference.

   **Review diagnostic using the proposed interior rule:** L_HC has V fed in **28/28** readable chunks, Ex **46/46**, and Out **12/12**; respectively 31, 13, and 47 of the 59 chunks are below floor.

   These conditional descriptions are legitimate if named accurately. They do not establish that timing generally reaches every observable, and “not eligible” does not establish a phase “where the timing does not reach.” Opposed storage can result from increased losses.

   **Amendment:** register every denominator explicitly, report coverage against the full population, and use a common population or explicit phase-specific questions. Keep signed magnitudes/shares beside signs. Rename the result to something like **“accounting support for a timing hypothesis.”** A separately justified intervention registration may follow, but the archive does not establish its efficacy. §6.5’s caveat is helpful; the eligibility wording and §6.4’s interpretation remain stronger than the evidence.

6. **[P1] The dense mapping’s stated domain does not cover its required counts.**

   §4.7 describes dense exceedances as row items. W4b-2u’s dense reader includes V totals, depth means, and parent endpoints. [Prereg:315](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-13-W4b-2p-pathway-prereg.md:315), [w4b2u.py:940](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2u.py:940)

   **Review diagnostic through the actual comparison reader:**

   | Dense exceedances | S_HC | S_QH |
   |---|---:|---:|
   | V_F rows | 32,264 | 26,187 |
   | Depth rows | 33,659 | 28,132 |
   | V_F totals | 1,845 | 1,389 |
   | Depth means | 1,890 | 1,467 |
   | **Total** | **69,658** | **57,175** |
   | Included parent-endpoint items | 1,769 | 1,462 |

   Both summaries reproduce exactly. But the description “69,658 … inside the chunks” is false: these populations include parent endpoints.

   **Amendment:** explicitly map totals and means, preserve endpoint keys, and distinguish the **3,120 parent-interior sample locations per comparison** from the complete dense exceedance population. Compare volume differences in m³ and depth differences through the registered conversion; `_compare`’s dense values are differences, not per-arm V arrays.

7. **[P1] Cold discovery fixes the cache defect, but the binding contract still needs generated-record and external-input rules.**

   **Review diagnostic:** a fresh configuration read opens **105 archive files, 103 absent from historical G2**, reproducing the parent defect. Installing the hook before imports/configuration is the correct repair. [Prereg:129](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-13-W4b-2p-pathway-prereg.md:129)

   Three gaps remain:

   - “Files outside the root … are not inputs” is too broad. Source/configuration files or scientific data outside that root must be bound or rejected. A timezone file can be explicitly exempted.
   - Fresh W4b-2p predecessor records do not exist during B discovery, yet later stages refuse every archive read absent from B’s inventory. B also cannot include its own completed hash in that inventory.
   - Recording a predecessor’s current hash does not establish consistency with hashes consumed by earlier stages. S must compare the Z/G/B digests recorded in L against the records S consumes.

   **Amendment:** distinguish immutable external inputs from declared generated predecessor paths; specify cross-record digest consistency. Test actual open mechanisms used by the readers, not just a fixture’s `builtins.open`, and reject symlink ancestors as well as symlink leaf files.

   All **six F12 hashes reproduce**. F12 nevertheless omits W4b-2l B2/G2 and the historical conduct/binding artifacts needed to substantiate the carried attempt. Freeze those if consumed, and bind the parent documents and untracked landed review explicitly. Preserve “bound at G only” for inputs lacking historical hashes; do not describe those as historically verified.

8. **[P2] The supply formulas are correct for this archive, with applicability conditions that should be explicit.**

   **Review diagnostics:** retained `inflow × dt` equals checkpoint pending within **5.43e−20 m³** on every arm. All arms have zero spill/return, no full-network flags, scale index zero, no drain-cap binding, and no new feedback halvings. Their feedback uses `on_limit="flag"` and no `hold_rate` setting.

   Therefore §2.3’s Del/Cap/Pend interpolation is valid here: capture and delivery are uniform booked rates. It is an ownership convention, not a measurement of parcel transit or pond depletion.

   Under `hold_carry`, next pending can contain undelivered old pending as well as new capture, so `Pend(k+1)` is no longer necessarily this chunk’s capture. Additional supply and changed drain/source paths likewise require different formulas. [coupler.py:1991](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1991), [coupler.py:2082](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:2082)

   **Amendment:** bind and assert these configuration conditions. Preserve Z5’s exclusion of spill/return; do not add spill as a network loss or return as a network gain.

   F4 reproduces strongly: C_id first delivers in chunk 14, and the cap binds on **all 12,920 row-substeps** in chunks 14–30. But “supply-limited” generally means limited by **starting storage plus prescribed inflow**; it does not mean exclusively newly arriving water, and the cap excludes same-step routed inflow.

9. **[P2] Several label and population definitions need precise completion.**

   The declared sets reproduce: **S=62, C_S=59, FW=18 boundaries and 18 chunks**, with the stated partition of all 80 parents. Including FW chunk 13 is defensible for a comparison: H already has an exchange signal while C delivers nothing. It must not be described as C’s delivery regime.

   Required clarifications:

   - In §4.2, \(D_r=\Delta Del_r+l_r\). In §4.5 and §4.7, delivery and routing are separate terms. Use different names so an implementation cannot add routing twice.
   - Define treatment of above-floor observables with **near-zero**, rather than exactly zero, supply. A tiny signed D currently supports a large “fed” response.
   - Define the chunk states besides “fed”: opposed, mixed, below floor, and undefined; specify whether undefined samples enter its denominator. One above-floor sample currently makes an entire chunk readable.
   - Distinguish parent-interior from fine-chunk-interior samples: n=20 is an H boundary; n=10/20/30 are Q boundaries. Register Q_K’s \(n\mapsto2n\) alignment and a precise common-interval definition for regime-mismatch counts.
   - Add routing to row window recomposition; register both storage and arrival-source checks, and distinguish cumulative trajectories from increments since window entry.

   Evidence: [Prereg:267](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-13-W4b-2p-pathway-prereg.md:267), [Prereg:294](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-13-W4b-2p-pathway-prereg.md:294), [Prereg:345](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-13-W4b-2p-pathway-prereg.md:345).

   The cap/law split is algebraically valid, but its membership changes between arms and it is cumulative. Prefer **“difference carried by capped/uncapped substeps”** over causal language about supply versus contact law. The uncapped rate is the frozen chunk proposal, not an instantaneous substep contact-law evaluation.

10. **[P2] P’s algebra is correct; the host-path and “unavailable” descriptions need correction.**

   F6 reproduces: C_id’s \(P-(V+Pend+W)\) is **20.3085, 20.3307, 20.3531, 20.3799 L** at the four named boundaries. Under the initial-state and applicability conditions,

   \[
   \Delta P_r=c_r+l_r+e_r+o_r+\Delta\tau_r
   \]

   is correct. “No u term” means **explicit algebraic cancellation**, not absence of timing sensitivity: c, exchange, outlet, routing, and soil storage can all respond to cadence. [w4b2a.py:142](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2a.py:142)

   Comparing reconstructed P/classes against frozen E is useful regression and mapping validation. It is not independent physical validation: E was produced from these same definitions and books. **Review diagnostic:** using the correct chunkwise allocation, P, ii/iii/iv directional values and X_c reproduce E exactly on all six arms.

   F5’s sump identity and meter closures also reproduce: maximum pond-prefix error **2.17e−19 m³**, source/capture error **6.51e−19 m³**, and step pond-balance error **1.16e−20 m³**. However, `dS_R`/`dSs_R` cover the top **and sealed region**, not solely the sump top cell. [w4b2q.py:361](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2q.py:361)

   Finally, §4.10 overstates unavailability:

   - L_QH has common host states at H’s fine boundaries.
   - F5 itself identifies additional common H/C host-step ends; I reproduced the ten listed parents and their 15–19 earlier coincidences.
   - The outlet’s row allocation is known: row 18, zero elsewhere.
   - Substep network fluxes are recoverable under the conditions in finding 2.

   **Amendment:** describe unavailable **generic common dense host states**, while retaining the available exceptions. Specify host-path chunks by parent indices on every refined arm.

11. **[P2] F10 and several novelty labels are too strong.**

   F10 says no exchange regime except C_id’s was read, but F3 reports capped row-chunk counts for **all six arms**. That is already regime information. Narrow the claim to the specific *cross-arm regime decomposition/label* that was not inspected. [Prereg:73](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-13-W4b-2p-pathway-prereg.md:73), [Prereg:111](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-13-W4b-2p-pathway-prereg.md:111)

   There is no archived scratch transcript, so I cannot independently certify what was displayed or inspected. The parent already documents that its readers computed comparisons internally despite an earlier “no comparison computed” statement. Distinguish **computed**, **displayed**, and **inspected**.

   Update §7:

   - P6’s boundary Ex fate, P7’s boundary outlet share, and P8’s boundary observable shares are informed/reproductions from the available parent terms—not wholly new.
   - P11’s existential opposed-window prediction is already established by the named parent boundaries, which are included in its population.
   - P1/P14 duplicate the already-read M46 closure expectation.
   - P10 does not follow solely from P1–P9: E1 additionally requires complete mapping/output content.
   - Replace broad “Z” dependencies with the actual gates required by each clause.

   Preserve legitimately new interior and cross-arm regime readings, while identifying this review’s diagnostics as additional information available before amendments.

12. **[P2] §8.1 addresses the parent defects, but the test plan does not yet honestly guarantee their repair.**

   The proposed cold hook, missing-hash rejection, repeated frozen-hash checks, operative half conditions, content inventory, and explicit timing records directly address the parent defects.

   The remaining testing problem is explicit: §8.1 permits a substituted OBS reader if its schema matches TI. Schema agreement plus a successful real-archive test does **not** test failure propagation through the real reader. The inherited rule required complete paths with no mocked reader/classifier. [Prereg:456](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-13-W4b-2p-pathway-prereg.md:456), [Parent prereg:516](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-13-W4b-2l-localization-prereg.md:516)

   **Amendment:** identify unit, schema-contract, and real-reader integration tests separately; explicitly amend any inherited coverage promise being relaxed. Add real-reader failure propagation, plus the cases exposed here:

   - Interior timestamp displacement with unchanged chunk closure.
   - Changed but still-capped proposal.
   - Variable contact shares and nonzero inward liners.
   - Gross/net sign disagreement.
   - Odd-half mixed-time arrival failure.
   - Dense totals, means, and endpoint keys.
   - Different denominator interpretations and undefined chunk samples.
   - Generated-predecessor admission and cross-record digest disagreement.

   TI’s “Z0–Z10 pass” must not encourage loosening gates to preserve an anticipated result.

13. **[P2] Complete the output/state contract; otherwise “not read” and “incomplete” remain implementation-dependent.**

   The inventory omits or underspecifies inherited/new obligations: unlabelled L_KQ/L_TQ books, S interval increments and flat shares, capture-split outputs, per-arm cap/law books and mismatch counts, prediction scores, and P’s proposed pathway-table fate. P is listed in §6.3’s fate table but has no fate definition in §4.2. [Prereg:393](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-13-W4b-2p-pathway-prereg.md:393), [Prereg:505](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-13-W4b-2p-pathway-prereg.md:505)

   E1 should explicitly require operative pairwise/recomposition gates, including Z6 and Z3c. Merely requiring every gate record with a tolerance is insufficient.

   The precedence “known failure before unread clause” is reasonable for a conjunction, provided all unread clauses remain reported. But specify that:

   - Missing/corrupt required evidence gives **incomplete**.
   - Valid evidence with insufficient signal/coverage gives **not read**.
   - A valid, evaluated clause that fails gives **not eligible under this rule**.

   A Z9 failure currently leads to E1/incomplete, despite the family being called “unread”; make that distinction explicit. Do not let named unmapped items automatically satisfy a claim of completed localization.

14. **[P3] Tighten the remaining factual and conduct details.**

   - F1 calls `gap_m3` per-row, but it is a chunk scalar. Archived `exchange_rate` is the **sum** of row `accepted` rates. [coupler.py:1747](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1747)
   - **Review diagnostic:** canonical Q/C matching with literal `≤0.6 µd` gives **3,159**, not 3,148; maximum offset is **0.75 µd**. Register the exact comparison/tolerance convention, including floating-point boundary handling.
   - Apply start/end timestamps and structured attempt records explicitly to **B and preflight refusals**, not only “every stage after B.”
   - Require power/assertion checks to control launch; logging them is not sufficient. Define handling of unknown power and missing caffeinate assertions.
   - Pre/post hashes support an unchanged endpoint closure; they do not prove no transient edit occurred. Preserve the separate no-edit conduct rule.

   These are repairable registration details, not evidence of misconduct.

## Verification performed

I read the W4b-2p registration, parent preregistration and amendments, parent record and landed review, the requested driver/test paths, and the relevant coupler, solver, class, storage, meter, and comparison-reader implementations.

Using only repository-root `.venv/bin/python -B` diagnostics, I:

- Checked all six arms’ retained exchange proposals, caps, M43 reconstruction, inflow/pending agreement, clipping, and applicability fields.
- Checked selected meters, class/P identities, all 80 half-pond reconstructions, timestamp alignment, and the half-74 accounting discrepancy.
- Reproduced S_HC/S_QH exceedance summaries through the real comparison path.
- Evaluated algebraic network fluxes at archived states without advancing a solver.
- Checked boundary/interior fate counts, frozen F12 hashes, and cold configuration reads.
- Tested timestamp corruption only in memory.

HEAD remained `542542c`; tracked diff remained empty. I ran no pytest, build, package stage, ParFlow run, replay, meter, or coupled run. **No file was modified, created, or deleted, and no commit was made.**