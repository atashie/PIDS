# W4b-2i prereg critical review — the inner integrators

**Reviewed:** 2026-10-29 at `ee4c4e4`

**Sources:** [W4b-2i preregistration](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-10-29-W4b-2i-inner-integrators-prereg.md), [W4b-2v parent record, especially §15](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2v_numerical_qualification__2026-10-29.md:410), [W4b-2v critical review](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2v_critical_review__2026-10-29.md), [W4b-2v preregistration and deviations](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-10-21-W4b-2v-numerical-qualification-prereg.md:364); the cited implementation, including the network solver and existing clock reader; and the read-only W4b-2v, W4b-2s and W4b-2q archives. New calculations below are **review diagnostics**, not registered readings or predictions scored in advance.

## Recommendation

**Amend first. Retain the bounded diagnostic approach, R’s radial-cap comparison, and H2’s fine-schedule tolerance check. Do not build the present registration unchanged.**

The principal amendments, in priority order, are:

1. **Include the omitted network time integrator in the mechanism inventory and remove the “by elimination” conclusion.** S1 also halves the network ODE’s backward-Euler substeps. R and N do not test that effect.
2. **Replace N’s repeated scaling of the carried step with a clearly defined host step limit, or explicitly relabel N as a host-policy perturbation.** The proposed M41 does not produce a uniform twofold refinement.
3. **Correct F2 and specify M40 for retained corrected/replayed marches.** Useful step counts already exist in the archives, and some retained wet marches bypass `advance_to()`.
4. **Strengthen the identity and reader tests**, particularly replay instrumentation, all ladder/retry branches, H2’s rung condition, missing attribution inputs, and checkpoint cardinality.
5. **Narrow §5’s decisions to demonstrated sensitivities.** Separate refinement sensitivity, closure failure and unresolved event timing; require further numerical control before treating chosen settings as adequate for a coupling-only experiment.

F4–F8 substantially reproduce. F1 is correct about the nominal cap mechanism but overstates equality with S1. F2 understates the archived evidence. F3 omits MinStep’s rounding and floor.

## 1. The mechanism inventory omits the network’s own time integration

**Priority: high.**

The registration says the schedule sets three things and that this package tests the two inner integrators (`prereg:15–23`). There is another inner integrator.

`Coupler` defaults to `substeps=20`. Its water-limited evaluation calls:

```python
self.solver.run(V, t_end=dt, dt=dt / self.substeps, ...)
```

The driver does not override that default. `NetworkSolver` uses backward Euler, with step-dependent availability limiting and full/empty handling. See [coupler.py:203](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:203), [coupler.py:1092](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1092), [w4b_ladder.py:1107](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b_ladder.py:1107), and [solver.py:137](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/solver.py:137).

Consequently, S1 halves the network step as well as the radial cap and host horizon. **Review diagnostic:** on a normal 0.003472 d chunk, the network step changes from 0.0001736 d to 0.0000868 d. That integrator directly advances the storage and outlet quantities whose sensitivity motivates this work.

This omission also existed in the parent review’s three-part inventory. Carrying that inventory forward does not make it complete.

Neither R nor N changes `substeps`. Even if both pass, the untested network integrator remains a possible contributor. Small separate R and N responses also do not exclude their interaction, their interactions with schedule refinement, or restart effects.

**Action:** add a fixed-schedule network-only comparison, such as 20→40 substeps, or explicitly defer it as a required step before coupling-only attribution. Amend §0 and §5 now. Replace “by elimination” with:

> The tested radial-cap and host-control perturbations are individually within the declared sensitivity budgets on K_fo’s schedule. The remaining schedule sensitivity has not yet been isolated among network integration, coupling updates, restarts, boundary truncation and interactions.

A combined inner-refinement arm would test interactions among the chosen settings. A restart-only arm would address a different question. Neither can substitute for the omitted network control.

## 2. N changes a host policy; it does not reliably halve the host’s integration steps

**Priority: high.**

