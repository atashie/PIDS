# W4b-2f record — the completion of W4b-2p's registered contract (archive only)

**Date:** 2026-11-15. **Prereg:** `docs/plans/2026-11-14-W4b-2f-completion-prereg.md` (registered `61cf74b`; amended §9 on Codex's
prereg review, `37cd201`; build note §8-1). **Code:** tests `ea9dfd1` (before the code), driver and test updates `bd0ef70` (the one
corrected driver `parflow/cases/w4b2p.py`, with the W4b-2f identity, §9-10). **Archive:** `~/parflow-runs/w4b2f/attempt1/` (attempt 1, the
only attempt). Archive only: no ParFlow run.

Every number below is read from attempt 1's records: `W4b2f_B.json`, `W4b2f_G.json`, `W4b2f_Z.json`, `W4b2f_L.json` (with
`W4b2f_L_arrays.npz`, bound by its sha256 in L) and `W4b2f_summary.json`. Volumes are in L, and a difference is H − C (L_HC) or Q − H
(L_QH) unless stated. W4b-2p's numbers are from its attempt-3 records (`~/parflow-runs/w4b2p/attempt3/`, frozen by F2).

## 0. The reading

- **The registered decision row (W4b-2p §13-5, unchanged): "supported".** All eight clauses E1–E8 pass. No clause is unread, and no
  output is missing. E1 now checks the fixed output contract O1–O16 (§9-1) by content, in S, against L's arrays as S opens them. The
  binding passes (every digest edge present and current), and the reads of every stage are inside the registered classes.
- **This is W4b-2f's row, not a rewrite of W4b-2p's.** W4b-2p's records stay as written. Its registered row stays "incomplete" (E1),
  W4b-2p record §13.4.
- **The values reproduce.** R2 compares every value that W4b-2p's attempt 3 wrote and W4b-2f also writes: "no unexpected difference".
  The two expected classes of difference are the corrections that §9-3 permits:
  - (b) the fate rule restored to W4b-2p §4.2: 4,274 values;
  - (a) L_KQ and L_TQ lose their classifications: 2 values.
- **The predictions:** Q1–Q6 all hit (Q7 was withdrawn, §9-7). Q2, Q4 and Q5 are reproductions, so their hits are expected (F1).
- **What "supported" is.** As in W4b-2p §10 and §9-12: an accounting consistency between the timing difference and the storage, the
  wall exchange and the outlet. It is not an intervention result. The margins of W4b-2p stand, unchanged (§4 below): the outlet chunk
  clause is 9 of 13, exactly at the threshold.
- **One reported reading changes from W4b-2p's record:** the fates of the dense and OBS items, because the fate rule now follows W4b-2p
  §4.2 (§5 below). No clause uses these fates. P13's fed share on S_HC moves from 0.910 to 0.911.

## 1. Conduct

| stage | start → end (2026-11-15) | result |
|---|---|---|
| B | 08:00:42 → 08:19:27 | the cold discovery (14,688 archive inputs, 54 modules, 18 s); 200 tests passed (58 + 60 + 47 + 35), none failed or skipped; the closure (65 files) unchanged and clean |
| G | 12:35:14 → 12:36:11 | pass: 14,688 inputs hashed (directory digests 14,259; B5's manifest 375; the supplement's inventory 31; frozen 18); 5 bound at G only |
| Z | 12:36:24 → 12:36:32 | pass on all six arms; 74 halves read |
| L | 12:36:43 → 12:36:59 | written: all seven comparisons and their dense readings read; R reproduces W4b-2l; the OBS lists match; both dense mappings read |
| S | 12:37:11 → 12:37:21 | "supported"; R2 "no unexpected difference" |

- `pmset -g batt` read "AC Power" before every launch. Every stage ran under `caffeinate -s -i`, and each record holds its power record.
- No closure file changed during B, and nothing was committed between B and S. The four-hour gap between B and G was a wait for Arik's
  "proceed". G and every later stage checked git HEAD (`bd0ef70`) and the closure's hashes against B.
