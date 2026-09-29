# W4b-1c — contact elevation, the toe's receiving boundary, the storage observable, within-chunk feedback, convergence with absolute tolerances

**Pre-registration:** `docs/plans/2026-09-29-W4b-1c-contact-elevation-toe-feedback-prereg.md` (committed dc3d71f before
any build or run; §7 deviations 1–6 logged as they were found, each before the affected gate was read). **Runs:**
`~/parflow-runs/w4b1c/` — `E5_<kind>[_nosump]/` with `E5.json`; `T2_<label>/` (the resolved drain-downs, the deck
natively) and `T2net_<label>/` (the represented) with `T2.json`; `<rung>_<level>[_ctl]/` with `W4b1c_<rung>.json`.
**Machine:** Mac, ParFlow v3.15.0. **Status:** LANDED 2026-09-29 (18 coupled pairs + 2 resolved and 2 represented
drain-downs + 4 E5 runs); every number is read from the archives of the run named. Open for Codex's review and
Arik's call on §7.

## 0. Verdict

**W4b-1c as registered: the construction gates split (E5a FAIL on the host's own artefacts while the transfer is
exact on the featureless FO host; E5b FO PASS / pad FAIL; T1 PASS; P1's ratio clause FAIL; T2a FAIL; T2b PASS),
convergence C1′ FAIL on all three rungs (V3 by 0.5 L on its delivery's phase split, the pads on the arrest and the
storm leak), every validation reading diagnostic.** What landed: the face rule is ParFlow's convention, the toe's
receiving boundary is the toe row's top-cell centre (0.150 m below row 18), the storage observable is defined and
the represented V3 plateau matches the resolved fill's free water to 0.001 at every chunk level (0.3829 vs 0.3821;
the changed band [0.332, 0.432]); the pads' remaining chunk dependence is located in the one-chunk capture lag
(§5.4), which the wall feedback cannot reach; two host-construction findings (the flattened sump line has no
along-line gravity; the pad's diversion row has no integrable elevation); the represented wall wets dry clay at half
the resolved rate (T2a). Seven deviations (prereg §7), each logged before its gate was read. §7 proposes the next
registration: the capture handed to the network within its own chunk (the intake law unchanged), then the set again.
Suites: network 141 + 2 xfail, cases 204.

## 1. What was built (prereg §2, §4)

- **M9, the elevation transfer** (`Coupler(mapping="layers", elevation=True)`): each far (ring) cell is read at the fill
  layer's ELEVATION — its own row's x-face jumps above the sump column (`HostConfig.row_elevation`: ParFlow's
  terrain-following rule dℓ·(sin θ_a + sin θ_b)/(cos θ_a + cos θ_b), `face_jump`, 0.018746 m for both ring cells two
  columns from a flat sump cell on a 0.05 cross-slope: 0.00625 across the sump's own face + 0.0125), plus its row's
  surface above the segment's mean surface (a multi-row segment has one level over sloping rows; prereg §7 deviation
  4). `host.psi_at` interpolates the column's profile at the shifted depth (hydrostatic beyond the outermost centres).
  With Δz = 0 the mapping is W4b-1b's (E1–E4 re-run with the transfer on: unchanged).
- **M10, the toe reconciled** (`chain(..., profile="discrete")`, `reference.surface_profile_discrete`): the along-line
  profile by the face rule down the column beside the sump line (the kernel's flank, inside the pad's strip boxes):
  0.004 per row on the 0.02 rows, 0.11875 at the FO toe (not the nominal 0.35), and on the pad −0.002 / +0.005 /
  −0.005 / −0.02 through the diversion, berm and pad rows (the continuous profile had 0 / +0.010 / −0.020). The FO
  outfall's lip at the toe row's TOP-CELL CENTRE, 0.150 m below row 18's surface (the continuous construction had
  0.654: the toe bed). A chain at rest with that lip holds 0.380 S_drain (test T1).
- **M11, the storage observation operator** (`fill_free_water`): per fill column the water table by linear
  interpolation of p = 0 between layer centres (a saturated top cell extrapolated hydrostatically); free water =
  n_f,ref · A · (0.3125 − wt)+ with n_f,ref = S_drain/(400 cells' volume) = 0.36501; the total θ-rise from the run's
  own t = 0 field; fringe = total − free; rows 0–18 (the chain) and the toe row apart. On the F1 archive at 0.9 d:
  free 0.3821, total 0.6898, fringe 0.3077 S_drain in rows 0–18; the toe row 0.0448 free.
- **M12, the controlled-head drain-downs:** the deck knob `PF_IC_PFB` + `PF_IC_LABEL` (tag `_ic<label>`, mirrored in
  `run_feature_sweep.tag_for`, pinned), the two fields from the F1 archive's t = 0 frame (400 fill cells overwritten:
  `full` p = local depth, `low` p = depth − 0.25), a null 0.05 d storm at rate 0 and a 1.0 d recession, ss20;
  `run_coupled(..., drain_down=frac)` for the represented twins (rain 0, 1.05 d, the chain filled at t = 0).
