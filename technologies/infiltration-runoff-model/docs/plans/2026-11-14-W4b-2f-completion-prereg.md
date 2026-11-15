# W4b-2f pre-registration — the completion of W4b-2p's registered contract (archive only)

**Date:** 2026-11-14, registered before any build or run.

**Parent:** the W4b-2p record (`validation/sanity/W4b-2p_pathway__2026-11-14.md`) §13: Codex's landed review, two runs
(`validation/sanity/W4b-2p_critical_review__2026-11-14_run1.md` and `_run2.md`, untracked), with the defects in §13.3 and the next step in
§13.5. The W4b-2p prereg (`docs/plans/2026-11-13-W4b-2p-pathway-prereg.md`, as amended in its §13, with its deviations §12-1 to §12-4).

**Registered on Arik's** "Correction package (Recommended)" (2026-11-14). The order: this registration, then a Codex review of it, then the
amendments, the build (tests first), the stages B, G, Z, L and S, the record, Codex's landed review, and Arik's call.

**Status:** FINAL when committed. Deviations go in §8 before the affected gate or reading is evaluated.

**Label.** W4b-2f ("the completion").

**Units.** As W4b-2p: d, L in the JSON records (the archive and the arrays in m³), b_f = 2/9 L, b_r = 0.1/9 L. Every numeric field of
every record carries its unit (§2, C7).

## The question

W4b-2p's registered decision row is "incomplete" (E1), because its L never wrote outputs that the registration requires and its output
check did not see this (record §13.2 item 1). E2–E8 pass and reproduce independently. The question of this package: **with W4b-2p's
registered contract completed and enforced, what is the registered decision row?** The rules do not change; only their implementation.

## What does not change, and what does

- **Unchanged:** every rule, population, threshold, floor, label, share, clause (E1–E8), precedence row and prediction rule of the W4b-2p
  prereg as amended (§13) and its deviations §12-1 to §12-4; the archive inputs (W4b-2u, and the W4b-2l records of its F12). A
  difference from W4b-2p in any of these is a deviation of this package (§8).
- **Changed:** the implementation, as C1–C7 below (record §13.3). Nothing in C1–C7 can change a fate, a carry state, a label or a count
  that W4b-2p computed; it adds outputs, checks and enforcement.
- **W4b-2p's records stay as written.** Its registered row stays "incomplete". This package's row is its own.

**Not in this package:** any native run, replay or meter; any run-path code; a timing method; a change of any rule above.

**Archive:** `~/parflow-runs/w4b2f/` (fresh). Read only: the inputs of W4b-2p (as its F12 and B's discovery), and W4b-2p's attempt-3
records (F2).

## 0. Facts read at registration (NOT predictions)

- **F1. W4b-2p's result is known.** Its attempt-3 records hold every value that W4b-2f recomputes: the gates (all pass on six arms), the
  readings, E2–E8 with their counts (record §3, §4, §9), and the mappings. So the predictions of §4 are reproductions, except where marked.
- **F2. W4b-2p's attempt-3 records** (sha256), bound here as the reference of R2 (§3):

  | file | sha256 |
  |---|---|
  | `w4b2p/attempt3/W4b2p_B.json` | `2ac779bf116f900b1dbf3b6c1593a0199b17fdcf28ac0154d790bf336e048b03` |
  | `w4b2p/attempt3/W4b2p_G.json` | `ce69b52803dec582add657c256223ef93f354e247efd34981f23f8a7a3d6f1fd` |
  | `w4b2p/attempt3/W4b2p_Z.json` | `d0de864cac5693475bdf71c8a98cc7a2c634905228a4ee8fe7a695ef1e53c3d1` |
  | `w4b2p/attempt3/W4b2p_L.json` | `1f583e04d99b4a143acb7ba8905a7a1c2d7dfe343bd9efbdc50035a6be842cbf` |
  | `w4b2p/attempt3/W4b2p_L_arrays.npz` | `444c84be6f519af9f6d052369f7b9659acbd4e388c7fbdeee0306562f6fa00f3` |
  | `w4b2p/attempt3/W4b2p_summary.json` | `a9b9e3a6916dee6923c573bd2227cdb2f8b2fae5132db9e3bf8b7ac1dc561251` |
  | `validation/sanity/W4b-2p_critical_review__2026-11-14_run1.md` (untracked) | `85f91a39b8c2e40cb833e9979d8a3d58d3bf9c5d86f149ab19532c5a35e8a688` |
  | `validation/sanity/W4b-2p_critical_review__2026-11-14_run2.md` (untracked) | `214abc474d89db20271292363b1e3c544abda667c1644a186b37656e376b8e45` |

  With W4b-2p's F12 and §13-7 hashes, also frozen here.
- **F3. The landed archive has no missing or nonfinite field** in the places where W4b-2p's gates did not fail closed (Codex's review
  run 2 §2: finite retained timestamps and accepted rates, explicit zero clips, unique retained records, Z4 passing on all six arms). So
  C3's stricter gates are predicted to pass here (§4).

