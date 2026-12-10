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

**Status:** DRAFT FOR REVIEW when committed (`799950e`). **Built** 2026-12-07 (§13). **Amended 2026-12-07** on Codex's prereg review (§11; "Amend before building"); where §11 and the text above differ, §11 governs. **Amended again 2026-12-07** on Codex's second prereg review (§12; "Amend again before building"); §12 governs over §11 and the text above. The order: this registration, a Codex prereg review, the amendments, Arik's call, the build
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

## 11. Amendments before the build (Codex's prereg review, 2026-12-07)

The review: `validation/sanity/W4b-3c_prereg_critical_review__2026-12-07.md` (untracked; sha256 7f51a12982b88236...; "Amend before
building"; 5 P1, 9 P2). Where this section and the text above differ, this section governs. Sections 0–10 stay as registered. The review
computed no registered reading; it confirmed the populations, the counts in §0, the checkpoint addresses and the schedules' structural
feasibility, which I state below.

### 11-1 The start and end checkpoints (finding 1)

The ladder writes the checkpoint at the start of chunk k as `c{k+1:04d}.npz` (`w4b_ladder.py:1231`). The frozen table (root = the
lineage parent's `attempt_id`; k = its zero-based chunk index):

| arm | root | k | start | end of the committed tiling |
|---|---|---|---|---|
| A1 | 18 | 17 | `c0018.npz` | `c0022.npz` |
| A1 | 42 | 33 | `c0034.npz` | `c0038.npz` |
| A1 | 49 | 37 | `c0038.npz` | `c0039.npz` (cut) |
| A3 | 102 | 96 | `c0097.npz` | `c0100.npz` |
| A3 | 108 | 100 | `c0101.npz` | `c0104.npz` |
| A3 | 114 | 104 | `c0105.npz` | `c0108.npz` (cut) |

Before the projection, the start is validated: its time equals the root's start, its host chunk index is k, its tags and schema keys
equal a G3 checkpoint's, its queue is empty, and its cursor and identifiers equal the stream's. A replay is a fresh prescribed run (its
stopping counter starts at 0). A cut end holds pending work: its queue is validated against the unrun remainder of the lineage, then
excluded **for the end comparison only**.

### 11-2 The name map and the restore offsets (finding 2)

The host resets its restore counter when its chunk changes (`parflow_host.py:971`). The offset is frozen **per committed host chunk**: the
number of restores in that chunk before the committed attempt's first evaluation, from the discarded attempts **in the same chunk**,
and verified against the native names (for example, A1 root 18's committed tiling has offsets 16, 0, 8, 0; A3 root 102's 16, 0, 0). The
records' `attempt` field (1 or 2 in the archive; 0 in a prescribed replay) is validated and mapped. One bijection maps every file name
reference: decks, earlier sub-chunks' pressure outputs, source files, host rows and the end checkpoint's `ic`. The record's
`host.rejected` is compared unchanged.

### 11-3 The end comparison and `n_near` (finding 3)

A fresh host starts its `dump_near_misses` empty and `restore_from` does not restore it. In the end comparison, the host's `n_near` is
compared as the interval's increment (the replay's count against the archived end's minus the archived start's), and the replay's
dump-retry inventory is checked against the archive's. No other state exemption is added; a further one would be a deviation, logged
before any reading.

### 11-4 The per-launch evidence contract (finding 4)

Every archived launch of the compared interval (each deck: every piece, rung and dump retry) must appear in the replay, under the name
map. A launch that left an endpoint pressure file must leave a byte-equal one; a launch that failed (no endpoint) must fail in the
replay with the same failure evidence (its `.out.txt` status, its last KINSOL return) and no endpoint. Step tables are compared where the
archive has them; an evidenced abort without a table matches an abort without a table. A required file missing on both sides fails.

### 11-5 One replay depth per lineage, and the projection rule (findings 5, 6)

The A-3 statistics stay **descriptive**: X (the median of R over the last four evaluations), ρ1, ρ2 and the reading. ρ̄ is replaced by
**ρ_w = max(ρ1, ρ2)** (the worse transition), so the child does not cancel: "length-scaling" ρ_w ≤ 0.6; "weakly scaling" 0.6 < ρ_w <
0.95; "not scaling" ρ_w ≥ 0.95; non-finite values → "not read". These are conventions, not tests of a geometric law.

**The projection for replay selection** (separate): M = the maximum of R over an attempt's last four evaluations; σ1 = M(child) / M(parent),
σ2 = M(quarter) / M(child), σ = max(σ1, σ2). When σ < 1 and M(quarter) > 1: d* = 2 + ⌈ln(1 / M(quarter)) / ln σ⌉ (computed in double
precision; ⌈·⌉ is the mathematical ceiling). Otherwise the path's projection is "unsupported". A flagged quarter whose terminal R ≤ 1 is
a consistency failure (G-A).

**Eligibility and depth:** a lineage is eligible when at least one of its flagged paths has d* ∈ {3, 4}. It is replayed once, at the
**largest qualifying d* among its paths**; every other path's projection is recorded. Stage A freezes the eligible lineages, their depths
and the replay order (A3 before A1, roots by start time) in its record before stage B.

### 11-6 Comparable edges, and the two limiters (findings 7, 8)

- **Edges:** each parent → child and child → quarter edge is marked "shared start" (a first child, which starts from its parent's
  state) or "later start" (a second child or quarter, which starts after an earlier commit). Claims of length scaling are restricted to
  shared-start edges; on other edges the ratios are operational readings along the archived refinement policy.
- **Head and capture apart:** besides R, the head residual r and the capture c are reported per evaluation, and ρ1, ρ2 are reported for
  r and for c separately. A change of the limiting family (head or capture) or component between depths is marked.
- **The limiters:** the head limiter (`limiting`, `limiting_raw_m`) and the M47 limiter (`m47.limiting`) are both reported, with both
  tolerance tests (r > 1; c > 1e-7 m³). `cap_resid_m3` is a non-negative maximum, so |c| = c.
- **Signed trajectories** hold the component fixed: the terminal evaluation's head component, read from `resid_raw_m` by index in every
  evaluation; for capture, the signed gap `delivered_m3 − target_m3` of the terminal M47 component.
- **The drywell's masks:** the head mask is `wl.slices`; the seepage mask is its complement (`coupler.py:639`). In A1 (no drywell) the
  drywell fields are "not applicable". Input or trial contact state and output fullness stay apart.
- **Words:** a discarded attempt's last evaluation is its "terminal" evaluation, not "booked".

### 11-7 The population manifest and G-A (finding 9)

Stage A freezes an ID-based manifest before any feature: the six flagged roots (A1 18, 42, 49; A3 102, 108, 114) and their twelve
flagged paths; the 29 resolved roots (A3 6, A1 3, A2 20); the unrefined controls (A1 commits 14, 32 and 32; A3 95, 99 and 103). Control
paths are the maximal observed root-to-leaf paths, depth-1 leaves included. **G-A** requires: unique attempt ids; valid depth and parent
links; contiguous evaluation indices from 0; a terminal event per attempt (`chunk_commit` or `attempt_discard`); eight evaluations for
every discarded refined attempt and every committed flagged attempt; an `accept` for a converged one; the lineage covering its parent's
interval, except the two registered cuts, where a planned descendant that never ran is "not run" (not a missing record). W4b-3-diag's
`_chunk` (attempt 0 only) is not reused.

### 11-8 The host census (finding 10)

Each launch in `host_work_log` is joined to the evaluation that owns it by its host chunk and restore index (`c<k>r<n>`): one owner per
launch, every launch owned, and the work-log names equal to the native deck inventory. The census covers every piece, rung and dump
retry. Missing native evidence is gated apart from the residuals and is never counted as zero failures. Carry-forward (a)'s
disposition split is used by this reader.

### 11-9 Gate I's compared objects (finding 11)

Over the lineage's interval, gate I compares: every committed evaluation (all fields, after the lineage is validated and stripped, and
`attempt`, `k` and names mapped); the committed scientific series (times, V_seg, seg_carry, seg_delivered, seg_capture, exchange_rate,
fb_flag, fb_resid, fb_iters, outlet_vol, network_inflow, pond_sump, top_storage); the host rows and piece rows; M47's and M49's books; M40's
booked and proposal arrays (the `other:refine_*` columns, which exist only under refinement and carry the discarded work, are reported
apart); the natives under §11-4; the end state under §11-1 and §11-3; and the expected counts of commits, evaluations and launches. Tests
make each of these fail alone: an omission on both sides, an extra commit, an altered scientific field.

