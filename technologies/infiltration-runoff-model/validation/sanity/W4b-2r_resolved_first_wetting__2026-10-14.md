# W4b-2r: the resolved first-wetting comparison on the free-outlet dry-loam window (2026-10-14)

**What was registered.**
- **Prereg:** `docs/plans/2026-10-14-W4b-2r-resolved-first-wetting-prereg.md`, committed `5a5a131` before any build or run.
- **§7 deviation 1** was logged in B, before any test or reading: two of my registration errors in the represented
  readers, and readings of text the prereg leaves open. It was committed with the build, `9ccac86`.
- **§7 deviation 2** (conduct: R on battery) was logged after B passed and before R. Commit `623346f`.

**Approval.** Arik, 2026-10-14: "Plesae proceed with step 6", then "proceed; when this round lands please write up recent
results in a md that I can pass to codex for another round of review". The hand-off is a separate file:
`validation/sanity/W4b-2w-2c-2r_review_handoff__2026-10-14.md`.

**The archive:** `~/parflow-runs/w4b2r/`.
- **Stage JSONs:** `W4b2r_B.json`, `W4b2r_R.json`, `W4b2r_E.json`, `W4b2r_gates.json`.
- **Raw runs:** `R1/`, `R2/`, `R3/`, each with `runs/<tag>/` and `summaries/trench_<tag>.npz`.
- **Logs:** `stage_*.log`, `stage_R.power_{start,end}.txt`.
- **After E** (read from the archive, labelled where they appear):
  - `posthoc_overland.txt` (§6);
  - `posthoc_host_resid.txt` (§5, M-S: a registered measured term that E's code omitted);
  - `localisation_gross_intake.txt` (§5, from E's registered bins).
- **Read only:** W4b-2c's `K_fo/` and `W4b2c_K_fo.json`, and the banked reference `~/parflow-runs/trench_v1/`.

Every number below is read from these files. Units: L unless stated (1 L = 1e-3 m³); times in d.

**Label.** W4b-2r. FO only. W4b-2 does not pass and W5-i is not readable; both stand. No earlier gate or reading is
re-read.

**Review.** Codex's review (2026-10-14) is integrated in §12. Corrections are marked in place ("Review 2026-10-14"), with
the original wording kept. **Correction record §12.1:** the represented channel's n_f is 0.316670 (S_eff = S_fo − C_top),
not the fill's 0.384999 that the registration used for both sides. No registered gate, reading or prediction changes.

## 0. The result

**Combined reading (§3.5): "disagrees"**, on:
- T2 (the net exchange), at every readable endpoint, 0.125 d → t_b;
- T3 (the free water), at t_a and every later endpoint;
- T5 (the exchange's depth), at t_a and t_b;
- T6a (the row state at t_b);
- T6b (the depletion times, rows 0–2).

**Unreadable:**
- T1a and T1b (onset), because G-R2 fails at 0.083 d (1.03 % > 1 %);
- T2 and T3 at 0.083 d, for the same reason;
- T3 at 0.167 d (reference spread 1.19 L > ⅓ of the 2 L tolerance).

**Agrees:** T4, the distribution along the trench (D = 0.024 at t_a, 0.029 at t_b).

| gated | at | represented (K_fo) | resolved (R1) | tolerance | σ_ref | readable | within |
|---|---|---|---|---|---|---|---|
| T1a first-row onset | — | 0.11805 | 0.15624 | 0.0191 | 0.0014 | **no** (G-R2 @ 0.083) | no |
| T1b median-row onset | — | 0.11805 | 0.15693 | 0.0192 | 0.0021 | **no** (G-R2 @ 0.083) | no |
| T2 net exchange A | 0.083 | 13.20 | 12.15 | 1.22 | 0.27 | **no** (G-R2) | yes |
| | 0.125 | 31.39 | 22.74 | 2.27 | 0.27 | yes | **no** |
| | 0.167 | 52.38 | 31.07 | 3.11 | 0.67 | yes | **no** |
| | 0.208 | 94.14 | 57.89 | 5.79 | 0.98 | yes | **no** |
| | t_a | 139.47 | 87.24 | 8.72 | 0.64 | yes | **no** |
| | 0.292 | 168.29 | 117.22 | 11.72 | 0.49 | yes | **no** |
| | 0.333 | 182.47 | 132.74 | 13.27 | 0.52 | yes | **no** |
| | t_b | 191.36 | 140.05 | 14.01 | 0.57 | yes | **no** |
| T3 free water ΣV vs ΣF | 0.083 | 0 | 0 | 2.0 | 0 | **no** (G-R2) | yes |
| | 0.125 | 1.09 | 0.00 | 2.0 | 0 | yes | yes |
| | 0.167 | 29.37 | 6.47 | 2.0 | 1.19 | **no** (σ) | no |
| | 0.208 | 51.08 | 50.91 | 5.09 | 1.30 | yes | yes |
| | t_a | 54.18 | 62.75 | 6.28 | 0.22 | yes | **no** |
| | 0.292 | 30.60 | 19.70 | 2.0 | 0.22 | yes | **no** |
| | 0.333 | 16.42 | 3.06 | 2.0 | 0.11 | yes | **no** |
| | t_b | 7.53 | 0.025 | 2.0 | 0.005 | yes | **no** |
| T4 distribution D | t_a / t_b | — | 0.024 / 0.029 | ≤ 0.10 | 4e-4 / 2e-4 | yes | **yes** |
| T5 depth centroid z̄ [m] | t_a | 0.2217 | 0.2944 | 0.0625 | 1e-5 | yes | **no** (Δ 0.073) |
| | t_b | 0.2213 | 0.2964 | 0.0625 | 2e-6 | yes | **no** (Δ 0.075) |
| T6a row state at t_b | t_b | rows 0–2 depleted, 3–18 ponded | rows 0–17 depleted, 18 ponded | ≥ 17 of 19 the same | 0 rows | yes | **no** (4 of 19) |
| T6b depletion time, rows 0 / 1 / 2 | — | 0.3750 / 0.3750 / 0.3750 | 0.3066 / 0.3097 / 0.3128 | 0.026–0.027 | ≤ 7e-4 | yes | **no** (Δ 0.062–0.068) |

The integration-rule differences are all ≤ ⅓ of their tolerances: T2 ≤ 0.27 L, T4 ≤ 6e-5, T5 ≤ 2e-6 m.

*Review 2026-10-14:*
- T3 compares stored volumes. The two sides' coefficients differ (0.316670 against 0.384999), so it is not one depth
  functional. On depth, t_a would fall within 10 % and 0.208 d would not (§12.1).
- T1's represented times are at 1.216 mm of represented depth. At 1 mm the first onset is 0.114576 d (§12.1).

**Predictions:** P1, P4, P7 and P13 hit. P2, P3, P5, P6, P8, P9, P10, P11 and P12 miss. **Two of my registered expectations
were wrong in direction:**
- the resolved trench ponds **later**, not earlier (P3);
- the represented net exchange is **high**, not low (P5).

**The localisation (§5), from the registered measured quantities:**
1. **The resolved fill's matrix water delays its free water.**
   - G_res = 27.3 L by 0.083 d, with no free water yet (W = G). It is 31.8 L at 0.1076 d and 34.9 L at t_a.
   - The represented construction books no such volume (the unbooked fringe, F3). The resolved matrix water is
     1.3–2.4× F3's 20.7 L estimate at saturation, over the endpoints.
   - So the resolved first-row onset is 0.038 d later, despite a 3× larger supply early.
   - *Review 2026-10-14:* narrowed (§12.4).
     - G is the non-free incremental fill storage under this functional: a remainder, not a measured fringe.
     - The represented system books part of it, in M26's top cells (20.29 L) and the pending water.
     - V + top cells + pending is 84.38 against 97.61 L at t_a.
2. **T2's net exchange nets two paths that the constructions book differently.**
   - **The resolved fill:** takes in 82.6 L by t_a laterally from the topsoil through its top two layers' sides (a⁻:
     L47 −67.3, L46 −14.5). It sends out 169.9 L gross, 64 % through its bottom.
   - **The represented network:** takes all its water as supply (I) through the open top cell and the sump. It sends out
     139.5 L, all into the band layers.
   - **On gross outward exchange,** the represented side is **16–18 % low** from 0.167 d on: 139.5 against 169.9 L at t_a.
   - **On total intake** (resolved s + |a⁻| against I), it is **low early**: 32 % at 0.083 d, 48 % at 0.125, 89 % at t_a.
   - *Review 2026-10-14 (§12.2, §12.3):*
     - The represented I includes the M26 top cells' lateral inflow from the topsoil, booked as supply.
     - I also crosses the sump's delayed-transfer boundary.
     - Gross outward exchange is not net recharge.
3. **The depth.**
   - The resolved exchange goes 64–67 % through the fill's bottom.
   - The represented construction has no bottom bin. Its exchange sits in the band layers (43–46) by wet thickness: no
     top-layer bin, no bottom bin.
   - *Review 2026-10-14:* this is true of the placement, not of the contact (§12.2).
     - The radial contact's wet perimeter includes the bottom's width w: 0.443 at WL's zero depth.
     - What is missing is a distinct bottom face, with its own pressure, gravity term, soil below and placement.
   - z̄ differs by 0.073–0.075 m, just over one layer.
4. **The depletion.**
   - The resolved fill's surface intake stops at rain-off (s: 242.52 → 242.54 L). It drains to 0.025 L of free water by
     t_b, upstream first: rows 0–17 deplete at 0.307–0.370 d, and row 18 holds.
   - The represented network receives another 20.1 L after rain-off (I: 289.91 → 310.05 L, from the top cells' pond and
     the hillslope pond through the sump). It holds 7.5 L at t_b, and only rows 0–2 have depleted, at t_b itself.
   - *Review 2026-10-14:*
     - The resolved top intake stops at rain-off, but its side inflow continues 6.17 L. The represented 20.1 L is a
       different transient, not by itself the cause of all the depletion delay (§12.3).
     - At the represented side's actual 1 mm the row labels are unchanged (§12.1).
5. **The resolved reference's own mass balance** (§6, post hoc, not registered).
   - At ResidualTol 1e-6, R1 creates about 14 L over the window: rain − ΔS − ΔPond falls 14.4 L below ParFlow's own
     overland outflow at t_b, and −9 L by 0.083 d.
   - R3 (1e-8) reduces this to about 2 L.
   - That is what fails G-R2 at the first endpoint: the residual is the nonlinear tolerance, not the integration rule.
   - *Review 2026-10-14:* narrowed (§12.7, §12.3).
     - R3 strongly implicates the tolerance. Flux sampling and time discretization are not isolated.
     - The represented host residual (−16.1 L at t_a) is 14.4 L more negative than R3's. It is not dismissed.

## 1. B: the build and the tests (`W4b2r_B.json`)

### 1.1 What was built (`9ccac86`)

**`parflow/cases/w4b2r.py`**, the driver, with stages B, R, E and summary.
- **The resolved meters (§2.2), per frame:**
  - per row, the fill storage Wc (layers 43–47) and Wb (43–46);
  - the free water F = n_f·Σ dx·dy·clip(p_b + dz/2, 0, D);
  - the exchange by bin (L47, L46, L45, L44, L43, the bottom): net, and split by sign per face cell;
  - y_j, the top intake s_j and the face below layer 47;
  - the soil storage outside the fill (all, and the near strip, columns 16–31);
  - the pond.
- **Integration:** `cumulate` with the right-endpoint rule (primary) or the trapezoid.
- **The closures:** `band_closure` (G-R2) and `fill_closure` (G-R3).
- **The reader:** `ResRun` takes the phase lengths, dumps and the recession's offset from the run's own keys.
- **The represented readers:** `rep_load`, `rep_state` and `rep_at`, plus `gk_all` (G-K1–G-K6).
- **The comparison:** `events`, `trench_onsets`, `distribution`, `centroid`, `readable`, `combined`, `compare` and
  `measured`, then `score_predictions`.

**`network/tests/test_w4b2r.py`** (20 tests, written before the code):
- the meters on synthetic fields with known answers;
- the fake-run reader;
- the comparison arithmetic on hand-built pairs;
- an end-to-end smoke test of compare / measured / e_record / score_predictions on synthetic inputs;
- G-K and `rep_at` against the K_fo archive.

**Not changed:** the deck, the represented construction, and every reused meter.

### 1.2 Deviation 1 (prereg §7; before any test or reading)

- **(a) My registration error.** The registered s_k = `inflow`·dt + `pending_delivered_m3` counted the delivered pending
  water twice: the retained iterate's `inflow` already includes it. Corrected to s_k = `inflow`·dt.
- **(b) My registration error.** The checkpoints are at chunk **starts**: c<n> is t = `times[n−1]`. F1 said chunk ends, so
  G-K5's "last checkpoint = the final state" could not hold. Replaced, stricter:
  - G-K5a: the checkpoints' times;
  - G-K5b: each chunk's storage, pond and specific-storage changes from consecutive states, against its committed row, to
    1e-12 m³;
  - G-K5c: their sum against the ledger.
  - c0001 stores no saturation; the reader takes van Genuchten of its pressure, as the host does.
- **(c)–(g):** readings of open text.
  - G-R2 for the event times is required over the event's window ([0, t_a] for T1).
  - P10's "rain" is the rain to date.
  - The trapezoid's frame 0 takes frame 1's rates.
  - An onset at t_a counts.
  - M-Q reports both outlet meters.

### 1.3 The B reading: passes as registered on its first reading (P1 hit)

- **U:** 20 of 20.
- **The network suite:** 518 passed and 2 skipped (W4b-2c's 498 + 2, plus the 20 new tests).
- **The cases suite:** 207 passed.
- **G-K1–G-K6:** all pass.

| | value |
|---|---|
| G-K1: A, I, Q, Roff, V_tot at the eight endpoints from the per-segment readers, against `integrated` | max \|Δ\| 1.8e-15 m³ |
| G-K2: Σ_k a_k = A per chunk | max rel 1.1e-13 |
| G-K3: Σ_k s_k = `network_inflow` per chunk (86 nonzero chunks) | max rel 8.9e-15 |
| G-K4: Σ placement = E per segment; placement·dt against (seg_wet + seg_dry)·dt | 1.4e-17 m³/d; 1.1e-19 m³ |
| G-K5a / b / c | 106 checkpoints at chunk starts; per-chunk dS, dPond, dS_ss **exactly 0.0** m³ from the rows; Σ dS = ledger dS_host = 1.6733839622156 |
| G-K6: the V > 0 census against K3's events | 27 = 27, identical |

**The wall time:** 2409 s, almost all of it the network suite.

## 2. R: the resolved runs (`W4b2r_R.json`)

| run | tag (in `R<n>/runs/`) | frames (storm / dry) | KINSOL solves (storm / rec), failed | wall |
|---|---|---|---|---|
| R1 | `…_sd0.249984_rd0.124998_fm9_h3_g48x20x48` | 361 / 361 | 1342 / 1340, 0 | 102 s |
| R2 | `…_fm18_…` | 721 / 721 | 2669 / 2725, 0 | 183 s |
| R3 | `…_tol1e-8_fm9_…` | 361 / 361 | 1342 / 1340, 0 | 146 s |

- **All three are complete** (`pf_logs.phase_complete` on both phases).
- **They ran in parallel,** one rank each, at nice 0, under `caffeinate -s -i`.
- **On battery (deviation 2):** 78 % at the start (16:49:14) and 77 % at the end (16:52:17). The deck is unchanged.

## 3. E: identities and closures (`W4b2r_E.json`; E took 13 s)

- **G-K:** re-run in E; all pass, with the same values as B.
- **G-R1:** passes on R1, R2 and R3.
  - Every phase is complete, and every endpoint is a frame (|t − e| ≤ 1e-9).
  - Every frame after t = 0 has a velocity field: 721 / 1441 / 721 frames, 0 missing.
- **The extractor cross-check:** the extractor's `vessel_V` (rows 0–19, θ only) equals the meter's θ-only fill gain to
  ≤ 1.4e-17 m³ at every endpoint.

**G-R2, the interior band closure** (|resid| / inflow through the face below layer 47; rows 0–18; registered ≤ 1 %, right
rule):

| endpoint | 0.083 | 0.125 | 0.167 | 0.208 | t_a | 0.292 | 0.333 | t_b |
|---|---|---|---|---|---|---|---|---|
| R1 | **1.03 %** | 0.64 % | 0.23 % | 0.11 % | 0.10 % | 0.11 % | 0.10 % | 0.10 % |
| R2 | 0.56 % | 0.35 % | 0.13 % | 0.007 % | 0.017 % | 0.024 % | 0.025 % | 0.035 % |
| R3 (tol 1e-8) | −0.035 % | −0.001 % | −0.090 % | −0.051 % | −0.002 % | 0.022 % | 0.012 % | 0.008 % |

**What G-R2 measures: my registration was wrong.** The prereg said it "tests the integration rule that A uses". Two things
show it does not:
- R3, on the same frames as R1, closes to ≤ 0.09 %;
- the trapezoid rule's closure is no better than the right-endpoint rule's (R1: 1.20 % at 0.083 d).

So the residual is ParFlow's nonlinear tolerance at 1e-6 during first wetting, not the integration rule. On R1 it fails at
the first endpoint only, and that makes every quantity read there, and T1, unreadable.

*Review 2026-10-14:* this overstates the isolation (§12.7).
- R3 strongly implicates the nonlinear tolerance.
- The runs also carry flux-sampling and time-discretization errors, and R2 changes the frames and the native stepping
  together.
- The rules' agreement is a sensitivity diagnostic, not a quadrature-error bound.

**G-R3, the whole fill with the top face** (reported):
- R1: 1.82 % and 1.24 % at 0.083 and 0.125 d, then ≤ 0.63 %.
- So the supply s is "unreadable" at the first two endpoints.
- The top face carries the boundary flux (the top-face velz is printed, unlike the vely domain-boundary planes).

## 4. The gated quantities

See the table in §0. Notes:
- **T1.** The represented onset at the 1 mm threshold is 0.118048 d: row 0 at 0.124992, rows 1–18 at 0.118048. The V > 0
  census has all 19 at 0.111104, the end of chunk 31.
  - *Review 2026-10-14:* the registered threshold is 1.216 mm of represented depth. At 1 mm (§12.1): rows 3–16 at
    0.114576, rows 1–2 and 17–18 at 0.118048, row 0 at 0.121520.
  - The resolved first-row onset is 0.15624 d (R2 0.15693, R3 0.15763). Its median is 0.15693.
  - The resolved onsets run **downstream first**: row 18 at 0.1562, row 0 at 0.1743. The spread is 0.018 d.
  - |Δ| = 0.038 d is twice the tolerance, but T1 is unreadable under deviation 1 (c) because G-R2 fails at 0.083 d.
- **T3 changes sign.**
  - At t_a the represented network holds 14 % less free water (54.2 against 62.8 L).
  - After rain-off it drains far more slowly. At t_b: 7.5 against 0.025 L.
- **T6.**
  - The resolved trench drains upstream first: rows 0–17 deplete at 0.3066 … 0.3705 d, and row 18 is ponded at t_b.
  - The represented network has only rows 0–2 below 1 mm at t_b.
  - R2 and R3 agree with R1 on every row's state (σ = 0 rows).

## 5. The measured quantities (§3.4): the localisation

**M-s (supply) and the side-wall inflow (M-layer a⁻), rows 0–18, cumulative:**

| e | 0.083 | 0.125 | 0.167 | 0.208 | t_a | 0.292 | 0.333 | t_b |
|---|---|---|---|---|---|---|---|---|
| resolved s (top face) | 39.58 | 59.37 | 92.63 | 157.97 | 242.52 | 242.54 | 242.54 | 242.54 |
| resolved a⁻ (soil → fill through the walls) | −1.63 | −7.82 | −32.84 | −60.55 | −82.60 | −85.88 | −87.64 | −88.78 |
| resolved total intake s + \|a⁻\| | 41.21 | 67.19 | 125.47 | 218.52 | 325.13 | 328.42 | 330.19 | 331.32 |
| represented I | 13.20 | 32.48 | 81.74 | 175.20 | 289.91 | 310.05 | 310.05 | 310.05 |
| I / resolved intake | 0.32 | 0.48 | 0.65 | 0.80 | 0.89 | 0.94 | 0.94 | 0.94 |

- To 0.125 d, the resolved s is exactly the rain on the strip (0.95 m² × 0.5 m/d × t). The runon from the hillslope
  starts later.
- The a⁻ is in the top two layers: at t_a, L47 −67.33, L46 −14.50, L45 −0.78. This is the lateral draw from the soaked
  topsoil (W4b-1i).
- G-R3 fails at 0.083 and 0.125 d, so s there is not readable.

**M-layer (gross outward exchange by bin, rows 0–18):**

| e | resolved a⁺: L47 / L46 / L45 / L44 / L43 / bottom = total | bottom share | represented: L46 / L45 / L44 / L43 = total | rep / res (gross out) |
|---|---|---|---|---|
| 0.083 | 0.04 / 0.45 / 1.28 / 1.82 / 3.30 / 6.88 = 13.78 | 0.50 | 0 / 0 / 1.24 / 11.97 = 13.20 | 0.96 |
| 0.125 | 0.04 / 0.46 / 1.41 / 3.11 / 8.36 / 17.18 = 30.56 | 0.56 | 0 / 0 / 3.07 / 28.32 = 31.39 | 1.03 |
| 0.167 | … = 63.91 | 0.61 | 0.01 / 1.46 / 10.29 / 40.61 = 52.38 | 0.82 |
| 0.208 | … = 118.44 | 0.63 | 5.90 / 13.00 / 22.46 / 52.78 = 94.14 | 0.79 |
| t_a | 0.04 / 0.46 / 1.75 / 13.40 / 45.76 / 108.45 = 169.85 | 0.64 | 16.55 / 24.56 / 34.02 / 64.34 = 139.47 | 0.82 |
| t_b | 0.04 / 0.46 / 1.84 / 15.73 / 58.14 / 152.62 = 228.83 | 0.67 | 20.49 / 35.19 / 51.81 / 83.87 = 191.36 | 0.84 |

The represented exchange has no a⁻: K5 = 0, and the dry exchange is 0.

**M-G, the fill's matrix water, and M-top:**

| e | 0.083 | 0.125 | 0.167 | 0.208 | t_a | 0.292 | 0.333 | t_b |
|---|---|---|---|---|---|---|---|---|
| resolved W (rows 0–18, layers 43–47) | 27.3 | 34.6 | 55.8 | 89.3 | 97.6 | 61.6 | 44.8 | 36.2 |
| resolved F | 0.0 | 0.0 | 6.5 | 50.9 | 62.8 | 19.7 | 3.1 | 0.02 |
| resolved G = W − F | 27.3 | 34.6 | 49.3 | 38.4 | 34.9 | 41.9 | 41.7 | 36.2 |
| represented V | 0.0 | 1.1 | 29.4 | 51.1 | 54.2 | 30.6 | 16.4 | 7.5 |
| represented V + the top cells' gain (M26) | 20.3 | 21.4 | 49.7 | 71.4 | 74.5 | 50.5 | 35.9 | 26.7 |

- G at 0.107632 d is 31.8 L.
- The represented top cells over the fill reach their M26 capacity (20.29 L) by 0.083 d.
- Is V closer to F or to W? Closer to F at every endpoint: |V − F| ≤ 22.9 L, |V − W| ≥ 26.4 L.
- *Review 2026-10-14 (§12.1, §12.4):*
  - G is renamed "non-free incremental fill storage under this functional".
  - F near onset and at t_b is an extrapolation into the bottom half-cell.
  - The same depths with the represented coefficient are 0.8225·F.

**M-Q (outlet), M-Roff (edge runoff), M-pond, M-row19:**
- **The outlet** at t_a: represented Q = 96.26 L. The resolved y_18 is 58.29 L in the fill layers, 57.95 L over all
  layers (the banked meter). At t_b: 111.15 against 66.83. The represented free outfall passes 65 % more.
  - *Review 2026-10-14:* withdrawn as a statement about the outfall law (§12.3). Q_outlet is an external loss; y_18 is an
    internal transfer into row 19, which stores 6.02 L and has exchanged 12.12 L by t_a.
- **The edge runoff** at t_a: represented 43.81 L; resolved (the extractor's Manning meter) 82.19 L. At t_b: 43.81
  against 86.17.
- **The pond** at t_a:
  - represented: 10.03 L over the top cells, 1.58 elsewhere;
  - resolved: 0.02 over the fill strip, 1.40 elsewhere;
  - 0 on both sides after rain-off.
- **Row 19 (the resolved outlet reach)** at t_a: W 6.02, F 5.51, G 0.51, a 12.12. At t_b: a 18.73.

**M-S, the soil storage** (ΔS outside the fill; represented over `v4_soil_mask`, which also excludes the top cells over
the fill):

| e | 0.083 | 0.125 | 0.167 | 0.208 | t_a | 0.292 | 0.333 | t_b |
|---|---|---|---|---|---|---|---|---|
| represented | 482.3 | 733.8 | 938.7 | 1117.9 | 1279.8 | 1310.5 | 1325.2 | 1334.4 |
| R1 / R2 / R3 | 480.0 / 475.7 / 472.0 | 723.5 / 718.4 / 714.1 | 943.6 / 938.4 / 934.6 | 1145.0 / 1139.1 / 1135.8 | 1326.6 / 1320.9 / 1317.5 | 1360.8 / 1355.0 / 1351.8 | 1378.5 / 1372.7 / 1369.5 | 1387.5 / 1381.7 / 1378.5 |
| rep − R1 | +2.3 | +10.3 | −4.9 | −27.1 | −46.8 | −50.3 | −53.3 | −53.1 |
| A_rep − A_res (net) | +1.1 | +8.7 | +21.3 | +36.2 | +52.2 | +51.1 | +49.7 | +51.3 |
| represented host ledger residual (cumulative, from K_fo's rows) | −5.7 | −9.0 | −11.6 | −13.6 | −15.9 | −16.0 | −16.1 | −16.2 |

- The near strip (x 1.0–2.0 m) at t_a: represented 421.6 against resolved 481.1.
- The soil deficit (−47 L at t_a) does not come from the exchange: the represented net exchange is 52 L **higher**.
- It is the size of the represented outfall's excess discharge over the resolved conveyance (+38 L at t_a), plus the M26
  top cells (20.3 L, excluded from the mask).
- The host residual (−16 L) and R1's own water creation (≈ −14 L, §6) are of the same order. Neither explains the gap.
- *Review 2026-10-14:* the two bullets above are withdrawn (§12.3).
  - The size match crossed boundaries that do not correspond.
  - Against R3: the soil deficit is 37.75 L, the outflow excess 60.86 L, and the represented residual 14.36 L more
    negative.
- **E did not compute the host-residual row.** It was registered in M-S and computed after E from K_fo's rows
  (`posthoc_host_resid.txt`).

**M-banked (the banked run, frames 0.015 d apart, against R1 at its frames ≤ 0.24 d):**
- At 0.24 d, right-endpoint rule: W 102.3 against 102.8 L; A 83.8 against 80.7; y_18 50.9 against 44.4.
- Trapezoid: A 78.9 against 80.5; y_18 41.3 against 43.9.
- So the banked reference's storage is within 0.5 L of R1, and its flux integrals carry 2–15 % frame-integration error.

**M-K3:** the represented V > 0 onsets are at 0.111104 d (all rows). The 1 mm onsets are 0.118048 (rows 1–18) and
0.124992 (row 0).

## 6. Post hoc (not registered): the resolved reference's mass balance (`posthoc_overland.txt`)

ParFlow's own `overlandsum` (solver-accumulated, every boundary cell) against the extractor's Manning edge meter and
against the domain's storage identity rain − ΔS − ΔPond (all outflow):

| | 0.083 | 0.125 | t_a | t_b |
|---|---|---|---|---|
| R1 overlandsum / Manning edge / rain − ΔS − ΔPond | 0.00 / 0.00 / **−9.19** | 0.09 / 0.08 / **−10.97** | 82.43 / 82.19 / 68.24 | 86.29 / 86.17 / 71.86 |
| R2 overlandsum / rain − ΔS − ΔPond | 0.00 / −4.75 | 0.06 / −5.65 | 80.32 / 74.11 | 84.15 / 77.82 |
| R3 overlandsum / rain − ΔS − ΔPond | 0.00 / −0.88 | 0.04 / −1.25 | 79.20 / 77.49 | 82.97 / 81.05 |

**What it shows:**
- **The Manning edge meter agrees with `overlandsum`,** to 0.25 L. Every overland exit is at the toe row.
- **All outflow falls below the overland outflow alone.** At tolerance 1e-6, the reference creates about 14 L over the
  window, 9 L of it by 0.083 d (R1). R2 creates about 6 L, and R3 (1e-8) about 2 L.
  - Against the 1.5 m³ of rain this is about 1 %. Against the first wetting's exchange (12 L at 0.083 d) it is not small.
- **The seepage face carries ≈ 0.**
- **None of this changes a gated reading.** The registered readability rule (σ_ref against R2 / R3) is met everywhere
  except the stated places. But "the resolved truth at tolerance 1e-6" is about ±1 % of the rain in its storage terms.

## 7. Predictions (`W4b2r_gates.json`)

| | prediction | outcome |
|---|---|---|
| P1 | B passes as registered on its first reading, incl. G-K | **hit** |
| P2 | R1–R3 complete; G-R2 ≤ 0.2 % at every endpoint; every gated quantity readable | **miss**: complete; G-R2 up to 1.03 % (R1, 0.083); 6 items unreadable |
| P3 | the resolved onset earlier: t_on¹ ≤ 0.094 d, outside T1a; resolved spread ≥ 0.01 d | **miss**, in direction: 0.1562 d, **later** than the represented 0.1180; spread 0.018 d holds |
| P4 | ΣV(t_a) 54.18 < 0.9·ΣF_res | **hit** (0.9 × 62.75 = 56.48) |
| P5 | A_rep < 0.9·A_res at 0.083 and 0.125 | **miss**: 13.20 against 12.15; 31.39 against 22.74 (net exchange **higher**) |
| P6 | 5 ≤ ΣG_res ≤ 25 L at 0.107632 and t_a | **miss**: 31.8 and 34.9 L |
| P7 | D ≤ 0.10 at t_a | **hit** (0.024) |
| P8 | z̄_res deeper; bottom ≥ 25 % of a⁺_res; \|Δz̄\| ≤ 0.0625 | **miss** on the third clause (0.073); deeper ✓, bottom 64 % ✓ |
| P9 | T6a agrees; T6b not exercised | **miss**: 4 of 19 rows; T6b exercised (rows 0–2) |
| P10 | \|ΔS_rep − ΔS_res\| ≤ 2 % of the rain to date, every endpoint | **miss**: up to 3.55 % (0.333 d); within 2 % only to 0.167 d |
| P11 | Σs_res(t_a) ≥ 289.91 L | **miss**: 242.52 L, plus 82.60 L through the side walls |
| P12 | "disagrees", naming at least T1a, T2 early and T3 at t_a | **miss**: "disagrees" with T3 at t_a ✓; T1a unreadable; T2 at 0.083 unreadable and at 0.125 outside the other way |
| P13 | R1 ≤ 10, R2 ≤ 20, R3 ≤ 15, E ≤ 30 min | **hit** (1.7 / 3.0 / 2.4 / 0.2 min) |

## 8. Registration errors (mine)

1. **s_k's double count, and G-K5 on chunk ends** (deviation 1 (a), (b)). Both were found against the archive before the
   test or the reading.
2. **F1's "chunk 31 (end 0.107632 d)".** 0.107632 is chunk 31's **start**; the onset chunk ends at 0.111104. W4b-2c's
   census reports chunk-start times. P6 and M-G were read at 0.107632, as registered.
3. **What G-R2 tests.** I registered it as a test of the integration rule. R3 shows it measures the nonlinear tolerance.
   That cost the readability of T1 and of the first endpoint.
   *Review 2026-10-14:* "it measures the nonlinear tolerance" is itself overstated (§12.7). §12.10 continues this list.
4. **P3's mechanism.** I reasoned from the supply's timing alone. I ignored the fill's matrix storage, which F3 itself
   named and which this package was built to meter. 27 L of matrix water before any free water outweighs the strip's 3×
   early supply.
5. **P5 and P11, and T2's net definition.**
   - I did not anticipate the soil → fill inflow through the top layers (registered as a⁻, not predicted).
   - The registered T2 compares **net** exchange. On the resolved side that nets the topsoil's 83 L lateral inflow against
     the outflow. On the represented side the corresponding water arrives as supply.
   - T2's "disagrees" stands as registered. On its own it reads as "the represented exchange is too high", while the
     gross outward exchange is 16–18 % **low** (§5). Any T2-type gate next time should register gross outward exchange
     and total intake separately.

## 9. What it means, and the decision (prereg §4; Arik's call)

**Prereg §4, outcome 2: "disagrees".** Any next package is one targeted package, registered next, chosen from the
localisation. There is no ladder until a comparison agrees.

**What the localisation says, reading by reading:**

| reading | where it localises (§5) | the prereg's candidate it bears on |
|---|---|---|
| T1 (unreadable) / T3 at t_a | the fill's matrix water, unbooked: G 27–49 L | (b) booking the fill's matrix storage |
| T2 (net) | the resolved two-way top-layer exchange (a⁻ 83 L) netted against a gross outward exchange the represented side under-delivers by 16–18 % | (c) the contact's placement, and a top-layer path the candidates did not name |
| T5 | no bottom bin on the represented side: 64–67 % of the resolved exchange is through the bottom | (c) |
| T6a / T6b / T3 after t_a | the represented supply continues 20.1 L after rain-off (the M26 top cells' and hillslope pond draining through the sump); the resolved intake stops | (a) routing the strip's rain (M26's transient) |
| M-Q | the represented outfall passes 65 % more than the resolved conveyance at the same face | not a named candidate |
| T4 | the distribution along the trench agrees (D ≤ 0.03) | — |

*Review 2026-10-14:*
- The T1 / T3 row's "unbooked: G 27–49 L" is narrowed (§12.4).
- T5's "no bottom bin" is a statement about the placement (§12.2).
- M-Q's row is withdrawn (§12.3).

**My recommendation, if one package: (c), the contact's placement, with a bottom face and the top layer's two-way
exchange.**
- T2 and T5 are the largest and most consistently readable failures, and they are the recharge-bearing quantities.
- The bottom (64 %) and the topsoil inflow (83 L) are the largest single terms in the resolved exchange.
- (b) would move T1 and T3. It does not touch the exchange's path.

The alternative ordering is (b) first. It is cheaper, because it is a booking change, not a new contact.

*Review 2026-10-14:* the recommendation is withdrawn as worded. An appended bottom face would count the bottom's area
twice. §12.9's sequence replaces it.

**What any next comparison should register differently (from this package's errors):**
- gross outward exchange and total intake as separate gated quantities;
- the reference at ResidualTol 1e-8 (R3's), not 1e-6, or G-R2 recast as the tolerance check it is;
- onset readability not hostage to a flux closure at the first endpoint.

## 10. What is not established

- **Where the represented soil deficit (−47 L at t_a) goes.** The outfall's excess discharge and the top cells account for
  its size. The books were not closed term by term across the two constructions.
  - *Review 2026-10-14:* closed at the domain level in §12.3, and the size match is withdrawn.
- **That the resolved fill at 0.0625 m is converged in space.** The plan takes it as the resolved truth. R2 and R3 bound
  only its time step and tolerance.
- **Anything about RC, clay, the rewetting phase, the complete event, or any V4 / V8 / W5 quantity.**
- **Whether a construction change closes the gap.** Nothing was tuned or tried here.

## 11. Costs and conduct

**Wall times:**
- B: 2409 s, the network suite.
- R: 183 s (the three runs in parallel; 102 / 183 / 146 s).
- E: 13 s. The summary: seconds.
- **Total native: about 3 min, against ≈ 45 min predicted.**

**Disk:** 7.2 GB in `~/parflow-runs/w4b2r/R*`.

**Conduct.**
- **Every stage ran once.** Every JSON was written once, and every run directory is fresh.
- **On battery for R** (deviation 2, logged before R).
- **Read after E, labelled:** the three post-hoc files. One of them computes a registered M-S term that E's code omitted.
- **Nothing pushed.**

**Commits:** `5a5a131` (the prereg), `9ccac86` (B and deviation 1), `623346f` (B's reading and deviation 2), and this
record's commit.

## 12. Codex review integration (2026-10-14)

**The review.** `validation/sanity/W4b-2w-2c-2r_critical_review__2026-10-14.md`, written at `49b842a` on the hand-off
`validation/sanity/W4b-2w-2c-2r_review_handoff__2026-10-14.md`. Like every review file, it is untracked.
- **What it checked independently:**
  - the production capacity → porosity chain;
  - the R1 / R3 raw pressure and saturation fields;
  - chunk 30's head march, from its checkpoint;
  - both constructions' state partitions, the pending water and the exits.

  It also reran `test_w4b2r.py` (20 passed) and four W4b-2c tests. No native solve and no archive write.
- **Its assessment:**
  - Retain WL + M34 as the numerical candidate.
  - Retain the resolved comparison's failure.
  - Repair the comparison and storage contract before building the proposed contact extension.
  - The evidence supports a substantial construction mismatch. It does not isolate a single remedy.

**How it was integrated.**
- **A read-only review stage.** `w4b2r.py --stage review` recomputed every number below from the archives. It wrote
  `~/parflow-runs/w4b2r/W4b2r_review.json` and `stage_review.log` in 3.0 s.
  - No native solver ran.
  - §12.5's march is a sub-model march on W4b-2c's own coupler construction. Its ParFlowHost is built in a temporary
    directory for the geometry only and never runs.
- **The reader defect** (review §8) was reproduced at `49b842a` and fixed, tests first (§12.6).
- **The represented coefficient** is now read from the constructed model and checked against the archived run (§12.1).
- **Tests:** `test_w4b2r.py` gained 7 tests (20 → 27), written before the code.
- **Suites:** network 525 passed, 2 xfailed (518 + 2 at B, plus the 7); `parflow/cases` 207 passed.
- **Nothing registered changed:** no gate, reading, prediction or cited archive.
  - The predictions re-scored from the stage JSONs equal `W4b2r_gates.json`.
  - On K_fo the fixed reader reproduces the registered bins exactly (max |Δ| 0.0 m³).
  - The combined reading stays "disagrees" on the same items.

**Disposition.** Every value the review cites reproduces. Two differ only in rounding:
- R3's overland outflow at t_a is 79.205 L unrounded. The review used 79.20, so its outflow excess (60.87) and residual
  difference (14.36) are 60.86 and 14.355 L here.
- The end-of-chunk volume difference in §12.5 is 8.7e-18 m³ (the review's ≈ 9e-18).

No finding is rejected.

| review | finding | reproduced | disposition |
|---|---|---|---|
| §1 | WL + M34 retained; the comparison fails; "construction rather than numerics" too exclusive | — | accepted. Hand-off §1 and §0 marked (§12.8) |
| §2 | The free-water comparison used the fill's porosity for the represented side: the represented n_f is 0.316670, not 0.384999 | yes: 0.3166698204, ratio 0.8225210473, capacity 94.011353 L | accepted. **Correction record §12.1**; my registration error |
| §2 | The represented 1 mm threshold was 1.216 mm; at 1 mm the onset is 0.114576 d and row 0 0.121520 d; the depletion labels are unchanged | yes | accepted (§12.1) |
| §3 | The contact already counts the bottom's area (w in the wet perimeter); a bottom path must replace its lumped share, not append area | yes: wet 0.44335 at d = 0 | accepted. My localisation wording withdrawn (§12.2) |
| §4 | Q_outlet is an external loss; resolved y_18 an internal transfer into row 19 | yes: row 19 holds 6.02 L at t_a, a 12.12 L | accepted. "Passes 65 % more" withdrawn as an outfall-law statement (§12.3) |
| §4 | The domain budgets close term by term; against R3 the soil deficit is 37.75 L, not 46.83; the host residual cannot be dismissed | yes, every term | accepted (§12.3) |
| §4 | The resolved total intake does not stop at rain-off (side inflow +6.18 L) | yes: +6.17 L | accepted (§12.3) |
| §5 | The free-water functional is robust at rain-off, an extrapolation near onset and the recession end; G is a remainder, not a measured fringe | yes: spreads 166–194 / 112–143 mm; 0.300 mm; 62.893 against 62.751 L | accepted. G renamed (§12.4) |
| §5 | Not all 27–49 L is missing: M26 holds 20.29 L; V + top + pending = 84.38 against 97.61 L at t_a, 26.70 against 36.21 at t_b | yes | accepted (§12.4) |
| §6 | R3 the starting point of a new reference qualification; "G-R2 measures tolerance, not integration" overstated; deviation 1 (c) stands | yes: R3's early residual −0.88 L | accepted. Narrowed (§12.7) |
| §7 | M34 is pressure-admissible, not a shared within-chunk trajectory: chunk 30's soil runs 1.348 mL ahead of delivery | yes: c bit for bit; 1.348253 mL at 117.18 s | accepted. W4b-2c record §11 |
| §8 | `rep_at` summed placement before its sign split | yes: +1 then −1 read 0 and 0 | fixed, tests first (§12.6) |
| §8 | RC's max_iter confound; a tol_p / max_iter 16 arm discriminates but does not isolate the delivery rule | — | accepted. W4b-2c record §11 |
| §9 | Archive-only comparison and accounting repair first, then one bounded reference check, then the contact decomposition | — | accepted. It replaces §9's recommendation (§12.9) |

### 12.1 Correction record: the represented coefficient (review §2; my registration error)

**What I registered.**
- Prereg F1: "19 channels … each with n_f = θ_s − θ_f(ψ_i) = 0.384999".
- §2.2: "F_j = n_f·Σ_c dx·dy·d_c, with the represented n_f (0.384999). It is the same functional the represented
  V = n_f·w·L·d is."
- §2.4: "V_thr = n_f·w·L·1 mm = 1.925e-5 m³ (19.25 mL) per row, on both sides."

**What the construction does.**
- `w4b2.v4_kw` returns S_eff = S_fo − C_top.
- `w4b2c._arm_run` passes S_eff to `run_coupled`.
- `w4b_ladder.chain` sets each channel's n_f = S_eff / (w·D·L_total).

F1 itself gave S_eff = 114.30 − 20.29 = 94.01 L. I had the number and did not carry it into the porosity.

| quantity (`W4b2r_review.json` `coefficient`) | value |
|---|---|
| the fill's drainable porosity θ_s − θ_f(ψ_i), the registered N_F | 0.3849990482 |
| the represented channel's n_f, from the constructed chain (19 channels, one value) | **0.3166698204** |
| represented / fill | **0.8225210473** |
| S_fo, C_top, S_eff | 114.296592, 20.285240, 94.011353 L |
| check: the chain's V_max_total against the archived run's `V_max_total_m3` | 0.09401135291931349 both (Δ 0.0) |
| the registered V_thr in represented depth | 1.2158 mm |

**What it changes, and what it does not.**
- **The registered T3 reading stands.** V and F are both correctly computed volumes: the stored free water on each side.
  What is false is that they are "the same functional" of depth.
- **Expressed with the represented coefficient**, the same resolved depths are 0.8225 × F:

  | e | represented V | resolved F as registered | resolved depth × the represented coefficient | V / that |
  |---|---|---|---|---|
  | 0.167 | 29.367 | 6.471 | 5.322 | 5.52 |
  | 0.208 | 51.079 | 50.909 | 41.874 | 1.22 |
  | t_a | 54.182 | 62.751 | **51.614** | **1.050** |
  | 0.292 | 30.601 | 19.705 | 16.207 | 1.89 |
  | 0.333 | 16.424 | 3.064 | 2.520 | 6.52 |
  | t_b | 7.529 | 0.02476 | 0.02036 | 370 |

  - At t_a the represented water **depth** is 5 % greater in aggregate, although its stored volume is 14 % lower. On
    depth, t_a would fall inside T3's 10 % band, and the apparent agreement at 0.208 d would not (22 %).
  - After rain-off the conclusion is the same either way: the represented network drains far more slowly.
  - These are diagnostic re-expressions, not retrospective gate changes.
- **P4 (ΣV(t_a) < 0.9·ΣF) is a hit on volume, as registered.** On depth it would miss (54.18 against 0.9 × 51.61 =
  46.45).
- **The represented event threshold was 1.216 mm of its depth.** Re-read at its actual 1 mm (`free_water`):
  - row 0: 0.121520 d (registered 0.124992);
  - rows 1–2 and 17–18: 0.118048 (unchanged);
  - rows 3–16: 0.114576 (registered 0.118048);
  - the first and median onsets: 0.114576 d (registered 0.118048).
  - The end-of-recession labels and the depletion times are unchanged: rows 0–2 depleted at t_b, rows 3–18 ponded.
  - T1 stays unreadable (§12.7). Diagnostically, the represented onset is 0.042 d earlier than the resolved 0.15624 d,
    not 0.038.
- **Why the tests did not catch it.** `test_registered_constants` asserted the registered constant. No test compared it
  with an instantiated channel. "Tests written first" encoded the same mistake as the registration.
- **The fix (tests first).**
  - `w4b2r.rep_coefficient()` reads n_f from the production chain and checks the archived run's capacity.
  - `test_the_represented_coefficient_is_the_constructed_channels` and `..._against_the_archived_run` assert it.
  - `N_F` and `V_THR` keep the registered values: they are the resolved fill's, and they produced the registered reading.
    Their comments now say so.
- **Required of any next comparison** (review §2). Register separately:
  - (a) the geometric water depth / head;
  - (b) the physical incremental fill water, with the fill's porosity;
  - (c) the represented network plus its associated host inventories (M26's top cells, the pending water).

  Read the represented coefficient from the constructed model and assert it against the comparison's metadata.

### 12.2 The bottom's area is already in the contact (review §3)

**What the coupler does** (`Coupler.__init__`, `Coupler.contacts`):
- A channel's radial model has r_eq = (2D + w)/(2π), so its contact perimeter is 2D + w.
- Its wet fraction is [2·min(d − h_ae, D) + w] / (2D + w).
- At WL's zero depth that is 0.44335 (chunk 30, `m34.wet`): the whole bottom w plus the fringe's side area.
- The lumped exchange is then placed in the band layers 43–46 by wet thickness, with the band's averaged far pressure.

**So my localisation was wrong as worded.**
- "The represented construction has no bottom bin … no bottom bin" (§0 item 3, §5) is true of the **placement**.
- It is not true of the **contact**: the bottom's area is in it.
- What the represented side lacks is a distinct bottom face: its own pressure, its gravity term, the soil response below
  the footprint, and placement there.

**Likewise for the top layer.**
- "The represented network takes all its water as supply (I) through the open top cell and the sump" (§0 item 2) omits
  that M26's open top cells (layer 47, column 6) are host cells. They exchange laterally with the topsoil, and they drain
  to the network through the sump.
- That lateral flow is real on the represented side. It is not metered separately, and it reaches the network as supply.
- So "neither in the represented construction" (the hand-off, §0) is withdrawn. The top-layer path exists in another
  form, booked as supply.

**Consequence: decomposition, not appended area.**
- Appending a bottom model to the existing contact would count the bottom's area twice.
- Adding a top-layer side exchange must account for the open M26 cells. Otherwise the same water is withdrawn twice.
- Before any implementation, specify each physical face once: its area, normal, gravity term, near/far pressure, host
  recipient and storage ownership.
- The resolved 64–67 % bottom share is a reason to separate the paths, not a fraction to impose.

### 12.3 The budgets, the outlet and the soil deficit (review §4)

**Domain budgets** (`W4b2r_review.json` `budget`, L). Rain − every inventory change − the external outflow, on explicitly
drawn control volumes. Storage includes Ss.
- **Represented:** the soil (`v4_soil_mask`), the network V, the M26 top cells, the sealed cells, the pond, the pending
  water (captured, not yet delivered: the next chunk's `removed_prev`). Outflow = Q_outlet + edge runoff.
- **Resolved:** the soil outside the fill, the fill rows 0–18, the toe fill (row 19), the pond. Outflow = ParFlow's
  `overlandsum` over every boundary cell.

| at t_a (rain 1499.904) | represented | R1 | R2 | R3 |
|---|---|---|---|---|
| soil storage gain | 1279.787 | 1326.620 | 1320.851 | 1317.533 |
| network / resolved fill rows 0–18 | 54.182 | 97.607 | 97.511 | 97.452 |
| M26 top cells | 20.285 | in the fill | in the fill | in the fill |
| sealed cells | 0.124 | — | — | — |
| toe fill (row 19) | in the soil | 6.016 | 6.016 | 6.016 |
| pond | 11.615 | 1.421 | 1.419 | 1.418 |
| pending | 9.916 | — | — | — |
| external outflow | 140.069 (Q 96.263 + edge 43.806) | 82.430 | 80.319 | 79.205 |
| **residual** | **−16.075** | **−14.190** | **−6.212** | **−1.720** |

| at t_b | represented | R1 | R2 | R3 |
|---|---|---|---|---|
| soil storage gain | 1334.418 | 1387.544 | 1381.654 | 1378.499 |
| network / fill rows 0–18 | 7.529 | 36.214 | 36.148 | 36.078 |
| M26 top cells / sealed | 19.172 / 0.161 | — | — | — |
| toe fill | in the soil | 4.289 | 4.285 | 4.280 |
| external outflow | 154.959 (Q 111.153 + edge 43.806) | 86.293 | 84.146 | 82.972 |
| **residual** | **−16.334** | **−14.437** | **−6.328** | **−1.925** |

At 0.083 d the residuals are −5.748 (represented), −9.195 (R1), −4.753 (R2) and −0.879 L (R3).

**What it changes.**
- **The soil deficit at t_a is 37.75 L against R3,** not R1's 46.83 (44.08 at t_b).
- **The external outflow excess is 60.86 L against R3** (57.64 against R1). It is offset by the other inventories and the
  residuals.
- **The residuals.** The represented residual is 14.36 L more negative than R3's.
  - My §5 bullet, "the host residual (−16 L) and R1's own water creation (≈ −14 L) are of the same order. Neither
    explains the gap", is withdrawn.
  - The represented residual matched R1's only because R1's is large. Against the tightened reference it is a 14 L term
    that a litre-scale attribution must carry.
- **"It is the size of the represented outfall's excess discharge … plus the M26 top cells" (§5) is withdrawn.** It
  matched sizes across boundaries that do not correspond.
- **The outlet.**
  - Q_outlet is an **external loss** in the represented ledger, never returned to the toe row.
  - The resolved y_18 is an **internal transfer** into row 19, which stores 6.02 L at t_a and exchanges 12.12 L with the
    soil by then.
  - The face-18 | 19 comparison is a comparison of upstream export under different upstream histories and different
    downstream states. "The represented free outfall passes 65 % more" (§5) does not isolate the outfall law's error.
  - Before any outlet change, compare its response under prescribed, matched upstream and downstream heads, with the
    terrain-following face datum. Do not tune its coefficient to the cumulative 65 %.
- **The intake after rain-off.**
  - The resolved **top** intake stops at rain-off (+0.02 L to t_b). Its **side** inflow continues: 6.17 L more, soil to
    fill, by t_b.
  - The represented supply continues 20.13 L.
  - That is evidence of a different transient. It is not by itself the cause of all the depletion delay (§0 item 4 marked).
- **Gross outward exchange is not net recharge.** Soil water that enters the trench and leaves elsewhere adds to the gross
  without adding water to the domain. Keep net, gross out, gross in, top intake, total intake, the external outflow, the
  inventories and the residuals as separate meters.
- **The represented fill-system intake.** I crosses an internal, delayed-transfer boundary (the sump's pending). Derive the
  intake from the top cells' boundary balance as well as from the network's delivery.

§10's "the books were not closed term by term" is now closed at the domain level. The local soil volumes still differ:
- the masks cover different materials;
- the footprint offset remains;
- the toe fill is soil on the represented side.

### 12.4 The free-water meter and the matrix water (review §5)

**The head profiles in the fill** (`hydro`; rows 0–18, the five fill layers; heads H = p + z within each column):

| run | at | head spread over the five layers [mm] | cells with s > 0.999 | max departure from the bottom-inferred head [mm] | F registered → at the pressure-zero crossing [L] |
|---|---|---|---|---|---|
| R1 | 0.083328 | 166.1–194.0 | 0 (s ≤ 0.479) | — | 0 → 0 |
| R1 | 0.156240 | 111.7–142.9 | 0 (s ≤ 0.954) | — | 0.226 → 0.226 |
| R1 | t_a | 6.0–14.9 | 226 | 0.300 | 62.751 → **62.893** |
| R1 | t_b | 17.3–40.2 | 0 (s ≤ 0.950) | — | 0.025 → 0.025 |
| R2 | 0.156240 / t_a | 114.3–143.7 / 6.0–15.1 | 0 / 226 | — / 0.299 | 0.031 / 62.613 → 62.755 |
| R3 | 0.083328 / 0.156240 / t_a | 167.8–195.6 / 116.1–144.2 / 6.1–15.2 | 0 / 0 / 226 | — / — / 0.299 | 0 / **0.000** / 62.529 → 62.670 |

- **At rain-off the saturated part is close to hydrostatic.** The pressure-zero reconstruction moves F by 0.142 L (R1) and
  0.141 L (R3).
- **Near onset and at the recession's end no fill cell centre is saturated.** The positive F there is an extrapolation of
  the bottom cell's pressure into its lower half-cell.
- **Near onset F is sensitive to the reference's numerics** (my addition): at 0.156240 d it is 0.226 L in R1, 0.031 in R2
  and 0.000 in R3.
- **Prereg §2.2's justification ("K_f = 864 m/d, so a through-flow of 1 m/d bends the profile by about 1e-3 of dz")
  holds for saturated flow only.** The unsaturated wetting front spreads the head by 112–195 mm.
- **The 1 mm threshold is far below the 62.5 mm cell.** It is legitimate as a numerical functional. Its physical reading
  needs a reconstruction and grid check.

**G is renamed.** G = W_gain − F is the remainder of an incremental-storage decomposition: it carries the reconstruction,
the discrete cells and the specific storage. From here it is **"non-free incremental fill storage under this
functional"**, not "the fill's matrix water" as a measured fringe reservoir. The evidence for water held before free-water
onset stays strong: W = 27.3 L at 0.083 d with no saturated cell.

**Not all of it is missing from the represented system** (`budget`):
- M26's top cells hold 20.29 L, and the M26 subtraction lowers the channel's coefficient (§12.1).
- The pending water is a further inventory.
- Represented V + top cells + pending against the resolved fill gain (rows 0–18):

  | at | represented V + top + pending | resolved fill | gap |
  |---|---|---|---|
  | 0.083 | 21.83 | 27.32 | 5.50 |
  | t_a | 84.38 | 97.61 | 13.22 |
  | t_b | 26.70 | 36.21 | 9.51 |

  These deficits differ from G itself. They do not imply that a constant reservoir would fix them.
- **"The represented construction books no such volume" (§0 item 1) is narrowed:** it books part of it, in M26's top
  cells and the pending, under a different state.
- **A matrix-storage change** needs a conserving storage–head relation and a clear replacement for M26's allocation, not
  an extra ledger entry. The saturated capacity must stay consistent, with no water counted both in a new state and in the
  reduced free-water capacity or the top-cell proxy.

### 12.5 M34 within the chunk (review §7; W4b-2c's construction)

Chunk 30 (t = 0.104160 d, dt 0.003472 d), channel 0, rebuilt from `K_fo/checkpoints/c0031.npz` and its retained iterate
(`m34`):

| | value |
|---|---|
| chunk-start network volume; link and routed inputs | 0; 0; 0 |
| pending delivered in the chunk = the accepted volume W | 8.554004e-5 m³ |
| the network's inflow (= accepted) | 0.02463710757 m³/d |
| the contact | head −0.03448 m, wet 0.44335 |
| the capped wall's c, rebuilt / archived | 0.3155853891542231 / 0.3155853891542231 (bit for bit; 2 of 64 steps capped, both) |
| the corrected soil exchange rate on the first step | **0.02798294091 m³/d** |
| the soil's maximum cumulative uptake ahead of the network's delivery | **1.348253 mL, at 117.18 s** |
| at the chunk's end | 8.7e-18 m³ |

- **This is not water creation.** The chunk starts with that volume in the pending.
- **It does show** that the step-wise pressure check plus the whole-chunk ownership check do not establish agreement with
  the delivery history: the soil uses pending water earlier than the network delivers it.
- **M34 is described from here as** a conservative, pressure-admissible correction under the registered tests, with a
  residual within-chunk splitting error. It is not a shared within-chunk vessel–soil trajectory.
  - If within-chunk admissibility becomes a claim, add a prefix inventory / delivery check, or synchronize the two
    histories.
- **This millilitre is not evidence** that M34 causes the tens-of-litres mismatch. It does not justify another solver
  search before the construction work.
- The W4b-2c record carries this in its §11.

### 12.6 The directional reader (review §8; fixed, tests first)

**The defect.** At `49b842a`, `rep_at` summed the placement over chunks and only then split it by sign.
- A reversal cancels: +1 L in one chunk and −1 L in another read 0 out and 0 in.
- `test_the_directional_split_comes_before_the_temporal_sum` shows the old order losing it.

**The fix.**
- `directional_place` splits per chunk, then sums.
- `directional_books` adds the within-chunk gross volumes from the booked march's monitors: the wet model's gross into
  the soil (`wet_in`), and its gross out of it (`wet_out`) plus the dry part's (`G`).
- `rep_at` reports both: `a_pos_bins` / `a_neg_bins` by layer, and `a_pos_sub` / `a_neg_sub` per segment.

**On K_fo nothing reverses** (`reader`):
- 0 negative placements, `wet_out` 0, G 0;
- the fixed bins equal the registered ones exactly (max |Δ| 0.0 m³);
- the books close on the net exchange to 1.4e-16 m³ (3.3e-17 m³ per chunk).

So no reported gross total changes. The fix matters for the two-way contact the next construction package would add.

### 12.7 The reference's quality and readability (review §6)

- **R1's registered readings stay.** R3 is the starting point of a **new** reference qualification.
- **R3's early residual is −0.88 L at 0.083 d.** That is 7 % of the 12 L early exchange. Assess it against the early
  exchange's error allowance, not only the 1.5 m³ of rain.
- **"G-R2 measures the nonlinear tolerance, not the integration rule" (§0 item 5, §3, §8 item 3) is narrowed.**
  - R3 strongly implicates the nonlinear tolerance.
  - The runs also carry flux-sampling and time-discretization errors, and R2 changes the frames and the native stepping
    together.
  - Right-endpoint against trapezoid agreement is a sensitivity diagnostic, not a quadrature-error bound.
- **Deviation 1 (c) stands, and T1 stays unreadable.** "The represented onset appears earlier" stays a diagnostic.
- **For the next registration:**
  - state-event readability covers the state's sensitivity, the reconstruction and the event-time bracketing;
  - conservation is a separate qualification.
- **The next reference check:** R3's tolerance with R2's half step.
  - The relevant state and flux spreads and the closure errors must fit a prospective fraction of each comparison
    tolerance.
  - Tighten further only if that fails.
  - A later spatial check keeps the physical trench, footprint and outlet geometry.

### 12.8 Claims narrowed in place (marked "Review 2026-10-14", the original wording kept)

- §0 item 1: "The represented construction books no such volume" (§12.4).
- §0 item 2: the represented supply "through the open top cell and the sump" (§12.2).
- §0 item 3: "no top-layer bin, no bottom bin" (§12.2).
- §0 item 4: the supply's continuation as the depletion's cause (§12.3).
- §0 item 5: "the residual is the nonlinear tolerance, not the integration rule" (§12.7).
- §3: "What G-R2 measures" (§12.7).
- §5:
  - M-G's "matrix water" (§12.4);
  - M-Q's "passes 65 % more" (§12.3);
  - M-S's last bullets (§12.3).
- §8 item 3 (§12.7).
- §9: the table's T1 / T3 and T5 rows, M-Q's row, and the recommendation (§12.9).
- §10's first bullet (§12.3).
- The hand-off §1: "the missing bottom and top-layer exchange paths … not at the numerics". From here: the construction
  deficiencies alongside unresolved numerical errors (the represented host residual of −16 L; R1's own residual; no
  spatial or represented chunk convergence).

### 12.9 Next (the review's §9; replaces §9's recommendation; Arik's call)

**My recommendation (c), "with a bottom face and the top layer's two-way exchange", is withdrawn as worded.** An appended
bottom face would count the bottom's area twice (§12.2). The sequence, one package at a time:

1. **An archive-only comparison and accounting repair**, before any production contact change. Steps 1 and 2 are new
   work; 3 and 4 are done here as review diagnostics and would be registered as such.
   1. The corrected coefficient metadata, and separate head, incremental-water and total represented-inventory
      comparisons. Events re-read at actual 1 mm depths, with the registered scores beside them.
   2. The free-water reconstruction validated against the archived vertical profiles, with the subcell uncertainty near
      onset and depletion.
   3. Both constructions' budgets closed (§12.3: the M26 top cells, the sealed cells, the pending, the toe storage and
      exchange, the external outflow, Ss), and which geometric volumes differ.
   4. The directional reader (§12.6), and an exclusive face-area / storage map for the candidate contact (§12.2).
2. **One bounded numerical cross-check of the reference:** R3 with its step halved, under an error budget tied to the
   comparison quantities. The represented host residual is qualified too, preferably on a common schedule.
3. **One targeted construction package:** an explicit bottom / side contact decomposition.
   - It replaces the existing bottom and top-side contributions instead of appending area.
   - Prescribed-state tests come first, to separate the face law from supply and storage feedback. Then the same short
     FO window with prospective head, directional-transfer, inventory and timing tolerances.
   - Matrix storage is specified at the same time, so the interface has a coherent state. Whether it is built in that
     package depends on what step 1 shows. If both go in one package, register independent ablations.
   - Contact, storage, intake timing and the outlet law are not changed together in one coupled arm.

**Separately:**
- the outlet as an offline, prescribed-head comparison;
- RC's controlled discriminator after the comparison contract is settled (W4b-2c record §11).

**Deferred until the repaired short comparison supports proceeding:** the complete FO / RC ladder and W5.

### 12.10 My errors (named by the review)

Continuing §8:

6. **The represented coefficient** (§12.1). I registered the fill's porosity as the channel's, and called the two meters
   one functional, with S_eff = S_fo − C_top in the same paragraph. My tests asserted the registered constant, so they
   could not catch it.
7. **The localisation's "no bottom" and "neither in the represented construction"** (§12.2). I read the placement bins as
   the contact's geometry, and the represented supply as excluding the top cells' lateral flow.
8. **The outlet comparison across an external and an internal boundary** (§12.3), stated as the outfall's excess.
9. **The host residual dismissed because it resembled R1's** (§12.3). Against R3 it is a 14 L term.
10. **"Construction, not numerics"** (the hand-off §1). It is too exclusive while the residuals and the convergence are
    open.