## 1. Stages and order

As W4b-2p §1 (as amended §13-7, §13-14, §12-1 and §12-3), in `~/parflow-runs/w4b2f/`, with the records `W4b2f_B`, `W4b2f_G`, `W4b2f_Z`,
`W4b2f_L` (and `W4b2f_L_arrays.npz`) and `W4b2f_summary`.
- **The driver** is a new file, `parflow/cases/w4b2f.py`: W4b-2p's driver as landed (`f194d5e`), copied and corrected by C1–C7. W4b-2p's
  `w4b2p.py` stays as landed. **The tests** are a new file, `network/tests/test_w4b2f.py`, with W4b-2p's tests carried and extended (§5).
- **B** runs `test_w4b2f.py`, `test_w4b2p.py`, `test_w4b2l.py` and `test_w4b2u.py`.

## 2. The completions (C1–C7; record §13.3)

**C1. The missing outputs, written.** L writes, in its record or in its arrays (with the schema of C1-i):
- a. **M46 per arm:** at every M43 sample, per row, the cumulative numerical residual ε, the cumulative capped and uncapped exchange
  (Ex^cap, Ex^unc), and the sample time (n samples: 3,280 on C_id and R_h, 3,360 on H, 3,520 on Q and Q_T, 6,720 on Q_K).
- b. **The dense signed carry shares** s_Q = ΔQ / D for V, Ex and Out in total, and for V_r per row (D_r = Δdel_r + l_r), at every sample of
  every comparison; null where |D| < the floor (the state "undefined").
- c. **The windows, completed:** at every sample where the supply split is read (the parent boundaries; L_HR's halves; L_QH's H fine
  boundaries), the arrival-source terms (a_S, a_O, a_R, a_Res, a_Sh, ΔRain) and the recomposition |c − Σ| ≤ 2e-10 m³; per row, the
  increments since the window's entry, and the extrema (|·| and the sample) of ΔV_r, Δdel_r, l_r and e_r; the signed extrema of the totals.
- d. **The host books at the 162 common C/H host step ends:** per row, on both arms and as H − C, the sump pond W, and the cumulative step
  books inside the chunk (the rain, the run-on, the infiltration, the drain, R's soil storage); and the domain books (`dom_dS`, `dom_dSs`,
  `dom_dPond`, `dom_osum`, `dom_src`, `dom_rain`).
- e. **L_QH at H's 161 fine boundaries:** the full boundary reading, as at a parent boundary (the terms, the labels, the row values and
  labels, the fates, the carry states and shares, the regime split, the capture split).
- f. **S's pathway table, completed:** the halves (L_HR's supply labels and carry states per phase) and the P items' fill-water labels per
  comparison.
