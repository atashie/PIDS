# W4b-2m critical review — the candidate's tolerance and the rain-off pond (landed)

**Reviewed:** 2026-11-04 at `b43818a`

**Sources:** the [landed record](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2m_candidate_tolerance__2026-11-03.md:1); the [pre-registration](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-03-W4b-2m-candidate-tolerance-prereg.md:1), including its build note and deviation 8-1; the specified registration, test, implementation and landing commits; the [W4b-2k integration and window reading](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2k_host_tolerance__2026-11-03.md:292) and [landed W4b-2k review](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2k_critical_review__2026-11-03.md:1); the W4b-2m driver and tests, inherited construction, gates, readers and meter code; all seven `W4b2m_*.json` files, stage logs, W replay archives, H32″ native logs and meter outputs; the specified W4b-2k, W4b-2h and W4b-2j comparators and older bases through their readers; and relevant local ParFlow source.

All new calculations and synthetic counterexamples below are **review diagnostics**. They do not replace registered thresholds or retrospectively change predictions.

## Recommendation

**Accept with corrections.** The landed numerical outcomes reproduce:

- W is **mixed** under its registered rule.
- H32″ is **accepted**, with D and V passing.
- tol32 is **pass**; C′’s tolerance status is **“pass (×0.001 against ×0.0001 at /32)”**.
- H32″ has the same **35 OBS exceptions by key** as H32′ against W‴; its event records pass the registered rule.
- Predictions have **seven hits and three misses: P3, P4 and P7**.

The principal corrections are consequential:

1. Remove the claim that tolerance “plays no part” in the host′ exceedances.
2. Withdraw the claimed attribution of the unexplained pond difference to the first step. Starting state and archived forcing are confounded with it.
3. Distinguish `InitialStep` from the first accepted step, and withdraw the assertion that K′ necessarily halves the initial step through M41′.
4. Keep 0.062 b as a conditional projection, not an adequately supported expectation for K′’s joint change.
5. Follow the registered **mixed → local host-step registration before K′** branch.
6. Fix the code path that can emit a passing tolerance status while V fails, and add the missing boundary and evidence-validity tests.

These corrections do not invalidate the complete landed archives. They do prevent accepting every causal statement in the record or reusing the driver unchanged as a dependable qualification gate.

## 1. W’s numerical reading reproduces

**Priority: high.**

**Review diagnostic — reconstruction from the archived decks, logs and dumps:**

| `step_div` | W32 MaxStep, d | Steps | W32 end pond, L | W16 MaxStep, d | Steps | W16 end pond, L |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.000127 | 36 | 0.436900235085456 | 0.000254 | 17 | 0.328883418740384 |
| 2 | 0.0000635 | 68 | 0.452896495166885 | 0.000127 | 33 | 0.399618797667704 |
| 4 | 0.00003175 | 133 | 0.466147763248587 | 0.0000635 | 65 | 0.440809935244364 |
| 8 | 0.000015875 | 261 | 0.475357267499323 | 0.00003175 | 129 | 0.462667415162481 |

All eight deck gates pass. The decks equal `replay_db(archive, 1, s)` exactly: the three print keys and `DumpInterval` change, and at `s > 1`, `InitialStep` and `MaxStep` change. `ResidualTol` remains `1e-9`. The staged input files match their respective archived inputs byte for byte.

All eight clocks reconstruct, all norm gates pass, and every recomputed meter field matches its stage record. Across these 742 steps, the largest reconstructed max-norm/tolerance ratio is approximately **0.991946**.

Both `s = 1` identities hold within `1e-9 L`; their pressure identities are exact. Their complete M-I1 and M-I2 checks also pass.

The derived quantities reproduce:

- \(d_2 = 0.0159962600814285\) L.
- \(d_3 = 0.0132512680817026\) L.
- \(d_4 = 0.00920950425073547\) L.
- \(d_3/d_2 = 0.828397889\), \(d_4/d_3 = 0.694990411\).
- \(|q_2-p_1| = 0.0372814374177520\) L.
- \(p_1-q_1 = 0.108016816345072\) L.
- The response read from the parent window is **0.418745169765344 b** at 0.29165 d.
- Their registered projection is **0.0620121650503909 b**.

