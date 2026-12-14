# W4b-2x critical review — the crossed chunk-73 test (landed)

**Reviewed:** 2026-11-05 at `24b1cfa`

**Sources:** The [landed record](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2x_crossed_chunk73__2026-11-05.md:1), [registration and governing amendments](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-04-W4b-2x-crossed-chunk73-prereg.md:254), [preregistration review](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2x_prereg_critical_review__2026-11-04.md:1), [W4b-2m review integration](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2m_candidate_tolerance__2026-11-03.md:209), [landed W4b-2m review](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2m_critical_review__2026-11-04.md:181), the driver and tests, the specified inherited helpers, and the W4b-2x/W4b-2k/W4b-2m archives.

All additional calculations and counterexamples below are **review diagnostics**, not newly registered experimental results.

## Recommendation

**Accept with corrections. Retain both “seed-led” readings and all eight prediction hits.**

The numerical result survives reconstruction from the archives. All 16 cells are complete, all four identity controls hold, and the scaled-seed intervention dominates the endpoint pond difference at both caps. I found no landed staging, meter, identity, contrast or scoring error that changes those conclusions.

Corrections are needed to:

- distinguish the beginning and end of I32’s first capped step;
- qualify the startup interpretation without discarding useful early archive evidence;
- replace the claim that the small effects are unresolved *because of* the individual domain residuals;
- describe approximate endpoint additivity and nearly unchanged S/F effects precisely;
- correct the statement that the C32 I32 decks equal the booked H32′ deck;
- repair a launch-deadline enforcement gap and complete the promised adversarial tests;
- expand §7’s error list accordingly.

My recommended sequence is **retain the all-chunk archive audit below → register a frozen seed-rule comparison → make the candidate decision explicit**. An unchanged-M41′ K′ remains a valid registered alternative for confirming the existing candidate. A diagnostic seed-rule comparison does not itself change M41′.

## 1. The landed numerical reading reproduces

**Priority: high — verified; retain the result.**

I reconstructed the 16 meters and stopping-norm checks, covering **808 accepted steps**, and compared their results with X. I then reproduced EX and summary in memory, intercepting their output writes. They agree with the archived JSONs, apart from EX’s newly measured execution duration.

The endpoint ponds reproduce as follows; these are registered results, rounded here:

| Cell | C32 steps | C32 pond, L | C64 steps | C64 pond, L |
|---|---:|---:|---:|---:|
| S16F16I16 | 33 | 0.399618797668 | 65 | 0.440809935244 |
| S16F16I32 | 36 | 0.436847982027 | 68 | 0.452843164938 |
| S16F32I16 | 33 | 0.399733800369 | 65 | 0.440924801019 |
| S16F32I32 | 36 | 0.436962904206 | 68 | 0.452958017010 |
| S32F16I16 | 33 | 0.399556136893 | 65 | 0.440748455453 |
| S32F16I32 | 36 | 0.436785312622 | 68 | 0.452781643611 |
| S32F32I16 | 33 | 0.399671139974 | 65 | 0.440863323638 |
| S32F32I32 | 36 | 0.436900235085 | 68 | 0.452896495167 |

The seven effects and G also reproduce, including an independent matrix calculation of the factorial contrasts:

| Quantity, L | C32 | C64 |
|---|---:|---:|
| E_S | −6.26649240149e−05 | −6.15000855897e−05 |
| E_F | +1.14962606226e−04 | +1.14859396661e−04 |
| E_I | +0.0372291397592 | +0.0120332013428 |
| E_SF | +1.66189492723e−10 | +4.73705102921e−10 |
| E_SI | −4.33867893002e−09 | −2.14994853309e−08 |
| E_FI | −4.02852574494e−08 | −7.58297064030e−09 |
| E_SFI | −2.36230895956e−11 | −7.31368576812e−10 |
| G | +0.0372814374178 | +0.0120865599225 |

