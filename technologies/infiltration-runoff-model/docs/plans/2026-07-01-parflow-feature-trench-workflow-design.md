# ParFlow Feature Workflow — Parameterized Trench (v1) Design (2026-07-01, rev. 2 — post-Codex)

> **Context (post-pivot):** This is **W2 in the ParFlow-PRIMARY framing** (2026-07-01 pivot — see
> `2026-06-30-pids-forward-model-strategy-reset-and-plan.md` header + `validation/sanity/H2H_delta_accuracy__2026-07-01.md`).
> The in-house feature layer is retired for this endeavor; PIDS features = **resolved high-K zones in ParFlow**.
> This design turns the validated single-feature *probe* (`parflow/cases/feature_probe_tiltedv.py`, W0b) into a
> **parameterized feature workflow** that produces the first real PIDS **runoff-reduction delta** — a
> baseline-vs-feature partition shift for a **properly-sized conveyance trench**.
>
> **Rev. 2 (post-Codex adversarial review, 2026-07-01):** the review upheld both flagged risks as **critical**
> and added four. Dispositions folded in below; see §10 for the full record. The metric is restructured (§2):
> the **grid-robust lumped outlet delta is the always-reportable headline**; the **overland/deep-recharge split
> is produced by a *validated direct edge-flux*, not the difference-of-runs** (which becomes a cross-check); a
> **trench-setback artifact control** is added (§5); storage terms are renamed (§2/§3); gates are hardened (§6).

---

## 0. TL;DR

Attempt-1 of the head-to-head was INCONCLUSIVE for three reasons (H2H record §50): the feature was **too small**
(0.15 m tunnel = 0.19 % of the surface, under-resolved → ParFlow correctly read ~0), an in-house **conservation
phantom** (now moot — ParFlow-primary), and a **BC/metric mismatch**. This workflow fixes the two that still
apply: a **properly-sized continuous trench** on the convergence line (the in-house-validated ~−21 % regime),
and a **clean, validation-gated runoff/infiltration metric**. It sweeps trench **width** on the clay stress
case and reports the **feature − baseline delta** on ParFlow's own numerics (analytic Jacobian +
`ResidualTol=1e-6`, both required, both numerical-not-fitted settings, so the "no fitted coefficient" posture
holds).

**Phasing (Arik, 2026-07-01):** trench-on-V now (v1); **unit-cell** (one trench + its served area, symmetry
walls, spacing as a knob → per-unit-area field normalization) as the phase-2 extension.

---

## 1. Goal & the confounds it fixes

**Goal:** a reproducible, parameterized ParFlow deck + sweep driver that, for a clay convergent-V catchment with
a high-K conveyance trench on the convergence line, reports the **feature-vs-baseline partition delta** as a
function of trench width, with the water budget split **only where the split is validated**, all numbers labeled
by convergence + validation status.

| Attempt-1 confound | Fix here |
|---|---|
| Feature too small (0.15 m point tunnel, ~2.4 cells across, 0.19 % of surface) | **Continuous trench** down the convergence line; width swept {0.15, 0.30, 0.60} m (≈2.4/4.8/9.6 cells across at coarse `DX=0.0625`); footprint × concentrated flow = a signal above the noise floor. |
| In-house conservation phantom | N/A — ParFlow-primary; ParFlow conserves to ~2e-9 (B2), read from its **native** mass-balance output (§6). |
| BC/metric mismatch (lateral-GW drain + lumped metric) | Restructured metric (§2): robust lumped-Δ headline + a **validated** direct edge-flux overland split + a **BC-artifact setback control**. |

## 2. The metric (rev. 2 — restructured after Codex)

The feature we model is a **conveyance trench**: it captures would-be surface runoff and moves it to the outlet
as subsurface flow. This means a conveyance trench **reroutes overland → deep outflow** (and enhances some
retention), so the metrics must separate "water rerouted" from "water kept," and must not lean on any
estimate that a high-conveyance feature breaks by construction.

**Three readouts, in decreasing robustness:**

1. **PRIMARY (always reported) — lumped outlet delta.** `Δ(total_out_full / cum_rain)`, where
   `total_out_full = cum_rain − ΔW_soil_full − Δpond_full` (overland **+** deep-outflow, lumped; the
   grid-converged W0b quantity, 0.909→0.908). Labeled **"net outlet change"**: for a pure rerouting trench this
   is ~0; a *negative* value = the feature genuinely keeps extra water in the domain (net retention). Honest and
   robust, but it is **not** the runoff-reduction headline on its own.