The recomputed `w_reading` equals [W4b2m_EW.json](/Users/arik/parflow-runs/w4b2m/W4b2m_EW.json:1). No numerical discrepancy explains away P3 or P4.

**Action:** Retain the table, identity, mixed classification, local-check miss and projection arithmetic. Correct their interpretation as specified below.

## 2. H32″’s acceptance, meter, OBS comparisons and tolerance screen reproduce

**Priority: high.**

**Review diagnostic — H32″:**

| Check | Recomputed result |
|---|---|
| D | Pass; 275 decks, all at rung 0 |
| First deck against H32′ | `ResidualTol` is the only differing key |
| Acceptance | Accepted; A1, A2 and A4–A9 pass; A3/A10 remain descriptive |
| Endpoints, flags, rung-2 chunks | All eight read; no flags; no rung-2 chunks |
| M40 | Pass, 3,040 records |
| Strict M43 | Pass, 80 chunks |
| V | Holds |
| Accepted host steps | 2,723 |
| Accepted Newton iterations | 6,075 |
| One-iteration steps | 6, or 0.220345% |
| Booked dump retry | `c0076r3a0d1` |
| Meter | 80 distinct chunks; M-I1 and M-I2 pass |
| Booked/meter histories and tables | Equal on all 80 chunks |
| Maximum relative L2 reconstruction discrepancy | \(9.1120\times10^{-8}\) |
| Maximum reconstructed max-norm/tolerance | 0.979976007 |
| Native evaluation logs inspected | 275; no malformed or failure blocks |

D has the scope actually registered: full key equality except tolerance on the **first** deck, and the correct rung tolerance on every written deck. It is not a claim that all later input states equal H32′’s.

The meter arrays reproduce exactly: **3,120 checked arrays**, covering clocks, domain terms, row-class terms, closure maps and internal faces.

**Review diagnostic — endpoint balances:**

| Endpoint, d | Meter full residual, L | Meter minus A6 domain residual, L |
|---:|---:|---:|
| 0.083328 | −0.000696324363 | −1.32×10⁻¹² |
| 0.124992 | −0.000721478938 | −1.92×10⁻¹² |
| 0.166656 | −0.000869297918 | −1.19×10⁻¹² |
| 0.208320 | −0.000901690939 | −1.89×10⁻¹² |
| 0.249984 | −0.000928714888 | +2.71×10⁻¹² |
| 0.291650 | −0.000980860430 | +6.36×10⁻¹¹ |
| 0.333316 | −0.001022605317 | +6.32×10⁻¹¹ |
| 0.374982 | −0.001027226909 | +6.37×10⁻¹¹ |

A6 passes at every endpoint. The terminal balance improves by about **9.30-fold**, reasonably described as approximately tenfold.

The OBS and event readers reproduce the archived E output. The 35 exceptions against W‴ are:

- `depth_mm`: rows 0–18 and the mean at 0.166656 d;
- `V_F`: rows 6–18 at 0.166656 d;
- `iv_net` and `iv_out`: totals at 0.20832 d.

The 80 event records comprise **57 both-observed pairs within the bracket-based budget and 23 jointly censored pairs**. “Every event record within” is acceptable shorthand for that registered rule, not a claim that 80 event times were observed.

**Review diagnostic — comparisons on the 1,640 frozen keys:**

| Comparison | Maximum \(|d|/b\) | Above b/6 | Above b/3 |
|---|---:|---:|---:|
| H32″ − H32′, tol32 | 0.005811625882 | 0 | 0 |
| H32″ − H16′, descriptive | 0.558299002334 | 126 | 37 |
| H32″ − H32, descriptive | 1.638710271023 | 249 | 105 |

tol32’s largest item is depth row 18 at 0.166656 d. Its eight settlement-row values range from **−0.00549148 to −0.00581163 b**. On the 37 host′ exceedance keys, its maximum magnitude is **0.000201670976 b**: approximately 0.0002 b, rather than literally bounded by the rounded decimal.

