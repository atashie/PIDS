# W4b-2h prereg critical review — the host step

**Reviewed:** 2026-10-30 at `df6307c`

**Sources:** [W4b-2h registration](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-10-30-W4b-2h-host-step-prereg.md); [W4b-2j parent record, §§3–4 and §9](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2j_joint_inner_arm__2026-10-30.md:119); [landed W4b-2j critical review, especially §9](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2j_critical_review__2026-10-30.md:350), untracked; [W4b-2j registration and deviations](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-10-30-W4b-2j-joint-inner-arm-prereg.md); [W4b-2i record §9.6](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2i_inner_integrators__2026-10-29.md:373); the cited implementation and git history; and the read-only archives under `/Users/arik/parflow-runs/{w4b2j,w4b2i,w4b2v}`, with their referenced baseline, tolerance and meter records.

All new calculations and synthetic examples below are **review diagnostics**, not registered experimental results.

## Recommendation

**Amend first. Keep H16 and H32. The experiment does not need a wholesale redesign, but the present decision logic should not be built unchanged.**

The principal amendments, in priority order, are:

1. **Require complete, finite, accepted comparison coverage before selecting or confirming a candidate.** “Every comparable item both read” can pass after silently excluding most of the trajectory. Add an explicit incomplete/unread outcome.
2. **Treat the candidate table as a prospective search rule, not a deduction that individual controls are settled at the selected setting.** The mixed branches transfer evidence across untested settings. The joint K can test combined sensitivity, but cannot repair that attribution.
3. **Define “confirmed” as a finite OBS comparison, with acceptance, closure, instrumentation and event status reported separately and carried into the next decision.** Distinguish a numerical exceedance from an unsuccessful or unread confirmation.
4. **Replace “bit-equal on every file” with an executable, same-schema numerical identity specification.** Freeze executable/environment provenance as well as source code.
5. **Correct F4, strengthen prediction scoring against missing coverage, and make §5’s outcome mapping conditional on what was actually established.**

F1–F3, F5 and F6 substantively reproduce, with qualifications below. **F4 contains a numerical error:** the eight settlement failures span approximately **0.334–0.349 b**, not 0.341–0.349 b.

## 1. The settlement rules can pass an incomplete comparison

**Priority: high.**

Both screening rules and the confirmation use “every comparable item both read.” The confirmation additionally requires K to reach \(t_b\) accepted, but does not explicitly impose that requirement on C or require the full expected item set. See [prereg:114](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-10-30-W4b-2h-host-step-prereg.md:114).

This is a concrete inherited weakness. [`settled`](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2j.py:314) drops missing or unread pairs and passes whenever the remaining set is nonempty and has no exceedance. It does not enforce 1,640 items, eight endpoints, complete acceptance or finite values.

**Review diagnostic:** I copied the landed J2 item records in memory and marked everything after the first endpoint unread with reason `cap`. Against the unchanged J items, the inherited reader returned:

```text
reading: settled at J
n: 205
max_over_b: 0.03686631212726
```

The complete archived comparison has 1,640 items and fails on eight. A separate in-memory NaN example also returned “settled at J”: the reader does not reject NaN before applying its exceedance comparison.

Neither example invalidates the landed archives. They demonstrate why this reader cannot supply a candidate-selection gate unchanged.

There is another naming trap: the inherited `accepted` boolean means A4–A9 passed on the portion run. It is not the complete acceptance result, which also considers completion and flags. See [w4b2v.py:789](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2v.py:789), [w4b2v.py:844](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2v.py:844), and [w4b2s.py:594](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2s.py:594).

**Action:** Register a three-state result for each comparison: **pass, numerical exceedance, incomplete/invalid**. A pass must require the exact expected 1,640 unique keys, finite values and positive finite budgets, all eight endpoints readable, complete acceptance, and the rung rule on both sides. Partial comparisons may be reported descriptively but must not select or confirm C. Test missing endpoints, missing keys, duplicates, NaN, failed meters, flags and rung exclusions.

## 2. The contrasts isolate parameter interventions; the mixed candidate branches do not establish settlement at C

**Priority: high.**

The proposed primary comparisons are sound at their stated settings:

| Contrast | What it establishes |
|---|---|
| H16 − J | Effect of changing the host-cap policy from /8 to /16 at radial 1/128 and 40 network substeps |
| J2 − H16 | Combined radial 1/128→1/256 and network 40→80 refinement at host /16 |
| H32 − H16 | Effect of changing the host-cap policy from /16 to /32 at radial 1/128 and 40 substeps |

