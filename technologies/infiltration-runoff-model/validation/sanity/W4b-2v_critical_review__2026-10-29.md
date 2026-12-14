# W4b-2v critical review — numerical qualification

**Reviewed:** 2026-10-29 at `3140d09201fbc6d8447e07e6496b92b61dbb6c2b`.

**Sources:** [record](W4b-2v_numerical_qualification__2026-10-29.md), [pre-registration](../../docs/plans/2026-10-21-W4b-2v-numerical-qualification-prereg.md), [driver and readers](../../parflow/cases/w4b2v.py), [tests](../../network/tests/test_w4b2v.py), and the read-only `~/parflow-runs/w4b2v/`, W4b-2s and W4b-2q archives. New calculations below are labelled as review diagnostics, not replacement registered readings.

## Recommendation

**Keep the registered result: “within budget except 644 items.” The main finding is supported, but the set called “qualified” needs a narrower interpretation before it guides the next experiment.**

Host and interface tolerance sensitivities are small on the baseline schedule. Refining the schedule materially changes the decision-critical storage and exit quantities. All arms complete cleanly, and the terminal checkpoint and identity work are sound. I reproduced the registered calculations.

The most important additional finding comes from using the already-completed S2 run beyond its registered exception subset. **Twenty-three OBS items that passed the W–S1 screen exceed the same budget for W–S2. Sixteen previously passing event items also exceed their timing budget, and one previously jointly censored event changes state.** This does not retroactively change the score. It does mean that “1,024 qualified OBS items and 31 qualified event items” should not become an unrestricted eligibility list for subsequent construction tests.

Proceed with an archive supplement and a bounded time-integration diagnostic. Do not adopt S2 or an extrapolation as a reference yet, and do not change contact placement, capture timing or other physical construction choices on the strength of the present attribution alone.

## 1. What holds up

- **M39 is isolated and useful.** W′ reproduces W's 271 iterate records, 56 series, 80 existing checkpoints, and 271 native deck/pressure comparisons. Its additional terminal checkpoint lets M38 cover the final chunk. I independently reproduced the identity and all five arms' acceptance readers.
- **The comparison settings were actually used.** The accepted-run decks agree with their registered ladder settings: rung 0 throughout, including all 80 tighter-host T runs. Every arm is complete and unflagged. The metering checks reproduce each arm's own accepted trajectory.
- **The registered sensitivity result is reproducible.** All 1,800 OBS entries, 80 event entries, 616 S2 readings, prediction scores and package reading reproduce. The 644 exceptions comprise 616 OBS items and 28 events; the 160 non-comparable entries and 21 jointly censored events are not evidence of qualification.
- **S2 supports a decreasing-difference finding.** All 616 selected differences shrink. I additionally checked their signs: none reverses direction between W→S1 and S1→S2. That supports the reported pattern, while still not proving a limiting solution or a convergence order.
- **The previous review's distinctions survived implementation.** Wall exchange and dry far-boundary exchange are reported separately; reweighting remains diagnostic; S2 does not overwrite historical categories; P10 remains a miss.

The battery-power deviation is a conduct issue, not a demonstrated numerical defect. The late disclosure for B and W′ should remain explicit, but their tests and exact identity provide direct evidence about the results. There is no reason to repeat these runs solely to change the power source. Keep timing/cost comparisons separate from numerical comparisons, particularly for concurrent arms.

## 2. The S2 selection rule limits the forward qualification claim

**Priority: high; archive-only correction before selecting the next gated observable set.**

`stage_E()` computes S2 readings only for `trig['items']`: the 616 comparable OBS entries with W–S1 differences above budget. The event table uses `CONTRIB = (T, I, S1)` and never includes S2, despite §3.4 also promising S2 detection-bracket labels. This follows the registered OBS scoring rule, but it leaves additional information unused in the narrative about what is qualified.

I read S2 through the existing `obs_at()` and `events_of()` functions and compared it directly with W′, using the unchanged τ and budgets. These are **post hoc review diagnostics**:

| Additional W–S2 finding | Count |
|---|---:|
| Previously passing OBS items now beyond τ/9 | 23 |
| Their types | 9 V_F, 7 depth, 6 (ii) out, 1 X_c |
| Previously passing event items now beyond τ/3 | 16 |
| Previously jointly censored event now different in state | 1 |

Examples show why the distinction matters:

| Quantity | W | S1 | S2 | Per-source budget |
|---|---:|---:|---:|---:|
| V_F, row 2, 0.125 d | 0.04210 L | 0.05275 L | 0.06153 L | 0.01111 L |
| V_F, total, rain-off | 54.399 L | 55.031 L | 55.299 L | 0.6953 L |
| X_c, total, t_b | 302.057 L | 304.588 L | 305.349 L | 3.2473 L |
| E2 onset, row 3: shift relative to W | — | −0.005208 d | −0.007812 d | 0.007268 d |