### 11-10 The B-tile contract (finding 12)

The base unit is 1e-6 d. The parent's interval is split recursively by `refine_split` (the first child takes the extra unit) to depth d*;
the leaves are equal up to one base unit. A split below the refinement floor (`dt_h_min`) or below `drain_pieces` units refuses. Each
leaf runs with G3's per-chunk controls: two-piece refresh M49 (its second piece takes the extra unit), the host cap `round(leaf/32, 6)`,
the sub-model fraction 1/128 and 40 network substeps. G3's `stop_flagged` 3 stays. Reported: attempted, flagged and unrun leaves.
**Success** = the complete prescribed interval is reached and every committed leaf converges under M47 (R ≤ 1). A demonstrated flagged
leaf is a failure even if a deadline censors the remainder.

### 11-11 The predictions' scoring, frozen (finding 13)

- **P1:** on each A3 flagged quarter's terminal committed evaluation: r ≤ 1 and c > 1e-7 m³. All 7 → hit; any read and not → miss.
- **P2:** on each A1 flagged quarter's terminal committed evaluation: r > 1, and the head limiter is a `far:` component of a channel
  segment. All 5 → hit; any read and not → miss.
- **P3, P4:** on §11-5's descriptive reading (ρ_w), frozen now. P3: every A3 flagged path "length-scaling"; P4: every A1 flagged path
  "not scaling". A path "not read" makes the prediction unscored unless another path already demonstrates a miss.
