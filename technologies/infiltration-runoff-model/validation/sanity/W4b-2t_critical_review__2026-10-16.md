# W4b-2t critical review — contact transition

**Date:** 2026-10-16. **For:** Claude and Arik.

**Reviewed:** [experiment record](W4b-2t_contact_transition__2026-10-16.md), [preregistration](../../docs/plans/2026-10-15-W4b-2t-contact-transition-prereg.md), implementation and tests at `bf67c834e617bb1e7e81b25f327bcb46d87ba565`, and the read-only `~/parflow-runs/w4b2t/` archive. Preregistration `ba336ba`; build/amendments `a88dd4d`; landing `bf67c83`.

## Assessment

**Accept the registered conclusion, “supports a continuity correction,” within the five tested attempts.** This package provides strong evidence for the wet-area jump as a source of the observed convergence difficulty. The next isolated window sensitivity is justified. It should test an **area-jump correction with an explicit dry-contact closure rule**, rather than promote “area” as a generally continuous or physically validated contact law.

The main additional finding is already reproducible with this package's own test fixture: **“area” can still have a finite total-exchange jump when the dry sub-model is wet enough to release water.** The five native frozen states all have zero dry-wall exchange, so they cannot reveal that failure mode. This requires a small addition to the next registration, not a restart of the investigation.

The change does not qualify the represented model numerically, explain the 81.88 L subsurface-intake discrepancy, or establish agreement with the resolved fill. Keep those decisions separate.

## What the evidence establishes

I reproduced the saved summary and all five attempts' S0–S4 and X0 readings from the raw probe records. I also reran gate I's comparisons: all 40 source/replay native decks and `press.00001` files match, along with the compared iterate fields and checkpoint provenance.

| Attempt | Registered rule, evaluations | “Area,” evaluations | Final “area” scaled residual |
|---|---:|---:|---:|
| K62 | 24, unconverged | 3 | 0.1431 |
| K68 | 24, unconverged | 3 | 0.1612 |
| C64 | 11, converged | 4 | 0.0784 |
| C66 | 24, unconverged | 3 | 0.1825 |
| C71 | 24, unconverged | 3 | 0.3998 |

The frozen registered map's 8.5–9.4 L/d jump, its 1/6 relative exchange increase, and the 0.71–1.34 mm far-pressure response make a much stronger diagnosis than residual alternation alone. The comparator removes that wet-area jump and reaches tolerance within the original eight-evaluation budget on every replay. Increasing the original budget to 24 does not resolve four attempts. C64's eventual convergence is correctly retained as a prediction miss; it prevents claiming that the registered map cannot converge at all.

The implementation also separates two previously conflated decisions: wet-area weighting and closing an unsupported dry sub-model. The synthetic wet-soil tests exercise the historical release defect under “off,” and demonstrate that “area” retains no-flow closure and conserves the closed dry model's storage. That is useful evidence beyond the native states, where the safeguard is dormant.

## Findings and required clarifications

### 1. High priority for the next candidate: total contact exchange is not generally continuous under “area”

In [coupler.py](../../network/pids_network/sidecar/coupler.py), `_dry_closed()` switches the dry wall to no-flow at `U <= 0`. Below that threshold, `_advance_submodels()` weights dry-wall exchange by `L * (1 - wet)`. On the FO geometry, this dry weight tends to **1/7**, not zero, as the dry **band** thickness tends to zero.

Consequently, a finite negative dry-wall exchange can survive immediately below the threshold and disappear at closure. Keeping the wet fraction continuous does not remove this second discontinuity:

`E = Ew + Ed`, with continuous `Ew`, but potentially `Ed(U → 0+) < 0` and `Ed(U = 0) = 0`.

This is observable without a new ParFlow experiment. I executed the existing `sweep` fixture in [test_w4b2t.py](../../network/tests/test_w4b2t.py), which initializes the dry model wetter than the seepage threshold near its wall. At its existing ±1e-10 m³ offsets:

| Quantity, mock segment 0 | Below threshold | Above threshold, “area” |
|---|---:|---:|
| Wet fraction | 0.9193548303 | 0.9193548471 |
| Wet proposal, m³/d | 0.7187136468 | 0.7187136735 |
| Dry proposal, m³/d | −0.0003721383 | 0 |
| Total proposal, m³/d | 0.7183415085 | 0.7187136735 |

