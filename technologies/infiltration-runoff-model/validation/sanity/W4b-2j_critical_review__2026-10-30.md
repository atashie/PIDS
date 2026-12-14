# W4b-2j critical review — the joint inner arm (landed)

**Reviewed:** 2026-10-30 at `6eeec42`

**Sources:** [Landed record](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2j_joint_inner_arm__2026-10-30.md); [preregistration, including §8 deviations](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-10-30-W4b-2j-joint-inner-arm-prereg.md); [W4b-2i critical review](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2i_critical_review__2026-10-30.md); [W4b-2i review integration, §9](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2i_inner_integrators__2026-10-29.md:285); the specified implementation and test commits; every `W4b2j_*.json`, stage logs, W3/J/J2 archives and both meter archives under `/Users/arik/parflow-runs/w4b2j/`; W4b-2i’s Wpp, E and review supplement; W4b-2v’s Wp; and the baseline meter and tolerance archives consumed by the readers.

All recomputations, additional counts and synthetic counterexamples below are **review diagnostics**. They do not amend the registration or replace the landed archives.

## Recommendation

**Accept with corrections.**

The principal numerical readings reproduce:

- W‴ fails the original identity gate and passes the explicitly amended §8-2 gate.
- J reads **within budget**, with maximum response **0.878586 b**.
- J2 triggers and reads **within budget except 22 items**, with maximum response **1.228079 b**.
- J is **not settled** under the registered finite check: eight items exceed b/3.
- All 57 both-observed event pairs pass the located bracket test against W‴, for both J and J2.
- The ten prediction scores reproduce: P2 misses; the others hit under the stated scoring convention.

I found no discrepancy requiring these numerical runs to be repeated.

The required corrections are:

1. Fix the locator’s departure from the registered b/4 resolution rule and its handling of incomplete runs.
2. Validate the interior M43 grid before using it for event decisions.
3. Narrow the claims about direction, host attribution, numerical error, event timing and future cost.
4. Strengthen the tests where they currently miss these defects.
5. Retain §8-2 as a **post-failure amendment**, preserve P2’s miss, and describe the later hits as conditional on that amendment.

The preferred next registration is a bounded host-step investigation, with an explicit check of the remaining radial/network contribution before claiming that only the host control needs refinement.

## 1. Deviation 8-2 is defensible, but it does weaken the original identity requirement

**Priority: high.**

The original failure is real and correctly preserved. My identity recomputation gives:

| Component | Review diagnostic |
|---|---|
| Iterate records and normalized header | Equal, 271 records |
| Checkpoints | Equal, exactly c0001–c0081 |
| Native decks and final pressure files | Equal across 271 evaluations |
| Existing `coupled.npz` keys | 58 equal; `m40_booked` and `m40_proposal` differ |
| Differing M40 field | Only `n_cap_att` |
| M40 reconciliation | Pass, 3,040 entries |
| M43 checks | Pass, 80 chunks |

The cause follows directly from `a3546f7`. The old count was

`count(cap_bound and not truncated)`

over attempted steps; the corrected count is

`count(cap_bound)`.

Consequently, the exact change is the number of **cap-bound truncated attempts**. `n_trunc` counts accepted truncated attempts, while `n_fail` counts all failed attempts. Thus

\[
0 \le \Delta n_{\mathrm{cap\_att}} \le n_{\mathrm{trunc}}+n_{\mathrm{fail}}
\]

is a valid necessary bound. Adding `n_fail` is justified because failed truncated attempts are absent from `n_trunc`. See [radial.py:59](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/exchange/radial.py:59) and [radial.py:333](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/exchange/radial.py:333).

It is **not an exact signature** of the redefinition: accepted truncations need not all be cap-bound, and failures need not be truncated or cap-bound. An arbitrary change inside that interval can pass.

The actual archives supply stronger evidence:

| Array | Finite entries | Entries changed | Additional review diagnostic |
|---|---:|---:|---|
| Booked | 3,020 | 2,223 | `Δn_cap_att == n_trunc` everywhere finite |
| Proposal | 654 | 498 | `Δn_cap_att == n_trunc` everywhere finite |

Every finite entry has `n_fail == 0`; every change is zero or one. Other fields and NaN patterns agree. That sharply limits the plausible explanation.

