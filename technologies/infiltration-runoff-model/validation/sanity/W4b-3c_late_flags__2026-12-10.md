# W4b-3c — the depth-2 flags under G3, archive first: the record

**Date:** 2026-12-10 (attempt 1 ran on 2026-12-07, attempt 2 on 2026-12-10). **Prereg:** `docs/plans/2026-12-07-W4b-3c-late-flags-prereg.md`
(draft `799950e`; amended §11 `6679cce` and §12 `9fd18f2` on two Codex prereg reviews; build readings §13 `e158cc0`; deviation §14-1
`f252480`). **Build (tests first, except part 4 of the driver -- §13):** W4b-3b's carry-forward (a)-(i) `c79b04d`-`ca40710`; the driver
`parflow/cases/w4b3c.py` `8384f9a`-`4ec6a17`; the §14-1 repair tests `f235db9`, code `58c5148`. **Archives:** attempt 2
`~/parflow-runs/w4b3c_a2/` (every reading below); attempt 1 `~/parflow-runs/w4b3c/` (reported). **Source, read only and sealed:** W4b-3b's
attempt 3, `~/parflow-runs/w4b3b_a3/` (A1, A2, A3 and its W4b3b records; 210,380 files).

**The records (attempt 2):** B `0a03df67...`; A `95be6548...`; NI `d08efa97...`; Bt `6d978a9d...`; R `76f95f63...`; B0_A1_42 `47958244...`;
T4_A1_42 `1925ae55...`. **Stage A notes:** `validation/sanity/W4b-3c_stageA__2026-12-07.md` (`bc340a1`, attempt 1) and
`validation/sanity/W4b-3c_stageA__2026-12-10.md` (`606bbba`, attempt 2). **Power:** B, every replay and every run record hold AC at both
ends; stage A, N-I's parent, stage B's parent and R launched behind the chain's `pmset` gate (my account; they record no power field
except through their children).

## 0. The result

- **A3's late flags are capture-limited and do not scale with the attempt length.** On all 7 flagged paths, every attempt (parent, child,
  quarter) ends with its heads converged (r ≤ 1) and the M47 capture above tolerance (the quarters' c 2.1e-7 to 2.4e-6 m³). Halving the
  parent raises R (ρ1 1.6–1.8 on the six paths through a first child); halving the child lowers it sharply (ρ2 0.08–0.33), but no quarter
  reaches the tolerance. No path's projection is supported (σ > 1), so no A3 lineage received a finer tile (A3 root 102 received N-I's
  identity replay). *[Corrected 2026-12-10 on Codex's landed review, finding 9.]*
- **A1's flags are head-limited, on far-side channel components.** Roots 18 and 49 do not scale (σ > 1). Root 42 reads "length-scaling"
  and projects d* = 4, but its first edge is a later start (the parent's second child) with a change of limiting family (the parent
  capture-limited, the child and quarters head-limited): an operational reading, not evidence of a length law (§11-6).
- **The one replayed lineage resolves.** A1 root 42's parent interval (0.075066 d, 0.002368 d) as 16 sub-chunks of 148 base units under
  G3's rules with `on_limit` "flag": all 16 commit unflagged and converge under M47 (terminal R 0.20–0.935; the first sub-chunk at its 8th,
  last allowed evaluation), and the interval's end is reached: **"resolved at d* = 4"**. Its B0 replay and N-I's two (A3 root 102, A1
  root 18) reproduce the archive bit for bit on every compared object.
