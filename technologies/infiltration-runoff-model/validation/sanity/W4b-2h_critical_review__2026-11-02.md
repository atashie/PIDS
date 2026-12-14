# W4b-2h critical review — the host step (landed)

**Reviewed:** 2026-11-02 at `f9a8828`

**Sources:** the [landed record](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2h_host_step__2026-11-02.md:1); the [registration and governing amendments](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-10-30-W4b-2h-host-step-prereg.md:195); the [untracked preregistration review](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2h_prereg_critical_review__2026-10-30.md:1); the specified commit history, [driver](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2h.py:1), [tests](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2h.py:1), inherited readers and host implementation; every `W4b2h_*.json`, stage logs, native logs, meters and selected raw meter outputs under `/Users/arik/parflow-runs/w4b2h/`; W4b-2j’s specified comparators and their W4b-2i/W4b-2v/W4b-2q/W4b-2s bases; the two scratchpad launchers; and the installed ParFlow source under `/Users/arik/parflow/src/`.

All new calculations below are **review diagnostics**. They change no registered reading or prediction score.

## Recommendation

**Accept with corrections.** The registered outcome reproduces:

- H16 is accepted.
- H32 fails A6 at every endpoint.
- H32 − H16 is **incomplete**.
- J2 − H16 **passes**.
- The package is **incomplete (screen)**, selects no candidate and correctly runs no K.

H32’s balance failure is genuine in the archived numerical solution. I found no accounting or reader defect that explains it away.

The principal weakness is §4’s explanation. It omits specific storage from its diagnostic balance, leaves the distinction between printed `fnorm` and the stopping norm unexplained, and stops at a chunk correlation despite having sufficient archived meters for direct step-level localisation. The next registration also needs a better rule than “iteration counts as gates.”

Required corrections are:

1. Reconcile `resid`, `resid_ss` and A6 explicitly; explain the KINSOL norms and distinguish localisation from causal confirmation.
2. Preserve the narrow meanings of the accepted comparisons and describe H32’s unaccepted differences as contaminated sensitivities.
3. Specify the next tolerance experiment’s acceptance, interpretation and stopping rules before running it.
4. Repair the event-reader safeguards identified below before reusing the driver.

No rerun is needed to establish this package’s present incomplete outcome.

## 1. The acceptance decision and its registered consequences are correct

**Priority: high.**

**Review diagnostic:** Rebuilding H16’s and H32’s acceptance, OBS items and ordinary-budget event records through the landed readers reproduced their complete E1 `parts` records exactly after normalising JSON serialization. Recomputed screens, candidate, H16 − J, path split, carried sets, reduced-budget event records and prediction scores also matched.

| Acceptance component | H16 | H32 |
|---|---|---|
| A1: completion, schedule, native failures | Pass | Pass |
| A2: flags | Pass; none | Pass; none |
| A3: retained interface residual | Descriptive; maximum 0.953438 | Descriptive; maximum 0.959581 |
| A4, A5, A7, A8, A9 | Pass | Pass |
| A6 | Pass | **Fail: host domain at all eight endpoints** |
| A10 | Descriptive | Descriptive |
| Rung rule | All 80 booked chunks at rung 0 | All 80 booked chunks at rung 0 |
| M40 reconciliation | 3,040/3,040 | 3,040/3,040 |
| Strict M43 | 80/80 | 80/80 |
| Endpoint reads | All eight readable | All eight “not accepted” |

A3 and A10 are not pass/fail acceptance tests. Both runs have zero active dry-wall exchange in A10. Their closure/reopening counts are 30/30 and 31/31; iterate crossing counts are 45 and 44.

The distinction between M43 validity and run acceptance is handled correctly for these archives: H32 has valid event samples, but its failed acceptance leaves its event comparisons unread. Passing M40 or M43 does not rescue A6.

