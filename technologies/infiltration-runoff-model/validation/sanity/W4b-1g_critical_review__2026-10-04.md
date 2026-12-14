# W4b-1g critical review — 2026-10-04

Reviewed landing `a118249`, the registration and deviations, the implementation, and the read-only archives in `~/parflow-runs/w4b1g/` and `w4b1f/`.

**Assessment:** retain the footprint correction and the corrected runoff target as substantial progress. Keep D's registered miss. Before another storm-contact implementation, correct the interface being compared: the resolved wall meter includes a top layer which K1/K2 explicitly exclude. This changes the sign of the reference flux on the contour contact's actual depth range. It also accounts for the pad reference's whole-wall net gain. The remaining contact error is real, but its present diagnosis is materially overstated.

## 1. High priority: the contact comparison includes flux outside the modeled contact

`coupler.py::_build_k1` sets `_kK = np.arange(cfg.nz - 1)`: K1/K2 represent the two side walls **below the top cell**. In contrast, `w4b1f_loam.py::face_rates` and `phase_meter` sum the resolved box's walls over **all layers**, including that cell. `c1_analyze` compares these different integrals directly.

I re-integrated the archived face velocities, preserving the existing meter's trapezoid integration, initial zero-velocity-frame replacement, signs and phase endpoints. Positive means fill → soil. These are diagnostic partitions, not retrospectively changed gates.

| Reference / interval | All wall layers, L | Top layer alone, L | All layers below the top, L |
|---|---:|---:|---:|
| Contour C1-on, filling | −10.052 | −20.815 | **+10.763** |
| Contour C1-on, full | −1.959 | −1.124 | −0.835 |
| Contour C1-on, drain-down | +0.291 | −0.020 | +0.311 |
| Contour C1-off, filling | +75.065 | +0.296 | +74.769 |
| Contour C1-off, drain-down | +39.143 | +0.003 | +39.140 |
| Pad amp864, archived storm | −68.880 | −73.884 | **+5.003** |
| Pad amp86.4, archived storm | −15.586 | −41.658 | **+26.072** |
| Pad amp864, dense storm | −69.585 | −75.721 | **+6.136** |

The contour ends are domain boundaries, so that comparison does not introduce an end-wall mismatch. During filling, K1's +27.127 L and K2's +17.243 L should first be assessed against the reference's **+10.763 L over the below-top walls**, with a matching control-volume balance and uncertainty. Their total-loss magnitudes remain too large; the claim that they have the opposite sign on that interface does not hold.

The dry/wet table has two further definition differences: the meter splits at the water level, while K splits at the capillary-fringe threshold, and K excludes the top cell. On C1-on filling:

- The recorded −25.719 L dry-wall net contains **−20.824 L in the top layer**.
- Reclassifying the resolved wall using the existing meter's fill head and `h_ae,f = −1/14.5 m`, the net above the fringe **and below the top layer** is **−7.087 L**.
- K2's −3.519 L seepage-column exchange is therefore not a comparison with a matched −25.719 L target. The remaining difference still deserves explanation; layer masks, elevations and time sampling must be aligned before applying a new criterion.

This does **not** establish that the current lumped model is correct. Its narrower placement band is layers 6–14, rather than all 15 below-top layers. In the dense pad reference, the all-wall storm partition is:

- layers 0–5: +18.977 L;
- layers 6–14: **−12.841 L**;
- top layer 15: −75.721 L.

Thus a sign discrepancy remains in the lumped model's depth band. Its wall/bed geometry and along-trench extent also need matching; +82.221 versus −12.841 L is not yet a fully matched comparison either. What fails is treating the full-wall −68.880 L as the sidecar contact's required gain, or interpreting the resulting 151 L difference as one missing contact process.

The represented top cell remains active under M23, and capture removes water through the sump's top-flux accounting. Top-layer lateral inflow therefore belongs in an explicit **capture/contact interface partition**. This audit does not establish how much of the reference's top-layer inflow the represented capture reproduces. Adding the entire full-wall gain to the sidecar could count an intake pathway twice.

**Action:** retain the original K FAIL and its registered history, but append this construction finding. Before changing the far boundary or adding surface wetting to K, define which resolved faces correspond to capture, modeled wall exchange, deeper groundwater exchange and the trench end. Validate the below-top box separately, including flux across its top cut. A whole-fill balance residual is not an error bound for every smaller face partition.

