# Feature Probes E1/E2 + the Porosity Correction (2026-07-02)

**What:** the two pre-registered discriminating probes from the feature-representation reassessment
(`docs/plans/2026-07-02-feature-representation-reassessment.md`, rev. 2 post-Codex; direction "two-tier +
probes" chosen by Arik 2026-07-02), plus a **correction to the v1 headline** found during probe
verification. Infrastructure: `run_probe_ks_solver.py` (pre-registered gates as tested pure functions,
`test_probe_gates.py` written RED first), `PF_FEAT_KS/_PRECOND/_ETA` knobs + tag suffixes
(`test_sweep_tags.py`, committed default tags pinned byte-identical), porosity correction
(`feature_analysis.corrected_theta`, `test_porosity_correction.py`). Full suite **34 passed**.

**Case (fixed):** the v1 trench setup — convergent clay tilted-V 3×4×1 m, w=0.30 full-depth trench on the
convergence line, closed-base (NOGW) overland-only metric, storm 0.5 m/d × 0.30 d + 0.20 d recession,
hydrostatic WT z=0.35, coarse 48×20×16, analytic Jacobian + tol 1e-6. All scope caveats of v1 apply
(one soil / one storm / one geometry).

---

## 0. The porosity correction (found FIRST; applied to everything below)

**Trigger:** the E1 ladder returned fracs identical to 4 decimals across 4 orders of Ks — suspicious.
Verification (`_e1_verify.py`, npz metadata + field diffs + 8-dp fracs) showed (a) the knob DID take
(fields differ per rung; deck logs echo each Ks), (b) the agreement is real (spread ~3×10⁻⁶ ≈ 0.0003 pp),
and (c) **storm-end trench θ = 0.4590 — the CLAY porosity.** The deck saved θ = matrix-θ_s·S everywhere;
inside the fill true θ = 0.43·S. Feature-run storage overstated by (0.459−0.43)·ΔS·V_trench ≈ 0.94 pp of
cum-rain at w=0.30 coarse; baselines unaffected.

**Fix (TDD):** `feature_analysis.corrected_theta` rescales in-box θ by feat_porosity/matrix_porosity for
legacy npzs (fill porosity 0.43 = the constant v1 `FEATURE` dict; `feat_porosity` metadata honored when
present); the deck now saves per-cell θ (`theta_percell=True`). 4 new tests + 1 fixture fix; 34 pass.

**Corrected v1 numbers** (v1 record carries a matching ⚠ CORRECTION block):

| quantity | v1 (biased) | corrected |
|---|---|---|
| width sweep Δrunoff @ 0.15/0.30/0.60 (coarse) | −5.48 / −11.02 / −27.6 pp | **−5.14 / −10.27 / −25.68 pp** |
| horizontal ladder @ w=0.30 (48/72/96) | −11.02 / −14.70 / −13.78 | **−10.27 / −13.70 / −12.85** (steps 3.42→0.85 pp) |
| **converged headline** | ≈ −13.8 pp | **≈ −12.9 pp** |

Honesty: the G-edgeflux gate cannot adjudicate a sub-pp storage correction — the Manning edge-flux
reconstruction carries its own ~1–2 pp error (baseline Gedge = 1.95 pp, unaffected by the correction;
w=0.30 feature Gedge = 0.86 pp corrected). The correction stands on arithmetic (θ_s(fill)=0.43 by
construction; npzs provably stored 0.459·S), not on the gate.

**Pre-registration amendment (declared BEFORE unblinding the confirm run):** the E1 96-rung confirm
reference was re-derived under the correction, −13.78 → **−12.85 pp**; the ±1 pp gate unchanged.

---

## 1. E1 — Ks-saturation ladder: **SATURATES, extreme form (K\* = 0.864; Ks-INDEPENDENT)**

Ladder `PF_FEAT_KS ∈ {0.864, 8.64, 86.4, 8640}` + banked 864, all closed-base w=0.30 coarse, fill
retention shape (α=14.5, n=2.68, θ_r=0.045, θ_s=0.43) held fixed by design (single-axis experiment).

| Ks [m/d] | contrast | frac | Δ vs base [pp] | status |
|---|---|---|---|---|
| 0.864 | 5.8× | 0.7964 | −10.27 | VALID |
| 8.64 | 58× | 0.7964 | −10.27 | VALID |
| 86.4 | 584× | 0.7964 | −10.27 | VALID — **SMG-sourced fill** (PFMG stalls @ SUBSTEPS 5 AND 20; SMG control PASS 0.000 pp) |
| 864 (banked) | 5,838× | 0.7964 | −10.27 | VALID |
| 8640 | 58,378× | 0.7964 | −10.27 | VALID |

Frac spread across the ladder ≈ **0.0003 pp** — the delta is not merely "saturating in Ks", it is
**Ks-INDEPENDENT from 5.8× to 58,000× contrast**. K\* = 0.864 by the pre-registered rule (all rungs ≥ K\*
valid + within 1 pp of ref, top rung included). **96-rung confirm at K\*=0.864: Δ₉₆ = −12.84 pp vs the
amended −12.85 pp reference → CONFIRM PASS (0.01 pp).** Classification FINAL: **saturates**.

**Mechanism (evidence-bound):** the fill saturates by storm end in every rung (S=1 verified), and its
benefit persists at Ks barely above clay → the delta is carried by the fill's **retention contrast**
(sand drains to near-residual at the IC suction → a dry-starting reservoir on the convergence line,
volume ≈ drainable pore volume), **not by its conductivity**. Intake is supply-limited at this
catchment-to-trench ratio (12 m² : 1.2 m²).

**Scope (binding):** this is a **unit-cell-scale** statement — the reservoir EXHAUSTS at storm end. At
larger contributing areas, longer storms, or in the drain-open conveyance archetype, the
conveyance/exfiltration regime governs and Ks-independence must NOT be extrapolated. (That regime is
Tier-R item T-R2, finite-conductance outlet.)

## 2. E1b — contrast × wall attribution: **the thin-cell wall is CONTRAST-driven**

The v1 "feature × thin-top-cell wall" case (w=0.30, zg1.15, SUBSTEPS=20, plain PFMG) **completes 41/41
frames at Ks=8.64** (58×) — the same config that stalls at Ks=864 (5,838×) at SUBSTEPS 20 AND 40. With
E2's SMG result: the wall is driven by the **contrast magnitude** (PFMG's coarsening degrades on the
high-contrast column), and BOTH mitigations work — milder contrast (E1b) or a robust preconditioner (E2).
The 86.4 rung refines the boundary: PFMG's completion pocket closes between 58× and 584× for this config.

