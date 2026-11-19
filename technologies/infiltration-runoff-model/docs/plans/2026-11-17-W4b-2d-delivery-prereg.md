# W4b-2d pre-registration — same-chunk delivery of the captured water (a timing intervention, native runs)

**Date:** 2026-11-17, registered before any build or run.

**Parent:** W4b-2f (`docs/plans/2026-11-14-W4b-2f-completion-prereg.md`; record `validation/sanity/W4b-2f_completion__2026-11-15.md`,
closed in §16): the accounting support for a timing hypothesis is accepted, with stated limits. W4b-2p record §13.5 item 2 and W4b-2f
prereg §7 leave the next step to Arik: a timing-intervention registration with the carry list of W4b-2f record §16.4.

**Registered on Arik's** "Draft timing prereg (Recommended)" (2026-11-17). The order: this registration, a Codex review of it, the
amendments, Arik's call, the build (tests first), the runs, the readings, the record, Codex's landed review and Arik's call.

**Status:** DRAFT FOR REVIEW when committed; FINAL after the amendments of the Codex review. **Amended 2026-11-17** on Codex's prereg review (§10; review `validation/sanity/W4b-2d_prereg_critical_review__2026-11-17.md`, untracked, sha256 32ce0a86...: "Amend before building"). Where §10 and the text above differ, §10 governs. **Amended again 2026-11-17** on Codex's second prereg review (§11; review `validation/sanity/W4b-2d_prereg_critical_review2__2026-11-17.md`, untracked, sha256 4e8a9ceb...: "Amend again before building"). Where §11 and §10 differ, §11 governs. **Amended before B 2026-11-18** on Arik's "Amend: allow axial (Recommended)" (§12-1: the references run with the axial capacity law, which §11-3 had refused under M47); the build readings are in §8-1. **Deviation §8-2 (2026-11-19, Arik's call, after the registered gate failed):** the deck rule (my reader defect), gate2 beside the registered gate, B2. **LANDED 2026-11-19** (record `validation/sanity/W4b-2d_delivery__2026-11-19.md`): registered row "not read" (the registered gate, my deck rule); post hoc row "partial" (D2, D3 pass; D1 fails: 12.806 b against 12.5225 b, 403 against 217). **Codex landed review integrated 2026-11-19** (record §12, 'Accept with corrections'). **CLOSED 2026-11-19** on Arik's "Pond-wait package (Recommended)": W4b-2d stands as registered 'not read', post hoc 'partial', with record §10's limits. Deviations go in §8 before the affected gate or
reading is evaluated.

**Label.** W4b-2d ("the delivery").

**Units.** m³ in the archive and the arrays; L and d in the records; mm for depth. The OBS budget b = τ/9 (W4b-2i), with τ as W4b-2q
(§0, F5).

## The question

At the coarse coupling interval (C_id, 80 chunks), the network receives each chunk's captured water one chunk later (coupler step 1).
W4b-2l and W4b-2p (accepted in W4b-2f) show that the difference between the coarse and the finer intervals is led by this delivery
timing, and that the storage, the wall exchange and the outlet carry it in their phases. **If the coupler delivers each chunk's capture
in the same chunk, do the coarse run's named observables move toward the fine runs', at about the coarse run's cost?**

## 0. Facts read at registration (NOT predictions)

- **F1. The current scheme** (`network/pids_network/sidecar/coupler.py`):
  - The network runs over chunk k with the inflow `removed_prev / dt`, the capture of chunk k − 1 (lines 1948, 1994; "capture is exact
    by construction; it lags one chunk", line 8).
  - The host then runs with the pond-only drain `pond(t_k) / dt` (`drain_q_hat_weight` = 0), capped by the network's remaining capacity
    at the network's end state (lines 1481–1500).
  - The read-back books the capture as the drained pond plus the part of the positive top flux (rain and return) that the drain takes
    before it reaches the pond, less the spill (lines 1586–1607); it becomes the next chunk's `removed_prev` (lines 2082–2086).
  - The ledger's `pending` is the last chunk's capture not yet delivered (lines 1870, 2134, 2143).
  - In the W4b-2u arms the interface iteration runs the host inside each iterate (`feedback` with `host: True`, `max_iter` 8, `tol_p`
    2e-4, Aitken, `omega0` 0.5, `on_limit` "flag"); the inflow is fixed before the iterates (line 1994).
- **F2. W4b-2l's supply split** (record §13): on L_HC = H − C_id the supply difference is delivery timing at 49 of 49 read storm
  boundaries, with u = −Δ(in transit + sump-pond wait) in about equal parts. The method below removes the in-transit part only.
- **F3. W4b-2p and W4b-2f** (accepted with limits): the wall exchange carries the timing difference in the first wetting (capped), the
  storage and the wall in the filling, and the outlet in the outlet phase (outlet chunks 9 of 13, exactly at the threshold).
- **F4. The W4b-2u arms** (`parflow/cases/w4b2u.py` lines 72–78, 167–173; record `validation/sanity/W4b-2u_coupling_interval__2026-11-12.md`):
  C_id 80 chunks, H 160, Q 320 (with radial 1/128, host cap rnd(dK/32), 40 network substeps per parent, host tolerance ×0.001); wall
  times C_id 1,149 s, H 1,349 s, Q 1,439 s (the five fine arms ran concurrently). The comparison reader is W4b-2u's (`_compare`,
  `dense_part`), on the 1,640 frozen comparable keys at the endpoints 24, 36, 48, 60, 73, 76, 78, 80 (parent boundaries).
- **F5. The budgets:** b = τ/9 per item, τ: total max(0.10|res|, 2 L), row max(0.10|res|, 0.1 L), depth max(0.10 d, 5 mm)
  (`w4b2q.py` lines 594–600); S_HC's largest item is 24.9 b (depth row 18 at 0.166656 d).
- **F6. The capacity cap never binds on the landed archive** (Z4 on all six arms, W4b-2f record §2): the drain request is the starting
  pond.