- **P5:** any valid B-tile failure ("not resolved at d*") → miss; a non-empty frozen eligible set with every member "resolved" → hit;
  otherwise (an empty set, or any member unread, censored or unlaunched without a demonstrated failure) → unscored. An I failure makes its
  lineage "unread"; an I killed by a deadline makes it "censored".
- The disclosed values of §0 informed P1 and P2; they are forecasts across configurations.

### 11-12 The binding, the order and the conduct (finding 14)

- **Bound before consumption** (sha256 in B's manifest, verified on use, additions and removals refused): attempt 3's three streams,
  `coupled.npz`, the checkpoints of §11-1's table, the native inventories of the six flagged lineages and the controls' attempts, the
  W4b3b parent records, the constructions, the executable and configuration, the projection recipe and the staged copies (their
  digests at staging).
- **B** = the package tests, the network suite, the cases suite and the manifest, and **one native gate: B0 on A3 root 102 and A1 root
  18** (gate I as amended), run whatever stage A reads, so that the changed code (carry-forward (b), (f)) and gate I are tested before
  any reading. Their results are B's records; the same B0 runs are not repeated in stage B.
- **Stage A's record** freezes the population manifest, the readings, the eligible lineages, their depths and the replay order before
  stage B.
- **The allowance** (2 h for stage B) is charged with B0, failed, killed and repeated launches; deadlines are enforced on the process
  group. Each launch's command and its AC-gate result are kept in a launch log in the archive.
- **Carry-forward roles:** stage A uses (a) through §11-8, (g) and (h); stage B uses (b), (c), (e), (f) and (g); (d) and the full G3
  continuation metadata in (f) are maintenance of W4b-3b's driver, built and tested here but not evidence for this package. (f)'s durable
  work log includes M40's discarded work (W4b-3b §12-5).

## 12. Amendments before the build (Codex's second prereg review, 2026-12-07)

The review: `validation/sanity/W4b-3c_prereg_critical_review2__2026-12-07.md` (untracked; sha256 a6d8b3462c0a72c7...; "Amend again before
building"; 3 P1, 4 P2). Of the first review's 14 findings, 7 are resolved and 7 partly resolved; this section completes them. Where this
section and §11 or the text above differ, this section governs. The review computed no registered reading.

### 12-1 The attempt ordinals and the host-row counters (finding 1)

- **The iterate's `attempt`:** the archived ordinals of a lineage's committed attempts include 0 for later siblings (A1 root 18: 2, 0, 1,
  0; A3 root 102: 2, 0, 0). Each archived ordinal is validated against the attempt sequence reconstructed from the stream (zero
  included), then mapped to the replay's 0.
- **The host and piece rows:** their `rejections` is the host's restore counter; the frozen per-chunk offset (§11-2) is subtracted from it
  before the comparison. The iterate record's `host.rejected` is compared unchanged. The rows' `attempt` field is the native ladder rung and
  is compared unchanged.

### 12-2 The capture component and the head component (finding 2)

`m47.limiting` is the combined head and capture limiter; the archive keeps no capture-only limiter. So:
- **The capture component** of an attempt is chosen on its terminal evaluation as the segment with the largest |delivered_m3 − target_m3|
  in M47's per-segment arrays, in the construction's segment order; a tie goes to the lowest index. That segment is held fixed, and its
  signed gap is read in every evaluation of the attempt.
- **The head component** is the terminal evaluation's `limiting` name, resolved to its index through the stream's `names` vector; the
  signed head residual is `resid_raw_m` at that index in every evaluation.
- The combined limiter `m47.limiting` is reported apart and is not used to select either trajectory.

### 12-3 Top storage and the alignment of the compared series (finding 3)

- **Top storage:** the archived `top_storage` array is empty (shape (0, 2)) in A1 and A3. Gate I compares top storage **reconstructed
  from the checkpoints** with W4b-3's method (`w4b3.py:146`) and the same construction and cells, at every boundary of the interval:
  exactly the number of commits plus 1 samples on both sides. The intervening checkpoints of each compared interval are bound (§11-12).
- **The alignment table**, frozen: state series at boundaries (times, V_seg, seg_carry, pond, top storage) include the interval's start;
  per-chunk series (seg_delivered, seg_capture, exchange_rate, fb_flag, fb_resid, fb_iters, outlet_vol, network_inflow, pond_sump) exclude
  the replay's initialization row and align chunk by chunk with the archive's rows of the interval; M40's arrays and the host and piece
  rows are aligned by their own chunk and piece indices. A series of the wrong length fails.

### 12-4 The launches B0 compares, early dumps included (finding 4)

- **B0's inventory** = every launch that belongs to an evaluation of the lineage's **committed** attempts, selected through §11-8's join.
  The discarded attempts' launches are in the census only.
- **Each launch's frozen evidence:** its work-log outcome (`completed`, `failed`, `early_dump`, `caught_abort`), the dump time and the
  native stop time, the files it must leave and the files it must not leave. An early dump is compared as an early dump: its pressure file
  byte for byte and its dump marker in the log (a reader of the log's dump lines is built; `pf_logs.step_table` omits them); it is not an
  endpoint, and its file is not required to be absent.

### 12-5 The identity gate moves after stage A; its failure policy (findings 5, 6)

- **B** = the package tests, the network suite, the cases suite and the manifest. B runs no native replay.
- **The native identity gate N-I** runs **after** stage A's record is committed: B0 on A3 root 102 and A1 root 18, whatever stage A
  reads. Before N-I, the structural populations, the features, the scoring code, the projection rules and the exclusions are frozen by B's
  manifest and stage A's record.
- **N-I's pass** = both B0 replays pass gate I. Expected archived flags do not fail B0: identity, not convergence, decides it.
- **N-I's outcomes:** a mismatch in either replay, a model failure that the archive does not hold at the same launch, a deadline, a
  missing record or an infrastructure failure stops stage B entirely (no B-tile anywhere); the stage B readings are "unread", and the
  continuation is Arik's call. The second N-I replay still runs after a mismatch in the first, for the record.
- **Accounting:** N-I is charged to stage B's 2 h allowance. Its records are sealed by digest, and stage B reuses the two B0 results
  after verifying the digests; it does not run them again. A retry needs Arik's call and is recorded apart.
- **The claim, narrowed:** N-I tests replay identity under the changed code. Validation-error handling (b), the durable work log and the
  refined-checkpoint metadata (f) are tested only by their targeted unit tests.

### 12-6 The projection's guards (finding 7)

- **Eligibility** is computed only on a path whose three attempts pass G-A and whose projection inputs are all finite, with M(parent) >
  0 and M(child) > 0; otherwise the path's projection is "unsupported".
- **The per-family ratios** (head and capture, §11-6): a ratio with a zero or non-finite denominator, or a non-finite numerator, is
  "undefined" and is reported as such.
- **The descriptive reading does not filter:** eligibility uses only §11-5's projection; the label "length-scaling", "weakly scaling" or
  "not scaling" never adds or removes an eligible lineage.
- **Tests:** synthetic paths at the descriptive boundaries (ρ_w = 0.6 and 0.95), at the projection's boundaries (σ = 1; M(quarter) = 1; a
  d* of exactly 2, 3, 4 and 5), with non-finite and zero inputs, and with a G-A failure in one attempt of a path.

## 13. Build readings (2026-12-07, before B)

The build ran on Arik's "Build now" (2026-12-07), tests first, except where stated.

- **W4b-3b's carry-forward (a)–(i):** (b) and (f) tests `c79b04d`, code `54c4eb9`; (a), (c), (d), (e) tests `19f5539`, test corrections
  `9e80bdf`, code `fde3dad`; (h) tests `ca40710`; (i) in this driver (part 2). The test corrections, each forced by a stricter contract:
  W4b-3b's T4/T4b deck fixtures gain the launch evidence the per-launch contract requires; T5's fixture commits its second chunk and
  records the abort rung in its header; T11a reads W4b-3's G2r archive with G2r's call; H4's "validation errors" case moves to b1 (the
  host now refuses the deck before it runs).
- **(h) on the way:** the hardened `_sci_equal` exposed `top_storage`, which W4b-3b's pad mock never produces and the old helper skipped;
  the list now names only produced fields. The new RC-chain test (h2) first failed by 1e-17 because my test built its prescribed schedule
  from `np.diff(times)`, which differs from the refined attempts' own lengths by one ulp. With the recorded lengths the refined run and its
  prescribed sub-chunks are bit-identical on every series and every chunk-start state (the drywell included). My test's error, not a
  coupler defect.
- **This driver** (`parflow/cases/w4b3c.py`): part 1 tests `8384f9a` (T8's count corrected `1479b67`), code `a742f08`; part 2 tests
  `94dbf20` (T10's fourth case corrected `230ff76`: a quarter's length tiled below the registered floor), code `195314c`; part 3 tests
  `304f209`, code `3857136`; part 4 (the stage orchestration) tests `c697046`, code `3b5989d`. **My breach of tests-first:** part 4's
  stage code was drafted before its tests; the tests were written and committed before the code commit and ran against the draft.
- **The dry check of the replay and gate I** (scratch only, no binding, no stage A value): W4b-3b's N50_A3 lineage (a discarded parent
  and two committed children, read already in W4b-3b) replayed under G3-flag from its start checkpoint. Gate I first failed on the
  records' `retained` alone: my `attempts_of` recorded each accept without marking its evaluation retained, as the ladder's reader does
  (test T1b `800ffd6`, fix `4ec6a17`). After the fix gate I passes on every object: ordinals, records, series, rows, piece rows, natives,
  end state, boundaries, counts -- the changed code reproduces that G3 lineage bit for bit.
- **The archive's structure on the test suite (no registered reading):** the population manifest is the frozen one (6 flagged roots, 12
  flagged paths, 29 resolved roots, the unrefined controls A1 14, 32, 32 and A3 95, 99, 103); all six start checkpoints validate; the
  offsets are 16, 0, 8, 0 (A1 root 18) and 16, 0, 0 (A3 root 102); the launch join owns every launch in A1 and A3; the cut lineages'
  remainders equal the archived end queues.