2. **HEADLINE (reported iff validated) — overland-runoff delta via direct edge-flux.** Reconstruct cumulative
   overland outflow as the **Manning kinematic flux across the y=W surface edge**, integrated over time, from
   `d(x, y=W, t) = max(ψ_top, 0)` at the outlet row: `Q_ov(t) = Σ_x (d^{5/3}/n)·√S_y · DX`. Then
   **Δoverland = Q_ov(feature) − Q_ov(baseline)** is the PIDS runoff-reduction claim (C-001/C-004).
   **Pre-registered decision rule:** this is reported as the headline **only if** it passes **G-edgeflux** (§6):
   on a NOGW run (where `total_out_nogw` is overland-only by construction), the edge-flux integral must close to
   `total_out_nogw` within **~1 pp**. If it fails, overland is **not** reported as a number — we fall back to the
   lumped-Δ headline + a qualitative field-plot argument, and flag it to Arik.

3. **CROSS-CHECK (diagnostic only) — difference-of-runs.** `overland ≈ total_out_nogw`,
   `deep/GW ≈ total_out_full − total_out_nogw`. Demoted from the plan's original headline: closing the drain
   (NOGW) for a high-conveyance trench changes the hydraulic state (raises trench head/ponding/recharge/return
   flow), so `total_out_nogw ≠ overland_full` in general. Used **only** to corroborate the edge-flux (they
   should roughly agree when GW is modest) and to report the deep-recharge share **with an explicit "approximate
   / difference-of-runs" label + its residual**.

**Storage terms renamed (Codex #4):** report **`soil_storage_change_FULL`**, **`soil_storage_change_NOGW`**,
and **`pond_change`** — not "retained infiltration." `ΔW_soil` is an end-window *storage change*; in FULL,
captured water can enter the soil/trench and leave via the drain before `t_end`, so it understates capture. The
term **"retained infiltration"** is used **only** for the NOGW (closed-base) case, where no subsurface outflow
exists and `soil_storage_change_NOGW` genuinely is water kept.

**Baseline is trench-width-independent.** ParFlow's grid is **uniform** (the feature is a *zone assignment*, not
a mesh change), so "no feature" = the same mesh with zone-K = matrix-K, **bit-identically**. Baseline
`{full, nogw}` runs **once**, reused across all widths → **8 runs** for a 3-width v1 (2 baseline + 2 feature × 3
widths).

## 3. The parameterized deck — `parflow/cases/feature_trench_tiltedv.py`

A near-clone of `feature_probe_tiltedv.py`, **reusing verbatim**: the CONVERGENT tilted-V topography, the
storm/recession two-phase driver, the vG soil setup, and — critically — the **solver block: analytic Jacobian
(`UseJacobian=True`) + `ResidualTol=1e-6`** (W0b: both required or clay+feature stalls). Changes:

- **Trench geometry** (replaces the point tunnel): `FX0/FX1 = XC ± width/2` (straddles the channel),
  `FY0/FY1 = 0 .. W − setback` (**continuous down-valley trench**, optionally set back from the outlet),
  `FZ0/FZ1 = H−depth .. H`. Env knobs: `PF_TRENCH_W` (default 0.30), `PF_TRENCH_DEPTH` (default H = full
  column), `PF_FEAT_KS` (default 864), **`PF_TRENCH_SETBACK`** (cells short of the y=W outlet face; default 0 =
  touching — the artifact control, §5/§10.2).
- **Baseline toggle** `PF_FEATURE=0` → feature zone omitted entirely (all property lists = matrix only) →
  identical uniform mesh. `PF_FEATURE=1` (default) → trench zone active.
- **Readout additions:** compute + print the **direct edge-flux `Q_ov`** (§2.2) alongside the existing
  partition; rename the storage prints to `soil_storage_change_{FULL,NOGW}` + `pond_change`; **read and print
  ParFlow's native mass-balance** diagnostic (the real conservation check, §6). Print the cross-slope `d(x)`
  profile (**should peak at the channel x=XC**) and the down-valley `d(y)` profile. Extend the `.npz` metadata
  with `trench_w, trench_depth, feat_ks, setback_cells, feature_on`.
- Retains `PF_NOGW`, `PF_SCENARIOS` (clay default), `PF_NX/NY/NZ`, `PF_TOL`, `PF_JAC`.

**Reduce-to-baseline identity check (TDD-lite / G-identity):** `PF_FEATURE=0` must produce a run **bit-identical**
to the no-zone deck — guards that the zone toggle changes nothing but the zone.

