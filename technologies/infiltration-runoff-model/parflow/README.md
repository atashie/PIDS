# ParFlow — Off-the-Shelf Benchmark for the In-House Forward Model (Pillar 2)

> **Current state (2026-12-14): see [`../STATUS.md`](../STATUS.md).** The banners below are history, newest last; §1 to §3 describe the June 2026 role and are superseded.

> **Siloed track.** Everything about downloading, learning, and documenting ParFlow
> lives in this folder by request — nothing here leaks into `docs/plans/`, the
> in-house model's folders, or the global memory index. Running notes for this
> track go in [`NOTES.md`](NOTES.md), not the global memory.

> **⚠ ROLE UPDATE (2026-07-01/02) — §1/§3 below are SUPERSEDED.** ParFlow is now the **PRIMARY engine
> (Tier R)** for PIDS-feature reference science — the ParFlow-PRIMARY pivot (2026-07-01) and the
> two-tier reassessment (2026-07-02, [`../docs/plans/2026-07-02-feature-representation-reassessment.md`](../docs/plans/2026-07-02-feature-representation-reassessment.md)):
> ParFlow owns the resolved, grid-consistent **numerical truth** for features inside its solver envelope
> (analytic Jacobian + `ResidualTol=1e-6` mandatory; PFMG/SMG = per-case levers; mild-contrast fills
> validated Ks-independent), and a **represented feature network (Tier P)** is validated against it.
> "PIDS features are out of scope here" no longer holds — the feature workflow lives in `cases/`
> (`feature_trench_tiltedv.py`, `run_feature_sweep.py`, `run_probe_ks_solver.py` + TDD analysis). The
> in-house DOLFinx model remains a validated historical asset; its embedded-feature revival is optional
> (E3-gated). Forward plan: [`../docs/plans/2026-07-02-two-tier-feature-roadmap.md`](../docs/plans/2026-07-02-two-tier-feature-roadmap.md).

> **⚠ 2026-09-23 — Tier P is now being BUILT** on ParFlow as a coarse HOST with a represented 1-D network
> sidecar (no fill in the grid): [`../docs/plans/2026-09-23-represented-network-plan.md`](../docs/plans/2026-09-23-represented-network-plan.md)
> (rev. 3). **ParFlow now runs NATIVELY on the Mac** (`LOCAL-MAC.md`, 2026-09-23; no Docker/WSL).
> The resolved feature runs in `cases/` are the VALIDATION SET for that network
> (`extract_reference_series.py` archives their series); the convergence-reach experiment is retired.

## 1. Purpose
ParFlow is the open-source, community-standard integrated 3-D variably-saturated +
overland flow model we stand up **alongside** the in-house [`../forward-model/`](../forward-model/)
to independently cross-check its **accuracy and performance** on PIDS-free *bulk
hydrology* — Richards (subsurface), overland flow, and their coupling.

It is a **benchmark only**, not a candidate production engine. The production-engine
decision is settled: build on DOLFINx/FEniCSx (see [`../DECISION-model-selection.md`](../DECISION-model-selection.md)).
PIDS features (channels / tunnels / barriers) are **out of scope** here — representing
them is exactly what off-the-shelf engines can't do well, and the reason we build custom.

## 2. Status
- **Maturity:** in-setup (started 2026-06-08). **Phase A (install) complete; Phase B started — B1 (Python idiom) + B2 (1-D column) verified 2026-06-08.**
- **Decisions (2026-06-08):**
  - Engine = **ParFlow** (open-source, LGPL-2.1; current release 3.15.0, image `parflow/parflow:latest`).
  - Install = **Docker-first** in WSL2 Ubuntu (native build deferred to the performance-comparison stage).
  - Scope = **bulk hydrology only**.
  - This folder is the **single home** for all ParFlow docs + running notes.
- **Environment (verified 2026-06-08):** WSL2 Ubuntu 26.04 LTS, x86_64, systemd as PID 1,
  passwordless sudo, repo mounted at `/mnt/c/Users/arikt/Documents/GitHub/PIDS`.
  Docker Engine (`docker.io` 29.1.3) installed + smoke-tested 2026-06-08 (see [`INSTALL.md`](INSTALL.md)).

