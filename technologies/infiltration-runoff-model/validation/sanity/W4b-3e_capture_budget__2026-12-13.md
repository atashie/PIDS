# W4b-3e — a larger coupled budget under G3 (G4), then W4b-3's screen again: the record

**Date:** 2026-12-13 (B and stage A ran 2026-12-12/13). **Prereg:** `docs/plans/2026-12-12-W4b-3e-capture-budget-prereg.md` (draft
`750c6a4`; amended §11 `eccd1a6` and §12 `5691577` on two Codex prereg reviews; build readings §13 `97263c0`). **Build (tests first, no
test corrected after its code):** G4's coupler tests `0a6bd00`; the driver `parflow/cases/w4b3e.py` tests `e388237`, `86bce4a`, code
`fe40ec0`, `2dcf16f`; the dry-check fixes tests `e7a41f1`, `92e2696`, code `7d4daef`. **Archive:** `~/parflow-runs/w4b3e/` (one attempt).
**Read only and sealed:** W4b-3b attempt 3 (`~/parflow-runs/w4b3b_a3/`), W4b-3d attempt 2 (`~/parflow-runs/w4b3d_a2/`) and the
767,483-file comparator inventory.

**The records:** B `da1ef6a49c14e764...`; SA `e09e9824eadf335c...`; S `10fc11fa1971a0c4...`; every run, control, meter, gate and stage
record sealed (`W4b3e_seal_*.json`) except the launch records, the native gates' staged inputs and B and Bpre themselves, which were not;
the post hoc correction `W4b3e_SA_correction.json` `dc1a9bdd7c023a96...` is sealed beside SA. *[Corrected 2026-12-13 on Codex's landed review, finding 4.]* **Power:** B's record and every run record
hold AC at both ends; every launch went through the AC gate.

## 0. The result

- **G4 does not complete A3.** A3 stops on three consecutive booked flags at 0.4374 d (G3: 0.3148 d). Its 39 booked flags lie between
  0.3015 and 0.4366 d; all are depth-2 quarters, and all are capture-limited after 32 evaluations: the heads converged, and the capture
  residual ends between 1.0e-7 and 4.6e-7 m³ (median 2.3e-7), just above its 1e-7 m³ tolerance. At their eighth evaluation 25 were
  already capture-limited and 14 limited by both. The drywell is full at the terminal evaluation of all 39. **P2 misses.** *[Corrected 2026-12-13 on Codex's landed review, finding 1.]*
- **The budget changes the runs where it acts.** In A3, 155 attempts continued past their eighth evaluation: 59 committed before 32,
  96 used all 32 (54 of them were then refined, 39 booked flagged as quarters, 3 committed unflagged at their 32nd). Refinement events that start
  before 0.314793 d fall from G3's 13 to 7 (A3's total over its longer run is 54); A2's over its complete run fall from 24 to 6. **P5 hits.** *[Corrected 2026-12-13 on Codex's landed review, finding 1.]*
- **Where G3 passed, G4 passes.** A0a's identity against G2 holds after the registered `max_iter` normalization, with no budget activity;
  A0b passes its own-schedule acceptance and has no activity (**P1 hits**). A4 and A2 reach their ends and pass S1–S5 (**P3 hits**); A2
  continued 22 attempts.
- **A1 fails.** A1 books 169 flags (depth-2 quarters) and stops on the disk rule at 0.6848 d of 1.1 d. Its first flag (chunk 17 at
  0.0534 d) is head-limited (r 1.71, capture residual 3.1e-8 m³); it alone establishes the failure. Its later 168 flags are
  capture-limited at their end and already at their eighth evaluation, ending at 2.6e-7 to 1.15e-6 m³ (2.6 to 11.5 tolerances, median
  8.9): a different scale from A3's. **P4 hits** as a numerical failure, not as a test of its head-limitation basis; W4b-3c's rule called
  any terminal r > 1 head-limited, and its G3 trajectories differ from these.
