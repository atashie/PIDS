# W4b-2q: the reference qualification (2026-10-15)

**What was registered.**
- **Prereg:** `docs/plans/2026-10-15-W4b-2q-reference-qualification-prereg.md`, committed `2b6b439` before any build or run.
- **§10 deviation 1** (the definitions the build found open) was logged before B's reading and committed with the build,
  `bdbef42`.
- **§10 deviations 2 and 3** were logged after B's reading and before any registered native stage, `4d62e19`:
  - 2: the represented reader's guard for a run short of t_b;
  - 3: the first native step's rule, caught by the smoke test.

**Approval.** Arik, 2026-10-15: "Proceed with the planned work", on the registration's report.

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

**Q2, the represented host.**
- **The −16.07 L domain residual is the host's nonlinear tolerance.**
  - Replayed at fixed forcing with ResidualTol × 0.01 (H2), the same 80 chunks carry −0.081 L to t_a, 200× less.
  - Halving the host step as well (H3) gives −0.111 L.
  - The residual sits in the wetting soil: layers 42–46 hold 2.2–3.3 L each, across every column.
  - It does not sit in the fill system. R's closure c_R is 0.064 L at t_a.
- **The forced schedule changes nothing.** C1 (K on K_fo's chunk lengths, `on_limit` "flag") is bit-identical to K_fo on
  all 80 chunks.
- **The represented side is "qualified at ×1" on 1,827 items and "qualified at ×0.01 only" on 52.** None is "not
  qualified". The 52 are of two kinds:
  - the free water and depth at 0.167 d (all 19 rows, the total, the mean, and A on rows 17–18): |C2 − C1| is up to 1.05 τ;
  - the downstream exit (class (iv), the network's outlet Q) from 0.208 d on: |C2 − C1| is 2.0–3.0 L, against τ/3 of
    0.67–2.15 L.
- **C2 flagged three chunks** (64, 66, 71, late in the storm). At ×0.01 the interface loop reached its 8-iteration limit
  there; at ×1 it converged in 4.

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

**Predictions: 14 hit, 2 registered misses.**
- P11 misses: C2 flagged 3 chunks, against the predicted ≤ 2.
- P13 misses: ΣV at 0.167 d is "qualified at ×0.01 only".

## 1. Gates

**B** passed as registered on its first reading (`W4b2q_B.json`, 2,350 s).
- U: 24 / 24.
- Network: 588 passed, plus the 2 registered xfails.
- Cases: 207.
- **Disclosure: B passed with a wrong rule, which both the code and its test reference encoded (§10, deviation 3).**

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

## 4. C: coupled on a common prescribed schedule (Q2)

**C1** ran in 660 s: 80 chunks, none flagged, no halving.
- It is bit-identical to K_fo throughout, so |C1 − K_fo| = 0 for every observable.
- **K_fo's adaptive halvings had no effect on its trajectory.**

**C2** ran in 691 s and reached t_b; no stop rule fired.
- **It flagged chunks 64, 66 and 71** (t = 0.2205, 0.2274, 0.2430 d).
  - Its interface loop ended at its 8-iteration limit there, with scaled residuals 1.31, 3.18 and 1.81.
  - C1 converged at the same chunks in 4 iterations, with residuals 0.18, 0.05 and 0.14.
  - So at ×0.01 the interface loop's convergence degrades late in the storm.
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
- **The metered partition** specifies what the construction package must match: the layer-47 side intake (resolved 67 L,
  represented 0), and the run-on and exit paths. Contact, storage, capture and outlet are not tuned together to recover an
  aggregate.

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
