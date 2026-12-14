# W4b-2z critical review — K′, K″ and the post-failure amendment

**Reviewed:** the W4b-2z package at commit `8e3331f`  
**Date:** 2026-11-11

**Recommendation: Accept with corrections.** Retain the registered **incomplete** result, the post hoc **pass / pass** result, and both prediction scorings. The numerical evidence supports the limited conclusion in §10: H32′ remains the provisional candidate, supported by one finite joint check on this schedule, with the specified tolerance sensitivity screened at K′.

The corrections concern the hand-off’s qualifiers, several reader and binding defects, and two overbroad statements in the record. I found no additional landed numerical defect requiring rejection of E2 or tolK. The code defects below need correction before these readers are reused. Preserve the existing stage JSONs; document any corrective rereading separately.

## 1. The principal numerical results reproduce

**Priority: medium — retain the results, with their scope explicit.**

**Review diagnostic:** Recomputing the comparisons from the archived observable values and matching positive budgets gives:

| Comparison | Largest \|d\|/b | Items > b/3 | Items > b/6 |
|---|---:|---:|---:|
| K′ − H32′ | 0.189084052651259 | 0 | 9 |
| K″ − K′ | 0.006257555665135 | 0 | 0 |
| K′ − J2′ | 0.621444072966718 | 59 | 158 |
| K′ − H16′ | 0.383556569663979 | 9 | 127 |
| K′ − H32″ | 0.188890237041861 | 0 | 9 |
| K″ − H32″ | 0.188582025050150 | 0 | 9 |

Both registered screens contain exactly the frozen **1,640 keys**. Their maxima occur at the items stated in the record. The eight endpoint maxima, settlement rows, later-response values and descriptive comparisons also reproduce.

Both runs reach t_b accepted, without flags, with rung 0 throughout. Each books **5,251 host steps**. Recounting the booked KINSOL histories gives **10,617 / 11,143 Newton iterations**, **245 / 8 one-iteration steps**, and no zero-iteration steps. These reproduce the reported **4.67% / 0.15%** shares.

The meter arrays reproduce their stored domain totals, M-I2 results and endpoint residual aggregates. All 160 replay/booked log comparisons reproduce; their final pressure fields are exactly equal. V holds on both runs under corrected D. M40 reports 3,040 valid records per run, strict M43 passes all 80 chunks, and A6 passes every endpoint. The reported terminal residuals and endpoint ranges are correct at the stated precision.

Sources: [record:46](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2z_joint_confirmation__2026-11-10.md:46), [record:139](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2z_joint_confirmation__2026-11-10.md:139), [screen implementation:859](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2k.py:859).

**Correction:** Retain these numbers. Describe the pass as an endpoint OBS sensitivity result. Neither this joint comparison nor tolK establishes accuracy, a remaining-error bound, separate component convergence, or absence of cancellation.

## 2. The D-failure diagnosis is correct, but corrected D remains a limited audit

**Priority: medium.**

**Review diagnostic:** Executing the original D function in memory reproduces `W4b2z_E.json`’s D result exactly: **265 of 268 decks fail the first-deck key-set rule**.

The inventory explains all 265:

- Three chunk-0 decks have the first deck’s key set.
- Thirty-six later decks have the PFB initial-pressure pattern.
- Another 229 also have the three EvapTrans-related keys.

The early `continue` did prevent E from checking the four numerical fields on those 265 decks. Rechecking them independently finds no additional failure: cap, seed, MinStep and tolerance pass throughout. K″ likewise passes all 268 decks, with only `ResidualTol` differing between its first deck and K′’s.

I also compared **all key values** against the reference’s booked same-chunk deck. For K′, differences are confined to InitialStep, MaxStep and legitimate source/initial-pressure filenames. For K″, they are confined to ResidualTol and legitimate source filenames. No unexplained solver, forcing or physics-setting difference emerged.

The amended rule is a reasonable key-set comparison for this archive. It is not a general proof that a deck has the correct schema for its own evaluation. Source-key presence depends on that evaluation’s source field; reference equality alone does not establish that condition. Nor does key-set equality validate values.

**Review diagnostic:** Changing a later deck’s existing `Solver.MaxIter` value to `1` still passes corrected D. A wrong existing source filename or initial-condition type can escape the same way.

