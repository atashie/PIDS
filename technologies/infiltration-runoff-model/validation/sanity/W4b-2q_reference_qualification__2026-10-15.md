# W4b-2q: the reference qualification (2026-10-15)

**What was registered.**
- **Prereg:** `docs/plans/2026-10-15-W4b-2q-reference-qualification-prereg.md`, committed `2b6b439` before any build or run.
- **§10 deviation 1** (the definitions the build found open) was logged before B's reading and committed with the build,
  `bdbef42`.
- **§10 deviations 2 and 3** were logged after B's reading and before any registered native stage, `4d62e19`:
  - 2: the represented reader's guard for a run short of t_b;
  - 3: the first native step's rule, caught by the smoke test.

**Approval.** Arik, 2026-10-15: "Proceed with the planned work", on the registration's report.

**Review.** Codex's review (2026-10-15) is integrated in §10, with an archive-only supplement (`W4b2q_review.json`).
Corrections are marked in place ("Review 2026-10-15"), and the original wording is kept. No gate, reading or prediction
changed.

**The archive:** `~/parflow-runs/w4b2q/`.
- **Stage JSONs:** `W4b2q_{B,R,H,C1,C2,M,E,gates}.json`.
- **Meters:** `H{1,2,3}_meter.npz`, `M_C{1,2}_meter.npz`.
- **Run directories:** `R4/`, `H{1,2,3}/c<k>/`, `C1/`, `C2/`, `M_C{1,2}/c<k>/`.
- **Logs:** `stage_{B,R,H,C1,C2,M,E,summary}.log`, `B_{U,network,cases}_junit.xml`.
- **The disclosed smoke test:** `smoke_h1.py`, `smoke_h1.log` and `smoke_h1_2.log`.
- **Read only:** `~/parflow-runs/w4b2c/K_fo/` (and `W4b2c_K_fo.json`), `~/parflow-runs/w4b2r/` (R1–R3) and
  `~/parflow-runs/w4b2a/W4b2a_A.json`.

Every number below is read from these files. Units: L unless stated (1 L = 1e-3 m³); times in d; depths in mm.
- τ is §4.1's comparison tolerance, taken from R4's value.
- "×1" and "×0.01" are the represented host tolerance factors.

**Label.** W4b-2q. FO only, [0, t_b].
- W4b-2r's "disagrees" stands.
- W4b-2 does not pass, and W5-i is not readable. Both stand.
- **No remedy is chosen here.**

## 0. The result

**Q1, the resolved reference.**
- **R4 qualifies on every contract observable at every endpoint** (1,879 items "qualified"; 1 has no event on either run).
  - R4 is R3's tolerance (1e-8) with the step halved.
  - Its step error |R4 − R3| is at most 0.198 τ, at depth row 18 at 0.167 d.
  - Its fill closure is at most 0.082 τ.
- The resolved reference for the construction package is R4.
  - *Review 2026-10-15:* this is qualification under the registered first-order assumption, on this grid and window. It is
    not demonstrated spatial or full numerical convergence (§10).

**Q2, the represented host.**
- **The −16.07 L domain residual is the host's nonlinear tolerance.**
  - Replayed at fixed forcing with ResidualTol × 0.01 (H2), the same 80 chunks carry −0.081 L to t_a, 200× less.
  - Halving the host step as well (H3) gives −0.111 L.
  - The residual sits in the wetting soil: layers 42–46 hold 2.2–3.3 L each, across every column.
  - It does not sit in the fill system. R's closure c_R is 0.064 L at t_a.
