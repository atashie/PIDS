# W4b-3f record: the capture residual's tail under G4 (archive only)

**Date:** 2026-12-14. **Pre-registration:** `docs/plans/2026-12-13-W4b-3f-capture-tail-prereg.md` (draft `9245bf2`, §10 `c68423a`,
§11 `e7f9643`, §12 `b8884a1`, §13-1 `524165b`, §13-2 `fb889e7` and `bc585d3`). **Driver:** `parflow/cases/w4b3f.py` (`d62e55c`,
§13-1 fix `da92121`, §13-2 fix `fbcc7fa`); tests `network/tests/test_w4b3f.py` (`12a28c9`, `a324837`, `e1acda4`, `97c655d`).
**Source archive (read only):** `~/parflow-runs/w4b3e/` (W4b-3e's A3 and A1, the correction record). **This package's archive:**
`~/parflow-runs/w4b3f_a3/` (attempt 3): `W4b3f_B.json` (sha256 9fb097f5a9da1550...), `W4b3f_A.json` (2af12e5bb915430c...), their
seals. Attempts 1 and 2: `~/parflow-runs/w4b3f/`, `~/parflow-runs/w4b3f_a2/` (§1).

## 0. What this shows

- **No capture flag stalls.** At every one of the 207 capture-limited flags (A3's 39, A1's 168), the capture residual E still
  decreases over evaluations 17–32. The late rate ρ_late = (E_32/E_24)^(1/8) is 0.84–0.99. No flag reads "flat", "late plateau",
  "growing" or "late rebound".
- **A1's tails are smooth and slow.** For 161 of A1's 168 flags, E does not increase at any step from evaluation 17 to 32. Their median
  ρ_late is 0.962. A1's flags end further from the tolerance than A3's because they start further from it (median E_17
  1.46e-6 m³ against 7.8e-7 m³) and contract more slowly. They do not stall.
- **A3's tails are faster and often not monotone.** Median ρ_late is 0.950. 23 of 39 flags carry the oscillating flag (four or more
  sign changes of the step). The segment that holds the maximum gap changes often (median 18 switches in the oscillating flags, 11 in
  the others).
- **The scale differs between the arms.** At A3's flags, E is of the order of the host's summed domain balance residual H: 17 flags
  read "E ≤ H", 21 "H < E ≤ 10 H", 1 "E > 10 H" (median E/H 1.9). At A1's flags, H is about 7e-9 m³, and all 168 read "E > 10 H"
  (median E/H 118). These are magnitude comparisons only (§10-1). H does not bound a segment's capture error.
- **All three predictions miss.** P1: 19 "slow", 20 "contracting". P2: 0 successes. P3: 1 success. §7 has the counts.
- **The extrapolation (§10-2; only if the late rate stays constant):** the additional evaluations to the tolerance are n* median 16
  for A3 (1 to 84) and 49.5 for A1 (16 to 195). With a budget of 64 evaluations, 31 of A3's 39 and 82 of A1's 168 would reach the
  tolerance under this assumption.

## 1. Execution

**Order.** Registration, two Codex prereg reviews (§10, §11), Arik's "Build now", the build with tests first (§12), B, stage A, this
record. Three attempts. Each failure is logged before its repair, and Arik made the call each time.

| attempt | archive | B | stage A | cause of the failure | deviation |
|---|---|---|---|---|---|
| 1 | `w4b3f/` | failed (2.99 h) | not run | my collected-node count read only node ids, but pytest printed per-file counts; `test_w4b2q::test_U11` read W4b-2r's R3 `overlandsum` files, which my 2026-12-13 cleanup deleted | §13-1 |
| 2 | `w4b3f_a2/` | passed (3.08 h) | refused, nothing saved | my trace scope: the check of W4b-3e's seals (1,860,744 files) ran inside the input trace; the construction's `bp1_2s_open.npz` was not bound | §13-2 |
| 3 | `w4b3f_a3/` | passed (3.09 h) | saved and sealed (1,384 s) | none | none |

**Attempt 3's B.** The package tests: 38 of 38. The cases suite: 207 of 207. The network suite: 2,023 collected, 2,020 passed, and
3 skipped. The skips are exactly the frozen ones: `test_v1c_a2_weakest_rung_registered_failure`,
`test_band_mapping_preserves_hydrostatic_equilibrium` and `test_U11_the_resolved_budget_reader_given_r3_reproduces_w4b2a_s_r3_budget`.
It ran unbatched with 197.5 GB free. The source closure (70 files) was frozen. The manifest passed with 13 bound comparators. The
executable guard passed. B started at 14:18:55 and ended at 17:24:30.

