# W4b-2f pre-registration — the completion of W4b-2p's registered contract (archive only)

**Date:** 2026-11-14, registered before any build or run.

**Parent:** the W4b-2p record (`validation/sanity/W4b-2p_pathway__2026-11-14.md`) §13: Codex's landed review, two runs
(`validation/sanity/W4b-2p_critical_review__2026-11-14_run1.md` and `_run2.md`, untracked), with the defects in §13.3 and the next step in
§13.5. The W4b-2p prereg (`docs/plans/2026-11-13-W4b-2p-pathway-prereg.md`, as amended in its §13, with its deviations §12-1 to §12-4).

**Registered on Arik's** "Correction package (Recommended)" (2026-11-14). The order: this registration, then a Codex review of it, then the
amendments, the build (tests first), the stages B, G, Z, L and S, the record, Codex's landed review, and Arik's call.

**Status:** FINAL when committed. Deviations go in §8 before the affected gate or reading is evaluated. **LANDED 2026-11-15** (record `validation/sanity/W4b-2f_completion__2026-11-15.md`; attempt 1, no stage failed): **"supported"** -- E1-E8 pass with E1 on the fixed contract O1-O16; R2 'no unexpected difference' (expected: the fate rule 4,274 values, L_KQ/L_TQ classifications 2); Q1-Q6 hit; W4b-2p's counts and margins unchanged (outlet chunk clause 9/13). **Codex's landed review integrated 2026-11-15** (record §10; review untracked, sha256 a4b4b641...): 'Do not accept' as the completion -- the landed outputs omit O14's Z6/Z10 tolerances and E1's check does not enforce O1-O16 (nine corruptions pass; Z6 and the Z10 halves not E1 gates) -> the registered row reads **'incomplete (E1)'**; the accounting numbers reproduce independently. **Attempt 2 LANDED 2026-11-15** (record §11; `~/parflow-runs/w4b2f/attempt2/`; §8-2): **'supported'** -- E1 by content with S's recounts, operative on Z3c, Z6 and the 59 C_S halves; R2 over every §9-6 field 'no unexpected difference' ((a) 308,586, (b) 12,676, (f) 1,152 values); Q1-Q6 hit; all arrays equal attempt 1's. **Codex's landed review of attempt 2 integrated 2026-11-15** (record §12; review untracked, sha256 876b46bb...): 'Do not accept' as the completion -- E1 still accepts a changed boundary row fate, a stored Z6 maximum, emptied R contents, None R2 fields and fractional offsets; R2 omits window extrema/increments/entries, Z6/Z10 records and duplicates, and (b)/(c) are not value-checked; S lacks the S -> arrays edge; test-matrix gaps. The accounting is verified again (all 16,605 boundary fates against the arithmetic). **Attempt 3 LANDED 2026-11-16** (record §13; `~/parflow-runs/w4b2f/attempt3/`; §8-3): **'supported'** -- E1 by S's full recomputation of L (leaf by leaf, every array) beside §9-1's identities; R2 one generic comparison of L, Z and the arrays, 'no unexpected difference' ((a) 303,396, (b) 12,687, (f) 3,921,124 leaves); Q1-Q6 hit; arrays equal attempt 2's; L_KQ/L_TQ boundary books restored. **Codex's landed review of attempt 3 integrated 2026-11-16** (record §14; review untracked, sha256 6e32a710...): 'Do not accept yet' -- E1 complete (every probe rejected); R2 skips the key arrays and the common-host identity, uses 1e-12 for OBS d and mm, grants a NaN aggregate; test gaps (S edge deletions, host_common coverage, each real failed reader result). **Attempt 4 LANDED 2026-11-17** (record §15; `~/parflow-runs/w4b2f/attempt4/`; §8-4): **'supported'** -- R2 with the key arrays, the (p, t_d) identity, exact item and mm values and strict aggregates: 'no unexpected difference' (counts as attempt 3); the chain audit clean; outputs equal attempt 3's; Q1-Q6 hit. **Codex's landed review of attempt 4 integrated 2026-11-17** (record §16; review untracked, sha256 cdc030e8...): 'Accept with corrections' -- only R2 and test gaps remain (aggregates accepted within 1e-12; host_common not in A4; B2's assertion not edge-specific), so under §8-4's stop rule **the completion is CLOSED**: attempt 4's 'supported' is W4b-2f's reading, with those stated limits. No attempt 5. Next: Arik's call on a timing-intervention registration. **Amended 2026-11-14, before the build,** on Codex's prereg review (§9): a fixed output contract for E1 (O1-O16); the output definitions completed; the invariants scoped and the permitted corrections listed (the fate rule restored to W4b-2p §4.2); Z11's evidence table; three binding mechanisms; R2 specified; Q7 withdrawn; a scoring table; a test matrix; one corrected driver (w4b2p.py), not a copy; units by field path.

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
- **Changed:** **[Amended 2026-11-14 by §9-3]** the implementation, as C1–C7 below (record §13.3). Nothing in C1–C7 can change a fate, a carry state, a label or a count
  that W4b-2p computed; it adds outputs, checks and enforcement.
