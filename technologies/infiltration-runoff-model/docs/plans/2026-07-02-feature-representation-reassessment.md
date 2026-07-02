# Feature-Representation Reassessment — step back after the resolve-the-feature walls

**Date:** 2026-07-02 · **Status:** rev. 2 (post-Codex; §10) — direction "two-tier + probes" APPROVED by
Arik 2026-07-02; commit pending probe results · **Trigger:**
both the in-house model and ParFlow blow up gradients when fine-scale features with wildly different
hydraulic properties meet sharp wetting fronts — yet representing exactly those fronts, into and out of
PIDS features, is the point of PIDS. This doc reviews the last ~10 days of approaches, adds the
feature-representation literature review we never did (our 2026-06-22 surveys covered overland *routing*
only — `../../../../docs/plans/2026-06-22-overland-flow-sequential-coupling-decision.md`), and reassesses.

---

## 1. What we tried (2026-06-22 → 2026-07-01) and where each broke

| # | Approach | Representation | Outcome |
|---|----------|----------------|---------|
| 1 | Monolithic coupled overland + convergent clay demo (06-22) | features via prescribed-rate source | dt-collapse/sawtooth on convergent clay → sequential-overland pivot |
| 2 | Sequential operator-split (06-23, shipped `f7c48d8`) | features deferred | overland goal met; documented limit: **near-saturation no-Ss fragility** |
| 3 | Blocked-`[ψ,H_f]` embedded conveyance (planned 06-28, built 06-29) | 1-D feature block in Newton | **retired** — could not be made both physical and conservative at network scale; divergent solve path made the runoff delta unmeasurable (`validation/sanity/feature_runoff_dt_convergence__2026-06-29.md`) |
| 4 | In-house resolved high-K zone (scope 06-29, W0a 06-30) | resolved material zone | **DEAD** — `!!COLLAPSE` at `mindt≈5×10⁻⁸ d` at 2 AND 6 cells across, hard and graded edge; root cause = coarse-sand constitutive curve near saturation under the operator-split **with no specific storage** (formulation gap, not mesh/Jacobian/contrast) |
| 5 | ParFlow resolved high-K zone (W0b 06-30 → W2 07-01) | resolved material zone | **WORKS in an envelope**: analytic Jacobian + `ResidualTol=1e-6` mandatory; trench Δrunoff **−13.8 pp grid-converged** (NX 48/72/96). Walls: (a) timestep-collapse — dt-fixable (`PF_SUBSTEPS`); (b) **feature × thin-top-cell stiffness wall** — NOT dt-fixable (identical stall at SUBSTEPS 20/40); (c) w=0.15 stalls at tol 1e-6; completion non-monotonic in (grid, tol) |
| 6 | H2H: in-house instant-saturation vs ParFlow resolved (07-01) | abstraction vs resolved | **INCONCLUSIVE** (3 confounds); the in-house −1.42 pp was largely **phantom** — conservation error 5.2 % exceeded the 0.37 % intake signal at a wet antecedent → instant-saturation abstraction is conservation-regime-fragile (5 % wet / 3 % trench / 0.22 % dry) |
| — | *(historical contrast)* M4 embedded WI layer (through 06-16) | 1-D sub-grid exchange | **numerically TAME — no gradient explosions ever**; validated vs resolved refs: disperse 2.2–5.7 %, drain 2.7–4.4 % relL2; binding limits: homogeneous LOAM scope, host-control = WI-era only, layering/multi-feature untested; coupled-integrated only to Tier-1 (A1). Records: `validation/sanity/m4_phase4_coupled_review__2026-06-11.md`, `validation/sanity/m4_itemC_resolved_wall__2026-06-16.md` |

Outcome of #6: the 07-01 strategy reset (`b42773a`) — ParFlow-PRIMARY, **retire the in-house feature
layer** (`feature.py`, `wi_exchange.py`, `sorptive_closure.py`).

## 2. The common failure mechanism

The feature wall is a **capillary-barrier interface** (van Duijn–de Neef entry-pressure physics). Under
tension, the coarse fill is the *drier, near-non-conductive* side — its kr is collapsed by orders of
magnitude. When a wetting front arrives, the interface must locally approach saturation before the feature
switches on; the switch traverses ~10⁶ in kr across one cell face, and the Newton system's conditioning
collapses exactly at front arrival (intake) and front exit (exfiltration). Amplifiers: contrast magnitude
(ours: 5,838×), thin cells (aspect ratio stresses multigrid coarsening), tight nonlinear tolerance, and —
in-house specifically — the **no-Ss assumption** (degenerate storage term at saturation; ParFlow's small Ss
regularizes this) and **consistent-mass Galerkin FEM without kr upwinding** (spurious front oscillations;
monotonicity requires upwinding — Forsyth & Kropinski 1997). ParFlow survives much longer because it has
the FV robustness stack (upwind kr, Ss, line search, multigrid), but it hits the same wall at the
contrast × thin-cell × tolerance corners.

