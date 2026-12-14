# W4b-2u pre-registration review — the coupling interval at C′

**Reviewed:** `docs/plans/2026-11-12-W4b-2u-coupling-interval-prereg.md`, at commit `b67e64d`  
**Date:** 2026-11-12

**Recommendation: Amend before building. Retain the six coupled arms.**

The experiment is worth doing. It preserves the intended parent-based inner controls, includes the requested restart intervention, and makes the dense transient response consequential. The schedule and failure-free clock arithmetic reproduce.

The registration is not yet an adequate implementation or inference contract. The principal amendments are:

- Replace the margin’s causal “attributable” claim with a descriptive sensitivity-envelope label.
- Specify M45’s complete state and bookkeeping contract, its native-run indexing, and a cheap native equivalence check.
- Generalize the actual reader interfaces; “pass the chunk count and substeps” does not resolve their present assumptions.
- Correct Gate I’s exemptions and D’s initial-condition schema and evaluation-specific predecessor rules.
- Make attribution, trend, decision and prediction rules handle dense-only exceedances, incomplete evidence and empty eligible sets explicitly.
- Add H − R_h to the boundary diagnostic, bind its actual inputs, and correct the disk estimate.

These changes do not require another full coupled arm. Stronger causal separation would require additional evidence; the present six-arm design should not promise it.

## 1. F1–F10: most numerical facts hold; F7 repeats an already corrected overstatement

**Priority: medium.**

The facts are at [preregistration:70](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-12-W4b-2u-coupling-interval-prereg.md:70).

| Fact | Review finding |
|---|---|
| **F1** | Supported for the numerical construction path inspected. From `7e8adb1`, the listed shared numerical implementation and inherited construction files are unchanged; the relevant changes are in the readers/drivers. Scope “only … changed” to that path, not the repository generally. |
| **F2** | Correct. The schedule contains 80 parents, totals 374,982 µd, and has the stated lengths and unequal subdivisions. |
| **F3** | Correct. The rounded parent caps reproduce, and the booked H32′ and K′ decks contain the respective /32 and /64 caps. |
| **F4** | The tabulated failure-free arithmetic reproduces. Its interpretation needs the qualifications in finding 2. |
| **F5** | Supported. Recounting booked native logs gives 2,723 steps, 5,784 Newton iterations and 73 one-iteration steps. There are 275 decks, four chunk-76 retry decks across its evaluations, and a terminal ledger residual of −0.009551154 L. Strict M43 passes all 80 chunks. |
| **F6** | Supported. The archive gives 616 exceedances among 1,640 keys, maximum 2.679964520 τ, and median successive ratio 0.504241358 on those 616, with no sign reversal. The quoted totals agree at their stated precision. |
| **F7** | Needs correction. The typical separate responses are small, but “essentially none” was explicitly narrowed in the W4b-2i review integration. Also, ρ = 1.0253 excludes Q; the three-arm residual ratio is ρ₃ = 1.0143. |
| **F8** | Supported with its endpoint/dense distinction. The endpoint maxima reproduce as 0.189084053 b and 0.006257556 b. The dense volume excursion on rows 0–8 is real. |
| **F9** | Historical durations and approximately 0.5 GB per coarse coupled directory are supported. They do not support **7 GB total including meters**; see finding 17. Hardware and free-space figures are time-specific registration observations. |
| **F10** | Correct. The inherited budgets give the stated floors and V_F-total budgets of 0.554289675 L and 0.695282491 L at the two larger-budget endpoints. |

**Review diagnostic:** Independent integer subdivision and network-grid construction give maximum offsets of **0.50 µd for H** and **0.75 µd for Q**, apart from floating rounding. The shortest Q chunk is **434 µd**. There is no proposed one-µd-duration chunk: some pieces **differ in length** by one µd.

F7 matters because P6 uses it as evidence against an inner contribution. The landed correction says that N reaches approximately −25% and +24% of S1’s response on two P items, and that these interventions do not exclude schedule-dependent inner effects or interactions. See [W4b-2i record:181](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2i_inner_integrators__2026-10-29.md:181).

**Amendment:** Retain the verified numbers; replace F7 with the corrected, subset-specific description and report both ρ and ρ₃. Identify historical runtime facts and coupled-directory sizes separately from package estimates.

## 2. F4’s arithmetic is correct, and the H/R_h clock equality is a valid conditional prediction

**Priority: medium.**

**Review diagnostic:** I reconstructed the growth, rounding, dump test, terminal clipping, printed carry and retry chain independently, using each fine chunk’s **parent cap**.

| Chain | Booked steps | Booked dump retries: fine index, parent, retry |
|---|---:|---|
| C, /32 | 2,723 | (76, 76, 1) |
| Coarse /64 check | 5,251 | none |
| H; predicted R_h | 3,090 | (130, 65, 1), (142, 71, 1), (144, 72, 1), (153, 76, 2) |
| Q; predicted Q_T | 3,485 | (276, 69, 2), (299, 74, 2), (307, 76, 2), (315, 78, 2) |
| Q_K | 6,126 | (274, 68, 1), (277, 69, 1) |

