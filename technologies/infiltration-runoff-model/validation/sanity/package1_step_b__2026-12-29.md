# Package 1, step B: the new sand in one 2-D unit, record (2026-12-29)

**Review:** the reviewer (pids-5d) accepted draft 2 (sha256 31d15211) with two additions. This text has them. The reviewer checked the four outcomes, the five misses, the gates and the ledger against the report, and recomputed finding 3 from the step files. The reviewer's message names no Codex or Antigravity read of this record.

- **Registration:** `docs/plans/2026-12-29-package1-step-b-registration.md` (ca90021).
- **Approval:** Arik approved package 1 on 2026-12-29. For step B, Arik typed: "1) use usual values / 2) 190 is ok / Please peoceed". I read "usual values" as the PNNL set of registration §2. Arik gave no values from a supplier. The launch limit is 190 starts.
- **Code:** ca90021. Each run's `settings.json` states a clean tree and this commit. 679 tests of `prototype/unit2d` passed before the commit.
- **Runs:** `~/parflow-runs/package1/stepB/` (18 runs).
- **Report:** `~/parflow-runs/three_level_plan_review/step_b_report_full.json` (sha256 6b200850). The report after the loam runs is `step_b_report_after_loam.json` (sha256 6a0300cf).

## 1. Outcome

**No branch passed step B.**

| Branch | Outcome | Miss | F2 runs | Next by registration §7 |
|---|---|---|---|---|
| Loam, 10 % | Not established | Time step: two heads | skipped by rule | Arik decides |
| Loam, level | Not established | Time step: one head | skipped by rule | Arik decides |
| Clay, 10 % | Not established | Time step: one head | skipped by rule | Arik decides |
| Clay, level | **Fails at F1** | Mesh: one head | done | The branch stops |

Step C can start only for a soil and section that passed. So step C can start for none. Steps D and E come after step C.

18 of the 24 named runs started. The skip rule stopped six F2 runs. All 18 runs reached 0.9 d and passed all gates. No run was capped, and none ran twice.

## 2. The misses

All five misses are pressure heads at probes. No required volume, rate or time missed its mark.

| Section | Comparison | Channel | Reading | F1 [m] | Finer run [m] | Difference [mm] | Mark [mm] | Screen F1 / finer [m] |
|---|---|---|---|---|---|---|---|---|
| Loam, 10 % | F1 to H1 | with | P1@0.9 | -0.1471 | -0.1500 | 2.85 | 1.25 | 6.2e-08 / 1.2e-07 |
| Loam, 10 % | F1 to H1 | with | P2@0.9 | -0.1044 | -0.1059 | 1.48 | 1.25 | 1.2e-08 / 3.8e-10 |
| Loam, level | F1 to H1 | with | P5@0.9 | -0.7649 | -0.7623 | 2.59 | 1.25 | 1.9e-10 / 2.8e-11 |
| Clay, 10 % | F1 to H1 | with | P5@0.6 | -0.8175 | -0.8238 | 6.27 | 1.25 | 1.5e-16 / 1.6e-12 |
| Clay, level | F1 to F2 | without | P5@0.9 | 0.0187 | 0.0260 | 7.27 | 5.00 | none (saturated) |

The screen values of the four unsaturated misses are at most 1.2e-7 m. They are far under the 1.25 mm that gives the label "convergence not excluded". The screen ignores flow between cells. It is not a bound.

## 3. What held

| Section | Comparison | Required readings that hold | Largest volume, rate or time difference, as a part of its mark | Largest head difference [mm] |
|---|---|---|---|---|
| Loam, 10 % | F1 to H1 | 36 of 38 | 0.16 | 2.85 |
| Loam, 10 % | F1 to F2 | not run | not run | not run |
| Loam, level | F1 to H1 | 27 of 28 | 0.03 | 2.59 |
| Loam, level | F1 to F2 | not run | not run | not run |
| Clay, 10 % | F1 to H1 | 37 of 38 | 0.09 | 6.27 |
| Clay, 10 % | F1 to F2 | not run | not run | not run |
| Clay, level | F1 to H1 | 28 of 28 | 0.03 | 0.20 |
| Clay, level | F1 to F2 | 27 of 28 | 0.04 | 7.27 |

Channel effect (with the channel minus without), per metre of channel:

| Section | Channel effect on | F1 [L] | H1 [L] | F2 [L] |
|---|---|---|---|---|
| Loam, 10 % | Outflow at 0.9 d | -79.01 | -78.98 | not run |
| Loam, level | Surface water at 0.6 d | -73.94 | -73.95 | not run |
| Clay, 10 % | Outflow at 0.9 d | -63.61 | -63.58 | not run |
| Clay, level | Surface water at 0.6 d | -55.37 | -55.38 | -55.42 |

These values are not accepted results, because no branch passed. In every comparison that ran, the channel effect on these volumes changes by at most 0.05 L.

## 4. Runs

| Run | Wall [s] | Accepted steps | Failed tries | Largest imbalance [L] | Largest Re | Largest surface depth [mm] | Surface solves that gave up |
|---|---|---|---|---|---|---|---|
| loam_s10_ch_F1 | 26 | 447 | 6 | 6.8e-07 | 0.21 | 0.1 | 52 |
| loam_s10_no_F1 | 6 | 391 | 0 | 5.3e-06 | 0.00 | 0.2 | 0 |
| loam_s0_ch_F1 | 47 | 482 | 9 | 1.0e-06 | 0.21 | 39.4 | 61 |
| loam_s0_no_F1 | 5 | 376 | 0 | 4.1e-06 | 0.00 | 113.3 | 0 |
| loam_s10_ch_H1 | 16 | 894 | 0 | 9.2e-07 | 0.21 | 0.1 | 0 |
| loam_s10_no_H1 | 11 | 782 | 0 | 7.7e-06 | 0.00 | 0.2 | 0 |
| loam_s0_ch_H1 | 17 | 968 | 3 | 2.2e-06 | 0.21 | 39.4 | 1 |
| loam_s0_no_H1 | 10 | 752 | 0 | 2.0e-06 | 0.00 | 113.4 | 0 |
| clay_s10_ch_F1 | 60 | 1138 | 50 | 2.1e-06 | 0.26 | 0.2 | 51 |
| clay_s10_no_F1 | 19 | 664 | 15 | 1.2e-06 | 0.00 | 0.2 | 0 |
| clay_s0_ch_F1 | 54 | 695 | 7 | 4.8e-06 | 0.24 | 134.3 | 63 |
| clay_s0_no_F1 | 6 | 375 | 0 | 2.9e-06 | 0.00 | 189.6 | 0 |
| clay_s10_ch_H1 | 80 | 2412 | 119 | 8.2e-06 | 0.26 | 0.2 | 0 |
| clay_s10_no_H1 | 24 | 1328 | 0 | 5.8e-07 | 0.00 | 0.2 | 0 |
| clay_s0_ch_H1 | 27 | 1390 | 0 | 5.2e-06 | 0.23 | 134.3 | 3 |
| clay_s0_no_H1 | 10 | 750 | 0 | 2.2e-06 | 0.00 | 189.7 | 0 |
| clay_s0_ch_F2 | 233 | 1193 | 77 | 3.4e-06 | 0.45 | 134.4 | 467 |
| clay_s0_no_F2 | 33 | 382 | 0 | 1.7e-07 | 0.00 | 189.8 | 1 |

Largest memory use: 0.11 GB.

## 5. Readings

Volumes and rates of the F1 runs, per metre of channel. The rain is 300 L. t10, t50 and t90 are those of the F1 to H1 comparison.

| Run | Outflow [L] | Stored change [L] | Surface water 0.6 / 0.9 d [L] | Peak rate [L/d] | t10 / t50 / t90 [d] | Fill intake, or intake at its place [L] |
|---|---|---|---|---|---|---|
| loam_s10_ch_F1 | 60.8 | 239.2 | 0.1 / 0.0 | 171 | 0.120 / 0.387 / 0.564 | 124.7 |
| loam_s10_no_F1 | 139.8 | 160.2 | 0.1 / 0.0 | 258 | 0.104 / 0.327 / 0.546 | 40.4 |
| loam_s0_ch_F1 | 0.0 | 300.0 | 39.4 / 0.0 | 0 | none (no outflow) | 196.6 |
| loam_s0_no_F1 | 0.0 | 268.5 | 113.3 / 31.5 | 0 | none (no outflow) | 67.1 |
| clay_s10_ch_F1 | 145.9 | 154.1 | 0.1 / 0.0 | 326 | 0.125 / 0.370 / 0.555 | 106.8 |
| clay_s10_no_F1 | 209.6 | 90.4 | 0.1 / 0.0 | 360 | 0.072 / 0.307 / 0.542 | 22.9 |
| clay_s0_ch_F1 | 0.0 | 203.4 | 134.3 / 96.6 | 0 | none (no outflow) | 154.7 |
| clay_s0_no_F1 | 0.0 | 160.2 | 189.6 / 139.8 | 0 | none (no outflow) | 40.1 |

