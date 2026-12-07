# W4b-3b — refine on flag (M50) and the host-abort rung (M51), then W4b-3's screen under G3: the record

**Date:** 2026-12-06 (attempt 1 ran on 2026-12-03/04, attempt 2 on 2026-12-04/06, attempt 3 on 2026-12-06). **Prereg:**
`docs/plans/2026-12-02-W4b-3b-refine-on-flag-prereg.md` (draft `af4d04a`; amended §11 `9d6713f` and §12 `835a564` on two Codex prereg
reviews; build readings §13 `eface96`; deviations §14-1 `8ea8f4e`, §14-2 `bb1c8ae`, §14-3 `1883e89`). **Build (tests first):** host
`89d5e75` / `3be3c59`; coupler `30af7ee` / `4e1a429`; ladder `2c0d211` / `f923ac8` / fix `18caeca`; driver `9ebd736`, `08b02fc` /
`07ac7bc`. **Repairs:** §14-1 tests `c569e67`, code `5818b3d`; §14-2 and §14-3 tests `851c5cf`, `52e9f37`, `f5a58f7`, code `8054db8`.
**Archives:** attempt 3 `~/parflow-runs/w4b3b_a3/` (every reading below); attempts 1 and 2 `~/parflow-runs/w4b3b/` and
`~/parflow-runs/w4b3b_a2/` (reported only). **Stage A note:** `validation/sanity/W4b-3b_stageA__2026-12-06.md` (`272c024`, `56c977e`).

**The records (attempt 3):** SA sha256 `31485f7e812c18022a42b52f7176f5ee4916e0c4daf0ff0b70858e6f1ee2d6dd`; E `ce02c1ffadac2fe4...`;
S `c9f79e21ad1e53a2...`. **Power.** Every launch of attempt 3 held its own `pmset` gate; B, every run, meter, SA, E and S launched on
AC, and every run and meter record holds AC at both ends.

## 0. The result

- **Neither rung proceeds under G3. W4b-3b is not PASS, and no stage B run is allowed.** V8 and V4 are both "not run (screen)".
  V8 fails on A1; V4 fails on A3, and two V4 references (`rc_clay_wet`, `rc_fo_clay_wet`) do not stand, as in W4b-3.
- **The mechanism passes its native gates.** N0: with `on_limit` "flag", the changed code reproduces W4b-3's chunks bit for bit in
  three arms. N50: in three arms, a refined flagged chunk equals W4b-3-diag's prescribed two sub-chunks (records, natives, states, next
  length) under the name map. N51: A1's chunk 20 refines once, the host catches one eligible abort at rung 3, rung 4 completes, and both
  children converge.
- **A0 passes.** G3 has no activity on the FO window, and A0a passes W4b-3's repaired identity against G2 on all seven parts.
- **G3 changes two screens.** A2 now reaches its end (0.9 d) with no flagged commit and passes S1–S5; under G2r it stopped on flags at
  0.184 d. A1 now passes W4b-3's abort point (0.065 d) with no abort, but stops on flags at 0.078 d. A3 stops on flags at 0.3148 d
  (W4b-3: 0.3096 d).
- **Where G3 stops:** every flagged commit in A3 and A1 is a depth-2 quarter, booked flagged at the depth limit (`max_refine` 2).
- **Predictions:** P1–P4 hit; P5, P6a, P7 miss; P6b unscored.

## 1. What ran

**Attempt 3** (`~/parflow-runs/w4b3b_a3/`, all on AC, 2026-12-06): B at `8054db8` passed (§3). Stage A's first launch refused at A0a's
start on the disk rule (no record, no run directory; §8). Stage A then ran in order: A0a, M A0a, A0b, M A0b, A4, M A4, A2, A3, A1, SA.
V8 did not proceed, so B2 and stage B did not run (§4, §7). E and S ran.

