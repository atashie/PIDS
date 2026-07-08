# Free-drainage soil/storm battery — BINDING RECORD (2026-07-08)

**What was tested:** does the conveyance regime (delivery ≫ storage), established for clay under
one reference storm on the review-hardened free-drainage outfall (toe-drop) construction,
generalize across soils and storm patterns? Registration + iteration log:
`docs/plans/2026-07-08-free-drainage-soil-storm-battery.md`. Matrix: 2 soils (clay Ks 0.148,
loam Ks 0.25) × 3 storms (ref 0.5 × 0.6 d; burst 2.0 × 0.15 d = same 0.30 m depth at 4× rate;
long 0.5 × 1.2 d = 2× volume) + 2 competition baselines. Construction: shallow trench (0.30 m)
along the valley line, terrain-following grid, 2 % grade, fill Ks 864, outfall toe drop 0.35 m.
Delivery CQ = solver-native `vely` at the outfall face over the trench columns; S_drain
θ-measured per run. 6 new runs (5 feature + 1 baseline) + clay·ref (fo6) and clay·base (fo8)
reused; loam·long needed the SMG solver rung.

## 1. Verdict, in plain language

**Conveyance generalizes** (narrowed per Codex review, §7). In every soil and every storm the
trench delivered many times its own drainable storage to the outfall — 21× to 51× — while the
outlet-BLOCKED controls from the FO spike deliver ≪ storage (fo9 0.002×, closed-face fo4
≡ storage-only). So the gate discriminates a CONVEYING trench from a storage bucket, and the
conveying character is not a clay-or-reference-storm peculiarity. **Precise claim:** cumulative
delivery is a large multiple of trench storage across all tested cells, and the
competition/intensity/duration RESPONSES are as predicted — NOT a blanket "conveyance dominates
under all conditions" (a cell could in principle pass the 2× bar while supply-starved; none here
is, but the bar alone does not prove commercial strength). The three stress-test responses,
with the open toe keeping conveyance ahead of the storm:

1. **More permeable soil ⇒ slightly less delivery** (soil competition). Loam soaks up more of the
   storm before it reaches the trench, so the trench receives less supply — loam delivered 2.48 m³
   vs clay's 2.83 (−12 %), and the same ordering shows in the no-trench baselines (the catchment
   stream reaching the toe is smaller in loam). The trench still worked strongly (22× storage).
2. **A cloudburst delivers slightly less total, via a modest CAPTURE cap — clearest in clay,
   marginal in loam** (refined per Codex review, §7). Same total rain depth (0.30 m): the burst
   delivers −5.4 % in clay (2.685 vs 2.838) and −0.8 % in loam (2.464 vs 2.483). The mechanism is
   NOT "less time to convey" — the equal-window check (§3) shows the burst FRONT-LOADS, delivering
   MORE than the reference at the same elapsed time (0.45 d). Rather, at equal total rain the burst
   captures slightly less: during the intense burst, part of the flow sheets past the trench as
   direct overland before it can be taken in (the trench fills in ~15 min and saturates,
   vessel_s_end 1.00). So the free toe's capture rate is high enough that a 4× burst is nearly
   fully intercepted — the cap is real but small in clay and essentially neutral in loam.
3. **A storm of twice the volume delivers slightly MORE than twice as much** (delivery
   persistence). Long/ref = 2.07× (clay), 2.22× (loam) — above 2× because the reference storm pays
   a fill-transient that the long storm has already paid, so its extra 0.6 d is all at plateau
   (loam's higher multiple reflects its longer fill time eating a bigger fraction of the shorter
   reference).

## 2. The gate table (evaluator output; STALLED excluded)

```
       cell frames stall  CQ_toe S_drain CQ/Sdr t_fill vS_end  q_edge  booksV2%
   clay_ref     81 False  2.8378  0.1141  24.88  0.060  0.989   3.369    P 0.26   [ss20]
 clay_burst     81 False  2.6850  0.1156  23.23  0.011  1.000   3.421    §3 (drift flat)
  clay_long     81 False  5.8667  0.1141  51.43  0.060  0.989   6.949    P 0.14
   loam_ref     81 False  2.4828  0.1141  21.77  0.150  0.989   2.946    P 0.03
 loam_burst     81 False  2.4641  0.1156  21.32  0.019  1.000   3.008    §3 (drift flat)
  loam_long     81 False  5.5114  0.1141  48.32  0.150  0.989   6.533    P 0.17  [SMG]
   clay_base     81 False    (n/a: no trench)                    3.456    P 0.91
   loam_base     81 False    (n/a: no trench)                    2.983    P 0.61
```
(clay·ref shown at ss20 = 2.8378, the Codex-review spot-run; the banked fo6 ss5 was 2.8341,
0.13 % apart — §4. loam·long ran at the SMG solver rung; ss20 stalled — §4.)

