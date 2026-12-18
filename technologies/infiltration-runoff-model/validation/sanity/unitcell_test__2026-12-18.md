# The repeat-unit test at patent spacing: record (2026-12-18)

**Registration:** `docs/plans/2026-12-17-unit-cell-test-registration.md` (6d825f7), with §8a, the reviewer's amendments
(2b28f01), and §9, the build addendum (9b6d13b).
- **Code:** every run was launched on head 9b6d13b with the unit-cell code unchanged (`unitcell_dirty` false in each
  `manifest.json`).
- **Reading code, committed with this record:**
  - `unitcell_marks.py` (the marks) and `unitcell_record.py` (the tables);
  - one addition to `unitcell_read.py`: the mid-spacing total heads that Q3b needs. It was made after §9's commit and
    before any mark was computed, and no other meter changed.
  - Tests: 16 passed.
- **Runs:** `~/parflow-runs/unitcell/` (26 runs and `record.json`). Built and run by the executing session; read by it.
  The reviewer gates.
- **The reviewer's check.** The reviewer recomputed one number independently, with its own pfb reader, from the raw
  press, satur and porosity files: the storage change of unit 5 over the event is 261.17 L/m in strip_loam_long and
  165.54 L/m in strip_clay_long_tol1e-6.
  - This record's values are 261.171 and 165.543.
  - C + I gives 134.891 + 126.281 = 261.172 and 107.520 + 58.028 = 165.548.
  - The remainder is unit 5's net subsurface inflow (−0.002 L/m) and the solver's residual.
  - The reviewer did not recompute X, the Q2 gap or Q3.

## 1. Outcome

- **The mesh gate fails, so every reading below is an indication only** (§4's gate row, applied as written under §8a
  item 3).
  - At half cell size, C, I and gross outward X of units 3 to 7 move by more than 5 % in both soils: loam C +5.2 %,
    I −5.7 %, outward X +6.6 %; clay (read at 1e-6) C +5.5 %, I −10.8 %, outward X +5.7 %.
  - At half the largest step, all of them hold.
  - Both quarter-size runs reached the 1 h cap, so §8a's rule cannot hold.
  - **The total intake per unit, C + I, does not move with the mesh.** Units 3 to 7 at the end: loam 261.17 L/m on the
    registered mesh against 261.03 at half size; clay 165.54 against 165.27. The mesh moves the split between the soil
    surface and the channel's top, and gross X with it, not the unit's total.
  - **Both statements hold:** the totals agree, and the readings are indications only.
  - The gate's outcome rests on loam alone. Clay's mesh rows were read at 1e-6, outside the registered tolerance (§3).
- **Stalls.** Four of the 12 read runs stalled through the ladder at 1e-8, all in clay. The count is exactly at the stop
  rule's limit: §6 stops at more than 4, so the test stands.
  - The featureless clay strip (STRIP-0) stalls during the storm at 1e-8, so clay's stalls are not caused by the channels
    alone.
  - The 1e-6 reruns: STRIP clay long completed and passes the balance gate, so it is read. STRIP-0 clay long completed
    but misses the gate (0.13 % of rain), so it is not read. Both two-storm clay runs stalled again.
  - Nine of the 12 cases are read: all six loam cases, and STRIP clay long and both clay short cases.
- **Q1, repetition: yes in every read case.** Units 3 to 7 agree to within 0.3 % in C, I, gross outward X and net X at
  every reading time, while the surface water passed on grows down the strip. Q1 tests repetition under passed-on surface
  water only: the subsurface is level (§8a item 2).
- **Q2, storage:**
  - The gap between the filling and draining branches at equal ψ_b is 1.66 to 2.53 L/m, or 5.5 to 8.4 % of the full
    store, against the mark of 5 % (1.50 L/m).
  - The mark's reading is "the storage law needs a second state". It is read on a mesh that failed its gate, so it is an
    indication, not a finding.
  - The equilibrium-profile law is within 10 % of the full store on both branches in every case (largest error 8.7 %).
  - Arm A's linear law misses by 20 to 44 % of the full store.