- **F7. A precedent (W4b-1e stage A, record `validation/sanity/W4b-1e_capture_timing_stage_A__2026-10-03.md`):** in the prescribed
  (no-host) mode a "same" handoff reduced the schedule dependence of the exchange to ≤ 0.07 L under the mean-pressure representation (a
  0.68 L span under the midpoint representation); the decision reading was "other". That mode had no host feedback; this package tests
  the native coupled run.

## 1. The method (M47, "same-chunk delivery") **[Amended 2026-11-17 by §10-1, 10-2, 10-3]**

A coupler option `handoff="same"` (default `"lag"`: the current scheme, bit for bit).

1. **The plan at the chunk start.** For each segment, the planned capture P_k: for each sump cell, the drain request pond(t_k) · area
   (capped as the host's drain is, at the network's chunk-start state), plus the positive top flux that the drain will take
   (min(pos, drain + spill) · dt · area, pos = rain share + return), less the spill. Every term is known at the chunk start.
2. **Iterate 0** delivers the plan: the network's inflow over chunk k is (P_k + carry_k) / dt, with carry_k from item 4.
3. **The iteration.** Inside the existing interface loop (the host runs in each iterate), the inflow of iterate i + 1 is
   (R_k,i + carry_k) / dt, with R_k,i the capture that iterate i's host step books (F1's read-back, unchanged). The interface residual adds
   the capture part max_seg |R_k,i − (I_k,i · dt − carry_k)| / tol_cap, tol_cap = 1e-7 m³ (0.1 mL, about b_r / 100). The chunk
   converges when every part of the residual is at most 1, as now. The capture part is not relaxed (ω = 1); the other parts keep Aitken.
4. **The books.** At the commit, the delivered volume D_k = I_k · dt − carry_k and the captured R_k are recorded per segment. The
   difference R_k − D_k (zero at convergence, within tol_cap) is carried into chunk k + 1 (carry_{k+1}), so the network receives exactly
   what the host removed, over the run. The ledger's `pending` is the carry. A negative inflow is never delivered: the part below zero is
   carried.
5. **At the limit** (`max_iter`, `on_limit` "flag"), the last iterate stands, flagged, with its difference carried (item 4).
6. **Not changed:** the drain law, the spill and return rules, the capacity cap's formula, the wall exchange, the sub-models, the host
   and its tolerances, the chunk schedule and every per-chunk control (M44).

The method removes the one-chunk transit of the captured water. It does not remove the sump-pond wait: water that reaches the sump
during chunk k is drained in chunk k + 1 (the pond-only drain is registered, W4a §8).

## 2. Arms and stages **[Amended 2026-11-17 by §10-9, 10-12]**

| arm | interval | handoff | role |
|---|---|---|---|
| **C0** | C_id's (80) | lag | the identity: equals W4b-2u's C_id archive bit for bit (the code since W4b-2u, M47 off) |
| **T** | C_id's (80) | same | the intervention at the coarse interval |
| **T_H** | H's (160) | same | the method's interval sensitivity |
| **T_Q** | Q's (320) | same | the method's finest arm |

The references are W4b-2u's C_id, H and Q (read only, bound by their hashes). Each new arm uses its reference's settings (F4) except the
handoff.