- **W4b-2p's records stay as written.** Its registered row stays "incomplete". This package's row is its own.

**Not in this package:** any native run, replay or meter; any run-path code; a timing method; a change of any rule above.

**Archive:** `~/parflow-runs/w4b2f/` (fresh). Read only: the inputs of W4b-2p (as its F12 and B's discovery), and W4b-2p's attempt-3
records (F2).

## 0. Facts read at registration (NOT predictions)

- **F1. W4b-2p's result is known.** **[Amended 2026-11-14 by §9-7]** Its attempt-3 records hold every value that W4b-2f recomputes: the gates (all pass on six arms), the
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
- **The driver** **[Amended 2026-11-14 by §9-10]** is a new file, `parflow/cases/w4b2f.py`: W4b-2p's driver as landed (`f194d5e`), copied and corrected by C1–C7. W4b-2p's
  `w4b2p.py` stays as landed. **The tests** are a new file, `network/tests/test_w4b2f.py`, with W4b-2p's tests carried and extended (§5).
- **B** runs `test_w4b2f.py`, `test_w4b2p.py`, `test_w4b2l.py` and `test_w4b2u.py`.

## 2. The completions (C1–C7; record §13.3)

**C1. The missing outputs, written.** L writes, in its record or in its arrays (with the schema of C1-i):
- a. **M46 per arm:** at every M43 sample, per row, the cumulative numerical residual ε, the cumulative capped and uncapped exchange
  (Ex^cap, Ex^unc), and the sample time (n samples: 3,280 on C_id and R_h, 3,360 on H, 3,520 on Q and Q_T, 6,720 on Q_K).
- b. **The dense signed carry shares** **[Amended 2026-11-14 by §9-2, §9-3]** s_Q = ΔQ / D for V, Ex and Out in total, and for V_r per row (D_r = Δdel_r + l_r), at every sample of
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
- i. **The arrays' schema:** **[Amended 2026-11-14 by §9-1]** L holds, for every array key, its dimensions, its unit (m³, d, ratio, index, state) and its meaning. S opens the
  arrays and validates them against it.
- j. **L's "unavailable" list** is corrected to §13-10's wording (the exceptions named: L_QH's fine boundaries, the common C/H host step
  ends, the readable halves; the host exchange against the network's under the booked convention).

**C2. The output inventory, by content.** **[Amended 2026-11-14 by §9-1]** S's inventory check opens the arrays and checks each schema key with its shape; recounts every
OBS and dense mapping item against the recomputed lists; requires every listed payload to be present and non-empty (a window's
trajectory with its 40 · chunks + 1 samples, each host-path chunk with its steps, each mapping's item list with its declared count); and
checks each record's required keys. Any defect makes the package "incomplete (the output)".

**C3. The gates fail closed.** **[Amended 2026-11-14 by §9-4]**
- Z7 fails on a retained record whose `k`, `t`, `dt`, `inflow`, `E_proposal`, `accepted` or clip is missing or nonfinite. A missing clip
  is not read as zero.
- Z8 fails on any nonfinite meter or pieces-meter value.
- Z10 makes a half unread on a nonfinite piece duration or time.
- Z11 fails when any of its evidence is missing.
- Z4 is part of each arm's pass, so E1 requires Z4 on every arm.
- An arm that fails Z11 makes every comparison with it "incomplete (Z11)": no supply reading is labelled.
- Every maximum is taken so that a nonfinite value makes the gate fail; a finite earlier value never hides it.

**C4. The binding, enforced.** **[Amended 2026-11-14 by §9-5]**
- Every stage after G hashes every archive file that it reads (its read registry) and compares the hash with G's; a difference or a file
  that G did not hash refuses the stage.
- Every required digest edge (G of B; Z of B, G; L of B, G, Z; S of B, G, Z, L) must exist; a missing edge refuses the stage.
- Generated records are admitted by an exact list of names (§1), plus the attempt-record pattern, not by a name pattern.
- B records the version of every distribution that the discovery's environment files belong to (`importlib.metadata`).

**C5. The tests** (§5).

**C6. The scoring.** **[Amended 2026-11-14 by §9-8]**
- P2 is scored from R's complete per-comparison results, with no truncation. Any state that begins "unread" makes it unscored.
- P4 is scored from Z10's states.
- A prediction whose prerequisite evidence is missing is unscored.
- The predictions of §4 are scored the same way.

**C7. The units and the records.** **[Amended 2026-11-14 by §9-11]**
- Every numeric field of every record (B, G, Z, L, S and the attempt records) carries its unit, and the check finds numbers inside mixed
  numeric/null lists.
- A successful stage's outcome is "success".
- A failure attempt record holds the power record.
- L_KQ and L_TQ carry books only: no fate, carry state or label.

## 3. The decision (S)

As W4b-2p §13-5, unchanged (E1–E8, the precedence, the next steps), with C2's inventory in E1. Beside it, S writes:
- **R2, the regression against W4b-2p (F2):** **[Amended 2026-11-14 by §9-6]** every value that W4b-2p's attempt 3 wrote and W4b-2f also writes is the same: terms within
  1e-12 L, labels, states and counts exactly. A difference is a finding, recorded with its location. It does not stop the decision.
- W4b-2p's R (the reproduction of W4b-2l), as before.

## 4. Predictions (registered; separate from the readings) **[Amended 2026-11-14 by §9-7, §9-8]**

| | prediction | clauses | dependencies | novelty |
|---|---|---|---|---|
| **Q1** | the gates pass, the stricter ones of C3 included | each gate per arm and pair | none | a reproduction (W4b-2p; F3) |
| **Q2** | R2: W4b-2f reproduces every value of W4b-2p's attempt 3 | each record's values; labels; counts | Q1 | a reproduction |
| **Q3** | E1 passes with C2's inventory | each output of C1 and C2 | Q1 | new (the completion) |
| **Q4** | E2–E8 pass with W4b-2p's counts | each clause | Q1 | a reproduction |
| **Q5** | the decision row is "supported" | the row | Q1–Q4 | follows |
| **Q6** | the new checks hold: the windows' arrival recomposition ≤ 2e-10 m³; ε's prefix ≤ 1e-12 m³ per chunk (as Z7) | each | Q1 | the second is informed (W4b-2p Z7) |
| **Q7** | on L_QH's 161 fine boundaries, the supply is timing-led at ≥ 2/3 of those in the constant-rain chunks | the share | Q1 | informed (W4b-2l's L_QH fine supply labels) |

## 5. The tests (written before the code) **[Amended 2026-11-14 by §9-9]**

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

## 6. Costs and conduct **[Amended 2026-11-14 by §9-12]**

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

**8-1 (2026-11-14, a build note, logged before B; no rule changes).** Written during the build, before B:
- **A test added to the matrix of §9-9:** `test_TI_F3_a_dry_run_on_the_real_archive_gives_every_field_and_array_a_unit_and_passes_the_binding`
  (`test_w4b2f.py`). It runs a cold discovery and then G to S on the real archive into a temporary directory. It asserts only the stage
  outcomes, the unit of every record field and array, the contract's completeness and the binding. It prints no reading, and it removes its
  outputs. The reason: W4b-2p's attempts 1 and 2 failed their units check on fields that only the real archive has (W4b-2p prereg §12-3,
  §12-4). The dry run computes S's decision before the registered S. The predictions (§4) and the rules were fixed before it, and its
  outputs are not read.
- **Test updates (§9-10):** `test_w4b2p.py`'s T20 checks E1's inventory with `contract_check` (O1–O16), because W4b-2p's
  `inventory_check` read L's own flags and expected labelled dense readings on L_KQ and L_TQ (§9-3 (a)). That function is removed from the
  driver; S never called it. The OBS fixture writes Python floats (TI-F2's type check found numpy floats in the fixture).
- **Robustness in S (§9-1):** on a malformed L, R2's comparison, the pathway counts and the qualifiers are recorded as "unread (error)"
  and do not stop S; the contract then fails E1. On a well-formed L they are computed as registered.

**8-2 (2026-11-15, after Codex's landed review of attempt 1; Arik's call "Full repair, attempt 2 (Recommended)").** Attempt 1
(`~/parflow-runs/w4b2f/attempt1/`) stays as written and historical; its row reads "incomplete (E1)" (record §10). Attempt 2 repairs record
§10.2 items 1–9 in the review's order. **No scientific rule, population, threshold, floor, label, clause, precedence or prediction
changes.** The repairs implement §9 as registered:
1. **E1's content check is written from §9-1's table** and does not trust L's own declarations or stored maxima:
   - O1: every M46 array finite; the offsets equal M43's; the chunk-local prefix of ε recomputed from δε; Ex^cap + Ex^unc = Ex.
   - O2: the total and the row recompositions recomputed from the stored volumes.
   - O3: every share, total and row, recomputed from ΔQ and D with an absolute tolerance of 1e-12 only (no relative tolerance); NaN
     exactly where D = 0.
   - O4: every fate, carry state, label and regime label at the canonical samples recomputed from the stored volumes under the registered
     rules (a stronger check than "permitted states only").
   - O5: each window recomputed from L's boundaries and arrays and compared field by field.
   - O6, O7, O8, O9, O13, O15: S loads the arms (the inputs bound by G) and recounts the host paths, the common C/H host step ends with
     their books, L_QH's fine readings, the halves, T_c (with its identity against E's 48 T_c items, and each comparison's T_c as x − y)
     and the regime; each is compared with L's record and arrays.
   - O12: the pathway table recounted from L's arrays and records. O16: R and R2 present, each with its registered parts.
   - S's descriptive outputs (the pathway and the qualifiers) that are unread make E1 incomplete.
2. **E1 is operative on Z6** (every comparison's recomposition), **on Z10 for the 59 C_S halves** and on Z3c (W4b-2p §13-5's E1 text).
   **O14:** Z6's and Z10's tolerances are recorded with them.
3. **R2 implements §9-6:** every listed field by stable identity over the union of both records' identities (a deleted boundary, half,
   item, array or gate is a finding); the expected class (b) is granted per value only where W4b-2p's state was "undefined (supply below
   the floor)", the new state is "fed" or "opposed" and 0 < |D| < the floor; (a) and (c) likewise per value; counts per value. *Clarified 2026-11-15, before B:* (b) also covers W4b-2p's "undefined
   (supply below the floor)" where D = 0, which the restored rule names "undefined (no supply difference)" (W4b-2p §4.2); the toy
   baseline showed this case.
