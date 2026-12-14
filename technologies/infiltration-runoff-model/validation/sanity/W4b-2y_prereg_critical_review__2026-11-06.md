# W4b-2y pre-registration review — the frozen seed-rule comparison

**Reviewed:** `docs/plans/2026-11-06-W4b-2y-seed-rule-prereg.md`, at commit `6a5dfdc`  
**Date:** 2026-11-06

## Recommendation

**Amend before building.**

The 104-cell comparison is useful and can largely remain intact. It separates seed and cap interventions, preserves M41′, uses appropriate identity controls, and makes the frozen-history counterfactual explicit.

However, **F9’s /128 calculation does not implement the host’s dump-acceptance predicate**. Correcting it predicts an R0 stall at chunk 63 under the registration’s assumptions. R1’s and R2’s /128 retry counts also change. This affects admissibility, the decision table, A-II and P2.

Other amendments are needed to the chunk-74 interpretation, the reference-dependent recommendations, the universal “robust” claim, and the treatment of seed effects in a halving comparison. These are substantive registration changes, not details to resolve while building.

All additional calculations and constructed examples below are **review diagnostics**, not W4b-2y experimental results.

## 1. F9’s /128 results are wrong because the scratch model rejects dumps the host accepts

**Priority: blocking.**

The host does not reject every dump written arithmetically before the endpoint. It reads the **printed dump time** and accepts it when its difference from the requested duration is at most `1e-9 d`. See [pf_logs.py:62](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/pf_logs.py:62) and [parflow_host.py:956](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:956).

The registration scratch model instead sets `near=True` whenever the selected step is shorter than the remaining interval inside ParFlow’s dump tolerance, and rejects the attempt on that flag. It neither applies `dump_at`’s tolerance nor evaluates the printed dump time. See [rules_sim.py:13](/private/tmp/claude-501/-Users-arik-github-PIDS/e4a3e4a7-70c6-4d74-8db1-5f41914f4430/scratchpad/rules_sim.py:13) and [rules_sim.py:38](/private/tmp/claude-501/-Users-arik-github-PIDS/e4a3e4a7-70c6-4d74-8db1-5f41914f4430/scratchpad/rules_sim.py:38).

That distinction matters.

**Review diagnostic — source-faithful arithmetic, preserving deck floats and printed carries:**

| Rule at /128 | Registered F9 | Recomputed |
|---|---|---|
| R0 | 10,336 booked steps; 6 dump retries; completes | **Stalls at chunk 63** |
| R1 | 10,310 booked steps; 6 dump retries | **10,310 booked steps; 2 dump retries** |
| R2 | 10,305 booked steps; 4 dump retries | **10,305 booked steps; 0 dump retries** |
| R3 | 10,700 booked steps; 5 dump retries | Reproduces |
| R4 | Stalls at chunk 0 | Reproduces |

The R0 divergence starts at chunk 62:

1. Its duration is `0.001736 d`, and its cap and seed are `14e-6 d`.
2. After 124 capped steps, the accumulated time is `0.0017359999999999956 d`.
3. ParFlow writes dump 1 there and then takes a final step of approximately `4.336808689942018e-18 d`.
4. The dump time prints as `1.736000e-03`. **The host accepts it.**
5. The last step prints as `4.336809e-18`; the next seed rounds up to the base unit.
6. At chunk 63, that seed produces a dump at approximately `0.003471625035530754 d`, materially short of `0.003472 d`. Every rung and dump retry writes the same base-unit seed. Under the no-failed-solve assumption, the chain stalls.

I also passed a synthetic version of this log through the actual readers, entirely in memory: `dump_at` returned true for chunk 62, and `rnd(last_dt(...))` returned `1e-6`.

All registered **/32 and /64 seeds, booked-step totals and retry counts reproduce**, including R2’s two retries at chunk 74 /32. Thus the principal replay matrix need not change.

The ladder interpretation itself is correct: only rung 1 divides the seed by four. Rungs 2 and 3 independently override tolerance and maximum failures; they do not inherit rung 1’s divisor. See [parflow_host.py:55](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:55) and [parflow_host.py:532](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:532).

