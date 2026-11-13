# W4b-2u record — the coupling interval at C′, with C′'s inner steps held in physical time

**Date:** 2026-11-12. **Prereg:** `docs/plans/2026-11-12-W4b-2u-coupling-interval-prereg.md` (registered `b67e64d`, amended §9 `2b35ec1`,
deviations §8-1 to §8-8). **Archive:** `~/parflow-runs/w4b2u/`. **Code:** shared M44 and M45 in `coupler.py`, `parflow_host.py` and
`w4b_ladder.py`, the driver `parflow/cases/w4b2u.py` (tests `d707312`, build `f8f2070`; §8-5 tests `c30e53f`… code `e582f30`; §8-7 tests
`f13aa99`, code `a37d536`), tests `network/tests/test_w4b2u.py` (25 pass). Every launch was on AC power. Nothing is pushed.

## 0. The reading in one paragraph

All six coupled runs ran complete, and every host clock followed its predicted chain exactly. The **registered** package stops at gate
I. Gate I failed on one field I had not exempted: the stream header's creation timestamp (§8-4, my error). So under the registered rule no
fine arm runs, and the registered decision is "incomplete (I)". On Arik's call (§8-5) the stream rule was corrected, and the fine arms
ran on the post hoc I2. The meters then needed a second post-failure amendment (§8-7, Arik's call): a no-solve terminal step that the
inherited KINSOL parser reads as "bad", and a crash in my R_h meter code. The **post hoc** reading after both amendments:
- **The 80-chunk coupling interval is too coarse at C′ for the storm storage, the depths and the outlet exit.** H − C reaches 24.9 b on the
  OBS items and 26.6 b on the fine-time storage. This is the size of W4b-2v's S1 (24.1 b), now with C′'s inner steps held fixed.
- **The change is coupling-led.** The restarts alone (R_h − C) move nothing beyond 0.033 b. The exchange-update cadence (H − R_h)
  carries the whole change.
- **No trend claim.** On the OBS items the change decreases from half to quarter (median ratio 0.501). On the fine-time storage it does
  not decrease in two windows (the forcing switches near chunks 62–70 and the rain-off, chunks 73–74). The registered trend rule
  therefore reads "not decreasing".
- The decision row is "too coarse, no trend": localize first; no schedule is chosen.

| part | registered | post hoc (§8-5, §8-7) |
|---|---|---|
| B, A, N, C_id, M_Cid | pass; A and N as predicted | (the same records) |
| gate I | **fails** (the stream header's `created`, §8-4) | I2 passes (every part bit for bit) |
| H, R_h, Q, Q_K, Q_T | not run | ran complete; clocks as predicted |
| the meters | — | H, Q_K pass; Q, Q_T, R_h through M2 (§8-7) pass |
| S_HC = H − C (b) | not run | **exceeds**: 24.9 b OBS, 26.6 b dense; beyond the envelope |
| S_QH = Q − H (b) | not run | **exceeds**: 12.8 b OBS, 23.7 b dense; beyond the envelope |
| R_RC = R_h − C (b) | not run | **pass**: 0.011 b OBS, 0.033 b dense |
| R_HR = H − R_h (b) | not run | **exceeds**: 24.9 b OBS, 26.6 b dense |
| I_Q = Q_K − Q (b/3) | not run | **exceeds** on the dense part only: 0.549 b (OBS 0.243 b) |
| T_Q = Q_T − Q (b/3) | not run | **pass**: 0.024 b |
| the dominance / the trend | — | coupling-led / not decreasing |
| the decision row | incomplete (I) | too coarse, no trend (complete; no open audit) |
| predictions | P1, P2 hit; P3 miss; P4–P13 not scoreable | P1–P6, P8–P11, P13 hit; P7, P12 miss |

This is a post hoc reading after two post-failure corrections of readers. Neither correction changed a run, a number of a run, or a
budget.

## 1. What ran

| stage | when (2026-11-12) | duration | result |
|---|---|---|---|
| B | 16:17–16:58 | 2,443 s | the test files 198/198, network 666 (2 skipped), cases 207; manifest 62 source, 279,828 comparator files |
| A | 16:59 | seconds | pass: A-I reproduces `W4b2y_A.json` "R0 /32" and "R0 /64"; every arm's chain equals F4 |
| N | 17:00 | 5 s | pass: N0 and N74 bit-identical press outputs, step tables and totals (N74 with a dump retry in piece 1 on both paths) |
| C_id, M_Cid | 17:08–17:31 | 1,149 s, 81 s | complete; 2,723 steps; the meter 80/80 |
| I | 17:33 | seconds | **fails** on the stream part only (§8-4) |
| B2, I2 (§8-5) | 17:43–17:52 | 504 s | B2 199/199; I2 passes |
| H, R_h, Q, Q_K, Q_T + meters | 18:04–18:45 | 1,349 / 1,500 / 1,439 / 2,177 / 1,479 s | all complete; meters below |
| B3, M2 (Q, Q_T, R_h) (§8-7) | 19:03–19:20 | 501 s; 446 / 456 / 423 s | B3 202/202; the three M2 meters pass |
| E, summary | 19:21–19:23 | 15 s, seconds | below |

- The five fine arms ran concurrently, each with its meter after it, under the §9-17 monitor. Swap stood at 5.6 GB at launch (left over
  from earlier work; system memory 44 % free) and did not grow. No arm went 60 min without a chunk commit.
- The provenance's caffeinate flag reads "False" on every launch. That is a detector defect (§8-8): every launch command used
  `caffeinate -s -i`, and macOS caffeinate asserts as a child of the command.

## 2. The runs

| arm | chunks | booked steps (predicted) | native runs | Newton iterations (all evaluations) | full residual at t_b | A6 | rung 0 | clock |
|---|---|---|---|---|---|---|---|---|
| C_id | 80 | 2,723 (2,723) | 275 | 19,841 | −9.6 mL | pass | all | as predicted |
| H | 160 | 3,090 (3,090) | 504 | 19,291 | −28.9 mL | pass | all | as predicted |
| R_h | 80 (160 pieces) | 3,090 (3,090) | 557 | 21,362 | −28.2 mL | pass | all | as predicted |
| Q | 320 | 3,485 (3,485) | 985 | 20,391 | −46.6 mL | pass | all | as predicted |
| Q_K | 320 | 6,126 (6,126) | 966 | 33,629 | −59.4 mL | pass | all | as predicted |
| Q_T | 320 | 3,485 (3,485) | 984 | 22,692 | −1.7 mL | pass | all | as predicted |

- Every run reached t_b with no flag, no rung-2 run and no native failure. D, M40 (38 records per coupled chunk) and strict M43 with the
  per-chunk substeps pass on every arm.
- **The clocks.** Every arm's booked chain equals stage A's chain at every native run, and the per-run arithmetic holds. On R_h the
  pieces follow H's chain: all 160 booked native runs of H and R_h have equal seeds and equal step vectors (read after E; E's own
  H-against-R_h line reports "80 differ" because of a reader identity defect, §8-8).
- **The residual at ×0.001 grows with refinement:** −9.6 mL (80 chunks), −28.9 (160), −46.6 (320), −59.4 mL (320 with K′'s refinement).
  ×0.0001 at 320 chunks gives −1.7 mL. A6 passes everywhere.
- **The meters.** H and Q_K pass. Q and Q_T first failed at fine chunk 294 (§8-6): a terminal step of 2.17e-19 d after the dump, with
  a KINSOL block that prints no norm and reports 0 iterations and 0 function evaluations. Stage A predicted that step. The inherited
  parser reads the block as "bad". R_h's registered meter replayed all 160 pieces and then crashed in my aggregation code. Under §8-7, M2
  reran the three meters with the no-solve rule and the fixed sum. All three pass. On Q and on Q_T the rule converted one booked block,
  and both step tables confirm the step is below ParFlow's time epsilon. On the whole archive the rule converts exactly the six
  chunk-294 blocks of Q and Q_T (three evaluations each) and nothing else.

## 3. The comparisons

Each comparison has an OBS part (the 1,640 frozen keys) and a dense part (V_F and depth on every row and the total and mean, at 3,201
canonical samples), at frac × b, with V on both members.

| comparison | frac | state | OBS: largest \|d\|/b (where) | OBS > frac b | dense: largest \|d\|/b (where) | dense > frac b |
|---|---|---|---|---|---|---|
| S_HC = H − C | 1 | exceeds | 24.90 (depth row 18, 0.167 d) | 618 | 26.62 (depth row 18, 0.153 d) | 69,658 |
| S_QH = Q − H | 1 | exceeds | 12.81 ((iv) out total, 0.208 d) | 496 | 23.69 (depth row 8, 0.254 d) | 57,175 |
| R_RC = R_h − C | 1 | pass | 0.011 (depth row 8, 0.292 d) | 0 | 0.033 (depth row 18, 0.156 d) | 0 |
| R_HR = H − R_h | 1 | exceeds | 24.91 (depth row 18, 0.167 d) | 618 | 26.62 (depth row 18, 0.153 d) | 69,658 |
| I_Q = Q_K − Q | 1/3 | exceeds | 0.243 (depth row 0, 0.292 d) | 0 | 0.549 (depth row 0, 0.265 d) | 515 |
| T_Q = Q_T − Q | 1/3 | pass | 0.022 ((iv) out total, 0.208 d) | 0 | 0.024 (depth row 18, 0.148 d) | 0 |

The split identity R_RC + R_HR = S_HC holds on all 1,640 keys.

**Named items** (L, depth in mm; C → H → Q, with R_h beside):

| item | C | H | Q | R_h | (H − C)/b | (Q − H)/b | (R_h − C)/b |
|---|---|---|---|---|---|---|---|
| V_F total, 0.167 d | 27.685 | 31.527 | 33.523 | 27.684 | +17.29 | +8.98 | −0.006 |
| depth mean, 0.167 d | 92.03 | 104.80 | 111.43 | 92.02 | +22.99 | +11.94 | −0.007 |
| (iv) out total, 0.208 d | 28.061 | 33.494 | 36.341 | 28.061 | +24.45 | +12.81 | −0.001 |
| P total, 0.083 d | 23.395 | 21.862 | 21.087 | 23.395 | −5.10 | −2.57 | 0.000 |
| V_F total, 0.292 d | 30.699 | 27.301 | 26.668 | 30.697 | −15.29 | −2.84 | −0.009 |
| (iv) out total, t_b | 109.88 | 113.78 | 114.47 | 109.88 | +5.43 | +0.96 | 0.000 |
| T_c total, t_b | 328.61 | 329.90 | 330.61 | 328.61 | +0.35 | +0.19 | 0.000 |

- The pattern is W4b-2v's S1 and S2 at C′'s inner steps. With shorter coupling intervals the fill system holds less early (P), more free
  water through the storm (V_F and depth), sends more out of the outlet from 0.208 d, and drains earlier after rain-off. W4b-2v's V_F
  total at 0.167 d was 27.91 → 31.63 → 33.60 L; here it is 27.69 → 31.53 → 33.52 L.
- The intake T_c passes the screen (0.35 b).
- By observable, S_HC's largest OBS exceedances are depth 24.9 b, (iv) out and net 24.5 b, V_F 19.7 b, P 9.2 b, (iii) out and net 7.4 b
  and X_c 6.9 b.

**The envelope (§9-9).** With m(o, r) from K′ − H32′, K″ − K′, I_Q and T_Q, S_HC has 65,148 exceedances beyond the envelope and 5,128
within it ("not separable under this screen"); S_QH has 52,137 beyond and 5,534 within. Both read "beyond the envelope". The envelope
is a descriptive sensitivity envelope; it is not an error bound and names no cause.

## 4. The split: restarts against exchange updates

- **R_h − C passes.** Splitting each host run into two restarts, with their carries and truncations, moves no OBS item beyond 0.011 b and
  no dense sample beyond 0.033 b. At C′, the host's restarts are not where the schedule acts.
- **H − R_h equals H − C** within the split identity. The dominance convention reads "coupling-led" on both populations (595 OBS keys,
  64,553 dense samples).
- **The boundary diagnostic** (§9-11, reported, no threshold) shows where the coupling cadence acts:

| pair | largest \|Δ\| pending delivery (boundary) | largest \|Δ\| sump pond | largest \|Δ\| requested source | largest \|Δψ\| in the sump columns |
|---|---|---|---|---|
| H − C | 9.43 L (74) | 5.03 L (70) | 3.96 L (63) | 10.7 m (51) |
| R_h − C | 0.002 L (75) | 0.002 L (74) | 0.004 L (45) | 0.019 m (75) |
| Q − H | 2.51 L (70) | 2.48 L (73) | 1.98 L (58) | 5.4 m (51) |

  At the start of chunk 74, C holds the whole of chunk 73's capture, 9.89 L, as pending delivery: the capture is booked as the next
  chunk's inflow. R_h holds the same 9.89 L, because it keeps C's exchange cadence. H holds 0.47 L, and Q holds 0.0 L: they have delivered
  the capture inside chunk 73. That is the per-chunk delivery lag that W4b-1e first
  measured. Here it is a candidate mechanism, not a tested cause. The largest domain |Δψ| (73 m at boundary 14) is a steep dry-front
  cell. At H's half boundaries, H's state differs from R_h's piece-0 output by up to 56 m in such cells. R_h has no exchange update
  there.

## 5. The trend (§9-10)

| population | n | trend | median \|Q − H\| / \|H − C\| | not decreasing | reversing |
|---|---|---|---|---|---|
| OBS keys beyond the envelope | 595 | decreasing | 0.501 | under 5 % | 0 |
| dense samples beyond the envelope | 64,553 | not decreasing | 0.452 | 3,824 (5.9 %) | 2,996 |

The package trend is "not decreasing". The dense members that do not decrease cluster in two windows (read after E):
- **Near the forcing switches** (the shortened chunks 62 and 68 and the chunks around them, about 0.215–0.243 d): 2,848 samples;
- **The rain-off** (chunks 73 and 74, 0.250–0.275 d): 972 samples;
- 4 samples at chunk 32.

At both, the quarter-schedule difference changes sign against the half-schedule one at many samples. This is what a timing shift of a
sharp transition does to a pointwise comparison. It is a description, not a tested cause. The OBS median of 0.501 matches W4b-2v's
S2 (0.504).

## 6. The checks on the finest schedule

- **T_Q passes:** ×0.001 → ×0.0001 on Q moves nothing beyond 0.024 b. The tolerance is screened on the fine schedule. The host residual
  falls from −46.6 to −1.7 mL.
- **I_Q exceeds on the dense part only.** K′'s refinement at Q moves the OBS items by at most 0.243 b. The dense part exceeds b/3 on 515
  samples: depth and V_F on rows 0–9 and the depth mean, between 0.258 and 0.267 d, inside chunk 74 (the dry-out), largest 0.549 b
  (depth row 0). At C the same refinement gave 0.5715 b there (§9-1). The inner-step limit at the dry-out transient persists on the fine
  schedule. It enters the envelope, so it is part of every "not separable" label.

## 7. The events (§3.10)

| comparison | within the bracket-based budget | unresolved | not both observed | resolved beyond |
|---|---|---|---|---|
| S_HC | 45 | 12 | 23 | 0 |
| S_QH | 59 | 0 | 21 | 0 |
| R_RC | 57 | 0 | 23 | 0 |
| I_Q, T_Q | 42 | 18 (localization) | 20 | 0 |

No timed difference is resolved beyond its budget. On S_HC every both-observed E1 onset on rows 4–16 is earlier in H: the paired
brackets of t_H − t_C lie within [−0.0038, −0.0036] d on every row. Against W‴, each run's located events are reported in `W4b2u_E.json`.

## 8. The predictions

| | claim | registered | post hoc | evidence |
|---|---|---|---|---|
| P1 | B passes on its first reading | hit | hit | §1 |
| P2 | A reproduces F4 | hit | hit | §1 |
| P3 | gate I passes | **miss** | hit (I2) | §8-4, §8-5 |
| P4 | the five fine arms complete | not scoreable | hit | §2 (V through M2 on Q, Q_T, R_h) |
| P5 | the clocks as predicted, with the step counts | not scoreable | hit | §2 |
| P6 | S_HC exceeds; V_F total at 0.167 d in [+1.5, +6.0] L | not scoreable | hit | +3.84 L |
| P7 | the trend decreasing; OBS median in [0.35, 0.70] | not scoreable | **miss** | the dense population not decreasing (the OBS median 0.501 is inside) |
| P8 | R_RC passes | not scoreable | hit | 0.033 b |
| P9 | the dominance coupling-led | not scoreable | hit | §4 |
| P10 | I_Q's OBS part passes; its dense part exceeds b/3 on rows 0–8 in chunk 74 | not scoreable | hit | §6 |
| P11 | T_Q's largest ≤ 0.05 b | not scoreable | hit | 0.024 b |
| P12 | every fine arm's residual within ±0.05 L; A6 | not scoreable | **miss** | Q_K −59.4 mL |
| P13 | the E1 onsets on rows 4–16 not later in H | not scoreable | hit | §7 |

P6, P7 and P9 share S_HC, and P4 and P12 touch the acceptance, so the hits are not independent. P8 was a low-confidence prediction
from an analogy; it held clearly.

## 9. The package reading and the decision

- **Registered:** gate I fails; no fine arm runs; "incomplete (I)".
- **Post hoc, after §8-5 and §8-7:** "too coarse, no trend". The 80-chunk (K_fo) coupling interval is too coarse at C′ for the storm
  storage, the depths and the outlet exit. The change is coupling-led, not restart-led. It does not decrease uniformly to the quarter
  schedule: at the forcing switches and the rain-off the fine-time storage reverses. The registered next step is **localize first; no
  schedule chosen**.

Qualifiers on the row:
- both corrections were post-failure and reader-only;
- the envelope is descriptive;
- I_Q exceeds b/3 at the dry-out transient;
- the host residual at ×0.001 grows with the number of host runs;
- the restart-only arm exists at the half schedule only;
- the H-against-R_h clock comparison in E and the caffeinate flag in the provenance carry the §8-8 reader defects;
- H32′ stays the provisional inner-step candidate.

This package does **not** show:
- the cause of the coupling-led change (the delivery lag is a candidate);
- a converged schedule, or an extrapolated answer;
- that a better coupling method would remove the change;
- anything about other storms, soils or networks.

**Next (Arik's call):**
1. A Codex review of this landed package (the usual step). It would also take the §8-8 fixes.
2. Then a localization package for the coupling-led change, before any schedule or method is chosen. Its focus would be the pending
   delivery (the capture booked as the next chunk's inflow), at the forcing switches and the rain-off, at C′'s inner steps.

A coupling-method package (for example delivering the capture inside its own chunk) or a targeted finer schedule comes only after
that, in its own registration. No physical construction change follows from this package.

## 10. My errors in this package

1. **Gate I's stream rule (§8-4).** §9-4 exempted the caller's names but not the stream header's creation timestamp. The registered I
   failed on it, and the package needed a post-failure amendment (§8-5).
2. **R_h's meter aggregation (§8-6).** I treated `c_R` as a list per record; it is a float. My U16 fixture had the same wrong shape, so
   the test could not catch it. The registered R_h meter crashed after its replays.
3. **The no-solve terminal step (§8-6).** The registration and the readers did not anticipate a zero-iteration block without a printed
   norm. The fine schedules produce such a step, and stage A's arithmetic had predicted it (9 steps at chunk 294).
4. **Two reader defects in reported quantities (§8-8):** the H-against-R_h clock identity, and the caffeinate detector.
5. **Three test-fixture errors in the build,** corrected after the first run of the code and disclosed in `f8f2070`: the mock's
   `on_limit`, U16's meter fields, a dict literal. Two reader defects were found in the build check and fixed before the code commit
   (§8-3).
