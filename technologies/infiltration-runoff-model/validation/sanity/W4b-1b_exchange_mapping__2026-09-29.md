# W4b-1b — exchange mapping and storage contract (diagnostic package) — RECORD (2026-09-29)

**Pre-registration:** `docs/plans/2026-09-29-W4b-1b-exchange-mapping-prereg.md` (FINAL, committed `44696e4` before
any run; §6 deviation 1 logged at E1 before any coupled run). **Code:** M6–M8 `26f6b96`, driver `df6798e`, the
top cell's surface terms `50c3a1b`. **Runs:** this Mac, native ParFlow v3.15.0, serial per run; the convergence set
in `~/parflow-runs/w4b1b/<rung>_<level>[_ctl]/` with `W4b1b.json`; the resolved fo6 in `~/parflow-runs/fo6_long20/`
(the ss5 attempt in `fo6_long/`, recession stalled). **Status:** LANDED 2026-09-29 (13 coupled pairs, the resolved fo6, the E-gates; V3's sub-model-cap pair last);
every number is read from the archived files of the run named. **Open for Codex's review and Arik's call (§6's
storage-contract reading, §7's W4b-1c registration).**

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
| V3 fo6 clay | storage at rain-off | 0.0694 | 0.0661 | 0.0682 | 0.64 | no (3 mL, 2 mL; non-monotone) | 8.0e-06 ✓ |
| | storage at 0.9 d | 0.00148 | 0.00148 | 0.00147 | 1.38 | no (µL) | 1.0e-06 ✓ |
| | submerged-wall exchange | −0.0915 | −0.0911 | −0.0908 | 0.65 | no (0.5 mL, 0.3 mL) | 7.6e-05 ✓ |
| | dry-wall exchange | −0.00995 | −0.00991 | −0.00991 | 0.10 | yes | 2.3e-05 ✓ |
| | pending | 0 | 0 | 0 | — | yes | 0 ✓ |
| | edge runoff | 0.57267 | 0.57270 | 0.57265 | 1.74 | no (30 µL, 50 µL) | 4.9e-05 ✓ |
| | delivery CQ (informative) | 2.8678 | 2.8679 | 2.8676 | — | 0.01 % (cap 1/128: 2.8678) | |

**Verdict C1: FAIL as registered on the two pad rungs, on the submerged-wall exchange and the end storage** — the
differences GROW with refinement (d2/d1 = 3 to 10), so the coupled recession is not in an asymptotic regime at these
chunks; the sub-model's own step cap moves nothing (≤ 3 mL everywhere), so the non-convergence is the host–network
coupling, not the sub-model's integration. On V3 every "no" is at the µL–mL level on quantities of 0.07 m³ and less
and the delivery is converged to 0.01 %: the letter of the criterion is missed by the W4a schedule noise (±0.05 pp,
non-monotone), which the prereg gave no floor for — a criterion defect to fix in W4b-1c (a floor of 1 % of the
quantity's own scale), not a coupling finding. The pad miss is the finding: the recession leak through the
submerged wall halves per refinement (V2 +0.059 → +0.047 → +0.030 m³; V2b +0.080 → +0.064 → +0.027) while the storm
leak grows slightly (V2 +0.041 → +0.049 → +0.054; V2b +0.107 → +0.120 → +0.128), and the end storage rises (V2
0.889 → 0.933 → 0.922; V2b 0.872 → 0.885 → 0.939 of V_max). Per the prereg a C1 miss is a construction finding and
stops the package before its rungs are re-registered as validation (§7).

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

**Why V2b still leaks, from the archived contact series** (`seg_head`, `seg_psi_far`): from 0.1 d to rain-off the
fill's head stands **5.9 mm (L1) / 9.5 mm (L4) above the ring's band mean** on every segment, steadily (0.3277 vs
0.3218 m at 0.3 d), and E2's calibration (0.313 m³/d per 5 cm) makes that 0.04–0.07 m³/d — the observed 0.04 (V2)
/ 0.07 (V2b) m³/d. The offset is real host state under a consistent mapping: the ring columns 0.5 m from the line
sit 2 cm below hydrostatic-from-their-surface because the box drains toward the pad (the featureless control's band
ends 3–7 cm below hydrostatic), while the vessel, refilled to its rim by the drain every chunk, sits AT
hydrostatic-from-the-surface. The resolved fill does not: in F1's fields the soil at the fill's depths rises with
distance from the axis (+0.1135 at the wall, +0.1150 at 0.25 m, +0.1203 at 0.5 m, +0.1206 at 0.75 m) and the fill
itself stands BELOW all of them (+0.1015; its top cell at −0.021 m: the fill's free surface sits 2 cm below the
surface while the soil around it carries a 0.3 mm pond) — the resolved fill's level follows the pressure field it
sits in, and its surroundings feed it (1.2 cm at the wall, 1.9 cm at 0.5 m). The vessel's level is set by capture,
not by the field; the sequential coupling holds it at the rim while the wall drains it, and the sump refills it —
a pit → fill → soil → surface circulation the resolved fill does not have. That is a structural difference of the
sump/vessel construction in a saturation-excess host, not a mapping error, and it is the object of W4b-1c's
registered fix (§7). In clay the same offset is 0.04 m³/d and stays inside the references' spread.

## 5. C3 — the sump columns' face-flux balance (level 1, lined and unlined; from `PrintVelocities`, trapezoids over
chunk ends; the column below the liner is fully measured — prereg §6 deviation 3)

| Run | column residual / gross (max over 19 columns) | liner face, cumulative [m³] | column: kernel source | column: lateral faces (net out) | column: storage change | top cell: overland intake inferred [m³] |
|---|---|---|---|---|---|---|
| V2 L1 (lined) | 0.216 | **0.0000** | +0.0282 | −0.0262 | +0.002 | 2.646 |
| V2 L1 unlined | 0.151 | **+0.0125** (into the column) | +0.0265 | −0.0073 | +0.032 | 2.618 |
| V2b L1 (lined) | 0.121 | 0.0000 | +0.0533 | −0.0144 | +0.039 | 2.327 |
| V3 L1 (lined) | **0.005** | 0.0000 | −0.0338 (the wall's gain, taken from the columns) | +0.0445 (in) | +0.011 | 2.487 |
| V3 L4 | 0.002 | 0.0000 | −0.0336 | +0.0442 | — | 2.486 |
| V2 L4 / V2b L4 | 0.465 / 0.297 | 0 / 0 | +0.0235 / +0.0438 | −0.0342 / −0.0226 | — | 2.624 / 2.300 |

**Drain provenance (Codex, three reviews):** with the liner, **0.000 m³** crosses the face below the sump top cell
on every run — the drain is surface water, entirely: 2.3–2.6 m³ of overland intake from the flanks plus the cells'
own 0.285 m³ of rain, against sinks of 2.77 (V3) … 2.9 m³. **Without the liner, 0.0125 m³ (6 % of S_drain) infiltrates
directly** through the sump cells' top face over the storm — the D1 quantity, measured (W4b-1's guess of 0.05–0.09
was 4–7× too high; the box's saturation-excess regime, not the column's conductivity, limits it), and the arrest
moves +0.006 m³. **The C3 criterion (column residual ≤ 5 % of gross): PASS on V3 (0.5 % → 0.2 %), FAIL on the pad
columns (12–47 %)** — on the pad the column's fluxes are tiny (0.03 m³ over 0.9 d through 0.05 m² faces) and the
trapezoid over chunk ends does not resolve them (the residual does not fall with refinement: 0.22 → 0.47 on V2 as
the chunk halves, i.e. the face rates at chunk ends are not smooth in time), so C3's meter is inadequate for the pad
columns as registered; V3's larger through-flow (0.045 m³) is resolved. A registered fix for W4b-1c: ParFlow's own
interval-integrated face fluxes are not written; either accept the column balance on the FO box only or add an
`evaptranssum`-style meter (the storage change of the column, which IS exact, against the liner face alone: the
liner face carries 0.000 on every lined run, which is the provenance answer without the lateral faces).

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
[1.2, 1.5] 0 / +0.0008 / +0.0008; [1.5, 2.1] 0 / +0.0006 / +0.0006 m³. **From 0.9 d the fill is frozen**: no
decay of the retained water to 2.1 d, a matrix supply of 1 L per 0.6 d, the same 170 cells at positive pressure.

**Where the retained 0.739 S_drain sits** (0.9–2.1 d, rows 0–18 = the fill upstream of the toe): by fill layer, top
→ bottom (0.03, 0.09, 0.16, 0.22, 0.28 m depth), mean ψ = −0.156, −0.094, −0.031, **+0.031, +0.094** m — the lower
two of the five fill layers are below a water table that lies ≈ 0.16 m deep inside the fill, hydrostatic (ψ rising
0.0625 m per layer); the upper three are the sand's capillary fringe (ψ −0.03 … −0.16, S 0.67 … 0.84 by row). Along
the fill, ψ at a given layer rises 0.004 m per row from row 0 (−0.067 at mid-fill) to row 18 (+0.005) while the
terrain-following layer drops 0.004 m per row: the HEAD is uniform along the fill — no along-fill flow, a
hydrostatic pool. The flanking clay at the fill's depths stands at ψ −0.034 (its water table ≈ 0.19 m deep), the
box's mean ψ at 0.5 m depth is +0.255: the box's water table is 0.2–0.25 m below the surface everywhere at 0.9 d
and stays there to 2.1 d (0.2 % of the top cells at ψ ≥ 0). The toe row's fill (the dropped row, 0.35 m lower) is
saturated in 90 % of its cells throughout: a seep, fed by the box, discharging ≈ 1 L per 0.6 d over the drop.

**Reading (the storage contract, prereg question 3).** Neither registered prediction: not "≈ 20 % saturated / 80 %
under suction decaying to 40–55 % by 2.1 d" (the split is 42.5 / 31.3 and it does not decay), and not "≥ 70 % at
ψ ≥ 0" (a saturated pocket held by the mound). What the fields show is a three-part, frozen state:

1. **0.425 S_drain of free water below the box's regional water table** (the lower two fill layers at ψ > 0, in
   hydrostatic equilibrium with the flanking clay at the same table). It is drainable water by definition, and it
   does not drain because the only exit — the toe column at the drop — is itself below that table and sheds water
   only as fast as its surface routes it away (≈ 1 L per 0.6 d): the fill drains to the box's water table, not to the
   toe fill's bed. In the network vessel the outfall's lip is the toe row's bed (z_out 0.272, W1's V1a construction),
   0.4–0.5 m BELOW that table, so the vessel drains to empty (W4b-1 V3: 0.6 %) — half of the plateau miss is the
   outfall's lip, not the wall.