The governing chain is implemented as registered: A6 failure → unaccepted run → unread endpoints → incomplete host screen → no candidate → no K. See [w4b2v.py:828](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2v.py:828), [read_status:275](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2v.py:275), [compare:123](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2h.py:123), and [candidate:178](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2h.py:178).

**Action:** Retain the landed decision and all its consequences. Keep A3/A10 descriptive and M40/M43’s roles explicit.

## 2. H32’s A6 failure survives independent accounting checks; §4 should reconcile specific storage

**Priority: high.**

**Review diagnostic:** The recomputed A6 domain residuals are:

| Endpoint, d | H16, L | H32, L |
|---:|---:|---:|
| 0.083328 | −0.013635 | **−0.746557** |
| 0.124992 | −0.013948 | **−1.522570** |
| 0.166656 | −0.014305 | **−2.040319** |
| 0.208320 | −0.014599 | **−2.449011** |
| 0.249984 | −0.068784 | **−2.732704** |
| 0.291650 | −0.068842 | **−2.727174** |
| 0.333316 | −0.069231 | **−2.730165** |
| 0.374982 | −0.072443 | **−2.737438** |

The threshold is exactly \(2/3\) L. No OBS closure term exceeds its separate \(\tau/3\) allowance, and the network books pass. H32’s maximum closure-term ratio is about 0.01114 of \(\tau\), comfortably below \(1/3\). The failure is specifically the domain balance. See [A6:610](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2s.py:610).

The record’s −2.559 L diagnostic and −2.737 L A6 residual are not merely two quantities that “track.” Their difference is explained by specific storage:

\[
r_{\mathrm{ss}}=r-\Delta S_{\mathrm{ss}}.
\]

The host records both quantities, but `host_balance` selects `resid`, which excludes specific storage. The domain budget includes it. See [host_balance:785](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2h.py:785), [parflow_host.py:991](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:991), and [rep_budget:840](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2r.py:840).

**Review diagnostic — full-run reconciliation:**

| Run | Sum of `resid`, L | Specific-storage change, L | Sum of `resid_ss`, L |
|---|---:|---:|---:|
| J | +0.138747 | +0.178538 | −0.039790 |
| J2 | +0.106221 | +0.178577 | −0.072356 |
| H16 | +0.106137 | +0.178580 | −0.072443 |
| H32 | −2.558572 | +0.178866 | **−2.737438** |

Thus §4’s positive J/J2/H16 balances are not their full conservation residuals.

Several checks reject the proposed accounting-artifact explanations:

- The independently reconstructed domain budgets reproduce the archived A6 domain values exactly.
- At every endpoint, the domain residual agrees with the cumulative host `resid_ss` to within \(6.5\times10^{-14}\,\mathrm{m^3}\).
- The saved meters reproduce the storage, specific-storage, pond, rain and source terms. Their maximum per-chunk term/closure discrepancies are approximately \(1.4\times10^{-15}\,\mathrm{m^3}\).
- Metered subsurface boundary outflow is zero.
- Both meter archives report exact final-pressure identity and matching step tables on all 80 chunks. Their source and overland-sum checks pass.
- Re-reading raw meter PFBs for H32 chunks 0, 10, 23 and 76 reproduced the saved domain arrays and closure maps exactly.

These are stronger checks than summing the same JSON twice. The domain inventory reader, booked host ledger and per-step finite-volume meter agree. The relevant meter checks are [w4b2q.py:460](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2q.py:460).

The negative sign is also correct: accounted storage increase and outflow exceed inflow. “Water lost” would be the wrong description.

**Action:** Amend [record:150](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2h_host_step__2026-11-02.md:150) to show both residual definitions and the specific-storage reconciliation. Describe H32 as a numerical conservation failure of the archived coupled solution. There is no basis for waiving A6.

## 3. The one-iteration localisation is supported more strongly than the record shows; the causal explanation remains untested

**Priority: high.**