The implementation nevertheless accepts fractional changes: a synthetic increase of **0.5**, with `n_trunc = 1`, passes `_m40_free_eq`. The helper also does not require equal finite/nonfinite patterns beyond equal NaN patterns. These are weaknesses in a comparator presented as a count-based exemption. See [w4b2j.py:265](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2j.py:265).

Procedurally, §8-2 was made after observing failure. It cannot be described as satisfying the original prospective identity rule: [prereg:12](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-10-30-W4b-2j-joint-inner-arm-prereg.md:12) required deviations before the affected gate or reading. The record appropriately acknowledges the timing.

I accept the amendment because it exempts one diagnostic definition with an identifiable, pre-existing code cause; leaves the dynamical comparisons intact; preserves the failed JSON; and precedes J and its scientific outcomes. This is a defensible correction to the protocol, not a successful original gate.

A fresh W″-configuration run with M43 off and the fixed code would have supplied the cleanest same-code control. That would have been preferable to discovering the incompatibility after registration. Given the exact state/archive identity, the pure counting change and the existing off/on test, I do **not** require that additional native run to accept these landed readings.

**Action:** Preserve both gates and P2’s miss. Add the stronger observed equality to a supplement, require finite integer counts in the exemption, and version diagnostic field definitions before the next archive identity registration.

## 2. The OBS readings reproduce; several interpretations need narrowing

**Priority: high.**

Recomputing the raw archive readings, acceptance records, categories and package readers reproduces both arms exactly. Each has 1,800 OBS records, of which 1,640 are comparable and 160 are not comparable.

| Review diagnostic | J versus W‴ | J2 versus W‴ |
|---|---:|---:|
| Largest e/τ | 0.097620717 | 0.136453248 |
| Largest e/b | 0.878586454 | 1.228079236 |
| Items above 0.01 τ | 352 | 507 |
| Items above b/2 | 42 | 42 |
| Items above b | 0 | 22 |
| Comparable items categorized within budget | 1,640 | 1,618 |
| Unread comparable items | 0 | 0 |

Both maxima occur at depth row 18, **0.166656 d**. J2’s exceptions are exactly the 19 depth rows plus the depth mean there, and `iv_out` and `iv_net` at **0.20832 d**. Twenty-one are named items.

J’s “within budget” is therefore supported under the registered joint screen, including the event conditions. It is not approval of every subsequent refinement or of another coupling schedule. The implementation uses the expected item and event conditions. See [w4b2j.py:187](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2j.py:187).

The interaction also reproduces:

- Maximum \(|\iota|/\tau = 0.009532967\).
- Maximum \(|\iota|/b = 0.085796699\), at depth row 2 at t_b.
- No item exceeds b/3.

At J’s largest item, the signed responses in units of τ are:

| Response | Value |
|---|---:|
| J | −0.097620717 |
| R | −0.000115324 |
| N | −0.100145879 |
| Q | +0.002638178 |
| R + N + Q | −0.097623026 |
| Interaction | +0.000002309 |

“J’s response is N’s” should become **“J’s largest response is dominated by the host-step arm N.”** They are close, not identical; Q offsets part of N’s response. The record correctly calls the interaction a finite diagnostic rather than a decomposition. See [record:43](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2j_joint_inner_arm__2026-10-30.md:43) and [record:122](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2j_joint_inner_arm__2026-10-30.md:122).

The settlement calculation reproduces **0.349492783 b**, with eight exceedances: depth rows 11–18 at 0.166656 d. Sixty-five items exceed b/6. This establishes failure of the registered finite settlement test.

The median ratio is **0.397789861** over exactly 306 items. However, [record:161](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2j_joint_inner_arm__2026-10-30.md:161), “J2 moves the same items in the same direction as J,” is false as a general statement:

- **269 of 1,640** comparable items reverse the sign of the successive increment.
- **127 of the 306** ratio-selected items reverse it.
- At depth row 0, 0.29165 d, J − W‴ is **+0.026450 τ**, while J2 − J is **−0.025129 τ**.

The limiting storm-time depth rows do continue in the same direction. Restrict the sentence to those rows. The ratio is an **absolute-magnitude** summary and conceals the reversals.

“No extrapolation is read” is correct. The “below first order” wording at [record:202](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2j_joint_inner_arm__2026-10-30.md:202) should be removed or rewritten as “below the stated first-order heuristic.” W′→J is not a uniform factor-two host-step refinement, and three controls change together. These ratios do not measure an order of convergence.

