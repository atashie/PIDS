# W4b-2l critical review — the localization of the coupling-led change

**Reviewed:** the W4b-2l package at commit `7533209`  
**Date:** 2026-11-13

## Recommendation

**Accept with corrections.**

The central numerical result reproduces: **L_HC has 49 read boundaries, all 49 supply timing-led, but only 31 storage-consistent. “Mixed” is the correct registered reading, and “no method-directed step” is correct.** P3 and P5 are honest misses.

Do **not** accept the package’s claims of complete binding, complete amended output coverage, or complete stage-path testing as recorded. Configuration initialization escapes the input registry; several half-boundary checks are calculated without controlling readability; fine-window outputs omit registered information; and the tests substitute the OBS reader and leave important cases at helper level.

These defects are repairable without another physical simulation. Preserve the landed records and correct them through an explicitly identified archive-only follow-up. Do not silently replace the registered populations or rewrite the historical attempt.

All independent calculations and in-memory counterexamples below are **review diagnostics**, not W4b-2l stage outputs.

## Numbered findings

### 1. [P1] G2 binds its listed inputs correctly, but its inventory is incomplete

The reported inventory arithmetic reproduces:

| Binding route | Inputs |
|---|---:|
| Supplement producer inventory | 32 |
| Six arm-directory digests | 14,179 |
| B5 comparator manifest | 277 |
| Supplement, independently frozen | 1 |
| **Total listed in G2** | **14,489** |

**Review diagnostic:** all 14,489 current hashes match B2/G2; the supplement has the registered SHA-256; the supplement’s 54-file producer inventory verifies; and all six complete directory digests reproduce. No listed input or its ancestor path was a symlink. The producer records support the supplement’s eligibility flags and complete decision.

The defect is upstream of that verification. `stage_B` calls `config()` **before** `read_inventory`; `real_config()` initializes the cached W4b-2u comparison context. Z and L likewise initialize configuration outside their read hooks. Subsequent readers reuse those cached values, so their originating files disappear from the observed inventory. [w4b2l.py:71](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2l.py:71), [w4b2l.py:934](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2l.py:934), [w4b2l.py:1032](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2l.py:1032), [w4b2u.py:2034](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2u.py:2034)

**Review diagnostic:** a fresh configuration read opened **105 archive files, 103 absent from G2**. These include `W4b2k_E.json`, `W4b2q_E.json`, `W4b2z_E2.json`, `W4b2z_EK.json`, comparator arrays and ancestor checkpoints.

Of the 103 omitted files:

- **98 currently match historical hashes in B5.**
- Five have no entry in the specified B5/supplement historical inventories: `w4b2n/W4b2n_D_rc_fo.json`, `w4b2n/D_rc_fo/coupled.npz`, its `iterates.json` and `checkpoints/c0019.npz`, and `w4b2w/W4b2w_A_fo.json`.

This is not evidence that the numerical inputs changed. It is evidence that the promised complete inventory and downstream verification were not implemented.

There are additional lineage gaps:

- Z does not reverify the frozen supplement, contrary to §12-9’s “every later stage” requirement.
- L reads Z2, and S reads Z2/L, outside the registry, without recording their hashes.
- G’s comparison `current_hash != B_hash` does not reject a newly inventoried missing input when both values are `None`.
- S’s reconciliation becomes automatically successful once B and G pass; it does not reconcile the scientific decision against all required evidence. [w4b2l.py:986](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2l.py:986), [w4b2l.py:1048](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2l.py:1048), [w4b2l.py:1315](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2l.py:1315)

**Correction:** capture initialization and transitive reads from a cold process, or explicitly inventory the dependencies of cached configuration. Reject missing hashes unconditionally. Reverify the frozen supplement at every required stage, and bind consumed predecessor records with hashes and provenance checks. Publish a corrected inventory and distinguish historical verification from newly bound inputs. The 14,489 count should remain identified as the historical, incomplete inventory.

