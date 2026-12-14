# W4b-2n critical review and follow-up plan — 2026-10-10

Reviewed at `5b84bde`, against preregistration `2babb97`, build `99871e0`, the [experiment record](W4b-2n_numerical_probes__2026-10-09.md), implementation, and read-only archives in `/Users/arik/parflow-runs/w4b2n` and `w4b2`.

**Assessment: this is a useful numerical diagnostic package. Its measured results largely check out. The next experiment should address the empty-contact transition, but the proposed physical change needs a more discriminating design. Several causal statements exceed the evidence, and two diagnostic safeguards should be fixed before reusing the harness. W4b-2's failure and W5-i's unreadability remain unchanged.**

This review proposes work; it does not alter the registered readings, select a new production contact law, or launch native simulations.

**1. What the package establishes**

The dimensional closure meter is a substantial improvement. I independently recomputed segment closure for all 18 archived W4b-2 runs: the largest sum of absolute residuals is approximately `5.02036e-12 m³`, consistent with the record. I also recomputed per-part closure for all seven new coupled/replay runs; their totals agree with the saved readings. This supports retiring the old relative meter as a decision gate in future registrations. It does not retrospectively pass the old experiments.

The reproduction evidence is strong. Independent rechecks found:

- T1: all 24 registered coupled arrays, the coupler ledger, and all five control arrays equal their W4b-2 counterparts.
- D1: all 136 FO and 164 RC native evaluations match the registered deck fields and pressure-file bytes.
- R0: all 72 registered iterate records match D's window.
- JSONL and final JSON records agree for all seven completed new runs: 136, 164, 72, 72, 541, 554, and 1,119 records.

The stopped dry-loam runs now answer the question that the earlier archives could not: the repeated 24-evaluation chunks ended flagged. The host's native solves complete; the interface iteration changes contact branch and fails its pressure residual. A limiting far-band or drywell pressure identifies where the discrepancy appears, not necessarily the component causing it.

The tighter host setting materially improves volume closure without the predicted wall-time penalty on these wet-loam runs. That is useful evidence for a bounded follow-up. The RC featureless control still fails the registered 3.61 L threshold at 4.081 L, and the record correctly retains that failure.

**2. High priority: investigate the empty-contact transition without treating a smoother area law as an equivalent fix**

The code and trace support the proposed local mechanism. In [coupler.py](../../network/pids_network/sidecar/coupler.py), `contacts` gives an empty channel a no-flow wet boundary, while an arbitrarily small positive volume activates a finite head-contact area. The availability correction then limits the proposed exchange to the water available to the network.

For FO chunk 18, retained attempt 2, I independently read:

| Iterate, zero based | Total midpoint output [m³] | Proposed exchange [m³/d] | Accepted exchange [m³/d] | Maximum scaled residual |
|---|---:|---:|---:|---:|
| 3, empty branch | 0.000691315 | 0 | 0 | 168.288 |
| 4, wet branch | 0 | 1.951921 | 1.592892 | 8.417 |
| 5, wet branch | 0 | 1.951811 | 1.592892 | 7.996 |
| 6, empty branch | 0.000691315 | 0 | 0 | 168.313 |
| 7, wet branch | 0 | 1.951915 | 1.592892 | 8.392 |

The extrapolated midpoint volumes are negative at the empty iterates. The update at `coupler.py:1304` does not constrain them; the Aitken weight can exceed one. This is a concrete route into the other branch, even though the network's actual stored volume is nonnegative.

Three qualifications matter for the next design:

- **The jump is not all fringe.** For `w = 0.25 m`, `D = 0.3125 m`, the zero-depth wet-area limit is `0.443350`. Its bottom contribution is `w / (2D + w) = 0.285714`; the fringe sidewall contribution is `0.157635`. Removing the fringe would leave a finite bottom-contact jump. These are geometric fractions, not a measured attribution of the exchange error. Forcing the entire area smoothly to zero could suppress legitimate infiltration through the bottom of a barely ponded trench.
- **The trace supports a local branch inconsistency, not a proof that the full interface map has no fixed point.** The argument requires sufficient exchange capacity for every relevant positive-volume state and self-consistent far pressure, with network transfers included. The archive samples a short trajectory through that map. “Observed period-three switching, consistent with an inadmissible water-limited corner” is justified; “any positive state” and universal nonexistence need an additional argument or probe.
- **“Halving cannot help” is too broad.** Both registered halvings failed here. They also doubled the delivery rate each time, so they changed the forcing as well as the step length. The evidence does not exclude a different forcing-preserving subdivision or additional refinement. Likewise, a cycle in these eight-iterate attempts does not prove that every damping scheme or larger iteration budget must fail. The earlier chunks already achieve the pressure tolerance while approaching zero from the wet side.

I favor testing an **explicit water-limited contact state** before inventing an area taper. It should admit infiltration with zero accumulated free water when supply is below infiltration capacity. It must also accumulate water when supply exceeds capacity, and allow soil-to-fill flow when the soil supplies the trench. The test is whether the accepted flux, wall condition, sub-model state, host response, and nonnegative network storage are mutually consistent.

Do not implement this as a chain-wide assignment `E = inflow`. Availability is local to a segment and includes initial storage, link transfers, outlets, returns, and soil supply with their signs. The drywell is a useful counterexample: its proposed exchange is nonzero in the trace while its accepted exchange is effectively zero. A channel's available supply does not automatically belong to the drywell.

Making the corner admissible is still a model change requiring validation. In particular, a free-water volume of zero does not specify the fill's moisture history or fringe inventory. Preserve the established hydrostatic mapping and state ownership; do not create unbooked fringe water or equate “no free water” with a permanently dry contact.

**3. High priority: narrow the tolerance conclusion and test the observable, not only the books**

The measured result is clear: tightening the host residual tolerance by ten decreases FO recharge by **16.505 L**, increases its reference deficit from **198.702 to 215.207 L**, and increases the RC-minus-FO bias from approximately **15.59% to 16.02%**. Thus the tested tightening does not repair that deficit. An event budget is the appropriate next diagnostic.

The registered label “the free-outlet deficit is not the host tolerance,” repeated as “a modelling difference, not tolerance” in §9, is stronger than this experiment establishes:

- The classifier in `w4b2n.py:116` calls *every* negative `f` “not the host tolerance,” including an arbitrarily large movement away from the reference. It measures directional recovery, not tolerance independence.
- This is one tolerance pair, with different native steps and different coupled schedules: FO 191 versus 192 chunks; RC 197 versus 198. It measures the effect of changing the setting through the full adaptive algorithm, not an isolated error bound at a fixed time discretization.
- No tighter-setting plateau, time-convergence result, or matching reference convergence study is supplied here. Other numerical errors remain possible.

Keep the registered reading, but use this interpretation: **“The tested tenfold tightening improves conservation but moves recharge farther from the reference; it does not explain away the FO deficit.”** Split future readings into signed recovery and absolute observable sensitivity.

The 86% and 96% ratios between recharge change and books change are valid arithmetic. They are not an allocation of the old mass defect to recharge: recharge is a storage diagnostic and enters the balance itself, while paths and export also change. The detailed caveat in §5.3 is appropriate; the stronger summary statement that recharge “carried” those volumes should inherit it.

The comparison with the **36.1 L dry-minus-wet reference difference** establishes that numerical sensitivity is material on the decision scale. It does not yet establish the error or even the numerical stability of that contrast: dry loam has no completed readable run. Conversely, crossing the books threshold alone will not establish that its sign is resolved. A future contrast needs sensitivity checks on both operands and a stated combined error budget. Two per-run allowances of 3.61 L would sum to 7.22 L, if they were actual error bounds; closure residuals themselves are not such bounds.

A cheap next probe is the featureless FO/RC pair at one further nonlinear tolerance, on a **common archived chunk schedule**. Start with a registered factor such as 0.01, with a cost/feasibility stop. This separates the setting change from coupled schedule changes. If the closure and observables stabilize, confirm the selected setting on coupled wet loam, followed by a temporal check. If they do not, isolate linear-solver and native-step changes one at a time. The current evidence does not require jumping immediately to those other solvers: the preregistration's “another remedy” decision table omitted further nonlinear tightening.

