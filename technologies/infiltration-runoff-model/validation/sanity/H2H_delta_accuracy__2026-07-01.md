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

## Results

_(pending — in-house baseline+feature; ParFlow baseline+feature)_