Sources: [D:338](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2z.py:338), [reference-key construction:394](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2z.py:394), [conditional source construction:918](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:918).

**Correction:** Keep the diagnosis “key-set implementation error” for the landed failure. Before reuse, extend D to check invariant values and explicitly validate dynamic values: predecessor pressure file, evaluation-specific source file, forcing, stop/dump times and rung-dependent settings. Do not require every value to equal the reference’s: regenerated sources, filenames and realized histories legitimately differ.

## 3. The post-failure amendment was handled honestly

**Priority: medium.**

The chronology supports the stated procedure:

- E began at 15:16 and completed its manifest check at 15:17.
- §8-1 was committed at 15:19, explicitly after the failure.
- §8-2 was committed at 15:37, before its tests, implementation and affected stages.
- Tests `cd0b193` preceded implementation `f455126`.
- B2 passed before E2; E2’s gated pass preceded K″.
- E remains beside E2, and the summary preserves registered and post hoc scorings separately.

The construction, call-gate, clock and scoring functions are AST-identical across the amendment. E and E2 have identical run evidence, clock, rain-off report, descriptive comparisons and event comparisons. The changed D propagates through V, comparison eligibility, settlement reporting and the decision. K″’s authorization, its own D, EK’s K′ validity and the summary consequently depend on §8-2. Those dependencies are substantially disclosed.

“**Pass after a post-failure correction of D’s reader**” is the right package status. K″ supplies new numerical evidence, but its execution belongs to the amended branch. The record does not disguise that branch as the original registered success.

Sources: [amendment:584](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-09-W4b-2z-joint-confirmation-prereg.md:584), [K″ eligibility:1164](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2z.py:1164), [EK’s E2 dependency:1439](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2z.py:1439).

**Correction:** Fix the [record’s clock table cell:24](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2z_joint_confirmation__2026-11-10.md:24): the registered column should say **“K′ as predicted; K″ not run.”** Its present row label includes both runs. Carry the post-failure designation explicitly into any standalone K″/EK extract or successor record.

## 4. The dense excursion is real and must qualify the hand-off

**Priority: high.**

**Review diagnostic:** Independent matching through the per-chunk M43 offsets gives **121 samples**, with shared endpoints counted once and no extra terminal samples. The largest time difference is **5.5511×10⁻¹⁷ d**, comfortably below the registered 10⁻¹² d tolerance.

Using the registered **0.29165 d** budgets—**2/9 L** for total V_F and **1/90 L** for row 8—gives:

| Quantity | Minimum d/b | Time | Final d/b |
|---|---:|---:|---:|
| Total | −0.2868459125 | 0.264987325 d | −0.1326485711 |
| Row 8 | −0.3600356637 | 0.264987325 d | −0.1389759303 |

**Review diagnostic:** Row 8 exceeds b/3 in magnitude at **21 matched samples**, spanning approximately **0.2602999–0.2707164 d**. Its sampled peak difference is about **−0.0040004 L**.

The calculation is correct. These are sampled differences normalized by a fixed endpoint budget, not a registered continuous-time screen. They therefore do not overturn the endpoint pass. They do establish that the endpoint pass misses a larger transient response.

The record reports this candidly, but its compact decision qualifiers should carry the limitation directly. “The events are within” also needs its scope: against W‴, 57 both-observed pairs pass and 23 records lack two observed times; the direct K′–H32′ event comparison at b/3 has **15 localization-unresolved records**.

Sources: [record:132](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2z_joint_confirmation__2026-11-10.md:132), [decision wording:170](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2z_joint_confirmation__2026-11-10.md:170).

**Correction:** Add to the decision row: **“Endpoint OBS pass; dense row-8 excursion exceeds b/3 using the registered endpoint normalization; direct event comparison retains localization/censoring limits.”** The next registration should specify dense transient observables, budgets, matching rules and whether they gate. It should include all rows and the total through rain-off, rather than relying only on the previously noticed row 8.

## 5. The manifest verifies, but the summary does not enforce its failure

**Priority: high — an unexercised enforcement defect.**

**Review diagnostic:** All **206,253 entries** in B2’s manifest rehash unchanged: 57 source files, 206,195 comparator files and stage A. All **324 stage-A inputs** remain unchanged and are included in the comparator binding. The executable and recorded Python, NumPy and pftools identities match H32′’s provenance.