Finally, §5 should say **“finite inner sensitivity at J exceeds b/3,”** rather than asserting J’s actual error exceeds that amount. Likewise, 1.23 b is a measured difference from W′, not an estimate of W′’s error against an unknown limit.

**Action:** Keep the numerical categories. Correct the direction and attribution wording, separate finite differences from error estimates, and retain the prohibition on extrapolation.

## 3. M43 records the selected network solve correctly on the inspected paths

**Priority: medium.**

The placement is right. The feedback loop selects `res` from the last retained evaluation, exits any halving loop, then executes:

- `V = res.V[-1]`;
- copies of that same `res.times` and `res.V` into M43.

See [coupler.py:1974](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1974) and [coupler.py:2026](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:2026).

This means rejected feedback evaluations and rejected larger chunks are not appended. A retained flagged evaluation is recorded because it is booked. The availability correction adjusts the submodels to the network’s accepted exchange; it does not replace the network result being booked. See [coupler.py:1199](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1199).

The stop callback follows booking, so a normal stopped run retains the completed chunks. The terminal checkpoint adds a checkpoint, not an extra M43 path. The scope guard correctly rejects the no-feedback and prescribed paths before entering them. See [coupler.py:1811](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1811) and [coupler.py:2085](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:2085).

Review diagnostics on the landed archives found:

- 80 paths in each run;
- respectively 21, 41 and 81 samples per chunk;
- no extra truncated substep;
- exact storage agreement at every path boundary;
- exact storage/time agreement between all **243 checkpoints** and the corresponding booked boundary series;
- finite storage samples and strictly increasing assembled dense times.

M43 is absent from the checkpoint state and numerical decisions. The source change and archived identity support numerical nonintrusiveness. I found no recording defect on the inspected completed, feedback, halving, correction or normal-stop paths.

There is a familiar qualification to “bit-identical when off”: `run_coupled` now always adds `network_record` to its returned summary, including `False` when off. The summary schema is therefore changed even though the numerical state and existing archive values are unchanged. See [w4b_ladder.py:1266](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b_ladder.py:1266).

Similarly, “W‴ is W″ bit for bit in every number that the coupled run computes” is too broad: the package has just demonstrated different diagnostic counts. Restrict it to the dynamical state and compared quantities, with the diagnostic and timing exemptions stated.

**Action:** Retain M43’s implementation placement and scope guard. Clarify numerical identity versus output-schema identity, and add a full-path selection test as described in finding 6.

## 4. The located events are supported as sampled model-path timings

**Priority: medium.**

This substantially satisfies W4b-2i review §8 item 6 for the **represented numerical trajectory**. It records actual solver substeps without adding coupling updates. It is not interpolation between the two chunk endpoints.

The construction correctly:

- drops repeated chunk-start samples;
- places the final sample at the booked chunk boundary;
- applies the existing onset/depletion and censoring rules;
- uses each run’s own preceding dense step in the paired bracket.

See [w4b2j.py:106](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2j.py:106), [w4b2j.py:166](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2j.py:166), and [w4b2r.py:235](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2r.py:235).

My independent threshold scan confirmed each of the **53 observed row events** per run has the required threshold transition between adjacent samples, with no earlier qualifying sample under the registered rule. The other four observed items are the aggregate first/median onsets. There are 23 jointly censored items.

| Review diagnostic | J–W‴ | J2–W‴ |
|---|---:|---:|
| Dense substeps in arm | 3,200 | 6,400 |
| Both-observed pairs within located budget | 57 | 57 |
| Jointly censored | 23 | 23 |
| Censoring-state differences | 0 | 0 |
| Maximum paired width / b | 0.191761 | 0.159801 |
| Maximum detection difference / b | 0.063920 | 0.095881 |
| Maximum detection difference | 0.749988 min | 1.124982 min |
| Chunk-end pairs within budget | 42 | 41 |
| Chunk-end unresolved pairs | 15 | 16 |

The additional unresolved chunk-end item for J2 is **E2 onset, row 12**. That is useful continuity information missing from the prose summary; localization resolves it too.

For J, the detection differences are zero on 14 pairs and one or two J steps in magnitude on the other 43, as recorded.

