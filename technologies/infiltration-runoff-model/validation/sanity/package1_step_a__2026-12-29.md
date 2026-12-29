# Package 1, step A: head-driven surface flow in the 2-D solver, record (2026-12-29)

**Review:** the reviewer (pids-5d) accepted draft 2 (sha256 a7ff9f02) with three text additions. This text has them. The reviewer recomputed sampled values of §3 and §4, the §6 counts, the run time and the number of starts. The reviewer's message names no Codex or Antigravity read of this record.

- **Registration:** `docs/plans/2026-12-29-package1-step-a-registration.md`, with additions 1 to 3 (621dc74, 882e613, ee4df6a, c505622).
- **Approval:** Arik approved package 1 on 2026-12-29. Arik approved the corrected balance gate and the 18 reruns on the same day, in the reviewer's session: "Approved, please proceed".
- **Arik and the result:** Arik approved the corrected gate and the reruns before the round 2 values existed. I reported the round 2 result to Arik on 2026-12-29. Arik has not answered. The outcome stays "by the corrected reader" until Arik accepts the correction.
- **Code:** round 1 ran at ee4df6a. Round 2 ran at c505622. Each run's `settings.json` states a clean tree. c505622 changes the reader, its tests, the run folder of the launcher and the registration. It changes no solver file. 618 tests passed at c505622.
- **Runs:** `~/parflow-runs/package1/stepA/` (round 1, 17 runs) and `~/parflow-runs/package1/stepA_round2/` (round 2, 18 runs).

## 1. Outcome

**Step A passed, by the corrected reader.**

| Reader | Data | Reading | File (sha256, first 8) |
|---|---|---|---|
| As committed before the runs (ee4df6a) | round 1, without HA3 | Not established | `stepA/strip_report_before_HA3.json` 8b865324 |
| As committed before the runs (ee4df6a) | round 2, all runs | Not established | `stepA_round2/strip_report_by_ee4df6a_reader.json` ffa7d710 |
| Corrected (c505622) | round 2, all runs | Step A passed | `stepA_round2/strip_report.json` 91370106 |

The check reports are `stepA/checks_report.json` (b508cbb8) and `stepA_round2/checks_report.json` (f4dbdffb). All 12 check runs pass in both.

The second row is a run of the file `stepa_read.py` of ee4df6a on the round 2 data. I made it after the corrected reading. The two readings of round 2 differ only in the balance gate of HA2, HA2a, HA2b and HA4.

**The defect.** The first reader applied the limit of 0.05 L to the "fill" items of runs without fills. Such a run has no fill cell. The item is the intake at the fill's place, and it is not a balance. It is 40.58 L in HA2, HA2a and HA2b, and 23.08 L in HA4. The error is mine. The sentence in addition 2 and point 6 of the reviewer's read repeat it. Addition 3 gives the corrected gate. No mark changed.

## 2. Check runs

| Run | Reading | Value | Mark |
|---|---|---|---|
| K1 | largest change of p or p_s | 1.6e-15 m | 1e-6 m |
| K2 | outflow at t_c, 2 t_c, 4 t_c | 0.20 %, 0.12 %, 0.05 % | 2 % |
| K2 | depth at 4 t_c, x >= 0.1 m | 0.09 %, 2.2e-07 m | 2 %, 5 mm |
| K2h | outflow at t_c, 2 t_c, 4 t_c | 0.28 %, 0.07 %, 0.03 % | 2 % |
| K2h | depth at 4 t_c, x >= 0.1 m | 0.10 %, 2.2e-07 m | 2 %, 5 mm |
| K3a | largest depth error | 4.4e-07 m, 0.004 % | 5 mm, 2 % |
| K3ah | largest depth error | 2.2e-07 m, 0.002 % | 5 mm, 2 %, not more than K3a |
| K3b | largest depth error | 1.6e-06 m, 0.025 % | 5 mm, 2 % |
| K3bh | largest depth error | 8.3e-07 m, 0.012 % | 5 mm, 2 %, not more than K3b |
| K3c | largest depth error | 0.191 mm (relative 11.5 % at x = 8.52 m) | 5 mm. Relative error reported only |
| K3ch | largest depth error | 0.206 mm (relative 18.8 % at x = 8.51 m) | 5 mm. Relative error reported only |
| K4 | depth against the level pool | 1e-07 m, no depth below zero | 1 mm |
| K5 | depth against the mean depth | 5.1e-13 m | 1e-6 m |
| K5m | largest mirror difference, five times | 3.1e-18 m, takes the steps of K5 | 1e-6 m |

