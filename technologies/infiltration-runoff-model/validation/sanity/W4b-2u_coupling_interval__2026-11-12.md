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
  carries the whole change. **[Corrected 2026-11-13, §11.2: H − R_h reproduces nearly all of H − C under this screen; the two differ by
  R_h − C, up to 0.011 b (OBS) and 0.033 b (dense).]**
- **No trend claim.** On the OBS items the change decreases from half to quarter (median ratio 0.501). On the fine-time storage it does
  not decrease in two windows (the forcing switches near chunks 62–70 and the rain-off, chunks 73–74). **[Corrected 2026-11-13, §11.2 item 11: not forcing switches; chunks 62 and 68 are K_fo's interface-loop halvings]** The registered trend rule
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
| the decision row | incomplete (I) | too coarse, no trend (complete; no open audit) **[Corrected 2026-11-13, §11.2: the numerical row stands; the reporting layer was incomplete until the supplement `W4b2u_review.json`, §11.4]** |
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

**[Corrected 2026-11-13, §11.2: several times above are wrong; the archive's times are in §11.2.]**

- The five fine arms ran concurrently, each with its meter after it, under the §9-17 monitor. Swap stood at 5.6 GB at launch (left over
  from earlier work; system memory 44 % free) and did not grow. **[Corrected 2026-11-13, §11.2: the "44 % free" was my `memory_pressure`
  reading at launch; it is not in the archived monitor records.]** No arm went 60 min without a chunk commit.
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
| T_c total, t_b | 328.61 | 329.89 **[corrected 2026-11-13]** | 330.61 | 328.61 | +0.35 | +0.19 | 0.000 |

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
| R_h − C | 0.002 L (75) | 0.002 L (74) | 0.0035 L (45) **[corrected 2026-11-13]** | 0.019 m (75) |
| Q − H | 2.51 L (70) | 2.48 L (73) | 1.98 L (58) | 5.4 m (51) |

  At the start of chunk 74, C holds the whole of chunk 73's capture, 9.89 L, as pending delivery: the capture is booked as the next
  chunk's inflow. R_h holds the same 9.89 L, because it keeps C's exchange cadence. H holds 0.47 L, and Q holds 0.0 L: they have delivered
  the capture inside chunk 73. **[Corrected 2026-11-13, §11.2: H and Q hold these measured amounts after more delivery opportunities under
  the finer cadence; their capture histories differ, so this is not a controlled delivery of the same parcel.]** That is the per-chunk delivery lag that W4b-1e first
  measured. Here it is a candidate mechanism, not a tested cause. The largest domain |Δψ| (73 m at boundary 14) is a steep dry-front
  cell. At H's half boundaries, H's state differs from R_h's piece-0 output by up to 56 m in such cells. R_h has no exchange update
  there.

## 5. The trend (§9-10)

| population | n | trend | median \|Q − H\| / \|H − C\| | not decreasing | reversing |
|---|---|---|---|---|---|
| OBS keys beyond the envelope | 595 | decreasing | 0.501 | under 5 % | 0 |
| dense samples beyond the envelope | 64,553 | not decreasing | 0.452 | 3,824 (5.9 %) | 2,996 |

The package trend is "not decreasing". The dense members that do not decrease cluster in two windows (read after E):
- **Near the forcing switches** **[Corrected 2026-11-13, §11.2 item 11: not forcing switches; chunks 62 and 68 are K_fo's interface-loop halvings]** (the shortened chunks 62 and 68 and the chunks around them, about 0.215–0.243 d): 2,848 samples;
- **The rain-off** (chunks 73 and 74, 0.250–0.275 d): 972 samples;
- 4 samples at chunk 32.

At both, the quarter-schedule difference changes sign against the half-schedule one at many samples. This is what a timing shift of a
sharp transition does to a pointwise comparison. It is a description, not a tested cause. The OBS median of 0.501 matches W4b-2v's
S2 (0.504). **[Corrected 2026-11-13, §11.2: the pooled 0.501 is descriptive only; by observable the medians differ (P, (iii) and X_c
about 0.50; V_F and depth 0.19; (iv) 0.18), so it establishes no uniform order.]**

## 6. The checks on the finest schedule

- **T_Q passes:** ×0.001 → ×0.0001 on Q moves nothing beyond 0.024 b. The tolerance is screened on the fine schedule. The host residual
  falls from −46.6 to −1.7 mL.
- **I_Q exceeds on the dense part only.** K′'s refinement at Q moves the OBS items by at most 0.243 b. The dense part exceeds b/3 on 515
  samples: depth and V_F on rows 0–9 and the depth mean, between 0.258 and 0.267 d, inside chunk 74 (the dry-out), largest 0.549 b
  (depth row 0). **[Corrected 2026-11-13, §11.2: from the complete list, 484 in chunk 74 (0.2582–0.2749 d) and 31 in chunk 75
  (0.2753–0.2778 d); depth rows 0–9 and the mean, V_F rows 0–8. My range came from the stored 300-item preview.]** At C the same refinement gave 0.5715 b there (§9-1). The inner-step limit at the dry-out transient persists on the fine
  schedule. It enters the envelope, so it is part of every "not separable" label.

## 7. The events (§3.10)

| comparison | within the bracket-based budget | unresolved | not both observed | resolved beyond |
|---|---|---|---|---|
| S_HC | 45 | 12 | 23 | 0 |
| S_QH | 59 | 0 | 21 | 0 |
| R_RC | 57 | 0 | 23 | 0 |
| I_Q, T_Q | 42 | 18 (localization) | 20 | 0 |

No timed difference is resolved beyond its budget. On S_HC every both-observed E1 onset on rows 4–16 is earlier in H: the paired
brackets of t_H − t_C lie within [−0.0038, −0.0036] d on every row. **[Corrected 2026-11-13, §11.2: the exact outer interval is
[−0.0038192, −0.0035588] d; every upper end is negative.]** Against W‴, each run's located events are reported in `W4b2u_E.json`.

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
  schedule: at the forcing switches **[Corrected 2026-11-13, §11.2 item 11: not forcing switches; chunks 62 and 68 are K_fo's interface-loop halvings]** and the rain-off the fine-time storage reverses. The registered next step is **localize first; no
  schedule chosen**.

Qualifiers on the row:
- both corrections were post-failure and reader-only;
- the envelope is descriptive;
- I_Q exceeds b/3 at the dry-out transient;
- the host residual at ×0.001 grows with the number of host runs; **[corrected 2026-11-13, §11.2: with refinement and the accepted
  steps — Q and Q_K have the same host runs but different residuals]**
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
   delivery (the capture booked as the next chunk's inflow), at the forcing switches **[Corrected 2026-11-13, §11.2 item 11: not forcing switches; chunks 62 and 68 are K_fo's interface-loop halvings]** and the rain-off, at C′'s inner steps.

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

## 11. Codex's landed review (2026-11-12), integrated

Codex reviewed the package at `c2049c4` (`validation/sanity/W4b-2u_critical_review__2026-11-12.md`, untracked): "Accept with
corrections." The numerical reading stands: too coarse at C′ for the named observables, coupling-led, no trend claim, localize first.
The registered outcome stays "incomplete (I)". The review rejected one claim: "complete; no open audit". Integrated:
- tests `7249945` (U22–U30, 9 failing before the code) and `575e074` (U31);
- code `c204f9b` (fixes) and `962b4fe` (B4, the supplement stage);
- B4 (every suite, because the shared host changed). B4 passed every test but failed its manifest, because I edited the prereg while it
  ran (prereg §8-9). B5 is B4 rerun unchanged from a clean tree (tests `32f94fc`, code `c3a6b82`, §8-9 `ee5926a`);
- the archive-only supplement `W4b2u_review.json` (post hoc). No landed JSON was rewritten.

### 11.1 What the review confirms

- **Every number reproduces:** the six comparisons (OBS maxima 24.90 / 12.81 / 0.011 / 24.91 / 0.243 / 0.022 b; dense 26.62 / 23.69 /
  0.033 / 26.62 / 0.549 / 0.024 b); the envelope counts; the populations; the boundary maxima; the pending delivery (C 9.8918, R_h
  9.8918, H 0.4655, Q 0.0 L); the events; P6 (+3.8419 L); the residuals; both scorings in prose.
- **The amendments were sequenced correctly.** Gate I failed only on the stream header's `created` field: all 624 records agree, and 550
  initial and final pressure files are byte-identical. §8-5 and §8-7 were logged before the affected stages, with tests first and B2/B3
  before the stages they bound.
- **The no-solve terminal step is genuine ParFlow behavior.** The stop-time clip assigns the floating-point remainder as a step, and
  KINSOL accepts the initial guess before its first printed norm. The rule converts exactly the six chunk-294 blocks across all 4,271
  coupled native logs. Chunk 294's terminal max |F| / fnormtol is about 1.8e-12 (Q) and 1.8e-11 (Q_T).
- **R_h's M2 aggregation is numerically correct.** All 3,120 aggregated arrays and 80 scalar sums reconcile. The registered and M2 meter
  arrays agree.
- **The coupling-led label is strong.** All 595 OBS and all 64,553 dense population members satisfy the coupling-dominance inequality.
- **The scratch build check (§8-3) was acceptable conduct.** The binding found no archive substitution.

### 11.2 Wording corrections (dated markers above)

1. §0 and §9: "complete; no open audit" was stronger than the implementation. Several registered outputs were missing until the
   supplement (§11.4).
2. §0: H − R_h "reproduces nearly all of H − C under this screen"; it does not equal it (the difference is R_h − C, at most 0.033 b).
3. §4: the pending amounts are measurements after more delivery opportunities under the finer cadence, not a controlled delivery of the
   same parcel. The delivery lag stays a candidate mechanism until the storage and cumulative books close the pathway.
4. §5: the pooled OBS median 0.501 establishes no order. By observable: P 0.505, (iii) 0.504, X_c 0.505, V_F 0.190, depth 0.191,
   (iv) 0.177, (ii) 0.096.
5. §6: I_Q's 515 dense exceedances are 484 in chunk 74 (0.2582–0.2749 d) and 31 in chunk 75 (0.2753–0.2778 d): depth rows 0–9 and the
   mean, V_F rows 0–8. My range came from E's 300-item preview.
6. §7: P13's exact outer interval is [−0.0038192, −0.0035588] d.
7. §9: the host residual grows with refinement and the accepted steps, not with the host-run count (Q and Q_K have the same runs).
   ×0.0001 at Q does not verify ×0.0001 at Q_K or under a future coupling method.
8. §3 and §4: H's T_c at t_b is 329.89 L; R_h − C's largest requested-source difference is 3.49 mL.
9. §1, the chronology (from the archive):

| stage | archived time (2026-11-12) |
|---|---|
| A | 17:07:41 |
| N | 17:08:01–17:08:07 |
| C_id | 17:08:28–17:27:38 |
| M_Cid | 17:39:50–17:41:11 |
| I | about 17:41:34 (the prereg's §8-4 said 17:33) |
| B2 | 17:55:03–18:03:28 |
| I2 | about 18:03:50 |
| B3 | 18:57:47–19:06:08 |
| M2 (Q, Q_T, R_h) | 19:06–19:14 |

10. §1, conduct: the "44 % free" was my `memory_pressure` reading at launch, not an archived value. The monitor measured inactivity from
    `iterates.jsonl`'s modification time, not from the last chunk commit (no 60-min stall occurred: every arm ended within 37 min).
    The thread settings were recorded as environment variables only. The disk check ran on the coupled launches only. R_h's failed
    registered meter left a header-only JSON; its traceback is in the stage log.
11. **Found at the localization registration (2026-11-13), my error; the review repeated it:** "the forcing switches" at chunks 62 and
    68 is wrong. The rain is constant at 0.5 m/d from 0 to 0.249984 d (C_id's `base_rain`, every row) and 0 after. Chunks 62 and 68
    are 0.001736 d because K_fo's own interface loop halved each one once (W4b-2q prereg, the schedule fact; W4b-2t prereg, the
    halved attempts near the contact transitions). The windows 62–64 and 68–70 are therefore the places where the contact state
    changed on K_fo, not forcing changes. No number changes.

### 11.3 The defects and their fixes (tests first)

| review | defect | fix | effect on the landed reading |
|---|---|---|---|
| §1 | registered outputs missing: the boundary books (storage, saturation, cumulative books, the residual, the half-boundary totals), the relative first-nonzero, the time-local envelope, the ratios by observable and full counts, the dense split identity, the full located events against W‴; the populations built after Q − H | the supplement stage writes each (§11.4); the populations are frozen before Q − H | none: every output agrees with the reading |
| §2 | the binding skipped absent files and did not bind the producer records; the summary copied E's decision; `margin_map` accepted any contributor; `decision_u` treated missing validity as present and could call an unread check a pass | `inventory` records absent files; the producer records and directory digests bound; `reconcile_decision`; `margin_map(required=…)`; missing evidence is missing | none: every contributor was readable |
| §3 | the no-solve rule accepted a block with a failure return or an error line, a nonpositive step or a nonfinite tolerance | refused (U22) | none: no archived block has such evidence |
| §4 | M45's aggregation failed on the nested velocity-face schema, outside the rollback region | `_aggregate_pieces` keeps piece 1's terminal face rates; the aggregation and booking are atomic (U23) | none: velocities were off |
| §5 | R_h's piece contract not in V; the piece meters aggregated by position | the piece identities are a V dependency (270 evaluation pairs pass); aggregation by (chunk, piece) identity (U24) | none: R_h's V holds |
| §6 | the evaluation inventory used the old parser and names; audits ignored it | `evaluations_u` (U25); bad or unread parts open audits | Q, Q_T: 0 bad blocks; R_h: its four booked dump retries listed |
| §8-8 | H against R_h's identity; the caffeinate detector | `_piece_of` (U26); the assertion read from `pmset -g assertions` on behalf of the pid (U27) | H against R_h: 0 of 160 runs differ |
| §9 | the machine-readable scoring mixed the branches | two complete branches in the supplement | the prose scoring stands |

### 11.4 The supplement (`W4b2u_review.json`, post hoc)

The stage ran on 2026-11-13 at 09:44 (AC, under caffeinate, 74 s), bound to B5 (`ee5926a`; B5 passed every suite and the manifest,
08:54–09:43). It reads the archive only and rewrites no landed JSON. Every number below is in `W4b2u_review.json`.

- **Validity and binding.** Every eligibility record reads True: B5, A, I2, N, E and the binding (54 producer records and outputs, 16
  directory digests, nothing missing or changed). The manifest frozen at B5 verifies (279,891 files). No audit is open.
- **The clocks.** All six arms read "as predicted" (2,723 / 3,090 / 3,090 / 3,485 / 6,126 / 3,485 booked steps). No evaluation, booked
  or discarded, has a failed or unread block: C_id 275, H 504, R_h 557, Q 985, Q_K 966, Q_T 984 evaluations (the review's table). H
  against R_h: 0 of 160 booked runs differ. R_h's piece contract: 270 evaluation pairs pass, and piece 1's start file is piece 0's
  output.
- **The comparisons** equal E's (§3–§6) and the review's §10. The complete exceedance lists: S_HC 618 OBS + 69,658 dense, the dense
  ones from parent 31 (0.10998 d) on; S_QH 496 + 57,175; I_Q 0 + 515 (484 in parent 74 at 0.2582–0.2749 d, 31 in parent 75 at
  0.2753–0.2778 d; V_F rows 0–8, depth rows 0–9 and the mean; the largest 0.549 b, above b/3, at depth row 0, 0.26499 d); R_RC and T_Q 0.
- **The envelope**, with all four contributors required (none missing): S_HC 65,148 beyond and 5,128 within; S_QH 52,137 and 5,534.
  In its time-local form: S_HC 70,167 beyond, 109 within, 0 unreadable; S_QH 57,448, 223, 0. The time-local envelope is tighter, so
  almost every exceedance is beyond it. The twins' dense checks: K′ − H32′ exceeds b/3 (0.571 b, depth row 0, 0.26707 d), K″ − K′ passes
  (0.007 b).
- **The populations,** frozen at 09:45:06, before Q − H was read: OBS 595, all decreasing, median ratio 0.501; by observable P 0.505,
  (iii) 0.504, X_c 0.505, V_F 0.190, depth 0.191, (iv) 0.177, (ii) 0.096. Dense 64,553: 60,729 decreasing, 828 not decreasing, 2,996
  reversing (5.92 % not decreasing); median 0.452, largest 13.95. All members satisfy the coupling-dominance inequality; 216 OBS and
  32,600 dense members have opposite signs in the restart and coupling terms. Labels: "coupling-led", "not decreasing".
- **The dense split identity** (R_RC + R_HR = S_HC): 128,040 values, largest error 8.9e-16.
- **The boundary diagnostic** at the 81 coarse boundaries (largest |X − Y|, the boundary where it occurs):

  | quantity | H − C | R_h − C | H − R_h | Q − H | Q − C |
  |---|---|---|---|---|---|
  | water in transit (pending), L | 9.426 (74) | 0.0022 (75) | 9.426 (74) | 2.505 (70) | 9.892 (74) |
  | delivered to the network (cumulative), L | 11.317 (74) | 0.0015 (74) | 11.315 (74) | 5.674 (73) | 16.871 (73) |
  | the sump pond, L **[corrected 2026-11-13, W4b-2l prereg §12-7: `pond_L` sums the sump cells only; I had written "the whole domain's pond"]** | 5.027 (70) | 0.0022 (74) | 5.027 (70) | 2.480 (73) | 7.474 (70) |
  | the outlet (cumulative), L | 7.109 (74) | 0.0003 (55) | 7.108 (74) | 3.553 (73) | 10.425 (73) |
  | the exchange source (cumulative), L | 3.958 (63) | 0.0035 (45) | 3.956 (63) | 1.984 (58) | 5.939 (59) |
  | the host storage without the specific storage, L **[corrected 2026-11-13, W4b-2l prereg §12-7]** | 2.824 (52) | 0.0198 (74) | 2.810 (52) | 1.425 (51) | 4.248 (52) |
  | the runoff (cumulative), L | 0.057 (63) | 0.0005 (73) | 0.056 (63) | 0.028 (62) | 0.085 (62) |
  | the residual (cumulative), L | 0.019 (80) | 0.019 (80) | 0.001 (64) | 0.018 (80) | 0.037 (80) |
  | pressure over the domain, m | 73.35 (14) | 0.098 (15) | 73.35 (14) | 35.47 (14) | 102.37 (14) |

  Spill and return are zero everywhere. The pending and pond differences first reach a relative nonzero at boundary 13, the storage at
  boundary 1. At H's 80 half boundaries against R_h's piece-0 outputs (all read): pressure 56.44 m, saturation 0.025, the sump pond
  4.98 L, the source total 3.956 L, the runoff 0.056 L.
- **The events** against W‴ are written in full (`events_W3`).
- **The two scorings,** each complete on its own branch:
  - registered (the registered I failed): P1, P2 hit; P3 missed; P4–P13 unscored;
  - post hoc (after §8-5 and §8-7): P1–P6 hit; P7 missed (the trend); P8–P11 hit; P12 missed (Q_K's residual); P13 hit.
  The prose scoring of §7 stands.

### 11.5 The reading after the integration

**Unchanged, and now complete:** "too coarse, no trend: localize first; no schedule chosen", post hoc after the post-failure amendments
§8-5 and §8-7 (Arik's calls), and bound to B5 after §8-9. The registered outcome stays "incomplete (I)". "Complete" now has its
registered meaning: every registered output exists, every eligibility record is current, and no audit is open.

The boundary diagnostic shows where the next package must look, but it does not show the pathway:
- H − C's largest differences in the books are the water in transit (9.43 L at boundary 74), the delivered water (11.32 L), the sump pond
  (5.03 L at boundary 70; **[corrected 2026-11-13, W4b-2l prereg §12-7: I had written "the pond"]**) and the outlet (7.11 L).
- R_h − C stays below 0.02 L in every book.
- Q − H's differences are about half of H − C's.

These are maxima of single books at single boundaries. They do not say which book carries the network-storage difference at a given
time. The localization package (W4b-2l, registered 2026-11-13) decomposes it exactly.

### 11.6 What the next package carries (review §14)

The next scientific package is a **localization of the coupling-led change, archive first**, at C′'s physical inner-step ceilings.
- **Windows:** the halved chunks 62 and 68 with their successors (62–64 and 68–70; not forcing switches, §11.2 item 11), the rain-off and dry-out chunks 73–75 (with I_Q's chunk-75 tail), and chunk
  32 reported apart.
- **What it reconciles,** rowwise, at the common boundaries and through those windows: capture; pending delivery; delivered, requested
  and booked source and the actual host removal; host storage, pond and saturation; network storage; the outlet, spill and return books;
  the cumulative residual.
- **The matched half boundaries,** and the event brackets with their censoring states.

It carries:
- the original I failure and both post-failure amendments;
- the corrected eligibility and binding rules;
- I_Q's dense limit at the dry-out;
- T_Q's scope (Q only);
- the residual's growth with refinement;
- the restart arm at the half only;
- the inherited acceptance qualifiers.

A carry floor, another inner refinement or a tolerance change is a separate intervention with its own comparison. Delivering the capture
inside its own chunk is a later candidate only. Its registration must define the time ownership, the conservative booking, the capture
known only after the host solve, the rollback and the convergence behavior. No schedule or method is chosen before the pathway is shown.

### 11.7 My errors that the review found

1. I declared the package "complete; no open audit" while several registered outputs were missing.
2. The binding still skipped absent files and did not bind the producer records; the summary did not reconcile its decision.
3. The no-solve rule did not exclude contradictory failure evidence or nonpositive steps.
4. M45's aggregation did not handle the velocity-face schema and sat outside the rollback region.
5. R_h's piece identities were not part of V; the piece meters were aggregated by position.
6. The evaluation inventory used the old parser and names.
7. The record's I_Q range came from a 300-item preview.
8. Several record times, and the I time in §8-4, were wrong.
9. Wording overreach: "equals", "delivered the capture", a restart-count residual explanation, the pooled median.
10. The tests did not run synthetic fine and piece archives through the complete reader paths, which let several defects through.
11. During the integration itself: I edited the prereg, a file of the source closure, while B4 ran. B4's manifest failed for this
    reason only (prereg §8-9). The cost was one rerun of every suite (B5).
