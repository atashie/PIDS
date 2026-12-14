**Do not accept as a completed registered package.** The numerical pathway reproduces, and E3–E8 pass on their registered populations. However, required outputs are missing and E1’s inventory check incorrectly accepts incomplete content. Correct that contract first, then the validation defects and record wording. These findings require no new simulation.

1. **[P1] E1’s “complete” result is false under the amended output contract.**

   Several promised outputs are computed transiently or remain derivable from inputs, but are not reported:

   - The per-substep, per-row numerical residual ε required by §13-2. Z stores its maximum; L discards the underlying M46 arrays.
   - Numerical signed carry shares at dense samples. The NPZ contains carry **states** and their operands, but no share arrays.
   - Window arrival-source trajectories and their recomposition where the split is available. The window output includes `u` and `c`, but omits the arrival-source terms; its recomposition checks storage only. Row increments are also absent.
   - The amended pathway table’s half populations and P fill-water labels. S’s table contains boundary/chunk counts for V, Ex and Out only.

   Evidence: [prereg:612](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-13-W4b-2p-pathway-prereg.md:612), [prereg:659](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-13-W4b-2p-pathway-prereg.md:659), [prereg:768](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-13-W4b-2p-pathway-prereg.md:768), [prereg:830](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-13-W4b-2p-pathway-prereg.md:830); implementation at [w4b2p.py:1189](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:1189), [1231](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:1231), [2415](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:2415).

   **Review diagnostics:** the 1,486-array NPZ has no share or ε arrays. Separately, removing the residual output, removing a window trajectory, or emptying an OBS item list—while retaining its declared counts—still gives `inventory.complete=True`. Declaring the S_HC dense mapping to contain zero items also passes. The pure decision helper returns “supported” for these copies; I did not run S.

   The checker largely trusts presence, lengths and self-reported counts instead of validating required content. [w4b2p.py:1589](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:1589)

   **Consequence:** under §13-5’s precedence, the landed package should be described as **incomplete**, with the passing scientific clauses preserved. Its unconditional “supported” decision and P11 hit cannot stand as proof of completed registration.

2. **[P2] The gate machinery can accept invalid evidence or omit an operative condition.**

   Three concrete defects matter for reuse:

   - **E1 does not enforce Z4 on every arm.** `gates()` excludes Z4 from each arm’s aggregate pass flag; E2 checks C_id and H, and the halves cover R_h. Q, Q_K and Q_T can therefore fail Z4 without failing E1. This contradicts amended E1’s requirement that Z0–Z8 pass on every arm. [w4b2p.py:1071](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:1071), [1673](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:1673)
   - **Z7 does not fail closed on retained-record fields.** NaN `t`/`dt` evade `abs(...) > tolerance`; nonfinite `accepted` values can disappear through `max`; missing `clip` is replaced with zero. [w4b2p.py:635](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:635), [646](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:646), [673](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:673)
   - **Z11 does not consistently suppress the affected reading.** L invokes the inherited boundary reader using `Zbase`, and generates dense readings when Z7 passes. A Z11 failure therefore need not mark those supply readings unread, although it makes the overall package incomplete. [w4b2p.py:2320](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:2320)

   **Review diagnostics:** independently setting Q’s, Q_K’s or Q_T’s Z4 result false leaves E1 passing and the decision “supported”, while P1 becomes a miss. On in-memory C_id chunk-44 records, NaN retained timestamps, NaN accepted rates, and a missing clip field each leave Z7 passing.

   These are latent defects: the actual archive has finite retained timestamps/accepted rates, explicit zero clips, unique retained chunk records, and passing Z4 on all six arms.

