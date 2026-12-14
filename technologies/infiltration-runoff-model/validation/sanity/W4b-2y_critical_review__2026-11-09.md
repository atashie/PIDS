# W4b-2y critical review — seed-rule results and the next coupled registration

**Date:** 2026-11-09

**Reviewed HEAD:** `1032812d86084fe1a23e224bdc50ce180e07b546`

**Sources:** [landed record](W4b-2y_seed_rule__2026-11-09.md), [preregistration, including §12-1 and governing §13](../../docs/plans/2026-11-06-W4b-2y-seed-rule-prereg.md), [driver](../../parflow/cases/w4b2y.py), tests, and the W4b-2y/W4b-2k/W4b-2x archives.

The requested critical-review path did not exist; this document reviews the landed package and its proposed follow-through. Additional calculations below are review diagnostics, not new registered experiment outcomes.

## Recommendation

**Accept the registered local result. Revise the rationale for the next experiment and fix the reader gaps before reusing them.** I support one bounded K′ confirmation with M41′ unchanged as the next registration. Its justification is the opportunity to finish testing the existing candidate while preserving H32′ as the comparator. The evidence does not establish that R0 is numerically preferable to R3.

The registered state remains **“change the rule,” R3, reason “R0 not admissible.”** Choosing unchanged-R0 K′ is an explicitly permitted alternative under §13-9, not a reinterpretation of that state. R3 remains the eligible alternative if the work needs a changed startup rule.

No additional seed sweep or finer frozen reference is necessary before that bounded confirmation. Neither this package nor a future adjacent-level pass would establish an error bound or physical validity.

## 1. The landed result reproduces, with appropriately local scope

I found no numerical discrepancy that overturns the reported decision:

- All **104 distinct registered cells** satisfy the recorded completeness predicates. Their staged decks and input hashes agree with the construction.
- The committed clock reconstructs all **10,316 accepted replay steps**, with no failed solves. Recomputing stage A reproduces its gates and rule chains, including R0’s conditional /128 stall at chunk 63 and R4’s at chunk 0.
- Endpoint sump pond and regional water recomputed from all 104 pressure/saturation pairs agree with the recorded responses within **7.11e-15 L**.
- The four controls’ endpoint pressures equal their booked counterparts exactly. The four within-package plateau-equivalence pairs also reproduce exactly.
- All **204 archived far-pressure comparisons** reproduce with zero difference. A-III’s reader and sump-storage identities reproduce.
- The prediction scorer reproduces **P1–P11 hit** on the actual valid archive.

R0 passes the offset/Φ screen; R1 and R2 fail; R3 passes and is admissible. The cap-start pair’s equivalence is demonstrated, not merely assumed. Distinguishing numerical replay validity from coupled acceptance, keeping chunk 74 descriptive, and explicitly declining a K′ endpoint prediction are all correct.

Retain the conditional language around the arithmetic stall: the /128 coupled run was not performed, and the modeled chain assumes the specified schedule and absence of failed solves. Likewise, R3’s completion in stage A does not certify a future nonlinear coupled run.

## 2. Smaller Φ is not evidence that R0 is the better rule

**Priority: high — revise the next-step rationale.**

