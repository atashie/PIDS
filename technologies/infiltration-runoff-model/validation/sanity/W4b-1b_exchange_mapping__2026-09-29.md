# W4b-1b — exchange mapping and storage contract (diagnostic package) — RECORD (2026-09-29)

**Pre-registration:** `docs/plans/2026-09-29-W4b-1b-exchange-mapping-prereg.md` (FINAL, committed `44696e4` before
any run; §6 deviation 1 logged at E1 before any coupled run). **Code:** M6–M8 `26f6b96`, driver `df6798e`, the
top cell's surface terms `50c3a1b`. **Runs:** this Mac, native ParFlow v3.15.0, serial per run; the convergence set
in `~/parflow-runs/w4b1b/<rung>_<level>[_ctl]/` with `W4b1b.json`; the resolved fo6 in `~/parflow-runs/fo6_long20/`
(the ss5 attempt in `fo6_long/`, recession stalled). **Status:** LANDED 2026-09-29 (13 coupled pairs, the resolved fo6, the E-gates; V3's sub-model-cap pair last);
every number is read from the archived files of the run named. **Codex review 2026-09-29
(`W4b-1b_critical_review__2026-09-29.md`) integrated in §8: eight findings, all reproduced and accepted; the
package's verdict (mapping gate PASS on the flat host, convergence FAIL) stands, and §4's mechanism, §5's unlined
row, §6's partition, matrix supply and lip, and §7's recommendations are corrected in place with dated markers.
Arik's call on the way forward (§8's order).**

## 1. The mapping as built (prereg §2.1 with §6 deviation 1)

`Coupler(mapping="layers")`; the recorded W4b-1 runs keep `"band"`. Per segment and host band layer k (centre depth
c_k, thickness t_k, top/bottom faces): the fill's free surface at depth z_f = D − d; the WET contact covers the layers
with fill pressure p_k ≥ h_ae,f = −0.069 m (the submerged part plus the fill's own capillary fringe, deviation 1)
with thickness weights s_k measured from z_f + h_ae,f; the DRY contact the layers above, weights u_k = t_k − s_k;
each part is read at its own midpoint with the hydrostatic offset from the layer centre on both sides. Wet contact:
`head` Σ s_k p_k / Σ s_k against the host ring's Σ s_k ψ_k / Σ s_k, area (2 (d − h_ae,f) + w) L capped at the wall;
dry contact: `seepage` at h_ae,f against Σ u_k ψ_k / Σ u_k, area the rest. The accepted exchange enters the kernel
columns' layers with the same weights (a per-layer `EvapTransFile` field). Everything else as W4b-1 (the chain,
N 96, R_out 0.5, the ring, the exchange correction, the rim/spill/return rules, the pond-only drain, the 5 % chunk
margin). The sub-models' step cap is a coupler option (`submodel_dt_frac`, 1/64 registered).

## 2. Gates E1–E4 (no ParFlow; `network/tests/test_w4b_extensions.py`, all passing; the W4b-1 mapping's
equilibrium test stays xfail-strict as the documented defect)

| Gate | Case (a flat hydrostatic host, the W4b chain) | Layer mapping | W4b-1 "band" mapping | Criterion |
|---|---|---|---|---|
| E1 | pad loam, full, water table at the surface | Ew 0, Ed 0 | Ew −0.175, Ed 0 m³/d | ≤ 1e-3 → PASS |
| E1 | pad loam, half full, table at the fill's level | Ew −3e-14, Ed 0 | +0.779 / −0.519 | PASS |
| E1 | pad loam, quarter full, table at its level | 0 / 0 | +2.187 / 0 | PASS |
| E1 | FO loam (D 0.3), half full, table at its level | 0 / 0 | +0.111 / −0.236 | PASS |
| E1 | FO clay, half full, table at its level | 0 / 0 | +0.066 / −0.090 | PASS |
| E2 | pad loam, half full, table 5 cm BELOW the fill's level (20 chunks) | Ew **+0.3127** (loss), Ed 0 | — | loss; within ×2 of 2πK Δψ/ln(R/r_eq) L wet = 0.271 → PASS (×1.15) |
| E2 | the same, table 5 cm ABOVE | Ew **−0.3127** (gain), Ed 0 | — | gain → PASS (exactly antisymmetric) |
| E3 | pad loam, full, table 5 cm below the surface, boundaries held 200 chunks | steady Ew **0.46692** vs analytic 0.46692 (**−0.00 %**); steady from chunk 20 | — | within 5 % → PASS |
| E4 | placement: Σ layers = the contact's rate to 1e-12; nothing above the wet contact's top, nothing below the dry contact's bottom | PASS | — | PASS |

E1 is read after 60 chunks of fixed boundaries: the test fills the trench instantly while the sub-models start from
the whole band's mean (a coupled run starts empty, where the two coincide); the dry contact's relaxation from that
state decays to exactly zero by chunk 39 (loam) / 29 (clay); the wet contact is zero from the first chunk. The
"band" mapping's numbers are the E-gate diagnostic of the W4b-1 review, extended: at quarter full it moves 2.2 m³/d
out of a fill sitting in a hydrostatic host — ten times the vessel per day.

## 3. C1 — chunk convergence under the layer mapping (V2, V2b, V3; levels 1, ½, ¼; the sub-model cap 1/128)

All 13 pairs archived (`~/parflow-runs/w4b1b/`; every summary rebuilt from the archives by `w4b_ladder.py --gates
W4b1b_summary`, `W4b1b_<rung>.json`); every construction diagnostic holds on every run (books ≤ 5e-4 of rain, 0
rejections, 0 trips, literal pond ≤ 0.018 m and halving with the chunk, interface gaps ≤ 1e-9, controls on identical
schedules). Chunks: level 1 = 255–265 (storm chunks 2.9–5 min), ½ = 504–528, ¼ = 1005–1048; wall 44–168 s per
coupled run, 30–60 s per control.

