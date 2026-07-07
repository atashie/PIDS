# Phase B re-registration — storage rule + failure boundaries ON THE PAD CONSTRUCTION

**Date:** 2026-07-06 · **Status:** registered BEFORE implementation/runs (standing rule 1) ·
**Why this exists:** the B0 box-limit finding (`validation/sanity/b0_classifier_boxlimit__2026-07-06.md`)
— the closed unit-cell box saturates under every meaningful storm, so soil/storm regime questions
are unanswerable there. **Arik decision (2026-07-06): option C** — Phase B moves onto the VALIDATED
conveyance construction (`_pad_ps0.1`, A0/A2/A3 records), which has a working, metered exit.
**Sequence:** this doc committed → deck phase-loop refactor + regression gate → Codex design review
(A1-style, before any battery) → B0′ battery → B1′ battery → records.

## 1. What changes conceptually

On the pad construction the feature has TWO benefit channels, separately observable (A2 §3):
**storage** (the trench's one-shot air volume, S_drain, θ-measured per run) and **delivery**
(continuous interception routed to the outlet: CQ at the metering plane + the gap-lane arrest).
The outlet-amputated variant (sb3-style, trench ending under the berm — validated as a negative
control in A2, reproducing Δ ≈ S_drain to 3 %) isolates the storage channel INSIDE the same
construction. Phase B's questions translate:

- The old rule "benefit ≈ S_drain / rain" becomes the **storage identity**, tested on amputated
  legs (where the domain still drains overall — no box wall).
- The boundaries become **capture/delivery** questions: when does supply, intake, soil
  competition, antecedent wetness, or storm sequencing break the reference behavior?

**Mild-contrast licensing (B0′ purpose, revised):** A2 proved delivery is strongly Ks-dependent
(the 81× ladder), so the mild-contrast shortcut is DEAD for conveyance quantities by our own
result. B0′ can license mild contrast ONLY for storage quantities: if an amputated leg's storage
identity holds across Ks rungs {8.64, 864} (|Δvol − own S_drain| ≤ 15 % both; rung Δfrac agreement
≤ 1 pp), the B2 storage sweeps may run that case at Ks 8.64. Delivery legs always run at the
declared outlet design + fill Ks (the A3 standing rule: conveyance numbers are quoted FOR a
pre-declared outlet design — here always `_pad_ps0.1 sb1`, fill Ks 864 unless the case says
otherwise).

## 2. B0′ — storage-identity classifier (pad construction, amputated legs)

Cases: **clay/reference** (0.5 m/d × 0.60 d — baseline S2b + open-outlet S1b already banked) and
**loam/reference** (0.5 m/d × 0.60 d, PF_SCENARIOS=loam). Runs per case: baseline + amputated
(sb3) at Ks {8.64, 864} → clay needs 2 new (amputated 8.64, 864 — wait: A2's sb3 IS clay/864
amputated, banked) → **new runs: clay-amp-8.64, loam-base, loam-amp-8.64, loam-amp-864 = 4**.
Gates per case: (a) storage identity |Δvol − own S_drain| ≤ 15 % per rung; (b) rung agreement
≤ 1 pp; (c) NO box-limit flag (overfill audit stays armed; on the pad it should never fire at
these storms — if it does, that is a finding). Pass ⇒ storage-quantity sweeps licensed at mild
contrast for that soil.

## 3. B1′ — five failure boundaries, translated (pad construction, feature at Ks 864)

Reference points (banked): S1b (clay 0.5×0.6: CQ 1.654, plateau ≈ 2.7–3 m³/d post-fill),
S4b (0.30 d: CQ 0.738), S2b baseline (gap 3.708). Registered model for (i): **CQ ≈
plateau_rate × (storm_dur − t_fill) + drain-down**, t_fill ≈ 0.08–0.12 d (from the S1b/S4b pair).

1. **(i) Rain-capped** (0.5 m/d × 0.06 d; storm < fill time): predict CQ ≤ 0.15 m³ (essentially
   drain-down of a partial fill; the two banked points extrapolate to ~0). Runs: feature + base.
2. **(ii) Soil competition** (loam, 0.5 m/d × 0.60 d, open outlet): loam's catchment absorbs more
   rain → less supply to the trench. Predict: CQ_loam < CQ_clay(1.654) AND Q_gap_base,loam <
   Q_gap_base,clay (3.708) — the supply proxy; register the comparison, not a number. Runs:
   feature (loam-base shared with B0′).
3. **(iii) Intake-limited** (2.0 m/d × 0.075 d, same 0.15 m depth as (i)×burst): the burst
   overwhelms trench intake → interception fraction drops. Predict: (Q_gap,base − Q_gap,feat) /
   Q_gap,base SMALLER than the reference case's arrest fraction (50 %). ⚠ solver ledger armed
   (the B0-ci lesson: intense rain on saturated states = stiffness pockets; SUBSTEPS 20 → SMG;
   stall at all levers = envelope finding, reported not hidden). Runs: feature + base.
4. **(iv) WT-rise / antecedent consumption** (0.5 m/d × 1.2 d): the catchment soil fills during
   the long storm; drainable trench volume at fill time < at t=0. Predict (amputated leg):
   Δvol ≈ S_drain(at fill time) within 20 %, and < S_drain(t=0) by > 5 %. The OPEN-outlet twin
   tests delivery persistence: CQ(1.2 d) ≈ plateau × (1.2 − t_fill) within 25 % (does delivery
   simply keep going once storage is spent? — the conveyance answer to the WT-rise boundary).
   Runs: feature-open + feature-amputated + base.
5. **(v) Two-storm REGENERATION** (0.30 storm + 0.20 gap + 0.30 storm + 0.30 recession,
   t_end 1.10): **the headline inversion.** Closed-box logic says storm 2 gets nothing (one-shot
   bucket). With a working outlet, the vessel drains during the gap (plateau ~2.7 m³/d × 0.20 d ≫
   S_drain 0.23) ⇒ **predict storm-2 delivery ≈ storm-1 delivery within 20 %** (windowed CQ), and
   the antecedent audit (vessel mean S at the exact t=0.50 frame) shows substantial drain-down
   (< 0.6 vs the amputated twin's ≥ 0.9). The AMPUTATED twin carries the old prediction: storm-2
   Δvol ≤ 0.15 × storm-1 Δvol. Runs: feature-open + feature-amputated + base (two-storm each).
   **Output times:** phases at 20/20/20/40 frames (dumps 0.015/0.010/0.015/0.0075) → 101 frames,
   boundaries exactly on dumps; windowed budgets via the TDD'd `windowed_partition` +
   `rain_schedule` machinery; storm windows (0, 0.3) and (0.5, 0.8).

**New runs: B0′ 4 + B1′ 9 = 13** (~5 min each; two-storm ~2×). All gates evaluated with the
existing TDD'd functions; books v2 + G-lane + frame audit + overfill audit armed on every run.

## 4. Deck work required (the only unbuilt piece) + its regression gate

`run_scenario` currently hardcodes two phases (storm → recession). Refactor to a PHASE LOOP:
default = [(rate, storm_dur, N_STORM), (0, rec, N_REC)] — **must reproduce current behavior
exactly**; `PF_TWO_STORM=1` = [(rate, 0.30, 20), (0, 0.20, 20), (rate, 0.30, 20), (0, 0.30, 40)],
tag `_2storm`, npz saves `rain_schedule` (the analysis side is already TDD'd and green).
**Regression gate (registered):** rerun one banked pad tag (S4b's, the cheapest) with the
refactored deck and require `times` identical and `frac` equal to ≤ 1e-10 before any B′ run.

## 5. Process

Codex design review of THIS document + the refactor before the batteries (standing rule 5);
findings dispositioned in place; batteries after. Overfill audit + solver ledger + books v2 +
one-sided G-lane + stalled/t_end audit armed everywhere. Every deviation logged in §6 (to be
appended), none silent.
