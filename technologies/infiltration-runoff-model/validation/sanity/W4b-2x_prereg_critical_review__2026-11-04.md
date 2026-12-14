# W4b-2x pre-registration review — the crossed chunk-73 test

**Reviewed:** `docs/plans/2026-11-04-W4b-2x-crossed-chunk73-prereg.md`, at commit `6f1ded3`  
**Date:** 2026-11-04

## Recommendation

**Amend before building. Retain the 16-cell factorial design.**

The design can separate the effects of the three specified inputs on the frozen chunk’s endpoint pond. Its native-corner construction is reproducible, and the factorial arithmetic is correct.

The registration nevertheless needs substantive corrections:

- C64 is **not K′’s exact coupled cap** under the current rounding rule.
- The seed contrast diagnoses W4b-2m’s replay families; it is not, especially at C64, a direct test of M41′’s coupled seed rule.
- Crossing pressure and source is a valid prescribed-input experiment, but it deliberately breaks a coupled consistency relation: the source includes removal of the source twin’s starting pond.
- “Seed-led” cannot establish a startup contribution to the 0.292 d coupled exceedance.
- The inherited staging, meter and identity helpers need explicit adaptation. Reusing their W-loop assumptions would give incorrect gates.
- Completeness, prediction readability and several adversarial tests need to be specified before implementation.

All new numerical checks and synthetic examples below are **review diagnostics**, not additional experimental results.

## 1. F1–F8 mostly reproduce, but several qualifications matter

**Priority: medium.**

The facts are registered at [prereg:49](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-04-W4b-2x-crossed-chunk73-prereg.md:49).

| Fact | Review finding |
|---|---|
| **F1 — unchanged run path** | Confirmed for the listed shared paths against `f33144b`. The current W4b-2m code equals `6155096`; its tests equal `b2d5420`; the record equals `03afd99`. The changed existing functions in `w4b2m.py` are `_w_meter`, `w_state`, `w_reading`, `score_predictions` and `stage_E`; additions are readers, diagnostics and their helpers. The replay construction and launcher were not changed. |
| **F2 — decks and fixed inputs** | Confirmed. The two archived databases differ in exactly `TimeStep.InitialStep` and `TimeStep.MaxStep`. All six fixed PFBs are byte-identical. All eight input `.dist` files are also identical between twins, each containing `0\n`. |
| **F3 — starting pressures** | Confirmed: 7,081/11,520 unequal cells; maximum difference **0.1806601595 m**, at zero-based `(k,j,i)=(39,13,5)`; 433 cells exceed 1 mm, in layers 39–42 and 46. Region R contains 95 cells and has maximum difference **0.0039680339 m**. Its storage and pond differences are **−0.0000159801 L** and **−0.0001113163 L**. Domain subsurface storage differs by **+0.0567456527 L**. |
| **F4 — sources** | Confirmed: 171 unequal cells, 19 in R, confined to layers 43–47. The integrated difference is **+0.0001985395 L**. However, this field includes the pond-removal sink as well as subsurface exchange; that distinction matters for interpreting F. |
| **F5 — growth and clamping** | Correct for the controller and the archived failure-free replays. Distinguish the first **proposed** step from the first **accepted** step: a crossed cell could experience a failed solve and step reduction. |
| **F6 — identities** | All four endpoint ponds reproduce from the archived dumps and meter. See the table below. |
| **F7 — carry** | The logged carries reproduce: **0.0002050766 d** and **0.0000174 d**. The statement omits subsequent base-unit rounding before deck writing. The actual archived seeds are **0.000205 d** and **0.000017 d**. |
| **F8 — dumps and cost** | Confirmed for the four controls: pressure and saturation dumps cover every index from 0 through the final accepted step; `press.00000` equals the selected start array exactly. Recorded child durations span **0.971–1.618 s**. |

**Review diagnostic — the four archived controls:**