**Amendment:**

- Implement and document ParFlow’s dump scheduling and the host’s subsequent acceptance test as separate operations.
- Correct F9, its independently supplied test expectations, and A-II.
- Apply admissibility consistently to R0 and the alternatives. Under the corrected model, **R0 and R4 both fail the registered /128 requirement**.
- Revise the decision table to distinguish operational inadmissibility from an excessive response offset. An operational rejection of R0 does not establish that its chunk-73/74 offsets exceed θ.
- Preserve unchanged-M41′ K′ as an explicitly chosen confirmation alternative, if desired, while disclosing the predicted /128 failure. Do not exempt R0 silently from the criterion used to exclude R4.

These remain conditional arithmetic predictions, not proof of how a new nonlinear run will behave.

## 2. F2 is substantially right, but exact clock and carry semantics must be registered

**Priority: high.**

The cited source supports initialization followed by growth before the first solve. For these decks, the first proposed step is `min(1.3*s, h)`. The general expression also includes `MinStep`. See [select_time_step.c:104](/Users/arik/parflow/src/pfsimulator/parflow_lib/select_time_step.c:104), [solver_richards.c:2079](/Users/arik/parflow/src/pfsimulator/parflow_lib/solver_richards.c:2079) and [solver_richards.c:2981](/Users/arik/parflow/src/pfsimulator/parflow_lib/solver_richards.c:2981).

Three qualifications matter:

- `TIME_EPSILON` is exactly **`1.1920928955078125e-6` in the deck’s time units**, not the rounded `1.19e-6` used in U1’s prose. The outer dump comparison is strict: `dt + TIME_EPSILON > print_dt`. The inner shortening comparison is also strict. Register those expressions, including their boundary behavior. See [general.h:257](/Users/arik/parflow/src/pfsimulator/parflow_lib/general.h:257) and [solver_richards.c:3141](/Users/arik/parflow/src/pfsimulator/parflow_lib/solver_richards.c:3141).
- Failure does not unconditionally lead to another halved attempt. ParFlow errors when the halved increment is too small under its `TIME_EPSILON` test. See [solver_richards.c:3001](/Users/arik/parflow/src/pfsimulator/parflow_lib/solver_richards.c:3001).
- `MinStep` is not a lower bound on a terminal clipped step. The stop logic assigns `stop_time - t` even below `TIME_EPSILON`. That permits the tiny step in finding 1. See [solver_richards.c:3210](/Users/arik/parflow/src/pfsimulator/parflow_lib/solver_richards.c:3210).

For these constant-input decks, with the positive dump interval equal to the stop duration, changing `DumpInterval` to `-1` preserves the numerical clock, including the genuine near-miss remainder. I reproduced that for all booked clocks and for the modeled R2 chunk-74 near misses. This should be stated as a property of this construction, not of arbitrary positive dump intervals or boundary-condition schedules.

**The seven-significant-digit carry is a material issue, not a negligible precision detail.**

**Review diagnostic:** H32′ chunk 6 has a reconstructed last step of approximately `3.949999999999917e-5 d`. Its log prints `3.950000e-05`. Rounding the reconstructed value gives **39 base units**; rounding the printed value gives **40**, which is what the host uses. The archived value is visible at [c0006r2a0.out.log:50](/Users/arik/parflow-runs/w4b2k/H32p/c0006r2a0.out.log:50).

An otherwise identical chain carrying full-precision reconstructed steps consequently predicts different later seeds, including 46 rather than 17 at chunk 73. The source prints `%e`, and `last_dt` reads that printed value. See [solver_richards.c:4998](/Users/arik/parflow/src/pfsimulator/parflow_lib/solver_richards.c:4998), [pf_logs.py:75](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/pf_logs.py:75) and [parflow_host.py:1022](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:1022).

R0–R4 otherwise have suitable operational definitions. The clamp order, independent rung overrides, retry rounding and `MinStep` agree with the host. R1’s formula is usable, including its explicit one-step fallback, but “last step that the stop time did not shorten” overstates what the formula detects: a failed solve can also make the final accepted step smaller than that proposal.