4. **Fail-closed:** retained vectors and contact books exactly 19 entries, one-dimensional; Z8's finiteness over all six domain books;
   both pieces' time and duration in the halves; Z11's source check includes `Coupler`'s `supply` default None.
5. **Binding (§9-5):** each stage admits exact generated paths only, its own list; B records the digests of its discovery JSON and JUnit
   XML, and G verifies them; each stage records its environment's distribution versions and its unmapped environment files (allowed only
   under `sys.prefix` or `sys.base_prefix`); no hashing pause outside G's directory digests and the producer inventory (the closure files
   are read under the hook, as their registered class).
6. **The scoring follows §9-8's dependency table and outcome rule:** Q4's clauses on the Z of their arms, E4 by phase subclause; Q6 on Z7
   of every arm, with an unread window scored "unscored", not dropped.
7. **The tests** add the matrix cases that the review lists (§10.2 item 7), replace the tautology in `test_w4b2l.py`, delete every digest
   edge, perturb a frozen review document in the toy, and build the toy R2 baseline with W4b-2p's landed driver (`f194d5e`).
8. **Units:** `sh_max` in m³.
9. **Costs:** B records its cost; `bytes_read` is described as the sum of each recorded file's size once (not actual I/O; paused hashing
   excluded); L's end and cost come after its arrays are written.