The descriptive comparisons and the H32 reconstruction reproduce. H32 remains unaccepted; subtracting its values does not rehabilitate it.

**Action:** Retain these results and their descriptive labels. Use “approximately” with rounded maxima and preserve the distinction between acceptance, agreement with W‴ and finite sensitivity.

## 3. The tolerance pass is sound; “the tolerance plays no part” is not

**Priority: high.**

The finite sensitivity conclusion in [registration:134](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-03-W4b-2m-candidate-tolerance-prereg.md:134) is supported. The stronger sentence in [record:30](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2m_candidate_tolerance__2026-11-03.md:30) is not.

A passing pair can share a bias. It can also share iteration counts because discrete Newton iterations overshoot both stopping thresholds. Small differences between two tolerances do not bound their common error or errors from time stepping, coupling, spatial discretisation or the model.

However, two particular loopholes are excluded here:

- **Rung-2 tolerance overlap did not occur.** H32″’s rung-2 tolerance would indeed equal H32′’s rung-0 tolerance, but every booked solve and every written deck inspected is at rung 0. In `c0073r2a0`, `r2` identifies the coupling iterate; `a0` identifies the solver rung.
- **The printed L2 norm was not mistaken for the stopping norm.** Local KINSOL uses the scaled maximum norm for convergence; its printed `fnorm` is L2. See [kinsol.c:1478](/Users/arik/parflow/src/pfsimulator/kinsol/kinsol.c:1478) and [kinsol.c:1530](/Users/arik/parflow/src/pfsimulator/kinsol/kinsol.c:1530). The rebuilt norms pass the correct checks.

**Review diagnostic:** H32′ has 142 accepted solves whose printed final L2 exceeds the tolerance; H32″ has 175. Their largest printed L2/tolerance ratios are about 14.95 and 14.87. These are not stopping-test failures. The reconstructed maximum norms satisfy the tolerances.

The intervention was also real. H32″ used `1e-10`, H32′ used `1e-9`, and all booked solves returned convergence code 1. Their time tables match on all 80 chunks. Newton counts increased on **243 steps**, stayed equal on 2,480, and decreased on none, adding 291 iterations.

The approximately tenfold balance improvement with an almost unchanged OBS vector shows that the accumulated balance is responsive to this tolerance intervention while these OBS quantities are comparatively insensitive to it. It does **not** establish that:

- the balance residual is a bound on solution error;
- the tolerance has zero influence on the OBS vector;
- another decade would necessarily be smaller;
- the tolerance is adequate at K′’s finer settings.

**Action:** Replace “the tolerance plays no part there” with:

> The next tenfold tightening changes the 37 host′ exceedance items by at most approximately 0.000202 b, so this measured tolerance response does not explain the host′ exceedance.

Keep C′ provisional and keep the tolerance status explicitly attached to this pair and schedule.

## 4. W is a fair frozen-chunk probe, but not a MaxStep-only experiment or a coupled continuation

**Priority: high.**

The registered replay construction is implemented faithfully. It is useful for asking how a particular frozen chunk responds to the specified step refinement.

Its limitations must remain attached to the answer:

1. `step_div` changes **both** `InitialStep` and `MaxStep`, as explicitly registered at [registration:39](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-03-W4b-2m-candidate-tolerance-prereg.md:39).
2. Each ladder fixes its own archived initial pressure and source field. Those fields differ between W16 and W32.
3. The coupled exchange is frozen at the booked iterate. A new coupled run would recompute exchange and subsequent states.
4. `_w_meter` reads the **sum of row ponds at the chunk end**. It does not establish convergence of the full pressure field, rowwise ponds, intermediate trajectory or later trench response. See [w4b2m.py:147](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2m.py:147) and [w4b2q.py:971](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2q.py:971).

Consequently, “MaxStep alone does not carry the coupled change” is not a clean causal result from this design. Even the within-W16 change \(q_2-q_1\) changes the startup step as well as the cap.