No additional candidate is mandatory. These are a reasonable finite comparison, not an exhaustive search. A “controller’s next proposal” candidate needs care because ParFlow already grows the supplied seed before solving; passing an already grown proposal would grow it again.

**Amendment:** Specify print/parse conversion before each carry update, preserve the host’s float construction and rounding order, include the exact dump/failure/stop predicates, and define R1 by its operational formula rather than claiming it always identifies an unshortened step. State that the clock model assumes no other active time-step limiter.

## 3. Most archive facts reproduce; retain them with several wording corrections

**Priority: medium — predominantly verified.**

**Archive verification and review diagnostics:**

| Fact | Assessment |
|---|---|
| **F1** | The code-path claim holds: the diff from `6155096` through the reviewed commit touches only `w4b2x.py` within the two named code trees. Describe `4fac9dd` as the registration-time inspection base; the reviewed HEAD is `6a5dfdc`. |
| **F2** | Source account substantially verified, with the consequential host-acceptance omission and boundary qualifications in findings 1–2. |
| **F3** | All **160 booked clocks, 4,083 accepted steps**, reproduce. Every modeled time and step formats to the archived print. Largest relative step discrepancy is approximately **4.2304e-7**. No booked KINSOL failure was found. |
| **F4** | Both incumbent chains reproduce all 160 written seeds, all step counts, and H32′’s chunk-76 `d1`. All booked rungs are zero. Snapshot/restore restores `dt0`; both archives contain 191 discarded feedback rows. |
| **F5** | The twins’ 80 durations are identical, including the five distinct durations and chunks 72–74 as stated. |
| **F6** | Every listed rounded cap is correct. `/64` at chunk 73 is `64e-6 d`, not W4b-2x’s `63.5e-6 d`. |
| **F7** | All six rows reproduce, including the terminal shortening and preceding capped step. |
| **F8** | Deck differences, start ponds, dry-out counts, minimum sump pressures, end ponds and full-column soil-water values reproduce. Its concluding account of capture is wrong; see finding 4. |
| **F9** | /32 and /64 reproduce. /128 requires the corrections in finding 1. |
| **F10** | The arithmetic reproduces: the pond difference is **0.108016816345 L**, the maximum normalized host difference is **0.558500673310**, and the proposed conversion gives **0.032234164764 L**. |
| **F11** | The three stated endpoint ponds reproduce. W32/s1 and W16/s2 also reproduce the corresponding C32 end-pressure arrays exactly. |

The chunk-76 failed dump attempt visibly writes dump 1 at `0.020832 d`, then takes its `1e-6 d` terminal step without another dump. See [c0076r3a0.out.log:49](/Users/arik/parflow-runs/w4b2k/H32p/c0076r3a0.out.log:49). The restoration claim is supported directly by [parflow_host.py:852](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:852).

**Amendment:** Retain the verified facts, correct F9 and F8, identify F1’s historical HEAD accurately, and retain F10’s explicit conditional assumption. Do not turn the arithmetic agreement into a claim about solution accuracy.

## 4. Chunk 74 does pass captured water onward; R’s total water is not its coupling state

**Priority: high.**

F8 concludes: “chunk 74 passes no captured pond on.” That is incorrect as written.

Chunk 74 ends with no sump pond, but it **captures the chunk-73 remainder**, and that capture becomes pending delivery to chunk 75. The code books the host’s removal in `_readback` and then assigns the captured volume to `removed_prev`. See [coupler.py:1583](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1583) and [coupler.py:2043](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:2043). This is also the account in [W4b-2k record:405](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2k_host_tolerance__2026-11-03.md:405).

For a frozen chunk-74 replay with prescribed start and source, that capture is fixed by the prescribed removal. The seed-dependent endpoint pressure state is a separate potential influence on the subsequent exchange.

The proposed R-water response is therefore useful as an inventory diagnostic, but insufficient as the primary measure of that pressure-state influence.

**Review diagnostic — independently reconstructed chunk-74 endpoint quantities:**