The extra timing exceptions include eight E2 onset rows and its median. Thus “every E2 onset” passes the registered W–S1 screen, but that does not extend to W–S2. E1 depletion on row 4 is jointly censored in W/S1 and observed at the horizon in S2; its timing lower bound is effectively zero, so the changed state does not establish a material continuous-time delay.

There is useful reassurance too: **none** of the 1,024 previously passing OBS items has a successive S2–S1 difference above τ/9. The extra W–S2 exceptions arise from accumulated drift, not a newly enlarged successive difference. Total intake remains comparatively insensitive: the maximum W–S2 difference in T_c is about 1.547 L, or 0.0717 τ; in total (i) net it is about 1.389 L, or 0.0891 τ. The major subsurface-intake deficit remains on every tested arm.

**Action:** preserve the 644 registered exceptions and all predictions. Add a separately labelled all-item S2 supplement, with signed W–S1, S1–S2 and W–S2 differences, events and censor states. Call the 1,024/31 counts **passing the registered three-comparison screen**, rather than generally qualified. Carry the additional evidence into prospective decisions without silently re-scoring history.

Also soften “the total intake is converged” and “the path gap is not a numerical effect of any of the three settings” to “intake passes the declared sensitivity screen, and none of the tested refinements materially closes the path gap.” The latter is a strong useful result; it does not require claiming an unmeasured numerical limit.

## 3. The isolated setting is the schedule; its mechanism still has three parts

**Priority: high; include the sub-model clock and fine-schedule solver interaction in the follow-up.**

S1 changes one driver setting, but that setting controls several numerical operations. Preregistration F4 correctly lists them. The proposed next-step discussion reduces the choice to coupling interval versus host stepping and drops the radial sub-model step cap.

`radial.advance_to()` sets

`dt_cap = (t_target - self.t) * dt_max_frac`.

At unchanged `submodel_dt_frac`, splitting a coupling chunk also reduces the radial integration cap. It additionally changes when contact conditions, availability corrections and pending delivery are updated. The host gets shorter run horizons, different carried/initial steps and different step caps. Therefore this package identifies sensitivity to **the schedule and its dependent time-integration settings**, not specifically a delivery lag or a coupling-only truncation error.

Use accepted trajectory steps for this analysis. The reported 1,248/2,046/3,606 native steps for W′/S1/S2 include discarded interface evaluations and are valid cost counts. The accepted ledger rows contain **366/665/1,193 native steps**, respectively. Neither count alone measures temporal accuracy; actual step lengths, cap activity and restart boundaries are the relevant evidence.

The fine-schedule host residual is a separate reason not to promote S2 immediately. It grows from −79.9 mL on W′ to −301.3 mL on S2, while T tested tightening only on the 80-chunk baseline. The tiny M-I2 discrepancy measures agreement between a replay's meter and its archived ledger, not the host's physical balance residual. “All arms pass the declared closure gates” is correct; “the books are as tight as the baseline's” is too broad.

**Action:** retain ×0.01 and `tol_p = 2e-4 m` as adequate for the tested baseline-schedule screen. Do not automatically transfer that conclusion to a much finer schedule or a changed physical construction. Before using S2 as a reference, register a fine-schedule host-tolerance cross-check, covering both local closure and the same decision quantities. Do not subtract its domain residual from an observable or treat that scalar as a bound on every row.

For mechanism isolation, test radial integration and native integration at fixed coupling boundaries, then compare coupling schedules using sufficiently controlled inner integrators. Merely setting equal `MaxStep` values does not guarantee equal native step histories: restarts and carried steps also change. Short checkpoint probes can diagnose the mechanism, but an accumulated trajectory or registered continuation is needed to bound downstream effects.

## 4. Event resolution needs paired brackets, not a relaxed threshold

**Priority: medium; preserve historical failures, improve the next event contract.**

The record correctly retains the depletion exceptions and identifies eight timed exceptions whose S1 detection falls within W's final detection bracket. This is a limitation of what the observation grid resolves. It does not prove either that the underlying events coincide or that the entire discrepancy is a physical trajectory shift.

For a future comparison, report **both** runs' crossing brackets. If an event is bracketed by `(l_W, u_W]` and `(l_A, u_A]`, the possible signed timing difference lies between `l_A − u_W` and `u_A − l_W`, conditional on the crossing represented by those brackets. Compare that interval with the intended timing budget:

- entirely outside the budget: resolved timing sensitivity;
- entirely inside: within the bracket-based budget;
- overlapping its boundary: unresolved at the available event resolution.

Keep censored states separate and retain their lower bounds. An observed event at t_b versus a censored event at t_b can carry essentially no positive timing bound, as the S2 row-4 example does. Conversely, zero difference between two reported detection times is not proof that their continuous-time events are identical.

