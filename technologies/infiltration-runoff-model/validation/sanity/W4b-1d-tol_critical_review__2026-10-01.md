# Critical review: W4b-1d-tol

Date: 2026-10-01. Reviewed registration `01e4331`, build `ba5125a`, landing `7a3f883`,
the record `W4b-1d-tol_host_tolerance_diagnostic__2026-10-01.md`, and the native archive
`/Users/arik/parflow-runs/w4b1dt/`, against the original W4b-1d-diag checkpoints and outputs.

**Disposition: accept the diagnostic evidence, with corrections to the interpretation and evaluator.**
The amended B0 and B1 readings reproduce, P-1 holds, and the registered decision is correctly
**“no reading.”** The baseline construction is unusually well supported: I independently compared
the raw initial and final fields of all 21 baseline interface evaluations with X0 and found exact
equality. The experiment distinguishes an inexpensive local improvement at rain-off from a difficult,
sensitive first-wetting regime. It does not exclude host error at row 21, establish a generally
better solver configuration, or validate the coupled model.

I recommend correcting the record/evaluator from the existing archive, then proceeding to the
bounded W4b-1e capture-timing experiment. Another full clay ladder or a broad solver-configuration
search need not precede that experiment. Preserve the current algorithm as its reference.

**1. High priority — “the tolerance is excluded as row 21's cause” is not established. The row-17
remedy conclusion also contradicts part of the observed evidence.**

Record §§0, 3, 5 and 6 repeatedly turn a failed intervention into a causal exclusion. What row 21
shows is that the tested tighter tolerances, with the existing adaptive native stepping, retry
ladder, relaxation and eight-iterate limit, do not produce interface convergence. A more accurate
host response could still contribute to the problem without being sufficient to cure it. The
tightened solves themselves are sensitive, sometimes take different retry paths, and eventually
fail. They do not supply an accurate reference with which to exclude host error.

Use: **“Tightening alone did not resolve row 21 within the registered interface budget; the
mechanism remains unresolved.”** Retain the failed P-2 prediction and “no reading”; do not promote
that failure to an exclusion of the host or to a diagnosis of the radial sub-model or relaxation.

Row 254 provides much stronger *local intervention evidence*: both perturbations change from
flagged to converged at factor 0.1, remain converged at 0.01 and 0.001, stay on rung 0, and have
similar tightened histories. It supports a separately registered tolerance candidate for this
regime. It does not prove that an exact fixed point has been reached, identify a unique error
mechanism, or establish the effect on the full recession.

At row 17, “as a remedy, contradicted” and the blanket “gets WORSE” are too strong:

- At factor 1, one of the two runs converges; at each tighter factor, **both runs converge**.
- The H2 spread is 1.0252 mm at factor 1, versus 0.1886, 0.4033 and 0.0993 mm at the tighter factors.
  Divergence occurs earlier, but those sampled magnitudes are smaller.
- The registered H2 prediction still fails because it requires a tenfold reduction at **both**
  0.01 and 0.001. The 0.01 result fails that clause; the 0.001 result meets it.
- H2 compares the first divergent iterate, which is iterate 4 at baseline and iterate 0 when
  tightened. This is the registered metric, but it is not a matched-state error estimate across
  tolerances. One perturbation pair per factor does not define a noise distribution or a bound.

The defensible row-17 conclusion is improved convergence in these sampled pairs, substantial cost,
and unresolved sensitivity—not a generally established remedy or its refutation.

**2. High priority for interpretation — H2 measures sensitivity of the complete host driver;
“IDENTICAL inputs” is not literal, and the largest spread includes a dump-retry change.**

The interface `Psi_in` and `V_mid_in` can be bit-identical at iterate 0 while the complete native
inputs differ. Changing `dt` changes rate calculations and the source PFB at roundoff scale.
I compared the raw restart pressure, source fields, pfidbs and final fields at the first divergent
iterate. The initial pressure fields agree exactly. The source fields do not:

| Pair | Interface iterate | Maximum source-field difference, in the stored field's units | Maximum far-pressure difference |
|---|---:|---:|---:|
| row 17, factor 1 | 4 | 7.11e-14 | 1.0252 mm |
| row 17, factor 0.1 | 0 | 7.11e-14 | 0.1886 mm |
| row 21, factor 0.1 | 0 | 1.99e-13 | 42.8036 mm |

These are real and practically relevant sensitivities. They demonstrate neither nondeterminism
under identical native inputs nor a pressure-error estimate for the nonlinear solver alone.
Indeed, all six repeated Y0 runs reproduce their first executions exactly in the iterate records
and all 41 common numeric output arrays.

