# B0′/B1′ pad batteries — BINDING RECORD (2026-07-07)

**What was tested:** Phase B on the validated outlet-pad construction (Arik decision C,
2026-07-06): does the simple storage rule ("the trench's benefit = its own air volume") hold
where it should, and where does it break — across soils, storm intensities, storm durations, and
back-to-back storms? Registration: `docs/plans/2026-07-06-phaseB-pad-reregistration.md`
(Codex-reviewed NOT READY → 10 findings dispositioned pre-run, §6; in-battery deviations §7).
18 evidence runs (15 registered + solver-ladder reruns), evaluated by `bprime_report.py` over
the TDD'd `feature_analysis` functions (85 tests green). **Visual review page (Arik request):**
`validation/sanity/viz/bprime_viz__2026-07-07.html` (gitignored; regenerate with
`parflow/cases/make_bprime_viz.py`) — per-run water-component time series + synchronized
play/scrub animations (top-down ponding & routing; vertical cross-slope slices at mid-hillslope
y = 1.9 m and at the hillslope bottom y = 3.7 m), 12 runs.

## 1. Verdict, in plain language

1. **In clay, the storage rule is solid.** An outlet-blocked ("amputated") trench removes from
   the catchment's exit stream almost exactly its own measured air volume — 3.3 % and 6.5 %
   agreement at two very different gravel permeabilities, and the two rungs agree with each
   other to 0.19 pp of storm rain. The rule is a property of the soil-vessel pair, not of the
   fill material — as the storage picture demands.
2. **In loam, the storage rule BREAKS — honestly and consistently.** The trench still gains its
   full air volume of water, but only ~77 % of that water came off the surface (arrest 0.16 m³
   vs storage 0.21 m³, identical at both rungs, 0.04 pp apart). The permeable loam matrix wicks
   water into the vessel sideways — in permeable soil, "benefit = air volume" over-credits the
   trench by ~25 %. This is the first mapped failure boundary of the storage rule.
3. **A trench with a working outlet is a CONDUIT, not a bucket.** The two-storm test inverted
   the closed-box one-shot rule decisively — but not by the mechanism we registered. The vessel
   never drains between storms (it stays 99 % full through the 0.2-day gap, because the
   saturated soil keeps re-feeding it); delivery simply never stops. Storm 2 delivered 22 % MORE
   than storm 1 (0.911 vs 0.745 m³) because storm 1 paid the fill/onset delay and storm 2's
   supply started instantly on wet ground. The registered ±20 % "equal delivery" gate therefore
   FAILS — in the direction opposite to the one-shot prediction. Reported as registered.
4. **The one-shot rule survives for outlet-blocked trenches.** The amputated twin's vessel
   gained only 1.7 % of its storm-1 fill during storm 2 (0.0035 vs 0.2098 m³) — a bucket that
   fills once. (Observable per the registered fallback; see §4/D4 for the baseline caveat.)
5. **Storm intensity is a throughput boundary, not an intake boundary.** Under a 4×-intensity
   burst, the trench's share of the catchment stream halved (24 % vs 50 %) — yet the vessel was
   full within 20 minutes and delivering at its plateau rate throughout. The trench delivers a
   fixed RATE; a cloudburst simply outruns it. (The registered discriminator made this
   attribution, not post-hoc reasoning.)
6. **Delivery persists as long as the storm does.** Over a 1.2-day storm the open trench
   delivered 3.458 m³ — within 2.1 % of "plateau rate × time after fill", with the fill time
   (0.090 d) landing inside the pre-registered 0.08–0.12 band.
7. **Storms shorter than the fill time deliver nothing** (0.018 m³ vs the 0.15 m³ gate) — the
   rain-capped boundary, as predicted.
8. **On long storms the blocked trench slightly out-performs its air volume** (+13.5 %): the
   full vessel slowly pushes water out through its clay walls (a soakaway trickle, ~0.005 m/d
   over ~5 m² for 1.1 d ≈ the 0.028 m³ excess). The registered "water-table-rise consumption"
   prediction (arrest < air volume) was REFUTED — the matrix saturates from the surface down,
   not from below, on this construction.

## 2. The run table (evaluator output; STALLED = solver-truncated, never accepted)