B and B2 have identical comparator and stage-A bindings. Their only source differences are the driver and its test file; B’s versions match the corresponding Git blobs. The dry read reproduces its 99 paths and the comparator inventory.

However, `stage_summary` merely records `_summary_manifest`’s result. It does not refuse or suppress conclusions when that result fails, and it does not apply `_require_manifest`’s HEAD/status binding.

**Review diagnostic:** Supplying `manifest.pass_=False` to the real summary path, with saving intercepted in memory, still produces **pass / pass**, `complete_package=True` and all eight post hoc hits.

There is a second binding limitation: the B/B2 manifest excludes this package’s generated evidence. E/E2/EK do not record the promised hashes of every newly generated archive input they consume, and the summary does not rehash those inputs. EK even recomputes K′’s part but takes K′’s V from stored E2. The existing manifest is substantial, but it does not provide the complete producer-to-reader binding described by §1.

Sources: [registration:105](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-09-W4b-2z-joint-confirmation-prereg.md:105), [binding requirement:548](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-09-W4b-2z-joint-confirmation-prereg.md:548), [summary:1464](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2z.py:1464), [stored V:1446](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2z.py:1446).

**Correction:** Make failed binding prevent a current dependent conclusion, while retaining historical readings as historical. Bind generated run, meter and evaluation evidence with immutable input hashes, including the E2 eligibility record. Reconcile freshly computed K′ validity with E2 before EK uses it. Add summary-level tests for changed, missing and invalid bindings. No present archive substitution was found.

## 6. Dense validity and package completeness have gaps

**Priority: medium.**

The registration requires strict M43 on both members before a dense comparison. `_rain_off` calls `dense_match` without enforcing either member’s strict M43 result. The matcher checks sample counts and selected times, but is not a replacement for strict M43.

**Review diagnostic:** Setting the reference’s M43 result to false leaves the dense reading `read=True`.

`decision` also skips missing clock values, handles instrumentation failure only when explicitly false, and can call **pass / incomplete** a complete package. Missing K″ audits can likewise accompany `complete_package=True`. U5 currently expects part of this behavior.

Finally, `_decision_of` forwards only K′’s event status and omits the direct comparison’s localization limits.

Sources: [dense reader:1334](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2z.py:1334), [decision:790](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2z.py:790), [qualifier assembly:1487](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2z.py:1487), [U5:351](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2z.py:351).

**Correction:** Enforce both strict M43 gates at the dense-reader boundary. Distinguish “arm not required” from “required evidence missing.” Make incomplete tolK and missing required audits prevent complete-package status. Forward both runs’ event evidence and the direct comparison’s limitations. These defects do not change this archive: both runs’ required evidence is present and passes.

## 7. “As predicted” is established, but the clock readers need further validation

**Priority: medium.**

**Review diagnostic:** Stage A’s rebuilt chain matches its compact archive and summary. Both runs reproduce the stored four-part clock reading exactly: chain agreement and arithmetic agreement at all 80 chunks, coupled acceptance, and no failures or retries.

For each run, all **268 evaluation histories** are nonempty and complete, with one successful solve per accepted step: **80 booked**, **188 discarded**, **17,594 total solve blocks**. There are no failed or unparsed blocks.

The carry rule is correctly implemented: the previous **booked printed terminal step**, clamped to its chunk duration, supplies the next carry. Restores reset that carry. The name’s `r` counts restores; `a` and `d` identify rung and dump retry. Failure indices are correctly obtained by zero-based enumeration of ordered solve blocks. The short terminal step is not classified as a failure.

The chunk-73/74 table reproduces, including the 16- and 38-base-unit seeds and 66/69 steps.

K″’s stronger claim also holds: **every printed accepted-step vector equals K′’s**, not merely the seeds, names and counts checked by `clock_diff`.

There are nevertheless reader weaknesses:

- `booked_records` parses the name’s chunk but does not reconcile it with the ledger identity.
- The checks ignore extra records after the expected 80.
- `clock_diff` does not compare interior steps.
- An empty discarded KINSOL history produces zero failures and zero bad blocks, rather than unread evidence.
- Missing failure-inventory evidence is not carried into the decision’s audit status.