For both caps, the computed four-term sum equals G at the stored precision, satisfying the `1e-12 L` requirement. E_I/G is **0.998597220** and **0.995585296**. The signs and magnitudes comfortably satisfy the registered leadership screen; rounding cannot change either classification. See [effects and reading implementation](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2x.py:536), [C32 effects](/Users/arik/parflow-runs/w4b2x/W4b2x_EX.json:1209) and [C64 effects](/Users/arik/parflow-runs/w4b2x/W4b2x_EX.json:1584).

The four controls reproduce against W32/s1, W16/s2, W32/s2 and W16/s4 using final dumps **36, 33, 68 and 65**, respectively. All **22 clauses** pass. End pressures are exactly equal, endpoint ponds are the same floats, and C32 S32F32I32 passes M-I1 and M-I2, with M-I1 exact. The final-dump selection is correct at [w4b2x.py:507](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2x.py:507).

**Action:** Preserve the endpoint table, effects, identities and two registered readings.

## 2. The interventions are clean as built, and the changed cells were not validated by inappropriate ledger gates

**Priority: medium — verified, with a wording correction.**

At either fixed cap, changing I changes **only `TimeStep.InitialStep` in the deck**. The two original databases differ only in `InitialStep` and `MaxStep`; replay scaling makes the latter equal. Changing S or F changes no deck key or filename: it changes the selected pressure or source file’s contents.

I checked all staged input hashes against their independently selected twins. The six fixed PFBs are byte-identical between twins. All eight `.dist` companions are also identical between twins and contain `0\n`. Thus taking fixed inputs from I’s twin introduces no additional numerical intervention.

Each cell has the exact `replay_db(D_I, 1, sd)[0]` database, including the complete key set, its registered cap and seed, and unchanged **`ResidualTol=1e-9`**. The archived input manifests and present input files agree. The same resolved command, executable hashes and recorded effective thread environment occur at all 16 launches; `OMP_NUM_THREADS=1`. There is no level-dependent launch setting in the implementation. See [staging and deck checks](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2x.py:123) and [input checks](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2x.py:179).

The adapter is correctly restricted:

- C32 S32F32I32 alone receives `gates=True`, against H32′.
- Every cell receives `booked=False`.
- The other 15 cells receive no M-I1/M-I2 ledger validation.
- `tables_equal` is descriptive and does not enter completeness.

I additionally metered a changed C32 I32 cell with ledger objects that raise on any access. It passed without accessing those ledgers. This is a **review diagnostic** confirming the actual inherited path, beyond the adapter’s argument test. See [meter adapter](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2x.py:258) and [inherited meter](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2k.py:450).

The four true `tables_equal` values do **not** breach §9-5’s validity contract. Its expectation that every changed cell would have unequal tables was wrong. In these failure-free solves, the controller clock depends on the time-step settings; changing S or F does not change it.

However, [record:174](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2x_crossed_chunk73__2026-11-05.md:174) incorrectly says these decks equal H32′’s booked deck. The booked database has **203 keys**, while the replay has **206**: three print keys are added and `DumpInterval` changes to `-1`. Their **time-step settings** match.

**Action:** Correct “decks equal” to “time-step settings match,” qualify the table explanation by the absence of failed attempts, and record §9-5’s expectation as mistaken rather than a failed gate.

## 3. Completeness, spatial reporting and prescribed removal reproduce

**Priority: medium — verified; retain their stated scope.**

All eight completeness predicates hold for every cell. Specifically:

- the expected factor tuples occur once each;
- deck, input and post-run checks pass;
- every child returned zero and was uncapped;
- reconstructed clocks finish at `0.004066 d`;
- pressure and saturation dumps cover every index `0..N`;
- meters complete without exceptions;
- mapped histories and reconstructed norms pass;
- finite endpoint pond and both sets of 19 row quantities are present;
- all launches occurred well inside the deadline.

`press.00000` equals the selected S array exactly. Source reconciliation is **2.220446049250313e−16** throughout. No failed solver attempt occurred. The largest reconstructed L2 relative discrepancy is **4.10e−10**; the largest stopping max-norm/tolerance ratio is **0.980187**, below one. The checks are wired correctly at [post_gate](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2x.py:222) and [cell/cap completeness](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2x.py:437).

