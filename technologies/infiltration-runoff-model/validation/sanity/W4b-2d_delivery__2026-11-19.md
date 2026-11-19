# W4b-2d — same-chunk delivery of the captured water (M47): the record

**Date:** 2026-11-19. **Prereg:** `docs/plans/2026-11-17-W4b-2d-delivery-prereg.md` (draft `60240bb`; amended §10 `5203e66`, §11
`9d38c03`; §12-1 and the build readings §8-1 `c21152e`; deviation §8-2 `75603c6`). **Build:** coupler tests `dc90529`; coupler M47 and
§12-1 `c21152e`; driver tests `bd2e55a`; driver `0d4b22d`; §8-2's driver fix `535b594`. **Archive:** `~/parflow-runs/w4b2d/`.
**References:** W4b-2u's C_id, H and Q (`~/parflow-runs/w4b2u/`, read only). Every native run, meter and reading ran on AC under
`caffeinate -s -i`, with `pmset -g batt` read before each launch.

## 0. The result

- **The registered decision row: "not read".** The registered gate read D4-primary "fail". The cause was my reader (§8-2): the deck
  rule I chose for C_id's settings cannot hold for an M47 arm. D1 also fails.
- **The post hoc decision row (§8-2, after Arik's call): "partial".** D2 and D3 pass and D1 fails. This reading is post-failure. It does not
  replace the registered row.
- **D1 fails both of its rules.**
  - The OBS maximum |T − Q| / b is **12.806 b**, against the limit of 12.5225 b: a 2.93-fold reduction from C_id's 37.568 b, against the
    required 3-fold.
  - The OBS count above b is **403**, against the limit of 217 (C_id: 652).
  - Every dense kind fails both rules. Their maxima fall by factors of 1.7 to 1.9.
- **D2 passes all seven scored cells.** The wall cells score 40 of 40 at endpoints 24, 36, 48 and 60. The storage cells score 38 of 39,
  40 of 40 and 33 of 33.
- **D3 passes:** D80's stage wall is 1.019 × C0's.
- **D80's distance to Q about equals H's.** The median of |T − Q| / |H − Q| is 1.003 over 496 items (R6, a hit). This is a
  distance-to-Q summary, not an equivalence: T − H itself reaches 3.37 b on the OBS items (139 above b) and 5.95 b on the dense ones. *[Corrected 2026-11-19 on Codex's landed review, finding 3.]*
- **The same-method sequence D80 → D160 → D320 is "decreasing" in every population.** OBS: 12.78 b, then 6.54 b. D320 − Q (6.52 b) is
  a distance between two methods, not another refinement step. *[Corrected 2026-11-19 on Codex's landed review, finding 7.]*
- **M47's books are exact on every M47 arm.** The carry is 0.0 at every chunk and segment, the captured water equals the delivered
  water, and there are no flags. No chunk needs more than 5 iterates.

## 1. What ran

| stage | when | outcome |
|---|---|---|
| B | 2026-11-18 09:59–12:15 | all pass: the package's tests 125 / 125 (none skipped); the network suite 1,237 passed, 2 skipped (native ParFlow host tests); the cases suite 207; the manifest (58 source and 345,239 comparator files, clean) |
| C0 | 2026-11-18 | 80 chunks, t_b reached, no flag, rung 0 everywhere, 2,723 accepted steps, 1 accepted dump retry (as C_id); at most 4 iterates, mean 3.388; run 1,161 s; stage timer 1,161.6 s; child 1,212 s of 10,800 s |
| M C0 | 2026-11-18 | 80 / 80 metered; I1, I2, logs and norms pass; 70 s |
| D0 | 2026-11-18 | **pass** on every part (§3) |
| D80 | 2026-11-18 | 80 chunks, t_b reached, no flag, rung 0 everywhere, 2,723 accepted steps, 1 dump retry; at most 5 iterates, mean 3.375; carry 0.0 everywhere (captured = delivered = 305.7939 L); run 1,183 s; stage timer 1,184.0 s; child 1,231 s of 10,800 s |
| M D80 | 2026-11-18 | 80 / 80; all gates pass; 74 s |
| gate (registered) | 2026-11-18 | **D4-primary fail**: C0 every item; D80 every item but V, which failed only on D (§8-2) |
| §8-2 | 2026-11-19 | Arik's "Post hoc gate2 (Recommended)": deviation and tests `75603c6`, driver fix `535b594` |
| B2 | 2026-11-19 | all pass: the package's tests 130 / 130 (none skipped); the shared run path unchanged since B; the manifest clean |
| gate2 (post hoc) | 2026-11-19 | **D4-primary pass**: every item on C0 and D80 |
| D160 | 2026-11-19 | 160 chunks, t_b reached, no flag, rung 0 everywhere, 3,090 accepted steps and 4 dump retries (as H); at most 4 iterates, mean 3.038; carry 0.0 everywhere (306.5652 L); run 1,092 s (H 1,349 s); child 1,141 s of 14,400 s |
| M D160 | 2026-11-19 | 160 / 160; all gates pass; 102 s |
| D320 | 2026-11-19 | 320 chunks, t_b reached, no flag, rung 0 everywhere, 3,485 accepted steps and 4 dump retries (as Q); at most 4 iterates, mean 3.003; carry 0.0 everywhere (306.9483 L); run 1,148 s (Q 1,439 s); child 1,197 s of 21,600 s |
| M2 D320 | 2026-11-19 | 320 / 320; all gates pass; 141 s |
| E | 2026-11-19 | bound to B2; 16 s; the readings below |
| S | 2026-11-19 | the registered and the post hoc readings (§7) |

The native runs used 80 min of the 16 h allowance. The meters used 6.5 min of 75 min. The run, meter and reading stages verified B's or
B2's manifest at their start; the arms recorded an end check in their timer records. B and B2 build their manifest after their suites.
The run and meter stages recorded the power at both ends; the reading stages (D0, the gates, E, S) record neither the power nor the
caffeinate check. The chunk-end disk rule enforces the 20 GB stop; it keeps no per-chunk history, so the records show the 50 GB margin
only at each launch (103.9–211.1 GB) and after each run (at least 103.5 GB). *[Corrected 2026-11-19 on Codex's landed review, finding 5.]*

## 2. The build (before B)

- M47 in the coupler (48 tests) and the driver (77 tests, then 82 after §8-2). Every existing network suite and the cases suite pass.
- **§12-1 (Arik's call):** the references run with `capacity_law="axial"`, which §11-3 had refused under M47. The plan takes the M24 cap at
  the chunk start, with the last booked exchange as its predictor.
- **§8-1: eleven build readings before B.** Two of them are my errors, found by tests. (a) Two coupler-test fixtures were wrong.
  (b) The result-schema change broke three golden fingerprints; the series are now plain attributes. One reading, item 9, was wrong; see §8-2.

## 3. D0, the identity

C0 equals W4b-2u's C_id bit for bit, with §10-8's exemptions only:
- iterates.json: 271 records;
- coupled.npz: 66 arrays, no M47 key;
- 81 checkpoints, 275 decks and press outputs, 275 step tables;
- the stream: 625 lines;
- the arm record: 41 fields;
- the meter's record and arrays;
- the 1,800 E items and the dense samples.

R1: hit.

*An observation, not a gate:* each child process's own caffeinate check reads `asserted: False`. That check asks whether an assertion
names the child's own PID. The child's record lists the parent's assertions (PreventUserIdleSystemSleep and PreventSystemSleep), and the
parent ran under `caffeinate -s -i`. This supports the parent's protection, but it is not a continuous trace of the assertion; it is also
no evidence that the Mac slept. The child's inner `caffeinate` assertion was not listed at its check, although the same launch form, run
alone, shows it. I cannot explain this yet. *[Corrected 2026-11-19 on Codex's landed review, finding 5.]*

## 4. D4, the gates

**The registered gate failed through my reader (§8-2).** I read D for C_id's settings with C_id's identity rule: every deck equal to
H32''s of the same name. C0 meets it. D80 cannot, because M47 changes the iterate count of some chunks. So 48 of D80's 274 decks carry
another accepted run name and another initial-pressure file name for the next chunk (for example `c0030r3a0` against H32''s
`c0030r2a0`). The identity reader counted 48 discrepancies: 37 shared-name decks that differ only in `Geom.domain.ICPressure.FileName`,
plus 5 names only in D80 and 6 only in H32' (D80 has 274 decks, H32' 275). *[Corrected 2026-11-19 on Codex's landed review, finding 6.]* Every other item passed on both arms. Before any change, read only: under W4b-2u's general deck gate, the rule that
W4b-2u applied to H and Q, C0 and D80 pass D and V.

**Gate2 and E (post hoc, bound to B2).** Every D4 item passes on every arm:
- the run reached t_b and was not stopped;
- there are zero flags;
- the stream is complete;
- strict M43 holds;
- W4b-2f's Z gates hold on §11-4's three views;
- V holds;
- M47's books hold (D80, D160, D320).

D4-primary: pass. D4-sensitivity: pass.

**Z9, reported apart** (W4b-2p's gates report the class identities apart from the per-arm Boolean; the landed reader did not read them).
Read-only with the corrected driver (`a97a156`), not a stage: Z9 passes on C0, D80, D160 and D320 -- all six families (P, ii, iii, iv,
X_c, T_c), no item missing, the largest discrepancy 1.1 × 10⁻¹⁶ m³. The review's own diagnostic RD7 found the same. W4b-2p's halves
(Z10, R_h) and pairs do not apply here. *[Corrected 2026-11-19 on Codex's landed review, finding 1.]*

## 5. D1, D2 and D3

**D1** (T = D80; the targets are §11-5's and §11-7's chosen targets):

| population | max \|T − Q\| / b | max \|C_id − Q\| / b | limit | n above b (T) | n above b (C_id) | count limit | state |
|---|---:|---:|---:|---:|---:|---:|---|
| OBS (1,640 keys) | 12.806 | 37.568 | 12.5225 | 403 | 652 | 217 | fail (both rules) |
| V_F rows (60,819) | 18.733 | 31.674 | 10.558 | 23,142 | 34,571 | 11,523 | fail |
| V_F totals (3,201) | 14.874 | 26.883 | 8.961 | 1,229 | 1,901 | 633 | fail |
| depth rows (60,819) | 23.581 | 40.009 | 13.336 | 25,703 | 35,455 | 11,818 | fail |
| depth means (3,201) | 18.543 | 35.744 | 11.915 | 1,352 | 1,931 | 643 | fail |

The OBS maximum misses its limit by 0.28 b, a 2.93-fold reduction against the required 3-fold. The count rule needed about a 3-fold
reduction, and the count fell only 1.6-fold. §11-7 named that rule as much stronger than the maximum rule.

**D2** (eligible: |C_id − Q| > b; scored with at least 5 items; a cell passes when |T − Q| ≤ ½ |C_id − Q| at 2/3 or more of its items):

| endpoint | storage | wall (iii) | outlet (iv, reported) |
|---|---|---|---|
| 24 | 0 eligible (reported) | **40 / 40 pass** | 0 |
| 36 | **38 / 39 pass** | **40 / 40 pass** | 0 |
| 48 | **40 / 40 pass** | **40 / 40 pass** | 0 |
| 60 | **33 / 33 pass** | **40 / 40 pass** | 2 / 2 |

D2: pass. The 40 wall items of each cell are 20 `iii_out` and 20 `iii_net` items: related measurements, not 40 independent ones.

**D3:** D80's stage wall is 1,184.0 s and C0's is 1,161.6 s, a ratio of 1.019 against the limit of 1.5. Pass. The native iterate
counts are nearly equal: mean 3.375 against 3.388.

## 6. Reported: D5, R6, the comparisons and the pathway

- **R6.** The median of |T − Q| / |H − Q| is 1.003 over the 496 OBS items with |H − Q| > b: D80 about ties H. §10-7's centroid
  argument predicted a tie: the lag's delivery delay is about 2 Δt and the same-chunk delay about Δt.
- **D5** (max |·| / b, with the count above b):

  | population | T − D160 | D160 − D320 | D320 − Q | T − H | sequence |
  |---|---|---|---|---|---|
  | OBS | 12.78 (413) | 6.54 (241) | 6.52 (271) | 3.37 (139) | decreasing |
  | V_F rows | 18.55 | 8.96 | 9.92 | 4.71 | decreasing |
  | V_F totals | 14.74 | 7.25 | 7.75 | 3.68 | decreasing |
  | depth rows | 23.35 | 11.28 | 12.48 | 5.95 | decreasing |
  | depth means | 18.38 | 9.04 | 9.66 | 4.58 | decreasing |

  The same-method distance halves at each halving of the interval. D320 is still about 6.5 b (OBS) from Q, the finest lagged arm.
- **The effect of M47 at the coarse interval (T − C0):** OBS 24.84 b, with 613 items above b; dense up to 30.26 b.
- **The pathway report (W4b-2p's reader on D80 − C0, through the views; litres, D80 minus C0):**

  | boundary | delivered | exchange | outlet | storage | pending (carry − lag) |
  |---|---:|---:|---:|---:|---:|
  | 14 | +0.61 | +0.61 | 0 | 0 | −0.61 |
  | 24 | +1.53 | +1.53 | 0 | 0 | −1.53 |
  | 31 | +1.63 | +1.52 | 0 | +0.10 | −1.62 |
  | 36 | +1.67 | +1.32 | 0 | +0.35 | −1.66 |
  | 48 | +6.67 | +2.83 | 0 | +3.84 | −6.34 |
  | 60 | +10.07 | +3.93 | +5.43 | +0.71 | −8.85 |
  | 73 | +11.16 | +3.67 | +6.85 | +0.64 | −9.80 |
  | 80 | +1.39 | −1.16 | +4.08 | −1.54 | 0 |

  - These are net partitions of the cumulative differences, not the fate of the same captured water. *[Corrected 2026-11-19 on Codex's landed review, finding 3.]*
  - Through the first wetting (boundaries 14–30), the extra delivery equals the extra exchange (within 2.8 × 10⁻¹³ L), and storage is the
    same. This agrees with W4b-2l: the first wetting's exchange takes the timing water.
  - At boundary 36, most of the cumulative extra delivery is still exchange (1.32 of 1.67 L). By boundary 48, storage holds more of it
    (3.84 of 6.67 L).
  - At boundary 60, the extra 10.07 L delivered is 1.22 L more capture and 8.85 L less pending. Its partition is 3.93 L exchange,
    5.43 L outlet and 0.71 L storage.
  - At the end, neither arm has water pending, and D80 has captured and delivered 1.39 L more than C0 over the run (305.79 L against
    304.41 L). This report does not locate where the capture differs.
  - Here the pending is the lag's water in transit, against M47's carry of zero. The carry is a reconciliation balance, never water in
    transit.

## 7. The decision

| reading | D0 | D4-primary | D1 | D2 | D3 | row |
|---|---|---|---|---|---|---|
| registered | pass | **fail** (my deck rule) | fail | pass | pass | **not read** |
| post hoc (§8-2) | pass | pass | fail | pass | pass | **partial** |

"Partial" means this: at the coarse interval, same-chunk delivery meets D2's carrier targets at a registered cost (D3). It does not meet
D1's two distance targets: the maximum misses by 0.28 b, and the count misses by much more.

## 8. The predictions

| | registered | post hoc | basis |
|---|---|---|---|
| R1 (D0 holds) | hit | hit | D0 passed |
| R2 (D4 holds; every M47 chunk within 8 iterates) | miss (the registered gate) | hit (at most 5) | §4, §7 |
| R3 (D1 near its threshold, no direction predicted) | unscored by design | unscored | The OBS maximum is 2.93-fold against 3-fold: near the threshold, as described |
| R4 (D2's wall cells pass) | hit | hit | 40 / 40 at every endpoint |
| R5 (D80's wall ≤ 1.2 × C0's) | hit | hit | 1.019 |
| R6 (the median ratio in [0.67, 1.5]) | hit | hit | 1.003 |

## 9. Deviations and my errors

1. **The registration did not check the references' capacity law** (§12-1). §2 kept the references' settings while §11-3 refused one
   of them. Found during the build, before B; Arik's amendment.
2. **The result schema** (§8-1 item 2): my new dataclass fields changed three golden fingerprints. Fixed before B.
3. **Two test fixtures** (§8-1 item 1) assumed behavior that the mock does not have. Corrected after the code's first run.
4. **The deck rule** (§8-1 item 9, §8-2): my reader defect made the registered gate fail. On Arik's call, gate2 beside it. The registered
   row stays "not read".
5. **D4's per-chunk clause** (§8-1 item 5) is read as the convergence residual. All M47 chunks have residual 0 here, so the reading did
   not change any result. My claim that the two are equivalent was false: |R − D| with D = A − c is |c_out|, which equals the clipped
   residual only when R + c ≥ 0 (prereg §8-1 item 5, corrected). *[Corrected 2026-11-19 on Codex's landed review, finding 4.]*
6. **The caffeinate observation** (§3) is not explained.

## 10. What this does not establish

**The limits that prereg §10-11 carries** (restored here): *[Corrected 2026-11-19 on Codex's landed review, finding 3.]*
- The P11 and P12 misses and the mixed later P readings limit the prior inference that the timing hypothesis rests on.
- W4b-2u's limits stand: event censoring, the growth of the host residual, and the I_Q, old T_Q and restart limitations.
- W4b-2f §16.2's independence qualification: a recomputation that shares the definitions is not an independent physical validation. The
  review's reproductions share this package's definitions too.
- W4b-1e's precedent is in the prescribed mode only, and its review warns that prescribed histories cannot predict the coupled response.

**And:**

- That Q is converged: D1 and D2 measure the distance to the archived finest lagged arm. D5 shows that the M47 arms still move with the
  interval.
- A causal mechanism beyond the books: D80 delivers each chunk's capture one chunk earlier, and the pathway report shows where that
  water goes. The remaining distance to Q is not located here.
- That same-chunk delivery is the right physics: it is a numerical scheme for the same drain law. The sump-pond wait (the starting-pond
  drain) remains.
- Anything for other storms, soils or geometries.

## 11. Next

Arik's call. The Codex landed review comes first, as for every package. Possible next steps after it, none registered:
- (a) Accept "partial": at the coarse interval, M47's distance to Q about equals H's. The registered cost reading is C0 against D80
  (D3, 1.019). The archived walls of D80 (1,183 s) and H (1,349 s) are historical measurements, not a registered cost comparison. *[Corrected 2026-11-19 on Codex's landed review, finding 3.]*
- (b) A package on the remaining delay: the starting-pond drain's wait of about one chunk (§10-7), tested as M47 was.
- (c) A finer M47 arm, to see whether the same-method sequence approaches Q or a different limit.

## 12. Codex's landed review, integrated (2026-11-19)

Review: `validation/sanity/W4b-2d_landed_critical_review__2026-11-19.md` (untracked; sha256 `2ffcef74...`), re-read from disk at
integration. **Recommendation: "Accept with corrections".** The review found no defect that needs another native run. Its read-only
rebuild of the seven parts and eight comparisons reproduces the entire archived readings object, D0's nine parts, D1–D3, D5, R6, M47's
books (1,717 evaluated iterates; the clipped targets exact; inflow × duration against the delivery within 1.1 × 10⁻¹⁹ m³) and the whole
pathway report. It agrees that the registered row is "not read" and the post hoc row "partial", and that §8-2's conduct was right.

| finding | class | what was done |
|---|---|---|
| 1 [P2] D4's manifest omits Z9 | binding | Tests `75cb5b6`, driver `a97a156`: Z9 on the pending view, reported apart as W4b-2p's; the halves and pairs marked inapplicable. Z9 read on the archive: §4 (all pass, as RD7) |
| 2 [P2] D5 reads malformed populations | scientific reading | Same commits: a parser error, a key set other than C_id − Q's or a changed budget makes the population "report unread". The landed D5 is unaffected (read again: equal) |
| 3 [P2] the record omits §10-11's limits; "ties H" and the pathway prose overstated | record | §0, §6, §10, §11 corrected (marked) |
| 4 [P3] §8-1 item 5's equivalence is false | method | prereg §8-1 item 5 and §9 item 5 corrected; no landed result changes |
| 5 [P3] conduct claims beyond the records | conduct | §1 and §3 corrected (marked) |
| 6 [P3] the "48 decks" explanation | record | §4 corrected: 37 + 5 + 6 |
| 7 [P3] the readings reproduce; D320 − Q is a cross-method distance | scientific reading | §0 corrected |

The landed stage records are unchanged. The driver's corrections are for reuse and for this record's Z9 reading; no stage was re-run.

**Next:** Arik's call (§11).

## 13. Closed (2026-11-19)

Arik's call: "Pond-wait package (Recommended)". W4b-2d is closed: registered row "not read", post hoc row "partial", with §10's limits.
The next package registers a test of removing the starting-pond wait on top of M47, against the same references; it touches the
registered drain law (W4a §8), so it gets a full Codex prereg review before any build.
