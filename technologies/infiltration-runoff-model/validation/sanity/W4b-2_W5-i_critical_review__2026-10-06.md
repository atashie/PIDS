# Independent review: W4b-2 and W5-i (2026-10-06)

Reviewed at `9c65eb5`: both records, their registrations and deviations, the case drivers, relevant host/coupler/sub-model code, and selected archived JSON/NPZ/native-run metadata under `~/parflow-runs/w4b2` and `w5i`. Archives were read only. No new ParFlow simulations were launched. The 53 tests in `network/tests/test_w4b2.py` and `test_w5i.py` passed in 2.70 s. This review does not independently validate every native reference or every new M5 implementation detail.

The registered verdicts stand: **W4b-2 does not pass; W5-i supplies no readable dense/sparse comparison.** The records correctly retain failed gates and label post hoc results. Stopping the expensive runs was reasonable. The useful progress is identifying transfer limitations; it does not yet support adopting the proposed fringe law or no-flow sparse contact, or advancing to production sweeps.

**1. W5's network-delivery comparison changes the accounting boundary between modes. Resolve that before treating its error as a spatial-resolution error.**

See `w5i.py` `strip_cfg`, `supply_fn`, and `readings`, and W5 prereg §2.2–2.4. Dense mode rains onto open host top cells and captures ponded water into a capacity-reduced network. Sparse mode supplies the trench fraction directly to a full-capacity network. These are materially different transient intake/storage constructions, even if both have correct total rain and eventual full capacity.

For S2, per metre of strip:

- Sparse direct supply is fixed by construction: `39 × 0.25 × 0.5 × 0.05 = 0.24375 m³`, or **243.75 L**.
- The completed dense run reports **24.19755 L** of network delivery, all subsequently exchanged into the host.
- The sparse metric is capture + supply − return. To fall below the dense value's 10% upper limit, **26.61730 L**, sparse would need at least **217.13270 L of return**, even with zero capture.

This is an accounting constraint, not a prediction of a completed sparse run. The dense run failed its balance gate, and sparse never completed. Nevertheless, fixing the interface solver alone does not make these two network-entry meters represent the same physical boundary.

An independent reading of the dense final pressure/saturation fields gives **158.989 L of storage gain in the channel-footprint top cells**. Those cells have **208.191 L** of aggregate capacity assigned to them by M26. Their storage is outside dense `N_d`; sparse trench rainfall enters `N_d` immediately. This diagnostic is subject to the dense run's failed books, but exposes the accounting distinction directly. Simply adding the top-cell storage to `N_d` is not a complete correction: lateral transfers through those cells must also be accounted for.

Keep the original W5 verdict. For the next registration, define a common physical trench-footprint control volume, with top storage, network/pending storage, external intake, soil exchange and return counted once. Report the legacy `N_d` as a construction-specific diagnostic. If literal vessel entry is the desired target, require equivalent intake dynamics in the two modes and treat their present difference explicitly as a closure error. Preserve runoff and soil-water outcomes as additional metrics; do not obtain agreement by changing only the label of delivery.

**2. Sparse mode still has the surface-routing distortion the plan warned about. Its failed loop is not the only obstacle.**

The generated `HostConfig.slope_fields()` sets zero slope at every sump. Direct construction checks give:

| Quantity | Dense | Sparse |
|---|---:|---:|
| Surface area assigned to pits | 24.375% | **97.5%** |
| Mean prescribed y slope | −0.015125 | **−0.000500** |

The physical trench footprint occupies 24.375% of this field. Scaling porosity, conductivity and rainfall does not undo the sparse surface's conversion into a chain of pits. Most water must move through the explicit spill/return logic rather than the original sloping-soil routing. The mean slope above is a construction diagnostic, not an inferred effective runoff coefficient.

Before another full S1, use a short surface-routing test with controlled infiltration to compare ponding, travel time, overflow and the outlet hydrograph. A usable sparse closure needs a stated way to retain the non-channel surface's routing. Otherwise a converged sparse run can still have the wrong partition.

