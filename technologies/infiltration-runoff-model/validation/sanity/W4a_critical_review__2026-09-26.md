# W4a critical review — 2026-09-26

Reviewed commit `4e578c8`, the original preregistration at `86cfc3f`, the current preregistration and
experiment record, the host/driver/coupler implementation, and the local outputs in
`~/parflow-runs/w4a/`. Reviewer: Codex.

**Recommendation: keep W4a open.** H0, H1, H2 and H4 support their registered, limited claims.
H3 fails the original pond bound; H3b fails its amended return criterion and changes the forcing.
The return is caused by inconsistent duration accounting, not the reported isolated network-filling
event. Correct the clocks and forcing schedule, then run a separately registered H3 confirmation
before treating the spill gate as closed. These findings do not establish that kinematic routing
must be abandoned; they do prevent the present “PASS on substance” from serving as gate closure.

**1. High priority — the original H3 threshold was 65 mm, not 68.5 mm.**

The preregistration §4, both at `86cfc3f` and today, says
“the sump pond never exceeds d_s + one chunk's inflow (≤ d_s + 0.3 d_s).” That numerical limit is
0.065 m. The implementation adds another chunk's rain to the acceptance bound
(`parflow/cases/w4a_host_gates.py:213–221`), and the record retrospectively calls that larger bound
registered (`W4a_parflow_host_gates__2026-09-25.md:18,113`). Deviation 1 explicitly leaves §4's
criteria unchanged. Deviation 2 registers a larger bound for **H3b**, after H3 has landed; it does
not make that H3's original criterion.

| Realization | Applicable pond bound | Observed peak | Assessment |
|---|---:|---:|---|
| H3, original §4 | 65.000 mm | 68.702 mm | Miss by **3.702 mm**, not 0.2 mm |
| H3b, deviation 2 | 68.4885 mm, rounded to 68.5 in prose | 65.330 mm | Pass amended pond bound; return criterion fails |

H3b also exceeds 65 mm by 0.330 mm, so saying the adaptive rule “holds the pond at the rim plus
0.3 d_s” is stronger than the data. A previous-chunk inflow estimate is not a strict bound on a
rising next-chunk inflow. The preregistration explicitly defines W4a PASS as H0–H4 meeting their
criteria, and both `H3.json` and `H3b.json` contain `pass_: false`. Preserve these failures, name
any revised bound prospectively, and separate engineering acceptance from registered success.

**2. High priority — the 48 mL return exposes two different simulation clocks.**

`ParFlowHost.run_chunk` rounds `dt` to 1e-6 day (`parflow_host.py:385`), then uses that duration to
advance the host and calculate `removed`. `Coupler.run` retains the original floating duration
for the network, rain, spill, capture reconstruction and its clock (`coupler.py:103–172`).
Consequently an adaptive chunk transfers different volumes on the two sides of the interface.

This is directly reproducible without another ParFlow solve. I replayed the archived H3b sump
ponds and storage/runoff increments through the existing Coupler, with the host's existing
`removed = max(-top, 0) * rnd(dt) * area` calculation:

- The replay reproduces **0.00004813584690732675 m³** return, exactly the saved result.
- The network first fills at zero-based chunk 11. Overflow starts at chunk 22 and occurs in
  **40 chunks**, not one shortened chunk that first fills the segment.
- **29 chunks receive negative network inflow**, totaling −0.00003047234301666382 m³.
  This blocked, non-exchanging network should not receive negative sump capture.
- Keeping the same archived pond sequence but calculating removal with the coupler's `dt`
  removes the return entirely: **0.0 m³**. Remaining negative inflow is floating arithmetic
  noise, totaling −1.9e-17 m³. This isolates the accounting mechanism; it is a replay diagnostic,
  not a replacement physical experiment.

For a full network with drain zero and spill greater than rain, the reconstructed capture is
`(spill - rain) * (dt_host - dt_coupler) * area`. It should be zero. Rounding makes it alternate
between positive and negative values, feeding false capture and return into later chunks.
The saved host and coupler ledgers differ by **0.00102574 m³**, and end times are respectively
0.900030 and 0.900028 day. Small global residuals do not establish exact interface conservation.

Choose the representable duration **before** advancing either model or constructing fluxes,
and use it everywhere. Test adaptive durations with a host that quantizes time, a full blocked
network, and nonzero spill; require nonnegative capture and matching interface volumes.
Do not merely add a tolerance to `return == 0` to hide this defect.

**3. High priority — H3b is not a controlled comparison against H1.**