The proposed formula is executable and interpretable as a parameter intervention. It is not a controlled twofold refinement of the realized host time grid.

The host carries the **last logged step**, including a step shortened to land on the chunk boundary. The next chunk limits that carry by its length, applies the ladder, applies dump-retry scaling, and—under M41—multiplies it by another 0.5. The changed march produces a different terminal remainder, which becomes the next carry. See [parflow_host.py:923](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:923), [parflow_host.py:935](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:935), and [parflow_host.py:1012](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:1012).

Thus N’s next InitialStep is not generally half W′’s next InitialStep. Its step sequence is not a bisection of W′’s sequence.

**Review diagnostic — clock arithmetic only, no solver:** I evaluated the existing Growth/carry/rounding/stop recurrence, including the growth before the first actual step and the printed precision used for carry-over. This reproduces every accepted step table for W′, S1 and S2: respectively 80/80, 160/160 and 320/320 runs. The relevant existing reader is [w4b2q.py:171](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2q.py:171).

Under M41 = 0.5, **assuming no nonlinear failures or dump retries**, the same arithmetic gives:

| Clock-only result on K_fo | Value |
|---|---:|
| W′ steps | 366 |
| Proposed N steps | 446 |
| N/W′ step-count ratio | 1.219 |
| Chunks where N takes fewer steps than W′ | 23 of 80 |
| Chunks where N has a larger maximum step than W′ | 20 of 80 |

This does not predict N’s physical trajectory or score P9. Failures and retries could alter the result. It does establish that the registered control is not uniformly refining even the failure-free clock. P9’s 1.3–2.0 range is also questionable before any native launch.

F4’s archived statistics reproduce: W′ has 366 steps, median three per run, median step/chunk ratio 0.1878, and 25/131/234 steps exceeding half/quarter/eighth of their chunk. Its median first-step ratio is 0.3013. S1 has 665 steps and median length 0.000411 d, against W′’s 0.000701 d. However, counting which archived steps exceed a proposed cap is only a frozen-history diagnostic: changing the cap changes future carries too.

Additional qualifications matter:

- **MinStep is not simply InitialStep × 0.001.** It is `rnd(InitialStep * 1e-3)`, including the BASE floor. F3 needs that correction. M41 changes its numerical value on some runs, although the rule stays unchanged. See [parflow_host.py:638](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:638).
- Rung 1 divides the starting step by four; rung 2 relaxes tolerance; rung 3 changes the failure allowance. Dump retries additionally multiply the starting step by \(0.8^m\). These branches need explicit testing and reporting.
- The inherited read rule permits some recovered native failures. If N accepts rung 2 while its baseline used rung 0, its response cannot be described solely as time-step sensitivity.
- N does not reproduce S1’s mid-chunk restarts. The registration correctly acknowledges that in §3.5 and §7.

**Action:** prefer one explicit maximum native step \(h_{\rm host}\), imposed on every rung/retry, with the existing carried/initial step **clamped** to that limit rather than repeatedly multiplied. Register the rounding and MinStep treatment.

A cap materially below half a coarse chunk is warranted by the archived histories. For example, \(\Delta t_{K_{\rm fo}}/8\) is a defensible prospective candidate for this diagnostic. **Review diagnostic:** the same failure-free clock calculation gives 673 steps with that cap and initial-step clamping, and no chunk has a larger maximum step than W′. This is evidence about the control’s effectiveness, not convergence.

For later schedule comparisons, define the cap in physical time or against the common coarse intervals; recomputing it from each arm’s own chunk would reintroduce the confounding. In every case, report realized step distributions, carries, ladder rungs and dump retries. Step counts alone are insufficient.

## 3. F2 overlooks archived step evidence, and M40 misses a retained execution path

**Priority: high.**

F2 is correct that `coupled.npz` lacks a complete radial step-length record and that the 400-entry `history` buffer is not a full archive. Its broader claim that the sub-model steps are not archived is too strong.