The following are the review-diagnostic paired bounds for all 15 named depletion items, normalized by each item’s event budget b. All lie within [−1, +1], and all satisfy the registered width requirement against W‴.

| Event | Row | J–W‴ bounds / b | J2–W‴ bounds / b |
|---|---:|---:|---:|
| E1 depletion | 0 | [−0.0591, 0.1183] | [−0.0296, 0.1183] |
| E1 depletion | 1 | [−0.1168, 0.0584] | [−0.1168, 0.0292] |
| E1 depletion | 2 | [−0.1155, 0.0577] | [−0.0866, 0.0577] |
| E2 depletion | 0 | [−0.1278, 0.0639] | [−0.1278, 0.0320] |
| E2 depletion | 1 | [0.0000, 0.1901] | [−0.0317, 0.1268] |
| E2 depletion | 2 | [−0.0628, 0.1257] | [−0.0314, 0.1257] |
| E2 depletion | 3 | [−0.0623, 0.1246] | [−0.0311, 0.1246] |
| E2 depletion | 4 | [−0.1235, 0.0618] | [−0.1235, 0.0309] |
| E2 depletion | 5 | [−0.0612, 0.1224] | [−0.0612, 0.0918] |
| E2 depletion | 6 | [0.0000, 0.1821] | [−0.0303, 0.1214] |
| E2 depletion | 7 | [−0.1203, 0.0602] | [−0.0902, 0.0602] |
| E2 depletion | 8 | [−0.1193, 0.0596] | [−0.0895, 0.0596] |
| E2 depletion | 9 | [−0.1182, 0.0591] | [−0.0886, 0.0591] |
| E2 depletion | 10 | [−0.0585, 0.1170] | [−0.0878, 0.0585] |
| E2 depletion | 11 | [−0.0580, 0.1159] | [−0.0580, 0.0869] |

The registered excursion detector reports zero. A broader review scan also found **no chunk with multiple threshold transitions in its sampled path**, for either threshold on any row in W‴, J or J2.

The remaining limitation is substantive. These are backward-Euler network samples under prescribed chunk-level inflow and exchange forcing, with the solver’s availability treatment. The observation is meaningful for that algorithmic path. It does not recover the host’s continuously evolving forcing, eliminate coupling lag, or certify a continuous-system or physical crossing time. Nor does sampling alone exclude an excursion between two network substeps. See [solver.py:137](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/solver.py:137) and [coupler.py:1110](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1110).

J2–J’s 57 raw paired brackets are also within b/3. However, **15 fail the b/4 resolution requirement when the comparison budget is reduced to b/3**; their maximum width is 0.287642 of that reduced budget. The registration deliberately excludes these events from “settled,” and the implementation uses `resolution=False` for that report. That is consistent, but it must remain a descriptive bracket result, not an additional localization-qualified settlement pass.

**Action:** Keep the event categories. Qualify “the events decide when they are located” as a statement about the sampled represented path, add J2’s chunk-end continuity result, and explicitly label the reduced-budget J2–J report as exempt from the localization-resolution test.

## 5. The event reader has untested defects that must be fixed before reuse

**Priority: high for reuse; no change to the landed categories.**

Three concrete problems remain.

**The b/4 rule has an undocumented exception.** The registration says a pair decides only when its width is at most b/4. The implementation exempts `"resolved beyond budget"` from this restriction. See [prereg:198](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-10-30-W4b-2j-joint-inner-arm-prereg.md:198) and [w4b2j.py:161](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2j.py:161).

Review diagnostic: with b = 0.01, both steps 0.002, and detection times 0.22 and 0.20, the width is 0.004, exceeding b/4 = 0.0025, yet the function returns `"resolved beyond budget"`. The raw interval indeed establishes an exceedance, but the registered additional resolution condition prohibits a decided label. The distinction should have been registered, not silently implemented.

**`m43_check` validates endpoints, not the interior path.** It accepts an interior NaN storage sample and an interior timestamp preceding the chunk start. I demonstrated both by perturbing copies of the landed arrays in memory. See [w4b2j.py:77](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2j.py:77).

The landed interiors are valid, so this does not overturn their readings. For future use, however, an endpoint-only check is insufficient evidence that an event grid is usable. Require finite samples, valid dimensions and offsets, ordered times within each chunk, and consistent step lengths, including any claimed extra truncated step. Make event readability depend on that validation for **each arm**; it need not become a physical acceptance condition.