The §11-2 archive-root restriction is reasonable for excluding the timezone file. It neither causes nor cures this initialization gap. Scientific inputs outside the declared root must be rejected or explicitly bound, rather than silently exempted as library files.

### 2. [P1] The half-boundary formulas reproduce, but their validation does not control the reading

The registered reconstruction agrees with the coupler’s uniform delivery and the host’s fixed-flux restart pieces:

\[
\begin{aligned}
Cap_{1/2}&=Cap_p+\alpha Pend_{p+1},\\
Del_{1/2}&=Del_p+\alpha Pend_p,\\
Pend_{1/2}&=(1-\alpha)Pend_p+\alpha Pend_{p+1},\\
W_{1/2}&=A\sum_{\rm sumps}\max(p_{\rm top},0).
\end{aligned}
\]

Capture includes rain diverted directly into the drain; `host.removed` alone is not the capture or an independent depletion measurement. [coupler.py:1586](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1586), [parflow_host.py:1021](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:1021), [parflow_host.py:1075](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:1075)

**Review diagnostics:**

- All 80 archived half-boundary books reproduce within **3.6e−15 L**.
- Piece-0 removal versus \(\alpha Pend_{p+1}\): maximum **1.735e−18 m³**.
- Canonical M43 sample selection is correct.
- Parents **74–79** have the approximately **+0.5 µd** network-sample offset; the other offsets are roundoff.
- Independently reconstructed half-boundary host-storage and pond prefixes close within **6.7e−16 m³** and **2.8e−20 m³**, respectively.
- All M45 additive fields reconcile with the aggregate rows to roundoff.

However, `half_boundaries()` only checks the coarse identity status and sample counts before computing its result. It does not make Z4, the piece-0 tolerance, finite M43 values, or the allowed time offset conditions of `read=True`. [w4b2l.py:618](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2l.py:618)

**Review diagnostics using copies in memory:** the helper still returned `read=True` with:

- a piece-0 allocation discrepancy of **1e−6 m³**, while the aggregate and piece ledger identities still passed;
- a selected M43 timestamp displaced by **0.001 d**;
- a selected M43 volume containing `NaN`;
- Z4 explicitly false.

The output also carries only X and runoff among the half-boundary host books, rather than the promised host-state diagnostics. The aggregate check omits M45 additive fields such as `dS_sump_soil` and `over_total`. [w4b2l.py:62](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2l.py:62), [w4b2l.py:343](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2l.py:343)

**Correction:** make the registered conditions operative, check all consumed values and canonical timestamps, and include the promised host-state/prefix evidence. Keep these outputs explicitly **states only**: no piecewise network balance can be inferred from unavailable link/outlet integrals.

### 3. [P1] “Complete” overstates the amended output coverage

The parent-boundary windows reproduce, but the implementation constructs every window from parent boundaries only. L_QH’s separate fine series does not repair its window trajectories or extrema, and that fine series omits row and arrival-source terms. [w4b2l.py:589](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2l.py:589)

Under §12-2, L_QH windows should include every common boundary: **3 points for W_32 and 7 for each other window**, rather than the archived 2 and 4.

This changes some reported extrema. For example:

| Review diagnostic: L_QH | Archived parent-only maximum magnitude | Maximum including common fine boundaries |
|---|---:|---:|
| W_A, outlet term | 3.059669 L | **3.085633 L**, H index 125 |
| W_B, outlet term | 3.387847 L | **3.412085 L**, H index 137 |
| W_C, outlet term | 3.553404 L | **3.605180 L**, H index 147 |

Z6 is evaluated for parent comparisons, but window recomposition is not explicitly recorded, and the fine output retains only total `rec_V` without enforcing the full registered recomposition checks.

The completeness implementation is also too shallow. **Review diagnostic:** it still reports complete after removing L_QC, removing one arm’s carried events, marking OBS keys nonunique, failing L_RC’s Z6, or inserting a large fine-boundary recomposition error. These were in-memory changes only. [w4b2l.py:1106](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2l.py:1106)