Attempt 2 runs in a fresh `~/parflow-runs/w4b2f/attempt2/` (`ATTEMPT = 2`) and does not read attempt 1. The order: this entry
(committed) → the tests (committed, failing) → the code → B → G → Z → L → S → the record (a new section) → Codex's landed review → Arik's
call.

**8-3 (2026-11-15, after Codex's landed review of attempt 2; Arik's call "Attempt 3, generic design (Recommended)").** Attempt 2
(`~/parflow-runs/w4b2f/attempt2/`) stays as written and historical; its completion is not established (record §12). Attempt 3 replaces
the family-by-family checks with generic ones, so that no output family can be left out. **No scientific rule, population, threshold,
floor, label, clause, precedence or prediction changes.**
1. **E1, by recomputation:** S recomputes L's whole record and every array from the inputs that G binds (the same functions that L calls)
   and compares every leaf with L's: numbers exactly (NaN with NaN), states and labels exactly, list lengths and identities exactly. The
   fields of conduct (provenance, start, end, power, cost, reads, units, consumed, the arrays' digest and schema, the stage, the package,
   the attempt, the outcome) are not leaves of the comparison. Each difference is named by its path and mapped to its output id of
   §9-1. S also recomputes Z's gates and compares every leaf of Z's record. §9-1's identity checks (attempt 2's, §8-2 item 1) stay, as
   the independent arithmetic. Added: every identity unique (boundaries by p, halves by parent, fine readings by j, items by key, samples
   by key); the M46 offsets of an integer type; R2 and R checked for their registered parts and types.
2. **R2, one generic comparison (§9-6):** every leaf of L's record, Z's record and every array, matched by identity over the union of
   both records: list entries by their identity field (p, parent, j, key or id), the comparison arrays' rows by their canonical keys, the
   dense mapping's rows by (p, j, observable, row), and vectors element by element (each element one value). A duplicate identity is a
   finding. Tolerances by the leaf's unit (UNIT_PATHS, ARRAY_UNITS): L 1e-12, m³ 1e-15, d 1e-15, ratios 1e-12, the rest exactly. Not
   compared: the fields of conduct (as item 1) and the explanatory text fields (`why`, `reason`, `note`, `source`, `error`), which carry
   no value. One alias: W4b-2f attempt 1's `prop_m3d` for W4b-2p's `prop_m3/d`. The expected classes, each per leaf and checked against
   the values: (a) a classification leaf of L_KQ or L_TQ absent in W4b-2f; (b) a fate where W4b-2p wrote "undefined (supply below the
   floor)" and W4b-2f's state equals the registered rule (W4b-2p §4.2) applied to W4b-2f's own ΔQ, D and floor at that leaf, with
   0 < |D| < the floor ("fed" or "opposed") or D = 0 ("undefined (no supply difference)"); (c) a share where W4b-2p wrote none and
   W4b-2f's equals ΔQ / D within 1e-12, with 0 < |D| < the floor; (f) a leaf that W4b-2p did not write. A fate or share leaf whose ΔQ
   and D cannot be found is unexpected.
3. **Binding:** S's `consumed` holds the S → arrays edge; the unmapped environment-file lists are complete.
4. **The tests (written before the code):** corruptions of sampled leaves in every section of L's record, of Z's record and of the arrays
   each make E1 incomplete and R2 differ; the review's cases (a boundary row fate, a stored Z6 maximum, R's contents, None R2 fields,
   fractional offsets; window extrema, increments and entries, a half's books and state, a duplicate identity, a wrong-sign fate, an
   infinite share, two changed row values counted twice); S's edges; a nonzero residual prefix; the real reader's unread mapping states
   carried to E1 and the scoring; the nonfinite variant of each required retained field.

