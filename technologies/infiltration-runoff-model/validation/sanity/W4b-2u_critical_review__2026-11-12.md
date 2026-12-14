# W4b-2u critical review — the coupling interval at C′

**Reviewed:** the W4b-2u package at commit `c2049c4`  
**Date:** 2026-11-12

## Recommendation

**Accept with corrections.** The archived numerical evidence supports the post hoc reading: **the 80-chunk interval is too coarse at C′ for the named storage, depth and outlet observables; the change is coupling-led under the registered convention; there is no decreasing-trend claim; localize first, with no schedule chosen.**

Do **not** accept the accompanying assertion **“complete; no open audit.”** Several requirements added during the preregistration review were not implemented, the machine-readable scoring mixes the registered and post hoc branches, and there are additional reader and shared-code defects beyond §8-8. The most consequential numerical reporting error is I_Q’s location: its exceedances extend into parent chunk 75.

The corrections below can be made through a separately named archive-reading supplement and targeted tests. I found no reason to rerun the six coupled arms to establish this package’s numerical reading. The registered outcome remains **“incomplete (I)”**; neither amendment turns it into a registered success.

### 1. [P1] “Complete; no open audit” contradicts the amended registration

The record’s decision table declares the post hoc package complete. That is stronger than the implementation supports. [Record:37](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2u_coupling_interval__2026-11-12.md:37)

The following required outputs are missing or incomplete:

- **Boundary diagnostic:** saturation, storage, cumulative host residual, cumulative exchange/outlet/spill/return books, and the host totals at matched half boundaries. `boundary_diag` reports pressure, pond, pending delivery and source/runoff totals; the half-boundary reader reports pressure only. Its first-nonzero test is an absolute `1e-12`, whereas §9-11 specifies a relative test. [Prereg:687](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-12-W4b-2u-coupling-interval-prereg.md:687), [w4b2u.py:1091](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2u.py:1091), [w4b2u.py:2107](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2u.py:2107).
- **Time-local envelope:** §9-9 requires it beside the all-time envelope. Only the latter is produced. [Prereg:655](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-12-W4b-2u-coupling-interval-prereg.md:655)
- **Population reporting:** the required ratios by observable and full sign/count reporting are replaced by pooled ratio summaries. The populations are also constructed after Q − H has been computed, contrary to the registered ordering. Their selection formula does not use Q − H, so I found no numerical selection bias from this ordering defect. [Prereg:669](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-12-W4b-2u-coupling-interval-prereg.md:669), [w4b2u.py:2070](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2u.py:2070).
- **Dense split identity:** E checks the 1,640 OBS items, not the required dense samples. **Review diagnostic:** all 128,040 dense quantity/sample identities pass the registered tolerance; the largest raw arithmetic discrepancy is `8.88e-16`. The missing check does not conceal a discrepancy here. [w4b2u.py:2170](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2u.py:2170)
- **Events against W‴:** E stores status summaries, not each run’s full located-event times and brackets as the record claims. The six inter-arm comparisons do retain their event descriptions. [Record:182](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2u_coupling_interval__2026-11-12.md:182), [w4b2u.py:2217](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2u.py:2217).

Under §9-7, an unread required diagnostic opens an audit without changing a readable raw screen. That is the appropriate distinction here. [Prereg:630](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-12-W4b-2u-coupling-interval-prereg.md:630)

**Correction:** retain the numerical row, mark the reporting/audit layer incomplete, and supply the missing outputs in a named supplement. Do not overwrite E or silently redefine “complete.”

### 2. [P1] The binding and decision code can certify evidence whose required dependencies are missing or inconsistent

The expanded binding requirement explicitly identified the inherited problem of skipping absent files. The new `generated_inputs` still does that. It omits important producer records and native evidence, including I2 itself, the incremental streams, and the complete N and meter-replay inputs. The summary verifies whatever input dictionaries happen to be present; an absent or empty dictionary contributes no failure. It then copies E’s decision without reconciling that decision with the current eligibility records. [Prereg:769](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-12-W4b-2u-coupling-interval-prereg.md:769), [w4b2u.py:1305](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2u.py:1305), [w4b2u.py:2370](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2u.py:2370).

