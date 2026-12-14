# W4b-1 critical review — 2026-09-29

Reviewed `W4b_coupled_ladder__2026-09-28.md`, its preregistration, implementation at
`a540087`, the local ParFlow outputs, and the banked reference series.

**Recommendation: retain W4b-1 FAIL, accept the recorded runs as useful evidence, and address the
exchange formulation before proceeding to W4b-2 as validation.** B0a/B0b and V3's final delivery
result hold up. The report is appropriately candid about its failed targets, but its explanation
of those failures is more conclusive than the evidence supports. In particular, the wall
mapping fails a hydrostatic equilibrium check, V3's recession delivery was integrated incorrectly,
and chunk refinement materially changes the quantities used to explain V2's failure.

## What I independently verified

- There are **nine coupled/control pairs**, not thirteen: four V2, four V2b, one V3. These cover
  the registered W4b-1 variants. There are also five monolithic baseline runs.
- Audited all **5,180 accepted coupled/control chunks** against their raw files: completion logs,
  required output frames, pressure restart continuity, soil/pond storage changes, edge and total
  `overlandsum`, corrected `evaptranssum`, and sump-pressure minima. No failed completion or broken
  restart was found. Stored pressure restarts matched exactly; source-volume discrepancies were
  below 2e-16 m³. Actual control row times and durations matched their coupled partners exactly.
- Recomputed both meters and storage budgets from all five monolithic runs. B0a's Manning
  values are 3.7071167 m³ and 3.4559848 m³; the B0a/B0b results are reproduced.
- Recomputed coupled deltas and integrated wet/dry exchange from the archives. V2 is
  0.1870449 m³; V2b is 0.1872566 m³; V3's final outlet delivery is 2.8616734 m³ and final fill
  fraction is 0.0060505. The recorded formal target verdicts stand.
- Tests: network suite **113 passed, 3 skipped, 1 xfailed**; cases suite **202 passed**; the
  W4b native construction/replay test **1 passed** separately with `PARFLOW_DIR` configured.
  Its first sandboxed attempt failed because MPI could not bind local sockets; the authorized
  native rerun passed. Thus 316 tests passed in this review; the other two native tests were not rerun.

These checks support the archived host bookkeeping and restart mechanics. They do not establish
that the exchange boundary represents the intended physical contact.

## 1. High: the wall mapping generates exchange in hydrostatic equilibrium

Sources: `network/pids_network/sidecar/coupler.py:176–189`,
`network/pids_network/sidecar/parflow_host.py:510–516`, report §5.1.

The report attributes a roughly 2 cm driving-head mismatch to the sequentially coupled host
near the lined pits. There is already a mismatch of that size in the pressure reduction itself:
the wall uses half the fill depth, while the host uses the mean of a different vertical band.

I exercised the existing coupler with a **flat, hydrostatic, saturated loam host**, water table at
the surface, and every pad segment full to that same surface. The physical pressures match at
each elevation; there is no transverse hydraulic gradient to drive wall exchange. Nevertheless:

| Quantity | Existing mapping |
|---|---:|
| Fill wall head, D/2 | 0.325 m |
| Host pressure depths sampled | 0.09375–0.59375 m |
| Host band-mean pressure | 0.34375 m |
| Artificial pressure difference | 0.01875 m |
| Computed wet-wall exchange, 4.2 m chain | **−0.1750934 m³/d** |

Negative means soil → fill. Over 0.6 d at these fixed states this rate corresponds to
0.1051 m³, half the banked storage. This is a manufactured equilibrium diagnostic, **not a
prediction of the correction to V2b**: its sign differs from V2b's observed net loss, and the
actual host evolves. It demonstrates that the current mapping is not equilibrium-preserving,
independently of the observed drying or an operator-splitting lag.

The problem extends beyond one full-depth offset: both wet and dry submodels read the same
fixed depth band as the fill level changes. The bottom contribution is included in wetted area,
but the assigned half-depth pressure is a side-wall mean. A physically justified reduction needs
compatible elevation references and pressure/area weights on both sides of each contact.