The [record’s §5](W4b-2y_seed_rule__2026-11-09.md#5-what-it-feeds-prereg-13-9-row-change-the-rule-r0-not-admissible-only-ariks-call) gives R0’s smaller Φ as a reason to prefer it and says R3 “gains only the /128 admissibility.” That overlooks two observed or structural differences:

1. R3 has smaller absolute offsets from the base-unit response at **both** screen caps, including roughly half R0’s offset at /64.
2. R3 defines startup from the current cap rather than the previous chunk’s printed terminal remainder. This removes that particular cross-chunk dependence, although rounding, retries and nonlinear failures can still affect its clock.

For H32′’s frozen inputs, the archived numbers give:

| Quantity, L | R0 | R3 | Base-unit pair |
|---|---:|---:|---:|
| Absolute offset at /32 | 0.0114093 | 0.0108703 | 0 |
| Absolute offset at /64 | 0.0071576 | 0.0036374 | 0 |
| Φ | 0.0042517 | 0.0072329 | 0 |
| /32 → /64 change | 0.0124524 | 0.0154335 | 0.0082007 |
| /64 distance below the /512 base-unit reference | 0.0314656 | 0.0279454 | 0.0243080 |

These reference distances are finite comparisons, not errors against an exact solution. Nevertheless, they demonstrate why minimizing an adjacent-level change can favor an offset that persists across both levels. R0’s smaller Φ coexists with its larger /64 reference distance.

R3’s modeled booked-step overhead is approximately **8.7% at /32 and 5.1% at /64** relative to R0. Those are step-count proxies, not runtime estimates. The substantial immediate cost of switching is the need for a new /32 coupled comparator as well as /64, because R3 changes the candidate.

**Action:** Retain the option-2 recommendation on cost and continuity grounds. Replace “gains only” with a balanced account of R3’s smaller local offsets, independence from the previous remainder, modeled /128 completion, and additional coupled work. Do not claim either rule is globally more accurate.

Two smaller wording corrections belong with this change:

- “R0 has the smallest Φ of the passing rules” is literally false: R4 passes the offset screen with Φ = 0, though it is inadmissible. Say **“R0 has smaller Φ than R3.”**
- A carry floor is an untested candidate. Specify and audit its value before claiming it removes the chain stall; avoiding this base-unit trap does not prove freedom from other dump-alignment failures.

## 3. The remaining cap response must constrain what a successful K′ can mean

**Priority: high — make the qualification claim explicit before running.**

The record correctly says the base-unit sequence is not shown converged. That qualification needs to carry into the next decision, rather than remain a caveat beside a pass.

The /32 → /64 base-unit increment is **0.0082007 L**, but the subsequent /64 → /512 rise is **0.0243080 L**, almost three times as large. The next increment initially grows, from 0.00820 to 0.01049 L. At R0’s /64 seed, the distance to the finite /512 reference is **0.0314656 L**, versus the observed R0 halving increment of **0.0124524 L**.

Thus even these frozen solves show why an adjacent-level screen is a finite sensitivity test, not a remaining-error estimate. The reference’s `u = 0.0053548 L` passes its registered readability threshold; it supplies neither an uncertainty interval nor a demonstrated asymptotic convergence rate.

This does **not** warrant retroactively failing the local screen. θ was registered as a chosen startup screen, derived using a conditional pond-to-observable relationship. Neither θ nor the frozen pond changes can be transferred directly into a bound on all coupled observables.

**Action:** Define success as the existing finite comparison at its registered budgets, together with acceptance and tolerance qualification. Preserve the fine-cap sequence in the next registration’s motivation. Do not use the small local Δ, the readable reference, or the earlier `0.062 b` projection to promise a K′ pass or to certify absolute accuracy.

## 4. Two reader paths can promote unavailable evidence; this landing is unaffected

**Priority: medium — fix and test before reuse.**

### 4.1 An unread premise can currently count as established

[`premise`](../../parflow/cases/w4b2y.py#L805) only rejects explicit clock differences and explicit `False` equivalences. In an in-memory review diagnostic:

```python
premise({"required": {"state": "unread"}}, {"required": None})
# holds == True; chain_conditional == False
```

This is reachable from EX: an exception reading a complete cell’s deck makes its clock `unread`; an unavailable endpoint makes an equivalence `None`. Those conditions are then omitted from the failures that control the scientific state. Cached cell-completeness flags do not establish the missing premise.

**Fix:** Track established, contradicted and unavailable premise evidence separately. Require affirmative evidence for the required decision/control clocks and equivalence comparisons. Missing evidence on a genuinely optional, unfinished descriptive cell can remain local; enumerate that dependency explicitly rather than applying “nothing contradicted” to the whole package. Retain the registered failed-solve qualification separately.

Add EX-level tests where a required deck cannot be read and where an equivalence endpoint is unavailable. The dependent scientific state must become incomplete while valid raw quantities remain reported.

### 4.2 Prediction eligibility does not propagate failed identity controls

[`score_predictions`](../../parflow/cases/w4b2y.py#L937) reads P5–P7 and P9–P11 directly from `derived`, without checking the validity dependencies promised by §13-10.

Starting with a copy of the real EX record, I made I74-16’s endpoint identity explicitly fail and recomputed the overall reading as incomplete. The scorer gave **P3 miss and P8 unread, but P5–P7 and P9–P11 still hit**. This contradicts the registration’s instruction that invalid controls make dependent clauses unread.

**Fix:** Give prediction clauses explicit evidence dependencies. Preserve readable clock/identity findings and valid misses; make scientific clauses unread when a required control is invalid. Add an integration test starting from a populated EX record, failing a control, and checking the dependent scores. Testing a manually emptied `derived` value does not exercise this propagation.

Every required clock and equivalence is readable in the real archive, and all actual controls pass. These defects do not change this package’s state or P1–P11 scores.

## 5. Stage A’s archive binding is recorded more strongly than it is enforced

**Priority: medium — strengthen the prelaunch check.**

Stage A records 324 archive-input hashes. I checked all 324 against the present files; **none has changed**. B, A and X also have matching recorded code provenance. There is no observed provenance discrepancy in this landing.

However, [`_bound`](../../parflow/cases/w4b2y.py#L1080) compares HEAD and run-path status, while [`stage_X`](../../parflow/cases/w4b2y.py#L1226) reconstructs source references from the then-current archive. It does not verify those files against `A["inputs"]`. An altered ledger/deck/log between A and X could therefore leave X using a stale chain audit despite unchanged repository status. The driver hash is recorded but is not compared by `_bound` either.

**Action:** Before launch, verify the archived inputs that underpin A against A’s recorded hashes and compare the recorded driver identity. Keep the cell-level source/input checks. Test a changed archive file with unchanged HEAD/status and require refusal. This is a small enforcement fix, not a reason to rerun the valid 104 cells.

## 6. A practical next registration

I recommend the following bounded sequence:

1. **Integrate the interpretation corrections and reader fixes.** Preserve the original JSONs, registered state and predictions. Put any corrected reader output in a separate review record; explain why the valid landing’s outcomes remain unchanged.
2. **Register unchanged-M41′ K′ explicitly under §13-9’s alternative.** Preserve the inherited definition: **radial 1/256, host cap rnd(ΔK/64), network 80, tolerance factor ×0.001**, against H32′ at **1/128, /32, 40, ×0.001**. This is a **joint refinement**, not a host-cap-only test. State the run/meter deadlines and prohibit silent startup-rule or tolerance substitutions.
3. **Audit the actual clock over every chunk.** Archive the carry, written seed, cap, first step, terminal remainder, retries, failed solves and rung. Compare with stage A’s /64 prediction, including seeds 16 and 38 at chunks 73 and 74. A departure defeats the conditional clock prediction; assess numerical acceptance independently under the preregistered rules.
4. **Apply the complete existing acceptance and comparison contract.** Require D, V, A1–A10 in their established roles, A6 at every endpoint, M40, strict M43, full meters and reconstructed norms. Use all **1,640 frozen keys**, unchanged budgets and the three comparison states. Report signed differences, the existing exception sets and the 0.292 d window. The historical 37 host′ exceedances remain historical exceedances.
5. **Predeclare the branches.** A readable comparison pass supports the joint finite-sensitivity claim; complete the finest-setting tolerance check before qualification. An exceedance retains the unresolved qualification and identifies the responsible observables; it does not automatically prove startup is responsible. An incomplete run supports no comparison pass. Neither outcome authorizes an unchanged-R0 /128 run or an unregistered carry-floor repair.

If further refinement or a durable alternative startup is needed, register R3’s own coupled /32 and /64 pair, specifying all radial/network/tolerance controls. Do not reuse R0’s H32′ as R3’s /32 convergence member. R3 has earned eligibility for that experiment, not a guarantee that it will cure every coupled discrepancy.

The next useful information is the coupled response and its tolerance sensitivity. Another seed-only sweep would need a specific unresolved decision that these results cannot already answer.

## Verification and limits

- Reviewed the amended registration, landed record, prior prereg review, relevant parent follow-through, driver and tests at the HEAD above.
- Recomputed stage A, all cell clocks and endpoint responses, input/deck checks, control endpoints, within-package equivalences and far-pressure comparisons as detailed above. Inspected the archived per-step norm results: all pass; the largest recorded max-norm/tolerance ratio is **0.9999413**. I did not independently re-meter all 10,316 steps.
- Ran `network/tests/test_w4b2y.py`: **32 passed; one process-cleanup check initially failed because the sandbox denied `ps`**. That test passed when rerun with the required permission. All **33 tests therefore passed**, across the two invocations. The archived six-file B result is 126 passed; I did not rerun that entire parent suite.
- Exercised the missing-premise and invalid-control scoring cases in memory. No experiment archive was altered and no ParFlow solve or coupled run was launched. This review document is the only repository addition from this review; no code changes, commits or pushes were made.