The KINSOL counts and printed-norm statistics in §4.2 reproduce. Every booked step in J, J2, H16 and H32 returns `KINSOL_SUCCESS`; all inspected step blocks use `fnormtol = 1e-8`. H32 has 2,006 one-iteration steps among 2,723, and its median final printed norm is \(5.6543\times10^{-8}\).

That does **not** mean KINSOL accepted a residual above its stopping threshold.

For this build:

- Printed `fnorm` is the weighted **L2 norm**.
- `KINStop` compares the scaled **maximum norm** with `fnormtol`.
- ParFlow initializes the function scaling vector to ones.

See [kinsol.c:1205](/Users/arik/parflow/src/pfsimulator/kinsol/kinsol.c:1205), [kinsol.c:1478](/Users/arik/parflow/src/pfsimulator/kinsol/kinsol.c:1478), [kinsol.c:1530](/Users/arik/parflow/src/pfsimulator/kinsol/kinsol.c:1530), and [kinsol_nonlin_solver.c:700](/Users/arik/parflow/src/pfsimulator/parflow_lib/kinsol_nonlin_solver.c:700).

**Review diagnostic — a concrete successful one-iteration step:** H32’s `c0023r2a0`, step 8, prints \(1.0842920761\times10^{-7}\) and returns success. Reconstructing its cell residuals from the archived meter outputs gives:

| Quantity | Value |
|---|---:|
| Nonlinear iterations | 1 |
| Step length | 0.000108 d |
| Reconstructed L2 norm | \(1.0842920761\times10^{-7}\) |
| Reconstructed maximum norm | \(7.6275806\times10^{-9}\) |
| Signed sum of cell residuals | +2.121697 mL |

The maximum norm satisfies `1e-8`. The printed log is at [c0023r2a0.out.kinsol.log:145](/Users/arik/parflow-runs/w4b2h/H32/c0023r2a0.out.kinsol.log:145).