| Quantity | H16′ | H32′ |
|---|---:|---:|
| Starting sump pond, L | 0.328883419 | 0.436900235 |
| Ending sump pond, L | 0 | 0 |
| R storage including specific storage, L | 46.353325040 | 46.332384967 |
| Entire sump-column soil water, L | 285.645472873 | 285.629362128 |

These are different inventories:

- R contains **95 cells: five layers in each of 19 rows**.
- `sump_soil()` covers the entire sump columns and returns **m³**.
- `_end_quantities` includes the specific-storage term; `sump_soil()` is the saturation-based column inventory.

See [w4b2q.py:251](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2q.py:251), [w4b2q.py:971](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2q.py:971) and [parflow_host.py:832](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:832). F8’s litre conversions are correct; the quantities must not be conflated.

R’s water is **not mathematically fixed by the prescribed source**. Its boundary fluxes also change it. Re-metering the archived chunk-74 controls gives R-water changes of approximately **−0.61645 L** and **−0.74539 L**, including boundary transfers. It would be wrong to declare the response incapable of discriminating before running the seed comparison.

Nevertheless, a small inventory difference cannot bound a pressure-field difference, and summation can hide spatial redistribution. The coupler reads layer-resolved far-field pressures through `_far_psi`, with elevation interpolation and wet/dry contact weighting. For this construction the far ring is outside R. It does not read `Σ R_storage + Σ R_pond` as its exchange boundary condition. See [coupler.py:812](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:812), [coupler.py:869](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:869) and [w4b_ladder.py:864](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b_ladder.py:864).

F8’s start-state description also needs qualification. **Review diagnostic:** the chunk-74 starting pressure arrays differ in **7,081 cells**, by up to **0.242609 m**; their source arrays differ in 171 cells. The starting difference is not only a pond scalar.

**Amendment:**

- Replace F8’s conclusion with: chunk 74 leaves no residual sump pond, captures the previous remainder for subsequent delivery, and leaves a pressure field relevant to the next exchange.
- Keep chunk 73’s end sump pond as primary.
- Add the actual per-segment, per-layer far-pressure vector as a primary chunk-74 diagnostic, reporting signed differences and their maximum absolute magnitude against the base-unit and reference cells.
- Retain R water, row inventories, full-column soil water, drying and spatial pressure differences as supporting responses.
- Define a separate pressure criterion before building if chunk 74 is to determine rule selection. If none can be justified, make its reading descriptive and explicitly withhold a conclusion about its coupled exchange effect.

The `0.032 L` threshold is defensible as a **chosen, conditional chunk-73 screen**. For chunk 74 it is only an arbitrary volume screen, as the registration acknowledges; it does not establish acceptable exchange-state error.

## 5. The matrix separates seed and cap effects, but several descriptions overclaim its identification

**Priority: medium.**

The fixed-cap seed curves and common-seed cap comparisons answer the earlier review’s request. Both twins at both chunks are useful: they test each intervention in two archived input contexts. I would retain them.

Replaying chunk 74 from each twin’s **booked** chunk-73 endpoint is correct for this experiment. Feeding it a rule-specific chunk-73 replay would change the estimand and would still leave the source inconsistent with a newly coupled history. The counterfactual caveat at [prereg:195](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-06-W4b-2y-seed-rule-prereg.md:195) is substantially adequate.

The logarithmic seeds provide a reasonable coarse response curve. Separate runs of plateau-equivalent seeds are justified as construction checks. The fine-cap base-unit references and the /512 cap-start control are useful; I do not recommend expanding this into an exhaustive seed search.

Three statements need correction at [prereg:185](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-06-W4b-2y-seed-rule-prereg.md:185):

1. Comparing the twins at equal seed and cap changes **both start pressure and source**, so it is an archived-input-context difference, not an isolated “start state” effect.
2. Chunk 73’s common seeds include **64**, as well as `1, 2, 4, 8, 16, 32`.
3. Base-unit/cap-start pairs exist at **/32, /64 and /512**, not at every cap through /512.

R2’s `651` cell at chunk 74 /32 is appropriately included as a rejected-attempt counterfactual; `417` is its predicted booked seed.