Heads [m] at the probes of registration §5, all runs:

| Run | P1 at 0.6 | P1 at 0.9 | P2 at 0.6 | P2 at 0.9 | P3 at 0.6 | P3 at 0.9 | P4 at 0.6 | P4 at 0.9 | P5 at 0.6 | P5 at 0.9 | P6 at 0.6 | P6 at 0.9 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| loam_s10_ch_F1 | 0.2961 | -0.1471 | 0.2271 | -0.1044 | 0.1215 | -0.1699 | 0.1457 | -0.1717 | -1.1582 | -1.1582 | 0.0863 | -0.1648 |
| loam_s10_no_F1 | 0.0013 | -0.1478 | 0.0009 | -0.1333 | 0.0003 | -0.1858 | 0.0030 | -0.1834 | -1.1582 | -1.1582 | 0.0146 | -0.1742 |
| loam_s0_ch_F1 | 0.3473 | -0.0342 | 0.2742 | -0.0300 | 0.1829 | -0.1306 | 0.1829 | -0.1306 | -1.1656 | -0.7649 | 0.1070 | -0.1372 |
| loam_s0_no_F1 | 0.0593 | 0.0217 | 0.0443 | 0.0190 | 0.0833 | 0.0261 | 0.0833 | 0.0261 | -1.1656 | -1.1656 | 0.0833 | 0.0261 |
| loam_s10_ch_H1 | 0.2961 | -0.1500 | 0.2271 | -0.1059 | 0.1215 | -0.1702 | 0.1457 | -0.1721 | -1.1582 | -1.1582 | 0.0863 | -0.1651 |
| loam_s10_no_H1 | 0.0013 | -0.1481 | 0.0009 | -0.1336 | 0.0003 | -0.1862 | 0.0031 | -0.1838 | -1.1582 | -1.1582 | 0.0146 | -0.1745 |
| loam_s0_ch_H1 | 0.3473 | -0.0346 | 0.2743 | -0.0304 | 0.1829 | -0.1309 | 0.1829 | -0.1309 | -1.1656 | -0.7623 | 0.1070 | -0.1376 |
| loam_s0_no_H1 | 0.0594 | 0.0217 | 0.0444 | 0.0190 | 0.0833 | 0.0261 | 0.0833 | 0.0261 | -1.1656 | -1.1656 | 0.0833 | 0.0261 |
| clay_s10_ch_F1 | 0.2973 | -0.0273 | 0.2448 | -0.0261 | 0.1252 | -0.1743 | 0.1498 | -0.1592 | -0.8175 | -0.0322 | 0.0988 | -0.1786 |
| clay_s10_no_F1 | 0.0058 | -0.1850 | 0.0064 | -0.1640 | 0.0017 | -0.2384 | 0.0068 | -0.2322 | -1.1582 | -1.1582 | 0.0198 | -0.2194 |
| clay_s0_ch_F1 | 0.4425 | 0.4052 | 0.3785 | 0.4912 | 0.2796 | 0.2685 | 0.2796 | 0.2685 | 0.0129 | 1.5810 | 0.2081 | 0.2685 |
| clay_s0_no_F1 | 0.1344 | 0.1146 | 0.1190 | 0.1076 | 0.1588 | 0.1258 | 0.1588 | 0.1258 | -1.1656 | 0.0187 | 0.1588 | 0.1258 |
| clay_s10_ch_H1 | 0.2973 | -0.0274 | 0.2448 | -0.0263 | 0.1252 | -0.1745 | 0.1498 | -0.1594 | -0.8238 | -0.0322 | 0.0988 | -0.1787 |
| clay_s10_no_H1 | 0.0057 | -0.1854 | 0.0064 | -0.1644 | 0.0017 | -0.2388 | 0.0068 | -0.2326 | -1.1582 | -1.1582 | 0.0198 | -0.2198 |
| clay_s0_ch_H1 | 0.4425 | 0.4052 | 0.3785 | 0.4912 | 0.2796 | 0.2685 | 0.2796 | 0.2685 | 0.0127 | 1.5810 | 0.2081 | 0.2685 |
| clay_s0_no_H1 | 0.1344 | 0.1146 | 0.1190 | 0.1076 | 0.1589 | 0.1257 | 0.1589 | 0.1257 | -1.1656 | 0.0185 | 0.1589 | 0.1257 |
| clay_s0_ch_F2 | 0.4426 | 0.4052 | 0.3789 | 0.4911 | 0.2798 | 0.2685 | 0.2798 | 0.2685 | 0.0173 | 1.5810 | 0.2084 | 0.2685 |
| clay_s0_no_F2 | 0.1334 | 0.1162 | 0.1177 | 0.1096 | 0.1584 | 0.1267 | 0.1584 | 0.1267 | -1.1656 | 0.0260 | 0.1584 | 0.1267 |