**Incomplete runs can crash the event reader.** `_run_part` calls `_located_run` before using the endpoint read status to exclude unavailable events. `w4b2r.events` unconditionally indexes t_a and t_b. A stopped series missing either boundary raises `IndexError`, rather than producing the registered unread result. See [w4b2j.py:596](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2j.py:596).

A related boundary case is an onset at the initial sample: `dt_before` returns `t[0] - t[-1]`, a negative interval. For `[0, 0.1, 0.2]`, it returns −0.2. The current runs start dry, but a general locator must define initial observation/censoring explicitly. See [w4b2v.py:346](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2v.py:346).

Finally, `excursions` detects discrepancies in the registered **first events**, not every subsequent threshold excursion. A synthetic path with an already-observed onset followed by an internal down/up excursion returns no excursion. That is compatible with its narrow documented algorithm, but not with an unrestricted interpretation of “no excursion.”

**Action:** Fix the resolution-rule mismatch, incomplete-run handling and initial-sample interval; strengthen M43 validation; and state the excursion detector’s scope. Preserve the landed outputs and document that none of these counterexamples occurs in them.

## 6. U1–U10 provide useful coverage, but do not establish all the advertised guarantees

**Priority: medium.**

The tests are not broadly vacuous. U1 compares results, records, checkpoints and final states. U2 explicitly asserts that a halving occurred. U3 exercises analytic crossings, censoring and a hidden first onset. U5 checks actual argument forwarding. U8 checks arithmetic and both trigger routes. U9 checks launch refusal and deviation forwarding. See [test_w4b2j.py:62](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2j.py:62).

The material gaps are:

- **Full selected-path identity:** U1/U2 check path endpoints and counts, but do not independently identify every sample of the selected solve. A wrong interior path with matching endpoints could pass. Use distinguishable solver results across evaluations and halving attempts.
- **Terminal checkpoint:** U2 enables `final_checkpoint=True` and collects checkpoints, but never asserts their terminal key, time or state. Removing the terminal callback could leave this M43 test passing. See [test_w4b2j.py:104](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2j.py:104).
- **Correction paths:** The mocks enable correction, but the M43 tests do not assert which correction branches actually occurred or compare the selected full path on them.
- **Unequal event grids:** U4’s end-to-end pair uses 200 substeps on both sides. It does not directly protect the requirement to use each run’s own step on unequal or nonuniform grids.
- **Reader boundaries:** There is no end-to-end stopped/unread event case, initial-sample onset, malformed interior grid, or wide “resolved beyond” case.
- **Historical schema compatibility:** U6 used equal synthetic M40 definitions and missed the exact archive incompatibility that failed W‴.
- **Amended-gate coverage:** U10 checks the new comparator, immutable re-read and `_w3_passed`, but does not exercise every downstream stage with amended-record precedence. U7 directly exercises EJ, not stage E. E’s reliance on EJ’s stored gate is reasonable under immutable stage provenance, but the advertised “every consumer” coverage is broader than the test.
- **Count semantics:** U10 lacks a failed truncated attempt and permits the fractional-count hole described above.

The archived B results are consistent: U1–U9 pass; the network suite has 696 passes and two expected failures represented as skips in JUnit; the cases suite has 207 passes. Both skipped XML entries are `pytest.xfail`, so “the registered skip and xfail” is imprecise.

U10’s subsequent ten-test pass is stated in the implementation commit and record. B’s archived JUnit naturally contains only nine tests; I did not find a separate U10 result artifact in the named package archive.

**Action:** Add focused behavioral tests for these cases, including a small old/new `march_fields` compatibility test independent of a native run. Do not treat a tests-first commit or a large suite count as evidence for untested invariants.

## 7. The prediction scores are legitimate conditional scores, with one attribution caveat

**Priority: medium.**

The scorer reproduces the archived results exactly. See [w4b2j.py:706](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2j.py:706).

| Prediction | Review reading |
|---|---|
| P1 | Hit: B passes |
| P2 | **Miss:** the original §3.1 gate fails |
| P3 | Hit under §8-2: J reaches t_b, accepted, unflagged, no rung-2 chunk |
| P4 | Hit under §8-2: J’s comparable OBS items are within budget |
| P5 | Hit under §8-2: maximum interaction is 0.085797 b |
| P6 | Hit under §8-2: 0.878586 b exceeds the trigger’s b/2 threshold |
| P7 | Hit for the numerical “not settled” condition |
| P8 | Hit under §8-2: all 57 both-observed J–W‴ pairs decide |
| P9 | Hit under §8-2: all 15 named pairs are within budget |
| P10 | Hit for the registered first-event excursion check |