W5's claim that S2 gives zero partition in *both* modes is untested: only dense and its featureless control completed. The suggested `1.0 m/d × 0.05 d` replacement supplies **50 mm**, exceeding the stated **29.4 mm** channel capacity. It may remain non-filling through infiltration, but capacity alone no longer establishes that. Screen candidate storms for both measurable runoff and non-filling behavior before registering them.

**3. The own-cell far-field diagnosis is plausible, but the archive does not isolate it; a no-flow boundary is a new physical closure.**

The partial sparse directories confirm 24 native host evaluations in chunks 0–8 of S1 and 0–15 of S2. They then contain only four evaluations for S1 chunk 9 and two for S2 chunk 16. The trailing chunks have no archived acceptance status; their smaller counts do not establish a successful exception to the preceding pattern. The record should distinguish completed chunks from started ones.

Neither partial sparse directory contains a coupled result, iterate archive or checkpoint. `w5i.coupler` leaves `archive_iterates=False`, and the driver saves its coupled summary only after `c.run` returns. Native decks establish expensive repeated attempts, but cannot by themselves identify the limiting interface component or prove that the last evaluated iterate failed the tolerance. The statement “the cause is” the own-cell far field exceeds this evidence. Direct supply, very dry soil, host tolerance, relaxation and the coupling geometry also differ from the completed dense run.

For the next short sparse replay, persist per-iterate residual components, proposals/accepted exchange, relaxation weights and a restart checkpoint incrementally. The earlier W4b-1d-diag work already established why this matters. Diagnose the first failed chunk rather than paying for another full failed event.

No-flow at a midpoint can be justified by reflection symmetry of the complete local problem. Equal channel spacing does not establish that symmetry along this finite, sloping, spill-connected field. Nor is a cylindrical annulus's entire outer boundary automatically the same boundary as the plane halfway between contour trenches.

If tested, register no-flow as a separate candidate: define its represented soil volume, initial state, response to host rain/vertical redistribution, and relation to host storage. Sub-model storage is currently diagnostic, not an additional physical reservoir. Removing the host boundary feedback can leave that diagnostic state out of step with the soil receiving rain and exchange. Better convergence alone would not validate it. First compare on a genuinely symmetric small cell, then test a downslope/asymmetric case.

**4. V4's close total recharge hides a substantially biased construction contrast.**

The reported RC recharge errors are reproducible. But the corresponding RC-minus-free-outlet increments are:

| Case, L1 | Represented increment | Reference increment | Relative overestimate |
|---|---:|---:|---:|
| Clay dry | 1.11458 m³ | 0.89720 m³ | **24.23%** |
| Clay wet | 0.96975 m³ | 0.77760 m³ | **24.71%** |
| Loam wet | 1.06125 m³ | 0.91810 m³ | **15.59%** |

These remain post hoc diagnostics from unreadable runs. Also, the RC/free-outlet contrast changes both the drywell and subsurface boundary conditions, as the registration correctly states; it is not an isolated drywell benefit.

The free-outlet recharge deficits are **150.7–202.2 L**, while their represented global balance residuals are **3.7–21.1 L**. Tighter tolerance is worth testing, but these recorded residuals do not explain most of that discrepancy. A water-balance residual is not a bound on individual pathway errors, so this is not proof of tolerance insensitivity either.

Before expanding M5, compare the free-outlet reference and representation through an event budget: outlet and surface export, soil recharge, top-cell/network storage and their timing. Diagnose the low free-outlet recharge alongside the V8 open-trench over-delivery. RC's close total recharge is encouraging endpoint evidence, not sufficient evidence for accurate intervention contrasts or wall pathways.

**5. V8's gap-period budget supports a storage/outlet hypothesis, not exclusion of the contact or a demonstrated fringe remedy. N also does not exonerate M26.**

Independent integration of the L2 archived series over 0.3–0.5 d reproduces:

| Network budget | Open | Blocked |
|---|---:|---:|
| Storage change | −19.491 L | −10.508 L |
| Delivered inflow | +9.523 L | +7.401 L |
| Wall exchange, positive into soil | −1.572 L | +2.153 L |
| Outlet export | 30.587 L | 0 |
| Overflow returned | 0 | 15.756 L |