## 4. Sweep driver + run path — `parflow/cases/run_feature_sweep.py`

Host-side orchestrator, **runs inside WSL** (shells out to `docker`; repo at `/mnt/c/.../PIDS`):

1. Enumerate the matrix (§5); **dedupe the baseline**; **skip already-completed runs** (resumable — checks for
   the expected `.npz`).
2. Per run: `cp` the deck to `/root/parflow-runs/<tag>/`, then
   `docker run --rm -e PF_...=... -v /root/parflow-runs/<tag>:/data parflow/parflow:latest feature_trench_tiltedv.py 1 1 1`
   (native WSL fs, explicit mount path — USAGE.md conventions), capture stdout to a log.
3. Read back the `.npz`, compute the §2 readouts + the §6 gate checks, write a **labeled results table**
   (`validation/sanity/` `.md` + `.csv`) and a viz HTML (cross-slope ponding + the delta bars, each tagged with
   its validation label).

**Long runs = detached/background with literal paths** (W0 lesson: subagents time out + orphan multi-hour runs;
`$HOME` in a `wsl bash -c` from the outer shell can expand empty — use `/root/...`). v1 coarse grid keeps each
run ~2–8 min → the 8-run set ≈ 30–60 min; the artifact + convergence rungs add ~3 runs.

## 5. v1 case matrix (frozen)

