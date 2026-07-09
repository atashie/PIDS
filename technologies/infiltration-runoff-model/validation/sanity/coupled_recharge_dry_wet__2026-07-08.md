# Coupled capture-and-recharge (channel → drywell), dry vs wet soil — BINDING RECORD (2026-07-08)

**What was tested:** Arik's next-phase question — a conveyance channel that routes intercepted
runoff into a VERTICAL infiltration drywell, recharging the soil, under DRY (ψ = wilting, −150 m)
vs WET (ψ = field capacity, −3.3 m) antecedent conditions. Registration:
`docs/plans/2026-07-08-coupled-recharge-dry-wet-phase.md`. Construction: the tilted-V hillslope
DEEPENED to **H = 3 m** (Arik caveat, so the drywell has depth and the profile is not
box-limited; grid 48×20×48, DZ 0.0625), a 0.30 m channel along the valley line whose toe connects
to a 2.7 m vertical high-K drywell, closed subsurface (recharge or overflow only), uniform-ψ IC.
**Metric R** = soil-moisture gain θ-integrated over the soil EXCLUDING the channel + drywell fill;
**overflow** = surface pond + overland edge (the "soil can't accept it" signal). 12 runs (8
coupled + 4 free-outlet-channel controls); clay·dry·long needed the SMG solver rung.
**Visual review page:** `validation/sanity/viz/rc_viz__2026-07-08.html` (gitignored; regenerate
with `parflow/cases/make_rc_viz.py`) — per-run recharge/overflow time series + play/scrub
longitudinal (channel→drywell→plume) and cross (lateral spread) sections.

## 1. Verdict, in plain language