**Review diagnostic:** in an entirely in-memory exercise of the real summary path, with source/provenance validity held constant and saving intercepted, changing I2’s `pass_` to false left `binding.pass_ = true` and E’s copied `complete = true`; only the separately scored post hoc P3 changed. The producer record is not adequately bound or reconciled.

There are related defects in how missing evidence is handled:

- If both schedule screens pass but I_Q and T_Q are incomplete, `decision_u` can emit the “pass” row and say the inner steps and tolerance pass. Its `complete` flag is false, but the substantive sentence is still wrong.
- Missing validity entries are not consistently treated as a validity failure.
- `margin_map` accepts whatever contributors are available. One readable contributor can produce a “beyond envelope” classification even when another of the four required contributors is unreadable on that observable/row.
- The archived dense comparator checks should explicitly carry their validity and strict-M43 gates; `_twin_side` currently relies on defaults in that path.

These are reproducible handling defects, not evidence that the actual six comparisons used missing contributors. I independently found the actual contributing archives readable and their strict M43 checks passing. [w4b2u.py:1013](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2u.py:1013), [w4b2u.py:1125](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2u.py:1125), [w4b2u.py:1887](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2u.py:1887).

**Correction:** freeze expected inventories before reading; require every producer and eligibility record; bind those records themselves; reject absent bindings; reconcile summary decisions with their dependencies; and require coverage from all four envelope contributors. Test these failures through the real E/summary paths.

This is a weakness in the guarantee, not evidence of archive substitution. My hash checks found the archived numerical inputs intact. Historical source manifests matched their build commits; the later preregistration edits explain its difference from the B3-era hash.

### 3. [P1] The terminal step is genuine, but the no-solve rule can mask an explicitly reported failure

The actual Q and Q_T behavior is credible and reproducible from the archive:

- Fine chunk 294 books eight `127 µd` steps followed by `2.168404e-19 d`.
- Stage A predicts the ninth step.
- The final KINSOL block has no norm print and reports zero nonlinear iterations and zero function evaluations.
- Booked and replay logs and step tables agree.
- Across all 4,271 coupled native logs, the amended rule converts exactly the six stated blocks: three chunk-294 evaluations in Q and three in Q_T. I found no other conversions.

The local ParFlow source explains this behavior. The stop-time clipping code can assign the tiny floating-point remainder as the next step. KINSOL can then accept the initial guess before printing its normal initial norm. Its optional output counters were initialized to zero before this early return. [solver_richards.c:3210](/Users/arik/parflow/src/pfsimulator/parflow_lib/solver_richards.c:3210), [kinsol.c:608](/Users/arik/parflow/src/pfsimulator/kinsol/kinsol.c:608), [kinsol.c:640](/Users/arik/parflow/src/pfsimulator/kinsol/kinsol.c:640).

“No-solve” should mean **no Newton iteration**, not literally no residual evaluation: `KINInitialStop` calls the function and increments its internal counter. The printed optional counter remains zero on this path. [kinsol.c:1128](/Users/arik/parflow/src/pfsimulator/kinsol/kinsol.c:1128)

For the repaired meter path, the five conditions are implemented by composition: `history_u` applies the text conditions and same-printed-time fallback; `_no_solve_check` checks the actual final step in both booked and replay tables. Equal printed times alone would not establish the fifth condition. [w4b2u.py:1723](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2u.py:1723), [w4b2u.py:1816](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2u.py:1816)

Skipping only the unavailable L2-against-print comparison while retaining reconstructed closure coverage, tolerance agreement, clock checks and the max-norm test is appropriate for these blocks. **Review diagnostic:** independently rebuilding chunk 294’s closures gives terminal `max|F|/fnormtol` of approximately `1.7564e-12` for Q and `1.7566e-11` for Q_T. These are nowhere near the acceptance boundary.