## 6. Where in time each difference shows

| Miss | At 0.6 d (end of rain) | At 0.9 d | So the difference arises |
|---|---|---|---|
| Loam, 10 %, P1 and P2 | F1 and H1 agree within 0.03 mm | 2.85 mm and 1.48 mm | in the drainage |
| Loam, level, P5 | Unchanged from the start in both | 2.59 mm | in the drainage |
| Clay, 10 %, P5 | 6.27 mm | F1 and H1 agree within 0.06 mm | in the storm |
| Clay, level, P5 without channel (F1 to F2) | Unchanged from the start in both | 7.27 mm | in the drainage |

Finding 8 reads the three misses at P5, the deep probe.

## 7. Findings

1. **Volumes, rates and times are much less sensitive than point heads.** The largest difference of a required volume, rate or time is 0.16 of its mark. Heads miss by up to 5.0 times the F1 to H1 mark.
2. **Estimate of the time error of F1.** The time method is backward Euler, so its error is first order in the step. Then the error of F1 is about two times the F1 to H1 difference. That gives 5.7 mm (loam 10 %, P1), 5.2 mm (loam level, P5) and 12.5 mm (clay 10 %, P5). The plan's head mark is 5 mm. This is an estimate. At a moving front, first order can fail.
3. **A smaller largest step alone does not refine clay at 10 %.** In that run with a channel, 4 % of the storm and 22 % of the drainage ran at the largest step of 0.0025 d. In the loam runs with a channel, 89 % to 95 % of each period ran at it. The iteration count and the failed tries set most clay steps.
4. **Half steps did not always cost double.** H1 took 0.37 to 1.8 times the wall time of its F1 run. In three of the four runs with a channel, H1 had fewer failed tries than F1. In clay at 10 %, failed tries rose from 50 to 119.
5. **The level sections pond.** The largest surface depth is 0.19 m (clay, level, without channel). All level runs finished. The surface solve gave up up to 467 times in one run (clay, level, with channel, F2). The run passed its gates.
6. **One text of the launcher's check is incomplete.** For `loam_s0_no_F2`, it says that `loam_s0_ch_F2` of the branch is not done. It does not name the miss that skips both. The reviewer read this and said to leave the code.
7. **The mesh is not checked for three branches.** Loam at both slopes and clay at 10 % have no F2 run.
8. **Three of the five misses are at a moving front.** Each miss at P5 is at the first saved time at which P5 leaves its start value. In loam (level) and clay (10 %), the wetting front arrives. In clay (level), the water table rises. A head at a passing front measures the timing of the front, and a few mm there is a small shift in time. I did not test this reading. The other two misses are not of this kind. They are P1 and P2 in loam at 10 %, in and under the channel, at the end of the drainage.

## 8. Cost and ledger

- 18 named starts, 687 s of run time (0.19 h). The longest run took 233 s.
- Package 1 after step B: 53 of 190 starts, 1.11 of 80 run hours.
- Solver repairs in step B: none. Reader repairs after results: none.

## 9. What the result means, and what it does not mean

- Some point heads at F1 move by more than the registered marks. This occurs if the step or the mesh is refined.
- It is no evidence that the volumes are accurate. F1, H1 and F2 show stability under refinement only.
- No volume of a branch without F2 runs has a mesh check.
- No result says that the sand values are right. No result is compared with a measurement.
- It says nothing about the link between sections, which is step E.
- Level clay reads Fails at F1. By registration §7, that branch stops, whatever is decided for the other three. Only Arik and a new registration can reopen it.
- No mark, step or rule changed. A change needs Arik's decision and a new registration.
