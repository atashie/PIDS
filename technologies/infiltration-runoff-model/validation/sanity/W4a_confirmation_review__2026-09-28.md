# W4a confirmation review — 2026-09-28

Reviewed `f36e45d`, the revised W4a record and preregistration, changes since `4e578c8`, and the
local H3c/H3d/H5b outputs. Reviewer: Codex. This follows
`W4a_critical_review__2026-09-26.md`.

**Recommendation: accept W4a as a scoped host/sump mechanics gate.** H3d meets the nine registered
criteria; H5b meets its five as implemented and defined in prereg §8. Their clocks, forcing,
meters, restart states and completion checks hold up. H3c remains a failed confirmation, with
its 25 µm miss correctly preserved. The 5% margin was a declared implementation change rather
than a relaxed acceptance threshold.

The remaining findings concern physical interpretation, transfer to W4b/W5, and two implementation
edge cases. They do not invalidate the archived H3d result. In particular, do not promote H5b's
zero **booked** soil extraction to a measurement of zero actual soil-water contribution, or the
observed schedule spread to a transferable uncertainty bound.

**What independently holds up.**

| Gate | Checked result | Review disposition |
|---|---|---|
| H3c | Peak 0.065025192 m; rain 312 m³; return 0; maximum registered cumulative difference 0.323638 m³ | Eight of nine; pond FAIL retained |
| H3d | Peak 0.064303687 m; rain 312 m³; return 0; final network volume 0.108 m³; runoff difference +0.064836 pp; maximum registered cumulative difference 0.247005 m³ | Nine of nine PASS |
| H5b | Minimum accepted sump pressure −0.082262 m; six dry cell events; no rejection; rain 312 m³; outfall 2.987375 m³; final network volume 0.001728 m³ | Five of five PASS under the registered definitions; interpretation limits below |

All **363** new accepted chunk logs pass `phase_complete`. Every checked final pressure,
saturation and overland output exists. Each chunk's initial pressure is bit-identical to the
preceding final pressure. Saved minimum sump pressures and overland volumes exactly match the
PFB fields. Corrected EvapTrans volumes agree with the requested field volumes to less than
9e-18 m³ per chunk. Host and coupler times coincide at every saved boundary; all recorded network
inflows are nonnegative. No rejected rows are hidden in these runs.

The recorded host/coupler residual gaps reproduce: approximately 4.1e-14 m³ (H3c), 1.1e-14 m³
(H3d), and 2.0e-11 m³ (H5b). These are strong interface-accounting checks. Physical residuals
are the separate, larger quantities reported in the record; the tiny interface gaps must not
be described as the physical mass-balance accuracy.

**1. Medium priority — `soil_extraction = 0` is a policy diagnostic, not an independent water-origin meter.**

The counter in `network/pids_network/sidecar/coupler.py:221–223` increments only when the final
rejection rung still trips, using `max(drain * dt * area - starting_pond * area, 0)`. With the
pond-only policy, drain never exceeds starting pond, so this expression is zero by construction.
It also stays zero for any soil contribution that does not cause a pressure trip. Calling this
quantity an upper bound on actual soil-water extraction is not generally justified: infiltration
and lateral fluxes can consume starting pond during the same interval as the prescribed sink.

The new data demonstrate the distinction. At H5b's two dry-out chunks, the sump's top-cell soil
water changes as follows, summed over the three cells directly from saturation outputs:

| Chunk | Start [d] | Prescribed drain volume [m³] | Change in top-cell soil water [m³] |
|---|---:|---:|---:|
| 48 | 0.305766 | 0.000570059 | −0.000013447 |
| 112 | 0.805593 | 0.001271773 | −0.000011984 |

The prescribed drains equal the starting ponds. The top cells nevertheless desaturate, losing
about **25.4 mL** of soil water across those two intervals, while `soil_extraction` remains zero.
This does **not** establish that those 25.4 mL entered the network: they could leave through
other cell faces. It establishes that the zero counter does not measure that partition. The
small pressure excursions and absence of the former million-metre collapse are persuasive
evidence of improved numerical behavior in this tested configuration.

Keep H5b's registered PASS, but describe the conclusion as “no severe pressure collapse under
the pond-only policy in the lined, 1 m loam two-pulse test.” Rename or clearly define the counter
as requested drain exceeding starting pond on an accepted trip. A physical zero-soil-capture
claim needs a local flux balance or a counterfactual that separates drainage from redistribution.
This matters when W4b drops the liner in dense mode: the competition with infiltration changes.
The −10 m threshold is a severe-collapse detector, not a surface-water provenance test.

**2. Medium priority — the observed schedule sensitivity is real, but its mechanism and uncertainty bound remain unestablished.**

The within-storm agreement reproduces. Evaluating the piecewise-linear cumulative curves on the
union of their saved times up to 0.6 day gives maximum differences of 0.009974 m³ for H3c–H3d
and 0.018449 m³ for either comparison with H3. The registered H1-grid comparisons also reproduce.

However, H3c–H3d's final runoff difference is **0.123394 m³**, while their total spill difference
is only **0.001748 m³**. The corresponding soil-storage difference is **−0.119486 m³**. It is
distributed across the domain: −0.059939 m³ is in the right half, opposite the sump, and
−0.053546 m³ is in rows 0–17, upstream of the sump at row 19. These are direct final-field
differences, using `0.43 * (S_c - S_d) * layer_thickness * cell_area`.