This follows from the registered settings and the argument forwarding in [w4b2j.py:513](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2j.py:513) and [w4b_ladder.py:1175](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b_ladder.py:1175).

“Host-cap policy” is the precise interpretation. Changing the cap also clamps the initial step and changes terminal remainders and subsequent carries. It does not bisect an otherwise fixed realized host grid. See [parflow_host.py:929](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:929) and [parflow_host.py:1022](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:1022).

J2’s simultaneous radial/network refinement does **not** confound H32−H16: neither endpoint of that comparison uses J2’s settings. It does limit where that host result applies.

The [candidate table](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-10-30-W4b-2h-host-step-prereg.md:118) needs the following interpretation:

| Screen results | Registered C and K | Review |
|---|---|---|
| Host pass; radial/network pass | C = H16; K = (1/256, /32, 80) | Best-supported branch. Both preliminary comparisons originate at H16; K directly tests their combined refinement. Separate passes still do not guarantee the joint pass. |
| Host fail; radial/network pass | C = H32; K = (1/256, /64, 80) | H32 is a reasonable **provisional candidate**, but radial/network smallness was measured at /16. Neither radial/network smallness at /32 nor host settlement at /32 has been established. |
| Host pass; radial/network fail | C = J2; K = (1/512, /32, 160) | J2 is a reasonable **provisional candidate**, but the host screen was measured at 1/128 and 40 substeps. It does not establish host settlement at J2’s radial/network settings. |
| Both fail | No C; no K | A defensible conservative stopping rule. It means this rule selects no candidate, not that no acceptable combination exists. The two failures may concern different items. |

Every listed K is correctly one further joint refinement of its listed C. **Each is the right single arm for that joint question. None is a universal confirmation of the individual controls.**

**Review diagnostic, synthetic:** a joint difference of \(+0.1b\) could consist of a host contribution of \(+0.8b\) and a radial/network contribution of \(-0.7b\) along an unobserved refinement path. The joint screen passes while neither component is small. This is a logical counterexample, not a prediction of these runs.

A host-only K would answer a different question and would omit the joint check requested by the parent review. Conversely, the useful additional arm

\[
L=(1/256,\ /32,\ 80)
\]

would measure radial/network refinement at /32 through L−H32 and host refinement at J2’s settings through L−J2. It is already K in the first branch, but is absent in the mixed branches.

**Action:** Keep the table if C is explicitly provisional and “confirmed” means only “passes one complete joint OBS refinement screen on K_fo.” If component settlement at the selected C is required, add the missing matched contrasts prospectively; one diagonal K cannot establish all of them. In the first branch, register K−H32 and K−J2 as additional signed reports: both are available without another run.

## 3. The path split is useful, but cannot support error fractions or a general refinement trend

**Priority: medium.**

The identity

\[
J2-J=(H16-J)+(J2-H16)
\]

is exact item by item, apart from arithmetic roundoff. It splits a particular path through the settings: host first, radial/network second. The wording at [prereg:108](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-10-30-W4b-2h-host-step-prereg.md:108) correctly disclaims a causal decomposition and fractions of error.

It can establish the signed size of each intervention on that path, including reinforcement or cancellation. It cannot establish:

- the split on the reverse path;
- separate radial and network effects;
- error against an unknown limit;
- monotonic behavior under another refinement.

**Review diagnostic:** recomputation gives 269 sign reversals among 1,576 items with two nonzero successive increments, and 127 among the 306 items used for the reported ratio. The latter is especially relevant: substantial previous responses also reverse. These reversals do not prove cancellation in any future K, but they undermine a general monotonicity assumption.

**Action:** Preserve signed vectors for all 1,640 items, with readable coverage, rather than limiting the displayed split to the eight depth rows. Report cancellation explicitly where it occurs. In the first candidate branch, also report the available interaction

\[
K-H32-J2+H16,
\]

which measures how the two finite interventions depend on their order/settings within that rectangle.

## 4. “Every item” is defensible; \(b/3\) is a policy threshold, not a derived error bound

**Priority: medium.**

For a claim covering all registered observables, a maximum over the complete item set is appropriate. Replacing it with a median or pass percentage would permit a known limiting observable to fail. The correlated depth rows should not, however, be presented as independent statistical evidence.