**C1 per quantity** (L1 → L2 → L4; d1 = |L2 − L1|, d2 = |L4 − L2|; criterion d2 ≤ 0.6 d1; the sub-model cap 1/128
must move the quantity by less than d1):

| Rung | quantity | L1 | L2 | L4 | d2/d1 | first-order? | cap 1/128 moves |
|---|---|---|---|---|---|---|---|
| V2 clay | network storage at rain-off [m³] | 0.2069 | 0.2088 | 0.2085 | 0.14 | yes | 5e-5 ✓ |
| | network storage at 0.9 d | 0.1868 | 0.1960 | 0.1937 | 0.25 | yes | 2.6e-3 ✓ |
| | cumulative submerged-wall exchange | +0.0993 | +0.0955 | +0.0839 | **3.06** | **no** | 1.6e-3 ✓ |
| | cumulative dry-wall exchange | −0.0003 | 0 | 0 | 0 | yes | 8e-5 ✓ |
| | pending capture at 0.9 d | 0.0093 | 0 | 0.0009 | 0.10 | yes | 5e-4 ✓ |
| | edge runoff at 0.9 d | 3.9204 | 3.9153 | 3.9100 | 1.02 | no (5 L on 3.9 m³) | 3e-4 ✓ |
| V2b loam | storage at rain-off | 0.2074 | 0.2076 | 0.2081 | 2.35 | no (0.4 L, 0.5 L) | 1e-5 ✓ |
| | storage at 0.9 d | 0.1831 | 0.1858 | 0.1972 | **4.17** | **no** | 8e-4 ✓ |
| | submerged-wall exchange | +0.1869 | +0.1839 | +0.1547 | **9.87** | **no** | 8e-4 ✓ |
| | dry-wall exchange | −0.0013 | 0 | 0 | 0 | yes | 3e-5 ✓ |
| | pending | 0 | 0.0034 | 0.0008 | 0.78 | no (schedule phase) | 0 ✓ |
| | edge runoff | 3.3682 | 3.3616 | 3.3540 | 1.17 | no (7 L on 3.4 m³) | 3e-4 ✓ |
| V3 fo6 clay | storage at rain-off | 0.0694 | 0.0661 | 0.0682 | 0.64 | no (**3.3 L, 2.1 L** = 2.9 / 1.9 pp of capacity, non-monotone) [corrected 2026-09-29: the first version wrote "3 mL, 2 mL"] | 8.0e-06 ✓ |
| | storage at 0.9 d | 0.00148 | 0.00148 | 0.00147 | 1.38 | no (6.1 mL, 8.4 mL) [corrected: not µL] | 1.0e-06 ✓ |
| | submerged-wall exchange | −0.0915 | −0.0911 | −0.0908 | 0.65 | no (467 mL, 303 mL) [corrected] | 7.6e-05 ✓ |
| | dry-wall exchange | −0.00995 | −0.00991 | −0.00991 | 0.10 | yes | 2.3e-05 ✓ |
| | pending | 0 | 0 | 0 | — | yes | 0 ✓ |
| | edge runoff | 0.57267 | 0.57270 | 0.57265 | 1.74 | no (31 mL, 54 mL) [corrected] | 4.9e-05 ✓ |
| | delivery CQ (informative) | 2.8678 | 2.8679 | 2.8676 | — | 0.01 % (cap 1/128: 2.8678) | |
| | CQ at rain-off / recession delivery (informative) [added 2026-09-29] | 2.7547 / 0.1131 | 2.7659 / 0.1020 | 2.7716 / 0.0960 | — | the recession delivery moves 15 % L1 → L4: the final CQ's stability is a storm/recession redistribution, not convergence of the phases | |

**Verdict C1: FAIL as registered on all three rungs** [corrected 2026-09-29, §8 finding 4]. On the pads the
submerged-wall exchange does not converge (d2/d1 = 3.1 clay, 9.9 loam) and neither does loam's end storage (4.2);
clay's end storage passes its ratio (0.25) and is non-monotone. On V3 the rain-off storage moves by 3.3 L then
2.1 L — 2.9 and 1.9 pp of the 0.114 m³ capacity, non-monotone — and the recession delivery by 15 % from level 1 to
¼ while the final delivery holds to 0.01 % (a storm/recession redistribution, not convergence): the first version
of this paragraph called these "µL–mL" and "schedule noise" — a factor-1000 unit error, withdrawn; V3's C1 miss is
real. The sub-model's own step cap moves the pad quantities by ≤ 2.6 L (clay end storage) and V3's by ≤ 8 mL, all
less than the level-1 → ½ differences, so the non-convergence is the host–network coupling, not the sub-model's
integration. The recession leak through the submerged wall DECREASES with refinement (ratios 0.80, 0.64 in clay;
0.80, 0.42 in loam — not "halves"), the storm leak grows slightly (V2 +0.041 → +0.049 → +0.054; V2b +0.107 →
+0.120 → +0.128), and the end storage rises (V2 0.889 → 0.933 → 0.922; V2b 0.872 → 0.885 → 0.939 of V_max). The
driver's `evaluate_c1` applied an unregistered 1e-4 relative floor and left the sub-model-cap check out of `pass_`
(both fixed 2026-09-29; the table above is the rule as registered). Per the prereg a C1 miss is a construction
finding and stops the package before its rungs are re-registered as validation (§7).

## 4. C2 — what survives of W4b-1's leaks (informative; all levels, against W4b-1's "band" primaries and the references)