P2 is correctly kept a miss. P3–P10 were not rewritten after observing J: the gate amendment occurred first and did not change their thresholds or outcome definitions. It is reasonable to score them under that amendment, provided the distinction remains visible. They are not evidence that the original unamended protocol passed.

P7 deserves a qualification. The registration says “J2 reads ‘not settled’: **the host’s step** still moves the depth rows…” The scorer tests the numerical outcome only. J2 changes three controls, so the host attribution remains a hypothesis. The record acknowledges this elsewhere; the prediction table should do so too.

**Action:** Retain the scores, label P3–P10 as conditional on §8-2, and label P7’s host explanation untested. Do not summarize the package merely as nine successful predictions without the failed-gate context.

## 8. Conduct is consistent with the disclosed deviations; some historical claims remain documentary

**Priority: medium.**

The commit and stage chronology supports the critical ordering:

| Event | Recorded local time |
|---|---|
| M40 correction `a3546f7` | 08:23:40 |
| W4b-2j registration `3c03850` | 08:24:35 |
| Battery deviation `17f8839` | 09:13:53 |
| B starts | 09:13:58 |
| W‴ finishes with failed gate | 10:11:56 |
| J refuses the failed gate | 10:11:57 |
| Deviation 8-2 `eb48f3c` | 10:33:49 |
| U10 commit `0eec5f1` | 10:34:22 |
| Implementation `cf01aa8` | 10:36:57 |
| W3g re-read | 10:36:57 |
| J starts | 10:44:20 |
| EJ records the trigger | 11:02:37 |
| J2 starts | 11:02:38 |

The implementation commit and re-read share a one-second timestamp; these artifacts alone do not resolve their subsecond order. They clearly precede J. The test commit precedes the implementation commit.

[The refusal log](/Users/arik/parflow-runs/w4b2j/stage_J_refused_gate.out:1) shows an actual refusal behind the original gate. The original W3 JSON remains failed; the amended result is in a separate JSON. All three run records have `moved_aside: null`, and the observed directory layout is consistent with fresh runs. The write guards support the immutability practice, although present files cannot prove that no historical rewrite ever occurred.

All six launch records carry `deviation: "8-1"` and battery snapshots:

| Stage | Start charge | End charge |
|---|---:|---:|
| B | 92% | 74% |
| W‴ | 74% | 70% |
| J | 68% | 62% |
| M_J | 62% | 62% |
| J2 | 62% | 52% |
| M_J2 | 52% | 51% |

The battery exception was committed before B and applies to the subsequent launches. The power gate and CLI forwarding are present. These snapshots support the stated launch conduct; they are not continuous monitoring.

The stopped AC-waiting launcher is reported in the record. I found no separate launcher artifact in the named archive that independently establishes its termination before any launch. The stage chronology is consistent with the account; I found no contrary evidence.

The serial walls are useful observed costs. They do not establish that a half coupling schedule “doubles” J2’s wall time. With common physical inner controls, total inner work need not double, while restart overhead and realized histories change. See [record:171](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2j_joint_inner_arm__2026-10-30.md:171).

**Action:** Retain the disclosed conduct account and distinguish archived evidence from reported launcher history. Label future wall costs as estimates. Preserve commit provenance and test/launcher output explicitly in subsequent packages.

## 9. Register a bounded host-step package next, with a residual and joint-check requirement

**Priority: high.**

The record’s options are reasonable pathways, but neither J2 nor a cheaper host-only setting is qualified by these results. The largest J response suggests the host is the first control to investigate; it does not establish that the host carries J→J2.

I recommend the following next registration.

1. **Fix the reader defects first and freeze the diagnostic schema.** Preflight every intended archive identity against the actual source archives before registering it. Preserve the existing JSONs; any re-read belongs in a versioned supplement.

2. **Run the two proposed host-only arms on K_fo.** Use J’s radial fraction 1/128 and 40 network substeps, with host caps `rnd(ΔK/16)` and `rnd(ΔK/32)`. Keep the tolerance, interface loop, construction, forcing, schedule and initial condition fixed. Retain M40, M43, meters and terminal checkpoints.