The conditional effects, registered drain-down values, rowwise contrasts, start quantities, removal, drying and end-pressure comparisons reproduce. In particular:

- E_I is positive, E_S negative and E_F positive in every endpoint sump row.
- Each start’s eight occurrences have identical initial row quantities.
- Initial sump ponds are **9.891864086906 L** and **9.891752770636 L**.
- The respective sump-top source removals equal those initial ponds.
- Crossed S/F combinations have the stated **±0.000111316271 L** discrepancy.
- No initially wet sump row reaches zero pond at an archived step.

The source difference includes **+0.000111316271 L** in the sump-top removal and **+0.000087223217 L** elsewhere. Its whole-field role must remain explicit.

The small endpoint S effect does not make the starting fields generally interchangeable. S16 endpoint fields still differ from the reference by up to approximately **0.122–0.127 m**, whereas changing I with S32 gives maxima around **0.00431 m** or **0.00104 m**. The primary endpoint sum is selective.

**Action:** Retain these reports and the distinction between prescribed-input numerical consistency and coupled admissibility. Do not promote pond leadership into leadership over the full pressure field.

## 4. “In place early, then carried” is supported descriptively; the timing and interpolation explanation need tightening

**Priority: high.**

The registered interpolation gives:

| Elapsed time, d | C32 E_I, L | C64 E_I, L |
|---|---:|---:|
| 0.0005 | 0.039895334 | 0.012745426 |
| 0.001 | 0.037487083 | 0.012104135 |
| 0.002 | 0.037359757 | 0.012069940 |
| 0.003 | 0.037289841 | 0.012050456 |
| 0.004066 | 0.037229140 | 0.012033201 |

Thus the record’s practical observation is sound: the seed-associated difference is already present early, and its subsequent change is small. From `0.001 d` to the endpoint, the decrease is about **0.693%** and **0.589%** of the endpoint effect.

The first capped-step timing needs explicit endpoints:

| Cap | I32’s first capped step | Step begins, d | Step ends, d |
|---|---:|---:|---:|
| C32 | 8 | 0.0003885807419 | 0.0005155807419 |
| C64 | 8 | 0.00019429037095 | 0.00025779037095 |

The record’s `0.00039` and `0.00019 d` are the **beginnings** of those steps. They are not accepted frame-8 times. See [C32 log:24](/Users/arik/parflow-runs/w4b2x/C32/S32F32I32/c0073r2a0.out.log:24) and [C64 log:24](/Users/arik/parflow-runs/w4b2x/C64/S32F32I32/c0073r2a0.out.log:24).

The exclusion of early interpolated zig-zags is sensible as a refusal to infer a detailed mechanism from them. But “because of interpolation” is too categorical, and `0.0005 d` is not an accuracy boundary that removes interpolation uncertainty. The registered points are descriptive interpolants too.

**Review diagnostic — better archive-only localization:**

- Within either cap, the I16 and I32 grids share **only frame zero and the final time**, even allowing `1e-12 d` matching tolerance. There are no intermediate common accepted times to compare directly.
- All 16 sampled pond histories decrease strictly.
- Averaging over S and F, C32 I16 has **9.773865827 L** at `0.000127 d`; I32 still has **9.795999051 L** at the *later* `0.0001367327 d`.
- At C32’s end of the I32 growth ramp, I32 has **9.360730941 L** at `0.0003885807419 d`, versus I16’s **9.333957635 L** at the earlier `0.000381 d`.
- The corresponding later-versus-earlier excesses at C64 are **0.007028622 L** and **0.010224200 L**.

These are raw accepted-state comparisons, not interpolation products. They show an early separation of the sampled histories. They do not give exact synchronous contrasts; monotone between-frame bounds would still be assumptions about the reconstruction.

Per-step pond changes and rates are also useful, provided their unequal intervals remain visible. For example, in C32 S32F32, the I16 first-step mean pond-loss rate is about **929 L/d**, while I32’s first three are approximately **239, 465 and 729 L/d**. The loss rate is changing rapidly during startup, so straight-line interpolation can manufacture alternating contrast slopes.