| Cap | Native corner | W4b-2m reference | Steps | End sump pond, L |
|---|---|---|---:|---:|
| C32 | S16F16I16 | W16/s2 | 33 | 0.399618797667704 |
| C32 | S32F32I32 | W32/s1 | 36 | 0.436900235085456 |
| C64 | S16F16I16 | W16/s4 | 65 | 0.440809935244364 |
| C64 | S32F32I32 | W32/s2 | 68 | 0.452896495166885 |

All four reconstructed clocks reach `0.004066 d`, have no failed steps, and pass the norm gate. Their maximum reconstructed max-norm/tolerance ratios are approximately 0.7892, 0.9415, 0.9479 and 0.9666, respectively.

F1’s phrase “a missing end state as no pond” should mean **unread/null**, not zero pond. That is what the corrected implementation does at [w4b2m.py:147](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2m.py:147).

**Amendment:** Correct F7 to include rounding; qualify F5’s accepted-step claim; identify F4’s surface-removal component; state that layer numbers are zero-based and “missing pond” means unread.

## 2. The seed levels are clean interventions, but their meaning—and C64’s cap—needs correction

**Priority: high.**

At a fixed cap, I changes only `InitialStep`. That is a clean numerical intervention. Scaling the archived seeds is also the correct construction **for decomposing the already-observed W4b-2m equal-cap gap while preserving its controls**.

It is not the same intervention as recomputing M41′’s seeds at the new cap.

M41′ reads the preceding log’s last step, clamps it, and rounds before writing the deck. See [parflow_host.py:929](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:929), [parflow_host.py:949](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:949), [parflow_host.py:638](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:638), and [parflow_host.py:1022](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/parflow_host.py:1022).

**Review diagnostic — holding each archived chunk-72 carry fixed:**

| Quantity | C32 | Registered C64 |
|---|---:|---:|
| Registered cap, d | 0.000127 | 0.0000635 |
| Registered I16 seed, d | 0.0001025 | 0.00005125 |
| Registered I32 seed, d | 0.000017 | 0.0000085 |
| Coupled cap `rnd(0.004066/n)`, d | 0.000127 | **0.000064** |
| M41′ seed from H16′’s archived carry at that coupled cap, d | 0.000127 | 0.000064 |
| M41′ seed from H32′’s archived carry at that coupled cap, d | 0.000017 | 0.000017 |

These last two rows are counterfactual calculations holding the old carries fixed, **not predictions of K′’s actual carries**.

At C32, the distinction for I16 does not change its controller trajectory: both 0.0001025 and 0.000127 produce the cap on the first selection. With the other inputs fixed, seeds at or above `cap/1.3` are equivalent here. Thus C32 effectively contrasts **starting at the cap** against **growing from the rounded shortened-remainder seed**.

At C64, I32 is additionally halved by the replay construction. M41′ would not halve the archived H32′ carry merely because the cap falls. Both registered C64 seeds also lie off the coupled builder’s `1e-6 d` rounding grid.

The cap discrepancy is real. The assertion “C64, K′’s cap” at [prereg:24](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-04-W4b-2x-crossed-chunk73-prereg.md:24) is false under the current builder. A small cap difference can materially change terminal alignment: a failure-free sequence starting at the cap takes **65 steps with a final approximately 2e-6 d remainder** at 0.0000635 d, versus **64 steps with a final approximately 34e-6 d remainder** at 0.000064 d. This is controller arithmetic, not a replay.

The growth and stop truncation are supported by [select_time_step.c:104](/Users/arik/parflow/src/pfsimulator/parflow_lib/select_time_step.c:104), [solver_richards.c:2981](/Users/arik/parflow/src/pfsimulator/parflow_lib/solver_richards.c:2981), and [solver_richards.c:3210](/Users/arik/parflow/src/pfsimulator/parflow_lib/solver_richards.c:3210).

**Amendment:** Keep the registered levels and 16 replays, but define I as the **scaled archived seed**, describe C64 as **half the archived C32 cap**, and remove its identification with K′’s exact cap. State that this diagnoses W’s gap. A seed-rule intervention should separately compare the rounded carried-remainder seed with a specified alternative, such as the cap or last full step, at the actual rounded coupled cap.

## 3. Crossing S and F is legitimate, but it deliberately breaks coupled consistency

