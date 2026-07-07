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

**Registered observables (Codex review #2/#10 — the ambiguity fix):** on the two-lane pad
construction the storage benefit is **Δvol := Q_gap(baseline) − Q_gap(amputated)** — the arrest of
the catchment's spillway-lane runoff, same soil/storm/construction, per-lane Manning cumulative
(`lane_edge_flux`). VERIFIED against the banked A2 numbers: sb3's ΔQ_gap = 0.223 m³ matches its
own θ-measured S_drain 0.230 to 3 %, while the total-outflow delta misses by ~17 % (the trench
also dewaters neighboring soil — total_out mixes that in; it is NOT the storage observable). The
cross-check quantity is **V_max** (the vessel's own θ-measured storage rise,
`vessel_drainable_storage`). Total-runoff `frac` is registered as AUDIT-ONLY here (books), never
a benefit number. The mild-contrast license, if earned, covers exactly these storage observables
(ΔQ_gap, V_max) — nothing else.

Gates per case: (a) storage identity |ΔQ_gap − own S_drain| ≤ 15 % per rung (S_drain = the run's
own V_max); (b) rung agreement of ΔQ_gap ≤ 1 pp of catchment rain; (c) NO box-limit flag
(overfill audit stays armed; on the pad it should never fire at these storms — if it does, that
is a finding). Pass ⇒ storage-quantity sweeps licensed at mild contrast for that soil.

## 3. B1′ — five failure boundaries, translated (pad construction, feature at Ks 864)

Reference points (banked): S1b (clay 0.5×0.6: CQ 1.654, plateau ≈ 2.7–3 m³/d post-fill),
S4b (0.30 d: CQ 0.738), S2b baseline (gap 3.708). Working picture for (i): **CQ ≈
plateau_rate × (storm_dur − t_fill) + drain-down**, t_fill ≈ 0.08–0.12 d — a HEURISTIC
EXTRAPOLATION from the S1b/S4b pair (Codex #5: two integrated points cannot uniquely identify
plateau + fill time + drain-down; the model is the physical story, NOT itself a registered
quantity). What IS registered per boundary are the numeric gates below.

1. **(i) Rain-capped** (0.5 m/d × 0.06 d; storm < fill time): registered gate **CQ ≤ 0.15 m³**
   (essentially drain-down of a partial fill; the heuristic extrapolates to ~0). Runs: feature +
   base.
2. **(ii) Soil competition** (loam, 0.5 m/d × 0.60 d, open outlet): loam's catchment absorbs more
   rain → less supply to the trench. Predict: CQ_loam < CQ_clay(1.654) AND Q_gap_base,loam <
   Q_gap_base,clay (3.708) — the supply proxy; register the comparison, not a number. Runs:
   feature (loam-base shared with B0′).
3. **(iii) Intake-limited** (2.0 m/d × 0.075 d, same 0.15 m depth as (i)×burst): the burst
   overwhelms trench intake → interception fraction drops. Predict: (Q_gap,base − Q_gap,feat) /
   Q_gap,base SMALLER than the reference case's arrest fraction (50 %) — computed against the
   burst's OWN baseline (run in-battery), never the 0.5 m/d baseline. **Attribution audit
   (Codex #6 — the confounder):** a low arrest fraction under the burst could also come from the
   baseline gap lane carrying water differently (deeper ponding, faster sheeting), not from the
   trench failing to swallow. Discriminator, registered: the vessel's mean saturation at storm
   end + its fill time. If the vessel is NOT full when the storm ends (S < 0.95) while arrest is
   low → intake-limited confirmed (water bypassed an unfilled trench). If the vessel IS full →
   the drop is supply/behavior of the burst, and the boundary is reported as such, not as an
   intake limit. ⚠ solver ledger armed (the B0-ci lesson: intense rain on saturated states =
   stiffness pockets; SUBSTEPS 20 → SMG; stall at all levers = envelope finding, reported not
   hidden). Runs: feature + base.
4. **(iv) WT-rise / antecedent consumption** (0.5 m/d × 1.2 d): the catchment soil fills during
   the long storm and the water table rises, so part of the trench's air space gets taken from
   BELOW (groundwater) rather than from arrested surface runoff. **Operational definitions
   (Codex #7):** V(t) = the vessel's θ-measured storage-rise series (`vessel_drainable_storage`);
   V_max = its maximum; t_fill = the first saved frame with V(t) ≥ 0.95·V_max (`fill_time`).
   Registered prediction (amputated leg): **ΔQ_gap / V_max < 0.95** — the runoff actually
   arrested falls short of the vessel's total fill by > 5 %, because the shortfall was supplied
   by the rising water table, not the surface. (The from-below/from-above split is not directly
   measurable; the DIRECTION and size of the ΔQ_gap-vs-V_max discrepancy is, and that is what is
   registered. Saturation fields reconcile the narrative as an audit.) The OPEN-outlet twin
   tests delivery persistence: CQ(1.2 d) ≈ plateau × (1.2 − t_fill) within 25 % (does delivery
   simply keep going once storage is spent? — the conveyance answer to the WT-rise boundary).
   Runs: feature-open + feature-amputated + base.
5. **(v) Two-storm REGENERATION** (0.30 storm + 0.20 gap + 0.30 storm + 0.30 recession,
   t_end 1.10): **the headline inversion.** Closed-box logic says storm 2 gets nothing (one-shot
   bucket). With a working outlet, the vessel drains during the gap (plateau ~2.7 m³/d × 0.20 d ≫
   S_drain 0.23) ⇒ **predict storm-2 delivery ≈ storm-1 delivery within 20 %.**
   **Delivery attribution (Codex #3 — the delayed-delivery fix):** the vessel keeps delivering
   AFTER rain stops (that is the whole point), so cutting each storm's delivery at its rain-off
   would throw away real storm-1 water and bias the ratio. Registered attribution: **equal-length
   windows — storm 1 owns CQ over (0, 0.50) (its storm + the full gap drain-down), storm 2 owns
   CQ over (0.50, 1.00) (its storm + an equal 0.20 d drain-down)**; window-differences of the
   cumulative meter series via the TDD'd `windowed_cum`; the residual tail (1.00, 1.10) is
   audit-only. The deck's recession dumps every 0.010 d (30 frames) so t = 1.00 lands exactly on
   a saved frame → phases 20/20/20/30 = 91 frames, all boundaries on dumps.
   **Lane-resolved windows (Codex #8):** the same `windowed_cum` applies to the gap-lane
   cumulative (per-storm arrest); `windowed_partition` totals are the per-window BOOKS audit
   only — never a delivery number.
   Antecedent audit: vessel mean S at the exact t = 0.50 frame shows substantial drain-down
   (< 0.6) vs the amputated twin (expected ≥ 0.9).
   **Amputated twin (Codex #4 — the leaky-vessel branch):** amputation shortens the trench (no
   sealed walls), so the parked water CAN seep slowly into the surrounding clay during the gap
   (estimated ≲ 0.03 m³ over 0.20 d through ~5 m² of clay wall — small vs 0.23, hence the ≥ 0.9
   expectation). Registered branch: IF the amputated twin's t = 0.50 vessel saturation is ≥ 0.9,
   the one-shot gate applies: **storm-2 ΔQ_gap ≤ 0.15 × storm-1 ΔQ_gap** (windowed, same
   attribution). IF it drained below 0.9 (seepage larger than estimated — itself a finding: the
   clay matrix accepts the vessel's water), the one-shot gate is REPLACED by a regained-capacity
   reconciliation: storm-2 ΔQ_gap ≈ (V_max,storm1 − V(0.50)) within 25 %. Either way the run is
   reported, not discarded. Runs: feature-open + feature-amputated + base (two-storm each).

**New runs: B0′ 4 + B1′ 11 = 15** (Codex #1 — the count was mis-summed as 9/13; the enumerated
list is (i) 2 + (ii) 1 + (iii) 2 + (iv) 3 + (v) 3 = 11). ~5 min each; two-storm ~2×. All gates
evaluated with the existing TDD'd functions; books v2 + G-lane + frame audit + overfill audit
armed on every run. **Solver (Codex #9):** the two-storm legs put storm 2 on a wet antecedent
state — exactly the B0-ci stiffness-pocket shape — so they carry the SAME pre-registered ladder
as the burst (SUBSTEPS 20 first, SMG second, answer-invariance spot-check if a lever is used);
any phase truncation is caught by the stalled audit (times end short of t_end).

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
one-sided G-lane + stalled/t_end audit armed everywhere. Every deviation logged in §6, none
silent.

## 6. Codex design review (2026-07-06) — verdict NOT READY → all findings dispositioned pre-run

Ten findings (2 critical, 6 major, 2 minor); every disposition amended IN PLACE above before any
battery run. Verification notes (receiving-review discipline — each checked against code/banked
numbers, not taken on faith):

1. **(critical) Run count 9/13 wrong** — CONFIRMED by independent recount (also caught before the
   review landed). Fixed: B1′ = 11, total 15.
2. **(critical) Δvol ambiguous on the two-lane construction** — CONFIRMED against banked A2
   numbers: ΔQ_gap matches sb3's own S_drain to 3 %; the total-outflow delta misses by ~17 %
   (trench dewaters neighboring soil). Registered: Δvol := ΔQ_gap (spillway-lane arrest); V_max
   cross-check; frac audit-only (§2).
3. **(major) Windowed CQ under-attributes delayed storm-1 delivery** — CONFIRMED (and the
   registered boundary t=1.0 was not even on a saved frame at the 0.0075 d recession cadence).
   Fixed: equal-length attribution windows (0, 0.5)/(0.5, 1.0); `windowed_cum` TDD'd; deck
   recession cadence 0.010 d (30 frames, 91 total) — deck edited, tag/schedule tests green.
4. **(major) Amputated two-storm one-shot premise under-licensed (unsealed walls seep)** —
   CONFIRMED against the deck (amputation only shortens the box). Registered the conditional
   branch on the t=0.50 antecedent audit + the regained-capacity fallback gate (§3.5).
5. **(major) Linear CQ model overclaimed from two points** — CORRECT; reworded as heuristic
   extrapolation; the registered gate stays the falsifiable CQ ≤ 0.15 m³ (§3 preamble + §3.1).
6. **(major) Intake-limited gate confounded by baseline burst hydraulics** — CORRECT; registered
   the vessel-saturation/fill-time discriminator for attribution (§3.3).
7. **(major) S_drain(at fill time) not operational** — CORRECT; replaced with measurable
   quantities: V(t), V_max, t_fill (0.95 threshold, `fill_time` TDD'd), gate ΔQ_gap/V_max < 0.95
   (§3.4).
8. **(major) Lane-resolved windows vs total-out not separated** — CORRECT; registered:
   `windowed_partition` = per-window books audit only; delivery + arrest = `windowed_cum` on the
   meter/lane cumulatives (§3.5).
9. **(minor) Wet-antecedent storm-2 stall path unregistered** — registered the same solver
   ladder + stalled-audit coverage (§3 footer).
10. **(minor) Mild-contrast license scope** — resolved by #2: the license names ΔQ_gap + V_max
    explicitly (§2).

Code changes from this review: `feature_analysis.windowed_cum` + `feature_analysis.fill_time`
(TDD, RED→GREEN), deck two-storm recession 40→30 frames. Suite 82 passed. The default-path
regression gate is unaffected (two-storm only). Follow-up glue hardening (pre-battery):
`lane_pad_rain` schedule-aware (TDD) + `analyze_spike` feeds the actual storm schedule to lane
rain, books rain, and the books-drift window (anchored on the LAST rain-off) — banked A2 table
reproduced identically after the change (regression-checked).

## 7. In-battery deviations + findings (logged as they happened, 2026-07-06/07)

- **D1 — the pad overfill tripwire FIRED on the banked clay baseline (real physics, registered
  finding):** at the reference storm the clay SUBSURFACE saturates completely (ΔW = 0.2179 m³ =
  the entire initial drainable air, to 4 d.p.; domain mean saturation → 1.0000 at rain-off) even
  though the SURFACE exit works perfectly (books close ≤ 1 %, run valid — unlike the closed box,
  where the same signature invalidated the classifier). Meaning: on this construction, in clay,
  every reference storm is supply-abundant for the soil column; soil competition cannot express
  in clay (that is what the loam case probes). Per the registered gate (c), the clay storage
  LICENSE is formally blocked pending Arik's disposition, even though the identity gates (a)+(b)
  pass on the trench's own terms. The report now prints `consumed` (ΔW / initial air) — the
  substantive signature — because the audit's absolute mean-S ≥ 0.98 threshold is
  retention-fragile on clay (initial mean-S is already 0.967).
- **D2 — loam legs stall at default solver settings:** `bp0_loam_base` + `bp0_loam_amp8.64`
  dt-collapsed mid-storm at SUBSTEPS 5 (51/50 frames; the stalled audit caught both; the loam
  profile fills its 0.78 m³ of air within ~0.15 d and rain-on-saturated-loam is a stiffness
  pocket). `bp0_loam_amp864` and `bp1_loam_feat` completed CLEAN at the same settings (books
  ≤ 0.31 %) — the stall is case-dependent, not soil-universal. REGISTERED RERUN (the standing
  ladder, gapr precedent): stalled npzs set aside as `STALLED_ss5_*`, legs rerun at SUBSTEPS 20;
  escalate to SMG only if still stalled; answer-invariance is carried by the in-battery pair
  (loam_amp864 clean at ss5 gives the cross-check scale). **Rerun outcome:** `bp0_loam_base`
  CLEAN at ss20 (81 frames, books 0.59 %); `bp0_loam_amp8.64` STILL STALLS at ss20 (50 frames,
  set aside as `STALLED_ss20_*`) → SMG rung launched (PF_PRECOND=SMG, ss20 retained; tagged
  `_pcSMG` per the standing tag rule; the E2 precedent — SMG opened the PFMG-conditional walls
  answer-invariantly — plus the clean PFMG loam pair anchor the cross-check). If SMG also stalls:
  envelope finding, reported. **SMG outcome: ALSO STALLS (51 frames; KINSOL_KRYLOV_FAILURE,
  residual plateau 5.04e-5 to 12 digits — a hard consistency wall ≫ even the documented tol-1e-5
  lever's range) → ENVELOPE FINDING: loam catchment + amputated LOW-K (8.64) fill on the pad at
  the reference storm is outside the solver envelope at every registered lever.** REGISTERED
  AMENDMENT (pre-run): the loam mild rung moves 8.64 → 86.4 (still mild contrast, ~170× vs loam;
  ss20 pre-armed given loam's stall rate); if the identity holds on {86.4, 864}, the loam license
  is granted WITH SCOPE Ks ≥ 86.4 (B2 loam storage sweeps may not use 8.64 — it is solver-dead
  here); if 86.4 also stalls, the loam license = NOT EVALUABLE.
- **D4 — two BASELINE stalls in the battery tail (both caught by the stalled audit); the
  matching FEATURE runs completed clean:** (a) `bp1_wt_base` (clay, 1.2 d storm) dt-collapsed
  before runoff onset at default SUBSTEPS 5 (41 frames, zero spillway flow) → ss20 rerun
  (first rung for this leg); (b) `bp1_2s_base` (two-storm) died mid-sequence at 75/91 frames
  DESPITE the pre-armed ss20 — the pre-registered wet-antecedent storm-2 risk (#9) → SMG rung
  (ss20 retained, `_pcSMG` tag). Observation for the record: on identical storms the
  feature-bearing twins (`bp1_wt_open`, `bp1_wt_amp`, `bp1_2s_open`, `bp1_2s_amp`) all completed
  at lower or equal lever settings — the trench relieves the surface-saturation shock the bare
  clay baseline hits. Stalled npzs set aside per the standing convention. **Follow-up (2s_base):
  the SMG rung ALSO loses storm 2** — and it exposed a HOLE in the stalled audit: the storm-2
  phase died with ZERO frames while the recession restarted on the planned clock, so the run
  reached t_end and the audit passed; only the books gate (48.8 %) caught it, and the (v)
  amputated one-shot "PASS" computed against that baseline was VACUOUS → RETRACTED. Fixes,
  registered: (1) the stalled audit now also requires every storm-schedule phase boundary to
  land on a saved frame (TDD'd; the 71-frame npz now flags); (2) the storm-2 KINSOL signature
  is a DESCENDING residual (1.26e-5) at the 200-iteration cap — the documented v1 tol-1e-5
  class (w=0.15 precedent), NOT the loam hard wall → third rung = PF_TOL 1e-5 (ss20, PFMG;
  tagged `_tol1e-5`); (3) IF the tol rung also fails, the (v) amputated one-shot gate moves to
  the VESSEL-side observable (registered fallback, same physical claim, no baseline needed):
  storm-2 vessel-storage gain ≤ 0.15 × storm-1 gain — already measured at V_gain(s2) = 0.0035
  vs V_gain(s1) = 0.2098 = **1.7 %** (one-shot confirmed on the vessel).
- **R1 — B0′ loam storage identity FAILS on both rungs, rung-CONSISTENTLY (a boundary finding,
  not an artifact):** identity error 22.7 % (Ks 86.4) / 23.4 % (864) with rung agreement 0.04 pp
  — the loam trench gains its full air volume (V_max ≈ 0.21 m³) but arrests only ~0.16 m³ of
  spillway runoff. The ~25 % shortfall is soil-supplied fill (the permeable loam matrix wicks
  into the high-K vessel laterally / from the rising water table), the same mechanism the
  WT-rise boundary predicts for clay at long storms. Consequence: "benefit = trench air volume"
  is a CLAY-VALID rule; in permeable soils the benefit accounting must split surface-captured
  vs soil-borrowed water. Loam mild-contrast license = NOT GRANTED as registered (and the
  finding matters more than the license).
- **R2 — two-storm headline (open outlet): the closed-box one-shot rule is decisively INVERTED,
  but the registered ±20 % gate FAILS in the OPPOSITE direction and the drain-down mechanism is
  REFUTED:** storm-1 window delivers 0.7454 m³, storm-2 window 0.9112 m³ — ratio 1.223 (storm 2
  delivers 22 % MORE; the registered band was ±20 %, so FAIL as registered — reported, not
  reinterpreted). The antecedent audit also refutes the registered mechanism: the vessel does
  NOT drain in the gap (S(0.50) = 0.987 vs the predicted < 0.6; V drops only 0.230→0.224).
  Diagnosis: the open trench is a continuous CONDUIT, not a bucket — during the gap the
  saturated clay matrix keeps re-feeding it (the matrix-desorption drain pathway), so delivery
  never stops; storm 2 out-delivers storm 1 because its wet-antecedent supply starts instantly
  while storm 1 paid the runoff-onset + fill delay (~0.1 d of plateau ≈ the 0.17 m³ gap).
  The amputated twin's antecedent audit behaves AS REGISTERED (S(0.50) = 0.992 ≥ 0.9 → the
  one-shot branch applies; its windowed arrest awaits the D4 baseline rerun).
- **D3 — books v2 relative-end criterion is denominator-fragile at small storms:** the
  rain-capped BASELINE shows end-closure 3.00 % of its own rain — but its rain is only 0.432 m³,
  so the absolute miss (0.013 m³) sits inside the documented one-dump frozen-trapezoid band
  (0.001–0.042 m³ across the banked pad runs), and the LEAK discriminator (late drift 0.001 %,
  flat) passes. Disposition: record-level attribution (no gate-code change mid-battery); the
  binding books evidence at small storms = the drift discriminator + the absolute-jump
  attribution, both to be shown in the record.