*Clarified 2026-11-15, before B (the generic R2 on the toy, against W4b-2p's landed driver, showed these):*
- **A regression of attempts 1 and 2, repaired:** for L_KQ and L_TQ they dropped the boundary books (the regime split's volumes and the
  capture split) with the classifications. §9-3 (a) removes the fates, carry states (with their shares), row fates and labels only.
  Attempt 3 writes those books again. Class (a) is then the classification leaves of L_KQ and L_TQ: fates, carry, row fates, the
  regime label, labels, and the dense chunk states and their counts.
- **Fields that W4b-2f moved or redefined, compared by value:** W4b-2p's `host_paths.common_C_H` is W4b-2f's `host_common`; W4b-2p's
  window extrema `max_abs_L` and `at` are |`cumulative.value_L`| and `cumulative.at` under §9-2's signed definition.
- **The aggregates of fate states** (`dense.fates_tot`, `obs.*.by_fate`, `dense_map.*.by_fate`, `dense_map.*.fed_share`) change with
  (b): expected where each equals the count (or share) of W4b-2f's own states, a state absent in W4b-2f counting 0.
- **`unavailable`** (L's list of the quantities not available) is explanatory text, reworded on W4b-2p's review (record §13.2): not
  compared.

Attempt 3 runs in a fresh `~/parflow-runs/w4b2f/attempt3/` (`ATTEMPT = 3`) and does not read attempts 1 or 2. The order: this entry
(committed) → the tests (committed, failing) → the code → B → G → Z → L → S → the record (a new section) → Codex's landed review → Arik's
call.

**8-4 (2026-11-16, after Codex's landed review of attempt 3; Arik's call "Attempt 4, then stop (Recommended)").** Attempt 3
(`~/parflow-runs/w4b2f/attempt3/`) stays as written and historical. The review found E1 complete and kept the completion "not yet
accepted" for R2 and test gaps (record §14.2 items 1–3). Attempt 4 corrects exactly those. **No scientific rule, population,
threshold, floor, label, clause, precedence or prediction changes.**
1. **R2's arrays and identities:** each comparison's key array is compared itself (present on both sides, of an integer type, equal
   exactly), before it is used for matching; the common host step ends (`host_common.at`, and W4b-2p's `host_paths.*.at`) are matched by
   the composite identity (p, t_d), so a duplicate is a finding.
2. **R2's tolerances and aggregates:** the OBS items' `d` and `b` (the item's own unit) and every mm value are compared exactly, as §9-6
   and §8-3 register; an aggregate of fate states is expected only if it is a finite number equal to W4b-2f's own count (or share), new
   or changed; otherwise it is unexpected.
3. **The tests:** an audit of every digest edge of the chain (B's two products, G, Z, L with its arrays, and S with its five edges), each
   edge deleted and each digest changed in a test; `host_common` in R2's sectional test; each actual failed result of the real reader
   (TI-F2's "unread (lists)" OBS mapping and "unread (dense values)" dense mapping) carried separately through E1 and the scoring; the
   accepted mutations of items 1–2 as negative cases.

**The stop rule (registered here, before the build):** if Codex's landed review of attempt 4 finds only R2 or test-matrix gaps (no
defect of E1, of the binding, of the scientific readings or of the conduct), the completion is closed with those gaps recorded as the
stated limits of R2 and of the tests, and no attempt 5 is made.

Attempt 4 runs in a fresh `~/parflow-runs/w4b2f/attempt4/` (`ATTEMPT = 4`). The order: this entry (committed) → the tests (committed,
failing) → the code → B → G → Z → L → S → the record (a new section) → Codex's landed review → the stop rule or Arik's call.

## 9. Amendments before the build (Codex's prereg review, 2026-11-14)

Codex reviewed this registration at `61cf74b` (`validation/sanity/W4b-2f_prereg_critical_review__2026-11-14.md`, untracked, sha256
`923569835298f2b31e0a9c43834738380ecbbf3fbcd455fc7d049ce2e9e50009`): **"Amend before building."** C1–C7 cover the seven categories of W4b-2p record §13.3, but they do not yet define a
complete, internally consistent acceptance contract. Each amendment below is registered before any build. The original text stays, with
dated markers. Where an amendment and the original differ, the amendment governs.

### 9-1 E1 validates a contract fixed here, not L's own description (review 1)

C1-i's schema becomes metadata only. The required outputs, their places, dimensions, units, permitted states and content checks are fixed
by this table. The checker is written from this table, and it does not consult L's description of itself.

| id | output | place | dimensions (on this archive) | unit | content check |
|---|---|---|---|---|---|
| O1 | M46 per arm: the sample times; per substep and row the residual δε; per sample and row the chunk-local prefix of ε, Ex^cap and Ex^unc from t = 0; the chunk offsets | arrays `m46_<arm>_*` | samples 3,280, 3,360, 3,280, 3,520, 6,720, 3,520 (C_id, H, R_h, Q, Q_K, Q_T); substeps = samples − chunks; × 19 rows | m³ (times d) | shapes; offsets equal M43's; finite; Ex^cap + Ex^unc equals M46's Ex within 1e-15 m³ at every sample; each chunk's prefix of ε at most 1e-12 m³ |
| O2 | the comparisons at the canonical samples (the five labelled; L_KQ and L_TQ books only) | arrays `<cmp>_*` | 3,201 samples ((0, 0) and (p, j), j = 1..40) × 19 rows | m³; states | the keys unique and complete; the recomposition recomputed by the checker, ≤ 2e-10 m³ |
| O3 | the signed shares s_V, s_Ex, s_Out in total and s_V, s_Ex per row (the five labelled) | arrays | 3,201 (× 19) | ratio; NaN only where D = 0 | recomputed by the checker from the stored ΔQ and D, within 1e-12 |
| O4 | the row fates of Ex (the five labelled) | arrays | 3,201 × 19 | state | permitted states only |
| O5 | the windows (5 × 4) | L | 40 · chunks + 1 samples each | L | all fields of C1-c and 9-2; the storage and arrival recompositions recorded and ≤ 2e-10 m³ |
| O6 | the host paths per arm in the chunks of §4.9 of W4b-2p, with the six domain books per step | arrays `host_<arm>_<p>_*` | the meter's steps × 19 (domain books × 1) | m³ (times d) | non-empty; their sums equal the chunk's rows (pond, drain, domain books) |
| O7 | the common C/H host step ends | L and arrays | recounted from the meters (162 here) | m³, L | the checker recounts them |
| O8 | L_QH at H's fine boundaries | L | 161 | L | j = 0..160, unique |
| O9 | the halves | L | 80 parents | L | parents 0..79 unique; each state permitted |
| O10 | the OBS mapping | L | the recomputed lists' items | — | the item keys exactly the lists' keys, unique; mapped + unmapped = all, each unmapped with a reason |
| O11 | the dense mapping | arrays and L | the lists' dense items | — | the keys (p, j, observable, row) exactly the lists', unique |
| O12 | the pathway table (with the halves and P's labels) | S | per comparison and phase | count | recounted by the checker from L |
| O13 | T_c per arm at the 8 endpoints (totals), and per comparison | L | 6 × 8 | m³ | its identity against E's 48 T_c items |
| O14 | every gate's tolerance | Z | each gate | as the gate | present |
| O15 | the regime per arm and the mismatch counts | L | — | m³, count | recounted by the checker |
| O16 | R and R2 | L, S | — | — | §9-6 |

Unread or unmapped evidence with a reason is a reading; a missing or malformed output is "incomplete". The negative cases of §9-9 include
deleting both a payload and its schema entry, a wrong shape with a matching false declaration, duplicated samples, and a finite but
incorrect recomposition.

### 9-2 The output definitions, completed (review 2)

- **ε:** O1 holds the residual per substep (δε) and its prefix inside each fine chunk. The prefix restarts at each chunk's start, as M46
  defines it; the chunk offsets locate the restarts. Ex^cap and Ex^unc accumulate from t = 0.
- **The host books at the common C/H host step ends:** the accumulation starts at the parent chunk's start on both arms. H's second fine
  chunk continues from its first.
- **The per-arm host paths** (O6) include the six domain books per step (`dom_dS`, `dom_dSs`, `dom_dPond`, `dom_osum`, `dom_src`,
  `dom_rain`).
- **The shares** are on the 3,201 canonical samples, with rows 0–18 in order and s = ΔQ / D. A share is NaN only where D = 0, at the
  boundaries and at the dense samples alike (§9-3 (b)).
- **The row observables** are V_r and Ex_r (fates and shares, with D_r). The outlet is on row 18 only, so its row is the total.
- **The windows:** the extrema of each total and each row are given both for the cumulative values and for the increments since the
  entry: the signed value at the largest magnitude, the earliest sample on a tie.
- **T_c:** totals only, at the 8 endpoints, within 1e-12 m³ of E's T_c items. It is a family of the class identities: a failure makes the
  T_c items unread, not E1, as Z9 in W4b-2p.
- **P's labels in the pathway table:** all P items of S_HC and S_QH, grouped by the phase of their endpoint's parent boundary (24: FW; 36,
  48: filling; 60: outlet phase; 73, 76, 78, 80: after the storm). Fate counts and carry counts are reported separately.

### 9-3 The invariants and the permitted corrections, separated (review 3)

The claim that "nothing in C1–C7 can change a fate, a carry state, a label or a count" is withdrawn.
- **Unchanged:** every scientific rule of W4b-2p as registered. On the valid attempt-3 inputs, **the five labelled comparisons' terms,
  labels, carry states, chunk states and clause counts are expected to be invariant.**
- **The permitted corrections** (each an expected difference in R2):
  - (a) L_KQ and L_TQ lose their fates, carry states and labels (W4b-2p §13-13).
  - (b) **The fate rule is restored to W4b-2p §4.2.** A fate is "undefined" only where D = 0. W4b-2p's implementation used the carry test's
    floor (|D| < b_f) for the fate as well; that is an implementation deviation from §4.2, found by this review. The carry test keeps its
    registered floor (§13-5). This changes fate states, not carry states, where 0 < |D| < b_f: P13's fed share and the mappings' fate counts
    can change. E6's peaks (|D_18| above the floor) do not.
  - (c) The shares are reported wherever D ≠ 0, the same rule at the boundaries and at the dense samples (none is nulled for a
    below-floor D).
  - (d) C3's suppression where evidence is invalid (none is expected on this archive).
  - (e) C6's scoring.
  - (f) The new outputs and structural counts.

### 9-4 Z11's evidence, and the shapes and cardinality (review 4)

| evidence | source | allowed default | missing or corrupt |
|---|---|---|---|
| `drain_q_hat_weight` = 0.0 | the `Coupler(...)` call in `w4b_ladder.coupler_for`, which `run_coupled` calls | none | fail |
| no supply term | no `supply` keyword in that call, and `Coupler`'s `supply` defaults to None | none | fail |
| `on_limit` = "flag" | each arm's `iterates.json` feedback | none | fail |
| no `hold_rate` halving | the feedback's `halving` | absent means "registered" (`coupler.py`: `fb.get("halving", "registered")`) | a value other than "registered" fails |
| no feedback halving | each retained record's `attempt` = 0 | none | fail |
| the delivery | retained `inflow` × dt = the checkpoint's `removed_prev` within 1e-15 m³ | none | fail |
| Z5 | W4b-2p's gate | none | fail |

- **Retained records:** exactly one per chunk k = 0, …, n − 1, with an integer `k` (a duplicate or a gap fails). `inflow`, `E_proposal`,
  `accepted` and `E` have one entry per segment (19). `wl.books`'s `wet_in`, `wet_out`, `G` and `clip` have 19 entries. Everything is
  finite.
- **Suppression:** an arm that fails Z11 keeps its books (the terms) in every comparison. Its supply labels, fates, carry states, regime
  labels, halves, window labels and mapping labels are "unread (Z11)", and E1 fails.

### 9-5 Three binding mechanisms (review 5)

1. **The scientific archive inputs:** found by B's discovery. Every later stage hashes each one that it reads and compares the hash with
   G's.
2. **The generated predecessors:** an exact list of paths per stage. B writes `W4b2f_B.json`, `W4b2f_B_discovery.json` and
   `W4b2f_B_tests_junit.xml`; G, Z and S write their record; L writes `W4b2f_L.json` and `W4b2f_L_arrays.npz`. Attempt records are named
   `W4b2f_<record>_attempt_<id>.json`. The stage logs that the shell writes are never read. Each is bound by the required digest edges,
   L → arrays and S → arrays included.
3. **The external reads:** the closure's files (hashed against B's closure), the frozen review documents, the Python environment and the
   named system files.
   - Every stage records the versions of the distributions that its environment files belong to (`importlib.metadata`) and compares them
     with B's.
   - An environment file that no distribution claims is listed as "unmapped". It is allowed only under `sys.prefix` or `sys.base_prefix`.
   - Any other external read refuses the stage.
- The hashing pause stays limited to G's directory digests and the producer inventory (W4b-2p §12-1 item 1).

### 9-6 R2's specification (review 6)

- **Compared, by stable identity:**
  - per labelled comparison, at each parent boundary: the 25 terms (L, within 1e-12 L), the labels, the row values (L) and labels, the
    fates, the carry states (exactly) and shares (within 1e-12), the regime split (L) and the capture split;
  - the dense arrays by canonical key: volumes within 1e-15 m³, states exactly;
  - the chunk states; the windows' W4b-2p fields (L, within 1e-12 L); the halves' terms and labels;
  - the OBS and dense mapping items by key (family, label, fate; d exactly);
  - the host-path arrays (m³ within 1e-15; times in d within 1e-15);
  - the regime per arm; R's state;
  - Z's gate states, and their maxima within 1e-15 in each gate's unit.
- **Excluded:** provenance, times, hashes, outcomes, the attempt number, the HEAD, paths, test counts and wall times.
- **Expected differences:** §9-3's corrections (a)–(f), and the decision field. W4b-2p's S wrote "supported"; W4b-2p's record states
  "incomplete"; W4b-2f writes its own row. All three are reported, each as what it is.
- **The counts:** a baseline field that W4b-2f does not write is a finding. Differences are counted completely, per comparison and per
  family; only the display is truncated.
- **Its effect:** R2 does not block the decision. An unexpected difference makes the record unable to claim that the completion reproduces
  W4b-2p.

### 9-7 The predictions, relabelled (review 7)

- **F1 is narrowed:** attempt 3 holds every value of the outputs that it wrote, not the missing ones.
- **Disclosed:** the review's diagnostic counts of L_QH's supply labels at H's fine boundaries are 92/118, 91/118 and 94/121, under three
  rules for which boundaries belong to the constant-rain chunks.
- **Q7 is withdrawn:** it would re-tabulate known labels. O8 reports L_QH's fine readings.
- **Q1:** the gates pass, with the 74 read halves and the six odd halves unread (a reproduction).
- **Q2:** R2 finds no unexpected difference (a reproduction).
- **Q3:** E1 passes. This is an implementation-completeness check, not a scientific prediction.
- **Q4:** E2–E8 pass with W4b-2p's counts (a reproduction).
- **Q5:** the decision row reads "supported". It follows; it depends on the evidence of Q1 and Q3, not on the outcomes of Q2 or Q4.
- **Q6:** the windows' arrival recomposition is at most 2e-10 m³ (new), and the prefix of ε at most 1e-12 m³ per chunk (a reproduction:
  4.49e-14 m³).

### 9-8 The scoring (review 8)

- **The outcome of a prediction:** "hit" when every clause is evaluated and true; "miss" when at least one clause is evaluated and false;
  "unscored" when no clause is false and at least one is unavailable (its evidence is missing or its prerequisite failed).
- **The evidence dependencies:**

  | prediction | depends on |
  |---|---|
  | Q1 | none |
  | Q2 | W4b-2p's attempt-3 records present and with their F2 hashes |
  | Q3 | the inventory evaluated |
  | Q4 | each clause: the Z of its arms; for E4, Z10 on each half of its phase population (an unread half makes only that phase's subclause unscored) |
  | Q5 | B, G and the inventory evaluated |
  | Q6 | Z7 on every arm, and the windows' read samples |

- W4b-2f's S scores Q1–Q6. It does not rescore W4b-2p's P1–P13: W4b-2p's record holds them, its P11 miss included. The corrected P scorer
  (C6) is exercised by the tests.
- The tests cover mixed hit, miss and unscored aggregation.

### 9-9 The test matrix (review 9)

The toy stage-path tests write B's record with `make_B_record` (the function that B calls) and run G to S. They are described as that,
not as a full B-to-S execution. The unit tests are named apart. The matrix:
- **Serialization:** L's record and arrays reopened by S, including a payload and its schema entry deleted together, a wrong shape with a
  matching false declaration, duplicated samples, and a finite but wrong recomposition.
- **The gates:** each required field missing or nonfinite; malformed shapes; duplicate retained records; each Z11 evidence row of §9-4.
- **Z11 suppression:** carried through to the mappings, the clauses and the scoring.
- **Binding:** each digest edge deleted; a later external read; a substituted generated array; an environment version mismatch; a consumed
  archive file changed after G. The binding stays valid in the numerical and content tests, so that the intended check is reached.
- **Independent expected values:** the toy's values for ε, the host prefixes, T_c and the shares, computed in the test by direct
  arithmetic.
- **The windows and the regime:** a window whose changes cancel inside it; the exact regime-mismatch count of the toy, computed in the test.
- **R2:** an addition, a deletion, the unit conversion and a difference in the last comparison.
- **The scoring:** each Q dependency of §9-8, and the mixed aggregation.
- **The real reader (TI-F):** the named mapping states, and their effect on the inventory and the scoring.

### 9-10 One corrected implementation (review 10)

§1's copy is withdrawn.
- **The driver:** `parflow/cases/w4b2p.py` itself is corrected in a new revision. W4b-2p's landed source stays in git at `f194d5e`, its
  hash recorded in attempt 3's records.
- **The completion's identity:** the driver's constants carry it: the record names `W4b2f_*`, the directory `~/parflow-runs/w4b2f/`,
  `PREREG` = this file, and attempts numbered from 1. `DOCS` holds both preregistrations and the W4b-2p record.
- **The tests:** `network/tests/test_w4b2p.py` is updated where the corrections change an expected behaviour, and
  `network/tests/test_w4b2f.py` adds the matrix of §9-9. Both import the one driver.
- **B** runs `test_w4b2f.py`, `test_w4b2p.py`, `test_w4b2l.py` and `test_w4b2u.py`.

### 9-11 The units, by field path, and the attempt records (review 11)

- **The units table is keyed by field path patterns** (for example `carried.events.*[].b` in d, `obs.*.items[].b` in the item's own unit)
  and by array key patterns with their columns. The checker matches every numeric leaf's path; an unmatched path fails the record.
- **Every record carries its units:** B, G, Z, L, S, the discovery record and the attempt records.
- **Every attempt record holds the power record:** refusals (the preflight refusal included), failures and exceptions. If the power cannot
  be read, the record says so, with the error. Attempt records have a fixed small schema with its units, and a test shows that writing one
  cannot fail its own units check.
- **Kept from W4b-2p:** no record is overwritten, and L writes no orphan arrays.

### 9-12 Costs and limits (review 12)

- **Costs:** S opens L's arrays (about 311 MB) and attempt 3's for R2 (about 311 MB): about 2 GB of memory at most. G's 16 directory digests
  took about one minute in W4b-2p. Every stage records its wall time, the bytes it read and its peak memory (`resource.getrusage`).
- **Limits:** a "supported" row remains an accounting consistency, with the 9/13 outlet margin, correlated populations and phases chosen
  after W4b-2l. It does not establish an intervention's efficacy, and it does not justify a refinement chosen on cost alone.

### 9-13 The order

This amended registration (committed) → the build (the tests of §5 and §9-9 first, then the code) → B → G → Z → L → S → the record → Codex's
landed review → Arik's call.