`RadialRichards.state()` stores `dt`, `n_steps` and `n_fail`; checkpoints store every wet and dry state. The iterate archive also stores the wet monitor’s `wl.pressure.n_steps`. See [radial.py:119](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/exchange/radial.py:119), [coupler.py:1115](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1115), and [coupler.py:1590](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1590).

**Review diagnostic — successive checkpoint differences:**

| Archive | Wet accepted steps | Dry accepted steps | Retained failures, either model |
|---|---:|---:|---:|
| W′ | 97,546 | 97,546 | 0 |
| S1 | 194,806 | 194,807 | 0 |
| S2 | 389,345 | 389,343 | 0 |

For W′, each model has 64 steps in **1,482 of 1,520 segment-chunks**. The exceptions are the initial chunk, with 76 steps per segment, and chunk 74, with 66. The retained wet monitor counts exactly match the checkpoint differences on W′, S1 and S2.

These counts strongly indicate cap-controlled resolution over most of the trajectory, although they do not recover every strict `self.dt > dt_cap` test or boundary truncation. M40 still adds useful information.

More seriously, M40 is specified around `advance_to()`, but retained wet marches can execute `RadialRichards.replay()` instead. The replay directly calls `step()` and may subdivide failed prescribed steps. See [coupler.py:950](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:950) and [radial.py:293](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/exchange/radial.py:293).

**Review diagnostic:** W′ contains 20 retained wet segment-marches using M34’s `replay` path, across three chunks. S1 contains 21 and S2 contains 19. This is an exercised path, not a hypothetical corner case.

“Keep the count of the retained evaluation” is insufficient because that evaluation can itself contain a proposal, restoration, correction and replacement march. A counter can otherwise describe discarded work, omit replay work, or combine both.

**Action:** amend M40 before implementation to specify:

- The axes, segment/model identifiers, field names, types and missing-value conventions.
- Counts for the **final retained march**, reconciled against checkpoint `n_steps`/`n_fail` differences.
- Separate treatment of proposals, corrected marches, replay subdivisions and diagnostic copies.
- Whether cap counts concern attempted or accepted steps; whether a terminally truncated step counts; and how replay inherits or reports cap information from its source march.
- At least the input/output carry, actual cap, accepted-step count, failure count, truncation count, and accepted-step minimum/maximum. A step-length sum provides a useful coverage check.
- Tests covering correction/replay, rejected interface evaluations, restores, wet and dry models, and failed steps.

Do not repurpose `Coupler.substeps` as a diagnostic buffer: that existing integer controls the network integrator.

Use the archived counts now as a baseline and as an independent validation target for M40. Do not present them later as information discovered only by the new instrumentation.

## 4. R matches S1’s nominal radial cap, approximately—not S1’s radial integration history

**Priority: medium.**

F1 correctly identifies the wet and dry `RadialRichards` models and the controller’s growth/failure rules. The cap is computed once at the start of each `advance_to()` call, from that call’s remaining interval. A boundary-truncated accepted step deliberately leaves the carried step unchanged. See [radial.py:256](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/exchange/radial.py:256).

For an evenly divisible coarse chunk, R’s \(\Delta t/128\) equals either S1 half-chunk’s nominal cap. Two qualifications are necessary:

1. **Odd host-clock lengths:** `halve()` uses floor/ceiling halves. Six K_fo chunks have odd lengths. **Review diagnostic:** their S1 caps differ from R’s by ±\(7.8125\times10^{-9}\) d, at most approximately 0.00597% relative to R’s cap. This is small, but “equals S1’s” is not exact. See [w4b2v.py:78](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2v.py:78).
2. **Different marches:** S1 inserts another landing boundary, updates contact/far conditions, and changes the subsequent controller history. Equal caps do not make accepted steps, carries, Newton histories or corrected/replayed marches equal.

Both wet and dry models are advanced. Zero dry-wall exchange does not make the dry model numerically irrelevant: its far-boundary exchange and stored state remain involved.