- **Predictions:** P1 hit, P2 hit, P3 miss, P4 miss, P5 hit.
- **Increasing X can coexist with successful refinement** (§4.3): in the lineages refinement resolved, X rises from parent to child on 6
  of A3's 12 control paths and on all 9 of A1's (6 of these through a discarded depth-1 attempt), and on 4 of A2's 44. The descriptive
  ratios are kept apart from the M/σ projection, which these controls do not test. *[Corrected 2026-12-10 on Codex's landed review, finding 8.]*

## 1. What ran

**Attempt 2** (`~/parflow-runs/w4b3c_a2/`, all on AC, 2026-12-10): B at `58c5148` (10:28–13:10) passed; stage A (25 s) wrote its record
and its note was committed; N-I ran B0 on A3 root 102 (46 s) and A1 root 18 (158 s), both passing gate I; stage B ran B0 (27 s) and T4
(82 s) on A1 root 42; R scored the predictions. Stage B used 411 s of its 7,200 s allowance.

**Attempt 1** (`~/parflow-runs/w4b3c/`, all on AC, 2026-12-07): B at `e158cc0` passed; stage A wrote the record that attempt 2 reproduces
key by key (only the manifest checks and wall time differ); N-I stopped on my gate code (§8): B0 on A3 root 102 passed every object, B0
on A1 root 18 every object but the natives, where the replay and the archive had no difference over 60 launches.

## 2. The build

- **W4b-3b's carry-forward (a)-(i)** (W4b-3b record §11), tests first: (a) native launches and failed decks by attempt disposition;
  (b) M51 refuses a deck with validation errors, a re-raised exit carries its deck and M51's evidence, and `classify_failure` reads that
  deck only; (c) the five-rung reader piece by piece; (d) the A0 projection validates what it exempts and the header records the abort
  rung; (e) the per-launch evidence contract and exact lineage in the N50 comparators; (f) the durable host work log with attempt ids, the
  named next interval in `refine_meta`, `flag_run` refreshed at the final checkpoint, the discarded M40 marches in `attempt_discard`;
  (g) the sealed bound inventory; (h) field presence in the mock comparisons and a full-transaction refinement on the RC chain with its
  drywell, triggered by the capture alone (bit-identical to the prescribed sub-chunks); (i) B's pytest temporary directory inside the
  archive and removed after each suite.
- **The driver:** stage A's readers (attempts, lineages, paths; R, X, M, status; the descriptive ρ_w; the projection σ, d*; G-A; the
  frozen scoring), gate I (records, series, rows, piece rows, natives, end state, boundaries, counts with the §11-2 / §12-1 offsets and
  maps), the recursive tile, the stages and the binding.
- **An additional engineering diagnostic** (§13, scratch only, outside the registered replay inventory, without binding, its outputs since
  deleted): W4b-3b's N50_A3 lineage replayed under G3-flag found my reader's `retained` defect; after the fix gate I passed on every object.
  It is reported, not auditable from the archives, and not validation evidence. *[Corrected 2026-12-10 on Codex's landed review, finding 10.]*

## 3. B (attempt 2)

The package tests 101, the network suite 1,738 with 2 expected failures, the cases suite 207; the source closure frozen; the manifest: 79
source files and the seal of attempt 3's three arm directories and W4b3b records (210,380 files), the executable, its libraries and the
configuration. Each suite's temporary directory was inside the archive and was removed after its record (111 GB free after B).

## 4. Stage A

### 4.1 The structure

Every lineage passes G-A (A3 9, A1 6, A2 20). The six flagged roots' start checkpoints validate (time, host chunk, keys, tags, an empty
queue, cursor 0, the root as next id); their ordinals validate; the launch join owns every launch (A3 1,379, A1 670). Offsets: A3 102 and
108 [16, 0, 0], 114 [16, 0, 8]; A1 18 and 42 [16, 0, 8, 0], 49 [16]. The cut lineages' remainders equal the archived end queues.

### 4.2 The flagged paths

R = max(r, c / 1e-7 m³); X is the median and M the maximum of R over an attempt's last four evaluations; ρ1 = X(child) / X(parent), ρ2 =
X(quarter) / X(child), ρ_w = max(ρ1, ρ2); σ the same ratios of M.

| arm | path | edges | statuses | X | ρ1, ρ2 → reading | σ → d* |
|---|---|---|---|---|---|---|
| A3 | 102-103-104 | shared, shared | capture ×3 | 40.1, 64.2, 8.28 | 1.60, 0.129 → not scaling | 3.08 → unsupported |
| A3 | 102-103-105 | shared, later | capture ×3 | 40.1, 64.2, 4.93 | 1.60, 0.077 → not scaling | 3.08 → unsupported |
| A3 | 108-109-110 | shared, shared | capture ×3 | 63.9, 116.1, 10.2 | 1.82, 0.088 → not scaling | 1.62 → unsupported |
| A3 | 108-109-111 | shared, later | capture ×3 | 63.9, 116.1, 20.1 | 1.82, 0.173 → not scaling | 1.62 → unsupported |
| A3 | 114-115-116 (cut) | shared, shared | capture ×3 | 75.0, 122.0, 32.5 | 1.63, 0.266 → not scaling | 2.18 → unsupported |
| A3 | 114-115-117 (cut) | shared, later | capture ×3 | 75.0, 122.0, 39.7 | 1.63, 0.325 → not scaling | 2.18 → unsupported |
| A3 | 114-118-119 (cut) | later, shared | capture ×3 | 75.0, 3.66, 29.8 | 0.049, 8.14 → not scaling | 5.75 → unsupported |
| A1 | 18-19-20 | shared, shared | head ×3 | 60.2, 75.6, 7.14 | 1.26, 0.094 → not scaling | 1.17 → unsupported |
| A1 | 18-19-21 | shared, later | head ×3 | 60.2, 75.6, 4.70 | 1.26, 0.062 → not scaling | 1.17 → unsupported |
| A1 | 42-46-47 | later, shared | capture, head, head | 173.2, 4.84, 1.84 | 0.028, 0.380 → length-scaling | 0.404 → 4 |
| A1 | 42-46-48 | later, later | capture, head, head | 173.2, 4.84, 2.14 | 0.028, 0.442 → length-scaling | 0.384 → 4 |
| A1 | 49-50-51 (cut) | shared, shared | head ×3 | 6.11, 5.32, 27.8 | 0.870, 5.22 → not scaling | 3.44 → unsupported |

