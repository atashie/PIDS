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

**Status:** DRAFT FOR REVIEW when committed. The order: this registration, a Codex prereg review, the amendments, Arik's call, the build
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