**Action:** retain R, but describe it as **halving the radial cap at fixed coupling boundaries, approximately matching S1’s nominal cap**. Report wet and dry histories separately, including corrections and replay. Do not interpret a small R response as evidence that all radial effects of schedule subdivision are negligible.

## 5. W″ is a strong trajectory identity gate; the implementation contract needs targeted additions

**Priority: medium.**

The proposed W″ comparison is appropriately demanding. Comparing all iterate records, existing series, ledger content except `wall_s`, all 81 checkpoints, and every native evaluation’s deck and final pressure is strong evidence that M40-on/M41=1 preserves this baseline trajectory. Excluding only the two M40 arrays and the specified wall clock is the right default.

The arithmetic argument for M41=1 is sound on this registered schedule: multiplication by 1 preserves the value, and the existing deck builder already rounds MaxStep. I also verified that the registered schedule values are fixed points of `rnd()`.

**Review diagnostic:** the existing W′–W identity reproduces: 271 records, 56 series, 80 original checkpoints plus the terminal checkpoint, and 271 native deck/pressure comparisons.

That does not establish correct instrumentation or default behavior on unexercised branches:

- A bit-identical trajectory can accompany incorrect M40 counts.
- W′ uses rung 0 throughout and has no accepted dump retries. W″ therefore cannot validate the new arithmetic on all ladder/retry branches.
- An off/on mock comparison can miss a regression common to both versions.
- The old checkpoint comparator expects **one extra checkpoint**. W″ and W′ should instead have exactly the same c0001–c0081 set. Blind reuse would expect c0082. See [w4b2v.py:195](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2v.py:195).

**Action:** retain the native identity gate and add targeted tests:

- Omitted options, explicit defaults, and instrumentation-on behavior against the historical behavior.
- M41’s valid input domain, BASE/rounding edges, all ladder rungs and all dump retries.
- M40’s retained-march paths from finding 3, with checkpoint reconciliation.
- Exact array/key/checkpoint sets and rejection of missing, extra or altered non-exempt content.

Keep diagnostics out of solver state and control decisions. Define which provenance headers are expected to differ, rather than weakening numerical comparisons when a new run label appears.

## 6. H2 is the right comparison, and its rung-2 exclusion is correct

**Priority: medium; retain the arm, clarify its implementation and interpretation.**

H2 directly addresses the parent record’s concern: change host tolerance on the same S2 schedule, with the same physical construction and other numerical controls.

F5 reproduces. **Review diagnostic — archive recomputation:**

- T’s maximum OBS sensitivity is **0.005069 τ**.
- The terminal host residual is **−3.914 mL** for T versus **−79.853 mL** for W′.
- S2’s residual is **−76.072 mL** at 0.083328 d and **−301.283 mL** at \(t_b\).
- T’s recorded wall time is 9.26% higher; total Newton work is 17.19% higher. Those are archive cost comparisons, not controlled performance measurements.

The rung logic is correct:

| Accepted rung | S2, host ×0.01 | H2, host ×0.001 |
|---|---:|---:|
| 0, 1, 3 | \(10^{-8}\) | \(10^{-9}\) |
| 2 | \(10^{-7}\) | \(10^{-8}\) |

S2’s accepted runs all used rung 0. H2 rung 2 would therefore use the baseline tolerance, not a tighter one. Excluding endpoints at or after such a retained chunk is appropriate; later return to a tighter rung does not erase its trajectory effect. See [parflow_host.py:532](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:532).

However, the existing acceptance wrapper collects rung-2 exclusions **only when `arm == "T"`**. Reusing the pure readers does not automatically apply this rule to H2. See [w4b2v.py:845](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2v.py:845).

The inherited A6 already checks the arm’s own network books, OBS closure terms and domain closure. That is useful and should remain distinct from sensitivity against the base; M-I2 remains replay agreement. See [w4b2s.py:610](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2s.py:610).

**Action:** explicitly wire and test H2’s rung restriction, including the inclusive endpoint boundary and accepted-versus-discarded attempts. Report S2/H2 local closure and domain residuals side by side at every endpoint.

