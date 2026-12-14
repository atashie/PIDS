# W4b-1c critical review — 2026-09-29

Reviewed pre-registration `dc3d71f`, implementation `57bb5f7`, record `ef9936a`, and the native archives
in `~/parflow-runs/w4b1c`. This review changes no implementation or registered target.

**Call:** retain FAIL. The extra runs are useful exploratory evidence. Continuing past E5a does not restore
the construction gate, and the host defects cannot be set aside while making physical validation claims.
The proposed same-chunk capture is worth an isolated diagnostic, but the record does not establish capture
lag as the sole remaining numerical cause. In particular, Picard convergence is not enforced, T2b was scored
using the wrong meter, and the T2 initial states are not matched.

## 1. HIGH — T2b fails on its registered meter; the reported toe agreement uses a different water pathway

Pre-registration §3 defines T2b's meter as **CQ across the 18 → 19 interior face**, with a limit of
0.01 S_drain, approximately 0.00114 m³. `w4b_ladder.evaluate_T2` instead sums **whole-domain overlandsum**
and uses that for both reported CQ and `T2b_pass` (`parflow/cases/w4b_ladder.py:786–816`).

Recomputed from the saved `vely_plane`, with the same all-depth trench-column meter used by the reference bank:

| Resolved run | Registered interior-face CQ | Whole-domain surface exit used by evaluator | Represented outlet |
|---|---:|---:|---:|
| T2 full | **0.018160 m³** | 0.040444 m³ | approximately 0.0420 m³ |
| T2 low | **0.006173 m³** | 0 | 0 |

Restricting the face to fill depths gives 0.018326 and 0.007032 m³ respectively. Thus the low run does
have flow into the toe below the proposed lip, and **T2b fails as registered**, by more than five times its
limit. A zero surface exit does not mean zero flow across an internal face: the toe can store and exchange water.

The full run's 0.0404-versus-0.0420 comparison is therefore not the registered toe-delivery comparison.
The interior-face meter is also sampling-sensitive: every-other-frame integration changes full CQ from
0.018160 to 0.015239 m³ (16%). Low CQ changes from 0.006173 to 0.005765 m³, still well above the limit.
Even low delivery after 0.5 d alone is 0.001453 m³, above the full-run allowance.

The pre-registration explicitly says a T2b failure means the lip law is reported as falsified, with the set
still permitted to run. Apply that registered consequence. A later redesign may distinguish delivery into
the toe from final exit, but it must not silently substitute one for the other.

**Required correction:** rebuild T2 with the registered meter, report the surface and interior meters separately,
and withdraw the claimed independent confirmation that both toes release the same volume.

## 2. HIGH — the T2 twins have different initial surface water and storage; “half the wall rate” is not isolated

`t2_fields` sets pressure equal to local depth in all 400 fill cells for the full case. Its top-cell pressure
is therefore +0.03125 m. Under this host's pond convention that creates **0.03125 m³ of initial surface water**:
29.6875 L over rows 0–18 and 1.5625 L over the toe. The network twin starts with zero surface pond.
The record's description of an initial pond “on the toe row” misses almost all of it.

This extra 31.25 L is material beside a 114 L vessel and the reported 40.44 L surface exit. It prevents
interpreting that surface exit as release from the matched initial vessel alone.

The storage conventions also differ at initialization, as the record partly acknowledges:

- Full: reference upstream free-water proxy = 0.950 S_drain; represented V = 1.000 S_drain.
- Low: reference upstream proxy = 0.190; represented V = 0.166667.
- The resolved fill carries a saturation/retention profile and a toe store absent from the represented chain.

A decline in the reference's free-water proxy is not itself a measured wall flux. Water can move into the
unsaturated part of the fill, across the toe face, or between surface pond and fill. In the low case, for
example, upstream total theta storage decreases by **0.408419 S_drain** while the free proxy decreases by
0.190; these are substantially different quantities.

The runs show a difference in drain-down timing. They do **not** isolate a factor-of-two error in the wall's
constitutive wetting rate. These are evolving initial-head tests, not tests with identical fixed wall and far heads.

**Next useful test:** match initial surface water, the comparison volume, and the storage definition; resolve
side/bottom/top/toe fluxes. Use a separate receiving-boundary test with negligible or controlled wall loss.
A saturated surroundings case is a reasonable candidate. Do not tune the wall rate from the current proxy curves.

## 3. HIGH — Picard accepts steps that fail its stopping test, and small net recession exchange hides large reversals

The feedback loop exits after `max_iter=3` even when its own last-change diagnostic exceeds `tol=0.02`
(`network/pids_network/sidecar/coupler.py:448–471`). There is no rejection, refinement, or failure flag governing
acceptance. The P1 unit test uses **max_iter=8, tol=0.01**, so it does not establish convergence of the settings
used by the coupled runs.

