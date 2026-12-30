# Package 1, step B, round 2: heads reported, the finer-mesh runs, record (2026-12-30)

**Review:** the reviewer (pids-5d) read draft 2 and asked for five changes. This text has them. The commit follows the reviewer's check of the difference.

- **Registration:** `docs/plans/2026-12-29-package1-step-b-registration.md`, with addition 1 (7fa1407).
- **Approval:** Arik typed in the pids-03 session: "1) report any discrepencies in pressure heads, but for now the required accuracy targets can remain water volumes, rates, and timings. 2) the 6 finer mesh runs are approved".
- **This rule change came after the round 1 results.** The round 1 record (`package1_step_b__2026-12-29.md`) and its outcomes under the old rule stay.
- **Code:** 7fa1407. 681 tests of `prototype/unit2d` passed before the commit. One sentence of the registration was added after that suite, at the request of the reviewer.
- **Runs:** `~/parflow-runs/package1/stepB_round2/` (18 runs).
- **Files** in `~/parflow-runs/three_level_plan_review/`: the report `step_b_round2_report_full.json` (sha256 7f072bf0), the script `step_b_round2_analysis.py` (sha256 b2d5d3b3) and its output `step_b_round2_analysis.txt` (sha256 aafe3d3e).

## 1. Outcome

| Branch | Outcome | Required volumes, rates and times | Head differences at probes over the mark | Largest [mm] |
|---|---|---|---|---|
| Loam, 10 % | **Passes step B at F1** | all hold, half step and finer mesh | 3 | 6.3 |
| Loam, level | **Passes step B at F1** | all hold, half step and finer mesh | 2 | 108.1 |
| Clay, 10 % | **Passes step B at F1** | all hold, half step and finer mesh | 2 | 36.8 |
| Clay, level | stopped, not run | round 1: all held | round 1: 1 | round 1: 7.3 |

By registration §7, step C can start for loam at both slopes and for clay at 10 %. Step C needs new code and its own registration. All 18 runs reached 0.9 d and passed all gates. No run was capped.

## 2. The reruns against round 1

The 12 F1 and H1 runs give the results of round 1 exactly. Compared: the readings, the screen values, the reported values, the gates, `series.npz`, the three state files and `steps.csv`. There is no difference.

## 3. Volumes, rates and times

| Section | Comparison | Required readings that hold | Largest, as a part of its mark | Decided tested readings that hold | Largest, as a part of its mark |
|---|---|---|---|---|---|
| Loam, 10 % | F1 to H1 | 14 of 14 | 0.16 | 15 of 15 | 0.16 |
| Loam, 10 % | F1 to F2 | 14 of 14 | 0.80 | 15 of 15 | 0.80 |
| Loam, level | F1 to H1 | 4 of 4 | 0.03 | 7 of 7 | 0.04 |
| Loam, level | F1 to F2 | 4 of 4 | 0.30 | 7 of 7 | 0.96 |
| Clay, 10 % | F1 to H1 | 14 of 14 | 0.09 | 15 of 15 | 0.14 |
| Clay, 10 % | F1 to F2 | 14 of 14 | 0.25 | 15 of 15 | 0.25 |

The marks for F1 to H1 are a quarter of the marks for F1 to F2. Surface water amounts near zero are not decided, by the rule of registration §6. They are not required.

Required readings, per metre of channel. A time is read where the outflow reaches a part of the finer run's total (registration §5). So F1 has one time against H1 and another against F2. For the other readings the two F1 values are equal. Section 3 of `step_b_round2_analysis.txt` shows only the F1 value of the F2 comparison.