All chains complete on rung 0. Both coarse chains reproduce the archived compact counts and seeds.

The small seeds also reproduce:

- Q: index 249, parent 62, **2 µd**; indices 276/295, parents 69/73, **1 µd**.
- Q_K: indices 249/251/277, parents 62/62/69, **2 µd**.
- H: none at 1–2 µd.

Every listed chunk-73/74 seed, cap and count reproduces, including Q’s final quarter of parent 73: **seed 1 µd, cap 127 µd, 23 steps**.

The interface restores do **not** invalidate the predicted equality. The host snapshot includes `dt0`, and restore reinstates it together with the fields and counters. A discarded evaluation therefore does not donate its carry to the next evaluation. With M45 implemented correctly, each evaluation starts piece 0 from the coarse-start carry and piece 1 from that evaluation’s piece-0 result. Only the booked pair supplies the next coarse carry. See [host snapshot/restore:852](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:852) and [interface restore:1963](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1963).

Thus H and R_h can have different pressures, sources and numbers of interface evaluations while retaining identical **failure-free booked clock vectors**. They need not retain those vectors after state-dependent native failures or rung changes.

Two statements need tightening:

1. The added steps are not merely extra terminal steps. New truncations change subsequent carries and growth ramps; dump retries also change seeds.
2. “A departure … is a schedule change” is too loose. Distinguish a **host-step-sequence departure** from an actual change to the prescribed coupling schedule, as W4b-2z §9-4 already does.

**Amendment:** Keep F4 as a disclosed pre-registration calculation, explicitly conditional on the clock assumptions. Preserve separate chain, arithmetic, failure-inventory and acceptance results. Compare H/R_h clocks by physical piece identity and step vectors, not literal native names.

## 3. M44 preserves the intended ceilings, not identical inner trajectories

**Priority: high.**

The parent-based formula is appropriate for the requirement in W4b-2h §9-9. It avoids silently halving all three nominal inner controls again. The one-µd subdivision asymmetry is acceptable as an explicitly registered lattice approximation.

However, the radial equality in [preregistration:48](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-12-W4b-2u-coupling-interval-prereg.md:48) is algebraic shorthand. The implemented cap is

\[
((m.t+dt_k)-m.t)\;f_r\Delta K_p/dt_k,
\]

because `advance_to` computes its interval from the sub-model’s own clock. It is not literally `dt_k × radial_frac`. See [radial.py:325](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/exchange/radial.py:325).

The carried `m.dt` also persists. A terminally truncated successful step leaves that carry unchanged; failures and nonterminal accepted steps can change it. More chunk boundaries therefore change the realized radial march even with the same physical ceiling.

The other controls divide as follows:

| Component | What remains fixed; what subdivision changes |
|---|---|
| Interface loop | `tol_p`, maximum iterations, relaxation rule and initial weight are fixed. The trial state and Aitken history restart each chunk. There is no automatic tolerance rescaling by chunk length. |
| `dt_h_min` | Fixed absolute value; it is not the active step selector under the prescribed schedule with `on_limit="flag"`. |
| M34 correction | Replays the recorded contact march, with prescribed steps and possible failure subdivisions. Its interval, accepted volume and wall profile change with the chunk; there is no separate cap that should silently be rescaled. |
| Water-limited contact | Eligibility, prepass, contact and available-volume calculations are reevaluated over the changed interval. This is part of the coupling-schedule intervention. |
| Far field/contact | Their refresh cadence changes. Their laws remain fixed. |
| PlanarStack | Uses `h_total × dt_max_frac` and a carried step. It is not the active lumped-channel model here, but shared M44 changes must preserve its applicable paths. |
| Network solver | Uses the supplied fixed step and a terminal clip. The current `run` loop has no hidden adaptive time subdivision; active-set/Newton work is different from time stepping. |
| Drain policy | Requests contain pond/dt and capacity/dt; spill, capture estimation and trip checks occur at chunk cadence. These legitimately change in H and Q and must remain coarse in R_h. |

Relevant implementations are [coupler.py:1063](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1063), [coupler.py:1382](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1382), [coupler.py:1470](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1470), [PlanarStack:238](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/exchange/planar_stack.py:238), and [network solver:184](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/solver.py:184).

**Amendment:** Say **“parent-based physical ceilings and nominal network steps”**, with changed carries, truncations and update cadence explicitly retained. Test M44 at nonzero sub-model clocks, through contact, flux, prepass and correction paths, and inspect realized M40 caps and carries—not only the fraction passed to a fake model. Do not describe H − R_h as isolating pending-delivery lag or another single coupling mechanism.

## 4. M45 is a reasonable restart intervention, but its state contract is incomplete

**Priority: high.**

The proposed split can satisfy the inherited definition. It leaves the coupler’s coarse evaluation intact and divides only the native host advance. “Source fields fixed” must mean **fixed between the two pieces of one evaluation**. R_h’s coupled sources need not equal C’s archived sources: its changed host response can change subsequent interface iterates.