The rule is nevertheless insufficiently defensive. **Review diagnostic:** appending `KINSol return value -1` to an otherwise qualifying final block makes `history_u` relabel it as successful “no solve”; `norms_core_u` can then pass it. A negative `last_dt` is also accepted because the check is only finite-and-below-epsilon. The five stated conditions do not exclude contradictory failure evidence. [w4b2u.py:1734](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2u.py:1734)

**Correction:** reject explicit failure returns and error diagnostics before considering this exception; require a finite positive tolerance and `0 < last_dt < TIME_EPSILON`; preserve the booked/replay step-table and cardinality checks; add contradictory-error and nonpositive-step tests. No actual archived block exhibited this counterexample, so it does not overturn the repaired meter reading.

### 4. [P1] Shared M45 has a real defect when velocity diagnostics are enabled

`faces_top` and `faces_col` contain nested dictionaries of face rates. `_run_split` tries to convert each nested dictionary to `float` and add the two pieces. This raises `TypeError` when those diagnostics are present. Furthermore, these are endpoint rates: adding the two endpoint rates is not the correct coarse-row representation. [parflow_host.py:692](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:692), [parflow_host.py:1037](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:1037), [parflow_host.py:1105](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:1105).

The aggregation occurs outside the rollback `try` block, after temporary rows and attempts have been deleted. **Review diagnostic:** a fake-native exercise using the real nested schema raises after advancing the host, leaving no aggregated row or committed piece rows. No ParFlow process was involved.

The six package runs have velocity diagnostics disabled, so this defect did not change their numerical results. I found no corresponding active-path defect in M44’s realized controls.

**Correction:** retain piece 1’s terminal face rates in the coarse row, retain piece 0’s before-storage quantities, and represent integrated quantities separately where needed. Include aggregation and booking in the atomic rollback region. Add a test with the actual nested diagnostic schema and an aggregation exception. The current M45 tests do not cover this path. [parflow_host.py:1081](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:1081), [test_w4b2u.py:277](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2u.py:277)

### 5. [P2] R_h’s repaired meter is numerically correct; its full registered V contract is not enforced

The M2 aggregation is correct on the actual archive:

- Per-step arrays concatenate in piece order.
- Piece 1’s times are offset by piece 0’s duration.
- Closure maps are summed.
- `resid_ss_meter` and `c_R` are summed as floats.
- The OBS reader selects M2 and reads the 80 coupled-chunk meters, rather than treating 160 native pieces as 160 exchange updates.

**Review diagnostic:** all 3,120 aggregated NPZ arrays reconcile with their piece arrays, and all 80 scalar aggregations reconcile. The registered and M2 numerical meter arrays agree; the repair changes the reading and aggregation completion, not the replayed numerical solution. [w4b2u.py:1619](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2u.py:1619), [w4b2u.py:1689](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2u.py:1689), [w4b2u.py:1849](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2u.py:1849).

However, `piece_identities` is not called by production V. The registration explicitly makes the piece identities part of R_h’s validity. [Prereg:288](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-12-W4b-2u-coupling-interval-prereg.md:288), [w4b2u.py:1108](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2u.py:1108), [w4b2u.py:1913](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2u.py:1913).

**Review diagnostic:** I checked the 270 evaluation pairs, including discarded evaluations: source-field identity, top forcing, duration tiling, piece-1 initial pressure from piece 0’s accepted output, and componentwise source integrals. They pass; the largest source-integral roundoff discrepancy was `3.25e-19 m³`. The 80 coarse ledger rows also reconcile with their booked pieces. Thus R_h’s intervention and V are substantively supported by additional review checks, although E did not perform the complete registered proof.

There is also a latent aggregation defect: a missing middle piece meter can cause its entire chunk to be dropped, shifting subsequent aggregate positions, instead of preserving a `None` at that chunk. [w4b2u.py:1624](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2u.py:1624)

**Correction:** make the full piece contract an explicit V dependency; aggregate by validated chunk/piece identities; preserve missing chunks; reject duplicate, missing and out-of-order pieces. Test the complete fine/piece OBS–meter–V path, not only the helper.

### 6. [P2] The all-evaluation clock inventory still uses the old readers

The booked chains and per-run arithmetic reproduce Stage A. The disclosed H-versus-R_h identity defect is also correctly diagnosed: all 160 physical native pairs have equal seeds and step vectors.

