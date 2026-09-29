# W4b-1c — contact elevation, the toe's receiving boundary, the storage observable, within-chunk feedback, convergence with absolute tolerances

**Pre-registration:** `docs/plans/2026-09-29-W4b-1c-contact-elevation-toe-feedback-prereg.md` (committed dc3d71f before
any build or run; §7 deviations 1–6 logged as they were found, each before the affected gate was read). **Runs:**
`~/parflow-runs/w4b1c/` — `E5_<kind>[_nosump]/` with `E5.json`; `T2_<label>/` (the resolved drain-downs, the deck
natively) and `T2net_<label>/` (the represented) with `T2.json`; `<rung>_<level>[_ctl]/` with `W4b1c_<rung>.json`.
**Machine:** Mac, ParFlow v3.15.0. **Status:** IN PROGRESS — this file is written as the gates land; every number is read
from the archives of the run named.

## 0. Verdict (filled at the end)

(pending)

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

## 5. C1′ — convergence with absolute tolerances (pending)

## 6. Validation readings (pending)

## 7. Verdict and the way forward (pending)
