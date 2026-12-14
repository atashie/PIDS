**Accept with corrections**, in this order: complete the binding audit; restrict and strengthen the post hoc gates; address the M49 contract and regression gaps; correct the record’s attribution and numerical overstatements.

The archived numerical result is reproducible. Keep the registered **“not read”** and post hoc **“read”** decisions separate. The evidence supports the median residual-distance result, but not an unqualified claim that the entire registered package contract was fulfilled.

1. **[P2] Binding — the manifests omit files actually opened by the readers.**

   **RD-BIND:** tracing the read-only readers identified **85 archive inputs absent from both manifests’ directly verified file sets**:
   
   - **80 H32p `.pfidb` comparator decks**, used by the deck gates.
   - Five files opened through configuration helpers: W4b-2n’s `D_rc_fo` coupled archive, iterates, checkpoint `c0019.npz`, and run record; plus `w4b2w/W4b2w_A_fo.json`.

   The omission follows from binding the twin-side dry read without tracing the later deck/configuration reads: [w4b2d.py:765](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2d.py:765), [w4b2g.py:434](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2g.py:434), [w4b2p.py:174](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:174).

   There is substantial mitigating evidence: **all 1,107,530 files directly listed by B2 still match their hashes**, and the 80 omitted decks match hashes inside the bound upstream W4b-2u B records. Nevertheless, `manifest_verify` does not recursively verify those nested hashes. The five configuration reads have no such hash evidence in the inspected bound records; their loaded numerical state is incidental to the configuration’s use of the source-defined `kind`.

   Also, **S2 consumes E2 without binding its contents**: E2 was produced after B2 and is absent from its manifest; S2 records no E2 input digest. [w4b2g.py:1377](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2g.py:1377). Document these historical omissions and add complete reader-input binding prospectively. A successful manifest check currently overstates coverage.

2. **[P2] Scientific reading — Z4′ is incorrectly applied to G1.**

   §8-2 explicitly preserves registered Z4 for **G1 and the restart arms**. However, `MODE["G1"] == "refresh"`, and `evidence_g2` selects Z4′ using that mode alone. [Prereg:188](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-19-W4b-2g-pond-wait-prereg.md:188), [w4b2g.py:46](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2g.py:46), [w4b2g.py:1326](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2g.py:1326).

   **RD-Z4:** an in-memory G1 Z4 record failing only the coarse clause becomes passing; archived E2 also marks G1’s Z4 as post hoc. G1 actually passes registered Z4, so this does **not change this package’s result**, but it could waive a real future G1 failure.

   Restrict the exemption to **G2/G4**, or explicitly to refresh mode with multiple pieces. Test G1 itself: the existing test’s comment equates the `"restart"` branch with G1, despite G1’s actual mapping. [test_w4b2g.py:426](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2g.py:426).

3. **[P2] Method (M49) — the implemented forcing is supported, but the promised piece audit is incomplete and its gate is too weak.**

   The principal numerical implementation agrees with the amended contract: recursive halving; frozen coarse-denominator cap; refresh requests from each starting pond; held restart forcing; separate predictors; summed refresh read-back; last-piece pressure/net-flux policy; and rollback around evaluations. Relevant implementations are [parflow_host.py:1098](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:1098), [coupler.py:1287](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1287), [coupler.py:1731](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1731), and [coupler.py:1890](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1890).

   **RD-PIECE:** across all **960 retained pieces**, recursive durations match; restart tops are held exactly; refresh starting ponds match preceding archived ends; and, in these nonbinding-cap runs, `drain = W_start/d_i` exactly. Piece drains agree with applied metered sinks within **2.17e-19 m³**.

   But §10-3 promises each piece’s numeric cap and read-back in the iterate/NPZ record. Neither is exported. Restart records leave **80/160 R2** and **240/320 R4** starting ponds null. The registered per-cell, per-step sink-versus-infiltration balance report is also absent from the package reader. [Prereg:267](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-19-W4b-2g-pond-wait-prereg.md:267), [prereg:308](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-19-W4b-2g-pond-wait-prereg.md:308), [coupler.py:1709](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1709), [coupler.py:2011](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:2011).

   Moreover, I1 checks upper bounds rather than independently establishing the drain law or linking its fields to realized forcing. **RD-GATE-COUNTEREXAMPLE:** replacing all G2 archived drain fields with zero and adjusting their top fields still passes `piece_checks`; deleting every record’s cell coverage also passes. These were memory-only diagnostics. [w4b2g.py:260](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2g.py:260).

   Thus I1’s inequalities are useful, but insufficient as the sole replacement for the removed coarse-law clause.