**Amendment:** Correct those descriptions, retain both twins and the frozen chunk-74 starts, and call the curves sampled seed curves. State that partial execution supports only quantities whose complete dependencies were obtained.

## 6. ε is a valid offset, but the reference logic does not yet support an accuracy-based recommendation

**Priority: high.**

At fixed inputs and cap,

\[
\varepsilon_R(h)=y(h,s_R)-y(h,10^{-6})
\]

is a sound deterministic **seed-associated response offset**. It includes the changed growth ramp, subsequent step phase and terminal step. It is not an isolated first-step effect and is not, by definition, an error or accuracy cost.

“Finest startup” should mean “smallest registered seed.” It does not establish that the corresponding whole schedule is the most accurate.

The ordering check is useful, but limited. It identifies the closest **sampled** value to one finite reference. Even if it passes, ε is not generally the increase in absolute reference error.

**Review diagnostic — constructed example:** if the base-unit error against the reference is `+0.010 L` and a rule’s error is `−0.020 L`, ε is `−0.030 L`, while the increase in absolute reference error is only `0.010 L`.

If an excess-reference-error quantity is wanted, compute it directly:

\[
C_R(h)=|y(h,s_R)-y_{\rm ref}|-|y(h,10^{-6})-y_{\rm ref}|.
\]

It still concerns a finite reference, not the exact solution.

The spread \(u\) is a reasonable operational check of two fine-grid sensitivities. **It is not an uncertainty bound**, and a small value does not exclude shared error. The /128–/256–/512 sequence helps expose irregular behavior and should remain visible.

The current decision has an avoidable asymmetry: a readable reference with failed ordering makes the state provisional, but an unavailable or unsettled reference allows the same recommendation without that qualification. See [prereg:319](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-06-W4b-2y-seed-rule-prereg.md:319) and [prereg:346](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-06-W4b-2y-seed-rule-prereg.md:346).

**Amendment:**

- Use “offset” consistently for ε and “smallest registered seed” for the baseline.
- Retain raw offset-screen readings without references, but mark the resulting recommendation **provisional: reference unavailable/unsettled**.
- Apply ordering qualification to both “keep” and “change,” and add those qualified cases to §9.
- Require the complete registered curve for its envelope and nearest-of-curve check. Missing points cannot silently disappear from either calculation.
- Do not interpret \(u\le\theta/3\) as demonstrated accuracy or use it as an error bar.

## 7. “Robust” is unsupported, and the decision should directly assess halving contamination

**Priority: high.**

The assertion that no seed the host can write moves the response by more than θ does not follow from these curves. The host writes integer base-unit seeds between the sampled points. A sampled envelope does not bound their responses, especially when the issue under study includes schedule phase. See [prereg:338](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-06-W4b-2y-seed-rule-prereg.md:338).

Even the weaker statement in §9—“some other seeds would not” stay within θ—does not follow solely from \(E>\theta\).

**Review diagnostic — constructed example:** offsets `−0.020, 0, +0.020 L` have envelope `0.040 L > θ`, while every offset remains within `0.032 L` of the baseline.

The central concern is a host-step comparison mixing cap and phase effects. The design can quantify that directly:

\[
\Phi_R
=\Delta_R-\Delta_{\rm base}
=\varepsilon_R(/64)-\varepsilon_R(/32).
\]

This is the rule-associated contribution to the halving change relative to the fixed base-unit-seed comparison.

**Review diagnostic:** the existing condition permits offsets `+θ` and `−θ` at the two caps. Both pass individually while \(|\Phi_R|=2θ=0.064\) L. Thus the decision can retain a rule whose differential seed contribution uses twice the intended chunk-73 screen.

I would not require \(|\Delta_R|\le\theta\): that would also reject a large cap effect, which this diagnostic is meant to distinguish rather than suppress. But \(\Phi_R\) should enter a decision motivated by phase contamination.

The all-chunk limitation also matters. **Review diagnostic:** the corrected R0 chain predicts only 3 seeds exactly at the cap at /64, as F9 says, but **37 first steps at the cap**, compared with 9 at /32. The plateau starts at \(h/1.3\). Small offsets at chunks 73 and 74 cannot certify the other chunks.

