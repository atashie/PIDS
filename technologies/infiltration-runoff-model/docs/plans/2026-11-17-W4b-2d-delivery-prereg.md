# W4b-2d pre-registration — same-chunk delivery of the captured water (a timing intervention, native runs)

**Date:** 2026-11-17, registered before any build or run.

**Parent:** W4b-2f (`docs/plans/2026-11-14-W4b-2f-completion-prereg.md`; record `validation/sanity/W4b-2f_completion__2026-11-15.md`,
closed in §16): the accounting support for a timing hypothesis is accepted, with stated limits. W4b-2p record §13.5 item 2 and W4b-2f
prereg §7 leave the next step to Arik: a timing-intervention registration with the carry list of W4b-2f record §16.4.

**Registered on Arik's** "Draft timing prereg (Recommended)" (2026-11-17). The order: this registration, a Codex review of it, the
amendments, Arik's call, the build (tests first), the runs, the readings, the record, Codex's landed review and Arik's call.

**Status:** DRAFT FOR REVIEW when committed; FINAL after the amendments of the Codex review. Deviations go in §8 before the affected gate or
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

## 1. The method (M47, "same-chunk delivery")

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

## 2. Arms and stages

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

## 3. The readings and the decision (S)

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

## 4. Predictions (registered; separate from the readings)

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

## 5. The tests (written before the code)

- **Off is bit for bit:** with `handoff="lag"` every existing coupler test passes unchanged, and a toy run equals the current code's
  result bit for bit (the W4b-2u U2 pattern, `test_w4b2i.py`'s `_res_equal`).
- **The books:** on a capturing mock host (W4b-1e's `PondingHost`), the same-chunk run delivers in chunk k what the host captures in
  chunk k, within tol_cap; the totals close to 1e-12 m³; the ledger's `pending` equals the carry; a negative inflow is never delivered.
- **The iteration:** a mock whose capture depends on the inflow (through the cap) converges; one that cannot converge hits the limit,
  flags, and carries the difference; a host restore between iterates leaves no trace (W4b-2f's rollback tests).
- **The plan:** iterate 0's planned capture equals the read-back capture when the host removes the whole request.
- **Refusals:** `handoff="same"` with the prescribed mode, with `drain_q_hat_weight` ≠ 0 or with `hold_rate` halving is refused (not in
  the registered scope).
- **The driver:** the stage path on toy arms (as W4b-2f's), D0–D4's arithmetic on constructed differences, the decision rows, the units
  and the binding.

## 6. Costs and conduct

- Native runs: C0, T, T_H and T_Q, one at a time, each about 20–40 min (F4); the meters about 1.5–8 min each; E and S minutes.
- `pmset -g batt` before every launch; AC only (a battery launch needs a logged deviation and Arik's explicit authorization);
  `caffeinate -s -i`. Tests first; no closure edit during B or a run; no commit between B and S; a stage failure is followed by a
  deviation and Arik's call; no record is rewritten; the archive is `~/parflow-runs/w4b2d/` (fresh).
- A Codex run is awaited by its sentinel file, never by a line in its log.

## 7. The carry list (W4b-2f record §16.4) and this package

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

None yet.

## 9. What this does not establish

- That Q is a converged reference: D1 and D2 measure the distance to the finest available arm.
- That same-chunk delivery is the right physics: it is a numerical scheme for the same drain law; the sump-pond wait stays.
- Anything about other storms, soils or geometries.