- In K3a to K3ch the outflow differs from the inflow by at most 2.6e-07 % (mark 0.1 %).
- The largest water balance item of all check runs is 3e-06 L per metre (K4). Each run is inside its mark.
- K4, last column: computed depth 0.093312 m, reference 0.093312 m.

## 3. Strip runs (report only)

Nine units, F1, 10 % slope, long storm, rain 2,700 L per metre of channel length. All values are per metre of channel length. All six runs pass their gates.

| Run | Soil | Fills | g0 | Wall [s], new / partner | Accepted steps, new / partner | Failed steps, new / partner | Largest gated imbalance [L] | Largest up-slope flow [L/d] |
|---|---|---|---|---|---|---|---|---|
| HA2 | loam | no | 1e-4 | 78 / 81 | 461 / 461 | 1 / 1 | 4.4e-05 | 0 |
| HA2a | loam | no | 1e-3 | 78 / 81 | 461 / 461 | 1 / 1 | 4.4e-05 | 0 |
| HA2b | loam | no | 1e-5 | 79 / 81 | 461 / 461 | 1 / 1 | 4.4e-05 | 0 |
| HA1 | loam | yes | 1e-4 | 102 / 105 | 477 / 477 | 0 / 0 | 2.6e-07 | 0 |
| HA4 | clay | no | 1e-4 | 389 / 408 | 1644 / 1649 | 5 / 7 | 1e-05 | 0 |
| HA3 | clay | yes | 1e-4 | 1736 / 1871 | 3437 / 3515 | 394 / 404 | 0.00013 | 0 |

The wall times are not a controlled speed test. No step count is much smaller than that of its partner. The many failed steps of HA3 are not new with the head-driven law: its kinematic partner has 404.

| Reading | HA2 | HA1 | HA4 | HA3 |
|---|---|---|---|---|
| Outflow at 0.9 d [L] | 1241.7 | 395.2 | 1871.4 | 1243.9 |
| Change of stored water [L] | 1458.3 | 2304.8 | 828.6 | 1456.1 |
| Surface water at the end [L] | 0.0 | 0.0 | 0.0 | 0.0 |
| Fill intake, or intake at its place [L] | 364.9 | 1578.3 | 207.4 | 1108.3 |
| Peak rate [L/d] | 2268 | 1587 | 3213 | 2952 |
| t10 [d] | 0.1051 | 0.3167 | 0.0728 | 0.1882 |
| t50 [d] | 0.3263 | 0.4664 | 0.3070 | 0.3843 |
| t90 [d] | 0.5457 | 0.5751 | 0.5419 | 0.5581 |

**g0.** HA2a and HA2b differ from HA2 by at most 9.3e-05 L in each volume.

**Against the kinematic partner.** Over the six runs, the largest differences are:

- 0.015 L in a volume (0.00056 % of the rain),
- 0.042 L/d in the peak rate,
- 2.5e-06 d in t10, t50 or t90.

The old estimate was less than 0.5 % of the rain (estimate, not measured).

**Against ATS** (stored values of earlier runs, no new ATS run). Volumes show the percent of the rain.