**Amendment:**

- Rename the qualifier **“within θ over the sampled seed curve.”**
- Replace the alternative’s “some other seeds would not” claim with “uniformity over the sampled curve was not established.”
- Add \(\Phi_R\), and predeclare a differential seed-effect screen. For chunk 73, using the same chosen θ is consistent with the stated motivation.
- Keep all conclusions local to the two chunks and archived input contexts.
- Describe a passing screen as support for a registered coupled confirmation, not evidence that M41′ generally makes halving a clean cap-refinement experiment.

## 8. Stage A and the replay gates are sound in outline; distinguish calibration, validity and model failure

**Priority: high.**

A-I is valuable. Reproducing 160 archived clocks and their carry chain is a strong implementation check. It does not validate every unobserved branch: the erroneous near-miss predicate passed those archived /16 and /32 examples.

A-II’s stop is also right: **X should not launch when the independently implemented model disagrees with the registered expected table**. The resolution is to diagnose and amend the table before launch, not force correct code to reproduce F9.

Stage A’s assumptions are largely stated and testable: fixed durations, known initial carry, no failed solves, the specified ladder and restored carries after rejected coupled iterates. The model must preserve the distinction between those assumptions and demonstrated future behavior. The recorded rung and retry path must be an output, not an assumption that prevents detecting a stall.

The four identity controls are appropriate, including the two /16 controls outside the screen caps.

**Review diagnostic:** I re-metered their existing W4b-2k meter replays, covering **125 accepted steps**:

| Control | Steps | Exact end pressure | M-I1 / M-I2 | Norm gate |
|---|---:|---|---|---|
| I73-16 | 17 | Yes | Pass / pass | Pass |
| I74-16 | 37 | Yes | Pass / pass | Pass |
| I73-32 | 36 | Yes | Pass / pass | Pass |
| I74-32 | 35 | Yes | Pass / pass | Pass |

Exact chunk-74 pressure identity is therefore realistic and already supported by an archive replay of this construction. It should not be relaxed prospectively.

The proposed meter restriction is correct. `_meter_chunk(..., gates=True)` uses `rows[k_]`; a chunk-74 call must receive the full twin ledger and `k_=74`, with its actual booked name `c0074r3a0`. Changed cells should use `gates=False, booked=False`. See [w4b2k.py:450](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2k.py:450).

I also exercised the ungated chunk-74 adapter with a ledger object that raises on access. It completed without accessing the ledger or producing identity/booked-log gates.

The nine completeness predicates are a good foundation. Two reported checks need stronger consequences:

- A failure-free cell whose clock disagrees with the registered model contradicts a premise of the design.
- Failure of an exact-equivalence pair contradicts the claimed equivalence, even if both cells individually pass their numerical gates.

**Amendment:**

- Bind A to the exact archive inputs, model source and provenance used for X.
- Specify `booked` explicitly for controls; `False` is sufficient for the registered gates, while `True` can provide an additional booked-history check.
- Require correct shapes, finite values and explicit m³-to-L conversion for every response, including the added pressure response.
- Suspend model-based attribution on unexplained failure-free clock or equivalence discrepancies. Preserve the underlying numerical evidence separately.
- Keep failed solves followed by valid accepted steps numerically admissible, but explicitly qualify any chain prediction that depends on their absence.

## 9. Predictions are mostly honest hypotheses, but P5 is ambiguous and several rationales are weak

**Priority: medium.**

There is no evidence here of unreported W4b-2y solution results being read in advance. F9 is disclosed registration-time arithmetic, so P2 is correctly described as reproducibility. Its expected values now need correction.

The prediction clauses need these adjustments:

- **P1:** Explicitly retain the earlier convention: the first B record after the build, excluding intentional pre-code failures.
- **P2:** Target the corrected A-I/A-II contracts. A faithful model cannot pass the current erroneous F9 oracle.
- **P3:** Well supported as a reproducibility prediction by the existing controls.
- **P4:** Falsifiable, but the old 160 solves do not establish failure-free behavior for all new startup schedules.
- **P5:** Define **non-increasing**, allowing ties. Strict decrease is incompatible with the exact-equivalence predictions for seeds 108/127 and 54/64.
- **P6:** Scoreable as inclusive interval clauses. The stated /32 interval starts at `0.030 L`, so it does not itself imply an envelope above `0.032 L`.
- **P7:** Less initial pond does not bound sensitivity of R’s soil-water inventory or the contact pressures. The source and boundary transfers, and the full starting state, matter.
- **P8:** Its rationale should not claim P6 guarantees the qualifier. Its state prediction must be revisited after the admissibility correction.
- **P9:** A legitimate extrapolation of the observed seed tendency, not an established base-unit result.
- **P10:** W4b-2m refined seed and cap together. That is heuristic evidence for a fixed-base-unit sequence, not a deduction.
- **P11:** Scoreable as the registered spread test, with no accuracy interpretation.

The clausewise hit/miss/unread rule is sound. Ensure that P4 cannot become a vacuous hit because problematic cells are missing, and that missing curves, invalid controls or an unread scientific state make dependent clauses unread.

**Amendment:** Formalize monotonicity and ties, correct P2 and P8 transparently, narrow the P7/P10 reasoning, and enumerate the evidence required for each clause before implementation.

## 10. U1–U9 need adversarial cases aimed at the actual failures found here

**Priority: high.**

The proposed test topics are broad enough, but “independently given values” must mean independent of the mistaken scratch model. Copying F9 into a test does not validate host behavior.

Add the following concrete cases to [prereg:228](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-06-W4b-2y-seed-rule-prereg.md:228):

| Test group | Required additions |
|---|---|
| **U1** | Exact `TIME_EPSILON`; strict dump boundaries; dump-index advancement; a terminal step below `MinStep`; the failed-half-step lower-limit error; printed dump acceptance within `1e-9` despite arithmetic undershoot. |
| **U2** | The H32′ chunk-6 printed-carry rounding example; R1’s one-step fallback and failed-step ambiguity; independent rung overrides; repeated retries that round to the same seed. |
| **U3** | Corrected /128 expectations; chunk 62 accepted without retry followed by R0’s chunk-63 stall; original R4 chunk-0 stall; a model that fits A-I but fails an unobserved host-acceptance branch. |
| **U4** | Chunk-specific booked names and full ledger indexing, especially `c0074r3a0`; correct start/source selection for each twin; exact float representations and unchanged `MinStep`. |
| **U5** | Added response shapes/units; unexplained equivalence and failure-free clock discrepancies; a missing intermediate flux dump as well as pressure/saturation coverage. |
| **U6** | Incomplete curves; unavailable/unsettled references; opposite-signed offsets; the distinction between ε and excess absolute reference error; \(\Phi_R\). |
| **U7** | Inadmissible R0; all relevant provisional states; the envelope counterexample in finding 7; cost ties and no eligible alternative. |
| **U8** | Existing deadline/power tests, plus preservation of a complete stage record after staging, launch or meter exceptions. |
| **U9** | Missing evidence versus explicit failure; non-vacuous universal predictions; plateau ties; revised state/qualifier dependencies. |

Include one integration test demonstrating that an ungated chunk-74 meter cannot use ledger identity validation. Adapter argument assertions alone are weaker.

**Amendment:** Add these contracts before implementation and keep the corrected oracle values visibly sourced to the host/source reasoning, not to the implementation under test.

## 11. The candidate order is right; the supported conclusions and follow-through need narrowing

**Priority: high.**

“Compare candidate rules, the existing rule among them” is the right question for this package. It complies with [W4b-2x prereg:410](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-04-W4b-2x-crossed-chunk73-prereg.md:410) and [W4b-2x record:394](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2x_crossed_chunk73__2026-11-05.md:394). Frozen alternative-rule replays do not change M41′.

The coupled follow-through correctly retains:

- all-chunk clock reporting;
- the established acceptance requirements, A6 at every endpoint, M40 and strict M43;
- the same 1,640 comparison keys and budgets;
- a finest-setting tolerance check before qualification;
- new /32 and /64 coupled runs for a changed rule;
- the existing 37 exceedances and the conditional status of the `0.062 b` projection.