The storm-crossing chunk runs from **0.5999768887 to 0.6055730389 day**, with rain held at its
start-of-chunk value. Rain therefore continues about **8.03 minutes** beyond the intended switch.
The coupler books 314.897980 m³ against the intended 312 m³, an excess of 0.929%.
The registered network capacity plus final sump storage is only about 0.258 m³; the extra rain
is over eleven times that quantity. Normalizing each result by its own rain total does not
make the nonlinear infiltration/runoff histories comparable.

The record discloses this, but postpones correction to W4b and attributes most of the change
in runoff fraction to the longer storm without a matched-forcing control. That attribution
remains a hypothesis. `dt_h_fn` selects a nominal interval length; it does not truncate a chunk
at a forcing event (`w4a_host_gates.py:202–204`). Snap the canonical clock to rain switches and
the final time, assert the integrated forcing, then confirm the adaptive spill result. Fixing
the rounding issue in finding 2 alone will not fix this separate scheduling issue.

**4. High priority for W4b readiness — H5 demonstrates a failure mechanism, not a safe production drain.**

The host books requested negative flux as removed water (`parflow_host.py:429`) even when the
surface dries and the sink takes subsurface/compressibility water. That behavior differs from
MockHost, which limits removal to available pond water. Thus the passing mock round-trip tests
cannot establish that the ParFlow drain captures only surface water.

Zeroing Q̂ after a dry-out limits the next prediction; it neither rejects the bad chunk nor
undoes its pressure field or the water credited to the network. Nor does it bound damage over
repeated wet/dry cycles. The network-capacity cap bounds destination capacity, not available
surface water. In H3 the small blocked segment fills early, after which the drain largely turns
off, so that experiment does not exercise sustained drainage through rain-off. H5 deliberately
uses a different, three-times drain and cannot certify the normal rule through that transition.

Before W4b interprets captured water physically, exercise the actual production drain with a
network that remains able to accept water through an abrupt inflow decrease and repeated pulses.
Predeclare an acceptance and recovery rule for dry-outs/pressure collapse, such as rejecting
and retrying a chunk with a smaller drain or duration. A pressure flag alone is observational.
If the chosen policy accepts soil-water extraction, identify and book it as such rather than
calling all requested removal sump capture.

The specific-storage explanation is substantially supported, but its formula in the record
omits saturation. The installed ParFlow source (`nl_function_eval.c:471`) uses
`Ss * cell_volume * Δ(pressure * saturation)` at unit density. On H5 chunk 1, the reported
residual is −0.001839615 m³ and this storage increment is −0.001839728 m³; their difference is
1.13e-7 m³. Report soil water and this storage term separately, retaining the soil-water
residual as a physical warning. Over all H5 chunks the corrected residual is −0.004776 m³;
including the term does not eliminate every numerical residual.

**5. Medium priority — H4 passes the source-handoff test, with important limits on transfer to W4b.**

The 1.736486 m³ delivery, −0.0473% host residual, no retries, negative maximum kernel pressure,
and −0.201502 far/wall ratio reproduce. The far-field influx corresponds to about **0.350 m³**
in sub-model wall-area units. Because the sub-model is a flux evaluator outside the host
ledger, this is not an additional 0.350 m³ global mass leak. It is evidence of state feedback;
neither its sign nor closed ledgers establish the sign or magnitude of intake bias.

H4 directly advances a radial model at fixed wall head and injects the full flux into the host
(`w4a_host_gates.py:247–255`). It does not run Coupler's finite-storage network, drying/rewetting
wall boundary, or availability-capped exchange. In the production loop the radial state is
advanced first and the network may subsequently cap the delivered exchange
(`coupler.py:113–120`; `solver.py:94–96`). There is no corresponding correction of radial state
when that cap binds. A closed host/network ledger will not detect this state inconsistency.
Carry proposed versus accepted exchange and their cumulative difference into a finite-volume
coupling check before relying on two-storm results.

Also preregister the far-field sampling weights as well as its location. `psi_kernel` takes an
unweighted mean over 12 layers with very different thicknesses. From the final saved H4 field,
the current average is **−0.72155 m**, whereas thickness weighting yields **−0.91903 m**.
Neither is automatically the correct boundary state, but the choice materially changes it and
can depend on vertical refinement. The selected source band is actually **0.514985 m** thick,
not exactly 0.5 m. Freeze the sampling/placement rule and a selection criterion for the proposed
far-field sensitivities before comparing them with validation targets; carry a held-out check.

