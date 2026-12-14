**Do not accept** as the completion of W4b-2p’s registered contract. Attempt 2 repairs the original diagnostic cases and preserves the accounting results, but E1 still accepts contradictory content, R2 remains incomplete, and binding and test-matrix requirements remain unmet.

Against record §10.2, items **2, 4, 6, 8 and 9 are repaired within the specified scope**. Items **1, 3, 5 and 7 are only partly repaired**.

The repeated attempt-1 diagnostics now give:

| Review diagnostic | Attempt-2 result |
|---|---|
| D1 | All nine original corruptions rejected. |
| D2 | All five original changes/deletions reported by R2. |
| D3 | 12,676 fate changes independently reproduced; the other counts require the qualifications below. |
| D6 | Failed H Z7 makes the relevant Q4 clauses and all 26 Q6 clauses unscored; mixed E4 failure/unavailability gives “miss.” |
| D7 | Overlong vectors, two-dimensional books and NaNs in all three previously omitted domain books rejected. |
| D8 | Failed Z6, required half 0 and Z3c each make E1 fail and the decision incomplete. |
| D13 | Both nested-basename probes refused; an otherwise valid generated filename presented to the wrong stage also refused. |

**1. [P1] E1 still does not enforce the complete content contract, including O12/O16.**

The strongest remaining counterexample crosses both E1 and R2.

**Review diagnostic:** At L_QH boundary 63, row 5, the archived values are:

- ΔV = **−0.0938040935134052 L**
- D = **+0.0090540666078851 L**
- Row floor = **0.011111111111111112 L**

The registered fate is therefore **“opposed.”** Changing that single boundary row fate to **“fed”**, while leaving its volumes unchanged, produced:

- `contract.complete = True`
- R2 = **“no unexpected difference”**
- Decision = **“supported”**

The checker recomputes canonical **array** states, but does not establish equivalent correctness of the boundary-record states used elsewhere. O12 recounts boundary information from L and checks boundary-count totals; its additional array cross-check covers chunk carry counts. Thus recounting the pathway table does not validate all its underlying boundary classifications. See [state reconstruction:1929](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:1929) and [O12:2185](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:2185).

Further **review diagnostics**, each on an independent in-memory copy, were accepted:

- L_HC’s stored Z6 `V_m3` maximum changed to **1 m³**, retaining `pass_=True`: contract complete and decision supported.
- `R.by_comparison` emptied.
- All seven R2 fields required by O16 present but set to `None`.
- Every C_id M46 offset changed to a floating-point value **0.5 greater** than its original value.

O16 checks R’s aggregate state and field presence, rather than its complete registered contents; R2 receives essentially a key-presence check. M46 offsets are cast to integers before comparison, concealing fractional corruption. See [O16:2243](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:2243), [offset conversion:1988](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:1988), and [Z6 enforcement:2589](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:2589).

The original D1 repairs are real, but they do not justify the broader “every output” claim.

**2. [P2] R2 still falls short of §9-6, and its exceptions do not verify the corrected value.**

**Review diagnostics:** R2 continued to report “no unexpected difference” after independently:

- Changing a window’s signed extremum by 1,000 L.
- Changing a window increment by 1,000 L.
- Deleting a window’s `entry`.
- Changing L_HC’s actual Z6 `V_m3` maximum to 1 m³.
- Changing a Z10 half’s `dX.R_L`, or changing its state to unread.
- Adding a duplicate boundary identity.

The window comparison checks trajectories but omits other existing W4b-2p window fields. The gate comparison covers arm gates and pairs, but omits the demonstrated Z6/Z10 records. Boundary dictionaries silently collapse duplicate identities. See [boundary indexing:2338](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:2338), [window comparison:2391](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:2391), and [gate comparison:2539](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:2539).