With \(b=\tau/9\), the OBS settlement threshold is \(\tau/27\). That is a deliberately strict finite-sensitivity screen inherited from W4b-2j. Nothing in the budget algebra proves that \(\tau/27\) is the unique correct threshold or that passing it bounds the remaining integration error.

For example, **review diagnostic under an assumed geometric contraction of one half:** a first further increment of \(b/3\) permits a total remaining displacement from C of \(2b/3\). Without a supported contraction model, even that bound is unavailable. The registration appropriately disclaims convergence, but “settled” should retain its operational definition everywhere.

**Action:** Keep \(b/3\) for continuity if it is the intended decision tolerance. Describe it as a chosen screen on finite differences, not residual error. Apply it to unrounded values and report the maximum and exceedance locations. Do not relax it after observing a near-threshold failure.

## 5. F1–F6 mostly reproduce; F4 needs correction

**Priority: medium.**

The following are **review diagnostics** from code/history inspection and archive recomputation.

| Fact | Finding |
|---|---|
| **F1: unchanged run path** | Correct for the numerical construction and evolution. The full diff contains documentation, tests and changes to `w4b2j.py` readers/review support. There is no change under `network/pids_network/` or in `w4b_ladder.py`, `w4b2i.py`, or `w4b2v.py`. AST comparison confirms `_arm_record`, `_arm_run`, `_finish`, `stage_M` and `arm_acceptance` are unchanged. `_finish` now calls the strengthened `m43_check`, so post-run validation behavior has changed. |
| **F2: diagnostic definitions** | Correct for the M40/M43 records written by the runs. `a3546f7` changed `n_cap_att` before W‴, J and J2 ran. M40/M43 producers have not changed since `b657684`. The M43 **validator** and event interpretation were strengthened at `001f23c`; distinguish those from the stored definition. |
| **F3: host clock** | Correct; counts and minimum caps reproduce, and J/J2 match the printed clock step tables on all 80 accepted chunks each. |
| **F4: carried items** | The identities are correct. The stated numerical range for the eight settlement failures is wrong. |
| **F5: sizes and reversals** | Correct to the stated precision. |
| **F6: costs** | Correct to rounding. The archived launch/end chronology is serial, with battery snapshots. |

Clock recomputation using the actual 80-chunk schedule:

| Host cap | Failure-free steps | Minimum cap, d | Archived verification |
|---|---:|---:|---|
| rnd(ΔK/8) | 673 | 0.000217 | J: 80/80 printed step tables match |
| rnd(ΔK/16) | 1,360 | 0.000108 | J2: 80/80 match |
| rnd(ΔK/32) | 2,737 | 0.000054 | Prospective clock calculation |
| rnd(ΔK/64) | 5,251 | 0.000027 | Prospective clock calculation |

These counts include growth, rounding, truncation and carry; they are not simply 80 times the denominator. See [w4b2i.py:85](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2i.py:85).

The recomputed maxima are:

| Quantity | Maximum |
|---|---:|
| \(|J-W′|/b\) | 0.878586453564 |
| \(|J2-W′|/b\) | 1.228079236442 |
| \(|J2-J|/b\) | 0.349492782878 |

All three maxima occur on `depth_mm`, row 18, at `0.166656 d`.

The eight settlement failures are:

| `depth_mm` row at `0.166656 d` | \(|J2-J|/b\) |
|---:|---:|
| 11 | 0.333954 |
| 12 | 0.337495 |
| 13 | 0.340691 |
| 14 | 0.343466 |
| 15 | 0.345764 |
| 16 | 0.347542 |
| 17 | 0.348782 |
| 18 | 0.349493 |

Row 11 genuinely exceeds \(1/3\), but only narrowly. F4’s lower bound omits the two smallest failures.

The exact carried sets should be frozen as keys:

- **Eight settlement failures:** `depth_mm`, `level=row`, rows 11–18, endpoint `0.166656`.
- **Twenty-two J2 exceptions:** `depth_mm`, rows 0–18 and `level=mean`, at `0.166656`; `iv_out` and `iv_net`, `level=total`, at the archived endpoint `0.20831999999999998`.
- **Fifteen depletion events:** `E1_depletion`, rows 0–2; `E2_depletion`, rows 0–11.

Do not use the inherited `named` flag to select the 22: it includes only 21 of them. The parent record already identifies that distinction at [record:173](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2j_joint_inner_arm__2026-10-30.md:173).

The archived walls are J **1,066.086 s**, J2 **1,706.080 s**, and meters **29.916 s** and **45.129 s**.