**Action:** add equilibrium tests for full and partly filled trenches, with zero and nonzero
common water levels, before selecting a new boundary formulation. Depth-resolved contacts or a
consistent head reduction are candidates. The data do not yet justify the stronger prescription
that the answer must eliminate Dirichlet distance dependence. The code follows the registered
formula; the missing check exposes a defect in that formula, not an undisclosed implementation change.

## 2. High: V3's recession budget uses endpoint rates as interval volumes

Sources: `coupler.py:419`, report §6, especially the delivery checkpoints and §6.1 budget.

`outlet_rate` saves the **last network substep's rate**. Unlike `exchange_rate` and
`runoff_rate`, it is not a chunk-mean rate. Multiplying it by the host chunk duration gives an
incorrect volume during drain-down. The ledger's final `Q_outlet` uses the actual substep integral
and remains correct.

The archived network states independently recover the outlet volume in each chunk:

`Qout_chunk = network_inflow - exchange_rate * dt - sum(return_seg) * dt - Δsum(V_seg)`.

This reproduces the final outlet ledger within 2e-10 m³ and gives:

| V3 quantity | Report | Correct integrated volume |
|---|---:|---:|
| CQ at rain-off, t = 0.6 d | 2.78 m³ | **2.7545491 m³** |
| CQ at t = 0.9 d | 2.8617 m³ | **2.8616734 m³** |
| Recession delivery | 0.077–0.078 m³ | **0.1071243 m³** |
| Reference recession delivery | 0.054 m³ | **0.0543921 m³** |

The reported 0.0773091 m³ is exactly the endpoint-rate rectangle sum. The represented recession
delivery is about **97% above** the reference, rather than about 42% above it. At rain-off the
represented cumulative delivery is 0.02846 m³ below the reference's 2.7830096 m³. The final
delivery PASS and the stated 0.03 m³ checkpoint tolerance survive, but the temporal interpretation changes.

The corrected recession balance is:

`−0.07283074 = +0.01661063 − 0.10712430 + 0.01768293 m³`.

The report's `−0.073 = 0.017 − 0.078 + 0.018` does not balance.

There is also a separate budget conflation in §6: diverted edge runoff is not measured sump
capture. Actual captured volume is 2.7519004 m³, whereas the paired edge reduction is
2.8495525 m³. The 0.0121209 m³ difference between CQ and edge reduction comes from the paired
host-storage/pond/residual differences minus final network storage. It is not 0.1104628 m³ of
wall gain minus the 0.0006898 m³ vessel residual and zero pending water.

**Action:** archive cumulative outlet volume or chunk outlet volume explicitly, label endpoint
rates as such, and rebuild the recession comparison and budgets from conserved volumes.

## 3. High: refinement does not rule out coupling error; the blocked chain is not fully stored even during rain

Sources: report §4.2, `coupler.py:417`.

The small change in final ΔQ_gap masks appreciable changes in the internal budget:

| V2 quantity | Primary | Half chunks/adaptive ratio |
|---|---:|---:|
| Final ΔQ_gap | 0.1870449 | 0.1900854 m³ |
| Final network storage | 0.1792956 | 0.1967136 m³ |
| Final fill fraction | 85.38% | 93.67% |
| Recession wet-wall loss | 0.0826983 | 0.0499624 m³ |
| Recession net wall loss | 0.0515291 | 0.0182251 m³ |
| Final pending capture | 0.0072489 | 0.0014283 m³ |

Refinement reduces net recession wall loss by **65%** and removes **57%** of the primary
end-storage shortfall. The final runoff delta changes by only 3 L because other budget terms
also change. Passing the preregistered 20 L sensitivity prediction does not establish convergence
of a mechanism being diagnosed from tens of litres of wall loss. Likewise, unlining moves final
fill from 85.4% to 91.9%, and A3 changes cumulative wet exchange from 0.1160 to 0.1793 m³.