- **Q3, exchange (loam only; clay's two-storm run is not read):**
  - Q3a: the outward rate at equal ψ_b differs between storm 1 and storm 2 by 32 % (ψ_b 0.1 m) and 22 % (0.2 m). A law in
    the fill's state alone is ruled out for loam. The 0.3 m level is not reachable on this mesh (§5).
  - Q3b: a constant transfer coefficient on the registered head difference is ruled out for loam (percentile ratio 19)
    and not ruled out for clay (1.44).
- **Q4, soil between the channels:**
  - Inside in clay short and loam short. In loam short all the rain infiltrates in both strips, so that reading is weak.
  - Outside in loam long (STRIP 168 against STRIP-0 180 mm per metre of soil at the storm's end) and in loam two-storm
    (STRIP higher: 130 against 105 mm at the end of storm 1).
  - Clay long and clay two-storm are not read.
- **No case is storage-limited.** Clay long is the nearest: 165 mm taken in, 79 % of the 208 mm free.

## 2. Every run

ResidualTol 1e-8 unless the tag ends in `_tol1e-6`. dt_max 0.0025 d (0.00125 d in `_dt0.5`). "Steps" are the accepted
steps of the last rung tried. The balance is the worst cumulative run residual in % of rain, then the worst unit's, in %
of the unit's rain. Runs went one at a time; other sessions' load on the machine was not recorded.

| Run | Outcome | Rung | Steps | Wall [s] | Balance run / unit [%] |
|---|---|---|---|---|---|
| strip_loam_long | completed | 0 | 366 | 35.0 | 0.00027 / 0.0009 |
| strip_loam_short | completed | 0 | 146 | 2.0 | 0.02508 / 0.0251 |
| strip_loam_two | completed | 0 | 453 | 25.8 | 0.00044 / 0.0009 |
| strip0_loam_long | completed | 0 | 366 | 16.3 | 0.00055 / 0.0020 |
| strip0_loam_short | completed | 0 | 146 | 1.6 | 0.02865 / 0.0287 |
| strip0_loam_two | completed | 0 | 452 | 18.9 | 0.00040 / 0.0015 |
| strip_clay_long | **stalled** (3 rungs, recession, 0.05–0.11 d after rain-off) | 2 | 301 | 609.2 | 0.00006 / 0.0002 |
| strip_clay_long_tol1e-6 | completed | 1 | 498 | 243.9 | 0.00847 / 0.0102 |
| strip_clay_short | completed | 0 | 146 | 2.5 | 0.02349 / 0.0240 |
| strip_clay_two | **stalled** (3 rungs, in the gap) | 2 | 193 | 256.8 | 0.00012 / 0.0002 |
| strip_clay_two_tol1e-6 | **stalled** (3 rungs, final recession) | 2 | 435 | 584.8 | 0.00876 / 0.0105 |
| strip0_clay_long | **stalled** (3 rungs, storm, 0.15–0.20 d) | 2 | 117 | 72.1 | 0.00042 / 0.0014 |
| strip0_clay_long_tol1e-6 | completed; **fails the balance gate** | 0 | 474 | 85.8 | **0.13251** / 0.1761 |
| strip0_clay_short | completed | 0 | 146 | 3.2 | 0.03179 / 0.0331 |
| strip0_clay_two | **stalled** (3 rungs, storm 1; identical to strip0_clay_long to 0.3 d) | 2 | 117 | 72.1 | 0.00042 / 0.0014 |
| strip0_clay_two_tol1e-6 | **stalled** (3 rungs, storm 2) | 2 | 377 | 264.3 | 0.09284 / 0.1313 |
| strip_loam_long_r2 (half size) | completed | 0 | 409 | 568.4 | 0.00014 / 0.0015 |
| strip_loam_long_dt0.5 (half step) | completed | 0 | 726 | 39.6 | 0.00084 / 0.0015 |
| strip_clay_long_r2 | **stalled** | 2 | 55 | 2,521.4 | 0.00057 / 0.0006 |
| strip_clay_long_r2_tol1e-6 | completed | 0 | 441 | 706.7 | 0.01585 / 0.0483 |
| strip_clay_long_dt0.5 | **stalled** | 2 | 593 | 703.3 | 0.00022 / 0.0003 |
| strip_clay_long_dt0.5_tol1e-6 | completed | 0 | 807 | 165.6 | 0.04111 / 0.0468 |
| strip_clay_long_r4 (quarter size) | **capped**: rung 0 reached 0.133 d in 2,491 s, rung 1 0.095 d, rung 2 killed | – | – | 3,600 | – |
| strip_loam_long_r4 | **capped** in rung 0 (346 solves, 52 failed) | – | – | 3,600 | – |
| strip_clay_norain | completed; largest unit storage change 0.0000 L/m | 0 | 363 | 1.2 | – |
| strip_loam_norain | completed; 0.0000 L/m | 0 | 363 | 1.1 | – |

## 3. Gates

- **Balance** (0.1 % of rain for the run, 1 % for each unit): every run at 1e-8 passes, at 0.032 % or less.
  - Among the 1e-6 reruns, strip0_clay_long_tol1e-6 fails at 0.133 %, so it is not read (§8a item 1).
  - The meters' own closure is about 1e-8 m³ per top cell per step. The outlet meter equals ParFlow's `overlandsum`.
- **Rest:** with no rain over 0.9 d, no unit's storage changes by as much as 0.0001 L/m, in either soil.
- **Mesh** (units 3 to 7, at each reading time, L/m).
  - Clay's rows are read at 1e-6, outside the registered tolerance, because its 1e-8 runs stalled on all three meshes.
    All three clay runs at 1e-6 pass the balance gate.
  - **The gate's outcome rests on loam alone.** Loam fails it at 1e-8.

| Soil, quantity, time | Registered (144 × 48) | Half size (288 × 96) | Half step | Half size within 5 % / 3 L/m |
|---|---|---|---|---|
| loam C, storm end | 134.46–134.66 | 141.53–141.71 | 134.39–134.57 | no |
| loam C, end | 134.63–134.99 | 141.70–142.05 | 134.55–134.91 | no |
| loam I, storm end | 126.09–126.24 | 118.90–119.05 | 126.17–126.31 | no |
| loam I, end | 126.28–126.39 | 119.09–119.19 | 126.33–126.45 | no |
| loam gross X out, storm end | 131.32–131.43 | 140.53–140.62 | 131.26–131.37 | no |
| loam gross X out, end | 155.80–156.06 | 166.17–166.42 | 155.75–156.01 | no |
| loam gross X in, end | 28.47–28.56 | 30.77–30.86 | 28.47–28.56 | yes (floor) |
| clay C, storm end | 107.22–107.24 | 113.16–113.21 | 107.15–107.18 | no |
| clay C, end | 107.41–107.60 | 113.37–113.58 | 107.35–107.55 | no |
| clay I, storm end | 57.87–57.88 | 51.63–51.68 | 57.90–57.92 | no |
| clay I, end | 57.99–58.06 | 51.75–51.86 | 58.03–58.11 | no |
| clay gross X out, storm end | 85.58–85.61 | 91.07–91.09 | 85.51–85.54 | no |
| clay gross X out, end | 106.27–106.44 | 112.33–112.50 | 106.22–106.39 | no |
| clay gross X in, end | 8.57 | 8.13–8.14 | 8.57–8.58 | yes (floor) |

  - Every quantity holds at half step. At half size, C and gross outward X rise by about 5 to 7 % and I falls by 6 to
    11 %, in both soils, by the same amount in every interior unit.
  - **The total intake C + I does not move with the mesh** (units 3 to 7 at the end):
    - loam: 261.02–261.30 L/m registered, 260.89–261.16 at half size (−0.13 to −0.15 per unit);
    - clay: 165.40–165.66 registered, 165.12–165.44 at half size (−0.22 to −0.30 per unit).
    - The mesh moves the split between the soil surface and the channel's top, and gross X with it. It does not move the
      unit's total. That does not change the gate's outcome.
  - Quarter size: both runs were capped (§2), so there is no third level.
  - **Reading:** the runs are mesh-dependent, and Q1 to Q4 below are indications only (§4).

## 4. The readings (indications only)

### Q1: repetition (STRIP, units 3 to 7, each quantity within 5 % or 3 L/m of their mean, at every reading time)

| Case | C at the end (mean) | I | Gross X out | Net X | Largest spread in units 3–7 | Inside |
|---|---|---|---|---|---|---|
| clay long (1e-6) | 107.51 | 58.03 | 106.36 | 97.79 | 0.19 L/m (C) | yes |
| clay short | 7.77 | 17.23 | 5.41 | 3.67 | < 0.01 | yes |
| loam long | 134.85 | 126.32 | 155.95 | 127.45 | 0.36 (C) | yes |
| loam short | 6.25 | 18.75 | 3.35 | 3.06 | < 0.01 | yes |
| loam two-storm | 123.92 | 146.93 | 158.64 | 116.52 | 0.31 (C) | yes |

C at the end (mean of units 3 to 7, L/m) is made of direct rain, plus water routed in at the channel's upslope edge,
minus water passed on at its downslope edge:

| Case | Direct rain | Routed in | Passed on |
|---|---|---|---|
| clay long | 75.00 | 624.51 | 592.00 |
| clay short | 6.25 | 1.52 | 0.00 |
| loam long | 75.00 | 210.49 | 150.64 |
| loam short | 6.25 | 0.00 | 0.00 |
| loam two-storm | 75.00 | 163.45 | 114.53 |

- The surface flow across the unit planes grows down the strip. In clay long it is 408, 542, 677, 811 and 945 L/m on
  planes 3 to 7; in loam long it is 127 to 282 L/m.
- The subsurface flow across the same planes is 0.13 L/m or less in every case.
- The units repeat in C, I and X while passing on different volumes of surface water.

### Q2: storage (STRIP, units 3 to 7, all equal to 0.01 L/m; full store 30.08 L/m)

| Case | ψ_b range [m] | Q2a gap [L/m] (% of full store; mark 1.50 L/m, 5 %) | Equilibrium law, filling / draining | Linear law, filling / draining |
|---|---|---|---|---|
| clay long | −2.34 to 0.28 | 2.03 (6.7 %): outside | 8.7 % / 0.6 %: inside | 43.5 % / 37.6 %: outside |
| clay short | −2.34 to −0.05 | 2.53 (8.4 %): outside | 8.7 % / 7.7 %: inside | 29.1 % / 29.1 %: outside |
| loam long | −2.34 to 0.28 | 1.67 (5.5 %): outside | 8.4 % / 1.0 %: inside | 42.8 % / 38.0 %: outside |
| loam short | −2.34 to −0.09 | 2.06 (6.8 %): outside | 8.4 % / 6.4 %: inside | 20.5 % / 20.5 %: outside |
| loam two-storm | −2.34 to 0.28 | 1.66 (5.5 %): outside | 8.4 % / 1.0 %: inside | 42.8 % / 38.0 %: outside |

- Every case is read for Q2b, because ψ_b spans more than 0.1 m.
- ψ_b is not monotone on a branch at 1 to 3 places per case. There the branch is sorted by ψ_b (§9.5).
- **Reading:**
  - Every case is outside Q2a's mark. The mark's reading is that the storage law needs a second state. This is read on a
    mesh that failed its gate, so it is an indication, not a finding.
  - Of the two registered laws, the equilibrium-profile law describes the fill within 10 % on both branches. Arm A's
    linear law does not, in any case.

### Q3: exchange

- **Q3a (loam two-storm; clay not read).** The outward rate on the filling branch, in m³/d per m:

  | ψ_b | Storm 1 | Storm 2 | Difference |
  |---|---|---|---|
  | 0.1 m | 0.229 | 0.156 | 32 % |
  | 0.2 m | 0.259 | 0.202 | 22 % |
  | 0.3 m | not reached | not reached | – |

  - Units 3 to 7 agree to 0.001.
  - ψ_b cannot exceed about 0.281 m on this mesh (§5), so the third level cannot be reached; this is a property of the
    construction.
  - The mark's "two of the three" is met on the two levels that can be reached: both differ by more than 10 %. So a law
    in the fill's state alone is ruled out for loam.
- **Q3b (long storm):**

  | Soil | Steps selected | 90th / 10th percentile of rate ÷ head difference | Reading |
  |---|---|---|---|
  | clay (1e-6) | 295–296 | 1.70 / 1.18 = 1.44 | constant coefficient not ruled out |
  | loam | 189 | 3.13 / 0.164 = 19.1 | ruled out |

### Q4: the soil between the channels (I per metre of soil surface, units 3 to 7, STRIP against STRIP-0)

| Case | Reading time | STRIP-0 [mm] | STRIP [mm] | Inside |
|---|---|---|---|---|
| clay short | storm end / end | 21.13 / 21.49–21.73 | 22.84 / 22.97 | yes (floor) |
| loam short | both | 25.00 | 25.00 | yes (all rain infiltrates in both) |
| loam long | storm end / end | 180.3–180.6 / 180.7–181.2 | 168.1–168.3 / 168.4–168.5 | no |
| loam two-storm | s1 / gap / s2 / end | 105.1–105.3 / 105.5–105.9 / 185.6–186.1 / 186.0–186.7 | 129.6 / 129.7 / 195.6–195.8 / 195.9–196.0 | no (one unit inside at the end) |

- Clay long and clay two-storm are not read (§1).
- In loam, STRIP's soil takes in more than STRIP-0's until about 0.3 d (129.8 against 105.4 mm in the long storm at
  0.30 d), and less afterwards. Checked: the long storm at 0.30 d matches the two-storm run's storm 1 to 0.2 mm.
  - A candidate, not shown: the wet topsoil drains sideways into the fill while the fill is not yet full. Gross inward X
    is 28.5 L/m in loam long. No cause is stated.
- **Reading:** the channels change the infiltration beside them in loam's longer storms.

## 5. What was found while running, beyond the marks

- **ψ_b's ceiling.** When the fill is full, its water table sits at the top cell's centre, and ponding over a full fill
  drains away along the surface. So ψ_b peaks at D − dz/2 ≈ 0.281 m (cases: 0.281–0.282). Q3a's level of 0.3 m is
  therefore not reachable on this mesh; this is a property of the registered construction.
- **Where clay stalls.** At 1e-8, STRIP clay stalls in the dry phase after rain (the recession or the gap). STRIP-0
  clay stalls during the storm (0.15–0.20 d). At 1e-6, STRIP-0 clay long completes but does not conserve water to the
  gate (0.13 %).
- **Cost** (measured points for a later field-scale estimate; §7):
  - registered mesh: 1–35 s per completed loam run, up to 609 s for a clay run through three stalled rungs;
  - half size: 568 s (loam), 707 s (clay at 1e-6);
  - quarter size: over 1 h; neither soil completed the storm inside the cap.

## 6. What this test cannot show (from §5 of the registration, plus this run)

- Every reading is an indication: the mesh gate failed, and the third level is missing because of the cap.
- **2-D:** nothing along the channel.
- **Level subsurface:** no slope-driven subsurface flow; at most 0.003 m/d in clay and 0.005 m/d in loam per unit of
  saturated section.
- **One antecedent state.**
- Clay's two-storm questions (Q3a) and clay's longer-storm Q4 have no reading.
- A law "not ruled out" is not validated.

## 7. Deviations and notes

- **Smoke runs 1 to 7** (§9.7) were made before §9 was accepted, are disclosed there, and are not read.
- **Batch order:** the verification and quarter-size runs came first, with the two registered-mesh long-storm runs that
  the mesh gate needs (§9.8). Then the loam read runs, the three clay 1e-6 reruns, and the clay read runs. The stop
  count was checked after each read run.
- **The reading code** (`unitcell_marks.py`, `unitcell_record.py`, `test_unitcell_marks.py`) was written while batch 1
  ran and before any mark was computed, outside the repository. It was moved in only when no run was going.
- **The mesh gate in clay** is read on the 1e-6 runs, because the 1e-8 runs stalled on every mesh; all three 1e-6 runs
  pass the balance gate. By the reviewer's decision, clay's rows are kept, labelled as read at 1e-6 and outside the
  registered tolerance. The gate's outcome rests on loam alone.
- **§8a item 3's rule** was decided per soil in the same way in both soils, so no per-soil question arose.

## 8. Files

- `~/parflow-runs/unitcell/record.json` sha256 ba379f520f77dd20401eb5783a4a4e0973871305e5116323e2c07bdfdf3d7a63. Before this
  commit, `unitcell_record.py` was rerun and reproduced it byte for byte.
- The runs are in the same folder.
- The code is in `parflow/cases/`:

| File | sha256 |
|---|---|
| `unitcell.py` | 236fa8112cbfe2ab4d285eb31101dac310fc5627d21d4e2bf689a4415320c5e9 |
| `unitcell_read.py` | 9cf86af1ce2e261c239194f50a852cce64ac57108127a4341307acc6ac6e8b19 |
| `unitcell_marks.py` | 5cb880cf64b22dde0097596fde70ba643e3a9eab1bc06cd1af775a34bd76b064 |
| `unitcell_record.py` | 7e67712ee2786268bee24f1c9098f537c6b295312957ff0362f24cac53f27031 |
| `test_unitcell_read.py` | 32b4b8d56c71b6f4859bbdefca56a0a98246e6ef006d7ad4ce1b69914ea8db49 |
| `test_unitcell_marks.py` | 9a18341ce3dce445c71ac8c27ae9d970fcdcb6f2c10ee4dec0466a985d2e780e |