**Action:** Correct F4 to approximately 0.334–0.349 b, use exact item keys internally, and describe F1/F2 as unchanged numerical evolution and record definitions with changed post-processing validation.

## 6. Archived J and J2 are usable comparators; the fallback identity specification is not

**Priority: high for the fallback protocol; medium for present reuse.**

An identity rerun is not necessary merely because H16/H32 will run concurrently.

The evidence supporting reuse is substantial:

- numerical code and construction are unchanged;
- J and J2 use identical schedules and the expected argument differences;
- the sampled native decks use a 1×1×1 process topology;
- the amended W‴–W″ identity and W″–W′ identity reproduce;
- J/J2 pass the current strict M43 checks, and their M40 records reconcile.

That supports reuse under the same executable, dependency environment and numerical execution settings. It is not a mathematical proof that arbitrary future executions reproduce bitwise.

Concurrency should affect wall time rather than completed numerical results when the runs use independent processes and directories. Wall caps are an explicit exception: resource contention can change whether an arm finishes. The soft stop examines wall time at chunk boundaries.

F1’s fallback, however, requires a J rerun “bit-equal on every file.” That is not an executable scientific identity. Wall times, power snapshots, caller provenance and native timing output can differ in a numerically identical rerun. The existing comparators intentionally exclude timing and compare selected content, not every archive byte. See [w4b2v.py:153](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2v.py:153) and [w4b2i.py:162](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2i.py:162).

Also, a J identity alone cannot establish J2’s equivalence after an arbitrary shared-code change that affects settings differently.

**Action:** Freeze and record source revision, native executable identity, dependency environment and process/thread settings. Replace “every file” with a same-schema numerical identity: complete comparable key sets, numerical arrays including M40/M43, iterate records, checkpoint sets/content, and native decks/results, with narrowly enumerated metadata exemptions. Do not carry the old `n_cap_att` exemption into new-versus-J identities: their definitions already agree. If numerical code changes, establish comparability for every affected archived comparator, including J2.

## 7. Acceptance, closures and events need explicit roles in the decision

**Priority: high.**

The inherited acceptance machinery is suitable, but §3.1 compresses several different statuses into one sentence.

A1/A2 and A4–A9 have acceptance consequences; A3 and A10 are descriptive. M40 and M43 are explicitly reported with `gates=False` in [`arm_acceptance`](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2j.py:644). The W4b-2h registration adds an event-readability dependency on strict M43, which is appropriate, but that dependency is not already enforced by the inherited `_run_part`.

**Review diagnostic:** J and J2 reproduce complete acceptance; both have M40 reconciliation on 3,040 entries and strict M43 passes on 80 chunks. W‴ also passes strict M43. Recomputed OBS records reproduce the archived records after normalizing JSON list/tuple serialization.

Closures must continue to enter acceptance through A4–A9. They should not simply be added to the OBS settlement vector under an invented \(b/3\) threshold. In particular, A6’s closure allowance is \(\tau/3\), whereas OBS settlement is \(\tau/27\). Passing conservation checks is necessary evidence of accounting integrity, not proof of accuracy at the smaller sensitivity threshold. See [w4b2s.py:610](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2s.py:610).

Keeping reduced-budget event comparisons descriptive is defensible and follows the parent review.

**Review diagnostic:** with resolution enabled, archived J2−J at event budget \(b/3\) gives 42 within, 15 unresolved by localization, and 23 jointly censored. Pairing J’s 40-substep event grid with itself at that reduced budget still leaves 15 unresolved, despite identical event times. The maximum width is 0.383523 of the reduced budget. Thus an event-settlement gate at this resolution can fail solely on observation width.

That does not justify ignoring events entirely. Each arm’s ordinary-budget comparison must still report all 80 event records, changed censoring, unread events and the 15 named depletions. A successful OBS confirmation must not conceal an event failure or an invalid event grid.

**Action:** Preserve separate outputs for:

1. complete run acceptance and closure results;
2. M40 reconciliation and strict M43 validity;
3. complete OBS settlement/confirmation;
4. ordinary-budget event status;
5. descriptive reduced-budget event comparisons.

Apply strict M43 before constructing located events for **either member** of a pair. An OBS-only pass may remain reportable when events are unread, but the package and §5 must retain that qualification.

## 8. “Reuse by import, unchanged” needs tested adapters

**Priority: medium.**

The reused functions are not generic H16/H32/K entry points:

- `_arm_record` uses J-specific settings/name maps;
- `_arm_run` obtains its record and provenance through module globals;
- `stage_M` explicitly permits only J/J2 and requires W4b-2j’s gates;
- `settled` hardcodes the value keys `"J"` and `"J2"`;
- `_as_v` temporarily changes module-global mappings and the meter lookup.

See [w4b2j.py:513](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2j.py:513), [w4b2j.py:595](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2j.py:595), and [w4b2j.py:627](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2j.py:627).

This is manageable with local adapters. It means U1 cannot stop at checking a settings dictionary. It must inspect the arguments actually delivered to the reused construction. The strict-M43 event gate likewise needs an integration test.

Concurrent runs should use separate processes. The reused code includes process-global state, including `_clean_argv`; thread-based orchestration would introduce avoidable interference.

**Action:** Register tests for actual argument forwarding, names and archive destinations, full prerequisite enforcement, strict-M43 unread behavior, and complete decision coverage. Test all candidate branches and prevent a second K or a K launched without E1. Preserve the numerical construction while adapting stage plumbing.

## 9. P1–P9 are mostly testable, but P6’s rationale is weak and P9 needs a coverage condition

**Priority: medium.**

| Prediction | Review |
|---|---|
| **P1** | Well-posed once “first reading” and B’s exact required tests are fixed. It predicts build success, not numerical validity. |
| **P2** | Well-posed. Score completion, acceptance, flags, rungs, M40 and strict M43 explicitly. |
| **P3** | Non-vacuous and useful. Counts reproduce the clock. Also report per-chunk step-table agreement; equal totals alone are weaker evidence. |
| **P4** | The inequality is testable on all eight named rows. “Carries most” is defensible only as the registered signed path contribution there, not a fraction of integration error. |
| **P5** | Well-posed after full-coverage eligibility is specified. It concerns the combined radial/network change, not either integrator separately. |
| **P6** | Testable, but the stated reasoning is a heuristic, not an established contraction result. |
| **P7** | A valid compound prediction. Report candidate selection and confirmation separately so an incomplete K cannot obscure the outcome. |
| **P8** | Well-posed if it specifically predicts at least one comparable OBS budget exceedance. As written, `run_reading` can also count event exceptions; clarify the intended cause. An incomplete arm must not count as a hit. |
| **P9** | Conditional and potentially vacuous: “every both-observed pair” can pass while expected pairs become censored or unread. Add coverage and censoring requirements. |

P6 assumes both the host contribution to J→J2 and a subsequent contraction factor. Neither has yet been measured at these settings. The historical approximately 0.4 ratio is a **joint** ratio and includes reversals. Moreover, its rationale discusses eight depth rows while the prediction quantifies over every comparable item. See [prereg:148](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-10-30-W4b-2h-host-step-prereg.md:148).

There is also a small arithmetic looseness: \(0.3b\times(0.4\text{–}0.5)\) gives \(0.12\text{–}0.15b\). Reaching \(0.17b\) implicitly uses a starting increment nearer \(0.34b\).

**Action:** Keep P6 as an explicitly speculative prediction and state both assumptions. For P9, require all 80 event records readable, no changed censoring, and all expected both-observed pairs within budget, including the named 15. Define unavailable evidence consistently as not scoreable rather than allowing universal statements over reduced sets to hit.

## 10. The costs and conduct rules are workable, but incomplete outcomes must be expected

**Priority: medium.**

The planned 35–45 minutes for concurrent H16/H32 and 40–75 minutes for K are plausible estimates, not validated performance predictions. The host clock roughly doubles between /16 and /32, but wall time also depends on interface evaluations, radial work, native nonlinear work and resource contention.

The 120/180/240-minute soft caps are generous relative to the archived runs. I see no evidence requiring larger caps. They remain soft chunk-boundary caps and do not guarantee completion or bound a stuck native solve.

The registration correctly disclaims comparison of concurrent walls with J/J2’s solo walls. No restart arm is missing from this fixed-schedule host-cap experiment: restart boundaries are unchanged. A restart diagnostic remains necessary for the later coupling-specific claim.

The power checks and `caffeinate -s -i` rule are appropriate. The inherited gate checks the launch-time power source and accepts a supplied deviation string; procedural logging must make that string meaningful. W4b-2j’s battery deviation had an explicitly enumerated launch scope. W4b-2h should identify its own applicable entry or explicitly incorporate an extension before a battery launch.