| | W4b-1 band | L1 | L2 | L4 | reference |
|---|---|---|---|---|---|
| **V2 arrest at 0.9 d** [m³] (band [0.189, 0.231]) | 0.1870 (miss) | **0.1897** | **0.1951** | **0.1983** | 0.2188 / 0.2060 |
| V2 arrest at rain-off | 0.2186 | 0.2164 | 0.2143 | 0.2124 | 0.2222 / 0.2087 |
| V2 fill peak / end | 0.980 / 0.854 | 0.985 / 0.889 | 0.994 / 0.933 | 0.993 / 0.922 | 1.00 / 0.98 |
| V2 wall: storm / recession (submerged), dry | +0.033 / +0.083, −0.049 | +0.041 / +0.059, −0.0003 | +0.049 / +0.047, 0 | +0.054 / +0.030, 0 | (the clay leg ≈ +0.01 net over the run) |
| **V2b arrest at 0.9 d** (band [0.157, 0.167]) | 0.1873 (miss high) | 0.1902 | 0.1985 | 0.2037 | 0.1594 / 0.1585 |
| V2b arrest at rain-off | 0.2220 | 0.2205 | 0.2187 | 0.2168 | 0.1679 / 0.1676 |
| V2b fill peak / end | 0.980 / 0.888 | 0.988 / 0.872 | 0.989 / 0.885 | 0.991 / 0.939 | 1.00 / 0.98 |
| V2b wall: storm / recession (submerged), dry | +0.104 / +0.100, −0.083 | +0.107 / +0.080, −0.001 | +0.120 / +0.064, 0 | +0.128 / +0.027, 0 | net −0.042 over the storm (a gain) |
| **V3 CQ** (band [2.27, 3.40]) | 2.8617 | 2.8678 | 2.8679 | 2.8676 | 2.838 |
| V3 CQ at rain-off | 2.7545 | 2.7547 | 2.7659 | 2.7716 | 2.783 |
| V3 fill peak / end | 0.645 / 0.006 | 0.608 / 0.013 | 0.580 / 0.013 | 0.598 / 0.013 | 1.00 / 0.74 |
| V3 wall: storm / recession (submerged), dry | (band) −0.032 total, −0.078 | −0.068 / −0.023, −0.010 | −0.068 / −0.023, −0.010 | −0.068 / −0.023, −0.010 | — |

What the equilibrium-preserving mapping changed and did not:

- **V2 (clay) enters its registered band at every chunk level** (0.190–0.198 m³ against [0.189, 0.231]); the
  recession leak is smaller than W4b-1's and falls with the chunk; the dry-wall leg, which W4b-1's fixed band read as
  −0.049, is now nil (the fixed band mixed layers above the fill's level into the "dry" contact's far field).
- **V2b (loam) does not**: the storm-phase leak of the submerged wall (+0.107 … +0.128 m³) is as large as W4b-1's
  and its sign is still opposite to the reference's (the resolved fill GAINS 0.042 from the loam over the storm); the
  dry-wall gain of W4b-1 (−0.083) is gone. The arrest at rain-off is 1.03–1.05 S_drain against the reference's 0.80.
- **V3's delivery is unchanged (+0.2 %)**, converged to 0.01 %; its vessel still drains to 1.3 % at the end — the
  outfall's lip (§6), untouched by this package as registered.

**Why V2b still leaks, from the archived contact series** (`seg_head`, `seg_psi_far`, `seg_wet_frac`, `seg_wet`)
[rewritten 2026-09-29, §8 findings 1 and 5; the first version explained the storm leak by a 6–10 mm late-storm
offset, which is real but carries a minority of it]:

- **Most of the loam leak is a filling-phase loss into a ring that is still unsaturated at the fill's depths.** At
  0.10 d the fill's head stands **0.197 m (L1) / 0.212 m (L4) above the wet contact's far field** (head +0.074 m
  against far −0.123 m; the fill 56–61 % wetted), the wet-wall rate is 0.76–0.88 m³/d, and by 0.15 d the cumulative
  wet loss is already **0.0765 of the storm's 0.1072 m³ (71 %) at L1, 0.0832 of 0.1278 (65 %) at L4**. The box
  saturates from the top down (the B′ record) while the captured surface water fills the vessel from the bottom
  up, so the vessel's submerged bottom leaks into soil that the ring, 0.5 m away, still reports as dry at those
  depths. After the fill is full (0.147–0.155 d) the offset settles at +5.9 mm (L1) / +9.5 mm (L4) on average but
  ranges −6 … +20 mm across segments; E2's steady conductance is not an exact calibration of these changing-area
  transient contacts.
- **The dry contact never opens: 0.000 m³ of soil → fill gain over the storm at both levels.** The dry contact's far
  field was not archived (§8, deviation 4-ii), but the mechanism is in the construction: the radial sub-model wets
  only from its far boundary inward (loam at ψ ≈ −0.1: D ≈ K/C ≈ 0.1 m²/d, ≈ 0.6 d to cross 0.25 m), and its
  seepage face opens only when ITS wall cell reaches h_ae,f; by then the fill is full and the dry contact's area is
  zero. The resolved soil beside the fill wets from ABOVE, by rain, and feeds the filling fill at once — the
  reference's net storm GAIN of 0.042 m³. The 1-D radial sub-model has no vertical (rain-fed) input; in a
  saturation-excess storm that is the leg it misses.
- **A mapping defect adds a constant bias in the same direction (§8 finding 1):** the E-gates flattened the terrain;
  under the terrain-following grid the ring columns 4 and 8 stand 0.019 and 0.031 m above the axis column, and the
  mapping compares local-depth layers, so a common water-table elevation reads as a ring 0.025 m drier than the fill
  — +0.156 m³/d on the half-full loam chain at equilibrium (reproduced; now an xfail-strict test). It is larger than
  the late-storm offset and of the same sign as the leak. "Not a mapping error" (the first version) is withdrawn.
- The resolved-pressure comparison the first version drew from F1 is the shallow clay FO trench, not the deep
  loam blocked pad, and its raw pressures at different terrain elevations need the same elevation transfer: it is
  suggestive of the level-follows-the-field picture, not a matched causal comparison. The pit → fill → soil →
  surface circulation remains a hypothesis: the archive does not trace the injected water back to capture, most
  of the storm loss occurs during wetting, and the late-storm loss GROWING with refinement while the recession loss
  shrinks argues against one "lag circulation" account.