- **The forced schedule changes nothing.** C1 (K on K_fo's chunk lengths, `on_limit` "flag") is bit-identical to K_fo on
  all 80 chunks.
  - *Review 2026-10-15:* narrowed. C1 replays K_fo's accepted schedule, the halved chunks included. Direct replay is
    bit-identical, and the discarded larger attempts leave no detectable extra history. The effect of halving is untested
    (§10.4).
- **The represented side is "qualified at ×1" on 1,827 items and "qualified at ×0.01 only" on 52.** None is "not
  qualified". The 52 are of two kinds:
  - the free water and depth at 0.167 d (all 19 rows, the total, the mean, and A on rows 17–18): |C2 − C1| is up to 1.05 τ;
  - the downstream exit (class (iv), the network's outlet Q) from 0.208 d on: |C2 − C1| is 2.0–3.0 L, against τ/3 of
    0.67–2.15 L.
  - *Review 2026-10-15:* "×0.01 only" does not qualify ×0.01. On these items ×1 fails the sensitivity screen, and ×0.01 is
    the candidate, not yet qualified (§10.2). The 1,827 include 22 depletions right-censored on every represented run,
    which were read as agreement (§10.3).
- **C2 flagged three chunks** (64, 66, 71, late in the storm). At ×0.01 the interface loop reached its 8-iteration limit
  there; at ×1 it converged in 4.
  - *Review 2026-10-15:* in all three, the limiting segment's iterates switch across the contact's wet-fraction override
    (U = 0 → wet = 1), a 1/7 jump of the contact perimeter. K_fo's two halvings at ×1 show the same (§10.1).

**Q3, the represented fill system's intake, now metered.** The identity closes to 2e-17 m³ on K_fo, C1 and C2 at every
endpoint. At t_a, W4b-2a's T_rep = 330.27 L is:

| term | L |
|---|---|
| (i) the land surface: the rain on the top cells | 118.74 |
| (i) the run-on from the side columns over the x-edges | 215.10 |
| (ii) the top cells' layer-47 host faces (net outward) | −3.19 |
| (iii) the liners | +0.02 |
| (iv) the 18 \| 19 host faces | −0.46 |
| c_R | +0.06 |
| the network books' residual; capture + sink | 0.00; ≤ 7e-18 m³ |

The represented fill system takes its whole intake over the land surface. Its subsurface host faces carry 3.3 L out and
0.06 L in.

**The common partition, both sides (§3.4; K_fo against R4 at t_a).**

| class | represented in | represented out | resolved in | resolved out |
|---|---|---|---|---|
| (i) land surface (net) | 333.84 | — | 239.96 | — |
| (ii) layer-47 sides | 0.06 | 5.97 | 66.83 | 0.04 |
| (iii) band sides and bottom | 0.02 | 136.76 | 15.13 | 168.53 |
| (iv) downstream end (outflow) | 0 | 96.72 | 0 | 56.00 |
| T_c / X_c | 333.93 | 239.45 | 321.92 | 224.57 |

- **The totals agree within τ:** T_c is +3.7 % and X_c +6.6 % against τ = 10 %.
  - *Review 2026-10-15:* the agreement is a cancellation. T_c's +12.00 L is +93.88 L over the land surface and −81.88 L
    through the subsurface. X_c's +14.88 L is +40.73 (downstream), −31.78 (band and bottom) and +5.93 L (layer-47 sides)
    (§10.5).
- **The paths do not.**
  - **The resolved fill takes 82 L in through its subsurface sides and bottom.** That is 66.8 L through the layer-47 faces
    and 15.1 L through the band and bottom. The represented takes 0.09 L that way.
  - **The represented takes 94 L more over the surface:** its run-on is 215 L; the resolved strip's is 121 L.
  - **The represented sends 41 L more out of the downstream end** (its outlet Q, 96.7 against the resolved face's 56.0).
  - **It sends 32 L less out through the band and bottom.**
- **The baseline reading (§4.3).** It covers every comparable observable qualified on both sides: 1,697 items, 398 within τ
  and 1,299 outside.
  - From 0.167 d, classes (i), (ii), (iii) and (iv)'s outflow are outside τ at every endpoint.
  - So are all 19 rows' E1 and E2 onsets: the represented onsets are about 0.04 d earlier (first E1 onset 0.1146 against
    0.1573 d; τ 0.019 d).
  - *Review 2026-10-15:* the reading omits 22 depletions that R4 observes and every represented run has right-censored.
    16 of them have delay lower bounds beyond τ. E1 row 18 is jointly censored (§10.3).

**Predictions: 14 hit, 2 registered misses.**
- P11 misses: C2 flagged 3 chunks, against the predicted ≤ 2.
- P13 misses: ΣV at 0.167 d is "qualified at ×0.01 only".

## 1. Gates

**B** passed as registered on its first reading (`W4b2q_B.json`, 2,350 s).
- U: 24 / 24.
- Network: 588 passed, plus the 2 registered xfails.
- Cases: 207.
- **Disclosure: B passed with a wrong rule, which both the code and its test reference encoded (§10, deviation 3).**
  - *Review 2026-10-15:* B's pass is historical: it verified the build with the wrong rule. The corrected build was
    verified by the smoke test on real logs (chunks 0, 20 and 62), the tests' development re-run and H-I1's exact step
    rebuild on 80 / 80. B was not re-read. (Here "§10, deviation 3" is the prereg's §10; this record's §10 is the review.)

**R-I1 passes** (R4, 229 s). Both phases are complete, every endpoint is a frame, and all 1,441 frames after t = 0 carry
velocities. The run's tag is `…_sd0.249984_rd0.124998_tol1e-8_fm18_h3_g48x20x48`.

**H-I1 passes on 80 / 80, bit for bit.**
- max |Δp| = 0, and every chunk's step table equals the archived log's.
- The per-step `overlandsum` and `evaptranssum` sum to the archived dumps.
- Every chunk's native steps are rebuilt exactly from the keys (deviations 1 (e) and 3).
- The rebuilt dt matches ParFlow's `evaptranssum` to ≤ 3.3e-16 relative.
- No solve failed in any arm.

**H-I2 passes on 80 / 80.**
- Each storage, Ss, pond, source and rain term matches the ledger row to ≤ 1.5e-15 m³.
- The cell closures sum to −resid_ss to ≤ 1.5e-15 m³.
- The metered subsurface boundary outflow is 0 at every step. The y-upper SeepageFace is inert (deviation 1 (f)).

**M-I1 and M-I2 pass on C1 and C2.** Both are bit-identical, and their closures match to ≤ 1.6e-15 m³.

**C-I1 holds exactly on chunks 0–61** (max |Δ| = 0 for V, the exchange and the host pressure). C1 then equals K_fo on all 80
chunks, chunks 62 and 68 included. Run at their halved length from the start, those two chunks reproduce K_fo's accepted
halved attempts exactly.

**The metered identities (E).**
- T_rep (W4b-2a's reader) against the metered sum closes to ≤ 2.4e-17 m³, on all three represented runs at every endpoint.
- ΔP = T_c − X_c + c_R + the books' residual + (capture + sink) closes to ≤ 2.6e-16 m³.
- The resolved partition closes each row against W4b-2a's fill closure to ≤ 7e-17 m³, on R1–R4 under both rules.
- The capture equals the sink ParFlow applied in R, to 7e-18 m³.
- The overflow O is 0, and no contact component is negative.

## 2. R: the resolved reference (Q1)

**R4 against R3**, from `W4b2q_R.json` and W4b-2a's R3:

| at | ΣW | ΣF | mean depth (mm) | A | T_c | X_c |
|---|---|---|---|---|---|---|
| 0.167 d, R3 / R4 | 54.73 / 54.91 | 5.28 / 5.49 | 14.43 / 15.01 | 30.40 / 30.41 | 123.20 / 123.40 | 68.49 / 68.58 |
| t_a, R3 / R4 | 97.45 / 97.49 | 62.53 / 62.58 | 170.96 / 171.09 | 86.61 / 86.61 | 321.59 / 321.92 | 224.24 / 224.57 |
| t_b, R3 / R4 | 36.08 / 36.09 | 0.02 / 0.02 | 0.05 / 0.06 | 139.48 / 139.51 | 327.77 / 328.23 | 291.74 / 292.26 |

- **The largest step error is 0.198 τ:** depth on row 18 at 0.167 d, where the free water is first forming. Everything else is
  smaller.
- **The fill closure is at most 0.082 τ.** In total it is 0.13 L at t_a and 0.12 L at t_b.
- **The E1 onsets differ by at most one R3 frame** (0.000694 d) on every row. The first E1 onset is 0.15763 (R3) against
  0.15728 d (R4).
- **R4's domain residual is −4.08 L at t_a**, against R3's −1.72 L. Halving the step doubles the number of solves, each with
  its residual. It is not a fill-system quantity: R4's fill closure is 0.13 L.
- **The step error is small, so R3 itself was adequate.** Under first order, R3's own error is about 2·e_res ≤ 0.4 τ. R4 is
  the reference going forward.

## 3. H: the represented host at fixed forcing (Q2)

| arm | Σ resid_ss to t_a | to t_b | c_R to t_a | native steps | Newton iterations |
|---|---|---|---|---|---|
| H1 (×1, as archived) | −16.075 | −16.334 | 0.064 | 366 | 538 |
| H2 (×0.01) | −0.081 | −0.081 | 0.0002 | 366 | 1,059 |
| H3 (×0.01, step halved) | −0.111 | −0.114 | 0.0008 | 511 | 1,290 |

- **H1 reproduces the archived ledger's residual at every endpoint, to the digit.** It is the archived trajectory.
- **The tighter tolerance removes the residual.** It needs twice the Newton iterations, on the same 366 steps.
- **Where H1's residual is** (Σ c over cells to t_a = +16.08 L; c's sign is storage gained beyond the metered flows):
  - R: 0.06 L;
  - the band soil beside the trench: 2.25 L;
  - the rest of the top five layers: 10.23 L;
  - deeper: 3.52 L.
- By layer it is 0.99 (layer 47), then 2.37, 3.32, 2.97, 2.90 and 2.25 (layers 46–42), and 1.27 L below. By column it is
  1.27–1.91 L, and 0.39 L in the trench column. That is the wetting front everywhere, as P8 expected, not the fill system.
- **End-state differences, per chunk, summed in magnitude to t_b:**
  - H2 − H1: R 0.19 L (storage 0.13, pond 0.06); domain storage 16.28 L.
  - H3 − H2: R 0.46 L (storage 0.03, pond 0.43); domain storage 0.55 L.
- **The host step at fixed forcing is not a leading error for R.** The pond is its largest part.
  - *Review 2026-10-15:* at fixed forcing only. Each replay restarts from the archived state, so H3 − H2 accumulates no
    feedback, and it covers storage and pond, not every transfer. It does not substitute for coupling-step convergence,
    which is untested (§10.4).

## 4. C: coupled on a common prescribed schedule (Q2)

**C1** ran in 660 s: 80 chunks, none flagged, no halving.
- It is bit-identical to K_fo throughout, so |C1 − K_fo| = 0 for every observable.
- **K_fo's adaptive halvings had no effect on its trajectory.**
  - *Review 2026-10-15:* withdrawn. C1 ran K_fo's accepted, already-halved chunk lengths, so its identity shows replay
    invariance, not that halving had no effect (§10.4).

**C2** ran in 691 s and reached t_b; no stop rule fired.
- **It flagged chunks 64, 66 and 71** (t = 0.2205, 0.2274, 0.2430 d).
  - Its interface loop ended at its 8-iteration limit there, with scaled residuals 1.31, 3.18 and 1.81.
  - C1 converged at the same chunks in 4 iterations, with residuals 0.18, 0.05 and 0.14.
  - So at ×0.01 the interface loop's convergence degrades late in the storm.
    - *Review 2026-10-15:* more specifically, the limiting segment's iterates switch across the wet-fraction override
      (§10.1).
- **Its host residual is −0.078 L to t_a.**
- **Its Newton iterations are 3,734**, against C1's 1,837.

**C2 against C1 (the tolerance's accumulated effect, with feedback):**

| at | ΣP | ΣV | mean depth (mm) | A | T_c | the downstream exit Q |
|---|---|---|---|---|---|---|
| 0.167 d, C1 / C2 | 62.99 / 61.26 | 29.37 / 27.91 | 97.62 / 92.76 | 52.38 / 51.63 | 118.75 / 116.40 | 0.31 / 0.31 |
| 0.208 d, C1 / C2 | — | — | — | — | — | 30.37 / 28.33 |
| t_a, C1 / C2 | 94.54 / 94.34 | 54.18 / 54.06 | 180.11 / 179.71 | 139.47 / 138.01 | 333.93 / 329.49 | 96.72 / 93.83 |

- **At ×0.01 the network fills a little later** (ΣV −1.46 L at 0.167 d) and delivers less to its outlet (−2.9 L at t_a).
- **The exit difference is not caused by the flags.** It already exceeds τ/3 at 0.208 d (2.04 L), before the first flagged
  chunk.
  - *Review 2026-10-15:* narrowed to "not wholly caused". It does not show that the later outflow or recession is
    unaffected by the flags (§10.2).

## 5. The qualification categories (§4.2)

| side | qualified | ×1 | ×0.01 only | not qualified | not comparable | no event |
|---|---|---|---|---|---|---|
| resolved (R4) | 1,879 | — | — | 0 | — | 1 |
| represented | — | 1,827 | 52 | 0 | — | 1 |

- **A carries its error test only.** Its comparison is "not comparable" (deviation 1 (c)); it is ×1 everywhere except rows
  17–18 at 0.167 d.
- **The represented ×1 closure (K_fo's c_R from H1) is at most 0.055 τ.**
- **The schedule term is 0 everywhere.**
- **One case the outcome rule does not cover never occurred:** K_fo's closure alone above τ/3.

**For the construction package:**
- **At ×1** (the registered host tolerance), every observable qualifies except two:
  - the free water and depth at 0.167 d;
  - the downstream exit from 0.208 d.
- **At ×0.01** those qualify too, but C2 flags late-storm chunks and costs twice the host iterations.
  - *Review 2026-10-15:* "qualify too" is withdrawn. At ×0.01 they are candidates, not qualified (§10.2). "Twice the host
    iterations" is the Newton count; the wall time is +4.6 % (691 against 660 s).

## 6. The metered decomposition and the common partition

**K_fo's T_rep, by class** (metered; the identity closes to 2e-17 m³):

| at | T_rep | (i) | of which rain | run-on | (ii) host | (iii) liners | (iv) host | c_R |
|---|---|---|---|---|---|---|---|---|
| 0.083 d | 36.61 | 39.58 | 39.58 | 0.00 | −2.91 | 0.00 | −0.16 | 0.09 |
| 0.125 d | 56.45 | 59.72 | 59.37 | 0.34 | −3.12 | 0.00 | −0.23 | 0.08 |
| t_a | 330.27 | 333.84 | 118.74 | 215.10 | −3.19 | 0.02 | −0.46 | 0.06 |
| t_b | 329.38 | 334.04 | 118.74 | 215.30 | −4.22 | 0.04 | −0.55 | 0.06 |

- **Every surface transfer into the top cells is the x-edge run-on.** The surface y-edges, the 18 | 19 edge and the domain
  edge carry 0. So deviation 1 (a)'s definition changes no represented number.
- **The infiltration through the top face is 323.81 L at t_a.** The top cells hold 10.03 L of pond then, which W4b-2a's P
  includes. The resolved strip's pond is 0.
- **Early in the storm the dry side soil draws the top cells:** (ii)'s host faces are −2.9 and −3.1 L at 0.083 and 0.125 d
  (P15).
- **The contact's layer-47 share is 2.71 L out at t_a.** It is allocated by area and labelled as such (§3.3).
  - *Review 2026-10-15:* the share is only ever 0 or 1/7. All 2.71 L is booked where the override sets wet = 1 (§10.1).

**The common partition at t_b (K_fo / R4):**
- (i): 334.04 / 240.07;
- (ii): in 0.06 / 69.33, out 7.35 / 0.04;
- (iii): in 0.04 / 18.83, out 188.30 / 227.63;
- (iv): out 111.70 / 64.59;
- T_c: 334.15 / 328.23; X_c: 307.35 / 292.26.

**The baseline reading at the totals (K_fo against R4; C2 where only ×0.01 qualifies):**

| observable | within τ at | outside τ at |
|---|---|---|
| T_c | 7 of 8 endpoints | 0.125 d |
| X_c | 6 of 8 | 0.083, 0.167 d |
| ΣP | 0.208 d and t_a | the other 6 |
| mean depth | 0.083, 0.125 d, t_a | the other 5 |
| ΣV | 0.083, 0.125, 0.208 d | the other 5 |
| (i), (ii), (iii) in and out, (iv) out | 0.083–0.125 d at most | every endpoint from 0.167 d |

Per row, (ii)'s gross out and net are outside τ on all 152 row-endpoints.

## 7. Predictions (§6, scored in `W4b2q_gates.json`)

| P | registered | read | |
|---|---|---|---|
| P1 | B passes on its first reading | passed | hit |
| P2 | R4 completes, R-I1 passes | both | hit |
| P3 | R4 qualifies on ΣW, ΣF, mean depth, A from 0.167 d | all "qualified" | hit |
| P4 | E1 onsets within 2 R3 frames on ≥ 17 rows | ≤ 1 frame on 19 | hit |
| P5 | H-I1 bit for bit on 80 | max \|Δp\| = 0 on 80 | hit |
| P6 | H-I2 on 80 | 80 | hit |
| P7 | H2's \|Σ resid_ss\| to t_a ≤ 3.2 L | 0.081 L | hit |
| P8 | H1's \|c_R\| at t_a ≤ 4 L | 0.064 L | hit |
| P9 | H3 − H2 in R ≤ 0.5 L | 0.46 L | hit |
| P10 | C1 = K_fo bit for bit on 0–61 | exact (and on all 80) | hit |
| P11 | C2 reaches t_b with ≤ 2 flagged chunks | 3 flagged (64, 66, 71) | **miss** |
| P12 | C2's domain residual at t_a ≥ −3.2 L | −0.078 L | hit |
| P13 | ΣP, ΣV, A "qualified at ×1" from 0.167 d | ΣV at 0.167 d is "×0.01 only" | **miss** |
| P14 | run-on ≥ 75 % of L_rep at t_a | 215.10 against 158.65 | hit |
| P15 | (ii)'s host faces net outward at 0.083, 0.125 d | −2.91, −3.12 | hit |
| P16 | costs (R ≤ 10, H ≤ 15, C1 ≤ 30, C2 ≤ 90, M + E ≤ 20 min) | 3.8, 1.2, 11.0, 11.5, 0.5 min | hit |

## 8. What it establishes, and the decisions it feeds (each Arik's call; §7)

**Established:**
- **Both sides' numerics are small against τ.**
  - R4 is the resolved reference.
  - The represented host's residual is its nonlinear tolerance and sits outside the fill system.
  - The coupled schedule's adaptive halving has no effect on the trajectory.
    - *Review 2026-10-15:* withdrawn. Direct replay of the accepted schedule is bit-identical; the effect of halving is
      untested (§10.4).
  - *Review 2026-10-15:* not on every represented observable. The 52 "×0.01 only" items are candidates, not qualified;
    23 depletions have no finite represented time; and C2's three flagged chunks are an unresolved error source
    (§10.1–§10.3).
- **The represented intake is now metered on faces, not inferred.** It is entirely land surface: rain plus run-on from the
  side columns.
- **The two constructions agree on the total intake and exit, but not on the paths.**
  - The resolved fill draws 82 L through its subsurface sides and bottom (67 L at layer 47). The represented draws 0.09 L
    that way, and instead takes 94 L more as surface run-on.
  - The represented sends 41 L more out of its downstream end, and 32 L less through the band and bottom.
  - Its onsets are about 0.04 d earlier.
- **Not established:** why the paths differ. These are measured transfers, not a mechanism.

**For the decisions (§7):**
- **The resolved side:** compare against R4 on every observable. None is excluded.
- **The represented side:** "qualified at ×1" except the early free water and depth (0.167 d) and the downstream exit
  (from 0.208 d). Three options are Arik's call:
  - run the construction package at ×0.01, accepting C2's late-storm flags and twice the host iterations;
  - run at ×1 with those observables excluded from the gated set;
  - qualify the exit separately.
  - *Review 2026-10-15:* replaced by §10.7. The review prefers ×0.01 as the candidate baseline, to be qualified
    prospectively after the transition diagnostic. Excluding the early storage and the exit at ×1 would drop measures of
    the very mechanisms in question.
- **The metered partition** specifies what the construction package must match: the layer-47 side intake (resolved 67 L,
  represented 0), and the run-on and exit paths. Contact, storage, capture and outlet are not tuned together to recover an
  aggregate.
  - *Review 2026-10-15:* narrowed. The partition is a diagnostic of functional classes. The resolved 66.8 L is a benchmark
    for this forcing, grid and set of materials, not a conductance target. The represented layer-47 share is an allocation
    tied to the override (§10.5, §10.1).

**Not done (§9):**
- grid refinement;
- refining the coupled schedule;
- tolerances below 1e-8;
- RC; the rewetting; any construction change.

## 9. Conduct and my errors

**The smoke test (disclosed in §10 of the prereg).** After B and before the registered H stage, H1's replay, meter and
gates ran on K_fo chunks 0 and 20 in the scratchpad. It was re-run on chunks 0, 20 and 62 after deviation 3.
- It found the first-step error (deviation 3). Nothing from it enters a stage JSON.
- Its logs are in the archive.

**My errors:**
1. **The first native step.** I read `solver_richards.c` as taking InitialStep as the first step. It sets dt = InitialStep
   before the loop and grows it at the first selection.
   - My test reference encoded the same misreading, so B passed with a wrong rule.
   - The smoke test caught it on real logs (deviation 3). The effect had been 1e-16 relative, through the fallback to the
     log's printed value.
2. **Two literals in the new tests.** U7's F1 counts and U10's endpoints were decimal, where the host clock's values are
   `ph.rnd` outputs. They were corrected at the build, before B's reading (deviation 1 (j)).
3. **A crash path in the represented reader** for a run short of t_b. It was found in a review after B and guarded before any
   native stage (deviation 2). It did not occur: C2 reached t_b.
4. **The §4.2 outcome rule has a gap:** K_fo's closure alone above τ/3 falls to "not qualified". It did not arise; the
   largest closure is 0.055 τ.
5. **P13 named A, which §4.1's τ table does not list.** The test it needs was supplied by deviation 1 (c).

## 10. Codex review integration (2026-10-15)

**The review.** `validation/sanity/W4b-2q_critical_review__2026-10-15.md`, written at `09b6357`. Like every review file, it
is untracked.
- **What it checked independently:**
  - it reran `test_w4b2q.py`, `test_w4b2a.py` and `test_w4b2r.py` (90 passed);
  - it recomputed the represented metered intake and the common intake and exit at every endpoint from the saved meters and
    books for K_fo, C1 and C2 (maximum difference from the archive 0);
  - it re-read native PFB fields through `chunk_meter()` for H1 chunks 20 and 79 and M_C2 chunk 66 (exact);
  - the R4 ratios, the 52 "×0.01 only" items, the 22 censored depletions and the three flagged iterate histories.

  No native run, archive write, implementation change or commit.
- **Its assessment:**
  - Accept the metering work, and use R4 as the working resolved reference. The path differences survive its checks.
  - Do not yet describe the represented side as numerically qualified on every observable, or accept C2's three flags as an
    unexplained cost of the tighter tolerance.
  - A new lead: all three flagged chunks chatter across the contact's `U <= 0 → wet = 1` rule.
  - The baseline silently omits 22 censored depletions, 16 of them already beyond τ.
  - Keep the registered readings; correct their interpretation in a separate supplement. The ladder and W5 stay on hold.

**How it was integrated.**
- **A read-only review stage.** `w4b2q.py --stage review` wrote `~/parflow-runs/w4b2q/W4b2q_review.json` and
  `stage_review.log` in 0.3 s.
  - It reads `W4b2q_{B,R,H,C1,C2,M,E,gates}.json`, W4b-2a's `W4b2a_A.json`, the iterate archives of K_fo, C1 and C2, and
    K_fo's books.
  - No native solver ran, and no stage JSON was rewritten.
- **New pure readers, tests first:**
  - `event_state`, `censored_reading`, `event_state_table` (§10.3);
  - `rep_status` with `REP_CANDIDATE` (§10.2);
  - `wet_branch`, `attempt_series`, `branch_transitions`, `stalled_attempts` (§10.1);
  - `path_differences` (§10.5).

  The registered `rep_outcome`, `event_error` and `baseline_reading` are unchanged.
- **Tests:** `test_w4b2q.py` went from 24 to 32. The 8 new tests were written before the code, and all 8 failed before it.
  - One literal of mine was not exact in binary floating point: a bound meant to equal τ, built as t_b − 0.03. I replaced it
    with dyadic values before writing the code.
  - One test expected the event table to carry the registered baseline reading itself. I made the table derive it from the
    registered `baseline_reading`, rather than change the test. The stage checks that this equals the archived baseline.
  - Targeted run: `test_w4b2q.py` + `test_w4b2a.py` + `test_w4b2r.py`, **98 passed**.
  - The network and cases suites were not rerun. The change adds functions and a stage to `w4b2q.py` and changes no shared
    code.
- **Nothing registered changed** (`W4b2q_review.json`, `registered`):
  - The categories recount from E's items to the archived ones.
  - `baseline_reading` on E's items equals the archived baseline: 398 within τ, 1,299 outside.
  - The predictions re-scored from the stage JSONs equal `W4b2q_gates.json`: 14 hit; P11 and P13 miss.

**Disposition.** Every value the review cites reproduces in `W4b2q_review.json`. Its PFB re-reads and its recomputation
from the meters were not repeated; H-I1, H-I2, M-I1, M-I2 and E's identities cover them. No finding is rejected.

| review | finding | reproduced | disposition |
|---|---|---|---|
| §1 | C2's three flagged attempts chatter across `contacts()`' override `U <= 0 → wet = 1`: a 1/7 jump of the contact perimeter. The allocated layer-47 share jumps 0 → 1/7 with it | yes: all three transitions to the digit. Post hoc: K_fo's two halvings at ×1 follow the same chatter | accepted. A candidate cause, not proven. The next diagnostic (§10.1, §10.7) |
| §2 | "×0.01 only" does not establish accuracy at ×0.01. The 52 are 40 + 2 + 10. C2's flags are a separate error source. Prefer ×0.01 as the candidate baseline | yes: `rep_outcome(100, 0, 0, 0, 0.003)` reads "×0.01 only"; the composition; walls 691 / 660 s | accepted. A prospective status beside the registered outcome (§10.2) |
| §3 | 22 right-censored depletions omitted from the baseline; 16 lower bounds beyond τ; E1 row 18 jointly censored | yes: 22, 16, smallest excess 0.0025694 d; E2 row 18 0.0428813 against τ 0.0290447 d | accepted. The event-state table (§10.3) |
| §4 | C1 tests replay invariance, not the effect of halving | yes: C1's schedule is K_fo's accepted one, chunks 62 and 68 at 0.001736 d | accepted. Wording withdrawn (§10.4) |
| §5 | The partition is a diagnostic. The total agreement is a cancellation. The resolved 66.83 L is a benchmark, not a conductance target. Separate metered from allocated | yes: +93.88 − 81.88 = +12.00 L; +40.73 − 31.78 + 5.93 = +14.88 L | accepted (§10.5) |
| sequence | Supplement; a bounded transition diagnostic; the limited numerical gap; then one construction hypothesis | — | accepted. Replaces §8's options (§10.7) |

### 10.1 The C2 flags and the contact's wet-fraction override (review §1)

**The rule** (`network/pids_network/sidecar/coupler.py`, `Coupler.contacts()`, lines 845–861; W4b-1c prereg §7 deviation 6).
- The wet fraction is first computed from the free surface plus the fill's fringe:
  wet = min((2·min(d − h_ae,f, D) + w)/(2D + w), 1), with D = 0.3125 m and w = 0.25 m.
- Then wet is set to 1 whenever the band (layers 43–46) has no dry thickness (U = 0). The band's top is 4 DZ = 0.25 m above
  the bed, below layer 47.
- Just below that threshold the wet fraction approaches (2 × 0.25 + 0.25)/(2 × 0.3125 + 0.25) = 6/7. Above it the override
  makes it 1. The jump is 1/7 of the full perimeter, +16.7 % on the lower branch.
- **No retained wet fraction lies in (6/7, 1)**, on K_fo (2,014 retained chunk-segment pairs), C1 or C2 (1,520 each).
- **So the allocated layer-47 share (`wet_share_L47`) is 0 or 1/7 only.** On K_fo it is 1/7 on 234 retained pairs.
- **All of §6's 2.71 L allocated to the layer-47 sides at t_a is booked on override pairs** (100 %; 3.06 L from 0.292 d).
  It is an area allocation under the override, never transport metered through layer 47.

**The three flagged attempts** (C2, attempt 0; `W4b2q_review.json`, `s1.C2`):

| chunk; row | limiting | switches from it 2 | last switch | ΔV_mid | wet | ΔE | final limiting residual (scaled) |
|---|---|---|---|---:|---|---:|---:|
| 64; 9 | far:9:0 | 3 | 5 → 6 | +0.3701 mL | 0.857128 → 1 | +9.218 L/d | +0.2618 mm (1.31) |
| 66; 14 | far:14:0 | 4 | 6 → 7 | +0.0900 mL | 0.857140 → 1 | +9.008 L/d | +0.6357 mm (3.18) |
| 71; 8 | far:8:0 | 4 | 5 → 6 | +0.2026 mL | 0.857129 → 1 | +8.505 L/d | +0.3617 mm (1.81) |

- Index 0 of the limiting component is band layer 43.
- The iterates close in on one volume from both sides, about 2,866.4 mL, where the fringe reaches the band's top.
- **At every switch the dry contact flips between seepage and noflow.** From it 2 on, E jumps by 8.5–9.4 L/d at each switch.
  Across the last switch E's ratio is 1.167, the area ratio 7/6, because the lumped law has one flux density over its wet
  area.
- The availability correction never acted on these segments in these attempts.
- These are discarded and retained iterates, not the chunk series.

**The same transition at ×1** (post hoc; not in the review).
- **K_fo's two halvings (chunks 62 and 68, W4b-2c) follow the same pattern.**
  - Each full-length attempt ended at the 8-iteration limit with its limiting segment (13; 15) switching across U = 0, four
    and three times from it 2. Their final scaled residuals were 2.95 and 3.62, and each switch moved E by 8.8–9.6 L/d.
  - At half length both converged in 4 iterates (0.063; 0.036).
- **C1 met its tolerance at chunks 64, 66 and 71 in 4 iterates,** although segments switched branch there (7, 2 and 6 switches
  over all segments). Its limiting segment did not straddle the threshold at the end.
- **Branch switches occur in all three runs on the late-storm chunks 62–74,** as the network fills to the band's top:
  - K_fo: 10 chunks to t_b, plus 7 beyond;
  - C1: 10 chunks;
  - C2: 11 chunks.
- **So all five unconverged attempts sit at this threshold:** K_fo's two halved chunks at ×1, which C1 replays at their accepted
  lengths, and C2's three flags at ×0.01. That strengthens the review's lead. It does not show that removing the
  discontinuity makes every attempt converge, nor that it explains the path mismatch.
- **The rate jumps integrate to about 0.030–0.032 L per affected segment over one chunk.** They are branch differences, not
  bounds on accumulated error.

**What this integration does not do.** It does not change the override. The override exists to stop a dry sub-model with no
dry host band from shedding its stored water into the fill (W4b-1c). Any correction must:
- separate the physical contact area from the dry model's activation;
- assign the upper-layer area explicitly;
- preserve the water accounting of deactivated or reassigned state, with no spurious release of dry-model storage.

### 10.2 "Qualified at ×0.01 only" names a candidate, not a qualification (review §2)

- **The registered rule is implemented faithfully, and its outcomes stand as registered.** The inference built into it is
  wrong:
  - |C1 − K_fo| tests the replay of the accepted schedule;
  - C2's closure tests conservation;
  - neither measures C2's own error. `rep_outcome(100, 0, 0, 0, 0.003)` returns "qualified at x 0.01 only" despite a
    100 m³ tolerance sensitivity.
- **The 52 are not 52 independent failures:**
  - 40 free-water and depth entries at 0.166656 d: V and depth on 19 rows each, plus the total and the mean;
  - 2 net-exchange (A) entries at 0.166656 d, rows 17 and 18;
  - 10 downstream exit entries: (iv)'s outflow and net at the 5 endpoints from 0.208 d.

  Their |C2 − C1| reaches 1.05 τ.
- **The supplement's status for all 52** (`rep_status`) is: "×1 fails the sensitivity screen; ×0.01 is the candidate, not
  qualified". The registered category is kept beside it.
- **C2's flags are a separate, unresolved error source.**
  - The exit difference already exceeds τ/3 at 0.208 d, before the first flag, so the flags do not wholly cause it.
  - It does not follow that the later outflow and recession are unaffected by them.
  - W4b-2c's interface-tolerance result at the original host settings does not qualify these unconverged chunks.
- **Cost.** C2 ran 691 s against C1's 660 s (+4.6 %), on about twice the Newton iterations (3,734 against 1,837). "Twice the
  host iterations" (§0, §5, §8) is true of the iterations, not of the wall time.
- **The review prefers ×0.01 as the candidate baseline.** Its host balance is far better, and the cost is small. Excluding
  the early storage and the exit at ×1 would drop measures of the mechanisms the next package must assess.

### 10.3 The censored depletions (review §3)

**The event-state table** is in `W4b2q_review.json` (`s3.table`). For every event item it gives:
- each run's state: observed, right-censored, dry at rain-off, or not read;
- the comparison where both sides are observed;
- a delay bound where one side is censored.

| the 80 event items | n | reading |
|---|---|---|
| both observed | 57 | all outside τ. 42 onsets, represented earlier by 0.023–0.055 d. 15 depletions (E1 rows 0–2, E2 rows 0–11), represented later by 0.043–0.071 d |
| represented right-censored, R4 observed | 22 | omitted by the registered baseline. The delay exceeds t_b − t_R4: **outside τ on 16** (E1 rows 3–11, E2 rows 12–18); **unresolved at this horizon on 6** (E1 rows 12–17) |
| jointly censored | 1 | E1 row 18 ("no resolved event"): no finite time on either side, which is not an agreement |

- **On the 16, the smallest excess over τ is 0.0025694 d** (E1 row 11). E2 row 18's bound is 0.0428813 d against τ =
  0.0290447 d.
- **K_fo, C1 and C2 are all right-censored on all 23.**
  - Because event_error(None, None) = 0, the 22 read "qualified at ×1".
  - The supplement's status for all 23 is "right-censored on every represented run".
- **The registered 398 / 1,299 counts stand.** The 16 bounds are not turned into registered timing failures.
- **The bounds concern the sampled threshold events.** They do not rule out unobserved crossings within a chunk. No longer
  simulation is needed to establish them.
- **Prospectively, censoring must not remove a depletion mismatch from the construction package's assessment.**

### 10.4 C1 tests replay invariance (review §4)

- **C1 ran K_fo's accepted schedule,** including the two halved chunks (62 and 68, at 0.001736 d), and itself halved
  nothing.
- **C1 = K_fo therefore shows that direct replay of the accepted schedule is bit-identical.** The discarded larger attempts
  leave no detectable extra history. It does not compare the halved schedule with an unhalved one.
- **Withdrawn:**
  - "K_fo's adaptive halvings had no effect on its trajectory" (§4);
  - "The coupled schedule's adaptive halving has no effect on the trajectory" (§8).
- **The registered schedule term (0) stands,** and it means replay invariance.
- **Coupling-step convergence is untested here.** H3's small sum of storage and pond differences in R does not substitute for
  it. Each H replay restarts from the archived state, so it accumulates no feedback and does not cover every transfer.
- **The two halvings coincide with the contact transition** (§10.1).

### 10.5 The common partition is a diagnostic (review §5)

**The partition compares functional boundary classes,** but the two constructions are not spatially identical:
- the represented footprint is offset from the resolved strip, on a coarser lateral grid;
- its top cells contain soil;
- its layer-47 contact transfer is allocated under a lumped law (and, per §10.1, only where the override acts);
- its network exit is external, while the resolved 18 | 19 face feeds the toe region.

**At t_a, the agreement of the totals is a cancellation:**

| K_fo − R4 | intake | | exit |
|---|---|---|---|
| land surface (i) | +93.88 | downstream (iv) out | +40.73 |
| subsurface in: (ii) −66.76, (iii) −15.11 | −81.88 | band and bottom (iii) out | −31.78 |
| | | layer-47 sides (ii) out | +5.93 |
| T_c | +12.00 | X_c | +14.88 |

- **C2 − R4 at t_a:** +89.44 − 81.88 = +7.56 L in; +37.83 − 33.09 + 5.83 = +10.58 L out.
- **The sums close to ≤ 1.5e-16 m³.** They are arithmetic, not a calibration objective.
- **The subsurface intake gap opens from the start:** −1.52, −7.54, −31.83, −59.69 and −81.88 L at 0.083, 0.125, 0.167,
  0.208 d and t_a.

**The represented side, metered against allocated, at t_a:**
- (ii) out = 3.26 L through the metered top-cell host faces + 2.71 L of allocated contact.
- (iii) out = 0 through the metered liners + 136.76 L of allocated contact.
- (ii) and (iii) in = 0.06 and 0.02 L, all through metered host faces. The contact books no inward exchange.

**The resolved 66.83 L layer-47 side intake is a measured benchmark** for this forcing, grid and material arrangement. It is
not an identified conductance target. Raising the contact conductance until it matches could distort the free water, onset
and recession, or duplicate a host path. The meter does not identify where the discrepancy comes from, among:
- material retention or conductivity;
- the pressure–head mapping;
- the geometric placement;
- the capture and storage representation.

### 10.6 Claims narrowed in place (marked "Review 2026-10-15", the original wording kept)

- §0:
  - Q1's reference;
  - the forced schedule;
  - the represented categories;
  - the C2 flags;
  - the totals' agreement;
  - the baseline.
- §1's B disclosure.
- §3's host step.
- §4: the halvings, the loop's convergence, the exit.
- §5's "for the construction package".
- §6's layer-47 share.
- §8: "established", the represented options, the metered partition.

### 10.7 Next (the review's practical sequence; replaces §8's options; Arik's call)

1. **Done here:** the archive-only supplement (the review's step 1).
2. **A bounded contact-transition diagnostic, registered first.**
   - Sweep the midpoint volume across the threshold with the same saved host and sub-model states. Archive the wet and dry
     areas, the active boundaries, the exchange and the storage.
   - Replay the three C2 checkpoints with a fixed schedule and a bounded iteration budget. K_fo's halved chunks 62 and 68
     are candidates too (§10.1).
   - State beforehand what result would support a continuity correction, and what would leave the cause unresolved.
   - If a correction is justified, test it alone, against C2 under identical host tolerance and schedule. It must replace
     the override's storage guarantee (§10.1), not delete it.
3. **Close the limited numerical gap at the chosen construction.**
   - Compare a converged tighter-host candidate under the same schedule with a preselected further tightening.
   - Cover the early inventory, the downstream exit, the path totals and the censored-event states.
   - Declare the acceptance budget and the iteration cap before running.
   - Bound the flagged interval's effect with a continuation through the affected endpoints. Local residuals are not an
     endpoint error bound.
   - R4 stays the working reference. Resolved refinement is repeated only if a decision-critical result or changed geometry
     supplies a reason.
4. **Then one construction hypothesis,** chosen from aligned pressure, material and flux histories, separated into
   pre-onset, filling, late storm and recession.
   - On the represented side, keep the metered host faces apart from the allocated contact share, and show the switch.
   - Keep a row-wise transport diagnostic as well as totals.
   - Register the expected changes in onset, inventory, subsurface intake, surface run-on, exit and depletion state.
   - Keep the downstream comparison, but require a toe control volume and boundary contract before inferring any
     outlet-law correction.
   - Preserve every existing pathway and its ownership in the balance. Do not tune capture, storage, contact and outlet
     together.

**Not on this evidence:** a contact remedy, the ladder, W5.

### 10.8 My errors (named by the review)

Continuing §9:

6. **"Qualified at ×0.01 only" read as qualification at ×0.01** (§0, §5, §8). The rule I registered for the second outcome
   tests the replay and the conservation, not C2's accuracy (§10.2).
7. **The censored depletions.** The registered reader read 22 represented right-censored depletions as agreement
   (event_error(None, None) = 0), and the baseline dropped them silently. "Qualified on every observable" hid that (§10.3).
8. **"K_fo's adaptive halvings had no effect"** (§4, §8). C1 replays the accepted, already-halved schedule (§10.4).
9. **"At ×0.01 the interface loop's convergence degrades"** (§4). I reported the final residuals without reading the iterate
   archive, which shows the limiting segment switching across the override, the same at ×1 in K_fo's halvings (§10.1).
10. **"The exit difference is not caused by the flags"** (§4), which is stronger than the evidence (§10.2).
11. **"The metered partition specifies what the construction package must match"** (§8). A benchmark is not a target
    (§10.5). Also "costs twice the host iterations", given as the cost without the wall times (+4.6 %) (§10.2).
