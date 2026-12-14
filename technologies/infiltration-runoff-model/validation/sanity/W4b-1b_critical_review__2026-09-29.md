# W4b-1b critical review — 2026-09-29

Reviewed commit `9d786d3`, the pre-registration, implementation, 13 coupled/control pairs in
`~/parflow-runs/w4b1b`, and the resolved fields and velocities in `~/parflow-runs/fo6_long20`.

**Recommendation: retain W4b-1b as a failed diagnostic package. Accept the flat-box mapping improvement,
the reported pad convergence failure, and the existence of a persistent mixed saturated/unsaturated store.
Do not yet register the proposed outlet rule, 0.476 storage target, or “V3 converged except for noise” interpretation.**
There are reproducible errors in the sign, units, partition, and causal interpretation. The proposed
within-chunk feedback is a useful experiment, but is not yet an established remedy for the observed discrepancies.

## 1. HIGH — the mapping still lacks the elevation transfer needed by the sloping host

The E tests remove the actual terrain: `_chain_on_hydrostatic_host` sets `sx=sy=0` and removes the pad/toe.
They establish equilibrium for contacts at matching elevations. They do not establish equilibrium for the
terrain-following grid used by every coupled run.

`Coupler.contacts` (`network/pids_network/sidecar/coupler.py:262–273`) compares the ring's pressure in the
same **local-depth layers** with the fill's pressure. `_off_wet` and `_off_dry` account for partial-layer
midpoints, but there is no correction for elevation differences between the ring and the network axis.
The same layer index at different elevations does not represent the same horizontal contact.

A manufactured extension of E1 exposes this directly:

- Half-full pad geometry, loam, common water-table elevation, cross-slope 0.05.
- Network axis elevation is the datum; set host pressure to
  `centre_depth - 0.325 - 0.05*abs(x-xc)`.
- The existing ring columns lie 0.01875 and 0.03125 m above that datum, an average of 0.025 m.
- At common total head, after the same 60-chunk relaxation, the layer mapping produces
  **+0.156331 m³/d** of chain-scaled wet exchange; dry exchange is zero. Physical equilibrium requires zero.

This is a controlled mapping diagnostic, not a prediction of how much an elevation correction will change
V2b. It is enough to invalidate “not a mapping error” and “the fix is not the wall physics any more.” The
missing elevation term is also larger than the 6–10 mm late-storm pressure difference used to motivate the fix.