## 3. Registered gates, one by one

- **G-ss-regime (PRIMARY): REACHED in ALL SIX cells** — CQ/S_drain: clay {24.9, 23.2, 51.4},
  loam {21.8, 21.3, 48.3}. The conveyance regime is soil- and storm-general on this construction.
- **G-ss-competition: PASS** — loam·ref CQ 2.483 < clay·ref 2.838; supply proxy (baseline
  toe-edge outflow, a CATCHMENT-STREAM proxy) loam 2.983 < clay 3.456. Registered ordering
  confirmed; magnitude −12 %. Mechanism = consistent interpretation (§7 #2), not independently
  proven — the delivered water rejoins the same edge, so the edge is not a trench-supply meter.
- **G-ss-intensity: PASS both soils, mechanism REFINED (Codex §7).** Burst total < ref at the same
  depth (clay 2.685 < 2.838, −5.4 %; loam 2.464 < 2.483, −0.8 %). The registered "throughput cap"
  attribution was underdetermined by the raw totals (the burst runs a shorter window), so the
  EQUAL-WINDOW check settles it: at t = 0.45 d (the burst's full extent) the burst has delivered
  MORE than the ref (clay 2.685 vs 2.019; loam 2.464 vs 1.646) — it front-loads, it is not
  time-starved. The lower burst TOTAL at equal rain is therefore a genuine capture cap (some flow
  sheets past during the intense burst), clear in clay and marginal in loam. CQ is asymptotic by
  each run's end (< 0.01 % growth in the last 10 %), so the totals are complete.
- **G-ss-duration: PASS both soils** — long > ref at 2× volume: clay 5.867 = 2.07 × ref, loam
  5.511 = 2.22 × ref (plateau persistence; loam's higher multiple reflects its longer fill time
  eating a smaller fraction of the long storm).
- **Books:** both BURST runs close at 1.71 %/1.75 % end but with FLAT late drift (0.0025 %/
  0.0012 %) → the benign one-time rain-off frozen-trapezoid jump (larger here because the burst's
  high edge rate makes a bigger single-dump jump — the Phase-B D3 class). The binding books
  evidence is the flat leak-discriminator drift; end-relative closure is denominator/rate-fragile
  at high intensity. All other runs ≤ 0.91 %.
- **loam·long (SMG rung): CLEAN at SMG** (81/81, books 0.17 %) — CQ 5.511 = 48.3 × storage =
  2.22 × its reference; regime + duration both PASS. ss20 had stalled (46/81); SMG opened it
  answer-invariantly (E2 precedent). The one cell needing the second solver rung; number banked.

## 4. Solver ledger

| cell | ss20 | SMG |
|---|---|---|
| clay·{ref,burst,long}, loam·{ref,burst} | CLEAN | — |
| loam·long | STALL 46/81 (books 49.75 %) | CLEAN 81/81 (books 0.17 %) |

fo6/fo8 (clay ref/base) ran at their banked ss5; all new runs pre-armed ss20 (validated
answer-invariant). Stalled npz set aside as `STALLED_ss20_*`.

**Solver answer-invariance anchor (for the loam·long SMG number):** clay·long ran clean at BOTH
ss20 and SMG → CQ 5.8667 vs 5.8684 = **0.030 % apart**. The PFMG(ss20)-vs-SMG preconditioner is
answer-invariant on a completing case here, so banking loam·long's SMG number as its physical
value is validated by a direct twin, not just the E2 precedent (Codex Q5).

## 5. Fencing

One geometry (3×4 m, 48×20×16), one grid, one trench length/width/depth, one fill Ks (864), two
soils, three storms. The generalization claim is: across clay↔loam and gentle↔burst↔long, the
conveyance regime holds and the competition/intensity/duration responses are as predicted — NOT
that the magnitudes extrapolate to other grades, lengths, or a wider soil span (sand untested).

## 6. Open items

- Sand (or a third, coarser soil) would widen the soil span — the natural next extension.
- The capture cap is ≤ 5 % at 4× rate here; a much larger burst (or a longer/narrower trench)
  would locate where the toe-limited capture rate actually binds.

## 6b. Sand extension (Arik 2026-07-08): the registered NULL is REFUTED — with an important caveat

Arik predicted sand would give a null (no feature impact: sand infiltrates everything). **The
prediction is REFUTED as registered, but the mechanism reveals a domain limitation, not a
physics disagreement.** Results (sand, free-drainage toe drop):

| cell | CQ_toe | CQ/S_drain | t_fill | baseline edge |
|---|---|---|---|---|
| sand·ref | 1.261 | 11.12× | 0.42 d | 1.406 (vs clay 3.456) |
| sand·burst | 1.297 | 11.22× | 0.10 d | — |
| sand·long | 3.99 | 35.16× | 0.42 d | — |

- **Regime REACHED in every sand cell** (11–35× storage) — NOT a null. Sand delivery is
  materially LOWER than clay (1.26 vs 2.84, −56 %), so the feature IS weaker in sand
  (Arik's intuition is directionally right), but the trench still conveys strongly.
- **Why not null: saturation-excess, not infiltration-excess.** Sand's Ks (7.13 m/d) far exceeds
  the rain (0.5), so nothing ponds by infiltration-excess — BUT the domain's shallow water table
  (0.35 m in a 1 m column) means the sand profile FILLS during the storm (domain mean saturation
  0.535 → 1.000; every layer saturates) and then rejects rain as saturation-excess runoff (1.41 m³
  of the 3.6 m³ rain leaves overland). The trench intercepts and conveys that. Sand's longer fill
  time (0.42 d vs clay 0.06 d) is the −56 % delivery signal: it soaks up more before it spills.
- **The FIELD-SCALE null Arik expected (deep water table → sand infiltrates all → no runoff → no
  feature effect) is NOT testable in this unit cell** — it is masked by the shallow-WT
  saturation-excess, the SAME domain-depth limitation as the Phase-B B0 box-limit finding
  ([[pids-phasea-conveyance-progress]] / B0 record). To see the true sand null, the domain needs
  a deeper column / lower water table (a registered follow-up if wanted).

**Net:** conveyance generalizes to sand IN THIS DOMAIN (regime reached, delivery −56 %), but the
"sand = null" hypothesis is neither confirmed nor cleanly refuted — it is domain-limited, and the
honest statement is "sand still conveys here because the shallow water table forces runoff; a
field-scale deep-WT sand test is the way to isolate the null."

## 7. Codex adversarial review (2026-07-08): UPHELD WITH CAVEATS — all 7 findings dispositioned

Each verified before disposition (receiving-review discipline); no claim was overturned, three
were narrowed and one (intensity) had its mechanism corrected to a stronger argument.

1. **(major) C1 overstates what the 2× gate proves.** ACCEPTED — §1 headline narrowed to "large
   delivery multiples of storage + the blocked-outlet controls deliver ≪ storage (fo9 0.002×)",
   not blanket conveyance-dominance. The gate discriminates conveying-vs-storage; it is not a
   commercial-strength proof.
2. **(major) C2's competition mechanism isn't proven by the baseline edge.** NARROWED — the
   baseline toe-edge (loam < clay) is a proxy for the CATCHMENT-STREAM magnitude, and the trench
   CQ is directly lower in loam; "less supply to the trench" is the consistent interpretation, not
   an independently-proven mechanism (the delivered water rejoins the same edge, so the edge is not
   a trench-supply meter — §1 reworded).
3. **(major) C3 throughput-cap underdetermined (window confound).** RESOLVED + corrected — the
   equal-window CQ (record §3) shows the burst FRONT-LOADS (more delivery at equal elapsed time),
   so the lower total is not "less time"; it is a genuine capture cap at equal total rain. Clear in
   clay (−5.4 %), marginal in loam (−0.8 %). Wording refined throughout.
4. **(minor) C4 "≈ 2×" hides that > 2× is expected.** ACCEPTED — reworded to "slightly more than
   2×" with the fill-transient reasoning.
5. **(major) loam·long SMG not reproducible from the matrix.** FIXED — `ss_loam_long_smg` (+ the
   `ss_clay_long_smg` invariance-anchor spec) added to `FO_SS_MATRIX`; the clay·long ss20-vs-SMG
   twin (0.030 %, §4) is the committed invariance anchor.
6. **(major) burst books are a real gate FAIL being waived.** ADDRESSED — the delivery CQ comes
   from the SUBSURFACE `vely_plane` via `plane_flux_from_vely`, which never touches the overland
   edge; the 1.7 % miss is a one-dump rain-off trapezoid in the EDGE reconstruction and cannot
   propagate to CQ (structural decoupling, not interpretation). The loam intensity margin (0.019)
   is small but EXACT (deterministic vely integral), and is honestly downgraded to "marginal" in
   §1/§3. A denser-output burst rerun is unnecessary given the decoupling; noted as available.
7. **(minor) mixed ss5/ss20 comparison undisclosed.** CLOSED with evidence — a clay·ref ss20
   spot-run (same tag, overwriting the fo6 ss5 file) gives CQ 2.8378 vs the banked ss5 2.8341 =
   **0.13 %**, directly confirming SUBSTEPS invariance on the reference cell (the battery's
   clay·ref is now the ss20 realization; the FO-toe fo6 findings are unchanged at 0.13 %).
