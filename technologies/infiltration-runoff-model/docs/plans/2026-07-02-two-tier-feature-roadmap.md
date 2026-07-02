# Two-Tier Feature Roadmap — from a validated unit cell to connected PIDS networks

**Date:** 2026-07-02 · **Status:** PROPOSED (Arik-requested plan; Codex design review = the first gate of
each phase, per house rule) · **Premise:** the architecture verdict of the reassessment
(`2026-07-02-feature-representation-reassessment.md` §12): **Richards as the soil HOST + an embedded 1-D
feature network** (storage + interface exchange + Darcy conveyance) is the right and field-standard
architecture; monolithic single-continuum resolution of connected networks is the evidence-based dead
end; Tier R (ParFlow, resolved, in-envelope) supplies numerical truth that validates Tier P (the
represented network, the production vehicle).

**Where we stand (evidence base):** unit-cell storage capture is DONE and quantitative (≈ −41.1 pp per
meter of trench width, per-width grid-converged, Ks-independent = storage-dominated; probe record §6).
Validated somewhere: intake (Tier-R resolved + the M4 knob-free sorptive gate ≤4.1 %), storage
(quantitative), exfiltration (M4 disperse 2.2–5.7 %, standalone), overland coupling (both codes).
**Validated nowhere: conveyance-to-outlet.** Open strategically: credibility-independence (single-code
truth), field-scale networks, soils/storms beyond clay/one-storm.

---

## Phase A — T-R2: the conveyance archetype (finite-conductance outlet) ★ first, load-bearing

**Why first:** conveyance is the one core PIDS function with zero validation anywhere, and the
drain-open reading is currently BC-artifact-dominated (`DirEquil` touching vs setback flips the sign).
Phases C/D consume its machinery.

- **A1 — outlet design spike:** candidate constructions: (a) a resolved low-K plug column between the
  trench end and the boundary face (a resistor setting outlet conductance); (b) an outlet buffer block
  (extended domain) discharging by overland; (c) trench ending in a resolved reservoir zone. Pick by a
  ~half-day options spike; Codex design review before the battery.
- **A2 — pre-registered battery** (pre-registration COMMITTED before running — adopted process rule):
  - **G-BC:** the delta is outlet-construction-robust — touching-vs-setback ≤ 1 pp (the v1 artifact must
    vanish).
  - **G-regime:** with a working outlet the delta becomes **Ks-DEPENDENT** (the complement of E1 —
    demonstrates the conveyance-limited regime exists and we can reach it).
  - **G-ladder:** grid consistency per EFFECTIVE width (geometry snapped to cell faces or eff-width
    reported — the width-quantization lesson, now standing practice).
  - **G-books:** budget identity closes (closed-base bookkeeping extended by the outlet flux term).
- **Kill criterion:** if no construction decouples the delta from the boundary treatment at this domain
  size (> 1 pp across all setbacks/constructions), the conveyance claim cannot be validated in the 3×4 m
  box → escalate to Arik (larger domain vs Tier-P-first).
- **Cost:** ~0.5 day design + ~10–15 runs (coarse-dominated; SMG/mild-contrast levers available).

## Phase B — W4: storage-regime design-rule sweeps (parallel with A)

**Why:** the unit-cell result implies a venture-facing design rule — **per-storm benefit ≈ drainable
feature volume / rain volume** — and its breaking points are exactly the interesting physics.

- **B1 — pre-register the rule + its predicted failure boundaries:** (i) storm volume < feature storage
  (rule saturates → benefit capped by rain, not storage); (ii) soil-intake competition (loam absorbs
  more baseline rain → smaller Δ per storage); (iii) intake-limited entry (very short/intense storms).
- **B2 — sweep matrix:** soils {clay, loam} × storms {current 0.5×0.30 d; long-gentle; short-intense} ×
  widths (snapped) at **mild contrast (Ks ≈ 8.64, the E1-validated equivalent zone)**; SMG as the
  documented fallback lever; frame-audit + per-case solver ledger standing.
- **Deck upgrades (small, TDD where logic):** store `eff_width` in npz metadata; optional snap-to-face
  knob; nothing else.
- **Deliverable:** the design-rule envelope (record + viz): where Δ ≈ storage/rain holds, where it
  breaks, per-meter benefit tables. This is the W4 of the reset, upgraded by the probe findings.

## Phase C — unit-cell + the first CONNECTED reference (Tier R for connectivity)

- **C1 — unit-cell geometry** (Arik's chosen phase 2, 2026-07-01): spacing knob + per-area
  normalization → benefit per treated hectare, the number the venture needs.
- **C2 — first connected two-element demo:** a channel intercepting the convergence line feeding a
  tunnel/outlet (Phase-A machinery), resolved at mild contrast, snapped, in-envelope. **The physics
  question:** is the connected delta the sum of its parts, or is routing load-bearing? (Directly
  informs how rich Tier P's network solve must be.)
- **Gates:** books; per-eff-width consistency; a pre-registered additivity comparison
  (connected vs sum-of-isolated).

## Phase D — Tier P: the production network representation (decision + build)

Decision informed by A + C; two candidate hosts, both concrete:

- **D-i — ParFlow sidecar (single-code path):** an external 1-D network model (storage + Darcy
  conveyance + interface conductances) exchanging with ParFlow per timestep through source-term fields
  (the CLM coupling pattern; no fork of the C core). Spike first: verify time-varying source/EvapTrans
  mechanics in the Docker image.
- **D-ii — in-house revival (independence path):** the validated M4 exchange laws + a routed 1-D network
  via the sequential-coupling pattern (route explicitly, keep Richards implicit — NOT the retired
  blocked-[ψ,H_f] monolith) + an `Ss`-style saturation regularization (numerical fix for the W0a
  degeneracy; **needs Arik sign-off** — it amends the locked no-`Ss` assumption as numerics, not
  physics). **Gate E3 (mandatory before any claim):** the redone H2H — matched closed-base BC +
  overland-only metric, snapped w=0.30, FC *and* wet antecedents, |Δ_in-house − Δ_ParFlow| ≤ 2 pp with
  |bal| ≤ 0.5 %.
- **Decision rule:** D-i if A+C show simple additive/weakly-coupled network behavior and sweeps stay
  ParFlow-tractable; D-ii if field-scale/speed/credibility-independence become binding (E3 also restores
  the "two codes agree" story the 07-01 reset left void).

## Standing process rules (adopted 2026-07-02)

1. Pre-registrations (gates, thresholds, reference values) are **committed before their runs**.
2. Feature geometry **snapped to cell faces** or effective width computed + reported; per-width
   normalization is the default ruler.
3. Frame-audit every run (stall flag); per-case solver ledger (PFMG default, SMG lever, Walker2 banned).
4. Per-cell porosity θ (done); corrected_theta guards legacy npzs.
5. WSL/docker: literal paths only. Codex design review before each phase's battery; Arik sign-off gates
   between phases.

## Non-goals (this roadmap)

Field/column data anchoring of feature-interior laws (venture-level, separate); overland-scheme changes
(sequential/upwind stand); retention-shape axis of the fill (only if B's rule breaks unexplained);
optimizer/placement work (post-W4); pushing any of this to origin without Arik.

## Sequencing & first actions

**A and B start in parallel** (A = design spike + review; B = pre-registration + deck metadata upgrade);
**C after A** (needs the outlet); **D decision after A + C** (E3 only if D-ii). First concrete actions on
approval: (1) commit B1/A2 pre-registrations, (2) A1 spike, (3) B deck upgrade (TDD), (4) Codex review of
A's design, then run.