ParFlow explicitly includes the topographic gravity term in subsurface Darcy fluxes when TFG is enabled;
this is not merely a plotting coordinate. See the official
[TFG documentation](https://parflow.readthedocs.io/en/latest/keys.html) and the installed
`nl_function_eval.c:726–815`. Additionally, the sump construction zeros both slope fields, which also changes
these subsurface terms; a surface-capture explanation needs to separate that intervention from the drain rule.

**Before the next validation:** define a common elevation/potential for each contact, and add a sloping
hydrostatic gate using the host's discrete slope convention. Passing a saturated annulus conductance test
verifies that annulus; it does not validate the reduction of a sloping, partly unsaturated wall to two means.

## 2. HIGH — the proposed 0.476 storage target double-counts the toe and has no defined observation operator

Record §6 and the closing verdict say
`0.739 = 0.425 free water + 0.313 fringe + 0.051 toe`.
That sum is 0.789. The positive/negative-pressure split already includes the toe.

Recomputed directly from the archived 400-cell fill mask, using the original theta-rise definition and
`S_drain = 0.11406633527664217 m³`:

| Time | All fill, ψ ≥ 0 | All fill, ψ < 0 | Upstream ψ ≥ 0 | Upstream ψ < 0 | Toe total | Total retained |
|---|---:|---:|---:|---:|---:|---:|
| 0.9 d | 0.425402 | 0.315088 | 0.379879 | 0.309947 | 0.050663 | 0.740490 |
| 2.1 d | 0.425402 | 0.313122 | 0.379879 | 0.307981 | 0.050663 | 0.738523 |

All entries are fractions of `S_drain`. A disjoint three-part partition at 2.1 d is therefore
**0.379879 upstream saturated + 0.307981 upstream under suction + 0.050663 toe = 0.738523**.
The toe itself includes 0.005141 under suction; it is not wholly saturated.

Consequently **0.425 + 0.051 = 0.476 is not a valid target**. Nor is water described as being *below* the table
an “above-the-table fraction.” Even replacing 0.476 with 0.425 would be premature:

- The reference observable is theta rise from its initial field, classified by the current cell pressure sign.
  It is not automatically identical to the network's effective-porosity-times-water-depth store.
- The network chain excludes the toe row (`w4b_ladder.chain`, FO rows 0–18), whereas the reference mask includes it.
  Its capacity was calibrated to the whole reference store. The control volume and normalization must be explicit.
- A pressure-sign classification of whole cells is not a subcell free-water-volume calculation.

The layer means in the record also locate the upstream mean water table at about **0.1875 m** depth:
pressure −0.03128 at depth 0.15625, +0.03122 at 0.21875. The stated mean depth of 0.16 m does not follow
from that profile. The level varies by row.

**Before deciding the storage contract:** define how a represented state maps to the same reference volume,
initial baseline, and spatial mask. Keep total retained storage visible even if a narrower observable is
registered prospectively. Omitting about 0.31 of capacity is consequential for V8's second-storm memory;
its harmlessness cannot be assumed by deferring retention to W5.

## 3. HIGH — the unlined flux has the opposite sign to the reported infiltration

`parflow_host.column_faces` defines positive flux as **into the selected control volume**.
The summary's `c3_liner_flux_total_m3` is taken from the **top cell's bottom face**
(`w4b_ladder.py:186`), so positive means **upward into the top cell**. The lower column receives its negative.

For `V2_L1_unlined`, the reported +0.012449 m³ therefore represents **net exfiltration upward over the run**,
not direct infiltration downward over the storm. Reintegrating the same archived endpoint face rates gives:

| Interval | Net downward into lower column | Gross downward | Gross upward magnitude |
|---|---:|---:|---:|
| Storm | +0.006285 m³ | 0.010407 m³ | 0.004122 m³ |
| Recession | −0.018734 m³ | 0.000019 m³ | 0.018753 m³ |
| Whole run | −0.012449 m³ | 0.010426 m³ | 0.022875 m³ |

These remain **trapezoid estimates**, subject to the failed pad balance. The storm downward estimate is about
5% of `S_drain`, still much smaller than the earlier 40–70% concern, but it is a different quantity and does
not establish the report's “6% direct infiltration” claim. Downward crossing of this internal face also does
not by itself tag the water as new rainfall rather than previously exchanged water.

The unlined lower-column storage change is **0.011770 m³**, not the table's 0.032 m³. The summary gives
source +0.026479, lateral inflow −0.007316, liner inflow −0.012449, residual +0.005056; those terms reproduce
0.011770. Rebuild the table from signed terms rather than interpreting its current labels.

The lined face is indeed negligible in the sampled records: gross directional volumes are of order
10⁻⁷ m³ in the inspected primary/refined runs. This is strong evidence for the liner's effectiveness.
It is not literally an exact zero, and a sealed bottom face alone is not a complete independent provenance
balance of the top cell, which also has storage and lateral subsurface faces.

## 4. HIGH — V3's storage differences are litres, not millilitres; final CQ masks timing sensitivity

The record's C1 table and explanation contain a factor-1000 volume-unit error.

| V3 quantity | Actual successive differences | Interpretation |
|---|---|---|
| Rain-off storage | 0.00329324, 0.00211738 m³ | **3.293 L, 2.117 L**, not 3 mL, 2 mL |
| Final storage | 0.000006093, 0.000008388 m³ | 6.09 mL, 8.39 mL, not µL |
| Wet exchange | 0.000467154, 0.000302637 m³ | 467 mL, 303 mL, not 0.5 mL, 0.3 mL |
| Edge runoff | 0.000031139, 0.000054260 m³ | 31.1 mL, 54.3 mL, not 30 µL, 50 µL |

Rain-off storage changes by **2.89 and 1.86 percentage points of the 0.114 m³ capacity**. A 1% floor on the
storage quantity (about 0.00068 m³), or even on the full capacity (0.00114 m³), would not excuse the latter
0.002117 m³ change. Attributing it to a previously observed ±0.05 percentage-point schedule effect is unsupported.
The sub-model-cap change in clay final storage is also **2.6 L**, not “≤3 mL everywhere.” It is smaller than
the L1-to-L2 change, but is not zero.

Final V3 delivery is stable at the reported approximately 0.01%. However, the correctly archived outlet integrals show:

| | L1 | L2 | L4 |
|---|---:|---:|---:|
| CQ at 0.6 d [m³] | 2.754661 | 2.765941 | 2.771622 |
| CQ at 0.9 d [m³] | 2.867781 | 2.867894 | 2.867600 |
| Recession delivery [m³] | 0.113119 | 0.101954 | 0.095978 |

The recession delivery changes by approximately **15% from L1 to L4**; final CQ stability partly reflects
redistribution between storm and recession. Do not describe all V3 observables as converged.

Two gate-implementation corrections are also needed (`w4b_ladder.evaluate_c1:222–241`):

- The code already applies an unregistered 0.01% relative floor (`tiny`), despite the claim of no floor.
  It marks V3 runoff `first_order=true`, whereas the markdown table calls it false.
- `pass_` checks only `first_order`, omitting `sub_cap_ok`. A synthetic case with all three chunk levels equal
  and the cap-run value doubled returns `pass_=true` while `sub_cap_ok=false`. This does not change the
  present package's FAIL, but can incorrectly pass a future gate.

The pad convergence failure stands. Describe recession losses as decreasing, not “halving per refinement”:
clay ratios are about 0.80 and 0.64; loam 0.80 and 0.42. Clay end storage passes its registered difference-ratio
criterion and is nonmonotone; the broad claim that both pads' end-storage differences grow is inaccurate.

**For the next registration:** use explicit absolute tolerances tied to the scientific quantities and validation
bands, plus relative tolerances and convergence checks. Measure schedule sensitivity for each observable;
do not choose a blanket floor to retroactively pass these values. Retain phase-resolved delivery and storage.

## 5. HIGH — the storm-leak explanation does not account for most of the loam leak

At approximately 0.1 d, V2b's archived mean `seg_head - seg_psi_far` is **0.197 m (L1)** and **0.212 m (L4)**,
not 6–10 mm. Instantaneous wet-wall rates are about 0.757 and 0.876 m³/d.

By 0.15 d, cumulative wet losses are already **0.07650 of 0.10719 m³** (L1) and
**0.08320 of 0.12776 m³** (L4): **71% and 65% of the storm totals**. The small late-storm offset cannot
explain the whole storm integral.

At 0.3 d the small *mean* offset is reproduced, but it is not positive on every segment:
L1 differences range from **−5.97 to +19.65 mm**, L4 from **−0.43 to +19.44 mm**.
The E2 half-full steady conductance is not an exact calibration of these changing-area transient contacts.

The resolved pressure comparison used to explain V2b is drawn from **F1's shallow clay FO trench**,
not the deep loam blocked-pad reference. It is suggestive of a possible mechanism, not a matched causal
comparison. Raw pressures at different terrain elevations also need the correction in finding 1.

Within-chunk feedback should be tested because wall exchange is frozen at the chunk's starting level.
But surface recapture remains a hypothesis: the archive has not traced the injected water back to capture,
and most storm loss occurs during wetting. The fact that late-storm loss increases with refinement while
recession loss decreases also argues against one simple “lag circulation halves away” account.

A conservative Picard iteration and “cap capture at Vmax minus expected loss” are **different model changes**.
The latter suppresses replenishment by changing the intake law; it is not simply a more accurate integration
of the existing equations. Register and evaluate them separately, if both are pursued.

## 6. HIGH — the proposed water-table outlet rule is not derived from the resolved outlet

The current network outlet is an atmospheric free-outfall law with a geometric `z_out`.
Replacing that with `max(toe bed, local host water table)` introduces a state-dependent receiving-head or
backwater assumption. A regional groundwater table does not, by itself, identify the hydraulic control on
an exposed seepage face. The resolved toe, its material continuity, and its boundary must determine that law.

There is already a specific geometry discrepancy worth resolving first. In the installed ParFlow default
TFG formulation, the gravity and pressure-gradient factors at a face are the means of the neighbouring
sines and cosines. Across the FO meter face, slopes 0.02 and 1.75 with dy=0.2 imply a zero-flux pressure jump

`0.2 * [sin(atan(.02)) + sin(atan(1.75))] / [cos(atan(.02)) + cos(atan(1.75))] = 0.11875339 m`.

The long-run deepest fill layer actually has **0.11874974 m** of pressure rise from row 18 to row 19 at 2.1 d.
The network surface profile instead lowers the toe row by the full extra 0.35 m, giving a **0.354 m**
centre-to-centre elevation difference. The native expression is in `nl_function_eval.c:729–737`; the network
construction is `parflow_host.surface_profile:199–202` and `w4b_ladder.chain:358`.

This does not establish that correcting that step alone fixes V3. It does show that the claimed physical
lip-to-water-table distance cannot be read directly from the network's nominal geometry and called a known
reference artefact. An outlet rule tied to the host table might fit the plateau while compensating for a
geometry or boundary reduction error.

**Before changing the lip:** reconcile the discrete reference face, the represented elevations, and the
receiving-head/flux law. Validate that reduction on controlled heads independently of the observed plateau.
The existing evidence does not establish that the lip is quantitatively “half of the miss.”

## 7. MEDIUM — F1 has persistent storage and continuing matrix supply; its flow reproduction still fails

The plateau is real at the saved times. It is almost stationary, not exactly frozen: total retained storage
falls from 0.740490 to 0.738523 of capacity between 0.9 and 2.1 d, about **0.224 L**.

The claim “no matrix supply after 0.9 d” is contradicted by both the report's own budget and raw face velocities.
For the upstream 380 fill cells, the raw side-plus-bottom inflow rates are:

| Time | Side inflow | Bottom inflow | Sum | Outflow through fill portion of toe meter |
|---|---:|---:|---:|---:|
| 0.9 d | 0.008990 | 0.006470 | **0.015460** | 0.016644 |
| 2.1 d | 0.000349 | 0.000268 | **0.000617** | 0.000655 |

Rates are m³/d. There is continuing, decaying matrix supply, accounting for most of the small late discharge.
That does not prove matrix supply alone causes the plateau, but rules out asserting its absence.

The reference CQ meter is also an **internal face through the trench columns over all depths**; it is not
a boundary outflow from the entire 400-cell fill. For a strict fill budget, exclude the downstream toe from
the storage control volume and restrict the face to fill depths, or measure the whole fill's external faces.
The below-fill contribution is small in the late frames inspected, but the domains should still match.

The long run passes the storage-reproduction condition but fails CQ reproduction, as the record acknowledges.
Coarse output sampling is a plausible explanation for much of the CQ difference; it has not been established
by a cadence-controlled rerun, and the storm itself differs by 0.85% at the same cadence. Keep F1's field
observations, but retain **partial reproduction / failed flow criterion**, not an overall reproduced baseline.

## 8. MEDIUM — do not discard the pad column balance while its mechanism is the next target

The saved face rates reproduce the raw velocity files in the audited runs. The C3 residual failure is real
as a diagnostic: aggregate lower-column residuals reach **0.02214 m³ (clay L4)** and
**0.02044 m³ (loam L4)**, comparable with their column source totals of 0.02354 and 0.04381 m³.
Almost all of that residual develops in recession.

Endpoint sampling is a plausible cause. A residual that grows with refinement does not uniquely prove that
cause; a recording/indexing, restart, nonlinear-tolerance, or time-integration effect must also be excluded.
Calling these fluxes “tiny” is not a reason to remove the balance when the proposed explanation depends on
precisely this local recirculation. A simple right-endpoint replacement does not resolve it either
(aggregate residuals remain about 0.02274 and 0.02094 m³ at L4).

Keep a pad local-balance diagnostic. Use interval face accounting or a short recession diagnostic with
sufficient temporal output to distinguish quadrature error from solve/coupling error. The lined-face result
can stand as evidence about that barrier while the full pad-pathway claim remains open.

## What is supported, and what I would do next

Supported observations: the flat equilibrium defect has been removed; saturated annulus conductance matches;
V2's final runoff arrest enters its band at every tested level; V2b remains outside its band and loses water
through its wet wall; pad wall exchange is not demonstrably converged; V3's final cumulative delivery is stable;
the resolved fill retains substantial saturated and unsaturated water through the extended recession.

Suggested order for our next decision:

1. Correct the record's units, signed balances, disjoint storage partition, and C1 reducer. These are analysis fixes.
2. Resolve contact elevation and toe geometry; extend construction gates to the actual sloping setting.
3. Define the storage observation operator and receiving-boundary law before choosing a new plateau target.
4. Test conservative within-chunk feedback independently, retaining the same intake law and phase-resolved budgets.
5. Demonstrate convergence and adequate local accounting, then register validation. A changed storage observable
   must be labelled as changed; “unchanged targets” cannot simultaneously describe the proposed V3 redefinition.

This leaves a useful scientific result: representation choices matter even when total water books close.
It does not yet identify one validated correction that makes the sump/vessel representation reproduce the fill.

## Independent verification and reproducibility

- Audited **12,818 accepted chunks across all 13 coupled/control pairs** against native logs and raw PFBs.
  Every phase reached its requested end; every pressure restart matched the previous output exactly; each
  pair used identical times and actual chunk schedules. Soil-storage and overland reconstructions matched
  exactly; maximum pond discrepancy was 2.8e-18 m³. Maximum source-meter/request discrepancy was 4.0e-9 m³.
- Rebuilt phase exchanges, network stores, actual outlet integrals, and contact differences from NPZ arrays.
- Checked **518 chunks' lower-column face dictionaries directly against raw velocities**, covering the unlined
  V2 L1 and lined V3 L1; maximum discrepancy was zero.
- Confirmed both native F1 phases completed; reconstructed its mask partition and inspected its raw late-time
  side, bottom, and toe velocities.
- Tests: **122 network tests and 203 case tests passed; 3 native tests skipped and 2 expected failures**.
  No new full ParFlow experiments were run. Production code, registered targets, and original records were not edited.

The sloping mapping diagnostic can be reproduced from the project root with `.venv/bin/python`:

```python
import sys
from dataclasses import replace
import numpy as np
sys.path[:0] = ['network', 'network/tests', 'parflow/cases']
from test_w4b_extensions import _chain_on_hydrostatic_host
c, net, cfg = _chain_on_hydrostatic_host('pad', 'loam', .325, .21, 'layers')
x = (np.arange(cfg.nx) + .5) * cfg.dx
c.host.cfg = replace(cfg, sx=.05, sump_cells=())
c.host.press -= (.05 * abs(x-cfg.xc))[None, None, :]
# All cross-sections are identical: solve one 0.2 m segment, scale to 4.2 m.
c.subs = {0: c.subs[0]}
c.dry = {0: c.dry[0]}
V = net.V_max() * .5
for _ in range(60):
    _, Ew, Ed, *_ = c._advance_submodels(.003472, V, c.contacts(V))
print(Ew.sum()*21, Ed.sum()*21)  # 0.1563310645511839, 0.0 m³/d
```

For the storage partition, use `fo_report._vessel_mask(z)` and
`feature_analysis.vessel_drainable_storage(z['theta'], mask, layer_vol)`. Multiply
`(theta[t]-theta[0])` by layer cell volumes and intersect the original mask with `press[t]>=0` or `<0`.
Only then split `row<19` and `row==19`; the toe must not be added again to the all-row pressure split.
