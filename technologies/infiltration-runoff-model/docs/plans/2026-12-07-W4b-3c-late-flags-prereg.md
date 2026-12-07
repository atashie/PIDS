# W4b-3c pre-registration — the depth-2 flags under G3 (archive first)

**Date:** 2026-12-07, registered before any build, reading or run of this package.

**Decision.** Arik, 2026-12-07: "Late-flag diagnostic". W4b-3b closed with V8 and V4 "not run (screen)" under G3 (record
`validation/sanity/W4b-3b_refine_on_flag__2026-12-06.md` §0, §5, §11, §12): A2 completes, but A1 and A3 stop on depth-2 flags. This
package finds what limits the coupling iteration along the refinement lineages that end in those flags, and how the limiting residual
changes as refinement halves the attempt length. It reads attempt 3's archive first. It replays a lineage's interval only where the
archive reading projects that a finer tiling converges. Its build starts with W4b-3b's carry-forward fixes (a)–(i), tests first. It
changes no model and adopts no configuration.

**Parents.**
- W4b-3b (prereg `docs/plans/2026-12-02-W4b-3b-refine-on-flag-prereg.md`; record above): G3 = G2r + M50 (`on_limit` "refine",
  `max_refine` 2) + M51 (the host-abort rung); attempt 3's archive `~/parflow-runs/w4b3b_a3/`; the N50 comparators and name map; the
  record's §11 carry-forward list (a)–(i).
- W4b-3-diag (prereg `docs/plans/2026-12-01-W4b-3-diag-flags-prereg.md` with §11; record `validation/sanity/W4b-3-diag_flags__2026-12-02.md`):
  the per-evaluation features, the M47 success rule, the identity gate on replays, the two-sub-chunk refinement under G2r's rules.
- W4b-2g (M47 same-chunk delivery, M49 piece-wise drain; the capture residual `m47.cap_resid_m3`, tolerance 1e-7 m³).

**Status:** DRAFT FOR REVIEW when committed. The order: this registration, a Codex prereg review, the amendments, Arik's call, the build
(tests first), B, stage A (archive), stage B (conditional replays), the readings, the record, Codex's landed review, Arik's call.

## 0. What I know before this registration

**From W4b-3b's record** (attempt 3, all published there):
- **A3** (`rc_clay_dry`, one drywell and 20 channels) stops at 0.3148 d. Depth-0 refinements at 0.1111, 0.1424, 0.1528, 0.1597, 0.2458,
  0.2614, 0.3007, 0.3067 and 0.3126 d; depth-1 refinements at 0.3007, 0.3067, 0.3126 and 0.3141 d. Flagged commits (all depth 2): 96, 97
  (0.3007), 100, 101 (0.3067), 104, 105 (0.3126), 106 (0.3141). The drywell is full (fill 1.0) at every flagged commit; the total network
  fill at the stop is 0.966. M47's carry reaches −2.44e-6 m³.
- **A1** (`v8_open`, 21 channels, no drywell) stops at 0.0780 d. Depth-0 refinements at 0.0495, 0.0526, 0.0588, 0.0649, 0.0751 and
  0.0774 d; depth-1 refinements at 0.0526, 0.0542, 0.0588, 0.0649, 0.0663, 0.0751, 0.0762 and 0.0774 d. Flagged commits (all depth 2): 17,
  18 (0.0526), 35, 36 (0.0762), 37 (0.0774). The total network fill is about 0.57–0.60 at commits 17–18 and 0.98 at the stop.
- No caught abort and no rung-4 run in A1, A2 or A3. The native-launch split by disposition (record §11, finding 1).
- **A2** reaches its end with 24 refinements (20 at depth 0, 4 at depth 1) and no flagged commit.