**Review diagnostics:** A wrong name identity and an appended duplicate record can still read “agrees / holds”; changing an interior step leaves `clock_diff.differ=[]`.

Sources: [booked reader:427](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2z.py:427), [failure inventory:536](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2z.py:536), [clock difference:614](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2z.py:614).

**Correction:** Validate exact record cardinality, name/ledger identity, terminal-step consistency and nonempty complete histories; compare full step vectors in `clock_diff`; carry unread part-(c) evidence into the audit qualifiers. Retain the landed “as predicted” result. Parts (a) and (b) are related checks using the same model, not independent confirmations or causal explanations.

## 8. The rain-off numbers are correct; the interpretive wording needs narrowing

**Priority: medium.**

**Review diagnostic:** The chunk 72–76 rows reproduce for K′, H32′, H16′ and J2′. K′’s chunk-74 capture is **−0.4493638765 L**, and chunk-75 delivery is **+0.4493638765 L**, reconciling exactly. H32′ reconciles to floating-point roundoff. Requested exchange is correctly distinguished from delivery.

The initial chunk-75 pressure records have the same ordered segment and band identities, with one `(75,0,0)` record per run. The largest |Δψ_far| is **0.0003760442861 m**, segment 18, band 0. The later V_F-total and depth-mean responses reproduce.

The pond comparison is close, not equal:

- Coupled K′ − H32′: **+0.0124636414 L**.
- Frozen R0 /32 → /64: approximately **+0.012452381 L**.

The difference is about **1.13×10⁻⁵ L**. This is a useful descriptive agreement. It validates neither the frozen method nor a causal decomposition.

The record’s inference that the frozen replay’s “fixed start was nearly K′’s” is too broad. A **0.0002443 L difference in sump-pond total** establishes closeness of that scalar, not of the full pressure state, source field or feedback state.

Likewise, the chunk-74 trench differences **−0.0538886945 L** and **−0.0535802322 L** are numerically close. Their difference is about **0.00030846 L**. This supports the stated comparison of magnitudes. It does not identify K′’s response as the isolated radial/network contribution at /64. The effects at that host setting have not been separated.

Source: [record:126](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2z_joint_confirmation__2026-11-10.md:126).

**Correction:** Replace the full-start implication with “the initial sump-pond totals were close.” Describe both agreements as numerical observations without attribution. Whether the trench match reflects a persistent component response or compensation among effects remains untested.

## 9. Both prediction scorings are correct

**Priority: medium — preserve the scores; harden exceptional inputs.**

The archived scorings reproduce clause by clause:

| Prediction | Registered scoring | Post hoc scoring |
|---|---|---|
| P1 | Hit: first formal B passes | Hit |
| P2 | **Miss:** D and V false; other completion clauses true | Hit |
| P3 | Hit: chain/arithmetic, 5,251 steps, both seeds | Hit |
| P4 | Seven clauses unread: comparison invalid | Hit |
| P5 | Residual clause unread under failed V; A6 true | Hit |
| P6 | Both iteration clauses hit | Hit |
| P7 | Three clauses unread: K″ not run on registered branch | Hit |
| P8 | Coverage, observed-pair timing, censoring and named-event clauses hit | Hit |

P2 is unequivocally a **readable miss** under §9-8. Reclassifying it as unscoreable would erase the failure the prediction was supposed to expose.

P8’s hit does not mean 80 measured timing differences: there are 57 both-observed pairs and 23 other records. The post hoc eight hits also remain overlapping forecasts, not eight independent confirmations.

The scorer’s general nonfinite-input contract is incompletely implemented. **Review diagnostic:** replacing `nni` with NaN raises `ValueError` instead of making its clause unread.

Sources: [dependencies:489](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-09-W4b-2z-joint-confirmation-prereg.md:489), [scorer:869](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2z.py:869).

**Correction:** Keep every landed score. Validate finite integral counts before conversion, and test malformed/nonfinite evidence through the populated stage-to-summary path.

## 10. The decision row is right; its successor must carry the unresolved limits

**Priority: high.**

The post hoc **pass / pass** row is justified. tolK is a sound finite tolerance screen at the finest configuration actually tested: the next tenfold tightening changes the endpoint OBS vector by only **0.006258 b**, with both-member validity and unchanged booked stepping established.