## 5. C3 — the sump columns' face-flux balance (level 1, lined and unlined; from `PrintVelocities`, trapezoids over
chunk ends; the column below the liner is fully measured — prereg §6 deviation 3)

| Run | column residual / gross (max over 19 columns) | liner face, cumulative [m³] | column: kernel source | column: lateral faces (net out) | column: storage change | top cell: overland intake inferred [m³] |
|---|---|---|---|---|---|---|
| V2 L1 (lined) | 0.216 | **0.0000** | +0.0282 | −0.0262 | +0.002 | 2.646 |
| V2 L1 unlined | 0.151 | **+0.0125 net UPWARD** into the top cell over the run: storm net −0.0063 (down; gross down 0.0104, up 0.0041), recession net +0.0187 (up) [corrected 2026-09-29, §8 finding 3] | +0.0265 | −0.0073 | +0.0118 [corrected; the first version's 0.032 was mis-read] | 2.618 |
| V2b L1 (lined) | 0.121 | 0.0000 | +0.0533 | −0.0144 | +0.039 | 2.327 |
| V3 L1 (lined) | **0.005** | 0.0000 | −0.0338 (the wall's gain, taken from the columns) | +0.0445 (in) | +0.011 | 2.487 |
| V3 L4 | 0.002 | 0.0000 | −0.0336 | +0.0442 | — | 2.486 |
| V2 L4 / V2b L4 | 0.465 / 0.297 | 0 / 0 | +0.0235 / +0.0438 | −0.0342 / −0.0226 | — | 2.624 / 2.300 |

**Drain provenance (Codex, three reviews):** with the liner, the face below the sump top cell carries **3e-8 m³
net, 1.7e-7 gross** on V2 L1 (the first version's "0.000" is "negligible", not an exact zero) — the drain is surface
water: 2.3–2.6 m³ of overland intake from the flanks plus the cells' own 0.285 m³ of rain, against sinks of 2.77
(V3) … 2.9 m³. **Without the liner** the same face carries **0.0104 m³ gross DOWNWARD during the storm (net −0.0063,
5 % of S_drain) and 0.019 m³ UPWARD in the recession (net +0.0187), i.e. +0.0125 net upward over the run**
[corrected 2026-09-29: the first version read the summary's positive-into-the-top-cell sign as downward infiltration
and reported "6 % direct infiltration"]. The storm-phase downward crossing is still far below W4b-1's 0.05–0.09 m³
fear (the box's saturation-excess regime, not the column's conductivity, limits it), but it is a trapezoid estimate on
the failed pad balance, and a downward crossing of an internal face does not by itself tag the water as new rain
rather than previously exchanged water. The arrest moves +0.006 m³. **The C3 criterion (column residual ≤ 5 % of gross): PASS on V3 (0.5 % → 0.2 %), FAIL on the pad
columns (12–47 %).** [Qualified 2026-09-29, §8 finding 8.] The aggregate lower-column residuals reach 0.022 m³
(clay L4) and 0.020 m³ (loam L4), comparable with the columns' kernel-source totals (0.024, 0.044), and almost all
of it develops in the recession; a right-endpoint quadrature leaves it (0.023, 0.021). Endpoint sampling of face
rates that are not smooth in time is the plausible cause, but a residual that grows with refinement does not
prove it, and a recording, restart, tolerance or time-integration effect is not excluded. The first version's
proposal to drop the pad balance is withdrawn: the recirculation the leak hypothesis relies on is precisely what
this balance would measure. Kept as a diagnostic; the fix (interval face accounting, or a short recession
diagnostic with dense output to separate quadrature error from solve/coupling error) is registered in §8.

## 6. F1 — the resolved fo6 through a 1.5 d recession (the deck, natively, `PF_REC_DUR=1.5`; ss20)

The ss5 attempt (`~/parflow-runs/fo6_long/`): storm complete (180 solves), recession stalled at 0.0024 d on three
consecutive code-8 failures — the decks' first lever, as B0b found for every 0.25 m storm; set aside. The ss20 run
(`~/parflow-runs/fo6_long20/`, the banked fo6 realization's own lever): both phases complete (178 + 166 solves,
longest failed run 2, final returns 2), 81 frames to 2.1 d, 5 min. Summary
`trench_clay_feat_w0.3_td0.3_fo_toe0.35_sd0.6_rd1.5_g48x20x16.npz` (per-frame pressure and θ).

**Reproduction of the banked fo6 (prereg §2.3):** S_drain 0.11407 = the banked 0.11407; the vessel series
(θ-rise / S_drain) equals the banked at every checkpoint — 1.000/1.000 at 0.1, 0.3, 0.6 d; 0.763/0.756 at 0.65;
0.743/0.743 at 0.75; 0.740/0.740 at 0.9 (≤ 0.7 pp: PASS on the 2 % vessel criterion). CQ: 2.8066 at 0.6 d against
the banked series' 2.7830 (+0.85 %) and 2.9225 at 0.9 d against 2.8374 (**+3.0 %: FAIL on the 0.5 % CQ
criterion**). The 0.9 d miss is the meter's sampling: `cq` is the trapezoid of `vely` over the saved frames, and
this run's recession frames are 0.0375 d apart (40 over 1.5 d) against the banked 0.0075 d (40 over 0.3 d), so
the drain-down's 7.5 → 0.5 m³/d fall between 0.6 and 0.65 d is integrated on one coarse interval (the references'
own `gate_sampling` tolerance is 3 %); the +0.85 % at 0.6 d, on the same frame cadence as the banked storm, is a
realization difference at the fill's 5,838× contrast (the FO record's ss5/ss20 pair differed by 0.13 % at 0.9 d).
The field observables below do not depend on the CQ meter; the vessel observable — the one V3's plateau target is
made of — reproduces.