The demonstrated statement is narrower:

> Applying the registered joint step scaling to H16′’s frozen chunk does not reproduce H32′’s coupled remainder.

**Action:** Describe W as a frozen-state, frozen-forcing response to joint startup/cap scaling. Reserve “MaxStep-only” for an experiment that holds the startup control fixed.

## 5. The first-step attribution is unproved, and the archive contains material confounding evidence

**Priority: high.**

The record’s “likely the chunk’s first step” language at [record:45](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2m_candidate_tolerance__2026-11-03.md:45), and its stronger assertions at [record:125](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2m_candidate_tolerance__2026-11-03.md:125) and [record:155](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2m_candidate_tolerance__2026-11-03.md:155), outrun the experiment.

**Review diagnostic — chunk-73 initial states:**

| Quantity | H16′ start | H32′ start | H32′ − H16′ |
|---|---:|---:|---:|
| Sump pond, L | 9.891864087 | 9.891752771 | −0.000111316 |
| Domain subsurface storage including specific storage, L | 4467.997816372 | 4468.054562024 | +0.056745653 |
| Meter-region subsurface storage, L | 46.638145408 | 46.638129427 | −0.000015980 |

The similar total pond does not establish similar initial fields. The initial pressure arrays differ in **7,081 cells**, with a maximum absolute difference of approximately **0.18066 m**. The domain storage difference is larger than the unexplained 0.03728 L end-pond gap. That comparison does not prove that storage causes the gap, but it decisively prevents dismissing the initial state.

The source fields also differ. Their chunk-integrated booked-source difference is approximately **0.00019854 L**. This is small in aggregate, but it is another uncontrolled difference; the source arrays are not identical.

There is also a terminology error. `InitialStep` is the growth-controller seed. ParFlow grows and clamps it before taking the first accepted step. This is already documented in [w4b2q.py:171](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2q.py:171).

**Review diagnostic — equal-MaxStep pair, MaxStep = 0.000127 d:**

| Quantity | W16/s2 | W32/s1 |
|---|---:|---:|
| Deck `InitialStep`, d | 0.0001025 | 0.000017 |
| First accepted step, d | 0.000127 | 0.0000221 |
| First three accepted steps, seconds | 10.9728, 10.9728, 10.9728 | 1.90944, 2.48227, 3.22695 |
| Pond after step 1, L | 9.773912983 | 9.886466750 |
| Pond after step 2, L | 9.579194242 | 9.873120281 |
| Pond after step 3, L | 9.333991403 | 9.845900313 |

The accepted steps are visible in [W16/s2’s log:18](/Users/arik/parflow-runs/w4b2m/W16/s2/c0073r2a0.out.log:18) and [W32/s1’s log:18](/Users/arik/parflow-runs/w4b2m/W32/s1/c0073r2a0.out.log:18). These pond readings occur at different elapsed times and therefore are not paired causal measurements. They show materially different startup trajectories.

The leftover gap is **34.51%** of \(p_1-q_1\). That is a useful arithmetic fraction, not a decomposition assigning 34.51% of the coupled change to the first step.

Finally, M41′ does **not** imply that K′ halves the initial step. Its rule is `dt0 = min(carried_dt0, h_max)` at [parflow_host.py:929](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:929). H32′ carries approximately `1.74e-5 d` into chunk 73, already below both the /32 cap and the proposed /64 cap. Holding that carry fixed while halving the cap would not halve the seed. K′’s earlier trajectory may produce a different carry; its value must be read, not assumed.

**Action:** Replace the attribution with an explicitly post hoc hypothesis involving startup stepping, initial fields and forcing. Correct seed-versus-step terminology and the claimed consequence of M41′.

## 6. “Mixed” is correct; it does not establish nonconvergence

**Priority: medium.**

The registered classification is unambiguous for these data: both ratios lie between one half and one. The record’s carefully qualified wording, “does not settle **by the registered screen** … down to /256,” is defensible. The less qualified wording in the registration’s decision table is too broad.