```
               run frames stall   CQ[m3]   Q_gap  V_max  booksV2 end/drift%   lane%  overfill
         clay_base     81 False      nan   3.708    nan     PASS 0.98/0.002   -0.27 FIRED 1.00
       clay_amp864     81 False   0.0028   3.485  0.210     PASS 0.13/0.007   -0.28
      clay_open864     81 False   1.6543   1.850  0.230     PASS 0.40/0.001   -0.32
  bp0_clay_amp8.64     81 False   0.0027   3.491  0.210     PASS 0.34/0.000   -0.27
     bp0_loam_base     81 False      nan   3.190    nan     PASS 0.59/0.001   -1.57 FIRED 1.00
  bp0_loam_amp86.4     81 False   0.0065   3.027  0.210     PASS 0.31/0.002   -1.29
   bp0_loam_amp864     81 False   0.0064   3.029  0.210     PASS 0.31/0.004   -1.30
      bp1_cap_feat     81 False   0.0181   0.025  0.200     PASS 0.61/0.000   -3.98
      bp1_cap_base     81 False      nan   0.226    nan     FAIL 3.00/0.001   -4.22 FIRED 0.88
     bp1_loam_feat     81 False   1.4611   1.582  0.230     PASS 0.20/0.001   -1.35
    bp1_burst_feat     81 False   0.2576   1.374  0.230     FAIL 3.88/0.006   -0.27
    bp1_burst_base     81 False      nan   1.812    nan     FAIL 3.78/0.008   -0.50 FIRED 1.00
       bp1_wt_open     81 False   3.4578   3.874  0.230     PASS 0.31/0.001   -0.14
        bp1_wt_amp     81 False   0.0040   7.305  0.210     PASS 0.48/0.004   -0.11
       bp1_wt_base     81 False      nan   7.543    nan     PASS 0.09/0.002   -0.12 FIRED 1.00
       bp1_2s_open     91 False   1.6572   1.849  0.230     PASS 0.42/0.001   -0.31
        bp1_2s_amp     91 False   0.0032   3.481  0.210     PASS 0.07/0.012   -0.25
```
(`bp0_loam_amp8.64` = solver-envelope hole, §5; `bp1_2s_base` = §4. Books "FAIL" rows are the
attributed small-denominator / rain-off-frame class, §6 — the leak discriminator is flat on
every run.)

## 3. Registered gates, one by one

- **B0′ clay storage identity: PASS** (ΔQ_gap vs own V_max: +0.2170/0.2101 = 3.3 % @Ks 8.64;
  +0.2234/0.2098 = 6.5 % @864; rung agreement 0.19 pp ≤ 1). **License: formally BLOCKED by the
  overfill tripwire (D1)** — the identity gates pass on the trench's own terms, but the
  registered gate (c) fired; disposition = Arik's call.
- **B0′ loam storage identity: FAIL on both rungs, rung-consistently** (22.7 % @86.4, 23.4 %
  @864; agreement 0.04 pp). Finding R1: soil-borrowed fill. License NOT granted — and the
  finding is the product; a B2 loam storage sweep would need the surface/soil split first.
- **B1′(i) rain-capped: PASS** (CQ 0.0181 ≤ 0.15 m³).
- **B1′(ii) loam competition: PASS** (CQ 1.4611 < clay 1.654; supply proxy Q_gap,base 3.190 <
  clay 3.708).
- **B1′(iii) burst: prediction direction CONFIRMED** (arrest 24.2 % < reference 50.1 %);
  attribution by the registered discriminator: vessel FULL at storm end (S = 1.000, fill time
  0.015 d) ⇒ throughput-capacity-limited, NOT surface-intake-limited.
- **B1′(iv) open persistence: PASS** (CQ 3.4578 vs heuristic 3.385, 2.1 % ≤ 25 %; t_fill 0.090
  in the registered band). **Amputated consumption: registered prediction REFUTED** (ΔQ_gap /
  V_max = 1.135, predicted < 0.95) — wall-soakaway excess instead of WT consumption (§1.8).
