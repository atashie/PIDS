# W4b-2w pre-registration critical review — 2026-10-13

Reviewed at `49c1808`: [the registration](../../docs/plans/2026-10-13-W4b-2w-water-limited-contact-prereg.md), its parent W4b-2e record and review, the current network/contact implementation, and the intervening fixes in `c0b1659`.

**Recommendation: proceed with this candidate after a small specification amendment, before implementing its gates or running native cases.** The proposed exact-zero contact is a sensible response to the diagnosed discontinuity. However, several general claims and acceptance rules do not follow from the machinery being reused. Correcting them now will avoid rejecting conservative solutions or accepting inadequately checked ones.

**This is a design review, not a review of completed W4b-2w experiments.** At the reviewed commit, only the registration has landed: there is no `w4b2w.py`, `test_w4b2w.py`, W4b-2w results record, or `/Users/arik/parflow-runs/w4b2w` archive. Predictions P1–P8 remain predictions. The counterexamples below exercise existing machinery; they are not runs of the proposed candidate.

**1. What is well specified and worth keeping**

The package addresses the previous review directly: a real state at `V = 0`, nonnegative projection without a positive floor, restored soil memory, local transfer accounting, undamped residuals, and reproducible reevaluation. Default-off identity, positive-ray identity and prospective comparisons where the iteration changes are appropriate distinctions. Keeping pending delivery, host tolerance and relaxation fixed makes the first comparison interpretable.

The bounded sequence is also appropriate: transition tests, unchanged-state checks, map probes, first-limit chunks and the approach to them. There is no need to jump to a full ladder. Explicitly retaining the fringe-inventory limitation and separating physical first-wetting validation from numerical repair is important. Matching the existing contact's zero-depth limit repairs one discontinuity; it does not validate that contact's physical area or storage contract.

The two previous tool defects have been addressed in `c0b1659`. The aggregate map reading no longer claims a vector root, and failed host probe evaluations restore the host while preserving the original exception. Targeted regressions passed in this review.

**2. High priority: the ownership gate omits routed inflow**

Registration §2.4 and N2(e) require

`A_k dt <= V_k + I_k dt + L_in,k`.

That excludes the water delivered by `overflow_to`, although §2.2 explicitly includes that delivery as a source. In [solver.py](../../network/pids_network/solver.py), `routed_cum` is **signed**: positive for the donor, negative for the receiver. Consequently the local balance with `-R_k` can be correct if R is explicitly defined as that signed quantity, while the ownership inequality is still wrong.

I reproduced this using two unlinked channels, donor initially full, `overflow_to={0:1}`, donor inflow `0.1 m³/d`, receiver exchange proposal `1 m³/d`, and ten `0.001 d` substeps:

| Quantity | Receiver |
|---|---:|
| Prescribed inflow, initial storage and link inflow | 0 |
| Routed water received | 0.001 m³ |
| Accepted wall exchange | 0.0009 m³ |
| End storage | 0.0001 m³ |

The network's global residual is `−2.17e-19 m³`. The proposed ownership gate rejects this conservative result because its right-hand side is zero. This is not evidence of chain-wide water borrowing.

**Amendment:** expose gross routed inflow and outflow, and use

`ΔV = I dt + L_in + R_in − L_out − R_out − Q_out − O − A dt`,

with ownership bounded by `V_start + I dt + L_in + R_in`. Reconstruct directional link and route volumes from **substep increments**, splitting signs before summing; the final signed cumulative value alone loses reversals. Map outlets to their owning segments explicitly.

Add a routed-only receiver test. Extend the stated one-substep delivery lag to routed inflow as well as links. The claim that a link-fed segment holds at most its last substep's inflow requires a sufficient-capacity condition; a receiver whose supply exceeds capacity can accumulate earlier inflow too. Similarly, the blanket complementarity statement in §2.5 needs qualification for network transfers and competing exits.

Also change “a balance residual above 1e-12 is an active clip.” A balance failure can arise from Newton nonconvergence, a bookkeeping error or clipping. Record the pre/post-clip volume change and the actual nonlinear residual if the cause is to be identified. The balance gate itself remains useful.

**3. High priority: endpoint pressure admissibility is not generally interval admissibility**