The existing code makes several details consequential:

- `_readback` uses `host.removed` in capture and request checks. It must see the two-piece integral.
- `host.inflow` is not used by that capture formula, but it is snapshotted and must retain whole-call semantics.
- Pond, pressure, saturation and terminal `vconv` must describe the final piece.
- `runoff_out`, source totals and booked source totals must accumulate both pieces exactly once.
- `source_booked` includes the top deviation field; it is not synonymous with requested exchange.
- The policy checks terminal top pressure after `run_chunk` returns. Applying it at the midpoint would change the registered intervention.
- `dry_out` currently accumulates observations at native-run endpoints. Calling today’s body twice would change its meaning from coarse-end observations to piece-end observations.
- `self.k`, `rej_chunk`, rejection naming, attempts and dump-retry inventories currently assume one native run per coupled chunk.

See [host.run_chunk:908](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:908), [host bookkeeping:977](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:977), and [readback:1583](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1583).

There is also an atomicity requirement: if piece 1 fails after piece 0 succeeds, piece 0 must not masquerade as a committed coarse chunk. Restoring a discarded or policy-rejected evaluation must remove both pieces’ booked rows and restore all cumulative state, while retaining their files as discarded evidence.

**Amendment:** Add an explicit M45 field-by-field contract covering these quantities, coarse counters, partial failure and restore. Keep coarse-end dry-out counts separately from piece-end diagnostics. Check source and top-flux integrals componentwise, including zero-net-source cases; a purely relative check on a signed total is insufficient.

A seventh full identity arm is unnecessary. A **cheap native equivalence check is needed** before the production R_h launch: compare M45’s two-piece path with two independently staged native calls using identical prescribed fields, parent cap, seeds and predecessor pressures. Include an odd duration and nonzero source/deviation field. The test should establish wrapper equivalence, not equality between one coarse native solve and two native solves.

## 5. Gate I is the right M44 baseline, but its literal contract would reject harmless timing differences

**Priority: high.**

C_id is the correct native identity test for M44 at m = 1.

**Review diagnostic:** For all 80 archived parent durations, the proposed m = 1 fraction expression evaluates exactly to `1/128`. The power-of-two fraction makes this path favorable. The host cap can also remain identical if constructed with the existing `rnd` operation and float representation.

Do not alter the old radial `advance_to` arithmetic merely to make an absolute-cap formulation look cleaner: that can change its floating path. The absolute host cap should likewise follow the original rounding path.

The identity specification nevertheless omits an inherited exemption. `coupled.npz["ledger"]` includes `wall_s`. W4b-2v and W4b-2j explicitly exclude that field; “every series apart from exactly the three added keys” does not. See [identity exemptions:153](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2v.py:153) and [W4b-2j identity:361](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2j.py:361).

The registration also omits checkpoint identity, although those checkpoints are essential to M40 and the new diagnostic. `iterates.json` is not the incremental stream’s caller header; the two archives need separate comparison rules.

**Amendment:** Specify:

- Exact array dtype, shape and numerical bytes, with explicit handling of object/JSON records.
- Exactly three added M44 arrays, each independently checked against the expected controls.
- The inherited `ledger.wall_s` exemption and a narrow list of provenance/header differences.
- Equal complete checkpoint sets, including the final checkpoint, and equal numerical checkpoint contents.
- Equal booked and discarded iterate/ledger records, evaluation inventory, decks, step tables and required pressure outputs.
- Independent C_id acceptance, D, V, M40 and strict M43 checks.

Compare archive contents, not raw NPZ container bytes. Do not exempt numerical differences because a filename or metadata field changed. Passing m = 1 does not establish that m = 2 or 4 controls are actually applied; U2 must establish that separately.

## 6. D needs initial-condition schema rules and evaluation-specific piece predecessors

**Priority: high.**

H32′’s booked **parent** deck is the right reference for invariant values. The registered stop, dump, parent cap, seed, minimum step, rung tolerance and maxfail rules are appropriate.

The dynamic set in [preregistration:264](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-12-W4b-2u-coupling-interval-prereg.md:264) is incomplete:

- Every daughter of parent 0 references H32′’s constant-start deck, but only the first daughter actually starts from a constant pressure.
- R_h’s second piece of parent 0 also starts from a PFB.
- This changes `ICPressure.Type`, presence of `Value` versus `FileName`, and `RefPatch`, not just the filename.
- For a rejected evaluation’s piece 1, the predecessor is **piece 0 of that same evaluation**, not the globally previous booked row.
- A rung or dump retry must retain the initial state of its own piece; it must not advance from a failed retry’s output.

The current schema construction and predecessor logic cannot handle this unchanged. See [deck gate:345](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2z.py:345) and [host IC construction:630](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:630).