**Stages:** B (the tests and the source closure, as W4b-2f's); R (one stage per arm: the native run, on AC under `caffeinate -s -i`, one
arm at a time, so that each wall time is measured alone); M (the meters, as W4b-2u's M/M2); E (W4b-2u's E stage on the new arms: the
1,640 frozen keys and the dense items, with W4b-2u's frozen budgets); S (the readings and the decision). Every stage writes its record
once, with W4b-2f's binding, units and cost rules.

## 3. The readings and the decision (S) **[Amended 2026-11-17 by §10-5]**

Notation: X − Y on W4b-2u's reader, every item in units of its own b.

- **D0 (identity):** C0 equals W4b-2u's C_id archive bit for bit (every coupled series, the ledger, the meters, the E items).
- **D1 (the coarse distance):** on the 1,640 keys and the dense items, the largest |T − Q| / b is at most one third of the largest
  |C_id − Q| / b, and the number of items with |T − Q| > b is at most one third of the number with |C_id − Q| > b.
- **D2 (the carriers):** in each W4b-2p phase (the endpoints 24: the first wetting; 36 and 48: the filling; 60: the outlet phase), for
  the storage (V_F, depth), the wall exchange (iii) and the outlet items, |T − Q| ≤ ½ |C_id − Q| at ≥ 2/3 of the phase's items with
  |C_id − Q| > b.
- **D3 (the cost):** T's wall time is at most 1.5 × C0's (both measured alone, on AC).
- **D4 (the gates):** every W4b-2u gate passes on each new arm (the ledger closure, the meters' identities, the network identities); M47's
  books hold (per chunk |R_k − D_k| ≤ tol_cap at every converged chunk; the run's total delivered = total captured − final carry, to
  1e-12 m³); T's flagged chunks are no more than C0's.
- **D5 (reported, not a clause):** |T − H| against |C_id − H|; |T_H − T_Q| against |T − T_Q| (the method's convergence with the
  interval); the supply split of T − C_id at the parent boundaries (W4b-2l's terms, read by W4b-2p's reader).

**The decision row:** "not read" (D0 or D4 fails); else "supported" (D1, D2 and D3 pass); else "partial" (D1 or D2 passes, with D3);
else "not supported". Every failing clause is reported.

**What "supported" means:** at the coarse interval, same-chunk delivery moves the named observables toward the finest interval's by at
least the registered factors, at a registered cost. It does not show that Q is converged, and it does not change the drain law or the
sump-pond wait.

## 4. Predictions (registered; separate from the readings) **[Amended 2026-11-17 by §10-7, 10-10]**

| | prediction | basis | novelty |
|---|---|---|---|
| **R1** | D0 holds (bit for bit) | the coupler since W4b-2u has no run-path change with M47 off | a check |
| **R2** | D4 holds; M47 converges at every chunk within the existing iterate budget | the cap never binds (F6), so R barely depends on the inflow | new |
| **R3** | D1 passes | F2: the transit is about half of the delay; a delay of ~1.5 dt_C (C_id) against ~0.375 dt_C (Q) becomes ~0.5 dt_C (T) | new |
| **R4** | D2 passes in the first wetting and the filling; the outlet phase is uncertain (its margin is at the threshold, F3) | F3 | new |
| **R5** | D3 passes (T's cost within 1.2 × C0's) | one or two more host solves in some chunks | new |
| **R6** | D5: |T − Q| < |H − Q| on most items (T's delay ~0.5 dt_C is below H's ~0.75 dt_C) | R3's reasoning | new, uncertain |

The reasoning in R3 and R6 assumes that the differences scale with the delivery delay; the first wetting's cap and the threshold
behaviour of the wall can break it.

## 5. The tests (written before the code) **[Amended 2026-11-17 by §10-6]**

- **Off is bit for bit:** with `handoff="lag"` every existing coupler test passes unchanged, and a toy run equals the current code's
  result bit for bit (the W4b-2u U2 pattern, `test_w4b2i.py`'s `_res_equal`).
- **The books:** on a capturing mock host (W4b-1e's `PondingHost`), the same-chunk run delivers in chunk k what the host captures in
  chunk k, within tol_cap; the totals close to 1e-12 m³; the ledger's `pending` equals the carry; a negative inflow is never delivered.
- **The iteration:** a mock whose capture depends on the inflow (through the cap) converges; one that cannot converge hits the limit,
  flags, and carries the difference; a host restore between iterates leaves no trace (W4b-2f's rollback tests).
- **The plan:** iterate 0's planned capture equals the read-back capture when the host removes the whole request. **[Withdrawn 2026-11-17 by §11-1: not true when the cap or the policy scale differs between the chunk-start and the evaluated states]**
- **Refusals:** `handoff="same"` with the prescribed mode, with `drain_q_hat_weight` ≠ 0 or with `hold_rate` halving is refused (not in
  the registered scope).
- **The driver:** the stage path on toy arms (as W4b-2f's), D0–D4's arithmetic on constructed differences, the decision rows, the units
  and the binding.

## 6. Costs and conduct **[Amended 2026-11-17 by §10-12]**

- Native runs: C0, T, T_H and T_Q, one at a time, each about 20–40 min (F4); the meters about 1.5–8 min each; E and S minutes.
- `pmset -g batt` before every launch; AC only (a battery launch needs a logged deviation and Arik's explicit authorization);
  `caffeinate -s -i`. Tests first; no closure edit during B or a run; no commit between B and S; a stage failure is followed by a
  deviation and Arik's call; no record is rewritten; the archive is `~/parflow-runs/w4b2d/` (fresh).
- A Codex run is awaited by its sentinel file, never by a line in its log.

## 7. The carry list (W4b-2f record §16.4) and this package **[Amended 2026-11-17 by §10-11]**

| item | here |
|---|---|
| the frozen phases, populations, denominators, signed shares, the 1/3 threshold, the floors, the 9/13 outlet margin | D2 uses W4b-2p's phases and endpoints; the margin is the reason for R4's uncertainty |
| the complete OBS and dense populations and their directional definitions | D1 reads all 1,640 keys and the dense items with W4b-2u's reader |
| P11/P12's misses, the weak sub-floor fates, the mixed later P items | not used in a clause; D5 reports the supply split |
| censoring, residual growth, the I_Q, T_Q and restart limitations | D4's ledger closure; the restart arm is not repeated |
| the C/H controls, Q's and the restart arm's roles, C′'s inner-step ceilings | the arms keep their references' controls (§2); only the handoff changes |
| timing changes kept apart from refinement, tolerance and floor changes | M47 changes the handoff only (§1 item 6) |
| capture available only after the host solve; the ownership of time, pending and delivered water, booked sources; rowwise conservation; iteration, convergence, failure, rollback | §1 items 1–5; §5's tests |
| the first wetting, the cap transition 30–31, the onsets 34–37 and 50–53, the named peaks, the four windows, the odd halves, rain-off and dry-out | D2's phases; D5 reports the boundaries; the windows are not a clause |
| success on the named observables with accuracy and cost | D1–D3 |
| W4b-2f's limits (§16.2) | the readers are W4b-2u's, not W4b-2f's R2 |

## 8. Deviations

None before B. The build readings follow.

### 8-1 Build readings, before B (2026-11-17)

These readings were made during the build, before B and before any native run. None changes a registered threshold, arm or reading.
Each one is either a correction of my own test or code, found by a test, or a reading of a registered sentence that the code needs.

1. **Two coupler-test fixtures corrected after the code's first run.** The fixture's `max_iter` is 16, not the default 8: at 8 the mock's
   pressure part flags row 6 under both handoffs, the lag included, and the capture part was 0 at every iterate. D11 uses `tol_p` = 1e3 m:
   on the mock the pressure part never passes at iterate 0, so D11's premise ("the pressure parts pass while the capture part fails") did
   not occur. With the large `tol_p` only the capture part keeps a chunk iterating. Both corrections are written in the tests.
2. **The result's schema (my design error, found by three golden tests).** `seg_delivered` and `seg_carry` were first dataclass fields
   of `CouplerResult`. Three golden fingerprints (`test_w4b2t.py`, `test_w4b2w.py`, through `_coupler_fp`) hash every field, so the lag
   result's fingerprint changed although no value changed. The two series are now plain class attributes, set on the result only under
   M47. The lag result has exactly its former fields; the three golden tests pass.
3. **A second batch of coupler tests, written after the first code.** The first batch (`dc90529`) did not cover every item of §10-6 and
   §11-6. The second batch covers the rest (the end-state cap with a spill and a return, the policy scales 0.5 and 0, rain with and
   without a starting pond, nonfinite captures, a positive start carry with an early stop, M44 with a restart, Aitken's inputs by value, a
   failure after the commit point, the ladder's forwarding). It came with two code changes: a nonfinite plan or capture is a failure
   before the commit point; the published carry advances after the chunk's `chunk_commit`. All 46 tests passed; with §12-1 (D14 without "axial", D26, D27) the file has 48, and all pass.
4. **"A fixed schedule" (§10-3's scope).** The code refuses halving and `hold_rate`; it does not refuse M47 without `schedule=`. I read
   "a fixed schedule" as "a chunk's length does not change inside the loop": the adaptive rule picks dt before the loop, so the mock tests
   run without `schedule=`. Every native arm uses W4b-2u's fixed schedule.
5. **D4's per-chunk clause.** §3's "|R_k − D_k| ≤ tol_cap at every converged chunk" uses §1's D_k = A_k − c_k. With §10-2's clipped
   target this is the convergence residual |A_k − max(R_k + c_k, 0)|, and the driver reads it so. A plain |R_k − A_k| can reach 2 tol_cap on
   converged chunks (a carry of +0.9 tol_cap, then −0.9 tol_cap), so it would fail chunks that the method accepts. The other book
   clauses (§10-2, §10-5, §11-2) are read as written. **[Corrected 2026-11-19 on Codex's landed review, finding 4]:** the equivalence
   claimed above is false. With D_k = A_k − c_k, |R_k − D_k| = |c_{k+1}|, which equals the clipped convergence residual only when
   R_k + c_k ≥ 0 (for c = −2 tol_cap, R = A = 0, the first is 2 tol_cap and the second 0). The driver applies §10-2's clipped rule and,
   apart from it, the debt check (no carry below −tol_cap), which rejects that example. No landed result changes: every carry and every
   retained capture residual is zero.
6. **One meter per arm, the reference's.** C0, D80 and D160 take W4b-2u's registered meter M (as C_id and H); D320 takes M2, the
   no-solve terminal-step rule (as Q, W4b-2u §8-7). Their deadlines (15, 15, 15 and 30 min) sum to §11-8's 75 min. W4b-2u ran M before M2
   on Q only because M2 was a repair after M failed; here M2 is D320's registered meter from the start.
7. **D3's timer.** It starts in the child just before the guarded run (the host is built inside `run_coupled`) and stops just after
   the arm's record is written. The manifest's end check comes after the timer, in the timer's own record. Both arms do the same steps.
8. **The disk check.** At each chunk end, the child adds a disk check (below 20 GB: stop, the reason recorded) to the inherited stop
   rule, through the ladder's `Coupler_stop_rule`. The inherited rule's answer is unchanged otherwise.
9. **The readers.** The parts and the comparisons are W4b-2u's (`_part_u`, `_compare`), with this package's arms registered under their
   references' tables for the reading only. C_id's settings keep C_id's deck rule (its decks equal H32''s). A read-only probe on the
   archive reproduced §11-5's inputs exactly: 1,640 keys, 652 above b, a maximum of 37.56763789411221 b, and D2's seven cells (wall 40 ×
   4; storage 0, 39, 40, 33; outlet 0, 0, 0, 2). W4b-2f's per-arm gates run on the three views of §11-4 (delivered, captured, pending);
   on a lag arm every view is the arm's own books, bit for bit. §10-11's pathway report runs W4b-2p's comparison reader on D80 − C0
   under a temporary comparison name. It is reported only.
10. **Budgets as a unit check.** The budgets b are frozen and the same on every arm (§11-5). A budget that differs between two
    comparisons makes D1, D2 or R6 unread. This is how the driver reads §10-6's "unit errors".
11. **The axial cap (§12-1).** I found while I drafted the driver that W4b-2u's C_id, H and Q run with `capacity_law="axial"`, which §11-3
    refused under M47. §12-1 records Arik's amendment. The refusal test of "axial" is replaced by D26 and D27.

### 8-2 Deviation after the registered gate failed (Arik's call, 2026-11-19): the deck rule, gate2 and B2

**What happened.** B passed. C0 ran, its meter passed and D0 passed on every part. D80 ran (80 chunks, no flag, at most 5 iterates; the
carry 0.0 at every chunk). D80's meter passed. The registered gate (`W4b2d_gate.json`) read D4-primary **fail**: C0 passed every item;
D80 passed every item except V, and V failed only on D ("D fails").

**The cause (my reader defect, build reading 9 of §8-1).** I read C_id's settings with C_id's identity rule for D: every deck equal to
H32''s deck of the same name. That rule holds for C0. It cannot hold for an M47 arm: M47 changes the iterate count of some chunks, so the
accepted native run's name changes (for example `c0030r3a0` in D80, `c0030r2a0` in H32'), and so does the next chunk's initial-pressure
file name. 48 of D80's 274 decks differ from H32''s only in this way. W4b-2u's general deck gate (`deck_gate_u`, the rule W4b-2u applied
to H and Q) reads them: under it, C0 and D80 both pass D (275 and 274 decks) and V. This was read before any change, on the archive, read
only.

**Arik's call:** "Post hoc gate2 (Recommended)".

**The deviation.** (1) The driver reads D for this package's arms with W4b-2u's general deck gate. C0's identity with C_id stays D0's
job (D0 passed). (2) Gate2 (`W4b2d_gate2.json`) is the same reading as the registered gate with this deck rule, written beside it. The
registered gate stays "fail". (3) D160 and D320 run after gate2's D4-primary passes. (4) The driver change breaks B's binding, so B2
reruns the package's tests and rebuilds the manifest, after a check that the shared run path is unchanged since B. Gate2, D160, D320, E
and S bind to B2. (5) S writes the registered reading (its D4-primary from the registered gate: "fail", so the decision is "not read")
and, beside it, the post hoc reading (D4-primary from gate2, which must equal E's), each with its predictions. Both are reported. The post
hoc reading is post-failure: it does not replace the registered one.

**The tests (written first, failing on the old driver):** the deck rule through W4b-2u's general gate; the fine arms after gate2; gate2
and B2 refusing without their registered stage; the binding following B2; S's two readings.

## 9. What this does not establish

- That Q is a converged reference: D1 and D2 measure the distance to the finest available arm.
- That same-chunk delivery is the right physics: it is a numerical scheme for the same drain law; the sump-pond wait stays.
- Anything about other storms, soils or geometries.

## 10. Amendments before the build (Codex's prereg review, 2026-11-17)

Codex reviewed this registration at `60240bb` (`validation/sanity/W4b-2d_prereg_critical_review__2026-11-17.md`, untracked, sha256
`32ce0a8615938e8a5ff766e969ce779285b645e80b476993b9d742ef9c175cbe`): **"Amend before building."** Each amendment below is
registered before any build. The original text stays, with dated markers. Where an amendment and the original differ, the amendment
governs.

### 10-1 The planned capture, corrected (review 1)

§1 item 1 double-counted the positive top flux. The host sees top = pos − drain − spill and removes max(drain + spill − pos, 0) · dt ·
area; the read-back adds the intercepted positive flux and subtracts the spill, so **when the host removes its whole net request, the
booked capture is drain · dt · area.** The terms, named apart:
- W_c(t_k), the starting pond of sump cell c; q_c = min(W_c / dt, cap_c), the capped request; s · q_c, the drain after the policy's scale
  s; the host's net request max(s·q_c + spill_c − pos_c, 0) · dt · area; R_k, the booked capture (the read-back, unchanged).
- **The plan** P_k = Σ_c s · q_c · dt · area with s = 1 and cap_c evaluated at the chunk-start network state. It is a predictor, not
  the host's eventual request: the host evaluates the cap at the network's end state, and the policy scale and the return come from the
  chunk's solve. The iteration (§10-3) corrects it to R_k.
- On the landed archive the cap, the spill, the return and the policy scaling never act, and the booked capture equals the starting sump
  pond within 3.5e-18 m³ (review diagnostics RD2–RD3). This supports the plan locally; it does not show that it persists under M47.

### 10-2 Delivery and the signed carry (review 2)

- A_k = I_k · dt is the volume **actually delivered** to a segment in chunk k; R_k the booked capture; c_k the incoming signed carry. The
  recurrence is c_{k+1} = c_k + R_k − A_k, so Σ A_k = Σ R_k + c_0 − c_N. "The network receives what the host removed" holds up to the
  final carry; a negative final carry means the network received more than the host booked.
- **The delivery target** of iterate i is A_{k,i} = max(R_{k,i−1} + c_k, 0) (iterate 0: max(P_k + c_k, 0)). **The capture residual** is
  max_seg |A_{k,i} − max(R_{k,i} + c_k, 0)| / tol_cap, tol_cap = 1e-7 m³: it measures the delivered volume against the clipped target
  from the same iterate's capture, so a clipped (zero) delivery is consistent with its own residual.
- A carry below −tol_cap (a debt: water delivered before the host booked it) can arise only at a flagged chunk. It is reported; D4
  requires none.
- **Initialization and restarts:** c_0 = 0 at a fresh start. A checkpoint of an M47 run stores the carry and the handoff; a restart
  reads them; a checkpoint written under one handoff is refused under the other.
- **Reported:** the per-segment, per-chunk A, R, c in and c out; the maximum positive and negative carry per segment; the per-segment
  errors (their total can conceal cancellation). The 1e-12 m³ total identity checks the bookkeeping, not the accuracy of the coupled
  solution.

### 10-3 The iteration, failure and compatibility contract (review 3)

- **Each iterate i** of chunk k: (i > 0) restore the chunk-start host and sub-model states; solve the network with A_{k,i} / dt; run the
  host; read back and check R_{k,i}; evaluate every part of the residual; archive the iterate. If it converges, **commit exactly this
  iterate** (its A, R, states and books); the inflow booked is the inflow that this iterate solved with. Otherwise update V_mid and the far
  pressures by the existing rule and set A_{k,i+1} = max(R_{k,i} + c_k, 0).
- **Aitken:** its weight is computed on the existing components only; the capture part is excluded from the weight and is not relaxed.
- **The archive:** each residual part is recorded with its own unit (the existing parts as now; the capture part in m³, not multiplied
  by `tol_p`, not under the `resid_raw_m` name).
- **Failures:** an exception in the network solve, the host step, the read-back or the commit restores the chunk-start host and
  sub-model states and leaves no booked state and no carry; the rejected work's diagnostics (the crash dump, the host's rejected rows)
  are kept, as now.
- **Scope (refused otherwise):** `feedback` with `host: True`; a fixed schedule with `on_limit` "flag" (no halving; `hold_rate`
  refused); no external `supply`; no Picard or non-feedback mode; `drain_q_hat_weight` = 0; one host piece per chunk (M45
  `restart_split` = 1). M44's per-chunk controls are realized exactly as now. The native option is a new parameter
  (`native_handoff`), so the prescribed mode's existing `handoff="same"` stays unchanged.

### 10-4 The books and the readers (review 4)

- **New archived series** (in `coupled.npz`, per segment): `seg_capture` (R), `seg_delivered` (A), `seg_carry` (c at each chunk start
  and the end), with their identities checked in Z.
- **The supply reader:** W4b-2l's reconstruction (capture from `Pend[1:]`, delivery from `Pend[:-1]`) and W4b-2p's applicability check
  (retained inflow × dt = the starting `removed_prev`) encode the lag. For M47 arms the reader uses the new series; the carry is not "in
  transit". The lag reconstruction stays as the regression path for lag arms, with tests.
- **The comparison reader:** W4b-2u's comparison arithmetic is reused; its stage and arm machinery is not. The new driver registers its
  arm adapters (names, settings, file paths), completeness checks (every chunk, every meter key, the canonical samples), the canonical
  sample mapping and W4b-2u's E budgets, frozen by hash.

### 10-5 The populations, the unread rule and the decision (review 5)

- **D1, two parts, both required:**
  - D1-OBS on W4b-2u E's 1,640 comparable keys (the full key set, frozen by hash): max |T − Q| / b ≤ ⅓ · max |C_id − Q| / b (on the
    archive 37.568 b, so ≤ 12.523 b), and the count with |T − Q| > b ≤ ⅓ · the count with |C_id − Q| > b (652, so ≤ 217).
  - D1-dense on W4b-2u's dense items, per kind (V_F rows, V_F totals, depth rows, depth means) and both rules within each kind.
  - These are relative improvements, not budget-level accuracy.
- **D2, by family and endpoint:** families storage (V_F, depth), wall (class iii) and outlet (class iv); at endpoints 24, 36, 48, 60; the
  eligible items are those with |C_id − Q| > b. A cell with at least 5 eligible items is scored: |T − Q| ≤ ½ |C_id − Q| at ≥ 2/3 of
  them. A cell with fewer is reported, not scored. On the archive (review diagnostic RD6) the scored cells are wall at 24, 36, 48, 60 and
  storage at 36, 48, 60; the outlet cells (0, 0, 0, 2 items) are reported only. Endpoint values are cumulative, not phase increments.
- **D3, the cost:** wall time from the run's start to its end, discarded iterates and retries included, each arm alone on AC; T ≤ 1.5 ×
  C0. Native solve counts and the package's total cost are reported apart.
- **D4, the gates:** the run reaches t_end (not stopped); **zero flagged chunks** on C0, T, D160 and D320 (the archived C_id, H and Q have
  zero); W4b-2u's ledger closure and meter identities; M47's books (§10-2) with no carry below −tol_cap and |c_N| ≤ tol_cap per segment.
- **D5 (reported):** the signed T − D160, D160 − D320 and D320 − Q (max / b and counts, OBS and dense); the same-method sequence is
  "decreasing" if max |T − D160| > max |D160 − D320|.
- **The unread rule:** a missing, malformed, nonfinite or incomplete input makes its clause "unread", never false and never an
  empty-population pass.
- **The decision row:** "not read" if D0 or D4 fails or any clause is unread; else "supported" if D1, D2 and D3 pass; else "partial" if
  D3 and (D1 or D2) pass; else "not supported".

### 10-6 The tests (review 6)

Before any native run, in addition to §5:
- the plan against independent arithmetic: full and partial host acceptance (a mock host that removes less than requested); rain with and
  without a starting pond; the cap binding; policy scales 1, 0.5 and 0; spill; return to a sump and to an exit; several cells and
  segments;
- the carry: positive and negative; clipping over several chunks; a nonzero initial carry; the final carry; an early stop; a restart from
  a checkpoint equal to the uninterrupted run;
- the iteration: a capture residual that fails while the pressure parts pass; the inflow changing between iterates; the committed iterate
  being the evaluated one; nonfinite values; rollback after a failure in each of the network, the host, the read-back and the commit;
- M44's realization; the refusals of §10-3; the prescribed mode's `handoff="same"` unchanged;
- the driver: the forwarding through `run_coupled` and `coupler_for`; the reader and scorer on realistic schemas, with empty D2 cells,
  missing and duplicate keys, nonfinite values, unit errors, incomplete runs, threshold equality and every decision row.
"Rollback leaves no trace" means no effect on the booked physics or accounting; the host's rejected rows stay.

### 10-7 The timing claim, narrowed; R3 and R6 replaced (review 7)

- **The claim:** M47 removes the explicit one-chunk lag of the captured water that it delivers (subject to the carry). It keeps the
  starting-pond drain rule; it does not hold the sump-pond inventory fixed. A changed inflow changes the network's storage, contacts, wall
  exchange and host sources, and a changed network end state can change the cap, the spill and the return. The host's capacity cap and
  the network's water-availability cap on the exchange are different caps; the first never bound on the archive, which says nothing about
  the second.
- **The delay, as a rate:** delivery is applied as a rate over the chunk. In a constant-duration, uniform-arrival case with full
  starting-pond capture, the centroid delay is about 2 Δt under the lag and Δt under the same-chunk handoff. In units of C_id's interval:
  C_id 2, H 1, Q 0.5, T 1. The ideal T-to-Q distance ratio is (1 − 0.5) / (2 − 0.5) = 1/3, and T ties H. This is illustrative, not a
  forecast for the variable schedule.
- **R3 (replaced):** D1 is at the method's ideal ratio; it is predicted to be close to its threshold, and its outcome is not predicted
  either way. **R6 (replaced):** the median over the eligible OBS items of |T − Q| / |H − Q| lies in [0.67, 1.5] (T about ties H).
- The opening question is read as W4b-2f concluded: the accounting is consistent with delivery timing; it is not a causal finding.

### 10-8 C0's identity, as a contract (review 8)

C_id ran at `f8f2070`; four of its 62 source entries differ now (the prereg, `parflow_host.py` for M45's two-piece path, `test_w4b2u.py`,
`w4b2u.py`); the coupler and the ladder are unchanged (review RD1).
- **D0 (amended):** C0's numerical arrays (`coupled.npz`, the checkpoints, the meters, the iterates' numbers) and its decoded
  scientific records equal C_id's archive exactly, with a narrow exemption list: `wall_s`, timestamps, provenance, stream headers'
  creation times, and the new M47 fields (absent or zero under the lag). The comparisons are re-read by one frozen reader version.
- **Apart:** "M47 off equals the pre-M47 code" is a test (§10-6); "C0 reproduces the historical archive" is D0.

### 10-9 The references and the fine arms (review 9)

- **Q is a fixed comparator** for "moves toward the archived finest lagged arm", not an accuracy reference (W4b-2u: Q − H up to 12.8 b
  OBS and 23.7 b dense; no decreasing-trend claim).
- **The arms are renamed** C0, D80 (was T), D160 (was T_H), D320 (was T_Q, which collided with W4b-2u's `T_Q`). The text above keeps
  "T" for D80 in its formulas.
- D160 and D320 are not needed for D1–D3; they serve D5. If D5's same-method sequence is not decreasing, the record states that D80 may
  approach Q through offsetting errors.

### 10-10 The thresholds are chosen targets; every prediction scored (review 10)

- **The targets:** ⅓ in D1 is the method's ideal distance ratio in §10-7's illustration (its best case, not a consequence); ½ and 2/3 in
  D2 are targets carried from W4b-2p's carry-test convention, not consequences; 1.5 × in D3 is a practical budget. W4b-2f's 1/3 signed
  carrier-share threshold does not justify a 1/3 distance threshold.
- **The predictions, re-labelled and scored** (hit, miss or unscored, each from its own clause):
  - R1 (a regression expectation): D0 holds.
  - R2 (an extrapolation of the archive's nonbinding cap and policy): D4 holds; every chunk converges within 8 iterates.
  - R3 (§10-7): unscored by design (no direction predicted); the record reports D1's ratio.
  - R4 (informed by W4b-2p's known phases and endpoints): D2's scored wall cells pass; the storage cells are not predicted.
  - R5 (scored apart from D3's 1.5 × gate): D80's wall time ≤ 1.2 × C0's.
  - R6 (§10-7): the median ratio in [0.67, 1.5], over the eligible OBS items with |H − Q| > b; ties at zero excluded.
- The archived C_id, H and Q have zero flags, at most four retained iterates and means 3.39, 3.04 and 3.00: headroom under 8, not
  evidence that M47 converges or costs only 20 % more.

### 10-11 The carry list, operational (review 11)

- **Reported (not clauses), on D80 − C0 with W4b-2p's pathway readers adapted to M47's books (§10-4):** the first wetting (boundaries
  14–31), the cap transition 30–31, the onsets 34–37 and 50–53, the named peaks (row 18 at 44 and 48, the outlet at 60, row 8 at 74),
  all four windows (32–33, 62–65, 68–71, 73–76), the odd-half exclusions (74–79), rain-off and dry-out.
- **Kept:** the directional definitions of classes iii and iv and the dependence of the related items (in, out, net); W4b-2p's
  populations, denominators, signed shares, floors and the 9/13 outlet margin as the frame of the reported readings.
- **Limits carried into the record:** P11's and P12's misses and the mixed later P items limit the prior inference; event censoring, host
  residual growth and the I_Q, old T_Q and restart limitations (W4b-2u) stand; W4b-2f §16.2's independence qualification (a
  recomputation that shares the definitions is not an independent physical validation); W4b-1e's precedent is prescribed-mode only, and
  its review warns that prescribed histories cannot predict the coupled response.

### 10-12 Bounded execution, with the identity first (review 12)

- **The order:** C0 → its meters → D0 (stop on failure: deviation and Arik's call) → D80 → its meters → D1–D4 → D160 and D320 (after
  D80 is valid) → their meters → D5 → S.
- **Limits:** the wall caps of the references (C0 and D80: 180 min; D160: 240 min; D320: 360 min, W4b-2u's `CAP_MIN`); W4b-2u's meter
  deadlines; at least 50 GB free on the archive's disk before each run (checked and recorded).
- **The binding:** the source closure, the executables (ParFlow's path and version) and the configuration are hashed before the build,
  at B and at each stage, as W4b-2f's. A deviation discloses the evidence already inspected; an amendment after a failure remains
  post-failure even if its replacement gate has not been evaluated.

## 11. Amendments before the build (Codex's second prereg review, 2026-11-17)

Codex reviewed the amended registration at `5203e66` (`validation/sanity/W4b-2d_prereg_critical_review2__2026-11-17.md`, untracked,
sha256 `4e8a9ceb864b3e71131bc2dd1602be679ef13c12efac9d866af99b5bbebfe85e`): **"Amend again before building."** First-round findings
2, 7, 8, 9 and 11 are resolved; 1, 3, 4, 5, 6, 10 and 12 partly. These amendments are registered before any build. Where §11 and §10
differ, §11 governs.

### 11-1 The predictor's test oracle, and a known limit of the method (review 1)

- §5's oracle "the plan equals the read-back capture under full acceptance" is withdrawn. **The tests check P against independent
  arithmetic at the chunk-start state, and R against independent arithmetic at the evaluated request** (the end-state cap and the
  policy scale). P = R is required only when the cap binds at neither state, the scale is 1, and the host accepts the whole request.
- **A known limit, kept deliberately:** with the cap binding at the network's end state, the unrelaxed update can alternate. In the
  review's example (one segment, unit dt and area, capacity 1, V = 0, starting pond 0.8, no exchange) the deliveries alternate 0.8 → 0.2 →
  0.8 around a fixed point at 0.5. The capture update stays unrelaxed (ω = 1, §10-3): such a chunk reaches the limit and is flagged.
  The case is a test with the flagged result expected. No relaxation of the capture is introduced; on the landed archive the cap never
  binds (§10-1).

### 11-2 The debt (review 2)

A carry below −tol_cap originates only at a flagged chunk of a fresh run, but it can persist through later converged chunks (for example
c_k = −2 tol_cap, R = A = 0). D4's carry check is therefore separate from convergence and is evaluated at every chunk.

### 11-3 The commit boundary, the rollback and the remaining scope (review 3)

- **Every host evaluation uses the checked read-back** (`_readback`, with its interface checks), not `_capture_diag`.
- **The logical commit point** is after the selected iterate's checked read-back and before any accumulator, trajectory, time series,
  carry or record update of the chunk. A failure before it restores the chunk-start host and sub-model states, discards the iterate's
  bookkeeping and keeps the incoming carry c_k ("no new carry is booked"; an existing balance is not erased). A failure after it (in the
  bookkeeping or in the publication of the chunk's events) stops the run with an error. **The readers treat a chunk without a complete
  `chunk_commit` event as not committed:** the run is then incomplete, and its clauses are unread. No partial record is read.
- **Refused with M47 (added):** `capacity_law="axial"` (its cap uses the accepted exchange, which the plan does not have); the probe API
  (its map closes over a fixed inflow).
- **Checkpoints:** a checkpoint without a handoff tag is a lag checkpoint; under M47 it is refused, as is a missing or malformed carry. A
  resumed run takes the schedule's remaining entries and the M44 controls re-indexed from the restart chunk; a test shows the resumed run
  equal to the uninterrupted one.

### 11-4 The readers' applicability (review 4)

- **General (every arm):** the network identities with the delivered A in place of the lag's starting `Pend` (W4b-2l's Z1 and W4b-2p's
  Z7/Z11 delivery checks use `seg_delivered` on M47 arms); M47's per-segment recurrence and totals; the ledger closure.
- **Conditional (as now):** the pathway interpretations hold only where the cap binds nowhere, the policy scale is 1, there is no spill or
  return and the network is not full. On an M47 arm where a condition fails, the affected pathway reading is "unread (applicability)".
- **Report-only readings do not affect S:** §10-11's pathway reports and D5 are reported, with "report unread" where unread; S's decision
  uses D0–D4 only. The signed carry is a reconciliation balance, never water in transit.

### 11-5 D1, D2, D4 and D5, completed (review 5)

- **D1-OBS's thresholds by their formulas:** max |T − Q| / b ≤ max |C_id − Q| / b ÷ 3 (on the archive 37.5676378941 / 3 =
  12.5225459647 b); count ≤ ⌊652 / 3⌋ = 217. The frozen inputs: W4b-2u E (sha256 `2e6edcef…abb18`), 1,640 keys with identical budgets on
  C_id, H and Q.
- **D2:** all seven scored cells must pass (wall at 24, 36, 48, 60 with 40 eligible items each; storage at 36, 48, 60 with 39, 40, 33).
  The wall cells hold 20 `iii_out` and 20 `iii_net` items each: related measurements, not 40 independent ones. **The outlet is not scored
  by construction** (at most three comparable items per cell, `iv_in`, `iv_out`, `iv_net`): D2 supports no claim of outlet improvement.
- **D4, staged:** **D4-primary** (C0 and D80) is required for the decision and is evaluated before D160 and D320 run; **D4-sensitivity**
  (D160 and D320) gates D5 only (D5 "report unread" if it fails; the decision row is not affected).
- **D4's gate manifest (each arm):** the run reached t_end, not stopped; zero flagged chunks; every `chunk_commit` complete; the strict M43
  record valid; W4b-2f's Z gates (Z0–Z11, as in `parflow/cases/w4b2p.py`'s `gates`) with Z1 and Z11 using M47's delivered series on
  M47 arms (§11-4); W4b-2u's meter completeness and identities; M47's books (§10-2, §11-2).
- **D5:** each statistic separately for the OBS population and each dense kind: the signed maximum and minimum and the count above b of
  T − D160, D160 − D320, D320 − Q and T − H. The sequence is "decreasing" in a population if max |T − D160| > max |D160 − D320| there.

### 11-6 Tests, added (review 6)

Before any native run, in addition to §5 and §10-6:
- **Aitken isolation:** changing only the capture part leaves the weight computed from identical existing components unchanged.
- **Archive semantics:** the capture part's raw unit (m³); the combined convergence and the limiting component recorded; the in-memory
  and the stream records equal.
- **Commit failure:** a failure after partial bookkeeping and around the event publication; the incoming carry and the rejected
  diagnostics preserved; the reader's treatment of an incomplete `chunk_commit`.
- **Restarts:** both cross-handoff refusals; a legacy and a malformed checkpoint; a resumed run equal to the uninterrupted one with the
  M44 suffix.
- **Applicability:** a binding cap, a policy scale below 1, a spill and a return each make the affected report "unread (applicability)",
  never a false score.
- **§11-1's oscillation** as an expected flagged chunk.

### 11-7 D1's two targets, labelled apart (review 10)

The words "the method's ideal ratio" and "its best case" (§10-7, §10-10) are withdrawn. **The maximum target** (⅓) is motivated by
§10-7's illustrative linear-delay model. **The count target** (⅓ of the exceedances) is an additional, much stronger chosen requirement:
dividing every archived C_id − Q difference by three gives 12.5225459647 b but leaves 544 exceedances (about a ninefold reduction would
be needed to reach 217). Neither is an established bound.

### 11-8 Enforceable execution limits (review 12)

- **A hard deadline per arm:** each native run is a child process with the arm's wall cap (C0 and D80 180 min, D160 240 min, D320 360
  min); at the cap the driver terminates it, records the termination and the time, and the arm is unread. The inherited chunk-end stop
  stays as an earlier soft stop. **The package's allowance:** 16 h of native runs and 75 min of meters, at most.
- **Disk:** at least 50 GB free before each run and at each chunk-end soft check; below 20 GB the run stops, recorded.
- **Flags:** the inherited stop after the third flagged chunk (W4b-2u's `STOP_FLAGGED` = 3) stays; D4 requires zero.
- **Validity, not efficacy, gates the fine arms:** D160 and D320 run after D4-primary passes, whatever D1–D3 read.
- **D3's timer** runs from before the host's construction to after the arm's last record is written (the stage's wall); the inner
  `run_logged` time is reported apart.
- **The binding:** the ParFlow executable and its libraries by content hash (W4b-2z's manifest machinery), the source closure and the
  configuration, verified at each stage's start and end.

## 12. Amendment before B (Arik's call, 2026-11-18)

### 12-1 M47 under the axial capacity law

**The conflict.** W4b-2u's C_id, H and Q run with `capacity_law="axial"` (M24): `w4b2.py:506` (`v4_kw`) sets it, and the iterate-stream
headers of all three arms show it. §2 keeps each reference's settings except the handoff, but §11-3 refuses M47 with "axial", because the
axial cap uses the accepted exchange, which the plan does not have. So D80, D160 and D320 would be refused at construction. I found this
during the build, before B and before any native run. No gate has been read.

**Arik's call:** "Amend: allow axial (Recommended)".

**The amendment.** §11-3's refusal of `capacity_law="axial"` is withdrawn. Under "axial", the plan (§10-1) uses the host step's M24 cap
at the chunk-start state: ((V_max − V_k) / dt + q_out(V_k) + max(−link inflow(V_k), 0) + max(E_k, 0)) / (n · area), with E_k the last
booked accepted exchange (zero before the first booked chunk; a restart reads it from the checkpoint). The plan stays a predictor. Each
iterate still books the capture that the host evaluates, at the network's end state with that iterate's accepted exchange (§10-3), so
the carry, the residual, the commit, the books and every reading are unchanged. On the landed archive the cap never binds (§10-1), so
there the plan equals the starting sump pond under either law.

**The tests (written after the code change, before B):** D26, the axial plan against independent arithmetic, with a nonzero exchange and
a binding cap; D27, an axial M47 run on the full and the partial mock: the books, convergence, the evaluated drain against the M24 cap at
each iterate's end state with its accepted exchange, and the plan against the chunk-start arithmetic. D14 no longer lists "axial".