| run | case | end | commits | refinements | depth > 0 | max depth | flagged | caught aborts | rung 4 | wall |
|---|---|---|---|---|---|---|---|---|---|---|
| A0a | FOw (C_id's schedule) | reached | 80 | 0 | 0 | 0 | 0 | 0 | 0 | 23 min |
| A0b | FOw | reached | 79 | 0 | 0 | 0 | 0 | 0 | 0 | 23 min |
| A4 | rc_fo_loam_dry | reached | 189 | 0 | 0 | 0 | 0 | 0 | 0 | 43 min |
| A2 | rc_loam_dry | reached (0.9 d) | 213 | 24 | 44 | 2 | 0 | 0 | 0 | 106 min |
| A3 | rc_clay_dry | stopped on flags, t = 0.3148 d | 107 | 13 | 21 | 2 | 7 | 0 | 0 | 41 min |
| A1 | v8_open | stopped on flags, t = 0.0780 d | 38 | 14 | 18 | 2 | 5 | 0 | 0 | 31 min |

Every matched control's identity is True. The meters pass I1 and I2: M A0a 160 of 160 chunks, M A0b 158 of 158, M A4 378 of 378.
Stage A used about 4.6 h of native runs (allowance 20 h).

**Attempt 2** (`~/parflow-runs/w4b3b_a2/`, all on AC): B passed at `5818b3d`. A0a, A0b, their meters and A4's run and control ran;
A4's child then crashed while it wrote its record (§8, §14-2). Its A0a, A0b and A4 show the same G3 activity as attempt 3 (none).
**Attempt 1** (`~/parflow-runs/w4b3b/`): B failed on N50 from my gate code (§8, §14-1); N0 passed; stage A did not run.

## 2. The build

- **The host** (M51): `abort_rung` validates the deck itself, runs ParFlow with `skip_validation`, and catches a `SystemExit` only on
  §12-4's evidence (no validation error, exit code 1, the run's logs present, a last KINSOL return outside success, no "Problem
  solved"). Rung 4 runs at `100 × tol × tol_factor`. `restore()` copies its snapshot's arrays (§11-0).
- **The coupler** (M50): `on_limit` "refine" with `max_refine` 2 restores the chunk's state and runs it as two children through a forced
  queue; lineage on records and commits, `refine_meta` on checkpoints, the discarded attempt's M40 marches on the refine columns. On the
  mock, a refined chunk equals its interval prescribed as two sub-chunks on every scientific series (M3), and refine without a flag
  equals flag bit for bit (M2).
- **The driver** `parflow/cases/w4b3b.py`: G3's call (G2r with refine and the abort rung only), the N gates, the stage A runs and
  meters, SA, E and S, with W4b-3's readers.

## 3. B and the native gates (attempt 3)

The package tests 66, the network suite 1,673 with 2 expected failures, the cases suite 207; the manifest (79 source files, 765,272
comparators). **N0** (G2r, the changed code): A1, A2, A3 pass (records, natives, end state). **N50** (G3 from W4b-3's checkpoint at
the first flagged chunk, against W4b-3-diag's B2): A1, A2, A3 pass all nine parts (the parent's eight evaluations without `retained`,
the structure, both children's records and natives under the name map, both end states, the next length). **N51** (reported): in A1's
chunk 20, the parent's second evaluation (restore 1, host piece 0) failed at rungs 0–2; rung 3 dumped early, and its dump retry exited
with 17 KINSOL failures (last return 3), an eligible abort that the host caught; rung 4 completed. The parent flagged after eight
evaluations (head residual 826 at the first, 21.4 at the eighth) and refined once; both children committed unflagged.

## 4. A0

**A0a: "pass".** Zero G3 activity (no refinement, every depth 0, empty queues, no caught abort, no rung-4 run, M40's refine columns zero,
no discard). On the projected copy, W4b-3's repaired identity against G2 passes all seven parts: records, series, checkpoints, natives,
logs, stream, meter. The M49 link, the cap, the controls and the meter link pass.

**A0b: "pass".** Accepted; A5, the piece checks, the link, the meter link and the frozen 1,640-key population pass.

## 5. The screens (S1–S5)

| run | S1 | S2 | S3 | S4 | S5 | W4b-3 (G2r, SA2) |
|---|---|---|---|---|---|---|
| A4 | pass | pass | pass | pass | pass | pass |
| A2 | pass | pass | pass | pass | pass | S1, S2, S3 fail (stopped on flags at 0.184 d) |
| A3 | fail | fail | fail | fail | pass | S1–S4 fail (stopped on flags at 0.3096 d) |
| A1 | fail | fail | fail | fail | pass | S1–S5 fail (host abort at chunk 20) |

- **A3 and A1, S1:** t_end not reached; stopped on flags. **S2:** A3's flagged commits are 96, 97, 100, 101, 104, 105, 106; A1's are 17,
  18, 35, 36, 37. **S3:** "the books per decision window": the runs do not cover their windows, so the books are unread (value null).
  **S4:** "m47": A3 holds a carry of −2.44e-06 m³ below −tol_cap and a final carry of 1.58e-06 m³ (W4b-3: −3.15e-06 and 1.31e-06 m³);
  A1 a carry of −2.3e-06 m³ and a final carry of 2.44e-06 m³. **S5** passes in both (W4b-3's A1 failed S5 and M49 in S4).
- **A2:** the books over 0–0.9 d read −3.0e-05 m³ against a tolerance of 0.0134 m³.

**Where the refinements and the flags are** (t in d; depth of the refined attempt in parentheses):

- **A2:** 24 refinements from 0.1528 to 0.6042, four of them at depth 1 (0.2465, 0.3958, 0.4444, 0.4722). No commit is flagged. W4b-3's
  first flag in A2 was at 0.1528.
- **A3:** refinements at 0.1111, 0.1424, 0.1528, 0.1597, 0.2458, 0.2614 (depth 0) resolve: W4b-3-diag's first flags at 0.1111 and
  0.1424 are among them. From 0.3007 one pattern repeats every 0.006 d: a parent flags, its first child flags again, and both quarters
  of that child (about 7.4e-4 d each) are booked flagged (commits 96–97 at 0.3007, 100–101 at 0.3067, 104–105 at 0.3126); the second
  child and the next chunk converge between them. At 0.3126 the second child also flags, its first quarter (106) is booked flagged, and
  three flagged commits in a row (104–106) stop the run at 0.3148. The drywell's fill at the stop is 0.966.
- **A1:** parents refine at 0.0495, 0.0526, 0.0588, 0.0649, 0.0751 and 0.0774. At 0.0526 both children refine again; the first child's
  quarters (commits 17–18) are booked flagged and the run continues, the second child's quarters converge. At 0.0649 (W4b-3's abort
  chunk) both children refine again and all four quarters converge, with no host abort. At 0.0751 the first child's quarters converge
  and the second child's (35–36) are booked flagged; at 0.0774 the first child's first quarter (37) is booked flagged, and three flagged
  commits in a row stop the run at 0.0780. The fill at the stop is 0.984. No abort occurs anywhere in A1; N51's caught abort came from
  W4b-3's checkpoint, whose history differs (W4b-3's flagged chunks 15, 16, 19 before it).

## 6. The decision

| rung | outcome | failing | references not standing |
|---|---|---|---|
| V8 | not run (screen) | A1 | none |
| V4 | not run (screen) | A3 | `rc_clay_wet`, `rc_fo_clay_wet` |

E writes the six criteria (`v8_ratio`, `v8_s_eq`, `v8_gain`, `v4_rc_gt_fo`, `v4_clay`, `v4_loam`) as "not run (screen)". The other
eight references stand.

## 7. The predictions

| | prediction | outcome | why |
|---|---|---|---|
| P1 | A0a and A0b pass | hit | both read and passed |
| P2 | N50 passes for all three chunks | hit | A1, A2, A3 ran and passed (attempt 3) |
| P3 | A4 and A2 pass S1–S5 | hit | both read and passed |
| P4 | A3 fails S1–S5 | hit | read and failed |
| P5 | A1 passes S1–S5 | miss | read and failed (stopped on flags at 0.078 d) |
| P6a | V8 proceeds at SA | miss | V8 "not run (screen)" |
| P6b | (if V8 proceeds) the ratio passes and S_eq fails at L1 and L2 | unscored | V8 did not proceed |
| P7 | in each of A1 and A2, at most 10 % of the committed chunks have depth > 0 | miss | A2 complete with 44 of 213 (20.7 %); A1 incomplete, 18 of 38 (reported) |

## 8. Deviations and my errors

- **§14-1 (attempt 1): my N50 gate code.** It subtracted the restore offset from the record's `host.rejected` (a count equal on both
  sides), did not exempt `retained` for the discarded parent, and compared the second child's decks without the first child's name map.
  Every scientific part had passed. Repaired tests first; attempt 2. Arik's call "Repair, fresh attempt".