- **The quarters' terminal state.** A3: r 0.06–0.26 and c 2.1e-7 to 2.4e-6 m³; head limiters on channels (`fill:0`–`fill:4`) and once on
  the drywell (`far:20:39`); the combined M47 limiters on capture. A1: r 1.19–6.92 with `far:` channel limiters (segments 6, 7, 10, 11);
  root 49's quarter also carries c 2.44e-6 m³ (its combined limiter `capture:12`), so it is head-limited by the registered rule while the
  capture dominates its R.
- **Head and capture apart** (§11-6). On A3's six paths through a first child, ρ1 rises in both families (head 3.0–5.3; capture
  1.6–1.8) and the fall at the quarter is in both (head 0.05–0.32; capture 0.08–0.33); on 114's path through its second child both
  families fall first and rise after (head 0.023 then 30.2; capture 0.049 then 8.1). A1 root 18: head 1.26, then 0.062–0.094 *[corrected, finding 11]*; root 42: head 5.76 then 0.38–0.44, capture 0.01 then 0.05 (the parent's R was its capture).

### 4.3 The controls (A-4)

| arm | resolved lineages | their paths | ρ1 (X child / parent) | ρ2 |
|---|---|---|---|---|
| A3 | 6 | 12, all ending at depth 1 | median 2.80 (0.55 to 2433) | — |
| A1 | 3 | 9 (3 at depth 1, 6 at depth 2) | median 3.84 (1.26 to 8.77) | median 1.78 (6 paths) |
| A2 | 20 | 44 (36 at depth 1, 8 at depth 2) | median 0.33 (0.12 to 1.45) | median 0.46 (8 paths) |

X rises from parent to child on 6 of A3's 12 control paths (the other 6 fall), on all 9 of A1's (6 of them through a discarded depth-1
attempt, so not nine converged children), and on 4 of A2's 44. X is a median over an attempt's last four evaluations, and a converged
attempt's last four include its unconverged ones (Codex's first prereg review, finding 6). The table shows only that increasing X can
coexist with successful refinement; these descriptive, path-weighted ratios do not test the separate M/σ eligibility rule, and they do not
show that further refinement cannot help A3. *[Corrected 2026-12-10 on Codex's landed review, finding 8.]* The unrefined controls
converge (A3 in 5–7 evaluations; A1 in 4–8).

**Host census of the flagged lineages:** A3 roots 102, 108, 114: 76, 88 and 112 launches, all at rung 0 (8 and 16 early dumps; KINSOL
failures 1, 8, 1). A1 root 18: 119 launches, 10 failed, rungs 0–2, 572 KINSOL failures; roots 42 and 49: 106 and 48 launches, all at rung 0,
no KINSOL failure.

### 4.4 The eligibility

Only A1 root 42 (both of its flagged paths at d* = 4). Replay order: A1_42.

## 5. N-I (attempt 2)

B0 replays the lineage's committed tiling under G3-flag from its projected start. Gate I compares, after the offsets and name maps:
ordinals, every committed evaluation, the scientific series (the start row included for states, the initialization row excluded for
per-chunk series), the host and piece rows (rejections minus the offset), M40's booked and proposal arrays, the natives (A3 root 102: 44
launches; A1 root 18: 60, four of them "failed" in both), the end state (`n_near` as an increment), top storage and the pond at every
boundary, and the counts. **Both pass every object. N-I: pass.**

## 6. Stage B (attempt 2)