| Section | Channel | Reading | F1 against H1 | H1 | F1 against F2 | F2 | Mark (F1 to F2) | F1 to F2 as a part of the mark |
|---|---|---|---|---|---|---|---|---|
| Loam, 10 % | with | Outflow [L] | 60.83 | 60.83 | 60.83 | 61.10 | 1.222 | 0.22 |
| Loam, 10 % | with | Stored change [L] | 239.17 | 239.17 | 239.17 | 238.90 | 4.778 | 0.06 |
| Loam, 10 % | with | Peak rate [L/d] | 171.21 | 171.28 | 171.21 | 171.48 | 8.574 | 0.03 |
| Loam, 10 % | with | t10 [d] | 0.1198 | 0.1199 | 0.1201 | 0.1165 | 0.005 | 0.71 |
| Loam, 10 % | with | t50 [d] | 0.3865 | 0.3867 | 0.3878 | 0.3860 | 0.005 | 0.35 |
| Loam, 10 % | with | t90 [d] | 0.5638 | 0.5639 | 0.5654 | 0.5638 | 0.005 | 0.32 |
| Loam, 10 % | without | Outflow [L] | 139.85 | 139.80 | 139.85 | 140.80 | 2.816 | 0.34 |
| Loam, 10 % | without | Stored change [L] | 160.15 | 160.20 | 160.15 | 159.20 | 3.184 | 0.30 |
| Loam, 10 % | without | Peak rate [L/d] | 257.65 | 257.66 | 257.65 | 257.62 | 12.88 | 0.00 |
| Loam, 10 % | without | t10 [d] | 0.1044 | 0.1046 | 0.1048 | 0.1009 | 0.005 | 0.80 |
| Loam, 10 % | without | t50 [d] | 0.3267 | 0.3269 | 0.3286 | 0.3249 | 0.005 | 0.75 |
| Loam, 10 % | without | t90 [d] | 0.5456 | 0.5458 | 0.5491 | 0.5454 | 0.005 | 0.74 |
| Loam, level | with | Stored change [L] | 300.00 | 300.00 | 300.00 | 300.00 | 6 | 0.00 |
| Loam, level | without | Stored change [L] | 268.51 | 268.51 | 268.51 | 267.89 | 5.358 | 0.11 |
| Loam, level | without | Surface water 0.6 d [L] | 113.35 | 113.37 | 113.35 | 114.02 | 2.28 | 0.29 |
| Clay, 10 % | with | Outflow [L] | 145.95 | 145.96 | 145.95 | 146.06 | 2.921 | 0.04 |
| Clay, 10 % | with | Stored change [L] | 154.05 | 154.04 | 154.05 | 153.94 | 3.079 | 0.04 |
| Clay, 10 % | with | Peak rate [L/d] | 326.42 | 326.42 | 326.42 | 326.22 | 16.31 | 0.01 |
| Clay, 10 % | with | t10 [d] | 0.1252 | 0.1253 | 0.1253 | 0.1244 | 0.005 | 0.19 |
| Clay, 10 % | with | t50 [d] | 0.3703 | 0.3703 | 0.3705 | 0.3700 | 0.005 | 0.11 |
| Clay, 10 % | with | t90 [d] | 0.5553 | 0.5553 | 0.5556 | 0.5552 | 0.005 | 0.07 |
| Clay, 10 % | without | Outflow [L] | 209.56 | 209.54 | 209.56 | 209.57 | 4.191 | 0.00 |
| Clay, 10 % | without | Stored change [L] | 90.44 | 90.46 | 90.44 | 90.43 | 1.809 | 0.00 |
| Clay, 10 % | without | Peak rate [L/d] | 360.16 | 360.33 | 360.16 | 358.71 | 17.94 | 0.08 |
| Clay, 10 % | without | t10 [d] | 0.0720 | 0.0721 | 0.0721 | 0.0708 | 0.005 | 0.25 |
| Clay, 10 % | without | t50 [d] | 0.3071 | 0.3072 | 0.3072 | 0.3069 | 0.005 | 0.05 |
| Clay, 10 % | without | t90 [d] | 0.5417 | 0.5417 | 0.5417 | 0.5417 | 0.005 | 0.01 |

Channel effect (with the channel minus without), per metre of channel:

| Section | Channel effect on | F1 [L] | H1 [L] | F2 [L] | Mark F2 [L] |
|---|---|---|---|---|---|
| Loam, 10 % | Outflow at 0.9 d | -79.01 | -78.98 | -79.69 | 1.59 |
| Loam, level | Surface water at 0.6 d | -73.94 | -73.95 | -74.39 | 1.49 |
| Clay, 10 % | Outflow at 0.9 d | -63.61 | -63.58 | -63.51 | 1.27 |

## 4. Pressure heads (reported, not required)

### 4.1 At the probes

Each difference over the old mark:

| Section | Comparison | Channel | Reading | F1 [m] | Finer run [m] | Difference [mm] | Old mark [mm] |
|---|---|---|---|---|---|---|---|
| Loam, 10 % | F1 to H1 | with | P1@0.9 | -0.1471 | -0.1500 | -2.85 | 1.25 |
| Loam, 10 % | F1 to H1 | with | P2@0.9 | -0.1044 | -0.1059 | -1.48 | 1.25 |
| Loam, 10 % | F1 to F2 | with | P1@0.9 | -0.1471 | -0.1408 | +6.29 | 5 |
| Loam, level | F1 to H1 | with | P5@0.9 | -0.7649 | -0.7623 | +2.59 | 1.25 |
| Loam, level | F1 to F2 | with | P5@0.9 | -0.7649 | -0.8731 | -108.14 | 5 |
| Clay, 10 % | F1 to H1 | with | P5@0.6 | -0.8175 | -0.8238 | -6.27 | 1.25 |
| Clay, 10 % | F1 to F2 | with | P5@0.6 | -0.8175 | -0.8543 | -36.81 | 5 |

