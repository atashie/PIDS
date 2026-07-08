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

**Conveyance generalizes.** In every soil and every storm the trench delivered many times its own
storage to the outfall — 21× to 51× — so the "delivery dwarfs storage" behavior is not a
clay-or-reference-storm peculiarity; it is the general character of a connected free-draining
trench on this construction. The three registered stress tests all behaved exactly as the physics
predicted, and the effects are modest, because the open toe gives the trench enough conveyance
capacity to stay ahead of the storm:

1. **More permeable soil ⇒ slightly less delivery** (soil competition). Loam soaks up more of the
   storm before it reaches the trench, so the trench receives less supply — loam delivered 2.48 m³
   vs clay's 2.83 (−12 %), and the same ordering shows in the no-trench baselines (the catchment
   stream reaching the toe is smaller in loam). The trench still worked strongly (22× storage).
2. **A cloudburst delivers slightly LESS than a gentle storm of the same total volume** (an
   intensity/throughput cap). The 4×-intensity burst fills the trench almost instantly (within
   ~15 minutes vs ~1.4 hours) and saturates it, so the excess rate sheets straight overland — the
   trench conveys at its rate, and a burst outruns it. But only by ≤ 5 % (clay 2.69 vs 2.83; loam
   2.46 vs 2.48): the free-draining toe gives enough capacity that even a 4× burst is nearly fully
   intercepted.
3. **A storm of twice the volume delivers about twice as much** (delivery persistence). The long
   clay storm delivered 5.87 m³ ≈ 2.07 × the reference — once the vessel fills, it conveys at its
   plateau rate for the whole storm.

## 2. The gate table (evaluator output; STALLED excluded)

```
       cell frames stall  CQ_toe S_drain CQ/Sdr t_fill vS_end  q_edge  booksV2%
   clay_ref     81 False  2.8341  0.1141  24.85  0.060  0.989   3.363    P 0.11
 clay_burst     81 False  2.6850  0.1156  23.23  0.011  1.000   3.421    §3 (drift flat)
  clay_long     81 False  5.8667  0.1141  51.43  0.060  0.989   6.949    P 0.14
   loam_ref     81 False  2.4828  0.1141  21.77  0.150  0.989   2.946    P 0.03
 loam_burst     81 False  2.4641  0.1156  21.32  0.019  1.000   3.008    §3 (drift flat)
  loam_long     81 False  5.5114  0.1141  48.32  0.150  0.989   6.533    P 0.17  [SMG]
   clay_base     81 False    (n/a: no trench)                    3.456    P 0.91
   loam_base     81 False    (n/a: no trench)                    2.983    P 0.61
```
(loam·long ran at the SMG solver rung; ss20 stalled — §4.)

## 3. Registered gates, one by one

- **G-ss-regime (PRIMARY): REACHED in ALL SIX cells** — CQ/S_drain: clay {24.9, 23.2, 51.4},
  loam {21.8, 21.3, 48.3}. The conveyance regime is soil- and storm-general on this construction.
- **G-ss-competition: PASS** — loam·ref CQ 2.483 < clay·ref 2.834; supply proxy (baseline
  toe-edge outflow) loam 2.983 < clay 3.456. Registered ordering confirmed; magnitude −12 %.
- **G-ss-intensity: PASS both soils** — burst < ref at the same depth (clay 2.685 < 2.834; loam
  2.464 < 2.483). Attribution as registered: burst t_fill 0.011–0.019 d and vessel_s_end 1.00 —
  it fills and saturates before the storm ends, so the surplus rate sheets overland. Effect ≤ 5 %.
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
- The intensity cap is ≤ 5 % at 4× rate here; a much larger burst (or a longer/narrower trench)
  would locate where the toe-limited conveyance capacity actually binds.