- **What this shows:** with 32 evaluations, A3's flags end within a few tolerances of 1e-7 m³ and A1's later flags further above it;
  the capture residual's tail is unresolved. The larger budget moves A3's stop from 0.3148 to 0.4374 d; it does not remove the flags. *[Corrected 2026-12-13 on Codex's landed review, finding 1.]*
- **My reporting error in SA:** its proceed table reads V8 and V4 "not run (allowance)" with A1 and A3 listed as not attempted. The
  correction record reads both "not run (screen)", V8 failing A1, V4 failing A3 (and its two wet-clay references), nothing unattempted.
  Eligibility stays false; P1–P5 are unchanged. §6. *[Corrected 2026-12-13 on Codex's landed review, finding 2.]*

## 1. What ran

| step | wall (launch) | end | commits | outcome |
|---|---|---|---|---|
| B | 3.0 h | — | — | passed (P 46, network 1,963 with the 2 registered skips, cases 207; 86 source files; N32, N0 pass) |
| A0a | 1,763 s | 0.374982 d (C_id's 80 chunks) | 80 | reached; no budget activity, no refinement |
| M A0a | — | — | 160 / 160 | I1, I2 pass |
| A0b | 1,773 s | 0.374982 d | 79 | reached; no activity |
| M A0b | — | — | 158 / 158 | I1, I2 pass |
| A3 | 11,712 s | stopped on flags at 0.4374 d of 0.9 d | 190 | 39 booked flags; 155 continued attempts; 54 refinement events |
| A4 | 3,016 s | 0.9 d | 189 | reached; no activity |
| M A4 | — | — | 378 / 378 | I1, I2 pass |
| A2 | 7,684 s | 0.9 d | 195 | reached; 22 continued attempts; 6 refinement events |
| A1 | 14,637 s | disk stop at 0.6848 d of 1.1 d | 381 | 169 booked flags; 521 continued attempts; 173 refinement events |
| SA, S | 1,505 s (SA's reader interval) | — | — | written and sealed |

Stage A used 40,584 s (11.3 h) of its 24 h allowance; the 8–16 h estimate (prereg §7, §11-6) held. Every run's traced inputs belong to
the inventory, and so do SA's (recorded, not asserted: §9). The archive is 67.2 GiB (A1 30.4 GiB, A3 14.8 GiB); A1 brought the free disk
down to the 20 GB chunk-end rule, and about 15 GiB are free now. *[Corrected 2026-12-13 on Codex's landed review, finding 11.]*

## 2. B and the native gates

N32 (G4-flag on quarter 104 from root 102's projected start) equals W4b-3d's `BM_A3_102` on all 758 files under the enumerated
exemptions; N0 (G3-flag) equals its `B0_A3_102` on all 676 files and passes W4b-3d's quarter gate against W4b-3b's source (its ancestry).
Both comparators' seals verified first.

## 3. Stage A's readings

**A0a: pass.** The projection asserted `max_iter` 32 in the call and both headers, found no attempt continuing past eight, normalized
the field to G2's 8, and W4b-3's repaired identity against G2 passed on all its parts; the M49 link, the cap, the controls and the meter
link pass. **A0b: pass** (its acceptance, A5, the piece checks, the links, the frozen 1,640-key population, the reading against G2 and
D160; no budget activity).

| arm | class | valid | screen | booked flags | first flag (d) | flags' depth | flags' terminal limitation |
|---|---|---|---|---|---|---|---|
| A3 | decisive | yes | — | 39 | 0.3015 | all 2 | 39 capture |
| A4 | complete | yes | pass | 0 | — | — | — |
| A2 | complete | yes | pass | 0 | — | — | — |
| A1 | decisive | yes | — | 169 | 0.0534 | all 2 | 168 capture, 1 head |

Every flagged attempt used all 32 evaluations; no flag contradicts its residuals.

**The continuations** (attempts whose eighth evaluation did not converge and continued):

| arm | continued | median evaluations | used all 32 | committed before 32 | discarded (refined) |
|---|---|---|---|---|---|
| A3 | 155 | 32 | 96 | 59 | 54 |
| A2 | 22 | 13 | 6 | 16 | 6 |
| A1 | 521 | 32 | 342 | 179 | 173 |

A2's median is 13 (the evaluation counts 10×6, 11×4, 12×1, 14×4, 23×1, 32×6). *[Corrected 2026-12-13 on Codex's landed review, finding 10.]*

**A3's drywell** (the registered report, supplied post hoc in the correction record): at the terminal evaluation of each continued or
flagged attempt the drywell's midpoint fill is 1.0 for all 39 flagged attempts and for 151 of the 155 continued ones (minimum 0.078). *[Corrected 2026-12-13 on Codex's landed review, finding 8.]*

**P5's inputs:** A2 has 6 refinement events over its complete run (G3: 24); A3 has 7 starting before 314,793 base units (G3: 13) and 54
in all; both counts reconcile with the refine logs.

## 4. The predictions

| | prediction | inputs | score |
|---|---|---|---|
| P1 | A0a and A0b pass | both pass | **hit** |
| P2 | A3 reaches its end with no booked flag and passes S1–S5 | 39 booked flags; stopped at 0.4374 d | **miss** |
| P3 | A4 and A2 pass S1–S5 | both complete and pass | **hit** |
| P4 | A1 fails S1–S5 | 169 booked flags (decisive) | **hit** (basis not confirmed, §0) |
| P5 | A2 and A3 have fewer refinement events than under G3 | 6 < 24; 7 < 13 | **hit** |

## 5. The build

As the prereg's §13: tests first, no test corrected after its code. The dry checks before B found two comparator defects (tuple-keyed
checkpoints; ParFlow's timing table), fixed tests first. B passed at its first launch.

## 6. Deviations and my errors

- **SA's proceed table (my error).** For arms in the "decisive" class my SA passed no screen object to W4b-3's `sa_table`, which reads a
  missing screen as "not run (allowance)". The table therefore says V8 and V4 "not run (allowance)". The correct reading is "not run
  (screen)": V8 is blocked by A1's booked flags, V4 by A3's (and by its two wet-clay references). The predictions and scores do not use
  the table. SA is written once; this record corrects the label.
- **A latent reader defect (mine).** `outcome_class` compares the run record's `stopped` as a string, but the ladder records a dict
  (`{'reason': ..., 't': ..., 'chunk': ..., 'flagged': ...}`). On these runs the decisive-flag branch decided A3 and A1 before it; A1's
  disk stop would have read "censored" by the end-not-reached branch either way. No class changed. My tests used strings.
- **The disk.** A1 stopped on the 20 GB chunk-end rule. The stop leaves A1's end (1.1 d) unread; its 169 booked flags before the stop
  decide its reading. 15 GB are free; any further run needs space first (Arik's call on what to remove).
- **No deviation was logged.** The run followed the registered order and calls, but not every registered safeguard or output: the
  per-attempt drywell report (§3, supplied post hoc), the sealing of launch records, gate inputs and B, the membership check of the
  inventory, the assertion of traced inputs and parts of §12-2's evidence rules fell short (§9). None changes a reading. *[Corrected 2026-12-13 on Codex's landed review, finding 8.]*

## 7. What this does not establish

- **Why the capture residual's tail stays above its tolerance.** A3's flagged quarters end 1.0–4.6 tolerances above 1e-7 m³ and A1's
  later flags 2.6–11.5; this record does not show whether that is a floor, a precision limit of the books, or a slow contraction that
  more evaluations would finish. *[Corrected 2026-12-13 on Codex's landed review, finding 1.]*
- **A1's late behaviour.** A1 ran 0.6848 of 1.1 d; its 169 flags span 0.0534–0.6806 d.
- **G4's cost and reach.** The continued attempts used up to four times the evaluations; refinement fell, but whether a budget, a
  tolerance or a different capture delivery would complete A3 is untested.
- **The physics.** A converged chunk is a numerical result, not a validation of the contact pathways or the storage law.
- **L1 only**, these constructions, initial states and forcing.

## 8. Next

Codex's landed review, its integration, then Arik's call. The open lines: (1) the capture residual's unresolved tail under 32
evaluations (A3 near 1e-7 m³, A1 further above): a diagnostic of whether it has a floor, before any further budget; *[Corrected 2026-12-13 on Codex's landed review, finding 1.]* (2) the capture tolerance against the volumes it
books; (3) the disk: about 15 GB are free; a further run needs space first.

## 9. Codex's landed review, integrated (2026-12-13)

**The review:** `validation/sanity/W4b-3e_landed_critical_review__2026-12-13.md` (untracked; sha256 `4a1db9f2568ca6fd...`; re-read from
disk at integration). **Verdict: "Accept with corrections"** -- the archives reproduce all five scores; the record misstated A1's
residual scale and SA's blocking reasons, and several registered safeguards were incomplete. Its checks: 3,185,899 files rehashed with no
discrepancy and the inventory's membership regenerated exactly (767,483); N32 (758 files, 71 keys, 9 evaluations, 2 checkpoints) and N0
(676, 71, 8, 2, its ancestry) not vacuous; A0a's identity over 309 records, 81 checkpoints and 701 stream events, A0b's 1,640 keys; all
1,114 commits joined with no contradiction; the continuation counts; P5's boundary rule. **No reading or score changes.**

| finding | what | disposition |
|---|---|---|
| 1 [P1] | A1's residual scale and failure explanation given as A3's | §0, §7, §8 corrected from the correction record (A1's first flag head-limited; its 168 later flags 2.6–11.5 tolerances, capture-limited already at eight; P4 not a mechanism test; "tail", not "floor"; P5's horizons) |
| 2 [P1] | SA's proceed table: "allowance", A1/A3 as not attempted | fixed tests first (`1859d9a`, `3593a9a`: `sa_screens`); the post hoc correction record (`4ca0c5d`, `4d45504`; sha256 `dc1a9bdd...`, sealed) reads V8 "not run (screen)" failing A1, V4 failing A3 with its two references, nothing unattempted; SA itself stays sealed |
| 3 [P2] | the manifest did not check the inventory's membership; mandatory files depended on discovery; the route tests outside the closure | fixed for reuse (`membership_check` at every binding, `mandatory_files`, the closure); no drift was found |
| 4 [P2] | launch records, staged gate inputs, B and Bpre unsealed; B's gates not verified on use | fixed for reuse (seals and their verification); the landed records hash as recorded |
| 5 [P2] | traced inputs recorded, not asserted | fixed for reuse (`assert_traced` against the frozen manifest, refusing before a reading is saved); the landed membership reproduces (2,094,517 SA input digests) |
| 6 [P2] | the decisive-flag reader skipped orphan commits; the stop dict; a model failure without evidence; no stop on invalid evidence; disk refusals unsealed | fixed for reuse; on the landed archives every commit joins with no contradiction |
| 7 [P2] | the replay helper could pass on empty inputs | fixed for reuse (core files, populated stream, the registered schema); the landed gates were not vacuous |
| 8 [P2] | A3's per-attempt drywell report missing | supplied post hoc in the correction record (§3); §6 narrowed |
| 9 [P2] | the mock test compared 12 with 32; route cases missing | E4c (8 against 32 under the refine policy, bit for bit) and the route cases (a contradictory flag stops the chain; an unflagged endpoint after a flag; a control's failure) added (`1859d9a`); E4's limit was not the registered one |
| 10 [P2] | A2's median 13, not 14 | §3 corrected |
| 11 [P3] | labels and units | §1 corrected (GiB; SA's reader interval; the estimate's source); the prereg's §13 root breakdown omitted 19 files (`w4b2c` 2, `w4b2j` 3, `w4b2n` 4, `w4b2q` 2, `w4b2s` 3, `w4b2w` 1, `w4b2z` 4), all in the manifest |

**Tests after the integration (exit 0):** `test_w4b3e.py`, `test_w4b3e_route.py` (the fixture freezes a consistent mandatory set: a
fixture correction after the code), `test_w4b3e_review.py`, `test_w4b3e_coupler.py::test_E4c`.

## 10. Next

Arik's call. The open lines are §8's: (1) the capture residual's unresolved tail (A3 within a few tolerances, A1's later flags further
above): a diagnostic of whether it has a floor before any further budget; (2) the capture tolerance against the volumes it books;
(3) disk space before any further run (about 15 GiB free).