But `_part_u` still calls `w4b2z.evaluations`, which uses the old KINSOL parser and a native-name parser that does not understand R_h’s piece names. [w4b2u.py:2002](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2u.py:2002), [w4b2z.py:573](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2z.py:573).

Consequently:

- E’s Q and Q_T failure inventories each still report **one bad booked block and two bad discarded blocks** after the amendment.
- R_h’s inventory reports no dump retries, although its booked retries include `c0065r2p0a0d1`, `c0071r2p0a0d1`, `c0072r2p0a0d1` and `c0076r3p1a0d2`.
- E’s audit construction ignores this clock inventory’s bad/unread results. [w4b2u.py:2192](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2u.py:2192)

**Review diagnostic:** reading all native logs with the amended rule and their actual final steps leaves no unexplained bad or failed KINSOL block. The defect is in the saved inventory, not an undisclosed native failure.

**Correction:** adapt the all-evaluation reader to `native_name` and `history_u`, validate identities against actual rows/decks, and propagate unread or failing required clock parts into audits. Correct both this inventory and the disclosed H/R_h comparison in the supplement.

### 7. [P2] Correct I_Q’s full location and two smaller numerical details

The record’s **515**, **0.549 b**, and dense-only exceedance are correct. Its location is not. [Record:167](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2u_coupling_interval__2026-11-12.md:167)

**Review diagnostic — all 515 exceedances:**

| Parent chunk | Count | Canonical time range, d |
|---|---:|---:|
| 74 | 484 | 0.258216600–0.274883000 |
| 75 | 31 | 0.275302175–0.277817225 |

The affected quantities are **depth rows 0–9 and depth mean**, and **V_F rows 0–8**. V_F row 9 and V_F total do not exceed b/3. The maximum is `0.5486889566 b`, depth row 0 at `0.264987325 d`.

E saves only the first 300 exceedances; that preview ends at `0.267070625 d`. The record’s range matches the preview rather than the full result. [w4b2u.py:2212](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2u.py:2212)

P10 remains a hit because its registered condition requires an exceedance on at least one of rows 0–8 within the parent-74 window; it does not require confinement to that window.

Two smaller corrections:

- H’s terminal T_c is `329.894787 L`, which rounds to **329.89 L**, not 329.90 L.
- The maximum R_h − C requested-source difference is **0.003494497 L**, or **3.4945 mL**, rather than the table’s 0.004 L under ordinary nearest rounding.

**Correction:** report the complete I_Q window, distinguish the affected depth and volume rows, include parent 75 in localization, and generate extrema/ranges from complete arrays rather than previews.

### 8. [P2] The amendments were properly sequenced, but the recorded chronology is wrong

The diagnosis of gate I is correct. C_id and H32′ have 625 stream lines; all 624 post-header records agree. After the already permitted caller-name exemptions, the only offending header field is `created`. Every other identity part passes.

The numerical identity checks reproduce: 271 iterate records, 63 shared series arrays plus the three expected M44 arrays, 81 checkpoints, 275 native deck/output comparisons and 275 log/step-table comparisons. Independently, the 550 initial/final pressure files checked between C_id and H32′ are byte-identical.

The timestamp exemption was logged before the affected build and launches; the tests precede the implementation; B2 precedes I2; and the fine arms start only after I2 passes. The original I remains failed. Similarly, §8-7, its tests, implementation and B3 precede the three M2 stages and E. Reusing B’s shared-code suite results is justified by the verified unchanged shared files.

The record’s times nonetheless require correction:

| Stage | Archived time, 2026-11-12 |
|---|---|
| A | 17:07:41 |
| N | 17:08:01–17:08:07 |
| C_id | 17:08:28–17:27:38 |
| M_Cid | 17:39:50–17:41:11 |
| I | approximately 17:41:34–17:41:36 |
| B2 | 17:55:03–18:03:28 |
| I2 | approximately 18:03:50–18:03:52 |
| B3 | 18:57:47–19:06:08 |
| M2 Q / Q_T / R_h | start 19:06–19:07; finish 19:13–19:14 |