Consequently, “not the sump, the chunking or the host grid” is too strong. The wall formulation
is suspect, but the relative contributions of depth averaging, feedback, splitting, and local
host modification are not isolated.

Also, `network_full` means **any segment** is full. The primary V2 and V2b chains never reach
99% total capacity at a recorded boundary: their maximum total fill fractions are **97.997%**
and **98.029%**. “Full from … to 0.6 d” describes a local saturation flag, not the whole vessel.
The within-1% storage requirement is therefore already missed during the storm; its failure
cannot be attributed entirely to recession drainage.

**Action:** separate first-full-segment time from whole-vessel storage, and register another
refinement level with acceptance on storage, wet/dry exchange, pending water, and runoff. Include
V2b, where the mechanistic claim is strongest. Retain the original target FAILs.

## 4. Medium: capillary retention is a plausible explanation, not an identified cause of V3's entire plateau

Source: report §6.1; `reference_series/fo6.npz` and the original FO record §5.1.

The reference's 0.0844554 m³ retained rise and mean saturation 0.76836 are real. They demonstrate
that a free-surface volume and a Richards fill's total water-content rise are different
observables. They do not alone separate capillary retention, saturated pockets, hydraulic
gradients, and continuing matrix supply.

The report uses the **represented host's** mean pressure to infer the **resolved reference's**
equilibrium. That host is precisely the system whose exchange mapping is failing. In addition,
with the implemented sand curve, ψ = −0.05 m gives saturation **0.823**, while −0.016 to −0.023 m
gives approximately **0.989–0.972**, not 0.77. Spatially averaged saturation cannot be inverted
into a unique pressure field through a nonlinear retention curve.

**Action:** describe capillary retention as a supported hypothesis and the storage-observable
mismatch as established. Inspect the resolved fill's pressure/saturation distribution and
recession fluxes, or perform the longer-recession discrimination already suggested by the FO
record. Decide the storage contract before V8's two-storm memory test; deferring it to W5 would
leave V8 validating a state whose relationship to the reference is unresolved.

## 5. Medium: column water-content change is still not the requested local flux balance

Sources: report §4.2 unlined row; prereg §0.1-8; `parflow_host.py:sump_soil`.

The lined and unlined sump-column storage gains are indeed almost identical:
0.01287893 and 0.01285737 m³. This does **not** establish “no direct infiltration to speak of.”
A saturated column can transmit water while storing almost none. Here it also receives imposed
kernel exchange and exchanges water laterally. Equal final storage can conceal different fluxes.

The new diagnostic measures net storage, not individual top, lateral, bottom, and imposed-source
terms. It therefore does not settle direct infiltration, drain provenance, or the pathway by
which injected wall water supposedly re-emerges and is captured.

**Action:** retain the empirical finding that unlining changes final ΔQ_gap by only 3.8 L in
this case. Narrow the pathway claims until a local finite-volume balance includes the relevant
face fluxes and imposed sources, preferably for the top cell and underlying column separately.

## 6. Medium: the far-field sensitivity also changes transient storage; “conductor, not a store” is unsupported

Sources: report §5.2 and §7.3; `coupler.py:_advance_submodels`; driver archive fields.

The far-field sensitivity is a substantial result and should remain a failure of robustness.
However, variant (c) simultaneously changes sampling location, hydraulic resistance, radial
domain volume, and its initial water inventory. It does not isolate Dirichlet distance alone.

The recorded integrated wall-minus-far amounts are **0.03881 m³ in V2, 0.13754 m³ in V2b,
0.08288 m³ in V3, and 0.91100 m³ in V2b(c)**. These are the area-weighted submodel storage
increments accumulated over chunks under the radial conservation equation; moving wet/dry
weights complicate their relationship to a single final physical inventory. They are plainly
not negligible compared with 0.210/0.114 m³ vessel storage. The 1 m variant's initial-to-final
wetting response needs examination before attributing its result solely to a saturated conductor.