The total jump is **0.000372165 m³/d = 0.372165 L/d**, approximately 1,548 times the summed one-sided variation at the fixture's adjacent offsets. The mock geometry differs from FO; this is a counterexample to general continuity, not a prediction of the native window's error magnitude.

The current test named `test_M36_area_E_is_continuous_across_V_thr_where_registered_jumps` deliberately permits a jump as large as the left-limit dry exchange. Its assertion is consistent with this result; its name is too broad. The record discusses the remaining `F_dry` diagnostic switch, but should also discuss this **possible `Ed` switch, which does enter the network and host solves**.

**Action:** preserve the native S4 readings, and describe them as continuity at the tested inactive-dry-wall states. Rename or clarify the synthetic test. In the next registration, separate wet-area continuity, dry-contact activation, total exchange, and host response. Include active dry-wall states on both sides of the threshold and closure/reopening sequences. If a finite dry-exchange switch is retained intentionally, state its area/placement rationale and measure its effect; do not label the full contact law continuous. Do not remove dry closure just to make a curve smooth, or introduce a smoothing width fitted to convergence.

### 2. Deviation 2 is justified, but the intervention is global and changes the solution

I accept deviation 2 as a correction to the measurement definition. Continuity of the comparator requires comparing `Psi_area(+δ)` with `Psi_area(-δ)`. Comparing it with `Psi_registered(-δ)` includes the other segments' changed rule. Similarly, equality below the limiting segment's threshold should concern that segment's independently computed proposal, not the entire coupled response after changing its neighbors.

The amendment was committed with the build before the native readings, did not relax a tolerance, and the record explicitly reports the original clauses' failures. Preserve that audit trail and call the result **as amended before native runs**.

However, X changes all eligible segments, including 3–8 other segments at `U = 0` in the frozen reference states. It also reduces exchange above the threshold and moves the converged trial volumes 3.7–5.3 mL above it. Thus X demonstrates that this changed contact map resolves all five replay failures; it does not isolate the limiting segment as the sole cause, or show that the original physical solution has merely been computed more accurately.

**Action:** narrow §5.2's “the non-convergence is the … area jump” to “the wet-area discontinuity is an evidenced cause, and removing that discontinuity throughout the tested map resolves these replay failures.” A segment-only intervention would be needed for stronger causal isolation, but is unnecessary before the proposed global window sensitivity. Likewise, a tolerance-satisfying iterate is not proof of an exact fixed point, and a 24-iteration failure is not proof that none exists.

### 3. Removing the abrupt storage reweighting does not create a storage contract

The record correctly calls the implied sub-model inventory unbooked. “Area” removes the finite jump in its weighting at `U = 0`, but changing the wet fraction continuously still changes the implied inventory without a corresponding physical transfer.

For one segment, let `w_k` be the accepted chunk's wet fraction and `Sw`, `Sd` the two sub-model storages per unit length. The inventory diagnostic is:

`I_k = L [w_k Sw_k + (1 - w_k) Sd_k]`.

The current per-chunk storage diagnostic uses the same current weight for both ends of each sub-model's advance. Relative to inventory formed with the previous chunk's weight, the missing reweighting term is:

`R_k = L (w_k - w_(k-1)) (Sw_(k-1) - Sd_(k-1))`.

This term can remain nonzero under a perfectly continuous wet-area law. Per-model closure and M28's `C_sub` cannot establish that the weighted inventory itself has a conservative evolution. Conversely, the reported ±0.002–0.333 L frozen-state jumps are not measured losses from the host/network balance, and should not be added to it as such.

**Action:** the next window should archive accepted weights and both model storages at chunk start/end, permitting the direct inventory change, weighted advance, and reweighting term to be distinguished. Report signed and absolute cumulative reweighting, not only jumps at crossings. Keep this diagnostic outside the physical balance unless a separate model explicitly assigns it physical ownership; simply adding it risks counting host soil storage twice.

Also record closed duration and dry pressure profiles at closure/reopening. The existing synthetic test explicitly shows that a closed model can redistribute internally while conserving total storage. Reopening therefore has memory even when the storage guarantee passes. The current loop records omit probe `detail`; testing storage over a full window requires additional accepted-state diagnostics, not just the existing `dry_closures()` check of `Ed` and boundary labels.

### 4. The top-layer allocation remains a construction assumption

Above the band threshold but below full wetting, “area” leaves part of the top-layer side contact dry and closed. Its wet fraction includes an increasing layer-47 portion, yet `_host_step()` still deposits all wet exchange into band layers 43–46. `wet_share_L47()` is a geometric allocation of the lumped flux; it does not make layer 47 receive that source.