- **B0 on A1 root 42:** gate I passes every object.
- **T4 on A1 root 42:** the parent interval [0.075066, 0.077434] d split recursively by `refine_split` into 16 sub-chunks of 148 base units
  under G3-flag (two-piece refresh M49, the M41′ caps per sub-chunk, `stop_flagged` 3). All 16 commit unflagged, converge under M47
  (terminal R 0.907, 0.200, 0.508, 0.919, 0.749, 0.934, 0.896, 0.908, 0.874, 0.881, 0.846, 0.848, 0.817, 0.847, 0.792, 0.935), use 96
  evaluations (8 for the first, 5–6 for the others), and reach the interval's end. **Reading: "resolved at d* = 4".**

## 7. The predictions

| | prediction | outcome | why |
|---|---|---|---|
| P1 | every A3 flagged quarter is capture-limited | hit | all 7 |
| P2 | every A1 flagged quarter is head-limited, with a `far:` channel component | hit | all 5 |
| P3 | every A3 flagged path is "length-scaling" | miss | all 7 "not scaling" |
| P4 | every A1 flagged path is "not scaling" | miss | root 42's two paths "length-scaling" |
| P5 | every replayed lineage reads "resolved at d*" | hit | A1 root 42, the only one |

## 8. Deviations and my errors

- **§14-1 (attempt 1): my completeness rule.** `launch_equal` required an endpoint from every launch that prints "Problem solved"; failed
  ladder launches print it too, and §12-4 had registered the contract by the work-log outcome. N-I stopped although the replay and the
  archive did not differ. Repaired tests first; attempt 2 (Arik's call "Repair, fresh attempt"). The rule came with carry-forward (e) and
  also sat in W4b-3b's N50 comparators; the repair covers both.
- **My breach of tests-first** (§13): the driver's stage orchestration (part 4) was drafted before its tests, which were committed before
  the code.
- **Errors caught before any reading:** my stream reader did not mark an accepted evaluation retained (the dry check); test errors of mine
  (T8's count, T10's quarter-length case, h2's ulp schedule, the e1 fixture) and fixture corrections forced by the stricter contracts (§13).
- **Disk:** I deleted my own scratch dry-check outputs (36 GB) before attempt 1's B; B's temporary directories now live and die in the
  archive.

## 9. What this does not establish

- **A fix for the screen.** "Resolved at d* = 4" is one lineage's interval from its archived start. It names a candidate (a deeper
  refinement limit for A1) for a later registration; it does not show that A1 runs to its end, passes W4b-3's screen, or keeps A0's
  identity under a deeper limit. No other lineage received a finer tile: A1 roots 18 and 49 and every A3 lineage (A3 root 102 and A1 root
  18 received N-I's identity replays only). *[Corrected 2026-12-10 on Codex's landed review, finding 9.]*
- **A length law.** Root 42's eligibility rests on a later-start edge with a change of limiting family; the controls show that the
  descriptive X rises across refinement even where refinement succeeds (A1, A3). The projection rule happened to select a lineage that
  resolves; one case does not validate the rule.
- **Stage A's full feature inventory.** The stage A record holds terminal r and c, the R trajectories, X, M, q, both limiters, the signed
  fixed-component trajectories and the projections. It does not hold the registered per-evaluation head and capture series, the relaxation
  factors, the switching inventory, the drywell mask complements, the state inventory, systematic family-change marks, the controls'
  host censuses, or the refinement work apart (§11-9). No reading or score depends on them. *[Corrected 2026-12-10 on Codex's landed review, finding 5.]*
- **A3's cause.** The capture residual stays above tolerance at every depth while the heads converge, with the drywell full; this package
  describes that and does not replay it (no supported projection). Whether a capture-side change (the M47 target, the clipping, the
  carry) or a further depth would resolve it is untested.
- **Margins.** Several converged sub-chunks end close to the tolerance (R up to 0.935; the first at its last allowed evaluation).
- **L1 only**, these constructions, initial states and forcing.

## 10. Next

Codex's landed review, its integration, then Arik's call. The open lines: (1) A3's capture-limited late flags at the full drywell (a
capture-side diagnostic, not refinement); (2) a registered deeper refinement limit for A1, tested on a full A1 run with A0's identity;
(3) the descriptive X ratios did not discriminate resolved from flagged lineages in these controls; a later package that selects replays
should state the selection rule's evidence apart from them. *[Corrected 2026-12-10 on Codex's landed review, finding 8.]*

## 11. Codex's landed review, integrated (2026-12-10)