**Priority: high.**

There is no missing independent saturation state in these ParFlow restarts. The deck initializes pressure from a PFB, then ParFlow computes saturation from pressure and the common constitutive parameters. See [solver_richards.c:1418](/Users/arik/parflow/src/pfsimulator/parflow_lib/solver_richards.c:1418). The archived frame-zero saturation arrays equal their respective preceding chunk’s final saturation arrays exactly.

Both decks have:

- `StartTime = 0.0`;
- `StartCount = 0`;
- `StopTime = 0.004066`;
- topology `1 × 1 × 1`;
- identical constitutive, boundary and solver settings.

The absolute coupled start time is approximately 0.249984 d in both ledgers. There is no additional ParFlow restart file or independently supplied pond state. Pond is derived from positive top pressure. The coupled host carries additional network and bookkeeping state, but those are outside this frozen replay and influence it through the selected forcing.

The important inconsistency is in F.

**Review diagnostic:** In each twin, the source’s 19 top-layer sump sinks integrate to exactly the negative of that twin’s initial row ponds, to floating-point precision:

- H16′: **−9.8918640869 L**;
- H32′: **−9.8917527706 L**.

The source difference decomposes into approximately:

- **+0.0001113163 L** from the surface-removal component;
- **+0.0000872232 L** from the remaining subsurface component.

The source-difference L1 volume is approximately **0.0002191101 L**, so its small signed total is not concealing large opposing source-volume differences.

This dependence is explicit in the coupler’s `drain_req = host.pond/dt + ...` at [coupler.py:1478](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1478), with exchange placement at [coupler.py:1512](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/network/pids_network/sidecar/coupler.py:1512).

Consequently, S32F16 prescribes slightly more surface removal than S32’s initial pond in every sump row; S16F32 prescribes slightly less. The discrepancy totals 0.0001113163 L, with a maximum row discrepancy of approximately 0.0000078192 L.

That does **not** invalidate the prescribed-source ParFlow problem. It means the crossed cells are interventions on archived inputs, not self-consistent alternative coupled chunks. Recomputing F from S would destroy the intended independent crossing.

**Amendment:** State this explicitly. Report the rowwise imposed surface removal minus starting pond and any resulting sump dry-out. Do not gate crossed cells against the original coupled drain policy or ledger. Define F as the **whole archived source field, including surface removal and subsurface exchange**; do not interpret forcing-led as specifically network/radial-exchange-led.

## 4. Native-corner identities are feasible, but need independent checks in every changed cell

**Priority: high.**

The proposed construction can reproduce W4b-2m’s native corners exactly.

**Review diagnostic:** Applying `replay_db(D_I, 1, sd)` in memory and serializing with `write_db`’s sorted-key layout reproduces all four archived replay decks **byte for byte**. All eight inputs and their `.dist` companions match the corresponding W replay inputs byte for byte.

That follows from [w4b2q.py:73](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2q.py:73), [w4b2q.py:95](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2q.py:95), and [w4b2q.py:100](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2q.py:100). Implementers must unpack `replay_db`’s `(database, changes)` return value.

Exact end-pressure array identity is a reasonable requirement on this machine with the same executable and effective execution environment. The bounded launcher uses one rank and sets `OMP_NUM_THREADS=1` at [w4b2k.py:420](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2k.py:420). The current executable hash matches the W archive’s recorded hash. Earlier exact native replay identities provide supporting evidence.

This is an empirical reproducibility requirement, not a universal guarantee. A failure should stop attribution and trigger diagnosis, not an automatic relaxation of “exact.”

Native controls alone cannot catch an error confined to crossed-cell staging. The per-cell input hashes are therefore essential. They should also be tied to what the executable actually consumed.

**Amendment:** Register, for every cell:

1. A prelaunch manifest containing the deck, exactly eight named PFB inputs and their required `.dist` companions.
2. Hash checks against independently selected S, F and fixed-input references.
3. Exact equality of `press.00000` with the selected S array.
4. Correct shape and finite values for initial/final arrays and all 19 row quantities.
5. Reconciliation of the dumped applied source with the staged F field and reconstructed step durations.