Narrow §5:

- H2 passing establishes low sensitivity to this tightening on this schedule/window.
- H2 failing establishes sensitivity requiring further numerical control.
- Neither result establishes convergence of ×0.001 or a universal tolerance requirement for finer schedules.

A residual reduction is worth reporting, but should not replace observable sensitivity or become an unregistered success condition.

## 7. The separate budgets are sound; the attribution and decisions need stricter limits

**Priority: high for §5’s inference; medium for reader details.**

Using each arm’s own base is correct:

- R and N against W′.
- H2 against S2.
- The corresponding base’s closure term.
- The same archived W4b-2q τ, without recalculating τ from the new base.

Keeping \(b=\tau/9\) as a prospective sensitivity threshold is reasonable. There is no shared three-arm budget here, and no justified sum combining H2’s response with R and N. These are finite differences, not error estimates.

F6 reproduces: **616** comparable S1 exceptions, of which **504** still exceed \(\tau/9\) for S2−S1. F7’s repaired package reader also behaves correctly: a sensitivity with an unread arm retained in `not_read` produces an incomplete package. The new wrapper must preserve that behavior.

The signed ratios in §3.5 are mathematically defined on the fixed 616-item set and can be useful descriptive diagnostics. Their gating-nothing status is right. They are not causal shares:

- Shares can be negative or exceed one.
- R or N can move opposite to S1.
- The remainder includes untested network integration, restart effects, boundary effects, mismatched interventions and nonlinear interactions.
- Rows, totals, depths and repeated endpoints are correlated. Their median is not a fraction of physical error or explained variance.
- Selecting the 616 exceptions limits conclusions to that subset.

Even an R sensitivity does not establish that the cap “carries part” of S1’s sensitivity in the claimed direction.

The decision labels also need care. “Within budget except ⟨n⟩” can include event sensitivity or closure failure, not just an OBS response to the refined control. A prescription to tighten an integrator must follow the actual exception source.

**Action:**

- Retain signed raw differences alongside shares; do not clip shares to [0,1].
- Give unread attribution entries explicit causes and report coverage. Never compute a favorable median on a silently reduced subset.
- Separate rows and aggregates in summaries and identify the named decision quantities.
- Base follow-up decisions on exception type, sign, magnitude and actual refinement effectiveness.
- Before asserting combined inner insensitivity, test the intended combination or retain interactions as unresolved.
- Keep a restart-only experiment as a separately registered option when a coupling-specific claim is needed. It must preserve coarse coupling updates while changing host restart boundaries; simply using S1 would not isolate restarts.

The package can select the next diagnostic. It cannot certify W′’s inner settings for a coupling-only comparison merely because R and N separately pass.

## 8. Most predictions are scoreable, but P5 and P10 add little independent evidence; event conclusions remain limited

**Priority: medium.**

The prediction set is mostly usable after clarifying denominators and missing-input behavior.

| Predictions | Assessment and required clarification |
|---|---|
| P1–P2 | Well-posed build/identity predictions. Score the final B gate, separately from intentional pre-implementation test failures. |
| P3–P4 | Well-posed with inherited full acceptance, completion and flag rules; implement H2’s rung condition explicitly. |
| P5 | Define “wet segment-chunks” and replay treatment. Much of the claimed uncertainty is already resolved by the archive. |
| P6–P8 | Score the complete per-arm package, including events and incompleteness. These predict sensitivity-screen results, not accuracy. |
| P9 | Require a complete N trajectory and accepted-run counts. Reconsider the range using the clock diagnostic; do not score it before running. |
| P10 | Define the full 616-item denominator and missing-input rule. It is largely redundant conditional on P6 and P7. |
| P11 | Explicitly carry over the requirement for at least one closure and one reopening per evaluated arm. |
| P12 | Require nonempty accepted-arm and metered-endpoint sets; enumerate the arms included. |