3. **[P2] Binding is substantially improved, but its guarantees remain narrower than advertised.**

   Cold discovery, the audit hook, explicit frozen hashes and actual cross-record comparisons are implemented. The remaining gaps are:

   - Later stages verify the closure and F12, but do not compare ordinary consumed archive inputs against G’s recorded hashes. `_check_reads` checks path membership only. Matching recomputed gate summaries is not a content hash check.
   - Cross-record checks run only when the consumed-digest key is present. Removing an obligatory key skips its check.
   - Generated inputs are admitted by a broad filename pattern under the output directory, rather than an exact predecessor allowlist.
   - Later-stage read checks ignore external paths. B’s environment record identifies Python and NumPy versions, rather than the versions of all packages admitted as environment inputs.

   Evidence: [w4b2p.py:2014](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:2014), [2269](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:2269), [2391](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:2391).

   **Review diagnostics:** the read-check helper admits `/tmp/unregistered-scientific-data.csv` and an undeclared `W4b2p_unregistered_input.json` path. These were path-only probes; neither file was created or opened.

   **The landed integrity checks nevertheless reproduce:** all 14,682 current input hashes match both B and G; all 15 frozen hashes match; every recorded predecessor digest and L’s NPZ hash matches. The five “bound at G only” files remain correctly identified as such.

   **§12-1’s pause is sound for the inspected helpers:** the paused operations hash files rather than supplying scientific values. Its scope should be described more accurately: G loops over all **16** supplement directory digests, not merely the six arm directories. My independent verification covered **857,063 files / 29.184 GB**, with no digest mismatch. [w4b2p.py:2208](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:2208)

4. **[P2] The tests are useful, but do not fully meet the registered coverage claims.**

   Archived JUnit confirms **142 passed, zero failed/skipped**: 60 W4b-2p cases, 47 W4b-2l cases and 35 W4b-2u cases. Unit, toy stage-path and real-reader tests are named separately. The substituted comparison reader is disclosed, and I found no replacement for the old always-true assertion.

   The material gaps are:

   - TI’s “schema contract” checks real-output key sets. It does not compare the fixture against the real schema’s types and structure.
   - TI-F checks `lists_check=False`, dense-value mismatch, and Z7 failure. It does not demonstrate the promised real-output propagation into the named unread mapping states.
   - Z10’s negative tests cover allocation and disagreeing pond sources, but not each newly operative condition independently: H’s timestamp, piece duration, storage prefix, row/arrival recomposition, or the added `dS_sump_soil`/`over_total` aggregation checks.
   - No targeted negative tests exercise Z11’s applicability conditions.
   - Decision tests mostly inject preclassified clause states. They do not independently force each E3–E8 construction to fail on its registered population.
   - Inventory tests omit the missing-content cases above; frozen-hash perturbations cover four archive keys, not every frozen archive/review hash.

   Evidence: [test_w4b2p.py:638](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2p.py:638), [847](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2p.py:847), [1029](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2p.py:1029), [1115](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2p.py:1115), [1258](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2p.py:1258).

   The tests establish substantial working coverage; “§8.2 and §13-12 fully implemented” would overstate it.

5. **[P2] The units and outcome-record promises are only partially implemented.**

   The registration requires units for every numeric field of every package JSON. The operative check applies only to L and S. B, G and Z have no units table; Z contains unsuffixed quantities such as `capture_vs_W`, `sh_max`, `rain`, `t`, `chunk` and `cum`. Some gate records also omit their required tolerance. The checker verifies a key’s presence in a global dictionary, not whether its context has the stated dimension.

   Evidence: [prereg:17](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-13-W4b-2p-pathway-prereg.md:17), [prereg:509](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-13-W4b-2p-pathway-prereg.md:509), [w4b2p.py:1982](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:1982).

   Give the NPZ an explicit schema too: its volume arrays are in **m³**, whereas L’s generic `D`/`dV` units describe JSON values in litres.

   Both failure attempt records omit the power/assertion record, because `_attempt` does not receive it. Thus the record’s statement that each stage record holds the power record does not cover the failed launches. [w4b2p.py:2443](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:2443), [record:47](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2p_pathway__2026-11-14.md:47)

