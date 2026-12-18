# The unit-cascade test: record (2026-12-18)

**Registration:** `docs/plans/2026-12-18-unit-cascade-test-registration.md` (bb224df).
- **Build:** §9, accepted by the reviewer as drafted (6471426).
- **Tooling fix:** 8a6b892 (§6 rule 3; see §7).
- **Runs:** `~/parflow-runs/unitcascade/`, one at a time, on mains power. Every read run was launched on 6471426, except
  the clay short-storm cascade's rerun, which ran on 8a6b892. The code was clean in both cases.
- **The reference strips** in `~/parflow-runs/unitcell/` were read and not changed.
- **Reading code, committed with this record:** `unitcascade_marks.py` and `unitcascade_tables.py`.
- Built and run by the executing session; read by it. The reviewer gates.
- **The reviewer's check.** The reviewer recomputed two numbers independently, with its own pfb reader, from the raw
  press, satur and porosity files of `B_loam_long`: the storage change over the event is 260.538 L/m in cascade unit 2
  and 261.173 L/m in cascade unit 5.
  - This record's values are 260.538 and 261.173. C + I gives 260.536 and 261.172.
  - These equal the strip's C + I (unit 2: 261.09; unit 5: 261.17) plus the tabled ΔC + ΔI (−0.55 and 0.00).
  - The reviewer did not recompute X, the transfer gate or the outflow timing.

## 1. Outcome

- **By §4's reading rule, "the chain reproduces the strip" holds for every case.** The cases are loam long, loam short,
  loam two-storm, clay short, and loam long at half size. Every A and B mark of every case holds, and so do the gates.
  - This pass was predicted, and it largely follows from the construction (§1 of the registration).
  - It carries the limits of §8: one mesh pair, a level subsurface, 2-D, one antecedent state, clay only in the short
    storm. It is not a field result.
- **The half-step cascade agrees with the registered-step cascade within every B mark.**
- **The prediction of §1 ("inside every mark") holds.** The limits of §5 and §8 below apply to every statement.
- **Test A** (one closed unit under the strip's own run-on, at the strip's own steps) agrees with the strip's unit 5 to
  within 0.01 L/m in C, I, gross outward X and net X at every reading time. Its fill water S_f agrees to within 0.004 L/m.
  - So, at matched steps, closing the unit's sides and the restart mechanism change nothing that the marks can see.
- **Test B** (nine closed units, nothing from the strip): units 3 to 9 agree within 0.1 L/m. The largest differences are
  at units 1 and 2.
  - Loam long: I +0.52 and −0.34 L/m. At half size: +0.85 and −0.52 L/m.
  - That is 0.3 to 0.7 % of I, inside the 2 % mark.
  - This was known before the runs (§9.1): the subsurface flow across plane 1 is 1.9 to 2.6 L/m, the end effect of unit 1,
    which has no run-on. The closed units leave it out.
  - Nowhere does a difference grow with position.
- **Unit 9's outflow** agrees with the strip's within 0.05 % cumulatively. The peak rate agrees within 0.04 %, and the
  times at 10, 50 and 90 % within 0.0002 d.
- **Loam short passes no surface water between units**, so it tests the closed sides only. Its outflow marks are not read:
  the strip's outflow is 0.00 L/m.

## 2. Gates

- **Each unit run's balance** (rain + run-on − outflow − change of storage): within 0.025 % of rain + run-on in every
  run. The short storms are at about 0.02 %; the long storms at 0.0011 % or less.
- **Transfer** (the run-on that ParFlow took in, read from cell 0's soil-side balance, against the source's volume):
  - the worst cumulative gap at any source step is 7.6e-5 L/m, against the 0.5 L/m mark;
  - at every reading time the gap is far inside 0.1 %.