| Head-driven minus ATS | HA2 | HA1 | HA4 | HA3 |
|---|---|---|---|---|
| Outflow at 0.9 d [L] | +42.5 (+1.57 %) | +26.4 (+0.98 %) | +26.7 (+0.99 %) | +21.0 (+0.78 %) |
| Change of stored water [L] | -42.5 (-1.57 %) | -26.4 (-0.98 %) | -26.9 (-1.00 %) | -21.0 (-0.78 %) |
| Surface water at the end [L] | +0.0 (+0.00 %) | +0.0 (+0.00 %) | +0.0 (+0.00 %) | +0.0 (+0.00 %) |
| Fill intake, or intake at its place [L] | -10.6 (-0.39 %) | +11.7 (+0.43 %) | -6.7 (-0.25 %) | -3.5 (-0.13 %) |
| Peak rate [L/d] | +2.9 | +30.3 | +31.7 | +2.8 |
| t10 [d] | -0.0158 | -0.0156 | -0.0056 | -0.0067 |
| t50 [d] | -0.0185 | -0.0161 | -0.0076 | -0.0068 |
| t90 [d] | -0.0187 | -0.0167 | -0.0083 | -0.0071 |

## 4. Channel effect (with fills minus without)

| Soil | Reading | Head-driven | Kinematic | ATS |
|---|---|---|---|---|
| loam | Outflow at 0.9 d [L] | -846.5 (-31.35 %) | -846.5 (-31.35 %) | -830.4 (-30.76 %) |
| loam | Change of stored water [L] | +846.5 (+31.35 %) | +846.5 (+31.35 %) | +830.4 (+30.76 %) |
| loam | Fill intake, or intake at its place [L] | +1213.3 (+44.94 %) | +1213.3 (+44.94 %) | +1191.1 (+44.11 %) |
| loam | Peak rate [L/d] | -680.1 | -680.1 | -707.5 |
| loam | t10 [d] | +0.2116 | +0.2116 | +0.2113 |
| loam | t50 [d] | +0.1402 | +0.1402 | +0.1377 |
| loam | t90 [d] | +0.0294 | +0.0294 | +0.0274 |
| clay | Outflow at 0.9 d [L] | -627.4 (-23.24 %) | -627.4 (-23.24 %) | -621.6 (-23.02 %) |
| clay | Change of stored water [L] | +627.4 (+23.24 %) | +627.4 (+23.24 %) | +621.6 (+23.02 %) |
| clay | Fill intake, or intake at its place [L] | +900.8 (+33.36 %) | +900.8 (+33.36 %) | +897.7 (+33.25 %) |
| clay | Peak rate [L/d] | -261.0 | -260.9 | -232.0 |
| clay | t10 [d] | +0.1154 | +0.1154 | +0.1164 |
| clay | t50 [d] | +0.0772 | +0.0772 | +0.0764 |
| clay | t90 [d] | +0.0162 | +0.0162 | +0.0150 |

## 5. The two rounds, run by run

| Runs | What differs in the report entry |
|---|---|
| K1 to K5m (12) | git head and wall time |
| HA1 | git head, wall time and wall ratio |
| HA2, HA2a, HA2b, HA4 | git head, wall time, wall ratio, balance gate, largest gated imbalance, gate result |
| HA3 | no round 1 run |

All readings of the runs that are in both rounds are equal. I also compared the run files byte for byte.

- The time series, the step lists, the stored states, the last accepted states and the failed iterates are identical.
- `checkpoint.npz` differs in the strip runs. The code writes it every 60 s of wall time, so two runs can store different model times.
- `settings.json` differs in git head, process id and start time (K5m also in the path of its K5 run).
- `summary.json` and `cap.json` differ in times, memory use and paths.

## 6. Surface solve counts (round 2)

