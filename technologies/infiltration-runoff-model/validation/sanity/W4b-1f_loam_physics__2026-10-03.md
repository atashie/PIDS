# W4b-1f — the loam physics package (2026-10-03)

**Prereg.** `docs/plans/2026-10-03-W4b-1f-loam-physics-prereg.md` (`e5edb29`), with §7 deviations 1–9, each logged
before the reading or gate it affects (deviation 4 is a note logged after A ran; it changes nothing).

**Build commits.**
- `c159097`: A.
- `56ca595`: B and deviations 4–5.
- `198e816`: M24, C, and deviation 6.
- `17f1686`: deviation 7.
- `a4f580d`: deviation 8 and D.
- `0633ad6`: deviation 9.

**Driver and tests.** `parflow/cases/w4b1f_loam.py` and `parflow/cases/contour_box.py`; tests in
`network/tests/test_w4b1f_loam.py`.

**Archive.** `~/parflow-runs/w4b1f/`:
- `W4b1f_A.json`, `W4b1f_B.json`, `W4b1f_B_M24.json`;
- `W4b1f_C_C0.json`, `W4b1f_C_C1.json` (the first pass) and `W4b1f_C_C1r.json` (the reading, deviation 7),
  `W4b1f_C_C2.json`, `W4b1f_C_C3.json`;
- `W4b1f_D_<level>.json`, `W4b1f_D_A1.json`;
- `W4b1f_gates.json`;
- one directory per run.

Every number below is read from these unless named otherwise. Volumes in L (1 L = 1e-3 m³).

## 0. Verdict

| stage | gate | reading | registered prediction |
|---|---|---|---|
| A (archives) | **G-A FAIL**: the resolved paired identity misses, P 143.273 L vs the Manning edge reduction 154.164 L (−7.06 %; the represented side closes to ≤ 0.21 %). A2's storm meter is validated (0.22 %). | **"not readable"** | **not held**: "footprint" with W_storm ≤ 15 L soil → fill. The metered storm wall flux is a **68.9 L gain**. |
| B (mock) | **G-B PASS** | existing law fails KL-c and KL-d; **M24 passes every case → "M24 justified"** | **held** (the existing law fails KL-c at every interval; M24 passes KL-a–c) |
| C (contour box) | G-C0 PASS. **G-C FAIL on one run**: C2 L1's host residual is 1.48e-3 of its supply (C2 L4 and C3 pass) → C2 not read. | **"contact"** (C1-off "contact fails"; C1-on "contact fails") | C0 (i) (ii) **held**. C1-off "holds" **not held**. C1-on "holds or partial" **not held**. C3's excess = the footprint strip under the current convention **held** (23.3 vs 24.9 L at L4). The M23 half is not testable. |
| D (V2b) | **G-D PASS** | candidate set {M24}: arrest **205.159 / 205.340 / 205.255 L**, outside [157, 167] at every level | not testable (the prediction was "with M23"; M23 was not triggered) |

**What the package establishes.**

1. **The resolved fill's wall gain is now metered.** On the loam pad reference (amp864) the fill box closes to 0.22 % of
   its intake.
   - Its storm wall flux is a **gain of 68.9 L** from the loam, almost all of it **above the fill's water level** (the
     dry part −79.8 L; the submerged part loses +10.9 L).
   - W4b-1b's "0.042 m³ gain" was a storage difference. The meter finds a larger flux, entering where the represented
     model's dry contact never opens.
   - **The figure is fill-K-sensitive:** 15.6 L at K_fill 86.4 m/d.
2. **On a clean matched pair the represented contact is wrong, even with the rain off (C reads "contact").**
   - **Rain off:** the contact over-predicts the fill's loss into dry loam. It gives 100.0 against a metered 75.1 L while
     filling (+33 %) and 71.4 against 39.1 L in drain-down (+82 %).
   - **In the storm** it has the opposite sign while the fill fills: a +22.0 L loss (C3 L4; the harness +23.9 L)
     against a metered −10.1 L gain.
   - Its dry contact never opens (E_dry = 0 on every C run).
   - Under the prereg, "contact" means the contact sub-model itself is wrong: gravity, the initial state, the far rule,
     the dry contact. No correction is made in this package.