Rain forcing must be checked at the physical chunk start. Because subdivision preserves forcing boundaries, daughters within one parent should retain that parent’s rain BC. A blanket exemption for rain values would weaken D unnecessarily. Native `StartTime` remains zero; it is not the absolute coupled time.

**Amendment:** Register the complete constant/PFB schema, evaluation-specific predecessor graph and piece-source naming rules. Validate source contents as well as presence where M45 requires identity. Keep forcing, growth factor, base unit, native start time and all other invariant solver settings checked. Test the later daughters of parent 0, rejected piece pairs, and a forcing switch.

## 7. “Reuse unchanged, passing counts” is not implementable with the present reader interfaces

**Priority: high.**

The promise at [preregistration:199](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-12-W4b-2u-coupling-interval-prereg.md:199) understates the required changes.

| Reader/path | Present assumption that needs an explicit adapter or generalization |
|---|---|
| `k.screen` | Has no `frac` argument; it calls `h.compare` at its default b/3. |
| `k.coupled_valid`, `replay_valid` | Require `N_CHUNKS = 80`; do not accept the proposed count argument. |
| `j.m43_check` and finish paths | Accept one scalar substep count. |
| `z.deck_gate` | Hard-codes arm settings, first-deck differences and cap calculation; maps reference decks by the same chunk index. |
| `z.deck_name`, `booked_records`, `_readable` | Reject `p<i>` names and require ledger/name chunk identity to equal chronological row position. |
| `z.arith_part` | Reconstructs the cap from the native duration and one fraction, rather than accepting parent caps. |
| `z.clock_diff` | Compares literal names as well as seeds and steps. H/R_h names necessarily differ. |
| `z.dense_gated` | Wraps same-chunk-offset matching with a 10⁻¹² d tolerance; it is not the proposed cross-schedule matcher. |
| `z.stage_M` | Derives replay count from the coupled time index. For R_h that is 80, while 160 native pieces require metering. |
| `_to_endpoints`, `obs_at`, meter aggregation | Assume one meter/ledger contribution per coupled interval. |
| `window_rows` | Uses `rows[k]` and coupled series row `k+1` as the same interval. |
| `k._as_j` | Uses module-specific `PREREG` and `CHANGE`; new arm names need a defined adapter. |
| `j._arm_run` | Does not currently forward either new mechanism. |

Sources include [screen:859](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2k.py:859), [V:758](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2k.py:758), [clock readers:458](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2z.py:458), [meter launch:1307](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2z.py:1307), and [OBS aggregation:576](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2v.py:576).

**Review diagnostic:** The inherited parser returns `None` for `c0073r2p1a0d1`.

There is an additional producer-side mismatch: `run_coupled` reports `chunks=len(host.rows)` and generates lane series from host rows. With two rows per coarse chunk, those quantities cease to share the coupled time axis. See [w4b_ladder.py:1247](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b_ladder.py:1247) and [lane output:1298](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b_ladder.py:1298).

**Amendment:** Register separate identities for **coupled chunk, parent, piece, evaluation and chronological native run**. Retain piece-level evidence, then explicitly aggregate it onto the coupled axis for OBS, A6, lane quantities and boundary books. Define the affected APIs and adapters before implementation. Do not solve this by globally replacing every occurrence of 80 with 160.

M40 remains indexed by coupled chunk: R_h correctly has 3,040 entries, not 6,080.

## 8. The comparison budgets and incomplete-state combination are appropriate

**Priority: medium.**

Using b for schedule comparisons and b/3 for the inner and tolerance checks is consistent with the cited sequence:

- W4b-2v screened S1 at τ/9 = b.
- W4b-2h/2k/2z used b/3 for finite further-inner checks.
- These are chosen sensitivity screens, not interchangeable error bounds.

Requiring V on **both** members is correct. So is making the combined comparison incomplete when either registered part is incomplete, while retaining the readable part beside it. An unread dense part must not quietly become an OBS-only package pass.

The implementation must explicitly pass `frac`; the inherited `k.screen` currently cannot do so. See [h.compare:125](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2h.py:125).

The registration also needs to distinguish raw comparison states from margin labels. A measured difference above b remains an exceedance even if the margin labels it “not separable.”

**Amendment:** Store separate fields for OBS state, dense state, combined raw state, margin description and eligibility. Freeze the same 1,640 keys and inherited budgets on both members. Define M40 failure and unread/mismatching clocks as open package audits without silently changing an otherwise readable OBS result.

## 9. The dense gate is justified; matching and “effect bound” need tighter definitions

**Priority: medium.**

The all-row V_F/depth gate addresses the W4b-2z hand-off properly. Gating I_Q at b/3 is sensible even though failure is plausible. P10’s prediction of a dense failure is honest; a predicted failure must still have its registered decision consequence.

**Review diagnostic:** Reproducing the network time-loop arithmetic gives 3,201 retained samples for C/H/R_h/Q/Q_T and 6,401 for Q_K, with no extra terminal step for these registered lengths.

