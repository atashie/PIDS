# W4b-3e pre-registration — a larger coupled budget under G3 (G4), then W4b-3's screen again

**Date:** 2026-12-12, registered before any build or run of this package.

**Decision.** Arik, 2026-12-12: "Budget on a full A3 run". W4b-3d (record `validation/sanity/W4b-3d_capture_iteration__2026-12-12.md`
with its §11 integration) found that at A3's flagged quarters M47's capture gap decreases but eight evaluations are too few: replayed
from their archived starts, each lineage's first flagged quarter commits unflagged with `max_iter` 32 (BM) and stays flagged with the
relaxed delivery (BR). This package makes the larger budget part of the coarse call (G4), checks that it leaves G3 unchanged where no
attempt reaches eight evaluations, and repeats W4b-3's screen under G4 and, where it allows, W4b-3's stage B.

**Parents.**
- W4b-3b (prereg `docs/plans/2026-12-02-W4b-3b-refine-on-flag-prereg.md` with §11–§14; record `validation/sanity/W4b-3b_refine_on_flag__2026-12-06.md`
  with its §11 integration): G3, stage A (A0a, A0b, A4, A2, A3, A1 with their meters and controls), SA, stage B (V8 only), E, S, the
  driver `parflow/cases/w4b3b.py` and its repairs.
- W4b-3 (the screen S1–S5, the references, the proceed rule, stage B's criteria) and W4b-3-diag (gate I).
- W4b-3c (A1's flags head-limited; refinement to d* = 4 resolved A1 root 42) and W4b-3d (BM, the replay machinery, the carry-forward
  (j)–(o) as corrected by its landed review).

**Status:** DRAFT FOR REVIEW when committed (`750c6a4`). **Amended 2026-12-12** on Codex's prereg review (§11; "Amend before building"); where §11 and the text above differ, §11 governs. **Amended again 2026-12-12** on Codex's second prereg review (§12; "Amend again before building"); §12 governs over §11 and the text above. The order: this registration, a Codex prereg review, the amendments, Arik's call, the build
(tests first), B, stage A, SA, stage B (V8 only, where SA allows), E, S, the record, Codex's landed review, Arik's call.

## 0. What is known before this registration

- **W4b-3b under G3 (attempt 3):** A0a and A0b pass with zero G3 activity; A4 and A2 pass S1–S5 (A2 with 24 refinements, 44 of 213
  commits at depth > 0, no flag); A3 stops on flags at 0.3148 d (7 flagged depth-2 quarters, the drywell full at each); A1 stops on flags
  at 0.0780 d (5 flagged quarters). V8 and V4 read "not run (screen)"; V4 is also blocked by two wet-clay references that do not stand.
- **W4b-3c:** A3's late flags are capture-limited (heads converged); A1's are head-limited, on far-side channel components, and do not
  scale with the attempt length except root 42 (resolved by 16 sub-chunks).
- **W4b-3d:** at 6 of A3's 7 flagged quarters E falls by 0.41–0.97 per evaluation over the last three; one (111) rises once. Replayed
  from the roots' starts, BM (`max_iter` 32, G3-flag otherwise) commits unflagged at evaluations 9 (root 102), 10 (108) and 31 of 32 (114);
  root 114's tail decreases by about 3 % per evaluation near the tolerance. BR (ω = 0.5) stays flagged. Only the first flagged quarter of
  each lineage was replayed; the parents and the later quarters were not, and nothing after 0.3148 d has run.
- **Not known:** how G4 changes A3 before 0.3007 d (its refinements at 0.1111–0.2614 d resolve under G3), whether the parents of A3's
  late lineages converge at depth 0 within 32 evaluations, what A3 meets after 0.3148 d, and whether A1's head-limited flags converge
  with more evaluations.

## 1. The change

**G4** = G3 with `feedback["max_iter"]` 32 in place of 8. Nothing else changes: M47 (unrelaxed delivery), M49, M50 (`on_limit`
"refine", `max_refine` 2; an attempt that ends without converging after 32 evaluations refines, or is booked flagged at depth 2), M51,
the host tolerance, the adaptive rule, `stop_flagged` 3. M52 is not used (`capture_relax` absent).

**What the change can do:** an attempt that converges within eight evaluations is unchanged bit for bit; an attempt that reaches its
eighth without converging continues (up to 32) instead of refining or being booked flagged. Its later history (the chunk lengths, the
refinements, the flags) can then differ from G3's.

## 2. The build's gates

- **T (mock tests, before the code):** G4's call differs from G3's only in `max_iter` (8 → 32); on the pad and RC mocks a run whose
  attempts all converge within eight evaluations is bit for bit G3's (every committed series, record and chunk-start state); an attempt
  that reaches eight without converging continues and its records carry the continuation; refinement and the depth limit act at the
  32nd evaluation.
- **N32, native, at B (a gate):** G4-flag (G4 with `on_limit` "flag", as BM) on A3's quarter 104 from W4b-3d's projected start
  (`c0097`) equals W4b-3d's `BM_A3_102` on every object (records, series, rows, pieces, natives, the end state), the build reproducing
  the landed evidence.
- **N0, native, at B (a gate):** G3-flag on the same quarter equals W4b-3d's `B0_A3_102` on every object (the code since W4b-3d is inert
  at `max_iter` 8).