These replace the erroneous A, N, C_id/M_Cid end, I, B2/I2 and B3/M2 entries. §8-4 also incorrectly says I was written at 17:33. [Record:45](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2u_coupling_interval__2026-11-12.md:45), [Prereg:808](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-12-W4b-2u-coupling-interval-prereg.md:808)

**Correction:** replace the chronology from archive timestamps and preserve the two explicitly post-failure branches. The prose is honest about the amendments; “not run” in the registered column should continue to mean “no evidence admitted under the original gate,” not that the later runs did not physically occur.

### 9. [P2] The prose scoring is defensible; the machine-readable scoring mixes branches

The record’s two scoring columns are the appropriate interpretation:

| Predictions | Registered branch | Post hoc branch |
|---|---|---|
| P1, P2 | Hit | Hit |
| P3 | Miss | Hit through I2 |
| P4, P5, P6, P8, P9, P10, P11, P13 | Not scoreable | Hit |
| P7 | Not scoreable | Miss |
| P12 | Not scoreable | Miss |

But `W4b2u_gates.json` stores a hybrid `predictions` table: registered P3 is a miss while P4–P13 use post hoc E/M2 evidence. `predictions_post_hoc` contains only P3 and the §8-5 note, rather than a complete second scoring with both amendment labels. [w4b2u.py:2311](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2u.py:2311), [w4b2u.py:2353](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2u.py:2353)

**Review diagnostics:**

- P6’s storage change is **+3.841935744 L**.
- P13 has all 13 required brackets. Rows 4 and 16 have `[-0.0038192, -0.0036456] d`; rows 5–15 have `[-0.0037324, -0.0035588] d`. Every upper endpoint is negative, so the hit is supported.
- The record’s statement that all brackets “lie within `[-0.0038, -0.0036]`” is only an approximate summary, not a literal enclosing interval. The exact outer interval is `[-0.0038192, -0.0035588] d`.

The event counts also reproduce:

| Comparison | Within budget | Unresolved | Not both observed | Resolved beyond |
|---|---:|---:|---:|---:|
| S_HC | 45 | 12 | 23 | 0 |
| S_QH | 59 | 0 | 21 | 0 |
| R_RC | 57 | 0 | 23 | 0 |
| R_HR | 45 | 12 | 23 | 0 |
| I_Q | 42 | 18 | 20 | 0 |
| T_Q | 42 | 18 | 20 | 0 |

“No resolved difference beyond budget” must retain the unresolved and censored cases; it is not evidence that all event differences are small.

**Correction:** write two complete, explicitly dependent scoring branches, label the post hoc branch with both §8-5 and §8-7, and correct the bracket wording. Preserve P7 and P12 as misses.

### 10. [P2] The main numerical reading survives; tighten the equality and mechanism language

**Review diagnostic — recomputation of all six comparisons:** the archived maxima and counts reproduce. Every OBS comparison has 1,640 keys; every dense comparison has 3,201 canonical samples and 128,040 quantity/sample values.

| Comparison | OBS maximum / b; exceedance count | Dense maximum / b; exceedance count |
|---|---|---|
| S_HC | 24.898712; **618** — depth row 18, 0.166656 d | 26.621316; **69,658** — depth row 18, 0.152768 d |
| S_QH | 12.810423; **496** — outlet (iv) out total, 0.208320 d | 23.685181; **57,175** — depth row 8, 0.254050 d |
| R_RC | 0.011443; **0** — depth row 8, 0.291650 d | 0.032508; **0** — depth row 18, 0.156240 d |
| R_HR | 24.906319; **618** — depth row 18, 0.166656 d | 26.618633; **69,658** — depth row 18, 0.152768 d |
| I_Q | 0.243178; **0** — depth row 0, 0.291650 d | 0.548689; **515** — depth row 0, 0.264987325 d |
| T_Q | 0.022460; **0** — outlet (iv) out total, 0.208320 d | 0.024082; **0** — depth row 18, 0.148428 d |