So the failures across both codes are one phenomenon, not two coincidences — and it is a *known* phenomenon.

## 3. What the literature says (sweep 2026-07-02; citations §9)

**(a) No mainstream operational model resolves drains/trenches as grid-scale porous zones. None.**
DRAINMOD/SWAP use analytical drainage laws (Hooghoudt/Kirkham/Ernst); MODFLOW uses the DRN head-dependent
conductance sink; HYDRUS-2D/3D uses seepage-face nodes or the **Vimoke–Taylor (1962) effective-conductivity
correction** — collapse the drain to one node and correct the local K for the radial convergence the grid
can't resolve (the soils-world Peaceman index); MODFLOW-USG/6 couples 1-D **CLN** network elements
implicitly; **HydroGeoSphere — which CAN mesh drains as 1-D line elements — recommends seepage nodes
instead**, citing convergence difficulties and cost (De Schepper et al. 2017). A code that had the choice
chose representation.

**(b) The sub-grid toolbox is mature:** Peaceman well index; EDFM/pEDFM; conforming lower-dimensional DFM
(DuMux/PorePy/MRST); **dual-permeability with first-order exchange Γ_w = α_w(h_f − h_m) for
variably-saturated flow (Gerke & van Genuchten 1993)**; MACRO (kinematic-wave macropores).

**(c) Closest analog to a PIDS tunnel: kernel-regularized 1D-in-3D embedded Richards** (Koch et al.
2018–2022, DuMux root-water-uptake/wells): line feature with along-feature flow + bidirectional exchange,
**provably mesh-independent** (the bulk grid resolves a kernel radius ρ, not the true feature radius), with
a resolved-interface reference method built specifically to validate the cheap scheme. Its known caveat —
line sources under-estimate sharp rhizosphere gradients in dry soil unless the exchange is made
state-dependent — is *precisely* the problem our M4 layer already solved empirically (Parlange sorptive
gate ≤4.1 % across ~6 orders of Ks; ring-read + capacity throttle; PSS drain closure).

**(d) If one insists on resolving:** the required stack is known — upwind kr, primary-variable switching
(Forsyth 1995; Diersch & Perrochet 1999), entry-pressure interface conditions (van Duijn–de Neef), Vogel
2001 regularization; Kirchhoff transform *breaks* at material interfaces; AMR for Richards is
research-grade, not production. Published fully-resolved trenches exist only at **10¹–10²× contrast in
small 2-D domains** (HYDRUS gravel trenches). **No published field-scale, 3-D, 10³–10⁴×-contrast resolved
trench was found** — our W0b/W2 runs are at or near the published frontier, which is why they feel like it.

**(e) ParFlow specifics:** PFMG is the fast-but-least-robust preconditioner; **SMG is the robust choice for
high-contrast/thin-cell problems** (Jones & Woodward 2001); MGSemi now works with the true Jacobian;
Eisenstat–Walker adaptive forcing is available (we run `EtaConstant 1e-3`). **Our deck has only ever used
PFMG** — the "feature × thin-cell wall" is established *at PFMG only* and is therefore config-conditional
until probed. ParFlow wells are prescribed flux/pressure only — no native Peaceman exchange — so a native
ParFlow sub-grid feature means an equivalent-property zone, not a WI well.

**(f) Practice:** MAR trench studies use equivalent properties/lumped head-dependent exfiltration; SWMM LID
represents an infiltration trench as three stacked reservoirs. Operational green-infrastructure practice is
at the far *lumped* end, not the resolved end.

**Synthesis: the field's answer to our exact problem is REPRESENT, don't resolve** — validated where
possible against small resolved references. Resolving at our contrast is not "hard but standard"; it is at
the edge of what anyone publishes, and every production lineage routes around it.

## 4. Reassessment of the 07-01 reset

**What stands:** ParFlow as truth-owner (it resolves in an envelope, grid-converges, has pedigree); the
in-house brute-force resolved path is dead (formulation-level, not tuning-level); the in-house
operator-split has no clean converged absolute; the speed edge was modest.