Finally, I changes the growth ramp, the phase of subsequent capped steps and the final shortened step. It does not isolate the first step alone.

**Action:** Keep “the seed-associated endpoint difference is largely established early and changes little after 0.001 d.” State the first capped step’s interval, label all interpolated contrasts as descriptive, and replace the blanket dismissal of early values with the raw-step evidence and its limits.

## 5. The small-effect caveat uses the wrong uncertainty argument

**Priority: medium.**

The caution against treating E_S and E_F as demonstrated physical accuracy is appropriate. The reason given at [record:53](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2x_crossed_chunk73__2026-11-05.md:53) is too strong and insufficiently targeted.

An individual run’s domain balance residual is **not an error bar on sump pond**, nor automatically an error bar on a deterministic paired contrast. S and F comparisons at fixed I use identical accepted step tables. Their residual errors can be strongly correlated.

**Review diagnostic — factorial contrasts of `resid_ss_meter`, in L:**

| Residual contrast | C32 | C64 |
|---|---:|---:|
| S | −4.13e−08 | −5.20e−07 |
| F | −3.52e−10 | +2.49e−08 |

The largest individual conditional residual differences are approximately:

- S: **6.36e−08 L** at C32 and **1.10e−06 L** at C64;
- F: **9.63e−09 L** at C32 and **1.96e−07 L** at C64.

These are much smaller than the corresponding pond effects. The meter-region closure contrasts are smaller still.

This does **not** establish bounds on pond error: residual cancellation and solution sensitivity prevent that inference. It does show why comparing E_S/E_F solely with each run’s absolute domain residual is a poor basis for declaring them unresolved.

The appropriate distinction is:

- the small effects are reproducible, signed differences of these numerical solves;
- their accuracy as continuum sensitivities has not been established by a paired tolerance/refinement study.

The post hoc arithmetic is sound and correctly labelled. E_F is close to the **0.000111316271 L** smaller pond removal, while E_S has the sign of the smaller initial pond and is about **56%** of that difference at C32. This remains descriptive: F also changes subsurface exchange, and S changes the full pressure field.

**Action:** Replace “not resolved values” with a statement about unestablished numerical accuracy. Retain their smallness relative to G and the explicitly non-decompositional arithmetic. Require a paired tolerance check only if a future decision depends on their precise values.

## 6. Approximate endpoint additivity is established; convergence and startup-error order are not

**Priority: medium.**

“Leadership in every corner” is supported here. Each conditional I effect is positive and vastly larger than any conditional S or F effect. Every interaction is below `5e−08 L`, and every factor’s conditional-effect spread is below `1e−07 L`.

Nevertheless, **“approximately additive for the tested endpoint response”** is more accurate than “the response is additive.” The interactions are nonzero, and this observation concerns the specified levels and endpoint pond, not the whole trajectory or state. See [record:33](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2x_crossed_chunk73__2026-11-05.md:33).

“E_I shrinks with the cap; E_S and E_F do not” also needs revision:

- E_I’s ratio is **0.3232199675**.
- E_S’s ratio is **0.9814116359**.
- E_F’s ratio is **0.9991022336**.

All three magnitudes decrease. The supported distinction is that **E_I decreases substantially while E_S and E_F remain nearly unchanged under this joint cap/seed scaling**.

There is no contradiction between a larger startup step leaving less pond and W32’s ladder rising as the cap shrinks. Both observations are compatible with refinement reducing numerical drainage in this transient. They do not establish which finite-step result is closer to the solution. The rapidly increasing early loss rate makes an endpoint-flux integration explanation plausible, but that remains a mechanism hypothesis.

**Review diagnostic:** `−log2(0.3232199675) = 1.62941`. This is an apparent exponent of the **difference between two startup schedules**, over two jointly scaled settings. It is not an established order of either solution’s error. There is no reference solution, no demonstrated asymptotic regime, and leading errors can cancel in a contrast. The growth-ramp duration, grid phase and final remainder also change.

The unread E_SF and E_SFI ratios are correctly withheld because their C32 denominators are below `1e−9 L`. The other interaction ratios are computable but carry no useful accuracy reading. P8 correctly uses the magnitude ratio separately.