The archive saves aggregate wet/dry/far rates, but not the preregistered per-segment/per-chunk
far shares, radial states, or closure history. The reported closure is the maximum of each
model's **final cumulative** closure, not a maximum over all chunk boundaries. The implementation
of flux-wall correction is a useful improvement; these archives do not independently expose all
the state-level diagnostics claimed by the standing specification.

**Action:** save per-segment wet/dry/far transfers, sampled host heads, wet fractions, storage
changes, and closure through time. Separate domain initialization/storage sensitivity from
sampling-location and resistance sensitivity in the next registered diagnostic.

## Record corrections and qualifications

- Change thirteen pairs to **nine** throughout; the listed variants account for all nine.
  The deviation table in §7.1 lists four rows although six deviations are claimed; add rows 5–6.
- `dry_out` totals cell-events, not chunks. V2: **140 events in 10 chunks**; V2b: **119 in 9**;
  V3: **19 in 1**, at t = **0.602482 d**, not at initialization. Run-minimum pressures occur
  elsewhere and should not be conflated with these drain events.
- V2b's net storm wall loss is **0.07750985 m³ = 36.9% of S_drain**, not 8%. It is distinct
  from the runoff-arrest excess over S_drain. The implied reference soil contribution likewise
  needs its own budget rather than identification with the runoff deficit alone.
- The within-pair use of `overlandsum` is sound. It does not prove that its **delta** equals a
  delta measured by sparse-frame Manning integration in a different pair. Keep the registered
  scoring, but do not treat the baseline's 1% meter offset as proven to cancel in feature effects,
  especially when interpreting V2's 1.96 L margin below the threshold.
- The radial step-controller fixes are reasonable robustness changes. Conservation and solver
  convergence do not alone demonstrate unchanged time-discretization error. “Same equations”
  is supported; “no effect on the converged physics” needs a timestep comparison if used as a
  quantitative invariance claim.

## Recommended next package

1. Correct the record and archive exact outlet volumes; preserve this round and its FAILs.
2. Register an equilibrium-preserving wall mapping and test it against static hydrostatic cases
   before retuning any empirical boundary choices.
3. Rerun a small V2/V2b diagnostic set with timestep convergence and per-contact budgets; use V3
   to check the corrected time-resolved delivery and storage observables.
4. Resolve how retained fill water participates in storage and the next storm before promoting
   V8/V4 to validation gates. Additional runs with the present model can be exploratory, but
   should not be presented as validation of a settled exchange/storage contract.

No production code, original records, or archived experiments were modified in this review.

## Reproducing the equilibrium diagnostic

Run with the project venv from `technologies/infiltration-runoff-model`; no ParFlow execution is needed:

```python
import sys
import numpy as np
from dataclasses import replace
sys.path[:0] = ['network', 'parflow/cases']
import w4b_ladder as w
from pids_network.sidecar import parflow_host as ph
from pids_network.sidecar.coupler import Coupler

cfg = replace(w.box('pad', 'loam', .25, sumps=True), sx=0., sy=0., pad=None)
h = ph.ParFlowHost.__new__(ph.ParFlowHost)  # pressure reader only
h.cfg, h.band = cfg, cfg.band_layers()
h.press = np.broadcast_to(cfg.centre_depth_k()[:, None, None],
                          (cfg.nz, cfg.ny, cfg.nx)).copy()
net, ss, sk, zr, sp, ff, info, rt = w.chain(cfg, 'pad', .21)
c = Coupler(h, net, ss, sk, zr,
            submodel=dict(soil=ph.vg_of(cfg), n=96, r_out=.5),
            far_field=ff, entry_gate=True)
pf = np.array([c._psi_far(s.sid) for s in net.segments])
E, Ew, Ed, F, *_ = c._advance_submodels(.003472, net.V_max(), pf)
print(pf[0], c._wall_bc(net.segments[0], net.V_max()[0]), Ew.sum())
# 0.34375, (('head', 0.325), 1.0), -0.175093389158895 m³/d
```