2. **0.313 S_drain in the sand's capillary fringe** above that table (ψ −0.03 … −0.16 m, S 0.67–0.84 by row over
   the upper three fill layers) — the part a drainable vessel does not carry by construction; a fill retention curve
   would (prereg reading ii).
3. **0.051 S_drain in the toe row's saturated fill**, the seep.

No matrix supply after 0.9 d: "matrix re-feed" (the FO record's first mechanism) is not what holds the plateau;
"re-equilibration with the mound" (its second) is — the mound being the whole box's water table.

**Consequence for W4b-1c (Arik's call; the two registered readings and a third the fields support):** (i) keep the
vessel drainable-only and re-register V3's plateau target as the resolved fill's drainable-above-the-table fraction
(0.425 + 0.051 = 0.476 S_drain at 0.9 d) — which the vessel can only reach if its outfall's lip is tied to the toe
column's water table rather than the toe fill's bed (a registered construction change: z_out = max(the toe bed, the
host's water-table elevation at the toe column, per chunk)); with the layer mapping the wall then holds the fill at
the host's table (E2's 0.31 m³/d per 5 cm restores the level); (ii) add a fill retention curve to the vessel
(V = drainable + retained(ψ_fill), plan §3.2 amendment) to carry the fringe's 0.31 as well, on top of (i); (iii)
neither — read V3's plateau as unrepresentable and score V3 on delivery only. Recommendation: (i) now (it is a
lip rule and a target re-registration, both cheap, and it removes a known artefact), (ii) deferred to W5 with the
fringe stated as a known 0.31 S_drain observable gap, (iii) rejected. V8's two-storm memory is then (i)'s state.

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

**W4b-1b as registered: the mapping gate passes, the convergence gate fails, the storage contract is decided in
substance.** Per the prereg, the package stops here for a registered fix before W4b-1c re-registers V2/V2b/V3 as
validation. The fix it points at is not the wall physics any more: it is (a) the vessel's level being set by capture
while the resolved fill's is set by the pressure field it sits in — a one-chunk-lag circulation (pit → fill → soil →
surface → pit) that the equilibrium-preserving mapping now makes visible and that halves per chunk refinement;
(b) the outfall's lip at the toe bed (V3's plateau, §6); (c) two criterion defects (a noise floor for C1; C3's
meter on small through-flows). Recommended W4b-1c registration: a within-chunk feedback of the wall exchange on the
vessel level (plan §3.6's optional Picard correction, or the drain capped at V_max minus the chunk's expected wall
loss so the sump does not refill what the wall removes), the outfall's lip tied to the toe column's water table,
V3's plateau target re-registered as the drainable-above-the-table fraction (§6 reading i), the C1 floor and the
C3 meter fixed; then V2/V2b/V3 with their unchanged banked targets.