**The fill through the recession** (rise / S_drain, split by the sign of the cell pressure; 400 fill cells, the toe
row's 20 separately):

| t [d] | rise / S_drain | in cells at ψ ≥ 0 (count) | in cells at ψ < 0 | mean ψ [m] (min, max) | mean S | toe row's fill (its ψ ≥ 0 share) | CQ [m³] |
|---|---|---|---|---|---|---|---|
| 0.600 (rain-off) | 1.000 | 0.797 (316) | 0.203 | +0.103 (−0.074, +0.270) | 0.989 | 0.051 (1.00) | 2.807 |
| 0.637 | 0.770 | 0.461 (184) | 0.309 | −0.013 (−0.173, +0.251) | 0.793 | 0.051 (0.90) | 2.907 |
| 0.750 | 0.743 | 0.430 (172) | 0.313 | −0.022 | 0.771 | 0.051 (0.90) | 2.919 |
| 0.900 | 0.740 | 0.425 (170) | 0.315 | −0.023 (−0.193, +0.250) | 0.768 | 0.051 (0.90) | 2.923 |
| 1.200 | 0.739 | 0.425 (170) | 0.314 | −0.023 | 0.767 | 0.051 (0.90) | 2.925 |
| 1.500 | 0.739 | 0.425 (170) | 0.313 | −0.024 | 0.767 | 0.051 (0.90) | 2.926 |
| 2.100 | 0.739 | 0.425 (170) | 0.313 | −0.024 (−0.194, +0.250) | 0.767 | 0.051 (0.90) | 2.927 |

Budget per interval (ΔW_fill, toe delivery, and their sum = the net supply into the fill from its walls and top):
[0.60, 0.65] −0.026 / +0.101 / +0.074; [0.65, 0.9] −0.003 / +0.015 / +0.012; [0.9, 1.2] −0.0002 / +0.003 / +0.003;
[1.2, 1.5] 0 / +0.0008 / +0.0008; [1.5, 2.1] 0 / +0.0006 / +0.0006 m³. **From 0.9 d the fill is almost stationary**
[corrected 2026-09-29, §8 finding 7: the first version said "frozen" and "no matrix supply"]: the retained storage
falls from 0.7405 to 0.7385 of capacity (0.22 L) between 0.9 and 2.1 d, the same 170 cells stay at positive
pressure, and the raw face velocities show a **continuing, decaying matrix supply** into the upstream fill —
side + bottom inflow 0.0155 m³/d at 0.9 d (0.0090 + 0.0065) and 0.0006 m³/d at 2.1 d — matched by an equal outflow
through the 18 → 19 face at the fill depths (0.0166, then 0.00066 m³/d). The matrix feeds the seep; it does not by
itself hold the plateau, but its absence cannot be asserted.

**Where the retained 0.739 S_drain sits** (0.9–2.1 d; the DISJOINT partition, corrected 2026-09-29 — the first
version's "0.425 + 0.313 + 0.051" double-counted the toe row, which is inside the ψ ≥ 0 set; it summed to 0.789):
**upstream rows 0–18: 0.380 in cells at ψ ≥ 0 and 0.308 in cells at ψ < 0; the toe row: 0.051 (of which 0.005 under
suction); total 0.7385 at 2.1 d (0.7405 at 0.9 d)**. By upstream fill layer, top → bottom (0.03, 0.09, 0.16, 0.22,
0.28 m depth), mean ψ = −0.156, −0.094, −0.031, **+0.031, +0.094** m: hydrostatic (0.0625 m per layer) around a
water table at **0.1875 m** depth (interpolated between the third and fourth layers; the first version's "≈ 0.16 m"
did not follow from the profile; the level varies by row); the upper three layers are the sand's capillary fringe
(ψ −0.03 … −0.16, S 0.67 … 0.84 by row). Along
the fill, ψ at a given layer rises 0.004 m per row from row 0 (−0.067 at mid-fill) to row 18 (+0.005) while the
terrain-following layer drops 0.004 m per row: the HEAD is uniform along the fill — no along-fill flow, a
hydrostatic pool. The flanking clay at the fill's depths stands at ψ −0.034 (its water table ≈ 0.19 m deep), the
box's mean ψ at 0.5 m depth is +0.255: the box's water table is 0.2–0.25 m below the surface everywhere at 0.9 d
and stays there to 2.1 d (0.2 % of the top cells at ψ ≥ 0). The toe row's fill (the dropped row, 0.35 m lower) is
saturated in 90 % of its cells throughout: a seep, fed by the box, discharging ≈ 1 L per 0.6 d over the drop.

**Reading (the storage contract, prereg question 3).** Neither registered prediction: not "≈ 20 % saturated / 80 %
under suction decaying to 40–55 % by 2.1 d" (the split is 42.5 / 31.3 and it does not decay), and not "≥ 70 % at
ψ ≥ 0" (a saturated pocket held by the mound). What the fields show is a three-part, frozen state:

1. **0.380 S_drain of water at positive pressure in the upstream fill** (the lower two fill layers, below a water
   table 0.19 m deep inside the fill, hydrostatic and in equilibrium with the flanking clay at the same table). It
   is drainable water by definition and it drains only as fast as the toe seep sheds it (0.6–15 L/d). The first
   version claimed the network outfall's lip (the toe bed, 0.4–0.5 m below that table) was "half of the plateau
   miss"; **that reading is withdrawn** [2026-09-29, §8 finding 6]: the resolved toe step is NOT the nominal 0.35 m.
   ParFlow's terrain-following flux across the 18 → 19 face uses the means of the neighbouring sines and cosines
   (`nl_function_eval.c:729–737`), which for slopes 0.02 and 1.75 over dy 0.2 gives a zero-flux pressure jump of
   0.11875 m — and the F1 fields show exactly **0.11875 m** of pressure rise from row 18 to row 19 in every fill
   layer at 2.1 d (a hydrostatic, no-flow face). The network's `surface_profile` lowers the toe row by the full 0.35
   (0.354 m centre to centre) and puts the outfall's lip at that bed: the represented toe geometry is 0.235 m too
   deep against the discrete reference, and the lip-to-water-table distance cannot be read from the nominal
   geometry. What the resolved toe's hydraulic control actually is — an exposed seepage face whose material
   continuity and boundary set the law — must be reconciled with the discrete face before any lip rule.
2. **0.308 S_drain in the sand's capillary fringe** above that table (ψ −0.03 … −0.16 m, S 0.67–0.84 by row over
   the upper three fill layers) — the part a drainable vessel does not carry by construction; a fill retention curve
   would (prereg reading ii).
3. **0.051 S_drain in the toe row's fill**, 0.046 at positive pressure and 0.005 under suction — the seep, fed by a
   decaying matrix supply (0.0155 → 0.0006 m³/d).

The plateau is a nearly stationary equilibrium of the fill with the box's water table (the FO record's
"re-equilibration with the mound"), with the matrix's decaying supply feeding the seep — not a frozen state.