3. **The dense-mode footprint is stored twice, on both constructions.** The represented host's sump column stores what
   its control stores (pad 51.3 L in both; contour 25.2 vs 24.9 L), and the network stores V_max on top. The
   represented paired reduction exceeds the resolved one by the loam strip under the trench's footprint:
   - **pad:** 52.9 vs 56.7 L. This is archive arithmetic; A was not readable.
   - **contour:** 23.3 vs 24.9 L at L4 (23.6 / 23.4 / 23.3 L at L1 / L2 / L4). This is C3's registered prediction,
     held.
4. **The pad references' runoff meter is biased.** The Manning reconstruction on the last row over-reads each run's
   outflow by 0.39–0.69 %, which inflates the paired all-lanes reduction by 10.9 L (7.1 %). This is what made A
   unreadable. On the contour box the same meter agrees with storage to 0.4 %. **V2b's band [157, 167] L rests on the
   gap-lane value of this meter (159.4 L).** A bias of the same kind is possible; it cannot be computed per lane from
   storage. Flagged, not acted on.
5. **The capacity cap is a defect for throughflow, and M24 fixes the partition but not the arrest.**
   - On the mock the existing cap admits 14–38 % of the throughflow rate Q_a, and M24 restores it.
   - In V2b, M24 makes the storm capture, return and spill chunk-converged: capture 1547.2 / 1555.8 / 1559.4 L (spread
     12.2 L, inside W5's 2.5 % budget), against 1015.1 / 1220.9 / 1373.1 L before.
   - The end arrest moves by ≤ 0.29 L, as H-capture was registered to predict.
   - The storm wall loss rises to 85.1 / 90.8 / 93.8 L and still drifts with the interval (8.7 L).
6. **The per-chunk peak-runoff metric (A1) is an artifact.** In every run, registered and M24, it falls in the sliver
   chunk snapped to the rain switch. On a 0.01-d binned hydrograph the coupled peak is within 0.27 m³/d of its
   control's (registered; M24 at L1 +0.77).

**Bearing.**
- V2b's 38 L miss is not numerical: it is chunk-converged, and the one numerical correction (M24) does not move it.
- On both constructions its size matches the footprint double count.
- Independently of that, the contact mapping fails on matched conditions.
- The package's registered gates prevented the footprint correction (M23) from reaching D: A's identity failed on the
  reference's own runoff meter. The next registration is Arik's call (§6).

## 1. Stage A — the archives (`W4b1f_A.json`)

### A2 — the resolved wall meter (H-contact's premise)

**Setup.**
- The box is the fill box of the loam pad references: rows 0–20, columns 22–25, all layers.
- W is signed + = fill → soil. Fluxes are integrated by trapezoid over the 41 + 41 frames.
- A frame without velocities takes the next frame's rates (deviation 1: ParFlow writes zero velocity files at each
  run's initial frame).
- The closure is ΔS_fill − (top − W − bottom), against the phase's gross intake ∫|top|.

| run, phase | W net | gross out / in | wet / dry (the frame's fill head) | above / below the initial water table | sides / end | closure (of the gross intake) | validated |
|---|---|---|---|---|---|---|---|
| amp864, storm | **−68.880 L** (a gain) | +81.732 / −150.613 | +10.934 / −79.814 | −87.184 / +18.303 | −74.080 / +5.200 | +9.266 L of 4226.0 L (0.22 %) | yes |
| amp864, recession | −10.635 L | +4.355 / −14.990 | −9.776 / −0.859 | −7.383 / −3.252 | −11.880 / +1.245 | −1.041 L of 13.065 L (8.0 %) | **no** |
| amp86.4, storm | −15.586 L | +79.152 / −94.738 | +27.700 / −43.286 | −34.402 / +18.816 | −20.790 / +5.204 | +5.769 L of 1265.8 L (0.46 %) | yes |
| amp86.4, recession | −9.237 L | +4.465 / −13.702 | −8.528 / −0.709 | −6.453 / −2.785 | −10.531 / +1.294 | +0.425 L of 15.203 L (2.8 %) | yes |

The bottom is no-flow (0 exactly), and so is the y = 0 face.

**The amp864 fill gains 68.9 L during the storm** (U = 9.3 L).
- **Where it enters:** the gain comes through the wall above the fill's water level (dry part −79.8 L) and above the
  initial water table (−87.2 L). The submerged part loses 10.9 L.
- **Its likely source:** rain-wetted loam draining laterally into the fill's unsaturated zone (by its location; the
  meter does not identify a mechanism).
- **The registered prediction (W_storm ≤ 15 L soil → fill) is not held.**
- **W4b-1c's "loam sign" attribution is not withdrawn: its premise now has a meter.**
- **It is fill-K-sensitive:** 15.6 L at K_fill 86.4.

### A3 — the paired identity (G-A) and the footprint decomposition

| side | P at the end (storage) | metered | rel. | closes (≤ 5 %) |
|---|---|---|---|---|
| represented L1 / L2 / L4 | 196.429 / 196.255 / 196.129 L | dQ_all 196.618 / 196.676 / 196.382 L | −0.10 / −0.21 / −0.13 % | yes |
| resolved amp864 | **143.273 L** | edge reduction 154.164 L | **−7.06 %** | **no** |
| resolved amp86.4 | 144.044 L | 152.368 L | −5.46 % | no |

**The miss is the resolved runoff meter's, not the storage's.**
- The committed reference series' own W_soil gives ΔS = 916.900 L on amp864, against this meter's 916.907 L (the Ss
  term).
- Rain minus storage gives each run's actual outflow. The Manning reconstruction on the last row over-reads it by:

  | run | over-read |
  |---|---|
  | amp864 | +13.4 L (0.39 %) |
  | amp86.4 | +16.0 L (0.47 %) |
  | base | +24.3 L (0.69 %) |

  At rain-off the errors are −8.3 / −6.0 / +2.5 L.
- The paired all-lanes reduction is therefore inflated by 10.9 L. **A reads "not readable"** by the reading rule and
  G-A (deviation 4 records that §2.1's A3 paragraph would have read on P; the reading is unchanged).

**The clause values (reported; not the reading).**
- **(a) The represented sump column** (column 6, rows 0–18, all layers), at the end:
  - coupled − control = −0.049 / −0.050 / −0.051 L, against the control's +51.315 / +51.314 / +51.314 L;
  - the ratio is 0.00096–0.00099 (threshold 0.25);
  - below the top layer the two agree to 5e-8 relative (42.672 L): the column saturates in both.
- **(b) The excess.** E_x = P(represented L4) − P(resolved amp864) = **52.856 L**, against the base strip ΔS_strip =
  **56.729 L** (ratio 0.068).
- **(c) Outside the footprint.**
  - The represented host stores 0.66 L LESS than its control. Its P is the network's inventory (196.7 L).
  - The resolved P is the fill's 206.3 L minus the base strip's 56.7 L, minus soil deficits of 0.8 / 2.1 / 3.4 L (near /
    mid / rest).
  - The clauses would read "both".

### A1 — the decision table (budgets by deviation 3)

| quantity | label | L1 / L2 / L4 | spread | budget | adequate | resolved amp864 | L4 − resolved |
|---|---|---|---|---|---|---|---|
| gap-lane reduction @ 0.1 d | OUTCOME | 108.3 / 109.0 / 108.4 L | 0.63 | 1.25 L | yes | 121.6 | −13.2 |
| gap-lane reduction @ 0.2 d | OUTCOME | 223.2 / 217.6 / 214.5 L | 8.68 | 1.25 L | **no** | 167.5 | +46.9 |
| gap-lane reduction @ 0.6 d | OUTCOME | 222.4 / 219.0 / 216.4 L | 6.03 | 1.25 L | **no** | 167.9 | +48.5 |
| gap-lane reduction @ 0.9 d (V2b's arrest) | OUTCOME | 204.9 / 205.3 / 205.2 L | 0.44 | 1.25 L | yes | 159.4 | +45.8 |
| all-lanes reduction @ 0.2 d | OUTCOME | 218.7 / 212.8 / 209.5 L | 9.24 | 7.20 L | **no** | 162.5 | +47.0 |
| all-lanes reduction @ 0.9 d | OUTCOME | 196.6 / 196.7 / 196.4 L | 0.29 | 21.6 L | yes | 154.2 (Manning) / 143.3 (storage) | +42.2 / +52.9 |
| feature storage @ 0.1 d | OUTCOME | 95.0 / 96.7 / 97.1 L | 2.04 | 2.43 L | yes | 139.1 | −42.1 |
| feature storage @ 0.9 d | OUTCOME | 197.0 / 196.8 / 196.8 L | 0.25 | 4.92 L | yes | 206.3 | −9.6 |
| peak per-chunk runoff rate, feature (control 7.200) | OUTCOME | 8.764 / 7.754 / 9.599 m³/d | 1.85 | none | — | 7.200 | +2.40 |
| capture @ 0.6 d | INTERNAL | 1015.1 / 1220.9 / 1373.1 L | 358.0 | 34.3 L | **no** | — | — |
| returned @ 0.6 d | INTERNAL | 740.4 / 933.5 / 1077.1 L | 336.7 | 26.9 L | **no** | — | — |
| spill @ 0.6 d | INTERNAL | 1470.1 / 1280.5 / 1140.2 L | 329.9 | 28.5 L | **no** | — | — |
| net wall exchange, storm (+ out of the feature) | INTERNAL | +65.2 / +78.4 / +86.8 L | 21.5 | sign | yes | **−68.9** | +155.6 |
| fill head − far ψ, segment 9 @ 0.2–0.6 d | INTERNAL | −0.004 … +0.002 m | ≤ 0.005 | sign | **no** | — | — |

**The table's reading.**
- The end arrest and the end reduction are chunk-converged (0.44 / 0.29 L), and both sit 42–53 L above the reference.
- Mid-storm, the outcome quantities are not adequate: the 0.2-d reduction spreads 8.7 L against a 1.25 L budget.
- The represented fill fills more slowly (−42 L at 0.1 d), then overtakes.
- Every internal partition quantity fails its budget by a factor of 10.
- **The peak per-chunk runoff rate is an artifact.** In every registered run it falls in the sliver chunk snapped to
  the rain switch (dt 0.00172 / 0.00102 / 0.00003 d, carrying a 2–8 L spill). On a 0.01-d binned hydrograph the peak is
  7.469 / 7.257 / 7.207 against the control's 7.200 m³/d. The largest binned excess is 1.0–1.2 m³/d (resolved, per
  0.015-d frame: 1.389).

## 2. Stage B — capture / capacity on the mock host (`W4b1f_B.json`, `W4b1f_B_M24.json`)

**G-B PASS.**
- The reference (the implicit room, deviation 5; the registered explicit room run beside it overflows by
  5.0 / 2.5 mL on KL-b) resolves under δ-halving: ≤ 5.0e-5 relative.
- It reproduces KL-a and KL-b to ≤ 1e-9 m³ with no return, and KL-c's steady rates (2.808000 / 2.808000 /
  1.192000 m³/d).
- The coupler's books close to ≤ 5.4e-10 of the throughput.

| case | existing law, 1/288 / 1/576 / 1/1152 d | M24 | reference |
|---|---|---|---|
| KL-a (blocked, 60 L) | spill 0; captured 60.000 L | identical | 60.000 |
| KL-b (blocked, 200 L) | captured 100.100 L (ΣV_max to 1e-9) | 101.007 / 100.564 / 100.381 L (+0.91 / +0.46 / +0.28 %; the over-estimate returned) | 100.100 |
| KL-c (throughflow) | late capture **0.386 / 0.673 / 1.080 m³/d** (errors 86 / 76 / 62 %) → **fail** | 2.808 / 2.808 / 2.808 m³/d; captured 1135.0 / 1147.2 / 1150.6 L | 2.808 m³/d; 1153.2 L |
| KL-d (pulse) | captured 106.5 / 114.6 / 126.0 L (errors fall 1.15×, 1.25× per halving < 1.5×) → **fail** | 159.8 / 168.6 / 169.9 L (errors 6.2 / 1.1 / 0.33 %; ratios 5.8, 3.3) | 170.4 L |

**The mechanism.**
- A full intake segment reads as full, so the cap admits nothing. It drains by the axial transfer during the next chunk.
- One chunk of room is a head drop of Q_a·dt/(n w L) = 0.127 m at 1/288 d, against the 0.02 m bed step, so the transfer
  collapses.

**B reads "M24 justified".**

## 3. Stage C — the contour box (`W4b1f_C_*.json`)

**The construction** (deviation 6).
- A plane z_s = 1.0 − 0.02 x over 3 × 2 × 1 m, with the trench at x 1.25–1.50 for the whole y length.
- The resolved twin is 48 × 10 × 16, with the fill full depth. The represented twin is 12 × 10 × 16: sump column 5 a
  pit, kernel 4–6, ring 3 and 7, spill and return to column 6.
- Both twins carry the flat-water-table IC at 0.35 m in their own discrete frame. The pit puts the represented sump
  column 2.5 mm, and the downslope columns 5 mm, above the plane.
- n_f,eff = 0.3041, from C1-on's S_drain = **94.659 L**.

**C0 (G-C0 PASS).**
- (i) Every elementary loop sums to exactly 0 on both twins and the represented control. The pad's maximum is
  0.025 m (test v).
- (ii) Stillness: max |Δψ| = 0 and ΔS = 0 on all four runs.
  - KINSOL accepted the IC at every step: 0 Newton iterations.
  - The resolved IC's velocity field is ≤ 7.7e-13 m/d. The IC is a discrete equilibrium to round-off.
- (iii) The zero-head check: E = 0 exactly over 60 chunks at V = 0. The dry contact's seepage did not open: the band
  mean ψ is below h_ae,f.

**C1: the contact harness on the resolved histories** (`W4b1f_C_C1r.json`, after deviation 7's meter correction; the
first pass `W4b1f_C_C1.json` gave the same verdicts).

| run, phase | harness E (+ out of the fill) | metered W | U | relative error | sign | phase rule |
|---|---|---|---|---|---|---|
| C1-on (storm), filling 0–0.15 d | **+23.913 L** | **−10.052 L** | 2.574 | 3.38 | **disagrees** | fails |
| C1-on, full 0.15–0.66 d | −0.669 | −1.959 | 9.457 | 0.07 | (not read) | holds |
| C1-on, drain-down 0.66–0.9 d | +0.578 | +0.291 | 0.027 | 0.99 | agrees | fails |
| C1-off (supply, no rain), filling 0–0.3 d | +100.009 L | +75.065 L | 0.804 | 0.33 | agrees | partial |
| C1-off, drain-down 0.3–0.9 d | +71.406 L | +39.143 L | 1.253 | 0.82 | agrees | fails |

- C1-on and C1-off both read **"contact fails"**. The harness's dry part E_dry = 0 on both runs.
- The resolved storm wall again gains above the fill's water level (filling: dry −25.7 L, wet +15.7 L).
- **C reads "contact".**

**C2: the released fill** (`W4b1f_C_C2.json`; **not read**: G-C fails on L1, deviation 9).

| level | mean fill head RMS vs C1-off (filling / drain-down) | E vs W (filling / drain-down) | exchange rule | host resid / supply |
|---|---|---|---|---|
| L1 | 0.025 / 0.036 m | 95.40 vs 75.07 / 28.18 vs 39.14 L | partial | **1.48e-3** |
| L4 | 0.025 / 0.036 m | 95.46 vs 75.07 / 28.06 vs 39.14 L | partial | 6.6e-4 |

- **The diagnosis of the gate miss:** the host residual is distributed over the chunks. The largest is 0.026 L, every
  chunk was on the first rung, 78 % of it falls in the supply phase, and it halves at L4. It is the native solver's
  tolerance on a rainless run with 3 % of a storm run's throughput, not a construction defect.
- The represented fill holds 54.5 L at its peak, against the resolved fill's rise of 74.1 L.

**C3: the full forcing** (current convention only: A was not readable). Resolved: the feature (= C1-on) and the
featureless control.

| | L1 | L2 | L4 | resolved |
|---|---|---|---|---|
| paired reduction at the end (Manning, last column) | 89.495 L | 91.775 L | 92.619 L | 69.800 L |
| storage P at the end | 93.125 | 92.949 | 92.823 | 69.531 |
| represented host lanes (overlandsum) | 93.441 | 93.308 | 93.064 | — |
| E_x = P(rep) − P(res) vs the strip (the resolved control's storage over the fill footprint) | 23.59 vs 24.92 | 23.42 vs 24.92 | **23.29 vs 24.92** | — |
| exchange filling / full / drain-down | +19.85 / +30.44 / +5.33 | +21.27 / +32.30 / +5.15 | +22.01 / +33.05 / +4.73 | W −10.05 / −1.96 / +0.29 |
| network V (rain-off / end) vs resolved fill rise | 94.58 / 89.86 | 94.58 / 89.71 | 94.60 / 89.60 | 94.66 / 94.39 |
| represented sump column vs control (end) | 25.18 vs 24.92 | 25.18 vs 24.92 | 25.18 vs 24.92 | — |
| G-C (host / rain; network closure m³) | 9.4e-5; −1.4e-10 | −2.2e-4; −1.6e-10 | 6.3e-5; −2.3e-11 | — |

- **The registered check fails at every level:** the reduction is 28–33 % above the resolved one, not within 10 %.
  The exchange "contact fails" at every level. C3 does not hold.
- **The registered footprint prediction holds.** The excess is the strip's storage to 6.5 %. On this box the resolved
  meter agrees with storage to 0.4 %.
- Note: the `network_closure` field in `W4b1f_C_C3.json` is the coupler's whole-system residual, mislabelled. The
  gates read the network closure from the archives (`W4b1f_gates.json`).

## 4. Stage D — V2b with {M24} (`W4b1f_D_<level>.json`, `W4b1f_D_A1.json`)

| | L1 | L2 | L4 | W4b-1d (registered law) |
|---|---|---|---|---|
| **arrest (gap lane, end)** | **205.159 L** | **205.340 L** | **205.255 L** | 204.869 / 205.306 / 205.218 |
| all lanes | 196.814 | 196.654 | 196.392 | 196.618 / 196.676 / 196.382 |
| storm capture / returned / spill | 1547.2 / 1251.8 / 965.1 | 1555.8 / 1254.5 / 961.7 | 1559.4 / 1255.8 / 959.8 | 1015.1–1373.1 / 740.4–1077.1 / 1470.1–1140.2 |
| storm net wall exchange | +85.054 | +90.754 | +93.752 | +65.239 / +78.383 / +86.756 |
| gap reduction @ 0.2 d | 228.989 | 220.326 | 215.778 | 223.150 / 217.602 / 214.475 |
| 0.01-d binned peak (control 7.200) | 7.969 | 7.561 | 7.282 | 7.469 / 7.257 / 7.207 |
| G-D: host / rain; network closure m³; schedule | −1.2e-4; 6.1e-10; yes | −4.9e-4; 1.5e-9; yes | −2.7e-4; 3.0e-9; yes | — |

- **The arrest is outside [157, 167] at every level, and M24 moves it by ≤ 0.29 L.**
- The internal partition is now chunk-converged within W5's budgets: capture spread 12.2 L, return 4.0 L, spill 5.3 L.
- The storm exchange still drifts (8.7 L), and the mid-storm reduction's spread grows to 13.2 L.
- The per-chunk peak (72.4 / 23.6 / 11.5 m³/d) is the rain-switch sliver (dt 0.00012 d at L1, 11.3 L of spill).
- **The registered D prediction is not testable** (it was "with M23").

## 5. Deviations (prereg §7, summarised)

1. **A2's construction:** zero initial-frame velocities; the OverlandFlow top face; indexing; the wet / dry elevation.
2. **A3's details** and the reading's precedence.
3. **A1's budgets.**
4. **A note after A ran:** the A3 paragraph vs the reading rule; the reading is unchanged.
5. **B's reference room:** taken at the end head; the explicit variant reported.
6. **C's construction and readings' details**, incl. a new module for the resolved deck and `Coupler(supply=)`.
7. **The meter omitted C1-off's source;** C1 re-read from the same runs.
8. **The candidate set frozen = {M24}.**
9. **G-C's host term on the rainless C2.**

## 6. What this establishes, what it does not, and the open choices

**Established (with the stages that carry it):**
- the resolved storm wall gain and where it enters (A2);
- the represented contact's failure on matched conditions, rain on and off (C1);
- the footprint excess matching the strip on both constructions (A3 arithmetic, C3 registered);
- the throughflow defect of the capacity cap and M24's correction (B; D's partition);
- that the end arrest is insensitive to the capture law (D);
- the pad references' runoff-meter bias in paired differences (A3).

**Not established:**
- that removing the footprint double count (M23) brings V2b into its band. It was not run, because A's gate failed.
- the gap-lane bias of V2b's own target.
- a corrected contact model. C's reading forbids a correction inside this package.
- whether the contact error moves outcomes. In C3 the paired reduction's excess is the strip within 6.5 %, although the
  represented wall loses ~60 L where the resolved gains ~12 L: the exchange moves water inside the coupled system.

**The choices that need a registration (Arik's call):**
- **(a)** Re-read A on the storage-based identity: the resolved runoff meter, not the storage, failed. This would run
  M23 + D, on the evidence of A3 (b) and C3.
- **(b)** A contact-model registration (gravity, the dry contact, the initial interior state), with C1's harness and
  the contour box as its test bed.
- **(c)** Re-derive V2b's target from a storage-based or densified-frame meter before any further fitting.
- **(d)** Adopt M24 for the partition: it carries W5's delivery budget. Its rain-switch sliver needs a rule: a minimum
  chunk, or a binned hydrograph metric.

## 7. Cost and reproduction

**Awake compute for B–D** (per process, lanes in parallel): ≈ 1.4 h against the 8 h ceiling.
- B: 30 + 16 s.
- C: C0 27 s, C1 52 s, C1r 48 s, C2 246 + 900 s, C3 ≈ 1,260 s.
- D: 427 / 723 / 1,210 s.

A was analysis (2 s). Wall-clock time was ≈ 30 min of ParFlow runs (C2 / C3 / D in five parallel lanes, 11:38–12:00).

```
.venv/bin/python parflow/cases/w4b1f_loam.py --stage A --out ~/parflow-runs/w4b1f
.venv/bin/python parflow/cases/w4b1f_loam.py --stage B,B_M24 --out ~/parflow-runs/w4b1f
PARFLOW_DIR=~/parflow/install .venv/bin/python parflow/cases/w4b1f_loam.py --stage C --parts C0,C1,C1r,C2,C3 --out ~/parflow-runs/w4b1f
PARFLOW_DIR=~/parflow/install .venv/bin/python parflow/cases/w4b1f_loam.py --stage D --levels L1 --out ~/parflow-runs/w4b1f   # L2, L4 likewise
.venv/bin/python parflow/cases/w4b1f_loam.py --stage W4b1f_summary,D_A1 --out ~/parflow-runs/w4b1f
```

## 8. What was built and the suites

**Built:**
- `w4b1f_loam.py` (A–D, the harness, the evaluator) and `contour_box.py`;
- `Coupler(capacity_law=, supply=)`, both off = bit-identical;
- `HostConfig(contour=)`;
- `w4b_ladder` `box("contour")` / `chain_contour` / `lanes`, and `run_coupled` / `run_control` / `pair` `ic=` and
  `capacity_law=` (defaults unchanged).

**Tests:** `test_w4b1f_loam.py`, 17 tests.

**Suites on the final code.**
- network: 205 passed, 3 skipped, 2 xfailed (210 collected: the prior 176 + 3 + 2, `test_w4b1e_timing.py` 12,
  `test_w4b1f_loam.py` 17; nothing failed);
- cases: 207 passed.

## 9. Correction (2026-10-03, found while preparing W4b-1g's registration)

§0 item 4 and §6 said the gap-lane bias of V2b's target "cannot be computed per lane from storage". That holds for
storage alone, but this package missed a per-lane, solver-consistent meter that was in the archive:
- **What exists.** ParFlow's own `overlandsum` (the boundary outflow per cell, accumulated at every solver step and
  reset at each dump) was written for every dump interval of all three pad references: 40 storm + 40 recession files
  each.
- **Why it matters.** It is the represented host's lane meter, and it can be checked against storage.
- **What follows.** W4b-1g's stage T re-derives the target on it
  (`docs/plans/2026-10-03-W4b-1g-target-footprint-partition-contact-prereg.md` §2.1). The original text above is kept.