## 3. Why ParFlow, and why "benchmark ≠ production engine"
The factors that *disqualified* off-the-shelf engines as the **production** engine —
uniform grid / no local refinement, no engineered internal BCs (the reverse catch-valve),
closed-source — **do not apply to a benchmark**, whose only job is to independently
reproduce bulk physics on PIDS-free cases. On that role ParFlow is the natural pick:

- Purpose-built coupled **3-D mixed-form Richards ↔ 2-D overland** (Kollet & Maxwell 2006), globally implicit.
- Open, free, **Python-scriptable** (PFTools) → automatable comparison harness.
- **MPI / HPC-capable** → honest performance comparison.
- A **canonical published benchmark suite** (tilted-V catchment; Maxwell et al. 2014 / IH-MIP2) → inherited accuracy anchors.
- **Independent discretization** (cell-centered finite-difference/volume, structured grid) vs. our unstructured **FEM** → agreement is near-orthogonal evidence the physics is right.

## 4. Scientific basis & formulation deltas to track when comparing
| Aspect | ParFlow | In-house forward-model | Note when comparing |
|---|---|---|---|
| Subsurface | mixed-form Richards, van Genuchten–Mualem | same | verify vG parameter conventions match |
| Overland | **kinematic-wave** free-surface BC | **diffusion-wave** | expect small differences on mild slopes; larger where backwater matters |
| Discretization | cell-centered FD/FV, structured / terrain-following grid | unstructured FEM | "same resolution" is approximate — document cell size vs element size |
| Solver | globally implicit Newton–Krylov (KINSOL/PETSc) | PETSc SNES Newton | both fully implicit |
| Air-entry & K | standard van Genuchten–Mualem (no air-entry cap) | Vogel/Ippisch cap (h_s=−0.02 m) in θ, **K**, and capacity | differs in θ(ψ), K(ψ), and the near-saturation tangent → shifts front speed; matters near saturation |
| Storage | needs SpecificStorage (compressible S·Ss·ψ); set ~1e-6 | ignores Ss (unconfined) | tiny but nonzero; θ-balance omits it (≈1e-7 m — the 2.9e-6 column residual) |

## 5. Plan
- [x] **A — Install (Docker-first).** ✓ **verified 2026-06-08** — Docker Engine (`docker.io` 29.1.3) → pulled `parflow/parflow:latest` → smoke-tested `example_single.tcl` (`Problem solved`, 0.12 s) → recipe in [`INSTALL.md`](INSTALL.md).
- [ ] **B — Learn (in our bottom-up module order)** — *in progress.* ✓ **B1** (Python/pftools idiom) + ✓ **B2** (clean 1-D infiltration column → anchors *subsurface*; vG conversion verified vs analytic, mass balance 2.9e-6) done 2026-06-08 ([`cases/column_1d.py`](cases/column_1d.py), [`USAGE.md`](USAGE.md)). Remaining: (3) tilted-V overland → *overland*; (4) coupled surface–subsurface → *coupling*.
- [ ] **C — Document.** This README + `INSTALL.md` + `USAGE.md` + `cases/`; ParFlow runs emit the **same standardized `.nc` + HTML** as the in-house model (per [`../../../governance/visualize-sanity-check-routine.md`](../../../governance/visualize-sanity-check-routine.md)) so comparison is direct.
- [ ] **D — Side-by-side harness (follow-on).** One shared case definition → both models → side-by-side HTML (state, fluxes, mass-balance, runtime). Fairness controls: same hardware, pinned BLAS/OMP threads (project FEM-threading note), matched resolution, accuracy runs separated from performance runs.

## 6. Folder layout (files added as each step produces real content)
| Path | Contents |
|---|---|
| `README.md` | this file — purpose, plan, status, formulation deltas |
| `INSTALL.md` | reproducible Docker recipe (+ native-build notes) |
| `USAGE.md` | worked examples / learning log / gotchas |
| `NOTES.md` | siloed running memory for this track |
| `cases/` | per-case ParFlow run scripts + shared case definitions |