The budget rule is a defensible prospective convention. It is not a continuous-time error budget, and the first-endpoint budget before 0.083328 d is a chosen extension. Use inherited frozen budgets, not budgets recomputed from a new arm’s values. `rep_depth` returns metres: convert to millimetres before applying the depth budgets.

The remaining issues are:

- Nearest-time matching must be one-to-one and based on a canonical parent/sample map.
- “Every sample” must explicitly exclude Q_K’s intentionally unmatched intermediate samples from this particular pairwise screen.
- An extra terminal sample needs a declared policy; strict M43 permits such samples generally.
- Select the budget using a canonical comparison time, so pairing direction cannot change an endpoint classification.
- The proposed adjacent-sample slope calculation is an **alignment sensitivity estimate**, not a bound on unobserved variation.

**Review diagnostic:** Applying the proposed budget rule to the existing full C-schedule archives gives a dense row-depth maximum of approximately **0.571470401 b**, on row 0 at **0.267070625 d**, for K′ − H32′. The corresponding archived tolerance comparison’s maximum row-depth ratio is approximately **0.006989339 b**. These are review calculations, not new registered outcomes.

Thus the volume excursion cited in F8 is not the largest relevant archived dense excursion once depth is included.

**Amendment:** Specify canonical sample IDs, uniqueness, extra-sample handling, units and budget assignment. Rename the “effect bound.” State how a classification potentially affected by the allowed time offset is flagged. Keep strict M43 and both-member validity ahead of the dense reading.

## 10. The margin is an empirical envelope, not a basis for causal attribution

**Priority: high.**

The qualification “proxy, not a bound” does not rescue the label **“attributable to the schedule”** in [preregistration:342](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-12-W4b-2u-coupling-interval-prereg.md:342).

The four differences are finite sensitivities at different configurations:

- K′ − H32′ changes three inner controls jointly at C.
- K″ − K′ changes tolerance at the **refined** C configuration.
- I_Q changes three inner controls at Q.
- T_Q changes tolerance at the **unrefined** Q configuration.

They are not estimates of the errors of C, H, Q or R_h. H and R_h have no corresponding inner check, and neither cancellation nor schedule-dependent amplification is excluded.

Taking a maximum also supplies no additive protection. **Illustrative review diagnostic:** Even if 0.3 b were a valid individual error bound at each endpoint—which these sensitivities do not establish—opposite endpoint errors could contribute 0.6 b to a difference. An observed 1.4 b difference would exceed `1 + 0.3`, while the error-free difference could be only 0.8 b.

Adding the four measured differences would not establish a bound either. An actual error-bound argument would require justified component and endpoint bounds, their combination, and treatment of interactions.

The maximum across all times for an observable/row is defensible as a deliberately conservative **descriptive envelope**. It can, however, suppress an unrelated endpoint exceedance because of a transient elsewhere. A time-local envelope gives better localization but weaker protection against unsampled behavior. Neither choice supplies causality.

“Not separable” is honest. Its complement is not automatically separable.

**Amendment:** Preserve the raw b screen. Rename the second label to **“exceeds the registered empirical sensitivity envelope”** and retain “not separable under this screen” for the other case. Report the contributing check and time for every margin. Use the labels to prioritize investigation, not to certify the absence of an inner contribution. If causal attribution is retained, redesign the supporting checks before claiming it.

## 11. The split is a useful finite intervention; its labels and trend have empty-set and coverage defects

**Priority: high.**

The identity

\[
(R_h-C)+(H-R_h)=H-C
\]

is a useful reader-consistency check. It is algebraic and cannot validate M45 or establish an error decomposition.

Use an absolute-plus-relative tolerance tied to the underlying values or b. A relative-only 10⁻¹² test is ill-defined near zero and fragile under cancellation.

The 2×/two-thirds rule is acceptable as a **descriptive dominance convention**. It does not identify a fraction of physical or numerical error. The keys are correlated, include derived quantities, and are not independent votes.

The principal defect is a dense-only exceedance. S_HC can read “exceeds” while having **zero attributable OBS keys**. The attribution denominator is then zero; a naïve implementation can award either leadership label vacuously. The package trend has the same problem. Its current definition also allows a package-level decreasing label while the dense component that caused the failure is not decreasing.

Further ambiguities:

- Missing Q evidence needs an explicit unread trend.
- The selected population must be frozen before calculating percentages.
- Signs at zero and exact threshold equality need definitions.
- P7 needs one defined median population.
- `r` in `(H−C)/(1−r)` is undefined. A nominal refinement ratio of 1/2 and an observed response ratio are different calculations.

See [preregistration:354](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-12-W4b-2u-coupling-interval-prereg.md:354).

**Amendment:** Require nonempty eligible sets. Report OBS and dense dominance/trend separately, with counts, signs and cancellation diagnostics. Reserve a whole-package trend for a rule that includes every component responsible for its exceedance. Define the percentage thresholds exactly. Define the extrapolation variable and estimated quantity, or omit that optional calculation. Keep all such extrapolation descriptive.

## 12. The boundary diagnostic omits the central matched-restart comparison