The thresholds are b for the first four comparisons and b/3 for I_Q and T_Q. The dense maps have no missing or extra samples; maximum inter-arm time offsets are within the registered tolerance, and no classification is flagged alignment-sensitive.

The all-time envelope also reproduces:

- S_HC: **65,148 beyond**, **5,128 within**.
- S_QH: **52,137 beyond**, **5,534 within**.

The envelope remains a descriptive combination of finite sensitivities, not an error bound or a causal decomposition. [w4b2u.py:2038](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2u.py:2038)

The restart-only result is strong evidence for the registered **coupling-led** label. All 595 OBS population members and all 64,553 dense population members satisfy the coupling-dominance inequality. But “H − R_h equals H − C” is not literally true: their difference is R_h − C, reaching `0.011443 b` on OBS and `0.032508 b` on dense values. The algebraic split identity does not establish equality between its two large terms.

**Correction:** say **“H − R_h reproduces nearly all of H − C under this screen.”** Keep “too coarse” explicitly tied to these observables, budgets and configurations. Holding the inner-step ceilings in physical time does not make the realized inner trajectories identical.

The pending-delivery observation is correctly computed:

| Run | Pending delivery at parent chunk 74’s start |
|---|---:|
| C | 9.891752771 L |
| R_h | 9.891751437 L |
| H | 0.465540802 L |
| Q | 0 L |

The maximum H − C pending difference is `9.426211968 L` at that boundary. The reported pressure maxima also reproduce, including approximately 73.35 m over the domain and 56.44 m at matched half boundaries.

Calling delivery lag a **candidate mechanism** is fair. Saying H and Q “have delivered the capture” needs care: H still has pending delivery, and the schedules have different capture trajectories. This is not a controlled experiment delivering the same 9.89 L parcel at different times.

**Correction:** describe the measured pending amounts and the additional delivery opportunities under finer exchange cadence. Reserve causal attribution until the missing storage and cumulative-book diagnostics close the pathway.

### 11. [P2] “Not decreasing” is correct; the OBS median does not establish an order of convergence

The trend rule is applied correctly to the actual populations:

- OBS: **595 of 595 decreasing**, zero reversing; median ratio `0.500891599`.
- Dense: **60,729 decreasing**, **828 other non-decreasing**, **2,996 reversing**, out of **64,553**.
- Thus **3,824**, or about **5.924%**, are not decreasing.

The dense population fails both requirements: it falls below 95% decreasing and contains reversals. Even a 95% pass would not override the registered zero-reversal requirement. [w4b2u.py:1065](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2u.py:1065)

**Review diagnostic — locations:** the 3,824 members divide exactly as reported:

- 2,848 in parents 62–64 and 68–70, near the forcing switches;
- 972 in parents 73–74, around rain-off;
- four in parent 32.

The broad windows in the record are fair descriptions. The dense ratio median is `0.451735165`, with a maximum about `13.9486`; a pooled median does not override the tails or sign reversals.

The OBS median of approximately one half supports a descriptive statement about the selected endpoint population. It does not establish uniform first-order behavior. **Review diagnostic:** OBS medians by observable differ substantially—for example, approximately `0.1905` for V_F and `0.1914` for depth, versus approximately `0.5048` for P. That is one reason the omitted per-observable table matters.

The cancellation diagnostic also reproduces: 216 OBS members and 32,600 dense members have opposite signs in the restart and coupling terms. This does not make the tiny restart term dominant.

**Correction:** retain “no trend claim,” report the full population counts and per-observable ratios, and describe transition timing as a plausible interpretation of the pattern rather than an established cause. Do not restore an extrapolation or infer a convergence order from 0.501.

### 12. [P2] T_Q supports a tolerance screen at Q; the residual trend limits the next configuration

T_Q passes comfortably: its largest difference is `0.024082 b`, below b/3 and P11’s tighter `0.05 b` prediction. I_Q does not pass the dense screen. Therefore the fine schedule has a screened tolerance comparison but unresolved inner-step sensitivity during dry-out.

I_Q’s failure enters the envelope; it does not invalidate every schedule exceedance. Conversely, the many schedule exceedances beyond that envelope do not prove that inner-step effects are absent.

