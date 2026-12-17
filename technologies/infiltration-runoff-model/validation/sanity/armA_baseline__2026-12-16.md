# Arm A baseline: the frozen coupler on C1 and C2 with flagged chunks accepted and the stop rule off (2026-12-16)

**Registration:** `docs/plans/2026-12-14-architecture-comparison-registration.md` §6.4, "Fixed now" item 3. **Arik:** "Proceed as
recommended" (to the reviewer, 2026-12-16). **Run and read by the reviewer session.** Code `8b0d31a`, tree clean, no tracked
file edited. Launch script kept beside the output: `~/parflow-runs/armA_baseline/armA_baseline.py` (sha256 b5334437…8a12f0).
Launched 16:06, ended 19:39, on AC, lone on the machine.

It is a baseline for the comparison record. It is not a gate on arm A and sets no pass mark.

## 1. The calls

| | C1 | C2 |
|---|---|---|
| Case | `rc_clay_dry` L1 (V4 RC drywell, dry clay) | `v8_open` L1 (V8 two storms) |
| Call | `w4b3e.flag_kw(8, …)`: G3 with `on_limit` "flag" | `w4b3e.flag_kw(32, …)`: G4 with `on_limit` "flag" |
| One change | `stop_flagged=None` | `stop_flagged=None` |
| Guards kept | power gate, disk guard, soft wall cap 3 h | the same |

Neither run reached a guard. The run did not pass `top_cells`, so C2's top storage was rebuilt afterwards from the run
directory with `w4b3.top_series`, as W4b-3's own readings do.

## 2. C1

| Quantity | Value |
|---|---|
| Completed | yes, 0.9 d; 208 chunks; 5,365 s |
| Flagged chunks accepted | **110 of 208**: 0 before 0.1 d; 4 in 0.1–0.2; 1 in 0.2–0.3; 46 in 0.3–0.437; 55 in 0.437–0.6; 2 in 0.6–0.62; 2 after |
| Feedback iterations | mean 6.6 of 8; 1,164 host restores |
| R(0.9 d) | **2.8424 m³**, +0.0722 m³ (+2.6 %) against the reference 2.7702 |
| Host books | +0.022 % of rain (`host_resid_over_rain`); with specific storage −0.0016 % |
| Spill to EXIT | 0.3706 m³ |

October's coupler gave 2.8369 m³ (+2.4 %) with 4 flagged chunks in 3,657 s. W4b-3e A3 (G4, refine, stop on flags) stopped at
0.437 d.

**Beside arm B's gate rerun** (`~/parflow-runs/armB/c1b`, stalled at 0.6149 d; values in m³; arm A's R by `w4b2.recharge` on
the checkpoint at the chunk boundary named):

| t [d] (A / B) | R | capture | exchange | network V | edge outflow | spill |
|---|---|---|---|---|---|---|
| 0.23955 / 0.23957 | 1.2069 / 1.2123 | 0.4766 / 0.4833 | 0.3559 / 0.3619 | 0.1207 / 0.1215 | 0.0847 / 0.0847 | 0 / 0 |
| 0.43766 / 0.43747 | 2.0989 / 2.1032 | 1.1666 / 1.1718 | 1.0137 / 1.0189 | 0.1529 / 0.1529 | 0.3491 / 0.3495 | 0.1135 / 0.1140 |
| 0.60000 / 0.60000 | 2.6926 / 2.6974 | 1.5515 / 1.5568 | 1.3973 / 1.4027 | 0.1541 / 0.1541 | 0.7299 / 0.7293 | 0.3700 / 0.3694 |

At 0.6 d arm B is +0.0047 m³ (+0.18 %) in R and +0.0053 m³ in capture; edge outflow and spill agree to 0.6 L.

## 3. C2

| Quantity | Value | October L1 |
|---|---|---|
| Completed | yes, 1.1 d; 273 chunks; 7,413 s | yes; 756 s |
| Flagged chunks accepted | **220 of 273**: 96 in storm 1, 1 between, 122 in storm 2, 1 after | 4 |
| Feedback iterations | mean 26.9 of 32; 7,074 host restores | |
| Storm ratio | **1.2692**, inside [1.07, 1.37] | 1.2728 |
| S_eq(0.50) | **0.9564**, misses ≥ 0.98 | 0.9564 |
| Host books | +0.0002 % of rain | passed |

## 4. What the reviewer reads from it

1. **The frozen coupler completes both cases when flagged chunks are accepted**, in 1.5 h and 2.1 h. Under the December
   configuration more than half of C1's chunks and four fifths of C2's end unconverged at the registered tolerance.
2. **On C1 the flags did not move the answer that can be checked.** Up to 0.6 d the baseline, with 107 flagged chunks, and
   the monolithic prototype, which accepts no unconverged step, agree to 0.18 % in R and to under 1 L in edge outflow and
   spill. The October run with 4 flags and this run with 110 end within 0.006 m³ of each other. So the +2.4 to +2.6 % against
   the reference is not shown to come from unconverged coupling; the prototype carries the same closures and tracks the
   same numbers. This is agreement between two codes that share closures, not accuracy, and it stops at 0.6 d: the
   recession, where the reference is read, exists in arm A only.
3. **On C2 the miss of S_eq(0.50) repeats to four digits** at 4 flags (October) and 220 flags (now). It does not depend on
   the coupling budget. That fits the registration's hypothesis that the miss is the storage law on a sloping chain; it is
   still a hypothesis.
4. **Corrected 2026-12-16, after the first commit of this record (`f5eb040`).** That commit said W4b-3e A3's archive had a
   cumulative spill of 0.0001 m³ at 0.4374 d. That figure was a unit error of the executing session, which the reviewer
   repeated without recomputing: `spill` is m³ per chunk, not a rate. Summed, A3's spill is 0.1185 m³ at 0.43736 d
   (reviewer's recomputation), starting at 0.3015 d. So G4 spills 5.0 L more than this run at 0.437 d and its edge outflow
   is 5.8 L higher (0.3549 against 0.3491); arm B is within 0.5 L of this run in both. The 5 to 6 L lies between arm A's
   two configurations (G4 with refinement, max_iter 32, against G3-flag, max_iter 8) and its cause is not examined.
5. **Not done:** no L2 run, no matched control from this launch (the host books above are the run's own), no reading of
   the flagged chunks' residuals (`feedback_resid_max` 12.4 on C1 and 53.5 on C2 are in the JSON, units not checked).

## 5. Files (`~/parflow-runs/armA_baseline/`; keep until the final record)

| File | sha256 |
|---|---|
| `armA_baseline_C1.json` | f0037a89038f43e4a02256a02ecbe7065e9d6b1b20abaae37497c83ec96d0324 |
| `armA_baseline_C2.json` | e89bffea5681095192c265291767c147729717e7bbdb4fa16aaaf8d4546937ee |
| `C1/coupled.npz` | 9c895d7e66783695743c7091a1c82d25eb9c67758d2d46c116ec3f04750a6452 |
| `C2/coupled.npz` | 1dd336a9f64670d4ec0c3ee95a41583bc29daec22b82be12e4b7ddadbaaf8a8b |

C1 4.6 GB, C2 17 GB.
