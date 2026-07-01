# Head-to-Head: instant-saturation abstraction vs ParFlow resolved feature (delta-accuracy) — 2026-07-01

**Decides:** does the in-house **instant-saturation** feature model reproduce ParFlow's **resolved** feature
effect — i.e. does the in-house model earn its place as the fast sweeper, or do we go ParFlow-primary?

**Method:** compare **deltas, not absolutes** (the in-house operator-split absolute partition can't match
ParFlow's — the ~24 pp gap; the feature-vs-baseline DELTA is what design cares about and what a faithful
abstraction must reproduce).
- `delta_inhouse` = routed/R(instant-saturation feature) − routed/R(baseline), both in-house, identical fixed dt+mesh.
- `delta_parflow` = runoff_frac(resolved high-K feature) − runoff_frac(baseline), both ParFlow, identical grid+tol.

**Shared matched case** (aligned to ParFlow's validated `feature_probe_tiltedv.py`): convergent tilted-V
**3×4×1 m**, clay (Ks=0.148), sharp V (SX=0.05 to the channel at x=1.5, SY=0.02 down-valley to the y=W outlet),
storm **rate=0.5 m/day × 0.30 d** + 0.20 d recession, one **0.15 m vertical tunnel** on the convergence line,
**hydrostatic water-table IC at z=0.35 m**. ParFlow baseline = the same grid with the feature Box filled with
**clay** (so the mesh is identical; only the zone K differs → cleanest delta). In-house baseline = the same
warped mesh, no feature added.

**Documented, accepted mismatches** (why the gate is sign+order-of-magnitude, not tight): BCs differ by design
(in-house closed-base + surface outflow BC vs ParFlow OverlandFlow + lateral GHB draining to H_ext=0.20);
solver differs (operator-split vs monolithic); feature representation differs *by construction* (that's the
test). These partially cancel in the delta but are not eliminated — this is the decisive-direction test, not
the final polished W3.

---

## Predeclared decision rule (frozen before any run)

**PASS (in-house instant-saturation validated → stays as the fast sweeper):**
both deltas **REDUCE runoff (same sign)** AND agree to within a **factor of ~2 (same order of magnitude)**.

**FAIL (→ ParFlow-primary; retire in-house feature work for this endeavor):**
opposite sign, OR the in-house delta is > ~2× larger/smaller than ParFlow's, OR the in-house feature run is
unstable (collapses) where ParFlow completes.

**Secondary (recorded, not gating):** wall-clock per run (the sweep-economics read).

**Honesty labels:** deltas at matched dt/grid within each code; cross-code absolutes NOT compared (operator-split
gap); single feature, one storm, one geometry — a direction test, not a full validation.

---

## Results — ATTEMPT 1 (single 0.15 m tunnel): INCONCLUSIVE (confounded)

| code | baseline | feature | delta | notes |
|---|---|---|---|---|
| in-house | routed/R=0.4522 | routed/R=0.4380 (intake/R=+0.0037, **\|bal\|/R=5.2%**) | **−1.42 pp** | ~40-50 s/run |
| ParFlow | 0.918 (infil 0.1478) | 0.918 (infil 0.1478) | **0.00** | identical to 4 sig figs; ~1m45/run |

**Verdict: INCONCLUSIVE — three confounds, not a real disagreement:**
1. **Feature too small to signal in ParFlow.** 0.15 m tunnel = 0.19 % of the 3×4 m surface at ~2.4 cells
   across → negligible/under-resolved. ParFlow (conservative) correctly reports ~0. Not "no effect" — "too
   small to measure at domain scale." (Matches the validated in-house single-tunnel −0.6 pp = small; the −21 %
   was a continuous TRENCH.)
2. **In-house −1.42 pp is largely PHANTOM.** Runoff drop (1.42 %) EXCEEDS actual intake (0.37 %), and \|bal\|
   = 5.2 % — most of the apparent effect is conservation error, not interception. Cause: the hydrostatic
   water-table IC put the feature column in saturated soil, breaking the storage-buffer bound (validated case
   used a drier FC IC → 0.22 %). **Finding: the instant-saturation abstraction's conservation is regime-fragile
   (degrades badly with a saturated antecedent).**
3. **Base-BC + metric mismatch.** In-house = closed base, overland-only metric; ParFlow = open lateral-GW
   drain, overland+GW LUMPED metric. A real feature effect (overland→infiltration→GW) is invisible in ParFlow's
   lumped metric AND its infiltrated water exits as GW instead of staying to reduce runoff.

**→ Redesign needed (ATTEMPT 2):** (a) a BIGGER feature (a **trench along the convergence line** — the
in-house-validated −21 % regime, a signal well above the noise floor in both codes); (b) **matched closed base**
in ParFlow (no lateral GHB) so infiltrated water stays and total outflow = overland-only, matching in-house;
(c) an IC where in-house conserves (FC, its validated regime — applied to both codes). This isolates the real
question: does the in-house abstraction reproduce ParFlow's resolved TRENCH effect.

---

## ★ DECISION (Arik, 2026-07-01): ParFlow-PRIMARY — retire the in-house feature layer for this endeavor

**Attempt 2 was NOT run.** Arik decided on the accumulated evidence, which is sufficient without a cleaner
comparison:
- **In-house cannot resolve features** (W0a: brute-force material zone collapses at realistic size — a solver
  formulation limit, not fixable by mesh/edge/Jacobian).
- **Its instant-saturation abstraction is conservation-fragile** (attempt 1: 5 % with a wet antecedent, the
  phantom exceeding the signal; 3 % at the trench extreme; only 0.22 % for a single feature in dry soil).
- **Its operator-split baseline has no clean converged absolute** (the ~24 pp gap vs monolithic; route_substeps
  calibrated-not-convergeable — see the W1 finding).
- **Its speed edge is modest** (~2× at this scale) and would not survive ParFlow parallelization.
- **ParFlow does what in-house cannot:** resolves the feature (W0b, with analytic Jacobian + tol 1e-6), gives a
  grid-converged partition (0.909→0.908), and carries published DOE/CONUS validation pedigree.

**New posture:** ParFlow is the primary (likely sole) engine for this endeavor. PIDS features = resolved
high-K material zones in ParFlow (W0 proved viable). The in-house Richards+overland base engine remains a
validated historical asset but is **not** the vehicle here; the in-house feature layer (embedded + instant-
saturation) is **retired for this endeavor**. See the reframed strategy + the open credibility-independence
question (what provides the independent cross-check now that in-house is not the primary).
