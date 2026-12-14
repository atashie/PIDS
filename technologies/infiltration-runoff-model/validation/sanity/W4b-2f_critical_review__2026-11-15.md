**Do not accept** as the claimed completion and enforcement of the registered contract. The accounting numbers largely reproduce, but E1 still accepts invalid evidence, mandatory gates remain inoperative, and R2 is incomplete. Preserve attempt 1 as historical evidence; the review disposition should be **“incomplete (E1)”** pending a corrected, newly bound archive-only result.

**1. [P1] E1 does not enforce O1–O16 by content.**

The checker is substantially narrower than the fixed contract. It checks some shapes and identities correctly, but still trusts declarations and stored maxima. It does not independently validate window values/extrema, host-book sums, the required host-chunk population, common-step cardinality, row shares, or all required states. O12 and O16 have no corresponding completeness checks. O13 checks arm counts and lengths, but not the presence of comparison outputs. See [contract_check:1876](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:1876), [window checks:1944](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:1944), [host checks:1961](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:1961), and [T_c check:1997](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:1997).

**Review diagnostic D1:** I called only `contract_check`, using in-memory copies of the landed payload and freshly recomputed OBS lists. All nine corruption cases returned `complete=True`, with no findings:

| Corruption | Result |
|---|---|
| All C_id `eps_step` values replaced by NaN | Accepted |
| An interior M46 offset changed to zero | Accepted |
| All L_HC row storage shares replaced by 123 | Accepted |
| One total share changed by `1e-7` | Accepted |
| A window trajectory changed by 100 L and its extremum to 999 L | Accepted |
| C_id’s declared host-chunk list emptied | Accepted |
| Every common-step domain-book array removed | Accepted |
| All comparison T_c outputs removed | Accepted |
| An invalid half state inserted and R removed | Accepted |

The total-share check also uses `np.allclose` without `rtol=0`; its default relative tolerance exceeds the registered absolute `1e-12` allowance. Row shares receive shape checks only. [w4b2p.py:1931](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:1931)

There is an actual output omission: Z6’s recomposition records and Z10’s half records contain no tolerance field, despite O14 requiring every gate’s tolerance. The O14 checker never examines these gates. The record’s claim that S recomputes the complete contract therefore overstates the implementation. [record:69](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2f_completion__2026-11-15.md:69)

**2. [P1] Z6 and the required Z10 population are not operative E1 gates.**

The parent requires Z6 on every comparison and Z10 on all 59 C_S halves. `Z["pass_"]` includes arm and pair flags, but excludes halves; E1 consumes that aggregate without separately requiring Z6 or those 59 half states. [parent prereg:678](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-13-W4b-2p-pathway-prereg.md:678), [aggregate:1204](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:1204), [E1:2139](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:2139)

**Review diagnostic D8:** On independent in-memory variants:

- Setting L_HC’s boundary Z6 recomposition to failing left E1 passing and the decision “supported.”
- Making required half 0 unread left E1 and E4 passing and the decision “supported.”

There are **13 required C_S halves outside E4’s phase populations**, so E4 cannot substitute for the missing E1 check. The actual archive’s halves and recompositions pass; this is a consequential enforcement defect under other data.

**3. [P2] R2 does not implement §9-6, and 4,274 is an incomplete difference tally.**

R2 omits specified comparisons, including boundary row fates, capture splits, dense mapping records, half labels, per-arm regimes, and most individual gate states/maxima. Iterating current boundaries cannot detect a deleted boundary; missing host arrays are explicitly skipped. Any changed fate is accepted as an expected correction without checking whether the restored rule explains it. [R2:2047](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:2047), [fate handling:2083](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:2083), [host/gate comparison:2115](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:2115)

**Review diagnostic D2:** R2 still reported “no unexpected difference” after each of these separate in-memory changes: deleting a boundary, changing a capture split by 1 L, inserting the fate `"invented"`, deleting a baseline host array, and changing a dense mapping label.

**Review diagnostic D3:** The reported 4,274 reproduces for R2’s selected population: **4,176 dense row-V fates plus 98 OBS fates**. However, R2 omits:

- **236 changed L_QH boundary row fates:** 118 V and 118 Ex.
- **8,166 changed dense-mapping fate occurrences:** 88 S_HC and 8,078 S_QH.

These additional changes are consistent with the permitted restoration, but disprove the claim that R2 compares and counts every registered value. “2 classifications” means two comparison groups, L_KQ and L_TQ—not two individual classification values. Correct the scope and counts in [record:19](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2f_completion__2026-11-15.md:19) and the description of what changed at [record:101](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2f_completion__2026-11-15.md:101).

**4. [P2] The fail-closed amendments are only partially implemented.**

The important repairs to missing timestamps, accepted rates, clips, duplicate records, Z4 aggregation and Z11 suppression are present. Remaining holes include:

- Retained vectors are accepted with **at least** 19 entries, rather than exactly 19; contact books lack a one-dimensional shape requirement. Only the first 19 entries are checked. [w4b2p.py:637](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:637)
- Z8’s finite-value scan excludes `dom_osum`, `dom_src` and `dom_rain`, although these feed the required host outputs. [w4b2p.py:844](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:844)
- `half_books` checks piece 0’s time and duration, but not piece 1’s corresponding fields. [w4b2p.py:1083](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:1083)
- The Z11 source check detects the absence of a `supply` keyword but does not establish the other registered condition: that `Coupler.supply` defaults to `None`. [w4b2p.py:178](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:178)

**Review diagnostic D7:** The retained-field validator accepted 20-entry vectors and 19×19 books. Z8 still passed when each of the three omitted domain fields was independently replaced by NaN.

**Review diagnostic D15:** The actual retained records have correct cardinality, unique chunk identities, finite required values, attempt 0 and `on_limit="flag"` on all six arms. The absent halving fields correctly use the registered producer default. These latent defects do not establish corruption of the landed inputs.

**5. [P2] Binding improved substantially, but §9-5 is not fully satisfied.**

Current integrity is good. **Review diagnostic D11:** all **14,688 scientific-input hashes**, all **10 predecessor edges**, L’s array digest, all **65 closure hashes against build commit bd0ef70**, and all six frozen review-document hashes matched. The historical f194d5e driver also matches attempt 3’s bound source.

The remaining discrepancies are specific:

- Generated reads are admitted by basename anywhere below the output directory, using one global allowlist—not an exact, stage-specific path list.
- B’s discovery JSON and JUnit XML have no recorded digest edges.
- Later stages compare environment versions but retain only read counts, not their distribution-version records or lists of unmapped environment files.
- `_verify_B` pauses recording around closure hashing, beyond §9-5’s expressly limited pause scope.

See [read admission:2779](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:2779), [environment handling:2754](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:2754), [B record:2971](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:2971), and [pause:2847](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:2847).

**Review diagnostic D13:** Path-only probes for `nested/W4b2f_L.json` and `nested/W4b2f_B_tests_junit.xml` were admitted. Neither path was created or opened.

**6. [P2] Q scoring does not enforce the registered dependency table or mixed-outcome rule.**

`score_q` largely trusts clause states rather than checking each clause’s prerequisite Z evidence. Q6 applies the all-arm Z7 dependency to residual clauses but not arrival clauses. E4 becomes wholly unscored when any phase is unavailable, even if another phase has an evaluated failure. Missing windows also disappear from Q6’s clause population. [w4b2p.py:2273](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:2273), [w4b2p.py:2293](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:2293)

**Review diagnostic D6:**

- With H’s Z7/arm prerequisite marked failed, Q4’s E3/E5/E6/E7 remained hits and all 20 Q6 arrival clauses remained hits.
- An evaluated FW failure combined with an unread filling half yielded E4 “unscored”; §9-8 requires “miss.”

The corrected P aggregation helpers are useful, and the actual Q scorer reproduces the archived six hits. That does not validate its unavailable-evidence behavior or rescue Q3/Q5’s completion claims.

**7. [P2] The tests are useful and honestly distinguish several test levels, but do not meet the registered matrix.**