The current §9 table nevertheless overstates several readings:

- A sampled-envelope pass cannot support “no seed the host can write.”
- A local predicted-seed pass cannot certify other chunks or establish cap-only convergence.
- After correcting admissibility, “change the rule” may be motivated by an operational stall rather than an offset above θ.
- “No rule within θ” means no **registered admissible candidate** met the chosen criteria; it says nothing exhaustive about other fractions or startup treatments.
- Provisional reference/ordering states need explicit next-step rows.

The preferred-rule cost ordering is deterministic and usable as a tie-breaker. It is a **modeled booked-step proxy**, not measured runtime. At /64, R2 and R1 differ by only three booked steps; that is not a demonstrated practical speed advantage. Report attempted steps and retry work too.

**Amendment:** Rewrite §9 around the corrected eligibility and qualified local readings. In the next coupled registration, state what a departure from the predicted clock invalidates: it invalidates confirmation of the conditional seed-chain premise, while the actual coupled run remains subject to its independently registered acceptance and comparison rules.

## 12. Costs and conduct are reasonable; prioritize evidence needed for an interpretable reading

**Priority: medium.**

**Review diagnostic:** the registered matrix contains exactly **104 distinct cells** and predicts **10,316 accepted replay steps** without failures. Using the stated per-step storage rate gives approximately **6.56 GB**, consistent with the 6.6 GB estimate.

The runtime estimate is plausible as an estimate. The 30-minute launch deadline, bounded process groups, power checks, fresh directories, immutable JSONs and per-launch provenance are appropriate.

The launch order is less satisfactory. References account for more than half the predicted replay steps and run after all curves. Under the current reading logic, the deadline could leave enough offsets for “keep/change” while removing the evidence intended to qualify their accuracy interpretation.

**Amendment:**

- Run controls first, then the rule/base/cap cells across all four chunk/twin contexts and the references needed to interpret them; fill out the remaining curves afterward.
- Keep envelopes and ordering unread until their complete curve dependencies exist.
- Always retain the stage record and explicit reasons for every unlaunched or incomplete cell.
- Record and check the executable and relevant source identities against the intended baseline, not merely record whichever executable happened to launch.
- Retain the corrected immediate prelaunch deadline check from `w4b2x.py`; do not regress to checking before power/provenance work.

No new ParFlow run is needed to make the amendments above.

## Verification performed

- Confirmed reviewed HEAD `6a5dfdc` and no working-tree difference in the reviewed registration.
- Read the specified W4b-2x registration, landed review and integrated record, and the relevant W4b-2k/W4b-2m records.
- Inspected the host’s rounding, seed construction, retry ladder, minimum step, snapshot/restore and carry update; the log readers; and the specified replay, meter, identity, audit and completeness helpers.
- Checked the local ParFlow 3.15.0 source for initialization, growth, failure handling, dump scheduling, stop clipping and log formatting.
- Independently reconstructed **all 160 booked clocks and both incumbent carry chains**, covering **4,083 accepted steps**, before examining the scratch model’s discrepancy.
- Recomputed all five rule chains at /16, /32, /64 and /128, including stalls, retries, printed-carry effects and attempted-step costs.
- Exercised the real dump/carry readers on the critical synthetic log entirely in memory.
- Recomputed the cell count, replay-step estimate and storage estimate.
- Checked chunk-73/74 deck differences, start-file identities, source fields, fixed-input equality and `.dist` contents; reconstructed endpoint ponds, regional storage, full-column soil water and relevant field differences.
- Re-metered the four existing identity-control replays, including their stopping norms, M-I1/M-I2 and exact endpoint pressures.
- Exercised the ungated chunk-74 meter with prohibited ledger access.
- Rechecked F11 against the W and C32 archives and independently recomputed F10’s conditional arithmetic.
- Used read-only inspection and the repository’s `.venv/bin/python -B` for calculations. **No file was modified, created or deleted; no commit was made; no ParFlow, replay or coupled run was launched.**