The discrete formula in §2.6 agrees with [radial.py](../../network/pids_network/exchange/radial.py): evaluating the head-p0 flux at the **corrected** wall-cell state provides a useful pressure check. The unsupported part is the claim that constant positive flux always makes the end of the chunk the binding time.

That can be a reasonable expectation for these initially dry windows. It is not a general property of a restored soil profile with a far boundary, particularly for the soil-gain, depletion and rewetting cases the package includes.

I exercised the existing `RadialRichards` solver with the loam soil from `_dw_coupler`, planar geometry, `r_w=0.1 m`, `r_out=0.12 m`, 12 cells, initial pressure `−0.02 m`, far pressure `−150 m`, `p0=−0.03125 m`, and constant positive flux `q=1e-5` in its planar flux units. Over `0.003472 d`:

- The first accepted step has `Q_cap = −2.00223`, so `q > Q_cap`.
- The last accepted step has `Q_cap = 12.9472`, so the endpoint check passes.
- **18 of 82 accepted steps violate the proposed pressure condition.**

This deliberately draining initial state is a counterexample to the general claim, not a reproduction of the native first-limit windows. T2's check on one dry mock cannot establish monotonicity for other histories.

**Amendment:** accumulate the maximum `q − Q_cap` over accepted steps of the corrected march, with its time, segment/slice and a specified numerical comparison tolerance. Use that interval check for WL admissibility, retaining the endpoint values as diagnostics. This needs no additional native host solves. Apply the same diagnostic to corrected head segments; N2 currently records their pressures but requires only `V_mid > 0` of their contact.

If the package deliberately keeps an endpoint-only gate, label the result “endpoint pressure check passed,” and do not equate it with admissibility over the whole chunk. Distinguish negative, zero and positive fluxes; `q/Q_cap` alone is unsuitable when capacity is zero or negative. Archive the signed margin as well.

**4. High priority: the soil-supply selector is not branch independent for drywells**

The claim in §2.2 that the dry part's per-area advance is unchanged is valid for the channel's separate dry model under the stated boundaries. Even there, the **total** dry-wall gain changes because its weight changes from 1 to `1−w0`; the prepass gain must not be booked as the final gain.

For a drywell, the stronger claim is false. `_contacts_dw` makes every slice seepage at zero, whereas the zero-depth head limit changes the bottom slice to head. A slice that triggered the empty-branch soil-gain test can therefore cease to be a seepage source when the selected branch is evaluated.

The current drywell mock makes this concrete:

- Empty-branch seepage head: `−0.0689655 m`.
- Bottom slice's zero-depth head: `−0.03125 m`.
- A wall-cell pressure between them, for example `−0.0501078 m`, produces soil-to-fill flux under the seepage boundary and fill-to-soil flux under the head boundary, by the implemented Kirchhoff face law.

Thus the selector can discover a source which its own branch change removes or reverses. The second advance can still be deterministic; determinism does not establish the claimed source equivalence. No such mechanism is active in the archived dry-loam windows, whose seepage proposals are zero.

**Amendment:** distinguish a *branch eligibility diagnostic* from a source actually booked in the selected branch. Define which is intended, archive both the empty-prepass and selected-branch slice transfers, and add a drywell soil-gain test where the triggering slice changes kind. T5 covers channels; T8 supplies the drywell externally and does not cover this case. Also test mixed-sign head-slice proposals before treating wet-wall exchange as a single gross fill-to-soil quantity. Signed sums do not preserve gross directional transfers.

Term 3 needs the same distinction: being the target of a full segment is not proof that it receives overflow. A full donor may have no excess or may be draining; the solver may also follow a route through full intermediate targets. Record route eligibility separately from the actual routed rate instead of assigning a physical source rate to a Boolean fullness test.

These observations call for a precise selector contract and cheap tests, not immediate replacement of the network solver. If the initial candidate is intentionally restricted to prescribed-supply dry states, enforce and disclose that narrower scope rather than claiming all-source coverage.

**5. Medium priority: configuration guards must require the correction the candidate relies on**

Section 2.1 requires feedback, layer mapping and lumped contact, but does not require `exchange_correction=True`. The current `Coupler` default is **False**. `_correct` then reports a proposal/acceptance gap without re-advancing the soil at the accepted flux.