From the actual archives:

- V2b L1 accepts **eight** chunks above 2%; six are in recession.
- Those six end at approximately 0.679172, 0.720838, 0.762504, 0.804170, 0.845836, and 0.887502 d.
  Their last changes are **4.18–6.31%**, each at the three-iteration limit.
- Their wet exchanges are approximately **5.5, 12.7, 21.4, 28.7, 32.8, and 34.1 L per chunk**.
- Startup chunks in all three rungs also hit 100% last change; some have small absolute exchange, so their
  physical importance requires an absolute residual as well as a relative one.

The claim that Picard has removed the wall's lag is too strong. Moreover, the claimed L1 recession improvement
from 66.6 L to −3.6 L is a **net** result hiding large alternating exchange:

| V2b recession | Gross loss on positive-net chunks | Gross gain on negative-net chunks | Net |
|---|---:|---:|---:|
| L1 | 136.58 L | 140.14 L | −3.56 L |
| L2 | 124.16 L | 112.31 L | +11.85 L |
| L4 | 108.64 L | 99.06 L | +9.58 L |

These are aggregate chunk-sign splits, not per-segment gross sums; the latter can be larger. Clay also has
substantial cancellation (L4 approximately 133.56 L loss and 115.85 L gain). Reporting only the small net
obscures the oscillatory exchange trajectory.

Conservative bookkeeping is valuable, but does not prove the fixed point converged or the alternating solution
is accurate. The stored last-iterate change is also not a fresh evaluation of exchange at the final accepted
midpoint, which P1's written criterion requested. A fresh residual could be smaller; the archive does not
establish its value. The demonstrated defect is acceptance without establishing the stated convergence condition.

**Before the next full set:** require an accepted fixed-point residual with absolute and relative scales, and
an explicit policy when the iteration limit is reached. Compare iteration/tolerance refinement on the sensitive
recession chunks, and report gross exchange and state oscillations alongside the net. Keep capture timing fixed
while isolating this change.

## 4. HIGH — the stated capture-lag mechanism does not explain the observed capacity deficit

There is a real one-chunk lag in the code. The archive does not support the stronger claim that the vessel sits
below its rim by **a chunk's wall loss**, with all remaining dependence thereby located.

At approximately 0.3 d on V2b:

| Quantity | L1 | L4 |
|---|---:|---:|
| Capacity minus stored V | **4.623 L** | **2.703 L** |
| Gross positive segment wet exchange in that chunk | **0.06055 L** | **0.01738 L** |
| Net wet exchange | −0.04319 L (gain) | +0.00647 L |
| Network inflow | 3.90149 L | 1.43034 L |
| Returned overflow | 3.94468 L | 1.42387 L |
| Pending capture for the next chunk | 3.90149 L | 1.43034 L |

The deficit is tens to hundreds of times the chunk's wall loss. At L1 the wall is a **net gain**. Nearly all
capture is being passed through to returned overflow in this steady period. Axial redistribution, the sloping
chain's capacity distribution, the capture cap, and pending water must be included in the explanation.
Clay shows the same pattern: 4.652 L deficit versus 0.03596 L gross wall loss at L1.

The 6.7 mm change in mean wall head across levels is reproducible. It demonstrates sensitivity; it does not
identify a unique cause. Ring-head changes across the coupled runs are also responses to changed sources and
states, not independently established host “noise.”

**Interpretation:** same-chunk capture is a promising hypothesis to test. “The remaining dependence is the capture
lag, not the wall” is not yet a finding. Likewise, assigning V2b's residual sign error uniquely to missing
rain-fed vertical input remains premature while construction and feedback diagnostics fail.

## 5. HIGH — same-chunk intake needs a joint capacity calculation and an acceptance policy

The proposed ordering is underspecified. Currently the drain request is not simply the starting pond:

`D = min(P_start, Vmax - V_end + Qout_end * dt)`

per segment/cell, with the relevant area factors; `V_end` has already been solved using the **previous** chunk's
capture. The capacity cap also selects the rim and spill rule. If current capture is supplied to that same
network solve, `D` and `V_end(D)` become coupled.

A minimal example shows why reordering the same expression is insufficient. Take one empty blocked vessel,
no wall exchange, and abundant pond. With current capture D, `V_end = D`. Applying the old *post-solve remaining
capacity* cap to the same D gives `D = Vmax - D`, hence **D = Vmax/2**, although the vessel can accept Vmax.
Using the starting-state capacity instead is a different temporal evaluation that needs to be specified and tested.