The archived JUnit contains **200 passes, zero failures and zero skips**. F2 genuinely rewrites the array digest and asserts that binding passes before testing content rejection. The toy workflow is accurately described as `make_B_record` followed by G–S. [test_w4b2f.py:4](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2f.py:4), [content tests:98](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2f.py:98)

Nevertheless:

- The expressly prohibited assertion **still exists**: `b >= floor or b < floor`. It verifies no expected budget or unit. [test_w4b2l.py:689](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2l.py:689)
- F8b deletes only G→B, not every digest edge. Toy setup clears `FROZEN_REPO`, leaving the frozen review-document perturbations uncovered. [F8b:351](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2f.py:351), [setup:541](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2p.py:541)
- F12 tests aggregation and P helpers, not each Q dependency. [F12:539](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2f.py:539)
- TI_F2 reaches the named mapping states, but does not test their downstream inventory/scoring effects. Its fixture comparison samples one item per population. [TI_F2:594](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2f.py:594)
- R2 tests lack actual deletion coverage; the toy baseline is produced by the corrected driver itself. [F11:509](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2f.py:509), [baseline:459](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2p.py:459)
- Registered coverage remains absent for every required-field mutation, overlong/multidimensional retained arrays, all Z11 evidence rows individually, `over_total` aggregation, all output omissions, nonzero residual-prefix arithmetic, and common host-book prefixes across H’s fine-chunk boundary.

The T_c “direct arithmetic” test compares sorted outputs with E; it is not an independently constructed expectation. [test_w4b2f.py:462](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2f.py:462)

**8. [P2] Unit coverage passes mechanically, but one physical unit is wrong.**

**Review diagnostic:** all six archived JSON records pass the numeric-path checker, and all 2,697 arrays receive a unit assignment. Mixed numeric/null lists are handled.

However, `arms.*.z4.sh_max` and its tolerance are assigned **dimensionless ratio**. They are removal-to-capture booking discrepancies in **m³**. [unit table:2584](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:2584), [quantity definition:375](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2l.py:375)

Attempt records now include power information, including unreadable-power errors. That repair is present; this successful attempt contains no failure record with which to verify it retrospectively.

**9. [P3] Costs do not satisfy the “every stage” promise, and “bytes read” is misleading.**

B has **no `cost` record**. Its call to `_stamp` omits the recorder, despite B being the longest stage. [w4b2p.py:2977](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:2977)

`bytes_read` sums each recorded file’s size once. It is neither actual I/O nor complete hashing traffic; repeated reads and paused directory scans are excluded. **Review diagnostic D14:** the 16 registered directory digests cover **857,063 files / 29.184 GB**, whereas G reports **1.270 GB**. L’s cost/end stamp also precedes array serialization and final hashing. [cost implementation:2807](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:2807), [L finalization:3177](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:3177)

Keep the reported numbers, but describe their measurement scope accurately and supply B’s missing metrics.

**10. [P3] The substantive accounting result survives substantial independent verification.**

The restored fate rule and nonzero-denominator share rule are correctly implemented; carry floors remain unchanged, and L_KQ/L_TQ lose their classifications. [fate/carry rules:377](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:377), [shares:1243](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:1243)

**Review diagnostics D3–D5, D9–D12 and D16:**

| Quantity | Verification result |
|---|---|
| Shared numeric arrays versus attempt 3 | Exact equality |
| M46 residuals and chunk-local prefixes | Independent reconstruction agrees exactly; maximum prefix ≈ `4.49e-14 m³` |
| Capped/uncapped exchange | Maximum reconstruction difference `1.23e-16 m³` |
| C_id / H capped exchange | `24.301652 / 23.553958 L` |
| C_id / H total exchange | `187.537619 / 186.371963 L` |
| Dense total/row shares and fates | Zero discrepancies under the registered floors |
| Twenty windows | Trajectories, increments, sample identities and signed extrema match |
| Window arrival recomposition | About `1e-14 m³`; well below `2e-10` |
| Host paths | All six arms × 31 selected parents match raw meters/checkpoints |
| Common C/H host ends | 162 in ten parents; all row/domain books match exactly |
| T_c | All 48 endpoints agree with independent raw sums within `8.33e-16 m³`, and E within `1.11e-16 m³` |
| L_QH fine readings | 161; checked book differences agree within `9.69e-14 L` |