Class (b) checks the old state, new state name and denominator range, but does not verify the sign against ΔQ. That explains finding 1. Class (c) similarly does not verify the newly supplied ratio: a **review diagnostic using the extracted helper in memory** accepted an infinite share as expected when the baseline share was absent and D was nonzero and below the floor. See [expected-value rules:2308](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:2308).

The reported counts reproduce as follows:

| Class | Independent recount |
|---|---|
| (a) | **294,492** absent dense-array elements + **14,094** counted boundary entries = **308,586** |
| (b) | **4,176** dense row-V fates + **98** OBS fates + **236** boundary row fates + **8,166** dense-mapping fates = **12,676** |
| (f) | **1,116** new host-array fields + **30** comparison-array fields + **6** Z9 `T_c` families = **1,152** |

However, **308,586 reproduces the implementation’s tally, not a consistent scalar-value count**. It counts 486 removed carry dictionaries once each although each contains two scalar fields. Counting scalar leaves consistently within that same selected population gives **309,072**. Likewise, changing two separate boundary row values produced R2 `n=1`, because the row vector is compared as one value. See [classification counting:2347](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:2347) and [row comparison:2357](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:2357).

The **1,152** figure is a field/group count, as record §11 says—not an element count.

**3. [P2] Binding is substantially improved, but two written requirements remain unsatisfied.**

The exact generated-path rules work. B’s discovery/JUnit digests are present and correct, closure hashing is no longer paused, and later stages record distribution versions.

Two gaps remain:

- **S has no explicit arrays digest edge.** Its `consumed` record contains B, G, Z and L only. S verifies the arrays against L’s digest, providing transitive protection, but §9-5 expressly requires **S → arrays** as well. See [S’s array verification:3769](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:3769), [S’s recorded edges:3818](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:3818), and [preregistration:349](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-14-W4b-2f-completion-prereg.md:349).
- **Unmapped environment-file lists are truncated to 200.** G reports 327; Z, L and S each report 904. The code checks the full list before truncating it, so this is an incomplete audit record rather than demonstrated admission of an improper path. Nevertheless, the promised complete listing is absent. See [read record:3295](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:3295).

**Review diagnostics:** All **14,688 input hashes**, **10 recorded predecessor edges**, **two B-produced digests**, L’s array digest, **65 closure hashes against c99149a**, and **six frozen review-document hashes** matched. The missing direct S→arrays edge is an actual record omission, not a hash mismatch.

**4. [P2] The tests improved materially, but still do not meet the entire registered matrix.**

The archived JUnit reports **287 passes, zero failures, zero errors and zero skips**: 145 + 60 + 47 + 35. I inspected these results; I did not run the tests.

The landed-driver toy baseline is now a sound regression baseline for the implementation:

- It loads the driver from **f194d5e**, rather than generating the baseline with the corrected driver.
- That source hash matches the driver bound by W4b-2p attempt 3.
- The shared implementation dependencies inspected through the closure had no changes between f194d5e and c99149a.

Its synthetic power/closure setup remains a toy harness, accurately documented as such. See [baseline construction:463](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2p.py:463).

The tautology, independent T_c construction and common-host-prefix case are also meaningfully repaired. Remaining matrix gaps include:

- `EDGE_CASES` covers six predecessor edges plus L→arrays, **not S’s outgoing edges**. This helps explain the untested omission in finding 3. [Tests:980](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2f.py:980)
- R7b constructs the expected prefix from the driver’s own residual array on the near-zero-residual toy. It does not supply the independently constructed **nonzero residual** case requested by the repair scope. [Tests:1098](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2f.py:1098)
- TI_F2 still checks real-reader mapping states without their downstream inventory/scoring effects. R7d adds a toy OBS-list case, but does not complete both named real-reader cases. [TI_F2:594](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2f.py:594), [R7d:1138](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2f.py:1138)
- R4a adds missing-field cases, but not every required field’s nonfinite variant. The new corruption matrix also misses the accepted boundary, O16 and R2 cases above. [R4a:870](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2f.py:870)