- **§14-2 (attempt 2): my driver.** For runs that are not FOw, `stage_child` called `dg.m40_of`, which does not exist (`m40_of` is in
  `w4b3.py`). No test reached that branch; A4 was the first run to. Repaired tests first (`run_readings`, tested on archives); Arik's
  call "Repair, dry-check, fresh". My test T11a first compared M40 with a W4b-3 record written before W4b-3's landed review added the
  census; I corrected the test before the code (`52e9f37`).
- **§14-3 (before attempt 3): two more driver defects, found by the dry check.** The M2 record's `logs` lacked `not_equal`, and A0a/A0b's
  stream header did not use G2's caller shape. Either one made A0a's identity fail for a code reason. Repaired tests first.
- **The disk.** Attempt 2's stage A first refused on the 50 GB rule; with Arik's approval I deleted W4b-3 attempt 1's `.pfb` files
  (manifest `~/parflow-runs/w4b3/DELETED_pfb_manifest__2026-12-06.json`). Attempt 3's stage A refused at A0a's start for the same
  rule: B's network suite leaves about 77 GB in pytest's temporary directory, and pytest keeps the last three. I deleted that directory
  (nothing reads it after B) and restarted stage A under the same binding. A lasting fix (B's pytest temporary directory inside the
  archive, or removed after B) needs a registered change.
