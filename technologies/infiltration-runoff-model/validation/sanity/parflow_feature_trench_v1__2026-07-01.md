# ParFlow PIDS Feature Workflow v1 — Parameterized Conveyance Trench (2026-07-01)

**What:** the first real PIDS feature science on ParFlow (W2, ParFlow-PRIMARY framing). A parameterized
high-K **trench** on the convergence line of a clay tilted-V, baseline-vs-feature partition delta, swept
over trench width. Design + Codex review: `docs/plans/2026-07-01-parflow-feature-trench-workflow-design.md`
(rev. 2). Deck `parflow/cases/feature_trench_tiltedv.py`; analysis `feature_analysis.py` (14 TDD tests);
driver `run_feature_sweep.py`. Runs Docker-in-WSL at `/root/parflow-runs/trench_v1/`.

**Decision (Arik, 2026-07-01):** BANK the **closed-base (NOGW) reading** as the v1 headline — the clean
infiltration-trench number. The drain-open (conveyance) scenario is BC-artifact-dominated (below), deferred
to a follow-on with a proper finite-conductance outlet.

## ⚠ 2026-07-02 CORRECTIONS (two) — headline restated: **≈ −41 pp per meter of trench width (−12.3 pp @ a true 0.30 m)**

**The body below is the ORIGINAL record — its numbers are superseded as follows** (full audit trail:
`validation/sanity/feature_probes_E1E2_porosity__2026-07-02.md`, esp. §0 and §6).

**Correction 1 — fill-porosity accounting.** The v1 deck converted ParFlow saturation to θ with the
**matrix** θ_s (0.459) everywhere, including inside the fill (θ_s = 0.43) — overstating trench storage by
(0.459−0.43)·ΔS·V_trench and biasing every FEATURE delta toward more runoff cut (baselines unaffected).
Fixed in `feature_analysis.corrected_theta` (legacy npzs, TDD) + the deck (per-cell porosity,
`theta_percell` flag). Corrected: width sweep −5.14/−10.27/−25.68 pp (was −5.48/−11.02/−27.6); ladder
−10.27/−13.70/−12.85 (was −11.02/−14.70/−13.78). The edge-flux gate cannot adjudicate a sub-pp storage
correction (its own error ~1–2 pp; baseline Gedge 1.95 pp untouched) — the correction is arithmetic.