Consequently, the passing suite supports the implemented repairs, not full §5/§9-9/§8-2 item 7 coverage.

**5. [P3] The specified gate, fail-closed, scoring, unit and cost repairs otherwise hold.**

The required gate failures are now operative, including the C_S half outside E4’s substitute coverage. All seven Z6 tolerances and Z10’s tolerance are present.

D7 confirms exact retained-vector/book shapes and finiteness of the previously omitted domain books. Inspection also confirms both pieces’ time/duration checks and the `Coupler.supply` default check. See [retained validation:639](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:639), [Z8:856](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:856), [piece checks:1097](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:1097), and [supply default:1031](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:1031).

The D6 scoring failures are repaired, including E4’s mixed outcome. [Scoring:2731](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:2731)

`sh_max` and its tolerance now resolve to **m³**. All five stage records plus discovery passed the numeric-path unit checker, and all **2,697 arrays** received units. B records its cost; the distinct-file-size scope and subprocess exclusions are disclosed; L’s final end/cost update follows array serialization and hashing. [Costs:3298](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:3298), [L finalization:3694](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:3694)

**6. [P3] The clarification is legitimate, and the archived conduct evidence supports the stated sequence.**

The D=0 clarification restores an already registered case: W4b-2p §4.2 explicitly names “undefined (no supply difference)” after applying the observable floor. It changes neither threshold nor scientific rule. [Parent rule:267](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-13-W4b-2p-pathway-prereg.md:267)

Commit and archive timestamps establish:

- Repair registration: **16:14:56**
- Tests commit: **16:24:18**
- Driver and clarification commit: **17:28:18**
- B start: **17:28:27**
- S end: **17:57:13**
- Landing record commit: **17:58:25**

The later test changes were harness repairs and attempt-number updates; I found no weakening of the substantive expected outcomes. All five stages record c99149a, AC Power and asserted caffeinate. B records zero changed or dirty closure files. These support no closure edit during B and no commit between B and S.

The disclosed edit during a discarded development test run is an error, but there is no evidence that it compromised the subsequent registered B. The present preregistration header differs from B’s closure because of the later landing commit; all 65 hashes match the build commit.

**7. [P2] Section 11 is numerically accurate but overstates completion and readiness.**

**Review diagnostics confirmed:**

- All **2,697 arrays** equal attempt 1’s.
- Excluding metadata, L differs only by the **seven added Z6 tolerances**.
- E3–E8 records equal the reference attempt’s.
- All **16,605 boundary fate values** checked independently against the registered arithmetic are correct in the unmodified archive.

Thus these findings do **not** establish corrupted landed accounting. The archived “supported” row and six Q hits are accurately reported as machine outputs.

However, §11’s assertions that E1 validates every output and R2 compares every §9-6 field are disproved by the diagnostics above. [Record:295](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2f_completion__2026-11-15.md:295), [Record:333](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2f_completion__2026-11-15.md:333)

The correction order should be: **complete E1 validation; complete R2 and its value-based exceptions/counts; complete binding records; close the test matrix; reconcile a newly bound result and §11.** Until then, the completion prerequisite for Arik’s timing-intervention registration call should remain uncleared. The accounting evidence and existing scientific qualifiers remain useful.

## Verification performed

- Read the completion preregistration and repair amendments, attempt-1 review, record §§10–11, relevant parent contract provisions, driver and named tests.
- Inspected commit chronology and implementation/test differences.
- Read attempt-2 records, discovery, JUnit, logs and arrays; reference attempt-3 records/arrays; attempt-1 L/arrays; and relevant W4b-2u/W4b-2l inputs.
- Used repository-root **`.venv/bin/python -B`** for read-only loaders, checker/arithmetic diagnostics on in-memory copies, independent counts, hashes, unit checks and array comparisons.
- Invoked no package stage, test runner, ParFlow run, replay, meter or coupled run.

**No file was modified, created or deleted. No commit was made.**