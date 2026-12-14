# W4b-2e critical review — 2026-10-12

Reviewed at `2aae3fa`, including the [record](W4b-2e_empty_transition__2026-10-12.md), [preregistration](../../docs/plans/2026-10-11-W4b-2e-empty-transition-prereg.md), implementation, tests, and read-only archives in `/Users/arik/parflow-runs/w4b2e` and `w4b2n`.

**Assessment: this is a successful, bounded diagnosis of the two first-failing chunks. Proceed to one explicitly specified water-limited contact candidate. Do not adopt the clamp as a completed physical or numerical repair yet.** The distinction is already explained well in record §5.5, but §7 partially loses it when presenting the two approaches as interchangeable treatments. W4b-2 remains unpassed and W5-i remains unreadable.

**1. The central experimental result holds**

I independently reran the archive comparators and recomputed the map readings from `probe_records.json`:

| Check | FO | RC |
|---|---:|---:|
| Gate I, all six clauses | pass | pass |
| Native evaluations in identity window | 72 | 72 |
| M1 | registered “inadmissible corner” | registered “inadmissible corner” |
| M2 far jump J | 0.0653398 m | 0.187031 m |
| M2 head-side variation K | 1.58629e-5 m | 3.45318e-5 m |
| Comparator evaluations, attempt 0 | 5 | 6 |
| Comparator final scaled residual | 0.298023 | 0.0831197 |
| M28 absolute closure total | 9.49980e-14 m³ | 2.88394e-17 m³ |

The M1/M2 reconstructed results equal the archived readings. The comparator records confirm positive trials after iterate 0, zero output storage, and accepted exchange equal to each window's channel inflow. The default-loop identity is especially valuable after factoring the iterate body into a shared function.

The registered native comparator checks two deck fields and pressure-file bytes. I additionally compared the **entire** 72 replay deck files per window against their source files; all were byte-identical. Thus the record's stronger deck wording is supported for these archives, although the reusable comparator does not enforce full-deck identity.

The three preregistration deviations are reasonable corrections to identity accounting and wording. The cumulative-lane correction compares the same window transfers and preserves the underlying row comparison. I found no reason to change a registered result or rerun this package. The six prediction hits are accurate, but are related predictions about one mechanism, not six independent demonstrations of physical validity.

**2. High priority before adoption: a small residual beside a discontinuity is not an exact-zero solution**

Record §5.5 states the crucial limitation correctly. At the retained FO iterate, each channel trial volume is only `1.56e-9` to `2.90e-9 m³`, while every output volume is exactly zero. RC's retained trials are also positive and extremely small. The loop accepts the head-side branch because its undamped head residual is below tolerance. Evaluating the present rule at zero selects a different contact.

Consequently, §5.2's `x* = (0⁺, Ψ_out)` is a **one-sided limiting state**, not a fixed point of the existing map at a real-valued zero volume. The residual approaching zero does not remove the discontinuity. This does not invalidate C1: it met the registered stopping rule, using the genuine undamped residual. It limits what that success establishes.

The proposed “projection of V onto V ≥ 0⁺” in §7 needs correction:

- Projection onto `V ≥ 0` lands exactly on the problematic branch.
- A projection onto strictly positive volumes needs an additional rule; there is no nearest strictly positive point to a negative scalar. A positive floor introduces a scale, while a retained branch label introduces a state-selection rule.
- Strict under-relaxation avoids crossing zero during these attempts. It preserves the equations evaluated at each positive trial, but does not make their zero-volume limit an admissible state of the existing contact rule.

**Recommendation:** keep the 0.95 clamp as a diagnostic comparator. Prefer an explicit extension that makes the water-limited state meaningful at exact zero, with local supply, restored soil memory, signed transfers and the within-chunk time discretization specified. This can reuse the existing capacity proposal and flux-boundary correction; these results do not demand a wholesale replacement solver. The new state must reproduce its contact and flux when reevaluated, without a hidden positive storage floor.

Also narrow “any ω < 1” and the exact contraction claim. Positivity follows for `0 < ω < 1` when the output is nonnegative. It does not establish convergence of the coupled far-pressure map for every such weight, or convergence within eight evaluations. The measured late residual ratios are extremely close to 0.05; they are not exactly 0.05. A nearly constant response along the observed trajectory does not bound the full interface Jacobian. Fixed total exchange also does not guarantee fixed layer placement, capture or other host forcing. Use “observed local contraction near the corner” rather than a general guarantee.

**3. Medium priority: the unused “ponded root” reading asserts more than its test establishes**

[w4b2e.py](../../parflow/cases/w4b2e.py), `m1_reading`, lines 148–155, classifies any sampled point with summed channel output at least the summed input as “ponded root.” The preregistration then interprets this as existence of a positive-volume fixed point on the ray.

That inference is invalid for a vector map. I reproduced the classification with:

`u = (1e-5, 1e-5)` and `T(su) = (2e-5, 0)` at every sampled s.

The driver returns “ponded root,” yet no s satisfies both components of `T(su) = su`: the first requires s = 2 and the second s = 0. Even a scalar sign/bracket argument would require the relevant continuity and bracketing conditions.

**Fix before reusing the classifier:** call this “aggregate non-depletion observed” or “root search warranted.” Establish a local fixed point with the full fill residual; establish a coupled fixed point with the far residual as well. Add the asymmetric two-component counterexample to the tests. The existing synthetic “ponded” test checks the implementation's label, not mathematical root existence.

This branch was not selected in either actual window, so neither M1 result changes. Likewise, zero output at every sampled positive s supports the sampled no-root observation; it is not an exhaustive search of every point between samples or away from the ray.

**4. Medium priority: the map probe does not restore the host after an exception**