The record acknowledges these choices. Carry them into the candidate's name and contract. “Physical wet fraction” should mean **the fraction from the existing geometric formula**, not a validated exchange placement.

**Action:** record wet/dry/inactive area, pressure sampling location, and actual receiving layers separately. Recompute the W4b-2q functional boundary partition with the candidate's own weights; retain direct host-face meters alongside allocated contact terms. Do not interpret a changed upper-versus-band flux allocation as new evidence that the top-layer pressure/contact mismatch has been fixed. Leave placement unchanged for this isolated sensitivity, then assess it as a separate construction hypothesis.

### 5. Small reader defect: an already-converged registered replay can receive the “slow” label

`combined_reading()` accepts any parsed convergence iteration for R and returns “the transition (slow)” when X converges within budget. A synthetic input with `R1 = "converges at it 3"` and `X1 = "converges at it 4"` produces that label, although the preregistration reserves it for R iterations 8–23.

This does **not** change this landing: its only converged R is C64 at iteration 10. Before reusing the reader, enforce the registered iteration ranges and explicitly label an R that already converges within the original budget. Add a negative test for that case; it should not support a claim that the intervention cured an eight-iteration failure.

## Practical next registration

Proceed with a short, isolated candidate package. Avoid another broad search over relaxation, capture, storage and outlet changes.

1. **Define the candidate and its scope.** Keep physical wet-area weighting and no-flow dry closure distinct. State the active dry-wall discontinuity above, the retained band placement, and the interpretation of unbooked sub-model state. Add the local closure/reopening checks using the existing mock machinery. If those checks reveal an unacceptable contact rule, resolve that rule before the native window; do not silently amend it after reading the result.
2. **Run one paired window sensitivity from the original window start to `t_b`.** Compare with archived C2 using identical host tolerance ×0.01, its forced K_fo accepted schedule, original feedback budget, forcing, and all other construction choices. Use the candidate throughout that trajectory; the five old checkpoints are mechanism tests, not a replacement trajectory. Keep a fresh archive and complete iterate histories.
3. **Register operational and accounting acceptance separately from physical improvement.** Check completeness, all interface flags, per-component residuals, dry closure/storage, actual source and host meters, network/host closure, availability correction and `C_sub`. Cover every candidate transition and report any remaining dry-exchange jump. A flag requires a predeclared bounded diagnostic or an incomplete result; agreement with the resolved model must not excuse it.
4. **Report the full sensitivity without selecting a favorable endpoint.** Include row/time histories of storage, surface intake, subsurface gain/loss, downstream exit, pending water, onset and depletion state. Preserve the W4b-2q censored-event distinctions and delay bounds. A changed path allocation or a closer final volume is not alone evidence of better physics. Set tolerances before running; no requirement that every candidate observable remain equal to C2, since the contact law deliberately changes.
5. **Then close the numerical qualification gap on the chosen construction.** Use the previously proposed bounded host-tolerance check and appropriate schedule sensitivity, including early inventory and later exit. A converged interface loop and small books do not bound time-discretization or host-solver error. Keep R4 as the working reference. Only then choose one construction change from aligned pressure/material/flux histories; the ladder and W5 remain downstream of that decision.

No further replay budget increase on the original five attempts is needed to justify this sequence. If the candidate window is clean but the path mismatch persists, that is useful separation of numerical robustness from physical adequacy, not a failed reason to have corrected the area jump.

## Verification performed

- Targeted tests: `.venv/bin/python -m pytest network/tests/test_w4b2t.py network/tests/test_w4b2q.py network/tests/test_w4b2e.py -q -o addopts=''` — **87 passed in 95.46 s**.
- Recomputed the saved overall summary exactly. Recomputed all five attempts' S0–S4 and X0 readings from `S_*/probe_records.json`; they match the archived JSON readings.
- Rechecked all five R replay identities, including 40 native decks/pressure files and checkpoint hashes, against the K_fo/C2 sources. Independently read R/X lengths and final residuals.
- Executed the existing wet-soil sweep fixture to quantify the remaining dry-contact exchange jump; no new native scenario or altered fixture was needed. Exercised the reader's early-convergence counterexample separately.
- Only this review document was added. No implementation or experiment archive was changed, no new ParFlow run was launched, and nothing was committed or pushed.