## 2. End arrest convergence is supported; storm-response convergence is not

I reproduced the seven coupled runs' end gap reductions and storm exchange integrals from `coupled.npz`. The full-set D arrest spread is indeed **0.370 L**, and the L4 M23 contrast is **−41.569 L**. Those are meaningful results.

However, record §0's broad “partition chunk-converged without the sliver artifact” is stronger than the evidence:

- At 0.2 d, gap reduction changes **187.351 → 178.888 → 174.239 L**. The L2→L4 change alone is **4.649 L**, above the registered 1.25 L budget.
- Storm wall loss changes **72.833 → 79.217 → 82.221 L**; its L2→L4 change is **3.004 L**.
- The record itself correctly reports an **11.8 m³/d** per-chunk peak in the first shortened chunk. M25 bounds the spike; it does not eliminate it.
- Matching the largest binned excess and its bin does not establish agreement of the entire hydrograph. On the union of dense-reference dump times and represented chunk times, with the existing cumulative interpolation convention, D L4's largest absolute gap-reduction discrepancy is **28.549 L at 0.129 d**. This is an additional diagnostic, not a new failure gate.

The result is a stable end reduction with unresolved transient behavior. The closing 12–15 L discrepancy is not a bound on errors at other times or for other storms. This distinction matters especially for V8's second storm and for interpreting a sparse model's peak-flow benefit.

**Action:** keep binned hydrographs, but report the whole cumulative reduction curve, storm/recession increments and storage components alongside their endpoint. In W5 first compare dense and sparse at a common sufficiently accurate communication interval; treat a longer sparse interval as a separate accuracy/cost comparison. Do not use a spatial coarsening result to excuse an existing temporal error.

## 3. One interface-convergence flag is missing from the summary

`C3p_L1/coupled.npz` contains one flagged booked chunk:

| Array index | End time, d | Scaled residual | Iterations on booked attempt | Halvings |
|---|---:|---:|---:|---:|
| 8 | 0.025172 | 3.215746683 | 8 | 2 |

The acceptance threshold is 1. All four D runs and C3′ L2/L4 have zero flags. The record does not disclose this C3′ L1 exception.

This does not retrospectively fail G-C: its registered clauses concern the books, not zero flagged chunks. It does limit any claim that every interface solve converged. The two finer, unflagged contour runs retain the endpoint improvement.

**Action:** add the flag count and location to the record and carry it into the construction's status. Do not launch another tolerance campaign just for this finding. A targeted replay is warranted only if an important conclusion depends on that coarse run.

## 4. The corrected target is justified, with a finite-resolution qualification

The target change was specified before D, preserves the original band rule, makes the result harder to pass, and is supported by a solver-accumulated meter. I independently reread the dense references' `overlandsum` files and endpoint pressure/saturation fields: lane totals match the archive exactly, and the three closure residuals reproduce **−1.963 / −1.021 / −1.040 L**. The paired residual is **0.923 L**, within the registered 1.25 L limit.

I support using **148.961 L and [142.8, 155.1] L** as the named, time-refined reference result. Do not call it a demonstrated continuum target: archived-to-dense arrest changes **2.383 L**, and one refinement plus mass closure does not bound remaining time-discretization or lane-partition error. The individual amp864 closure is actually larger in magnitude after refinement. These qualifications do not erase the observed **8.557 L** miss above the new band's upper edge.

There is useful evidence already available without another run: the dense amp864 storm wall meter gives **−69.585 L**, close to the archived −68.880 L, while its whole-fill balance residual drops from **9.266 L to 0.426 L**. Use those existing dense fields for the revised spatial partition.

The `W4b1g_D_A1.json` resolved column still uses the superseded Manning series. The record discloses this, but the file reports an end-gap discrepancy of **4.252 L**, where the corrected reference gives **14.696 L**. Write a new, versioned comparison table using the corrected reference for every available horizon and distinguish archived from dense storage/flux quantities. Preserve the cited old JSON.

Re-derive other Manning-based runoff targets through the same meter audit before using them to judge new constructions. This is not a reason to alter targets based on how well the represented model performs.

## 5. What the footprint and K1 results actually establish