**The review:** `validation/sanity/W4b-3c_landed_critical_review__2026-12-10.md` (untracked; sha256 da31d6e7fc8972db...; read again from
disk at integration). **Verdict:** "Accept with corrections — the landed numerical readings, replay outcomes and P1–P5 scores reproduce, but
several registered gate checks, feature reports and claims remain incomplete." Codex verified the binding (210,380 sealed files, 79
source files, the executable, seven libraries, the configuration, 3,890 traced inputs), reconstructed stage A independently (35 lineages,
904 evaluations, zero differences), reproduced the eligibility (σ 0.4036709028 and 0.3839271395 for A1 root 42), the controls' medians,
the census (A1 670, A2 2,910, A3 1,379 launches), gate I for the three B0 replays (evaluations 22, 27, 29; launches 44, 60, 58;
boundaries 4, 5, 5; the exported M49 books equal), the T4 split (2,368 units → 16 × 148) and reading, P1–P5 and the allowance (410.8 s).

**The findings and what I did:**

1. **[P1] G-A does not enforce the registered completeness and consistency rules** (required A-1 fields, flag/R consistency, a hole in a
   cut lineage before its stop; P1's scorer counts "not read" as a miss). Demonstrated on in-memory probes; the archived populations pass
   Codex's independent checks. Carried forward (j).
2. **[P1] Gate I can pass missing series and omits the exported M49 book; `end_equal` drops the replay's `refine_meta`.** The actual
   comparisons skip only the registered initialization rows, and the M49 books are equal in all three B0 runs. Carried forward (k).
3. **[P1] The repaired launch contract still accepts thin evidence** (a "failed" launch without KINSOL evidence or table; a "completed" one
   whose table holds only the initialization dump). The actual exceptions are sound (A1 B0: two matching early dumps; four failed launches
   with no endpoint and last KINSOL return 3). Carried forward (l).
4. **[P1] A deadline could erase a demonstrated tile failure from P5.** No landed launch timed out; P5's hit stands. Carried forward (m).
5. **[P2] Stage A omits registered diagnostic output.** Corrected in place (§9: what the record holds and does not). No reading or score
   depends on the omitted items. An archive-derived supplement is an option for Arik's call (§10).
6. **[P2] Carry-forward (d) and (e) weaker than advertised** (the A0 projection's population checks; child ids against parent ids). W4b-3b
   maintenance, not used by this package's readings. Carried forward (n).
7. **[P2] Gate-output inventories are not sealed on reuse.** Stage B reused N-I's B0 by its record's digest only. Carried forward (o).
8. **[P2] The controls' interpretation overstated.** Verified (A3 6 of 12 paths rise; A1 9 of 9, 6 through a discarded depth-1 attempt;
   A2 4 of 44). Corrected in place (§0, §4.3, §10).
9. **[P2] "Not replayed" was false.** A3 root 102 and A1 root 18 received identity replays. Corrected in place (§0, §9).
10. **[P2] The pre-B dry check is unauditable.** Relabelled in place as an additional engineering diagnostic, not validation evidence (§2).
11. **[P3] A1 root 18's head ratios.** Corrected in place (§4.2).

**The readings do not change.** A3's late flags capture-limited and not scaling; A1's head-limited; A1 root 42 resolved at d* = 4; P1, P2,
P5 hit, P3, P4 miss.

**The carry-forward list (tests first, before any reuse of this driver or these gates):** (j) G-A validates the A-1 fields, the flag/R
consistency and a cut lineage's trailing remainder only, and "not read" stays unscored; (k) gate I requires the full registered field set on
both sides, compares the exported M49 books and rejects unexpected replay refinement metadata; (l) each launch outcome validated against
its stop time, dump marker and failure evidence before the two sides are compared; (m) an interrupted tile's committed leaves recovered
from its stream, a demonstrated flag before censoring; (n) the A0 projection's population checks and child-id validation; (o) gate records
and replay-output inventories sealed and verified on reuse.

**The integration is complete (2026-12-10).** Next: Arik's call (§10).

## 12. Closed (2026-12-10)

**Arik's call (2026-12-10): "A3 capture diagnostic".** W4b-3c closes with its readings: A3's late flags capture-limited at the full
drywell and not resolved by the depths tried; A1's head-limited, root 42 resolved at d* = 4; P1, P2, P5 hit, P3, P4 miss.

**Next package:** an archive-first diagnostic of why M47's capture residual stays above tolerance in A3 at the full drywell (the target,
the clipping, the carry, the switching inventory and the drywell masks), with the review's stage A supplement and the carry-forward fixes
(j)–(o), tests first; a replay only if the archive reading calls for one.