## 3. Stage A — W4b-3's screen under G4

W4b-3b's stage A as amended and integrated, with G4 in place of G3:
- **A0a:** G4 on C_id's schedule against G2, W4b-3's frozen-schema identity with the repaired readers. G2's FO run had no flag; if no
  attempt reaches eight evaluations, G4's activity is none and the identity must hold bit for bit.
- **A0b:** G4 on the adaptive rule against G2 and D160 on the frozen 1,640 keys, W4b-3's thresholds.
- **A4** (FO loam dry), **A2** (RC loam dry), **A3** (RC clay dry), **A1** (V8 open): S1–S5 as in W4b-3, each with its matched control.
  **A3 is the primary arm** (Arik's question); the others check that the change leaves passing arms passing and read A1.
- **Reported for every arm:** the attempts that continued past eight evaluations (their number, their evaluation counts, their
  limiters), the refinements and their depths, the booked flags, the caught aborts, the rung-4 runs; for A3 the drywell's fill at every
  continued or flagged attempt.
- **The references:** W4b-3's ten A-R chain records, reused by digest (as in W4b-3b).
- **SA:** W4b-3's whole-rung proceed table. V4 reads "not run (reference)" when its screens pass.

## 4. Stage B — V8 only

As in W4b-3b §4, under G4, only when SA lets V8 proceed. V4 is not run.

## 5. Predictions (registered; separate from the readings)

| | prediction | basis | scoring |
|---|---|---|---|
| P1 | A0a and A0b pass | G2's FO run has no flag; G3 had no activity there | hit if both pass; miss if either is read and fails; unscored if either is not read |
| P2 | A3 reaches its end with no booked flag and passes S1–S5 | W4b-3d's BM on the three first quarters | hit / miss; unscored if not read |
| P3 | A4 and A2 pass S1–S5 | they passed under G3; G4 only continues attempts | hit if both pass; miss if either is read and fails |
| P4 | A1 fails S1–S5 | its flags are head-limited and non-scaling (W4b-3c); the budget's evidence is capture-limited | hit if read and failing; miss if it passes |
| P5 | A2 and A3 each refine fewer intervals than under G3 (24 and 13) | attempts that flagged at eight continue instead | hit if both fewer; miss if either is not fewer; unscored if A3 does not reach 0.3148 d |

Each prediction is scored apart; a demonstrated counterexample is a miss before any "unscored".

## 6. What is built (tests first)

- **The call:** G4 (`g4_kw`) from G3's with `max_iter` 32; the mock tests of §2.
- **The driver** `parflow/cases/w4b3e.py`: W4b-3b's stages with G4, the reused references, N32 and N0 at B (W4b-3d's replay machinery
  and quarter gate), the reported continuations, and the carry-forwards: B's pytest temporary directories inside the archive and removed
  after their records; B refuses before the suites without the ParFlow executable (W4b-3d §14-1); the run seals and their verification
  on use; the fallback records sealed; the stream recovery of a flagged commit before the end (W4b-3d's landed review).
- **B:** the package's tests, the network suite and the cases suite; the source closure and the manifest; N32 and N0.

## 7. Order, costs and conduct

**Order:** B (tests, suites, N32, N0) → A0a → A0b → A4 → A2 → A3 → A1 → SA (stage A's record written once and committed) → B2 (the
stage B binding) → stage B (V8 only) → E → S → the record → Codex's landed review → Arik's call.

**Costs:** B about 3 h. Stage A under G3 took about 4.6 h with A3 and A1 stopping early; under G4, A3 may run to its end and attempts
may take up to four times as many evaluations: about 8–16 h. Stage B about 8 h. **Allowances:** stage A 24 h, stage B 20 h of native
runs; W4b-3's per-run caps scaled by four for the continued evaluations.

**Conduct:** as in W4b-3b §7 and W4b-3d: every launch gated on AC in its own command with `PARFLOW_DIR` set (a battery launch needs a
logged deviation and Arik's authorization); long jobs under `caffeinate -s -i`; tests before code; no closure edit during B, a run or a
test run; no commit between B and SA except deviations; deviations logged before the affected reading; a continuation after a failure
needs Arik's call; records written once; a fresh archive `~/parflow-runs/w4b3e/`; a Codex run awaited by its sentinel file.

## 8. Out of scope

- V4's stage B and the wet-clay references; any other change to G3 (the relaxation, the predictor, the depth limit, the host tolerance);
  a capture-only continuation (W4b-3d §9); root 114's slow tail and the first delivery's gap as studies of their own; adopting G4 as the
  coarse-run default (Arik's call after this package).

## 9. Limits (what this does not establish)

- **The budget's reach.** 32 is the value BM tested on three quarters, one of them converging at its 31st evaluation; a slower tail
  elsewhere books a flag or refines.
- **The physics.** A converged chunk is a numerical result, not a validation of the contact pathways or the storage law.
- **G2's accuracy** (A0 ties G4 to G2 on the FO window), **V4** (not run), **L1 and L2 only**, these constructions, initial states and
  forcing.

## 10. Deviations

None.

## 11. Amendments before the build (Codex's prereg review, 2026-12-12)

The review: `validation/sanity/W4b-3e_prereg_critical_review__2026-12-12.md` (untracked; sha256 889d51ed7573391f...; "Amend before
building"; 4 P1, 5 P2). Where this section and §0–§10 differ, this section governs. The review ran no model.

### 11-0 What I knew, stated in full (finding 6)

Added to §0, all known before the build:
- **W4b-3-diag's B1 already ran 32 evaluations** on three first flags under G2r (record `validation/sanity/W4b-3-diag_flags__2026-12-02.md`):
  A1 chunk 15 converged at evaluation 9, A2 chunk 44 at 10, and A3 chunk 32 (from 0.111104 d) stayed flagged after 32 with a terminal
  head residual of 11.13 and its capture converged. W4b-3b's §0 cited the A3 result; my §0 omitted all three. Under G3, refinement
  resolved A3's chunk 32.
- **The comparators (the review's archive counts):** under G3, A2 has 24 refinement events (splits at all depths) from 20 distinct
  refined roots over 0.9 d; A3 has 13 events from 9 roots up to its stop at 0.314793 d. The FO window: G2's run and W4b-3b's A0a have 80
  attempts and 309 evaluations, A0b 79 and 305, every attempt 3–5 evaluations; none reaches eight.
- **What the predictions can show:** P1 and A4's part of P3 are regression expectations; P2, P4 and P5 are forecasts with limited
  support. Head limitation and non-scaling with the interval (W4b-3c) do not establish that more evaluations fail (A1 chunk 15 converged
  at 9 under B1); P4 stands as registered with that limit stated. Choosing 32 comes from W4b-3d's BM: an outcome-informed design, not an
  independent finding.

### 11-1 A0a's projection and the activity gate (finding 1)

G4's call and both archived headers must carry `max_iter` 32 (asserted); the projection then sets that one field to G2's 8 before W4b-3's
frozen-schema identity, and keeps every exemption W4b-3b validated (the M50/M51 policy, the lineage fields, the checkpoint metadata, zero
M40 refine columns, the M44 differences, the legacy M49 exports). The newer exports and the realized controls are audited apart.
**Budget activity** is an attempt whose eighth evaluation does not converge and continues. A0a and A0b require none; any activity fails
the no-activity gate (A0's identity is then read as "fail"), never a reason for a new exemption.

### 11-2 N32 and N0, explicit replay contracts (finding 2)

- **The calls:** G4-flag and G3-flag are W4b-3c's `g3flag_kw` (on_limit "flag", `max_refine` removed, M51 kept, `capture_relax` absent)
  with `max_iter` 32 and 8; the start is W4b-3d's validated projected `c0097` for root 102; the schedule is quarter 104's length alone.
- **N32** compares the whole new replay with the archived `BM_A3_102`, **N0** with the archived `B0_A3_102` (W4b-3d attempt 2, sealed;
  their seals verified first). N0 also passes W4b-3d's quarter gate against W4b-3b's source (its ancestry).
- **Compared, all required on both sides:** every evaluation record (updates applied) and the stream's event sequence; every array and
  JSON entry of `coupled.npz` (the series, M40 booked, proposal and other work, M43, M49's book, the refine log, the ledgers, the host
  rows and piece rows booked and rejected, the work log); both checkpoints; the native inventory (decks, referenced inputs byte for byte,
  outputs by sha256, logs and step tables under the per-launch evidence contract). **Exempt only:** provenance, wall-time and path fields,
  enumerated in the build readings (§13) before B with a test each. Missing evidence, an unexpected field or an unexpected file fails.
- Both gates must pass before stage A. They anchor the build to the landed replays; they do not show that G4's refinement policy succeeds.

### 11-3 Outcomes, validity and scoring (finding 3)

Per arm, in this order: **the execution outcome** (reached its end; stopped on flags, three consecutive booked; an evidenced host abort,
W4b-3's `classify_failure` as corrected; censored by its deadline or the allowance; a disk stop; a crash, which stops stage A for Arik's
call); **the evidence validity** (the binding and seals verify; the readers' required fields present); **the screen** (S1–S5 read on
valid evidence only). A booked flagged commit already in the stream is recovered before any censoring or disk stop, and it is a valid
numerical failure. SA's proceed table treats every non-pass as blocking, as W4b-3's rule does; the predictions do not.
- **P1–P3:** a valid demonstrated counterexample (a failed identity; a booked flag, a stop on flags or an evidenced abort in a screened
  arm; a failed S1–S5 on a complete run) is a miss; all required successes on valid complete runs are a hit; otherwise unscored.
- **P4:** a valid numerical failure of A1 (a booked flag, a stop on flags, an evidenced abort, or S1–S5 failing on a complete run) is a
  hit; a complete A1 passing S1–S5 is a miss; otherwise (censored, a disk stop, invalid evidence) unscored.
- Missing evidence or a binding failure is never a counterexample.

### 11-4 P5's statistic and horizons (finding 4)

The statistic is the count of **refinement events** (splits at any depth, the refine log's entries). **A2:** over its full 0.9 d against
G3's 24; A2 must reach its end. **A3:** over the common prefix, refinement events of attempts that start before 0.314793 d (W4b-3b's
stop), against G3's 13; G4's later A3 refinements are reported apart. **Hit:** both counts fewer, with A2 complete and A3 past
0.314793 d. **Miss:** either count reaches its comparator (A2 ≥ 24 or A3's prefix ≥ 13), whatever the other arm's state. **Otherwise
unscored.** The schedule is not changed to create the boundary.

### 11-5 The equality's scope and the tests (finding 5)

"Unchanged bit for bit" means equal scientific outputs from identical starts, apart from the validated configuration, provenance and
timing fields; once an attempt continues past eight, the later history may differ. **T adds:** convergence at evaluation 8, at 9 and at
exactly 32 (committed without refinement); non-convergence at 32 (a refinement below the depth limit, a booked flag at it);
capture-only and head-only triggers; the depth and floor limits; the full rollback (drywell and host) at a refinement after a continued
attempt. **Counted from the committed, discarded and partial attempt streams and the durable work log** (not `feedback_iters_total`
alone): per continued attempt its head residual and capture mismatch at evaluation 8 and at its end, its evaluation count and its
disposition.

### 11-6 Order, caps and allowances; stage B cut (findings 7, 8)

- **Order:** B (tests, suites, N32, N0) → A0a → M A0a → A0b → M A0b → **A3** → A4 → M A4 → A2 → A1 → SA → S. A3 runs right after A0.
- **Caps:** each run's deadline is the smaller of its cap and the stage A allowance left: A0a and A0b 75 min each (no activity is
  expected; activity fails A0 anyway), A3 20 h, A4 12 h, A2 24 h, A1 8 h; the stage A allowance is 24 h, charged by launch wall time
  (the coupled run and its control), failed and killed launches included. N32 and N0 run inside B with 30 min each. The meters keep their
  inherited 30-min deadlines outside the allowance. The disk rule stays: 50 GB free at a launch, 20 GB at a chunk end. `stop_flagged`
  stays 3 consecutive booked flags (S2 fails on the first). The 8–16 h figure is an estimate, not a bound. A stopped run answers "G4 did
  not complete"; a censored run leaves completion unresolved.
- **Stage B is cut** from this package. A3 cannot unlock V8 (A1 controls V8's screen), and V4 stays reference-blocked whatever A3 reads.
  If A1 passes, V8's stage B is a candidate for a later package (Arik's call). E is not run; SA reports the proceed table.

### 11-7 The stage contract (finding 8)

- **A0a, A0b, A4:** each with its M2 meter and piece-link readings (W4b-3b's), the inherited 30-min meter deadlines; A0b's frozen
  1,640-key population and exact thresholds unchanged.
- **Every screened arm** (A3, A4, A2, A1) with a **fresh matched control** on its own realized G4 schedule (a featureless host run with
  the run's host tolerance, step fraction, restart split and abort-rung setting; no feedback); no G3 control output is reused.
- **S1–S5** unchanged; the references are W4b-3's ten A-R records reused by digest, with their comparator dependencies bound (§11-8).
- **S (the scorer):** this package's P1–P5 only (W4b-3b's P6b and the rest are not carried).
- **A3's result stands apart from SA:** P2 and the A3 report are this package's answer; SA's table is reported.

### 11-8 The production binding and the carry-forwards (finding 9)

- **A new driver** `parflow/cases/w4b3e.py` with its own child route (it launches itself), its own G4 call in its child, its own manifest
  and binding: the new driver, the reused drivers, readers and scorers, the test helpers and fixtures, this registration, the effective
  calls and caps, the executable and its linked libraries.
- **Bound archives** (sealed with added, changed and missing files detected): W4b-3d attempt 2's `BM_A3_102` and `B0_A3_102` with their
  records and seals; W4b-3b attempt 3's A3 source objects N0's ancestry reads; G2's FO reference run (A0's comparator); W4b-3's ten A-R
  records and the files their comparators read.
- **Sealed and verified at every consuming stage:** each coupled run and control directory and record, the meters and links, N32 and N0,
  SA, S, and fallback and partial records (W4b-3d's corrections).
- **Tested through the production route with mocked execution** (the order and binding checks not bypassed): the child launch, a
  deadline kill, an allowance exhaustion, a crash, a disk stop and a recovered flagged commit.
- **Carried forward in full:** W4b-3d §14-1's pre-suite guard on the executable and its libraries; B's pytest temporary directories in
  the archive, removed after their records; the stream recovery of a flagged commit before the end.

## 12. Amendments before the build (Codex's second prereg review, 2026-12-12)

The review: `validation/sanity/W4b-3e_prereg_critical_review2__2026-12-12.md` (untracked; sha256 3c09c1ab0a3a995d...; "Amend again before
building"; 1 P1, 3 P2, 1 P3; of the first review's 9 findings, 5 resolved and 4 partly). Where this section and §11 or the text above
differ, this section governs. The review ran no model.

### 12-1 N32 and N0: a policy-specific schema and the exemptions (finding 1)

- **The schema by policy:** the refinement exports (`refine_log`, `refine_depths`) must be **absent** on both sides of N32 and N0 (flag
  policy) and **present** in every G4 stage A run (refine policy). No missing field is read as empty.
- **The exemptions, enumerated before B in §13 with a test each:** the stream header's `created`; the header's caller identifiers
  (registration, run, arm, root), mapped; `start.src_dir`; the ledger's `wall_s`; the native logs' absolute run-directory prefixes and
  wall-clock timings. **Not exempt:** the scientific times, the step tables, the residuals, the iteration counts and the outcomes; the
  file-name relationships and the referenced files' hashes; `host.ic`, `source_file` and the launches' ownership.
- **The stage-record wrappers** (the driver's JSON records) are audited field by field, not compared. N0's ancestry (W4b-3d's quarter
  gate: offset 16, quarter 104, `c0097` to `c0098`, the pending remainder) stays apart from the full N0-to-B0 comparison.

### 12-2 Validity classes and the complete outcome table (finding 2)

**Validity, by class:**
- **A complete screen:** the run reached its end; its `coupled.npz`, final checkpoint, control record and outputs, and (A0a, A0b, A4) its
  meter and links are present, sealed and verified; the readers' required fields are present.
- **A decisive committed prefix:** the sealed stream holds a booked flagged chunk: a `chunk_commit` with `flagged` true, joined to its
  `accept` (same k and attempt, flagged) and its accepted evaluation; coherent identifiers (k, attempt, attempt id); a finite head residual
  and capture mismatch on that evaluation with R = max(r, E / 1e-7 m³) > 1. **Every commit is inspected:** an earlier booked flag fails S2
  even when the endpoint is unflagged. A flag whose residuals contradict it is invalid evidence (and stops stage A for Arik's call).
- **An evidenced model failure:** `classify_failure`'s "infeasible" with its evidence (a host abort or a sub-model failure), located in the
  coupled run. A control's failure is recorded apart: the screen is then "not available", never a numerical failure of G4.
- **Resource censoring:** a deadline, the allowance, a disk refusal or stop, or "not attempted"; recorded and sealed; never a counterexample.

**The outcomes:** reached; stopped on flags; an evidenced model failure in the coupled run; a control failure; the coupled run complete
but its control or meter interrupted ("screen not available", with sealed "not available" control and meter records); censored (deadline,
allowance); not attempted (allowance spent or a gate refusal); a disk refusal before the launch or a disk stop at a chunk end; a crash
(stage A stops for Arik's call).

**P4** hits on a valid demonstrated numerical screen failure of A1 (a decisive committed prefix, an evidenced model failure in the
coupled run, or a complete run failing S1–S5); misses on a valid complete pass; otherwise unscored. The hit tests the failure forecast,
not its head-limitation explanation.

**The recovery is this package's own reader** (W4b-3c's `stream_outcome` checks neither the accept join nor the residuals). **Tested
through the production route:** a flag followed by censoring; a contradictory flag and residual record; an unflagged endpoint after an
earlier flag; a control interrupted after a complete coupled run; a disk refusal.

### 12-3 P5's count when a run is interrupted (finding 3)

- **The count** is the number of unique, validated `attempt_discard` events with reason "refine" in the sealed stream, each joined to its
  attempt's start time (its first evaluation's t). When `refine_log` exists, the two must reconcile exactly (count and starts); a mismatch
  is invalid evidence.
- **The A3 boundary** is in the base unit (1e-6 d): an event counts when its attempt starts before 314,793 units (strictly). Attempts 114
  and 118 start before it and end near 0.315532 d; they count, as in G3's 13. The prefix is of attempt starts, not of evaluated time.
- **Validity for hit and miss:** a miss needs the counterexample arm's sealed, valid stream; a hit needs both arms valid and complete
  over their horizons (A2 to 0.9 d; A3 past the boundary).
- **Tested:** a spanning parent, a spanning child, censoring before the export, duplicate and missing events, an incomplete arm that has
  already reached its comparator. G4's later A3 events are reported apart.

### 12-4 The complete comparator inventory (finding 4)

The binding seals and verifies, as mandatory inputs (a missing one fails; no existing-files-only glob):
- **A0's comparators:** G2's FO-window run `~/parflow-runs/w4b2g/G2/` with `W4b2g_G2.json`, its M2 record and meter arrays; D160's run,
  record and meters; W4b-3 attempt 2's B record (the frozen 1,640-key population) and the budgets; the acceptance dependencies the readers
  trace (the 80 `w4b2k/H32p/*.pfidb` files, the four `w4b2n` inputs, `w4b2w/W4b2w_A_fo.json`).
- **The references:** the ten `w4b3_a2/W4b3_AR_*.json` records, their `AR_*` tightened chains and restart dependencies, the
  `trench_v1/runs` and `summaries` inputs, and the banked `validation/sanity/reference_series` files; the two wet-clay chains keep their
  incomplete structure.
- **P5's baselines:** W4b-3b attempt 3's A2 and A3 streams and `coupled.npz`.
- **N32 and N0:** W4b-3d attempt 2's `BM_A3_102` and `B0_A3_102` with their records and seals, and W4b-3b attempt 3's A3 objects that
  N0's ancestry reads.

Every external input a stage traces must belong to this inventory (asserted at the stage's exit); the build lists the exact paths in §13
before B.

### 12-5 The operative scope (finding 5)

**The order:** B (tests, suites, N32, N0) → A0a → M A0a → A0b → M A0b → A3 → A4 → M A4 → A2 → A1 → SA → S → the record → Codex's landed
review → Arik's call. **No B2, stage B or E** in this package; the text above that prescribes them (the decision paragraph, the status's
order, §4, §6 and §7's stage B costs) is superseded. SA's "proceeds" means eligibility for a possible later package. **The resolution:
L1 only** (§9's "L1 and L2" is superseded). A0b keeps its own-schedule acceptance (the 1,640 keys, at most 109 exceedances above
2.606604330443991 b) and is not held to A0a's identity; both A0 arms carry §11-1's activity gate.

## 13. Build readings (2026-12-12, before B)

The build ran on Arik's "Build now" (2026-12-12), tests first.

- **G4's coupler tests** `0a6bd00` (`test_w4b3e_coupler.py`): written before the driver; the coupler is unchanged (`max_iter` is an
  existing setting) and they pass on it: convergence at 9 and at exactly 32 commits without refinement where `max_iter` 8 refines;
  non-convergence at 32 refines and the children converge; the depth limit books a flag after 32 at depth 2; the floor books one at depth
  0; convergence before the old limit and at exactly 8 is bit for bit; a head-only trigger continues past 8; a refinement after 32 equals
  its prescribed halves.
- **The driver** `parflow/cases/w4b3e.py`: tests `e388237`, code `fe40ec0` (parts 1–2); route tests `86bce4a`, code `2dcf16f` (part 3,
  the stages through the production route with mocked children: a sealed child record and the order, a deadline kill with a flag
  recovered from its stream, the allowance spent, a crash, a disk refusal writing nothing, a sealed not-available meter, a changed source
  refused, the chain stopping on a crash). No test was corrected after its code.
- **The dry checks (no W4b-3e run; W4b-3d's and W4b-3b's archives only; nothing of this package's runs exists):**
  - `replay_equal` on W4b-3d's real replays **crashed**: the checkpoints hold dictionaries keyed by cell tuples. Test `e7a41f1`, fix
    `7d4daef` (a canonical form keyed by repr, arrays by dtype, shape and sha256).
  - The same check found **one more varying native file**: ParFlow's `.out.timing.csv` differs between W4b-3d's B0 and BM on all 16 of
    their shared launches. It is a wall-clock timing table (§12-1's class "wall-clock timings"); it is now compared by its timer names and
    FLOP counts, its time and MFLOPS columns exempt. Test `92e2696`, fix `7d4daef`. After both fixes: BM against BM and B0 against B0 pass
    (758 and 676 files); BM against B0 differs only scientifically (BM's ninth evaluation and its end state); every native file of their
    16 shared launches compares equal.
  - Stage A's readers on W4b-3b attempt 3's archive, crash-only (their values are W4b-3b's, already recorded there): A3 reads
    "decisive" with 7 flags and no contradiction, A2 "complete" with its screen passing, G3 has no budget activity; on a scratch copy of
    W4b-3b's A0 records, A0a's projection reads the identity against G2 as passing and fails its activity gate on the three `max_iter`
    checks (G3 ran with 8, as designed); A0b's reading passes.
- **The exemptions (§12-1), each with its test:** the stream header's `created`, its caller identifiers (prereg, run, arm, root,
  quarter: values exempt, keys compared) and `start.src_dir`; the ledger's `wall_s`; the `.out.log` lines "Run Name", "wall clock
  time", "wall MFLOPS" and "Total Run Time"; the absolute directory prefixes in `.out.pfmetadata`; the time and MFLOPS columns of
  `.out.timing.csv` (F8, F8d). Everything else, every native output and the checkpoints included, is compared byte for byte or by its
  canonical form.
- **The comparator inventory (§12-4):** 767,483 files, none missing (building it takes about 4 min): by root `w4b2u` 345,139, `w4b2d`
  266,226, `w4b2g` 89,266, `w4b2v` 40,351, `w4b3_a2` 11,641, `trench_v1` 7,810, `w4b3diag` 4,813, `w4b3d_a2` 1,444, `w4b3b_a3` 666,
  `w4b2k` 82, the repository 13, `w4b3c_a2` 13. The recipe is `inventory_files()`; B's manifest records every path with its sha256.
- **P5's baselines on the archive:** W4b-3b's A2 has 24 refinement events and A3 13, each reconciled with its refine log; all 13 of
  A3's start before 314,793 base units.
- **Static audits** of `w4b3e.py`: every attribute it uses on the imported modules exists; ruff finds no undefined name.