**Power.** B and A were launched on AC. B also ended on AC. **During attempt 3's B, the Mac ran on battery for about 2 minutes**
(about 15:13 to 15:15; the battery stayed at 100 %). I told Arik, and he answered: "we are back on AC; proceed".

**Lost coverage (§13-1).** U11 (W4b-2q's resolved-budget reader on W4b-2r's R3) skips while its deleted `overlandsum` inputs are
absent. Its coverage is lost. The suite reads six more of the cleaned archives (w4b2y, w4b2a, w4b3b_a2, w4b2m, w4b2h, w4b2e). Those
tests passed, because they read records, streams and `coupled.npz`, which the cleanup kept.

**Stage A's binding.** W4b-3e's seals were checked before the trace (A3, A1 and the correction record all pass). The reading traced
6 inputs: both streams, both `coupled.npz`, the correction record and `bp1_2s_open.npz`. All 6 were in B's manifest with its digests.
The manifest was checked again at the exit, and it passed.

**The exposure log.** Before stage A, three runs computed a reading in memory: §12's crash-only run, §13-2's diagnostic and §13-2's
timing run. They printed only key names, counts, paths and times. Stage A's first output was the line with the populations and the
three scores.

## 2. The populations

All four populations reproduce the registered counts (by attempt id, from the sealed correction record and streams). The raw events
are unique, and every member was read.

| population | members | read | note |
|---|---|---|---|
| F3: A3's booked flags | 39 | 39 | all at depth 2; all capture-limited at the end (25 capture-limited and 14 both at the eighth) |
| F1: A1's capture-limited booked flags | 168 | 168 | all at depth 2; capture-limited at the eighth and at the end |
| A1's head-limited flag (reported apart) | 1 | 1 | r = 1.71 at the end |
| C3: A3's converged continued attempts | 59 | 59 | n = 9 to 31 |
| C1: A1's | 179 | 179 | n = 10 for 171 of them |

## 3. Q1: the tail over evaluations 17–32

| | F3 (A3, 39) | F1 (A1, 168) |
|---|---|---|
| trend label | contracting 20, slow 19 | slow 87, contracting 81 |
| oscillating flag (n_rev ≥ 4) | 23 (slow 14, contracting 9) | 0 (n_rev = 0 for 161) |
| E non-increasing at every step | 10 | 161 |
| ρ (17→32), median (min–max) | 0.917 (0.873–0.964) | 0.965 (0.930–0.983) |
| ρ_early (17→24) | 0.895 (0.771–0.970) | 0.967 (0.891–0.992) |
| ρ_late (24→32) | 0.950 (0.845–0.986) | 0.962 (0.920–0.988) |
| ρ_late in [0.94, 0.96] | 11 | 82 |
| E_17 [m³], median (min–max) | 7.8e-7 (2.8e-7–1.65e-6) | 1.46e-6 (6.9e-7–1.92e-6) |
| E_32 [m³] | 2.3e-7 (1.01e-7–4.56e-7) | 8.9e-7 (2.57e-7–1.15e-6) |
| n* (extrapolation), median (min–max) | 16 (1–84) | 49.5 (16–195) |
| n* ≤ 16 / ≤ 32 / > 64 | 20 / 31 / 1 | 1 / 82 / 83 |
| head residual r over 17–32, maximum | 0.47 | 0.17 |
| maximiser switches, median (min–max) | 17 (5–26) | 6 (2–7) |

**The boundary.** The "slow" and "contracting" bins divide at ρ_late = 0.95. Of A3's flags, 11 have ρ_late within 0.94 to 0.96. Of
A1's flags, 82 do. Thus the split between the two labels is not robust. The robust result is that every rate is below 1 and above 0.84.

**A1's head-limited flag (reported apart).** Over evaluations 17–32 its E grows from 3.3e-10 to 3.1e-8 m³ (window maximum
3.8e-8 m³; at evaluation 1 it was 8.9e-5 m³). This is below the tolerance throughout the window. The label is "growing" with the
oscillating flag. Its head residual ends at 1.71. Its two host pieces used 369 and 474 nonlinear iterations, and both pieces had
failures before they converged.

## 4. Q2: the scale at the last evaluation

| | F3 (A3) | F1 (A1) |
|---|---|---|
| H = Σ \|resid_ss\| over the two piece rows [m³], median (min–max) | 1.37e-7 (1.9e-8–1.02e-6) | 7.1e-9 (2.2e-9–1.27e-8) |
| rows joined (one row, pieces 0 and 1, each owned) | 39 of 39 | 168 of 168 |
| scale label | E ≤ H 17; H < E ≤ 10 H 21; E > 10 H 1 | E > 10 H 168 |
| E/H, median (min–max) | 1.9 (0.17–16.5) | 118 (20–432) |
| booked capture R at the gap segment [m³], median | 7.7e-5 | 1.4e-4 |
| E/R, median (min–max) | 0.25 % (0.07–0.68 %) | 0.64 % (0.48–1.32 %) |