**Priority: high.**

The listed pairs are H − C, R_h − C, Q − H and Q − C. **H − R_h is missing.** It is the pair with matched host restart boundaries and the pair central to the proposed split.

M18/M39 can supply all 81 coarse-boundary states. The existing H32′, K′ and K″ archives each contain 81 checkpoints; the inherited launch enables both chunk-start and final checkpointing. R_h can retain the same coarse checkpoint cadence if M45 advances its coarse counter correctly. See [checkpoint construction:1691](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1691) and [checkpoint writing:1188](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b_ladder.py:1188).

But the diagnostic is not obtainable “from each checkpoint” alone:

- Checkpoints contain host state, pending transfers and host source totals.
- They do not contain cumulative `resid_ss` or the complete coupler ledger.
- Those require ledger prefixes, coupled series and/or retained iterate records, with M45 pieces aggregated correctly.

“The b of the nearest comparable OBS item” is undefined for several quantities, especially maximum domain pressure and host storage. A trench-depth budget is not automatically a host-pressure budget.

**Amendment:** Add H − R_h at every coarse boundary. Include a matched-half-boundary host-state diagnostic using H’s checkpoint and R_h’s piece-0 output, while explicitly recognizing that R_h has no intermediate coupling update. Specify each quantity’s source, prefix mapping, units and treatment of pending transfers. Register dimensionally appropriate thresholds or report quantities without a threshold label. Bind all checkpoints and source evidence used.

## 13. Event localization remains valid, but equal nominal resolution does not guarantee resolved timing

**Priority: medium.**

Different chunk boundaries do not invalidate first-crossing localization on validated dense network output. The inherited paired brackets use each member’s own preceding dense step, which is appropriate. Strict M43 and accepted-member requirements should remain.

Three qualifications are necessary:

1. Q_K has twice the network resolution. The statement that **every arm’s events lie on the same network times** is false for its intermediate samples. Its grid is nested, not identical.
2. Keeping C’s physical network step means H and Q do not automatically improve event-localization uncertainty. The inherited b/3 resolution failures may remain.
3. Changed censoring or absence of a pair is not a within-budget timing result.

The reader requires bracket width no greater than one quarter of the comparison’s event budget. At `frac=1/3`, that is b/12. See [located_pair:191](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2j.py:191).

P13 needs particular care: two detections at corresponding nominal grid positions can differ by the allowed sub-µd offset. Raw floating equality is not “the same time,” and an earlier detected sample is not proof of an earlier underlying crossing when brackets overlap.

**Amendment:** Correct the common-grid statement, retain actual times and paired brackets, explicitly carry the 15 named depletions and all censoring changes, and define P13’s equality convention prospectively. Do not pool “not both observed” with “within.”

## 14. The decision table needs explicit precedence and narrower consequences

**Priority: high.**

The table at [preregistration:433](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-12-W4b-2u-coupling-interval-prereg.md:433) is not exhaustive or unambiguous.

| Situation | Required reading |
|---|---|
| Gate I fails | Package incomplete at I; no fine-arm evidence exists. |
| Schedule screens pass; clock departs but arithmetic holds | Numerical screens stand on their own gates; the chain prediction fails. No automatic rejection solely for the departure. |
| Clock unread/arithmetic mismatch, M40 failure or required diagnostic unread | Retain readable numerical results, but report an open audit and incomplete package. |
| S_HC exceeds; R_h incomplete | Schedule response can remain readable; restart/update attribution is unread. No attribution-selected next step. |
| S_HC passes; S_QH exceeds | Failure of the coarse-to-half screen to reveal later sensitivity; this alone does **not** establish non-monotonicity. Same-sign differences can simply grow. |
| I_Q exceeds alone | Inner sensitivity at Q is unresolved at b/3. |
| T_Q exceeds alone | Tolerance sensitivity at Q is unresolved at b/3. It is not evidence specifically for an inner-step package. |
| Dense-only exceedance | Use dense-specific localization/trend; do not inherit an empty OBS label. |
| Raw exceedance within the empirical margin | Keep the raw exceedance and the descriptive “not separable” qualification. |
| Binding fails | No current dependent decision; preserve historical results as historical. |

The “any … not separable” and “I_Q or T_Q exceeds” rows overlap without precedence. The row that sends an inseparable result directly to an **inner-step** package may select the wrong intervention when tolerance dominates.

The first row is also too quick to send a merely screened, explicitly unqualified configuration to a construction hypothesis. W4b-2v permits that after numerical control is adequate for the named storage and exit decisions, not merely because two schedule differences pass b. See [W4b-2v record:542](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2v_numerical_qualification__2026-10-29.md:542).

**Amendment:** Separate validity, raw screens, sensitivity limitations, trend and next-step hypotheses. Give precedence rules and explicit partial-package outcomes. Require an adequacy review of the named decisions before a physical construction change. Retain the prohibitions on S2/extrapolation as a reference and on an unchanged-M41′ /128 extension.

