# A0 conveyance spike — BINDING RECORD (2026-07-03 → 2026-07-05)

**Verdict: the conveyance archetype WORKS.** Terrain-following tilted-V + outlet pad + spillway/berm
lane separation + downhill-bank daylight (`PF_PAD_SY=0.10`) reaches the conveyance regime
(**CQ = 7.20× drainable storage** at the 864 reference), with every meter independently closed and
Ks-dependence demonstrated (**CQ(864)/CQ(86.4) = 7.96**). Registration + iteration log:
`docs/plans/2026-07-02-A0-conveyance-outlet-spike.md` (§4 gates, §10 A1 review, §11 iterations).
Runs + npzs: `/root/parflow-runs/trench_v1/` (`*_pad_ps0.1_*`, 81-frame audit). Analysis glue:
`parflow/cases/spike_a0_analyze.py` over the TDD'd `feature_analysis` functions (70 tests green).

## 1. Final gate table (iteration-2 construction: `_pad_ps0.1`, storm 0.60 d except S4b)

| run | Ks fill | frames | books v2 (end / late-drift) | G-lane (signed) | G-meter | CQ_plane [m³] | G-reach (CQ/S_drain) | G-sampling |
|---|---|---|---|---|---|---|---|---|
| S1b feature | 864 | 81/81 | PASS 0.399 % / 0.0008 % | PASS −0.32 % | PASS 0.11 % | **1.654** | **PASS 7.20×** | 0.60 % |
| S2b baseline | — | 81/81 | PASS 0.976 % / 0.0021 % | PASS −0.27 % | n/a | — | n/a | n/a |
| S3b feature | 86.4 | 81/81 | PASS 0.537 % / 0.0006 % | PASS −0.32 % | PASS 0.62 % | 0.208 | 0.90× (conveyance-LIMITED rung — the discriminator, reachability is registered at the 864 reference) | 0.79 % |
| S4b feature, storm 0.30 d | 864 | 81/81 | PASS 0.028 % / 0.0047 % | PASS −0.78 % | PASS 0.26 % | 0.738 | **PASS 3.21×** | 0.89 % |

S_drain measured from θ fields = 0.230 m³ (all runs; B1 rule). G-regime-preview: **7.96 ≥ 3 PASS**.
Solver ledger: PFMG + analytic Jacobian + tol 1e-6 + SUBSTEPS 5 **everywhere, including TFG at
5838× contrast** — no SMG, no dt-collapse in the b-series; runtime ~3–7 min/run (coarse 48×24×16).

## 2. What the spike established (beyond the gates)

- **Metering coherence:** three independent meters agree — ParFlow-native `vely` face flux (primary,
  mode=faces, 0 missing), the two-point TFG reconstruction (within 2–9 %, conservative), and the
  vessel sub-budget (0.11 % at S1b). The Manning lane split is column-exact (kinematic, SX=0 pad).
- **IC under TFG:** t=0 bottom ψ = 0.3187 = 0.35 − z_center exactly, constant along the axis ⇒
  HydroStaticPatch gives the terrain-parallel water table (uniform depth-to-water), as designed.
- **Conveyance physics:** iteration 1 (pad at catchment grade) pinned the vessel head at the
  daylight elevation → axis gradient collapsed to ~0.003, plateau 0.269 m³/d, G-reach 0.69×. The
  downhill-bank daylight (pad_sy 0.10) restores head room: CQ ×10, prediction band (4–8×) hit.
  A berm return-cell (top layers flowing −y under the +1 cm crest) is real, visible in `vely`,
  and negligible once the outlet has head room.
- **The trench delta is now a CONVEYANCE story:** S1b vs S2b — the spillway (catchment-runoff)
  discharge halves (1.85 vs 3.71 m³) while the trench lane delivers 1.68 m³; total runoff frac
  0.903 vs 0.950. Contrast E1's storage-only −12 pp with a 0.23 m³ one-shot: the same trench with
  a working outlet moves **7× its storage per storm** — the PIDS conveyance function, measured.

## 3. Deviations from the original registration (all logged pre-run in doc §11)

1. **Construction iteration (allowed by the §4 clause):** `PF_PAD_SY` 0.02 → 0.10 default for the
   archetype (iteration-2 fix, pre-registered prediction 4–8× hit at 7.2×).
2. **G-books-pad v2:** end-closure ≤ 1.0 % of rain + late-recession drift ≤ 0.1 % (leak
   discriminator). Attribution: the closure error is a ONE-TIME frozen jump (+0.47–0.60 pp) inside
   the first frames after rain-off (trapezoid over the decay kink), identical mechanism in all
   runs; late drift ≤ 0.005 % everywhere. The original blunt 0.5 % remains reported.
3. **G-lane one-sided:** monitor deficits (−0.3 to −0.8 %) are pad-clay infiltration (baseline
   shows the same), benign; only a surplus indicates contamination. All runs pass.
4. **Analysis-glue bug caught by the books gate (never a claim):** the exit-row Manning slope must
   be the PAD grade — feeding the catchment slope undercounts by √(pad_sy/sy) (was a clean √5).
5. Iteration-1 silent rec stall (41-frame npzs, kept for the record): a state-dependent PFMG
   pocket at pad_sy 0.02; absent in the entire b-series; the `stalled` audit now catches t_end
   truncation (TDD'd).

## 4. A2 go (re-registered in doc §5; runs after this record commits)

Construction = `_pad_ps0.1 sb1 sd0.6` at 48×24×16, 81-frame audit, books v2. Reuses S1b/S2b/S3b/S4b
as the base/864/86.4/duration legs; 7 new runs: Ks {8.64, 8640} + G-BC family at 864
{pad_len 1.2, berm_sy 0.10, pad_sy 0.06, gap right} + **setback 3 = the outlet-necessity NEGATIVE
CONTROL** (corrected registration, doc §11: sb3 ends the trench at the berm/pad boundary — no pad
daylight — expectation CQ ≤ 0.1× S_drain and the delta reverts toward E1 storage-only; the
reconstruction cross-check uses k_b = matrix there). G-BC in absolute m³ + catchment-rain (3.42 m³)
normalization.