The residual’s units and sign matter. ParFlow’s equation contains storage changes and time-integrated flux/source terms. With this construction, the meter’s cell residual is a volume residual, and its sign is opposite to the host’s inflow-minus-accounted balance. Summing the cell residuals over cells and accepted steps reproduces the full host imbalance. Summing L2 norms does not: norms discard sign and spatial cancellation. The storage/flux form is visible in [ParFlow’s residual assembly](https://github.com/parflow/parflow/blob/master/pfsimulator/parflow_lib/nl_function_eval.c) and the local [cell_closure implementation:218](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2q.py:218).

The archive permits direct step-level attribution, beyond the record’s chunk correlation.

**Review diagnostic — matching per-step meter balances to KINSOL iterations:**

| Run | One-iteration steps | Full residual on those steps, L | Full residual on remaining steps, L |
|---|---:|---:|---:|
| H16 | 111 | −0.056901 | −0.015542 |
| H32 | 2,006 | **−2.728596** | **−0.008842** |

Approximately **99.68% of H32’s signed full-run imbalance occurs on its one-iteration steps**. Original-run and meter-run initial/final norms and iteration sequences match exactly for every booked chunk in all four runs.

The record’s chunk calculation is also sound:

- 53 chunks with one-iteration share ≥90% carry **−2.302206 L** of `resid`.
- 22 chunks below 50% carry **−0.019125 L**.
- Spearman correlation is **−0.632555**.

But those figures use the residual excluding specific storage. Using `resid_ss` gives −2.388249 L for the ≥90% group and a correlation of −0.610400. Neither correlation supplies an independent statistical causal test: chunks share forcing phases, evolving states and step histories.

A plausible mechanism is therefore well supported: shorter steps, combined with an absolute per-cell volume tolerance, allow more solves to stop after one Newton iteration while leaving remainders that accumulate. Shortening dt also changes the effective tolerance per unit time. These are closely related explanations, not competing explanations that the present experiment separates.

What remains untested is the intervention: whether tightening the tolerance, while preserving the construction, removes the imbalance and how much it changes the OBS response.

**Action:** Explain the two norms, replace vague “tracks A6” language with the full reconciliation, and add the step-level localisation as explicitly post-hoc evidence. Keep the mechanism labelled a hypothesis until a controlled tolerance intervention tests it.

## 4. The clock discrepancy is real, explained and too late to cause the principal A6 failure

**Priority: medium.**

**Review diagnostic:** Recomputed clocks and every accepted native step table give:

| Run | Failure-free clock | Booked native steps | Equal chunk tables |
|---|---:|---:|---:|
| J | 673 | 673 | 80/80 |
| J2 | 1,360 | 1,360 | 80/80 |
| H16 | 1,360 | 1,360 | 80/80 |
| H32 | 2,737 | 2,723 | 76/80 |

H32’s unequal chunks are exactly 76–79. Their count differences are \(0,-17,+2,+1\), totaling −14. Equal counts at chunk 76 do not imply an equal step table.

The archived near-miss is `c0076r3a0`: dump time 0.020832 d against a stop near 0.020833 d. The booked replacement is `c0076r3a0d1`. Its changed initial step changes the carry into subsequent chunks. The clock intentionally omits dump retries; [w4b2i.py:85](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2i.py:85) and [parflow_host.py:945](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:945) agree on that distinction.

The retry cannot explain the large balance failure:

- H32 already fails A6 at 0.083328 d.
- It has accumulated −2.732704 L by 0.249984 d.
- Chunk 76 occurs later and contributes only about −0.000200 L of `resid_ss`.

The step-size floor is also unsupported as the direct explanation. All accepted decks have `MinStep = 1e-6 d`; H32’s smallest realized step is approximately \(7.0440\times10^{-6}\) d. No accepted H32 step reaches the floor. Its smallest cap is \(5.4\times10^{-5}\) d.

M41′ does clamp the initial step as well as the maximum step. That is part of the registered host-control intervention, not an accidental second intervention. It should remain explicit when explaining why changing the cap alters the nonlinear iteration history.

The overland/pond explanation is weakened by the meter reconciliation and by residual growth before appreciable surface storage or outflow. It is not necessary to invent an omitted surface term to explain these archives.

**Action:** Retain P3 as a miss and retain the disclosed retry/carry explanation. Preserve starts, growth, rounding, floors, terminal truncations and carries in the next registration; do not describe this as changing only a nominal maximum step.

## 5. The accepted comparisons support the claims only in their stated finite, joint and categorical senses

**Priority: medium.**

**Review diagnostic:** The three comparisons reproduce as follows.

| Comparison | Coverage | Maximum \(|d|/b\) | Above \(b/3\) | Above \(b/6\) |
|---|---:|---:|---:|---:|
| H32 − H16 | 0/1,640 readable | — | — | — |
| J2 − H16 | 1,640/1,640 | 0.239875 | 0 | 28 |
| H16 − J | 1,640/1,640 | 0.360917 | 8 | 42 |

The split reproduces on all 1,640 items with zero floating-point residual, 990 opposite-sign contributions and zero masked \(b/3\) exceedances.

**Review diagnostic — the eight depth rows at 0.166656 d, in units of b:**

| Row | H16 − J | J2 − H16 | J2 − J |
|---:|---:|---:|---:|
| 11 | −0.338832 | +0.004878 | −0.333954 |
| 12 | −0.344028 | +0.006533 | −0.337495 |
| 13 | −0.348644 | +0.007952 | −0.340691 |
| 14 | −0.352594 | +0.009129 | −0.343466 |
| 15 | −0.355824 | +0.010060 | −0.345764 |
| 16 | −0.358290 | +0.010748 | −0.347542 |
| 17 | −0.359982 | +0.011200 | −0.348782 |
| 18 | −0.360917 | +0.011424 | −0.349493 |

Consequently:

- **“At host /16, refining the radial and network steps once more is small”** is supported for their **combined** registered perturbation, at host tolerance ×0.01, on this schedule and this OBS vector. It does not establish that either refinement is independently small; their effects could cancel.
- **“On the eight depth rows the host cap carries J → J2”** is supported as the signed, host-first path split. It is not a fraction of error or a decomposition against a limiting solution.
- **“H16 reads the same as J2 against W‴”** is supported as a reading/category statement. It is not numerical identity: J2 − H16 reaches 0.240 b.

H16’s 22 exceptions are exactly the frozen set: 19 depth rows and the depth mean at 0.166656 d, plus total `iv_out` and `iv_net` at the archived 0.20832 d endpoint. Their ratios span 1.052322–1.239503 b; J2’s span 1.085617–1.228079 b.

The event claims also reproduce:

- H16–W‴: 80 readable records; 57 both-observed pairs within budget; 23 not both observed; no changed censoring; all 15 named depletions within.
- H32–W‴: all 80 records unread through acceptance.
- J2–H16 at event budget \(b/3\): 42 within, 15 unresolved by localisation, 23 not both observed; maximum width/reduced-budget ratio 0.287642.
- H32–H16 at \(b/3\): unread.

“Every event record within” is shorthand. The 23 censored records do not supply observed timing differences; the record correctly explains this in §3.3.

The “What it does not establish” list substantially respects §9-9. “No numerical conclusion” applies to the unavailable host screen, not to the separate accepted J2–H16 and H16–J comparisons.

**Action:** Keep these findings, adding “combined,” “at ×0.01,” and “same exception set and event qualification” where the headlines could otherwise be read more broadly. Preserve the finite-screen and schedule qualifications at handoff. See [record:30](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2h_host_step__2026-11-02.md:30) and [path_split:212](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2h.py:212).

## 6. Reporting H32’s unaccepted values is legitimate, but “not a host-step effect” needs more precise wording

**Priority: medium.**

**Review diagnostic:** The descriptive override reproduces:

- Maximum H32 − H16: **1.441987 b**, depth row 18 at 0.166656 d.
- **156** items above \(b/3\): depth 60, `V_F` 39, `i_net` 26, `P` 20, `iv_out` 5, `iv_net` 5 and `X_c` 1.
- **Two** H32 items beyond b against W′: depth rows 7 and 8 at 0.29165 d.

The override is visibly isolated in [stage_diag:829](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2h.py:829), labelled post hoc, and does not enter E1, E, candidate selection or prediction scoring. That is appropriate exploratory reporting.

The caveat is directionally right but scientifically imprecise. These values are a response to changing the registered host control at fixed tolerance, including its effect on algebraic solve error. The archive does not separate temporal discretisation sensitivity from conservation error.

Likewise, saying the values “include” the host residual must not imply that −2.737 L is a known additive correction to every observable. Its propagation into individual depth, exchange and flow quantities is not identified.

The two exceptions against W′ do not make H32 better, more accurate or closer to a limit. W′ is a comparator, and H32 is unaccepted.

**Action:** Replace “not a host-step effect”/“measure no host-step effect” with: **“These are unqualified responses to the host-control change; the archive cannot separate integration sensitivity from the changed nonlinear balance error.”** Keep them outside all registered scores and decisions. See [record:186](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2h_host_step__2026-11-02.md:186).

## 7. All nine prediction scores are correct; the disclosed errors are credible

**Priority: medium.**

**Review diagnostic:** `score_predictions` reproduces the archived scores exactly.

| Prediction | Score | Reason |
|---|---|---|
| P1 | Hit | First archived B passes |
| P2 | Miss | H32 fails acceptance |
| P3 | Miss | Both reach \(t_b\), but H32 has 2,723 rather than 2,737 booked steps |
| P4 | Hit | Maximum \(|J2-H16|/b\) on the eight rows is 0.011424 |
| P5 | Hit | Complete radial/network screen passes |
| P6 | Not scoreable | Host screen incomplete |
| P7 | Not scoreable | Incomplete screen selects no candidate |
| P8 | Not scoreable | H32 unaccepted; its descriptive two exceptions do not count |
| P9 | Not scoreable | H32’s events unread |

P3 remains scoreable despite failed A6 because its amended eligibility condition is that both runs reach \(t_b\). This is correctly distinguished from P2 and from the numerical screens. See [registration:359](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-10-30-W4b-2h-host-step-prereg.md:359) and [scoring:368](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2h.py:368).

The history supports the disclosed registration corrections and the two test corrections. U4’s old fixture contradicted its own assertion; U7’s replacement of `stage_run` interfered with its later check. The corrections are technically justified and were disclosed before the runs.

Holding the host tolerance fixed was a defensible experiment. Failing to anticipate this acceptance problem is a design limitation, not evidence that the experiment should have been changed after seeing its outcome. The amended incomplete-state rule did its job.

**Action:** Retain every score. Add the missing residual/norm distinctions to the lessons learned; do not turn the failed forecast into a retrospective claim that the mechanism was already established.

## 8. The post-hoc stages are legitimate, but the event plumbing and diagnostic parsers need hardening before reuse

**Priority: medium.**

The post-hoc work is adequately labelled in the record, stage outputs and code. Commit order separates U9/U10 and their implementations from the runs. An AST comparison between launch revision `a6bbf37` and landed HEAD found **no changes to any pre-existing driver function**; six diagnostic functions were added. This supports the claim that the run path and registered readings were preserved.

U9/U10 test arithmetic and parsing. They do not validate the proposed physical/numerical mechanism, and should not be presented as doing so.

There are, however, two concrete event-reader gaps:

1. **A failed strict M43 check does not prevent bracket construction.** `_located` checks `present`, not `pass_`, before calling `_located_run`. An invalid but present path can therefore be consumed—and potentially raise—before `events_between` returns “not read (M43).” An in-memory review diagnostic confirmed this call ordering. See [w4b2h.py:641](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2h.py:641).
2. **Reduced-budget event comparisons carry only the second member’s acceptance/read status.** For J2–H16, the caller forwards J2’s status but not H16’s. If H16 were unaccepted while M43 passed, this path could still report readable descriptive events. See [w4b2h.py:703](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2h.py:703).

Neither defect changes the landed results: all relevant M43 checks pass, and H16 is accepted. U5 tests the helper gate, but misses these stage-level cases.

The diagnostic parsers also assume more than they validate:

- `host_balance` infers “every step took one iteration” from total iterations equalling total steps. A mixture of zero- and two-iteration steps could satisfy that equality.
- `kinsol_steps` does not require a successful return or a complete step block.
- `stage_kinsol` samples `fnormtol` from only the first booked chunk.

The current archive satisfies the assumptions: counts reconcile, all booked returns are success, tolerances agree, and there are no zero-iteration steps. These are future robustness issues, not reasons to discard the current extraction. See [w4b2h.py:785](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2h.py:785) and [w4b2h.py:850](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2h.py:850).

**Action:** Require strict M43 success before constructing brackets; require both members’ readability; add stage-level tests. For future diagnostics, reconcile successful step records, times and counts, inspect per-step iteration counts directly, and verify tolerances across every booked chunk.

## 9. Conduct is consistent with the registration; the timing and immutability claims need evidentiary limits

**Priority: medium.**

Deviation 8-1 was committed at 16:11:13 EDT, before B’s 16:11:25 launch. B, H16, H32 and both meters record deviation `8-1`, battery launch snapshots, provenance and end snapshots. The battery launcher uses separate processes and `caffeinate -s -i`.

The AC-waiting launcher places its wait before the stage launch. Its source, the deviation entry and the archived stage chronology are consistent with it being stopped before launching B. I found no conflicting launch evidence.

All five launch provenance records report:

- HEAD `a6bbf37`;
- an empty run-path status;
- identical executable SHA-256, `546cca54e4529564b2cd140ca707d773e681678f773f63701504425433e18faa`;
- Python 3.12.13, NumPy 2.5.3 and pftools 1.3.15;
- the listed thread environment variables unset.

The installed executable still has that hash. All accepted H16/H32 decks use a 1×1×1 topology. Shared numerical-code diffs against the specified comparator revisions are empty, and the W‴–W″ and W″–W′ numerical identity checks reproduce.

B’s archived 26 passes are consistent with the registered suite requirement. There was no shared-code change requiring the wider suites.

The long elapsed intervals need careful description. H16’s 1,108.088 s and H32’s 1,150.436 s are `perf_counter` durations, not CPU times and not their approximately 22-hour calendar durations. Suspension explains the disparity, but the power snapshots alone do not establish the complete sleep/wake history. The same issue affects H32’s meter, whose 64.760 s spans a much longer timestamp interval.

Nothing in these completed results points to sleep or battery power as the source of A6 failure. Nevertheless, “a sleep … changes no value” is broader than the archive proves. Suspension can affect completion and wall-limit interpretation even when it does not enter the numerical equations.

Fresh directories are supported by `moved_aside: null`, the directory inventory and the single stage records. There is no K directory or K JSON. The driver refuses an existing stage JSON, and post-hoc results use separate names. This is consistent with immutability; it is not a forensic proof that no file was ever rewritten.

See [record:55](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2h_host_step__2026-11-02.md:55), [deviation:197](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-10-30-W4b-2h-host-step-prereg.md:197), and [provenance:427](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2h.py:427).

**Action:** Retain the conduct account, distinguish measured process durations from calendar elapsed time, and qualify claims about suspension and historical immutability to the evidence available. Continue recording both clocks and power snapshots.

## 10. A bounded tolerance package is the right next step, with acceptance gates and diagnostic iteration counts

**Priority: high.**

I agree with review first, then a bounded tolerance experiment. The proposed pair is useful:

- **H16′:** H16’s settings, host tolerance factor ×0.001.
- **H32′:** H32’s settings, the same ×0.001 tolerance.
- **H32′ − H16′:** the host screen at that common tighter tolerance.
- **H16′ − H16:** the tolerance effect at host /16.

This changes `ResidualTol` from \(10^{-8}\) to \(10^{-9}\). W4b-2i’s H2 is relevant precedent, but its different schedule does not qualify this fine host configuration.

The next registration should require the following.

1. **Keep the intervention identifiable.** Initially change only the host tolerance factor. Hold the schedule, radial/network controls, forcing, initial state, executable, solver strategy, linear-solver settings, retry rules and host-clock rules fixed. Archive realized histories. Changing tolerance and a solver setting together would obscure the result.

2. **Gate on acceptance and complete evidence.** Require A6 at every endpoint, the other acceptance conditions, complete meters, M40/M43 reporting and the same complete finite OBS-key checks. Preserve “incomplete” as a separate outcome. Do not relax A6 after seeing another failure.

3. **Use iteration counts diagnostically.** Requiring two or more iterations on every step is unjustified: a one-iteration solve can satisfy the equation adequately. Require trustworthy logs and successful stopping statuses; report iteration distributions, stopping norms and signed per-step balances. Any special iteration-count condition must be a separately justified diagnostic criterion, not a substitute for conservation.

4. **Predefine the causal test.** The hypothesis predicts that tightening tolerance at /32 materially reduces the accumulated signed residual associated with one-iteration steps. A change in counts alone is insufficient. A balance recovery with residual reduction and matching reconstructed stopping norms would support the explanation. Persisting imbalance would require renewed accounting/solver investigation.

5. **Distinguish recovery from tolerance qualification.** Two accepted tighter-tolerance runs can provide a valid host-screen result at that tolerance. They do not establish that the tolerance effect is negligible on H32′. If that stronger claim is needed, register a bounded further tolerance check on the intended fine configuration, for example H32″ at \(10^{-10}\), with its own finite-difference criterion and stopping rule.

6. **Keep the old comparisons at their old tolerance.** J, J2 and H16 remain valid ×0.01 results. H16′ − J changes both cap and tolerance. The old J2 − H16 pass cannot automatically qualify radial/network smallness at ×0.001. That claim needs a same-tolerance J2′ comparison or other explicit evidence covering both members. Do not silently carry the old candidate logic across the tolerance change.

7. **Bound cost without promising it.** H32 already used 9,361 native steps across all evaluations versus H16’s 4,619. Its modest wall increase benefited from fewer nonlinear iterations per step; tightening tolerance may remove that benefit. The existing 120/180-minute process-duration caps are reasonable starting bounds, with meter limits and explicit incomplete outcomes. Calendar time, suspension and concurrent-versus-solo timing should be reported separately.

A particularly discriminating supplementary diagnostic would hold selected archived chunk starts, sources and step histories fixed while changing only tolerance, then reconstruct signed cell residuals and stopping norms. That tests local algebraic recovery without feedback-driven trajectory differences. It would require its own authorization/registration and would supplement, rather than replace, the full coupled pair.

The coupling-package alternative remains possible with H16 explicitly unqualified for host settlement. However, §5’s sentence “a shorter coupling interval also shortens the host steps” needs qualification. With physical inner caps tied to common coarse intervals, a shorter coupling interval need not proportionally reduce every native step; it can alter starts, truncations and restart history. The acceptance risk remains relevant, and the intended fine schedule must be checked directly. See [record:201](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2h_host_step__2026-11-02.md:201) and [registration:388](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-10-30-W4b-2h-host-step-prereg.md:388).

**Action:** Register the common-tolerance pair first, with a bounded conditional follow-up if needed. Keep solver-setting experiments separate. A successful host screen would complete that finite comparison at the new tolerance; candidate selection and coupling qualification would still need their remaining evidence.

## Verification performed

All work was read-only. I modified, created and deleted no file, made no commit, and launched no ParFlow process, coupled run or meter replay.

Using repository/history inspection and short checks with `.venv/bin/python -B`, I:

- Confirmed HEAD `f9a8828c3c858948ad1bc3174ad0c87451478ed8` and unchanged tracked/index state.
- Read every W4b-2h stage JSON, both diagnostic JSONs, stage logs, the specified comparator records and both launchers.
- Recomputed H16/H32 and J/J2 acceptance and OBS records; reproduced the stored records.
- Recomputed endpoint A6 values, full domain budgets, host-ledger balances and specific-storage reconciliation.
- Recomputed H16/H32 M40, rung checks and strict M43; checked W‴/J/J2 strict M43.
- Reproduced W‴–W″ and W″–W′ identities using the registered comparators.
- Recomputed host clocks and checked all booked step tables for J, J2, H16 and H32.
- Recomputed screens, candidate, signed split, eight rows, carried sets, ordinary/reduced-budget events and all nine prediction scores.
- Reproduced H32’s explicitly unaccepted diagnostic differences without changing any registered read status.
- Parsed every booked KINSOL log for all four runs; checked return codes, tolerances, counts and original-versus-meter step sequences.
- Matched saved per-step meter balances to nonlinear iteration counts and recomputed the chunk correlations.
- Reconstructed selected raw PFB meter chunks and a successful one-iteration cell-residual vector.
- Directly exercised the filesystem-free U2, U3, U4, U8, U9 and U10 functions; all passed. I did not run the filesystem-writing test fixtures or a test suite.
- Verified that post-run additions left every pre-existing driver function unchanged and checked the current executable against the launch hash.