**Correction:** enumerate required outputs and identities explicitly, validate their contents and coverage, and construct fine-window trajectories/extrema from the complete common-boundary series. Replace S’s effectively tautological successful reconciliation with checks against that inventory. Until then, distinguish **a reproducible L_HC reading** from **completion of the amended package contract**.

### 4. [P1] The tests are useful, but §12-12’s “complete paths, no mocked reader” promise was not fulfilled

The toy coupled archives are a substantial improvement over helper-only testing. They contain real checkpoint/row schemas and real PFB files, and several perturbations genuinely propagate through G, Z, L and S.

Nevertheless:

- `_setup` replaces `OBS_FN` with `obs_fixture`.
- That fixture manufactures exceedance entries; it does not exercise `_part_u` and `_compare`.
- The host-storage calculation is replaced with `S_toy`.
- T14 and the principal T15 classifier cases are helper-only.
- Several other added tests stop at Z or L.
- The real-archive integration test checks **Cid and Rh only**, despite its “every arm” name.
- T18’s budget assertion, `b >= floor or b < floor`, verifies neither the expected budget nor its units. [test_w4b2l.py:162](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2l.py:162), [test_w4b2l.py:251](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2l.py:251), [test_w4b2l.py:602](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2l.py:602), [test_w4b2l.py:681](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2l.py:681), [test_w4b2l.py:776](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2l.py:776)

Missing cases include cold-cache dependency discovery, piece allocation failure, nonfinite or wrongly timed M43 samples, complete fine-window extrema, omitted event-arm inventories, the exact P7 population, and a capture-versus-W failure reaching P1/S.

**Correction:** accurately describe the present coverage and add real reader/stage-path fixtures for these failures. Retain focused unit tests, but do not count them as fulfillment of the explicit end-to-end requirement. The archived **47 + 35 passing tests** are genuine recorded results; they do not establish the stronger coverage claim.

### 5. [P2] The principal books and identities reproduce

I independently reconstructed Pend, W, Cap, Del, Ex, routing, Out and host prefixes from checkpoints, coupled arrays and ledger rows, without using W4b-2l’s book or term constructors.

**Review diagnostic — maximum identity errors, m³:**

| Check | C_id | H |
|---|---:|---:|
| Z1, per-chunk row balance | 4.48e−14 | 2.90e−14 |
| Z1, cumulative row balance | 1.03e−13 | 7.28e−14 |
| Z2, booked-source identity | 5.20e−18 | 1.73e−18 |
| Z3, exchange-source agreement | 2.01e−16 | 1.14e−16 |
| Z3, whole-domain pond prefix | 6.51e−19 | 2.17e−19 |
| Z3′, storage including specific storage | 6.66e−16 | 6.66e−16 |
| Z3′, source/runoff counters | 0 | 0 |

All six arms satisfy the checked identities within the registered tolerances. The checkpoint inventories and initial states reproduce; retained iterates have scale index zero and no binding cap; spill, return and full-network flags are absent. Z4 correctly describes this archive, and Sh is numerically zero at its registered tolerance.

Across the seven parent comparisons, maximum Z6 errors are approximately **6.04e−14 m³** for total storage, **1.08e−14 m³** for arrival-source recomposition, and **3.62e−14 m³** for rows. Independent L_QH fine-boundary recomposition also passes.

**Review diagnostic — L_HC, litres:**