The screen demands successive reductions of at least a factor of two. It is a chosen operational criterion, not a general convergence test. A quantity with error proportional to \(h^p\), \(0<p<1\), can converge while failing it indefinitely.

**Review diagnostic:** interpreting the two ratios as apparent orders gives approximately **0.272 and 0.525**. These are descriptive calculations, not reliable asymptotic order estimates. Nevertheless, the shrinking positive increments and improving ratio provide evidence of diminishing sensitivity. They are not evidence of a divergent remainder.

Thus the wording should neither erase that trend nor convert it into demonstrated settlement. The final increment is still **0.00921 L**, and the registration supplies no absolute pond-error criterion connecting that increment to an acceptable remainder error.

The equal-cap gaps also reproduce: **0.0372814, 0.0120866 and 0.00348035 L**. They show that these two particular replay families approach one another over the tested caps. They do not separately establish that the initial-state effect and first-step effect each diminish. Those effects, and their interactions with forcing and cap, remain combined.

**Action:** Keep “mixed.” Say that the registered factor-of-two criterion is unmet despite decreasing increments. Replace “the start state and the first step matter less” with “the combined difference between these two replay families decreases at the tested equal caps.”

## 7. The 0.062 b projection is reproducible but weak as an expectation for K′

**Priority: high.**

The formula is registered and arithmetically correct:

\[
\frac{0.0159962600814}{0.1080168163451}
\times 0.418745169765
=0.0620121650504\ b.
\]

Its interpretation requires several assumptions:

- the later trench response scales proportionally with this end-pond remainder;
- the previous /16→/32 response supplies a transferable response coefficient;
- the coupled /32→/64 remainder change resembles the frozen H32′ replay change;
- changes to preceding states, exchange feedback, startup stepping, radial controls and network substeps do not materially alter that estimate.

None is established by W. Moreover, \(d_2\) itself is a **joint InitialStep/MaxStep** perturbation, so calling the projection a “host cap alone” estimate is incorrect.

**Review diagnostic:** applying the same coefficient to W16’s equal-cap /32→/64 increment, \(q_4-q_2\), gives approximately **0.15968 b**, rather than 0.06201 b. This is not a competing prediction for K′. It illustrates sensitivity to the chosen frozen replay family.

The present archive supplies no defensible uncertainty band for the joint K′ response. In particular, it does not justify a narrow band around 0.062 b or guarantee a response below b/3.

**Action:** Preserve 0.062 b as a labelled conditional reference calculation. Do not make it the principal scored expectation for K′ before the local discrimination. If a later registration adopts a numerical expectation, predeclare its observable, sign, interval and assumptions; explain how the local experiments inform that interval. Do not present an arbitrary broad band as a confidence interval.

## 8. The next step should follow the registered mixed branch: local discrimination, then K′

**Priority: high.**

The two decision rows are compatible. tol32 passing supports using ×0.001 for K′. W being mixed calls for a host-step registration **before K′**. See [registration:209](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-03-W4b-2m-candidate-tolerance-prereg.md:209).

The record’s offer of two equally registered orders at [record:128](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2m_candidate_tolerance__2026-11-03.md:128) is therefore inaccurate. Arik can authorize a different sequence, but that would be an explicit change of plan.

A useful local registration should cross the factors instead of merely varying the first step at one start:

- At fixed MaxStep, use **both archived initial pressure fields** and **both startup seeds**.
- Hold the source field common when measuring the initial-state effect. Because the archived source fields differ, repeat or cross that factor if assigning the observed gap among causes.
- Include the original native-input combinations as identity controls.
- Repeat the informative combinations at /64 if the purpose is to inform the projection.
- Preserve the rest of the deck, including tolerance, growth factor, minimum step, stop time and solver settings. Register precisely which files and keys may differ.

A minimal two-state/two-seed experiment at one common forcing has four cells. Adding the second archived forcing gives eight. This remains a small local investigation, but its contrasts have identifiable meanings.

The readings should include actual accepted clocks; seed and first accepted step separately; initial and final rowwise pond and storage; intermediate drain-down; domain balance; spatial pressure differences; and the registered sum of end ponds. Report factorial differences and interactions. Do not infer the mechanism from one endpoint sum.