Independent counts reproduce E3–E8’s substantive evidence: E4 **17/18, 15/15, 13/13**; L_HC outlet carry **11/15 boundaries and 9/13 chunks**; L_QH **12/15 and 10/13**; row-18 peak shares **0.62488 and 0.52229**. L_RC’s maxima are **0.00349450 L** at boundaries and **0.00346538 L** internally.

The dense/OBS fate totals and fed shares in the record reproduce. Its cautions about sub-floor supply differences, correlated populations, informed phases, mixed P labels and the exact outlet margin are appropriate. What fails is the stronger claim that this package has completed and enforced the acceptance contract.

**11. [P3] §8-1 is a legitimate disclosed build adaptation, with limits on what its conduct claims establish.**

History supports registration/amendment before tests, tests at ea9dfd1 before implementation, and the build note committed before B. Moving T20 to the new contract checker and removing the unused inventory checker are appropriate implementation changes.

TI_F3 is an explicitly disclosed engineering rehearsal. Its code computes S but neither asserts nor displays a particular scientific decision; the archived B JUnit records one invocation lasting **111.098 seconds**. This does not, by itself, compromise the registration. [build note:202](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-14-W4b-2f-completion-prereg.md:202), [TI_F3:623](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2f.py:623)

“Outputs removed unread” needs precise wording: the test **opens the JSON outputs and inspects units, completeness and binding**. The defensible claim is that the scientific decision was not displayed or used as an assertion. Private inspection history and deleted development outputs cannot be independently established.

S’s “unread (error)” handling is acceptable only when required-output failures reliably make E1 incomplete. Currently they do not: missing R can pass the contract and become an unread qualifier after the decision. The build note’s blanket assurance therefore needs correction. [S handling:3275](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2p.py:3275)

**12. [P2] The package is not yet ready to serve as the completed prerequisite for Arik’s timing-intervention call.**

Repair E1 and mandatory gates first, then R2, binding/scoring, tests, units and cost reporting; reconcile the record against a newly bound result without rewriting existing attempts or changing scientific rules.

A subsequent intervention registration must carry:

- Frozen phases, full denominators, signed shares, **1/3 carry threshold**, exact **2/9 L total and 0.1/9 L row floors**, and the **9/13** outlet margin.
- Complete OBS/dense populations and directional definitions; historical P11/P12 misses; restored but weak sub-floor fates; mixed P behavior after filling.
- Explicit C/H controls, stated Q/restart roles, C′’s physical inner-step ceilings, and separation of timing changes from refinement, tolerance or floor changes.
- Capture’s availability only after the host solve; ownership of time, pending/delivered water and booked sources; conservative rowwise accounting; iteration, convergence, failure and complete rollback semantics.
- First wetting, cap transition 30–31, onsets 34–37 and 50–53, named peaks, all four windows, rain-off/dry-out and odd halves; event censoring, residual growth, I_Q/T_Q/restart limitations and W4b-2l’s unchanged qualifiers.
- Success criteria for improving named observables, rather than reproducing an accounting classification or selecting H/Q on cost alone.

These obligations follow the existing carry list. [W4b-2p record:394](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2p_pathway__2026-11-14.md:394)

## Verification performed

- Read the completion preregistration and amendments, prereg review, completion record, relevant parent rules, integrated parent record and both landed reviews.
- Inspected the corrected driver, inherited readers, relevant producer/flow-law code, both test suites and the inherited tautological assertion.
- Read attempt-1 records, arrays, JUnit and stage-log summaries; attempt-3 reference records/arrays; and relevant W4b-2u/W4b-2l inputs.
- Ran read-only diagnostics with repository-root `.venv/bin/python -B`: independent numerical reconstruction, hash verification, content/scoring probes on in-memory copies, and git history/status inspection.
- Did not repeat the 857,063-file directory-digest traversal. Did not execute tests, package stages, ParFlow, replay, meters or coupled runs.
- Confirmed HEAD `d8ba404`, zero tracked changes, and build HEAD `bd0ef70` across all five successful stage records.

**No file was modified, created or deleted. No commit was made.**