The comparison with host′ is also fair as written: on the same 37 historical items, the maximum K′ − H32′ magnitude is **0.189084 b**, versus host′’s **0.558501 b**. These maxima occur at different items, and the refinements change different controls. They do not supply a convergence rate or a uniform per-item reduction.

Both K′ and K″ have **42 exceptions against W‴**. For K′, these are exactly H32′’s 35 plus V_F rows 0–5 and total at **0.166656 d**; none disappears. The joint pass does not resolve those exceptions.

The next coupling-interval package should explicitly carry:

1. H32′’s provisional status and this package’s post-failure provenance.
2. The 42 exception keys, historical host′ exceedances, dense excursion and event-localization limits.
3. C′’s physical inner controls on common coarse intervals; a finer coupling schedule must not silently redefine those controls.
4. Rounding, forcing boundaries, starts, carries and truncations, with realized histories archived.
5. An inner check on the finest intended schedule and a common host tolerance, with sensitivity checked on that fine configuration.
6. Matched-boundary restart diagnostics covering host state, source integrals, pending transfers and bookkeeping.
7. Coarse→half and half→quarter comparisons for any trend claim, and strict M43 with validated event grids, resolution and censoring rules on every arm.

Source: [W4b-2h §9-9:385](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-10-30-W4b-2h-host-step-prereg.md:385).

**Correction:** Put these limits into the hand-off itself. Preserve the prohibition on an unchanged-M41′ /128 extension or a carry floor without a separately registered rule decision. This review supplies no reason to waive it.

## 11. Build and conduct evidence is consistent, with limits to what the archive proves

**Priority: low.**

The JUnit files contain **122** and **124** passing tests, respectively, with no failures or skips. Commit history supports tests-before-code and discloses the fixture corrections. The intentional preimplementation failure counts are documented in commits; I did not rerun those historical test states.

The passing suites do not establish all promised failure behavior. U8 lacks the required invalid-M43 integration check; U5 accepts incomplete-package behavior; U7 does not exercise the failed-summary binding path. These are concrete coverage omissions exposed above.

All six launching stages, including B2, record AC power at start and end. The run and meter records show no moved-aside directory, no cap/deadline stop and no refusal. Stage order is correct, and both meters began promptly after their runs. The write-once guards and separate B/B2 and E/E2 records support the stated conduct.

The claim of `caffeinate -s -i` is recorded in the narrative, but the inspected stage artifacts do not independently attest the parent command or power assertion. I found no evidence of a violation; I cannot certify that detail from these artifacts alone.

The statement “Before each launch, the call check passed” is overbroad: the enforced call gate applies to the **coupled launches**, not every B or meter launch.

Sources: [record:43](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2z_joint_confirmation__2026-11-10.md:43), [launch guard:1156](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2z.py:1156), [tests:430](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2z.py:430).

**Correction:** Say “before each coupled launch.” Add the missing stage-level failure tests before reuse, and archive the launcher command/assertion evidence in the next package.

## Verification performed

All new calculations and counterexamples above are **review diagnostics**, not additional registered results.

- Read the registration and amendments, landed record, prereg review, specified parent requirements, driver, tests and relevant inherited readers.
- Inspected commit chronology, implementation changes, stage JSONs, logs and both JUnit files.
- Rehashed B2’s complete 206,253-entry manifest; checked B’s historical source differences, stage A’s 324 inputs, comparator inventory, executable and launcher versions.
- Reproduced both call gates with directory creation intercepted and `run_coupled` intercepted before execution.
- Reproduced original and corrected D; inspected every deck’s same-chunk key/value differences.
- Rebuilt stage A’s chain; checked both clocks, all 536 evaluation histories, booked Newton statistics and full K′/K″ step-vector equality.
- Recomputed acceptance/readers, screens, exception sets, descriptive comparisons, events, rain-off rows, delivery, far-pressure differences, dense matching and both scorings.
- Reaggregated archived meter arrays and M-I2; checked replay/booked logs and final pressure identity. I did **not** independently rebuild every per-cell stopping norm or re-meter every flux field.
- Exercised the stated reader counterexamples entirely in memory, intercepting result saving. Did not rerun the full test suites.

**No file was modified, created or deleted; no commit was made; no ParFlow, replay or coupled run was launched.**