| Boundary | u | c | ΔV | e | o |
|---|---:|---:|---:|---:|---:|
| 14 | 0.604790 | 0.000343 | 0.000000 | −0.605133 | 0 |
| 31 | 1.622689 | 0.022797 | 0.114517 | −1.530969 | 0 |
| 44 | 5.105898 | 0.204588 | 3.352815 | −1.957670 | 0 |
| 48 | 6.278651 | 0.409308 | 3.841936 | −2.846023 | 0 |
| 60 | 8.812061 | 1.299675 | 0.718884 | −3.955280 | −5.437572 |
| 64 | 4.762807 | 1.311063 | −2.616001 | −3.708463 | −4.981409 |
| 70 | 4.987799 | 1.355938 | −2.779092 | −3.570380 | −5.552449 |
| 74 | 9.863112 | 1.453445 | 0.508053 | −3.699972 | −7.108532 |
| 75 | 0.436900 | 1.453445 | −4.035708 | −2.014108 | −3.911945 |
| 80 | 0 | 1.453445 | −1.292845 | 1.165655 | −3.911945 |

These reproduce the record’s table at its displayed precision. All parent term arrays match the independent reconstruction to about **1.1e−13 L**; row terms reproduce exactly under the same array operations.

**Correction:** retain these numerical findings and tolerances. Correct the coverage and enforcement claims identified above; do not loosen tolerances or change the decomposition.

### 6. [P2] The registered labels and main decision are correct; the control wording is too broad

The exact floors, supply labels, storage labels, storage consistency and residual-limited precedence are implemented correctly for the evaluated data. Undefined ratios are represented with null and a reason. [w4b2l.py:443](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2l.py:443)

**Review diagnostics:**

| Comparison | Read boundaries | Timing-led | Timing-led and storage-consistent |
|---|---:|---:|---:|
| L_HC | 49 | 49 | 31 |
| L_HR | 49 | 49 | 31 |
| L_QH | 49 | 49 | 29 |
| L_QC | 49 | 49 | 31 |

L_HC’s storage counts are exactly **31 below the floor, 23 mixed and 8 timing-carried**. The 18 read but inconsistent boundaries are 14–31. Since 33 consistent timing-led boundaries are required, **“mixed” is correct**. A successful peak check cannot override the failed share.

The named peaks reproduce:

- **L_HC, row 18 at 44 and 48:** total and row supply are timing-led and storage-consistent. Row ΔV is **0.234171 L** and **0.219019 L**; its storage label is mixed at both.
- **L_QH, outlet at 60:** ΔOut is **2.849280 L**, with timing-led total supply.
- **L_QH, row 8 at 74:** routing-led and storage-consistent, with ΔV **−0.209062 L**. The total is mixed and inconsistent, with ΔV **−3.318907 L**.

The last point matters: row 8’s consistency is with its **negative routed supply**, not with positive local u. The prospective eligibility code checks opposite-sign peaks only on L_HC totals; it does not implement the broader “no named peak” condition completely. [w4b2l.py:1178](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2l.py:1178)

The control’s six P2 quantities reproduce below 0.0035 L; the largest is ΔEx, **0.003494497 L**. But “every term” is false: L_RC’s arrival-source terms reach **|a_S| = 0.019414244 L** and **|a_Res| = 0.018680926 L**, largely cancelling. [Record:133](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2l_localization__2026-11-13.md:133)

L_KQ and L_TQ correctly remain unlabelled; all **62/62** constant-rain parent increments have both timing and arrival increments below the floor.

**Correction:** retain “mixed” and “no method-directed step”; restrict the 0.0035 L statement to the named control quantities. Implement all registered named-peak eligibility checks before any future candidate recommendation.

### 7. [P2] The OBS mapping reproduces; the claimed routing-led majority does not

Reconstruction through W4b-2u’s actual `_part_u`, `_compare` and `_exceed_summary` paths reproduces all six supplement summaries, including **618/69,658** OBS/dense exceedances for S_HC and **496/57,175** for S_QH.

The mapping itself is correct:

| Review diagnostic | S_HC | S_QH |
|---|---:|---:|
| OBS exceedances | 618 | 496 |
| Mapped | 240 | 194 |
| V_F / depth entries | 117 / 123 | 95 / 99 |
| Storage-consistent mapped entries | 227 | 129 |
| Mapped row entries | 227 | 184 |
| Routing-led row entries | **108** | **6** |

