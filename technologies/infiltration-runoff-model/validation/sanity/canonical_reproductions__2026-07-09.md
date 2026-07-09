# Canonical ParFlow reproductions (hillslope + Little Washita) — RECORD (2026-07-09)

**What & why:** Arik's pivot — move off our own synthetic tilted-V constructions and run
ParFlow's OWN published, community-validated cases unmodified on our image, then embed PIDS
features into them. This is the credibility-independence step from the 2026-07-01 strategy reset
("not our toy geometry"). Two-stage plan per Arik: (1) reproduce the standard cases; (2) add PIDS
features and rerun. Sequencing (Arik): **hillslope first, then Little Washita (var_dz → CLM)**.
Hillslope resolved to **reproduction-only** (Arik) — its thin near-impermeable skin has no
subsurface for a trench/drywell; PIDS features go into Little Washita where depth is natural.

Decks + inputs: `parflow/cases/canonical/` (physics verbatim; only IO/harness modified — see the
README). Runs live in WSL `/root/parflow-runs/canonical/` (gitignored).

## Stage 1a — Kollet–Maxwell tilted-V hillslope: REPRODUCED ✓

`overland_tiltedV_KWE.py`, 5×5×1 thin skin (DZ 0.05, perm 1e-7 ≈ impermeable → overland-only),
two planes (x-slope ∓0.01) draining a central channel, y-slope 0.01; heavy rain (−0.01) then
recession; Manning 3e-6. Runs SIX solver configs (OverlandFlow + OverlandKinematic, each ×
Jacobian/preconditioner variants).

- **All 6 configs solve cleanly** on ParFlow 3.15.0 (no errors), full press/satur series written.
- **Canonical hydrograph** (from `tv_hydro.py`, surface storage + Manning outlet flux):
  storage 0 → **0.93 m³ peak at rain's end (step 2)** → smooth monotonic recession; outflow
  peaks **~6.6 m³/h** then recesses. Textbook rise→peak→recession.
- **V-catchment form:** at peak the central channel column holds **3–4× the ponding** of the side
  planes and accumulates toward the outlet — water routes down the V as it should.
- **Formulation agreement:** original OverlandFlow vs newer OverlandKinematic give the same-shape
  hydrograph, peak outflow within ~10% (5.98 vs 6.59 m³/h) — consistent with the deck's own
  verification claim (residual = the deliberate zero-channel vs sloped-channel setup difference +
  upwinding). Surface-storage relative diff (26%) is inflated by sub-mm ponding magnitudes.

Reproduction basis: physical hydrograph (not bit-exact vs `correct_output`, which is
cross-version fragile and whose ref path 404'd at `master`).

## Stage 1b — Little Washita `var_dz` (pure ParFlow, rain-forced): REPRODUCED ✓

`LW_var_dz.py`, real LW domain 45×32 (×1 km) × 6 var-dz layers (dz = [2,2,2,2,2,0.1] m, total
10.1 m), seeded TurnBands heterogeneous K (GeomMean 1.43e-4 m/h, σ 1.2), constant 100 mm/y
recharge via OverlandFlow BC, TFG, IC hydrostatic (−10 m at top). Slopes = the repo's real
`lw.1km.slope_*.10x.pfb`.

- **Ran successfully** on ParFlow 3.15.0; 11 press + 11 satur dumps.
- **Real topography loaded** — slope_x ∈ [−0.755, 0.712], slope_y ∈ [−0.802, 0.613].
- **Physical drainage state** (from `lwvdz_check.py`):
  - subsurface storage rises monotonically under recharge (937M → 1181M m³);
  - **surface water ponds up in the stream network** (0 → 57M m³ over the domain);
  - final saturation min 0.12 / mean 0.43 / max 1.0; **1448 / 8640 cells at/near saturation**
    (the valley/channel network);
  - wettest surface cell = a stream cell: ponded surface (+0.9 m) over a partially-drained column.

Reproduction basis: physical water-balance + drainage pattern (bit-exact comparison N/A — seeded
random K field is not version-portable).

## Status / next

- 1a ✓, 1b ✓ (this record).
- **1c — LW CLM flagship (`LW_Test.py`):** pending — real NLDAS met forcing + calibrated Gleeson
  50-layer subsurface + land-surface ET; image HAS CLM built.
- **Stage 2 — embed PIDS features + rerun:** pending. **Open design fork:** at LW's 1 km
  resolution a literal PIDS trench/drywell (sub-meter) is UNRESOLVED — embedding means either a
  sub-grid equivalent-K representation (Tier-P) of selected cells, or refining a sub-region to
  resolve a feature. Also: var_dz's gentle constant recharge is a drainage/spin-up forcing, not a
  storm — a runoff-capture demo may want an event forcing. To be decided with Arik before
  pre-registration.