## 15. P1–P13 are mostly falsifiable; several bases and dependencies need repair

**Priority: medium.**

The clause-wise scoring rule is appropriate, provided an observed gate failure is a **readable miss** for the gate prediction. “Invalid evidence” must not make P3 or P4 unscoreable merely because the predicted gate failed.

| Prediction | Review and amendment |
|---|---|
| **P1** | Scoreable. Define “first reading” as the first formal B, excluding intentionally failing preimplementation tests. |
| **P2** | A reproducibility prediction about already known arithmetic, not independent numerical confirmation. Disclosure of the layout calculation is adequate. |
| **P3** | Appropriate after fixing Gate I’s exact exemptions and required inventory. |
| **P4** | Score each arm and each stated gate/rung clause. Missing evidence and an observed failure must remain distinct. |
| **P5** | Legitimate prospective native-clock prediction, conditional on F4’s assumptions. The prior arithmetic is not leakage of coupled results. Separate “clock agrees” from “no failure anywhere”: discarded failures can leave the booked chain unchanged. |
| **P6** | The interval [+1.5, +6.0] L is falsifiable and reasonably labeled low–moderate confidence. Its basis is heuristic. Correct F7; separate-arm responses at W′ do not eliminate inner/schedule interaction at C′. |
| **P7** | Define the selected keys, scalar median and dense-only case. No score without complete eligible trend evidence. |
| **P8** | Scoreable, but the rationale is weak. Host-cap refinement at fixed boundaries is not a restart experiment, and the joint 0.189 b result is not an isolated restart bound. Keep the low confidence and explicitly call this an analogy. |
| **P9** | Score the defined dominance label when its evidence is available. P8 need not itself hit for a coupling-led label to be readable; distinguish a rationale dependency from a scoring dependency. |
| **P10** | Honest prediction of endpoint pass plus transient failure. Specify whether the predicted exceedance is V_F, depth, or either. Keep its two clauses separate and give the failure its full decision consequence. |
| **P11** | Define the maximum as `max(|d|/b)` over both parts. The cited 0.00626 b is an endpoint result, not the archived dense maximum. |
| **P12** | Score terminal residual and endpoint A6 clauses by arm. A small global residual does not bound individual observable errors. |
| **P13** | Scoreable only with an explicit nonempty coverage requirement, censoring treatment and time-equality convention. S1’s basis was an earlier, coarser observation scheme; it supports a hypothesis, not exact ordering of new dense events. |

**Review diagnostic:** The archived S1 event records contain 42 both-observed onset comparisons, all earlier. That supports the historical statement, but does not remove the localization qualification.

**Amendment:** Freeze a clause/dependency table before implementation. Preserve P2 as “known-arithmetic reproduction,” P5 as a new native test, and the distinction between an outcome prediction and its untested explanation.

## 16. Carry-forward requirements, tests and binding: substantial coverage, but several obligations are only partly met

**Priority: high.**

Here “met” means **specified adequately on paper**, not implemented or demonstrated.

The nine requirements of [W4b-2z record §12.6:281](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2z_joint_confirmation__2026-11-10.md:281) map as follows:

| Item | Status | Remaining amendment |
|---|---|---|
| 1. Provisional candidate and post-failure provenance | **Met** | Preserve in every standalone decision extract. |
| 2. Exception keys, historical exceedances, dense excursion, event limits | **Met** | Carry actual keys and named event states, not counts alone. |
| 3. Dense observables, budgets, matching and gating | **Partly met** | Resolve matching/extra samples/alignment estimate and dense-only decisions. |
| 4. Physical controls on common parents | **Partly met** | Distinguish ceilings from realized histories; test actual radial clock arithmetic. |
| 5. Rounding, boundaries, starts, carries, truncations and archives | **Partly met** | Complete M45 identity maps and realized-history reporting. |
| 6. Finest-schedule inner and tolerance checks | **Met as experiments** | Their inferential consequence is weakened by the margin/decision rules and needs repair. |
| 7. Matched-boundary restart diagnostics | **Partly met** | Add H − R_h and define data sources and thresholds. |
| 8. Three schedules, M43 and event rules | **Partly met** | Repair dense trend and nested-grid/censoring handling. |
| 9. Corrected readers, generated-input binding and launcher assertion | **Partly met** | Explicit generalizations and complete new-input inventory are still needed. |

The seven explicit W4b-2h §9-9 coupling requirements have the same assessment:

| Requirement | Status |
|---|---|
| Physical controls | **Partly met** |
| Rounding, forcing boundaries, starts, carries, truncations and histories | **Partly met** |
| Inner check on finest schedule | **Met** |
| Common tolerance plus fine-configuration sensitivity check | **Met** |
| Matched-boundary restart diagnostic | **Partly met** |
| Coarse → half → quarter | **Met as runs; trend rule partly met** |
| M43, validated grids, resolution and censoring | **Partly met** |

The U1–U16 list is a good start. It needs these concrete additions:

- **U1–U4:** nonzero radial clocks and carried steps; unequal Q pieces; all applicable sub-model paths; M45 coarse counters; piece-1 failure; feedback and policy rollback; terminal-only policy checks.
- **U5–U8:** actual forwarding of both mechanisms; parent-0 PFB schema; evaluation-specific piece predecessors; malformed/duplicate/missing native identities; H/R_h clock equality despite different names.
- **U9–U12:** one-to-one matching, endpoint budget discontinuities, extra samples, depth units, dense-only exceedance, empty eligible populations, cancellation, missing Q/R_h, tolerance-only exceedance, open audits and decision precedence.
- **U13–U16:** existing partial directories, no overwriting/moving aside, exceptions and early returns, binding failure through the real summary path, deadlines during staging/reading and after the last native child.
- **Integration:** synthetic fine and piece archives through the complete OBS/A6/meter path, not only H32′ equivalence. An H32′ archive cannot expose a one-row-per-chunk defect.

M40 provides per-march summaries and reconciliation, not complete ordered radial step vectors. See [M40 arrays:1654](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1654). State what “realized histories archived” means here. At minimum compare actual caps, carries, truncations and replay subdivisions by parent; if full histories are promised, persist them explicitly.

The binding also needs expansion. Existing `generated_inputs` does not include the new diagnostic’s checkpoints or all pressure/source files used by I and M45. It filters its inventory to existing files, so mandatory absence needs a separate inventory check. See [generated inputs:1115](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2z.py:1115).

**Amendment:** Bind the accepted preregistration/amendments, all relevant tests and fixtures, complete comparator inventories, and every generated input consumed by I, E and the summary—including checkpoints, pressure/source files and eligibility records. Freeze expected inventories as well as hashes. Treat failed or absent required binding as noncurrent evidence. Retain tests-before-code and the shared network/cases suites.

## 17. Costs and conduct: concurrency is plausible; storage is materially understated

**Priority: medium.**

**Review diagnostic:** Logical file sizes from the existing archives are:

| Archive | Size |
|---|---:|
| H32′ coupled directory | 0.467 GB |
| H32′ meter directory | 1.676 GB |
| K′ coupled directory | 0.468 GB |
| K′ meter directory | 3.091 GB |
| K″ meter directory | 3.091 GB |
| S1 coupled directory | 0.811 GB |
| S2 coupled directory | 1.603 GB |

Seven GB is plausible for the new **coupled directories**, not the complete package.

**Review diagnostic, estimate:** The registered chains total **21,999 booked host steps** and **1,360 booked native runs** across six arms. Scaling the existing meter storage by steps and per-run overhead suggests roughly **15 GB of meters**, before the coupled directories and test products. A planning allowance around **20–25 GB**, with explicit headroom, is more credible than 7 GB. This is an estimate, not a storage bound.

Five concurrent workers on a 10-core, 16 GB machine are not inherently unreasonable, but the archive does not establish memory headroom or thread usage for that load. H32′’s recorded thread environment variables were unset. Do not infer one computational thread per worker solely from core count.

The soft caps are honestly identified. They cannot interrupt a stuck native solve; the 60-minute no-commit report therefore needs an external monitor. The enforced meter deadlines are a different mechanism and should remain so.

Fresh directories, write-once stage JSONs, AC checks and `caffeinate` recording are appropriate. Guards must run before inherited helpers that move directories aside. A failed stage needs its own immutable outcome; fixing it must produce a separately named stage and documented amendment, not overwrite its evidence.

**Amendment:** Correct the disk budget; record effective process/thread settings and monitor memory/swap during concurrent execution. Keep a defined worker limit as runs transition to meters. Record power, command, process-group/assertion identity and outcome on exceptions and early returns as well as success. Register how a stopped or interrupted stage is subsequently repaired without rewriting history.

## Verification performed

This review used read-only inspection at HEAD `b67e64dc840a471a2e72ddc1b0d0cab218241f3c`.

I inspected the registration, the cited prerequisite records and reviews, the relevant coupler/host/sub-model/driver/reader implementations, and the specified H32′, K′, K″, S1 and S2 archives. I also read the W4b-2y stage-A archive and relevant historical comparison records.

Short read-only checks used the repository’s `.venv/bin/python -B` with the network and cases directories on `PYTHONPATH`. They covered:

- Schedule lengths, subdivision, parent caps and nominal network-grid offsets/counts.
- An independent reconstruction of the failure-free host clock chains.
- Archived booked native counts, iterations, failures, cap values and terminal residuals.
- Strict M43 checks on H32′, K′ and K″.
- Archived endpoint ratios, S1/S2 sensitivity statistics and dense C-schedule differences.
- Checkpoint inventories, representative checkpoint contents, parser behavior and archive sizes.

All new calculations are identified above as **review diagnostics**. They are not W4b-2u outcomes.

No file was modified, created or deleted. No commit, ParFlow execution, replay, coupled run or test suite was launched. This review does not certify unbuilt M44/M45 behavior, future runtime, or a complete rehash of every historical manifest entry.