- **Static audits** of `w4b3c.py`: no missing attribute, no undefined global. `test_w4b3c.py` passes (with the carry tests and W4b-3b's
  host, coupler, ladder and driver tests).

## 14. Deviations after the build

### 14-1 N-I stopped on my gate code: a completeness rule that contradicts §12-4 (2026-12-10; Arik's call "Repair, fresh attempt")

**What happened.** Attempt 1 (`~/parflow-runs/w4b3c/`, B at `e158cc0`, all on AC) passed B (99 / 1,738 with 2 expected failures / 207;
210,380 files sealed). Stage A was written and its note committed (`bc340a1`; record sha256 `f36cd3d1...`). N-I ran: B0 on A3 root 102
passed gate I on every object; B0 on A1 root 18 passed every object except the natives, so N-I stopped ("mismatch") and stage B did not
run.

**The cause: my code, not the replay.** The natives comparison found 0 differences between replay and archive over 60 launches. Its 8
complaints were one completeness rule of mine, failing on both sides alike: `launch_equal` required an endpoint from every launch whose
`.out.txt` says "Problem solved". ParFlow prints it on failed ladder launches too (W4b-3-diag §11-5; Codex's first review here, finding 4),
and all 4 flagged launches have the work-log outcome "failed". §12-4 registered the contract by the work-log outcome; my rule contradicted
it. The rule came in with carry-forward (e), which W4b-3b's N50 comparators share.

**The repair (tests first):** a launch's required and forbidden files follow its archived work-log outcome: "completed" leaves its endpoint
and a step table with the endpoint's dump; "early_dump" leaves its early dump; "failed" and "caught_abort" leave no endpoint. The replay's
outcome for each launch must equal the archive's. Without an outcome (W4b-3b's N50 against G2r archives), no "Problem solved" rule
applies; an endpoint still requires its step table.

**Attempt 2:** a fresh archive `~/parflow-runs/w4b3c_a2/`: B, stage A (a new note), N-I, stage B, R. Stage A is deterministic on the sealed
archive; attempt 1's records stay as written and are reported.