- **Geometry:** convergent tilted-V `3×4×1 m`, XC=1.5, SX=0.05, SY=0.02 (= `feature_probe_tiltedv.py`).
- **Trench:** on the convergence line, full-column depth; **width ∈ {0.15, 0.30, 0.60} m**.
- **Soil:** clay (Ks=0.148) — stress/credibility case. **Feature Ks:** 864 (~5838× contrast).
- **Storm:** rate 0.5 m/day × 0.30 d + 0.20 d recession. **IC:** hydrostatic WT z=0.35 m (existing deck IC).
- **Grid:** coarse `48×20×16` (`DX=0.0625`); grid-convergence rung `72×30×16` on width 0.30.
- **★ Outlet-artifact control (Codex #2):** on width 0.30, run **setback ∈ {0 (touching), 2 cells}** — if
  Δoverland is insensitive to setback, the touching case is trustworthy; if sensitive, the `DirEquil` face is
  dominating and we report the setback case (or escalate to a finite-conductance outlet cell) + flag it.
- **Runs:** 2 baseline + (2 feature × 3 widths) = 8; + 2 convergence (width 0.30 @ 72×30×16, both BCs) + 2
  setback (width 0.30 @ setback 2, both BCs) = **12 total**.
- **Soil & storm exposed as knobs but NOT swept in v1** (Arik, 2026-07-01) — W4 territory.

## 6. Predeclared gates (freeze in the record BEFORE any run)

| gate | criterion |
|---|---|
| **G-identity** | `PF_FEATURE=0` reproduces the no-zone deck bit-identically (zone toggle inert when off). |
| **G-native-balance** | ParFlow's **own** mass-balance diagnostic closes to solver tol (~1e-9–1e-6 scale, per B2) on every run. *(Replaces the tautological deck-residual "books" check — Codex #5.)* |
| **G-edgeflux** | the direct edge-flux `Q_ov` closes to `total_out_nogw` (overland-only by construction) within **~1 pp** on the NOGW runs. **PASS → overland/split reportable; FAIL → overland not reported as a number** (§2.2). |
| **G-sign** | on the **robust lumped-Δ first**: the feature does not *increase* total outlet flow beyond noise; and, **iff G-edgeflux passed**, `Δoverland ≤ 0`. **Any overland increase HALTS + investigates** (parent §13). Overland sign is **diagnostic until G-edgeflux passes** (Codex #6). |
| **G-artifact** | Δoverland (or lumped-Δ) changes **< ~1 pp** between trench-touching-outlet and 2-cell-setback (else the BC is dominating — §5/§10.2). |
| **G-converged** | on width 0.30, one NX refinement (48→72) moves the headline delta **< ~1 pp** (or a characterized monotone trend). |
| **G-stable** | every run completes the full storm+recession, 0 solver failures (W0b @ tol 1e-6). A stall → relax tol per the documented lever + label. |

**PASS = all gates.** A **G-sign** violation, a **G-artifact** failure, or a **G-converged** failure is a
**finding to bring to Arik**, not to paper over. A **G-edgeflux** failure downgrades the deliverable to the
lumped-Δ + field-plot argument (not a stop, but a labeled limitation).

## 7. Honesty labels (every reported number carries these)

- **coarse** vs **converged** (grid rung).
- **lumped-robust** (net outlet Δ) vs **edge-flux-validated overland Δ** vs **difference-of-runs cross-check
  (approximate)** — each number tagged with which it is + its gate status.
- **touching-outlet** vs **setback** (artifact-control status).
- **single-trench** (v1) vs **array/unit-cell** (phase 2).
- ParFlow numerics: analytic Jacobian + tol 1e-6 (numerical settings, not fitted physical/exchange parameters).

## 8. Phasing

- **Phase 1 (this doc):** trench-on-V parameterized deck + driver + width sweep + delta table + edge-flux
  validation + artifact + convergence checks. Deliverable = the first real PIDS runoff-reduction delta in
  ParFlow, defensibly split.
- **Phase 2 (next):** **unit-cell** — a representative element (one trench + its served hillslope area, symmetry
  side-walls) with **spacing** a first-class knob → per-unit-area field normalization (the defensible
  field-scale statement). Built after the trench signal is confirmed; may reuse or fork the deck.

## 9. Risks

- **G-edgeflux may fail** (the hand-rolled Manning reconstruction mismatches ParFlow's internal upwind kinematic
  scheme). Then overland is not a reportable number in v1 → lumped-Δ + field plots + escalate. Mitigation: match
  ParFlow's overland formula/units carefully; validate on the simplest NOGW case first.
- **Outlet-artifact may dominate** (Codex #2): if G-artifact fails, the touching trench measures the BC, not the
  feature → report the setback case or build a finite-conductance outlet (deferred contingency).
- **Trench also stiffens the solve** (more clay/sand contrast faces than the point feature) → possible stalls;
  the tol-relaxation lever is available + labeled.
- **Narrowest trench (0.15 m) under-resolved** at coarse `DX` (2.4 across) — but its full-y footprint is large;
  the convergence rung tests sensitivity.
- **IC antecedent** (WT z=0.35) is moderately wet — fine for a *delta*, compresses dynamic range; drier IC is a
  later axis.
- **Run economics:** the fine rung is the cost tail (W0b: 104 min @ 226k cells). v1 stays coarse; fine =
  confirmation only.

## 10. Codex adversarial review — findings & dispositions (2026-07-01)

Review of rev. 1 (record: this section). All six accepted after independent verification against the cited code
+ the B5 over-drain finding; #5 extended.

1. **[CRITICAL] Difference-of-runs not a defensible headline** for a conveyance trench (NOGW changes the
   hydraulic state, not just the accounting). → **Done:** demoted to a diagnostic cross-check; headline split now
   from the validated edge-flux (§2).
2. **[CRITICAL] Full-depth trench on the `DirEquilRefPatch` face = likely BC artifact** (near-infinite-
   conductance outlet; the face is documented to over-drain high-K material ~4.8× in sand cases). → **Done:**
   added the `PF_TRENCH_SETBACK` knob + the G-artifact touching-vs-setback control (§5/§6); finite-conductance
   outlet is the flagged contingency.
3. **[MAJOR] Direct edge-flux needs its own validation gate.** → **Done:** G-edgeflux (close to
   `total_out_nogw` within ~1 pp), with overland reported only on pass (§2.2/§6).
4. **[MAJOR] `ΔW_soil` ≠ "infiltration" in FULL.** → **Done:** renamed to `soil_storage_change_{FULL,NOGW}` +
   `pond_change`; "retained infiltration" used only for NOGW (§2/§3).
5. **[MAJOR] G-balance tautological** (`total_out` is defined as the residual). → **Done + extended:** replaced
   by **G-native-balance** reading ParFlow's own conservation diagnostic (a real check the deck didn't surface),
   plus G-edgeflux + G-artifact as the partitioning checks (§6).
6. **[MAJOR] G-sign gated on a suspect metric.** → **Done:** G-sign now gates on the robust lumped-Δ first;
   overland sign is diagnostic until G-edgeflux passes (§6).

**Net:** the review hardened the metric + gates without changing the core design (parameterized trench-on-V,
width sweep, clay/one-storm, baseline-vs-feature delta, ParFlow-primary). The single point touching Arik's Q2
(difference-of-runs) is a *method* refinement — the overland/deep split is still produced, from a validated
edge-flux instead — to confirm with Arik before implementation.