[coupler.py](../../network/pids_network/sidecar/coupler.py), `_probe.evaluate`, lines 917–924, restores the host only after the iterate and its record both succeed. The outer `finally` restores sub-models only.

I injected a record-construction exception immediately after a successful mock host step. The probe raised as expected, but left the host clock at `0.0034722222 d` instead of its chunk-start value `0`. That contradicts the hook's promised restoration contract. If a future diagnostic callback catches an evaluation failure and tries another point, subsequent evaluations can start from the wrong host state.

**Fix:** restore the host in a per-evaluation `finally` when a snapshot exists, retaining failed native evidence and preserving the original exception. Verify clock, pressure and host bookkeeping after failures during the host advance and after it; then verify a recovered subsequent evaluation against a fresh checkpoint. Keep successful-path identity intact.

All current probe evaluations succeeded. This is a reusable-hook defect, not evidence that the archived maps are contaminated.

**5. Physical and numerical accuracy remain separate questions**

The accepted exchanges in C are **1.38263 L FO** and **0.691585 L RC** over the chunk. The proposal is reduced by **3.37409 L** and **4.70848 L**, respectively. The flux-wall correction is therefore central to the resulting soil state, rather than a tiny adjustment. Its excellent M28 closure establishes its booked balance, not the validity of spreading supply over the limiting 0.44335 contact fraction.

A physical candidate should expose the corrected boundary pressures, per-layer fluxes and soil storage changes. Test whether its stated dry/ponded condition is consistent with those fields. Preserve separate directional exchange and local ownership: the RC drywell's positive capacity proposal does not entitle it to water from upstream segments. These windows correctly leave it with zero accepted exchange when the channels consume their own supply.

The host/coupler residuals are **0.483 L FO** and **0.231 L RC** in magnitude, about **2.32% and 1.11% of window rain** and **35% and 33% of the accepted exchange**. Those ratios do not allocate the residual to infiltration or provide an error bar. They do show why this package cannot support accurate short-window recharge claims merely because the interface residual and M28 pass. Continue the separately proposed common-schedule host-tolerance check and archived event budget.

C and I also differ in elapsed time and forcing rate. Removing halving delivers the same pending volume over a longer chunk; the retained original attempts delivered it at a higher rate. The record correctly discloses the unequal spans. The causal comparison at the initial attempt supports the relaxation diagnosis; total endpoint fields and cost ratios are not matched-horizon accuracy or general performance comparisons.

**6. A practical next package**

The diagnosis is sufficiently specific to stop adding broad exploratory probes. Register one implementation candidate and a bounded acceptance sequence:

| Step | Work | Evidence required to continue |
|---|---|---|
| Repair the tools | Correct the root label and exception restoration; narrow the overgeneralized interpretation. | Counterexample and failure-injection regressions; successful-path identity retained. |
| Specify the zero state | Define local volume balance, capacity evaluated from restored soil state over the chosen interval, exact-zero branch selection and flux correction. State how depletion and onset of ponding within a chunk are handled. | No ambiguous `0⁺` projection, double-counted soil supply or chain-wide redistribution. |
| Cheap transition tests | Empty with no supply; empty with supply below/above capacity; initially ponded depletion; soil-to-fill gain; supply interruption and rewetting; asymmetric linked segments. | Nonnegative storage, local conservation, admissible contact and reproducible reevaluation of the same state. |
| Native checkpoint tests | Candidate on both identified chunks; retain the 0.95 clamp as the diagnostic reference. | Undamped full residual and contact admissibility at the retained state, component books, layer fluxes and bounded evaluation cost. |
| Short continuation | Several subsequent chunks, plus controlled transitions out of water limitation, rain-off and rewetting. Use registered common physical endpoints for quantitative comparisons. | No repeated empty-branch failure, acceptable cost and stability of integrated transfers under a tighter interface tolerance. |
| Physical check, then ladder | A small resolved first-wetting comparison before complete dry-loam FO/RC and temporal refinement. | The flux distribution and onset/depletion timing agree within prospective tolerances, not just fewer flags. |

Keep pending delivery and host settings unchanged in the primary candidate comparison. If subdivision is studied, register forcing-preserving delivery separately and carry the undelivered volume conservatively. Do not silently change it while repairing the contact.

For unchanged-branch regression, §7's proposed bit-identity condition needs to match the implementation. A global 0.95 clamp can change a wet run that never approaches zero whenever its previous Aitken weight exceeded 0.95. Bit identity is appropriate where the new candidate genuinely leaves both the contact and iteration path untouched. Otherwise require prospective accuracy and cost comparisons; do not classify expected solver differences as a physical regression.

The existing factor-0.1/0.01 common-schedule host test and event budget can proceed independently. W5 still needs its common-footprint accounting and routing checks; resolving this empty transition does not establish dense/sparse comparability.

**Verification and scope**

Archive verification included both six-clause identities, all 144 complete replay decks, M0/M1/M2 reconstruction, comparator traces, post-hoc residual ratios, M28 and ledger values. Synthetic reproductions established the root-classification and exception-restoration findings. No native ParFlow solve or archive write was performed.

Tests run:

- `.venv/bin/python -m pytest network/tests/test_w4b2e.py network/tests/test_w4b2n.py -q -o addopts=''`: **76 passed** in 236.98 s. These include the previous review's baseline-eligibility and acceptance/commit regression tests.
- `.venv/bin/python -m pytest network/tests/test_w4b1d_stability.py -k 'booked_iterate or P1_prime' -q -o addopts=''`: **2 passed**, 19 deselected, in 65.90 s.

This review file is the only repository change; no implementation edit, commit or push was made. The full network and cases suites reported by Claude were not independently rerun.
