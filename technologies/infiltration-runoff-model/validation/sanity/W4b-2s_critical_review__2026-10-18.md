# W4b-2s critical review — the area candidate

**Reviewed:** 2026-10-18, at `f89496d13d29e240d4b25351ab1f2b0ae232adc1`.

**Sources:** [record](W4b-2s_area_candidate__2026-10-17.md), [pre-registration](../../docs/plans/2026-10-16-W4b-2s-area-candidate-prereg.md), [driver/readers](../../parflow/cases/w4b2s.py), [tests](../../network/tests/test_w4b2s.py), and the read-only `~/parflow-runs/w4b2s/` and parent C2 archives. This review includes independent archive calculations and targeted tests; it launches no new ParFlow experiment.

## Recommendation

**Accept the registered result and proceed to step 5 using `area` as the explicitly selected candidate for this FO window.** The whole-window experiment supports the local W4b-2t diagnosis: removing the wet-area override removes C2's three flags, preserves the pre-transition trajectory exactly, and passes the registered operational and accounting checks. I found no reason to reverse that acceptance or repeat W.

One interpretation needs correction before the next registration: **zero dry-wall exchange does not make the entire dry-model switch zero.** Its far-boundary exchange is nonzero on the open side of every native closure and reopening. The wall branch remains unexercised; the far-boundary closure and internal memory do not.

This is progress in numerical reliability within the tested construction. It does not qualify its numerical accuracy, establish an adequate representation of subsurface intake, or authorize general adoption across the ladder. Keep those decisions separate.

## 1. What the package establishes convincingly

- **The intervention is isolated.** W changes the contact override while retaining C2's construction, host tolerance, forcing and accepted schedule. W-I1 reproduces 210 iterate records, 43 boundary series, 63 checkpoint contents, and 210 native deck/pressure comparisons before the first affected evaluation. I independently reproduced all four clauses.
- **The local improvement survives accumulated feedback.** W reaches all eight endpoints in 80 chunks without flags, using 271 evaluations versus C2's 289. This is stronger evidence than the five checkpoint replays alone. It establishes removal of these flags under this configuration, not universal robustness of the rule.
- **The bookkeeping checks have substance.** The metered identity, network balance, availability correction, sub-model part balances, closed storage and M38 input consistency all pass. I independently reconstructed both M38 ledgers and the A4, A6, A7 and A8 readings. These checks appropriately distinguish physical books from diagnostic sub-model inventories.
- **The physical mismatch survives.** All 1,800 sensitivity items and 80 event comparisons reproduce. Inventories change little; the large subsurface-intake deficit against R4 remains. The change in allocated layer-47 outflow is correctly distinguished from actual transport through that layer.
- **The mock's limitations are reported honestly.** Both rules converge, the coupled response is clipped at the frozen sweep, and `area` takes all eight allowed evaluations at the closure chunk. The mock establishes the stated local contract, not a robustness advantage at an active dry wall.

The deviations are reasonable for this purpose. Deviation 1 selects a non-vacuous closure/reopening scenario from the registered/inactive run's branch pattern and is logged before the candidate readings. Deviation 2 makes the comparison and reader conventions explicit, including stricter identity comparisons. Neither is an after-the-fact relaxation of a failing acceptance gate. Keep the mock's scenario-selection history attached to any broader interpretation of its success.

The fifteen prediction hits are consistent with the record, but several are related consequences of the same intervention or identity comparison. They should not be treated as fifteen independent validations of the physics.

## 2. Correct the scope of “the switch is zero”: its far boundary is active

**Priority: correct the interpretation and carry the distinction into step 5; no reversal of acceptance.**

Preregistration §2.1(d) defines the switch as both `Ed → 0` and `F_dry → 0`, then says it is exactly zero where the dry wall is inactive. That inference is false for `F_dry`. The record itself demonstrates this on the inactive mock, but its native summary still describes the switch as zero or untested without consistently restricting that statement to the wall.

The existing native archive is sufficient to resolve this:

| Native W quantity | Independently read value |
|---|---:|
| Closures with nonzero open-side `F_dry` | 30 of 30 |
| Reopenings with nonzero open-side `F_dry` | 30 of 30 |
| Open-side `F_dry` at closures | −0.034532 to −0.012483 m³/d |
| Open-side `F_dry` at reopenings | −0.034532 to −0.008384 m³/d |
| Dry far exchange integrated over W | −91.367 L |
| Dry far exchange integrated over C2 | −91.537 L |
| Dry-wall exchange, both runs | exactly zero |

Sources are `W4b2s_E.json → ledger_W/ledger_C2 → transitions` and the dry entries of `W/coupled.npz → part_F`, reconstructed by `archive_inputs()`. For example, W segment 14 reopens at chunk 71 with `F_dry = −0.0345318741 m³/d`, then closes again at chunk 72. The closed model's far exchange is zero.

These are **trajectory-side values**, not a frozen-state measurement of the limiting jump at `V_thr`. They establish that native closure switches a functioning far boundary off and on; they do not measure that discontinuity's exact limiting amplitude.

The code explains why the distinction matters. `_advance_submodels()` uses `F_dry` to evolve the dry model and its storage. `_host_step()` places `Ew` and `Ed` into the host; it does not place `F_dry`. Thus the −91 L is diagnostic far inflow to the dry sub-model, not additional metered host-to-fill intake. Do not add it to the common partition, subtract it from the 81.88 L deficit, or use their similar scale as evidence of a causal explanation. With `Ed = 0`, this dry state has no direct wall contribution to network exchange on W, although it can matter if a later state activates the wall.

**Requested correction:** use wording such as:

> The dry-wall exchange branch is zero throughout W, so its active-wall discontinuity is untested natively. The dry far boundary does exchange while open, closes conservatively, and reopens with an evolved internal state.

Add a small archive-only supplement reporting `Ed` and `F_dry` activity separately. Preserve the original P7 result and acceptance: P7 explicitly tested wall exchange, and A10's switch metric explicitly used `Ed`. No historical gate needs re-scoring.

## 3. M38 is useful, but its residual and its reweighting answer different questions

**Priority: retain this diagnostic without converting it into a physical balance correction or an accuracy gate.**

The identity

`I_k − I_(k−1) = A_k + R_k`

checks agreement between independently restored checkpoint storage and the archived weighted advances. Its round-off closure is good evidence that the reader reconstructs the implemented state correctly. It does not establish that the weighted inventory corresponds to a unique physical soil volume or that changing weights conservatively remaps that volume.

The new results sharpen the interpretation:

| Cumulative signed reweighting | W | C2 |
|---|---:|---:|
| At 0.208320 d, before the intervention first matters | +15.016 L | +15.016 L |
| At rain-off | +14.161 L | +12.558 L |
| At `t_b` | −21.002 L | −27.685 L |
| Sum of absolute segment/chunk contributions through `t_b` | 55.311 L | 64.464 L |

Substantial reweighting therefore exists before the U=0 intervention and changes sign later. It is not solely the old override's threshold jump. Nor is W's 6.682 L reduction in signed reweighting a measured recovery of physical water: the two runs' total fill volumes differ by at most about 0.41 L.

Likewise, the 148.746 m maximum dry-pressure redistribution across a closed interval is not, by itself, evidence of a numerical instability. The stored water is conserved and the initial pressure profile is extremely dry. Total storage alone, however, does not characterize the reopened wall response. Preserve the profile, wall pressure and far pressure alongside interval duration and reopening flux; do not reduce reopening memory to one storage number.

For step 5, report the same diagnostics without tuning the candidate to make `R_k` small. If a later construction needs a physical interpretation of these auxiliary stores, define their spatial ownership and state-transfer rule first. Booking `R_k` into the existing host or network ledger would not supply that definition and risks double counting.

The current endpoint limitation is explicit and acceptable: direct checkpoint identity covers chunks 0–78, while `R_79` can still be computed from chunk 79's starting state. For new qualification runs, archive the terminal sub-model checkpoint so the final advance can also be checked directly.

## 4. Specify what step 5 will qualify

**Priority: next experiment.**

The candidate is now a suitable baseline for numerical qualification, but small W−C2 differences do not provide that qualification: both use the same numerical settings and change a contact law. Similarly, satisfying the interface residual criterion does not bound observable error. W's largest accepted scaled residual is 0.936; even after the intervention starts it reaches 0.930. That is within contract, not an estimate of the remaining solution error.