This does not require changing the historical τ or excusing P10. Add the paired-bracket reading as a prospective diagnostic. If timing is decision-critical and unresolved, register finer output or event localization with its own verification; do not simply enlarge the tolerance to one coarse chunk. The S2 supplement should also provide the detection-bracket labels promised by the current registration.

## 5. A reader defect can hide an incomplete comparison

**Priority: medium; fix with a regression test before reusing the reader. No effect on this landing.**

`categorize()` deliberately gives a known sensitivity priority over a missing-arm label, while retaining the missing information in `not_read`. That is consistent with deviation 1(c). But `package_reading()` checks only whether the displayed `category` starts with `not read`; it does not inspect the retained `not_read` map on sensitive or closure-failing items.

I executed this counterexample through the current functions:

```python
item = categorize(
    {'T': {'e': None, 'why': 'flag'},
     'I': {'e': 0.0, 'why': None},
     'S1': {'e': 1.0, 'why': None}},
    c_=0.0, tau=0.9, comparable=True, b=0.1)
```

The item correctly says `sensitive (S1)` and retains `not_read={'T': 'flag'}`. Passed to `package_reading()` as a comparable item, it yields **“within budget except 1 items”**, with `n_not_read=0`. The package should report incomplete T while retaining the known S1 sensitivity. The same pattern can affect event items.

**Action:** determine package incompleteness from the underlying missing-arm information as well as explicit missing categories. Add regression cases combining sensitivity or closure failure with an unread arm, for both OBS and events. All arms in W4b-2v were read, so this correction should leave the current package result unchanged.

## 6. Practical next registration

I recommend a bounded sequence rather than immediately buying 30–50 times as many chunks:

1. **Archive-only supplement and reader repair.** Publish the full S2 comparison and paired event brackets. Retain both the registered result and the additional review findings. List the decision-critical quantities explicitly; do not drop early storage or later exit merely because they are currently unqualified.
2. **Fine-schedule host-tolerance check.** Compare S2 with a prospectively chosen tighter host tolerance on the same schedule and unchanged physical laws. Gate completion, local/domain closure and observable sensitivity separately. This addresses the observed residual growth and checks whether the baseline tolerance finding transfers.
3. **Separate the inner time integrators.** At a fixed coupling schedule, tighten the radial cap alone and the host's actual time-step controls alone, with the other controls held fixed. Use the new archive to identify intervals where caps bind and prioritize a bounded design. Retain pending delivery and capture semantics. If a local probe changes the outcome, verify its accumulated effect before choosing the next construction.
4. **Then isolate the coupling interval.** Compare schedules with inner integration sufficiently insensitive for the intended budget. Pre-register how odd host-clock units, forcing switches and event sampling are handled. If this leaves a dominant first-order coupling effect, compare a better coupling algorithm or a targeted finer schedule in its own package, keeping the physical laws fixed.

S2 is a useful finer candidate, not an automatically qualified reference. Even under the post hoc first-order assumption, its remaining storm-time error would be of the order of the latest difference: **1.97 L** for total V_F at 0.167 d and **2.81 L** for outlet exit at 0.208 d. Their per-source budgets are about **0.222 L** each. These estimates are roughly 8.9 and 12.6 times that budget; they are conditional estimates, not bounds. A Richardson extrapolation likewise needs a demonstrated regime, signed differences and checks near emptying and other branch changes before serving as a reference.

The reported 30–50-fold refinement estimate is a useful warning about potential cost, not yet a recommended production schedule. Neither a convergence order nor wall-time scaling across that range has been established. The bounded isolation work can determine whether the cost buys coupling accuracy, inner-solver accuracy, or both.

After numerical control is adequate for the named storage/exit decisions, choose one physical construction hypothesis using matched pressure and flux histories. The active-dry-wall experiment remains necessary before broader adoption, but need not precede this same-window numerical diagnosis. Keep the ladder and W5 downstream.

## Verification performed

- Ran `network/tests/test_w4b2v.py` and `network/tests/test_w4b2s.py`: **39 passed in 109.54 s**.
- Independently rebuilt every arm's acceptance output, terminal M38 reading and accepted-run rung/deck check; all matched the landing.
- Recomputed all 1,800 OBS readings, 80 event readings, 616 S2 readings, trigger, package and prediction scores; all matched.
- Recomputed W′'s full identity, including all 271 native deck/pressure comparisons; all passed.
- Read S2 across the full observable/event set for the explicitly post hoc diagnostics above; checked signed refinement differences and counted accepted native steps. Exercised the package-completeness counterexample separately.
- Only this review document was added. No experiment archive or implementation was modified, no new ParFlow run was launched, and nothing was committed or pushed.