**Consequence for the storage contract** [rewritten 2026-09-29, §8 findings 2 and 6]: the first version proposed a
0.476 S_drain target (0.425 + 0.051 — the toe counted twice; and water BELOW the table called an "above-the-table"
fraction) with a lip tied to the toe column's water table; **both are withdrawn**. What the fields establish is the
disjoint partition above and that the resolved fill retains 0.38 S_drain of positive-pressure water plus 0.31 under
suction plus 0.05 in the toe. Before any plateau target is registered, three things have to be defined: the
observation operator (how the network's effective-porosity × water-depth store maps onto the reference's θ-rise
from its initial field, classified by whole-cell pressure sign — not the same observable), the control volume (the
chain excludes the toe row that the reference mask and S_drain include), and the receiving boundary at the toe (the
discrete reference face, item 1). The two registered readings stay open: (i) drainable-only with a redefined and
LABELLED-AS-CHANGED target, (ii) a retention curve carrying the fringe's 0.31 — which V8's second-storm memory
cannot assume harmless. Neither is decided here.

## 7. Deviations, cost, verdict

**Deviations (prereg §6, all logged before the affected gate was evaluated or with it, as stated there):** 1 the
wet contact extended to the fill's own capillary fringe, E1 read after relaxation (at E1, before any coupled run);
2 F1's lever (ss20) and the CQ meter's cadence (at F1); 3 the top cell's overland inflow is not a face flux (at C3).

**Cost:** 13 coupled + 13 control runs, ≈ 25 min wall on three parallel rungs (level 1 ≈ 1–2 min per pair, ½ ≈ 2–3,
¼ ≈ 4–5); the resolved fo6 5 min (plus the stalled ss5 attempt); the E-gates 4 s. Prereg §5's ≈ 1.7 h serial was
generous.

**Verdict (prereg §3):**

| Gate | Result | Call |
|---|---|---|
| E1–E4 | zero exchange in five hydrostatic states; ±0.313 m³/d for a 5 cm offset (analytic 0.271); the annulus conductance to −0.00 %; placement exact | **PASS** — the mapping is equilibrium-preserving; candidate B not needed |
| C1 | pads: the submerged-wall exchange and the end storage do not converge in the chunk (d2/d1 3–10); V3: converged within the schedule noise (µL–mL), the letter missed for lack of a floor | **FAIL** (a construction finding: the coupling in the recession) |
| C2 | V2 enters its band at every level (0.190–0.198); V2b's storm leak persists (the vessel pinned at the rim by capture in a drained host); V3 unchanged | informative |
| C3 | the liner passes 0.000 m³ on every lined run (drain provenance settled); unlined 0.0125 m³ = 6 % of S_drain; the column closes on V3 (0.2–0.5 %), not on the pads (the trapezoid meter cannot resolve 0.03 m³ through 0.05 m² faces) | **PASS on V3, FAIL on the pads** (a meter finding) |
| F1 | the vessel series reproduces the banked fo6 to 0.7 pp (CQ +0.85 % on the banked cadence, +3.0 % on the coarse one); the fill freezes from 0.9 d at 0.739 S_drain = 0.425 free water below the box's water table + 0.313 capillary fringe + 0.051 saturated toe fill, no matrix supply; neither registered prediction | **complete; contract decision for Arik (§6)** |

**W4b-1b as registered: the mapping gate passes on the flat host and fails on the sloping one (§8 finding 1),
the convergence gate fails on all three rungs, and the storage contract is characterized but not decided.**
[Rewritten 2026-09-29 after the Codex review; the first version's recommendations — a lip tied to the water table,
a 0.476 target, a C1 noise floor, "not the wall physics any more" — are withdrawn in §8.] Per the prereg the package
stops here. What it established: the flat-host equilibrium defect is gone and the saturated annulus conductance is
exact; V2 enters its band at every level; V2b loses through its wet wall mostly while filling, into a ring that is
still dry at those depths, while its dry contact never opens because the radial sub-model has no rain-fed vertical
input; the mapping still lacks the terrain-following grid's elevation transfer (+0.156 m³/d at equilibrium); pad
wall exchange is not converged in the chunk; V3's final delivery is stable while its phases are not; the liner
passes ~1e-7 m³; the resolved fill retains 0.38 (positive pressure) + 0.31 (suction) + 0.05 (toe) of S_drain through
a long recession with a decaying matrix supply; the represented toe step is 0.235 m deeper than the discrete
reference's. Representation choices matter even when the books close; no single validated correction is identified.
The way forward is §8's order.

## 8. Codex critical review 2026-09-29 (`W4b-1b_critical_review__2026-09-29.md`): findings → resolutions

Codex audited all 12,818 accepted chunks of the 13 pairs against native logs and raw PFBs (every restart exact,
schedules identical, storage and overland reconstructions exact, source-meter discrepancy ≤ 4e-9 m³), checked 518
chunks' face dictionaries against the raw velocities (zero discrepancy), rebuilt the phase exchanges, outlet
integrals and contact differences, reconstructed F1's mask partition and late velocities, ran the suites, and raised
eight findings. Each was reproduced here from the archives (the script below) before it was accepted. **All eight
accepted.** The recommendation — retain the package as a failed diagnostic, accept the flat-box mapping improvement,
the pad convergence failure and the mixed retained store; do not register the outlet rule, the 0.476 target or the
"V3 converged except for noise" reading — is adopted.