- **M13, the feedback** (`Coupler(picard=dict(max_iter=3, tol=0.02))`): after the chunk's first sub-model advance and
  network solve, the contacts at the mid level, every sub-model restored and re-advanced, the network re-solved
  from the chunk start, until the exchange moves < 2 %; the last iterate is what the network, the host sources and
  the ledger see; the availability correction after. Diagnostics per chunk (iterations, the last change, the shift
  from the first iterate); `timing["picard"]`.
- **M14, the set and its reducer:** `--gates W4b1c` (levels L1, L2, L4, L2p = refine 0.45, L1s128, L1x = no Picard),
  `evaluate_c1c` (d2 ≤ max(tol_sci, 2·noise); the trend waived inside tolerance; the sub-model cap inside tolerance),
  `W4b1c_<rung>.json` per rung, archive-rebuilt summaries with the FO deliveries by phase and the 0.9 d plateau.
- **Also fixed on the way (prereg §7 deviation 6):** the W4b-1b mapping's dry contact with no dry BAND thickness —
  the fill's fringe top inside the top cell, which the source band excludes — ran the dry sub-model with a no-flow
  far boundary and a seepage wall, shedding its own initial water into the fill (−3e-3 m³/d on the FO chain at a
  0.15 m table, decaying; it acts whenever a channel's level is within 0.13 m of the surface: V3's recession at
  57–77 % full, the pads' at 80–89 %). The wall's parts now follow the band's partition. W4b-1b's numbers are not
  re-read; this package's runs carry the fix.

Suites after the build: network 21 new/changed tests in `test_w4b_extensions.py` (the face rule and profile (T1),
the ring elevations, `psi_at`, the transfer on the discrete sloping field for pad-loam / fo-loam / pad-clay and on
the review's manufactured field, E1 with the transfer on, the operator on a synthetic column, P1, the reducer's
rules, the tag pin); the full suites' counts in §7.

## 2. E5 — the sloping hydrostatic state under ParFlow's own convention (prereg §3; §7 deviations 4–5)

Two hosts (pad clay 0.325 m table at row 0; FO clay 0.25 m — deviation 4), each initialized with the discrete
common-elevation field p = c_k − wt_j − Δz_x(j, i) and run 0.05 d with no rain and `PrintVelocities`; then the same on
the FEATURELESS twin of each host (E5a′, deviation 5: no sump line, the face rule alone). Readings from `E5.json`:

| Host | Run | max \|v_x\| on the line's faces [m/d] | core rows 4–14 | ring Δp max over 0.05 d [m] | core | whole field Δp max | \|v_y\| sump column | E5a (≤ 1e-4, ≤ 1 mm) |
|---|---|---|---|---|---|---|---|---|
| FO | featureless (E5a′) | **5e-18** | — | **0.0000** | — | 0.0000 | (no sump) | **PASS: exact stillness** |
| FO | sumped, as registered | 1.29e-3 | **9.8e-5** | 0.0027 | **0.0008** | 0.0063 (toe row) | 2.9e-3 | FAIL as registered; core PASS |
| pad | featureless (E5a′) | 3.5e-3 | — | 0.0063 | — | 0.0850 (diversion row, col 0) | (no sump) | FAIL (the diversion) |
| pad | sumped, as registered | 3.7e-3 | 7.1e-4 | 0.0079 | 0.0037 | 0.0887 (diversion row, col 0) | 3.1e-3 | FAIL; core FAIL |

**Reading.** On the FO box without the sump line ParFlow holds the constructed field exactly still (velocities at
1e-17, no pressure change anywhere, the toe row's 0.11875 jump included): the face rule of prereg §0 IS the host's
convention, in x and y, and the transfer built on it reads the ring at the right elevation. What breaks the
registered gate is not the transfer: (i) **the flattened sump line has no along-line gravity** — with both cells'
slopes zero, ParFlow's y-faces inside the sump column carry no gravity term, while the columns beside it fall 0.004
per row; a common-elevation table then drives 3e-3 m/d along the sump column toward the up-valley end (FO: +3.0 mm
at row 0, −3.4 mm at row 19 in 0.05 d), and the disturbance reaches the ring at the line's ends (rows 0–3 and 15–19)
while rows 4–14 stay within the criteria (FO: 9.8e-5 m/d, 0.8 mm). This is a property of the W3/W4a kinematic-pit
construction of the coupled host (the sump column cannot drain down-line by gravity in the subsurface), reported
here as a finding; (ii) **the pad's diversion row has no integrable elevation** — its cells slope +0.05 across the
valley (toward the left spillway) between a row that slopes toward the line and a flat one, so the discrete gravity
field circulates around it: 85 mm of pressure change at its edge in 0.05 d WITHOUT the sump line (89 with), reaching
row 10 of the line at the millimetre level. That is the A2/B′ reference construction's own discrete geometry (the
reference decks' "hydrostatic" antecedent is not hydrostatic there either); it makes E5a unattainable on the pad box
at any tolerance below ~5 mm.

**E5a as registered: FAIL on both hosts (the miss stands). E5a′ (deviation 5): PASS on the FO host — exact on the
featureless twin, within the criteria on the sumped host's core; FAIL on the pad (the diversion).** The package
proceeds on the deviation's rule (the FO decides the transfer; the pad's residual is reported).

**E5b** (the mapping with the transfer on the END state of the sumped run, the chain at the host's table in each row,
60 chunks of fixed boundaries): FO **Ew +2.6e-4, Ed 0.000 m³/d — PASS**; pad Ew −1.58e-3, Ed 0.000 — **FAIL** by 0.6e-3,
the whole of it in the last segment (rows 18–20 straddle the diversion, whose end-state pressures had moved 11 mm in
the sump column and up to 36 mm in the ring). On the constructed field itself (the synthetic twin in the suite, pad
loam / pad clay / FO loam) the transferred mapping proposes < 1e-3 and the untransferred one > 0.02 m³/d.

## 3. T1 (archive consistency) and P1 (the feedback's mechanics)

**T1** (`test_face_rule_reproduces_the_reference_drops_T1`): the face rule gives −0.0040 per 0.02 row and −0.11875 at
the 0.02 | 1.75 toe face; the F1 field's hydrostatic row-to-row rises at 0.9 and 2.1 d are 0.0040 and 0.1187 in every
fill layer (prereg §0, read at registration). The discrete profile's plain rows equal the continuous one to 1e-5;
the lip below row 18: 0.150 (discrete) vs 0.654 (continuous). PASS as a consistency check.

**P1** (`test_picard_feedback_reduces_the_chunk_lag_P1`; prereg §7 deviation 1): the pad chain at 0.8 V_max in loam
with the table 0.10 m below its level, 10/288 d, chunks 1/288, 1/576, 1/1152:

| | ΔV drained [m³] at 1/288 | 1/576 | 1/1152 | d1 | d2 | d2/d1 |
|---|---|---|---|---|---|---|
| sequential (W4b-1b) | 0.018920 | 0.018671 | 0.018551 | 2.5e-4 | 1.2e-4 | 0.48 (first order) |
| Picard (max 8, tol 0.01) | 0.018436 | 0.018433 | 0.018410 | 3.3e-6 | 2.2e-5 | 6.8 (noise) |

The plain sequence's first-order limit (Richardson, ratio 0.48) is 0.018438 m³; Picard's value at every level is
within 5e-5 of it. The ledger closes on the mock host (resid = the exchange to 1e-9), the fixed point held at every
chunk (the last change ≤ tol, iterations < 8), dS_network = −ΔV and V0 booked. **P1 as registered: the ratio clause
FAILS (the miss stands: Picard's level differences are the sub-model's step noise, non-monotone); the other clauses
PASS; the added reading (the coarsest Picard chunk reproduces the converged sequential answer) is recorded as added.**

## 4. T2 — controlled heads (prereg §2.4, §3; §7 deviation 7)

**The resolved `full` run** (`T2_full/summaries/trench_clay_feat_w0.3_td0.3_fo_toe0.35_icfull_sd0.05_rr0_rd1_g48x20x16.npz`;
both phases complete, 165 + 192 solves, no failures, ss20): the saturated fill in the deck's antecedent box drains
into the CLAY, not through the toe. Free water in rows 0–18 (the §1 operator): 0.950 at t = 0, 0.422 at 0.0125 d,
0.279 at 0.05, 0.169 at 0.10, 0.089 at 0.15, 0.003 at 0.30, 0.000 from 0.5 d; the toe row's free water 0.050 → 0.014;
the total θ-rise in rows 0–18 −0.79 S_drain at 1.05 d (the fill ends drier than its saturated start). The fill's
water table stands 1.2 cm above the lip at 0.0125 d and below it from 0.025 d on, then leaves the fill; the toe's
top cell reads −0.0005 m by 0.05 d and −0.19 m at the end. Overland outflow after the initial 3 cm pond on the toe row:
≈ 2 L in the first 0.1 d, nothing after. So the wall (the clay at −0.35 … −0.65 m of suction beside a saturated
fill) takes the whole store in 0.1–0.3 d; there is no lip plateau in this host — prereg §7 deviation 7: **T2a's lip
clause FAILS as registered (unevaluable); the comparison clause is a controlled-head test of the WALL** (the radial
sub-model against the resolved 3-D wetting of dry clay). The represented twins and the `low` case: below.

**T2a′, the represented twin** (`T2net_full/`, the FO chain at V_max on the antecedent host, Picard on, 51 chunks of
1/48 d): the outfall takes the water above the lip in the first chunk (Q_outlet 0.0420 m³ = 0.368 S_drain over the
run, almost all at once) while the wall takes 0.0240 m³ in that chunk (1.15 m³/d at a wet head of 0.09 m against a
ring at −0.44 m) and 0.10–0.24 m³/d afterwards (0.0719 m³ in all); the vessel: 1.000 → 0.433 (0.021 d) → 0.363
(0.05) → 0.241 (0.15) → 0.144 (0.3) → 0.068 (0.5) → 0.001 S_drain (1.05 d). Books: resid 1.5e-4 of V0, the availability
gap 0.3 % before and 0 after the correction, closure 0.

| T2a | 0.05 d | 0.15 d | 0.5 d | 1.05 d | toe delivery [m³] | water table at 1.05 d |
|---|---|---|---|---|---|---|
| resolved free water (rows 0–18) / S_drain | 0.279 | 0.089 | 0.000 | 0.000 | **0.0404** (0.355 S_drain, 0.030 of it in the first 0.0125 d) | none (below the fill) |
| represented V / S_drain | 0.363 | 0.241 | 0.068 | 0.001 | **0.0420** (0.368 S_drain) | none |
| free − V | −0.084 | **−0.152** | −0.068 | −0.001 | | criterion ± 0.02 m of −0.150: unevaluable |

**T2a: FAIL as registered** — the comparison clause misses at 0.15 and 0.5 d (0.152 and 0.068 against 0.05) and the
lip clause has no water table to read (deviation 7). What the run does show: (i) the volume the toe passes from a
full fill before the walls take the rest is the SAME in both constructions (0.0404 resolved, 0.0420 represented:
the lip at the toe row's top-cell centre releases what the resolved toe releases — an observation, not a registered
clause); (ii) the represented wall is about half as fast as the resolved clay in the 0.02–0.3 d window (the vessel
holds 0.24 where the fill holds 0.09 at 0.15 d), i.e. the radial sub-model's wetting of dry clay from a 0.09 m head
runs at 0.1–0.24 m³/d where the 3-D clay takes 0.25–0.4 m³/d, and both stores are gone by 0.5–1 d. A wall-dynamics
finding for the sub-model's package (W4b-1d), outside this one's saturated-regime scope.

**T2b / T2b′** (`low`: the fill's table 0.25 m down, below the lip everywhere; the chain at V_max/6): the resolved toe
passes **0.0000 m³** (no overland outflow at all) and the represented Q_outlet is **0.0000** — the lip holds on both
sides; the free water: resolved 0.190 → 0.014 (0.05 d) → 0 (0.15 d); represented 0.167 → 0.084 → 0.033 → 0 (0.5 d);
ΔS_free,ref −0.190 vs ΔV_net −0.167 at 1.05 d, |difference| 0.023 ≤ 0.03. **T2b: PASS as registered**, with two
caveats stated: the 0.023 is the two conventions' offset at that table depth (the operator's 0.3125 m fill against the
vessel's 0.30 with its n_f scaled: the same table depth reads 0.190 and 0.167 at t = 0), not a wall result; and at
1.05 d both stores are empty, so the clause is met trivially — the wall's timing (the represented store still 0.033
at 0.15 d where the resolved is 0) is the same factor-of-two finding as T2a's.

## 5. C1′ — convergence with absolute tolerances (prereg §2.6, §3; the reducer `evaluate_c1c`)

Every run: the layer mapping with the elevation transfer, the discrete profile and lip, the band-consistent wall
parts, the Picard feedback (max 3, tol 2 %) except L1x; velocities on; the matched featureless control on the same
schedule. 18 coupled pairs, ≈ 1 h wall on three rungs in parallel. Quantities in m³ (the plateau a fraction);
d1 = |L1 − L2|, d2 = |L2 − L4|, noise = |L2 − L2p| (refine 0.45), cap = |L1s128 − L1|; tol_eff = max(tol_sci, 2·noise);
PASS ⇔ d2 ≤ tol_eff ∧ (d2 ≤ 0.6 d1 ∨ d1 ≤ tol_eff) ∧ cap ≤ tol_eff.

### 5.1 V2 — clay amputated trench (pad): **C1′ FAIL** (5 of 8 quantities)

| level | chunks | wall s | Picard it. | V_storm_end | dS_network | wet storm | wet rec | pending | edge runoff | gap lane | ΔQ_gap |
|---|---|---|---|---|---|---|---|---|---|---|---|
| L1 | 263 | 309 | 1.19 | 0.2089 | 0.1844 | 0.0141 | 0.0358 | 0.0000 | 3.9241 | 3.4864 | 0.1840 |
| L2 | 522 | 604 | 1.14 | 0.2088 | 0.1908 | 0.0212 | 0.0199 | 0.0014 | 3.9166 | 3.4795 | 0.1914 |
| L4 | 1042 | 948 | 1.12 | 0.2087 | 0.1966 | 0.0261 | 0.0177 | 0.0000 | 3.9108 | 3.4739 | 0.1969 |
| L2p | 579 | 505 | 1.14 | 0.2071 | 0.1932 | 0.0222 | 0.0203 | 0.0000 | 3.9156 | 3.4786 | 0.1922 |
| L1s128 | 263 | 422 | 1.19 | 0.2089 | 0.1850 | 0.0141 | 0.0345 | 0.0000 | 3.9243 | 3.4866 | 0.1841 |
| L1x (no Picard) | 263 | 136 | — | 0.2054 | 0.1878 | 0.0130 | 0.0470 | 0.0000 | 3.9247 | 3.4861 | 0.1842 |

| quantity | d1 | d2 | noise | cap | tol_sci | tol_eff | d2/d1 | PASS |
|---|---|---|---|---|---|---|---|---|
| V_storm_end | 0.1 mL | 0.2 mL | 1.7 L | 0 | 2.1 L | 3.4 L | — | yes |
| dS_network | 6.4 L | 5.8 L | 2.4 L | 0.6 L | 2.1 L | 4.8 L | 0.92 | **no** |
| exchange wet, storm | 7.1 L | 4.9 L | 0.9 L | 0.02 L | 2.1 L | 2.1 L | 0.69 | **no** |
| exchange wet, recession | 15.9 L | 2.2 L | 0.4 L | 1.2 L | 2.1 L | 2.1 L | 0.14 | **no** (by 0.1 L) |
| exchange dry | 0 | 0 | 0 | 0 | 2.1 L | 2.1 L | — | yes |
| pending | 1.4 L | 1.4 L | 1.4 L | 0 | 2.1 L | 2.9 L | 1.0 | yes |
| edge runoff | 7.5 L | 5.8 L | 1.0 L | 0.2 L | 4.2 L | 4.2 L | 0.77 | **no** |
| gap lane | 6.9 L | 5.6 L | 0.9 L | 0.2 L | 4.2 L | 4.2 L | 0.81 | **no** |

### 5.2 V3 — fo6 toe drop, clay: **C1′ FAIL** (1 of 10 quantities, the recession delivery, by 0.5 L)

| level | chunks | wall s | Picard it. | V_storm_end | dS_network | wet storm | wet rec | edge runoff | delivery at rain-off | recession delivery | plateau 0.9 d | ΔQ_edge |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| L1 | 257 | 319 | 1.12 | 0.0968 | 0.0436 | −0.0200 | −0.0154 | 0.6183 | 2.6827 | 0.0890 | 0.3828 | 2.8043 |
| L2 | 513 | 633 | 1.07 | 0.0987 | 0.0436 | −0.0174 | −0.0153 | 0.5807 | 2.7300 | 0.0796 | 0.3829 | 2.8424 |
| L4 | 1023 | 1000 | 1.05 | 0.0963 | 0.0437 | −0.0170 | −0.0151 | 0.5806 | 2.7350 | 0.0737 | 0.3829 | 2.8423 |
| L2p | 569 | 526 | 1.07 | 0.0964 | 0.0436 | −0.0172 | −0.0152 | 0.5806 | 2.7306 | 0.0784 | 0.3829 | 2.8422 |
| L1s128 | 257 | 452 | 1.12 | 0.0968 | 0.0436 | −0.0199 | −0.0156 | 0.6182 | 2.6827 | 0.0891 | 0.3828 | 2.8044 |
| L1x (no Picard) | 257 | 127 | — | 0.0972 | 0.0437 | −0.0205 | −0.0151 | 0.6184 | 2.6828 | 0.0886 | 0.3829 | 2.8042 |

| quantity | d1 | d2 | noise | cap | tol_sci | tol_eff | d2/d1 | PASS |
|---|---|---|---|---|---|---|---|---|
| V_storm_end | 1.8 L | 2.4 L | 2.2 L | 0.06 L | 1.1 L | 4.5 L | 1.31 | yes (inside tol_eff) |
| dS_network | 7 µL | 3 µL | 0.5 µL | 0.3 µL | 1.1 L | 1.1 L | 0.50 | yes |
| exchange wet, storm | 2.6 L | 0.4 L | 0.1 L | 0.02 L | 1.1 L | 1.1 L | 0.15 | yes |
| exchange wet, recession | 0.1 L | 0.2 L | 0.1 L | 0.2 L | 1.1 L | 1.1 L | 1.65 | yes |
| exchange dry, pending | 0 | 0 | 0 | 0 | 1.1 L | 1.1 L | — | yes |
| edge runoff | 37.6 L | 0.1 L | 0.06 L | 0.03 L | 0.278 | 0.278 | 0.00 | yes |
| delivery at rain-off | 47.3 L | 5.0 L | 0.6 L | 0.03 L | 0.278 | 0.278 | 0.11 | yes |
| recession delivery | 9.4 L | **5.9 L** | 1.2 L | 0.03 L | 5.4 L | 5.4 L | 0.62 | **no** (by 0.5 L) |
| plateau at 0.9 d | 6e-5 | 3e-5 | 4e-6 | 2e-6 | 0.010 | 0.010 | 0.50 | yes |

### 5.3 V2b — loam amputated trench (pad)

| level | chunks | wall s | Picard it. | V_storm_end | dS_network | wet storm | wet rec | pending | edge runoff | gap lane | ΔQ_gap |
|---|---|---|---|---|---|---|---|---|---|---|---|
| L1 | 250 | 377 | 1.26 | 0.2075 | 0.1927 | 0.0694 | −0.0036 | 0.0028 | 3.3770 | 2.9905 | 0.1775 |
| L2 | 499 | 767 | 1.22 | 0.2075 | 0.1913 | 0.0807 | 0.0119 | 0.0013 | 3.3624 | 2.9750 | 0.1947 |
| L4 | 996 | 1171 | 1.15 | 0.2084 | 0.1975 | 0.0879 | 0.0096 | 0.0000 | 3.3537 | 2.9662 | 0.2022 |
| L2p | 554 | 676 | 1.21 | 0.2076 | 0.1937 | 0.0820 | 0.0114 | 0.0000 | 3.3611 | 2.9738 | 0.1959 |
| L1s128 | 250 | 500 | 1.26 | 0.2075 | 0.1927 | 0.0694 | −0.0036 | 0.0028 | 3.3770 | 2.9905 | 0.1775 |
| L1x (no Picard) | 253 | 157 | — | 0.2077 | 0.1830 | 0.0676 | 0.0666 | 0.0000 | 3.3750 | 2.9862 | 0.1818 |

**C1′ FAIL** (5 of 8 quantities):

| quantity | d1 | d2 | noise | cap | tol_sci | tol_eff | d2/d1 | PASS |
|---|---|---|---|---|---|---|---|---|
| V_storm_end | 0.04 L | 0.9 L | 0.06 L | 0 | 2.1 L | 2.1 L | 19.9 | yes (inside tol) |
| dS_network | 1.4 L | 6.2 L | 2.4 L | 0 | 2.1 L | 4.8 L | 4.4 | **no** |
| exchange wet, storm | 11.3 L | 7.2 L | 1.3 L | 0 | 2.1 L | 2.6 L | 0.64 | **no** |
| exchange wet, recession | 15.4 L | 2.3 L | 0.4 L | 0 | 2.1 L | 2.1 L | 0.15 | **no** (by 0.2 L) |
| exchange dry | 0 | 0 | 0 | 0 | 2.1 L | 2.1 L | — | yes |
| pending | 1.5 L | 1.3 L | 1.3 L | 0 | 2.1 L | 2.5 L | 0.84 | yes |
| edge runoff | 14.6 L | 8.7 L | 1.3 L | 0 | 1.0 L | 2.6 L | 0.59 | **no** |
| gap lane | 15.5 L | 8.8 L | 1.3 L | 0 | 1.0 L | 2.5 L | 0.57 | **no** |

The loam sub-model never hits its step cap (L1s128 ≡ L1 to 1e-9). **The feedback's effect on V2b is large in the
recession:** without it (L1x) the full vessel's wall, read at the chunk-start level, drained 66.6 L in the
recession; with it −3.6 L at L1, then +11.9 (L2) and +9.6 L (L4) — the sequential value was six times the
converged one, and the L1 feedback overshoots it by 13 L; the arrest moved 0.1818 → 0.1775 at L1 with it.

### 5.4 What the levels say

- **V3 converges on its state:** the end storage (3 µL), the plateau (3e-5), the recession wall exchange (0.2 L),
  the total delivery (2.8087 at L4 vs 2.8096 at L2) — and misses only on the split of that delivery between the
  storm and the recession (0.089 → 0.080 → 0.074 m³, first order, 5.9 L against 5.4), which is the timing of the
  outfall's response to the lag of the capture, not the amount. The feedback changes V3 by ≤ 0.5 L anywhere
  (L1x vs L1): the FO chain, never full, never needed it.
- **The pads do not converge in the chunk, for the same reason as in W4b-1b, now located.** The vessel fills to
  within 1–2 % of V_max in the storm and stays there while the wall drains it; the captured water arrives ONE
  CHUNK LATE (plan §3.6 step 1: "capture is exact by construction; it lags one chunk"), so the vessel's steady level
  sits below the rim by a chunk's wall loss: V/V_max at 0.15 d 0.978 (L1) / 0.983 (L2) / 0.987 (L4), the wall's
  head 0.3278 / 0.3317 / 0.3345 m at 0.3 d — 6.7 mm between L1 and L4. The ring beside it moves 3 mm with the
  schedule (0.3319 / 0.3337 / 0.3350: the host's own schedule sensitivity). The wall's exchange is the DIFFERENCE
  of these two nearly equal heads (−4.0 mm at L1, −2.0 at L2, −0.5 at L4 at 0.3 d), and E2's 0.31 m³/d per 5 cm
  turns each millimetre into 6 L per day: the late-storm wall turns from a gain (L1: the cumulative storm leak falls
  from 0.019 at 0.15 d to 0.014 at rain-off) to a loss (L4: 0.023 → 0.026). That is the storm-leak drift (0.014 →
  0.021 → 0.026), the arrest drift (0.184 → 0.191 → 0.197) and the recession-leak convergence (0.036 → 0.020 →
  0.018: once the storm stops the lag stops mattering). The Picard feedback removed the wall's OWN lag (L1x → L1:
  the recession leak 0.047 → 0.036, the end storage 0.188 → 0.184) and left the arrest untouched (0.1842 → 0.1840),
  because the lag that sets the storm level is in the inflow, which the feedback does not see. First-order
  extrapolation of the L2 → L4 trend (ratio 0.81 for the arrest) puts V2's converged arrest near 0.22 m³ — the
  reference's 0.217–0.223 — but a ratio that close to 1 makes that a guess, recorded as such.
- **V2b's storm leak** (0.069 → 0.081 → 0.088 m³) is the same lag drift on top of the filling-phase loss the
  W4b-1b review located (head − far +0.195 … +0.209 m at 0.1 d with the wall at 0.75–0.88 m³/d; 0.077–0.082 of the
  storm's loss done by 0.15 d at every level, i.e. the ring is still dry when the vessel fills, and the dry contact
  never opens). The transfer and the partition fix cut it by a third against W4b-1b (0.107–0.128 → 0.069–0.088); its
  sign is still the opposite of the reference's 0.042 gain; that part is the sub-model's missing rain-fed vertical
  input (record W4b-1b §4), outside this package (W4b-1d).
- **The schedule probe worked as a floor:** the host's schedule noise at level 2 is 1–2.4 L on the pads' storage
  quantities and 2.2 L on V3's rain-off storage (which the noise term absorbed), 0.06–1 L on runoff and delivery.
  The sub-model's step cap moves nothing beyond 1.2 L (V2's recession leak).