Every mapped key, boundary, original b, difference and label matches; keys are unique. The depth relation reproduces on **960 values**, with maximum error **5.684e−14 mm**.

But the statement “Most mapped row items are routing-led” is wrong. **108/227 is a plurality, not a majority**, for S_HC. For S_QH, routing-led accounts for only **6/184** rows; supply flat accounts for **98/184**. [Record:150](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2l_localization__2026-11-13.md:150)

The JSON also places quantities with different units beside one another without field-specific unit labels: a V_F item can have `b = 0.000222222…` in m³ and `floor = 0.222222…` in L; depth b is in mm. The values are preserved correctly, but should not be compared directly. [w4b2l.py:734](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2l.py:734)

**Correction:** replace the majority claim with the counts above. Describe routing labels with their signs; they do not universally mean additional earlier water arriving downstream. Add explicit units or converted equivalent thresholds. Preserve the prominent unmapped P/interface/X_c groups and the fact that volume and depth entries are related descriptions, not independent confirmations.

### 8. [P2] P7 uses an unregistered denominator; the other observed prediction outcomes survive

P7 registers half boundaries of **parents in S**. The implementation adds `parent + 1 in S`, silently reducing the population from 62 to 58. No amendment registers that restriction. [Prereg:246](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-13-W4b-2l-localization-prereg.md:246), [w4b2l.py:1277](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2l.py:1277)

**Review diagnostic:**

- Implemented population: **45/58**, reproducing the archived hit.
- Registered population: **49/62**, also a hit.
- The excluded parents are **31, 61, 67 and 72**, all above the floor.
- On the registered population, median difference is **1.626286 L**, maximum **9.757867 L**.
- On the implemented population, median is **1.612527 L**, maximum **9.397576 L**.

The clause assessment is:

| Prediction | Assessment |
|---|---|
| P1 | The real archive supports the observed gate successes, but the scorer omits the overall Z4 capture-versus-W clause and some required gate coverage. |
| P2 | Hit for all six registered quantities. |
| P3 | **Miss:** share fails at 31/49; both named peak clauses hit. |
| P4 | Hit: supply share and boundary 60 pass; amended row-8 clause passes. This does not make L_QH’s storage-qualified reading “delivery timing.” |
| P5 | **Miss:** both W_A and W_B endpoint increments remain timing-led. |
| P6 | Boundary clause hits at 20/20; window clause is unscored because no window has readable arrival signal. |
| P7 | Hit, but correct the registered result to **49/62**. |
| P8 | Hit at **49/49**, with no zero-u exclusions. |

P3 and P5 were not rescued by changing their scoring after seeing the result. Their misses are appropriately retained.

The novelty labels are appropriate: P1 reproduction; P2/P7/P8 consistency forecasts; P3–P6 new, with the amendments disclosed. The scorer still needs repair: **review diagnostic**, setting capture-versus-W to a failing value while leaving scale/cap/Sh successful leaves P1 marked hit. [w4b2l.py:1220](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2l.py:1220)

**Correction:** restore P7’s registered population, retain the 45/58 result only as an explicitly narrower diagnostic, and enumerate all prediction clauses and dependencies directly. Keep the P6 window clause visibly unscored.

### 9. [P2] The phase description is supported as accounting, but several phrases exceed or misstate the books

The main phase description is useful:

- During 14–31, **e approximately offsets u**. **Review diagnostic:** \(-e/u\) ranges from approximately **0.9435 to 1.0121**, and ΔV stays below b_f.
- Storage difference grows during filling, reaching approximately **3.92 L at 49**.
- Outlet difference begins at boundary **50**: H’s accumulated outlet first becomes positive there; C’s does so at 51.
- The negative storage differences at **64 and 70** reproduce alongside nearly equal transit inventories.