**What the scale shows.** At A3's flags, the 1e-7 m³ capture tolerance is of the same order as the host's summed domain balance
residual for the same evaluation. At A1's flags, the host's residual is about two orders smaller than E. This is a magnitude
comparison of two different quantities (§10-1, §8). It does not show that A3's capture gap is host noise.

## 5. Variation and scale (reported)

- **The gap is a capture change (§11-5).** In every flag's window the carry is constant and no target is clipped. Thus, under M47,
  the gap at evaluation i equals |R_{i−1} − R_i| at that segment. At the last evaluation, the capture change at the gap segment equals
  E_32 exactly (relative difference 0.0 in all 207). The largest capture change in the window is 1.2 to 9.4 times E_32 at A3
  (median 2.3) and 1.25 to 2.8 times at A1 (median 1.6).
- **The pond scale.** E over the pond volume at the gap segment's sump cells, per piece, is 0.05–0.53 % at A3 (medians 0.12 % and
  0.29 %) and 0.15–1.30 % at A1 (medians 0.33 % and 1.01 %). Every flag's segment has sump cells.
- **The gap segment.** A3's maxima spread over 8 segments. A1's are at segment 12 (84), 10 (79) and 15 (5).
- **KINSOL per piece (§11-2).** A3: 7 of 78 piece records had failures before convergence. Every last return code is 1. Steps 16–32,
  nonlinear iterations 16–136. A1: no failures; steps 16–21, nonlinear iterations 16–44. The printed `fnorm` is an L2 norm, not the
  stopping norm.

## 6. Q3: the controls (descriptive; selected by their convergence)

| | C3 (A3, 59) | C1 (A1, 179) |
|---|---|---|
| evaluations to convergence | 9–31 (10 at 11, 7 at 9) | 10 for 171; 9–30 for the other 8 |
| ρ_8 = (E_n/E_8)^(1/(n−8)), median (min–max) | 0.489 (0.013–0.869) | 0.494 (0.214–1.10) |
| window ratios above 1 | 28 of 295 | 11 of 379 |
| limitation at the eighth | capture 53, head 6 | both 169, head 5, capture 5 |

The attempts that converged after the eighth evaluation contracted at a median rate of about 0.49 per evaluation. The flags' late
rates are 0.95–0.96. The controls' window and the flags' window are not the same evaluations, and the controls are selected by
their outcome (§10-6). The difference is reported, not read as a mechanism.

## 7. The predictions (scored by §10-7 and §11-1)

| | success | contrary | not read | rule | score |
|---|---|---|---|---|---|
| P1: ≥ 30 of F3's 39 "slow" | 19 | 20 (contracting) | 0 | miss at ≥ 10 contrary | **miss** |
| P2: ≥ 84 of F1's 168 stationary, growing, late rebound, flat, late plateau or oscillating | 0 | 168 (slow or contracting, none oscillating) | 0 | miss at ≥ 85 contrary | **miss** |
| P3: ≥ 30 of F3's 39 "E > 10 H" | 1 | 38 (17 E ≤ H, 21 H < E ≤ 10 H) | 0 | miss at ≥ 10 contrary | **miss** |

**Where the bases were wrong.** P1 used BM's root-114 tail (3–4 % per evaluation). Half of A3's flags contract faster than 5 % per
evaluation over 24–32. P2 assumed that A1's flags end further from the tolerance because they stall. They start further from it and
contract smoothly. P3 assumed that the host's ×0.001 tolerance makes H small at A3. At A3's flags H is of the order of E. All
three predictions were outcome-informed forecasts on an archive whose terminal values I had seen (§10-7).

## 8. Limits

- **Secant ratios** of a coupled iteration. The heads, the network and the host move too. The ratios are not a contraction rate of a
  map, and n* is an extrapolation that assumes the late rate persists.
- **One archive.** G4 at L1, two cases (`rc_clay_dry`, `v8_open`), their constructions, initial states and forcing. All flags are at
  depth 2.
- **H** is the domain's summed balance residual, not a bound on a segment's capture error.
- **The labels' boundary.** ρ_late = 0.95 divides "slow" from "contracting", and many flags lie near it (§3).

## 9. Next

Arik's call. By his decision of 2026-12-14 the reviewer session (pids-5d) gates this record, and no successor package is registered
without its check.