Thus direct net wall loss is small during this gap. The blocked chain's level-pool geometry and missing fringe are credible contributors. But a net budget does not isolate the effect of the wall law on the preceding storm inventory, spatial heads, or gross opposing fluxes. The open case additionally depends on its outlet construction. “Not on the contact's pathways or on clay” is too strong.

A bounded next test is a controlled drain-down with prescribed initial inventory and no capture, using a resolved reference with its free-water/fringe inventory partitioned on the same geometry. Separate blocked overflow from open outlet drainage. Then test any derived retention/head law for conservation, geometry consistency and rewetting before rerunning V8. Do not add fringe capacity on top of a total capacity that already includes it without redefining the storage contract.

The L1/L2 agreement is useful two-level insensitivity on the reported observables. It is not a general temporal-convergence demonstration, particularly with flagged chunks. The open CQ windows remain roughly 29–34% high despite a successful ratio.

For N, the readable L1 arrest is **16.78% below** its reference (12.220 L), albeit inside the registered band. Its deficit is established by rain-off. That does not identify the cause. M26 changes the volume-to-head relation even below capacity; “N is non-filling, and the deficit is not M26's” repeats the causal exclusion corrected in the W4b-1i review. At the same network inventory, M26 raises head by approximately **0.1487 mm per litre of inventory** relative to the original 0.210 m³ capacity law. This algebraic comparison is not a counterfactual effect estimate, but shows why non-filling does not switch M26 off.

**6. Repair and qualify the numerical meters before relaxing gates or scaling up.**

The inactive-slice relative closure has a genuine normalization problem. Replace it with a documented absolute-plus-relative criterion, including the far/source terms and conversion to physical volume. Archive the numerator and scale per slice as well as their physically weighted aggregate. Removing the entire closure check post hoc does not verify closure during active exchange. The FO channel cases also have relative failures, so the repair should cover both radial and stacked models.

The tighter host tolerance is supported by earlier experiments and the new N reference rerun. It is a **candidate remedy on these transferred decks**, not an already measured guarantee that V4 or W5 will become readable. Run one short featureless/coupled pair at both tolerances, check the actual observables, and verify that the sub-model gate also passes.

Choose balance tolerances against the smallest decision-relevant metric, with an explicit physical area for any absolute floor. On the current W5 strip, 10% of dense S2 delivery is only **2.420 L**. A 2 L balance floor already consumes most of that scale; adopting 1% of the 1 m³ rainfall would permit **10 L**, over four times the allowed delivery difference. Global closure alone cannot guarantee a pathway metric's accuracy. Tightening solver tolerance also cannot be presumed to cure the dry-soil interface flags; the previous clay diagnostic showed these can persist.

**Practical order for the next work.**

1. Keep the scoped baseline and both current verdicts unchanged. Correct the causal exclusions, started-versus-completed chunk counts and untested sparse-zero-runoff statement.
2. Make short numerical probes interpretable: dimensional closure meters, incremental interface diagnostics/checkpoints, and one measured tolerance sensitivity on the failing host geometry. Stop early on repeated unresolved interface failure.
3. Resolve W5's common accounting boundary and surface routing on a small strip/unit cell. Test any no-flow contact as a separate closure with a defined physical domain. Do not launch seasons or sweeps on either mode merely because sparse is unavailable; dense at this geometry has not cleared its construction gate either.
4. Use the existing V4/V8 open-case archives to diagnose export and recharge contrasts; run a bounded storage-law experiment before adopting a fringe modification.
5. Only then rerun a discriminating dense/sparse pair, demonstrate sufficient communication accuracy within each mode, and assess spatial/closure differences. Profile and batch the lumped wall models after selecting the closure. The measured 1,200/1,449 s wall-model cost is useful evidence for this strip; it does not establish that all future field geometries or seasons have the same bottleneck.

The x-invariant strip reduction is a sensible economy for the deliberately uniform plane. Its exact symmetry does not validate heterogeneous fields, collectors, convergent terrain, or the sparse closure. The next useful deliverable is a small, conservative and interpretable comparison that resolves these distinctions, rather than a larger run set with the same ambiguities.