However, the halving explanation is one booking step too compressed. At boundary 63, C has **9.207 L in transit but only 4.693 L waiting**. The shorter chunk 62 produces the smaller waiting inventory; **chunk 63 captures it**, producing C’s approximately 4.693 L transit inventory at boundary 64. The corresponding sequence is 68 → 69 → 70. Chunk 62 itself did not capture that smaller half-chunk pond. [Record:110](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2l_localization__2026-11-13.md:110)

Other wording needs qualification:

- The two components of u are not approximately equal throughout first wetting. At 14, they are **0.595110 L waiting** and **0.009680 L transit**.
- The outlet contribution does not grow monotonically through the reversals and rain-off.
- P7’s 13 below-threshold cases are not all “before the first capture.” At parent 13’s half, both arms have captured water; their waiting-plus-transit difference is only **0.035832 L**.
- “The exchange takes the timing water” is an accounting description, not parcel tracing or an intervention result. [Record:25](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2l_localization__2026-11-13.md:25), [Record:144](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2l_localization__2026-11-13.md:144)

**Correction:** retain the phase account with the corrected booking sequence, describe the early cases as below threshold, and qualify the approximate equality and growth statements by phase. In §10, say timing is **not established as the registered general storage pathway**; there is nevertheless explicit timing-carried storage evidence at eight constant-rain boundaries.

### 10. [P2] The amendments were substantially implemented, but not all as written

The amendment audit is:

| Amendment | Assessment |
|---|---|
| §12-1 | Supply/storage labels, consistency and null ratios implemented correctly. |
| §12-2 | Parent increments/windows correct; complete common-fine trajectories and extrema missing. |
| §12-3 | Drain interpretation and Sh correct on this archive; withholding and failure propagation incomplete. |
| §12-4 | Z5 and removal of the incorrect spill/return extension implemented. |
| §12-5 | Principal parent/fine-arm identities implemented; full consumed-data validation and window/fine/half coverage incomplete. |
| §12-6 | Half formulas and canonical selection correct; validation and host-state output incomplete. |
| §12-7 | Sump-pond and specific-storage distinctions corrected. |
| §12-8 | Exact floors, depth relation and mapping reproduce; units and uniqueness enforcement need correction. |
| §12-9 | Frozen supplement and listed hashes verify; full dependency discovery/reverification does not. |
| §12-10 | Four fields and actual main decision correct; completeness/reconciliation and all-peak eligibility incomplete. |
| §12-11 | Actual outcomes largely correct; P7 population and P1 clause coverage need correction. |
| §12-12 | Real-schema testing substantially improved, but the explicit complete-path/no-reader-substitution requirement is unmet. |
| §12-13 | Carried event and qualifier content substantially met. |
| §12-14 | Attempt separation and command/power evidence present; explicit start/end records incomplete. |
| §12-15 | Recorded commit/build/stage order follows the amended sequence, including the disclosed deviations. |

**Review diagnostic:** S copies all **80 event entries per arm** exactly from the supplement, retaining brackets, named events and censoring states; its censoring subsets contain 23 entries per arm. Residual prefixes and absolute accumulation, the Q-only tolerance scope, I_Q dry-out limit, restart-control scope, C′ rule/ceilings and named inherited acceptance qualifiers are carried.

**Correction:** replace blanket claims that every amendment is complete with this distinction between reproduced numerical content and missing validation/output obligations. Preserve the carried qualifications in any successor.

### 11. [P2] Attempt 2’s conduct is consistent with the record; the scratch and timing descriptions need precision

The §11-2 correction was appropriately disclosed and followed by a new B attempt and distinct B2/G2/Z2 records. Excluding `/usr/share/zoneinfo/UTC` from the scientific archive inventory is sensible. The original refusal is preserved.

**Review diagnostics:** all 58 B2 source hashes match their contents at `845fe5b`. B2 through S record that same HEAD and driver hash, AC power and caffeinate assertions. The landing commit follows S and changes the record, preregistration header and plan row. This supports the reported clean attempt and no intervening commit. It does not independently prove that no transient edit occurred during B: B hashes the closure after the tests.