The assertion that every chunk's “actual removal” equals its request also needs qualification.
`ParFlowHost.run_chunk` assigns `self.removed = max(-top,0)*dt*area`; the coupler reconstructs capture from this
and the prescribed positive flux/spill. The source meter verifies applied source bookkeeping, but this equality
is not an independent per-cell measurement of physically available water under the proposed new ordering.
Existing zero trips do not guarantee the reordered loop will have zero trips.

Finally, if provisional water has already been discharged or exchanged when a host rejection reduces the accepted
drain, putting a negative correction in the next chunk can balance a signed ledger without making the current
trajectory physically admissible. The borrowed water needs explicit handling; “the ledger stays exact” is not
sufficient by itself.

**A useful bounded registration would define:** a conservative joint intake/network solve or a provisional
request followed by rollback/re-solve on disagreement; the capacity/rim/spill evaluation time; no double counting
of pending water; and tests for empty/full blocked vessels, through-flow, wall gain/loss, and a deliberately
reduced host acceptance. Then compare old/new ordering on identical prescribed host histories before a full set.

## 6. HIGH — the E5 continuation is an exploratory deviation; host non-integrability remains a current blocker

The native evidence supports the host diagnosis. I independently reconstructed all four E5 initial fields and
checked their final pressure/velocity files:

- Featureless FO: pressure unchanged exactly; maximum x velocity over the full field approximately 3.9e-17 m/d.
- Sumped FO: maximum pressure change 0.006320 m.
- Featureless pad: maximum pressure change 0.085021 m.
- Sumped pad: maximum pressure change 0.088716 m.

The face-jump sum around elementary grid loops is approximately zero on featureless FO, but reaches
**0.008943 m on sumped FO** and **0.025 m on either pad**. These are nonzero circulations of the prescribed
gravity field: there is no single scalar elevation consistent with every face. The new row-wise transfer can
be correct along its chosen path without making the full host/network geometry consistent.

That is important scientific information. It also means the defect is inside the modeled coupled system,
not an external nuisance that the gate can disregard. In particular, the featureless control lacks the sump
line's gravity modification, so its effect cannot be assumed to cancel in paired runoff differences.
The pad artifact shared by reference and control also need not cancel after adding the feature.

**My call on proceeding:** preserve and use the subsequent runs as exploratory diagnostics, consistent with the record's
diagnostic-only status. The continuation did not satisfy the registered stop rule. “The transfer is not the cause” is
a reason to revise the next experimental design, not evidence that the failed construction prerequisite is
unnecessary. The record's statement “no criterion changed after a miss” should explicitly exclude the changed
continuation rule: E5a′ and its FO-only/core interpretation were introduced after the original failure was observed.
P1's failed stop condition was likewise bypassed.

Before physical validation on these boxes, resolve the surface-pit/subsurface-gravity inconsistency or bound
its effect on the target observables with a construction sensitivity. This belongs before interpreting the
current pad discrepancies, not only before W5's acre grid. A diagnostic timing test on the existing host can
still be useful if its scope is stated narrowly.

## 7. MEDIUM — the plateau agreement is useful consistency evidence, with limits in its operator and test independence

The new comparison fixes the previous toe double count, specifies rows 0–18, and clearly labels the changed
observable. The F1 value approximately 0.3821 and represented plateau approximately 0.3829 are reproducible.
The discrete face rule and late-time F1 pressure profile also support the proposed lip as a plausible effective
boundary for this configuration.

However, the lip was inferred using F1's retained level and the plateau target was calculated from that same
archive. Matching it is not an independent verification of the receiving-boundary law. The deliberately new
T2 test was supposed to provide that verification; finding 1 changes T2b's verdict and finding 2 limits T2a.
The plateau remains diagnostic under both the T2 and C1′ conditions, not merely under C1′ “by the letter.”

The operator also has an untested subcell corner case. `fill_free_water.wt_of` looks for a zero crossing only
between **fill-cell centres**, returning no free water if all those centres are negative. A hydrostatic table
at depth **0.300 m**, within the last fill cell (bottom face 0.3125 m, centre 0.28125 m), is therefore reported
as zero. Its own geometric rule requires

`0.95 * (0.3125 - 0.300) / 0.3125 = 0.038 S_drain`

in upstream free water. This affects the tail of T2 drain-down and claims about when the store disappears;
it does not overturn F1's 0.3821 plateau, whose crossing lies between sampled centres.

The “fringe = total theta rise - absolute free water” diagnostic also needs a common baseline on initialized
wet cases: it reports **−0.95 S_drain at T2 full t=0**, since total rise is zero while the free proxy is positive.
That difference cannot be called a physical fringe inventory. Retain separate absolute proxy, proxy change,
and measured theta-storage change, with their initial offsets stated.

## 8. MEDIUM — distinguish tolerance passes, noise attribution, and unresolved local budgets