Require exact input provenance, deck gates, full stop-time coverage, mapped histories and reconstructed norms on every replay. Use identity and ledger reconciliation on unchanged controls; changed-step experiments should not be required to reproduce the original end state.

For K′ afterward:

- Keep `(1/256, rnd(ΔK/64), 80)` at ×0.001 as the primary joint comparison against H32′.
- Preserve schedule, physics, executable, forcing rules, retry rules and unperturbed controls.
- Require D, V, A1–A10 in their established roles, endpoint A6, M40, strict M43, complete meter coverage and norm reconstruction.
- Use the same 1,640 keys, budgets and incomplete/exceeds/pass semantics; report signed differences and carried exception sets.
- Keep comparisons with H16′ and J2′ explicit about their changed controls. Treat comparisons with H32″ as mixed-control comparisons unless a common-tolerance counterpart is provided.
- Preserve the ×0.01 archives and H32’s unaccepted status.
- Predeclare a tolerance check at the finest setting before relying on K′ as a qualified configuration. If both K tolerances are available, compare the refinement responses across tolerances as an interaction diagnostic.
- State that a joint pass does not isolate component convergence or exclude cancellation.

Observed costs support a local check costing seconds to tens of seconds, subject to its chosen matrix. They do not price K′ reliably. Register separate arm caps and meter deadlines, count both solver and meter work, and state concurrency. H32″’s approximately 19.3-minute isolated run is a reference observation, not a runtime promise for /64.

**Action:** Register the discriminating local experiment first, then register K′ using its results and the corrected validity path.

## 9. A real code defect allows tol32 to pass while V fails

**Priority: high; fix before reuse.**

The registration requires both members to be complete, including V. Yet `stage_E` computes V and tol32 independently:

- V at [w4b2m.py:585](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2m.py:585);
- tol32 and status immediately afterward;
- V failure is appended to descriptive text, without forcing the tolerance status to incomplete.

`tol32` calls `k.screen`, which checks the inherited acceptance/completeness fields and D, but has no V argument. See [w4b2m.py:294](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2m.py:294) and [w4b2k.py:859](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2k.py:859).

**Review diagnostic — in-memory counterexample:** I supplied the landed meter record with its first chunk’s norm state and aggregate norm state changed to `fails`, intercepting all output writes. The reader produced:

- acceptance: `accepted`;
- V: `false`, identifying the failed norm evidence;
- tol32: `pass`;
- C′ tolerance status: `pass (x0.001 against x0.0001 at /32)`.

This violates [registration:129](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-03-W4b-2m-candidate-tolerance-prereg.md:129). Reporting the V failure elsewhere does not repair a passing qualification status.

The landed archive is unaffected because its V independently passes. The archived H32′ evidence also passes when rechecked.

**Action:** Make the tolerance qualification explicitly depend on both members’ required validity evidence, with failed or unavailable V yielding `incomplete` and `untested (incomplete)`. Test this through the E-stage assembly, not only the pure numerical comparison.

## 10. The new code works on this archive, but the tests leave specific gaps

**Priority: medium.**

The important implemented paths are sound for the landed inputs:

- `_arm_record`, `_as_j` and `_arm_run` preserve the intended construction while changing tolerance and metadata; context substitutions restore their previous bindings.
- `expected`, `deck_gate_H` and `deck_gate_dir_H` implement the registered tolerance intervention.
- `deck_gate_w` compares the entire expected dictionary, rejecting extra or altered keys.
- `_w_meter` sums the intended `R_pond` rows; unchanged-control identity checks are computed only at `s = 1`.
- `w_set` reads its deadline after staging and before launch, uses the bounded process-group launcher, and checks again after metering. `stage_W` checks the aggregate deadline.
- `_resp_b` reads the correct terminal sample of the parent window for this archive.
- The frozen-key comparison, descriptive arithmetic, package assembly and ten landed prediction scores reproduce.