The current preregistration differs from B2 because of the subsequent landing annotation. That is expected historical closure evolution, not evidence of an edit during B2.

The §11-1 scratch check was prospectively disclosed and is acceptable as a flags-only integration check, with an important wording correction. `half_boundaries()` computes cross-arm inventory differences, and `_compare` computes differences/exceedances internally. Thus “no comparison term … was computed” is literally false, even if only flags were displayed and no full localization or decision was inspected. There is no archived scratch transcript to independently establish what was displayed. [Prereg:299](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-13-W4b-2l-localization-prereg.md:299), [Record:46](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2l_localization__2026-11-13.md:46)

Finally, successful records contain a provenance timestamp and usually elapsed time, rather than the explicit start and end timestamps promised by §12-14; B’s timing is nested under its test information.

**Correction:** describe scratch conduct as “only flags displayed; no full localization labels or decision evaluated/inspected,” while acknowledging internal reader calculations. Preserve the limitation on independent verification. Record explicit start/end times and pre/post source-closure checks in the corrective attempt.

### 12. [P2] The next package should repair and sharpen the localization, not register a timing remedy

The record establishes an exact, configuration-specific accounting association: most of the **supply difference** over the readable constant-rain boundaries is associated with differing waiting/transit inventories. The restart control is small for the named network quantities. The storage response depends strongly on phase, and arrival-source labels are rearranged host balances.

It does not establish that delivering capture inside its own chunk, or draining within that chunk, will improve the named observables. Nor does it localize the many unmapped pressure/interface exceedances. The two-thirds count is descriptive, with correlated boundaries; it is not independent causal evidence.

**Correction and recommended next package:**

1. Complete an **archive-only correction package** addressing findings 1–4 and the reporting/scoring corrections. Preserve the landed attempt and identify all new binding work.
2. If the coupling-interval line continues, preregister a narrow **within-chunk diagnostic** using available M43 network states and R_h host-piece evidence, with explicit unavailable quantities and validation against full-chunk books. Focus on first wetting, the named peaks, the halving windows and rain-off/dry-out.
3. If the required within-chunk host/exchange evidence cannot be recovered, state that limitation and make the next decision explicitly: a separately justified evidence-collection package, or an end to the line.

**A delivery or drain timing candidate is not yet justified by this package under its registered decision rule.** “Mixed” and “no method-directed step” should remain.

## Verification performed

All new numerical results and adversarial examples in this review are **review diagnostics**.

I performed read-only inspection of the registration and amendments, the preregistration review, the landed record, driver and tests, relevant Git history, both attempts’ archived records, W4b-2u producer/supplement records, and the specified coupler, host and comparison-reader paths.

Using only the repository’s `.venv/bin/python -B` with repository import paths supplied:

- Independently reconstructed books from all six arms and all **1,286 checkpoints**.
- Checked network/host identities, state prefixes, parent comparisons, labels, increments, windows and named peaks.
- Read all **80 R_h piece-0 pressure and saturation outputs**, reconstructed half-boundary states and checked piece aggregation and M43 offsets.
- Reconstructed all six W4b-2u comparison summaries through the actual comparison path.
- Verified OBS mapping keys, budgets, labels and the 960-value depth relation.
- Rehashed all **14,489 listed G2 inputs**, the supplement producer inventory and all six full arm directories—**173,759 regular files, 7,123,015,904 bytes**.
- Audited fresh configuration reads and checked the omitted inputs against the specified historical inventories.
- Checked source hashes against `845fe5b` and examined recorded stage provenance.
- Used copied data in memory to test specific validation/completeness defects. No archive was altered.

I did **not** rerun pytest; the 82 passing results are inspected archived results. I did not launch any W4b-2l stage, ParFlow process, replay, meter or coupled run.

**No file was modified, created or deleted, and no commit was made.**