The archived C1′ FAIL decisions reproduce the implemented registered reducer: five failures on each pad and
one on V3. The prior omission of the cap check is fixed. These are credible acceptance results under the stated
rules. Some descriptions still overstate what follows:

- V3's final-storage L2-to-L4 difference is **3.3725 mL**, not 3 µL. The plateau difference of 3e-5 is correct.
  Clay rain-off storage changes are **0.102 and 0.163 L**, not 0.1 and 0.2 mL.
- V3's recession-delivery difference is 5.902 L versus 5.4 L allowed, but it also misses the trend clause:
  d2/d1 = **0.624885**, above 0.6, while d1 exceeds tolerance.
- V3's “nine of ten” counts end storage and its normalized plateau separately, as well as zero dry exchange
  and pending water. Its runoff tolerance is **0.2784 m³**, almost half the approximately 0.58 m³ runoff.
  Passing these rules is not evidence that all nine observables are tightly converged. Fine-level final CQ and
  storage do show good stability; the rain-off storage changes by 2.417 L and passes using the 4.499 L effective tolerance.
- L2p changes refinement from 0.5 to 0.45. Its difference includes deterministic discretization effects as well
  as schedule alignment. It is a registered schedule-sensitivity allowance, not an independently isolated noise floor.
- P1's ratio 6.8 is mathematically defined. Its interpretation may be dominated by integration error, but that
  attribution needs a fixed/tighter sub-model integration comparison. P1 was run for 10/288 d with max_iter=8,
  whereas the original table says 0.05 d; keep the altered duration and acceptance reading explicit.

The existing archived column balances also remain unresolved. Rebuilding them gives maximum per-column
residual/gross approximately **43% / 50% for clay L1/L4**, **33% / 31% for loam L1/L4**, and **0.29% for V3 L4**.
Aggregate pad residuals range from 14.4 to 22.4 L in these runs. The optional dense-output C3′ check was not run;
its omission is within that budget rule, but leaves the local pathway explanation unverified.

## Recommended next decision

I would support a small **same-chunk capture diagnostic**, after defining the capacity/reconciliation algorithm
and checking accepted Picard convergence. I would not yet commit to another full ladder followed by a rain-input
or wetting-rate change as though the causes had been isolated.

A productive order is:

1. Correct T2's meter, initial-water accounting, storage operator corner case, and record language; retain FAIL.
2. Check the sensitive feedback steps with a genuinely converged fixed point and report the alternating gross fluxes.
3. Test capture timing alone on fixed histories and minimal capacity cases, including reduced host acceptance.
4. Establish a consistent host geometry and an independent receiving-boundary test before physical validation.
5. Only then use matched wall budgets to decide whether vertical input or dry-soil wall dynamics need modification.

This preserves the useful work: the face-rule correction is supported, the plateau is now a clearly specified
proxy rather than a double-counted partition, and the convergence set exposes where the construction remains sensitive.
It also avoids making several compensating model changes on the basis of one plausible causal story.

## Verification

Independent checks cover archived network, exchange, outlet, Picard, and phase-split series; all four native E5
fields; T2's saved pressures, theta, face velocities, surface sums, and initial ponds; and the column balances above.
The source-based observations and numerical values in this report use this checkout and the named local archives.

- **17,220 accepted chunks across all 18 coupled/control pairs** audited against native logs and raw PFBs.
  Every requested phase completed; every pressure restart matched exactly; all paired times and actual schedules
  matched. Reconstructed soil storage and overland volumes matched exactly. Maximum pond discrepancy was
  2.8e-18 m³ and maximum applied-source/request discrepancy 1.45e-9 m³.
- All four E5 runs and both phases of both resolved T2 runs independently passed their native completion checks.
- **342 tests passed** (138 network, 204 case tests), with 3 native tests skipped and 2 expected failures.
  The network suite also emitted the existing empty-water-table mean warning in the operator test.
- No new full ParFlow experiments were run. Only this review artifact was added; production code, original
  records, and registered targets were left unchanged.

The T2 meter comparison is reproducible with the existing reference functions:

```python
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0, 'parflow/cases')
import feature_analysis as fa
root = Path.home() / 'parflow-runs/w4b1c'
for label in ('full', 'low'):
    z = np.load(next((root / f'T2_{label}/summaries').glob('*.npz')))
    vp = z['vely_plane'][:, :, z['trench_cols']]
    cq = fa.plane_flux_from_vely(z['times'], vp, float(z['dx']),
                                float(z['dz']), z['dz_scale'])
    pond0 = np.maximum(z['press'][0, -1], 0).sum() * float(z['dx']) * float(z['dy'])
    print(label, cq[-1], z['overlandsum'].sum(), pond0)
# full: 0.0181600479, 0.0404435838, 0.03125
# low:  0.0061734395, 0,            0
```