3. **Register the comparisons that answer the question.** The first host-only arm minus J measures that host-cap change at J’s other settings. J2 minus that arm measures the combined remaining radial/network refinement at the same host cap. Report both signed vectors and their locations, without turning ratios into causal fractions.

4. **Require a full-trajectory decision.** Score all 1,640 comparable items, closures and events, including every unread or changed censoring state. Carry forward the eight settlement failures, all 22 J2 exceptions and all 15 named depletions explicitly. Do not select the control using only the eight limiting depth rows.

5. **Do not infer a cheaper qualified combination from separate small differences.** Predefine the residual budget and a joint finer confirmation at the setting proposed for use. In particular, small host-only and radial/network differences do not guarantee their joint effect at the next host level. If the second host arm still fails the settlement screen, it is another candidate—not automatically “the settled setting.” Specify the stopping rule and any conditional confirmation arm before running.

6. **Keep event settlement separate and honest about resolution.** A pair can pass the ordinary event budget while failing the tighter settlement-resolution requirement. Do not disable that check merely to obtain an event-settlement pass. Either retain a clearly descriptive report, as registered here, or define and verify sufficient event resolution prospectively.

After that, the coupling package still needs the requirements already identified in W4b-2i review §8 and [this preregistration:260](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-10-30-W4b-2j-joint-inner-arm-prereg.md:260):

- Physical inner-step targets tied to the **common coarse intervals**, preserved across schedules.
- Explicit rounding, starts, carries, forcing boundaries and terminal truncations, with realized histories archived.
- An inner refinement check on the finest intended schedule.
- One host tolerance across compared arms, with its sensitivity checked on the intended fine configuration.
- A restart diagnostic that states how host state, source integrals, pending transfers and bookkeeping survive subdivision; matched restart boundaries for a coupling-specific comparison.
- Coarse→half and half→quarter comparisons if claiming a refinement trend.
- M43 on every arm, with validated event grids and the same registered decision rules.

Proceeding directly to the coupling package at J2’s physical controls is also defensible if its registration treats J2 as an **unqualified working candidate** and makes the fine-schedule inner check decisive. It should not claim that the inner problem has already been settled.

**Action:** Prefer the bounded host-step package, including the complementary residual comparison and a prospective joint-confirmation rule. Retain the coupling package’s qualification requirements regardless of which route is chosen.

## Verification performed

All work was read-only. No file was modified, created or deleted; no commit, ParFlow launch, replay launch or coupled run was performed.

Using the repository’s `.venv/bin/python -B` with import paths for `network/` and `parflow/cases/`, I:

- Confirmed HEAD `6eeec42dc7b8a89f4e81b383f45361fdc7079370`.
- Inspected the registration, both deviations, predecessor review integration, relevant commit diffs and U1–U10.
- Reproduced W‴’s original identity failure and amended pass, including records, series, checkpoints and native files.
- Reproduced W″–W′ identity, W″’s complete M40 gate and the additive surrogate in the review supplement.
- Reconciled M40 and checked M43 for W‴, J and J2; compared all 243 checkpoint boundaries with their booked series.
- Recomputed both acceptance records, all 3,600 OBS records, categories, package readings, interaction, trigger and settlement result.
- Recomputed located and chunk-end event readings, all named items, censoring and widths; independently scanned the sampled threshold transitions.
- Rebuilt both meters from their archived native outputs: all **160 chunks**, saved meter arrays, M-I1 and M-I2 reproduce. M-I1 has exact final-pressure equality; maximum M-I2 term discrepancies are approximately \(1.48\times10^{-15}\) and \(1.18\times10^{-15}\,\mathrm{m^3}\).
- Checked native totals, accepted step tables, all 813 evaluation decks’ host caps/start bounds, rung records and submodel step totals.
- Recomputed all ten prediction scores.
- Read the archived JUnit results and directly exercised the read-only pure U3, U4 and U8 functions.
- Exercised in-memory counterexamples for the count exemption, M43 interior validation, localization resolution, initial-time intervals, incomplete event series and excursion-detector scope.

The landed numerical categories stand. The corrections concern protocol interpretation, unsupported wording and reader behavior that must be repaired before the package is reused.