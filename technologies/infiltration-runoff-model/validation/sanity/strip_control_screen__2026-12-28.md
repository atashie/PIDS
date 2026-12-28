# Mesh and step screen of the control without fills, record (2026-12-28)

**Accepted:** Codex accepts it with no findings, and so does the reviewer (pids-5d). Codex notes that the run files cannot show the approval quote, the use of `caffeinate` or the single reader run. These rest on message records.

- **Registration:** `docs/plans/2026-12-27-control-screen-registration.md`. Commit 7b25a01 holds it with the reader, the launcher and their tests.
- **Approval:** Arik approved the run table in the reviewer's session on 2026-12-28: "Approved as stated".
- **Code:** G1 to G4 ran at f236044. D1 and D2 are the archived controls of part D, at f9dc404. Each run's `settings.json` states a clean tree. The six runs list the same 11 code files with the same blobs.
- **Runs:** `~/parflow-runs/unit2d_control_screen/`. D1 and D2 are in `~/parflow-runs/unit2d_strip_tool/`.
- **Reading:** `control_screen_reading.json` in the runs folder. The reader ran once, after the fourth run. sha256 `daccc1aea84ee90260fa0fc27ec67b63c5b81c4ee3639d9cee152f9f9bde2ec2`.
- **Independent check:** pids-5d computed all 78 readings of the four pairs again, with numpy and json and no project code. All are equal to the reader's values. Files: `reviewer/my_control_check.py` and `.out` in the runs folder.

## 1. Registered result

**Loam: Control screened at nine units. Clay: Control screened at nine units.**

The word means this, for each soil. The case is nine units without fills, a 10 % slope and the long storm.

- Every reading is within its mark across one mesh level (F1 and F2).
- Every reading is within a quarter of its mark when the largest step is halved.

Neither word amends the K0-K5 statement of record f6dcf7a.

| Soil | Screen | Under test | Comparator | Readings | Over the limit | Largest e | Reading of the largest e |
|---|---|---|---|---|---|---|---|
| loam | K2, limit 1 mark | G1 (F1) | D1 (F2) | 78 | 0 | 0.792 | t10 at the outlet |
| loam | K3, limit 0.25 mark | G2 (F2, half step) | D1 (F2) | 78 | 0 | 0.0279 | t10 at the outlet |
| clay | K2, limit 1 mark | D2 (F1) | G3 (F2) | 78 | 0 | 0.241 | t10 at the outlet |
| clay | K3, limit 0.25 mark | G4 (F1, half step) | D2 (F1) | 78 | 0 | 0.0156 | C + I of unit 5 at the storm's end |

A t10 has a mark of 0.005 d. The loam t10 differs by 0.0040 d across the mesh level, and the clay t10 by 0.0012 d.

## 2. Gates, runs and cost

All six runs pass K0, K4 and K5. All completed at 0.9 d with 2,700 L/m of rain. The largest domain imbalance is 5.1e-5 L/m. No run was capped.

| Run | Soil | Mesh | Largest step [d] | Outflow [L/m] | Accepted steps | Failed attempts | Wall [s] | Cap [s] |
|---|---|---|---|---|---|---|---|---|
| G1 | loam | F1 | 0.0025 | 1,241.72 | 461 | 1 | 82 | 10,800 |
| G2 | loam | F2 | 0.00125 | 1,249.46 | 760 | 0 | 510 | 10,800 |
| G3 | clay | F2 | 0.0025 | 1,870.25 | 1,757 | 5 | 1,918 | 21,600 |
| G4 | clay | F1 | 0.00125 | 1,871.13 | 1,745 | 3 | 414 | 10,800 |
| D1 (archived) | loam | F2 | 0.0025 | 1,249.76 | 416 | 2 | 358 | 10,800 |
| D2 (archived) | clay | F1 | 0.0025 | 1,871.36 | 1,649 | 7 | 409 | 10,800 |

- G1 to G4 ran one after the other from 13:08:51 to 13:57:36 UTC on 2026-12-28, on mains power, under `caffeinate`.
- An R process that is not part of this work shared the machine. It showed 0.0 % CPU at the start and at the end.
- The load of that process between the start and the end was not measured. Thus the walls are not clean cost figures.

## 3. Limits

- The screens cover nine units, a 10 % slope and the long storm only.
- Two mesh levels cannot show a trend.
- The loam t10 is at 0.79 of its mark. In the runs with fills, the largest loam value was 0.78 of its mark, on t95.
- The step screen tests little if the comparator takes few steps over 0.00125 d. D1 (loam) takes 85 % of its steps over that size, with 97 % of the event time. D2 (clay) takes 7.9 %, with 36 %.
- This record holds no check against another code or against field data.

## 4. The difference between the strips with and without fills (descriptive, not registered, post hoc)

The design tool reports the outflow without fills minus the outflow with fills. The registration screens the control alone, and not this difference. The table takes the difference at each setting, from runs that exist. No mark applies to it, and no outcome word follows from it.

| Soil | Setting | Without fills [L/m] | With fills [L/m] | Difference [L/m] | Change from the tool's setting [L/m] |
|---|---|---|---|---|---|
| loam | F2, 0.0025 d (the tool's) | D1 1,249.76 | SS2 397.48 | 852.28 | - |
| loam | F1, 0.0025 d | G1 1,241.72 | A1 395.24 | 846.48 | -5.80 |
| loam | F2, 0.00125 d | G2 1,249.46 | A3 397.49 | 851.97 | -0.31 |
| clay | F1, 0.0025 d (the tool's) | D2 1,871.36 | SS5 1,243.94 | 627.42 | - |
| clay | F2, 0.0025 d | G3 1,870.25 | A2 1,244.80 | 625.45 | -1.97 |
| clay | F1, 0.00125 d | G4 1,871.13 | A4 1,243.95 | 627.18 | -0.24 |

The largest change is 0.7 % of the difference in loam and 0.3 % in clay. SS2 and SS5 are the reruns in `verify/a/`.

## 5. What follows in the design tool

After this record is accepted, the report prints "Control screened at nine units (long storm, 10 %)." for both soils. The diff sets `CONTROL_SCREENED` to true. The same diff prints the largest rain rate of a storm with one decimal.