**Action:** Retain the caps and separate-process concurrency. Record launch/end power, software provenance, stops and actual costs. Treat cap-limited or otherwise incomplete arms as incomplete evidence under Finding 1. Do not reinterpret them as numerical settlement failures.

## 11. §5 needs a more discriminating outcome-to-next mapping

**Priority: high.**

The “confirmed” route is reasonable if it means a complete finite joint OBS check at C, with the other qualification statuses visible.

The “not confirmed” route currently overstates what all failures establish. A valid K−C exceedance establishes material finite joint sensitivity. A missing meter, failed acceptance, unread endpoint or wall-cap stop establishes no such numerical conclusion.

A single joint failure is interpretable, but narrowly: **this registered joint perturbation exceeded the screen on specified items**. It does not identify the responsible integrator. Stopping after one K is a defensible resource limit; the next registration must use the failure’s actual evidence rather than assume “host still too coarse.”

The “no candidate” route is also reasonable after two complete numerical failures. It should say “no candidate selected by this rule.” It must not absorb incomplete screens.

A corrected mapping is:

| Outcome | Supported next step |
|---|---|
| Complete joint OBS confirmation, acceptance and required diagnostics valid | Coupling registration at C as a candidate supported by this finite K_fo check; fine-schedule qualification still required |
| Complete K−C comparison exceeds \(b/3\) | Further inner investigation, or explicitly unqualified working C in a coupling package whose fine-schedule check is decisive |
| K or a screening comparison incomplete/invalid | Resolve the execution, acceptance, meter or reader problem; do not infer numerical non-settlement |
| Both complete screening comparisons exceed \(b/3\) | No candidate selected; a separately registered inner package is reasonable |
| OBS pass with unresolved or failed event qualification | Carry that limitation explicitly; do not present an unqualified full-trajectory confirmation |

The coupling requirements are correctly incorporated by reference, but should remain explicit at handoff:

- physical inner controls tied to the **common coarse intervals**;
- rounding, forcing boundaries, starts, carries and truncations specified, with realized histories archived;
- an inner check on the finest intended schedule;
- one host tolerance across compared arms and its sensitivity checked on the intended fine configuration;
- a restart diagnostic defining preservation of host state, source integrals, pending transfers and bookkeeping, with matched restart boundaries for a coupling-specific contrast;
- coarse→half and half→quarter if claiming a refinement trend;
- M43 on every arm with validated event grids, localization resolution and censoring rules.

There is a notation defect at [prereg:167](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-10-30-W4b-2h-host-step-prereg.md:167): `ΔK/radial` is ambiguous when “radial” denotes a fraction such as 1/128. The physical radial cap is **ΔK multiplied by the radial fraction**, or ΔK divided by an explicitly named denominator.

**Action:** Replace §5 with outcome-specific language of this kind, correct the physical-control formula, and retain the one-K stopping rule without treating it as evidence of component settlement.

## Verification performed

All work was read-only. No file was modified, created or deleted; no commit, build, test-suite launch, native replay, ParFlow launch or coupled run was performed.

Using repository inspection, git history/diffs and short checks with `.venv/bin/python -B` and import paths for `network/` and `parflow/cases/`, I:

- Confirmed HEAD `df6307c2b56a4764034492aa39112cce22e1ce6b`; the W4b-2h driver, tests and run archive were absent.
- Read the registration, specified parent/review material, inherited deviations and coupling requirements.
- Inspected the full `cf01aa8`→`df6307c` diff and compared relevant function ASTs.
- Recomputed the /8, /16, /32 and /64 failure-free host clocks.
- Compared J/J2 clocks with all 160 accepted native step tables; every table matched.
- Recomputed J/J2 M40 reconciliations and strict M43 checks for W‴, J and J2.
- Recomputed J/J2 acceptance and OBS records, reproducing the archived item records and categories.
- Recomputed the maxima, eight settlement failures, 22 J2 exceptions and successive-sign counts.
- Recomputed located event readings, the named 15 and the resolution-aware J2−J comparison.
- Reproduced the amended W‴–W″ identity and W″–W′ identity using their registered content comparisons.
- Inspected archived meter gates, costs, power snapshots and launch chronology. I did not rerun meters.
- Exercised in-memory partial-coverage and NaN settlement counterexamples, and the identical-event-grid resolution diagnostic.
- Confirmed the tracked working tree remained unchanged and the pre-existing untracked review files remained present.