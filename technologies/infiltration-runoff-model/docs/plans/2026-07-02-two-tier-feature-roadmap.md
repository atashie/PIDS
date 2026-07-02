# Two-Tier Feature Roadmap — from a validated unit cell to connected PIDS networks

**Date:** 2026-07-02 · **Status:** rev. 2 (post-Codex adversarial review — 11 findings, all accepted;
§Review at bottom) — **APPROVED by Arik 2026-07-02 ("proceed") → Phase A in execution; A0 design +
A2/B0/B1 pre-registrations in `2026-07-02-A0-conveyance-outlet-spike.md`** · **Premise:** the architecture verdict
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
drain-open reading is currently BC-artifact-dominated (`DirEquil` touching vs setback flips the sign by
14.6 pp). Phases C/D consume its machinery.

- **A0 — regime-forcing + metering design spike (Codex #1/#2 — the load-bearing addition):** the
  inherited 3×4 m box + 0.30 d storm CANNOT test conveyance as-is (1.8 m³ rain vs ~0.5 m³ pore volume;
  intake supply-limited; delta proven Ks-independent there). The spike designs BOTH:
  - *Forcing:* extend the storm (e.g., `PF_STORM_DUR` 0.30 → ≥1.5 d ⇒ ≥9 m³ rain ≈ ≥18× drainable
    storage) and/or raise the catchment-to-trench ratio; target = **cumulative feature throughput ≥ 2–3×
    drainable storage** during the test window.
  - *Metering:* the budget becomes `rain = ΔW_soil + Δpond + Q_overland + Q_outlet + resid` — the outlet
    flux must be an **independently metered observable**, not the residual. **Primary construction: an
    outlet buffer block discharging by overland at a defined exit row** (metered by the already-validated
    Manning edge-flux pattern, cross-checked against its storage balance). The low-K-plug-to-`DirEquil`
    construction is demoted to fallback, usable only with direct boundary-face flux dumping.
  - Deck knobs this implies (TDD on tag logic, per standing rules): `PF_STORM_DUR` (tagged), outlet
    geometry knobs, `eff_width` metadata.
- **A1 — Codex design review of the A0 outcome** before any battery.
- **A2 — pre-registered battery** (pre-registration COMMITTED before running). Gates, split per Codex #3:
  - **G-metered-outlet:** the extended budget closes with the explicit `Q_outlet` term (resid ≤ 0.5 % of
    rain) and `Q_outlet` is reproducible from saved fields.
  - **G-reachability:** cumulative feature throughput ≥ 2× drainable storage (else the conveyance regime
    was never reached and NO conveyance claim — positive or negative — may be made).
  - **G-BC:** the delta is outlet-construction-robust — touching-vs-setback ≤ 1 pp.
  - **G-regime:** with reachability established, the delta becomes **Ks-DEPENDENT** (the complement of
    E1 — demonstrates conveyance-limited behavior exists and we can measure it).
- **Kill criteria (two, distinguished — Codex #1/#3):** (i) *regime unreachable* after forcing (longer
  storm + ratio bump both fail the throughput target) → conveyance validation needs a larger domain →
  escalate to Arik (bigger box vs Tier-P-first); (ii) *BC-coupling irreducible* (> 1 pp across all
  constructions/setbacks at established reachability) → construction problem → escalate.
- **Cost (revised per Codex #9):** ~1–1.5 days design/plumbing + ~15–25 runs (longer storms cost more
  per run; SMG/mild-contrast levers available per the solver ledger).

## Phase B — W4: storage-regime design-rule sweeps (pre-registration now; sweeps AFTER A0 reports)

**Why:** the unit-cell result implies a venture-facing design rule — **per-storm benefit ≈ drainable
feature volume / rain volume** — and its breaking points are the interesting physics.
**Parallelism restricted (Codex #9):** only B0/B1 (pre-registration + deck metadata) run alongside A;
the expensive B2 matrix waits for A0's reachability/metering report.

- **B0 — storage-dominance classifier (Codex #4 — gates the mild-contrast shortcut):** E1 validated
  Ks-equivalence ONLY for closed-base storage-regime clay/one-storm. Before the matrix runs at mild
  contrast, representative cases (at minimum: clay/short-intense AND loam/long-gentle) must pass:
  Ks rungs {0.864, 8.64, 864} agree ≤ 1 pp, the fill saturates, and benefit ≈ storage/rain within a
  predeclared tolerance. Cases failing the classifier are NOT storage-regime → they route to
  Phase-A-style treatment, not to the mild-contrast matrix.
- **B1 — pre-register the rule + FIVE predicted failure boundaries** (Codex #5 added two): (i) storm
  volume < feature storage (benefit capped by rain); (ii) soil-intake competition (loam absorbs more
  baseline rain); (iii) intake-limited entry (short/intense storms); **(iv) water-table rise consuming
  drainable feature storage mid-event** (closed base, WT z=0.35); **(v) recession-phase exfiltration
  setting a wetter next-storm antecedent** — tested by at least one two-storm sequence run with an
  end-state antecedent audit. **Drainable storage is measured from actual initial/final θ fields**, not
  nominal geometry (also sharpens B0).
- **B2 — sweep matrix:** soils {clay, loam} × storms {0.5×0.30 d; long-gentle; short-intense; one
  two-storm sequence} × widths (snapped), at mild contrast where B0 licenses it; SMG fallback; frame
  audit + solver ledger standing.
- **B3 — registered retention-shape mini-axis (Codex #10 — promoted from non-goal):** the storage
  mechanism is *retention*-contrast, so α/n are first-order for drainable storage. One registered fill
  variant (gravel-like curve) at fixed Ks after the base matrix, so retention effects are never silently
  folded into a Ks-equivalence claim.
- **Deliverable:** the design-rule envelope (record + viz): where Δ ≈ storage/rain holds, where each of
  the five boundaries breaks it, per-meter benefit tables.

## Phase C — unit-cell + the first CONNECTED reference (Tier R for connectivity)

- **C1 — unit-cell geometry** (Arik's chosen phase 2, 2026-07-01): spacing knob + per-area
  normalization → benefit per treated hectare.
- **C2 — first connected two-element demo** (channel intercepting the convergence line feeding a
  tunnel/outlet via Phase-A machinery), resolved at mild contrast, snapped, in-envelope.
  **Confound-controlled additivity design (Codex #6):** paired designs with **equal total drainable
  storage, equal treated footprint, equal outlet opportunity**, plus a **disconnected same-storage
  control**; report `Δ_connected − Σ Δ_isolated` only after normalizing by storage and per-area capture.
  The physics question: is routing load-bearing, or is connectivity just storage placement?
- **Gates:** books (extended budget); per-eff-width consistency; the pre-registered normalized
  additivity comparison.

## Phase D — Tier P: the production network representation (decision + build)

- **D0 — sidecar mechanics spike (Codex #7 — BEFORE the host decision):** prove the ParFlow per-timestep
  exchange pattern on a toy: a localized, signed, time-varying source/sink replay hitting an exact mass
  target, with restart/forcing-file cadence documented and **timestep-halving convergence of the
  operator-split exchange error**. If the mechanics don't hold in the Docker image, D-i is not a real
  option and the decision collapses to D-ii vs staying Tier-R-only.
- **D-i — ParFlow sidecar (single-code path):** external 1-D network model (storage + Darcy conveyance +
  interface conductances) exchanging via the D0-proven mechanism (the CLM coupling pattern; no fork).
- **D-ii — in-house revival (independence path):** M4 exchange laws + a routed 1-D network via the
  sequential-coupling pattern (NOT the retired blocked-[ψ,H_f] monolith) + an `Ss`-style saturation
  regularization (numerics, not physics — **needs Arik sign-off**, amends the locked no-`Ss` assumption).
- **Gate E3 — widened to a SEQUENCE (Codex #8):** (1) closed-base storage H2H (matched BC + overland-only
  metric, snapped w=0.30, FC *and* wet antecedents, |Δ_in-house − Δ_ParFlow| ≤ 2 pp, |bal| ≤ 0.5 %);
  (2) finite-outlet H2H with metered outlet flux (the conveyance regime — the actual open falsifier);
  (3) connected two-element H2H (conservation + routing-timing metrics). Passing (1) alone licenses
  storage-only claims, nothing more.
- **Decision rule:** D-i if A+C show weakly-coupled/additive network behavior and sweeps stay
  ParFlow-tractable AND D0 passes; D-ii if field-scale/speed/credibility-independence become binding
  (E3 also restores the "two codes agree" story the 07-01 reset left void).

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
(sequential/upwind stand); optimizer/placement work (post-W4); pushing any of this to origin without
Arik. (Retention-shape is NO LONGER a non-goal — promoted to B3 per Codex #10.)

## Sequencing & first actions

**A0 leads** (regime-forcing + metering spike — everything downstream depends on its report); B0/B1
pre-registration + deck metadata upgrades run alongside; **B2 sweeps after A0 reports**; C after A;
D decision after A + C + D0 (E3 only if D-ii). First concrete actions on approval: (1) A0 spike design,
(2) commit A2/B0/B1 pre-registrations, (3) deck upgrades (`PF_STORM_DUR`, outlet knobs, `eff_width`
metadata — TDD on tag logic), (4) Codex review of A0's design (= A1), then run.

## Codex adversarial review of this plan (2026-07-02) — findings & dispositions (rev. 2)

11 findings, overall verdict "redesign" → this revision. **#1 (critical, ACCEPTED):** G-regime
unreachable in the inherited box (supply-limited; 1.8 m³ rain vs ~0.5 m³ pore volume) → A0
regime-forcing + G-reachability + split kill criteria. **#2 (critical, ACCEPTED):** outlet flux must be
independently metered, not a budget residual → extended budget identity + buffer-block-with-overland-exit
as primary construction (Manning edge-flux metering), plug-to-DirEquil demoted. **#3 (ACCEPTED):** gates
split (G-metered-outlet / G-reachability / G-BC / G-regime). **#4 (ACCEPTED):** mild-contrast shortcut
gated by the B0 storage-dominance classifier (E1's equivalence is storage-regime/clay/one-storm only).
**#5 (ACCEPTED):** +2 failure boundaries (WT-rise storage loss; recession carryover) + a two-storm
sequence + θ-field-measured drainable storage. **#6 (ACCEPTED):** additivity de-confounded
(equal-storage pairs + disconnected control + normalized comparison). **#7 (ACCEPTED):** D0 sidecar
mechanics spike before the host decision. **#8 (ACCEPTED):** E3 widened to a 3-step sequence (storage →
metered outlet → connected). **#9 (ACCEPTED):** A cost revised ~1–1.5 d + 15–25 runs; B2 deferred until
A0 reports (only pre-registration parallel). **#10 (ACCEPTED):** retention-shape promoted to registered
B3. **#11 (ACCEPTED):** stale "near-surface ESTABLISHED" sentence in reassessment §11 amended with a
supersession pointer to the §6 downgrade.
