# W4b-3 — the transfer rungs V8 and V4 on G2r, a screen first: the record

**Date:** 2026-12-01 (attempt 1 ran on 2026-11-30, attempt 2 on 2026-12-01). **Prereg:**
`docs/plans/2026-11-23-W4b-3-transfer-rungs-prereg.md` (draft `1d84cb1`; amended §11 `5b4f287` and §12 `18a0b4d` on two Codex prereg
reviews; build readings §13 `440a410`; deviations §14-1 `965234d` and §14-2 `941d1d7`). **Build:** tests and code from `87edbdb` to
`2213791` (T1–T10, the meters, the T9 fixture `3aabed6`). **§14-1 (attempt 2):** tests `9761eaa`, code `3714ae6`. **§14-2 (post hoc):**
tests `2dd1067`, code `ea3527c`. **Archives:** attempt 2 `~/parflow-runs/w4b3_a2/` (every registered and post hoc reading); attempt 1
`~/parflow-runs/w4b3/` (reported only). **References, read only:** G2 (`~/parflow-runs/w4b2g/G2/`), D160 (`~/parflow-runs/w4b2d/`), and
the W4b-2 reference archives that A-R reruns.

**Power.** Every native run, meter, reference chain and stage of both attempts launched on AC. Each launch command held its own
`pmset` gate. Every run and chain record holds the power at both ends: all AC. The sequence logs hold the `pmset` line of every launch
from B to SA and of PH, SA2, E2 and S2. The registered E and S launched from a gated command of mine that wrote no log line, so for them
the AC launch is my report, not an archived fact. The E2 and S2 records hold no power field; their evidence is the gated command and its
line in `sequence.log`. *[Corrected 2026-12-01 on Codex's landed review, finding 9.]*

## 0. The result

- **Neither rung proceeds. W4b-3 is not PASS, and no stage B run is allowed.** V8 and V4 are both "not run (screen)", in the registered
  SA and in the post hoc SA2.
  - **V8:** A1 (V8 open) did not reach its end. Three of its 20 committed chunks are flagged: chunks 15, 16 and 19, which start at
    0.0495, 0.0526 and 0.0619 d. Then the host stopped with "Time increment is too small; solver has failed" in chunk 20, which starts
    at 0.0649 d. All of this is before V8's first filling (t_fill 0.075 d). *[Corrected 2026-12-01 on Codex's landed review, finding 1.]* My first report said "no flag": my own
    check of the stream looked for the flag in the wrong field (§8).
  - **V4:** A2 (RC loam dry) stopped at 0.184 d after three flagged chunks in a row (stop_flagged 3). A3 (RC clay dry) stopped the same
    way at 0.310 d, after 8 flagged chunks, and it also fails M47's carry bound (S4). The V4 window is 0.9 d.
  - **A4 (FO loam dry) passes S1–S5 with no flag.** It reached 0.9 d in 189 chunks.
- **A0, registered: "fail". Post hoc (§14-2): "pass".** The registered failure comes from two of my reader defects, not from the run.
  With the readers repaired, A0a equals G2 on all seven parts of the frozen common schema (§12-1's exemptions; §3). *[Corrected 2026-12-01 on Codex's landed review, finding 8.]* A0b passes in both readings: its largest departure from
  G2 is 0.40 b, and against D160 it reaches 2.44 b with 109 items above b. The thresholds are 2.6066 b and 109.
- **The references:** 8 of the 10 chains complete, and each of these 8 stands at ResidualTol 1e-7. The two wet-clay chains (RC clay wet,
  FO clay wet) did not complete. Their tightened storm phase stopped with "Time step failed" at 0.287 d and 0.496 d.