Clarify that “no other file is staged” concerns the **input manifest before launch**, and permits the deck and specified `.dist` files.

## 5. The inherited W loop and identity path cannot be used literally

**Priority: high.**

The reusable low-level routines are suitable. Several W-specific assumptions are not.

- `stage_replay` copies every input from one directory. It cannot directly construct independently selected S and F inputs.
- `w_set` stages from one twin and chooses identity behavior through `step_div`.
- `_w_meter` enables archive identities whenever `s_ == 1`; that is wrong for crossed I32 cells at C32. It also removes the step-table rows from its returned record.
- `_meter_chunk` computes `tables_equal` against `src_dir` **even when `gates=False` and `booked=False`**.
- With `gates=True`, `_meter_chunk` reads reference dump `00001` as the archived endpoint. That is appropriate for the original coupled archive, but wrong for a W replay with per-step dumps: its endpoint is dump `N`, not dump 1.

See [w4b2m.py:147](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2m.py:147), [w4b2m.py:159](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2m.py:159), and [w4b2k.py:450](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2k.py:450).

The unconditional table comparison is already demonstrably unsuitable as a general validity gate: three of the four valid W controls have `tables_equal=False` against their original coupled twin because their step scaling changed.

The meter itself reads the source from the **staged replay directory**, which is correct: [w4b2q.py:404](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2q.py:404). Its closure and norm calculations do not require the original ledger when identity gates are disabled.

**Amendment:** Specify the adapter contract:

- Construct crossed inputs explicitly; reuse `replay_db` and `write_db`.
- Call `_meter_chunk` with `gates=True` only for C32/S32F32I32 against the original H32′ archive. The proposed restriction of M-I1/M-I2 to that cell is appropriate.
- Use `gates=False, booked=False` elsewhere.
- Treat the inherited original-twin `tables_equal` field as descriptive only.
- Implement four separate W-corner identities using each reference replay’s final dump index and its own step table.
- Preserve the step table and meter arrays needed by the new reporting.

Do not modify shared helpers merely to hide these distinctions.

## 6. The contrasts are correct; the state labels are stronger than their mathematics

**Priority: high.**

The seven contrasts at [prereg:138](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-04-W4b-2x-crossed-chunk73-prereg.md:138) are correctly normalized as conventional factorial effects: each main effect is the difference of the two level means. With this convention,

\[
G=E_S+E_F+E_I+E_{SFI}.
\]

The two-way interactions cancel between the all-plus and all-minus corners. The `1e-12 L` arithmetic check is reasonable. At nonzero G, at most one factor can meet the leadership rule.

The interpretation needs more care:

- **A large two-way interaction can trigger “interacting” while contributing nothing to G.** That identifies interaction in the response surface, not an interaction contribution to the diagonal gap.
- **Signed shares can be negative or exceed 100%.** For example, \(E_I=1.3G\), \(E_S=E_F=-0.15G\), with zero interactions, satisfies seed-led. The smaller effects oppose the leader.
- **A leader need not have the same conditional effect everywhere.** In a synthetic review diagnostic with \(G=3\), \(E_I=2\), \(E_S=E_F=E_{SI}=E_{FI}=1\), \(E_{SFI}=-1\), and \(E_{SF}=0\), the registered rule reads seed-led at its inclusive boundaries. Yet changing I at S16F16 has effect **−1**, opposite G.
- **No diagonal gap does not mean no sensitivity.** A pure two-way interaction can give \(G=0\) while producing large differences among crossed cells.
- “Shared” is a residual screen category. It can include cancellation and opposing effects; it does not necessarily describe several cooperative contributions.

The `1e-6 L` floor has no registered accuracy justification. It is acceptable as a chosen numerical screen, but not as a bound on physically negligible response.

For this particular experiment, “no gap” is also effectively unreachable after the identities pass: those identities fix G near **0.0372814374 L** and **0.0120865599 L**, with pond tolerances far below `1e-6 L`.

**Amendment:** Retain the formulas and thresholds, but:

- Define “X-led” as **average main-effect leadership under this screen**.
- Report the four conditional effects of each factor, including sign reversals. These are not order-dependent path decompositions.
- Present the four signed terms that sum to G separately from the two-way interactions.
- Call the floor state “no diagonal gap”; never translate it into “nothing happened.”
- Specify exact boundary handling, using unrounded values, and test values immediately on either side.

## 7. End sump pond is a defensible primary response, but insufficient for the proposed mechanism

**Priority: medium.**

The endpoint sum directly matches the observed W gap. Keeping it as the sole registered primary response is defensible.

It does not establish that a factor governs the entire drain-down, every row, or subsequent trench delivery. The endpoint reduction sums positive top pressures over R; see [w4b2q.py:971](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2q.py:971). Different row distributions or trajectories can produce the same sum.

The proposed drain-down and rowwise reporting at [prereg:162](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-04-W4b-2x-crossed-chunk73-prereg.md:162) is therefore necessary context. It should be used to qualify interpretation, without retrospectively replacing the primary response.

**Amendment:**

- Define common times as **elapsed time from this replay’s zero**, with absolute coupled time reported separately.
- Include frame zero; interpolate each cell’s pond onto common times before computing contrasts.
- Require strictly ordered, complete accepted times and bracketed interpolation; never extrapolate missing trajectory endpoints.
- Report rowwise endpoint contrasts and trajectory sign changes or reversals.
- Keep the primary state explicitly attached to **the total sump pond at elapsed 0.004066 d**.

C64 remains useful as a second local resolution experiment. Its ratios describe the combined cap/seed scaling used here, not cap-only sensitivity or convergence. Define signed effect ratios separately from P8’s magnitude ratio, and return unread/undefined for zero or predeclared near-zero denominators. A ratio near zero should not be advertised as improvement if it results from cancellation or a sign change.

## 8. Completeness needs an explicit, fail-closed contract

**Priority: high.**

The proposed norm gate is appropriate. It checks mapped solver histories, the printed tolerance, reconstructed clocks, coverage, finiteness, L2 reconstruction and the stopping max norm—not merely return code or printed L2. See [w4b2k.py:304](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2k.py:304).

The registration’s completeness text at [prereg:129](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-04-W4b-2x-crossed-chunk73-prereg.md:129) is nevertheless too compressed for the planned reader:

- Eight records must mean **the eight distinct expected factor tuples**, not a count or a dictionary that silently overwrites duplicates.
- A finite endpoint total does not prove correct row coverage.
- Return code zero does not by itself prove final accepted-time or final-dump coverage.
- A meter exception must not leave a record looking complete because the child completed.
- Deadline expiry is not explicitly included in §3.2.
- Checking the clock after a meter does not impose a hard bound on a meter that hangs.

The existing norm gate permits mapped failed attempts followed by valid accepted steps. That is defensible for this sensitivity experiment, but those failures and their changed clocks must remain visible.

**Amendment:** Define completeness from explicit predicates for cell identity, manifest/deck gates, successful uncapped completion, reconstructed stop-time coverage, required dump coverage, successful meter, passing norm gate, complete finite row outputs, and deadline status. Missing evidence must produce incomplete with a reason.

Specify whether the 10-minute limit is a hard bound on the entire stage or a launch deadline with checks between operations. If it is a hard stage cap, meters need the remaining-time bound too. Preserve a completed C32 result if later C64 work exhausts the deadline; mark the affected cap incomplete.

A new coupled acceptance suite is unnecessary. The existing meter and norms establish numerical consistency of these prescribed-input solves, not coupled admissibility or solution accuracy.

## 9. P1–P8 are falsifiable, but their scoring and rationale need tightening

**Priority: medium.**

The predictions have measurable targets. Their confidence labels are not presented as calibrated probabilities, which is appropriate.

P3–P8 remain genuine prospective claims about unobserved crossed cells. The known diagonal ponds constrain G but do not determine the seven effects. I found no evidence of crossed results being read in advance: the proposed driver, tests and W4b-2x archive do not exist in the inspected workspace.

However:

- P2 is a reproducibility prediction for already-observed controls, not new scientific confirmation.
- The shrinking diagonal gap does not specifically support seed attribution; it combines S, F, I and their interactions.
- Small initial pond/storage differences in R do not bound the endpoint S effect. The nearby subsurface pressure differences and the full field remain relevant.
- Small source-volume differences make a small F effect plausible, but do not mathematically bound nonlinear redistribution.
- P8’s rationale substitutes a known **G ratio** for an unknown **I-effect ratio**. That is a hypothesis about attribution, not supporting identification.
- P4’s interval overlaps values that would miss P3’s leadership threshold. That is acceptable; the scores should remain separate.

See [prereg:177](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-04-W4b-2x-crossed-chunk73-prereg.md:177).

**Amendment:** Register clause eligibility explicitly:

- P1 uses the first post-build B record, distinct from intentional failing tests before implementation.
- P2 has separate control/check clauses.
- P3/P7 require complete respective caps.
- P4–P6 require valid effects; P5 has two clauses and P6 four interaction clauses.
- P8 requires both valid effects and a defined denominator.
- Missing or invalid numerical evidence is unread, not a miss or zero.
- An observed clause failure remains a miss even when another clause is unread.

Keep the predictions if desired, but identify their numerical rationale as heuristic rather than an effect bound.

## 10. The decisions table overclaims the seed result and misdirects the forcing result

**Priority: high.**

The seed-led row at [prereg:204](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-04-W4b-2x-crossed-chunk73-prereg.md:204) repeats the causal leap that the landed W4b-2m review required withdrawing.

A seed-led result would show that the selected I intervention has a dominant average effect on the **frozen chunk-73 endpoint gap at equal cap**. It would not establish that the 0.292 d host′ exceedance “carries a startup effect of the chunk schedule.”

The replays do not recompute exchange, chunk 74’s dry-out response, delivery to the network, or the later trench state. The existence of a plausible route from pond remainder to later response does not validate that route for the crossed intervention.

The other rows also need narrower wording:

| Reading | Supported conclusion and next step |
|---|---|
| **Seed-led** | The scaled-seed factor leads under the endpoint screen. Inspect conditional effects and trajectories; then register a seed-rule comparison if changing M41′ is the objective. Alternatively register unchanged-rule K′ with its actual seed and clock reported, without a scored 0.292 d expectation derived from this test alone. |
| **Start-led** | The selected full initial pressure field leads under the screen. This does not identify which prior process created that state or exclude local seed sensitivity. K′ can test the joint coupled refinement; a spatial/state-localization probe is a separate option. |
| **Forcing-led** | The whole archived source field leads. First distinguish surface pond removal from subsurface exchange before assigning the follow-up to network or radial exchange. |
| **Interacting/shared** | No factor meets the registered average-leadership screen, or a response-surface interaction exceeds its threshold. Examine conditional effects and cancellation before choosing a follow-up. This is not proof that no single mechanism matters. |
| **No diagonal gap** | A generic reader state, effectively excluded here by successful native identities. Investigate provenance if encountered. |
| **Incomplete** | No factorial attribution. Resolve the specific validity failure; retain readable diagnostic evidence separately. |

**Amendment:** Replace §5 with conclusions of this scope. Preserve the order **amended local test → archive reading → separately registered next experiment/K′**. Do not silently change M41′ before a K′ intended to confirm the existing candidate. Retain the parent record’s requirement to address tolerance at the finest setting before using K′ as a qualified configuration; see [W4b-2m record:336](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/validation/sanity/W4b-2m_candidate_tolerance__2026-11-03.md:336).

## 11. U1–U9 cover the main components but omit consequential failure cases

**Priority: high.**

The test outline at [prereg:99](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/docs/plans/2026-11-04-W4b-2x-crossed-chunk73-prereg.md:99) is a good starting point. It needs tests of the contracts above, not just agreement between code and its own expected-value helper.

**Amendment:** Add these cases to U1–U9 before implementation:

- **Construction:** independently specified expected seeds/caps; all 16 unique cells; missing, duplicate, mislabelled and extra cells; wrong `.dist`; unexpected filename dependency; crossed-only S/F swap; refusal to launch after a failed input gate.
- **Identity adapters:** W reference endpoint selected by final dump index, not `00001`; independent expected corner mapping; full M-I1/M-I2 failure cases; failure to reproduce one control makes its cap incomplete.
- **Meter integration:** crossed I32/C32 does not inherit `s==1` identities; expected original-twin table inequality does not fail a crossed cell; source is read from the staged directory; original ledger rows are not used to validate changed cells.
- **Completeness:** zero return code with missing stop coverage; missing initial/final/intermediate dumps; wrong row shape; null/NaN/infinite quantities; failed history mapping, clock or norm reconstruction; meter exception after a successful child.
- **Factorial reading:** nonzero two-way interactions cancelling from G; negative G; opposing main effects; tiny/zero G with large effects; conditional sign reversal despite a leading average; exact thresholds and adjacent floats.
- **Reporting/scoring:** elapsed-time alignment; missing interpolation brackets; exact endpoint handling; zero/near-zero ratio denominator; sign reversal across caps; partial prediction evidence and persistent misses.
- **Conduct/deadline:** power checked for each actual replay launch; effective child environment recorded; staging, meter and exception time consume the same deadline; later C64 expiry does not erase valid C32 evidence.

The process-group test should demonstrate termination of a descendant, not merely termination of the shell parent.

## 12. Costs and conduct are proportionate, with provenance and deadline details to close

**Priority: medium.**

The runtime estimate is plausible against the archived 1–2 s children. Sixteen replays plus meters remain a small diagnostic. Per-step dumps also have a modest but nonzero storage cost: a review diagnostic found approximately 21 MB for W16/s2 and 41 MB for W32/s2, suggesting roughly half a gigabyte for the proposed matrix.

Fresh directories, immutable JSON records, no pushes and explicit battery deviations are appropriate.

Two inherited details need attention:

1. W’s existing stage checks power once around the set, whereas this registration says before and after **every launch**.
2. The provenance helper records the parent environment. W’s archived thread variables are null even though the replay launcher forces `OMP_NUM_THREADS=1`. Also, the provenance helper can miss the executable hash when `PARFLOW_DIR` is unset, although the launcher resolves a default installation.

See [w4b2m.py:592](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2m.py:592), [w4b2h.py:442](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2h.py:442), and [w4b2k.py:420](/Users/arik/github/PIDS/technologies/infiltration-runoff-model/parflow/cases/w4b2k.py:420).

**Amendment:** Record the resolved command, executable path/hash, effective child thread environment, factor-to-file manifest, reference hashes, build revision and power state per replay. Bind B to the code revision subsequently launched. Save partial failure/deadline evidence without overwriting earlier records, and distinguish calendar timestamps from monotonic durations. Resolve the hard-versus-soft meter deadline before claiming a hard 10-minute stage cap.

## Verification performed

Read-only inspection covered:

- The W4b-2x registration at `6f1ded3`, W4b-2m registration, landed critical review, and integrated record.
- The specified replay construction, serialization, staging, launcher, meter, identity, norm and review-reader functions.
- M41′’s carry, clamping and rounding path; coupled source construction; local ParFlow initialization, growth selection, failed-step reduction and stop truncation.
- Both twins’ chunk-73 databases, eight input PFBs and `.dist` companions, chunk-72 logs, and relevant `coupled.npz` ledger entries.
- `W4b2m_W.json`, `W4b2m_review.json`, and the four relevant W replay archives.

Short **review diagnostics** used the repository’s `.venv/bin/python -B`, with import paths supplied for `network/` and `parflow/cases/`. They checked hashes, in-memory deck serialization, pressure/source differences, starting storage and pond, source decomposition, seed/cap arithmetic, dump coverage, archived clocks, endpoint meters, norm gates, and synthetic factorial counterexamples. M-I1 and M-I2 were recomputed successfully for archived W32/s1 against H32′.

No file was modified, created or deleted. No commit, test suite, ParFlow executable, replay, coupled run or write-producing review stage was launched.