**4. High priority before another sparse probe: the logger still loses the chunk that fails**

`w4b_ladder.py:1076–1090` flushes the previous chunk's records at the next chunk start, and flushes again only after `c.run` returns normally. This matches the preregistered implementation. It protects completed chunks, but **a crash or kill during chunk zero can still leave an empty JSONL file**, and an exception in a later chunk loses that chunk's completed iterates. A `try/finally` flush is also absent.

This matters directly to the proposed W5 sparse diagnostic, whose failure was present from the first chunk. The current package's successful end-of-run JSON/JSONL comparisons do not test that failure mode.

Use an append-only iterate/event stream that durably writes each completed evaluation before starting the next native solve. Because `omega_out` and `retained` are filled in later, either finalize each record before writing or append separate update/attempt-commit events keyed by chunk, attempt, and iterate. Include schema, component names, settings, and checkpoint identity in a header so an interrupted JSONL is independently interpretable. Flush on ordinary exceptions as an additional safeguard.

Add a failure-injection test during the first chunk, after several completed evaluations. Verify that their vectors and attempt identity survive and that the partial attempt cannot be mistaken for a committed chunk. The wall cap is also checked only at chunk boundaries; describe it as a soft cap, and bound individual native evaluations if that is required to keep the next probe short.

**5. Medium priority: make diagnostic failures impossible to report as successful gates**

Two concrete implementation defects are latent in this landing; neither changes the reported outcomes of the completed runs.

- **Non-finite closure can pass.** I reproduced `closure_meter([[0]], [[inf]], [[0]])` returning `E = G = bound = inf` and `passes = True`. The helper also silently broadcasts incompatible part shapes; `(2,1)`, `(2,3)`, `(2,1)` produces a passing `(2,3)` result. Require equal shapes, finite terms and tolerances, and valid time intervals before evaluating a scientific gate. Preserve explicit empty/inactive cases under a documented contract. Add regression tests for invalid input and overflow in accumulated totals. See [closure.py](../../network/pids_network/exchange/closure.py).
- **Stopped runs can receive ordinary T2-books/T2-sub readings.** In `w4b2n.py:484–500`, only T2-R checks `stopped`. Books and sub-model gates are evaluated on the shortened run. R1 likewise does not require completion of its intended window before classification. Propagate “incomplete/stopped” before interpreting these gates; require replay identity and window completion for any comparative R reading. Preserve measured partial diagnostics separately. All actual T runs completed and both R runs reached their windows, so this is a harness fix, not a reason to overturn this record.

For M28, retain the distinction between segment and part resolution: small segment residuals can hide cancellation between parts. The new per-part results strengthen the conclusion on the rerun cases; they do not reconstruct missing slice histories for the other old runs. Neither meter verifies exchange accuracy, the host's physical water balance, or conservation across changes in the represented wet/dry partition. The meter measures the booked sub-model march at its applied weights.

The preregistration also promised per-part maximum `|e|` and maximum `|e|/g` where `g > 0`. `meter_entry` saves per-part totals E and G only. The raw new NPZ arrays permit reconstruction; expose those maxima and their time/part locations in the next diagnostic summary.

**6. Improve the convergence diagnosis without moving the acceptance threshold**

Claude correctly rejects acting on the registered “slow contraction” classification. The ratio compares different phases of the cycle. The next reader should examine full residual vectors on fixed component identities, contact-branch sequences, and repeat distances at lags two and three. Compare residual envelopes over complete cycles and archive the undamped map residual at the state actually retained. A small iterate update alone is not convergence.

There are two small corrections to §7. Contraction ratios do not require a strictly monotone sequence; the problem here is interpreting a short, phase-dependent ratio as a stable contraction estimate. Also, `attempt_reading` already tracks the *last* limiting component at a fixed index across the attempt when counting signs. Changing argmax identity is not a direct explanation for this code's sign count. The count still misses a period-three pattern, as the trace demonstrates.