**Action:** Narrow the additivity and shrinkage wording. Keep §9-7’s exclusion of convergence claims and do not use 1.63 as a startup-error order estimate.

## 7. The all-chunk carry audit is informative and should precede the next registration

**Priority: high.**

I performed the proposed archive-only audit across **all 80 booked chunks of each twin**, using their ledgers, decks and logs.

**Review diagnostic:**

| Audit quantity | H16′ | H32′ |
|---|---:|---:|
| Accepted steps across 80 chunks | 1,360 | 2,723 |
| Deck seed equals cap | 64/80 | 3/80 |
| First accepted step equals cap | 66/80 | 9/80 |
| Final step shortened from the controller’s next proposed step | 17/80 | 80/80 |

Every booked seed reconciles with the implementation’s carry, clamp, rounding and retry rules. H32′ chunk 76 additionally includes the `d1` dump retry’s seed reduction. The relevant implementation is [parflow_host.py:929](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:929), [retry construction:949](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:949) and [carry update:1022](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:1022).

Thus “every chunk carries the previous chunk’s **shortened** last step” is too broad. The first chunk has its initialization rule; later chunks carry the last accepted step, which need not be shortened. Clamping, rounding and retries intervene before the deck is written.

The immediately following chunk is particularly relevant:

| Chunk 74 quantity | H16′ | H32′ |
|---|---:|---:|
| Chunk 73 last accepted step, d | 0.000002 | ≈0.000121419258 |
| Chunk 74 deck seed, d | 0.000002 | 0.000121 |
| Chunk 74 cap, d | 0.001302 | 0.000651 |
| Chunk 74 first accepted step, d | 0.0000026 | 0.0001573 |
| Chunk 74 steps | 37 | 35 |

These clocks appear directly in [H16′ chunk 74](/Users/arik/parflow-runs/w4b2k/H16p/c0074r3a0.out.log:18) and [H32′ chunk 74](/Users/arik/parflow-runs/w4b2k/H32p/c0074r3a0.out.log:18).

The finer-cap twin therefore starts chunk 74 with a much larger first step and takes fewer steps. This does not establish a chunk-74 solution effect, but it makes a chunk-73-only account of the later coupled response inadequate.

**Action:** Carry this audit into the next registration. Require per-chunk proposed seeds, written seeds, first accepted steps, caps, last full steps, terminal remainders and retry adjustments. Examine chunk 74 as well as 73 before selecting diagnostic cases.

## 8. The seed-rule comparison and unchanged K′ answer different questions; the proposed lean is reasonable

**Priority: high.**

The governing [§9-10](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-04-W4b-2x-crossed-chunk73-prereg.md:405) permits either a separately registered seed-rule comparison or K′ with M41′ unchanged. The required inspection of conditional effects and drain-down has now been done.

I support **the seed-rule comparison first as a diagnostic**, particularly if changing M41′ is under consideration. K′ changes the cap and regenerates the carried remainders through its preceding coupled history. It cannot isolate the seed rule’s contribution.

That does not make unchanged K′ a flawed confirmation experiment. For confirmation of the existing candidate, its carry rule is part of the candidate. The restriction against changing M41′ before such a K′ is correct. Comparing alternatives in isolated frozen replays does not violate it.

The next registration should specify:

1. **The question:** diagnose the existing rule, compare candidate rules, or confirm the existing coupled candidate.
2. **Exact algorithms:** carry source, clamp order, base-unit rounding, growth, minimum step, terminal clipping and retry treatment. Define “last full step” operationally.
3. **Actual rounded caps:** including `0.000064 d` for chunk 73 at /64, not W4b-2x’s `0.0000635 d`.
4. **Controlled comparisons:** compare rules at the same cap and frozen S/F inputs; if comparing caps, preserve a matrix that separates rule and cap effects. Holding an archived carry fixed is a counterfactual, not a prediction of K′’s carry.
5. **Identity and validity:** unchanged controls, exact provenance, complete clocks/dumps, rebuilt norms, and no coupled-ledger gate on changed frozen cells.
6. **Responses and decisions:** endpoint pond, raw startup histories, row quantities, relevant balances and pressure differences; predeclared accuracy or operational criteria for choosing a rule. A smaller remainder alone is not evidence of greater accuracy.
7. **Coupled follow-through:** all-chunk clock reporting, the established acceptance/meter/OBS requirements, and the finest-setting tolerance check before qualification.