**Review diagnostic — P5:** W′’s checkpoint carries already exceed the next nominal cap at the first step of 1,444 of 1,520 wet segment-chunks. Excluding the 20 retained replay cases leaves 1,424 ordinary marches with this evidence, and retained failure counts are zero. P5 is therefore largely an instrumentation validation prediction, not a low-confidence discovery about cap activity.

**Review diagnostic — P10:** 349 of the 616 exceptions satisfy \(|d_S|\ge4b\). If both R and N pass their OBS budgets, then itemwise

\[
\rho
=1-\frac{d_R+d_N}{d_S}
\ge 1-\frac{2b}{|d_S|}.
\]

The median of those lower bounds over the 616 items is approximately **0.5573**. Thus P6/P7 passing already implies P10’s median ≥0.5, assuming complete correctly matched inputs. P10 can remain registered, but a hit is not independent evidence of coupling dominance.

Event handling needs an equally explicit limit. Reusing the point-detection reader and reporting paired brackets is consistent with the parent record. A point-time pass does not establish continuous-time agreement.

**Review diagnostic:** comparing W′’s event detections with themselves produces 57 both-observed timing items, of which **15 remain unresolved** under paired brackets at the existing budget. For S2 compared with itself, all 60 both-observed timing items fall within the bracket-based budget. Fixed schedule alone therefore does not remove the event-resolution problem for R/N.

**Action:** retain the historical point-time categories and paired-bracket diagnostic, but label unresolved timing explicitly in the prospective decisions. If event timing controls the next choice, register verified event localization or finer observation before claiming adequate timing accuracy. Do not enlarge τ or reinterpret a zero detection-time difference as identical crossings.

## 9. Costs and conduct are adequate for a bounded screen, with qualifications

**Priority: low.**

F8 reproduces: W′ **655.83 s**, S2 **1,579.70 s**, T **716.54 s**, W4b-2v meter stages **44.35–70.11 s**, and E **2.29 s**. The earlier W4b-2s baseline meter was **21.30 s**; F8’s range applies to the W4b-2v replays.

The proposed run caps provide substantial margin over the historical runs. They are soft caps checked at chunk ends, so they do not bound the duration of an individual stalled or expensive chunk. Revise cost expectations if the host control or arm set changes.

Concurrent elapsed times are affected by contention and power conditions. Keep wall time, accepted native work, discarded evaluations and replay cost separate. The proposed M40 summaries describe retained trajectory work; they do not by themselves measure total sub-model computational cost.

The prelaunch power-source check is a useful improvement over the parent package’s late disclosure. It should explicitly cover B as well as native runs. Recording AC before launch establishes the source at launch, not throughout execution.

**Action:** retain fresh archives, immutable stage JSONs, prelaunch power logging and deviations before a battery launch. Record power changes if observed, and do not interpret an ordinary “proceed” as an implicit exception to the declared AC rule. Preserve partial-run causes and avoid treating soft caps as guaranteed wall-time bounds.

## Verification performed

- Confirmed HEAD is `ee4c4e48b2629233ee421cf96cd0e5b3dae5ec3d`; inspected the preregistration, parent record, prior review, inherited deviations and relevant implementation.
- Used short read-only checks with the repository’s `.venv/bin/python -B`. No pytest suite or build was launched.
- Recomputed all five W4b-2v acceptance readings and accepted-run rung/deck checks; all reproduce.
- Recomputed all **1,800 OBS items** and **80 event items**; their serialized values reproduce the archived E output. The repaired package result remains **“within budget except 644 items.”**
- Recomputed the all-item S2 supplement, including the **616/504** counts, and exercised the repaired incomplete-package behavior.
- Reproduced W′’s full historical identity against W.
- Recomputed accepted host-step statistics, residuals, costs, radial checkpoint step/failure differences and retained wet-monitor counts; inspected M34 replay usage.
- Performed the explicitly labelled clock-only, cap-rounding, attribution and event-bracket review diagnostics above. These performed no physical-model integration.
- **No file was modified, created or deleted. No ParFlow or coupled run was launched. Nothing was committed or pushed.**