P5 is at x 0.516 m and z 1.516 m. In the rows for P5, it is inside the deep front: its head is between the start value of -1.16 m and the wet values.

Level clay keeps its round 1 difference: 7.27 mm at P5 at 0.9 d, without a channel, F1 to F2.

### 4.2 In the whole section (post hoc)

The probes do not show the largest differences. For this table, each F2 state is averaged by area onto the F1 cells. It reads the two saved times of the six finer-mesh runs. No new run was made.

| Section | Channel | Time [d] | Area over 5 mm [%] | over 20 mm [%] | over 50 mm [%] | Largest head difference [mm] | Largest water content difference | Share of the area over 5 mm within 0.1 m of the deep front [%] |
|---|---|---|---|---|---|---|---|---|
| Loam, 10 % | with | 0.6 | 4.8 | 2.6 | 1.5 | 544 | 0.0349 | 100 |
| Loam, 10 % | with | 0.9 | 4.8 | 2.3 | 1.6 | 264 | 0.0167 | 96 |
| Loam, 10 % | without | 0.6 | 4.3 | 2.3 | 2.0 | 529 | 0.0302 | 100 |
| Loam, 10 % | without | 0.9 | 4.2 | 3.1 | 2.4 | 356 | 0.0202 | 100 |
| Loam, level | with | 0.6 | 4.8 | 2.5 | 1.6 | 290 | 0.0186 | 100 |
| Loam, level | with | 0.9 | 5.4 | 1.9 | 1.4 | 117 | 0.0103 | 95 |
| Loam, level | without | 0.6 | 5.2 | 2.1 | 2.1 | 335 | 0.0146 | 100 |
| Loam, level | without | 0.9 | 3.1 | 2.1 | 2.1 | 242 | 0.0209 | 100 |
| Clay, 10 % | with | 0.6 | 4.8 | 1.8 | 0.5 | 167 | 0.0082 | 100 |
| Clay, 10 % | with | 0.9 | 13.4 | 0.2 | 0.0 | 43 | 0.0034 | no front |
| Clay, 10 % | without | 0.6 | 5.8 | 3.7 | 1.2 | 185 | 0.0079 | 99 |
| Clay, 10 % | without | 0.9 | 6.9 | 1.0 | 0.1 | 58 | 0.0023 | 72 |

- The largest head difference anywhere is 544 mm. The largest water content difference in a cell is 0.035.
- The deep front is the height where the head is -0.6 m, above z = 1.2 m. In 11 of the 12 cases every column has one. There, 72 to 100 % of the area over 5 mm is within 0.1 m of it. Elsewhere the difference is at most 46 mm.
- The height of the front was read at four heads: -1.0, -0.8, -0.6 and -0.3 m. The median difference between the meshes is between -6.3 and +13.9 mm. In a single column it is at most 26 mm. At -0.6 m it is at most 7 mm. An F1 cell is 31 mm high there.

## 5. The finer-mesh runs

| Run | Wall [s] | Accepted steps | Failed tries | Largest imbalance [L] | Largest Re | Largest surface depth [mm] | Surface solves that gave up |
|---|---|---|---|---|---|---|---|
| loam_s10_ch_F2 | 116 | 555 | 7 | 2.6e-07 | 0.41 | 0.1 | 72 |
| loam_s10_no_F2 | 31 | 398 | 0 | 2.6e-07 | 0.00 | 0.2 | 0 |
| loam_s0_ch_F2 | 148 | 587 | 10 | 3.6e-07 | 0.38 | 39.6 | 81 |
| loam_s0_no_F2 | 28 | 379 | 0 | 4.4e-06 | 0.00 | 114.0 | 0 |
| clay_s10_ch_F2 | 239 | 1520 | 8 | 1.8e-07 | 0.51 | 0.2 | 70 |
| clay_s10_no_F2 | 87 | 792 | 3 | 9.2e-07 | 0.00 | 0.2 | 0 |

Heads [m] at the probes, F2 runs (the F1 and H1 heads are in §5 of the round 1 record):