**6. Medium priority — preserve meter validity checks, and distinguish raw from corrected EvapTrans.**

`read_frame` returns `None` for a missing `overlandsum`, which `run_chunk` silently converts to
zero (`parflow_host.py:315–324,423`). All 484 archived chunk endpoints have this output, so this
does not invalidate their reported numbers. It is a regression risk for W4b: a missing required
meter must invalidate the result, rather than look like measured zero runoff. The driver also
allows H1 to pass without a finite H0 overhead comparison when H0's summary is absent.

The raw EvapTrans sum uses nominal volume, as reported, but the saved three-dimensional field
can be corrected **per layer** before summing:

`actual_volume = sum(evaptranssum[k,j,i] * thickness[k] / nominal_DZ)`.

Applying that correction to every saved source output gives −0.108000 m³ (H3), −0.107994018 m³
(H3b), +1.736486384 m³ (H4), and −0.729865792 m³ (H5), agreeing with requested EvapTrans volumes
to floating precision. The 62.5 factor applies to the 2 mm top layer, not every source band.
Retain this corrected applied-source diagnostic; it confirms application of the requested sink,
not that its water came from the pond. Update the record's §2, which still describes the void
OverlandFlowPFB construction and an uncorrected EvapTrans-based ledger.

**7. Interpretation and reporting corrections.**

- **H2's ratio is not 84% capture efficiency.** Edge loss / pond = 2.581169 / 3.062658 = 0.842787.
  The pond exceeds the edge loss. H2 soil-water gain is 188.874730 m³ versus H1's 189.333875 m³,
  a **0.459146 m³ reduction**, consistent with reduced infiltration. Including the 0.006240 m³
  rain difference and residual difference closes the comparison. Replace “capture 84% of the
  edge loss” and the confused sign discussion with this balance. Attribution to particular
  downstream cells needs a spatial comparison.
- **Runoff fraction is not a hydrograph comparison.** The 0.048/0.185 pp figures compare total
  event runoff fractions. They do not test peak discharge, timing, or hydrograph shape. Narrow
  the claim or compare the saved time series on a common time/forcing basis.
- **Runtime causality is overstated.** H0/H1 establish acceptable net overhead for this case.
  They do not isolate eight seconds of process-startup cost. Comparing H1 with H2 also changes
  the sump, liner, roughness and field representation, so it does not establish that reducing
  MaxStep costs nothing. Keep the measured timings, drop those causal claims.
- **Several small numerical descriptions need correction.** H1's maximum absolute chunk
  residual is 0.002001 m³, exceeding the stated 1e-3 m³. Across all dry-out sump cells, H5's
  saved top pressures span approximately −1.1675e7 to −129.93 m, not the stated range.
  H4's “end” mean −0.730915 m is the last chunk's start; its final mean is −0.721546 m.
  Its measured first radial cell is 2.0474 mm, slightly above the plan's literal ≤2 mm rule;
  record that construction discrepancy without treating it as a demonstrated accuracy failure.
- **Correct the deviation timestamps and code provenance.** The written 18:50/19:05 timestamps
  disagree with commits at 18:41/18:51 and affected outputs at 18:42/18:52. The commit ordering
  supports changes preceding those affected completed runs, but the prose times do not. The
  opening code list should include `65dedfb` and `009d50f`, which implement the construction
  actually used, rather than only the earlier adapter commits.

**Checks performed and next action.**

Recomputed H0's two fractions from its pressure/saturation/overland outputs; both phases complete.
Audited all **484** accepted H1/H2/H3/H3b/H4/H5 chunk logs with `phase_complete`; none incomplete,
and every final pressure, saturation and overland output is present. Recomputed saved ledgers,
duration differences, H4 final pressure averages, corrected EvapTrans volumes, and H5 pressure
and specific-storage diagnostics. Replayed H3b with and without the duration mismatch as above.
The targeted host/sidecar suite passed **16 tests**, with the native ParFlow integration test
skipped because `PARFLOW_DIR` was not set for that test invocation. No new physical experiments
were run, and neither experiment outputs nor production code were changed for this review.

Retain H0/H1/H2/H4 as useful completed evidence. Correct the shared duration and event schedule,
add the conservation/validity checks, and register a corrected adaptive H3 confirmation in a new
output directory with explicit pond/return criteria and identical forcing. Establish the normal
drain's rain-off behavior and finite-volume exchange consistency before W4b results are used
to accept the represented model. No broad repeat of the featureless G0 matrix is indicated.
