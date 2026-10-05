# The scoped dense baseline {M23, M24, M25, M26} + the binned hydrograph — ADOPTED (2026-10-04)

**Decision.** Arik, 2026-10-04: "Proceed with a then c". Choice (a) is in the W4b-1h record, §10.6.

**Status.** This is the **scoped baseline** for end-of-event comparisons on the two constructions below. It is not a
validated default. Every later package compares against it, and any change to it is a new registered M-number. The results
registered on it stay cited.

## 1. What is adopted

**The host.**
- **The pad (V2b):** `w4b1h.m26_cfg("pad")`.
  - `w4b_ladder.box("pad", "loam", 0.25, sumps=True, velocities=True)`;
  - `seal_footprint=True` (M23: the sump line sealed below its top cells);
  - `seal_extra = ((19, 6), (20, 6))` (M26 (a): the tail columns sealed below the top cell, not as pits).
- **The contour box:** `w4b1h.m26_cfg("contour")`, which is W4b-1f's represented contour host with `seal_footprint=True`.

**The network.**
- `w4b_ladder.chain(cfg, kind, S_drain − C_top, profile="discrete")`.
- M26 (b): C_top is the open top cells' loam capacity to saturation from the initial state (`w4b1h.m26_capacity`). It is
  9.6248 L on the pad (21 top cells) and 4.4679 L on the contour (10 top cells).

**The coupler,** as in `w4b1h.stage_D`:
- `refine` per level (`w4b1g.D_REFINE`), `submodel_dt_frac=1/64`;
- `mapping="layers"`, `elevation=True`, `feedback=w4b_ladder.FEEDBACK_1D`;
- `capacity_law="axial"` (M24);
- `min_chunk_frac=0.5` (M25, the sliver rule);
- `contact="lumped"`.
- Matched controls share the schedule (identity checked).

**The metrics.**
- **The OUTCOME:**
  - the end arrest and the all-lane reduction on the solver's `overlandsum` lanes;
  - the binned hydrograph on the references' frame grid (W4b-1g record §3).
- **The target:** T′. That is the dense ×10 reference, 148.961 L, with the band [142.8, 155.1] L. It is a named
  finite-resolution reference (W4b-1g record §11.4).
- **INTERNAL only:** the per-chunk peak.

## 2. The evidence

All of it is registered from the construction, not fitted (W4b-1h record §0, §4, §5):
- **V2b's gap arrest:** 149.744 / 149.790 / 149.904 L at L1 / L2 / L4. The spread is 0.16 L; L4 is +0.94 L from the
  dense reference.
- **All lanes:** 140.753 L at L4 against 141.934 L.
- **The contour (C3″):** end storage P within −0.5 / −0.9 / −1.2 % of the resolved run; `overlandsum` within +1.6 %.

## 3. Scope

- **Constructions:** the V2b pad and the contour box, loam.
- **Event:** the references' single storm, 0.5 m/d for 0.6 d with a 0.3 d recession, from the hydrostatic initial state
  at Z_WT.
- **Claims:** end-of-event comparisons only.
- **Not claimed:** retention across other storms, other antecedent states or repeated events, and any transient
  hydrograph.

## 4. Named limitations (each separate)

1. **Transient timing.**
   - **The early-storm deficit** is on the feature side: −31.8 L at 0.129 d, insensitive to the tested chunk refinements.
     Package (c) diagnoses it.
   - **The mid-storm is chunk-sensitive.** The storm increment is 174.18 / 162.82 / 160.57 L against the dense 158.49 L.
   - **A binned hydrograph does not remove** the cumulative early error.
2. **The contact pathways.**
   - The lumped contact's storm pathways are wrong. Its band loses 82–84 L, where the resolved side walls in layers 6–14
     gain 15.7 L. It has no top-layer lateral gain (resolved −75.3 L on the side walls) and no deeper loss.
   - C1's rule fails on the contour.
   - K1 is not adopted.
3. **Storage beyond full capacity.**
   - M26 is a full-capacity correction. It matches the top cells' storage only once the vessel is full (W4b-1h record
     §10.2).
   - It is untested where the top cells or the vessel do not fill, under drying, and over repeated events.
   - M26's smaller effective porosity raises the vessel's level: by 14.9 mm at a uniform 100 L.
4. **The reference.** T′ comes from a finite-resolution reference, and there is no spatial-convergence result.
5. **The numerics.**
   - M25 bounds the per-chunk peak artifact but does not remove it.
   - C3″ L1 carries one flagged chunk (index 8).
6. **The soil.** Loam only. The clay limitations (W4b-1d diagnostics: the far side limited, non-monotone halving) are not
   addressed.

## 5. How it is used

- **Later packages compare against these archives:** `~/parflow-runs/w4b1h/D_m26_<lv>`, `C3pp_<lv>`,
  `W4b1h_D_A1.json` and `W4b1h_D_storage.json`.
- **A transfer case** (V4 / V8 or the sparse closure) builds on this construction and names §4's limitations. Its
  validation includes a case that does not fully wet the top cells or fill the vessel.