The residual sequence is real:

- C: −9.551 mL;
- H: −28.934 mL;
- Q: −46.613 mL;
- Q_K: −59.401 mL;
- Q_T: −1.732 mL.

The record’s qualifier that residual grows “with the number of host runs” is too simple: Q and Q_K both have 320 booked host runs, but Q_K has many more accepted steps and a larger residual. [Record:217](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2u_coupling_interval__2026-11-12.md:217)

The evidence is consistent with accumulated stopping-tolerance effects under refinement. It does not establish a universal per-restart law. The ×0.0001 result at Q is a useful candidate for subsequent fine-schedule work, but it does **not** verify ×0.0001 at Q_K or at a future coupling method. A small signed global residual can also conceal cancellation and does not bound an observable’s error.

**Correction:** replace the restart-count explanation with the observed refinement/tolerance dependence; retain P12’s miss; and require residual, closure and tolerance checks at the actual finest configuration used by the next package. Do not call Q or Q_K a selected working schedule.

### 13. [P2] Conduct was broadly acceptable, but several promised safeguards were not fully recorded or implemented

The archived power readings show AC at launch and completion. The five concurrent coupled/meter slots were respected. Coupled-run launch checks had roughly 276–279 GB free, well above the 60 GB threshold. I found no evidence of archive overwrites or moved-aside run directories; the original failed records remain beside the repairs.

The caffeinate diagnosis is credible. The archived launcher commands use `caffeinate -s -i`, while the detector checks parent processes. That cannot reliably detect the documented child assertion “on behalf of” the command. The false provenance flag therefore does not establish an uncaffeinated launch. However, the archives do not contain the complete assertion/process-group evidence promised for every exit. [w4b2u.py:1235](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2u.py:1235), [Prereg:873](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-12-W4b-2u-coupling-interval-prereg.md:873)

The monitor records show no swap growth from the approximately 5.6 GiB baseline. But its inactivity calculation uses `iterates.jsonl` modification time, not the timestamp of the last **chunk commit**. Iteration activity could therefore conceal a no-commit stall. No such 60-minute episode occurred here: the coupled arms themselves each completed in under 37 minutes. The record’s “44% free” statement was not independently recoverable from the preserved monitor fields.

Other gaps against §9-17 are:

- Effective thread settings are not established by recording unset environment variables.
- The disk guard is not consistently applied to every B/N/meter launch.
- R_h’s failed registered meter has only a header record; its traceback is retained in the stage log, but the JSON does not contain a proper outcome/error record.

The scratch build check is acceptable disclosed development work. It preceded formal B, was identified as non-evidence, and was not substituted for a registered arm. P1 is explicitly about the first **formal** B. The disclosed fixture corrections likewise do not invalidate the build results.

The weak point is test coverage: the amended registration required synthetic fine and piece archives through complete reader paths, and failure injection through the real summary path. The supplied integration coverage remains centered on H32′ and helper-level fixtures. That allowed several defects above to pass. [Prereg:754](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-12-W4b-2u-coupling-interval-prereg.md:754), [test_w4b2u.py:1002](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2u.py:1002), [test_w4b2u.py:1164](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2u.py:1164).

**Correction:** distinguish observed compliance from missing instrumentation; repair the commit monitor, effective-thread recording, disk checks and exception records; test actual data schemas and complete consumer paths before reuse.

### 14. [P2] The right next package is localization, carrying the unresolved qualifications forward

“**Too coarse, no trend: localize first; no schedule chosen**” is the correct substantive row. Its completion qualifier needs the corrections above.

The next package should begin with archive-based localization at C′’s physical inner-step ceilings. It should cover:

- forcing-switch parents 62–64 and 68–70;
- rain-off and dry-out parents 73–75, including the corrected I_Q tail;
- the small parent-32 trend exception as a separately reported case.

It should reconcile capture, pending delivery, delivered source, host storage/pond/saturation, network storage, outlet/spill/return books and cumulative residual at common physical boundaries and through the transition windows. Include rowwise quantities and matched half boundaries, not only pressure maxima. Separate requested source, booked source and actual host removal. Carry the event brackets and censoring states.