- **Cascade balance** (rain on nine units − unit 9's outflow − the change of storage of all nine): within 0.025 % of
  rain in every cascade (the short storms −0.0249 % in loam and −0.0226 % in clay; the long storms 0.0008 % or less).

## 3. Test A: the unit at position 5 against the strip's unit 5 (strip / unit / difference, L/m)

| Case | Balance [%] | Transfer: worst step gap [L/m] | Reading time | C strip / unit / diff | I | gross X out | net X | S_f max diff [L/m] | All inside |
|---|---|---|---|---|---|---|---|---|---|
| loam long | 0.00039 | 3.7e-06 | storm | 134.65 / 134.65 / +0.004 | 126.09 / 126.09 / -0.003 | 131.42 / 131.42 / +0.002 | 104.64 / 104.65 / +0.004 | 0.0016 | yes |
|  | |  | rec | 134.89 / 134.90 / +0.004 | 126.28 / 126.28 / -0.003 | 155.97 / 155.97 / +0.002 | 127.50 / 127.50 / +0.004 |  |  |
| loam short | 0.02488 | 7.6e-05 | storm | 6.25 / 6.25 / +0.000 | 18.75 / 18.75 / -0.000 | 0.26 / 0.26 / +0.000 | 0.09 / 0.09 / +0.000 | 0.0000 | yes |
|  | |  | rec | 6.25 / 6.25 / +0.000 | 18.75 / 18.75 / -0.000 | 3.35 / 3.35 / -0.000 | 3.06 / 3.06 / -0.000 |  |  |
| loam two | 0.00044 | 1.4e-05 | s1 | 52.73 / 52.73 / +0.005 | 97.17 / 97.17 / -0.001 | 50.05 / 50.05 / +0.002 | 23.64 / 23.65 / +0.003 | 0.0038 | yes |
|  | |  | gap | 52.73 / 52.73 / +0.005 | 97.27 / 97.27 / -0.001 | 71.79 / 71.79 / +0.004 | 43.86 / 43.86 / +0.005 |  |  |
|  | |  | s2 | 123.69 / 123.70 / +0.009 | 146.72 / 146.72 / -0.006 | 134.10 / 134.11 / +0.006 | 93.69 / 93.70 / +0.010 |  |  |
|  | |  | rec | 123.94 / 123.95 / +0.009 | 146.91 / 146.91 / -0.006 | 158.65 / 158.65 / +0.006 | 116.54 / 116.55 / +0.010 |  |  |
| clay short | 0.02142 | 4.0e-05 | storm | 7.77 / 7.78 / +0.000 | 17.13 / 17.13 / -0.000 | 0.62 / 0.62 / +0.000 | -0.98 / -0.98 / +0.000 | 0.0001 | yes |
|  | |  | rec | 7.77 / 7.78 / +0.000 | 17.23 / 17.23 / -0.000 | 5.41 / 5.41 / +0.000 | 3.67 / 3.67 / +0.000 |  |  |
| loam long half size | 0.00016 | 2.4e-07 | storm | 141.70 / 141.70 / +0.004 | 118.91 / 118.90 / -0.003 | 140.61 / 140.61 / +0.002 | 111.69 / 111.70 / +0.004 | 0.0012 | yes |
|  | |  | rec | 141.94 / 141.95 / +0.004 | 119.09 / 119.09 / -0.003 | 166.32 / 166.32 / +0.002 | 135.54 / 135.54 / +0.004 |  |  |

The S_f column is the largest difference over the strip's dump times. The unit took the strip's own steps, so no
interpolation was needed.

## 4. Test B: difference from the strip by unit (cascade − strip), for a trend with position

#### loam long (cascade − strip, end of the event, L/m)

Cascade: completed, 321 s wall; cascade balance -0.00068 % of rain.

| Unit | ΔC | ΔI | Δ gross X out | Δ net X | largest ΔS_f | inside at every reading time | unit balance [%] | transfer, worst step gap [L/m] |
|---|---|---|---|---|---|---|---|---|
| 1 | -0.020 | +0.517 | +0.117 | -0.019 | 0.045 | yes | 0.00112 | — |
| 2 | -0.214 | -0.338 | -0.234 | -0.214 | 0.015 | yes | 0.00050 | 3.6e-06 |
| 3 | -0.009 | -0.017 | -0.010 | -0.009 | 0.002 | yes | 0.00049 | 3.8e-06 |
| 4 | +0.000 | -0.002 | -0.000 | +0.000 | 0.000 | yes | 0.00044 | 6.3e-06 |
| 5 | -0.000 | -0.001 | -0.000 | -0.000 | 0.000 | yes | 0.00039 | 3.7e-06 |
| 6 | -0.000 | -0.000 | +0.000 | +0.000 | 0.000 | yes | 0.00036 | 9.1e-06 |
| 7 | -0.000 | -0.000 | +0.000 | +0.000 | 0.000 | yes | 0.00035 | 6.6e-06 |
| 8 | -0.000 | -0.000 | -0.000 | -0.000 | 0.000 | yes | 0.00033 | 5.4e-06 |
| 9 | -0.010 | -0.013 | -0.011 | -0.011 | 0.002 | yes | 0.00031 | 5.9e-06 |

#### loam short (cascade − strip, end of the event, L/m)

Cascade: completed, 126 s wall; cascade balance -0.02488 % of rain.

| Unit | ΔC | ΔI | Δ gross X out | Δ net X | largest ΔS_f | inside at every reading time | unit balance [%] | transfer, worst step gap [L/m] |
|---|---|---|---|---|---|---|---|---|
| 1 | +0.000 | +0.000 | -0.000 | -0.000 | 0.000 | yes | 0.02488 | — |
| 2 | +0.000 | -0.000 | -0.000 | -0.000 | 0.000 | yes | 0.02488 | 7.6e-05 |
| 3 | +0.000 | -0.000 | -0.000 | -0.000 | 0.000 | yes | 0.02488 | 7.6e-05 |
| 4 | +0.000 | -0.000 | -0.000 | -0.000 | 0.000 | yes | 0.02488 | 7.6e-05 |
| 5 | +0.000 | -0.000 | -0.000 | -0.000 | 0.000 | yes | 0.02488 | 7.6e-05 |
| 6 | +0.000 | -0.000 | -0.000 | -0.000 | 0.000 | yes | 0.02488 | 7.6e-05 |
| 7 | +0.000 | -0.000 | -0.000 | -0.000 | 0.000 | yes | 0.02488 | 7.6e-05 |
| 8 | +0.000 | -0.000 | -0.000 | -0.000 | 0.000 | yes | 0.02488 | 7.6e-05 |
| 9 | +0.000 | -0.000 | -0.000 | -0.000 | 0.000 | yes | 0.02488 | 7.6e-05 |

#### loam two (cascade − strip, end of the event, L/m)

Cascade: completed, 404 s wall; cascade balance -0.00070 % of rain.

| Unit | ΔC | ΔI | Δ gross X out | Δ net X | largest ΔS_f | inside at every reading time | unit balance [%] | transfer, worst step gap [L/m] |
|---|---|---|---|---|---|---|---|---|
| 1 | -0.024 | +0.576 | +0.135 | -0.023 | 0.101 | yes | 0.00110 | — |
| 2 | -0.193 | -0.397 | -0.244 | -0.193 | 0.059 | yes | 0.00056 | 3.9e-06 |
| 3 | -0.002 | -0.036 | -0.011 | -0.002 | 0.020 | yes | 0.00051 | 5.4e-06 |
| 4 | +0.044 | -0.040 | +0.023 | +0.044 | 0.044 | yes | 0.00046 | 7.2e-06 |
| 5 | +0.041 | -0.035 | +0.022 | +0.041 | 0.055 | yes | 0.00045 | 1.4e-05 |
| 6 | +0.040 | -0.034 | +0.021 | +0.040 | 0.056 | yes | 0.00043 | 9.2e-06 |
| 7 | +0.040 | -0.033 | +0.021 | +0.040 | 0.056 | yes | 0.00040 | 6.9e-06 |
| 8 | +0.040 | -0.033 | +0.021 | +0.040 | 0.056 | yes | 0.00038 | 5.8e-06 |
| 9 | +0.032 | -0.051 | +0.011 | +0.032 | 0.054 | yes | 0.00036 | 5.2e-06 |

#### clay short (cascade − strip, end of the event, L/m)

Cascade: completed, 126 s wall; cascade balance -0.02260 % of rain.

| Unit | ΔC | ΔI | Δ gross X out | Δ net X | largest ΔS_f | inside at every reading time | unit balance [%] | transfer, worst step gap [L/m] |
|---|---|---|---|---|---|---|---|---|
| 1 | -0.000 | +0.000 | +0.000 | +0.000 | 0.001 | yes | 0.02447 | — |
| 2 | +0.000 | -0.000 | +0.000 | +0.000 | 0.000 | yes | 0.02142 | 4.2e-05 |
| 3 | +0.000 | -0.000 | +0.000 | +0.000 | 0.000 | yes | 0.02142 | 4.0e-05 |
| 4 | +0.000 | -0.000 | +0.000 | +0.000 | 0.000 | yes | 0.02142 | 4.0e-05 |
| 5 | +0.000 | -0.000 | +0.000 | +0.000 | 0.000 | yes | 0.02142 | 4.0e-05 |
| 6 | +0.000 | -0.000 | +0.000 | +0.000 | 0.000 | yes | 0.02142 | 4.0e-05 |
| 7 | +0.000 | -0.000 | +0.000 | +0.000 | 0.000 | yes | 0.02142 | 4.0e-05 |
| 8 | +0.000 | -0.000 | +0.000 | +0.000 | 0.000 | yes | 0.02142 | 4.0e-05 |
| 9 | +0.000 | -0.000 | -0.000 | -0.000 | 0.000 | yes | 0.02142 | 4.0e-05 |

#### loam long half size (cascade − strip, end of the event, L/m)

Cascade: completed, 432 s wall; cascade balance -0.00012 % of rain.

| Unit | ΔC | ΔI | Δ gross X out | Δ net X | largest ΔS_f | inside at every reading time | unit balance [%] | transfer, worst step gap [L/m] |
|---|---|---|---|---|---|---|---|---|
| 1 | -0.144 | +0.847 | +0.133 | -0.139 | 0.067 | yes | 0.00057 | — |
| 2 | -0.327 | -0.522 | -0.372 | -0.327 | 0.015 | yes | 0.00007 | 2.3e-07 |
| 3 | +0.020 | -0.049 | -0.002 | +0.020 | 0.020 | yes | 0.00011 | 2.3e-07 |
| 4 | +0.022 | -0.025 | +0.007 | +0.022 | 0.019 | yes | 0.00019 | 2.4e-07 |
| 5 | +0.028 | -0.028 | +0.010 | +0.028 | 0.011 | yes | 0.00006 | 2.3e-07 |
| 6 | +0.031 | -0.030 | +0.010 | +0.031 | 0.011 | yes | 0.00008 | 2.4e-07 |
| 7 | +0.030 | -0.024 | +0.007 | +0.029 | 0.011 | yes | 0.00007 | 2.4e-07 |
| 8 | +0.024 | -0.017 | +0.003 | +0.023 | 0.016 | yes | 0.00009 | 2.7e-07 |
| 9 | +0.005 | -0.021 | -0.010 | +0.005 | 0.029 | yes | 0.00015 | 3.0e-07 |

#### loam long at half the largest step (half-step cascade − registered-step cascade, end of the event, L/m)

Cascade: completed, 655 s wall; cascade balance -0.00079 % of rain.

| Unit | ΔC | ΔI | Δ gross X out | Δ net X | largest ΔS_f | inside at every reading time | unit balance [%] | transfer, worst step gap [L/m] |
|---|---|---|---|---|---|---|---|---|
| 1 | +0.003 | +0.006 | -0.005 | +0.023 | 0.049 | yes | 0.00066 | — |
| 2 | -0.014 | +0.015 | -0.013 | +0.006 | 0.049 | yes | 0.00064 | 1.3e-05 |
| 3 | -0.079 | +0.054 | -0.052 | -0.058 | 0.053 | yes | 0.00059 | 1.3e-05 |
| 4 | -0.044 | +0.036 | -0.029 | -0.024 | 0.049 | yes | 0.00057 | 1.4e-05 |
| 5 | -0.076 | +0.059 | -0.048 | -0.056 | 0.050 | yes | 0.00052 | 1.4e-05 |
| 6 | -0.081 | +0.063 | -0.050 | -0.060 | 0.050 | yes | 0.00049 | 1.4e-05 |
| 7 | -0.080 | +0.059 | -0.050 | -0.059 | 0.051 | yes | 0.00046 | 1.5e-05 |
| 8 | -0.101 | +0.070 | -0.064 | -0.080 | 0.054 | yes | 0.00043 | 1.7e-05 |
| 9 | -0.089 | +0.062 | -0.057 | -0.068 | 0.053 | yes | 0.00040 | 2.4e-05 |

#### Unit 9's outflow

| Case | Strip final [L/m] | Cumulative, every reading time | Peak rate, strip / unit 9 [L/m per d] | Time at 10 / 50 / 90 %: strip − unit 9 [d] | Inside |
|---|---|---|---|---|---|
| loam long | 359.52 | storm: 358.93 / 359.04; rec: 359.52 / 359.63 | 1580.7 / 1580.9 (+0.01 %) | +0.000060 / +0.000090 / +0.000071 | yes |
| loam short | 0.00 | not read (strip outflow under 0.5 L/m) | | | |
| loam two | 276.57 | s1: 12.40 / 12.40; gap: 12.40 / 12.40; s2: 275.95 / 276.02; rec: 276.57 / 276.63 | 1615.2 / 1614.8 (-0.02 %) | +0.000017 / +0.000053 / +0.000043 | yes |
| clay short | 1.10 | storm: 1.10 / 1.10; rec: 1.10 / 1.10 | 80.8 / 80.8 (+0.00 %) | +0.000000 / +0.000000 / +0.000000 | yes |
| loam long half size | 363.86 | storm: 363.28 / 363.46; rec: 363.86 / 364.04 | 1559.3 / 1559.2 (-0.01 %) | +0.000036 / +0.000151 / +0.000128 | yes |
| half step vs registered step | 359.63 | storm: 359.04 / 359.02; rec: 359.63 / 359.76 | 1580.9 / 1581.5 (+0.04 %) | +0.000203 / +0.000028 / -0.000008 | yes |

## 5. Cost

The cascade's wall time is mostly the cost of the mechanism: one ParFlow start per source step, about 0.11 s each on
the registered mesh. It is not the cost of solving a unit. Both are given here.

| Case | Strip: wall / ParFlow's own [s] | Cascade: wall [s] | Cascade: ParFlow's own, unit 1 + units 2–9 [s] | Test A unit: wall / ParFlow's own [s] |
|---|---|---|---|---|
| loam long | 35.0 / 34.6 | 321 | 1.5 + 41.3 | 38.7 / 5.1 |
| loam short | 2.0 / 1.8 | 126 | 0.3 + 13.6 | 15.3 / 1.7 |
| loam two-storm | 25.8 / 25.4 | 404 | 1.9 + 51.9 | 53.0 / 8.6 |
| clay short (rerun) | 2.5 / 2.3 | 126 | 0.4 + 14.4 | 15.1 / 1.7 |
| loam long, half size | 568.4 / 568.1 | 432 | 5.6 + 106.7 | 57.1 / 14.0 |
| loam long, half step | – | 655 | 2.4 + 77.6 | – |

- **The cascade's 6 minutes against the strip's 35 s in loam long measures this mechanism, not the chain's arithmetic.**
- A unit solved alone, as unit 1 is (one ParFlow run per phase), costs 1.5 s on the registered mesh and 5.6 s at half
  size. The strip costs 35 and 568 s for nine units.
- These are measured points only. This test does not show a cheaper way to compute a field (§8).
- **Correction (2026-12-18):** the strip times in this table (35.0, 2.0, 25.8 and 2.5 s) were measured while an
  orphaned ParFlow ran beside them (`validation/sanity/unitcell_test__2026-12-18.md` §9.2). The numbers are not changed.

## 6. Half step and half size

- **Half step:** every unit of the half-step cascade agrees with the registered-step cascade. The largest difference is
  0.10 L/m (C, unit 8). Unit 9's outflow is within 0.04 %. So the chain's answer holds at the one halving tried.
- **Half size:**
  - Test A at half size agrees with the half-size strip's unit 5 within 0.004 L/m.
  - The half-size cascade agrees with the half-size strip within the B marks (largest: unit 1 I +0.85 L/m, 0.7 %).
  - So the agreement holds on both meshes tried. The repeat-unit test's mesh dependence (the split between the soil
    surface and the channel's top) is shared by both computations and is not tested here (§5 of the registration).

## 7. Deviations and notes

- **Tooling failure, then rerun (§6 rule 3).** The clay short cascade stopped at unit 6:
  - Unit 5 had stalled on rung 0 at its 101st step and completed on rung 1.
  - Rung 1 splits each source step into dt/20 × 1.3^k steps, so unit 5's steps were not on the 1e-9 d `BaseUnit` grid.
  - ParFlow then rejected unit 6's third run in its input check (`StopTime` 7.14025e-05 d) before any solve.
  - Fixed in 8a6b892: source step edges are snapped to the grid, and each step's volume is kept exactly (with a test).
  - The cascade was rerun as `B_clay_short_rerun1`, and that rerun is the one read. The stopped run is kept and not read.
- **In the rerun, unit 5 completed on rung 0.** Its inputs differ from the first run's only by the snapping, at about
  1e-16 relative. So the rung-0 stall in clay is marginal, and which rung a unit needs is not reproducible at that level.
- **The transfer gate allows 2e-9 d** when it places a unit's step ends among the source's step edges. That is the snap's
  half base unit and some margin.
- **Smoke runs** (§9.6), including one cascade on a shortened storm, are disclosed there and not read.
- **The reader change** (§9.2) regenerates the repeat-unit `record.json` byte for byte.

## 8. What this test cannot show (§5 of the registration)

- It compares two computations on the same mesh. The repeat-unit test's mesh dependence is shared and not tested.
- **Level subsurface:** there is no slope-driven subsurface flow between units. The one-way flow of 0.07 to 0.13 L/m
  across interior planes (§9.1) is all the subsurface coupling there is to leave out here. On a real slope there is more.
- A chain of nine separately solved units is not cheaper here (§5). Reuse of one unit's solution for many is not tested.
- **2-D:** nothing along the channel. No lone drywell or trench. One antecedent state. Clay only in the short storm.
- The pass was largely expected from the construction (§1 of the registration). It supports the chain as a way to
  compute this strip. It is not a validation of any field model.

## 9. Files

- `~/parflow-runs/unitcascade/cascade_record.json`, sha256 18045f6fb3acd9cf7beec1d2bd6d7ac4e3f69b04eccc987135ef62d7779327c2. It is written by `unitcascade_marks.py` and printed
  by `unitcascade_tables.py`, and was regenerated before this commit (identical to the draft's).
- The runs: `A_*`, `B_*` (and the stopped `B_clay_short`), and `smoke/`.
- The code: `parflow/cases/unitcascade.py`, `unitcell_read.py`, `unitcascade_marks.py`, `unitcascade_tables.py`, and
  the tests `test_unitcascade.py`, `test_unitcell_read.py`.