- **Costs (each record's `cost`: wall time, bytes read, peak memory):** G 57 s, 1.27 GB, 0.38 GB; Z 7.5 s, 1.17 GB, 0.99 GB; L 16 s,
  1.29 GB, 1.49 GB; S 10 s, 1.60 GB, 0.90 GB. L's arrays are 337 MB.
- **The read check (§9-5):** each stage's archive reads are in G's hashes, its generated reads have declared names, and its external reads
  are in the registered classes with B's versions (22 distributions). The `n_archive` count in each record includes the package's own
  records, because the output directory is under the archive root.

## 2. The gates (Q1)

Q1's 76 clauses all hit. C3's stricter gates pass on all six arms (F3 predicted this):

| arm | Z7: ε, ε's prefix (m³) | Z7: flow law (m³) | capped row chunks / row substeps | Z8 balance (m³) | Z9 largest (m³) | Z4 capture − W (m³) |
|---|---|---|---|---|---|---|
| C_id | 4.5e-14, 4.5e-14 | 2.6e-17 | 327 / 13,010 | 8.8e-21 | 5.6e-17 | 1.1e-19 |
| H | 2.9e-14, 2.9e-14 | 2.2e-17 | 634 / 12,643 | 1.2e-20 | 1.1e-16 | 5.4e-20 |
| R_h | 4.5e-14, 4.5e-14 | 2.5e-17 | 327 / 13,010 | 8.8e-21 | 5.6e-17 | 1.1e-19 |
| Q | 2.6e-14, 2.6e-14 | 2.9e-17 | 1,264 / 12,636 | 8.8e-21 | 1.1e-16 | 2.7e-20 |
| Q_K | 2.6e-14, 2.6e-14 | 3.0e-17 | 1,264 / 25,271 | 4.4e-21 | 5.6e-17 | 2.7e-20 |
| Q_T | 2.6e-14, 2.6e-14 | 2.9e-17 | 1,264 / 12,636 | 9.5e-21 | 1.1e-16 | 2.7e-20 |

- Z11 passes on all six arms with its evidence table (§9-4). Z4 passes on all six arms, so E2's Z4 condition holds on Q, Q_K and Q_T too.
- Z9 now includes T_c (§9-1 O13). Its identities hold to 1.1e-16 m³. As W4b-2p §13-10 says, Z9 is a regression check of E's own values,
  not an independent physical validation.
- The halves of the six odd-length parents 74–79 are unread (odd), as in W4b-2p.

## 3. The contract (E1, Q3)

S's contract check finds O1–O16 complete. It recomputes, from L's arrays as S opens them: M46's arrays per arm (the sample times, offsets,
ε per substep and its prefix, the capped and uncapped exchange, which sum to Ex within 1e-15 m³); the 3,201 unique canonical samples per
comparison and the recomposition from dV, D, e and o; the shares and the fates against the permitted states; the windows' trajectories,
samples, extrema and recompositions; L_QH's 161 fine readings; the 80 halves; the OBS and dense mappings against the recomputed lists; the
host paths and the common C/H host steps; T_c; the gate tolerances; the regime mismatch recount; and the carried events of all six arms.
L_KQ and L_TQ hold books only (§9-3 (a)). Every numeric field of every record has a unit by its field path, and every array has a unit by
its key (§9-11).

## 4. The decision and the predictions