The row-21 factor-0.1 pair is particularly informative. Both begin with the same configured native
step and fail rung 0. The `dt` run retains `c0020a1`, initial step 3.6e-5 d. The `dtp` run's corresponding
`c0020a1` dumps at **0.0007850036 d**, before the required 0.000786 d endpoint. The dump check correctly
rejects it; `c0020a1d1`, with initial step **2.9e-5 d**, becomes the retained run. Their subsequent
native step sequences differ. The full pressure fields differ by as much as **75.677 mm**, of which
42.804 mm appears in the sampled far pressures.

Thus a tiny input perturbation can select a different native integration/retry path and produce
a large local pressure difference. The dump safeguard should remain; accepting the early dump
would restore a known accounting defect. But the observed spread combines nonlinear stopping,
adaptive temporal integration and retry selection. The experiment legitimately measures the
effect of changing the tolerance *setting through that driver*; it does not isolate algebraic
solver error from time-discretization effects.

Correct the wording to “identical initial interface vectors, with roundoff-scale source differences
and potentially different native step/retry paths.” For a future causal solver diagnostic, freeze
the complete forcing and restart fields and control or match the native time schedule; separately
measure time refinement. Do not infer that an arbitrary Jacobian/preconditioner change is the
next remedy from these data alone.

**3. Medium priority — H1's native-work totals omit failed ladder and dump-retry runs.**

`parflow/cases/w4b1dt_diag.py:357` builds `natives` only from the one successful host run named in
each interface record. Summing that dictionary at line 367 omits earlier native runs discarded
inside the same host call. In contrast, the infeasible-replay branch sums all directory logs.
The resulting “native totals” do not have a consistent scope across feasible and infeasible cases.

Reading every native log in each final replay directory gives:

| Replay (`dt`) | Native steps: reported → all runs | Newton iterations: reported → all runs | Step-length stops: reported → all runs | Failures: reported → all runs |
|---|---:|---:|---:|---:|
| row 17, factor 0.01 | 207 → **233** | 7,603 → **8,448** | 46 → **57** | 56 → **69** |
| row 17, factor 0.001 | 592 → **943** | 13,427 → **24,448** | 131 → **227** | 166 → **305** |
| row 21, factor 0.1 | 128 → **140** | 4,660 → **5,127** | 32 → **41** | 32 → **41** |
| row 21, factor 0.01 | 160 → **229** | 6,069 → **9,506** | 43 → **101** | 43 → **101** |

The wall times already include retries, so this does not undo the cost conclusion. It strengthens
the evidence for substantial work at first wetting. Correct the evaluator and tables without new
ParFlow runs. Keep successful-run statistics separately if useful, with explicit labels.

Also distinguish expensive from infeasible. Every row-17 replay completes, including factors 0.01
and 0.001. Row 21 completes at 0.01; only its two 0.001 replays fail to complete. The broad registered
P-1 signature includes retry stress and is correctly held, but “cannot be tightened by 100–1000×
at first wetting” overstates that result. There was no registered wall-time rejection threshold.
At row 254 the wall increment is small, not zero: Newton work rises from 86 to 144/180/226 iterations.

**4. Medium priority — B1's current implementation does not prove all of its stated coverage.**

`pf_logs.kinsol_native` at `parflow/cases/pf_logs.py:184` stores the **set of distinct** `fnormtol`
values. `b1_clauses` at `w4b1dt_diag.py:174` counts those values as `steps_checked`. The record's
“5, 8, … steps checked” are effectively run/tolerance counts here, not native-step counts. For
example, row 17 factor 1 `dt` has five host runs and **28 native steps**.

The gate also permits missing coverage: I reproduced a PASS with empty pfidb lists, and a PASS
with one native record's tolerance list empty when another record supplies a valid value. B0
similarly permits absent native tables on both sides, intentionally useful for its mock tests
but unsuitable as a native gate without an additional completeness requirement. The B1 evaluator
pairs the successful runs' pfidbs; failed rung files and extra unpaired iterates do not all receive
that comparison. Allowed rung keys are exempted rather than validated against their expected values.

For **this archive**, direct inspection found **3,276 parsed native steps across 225 native logs**,
with no missing step tolerance and every value equal to the factor times the corresponding rung's
tolerance. Thus this review does not overturn the tolerance-write result or the amended gate call.
The issue is that the gate is weaker than its description and can silently accept incomplete inputs.

Require the expected native files and per-step tolerance fields; count real steps; validate each
run's pfidb against its own declared rung/dump configuration. Keep mock-mode exceptions explicit.
Add small missing-evidence and failed-rung tests when fixing the evaluator. No native rerun is
needed to re-read the existing evidence.