The remaining issues deserve explicit tests and corrections:

**Boundary coverage.** `w_state` correctly uses `≤` at half and `≥` at equality. Moving U3’s decimal fixture off the boundary was a reasonable repair to a non-boundary test, but it did not test the boundary that exposed the problem. See [test_w4b2m.py:112](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/tests/test_w4b2m.py:112).

**Review diagnostic:** `[1, 0.5, 0.25]` returns `settling`; replacing the last value by its next representable larger float returns `mixed`; `[1, 1, 0.5]` returns `not settling`. `[0,0,0]` returns `settling` by branch precedence, although both written inequalities can apply. Add exact binary boundary and adjacent-float cases, and document the zero case. Do not silently introduce an epsilon into a frozen rule.

**W evidence validation.** `w_reading` collapses records into a dictionary keyed by `s`, silently accepting duplicates. It also checks `I1.exact`, not the full `I1.pass_`. An exact final pressure can coexist with a failed summed-flux or step-table identity.

**Review diagnostics:** duplicating a landed W record leaves W complete; changing `I1.pass_` to false while retaining `exact=true` also leaves W mixed and complete. Actual landed records have neither defect. Require the expected records once each and enforce the intended complete identity gate. Add a direct `_w_meter` test for the row sum and missing end-state evidence.

**Extrapolation contract.** The registration calls the optional output a first-order extrapolation, but [w4b2m.py:284](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2m.py:284) uses the observed signed ratio \(r=d_4/d_3\):

\[
p_8+d_4\,r/(1-r).
\]

That is a geometric-ratio extrapolation, not a fixed first-order extrapolation unless \(r=1/2\). U3 now explicitly tests this different formula. W is mixed, so this dormant discrepancy changes no landed result.

**Scoring details.** P3’s prose uses the rounded literal `0.436900`; code scores \(|q_2-p_1|\). The difference is only about \(2.35\times10^{-7}\) L here and cannot change the miss, but a future boundary test should resolve the contract. P10’s equality clause should explicitly check the required count of 35 as well as key equality. Missing factual fields should remain unread rather than becoming false merely through `bool(...)` or equality with `None`.

**Action:** Add targeted tests for these cases, fix the V propagation first, and align the extrapolation and scoring contracts before reuse. Preserve the current archive and registered scores.

## 11. The prediction misses are honestly recorded, but their explanations and the error list need correction

**Priority: medium.**

All ten clause-level scores reproduce:

| Prediction | Result | Basis |
|---|---|---|
| P1 | Hit | B’s first archived reading passes |
| P2 | Hit | Both identities hold |
| P3 | Miss | 0.0372814 L exceeds 0.0108 L |
| P4 | Miss on both clauses | Mixed; d2 = 0.0159963 L |
| P5 | Hit | Complete, accepted, required checks pass, no native failure |
| P6 | Hit | 2,723 steps; one chunk-76 dump retry |
| P7 | Miss | 6,075 is below 6,300 |
| P8 | Hit | tol32 passes; maximum below 0.02 b |
| P9 | Hit | Terminal residual magnitude below 0.003 L |
| P10 | Hit | Same 35 keys; event rule passes |

The misses have not been rescored into successes. That is good conduct.

Their explanations need more restraint. At [record:147](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2m_candidate_tolerance__2026-11-03.md:147), “Neither held” is too categorical. The experiment did not isolate MaxStep, and failure of the first-order shrinkage screen does not disprove eventual first-order behavior. P7’s explanation is consistent with the observed 5.03% iteration increase.

The registration error in §6 is incomplete. P3 was indeed an equal-cap comparison; that part was true. The mistake was treating cap equality as sufficient control despite different startup stepping, initial pressure fields and source fields. The result does not establish that the first-step difference specifically caused the miss.

The labelling audit is:

- **H32″ − H16′ and H32″ − H32 were preregistered as descriptive outputs**, at [registration:143](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-03-W4b-2m-candidate-tolerance-prereg.md:143). They are not unregistered post hoc comparisons.
- The q-sequence and projection were also registered.
- The equal-cap gap sequence is a post hoc calculation from registered outputs; its causal interpretation was not registered and should be labelled exploratory.
- The first-step attribution is a post hoc hypothesis, inconsistently qualified between sections and repeated too strongly in the landed registration header.
- The extrapolation-contract discrepancy, validity propagation defect and unsupported K′ startup claim are missing from §6.

There was **no Codex preregistration review**. The recorded authorization was “build as registered”; this review does not imply prior independent approval of the design.

**Action:** Preserve all scores. Amend the explanations, label exploratory interpretations, and expand §6 to include the substantive errors identified here.

## 12. Conduct and provenance are consistent with the registered deviation

**Priority: low.**

Deviation 8-1 was committed at **13:37:14**, before B’s **13:37:20** launch. The four registered launch stages—B, W, H32″ and M—store before/after battery readings and identify deviation `8-1`. All report battery power, 100%, discharging. Power does not enter the numerical values or gates.

Every launch record reports:

- HEAD `f33144b7e23e40a502658dbb69e2c8ad03bfc8d5`;
- an empty run-path status;
- the same executable hash as W4b-2k:
  `546cca54e4529564b2cd140ca707d773e681678f773f63701504425433e18faa`.

The current executable matches that hash. The inspected shared construction, readers and meter code are unchanged from the specified parent integration.

The stage order and durations agree with the record. H32″ ended at approximately **13:59:40**; its meter began at **15:02:28**, a **62-minute 48-second** gap. That delay changes elapsed workflow time, not an archived-state calculation.

The stated isolated H32″ duration, **1,155.7 s**, should not be compared as a solver speedup with H32′’s **1,235.6 s** under concurrent work. The record correctly says this. The stage chronology supports the declared sequence; it is not an independent historical inventory of every process on the machine.

The run and meter records report no moved-aside directory, all required evidence is complete, and the driver refuses existing stage JSONs. These observations support the fresh-directory/write-once account; they are not a retrospective proof that every archive file was never altered.

One immaterial timestamp correction: `stage_E.log` starts at **15:03:50**, while the record groups E and summary at 15:03:51.

**Action:** Retain the battery deviation, runtime caveat and disclosed meter delay. Correct the one-second timestamp if revising the conduct table; draw no performance conclusion from these two run durations.

## Verification performed

- Confirmed HEAD `b43818a` and inspected the specified commit sequence, original registration, build note, battery deviation and U3 fixture change.
- Read all seven W4b-2m stage JSONs, their stage logs, the B JUnit archive, the specified parent records and reviews, and relevant inherited and native source.
- Reconciled B’s **61 passing tests**: W4b-2m 8, W4b-2k 19, W4b-2h 16 and W4b-2j 18; no archived failures or skips.
- Independently invoked the four existing pure W4b-2m tests **U2, U3, U4 and U7** in memory; all passed. Did not rerun the file-writing full suite.
- Rechecked all eight W decks and staged inputs; reconstructed their meters, clocks, stopping norms, identities, pond ladder and reading.
- Reconstructed all 80 H32″ meter chunks and their stopping norms, covering **2,723 steps**, and compared **3,120 stored arrays** exactly.
- In total, reconstructed the new meter/norm evidence for **88 replay chunks and 3,465 accepted steps**.
- Inspected all **275 H32″ native evaluation logs**; independently counted booked steps, Newton iterations, return codes and one-iteration stops.
- Recomputed H32″’s acceptance, endpoint A6, M40, strict M43, V, OBS, events, tol32, descriptive comparisons and all ten prediction scores.
- Re-read H16′, H32′ and J2′ acceptance, items and events through the inherited readers; they match their archived records after nonfinite-value normalization. Rechecked their recorded V evidence.
- Computed the initial-state, startup-clock, gap-ratio and projection-sensitivity diagnostics reported above.
- Exercised the V-propagation, W-identity, duplicate-record and boundary counterexamples entirely in memory, intercepting stage output writes.
- **No file was modified, created or deleted; no commit was made; no ParFlow, replay solver or coupled run was launched.**