| clause | result | W4b-2f counts (W4b-2p attempt 3's counts) |
|---|---|---|
| E1 | pass | the fixed contract complete (W4b-2p: L's own inventory, accepted with outputs missing) |
| E2 | pass | Z4 on C_id and H |
| E3 (L_HC supply) | pass | timing-led FW 18/18, filling 16/16, outlet 15/15; totals timing-led at 44 and 48 (same) |
| E4 (halves) | pass | FW 17/18, filling 15/15, outlet 13/13 (same) |
| E5 (L_HC carriers) | pass | Ex FW 18/18 boundaries, 17/18 chunks; V filling 12/16, 11/15; Ex filling 16/16, 15/15; Out outlet 11/15, **9/13**; FW capped-carried 16/18 (same) |
| E6 (named peaks) | pass | row 18 fed at 44 (share 0.62) and 48 (0.52); Out carries at 60 (0.54) (same) |
| E7 (L_QH) | pass | supply 18/18, 16/16, 15/15; Ex FW 18/18, 18/18; V filling 13/16, 12/15; Ex filling 16/16, 15/15; Out outlet 12/15, 10/13; FW capped-carried 16/18 (same) |
| E8 (L_RC) | pass | parents ≤ 0.0035 L, samples ≤ 0.0035 L (same) |

| prediction | result |
|---|---|
| Q1 the gates pass, C3's included | hit (76 of 76) |
| Q2 R2 finds no unexpected difference | hit |
| Q3 E1 passes with the fixed contract | hit |
| Q4 E2–E8 pass with W4b-2p's counts | hit (7 of 7) |
| Q5 the row reads "supported" | hit |
| Q6 the windows' arrival recomposition ≤ 2e-10 m³; ε's prefix ≤ 1e-12 m³ | hit (26 of 26): the largest arrival recomposition 9.5e-15 m³ (L_QH W_C), the largest prefix 4.5e-14 m³ (R_h) |

## 5. What changes from W4b-2p's record

**The fates, under the restored rule (§9-3 (b)).** W4b-2p §4.2 registered: below the floor first, then "undefined" only where D == 0,
then fed or opposed by sign. W4b-2p's attempt 3 marked a fate "undefined (supply below the floor)" wherever |D| < b_f. W4b-2f follows the
registered rule. All 4,274 changed values move from that state to "fed" or "opposed". Of these, 4,176 are dense row fates of V: L_QH
4,039 (2,118 opposed, 1,921 fed), L_QC 49, L_HC 44, L_HR 44. The carry test is unchanged: it keeps the |D| < b_f floor, so no carry
state, chunk state or clause changes.

| | W4b-2f | W4b-2p attempt 3 (its record §5, §6) |
|---|---|---|
| S_HC dense fates: fed / opposed / below the floor / undefined | 63,443 / 5,446 / 769 / 0 | 63,401 / 5,400 / 769 / 88 |
| S_HC dense fed share (P13) | 0.911 | 0.910 |
| S_QH dense fates | 48,096 / 8,314 / 765 / 0 | 44,254 / 4,078 / 765 / 8,078 |
| S_QH dense fed share | 0.841 | 0.774 |
| S_QH OBS fates: fed / opposed / below the floor / none (P) | 229 / 163 / 1 / 103 | 181 / 113 / 1 / 103, and 98 undefined |
| S_HC OBS fates | 344 / 117 / 1 / 156 (unchanged) | the same |

A fate that the restored rule gives where |D| < b_f is the sign of the storage difference against a supply difference below the floor.
It is weak evidence: on S_QH it is about 8,000 of 57,175 dense items, split nearly evenly between fed and opposed.

**The outputs that W4b-2p's L did not write (O1–O16), now written:**
- **M46 per arm (O1):** ε per substep and its chunk-local prefix (≤ 4.5e-14 m³), and the exchange split into the capped and uncapped
  parts from t = 0. The capped part is 23.55–24.30 L of 186.37–187.54 L of exchange per arm (C_id 24.30 of 187.54 L; H 23.55 of 186.37 L).
- **The shares (O3) and the row fates of Ex (O4)** at every canonical sample of the five labelled comparisons.
- **The windows (O5):** per window, the trajectories of the totals, the rows and the supply split, with the signed extrema of the
  cumulative values and of the increments, and the arrival recomposition (≤ 9.5e-15 m³). On L_HC, the largest cumulative supply
  differences are 10.8 L (W_A, at (64, 40)), 11.3 L (W_B, (70, 40)) and 11.3 L (W_C, (73, 40)). The storage difference reaches −2.6, −2.8
  and −4.0 L in these windows, and the outlet difference −6.0, −6.7 and −7.1 L. W_32 (chunk 32, between the first wetting and the filling): supply 1.66 L,
  storage 0.24 L, exchange −1.48 L.
- **The host (O6, O7):** the per-step host books in the first wetting, the windows and the chunks before the named peaks; at the 162 common
  C/H host step ends (in ten parents), both arms' books from the parent's start and their difference. The sump pond differs by up to
  −4.9 L (parent 71, t = 0.243 d). Where a parent's length in µd is odd, H's halves (whole µd) put no step end on C's.
- **T_c (O13):** on L_HC it is 0 at 0.083 d, 1.23 L at 0.208 d and 1.29 L from 0.25 d to the end; on L_QH 0.71 L at the end; on
  L_RC ≤ 0.002 L.
- **The P items by endpoint phase** (S's pathway): on S_HC, exchange-carried at all 20 FW items and 37 of 39 filling items; mixed at 19 of
  20 outlet items and 65 of 77 after the storm. S_QH: exchange-carried at all 20 FW items and all 37 filling items; mixed at 19 of 20 outlet items.

## 6. What this does and does not establish

- **It establishes** that W4b-2p's registered contract, implemented and enforced, reads "supported", with W4b-2p's values reproduced
  except for the two permitted corrections. W4b-2p's E1 defect is closed for this package's records.
- **It does not establish** more than W4b-2p §10 and its §13.4 qualifiers say. The row is an accounting consistency. The phases and
  populations were chosen after W4b-2l, the populations are correlated, the parent-boundary clauses were informed before the build, and
  the outlet chunk clause sits at its threshold (9 of 13). It does not show that a timing method improves any observable, and it does not
  justify a refinement chosen on cost alone (§9-12).
- **The predictions are mostly reproductions.** Q1, Q2, Q4 and Q5 were expected to hit from W4b-2p's records (F1). Q3 and Q6 test this
  package's implementation.
- **The real-archive dry run (§8-1)** computed S's decision once during B's test run, before the registered S. Its outputs were removed
  unread. The predictions and the rules were fixed before it.

## 7. Deviations

- **§8-1 (logged before B):** a test added (TI_F3, the real-archive dry run of G to S for units, binding and completeness); T20 moved to
  `contract_check` and W4b-2p's unused `inventory_check` removed; the OBS fixture writes Python floats; S records R2, the pathway and the
  qualifiers as "unread (error)" on a malformed L. No rule, population, threshold, label or prediction changed.
- No stage failed, and no stage was repeated.

## 8. My errors in this package

1. **Test runs without `caffeinate`.** I started the first full test run without it, and the Mac slept for most of 50 minutes. I stopped
   it and reran every test run under `caffeinate -s -i`. B itself ran under `caffeinate`.
2. **Driver edits during test runs.** Twice I edited `w4b2p.py` or `test_w4b2p.py` while a W4b-2f test run was going. Each toy B record
   binds the loaded modules' hashes, so later tests refused, as designed. I stopped those runs and reran with no edits. B was not affected.
3. **Test expectations that were wrong:** F9b expected a common C/H host step in all 80 toy parents (H's halves are whole µd, so odd
   parents have none); T20's corrupted value was one that the contract does not read (it recomputes the recomposition from the volumes).
   Both were corrected before B, with the tests' reasons in their text.
4. **During one edit I removed the constant `CONTRACT_SAMPLES` with W4b-2p's `inventory_check`.** I found it by a definition comparison
   before any test run used the edit, and restored it.
5. **The first unit table used ambiguous patterns** (`R2.by_*.*` did not reach `R2.by_comparison.*.n`). A toy run found it; the
   real-archive dry run then passed with no unmatched field.

## 9. The next step (Arik's call)

1. **Codex's landed review of this package** (launched by its process, awaited with `pgrep`).
2. Then, as prereg §7 and W4b-2p record §13.5 item 2 say: Arik's call on a **timing-intervention registration**, with W4b-2p's carry list
   (its §11 and §13.5) and this record's qualifiers: the 9/13 outlet margin, the weak sub-floor fates (§5), and the P items that are
   mixed after the filling.
