**Do not accept** as the completed registered package yet. Attempt 3 repairs the original E1 failures, reproduces the accounting results, and fixes the binding omissions. However, R2 still accepts missing or malformed identities and unsupported expected differences. Correct findings 1–3, then reconcile §13’s completeness claims.

**1. [P2] R2 still does not compare every array or enforce every identity.**

The following **review diagnostics**, applied separately to in-memory copies, each returned **“no unexpected difference”, `n=0`, `n_findings=0`**:

| Mutation | Why R2 misses it |
|---|---|
| Delete `L_RC_keys` entirely | Key arrays are processed only when present on both sides, then unconditionally skipped by the general array comparison. |
| Replace `L_HC_keys` with floating-point keys increased by 0.5 | R2 casts their components to integers before matching and never compares the original values or type. |
| Append a duplicate of `host_common.at[0]` | Common-host endpoints have no registered identity in `R2_IDS`; the appended entry becomes expected new leaves. |

See [w4b2p.py:2643](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:2643), [w4b2p.py:2656](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:2656), and [w4b2p.py:2381](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:2381).

**E1 rejected all three.** These are R2 completeness failures, not demonstrated acceptance of corrupted accounting by E1. R2 must validate key presence, shape, type and values before matching; common-host endpoints need their composite identity `(p, t_d)`.

**2. [P2] R2’s tolerances and aggregate exceptions are not fully faithful to the registration.**

Two further **review diagnostics** returned “no unexpected difference”:

- Increase an S_HC OBS item’s `d`, whose unit is m³, by **5×10⁻¹³**. §9-6 requires OBS `d` exactly; even §8-3’s ordinary m³ tolerance is 10⁻¹⁵. `_tol_of` instead assigns **10⁻¹²** to every unit description beginning `"the item"`. It also assigns that tolerance to mm despite §8-3’s “the rest exactly.” See [w4b2p.py:2419](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:2419) and [preregistration:406](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-14-W4b-2f-completion-prereg.md:406).
- Add `dense_map.S_HC.by_fate["undefined (no supply difference)"] = NaN`. Its recount is zero, but the new-aggregate branch rejects only when `abs(value−count) > tolerance`. That comparison is false for NaN, so R2 grants class **(f)**. Nonnumeric values also bypass this rejection. See [w4b2p.py:2633](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:2633).

E1 rejected both mutations. Nevertheless, R2’s claim that expected aggregate differences are value-checked is too strong. Require a finite value of the appropriate type and affirmative agreement with the recount.

The specific **(b)** wrong-sign and **(c)** infinite-share defects are repaired; the remaining aggregate problem is a different exception path.

**3. [P2] The tests improved substantially but still do not meet the entire registered matrix.**

The archived JUnit contains **356 passes: 214 + 60 + 47 + 35; zero failures, errors or skips**. I inspected it without running tests.

The nonzero residual construction, ten required-field nonfinite variants, original corruption probes, and landed-driver baseline are meaningful improvements. The baseline source from `f194d5e` matches W4b-2p attempt 3’s bound driver.

Remaining gaps include:

- **S’s edges:** `EDGE_CASES` still excludes S. A8 asserts the S→arrays edge’s presence but does not perform the registered edge-deletion cases. See [test_w4b2f.py:1003](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2f.py:1003) and [test_w4b2f.py:1466](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2f.py:1466).
- **Moved common-host data:** A4 excludes `host_common` as “new.” Its inherited `n` and `at` fields are explicitly corresponded to `host_paths.common_C_H`; they require regression coverage. See [test_w4b2f.py:1340](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2f.py:1340).
- **Real-reader propagation:** TI_F2 produces the actual failure states; TI_F3 separately assigns both state strings to a valid L and checks their combined downstream effect. This establishes sensitivity to those flags, but not each actual failed reader result’s independent propagation through inventory and scoring. See [test_w4b2f.py:594](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2f.py:594) and [test_w4b2f.py:656](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2f.py:656).
- The accepted mutations in findings 1–2 need negative cases.

Thus §5, §9-9, §8-2 item 7 and §8-3 item 4 are **substantially, but not completely, satisfied**.

**4. [P3] The original attempt-2 diagnostic failures are repaired at their intended checks.**

These are **review diagnostics against attempt-3 code**, not merely observations of archived test results:

| Original probe | Attempt-3 result |
|---|---|
| L_QH boundary 63, row 5 fate changed from opposed to fed | E1 incomplete; R2 differs, `n=1` |
| Stored L_HC Z6 `V_m3` maximum set to 1 | E1 incomplete; R2 differs, `n=1` |
| R’s `by_comparison` emptied | E1 incomplete |
| Required R2 fields set to None | E1 incomplete |
| C_id M46 offsets increased by 0.5 | E1 incomplete |
| Window signed extremum or increment increased by 1,000 L | R2 differs, `n=1` each |
| Window entry deleted | R2 differs; four missing-leaf findings |
| Half’s `dX_L.R_L` or state changed | R2 differs, `n=1` each |
| Duplicate boundary appended | R2 differs; duplicate-identity finding |
| Class (b), wrong sign | Rejected |
| Class (c), infinite share | Rejected; a constructed valid 0.5 share receives class (c) |
| Two boundary row values changed | R2 counts **two**, not one |
| S→arrays edge | Present; digest matches |
| Unmapped environment-file lists | Complete: G 327; Z/L/S 904 each |

Standalone R2 still accepts emptied R contents and fractional M46 offsets: those contents are additions relative to its baseline. **E1 now supplies the required protection.**