- **The predictions, registered:** P1 miss, P2 hit, P3 miss, P4 miss, P5 unscored, P6 hit. The registered E crashed and wrote no record,
  so the registered S did not run and P7 and P8 have no registered score. **Post hoc (S2):** P1 hit, P2 hit, P3 miss, P4 miss,
  P5 unscored, P6 hit, P7 unscored, P8 unscored. **P4 is a hit in both readings, by the archive:** A1 flags from 0.0495 d and A3 from
  0.111 d, both before their t_fill. SA and SA2 score it "miss" because their reader reads flags only from `coupled.npz`, which A1 does
  not have, and it turns the missing reading into "no flag" (my reader defect; §7, §11). SA, SA2 and S2 stay as written. *[Corrected 2026-12-01 on Codex's landed review, finding 1.]*
- **What this shows (a screen, not a diagnosis):** these four registered runs, on G2r at L1, with their constructions, initial states and
  forcing. A2 and A3 stopped under the flag rule (three flagged chunks in a row). A1 flagged three chunks and then stopped on a host
  failure (its time step fell below the minimum). A flag is the coupling iteration reaching its 8-iteration limit; no chunk was halved
  (`on_limit` "flag" ends the retry loop, so `max_halvings` 2 is inactive). This does not show a general infeasibility of G2r, and this
  package does not locate the cause (§9). *[Corrected 2026-12-01 on Codex's landed review, finding 8.]*

## 1. What ran

**Attempt 2** (`~/parflow-runs/w4b3_a2/`, all on AC, 2026-12-01):

| stage | started | outcome | chunks | wall (s) |
|---|---|---|---|---|
| B | 08:19 | all pass: package 164, network 1,458 (2 expected failures, `xfail`), cases 207; manifest 77 source files | — | 9,224 |
| A0a | 10:53 | ran; reached the FO window's end; no flag; M40 reconciled (3,040) | 80 | 1,411 |
| M2 A0a | 11:19 | 160 of 160 pieces; I1, I2 pass | — | 100 |
| A0b | 11:22 | ran; no flag; M40 reconciled (3,002) | 79 | 1,382 |
| M2 A0b | 11:47 | 158 of 158; I1, I2 pass | — | 105 |
| A4 (FO loam dry) | 11:51 | ran to 0.9 d; control identity true | 189 | 2,587 |
| M2 A4 | 12:36 | 378 of 378; I1, I2 pass | — | 245 |
| A2 (RC loam dry) | 12:42 | stopped "flagged" at 0.184 d (chunk 52) | 53 | 1,392 |
| A3 (RC clay dry) | 13:07 | stopped "flagged" at 0.310 d (chunk 92) | 93 | 2,014 |
| A1 (V8 open) | 13:43 | ran (infeasible): `SystemExit: 1`, a ParFlow abort; chunks 15, 16, 19 flagged | 20 committed | 782 |
| A-R, 10 chains | 13:59 | 8 complete and standing; 2 incomplete | — | 6,431 |
| SA | 16:01 | written (§3–§6) | — | — |
| E | 16:07 | crashed in its save (§8); no record | — | — |
| S | 16:07 | refused: E has not run | — | — |
| PH | 18:22 | all pass (§8) | — | — |
| SA2, E2, S2 | 18:28 | written | — | — |

Stage A used 16,586 s (4.6 h) of its 30 h allowance. The walls above are the coupled run with its matched control, where it has one.

**Attempt 1** (`~/parflow-runs/w4b3/`, 2026-11-30, all on AC): B passed at `440a410`. A0a, A0b, A4 and their meters ran, with the same
chunk counts as attempt 2. A2's run ended, then the child crashed while it built A2's record (prereg §14-1). A3 refused, and the sequence
stopped (§8). Attempt 1's native time (about 1.9 h) is not counted in attempt 2's allowance. Its records stay as written.

## 2. The build

The build ran tests first (T1–T10, the meter tests TM1–4), then the code, then §13's build readings at B. B passed in both attempts.
§13-3 marks five interpretations for this review. Three were used in stage A:

- **Item 7, "infeasible" against "crash":** A1's ParFlow abort (`SystemExit` from pftools) was recorded as "infeasible". S1 fails, and
  the sequence continued to the reference chains. Under the other reading, A1 would have stopped stage A for Arik's call.
- **Item 3, A0a's stream exemption of `wall_cap_s`:** A0a's stream part passes with it (701 lines compared).
- **Item 5, A0b's gates without W4b-2g's I1:** A0b is "accepted" on the other gates.

Items 8 and 9 (R_RC > R_FO combined; V8's books per criterion) were not used, because no rung reached stage B.

## 3. A0

**A0a, registered (SA): "fail".** Four of seven parts pass: records (309), series (69), checkpoints (81), stream (701). Three fail:
natives and logs (0 compared), and the meter (`no_solve` unequal). All three failures are my reader defects (prereg §14-2):

1. The natives and logs readers take deck names from `w4b2n._DECK`, which has no piece label. Every M49 deck has one (`c0000p0a0`). So
   both readers found 0 of the 639 decks on both sides, and failed on the empty set.
2. W4b-2g's meter identity removes `no_solve` from the new record only. G2's record has the field, so the comparison reported it as
   unequal. The two values are equal (`{n: 0, all_ok: true, uses: []}`).

**A0a, post hoc (SA2): "pass".** With the piece-aware deck names and `no_solve` checked and exempt on both sides, every part passes:
natives 639 (each deck and press byte-equal), logs 639 (each step table equal), meter (record and arrays equal), and the four parts above
unchanged. The link (19 cells, 80 chunks), the cap check, the controls audit (160 decks, 3,040 marches, the cap offset 0.0) and the meter
link (largest difference 2.2e-19 m³) pass in both readings. A0a's run equals G2's on the frozen common schema. *[Corrected 2026-12-01 on Codex's landed review, finding 8.]*

**A0b (both readings): "pass", accepted.** Its own-schedule acceptance (A5′ carry-aware), the piece checks, the link and the meter link
pass. On the frozen 1,640 OBS keys (all read):
- the departure from G2: largest 0.4008 b at depth row 0, t = 0.25 d; 0 items above b;
- no deterioration against D160: largest 2.4376 b at depth row 8, t = 0.29165 d; 109 items above b. The thresholds are G2's own
  2.606604 b and 109.

A0b's schedule differs from C_id's at 6 chunks from chunk 62 on (79 chunks against 80). The dense kinds are not read (§11-2).

## 4. The screens (S1–S5)

| arm | S1 end | S2 flags | S3 books, closure, C_sub, G-M26, control | S4 M47, M49, drywell | S5 gap | screen |
|---|---|---|---|---|---|---|
| A4 FO loam dry | pass (0.9 d) | pass (0) | pass: books −7.1e-5 m³ (tol 1.34e-2); closure −1.5e-12 m³; control books −9.0e-5 m³, identity, complete | pass | pass (6.5e-15) | **pass** |
| A2 RC loam dry | fail (0.184 d) | fail: 44, 50, 51, 52 | fail: the 0–0.9 d window is not reached; closure 8e-17 m³; control passes | pass (drywell residual 9e-17 m³) | pass (3.1e-14) | **fail** |
| A3 RC clay dry | fail (0.310 d) | fail: 32, 41, 44, 54, 72, 90, 91, 92 | fail: the window is not reached; closure 3e-16 m³; control passes | **fail: M47** | pass (2.3e-15) | **fail** |
| A1 V8 open | fail (abort, 0.065 d) | not read by SA; **fail by the stream: 15, 16, 19** | not read (no `coupled.npz`) | not read | not read | **fail** |

**Where the flags start:**
- A2's flagged chunks start at 0.153, 0.174, 0.177 and 0.181 d.
- A3's start at 0.111, 0.142, 0.153, 0.187, 0.246, 0.301, 0.304 and 0.307 d.
- A1's committed stream holds flagged chunks 15, 16 and 19 (start 0.0495, 0.0526, 0.0619 d). *[Corrected 2026-12-01 on Codex's landed review, finding 1.]*
- So A3 flags long before its reference's t_fill (0.27 d), and A1 before its t_fill (0.075 d). A flag is the coupling iteration reaching
  its limit (8 iterations, `on_limit` "flag"). No chunk of A2 or A3 was halved: `on_limit` "flag" ends the retry loop, so `max_halvings` 2
  is inactive. *[Corrected 2026-12-01 on Codex's landed review, finding 8.]*

**A3's M47 failure.** The carry reaches −3.15e-6 m³ against a bound of −1e-7 m³, on segment 1. The largest final carry in magnitude is
1.31e-6 m³ (segment 4, negative); the final carries sum to −7.41e-7 m³. *[Corrected 2026-12-01 on Codex's landed review, finding 9.]* The
largest carries are on segments 0–4. The recurrence and the totals close (0.0 and 1.1e-16 m³).

**Reported, not gated:**
- the pond peaks are 0.0064 m (A4), 0.0045 m (A2) and 0.0072 m (A3), against 0.065 m;
- no rejected chunks and no trips;
- the drywell peaks at 0.0131 m³ (A2) and 0.0517 m³ (A3); the drywell's V_max is 0.0517 m³, so A3's drywell filled;
- the coupled wall is 25.5 s per chunk (A2) and 20.9 s per chunk (A3).

## 5. The references (A-R, ResidualTol 1e-6 → 1e-7)

| reference | complete | q at 1e-6 (local) | q at 1e-7 | change | tolerance | stands |
|---|---|---|---|---|---|---|
| V8 open: ratio | yes | 1.22252 | 1.22220 | 3.2e-4 | 0.0492 | yes |
| V8 open: S_eq | yes | 0.987020 | 0.987020 | 2.5e-7 | 0.00233 | yes |
| V8 blocked: gain | yes | 0.016594 | 0.016672 | 7.8e-5 | 0.0111 | yes |
| RC loam dry: R (m³) | yes | 3.42911 | 3.42829 | 8.2e-4 | 0.0445 | yes |
| RC loam wet | yes | 3.39222 | 3.39158 | 6.4e-4 | 0.0445 | yes |
| RC clay dry | yes | 2.77057 | 2.77004 | 5.4e-4 | 0.1720 | yes |
| RC clay wet | **no**: the storm phase stopped at 0.287 d | 2.25388 | — | — | — | not read |
| FO loam dry | yes | 2.64097 | 2.62609 | 1.49e-2 | 0.2624 | yes |
| FO loam wet | yes | 2.47398 | 2.46117 | 1.28e-2 | 0.3060 | yes |
| FO clay dry | yes | 1.87333 | 1.86985 | 3.5e-3 | 0.2991 | yes |
| FO clay wet | **no**: the storm phase stopped at 0.496 d | 1.47634 | — | — | — | not read |

The two incomplete chains exited with code 0. ParFlow printed "Error: Time step failed" and stopped before its stop time. With the
tightened tolerance, the wet-clay storms did not run to their end. The local values of these two references are unchanged, but they
are not tested at 1e-7.

**The tightened tuples** (reported): the references' own values at 1e-7 satisfy V8's three criteria (the ratio, S_eq and the blocked
gain). For V4, R_RC > R_FO holds in clay dry, loam dry and loam wet, and the loam criterion's value is 0.0108 (its limit 0.05). The clay
wet case and the clay criterion are not read.

## 6. The decision

| | registered (SA) | post hoc (SA2) |
|---|---|---|
| A0 | fail (A0a; my reader defects) | pass |
| V8 | not run (screen): A0, A1 | not run (screen): A1 |
| V4 | not run (screen): A0, A2, A3; references not standing: RC clay wet, FO clay wet | not run (screen): A2, A3; the same references |
| E | crashed, no record | E2: every criterion "not run (screen)"; the package "not PASS" |

The post hoc reading changes A0 and P1 only. The decision is the same in both: no rung proceeds.

## 7. The predictions

| | prediction | registered | post hoc | note |
|---|---|---|---|---|
| P1 | A0a and A0b pass | miss | hit | the registered miss is my reader defects (§3) |
| P2 | A4 passes S1–S5 | hit | hit | |
| P3 | A2 passes and costs ≤ 40 s per chunk | miss | miss | 25.5 s per chunk, but the screen fails |
| P4 | A1 and A3 each flag a chunk before t_fill | miss (as written) | miss (as written) | **hit by the archive in both:** A1 flags at 0.0495 d, A3 at 0.111 d; the written "miss" is my reader defect *[Corrected 2026-12-01 on Codex's landed review, finding 1.]* |
| P5 | all eight V4 references stand | unscored | unscored | two chains are incomplete |
| P6 | both V8 references stand | hit | hit | |
| P7 | V8: the ratio passes and S_eq fails at both levels | — | unscored | V8 not run |
| P8 | all three V4 criteria pass at both levels | — | unscored | V4 not run |

~~P4's prediction about A1 was wrong in kind.~~ A1 flagged before t_fill, as P4 predicted, and then its host failed. *[Corrected 2026-12-01 on Codex's landed review, finding 1.]*

## 8. Deviations and my errors

1. **§14-1, the M40 reader on RC (attempt 1).** W4b-2i's checkpoint reader reads the step counters of every sub-model. RC's drywell is a
   PlanarStack without them, so attempt 1's A2 record crashed. No test ran the child's readers on an RC checkpoint. **Repair:** a W4b-3
   reader that treats a counter-less state as absent; the reconciliation unchanged (T11a–c). **Cost:** a second B and a full rerun of
   stage A (attempt 2), about 5 h.
2. **§14-2 (1), the deck names.** A0a's natives and logs readers did not accept M49's piece label (§3). No build reading ran A0a's
   identity on a pieced archive. On G2 against itself, it would have shown 0 compared.
3. **§14-2 (2), the meter's `no_solve`.** I applied W4b-2g §11-3 to a reference that has the field. §13-3 item 4 said the rule applied
   "unchanged". It did not fit the new reference.
4. **§14-2 (3), E's record.** E stored dictionaries with tuple keys. JSON cannot write them, so E failed on every path. No test ran E's
   save to the end.
5. **The post hoc binding (PH) did not rerun the network suite.** Its sources are B's by their hashes: only the driver, its tests and the
   prereg differ from B. B's network result (1,458 passed) applies to them. The package tests (174) and the cases suite (207) ran again
   and passed.

6. **P4's flag reader (found by the landed review).** SA's `early_flag` reads flags only from `coupled.npz`. A1 has none, and SA turns the
   missing reading into "no flag" with `read=True`. So SA and SA2 score P4 "miss", but the archive gives a hit (A1 flags 15, 16, 19).
   The same gap leaves A1's S2 "not read" although the stream shows its flags. *[Added 2026-12-01 on Codex's landed review, finding 1.]*
7. **My verification error.** Before I wrote the record, I checked A1's stream for flags in each event's `fields`. The flag is a top-level
   key of `chunk_commit`. My check found nothing, and I reported "no flag" to Arik and in this record. *[Added 2026-12-01 on Codex's landed review, finding 1.]*

All six defects are in my readers and stage code. None changed a native run, a meter or a reference chain. The registered records
stay as written. SA2, E2 and S2 stand beside them.

## 9. What this does not establish

- **The cause of the RC flags or of V8's host abort.** The screen reads that they occur, and when. It does not separate the coupling
  iteration, the host's nonlinear solve, the drywell's filling (A3's drywell reached V_max) and the step controls.
- **That G2r fails on V4 or V8 at L2.** Stage B did not run. A finer level can behave differently. No criterion of V4 or V8 was read
  on G2r.
- **Whether the wet-clay references stand.** Their tightened chains did not complete. This does not show that the references are wrong.
- **A clay transfer result.** A3 fails, and the W4b-1d clay limitations still apply (prereg §9).
- **Anything beyond the FO window for G2r's accuracy.** A0 ties G2r to G2 on the FO window only, and A4 passes the screen on FO loam
  dry only.
- **Accuracy at all.** A0 is identity and endpoint continuity with G2, and G2 is not converged (W4b-2g record §13). The books and the
  closures are conservation checks, not bounds on an observable's error. A-R is one tolerance perturbation of each reference, not a
  convergence result. *[Added 2026-12-01 on Codex's landed review, finding 8.]*

## 10. Next

This is Arik's call after Codex's landed review. The record gives three directions; I do not choose between them here:

- a bounded diagnostic of A2's first flag (chunk 44 at 0.153 d) and of A1's host abort (chunk 20), on the archives first;
- the sparse-mode closure and W5 (the approved parallel track). A4 screens one FO construction only (FO loam dry, L1, its forcing);
  A0 ties G2r to G2 on the FO window only, and G2 itself is not converged. *[Corrected 2026-12-01 on Codex's landed review, finding 8.]*
- a stage-B-only rerun is not allowed by the prereg (the whole-rung rule), so any V4 or V8 reading on G2r needs a new registration.

**The carry-forward list for any later package that reads M49 archives or this driver:**
- deck names carry the piece label (`a0a_natives` / `_DECK_P`);
- a sub-model state can lack the step counters (`m40_of`);
- a reference record can hold `no_solve`;
- every record key must be a string (`_skeys`).

## 11. Codex's landed review, integrated (2026-12-01)

**The review:** `validation/sanity/W4b-3_landed_critical_review__2026-12-01.md` (untracked; sha256 a4b5d744...; read again from disk at
integration). **Verdict:** "Accept with corrections — the no-proceed decision reproduces, but A1 has three committed early flags, making P4 a
hit, and the binding and completeness claims require correction." Codex reproduced A0 (both readings), the screens, all ten reference
baselines and the eight completed tightened readings, the allowance use (16,586 s) and the registered/post hoc separation.

**The findings and what I did** (fixes tests first: T13a–h `f7368d1`, code `46de4f8`; `test_w4b3.py` 182 pass, the cases suite 207):

1. **[P1] A1 flagged before its abort; P4 is a hit.** Accepted. A1's stream holds committed flagged chunks 15, 16 and 19 (0.0495–0.0649 d).
   The record is corrected in §0, §4, §7 and §8 (my reader defect and my own check's error). SA, SA2 and S2 stay as written. **Code:**
   `stream_flags` and `early_flag_of` read a run without `coupled.npz` from its committed stream; an unknown reading is `None`, and P4 is
   then unscored. `run_evidence` reports the stream's flags for such a run, so A1's S2 is a demonstrated failure.
2. **[P2] The binding is incomplete; S2 had no binding check.** Accepted. **Code:** each reading (SA, E, and their post hoc forms) records
   every file it opens, with its sha256 (`traced_inputs`, `digests`). E records SA's digest; S checks that digest against the SA file, and
   records SA's and E's digests. S and S2 check the manifest (or PH) at entry. Every reading fails closed: no record is saved when its exit
   check fails. **Not done:** B's and PH's manifests still list the source closure and the comparators only. The run archive is bound by
   the readings' traced digests, prospectively. The 80 H32p decks that the inherited readers open stay outside the comparator manifest;
   the tracer now records them in any new reading. **So §14-2's "bound to PH" means PH's listed files only.** SA2, E2 and S2 were written
   before this fix and hold no input digests.
3. **[P2] The repaired native identity accepted a matching incomplete set.** Accepted. **Code:** `a0a_natives` and `a0a_logs` require the
   native run count that both records hold (639). A press missing on both sides counts against the recorded failures (0). **Re-check
   (read only):** A0a against G2: 639 decks and 639 step tables equal, no press missing.
4. **[P2] The M40 repair was too broad.** Accepted. **Code:** a counter-less state is admitted only when it has the PlanarStack signature,
   its segment is a drywell (the archive's `dw:` parts), and its whole M40 row (booked and proposal, every field, both models) is NaN. A
   partial counter set fails. **Re-check:** A2 and A3 pass with segment 20 uninstrumented (2,120 and 3,720 checks); A4 has none (7,182).
5. **[P2] Two completeness gates checked only the supplied subset.** Accepted. **Code:** C_sub needs every chunk's row; the meter link
   needs exactly the M49 records' (chunk, piece) pairs and the same number of metered pieces. **Re-check:** the populations are exact:
   160, 158 and 378 pieces on A0a, A0b and A4.
6. **[P2] "Infeasible" was broader than the evidence.** Accepted. **Code:** `classify_failure`: a RuntimeError is "infeasible" only
   with a sub-model or host failure message ("dt collapse", "step collapse", "stalled on every ladder rung"); pftools' integer abort only
   with a ParFlow solver-failure line in the last chunk's native output; anything else is a crash. **Re-check:** A1 is "infeasible",
   chunk 20, from four failure lines ("Time step failed" three times, "Time increment is too small" once).
7. **[P2] Window quantities without coverage.** Accepted. SA and SA2 report the gap "0–0.9 d" as 0.0504 m³ for A2 and 0.0210 m³ for A3:
   partial-run sums under a full-window label. They are not used in any gate. **Code:** an unreached window reports no value and gives
   its covered interval; an uncovered event budget is unread; the budgets are labelled "network terms only". The rain, runoff and host
   storage terms of §11-3 are not added; the report is narrower than §11-3 asked, and I disclose it here.
8. **[P2] Overstatements.** Accepted. Corrected in §0, §3, §4 and §10: zero halvings (`on_limit` "flag" ends the retry loop); the runs
   stopped under the flag rule or a host failure, not a general infeasibility; A4 screens one FO construction; A0 is equality on the frozen
   common schema, not accuracy; §9 adds the prereg's limits.
9. **[P3] Precision.** Accepted. Corrected: A3's final carry statistic; the network suite's two expected failures; the power evidence of
   the registered E and S (my report only).

**The decision does not change.** With every correction, V8 and V4 are "not run (screen)" and no stage B run is allowed. The corrected
prediction scores: P1 miss as written (post hoc hit), P2 hit, P3 miss, **P4 hit**, P5 unscored, P6 hit, P7 and P8 unscored.

**The integration is complete (2026-12-01).** Next: Arik's call (§10).

## 12. Closed (2026-12-01)

**Arik's call (2026-12-01): "Flag diagnostic".** W4b-3 closes with its decision: V8 and V4 are "not run (screen)" on G2r, and no stage B
run was made. G2r stays the coarse-run configuration for the FO window, which A0 ties to G2. A4 screens it on FO loam dry only. The RC and
V8 failures are open. The next package is a bounded diagnostic, archive first, of A2's first flags (chunk 44 at 0.153 d, then 50–52), of
A3's (from chunk 32 at 0.111 d) and of A1's flags and host abort (chunks 15, 16, 19, then 20). It separates the coupling iteration's
limit, the host solve, the drywell filling and the step controls. It replays single chunks only where the archives cannot answer.

**Carried forward:** §10's list (piece-named decks, uninstrumented drywell states, a reference's `no_solve`, string keys) and §11's open
items: the B-time manifest lists the source and the comparators only (the readings' traced digests bind the rest); the event budgets lack
the rain, runoff and host-storage terms.