- g. **T_c** per arm and comparison at the 8 endpoints (W4b-2q's partition: (i) net + the gross inflows of (ii), (iii) and (iv)), with its
  identity against E where E holds it.
- h. **Every gate record holds its tolerance.**
- i. **The arrays' schema:** L holds, for every array key, its dimensions, its unit (m³, d, ratio, index, state) and its meaning. S opens the
  arrays and validates them against it.
- j. **L's "unavailable" list** is corrected to §13-10's wording (the exceptions named: L_QH's fine boundaries, the common C/H host step
  ends, the readable halves; the host exchange against the network's under the booked convention).

**C2. The output inventory, by content.** S's inventory check opens the arrays and checks each schema key with its shape; recounts every
OBS and dense mapping item against the recomputed lists; requires every listed payload to be present and non-empty (a window's
trajectory with its 40 · chunks + 1 samples, each host-path chunk with its steps, each mapping's item list with its declared count); and
checks each record's required keys. Any defect makes the package "incomplete (the output)".

**C3. The gates fail closed.**
- Z7 fails on a retained record whose `k`, `t`, `dt`, `inflow`, `E_proposal`, `accepted` or clip is missing or nonfinite. A missing clip
  is not read as zero.
- Z8 fails on any nonfinite meter or pieces-meter value.
- Z10 makes a half unread on a nonfinite piece duration or time.
- Z11 fails when any of its evidence is missing.
- Z4 is part of each arm's pass, so E1 requires Z4 on every arm.
- An arm that fails Z11 makes every comparison with it "incomplete (Z11)": no supply reading is labelled.
- Every maximum is taken so that a nonfinite value makes the gate fail; a finite earlier value never hides it.

**C4. The binding, enforced.**
- Every stage after G hashes every archive file that it reads (its read registry) and compares the hash with G's; a difference or a file
  that G did not hash refuses the stage.
- Every required digest edge (G of B; Z of B, G; L of B, G, Z; S of B, G, Z, L) must exist; a missing edge refuses the stage.
- Generated records are admitted by an exact list of names (§1), plus the attempt-record pattern, not by a name pattern.
- B records the version of every distribution that the discovery's environment files belong to (`importlib.metadata`).

**C5. The tests** (§5).

**C6. The scoring.**
- P2 is scored from R's complete per-comparison results, with no truncation. Any state that begins "unread" makes it unscored.
- P4 is scored from Z10's states.
- A prediction whose prerequisite evidence is missing is unscored.
- The predictions of §4 are scored the same way.

**C7. The units and the records.**
- Every numeric field of every record (B, G, Z, L, S and the attempt records) carries its unit, and the check finds numbers inside mixed
  numeric/null lists.
- A successful stage's outcome is "success".
- A failure attempt record holds the power record.
- L_KQ and L_TQ carry books only: no fate, carry state or label.

## 3. The decision (S)

As W4b-2p §13-5, unchanged (E1–E8, the precedence, the next steps), with C2's inventory in E1. Beside it, S writes:
- **R2, the regression against W4b-2p (F2):** every value that W4b-2p's attempt 3 wrote and W4b-2f also writes is the same: terms within
  1e-12 L, labels, states and counts exactly. A difference is a finding, recorded with its location. It does not stop the decision.
- W4b-2p's R (the reproduction of W4b-2l), as before.

## 4. Predictions (registered; separate from the readings)

| | prediction | clauses | dependencies | novelty |
|---|---|---|---|---|
| **Q1** | the gates pass, the stricter ones of C3 included | each gate per arm and pair | none | a reproduction (W4b-2p; F3) |
| **Q2** | R2: W4b-2f reproduces every value of W4b-2p's attempt 3 | each record's values; labels; counts | Q1 | a reproduction |
| **Q3** | E1 passes with C2's inventory | each output of C1 and C2 | Q1 | new (the completion) |
| **Q4** | E2–E8 pass with W4b-2p's counts | each clause | Q1 | a reproduction |
| **Q5** | the decision row is "supported" | the row | Q1–Q4 | follows |
| **Q6** | the new checks hold: the windows' arrival recomposition ≤ 2e-10 m³; ε's prefix ≤ 1e-12 m³ per chunk (as Z7) | each | Q1 | the second is informed (W4b-2p Z7) |
| **Q7** | on L_QH's 161 fine boundaries, the supply is timing-led at ≥ 2/3 of those in the constant-rain chunks | the share | Q1 | informed (W4b-2l's L_QH fine supply labels) |

## 5. The tests (written before the code)

W4b-2p's tests are carried, with their fixtures, onto the new driver. These are added (record §13.2 item 4, §13.3):
- **Missing outputs and the content check:**
  - each output of C1 is present with its schema;
  - removing any one (in memory, or in a toy archive) gives "incomplete" with its name, as do a deleted window trajectory, an emptied OBS
    item list with its count kept, an emptied host-path chunk, a dense mapping declared empty, and an array key missing from the schema.
- **Fail-closed gates:**
  - Z7: a NaN `t`, a missing `dt`, an all-NaN `accepted`, a missing clip; Z8: a NaN pieces-meter value; Z10: a NaN piece duration;
  - Z11: each missing item of evidence;
  - Z4 failing on Q, Q_K or Q_T alone makes E1 fail;
  - a Z11 failure makes the comparisons with the arm "incomplete (Z11)".
- **The halves:** each operative condition of Z10 alone: H's timestamp, the piece duration, the storage prefix, the recomposition, and
  the `dS_sump_soil` and `over_total` aggregation.
- **Each clause failing on its own population:** for each of E3–E8, a toy variant in which that clause's units fail on the population that
  §13-5 registers, while the others pass.
- **Binding:**
  - a consumed archive file changed after G makes the next stage refuse;
  - a missing digest edge makes a stage refuse;
  - an undeclared generated record is refused;
  - B records the package versions;
  - every frozen key of F2, W4b-2p's F12 and §13-7 is perturbed once.
- **The real reader (TI-F, real archive, in memory):** a removed exceedance gives "unread (lists)" in the OBS mapping's own output, and a
  changed dense value gives "unread (dense values)" in the dense mapping's own output. The fixture's records are compared with the real
  reader's output for both the keys and the types.
- **Scoring:** R unread with an empty difference list makes P2 unscored; a difference in the last comparison is found without
  truncation; an unread half makes P4 unscored.
- **Units and records:** every numeric field of every record has a unit, inside mixed numeric/null lists included; "success"; the power
  record in a failure record; L_KQ and L_TQ hold no fate, carry state or label.
- **The inherited tautology** `b >= floor or b < floor` in `test_w4b2l.py` is replaced by an assertion against the expected budget and
  unit.

## 6. Costs and conduct

- Archive only: no ParFlow run. B (the cold discovery and the four test files: about 15 min); G (several minutes); Z and L (minutes);
  S (seconds).
- The conduct of W4b-2p, unchanged:
  - `pmset -g batt` before every stage. A launch on battery needs a logged deviation and Arik's explicit authorization.
  - `caffeinate -s -i`, with the assertion recorded.
  - No closure edit during B, and no commit between B and S.
  - A stage failure is followed by a deviation and Arik's call before any continuation; tests come first.
  - No record is rewritten, and the archive directory is fresh.
- A Codex run is awaited by its process, never by a line in its log (W4b-2p record §13.6 item 5).
- The record goes to `validation/sanity/W4b-2f_completion__2026-11-1x.md`.

## 7. What this package carries

W4b-2p's record (its "incomplete" row, the corrections of its §13, and its qualifiers) and W4b-2p's own carry list (its §11). If the row
reads "supported", the next step is W4b-2p record §13.5 item 2: Arik's call on a timing-intervention registration with that carry list.

## 8. Deviations

None yet.