The package must retain the original I failure, both post-failure amendments, the corrected eligibility/binding rules, the dense I_Q limitation, T_Q’s configuration-specific scope, the residual concern, the half-schedule-only restart intervention, and the inherited acceptance qualifications. Keep the existing carry rule and physical ceilings explicit; a carry floor, another inner refinement or a tolerance change is an additional intervention requiring its own stated comparison.

Delivering capture inside its own chunk is a reasonable **later candidate**, but the present evidence does not establish it as the remedy. Such a method changes source timing and potentially the feedback problem. Its registration must define time ownership, conservative booking, treatment of capture that is only known after the host solve, rollback and convergence behavior, and the control comparisons.

**Correction:** make localization the next scientific package after the archive-reading corrections. Choose a method or targeted schedule only after the mass/timing pathway has been demonstrated; do not treat the pending-delivery contrast alone as that demonstration.

## Verification performed

All work was read-only. I created, modified and deleted no files, made no commits, and launched no ParFlow solve, replay or coupled run. Python checks used the repository’s `.venv/bin/python -B`. Synthetic diagnostics used in-memory data or fake native callbacks.

I inspected the preregistration, its earlier critical review, the landed record, implementation and tests, relevant historical commits, all W4b2u stage records, stage logs, monitor records, six coupled archives, registered and M2 meter archives, N, and the specified comparator archives.

**Review diagnostic — independently reconciled run totals:**

| Arm | Booked native runs | Booked steps | Native evaluations/decks | Newton iterations, all evaluations | Terminal residual, mL |
|---|---:|---:|---:|---:|---:|
| C_id | 80 | 2,723 | 275 | 19,841 | −9.551154 |
| H | 160 | 3,090 | 504 | 19,291 | −28.934210 |
| R_h | 160 | 3,090 | 557 | 21,362 | −28.232080 |
| Q | 320 | 3,485 | 985 | 20,391 | −46.612857 |
| Q_K | 320 | 6,126 | 966 | 33,629 | −59.400587 |
| Q_T | 320 | 3,485 | 984 | 22,692 | −1.731643 |

Additional verification included:

- **Builds:** archived JUnit results reconcile with B’s 198 passing selected tests, 666 passing network tests plus two skips, and 207 passing case tests; B2 has 199 selected passes and B3 202. The W4b2u file progresses from 21 to 22 to 25 tests. I inspected, rather than reran, the historical suites.
- **A:** recomputed `stage_A_compute`; A-I and all F4 chain fields, seeds, retries and step counts agree with the saved record.
- **N:** both cases reproduce the saved comparison. N0 has 1,736/1,736 µd pieces and 18/23 steps; N74 has 10,416/10,417 µd pieces and 20/18 steps, with the same piece-1 dump retry on both paths. Pressure outputs, step tables and compared totals agree.
- **Identity and controls:** recomputed I/I2’s identity parts and C_id’s own gates; checked realized M44 arrays, all 4,271 decks, all booked chains, strict M43 and M40. M40 counts are 3,040 / 6,080 / 3,040 / 12,160 / 12,160 / 12,160. All six arms reach the endpoint and pass the archived acceptance/A6 checks.
- **Meters:** checked selected-meter completeness, log/step-table agreement and final pressure agreement for all 1,360 booked native runs; reconciled R_h’s piece aggregation and registered-versus-M2 arrays. C_id, H and Q_K contain no qualifying no-solve block, so their registered meters stand. I independently rebuilt the Q/Q_T chunk-294 closures; I did not independently rebuild every cell closure in every meter.
- **Comparisons:** recomputed all six OBS and dense screens, envelope margins/counts, populations, split identities, boundary summaries, events and prediction evidence.
- **Binding:** rehashed 301,843 unique recorded paths. No recorded path was missing. Archived numerical hashes matched; the current preregistration’s expected later edits were checked against the historical build manifests rather than mistaken for a changed numerical archive.

The evidence supports the numerical conclusion. The corrections are required to make the package’s reported completeness, machine-readable provenance and reusable implementation match that evidence.