4. **[P2] Method (M49) — checkpoint compatibility and entry-point refusals do not exactly implement the registration.**

   §11-4 accepts matching tagged one-piece checkpoints. The implementation rejects **every non-null tag** when `drain_pieces == 1`; conversely, `.get()` treats explicitly null malformed tags as absent legacy tags. [Prereg:411](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-19-W4b-2g-pond-wait-prereg.md:411), [coupler.py:2096](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:2096).

   The direct Coupler count validator is strict, but the ladder converts counts with `int()` first: for example, `2.5` becomes `2` before that validator sees it. [w4b_ladder.py:1131](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b_ladder.py:1131). Preserve and validate the original argument type.

   Neither issue affects these fresh runs with valid integer arguments, but both contradict the advertised API contract.

5. **[P2] Tests — the claimed source freeze and pre-option regression coverage are incomplete.**

   **RD-SOURCE-CLOSURE:** B/B2 bind only the three package test files, omitting all **six directly imported test-helper files**, including `test_w4b2u.py`, `test_w4b2d_coupler.py`, and `test_w4b1d_stability.py`. Those helpers participate in the package tests but are outside the pre-/post-suite source hash comparison. [w4b2g.py:682](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2g.py:682).

   The new one-piece test compares **the current implementation with the option omitted versus explicitly set to one**. It does not compare against pre-M49 golden results, and it does not compare the checkpoint contents between those two executions. [test_w4b2g_coupler.py:105](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2g_coupler.py:105). The restart test covers only two-piece refresh and compares selected result arrays, rather than the full promised checkpoint/booked suffix. [test_w4b2g_coupler.py:231](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2g_coupler.py:231).

   **Positive evidence:** read-only recomputation of **I0 passes all nine parts**, including checkpoints, native evidence, streams, and normalized meters. The archived B suite also reports the inherited golden checks passing. This supports the actual G1=D80 identity strongly; it does not replace the separately registered pre-option M47 regression.

6. **[P3] Scientific reading — §8-2’s carry diagnosis is confirmed; A5′ is a justified identity correction.**

   **RD-CARRY**, recomputed rowwise at every OBS endpoint:

   | Arm | Max `|T_booked − T_metered + c|`, m³ | Max `|c|`, m³ | Nonzero boundaries |
   |---|---:|---:|---:|
   | G2 | 2.78e-17 | 8.6514e-08 | 48/81 |
   | G4 | 3.12e-17 | 9.9753e-08 | 59/81 |

   Both original A5 readings fail at four endpoints. The carry recurrence is exact in the archived arrays; final carry is zero. G1, R2, R4, D80, D160 and D320 have zero carry.

   Nonzero carry is a natural, permitted result of stopping an iterate-dependent refresh map within `tol_cap`; it is not inevitable on every refresh run. A5′ retains the **1e-12 m³** identity threshold, rejects missing/malformed/nonfinite carry, and remains accompanied by M47’s independent books gate. I found no additional discrepancy hidden by this correction. [w4b2g.py:1237](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2g.py:1237), [w4b2d.py:378](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2d.py:378).

   Z4’s coarse equality is inapplicable to G2/G4 by design. Z9’s P-family discrepancy is also confirmed: **1.016326974e-06** and **8.023035051e-07 m³**, matching the absolute summed carry at boundary 60. It remains an incorrect carry-blind diagnostic, but does not gate I2 or the decision.