**5. Medium priority for the next experiment — distinguish delivered pending from new capture.**

Record §3 says “the capture (the delivered pending) is the input and does not move.” The H1 table
actually uses `capture_m3 = ledger['pending']`, the **new end-of-chunk pending**, while the fixed
input is `delivered_m3 = network_inflow[1]` (`w4b1dt_diag.py:362`). They are different:

| Baseline row | Delivered to network | Newly captured / pending at end |
|---|---:|---:|
| 17 | 11.933928 L | 11.932547 L |
| 21 | 2.939507 L | 2.914035 L |
| 254 | 1.994282 L | 1.489031 L |

At row 254 factor 0.1, delivered input stays fixed, but new capture decreases **0.105588 mL**,
return increases **1.146077 mL**, and spill increases **0.105588 mL**. Exchange changes −3.255529 mL,
runoff −2.856477 mL and network end storage +2.109452 mL. These remain small changes; they are not
all zero. The source and storage books agree with the raw fields.

Fix the description and show delivered input, new capture, return/spill and terminal pending as
distinct quantities. That distinction is essential to W4b-1e's timing question. The small local
volume sensitivity is encouraging, but neither it nor successful bookkeeping bounds accumulated
error over a storm/recession or validates the pressure-sensitive exchange.

**Registration and provenance.**

The record preserves the first B0 FAIL, the failed X4 consistency expectation, both infeasible
replays and the nondiscriminating decision. The restore-index/name correction is supported by
exact raw-field reproduction, and the one Y0 rerun is bit-identical. Retaining superseded directories
is an improvement over the preceding diagnostic. Catching the process exit and completing only
the missing runs is reasonable; an abort-handling change to the production host remains separate.

B1 should be described as passing its **amended, rung-aware** construction rule, not the literal
original “ResidualTol only” rule. The original rule conflicted with the retries P-1 explicitly
anticipated. The correction is defensible, but exemption from a key comparison is not validation
of the allowed key's value. The logged deviations do not justify stronger causal conclusions
than the measurements or changing any W4b-1d validation verdict.

**Practical next work.**

1. Correct the reporting and evaluator above from the immutable existing archive. Preserve the
   original registered readings and distinguish revised summaries from new experiments.
2. Proceed with **W4b-1e's isolated capture-timing registration**: prescribed common host-pressure
   and capture histories, equal total admission, explicit pending accounting, and only the handoff
   timing varied. Include empty/full or blocked storage, finite availability, through-flow and
   reduced actual removal. Retain the earlier safeguard against an implicit end-capacity rule
   manufacturing the half-capacity fixed point. Follow small mechanism tests with bounded coupled
   confirmation; do not treat a timing correction as proof of the loam sign diagnosis.
3. Keep recession factor 0.1 as an optional, separately registered numerical candidate. A matched
   recession continuation must establish its effects on exchanges, runoff, inventories, pending,
   flags and cost before generalizing from row 254. Do not choose a production phase-dependent
   tolerance just because this one flag disappears.
4. If first-wetting solver work becomes necessary, start with the controlled host-only comparison
   in finding 2. Then choose a bounded native-step/solver or relaxation/sub-model experiment from
   that evidence. Do not combine these changes in a ladder that cannot identify which one helped.

R-E, C1″ and T1 retain their prior failures. The unresolved host geometry and physical storage,
vertical-input and dry-soil wetting contracts still constrain physical inference. This diagnostic
does not need to solve those questions to make the next timing experiment useful.

**Independent verification and limits.**

- Recomputed the complete gate JSON without writing the archive: identical to the saved result.
- Audited all **155 interface evaluations in the 22 completed replays**, including raw initial/final
  pressure and saturation, overland and source meters, residual-vector/norm/limiting-component
  identities, and retained network/storage books. All completed outputs are at their chunk ends.
  The largest applied-source discrepancy is **2.69e-17 m³**; residual identities are exact.
- Read all **225 native logs / 3,276 steps** in the 24 final replay directories, including discarded
  ladder and dump-retry runs and both infeasible replays. Recomputed the missing work totals above.
- Compared baseline raw frames with X0 for all 21 evaluations; exact. Compared all six Y0 repeats
  with their preserved first runs; iterate archives and all 41 common numeric arrays are exact.
- Ran `network/tests/test_w4b1dt_diag.py`: **5 passed**. Ran the full `parflow/cases` suite:
  **207 passed**. Did not rerun the full network suite or launch new native simulations.
- Audit script/results: `/private/tmp/w4b1dt_review_audit.py`, `.log`, `.json`. These are scratch
  verification artifacts; the experiment archives are unchanged. Only this review is added.