A caller satisfying the listed prerequisites could therefore select WL, cap the network exchange, and leave the sub-model advanced under a larger head-driven flux. The registered native constructors already use the correction, so this is a public setting-contract defect rather than evidence that those planned runs would be affected.

**Amendment:** require the needed sub-models and `exchange_correction=True`; require the channel dry-model/entry-gate configuration wherever the stated two-part rule depends on it. Reject unsupported combinations explicitly, with focused configuration tests. Also retain a direct post-correction transfer-agreement check alongside M28: sub-model closure by itself does not prove that its wall transfer equals the network's accepted transfer.

**6. Medium priority: make comparisons and success labels conditional on what was actually run**

Several small changes will make unexpected outcomes interpretable:

- **N3 and reevaluation after halving.** N3 says start state, dt and forcing match C. This holds at attempt 0. N1 also allows later attempts, where the registered pending convention changes the forcing rate. Reevaluate at the retained attempt's actual duration and inflow, and mark N3 unmatched when those differ from C. Do not label such a comparison a contact discrepancy.
- **A3 after schedule divergence.** Assert matching physical start/end times before comparing rows. The specified historical row pairs are valid only while the candidate also takes the same schedule. Later matched-duration chunks already have evolved histories, as the registration correctly notes. Report inflow/capture differences with the exchange comparison.
- **Separate proof from a threshold diagnostic.** M2′ samples two points. “Zero-to-near-zero discrepancy below tol_p on this ray” is supported; mathematical continuity in every interface direction is not established by that measurement. M1′ tests local fill consistency, whereas N2 supplies the additional coupled/admissibility checks.
- **Make exact-zero realization explicit.** N2 allows any positive trial to be a head segment. If success is meant to establish that the *solver realizes* empty-with-supply at zero, add a separate assertion for the supplied, capacity-sufficient channels in N/A. Otherwise the combined pass could coexist with tiny positive retained trials; P8 would miss while the overall label passed. Do not require zero for legitimately ponded or transfer-fed segments.
- **A slow N1 does not contradict F2 by itself.** F2 describes how the host is forced. “Exactly three evaluations” additionally requires identical accepted layer forcing, a constant relevant map, and the predicted Aitken behavior. A missed prediction should trigger examination of those premises, not rejection of F2 without evidence.

**7. Practical pathway**

I would keep one candidate and the present bounded native sequence. The next work should be:

1. **Amend the registration before building its gates.** Fix routed accounting, define eligibility versus actual supply, specify the interval pressure check and correction prerequisites, and guard comparisons against schedule changes. Preserve the original text and reasons in the deviation record.
2. **Build and run the cheap tests.** Add the routed receiver, reclassified drywell seepage, interval-pressure and unsupported-configuration cases to T1–T9. Keep balances independent of the fields used to implement the selector. A failed expectation about the reused solver is a finding; do not silently change that solver to force the test through.
3. **Run I → R → M → N → A as proposed.** Keep the stop rules. If a transition gate fails, settle whether it is a flawed assertion, an implementation defect or a candidate failure before any native stage. No broader exploratory package is needed first.
4. **After a bounded numerical pass, run the already proposed short continuation.** Use common physical endpoints, a tighter interface tolerance, and controlled onset, rain-off and rewetting. Then perform a resolved first-wetting check before the full dry-loam ladder.

The physical comparison should separately measure free-water storage, fringe inventory, soil storage and layer exchange. A pass here would establish a consistent numerical extension of the existing contact on tested states. It would not settle the approximately 20.7 L fringe-inventory scale disclosed in F6, validate recharge accuracy, or make W5 dense/sparse comparisons readable. Continue the independent host-tolerance/event-budget and W5 footprint work on their own merits.

**Verification and scope**

I inspected the registration, current contact/correction/probe routines, network cap and routing implementation, relevant tests, and the previous review integration. The routed-flow reproduction used the actual network solver. The pressure counterexample used the actual Richards sub-model. The drywell sign example used its current slice geometry and implemented face law.

Targeted existing tests: **11 passed, 72 deselected in 18.90 s**, covering routed/full-drywell and link balances, failed-probe restoration, the corrected aggregate reading, and reconstruction of archived W4b-2e readings. No W4b-2w test suite exists yet; no claim is made that the proposed gates pass.

No native ParFlow run or archive write was performed. This review file is the only new repository change; no implementation edit, commit or push was made.