1. **Routing to a drywell keeps far more water on the land than a free outlet drains off-site —
   in every case.** The coupled system recharged 2.25–6.51 m³ into the soil; the free-outlet
   control (same channel, no drywell) let 0.95–2.09 m³ leave overland. The drywell is the whole
   point, and it works: **G-capture-vs-drain PASS in all four soil×wetness cases** (coupled
   recharge beats the control's off-site loss by 1.1–3.6×).
2. **The dry/wet contrast is REAL but soil-dependent — clearest in clay, weak in loam.** Dry soil
   recharges more than wet in every comparison (G-recharge-dry-wet PASS), but the size depends on
   how much spare capacity the soil has: in tight CLAY the antecedent wetness matters (clay·ref
   dry 2.77 vs wet 2.25, +23 %; and the wet clay BACKS UP hard on the long storm — overflow 3.45
   m³); in permeable LOAM a 3 m column has so much air even at field capacity that dry ≈ wet
   (loam·ref 3.43 vs 3.39, < 2 %). So the moisture-contingency Arik hypothesized is a CLAY
   phenomenon here; loam has capacity to spare either way.
3. **Wet soil backs up; dry soil soaks it in.** G-backup PASS both soils: the wet cases overflow
   more than the dry (clay 1.32 vs 0.80; loam 0.17 vs 0.13) — most dramatically clay·wet·long,
   where the 7.2 m³ storm exceeds the wet clay's capacity and 3.45 m³ backs up to the surface.
4. **Clay accepts less recharge than loam** (dry·ref R 2.77 vs 3.43) — the tight matrix resists
   the exchange even when dry, as the feature physics predicts (clay ≈ near-impermeable to the
   drywell's push). Not a null (clay still recharged 2.8 m³), but a real soil-dependence.

## 2. The gate table (evaluator output; STALLED excluded)

```
         cell frames stall recharge overflow  q_edge pond_end  booksV2%
 clay_dry_ref     41 False   2.7702   0.8047   0.805   0.0000    P 0.54
clay_dry_long     41 False   4.6180   2.5446   2.545   0.0000    P 0.15  [SMG]
 clay_wet_ref     41 False   2.2541   1.3214   1.321   0.0000    P 0.68
clay_wet_long     41 False   3.7057   3.4458   3.446   0.0000    P 0.15
 loam_dry_ref     41 False   3.4282   0.1310   0.131   0.0000    P 0.02
loam_dry_long     41 False   6.5057   0.6468   0.647   0.0000    P 0.01
 loam_wet_ref     41 False   3.3921   0.1686   0.169   0.0000    P 0.13
loam_wet_long     41 False   6.2267   0.9270   0.927   0.0000    P 0.06
 clay_dry_ctl     81 False   1.8730   1.6940   1.694   0.0000    P 0.09  (free-outlet control)
 clay_wet_ctl     81 False   1.4765   2.0879   2.088   0.0000    P 0.03
 loam_dry_ctl     81 False   2.6410   0.9480   0.948   0.0000    P 0.49
 loam_wet_ctl     81 False   2.4740   1.1109   1.111   0.0000    P 0.38
```
(overflow = pond + overland edge; the controls are the same channel with a free-drainage outlet
instead of a drywell — they DRAIN off-site instead of recharging.)

## 3. Registered gates

- **G-recharge-dry-wet (PRIMARY): PASS in all 4 comparisons** — R_dry > R_wet: clay·ref +23 %
  (2.77 vs 2.25), clay·long +25 % (4.62 vs 3.71), loam·ref +1 %, loam·long +5 %. The contrast is
  soil-dependent (§1.2): clear in clay (±23–25 %), weak in loam (±1–5 %). **Holds as a FRACTION
  of rain too** (not just more total water): dry vs wet fraction captured = clay·ref 0.77 vs 0.63,
  clay·long 0.64 vs 0.52, loam·ref 0.95 vs 0.94, loam·long 0.90 vs 0.87. Note loam captures
  90–95 % of rain either way (capacity-rich → moisture barely binds) while clay captures 52–77 %
  (a bigger dry/wet gap) — the same clay-vs-loam contingency, seen as a fraction.
- **G-backup: PASS both soils** — wet overflow > dry (clay 1.32 > 0.80; loam 0.17 > 0.13).
- **G-capture-vs-drain: PASS all 4** — coupled recharge > control off-site loss (clay·dry
  2.77 > 1.69; clay·wet 2.25 > 2.09; loam·dry 3.43 > 0.95; loam·wet 3.39 > 1.11). **Cleaner
  same-metric attribution** (the coupled and control runs differ in two ways — drywell vs free
  outlet AND closed vs open subsurface — so compare the drywell benefit on the IDENTICAL recharge
  metric R, both stored in soil): coupled R > control R by **+30–53 %** (clay·dry 2.77 vs 1.87;
  clay·wet 2.25 vs 1.48; loam·dry 3.43 vs 2.64; loam·wet 3.39 vs 2.47). The drywell keeps
  30–53 % more water in the ground than the same channel with a free outlet — the headline holds
  on the like-for-like metric, not only vs off-site loss.
- **G-soil: clay accepts less than loam** (dry·ref 2.77 < 3.43) — the tight-matrix finding.
- **Books:** all completing runs ≤ 0.68 % end (subsurface closed → the identity is tight); the
  deep 3 m profile did NOT box-limit at these storms (the point of the caveat), except wet clay
  on the long storm where the overflow (3.45 m³) IS the capacity-exceeded finding, not an audit
  failure.

## 4. Solver ledger

| cell | ss20 | SMG |
|---|---|---|
| all except clay·dry·long | CLEAN (41 or 81 frames) | — |
| clay·dry·long (wilting −150 m + 1.2 d storm = stiffest) | STALL 25/41 (books 77 %) | CLEAN 41/41 (books 0.15 %) |

The dry (ψ −150 m) high-suction IC into a high-K vertical shaft is the stiff class; only the
LONG clay storm exceeded ss20. **SMG rung: CLEAN** (R 4.618, overflow 2.545) — the residual ground
down slowly (SMG grinds a descending residual to tol on this stiffest cell) but converged; the
number is banked. One cell needed the second rung; all others clean at ss20.

## 5. Fencing

One geometry, one grid (48×20×48), one drywell (0.25 m × 1 row, full 2.7 m depth), one channel,
two soils, two wetness states (the standard wilting / field-capacity ψ), two storms. The
moisture-contingency finding is DEMONSTRATED for clay and shown WEAK for loam in a 3 m column —
NOT extrapolated to other depths, drywell sizes, or a wetter "wet" (field capacity is only
Se ≈ 0.27 for loam / 0.65 for clay; a near-saturated antecedent would sharpen the contrast).

## 6. Open items

- clay·dry·long SMG number (this record's one pending line).
- A wetter "wet" antecedent (near saturation) or a bigger storm would sharpen the loam contrast —
  loam has too much 3 m capacity at field capacity for wetness to bind.
- Drywell sizing / multiple drywells (this is one 0.25 m shaft) — a capacity-scaling follow-up.
