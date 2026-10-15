# W4b-2a: the comparison and accounting repair, archive only (2026-10-15)

**What was registered.**
- **Prereg:** `docs/plans/2026-10-14-W4b-2a-comparison-accounting-repair-prereg.md`, committed `14ac27a` before any build
  or run.
- **§7 deviation 1** (readings of open text, and construction facts the registration did not state) was logged before B's
  reading and before A. It was committed with the build, `556eb57`.

**Approval.** Arik, 2026-10-15: "I approve the w4b-2a build; let's proceed".

**The archive:** `~/parflow-runs/w4b2a/`.
- **Stage JSONs:** `W4b2a_B.json`, `W4b2a_A.json`, `W4b2a_gates.json`.
- **Logs:** `stage_{B,A,summary}.log`; `B_{U,network,cases}_junit.xml`.
- **After the summary** (post hoc, not registered, read only from `W4b2a_A.json`, labelled where they appear):
  - `posthoc_contract_reading.txt` (§4);
  - `posthoc_onset_brackets.txt` (§3.6).
- **Read only:** `~/parflow-runs/w4b2r/` (R1–R3, `W4b2r_E.json`, `W4b2r_review.json`, and `posthoc_host_resid.txt` for
  §3.5's cross-check); `~/parflow-runs/w4b2c/K_fo/` and `W4b2c_K_fo.json`.

Every number below is read from these files. Units: L unless stated (1 L = 1e-3 m³); times in d; depths in mm. R3 is the
resolved baseline's primary run, **not qualified here**; R1 and R2 are reported beside it.

**Label.** W4b-2a. FO only, archive only; no native run.
- W4b-2r's "disagrees" stands.
- W4b-2 does not pass, and W5-i is not readable. Both stand.
- No remedy is chosen here.

## 0. The result

**The contract reading as registered (`W4b2a_gates.json`) is "incomplete", on "term 2.4 the reconstruction (res)".**
That is a defect in my reader, not a missing term.
- `w4b2a._finite_tree` counts an empty list as undefined.
- The term's only empty lists are the resolved reconstruction's "E2 rows that differ" between the two rules: R1 onset
  and depletion, R2 depletion, R3 onset and depletion. No row differs there. That is the empty set, a defined value.
- **Post hoc** (`posthoc_contract_reading.txt`): with an empty container counted as defined and nothing else changed, the
  same contract reads **"complete"**.
- **P10 ("complete") stays a registered miss.** Which reading the next step proceeds on is Arik's call (§7).

**Gates.**
- **B** passed as registered on its first reading.
- **A-I1–A-I4 pass.** The W4b-2r values reproduce exactly (max |Δ| = 0.0). The network balances to 5.2e-14 m³, and the
  books close to 1.6e-16 m³.

**The baseline at t_a = 0.249984 d** (represented K_fo against R3; measured, not gated):

| quantity | represented | R3 | rep / R3 − 1 | registered readability (§2.6) |
|---|---|---|---|---|
| depth, mean over rows 0–18 (mm) | 180.11 | 170.96 | +5.3 % (per row −1.7 % to +9.7 %) | sensitive on conservation |
| physical fill water, P against W | 94.54 | 97.45 | −3.0 % | sensitive on conservation |
| free water, V against F | 54.18 | 62.53 | −13.3 % | sensitive on conservation |
| total intake T | 330.27 | 321.59 | +2.7 % | sensitive on state, conservation |
| lateral intake L | 211.53 | 202.84 | +4.3 % | sensitive on state, conservation |
| net exchange A | 139.47 | 86.61 | +61 % | readable |
| gross outward exchange | 139.47 | 168.52 | −17 % | sensitive on conservation |
| gross inward exchange | 0.00 | −81.92 | — | readable |
| downstream: Q (leaves the model) / y_18 (into the toe reach) | 96.26 | 55.71 | reported, not compared | — |

**What the baseline shows** (measured; interpretation marked):
1. **The two like-for-like totals agree by t_a.** Total intake T (+2.7 %) and physical fill water P (−3.0 %) are close
   at t_a. They are not close early: at 0.125 d T is −16 % and P −27 %. After rain-off P is −18 % to −26 %.
2. **The represented contact books no inward exchange at any endpoint**, so its gross out equals its net A. The resolved
   fill takes 81.9 L in from the soil by t_a.
   - *Interpretation, not metered here:* the face map (§3.8) gives the layer-47 side faces two owners. One is the
     contact's perimeter, placed in the band layers. The other is the M26 top cell's open host faces, and what enters
     there is booked as intake (L), not as exchange.
   - So A and the gross terms are not like-for-like until each face has one owner. The +61 % on A is partly a booking
     difference.
3. **The represented host's conservation sets the total-level readability.**
   - The represented domain residual is −16.08 L at t_a. It equals the host ledger's residual with Ss in W4b-2r's
     `posthoc_host_resid.txt`.
   - The R3 residual is −1.72 L at t_a. R1's is −14.19 L.
   - Under the registered rule, the −16 L residual makes every total "sensitive on conservation" unless its difference
     exceeds ≈ 48 L. Only A (52.9 L) and the gross in (81.9 L) pass at t_a.
   - Per row the conservation terms are small: the R3 row closures are ≤ 7.0 mL, and the network's per-segment
     residual ≤ 5.2e-14 m³. So 987 of 1292 per-row items read "readable".
4. **The onset.**
   - The represented bracket [E1 (1 mm), E2 (31.25 mm)] is wider than the resolved one: on the median row 0.031 against
     0.014 d. P5 missed in direction.
   - *Post hoc* (`posthoc_onset_brackets.txt`): on every row, the represented side reaches E2 before R3 reaches E1. The
     gap is ≥ 0.0104 d (R1 ≥ 0.0083 d). Both brackets are disjoint on all 19 rows.
   - The registered category stays "sensitive on bracketing": the bracket width (0.031 d) exceeds δ/3.
5. **The depletion.**
   - Represented rows 12–18 are still above 31.25 mm at t_b, and only rows 0–2 fall below 1 mm, at t_b itself.
   - In R3 every row falls below 31.25 mm by 0.332 d, and 18 of 19 rows fall below 1 mm.
6. **The reconstruction is not the uncertainty.**
   - The zero crossing and the bottom extrapolation differ by ≤ 0.142 L over rows 0–18 (R1, at t_a), and by ≤ 9.2 mL on
     any row.
   - E1 is identical on every run. E2 differs on one row of one run: R2 row 11, by one R2 frame.
7. **The face map** has 13 faces, and none is absent on either side.
   - Seven have two represented owners: the layer-47 sides (×2), the internal along-trench faces (band layers and layer
     47, up and down), and row 18's layer-47 downstream face.
   - Three are misplaced: the layer-47 sides' contact share and the bottom, both placed in the band layers.
   - Row 18's downstream faces are external on the represented side.
   - P9 predicted only the layer-47 sides twice and missed (§6).

**Predictions:** P1, P2, P3, P4, P6, P7, P8 and P11 hit; **P5, P9 and P10 miss**.

## 1. B: the build and the tests (`W4b2a_B.json`)

**Built (`556eb57`):**
- `parflow/cases/w4b2a.py` holds the contract's arithmetic (pure functions), the archive readers, the comparison, the
  contract and its reading, and the three stages.
- `network/tests/test_w4b2a.py` has 24 tests, listed in prereg §3.1 and deviation 1.
  - It ends with an end-to-end test: the real represented baseline on K_fo, a fake resolved run, then `compared`,
    `contract` and `contract_reading`.
  - That test's contract had no empty set in it.
- While writing the tests, I fixed four fixture errors of mine before B ran. None was in the code under test:
  - the T_A assertion, now an assignment;
  - column 24 made hydrostatic;
  - the closed-row y;
  - P9_PREDICTED's external ids.

**The reading: passed as registered on its first reading (P1 hit).**

| suite | passed | failed | skipped | rc |
|---|---|---|---|---|
| U (`test_w4b2a.py`) | 24 | 0 | 0 | 0 |
| network | 549 | 0 | 2 | 0 |
| cases | 207 | 0 | 0 | 0 |

- The network suite's two skips are the registered xfails, which junit counts as skipped:
  `test_v1c_a2_weakest_rung_registered_failure` and `test_band_mapping_preserves_hydrostatic_equilibrium`.
- 549 = W4b-2r's integration count of 525, plus the 24 U tests, which live in `network/tests`.
- B took 2378 s (the network suite).

## 2. A: the identities (`W4b2a_A.json`; A took 16.2 s)

| gate | result |
|---|---|
| A-I1 (the registered values reproduce) | **pass**. Represented: 1598 values. Resolved: 1049 per run (R1, R2, R3). `W4b2r_review.json`'s budget: 499 values. All max \|Δ\| 0.0, 0 mismatches. Events and onsets exact. The review JSON has two fields that E does not (`a_neg_sub`, `a_pos_sub`), reported only. |
| A-I2 (the coefficient) | **pass**. n_f = 0.31666982035979285 from the constructed chain, Δ 0.0. The fill's N_F = 0.384999048236227, a ratio of 0.82252. |
| A-I3 (the network balance) | **pass**. Max \|Δ\| 5.21e-14 m³ over 106 chunks × 19 segments, which is the solver's own residual (5.21e-14). |
| A-I4 (the directional books) | **pass**. 1.65e-16 m³. The placement closes to 1.64e-16 m³ (reported). No negative placements, and no reversals in the books. |

**The represented checks:**
- the pending is keyed by segments 0–18, and each segment's sump is its row's cell;
- spill, O and R are 0.0 at every chunk;
- the per-row T is complete;
- E1 under the bottom extrapolation is the registered functional (`E1_is_registered` true on R1–R3);
- the resolved row closures sum to G-R3 to ≤ 1.0e-15 m³.

## 3. The baseline (§3.3; measured, not gated)

### 3.1 Inventories (§2.2)

**Totals over rows 0–18.**
- Depth is in mm, as the mean over rows.
- P and W are the physical incremental fill water. V and F are the free water.
- Resolved F is on the registered bottom extrapolation; "cross" is the zero crossing.

| e (d) | depth rep | R1 | R2 | R3 | R3 (cross) | P rep | W R1 | W R2 | W R3 | V rep | F R1 | F R2 | F R3 | F R3 (cross) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.083328 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 23.41 | 27.32 | 27.17 | 27.02 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| 0.124992 | 3.62 | 0.00 | 0.00 | 0.00 | 0.00 | 25.06 | 34.61 | 34.47 | 34.34 | 1.09 | 0.00 | 0.00 | 0.00 | 0.00 |
| 0.166656 | 97.62 | 17.69 | 15.80 | 14.43 | 14.43 | 62.99 | 55.76 | 55.16 | 54.73 | 29.37 | 6.47 | 5.78 | 5.28 | 5.28 |
| 0.208320 | 169.79 | 139.19 | 136.99 | 135.64 | 135.87 | 89.48 | 89.28 | 88.69 | 88.33 | 51.08 | 50.91 | 50.10 | 49.61 | 49.70 |
| 0.249984 | 180.11 | 171.57 | 171.19 | 170.96 | 171.35 | 94.54 | 97.61 | 97.51 | 97.45 | 54.18 | 62.75 | 62.61 | 62.53 | 62.67 |
| 0.291650 | 101.72 | 53.87 | 53.42 | 53.26 | 53.29 | 50.62 | 61.63 | 61.49 | 61.44 | 30.60 | 19.70 | 19.54 | 19.48 | 19.49 |
| 0.333316 | 54.59 | 8.38 | 8.18 | 8.07 | 8.07 | 36.08 | 44.77 | 44.67 | 44.61 | 16.42 | 3.06 | 2.99 | 2.95 | 2.95 |
| 0.374982 | 25.03 | 0.07 | 0.06 | 0.05 | 0.05 | 26.86 | 36.21 | 36.15 | 36.08 | 7.53 | 0.02 | 0.02 | 0.02 | 0.02 |

**The represented P's parts.** P = V + the M26 top cells' gain + their pond + the pending + the sealed cells' gain:

| e (d) | V | top cells | their pond | pending | sealed cells | **P** | W R3 | P − W R3 |
|---|---|---|---|---|---|---|---|---|
| 0.083328 | 0.000 | 20.285 | 1.557 | 1.541 | 0.024 | **23.407** | 27.015 | -3.609 |
| 0.124992 | 1.089 | 20.285 | 1.895 | 1.740 | 0.046 | **25.055** | 34.343 | -9.288 |
| 0.166656 | 29.367 | 20.285 | 6.752 | 6.517 | 0.068 | **62.989** | 54.727 | +8.262 |
| 0.208320 | 51.079 | 20.285 | 9.064 | 8.952 | 0.095 | **89.476** | 88.331 | +1.145 |
| 0.249984 | 54.182 | 20.285 | 10.034 | 9.916 | 0.124 | **94.542** | 97.452 | -2.910 |
| 0.291650 | 30.601 | 19.878 | 0.000 | 0.000 | 0.143 | **50.621** | 61.443 | -10.821 |
| 0.333316 | 16.424 | 19.506 | 0.000 | 0.000 | 0.153 | **36.083** | 44.608 | -8.524 |
| 0.374982 | 7.529 | 19.172 | 0.000 | 0.000 | 0.161 | **26.862** | 36.078 | -9.216 |

- The M26 top cells' gain is constant at 20.285 L from 0.083 d to t_a. After rain-off it falls to 19.172 L.
- The pond and the pending grow to 10.03 and 9.92 L at t_a, and are 0 after rain-off.
- **The resolved strip pond** over rows 0–18 is exactly 0 at every endpoint, on all runs.
  - W4b-2r §5's "0.02 over the fill strip" (`W4b2r_E.json` `pond_strip`, R3 0.016 L at t_a) is the same meter over all
    20 rows.
  - So that pond is on row 19, the outlet reach. The fill system (rows 0–18) holds none.

**Per row at t_a:**

| row | depth rep | depth R3 | R3 (cross) | rep/R3 − 1 | P rep | W R3 | V rep | F R3 |
|---|---|---|---|---|---|---|---|---|
| 0 | 163.81 | 149.33 | 149.49 | +0.097 | 4.094 | 4.805 | 2.594 | 2.875 |
| 1 | 167.78 | 153.32 | 153.51 | +0.094 | 4.358 | 4.870 | 2.657 | 2.951 |
| 2 | 171.58 | 157.20 | 157.44 | +0.091 | 4.576 | 4.932 | 2.717 | 3.026 |
| 3 | 175.09 | 160.90 | 161.20 | +0.088 | 4.752 | 4.989 | 2.772 | 3.097 |
| 4 | 178.24 | 164.32 | 164.69 | +0.085 | 4.891 | 5.040 | 2.822 | 3.163 |
| 5 | 180.97 | 167.44 | 167.85 | +0.081 | 4.998 | 5.085 | 2.865 | 3.223 |
| 6 | 183.24 | 170.22 | 170.64 | +0.076 | 5.082 | 5.124 | 2.901 | 3.277 |
| 7 | 185.07 | 172.64 | 173.07 | +0.072 | 5.143 | 5.157 | 2.930 | 3.323 |
| 8 | 186.45 | 174.69 | 175.14 | +0.067 | 5.190 | 5.185 | 2.952 | 3.363 |
| 9 | 187.37 | 176.38 | 176.83 | +0.062 | 5.220 | 5.208 | 2.967 | 3.395 |
| 10 | 187.80 | 177.71 | 178.16 | +0.057 | 5.235 | 5.226 | 2.974 | 3.421 |
| 11 | 187.75 | 178.66 | 179.11 | +0.051 | 5.239 | 5.238 | 2.973 | 3.439 |
| 12 | 187.19 | 179.25 | 179.70 | +0.044 | 5.233 | 5.246 | 2.964 | 3.450 |
| 13 | 186.10 | 179.46 | 179.92 | +0.037 | 5.216 | 5.249 | 2.947 | 3.455 |
| 14 | 184.47 | 179.28 | 179.75 | +0.029 | 5.184 | 5.247 | 2.921 | 3.451 |
| 15 | 182.25 | 178.71 | 179.19 | +0.020 | 5.144 | 5.240 | 2.886 | 3.440 |
| 16 | 179.41 | 177.74 | 178.22 | +0.009 | 5.089 | 5.227 | 2.841 | 3.422 |
| 17 | 175.87 | 176.36 | 176.81 | -0.003 | 5.022 | 5.208 | 2.785 | 3.395 |
| 18 | 171.58 | 174.63 | 174.87 | -0.017 | 4.877 | 5.175 | 2.717 | 3.362 |

- **P7:** P < W on 15 of 19 rows; P ≥ W on rows 8–11 (by ≤ 0.012 L).
- **P8:** the depth is within 10 % on all 19 rows. It is high upstream (row 0 +9.7 %) and low at the outlet (row 18
  −1.7 %). The total is +5.3 % against R3 and +5.0 % against R1 (the review's re-expression).

**Per row at t_b:**

| row | depth rep | depth R3 | R3 (cross) | rep/R3 − 1 | P rep | W R3 | V rep | F R3 |
|---|---|---|---|---|---|---|---|---|
| 0 | 0.00 | 0.00 | 0.00 | — | 1.016 | 1.523 | 0.000 | 0.000 |
| 1 | 0.00 | 0.00 | 0.00 | — | 1.017 | 1.574 | 0.000 | 0.000 |
| 2 | 0.23 | 0.00 | 0.00 | — | 1.021 | 1.620 | 0.004 | 0.000 |
| 3 | 3.21 | 0.00 | 0.00 | — | 1.068 | 1.661 | 0.051 | 0.000 |
| 4 | 6.56 | 0.00 | 0.00 | — | 1.122 | 1.701 | 0.104 | 0.000 |
| 5 | 9.95 | 0.00 | 0.00 | — | 1.176 | 1.738 | 0.158 | 0.000 |
| 6 | 13.38 | 0.00 | 0.00 | — | 1.231 | 1.775 | 0.212 | 0.000 |
| 7 | 16.85 | 0.00 | 0.00 | — | 1.286 | 1.812 | 0.267 | 0.000 |
| 8 | 20.35 | 0.00 | 0.00 | — | 1.342 | 1.849 | 0.322 | 0.000 |
| 9 | 23.89 | 0.00 | 0.00 | — | 1.398 | 1.886 | 0.378 | 0.000 |
| 10 | 27.47 | 0.00 | 0.00 | — | 1.455 | 1.925 | 0.435 | 0.000 |
| 11 | 31.08 | 0.00 | 0.00 | — | 1.513 | 1.965 | 0.492 | 0.000 |
| 12 | 34.74 | 0.00 | 0.00 | — | 1.571 | 2.007 | 0.550 | 0.000 |
| 13 | 38.44 | 0.00 | 0.00 | — | 1.630 | 2.051 | 0.609 | 0.000 |
| 14 | 42.18 | 0.00 | 0.00 | — | 1.690 | 2.097 | 0.668 | 0.000 |
| 15 | 45.98 | 0.00 | 0.00 | — | 1.750 | 2.146 | 0.728 | 0.000 |
| 16 | 49.82 | 0.00 | 0.00 | — | 1.810 | 2.197 | 0.789 | 0.000 |
| 17 | 53.71 | 0.00 | 0.00 | — | 1.866 | 2.250 | 0.850 | 0.000 |
| 18 | 57.65 | 1.03 | 1.03 | +54.959 | 1.901 | 2.301 | 0.913 | 0.020 |

### 3.2 Intake (§2.3)

| e (d) | T rep | T R1 | T R2 | T R3 | rep/R3 − 1 | L rep | L R1 | L R2 | L R3 | rain on the strip | s R3 | I rep |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.083328 | 36.61 | 41.21 | 41.14 | 41.10 | -0.109 | -2.97 | 1.63 | 1.56 | 1.52 | 39.58 | 39.58 | 13.20 |
| 0.124992 | 56.45 | 67.19 | 67.03 | 66.92 | -0.157 | -2.92 | 7.82 | 7.65 | 7.55 | 59.37 | 59.37 | 32.48 |
| 0.166656 | 115.37 | 125.47 | 123.96 | 123.20 | -0.064 | 36.20 | 46.31 | 44.80 | 44.04 | 79.16 | 91.39 | 81.74 |
| 0.208320 | 213.60 | 218.52 | 216.44 | 215.38 | -0.008 | 114.64 | 119.57 | 117.49 | 116.43 | 98.95 | 155.68 | 175.20 |
| 0.249984 | 330.27 | 325.13 | 322.75 | 321.59 | +0.027 | 211.53 | 206.39 | 204.01 | 202.84 | 118.74 | 239.67 | 289.91 |
| 0.291650 | 330.07 | 328.42 | 326.16 | 324.88 | +0.016 | 211.32 | 209.68 | 207.42 | 206.14 | 118.74 | 239.68 | 310.05 |
| 0.333316 | 329.71 | 330.19 | 327.93 | 326.65 | +0.009 | 210.96 | 211.44 | 209.18 | 207.90 | 118.74 | 239.68 | 310.05 |
| 0.374982 | 329.38 | 331.32 | 329.06 | 327.77 | +0.005 | 210.64 | 212.58 | 210.31 | 209.03 | 118.74 | 239.68 | 310.05 |

**Definitions.**
- T is the fill system's total intake: rep T = ΔP + A + link; resolved T = s + |a⁻|.
- L is the lateral intake: rep L = T − rain on the top cells; resolved L = s − rain on the strip + |a⁻| (deviation 1 (e)).
- s is the resolved top intake. I is the represented network's delivery.
- The represented top intake is absent: it is not separable from L.

**What it shows.**
- **P3 hit:** T at t_a is +2.7 % against R3 (+1.6 % against R1).
- **Early T is low:** −11 % at 0.083 d and −16 % at 0.125 d.
- **The represented L is negative at 0.083 and 0.125 d** (−2.97, −2.92 L). The fill system takes less than the rain on
  its top cells, and the rest leaves laterally. The resolved L is the gross in from the soil (+1.52, +7.55 L).
- **After t_a the represented T falls by 0.9 L,** as the top cells drain laterally. The resolved T rises by 6.2 L.

### 3.3 The exchange (§2.3)

| e (d) | A rep | a R1 | a R2 | a R3 | gross out rep | R1 | R2 | R3 | gross in rep | R1 | R2 | R3 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.083328 | 13.20 | 12.15 | 12.01 | 11.88 | 13.20 | 13.78 | 13.57 | 13.40 | 0.00 | -1.63 | -1.56 | -1.52 |
| 0.124992 | 31.39 | 22.74 | 22.61 | 22.47 | 31.39 | 30.56 | 30.26 | 30.02 | 0.00 | -7.82 | -7.65 | -7.55 |
| 0.166656 | 52.38 | 31.07 | 30.66 | 30.40 | 52.38 | 63.91 | 62.83 | 62.22 | 0.00 | -32.84 | -32.17 | -31.82 |
| 0.208320 | 94.14 | 57.89 | 57.25 | 56.91 | 94.14 | 118.44 | 117.25 | 116.61 | 0.00 | -60.55 | -60.00 | -59.70 |
| 0.249984 | 139.47 | 87.24 | 86.84 | 86.61 | 139.47 | 169.85 | 169.02 | 168.52 | 0.00 | -82.60 | -82.18 | -81.92 |
| 0.291650 | 168.29 | 117.22 | 116.93 | 116.74 | 168.29 | 203.10 | 202.41 | 201.94 | 0.00 | -85.88 | -85.48 | -85.20 |
| 0.333316 | 182.47 | 132.74 | 132.45 | 132.22 | 182.47 | 220.38 | 219.69 | 219.19 | 0.00 | -87.64 | -87.24 | -86.96 |
| 0.374982 | 191.36 | 140.05 | 139.74 | 139.48 | 191.36 | 228.83 | 228.12 | 227.57 | 0.00 | -88.78 | -88.37 | -88.09 |

- The represented gross in is 0.00 at every endpoint: the contact never takes water from the soil.
- The gross out is −17 % at t_a (−16 % at t_b) against R3.
- The net A is +61 % at t_a against R3.
- Interpretation: §0 item 2.

### 3.4 Downstream (reported, not compared)

| e (d) | Q rep (leaves the model) | y18 R1 | y18 R2 | y18 R3 | reach R3: ΔW | s (top) | a (exchange) | y_out (y = 4 m) | closure |
|---|---|---|---|---|---|---|---|---|---|
| 0.083328 | 0.00 | 0.82 | 0.80 | 0.79 | 1.805 | 2.083 | 1.068 | 0.000 | 0.003 |
| 0.124992 | 0.00 | 2.76 | 2.71 | 2.67 | 2.760 | 3.125 | 3.040 | 0.000 | 0.002 |
| 0.166656 | 0.00 | 6.38 | 6.31 | 6.27 | 4.807 | 4.166 | 5.624 | 0.000 | -0.002 |
| 0.208320 | 29.98 | 11.33 | 10.67 | 10.43 | 6.016 | 4.244 | 8.669 | 0.000 | 0.008 |
| 0.249984 | 96.26 | 58.29 | 56.44 | 55.71 | 6.016 | -37.666 | 12.037 | 0.000 | 0.008 |
| 0.291650 | 111.15 | 64.26 | 62.46 | 61.60 | 5.499 | -41.224 | 14.886 | 0.000 | 0.010 |
| 0.333316 | 111.15 | 65.57 | 63.78 | 62.92 | 4.739 | -41.224 | 16.961 | 0.000 | 0.009 |
| 0.374982 | 111.15 | 66.83 | 65.04 | 64.17 | 4.280 | -41.224 | 18.675 | 0.000 | 0.008 |

- The represented Q starts after 0.167 d and leaves the model.
- The resolved y_18 starts from the first endpoint and enters the toe reach (row 19).
- The reach discharges upward: s is the reach's top intake, negative here. The y = 4 m seepage face carries 0.000 L at
  every endpoint, as W4b-2r §6 found.
- The reach closes to 0.008 L.

### 3.5 Control volumes (§2.1, §2.3; residuals, sign in − out − ΔS on the domain and soil, ΔS − (in − out) on the fill)

| e (d) | rep fill system (network books) | rep T identity | rep soil | rep domain | rep host ledger (rows) | fill R1 | fill R2 | fill R3 | domain R1 | domain R2 | domain R3 | soil R3 | boundary faces R3 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.083328 | -8.7e-13 | 0.0e+00 | -5.748 | -5.748 | -5.670 | 0.720 | 0.403 | 0.103 | -9.195 | -4.753 | -0.879 | -0.773 | 0.000 |
| 0.124992 | -1.8e-12 | -3.5e-15 | -9.084 | -9.084 | -8.983 | 0.738 | 0.415 | 0.115 | -11.057 | -5.712 | -1.292 | -1.175 | 0.000 |
| 0.166656 | -1.8e-12 | -1.4e-14 | -11.706 | -11.706 | -11.589 | 0.586 | 0.338 | 0.008 | -11.992 | -5.889 | -1.433 | -1.426 | 0.000 |
| 0.208320 | 3.1e-12 | -1.4e-14 | -13.734 | -13.734 | -13.598 | 0.526 | 0.175 | -0.007 | -13.152 | -5.683 | -1.535 | -1.534 | 0.000 |
| 0.249984 | 2.6e-11 | 2.8e-14 | -16.075 | -16.075 | -15.922 | 0.613 | 0.218 | 0.102 | -14.190 | -6.212 | -1.720 | -1.610 | 0.000 |
| 0.291650 | 2.6e-11 | -1.0e-13 | -16.147 | -16.147 | -15.983 | 0.574 | 0.207 | 0.095 | -14.291 | -6.254 | -1.805 | -1.701 | 0.000 |
| 0.333316 | 2.6e-11 | 4.2e-14 | -16.300 | -16.300 | -16.128 | 0.545 | 0.211 | 0.064 | -14.390 | -6.305 | -1.881 | -1.808 | 0.000 |
| 0.374982 | 2.6e-11 | -6.9e-14 | -16.334 | -16.334 | -16.154 | 0.547 | 0.242 | 0.050 | -14.437 | -6.328 | -1.925 | -1.867 | 0.000 |

- **The represented fill system** closes on the network books (≤ 2.6e-11 L). T's defining identity holds to ≤ 1.0e-13
  L. So the represented residual is the host's.
  - Its domain residual (−16.075 L at t_a) equals W4b-2r's `posthoc_host_resid.txt` "host resid_ss" (−16.07).
  - The host ledger's own rows (−15.922) omit Ss.
  - `subsurf_out` is 0.000 at every endpoint.
- **The resolved fill closure** is R3 ≤ 0.115 L and R1 ≤ 0.738 L. The outlet reach closes to ≤ 0.010 L (R3).
- **The resolved subsurface boundary faces** (y = 0, y = 4 m, z = 0) carry 0.000 L on every run.
- **The domain residuals at t_a:** R1 −14.19, R2 −6.21, R3 −1.72 L, against the represented −16.08 L.

### 3.6 Events and brackets (§2.4)

**Thresholds.**
- Represented, on V with n_f,rep: E1 = 1.583e-5 m³, E2 = 4.948e-4 m³ per row.
- Resolved, on F with N_F, under each reconstruction.

**Quanta.**
- The represented chunk is 0.003472 d near onset, so a represented event time is late by < 1 chunk. At the depletion
  events (after rain-off) the chunk is 0.020833 d.
- The resolved frame interval is 0.000694 d (R1, R3) and 0.000347 d (R2).

| row | rep E1 on | rep E2 on | rep width | R3 E1 on | R3 E2 on | R3 width | rep E2 dep | rep E1 dep | R3 E2 dep | R3 E1 dep |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 0.121520 | 0.159712 | 0.038192 | 0.176378 | 0.188877 | 0.012499 | 0.333316 | 0.374982 | 0.286095 | 0.305886 |
| 1 | 0.118048 | 0.156240 | 0.038192 | 0.173600 | 0.187488 | 0.013888 | 0.333316 | 0.374982 | 0.288178 | 0.309358 |
| 2 | 0.118048 | 0.156240 | 0.038192 | 0.170822 | 0.185405 | 0.014582 | 0.333316 | 0.374982 | 0.290261 | 0.312483 |
| 3 | 0.114576 | 0.152768 | 0.038192 | 0.168045 | 0.183322 | 0.015277 | 0.354149 | open | 0.292344 | 0.315608 |
| 4 | 0.114576 | 0.152768 | 0.038192 | 0.165267 | 0.181933 | 0.016666 | 0.354149 | open | 0.294775 | 0.318733 |
| 5 | 0.114576 | 0.149296 | 0.034720 | 0.163184 | 0.179850 | 0.016666 | 0.354149 | open | 0.296858 | 0.322205 |
| 6 | 0.114576 | 0.149296 | 0.034720 | 0.161795 | 0.177766 | 0.015971 | 0.354149 | open | 0.298942 | 0.325330 |
| 7 | 0.114576 | 0.149296 | 0.034720 | 0.160406 | 0.176378 | 0.015971 | 0.354149 | open | 0.301372 | 0.328802 |
| 8 | 0.114576 | 0.149296 | 0.034720 | 0.159712 | 0.174989 | 0.015277 | 0.374982 | open | 0.303803 | 0.331927 |
| 9 | 0.114576 | 0.145824 | 0.031248 | 0.159018 | 0.173600 | 0.014582 | 0.374982 | open | 0.306233 | 0.335399 |
| 10 | 0.114576 | 0.145824 | 0.031248 | 0.158323 | 0.172906 | 0.014582 | 0.374982 | open | 0.308664 | 0.338871 |
| 11 | 0.114576 | 0.145824 | 0.031248 | 0.158323 | 0.172211 | 0.013888 | 0.374982 | open | 0.311094 | 0.342344 |
| 12 | 0.114576 | 0.145824 | 0.031248 | 0.157629 | 0.170822 | 0.013194 | open | open | 0.313872 | 0.346163 |
| 13 | 0.114576 | 0.145824 | 0.031248 | 0.157629 | 0.170128 | 0.012499 | open | open | 0.316650 | 0.349982 |
| 14 | 0.114576 | 0.145824 | 0.031248 | 0.158323 | 0.169434 | 0.011110 | open | open | 0.319427 | 0.354496 |
| 15 | 0.114576 | 0.145824 | 0.031248 | 0.158323 | 0.168739 | 0.010416 | open | open | 0.322552 | 0.359010 |
| 16 | 0.114576 | 0.142352 | 0.027776 | 0.158323 | 0.168045 | 0.009722 | open | open | 0.325677 | 0.364218 |
| 17 | 0.118048 | 0.142352 | 0.024304 | 0.158323 | 0.167350 | 0.009027 | open | open | 0.328802 | 0.369427 |
| 18 | 0.118048 | 0.142352 | 0.024304 | 0.157629 | 0.166656 | 0.009027 | open | open | 0.331927 | open |

**Median-row widths (P4, P5):** represented 0.031248 d; R3 0.013888 d.

**The represented onsets:**
- E1 at 0.114576–0.121520 d (14 rows, 3–16, in the same chunk);
- E2 at 0.142352–0.159712 d.

**R3's onsets:**
- E1 at 0.157629–0.176378 d;
- E2 at 0.166656–0.188877 d.

**Post hoc, not registered (`posthoc_onset_brackets.txt`).** On all 19 rows the represented E2 time is earlier than the
resolved E1 time:
- by ≥ 0.010416 d against R3 (row 8);
- ≥ 0.008333 d against R1;
- ≥ 0.009374 d against R2.

That is 3 represented chunks, or 15 R3 frames. On every row the represented fill reaches 31.25 mm before the resolved one reaches
1 mm.

**Resolved E2 by column (R3).**
- At the row-level E2 time, 2 of the 4 columns have p_b ≥ 0 on 18 rows, and all 4 on row 11.
- All four follow within one frame (≤ 0.000694 d).

### 3.7 The reconstruction (§2.4)

| run | max ΔF over rows 0–18 (L) | at t (d) | max ΔF per row (mL) | frames that differ | first / last (d) | E1 same | E2 onset rows that differ | E2 depletion rows that differ | fill closure − G-R3 (m³) |
|---|---|---|---|---|---|---|---|---|---|
| R1 | 0.142 | 0.249984 | 9.15 | 366 / 721 | 0.164573 / 0.334010 | True | none | none | 2.1e-16 |
| R2 | 0.142 | 0.249984 | 9.13 | 727 / 1441 | 0.165267 / 0.333663 | True | [11] | none | 1.0e-15 |
| R3 | 0.141 | 0.249984 | 9.12 | 362 / 721 | 0.165962 / 0.333316 | True | none | none | 2.3e-16 |

- **P6 hit:** max |ΔF| 0.142 L ≤ 0.5 L.
- The frames that differ run from 0.1646 d to 0.3340 d (R1). Outside that span the two rules agree on every column.
- The depth difference at t_a is 0.39 mm in the mean (R3: 171.35 against 170.96).
- The one E2 row that differs (R2 row 11) moves by one R2 frame: 0.1711696 → 0.1708224 d.

### 3.8 The face map (§2.5)

| face | layers | rows | area (m²) | resolved owner | represented owners | status | placement |
|---|---|---|---|---|---|---|---|
| side_xm_band | 43-46 | 0-18 | 0.05 | the fill | soil x-face at x = 1.375 m (velx[k, j, 22]), layers 43-46 | the lumped contact's side share: its exchange placed in (43-46, j, 5), half the total, by the wet / dry thickness weights | once | in place (the band layers, by the contact's thickness weights) |
| side_xp_band | 43-46 | 0-18 | 0.05 | the fill | soil x-face at x = 1.625 m (velx[k, j, 26]), layers 43-46 | the lumped contact's side share: its exchange placed in (43-46, j, 7), half the total, by the wet / dry thickness weights | once | in place (the band layers, by the contact's thickness weights) |
| side_xm_L47 | 47 | 0-18 | 0.0125 | the fill | soil x-face at x = 1.375 m, layer 47 | the lumped contact's perimeter share (2D + w includes the layer-47 sides, wet or dry), placed in the band layers 43-46; the M26 top cell's host x-face (47, j, 5 | 6), FBx 1 (open) | twice | misplaced (the contact's share, in the band layers 43-46); the host face in place |
| side_xp_L47 | 47 | 0-18 | 0.0125 | the fill | soil x-face at x = 1.625 m, layer 47 | the lumped contact's perimeter share (2D + w includes the layer-47 sides, wet or dry), placed in the band layers 43-46; the M26 top cell's host x-face (47, j, 6 | 7), FBx 1 (open) | twice | misplaced (the contact's share, in the band layers 43-46); the host face in place |
| bottom | below 43 | 0-18 | 0.05 | the fill | soil z-face below layer 43 (velz[43, j, 22:26]) | the lumped contact's perimeter share w (in the wet part whenever supplied), placed laterally in the band layers 43-46 of (j, 5) and (j, 7) | once | misplaced (laterally, in the band layers; not below the footprint) |
| top | land surface | 0-18 | 0.05 | the land surface over the fill cells (velz[48, j, 22:26]) and the strip's pond | the M26 top cell (47, j, 6)'s land surface: rain, its pond, overland; the capture sink in the top cell -> pending -> the network | once | in place |
| up_row0 | 43-47 | 0 | 0.078125 | the domain's y = 0 face at the fill (FluxConst 0; vely[43:48, 0, 22:26]) | — | no flow on both | no flow on both |
| up_band | 43-46 | 1-18 | 0.0625 | the fill | fill y-face j-1 | j (vely[43:47, j, 22:26]) | the network link j-1 -> j (Darcy through the upwind wetted section; the channel spans layers 43-47); the sealed strip's host y-face (43-46, j-1 | j, 6), FBy 1 (open between two sealed cells) | twice | in place |
| up_L47 | 47 | 1-18 | 0.015625 | the fill | fill y-face j-1 | j, layer 47 | the network link j-1 -> j (its section spans layer 47); the M26 top cells' host y-face (47, j-1 | j, 6), FBy 1 (open) | twice | in place |
| down_band | 43-46 | 0-17 | 0.0625 | the fill | fill y-face j | j+1 (vely[43:47, j+1, 22:26]) | the network link j -> j+1 (Darcy through the upwind wetted section; the channel spans layers 43-47); the sealed strip's host y-face (43-46, j | j+1, 6), FBy 1 (open between two sealed cells) | twice | in place |
| down_L47 | 47 | 0-17 | 0.015625 | the fill | fill y-face j | j+1, layer 47 | the network link j -> j+1 (its section spans layer 47); the M26 top cells' host y-face (47, j | j+1, 6), FBy 1 (open) | twice | in place |
| down_band_row18 | 43-46 | 18 | 0.0625 | the fill | toe-fill y-face 18 | 19 (vely[43:47, 19, 22:26]): internal, into the outlet reach | the network outlet (FreeOutfall at segment 18: K_f A_w (h - z_out) / L_end); Q leaves the model | once | an external boundary (the resolved transfer is internal, into the toe fill) |
| down_L47_row18 | 47 | 18 | 0.015625 | the fill | toe-fill y-face 18 | 19, layer 47: internal | the network outlet (its section spans layer 47); Q leaves the model; the M26 top cell's host y-face (47, 18 | 19, 6), FBy 1 (open), into the toe row's soil cell | twice | the outlet part an external boundary; the host part into the toe soil |

**Found** (`W4b2a_A.json` `face_findings`):
- **twice:** side_xm_L47, side_xp_L47, up_band, up_L47, down_band, down_L47, down_L47_row18;
- **misplaced:** side_xm_L47, side_xp_L47, bottom;
- **external:** down_band_row18, down_L47_row18;
- **absent:** none.

The area identities pass. The candidate contact's constraints (each face one owner, specified and not built) are in each
row's `candidate` in the JSON.

### 3.9 Readability (§2.6, deviation 1 (d))

**The counts over 1360 compared items** (8 endpoints, totals and per row, plus the event rows and summaries):
- 996 readable;
- 341 sensitive (on state 199, conservation 121, bracketing 57, reconstruction 2);
- 23 undefined. These are the rows that do not deplete on the represented side: E1 on 16 rows, E2 on 7.

| quantity | level | category | n |
|---|---|---|---|
| A_net | per row | readable | 152 |
| A_net | total | readable | 4 |
| A_net | total | sensitive on conservation | 4 |
| E1_depletion | per row | sensitive on bracketing | 3 |
| E1_depletion | per row | undefined | 16 |
| E1_onset | per row | sensitive on bracketing | 19 |
| E1_onset_first | total | sensitive on bracketing | 1 |
| E1_onset_median | total | sensitive on bracketing | 1 |
| E2_depletion | per row | sensitive on bracketing | 12 |
| E2_depletion | per row | undefined | 7 |
| E2_onset | per row | sensitive on bracketing | 19 |
| E2_onset_first | total | sensitive on bracketing | 1 |
| E2_onset_median | total | sensitive on bracketing | 1 |
| L | per row | readable | 89 |
| L | per row | sensitive on state | 63 |
| L | total | sensitive on conservation | 3 |
| L | total | sensitive on state, conservation | 5 |
| P | per row | readable | 134 |
| P | per row | sensitive on state | 11 |
| P | per row | sensitive on state, conservation | 7 |
| P | total | sensitive on conservation | 7 |
| P | total | sensitive on state, conservation | 1 |
| T | per row | readable | 89 |
| T | per row | sensitive on state | 63 |
| T | total | sensitive on conservation | 3 |
| T | total | sensitive on state, conservation | 5 |
| V_F | per row | readable | 123 |
| V_F | per row | sensitive on conservation | 22 |
| V_F | per row | sensitive on state | 6 |
| V_F | per row | sensitive on state, reconstruction | 1 |
| V_F | total | sensitive on conservation | 7 |
| V_F | total | sensitive on state, conservation | 1 |
| depth_mean_mm | total | sensitive on conservation | 8 |
| depth_mm | per row | readable | 129 |
| depth_mm | per row | sensitive on conservation | 22 |
| depth_mm | per row | sensitive on state, reconstruction, conservation | 1 |
| gross_in | per row | readable | 152 |
| gross_in | total | readable | 5 |
| gross_in | total | sensitive on conservation | 3 |
| gross_out | per row | readable | 119 |
| gross_out | per row | sensitive on state | 19 |
| gross_out | per row | sensitive on state, conservation | 14 |
| gross_out | total | sensitive on conservation | 6 |
| gross_out | total | sensitive on state, conservation | 2 |

**Totals at t_a, t_b and the event summaries:**

| quantity | e | rep | R3 | δ | state | reconstruction | bracketing | conservation | category |
|---|---|---|---|---|---|---|---|---|---|
| depth_mean_mm (mm) | 0.249984 | 180.1 | 171 | 9.146 | 0.6078 | 0.3863 | n/a | 53.43 | sensitive on conservation |
| P (L) | 0.249984 | 94.54 | 97.45 | 2.91 | 0.1549 | n/a | n/a | 16.07 | sensitive on conservation |
| V_F (L) | 0.249984 | 54.18 | 62.53 | 8.346 | 0.2223 | 0.1413 | n/a | 16.07 | sensitive on conservation |
| A_net (L) | 0.249984 | 139.5 | 86.61 | 52.86 | 0.6377 | n/a | n/a | 16.07 | readable |
| gross_out (L) | 0.249984 | 139.5 | 168.5 | 29.05 | 1.326 | n/a | n/a | 16.07 | sensitive on conservation |
| gross_in (L) | 0.249984 | 0 | -81.92 | 81.92 | 0.6882 | n/a | n/a | 16.07 | readable |
| T (L) | 0.249984 | 330.3 | 321.6 | 8.688 | 3.543 | n/a | n/a | 16.07 | sensitive on state, conservation |
| L (L) | 0.249984 | 211.5 | 202.8 | 8.688 | 3.543 | n/a | n/a | 16.07 | sensitive on state, conservation |
| depth_mean_mm (mm) | 0.374982 | 25.03 | 0.05422 | 24.97 | 0.01347 | 0 | n/a | 54.3 | sensitive on conservation |
| P (L) | 0.374982 | 26.86 | 36.08 | 9.216 | 0.1364 | n/a | n/a | 16.33 | sensitive on conservation |
| V_F (L) | 0.374982 | 7.529 | 0.01983 | 7.509 | 0.004927 | 0 | n/a | 16.33 | sensitive on conservation |
| A_net (L) | 0.374982 | 191.4 | 139.5 | 51.88 | 0.5662 | n/a | n/a | 16.33 | readable |
| gross_out (L) | 0.374982 | 191.4 | 227.6 | 36.21 | 1.254 | n/a | n/a | 16.33 | sensitive on conservation |
| gross_in (L) | 0.374982 | 0 | -88.09 | 88.09 | 0.6876 | n/a | n/a | 16.33 | readable |
| T (L) | 0.374982 | 329.4 | 327.8 | 1.606 | 3.547 | n/a | n/a | 16.33 | sensitive on state, conservation |
| L (L) | 0.374982 | 210.6 | 209 | 1.606 | 3.547 | n/a | n/a | 16.33 | sensitive on state, conservation |
| E1_onset_first (d) | — | 0.1146 | 0.1576 | 0.04305 | 0.001389 | 0 | 0.03125 | n/a | sensitive on bracketing |
| E1_onset_median (d) | — | 0.1146 | 0.159 | 0.04444 | 0.002083 | 0 | 0.03125 | n/a | sensitive on bracketing |
| E2_onset_first (d) | — | 0.1424 | 0.1667 | 0.0243 | 0.001389 | 0 | 0.03125 | n/a | sensitive on bracketing |
| E2_onset_median (d) | — | 0.1458 | 0.1736 | 0.02778 | 0.001389 | 0 | 0.03125 | n/a | sensitive on bracketing |

- **The conservation term on totals is the represented domain residual** (16.07 L at t_a; 53.4 mm as a depth over the
  fill footprint).
  - The registered rule assigns all of it to the fill comparison. That is an upper bound.
  - The state term reaches 3.5 L on T and L (R1 against R3).
- **On the event times, bracketing dominates.** The represented onset bracket is 0.031 d, and the state term is ≤
  0.0021 d.

## 4. The contract reading (§3.4)

**As registered: "incomplete", on "term 2.4 the reconstruction (res)"** (`W4b2a_gates.json`).

**Why it fails:**
- `contract_reading` requires every term to be defined. Its helper `_finite_tree` returns false for an empty list or
  dict.
- The resolved reconstruction term carries `E2_onset_rows_differ` and `E2_depletion_rows_differ` per run. These are
  empty on R1 (both), R2 (depletion) and R3 (both): no row's E2 differs between the two rules.
- I wrote the rule to catch "nothing computed". It also catches "computed, and the answer is none".
- B's tests exercised the reading on a contract with no empty set.

**Post hoc, not registered (`posthoc_contract_reading.txt`).**
- Those five lists are the only empty containers in the terms' values.
- With an empty container counted as defined and everything else unchanged, the reading is **"complete" on []**.
- Every term of §2.2–§2.5 is defined on both sides or marked absent with its reason. Every control volume carries its
  residual. Every compared item carries its four terms.

**The JSON is not rewritten.** P10 stays a miss.

## 5. Predictions (`W4b2a_gates.json`)

| | registered | measured (`W4b2a_gates.json`) | |
|---|---|---|---|
| P1 | B passes as registered on its first reading | U 24 / 24; network 549 + 2 xfail; cases 207 | hit |
| P2 | A-I1–A-I4 pass | all pass | hit |
| P3 | T at t_a within 10 % of R3's s + \|a⁻\| | 330.27 against 321.59 L: +2.70 % (R1 325.13) | hit |
| P4 | R3's median onset bracket ≥ 0.010 d | 0.013888 d | hit |
| P5 | the represented median bracket ≤ 0.0174 d and narrower than R3's | 0.031248 against 0.013888 d | **miss** (in direction) |
| P6 | \|F_cross − F_reg\| ≤ 0.5 L on every R1 frame | max 0.142 L, at 0.249984 d | hit |
| P7 | P_j < W_j (R3) on ≥ 15 of 19 rows at t_a | 15 rows | hit |
| P8 | depth within 10 % of R3 on ≥ 15 of 19 rows at t_a | 19 rows; in total +5.35 % (R3), +4.98 % (R1) | hit |
| P9 | the face map's found sets exactly as predicted | twice: 7 faces found against 2 predicted; misplaced: 3 against 1; external and absent as predicted (§3.8) | **miss** |
| P10 | the contract reading "complete" | "incomplete" on term 2.4 the reconstruction (res) (§4) | **miss** |
| P11 | A ≤ 10 min | 16.2 s | hit |

**Misses.**
- **P5 missed in direction.** The represented bracket (0.031 d) is wider than the resolved (0.014 d), not narrower.
  - My mechanism took the mean fill rate over 0.125–0.167 d (≈ 36 L/d per row).
  - The represented rows cross 1 mm at 0.115–0.122 d. At 0.125 d the mean depth is only 3.62 mm (V 1.09 L in total),
    so the early part of the bracket fills slowly.
- **P9 missed.** The registration predicted two owners only on the layer-47 sides. The construction facts in deviation
  1 (a), logged before the reading, add five faces with two owners and two misplaced ones:
  - the sealed strip's band cells are open to each other along y;
  - the M26 top cells are open along y, and at row 18 into the toe soil.
  - So the internal along-trench faces have two owners: the network link and the host's open faces. So does row 18's
    layer-47 face.
  - The layer-47 sides are also misplaced, because the contact's perimeter share is in the band layers.
  - Deviation 1 (a) made this miss foreseeable before the reading. P9 was left as registered.
- **P10 missed** on my reader's empty-set rule (§4).

## 6. Registration errors (mine)

1. **The contract reading's empty-set rule** (§4): an empty set counted as undefined. Tests did not cover it.
2. **P5's fill rate** was taken over the wrong interval (§5).
3. **P9** was registered without the construction's face openings (deviation 1 (a)). The registration's F5 described the
   seal and the M26 cells without stating which faces between sealed or top cells stay open.

## 7. What it means, and the decision (prereg §4; Arik's call)

**What the prereg says.**
- §4: "complete" → the reference qualification is registered next: R3 with its step halved. Its error budget is stated
  against this contract's quantities, and the represented host residual is qualified on a common schedule.
- "incomplete" → the missing terms are registered and read first.

**The registered reading is "incomplete"; no term is missing.** The options:
- **(a) (my recommendation)** Proceed on the post hoc "complete". Register the reference qualification next, with the
  empty-set rule fixed tests-first in that package.
  - P10 stays a miss, and no W4b-2a JSON is rewritten.
- **(b)** A W4b-2a §7 deviation 2: fix the rule tests-first and re-run B, A and the summary into a fresh archive (≈ 40
  min, B's network suite).
  - It cannot change any number. The post hoc file shows the outcome.

**What the baseline says to the next two packages:**
- **The reference qualification.**
  - The resolved domain residuals (R1 −14.19, R2 −6.21, R3 −1.72 L at t_a) and the state terms (≤ 3.5 L on T) are what
    the halved step has to bound.
  - The represented host residual (−16.08 L) is now the largest conservation term on every total. It sets the
    total-level readability, unless it is qualified or reduced.
- **The construction package.** The face map gives its constraints:
  - one owner for each of the seven doubly owned faces;
  - the bottom below the footprint, or kept in the lumped perimeter, stated explicitly;
  - one owner for row 18's layer-47 face.

  Until then A and the gross terms compare different bookings (§0 item 2). T, L and P compare the same control volume.

## 8. What is not established

- R3 is not qualified as the reference. Its step sensitivity is the next package.
- The host's own along-trench transfers are not metered: the host flux fields were not archived. Per-row L includes them.
- The represented top intake is not separable from L.
- §0 item 2 is an interpretation: whether the represented L through the M26 cells' open faces is the counterpart of the
  resolved gross in is not metered.
- The represented host residual's cause is not examined.
- Nothing here bears on WL + M34's adequacy. W4b-2r's "disagrees" stands.

## 9. Costs and conduct

- **Times:** B 2378 s, A 16.2 s (P11 hit: ≤ 10 min), the summary < 1 s. No native run. Both stages ran under
  `caffeinate -s -i`.
- **Order:** the prereg (`14ac27a`), then deviation 1 with the code and tests (`556eb57`), then B, A, the summary and
  this record. Each stage refuses to overwrite its JSON.
- **The post hoc files** are new files, read only from `W4b2a_A.json`. No registered JSON was rewritten.
- **No reused code was changed.** No input archive was written.
- **Nothing pushed.**