6. **[P2] Prediction scoring has a concrete false-hit path.**

   R returns states such as `"unread (no W4b2l_L.json)"`, but P2 checks only equality with `"unread"`. An unread result with an empty discrepancy list therefore becomes five hits. Scoring also relies on R’s truncated, first-20 discrepancy list, which can hide failures in later comparisons.

   **Review diagnostic:** substituting that unread R object in memory produces **P2 = hit**. [w4b2p.py:1547](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:1547), [1574](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:1574), [1771](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:1771)

   Actual R reproduces, so its landed hit is correct. P12’s **70/156 miss** and P13’s fed-share hit also reproduce. The headline “12 hits” nevertheless includes P11’s dependence on the incorrectly accepted completion claim.

7. **[P2] Several record statements need substantive correction.**

   - **Rain-off timing:** “from 74…the timing difference ends” is wrong. **Review diagnostic:** L_HC’s \(u\) is **9.863112 L at 74**, **0.436900 L at 75**, and effectively zero at **76**. Rain input stops at boundary **73**, \(t=0.249984\) d. The 1.453445 L arrival-only description applies from 76. [record:31](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2p_pathway__2026-11-14.md:31)
   - **Unavailable quantities:** L and the record repeat wording withdrawn by §13-10. L_QH has **161 common fine-boundary readings containing u/c**; C/H have the reported 162 additional common host-step ends. Generic dense host states are unavailable, but these exceptions are available. The host/network exchange discrepancy is also computable under the booked convention. [record:197](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2p_pathway__2026-11-14.md:197), [w4b2p.py:2365](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:2365)
   - **Signed extrema:** the reported 2.62, 2.78 and 4.04 L storage extrema are absolute magnitudes. Their signed ΔV values are **−2.616001**, **−2.779092** and **−4.035708 L**. Label them \(|ΔV|\), or retain their signs. [record:149](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2p_pathway__2026-11-14.md:149)
   - **“Timing-free” P:** only the explicit u term cancels. Its remaining terms can respond to cadence. “Balance with no explicit timing term” is the registered interpretation. [record:236](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2p_pathway__2026-11-14.md:236)
   - **Class (iii):** “contact-carried” establishes dominance of the allocated contact component, not identity with Ex. **Review diagnostic:** at the final endpoint, \((iii_{\rm out}-iii_{\rm in})-Ex\) is **−0.321685 L on C_id** and **−0.341327 L on H**. Preserve allocation, liner remainder and directional signs. [record:169](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2p_pathway__2026-11-14.md:169)

   The accounting/intervention distinction, informed phases, thin margins and correlated-sample caveat are otherwise candid. Say “the registered phase populations,” rather than implying every storm state meets the carry rule.

8. **[P3] The central numerical result survives independent reconstruction.**

   **Review diagnostics**, using raw coupled arrays, checkpoints, retained records and meters, with separate reconstruction arithmetic:

   - M46 capped row-chunk counts reproduce: **327, 634, 327, 1,264, 1,264, 1,264**.
   - Direct chunk exchange closes within **1.6e−18 m³**; independently evaluated algebraic links/outlet within **3.0e−17 m³**; maximum numerical residual prefix is **4.49e−14 m³**.
   - Interior schedule errors are at most **5.6e−17 d**. Canonical cross-arm offsets reach **0.75 µd**, within the registered 1 µd tolerance.
   - All seven comparisons’ dense books agree within **5.1e−16 m³**. Independently recomputed boundary/dense fates, carry states and chunk states have **zero mismatches**.
   - All **74 readable halves** reproduce, including host/arrival and row decompositions. Maximum recomposition error is **6.7e−15 m³**; the six odd halves remain unread.
   - All **6,912 checked class values** reproduce within **5.6e−17 m³**, using chunkwise allocation and metered soil-storage prefixes for P.
   - The real comparison reader reproduces all **618/496 OBS** and **69,658/57,175 dense** mappings, including totals, means and **1,769/1,462 endpoint items**.
   - R reproduces all **405 parent boundaries** across five comparisons, with **zero term or label differences**.

   The independently checked carrier counts are:

   | Phase/carrier | L_HC boundaries | L_HC chunks | L_QH boundaries | L_QH chunks |
   |---|---:|---:|---:|---:|
   | FW / Ex | 18/18 | 17/18 | 18/18 | 18/18 |
   | Filling / V | 12/16 | 11/15 | 13/16 | 12/15 |
   | Filling / Ex | 16/16 | 15/15 | 16/16 | 15/15 |
   | Outlet / Out | 11/15 | **9/13** | 12/15 | 10/13 |

   Supply is timing-led at **18/18, 16/16 and 15/15** phase boundaries on both comparisons. E4 gives **17/18, 15/15 and 13/13** halves. FW capped-carried counts are **16/18** on both comparisons. E6’s row-18 shares are **0.624880/0.522287**; Out’s share at 60 is **0.537749**. E8 maxima are **0.00349450 L** at parents and **0.00346538 L** at interior samples.

   Thus the scientific clauses pass under the amended denominators. This supports an accounting consistency; the counts are neither independent replicates nor evidence of intervention efficacy.