At the named boundary, the archived values remain ΔV **−0.0938040935134052 L**, D **+0.0090540666078851 L**; “opposed” is correct. Independent arithmetic found **zero mismatches among all 16,605 labelled boundary fates**.

**5. [P3] E1 now covers L’s substantive record and every array, with an appropriate—but limited—independence claim.**

`contract_check` compares the union of L’s substantive record keys against `Lr`, recursively checks lists and leaves, and compares the union of array keys against `Ar`. The registered conduct fields are excluded. See [w4b2p.py:2045](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:2045).

**Review diagnostic:** loading the archived inputs and calling the read-only computation functions produced a matching L record and all **2,697 arrays**; the baseline contract was complete with no missing outputs.

`compute_L` takes loaded arms, recomputed gates, configuration and archived supplement inputs—not stored L values. This makes the comparison independent of corruption in L’s serialized payload. See [w4b2p.py:3810](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:3810).

It is **not an independent implementation of L’s definitions**. A definitional error shared by L and S can reproduce exactly. The retained §9-1 checks still provide separate arithmetic for residual prefixes, exchange sums, total/row recomposition, shares, host-book sums and differences, and T_c identities. Some other recounts reuse producer helpers. See [w4b2p.py:2080](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:2080), [w4b2p.py:2129](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:2129), and [w4b2p.py:2310](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:2310).

**6. [P3] The reported counts, substantive clarification and archived conduct are supported.**

Full R2 reproduced the recorded result and counts. Separate **review diagnostic recounts** gave:

| Class | Recount |
|---|---|
| (a) | 294,492 array elements + 8,904 record leaves = **303,396** |
| (b) | 4,176 dense row fates + 236 boundary row fates + 98 OBS fates + 8,166 dense-mapping fates + 11 aggregates = **12,687** |
| (f) | 3,684,978 array elements + 236,146 record leaves = **3,921,124** |

There are no baseline share arrays; all **207** absent labelled-boundary shares occur at D=0. The statement that no actual class-(c) difference exists is supported.

The clarification at [preregistration:286](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-14-W4b-2f-completion-prereg.md:286) is substantively legitimate:

- Restoring L_KQ/L_TQ’s regime-volume and capture books repairs an overbroad deletion.
- The common-host relocation and absolute-to-signed-extremum correspondence preserve comparable inherited values.
- Fate aggregates legitimately change with corrected fates, subject to the enforcement defect in finding 2.
- Excluding `unavailable` from R2 is reasonable for explanatory prose; it does not establish that those quantities were measured.

**Review diagnostics:** all 2,697 arrays equal attempt 2’s. L’s only substantive changes are the two restored books at each of 81 boundaries in each comparison. E3–E8 are unchanged; Q1–Q6 reproduce their recorded clause counts.

Conduct evidence supports the stated sequence:

- Preregistration: **November 15, 18:45:58**; tests: **18:47:58**.
- Driver and clarification: **November 16, 08:21:23**; B starts **08:21:31**.
- S ends **09:43:27**; landing commit **09:44:22**.
- Every stage records `8901b58`, AC Power and an asserted caffeinate chain containing `-s -i`.
- B records an unchanged, clean closure. All **65 closure hashes** match the build commit.
- All **14,688 input hashes**, **11 consumed-record/array edges**, **two B-product digests**, L’s array digest and **six frozen review-document hashes** match.

The recorded evidence supports tests first, no closure edit during B and no commit between B and S.

**7. [P2] §13’s numbers are accurate; its universal R2/completion claims remain overstated.**

The archived “supported” row, accounting values, restored books, counts and conduct are reproducible. The claims of comparison of **every array by registered identity** and value support for **every expected class** are contradicted by findings 1–2. See [record:438](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2f_completion__2026-11-15.md:438).

I would not yet advance this as an accepted completion to the timing-intervention call. This does **not** invalidate the reproduced accounting result or imply that E1 still has its attempt-2 defects.

After the remaining corrections, a timing-intervention registration must carry [record §10.4](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2f_completion__2026-11-15.md:272) and [W4b-2p §13.5](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2p_pathway__2026-11-14.md:389), including:

- Frozen phases, denominators, populations, signed shares, the 1/3 threshold, both floors and exact **9/13** outlet margin.
- Complete OBS/dense populations and directional definitions; P11/P12 misses, weak sub-floor fates and mixed later P items.
- C/H controls, Q and restart roles, C′ inner-step ceilings; timing changes separated from refinement, tolerance and floor changes.
- Capture availability after the host solve; time ownership, pending/delivered water, booked sources, rowwise conservation, iteration, convergence, failure and rollback.
- First wetting, cap transition 30–31, onsets 34–37 and 50–53, named peaks, four windows, odd halves, rain-off and dry-out.
- Censoring, residual growth, I_Q/T_Q/restart limitations and inherited qualifiers; success measured on named observables, with accuracy and cost considered.

## Verification performed

- Inspected the preregistration, attempt-2 review, record §§12–13, relevant driver and test code, baseline harness and commit history.
- Read attempt-3 records, discovery, JUnit and conduct evidence; compared attempt-2 outputs and W4b-2p attempt-3 reference data.
- Used repository-root `.venv/bin/python -B` for read-only recomputation, in-memory corruption probes, independent arithmetic/counts, unit checks and hash verification.
- Launched **no package stage, test runner, ParFlow run, replay, meter or coupled run**. No commit was made.
- **No file was modified, created or deleted.**