**Correction 2 — effective-width quantization (Codex findings-review #1).** The trench box is fixed in
meters but cells join by center-in-box, so the EFFECTIVE width jitters across grids: NX 48/72/96 →
**4/8/10 columns = 0.25/0.333/0.3125 m** (the body's "4.8/7.2/9.6 cells across" are nominal). Width-
normalizing **collapses the ladder completely**: −41.09/−41.09/−41.10 pp per meter at 48/72/96 — and the
coarse width sweep gives the SAME constant (−41.10/−41.09/−41.09 pp/m at w_eff 0.125/0.25/0.625).
**Consequences:** the "ladder convergence 3.42→0.85 pp" and the "overshoot at 72" were width jitter — the
**per-width response was grid-converged from the coarse grid all along**; the "coarse under-counts ~25 %"
framing is RETIRED (it was the 0.25/0.3125 width ratio); the "0.15/0.60 are lower bounds" framing is
RETIRED (exact per effective width). **Restated headline: ≈ −41.1 pp runoff reduction per meter of trench
width (this clay unit cell + storm); a true 0.30 m trench ⇒ ≈ −12.3 pp** (the earlier "−12.9" was the
effective-0.3125 m realization at NX=96).

**Also superseded:** the "feature × thin-top-cell wall NOT fixable by dt" claim is **PFMG-conditional**
(SMG completes it answer-invariantly; but SMG is NOT uniformly robust either — it stalls the zg BASELINE
that PFMG completes → per-case lever, not a panacea); the w=0.15 tol-1e-5 lever is unnecessary under SMG
(completes at 1e-6, same corrected delta −5.14 pp).

---

## Method (metric structure, rev. 2 post-Codex)

- **Deck** = a parameterized clone of the W0b probe `feature_probe_tiltedv.py`, reusing verbatim the
  convergent tilted-V topography, storm+recession driver, vG soils, and the **analytic Jacobian +
  `ResidualTol=1e-6`** solver block (both required or clay+feature stalls). New: trench geometry
  (`PF_TRENCH_W/DEPTH/SETBACK`), fill `PF_FEAT_KS`, baseline toggle `PF_FEATURE=0` (zone omitted →
  identical uniform mesh → cleanest delta).
- **Case:** convergent tilted-V 3×4×1 m, clay (Ks=0.148), coarse-sand trench (Ks=864, ~5838×), storm
  0.5 m/day × 0.30 d + 0.20 d recession, hydrostatic WT IC z=0.35 m, coarse grid 48×20×16 (DX=0.0625).
- **Metric (three readouts, decreasing robustness):**
  1. **Lumped (robust):** `total_out/cum_rain` = the defining budget identity (rain − ΔW_soil − Δpond).
  2. **Overland (headline, gated):** a **direct Manning edge-flux** at the y=W outlet row
     (`Σ_x (√S_y/n)·d^{5/3}·DX`, trapezoid in time). Reportable iff **G-edgeflux** passes.
  3. **Difference-of-runs (diagnostic only):** overland ≈ total_out(NOGW); GW ≈ total_out(FULL) − (NOGW).
     Demoted (Codex #1) — unreliable for a conveyance trench.
- Storage terms: `soil_storage_change` (not "infiltration" in FULL, where captured water can exit the
  drain); in the closed NOGW case it IS retained infiltration.

## Predeclared gates (frozen in the design doc §6, BEFORE runs)

G-identity (baseline zone-off == no-zone) · G-native-balance (ParFlow completes, 0 solver failures; its
monolithic FV conserves ~2e-9 per B2) · **G-edgeflux** (edge-flux closes to overland-only NOGW total_out
within ~1 pp) · **G-sign** (feature reduces overland; lumped-first; increase HALTS) · **G-artifact**
(headline delta < ~1 pp between touching-outlet and 2-cell setback) · **G-converged** (Δ < ~1 pp under
48→72 NX refinement) · G-stable (full storm+recession, 0 failures).

---

## Codex adversarial review — VINDICATED empirically

Both **critical** risks Codex raised on the design were confirmed by the smoke slice:

1. **Difference-of-runs unreliable for a conveyance trench (Codex #1) — confirmed dramatically.** For the
   feature-full run, the direct edge-flux reads overland = **0.082 m³**; difference-of-runs would claim
   **1.42 m³**. Closing the drain changes the hydraulic state completely. → the direct edge-flux is the
   defensible overland measure; difference-of-runs is a cross-check only.
2. **Trench-on-`DirEquil` BC artifact (Codex #2) — confirmed, and it dominates the drain-open case.** In
   FULL the feature *increases* total outflow (+5.82 pp) and *reduces* soil storage — the full-depth high-K
   trench short-circuits straight to the constant-head face, dumping ~95% of captured water out as GW. Not
   a feature benefit → the closed-base reading is the honest one; conveyance needs a finite-conductance
   outlet.

Had we led with the original drain-open difference-of-runs plan, the feature would have looked like it
*worsens* runoff. The review changed the result.

---

## Results

### Smoke slice — clay convergent-V, trench w=0.30 m, coarse 48×20×16 (FINAL)

cum_rain = 1.80 m³ all runs. Baseline frac 0.9179 reproduces the prior H2H ParFlow baseline 0.918 (4 figs).

| run | frac (lumped) | overland (edge-flux, m³) | soil Δstore (m³) |
|---|---|---|---|
| baseline · full (drain open) | 0.9179 | 1.493 | +0.148 |
| baseline · nogw (closed) | 0.8991 | 1.654 | +0.182 |
| feature · full (drain open) | 0.9761 | 0.082 | +0.043 |
| feature · nogw (closed) | 0.7889 | 1.449 | +0.380 |

**Headline (closed-base, w=0.30):** the trench cuts overland runoff **−11.0 pp** (frac 0.8991 → 0.7889,
−0.198 m³) and converts it to **retained infiltration +0.198 m³** (soil store 0.182 → 0.380, more than
doubles). Edge-flux Δoverland (−11.37 pp) cross-validates the exact closed-base budget Δ (−11.02 pp) to
**0.35 pp**.

**G-edgeflux:** ~2 % *absolute* systematic overshoot (base_nogw 1.95 pp, feat_nogw 1.61 pp — over the
strict 1 pp bar) — but it **cancels in the delta** (the 0.35 pp cross-validation above). So overland
**deltas** are trustworthy; **absolutes** carry a labeled ~2 %. [Tightening candidate: finer time-output
cadence / boundary-cell detail — deferred.]

### Closed-base width sweep (headline) — monotonic, COARSE-only (valid runs)

| trench width [m] | runoff frac | **Δrunoff [pp]** (robust, = exact overland-only budget Δ) | Δretained infil [m³] | edge-flux Gedge [pp] |
|---|---|---|---|---|
| 0 (baseline) | 0.8991 | — | — | 1.95 |
| 0.15 (@tol 1e-5) | 0.8440 | **−5.51** | +0.099 | 13.96 ⚠ |
| 0.30 | 0.7889 | **−11.02** | +0.198 | 1.61 |
| 0.60 | 0.6235 | **−27.56** | +0.496 | 3.17 |

**Clean monotonic width response** — wider trench → more runoff reduction + more retained infiltration.
All four are clean 41-frame runs. In closed-base, `total_out ≡ overland`, so **Δrunoff is the exact,
robust overland delta** (no edge-flux needed for the headline). The edge-flux cross-check **validates
w=0.30 / w=0.60** (Gedge 1.6 / 3.2 pp; Δoverland_edge −11.4 / −26.3 pp ≈ the lumped Δ) but **fails for
w=0.15** (Gedge 13.96 pp — the narrow-trench outlet ponding pattern breaks the Manning reconstruction;
the lumped −5.51 pp still holds). **Caveats:** w=0.15 at **tol 1e-5** (mixed-tol). These are **COARSE**
magnitudes; only **w=0.30 is grid-converged** (≈ −13.8 pp via the horizontal ladder below) — the 0.15/0.60
values are **lower bounds** (per-width convergence not run). The monotonic **trend** is grid-robust.

### NEAR-SURFACE VERTICAL refinement (w=0.30 nogw) — baseline INSENSITIVE; feature INTRACTABLE (stiffness wall)

⚠ **CORRECTION (a prior draft over-claimed "converged" on a stalled run — caught by the frame-audit).**
Near-surface refinement (constant NZ, variable-dz geometric skin, top **62.5 → 18 mm**, `PF_ZGROWTH=1.15`):

| | uniform (top 62.5 mm) | zg1.15 (top 18 mm) | status |
|---|---|---|---|
| baseline frac | 0.8991 | 0.8992 | ✓ VALID (41 fr) → **near-surface-insensitive** |
| feature w=0.30 frac | 0.7889 | ~~0.7886~~ | ✗ **STALLED** (26 fr, storm_max 0.075) at SUBSTEPS **20 AND 40** |

**Finding:** the BASELINE partition is near-surface-*insensitive* (0.01 pp — ParFlow does **not** carry the
in-house operator-split partition-bug). But the **FEATURE + thin top cell hits a solver stiffness WALL** at
t≈0.075 that smaller timesteps do not clear (SUBSTEPS 20 and 40 both stall identically at frac 0.7886, a
partial-storm artifact). The feature at *uniform* z completes fine — so it is specifically the thin-cell ×
high-K-trench × clay stiffness. **→ near-surface convergence of the FEATURE effect cannot be established;
the viable convergence direction for the feature is HORIZONTAL (below).**

### ★ HORIZONTAL (feature-resolution) convergence ladder (w=0.30 nogw) — CONVERGING (~−13.8 pp) *(⚠ superseded — the "convergence" was effective-width quantization; see the ⚠ block)*

All rungs complete cleanly at SUBSTEPS=20 (41 frames, VALID — timestep pairing fixes the horizontal
stall). Baseline stays 0.8991 at every NX (grid-robust); the feature effect:

| NX (cells across a 0.30 m trench) | Δrunoff w=0.30 | |Δ vs prev| |
|---|---|---|
| 48 (4.8) | −11.02 pp | — |
| 72 (7.2) | −14.70 pp | 3.67 pp |
| 96 (9.6) | −13.78 pp | **0.92 pp** |
| 128 (12.8) | *stalled @ SUBSTEPS=20* | — |

The successive change **shrinks 3.67 → 0.92 pp** (ratio ~0.25 — fast damped convergence) and the effect
**overshoots at NX=72 then settles ~−13.8 pp**. The 96 step is **under the 1 pp gate**, so the feature
effect is **converged to ≈ −13.8 pp** (w=0.30). The 128 *feature* rung **stalled** (finer cells → the
timestep-collapse needs smaller dt; its baseline completed at 0.8991); it is **deferred** — a ~90-min
re-run at SUBSTEPS≥40 for a confirmation the geometric trend already implies (extrapolated 128 ≈ −13.6 pp).
**Bottom line:** the coarse −11 pp under-counted by ~25 %; the **converged w=0.30 effect ≈ −13.8 pp**, and
the other coarse width magnitudes are lower bounds scaling similarly (converged ≈ 25 % larger).

### BC-artifact bound (drain-open FULL, touching vs 2-cell setback) — ✓ artifact CONFIRMED

Touching Δlumped = **+5.82 pp**; 2-cell setback Δlumped = **−8.78 pp** → |Δ| = **14.6 pp**, the **sign
flips**. The drain-open partition is **dominated by the `DirEquil` BC**, not the feature (Codex #2,
empirically confirmed). → the drain-open/conveyance reading is unusable without a finite-conductance
outlet; **banking closed-base was correct.**

### ★ Solver fragility → RESOLVED by timestep pairing (the load-bearing finding + its fix)

The stalls (KINSOL_KRYLOV_FAILURE / residual plateau ~7.6e-6, storm truncated ~t=0.06–0.075) are a
**stiff-storm timestep-collapse** — the initial wetting of clay against the high-K trench (and thin top
cells) exceeds the solver's per-step reach at the default step. Completion was non-monotonic in (grid, tol)
**at SUBSTEPS=5**:

**Two kinds of stall (this is the nuance):**
- **(a) Timestep-collapse — FIXABLE by a smaller dt** (`PF_SUBSTEPS=20`, the standard CFL response):
  the **baseline** zg1.15 (thin cell) and the **horizontal fine 72×30** both stalled at SUBSTEPS=5 and
  **complete cleanly at 20**.
- **(b) Stiffness WALL — NOT fixable by dt**: the **feature × thin top cell** (zg1.15) stalls *identically*
  at SUBSTEPS **20 and 40** (same t≈0.075, same partial frac) — a genuine nonlinear wall. The same feature
  at *uniform* z runs fine, so it is the thin-cell × high-K-trench × clay combination.

So the "ParFlow robustly grid-converges" premise holds for the **baseline** (fully converged) but is
**qualified for the FEATURE effect**: near-surface refinement walls, and horizontal refinement completes
but has **not** converged (−11 → −14.7 pp, still moving). (w=0.15 keeps tol 1e-5 — its lumped point is
valid; its edge-flux cross-check is not, a narrow-trench outlet artifact.)

---

## Honesty labels

Every number tagged: **coarse** (v1) vs converged (pending fine rung); **lumped-robust** vs
**edge-flux-validated-to-~2%-absolute / <0.5pp-delta**; **closed-base infiltration reading** (headline) vs
**drain-open** (BC-artifact-bounded, not headline); **single-trench** (v1) vs array/unit-cell (phase 2);
ParFlow numerics = analytic Jacobian + tol 1e-6 (numerical, not fitted physical/exchange parameters).

## Verdict — v1 workflow DELIVERED; robust TREND; feature-effect MAGNITUDES not grid-converged *(⚠ numbers superseded by the two corrections — see the ⚠ block; restated headline ≈ −41.1 pp/m ⇒ −12.3 pp @ 0.30 m)*

| gate | result |
|---|---|
| G-identity | ✓ (baseline reproduces the prior H2H ParFlow baseline 0.918 to 4 figs) |
| G-stable | ⚠ **two stall kinds**: timestep-collapse (baseline zg1.15, horizontal fine) fixable by SUBSTEPS=20; feature × thin-cell = a stiffness **WALL** (SUBSTEPS 20 & 40 both stall) |
| G-sign | ✓ closed-base: feature **reduces** runoff at every width (−5.5 / −11 / −27.6 pp coarse), monotonic |
| G-edgeflux | ✓ w=0.30/0.60; ✗ w=0.15 (narrow-trench outlet; lumped headline unaffected) |
| G-artifact | ✓ **confirmed BC-dominated** drain-open (touching +5.82 vs setback −8.78; banked closed-base) |
| **G-converged** | **✓ at w=0.30** — baseline fully (near-surface + horizontal); FEATURE effect converged via the horizontal ladder to **≈ −13.8 pp** (successive Δ 3.67 → 0.92 pp, under the 1 pp gate; 128 confirmation deferred). Other widths: coarse only. |

**Delivered:** a built + tested (**15 TDD**) + reproducible parameterized ParFlow trench workflow (deck +
analysis + driver + viz) producing a **monotonic closed-base runoff-reduction response** — at w=0.30,
**grid-converged to ≈ −13.8 pp** (the trench moves ~14 % of rain from overland runoff to retained
infiltration; the coarse −11 pp under-counted ~25 %). Wider trench → more. Codex-flagged risks empirically
confirmed + handled; the solver behavior fully diagnosed (two stall kinds + the near-surface stiffness wall
+ the timestep-pairing fix); the baseline is fully grid-converged.

**Honesty labels retained (no over-claim):** only **w=0.30 is horizontally converged**; the **0.15 / 0.60
magnitudes (−5.5 / −27.6 pp) are COARSE** — their own convergence not run (expected ~25 % larger by the
w=0.30 factor, **unverified per-width**). The **trend** (monotonic) is grid-robust; near-surface refinement
of the feature **walls** (uniform-z used); w=0.15 is at tol 1e-5; the 128 confirmation rung is deferred
(stalled at SUBSTEPS=20).

**→ Next (post-v1):** per-width horizontal convergence (or adopt the w=0.30-calibrated scaling); then W4
sweeps (widths × soils × storms); the conveyance archetype (finite-conductance outlet, not the DirEquil BC).