- **Power.** The machine was on battery from about 10:29 to 12:24 on 2026-12-06, between attempts 2 and 3. Three short test runs (about
  20 s each) ran then, under the one-minute gate rule; no native run did.
- **Small slips:** the stage A note first gave A0a's wall time as 25 min (attempt 2's); corrected to 23 min (`56c977e`). A scratch
  script of the second dry check had a quoting error and did not run; I rebuilt it.

## 9. What this does not establish

- **Refinement's reach.** At `max_refine` 2, refinement resolves every flag in A2 and the early flags in A3 and A1, but not A3's flags
  from 0.3007 d or A1's at 0.0526 and 0.0762–0.0774 d. Whether a deeper limit, a different split, or a change to the iteration would
  resolve them is not tested.
- **The cause of the late flags.** They occur at high drywell fill (A3 0.966, A1 0.984 at the stops); W4b-3-diag found A3's early
  oscillation on the drywell's fill. This package does not study the late flags (§8 of the prereg).
- **Refinement's cost.** P7's 10 % bound is exceeded in A2 (20.7 % of commits at depth > 0); stage A's wall time stays inside its
  allowance.
- **The physics.** A converged refined chunk is a numerical result, not a validation of the contact pathways or the storage law.
- **G2's accuracy** (A0 ties G3 to G2 on the FO window; G2 is not converged), **V4** (not run), **L1 and L2 only** (not reached here).
- **M51 in a full run.** The abort rung caught an abort only in N51; no stage A run reached it.

## 10. Next

Codex's landed review, its integration, then Arik's call. The open questions this record leaves:

1. **A1 and A3's late flags under G3.** Every stop comes from depth-2 quarters booked flagged at high drywell fill. Options include a
   bounded diagnostic of these late flags from attempt 3's archive (the flagged quarters' iterates are in the stream), or a test of a
   deeper refinement limit on the same chunks, before any V8 stage B.
2. **G3 as the coarse-run default** (out of scope here, Arik's call): G3 leaves FO runs unchanged (A0, A4) and completes A2.
3. **V4** stays blocked by its two wet-clay references, whatever the screens read.

**The carry-forward list for any later package that reuses this driver:** B leaves about 77 GB in pytest's temporary directory (check
the free disk before stage A); `run_readings`, `log_header_of` and `m2_logs` follow W4b-3's formats; the dry check on cloned archives
(`run_readings`, `stage_M`, `stage_SA` with the binding checks replaced) caught three defects before a run did.