R1's “partly” reading remains correct under its rule. It is useful to say both that residual amplitudes fell and that **zero of three flags converted**. Do not substitute a favorable final phase for a successful solve.

**7. Recommended bounded work programme**

| Order | Work | Decision it should support |
|---|---|---|
| 1 | Amend interpretation; fix durable logging, invalid-input handling, and incomplete-run status. Add only the targeted failure tests. | The next expensive failure leaves an interpretable record and cannot produce a false pass. |
| 2 | Reproduce the RC checkpoint window on a fresh process with unchanged physics; retain the already-proven FO replay identity. | Establish the replay baseline before testing a drywell contact change. The current drywell checkpoint test restores `dw_E` but does not advance and compare a resumed RC trajectory. |
| 3 | Probe the empty transition on restored local states, then replay one explicitly specified water-limited candidate at both FO and RC first-limit windows. | Distinguish a branch-law problem from an acceleration problem; establish a conservative admissible corner. |
| 4 | Run the cheap featureless tolerance probe and an archived FO/RC export-and-storage budget. | Choose a candidate host setting and locate the remaining recharge discrepancy. These can proceed independently of dry-loam repair. |
| 5 | Extend a successful contact candidate through first wetting and a short rain-off/rewetting window; then complete dry-loam FO/RC and a temporal refinement check. | Demonstrate that the fix survives state transitions and makes the intended V4 comparison readable. |
| 6 | Resume W5 with a common footprint control volume, the surface-routing mini-test, and an instrumented first sparse chunk. | Determine whether sparse has the same mechanism; establish a meaningful dense/sparse comparison before scaling up. |

For step 3, freeze the chunk-start states and delivery convention while changing one item at a time. Sample exactly zero and small positive trial volumes on both sides of the observed transition, with consistent far-field response. A bounded relaxation-only diagnostic, such as disallowing Aitken extrapolation beyond one, is useful as a comparator; it is not the production recommendation. Simply clipping negative trial volumes to zero would land on the same no-flow branch, while an arbitrary positive floor could conceal the discontinuity.

Register the candidate's equations before running it. Require nonnegative storage, local availability, consistent host/network/sub-model fluxes, dimensional closure, and a satisfied interface/active-state residual. Check zero supply, supply below and above capacity, wet-soil return, and the established hydrostatic equilibria. Include a small resolved first-wetting comparison to test infiltration amount and timing: zero flags alone cannot validate a contact law. If a continuous area regularization is chosen instead, state its physical meaning and check sensitivity to the regularization scale.

Keep the registered pending-delivery convention for the primary A/B replay. If testing held-rate subdivision separately, conserve and carry the undelivered remainder; report it as a different experiment. Neither change should silently introduce the earlier same-chunk intake proposal.

For the event budget, compare represented and resolved runs over the same physical footprint and storm/recession times: rain, surface export, subsurface export, network outlet, soil storage, top-cell storage, network storage, and pending transfer, counting internal exchanges once. RC-minus-FO changes the construction and subsurface boundary as well as adding a drywell; it remains a construction contrast, not an isolated drywell benefit. This archive work does not need to wait for a full successful dry-loam ladder.

The W5 accounting and routing issues from the [previous review](W4b-2_W5-i_critical_review__2026-10-06.md) remain independent prerequisites. M29 is useful infrastructure for them; W4b-2n supplies no sparse evidence and does not establish a no-flow far boundary as a remedy. Broad ladders, long storms, and performance sweeps should follow readable and comparable cases.

**Verification and scope**

Ran `.venv/bin/python -m pytest network/tests/test_w4b2n.py network/tests/test_w4b2.py network/tests/test_w5i.py -q -o addopts=''`: **82 passed in 66.71 s**. Performed the independent archive checks described above and synthetic reproductions of the closure-helper defects. No native ParFlow experiment was rerun, no full-suite claim is made, and no code or experimental archive was changed. This report is the only new repository artifact from this review.