This spatial evidence suggests a substantial domain-wide response to the host's time-step and
restart schedule. It does not isolate the mechanism, but it argues against restricting the
candidate explanations to local spill lag and concentrated downstream infiltration. The record
should add host temporal discretization/restart effects to that list.

Also narrow the timing language. The table uses the first **H1 reference interval** after rain-off,
not one common host chunk. H3c's first recession chunk ends at 0.605595 day; H3d's at 0.605329.
Their following chunks still discharge 0.015043 and 0.041008 m³, respectively. “The entire spread
is made in the first chunk” and “the recession tails are identical” are too literal for these
saved series. Most of the spread develops around rain-off; small subsequent differences remain.

The ±0.05 pp / ±0.12 m³ figures are descriptive scales from these realizations, not a measured
error bound for different storms, grids, layouts or seasons. H3 also differs from H3c/H3d in
drain policy, nominal scheduling and slightly in forcing, so the three-way comparison is not
a pure chunk-length convergence study. Before interpreting small feature benefits in W4b/W5,
register matched featureless controls driven with each represented run's exact chunk schedule,
plus a refinement check around rain-off. This need not hold up the present mechanics gate;
it should hold up claiming numerical resolution of an effect comparable to the schedule spread.

**3. Medium priority for transfer — the 5% margin is validated here, not a general enforcement of the pond bound.**

H3d has a measured margin of 0.696 mm beneath the 65 mm criterion. That is sufficient for this
run. The rule still predicts future inflow using `Q_hat + max(Q_hat - Q_prev, 0)`
(`coupler.py:106–124`), then applies a minimum duration and rounds to the nearest host quantum.
It has no rejection condition for exceeding the pond bound. The predictor also uses differences
between chunk-average rates without accounting for unequal averaging durations, including short
switch-clipped chunks. A 5% factor is therefore an empirical reserve, not a proof of a bound
under arbitrary rising or pulsed inflow. The minimum duration can exceed the requested adaptive
cap at sufficiently high inflow.

Keep the literal pond diagnostic in every new geometry and forcing case. State that the margin
was selected from H3c and confirmed by H3d at 1 m; its adequacy at 0.25 m remains a prediction.
If future work requires the bound to be enforced rather than assessed, define a pond-violation
rejection/shortening policy, including what happens when the minimum step is reached.

**4. Medium priority, provenance — rejected runs retain outputs but overwrite their source inputs.**

The rejection path correctly gives output runs distinct names and restores the host state.
The source filename remains `src<chunk>.pfb` for every rejection of that chunk
(`parflow_host.py:458–460`), so a changed drain overwrites an earlier run's input file.

The native rejection test reproduced this: `c0002a0` and `c0002r1a0` both refer to `src0002.pfb`,
but their raw applied-source outputs sum to −3.0841384 and −1.5420692 m³, respectively. The
earlier source input no longer describes the earlier run. The saved EvapTrans outputs preserve
evidence of what was applied, so this is not a lost-output or state-rollback failure.

Include the rejection index in the source filename and retain its reference with each accepted
or rejected row. H3c/H3d/H5b have no rejections, so their provenance is unaffected. This is a
small fix to make the tested recovery path fully auditable before it is used in W4b.

**5. Low priority, clock contract — event snapping assumes events lie on the host quantum.**

Clipping is followed by nearest rounding. With the current code, a mock using the real 1e-6 day
quantum and a rain switch at 0.0250004 day takes a chunk from 0.025000 to 0.025001 day and keeps
rain on across the switch. At unit rain on unit area it books 0.025001 m³ instead of 0.0250004.
Thus “no chunk crosses a forcing switch” requires a representable-switch precondition.

All registered confirmation switches and end times satisfy that precondition, so their exact
forcing checks stand. Validate event times against the quantum or normalize them once with a
documented forcing policy; reject incompatible inputs rather than silently crossing an event.

**Scope of the next package.**

The previously identified H4 limitations remain correctly deferred, not experimentally resolved:
far-field sampling and state feedback, finite-network availability capping after radial-state
advancement, and the proposed-versus-accepted exchange discrepancy. Make the finite-volume
consistency check a prerequisite to interpreting W4b's two-storm validation, as the revised plan
now proposes. No further repeat of H0/H1/H2/H4 is indicated by this review.

**Validation performed.**

Audited all 116 + 120 + 127 new chunk completions, raw meters, pressure minima and restart
continuity; recomputed curve comparisons and the spatial storage diagnostics above. Checked
the construction changes and preregistered criteria against code and saved summaries. Ran the
targeted host/sidecar suite: 24 pure tests passed, then both native ParFlow integration tests
passed, including the rejection/restore test — **26 tests passed in total**. Native MPI initially
could not open local sockets inside the sandbox; the approved rerun outside it passed. The
two physical integration tests wrote only to a separate temporary review directory.

No confirmation experiment was rerun or overwritten, and no production code or original record
was modified for this review. The recommendation is to close the scoped W4a mechanics gate,
correct the interpretations above, and carry the identified transfer checks into W4b/W5.