| Run | P1 at 0.6 | P1 at 0.9 | P2 at 0.6 | P2 at 0.9 | P3 at 0.6 | P3 at 0.9 | P4 at 0.6 | P4 at 0.9 | P5 at 0.6 | P5 at 0.9 | P6 at 0.6 | P6 at 0.9 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| loam_s10_ch_F2 | 0.2959 | -0.1408 | 0.2275 | -0.1049 | 0.1215 | -0.1699 | 0.1457 | -0.1715 | -1.1582 | -1.1582 | 0.0866 | -0.1649 |
| loam_s10_no_F2 | 0.0012 | -0.1477 | 0.0008 | -0.1333 | 0.0003 | -0.1860 | 0.0030 | -0.1836 | -1.1582 | -1.1582 | 0.0146 | -0.1744 |
| loam_s0_ch_F2 | 0.3475 | -0.0341 | 0.2751 | -0.0302 | 0.1833 | -0.1299 | 0.1833 | -0.1299 | -1.1656 | -0.8731 | 0.1075 | -0.1371 |
| loam_s0_no_F2 | 0.0603 | 0.0219 | 0.0453 | 0.0191 | 0.0841 | 0.0265 | 0.0841 | 0.0265 | -1.1656 | -1.1656 | 0.0841 | 0.0265 |
| clay_s10_ch_F2 | 0.2972 | -0.0275 | 0.2450 | -0.0272 | 0.1252 | -0.1741 | 0.1498 | -0.1592 | -0.8543 | -0.0328 | 0.0989 | -0.1788 |
| clay_s10_no_F2 | 0.0053 | -0.1850 | 0.0058 | -0.1640 | 0.0015 | -0.2386 | 0.0065 | -0.2324 | -1.1582 | -1.1582 | 0.0195 | -0.2196 |

## 6. Findings

1. **Volumes, rates and times hold in three branches.** They hold for half the largest step and for the finer mesh.
2. **The mesh matters more than the step for the outflow times in loam at 10 %.** Without a channel, the finer mesh moves t10 earlier by 0.0040 d (6 minutes), which is 0.80 of the mark. Half the step moves t10 later by 0.0002 d. The two moves have opposite signs. With the finer mesh, t10, t50 and t90 there use 0.74 to 0.80 of their marks. No F3 run exists, so the error that remains is not known.
3. **One reading that is not required is close to its mark.** In loam, level, without a channel, the surface water at 0.9 d changes by 0.62 L with the finer mesh. The mark is 0.64 L.
4. **F1 does not resolve the deep front.** At F1 the head changes by up to 1.16 m between two neighbour cells that are 31 mm apart (loam at 0.6 d). The front is about one to two cells thick there. So a small shift or a different shape gives a large head difference at a point. The meshes place the front within less than one F1 cell. In all 11 cases the median height of the F2 front is higher at -1.0 m and lower at -0.3 m. So the F2 front is sharper. Away from the front the differences are smaller, but not zero. They reach 46 mm in clay at 10 % without a channel at 0.9 d, and 33 mm in loam. In clay at 10 % with a channel at 0.9 d, 13.4 % of the area is over 5 mm. The largest there is +43 mm, at the top of the channel fill. These differences away from the front are not explained. This reading is post hoc.
5. **No mesh is shown to be right for point heads.** There is no F3 run and no exact solution.
6. **Round 1 did not show the size of these differences.** Its largest head difference per branch was between 2.6 and 7.3 mm. None of the three branches that pass now had a finer-mesh run then.

## 7. Cost and ledger

- 18 starts, 973 s of run time (0.27 h). Projected: 0.36 h.
- Package 1 after this: 71 of 190 starts, 1.38 of 80 run hours.
- Solver repairs: none. Reader repairs after results: none.

## 8. What the result means, and what it does not mean

- For these soil and sand values, this storm and one closed unit, no required volume, rate or time at F1 differs by more than its mark from the half-step run or from the finer-mesh run. This is true for the three branches that pass.
- It says nothing good about pressure heads at points. A use that needs them needs a new test. Examples are slope stability and a comparison with sensors.
- It is no evidence of accuracy against an exact solution, and none that the sand values are right. No result is compared with a measurement.
- It says nothing about the link between sections, which is step E.
- Arik wrote "for now". If the head requirement returns, these runs are read against the marks of registration §6 again.

## 9. Open points for Arik

1. **Level clay.** It stays stopped, because Arik's answer did not speak about it. Its round 1 runs have no miss in a volume, rate or time. Only Arik can reopen it. That needs no new run.
2. **Two texts differ about a clay stop.** Plan §6.1 says that a clay fail at F1 stops "the clay branches". Registration §7 stops the one branch. This record follows the registration, so clay at 10 % goes on. Arik's approval of "the 6 finer mesh runs" covered the two runs of clay at 10 %. The next change of the plan must make §6.1 agree with the registration. It stays an open point for Arik.