9. **[P3] The disclosed deviations are substantively legitimate; conduct claims have evidentiary limits.**

   Commit history supports tests before implementation for the original build and both repairs. The four fixture changes match their disclosed purposes; I found no relaxed assertion. Each attempt’s records retain one HEAD, and each failure precedes the next amendment/attempt. B records unchanged, clean closure endpoints.

   Attempt 1 left its orphan NPZ; attempt 2 left its completed L record/NPZ. Neither later attempt’s discovery inventory includes earlier W4b-2p outputs. The explicit exception is §12-4’s disclosed scratch units check using attempt-2 records—not an undisclosed input to attempt 3.

   The recorded authorizations and “not inspected” claims remain documentary assertions: the archive cannot independently establish private inspection history or rule out transient closure edits during B. The registration correctly acknowledges the latter limitation. [prereg:849](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-13-W4b-2p-pathway-prereg.md:849), [prereg:869](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-13-W4b-2p-pathway-prereg.md:869)

   Importing the inherited readers is adequately disclosed by §12-1, and independent reproduction supports that choice. It does not excuse the new inventory and gate omissions.

10. **[P2] The next package should finish the archive contract before a timing intervention.**

   Make the next package a bounded **archive-only correction**: preserve all landed attempts; emit the missing outputs; validate their content and units; enforce every registered gate; repair binding/scoring failures; add the missing negative tests; and reconcile the decision honestly.

   If Arik then chooses a timing-intervention registration, carry forward:

   - Frozen phases, full denominators, floors, signed shares, excluded windows, informed choices and the exact **9/13 outlet margin**.
   - The complete OBS/dense populations and directional class definitions, including P12’s miss.
   - C′’s physical inner-step ceilings and explicit C/H controls; separate any carry-floor, tolerance or inner-refinement change.
   - Time ownership and conservative rowwise bookkeeping, including capture known only after the host solve; predictor/corrector or iteration rules; convergence failure handling; and atomic rollback.
   - First wetting, outlet onset 50–53, halved-chunk windows, rain-off/dry-out, event brackets/censoring, residual growth, I_Q’s dry-out limit, T_Q’s Q-only scope and inherited acceptance qualifiers.
   - Success criteria for improving the named observables, rather than reproducing this accounting classification.

   Those obligations follow the parent’s intervention requirements. [W4b-2u record:398](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2u_coupling_interval__2026-11-12.md:398) Choosing H or Q “on cost” alone would also be premature; accuracy and unresolved qualifications remain part of that choice.

## Verification performed

- Read the amended preregistration, prereg review, landed record, driver, tests, relevant inherited readers, network flow laws, storage/class definitions and parent carry-forward requirements.
- Inspected all three attempts’ records, logs, failure records, discovery inventories, JUnit results and relevant commit history.
- Ran repository-root **`.venv/bin/python -B` read-only diagnostics** for independent network, boundary, half, meter, class, mapping, denominator and R reconstruction.
- Ran in-memory probes of inventory, decision, gate, binding and prediction helpers.
- Verified 14,682 input hashes, 15 frozen hashes, predecessor/NPZ digests and all 16 supplement directory digests.
- Did **not** run pytest, any package stage, ParFlow, a replay, meter or coupled run. **No file was modified, created or deleted; no commit was made.**