- **B1′(v) open regeneration: gate FAIL as registered** (ratio 1.223 vs |ratio−1| ≤ 0.20), with
  the inversion of the one-shot rule CONFIRMED and the registered drain-down mechanism REFUTED
  (vessel S at t = 0.50: 0.987 vs predicted < 0.6). **Amputated one-shot: PASS on the
  vessel-gain observable** (storm-2 gain 1.7 % of storm-1's, ≤ 15 %); the lane-arrest form of
  the gate is baseline-dependent → §4.
- **Overfill audit: FIRED on every reference-storm baseline** (consumed = 1.00 of initial
  drainable air; the rain-capped baseline reached 0.88). This is D1 (real physics, registered
  finding): the pad's SOIL COLUMN saturates mid-storm even though the surface exit keeps the
  run valid — every reference storm is supply-abundant for the soil. Soil competition can only
  express through timing/rates (as loam did), not through spare capacity.

## 4. The two-storm baseline: a hole in the solver envelope + a hole in our audit (fixed)

The bare-clay two-storm baseline could not restart rain on its saturated, ponded state: storm 2
dt-collapsed at SUBSTEPS 20 (75/91 frames) and at SMG (71/91 — storm-2 phase produced ZERO
frames). The zero-frame case exposed an AUDIT HOLE: the recession restarted on the planned
clock, so the run reached t_end and the stalled checks passed — only the books gate (48.8 %)
caught the missing 0.3 d of simulation, and the lane-arrest "PASS" computed against that
baseline was VACUOUS and is RETRACTED. Fixes (committed): the stalled audit now requires every
storm-schedule phase boundary to land on a saved frame (TDD'd); the (v) amputated one-shot gate
carries a registered vessel-gain fallback that needs no baseline (§3). The storm-2 KINSOL
signature is a DESCENDING residual (1.26e-5) at the 200-iteration cap — the documented v1
tol-1e-5 class — so the registered third rung (PF_TOL 1e-5, `_tol1e-5` tag) was launched;
its outcome updates this section either way. Note the pattern: every FEATURE-bearing twin
completed at equal or lower lever settings than its bare baseline — the trench itself
regularizes the problem by relieving the surface-saturation shock.

**Tol-rung outcome: COMPLETES BUT REJECTED BY THE BOOKS GATE.** At PF_TOL 1e-5 the run reaches
all 91 frames and passes the (hardened) stalled audit — but its water balance is degraded: end
closure 9.41 % of rain (0.41 m³, an order beyond the attributed rain-off-trapezoid class), and
its spillway total (3.297 m³) comes out BELOW the amputated twin's (3.481 m³) — physically
backwards, producing negative "arrests". The relaxed tolerance bought completion at the cost of
mass integrity; the registered books gate rejects the run as comparison evidence (the report
enforces this automatically). Cross-check: its LUMPED runoff fraction (0.9499) matches the
single-storm baseline (0.9501) — the identity-based number is fine while the lane metering
degrades, which is exactly why the books gate exists. **Final disposition: the bare-clay
two-storm baseline is OUTSIDE the acceptable envelope at every lever (ss20 stall / SMG stall /
tol mass-degraded); the (v) amputated one-shot verdict rests on the pre-registered VESSEL-GAIN
fallback: storm-2 vessel gain = 1.7 % of storm-1's (gate ≤ 15 %) → PASS.**

## 5. Solver ledger (every stall caught, attributed, escalated or fenced)

| leg | ss5 | ss20 | SMG | tol 1e-5 | class |
|---|---|---|---|---|---|
| bp0_loam_base | STALL | **CLEAN** | — | — | thin-margin loam fill |
| bp0_loam_amp8.64 | STALL | STALL | STALL (plateau 5.0e-5, 12 digits) | not indicated (plateau ≫ 1e-5) | **ENVELOPE HOLE** → mild rung amended to 86.4 (clean at ss20) |
| bp1_wt_base | STALL | **CLEAN** (books 0.09 %) | — | — | long-storm pond onset |
| bp1_2s_base | (pre-armed) | STALL 75/91 | STALL 71/91 (storm-2 zero frames) | completes 91/91 but BOOKS-REJECTED (9.4 % closure, depressed gap flux) | wet-antecedent restart → FENCED (vessel-gain fallback carries (v)) |

Answer-invariance anchors: the loam amp pair 86.4/864 (0.04 pp apart across a 10× Ks step, both
clean); A2's gap-mirror ss20 ≡ ss5 control; the E2 SMG precedent. All stalled npzs set aside as
`STALLED_*` (never analyzed as results).

## 6. Books integrity (the water-balance audit)

Every accepted run closes its books; the four "FAIL" rows are one mechanism, measured: the
closure error appears in a SINGLE frame at rain-off (burst: −0.44 % → +3.83 % in one step) and
is FLAT thereafter (late drift ≤ 0.008 % on all runs — no leak). The jump is the trapezoid
integration of the collapsing surface sheet across the FIRST recession dump (4× coarser than
the storm dump): bound 0.5 × 0.0075 d × 28.8 m³/d = 5.0 % of the burst's rain ≥ the observed
4.3 pp (cap_base: bound 4.4 % ≥ observed 3.8 pp). It is a discretization of the METER, not of
the solve — registered disposition D3 (no gate-code change mid-battery).

## 7. What Phase B now knows (the boundary map the phase was registered to produce)

| boundary | verdict |
|---|---|
| storage rule, clay | HOLDS (3–7 %) |
| storage rule, permeable soil | BREAKS (−25 %, soil-borrowed fill) — R1 |
| supply-limited (storm < fill time) | delivery ≈ 0 (as predicted) |
| intensity | throughput-rate cap, NOT intake (attribution by discriminator) |
| duration | delivery = plateau × (duration − fill), 2 % |
| WT-rise consumption | NOT SEEN in clay at 1.2 d; +13.5 % soakaway excess instead |
| storm sequencing, open outlet | INVERTED: regenerates and then some (+22 % storm 2); conduit-not-bucket |
| storm sequencing, blocked outlet | one-shot confirmed (1.7 % second-fill) |

**Open for Arik:** (a) the D1 license disposition (clay identity gates pass; the tripwire is a
domain property — every reference storm saturates the soil column); (b) whether the loam
surface/soil split (R1) becomes a registered B2 work item; (c) the two-storm ±20 % gate was
mis-aimed — if a re-registered "regeneration ≥" one-sided gate is wanted, it must be declared
BEFORE any further two-storm runs.