**What over-rotated:**
1. "Conservation-fragile" indicts the **instant-saturation abstraction** (the 5.2 % phantom), *not* the M4
   WI layer — which never suffered a solver failure and carries 2.2–5.7 % / 2.7–4.4 % validation vs
   resolved references. The reset retired both under one heading.
2. The reset retired the existing representation layer **without designating a successor** for the
   regimes ParFlow-resolved cannot reach (it did not *forbid* future representation — precision per
   Codex #12):
   narrow features (w=0.15 stalls at tol 1e-6 today), near-surface-refined features (the thin-cell wall),
   many-feature networks (every feature multiplies the stiffness corners), field scale (grid count), and
   fast design/placement iteration (fine rungs cost ~10² min *per run*).
3. The 06-29 scope doc had already written down the correct architecture and the reset dropped it:
   *"use the resolved single-feature run as the TRUTH that calibrates the cheap sub-grid funnel-factor for
   networks + future placement optimization."*

**Two honesty caveats on "ParFlow = truth":** (i) the wall/envelope claims are PFMG + EtaConstant-
conditional — solver-config probes were never run; (ii) a converged ParFlow trench is the converged
solution of a *chosen porous representation* (sand vG curves) of what is physically an engineered
gravel/void feature (near-zero capillarity, entry behavior, free-surface storage). Tier-R references
validate *numerics*; column/field data must eventually anchor the intake/exfiltration *laws*.

## 5. Proposed architecture: two tiers

- **Tier R (reference — ParFlow, resolved):** unit-cell and trench references *inside the proven envelope*
  (uniform-z near the feature, per-case horizontal ladders, frame-audited, W0b solver settings). Owns the
  converged **numerical** deltas and feature-response curves — of the *chosen porous representation* (§4
  caveat ii). This is W2 continued — the unit-cell was already chosen as phase 2. **T-R2 (independent of
  the probes, per Codex #14):** the finite-conductance conveyance outlet (replacing the artifact-prone
  `DirEquil` face) is load-bearing for the conveyance archetype and is scheduled as its own Tier-R item.
- **Tier P (production — sub-grid representation):** a represented feature (exchange law / equivalent
  zone / 1-D embedded), **validated against Tier R** where both run, deployed in the regimes Tier R cannot
  reach. This is what the literature does, and what the 06-29 scope doc prescribed.

**Discriminating experiments before choosing Tier P's implementation (cheap, reuse committed W2 infra):**

- **E1 — Ks-saturation sweep** (all rungs **closed-base `PF_NOGW=1`**, w=0.30, coarse 48×20×16, identical
  grid/storm/IC; Codex #1): ladder `PF_FEAT_KS ∈ {0.864, 8.64, 86.4, 8640}` + the banked 864 rung. The
  fill's retention shape (α=14.5, n=2.68) is held fixed **by design** — E1 sweeps the *Ks axis only*; the
  retention-shape axis is explicitly out of scope (Codex #4 reframe; a future probe if E1 is ambiguous).
  **Pre-registered criteria (binding, set before any run; Codex #2/#5):** a rung is *valid* iff 41/41
  frames + storm complete (`analyze_run` stall flag clear). **K\*** = the smallest Ks such that every rung
  ≥ K\* is valid with |Δ(Ks) − Δ(864)| ≤ 1 pp, *including* the 8640 top rung (upward insensitivity —
  without it, NOT saturated). "**Saturates**" iff K\* ≤ 86.4. Saturation judged on the same-grid coarse
  ladder, then **classified only after one 96×40×16 confirm at K\*** passes |Δ₉₆(K\*) − (−13.78 pp)| ≤ 1 pp.
  Non-monotone / stall-dependent patterns → no classification; diagnose first.
- **E1b — contrast × wall interaction rung** (Codex #4): re-run the thin-cell wall case (feat w=0.30,
  zg1.15, SUBSTEPS=20, PFMG) at K\* (or 86.4 if E1 fails). Discriminates whether the stiffness driver is
  the Ks *magnitude* (milder contrast opens the wall) or the kr(ψ) *shape* switch (it doesn't).
- **E2 — solver-envelope probe (one factor at a time, pre-declared order; Codex #7):** walls = (A) feat
  w=0.30 zg1.15 SUBSTEPS=20 [stalls PFMG @ SUBSTEPS 20 *and* 40]; (B) feat w=0.15, tol 1e-6, SUBSTEPS=5
  [stalls PFMG]. Variants per wall, in order: (1) `PF_ETA=Walker2` (PFMG held); (2) `PF_PRECOND=SMG`
  (EtaConstant held); (3) SMG+Walker2 only if both singles fail; MGSemi reserve. **"Wall opened"
  (binding; Codex #9)** = 41/41 frames + storm phase complete + no partial-storm artifact + the variant
  passes the control. **Answer-invariance control (Codex #8):** each variant also runs on the banked valid
  case (feat w=0.30 nogw uniform-z coarse); |frac_variant − frac_PFMG| ≤ 0.1 pp = pass, ≤ 0.5 pp = flag
  (usable with caution), > 0.5 pp = variant REJECTED (it moves the answer, not just convergence).
- **E3 — conditional (only if Tier P = in-house embedded): redo the H2H right** — w=0.30 trench (signal ≫
  phantom), matched closed-base BC + overland-only metric, FC *and* wet antecedents, conservation ledger
  fixed first. Gate: |Δ_in-house − Δ_ParFlow| ≤ 2 pp with |bal| ≤ 0.5 %.

**Decision table (replaces the two-branch rule; Codex #10/#11 — all conclusions scoped to this case:
clay, this storm/geometry, closed-base infiltration-trench reading; conveyance/drain-open and networks
carry their own gates):**

| E1 outcome | E2/E1b outcome | Tier-P direction |
|---|---|---|
| saturates | any wall opens (solver variant or E1b) | equivalent-zone *in ParFlow* carries the W4 sweeps; in-house revival optional (speed / field scale) |
| saturates | walls persist incl. E1b at K\* | stiffness is kr-*shape*-driven → resolving near thin cells is out at any contrast → Tier P = exchange-law (E3 gate); Tier R restricted to the uniform-z envelope |
| does NOT saturate | wall opens | delta genuinely Ks-controlled → equivalent-zone INVALID; Tier R at true Ks in the (wider) envelope; Tier P = exchange-law with explicit conveyance (E3) |
| does NOT saturate | walls persist | as above, and the envelope stays narrow → Tier-P urgency highest; consider the DuMux evaluation in parallel with E3 |
| ambiguous / non-monotone | — | stop; diagnose (frame-audit, per-rung logs) before classifying |

## 6. Options compared

| Option | What it is | Cost/risk |
|--------|-----------|-----------|
| **A. ParFlow-only, envelope** | stay resolved-only; W4 sweeps for wide features on uniform-z | cheapest now; no path to narrow features, networks, field scale, fast iteration; accepts PFMG-conditional walls unprobed |
| **B. Two-tier (recommended)** | Tier R ParFlow truth + Tier P representation chosen by E1/E2(/E3) | small probe cost now; keeps the reset's truth-owner decision; restores a production path; evidence-driven Tier P choice |
| **C. Revive in-house embedded immediately** | commit to Tier P = WI/funnel now, E3 as gate | restores two-code independence + field-scale path; skips the cheaper discriminators; inherits coupled-integration + ledger work up front |
| **D. DuMux 1d-3d evaluation first** | adopt the literature-grade mixed-dimension framework | best machinery; heaviest migration (C++/gmsh toolchain); duplicates much of validated M4 |
| **E. In-house resolving numerics stack** | upwind kr + variable switching + entry-pressure interfaces in DOLFINx | research project; contradicts the reset's findings; two-tier makes it unnecessary |

**Recommendation: B.** Run E1 + E2 now (~a day of compute, mostly unattended), unit-cell Tier R next,
choose Tier P's implementation from the evidence. The 07-01 reset's core (ParFlow owns numerical truth)
stands; its
"retire representation entirely" clause is softened to "representation is Tier P, pending validation
against Tier R" — which also re-opens the **credibility-independence** answer (two genuinely independent
codes agreeing where both run) that the reset left void.

## 7. Non-goals of this doc

Not re-deciding overland coupling (sequential stands), not un-retiring instant-saturation's conservation
behavior (E3 gates that), not committing to DuMux, not scoping W4.

## 8. Honesty ledger

- The "feature × thin-cell WALL" and "w=0.15 stall" are **PFMG + EtaConstant-conditional** until E2 runs.
- The −13.8 pp converged delta is for **one soil (clay), one storm, one geometry, w=0.30 only**; 0.15/0.60
  remain coarse lower bounds.
- Literature sweep is web-based (2026-07-02, one pass): no published resolved trench at our contrast was
  *found* — absence of evidence, flagged as such. Koch-method quantitative accuracy vs resolved refs was
  not extracted numerically.
- The M4 layer's validation is scope-bound (homogeneous LOAM, single feature); Tier P revival inherits the
  documented open items (layering, multi-feature, coupled integration).
- E1 sweeps the Ks axis only — the fill's retention-shape axis (α, n) is untested by these probes.

## 10. Codex adversarial review (2026-07-02) — findings & dispositions

Fresh Codex re-run (the first launch timed out); 15 findings. **Accepted:** #1 E1 BC unspecified → all
rungs pinned `PF_NOGW=1`; #2 no binding saturation criterion → pre-registered K\* rule (§5), gate logic
unit-tested (`test_probe_gates.py`) before any probe ran; #3 ladder mismatch → 5-point ladder in §5;
#5 coarse-only misclassification risk → same-grid ladder + mandatory 96-rung confirm at K\*; #6 deck not
runnable for E2 → `PF_PRECOND`/`PF_ETA` knobs + tag suffixes added (TDD, `test_sweep_tags.py`, committed
default tags pinned byte-identical); #7 variant ambiguity → one-factor-at-a-time pre-declared order;
#8 answer-invariance control → formalized with pass/flag/reject bands; #9 "wall opened" undefined →
binding definition in §5; #10 decision-rule edge cases → decision table; #11 over-strong conclusion →
scoped to this case; #12 "retired ALL representation" overstated → reworded (§4); #13 M4 claims uncited →
records cited (§1); #14 finite-conductance outlet hidden behind probes → elevated to T-R2 (§5);
#15 "truth-owner" → "numerical-truth owner". **Reframed (#4):** E1 is a controlled single-axis (Ks)
experiment — "property-controlled" label dropped; the retention-shape axis is declared out of scope; the
underlying stiffness-driver ambiguity Codex surfaced is addressed head-on by the new **E1b** interaction
rung rather than by widening E1.

## 11. Probe results (2026-07-02) — VERDICT

Full record: `validation/sanity/feature_probes_E1E2_porosity__2026-07-02.md`. Summary:

- **Porosity correction (found during E1 verification):** v1 saved θ with the matrix porosity inside the
  fill → every feature delta overstated ~0.7–1.9 pp. Fixed (TDD; legacy-npz correction + per-cell deck).
  **Corrected converged headline: ≈ −12.9 pp** (was −13.8); v1 record carries a ⚠ CORRECTION block.
- **E1: SATURATES, extreme form — the delta is Ks-INDEPENDENT** (spread 0.0003 pp from 5.8× to 58,000×
  contrast; K\* = 0.864; 96-rung confirm at K\* = −12.84 vs −12.85 ref, PASS). Mechanism: retention-contrast
  storage (dry-starting reservoir), supply-limited intake; **unit-cell-scale scope, exhausts at storm end**.
- **E1b + E2: both PFMG walls are contrast/preconditioner-conditional, not physical.** SMG opens both
  (answer-invariant, 0.000 pp control); E1b opens wall A at 58× under plain PFMG. Near-surface feature
  convergence ~~ESTABLISHED~~ *(superseded — DOWNGRADED to "supported" in the post-verdict review
  paragraph below: the all-SMG baseline control stalls, so the 0.04 pp comparison is cross-
  preconditioner)*; w=0.15 runs at tol 1e-6. Walker2 rejected (stalls the valid case).
- **Decision-table row hit: E1 saturates + walls open → Tier P = equivalent-zone INSIDE ParFlow** (mild
  contrast, width-normalized-consistent across every tested grid), single code through W4; in-house
  embedded revival stays optional (E3 gate) for speed/field-scale/credibility-independence.

**Post-verdict Codex findings-review (same day; probe record §6):** 11 findings, all dispositioned. The
critical one (#1) REFRAMED the headline: the ladder was confounded by **effective-width quantization**
(center-in-box gives 4/8/10 columns = 0.25/0.333/0.3125 m across NX 48/72/96); width-normalizing collapses
ladder AND width sweep to one constant — **≈ −41.1 pp runoff reduction per meter of trench width
(±0.01 pp/m over five geometry realizations); a true 0.30 m trench ⇒ ≈ −12.3 pp.** The per-width response
was grid-converged from the coarse grid all along; "coarse under-counts 25 %" and "0.15/0.60 lower bounds"
are RETIRED. Also: the storage mechanism is now quantitative (Δ = fill drainable storage / rain); the
near-surface claim is DOWNGRADED to supported (the all-SMG baseline control stalls — **neither
preconditioner dominates; SMG is a per-case lever**); the 86.4 SMG fill is a labeled deviation from the
PFMG-only pre-registration (conclusion robust without it).

## 12. Architecture verdict (2026-07-02, discussed with Arik)

The question — *can a modified ParFlow or modified in-house model incorporate realistic connected PIDS
features (infiltration/storage/conveyance), or is there a fundamental Richards mismatch?* — answered:

- **No fundamental mismatch — with Richards as the SOIL HOST.** Every soil-side process PIDS needs
  (sharp intake fronts, capillary barriers, exfiltration, unsaturated redistribution) is Richards' home
  turf and is validated somewhere in our stack (Tier-R resolved unit cells; the M4 exchange laws).
- **Monolithic single-continuum resolution IS the mismatch — now evidence-based.** Every monolithic
  attempt failed the same way (in-house resolved zones: formulation-dead [no-Ss degeneracy]; the
  blocked-[ψ,H_f] Newton: not physical + conservative; ParFlow at extreme contrast × thin cells:
  per-case conditioning pockets, completion non-monotonic in grid/tol/Ks/preconditioner); every
  split/represented approach succeeded (sequential overland; M4 laws — zero solver failures ever;
  equivalent-zone at mild contrast). Connectivity makes resolving strictly worse (global conditioning;
  boundary-coupling sensitivity — the DirEquil sign-flip) and representation strictly easier (a routed
  graph exchanging with Richards — the sequential-overland pattern, buried).
- **The feature INTERIOR is partially outside Richards' validity:** partially-saturated fast flow in
  coarse fills is macropore/film-regime physics (why MACRO uses a kinematic wave); open segments are
  conduit flow. The regime structure rescues this: features are either dry-waiting or full (fill <0.1 d
  in the tested storm), and a full fill is plain Darcy conveyance. The interior needs ~3 numbers
  (storage volume, interface conductance, conveyance capacity), not a PDE — E1 proved the interior
  dynamics are budget-irrelevant at unit-cell scale.
- **Both "modified" paths are concrete:** ParFlow = Tier R + optionally an operator-split network
  SIDECAR exchanging via per-step source terms (the CLM coupling pattern — no fork of the C core);
  in-house = the M4 laws + a routed 1-D network per the sequential pattern + an Ss-style saturation
  regularization (the W0a killer; numerics, not physics), gated by E3.
- **The one core function validated NOWHERE is conveyance-to-outlet** — the load-bearing open hole.
  Falsifiers for this verdict are queued as tests: exchange laws failing in the conveyance-limited
  regime, or coupled-network conservation fragility (H2H-phantom-like).

**Forward plan: `2026-07-02-two-tier-feature-roadmap.md`** (Phase A = T-R2 finite-conductance outlet;
B = W4 design-rule sweeps; C = unit-cell + first connected reference; D = Tier-P host decision).

## 9. Key citations

Vimoke & Taylor 1962 (drain effective-K correction; HYDRUS); Fipps, Skaggs & Tanji 1986; Hooghoudt 1940 /
Kirkham 1957 (DRAINMOD; SWAP); MODFLOW DRN (Harbaugh) and MODFLOW-USG CLN (Panday et al. 2013, USGS
TM6-A45); De Schepper et al. 2017 WRR (HGS tile drains → seepage nodes); Peaceman 1978/1983; Ţene et al.
2017 AWR (pEDFM); Gerke & van Genuchten 1993 WRR (dual-permeability exchange); Jarvis MACRO; Koch et al.
2018 VZJ + Koch 2021 JCP (kernel-regularized 1d-3d, mesh-independence) + Koch & Schneider 2022
(resolved-interface reference); Celia et al. 1990; Forsyth, Wu & Pruess 1995; Diersch & Perrochet 1999;
Forsyth & Kropinski 1997 (upwind kr ⇒ monotonicity); Suk & Park 2019 J.Hydrol (Kirchhoff breaks at
interfaces); van Duijn, Molenaar & de Neef 1995 TPM (entry-pressure/extended-pressure interface); Vogel,
van Genuchten & Cislerova 2001 AWR; Crevoisier et al. 2009 AWR (Ross method limits); Jones & Woodward 2001
AWR (ParFlow Newton-Krylov-MG; PFMG vs SMG robustness); Maxwell 2013 AWR (terrain-following grid);
SUNDIALS/KINSOL docs (Eisenstat–Walker); EPA SWMM LID (infiltration-trench three-reservoir abstraction).