| # | Finding (Codex) | Reproduced | Resolution |
|---|---|---|---|
| 1 High | The E-gates flatten the terrain; under the terrain-following grid the ring columns are 0.019–0.031 m above the axis and the mapping compares local-depth layers, so a common water-table elevation reads as a drier ring: +0.156 m³/d on the half-full loam chain. Larger than the 6–10 mm late-storm offset; the sump's zeroed slopes also change the subsurface terms. | +0.15633 m³/d, verbatim. | §4 rewritten; "not a mapping error" withdrawn. A sloping-host equilibrium test added, xfail-strict (as the "band" test was). W4b-1c must define a common elevation/potential per contact and pass a sloping hydrostatic gate on the host's discrete slope convention; the saturated-annulus test validates the annulus only. |
| 2 High | The 0.476 target double-counts the toe (0.425 + 0.313 + 0.051 = 0.789); the disjoint partition is 0.380 / 0.308 / 0.051 = 0.7385; water below the table was called "above-the-table"; the water table is at 0.1875 m, not 0.16; no observation operator (θ-rise vs the vessel's store; the chain excludes the toe row the reference mask includes; whole-cell pressure sign is not a subcell free-water volume); deferring the fringe's 0.31 to W5 assumes it harmless for V8. | 0.379879 / 0.307981 / 0.050663 (toe under suction 0.005141) = 0.738523 at 2.1 d; 0.1875 m. | §6 partition corrected; the 0.476 target and the lip rule withdrawn; the operator, the control volume and the receiving boundary listed as prerequisites; both registered readings left open with the changed-observable labelling requirement. |
| 3 High | The unlined "liner flux" is the top cell's bottom face with positive = UPWARD; +0.0125 m³ is net exfiltration over the run, not direct infiltration; the storm-phase downward gross is 0.0104 (net −0.0063, 5 % of S_drain); the lower-column storage change is 0.0118 not 0.032; the lined face is ~1e-7, not an exact zero; a sealed face is not a complete provenance balance of the top cell. | Net +0.012449 up; storm net −0.006285, gross down 0.010402; recession net +0.018734; column ΔS 0.011770; lined net 3.3e-8, gross 1.7e-7. | §5 corrected in place (signs, the column, "negligible" not "0.000"); the "6 % direct infiltration" claim withdrawn; the trapezoid caveat and the provenance-tagging caveat added. |
| 4 High | V3's C1 differences are litres (3.29 L, 2.12 L = 2.9 / 1.9 pp of capacity; wet 467 / 303 mL; runoff 31 / 54 mL), not mL/µL; the sub-cap moves clay's end storage by 2.6 L; V3's recession delivery moves 15 % L1 → L4 while the final CQ holds; `evaluate_c1` had an unregistered 1e-4 floor and `pass_` omitted the sub-cap check; "halving per refinement" → ratios 0.80/0.64 and 0.80/0.42; clay's end storage passes its ratio. | All reproduced (0.00329324, 0.00211738 …; CQ 0.6 d 2.7547 / 2.7659 / 2.7716; recession 0.1131 / 0.1020 / 0.0960). | §3 table and verdict rewritten (a factor-1000 unit error withdrawn; V3's C1 miss is real); the floor removed and the sub-cap put into `pass_` (a synthetic all-equal-with-doubled-cap case now fails); the phase-resolved delivery row added. Next registration: absolute tolerances tied to the scientific quantities and bands, schedule sensitivity measured per observable, no blanket floor. |
| 5 High | The 6–10 mm late-storm offset explains a minority of the loam leak: at 0.1 d the mean head − far is 0.197 (L1) / 0.212 (L4), wet-wall rates 0.76–0.88 m³/d, and 71 % / 65 % of the storm loss is done by 0.15 d; the 0.3 d offset ranges −6 … +20 mm across segments; the F1 comparison is the shallow clay FO trench, not the deep loam pad; surface recapture is a hypothesis; a conservative Picard iteration and a capture cap are different model changes. | 0.1969 / 0.2122; 0.07650 of 0.10719, 0.08320 of 0.12776; min/max −0.0060 / +0.0197 (L1); dry gain 0.000. | §4 rewritten around the filling-phase loss into a still-dry ring and the closed dry contact (the sub-model's missing vertical input); the recirculation account demoted to a hypothesis; the two candidate changes to be registered and evaluated separately, with phase-resolved budgets. |
| 6 High | The proposed water-table lip is a state-dependent backwater assumption not derived from the resolved outlet; the TFG face rule (means of sines/cosines) gives a zero-flux jump of 0.11875 m across the 18 → 19 face, which the long run shows exactly in the deepest fill layer; the network drops the toe by 0.354 m centre to centre. | 0.11875 in every fill layer at 2.1 d; the network's 0.354. | §6 item 1 rewritten; the lip rule and "half of the miss" withdrawn; the discrete reference face, the represented elevations and the receiving-head law to be reconciled and validated on controlled heads before any lip change. |
| 7 Medium | F1 is almost stationary, not frozen (0.224 L lost 0.9 → 2.1 d); the raw velocities show a decaying matrix supply (0.0155 → 0.0006 m³/d) feeding an equal seep; the CQ meter is an internal face over all depths; F1's flow reproduction fails (+0.85 % at the same cadence, +3.0 % coarse) and the cadence explanation is not established by a rerun. | 0.015460 / 0.000617 m³/d; face 0.016644 / 0.000655. | §6 corrected ("almost stationary", "decaying matrix supply"); F1 retained as partial reproduction / failed flow criterion. |
| 8 Medium | The pad column residuals (0.022 clay L4, 0.020 loam L4) are comparable with the source totals and develop in the recession; right-endpoint quadrature does not remove them; do not discard the balance the leak hypothesis depends on. | Reproduced in the archived summaries. | §5 qualified; the balance kept; interval face accounting or a dense-output recession diagnostic registered as the fix. |

**Also corrected from the review:** the dry contact's far field and the s/u sums were never archived by the driver
(fixed; unrecoverable for these 13 runs); the record's "13 coupled pairs" count is right for this package (13:
V2 five, V2b four, V3 four).

**The way forward, in Codex's order (adopted; for Arik's call before anything is registered):**
1. The analysis fixes above (done in this revision).
2. **Contact elevation and toe geometry:** add the terrain-following elevation transfer to the contact mapping (the
   ring column's pressure read at the fill layer's ELEVATION, i.e. its local depth offset by the surface-elevation
   difference from the slope fields, on the host's discrete convention), gated by the sloping hydrostatic test; and
   reconcile the represented toe with the discrete reference face (the 0.11875 m effective step; the seepage face's
   material continuity and boundary), validated on controlled heads independently of the plateau. The sub-model's
   missing rain-fed vertical input (the closed dry contact) is a third candidate to register: a shorter radial
   domain slaved to the kernel column's own state, or a vertical source in the sub-model.
3. **The storage observation operator and the receiving-boundary law** (the network store ↔ the reference's θ-rise
   partition; the toe row in or out; the outlet law) before any plateau target — labelled as changed if changed.
4. **Within-chunk feedback tested on its own**, with the intake law unchanged, and the capture-cap variant
   registered separately if pursued; phase-resolved budgets and the pad column balance (with dense output) as the
   evidence, not the final ΔQ_gap alone.
5. **Convergence with absolute tolerances per quantity**, then validation re-registered; "unchanged targets" only
   where the observable is unchanged.

### 8.1 Reproduction (this Mac; the project venv from `technologies/infiltration-runoff-model`)

```python
import sys, json, numpy as np, glob, os
from dataclasses import replace
sys.path[:0] = ['network', 'network/tests', 'parflow/cases']
from test_w4b_extensions import _chain_on_hydrostatic_host
c, net, cfg = _chain_on_hydrostatic_host('pad', 'loam', .325, .21, 'layers')            # finding 1
x = (np.arange(cfg.nx) + .5) * cfg.dx; c.host.cfg = replace(cfg, sx=.05, sump_cells=()); c.host.press -= (.05 * abs(x - cfg.xc))[None, None, :]
c.subs = {0: c.subs[0]}; c.dry = {0: c.dry[0]}; V = net.V_max() * .5
for _ in range(60): _, Ew, Ed, *_ = c._advance_submodels(.003472, V, c.contacts(V))
print(Ew.sum() * 21, Ed.sum() * 21)                                                   # 0.15633, 0.0
z = np.load('/Users/arik/parflow-runs/fo6_long20/summaries/trench_clay_feat_w0.3_td0.3_fo_toe0.35_sd0.6_rd1.5_g48x20x16.npz', allow_pickle=True)   # findings 2, 6, 7
t, P, TH, fb = z['times'], z['press'], z['theta'], z['feat_box']; xx, yy, zz = z['x'], z['y'], z['z']; vol = float(z['dx'] * z['dy'] * z['dz'])
ix = np.flatnonzero((xx >= fb[0]) & (xx <= fb[1])); iy = np.flatnonzero((yy >= fb[2]) & (yy <= fb[3])); iz = np.flatnonzero((zz >= fb[4]) & (zz <= fb[5]))
mask = np.zeros(P.shape[1:], bool); mask[np.ix_(iz, iy, ix)] = True; up = mask.copy(); up[:, 19, :] = False; S = 0.11406633527664217
k = int(np.argmin(np.abs(t - 2.1))); D = (TH[k] - TH[0]) * vol
print(D[up & (P[k] >= 0)].sum() / S, D[up & (P[k] < 0)].sum() / S, D[mask & ~up].sum() / S)   # 0.379879 0.307981 0.050663
print(float(P[k][iz[0], 19, :][ix].mean() - P[k][iz[0], 18, :][ix].mean()))                 # 0.11875
for lev in ('L1', 'L2', 'L4'):                                                          # finding 4
    zv = np.load(f'/Users/arik/parflow-runs/w4b1b/V3_{lev}/coupled.npz', allow_pickle=True); tv = zv['times']; cq = np.concatenate([[0], np.cumsum(zv['outlet_vol'][1:])]); Vt = zv['V_seg'].sum(axis=1)
    print(lev, float(np.interp(.6, tv, Vt)), float(np.interp(.6, tv, cq)), cq[-1] - float(np.interp(.6, tv, cq)))
zb = np.load('/Users/arik/parflow-runs/w4b1b/V2b_L1/coupled.npz', allow_pickle=True); tb = zb['times']; k1 = int(np.argmin(np.abs(tb - .1)))   # finding 5
print(np.nanmean(zb['seg_head'][k1] - zb['seg_psi_far'][k1]), np.cumsum(zb['seg_wet'][1:].sum(axis=1) * np.diff(tb))[int(np.argmin(np.abs(tb[1:] - .15)))])   # 0.197, 0.0765
zu = np.load('/Users/arik/parflow-runs/w4b1b/V2_L1_unlined/coupled.npz', allow_pickle=True); rows = json.loads(str(zu['rows']))   # finding 3
tt = np.array([0] + [r['t0'] + r['dt'] for r in rows]); f = np.array([0] + [sum(r['faces_top'][kk]['z_lo'] for kk in r['faces_top']) for r in rows])
print((0.5 * (f[1:] + f[:-1]) * np.diff(tt)).sum(), (0.5 * (f[1:] + f[:-1]) * np.diff(tt))[tt[1:] <= .6].sum())   # +0.012449 (up), -0.006285 (storm, down)
```