7. **[P2] Scientific reading — the median claim is supported; the attribution to the remaining exchange interval is not.**

   **RD-I2:** all frozen population counts and hashes reproduce, and all ten treatment medians equal E2 exactly:

   | Arm | OBS | V_F rows | V_F totals | Depth rows | Depth means |
   |---|---:|---:|---:|---:|---:|
   | G2−D160 | 0.005208 | 0.013849 | 0.012736 | 0.014953 | 0.013772 |
   | G4−D320 | 0.003750 | 0.011777 | 0.009722 | 0.012350 | 0.010768 |

   Therefore, “the pond wait carries most of the coarse-interval difference, **on the median**” is supported as a description of this numerical intervention. It is not a physical decomposition.

   Record §10 nevertheless says the exchange coupling interval “carries about 1%” of the difference. That attribution is not identified by these comparisons: the residual includes all remaining differences between the coarse refresh scheme and finer M47. Replace it with a statement about **remaining residual distance**. [Record:216](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2g_pond_wait__2026-11-22.md:216).

   The tail warning is warranted. OBS overshoot is **54.24%/50.69%**, with no wrong-direction items; G4’s signed-progress 90th percentile is **2.1278**. OBS maxima are **2.6066/2.9016 b**, each with 109 exceedances; dense maxima are **12.1726/10.1625 b**, with **12,587/12,218** exceedances.

   Qualify the dry-out localization: the maxima—and nearly all values above **5 b**—cluster in chunk 73, but **8,098/12,587 G2** and **8,680/12,218 G4** dense exceedances occur **after** that chunk. Both OBS maxima occur later, at **0.29165 d**. The tail persists beyond the peak.

   I3, I4 and P6 also reproduce: G2/G4 OBS distance to Q is **3.3217/6.5695 b**; wall ratios are **1.20899/1.38221**; restart-effect maxima are **0.00627/0.01082 b OBS** and **0.00834/0.03401 b dense**. Say restart effects are *small relative to the budgets*, rather than “change nothing.”

8. **[P3] Record — the pathway table is reproducible, but several surrounding statements need correction.**

   **RD-PATH:** the named-boundary table agrees with direct cumulative delivery, exchange, outlet and storage arithmetic within **1.2e-13 L**. At boundary 73 the extra deliveries are **8.540734 L** and **5.678687 L**; final differences are **1.121921 L** and **0.742855 L**. The net-partition qualification is appropriate.

   However:

   - Pending differences reach **0.001537 L** for G4−R4 and **0.001333 L** for G2−R2, exceeding the stated 0.001 L bound.
   - R4−G1 reaches **0.003962 L in exchange** and **0.003869 L in storage** at boundary 45. “At most 0.002 L at every boundary” is correct for delivery, not every pathway component. [Record:179](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2g_pond_wait__2026-11-22.md:179).
   - §4’s “per-piece drain sums equal to 1e-4 m” is not a correct description: restart **rates** are held; integrated amounts vary with duration and pond state. [Record:110](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2g_pond_wait__2026-11-22.md:110).
   - §8 should state amended P2 as **I1 passes and no chunk is flagged**; iteration counts are reported separately. The archived scores themselves are correct. [Prereg:428](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-19-W4b-2g-pond-wait-prereg.md:428).

9. **[P3] Conduct — the recorded order and resource use are consistent; some blanket claims exceed the retained evidence.**

   **RD-CONDUCT:** stage timestamps establish the registered sequence, including freeze before G1 and I0/gate before R2. Native children total **7,072.92 s**, below the 36,000 s allowance; all exit normally, and each deadline equals its arm cap. M2 coverage is **80/160/160/320/320**, with the two disclosed valid no-solve conversions.

   B/B2 source comparisons and Git history support the unchanged shared run path. The commit order is correct: §8-2 `efe95da` → tests `dfe3da8` → driver `037d7f5`; these follow registered S. No commit intervenes between B and S. The executable and seven recorded libraries still match.

   Native launch commands retain `caffeinate -s -i`; B/B2 and meters retain assertion evidence. The child’s `asserted:false` is not itself evidence of absent parent protection. AC is recorded at both ends of those executions.

   However, E/S/E2/S2 do not retain power or assertion provenance, so “every reading” was protected cannot be independently established from their records. Similarly, endpoint source hashes and write-once guards support—but cannot prove—the absence of transient edits or concurrent work. Treat those broader conduct statements as operator reports, not independently audited facts.

## Verification performed

- Inspected the relevant preregistration amendments, both prior reviews, landed record, host/coupler/ladder/driver implementations, package tests, and inherited identity, meter, gate and comparison readers.
- Inspected Git history/diffs and archived B/B2 test reports, launch/timer records, manifests, meters, coupled archives and iterate evidence.
- Used `.venv/bin/python -B` from the repository root for read-only reader tracing, I0 recomputation, carry/piece arithmetic, frozen-population and I2/I3/P6 checks, pathway/timing calculations, and memory-only gate counterexamples.
- Rehashed all **1,107,530 B2 archive entries**, source entries, the executable and seven libraries; checked omitted deck hashes against bound upstream records.
- Launched **no ParFlow run, replay, meter, coupled run, test run or package stage**. Made no commit. **No file was modified, created or deleted.**