## 7. License
ParFlow is **GNU LGPL v2.1** (to be confirmed from the container's `LICENSE`). We only
*run* it as an external benchmark (no redistribution of a derivative), so copyleft
obligations do not attach to the in-house model.

## 8. References
[parflow.org](https://parflow.org) · [github.com/parflow/parflow](https://github.com/parflow/parflow) ·
[parflow/docker](https://github.com/parflow/docker) · [manual v3.15.0](https://parflow.readthedocs.io/en/latest/) ·
Kollet & Maxwell 2006, *Adv. Water Resour.* 29(7):945–958 · Maxwell et al. 2014 (IH-MIP) ·
[coupled ParFlow, GMD 2020](https://gmd.copernicus.org/articles/13/1373/2020/)

## 9. Change log
| Date | Change |
|---|---|
| 2026-06-08 | Folder created; ParFlow chosen as off-the-shelf benchmark (Docker-first, bulk-hydrology scope, siloed here). WSL2/Ubuntu 26.04 environment verified. Docker install pending confirmation. |
| 2026-06-08 | **Phase A complete.** Docker Engine (`docker.io` 29.1.3) installed in WSL; `parflow/parflow:latest` pulled (digest `sha256:ac194a1…`); smoke test `example_single.tcl` passed (`Problem solved`, no errors, 0.12 s). Recipe documented in [`INSTALL.md`](INSTALL.md). |
| 2026-06-08 | **Phase B started.** B1 Python/pftools idiom validated; B2 clean 1-D loam infiltration column ([`cases/column_1d.py`](cases/column_1d.py)) runs on ParFlow 3.15.0 and passes physical sanity — IC saturation matches analytic vG to 4 d.p., mass-balance error 2.9e-6. Worked up in [`USAGE.md`](USAGE.md). Pending Codex review of the track. |
| 2026-06-08 | **Codex review** (read-only) of the track: no correctness bug in the deck (grid/BCs/cycle/solver/vG mapping/flux-sign all validated). Fixed 3 doc-accuracy items: (1) readout now computes the **full** storage balance — ParFlow conserves to **2.1e-9**; the 2.9e-6 θ-residual is the compressible S·Ss·ψ term the in-house model lacks; (2) air-entry delta broadened (θ, K, near-sat tangent, front speed); (3) docstring run-cmd aligned to the explicit mount path. |
| 2026-07-01 | **ROLE PIVOT: ParFlow-PRIMARY** (strategy reset; the in-house feature layer retired for this endeavor). W0b: ParFlow resolves the clay/coarse-fill ~5,838× contrast to completion with the **analytic Jacobian + `ResidualTol=1e-6`** (both mandatory). **W2:** parameterized feature-trench workflow shipped (`cases/feature_trench_tiltedv.py` + TDD host-side analysis + resumable driver); closed-base infiltration-trench headline banked. |
| 2026-07-02 | **Two-tier reassessment + E1/E2 probes + TWO corrections (porosity accounting; effective-width quantization).** Headline restated: **≈ −41.1 pp runoff reduction per meter of trench width** (per-width grid-converged from the coarse grid; **Ks-INDEPENDENT 5.8×→58,000×** = storage-dominated at unit-cell scale). Solver walls were **PFMG-conditional** (SMG = per-case lever, answer-invariant; Walker2 rejected). **Tier P = equivalent-zone at mild contrast.** Records: [`../validation/sanity/feature_probes_E1E2_porosity__2026-07-02.md`](../validation/sanity/feature_probes_E1E2_porosity__2026-07-02.md) (+ the v1 record's ⚠ blocks). Roadmap: Phase A = finite-conductance outlet (conveyance archetype). |
| 2026-07-05 | **A0 conveyance spike SUCCEEDS (Phase A).** New opt-in construction `PF_OUTLET_PAD=1`: **terrain-following grid** + outlet pad + spillway-gap/kinematic-berm lane separation + the trench daylighting at a **downhill bank** (`PF_PAD_SY=0.10` — iteration 2; at catchment grade the outlet head PINS and throughput collapses ~6×). **CQ = 7.2× drainable storage** at Ks 864 (regime reached); **CQ(864)/CQ(86.4) = 8.0** (Ks-dependence = the conveyance regime, complement of E1); three independent meters agree ≤ 0.6 % (ParFlow-native `vely` primary, two-point TFG reconstruction, vessel sub-budget); books close ≤ 1 % with a flat-recession leak discriminator. PFMG + analytic Jac + SUBSTEPS 5 throughout — no SMG needed under TFG. A1 Codex design review (12 findings) dispositioned pre-run. Record: [`../validation/sanity/a0_conveyance_spike__2026-07-05.md`](../validation/sanity/a0_conveyance_spike__2026-07-05.md); registration+iteration log: [`../docs/plans/2026-07-02-A0-conveyance-outlet-spike.md`](../docs/plans/2026-07-02-A0-conveyance-outlet-spike.md). **NEXT: the A2 battery** (7 new runs at the proven construction). |
| 2026-07-05 | **A2 battery COMPLETE (11 valid runs, all 81/81).** **G-regime PASS**: CQ ladder {8.64→8640 m/d} = {0.038, 0.208, 1.654, 3.087} m³, strictly increasing, 81× range — at Ks 8640 the trench intercepts **89 % of the catchment stream**. G-reachability 7.20×; books v2 ≤ 0.98 %; **sb3 outlet-amputation negative control AS REGISTERED** (CQ 0.01×; ΔQ_gap ≈ S_drain — E1's storage rule re-emerges); gap-side mirror **0.00 pp** (doubling as the SUBSTEPS answer-invariance control). **G-BC as registered FAILS on outlet variants** (18–42 pp = outlet-capacity physics: CQ ∝ pad grade, sublinear in daylight length) → kill criterion (ii) **escalated to Arik**; proposed split = artifact gate (PASS) vs outlet-design response surface (reported). Record: [`../validation/sanity/a2_conveyance_battery__2026-07-05.md`](../validation/sanity/a2_conveyance_battery__2026-07-05.md). **Phase A evidence complete — awaiting sign-off; Phase B (B0 classifier) next; `PF_RAIN_RATE` plumbing landed.** |
| 2026-07-06 | **PHASE A CLOSED — conveyance (T-R2) VALIDATED.** Arik accepted the G-BC reclassification (arbitrary-choice artifact gate PASS at 0.00 pp; outlet geometry = a **design variable** — every conveyance number is quoted FOR a pre-declared outlet design, or as the band across the registered family). Codex adversarial pass: **UPHELD WITH CAVEATS** → discharged by the **A3 artifact-exclusion addendum (4 runs, ALL PASS)**: outlet-grade response ratio grid-converged (0.561 @96 vs 0.548 @48, gate ±0.10); crest axis monotone {1.964, 1.654, 1.033}; same-total-drop run in the physics band (2.038 vs artifact ~1.55). Records: a2 record §5–§6 + A0 doc §12. **Phase B (B0 storage-dominance classifier) begins**; per-run θ-measured S_drain, numeric two-storm/WT-rise gates + overfill audit registered pre-run. |
| 2026-07-06 | **B0 verdict: the closed unit-cell box CANNOT host Phase B.** Both classifier cases **box-limited** (audit fired correctly): the box holds 0.18 m³ (clay) / 0.65 m³ (loam) of drainable air vs 1.8 m³ rain — **every closed-base baseline, incl. E1's banked one, saturates the box mid-storm** (ΔW = initial air to 4 d.p.). Clay/short-intense additionally solver-invalid (saturated-closed-box singularity; stalled audit caught the t=0.0675 truncation). E1's −41.1 pp/m headline **stands** as the registered storage identity (delta = trench air volume; unit-cell fencing unchanged), with an interpretive addendum. B1 boundaries (ii)–(v) inherit the wall. **Escalated: Phase-B domain decision (deepen box / reopen GW face / re-register on the pad construction / hybrid — recommendation: pad).** Record: [`../validation/sanity/b0_classifier_boxlimit__2026-07-06.md`](../validation/sanity/b0_classifier_boxlimit__2026-07-06.md). |
| 2026-07-07 | **Phase B re-registered ON THE PAD (Arik option C) + the B′ batteries RUN.** Codex design review of the re-registration = **NOT READY (10 findings) → all dispositioned pre-run** (Δvol := the spillway-lane arrest `ΔQ_gap`, verified 3 % vs 17 % on banked sb3; equal-length delivery-attribution windows (0, 0.5)/(0.5, 1.0) with the deck's two-storm recession re-cadenced so t = 1.0 is a saved frame; `windowed_cum`/`fill_time` TDD'd; deck phase-loop refactor regression-gated bit-identical). **Results:** clay storage identity PASS (3.3 %/6.5 %, rung agreement 0.19 pp); rain-capped PASS (CQ 0.018 ≤ 0.15 m³); loam competition PASS (CQ 1.461 < clay 1.654); burst = **conveyance-rate-capped** (arrest 24 % vs 50 %, vessel full in 0.015 d — the discriminator attributed it); WT-rise open persistence PASS 2.1 % (t_fill 0.090 in the registered band); **R1: the loam storage identity BREAKS rung-consistently (−23 %, soil-borrowed fill)**; **R2: two-storm — the one-shot rule INVERTS (storm 2 delivers +22 %; the vessel never drains in the gap: conduit, not bucket; registered ±20 % gate FAIL in the opposite direction, reported)**; WT-rise amputated arrest EXCEEDS air volume +13.5 % (wall soakaway). **D1: the overfill tripwire fired on every reference baseline — the pad's soil column saturates (surface exit still works; licenses pending Arik).** Solver ladder: loam base + WT base clean at ss20; **loam amp @ Ks 8.64 = envelope hole (ss20/SMG both stall, residual plateau 5e-5) → mild rung amended to 86.4**; **the bare two-storm baseline is FENCED (ss20/SMG lose storm 2; tol-1e-5 completes but is books-rejected at 9.4 % closure) — the (v) one-shot verdict rests on the pre-registered vessel-gain fallback (PASS 1.7 %)**; a stalled-audit hole (middle phase dying with zero frames) was found and TDD-fixed. Visual review page: `../validation/sanity/viz/bprime_viz__2026-07-07.html` (gitignored; regen `cases/make_bprime_viz.py` — time series + top-down/mid-slope/bottom-slope animations, 12 runs). Registration+deviations: [`../docs/plans/2026-07-06-phaseB-pad-reregistration.md`](../docs/plans/2026-07-06-phaseB-pad-reregistration.md) §6–§7. |
| 2026-07-07 | **FO spike (Arik's changes): a 0.3 m-deep trench on a plain 2 % terrain-following hillslope CONVEYS 4.46× its storage — the pad's 10 % bank is NOT needed.** Delivery resurfaces naturally where the trench meets the surface at its toe (CQ_toe 0.515 m³, solver-native `vely` at the last interior face; regime rung PASS: Ks 86.4 → 0.121×). **Closed-face twin ≡ open-face run exactly** (pfidb-verified: the BCs genuinely differed) ⇒ the outlet is natural daylighting, distributed over ~the last meter (raw-PFB axial profile: intake limb 0.23→1.29 m³/d, exfiltration limb to 0.90 at the last face) — and the lateral `SeepageFace` BC is **inert as configured here** (lateral y-face patch, TFG box, our 3.15 container; zero export even as the only exit; the dead-flat `_sy0` leg is therefore NOT EVALUABLE for the ungraded-pipe hypothesis). ⚠ The two-point Darcy meter is UNUSABLE in this regime (mm-level Δψ at Ks 864 → ±2 m³ swings); `vely` only. **Codex adversarial review: UPHELD WITH CAVEATS — all 10 findings dispositioned with committed evidence (record §4; plan §6 iter 3).** Fenced: one geometry/soil/length/storm/grid. New knobs `PF_FREE_OUTLET`/`PF_FO_CLOSED`/`PF_SLOPE_Y` + `_td/_fo/_foc/_sy` tags (defaults untouched, tags pinned). Registration+log: [`../docs/plans/2026-07-07-free-outlet-shallow-trench-spike.md`](../docs/plans/2026-07-07-free-outlet-shallow-trench-spike.md); record: [`../validation/sanity/fo_shallow_trench_spike__2026-07-07.md`](../validation/sanity/fo_shallow_trench_spike__2026-07-07.md). **Same-day follow-up (Arik): the OUTFALL TOE DROP** (`PF_TOE_DROP=0.35` — the last row falls by more than the trench depth = the pipe end over empty space): free drainage delivers **CQ 2.834 m³ = 5.5× natural daylight = 24.8× storage** (fo6, books 0.11 %); **the UNGRADED-pipe hypothesis is CONFIRMED** (fo7 @ss20: **12.64× storage on a dead-flat channel**, mound-driven); connectivity is binary (fo9: one clay row between trench end and outfall kills delivery ~500×); the drain-down gate FAILED as registered (74 % vs ≤ 30 %; attribution narrowed to matrix-re-feed OR persistent-mound re-equilibration — longer recession discriminates). **Codex review (2026-07-08): UPHELD WITH CAVEATS — the axial-flux profile proves ~90 % of toe delivery is CONVEYED from upstream (long-range pipe flow, not a near-toe hop); the toe-face meter closes a local row budget; a 2-row-drop sensitivity (fo6b) reproduces CQ within 2.9 % (step-profile-robust); all 7 findings dispositioned (plan §7, record §5.1).** Record §5. |
| 2026-07-08 | **Free-drainage soil/storm battery (Arik): CONVEYANCE GENERALIZES.** 2 soils (clay/loam) × 3 storms (ref / same-volume 4× burst / 2× long) on the toe-drop construction — **every one of the 6 cells reached the conveyance regime (CQ = 21–51× its own storage)**. All registered comparisons PASS as predicted, effects modest: **competition** (permeable loam absorbs more → −12 % delivery, 2.48 vs 2.83, mirrored in the no-trench supply proxy); **intensity** (the 4× burst fills the trench in ~15 min and saturates it, so the surplus sheets overland — but only ≤ 5 % less than the gentle storm; the free toe keeps conveyance ahead of a burst); **duration** (2× volume → ~2× delivery, plateau persistence). Burst books = benign flat-drift rain-off trapezoid (drift ≤ 0.003 %). loam·long needed the SMG solver rung (ss20 stalled; SMG clean, answer-invariant). Registration+log: [`../docs/plans/2026-07-08-free-drainage-soil-storm-battery.md`](../docs/plans/2026-07-08-free-drainage-soil-storm-battery.md); record: [`../validation/sanity/fo_soil_storm_battery__2026-07-08.md`](../validation/sanity/fo_soil_storm_battery__2026-07-08.md). **Sand extension (Arik-predicted NULL) REFUTED with a caveat:** all 3 sand cells still REACH the regime (11–35× storage, delivery −56 % vs clay) — sand is weaker but not null, because the shallow water table (0.35 m) makes even sand SATURATE and reject rain as saturation-excess runoff (mean S 0.535→1.00) that the trench conveys. The field-scale infiltration-excess null (deep WT → all infiltrates) is domain-masked here (same B0 box-limit); a deeper-column test would isolate it. Record §6b. |
| 2026-07-08 | **Coupled capture-and-recharge (Arik next phase): channel → vertical DRYWELL → recharge, dry vs wet soil.** New construction (deepened to **H = 3 m**, 48×20×48; a 2.7 m vertical high-K drywell at the channel toe; uniform-ψ IC; new deck knobs `PF_DOMAIN_H`/`PF_IC_PSI`/`PF_WELL_W` + `soil_recharge` metric, TDD). 12 runs (8 coupled + 4 free-outlet controls), clay+loam × dry(−150 m)/wet(−3.3 m) × ref/long. **Results, all gates PASS:** (1) **the drywell keeps 1.1–3.6× more water in the ground than the free-outlet control drains off-site** (capture-vs-drain, the headline); (2) **dry > wet recharge** — clear in clay (+23–25 %), weak in loam (±1–5 %: a 3 m loam column has ample capacity even at field capacity, so moisture-contingency is a CLAY phenomenon); (3) **wet backs up** (clay·wet·long: 7.2 m³ storm exceeds capacity → 3.45 m³ overflow); (4) clay accepts less than loam (tight-matrix). Books ≤ 0.68 %; deep column did NOT box-limit (the caveat worked). Only clay·dry·long (wilting + long = stiffest) needed the SMG rung. Registration: [`../docs/plans/2026-07-08-coupled-recharge-dry-wet-phase.md`](../docs/plans/2026-07-08-coupled-recharge-dry-wet-phase.md); record: [`../validation/sanity/coupled_recharge_dry_wet__2026-07-08.md`](../validation/sanity/coupled_recharge_dry_wet__2026-07-08.md); viz `../validation/sanity/viz/rc_viz__2026-07-08.html`. |