**From W4b-3-diag** (G2r, W4b-3's archive): A3's chunks 90–92 (0.301–0.307 d, the same window as A3's late flags here) ended with head
residuals 0.265, 0.131 and 0.027 but capture residuals 3.1e-6, 2.0e-6 and 1.3e-6 m³ (capture-limited); A1's flags at 0.0495, 0.0526 and
0.0619 d ended far-limited on channels (`far:13`, `far:5`, `far:20`); A3's chunk 32 oscillated on the drywell's fill (a four-evaluation
signed pattern; head slices 4 ↔ 5); two sub-chunks resolved every replayed first flag; max_iter 32 resolved A1's and A2's but not A3's.

**A feasibility check (structure only; no residual, limiting component, contact or state value of any lineage read):** attempt 3's
streams hold every discarded attempt's evaluations. A3: 552 committed records (421 at depth 0, 75 at depth 1, 56 at depth 2) and 104
discarded (72 at depth 0 = 9 parents × 8; 32 at depth 1 = 4 children × 8). A1: 200 committed (90, 15, 95) and 112 discarded (48 at depth 0
= 6 × 8; 64 at depth 1 = 8 × 8). No partial records. Each record holds `resid_max`, `limiting`, `limiting_raw_m`, `m47` (with
`cap_resid_m3`), `contact`, `contact_dry`, `wet_frac`, `u_sum`, `wl`, `full_seg`, `network_full`, `omega_in`, `omega_out`, the host block
and the lineage (`depth`, `parent`, `attempt_id`, `disposition`). The coupler refuses any start checkpoint that holds `refine_meta`
(`coupler.py:2159`).

## 1. Questions

- **Q1 (archive):** along each lineage that ends in a flagged quarter, what limits each attempt's iteration (the heads or the M47
  capture; the component and its segment kind), and how does the residual behave inside each attempt?
- **Q2 (archive):** how does the limiting residual change from the parent (length L) to the child (L/2) to the quarter (L/4)? From that
  change, would a finer tiling be projected to converge, and at which depth?
- **Q3 (replay, conditional):** for a lineage projected to converge at depth 3 or 4, does its parent's interval, prescribed as 2^d
  equal sub-chunks under G3's rules with `on_limit` "flag", converge?
- **Reported, not decided:** the state at each flagged attempt (the drywell's fill and slices, the total network fill, the pond, the
  full segments), the host census, and the same features on the lineages that refinement resolved (the controls).

## 2. The material

- **The archive, read only:** `~/parflow-runs/w4b3b_a3/` A3 and A1 (and A2 for controls): `iterates.jsonl` (committed and discarded
  attempts; the reader's `records` and `discarded`), `coupled.npz` (`refine_log`, `refine_depths`, `host_work_log`), `checkpoints/`, the
  native decks and outputs, and the W4b3b records.
- **A lineage** = a depth-0 attempt that was refined, with every attempt that descends from it through the stream's `parent` ids. **A
  path** = a chain parent → child → quarter inside a lineage.
- **The flagged lineages** (at least one committed flagged quarter): A3 at 0.3007, 0.3067 and 0.3126 d; A1 at 0.0526, 0.0751 and 0.0774
  d. **The flagged paths:** every path that ends in a committed flagged quarter (each flagged quarter defines one path). The lineages at
  0.3126 (A3) and 0.0774 (A1) are cut by the run's stop: the attempts that never ran are "not run", not converged.
- **The resolved lineages (controls):** every refined lineage whose committed attempts are all unflagged: A3 at 0.1111, 0.1424, 0.1528,
  0.1597, 0.2458, 0.2614 d; A1 at 0.0495, 0.0588, 0.0649 d; A2's 20 lineages (reported in one table).
- **The unrefined controls:** for each flagged lineage, the last committed depth-0 attempt that starts before its parent.
- **The new archive:** `~/parflow-runs/w4b3c/` (fresh). Every record is written once.

## 3. Stage A — the archive reading (no model run)

**A-1, per evaluation** (every evaluation of every attempt in the populations): `resid_max` (r, the scaled head residual), the capture
residual c = `m47.cap_resid_m3`, the normalized residual R = max(r, |c| / 1e-7 m³) (converged under M47 ⇔ R ≤ 1), `limiting` (side,
segment, layer, segment kind), `limiting_raw_m`, `omega_in`, `omega_out`, and the switching inventory of W4b-3-diag §11-2 (the lumped
`contact` and `contact_dry`; `wet_frac` or U crossing 0; the drywell's head and seepage slice masks in `wl.slices`; the water-limited
branch; `full_seg` and `network_full` reported apart).

**A-2, per attempt:** its depth, length, disposition and evaluation count; the booked (last) evaluation's r, c and R; its status:
"converged" (R ≤ 1), "head-limited" (r > 1), or "capture-limited" (r ≤ 1 and |c| > 1e-7 m³); the trajectory: q = the median of the last
three ratios R_{i+1} / R_i, the number of increases among them, and the sign pattern of `limiting_raw_m` over the last four evaluations
(reported); the host census over the attempt's launches (from `host_work_log` and the decks: outcomes by rung, KINSOL failures).

**A-3, per flagged path, the scaling.** X(attempt) = the median of R over the attempt's last four evaluations. Along the path, ρ1 =
X(child) / X(parent), ρ2 = X(quarter) / X(child), and ρ̄ = √(ρ1 ρ2). The path's reading, in this order:
- "length-scaling" if ρ̄ ≤ 0.6;
- "weakly scaling" if 0.6 < ρ̄ < 0.95;
- "not scaling" if ρ̄ ≥ 0.95.

For "length-scaling" and "weakly scaling", the projected depth is d* = 2 + ⌈ln(1 / X(quarter)) / ln ρ̄⌉ when X(quarter) > 1 (a
conditional geometric extrapolation; reported, not a claim). A residual proportional to the attempt length gives ρ̄ = 0.5.

**A-4, the controls:** the same features and, along each path of a resolved lineage, ρ1 (and ρ2 where a quarter exists).

**Stage A's gate (G-A):** every attempt of the populations has its evaluation records (eight for a flagged or refined attempt), the A-1
fields, and its lineage fields; the paths are complete up to the run's stop. An attempt that fails G-A is "not read", and so is every path
through it.

**Stage A's record** is written once and committed with a stage A note before any stage B launch.

## 4. Stage B — conditional replays (bounded)

**Eligibility:** a flagged lineage is replayed when at least one of its flagged paths reads "length-scaling" or "weakly scaling" with
d* ∈ {3, 4}. Otherwise it is not replayed, and the reason is recorded.

**The start:** the checkpoint at the lineage parent's start (`c<k>.npz`, k = the parent's commit index), staged as copies in the new
archive (W4b-3-diag's staging). **The projection:** its `refine_meta` is dropped only when the queue is empty, the cursor and identifiers
are recorded, and nothing else differs from a G2r checkpoint's keys; any other difference refuses.

**The call ("G3-flag"):** G3's call with `on_limit` "flag" (no `max_refine`); every other setting as G3 (the host-abort rung on).

- **B0, identity.** The schedule = the lineage's committed tiling from the parent's start to its end (or to the run's stop): the
  committed quarters and children in their archived order and lengths. Gate **I**: every committed evaluation equals the archived one on
  every field (W4b-3b's N50 comparison: lineage fields stripped, the chunk index and run names mapped; the restore offset of each
  committed attempt = the number of host restores before it, read from its ancestors' evaluation counts); the natives equal under the
  name map (non-empty inventories, outputs and step tables required on both sides, carry-forward (e)); the end state equals the archived
  checkpoint after the lineage (W4b-3b's `_map_ck`). If I fails, the lineage's B-tile is "unread".
- **B-tile.** The parent's interval prescribed as 2^d* sub-chunks: the parent's base units split recursively by `refine_split` (the
  first child takes the extra unit), `on_limit` "flag", max_iter 8. **Success:** every sub-chunk converges under M47 (R ≤ 1) and the
  interval's end is reached. The number of flagged sub-chunks and their R are reported.

**The reading per replayed lineage:** "resolved at d*" (success), "not resolved at d*" (a sub-chunk flags, or a model failure), "unread"
(I fails), "censored" (a deadline or the allowance). A model failure inside a replay (W4b-3's `classify_failure`, as corrected by
carry-forward (b)) is a reading; any other exception is a crash, and the stage stops for Arik's call.

## 5. Predictions (registered; separate from the readings)

| | prediction | basis | hit | miss | unscored |
|---|---|---|---|---|---|
| P1 | every A3 flagged quarter is capture-limited | W4b-3-diag: chunks 90–92 in the same window | all 7 read and capture-limited | any read and not capture-limited | otherwise |
| P2 | every A1 flagged quarter is head-limited, with a `far:` channel component | W4b-3-diag: A1's flags far-limited on channels | all 5 read so | any read otherwise | otherwise |
| P3 | every A3 flagged path is "length-scaling" | a capture residual is a volume over the attempt | all read so | any read otherwise | otherwise |
| P4 | every A1 flagged path is "not scaling" | A1's flags persisted through two halvings | all read so | any read otherwise | otherwise |
| P5 | every replayed lineage reads "resolved at d*" | P3 | all replayed and resolved | any "not resolved" | no lineage replayed, or only unread or censored |

A demonstrated failure is a miss before any "unscored".

## 6. What is built (tests first; mock tests without ParFlow)

**First, W4b-3b's carry-forward (a)–(i)** (record §11), each with its test before the code:
(a) native populations by disposition (committed, discarded, partial, total) in `run_readings`;
(b) M51 fails on validation errors whether or not the run raises; the host marks an ineligible exit, and `classify_failure` does not
reclassify it from other decks' logs;
(c) the rung reader for five rungs, per piece, then per chunk (test: a piece-0 rung-4 recovery, then piece 1 at rung 0);
(d) the A0 projection validates every value it exempts; the stream header records `abort_rung`;
(e) the N50 comparisons require non-empty inventories, outputs and step tables, and exact parent and child identifiers;
(f) the full checkpoint metadata, `flag_run` refreshed before the final checkpoint, a durable work log with attempt identifiers;
(g) external dependencies frozen before use; gate-output inventories sealed and checked on use;
(h) field presence required in the mock comparisons; a full-transaction refine test with a drywell and a capture-only trigger;
(i) B runs each suite with its pytest temporary directory inside the new archive and removes that directory after the suite's record is
written (the JUnit XML kept).

**Then this package's code:**
- **Stage A readers:** the lineage and path builder from the stream (`parent` ids); A-1 to A-4; the scaling rule and d*; G-A. Tested on
  synthetic streams for each reading and each boundary (ρ̄ = 0.6, 0.95; X(quarter) ≤ 1), a cut lineage, a missing record or field.
- **Stage B:** the checkpoint projection (refuses a non-empty queue or any other difference); the G3-flag call (only `on_limit` and
  `max_refine` differ from G3's, tested); the committed-tiling schedule and the recursive sub-chunk schedule (base units, tested); gate I
  with its offsets (each clause failing alone on a mutated record or deck); the success rule.
- **The binding:** W4b-3b's, with (g).

## 7. Order, costs and conduct

**Order:** the build ((a)–(i) first) → B (the package tests, the network suite, the cases suite, the manifest) → stage A (written once,
committed with a stage A note) → stage B (per eligible lineage: B0, then B-tile) → the readings (written once) → the record → Codex's
landed review → Arik's call.

**Costs:** B about 3 h (the network suite 2.5 h). Stage A reads only (minutes). Stage B: B0 replays the committed tiling (A3 about 4 s,
A1 about 6 s per evaluation; a lineage about 2–5 min); B-tile at d* = 4 runs 16 sub-chunks (about 5–15 min). **Allowance:** 2 h for
stage B; each launch's deadline is the smaller of 30 min and the allowance left.

**Conduct:** as in W4b-3b §7: every launch gated on AC in its own command; long jobs under `caffeinate -s -i`; tests before code; no
closure edit during B, a replay or a test run; no commit between B and stage A's record except deviations; deviations logged before the
affected reading; a continuation after a failure needs Arik's call; records written once; the source archive read only (replays on staged
copies); a Codex run awaited by its sentinel file; the free disk checked after B.

## 8. Out of scope

- Any change to G3 (`max_refine`, the iteration, the contact, the capacity law) and any adoption.
- A2's run (it has no flag; its lineages are controls only), V8 and V4, and A3's early oscillation (W4b-3-diag).
- A replay of a "not scaling" lineage: its cause is a question for a later registration.

## 9. Limits (what this does not establish)

- **Association, not cause.** The features describe the iteration; the scaling is read from three depths (two ratios) and can be noisy
  where the iteration oscillates.
- **A fix.** A "resolved at d*" reading names a candidate (a deeper refinement limit for that lineage) for a later registration. It does
  not show that a full run passes W4b-3's screen.
- **The replays** start from archived states; a run that refines more finely earlier can reach these intervals in another state.
- **L1 only**, these constructions, initial states and forcing.

## 10. Deviations

None.