Register a bounded sequence with distinct comparisons:

| Comparison | Hold fixed | Question |
|---|---|---|
| Further host-tolerance tightening | `area`, schedule, interface stopping criterion, all physical laws | Is the chosen ×0.01 host tolerance adequate for the decision quantities? |
| Tighter interface stopping tolerance | chosen host tolerance, original schedule and all laws | Does stopping at `tol_p = 2e-4 m` materially change those quantities? |
| Actual chunk refinement | chosen solver tolerances and all laws | Does the coupled trajectory change when the time discretization is refined? |

Choose the tighter settings, cost caps, comparison budget and response to an incomplete run before executing. A further factor-ten host tightening and a factor-ten interface tightening are reasonable initial probes, not guaranteed accuracy bounds. Allow a registered iteration cap for the stricter interface test; do not classify a flagged run as accurate because its endpoint happens to agree.

For the schedule comparison, subdivide the accepted schedule while preserving rain changes and observation times. Keep the intake and pending-delivery laws as implemented: do not introduce same-chunk delivery, a held-rate replay option or a new capture policy during this comparison. Direct replay of the existing accepted schedule only checks reproducibility; it is not chunk refinement. If the first refinement is material, a prospectively allowed second refinement can test whether the difference decreases. A single pair supports a sensitivity statement, not an observed convergence order.

Use the existing row/total inventories, depth, gross and net paths, downstream exit and censored event states at all endpoints. Explicitly retain early inventory and later exit, where the previous qualification gap matters. Assign the numerical sensitivity budget prospectively, track the contributions separately, and avoid treating three individually small checks as a rigorous combined error bound. Keep R4 and the physical comparison tolerances fixed. If a decision-critical quantity remains sensitive, report it as unqualified and isolate that numerical source before changing the construction.

This adds an interface-stopping check to the previously proposed host/schedule qualification. Now that the discontinuous wet override is removed, it is a useful bounded test of accuracy rather than another attempt to force the old stalled loop to converge.

## 5. Practical pathway after qualification

1. **Make the archive-only clarification in §2.** No new native run is needed to distinguish wall inactivity from far-boundary activity. Keep W accepted within its registered scope.
2. **Run the bounded qualification above on `area`.** Do not require a wetter-state experiment before this same-window numerical work. That separate experiment becomes necessary before claiming robustness at active dry walls or adopting the candidate across other states.
3. **Choose one construction hypothesis from matched fields.** After numerical sensitivity is small enough for the decision, compare wall/far pressures, constitutive thresholds, actual receiving layers and resolved face fluxes where R4 first supplies water and W does not. Use those histories to choose between activation, pressure sampling, ownership or placement; the current results do not identify which change is sufficient.
4. **Keep physical meters separate from allocations.** Reducing allocated layer-47 outflow is not evidence of corrected layer-47 transport. Layer 47 still receives no contact source. Test any ownership/placement change in its own registration, with a conserved transfer contract.

A native active-wall test should eventually exercise closure, a closed interval and reopening with nonzero open-side wall flux, using an unclipped host response. Report wall and far switches separately and keep a failed convergence result visible. The current mock's eight-of-eight convergence gives no comfortable margin for extrapolating to that regime.

The ladder and W5 should remain downstream of qualification and the chosen physical construction test. There is no need to reopen every earlier diagnostic or jointly tune capture, storage, contact and outlet.

## Verification performed

- Ran `network/tests/test_w4b2s.py` and `network/tests/test_w4b2t.py`: **39 passed in 53.95 s**.
- Reconstructed W and C2 M38 ledgers from checkpoints, iterate records and series; reproduced their summaries exactly.
- Recomputed A4, A6, A7 and A8, all 1,800 sensitivity items, all 80 event comparisons, prediction scores and the acceptance reader. All matched the landed outputs.
- Recomputed all W-I1 clauses, including the 210 native deck/pressure comparisons. All passed.
- Independently calculated the native dry far-exchange totals and transition-side rates above. Reviewed the archived meter identity results; did not rerun its native replays or the four complete L mock sequences.
- Added only this review document. No implementation or experiment archive was modified, no new native experiment was launched, and nothing was committed or pushed.