| Run | Accepted steps | Failed steps | At the aim | By round-off | By rule 2 | Gave up | Largest accepted [m] |
|---|---|---|---|---|---|---|---|
| K1 | 130 | 72 | 0 | 130 | 0 | 72 | 9.998e-09 |
| K2 | 715 | 0 | 715 | 0 | 0 | 0 | 8.487e-13 |
| K2h | 715 | 0 | 715 | 0 | 0 | 0 | 8.848e-13 |
| K3a | 204 | 0 | 3 | 201 | 0 | 0 | 4.266e-10 |
| K3ah | 204 | 0 | 1 | 203 | 0 | 0 | 1.852e-09 |
| K3b | 204 | 0 | 81 | 123 | 0 | 0 | 6.296e-12 |
| K3bh | 204 | 0 | 7 | 197 | 0 | 0 | 2.478e-11 |
| K3c | 204 | 0 | 2 | 202 | 0 | 0 | 1.713e-10 |
| K3ch | 204 | 0 | 0 | 204 | 0 | 0 | 7.886e-10 |
| K4 | 420 | 8 | 6 | 413 | 1 | 8 | 2.368e-09 |
| K5 | 1000 | 0 | 999 | 1 | 0 | 0 | 1.075e-12 |
| K5m | 1000 | 0 | 999 | 1 | 0 | 0 | 1.075e-12 |
| HA2 | 461 | 1 | 2462 | 0 | 0 | 0 | 9.924e-13 |
| HA2a | 461 | 1 | 2461 | 0 | 0 | 0 | 9.786e-13 |
| HA2b | 461 | 1 | 2462 | 0 | 0 | 0 | 9.91e-13 |
| HA1 | 477 | 0 | 3396 | 1 | 0 | 2 | 1.537e-09 |
| HA4 | 1644 | 5 | 13594 | 0 | 0 | 0 | 9.986e-13 |
| HA3 | 3437 | 394 | 70295 | 1 | 0 | 2 | 2.304e-09 |

The counts include the trial points of the outer solver.

## 7. Findings

1. **K1 depends on the round-off rule of addition 1.** All 130 accepted solves of K1 passed by that rule. None met the aim of 1e-12 m. The largest accepted residual is 9.998e-9 m, and the limit is 1e-8 m.
2. **The named runs show behavior that the probe runs of addition 2 did not show.** The probe runs had no solve that gave up and none that rule 2 accepted. In the named runs, solves gave up in K1 (72), K4 (8), HA1 (2) and HA3 (2). Rule 2 accepted 1 solve, in K4.
3. **The K3c error does not decrease with halved widths.** It goes from 0.191 mm to 0.206 mm, and the relative error goes from 11.5 % to 18.8 %. Both depth errors are inside 5 mm. No registered gate compares them. §4 states that the front is sharp. I did not test why the error does not decrease. The additions for steps B to E must name this limit.
4. **The missing surface head of the kinematic law does not explain the outflow gap to ATS on this strip.** The head-driven law and the kinematic law give the same volumes within the values of §3. The head-driven results give 21.0 to 42.5 L more outflow than ATS. The cause is not found.
5. **The strip runs do not test flow up the slope.** At no accepted step did water flow up the slope at any face. Only the check runs test this flow.
6. **Deep water at rest limits the step size.** Addition 1 measured this on cases that are not registered. At 0.5 m of water, one day needs at least 5,000 steps. At 0.9 m, one day needs more than 30,000 steps. K1 is the registered instance: its pool is up to 0.30 m deep, and it took 130 accepted and 72 failed steps in 0.1 d. The limit applies to ponded channels and closed ends in steps C to E.

## 8. Cost and ledger

- 35 named starts: 17 in round 1 and 18 in round 2. The limit of package 1 is 120.
- Run time: 792 s in round 1 and 2,522 s in round 2, together 0.92 h of 80 h.
- All 35 runs ended with exit code 0. No run was capped. The largest memory use was 0.16 GB.
- HA3 took 1,736 s. Its projection was 1,813 s, under the 3,600 s mark.
- Solver repairs used: 0 of 2. Reader repairs after results: 1 (addition 3). Arik approved the reruns.

## 9. What the pass means, and what it does not mean

- The code solves the stated surface law on these cases.
- It is no evidence that this law is correct for thin flow on a real hillside.
- It is no mesh or step study of the strip with the new law.
- No result applies to the new sand. The strips use the old fill.
- The runs have channels only. No result is compared with a measurement. ATS is another code, not a measurement.

Step B is not started. It needs its registration addition, and Arik must see the sand values first.