M23 has a sound physical motivation: the host should not retain active soil storage in a volume also represented by the network. Its isolated L4 contrast and the contour result make it the strongest correction in this package. I also checked the native L4 barrier PFBs: the pad has 570 reduced x faces, 15 y faces and 19 liner faces; the contour has 300 x faces, no y barrier and 10 liner faces, as these geometries require.

Still, **M23 is a compound construction change**: it suppresses storage changes and transport in the host footprint and relocates exchange to its neighbors. The measured 41.569 L benefit is the effect of that intervention, not proof that precisely 41.569 L was an independent additive storage error. Full-depth sealing also excludes background saturated transport; equivalence to a permeable resolved fill is not established by a small net storage change alone. The remaining error should not automatically be assigned to the contact after subtracting 42 L.

Likewise K1 changes initial state, depth resolution, wet/dry state sharing, wall geometry and bed treatment together. “K1 meets the rainless development criterion” is supported. “Depth resolution fixes the rainless contact” singles out a cause that was not isolated, and “fixed” implies more validation than the unrun held-out cases provide. No need to run an ablation of every change: simply narrow the claim.

The conditional decision not to run K-hold was appropriate. The disclosed K0 flattening checks an equilibrium construction, not the physical pad's equilibrium. Keep that scope explicit. Neither point warrants rerunning the whole package.

## 6. Practical next package

I would proceed with one bounded **interface accounting and confirmation** package, while allowing V4/V8 and sparse-construction development to move forward:

1. **Correct the comparison using existing archives.** Append the top-layer finding and C3′ flag; produce the corrected A1 table. Meter resolved top-layer lateral inflow, the vertical cut below it, the actual contact depth range, deeper faces and ends. Use the same spatial masks and wet/fringe/dry definitions on both sides. Close matched control volumes, not just the whole fill.
2. **Locate the remaining error before choosing a new contact.** On C1-on/off histories, compare resolved wall-adjacent and ring pressure profiles, their vertical flux convergence, and the contact's imposed fill-side pressures at those same depths. Distinguish a missing near-wall soil response from a missing fill-side unsaturated pressure response and from water already assigned to capture. A nearer far boundary should be a measured mapping correction, not a knob selected to produce a desired sign.
3. **Freeze at most one justified correction, then use H1–H5.** Preserve their held-out status until the candidate and the newly matched meters/criteria are registered. Retain the old registered failures. If no candidate is justified, stop with a scoped finding rather than selecting another geometry by fit. Any added rain or vertical supply must have a single owner in the capture/contact accounting.
4. **Confirm once, then broaden.** If a candidate survives, run one coupled loam confirmation at the existing three levels. Require both endpoint and time-resolved results at registered budgets. Otherwise carry the frozen M23/M24/M25 construction into V4/V8 as a provisional model with explicit contact, transient and clay limitations. Test sparse closure first against this same construction and clock; agreement with dense mode is not independent validation against the resolved reference.

For the record's choices: **(a)** support adopting the corrected finite-resolution target; **(b)** revise the proposed contact registration to begin with the interface partition; **(c)** support M23/M24/M25 as the scoped dense baseline, not a universally validated default; **(d)** support climbing with the limitations above, rather than describing the remaining uncertainty only as a 12–15 L endpoint residual.

## Verification and reproducibility

- Focused suite: `.venv/bin/python -m pytest network/tests/test_w4b1g.py -q -o addopts=''` — **22 passed in 57.45 s**.
- Recomputed all seven coupled runs' end gap reductions, storm exchange integrals and flag counts from their NPZ arrays. Read the actual L4 barrier PFBs.
- Recomputed all three dense reference lane totals and endpoint closures with the read-only `_pad_run_meter` helper.
- Independently partitioned the native resolved wall velocities for C1-on/off, archived pad amp864/amp86.4 and dense pad amp864. Method: `face_rates` gives `(layer, face)` rates; sum the four walls separately for `[:-1]` and `[-1]`, replace the initial all-zero velocity frame by the next as the existing meter does, then trapezoid-integrate at the archived times. C1 endpoints are `W4b1f_C_C1r.json`'s `phase_index`. Fringe reclassification uses `zc > fill_head - h_ae,f` and excludes the top layer. The resulting all-layer integrals reproduce the published values.
- No new native solver runs, implementation changes, archive rewrites, target edits, commits or pushes. This review is the only new repository file.