## 3. E2 — solver-envelope probe: **SMG opens BOTH walls, answer-invariant; Walker2 REJECTED**

One factor at a time; controls = the banked valid case (w=0.30 nogw uniform-z coarse, PFMG frac 0.7964).

| variant | control (banked valid case) | wall A (zg1.15) | wall B (w=0.15 @ 1e-6) |
|---|---|---|---|
| **SMG** (EtaConstant held) | **PASS — 0.000 pp** | **OPENED** 41/41, frac 0.7961 | **OPENED** 41/41, frac 0.8478 |
| Walker2 (PFMG held) | **REJECT — STALLED on the valid case** (1.51 pp partial artifact) | 41/41 but control-rejected | 41/41 but control-rejected |

- **Wall A consequence:** near-surface vertical convergence of the FEATURE effect — the direction v1
  declared intractable — is now **ESTABLISHED**: Δ(zg1.15) = 0.7961 − 0.8992 = −10.31 pp vs uniform
  −10.27 pp → |0.04 pp|, far under the 1 pp gate. (The v1 retraction stands as process history; the
  number it retracted is now confirmed by a VALID run.)
- **Wall B consequence:** w=0.15 completes at the strict 1e-6 tol under SMG with corrected Δ = −5.14 pp —
  identical to the tol-1e-5 lever's corrected reading → the v1 tol-relaxation lever was sound but is now
  unnecessary.
- **Walker2 curiosity:** it completes both HARD cases but stalls the EASY one — the known
  completion-non-monotonicity extends to the Newton forcing choice. Rejected by the pre-registered
  control; not a usable lever.
- SMG wall-clock cost was not benchmarked (the whole 10-run battery finished in ~35 min; nothing stood out).

## 4. Decision-table application (reassessment §5)

Row hit: **E1 saturates AND walls open** → **Tier P starts as an equivalent-zone INSIDE ParFlow** (mild
contrast reproduces the converged delta exactly — confirmed at 96), single code through W4; in-house
embedded revival is **optional** (speed / field scale), not forced. Additional dividends: with SMG +
mild-contrast both former envelope walls are gone (thin cells AND narrow widths run), and W4 sweeps can
run at Ks ~ 10–100× contrast where the solver is comfortable — the 5,838× stiffness was contrast the
physics doesn't use at this scale.

## 5. Deferred / open

- **T-R2** finite-conductance conveyance outlet (the drain-open archetype; load-bearing for PIDS
  conveyance claims — where Ks-independence will break).
- Unit-cell geometry (phase 2, per Arik 2026-07-01), soils × storms (W4), per-width ladders for 0.15/0.60.
- 128-rung feature confirmation (now presumably reachable via SMG; low value after the 96 confirm).
- Retention-shape axis of the fill (α, n) — untested; relevant to representing gravel vs sand fills.
- Credibility-independence (reassessment §6) — unchanged; the optional in-house revival (E3 gate) remains
  the path if/when two-code validation is wanted.

**Verdict: probes complete, all pre-registered gates resolved. Corrected headline −12.9 pp stands
(confirmed twice: PFMG at Ks=864 and at K\*=0.864). Tier-P = ParFlow equivalent-zone; proceed to W4 on
this basis after sign-off.**