## 6. Validation readings (prereg §3: conditional on the rung's C1′; where C1′ fails, DIAGNOSTIC only)

| rung | observable | L4 | L2 | L1 | band | reading |
|---|---|---|---|---|---|---|
| V2 | ΔQ_gap [m³] (unchanged) | 0.1969 | 0.1914 | 0.1840 | [0.189, 0.231] (ref 0.217–0.223) | in band at L4 and L2, below at L1 — **diagnostic** (C1′ FAIL): the band pass rides on the non-converged storm leak |
| V2b | ΔQ_gap [m³] (unchanged) | 0.2022 | 0.1947 | 0.1775 | [0.157, 0.167] (ref 0.16) | above the band at every level — **diagnostic**; the storm wet loss 0.088 at L4 (W4b-1b: 0.128) is a third smaller under the transfer and the partition fix, its sign still opposite to the reference's 0.042 gain |
| V3 | CQ [m³] (unchanged) | 2.8087 | 2.8096 | 2.7717 | [2.27, 3.40] (ref 2.838) | in band at every level, −1.0 % of the reference at L4 — **diagnostic** (C1′ FAIL by 0.5 L on the phase split); the recession delivery 0.074 vs the reference's 0.054 (W4b-1b: 0.096) |
| V3 | plateau at 0.9 d, V/S_drain rows 0–18 (**CHANGED observable**, §1's operator) | 0.3829 | 0.3829 | 0.3828 | [0.332, 0.432] (ref free water 0.3821) | inside the band at every level, converged to 3e-5, 0.0008 above the reference — **diagnostic** by the letter (C1′ FAIL); the represented plateau derived in prereg §0 (0.380) and the resolved free water agree. The W4b-1 band [0.59, 0.89] on the total θ-rise is not applicable to a vessel without a fringe; the reference's total 0.690 and fringe 0.308 stand beside it as the unrepresented store |


## 7. Verdict and the way forward

**As registered:** E5a FAIL on both hosts (the transfer is not what fails: E5a′ is exact on the featureless FO host
and within the criteria on the sumped host's core; the flattened sump line's missing along-line gravity and the
pad's non-integrable diversion are what fail it — two host-construction findings); E5b PASS (FO) / FAIL (pad, over
the diversion); E1–E4 PASS with the transfer on; T1 PASS; P1 FAIL on its ratio clause (the sub-model's step noise),
PASS on the others; T2a FAIL (the antecedent clay takes the fill in 0.1–0.3 d; no lip plateau to read; the
represented wall half as fast as the resolved in the 0.02–0.3 d window, both toes passing the same 0.04 m³);
T2b PASS (trivially); **C1′ FAIL on all three rungs** — V3 by 0.5 L on one quantity of ten (the storm/recession
split of its delivery), the pads on five of eight with the arrest drifting 5–8 L per halving; every validation
reading therefore **diagnostic**: V2 inside its band at L2/L4 on a non-converged leak, V2b above its band at every
level, V3's delivery in band at −1 % of the reference and its plateau — the CHANGED observable — converged to 3e-5
and 0.0008 above the resolved fill's free water. Seven deviations, all logged before the affected gate was read;
no criterion changed after a miss; C3′ not run (budget). Package cost: build ≈ 3 h, runs ≈ 1.3 h wall.

**What is established.** (i) The face rule dℓ(sin a + sin b)/(cos a + cos b) IS ParFlow's terrain-following
convention (velocities at 1e-17 on a field built with it), so the contact transfer and the discrete profile rest on
the host's own arithmetic; the resolved toe's exit is the toe row's top-cell centre, 0.150 m below row 18, and a
chain resting on that lip holds 0.380 S_drain where the resolved fill holds 0.382 of FREE water — the receiving
boundary and the storage observable are consistent with each other and with the F1 archive, and the coupled V3 rung
reproduces the plateau at every chunk level. (ii) The remaining chunk dependence of the pads is the ONE-CHUNK LAG OF
THE CAPTURE, not the wall: it holds the vessel's storm level a chunk's wall loss below the rim (6.7 mm of head
between L1 and L4), and the wall, being the difference of two nearly equal heads, converts millimetres into litres.
The Picard feedback removed the wall's own lag (the recession leak of the pads, V2b's by 60 L at L1) and could not
touch the inflow's. (iii) The sump line's zeroed slopes remove the subsurface's along-line gravity under the line
(3e-3 m/d toward the up-valley end in a hydrostatic state), and the pad's diversion row has no integrable
elevation — both properties of the host boxes as built, to be carried into the acre-grid design. (iv) The wet wall
into dry clay from a full fill runs at half the resolved rate; the dry contact never opens; V2b's sign stays wrong.
(v) A W4b-1b construction defect (the dry contact without a dry band layer) is fixed.

**The way forward (Arik's call; nothing registered here):**
1. **Remove the capture lag without touching the intake law:** the network's inflow in chunk k = the drain's
   REQUEST for chunk k (pond/dt·dt per cell, what the pond-only drain asks the host to remove), reconciled after
   the host chunk with what the host actually removed (the difference booked into chunk k+1's inflow). Every chunk
   of this package removed exactly its request (no trips), so the reconciliation would have been zero; the order of
   the coupling loop is otherwise unchanged and the ledger stays exact. Then the convergence set again; the
   pads' arrest is expected to stop drifting (the extrapolated V2 arrest ≈ 0.22 lands on the reference's 0.217–0.223
   if the trend holds — a guess, to be tested, not a target).
2. **The sub-model's rain-fed vertical input and its wetting rate in dry soil** (W4b-1d): the V2b sign and the T2a
   factor of two; a shorter radial domain slaved to the kernel column's own state, or a vertical source term; gated
   on T2a re-registered as a wall test (the lip clause dropped) and on a V2b filling-phase budget.
3. **The host boxes' discrete gravity:** decide, before W5's acre grid, whether the sump line keeps zero slopes
   (a flat trench in the subsurface) or takes the terrain's slopes with the pit held by another device (Manning,
   a sink); and record that the A2/B′ diversion is non-integrable in ParFlow's terrain-following form.
4. Owed and untouched: C3′ (the pad column's dense-output recession chunk), F1's CQ cadence rerun, the fill's
   retention curve (W5; the fringe 0.308 S_drain remains the unrepresented store beside V3's plateau).