W4b-2k’s **37 host′ exceedances at 0.292 d remain exceedances**. W4b-2x identifies the dominant numerical control of the frozen chunk-73 gap; it neither explains nor removes those later coupled exceedances.

W4b-2m’s **0.062 b projection remains a conditional reference calculation**. This result makes its dependence on the chosen startup family more explicit; it does not turn it into a scored K′ expectation. The earlier alternative-family calculation near **0.160 b** remains a warning about that dependence, not a competing forecast.

**Action:** Register the frozen rule comparison first if pursuing the diagnostic lean. Keep production M41′ unchanged until the candidate decision is explicit. If choosing unchanged K′ first, state its confirmation purpose and retain the prohibition on a scored 0.292 d expectation drawn from this test.

## 9. A real deadline enforcement gap remains in `x_run`

**Priority: medium — no landed numerical consequence.**

At [w4b2x.py:370](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2x.py:370), the remaining time is computed before power inspection, executable hashing and the git call. No clock check occurs again immediately before invoking the bounded launcher. `before_deadline=True` is then assigned unconditionally.

**Review diagnostic, entirely mocked in memory:** with the clock at 599 seconds against a 600-second deadline, I made the power read advance the clock to 601 seconds. The launcher was still called at 601 with a one-second allowance, and the record said `before_deadline=True`.

That violates §9-8’s “no cell launches after 10 min” contract. The existing deadline tests advance time during staging and meters, but miss this intervening prelaunch work.

This did not affect the landed run: its entire X stage lasted **28.806 s**, and recorded child allowances ranged from approximately **573.31 to 599.67 s**.

The power-stop path itself implements the registered rule: a prelaunch non-AC reading without a deviation prevents that launch and all later launches.

**Action:** Recompute remaining time after power/provenance preparation, immediately before launch; derive the recorded deadline predicate and child allowance from that check. Add the counterexample above. Preserve the landed evidence.

## 10. The tests are substantial, but the claim of complete §9-11 coverage is inaccurate

**Priority: medium.**

The archived B suite contains **86 passing tests**: W4b-2x 19, W4b-2m 14, W4b-2k 19, W4b-2h 16 and W4b-2j 18, with no failures or skips. The tests cover most of the amended contracts well.

Two explicit promises remain incomplete:

- **No launch after a failed input gate:** the suite tests `input_gate` and completeness failures, but does not drive `x_run` with a failed input gate and assert that the launcher is untouched. I exercised that path in memory; the implementation correctly refuses the launch.
- **Both adjacent floats at every leadership boundary:** U5 checks the exact boundaries and selected outside neighbors, but not both sides of each threshold as promised. The additional inside-neighbor checks passed in this review.

See [registration:423](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-04-W4b-2x-crossed-chunk73-prereg.md:423), [U5:385](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2x.py:385) and [deadline tests:519](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2x.py:519).

The meter tests correctly verify adapter arguments and staged-source removal, but the source-removal helper test is weaker than exercising the inherited meter with an unusable ledger on a changed cell. The review diagnostic in finding 2 supplies that check for the landed archive.

There is also a small scoring-contract hole at [w4b2x.py:656](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2x.py:656): `score_predictions({}, None)` scores P1 as a miss because missing `all_pass` becomes false. Under §9-9, that fact is unread. The archived B record is complete, so this does not change P1.

**Action:** Add the missing launch, boundary and deadline cases; distinguish absent P1 evidence from explicit failure. Describe the existing suite as broad coverage, not complete satisfaction of every promised adversarial case.

## 11. The eight hits are honest; the error list is not yet complete

**Priority: medium.**

All clause scores reproduce:

- P1: B passes.
- P2: all 22 identity clauses pass.
- P3/P7: complete C32/C64 read seed-led.
- P4: E_I lies within the registered interval.
- P5: both small-main-effect clauses pass.
- P6: all four interaction clauses pass.
- P8: the eligible magnitude ratio is **0.3232199675**, within `[0.2, 0.6]`.

The record correctly says these hits do not validate the heuristic reasoning. Small initial regional differences did not mathematically bound E_S, small source totals did not bound E_F, and the known G ratio was not advance identification of E_I’s ratio. P2 remains reproducibility evidence for known controls.

The U4 correction at `31872d9` is exactly the disclosed tuple-key unpacking repair. It does not alter the prediction rule. P1 concerns the first B record after the build, so the intentional pre-code failures and build-time correction do not make P1 a miss.

However, [record §7](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2x_crossed_chunk73__2026-11-05.md:210) should now include the deadline gap, incomplete test promises, booked-deck wording, startup-time ambiguity and small-effect uncertainty argument. The two passages explicitly labelled post hoc are appropriately labelled; additional calculations adopted from this review must likewise remain review diagnostics.

**Action:** Preserve all scores and expand §7. Do not retrospectively change predictions or introduce a new primary response.

## 12. Conduct and provenance are consistent with the registered sequence

**Priority: low — verified within the archive’s limits.**

The stage JSONs and logs support the stated chronology:

| Stage | Start, 2026-11-05 | Recorded duration |
|---|---|---:|
| B | 13:25:44 | 149.877 s |
| X | 13:28:29 | 28.806 s |
| EX | 13:29:15 | approximately 0.3 s |
| Summary | 13:29:23 | archive reading |

B and X record HEAD **`dbb5f7b`**, with empty run-path status. `_bound` therefore binds the landed X to B as specified. The landing commit changes documentation, not the tested driver or shared numerical helpers.

AC power, 100% charged, is stored before B and X and before and after all 16 launches. Each launch records the same executable hash:

`546cca54e4529564b2cd140ca707d773e681678f773f63701504425433e18faa`

The currently readable executable has that hash. Child durations span **1.006–1.715 s**. Parent thread variables are unset, while the recorded child environment correctly has `OMP_NUM_THREADS=1`.

The code refuses existing cell directories and existing stage records. The archive contains the expected 16 directories and stage outputs. This supports the fresh-directory/write-once account; it is not an independent historical proof that archive files were never altered.

The archive-only dry check is documented in the [build plan row](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-09-23-represented-network-plan.md:586), committed at `dbb5f7b` before B. Its described scope—construction, hashes, existing W controls and prescribed removal—is appropriate preflight work. The production stage dataflow does not consume scratchpad output. The scratch execution and historical “19 failures before code” are documented build history, not separately recoverable execution records in the supplied B archive.

**Action:** Retain the conduct account, with these evidentiary limits. No conduct issue invalidates the landed numerical result.

## Verification performed

- Confirmed HEAD `24b1cfa` and inspected the registration, amendment, test-correction, driver, build-note and landing commit sequence.
- Read the specified records, prior reviews, stage JSONs/logs, JUnit archive, driver, tests and relevant inherited code.
- Rechecked all 16 decks, all **256 input/`.dist` hash instances**, factor provenance and fixed-input equality.
- Reconstructed all **808 crossed-replay accepted steps**, meters, stopping norms, post-run checks and pond trajectories.
- Recomputed the four final-dump identities, all seven effects and G, conditional effects, drain-down, rowwise contrasts, start quantities, removal/drying, pressure differences and cross-cap ratios.
- Reproduced EX and summary with writes intercepted; all scientific fields and prediction clauses match.
- Executed six existing pure test functions in memory, additional boundary checks, the failed-input launch check and the mocked deadline counterexample.
- Exercised a changed-cell meter with poisoned ledger access to verify that no ledger/booked gate validated it.
- Audited all **160 booked H16′/H32′ chunks**, covering **4,083 accepted steps**, for caps, seeds, reconstructed clocks, carried steps, rounding and retry adjustments.
- **No file was modified, created or deleted; no commit was made; no ParFlow or coupled run was launched.**